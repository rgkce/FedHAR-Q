r"""
FedHAR-Q Sonuç Tablosu (CSV / Markdown / IEEE LaTeX) ve Grafik Üretim Modülü (`code/experiments/export_results.py`).

Bu modül:
1. `result/logs/` altındaki 21 deney koşusunu (`E1`–`E7` × `seeds: [42, 123, 999]`) okur.
2. Her deney koşulu için 3 tohumun **Ortalama ± Standart Sapma (`Mean ± Std`)** özetini:
   - `result/tables/summary_mean_std.csv`
   - `result/tables/summary_table_markdown.md`
   - `result/tables/ieee_results_table.tex`
   dosyalarına yazar.
3. Bildiriye doğrudan eklenecek 4 yüksek çözünürlüklü (300 DPI `.png` ve vektörel `.pdf`)
   akademik grafiği hem `result/plots/` hem de `paper/figures/` dizinlerine kaydeder:
   - `fig1_accuracy_f1_comparison`: E1–E7 Accuracy ve Macro-F1 çubuk grafiği (± std hata çubuklu).
   - `fig2_convergence_and_epsilon_curves`: Federatif yakınsama eğrileri ve Rényi DP ε bütçe harcama eğrisi.
   - `fig3_dp_quantization_interaction`: Gizlilik bütçesi (DP Yok, ε₂=8.0, ε₁=3.0) × Temsil (FP32 vs INT8) etkileşim grafiği.
   - `fig4_size_tradeoff_and_per_class_f1`: Model boyutu–doğruluk ödünleşimi ve 6 aktivite sınıfı bazında F1 ısı haritası (heatmap).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict, List

CODE_DIR = Path(__file__).resolve().parents[1]
if str(CODE_DIR) not in sys.path:
    sys.path.insert(0, str(CODE_DIR))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from configs.config_loader import get_path, load_config
from data.preprocessing import ACTIVITY_NAMES

EXPERIMENT_ORDER = ["E1", "E2", "E3", "E4", "E5", "E6", "E7"]

EXPERIMENT_LABELS = {
    "E1": "E1: Central\n(No DP, FP32)",
    "E2": "E2: FL\n(No DP, FP32)",
    "E3": "E3: FL\n(No DP, INT8)",
    "E4": "E4: FL\n($\\varepsilon_1$=3.0, FP32)",
    "E5": "E5: FL\n($\\varepsilon_1$=3.0, INT8)",
    "E6": "E6: FL\n($\\varepsilon_2$=8.0, FP32)",
    "E7": "E7: FL\n($\\varepsilon_2$=8.0, INT8)",
}


def load_all_experiment_logs(seeds: List[int] | None = None) -> List[Dict[str, Any]]:
    """Tüm deney koşularının JSON kayıtlarını yükler."""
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


def generate_summary_tables(logs: List[Dict[str, Any]]) -> pd.DataFrame:
    """
    E1–E7 için 3 tohumun Ortalama ± Standart Sapma tablolarını üretir ve
    CSV, Markdown ve IEEE LaTeX formatlarında kaydeder.
    """
    rows = []
    for r in logs:
        row = {
            "experiment_id": r["experiment_id"],
            "seed": r["seed"],
            "training_mode": r["training_mode"],
            "privacy": r["privacy"],
            "epsilon_target": r.get("epsilon_target"),
            "epsilon_spent": r.get("epsilon_spent"),
            "delta": r.get("delta"),
            "noise_multiplier": r.get("noise_multiplier"),
            "representation": r["representation"],
            "accuracy": float(r["accuracy"]),
            "macro_f1": float(r["macro_f1"]),
            "loss": float(r["loss"]),
            "model_size_kb": float(r["model_size_kb"]),
            "latency_mean_ms": float(r["latency_mean_ms"]),
            "peak_inference_footprint_kb": float(r["peak_inference_footprint_kb"]),
            "total_comm_mb": float(r["total_comm_mb"]),
        }
        for act_name, f1_val in r.get("per_class_f1", {}).items():
            row[f"f1_{act_name}"] = float(f1_val)
        rows.append(row)

    df = pd.DataFrame(rows)

    summary_rows = []
    for exp_id in EXPERIMENT_ORDER:
        sub = df[df["experiment_id"] == exp_id]
        if sub.empty:
            continue
        first = sub.iloc[0]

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
            "n_seeds": len(sub),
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

    df_summary = pd.DataFrame(summary_rows)
    tables_dir = get_path("result/tables")
    tables_dir.mkdir(parents=True, exist_ok=True)

    # 1. CSV Kaydı
    csv_path = tables_dir / "summary_mean_std.csv"
    df_summary.to_csv(csv_path, index=False)

    # 2. Markdown Raporu Kaydı
    md_lines = [
        "# FedHAR-Q — Deney Matrisi Sonuç Tabloları (3 Tohum Ortalama ± Standart Sapma)",
        "",
        "## Tablo 1: Ana Karşılaştırma Tablosu (E1–E7)",
        "",
        "| Kod | Eğitim Modu | Gizlilik (DP) | Harcanan $\\varepsilon$ ($\\delta=10^{-4}$) | $\\sigma$ | Temsil | Accuracy (%) | Macro-F1 (%) | Model Boyutu (KB) | Çıkarım Gecikmesi (ms) | Tepe Bellek (KB) | FL İletişim (MB) |",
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
            "## Tablo 2: Aktivite Sınıfı Bazında F1 Skorları (3 Tohum Ortalama ± Std %)",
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

    md_path = tables_dir / "summary_table_markdown.md"
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("\n".join(md_lines) + "\n")

    # 3. IEEE LaTeX Tablosu Kaydı
    tex_lines = [
        "% FedHAR-Q IEEE Konferans Bildirisi Ana Sonuç Tablosu",
        "\\begin{table*}[htbp]",
        "\\centering",
        "\\caption{UCI HAR Test Kümesi Üzerinde Diferansiyel Gizlilik ve INT8 Kuantizasyon Sonuçları (3 Tohum Ortalama $\\pm$ Std)}",
        "\\label{tab:main_results}",
        "\\begin{tabular}{llcccccccccc}",
        "\\hline",
        "\\textbf{Kod} & \\textbf{Eğitim} & \\textbf{Gizlilik} & $\\boldsymbol{\\varepsilon}$ ($\\delta=10^{-4}$) & $\\boldsymbol{\\sigma}$ & \\textbf{Temsil} & \\textbf{Accuracy (\\%)} & \\textbf{Macro-F1 (\\%)} & \\textbf{Boyut (KB)} & \\textbf{Bellek (KB)} & \\textbf{Gecikme (ms)} & \\textbf{İletişim (MB)} \\\\",
        "\\hline",
    ]
    for _, r in df_summary.iterrows():
        eps_tex = f"${r['epsilon_spent']}$" if r["epsilon_spent"] != "∞ (Yok)" else "$\\infty$"
        acc_tex = f"${r['acc_mean']:.2f} \\pm {r['acc_std']:.2f}$"
        f1_tex = f"${r['f1_mean']:.2f} \\pm {r['f1_std']:.2f}$"
        lat_tex = f"${r['latency_mean_ms']:.3f} \\pm {r['latency_std_ms']:.3f}$"
        tex_lines.append(
            f"{r['experiment_id']} & {r['training_mode']} & {r['privacy']} & {eps_tex} & "
            f"{r['noise_multiplier']} & {r['representation']} & {acc_tex} & {f1_tex} & "
            f"{r['model_size_kb']:.2f} & {r['peak_memory_kb']:.2f} & {lat_tex} & {r['fl_comm_mb']:.2f} \\\\"
        )
    tex_lines.extend(["\\hline", "\\end{tabular}", "\\end{table*}"])

    tex_path = tables_dir / "ieee_results_table.tex"
    with open(tex_path, "w", encoding="utf-8") as f:
        f.write("\n".join(tex_lines) + "\n")

    # 4. Doğrudan Word (.docx) Sonuç Tabloları Kaydı
    try:
        from experiments.md_to_ieee_docx import convert_md_to_word_with_equations

        convert_md_to_word_with_equations(md_path, tables_dir / "sonuc_tablolari.docx")
    except Exception as err:
        print(f"[Uyarı] Word tablo dönüşümü atlandı: {err}")

    return df_summary


def generate_all_plots(logs: List[Dict[str, Any]], df_summary: pd.DataFrame) -> List[Path]:
    """
    Bildiri için 4 adet yüksek çözünürlüklü akademik grafik üretir ve hem
    `result/plots/` hem de `paper/figures/` altına kaydeder.
    """
    sns.set_theme(style="whitegrid", context="paper", font_scale=1.25)
    plots_dir = get_path("result/plots")
    paper_fig_dir = get_path("paper/figures")
    plots_dir.mkdir(parents=True, exist_ok=True)
    paper_fig_dir.mkdir(parents=True, exist_ok=True)

    saved_paths: List[Path] = []

    def _save_fig(fig: plt.Figure, basename: str) -> None:
        for folder in (plots_dir, paper_fig_dir):
            png_p = folder / f"{basename}.png"
            pdf_p = folder / f"{basename}.pdf"
            eps_p = folder / f"{basename}.eps"
            fig.savefig(png_p, dpi=600, bbox_inches="tight")
            fig.savefig(pdf_p, bbox_inches="tight")
            fig.savefig(eps_p, format="eps", bbox_inches="tight")
            if folder == plots_dir:
                saved_paths.append(png_p)
        plt.close(fig)

    # -------------------------------------------------------------------------
    # ŞEKİL 1: E1-E7 Accuracy ve Macro-F1 Karşılaştırması (Hata Çubuklu)
    # -------------------------------------------------------------------------
    fig1, ax1 = plt.subplots(figsize=(10.5, 5.0))
    x = np.arange(len(df_summary))
    width = 0.36

    bars1 = ax1.bar(
        x - width / 2,
        df_summary["acc_mean"],
        width,
        yerr=df_summary["acc_std"],
        capsize=4,
        label="Test Accuracy (%)",
        color="#1f77b4",
        edgecolor="black",
        alpha=0.9,
    )
    bars2 = ax1.bar(
        x + width / 2,
        df_summary["f1_mean"],
        width,
        yerr=df_summary["f1_std"],
        capsize=4,
        label="Test Macro-F1 (%)",
        color="#ff7f0e",
        edgecolor="black",
        alpha=0.9,
    )

    ax1.set_xticks(x)
    ax1.set_xticklabels([EXPERIMENT_LABELS[e] for e in df_summary["experiment_id"]])
    ax1.set_ylabel("Başarım (%)")
    ax1.set_ylim(45, 102)
    ax1.set_title(
        "E1–E7 Deney Koşullarında Test Accuracy ve Macro-F1 Karşılaştırması (3 Tohum Ortalama ± Std)",
        fontweight="bold",
    )
    ax1.legend(loc="upper right", frameon=True)

    for b in bars1:
        h = b.get_height()
        ax1.annotate(
            f"{h:.1f}%",
            xy=(b.get_x() + b.get_width() / 2, h + 1.2),
            ha="center",
            va="bottom",
            fontsize=9.5,
            fontweight="bold",
        )
    for b in bars2:
        h = b.get_height()
        ax1.annotate(
            f"{h:.1f}%",
            xy=(b.get_x() + b.get_width() / 2, h + 1.2),
            ha="center",
            va="bottom",
            fontsize=9.5,
        )

    _save_fig(fig1, "fig1_accuracy_f1_comparison")

    # -------------------------------------------------------------------------
    # ŞEKİL 2: Federatif Yakınsama (Convergence) ve Rényi DP Bütçe Harcama Eğrisi
    # -------------------------------------------------------------------------
    fig2, (ax2a, ax2b) = plt.subplots(1, 2, figsize=(11.5, 4.6))

    colors = {"E2": "#2ca02c", "E6": "#1f77b4", "E4": "#d62728"}
    titles = {
        "E2": "E2: FL (DP Yok, $\\varepsilon=\\infty$)",
        "E6": "E6: FL (DP $\\varepsilon_2=8.0, \\sigma=2.03$)",
        "E4": "E4: FL (DP $\\varepsilon_1=3.0, \\sigma=4.39$)",
    }

    for exp_id in ("E2", "E6", "E4"):
        exp_logs = [l for l in logs if l["experiment_id"] == exp_id and "history" in l]
        if not exp_logs:
            continue
        rounds = [h["round"] for h in exp_logs[0]["history"]]
        val_f1_matrix = np.array([[h["val_macro_f1"] for h in l["history"]] for l in exp_logs])
        mean_curve = val_f1_matrix.mean(axis=0)
        std_curve = val_f1_matrix.std(axis=0)

        ax2a.plot(rounds, mean_curve, label=titles[exp_id], color=colors[exp_id], linewidth=2.2)
        ax2a.fill_between(
            rounds, mean_curve - std_curve, mean_curve + std_curve, color=colors[exp_id], alpha=0.18
        )

        if exp_id in ("E6", "E4"):
            eps_curve = [h["epsilon_spent"] for h in exp_logs[0]["history"]]
            ax2b.plot(
                rounds, eps_curve, marker=".", label=titles[exp_id], color=colors[exp_id], linewidth=2.2
            )

    ax2a.set_xlabel("Federatif İletişim Turu (Round)")
    ax2a.set_ylabel("Doğrulama (Validation) Macro-F1 (%)")
    ax2a.set_title("(a) Federatif Eğitim Yakınsama Eğrileri (3 Tohum)", fontweight="bold")
    ax2a.set_ylim(25, 102)
    ax2a.legend(loc="lower right")

    ax2b.axhline(8.0, color="#1f77b4", linestyle=":", alpha=0.7, label="Hedef $\\varepsilon_2 = 8.0$")
    ax2b.axhline(3.0, color="#d62728", linestyle=":", alpha=0.7, label="Hedef $\\varepsilon_1 = 3.0$")
    ax2b.set_xlabel("Federatif İletişim Turu (Round)")
    ax2b.set_ylabel("Harcanan Kümülatif Gizlilik Bütçesi ($\\varepsilon$)")
    ax2b.set_title("(b) Rényi DP (RDPAccountant, $\\delta=10^{-4}$) Bütçe Artışı", fontweight="bold")
    ax2b.legend(loc="upper left")

    fig2.tight_layout()
    _save_fig(fig2, "fig2_convergence_and_epsilon_curves")

    # -------------------------------------------------------------------------
    # ŞEKİL 3: DP × INT8 Kuantizasyon Etkileşim Analizi (RQ1 & RQ2)
    # -------------------------------------------------------------------------
    fig3, (ax3a, ax3b) = plt.subplots(1, 2, figsize=(11.0, 4.6))

    regimes = ["Gizliliksiz\n(DP Yok, $\\varepsilon=\\infty$)", "Esnek DP\n($\\varepsilon_2 = 8.0$)", "Sıkı DP\n($\\varepsilon_1 = 3.0$)"]
    fp32_ids = ["E2", "E6", "E4"]
    int8_ids = ["E3", "E7", "E5"]

    df_idx = df_summary.set_index("experiment_id")
    fp32_size = df_idx.loc["E2", "model_size_kb"]
    int8_size = df_idx.loc["E3", "model_size_kb"]
    fp32_acc = [df_idx.loc[i, "acc_mean"] for i in fp32_ids]
    fp32_acc_err = [df_idx.loc[i, "acc_std"] for i in fp32_ids]
    int8_acc = [df_idx.loc[i, "acc_mean"] for i in int8_ids]
    int8_acc_err = [df_idx.loc[i, "acc_std"] for i in int8_ids]

    fp32_f1 = [df_idx.loc[i, "f1_mean"] for i in fp32_ids]
    fp32_f1_err = [df_idx.loc[i, "f1_std"] for i in fp32_ids]
    int8_f1 = [df_idx.loc[i, "f1_mean"] for i in int8_ids]
    int8_f1_err = [df_idx.loc[i, "f1_std"] for i in int8_ids]

    rx = np.arange(len(regimes))
    ax3a.errorbar(
        rx, fp32_acc, yerr=fp32_acc_err, marker="o", linewidth=2.2, markersize=8, capsize=5,
        label=f"FP32 ({fp32_size:.2f} KB)", color="#1f77b4"
    )
    ax3a.errorbar(
        rx, int8_acc, yerr=int8_acc_err, marker="s", linestyle="--", linewidth=2.2, markersize=8,
        capsize=5, label=f"INT8 PTQ ({int8_size:.2f} KB)", color="#d62728"
    )
    ax3a.set_xticks(rx)
    ax3a.set_xticklabels(regimes)
    ax3a.set_ylabel("Test Accuracy (%)")
    ax3a.set_title("(a) Gizlilik Rejimi × Kuantizasyon (Accuracy)", fontweight="bold")
    ax3a.set_ylim(50, 98)
    ax3a.legend(loc="upper right")

    ax3b.errorbar(
        rx, fp32_f1, yerr=fp32_f1_err, marker="o", linewidth=2.2, markersize=8, capsize=5,
        label=f"FP32 ({fp32_size:.2f} KB)", color="#1f77b4"
    )
    ax3b.errorbar(
        rx, int8_f1, yerr=int8_f1_err, marker="s", linestyle="--", linewidth=2.2, markersize=8,
        capsize=5, label=f"INT8 PTQ ({int8_size:.2f} KB)", color="#d62728"
    )
    ax3b.set_xticks(rx)
    ax3b.set_xticklabels(regimes)
    ax3b.set_ylabel("Test Macro-F1 (%)")
    ax3b.set_title("(b) Gizlilik Rejimi × Kuantizasyon (Macro-F1)", fontweight="bold")
    ax3b.set_ylim(50, 98)
    ax3b.legend(loc="upper right")

    fig3.tight_layout()
    _save_fig(fig3, "fig3_dp_quantization_interaction")

    # -------------------------------------------------------------------------
    # ŞEKİL 4: Model Boyutu vs Doğruluk Ödünleşimi ve Sınıf Bazlı F1 Isı Haritası
    # -------------------------------------------------------------------------
    fig4, (ax4a, ax4b) = plt.subplots(1, 2, figsize=(12.0, 4.8), gridspec_kw={"width_ratios": [1.0, 1.35]})

    markers = {"FP32": "o", "INT8": "D"}
    palette = {
        "E1": "#333333",
        "E2": "#2ca02c",
        "E3": "#2ca02c",
        "E4": "#d62728",
        "E5": "#d62728",
        "E6": "#1f77b4",
        "E7": "#1f77b4",
    }

    for _, r in df_summary.iterrows():
        eid = r["experiment_id"]
        rep = r["representation"]
        ax4a.scatter(
            r["model_size_kb"],
            r["acc_mean"],
            s=140,
            marker=markers[rep],
            color=palette[eid],
            edgecolor="black",
            zorder=5,
            label=f"{eid} ({rep})",
        )
        offset_y = 1.6 if rep == "FP32" else -3.2
        ax4a.annotate(
            f"{eid} ({r['acc_mean']:.1f}%)",
            (r["model_size_kb"], r["acc_mean"]),
            xytext=(0, offset_y * 4),
            textcoords="offset points",
            ha="center",
            fontsize=9.5,
            fontweight="bold",
        )

    ax4a.set_xlabel("Model Disk Boyutu (KB)")
    ax4a.set_ylabel("Test Accuracy (%)")
    ax4a.set_xlim(35, 195)
    ax4a.set_ylim(52, 99)
    ax4a.set_title("(a) Model Boyutu (KB) vs. Test Accuracy (%)", fontweight="bold")

    # Sınıf bazlı F1 ısı haritası (Heatmap)
    act_cols = [f"f1_{name}_mean" for name in ACTIVITY_NAMES.values()]
    short_names = ["WALK", "WALK_UP", "WALK_DN", "SITTING", "STANDING", "LAYING"]
    heat_data = df_summary[act_cols].to_numpy()

    sns.heatmap(
        heat_data,
        annot=True,
        fmt=".1f",
        cmap="YlGnBu",
        xticklabels=short_names,
        yticklabels=df_summary["experiment_id"].tolist(),
        cbar_kws={"label": "F1 Skoru (%)"},
        ax=ax4b,
        vmin=35,
        vmax=100,
    )
    ax4b.set_title("(b) Aktivite Sınıfı Bazında F1 Skorları (%)", fontweight="bold")
    ax4b.set_ylabel("Deney Kodu")

    fig4.tight_layout()
    _save_fig(fig4, "fig4_size_tradeoff_and_per_class_f1")

    return saved_paths


def generate_english_plots(logs: List[Dict[str, Any]], df_summary: pd.DataFrame) -> List[Path]:
    """
    İngilizce bildiri (`paper/manuscript-english/`) için 4 adet yüksek çözünürlüklü
    İngilizce etiketli akademik grafik üretir ve `paper/figures-english/` altına kaydeder.
    """
    sns.set_theme(style="whitegrid", context="paper", font_scale=1.25)
    eng_fig_dir = get_path("paper/figures-english")
    eng_fig_dir.mkdir(parents=True, exist_ok=True)
    saved_paths: List[Path] = []

    def _save_en(fig: plt.Figure, basename: str) -> None:
        png_p = eng_fig_dir / f"{basename}.png"
        pdf_p = eng_fig_dir / f"{basename}.pdf"
        eps_p = eng_fig_dir / f"{basename}.eps"
        fig.savefig(png_p, dpi=600, bbox_inches="tight")
        fig.savefig(pdf_p, bbox_inches="tight")
        fig.savefig(eps_p, format="eps", bbox_inches="tight")
        saved_paths.append(png_p)
        plt.close(fig)

    # Fig. 1: Accuracy and Macro-F1 Comparison
    fig1, ax1 = plt.subplots(figsize=(10.5, 5.0))
    x = np.arange(len(df_summary))
    width = 0.36
    bars1 = ax1.bar(
        x - width / 2, df_summary["acc_mean"], width, yerr=df_summary["acc_std"],
        capsize=4, label="Test Accuracy (%)", color="#1f77b4", edgecolor="black", alpha=0.9,
    )
    bars2 = ax1.bar(
        x + width / 2, df_summary["f1_mean"], width, yerr=df_summary["f1_std"],
        capsize=4, label="Test Macro-F1 (%)", color="#ff7f0e", edgecolor="black", alpha=0.9,
    )
    ax1.set_xticks(x)
    ax1.set_xticklabels([EXPERIMENT_LABELS[e] for e in df_summary["experiment_id"]])
    ax1.set_ylabel("Score (%)")
    ax1.set_ylim(45, 102)
    ax1.set_title(
        "Test Accuracy and Macro-F1 Across Conditions E1–E7 (3-Seed Mean ± Std)",
        fontweight="bold",
    )
    ax1.legend(loc="upper right", frameon=True)
    for b in bars1:
        h = b.get_height()
        ax1.annotate(
            f"{h:.1f}%", xy=(b.get_x() + b.get_width() / 2, h + 1.2),
            ha="center", va="bottom", fontsize=9.5, fontweight="bold",
        )
    for b in bars2:
        h = b.get_height()
        ax1.annotate(
            f"{h:.1f}%", xy=(b.get_x() + b.get_width() / 2, h + 1.2),
            ha="center", va="bottom", fontsize=9.5,
        )
    _save_en(fig1, "fig1_accuracy_f1_comparison")

    # Fig. 2: Federated Convergence and RDP Budget Expenditure
    fig2, (ax2a, ax2b) = plt.subplots(1, 2, figsize=(11.5, 4.6))
    colors = {"E2": "#2ca02c", "E6": "#1f77b4", "E4": "#d62728"}
    titles = {
        "E2": "E2: FL (No DP, $\\varepsilon=\\infty$)",
        "E6": "E6: FL (DP $\\varepsilon_2=8.0, \\sigma=2.03$)",
        "E4": "E4: FL (DP $\\varepsilon_1=3.0, \\sigma=4.39$)",
    }
    for exp_id in ("E2", "E6", "E4"):
        exp_logs = [l for l in logs if l["experiment_id"] == exp_id and "history" in l]
        if not exp_logs:
            continue
        rounds = [h["round"] for h in exp_logs[0]["history"]]
        val_f1_matrix = np.array([[h["val_macro_f1"] for h in l["history"]] for l in exp_logs])
        mean_curve = val_f1_matrix.mean(axis=0)
        std_curve = val_f1_matrix.std(axis=0)
        ax2a.plot(rounds, mean_curve, label=titles[exp_id], color=colors[exp_id], linewidth=2.2)
        ax2a.fill_between(
            rounds, mean_curve - std_curve, mean_curve + std_curve, color=colors[exp_id], alpha=0.18
        )
        if exp_id in ("E6", "E4"):
            eps_curve = [h["epsilon_spent"] for h in exp_logs[0]["history"]]
            ax2b.plot(rounds, eps_curve, marker=".", label=titles[exp_id], color=colors[exp_id], linewidth=2.2)

    ax2a.set_xlabel("Communication Round")
    ax2a.set_ylabel("Validation Macro-F1 (%)")
    ax2a.set_title("(a) Federated Convergence Curves (3 Seeds)", fontweight="bold")
    ax2a.set_ylim(25, 102)
    ax2a.legend(loc="lower right")

    ax2b.axhline(8.0, color="#1f77b4", linestyle=":", alpha=0.7, label="Target $\\varepsilon_2 = 8.0$")
    ax2b.axhline(3.0, color="#d62728", linestyle=":", alpha=0.7, label="Target $\\varepsilon_1 = 3.0$")
    ax2b.set_xlabel("Communication Round")
    ax2b.set_ylabel("Cumulative Spent Privacy Budget ($\\varepsilon$)")
    ax2b.set_title("(b) Rényi DP (RDPAccountant, $\\delta=10^{-4}$) Budget Growth", fontweight="bold")
    ax2b.legend(loc="upper left")
    fig2.tight_layout()
    _save_en(fig2, "fig2_convergence_and_epsilon_curves")

    # Fig. 3: DP x INT8 Quantization Interaction
    fig3, (ax3a, ax3b) = plt.subplots(1, 2, figsize=(11.0, 4.6))
    regimes = ["Non-Private\n(No DP, $\\varepsilon=\\infty$)", "Moderate DP\n($\\varepsilon_2 = 8.0$)", "Strict DP\n($\\varepsilon_1 = 3.0$)"]
    fp32_ids = ["E2", "E6", "E4"]
    int8_ids = ["E3", "E7", "E5"]
    df_idx = df_summary.set_index("experiment_id")
    fp32_size = df_idx.loc["E2", "model_size_kb"]
    int8_size = df_idx.loc["E3", "model_size_kb"]
    rx = np.arange(len(regimes))

    ax3a.errorbar(
        rx, [df_idx.loc[i, "acc_mean"] for i in fp32_ids], yerr=[df_idx.loc[i, "acc_std"] for i in fp32_ids],
        marker="o", linewidth=2.2, markersize=8, capsize=5, label=f"FP32 ({fp32_size:.2f} KB)", color="#1f77b4",
    )
    ax3a.errorbar(
        rx, [df_idx.loc[i, "acc_mean"] for i in int8_ids], yerr=[df_idx.loc[i, "acc_std"] for i in int8_ids],
        marker="s", linestyle="--", linewidth=2.2, markersize=8, capsize=5, label=f"INT8 PTQ ({int8_size:.2f} KB)", color="#d62728",
    )
    ax3a.set_xticks(rx)
    ax3a.set_xticklabels(regimes)
    ax3a.set_ylabel("Test Accuracy (%)")
    ax3a.set_title("(a) Privacy Regime × Quantization (Accuracy)", fontweight="bold")
    ax3a.set_ylim(50, 98)
    ax3a.legend(loc="upper right")

    ax3b.errorbar(
        rx, [df_idx.loc[i, "f1_mean"] for i in fp32_ids], yerr=[df_idx.loc[i, "f1_std"] for i in fp32_ids],
        marker="o", linewidth=2.2, markersize=8, capsize=5, label=f"FP32 ({fp32_size:.2f} KB)", color="#1f77b4",
    )
    ax3b.errorbar(
        rx, [df_idx.loc[i, "f1_mean"] for i in int8_ids], yerr=[df_idx.loc[i, "f1_std"] for i in int8_ids],
        marker="s", linestyle="--", linewidth=2.2, markersize=8, capsize=5, label=f"INT8 PTQ ({int8_size:.2f} KB)", color="#d62728",
    )
    ax3b.set_xticks(rx)
    ax3b.set_xticklabels(regimes)
    ax3b.set_ylabel("Test Macro-F1 (%)")
    ax3b.set_title("(b) Privacy Regime × Quantization (Macro-F1)", fontweight="bold")
    ax3b.set_ylim(50, 98)
    ax3b.legend(loc="upper right")
    fig3.tight_layout()
    _save_en(fig3, "fig3_dp_quantization_interaction")

    # Fig. 4: Disk Size vs Accuracy & Per-Class F1 Heatmap
    fig4, (ax4a, ax4b) = plt.subplots(1, 2, figsize=(12.0, 4.8), gridspec_kw={"width_ratios": [1.0, 1.35]})
    markers = {"FP32": "o", "INT8": "D"}
    palette = {
        "E1": "#333333", "E2": "#2ca02c", "E3": "#2ca02c",
        "E4": "#d62728", "E5": "#d62728", "E6": "#1f77b4", "E7": "#1f77b4",
    }
    for _, r in df_summary.iterrows():
        eid = r["experiment_id"]
        rep = r["representation"]
        ax4a.scatter(
            r["model_size_kb"], r["acc_mean"], s=140, marker=markers[rep],
            color=palette[eid], edgecolor="black", zorder=5, label=f"{eid} ({rep})",
        )
        offset_y = 1.6 if rep == "FP32" else -3.2
        ax4a.annotate(
            f"{eid} ({r['acc_mean']:.1f}%)", (r["model_size_kb"], r["acc_mean"]),
            xytext=(0, offset_y * 4), textcoords="offset points",
            ha="center", fontsize=9.5, fontweight="bold",
        )
    ax4a.set_xlabel("Model Disk Size (KB)")
    ax4a.set_ylabel("Test Accuracy (%)")
    ax4a.set_xlim(35, 195)
    ax4a.set_ylim(52, 99)
    ax4a.set_title("(a) Model Size (KB) vs. Test Accuracy (%)", fontweight="bold")

    act_cols = [f"f1_{name}_mean" for name in ACTIVITY_NAMES.values()]
    short_names = ["WALK", "WALK_UP", "WALK_DN", "SITTING", "STANDING", "LAYING"]
    heat_data = df_summary[act_cols].to_numpy()
    sns.heatmap(
        heat_data, annot=True, fmt=".1f", cmap="YlGnBu",
        xticklabels=short_names, yticklabels=df_summary["experiment_id"].tolist(),
        cbar_kws={"label": "F1 Score (%)"}, ax=ax4b, vmin=35, vmax=100,
    )
    ax4b.set_title("(b) Per-Activity Test F1 Scores (%)", fontweight="bold")
    ax4b.set_ylabel("Condition ID")
    fig4.tight_layout()
    _save_en(fig4, "fig4_size_tradeoff_and_per_class_f1")

    return saved_paths


def generate_presentation_pptx(df_summary: pd.DataFrame) -> Path:
    """
    Fotoğraf veya ham tablo içermeyen, çalışmanın ~%75 ilerleme durumunu,
    literatür taramasının tamamlanıp yazıma başlandığını, kodlamada yapılanları
    ve alınan ilk deney çıktılarını anlatan 7 slaytlık PowerPoint (.pptx) üretir.
    """
    from pptx import Presentation
    from pptx.util import Inches, Pt

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    def _add_bullets(title_text: str, bullets: List[str], font_pt: int = 17) -> None:
        slide = prs.slides.add_slide(prs.slide_layouts[1])
        slide.shapes.title.text = title_text
        tf = slide.placeholders[1].text_frame
        tf.clear()
        for i, b in enumerate(bullets):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.text = b
            p.font.size = Pt(font_pt)
            p.space_after = Pt(10)

    # Slayt 1: Başlık ve %75 Genel Durum
    s1 = prs.slides.add_slide(prs.slide_layouts[0])
    s1.shapes.title.text = "FedHAR-Q Çalışması İlerleme Sunumu (~%75)"
    s1.placeholders[1].text_frame.text = (
        "Federated İnsan Aktivite Tanımada Diferansiyel Gizlilik ve Kuantizasyonun Birlikte Etkisi\n"
        "Evaluating the Joint Impact of Differential Privacy and Quantization on Federated HAR\n\n"
        "Literatür Taraması, Kodlama Altyapısı ve İlk Deney Çıktıları Raporu"
    )

    # Slayt 2: Literatür Taraması ve Bildiri Yazım Durumu
    _add_bullets(
        "1. Literatür Taraması ve Bildiri Yazım Durumu",
        [
            "20 Akademik Makalenin Taraması Tamamlandı: Belirlenen 20 makale NotebookLM destekli olarak 5 ana temada (HAR & UCI HAR, Federated Learning, Differential Privacy, Model Quantization, DP + Quantization Kesişimi) tarandı.",
            "Karşılaştırma Notları ve Kaynakça: Her makalenin veri protokolü, model yapısı, ε/δ gizlilik bütçesi, kuantizasyon türü ve bulguları çıkarıldı; IEEE formatında kaynakça ([1]–[20]) hazırlandı.",
            "Araştırma Boşluğu Netleştirildi: Literatürde DP ve kuantizasyon kesişiminin çoğunlukla iletişim sıkıştırmasına odaklandığı; DP-SGD ile eğitilmiş federatif bir HAR modelinin uç cihaz çıkarımı için INT8'e kuantize edilmesinin açık bir boşluk olduğu belirlendi.",
            "Mevcut Yazım Aşaması: Tarama notları doğrultusunda şu an yalnızca Literatür Özeti (İlgili Çalışmalar) bölümünün yazımına başlanıyor; Yöntem ve diğer bölümlerin yazımına literatür özeti bittikten sonra geçilecek.",
        ],
    )

    # Slayt 3: Kodlama 1 — Ortam ve Kişi Bazlı Veri Hattı
    _add_bullets(
        "2. Kodlama: Proje Mimarisi ve Kişi Bazlı (Subject-Wise) Veri Hattı",
        [
            "Modüler Proje ve Ortam Kurulumu: PyTorch, Flower (flwr), Opacus ve Scikit-Learn ortamı kuruldu. Parametre yönetimi için YAML konfigürasyon yapısı (code/configs/) ve rastgele tohum sabitleyici (set_seed) kodlandı.",
            "UCI HAR Veri Ön İşleme (code/data/): Veri kümesini otomatik indiren ve doğrulayan modül yazıldı. Inertial Signals altındaki 9 ham sensör kanalı (body_acc, body_gyro, total_acc) birleştirilerek her örnek (9, 128) boyutlu (2.56 sn @ 50 Hz) tensörlere dönüştürüldü.",
            "Sıfır Veri Sızıntısı (Zero Data Leakage) Protokolü: 30 katılımcı kişi bazında ayrıldı: 17 Eğitim Kişisi (5,879 örnek), 4 Doğrulama Kişisi (1,473 örnek) ve 9 Test Kişisi (2,947 örnek).",
            "Normalizasyon ve İstemci Bölünmesi: Kanal bazlı Z-score normalizasyonu (μ, σ) yalnızca 17 eğitim kişisinden hesaplandı. Federatif öğrenme için 17 eğitim kişisinin her biri bağımsız birer istemci (17 Client, doğal Non-IID) olarak tanımlandı.",
        ],
    )

    # Slayt 4: Kodlama 2 — DP ve Kuantizasyon Uyumlu 1D-CNN Modeli
    _add_bullets(
        "3. Kodlama: DP ve INT8 Uyumlu Hafif 1D-CNN Modeli (code/models/)",
        [
            "Hafif 1D-CNN Mimarisi (FedHAR1DCNN): 3 evrişim bloğu (Conv1d: 9 -> 32 -> 64 -> 64, ReLU, MaxPool1d, AdaptiveAvgPool1d) ve 2 tam bağlantılı katmandan (Linear: 256 -> 64 -> 6, Dropout 0.2) oluşan hafif bir sinir ağı kodlandı.",
            "Kompakt Boyut: Model toplam 41,286 eğitilebilir parametreye sahip olup FP32 formatında diskte yalnızca ~167 KB yer kaplamaktadır.",
            "Opacus (DP-SGD) Uyumluluğu İçin GroupNorm Seçimi: BatchNorm1d katmanı aynı paketteki örnekleri karıştırıp örnek-bazlı gradyan hesabını bozduğu için modelde örnek-içi GroupNorm(num_groups=8) kodlandı. Böylece tüm deney koşullarında birebir aynı mimari korundu.",
            "Kuantizasyon Hazırlığı: Modelin ileri yayılım (forward) giriş ve çıkışına QuantStub ve DeQuantStub kapıları eklenerek statik INT8 dönüşümüne uyumlu hale getirildi.",
        ],
    )

    # Slayt 5: Kodlama 3 — FL, Opacus DP ve INT8 Modülleri
    _add_bullets(
        "4. Kodlama: Flower FL, Opacus DP ve INT8 Kuantizasyon Modülleri",
        [
            "Merkezi ve Federatif Eğitim (code/federated/): Merkezi FP32 baseline (E1) ve Flower NumPyClient + FedAvg tabanlı 17 istemcili, 30 turluk (tur başına 2 yerel epoch) federatif eğitim (E2) döngüleri kodlandı. Model seçimi yalnızca 4 kişilik doğrulama kümesi üzerinden yapılmaktadır.",
            "Diferansiyel Gizlilik ve Rényi DP Muhasebesi (code/privacy/): Opacus GradSampleModule ve DPOptimizer ile yerel eğitime örnek düzeyi gradyan kırpma (C = 2.0) ve Gauss gürültüsü eklendi.",
            "Gizlilik Hedefleri: Kalıcı RDPAccountant (δ = 10⁻⁴) ile 30 tur sonunda sıkı gizlilik (ε₁ = 3.0, σ = 4.39) ve esnek gizlilik (ε₂ = 8.0, σ = 2.03) hedeflerini sağlayan gürültü kalibrasyonu kodlandı (E4, E6).",
            "INT8 Statik Kuantizasyon ve Ölçüm (code/quantization/ & evaluation/): Eğitilen FP32 modelleri eğitim verisiyle kalibre ederek INT8'e dönüştüren modül (E3, E5, E7) ile Accuracy, Macro-F1, boyut (KB), gecikme (ms), bellek (KB) ve iletişim yükü (MB) ölçüm kodları yazıldı.",
        ],
        font_pt=16,
    )

    # Slayt 6: Elde Edilen İlk Deney Çıktıları
    _add_bullets(
        "5. Şu Ana Kadar Elde Edilen İlk Deney Çıktıları ve Bulgular",
        [
            "Merkezi vs. Federatif Başarım Çıktısı (E1 ve E2): Merkezi FP32 model (E1) 9 kişilik test kümesinde ~%93.7 Accuracy (~%93.6 Macro-F1) elde ederken; ham veriyi merkezileştirmeden 17 istemciyle eğitilen Federatif FP32 model (E2) ~%90.0 Accuracy (~%90.1 Macro-F1) başarımına ulaşmıştır (30 tur iletişim yükü: 160.64 MB).",
            "Diferansiyel Gizlilik Çıktısı (E4 ve E6 — RQ1): Esnek gizlilik bütçesinde (E6, ε₂ = 8.0) doğruluk ~%81.2 seviyesinde korunurken; sıkı gizlilik bütçesinde (E4, ε₁ = 3.0) yüksek Gauss gürültüsü (σ = 4.39) doğruluğu ~%70.9 seviyesine çekmiştir.",
            "INT8 Sıkıştırma Çıktısı (E3, E5, E7 — RQ3): FP32 modeller INT8 formatına dönüştürüldüğünde model boyutu 167.29 KB'dan 59.78 KB'a (2.80 kat küçülme), tepe çıkarım belleği ise 327.64 KB'dan 189.95 KB'a (%42 azalma) düşmüştür.",
            "DP × INT8 Etkileşim Çıktısı (RQ2): INT8 kuantizasyonun hem gizliliksiz modelde (E2 -> E3: ~%90.0) hem de DP gürültülü modellerde (E6 -> E7: ~%81.3, E4 -> E5: ~%70.4) ek bir doğruluk çöküşü yaratmadığı (<%0.5 fark) gözlemlenmiştir.",
        ],
        font_pt=16,
    )

    # Slayt 7: Kalan %25'lik İş Planı
    _add_bullets(
        "6. Genel Durum (~%75) ve Kalan %25'lik İş Planı",
        [
            "Tamamlanan Kısım (~%75): 20 makalelik literatür taraması ile veri hattı, kişi bazlı ayrım, 1D-CNN modeli, Flower FL, Opacus DP ve INT8 kuantizasyon kodlamaları ve ilk deney koşuları tamamlandı; literatür özeti yazımına başlanıyor.",
            "Kodlama Tarafında Kalan İşler: Çoklu rastgele tohum (3 seed) tekrarlarının ve istatistiksel doğrulamaların sonlandırılması; sınıf bazlı F1, Confusion Matrix ve gecikme/bellek analizlerinin kesinleştirilmesi.",
            "Bildiri Tarafında Yapılacaklar: İlk olarak yeni başlanan Literatür Özeti (İlgili Çalışmalar) ve Giriş bölümlerinin tamamlanması; ardından Yöntem ve Deneysel Kurulum bölümlerinin yazılması.",
            "Son Entegrasyon: Kesinleşen deney çıktılarının Sonuçlar ve Tartışma bölümlerine aktarılması ve IEEE bildiri formatında son kontrolün yapılması.",
        ],
    )

    out_pptx = get_path("docs/FedHAR_Q_Kisa_Ilerleme_Sunumu.pptx")
    prs.save(out_pptx)
    return out_pptx


def export_all() -> pd.DataFrame:
    logs = load_all_experiment_logs()
    df_summary = generate_summary_tables(logs)
    saved_plots = generate_all_plots(logs, df_summary)
    saved_en_plots = generate_english_plots(logs, df_summary)
    pptx_path = generate_presentation_pptx(df_summary)
    print(
        f"[DIŞA AKTARIM TAMAMLANDI] {len(saved_plots)} TR + {len(saved_en_plots)} EN grafik, "
        f"3 özet tablo ve PowerPoint sunumu ({pptx_path.name}) üretildi."
    )
    return df_summary


if __name__ == "__main__":
    export_all()
