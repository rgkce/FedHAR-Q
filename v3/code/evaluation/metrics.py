"""
FedHAR-Q v2 Sınıflandırma Değerlendirme Metrikleri ve Dinamik/Statik Karmaşıklık Analizi Modülü
(`v2/code/evaluation/metrics.py`).

Tüm deney koşullarında (E1–E7, hem FP32 hem INT8 modellerde) aynı test protokolüyle:
- Accuracy (%) ve Macro-F1 (%)
- Sınıf bazlı F1 skorları (6 aktivite sınıfı için ayrı ayrı)
- 6x6 Confusion Matrix (karmaşıklık matrisi)
- Dinamik (WALKING, UPSTAIRS, DOWNSTAIRS) vs. Statik (SITTING, STANDING, LAYING)
  3x3 süper-blok içi ve bloklar arası karışma oranları (%)
hesaplar.
"""

from __future__ import annotations

from typing import Any, Callable, Dict, List

import numpy as np
import torch
import torch.nn as nn
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score
from torch.utils.data import DataLoader

from data.preprocessing import ACTIVITY_NAMES

DYNAMIC_INDICES = [0, 1, 2]  # WALKING, WALKING_UPSTAIRS, WALKING_DOWNSTAIRS
STATIC_INDICES = [3, 4, 5]   # SITTING, STANDING, LAYING


def compute_dynamic_static_confusion_stats(cm: np.ndarray | List[List[int]]) -> Dict[str, float]:
    """
    6x6 karmaşıklık matrisini 3x3 Dinamik Hareket Bloğu (0..2) ve 3x3 Statik Duruş Bloğu (3..5)
    olarak ayrıştırır; her iki grubun tam doğru tanıma (diagonal recall), grup içi karışma
    (intra-group off-diagonal) ve gruplar arası sızma (cross-group leakage) yüzdelerini döndürür.
    """
    mat = np.asarray(cm, dtype=np.float64)
    assert mat.shape == (6, 6), f"6x6 confusion matrix bekleniyordu, gelen: {mat.shape}"

    dyn_sub = mat[np.ix_(DYNAMIC_INDICES, DYNAMIC_INDICES)]
    dyn_to_stat = mat[np.ix_(DYNAMIC_INDICES, STATIC_INDICES)]
    dyn_total = max(float(mat[DYNAMIC_INDICES, :].sum()), 1.0)
    dyn_diag = float(np.trace(dyn_sub))
    dyn_intra_err = float(dyn_sub.sum() - dyn_diag)
    dyn_cross_err = float(dyn_to_stat.sum())

    stat_sub = mat[np.ix_(STATIC_INDICES, STATIC_INDICES)]
    stat_to_dyn = mat[np.ix_(STATIC_INDICES, DYNAMIC_INDICES)]
    stat_total = max(float(mat[STATIC_INDICES, :].sum()), 1.0)
    stat_diag = float(np.trace(stat_sub))
    stat_intra_err = float(stat_sub.sum() - stat_diag)
    stat_cross_err = float(stat_to_dyn.sum())

    return {
        "dynamic_exact_recall_pct": round(100.0 * dyn_diag / dyn_total, 2),
        "dynamic_intra_block_confusion_pct": round(100.0 * dyn_intra_err / dyn_total, 2),
        "dynamic_to_static_leakage_pct": round(100.0 * dyn_cross_err / dyn_total, 2),
        "static_exact_recall_pct": round(100.0 * stat_diag / stat_total, 2),
        "static_intra_block_confusion_pct": round(100.0 * stat_intra_err / stat_total, 2),
        "static_to_dynamic_leakage_pct": round(100.0 * stat_cross_err / stat_total, 2),
    }


def evaluate_model(
    model: nn.Module | Callable[[torch.Tensor], torch.Tensor],
    dataloader: DataLoader,
    device: str | torch.device = "cpu",
) -> Dict[str, Any]:
    if isinstance(model, nn.Module):
        model.eval()
        model.to(device)

    criterion = nn.CrossEntropyLoss()
    total_loss = 0.0
    total_samples = 0

    all_preds: List[np.ndarray] = []
    all_targets: List[np.ndarray] = []

    with torch.no_grad():
        for xb, yb in dataloader:
            xb = xb.to(device)
            yb = yb.to(device)

            logits = model(xb)
            loss = criterion(logits, yb)

            batch_size = yb.size(0)
            total_loss += float(loss.item()) * batch_size
            total_samples += batch_size

            preds = torch.argmax(logits, dim=1)
            all_preds.append(preds.cpu().numpy())
            all_targets.append(yb.cpu().numpy())

    y_pred = np.concatenate(all_preds, axis=0)
    y_true = np.concatenate(all_targets, axis=0)

    acc_pct = float(accuracy_score(y_true, y_pred) * 100.0)
    macro_f1_pct = float(f1_score(y_true, y_pred, average="macro", zero_division=0) * 100.0)
    per_class_f1_arr = (
        f1_score(y_true, y_pred, average=None, labels=list(range(6)), zero_division=0) * 100.0
    )
    cm = confusion_matrix(y_true, y_pred, labels=list(range(6)))

    per_class_f1: Dict[str, float] = {
        ACTIVITY_NAMES[i]: round(float(per_class_f1_arr[i]), 2) for i in range(6)
    }
    group_stats = compute_dynamic_static_confusion_stats(cm)

    return {
        "loss": round(total_loss / max(total_samples, 1), 4),
        "accuracy": round(acc_pct, 2),
        "macro_f1": round(macro_f1_pct, 2),
        "per_class_f1": per_class_f1,
        "confusion_matrix": cm.tolist(),
        "dynamic_static_breakdown": group_stats,
        "num_samples": int(total_samples),
    }
