r"""
FedHAR-Q v3 — `FedHAR_Q_v3_MJCS_Dergi_TR.docx` -> Doğal İngilizce (WP:AISIGNS Uyumlu) Çeviri Oluşturucu.

- Mevcut hiçbir `.docx` dosyasına DOKUNMAZ (`FedHAR_Q_v3_MJCS_Dergi_TR.docx`,
  `FedHAR_Q_v3_MJCS_Journal_EN.docx` ve `FedHAR_Q_v3_MJCS_Journal_EN_Humanized.docx` korunur).
- Yeni çıktı: `v3/docs/FedHAR_Q_v3_MJCS_Translated_from_TR_EN.docx`
- Tüm 3 gömülü İngilizce PNG görsel (`word/media/*`), 8 tablo, tüm denklemler ve
  20 kaynak (Ref [13] dahil) birebir korunur.
"""

from __future__ import annotations

import re
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

import docx
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor

V3_ROOT = Path(__file__).resolve().parents[2]
EN_DIR = V3_ROOT / "paper" / "manuscript-english"
FIG_DIR = V3_ROOT / "paper" / "figures-english"
OUT_DOCX = V3_ROOT / "docs" / "FedHAR_Q_v3_MJCS_Translated_from_TR_EN.docx"


def _set_table_borders(table: docx.table.Table) -> None:
    tbl_pr = table._tbl.tblPr
    existing = tbl_pr.find(qn("w:tblBorders"))
    if existing is not None:
        tbl_pr.remove(existing)
    borders = OxmlElement("w:tblBorders")
    for bname, sz, color in [
        ("top", "8", "000000"),
        ("bottom", "8", "000000"),
        ("insideH", "4", "888888"),
        ("left", "0", "FFFFFF"),
        ("right", "0", "FFFFFF"),
        ("insideV", "0", "FFFFFF"),
    ]:
        el = OxmlElement(f"w:{bname}")
        if sz == "0":
            el.set(qn("w:val"), "none")
        else:
            el.set(qn("w:val"), "single")
            el.set(qn("w:sz"), sz)
            el.set(qn("w:space"), "0")
            el.set(qn("w:color"), color)
        borders.append(el)
    tbl_pr.append(borders)


def _clean_ai_style(text: str) -> str:
    """Apply strict WP:AISIGNS / WP:USEDAI? plain-English cleanup before Pandoc build."""
    pairs = [
        # Em-dashes -> parentheses / commas / plain periods
        ("DP-SGD—with explicit per-client ", "DP-SGD (with explicit per-client "),
        ("verification—therefore", "verification)"),
        (" — 1,536 params", ", 1,536 params"),
        (" — 10,432 params", ", 10,432 params"),
        (" — 12,480 params", ", 12,480 params"),
        (" — 16,838 params", ", 16,838 params"),
        ("everywhere—and drops to", "everywhere and drops to"),
        ("dynamic)—meaning", "dynamic). In other words,"),
        (" — ", ", "),
        ("—", ", "),
        # Copula avoidance
        ("therefore serves as the practical formulation", "is therefore the practical formulation"),
        ("serves as ", "is "),
        ("stands as ", "is "),
        # Repetitive negative parallelism ('rather than')
        ("(window-level, rather than user-level)", "(window-level only; not user-level)"),
        ("rather than evaluating static INT8 inference", "and do not evaluate static INT8 inference"),
        ("rather than user-level client DP", "as opposed to user-level client DP"),
        ("rather than accelerating it", "and do not accelerate it"),
        ("rather than user-level (client-level) DP", "and not user-level (client-level) DP"),
        ("rather than strict participant-level anonymity", "and do not provide strict participant-level anonymity"),
        ("rather than user-level", "not user-level"),
        # Trailing superficial -ing participle clauses
        (", demonstrating that running multiple local epochs", ". They showed that running multiple local epochs"),
        (", ruling out destructive error compounding.", ". This rules out destructive error compounding."),
        ("while confining over 97% of dynamic errors", "and over 97% of dynamic errors stay"),
        ("while confining 97.8% of dynamic errors", "and 97.8% of dynamic errors stay"),
        (", confining ", ". They confine "),
        (", offering a plausible explanation for the observed drop", ". This offers a plausible explanation for the observed drop"),
        (", offering a possible explanation for why", ". This could explain why"),
        (", preserving exact post-processing immunity", ". This keeps post-processing immunity exact"),
        (", introducing a minor data-dependent preprocessing step", ". This adds a minor data-dependent preprocessing step"),
        ("without revisiting private client data", "without reading private client data again"),
        ("confirms balanced per-client budget expenditure.", "shows balanced per-client budget expenditure."),
        ("avoided destructive compounding", "did not cause destructive compounding"),
        ("eliminated private data reuse", "removed private data reuse"),
        # Formulaic transitions
        ("Conversely, on our desktop CPU environment", "On the other hand, on our desktop CPU environment"),
        ("Conversely, distinguishing WALKING", "By contrast, distinguishing WALKING"),
        ("Furthermore, ", "Also, "),
        ("Moreover, ", "In addition, "),
        ("Additionally, ", "Also, "),
        # Fix any spacing artifact
        (") ,", "),"),
        ("  ", " "),
    ]
    for old, new in pairs:
        text = text.replace(old, new)
    return text


