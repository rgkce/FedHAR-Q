r"""
FedHAR-Q v2 Tam IEEE A4 2 Sütunlu (Maksimum 8 Sayfa) Bildiri Oluşturucu
(`v2/code/experiments/build_ieee_paper_v2.py`).

Resmî `paper/conference-template-a4.docx` şablonunu salt-okunur referans alarak:
1. Türkçe v2 Tam Bildiri: `v2/paper/manuscript/FedHAR_Q_v2_IEEE_A4_Bildiri.docx`
2. İngilizce v2 Tam Bildiri: `v2/paper/manuscript-english/FedHAR_Q_v2_IEEE_A4_Paper_EN.docx`
dosyalarını üretir.

Sayfa Bütçesi Optimizasyonu (Max 8 Sayfa Kuralı):
- Tek panelli grafikler (Şekil 1 / Fig. 1) ve kompakt katman tablosu (Tablo II / Table II)
  sütun kesmesi yapmadan doğrudan IEEE tek sütun genişliğinde (`3.25 inç`) çift sütun akışına yerleşir.
- Yalnızca geniş karşılaştırma tabloları ve çok panelli grafikler (özellikle 8 panelli `E1–E7`
  Confusion Matrix ızgarası) tam genişlikli (`6.50 inç`, `table*` / `figure*`) olarak ölçeklenir.
"""

from __future__ import annotations

import re
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

import docx
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt

V2_ROOT = Path(__file__).resolve().parents[2]
WORKSPACE_ROOT = V2_ROOT.parent
_TPL_PRIMARY = WORKSPACE_ROOT / "paper" / "conference-template-a4.docx"
_TPL_FALLBACK = WORKSPACE_ROOT / "unnecessary" / "conference-template-a4.docx"
TEMPLATE_A4_PATH = _TPL_PRIMARY if _TPL_PRIMARY.exists() else _TPL_FALLBACK

TR_MANUSCRIPT_DIR = V2_ROOT / "paper" / "manuscript"
TR_FIGURES_DIR = V2_ROOT / "paper" / "figures"
TR_OUTPUT_DOCX = TR_MANUSCRIPT_DIR / "FedHAR_Q_v2_IEEE_A4_Bildiri.docx"

EN_MANUSCRIPT_DIR = V2_ROOT / "paper" / "manuscript-english"
EN_FIGURES_DIR = V2_ROOT / "paper" / "figures-english"
EN_OUTPUT_DOCX = EN_MANUSCRIPT_DIR / "FedHAR_Q_v2_IEEE_A4_Paper_EN.docx"

REFERENCES_MD_PATH = V2_ROOT / "paper" / "references" / "IEEE_Kaynakca.md"


