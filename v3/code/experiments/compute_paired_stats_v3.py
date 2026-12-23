r"""
FedHAR-Q v3 — Eşleştirilmiş Kuantizasyon Farkları ve %95 Güven Aralığı Analizi.

Mevcut 5 rastgele tohumluk (42, 123, 999, 2024, 777) sonuçları kullanarak
E2–E3, E4–E5 ve E6–E7 çiftleri arasındaki eşleştirilmiş Accuracy ve Macro-F1
farklarını (INT8 − FP32), örneklem standart sapmasını, standart hatayı,
Student-t (df=4, t=2.7764) tabanlı %95 güven aralıklarını ve eşleştirilmiş
t-testi p-değerlerini hesaplar.
"""

from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

V3_ROOT = Path(__file__).resolve().parents[2]
RAW_CSV = V3_ROOT / "result" / "tables" / "raw_all_35_runs.csv"
OUT_CSV = V3_ROOT / "result" / "tables" / "paired_quantization_stats_v3.csv"
OUT_MD = V3_ROOT / "result" / "tables" / "paired_quantization_stats_v3.md"


def main() -> None:
    df = pd.read_csv(RAW_CSV)
    pairs = [
        ("E2", "E3", "DP Yok (∞)"),
        ("E4", "E5", "Sıkı DP (ε_hedef=3.0)"),
        ("E6", "E7", "Ilımlı DP (ε_hedef=8.0)"),
    ]
    rows = []
    for fp32_id, int8_id, regime in pairs:
        a = df[df["experiment_id"] == fp32_id].sort_values("seed").reset_index(drop=True)
        b = df[df["experiment_id"] == int8_id].sort_values("seed").reset_index(drop=True)
        assert list(a["seed"]) == list(b["seed"]), f"Seed uyumsuzluğu: {fp32_id} vs {int8_id}"
        n = len(a)
        df_deg = n - 1
        t_crit = float(stats.t.ppf(0.975, df=df_deg))

        for metric_col, metric_name in [("accuracy", "Test Accuracy (%)"), ("macro_f1", "Macro-F1 (%)")]:
            diff = b[metric_col].to_numpy(dtype=np.float64) - a[metric_col].to_numpy(dtype=np.float64)
            mean_d = float(np.mean(diff))
            sd_d = float(np.std(diff, ddof=1))
            se_d = sd_d / np.sqrt(n)
            ci_low = mean_d - t_crit * se_d
            ci_high = mean_d + t_crit * se_d
            t_stat, p_val = stats.ttest_rel(b[metric_col], a[metric_col])
            w_stat, w_p = (np.nan, np.nan)
            if not np.allclose(diff, 0.0):
                try:
                    w_stat, w_p = stats.wilcoxon(b[metric_col], a[metric_col])
                except ValueError:
                    pass

            rows.append(
                {
                    "pair": f"{int8_id} - {fp32_id}",
                    "regime": regime,
                    "metric": metric_name,
                    "n_seeds": n,
                    "fp32_mean": round(float(a[metric_col].mean()), 4),
                    "int8_mean": round(float(b[metric_col].mean()), 4),
                    "mean_diff_pp": round(mean_d, 4),
                    "sd_diff_pp": round(sd_d, 4),
                    "se_diff_pp": round(se_d, 4),
                    "ci95_low_pp": round(ci_low, 4),
                    "ci95_high_pp": round(ci_high, 4),
                    "t_stat_df4": round(float(t_stat), 4),
                    "p_value_ttest": round(float(p_val), 4),
                    "p_value_wilcoxon": round(float(w_p), 4) if pd.notna(w_p) else None,
                    "per_seed_diffs": ";".join(f"{x:+.2f}" for x in diff),
                }
            )

    out_df = pd.DataFrame(rows)
    out_df.to_csv(OUT_CSV, index=False, encoding="utf-8")

    md_lines = [
        "# Eşleştirilmiş Kuantizasyon Farkları (INT8 − FP32, n = 5 tohum, df = 4)",
        "",
        "| Çift | Rejim | Metrik | Ort. Fark (pp) | Std. Sapma | %95 GA (t, df=4) | t-istat. | p (eşl. t) | Seed Farkları |",
        "| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |",
    ]
    for r in rows:
        md_lines.append(
            f"| `{r['pair']}` | {r['regime']} | {r['metric']} | "
            f"`{r['mean_diff_pp']:+.3f}` | `{r['sd_diff_pp']:.3f}` | "
            f"`[{r['ci95_low_pp']:+.3f}, {r['ci95_high_pp']:+.3f}]` | "
            f"`{r['t_stat_df4']:+.3f}` | `{r['p_value_ttest']:.4f}` | `{r['per_seed_diffs']}` |"
        )
    OUT_MD.write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    print(OUT_MD.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
