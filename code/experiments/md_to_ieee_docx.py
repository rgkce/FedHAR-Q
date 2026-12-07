r"""
Markdown -> IEEE Uyumlu Word (.docx) Dönüştürücü (`code/experiments/md_to_ieee_docx.py`).

Bu yardımcı betik:
1. Markdown içindeki tüm satır içi (`$...$`) ve blok (`$$...$$`) LaTeX formüllerini
   `pandoc` kullanarak gerçek **Microsoft Word Denklem Düzenleyicisi (OMML `<m:oMath>`)**
   nesnelerine dönüştürür (`\tag{n}` numaralarını Word'de görünmesi için `\qquad \text{(n)}`
   biçimine çevirir).
2. Üretilen `.docx` dosyasını `python-docx` ile son işlemden geçirerek:
   - Yazı tipini IEEE standardı olan `Times New Roman` olarak ayarlar,
   - Tablolara net kenarlıklar (`Table Grid`) ve kalın başlık satırı uygular.
"""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt


def _set_table_borders(table: docx.table.Table) -> None:
    tbl_pr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for border_name in ("top", "left", "bottom", "right", "insideH", "insideV"):
        border = OxmlElement(f"w:{border_name}")
        border.set(qn("w:val"), "single")
        border.set(qn("w:sz"), "4")
        border.set(qn("w:space"), "0")
        border.set(qn("w:color"), "333333")
        borders.append(border)
    tbl_pr.append(borders)


def convert_md_to_word_with_equations(md_path: str | Path, docx_path: str | Path) -> Path:
    md_file = Path(md_path)
    out_file = Path(docx_path)
    out_file.parent.mkdir(parents=True, exist_ok=True)

    pandoc_bin = shutil.which("pandoc")
    if not pandoc_bin:
        raise RuntimeError("Sistemde 'pandoc' bulunamadı!")

    raw_md = md_file.read_text(encoding="utf-8")

    # Pandoc OMML dönüştürücüsünde \tag{1} yutulduğu için \qquad \text{(1)} olarak koru
    processed_md = re.sub(r"\\tag\{([^}]+)\}", r"\\qquad \\text{(\1)}", raw_md)
    # Metinlerde satır içi `kod` işaretlerinin Word'de Courier/Consolas görünmesini önle (IEEE Times New Roman)
    processed_md = re.sub(r"`([^`]+)`", r"\1", processed_md)

    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".md", encoding="utf-8", delete=False
    ) as tmp:
        tmp.write(processed_md)
        tmp_md_path = Path(tmp.name)

    try:
        resource_path = (
            f"{md_file.parent};"
            f"{md_file.parent.parent / 'figures'};"
            f"{md_file.parent.parent / 'figures-english'};."
        )
        subprocess.run(
            [
                pandoc_bin,
                str(tmp_md_path),
                "-f",
                "markdown+tex_math_dollars+pipe_tables",
                "--resource-path",
                resource_path,
                "-t",
                "docx",
                "-o",
                str(out_file),
            ],
            check=True,
        )
    finally:
        if tmp_md_path.exists():
            tmp_md_path.unlink()

    # IEEE 10pt Times New Roman, boş üst/alt bilgi ve Tablo/Şekil Biçimlendirmesi
    doc = docx.Document(str(out_file))

    for sec in doc.sections:
        for hp in sec.header.paragraphs:
            hp.text = ""
        for fp in sec.footer.paragraphs:
            fp.text = ""

    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Times New Roman"
    normal_style.font.size = Pt(10)

    for p in doc.paragraphs:
        txt = p.text.strip()
        is_fig_cap = bool(re.match(r"^(?:Şekil|Fig\.)\s+\d+\.", txt))
        is_tbl_cap = bool(re.match(r"^(?:TABLO|TABLE)\s+[IVX]+\s*:", txt))
        has_drawing = len(p._p.findall(".//" + qn("w:drawing"))) > 0
        has_disp_math = len(p._p.findall(".//" + qn("m:oMathPara"))) > 0

        if is_fig_cap or is_tbl_cap or has_drawing or has_disp_math:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER

        for run in p.runs:
            run.font.name = "Times New Roman"
            if is_fig_cap or is_tbl_cap:
                run.font.size = Pt(8)
                if is_tbl_cap:
                    run.bold = True
            elif p.style and p.style.name in ("Normal", "Body Text", "First Paragraph", "Compact"):
                run.font.size = Pt(10)

    for tbl in doc.tables:
        _set_table_borders(tbl)
        for r_idx, row in enumerate(tbl.rows):
            for cell in row.cells:
                for p in cell.paragraphs:
                    for run in p.runs:
                        run.font.name = "Times New Roman"
                        run.font.size = Pt(8)
                        if r_idx == 0:
                            run.bold = True

    doc.save(str(out_file))
    return out_file