def prepare_transitional_template(strict_docx: Path, out_docx: Path, lang: str = "tr") -> Path:
    replacements = {
        b"http://purl.oclc.org/ooxml/officeDocument/relationships": b"http://schemas.openxmlformats.org/officeDocument/2006/relationships",
        b"http://purl.oclc.org/ooxml/wordprocessingml/main": b"http://schemas.openxmlformats.org/wordprocessingml/2006/main",
        b"http://purl.oclc.org/ooxml/drawingml/main": b"http://schemas.openxmlformats.org/drawingml/2006/main",
        b"http://purl.oclc.org/ooxml/drawingml/wordprocessingDrawing": b"http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing",
        b"http://purl.oclc.org/ooxml/officeDocument/math": b"http://schemas.openxmlformats.org/officeDocument/2006/math",
        b'w:conformance="strict"': b"",
    }

    with zipfile.ZipFile(strict_docx, "r") as zin:
        with zipfile.ZipFile(out_docx, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                data = zin.read(item.filename)
                if item.filename.endswith((".xml", ".rels")):
                    for k, v in replacements.items():
                        data = data.replace(k, v)
                if lang == "tr" and item.filename == "word/numbering.xml":
                    data = data.replace(b'val="Fig. %1."', b'val="\xc5\x9eekil %1."')
                    data = data.replace(b'val="TABLE %1. "', b'val="TABLO %1. "')
                zout.writestr(item, data)

    return out_docx


def _clean_heading_text(raw: str, level: int) -> str:
    t = raw.strip()
    if level == 1:
        t = re.sub(r"^[IVXLCDM]+\.\s+", "", t)
        t = re.sub(r"\s*\([A-Z\s&]+\)\s*$", "", t)
    elif level == 2:
        t = re.sub(r"^[A-Z]\.\s+", "", t)
    elif level == 3:
        t = re.sub(r"^\d+\)\s+", "", t)
    return t.strip()


def _build_combined_body_markdown(manuscript_dir: Path, chapter_files: Sequence[str]) -> str:
    out_lines: List[str] = []
    for fname in chapter_files:
        raw = (manuscript_dir / fname).read_text(encoding="utf-8")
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
                out_lines.append(f"# {_clean_heading_text(line[2:], level=1)}")
                continue
            if line.startswith("### "):
                out_lines.append(f"## {_clean_heading_text(line[4:], level=2)}")
                continue
            if line.startswith("#### "):
                out_lines.append(f"### {_clean_heading_text(line[5:], level=3)}")
                continue

            out_lines.append(line)
        out_lines.append("")
    return "\n".join(out_lines)


def _extract_tr_abstracts() -> Tuple[str, str, str, str]:
    text = (TR_MANUSCRIPT_DIR / "Bolum_0_Ozet_ve_Anahtar_Kelimeler.md").read_text(encoding="utf-8")
    text = re.sub(r"`([^`]+)`", r"\1", text)
    ozet_m = re.search(r"## Özet\s+(.+?)\s+\*\*Anahtar Kelimeler—\*\*\s*(.+?)(?:\s+---|\s*$)", text, flags=re.S)
    abs_m = re.search(r"## Abstract\s+(.+?)\s+\*\*Index Terms—\*\*\s*(.+)$", text.strip(), flags=re.S)
    ozet_txt = ozet_m.group(1).strip().replace("\n", " ") if ozet_m else ""
    kw_txt = ozet_m.group(2).strip().replace("\n", " ") if ozet_m else ""
    abs_txt = abs_m.group(1).strip().replace("\n", " ") if abs_m else ""
    idx_txt = abs_m.group(2).strip().replace("\n", " ") if abs_m else ""
    return ozet_txt, kw_txt, abs_txt, idx_txt


def _extract_en_abstract() -> Tuple[str, str]:
    text = (EN_MANUSCRIPT_DIR / "Section_0_Title_and_Abstract.md").read_text(encoding="utf-8")
    text = re.sub(r"`([^`]+)`", r"\1", text)
    abs_m = re.search(r"## Abstract\s+(.+?)\s+\*\*Index Terms—\*\*\s*(.+)$", text.strip(), flags=re.S)
    abs_txt = abs_m.group(1).strip().replace("\n", " ") if abs_m else ""
    idx_txt = abs_m.group(2).strip().replace("\n", " ") if abs_m else ""
    return abs_txt, idx_txt


def _extract_references_list() -> List[str]:
    raw = REFERENCES_MD_PATH.read_text(encoding="utf-8")
    refs: List[str] = []
    for line in raw.splitlines():
        s = line.strip()
        m = re.match(r"^\[\d+\]\s+(.+)$", s)
        if m:
            refs.append(m.group(1).strip())
    return refs


def _make_sectPr_xml(num_cols: int, top_pt: float = 38.0, bottom_pt: float = 42.0, is_continuous: bool = True) -> OxmlElement:
    top_twips = int(round(top_pt * 20))
    bottom_twips = int(round(bottom_pt * 20))
    lr_twips = 740  # ~13.0 mm IEEE A4 kenar boşluğu
    col_attr = 'w:num="2" w:space="260"' if num_cols == 2 else 'w:space="260"'
    type_xml = '<w:type w:val="continuous"/>' if is_continuous else ""

    xml_str = f"""
    <w:sectPr {nsdecls('w')}>
      {type_xml}
      <w:pgSz w:w="11906" w:h="16838" w:code="9"/>
      <w:pgMar w:top="{top_twips}" w:right="{lr_twips}" w:bottom="{bottom_twips}" w:left="{lr_twips}" w:header="500" w:footer="500" w:gutter="0"/>
      <w:cols {col_attr}/>
    </w:sectPr>
    """
    return parse_xml(xml_str)


def _insert_section_break_paragraph_before(elem: OxmlElement, num_cols_ending: int, top_pt: float = 38.0) -> None:
    p = OxmlElement("w:p")
    pPr = OxmlElement("w:pPr")
    spacing = parse_xml(f'<w:spacing {nsdecls("w")} w:before="0" w:after="0" w:line="20" w:lineRule="exact"/>')
    pPr.append(spacing)
    pPr.append(_make_sectPr_xml(num_cols=num_cols_ending, top_pt=top_pt, is_continuous=True))
    p.append(pPr)
    elem.addprevious(p)


def _insert_ieee_two_author_table_at_paragraph(
    doc: docx.Document,
    anchor_para: docx.text.paragraph.Paragraph,
    authors: Sequence[Dict[str, str]],
) -> None:
    tbl = doc.add_table(rows=1, cols=len(authors))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl_pr = tbl._tbl.tblPr

    for old_w in tbl_pr.findall(qn("w:tblW")):
        tbl_pr.remove(old_w)
    tbl_pr.append(parse_xml(f'<w:tblW {nsdecls("w")} w:w="5000" w:type="pct"/>'))

    for old_b in tbl_pr.findall(qn("w:tblBorders")):
        tbl_pr.remove(old_b)
    tbl_pr.append(
        parse_xml(
            f"""
            <w:tblBorders {nsdecls('w')}>
              <w:top w:val="none"/><w:left w:val="none"/>
              <w:bottom w:val="none"/><w:right w:val="none"/>
              <w:insideH w:val="none"/><w:insideV w:val="none"/>
            </w:tblBorders>
            """
        )
    )

    for col_idx, info in enumerate(authors):
        cell = tbl.cell(0, col_idx)
        tcPr = cell._tc.get_or_add_tcPr()
        tcPr.append(parse_xml(f'<w:tcW {nsdecls("w")} w:w="{int(5000 / len(authors))}" w:type="pct"/>'))

        lines_spec = [
            (info["name"], 10.5, False),
            (info["dept"], 9.5, True),
            (info["org"], 9.5, True),
            (info["city_country"], 9.5, False),
            (info["email"], 9.5, False),
        ]
        for l_idx, (line_txt, f_pt, is_italic) in enumerate(lines_spec):
            p = cell.paragraphs[0] if l_idx == 0 else cell.add_paragraph()
            p.style = doc.styles["Author"] if "Author" in doc.styles else doc.styles["Normal"]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(3 if l_idx == 0 else 0)
            p.paragraph_format.space_after = Pt(4 if l_idx == len(lines_spec) - 1 else 0.5)
            run = p.add_run(line_txt)
            run.font.name = "Times New Roman"
            run.font.size = Pt(f_pt)
            run.italic = is_italic
            run.bold = False

    anchor_para._p.addprevious(tbl._tbl)
    anchor_para._p.getparent().remove(anchor_para._p)


def _style_ieee_table(table: docx.table.Table, font_pt: float = 7.5) -> None:
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl_pr = table._tbl.tblPr
    for old_w in tbl_pr.findall(qn("w:tblW")):
        tbl_pr.remove(old_w)
    tbl_pr.append(parse_xml(f'<w:tblW {nsdecls("w")} w:w="5000" w:type="pct"/>'))

    for old_b in tbl_pr.findall(qn("w:tblBorders")):
        tbl_pr.remove(old_b)
    tbl_pr.append(
        parse_xml(
            f"""
            <w:tblBorders {nsdecls('w')}>
              <w:top w:val="single" w:sz="8" w:space="0" w:color="000000"/>
              <w:bottom w:val="single" w:sz="8" w:space="0" w:color="000000"/>
              <w:insideH w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/>
              <w:left w:val="none"/><w:right w:val="none"/><w:insideV w:val="none"/>
            </w:tblBorders>
            """
        )
    )

    for r_idx, row in enumerate(table.rows):
        trPr = row._tr.get_or_add_trPr()
        trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        if r_idx == 0:
            trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
        for cell in row.cells:
            tcPr = cell._tc.get_or_add_tcPr()
            if r_idx == 0:
                tcPr.append(
                    parse_xml(
                        f'<w:tcBorders {nsdecls("w")}><w:bottom w:val="single" w:sz="6" w:space="0" w:color="000000"/></w:tcBorders>'
                    )
                )
            for p in cell.paragraphs:
                p.paragraph_format.space_before = Pt(0.5)
                p.paragraph_format.space_after = Pt(0.5)
                p.paragraph_format.line_spacing = 0.96
                for run in p.runs:
                    run.font.name = "Times New Roman"
                    run.font.size = Pt(font_pt)
                    if r_idx == 0:
                        run.bold = True


def _render_ieee_v2_document(
    lang: str,
    title_text: str,
    authors: Sequence[Dict[str, str]],
    abstract_blocks: Sequence[Tuple[str, str]],
    manuscript_dir: Path,
    figures_dir: Path,
    chapter_files: Sequence[str],
    ref_heading: str,
    output_docx: Path,
    spanning_fig_indices: Sequence[int] = (2,),  # 0-based: Fig 1 & 2 single-col; 8-panel Fig 3 spans 2 cols
    spanning_tbl_indices: Sequence[int] = (0, 1, 3),  # Table III (idx 2, 3 rows) stays in 1 column!
) -> Path:
    pandoc_bin = shutil.which("pandoc")
    if not pandoc_bin:
        raise RuntimeError("Sistemde 'pandoc' bulunamadı!")

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        ref_docx = prepare_transitional_template(
            TEMPLATE_A4_PATH, tmp_path / f"ieee_a4_ref_{lang}.docx", lang=lang
        )

        clean_ref = docx.Document(str(ref_docx))
        body_el = clean_ref._body._body
        for child in list(body_el):
            if not child.tag.endswith("}sectPr"):
                body_el.remove(child)
        clean_ref_path = tmp_path / f"ieee_a4_clean_ref_{lang}.docx"
        clean_ref.save(str(clean_ref_path))

        body_md = _build_combined_body_markdown(manuscript_dir, chapter_files)
        refs_list = _extract_references_list()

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

        full_md_path = tmp_path / f"full_paper_{lang}.md"
        full_md_path.write_text("\n".join(full_md_lines), encoding="utf-8")

        raw_out_docx = tmp_path / f"raw_rendered_{lang}.docx"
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
                p.paragraph_format.space_before = Pt(5)
                p.paragraph_format.space_after = Pt(2)
            elif sname in ("Heading 2", "heading 2"):
                p.style = doc.styles["Heading 2"]
                p.paragraph_format.space_before = Pt(3.5)
                p.paragraph_format.space_after = Pt(1.5)
            elif sname in ("Heading 3", "heading 3"):
                p.style = doc.styles["Heading 3"]
                p.paragraph_format.space_before = Pt(2.5)
                p.paragraph_format.space_after = Pt(1)
            elif re.match(r"^(?:Şekil|Fig\.)\s+\d+\s*[.:]", txt):
                p.style = doc.styles["figure caption"]
                for run in p.runs:
                    run.text = re.sub(r"^(?:Şekil|Fig\.)\s*\d+\s*[.:]\s*", "", run.text)
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.space_before = Pt(1.5)
                p.paragraph_format.space_after = Pt(3.5)
            else:
                has_drawing = len(p._p.findall(".//" + qn("w:drawing"))) > 0
                has_disp_math = len(p._p.findall(".//" + qn("m:oMathPara"))) > 0
                if has_drawing:
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    p.paragraph_format.space_before = Pt(2)
                    p.paragraph_format.space_after = Pt(1)
                    figure_paras.append(p)
                elif has_disp_math:
                    p.style = doc.styles["equation"]
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    p.paragraph_format.space_before = Pt(1.5)
                    p.paragraph_format.space_after = Pt(1.5)
                elif sname in ("Compact", "List Paragraph") or p._p.find(".//" + qn("w:numPr")) is not None:
                    p.style = doc.styles["bullet list"]
                    p.paragraph_format.space_before = Pt(0)
                    p.paragraph_format.space_after = Pt(1.5)
                elif txt:
                    p.style = doc.styles["Body Text"]
                    p.paragraph_format.space_before = Pt(0)
                    p.paragraph_format.space_after = Pt(2.6)
                    p.paragraph_format.line_spacing = 1.0
                    for run in p.runs:
                        run.font.name = "Times New Roman"
                        run.font.size = Pt(10)

        if header_end_para is not None:
            pPr = header_end_para._p.get_or_add_pPr()
            pPr.append(_make_sectPr_xml(num_cols=1, top_pt=32.0, is_continuous=True))
            for r in header_end_para.runs:
                r.text = ""

        # Tablolar: IEEE >= 8pt standardında
        for t_idx, tbl in enumerate(list(doc.tables)):
            _style_ieee_table(tbl, font_pt=8.0)
            if t_idx in spanning_tbl_indices:
                tbl_el = tbl._tbl
                prev_el = tbl_el.getprevious()
                anchor_before = prev_el if prev_el is not None else tbl_el
                _insert_section_break_paragraph_before(anchor_before, num_cols_ending=2)
                p_after = OxmlElement("w:p")
                pPr_after = OxmlElement("w:pPr")
                pPr_after.append(
                    parse_xml(f'<w:spacing {nsdecls("w")} w:before="0" w:after="20" w:line="20" w:lineRule="exact"/>')
                )
                pPr_after.append(_make_sectPr_xml(num_cols=1, top_pt=38.0, is_continuous=True))
                p_after.append(pPr_after)
                tbl_el.addnext(p_after)

        if author_anchor_para is not None and authors:
            _insert_ieee_two_author_table_at_paragraph(doc, author_anchor_para, authors)

        # Şekiller: Tek sütun 3.32 inç, 8 panelli Confusion Matrix (Şekil 3 / Fig. 3) 6.65 inç
        for f_idx, shape in enumerate(doc.inline_shapes):
            target_w = 6.65 if f_idx in spanning_fig_indices else 3.32
            max_emu = int(Inches(target_w))
            if shape.width > 0 and shape.height > 0:
                ratio = shape.height / float(shape.width)
                shape.width = max_emu
                shape.height = int(max_emu * ratio)

        for f_idx, fp in enumerate(figure_paras):
            if f_idx in spanning_fig_indices:
                fp_el = fp._p
                _insert_section_break_paragraph_before(fp_el, num_cols_ending=2)
                next_el = fp_el.getnext()
                end_el = next_el if next_el is not None else fp_el
                p_after = OxmlElement("w:p")
                pPr_after = OxmlElement("w:pPr")
                pPr_after.append(
                    parse_xml(f'<w:spacing {nsdecls("w")} w:before="0" w:after="20" w:line="20" w:lineRule="exact"/>')
                )
                pPr_after.append(_make_sectPr_xml(num_cols=1, top_pt=38.0, is_continuous=True))
                p_after.append(pPr_after)
                end_el.addnext(p_after)

        final_sect = doc._body._body.find(qn("w:sectPr"))
        if final_sect is not None:
            doc._body._body.replace(final_sect, _make_sectPr_xml(num_cols=2, top_pt=38.0, is_continuous=True))

        for sec in doc.sections:
            for hp in sec.header.paragraphs:
                hp.text = ""
            for fp in sec.footer.paragraphs:
                fp.text = ""

        output_docx.parent.mkdir(parents=True, exist_ok=True)
        doc.save(str(output_docx))

    return output_docx


def build_v2_turkish_paper() -> Path:
    ozet_txt, kw_txt, abs_txt, idx_txt = _extract_tr_abstracts()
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
    tr_chapters = [
        "Bolum_1_Giris.md",
        "Bolum_2_Ilgili_Calismalar.md",
        "Bolum_3_Yontem.md",
        "Bolum_4_Deneysel_Kurulum.md",
        "Bolum_5_Deneysel_Sonuclar.md",
        "Bolum_6_ve_7_Tartisma_ve_Sinirliliklar.md",
        "Bolum_8_Sonuc_ve_Gelecek_Calismalar.md",
    ]
    abs_blocks = [(f"**Özet—**{ozet_txt}", f"**Anahtar Kelimeler—**{kw_txt}")]
    return _render_ieee_v2_document(
        lang="tr",
        title_text="Federatif İnsan Aktivite Tanımada Diferansiyel Gizlilik ve Kuantizasyonun Birlikte Etkisi",
        authors=authors_tr,
        abstract_blocks=abs_blocks,
        manuscript_dir=TR_MANUSCRIPT_DIR,
        figures_dir=TR_FIGURES_DIR,
        chapter_files=tr_chapters,
        ref_heading="KAYNAKÇA",
        output_docx=TR_OUTPUT_DOCX,
    )


def build_v2_english_paper() -> Path:
    abs_txt, idx_txt = _extract_en_abstract()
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
    en_chapters = [
        "Section_1_Introduction.md",
        "Section_2_Related_Work.md",
        "Section_3_Methodology.md",
        "Section_4_Experimental_Setup.md",
        "Section_5_Experimental_Results.md",
        "Section_6_and_7_Discussion_and_Limitations.md",
        "Section_8_Conclusion_and_Future_Work.md",
    ]
    return _render_ieee_v2_document(
        lang="en",
        title_text="Evaluating the Joint Impact of Differential Privacy and Quantization on Federated Human Activity Recognition",
        authors=authors_en,
        abstract_blocks=[(f"**Abstract—**{abs_txt}", f"**Index Terms—**{idx_txt}")],
        manuscript_dir=EN_MANUSCRIPT_DIR,
        figures_dir=EN_FIGURES_DIR,
        chapter_files=en_chapters,
        ref_heading="REFERENCES",
        output_docx=EN_OUTPUT_DOCX,
    )


if __name__ == "__main__":
    p_tr = build_v2_turkish_paper()
    print(f"[OK v2 TR] {p_tr}")
    p_en = build_v2_english_paper()
    print(f"[OK v2 EN] {p_en}")