def _smart_caption_en(cap: str) -> str:
    keep_up = {
        "DP", "INT8", "FP32", "F1", "UCI", "HAR", "RDP", "E1", "E2", "E3", "E4",
        "E5", "E6", "E7", "LR", "CI", "SD", "Z-SCORE", "PTQ", "CNN", "FL", "DF",
    }
    words = cap.strip().split()
    out = []
    for i, w in enumerate(words):
        core = w.strip("()[],:;–—")
        if core.upper() in keep_up or re.match(r"^E[1-7][–-]E[1-7]$", core.upper()):
            out.append(w.replace(core, core.upper()))
        elif i == 0:
            out.append(w.capitalize())
        else:
            out.append(w.lower())
    return " ".join(out)


def _roman_to_arabic_heading(line: str, sec_num: int, sub_num: list[int]) -> str:
    s = line.strip()
    m_h1 = re.match(r"^#\s+(?:[IVX]+\.\s*)?(.+)$", s)
    if m_h1:
        title = m_h1.group(1).strip().upper()
        if title == "REFERENCES":
            return "# REFERENCES"
        sub_num[0] = 0
        return f"# {sec_num}.0\t{title}"
    m_h2 = re.match(r"^###\s+([A-Z])\.\s*(.+)$", s)
    if m_h2:
        sub_num[0] += 1
        return f"## {sec_num}.{sub_num[0]}\t{m_h2.group(2).strip()}"
    m_h3 = re.match(r"^###\s+TABLE\s+([IVX]+)\s*:\s*(.+)$", s, flags=re.IGNORECASE)
    if m_h3:
        roman_map = {"I": "1", "II": "2", "III": "3", "IV": "4", "V": "5", "VI": "6", "VII": "7", "VIII": "8"}
        num = roman_map.get(m_h3.group(1).upper(), m_h3.group(1))
        return f"\nMARKTBLCAP Table {num}: {_smart_caption_en(m_h3.group(2))}\n"
    return line


def _normalize_body_refs(text: str) -> str:
    roman_map = [("VIII", "8"), ("VII", "7"), ("VI", "6"), ("IV", "4"), ("III", "3"), ("II", "2"), ("V", "5"), ("I", "1")]
    for rom, arb in roman_map:
        text = re.sub(rf"\bTable\s+{rom}\b", f"Table {arb}", text)
        text = re.sub(rf"\bTABLE\s+{rom}\b", f"Table {arb}", text)
    text = re.sub(r"\bFigure\s+(\d+)\b", r"Fig. \1", text)
    text = re.sub(r"\bFig\.\s+(\d+)\.", r"Fig. \1:", text)
    return text


