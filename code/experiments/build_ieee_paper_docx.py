r"""
FedHAR-Q Tam IEEE A4 Konferans Bildirisi Oluşturucu (`code/experiments/build_ieee_paper_docx.py`).

Bu betik, `paper/conference-template-a4.docx` resmî IEEE A4 şablonunu temel alarak
yazılan tüm bölümleri (`Özet/Abstract`, `Bölüm I`–`VIII`, `Tablo I`–`V`, `Şekil 1`–`4` ve
`Kaynakça [1]`–`[20]`) şablonun orijinal IEEE stilleri (`papertitle`, `Author`, `Abstract`,
`Keywords`, `Heading1`–`5`, `BodyText`, `bulletlist`, `figurecaption`, `tablehead`,
`references`), çift sütunlu sayfa yapısı ve gerçek Microsoft Word denklemleriyle (`OMML`)
tek bir yayına hazır Word dosyasında (`paper/manuscript/FedHAR_Q_IEEE_A4_Bildiri.docx`) birleştirir.
"""

from __future__ import annotations

import copy
import re
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path
from typing import List, Tuple

import docx
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Mm, Pt

ROOT_DIR = Path(__file__).resolve().parents[2]
TEMPLATE_A4_PATH = ROOT_DIR / "paper" / "conference-template-a4.docx"
MANUSCRIPT_DIR = ROOT_DIR / "paper" / "manuscript"
FIGURES_DIR = ROOT_DIR / "paper" / "figures"
REFERENCES_MD_PATH = ROOT_DIR / "paper" / "references" / "IEEE_Kaynakca.md"
OUTPUT_DOCX_PATH = MANUSCRIPT_DIR / "FedHAR_Q_IEEE_A4_Bildiri.docx"


def prepare_transitional_template(strict_docx: Path, out_docx: Path) -> Path:
    """
    IEEE'nin Strict OOXML (`purl.oclc.org`) şablonunu tüm stilleri, numaralandırma
    kurallarını ve sayfa ölçülerini koruyarak standart OOXML'e dönüştürür ve
    Şekil/Tablo otomatik etiketlerini Türkçeleştirir (`Şekil 1.`, `TABLO I.`).
    """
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
                if item.filename == "word/numbering.xml":
                    data = data.replace(b'val="Fig. %1."', b'val="\xc5\x9eekil %1."')
                    data = data.replace(b'val="TABLE %1. "', b'val="TABLO %1. "')
                zout.writestr(item, data)

    return out_docx


def _clean_heading_text(raw: str, level: int) -> str:
    """
    IEEE şablonunda Heading1 (`I.`), Heading2 (`A.`) ve Heading3 (`1)`) otomatik
    numaralandırıldığı için metin başındaki mükerrer numaraları ve parantez içi
    İngilizce alt çevirileri temizler.
    """
    t = raw.strip()
    if level == 1:
        # "I. GİRİŞ (INTRODUCTION)" -> "GİRİŞ"
        t = re.sub(r"^[IVXLCDM]+\.\s+", "", t)
        t = re.sub(r"\s*\([A-Z\s&]+\)\s*$", "", t)
    elif level == 2:
        # "A. Alt Başlık" -> "Alt Başlık"
        t = re.sub(r"^[A-Z]\.\s+", "", t)
    elif level == 3:
        # "1) Alt Başlık" -> "Alt Başlık"
        t = re.sub(r"^\d+\)\s+", "", t)
    return t.strip()


