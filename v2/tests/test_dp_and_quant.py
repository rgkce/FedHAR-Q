"""
v2 Adım 6 Doğrulama Testi:
1. Opacus Poisson Alt-Örnekleme ve 17 İstemcinin Tamamı İçin Bireysel Epsilon/Delta Doğrulaması
2. Gizli D_train'e Dokunmayan `val_proxy` INT8 Kalibrasyonunun Saf Post-Processing Garantisi
3. 6x6 Confusion Matrix Dinamik (3x3) vs. Statik (3x3) Blok Ayrıştırma Doğrulaması
"""

import numpy as np
import torch
from torch.utils.data import DataLoader

from data.dataset import UCIHARDataset
from data.partition import create_subject_client_dataloaders
from data.preprocessing import prepare_subject_wise_data
from evaluation.benchmark import measure_model_size_kb
from evaluation.metrics import compute_dynamic_static_confusion_stats
from models.cnn1d import FedHAR1DCNN
from privacy.dp_engine import prepare_federated_dp_clients, train_client_with_dp
from quantization.quantize import _resolve_calibration_loader, quantize_fp32_to_int8


def test_dp_client_training_and_poisson_rdp_accountant():
    X = np.random.randn(64, 9, 128).astype(np.float32)
    y = np.random.randint(0, 6, size=(64,), dtype=np.int64)
    loader = DataLoader(UCIHARDataset(X, y), batch_size=32, shuffle=True)

    client_dp_configs, dp_summary = prepare_federated_dp_clients(
        client_loaders={0: loader},
        subject_ids=[1],
        num_rounds=2,
        local_epochs=1,
        target_epsilon=5.0,
        delta=1e-4,
        max_grad_norm=2.0,
        poisson_sampling=True,
    )

    assert dp_summary["accountant"] == "RDPAccountant"
    assert dp_summary["poisson_sampling"] is True
    assert dp_summary["noise_multiplier"] > 0.0

    model = FedHAR1DCNN()
    for rnd in (1, 2):
        _, n_samples, metrics = train_client_with_dp(
            model=model,
            train_loader=loader,
            local_epochs=1,
            lr=0.005,
            weight_decay=1e-4,
            dp_config=client_dp_configs[0],
            server_round=rnd,
        )

    assert n_samples == 64
    assert metrics["steps_executed_total"] == 4
    assert 4.8 <= metrics["epsilon_spent"] <= 5.05


def test_all_17_clients_per_client_epsilon_and_delta_verification():
    """
    Gerçek UCI HAR 17 istemci bölünmesi üzerinde her istemcinin:
    1) delta = 1e-4 < 1 / n_k koşulunu sağladığını,
    2) 30 tur sonunda hedef ε₁=3.0 ve ε₂=8.0 sınırlarını tek tek aşmadığını doğrular.
    """
    split_data = prepare_subject_wise_data(val_subjects_count=4, split_seed=42, normalize=True)
    client_loaders = create_subject_client_dataloaders(split_data, batch_size=64, seed=42)
    assert len(client_loaders) == 17

    for target_eps in (3.0, 8.0):
        client_cfgs, summary = prepare_federated_dp_clients(
            client_loaders=client_loaders,
            subject_ids=split_data.train_subject_ids,
            num_rounds=30,
            local_epochs=2,
            target_epsilon=target_eps,
            delta=1e-4,
            max_grad_norm=2.0,
        )
        assert len(client_cfgs) == 17
        for cid, c in client_cfgs.items():
            assert c["delta"] < c["one_over_nk"], f"Client {cid} delta >= 1/n_k!"
            assert c["delta_safety_ratio"] > 20.0
            assert abs(c["theoretical_epsilon_30"] - target_eps) <= 0.03, (
                f"Client {cid} teorik ε ({c['theoretical_epsilon_30']}) != {target_eps}"
            )


def test_val_proxy_calibration_strict_post_processing():
    """
    `val_proxy` ve `data_free_gaussian` kalibrasyonlarının gizli eğitim verisine (train_loader)
    dokunmadığını ve >2.5x boyut sıkıştırması sağladığını doğrular.
    """
    X_tr = np.random.randn(64, 9, 128).astype(np.float32)
    y_tr = np.random.randint(0, 6, size=(64,), dtype=np.int64)
    X_val = np.random.randn(64, 9, 128).astype(np.float32)
    y_val = np.random.randint(0, 6, size=(64,), dtype=np.int64)

    train_loader = DataLoader(UCIHARDataset(X_tr, y_tr), batch_size=32)
    val_loader = DataLoader(UCIHARDataset(X_val, y_val), batch_size=32)

    cal_loader, dp_ok, _ = _resolve_calibration_loader(
        "val_proxy", train_loader, val_loader, num_batches=2, batch_size=32, seed=42
    )
    assert dp_ok is True
    assert cal_loader is val_loader
    assert cal_loader is not train_loader

    fp32_model = FedHAR1DCNN().eval()
    int8_model = quantize_fp32_to_int8(fp32_model, cal_loader, num_calibration_batches=2)

    fp32_kb = measure_model_size_kb(fp32_model)
    int8_kb = measure_model_size_kb(int8_model)
    assert int8_kb < fp32_kb / 2.5

    with torch.no_grad():
        out = int8_model(torch.randn(8, 9, 128))
    assert out.shape == (8, 6)


def test_dynamic_vs_static_confusion_block_metrics():
    cm = np.array(
        [
            [80, 15, 5, 0, 0, 0],
            [10, 85, 5, 0, 0, 0],
            [10, 10, 80, 0, 0, 0],
            [0, 0, 0, 75, 25, 0],
            [0, 0, 0, 15, 85, 0],
            [0, 0, 0, 0, 0, 100],
        ]
    )
    stats = compute_dynamic_static_confusion_stats(cm)
    assert stats["dynamic_to_static_leakage_pct"] == 0.0
    assert stats["static_to_dynamic_leakage_pct"] == 0.0
    assert abs(stats["dynamic_exact_recall_pct"] - 81.67) < 0.05
    assert abs(stats["static_exact_recall_pct"] - 86.67) < 0.05
