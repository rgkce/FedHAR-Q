r"""
FedHAR-Q v3 — MJCS (Malaysian Journal of Computer Science, 2025) Dergi Şablonu Oluşturucu.

Girdi  : `v3/paper/manuscript-english/*.md` + `v3/paper/figures-english/*.png`
Çıktı  : `v3/docs/FedHAR_Q_v3_MJCS_Journal_EN.docx`

MJCS 2025 Format Kuralları:
- A4 (21.0 x 29.7 cm), tek sütun, sayfa numarasız (boş header/footer)
- Kenar boşlukları: Üst 3.0 cm, Alt 2.5 cm, Sol 2.5 cm, Sağ 2.0 cm
- Yazı tipi: Times New Roman 10 pt, tek satır aralığı, iki yana yaslı
- Başlık bloğu ortalanmış: ALL CAPS Bold başlık, yazar (11pt Bold Italic), kurum & e-posta, Received/Revised/Accepted
- ABSTRACT (10pt Bold Italic) + özet metni (10pt Italic) + Keywords: (10pt Bold Italic, '; ' ile ayrılmış)
- Bölümler: 1.0\tINTRODUCTION, 2.0\tRELATED WORK, ..., REFERENCES (ALL CAPS Bold)
- Alt bölümler: 1.1\tTitle Case (Bold)
- Şekil başlıkları altta, ortalanmış: Fig. 1: ...
- Tablo başlıkları üstte, ortalanmış: Table 1: ...
"""

from __future__ import annotations

import re
import shutil
import subprocess
import tempfile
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
OUT_DOCX = V3_ROOT / "docs" / "FedHAR_Q_v3_MJCS_Journal_EN.docx"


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


def _add_centered_run(
    doc: docx.Document,
    text: str,
    size_pt: float = 10,
    bold: bool = False,
    italic: bool = False,
    space_before: float = 0,
    space_after: float = 0,
    align: WD_ALIGN_PARAGRAPH = WD_ALIGN_PARAGRAPH.CENTER,
) -> docx.text.paragraph.Paragraph:
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.0
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(size_pt)
    r.bold = bold
    r.italic = italic
    r.font.color.rgb = RGBColor(0, 0, 0)
    return p


def _roman_to_arabic_heading(line: str, sec_num: int, sub_num: list[int]) -> str:
    s = line.strip()
    m_h1 = re.match(r"^#\s+(?:[IVX]+\.\s*)?(.+)$", s)
    if m_h1:
        title = m_h1.group(1).strip().upper()
        if title == "REFERENCES":
            return f"# REFERENCES"
        sub_num[0] = 0
        return f"# {sec_num}.0\t{title}"
    m_h2 = re.match(r"^###\s+([A-Z])\.\s*(.+)$", s)
    if m_h2:
        sub_num[0] += 1
        title = m_h2.group(2).strip()
        # MJCS Title Case for subsections
        return f"## {sec_num}.{sub_num[0]}\t{title}"
    m_h3 = re.match(r"^###\s+TABLE\s+([IVX]+)\s*:\s*(.+)$", s, flags=re.IGNORECASE)
    if m_h3:
        roman_map = {"I": "1", "II": "2", "III": "3", "IV": "4", "V": "5", "VI": "6", "VII": "7", "VIII": "8"}
        num = roman_map.get(m_h3.group(1).upper(), m_h3.group(1))
        keep_up = {"DP", "INT8", "FP32", "F1", "UCI", "HAR", "RDP", "E1", "E2", "E3", "E4", "E5", "E6", "E7", "LR", "CI", "SD", "Z-SCORE", "PTQ", "CNN", "FL", "DF"}
        words = m_h3.group(2).strip().split()
        fixed = []
        for i, w in enumerate(words):
            core = w.strip("()[],:;–—")
            if core.upper() in keep_up or re.match(r"^E[1-7][–-]E[1-7]$", core.upper()):
                fixed.append(w.replace(core, core.upper()))
            elif i == 0:
                fixed.append(w.capitalize())
            else:
                fixed.append(w.lower())
        return f"\nMARKTBLCAP Table {num}: {' '.join(fixed)}\n"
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

    # Additional compact MJCS journal tables appended neatly to Section 5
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
        # Clean stray horizontal rules and backticks
        sub_counter = [0]
        for line in raw.splitlines():
            st = line.strip()
            if st == "---":
                continue
            line = re.sub(r"\\tag\{([^}]+)\}", r"\\qquad \\text{(\1)}", line)
            if not st.startswith("```"):
                line = re.sub(r"`([^`]+)`", r"\1", line)
            if fname == "Section_9_References.md" and st.startswith("#"):
                out_lines.append("# REFERENCES")
                continue
            out_lines.append(_roman_to_arabic_heading(line, snum, sub_counter))
        out_lines.append("")

    full = "\n".join(out_lines)
    full = _normalize_body_refs(full)
    return full


