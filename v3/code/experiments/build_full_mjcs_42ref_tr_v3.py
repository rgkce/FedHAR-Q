r"""
FedHAR-Q v3 (42 Kaynaklı) — MJCS 2025 Dergi Şablonu (Türkçe Tam Sürüm) Oluşturucu.

`v3/paper/manuscript/` altındaki tüm güncel bölüm `.docx` dosyalarını (`Bolum_0..9`)
`docxcompose` kullanarak MJCS 2025 kurallarına göre kayıpsız birleştirir:
  - A4 (21.0 × 29.7 cm), tek sütun, sayfa numarasız (boş header/footer)
  - Kenar boşlukları: Üst 3.0 cm, Alt 2.5 cm, Sol 2.5 cm, Sağ 2.0 cm
  - Times New Roman 10 pt, tek satır aralığı, iki yana yaslı
  - Ortalanmış başlık/yazar/kurum/e-posta/Received bloğu
  - ÖZET (10pt Italic) + Anahtar Kelimeler: (10pt Bold Italic, '; ' ile ayrılmış)
  - 1.0..7.0 + REFERENCES (Arap rakamları), 42 kaynak, 3 gömülü PNG (tam genişlik), tüm tablolar.

Çıktı: `v3/paper/manuscript/FedHAR_Q_v3_42Kaynak_MJCS_Dergi_TR.docx`
"""

from __future__ import annotations

import re
import zipfile
from pathlib import Path

import docx
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from docxcompose.composer import Composer

MS_DIR = Path("v3/paper/manuscript")
OUT_PATH = MS_DIR / "FedHAR_Q_v3_42Kaynak_MJCS_Dergi_TR_Temiz.docx"

BODY_CHAPTERS = [
    ("Bolum_1_Giris.docx", 1),
    ("Bolum_2_Ilgili_Calismalar.docx", 2),
    ("Bolum_3_Yontem.docx", 3),
    ("Bolum_4_Deneysel_Kurulum.docx", 4),
    ("Bolum_5_Deneysel_Sonuclar.docx", 5),
    ("Bolum_6_ve_7_Tartisma_ve_Sinirliliklar.docx", 6),
    ("Bolum_8_Sonuc_ve_Gelecek_Calismalar.docx", 7),
    ("Bolum_9_Kaynakca.docx", 8),
]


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


def _add_p(doc: docx.Document, text: str, size_pt: float = 10, bold: bool = False, italic: bool = False, space_after: float = 0, align=WD_ALIGN_PARAGRAPH.CENTER):
    p = doc.add_paragraph()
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


def _smart_caption(cap: str) -> str:
    keep = {"DP", "INT8", "FP32", "F1", "UCI", "HAR", "RDP", "E1", "E2", "E3", "E4", "E5", "E6", "E7", "LR", "GA", "SD", "Z-SCORE", "PTQ", "CNN", "FL", "TINYML"}
    words = cap.strip().split()
    out = []
    for i, w in enumerate(words):
        core = w.strip("()[],:;–—")
        if core.upper() in keep or re.match(r"^E[1-7][–-]E[1-7]$", core.upper()):
            out.append(w.replace(core, core.upper()))
        elif i == 0:
            out.append(w.capitalize())
        else:
            out.append(w.lower())
    return " ".join(out)