def _build_combined_body_markdown() -> str:
    """Bölüm I'den Bölüm VIII'e kadar olan gövde Markdown dosyalarını temizleyip birleştirir."""
    chapter_files = [
        "Bolum_1_Giris.md",
        "Bolum_2_Ilgili_Calismalar.md",
        "Bolum_3_Yontem.md",
        "Bolum_4_Deneysel_Kurulum.md",
        "Bolum_5_Deneysel_Sonuclar.md",
        "Bolum_6_ve_7_Tartisma_ve_Sinirliliklar.md",
        "Bolum_8_Sonuc_ve_Gelecek_Calismalar.md",
    ]

    out_lines: List[str] = []

    for fname in chapter_files:
        raw = (MANUSCRIPT_DIR / fname).read_text(encoding="utf-8")
        for line in raw.splitlines():
            s = line.strip()
            if s == "---":
                continue

            # Denklemlerde \tag{n} -> \qquad \text{(n)}
            line = re.sub(r"\\tag\{([^}]+)\}", r"\\qquad \\text{(\1)}", line)
            # Düz metindeki gereksiz ters tırnakları (`FP32` -> FP32) temizle (IEEE görünümü)
            if not s.startswith("```"):
                line = re.sub(r"`([^`]+)`", r"\1", line)

            # Tablo başlıklarını özel işaretleyiciye çevir ki tablehead stili verelim
            m_tbl = re.match(r"^#{3,4}\s*TABLO\s+[IVX]+\s*:\s*(.+)$", line.strip(), flags=re.IGNORECASE)
            if m_tbl:
                out_lines.append("")
                out_lines.append(f"MARKTABLECAPTION {m_tbl.group(1).strip()}")
                out_lines.append("")
                continue

            # Heading 1 (# I. ...)
            if line.startswith("# "):
                h1 = _clean_heading_text(line[2:], level=1)
                out_lines.append(f"# {h1}")
                continue

            # Heading 2 (### A. ...)
            if line.startswith("### "):
                h2 = _clean_heading_text(line[4:], level=2)
                out_lines.append(f"## {h2}")
                continue

            # Heading 3 (#### 1) ...)
            if line.startswith("#### "):
                h3 = _clean_heading_text(line[5:], level=3)
                out_lines.append(f"### {h3}")
                continue

            out_lines.append(line)
        out_lines.append("")

    return "\n".join(out_lines)


def _extract_abstracts() -> Tuple[str, str, str, str]:
    """Bolum_0_Ozet_ve_Anahtar_Kelimeler.md içinden Özet, Anahtar Kelimeler, Abstract, Index Terms çeker."""
    text = (MANUSCRIPT_DIR / "Bolum_0_Ozet_ve_Anahtar_Kelimeler.md").read_text(encoding="utf-8")
    text = re.sub(r"`([^`]+)`", r"\1", text)

    ozet_m = re.search(r"## Özet\s+(.+?)\s+\*\*Anahtar Kelimeler—\*\*\s*(.+?)\s+---", text, flags=re.S)
    abs_m = re.search(r"## Abstract\s+(.+?)\s+\*\*Index Terms—\*\*\s*(.+)$", text.strip(), flags=re.S)

    ozet_txt = ozet_m.group(1).strip().replace("\n", " ") if ozet_m else ""
    kw_txt = ozet_m.group(2).strip().replace("\n", " ") if ozet_m else ""
    abs_txt = abs_m.group(1).strip().replace("\n", " ") if abs_m else ""
    idx_txt = abs_m.group(2).strip().replace("\n", " ") if abs_m else ""
    return ozet_txt, kw_txt, abs_txt, idx_txt


def _extract_references_list() -> List[str]:
    """IEEE_Kaynakca.md içinden [1]..[20] referans metinlerini çeker."""
    raw = REFERENCES_MD_PATH.read_text(encoding="utf-8")
    refs: List[str] = []
    for line in raw.splitlines():
        s = line.strip()
        m = re.match(r"^\[\d+\]\s+(.+)$", s)
        if m:
            refs.append(m.group(1).strip())
    return refs


def _make_sectPr_xml(num_cols: int, top_pt: float = 54.0, is_continuous: bool = True) -> OxmlElement:
    """IEEE A4 (595.30 x 841.90 pt) için 1 veya 2 sütunlu Bölüm Sonu (sectPr) XML nesnesi üretir."""
    top_twips = int(round(top_pt * 20))
    bottom_twips = 1440     # 72 pt = 25.4 mm
    lr_twips = 907 if num_cols == 2 else 893  # 45.35 pt / 44.65 pt (~16 mm)
    col_attr = f'w:num="2" w:space="360"' if num_cols == 2 else 'w:space="720"'
    type_xml = '<w:type w:val="continuous"/>' if is_continuous else ""

    xml_str = f"""
    <w:sectPr {nsdecls('w')}>
      {type_xml}
      <w:pgSz w:w="11906" w:h="16838" w:code="9"/>
      <w:pgMar w:top="{top_twips}" w:right="{lr_twips}" w:bottom="{bottom_twips}" w:left="{lr_twips}" w:header="720" w:footer="720" w:gutter="0"/>
      <w:cols {col_attr}/>
    </w:sectPr>
    """
    return parse_xml(xml_str)


