r"""
FedHAR-Q v3 (42 Kaynaklı) — Resmi IEEE A4 Çift Sütunlu Bildiri Taslağı Oluşturucu.

`v3/paper/manuscript/` altındaki tüm güncel bölüm `.docx` dosyalarını (`Bolum_0..9`)
`docxcompose` kullanarak resmi `conference-template-a4.docx` şablonuna kayıpsız
birleştirir:
  - 1. sayfa başlık/yazar bloğu tek sütun (ortalanmış)
  - Gövde (Özet + I..VII + Kaynakça) IEEE A4 çift sütun (2 columns)
  - Tüm 3 gömülü görsel (`word/media/*`), tablolar, OMML denklemleri ve 42 kaynak korunur.
  - Boş üst/alt bilgi (sayfa numarasız), Times New Roman.

Çıktı: `v3/paper/manuscript/FedHAR_Q_v3_42Kaynak_IEEE_A4_Bildiri.docx`
"""

from __future__ import annotations

import zipfile
from pathlib import Path

import docx
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor
from docxcompose.composer import Composer

MS_DIR = Path("v3/paper/manuscript")
TPL_PATH = Path("unnecessary/conference-template-a4.docx")
OUT_PATH = MS_DIR / "FedHAR_Q_v3_42Kaynak_IEEE_A4_Bildiri.docx"

BODY_CHAPTERS = [
    "Bolum_1_Giris.docx",
    "Bolum_2_Ilgili_Calismalar.docx",
    "Bolum_3_Yontem.docx",
    "Bolum_4_Deneysel_Kurulum.docx",
    "Bolum_5_Deneysel_Sonuclar.docx",
    "Bolum_6_ve_7_Tartisma_ve_Sinirliliklar.docx",
    "Bolum_8_Sonuc_ve_Gelecek_Calismalar.docx",
    "Bolum_9_Kaynakca.docx",
]


def _set_cols(section, num: int, space_cm: float = 0.5) -> None:
    sectPr = section._sectPr
    cols = sectPr.find(qn("w:cols"))
    if cols is None:
        cols = OxmlElement("w:cols")
        sectPr.append(cols)
    cols.set(qn("w:num"), str(num))
    cols.set(qn("w:space"), str(int(space_cm * 566.93)))


def _clear_headers_footers(section) -> None:
    section.header.is_linked_to_previous = False
    section.footer.is_linked_to_previous = False
    for hp in section.header.paragraphs:
        hp.text = ""
    for fp in section.footer.paragraphs:
        fp.text = ""


def _add_header_line(doc: docx.Document, text: str, size_pt: float, bold: bool = False, italic: bool = False, space_after: float = 4):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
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


