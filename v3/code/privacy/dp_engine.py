r"""
Opacus Tabanlı Diferansiyel Gizlilik (DP-SGD), Poisson Alt-Örnekleme ve İstemci Bazlı
Rényi DP Muhasebesi Doğrulama Modülü (`v2/code/privacy/dp_engine.py`).

v2 Metodolojik İyileştirmeleri:
1. **Gerçek Poisson Alt-Örnekleme (`DPDataLoader`):**
   Opacus Rényi DP teoreminin (Mironov, 2017 [10]; Yousefpour et al., 2021 [12]) tam teorik
   varsayımına uygun olarak her istemcinin yerel verisi `DPDataLoader.from_data_loader` ile
   bağımsız Poisson örneklemesine ($q_k = 1 / |\mathcal{B}_k|$) tabi tutulur.
2. **Sabit Beklenen Yığın Boyutu (`expected_batch_size`):**
   Rastgele Poisson yığın büyüklüğünün ($|B_t|$) gradyan paydasından bilgi sızdırmasını
   önlemek için `DPOptimizer` paydası sabit beklenen yığın büyüklüğüne
   ($\mathbb{E}[|B|] = \text{round}(q_k \cdot n_k)$) kilitlenir.
3. **17 İstemcinin Tamamı İçin Bireysel $(\varepsilon_k, \delta)$ Doğrulaması:**
   Her istemci $k \in \{0, \dots, 16\}$ için yerel örnek sayısı $n_k$, yerel güvenlik sınırı
   $1/n_k$ (tüm istemcilerde $\delta = 10^{-4} \ll 1/n_k$), örnekleme oranı $q_k$, toplam adım
   $T_k$, kalibre edilen $\sigma_k$, en iyi doğrulama turundaki $\varepsilon_{k, r^*}$ ve
   30. tur sonundaki $\varepsilon_{k, 30}$ değerleri ayrı ayrı doğrulanır ve raporlanır.
"""

from __future__ import annotations

import warnings
from typing import Any, Dict, List, Tuple

import numpy as np
import torch
import torch.nn as nn
from opacus.accountants import RDPAccountant
from opacus.accountants.utils import get_noise_multiplier
from opacus.data_loader import DPDataLoader
from opacus.grad_sample import GradSampleModule
from opacus.optimizers import DPOptimizer
from torch.utils.data import DataLoader

from federated.client import get_model_parameters


