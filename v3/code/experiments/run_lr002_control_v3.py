r"""
FedHAR-Q v3 — Sabit Öğrenme Oranı (lr = 0.002) FP32 DP Kontrol Deneyleri.

Mevcut E4 (dp_lr=0.008) ve E6 (dp_lr=0.005) sonuçlarını HİÇ DEĞİŞTİRMEDEN,
yalnızca öğrenme oranını E2 ile aynı değerde (lr = 0.002) sabitleyerek
ε_hedef = 3.0 ve ε_hedef = 8.0 için beşer tohum (toplam 10 FP32 koşu) çalıştırır.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict, List

CODE_DIR = Path(__file__).resolve().parents[1]
if str(CODE_DIR) not in sys.path:
    sys.path.insert(0, str(CODE_DIR))

import numpy as np
import pandas as pd

from configs.config_loader import get_path, load_config
from data.preprocessing import prepare_subject_wise_data
from federated.server import run_federated_training


def main() -> None:
    cfg = load_config()
    seeds = [int(s) for s in cfg["project"]["seeds"]]
    eps_1 = float(cfg["privacy"]["epsilon_1"])
    eps_2 = float(cfg["privacy"]["epsilon_2"])
    fixed_lr = 0.002

    split_data = prepare_subject_wise_data(
        raw_dir=cfg["data"]["raw_dir"],
        val_subjects_count=int(cfg["data"]["val_subjects_count"]),
        split_seed=42,
        normalize=True,
    )

    out_dir = get_path("result/tables")
    out_dir.mkdir(parents=True, exist_ok=True)
    log_dir = get_path("result/logs/lr002_control")
    log_dir.mkdir(parents=True, exist_ok=True)

    rows: List[Dict[str, Any]] = []
    for exp_id, eps in [("E4_LR002", eps_1), ("E6_LR002", eps_2)]:
        for seed in seeds:
            cache_file = log_dir / f"{exp_id}_seed{seed}.json"
            if cache_file.exists():
                with open(cache_file, "r", encoding="utf-8") as f:
                    res = json.load(f)
                print(f"[CACHE] {exp_id} | seed={seed} -> Acc={res['accuracy']:.2f}%, F1={res['macro_f1']:.2f}%")
            else:
                print(f"\n[RUN] {exp_id} (lr={fixed_lr}, eps={eps}) | seed={seed}")
                res = run_federated_training(
                    experiment_id=exp_id,
                    seed=seed,
                    dp_config={"enabled": True, "target_epsilon": eps, "dp_lr": fixed_lr},
                    split_data=split_data,
                    verbose=False,
                )
                with open(cache_file, "w", encoding="utf-8") as f:
                    json.dump(res, f, indent=2, ensure_ascii=False)
                print(
                    f"[DONE] {exp_id} | seed={seed} -> Acc={res['accuracy']:.2f}%, "
                    f"F1={res['macro_f1']:.2f}%, eps_max={res.get('epsilon_client_max')}"
                )

            rows.append(
                {
                    "experiment_id": exp_id,
                    "seed": int(seed),
                    "lr": fixed_lr,
                    "epsilon_target": float(eps),
                    "epsilon_client_min": res.get("epsilon_client_min"),
                    "epsilon_client_max": res.get("epsilon_client_max"),
                    "accuracy": float(res["accuracy"]),
                    "macro_f1": float(res["macro_f1"]),
                    "loss": float(res["loss"]),
                    "dynamic_exact_recall_pct": res.get("dynamic_exact_recall_pct"),
                    "static_exact_recall_pct": res.get("static_exact_recall_pct"),
                    "cross_block_leakage_mean_pct": (
                        round(
                            0.5
                            * (
                                float(res.get("dynamic_to_static_leakage_pct", 0.0))
                                + float(res.get("static_to_dynamic_leakage_pct", 0.0))
                            ),
                            2,
                        )
                    ),
                }
            )

    raw_df = pd.DataFrame(rows)
    raw_df.to_csv(out_dir / "lr002_control_raw_10_runs.csv", index=False, encoding="utf-8")

    # Compare against original E4 (lr=0.008) and E6 (lr=0.005)
    orig_df = pd.read_csv(out_dir / "raw_all_35_runs.csv")
    summary_rows = []
    for label, eid, lr_val, eps_val, src_df in [
        ("E4 (orijinal)", "E4", 0.008, 3.0, orig_df),
        ("E4_LR002 (kontrol)", "E4_LR002", 0.002, 3.0, raw_df),
        ("E6 (orijinal)", "E6", 0.005, 8.0, orig_df),
        ("E6_LR002 (kontrol)", "E6_LR002", 0.002, 8.0, raw_df),
    ]:
        sub = src_df[src_df["experiment_id"] == eid]
        summary_rows.append(
            {
                "label": label,
                "experiment_id": eid,
                "lr": lr_val,
                "epsilon_target": eps_val,
                "n_seeds": len(sub),
                "acc_mean": round(float(sub["accuracy"].mean()), 2),
                "acc_std": round(float(sub["accuracy"].std(ddof=1)), 2),
                "f1_mean": round(float(sub["macro_f1"].mean()), 2),
                "f1_std": round(float(sub["macro_f1"].std(ddof=1)), 2),
                "dyn_recall_mean": round(float(sub["dynamic_exact_recall_pct"].mean()), 2),
                "stat_recall_mean": round(float(sub["static_exact_recall_pct"].mean()), 2),
            }
        )

    sum_df = pd.DataFrame(summary_rows)
    sum_df.to_csv(out_dir / "lr002_control_summary.csv", index=False, encoding="utf-8")

    md_lines = [
        "# Öğrenme Oranı Kontrol Deneyi (FP32, 5 Tohum, lr = 0.002 vs Ayarlı DP LR)",
        "",
        "| Koşul | LR | Hedef ε | Test Acc (%) | Macro-F1 (%) | Dinamik Recall (%) | Statik Recall (%) |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for r in summary_rows:
        md_lines.append(
            f"| {r['label']} | `{r['lr']:.3f}` | `{r['epsilon_target']:.1f}` | "
            f"`{r['acc_mean']:.2f} ± {r['acc_std']:.2f}` | `{r['f1_mean']:.2f} ± {r['f1_std']:.2f}` | "
            f"`{r['dyn_recall_mean']:.2f}` | `{r['stat_recall_mean']:.2f}` |"
        )
    (out_dir / "lr002_control_comparison.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    print("\n" + "\n".join(md_lines))


if __name__ == "__main__":
    main()
