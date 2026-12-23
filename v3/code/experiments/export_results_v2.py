r"""
FedHAR-Q v2 Sonuç Tabloları, E1–E7 Tüm Koşullar İçin Confusion Matrix Analizi ve
Görsel Üretim Modülü (`v2/code/experiments/export_results_v2.py`).

5 rastgele tohum (`42, 123, 999, 2024, 777` = 35 koşu) üzerinden:
1. Ana özet tabloları (`summary_mean_std.csv`, `summary_table_markdown.md`, `ieee_results_table.tex`),
2. Tüm E1–E7 koşulları için 5 tohum birleştirilmiş (7 × 2.947 × 5 = 14.735 tahmin/koşul) ham ve
   satır-normalize (%) `6x6` Confusion Matrix CSV tablosunu (`confusion_matrices_all_E1_E7.csv`),
3. Dinamik (Yürüme/Merdiven) vs. Statik (Oturma/Ayakta/Uzanma) `3x3` blok içi ve bloklar arası
   karışma özet tablosunu (`dynamic_vs_static_confusion_summary.csv`),
4. Türkçe (`v2/paper/figures/` ve `v2/result/plots/`) ve İngilizce (`v2/paper/figures-english/`)
   600 DPI `.png` + vektörel `.pdf` ve `.eps` formatlarında 5 akademik şekli (`fig1`..`fig5`,
   tüm E1–E7 Confusion Matrix ızgarası dahil!) üretir.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

CODE_DIR = Path(__file__).resolve().parents[1]
if str(CODE_DIR) not in sys.path:
    sys.path.insert(0, str(CODE_DIR))

import matplotlib
matplotlib.use("Agg")
import matplotlib.patches as patches
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from configs.config_loader import get_path, load_config
from data.preprocessing import ACTIVITY_NAMES
from evaluation.metrics import compute_dynamic_static_confusion_stats

EXPERIMENT_ORDER = ["E1", "E2", "E3", "E4", "E5", "E6", "E7"]

SHORT_ACT_TR = ["YÜRÜ", "M.ÇIK", "M.İN", "OTUR", "AYAK", "UZAN"]
SHORT_ACT_EN = ["WALK", "UP", "DOWN", "SIT", "STAND", "LAY"]

EXP_LABELS_EN = {
    "E1": "E1: Central\n(No DP, FP32)",
    "E2": "E2: FL\n(No DP, FP32)",
    "E3": "E3: FL\n(No DP, INT8)",
    "E4": "E4: FL\n($\\varepsilon_1$=3.0, FP32)",
    "E5": "E5: FL\n($\\varepsilon_1$=3.0, INT8)",
    "E6": "E6: FL\n($\\varepsilon_2$=8.0, FP32)",
    "E7": "E7: FL\n($\\varepsilon_2$=8.0, INT8)",
}


def load_all_v2_logs(seeds: List[int] | None = None) -> List[Dict[str, Any]]:
    cfg = load_config()
    if seeds is None:
        seeds = [int(s) for s in cfg["project"]["seeds"]]

    logs: List[Dict[str, Any]] = []
    for exp_id in EXPERIMENT_ORDER:
        for seed in seeds:
            p = get_path(f"result/logs/{exp_id}_seed{seed}.json")
            if p.exists():
                with open(p, "r", encoding="utf-8") as f:
                    logs.append(json.load(f))
    return logs


def generate_summary_and_confusion_tables(
    logs: List[Dict[str, Any]],
) -> Tuple[pd.DataFrame, Dict[str, np.ndarray], pd.DataFrame]:
    rows = []
    cm_sums: Dict[str, np.ndarray] = {e: np.zeros((6, 6), dtype=np.int64) for e in EXPERIMENT_ORDER}

    for r in logs:
        eid = r["experiment_id"]
        cm_arr = np.asarray(r["confusion_matrix"], dtype=np.int64)
        cm_sums[eid] += cm_arr
        brk = r.get("dynamic_static_breakdown") or compute_dynamic_static_confusion_stats(cm_arr)

        row = {
            "experiment_id": eid,
            "seed": r["seed"],
            "training_mode": r["training_mode"],
            "privacy": r["privacy"],
            "epsilon_target": r.get("epsilon_target"),
            "epsilon_spent": r.get("epsilon_spent"),
            "epsilon_spent_at_best_round": r.get("epsilon_spent_at_best_round"),
            "delta": r.get("delta"),
            "noise_multiplier": r.get("noise_multiplier"),
            "representation": r["representation"],
            "calibration_source": r.get("calibration_source", "N/A"),
            "accuracy": float(r["accuracy"]),
            "macro_f1": float(r["macro_f1"]),
            "loss": float(r["loss"]),
            "model_size_kb": float(r["model_size_kb"]),
            "latency_mean_ms": float(r["latency_mean_ms"]),
            "peak_inference_footprint_kb": float(r["peak_inference_footprint_kb"]),
            "total_comm_mb": float(r["total_comm_mb"]),
            **brk,
        }
        for act_name, f1_val in r.get("per_class_f1", {}).items():
            row[f"f1_{act_name}"] = float(f1_val)
        rows.append(row)

    df = pd.DataFrame(rows)
    tables_dir = get_path("result/tables")
    tables_dir.mkdir(parents=True, exist_ok=True)

    summary_rows = []
    dyn_stat_rows = []

    for exp_id in EXPERIMENT_ORDER:
        sub = df[df["experiment_id"] == exp_id]
        if sub.empty:
            continue
        first = sub.iloc[0]
        n_seeds = len(sub)

        acc_mean, acc_std = sub["accuracy"].mean(), sub["accuracy"].std(ddof=1)
        f1_mean, f1_std = sub["macro_f1"].mean(), sub["macro_f1"].std(ddof=1)
        size_mean = sub["model_size_kb"].mean()
        lat_mean, lat_std = sub["latency_mean_ms"].mean(), sub["latency_mean_ms"].std(ddof=1)
        mem_mean = sub["peak_inference_footprint_kb"].mean()
        comm_mean = sub["total_comm_mb"].mean()

        eps_spent = first["epsilon_spent"]
        eps_str = f"{eps_spent:.2f}" if pd.notna(eps_spent) and eps_spent is not None else "∞ (Yok)"
        sigma_val = first["noise_multiplier"]
        sigma_str = f"{sigma_val:.2f}" if pd.notna(sigma_val) and sigma_val is not None else "-"

        s_row: Dict[str, Any] = {
            "experiment_id": exp_id,
            "training_mode": first["training_mode"],
            "privacy": first["privacy"],
            "epsilon_spent": eps_str,
            "noise_multiplier": sigma_str,
            "representation": first["representation"],
            "calibration_source": first["calibration_source"],
            "n_seeds": n_seeds,
            "acc_mean": round(float(acc_mean), 2),
            "acc_std": round(float(acc_std), 2),
            "accuracy_formatted": f"{acc_mean:.2f} ± {acc_std:.2f}",
            "f1_mean": round(float(f1_mean), 2),
            "f1_std": round(float(f1_std), 2),
            "macro_f1_formatted": f"{f1_mean:.2f} ± {f1_std:.2f}",
            "model_size_kb": round(float(size_mean), 2),
            "latency_mean_ms": round(float(lat_mean), 4),
            "latency_std_ms": round(float(lat_std), 4),
            "latency_formatted": f"{lat_mean:.3f} ± {lat_std:.3f}",
            "peak_memory_kb": round(float(mem_mean), 2),
            "fl_comm_mb": round(float(comm_mean), 2),
        }

        for act_name in ACTIVITY_NAMES.values():
            col = f"f1_{act_name}"
            if col in sub.columns:
                s_row[f"{col}_mean"] = round(float(sub[col].mean()), 2)
                s_row[f"{col}_std"] = round(float(sub[col].std(ddof=1)), 2)

        summary_rows.append(s_row)

        agg_brk = compute_dynamic_static_confusion_stats(cm_sums[exp_id])
        dyn_stat_rows.append(
            {
                "experiment_id": exp_id,
                "privacy": first["privacy"],
                "representation": first["representation"],
                "n_seeds": n_seeds,
                "total_test_predictions": int(cm_sums[exp_id].sum()),
                "dynamic_exact_recall_mean": round(float(sub["dynamic_exact_recall_pct"].mean()), 2),
                "dynamic_exact_recall_std": round(float(sub["dynamic_exact_recall_pct"].std(ddof=1)), 2),
                "dynamic_intra_confusion_mean": round(float(sub["dynamic_intra_block_confusion_pct"].mean()), 2),
                "dynamic_to_static_leakage_mean": round(float(sub["dynamic_to_static_leakage_pct"].mean()), 2),
                "static_exact_recall_mean": round(float(sub["static_exact_recall_pct"].mean()), 2),
                "static_exact_recall_std": round(float(sub["static_exact_recall_pct"].std(ddof=1)), 2),
                "static_intra_confusion_mean": round(float(sub["static_intra_block_confusion_pct"].mean()), 2),
                "static_to_dynamic_leakage_mean": round(float(sub["static_to_dynamic_leakage_pct"].mean()), 2),
                **{f"pooled_{k}": v for k, v in agg_brk.items()},
            }
        )

    df_summary = pd.DataFrame(summary_rows)
    df_dyn_stat = pd.DataFrame(dyn_stat_rows)

    df_summary.to_csv(tables_dir / "summary_mean_std.csv", index=False)
    df_dyn_stat.to_csv(tables_dir / "dynamic_vs_static_confusion_summary.csv", index=False)

    # Tüm E1–E7 birleştirilmiş 6x6 Confusion Matrix CSV kaydı
    cm_flat_rows = []
    act_list = [ACTIVITY_NAMES[i] for i in range(6)]
    for eid in EXPERIMENT_ORDER:
        mat = cm_sums[eid]
        row_sums = np.maximum(mat.sum(axis=1, keepdims=True), 1)
        norm_mat = (100.0 * mat / row_sums)
        for true_i, true_name in enumerate(act_list):
            entry: Dict[str, Any] = {
                "experiment_id": eid,
                "true_class": true_name,
                "total_true_count_5seeds": int(mat[true_i].sum()),
            }
            for pred_j, pred_name in enumerate(act_list):
                entry[f"count_{pred_name}"] = int(mat[true_i, pred_j])
                entry[f"pct_{pred_name}"] = round(float(norm_mat[true_i, pred_j]), 2)
            cm_flat_rows.append(entry)
    pd.DataFrame(cm_flat_rows).to_csv(tables_dir / "confusion_matrices_all_E1_E7.csv", index=False)

    # Markdown özet raporu
    n_s = int(df_summary["n_seeds"].iloc[0]) if not df_summary.empty else 5
    md_lines = [
        f"# FedHAR-Q v2 — Deney Matrisi Sonuç Tabloları ({n_s} Tohum Ortalama ± Standart Sapma)",
        "",
        "## Tablo 1: Ana Karşılaştırma Tablosu (E1–E7, `val_proxy` Saf Post-Processing INT8)",
        "",
        "| Kod | Eğitim Modu | Gizlilik (DP) | Harcanan $\\varepsilon$ ($\\delta=10^{-4}$) | $\\sigma$ | Temsil | Accuracy (%) | Macro-F1 (%) | Boyut (KB) | Gecikme (ms) | Tepe Bellek (KB) | FL İletişim (MB) |",
        "| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for _, r in df_summary.iterrows():
        md_lines.append(
            f"| **{r['experiment_id']}** | {r['training_mode']} | {r['privacy']} | "
            f"{r['epsilon_spent']} | {r['noise_multiplier']} | **{r['representation']}** | "
            f"**{r['accuracy_formatted']}** | **{r['macro_f1_formatted']}** | "
            f"{r['model_size_kb']:.2f} | {r['latency_formatted']} | "
            f"{r['peak_memory_kb']:.2f} | {r['fl_comm_mb']:.2f} |"
        )

    md_lines.extend(
        [
            "",
            f"## Tablo 2: Aktivite Sınıfı Bazında F1 Skorları ({n_s} Tohum Ortalama ± Std %)",
            "",
            "| Kod | Koşul | WALKING | WALKING_UPSTAIRS | WALKING_DOWNSTAIRS | SITTING | STANDING | LAYING |",
            "| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
        ]
    )
    for _, r in df_summary.iterrows():
        md_lines.append(
            f"| **{r['experiment_id']}** | {r['privacy']} ({r['representation']}) | "
            f"{r['f1_WALKING_mean']:.2f} ± {r['f1_WALKING_std']:.2f} | "
            f"{r['f1_WALKING_UPSTAIRS_mean']:.2f} ± {r['f1_WALKING_UPSTAIRS_std']:.2f} | "
            f"{r['f1_WALKING_DOWNSTAIRS_mean']:.2f} ± {r['f1_WALKING_DOWNSTAIRS_std']:.2f} | "
            f"{r['f1_SITTING_mean']:.2f} ± {r['f1_SITTING_std']:.2f} | "
            f"{r['f1_STANDING_mean']:.2f} ± {r['f1_STANDING_std']:.2f} | "
            f"{r['f1_LAYING_mean']:.2f} ± {r['f1_LAYING_std']:.2f} |"
        )

    md_lines.extend(
        [
            "",
            f"## Tablo 3: Dinamik vs. Statik Aktivite Blokları Karmaşıklık Ayrıştırması ({n_s} Tohum Ort. %)",
            "",
            "| Kod | Koşul | Dinamik Doğru Tanıma (%) | Dinamik Grup-İçi Karışma (%) | Dinamik→Statik Sızma (%) | Statik Doğru Tanıma (%) | Statik Grup-İçi Karışma (%) | Statik→Dinamik Sızma (%) |",
            "| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
        ]
    )
    for _, r in df_dyn_stat.iterrows():
        md_lines.append(
            f"| **{r['experiment_id']}** | {r['privacy']} ({r['representation']}) | "
            f"**{r['dynamic_exact_recall_mean']:.2f} ± {r['dynamic_exact_recall_std']:.2f}** | "
            f"{r['dynamic_intra_confusion_mean']:.2f} | {r['dynamic_to_static_leakage_mean']:.2f} | "
            f"**{r['static_exact_recall_mean']:.2f} ± {r['static_exact_recall_std']:.2f}** | "
            f"{r['static_intra_confusion_mean']:.2f} | {r['static_to_dynamic_leakage_mean']:.2f} |"
        )

    (tables_dir / "summary_table_markdown.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    # IEEE LaTeX Tablosu
    tex_lines = [
        f"% FedHAR-Q v2 IEEE Konferans Bildirisi Ana Sonuç Tablosu ({n_s} Tohum)",
        "\\begin{table*}[htbp]",
        "\\centering",
        f"\\caption{{UCI HAR Test Kümesi Üzerinde Diferansiyel Gizlilik ve INT8 Kuantizasyon Sonuçları ({n_s} Tohum Ortalama $\\pm$ Std)}}",
        "\\label{tab:main_results_v2}",
        "\\begin{tabular}{llcccccccccc}",
        "\\hline",
        "\\textbf{Kod} & \\textbf{Eğitim} & \\textbf{Gizlilik} & $\\boldsymbol{\\varepsilon}$ ($\\delta=10^{-4}$) & $\\boldsymbol{\\sigma}$ & \\textbf{Temsil} & \\textbf{Accuracy (\\%)} & \\textbf{Macro-F1 (\\%)} & \\textbf{Boyut (KB)} & \\textbf{Bellek (KB)} & \\textbf{Gecikme (ms)} & \\textbf{İletişim (MB)} \\\\",
        "\\hline",
    ]
    for _, r in df_summary.iterrows():
        eps_tex = f"${r['epsilon_spent']}$" if "∞" not in str(r["epsilon_spent"]) else "$\\infty$"
        tex_lines.append(
            f"{r['experiment_id']} & {r['training_mode']} & {r['privacy']} & {eps_tex} & "
            f"{r['noise_multiplier']} & {r['representation']} & "
            f"${r['acc_mean']:.2f} \\pm {r['acc_std']:.2f}$ & ${r['f1_mean']:.2f} \\pm {r['f1_std']:.2f}$ & "
            f"{r['model_size_kb']:.2f} & {r['peak_memory_kb']:.2f} & "
            f"${r['latency_mean_ms']:.3f} \\pm {r['latency_std_ms']:.3f}$ & {r['fl_comm_mb']:.2f} \\\\"
        )
    tex_lines.extend(["\\hline", "\\end{tabular}", "\\end{table*}"])
    (tables_dir / "ieee_results_table.tex").write_text("\n".join(tex_lines) + "\n", encoding="utf-8")

    return df_summary, cm_sums, df_dyn_stat


def _render_figure_suite(
    logs: List[Dict[str, Any]],
    df_summary: pd.DataFrame,
    cm_sums: Dict[str, np.ndarray],
    df_dyn_stat: pd.DataFrame,
    lang: str,
    out_dirs: List[Path],
) -> List[Path]:
    sns.set_theme(style="whitegrid", context="paper", font_scale=1.22)
    for d in out_dirs:
        d.mkdir(parents=True, exist_ok=True)
    saved: List[Path] = []
    n_seeds = int(df_summary["n_seeds"].iloc[0]) if not df_summary.empty else 5
    is_tr = lang == "tr"

    def _save(fig: plt.Figure, basename: str) -> None:
        for idx, folder in enumerate(out_dirs):
            png_p = folder / f"{basename}.png"
            pdf_p = folder / f"{basename}.pdf"
            eps_p = folder / f"{basename}.eps"
            fig.savefig(png_p, dpi=600, bbox_inches="tight")
            fig.savefig(pdf_p, bbox_inches="tight")
            fig.savefig(eps_p, format="eps", bbox_inches="tight")
            if idx == 0:
                saved.append(png_p)
        plt.close(fig)

    # -------------------------------------------------------------------------
    # FIG 1: Accuracy & Macro-F1 Bar Chart
    # -------------------------------------------------------------------------
    fig1, ax1 = plt.subplots(figsize=(10.2, 4.6))
    x = np.arange(len(df_summary))
    width = 0.36
    b1 = ax1.bar(
        x - width / 2, df_summary["acc_mean"], width, yerr=df_summary["acc_std"],
        capsize=4, label="Test Accuracy (%)", color="#1f77b4", edgecolor="black", alpha=0.9,
    )
    b2 = ax1.bar(
        x + width / 2, df_summary["f1_mean"], width, yerr=df_summary["f1_std"],
        capsize=4, label="Test Macro-F1 (%)", color="#ff7f0e", edgecolor="black", alpha=0.9,
    )
    ax1.set_xticks(x)
    ax1.set_xticklabels([EXP_LABELS_EN[e] for e in df_summary["experiment_id"]])
    ax1.set_ylabel("Başarım (%)" if is_tr else "Score (%)")
    ax1.set_ylim(45, 103)
    ax1.set_title(
        f"E1–E7 Test Accuracy ve Macro-F1 Karşılaştırması ({n_seeds} Tohum Ort. ± Std)"
        if is_tr
        else f"Test Accuracy and Macro-F1 Across Conditions E1–E7 ({n_seeds}-Seed Mean ± Std)",
        fontweight="bold",
    )
    ax1.legend(loc="upper right", frameon=True)
    for b in b1:
        h = b.get_height()
        ax1.annotate(
            f"{h:.1f}%", xy=(b.get_x() + b.get_width() / 2, h + 1.1),
            ha="center", va="bottom", fontsize=9.2, fontweight="bold",
        )
    for b in b2:
        h = b.get_height()
        ax1.annotate(
            f"{h:.1f}%", xy=(b.get_x() + b.get_width() / 2, h + 1.1),
            ha="center", va="bottom", fontsize=9.2,
        )
    fig1.tight_layout()
    _save(fig1, "fig1_accuracy_f1_comparison")

    # -------------------------------------------------------------------------
    # FIG 2: Federated Convergence & Per-Client RDP Budget Growth
    # -------------------------------------------------------------------------
    fig2, (ax2a, ax2b) = plt.subplots(1, 2, figsize=(11.2, 4.4))
    colors = {"E2": "#2ca02c", "E6": "#1f77b4", "E4": "#d62728"}
    df_idx = df_summary.set_index("experiment_id")
    s6 = df_idx.loc["E6", "noise_multiplier"]
    s4 = df_idx.loc["E4", "noise_multiplier"]
    titles = {
        "E2": "E2: FL (DP Yok, $\\varepsilon=\\infty$)" if is_tr else "E2: FL (No DP, $\\varepsilon=\\infty$)",
        "E6": f"E6: FL (DP $\\varepsilon_2=8.0, \\bar{{\\sigma}}={s6}$)",
        "E4": f"E4: FL (DP $\\varepsilon_1=3.0, \\bar{{\\sigma}}={s4}$)",
    }
    for exp_id in ("E2", "E6", "E4"):
        exp_logs = [l for l in logs if l["experiment_id"] == exp_id and "history" in l]
        if not exp_logs:
            continue
        rounds = [h["round"] for h in exp_logs[0]["history"]]
        val_f1_mat = np.array([[h["val_macro_f1"] for h in l["history"]] for l in exp_logs])
        mean_c = val_f1_mat.mean(axis=0)
        std_c = val_f1_mat.std(axis=0)
        ax2a.plot(rounds, mean_c, label=titles[exp_id], color=colors[exp_id], linewidth=2.2)
        ax2a.fill_between(rounds, mean_c - std_c, mean_c + std_c, color=colors[exp_id], alpha=0.18)

        if exp_id in ("E6", "E4"):
            eps_max = [h["epsilon_spent"] for h in exp_logs[0]["history"]]
            eps_min = [h.get("epsilon_client_min", h["epsilon_spent"]) for h in exp_logs[0]["history"]]
            ax2b.plot(rounds, eps_max, marker=".", label=titles[exp_id], color=colors[exp_id], linewidth=2.2)
            ax2b.fill_between(rounds, eps_min, eps_max, color=colors[exp_id], alpha=0.20)

    ax2a.set_xlabel("Federatif İletişim Turu" if is_tr else "Communication Round")
    ax2a.set_ylabel("Doğrulama Macro-F1 (%)" if is_tr else "Validation Macro-F1 (%)")
    ax2a.set_title(
        f"(a) Federatif Yakınsama Eğrileri ({n_seeds} Tohum)" if is_tr else f"(a) Federated Convergence ({n_seeds} Seeds)",
        fontweight="bold",
    )
    ax2a.set_ylim(25, 102)
    ax2a.legend(loc="lower right")

    ax2b.axhline(8.0, color="#1f77b4", linestyle=":", alpha=0.75, label="Hedef $\\varepsilon_2 = 8.0$" if is_tr else "Target $\\varepsilon_2 = 8.0$")
    ax2b.axhline(3.0, color="#d62728", linestyle=":", alpha=0.75, label="Hedef $\\varepsilon_1 = 3.0$" if is_tr else "Target $\\varepsilon_1 = 3.0$")
    ax2b.set_xlabel("Federatif İletişim Turu" if is_tr else "Communication Round")
    ax2b.set_ylabel("Harcanan Kümülatif Bütçe ($\\varepsilon_k$)" if is_tr else "Cumulative Privacy Budget ($\\varepsilon_k$)")
    ax2b.set_title(
        "(b) 17 İstemci Rényi DP ($\\delta=10^{-4}$) Bütçe Doğrulaması"
        if is_tr
        else "(b) 17-Client Rényi DP ($\\delta=10^{-4}$) Budget Verification",
        fontweight="bold",
    )
    ax2b.legend(loc="upper left")
    fig2.tight_layout()
    _save(fig2, "fig2_convergence_and_epsilon_curves")

    # -------------------------------------------------------------------------
    # FIG 3: DP x INT8 Quantization Interaction
    # -------------------------------------------------------------------------
    fig3, (ax3a, ax3b) = plt.subplots(1, 2, figsize=(10.8, 4.3))
    regimes = (
        ["Gizliliksiz\n(DP Yok, $\\varepsilon=\\infty$)", "Ilımlı DP\n($\\varepsilon_2 = 8.0$)", "Sıkı DP\n($\\varepsilon_1 = 3.0$)"]
        if is_tr
        else ["Non-Private\n(No DP, $\\varepsilon=\\infty$)", "Moderate DP\n($\\varepsilon_2 = 8.0$)", "Strict DP\n($\\varepsilon_1 = 3.0$)"]
    )
    fp32_ids = ["E2", "E6", "E4"]
    int8_ids = ["E3", "E7", "E5"]
    fp32_sz = df_idx.loc["E2", "model_size_kb"]
    int8_sz = df_idx.loc["E3", "model_size_kb"]
    rx = np.arange(len(regimes))

    ax3a.errorbar(
        rx, [df_idx.loc[i, "acc_mean"] for i in fp32_ids], yerr=[df_idx.loc[i, "acc_std"] for i in fp32_ids],
        marker="o", linewidth=2.2, markersize=8, capsize=5, label=f"FP32 ({fp32_sz:.2f} KB)", color="#1f77b4",
    )
    ax3a.errorbar(
        rx, [df_idx.loc[i, "acc_mean"] for i in int8_ids], yerr=[df_idx.loc[i, "acc_std"] for i in int8_ids],
        marker="s", linestyle="--", linewidth=2.2, markersize=8, capsize=5, label=f"INT8 PTQ ({int8_sz:.2f} KB)", color="#d62728",
    )
    ax3a.set_xticks(rx)
    ax3a.set_xticklabels(regimes)
    ax3a.set_ylabel("Test Accuracy (%)")
    ax3a.set_title(
        "(a) Gizlilik Rejimi × Kuantizasyon (Accuracy)" if is_tr else "(a) Privacy Regime × Quantization (Accuracy)",
        fontweight="bold",
    )
    ax3a.set_ylim(50, 98)
    ax3a.legend(loc="upper right")

    ax3b.errorbar(
        rx, [df_idx.loc[i, "f1_mean"] for i in fp32_ids], yerr=[df_idx.loc[i, "f1_std"] for i in fp32_ids],
        marker="o", linewidth=2.2, markersize=8, capsize=5, label=f"FP32 ({fp32_sz:.2f} KB)", color="#1f77b4",
    )
    ax3b.errorbar(
        rx, [df_idx.loc[i, "f1_mean"] for i in int8_ids], yerr=[df_idx.loc[i, "f1_std"] for i in int8_ids],
        marker="s", linestyle="--", linewidth=2.2, markersize=8, capsize=5, label=f"INT8 PTQ ({int8_sz:.2f} KB)", color="#d62728",
    )
    ax3b.set_xticks(rx)
    ax3b.set_xticklabels(regimes)
    ax3b.set_ylabel("Test Macro-F1 (%)")
    ax3b.set_title(
        "(b) Gizlilik Rejimi × Kuantizasyon (Macro-F1)" if is_tr else "(b) Privacy Regime × Quantization (Macro-F1)",
        fontweight="bold",
    )
    ax3b.set_ylim(50, 98)
    ax3b.legend(loc="upper right")
    fig3.tight_layout()
    _save(fig3, "fig3_dp_quantization_interaction")

    # -------------------------------------------------------------------------
    # FIG 4: Size Trade-off & Per-Activity F1 Heatmap
    # -------------------------------------------------------------------------
    fig4, (ax4a, ax4b) = plt.subplots(1, 2, figsize=(11.6, 4.5), gridspec_kw={"width_ratios": [1.0, 1.35]})
    markers = {"FP32": "o", "INT8": "D"}
    palette = {
        "E1": "#333333", "E2": "#2ca02c", "E3": "#2ca02c",
        "E4": "#d62728", "E5": "#d62728", "E6": "#1f77b4", "E7": "#1f77b4",
    }
    for _, r in df_summary.iterrows():
        eid = r["experiment_id"]
        rep = r["representation"]
        ax4a.scatter(
            r["model_size_kb"], r["acc_mean"], s=135, marker=markers[rep],
            color=palette[eid], edgecolor="black", zorder=5,
        )
        off_y = 6.5 if rep == "FP32" else -12.5
        ax4a.annotate(
            f"{eid} ({r['acc_mean']:.1f}%)", (r["model_size_kb"], r["acc_mean"]),
            xytext=(0, off_y), textcoords="offset points",
            ha="center", fontsize=9.2, fontweight="bold",
        )
    ax4a.set_xlabel("Model Disk Boyutu (KB)" if is_tr else "Model Disk Size (KB)")
    ax4a.set_ylabel("Test Accuracy (%)")
    ax4a.set_xlim(35, 195)
    ax4a.set_ylim(52, 99)
    ax4a.set_title(
        "(a) Model Boyutu (KB) vs. Test Accuracy (%)" if is_tr else "(a) Model Size (KB) vs. Test Accuracy (%)",
        fontweight="bold",
    )

    act_cols = [f"f1_{name}_mean" for name in ACTIVITY_NAMES.values()]
    short_names = ["WALK", "WALK_UP", "WALK_DN", "SITTING", "STANDING", "LAYING"]
    heat_data = df_summary[act_cols].to_numpy()
    sns.heatmap(
        heat_data, annot=True, fmt=".1f", cmap="YlGnBu",
        xticklabels=short_names, yticklabels=df_summary["experiment_id"].tolist(),
        cbar_kws={"label": "F1 Skoru (%)" if is_tr else "F1 Score (%)"},
        ax=ax4b, vmin=35, vmax=100,
    )
    ax4b.set_title(
        "(b) Aktivite Sınıfı Bazında F1 Skorları (%)" if is_tr else "(b) Per-Activity Test F1 Scores (%)",
        fontweight="bold",
    )
    ax4b.set_ylabel("Deney Kodu" if is_tr else "Condition ID")
    fig4.tight_layout()
    _save(fig4, "fig4_size_tradeoff_and_per_class_f1")

    # -------------------------------------------------------------------------
    # FIG 5 (NEW!): All E1-E7 Confusion Matrices + Dynamic vs Static Summary Panel
    # -------------------------------------------------------------------------
    fig5, axes = plt.subplots(2, 4, figsize=(15.5, 7.6))
    flat_axes = axes.flatten()

    cm_titles = (
        {
            "E1": "E1: Merkezi (DP Yok, FP32)",
            "E2": "E2: FL (DP Yok, FP32)",
            "E3": "E3: FL (DP Yok, INT8)",
            "E4": "E4: FL ($\\varepsilon_1=3.0$, FP32)",
            "E5": "E5: FL ($\\varepsilon_1=3.0$, INT8)",
            "E6": "E6: FL ($\\varepsilon_2=8.0$, FP32)",
            "E7": "E7: FL ($\\varepsilon_2=8.0$, INT8)",
        }
        if is_tr
        else {
            "E1": "E1: Central (No DP, FP32)",
            "E2": "E2: FL (No DP, FP32)",
            "E3": "E3: FL (No DP, INT8)",
            "E4": "E4: FL ($\\varepsilon_1=3.0$, FP32)",
            "E5": "E5: FL ($\\varepsilon_1=3.0$, INT8)",
            "E6": "E6: FL ($\\varepsilon_2=8.0$, FP32)",
            "E7": "E7: FL ($\\varepsilon_2=8.0$, INT8)",
        }
    )
    tick_lbls = SHORT_ACT_TR if is_tr else SHORT_ACT_EN

    for idx, eid in enumerate(EXPERIMENT_ORDER):
        ax = flat_axes[idx]
        mat = cm_sums[eid]
        row_sums = np.maximum(mat.sum(axis=1, keepdims=True), 1)
        norm_pct = 100.0 * mat / row_sums

        sns.heatmap(
            norm_pct,
            annot=True,
            fmt=".1f",
            cmap="Blues",
            vmin=0,
            vmax=100,
            cbar=False,
            xticklabels=tick_lbls,
            yticklabels=tick_lbls,
            annot_kws={"size": 8.6},
            ax=ax,
        )
        # 3x3 Dinamik blok (kırmızı kesikli çerçeve) ve 3x3 Statik blok (yeşil kesikli çerçeve)
        rect_dyn = patches.Rectangle((0.03, 0.03), 2.94, 2.94, linewidth=1.8, edgecolor="#d62728", facecolor="none", linestyle="--")
        rect_sta = patches.Rectangle((3.03, 3.03), 2.94, 2.94, linewidth=1.8, edgecolor="#2ca02c", facecolor="none", linestyle="--")
        ax.add_patch(rect_dyn)
        ax.add_patch(rect_sta)

        ax.set_title(cm_titles[eid], fontsize=10.5, fontweight="bold")
        ax.tick_params(axis="x", rotation=35, labelsize=8.8)
        ax.tick_params(axis="y", rotation=0, labelsize=8.8)
        if idx in (0, 4):
            ax.set_ylabel("Gerçek Sınıf" if is_tr else "True Class", fontsize=9.5)
        if idx >= 4:
            ax.set_xlabel("Tahmin (%)" if is_tr else "Predicted (%)", fontsize=9.5)

    # 8. Panel: Dinamik vs Statik Blok Doğru Tanıma & Grup-İçi Karışma Karşılaştırması
    ax8 = flat_axes[7]
    gx = np.arange(len(df_dyn_stat))
    gw = 0.36
    ax8.bar(
        gx - gw / 2, df_dyn_stat["dynamic_exact_recall_mean"], gw,
        yerr=df_dyn_stat["dynamic_exact_recall_std"], capsize=3,
        color="#d62728", alpha=0.88, edgecolor="black",
        label="Dinamik (Yürüme/Merd.)" if is_tr else "Dynamic (Walk/Stairs)",
    )
    ax8.bar(
        gx + gw / 2, df_dyn_stat["static_exact_recall_mean"], gw,
        yerr=df_dyn_stat["static_exact_recall_std"], capsize=3,
        color="#2ca02c", alpha=0.88, edgecolor="black",
        label="Statik (Otur/Ayak/Uzan)" if is_tr else "Static (Sit/Stand/Lay)",
    )
    ax8.set_xticks(gx)
    ax8.set_xticklabels(df_dyn_stat["experiment_id"].tolist(), fontsize=9.2, fontweight="bold")
    ax8.set_ylim(35, 105)
    ax8.set_ylabel("Doğru Tanıma / Recall (%)" if is_tr else "Exact Recall (%)", fontsize=9.5)
    ax8.set_title(
        "Dinamik vs. Statik Duyarlılık Özeti" if is_tr else "Dynamic vs. Static Sensitivity",
        fontsize=10.5, fontweight="bold",
    )
    ax8.legend(loc="lower right", fontsize=8.8, frameon=True)

    fig5.suptitle(
        f"E1–E7 Satır-Normalize (%) Karmaşıklık Matrisleri ({n_seeds} Tohum Birleşik; Kırmızı Kutu: Dinamik 3×3, Yeşil Kutu: Statik 3×3)"
        if is_tr
        else f"Row-Normalized (%) Confusion Matrices Across E1–E7 ({n_seeds} Seeds Pooled; Red Box: Dynamic 3×3, Green Box: Static 3×3)",
        fontsize=12.0, fontweight="bold", y=1.01,
    )
    fig5.tight_layout()
    _save(fig5, "fig5_confusion_matrices_E1_E7")

    return saved


def export_all_v2() -> pd.DataFrame:
    logs = load_all_v2_logs()
    df_summary, cm_sums, df_dyn_stat = generate_summary_and_confusion_tables(logs)
    tr_saved = _render_figure_suite(
        logs, df_summary, cm_sums, df_dyn_stat, lang="tr",
        out_dirs=[get_path("result/plots"), get_path("paper/figures")],
    )
    en_saved = _render_figure_suite(
        logs, df_summary, cm_sums, df_dyn_stat, lang="en",
        out_dirs=[get_path("paper/figures-english")],
    )
    print(
        f"[v2 DIŞA AKTARIM TAMAMLANDI] {len(tr_saved)} TR + {len(en_saved)} EN grafik "
        f"(E1–E7 Confusion Matrix dahil) ve özet tablolar v2/ altına kaydedildi."
    )
    return df_summary


if __name__ == "__main__":
    export_all_v2()