def prepare_federated_dp_clients(
    client_loaders: Dict[int, DataLoader],
    subject_ids: List[int],
    num_rounds: int,
    local_epochs: int,
    target_epsilon: float,
    delta: float = 1e-4,
    max_grad_norm: float = 2.0,
    dp_lr: float = 0.005,
    poisson_sampling: bool = True,
    seed: int = 42,
) -> Tuple[Dict[int, Dict[str, Any]], Dict[str, Any]]:
    """
    17 FL istemcisinin her biri için tam adım sayısı (`num_rounds * local_epochs * steps_per_epoch`)
    ve Poisson örnekleme oranı (`sample_rate`) üzerinden hedef `target_epsilon` bütçesini
    sağlayacak gürültü çarpanını (`sigma_k`) kalibre eder ve istemci bazlı doğrulama kaydı üretir.
    """
    client_dp_configs: Dict[int, Dict[str, Any]] = {}
    sigmas: List[float] = []
    per_client_init_audit: List[Dict[str, Any]] = []

    for cid, loader in client_loaders.items():
        n_k = len(loader.dataset)
        steps_per_epoch = max(len(loader), 1)
        total_steps = num_rounds * local_epochs * steps_per_epoch
        sample_rate = 1.0 / float(steps_per_epoch)
        expected_bs = max(int(round(sample_rate * n_k)), 1)
        subj_id = int(subject_ids[cid]) if cid < len(subject_ids) else int(cid)

        # Yerel delta güvenlik doğrulaması: delta < 1 / n_k
        local_inv_nk = 1.0 / float(max(n_k, 1))
        assert delta < local_inv_nk, (
            f"İstemci {cid} (n_k={n_k}) için delta={delta} >= 1/n_k={local_inv_nk:.6f}!"
        )

        sigma = get_noise_multiplier(
            target_epsilon=target_epsilon,
            target_delta=delta,
            sample_rate=sample_rate,
            steps=total_steps,
            accountant="rdp",
        )
        sigmas.append(float(sigma))

        # Doğrulama: teorik RDPAccountant ile total_steps sonunda harcanacak tam epsilon
        verify_acc = RDPAccountant()
        for _ in range(total_steps):
            verify_acc.step(noise_multiplier=float(sigma), sample_rate=sample_rate)
        theoretical_eps_30 = float(verify_acc.get_epsilon(delta=delta))

        accountant = RDPAccountant()
        client_seed = int(seed * 1000 + cid * 37 + 7)

        client_dp_configs[cid] = {
            "enabled": True,
            "client_id": int(cid),
            "subject_id": subj_id,
            "num_samples": int(n_k),
            "one_over_nk": round(local_inv_nk, 6),
            "delta_safety_ratio": round(local_inv_nk / delta, 2),
            "steps_per_epoch": int(steps_per_epoch),
            "total_steps_planned": int(total_steps),
            "expected_batch_size": int(expected_bs),
            "poisson_sampling": bool(poisson_sampling),
            "target_epsilon": float(target_epsilon),
            "theoretical_epsilon_30": round(theoretical_eps_30, 4),
            "delta": float(delta),
            "max_grad_norm": float(max_grad_norm),
            "dp_lr": float(dp_lr),
            "noise_multiplier": float(sigma),
            "sample_rate": float(sample_rate),
            "accountant": accountant,
            "steps_executed": 0,
            "round_epsilons": {},
            "seed": client_seed,
        }

        per_client_init_audit.append(
            {
                "client_id": int(cid),
                "subject_id": subj_id,
                "num_samples_nk": int(n_k),
                "one_over_nk": round(local_inv_nk, 6),
                "delta": float(delta),
                "delta_lt_one_over_nk": bool(delta < local_inv_nk),
                "steps_per_epoch": int(steps_per_epoch),
                "sample_rate_qk": round(sample_rate, 6),
                "expected_batch_size": int(expected_bs),
                "total_steps_30_rounds": int(total_steps),
                "calibrated_sigma_k": round(float(sigma), 4),
                "theoretical_eps_at_round_30": round(theoretical_eps_30, 4),
            }
        )

    avg_sigma = float(np.mean(sigmas))
    dp_summary = {
        "privacy": f"DP-SGD (eps={target_epsilon})",
        "privacy_unit": "Sample-level (per-window within client, Poisson subsampled)",
        "accountant": "RDPAccountant",
        "poisson_sampling": bool(poisson_sampling),
        "epsilon_target": float(target_epsilon),
        "epsilon_spent": None,
        "epsilon_spent_at_best_round": None,
        "epsilon_client_min": None,
        "epsilon_client_max": None,
        "epsilon_client_mean": None,
        "delta": float(delta),
        "noise_multiplier": round(avg_sigma, 4),
        "noise_multiplier_min": round(float(np.min(sigmas)), 4),
        "noise_multiplier_max": round(float(np.max(sigmas)), 4),
        "max_grad_norm": float(max_grad_norm),
        "per_client_dp_init": per_client_init_audit,
    }

    return client_dp_configs, dp_summary