def _build_body_markdown() -> str:
    section_files = [
        ("Section_1_Introduction.md", 1),
        ("Section_2_Related_Work.md", 2),
        ("Section_3_Methodology.md", 3),
        ("Section_4_Experimental_Setup.md", 4),
        ("Section_5_Experimental_Results.md", 5),
        ("Section_6_and_7_Discussion_and_Limitations.md", 6),
        ("Section_8_Conclusion_and_Future_Work.md", 7),
        ("Section_9_References.md", 8),
    ]

    extra_s5_tables = """
### TABLE V: PAIRED QUANTIZATION DIFFERENCES (INT8 MINUS FP32, N = 5 SEEDS, DF = 4)

| Pair | Regime | Metric | Mean Diff (pp) | SD (pp) | 95% CI | t-stat | p-value |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| E3 - E2 | No DP (∞) | Test Accuracy (%) | +0.014 | 0.066 | [-0.068, +0.096] | +0.476 | 0.6591 |
| E3 - E2 | No DP (∞) | Macro-F1 (%) | +0.012 | 0.064 | [-0.067, +0.091] | +0.421 | 0.6957 |
| E5 - E4 | Strict DP (ε_target=3.0) | Test Accuracy (%) | -0.728 | 0.336 | [-1.146, -0.310] | -4.840 | 0.0084 |
| E5 - E4 | Strict DP (ε_target=3.0) | Macro-F1 (%) | -1.072 | 0.369 | [-1.530, -0.614] | -6.502 | 0.0029 |
| E7 - E6 | Moderate DP (ε_target=8.0) | Test Accuracy (%) | -0.266 | 0.550 | [-0.948, +0.416] | -1.082 | 0.3400 |
| E7 - E6 | Moderate DP (ε_target=8.0) | Macro-F1 (%) | -0.304 | 0.647 | [-1.108, +0.500] | -1.050 | 0.3529 |

### TABLE VI: LEARNING-RATE CONTROL ABLATION (FP32, 5 SEEDS, LR = 0.002 VS TUNED DP LR)

| Condition | LR | Target ε | Realized Max ε | Test Acc (%) | Macro-F1 (%) | Dyn. Recall (%) | Stat. Recall (%) | Cross-Leak (%) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| E4 (tuned) | 0.008 | 3.00 | 2.9983 | 71.85 ± 4.78 | 68.83 ± 7.26 | 56.16 ± 9.92 | 85.80 ± 0.84 | 0.84 |
| E4_LR002 (control) | 0.002 | 3.00 | 2.9983 | 61.57 ± 1.18 | 52.94 ± 2.35 | 38.67 ± 1.62 | 81.94 ± 2.00 | 1.34 |
| E6 (tuned) | 0.005 | 8.00 | 7.9945 | 78.52 ± 3.46 | 77.20 ± 4.76 | 70.84 ± 6.66 | 85.35 ± 1.25 | 1.47 |
| E6_LR002 (control) | 0.002 | 8.00 | 7.9945 | 67.68 ± 4.72 | 62.35 ± 7.35 | 47.87 ± 9.41 | 85.28 ± 1.11 | 0.67 |

### TABLE VII: NORMALIZATION SENSITIVITY ANALYSIS (TRAIN-ONLY Z-SCORE VS FIXED RAW UNITS, 5 SEEDS)

| Condition | Normalization | Test Acc (%) | Macro-F1 (%) | Cross-Leak (%) | Clip Rate (seed=42) | Mean Grad Norm (seed=42) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| E4 | Train-only Z-score | 71.85 ± 4.78 | 68.83 ± 7.26 | 0.85 | 81.89% | 555.56 ± 1054.87 |
| E4_FIXNORM | Fixed (0, 1) raw | 64.48 ± 1.45 | 61.53 ± 1.93 | 4.74 | 86.80% | 765.28 ± 1747.72 |
| E6 | Train-only Z-score | 78.52 ± 3.46 | 77.20 ± 4.76 | 1.49 | 69.73% | 548.20 ± 1443.12 |
| E6_FIXNORM | Fixed (0, 1) raw | 67.16 ± 2.04 | 65.13 ± 2.75 | 7.11 | 72.46% | 862.52 ± 3462.07 |

### TABLE VIII: PER-ACTIVITY RECALL (%) UNDER TRAIN-ONLY Z-SCORE VS FIXED RAW SCALING (5-SEED MEAN)

| Condition | WALKING | UPSTAIRS | DOWNSTAIRS | SITTING | STANDING | LAYING |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| E4 (Z-score) | 82.0 | 48.1 | 34.7 | 72.1 | 84.1 | 99.9 |
| E4_FIXNORM (raw) | 63.4 | 39.1 | 21.8 | 73.6 | 82.7 | 94.7 |
| E6 (Z-score) | 66.6 | 75.5 | 70.6 | 75.4 | 81.7 | 98.1 |
| E6_FIXNORM (raw) | 54.1 | 56.3 | 33.5 | 76.4 | 79.1 | 94.8 |
"""

    out_lines: list[str] = []
    for fname, snum in section_files:
        raw = (EN_DIR / fname).read_text(encoding="utf-8")
        if fname == "Section_5_Experimental_Results.md":
            raw = raw.rstrip() + "\n\n" + extra_s5_tables.strip() + "\n"
        is_refs = fname == "Section_9_References.md"
        sub_counter = [0]
        for line in raw.splitlines():
            st = line.strip()
            if st == "---":
                continue
            line = re.sub(r"\\tag\{([^}]+)\}", r"\\qquad \\text{(\1)}", line)
            if not st.startswith("```"):
                line = re.sub(r"`([^`]+)`", r"\1", line)
            if is_refs:
                out_lines.append("# REFERENCES" if st.startswith("#") else line)
                continue
            line = _clean_ai_style(line)
            out_lines.append(_roman_to_arabic_heading(line, snum, sub_counter))
        out_lines.append("")

    full = "\n".join(out_lines)
    full = _normalize_body_refs(full)
    return full