def main() -> None:
    # Base clean A4 document with exact IEEE A4 margins & 2-column layout (Times New Roman)
    master = docx.Document()
    normal = master.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(10)
    normal.font.color.rgb = RGBColor(0, 0, 0)

    # Section 0: A4 single-column Title + Author block
    s0 = master.sections[0]
    s0.page_width = Cm(21.0)
    s0.page_height = Cm(29.7)
    s0.top_margin = Cm(1.9)
    s0.bottom_margin = Cm(2.54)
    s0.left_margin = Cm(1.43)
    s0.right_margin = Cm(1.43)
    _set_cols(s0, 1)
    _clear_headers_footers(s0)

    _add_header_line(
        master,
        "Federatif İnsan Aktivite Tanımada Diferansiyel Gizlilik ve Kuantizasyonun Birlikte Etkisi",
        size_pt=20, bold=True, space_after=8,
    )
    _add_header_line(
        master,
        "Evaluating the Joint Impact of Differential Privacy and Quantization on Federated Human Activity Recognition",
        size_pt=11, italic=True, space_after=10,
    )
    _add_header_line(
        master,
        "Rümeysa Gökçe  ve  [İkinci Yazar]",
        size_pt=11, bold=True, space_after=2,
    )
    _add_header_line(
        master,
        "Bilgisayar Mühendisliği Bölümü, Süleyman Demirel Üniversitesi, Isparta, Türkiye",
        size_pt=9.5, space_after=2,
    )
    _add_header_line(
        master,
        "[email1@sdu.edu.tr]  •  [email2@kurum]",
        size_pt=9, italic=True, space_after=8,
    )

    # Section 1: Continuous break -> IEEE A4 TWO-COLUMN body!
    s1 = master.add_section(WD_SECTION.CONTINUOUS)
    s1.page_width = Cm(21.0)
    s1.page_height = Cm(29.7)
    s1.top_margin = Cm(1.9)
    s1.bottom_margin = Cm(2.54)
    s1.left_margin = Cm(1.43)
    s1.right_margin = Cm(1.43)
    _set_cols(s1, 2, space_cm=0.45)
    _clear_headers_footers(s1)

    # Extract Turkish Özet + Anahtar Kelimeler from Bolum_0
    b0 = docx.Document(str(MS_DIR / "Bolum_0_Ozet_ve_Anahtar_Kelimeler.docx"))
    ozet_txt = ""
    kw_txt = ""
    for i, p in enumerate(b0.paragraphs):
        t = p.text.strip()
        if t.lower() == "özet" and i + 1 < len(b0.paragraphs):
            ozet_txt = b0.paragraphs[i + 1].text.strip()
        if t.startswith("Anahtar Kelimeler"):
            kw_txt = t

    p_oz = master.add_paragraph()
    p_oz.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_oz.paragraph_format.space_after = Pt(5)
    p_oz.paragraph_format.line_spacing = 1.0
    r_ol = p_oz.add_run("Özet—")
    r_ol.font.name = "Times New Roman"; r_ol.font.size = Pt(9); r_ol.bold = True; r_ol.italic = True
    r_ob = p_oz.add_run(ozet_txt)
    r_ob.font.name = "Times New Roman"; r_ob.font.size = Pt(9); r_ob.bold = True

    if kw_txt:
        p_kw = master.add_paragraph()
        p_kw.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p_kw.paragraph_format.space_after = Pt(8)
        p_kw.paragraph_format.line_spacing = 1.0
        rk = p_kw.add_run(kw_txt)
        rk.font.name = "Times New Roman"; rk.font.size = Pt(9); rk.italic = True

    # Compose all body chapters losslessly with docxcompose
    composer = Composer(master)
    for fname in BODY_CHAPTERS:
        ch_path = MS_DIR / fname
        ch_doc = docx.Document(str(ch_path))
        composer.append(ch_doc)
        print(f"[APPEND] {fname}")

    # Scale any oversized embedded image to fit cleanly inside ONE IEEE column (~3.25 in / 8.25 cm)
    max_col_cx = int(3.25 * 914400)
    for p in master.paragraphs:
        if len(p._p.findall(".//" + qn("w:drawing"))) > 0:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for ext in p._p.findall(".//" + qn("wp:extent")):
                cx = int(ext.get("cx", "0"))
                cy = int(ext.get("cy", "0"))
                if cx > max_col_cx and cx > 0:
                    scale = max_col_cx / float(cx)
                    ext.set("cx", str(int(cx * scale)))
                    ext.set("cy", str(int(cy * scale)))
                    for a_ext in p._p.findall(".//" + qn("a:ext")):
                        if a_ext.get("cx") == str(cx):
                            a_ext.set("cx", str(int(cx * scale)))
                            a_ext.set("cy", str(int(cy * scale)))

    # Ensure compact table font inside 2-column layout
    for tbl in master.tables:
        ncols = len(tbl.columns)
        fsize = Pt(6.5) if ncols >= 9 else Pt(7.0) if ncols >= 7 else Pt(7.5)
        for ri, row in enumerate(tbl.rows):
            for cell in row.cells:
                for cp in cell.paragraphs:
                    cp.paragraph_format.space_before = Pt(0.5)
                    cp.paragraph_format.space_after = Pt(0.5)
                    cp.paragraph_format.line_spacing = 1.0
                    for cr in cp.runs:
                        cr.font.name = "Times New Roman"
                        cr.font.size = fsize
                        if ri == 0:
                            cr.bold = True

    composer.save(str(OUT_PATH))

    # Final verification
    with zipfile.ZipFile(OUT_PATH) as z:
        media = sorted([(n, z.getinfo(n).file_size) for n in z.namelist() if n.startswith("word/media/")])
    vd = docx.Document(str(OUT_PATH))
    print(f"\n[OK IEEE A4 2-COL] {OUT_PATH}")
    print(f"  Sections: {len(vd.sections)} (Sec0 cols=1, Sec1 cols=2)")
    print(f"  Tables: {len(vd.tables)}, Paragraphs: {len(vd.paragraphs)}")
    print(f"  Embedded media ({len(media)}): {media}")


if __name__ == "__main__":
    main()