if __name__ == "__main__":
    for md_p, dx_p in [
        ("paper/manuscript/Bolum_0_Ozet_ve_Anahtar_Kelimeler.md", "paper/manuscript/Bolum_0_Ozet_ve_Anahtar_Kelimeler.docx"),
        ("paper/manuscript/Bolum_1_Giris.md", "paper/manuscript/Bolum_1_Giris.docx"),
        ("paper/manuscript/Bolum_2_Ilgili_Calismalar.md", "paper/manuscript/Bolum_2_Ilgili_Calismalar.docx"),
        ("paper/manuscript/Bolum_3_Yontem.md", "paper/manuscript/Bolum_3_Yontem.docx"),
        ("paper/manuscript/Bolum_4_Deneysel_Kurulum.md", "paper/manuscript/Bolum_4_Deneysel_Kurulum.docx"),
        ("paper/manuscript/Bolum_5_Deneysel_Sonuclar.md", "paper/manuscript/Bolum_5_Deneysel_Sonuclar.docx"),
        ("paper/manuscript/Bolum_6_ve_7_Tartisma_ve_Sinirliliklar.md", "paper/manuscript/Bolum_6_ve_7_Tartisma_ve_Sinirliliklar.docx"),
        ("paper/manuscript/Bolum_8_Sonuc_ve_Gelecek_Calismalar.md", "paper/manuscript/Bolum_8_Sonuc_ve_Gelecek_Calismalar.docx"),
        ("paper/manuscript/Bolum_9_Kaynakca.md", "paper/manuscript/Bolum_9_Kaynakca.docx"),
        ("paper/manuscript-english/Section_0_Title_and_Abstract.md", "paper/manuscript-english/Section_0_Title_and_Abstract.docx"),
        ("paper/manuscript-english/Section_1_Introduction.md", "paper/manuscript-english/Section_1_Introduction.docx"),
        ("paper/manuscript-english/Section_2_Related_Work.md", "paper/manuscript-english/Section_2_Related_Work.docx"),
        ("paper/manuscript-english/Section_3_Methodology.md", "paper/manuscript-english/Section_3_Methodology.docx"),
        ("paper/manuscript-english/Section_4_Experimental_Setup.md", "paper/manuscript-english/Section_4_Experimental_Setup.docx"),
        ("paper/manuscript-english/Section_5_Experimental_Results.md", "paper/manuscript-english/Section_5_Experimental_Results.docx"),
        ("paper/manuscript-english/Section_6_and_7_Discussion_and_Limitations.md", "paper/manuscript-english/Section_6_and_7_Discussion_and_Limitations.docx"),
        ("paper/manuscript-english/Section_8_Conclusion_and_Future_Work.md", "paper/manuscript-english/Section_8_Conclusion_and_Future_Work.docx"),
        ("paper/manuscript-english/Section_9_References.md", "paper/manuscript-english/Section_9_References.docx"),
    ]:
        if Path(md_p).exists():
            convert_md_to_word_with_equations(md_p, dx_p)
            print(f"[OK] Gerçek Word Denklemleriyle Kaydedildi: {dx_p}")