def _get_front_matter() -> tuple[str, str, str]:
    title = "EVALUATING THE JOINT IMPACT OF DIFFERENTIAL PRIVACY AND QUANTIZATION ON FEDERATED HUMAN ACTIVITY RECOGNITION"
    abstract = (
        "Wearable human activity recognition exposes personal movement habits when raw inertial recordings leave user devices, "
        "and small edge devices have limited memory for inference. This study tests the combined effect of federated learning, "
        "sample-level differentially private stochastic gradient descent (window-level only; not user-level), and static eight-bit "
        "post-training integer quantization on classification accuracy and edge resource use. Using nine-channel UCI HAR signals "
        "under a subject-disjoint split (17 training, 4 validation, and 9 test participants), we train a 41,286-parameter "
        "one-dimensional convolutional neural network with group normalization. Static activation ranges are calibrated only on "
        "the disjoint validation proxy split without reading private client data again, which keeps post-processing immunity intact. "
        "Individual Rényi privacy budgets are checked across all 17 clients over five seeds (35 runs). Without privacy noise, "
        "federated training reaches 90.02% test accuracy compared with 93.47% for the centralized baseline. Pooled six-class "
        "confusion matrices show that privacy noise leaves static postures steady (85.80% recall at the strictest budget), and "
        "over 97% of dynamic errors stay inside the walking and stair classes. Eight-bit quantization shrinks model size by "
        "2.80 times and cuts peak memory by 42.0% without major accuracy loss, though it raises single-window desktop CPU latency."
    )
    keywords = "1D-CNN; differential privacy; federated learning; human activity recognition; post-training quantization; Rényi differential privacy; UCI HAR."
    return title, abstract, keywords