def train_client_with_dp(
    model: nn.Module,
    train_loader: DataLoader,
    local_epochs: int,
    lr: float,
    weight_decay: float,
    dp_config: Dict[str, Any],
    server_round: int = 1,
    device: str | torch.device = "cpu",
) -> Tuple[List[np.ndarray], int, Dict[str, Any]]:
    """
    Opacus `DPDataLoader` (Poisson subsampling), `GradSampleModule` ve sabit paydalı
    `DPOptimizer` kullanarak tek bir istemcinin yerel DP-SGD eğitimini gerçekleştirir;
    kalıcı `RDPAccountant` üzerinde harcanan $\varepsilon_k$ bütçesini günceller.
    """
    warnings.filterwarnings("ignore", category=UserWarning, module="torch.nn.modules.module")

    model.to(device)
    model.train()

    max_grad_norm = float(dp_config["max_grad_norm"])
    noise_multiplier = float(dp_config["noise_multiplier"])
    sample_rate = float(dp_config["sample_rate"])
    expected_bs = int(dp_config["expected_batch_size"])
    delta = float(dp_config["delta"])
    effective_lr = float(dp_config.get("dp_lr", lr))
    use_poisson = bool(dp_config.get("poisson_sampling", True))
    accountant: RDPAccountant = dp_config["accountant"]

    # Her istemci ve tur için deterministik Poisson üreteci
    g = torch.Generator()
    g.manual_seed(int(dp_config["seed"]) + int(server_round) * 131)

    if use_poisson:
        active_loader = DPDataLoader.from_data_loader(
            train_loader, distributed=False, generator=g
        )
    else:
        active_loader = train_loader

    dp_model = GradSampleModule(model)
    criterion = nn.CrossEntropyLoss(reduction="sum")
    base_optimizer = torch.optim.Adam(
        dp_model.parameters(), lr=effective_lr, weight_decay=weight_decay
    )
    dp_optimizer = DPOptimizer(
        optimizer=base_optimizer,
        noise_multiplier=noise_multiplier,
        max_grad_norm=max_grad_norm,
        expected_batch_size=expected_bs,
        loss_reduction="mean",  # Opacus varsayılanı: add_noise() sonrası expected_batch_size'a böler (Denklem 5)
    )

    total_loss_sum = 0.0
    total_seen_samples = 0
    steps_this_round = 0

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for _ in range(local_epochs):
            for xb, yb in active_loader:
                dp_optimizer.zero_grad()

                if yb.numel() == 0:
                    # Boş Poisson yığını gelirse yalnızca sıfır gradyan üzerine kalibre Gauss gürültüsü ekle
                    for p in dp_model.parameters():
                        if p.requires_grad:
                            p.grad_sample = torch.zeros(
                                (0, *p.shape), dtype=p.dtype, device=p.device
                            )
                    dp_optimizer.step()
                else:
                    xb, yb = xb.to(device), yb.to(device)
                    logits = dp_model(xb)
                    # DPOptimizer sabit expected_bs'ye böldüğü için sum kaybı per-sample gradyan ölçeğini tam korur
                    loss = criterion(logits, yb)
                    loss.backward()
                    dp_optimizer.step()

                    total_loss_sum += float(loss.item())
                    total_seen_samples += int(yb.size(0))

                accountant.step(
                    noise_multiplier=noise_multiplier,
                    sample_rate=sample_rate,
                )
                dp_config["steps_executed"] = int(dp_config.get("steps_executed", 0)) + 1
                steps_this_round += 1

    dp_model.remove_hooks()

    epsilon_spent = float(accountant.get_epsilon(delta=delta))
    dp_config["round_epsilons"][int(server_round)] = round(epsilon_spent, 4)

    avg_loss = total_loss_sum / max(total_seen_samples, 1)
    num_samples = len(train_loader.dataset)

    return (
        get_model_parameters(model),
        num_samples,
        {
            "client_id": int(dp_config.get("client_id", 0)),
            "subject_id": int(dp_config.get("subject_id", 0)),
            "num_samples": int(num_samples),
            "steps_this_round": int(steps_this_round),
            "steps_executed_total": int(dp_config["steps_executed"]),
            "train_loss": round(avg_loss, 4),
            "epsilon_spent": round(epsilon_spent, 4),
            "noise_multiplier": round(noise_multiplier, 4),
            "sample_rate": round(sample_rate, 6),
        },
    )