def _get_abstract_and_keywords() -> tuple[str, str, str]:
    raw = (EN_DIR / "Section_0_Title_and_Abstract.md").read_text(encoding="utf-8")
    m_title = re.search(r"^#\s+(.+)$", raw, flags=re.MULTILINE)
    title = m_title.group(1).strip().upper() if m_title else "FEDHAR-Q"

    lines = [ln.strip() for ln in raw.splitlines() if ln.strip() and ln.strip() != "---"]
    abstract = ""
    kw_line = ""
    for i, ln in enumerate(lines):
        if ln.lower().startswith("## abstract") and i + 1 < len(lines):
            abstract = lines[i + 1]
        if "Index Terms" in ln:
            kws = re.sub(r"\*\*Index Terms—?\*\*\s*", "", ln).rstrip(".")
            kw_list = [k.strip() for k in kws.split(",") if k.strip()]
            kw_line = "; ".join(kw_list) + "."
    # Keep MJCS abstract strictly within 100-200 words
    abstract = abstract.replace(
        "Continuous human activity recognition on smartphones and wearable sensors exposes personal behavioral routines when raw inertial recordings leave user devices, whereas tight memory budgets on edge hardware demand compact neural inference.",
        "Wearable human activity recognition exposes behavioral routines when raw inertial data leave devices, while edge hardware demands compact inference.",
    )
    abstract = abstract.replace(
        "Using nine-channel raw inertial signals from the UCI Human Activity Recognition dataset under a subject-disjoint split",
        "Using nine-channel UCI HAR signals under a subject-disjoint split",
    )
    return title, abstract, kw_line


def main() -> None:
    pandoc_bin = shutil.which("pandoc")
    if not pandoc_bin:
        raise RuntimeError("pandoc bulunamadı!")

    title, abstract, keywords = _get_abstract_and_keywords()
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

        # Use pandoc's docx directly so ALL embedded images (word/media/*) & rId relationships stay intact!
        out = docx.Document(str(tmp_body_docx))

        # Page Setup: MJCS 2025 A4, single-column, Top 3.0cm, Bottom 2.5cm, Left 2.5cm, Right 2.0cm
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

        # Default Normal style: Times New Roman 10pt
        normal = out.styles["Normal"]
        normal.font.name = "Times New Roman"
        normal.font.size = Pt(10)
        normal.font.color.rgb = RGBColor(0, 0, 0)

        # Insert Front matter BEFORE the first body paragraph so images remain untouched
        anchor_p = out.paragraphs[0]

        def _ins_front(text: str, size_pt: float = 10, bold: bool = False, italic: bool = False, space_after: float = 0, align: WD_ALIGN_PARAGRAPH = WD_ALIGN_PARAGRAPH.CENTER):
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

        # Abstract & Keywords (MJCS: 10pt, italic abstract, bold italic Keywords with ';')
        _ins_front("ABSTRACT", size_pt=10, bold=True, italic=True, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=4)
        _ins_front(abstract, size_pt=10, italic=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=6)
        _ins_front("Keywords: " + keywords, size_pt=10, bold=True, italic=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=12)

        # Format every paragraph in the merged document to exact MJCS specs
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

            # Skip front-matter paragraphs already styled
            if txt in {title, "ABSTRACT", abstract} or txt.startswith("Rümeysa Gökçe") or txt.startswith("Keywords:") or txt.startswith("Received:"):
                continue

            is_h1 = p.style.name.startswith("Heading 1") or bool(re.match(r"^\d+\.0\t", txt)) or txt == "REFERENCES"
            is_h2 = p.style.name.startswith("Heading 2") or bool(re.match(r"^\d+\.\d+\t", txt))
            is_fig_cap = bool(re.match(r"^Fig\.\s+\d+:", txt))
            has_drawing = len(p._p.findall(".//" + qn("w:drawing"))) > 0
            has_disp_math = len(p._p.findall(".//" + qn("m:oMathPara"))) > 0

            # Resize embedded images cleanly to fit MJCS 16.5 cm single-column width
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

        # Format every table cleanly for MJCS single-column width (16.5 cm)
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
        print(f"[OK MJCS] {OUT_DOCX}")
        print(f"  Abstract words: {len(abstract.split())}")
        print(f"  Tables: {len(out.tables)}, Paragraphs: {len(out.paragraphs)}")
    finally:
        for p in (tmp_md_path, tmp_body_docx):
            if p.exists():
                p.unlink()


if __name__ == "__main__":
    main()
