r"""
FedHAR-Q v3 — Eğitimden Bağımsız Sabit Normalizasyon Kontrol Deneyi (Duyarlılık Analizi).

Mevcut v3 model ve sonuçlarını HİÇ DEĞİŞTİRMEDEN:
1. Z-skor istatistiklerinin yalnızca 17 eğitim katılımcısından hesaplandığını assert ile doğrular.
2. Eğitim, doğrulama veya test verisinden HİÇBİR istatistik çıkarmayan saf fiziksel birim
   sabit normalizasyonu (mean = 0.0, std = 1.0; ivmeölçer g, jiroskop rad/s) ile
   E4 (eps=3.0, dp_lr=0.008) ve E6 (eps=8.0, dp_lr=0.005) koşullarını 5'er tohumla
   (toplam 10 FP32 koşu) çalıştırır.
3. Mevcut Z-skor sonuçlarıyla eşleştirilmiş farkları (Accuracy, Macro-F1, dinamik/statik recall)
   hesaplayıp `v3/result/tables/fixed_norm_control_comparison.md` dosyasına kaydeder.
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
from scipy import stats

from configs.config_loader import get_path, load_config
from data.preprocessing import _load_raw_split, prepare_subject_wise_data
from federated.server import run_federated_training


def _verify_train_only_zscore(cfg: Dict[str, Any]) -> None:
    sd = prepare_subject_wise_data(
        raw_dir=cfg["data"]["raw_dir"],
        val_subjects_count=int(cfg["data"]["val_subjects_count"]),
        split_seed=42,
        normalize=True,
    )
    assert set(sd.train_subject_ids).isdisjoint(sd.val_subject_ids)
    assert set(sd.train_subject_ids).isdisjoint(sd.test_subject_ids)
    assert set(sd.val_subject_ids).isdisjoint(sd.test_subject_ids)

    raw_dir = get_path(cfg["data"]["raw_dir"]) / "UCI HAR Dataset"
    X_tf, _, s_tf = _load_raw_split(raw_dir, "train")
    mask = np.isin(s_tf, sd.train_subject_ids)
    re_mean = X_tf[mask].mean(axis=(0, 2), keepdims=True).astype(np.float32)
    re_std = (X_tf[mask].std(axis=(0, 2), keepdims=True) + 1e-8).astype(np.float32)

    assert np.max(np.abs(sd.channel_mean - re_mean)) == 0.0
    assert np.max(np.abs(sd.channel_std - re_std)) == 0.0
    print("[DOĞRULAMA OK] Z-score istatistikleri birebir YALNIZCA 17 eğitim katılımcısından hesaplanmış.")


def _block_stats_from_cm(cm_list: List[List[int]]) -> Dict[str, float]:
    cm = np.array(cm_list, dtype=np.float64)
    dyn_n = float(cm[:3].sum())
    stat_n = float(cm[3:].sum())
    dyn_r = 100.0 * float(np.trace(cm[:3, :3])) / dyn_n
    stat_r = 100.0 * float(np.trace(cm[3:, 3:])) / stat_n
    leak = 100.0 * 0.5 * (float(cm[:3, 3:].sum()) / dyn_n + float(cm[3:, :3].sum()) / stat_n)
    return {"dyn_recall": round(dyn_r, 2), "stat_recall": round(stat_r, 2), "cross_leak": round(leak, 2)}


def main() -> None:
    cfg = load_config()
    _verify_train_only_zscore(cfg)

    seeds = [int(s) for s in cfg["project"]["seeds"]]
    eps_1 = float(cfg["privacy"]["epsilon_1"])
    eps_2 = float(cfg["privacy"]["epsilon_2"])
    dp_lr_1 = float(cfg["privacy"].get("dp_lr_eps1", 0.008))
    dp_lr_2 = float(cfg["privacy"].get("dp_lr_eps2", 0.005))

    # Veri bağımsız sabit normalizasyon: mean=0.0, std=1.0 (ham fiziksel g ve rad/s birimleri)
    split_fixed = prepare_subject_wise_data(
        raw_dir=cfg["data"]["raw_dir"],
        val_subjects_count=int(cfg["data"]["val_subjects_count"]),
        split_seed=42,
        normalize=False,
    )

    out_dir = get_path("result/tables")
    out_dir.mkdir(parents=True, exist_ok=True)
    log_dir = get_path("result/logs/fixed_norm_control")
    log_dir.mkdir(parents=True, exist_ok=True)

    rows: List[Dict[str, Any]] = []
    for exp_id, eps, lr_val in [
        ("E4_FIXNORM", eps_1, dp_lr_1),
        ("E6_FIXNORM", eps_2, dp_lr_2),
    ]:
        for seed in seeds:
            cache_file = log_dir / f"{exp_id}_seed{seed}.json"
            if cache_file.exists():
                with open(cache_file, "r", encoding="utf-8") as f:
                    res = json.load(f)
                print(f"[CACHE] {exp_id} | seed={seed} -> Acc={res['accuracy']:.2f}%, F1={res['macro_f1']:.2f}%")
            else:
                print(f"\n[RUN] {exp_id} (fixed mean=0, std=1; eps={eps}, lr={lr_val}) | seed={seed}")
                res = run_federated_training(
                    experiment_id=exp_id,
                    seed=seed,
                    dp_config={"enabled": True, "target_epsilon": eps, "dp_lr": lr_val},
                    split_data=split_fixed,
                    verbose=False,
                )
                with open(cache_file, "w", encoding="utf-8") as f:
                    json.dump(res, f, indent=2, ensure_ascii=False)
                print(
                    f"[DONE] {exp_id} | seed={seed} -> Acc={res['accuracy']:.2f}%, "
                    f"F1={res['macro_f1']:.2f}%, eps_max={res.get('epsilon_client_max')}"
                )

            bs = _block_stats_from_cm(res["confusion_matrix"])
            rows.append(
                {
                    "experiment_id": exp_id,
                    "seed": int(seed),
                    "normalization": "fixed_0_1_raw_units",
                    "lr": float(lr_val),
                    "epsilon_target": float(eps),
                    "epsilon_client_max": res.get("epsilon_client_max"),
                    "accuracy": float(res["accuracy"]),
                    "macro_f1": float(res["macro_f1"]),
                    "loss": float(res["loss"]),
                    "dynamic_exact_recall_pct": bs["dyn_recall"],
                    "static_exact_recall_pct": bs["stat_recall"],
                    "cross_block_leakage_mean_pct": bs["cross_leak"],
                }
            )

    raw_df = pd.DataFrame(rows)
    raw_df.to_csv(out_dir / "fixed_norm_control_raw_10_runs.csv", index=False, encoding="utf-8")

    orig_df = pd.read_csv(out_dir / "raw_all_35_runs.csv")
    sum_rows = []
    pair_lines = []
    for base_id, fix_id, eps_val, lr_val in [
        ("E4", "E4_FIXNORM", eps_1, dp_lr_1),
        ("E6", "E6_FIXNORM", eps_2, dp_lr_2),
    ]:
        a = orig_df[orig_df["experiment_id"] == base_id].sort_values("seed").reset_index(drop=True)
        b = raw_df[raw_df["experiment_id"] == fix_id].sort_values("seed").reset_index(drop=True)
        assert list(a["seed"]) == list(b["seed"])

        for label, df_sub in [(f"{base_id} (Z-score, train-only)", a), (f"{fix_id} (sabit 0/1, veri bağımsız)", b)]:
            leak_col = (
                df_sub["cross_block_leakage_mean_pct"]
                if "cross_block_leakage_mean_pct" in df_sub.columns
                else 0.5 * (df_sub["dynamic_to_static_leakage_pct"] + df_sub["static_to_dynamic_leakage_pct"])
            )
            sum_rows.append(
                {
                    "label": label,
                    "eps_target": eps_val,
                    "lr": lr_val,
                    "acc_mean": round(float(df_sub["accuracy"].mean()), 2),
                    "acc_std": round(float(df_sub["accuracy"].std(ddof=1)), 2),
                    "f1_mean": round(float(df_sub["macro_f1"].mean()), 2),
                    "f1_std": round(float(df_sub["macro_f1"].std(ddof=1)), 2),
                    "dyn_mean": round(float(df_sub["dynamic_exact_recall_pct"].mean()), 2),
                    "stat_mean": round(float(df_sub["static_exact_recall_pct"].mean()), 2),
                    "leak_mean": round(float(leak_col.mean()), 2),
                }
            )

        diff_acc = b["accuracy"].to_numpy() - a["accuracy"].to_numpy()
        diff_f1 = b["macro_f1"].to_numpy() - a["macro_f1"].to_numpy()
        t_crit = float(stats.t.ppf(0.975, df=len(diff_acc) - 1))
        for mname, diff in [("Acc", diff_acc), ("Macro-F1", diff_f1)]:
            md = float(diff.mean())
            sd = float(diff.std(ddof=1))
            se = sd / np.sqrt(len(diff))
            _, pval = stats.ttest_rel(b["accuracy"] if mname == "Acc" else b["macro_f1"],
                                        a["accuracy"] if mname == "Acc" else a["macro_f1"])
            pair_lines.append(
                f"| `{fix_id} - {base_id}` | {mname} | `{md:+.2f} ± {sd:.2f}` | "
                f"`[{md - t_crit*se:+.2f}, {md + t_crit*se:+.2f}]` | `{pval:.4f}` |"
            )

    pd.DataFrame(sum_rows).to_csv(out_dir / "fixed_norm_control_summary.csv", index=False, encoding="utf-8")

    md = [
        "# Eğitimden Bağımsız Sabit Normalizasyon Kontrol Deneyi (FP32, 5 Tohum, mean=0 / std=1)",
        "",
        "| Koşul | Hedef ε | LR | Test Acc (%) | Macro-F1 (%) | Dinamik Recall | Statik Recall | Çapraz Sızma |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for r in sum_rows:
        md.append(
            f"| {r['label']} | `{r['eps_target']:.1f}` | `{r['lr']:.3f}` | "
            f"`{r['acc_mean']:.2f} ± {r['acc_std']:.2f}` | `{r['f1_mean']:.2f} ± {r['f1_std']:.2f}` | "
            f"`{r['dyn_mean']:.2f}` | `{r['stat_mean']:.2f}` | `{r['leak_mean']:.2f}` |"
        )
    md += [
        "",
        "## Eşleştirilmiş Farklar (Sabit 0/1 − Train-Only Z-score, n = 5, df = 4)",
        "",
        "| Çift | Metrik | Ort. Fark ± SD (pp) | %95 GA | p (eşl. t) |",
        "| :---: | :---: | :---: | :---: | :---: |",
    ] + pair_lines
    (out_dir / "fixed_norm_control_comparison.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n" + "\n".join(md))


if __name__ == "__main__":
    main()
