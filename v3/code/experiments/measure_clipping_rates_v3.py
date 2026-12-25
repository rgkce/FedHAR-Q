r"""
FedHAR-Q v3 — Tek Tohum (seed=42) Gradyan Kırpma Oranı (Clipping Rate) Teşhis Scripti.

Ana deney dosyalarına veya kaydedilmiş modellere HİÇ DOKUNMADAN,
E4, E4_FIXNORM, E6 ve E6_FIXNORM koşullarında (seed=42, C=2.0, 30 tur, 17 istemci)
tekil örnek gradyan normlarını (||g_i||_2) ve kırpma oranlarını (||g_i||_2 > C) ölçer.
"""

from __future__ import annotations

import json
import sys
import warnings
from pathlib import Path
from typing import Any, Dict, List

CODE_DIR = Path(__file__).resolve().parents[1]
if str(CODE_DIR) not in sys.path:
    sys.path.insert(0, str(CODE_DIR))

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from opacus.data_loader import DPDataLoader
from opacus.grad_sample import GradSampleModule
from opacus.optimizers import DPOptimizer

from configs.config_loader import get_path, load_config, set_seed
from data.partition import create_subject_client_dataloaders
from data.preprocessing import prepare_subject_wise_data
from federated.client import get_model_parameters, set_model_parameters
from models.cnn1d import FedHAR1DCNN
from privacy.dp_engine import prepare_federated_dp_clients


def _per_sample_grad_norms(dp_model: GradSampleModule) -> np.ndarray:
    per_param_sq = []
    for p in dp_model.parameters():
        if p.requires_grad and getattr(p, "grad_sample", None) is not None and p.grad_sample.size(0) > 0:
            gs = p.grad_sample.reshape(p.grad_sample.size(0), -1)
            per_param_sq.append((gs * gs).sum(dim=1).detach().cpu())
    if not per_param_sq:
        return np.array([], dtype=np.float64)
    total_sq = torch.stack(per_param_sq, dim=0).sum(dim=0)
    return torch.sqrt(torch.clamp(total_sq, min=0.0)).numpy().astype(np.float64)


def run_diagnostic(
    exp_id: str,
    split_data: Any,
    target_epsilon: float,
    dp_lr: float,
    seed: int = 42,
    num_rounds: int = 30,
    local_epochs: int = 2,
    batch_size: int = 64,
    max_grad_norm: float = 2.0,
    delta: float = 1e-4,
    weight_decay: float = 1e-4,
) -> Dict[str, Any]:
    warnings.filterwarnings("ignore")
    set_seed(seed)
    client_loaders = create_subject_client_dataloaders(split_data, batch_size=batch_size, seed=seed)
    client_dp_cfgs, _ = prepare_federated_dp_clients(
        client_loaders=client_loaders,
        subject_ids=split_data.train_subject_ids,
        num_rounds=num_rounds,
        local_epochs=local_epochs,
        target_epsilon=target_epsilon,
        delta=delta,
        max_grad_norm=max_grad_norm,
        dp_lr=dp_lr,
        poisson_sampling=True,
        seed=seed,
    )

    global_model = FedHAR1DCNN()
    global_params = get_model_parameters(global_model)
    n_total = sum(len(ld.dataset) for ld in client_loaders.values())

    all_clipped = 0
    all_samples = 0
    early_clipped = 0
    early_samples = 0
    late_clipped = 0
    late_samples = 0
    norm_sum = 0.0
    norm_sq_sum = 0.0
    norm_max = 0.0
    round_clip_rates: List[float] = []

    for rnd in range(1, num_rounds + 1):
        round_updates = []
        round_weights = []
        r_clipped = 0
        r_samples = 0

        for cid, loader in client_loaders.items():
            dp_cfg = client_dp_cfgs[cid]
            model = FedHAR1DCNN()
            set_model_parameters(model, global_params)
            model.train()

            g = torch.Generator()
            g.manual_seed(int(dp_cfg["seed"]) + int(rnd) * 131)
            active_loader = DPDataLoader.from_data_loader(loader, distributed=False, generator=g)

            dp_model = GradSampleModule(model)
            criterion = nn.CrossEntropyLoss(reduction="sum")
            base_opt = torch.optim.Adam(dp_model.parameters(), lr=dp_lr, weight_decay=weight_decay)
            dp_opt = DPOptimizer(
                optimizer=base_opt,
                noise_multiplier=float(dp_cfg["noise_multiplier"]),
                max_grad_norm=max_grad_norm,
                expected_batch_size=int(dp_cfg["expected_batch_size"]),
                loss_reduction="mean",
            )

            for _ in range(local_epochs):
                for xb, yb in active_loader:
                    dp_opt.zero_grad()
                    if yb.numel() == 0:
                        for p in dp_model.parameters():
                            if p.requires_grad:
                                p.grad_sample = torch.zeros((0, *p.shape), dtype=p.dtype, device=p.device)
                        dp_opt.step()
                    else:
                        logits = dp_model(xb)
                        loss = criterion(logits, yb)
                        loss.backward()

                        norms = _per_sample_grad_norms(dp_model)
                        if norms.size > 0:
                            c = int(np.sum(norms > max_grad_norm))
                            m = int(norms.size)
                            r_clipped += c
                            r_samples += m
                            norm_sum += float(norms.sum())
                            norm_sq_sum += float((norms * norms).sum())
                            norm_max = max(norm_max, float(norms.max()))

                        dp_opt.step()

            dp_model.remove_hooks()
            round_updates.append(get_model_parameters(model))
            round_weights.append(len(loader.dataset) / float(n_total))

        # FedAvg
        new_params = []
        for idx in range(len(global_params)):
            acc = np.zeros_like(global_params[idx], dtype=np.float64)
            for w, up in zip(round_weights, round_updates):
                acc += w * up[idx]
            new_params.append(acc.astype(global_params[idx].dtype))
        global_params = new_params

        all_clipped += r_clipped
        all_samples += r_samples
        if rnd <= 5:
            early_clipped += r_clipped
            early_samples += r_samples
        if rnd >= num_rounds - 4:
            late_clipped += r_clipped
            late_samples += r_samples
        round_clip_rates.append(100.0 * r_clipped / max(r_samples, 1))

    mean_norm = norm_sum / max(all_samples, 1)
    var_norm = max(norm_sq_sum / max(all_samples, 1) - mean_norm * mean_norm, 0.0)
    return {
        "experiment_id": exp_id,
        "seed": seed,
        "epsilon_target": target_epsilon,
        "lr": dp_lr,
        "max_grad_norm_C": max_grad_norm,
        "total_samples_seen": all_samples,
        "clip_rate_overall_pct": round(100.0 * all_clipped / max(all_samples, 1), 2),
        "clip_rate_rounds_1_5_pct": round(100.0 * early_clipped / max(early_samples, 1), 2),
        "clip_rate_rounds_26_30_pct": round(100.0 * late_clipped / max(late_samples, 1), 2),
        "grad_norm_mean": round(mean_norm, 3),
        "grad_norm_std": round(float(np.sqrt(var_norm)), 3),
        "grad_norm_max": round(norm_max, 3),
    }