def _insert_section_break_paragraph_before(elem: OxmlElement, num_cols_ending: int, top_pt: float = 54.0) -> None:
    """Verilen XML elemanının hemen öncesine `num_cols_ending` sütunlu kesintisiz bölüm sonu paragrafı ekler."""
    p = OxmlElement("w:p")
    pPr = OxmlElement("w:pPr")
    spacing = parse_xml(f'<w:spacing {nsdecls("w")} w:before="0" w:after="0" w:line="20" w:lineRule="exact"/>')
    pPr.append(spacing)
    pPr.append(_make_sectPr_xml(num_cols=num_cols_ending, top_pt=top_pt, is_continuous=True))
    p.append(pPr)
    elem.addprevious(p)


def _style_ieee_table(table: docx.table.Table) -> None:
    """Tabloya akademik IEEE üç-çizgi (üst, başlık altı, en alt) kenarlığı ve 8pt Times New Roman uygular."""
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl_pr = table._tbl.tblPr
    # Genişlik %100 (5000 pct)
    for old_w in tbl_pr.findall(qn("w:tblW")):
        tbl_pr.remove(old_w)
    tbl_pr.append(parse_xml(f'<w:tblW {nsdecls("w")} w:w="5000" w:type="pct"/>'))

    for old_b in tbl_pr.findall(qn("w:tblBorders")):
        tbl_pr.remove(old_b)
    borders_xml = f"""
    <w:tblBorders {nsdecls('w')}>
      <w:top w:val="single" w:sz="8" w:space="0" w:color="000000"/>
      <w:bottom w:val="single" w:sz="8" w:space="0" w:color="000000"/>
      <w:insideH w:val="single" w:sz="4" w:space="0" w:color="BFBFBF"/>
      <w:left w:val="none"/>
      <w:right w:val="none"/>
      <w:insideV w:val="none"/>
    </w:tblBorders>
    """
    tbl_pr.append(parse_xml(borders_xml))

    for r_idx, row in enumerate(table.rows):
        # Satırın sayfa ortasında bölünmesini engelle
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
                p.paragraph_format.space_before = Pt(1.5)
                p.paragraph_format.space_after = Pt(1.5)
                for run in p.runs:
                    run.font.name = "Times New Roman"
                    run.font.size = Pt(8)
                    if r_idx == 0:
                        run.bold = True


def _resize_inline_images(doc: docx.Document, max_width_inches: float = 6.75) -> None:
    """Belgedeki gömülü şekilleri sayfa genişliğine (en-boy oranını koruyarak) ölçekler."""
    max_emu = int(Inches(max_width_inches))
    for shape in doc.inline_shapes:
        if shape.width > 0 and shape.height > 0:
            ratio = shape.height / float(shape.width)
            shape.width = max_emu
            shape.height = int(max_emu * ratio)