def main() -> None:
    master = docx.Document()
    normal = master.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(10)
    normal.font.color.rgb = RGBColor(0, 0, 0)

    # MJCS 2025 page geometry: A4, single-column, Top 3.0, Bottom 2.5, Left 2.5, Right 2.0 cm, no page numbers
    sec = master.sections[0]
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

    # Front matter (centered)
    _add_p(master, "FEDERATİF İNSAN AKTİVİTE TANIMADA DİFERANSİYEL GİZLİLİK VE KUANTİZASYONUN BİRLİKTE ETKİSİ", size_pt=12, bold=True, space_after=8)
    _add_p(master, "Rümeysa Gökçe1* ve [İkinci Yazar]2", size_pt=11, bold=True, italic=True, space_after=5)
    _add_p(master, "1Bilgisayar Mühendisliği Bölümü, Süleyman Demirel Üniversitesi, Isparta, Türkiye", size_pt=10, space_after=2)
    _add_p(master, "2[İkinci Yazar Kurumu], [Şehir], Türkiye", size_pt=10, space_after=3)
    _add_p(master, "E-posta: [email1@sdu.edu.tr]1*, [email2@kurum]2", size_pt=10, space_after=2)
    _add_p(master, "*Sorumlu yazar", size_pt=9, italic=True, space_after=6)
    _add_p(master, "Gönderim: \t\t\tRevizyon: \t\t\tKabul:", size_pt=10, italic=True, space_after=10)

    # Extract Turkish Özet & Anahtar Kelimeler from Bolum_0
    b0 = docx.Document(str(MS_DIR / "Bolum_0_Ozet_ve_Anahtar_Kelimeler.docx"))
    ozet_txt = ""
    kw_txt = ""
    for i, p in enumerate(b0.paragraphs):
        t = p.text.strip()
        if t.lower() == "özet" and i + 1 < len(b0.paragraphs):
            ozet_txt = b0.paragraphs[i + 1].text.strip()
        if t.startswith("Anahtar Kelimeler"):
            raw_kw = re.sub(r"^Anahtar Kelimeler[—:\s]*", "", t).rstrip(".")
            kw_txt = "; ".join(k.strip() for k in raw_kw.split(",") if k.strip()) + "."

    _add_p(master, "ÖZET", size_pt=10, bold=True, italic=True, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=4)
    _add_p(master, ozet_txt, size_pt=10, italic=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=6)
    _add_p(master, "Anahtar Kelimeler: " + kw_txt, size_pt=10, bold=True, italic=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=12)

    # Compose all chapters losslessly with docxcompose
    composer = Composer(master)
    for fname, _ in BODY_CHAPTERS:
        ch_doc = docx.Document(str(MS_DIR / fname))
        composer.append(ch_doc)
        print(f"[APPEND] {fname}")

    # Convert Roman section/subsection headings and Table/Fig labels to MJCS Arabic style
    sec_map = {"I": "1.0", "II": "2.0", "III": "3.0", "IV": "4.0", "V": "5.0", "VI": "6.0", "VII": "7.0", "VIII": "8.0"}
    tbl_map = {"VIII": "8", "VII": "7", "VI": "6", "IV": "4", "III": "3", "II": "2", "V": "5", "I": "1"}
    cur_sec = 0
    cur_sub = 0

    for p in master.paragraphs:
        txt = p.text.strip()
        has_drawing = len(p._p.findall(".//" + qn("w:drawing"))) > 0
        has_disp_math = len(p._p.findall(".//" + qn("m:oMathPara"))) > 0

        if has_drawing:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(2)
            max_cx = int(6.1 * 914400)
            for ext in p._p.findall(".//" + qn("wp:extent")):
                cx = int(ext.get("cx", "0"))
                cy = int(ext.get("cy", "0"))
                if cx > max_cx and cx > 0:
                    scale = max_cx / float(cx)
                    ext.set("cx", str(int(cx * scale)))
                    ext.set("cy", str(int(cy * scale)))
                    for a_ext in p._p.findall(".//" + qn("a:ext")):
                        if a_ext.get("cx") == str(cx):
                            a_ext.set("cx", str(int(cx * scale)))
                            a_ext.set("cy", str(int(cy * scale)))
            continue

        m_h1 = re.match(r"^([IVX]+)\.\s+(.+)$", txt)
        if m_h1 and m_h1.group(1) in sec_map and len(txt) < 80:
            cur_sec = int(sec_map[m_h1.group(1)].split(".")[0])
            cur_sub = 0
            new_h = f"{cur_sec}.0\t{m_h1.group(2).strip().upper()}"
            p.text = new_h
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(12)
            p.paragraph_format.space_after = Pt(6)
            p.paragraph_format.keep_with_next = True
            for r in p.runs:
                r.font.name = "Times New Roman"; r.font.size = Pt(10); r.bold = True; r.font.color.rgb = RGBColor(0, 0, 0)
            continue

        m_h2 = re.match(r"^([A-E])\.\s+(.+)$", txt)
        if m_h2 and cur_sec > 0 and len(txt) < 120:
            cur_sub += 1
            new_sub = f"{cur_sec}.{cur_sub}\t{m_h2.group(2).strip()}"
            p.text = new_sub
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(9)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.keep_with_next = True
            for r in p.runs:
                r.font.name = "Times New Roman"; r.font.size = Pt(10); r.bold = True; r.font.color.rgb = RGBColor(0, 0, 0)
            continue

        m_tbl = re.match(r"^TABLO\s+([IVX]+)\s*:\s*(.+)$", txt, flags=re.IGNORECASE)
        if m_tbl:
            num = tbl_map.get(m_tbl.group(1).upper(), m_tbl.group(1))
            clean_caps = {
                "1": "İlgili literatür grupları ve çalışmamızın karşılaştırmalı özeti",
                "2": "E1–E7 deney konfigürasyonları, sınıflandırma ve sistem sonuçları (5 tohum = 35 koşu, ort. ± std)",
                "3": "Statik INT8 kalibrasyon protokolü denetimi (5 tohum, test doğruluğu %)",
                "4": "Sınıf bazlı F1 skorları ve dinamik / statik blok karmaşıklık analizi (%, 5 tohum ort. ± std)",
            }
            p.text = f"Tablo {num}: {clean_caps.get(num, m_tbl.group(2))}"
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(10)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.keep_with_next = True
            for r in p.runs:
                r.font.name = "Times New Roman"; r.font.size = Pt(10); r.bold = True; r.font.color.rgb = RGBColor(0, 0, 0)
            continue

        if re.match(r"^Şekil\s+\d+\.", txt):
            for r in p.runs:
                r.text = re.sub(r"^(Şekil\s+\d+)\.", r"\1:", r.text)
                r.font.name = "Times New Roman"; r.font.size = Pt(10); r.font.color.rgb = RGBColor(0, 0, 0)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(10)
            continue

        # Normalize inline 'Tablo I..IV' references
        if "Tablo " in txt:
            for r in p.runs:
                if "Tablo " in r.text:
                    for rom, arb in tbl_map.items():
                        r.text = re.sub(rf"\bTablo\s+{rom}\b", f"Tablo {arb}", r.text)

        if has_disp_math:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(4)

    # Clean MJCS-style tables (top/bottom rules, centered, readable 8-9pt)
    for tbl in master.tables:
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

    # Remove ALL horizontal rule / divider lines (<w:pict> VML rules and <w:pBdr>) to stay faithful to MJCS template
    removed_dividers = 0
    for p in list(master.paragraphs):
        has_pict = p._p.find(".//" + qn("w:pict")) is not None
        p_bdr = p._p.find(".//" + qn("w:pBdr"))
        if has_pict and not p.text.strip():
            p._element.getparent().remove(p._element)
            removed_dividers += 1
            continue
        if p_bdr is not None:
            p_bdr.getparent().remove(p_bdr)
            removed_dividers += 1

    composer.save(str(OUT_PATH))

    with zipfile.ZipFile(OUT_PATH) as z:
        media = sorted([(n, z.getinfo(n).file_size) for n in z.namelist() if n.startswith("word/media/")])
    vd = docx.Document(str(OUT_PATH))
    s0 = vd.sections[0]
    print(f"\n[OK MJCS 42-REF TR] {OUT_PATH}")
    print(f"  Removed dividers: {removed_dividers}")
    print(f"  Page: {s0.page_width.cm:.1f}x{s0.page_height.cm:.1f} cm | Margins T/B/L/R: {s0.top_margin.cm:.1f}/{s0.bottom_margin.cm:.1f}/{s0.left_margin.cm:.1f}/{s0.right_margin.cm:.1f} cm")
    print(f"  Tables: {len(vd.tables)}, Paragraphs: {len(vd.paragraphs)}")
    print(f"  Embedded media ({len(media)}): {media}")
    print(f"  Abstract words: {len(ozet_txt.split())}")


if __name__ == "__main__":
    main()
