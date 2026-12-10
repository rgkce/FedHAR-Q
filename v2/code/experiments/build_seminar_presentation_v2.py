r"""
Seminer Dersi Akademik Sunum ve Konuşma Rehberi Üreticisi — v2
(`v2/code/experiments/build_seminar_presentation_v2.py`).

`v2/docs/Seminer_Rapor_v2.docx` raporunun araştırma odaklı bölüm akışını birebir takip eden,
kök `docs/Seminer_Sunumu.pptx` (v1) dosyasına hiç dokunmadan:
  1. `v2/docs/Seminer_Sunumu_v2.pptx` (17 slayt, 16:9, Beamer Metropolis akademik stil)
  2. `v2/docs/Seminer_Sunumu_v2_Konusma_Rehberi.docx`
  3. `v2/docs/Seminer_Sunumu_v2_Konusma_Rehberi.md`
çıktılarını üretir.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import List, Sequence, Tuple

CODE_DIR = Path(__file__).resolve().parents[1]
if str(CODE_DIR) not in sys.path:
    sys.path.insert(0, str(CODE_DIR))

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

from configs.config_loader import get_path
from experiments.md_to_ieee_docx_v2 import convert_md_to_word_v2

# Akademik Seminer Renk Paleti (Beamer Metropolis / Üniversite Seminer Stili)
CHARCOAL = RGBColor(35, 40, 48)       # #232830 Üst bant & ana koyu vurgu
BURGUNDY = RGBColor(142, 36, 48)      # #8E2430 Akademik bordo ana vurgu
SAGE = RGBColor(45, 90, 67)           # #2D5A43 Akademik koyu yeşil
SLATE = RGBColor(68, 76, 88)          # #444C58 Nötr koyu gri-arduvaz
OCHRE = RGBColor(154, 103, 0)         # #9A6700 Sıcak kehribar/altın vurgu

CANVAS_BG = RGBColor(252, 252, 251)   # #FCFCFB Projektör dostu kırık beyaz zemin
CARD_BG = RGBColor(244, 243, 241)     # #F4F3F1 Yumuşak kart zemini
TINT_BURGUNDY = RGBColor(251, 242, 243)
TINT_SAGE = RGBColor(240, 247, 243)
TINT_OCHRE = RGBColor(253, 248, 237)
TINT_SLATE = RGBColor(243, 244, 246)

BORDER_LIGHT = RGBColor(214, 211, 208)
TEXT_MAIN = RGBColor(28, 32, 38)
TEXT_MUTED = RGBColor(95, 102, 112)
WHITE = RGBColor(255, 255, 255)


def _set_canvas_and_notes(slide, notes: str, add_footer: bool = True, slide_no: int = 1, total: int = 17) -> None:
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = CANVAS_BG
    bg.line.fill.background()

    if add_footer:
        f_line = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, Inches(0.45), Inches(7.12), Inches(12.43), Inches(0.015)
        )
        f_line.fill.solid()
        f_line.fill.fore_color.rgb = BORDER_LIGHT
        f_line.line.fill.background()

        ftb = slide.shapes.add_textbox(Inches(0.45), Inches(7.16), Inches(10.5), Inches(0.28))
        fp = ftb.text_frame.paragraphs[0]
        fp.text = "Süleyman Demirel Üniversitesi • Bilgisayar Mühendisliği Bölümü — Seminer Dersi  |  Rümeysa Gökçe"
        fp.font.name = "Calibri"
        fp.font.size = Pt(9.5)
        fp.font.color.rgb = TEXT_MUTED

        ntb = slide.shapes.add_textbox(Inches(11.4), Inches(7.16), Inches(1.48), Inches(0.28))
        np = ntb.text_frame.paragraphs[0]
        np.alignment = PP_ALIGN.RIGHT
        np.text = f"{slide_no} / {total}"
        np.font.name = "Calibri"
        np.font.size = Pt(9.5)
        np.font.bold = True
        np.font.color.rgb = BURGUNDY

    slide.notes_slide.notes_text_frame.text = notes.strip()


def _header(slide, section_tag: str, title: str) -> None:
    top_bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.88))
    top_bar.fill.solid()
    top_bar.fill.fore_color.rgb = CHARCOAL
    top_bar.line.fill.background()

    accent_rule = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0.88), Inches(13.333), Inches(0.045))
    accent_rule.fill.solid()
    accent_rule.fill.fore_color.rgb = BURGUNDY
    accent_rule.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.45), Inches(0.09), Inches(12.4), Inches(0.75))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    p_sec = tf.paragraphs[0]
    p_sec.text = section_tag.upper()
    p_sec.font.name = "Calibri"
    p_sec.font.size = Pt(10.5)
    p_sec.font.bold = True
    p_sec.font.color.rgb = RGBColor(238, 180, 186)

    p_tit = tf.add_paragraph()
    p_tit.text = title
    p_tit.font.name = "Calibri"
    p_tit.font.size = Pt(20.0)
    p_tit.font.bold = True
    p_tit.font.color.rgb = WHITE


def _academic_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    title: str,
    bullets: Sequence[str],
    accent: RGBColor = BURGUNDY,
    bg: RGBColor = CARD_BG,
    font_pt: float = 13.0,
) -> None:
    rect = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    rect.adjustments[0] = 0.025
    rect.fill.solid()
    rect.fill.fore_color.rgb = bg
    rect.line.color.rgb = BORDER_LIGHT
    rect.line.width = Pt(1.0)

    left_bar = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(left), Inches(top + 0.06), Inches(0.07), Inches(height - 0.12)
    )
    left_bar.fill.solid()
    left_bar.fill.fore_color.rgb = accent
    left_bar.line.fill.background()

    tb = slide.shapes.add_textbox(
        Inches(left + 0.22), Inches(top + 0.13), Inches(width - 0.36), Inches(height - 0.22)
    )
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    pt = tf.paragraphs[0]
    pt.text = title
    pt.font.name = "Calibri"
    pt.font.size = Pt(font_pt + 1.3)
    pt.font.bold = True
    pt.font.color.rgb = accent
    pt.space_after = Pt(5.5)

    for b in bullets:
        p = tf.add_paragraph()
        p.text = b if b.startswith(("  ", "→", "[")) else f"•  {b}"
        p.font.name = "Calibri"
        p.font.size = Pt(font_pt)
        p.font.color.rgb = TEXT_MAIN
        p.space_after = Pt(5.0)


def _metric_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    value: str,
    title: str,
    caption: str,
    accent: RGBColor = BURGUNDY,
    bg: RGBColor = TINT_BURGUNDY,
) -> None:
    rect = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    rect.adjustments[0] = 0.04
    rect.fill.solid()
    rect.fill.fore_color.rgb = bg
    rect.line.color.rgb = accent
    rect.line.width = Pt(1.25)

    tb = slide.shapes.add_textbox(
        Inches(left + 0.12), Inches(top + 0.10), Inches(width - 0.24), Inches(height - 0.18)
    )
    tf = tb.text_frame
    tf.word_wrap = True

    p1 = tf.paragraphs[0]
    p1.alignment = PP_ALIGN.CENTER
    p1.text = value
    p1.font.name = "Calibri"
    p1.font.size = Pt(25)
    p1.font.bold = True
    p1.font.color.rgb = accent
    p1.space_after = Pt(2)

    p2 = tf.add_paragraph()
    p2.alignment = PP_ALIGN.CENTER
    p2.text = title
    p2.font.name = "Calibri"
    p2.font.size = Pt(13.2)
    p2.font.bold = True
    p2.font.color.rgb = CHARCOAL
    p2.space_after = Pt(3)

    p3 = tf.add_paragraph()
    p3.alignment = PP_ALIGN.CENTER
    p3.text = caption
    p3.font.name = "Calibri"
    p3.font.size = Pt(11.2)
    p3.font.color.rgb = TEXT_MUTED


def _step_box(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    head: str,
    lines: Sequence[str],
    accent: RGBColor = CHARCOAL,
    bg: RGBColor = CARD_BG,
) -> None:
    rect = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    rect.adjustments[0] = 0.04
    rect.fill.solid()
    rect.fill.fore_color.rgb = bg
    rect.line.color.rgb = accent
    rect.line.width = Pt(1.25)

    hbar = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(0.42)
    )
    hbar.adjustments[0] = 0.08
    hbar.fill.solid()
    hbar.fill.fore_color.rgb = accent
    hbar.line.fill.background()
    hp = hbar.text_frame.paragraphs[0]
    hp.alignment = PP_ALIGN.CENTER
    hp.text = head
    hp.font.name = "Calibri"
    hp.font.size = Pt(12.8)
    hp.font.bold = True
    hp.font.color.rgb = WHITE

    tb = slide.shapes.add_textbox(
        Inches(left + 0.12), Inches(top + 0.48), Inches(width - 0.24), Inches(height - 0.54)
    )
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.CENTER
        p.text = ln
        p.font.name = "Calibri"
        p.font.size = Pt(12.2)
        p.font.color.rgb = TEXT_MAIN
        p.space_after = Pt(4)


def _arrow(slide, left: float, top: float, w: float = 0.28, h: float = 0.28) -> None:
    arr = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(left), Inches(top), Inches(w), Inches(h))
    arr.fill.solid()
    arr.fill.fore_color.rgb = BURGUNDY
    arr.line.fill.background()


def _place_figure(slide, img_path: Path, left: float, top: float, w: float, h: float) -> None:
    with Image.open(img_path) as im:
        pw, ph = im.size
    ratio = pw / float(ph)
    box_ratio = w / float(h)
    if ratio >= box_ratio:
        fw, fh = w, w / ratio
    else:
        fh, fw = h, h * ratio
    x = left + (w - fw) / 2.0
    y = top + (h - fh) / 2.0
    slide.shapes.add_picture(str(img_path), Inches(x), Inches(y), Inches(fw), Inches(fh))


def _format_table(
    table,
    headers: Sequence[str],
    rows: Sequence[Sequence[str]],
    widths: Sequence[float],
    font_pt: float = 10.8,
    hl_rows: Sequence[int] = (),
) -> None:
    for idx, w in enumerate(widths):
        table.columns[idx].width = Inches(w)

    for c, h_txt in enumerate(headers):
        cell = table.cell(0, c)
        cell.fill.solid()
        cell.fill.fore_color.rgb = CHARCOAL
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT if c == 1 else PP_ALIGN.CENTER
        p.text = h_txt
        p.font.name = "Calibri"
        p.font.size = Pt(font_pt)
        p.font.bold = True
        p.font.color.rgb = WHITE

    for r_i, r_vals in enumerate(rows):
        is_hl = r_i in hl_rows
        bg = TINT_BURGUNDY if is_hl else (CARD_BG if r_i % 2 == 1 else WHITE)
        for c_i, val in enumerate(r_vals):
            cell = table.cell(r_i + 1, c_i)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if c_i == 1 else PP_ALIGN.CENTER
            p.text = val
            p.font.name = "Calibri"
            p.font.size = Pt(font_pt - 0.4)
            p.font.bold = is_hl or (c_i == 0)
            p.font.color.rgb = BURGUNDY if is_hl else TEXT_MAIN


def build_seminar_presentation_v2() -> Tuple[Path, Path, Path]:
    fig_dir = get_path("paper/figures")
    out_dir = get_path("docs")
    out_dir.mkdir(parents=True, exist_ok=True)

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    TOTAL = 17

    guide_items: List[Tuple[str, str]] = []

    def add_guide(title: str, notes: str) -> None:
        guide_items.append((title, notes))

    # =========================================================================
    # SLAYT 1: AKADEMİK KAPAK
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    n1 = "Sayın hocalarım ve değerli arkadaşlar, seminer sunumuma hoş geldiniz. Bu seminer araştırmasında giyilebilir sensörlerle yürütülen insan aktivite tanıma probleminde federatif öğrenme, Rényi muhasebeli diferansiyel gizlilik ve eğitim sonrası statik 8-bit tamsayı kuantizasyonu literatürlerini beş eksende inceledik ve tespit ettiğimiz araştırma boşluğunu 5 tohumlu kontrollü deneylerle değerlendirdik."
    _set_canvas_and_notes(s1, n1, add_footer=False, total=TOTAL)
    add_guide("Slayt 1 — Akademik Kapak ve Açılış", n1)

    top_band = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(2.15))
    top_band.fill.solid()
    top_band.fill.fore_color.rgb = CHARCOAL
    top_band.line.fill.background()

    b_rule = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(2.15), Inches(13.333), Inches(0.08))
    b_rule.fill.solid()
    b_rule.fill.fore_color.rgb = BURGUNDY
    b_rule.line.fill.background()

    utb = s1.shapes.add_textbox(Inches(0.9), Inches(0.55), Inches(11.5), Inches(1.2))
    utf = utb.text_frame
    up1 = utf.paragraphs[0]
    up1.text = "SÜLEYMAN DEMİREL ÜNİVERSİTESİ  •  BİLGİSAYAR MÜHENDİSLİĞİ BÖLÜMÜ"
    up1.font.name = "Calibri"
    up1.font.size = Pt(15)
    up1.font.bold = True
    up1.font.color.rgb = RGBColor(238, 180, 186)
    up1.space_after = Pt(6)

    up2 = utf.add_paragraph()
    up2.text = "SEMİNER DERSİ AKADEMİK ARAŞTIRMA SUNUMU"
    up2.font.name = "Calibri"
    up2.font.size = Pt(22)
    up2.font.bold = True
    up2.font.color.rgb = WHITE

    ttb = s1.shapes.add_textbox(Inches(0.9), Inches(2.65), Inches(11.5), Inches(2.3))
    ttf = ttb.text_frame
    ttf.word_wrap = True
    tp1 = ttf.paragraphs[0]
    tp1.text = "Federatif İnsan Aktivite Tanımada Diferansiyel Gizlilik ve Kuantizasyonun Birlikte Etkisi"
    tp1.font.name = "Calibri"
    tp1.font.size = Pt(31)
    tp1.font.bold = True
    tp1.font.color.rgb = CHARCOAL
    tp1.space_after = Pt(12)

    tp2 = ttf.add_paragraph()
    tp2.text = "Evaluating the Joint Impact of Differential Privacy and Quantization on Federated Human Activity Recognition"
    tp2.font.name = "Calibri"
    tp2.font.size = Pt(16.5)
    tp2.font.italic = True
    tp2.font.color.rgb = TEXT_MUTED

    meta_card = s1.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.9), Inches(5.35), Inches(11.5), Inches(1.35)
    )
    meta_card.adjustments[0] = 0.04
    meta_card.fill.solid()
    meta_card.fill.fore_color.rgb = CARD_BG
    meta_card.line.color.rgb = BORDER_LIGHT

    left_acc = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.9), Inches(5.35), Inches(0.09), Inches(1.35))
    left_acc.fill.solid()
    left_acc.fill.fore_color.rgb = BURGUNDY
    left_acc.line.fill.background()

    mtb = s1.shapes.add_textbox(Inches(1.2), Inches(5.53), Inches(11.0), Inches(1.0))
    mtf = mtb.text_frame
    mp1 = mtf.paragraphs[0]
    mp1.text = "Hazırlayan: Rümeysa Gökçe"
    mp1.font.name = "Calibri"
    mp1.font.size = Pt(16)
    mp1.font.bold = True
    mp1.font.color.rgb = CHARCOAL
    mp1.space_after = Pt(4)

    mp2 = mtf.add_paragraph()
    mp2.text = "Danışman: [Danışman Unvanı, Adı Soyadı]   |   Araştırma Alanları: Federatif Öğrenme • Diferansiyel Gizlilik • Uç Yapay Zekâ (INT8)"
    mp2.font.name = "Calibri"
    mp2.font.size = Pt(13.5)
    mp2.font.color.rgb = TEXT_MUTED

    # =========================================================================
    # SLAYT 2: SUNUM PLANI VE ARAŞTIRMA ÇERÇEVESİ
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    n2 = "Seminer raporumuzla birebir paralel olarak sunumumuz beş ana bölümden oluşuyor: İlk bölümde giyilebilir sensör tabanlı HAR problemindeki mahremiyet ve bellek açmazını tanımlayacağız. İkinci bölümde 20 güncel makaleyi 5 tematik eksende eleştirel biçimde sentezleyip literatürdeki boşluğu ortaya koyacağız. Ardından sıfır sızıntılı araştırma yöntemimizi, 35 koşuluk deney ve karmaşıklık matrisi bulgularımızı ve gelecek araştırma yönelimlerimizi paylaşacağım."
    _set_canvas_and_notes(s2, n2, slide_no=2, total=TOTAL)
    add_guide("Slayt 2 — Seminer Sunum Planı ve Araştırma Çerçevesi", n2)
    _header(s2, "Genel Çerçeve", "Seminer Sunum Planı ve Araştırmanın Kapsamı")

    _academic_card(
        s2, 0.45, 1.18, 6.10, 5.68,
        "Seminer Raporu ve Sunum Akışı",
        [
            "1. Giriş ve Araştırma Motivasyonu: Giyilebilir HAR, merkezi veri riski ve RQ1–RQ3 soruları",
            "2. Kapsamlı Literatür Araştırması (5 Eksen): Merkezi HAR, Dağıtık FL, Rényi DP, Uç Cihaz INT8 ve DP×Kuantizasyon sentezi",
            "3. Araştırma Yöntemi: Kişi bazlı sıfır sızıntı, ortak GroupNorm 1D-CNN, Poisson DP-SGD ve saf son işleme (val_proxy) INT8",
            "4. Deneysel Bulgular ve Tartışma: 5 tohumluk E1–E7 sonuçları, kalibrasyon denetimi ve 6×6 dinamik–statik karmaşıklık analizi",
            "5. Sonuç, Kapsam Sınırları ve Gelecek Araştırma Yönelimleri",
        ],
        accent=CHARCOAL, bg=CARD_BG, font_pt=13.0,
    )
    _metric_card(s2, 6.85, 1.18, 2.90, 2.68, "20 Kaynak", "5 Araştırma Ekseni", "2013–2025 arası literatürün\neleştirel kuramsal sentezi", BURGUNDY, TINT_BURGUNDY)
    _metric_card(s2, 9.98, 1.18, 2.90, 2.68, "30 Kişi", "UCI HAR Ham Sinyal", "9 kanal × 128 adım (50 Hz)\n17 Eğitim / 4 Vekil / 9 Test", SLATE, TINT_SLATE)
    _metric_card(s2, 6.85, 4.18, 2.90, 2.68, "35 Koşu", "5 Tohumlu Matris", "17/17 İstemci Poisson RDP +\nE1–E7 Confusion Matrix", OCHRE, TINT_OCHRE)
    _metric_card(s2, 9.98, 4.18, 2.90, 2.68, "2,80× & Δε=0", "Saf INT8 Sıkıştırma", "167,30 → 59,80 KB boyut\n%42,0 tepe RAM tasarrufu", SAGE, TINT_SAGE)

    # =========================================================================
    # SLAYT 3: 1. GİRİŞ — GİYİLEBİLİR HAR VE MAHREMİYET AÇMAZI
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    n3 = "Giriş bölümümüzde problemi tanımlayalım: Telefon ve akıllı saatlerdeki MEMS ivmeölçer ve jiroskop sensörleri saniyede 50 kez okuma alarak hareketleri 9 kanallı zaman serilerine dönüştürür. Derin ağlar bu pencerelerden günlük hareketleri yüksek başarıyla tanır; fakat tüm kullanıcıların ham hareket serilerini tek bir merkezi sunucuda toplamak adım simetrisinden günlük rutine kadar mahrem davranış izlerini açığa çıkarır."
    _set_canvas_and_notes(s3, n3, slide_no=3, total=TOTAL)
    add_guide("Slayt 3 — Giyilebilir HAR ve Merkezi Veri Toplamanın Riski", n3)
    _header(s3, "1. Giriş ve Araştırma Motivasyonu", "Giyilebilir Sensörlerle Aktivite Tanıma ve Mahremiyet Açmazı")

    flow_s3 = [
        ("MEMS Sensörler", ["Beldeki akıllı telefon", "3 eksen İvmeölçer", "3 eksen Jiroskop (50 Hz)"], CHARCOAL, TINT_SLATE),
        ("Kayan Pencereleme", ["2,56 sn zaman kesiti", "%50 örtüşmeli akış", "9 kanal × 128 okuma"], SLATE, TINT_SLATE),
        ("Derin Temsil", ["El yapımı özellik yok", "Ham seriden öğrenen", "1D Evrişimli Sinir Ağı"], BURGUNDY, TINT_BURGUNDY),
        ("6 Hareket Sınıfı", ["3 Dinamik: Yürüme, Merdiven", "3 Statik: Oturma, Ayakta,", "Uzanma (Laying)"], SAGE, TINT_SAGE),
    ]
    for i, (h_t, lns, col, b_c) in enumerate(flow_s3):
        bx = 0.45 + i * 3.18
        _step_box(s3, bx, 1.22, 2.82, 2.30, h_t, lns, accent=col, bg=b_c)
        if i < 3:
            _arrow(s3, bx + 2.86, 2.22)

    _academic_card(
        s3, 0.45, 3.82, 6.00, 3.05,
        "Sağlık Bilişimi Uygulama Alanları",
        [
            "Yaşlı bireylerde düşme tespiti ve uzaktan klinik izleme [1]–[3]",
            "Nörolojik ve ortopedik rehabilitasyon süreçlerinin takibi",
            "Giyilebilir uç düğümlerde sürekli fiziksel aktivite analizi",
        ],
        accent=SAGE, bg=CARD_BG, font_pt=13.2,
    )
    _academic_card(
        s3, 6.78, 3.82, 6.10, 3.05,
        "Merkezi Bulut Paradigmasının İki Temel Sorunu",
        [
            "Mahremiyet Riski: Sürekli hareket serileri kişinin yürüyüş imzasını, vücut duruşunu ve yaşam saatlerini ifşa eder [4].",
            "Uç Donanım Kısıtı: Giyilebilir işlemciler dar RAM ve Flash bütçeleriyle çalıştığından büyük FP32 modelleri yerel taşıyamaz [16].",
        ],
        accent=BURGUNDY, bg=TINT_BURGUNDY, font_pt=13.2,
    )

    # =========================================================================
    # SLAYT 4: 1. GİRİŞ — ÜÇ TAMAMLAYICI BİLEŞEN VE ARAŞTIRMA SORULARI
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    n4 = "Bu çift yönlü sorunu çözmek için üç araştırma alanını bir araya getiriyoruz: Federatif öğrenme ham veriyi cihazda tutar; Poisson alt-örneklemeli DP-SGD paylaşılan ağırlıklardan bilgi sızmasını matematiksel üst sınır altına alır; statik INT8 kuantizasyon ise modeli uç cihaz belleğine sığdırır. Seminer araştırmamız alttaki üç soruya yanıt aramaktadır."
    _set_canvas_and_notes(s4, n4, slide_no=4, total=TOTAL)
    add_guide("Slayt 4 — Üç Tamamlayıcı Bileşen ve Araştırma Soruları (RQ1–RQ3)", n4)
    _header(s4, "1. Giriş ve Araştırma Soruları", "Üç Tamamlayıcı Paradigma ve Araştırma Soruları (RQ1–RQ3)")

    _academic_card(
        s4, 0.45, 1.18, 3.98, 3.65,
        "1) Federatif Öğrenme (FL)",
        [
            "Ham sensör kayıtları kullanıcı cihazından hiç çıkmaz.",
            "Her cihaz yerel eğitim yapar; sunucu yalnızca ağırlıkları ortalar (FedAvg) [5], [8].",
        ],
        accent=CHARCOAL, bg=CARD_BG, font_pt=12.8,
    )
    _academic_card(
        s4, 4.68, 1.18, 3.98, 3.65,
        "2) Poisson DP-SGD & Rényi DP",
        [
            "Ağırlık güncellemelerinden tersine saldırıyla veri sızabilir [11], [13].",
            "Örnek gradyanları kırpılıp Gauss gürültüsü eklenir; kayıp bireysel RDP (ε_k, δ) ile izlenir [9], [10].",
        ],
        accent=BURGUNDY, bg=TINT_BURGUNDY, font_pt=12.8,
    )
    _academic_card(
        s4, 8.91, 1.18, 3.97, 3.65,
        "3) Saf Son İşleme Statik INT8",
        [
            "Eğitilen FP32 model, gizli eğitim verisine yeniden erişmeden 8-bit tamsayıya sıkıştırılır [14], [15].",
            "Son işleme bağışıklığıyla Δε_PTQ = 0 korunur.",
        ],
        accent=SAGE, bg=TINT_SAGE, font_pt=12.8,
    )
    _academic_card(
        s4, 0.45, 5.05, 12.43, 1.85,
        "Seminer Araştırmasının Odaklandığı Üç Soru",
        [
            "RQ1: Sıkı (ε₁=3,0) ve ılımlı (ε₂=8,0) DP bütçeleri genel doğruluğu ile dinamik ve statik hareket bloklarını nasıl etkiler?",
            "RQ2: Gizli eğitim verisine dokunmayan (val_proxy) statik INT8 dönüşümü, DP gürültülü modellerde yıkıcı hata birikimi yaratır mı?",
            "RQ3: Uç cihaz çıkarımında doğruluk, model boyutu (KB), tepe bellek (KB) ve gecikme (ms) dengesi nasıldır?",
        ],
        accent=OCHRE, bg=TINT_OCHRE, font_pt=12.6,
    )

    # =========================================================================
    # SLAYT 5: 2. LİTERATÜR ARAŞTIRMASI (1/2) — HAR VE FEDERATİF HAR EVRİMİ
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    n5 = "Seminer çalışmamızın kalbi olan literatür araştırmasının ilk bölümünde sensör tabanlı HAR ve dağıtık FL çalışmalarının evrimini inceledik. Anguita vd. el yapımı 561 öznitelik ve SVM ile %96 doğruluk alırken, Sarkar vd. CWT dalgacık imgeleriyle %99,45'e, Raja Sekaran vd. ham sinyal üzerinde TCN-GRU ile %97,25'e çıkmıştır; ancak hepsi veriyi merkezde toplar. Dağıtık tarafta ise Albogamy ağırlıklı FedAvg ile %95,60 başarı almış fakat ne resmi DP ne de INT8 sıkıştırma uygulamıştır."
    _set_canvas_and_notes(s5, n5, slide_no=5, total=TOTAL)
    add_guide("Slayt 5 — Literatür Araştırması (1/2): Merkezi HAR ve Federatif HAR Evrimi", n5)
    _header(s5, "2. Kapsamlı Literatür Araştırması (1 / 2)", "Sensör Tabanlı Merkezi HAR ve Dağıtık Federatif HAR Çalışmalarının Eleştirel Analizi")

    _academic_card(
        s5, 0.45, 1.18, 6.05, 5.70,
        "Eksen 1: Merkezi HAR Kıyaslamaları ([1]–[4])",
        [
            "Anguita vd. (2013) [1]: 30 kişilik UCI HAR standardı; 561 el yapımı zaman/frekans özniteliği + MC-SVM → %96,00 doğruluk (cihazda ağır ön işleme maliyeti).",
            "Sarkar vd. (2023) [2]: CWT zaman-frekans imgeleri + Uzamsal Dikkatli 2D-CNN + Genetik Algoritma → %99,45 doğruluk (uç cihaz yerel eğitimi için çok ağır).",
            "Raja Sekaran vd. (2024) [3]: 9 ham kanal üzerinde 183K parametreli hibrit TCN-GRU → %97,25 doğruluk (tüm ham veriyi merkezi sunucuda toplar).",
            "Aouedi vd. (2024) [4]: Merkezi HAR sistemlerinin mahremiyet açığını belgeleyip FL + DP + düşük bit sıkıştırma çağrısı yapan kapsamlı tarama.",
        ],
        accent=CHARCOAL, bg=CARD_BG, font_pt=12.4,
    )
    _academic_card(
        s5, 6.80, 1.18, 6.08, 5.70,
        "Eksen 2: Federatif Öğrenme ve Dağıtık HAR ([5]–[8])",
        [
            "McMahan vd. (2017) [5]: FedAvg ile yerel çoklu epoch eğitimi; Non-IID kullanıcı verisinde iletişim turlarını 10–100× azaltan temel paradigma.",
            "Kairouz vd. (2021) [6]: İstemci heterojenliği (client drift), iletişim ve gradyan sızıntısını tanımlayıp 'sürekli DP gürültüsü × ayrık kuantizasyon' etkileşimini açık problem ilan eden monografi.",
            "Albogamy (2025) [7]: IoMT ortamında 1D-CNN + LSTM-GRU (PEN) ve ağırlıklı FedAvg ile %95,60 UCI HAR doğruluğu; ancak matematiksel DP ve INT8 yok.",
            "Beutel vd. (2020) [8]: Heterojen istemci simülasyonlarını standartlaştıran açık kaynaklı Flower araştırma altyapısı.",
        ],
        accent=BURGUNDY, bg=TINT_BURGUNDY, font_pt=12.4,
    )

    # =========================================================================
    # SLAYT 6: 2. LİTERATÜR ARAŞTIRMASI (2/2) — DP, INT8 VE ARAŞTIRMA BOŞLUĞU
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    n6 = "Literatür araştırmamızın ikinci kısmında DP, INT8 kuantizasyon ve ikisinin kesişimini inceledik. Abadi vd. DP-SGD'yi, Mironov Rényi DP'yi, McMahan vd. istemci düzeyi DP'yi, Yousefpour vd. ise Opacus ve GroupNorm zorunluluğunu ortaya koymuştur. Jacob, Nagel ve Gholami gürültüsüz ağlarda INT8 PTQ'yu kurarken; Youn, Guo, Hasırcıoğlu ve Kang yalnızca görüntü kümelerinde sunucuya giden haberleşme gradyanlarını sıkıştırmıştır. Tablo 1 bu beş eksen karşısında araştırmamızın özgün konumunu özetler."
    _set_canvas_and_notes(s6, n6, slide_no=6, total=TOTAL)
    add_guide("Slayt 6 — Literatür Araştırması (2/2): Rényi DP, INT8 ve Sentez Tablosu", n6)
    _header(s6, "2. Kapsamlı Literatür Araştırması (2 / 2)", "Rényi DP, Uç Cihaz INT8 Kuantizasyonu ve Beş Eksenli Literatür Sentezi (Tablo 1)")

    t6 = s6.shapes.add_table(7, 6, Inches(0.42), Inches(1.14), Inches(12.48), Inches(3.88))
    _format_table(
        t6.table,
        headers=["Araştırma Ekseni", "Temsilci Kaynaklar", "Alan / Veri", "FL", "DP Mekanizması", "Kuantizasyon Odağı"],
        rows=[
            ["1. Merkezi HAR", "Anguita [1], Sarkar [2], Sekaran [3]", "UCI HAR", "Hayır", "Hayır", "Yok (FP32)"],
            ["2. Federatif HAR", "Aouedi [4], McMahan [5], Albogamy [7], Flower [8]", "UCI HAR / IoMT", "Evet", "Hayır (Kavramsal [4])", "Yok (FP32)"],
            ["3. Derin Ağlarda DP", "Kairouz [6], Abadi [9], Mironov [10], McMahan [11], Opacus [12], Saha [13]", "Görüntü / Dil", "Kısmi", "DP-SGD, RDP", "Yok (FP32)"],
            ["4. Uç Çıkarım INT8", "Jacob [14], Nagel [15], Gholami [16]", "ImageNet / Edge", "Hayır", "Hayır", "Gürültüsüz Ağda INT8 PTQ/QAT"],
            ["5. DP + Uplink Sıkıştırma", "Youn [17], Guo [18], Hasırcıoğlu [19], Kang [20]", "MNIST / CIFAR", "Evet", "RDP, Dithering", "Sadece Haberleşme (1–4 bit)"],
            ["Bu Araştırma (FedHAR-Q)", "5 Tohumlu (35 Koşu) Kontrollü Çalışma", "UCI HAR (9 Ham Kanal)", "Evet (17 İst.)", "Poisson DP-SGD, Bireysel RDP", "Saf Post-Processing val_proxy INT8"],
        ],
        widths=[2.15, 3.45, 1.65, 1.05, 2.00, 2.18],
        font_pt=10.3,
        hl_rows=(5,),
    )
    _academic_card(
        s6, 0.42, 5.18, 12.48, 1.72,
        "Literatür Sentezinden Çıkan Özgün Araştırma Boşluğu",
        [
            "1) DP-SGD ile eğitilmiş federatif bir 1D-CNN HAR ağının uç cihaz çıkarımı için statik INT8 PTQ'ya dönüştürüldüğünde gürültü ile yuvarlama hatasının birikip birikmediği,",
            "2) INT8 aktivasyon kalibrasyonunda gizli eğitim verisinin yeniden kullanılmasının DP son işleme bağışıklığına etkisi ve 3) DP gürültüsünün dinamik/statik hareket sınıflarındaki karmaşıklık yapısı daha önce incelenmemiştir.",
        ],
        accent=BURGUNDY, bg=TINT_BURGUNDY, font_pt=12.2,
    )

    # =========================================================================
    # SLAYT 7: 3. YÖNTEM — KİŞİ BAZLI VERİ PROTOKOLÜ VE VEKİL KALİBRASYON
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    n7 = "Yöntem bölümümüzün ilk adımı veri ve gizlilik sızıntısını sıfırlamaktır. %50 örtüşen pencereler rastgele bölünürse aynı kişinin komşu pencereleri hem eğitim hem teste düşer. Biz 30 kişiyi katılımcı düzeyinde üçe ayırdık: 17 gizli eğitim istemcisi, 4 doğrulama/vekil kalibrasyon katılımcısı ve 9 kilitli test katılımcısı."
    _set_canvas_and_notes(s7, n7, slide_no=7, total=TOTAL)
    add_guide("Slayt 7 — Kişi Bazlı Veri Protokolü ve Vekil Kalibrasyon", n7)
    _header(s7, "3. Araştırma Yöntemi — Veri Protokolü", "Sıfır Sızıntılı Kişi Bazlı Ayrım ve Vekil Kalibrasyon Kümesi")

    _metric_card(s7, 0.45, 1.22, 3.95, 2.30, "17 Katılımcı", "Gizli FL Eğitim Kümesi (D_train)", "5.879 pencere (9 × 128)\n17 bağımsız Non-IID istemci\n(281 – 408 pencere / istemci)", CHARCOAL, TINT_SLATE)
    _metric_card(s7, 4.68, 1.22, 3.95, 2.30, "4 Katılımcı", "Doğrulama & Vekil Küme (D_val)", "1.473 pencere (Kesişimsiz)\nEn iyi tur seçimi + Saf son işleme\nINT8 kalibrasyonu (Δε_PTQ = 0)", OCHRE, TINT_OCHRE)
    _metric_card(s7, 8.91, 1.22, 3.97, 2.30, "9 Katılımcı", "Kilitli Test Kümesi (D_test)", "2.947 pencere (5 tohum: 14.735 tahmin)\nEğitim, seçim ve kalibrasyona\nkesinlikle kapalı!", SAGE, TINT_SAGE)

    _academic_card(
        s7, 0.45, 3.82, 12.43, 3.05,
        "Metodolojik Güvenilirlik ve Saf Son İşleme (Pure Post-Processing) İlkeleri",
        [
            "Kesişimsiz Katılımcılar (S_train ∩ S_val ∩ S_test = ∅): Model kişiye özel yürüyüşü ezberleyemez; yeni bireyler üzerinde genelleme ölçülür.",
            "Sızıntısız Z-Skor Normalizasyonu: 9 ham kanalın (gövde ivmesi, jiroskop, toplam ivme) μ_c ve σ_c değerleri yalnızca 17 eğitim kişisinden çıkarılır.",
            "Kalibrasyon Gizlilik Düzeltmesi (val_proxy): Statik INT8 aktivasyon ölçekleri korunan D_train verisine tekrar dokunmadan ayrık 4 kişilik D_val vekil kümesinden hesaplanır; böylece DP son işleme bağışıklığı kusursuz korunur [10], [20].",
        ],
        accent=BURGUNDY, bg=CARD_BG, font_pt=13.0,
    )

    # =========================================================================
    # SLAYT 8: 3. YÖNTEM — ORTAK 1D-CNN AĞ MİMARİSİ
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    n8 = "Tüm deney koşullarında adil karşılaştırma sağlamak için 41.286 parametreli tek bir ortak ağ (FedHAR1DCNN) tasarladık. BatchNorm yığın içi örnekleri karıştırıp DP garantisini bozduğu için tüm bloklarda örnek-içi GroupNorm(8) kullandık; son bloktaki 4 bölgeli havuzlama ise yürüyüş ve merdiven sınıflarının adım fazını koruyor."
    _set_canvas_and_notes(s8, n8, slide_no=8, total=TOTAL)
    add_guide("Slayt 8 — Ortak FedHAR1DCNN Ağ Mimarisi", n8)
    _header(s8, "3. Araştırma Yöntemi — Ağ Mimarisi", "DP ve Kuantizasyon Uyumlu Ortak Hafif 1D-CNN (FedHAR1DCNN)")

    layers = [
        ("Girdi & Kapı", ["9 × 128 Sinyal", "QuantStub()"], SLATE, TINT_SLATE),
        ("Blok 1 (1.536)", ["Conv1d(9→32, k=5)", "GroupNorm(8, 32)", "ReLU + MaxPool(2)"], CHARCOAL, CARD_BG),
        ("Blok 2 (10.432)", ["Conv1d(32→64, k=5)", "GroupNorm(8, 64)", "ReLU + MaxPool(2)"], CHARCOAL, CARD_BG),
        ("Blok 3 (12.480)", ["Conv1d(64→64, k=3)", "GroupNorm(8, 64)", "AdaptiveAvgPool(4)"], BURGUNDY, TINT_BURGUNDY),
        ("Başlık (16.838)", ["Linear(256→64→6)", "Dropout(0,2)", "DeQuantStub()"], SAGE, TINT_SAGE),
    ]
    for i, (lt, llns, col, b_c) in enumerate(layers):
        bx = 0.42 + i * 2.55
        _step_box(s8, bx, 1.22, 2.25, 2.15, lt, llns, accent=col, bg=b_c)
        if i < 4:
            _arrow(s8, bx + 2.28, 2.16, 0.24, 0.26)

    _academic_card(
        s8, 0.42, 3.68, 4.00, 3.20,
        "Örnek-İçi GroupNorm(8)",
        [
            "BatchNorm yığındaki örnekleri karıştırarak tekil örnek gradyan duyarlılığını bozar [12].",
            "GroupNorm her pencereyi kendi içinde normalize ederek hem DP hem INT8 ile uyum sağlar.",
        ],
        accent=BURGUNDY, bg=TINT_BURGUNDY, font_pt=12.6,
    )
    _academic_card(
        s8, 4.66, 3.68, 4.00, 3.20,
        "Kompakt Boyut (41.286 Param.)",
        [
            "İzotropik DP gürültüsünün toplam kare normu (d · σ² · C²) parametre boyutuyla büyür [9].",
            "Kompakt yapı (167,30 KB FP32) gürültü enerjisini sınırlayarak yakınsamayı korur.",
        ],
        accent=CHARCOAL, bg=CARD_BG, font_pt=12.6,
    )
    _academic_card(
        s8, 8.90, 3.68, 4.00, 3.20,
        "Zamansal Adım Fazı Korunumu",
        [
            "Zaman eksenini tek ortalamaya çökertmek yerine 4 alt bölgeye (64×4 = 256) özetler.",
            "Düz yürüme ile merdiven iniş/çıkışı arasındaki adım fazını korur.",
        ],
        accent=SAGE, bg=TINT_SAGE, font_pt=12.6,
    )

    # =========================================================================
    # SLAYT 9: 3. YÖNTEM — POISSON DP-SGD, BİREYSEL RDP VE INT8 BORU HATTI
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    n9 = "Eğitim ve sıkıştırma boru hattımızda Rényi DP teoreminin alt-örnekleme varsayımı gerçek Poisson örneklemesiyle (Opacus DPDataLoader) sağlanır. Rastgele Poisson yığın boyutundan bilgi sızmaması için kayıp toplam indirgemeli hesaplanıp payda sabit beklenen yığın boyutuna kilitlenir. 17 istemcinin tamamında δ = 10⁻⁴ << 1/n_k şartı ve bireysel ε_k sınırları doğrulanır."
    _set_canvas_and_notes(s9, n9, slide_no=9, total=TOTAL)
    add_guide("Slayt 9 — Poisson DP-SGD, Bireysel RDP ve Statik INT8 Boru Hattı", n9)
    _header(s9, "3. Araştırma Yöntemi — Eğitim ve Sıkıştırma", "Poisson Alt-Örneklemeli DP-SGD, İstemci Bazlı RDP ve Statik INT8 PTQ")

    pipe = [
        ("1. Flower FedAvg", ["K = 17 İstemci (%100)", "R = 30 Tur, E = 2 Epoch", "160,64 MB iletişim [8]"], CHARCOAL, CARD_BG),
        ("2. Poisson DP-SGD", ["DPDataLoader (q_k = 1/|B_k|)", "Sabit payda B_k* + sum kaybı", "Kırpma C = 2,0 + Gauss [12]"], BURGUNDY, TINT_BURGUNDY),
        ("3. Bireysel RDP", ["17 ayrı RDPAccountant [10]", "δ = 10⁻⁴ << 1/n_k (≥24,5×)", "T_k ∈ {300,360,420} → σ_k"], OCHRE, TINT_OCHRE),
        ("4. val_proxy INT8", ["Simetrik ağırlık (qint8)", "Ayrık D_val aktiv. (quint8)", "Δε_PTQ = 0! [14], [20]"], SAGE, TINT_SAGE),
    ]
    for i, (pt, plns, col, b_c) in enumerate(pipe):
        bx = 0.45 + i * 3.18
        _step_box(s9, bx, 1.22, 2.84, 2.50, pt, plns, accent=col, bg=b_c)
        if i < 3:
            _arrow(s9, bx + 2.88, 2.34)

    _academic_card(
        s9, 0.45, 4.02, 6.05, 2.85,
        "Gizlilik Birimi: Örnek Düzeyi vs. İstemci Düzeyi DP",
        [
            "Yüz binlerce istemci gerektiren istemci düzeyi DP [11], 17 katılımcılı küçük sensör kümelerinde sinyali tamamen bastırır.",
            "Bu araştırmada her istemcinin yerel 2,56 sn pencerelerini koruyan örnek düzeyi Poisson DP-SGD uygulanmış ve 17 istemcinin tamamında bütçeler ayrı ayrı doğrulanmıştır.",
        ],
        accent=CHARCOAL, bg=CARD_BG, font_pt=12.6,
    )
    _academic_card(
        s9, 6.80, 4.02, 6.08, 2.85,
        "Sabit Payda ve Saf Son İşleme Güvencesi",
        [
            "Poisson örneklemesinde rastgele yığın boyutuna (|B_t|) bölmek yerine sabit beklenen payda B_k* kullanılarak yığın büyüklüğü sızıntısı önlenmiştir.",
            "Kalibrasyonda gizli D_train'e erişim sıfırlandığı için INT8 dönüşümü ek ε maliyeti doğurmaz.",
        ],
        accent=SAGE, bg=TINT_SAGE, font_pt=12.6,
    )

    # =========================================================================
    # SLAYT 10: 4. DENEYSEL BULGULAR — TABLO 2 (5 TOHUMLUK 35 KOŞU ÖZETİ)
    # =========================================================================
    s10 = prs.slides.add_slide(blank)
    n10 = "Seminer raporumuzdaki Tablo 2'de yedi deney koşulunun 5 bağımsız rastgele tohum (42, 123, 999, 2024, 777 — toplam 35 koşu ve koşul başına 14.735 test tahmini) üzerinden ürettiği sonuçları görüyoruz. Tabloda genel doğruluğun yanında dinamik ve statik hareket bloklarının doğru tanıma oranları da birlikte verilmiştir."
    _set_canvas_and_notes(s10, n10, slide_no=10, total=TOTAL)
    add_guide("Slayt 10 — Tablo 2: 5 Tohumluk (35 Koşu) E1–E7 Sonuç Özeti", n10)
    _header(s10, "4. Deneysel Bulgular ve Tartışma", "Tablo 2: E1–E7 Başarım, Kaynak ve Dinamik/Statik Blok Sonuçları (5 Tohum = 35 Koşu)")

    t10 = s10.shapes.add_table(8, 10, Inches(0.36), Inches(1.16), Inches(12.60), Inches(4.38))
    _format_table(
        t10.table,
        headers=[
            "Kod", "Koşul ve Kalibrasyon", "Maks. ε_k", "Ort. σ_k", "Accuracy (%)",
            "Macro-F1 (%)", "Dinamik Rec.", "Statik Rec.", "Boyut / RAM", "Gecikme (ms)"
        ],
        rows=[
            ["E1", "Merkezi Üst Sınır (FP32)", "∞", "—", "93,47 ± 1,04", "93,45 ± 1,04", "%96,55", "%90,73", "167,3 / 327,6 KB", "0,342 ± 0,060"],
            ["E2", "Federatif FedAvg (FP32)", "∞", "—", "90,02 ± 0,78", "90,11 ± 0,81", "%95,61", "%85,05", "167,3 / 327,6 KB", "0,348 ± 0,059"],
            ["E3", "FL + INT8 (val_proxy)", "∞", "—", "90,04 ± 0,83", "90,13 ± 0,86", "%95,61", "%85,08", "59,8 / 190,0 KB", "1,488 ± 0,174"],
            ["E4", "FL + Sıkı DP (ε₁=3, FP32)", "3,00", "4,39", "71,85 ± 4,78", "68,83 ± 7,26", "%56,16", "%85,80", "167,3 / 327,6 KB", "0,386 ± 0,028"],
            ["E5", "FL + Sıkı DP + INT8 (Δε=0)", "3,00", "4,39", "71,12 ± 4,57", "67,75 ± 7,13", "%54,62", "%85,80", "59,8 / 190,0 KB", "1,625 ± 0,170"],
            ["E6", "FL + Ilımlı DP (ε₂=8, FP32)", "7,99", "2,03", "78,52 ± 3,46", "77,20 ± 4,76", "%70,84", "%85,35", "167,3 / 327,6 KB", "0,371 ± 0,024"],
            ["E7", "FL + Ilımlı DP + INT8 (Δε=0)", "7,99", "2,03", "78,26 ± 3,42", "76,90 ± 4,84", "%70,30", "%85,33", "59,8 / 190,0 KB", "1,591 ± 0,064"],
        ],
        widths=[0.62, 2.55, 0.90, 0.80, 1.38, 1.38, 1.12, 1.08, 1.52, 1.25],
        font_pt=10.4,
        hl_rows=(2, 6),
    )
    _academic_card(
        s10, 0.36, 5.70, 12.60, 1.22,
        "İstemci Bazlı RDP Doğrulama Özeti",
        [
            "5 tohum × 17 istemci × 2 DP rejimi = 170 bireysel eğitim izinin tamamında (170/170) yerel güvenlik payı 1/(n_k·δ) ∈ [24,5×, 35,6×] ve 30. tur bütçeleri ε_{k,30} ∈ [2,9912–2,9983] ≤ 3,00 ile [7,9939–7,9945] ≤ 8,00 aralığında sıfır aşımla doğrulanmıştır.",
        ],
        accent=CHARCOAL, bg=CARD_BG, font_pt=12.0,
    )

    # =========================================================================
    # SLAYT 11: ŞEKİL 1 VE ŞEKİL 2 — BAŞARIM VE YAKINSAMA / RDP BANDI
    # =========================================================================
    s11 = prs.slides.add_slide(blank)
    n11 = "Solda 5 tohumluk Test Accuracy ve Macro-F1 dağılımını, sağda ise 30 iletişim turu boyunca doğrulama yakınsama eğrilerini ve 17 istemcinin bireysel Rényi DP bütçe bandını görüyoruz. Gizliliksiz FL %90,02 ile merkezi üst sınıra (%93,47) çok yaklaşırken, ılımlı DP (E6) 20. turdan itibaren kararlı biçimde yakınsamaktadır."
    _set_canvas_and_notes(s11, n11, slide_no=11, total=TOTAL)
    add_guide("Slayt 11 — Genel Başarım (Şekil 1) ve Yakınsama / RDP Bandı (Şekil 2)", n11)
    _header(s11, "4. Deneysel Bulgular — Başarım ve Yakınsama", "5 Tohumluk Sınıflandırma Karşılaştırması ve 17 İstemcili RDP Bütçe Bandı")

    _place_figure(s11, fig_dir / "fig1_accuracy_f1_comparison.png", 0.35, 1.08, 5.55, 4.30)
    _place_figure(s11, fig_dir / "fig2_convergence_and_epsilon_curves.png", 6.05, 1.08, 6.90, 4.30)

    _academic_card(
        s11, 0.35, 5.50, 5.55, 1.45,
        "Merkezi vs. Federatif (E1 vs. E2)",
        [
            "3,45 puanlık fark yürüyüşten (%98,04 vs %98,02) değil, bireysel kemer açısına duyarlı Oturma/Ayakta sınıflarından kaynaklanır.",
        ],
        accent=CHARCOAL, bg=CARD_BG, font_pt=12.0,
    )
    _academic_card(
        s11, 6.05, 5.50, 6.90, 1.45,
        "Adil İstemci Bütçesi ve Yakınsama",
        [
            "İstemciye özel σ_k kalibrasyonu sayesinde 17 istemcinin min–maks ε_k bandı çizgi kalınlığında kalmış ve 30. turda hedefe tam oturmuştur.",
        ],
        accent=BURGUNDY, bg=TINT_BURGUNDY, font_pt=12.0,
    )

    # =========================================================================
    # SLAYT 12: ŞEKİL 3 — KALİBRASYON GİZLİLİK DENETİMİ VE DP × INT8 ETKİLEŞİMİ (RQ2)
    # =========================================================================
    s12 = prs.slides.add_slide(blank)
    n12 = "İkinci araştırma sorumuz (RQ2) kapsamında hem üç ayrı kalibrasyon protokolünü denetledik hem de FP32–INT8 etkileşim eğrilerini çıkardık. Kalibrasyonu gizli D_train yerine ayrık D_val vekil kümesine taşımak ek gizlilik kaybını sıfırlarken (Δε=0) hiçbir doğruluk kaybı yaratmamıştır. Üstteki grafikte düz FP32 ve kesikli INT8 çizgilerinin çakışması yıkıcı hata birikimi olmadığını kanıtlar."
    _set_canvas_and_notes(s12, n12, slide_no=12, total=TOTAL)
    add_guide("Slayt 12 — Kalibrasyon Denetimi ve DP × INT8 Etkileşimi (Şekil 3)", n12)
    _header(s12, "4. Deneysel Bulgular — RQ2 Analizi", "Kalibrasyon Protokolü Gizlilik Denetimi ve DP × Statik INT8 Etkileşimi")

    _place_figure(s12, fig_dir / "fig3_dp_quantization_interaction.png", 0.42, 1.05, 12.48, 3.82)

    t12 = s12.shapes.add_table(4, 6, Inches(0.42), Inches(5.00), Inches(12.48), Inches(1.98))
    _format_table(
        t12.table,
        headers=["Kalibrasyon Protokolü", "Gizli D_train Erişimi", "Saf Post-Processing", "E3 (DP Yok) INT8", "E5 (ε₁=3,0) INT8", "E7 (ε₂=8,0) INT8"],
        rows=[
            ["val_proxy (Önerilen Ayrık D_val)", "Hayır (Sıfır)", "Evet (Δε_PTQ = 0)", "%90,04 (+0,02)", "%71,12 (-0,73)", "%78,26 (-0,26)"],
            ["data_free_gaussian (Sentetik N(0,1))", "Hayır (Sıfır)", "Evet (Δε_PTQ = 0)", "%90,06 (+0,04)", "%71,10 (-0,75)", "%77,75 (-0,78)"],
            ["train_private (Tanısal D_train)", "Evet (Tanısal)", "Hayır (Aralık Sorgusu)", "%90,02 (0,00)", "%70,97 (-0,88)", "%78,20 (-0,32)"],
        ],
        widths=[3.25, 2.05, 2.20, 1.66, 1.66, 1.66],
        font_pt=10.6,
        hl_rows=(0,),
    )

    # =========================================================================
    # SLAYT 13: ŞEKİL 5 — E1–E7 KARMAŞIKLIK MATRİSLERİ VE DİNAMİK–STATİK KEŞFİ
    # =========================================================================
    s13 = prs.slides.add_slide(blank)
    n13 = "Seminer araştırmamızın en çarpıcı fiziksel bulgusu E1–E7 birleştirilmiş 6×6 karmaşıklık matrislerinde ortaya çıkmıştır: Sabit DC yerçekimi yönüne dayanan yeşil 3×3 statik duruş bloğu en ağır DP gürültüsünde (ε=3,0) bile %85,80 doğru tanıma oranıyla hiç bozulmamaktadır! Kırmızı 3×3 dinamik yürüyüş bloğunda ise kaybın %97,8'i statik sınıflara sızmadan (<%1 sızma) yürüyüş, merdiven çıkma ve merdiven inmenin kendi içindeki adım fazı karışmasında toplanmaktadır."
    _set_canvas_and_notes(s13, n13, slide_no=13, total=TOTAL)
    add_guide("Slayt 13 — E1–E7 Karmaşıklık Matrisleri ve Dinamik–Statik Spektral Keşif (Şekil 5)", n13)
    _header(s13, "4. Deneysel Bulgular — Dinamik vs. Statik Analizi", "E1–E7 Birleştirilmiş Karmaşıklık Matrisleri ve Spektral Gürültü Seçiciliği")

    _place_figure(s13, fig_dir / "fig5_confusion_matrices_E1_E7.png", 0.30, 1.05, 8.50, 5.95)

    _academic_card(
        s13, 8.92, 1.12, 4.02, 2.80,
        "Yeşil 3×3: Statik Duruş Bağışıklığı",
        [
            "Statik blok doğru tanıma: E2 %85,05 → E6 %85,35 → E4 (ε=3) %85,80 (Uzanma: %99,76 F1).",
            "128 adım boyunca sabit yönlü (0 Hz / DC) yerçekimi vektörü güçlü ve tutarlı gradyan ürettiği için gürültüye yenilmez.",
        ],
        accent=SAGE, bg=TINT_SAGE, font_pt=12.0,
    )
    _academic_card(
        s13, 8.92, 4.10, 4.02, 2.85,
        "Kırmızı 3×3: %97,8 Grup İçi Karışma",
        [
            "Dinamik ↔ Statik çapraz sızma E4'te dahi yalnızca %0,84'tür (%99+ hareket ayrımı).",
            "DP kaynaklı dinamik hatanın %97,8'i düz yürüme ile merdiven iniş/çıkışının yüksek frekanslı adım fazları arasındadır.",
        ],
        accent=BURGUNDY, bg=TINT_BURGUNDY, font_pt=12.0,
    )

    # =========================================================================
    # SLAYT 14: ŞEKİL 4 — UÇ CİHAZ KAYNAK TÜKETİMİ VE GROUPNORM GECİKMESİ (RQ3)
    # =========================================================================
    s14 = prs.slides.add_slide(blank)
    n14 = "Üçüncü araştırma sorumuz (RQ3) açısından statik INT8 dönüşümü tüm rejimlerde model boyutunu 2,80 kat (59,80 KB) küçültmüş ve tepe çıkarım belleğini %42 azaltmıştır. DP uyumlu GroupNorm katmanları BatchNorm gibi evrişim ağırlığına katlanamadığı için oluşan ~1,59 ms tek pencere CPU gecikmesi ise 1.280 ms'lik gerçek zamanlı karar aralığının yalnızca %0,12'sini tüketmektedir."
    _set_canvas_and_notes(s14, n14, slide_no=14, total=TOTAL)
    add_guide("Slayt 14 — Uç Cihaz Kaynak Tüketimi ve GroupNorm Gecikme Bulgusu (Şekil 4)", n14)
    _header(s14, "4. Deneysel Bulgular — RQ3 Kaynak Analizi", "Boyut–Doğruluk Ödünleşimi, Sınıf Bazlı F1 ve GroupNorm Çıkarım Gecikmesi")

    _place_figure(s14, fig_dir / "fig4_size_tradeoff_and_per_class_f1.png", 0.38, 1.12, 8.15, 5.75)

    _academic_card(
        s14, 8.72, 1.18, 4.18, 2.72,
        "Uç Cihaz Bellek Kazanımları",
        [
            "2,80× Disk Küçülmesi: 167,30 KB → 59,80 KB (Conv/Linear 4× küçülür; ~19 KB GroupNorm ve ölçek meta verisidir).",
            "%42,0 Tepe RAM Tasarrufu: 327,64 KB → 189,95 KB.",
        ],
        accent=SAGE, bg=TINT_SAGE, font_pt=12.3,
    )
    _academic_card(
        s14, 8.72, 4.10, 4.18, 2.78,
        "Donanım–Algoritma Etkileşimi",
        [
            "DP uyumlu GroupNorm evrişime katlanamadığı için DeQuant→GN→Quant köprüleri CPU süresini 0,37 ms → 1,59 ms yapar.",
            "1.280 ms akış adımının yalnızca %0,12'sidir.",
        ],
        accent=CHARCOAL, bg=CARD_BG, font_pt=12.3,
    )

    # =========================================================================
    # SLAYT 15: 5. SONUÇ, KAPSAM SINIRLARI VE GELECEK ÇALIŞMALAR
    # =========================================================================
    s15 = prs.slides.add_slide(blank)
    n15 = "Sonuç bölümümüzde bulgularımızı, kapsam sınırlarımızı ve gelecek araştırma yönelimlerimizi özetliyoruz: E7 konfigürasyonu doğrulanmış bireysel Rényi DP garantisi ve sıfır ek kalibrasyon maliyeti altında %78,26 doğruluk ve 59,80 KB boyutla pratik bir uç cihaz dengesi sunmaktadır. Gelecek araştırmalarda gömülü ARM üzerinde fiziksel güç ölçümü ve sıkı DP'deki dinamik adım karışmasını çözmek üzere QAT+DP ortak eğitimi planlanmaktadır."
    _set_canvas_and_notes(s15, n15, slide_no=15, total=TOTAL)
    add_guide("Slayt 15 — Sonuç, Kapsam Sınırları ve Gelecek Araştırmalar", n15)
    _header(s15, "5. Sonuç ve Değerlendirme", "Temel Bilimsel Çıkarımlar, Kapsam Sınırları ve Gelecek Araştırma Yönelimleri")

    _academic_card(
        s15, 0.45, 1.20, 3.98, 5.68,
        "Temel Bilimsel Sonuçlar",
        [
            "Gizliliksiz FL (%90,02), ham veriyi paylaşmadan merkezi üst sınıra (%93,47) yaklaşmıştır.",
            "DP gürültüsü statik duruşları hiç bozmazken (%85,80), dinamik hataların %97,8'ini yürüyüş/merdiven faz karışmasına hapsetmiştir.",
            "Ayrık val_proxy INT8 PTQ, ek ε harcamadan (Δε=0) boyutu 2,80× ve RAM'i %42 azaltmıştır.",
        ],
        accent=SAGE, bg=TINT_SAGE, font_pt=12.6,
    )
    _academic_card(
        s15, 4.68, 1.20, 3.98, 5.68,
        "Kapsam ve Sınırlılıklar",
        [
            "Örnek Düzeyi DP: Koruma tekil 2,56 sn pencereleri düzeyindedir; istemci düzeyi DP yüzlerce katılımcı gerektirir [11].",
            "Kuramsal RDP Sınırı: Raporlanan ε_k değerleri üst sınırdır; ampirik LiRA MIA saldırı testi koşulmamıştır [20].",
            "CPU Simülasyonu: Fiziksel akım sensörü bağlanmadığından batarya/mJ iddiasında bulunulmamıştır.",
        ],
        accent=BURGUNDY, bg=TINT_BURGUNDY, font_pt=12.6,
    )
    _academic_card(
        s15, 8.91, 1.20, 3.97, 5.68,
        "Gelecek Araştırma Yönelimleri",
        [
            "Gömülü ARM Cortex-A / Cortex-M üzerinde fiziksel güç ölçerle mJ/çıkarım enerji analizi yapılması.",
            "Sıkı gizlilikteki (ε ≤ 3,0) dinamik yürüyüş karışmasını çözmek üzere QAT + DP-SGD ortak tasarımı.",
            "Geniş katılımcılı çoklu sensör kümelerinde istemci düzeyi DP ve LiRA MIA saldırı testleri.",
        ],
        accent=CHARCOAL, bg=CARD_BG, font_pt=12.6,
    )

    # =========================================================================
    # SLAYT 16: KAYNAKLAR (1/2) — GRUP 1, GRUP 2 VE GRUP 3 ([1]–[13])
    # =========================================================================
    s16 = prs.slides.add_slide(blank)
    n16 = "Seminer araştırmamızda incelediğimiz 20 akademik kaynağın tamamını beş tematik grup halinde sunuyoruz. İlk üç grubumuz sensör tabanlı HAR kıyaslamalarını [1]–[4], federatif öğrenme ve Flower altyapısını [5]–[8] ve derin ağlarda DP-SGD, Rényi DP ile Opacus çalışmalarını [9]–[13] içermektedir."
    _set_canvas_and_notes(s16, n16, slide_no=16, total=TOTAL)
    add_guide("Slayt 16 — Kaynaklar (1/2): Gruplar 1–3 ([1]–[13])", n16)
    _header(s16, "Kaynaklar (1 / 2)", "Tematik Gruplarına Göre İncelenen 20 Kaynak: HAR, Federatif Öğrenme ve Diferansiyel Gizlilik")

    _academic_card(
        s16, 0.45, 1.15, 6.10, 2.78,
        "Grup 1: Sensör Tabanlı HAR ve UCI HAR ([1]–[4])",
        [
            "[1] D. Anguita vd., \"A public domain dataset for human activity recognition using smartphones,\" Proc. ESANN, 2013.",
            "[2] A. Sarkar vd., \"Human activity recognition from sensor data using spatial attention-aided CNN with GA,\" Neural Comput. Appl., 2023.",
            "[3] S. Raja Sekaran vd., \"A hybrid TCN-GRU model for classifying human activities using inertial signals,\" PLOS ONE, 2024.",
            "[4] O. Aouedi vd., \"Federated learning for human activity recognition: Overview, advances, and challenges,\" IEEE OJCOMS, 2024.",
        ],
        accent=CHARCOAL, bg=CARD_BG, font_pt=10.8,
    )
    _academic_card(
        s16, 0.45, 4.10, 6.10, 2.82,
        "Grup 2: Federatif Öğrenme ve Dağıtık HAR ([5]–[8])",
        [
            "[5] H. B. McMahan vd., \"Communication-efficient learning of deep networks from decentralized data (FedAvg),\" AISTATS, 2017.",
            "[6] P. Kairouz vd., \"Advances and open problems in federated learning,\" Found. Trends Mach. Learn., 2021.",
            "[7] F. R. Albogamy, \"Federated learning for IoMT-enhanced HAR with hybrid LSTM-GRU networks,\" Sensors, 2025.",
            "[8] D. J. Beutel vd., \"Flower: A friendly federated learning research framework,\" arXiv:2007.14390, 2020.",
        ],
        accent=SLATE, bg=TINT_SLATE, font_pt=10.8,
    )
    _academic_card(
        s16, 6.78, 1.15, 6.10, 5.77,
        "Grup 3: Diferansiyel Gizlilik, Rényi DP ve Opacus ([9]–[13])",
        [
            "[9] M. Abadi vd., \"Deep learning with differential privacy (DP-SGD),\" Proc. ACM SIGSAC CCS, 2016.",
            "[10] I. Mironov, \"Rényi differential privacy,\" Proc. IEEE 30th Comput. Secur. Found. Symp. (CSF), 2017.",
            "[11] H. B. McMahan vd., \"Learning differentially private recurrent language models (User-Level DP-FedAvg),\" Proc. ICLR, 2018.",
            "[12] A. Yousefpour vd., \"Opacus: User-friendly differential privacy library in PyTorch,\" NeurIPS Workshop PriML, 2021.",
            "[13] S. Saha vd., \"A multifaceted survey on privacy preservation of federated learning: Progress, challenges, and opportunities,\" Artif. Intell. Rev., 2024.",
        ],
        accent=BURGUNDY, bg=TINT_BURGUNDY, font_pt=11.4,
    )

    # =========================================================================
    # SLAYT 17: KAYNAKLAR (2/2) — GRUP 4, GRUP 5 ([14]–[20]) VE KAPANIŞ
    # =========================================================================
    s17 = prs.slides.add_slide(blank)
    n17 = "Kaynakçamızın son iki grubu ise uç cihaz INT8 kuantizasyonu temellerini [14]–[16] ve federatif öğrenmede diferansiyel gizlilik ile kuantizasyon kesişimini inceleyen güncel çalışmaları [17]–[20] kapsamaktadır. Dinlediğiniz için çok teşekkür ederim; sorularınız ve katkılarınız varsa memnuniyetle yanıtlamak isterim."
    _set_canvas_and_notes(s17, n17, slide_no=17, total=TOTAL)
    add_guide("Slayt 17 — Kaynaklar (2/2): Gruplar 4–5 ([14]–[20]) ve Kapanış", n17)
    _header(s17, "Kaynaklar (2 / 2) ve Kapanış", "Tematik Gruplarına Göre İncelenen 20 Kaynak: INT8 Kuantizasyon ve DP × Kuantizasyon")

    _academic_card(
        s17, 0.45, 1.18, 5.85, 4.35,
        "Grup 4: Model Kuantizasyonu ve Uç Çıkarım ([14]–[16])",
        [
            "[14] B. Jacob vd., \"Quantization and training of neural networks for efficient integer-arithmetic-only inference,\" Proc. IEEE/CVF CVPR, 2018.",
            "[15] M. Nagel vd., \"A white paper on neural network quantization (PTQ & QAT),\" arXiv:2106.08295, 2021.",
            "[16] A. Gholami vd., \"A survey of quantization methods for efficient neural network inference,\" Low-Power Computer Vision, CRC Press, 2022.",
        ],
        accent=SAGE, bg=TINT_SAGE, font_pt=11.4,
    )
    _academic_card(
        s17, 6.55, 1.18, 6.33, 4.35,
        "Grup 5: FL'de DP ve Kuantizasyon Kesişimi ([17]–[20])",
        [
            "[17] Y. Youn vd., \"Randomized quantization is all you need for differential privacy in federated learning,\" arXiv:2306.11913, 2023.",
            "[18] C. Guo vd., \"Privacy-aware compression for federated learning through numerical mechanism design,\" Proc. ICML, 2023.",
            "[19] B. Hasırcıoğlu ve D. Gündüz, \"Communication efficient private federated learning using dithering,\" Proc. IEEE ICASSP, 2024.",
            "[20] T. Kang vd., \"The effect of quantization in federated learning: A Rényi differential privacy perspective,\" Proc. IEEE MeditCom, 2024.",
        ],
        accent=OCHRE, bg=TINT_OCHRE, font_pt=11.2,
    )

    thanks_box = s17.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.45), Inches(5.78), Inches(12.43), Inches(1.14)
    )
    thanks_box.adjustments[0] = 0.05
    thanks_box.fill.solid()
    thanks_box.fill.fore_color.rgb = CHARCOAL
    thanks_box.line.color.rgb = BURGUNDY
    thanks_box.line.width = Pt(1.5)
    ttf2 = thanks_box.text_frame
    ttf2.vertical_anchor = MSO_ANCHOR.MIDDLE
    tp_end = ttf2.paragraphs[0]
    tp_end.alignment = PP_ALIGN.CENTER
    tp_end.text = "Dinlediğiniz İçin Teşekkür Ederim  —  Sorularınız ve Katkılarınız"
    tp_end.font.name = "Calibri"
    tp_end.font.size = Pt(20)
    tp_end.font.bold = True
    tp_end.font.color.rgb = WHITE

    out_pptx = out_dir / "Seminer_Sunumu_v2.pptx"
    prs.save(str(out_pptx))

    # Konuşma Rehberi (.md & .docx)
    md_lines = [
        "# Seminer Dersi Sunumu (v2) — Slayt Bazlı Konuşma ve Jüri Soru-Cevap Rehberi",
        "",
        "Bu rehber, `v2/docs/Seminer_Rapor_v2.docx` araştırma raporuna göre hazırlanan 17 slaytlık `v2/docs/Seminer_Sunumu_v2.pptx` sunumunu akıcı biçimde sunabilmeniz için hazırlanmıştır.",
        "",
        "---",
        "",
    ]
    for g_title, g_notes in guide_items:
        md_lines.append(f"## {g_title}")
        md_lines.append("")
        md_lines.append(g_notes)
        md_lines.append("")
        md_lines.append("---")
        md_lines.append("")

    md_lines.extend(
        [
            "## Seminer Jürisinin Sorabileceği 4 Temel Araştırma Sorusu ve Kısa Yanıtları",
            "",
            "1. **Literatürdeki mevcut DP + Kuantizasyon çalışmalarından ([17]–[20]) temel farkınız nedir?**  ",
            "   Mevcut kuramsal çalışmalar yalnızca görüntü veri kümelerinde eğitim sırasındaki *uplink haberleşme gradyanlarını* sıkıştırır. Biz ise Rényi muhasebeli Poisson DP-SGD ile eğitilmiş federatif bir **1D-CNN giyilebilir sensör modelinin uç cihaza dağıtım için statik INT8 PTQ** ile sıkıştırılmasını, kalibrasyonun gizlilik garantisine etkisini ve dinamik/statik karmaşıklık yapısını inceledik.",
            "",
            "2. **INT8 aktivasyon kalibrasyonunu neden eğitim kümesi yerine 4 kişilik doğrulama/vekil kümesinde (`val_proxy`) yaptınız?**  ",
            "   Diferansiyel gizliliğin *Son İşleme Bağışıklığı (Post-Processing Immunity)* teoremine göre ek gizlilik maliyeti doğmaması ($\\Delta\\varepsilon = 0$) için kuantizasyon adımının korunan gizli eğitim verisine yeniden erişmemesi gerekir. Ayrık vekil küme kullanarak hem gizlilik açığını sıfırladık hem de doğruluk kaybı yaşanmadığını deneysel olarak kanıtladık.",
            "",
            "3. **DP gürültüsü neden oturma/uzanma gibi statik aktiviteleri hiç bozmazken yürüyüş ve merdiven sınıflarını karıştırıyor?**  ",
            "   Statik duruşlar 128 adım boyunca yönü değişmeyen 0 Hz (DC) yerçekimi vektörüne dayandığı için güçlü ve aynı yönlü gradyan üretir (%85,80 doğru tanıma). Düz yürüme ile merdiven iniş/çıkışını ayıran yüksek frekanslı kısa adım darbeleri ise sıkı DP gürültü tabanının altında kaldığı için dinamik hatanın %97,8'i bu üç yürüyüş sınıfının kendi içinde gerçekleşir.",
            "",
            "4. **Çalışmada uygulanan diferansiyel gizlilik tüm kullanıcıyı mı yoksa pencereleri mi koruyor?**  ",
            "   17 istemcili küçük sensör kümelerinde tüm kullanıcıyı tek birim gizleyen *istemci düzeyi DP* modeli tamamen susturduğu için her istemcinin yerel eğitimindeki bireysel 2,56 saniyelik sensör pencerelerini koruyan *örnek düzeyi Poisson DP-SGD* uygulanmış ve 17 istemcinin tamamında $\\delta = 10^{-4} \\ll 1/n_k$ ile bireysel $\\varepsilon_k$ sınırları doğrulanmıştır.",
            "",
        ]
    )

    out_md = out_dir / "Seminer_Sunumu_v2_Konusma_Rehberi.md"
    out_md.write_text("\n".join(md_lines), encoding="utf-8")

    out_docx = out_dir / "Seminer_Sunumu_v2_Konusma_Rehberi.docx"
    convert_md_to_word_v2(out_md, out_docx)

    return out_pptx, out_docx, out_md


if __name__ == "__main__":
    p_pptx, p_docx, p_md = build_seminar_presentation_v2()
    print(f"[OK v2] Seminer Sunumu (.pptx): {p_pptx}")
    print(f"[OK v2] Seminer Konuşma Rehberi (.docx): {p_docx}")