def main() -> None:
    cfg = load_config()
    split_z = prepare_subject_wise_data(
        raw_dir=cfg["data"]["raw_dir"],
        val_subjects_count=int(cfg["data"]["val_subjects_count"]),
        split_seed=42,
        normalize=True,
    )
    split_raw = prepare_subject_wise_data(
        raw_dir=cfg["data"]["raw_dir"],
        val_subjects_count=int(cfg["data"]["val_subjects_count"]),
        split_seed=42,
        normalize=False,
    )

    jobs = [
        ("E4", split_z, 3.0, 0.008),
        ("E4_FIXNORM", split_raw, 3.0, 0.008),
        ("E6", split_z, 8.0, 0.005),
        ("E6_FIXNORM", split_raw, 8.0, 0.005),
    ]
    rows = []
    for eid, sd, eps, lr in jobs:
        print(f"[RUN] Clipping diagnostic {eid} (eps={eps}, lr={lr}, seed=42)...")
        r = run_diagnostic(eid, sd, eps, lr, seed=42)
        rows.append(r)
        print(
            f"[DONE] {eid}: overall_clip={r['clip_rate_overall_pct']:.2f}% "
            f"(R1-5: {r['clip_rate_rounds_1_5_pct']:.2f}%, R26-30: {r['clip_rate_rounds_26_30_pct']:.2f}%), "
            f"mean_norm={r['grad_norm_mean']:.3f}±{r['grad_norm_std']:.3f}"
        )

    out_dir = get_path("result/tables")
    out_dir.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(rows)
    df.to_csv(out_dir / "clipping_rate_diagnostic_seed42.csv", index=False, encoding="utf-8")
    md = [
        "# Gradyan Kırpma Oranı Teşhisi (`seed = 42`, `C = 2.0`, `||g_i||_2 > C`)",
        "",
        "| Koşul | Hedef ε | LR | Genel Kırpma (%) | İlk 5 Tur (%) | Son 5 Tur (%) | Ort. Gradyan Normu |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for r in rows:
        md.append(
            f"| `{r['experiment_id']}` | `{r['epsilon_target']:.1f}` | `{r['lr']:.3f}` | "
            f"`{r['clip_rate_overall_pct']:.2f}` | `{r['clip_rate_rounds_1_5_pct']:.2f}` | "
            f"`{r['clip_rate_rounds_26_30_pct']:.2f}` | `{r['grad_norm_mean']:.3f} ± {r['grad_norm_std']:.3f}` |"
        )
    (out_dir / "clipping_rate_diagnostic_seed42.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n" + "\n".join(md))


if __name__ == "__main__":
    main()
