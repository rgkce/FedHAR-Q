r"""
FedHAR-Q v2 — Genişletilmiş (Tam 8 Sayfa, Hakem-Dostu) IEEE A4 Bildiri Oluşturucu
(`v2/code/experiments/build_ieee_paper_v2_8page.py`).

Önceki 7 sayfalık `FedHAR_Q_v2_IEEE_A4_Bildiri.docx` ve `FedHAR_Q_v2_IEEE_A4_Paper_EN.docx`
dosyalarına ve `.md` kaynaklarına HİÇ DOKUNMADAN, harici yeni dosyalar üretir:
  - Türkçe : `v2/paper/manuscript/FedHAR_Q_v2_IEEE_A4_Bildiri_8Sayfa.docx`
  - İngilizce: `v2/paper/manuscript-english/FedHAR_Q_v2_IEEE_A4_Paper_EN_8Pages.docx`

Eklenen 6 Hakem-Dostu Güçlendirme (Görsel sayısı yine MAKS. 3):
  1. 17 İstemcilik Poisson RDP Doğrulama Tablosu (3 grup: 4 / 11 / 2 istemci)
  2. FedHAR1DCNN Tek Sütunlu Kompakt Mimari ve Parametre Tablosu
  3. E4/E5 Yüksek Standart Sapma (±25% UP/DOWN F1) Teknik Açıklaması
  4. Önceki HAR Çalışmalarıyla Kısa Sayısal Konumlandırma (Sarkar, Sekaran, Albogamy)
  5. Yeniden Üretilebilirlik (Reproducibility) Notu (5 tohum, 19/19 test, sıfır test erişimi)
  6. Daha büyük, ferah ve okunaklı Şekil 3 / Fig. 3 (8 panelli Confusion Matrix: 6.85 inç)
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import build_ieee_paper_v2 as base_builder

V2_ROOT = Path(__file__).resolve().parents[2]
TR_DIR = V2_ROOT / "paper" / "manuscript"
EN_DIR = V2_ROOT / "paper" / "manuscript-english"
TR_FIG = V2_ROOT / "paper" / "figures"
EN_FIG = V2_ROOT / "paper" / "figures-english"

TR_OUT_8P = TR_DIR / "FedHAR_Q_v2_IEEE_A4_Bildiri_8Sayfa.docx"
EN_OUT_8P = EN_DIR / "FedHAR_Q_v2_IEEE_A4_Paper_EN_8Pages.docx"


def _insert_after_anchor(text: str, anchor: str, addition: str) -> str:
    if anchor not in text:
        raise ValueError(f"Anchor bulunamadı: {anchor[:60]!r}")
    return text.replace(anchor, anchor + "\n\n" + addition, 1)


def _replace_exact(text: str, old: str, new: str) -> str:
    if old not in text:
        raise ValueError(f"Hedef metin bulunamadı: {old[:60]!r}")
    return text.replace(old, new, 1)


def _build_augmented_tr_md() -> str:
    b1 = (TR_DIR / "Bolum_1_Giris.md").read_text(encoding="utf-8")
    b2 = (TR_DIR / "Bolum_2_Ilgili_Calismalar.md").read_text(encoding="utf-8")
    b3 = (TR_DIR / "Bolum_3_Yontem.md").read_text(encoding="utf-8")
    b4 = (TR_DIR / "Bolum_4_Deneysel_Kurulum.md").read_text(encoding="utf-8")
    b5 = (TR_DIR / "Bolum_5_Deneysel_Sonuclar.md").read_text(encoding="utf-8")
    b6 = (TR_DIR / "Bolum_6_ve_7_Tartisma_ve_Sinirliliklar.md").read_text(encoding="utf-8")
    b7 = (TR_DIR / "Bolum_8_Sonuc_ve_Gelecek_Calismalar.md").read_text(encoding="utf-8")

    # 1) Bölüm III.B'ye kompakt tek sütunlu FedHAR1DCNN mimari tablosu (TABLO II)
    b3 = _replace_exact(b3, "Tablo II", "Tablo II") if "Tablo II" in b3 else b3
    arch_tbl_tr = (
        "### TABLO II: FedHAR1DCNN KATMAN VE PARAMETRE YAPISI\n\n"
        "| Blok / Katman | İşlemler | Çıktı | Param. |\n"
        "| :--- | :--- | :---: | :---: |\n"
        "| Giriş / Çıkış | `QuantStub()` / `DeQuantStub()` | `(B,9,128)` | `0` |\n"
        "| Blok 1 | `Conv1d(9→32, k=5)` + `GN(8)` + `ReLU` + `MaxPool(2)` | `(B,32,64)` | `1.536` |\n"
        "| Blok 2 | `Conv1d(32→64, k=5)` + `GN(8)` + `ReLU` + `MaxPool(2)` | `(B,64,32)` | `10.432` |\n"
        "| Blok 3 | `Conv1d(64→64, k=3)` + `GN(8)` + `ReLU` + `AvgPool(4)` | `(B,64,4)` | `12.480` |\n"
        "| Sınıflandırıcı | `Linear(256→64)` + `ReLU` + `Drop(0,2)` + `Linear(64→6)` | `(B,6)` | `16.838` |\n"
        "| **Toplam** | **`FP32: 167,30 KB` / `INT8: 59,80 KB` (`2,80×`)** | **6 Sınıf** | **`41.286`** |"
    )
    b3 = _insert_after_anchor(b3, "adım fazını korur.", arch_tbl_tr)

    # 2) Bölüm IV ve V içindeki tablo numaralarını kaydır: II->III, III->V, IV->VI (+ yeni IV: RDP Tablosu)
    b4 = b4.replace("Tablo II", "Tablo III")
    b5 = b5.replace("Tablo IV", "Tablo VI").replace("TABLO IV", "TABLO VI")
    b5 = b5.replace("Tablo III", "Tablo V").replace("TABLO III", "TABLO V")
    b5 = b5.replace("Tablo II", "Tablo III").replace("TABLO II", "TABLO III")
    b6 = b6.replace("Tablo III", "Tablo V")

    # 3) Bölüm V.A'ya 17 istemcilik Poisson RDP Doğrulama Tablosu (TABLO IV)
    rdp_tbl_tr = (
        "### TABLO IV: 17 İSTEMCİ POISSON RDP DOĞRULAMA GRUPLARI (5 TOHUM, 170 KAYIT)\n\n"
        "| Grup | İstemci & $n_k$ | $q_k$ / $T_k$ | $1/(n_k\\delta)$ | $\\sigma_k$ (`E4`/`E6`) | $\\varepsilon_{k,30}$ (`E4`/`E6`) |\n"
        "| :--- | :---: | :---: | :---: | :---: | :---: |\n"
        "| Grup 1 | 4 (`281–316`) | `0,200` / `300` | `≥31,6×` | `4,73` / `2,18` | `2,998` / `7,994` |\n"
        "| Grup 2 | 11 (`321–383`) | `0,167` / `360` | `≥26,1×` | `4,34` / `2,01` | `2,991` / `7,994` |\n"
        "| Grup 3 | 2 (`392–408`) | `0,143` / `420` | `≥24,5×` | `4,02` / `1,88` | `2,993` / `7,995` |"
    )
    b5 = _insert_after_anchor(
        b5,
        "sıfır aşımla doğrulanmıştır.",
        "Bu üç adım grubuna ait bireysel doğrulama özetleri Tablo IV'te sunulmuştur.\n\n" + rdp_tbl_tr,
    )

    # 4) Bölüm V.C'ye E4/E5 yüksek standart sapma (±25% merdiven F1) teknik açıklaması
    std_note_tr = (
        "Dikkat çeken bir ayrıntı olarak, sıkı gizlilik koşulu `E4`'te `UPSTAIRS` (`±%25,79`) ve "
        "`DOWNSTAIRS` (`±%26,02`) sınıflarındaki yüksek tohum varyansı, $\\sigma_k \\approx 4,39$ düzeyindeki "
        "yoğun Gauss gürültüsü altında farklı rastgele tohumların dinamik yürüyüş penceresi tahminlerini "
        "kimi koşulda `WALKING`, kimi koşulda merdiven sınıflarından birine yönlendirmesinden kaynaklanır. "
        "Gizlilik bütçesi $\\varepsilon_2 = 8,0$ (`E6`) düzeyine gevşetildiğinde ince adım filtreleri kararlılık "
        "kazanmakta ve `UPSTAIRS` standart sapması `±%5,44`'e daralmaktadır."
    )
    b5 = _insert_after_anchor(b5, "merdiven inme sınıflarının kendi içindedir.", std_note_tr)

    # 5) Bölüm VI'ya önceki HAR çalışmalarıyla sayısal konumlandırma paragrafı
    lit_comp_tr = (
        "**Literatürle Sayısal Konumlandırma:** Gizliliksiz merkezi (`E1: %93,47`) ve federatif (`E2: %90,02`) "
        "sonuçlarımız, daha yüksek doğruluk raporlayan merkezi Sarkar vd. (`%99,45`, CWT + 2D-CNN + GA) [2], "
        "Raja Sekaran vd. (`%97,25`, ~183K parametreli TCN-GRU) [3] ve DP/INT8 içermeyen federatif Albogamy "
        "(`%95,60`, 1D-CNN + LSTM-GRU) [7] mimarileriyle doğrudan karşılaştırıldığında beklenen bir tasarım "
        "takasını yansıtır. Söz konusu modeller daha yüksek kapasite veya ağır zaman-frekans ön işlemesine "
        "dayanırken, `FedHAR-Q` katı sıfır sızıntılı kişi bazlı protokol altında ham 9 kanaldan yalnızca "
        "`41.286` parametre, DP uyumlu `GroupNorm` ve `59,80 KB` uç cihaz boyutuyla çalışarak resmi Rényi DP "
        "garantisi ile gerçek zamanlı sıkıştırılmış çıkarımı aynı hatta birleştirir."
    )
    b6 = _insert_after_anchor(b6, "yalnızca `%0,12`'sidir.", lit_comp_tr)

    # 6) Bölüm VII sonuna Yeniden Üretilebilirlik (Reproducibility) notu
    repro_tr = (
        "**Yeniden Üretilebilirlik Notu:** Tüm deneyler sabit beş rastgele tohumla (`42, 123, 999, 2024, 777`), "
        "YAML tabanlı konfigürasyon yönetimiyle ve `19/19` otomatik birim testiyle (kişi bazlı sızıntı yasağı, "
        "17 istemci Poisson RDP ve $\\delta \\ll 1/n_k$ doğrulaması, `val_proxy` saf son işleme kalibrasyonu) "
        "doğrulanmış; kilitli 9 kişilik test kümesine eğitim, model seçimi veya kalibrasyon sırasında hiç erişilmemiştir."
    )
    b7 = b7.rstrip() + "\n\n" + repro_tr + "\n"

    # Birleştirilmiş gövde markdown'ı
    parts = [b1, b2, b3, b4, b5, b6, b7]
    out_lines: List[str] = []
    import re
    for raw in parts:
        for line in raw.splitlines():
            s = line.strip()
            if s == "---":
                continue
            line = re.sub(r"\\tag\{([^}]+)\}", r"\\qquad \\text{(\1)}", line)
            if not s.startswith("```"):
                line = re.sub(r"`([^`]+)`", r"\1", line)
            m_tbl = re.match(
                r"^#{3,4}\s*(?:TABLO|TABLE)\s+[IVX]+\s*:\s*(.+)$",
                line.strip(),
                flags=re.IGNORECASE,
            )
            if m_tbl:
                out_lines.append("")
                out_lines.append(f"MARKTABLECAPTION {m_tbl.group(1).strip()}")
                out_lines.append("")
                continue
            if line.startswith("# "):
                out_lines.append(f"# {base_builder._clean_heading_text(line[2:], level=1)}")
                continue
            if line.startswith("### "):
                out_lines.append(f"## {base_builder._clean_heading_text(line[4:], level=2)}")
                continue
            if line.startswith("#### "):
                out_lines.append(f"### {base_builder._clean_heading_text(line[5:], level=3)}")
                continue
            out_lines.append(line)
        out_lines.append("")
    return "\n".join(out_lines)


def _build_augmented_en_md() -> str:
    s1 = (EN_DIR / "Section_1_Introduction.md").read_text(encoding="utf-8")
    s2 = (EN_DIR / "Section_2_Related_Work.md").read_text(encoding="utf-8")
    s3 = (EN_DIR / "Section_3_Methodology.md").read_text(encoding="utf-8")
    s4 = (EN_DIR / "Section_4_Experimental_Setup.md").read_text(encoding="utf-8")
    s5 = (EN_DIR / "Section_5_Experimental_Results.md").read_text(encoding="utf-8")
    s6 = (EN_DIR / "Section_6_and_7_Discussion_and_Limitations.md").read_text(encoding="utf-8")
    s7 = (EN_DIR / "Section_8_Conclusion_and_Future_Work.md").read_text(encoding="utf-8")

    # 1) Section III.B single-column compact FedHAR1DCNN table (TABLE II)
    arch_tbl_en = (
        "### TABLE II: FedHAR1DCNN LAYER AND PARAMETER SPECIFICATION\n\n"
        "| Stage | Operations | Output | Params |\n"
        "| :--- | :--- | :---: | :---: |\n"
        "| Entry / Exit | `QuantStub()` / `DeQuantStub()` | `(B,9,128)` | `0` |\n"
        "| Block 1 | `Conv1d(9→32, k=5)` + `GN(8)` + `ReLU` + `MaxPool(2)` | `(B,32,64)` | `1,536` |\n"
        "| Block 2 | `Conv1d(32→64, k=5)` + `GN(8)` + `ReLU` + `MaxPool(2)` | `(B,64,32)` | `10,432` |\n"
        "| Block 3 | `Conv1d(64→64, k=3)` + `GN(8)` + `ReLU` + `AvgPool(4)` | `(B,64,4)` | `12,480` |\n"
        "| Classifier | `Linear(256→64)` + `ReLU` + `Drop(0.2)` + `Linear(64→6)` | `(B,6)` | `16,838` |\n"
        "| **Total** | **`FP32: 167.30 KB` / `INT8: 59.80 KB` (`2.80×`)** | **6 Classes** | **`41,286`** |"
    )
    s3 = _insert_after_anchor(s3, "retain gait-phase transitions.", arch_tbl_en)

    # 2) Shift table references: II->III, III->V, IV->VI (+ new TABLE IV: RDP verification)
    s4 = s4.replace("Table II", "Table III")
    s5 = s5.replace("Table IV", "Table VI").replace("TABLE IV", "TABLE VI")
    s5 = s5.replace("Table III", "Table V").replace("TABLE III", "TABLE V")
    s5 = s5.replace("Table II", "Table III").replace("TABLE II", "TABLE III")
    s6 = s6.replace("Table III", "Table V")

    # 3) Section V.A 3-row 17-client Poisson RDP verification table (TABLE IV)
    rdp_tbl_en = (
        "### TABLE IV: 17-CLIENT POISSON RDP VERIFICATION TIERS (5 SEEDS, 170 AUDITS)\n\n"
        "| Tier | Clients & $n_k$ | $q_k$ / $T_k$ | $1/(n_k\\delta)$ | $\\sigma_k$ (`E4`/`E6`) | $\\varepsilon_{k,30}$ (`E4`/`E6`) |\n"
        "| :--- | :---: | :---: | :---: | :---: | :---: |\n"
        "| Tier 1 | 4 (`281–316`) | `0.200` / `300` | `≥31.6×` | `4.73` / `2.18` | `2.998` / `7.994` |\n"
        "| Tier 2 | 11 (`321–383`) | `0.167` / `360` | `≥26.1×` | `4.34` / `2.01` | `2.991` / `7.994` |\n"
        "| Tier 3 | 2 (`392–408`) | `0.143` / `420` | `≥24.5×` | `4.02` / `1.88` | `2.993` / `7.995` |"
    )
    s5 = _insert_after_anchor(
        s5,
        "(`E6/E7`).",
        "Table IV summarizes these three audited Poisson step tiers.\n\n" + rdp_tbl_en,
    )

    # 4) Section V.C explanation of high UP/DOWN std in E4/E5
    std_note_en = (
        "One notable dispersion pattern in Table VI is the wide seed standard deviation for `UPSTAIRS` "
        "(`±25.79%`) and `DOWNSTAIRS` (`±26.02%`) under strict privacy (`E4`). Under heavy Gaussian noise "
        "($\\sigma_k \\approx 4.39$), different random seeds collapse dynamic gait predictions toward different "
        "majority locomotion classes—some seeds favor `WALKING`, while others favor one of the stair classes. "
        "Relaxing the budget to $\\varepsilon_2 = 8.0$ (`E6`) stabilizes fine step-phase filters and reduces "
        "`UPSTAIRS` dispersion sharply to `±5.44%`."
    )
    s5 = _insert_after_anchor(s5, "inside the walking-and-stairs sub-matrix.", std_note_en)

    # 5) Section VI quantitative positioning paragraph vs prior HAR studies
    lit_comp_en = (
        "**Quantitative Positioning Against Prior HAR Work:** Comparing our non-private baselines "
        "(`E1: 93.47%`, `E2: 90.02%`) against higher-capacity centralized pipelines such as Sarkar *et al.* "
        "(`99.45%`, CWT + 2D-CNN + GA) [2], Raja Sekaran *et al.* (`97.25%`, ~183K-parameter TCN-GRU) [3], "
        "and non-private federated Albogamy (`95.60%`, 1D-CNN + LSTM-GRU) [7] reflects an intentional "
        "edge-privacy trade-off. Whereas those models rely on heavier backbones or wavelet preprocessing "
        "without DP or integer deployment, `FedHAR-Q` operates directly on nine raw channels with just "
        "`41,286` parameters, DP-compatible `GroupNorm`, a zero-leakage subject-disjoint split, and a "
        "`59.80 KB` strict post-processing `INT8` footprint."
    )
    s6 = _insert_after_anchor(s6, "`0.12%` of the real-time budget.", lit_comp_en)

    # 6) Section VII Reproducibility Note
    repro_en = (
        "**Reproducibility Note:** All runs use five fixed random seeds (`42, 123, 999, 2024, 777`), "
        "declarative YAML configuration files, and `19/19` automated unit tests verifying subject-disjoint "
        "zero leakage, 17-client Poisson RDP with $\\delta \\ll 1/n_k$, and strict `val_proxy` post-processing "
        "calibration. The locked 9-subject test partition was never accessed during training, checkpoint "
        "selection, or quantization calibration."
    )
    s7 = s7.rstrip() + "\n\n" + repro_en + "\n"

    parts = [s1, s2, s3, s4, s5, s6, s7]
    out_lines: List[str] = []
    import re
    for raw in parts:
        for line in raw.splitlines():
            s = line.strip()
            if s == "---":
                continue
            line = re.sub(r"\\tag\{([^}]+)\}", r"\\qquad \\text{(\1)}", line)
            if not s.startswith("```"):
                line = re.sub(r"`([^`]+)`", r"\1", line)
            m_tbl = re.match(
                r"^#{3,4}\s*(?:TABLO|TABLE)\s+[IVX]+\s*:\s*(.+)$",
                line.strip(),
                flags=re.IGNORECASE,
            )
            if m_tbl:
                out_lines.append("")
                out_lines.append(f"MARKTABLECAPTION {m_tbl.group(1).strip()}")
                out_lines.append("")
                continue
            if line.startswith("# "):
                out_lines.append(f"# {base_builder._clean_heading_text(line[2:], level=1)}")
                continue
            if line.startswith("### "):
                out_lines.append(f"## {base_builder._clean_heading_text(line[4:], level=2)}")
                continue
            if line.startswith("#### "):
                out_lines.append(f"### {base_builder._clean_heading_text(line[5:], level=3)}")
                continue
            out_lines.append(line)
        out_lines.append("")
    return "\n".join(out_lines)


def _render_custom_8p(
    lang: str,
    title_text: str,
    authors: Sequence[Dict[str, str]],
    abstract_blocks: Sequence[Tuple[str, str]],
    manuscript_dir: Path,
    figures_dir: Path,
    body_md: str,
    ref_heading: str,
    output_docx: Path,
) -> Path:
    """
    `build_ieee_paper_v2._render_ieee_v2_document` fonksiyonunun aynı şablon ve
    OMML denklem motorunu kullanarak, özel genişletilmiş `body_md` içeriğini
    `TABLO I..VI` (kompakt II, IV, V tek sütunda; geniş I, III, VI çift sütunda)
    ve `Şekil 1..3` (Fig 1–2 tek sütunda; büyük 6.80 inç Confusion Matrix Fig 3 çift sütunda)
    ile tam 8 sayfalık yeni bir `.docx` olarak üretir.
    """
    import re
    import shutil
    import subprocess
    import tempfile
    import docx
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement, parse_xml
    from docx.oxml.ns import nsdecls, qn
    from docx.shared import Inches, Pt

    spanning_fig_indices = (2,)        # Fig 1 & 2 single col; Fig 3 (8-panel Confusion Matrix) spans 2 cols
    spanning_tbl_indices = (0, 2, 5)   # TABLE I (6-row), III (E1-E7), VI (per-class F1) span 2 cols; II, IV, V stay single col!

    pandoc_bin = shutil.which("pandoc")
    if not pandoc_bin:
        raise RuntimeError("Sistemde 'pandoc' bulunamadı!")

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        ref_docx = base_builder.prepare_transitional_template(
            base_builder.TEMPLATE_A4_PATH, tmp_path / f"ieee_a4_ref8_{lang}.docx", lang=lang
        )

        clean_ref = docx.Document(str(ref_docx))
        body_el = clean_ref._body._body
        for child in list(body_el):
            if not child.tag.endswith("}sectPr"):
                body_el.remove(child)
        clean_ref_path = tmp_path / f"ieee_a4_clean_ref8_{lang}.docx"
        clean_ref.save(str(clean_ref_path))

        refs_list = base_builder._extract_references_list()
        full_md_lines = [
            f"MARKTITLE {title_text}",
            "",
            "MARKAUTHORBLOCK",
            "",
            "MARKHEADEREND",
            "",
        ]
        for abs_line, kw_line in abstract_blocks:
            full_md_lines.append(f"MARKABSTRACT {abs_line}")
            full_md_lines.append("")
            full_md_lines.append(f"MARKKEYWORDS {kw_line}")
            full_md_lines.append("")

        full_md_lines.extend([body_md, "", f"MARKREFHEADING {ref_heading}", ""])
        for r_item in refs_list:
            full_md_lines.append(f"MARKREFITEM {r_item}")
            full_md_lines.append("")

        full_md_path = tmp_path / f"full_paper8_{lang}.md"
        full_md_path.write_text("\n".join(full_md_lines), encoding="utf-8")

        raw_out_docx = tmp_path / f"raw_rendered8_{lang}.docx"
        resource_path = f"{manuscript_dir};{figures_dir};{V2_ROOT}"
        subprocess.run(
            [
                pandoc_bin,
                str(full_md_path),
                "-f",
                "markdown+tex_math_dollars+pipe_tables",
                "--reference-doc",
                str(clean_ref_path),
                "--resource-path",
                resource_path,
                "-t",
                "docx",
                "-o",
                str(raw_out_docx),
            ],
            check=True,
        )

        doc = docx.Document(str(raw_out_docx))

        def _strip_prefix_token(p: docx.text.paragraph.Paragraph, token: str) -> None:
            stripped = False
            for run in p.runs:
                if not stripped:
                    if run.text.startswith(token + " "):
                        run.text = run.text[len(token) + 1 :]
                        stripped = True
                    elif run.text.startswith(token):
                        run.text = run.text[len(token) :]
                        stripped = True
                if stripped and run.text:
                    run.text = run.text.lstrip()
                    return

        author_anchor_para = None
        header_end_para = None
        figure_paras: List[docx.text.paragraph.Paragraph] = []

        for p in list(doc.paragraphs):
            txt = p.text.strip()
            sname = p.style.name if p.style else ""

            if txt.startswith("MARKTITLE"):
                _strip_prefix_token(p, "MARKTITLE")
                p.style = doc.styles["paper title"]
            elif txt == "MARKAUTHORBLOCK":
                author_anchor_para = p
            elif txt == "MARKHEADEREND":
                header_end_para = p
            elif txt.startswith("MARKABSTRACT"):
                _strip_prefix_token(p, "MARKABSTRACT")
                p.style = doc.styles["Abstract"]
            elif txt.startswith("MARKKEYWORDS"):
                _strip_prefix_token(p, "MARKKEYWORDS")
                p.style = doc.styles["Keywords"]
            elif txt.startswith("MARKTABLECAPTION"):
                _strip_prefix_token(p, "MARKTABLECAPTION")
                p.style = doc.styles["table head"]
                p.paragraph_format.space_before = Pt(3)
                p.paragraph_format.space_after = Pt(1.5)
            elif txt.startswith("MARKREFHEADING"):
                _strip_prefix_token(p, "MARKREFHEADING")
                p.style = doc.styles["Heading 5"]
            elif txt.startswith("MARKREFITEM"):
                _strip_prefix_token(p, "MARKREFITEM")
                p.style = doc.styles["references"]
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(1.2)
                p.paragraph_format.line_spacing = 0.96
                for run in p.runs:
                    run.font.name = "Times New Roman"
                    run.font.size = Pt(8)
            elif sname in ("Heading 1", "heading 1"):
                p.style = doc.styles["Heading 1"]
                p.paragraph_format.space_before = Pt(5.2)
                p.paragraph_format.space_after = Pt(2.0)
            elif sname in ("Heading 2", "heading 2"):
                p.style = doc.styles["Heading 2"]
                p.paragraph_format.space_before = Pt(3.8)
                p.paragraph_format.space_after = Pt(1.5)
            elif sname in ("Heading 3", "heading 3"):
                p.style = doc.styles["Heading 3"]
                p.paragraph_format.space_before = Pt(2.5)
                p.paragraph_format.space_after = Pt(1.0)
            elif re.match(r"^(?:Şekil|Fig\.)\s+\d+\s*[.:]", txt):
                p.style = doc.styles["figure caption"]
                for run in p.runs:
                    run.text = re.sub(r"^(?:Şekil|Fig\.)\s*\d+\s*[.:]\s*", "", run.text)
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.space_before = Pt(1.8)
                p.paragraph_format.space_after = Pt(4.0)
            else:
                has_drawing = len(p._p.findall(".//" + qn("w:drawing"))) > 0
                has_disp_math = len(p._p.findall(".//" + qn("m:oMathPara"))) > 0
                if has_drawing:
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    p.paragraph_format.space_before = Pt(2.2)
                    p.paragraph_format.space_after = Pt(1.2)
                    figure_paras.append(p)
                elif has_disp_math:
                    p.style = doc.styles["equation"]
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    p.paragraph_format.space_before = Pt(1.6)
                    p.paragraph_format.space_after = Pt(1.6)
                elif sname in ("Compact", "List Paragraph") or p._p.find(".//" + qn("w:numPr")) is not None:
                    p.style = doc.styles["bullet list"]
                    p.paragraph_format.space_before = Pt(0)
                    p.paragraph_format.space_after = Pt(1.5)
                elif txt:
                    p.style = doc.styles["Body Text"]
                    p.paragraph_format.space_before = Pt(0)
                    p.paragraph_format.space_after = Pt(2.4)
                    p.paragraph_format.line_spacing = 1.0
                    for run in p.runs:
                        run.font.name = "Times New Roman"
                        run.font.size = Pt(10)

        if header_end_para is not None:
            pPr = header_end_para._p.get_or_add_pPr()
            pPr.append(base_builder._make_sectPr_xml(num_cols=1, top_pt=32.0, is_continuous=True))
            for r in header_end_para.runs:
                r.text = ""

        for t_idx, tbl in enumerate(list(doc.tables)):
            base_builder._style_ieee_table(tbl, font_pt=7.8 if t_idx in spanning_tbl_indices else 7.2)
            if t_idx in spanning_tbl_indices:
                tbl_el = tbl._tbl
                prev_el = tbl_el.getprevious()
                anchor_before = prev_el if prev_el is not None else tbl_el
                base_builder._insert_section_break_paragraph_before(anchor_before, num_cols_ending=2)
                p_after = OxmlElement("w:p")
                pPr_after = OxmlElement("w:pPr")
                pPr_after.append(
                    parse_xml(f'<w:spacing {nsdecls("w")} w:before="0" w:after="20" w:line="20" w:lineRule="exact"/>')
                )
                pPr_after.append(base_builder._make_sectPr_xml(num_cols=1, top_pt=38.0, is_continuous=True))
                p_after.append(pPr_after)
                tbl_el.addnext(p_after)

        if author_anchor_para is not None and authors:
            base_builder._insert_ieee_two_author_table_at_paragraph(doc, author_anchor_para, authors)

        # Şekil 3 / Fig. 3 (8 panelli Confusion Matrix) daha ferah ve okunaklı: 6.80 inç!
        for f_idx, shape in enumerate(doc.inline_shapes):
            target_w = 6.80 if f_idx in spanning_fig_indices else 3.30
            max_emu = int(Inches(target_w))
            if shape.width > 0 and shape.height > 0:
                ratio = shape.height / float(shape.width)
                shape.width = max_emu
                shape.height = int(max_emu * ratio)

        for f_idx, fp in enumerate(figure_paras):
            if f_idx in spanning_fig_indices:
                fp_el = fp._p
                base_builder._insert_section_break_paragraph_before(fp_el, num_cols_ending=2)
                next_el = fp_el.getnext()
                end_el = next_el if next_el is not None else fp_el
                p_after = OxmlElement("w:p")
                pPr_after = OxmlElement("w:pPr")
                pPr_after.append(
                    parse_xml(f'<w:spacing {nsdecls("w")} w:before="0" w:after="20" w:line="20" w:lineRule="exact"/>')
                )
                pPr_after.append(base_builder._make_sectPr_xml(num_cols=1, top_pt=38.0, is_continuous=True))
                p_after.append(pPr_after)
                end_el.addnext(p_after)

        final_sect = doc._body._body.find(qn("w:sectPr"))
        if final_sect is not None:
            doc._body._body.replace(final_sect, base_builder._make_sectPr_xml(num_cols=2, top_pt=38.0, is_continuous=True))

        for sec in doc.sections:
            for hp in sec.header.paragraphs:
                hp.text = ""
            for fp in sec.footer.paragraphs:
                fp.text = ""

        output_docx.parent.mkdir(parents=True, exist_ok=True)
        doc.save(str(output_docx))

    return output_docx


def build_both_8page_papers() -> Tuple[Path, Path]:
    ozet_txt, kw_txt, _, _ = base_builder._extract_tr_abstracts()
    authors_tr = [
        {
            "name": "Rümeysa Gökçe",
            "dept": "Bilgisayar Mühendisliği Bölümü",
            "org": "Süleyman Demirel Üniversitesi",
            "city_country": "Şehir, Türkiye",
            "email": "e-posta@sdu.edu.tr",
        },
        {
            "name": "İkinci Yazar Adı Soyadı",
            "dept": "Bilgisayar Mühendisliği Bölümü",
            "org": "Süleyman Demirel Üniversitesi",
            "city_country": "Şehir, Türkiye",
            "email": "ikinci.yazar@sdu.edu.tr",
        },
    ]
    tr_out = _render_custom_8p(
        lang="tr",
        title_text="Federatif İnsan Aktivite Tanımada Diferansiyel Gizlilik ve Kuantizasyonun Birlikte Etkisi",
        authors=authors_tr,
        abstract_blocks=[(f"**Özet—**{ozet_txt}", f"**Anahtar Kelimeler—**{kw_txt}")],
        manuscript_dir=TR_DIR,
        figures_dir=TR_FIG,
        body_md=_build_augmented_tr_md(),
        ref_heading="KAYNAKÇA",
        output_docx=TR_OUT_8P,
    )

    abs_txt, idx_txt = base_builder._extract_en_abstract()
    authors_en = [
        {
            "name": "Rümeysa Gökçe",
            "dept": "Department of Computer Engineering",
            "org": "Süleyman Demirel University",
            "city_country": "City, Turkey",
            "email": "email@sdu.edu.tr",
        },
        {
            "name": "Second Author Name Surname",
            "dept": "Department of Computer Engineering",
            "org": "Süleyman Demirel University",
            "city_country": "City, Turkey",
            "email": "second.author@sdu.edu.tr",
        },
    ]
    en_out = _render_custom_8p(
        lang="en",
        title_text="Evaluating the Joint Impact of Differential Privacy and Quantization on Federated Human Activity Recognition",
        authors=authors_en,
        abstract_blocks=[(f"**Abstract—**{abs_txt}", f"**Index Terms—**{idx_txt}")],
        manuscript_dir=EN_DIR,
        figures_dir=EN_FIG,
        body_md=_build_augmented_en_md(),
        ref_heading="REFERENCES",
        output_docx=EN_OUT_8P,
    )
    return tr_out, en_out


if __name__ == "__main__":
    p_tr, p_en = build_both_8page_papers()
    print(f"[OK 8P TR] {p_tr}")
    print(f"[OK 8P EN] {p_en}")
