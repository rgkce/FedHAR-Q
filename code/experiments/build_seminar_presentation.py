r"""
Seminer Dersi Akademik Sunum Üreticisi (`code/experiments/build_seminar_presentation.py`).

`docs/Seminer_Rapor.docx` raporunun birebir bölüm akışını (`Özet` -> `1. Giriş` ->
`2. İlgili Çalışmalar` -> `3. Materyal ve Yöntem` -> `4. Deneysel Bulgular ve Tartışma` ->
`5. Sonuç, Sınırlılıklar ve Gelecek Çalışmalar` -> `Kaynaklar`) takip eden, üniversite
seminer ortamına uygun sade/akademik renk paletine (LaTeX Beamer Metropolis esinli:
koyu antrasit, akademik bordo, adaçayı yeşili ve sıcak kırık beyaz zemin) sahip,
yazıya boğulmayan ve 4 temel deney grafiğini (`Şekil 1`–`4`) içeren 15 slaytlık
16:9 PowerPoint sunumu (`docs/Seminer_Sunumu.pptx`) üretir.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import List, Sequence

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


def _set_canvas_and_notes(slide, notes: str, add_footer: bool = True, slide_no: int = 1, total: int = 16) -> None:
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

    # Bölüm etiketi (üst küçük başlık)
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
    p_tit.font.size = Pt(20.5)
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
    font_pt: float = 13.5,
) -> None:
    rect = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    rect.adjustments[0] = 0.025
    rect.fill.solid()
    rect.fill.fore_color.rgb = bg
    rect.line.color.rgb = BORDER_LIGHT
    rect.line.width = Pt(1.0)

    # Sol dikey akademik vurgu çizgisi
    left_bar = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(left), Inches(top + 0.06), Inches(0.07), Inches(height - 0.12)
    )
    left_bar.fill.solid()
    left_bar.fill.fore_color.rgb = accent
    left_bar.line.fill.background()

    tb = slide.shapes.add_textbox(
        Inches(left + 0.22), Inches(top + 0.14), Inches(width - 0.36), Inches(height - 0.24)
    )
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    pt = tf.paragraphs[0]
    pt.text = title
    pt.font.name = "Calibri"
    pt.font.size = Pt(font_pt + 1.5)
    pt.font.bold = True
    pt.font.color.rgb = accent
    pt.space_after = Pt(6)

    for b in bullets:
        p = tf.add_paragraph()
        p.text = b if b.startswith(("  ", "→")) else f"•  {b}"
        p.font.name = "Calibri"
        p.font.size = Pt(font_pt)
        p.font.color.rgb = TEXT_MAIN
        p.space_after = Pt(5.5)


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
        Inches(left + 0.12), Inches(top + 0.12), Inches(width - 0.24), Inches(height - 0.2)
    )
    tf = tb.text_frame
    tf.word_wrap = True

    p1 = tf.paragraphs[0]
    p1.alignment = PP_ALIGN.CENTER
    p1.text = value
    p1.font.name = "Calibri"
    p1.font.size = Pt(26)
    p1.font.bold = True
    p1.font.color.rgb = accent
    p1.space_after = Pt(2)

    p2 = tf.add_paragraph()
    p2.alignment = PP_ALIGN.CENTER
    p2.text = title
    p2.font.name = "Calibri"
    p2.font.size = Pt(13.5)
    p2.font.bold = True
    p2.font.color.rgb = CHARCOAL
    p2.space_after = Pt(3)

    p3 = tf.add_paragraph()
    p3.alignment = PP_ALIGN.CENTER
    p3.text = caption
    p3.font.name = "Calibri"
    p3.font.size = Pt(11.5)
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
    hp.font.size = Pt(13)
    hp.font.bold = True
    hp.font.color.rgb = WHITE

    tb = slide.shapes.add_textbox(
        Inches(left + 0.14), Inches(top + 0.50), Inches(width - 0.28), Inches(height - 0.58)
    )
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.CENTER
        p.text = ln
        p.font.name = "Calibri"
        p.font.size = Pt(12.5)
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
    font_pt: float = 11.0,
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
            p.font.size = Pt(font_pt - 0.5)
            p.font.bold = is_hl or (c_i == 0)
            p.font.color.rgb = BURGUNDY if is_hl else TEXT_MAIN


def build_seminar_presentation() -> Path:
    fig_dir = get_path("paper/figures")
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # =========================================================================
    # SLAYT 1: AKADEMİK KAPAK SLAYTI
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    _set_canvas_and_notes(
        s1,
        "Sayın hocalarım ve değerli arkadaşlar, seminer sunumuma hoş geldiniz. Bu çalışmada giyilebilir sensörlerle yürütülen insan aktivite tanıma probleminde federatif öğrenme, örnek düzeyi diferansiyel gizlilik ve statik 8-bit tamsayı kuantizasyonunun birlikte kullanımının doğruluk ve uç cihaz kaynak tüketimi üzerindeki etkilerini inceledik.",
        add_footer=False,
    )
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
    up2.text = "SEMİNER DERSİ AKADEMİK SUNUMU"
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
    mp2.text = "Danışman: [Danışman Unvanı, Adı Soyadı]   |   Anahtar Alanlar: Federatif Öğrenme • Diferansiyel Gizlilik • Uç Yapay Zekâ (INT8)"
    mp2.font.name = "Calibri"
    mp2.font.size = Pt(13.5)
    mp2.font.color.rgb = TEXT_MUTED

    # =========================================================================
    # SLAYT 2: SUNUM AKIŞI VE ÇALIŞMANIN KAPSAMI
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    _set_canvas_and_notes(
        s2,
        "Sunumumuz seminer raporumuzla birebir paralel beş ana bölümden oluşuyor: Önce giyilebilir sensörlerle aktivite tanımada neden mahremiyet ve bellek kısıtlarının aynı anda ortaya çıktığını ele alacağız. Ardından literatürdeki boşluğu, kurduğumuz sıfır sızıntılı deney yöntemini, 21 koşuluk deney sonuçlarımızı ve gelecek önerilerimizi paylaşacağım.",
        slide_no=2,
    )
    _header(s2, "Genel Çerçeve", "Sunum Akışı ve Çalışmanın Kapsamı")

    _academic_card(
        s2, 0.45, 1.20, 6.10, 5.65,
        "Seminer Sunum Planı",
        [
            "1. Giriş ve Problem Tanımı: Sensör tabanlı HAR, merkezi veri toplama riski ve uç donanım kısıtları",
            "2. İlgili Çalışmalar ve Boşluk: HAR, FL, DP-SGD ve INT8 literatürünün kesişimi",
            "3. Materyal ve Yöntem: Sıfır sızıntılı kişi bazlı protokol, ortak 1D-CNN (GroupNorm), Flower FL, Opacus RDP ve Statik INT8",
            "4. Deneysel Bulgular ve Tartışma: E1–E7 matrisi, doğruluk, yakınsama, sınıf duyarlılığı ve bellek/gecikme analizi",
            "5. Sonuç, Sınırlılıklar ve Öneriler: Kapsam sınırları ve gelecek yönelimler",
        ],
        accent=CHARCOAL, bg=CARD_BG, font_pt=13.5,
    )

    _metric_card(s2, 6.85, 1.20, 2.90, 2.68, "30 Kişi", "UCI HAR Ham Sinyal", "9 kanal × 128 adım (50 Hz)\n17 Eğitim / 4 Val / 9 Test", BURGUNDY, TINT_BURGUNDY)
    _metric_card(s2, 9.98, 1.20, 2.90, 2.68, "41.286", "Ortak 1D-CNN Ağ", "GroupNorm tabanlı hafif yapı\nDP ve INT8 ile tam uyumlu", SLATE, TINT_SLATE)
    _metric_card(s2, 6.85, 4.17, 2.90, 2.68, "21 Koşu", "Kontrollü Deney", "7 Koşul (E1–E7) × 3 Tohum\nFlower FL + Opacus RDP", OCHRE, TINT_OCHRE)
    _metric_card(s2, 9.98, 4.17, 2.90, 2.68, "2,80×", "INT8 Sıkıştırma", "167,29 KB → 59,78 KB boyut\n%42,0 tepe bellek tasarrufu", SAGE, TINT_SAGE)

    # =========================================================================
    # SLAYT 3: 1. GİRİŞ — HAR NEDİR VE NEDEN MAHREMİYET SORUNU VAR?
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    _set_canvas_and_notes(
        s3,
        "Giriş bölümümüzde problemi tanımlayalım: Telefon ve akıllı saatlerdeki üç eksenli ivmeölçer ve jiroskop saniyede 50 kez okuma yapar. 2,56 saniyelik her pencere 9 kanallı ve 128 adımlı bir zaman serisidir. Derin ağlar bu pencerelerden 6 temel hareketi yüksek başarıyla tanır. Ancak ham hareket sinyallerini merkezi bir sunucuya göndermek yalnızca aktivite bilgisini değil, kişinin biyometrik yürüyüş imzasını ve günlük mahrem rutinini de açığa çıkarır.",
        slide_no=3,
    )
    _header(s3, "1. Giriş ve Problem Tanımı", "Giyilebilir Sensörlerle Aktivite Tanıma ve Mahremiyet Açmazı")

    flow_s3 = [
        ("Ataletsel Sensörler", ["Beldeki akıllı telefon", "3 eksen İvmeölçer", "3 eksen Jiroskop (50 Hz)"], CHARCOAL, TINT_SLATE),
        ("Kayan Pencereleme", ["2,56 sn zaman kesiti", "%50 örtüşmeli akış", "9 kanal × 128 okuma"], SLATE, TINT_SLATE),
        ("Derin Öznitelik", ["El yapımı özellik yok", "Ham seriden öğrenen", "1D Evrişimli Sinir Ağı"], BURGUNDY, TINT_BURGUNDY),
        ("6 Hareket Sınıfı", ["Yürüme, Merdiven İniş/Çıkış", "Oturma, Ayakta Durma", "Uzanma (Laying)"], SAGE, TINT_SAGE),
    ]
    for i, (h_t, lns, col, b_c) in enumerate(flow_s3):
        bx = 0.45 + i * 3.18
        _step_box(s3, bx, 1.22, 2.82, 2.35, h_t, lns, accent=col, bg=b_c)
        if i < 3:
            _arrow(s3, bx + 2.86, 2.25)

    _academic_card(
        s3, 0.45, 3.88, 6.00, 3.00,
        "Uygulama Alanları",
        [
            "Yaşlı bireylerde düşme tespiti ve uzaktan klinik izleme",
            "Fizik tedavi ve rehabilitasyon süreçlerinin takibi",
            "Gündelik akıllı cihazlarda sürekli aktivite ve sağlık analizi",
        ],
        accent=SAGE, bg=CARD_BG, font_pt=13.5,
    )
    _academic_card(
        s3, 6.78, 3.88, 6.10, 3.00,
        "Merkezi Veri Toplamanın Riski",
        [
            "Yüksek doğruluklu klasik modeller tüm kullanıcı kayıtlarını tek bir merkezi sunucuda toplar [1]–[3].",
            "Sürekli akan hareket verisi adım ritmi, duruş ve yaşam alışkanlığı gibi kişisel izler taşır; merkezileştirme mahremiyet riski üretir [4].",
        ],
        accent=BURGUNDY, bg=TINT_BURGUNDY, font_pt=13.5,
    )

    # =========================================================================
    # SLAYT 4: 1. GİRİŞ — BİRLEŞTİRİLEN 3 TEKNOLOJİ VE ÇALIŞMANIN AMACI
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    _set_canvas_and_notes(
        s4,
        "Bu açmazı aşmak için üç teknolojiyi aynı deney hattında birleştiriyoruz: Federatif öğrenme veriyi cihazda tutar; Diferansiyel Gizlilik sunucuya giden ağırlıklardan bilgi sızmasını matematiksel üst sınır altına alır; Statik INT8 kuantizasyon ise modeli dar bellekli uç cihazlara sığdırır. Temel amacımız bu üçlünün birbirini bozup bozmadığını kontrollü deneylerle ortaya koymaktır.",
        slide_no=4,
    )
    _header(s4, "1. Giriş ve Problem Tanımı", "Üç Tamamlayıcı Bileşen ve Çalışmanın Araştırma Soruları")

    _academic_card(
        s4, 0.45, 1.20, 3.98, 3.85,
        "1) Federatif Öğrenme (FL)",
        [
            "Ham sensör kayıtları kullanıcı telefonundan dışarı çıkmaz.",
            "Her cihaz yerel eğitim yapar; sunucu yalnızca ağırlıkları ortalar (FedAvg) [5].",
        ],
        accent=CHARCOAL, bg=CARD_BG, font_pt=13.0,
    )
    _academic_card(
        s4, 4.68, 1.20, 3.98, 3.85,
        "2) Diferansiyel Gizlilik (DP-SGD)",
        [
            "Paylaşılan ağırlıklardan dahi gradyan/üyelik sızıntısı olabilir [11], [13].",
            "Örnek gradyanları kırpılıp Gauss gürültüsü eklenir; kayıp RDP (ε, δ) ile izlenir [9], [10].",
        ],
        accent=BURGUNDY, bg=TINT_BURGUNDY, font_pt=13.0,
    )
    _academic_card(
        s4, 8.91, 1.20, 3.97, 3.85,
        "3) Statik INT8 Kuantizasyon",
        [
            "Uç cihazların bellek kapasitesi dar olduğu için FP32 modeller ağır kalır.",
            "Ağırlık ve aktivasyonlar eğitim sonrası 8-bit tamsayıya (INT8 PTQ) indirgenir [14], [15].",
        ],
        accent=SAGE, bg=TINT_SAGE, font_pt=13.0,
    )

    _academic_card(
        s4, 0.45, 5.25, 12.43, 1.68,
        "Seminer Çalışmasının Yanıtladığı Üç Araştırma Sorusu",
        [
            "RQ1: Sıkı (ε=3,0) ve ılımlı (ε=8,0) DP bütçeleri genel doğruluğu ve hareket sınıflarını nasıl etkiler?   |   RQ2: INT8 sıkıştırma, DP gürültülü modellerde ek kayıp yaratır mı?   |   RQ3: Doğruluk, boyut, bellek ve gecikme dengesi nasıldır?",
        ],
        accent=OCHRE, bg=TINT_OCHRE, font_pt=13.0,
    )

    # =========================================================================
    # SLAYT 5: 2. İLGİLİ ÇALIŞMALAR VE LİTERATÜRDEKİ BOŞLUK
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    _set_canvas_and_notes(
        s5,
        "Raporumuzun ikinci bölümünde özetlediğimiz 20 akademik kaynak üç ana kümede toplanıyor: HAR odaklı çalışmalar yüksek doğruluk alıyor fakat DP ve INT8 sıkıştırmayı birlikte içermiyor. Kuramsal DP+kuantizasyon makaleleri ise yalnızca görüntü verisinde eğitim sırasındaki haberleşme paketlerini sıkıştırıyor. DP-SGD ile eğitilmiş bir HAR modelinin uç cihaz çıkarımı için statik INT8'e dönüştürülmesi literatürde açık bir boşluktur.",
        slide_no=5,
    )
    _header(s5, "2. İlgili Çalışmalar", "Literatür Özeti ve Araştırma Boşluğunun Konumu")

    t5 = s5.shapes.add_table(5, 5, Inches(0.45), Inches(1.22), Inches(12.43), Inches(3.70))
    _format_table(
        t5.table,
        headers=["Literatür Grubu", "Temsilci Çalışmalar", "Veri / Alan", "DP Garantisi", "Kuantizasyon Odağı"],
        rows=[
            ["Merkezi HAR Modelleri", "Anguita [1], Sarkar [2], Sekaran [3]", "UCI HAR Sensör", "Yok", "Yok (FP32)"],
            ["Federatif HAR", "Aouedi [4], Albogamy [7] (%95,6)", "UCI HAR / IoMT", "Yok (Sadece yerel veri)", "Yok (FP32)"],
            ["DP-SGD & INT8 Temelleri", "Abadi [9], Mironov [10], Jacob [14]", "Görüntü / Kuram", "Ayrı ayrı incelenmiş", "Gürültüsüz ağda INT8"],
            ["FL'de DP + Kuantizasyon", "Youn [17], Guo [18], Kang [20]", "MNIST / CIFAR-10", "Evet (RDP)", "Sadece haberleşme (uplink)"],
        ],
        widths=[2.50, 3.35, 1.95, 2.20, 2.43],
        font_pt=11.5,
    )

    _academic_card(
        s5, 0.45, 5.15, 12.43, 1.75,
        "Tespit Edilen Literatür Boşluğu ve Çalışmamızın Katkısı",
        [
            "Kairouz vd. [6] sürekli DP-SGD Gauss gürültüsü ile ayrık tamsayı yuvarlamasının etkileşimini açık problem olarak tanımlamıştır.",
            "Bu çalışma, ham giyilebilir sensör serileri üzerinde Rényi muhasebeli DP-SGD ile eğitilen federatif bir 1D-CNN ağının uç cihaz çıkarımı için statik INT8'e kuantize edildiğindeki davranışını sıfır veri sızıntılı protokolle sistematik olarak ölçmektedir.",
        ],
        accent=BURGUNDY, bg=TINT_BURGUNDY, font_pt=13.0,
    )

    # =========================================================================
    # SLAYT 6: 3. MATERYAL VE YÖNTEM (3.1) — KİŞİ BAZLI VERİ PROTOKOLÜ
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    _set_canvas_and_notes(
        s6,
        "Materyal ve Yöntem bölümümüzün ilk adımı veri sızıntısını sıfırlamaktır. %50 örtüşen pencereler rastgele bölünürse aynı kişinin yan yana pencereleri hem eğitim hem teste düşer. Bunu engellemek için 30 kişiyi katılımcı düzeyinde ayırdık: 17 eğitim kişisi (17 ayrı Non-IID istemci), 4 doğrulama kişisi ve hiçbir aşamada dokunulmayan 9 test kişisi.",
        slide_no=6,
    )
    _header(s6, "3. Materyal ve Yöntem — 3.1 Veri Protokolü", "UCI HAR Ham Sinyalleri ve Sıfır Sızıntılı Kişi Bazlı Ayrım")

    _metric_card(s6, 0.45, 1.25, 3.95, 2.25, "17 Katılımcı", "Federatif Eğitim Kümesi", "5.879 pencere (9 × 128)\nHer kişi bağımsız 1 istemci (Non-IID)\n(281 – 408 pencere / istemci)", CHARCOAL, TINT_SLATE)
    _metric_card(s6, 4.68, 1.25, 3.95, 2.25, "4 Katılımcı", "Doğrulama (Validation)", "1.473 pencere\nYalnızca en iyi iletişim turunu\n(Val Macro-F1) seçmek için", OCHRE, TINT_OCHRE)
    _metric_card(s6, 8.91, 1.25, 3.97, 2.25, "9 Katılımcı", "Dokunulmamış Test Kümesi", "2.947 pencere\nEğitim, seçim ve kalibrasyona\nkesinlikle kapalı!", SAGE, TINT_SAGE)

    _academic_card(
        s6, 0.45, 3.80, 12.43, 3.10,
        "Metodolojik Güvenilirlik Kuralları (Zero Data Leakage)",
        [
            "Kesişimsiz Katılımcı Kümeleri: Eğitim, doğrulama ve test kişileri tamamen ayrıktır; model aktivite örüntüsünü yeni kişiler üzerinde genellemek zorundadır.",
            "Sızıntısız Z-Skor Normalizasyonu: 9 ham sensör kanalının (gövde ivmesi, jiroskop, toplam ivme) ortalama ve standart sapmaları yalnızca 17 eğitim kişisinden hesaplanmıştır.",
            "Sızıntısız Statik Kalibrasyon: INT8 aktivasyon ölçek aralıkları, test kümesine hiç bakılmadan yalnızca eğitim kümesinden çekilen 1.280 pencere üzerinden gözlemlenmiştir.",
        ],
        accent=BURGUNDY, bg=CARD_BG, font_pt=13.5,
    )

    # =========================================================================
    # SLAYT 7: 3. MATERYAL VE YÖNTEM (3.2) — ORTAK 1D-CNN MİMARİSİ
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    _set_canvas_and_notes(
        s7,
        "Tüm deneylerde mimari farkından doğacak sapmaları önlemek için 41.286 parametreli tek bir hafif 1D-CNN tasarladık. BatchNorm katmanı aynı yığındaki örnekleri karıştırıp DP-SGD garantisini bozduğu için tüm bloklarda örnek-içi GroupNorm(8) kullandık. Son evrişimdeki 4 bölgeli havuzlama ise yürüyüş ve merdiven sınıflarının zamansal fazını koruyor.",
        slide_no=7,
    )
    _header(s7, "3. Materyal ve Yöntem — 3.2 Ağ Mimarisi", "DP ve Kuantizasyon Uyumlu Ortak Hafif 1D-CNN (FedHAR1DCNN)")

    layers = [
        ("Girdi & Kapı", ["9 × 128 Sinyal", "QuantStub()"], SLATE, TINT_SLATE),
        ("Evrişim Bloğu 1", ["Conv1d(9→32, k=5)", "GroupNorm(8, 32)", "ReLU + MaxPool(2)"], CHARCOAL, CARD_BG),
        ("Evrişim Bloğu 2", ["Conv1d(32→64, k=5)", "GroupNorm(8, 64)", "ReLU + MaxPool(2)"], CHARCOAL, CARD_BG),
        ("Evrişim Bloğu 3", ["Conv1d(64→64, k=3)", "GroupNorm(8, 64)", "AdaptiveAvgPool(4)"], BURGUNDY, TINT_BURGUNDY),
        ("Sınıflandırıcı", ["Linear(256→64→6)", "Dropout(0,2)", "DeQuantStub()"], SAGE, TINT_SAGE),
    ]
    for i, (lt, llns, col, b_c) in enumerate(layers):
        bx = 0.42 + i * 2.55
        _step_box(s7, bx, 1.22, 2.25, 2.15, lt, llns, accent=col, bg=b_c)
        if i < 4:
            _arrow(s7, bx + 2.28, 2.16, 0.24, 0.26)

    _academic_card(
        s7, 0.42, 3.70, 4.00, 3.20,
        "Örnek-İçi GroupNorm(8)",
        [
            "BatchNorm yığın içi örnekleri karıştırarak tekil örnek gradyan hesabını bozar [12].",
            "GroupNorm her pencereyi kendi içinde normalize ederek hem DP hem gürültüsüz koşulda ortak yapı sağlar.",
        ],
        accent=BURGUNDY, bg=TINT_BURGUNDY, font_pt=12.8,
    )
    _academic_card(
        s7, 4.66, 3.70, 4.00, 3.20,
        "41.286 Parametre Kompaktlığı",
        [
            "DP-SGD gürültüsünün beklenen kare normu parametre boyutuyla büyür [9].",
            "Kompakt yapı (167,29 KB FP32) hem uç belleğe sığar hem de gürültü altında kararlı yakınsar.",
        ],
        accent=CHARCOAL, bg=CARD_BG, font_pt=12.8,
    )
    _academic_card(
        s7, 8.90, 3.70, 4.00, 3.20,
        "Zamansal Faz Korunumu",
        [
            "Zaman eksenini tek skalere indirmek yerine 4 alt bölgeye (64×4 = 256) özetler.",
            "Düz yürüme ile merdiven çıkma/inme arasındaki adım fazını korur.",
        ],
        accent=SAGE, bg=TINT_SAGE, font_pt=12.8,
    )

    # =========================================================================
    # SLAYT 8: 3. MATERYAL VE YÖNTEM (3.2) — FL, DP-SGD/RDP VE INT8 AKIŞI
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    _set_canvas_and_notes(
        s8,
        "Eğitim ve sıkıştırma boru hattımız dört adımda işliyor: Flower üzerinde 17 istemci 30 tur boyunca FedAvg ile eğitiliyor. Gizlilik açık olduğunda Opacus her pencerenin gradyanını C=2,0 eşiğinde kırpıp Gauss gürültüsü ekliyor ve bütçeyi δ=10⁻⁴ altında RDPAccountant ile izliyor. Eğitim bitince model kanal bazlı simetrik ağırlık ve asimetrik aktivasyon şemasıyla statik INT8'e çevriliyor; son işleme bağışıklığı sayesinde bu dönüşüm ek gizlilik bütçesi harcamıyor.",
        slide_no=8,
    )
    _header(s8, "3. Materyal ve Yöntem — 3.2 Eğitim ve Sıkıştırma", "Federatif DP-SGD, Rényi Muhasebesi ve Statik INT8 Kuantizasyon")

    pipe = [
        ("1. Federatif Eğitim", ["Flower (FedAvg) [8]", "K = 17 İstemci", "R = 30 Tur, E = 2 Epoch"], CHARCOAL, CARD_BG),
        ("2. Örnek Düzeyi DP", ["Opacus DP-SGD [12]", "Kırpma eşiği: C = 2,0", "Kalibre Gauss gürültüsü"], BURGUNDY, TINT_BURGUNDY),
        ("3. Rényi Muhasebesi", ["RDPAccountant (δ = 10⁻⁴)", "Sıkı: ε₁ = 3,0 (σ = 4,39)", "Ilımlı: ε₂ = 8,0 (σ = 2,03)"], OCHRE, TINT_OCHRE),
        ("4. Statik INT8 PTQ", ["Simetrik ağırlık (qint8)", "Asimetrik aktiv. (quint8)", "Ek ε maliyeti = 0!"], SAGE, TINT_SAGE),
    ]
    for i, (pt, plns, col, b_c) in enumerate(pipe):
        bx = 0.45 + i * 3.18
        _step_box(s8, bx, 1.25, 2.84, 2.55, pt, plns, accent=col, bg=b_c)
        if i < 3:
            _arrow(s8, bx + 2.88, 2.38)

    _academic_card(
        s8, 0.45, 4.10, 6.05, 2.80,
        "Gizlilik Kapsamı: Neden Örnek Düzeyi DP-SGD?",
        [
            "İstemci düzeyi (user-level) DP yüzlerce/binlerce katılımcı gerektirir; 17 istemcili küçük sensör kümelerinde sinyali tamamen bastırır [11].",
            "Bu nedenle her istemcinin yerel pencerelerini koruyan örnek düzeyi DP-SGD uygulanmış ve kapsam sınırı açıkça tanımlanmıştır.",
        ],
        accent=CHARCOAL, bg=CARD_BG, font_pt=13.0,
    )
    _academic_card(
        s8, 6.80, 4.10, 6.08, 2.80,
        "Son İşleme Bağışıklığı (Post-Processing Immunity)",
        [
            "(ε, δ)-DP garantisiyle eğitilmiş FP32 küresel ağırlıklara gizli veriye yeniden başvurmadan deterministik INT8 dönüşümü uygulamak gizlilik sınırını zayıflatmaz [10], [20].",
        ],
        accent=SAGE, bg=TINT_SAGE, font_pt=13.0,
    )

    # =========================================================================
    # SLAYT 9: 4. DENEYSEL BULGULAR — TABLO 1 (E1–E7 ÖZET TABLOSU)
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    _set_canvas_and_notes(
        s9,
        "Seminer raporumuzdaki Tablo 1'de yedi deney koşulunun 3 farklı rastgele tohum (42, 123, 999 — toplam 21 koşu) üzerinden elde edilen ortalama ve standart sapma sonuçlarını görüyoruz. E3 ve E7 satırları uç cihaz dağıtımı için öne çıkan iki temel INT8 çalışma noktamızdır.",
        slide_no=9,
    )
    _header(s9, "4. Deneysel Bulgular ve Tartışma", "Tablo 1: E1–E7 Deney Matrisi Sonuçları (9 Test Kişisi, 3 Tohum Ort. ± Std)")

    t9 = s9.shapes.add_table(8, 10, Inches(0.38), Inches(1.18), Inches(12.57), Inches(4.35))
    _format_table(
        t9.table,
        headers=[
            "Kod", "Eğitim ve Gizlilik Koşulu", "Harcanan ε", "σ", "Temsil",
            "Accuracy (%)", "Macro-F1 (%)", "Boyut (KB)", "Bellek (KB)", "Gecikme (ms)"
        ],
        rows=[
            ["E1", "Merkezi Üst Sınır (DP Yok)", "∞", "—", "FP32", "93,67 ± 0,65", "93,62 ± 0,69", "167,29", "327,64", "0,287 ± 0,063"],
            ["E2", "Federatif FedAvg (DP Yok)", "∞", "—", "FP32", "90,02 ± 0,74", "90,10 ± 0,76", "167,29", "327,64", "0,299 ± 0,040"],
            ["E3", "Federatif FedAvg (DP Yok)", "∞", "—", "INT8", "89,97 ± 0,79", "90,05 ± 0,81", "59,78", "189,95", "1,348 ± 0,101"],
            ["E4", "Federatif + Sıkı DP (ε₁=3,0)", "3,00", "4,39", "FP32", "70,92 ± 7,55", "68,91 ± 8,62", "167,29", "327,64", "0,304 ± 0,059"],
            ["E5", "Federatif + Sıkı DP (ε₁=3,0)", "3,00", "4,39", "INT8", "70,41 ± 7,23", "68,19 ± 8,26", "59,78", "189,95", "1,346 ± 0,144"],
            ["E6", "Federatif + Ilımlı DP (ε₂=8,0)", "7,99", "2,03", "FP32", "81,23 ± 3,22", "80,91 ± 3,24", "167,29", "327,64", "0,293 ± 0,043"],
            ["E7", "Federatif + Ilımlı DP (ε₂=8,0)", "7,99", "2,03", "INT8", "81,34 ± 2,99", "81,05 ± 2,99", "59,78", "189,95", "1,292 ± 0,184"],
        ],
        widths=[0.65, 2.72, 1.02, 0.72, 0.85, 1.48, 1.48, 1.12, 1.15, 1.38],
        font_pt=11.0,
        hl_rows=(2, 6),
    )

    _academic_card(
        s9, 0.38, 5.70, 12.57, 1.25,
        "Deneysel Kurulum Notu",
        [
            "Adil gecikme ve bellek karşılaştırması için tüm koşullar aynı CPU üzerinde 3 rastgele tohumla ({42, 123, 999}) koşturulmuştur. 30 turluk federatif eğitimde toplam parametre iletişim trafiği 160,64 MB (tur başına 5,35 MB) olarak gerçekleşmiştir.",
        ],
        accent=CHARCOAL, bg=CARD_BG, font_pt=12.5,
    )

    # =========================================================================
    # SLAYT 10: ŞEKİL 1 — GENEL SINIFLANDIRMA BAŞARIMI KARŞILAŞTIRMASI
    # =========================================================================
    s10 = prs.slides.add_slide(blank)
    _set_canvas_and_notes(
        s10,
        "İlk deney grafiğimizde E1–E7 koşullarının Test Accuracy ve Macro-F1 dağılımlarını görüyoruz. Veriyi hiç merkezileştirmeden 17 istemcide eğitilen E2 modeli %90,02 doğrulukla merkezi üst sınıra (%93,67) çok yaklaşıyor; aradaki 3,65 puanlık fark yalnızca kullanıcıların bel kemeri eğim açısına duyarlı olan oturma ve ayakta durma duruşlarından kaynaklanıyor.",
        slide_no=10,
    )
    _header(s10, "4. Deneysel Bulgular — Genel Başarım", "Merkezi, Federatif ve Gizlilikli Modellerin Karşılaştırması")

    _place_figure(s10, fig_dir / "fig1_accuracy_f1_comparison.png", 0.38, 1.12, 8.20, 5.75)

    _academic_card(
        s10, 8.75, 1.18, 4.15, 5.68,
        "Temel Çıkarımlar",
        [
            "Merkezi vs. Federatif (E1 vs E2): Ham veriyi merkezileştirmeden %90,02 ± 0,74 doğruluk korunmuştur.",
            "3,65 Puanlık Farkın Kaynağı: Dinamik yürüyüşte FL merkezi modelle özdeştir (%97,97); fark yalnızca bireysel kemer açısına duyarlı Oturma ve Ayakta Durma sınıflarındadır.",
            "Düşük Varyans: Temel modellerde standart sapmanın <%0,8 kalması GroupNorm mimarisinin kararlılığını doğrular.",
            "FP32 – INT8 Eşliği: Her çiftte (E2-E3, E4-E5, E6-E7) tam ve nicemlenmiş modeller baş başadır.",
        ],
        accent=BURGUNDY, bg=CARD_BG, font_pt=12.8,
    )

    # =========================================================================
    # SLAYT 11: ŞEKİL 2 — YAKINSAMA VE RÉNYI DP BÜTÇE ARTIŞI (RQ1)
    # =========================================================================
    s11 = prs.slides.add_slide(blank)
    _set_canvas_and_notes(
        s11,
        "Birinci araştırma sorumuz kapsamında 30 iletişim turu boyunca doğrulama yakınsama eğrilerini ve harcanan kümülatif gizlilik bütçesini inceledik. Ilımlı gizlilikte (ε=8,0) model gürültülü gradyanlara rağmen 20. turdan itibaren %85–90 doğrulama bandına yerleşiyor. Sağ panelde ise RDPAccountant kalibrasyonumuzun tam 30. turda hedef bütçelere sıfır aşımla oturduğu görülüyor.",
        slide_no=11,
    )
    _header(s11, "4. Deneysel Bulgular — RQ1 Analizi", "Federatif Yakınsama Eğrileri ve Rényi DP Bütçe Harcaması")

    _place_figure(s11, fig_dir / "fig2_convergence_and_epsilon_curves.png", 0.45, 1.08, 12.43, 4.25)

    _academic_card(
        s11, 0.45, 5.45, 6.05, 1.52,
        "(a) Gürültü Altında Yakınsama",
        [
            "Gürültüsüz E2 ilk 5 turda yakınsarken; ılımlı DP (E6, σ=2,03) kademeli öğrenmeyle %81,23 test doğruluğuna ulaşır. Sıkı DP'de (E4, σ=4,39) varyans genişler (%70,92).",
        ],
        accent=CHARCOAL, bg=CARD_BG, font_pt=12.5,
    )
    _academic_card(
        s11, 6.80, 5.45, 6.08, 1.52,
        "(b) Alt-Doğrusal (Sub-Linear) RDP Bütçesi",
        [
            "Adım bazlı Rényi DP kalibrasyonu sayesinde kümülatif ε alt-doğrusal artmış ve 30. turda hedef eşiklere (ε₁=3,00 ve ε₂=7,99) tam isabetle ulaşmıştır.",
        ],
        accent=BURGUNDY, bg=TINT_BURGUNDY, font_pt=12.5,
    )

    # =========================================================================
    # SLAYT 12: ŞEKİL 3 — DP × INT8 KUANTİZASYON ETKİLEŞİMİ (RQ2)
    # =========================================================================
    s12 = prs.slides.add_slide(blank)
    _set_canvas_and_notes(
        s12,
        "Çalışmamızın en kritik bulgusu ikinci araştırma sorusuna yanıt veren bu etkileşim grafiğidir. Kuramsal endişenin aksine DP-SGD gürültüsü ile INT8 yuvarlama hatası üst üste binip modeli bozmamıştır; düz FP32 çizgisi ile kesikli INT8 çizgisi tüm gizlilik seviyelerinde üst üste çakışmaktadır. Hatta ε=8,0 koşulunda 8-bit ızgaraya yuvarlama işlemi küçük ağırlık gürültülerini sönümleyerek doğruluğu %81,23'ten %81,34'e hafifçe taşımıştır.",
        slide_no=12,
    )
    _header(s12, "4. Deneysel Bulgular — RQ2 Ana Bulgu", "Diferansiyel Gizlilik ve Statik INT8 Kuantizasyon Etkileşimi")

    _place_figure(s12, fig_dir / "fig3_dp_quantization_interaction.png", 0.45, 1.08, 12.43, 4.25)

    _academic_card(
        s12, 0.45, 5.45, 6.05, 1.52,
        "Yıkıcı Hata Birikimi Oluşmamıştır",
        [
            "Tüm gizlilik rejimlerinde FP32 → INT8 dönüşümü ±%0,55 bandında kalmıştır (E2→E3: -0,05 puan; E4→E5: -0,51 puan; E6→E7: +0,11 puan).",
        ],
        accent=BURGUNDY, bg=TINT_BURGUNDY, font_pt=12.5,
    )
    _academic_card(
        s12, 6.80, 5.45, 6.08, 1.52,
        "Hafif Düzenlileştirici (Denoising) Etki",
        [
            "Kanal bazlı simetrik INT8 ızgarasına yuvarlama, DP-SGD'nin ağırlıklarda bıraktığı ufak Gauss titreşimlerini törpüleyerek varyansı ±3,22'den ±2,99'a düşürmüştür.",
        ],
        accent=SAGE, bg=TINT_SAGE, font_pt=12.5,
    )

    # =========================================================================
    # SLAYT 13: ŞEKİL 4 — KAYNAK VERİMLİLİĞİ VE SINIF BAZLI ANALİZ (RQ3)
    # =========================================================================
    s13 = prs.slides.add_slide(blank)
    _set_canvas_and_notes(
        s13,
        "Dördüncü grafiğimiz hem boyut-doğruluk ödünleşimini hem de altı aktivite sınıfının gürültü karşısındaki davranışını gösteriyor. Sabit yerçekimi yönüne dayanan statik duruşlar (uzanma, ayakta durma, oturma) en sıkı gizlilikte bile bozulmazken; ince adım fazlarına dayanan üç yürüyüş sınıfı ε=3,0'da karışıp ε=8,0'da yeniden %72–82 bandına toparlanıyor. Ayrıca GroupNorm katmanlarının evrişime katlanamamasından doğan ~1,3 ms CPU gecikmesi, 1.280 ms'lik gerçek zamanlı pencere adımının yalnızca binde biridir.",
        slide_no=13,
    )
    _header(s13, "4. Deneysel Bulgular — RQ3 ve Sınıf Analizi", "Kaynak Tüketimi, Sınıf Duyarlılığı ve GroupNorm Gecikme Bulgusu")

    _place_figure(s13, fig_dir / "fig4_size_tradeoff_and_per_class_f1.png", 0.38, 1.12, 8.20, 5.75)

    _academic_card(
        s13, 8.75, 1.18, 4.15, 2.75,
        "Frekans-Seçici Sınıf Duyarlılığı",
        [
            "Statik Duruşlar (Uzanma %97,6, Ayakta %80,4): Sabit yerçekimi vektörü güçlü gradyan ürettiği için ε=3,0'da bile korunur.",
            "Dinamik Yürüyüşler: İnce adım fazları ε=3,0'da maskelenir; ε=8,0'da (%72–82) toparlanır.",
        ],
        accent=BURGUNDY, bg=TINT_BURGUNDY, font_pt=12.3,
    )
    _academic_card(
        s13, 8.75, 4.10, 4.15, 2.76,
        "Boyut, Bellek ve GroupNorm Hızı",
        [
            "2,80× Küçülme (59,78 KB) ve %42 daha az tepe bellek (189,95 KB).",
            "GroupNorm evrişime katlanamadığı için CPU gecikmesi ~1,32 ms olur; ancak 1.280 ms gerçek zamanlı bütçenin yalnızca %0,1'idir.",
        ],
        accent=SAGE, bg=TINT_SAGE, font_pt=12.3,
    )

    # =========================================================================
    # SLAYT 14: 5. SONUÇ, SINIRLILIKLAR VE GELECEK ÇALIŞMALAR
    # =========================================================================
    s14 = prs.slides.add_slide(blank)
    _set_canvas_and_notes(
        s14,
        "Sonuç olarak seminer çalışmamız, ılımlı diferansiyel gizlilik (ε=8,0) ile statik INT8 kuantizasyonun birbirini bozmadan tamamladığını ve E7 konfigürasyonunun uç cihazlar için çok dengeli bir çalışma noktası sunduğunu göstermiştir. Bilimsel şeffaflık adına gizlilik kapsamımızın örnek düzeyi DP-SGD olduğunu ve enerji iddiasında bulunmadığımızı vurguluyor; gelecek çalışmada gömülü ARM donanımlarda gerçek güç ölçümü ve QAT+DP ortak eğitimini planlıyoruz.",
        slide_no=14,
    )
    _header(s14, "5. Sonuç ve Değerlendirme", "Temel Çıkarımlar, Kapsam Sınırları ve Gelecek Çalışmalar")

    _academic_card(
        s14, 0.45, 1.22, 3.98, 5.65,
        "Temel Bilimsel Sonuçlar",
        [
            "Gizliliksiz FL (%90,02), ham veriyi paylaşmadan merkezi modele (%93,67) yaklaşmıştır.",
            "Ilımlı DP bütçesi (ε=8,0, %81,23) dinamik yürüyüş sınıflarını koruyan pratik eşiktir.",
            "Statik INT8 sıkıştırma, DP gürültülü modellerde kayıp yaratmamış (E7: %81,34), ek ε harcamadan boyutu 2,80× ve belleği %42 azaltmıştır.",
        ],
        accent=SAGE, bg=TINT_SAGE, font_pt=13.0,
    )
    _academic_card(
        s14, 4.68, 1.22, 3.98, 5.65,
        "Kapsam ve Sınırlılıklar",
        [
            "Örnek Düzeyi DP: Koruma tekil sensör pencereleri düzeyindedir; istemci düzeyi DP yüzlerce katılımcı gerektirir.",
            "Kuramsal Sınır: Raporlanan (ε, δ) değerleri üst sınırdır; ampirik üyelik çıkarımı saldırısı (MIA) koşulmamıştır.",
            "CPU Simülasyonu: Fiziksel güç ölçer bağlanmadığından batarya/mJ iddiasında bulunulmamıştır.",
        ],
        accent=BURGUNDY, bg=TINT_BURGUNDY, font_pt=13.0,
    )
    _academic_card(
        s14, 8.91, 1.22, 3.97, 5.65,
        "Gelecek Çalışma Önerileri",
        [
            "Gömülü ARM (Raspberry Pi / Cortex-M) üzerinde fiziksel güç ölçerle mJ/çıkarım enerji analizi yapılması.",
            "Sıkı gizlilik (ε ≤ 3,0) kaybını azaltmak için QAT ile DP-SGD'nin birlikte tasarlanması.",
            "Çok kullanıcılı veri kümelerinde istemci düzeyi DP ve LiRA MIA saldırı testlerinin yürütülmesi.",
        ],
        accent=CHARCOAL, bg=CARD_BG, font_pt=13.0,
    )

    # =========================================================================
    # SLAYT 15: KAYNAKLAR (1/2) — GRUP 1, GRUP 2 VE GRUP 3 ([1]–[13])
    # =========================================================================
    s15 = prs.slides.add_slide(blank)
    _set_canvas_and_notes(
        s15,
        "Çalışmamızda yararlandığımız 20 akademik kaynağın tamamını beş tematik grup altında sınıflandırdık. İlk üç grubumuz sensör tabanlı HAR ve UCI HAR kıyaslamalarını [1]–[4], federatif öğrenme ve Flower altyapısını [5]–[8] ve derin ağlarda DP-SGD, Rényi DP ile Opacus literatürünü [9]–[13] kapsamaktadır.",
        slide_no=15,
    )
    _header(s15, "Kaynaklar (1 / 2)", "Tematik Gruplarına Göre Kaynakça: HAR, Federatif Öğrenme ve Diferansiyel Gizlilik")

    _academic_card(
        s15, 0.45, 1.15, 6.10, 2.78,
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
        s15, 0.45, 4.10, 6.10, 2.82,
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
        s15, 6.78, 1.15, 6.10, 5.77,
        "Grup 3: Diferansiyel Gizlilik, Rényi DP ve Opacus ([9]–[13])",
        [
            "[9] M. Abadi vd., \"Deep learning with differential privacy (DP-SGD),\" Proc. ACM SIGSAC CCS, 2016.",
            "[10] I. Mironov, \"Rényi differential privacy,\" Proc. IEEE 30th Comput. Secur. Found. Symp. (CSF), 2017.",
            "[11] H. B. McMahan vd., \"Learning differentially private recurrent language models (User-Level DP-FedAvg),\" Proc. ICLR, 2018.",
            "[12] A. Yousefpour vd., \"Opacus: User-friendly differential privacy library in PyTorch,\" NeurIPS Workshop PriML, 2021.",
            "[13] S. Saha vd., \"A multifaceted survey on privacy preservation of federated learning: Progress, challenges, and opportunities,\" Artif. Intell. Rev., 2024.",
        ],
        accent=BURGUNDY, bg=TINT_BURGUNDY, font_pt=11.5,
    )

    # =========================================================================
    # SLAYT 16: KAYNAKLAR (2/2) — GRUP 4, GRUP 5 ([14]–[20]) VE KAPANIŞ
    # =========================================================================
    s16 = prs.slides.add_slide(blank)
    _set_canvas_and_notes(
        s16,
        "Kaynakçamızın son iki grubu ise uç cihaz çıkarımı için INT8 model kuantizasyonu temellerini [14]–[16] ve federatif öğrenmede diferansiyel gizlilik ile kuantizasyon kesişimini inceleyen güncel çalışmaları [17]–[20] içermektedir. Dinlediğiniz için çok teşekkür ederim; sorularınız ve katkılarınız varsa memnuniyetle yanıtlamak isterim.",
        slide_no=16,
    )
    _header(s16, "Kaynaklar (2 / 2) ve Kapanış", "Tematik Gruplarına Göre Kaynakça: INT8 Kuantizasyon ve DP × Kuantizasyon Kesişimi")

    _academic_card(
        s16, 0.45, 1.18, 5.85, 4.35,
        "Grup 4: Model Kuantizasyonu ve Uç Çıkarım ([14]–[16])",
        [
            "[14] B. Jacob vd., \"Quantization and training of neural networks for efficient integer-arithmetic-only inference,\" Proc. IEEE/CVF CVPR, 2018.",
            "[15] M. Nagel vd., \"A white paper on neural network quantization (PTQ & QAT),\" arXiv:2106.08295, 2021.",
            "[16] A. Gholami vd., \"A survey of quantization methods for efficient neural network inference,\" Low-Power Computer Vision, CRC Press, 2022.",
        ],
        accent=SAGE, bg=TINT_SAGE, font_pt=11.5,
    )
    _academic_card(
        s16, 6.55, 1.18, 6.33, 4.35,
        "Grup 5: FL'de DP ve Kuantizasyon Kesişimi ([17]–[20])",
        [
            "[17] Y. Youn vd., \"Randomized quantization is all you need for differential privacy in federated learning,\" arXiv:2306.11913, 2023.",
            "[18] C. Guo vd., \"Privacy-aware compression for federated learning through numerical mechanism design,\" Proc. ICML, 2023.",
            "[19] B. Hasırcıoğlu ve D. Gündüz, \"Communication efficient private federated learning using dithering,\" Proc. IEEE ICASSP, 2024.",
            "[20] T. Kang vd., \"The effect of quantization in federated learning: A Rényi differential privacy perspective,\" Proc. IEEE MeditCom, 2024.",
        ],
        accent=OCHRE, bg=TINT_OCHRE, font_pt=11.3,
    )

    thanks_box = s16.shapes.add_shape(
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

    out_pptx = get_path("docs/Seminer_Sunumu.pptx")
    prs.save(out_pptx)
    return out_pptx


if __name__ == "__main__":
    out = build_seminar_presentation()
    print(f"[OK] Seminer Sunumu Oluşturuldu: {out}")