def main() -> None:
    pandoc_bin = shutil.which("pandoc")
    if not pandoc_bin:
        raise RuntimeError("pandoc bulunamadı!")

    title, abstract, keywords = _get_front_matter()
    body_md = _build_body_markdown()

    with tempfile.NamedTemporaryFile(mode="w", suffix=".md", encoding="utf-8", delete=False) as tmp_md:
        tmp_md.write(body_md)
        tmp_md_path = Path(tmp_md.name)
    tmp_body_docx = tmp_md_path.with_suffix(".docx")

    try:
        subprocess.run(
            [
                pandoc_bin,
                str(tmp_md_path),
                "-f",
                "markdown+tex_math_dollars+pipe_tables",
                "--resource-path",
                f"{EN_DIR};{FIG_DIR};.",
                "-t",
                "docx",
                "-o",
                str(tmp_body_docx),
            ],
            check=True,
        )

        # Open pandoc output directly so ALL 3 embedded PNGs stay intact!
        out = docx.Document(str(tmp_body_docx))

        sec = out.sections[0]
        sec.page_width = Cm(21.0)
        sec.page_height = Cm(29.7)
        sec.top_margin = Cm(3.0)
        sec.bottom_margin = Cm(2.5)
        sec.left_margin = Cm(2.5)
        sec.right_margin = Cm(2.0)
        sec.header.is_linked_to_previous = False
        sec.footer.is_linked_to_previous = False
        for hp in sec.header.paragraphs:
            hp.text = ""
        for fp in sec.footer.paragraphs:
            fp.text = ""

        normal = out.styles["Normal"]
        normal.font.name = "Times New Roman"
        normal.font.size = Pt(10)
        normal.font.color.rgb = RGBColor(0, 0, 0)

        anchor_p = out.paragraphs[0]

        def _ins_front(
            text: str,
            size_pt: float = 10,
            bold: bool = False,
            italic: bool = False,
            space_after: float = 0,
            align: WD_ALIGN_PARAGRAPH = WD_ALIGN_PARAGRAPH.CENTER,
        ):
            p = anchor_p.insert_paragraph_before("")
            p.alignment = align
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(space_after)
            p.paragraph_format.line_spacing = 1.0
            r = p.add_run(text)
            r.font.name = "Times New Roman"
            r.font.size = Pt(size_pt)
            r.bold = bold
            r.italic = italic
            r.font.color.rgb = RGBColor(0, 0, 0)
            return p

        _ins_front(title, size_pt=12, bold=True, space_after=10)
        _ins_front("Rümeysa Gökçe1* and [Second Author]2", size_pt=11, bold=True, italic=True, space_after=6)
        _ins_front("1Department of Computer Engineering, Süleyman Demirel University, Isparta, Türkiye", size_pt=10, space_after=2)
        _ins_front("2[Affiliation of Second Author], [City], Türkiye", size_pt=10, space_after=4)
        _ins_front("Emails: [email1@sdu.edu.tr]1*, [email2@affiliation]2", size_pt=10, space_after=2)
        _ins_front("*Corresponding author", size_pt=9, italic=True, space_after=8)
        _ins_front("Received: \t\t\tRevised: \t\t\tAccepted:", size_pt=10, italic=True, space_after=12)

        _ins_front("ABSTRACT", size_pt=10, bold=True, italic=True, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=4)
        _ins_front(abstract, size_pt=10, italic=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=6)
        _ins_front("Keywords: " + keywords, size_pt=10, bold=True, italic=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=12)

        for p in out.paragraphs:
            txt = p.text.strip()
            if txt.startswith("MARKTBLCAP "):
                clean = txt.replace("MARKTBLCAP ", "", 1).strip()
                for r in p.runs:
                    r.text = ""
                rn = p.add_run(clean)
                rn.font.name = "Times New Roman"
                rn.font.size = Pt(10)
                rn.bold = True
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.space_before = Pt(10)
                p.paragraph_format.space_after = Pt(3)
                p.paragraph_format.keep_with_next = True
                continue

            if (
                txt in {title, "ABSTRACT", abstract}
                or txt.startswith("Rümeysa Gökçe")
                or txt.startswith("Keywords:")
                or txt.startswith("Received:")
                or txt.startswith("1Department")
                or txt.startswith("2[Affiliation")
                or txt.startswith("Emails:")
                or txt == "*Corresponding author"
            ):
                continue

            is_h1 = p.style.name.startswith("Heading 1") or bool(re.match(r"^\d+\.0\t", txt)) or txt == "REFERENCES"
            is_h2 = p.style.name.startswith("Heading 2") or bool(re.match(r"^\d+\.\d+\t", txt))
            is_fig_cap = bool(re.match(r"^Fig\.\s+\d+:", txt))
            has_drawing = len(p._p.findall(".//" + qn("w:drawing"))) > 0
            has_disp_math = len(p._p.findall(".//" + qn("m:oMathPara"))) > 0

            if has_drawing:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.space_before = Pt(8)
                p.paragraph_format.space_after = Pt(2)
                for ext in p._p.findall(".//" + qn("wp:extent")):
                    cx = int(ext.get("cx", "0"))
                    cy = int(ext.get("cy", "0"))
                    max_cx = int(Inches(6.2).emu) if hasattr(Inches(6.2), "emu") else int(6.2 * 914400)
                    if cx > max_cx and cx > 0:
                        scale = max_cx / float(cx)
                        ext.set("cx", str(int(cx * scale)))
                        ext.set("cy", str(int(cy * scale)))
                        for a_ext in p._p.findall(".//" + qn("a:ext")):
                            if a_ext.get("cx") == str(cx):
                                a_ext.set("cx", str(int(cx * scale)))
                                a_ext.set("cy", str(int(cy * scale)))
                continue

            if is_fig_cap:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.space_before = Pt(2)
                p.paragraph_format.space_after = Pt(10)
            elif has_disp_math:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.space_before = Pt(4)
                p.paragraph_format.space_after = Pt(4)
            elif is_h1:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.space_before = Pt(12)
                p.paragraph_format.space_after = Pt(6)
                p.paragraph_format.keep_with_next = True
            elif is_h2:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.space_before = Pt(9)
                p.paragraph_format.space_after = Pt(4)
                p.paragraph_format.keep_with_next = True
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(8)
                p.paragraph_format.line_spacing = 1.0

            for r in p.runs:
                r.font.name = "Times New Roman"
                r.font.size = Pt(10)
                r.font.color.rgb = RGBColor(0, 0, 0)
                if is_h1 or is_h2:
                    r.bold = True

        for tbl in out.tables:
            tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
            _set_table_borders(tbl)
            ncols = len(tbl.columns)
            fsize = Pt(8) if ncols >= 9 else Pt(8.5) if ncols >= 7 else Pt(9)
            for ri, row in enumerate(tbl.rows):
                for cell in row.cells:
                    for cp in cell.paragraphs:
                        cp.paragraph_format.space_before = Pt(1.5)
                        cp.paragraph_format.space_after = Pt(1.5)
                        cp.paragraph_format.line_spacing = 1.0
                        for cr in cp.runs:
                            cr.font.name = "Times New Roman"
                            cr.font.size = fsize
                            cr.font.color.rgb = RGBColor(0, 0, 0)
                            if ri == 0:
                                cr.bold = True

        OUT_DOCX.parent.mkdir(parents=True, exist_ok=True)
        out.save(str(OUT_DOCX))

        # Automated audit
        with zipfile.ZipFile(OUT_DOCX) as z:
            media = sorted([(n, z.getinfo(n).file_size) for n in z.namelist() if n.startswith("word/media/")])
        vd = docx.Document(str(OUT_DOCX))
        body_txt = "\n".join(
            p.text for p in vd.paragraphs[: next(i for i, p in enumerate(vd.paragraphs) if p.text.strip().upper() == "REFERENCES")]
        )
        print(f"[OK TRANSLATED EN] {OUT_DOCX}")
        print(f"  Abstract words: {len(abstract.split())}")
        print(f"  Tables: {len(vd.tables)}, Embedded media: {len(media)} -> {media}")
        print(f"  Em-dashes (body): {body_txt.count('—')}")
        print(f"  'serves as': {body_txt.lower().count('serves as')}, 'rather than': {body_txt.lower().count('rather than')}")
        print(f"  'conversely': {body_txt.lower().count('conversely')}, 'ruling out': {body_txt.lower().count('ruling out')}, 'confining': {body_txt.lower().count('confining')}")
    finally:
        for p in (tmp_md_path, tmp_body_docx):
            if p.exists():
                p.unlink()


if __name__ == "__main__":
    main()