def build_full_ieee_a4_paper(double_blind: bool = True) -> Path:
    pandoc_bin = shutil.which("pandoc")
    if not pandoc_bin:
        raise RuntimeError("Sistemde 'pandoc' bulunamadı!")

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        ref_docx = prepare_transitional_template(TEMPLATE_A4_PATH, tmp_path / "ieee_a4_ref.docx")

        # Şablonun içindeki örnek metinleri temizleyip sadece stil/numaralandırma kabuğunu referans yap
        clean_ref = docx.Document(str(ref_docx))
        body_el = clean_ref._body._body
        for child in list(body_el):
            if not child.tag.endswith("}sectPr"):
                body_el.remove(child)
        clean_ref_path = tmp_path / "ieee_a4_clean_ref.docx"
        clean_ref.save(str(clean_ref_path))

        # Başlık + Özet + Gövde + Kaynakçayı tek Markdown akışında oluşturup Pandoc ile OMML denklemli üret
        ozet_txt, kw_txt, abs_txt, idx_txt = _extract_abstracts()
        body_md = _build_combined_body_markdown()
        refs_list = _extract_references_list()

        full_md_lines = [
            "MARKTITLE Federatif İnsan Aktivite Tanımada Diferansiyel Gizlilik ve Kuantizasyonun Birlikte Etkisi",
            "",
            "MARKSUBTITLE Evaluating the Joint Impact of Differential Privacy and Quantization on Federated Human Activity Recognition",
            "",
        ]
        if not double_blind:
            full_md_lines.extend(
                [
                    "MARKAUTHOR Yazar Adı Soyadı",
                    "",
                    "MARKAFFIL Bölüm, Kurum, Şehir, Ülke — e-posta@kurum.edu.tr",
                    "",
                ]
            )
        full_md_lines.extend(
            [
                "MARKHEADEREND",
                "",
                f"MARKOZET **Özet—**{ozet_txt}",
                "",
                f"MARKKEYWORDS **Anahtar Kelimeler—**{kw_txt}",
                "",
                f"MARKABSTRACT **Abstract—**{abs_txt}",
                "",
                f"MARKINDEXTERMS **Index Terms—**{idx_txt}",
                "",
                body_md,
                "",
                "MARKREFHEADING KAYNAKÇA",
                "",
            ]
        )
        for r_item in refs_list:
            full_md_lines.append(f"MARKREFITEM {r_item}")
            full_md_lines.append("")

        full_md_path = tmp_path / "full_paper.md"
        full_md_path.write_text("\n".join(full_md_lines), encoding="utf-8")

        raw_out_docx = tmp_path / "raw_rendered.docx"
        resource_path = f"{MANUSCRIPT_DIR};{FIGURES_DIR};{ROOT_DIR}"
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

        # Şimdi tüm paragraf stillerini, çift sütunlu IEEE akışını ve tam genişlikli tablo/şekil kesmelerini uygula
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

        header_end_para = None
        figure_paras: List[docx.text.paragraph.Paragraph] = []

        for p in list(doc.paragraphs):
            txt = p.text.strip()
            sname = p.style.name if p.style else ""

            if txt.startswith("MARKTITLE"):
                _strip_prefix_token(p, "MARKTITLE")
                p.style = doc.styles["paper title"]
            elif txt.startswith("MARKSUBTITLE"):
                _strip_prefix_token(p, "MARKSUBTITLE")
                p.style = doc.styles["paper subtitle"]
            elif txt.startswith("MARKAUTHOR"):
                _strip_prefix_token(p, "MARKAUTHOR")
                p.style = doc.styles["Author"]
            elif txt.startswith("MARKAFFIL"):
                _strip_prefix_token(p, "MARKAFFIL")
                p.style = doc.styles["Affiliation"]
            elif txt == "MARKHEADEREND":
                header_end_para = p
            elif txt.startswith("MARKOZET") or txt.startswith("MARKABSTRACT"):
                token = "MARKOZET" if txt.startswith("MARKOZET") else "MARKABSTRACT"
                _strip_prefix_token(p, token)
                p.style = doc.styles["Abstract"]
            elif txt.startswith("MARKKEYWORDS") or txt.startswith("MARKINDEXTERMS"):
                token = "MARKKEYWORDS" if txt.startswith("MARKKEYWORDS") else "MARKINDEXTERMS"
                _strip_prefix_token(p, token)
                p.style = doc.styles["Keywords"]
            elif txt.startswith("MARKTABLECAPTION"):
                _strip_prefix_token(p, "MARKTABLECAPTION")
                p.style = doc.styles["table head"]
            elif txt.startswith("MARKREFHEADING"):
                _strip_prefix_token(p, "MARKREFHEADING")
                p.style = doc.styles["Heading 5"]
            elif txt.startswith("MARKREFITEM"):
                _strip_prefix_token(p, "MARKREFITEM")
                p.style = doc.styles["references"]
            elif sname in ("Heading 1", "heading 1"):
                p.style = doc.styles["Heading 1"]
            elif sname in ("Heading 2", "heading 2"):
                p.style = doc.styles["Heading 2"]
            elif sname in ("Heading 3", "heading 3"):
                p.style = doc.styles["Heading 3"]
            elif re.match(r"^Şekil\s+\d+\s*[.:]", txt):
                p.style = doc.styles["figure caption"]
                for run in p.runs:
                    run.text = re.sub(r"^Şekil\s*\d+\s*[.:]\s*", "", run.text)
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            else:
                has_drawing = len(p._p.findall(".//" + qn("w:drawing"))) > 0
                has_disp_math = len(p._p.findall(".//" + qn("m:oMathPara"))) > 0
                if has_drawing:
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    figure_paras.append(p)
                elif has_disp_math:
                    p.style = doc.styles["equation"]
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                elif sname in ("Compact", "List Paragraph") or p._p.find(".//" + qn("w:numPr")) is not None:
                    p.style = doc.styles["bullet list"]
                elif txt:
                    p.style = doc.styles["Body Text"]
                    for run in p.runs:
                        run.font.name = "Times New Roman"
                        run.font.size = Pt(10)

        # 1. Başlık bloğunun hemen sonunda 1 sütunlu bölümü kapatıp 2 sütunlu IEEE gövdesini başlat
        if header_end_para is not None:
            pPr = header_end_para._p.get_or_add_pPr()
            pPr.append(_make_sectPr_xml(num_cols=1, top_pt=27.0, is_continuous=True))
            for r in header_end_para.runs:
                r.text = ""

        # 2. Geniş IEEE tablolarını (Tablo I..V) tam sayfa genişliğinde (table*) göstermek için
        #    tablo başlığından önce 2 sütunu kapatıp 1 sütun aç, tablodan sonra 1 sütunu kapatıp 2 sütuna dön!
        for tbl in doc.tables:
            _style_ieee_table(tbl)
            tbl_el = tbl._tbl
            prev_el = tbl_el.getprevious()
            anchor_before = prev_el if prev_el is not None else tbl_el
            _insert_section_break_paragraph_before(anchor_before, num_cols_ending=2)
            # Tablonun hemen sonrasına 1 sütunu bitiren kesme ekle
            p_after = OxmlElement("w:p")
            pPr_after = OxmlElement("w:pPr")
            pPr_after.append(parse_xml(f'<w:spacing {nsdecls("w")} w:before="0" w:after="60" w:line="20" w:lineRule="exact"/>'))
            pPr_after.append(_make_sectPr_xml(num_cols=1, top_pt=54.0, is_continuous=True))
            p_after.append(pPr_after)
            tbl_el.addnext(p_after)

        # 3. Geniş çift panelli şekilleri (Şekil 1..4) tam genişlikli IEEE figure* olarak yerleştir
        _resize_inline_images(doc, max_width_inches=6.65)
        for fp in figure_paras:
            fp_el = fp._p
            _insert_section_break_paragraph_before(fp_el, num_cols_ending=2)
            next_el = fp_el.getnext()
            # Eğer hemen altındaki paragraf figure caption ise kesmeyi caption'dan sonraya koy
            end_el = next_el if next_el is not None else fp_el
            p_after = OxmlElement("w:p")
            pPr_after = OxmlElement("w:pPr")
            pPr_after.append(parse_xml(f'<w:spacing {nsdecls("w")} w:before="0" w:after="60" w:line="20" w:lineRule="exact"/>'))
            pPr_after.append(_make_sectPr_xml(num_cols=1, top_pt=54.0, is_continuous=True))
            p_after.append(pPr_after)
            end_el.addnext(p_after)

        # 4. Belgenin en sonundaki ana sectPr'yi 2 sütunlu IEEE A4 yap ve tüm header/footer alanlarını boşalt
        final_sect = doc._body._body.find(qn("w:sectPr"))
        if final_sect is not None:
            doc._body._body.replace(final_sect, _make_sectPr_xml(num_cols=2, top_pt=54.0, is_continuous=True))

        for sec in doc.sections:
            for hp in sec.header.paragraphs:
                hp.text = ""
            for fp in sec.footer.paragraphs:
                fp.text = ""

        OUTPUT_DOCX_PATH.parent.mkdir(parents=True, exist_ok=True)
        doc.save(str(OUTPUT_DOCX_PATH))

    return OUTPUT_DOCX_PATH


if __name__ == "__main__":
    out = build_full_ieee_a4_paper()
    print(f"[OK] Tam IEEE A4 Bildirisi Oluşturuldu: {out}")
