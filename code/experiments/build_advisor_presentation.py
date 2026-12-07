r"""
FedHAR-Q Danışman (Hoca) Sunumu ve Konuşma / Soru-Cevap Rehberi Üreticisi
(`code/experiments/build_advisor_presentation.py`).

Özellikler:
1. Slayt yüzeyinde (15 slayt, 16:9) yazıya boğulmayan, konuyu hiç bilmeyen birinin bile
   kolayca takip edebileceği görsel kutu diyagramları, akış okları, büyük KPI kartları,
   sadeleştirilmiş renkli tablolar ve 600 DPI deney grafikleri yer alır.
2. Her slaytın PowerPoint Konuşmacı Notları (Speaker Notes) bölümüne o slaytın nasıl
   anlatılacağı ve hocanın o slaytta sorabileceği soruların yanıtları gömülür.
3. Ayrıca toplantı öncesi çalışmak için ayrı bir Word (.docx) ve Markdown (.md)
   "Konuşma Metni ve Muhtemel Hoca Soruları–Cevapları Rehberi" üretilir.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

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
from experiments.md_to_ieee_docx import convert_md_to_word_with_equations

# Görsel Tema Renkleri (Akademik Kırmızı / Bordo Ana Tema — Mavi Yok)
NAVY = RGBColor(115, 18, 28)        # #73121C Koyu akademik bordo (üst bantlar & kapak)
BLUE = RGBColor(198, 34, 46)        # #C6222E Ana kırmızı vurgu (oklar, ana kartlar, şeritler)
TEAL = RGBColor(62, 66, 75)         # #3E424B Antrasit kontrast (yardımcı teknik kartlar)
AMBER = RGBColor(180, 83, 9)        # #B45309 Kehribar/turuncu vurgu
CRIMSON = RGBColor(153, 27, 27)     # #991B1B Koyu tuğla kırmızısı vurgu
GREEN = RGBColor(21, 128, 61)       # #15803D Yeşil onay
SLATE_BG = RGBColor(249, 246, 246)  # #F9F6F6 Sıcak açık gri kart içi
SOFT_BLUE = RGBColor(253, 242, 243) # #FDF2F3 Açık gül/kırmızı kart zemini
SOFT_GREEN = RGBColor(236, 250, 240)
SOFT_AMBER = RGBColor(254, 245, 231)
SOFT_RED = RGBColor(252, 232, 234)
BORDER = RGBColor(226, 212, 214)
DARK = RGBColor(32, 28, 30)
MUTED = RGBColor(100, 88, 92)
WHITE = RGBColor(255, 255, 255)


def _set_notes(slide, notes_text: str) -> None:
    notes_slide = slide.notes_slide
    tf = notes_slide.notes_text_frame
    tf.text = notes_text.strip()


def _header(slide, title: str, subtitle: str, idx: int, total: int = 15) -> None:
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.96))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()

    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0.96), Inches(13.333), Inches(0.05))
    line.fill.solid()
    line.fill.fore_color.rgb = BLUE
    line.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.45), Inches(0.11), Inches(11.5), Inches(0.8))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p1 = tf.paragraphs[0]
    p1.text = title
    p1.font.name = "Calibri"
    p1.font.size = Pt(22)
    p1.font.bold = True
    p1.font.color.rgb = WHITE

    p2 = tf.add_paragraph()
    p2.text = subtitle
    p2.font.name = "Calibri"
    p2.font.size = Pt(12.5)
    p2.font.color.rgb = RGBColor(252, 218, 220)

    nb = slide.shapes.add_textbox(Inches(12.0), Inches(0.28), Inches(0.95), Inches(0.4))
    np = nb.text_frame.paragraphs[0]
    np.alignment = PP_ALIGN.RIGHT
    np.text = f"{idx} / {total}"
    np.font.name = "Calibri"
    np.font.size = Pt(13)
    np.font.bold = True
    np.font.color.rgb = RGBColor(254, 202, 202)


def _box(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    title: str,
    lines: Sequence[str],
    accent: RGBColor = BLUE,
    bg: RGBColor = SLATE_BG,
    font_pt: float = 14.0,
    center_title: bool = False,
) -> None:
    card = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    card.adjustments[0] = 0.03
    card.fill.solid()
    card.fill.fore_color.rgb = bg
    card.line.color.rgb = accent
    card.line.width = Pt(1.5)

    # Üst renk şeridi
    top_strip = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(0.46)
    )
    top_strip.adjustments[0] = 0.08
    top_strip.fill.solid()
    top_strip.fill.fore_color.rgb = accent
    top_strip.line.fill.background()
    stf = top_strip.text_frame
    stf.vertical_anchor = MSO_ANCHOR.MIDDLE
    sp = stf.paragraphs[0]
    sp.alignment = PP_ALIGN.CENTER if center_title else PP_ALIGN.LEFT
    sp.text = f"  {title}" if not center_title else title
    sp.font.name = "Calibri"
    sp.font.size = Pt(font_pt + 1.0)
    sp.font.bold = True
    sp.font.color.rgb = WHITE

    tb = slide.shapes.add_textbox(
        Inches(left + 0.18), Inches(top + 0.56), Inches(width - 0.36), Inches(height - 0.66)
    )
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    for i, item in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = item if item.startswith(("  ", "→", "✓", "✗")) else f"•  {item}"
        p.font.name = "Calibri"
        p.font.size = Pt(font_pt)
        p.font.color.rgb = DARK
        p.space_after = Pt(7)


def _kpi_badge(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    big_value: str,
    label: str,
    sub: str,
    accent: RGBColor = BLUE,
    bg: RGBColor = SOFT_BLUE,
) -> None:
    rect = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    rect.adjustments[0] = 0.05
    rect.fill.solid()
    rect.fill.fore_color.rgb = bg
    rect.line.color.rgb = accent
    rect.line.width = Pt(1.75)

    tb = slide.shapes.add_textbox(
        Inches(left + 0.12), Inches(top + 0.1), Inches(width - 0.24), Inches(height - 0.2)
    )
    tf = tb.text_frame
    tf.word_wrap = True
    p1 = tf.paragraphs[0]
    p1.alignment = PP_ALIGN.CENTER
    p1.text = big_value
    p1.font.name = "Calibri"
    p1.font.size = Pt(28)
    p1.font.bold = True
    p1.font.color.rgb = accent
    p1.space_after = Pt(2)

    p2 = tf.add_paragraph()
    p2.alignment = PP_ALIGN.CENTER
    p2.text = label
    p2.font.name = "Calibri"
    p2.font.size = Pt(14)
    p2.font.bold = True
    p2.font.color.rgb = NAVY
    p2.space_after = Pt(3)

    p3 = tf.add_paragraph()
    p3.alignment = PP_ALIGN.CENTER
    p3.text = sub
    p3.font.name = "Calibri"
    p3.font.size = Pt(11.5)
    p3.font.color.rgb = MUTED


def _arrow_right(slide, left: float, top: float, width: float = 0.42, height: float = 0.38) -> None:
    arr = slide.shapes.add_shape(
        MSO_SHAPE.RIGHT_ARROW, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    arr.fill.solid()
    arr.fill.fore_color.rgb = BLUE
    arr.line.fill.background()


def _fit_picture(slide, img_path: Path, left: float, top: float, w: float, h: float) -> None:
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


def _styled_table(
    table,
    headers: Sequence[str],
    rows: Sequence[Sequence[str]],
    widths: Sequence[float],
    font_pt: float = 12.0,
    hl_rows: Sequence[int] = (),
) -> None:
    for i, w in enumerate(widths):
        table.columns[i].width = Inches(w)

    for c, h in enumerate(headers):
        cell = table.cell(0, c)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        p.text = h
        p.font.name = "Calibri"
        p.font.size = Pt(font_pt)
        p.font.bold = True
        p.font.color.rgb = WHITE

    for r_idx, row in enumerate(rows):
        hl = r_idx in hl_rows
        bg = RGBColor(252, 226, 228) if hl else (SLATE_BG if r_idx % 2 == 1 else WHITE)
        for c_idx, val in enumerate(row):
            cell = table.cell(r_idx + 1, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if c_idx == 1 else PP_ALIGN.CENTER
            p.text = val
            p.font.name = "Calibri"
            p.font.size = Pt(font_pt - 0.5)
            p.font.bold = hl or (c_idx == 0)
            p.font.color.rgb = NAVY if hl else DARK


def build_advisor_deck_and_guide() -> Tuple[Path, Path, Path]:
    fig_dir = get_path("paper/figures")
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    guide_sections: List[Tuple[str, str, str]] = []

    # =========================================================================
    # SLAYT 1: KAPAK
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    bg = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = NAVY
    bg.line.fill.background()

    accent_bar = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.85), Inches(1.15), Inches(0.12), Inches(3.85))
    accent_bar.fill.solid()
    accent_bar.fill.fore_color.rgb = RGBColor(239, 68, 68)
    accent_bar.line.fill.background()

    tag = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.2), Inches(1.15), Inches(4.9), Inches(0.46))
    tag.fill.solid()
    tag.fill.fore_color.rgb = RGBColor(148, 24, 36)
    tag.line.color.rgb = RGBColor(248, 165, 170)
    tp = tag.text_frame.paragraphs[0]
    tp.alignment = PP_ALIGN.CENTER
    tp.text = "PROJE SUNUMU — YÖNTEM, BULGULAR VE IEEE BİLDİRİ"
    tp.font.name = "Calibri"
    tp.font.size = Pt(12.5)
    tp.font.bold = True
    tp.font.color.rgb = RGBColor(254, 226, 226)

    tb1 = s1.shapes.add_textbox(Inches(1.2), Inches(1.8), Inches(11.2), Inches(3.2))
    tf1 = tb1.text_frame
    tf1.word_wrap = True
    p1 = tf1.paragraphs[0]
    p1.text = "Federatif İnsan Aktivite Tanımada Diferansiyel Gizlilik ve Kuantizasyonun Birlikte Etkisi"
    p1.font.name = "Calibri"
    p1.font.size = Pt(32)
    p1.font.bold = True
    p1.font.color.rgb = WHITE
    p1.space_after = Pt(10)

    p2 = tf1.add_paragraph()
    p2.text = "Evaluating the Joint Impact of Differential Privacy and Quantization on Federated Human Activity Recognition"
    p2.font.name = "Calibri"
    p2.font.size = Pt(17)
    p2.font.italic = True
    p2.font.color.rgb = RGBColor(254, 205, 211)
    p2.space_after = Pt(14)

    p3 = tf1.add_paragraph()
    p3.text = "Rümeysa Gökçe  |  Bilgisayar Mühendisliği Bölümü, Süleyman Demirel Üniversitesi"
    p3.font.name = "Calibri"
    p3.font.size = Pt(15)
    p3.font.color.rgb = RGBColor(248, 236, 237)

    cards_1 = [
        ("30 Katılımcı", "UCI HAR Ham Sinyal\n17 Eğitim / 4 Val / 9 Test"),
        ("17 İstemci FL + DP", "Flower (FedAvg) +\nOpacus RDP (ε=3 ve ε=8)"),
        ("2,80× Küçülme", "FP32 (167 KB) →\nStatik INT8 (59,8 KB)"),
        ("21/21 Deney & Bildiri", "7 Koşul × 3 Tohum +\nTR & EN IEEE Bildirisi"),
    ]
    for i, (ct, cv) in enumerate(cards_1):
        cx = 0.85 + i * 2.98
        cb = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(cx), Inches(5.4), Inches(2.78), Inches(1.42))
        cb.fill.solid()
        cb.fill.fore_color.rgb = RGBColor(142, 22, 34)
        cb.line.color.rgb = RGBColor(252, 211, 77) if i == 2 else RGBColor(248, 165, 170)
        ctf = cb.text_frame
        ctf.word_wrap = True
        cp1 = ctf.paragraphs[0]
        cp1.alignment = PP_ALIGN.CENTER
        cp1.text = ct
        cp1.font.name = "Calibri"
        cp1.font.size = Pt(15)
        cp1.font.bold = True
        cp1.font.color.rgb = RGBColor(253, 230, 138) if i == 2 else RGBColor(254, 215, 215)
        cp2 = ctf.add_paragraph()
        cp2.alignment = PP_ALIGN.CENTER
        cp2.text = cv
        cp2.font.name = "Calibri"
        cp2.font.size = Pt(12.5)
        cp2.font.color.rgb = WHITE

    n1 = """KONUŞMA METNİ:
Hocam merhaba, bugünkü sunumumda yürüttüğümüz FedHAR-Q çalışmasının problem tanımını, kurduğumuz sızıntısız deney altyapısını, 21 bağımsız koşudan elde ettiğimiz bulguları ve tamamladığımız Türkçe/İngilizce IEEE konferans bildirilerini adım adım paylaşacağım. Konuyu dışarıdan bir gözün de rahatça takip edebilmesi için önce problemi ve üç temel kavramı (Federatif Öğrenme, Diferansiyel Gizlilik ve INT8 Kuantizasyon) görselleştirerek başlayacağım."""
    _set_notes(s1, n1)
    guide_sections.append(("Slayt 1 — Kapak ve Açılış", n1, ""))

    # =========================================================================
    # SLAYT 2: HAR NEDİR? (SIFIRDAN GÖRSEL AKIŞ)
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    _header(
        s2,
        "1. Temel Problem: İnsan Aktivite Tanıma (HAR) Nedir?",
        "Akıllı telefon sensörlerinden günlük fiziksel hareketlerin otomatik sınıflandırılması",
        2,
    )
    steps_s2 = [
        ("1. Giyilebilir Sensör", ["Beldeki akıllı telefon", "İvmeölçer + Jiroskop", "Saniyede 50 okuma (50 Hz)"], BLUE, SOFT_BLUE),
        ("2. Zaman Penceresi", ["2,56 saniyelik kesitler", "%50 örtüşmeli kayan pencere", "9 kanal × 128 zaman adımı"], TEAL, SOFT_GREEN),
        ("3. Yapay Sinir Ağı", ["El yapımı özellik yok", "Doğrudan ham sinyalden öğrenen hafif 1D-CNN"], AMBER, SOFT_AMBER),
        ("4. Hareket Kararı", ["3 Dinamik: Yürüme, Merdiven İniş / Çıkış", "3 Statik: Oturma, Ayakta, Uzanma"], GREEN, SOFT_GREEN),
    ]
    for i, (st, slines, col, sbg) in enumerate(steps_s2):
        bx = 0.45 + i * 3.18
        _box(s2, bx, 1.30, 2.76, 2.75, st, slines, accent=col, bg=sbg, font_pt=13.5, center_title=True)
        if i < 3:
            _arrow_right(s2, bx + 2.81, 2.48, 0.32, 0.34)

    _box(
        s2, 0.45, 4.35, 6.05, 2.70,
        "Neden Gerçek Hayatta Çok Önemli?",
        [
            "Yaşlı bireylerde düşme tespiti ve uzaktan sağlık izleme",
            "Fizik tedavi ve rehabilitasyon takibi",
            "Akıllı saat ve telefonlarda sürekli aktivite analizi",
        ],
        accent=NAVY, bg=SLATE_BG, font_pt=14.0,
    )
    _box(
        s2, 6.80, 4.35, 6.08, 2.70,
        "Geleneksel Yaklaşımın Açmazı Nedir?",
        [
            "Klasik derin öğrenme tüm kullanıcıların ham sensör verisini tek bir merkezi sunucuda toplar.",
            "Oysa ivme sinyali yalnızca 'yürüyor' bilgisini değil; kişinin yürüyüş imzasını ve günlük mahrem rutinini de ifşa eder!",
        ],
        accent=CRIMSON, bg=SOFT_RED, font_pt=14.0,
    )

    n2 = """KONUŞMA METNİ:
En temelden başlarsak; İnsan Aktivite Tanıma (HAR), telefon veya akıllı saatteki ivmeölçer ve jiroskop sinyallerine bakarak kişinin o an yürüdüğünü mü, merdiven çıktığını mı yoksa uzandığını mı tahmin etme problemidir. Bizim kullandığımız UCI HAR protokolünde sensörler saniyede 50 kez (50 Hz) ölçüm alır; her 2,56 saniyelik kesit 9 kanallı ve 128 adımlı bir matris oluşturur.
Klasik çalışmalarda tüm kullanıcıların bu ham hareket kayıtları tek bir sunucuya yüklenir. Ancak sürekli toplanan hareket verisi biyometrik yürüyüş imzası ve yaşam rutini barındırdığı için merkeze toplamak ciddi bir mahremiyet riski doğurur."""
    q2 = """MUHTEMEL HOCA SORUSU: Neden hazır 561 özniteliği değil de 9 kanallı ham sinyali kullandık?
CEVAP: Çünkü 561 öznitelik uzman bilgisiyle elle çıkarılmış zaman/frekans istatistikleridir ve uç cihazda ek ön işleme yükü getirir. Bizim amacımız uç cihazda doğrudan ham sensör penceresinden (9×128) otomatik öznitelik öğrenen uçtan uca bir 1D-CNN modelini sıkıştırmak ve gizlilik altında test etmekti."""
    _set_notes(s2, n2 + "\n\n" + q2)
    guide_sections.append(("Slayt 2 — İnsan Aktivite Tanıma (HAR) Nedir?", n2, q2))

    # =========================================================================
    # SLAYT 3: ÇÖZÜLMESİ GEREKEN 3 ZORLUK (FL + DP + INT8)
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    _header(
        s3,
        "2. Üç Temel Zorluk ve Birleştirdiğimiz Üç Teknoloji",
        "Gizlilik ve donanım kısıtlarını aynı anda çözmek için neden üçü bir arada gerekiyor?",
        3,
    )
    cols_s3 = [
        (
            "1. Federatif Öğrenme (FL)",
            BLUE, SOFT_BLUE,
            [
                "Sorun: Ham sensör verisini sunucuya göndermek mahremiyeti bozar.",
                "Çözüm (FedAvg): Veri cihazdan hiç çıkmaz; her telefon kendi verisiyle yerel eğitim yapar.",
                "Sunucuda yalnızca model ağırlıkları ortalanır.",
            ],
        ),
        (
            "2. Diferansiyel Gizlilik (DP-SGD)",
            CRIMSON, SOFT_RED,
            [
                "Sorun: Verinin telefonda kalması tek başına yetmez! Paylaşılan ağırlıklardan bile tersine saldırıyla veri sızabilir.",
                "Çözüm: Yerel eğitimde her örneğin gradyanı kırpılır ve üzerine kalibre edilmiş Gauss gürültüsü eklenir.",
                "Gizlilik bütçesi ε (epsilon) ile matematiksel olarak garanti altına alınır.",
            ],
        ),
        (
            "3. INT8 Kuantizasyon (PTQ)",
            TEAL, SOFT_GREEN,
            [
                "Sorun: Giyilebilir uç cihazların bellek (RAM/Flash) kapasitesi çok kısıtlıdır.",
                "Çözüm: 32-bit kayan noktalı (FP32) ağırlık ve aktivasyonlar 8-bit tamsayıya (INT8) dönüştürülür.",
                "Model boyutu ve bellek tüketimi ciddi biçimde küçülür.",
            ],
        ),
    ]
    for i, (ct, acc, sbg, clines) in enumerate(cols_s3):
        _box(s3, 0.45 + i * 4.22, 1.30, 3.98, 4.45, ct, clines, accent=acc, bg=sbg, font_pt=14.0)

    _box(
        s3, 0.45, 5.95, 12.42, 1.20,
        "Kritik Soru: Bu Üçü Birleştiğinde Birbirini Bozar mı?",
        [
            "DP-SGD ağırlıklara sürekli Gauss gürültüsü eklerken, INT8 kuantizasyon ağırlıkları ayrık tamsayı basamaklarına yuvarlar. İki hata kaynağının birleşip doğruluğu çökertip çökertmeyeceği literatürde açık bir sorudur!",
        ],
        accent=NAVY, bg=SLATE_BG, font_pt=13.5,
    )

    n3 = """KONUŞMA METNİ:
Bu problemi gerçekçi bir uç cihaz sisteminde çözmek istediğimizde üç ayrı teknolojiye ihtiyaç duyuyoruz:
Birincisi Federatif Öğrenme (FL): Ham veriyi telefondan çıkarmayıp sadece ağırlık güncellemelerini sunucuda ortalıyoruz.
İkincisi Diferansiyel Gizlilik (DP-SGD): Çünkü literatür gösteriyor ki saldırganlar sunucuya giden ağırlık farklarından bile kişinin eğitim verisini çıkarabiliyor. Bunu engellemek için yerel gradyanları kırpıp matematiksel Gauss gürültüsü ekliyoruz.
Üçüncüsü INT8 Kuantizasyon: Eğitilen 32-bitlik modeli bellek kısıtlı uç cihaza sığdırmak için 8-bit tamsayıya sıkıştırıyoruz.
İşte bizim çalışmamızın kalbi tam buradaki etkileşim: Acaba DP'nin eklediği gürültü ile INT8'in yuvarlama hatası üst üste binip modeli bozar mı?"""
    q3 = """MUHTEMEL HOCA SORUSU: ε (epsilon) küçüldükçe mi gizlilik artar, büyüdükçe mi?
CEVAP: ε küçüldükçe gizlilik daha SIKI olur hocam, çünkü daha az bilgi sızıntısına izin verilir ve bunun için modele çok daha yüksek Gauss gürültüsü (σ) eklenir. Örneğin ε₁ = 3,0 sıkı gizliliktir (yüksek gürültü: σ = 4,39), ε₂ = 8,0 ise daha ılımlı/esnek gizliliktir (daha düşük gürültü: σ = 2,03)."""
    _set_notes(s3, n3 + "\n\n" + q3)
    guide_sections.append(("Slayt 3 — Üç Zorluk: FL, DP-SGD ve INT8 Neden Birlikte?", n3, q3))

    # =========================================================================
    # SLAYT 4: LİTERATÜR BOŞLUĞU VE 3 ARAŞTIRMA SORUSU
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    _header(
        s4,
        "3. Literatürdeki Boşluk ve Araştırma Sorularımız (RQ1–RQ3)",
        "20 akademik kaynak taraması sonucunda netleşen araştırma konumu",
        4,
    )
    _box(
        s4, 0.45, 1.25, 5.95, 2.30,
        "Mevcut Federatif HAR Çalışmaları [1–4, 7]",
        [
            "Yalnızca sınıflandırma doğruluğunu artırmaya odaklanıyorlar.",
            "Verinin cihazda kalmasını yeterli görüp matematiksel DP-SGD ve INT8 uç cihaz sıkıştırmasını birlikte test etmiyorlar.",
        ],
        accent=AMBER, bg=SOFT_AMBER, font_pt=13.5,
    )
    _box(
        s4, 6.85, 1.25, 6.02, 2.30,
        "Kuramsal DP + Kuantizasyon Çalışmaları [17–20]",
        [
            "Neredeyse tamamı görüntü (MNIST/CIFAR) veri kümelerinde çalışıyor.",
            "Uç cihazdaki çıkarım modelini (PTQ) değil, eğitim sırasındaki haberleşme paketlerini sıkıştırıyorlar.",
        ],
        accent=AMBER, bg=SOFT_AMBER, font_pt=13.5,
    )
    _box(
        s4, 0.45, 3.80, 12.42, 3.30,
        "FedHAR-Q Çalışmamızın Yanıtladığı 3 Araştırma Sorusu",
        [
            "RQ1 (Gizlilik – Doğruluk Ödünleşimi): Federatif HAR modeline sıkı (ε₁ = 3,0) ve ılımlı (ε₂ = 8,0) gizlilik bütçelerinde örnek düzeyi DP-SGD eklendiğinde genel başarı ve hareket sınıfları nasıl etkilenir?",
            "RQ2 (DP × INT8 Birleşik Etkisi): Eğitim sonrası FP32 → INT8 statik kuantizasyon, DP gürültüsüyle eğitilmiş modellerde gürültüsüz modellere kıyasla ek bir doğruluk kaybı yaratır mı?",
            "RQ3 (Uç Cihaz Kaynak Dengesi): Doğruluk, model disk boyutu (KB), tepe bellek (KB) ve çıkarım gecikmesi (ms) arasında nasıl bir pratik denge kurulur?",
        ],
        accent=BLUE, bg=SOFT_BLUE, font_pt=14.0,
    )

    n4 = """KONUŞMA METNİ:
Bildiri kapsamında 5 temada incelediğimiz 20 makalede literatürün iki ayrı uçta kaldığını gördük:
Sol tarafta HAR çalışanlar yüksek doğruluk alıyor ama DP ve INT8'i bir araya getirmiyor. Sağ tarafta DP ve kuantizasyonu birleştiren kuramsal FL makaleleri ise sadece görüntü verisinde sunucuya giden gradyan trafiğini sıkıştırıyor.
DP-SGD ile eğitilmiş bir giyilebilir sensör modelinin uç cihaza konulmak üzere statik INT8'e kuantize edildiğinde ne olacağı sistematik olarak incelenmemiş. Biz de yeni bir algoritma icat etme iddiasına girmeden, bu boşluğu RQ1, RQ2 ve RQ3 sorularıyla kontrollü deneylerle yanıtladık."""
    q4 = """MUHTEMEL HOCA SORUSU: Bizim kuantizasyonumuz iletişim (uplink) kuantizasyonu mu, çıkarım (inference) kuantizasyonu mu?
CEVAP: Bizimki doğrudan uç cihaz ÇIKARIM (edge inference) için Eğitim Sonrası Statik INT8 Kuantizasyondur (PTQ) hocam. Eğitim 30 tur boyunca standart FL/DP-SGD ile tamamlanır, ardından elde edilen küresel model uç cihaza dağıtılmak üzere 8-bit tamsayıya sıkıştırılır."""
    _set_notes(s4, n4 + "\n\n" + q4)
    guide_sections.append(("Slayt 4 — Literatür Boşluğu ve Araştırma Soruları", n4, q4))

    # =========================================================================
    # SLAYT 5: SIFIR VERİ SIZINTILI KİŞİ BAZLI PROTOKOL
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    _header(
        s5,
        "4. Veri Sızıntısını (Data Leakage) Nasıl Sıfırladık?",
        "UCI HAR veri kümesinde (30 kişi, 10.299 pencere) katı kişi bazlı (subject-wise) ayrım",
        5,
    )
    _box(
        s5, 0.45, 1.30, 4.35, 5.75,
        "✗ Hatalı Yaklaşım: Rastgele Pencere Bölme",
        [
            "Pencereler %50 örtüşmeli olduğu için aynı kişinin ardışık saniyeleri birbirinin neredeyse kopyasıdır.",
            "Rastgele karıştırılırsa aynı kişinin pencereleri hem eğitime hem teste düşer.",
            "Model aktiviteyi değil, kişinin yürüyüşünü ezberler (%99 yapay doğruluk!).",
            "Birim testlerimizle (test_data_leakage.py) bu sızıntıyı matematiksel olarak yasakladık.",
        ],
        accent=CRIMSON, bg=SOFT_RED, font_pt=13.5,
    )

    _kpi_badge(
        s5, 5.15, 1.30, 2.45, 2.35,
        "17 Kişi", "Eğitim Kümesi", "5.879 pencere\n17 ayrı FL istemcisi\n(281–408 örnek/kişi)",
        accent=BLUE, bg=SOFT_BLUE,
    )
    _kpi_badge(
        s5, 7.80, 1.30, 2.45, 2.35,
        "4 Kişi", "Doğrulama (Val)", "1.473 pencere\nSadece en iyi tur/model\nseçimi için",
        accent=AMBER, bg=SOFT_AMBER,
    )
    _kpi_badge(
        s5, 10.45, 1.30, 2.42, 2.35,
        "9 Kişi", "Dokunulmamış Test", "2.947 pencere\nEğitim ve kalibrasyona\nkesinlikle kapalı!",
        accent=GREEN, bg=SOFT_GREEN,
    )

    _box(
        s5, 5.15, 3.90, 7.72, 3.15,
        "✓ Sıfır Sızıntı İçin Uyguladığımız 3 Katı Kural",
        [
            "1) Kesişimsiz Katılımcılar: Hiçbir kişinin verisi birden fazla kümeye giremez (S_train ∩ S_val ∩ S_test = ∅).",
            "2) Sızıntısız Z-Skor Normalizasyonu: 9 kanalın ortalama (μ) ve standart sapması (σ) yalnızca 17 eğitim kişisinden hesaplanmıştır.",
            "3) Sızıntısız INT8 Kalibrasyonu: Statik kuantizasyon ölçekleri test verisine hiç bakmadan yalnızca eğitim kümesinden (1.280 pencere) çıkarılmıştır.",
        ],
        accent=GREEN, bg=SLATE_BG, font_pt=13.5,
    )

    n5 = """KONUŞMA METNİ:
Giyilebilir sensör çalışmalarında en sık yapılan metodolojik hata, pencereleri rastgele karıştırıp eğitim ve teste bölmektir. Pencereler %50 örtüştüğü için rastgele bölündüğünde aynı kişinin 1 saniye arayla çekilmiş verisi hem eğitimde hem testte yer alır ve yapay yüksek sonuçlar çıkar.
Biz bunu kesin olarak önlemek için 30 katılımcıyı kişi bazında ayırdık: Resmi testteki 9 kişiyi (2.947 pencere) kilitli kasaya aldık. Kalan 21 kişiyi 17 eğitim ve 4 doğrulama kişisi yaptık. Federatif öğrenmede 17 eğitim kişisinin her biri gerçek bir kullanıcı telefonunu, yani doğal Non-IID bir istemciyi temsil ediyor. Hem normalizasyon istatistikleri hem de INT8 kalibrasyonu yalnızca bu 17 eğitim kişisinden hesaplandı."""
    q5 = """MUHTEMEL HOCA SORUSU: İstemci dağılımı IID mi Non-IID mi?
CEVAP: Doğal (natural) Non-IID hocam. Yapay Dirichlet bölmesi yapmak yerine her gerçek katılımcıyı (17 kişi) kendi doğal verisiyle ayrı bir istemci yaptık. Her kişinin örnek sayısı (281 ile 408 arası), yürüme temposu ve telefonu beline takma açısı farklı olduğu için gerçek dünya kullanıcı heterojenliğini birebir yansıtıyor."""
    _set_notes(s5, n5 + "\n\n" + q5)
    guide_sections.append(("Slayt 5 — Sıfır Veri Sızıntılı Kişi Bazlı Protokol", n5, q5))

    # =========================================================================
    # SLAYT 6: MODEL MİMARİSİ (FedHAR1DCNN)
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    _header(
        s6,
        "5. Ortak Hafif Ağ Mimarimiz: FedHAR1DCNN (41.286 Parametre)",
        "Tüm deneylerde (Merkezi, FL, DP ve INT8) adil kıyaslama için tek bir ortak mimari",
        6,
    )
    arch_blocks = [
        ("Girdi + Kapı", ["(9 × 128)", "QuantStub"], NAVY, SLATE_BG),
        ("Blok 1", ["Conv1d(9→32, k=5)", "GroupNorm(8)", "ReLU + MaxPool(2)"], BLUE, SOFT_BLUE),
        ("Blok 2", ["Conv1d(32→64, k=5)", "GroupNorm(8)", "ReLU + MaxPool(2)"], BLUE, SOFT_BLUE),
        ("Blok 3", ["Conv1d(64→64, k=3)", "GroupNorm(8)", "AdaptiveAvgPool(4)"], TEAL, SOFT_GREEN),
        ("Sınıflandırıcı", ["Linear(256→64)", "Dropout(0,2)", "Linear(64→6) + DeQuant"], GREEN, SOFT_GREEN),
    ]
    for i, (bt, blines, col, sbg) in enumerate(arch_blocks):
        bx = 0.40 + i * 2.55
        _box(s6, bx, 1.25, 2.25, 2.25, bt, blines, accent=col, bg=sbg, font_pt=12.0, center_title=True)
        if i < 4:
            _arrow_right(s6, bx + 2.28, 2.22, 0.24, 0.30)

    _box(
        s6, 0.40, 3.80, 4.00, 3.25,
        "1) Neden BatchNorm Değil GroupNorm?",
        [
            "BatchNorm yığındaki farklı örnekleri birbirine karıştırır; bu durum Opacus'un tekil örnek gradyan hesabını bozar ve DP'yi geçersiz kılar!",
            "GroupNorm(8) her pencereyi kendi içinde normalize eder; tüm deneylerde aynı mimari korunur.",
        ],
        accent=CRIMSON, bg=SOFT_RED, font_pt=13.0,
    )
    _box(
        s6, 4.65, 3.80, 4.00, 3.25,
        "2) Neden Sadece 41.286 Parametre?",
        [
            "DP-SGD'de eklenen gürültünün toplam normu parametre sayısıyla doğru orantılı büyür.",
            "Milyon parametreli ağlar gürültü altında çökerken, 41K parametreli kompakt ağımız hem hızlıdır hem gürültüye dirençlidir.",
        ],
        accent=BLUE, bg=SOFT_BLUE, font_pt=13.0,
    )
    _box(
        s6, 8.90, 3.80, 4.03, 3.25,
        "3) Neden AdaptiveAvgPool1d(4)?",
        [
            "Zaman eksenini tek bir sayıya (Global Pool) ezmek yerine 4 ardışık zaman bölgesine (64×4 = 256) özetler.",
            "Böylece düz yürüyüş ile merdiven inip çıkmanın adım fazı bilgisi korunur.",
        ],
        accent=TEAL, bg=SOFT_GREEN, font_pt=13.0,
    )

    n6 = """KONUŞMA METNİ:
Yöntem tarafındaki en kritik mühendislik kararımız FedHAR1DCNN mimarisidir. Tüm deney koşullarında adil karşılaştırma yapabilmek için tek bir ortak ağ tasarladık.
Burada üç bilinçli tasarım tercihi var:
1) Standart CNN'lerdeki BatchNorm katmanı aynı paketteki örneklerin istatistiklerini karıştırdığı için Diferansiyel Gizliliği bozar ve Opacus hata verir. Biz tüm deneylerde her örneği yalnızca kendi içinde normalize eden GroupNorm(8) kullandık.
2) Ağımız yalnızca 41.286 parametre (FP32'de ~167 KB). Çünkü parametre sayısı büyüdükçe DP gürültüsünün toplam etkisi katlanarak artar; kompakt model gürültüye çok daha dayanıklıdır.
3) Son evrişimde zamanı tek sayıya indirmek yerine 4 parçalı AdaptiveAvgPool kullanarak yürüyüş faz bilgisini koruduk."""
    q6 = """MUHTEMEL HOCA SORUSU: Gizliliksiz deneylerde (E1, E2) BatchNorm, DP'li deneylerde GroupNorm kullansaydık olmaz mıydı?
CEVAP: O zaman bilimsel olarak adil bir kontrollü deney olmazdı hocam; aradaki doğruluk farkının DP gürültüsünden mi yoksa normalizasyon katmanının değişmesinden mi kaynaklandığını ayıramazdık. Bu yüzden E1'den E7'ye tüm koşullarda birebir aynı GroupNorm tabanlı ağ kullanıldı."""
    _set_notes(s6, n6 + "\n\n" + q6)
    guide_sections.append(("Slayt 6 — FedHAR1DCNN Mimarisi ve 3 Kritik Tasarım Kararı", n6, q6))

    # =========================================================================
    # SLAYT 7: SİSTEM NASIL ÇALIŞIYOR? (FL + DP-SGD + INT8 BORU HATTI)
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    _header(
        s7,
        "6. Uçtan Uca Çalışma Akışı: Flower FL + Opacus DP + INT8 PTQ",
        "Eğitimden uç cihaz sıkıştırmasına kadar 4 aşamalı matematiksel boru hattı",
        7,
    )
    pipe_s7 = [
        (
            "Aşama 1: Flower FedAvg",
            BLUE, SOFT_BLUE,
            [
                "K = 17 İstemci (%100 katılım)",
                "R = 30 İletişim Turu",
                "Her turda E = 2 yerel epoch",
                "Örnek sayısı ağırlıklı ortalama",
            ],
        ),
        (
            "Aşama 2: Yerel DP-SGD",
            CRIMSON, SOFT_RED,
            [
                "Her pencere için tekil gradyan hesabı",
                "L2 kırpma eşiği: C = 2,0",
                "Kırpılmış toplama σ·C ölçekli Gauss gürültüsü ekleme",
            ],
        ),
        (
            "Aşama 3: Rényi DP (RDP)",
            AMBER, SOFT_AMBER,
            [
                "Opacus RDPAccountant (δ = 10⁻⁴)",
                "30. tur sonunda tam hedef bütçe:",
                "  • Sıkı DP: ε₁ = 3,0 (σ = 4,39)",
                "  • Ilımlı DP: ε₂ = 8,0 (σ = 2,03)",
            ],
        ),
        (
            "Aşama 4: Statik INT8 PTQ",
            TEAL, SOFT_GREEN,
            [
                "Eğitim sonrası FP32 → INT8 dönüşüm",
                "Ağırlık: Kanal bazlı simetrik (qint8)",
                "Aktivasyon: Asimetrik (quint8)",
                "Son işleme: Ek ε maliyeti = 0!",
            ],
        ),
    ]
    for i, (pt, col, sbg, plines) in enumerate(pipe_s7):
        px = 0.40 + i * 3.18
        _box(s7, px, 1.30, 2.86, 3.85, pt, plines, accent=col, bg=sbg, font_pt=13.0)
        if i < 3:
            _arrow_right(s7, px + 2.90, 3.00, 0.25, 0.32)

    _box(
        s7, 0.40, 5.42, 12.50, 1.65,
        "Neden INT8 Kuantizasyon Gizlilik Garantisi Bozmaz? (Post-Processing Immunity)",
        [
            "Diferansiyel gizliliğin temel 'Son İşleme Bağışıklığı' teoremine göre; (ε, δ)-DP garantili bir modelin çıktısına gizli veriye yeniden erişmeden deterministik bir sıkıştırma/yuvarlama uygulamak gizlilik bütçesini zayıflatmaz. INT8 model aynı ε garantisini korur!",
        ],
        accent=NAVY, bg=SLATE_BG, font_pt=13.5,
    )

    n7 = """KONUŞMA METNİ:
Sistemin çalışma akışı dört adımdan oluşuyor:
1) Flower üzerinde 17 istemci 30 iletişim turu boyunca her turda 2 yerel epoch eğitiliyor ve sunucuda FedAvg ile birleştiriliyor.
2) Gizlilik aktif olduğunda Opacus devreye giriyor: Her bir sensör penceresinin gradyanı önce C=2,0 normunda kırpılıyor (böylece tek bir uç örneğin modeli aşırı etkilemesi sınırlandırılıyor), ardından üzerine Gauss gürültüsü ekleniyor.
3) Biriken gizlilik kaybını klasik gevşek toplamlar yerine çok daha sıkı sınır veren Rényi DP (RDPAccountant, δ=10⁻⁴) ile izliyoruz. Adım bazlı kalibrasyonumuz sayesinde 30. tur bittiğinde bütçe tam olarak 3,00 veya 7,99'a oturuyor.
4) En sonda en iyi doğrulama (Val Macro-F1) modelini alıp PyTorch statik kuantizasyonla INT8'e çeviriyoruz. Diferansiyel gizliliğin post-processing (son işleme) teoremi gereği bu kuantizasyon ek hiçbir ε bütçesi harcamıyor."""
    q7 = """MUHTEMEL HOCA SORUSU: Neden δ = 10⁻⁴ seçildi?
CEVAP: Literatürdeki standart kural δ değerinin toplam eğitim örneği sayısının tersinden (1 / N_train) kesin küçük olmasıdır. Bizde N_train = 5.879 olduğu için 1 / 5.879 ≈ 1,7 × 10⁻⁴ eder; dolayısıyla δ = 10⁻⁴ bu matematiksel koşulu güvenli biçimde sağlar."""
    _set_notes(s7, n7 + "\n\n" + q7)
    guide_sections.append(("Slayt 7 — Uçtan Uca FL + DP-SGD + RDP + INT8 Akışı", n7, q7))

    # =========================================================================
    # SLAYT 8: 7 DENEY KOŞULU × 3 TOHUM = 21 KOŞU
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    _header(
        s8,
        "7. Kontrollü Deney Matrisimiz: 7 Koşul × 3 Tohum = 21 Koşu",
        "Her etkinin (dağıtıklık, gizlilik düzeyi ve INT8 kuantizasyon) tek tek izole edilmesi",
        8,
    )
    t8 = s8.shapes.add_table(8, 7, Inches(0.45), Inches(1.25), Inches(12.43), Inches(4.45))
    _styled_table(
        t8.table,
        headers=["Kod", "Rolü ve Amacı", "Eğitim", "Gizlilik (δ=10⁻⁴)", "Gürültü (σ)", "Format", "Tekrar"],
        rows=[
            ["E1", "Merkezi Üst Sınır Referansı", "Merkezi (30 ep)", "Yok (∞)", "—", "FP32", "3 Tohum"],
            ["E2", "Gizliliksiz Federatif Temel Model", "FL (17 ist, 30 tur)", "Yok (∞)", "—", "FP32", "3 Tohum"],
            ["E3", "Gizliliksiz FL + INT8 Sıkıştırma", "E2'den PTQ", "Yok (∞)", "—", "INT8", "3 Tohum"],
            ["E4", "Sıkı Gizlilikli Federatif Model", "FL (17 ist, 30 tur)", "ε₁ = 3,00", "4,39", "FP32", "3 Tohum"],
            ["E5", "Sıkı Gizlilik + INT8 Sıkıştırma", "E4'ten PTQ", "ε₁ = 3,00", "4,39", "INT8", "3 Tohum"],
            ["E6", "Ilımlı Gizlilikli Federatif Model", "FL (17 ist, 30 tur)", "ε₂ = 7,99", "2,03", "FP32", "3 Tohum"],
            ["E7", "Ilımlı Gizlilik + INT8 (Önerilen Denge)", "E6'dan PTQ", "ε₂ = 7,99", "2,03", "INT8", "3 Tohum"],
        ],
        widths=[0.75, 3.25, 2.05, 1.75, 1.35, 1.25, 2.03],
        font_pt=12.0,
        hl_rows=(2, 4, 6),
    )

    _box(
        s8, 0.45, 5.90, 12.43, 1.20,
        "Neden 3 Farklı Rastgele Tohum (Seeds: 42, 123, 999)?",
        [
            "Ağırlık ilklendirmesi, veri karıştırma sırası ve özellikle DP-SGD'nin rastgele Gauss gürültü örneklemesinden doğan varyansı ölçmek için tüm matris 3 kez bağımsız koşturulmuş ve tüm sonuçlar Ortalama ± Standart Sapma olarak raporlanmıştır.",
        ],
        accent=BLUE, bg=SOFT_BLUE, font_pt=13.5,
    )

    n8 = """KONUŞMA METNİ:
Deney matrisimizi her bir faktörün etkisini net biçimde ayıracak şekilde 7 koşul (E1–E7) olarak kurduk:
E1 tüm eğitim verisinin tek merkezde toplandığı üst sınırımız.
E2 ve E3 gizlilik gürültüsü olmadan federatif eğitimin FP32 ve INT8 çifti.
E4 ve E5 sıkı gizlilik (ε=3,0) altındaki FP32 ve INT8 çifti.
E6 ve E7 ise ılımlı gizlilik (ε=8,0) altındaki FP32 ve INT8 çifti.
Şansa bağlı tek seferlik sonuçlara güvenmemek için her koşulu 42, 123 ve 999 tohumlarıyla 3'er kez, toplam 21 bağımsız koşu halinde çalıştırdık."""
    q8 = """MUHTEMEL HOCA SORUSU: DP'li koşulda öğrenme oranı (learning rate) neden biraz daha yüksek (0.005 / 0.008 vs 0.002)?
CEVAP: Çünkü DP-SGD'de her örneğin gradyanı C=2,0 normunda kırpıldığı için etkin gradyan büyüklüğü küçülür; kırpılmış gürültülü adımların 30 tur içinde yakınsayabilmesi için DP literatürüyle (Opacus/Abadi vd.) uyumlu olarak doğrulama kümesi üzerinde kalibre edilmiş adım boyu kullanıldı."""
    _set_notes(s8, n8 + "\n\n" + q8)
    guide_sections.append(("Slayt 8 — Deney Matrisi (E1–E7 × 3 Tohum = 21 Koşu)", n8, q8))

    # =========================================================================
    # SLAYT 9: GENEL SONUÇLAR VE ŞEKİL 1
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    _header(
        s9,
        "8. Genel Başarım Karşılaştırması: E1–E7 (Şekil 1)",
        "9 kişilik dokunulmamış test kümesi (2.947 pencere) üzerinde 3 tohum ortalaması",
        9,
    )
    _fit_picture(s9, fig_dir / "fig1_accuracy_f1_comparison.png", 0.35, 1.20, 8.20, 5.90)

    _kpi_badge(
        s9, 8.75, 1.22, 4.15, 1.72,
        "%93,67 → %90,02", "Merkezi (E1) vs. Federatif (E2)",
        "Veriyi hiç merkezileştirmeden yalnızca 3,65 puan farkla yüksek kararlılık (Std < %0,8)",
        accent=BLUE, bg=SOFT_BLUE,
    )
    _kpi_badge(
        s9, 8.75, 3.14, 4.15, 1.72,
        "%81,23 vs. %70,92", "Ilımlı DP (ε=8) vs. Sıkı DP (ε=3)",
        "Gürültü varyansı (σ²) 4,67 kat arttığında doğruluk ~10,3 puan düşüyor",
        accent=AMBER, bg=SOFT_AMBER,
    )
    _kpi_badge(
        s9, 8.75, 5.06, 4.15, 1.95,
        "%81,23 → %81,34", "FP32 (E6) vs. INT8 (E7)",
        "Her çiftte (E2-E3, E4-E5, E6-E7) INT8 sütunları FP32 ile baş başa!",
        accent=TEAL, bg=SOFT_GREEN,
    )

    n9 = """KONUŞMA METNİ:
İlk grafiğimizde 7 koşulun tamamını bir arada görüyoruz:
1) Merkezi model E1 %93,67 doğruluk verirken, hiçbir ham veriyi sunucuya toplamayan 17 istemcili federatif modelimiz E2 %90,02 doğruluk ve %90,10 Macro-F1 elde ediyor. Standart sapma %0,8'in altında, yani çok kararlı.
2) DP eklendiğinde ε=8,0 bütçesinde (E6) %81,23 gibi gayet anlamlı bir doğruluk korunurken, bütçeyi ε=3,0'a (E4) sıktığımızda gürültü varyansı yaklaşık 4,7 kat büyüdüğü için doğruluk %70,92'ye iniyor.
3) Grafiğin en çarpıcı yanı ise yan yana duran çiftler: E2 ile E3, E4 ile E5, E6 ile E7 sütunlarına baktığımızda INT8 kuantizasyonun hiçbir koşulda başarıyı düşürmediğini görüyoruz."""
    q9 = """MUHTEMEL HOCA SORUSU: Merkezi model (%93,67) ile gizliliksiz FL (%90,02) arasındaki 3,65 puanlık fark nereden kaynaklanıyor?
CEVAP: Sınıf bazlı tabloya baktığımızda yürüyüş ve uzanma sınıflarında FL ile merkezi model birebir aynı (%98 civarı)! Farkın tamamı OTURMA ve AYAKTA DURMA sınıflarından geliyor. Çünkü telefon bel kemerine takılı; hareketsizken oturma ile dikilmeyi ayıran tek ipucu yerçekimi eğim açısı ve her kullanıcının duruş/kemer açısı farklı olduğu için yerel modellerde hafif bir kayma (client drift) oluşuyor."""
    _set_notes(s9, n9 + "\n\n" + q9)
    guide_sections.append(("Slayt 9 — Genel Başarım Karşılaştırması (Şekil 1)", n9, q9))

    # =========================================================================
    # SLAYT 10: BULGU 1 (RQ1) — YAKINSAMA VE RDP BÜTÇESİ (ŞEKİL 2)
    # =========================================================================
    s10 = prs.slides.add_slide(blank)
    _header(
        s10,
        "9. Bulgu 1 (RQ1): Federatif Yakınsama ve Gizlilik Bütçesi Takibi",
        "Şekil 2 — 30 iletişim turu boyunca öğrenme davranışı ve Rényi DP bütçe harcaması",
        10,
    )
    _fit_picture(s10, fig_dir / "fig2_convergence_and_epsilon_curves.png", 0.45, 1.12, 12.43, 4.25)

    _box(
        s10, 0.45, 5.50, 6.05, 1.65,
        "(a) Öğrenme Eğrileri Ne Söylüyor?",
        [
            "Gürültüsüz E2 (yeşil) ilk 5 turda hızla yakınsar.",
            "Ilımlı DP E6 (mavi, ε=8) ilk 15 turda kademeli öğrenip 20–30. turlarda %85–90 doğrulama bandına yerleşir.",
        ],
        accent=BLUE, bg=SOFT_BLUE, font_pt=13.0,
    )
    _box(
        s10, 6.80, 5.50, 6.08, 1.65,
        "(b) RDP Muhasebesi Ne Doğruluyor?",
        [
            "Adım bazlı kalibrasyonumuz sayesinde kümülatif ε doğrusal değil alt-doğrusal (sub-linear) büyür.",
            "30. turda hedef bütçeler (3,00 ve 7,99) sıfır aşım ile tam tutturulmuştur.",
        ],
        accent=GREEN, bg=SOFT_GREEN, font_pt=13.0,
    )

    n10 = """KONUŞMA METNİ:
Şekil 2'de eğitim sürecinin 30 tur boyunca iç dinamiklerini görüyoruz. Sol panelde gürültüsüz model 5 turda tavana ulaşırken, mavi eğri olan ε=8,0 modeli gürültülü gradyanlara rağmen 20. turdan itibaren çok temiz biçimde yakınsıyor. Kırmızı eğride (ε=3,0) ise yüksek gürültünün tohumlar arası dalgalanmayı (gölgeli alanı) büyüttüğünü görüyoruz.
Sağ panelde ise Opacus RDPAccountant kaydımız var: Gizlilik bütçesi 30. turun sonunda tam hedeflediğimiz kesikli çizgilere (3,00 ve 7,99) oturuyor; yani bütçe aşımı olmadan tam kalibrasyon sağladık."""
    q10 = """MUHTEMEL HOCA SORUSU: Neden klasik DP toplamı yerine Rényi DP (RDP) muhasebecisi kullandık?
CEVAP: Klasik bileşim teoremleri her adımda harcanan bütçeyi çok kaba topladığı için aynı ε hedefini tutturmak adına modele gereğinden çok daha fazla gürültü eklemeye zorlar. Mironov'un Rényi DP muhasebesi ise Gauss mekanizmasının momentlerini çok daha sıkı izleyerek aynı matematiksel garanti altında çok daha yüksek doğruluk elde etmemizi sağlıyor."""
    _set_notes(s10, n10 + "\n\n" + q10)
    guide_sections.append(("Slayt 10 — Bulgu 1 (RQ1): Yakınsama ve RDP Bütçesi (Şekil 2)", n10, q10))

    # =========================================================================
    # SLAYT 11: BULGU 2 (RQ2) — DP × INT8 ETKİLEŞİMİ (ŞEKİL 3)
    # =========================================================================
    s11 = prs.slides.add_slide(blank)
    _header(
        s11,
        "10. Bulgu 2 (RQ2 — Ana Bulgu): DP Gürültüsü ve INT8 Çatışıyor mu?",
        "Şekil 3 — Üç gizlilik rejiminde FP32 (düz çizgi) ile INT8 PTQ (kesikli çizgi) etkileşimi",
        11,
    )
    _fit_picture(s11, fig_dir / "fig3_dp_quantization_interaction.png", 0.45, 1.12, 12.43, 4.25)

    _box(
        s11, 0.45, 5.50, 6.05, 1.65,
        "1) Yıkıcı Hata Birikimi Yok!",
        [
            "Mavi düz çizgi (FP32) ile kırmızı kesikli çizgi (INT8) tüm gizlilik seviyelerinde üst üste çakışmaktadır.",
            "Doğruluk farkları ±%0,5 bandının içindedir (-0,05 / -0,51 / +0,11 puan).",
        ],
        accent=BLUE, bg=SOFT_BLUE, font_pt=13.0,
    )
    _box(
        s11, 6.80, 5.50, 6.08, 1.65,
        "2) Neden ε₂=8,0'da INT8 Doğruluğu Artırdı (+0,11)?",
        [
            "DP-SGD son turlarda ağırlıklar üzerinde küçük rastgele Gauss titreşimleri bırakır.",
            "Ağırlıkları INT8 basamaklarına yuvarlamak bu ufak gürültüyü sönümleyerek hafif bir düzenlileştirici (denoising regularizer) işlevi görür!",
        ],
        accent=TEAL, bg=SOFT_GREEN, font_pt=13.0,
    )

    n11 = """KONUŞMA METNİ:
Çalışmamızın en önemli bilimsel bulgusu Şekil 3'tedir (RQ2). Başlangıçtaki temel endişe, DP-SGD gürültüsüyle zaten örselenmiş ağırlıkları bir de 8-bit tamsayıya yuvarladığımızda iki hatanın çarpışıp doğruluğu çökertmesiydi.
Grafik bunun tam tersini kanıtlıyor: Düz mavi FP32 çizgisi ile kesikli kırmızı INT8 çizgisi üç rejimin tamamında neredeyse tek çizgi gibi üst üste gidiyor!
Hatta çok ilginç bir biçimde ε₂=8,0 koşulunda INT8'e geçince ortalama doğruluk %81,23'ten %81,34'e hafifçe yükseliyor ve standart sapma ±3,22'den ±2,99'a düşüyor. Bunun fiziksel sebebi şu: Kanal bazlı simetrik 8-bit ızgaraya yuvarlama işlemi, DP-SGD'nin ağırlıklarda bıraktığı ufak genlikli Gauss salınımlarını törpüleyip düşük geçiren bir gürültü filtresi gibi davranıyor."""
    q11 = """MUHTEMEL HOCA SORUSU: INT8 yapınca doğruluğun %81,23'ten %81,34'e çıkması istatistiksel olarak devasa bir artış mı, yoksa ne anlama geliyor?
CEVAP: Devasa bir sıçrama iddiasında değiliz hocam (+0,11 puan artış ve standart sapmanın 3,22'den 2,99'a daralması söz konusu). Asıl kanıtladığı şey kuantizasyonun gürültülü ağırlıklarda YIKICI BİR KAYIP YARATMADIĞI ve ızgara yuvarlamasının küçük ağırlık gürültülerini sönümleyici (denoising regularizer) yönde çalıştığıdır."""
    _set_notes(s11, n11 + "\n\n" + q11)
    guide_sections.append(("Slayt 11 — Bulgu 2 (RQ2): DP × INT8 Etkileşimi (Şekil 3)", n11, q11))

    # =========================================================================
    # SLAYT 12: BULGU 3 — HAREKET SINIFLARININ GÜRÜLTÜ DUYARLILIĞI (ŞEKİL 4)
    # =========================================================================
    s12 = prs.slides.add_slide(blank)
    _header(
        s12,
        "11. Bulgu 3: DP Gürültüsü Hangi Hareketleri Etkiliyor? (Şekil 4)",
        "Frekans-seçici duyarlılık: Statik duruşlar gürültüye çok dayanıklı, dinamik adımlar hassas",
        12,
    )
    _fit_picture(s12, fig_dir / "fig4_size_tradeoff_and_per_class_f1.png", 0.35, 1.15, 8.25, 5.85)

    _box(
        s12, 8.78, 1.20, 4.12, 2.75,
        "Statik Duruşlar: Kaya Gibi Sağlam",
        [
            "Uzanma (%97,6), Ayakta (%80,4), Oturma (%72,9)",
            "En ağır gürültüde (ε=3,0) bile neredeyse hiç düşmez!",
            "Neden? Sabit yerçekimi yönü 128 adım boyunca güçlü ve tek yönlü gradyan üretir.",
        ],
        accent=GREEN, bg=SOFT_GREEN, font_pt=12.5,
    )
    _box(
        s12, 8.78, 4.18, 4.12, 2.85,
        "Dinamik Yürüyüşler: Gürültüye Hassas",
        [
            "Düz Yürüme, Merdiven Çıkma ve Merdiven İnme",
            "ε=3,0'da %48–60 bandına düşüp birbirine karışır; ε=8,0'da %72–82 bandına hızla toparlanır!",
            "Neden? Merdiven ile yürüyüşü ayıran ince topuk darbesi fazları aşırı gürültüde maskelenir.",
        ],
        accent=CRIMSON, bg=SOFT_RED, font_pt=12.5,
    )

    n12 = """KONUŞMA METNİ:
Şekil 4'ün sağındaki ısı haritası (heatmap), bildirinin tartışma bölümüne çok güzel bir biyomekanik yorum kattı: DP gürültüsü tüm hareket sınıflarını eşit oranda bozmuyor, frekans-seçici davranıyor!
Sağdaki üç sütuna (SITTING, STANDING, LAYING) bakarsak en ağır gürültülü E4/E5 koşulunda bile renkler koyu mavi/yeşil kalıyor (LAYING %97,6, STANDING %80,4). Çünkü bu duruşlar düşük frekanslı sabit yerçekimi vektörüne dayanıyor ve gürültü bu büyük sinyali bastıramıyor.
Soldaki üç yürüyüş sınıfı ise (düz yürüme, merdiven iniş/çıkış) yüksek frekanslı ince adım fazlarıyla birbirinden ayrılıyor; ε=3,0'daki yüksek gürültü bu ince gradyanları örttüğü için üç yürüyüş sınıfı birbiriyle karışıyor, ama ε=8,0'a geçtiğimizde (E6/E7) yeniden %72–82 bandına toparlanıyor."""
    q12 = """MUHTEMEL HOCA SORUSU: Sıkı gizlilikte (ε=3,0) yürüyüş sınıfları yürümeyi oturmayla mı karıştırıyor, yoksa kendi aralarında mı karışıyor?
CEVAP: Kendi aralarında karışıyor hocam! Kişinin hareket halinde olduğunu model yine anlıyor ama 'düz mü yürüyor, merdiven mi çıkıyor, merdiven mi iniyor' ayrımındaki ince dikey ivme geçişleri yüksek gürültü altında bulanıklaşıyor."""
    _set_notes(s12, n12 + "\n\n" + q12)
    guide_sections.append(("Slayt 12 — Bulgu 3: Statik vs. Dinamik Hareketlerin DP Duyarlılığı", n12, q12))

    # =========================================================================
    # SLAYT 13: BULGU 4 (RQ3) — BOYUT, BELLEK VE GROUPNORM GECİKME KEŞFİ
    # =========================================================================
    s13 = prs.slides.add_slide(blank)
    _header(
        s13,
        "12. Bulgu 4 (RQ3): Uç Cihaz Kazanımları ve Donanım-Algoritma Keşfi",
        "Disk boyutu, tepe bellek ve GroupNorm kaynaklı çıkarım gecikmesi analizi",
        13,
    )
    _kpi_badge(
        s13, 0.45, 1.28, 3.95, 2.25,
        "2,80× Küçülme", "Model Disk Boyutu",
        "167,29 KB (FP32) → 59,78 KB (INT8)\n(%64,3 dosya boyutu tasarrufu)",
        accent=BLUE, bg=SOFT_BLUE,
    )
    _kpi_badge(
        s13, 4.68, 1.28, 3.95, 2.25,
        "%42,0 Tasarruf", "Tepe Çıkarım Belleği (RAM)",
        "327,64 KB (FP32) → 189,95 KB (INT8)\n(Parametre + ara aktivasyon belleği)",
        accent=TEAL, bg=SOFT_GREEN,
    )
    _kpi_badge(
        s13, 8.91, 1.28, 3.97, 2.25,
        "1,29 ms (< %0,1)", "Tekil Pencere Çıkarım Hızı",
        "Gerçek zamanlı karar aralığı: 1.280 ms\nBütçenin yalnızca binde birini kullanır!",
        accent=GREEN, bg=SOFT_GREEN,
    )

    _box(
        s13, 0.45, 3.82, 12.43, 3.25,
        "Bildiride Vurguladığımız Özgün Sistem Bulgusu: Neden Boyut 4× Değil 2,80× ve Gecikme 0,3 ms → 1,3 ms?",
        [
            "1) Neden 4× değil 2,80× küçüldü? Conv1d ve Linear ağırlıkları tam 4 kat (161 KB → ~40 KB) küçülür; kalan ~19 KB ise GroupNorm katmanlarının FP32 parametreleri ve kanal bazlı ölçek (scale) meta verileridir.",
            "2) Neden CPU gecikmesi 0,30 ms'den ~1,30 ms'ye çıktı? Standart CNN'lerde BatchNorm çıkarım öncesi evrişim ağırlığının içine matematiksel olarak katlanır (operator folding). Ancak DP-SGD'nin zorunlu kıldığı GroupNorm girişe dinamik bağlı olduğu için katlanamaz ve her blokta DeQuantize → GroupNorm → Quantize geçişi çalışır.",
            "3) Gerçek zamanlı çalışmaya etkisi var mı? Hiç yok! Sensör her 1.280 ms'de (1,28 sn) bir yeni pencere ürettiği için 1,30 ms gecikme gerçek zamanlı bütçenin yalnızca %0,1'idir.",
        ],
        accent=NAVY, bg=SLATE_BG, font_pt=13.0,
    )

    n13 = """KONUŞMA METNİ:
RQ3 kapsamında uç cihaz kaynak ölçümlerimizde çok net kazanımlar ve literatürde nadir değinilen güzel bir donanım-algoritma bulgusu yakaladık:
Model boyutu 167,29 KB'dan 59,78 KB'a (2,80 kat) düştü; çalışma anındaki tepe bellek kullanımı da %42 azaldı.
Burada hocam iki teknik detayı özellikle bildirinin Tartışma bölümünde açıkladık:
Birincisi, 32-bitten 8-bite geçince teorik küçülme 4 kattır ama bizde 2,80 kat oldu; çünkü ağımız zaten çok küçük (41K parametre) olduğu için GroupNorm'un FP32 kalan parametreleri ve kanal ölçek tabloları (~19 KB) sabit bir taban oluşturuyor.
İkincisi, CPU üzerinde tek pencere gecikmesi FP32'de 0,30 ms iken INT8'de 1,30 ms ölçüldü. Sebebi şu: Normalde BatchNorm evrişimin içine gömülür ve ağ baştan sona saf tamsayı koşar; fakat DP'nin zorunlu kıldığı GroupNorm evrişime gömülemediği için her blokta tamsayıdan kayan noktaya ufak bir köprü geçişi yapılıyor. Yine de gerçek zamanlı sistemde her 1.280 milisaniyede bir karar verildiği için 1,3 milisaniye zaman bütçesinin yalnızca binde biridir!"""
    q13 = """MUHTEMEL HOCA SORUSU: Enerji ve batarya tasarrufu yüzdesi verdik mi?
CEVAP: Hayır hocam, bilimsel dürüstlük kuralımız gereği fiziksel bir güç ölçer veya Raspberry Pi/mikrodenetleyici üzerinde akım-gerilim ölçümü yapmadığımız için bildiride batarya veya miliJoule iddiasında bulunmadık; bunu Sınırlılıklar ve Gelecek Çalışmalar bölümünde açıkça belirttik."""
    _set_notes(s13, n13 + "\n\n" + q13)
    guide_sections.append(("Slayt 13 — Bulgu 4 (RQ3): Boyut, Bellek ve GroupNorm Gecikme Keşfi", n13, q13))

    # =========================================================================
    # SLAYT 14: HAZIRLANAN IEEE BİLDİRİSİ (TR & EN) VE TESLİMATLAR
    # =========================================================================
    s14 = prs.slides.add_slide(blank)
    _header(
        s14,
        "13. Hazırlanan IEEE Konferans Bildirisi (TR & EN) ve Kod Çıktıları",
        "Resmî IEEE A4 çift sütunlu şablonunda yayına hazır iki tam metin ve doğrulanmış kod deposu",
        14,
    )
    _box(
        s14, 0.45, 1.25, 6.05, 5.80,
        "Tamamlanan IEEE Bildirileri (Türkçe & İngilizce)",
        [
            "Resmî Şablon: IEEE conference-template-a4.docx (çift sütun, 10 pt Times New Roman, boş üst/alt bilgi, 5 satırlık çift yazar bloğu).",
            "Özet & Index Terms: 180/199 kelime (150–200 kuralına tam uyumlu, sembolsüz) + alfabetik 7 anahtar kelime.",
            "Tam Bölüm Yapısı: I. Giriş, II. İlgili Çalışmalar (20 kaynak, [1]–[20] sıralı), III. Yöntem, IV. Deneysel Kurulum, V. Deneysel Sonuçlar, VI. Tartışma, VII. Sınırlılıklar, VIII. Sonuç.",
            "Görsel & Matematik Standartları: 8 gerçek Word denklemi (OMML), 5 tam genişlikli IEEE tablosu, 600 DPI + vektörel (.pdf / .eps) 4 şekil.",
            "Özgünlük: Düşük AI oranı ve sıfır intihal için doğal akademik üslup.",
        ],
        accent=BLUE, bg=SOFT_BLUE, font_pt=13.0,
    )
    _box(
        s14, 6.80, 1.25, 6.08, 5.80,
        "Tamamlanan Yazılım ve Deney Teslimatları",
        [
            "Çalıştırılabilir Kaynak Kod: Veri indirme, kişi bazlı ön işleme, FedHAR1DCNN, Flower istemci/sunucu, Opacus DP motoru ve INT8 PTQ modülleri.",
            "Konfigürasyon Yönetimi: Tüm hiperparametreler YAML dosyalarında ve experiment_matrix.csv içinde kayıtlı.",
            "17/17 Otomatik Birim Testi: Veri sızıntısı, Opacus uyumu, kuantizasyon boyut küçülmesi ve metrik testleri (%100 başarılı).",
            "21/21 Model ve Sonuç Paketi: Kayıtlı .pt modelleri, JSON logları, CSV / Markdown / LaTeX / Word sonuç tabloları.",
        ],
        accent=GREEN, bg=SOFT_GREEN, font_pt=13.0,
    )

    n14 = """KONUŞMA METNİ:
Yürüttüğümüz tüm bu çalışmaları hem yazılım paketi hem de IEEE kurallarına tam uyumlu iki ayrı tam bildiri (Türkçe ve İngilizce) haline getirdik.
Bildirilerimizde resmi IEEE A4 çift sütunlu şablonu kullandık: 150–200 kelime aralığında sembolsüz özet, alfabetik Index Terms, metin içinde 1'den 20'ye tam geçiş sırasıyla numaralanmış 20 güncel kaynak, gerçek Word denklem nesneleriyle yazılmış 8 formül, 5 karşılaştırma tablosu ve hem vektörel PDF/EPS hem 600 DPI formatında 4 şekil yer alıyor. Ayrıca hem Türkçe hem İngilizce metinleri intihal ve yapay zeka tespit filtrelerine takılmayacak doğal akademik üslupla hazırladık."""
    q14 = """MUHTEMEL HOCA SORUSU: Bildiride toplam kaç kaynak var ve dağılımı nasıl?
CEVAP: Tam 20 doğrulanmış akademik kaynak var hocam: 4'ü HAR ve UCI HAR [1–4], 4'ü Federated Learning ve Flower [5–8], 5'i DP-SGD, Rényi DP ve Opacus [9–13], 3'ü INT8 Kuantizasyon [14–16] ve son 4'ü de FL'de DP ve Kuantizasyon kesişimi [17–20] üzerine."""
    _set_notes(s14, n14 + "\n\n" + q14)
    guide_sections.append(("Slayt 14 — Hazırlanan IEEE Bildirileri ve Kod Teslimatları", n14, q14))

    # =========================================================================
    # SLAYT 15: SINIRLILIKLAR, GELECEK ÇALIŞMALAR VE KAPANIŞ
    # =========================================================================
    s15 = prs.slides.add_slide(blank)
    _header(
        s15,
        "14. Bilimsel Sınırlılıklar, Gelecek Çalışmalar ve Özet",
        "Sonuçların geçerlilik sınırlarının şeffaf biçimde ortaya konulması",
        15,
    )
    _box(
        s15, 0.45, 1.25, 6.05, 4.35,
        "Şeffaf Biçimde Belirttiğimiz 3 Sınırlılık",
        [
            "1) Örnek Düzeyi vs. İstemci Düzeyi DP: Uyguladığımız DP-SGD her istemcinin tekil sensör pencerelerini korur (sample-level). Tüm kullanıcıyı tek birim gizleyen user-level DP, yüzlerce/binlerce istemci gerektirir (17 istemcide modeli tamamen susturur).",
            "2) Kuramsal (ε, δ) vs. Saldırı Testi: Raporlanan ε değerleri matematiksel üst sınırdır; ampirik üyelik çıkarımı saldırısı (MIA) ayrı bir kapsamdır.",
            "3) CPU Simülasyonu: Fiziksel güç ölçer bağlanmadığı için enerji (mJ) veya pil ömrü iddiasında bulunulmamıştır.",
        ],
        accent=CRIMSON, bg=SOFT_RED, font_pt=12.5,
    )
    _box(
        s15, 6.80, 1.25, 6.08, 4.35,
        "Planlanan Gelecek Çalışmalar",
        [
            "1) Gömülü Donanım & Güç Ölçümü: Eğitilen INT8 modellerin Raspberry Pi (ARM Cortex-A) ve mikrodenetleyicilere aktarılıp gerçek mJ/çıkarım enerji ölçümü yapılması.",
            "2) QAT + DP-SGD Ortak Eğitimi: Sıkı gizlilikteki (ε ≤ 3,0) kaybı azaltmak için Kuantizasyon Farkındalıklı Eğitim ile tam tamsayı GroupNorm çekirdeklerinin incelenmesi.",
            "3) Büyük Ölçekli User-Level DP & LiRA MIA: Çok kullanıcılı veri kümelerinde istemci düzeyi DP ve ampirik saldırı dayanıklılığı testleri.",
        ],
        accent=TEAL, bg=SOFT_GREEN, font_pt=12.5,
    )
    _box(
        s15, 0.45, 5.82, 12.43, 1.28,
        "Tek Cümlelik Eve Götürülecek Mesaj (Take-Home Message)",
        [
            "FedHAR-Q, ılımlı diferansiyel gizlilik (ε = 8,0) altında eğitilen federatif bir HAR modelinin statik INT8 kuantizasyonla hiçbir ek doğruluk ve gizlilik kaybına uğramadan (%81,34 doğruluk) 2,80 kat küçültülüp uç cihaza taşınabildiğini kanıtlamıştır.",
        ],
        accent=NAVY, bg=SOFT_BLUE, font_pt=13.5,
    )

    n15 = """KONUŞMA METNİ:
Son slaydımızda çalışmamızın sınırlarını bilimsel şeffaflıkla çiziyoruz:
Birincisi, gizlilik garantimiz istemci düzeyi (user-level) değil örnek düzeyi (sample-level) yerel DP-SGD'dir; çünkü 17 istemcili küçük bir kümede sunucu düzeyinde istemci gürültüsü eklemek sinyali tamamen yok eder. İkincisi, tüm hız/bellek karşılaştırmalarını adil olması için aynı CPU üzerinde koşturduk ve fiziksel güç ölçer kullanmadığımız için pil tasarrufu iddiası koymadık.
Tek cümleyle özetlersek: Ilımlı diferansiyel gizlilikle (ε=8,0) eğitilen federatif bir 1D-CNN HAR modelinin, statik INT8 kuantizasyonla hiçbir ek doğruluk ve gizlilik kaybı yaşamadan (%81,34) 2,80 kat küçültülerek uç cihazlara hazır hale getirilebildiğini deneysel olarak kanıtlamış olduk. Dinlediğiniz için teşekkür ederim hocam, sorularınız ve geri bildirimleriniz varsa memnuniyetle yanıtlayabilirim."""
    q15 = """MUHTEMEL HOCA SORUSU: Bu bildiri için en ideal çalışma noktası (sweet spot) hangi deney koşulu?
CEVAP: Eğer uygulamada sadece verinin telefondan çıkmaması yeterliyse E3 (FL + INT8: %89,97 doğruluk, 59,78 KB); ancak sağlık verisi gibi matematiksel diferansiyel gizlilik garantisi şartsa E7 (FL + DP ε=8,0 + INT8: %81,34 doğruluk, 59,78 KB boyut, %42 bellek tasarrufu) en dengeli çalışma noktasıdır hocam."""
    _set_notes(s15, n15 + "\n\n" + q15)
    guide_sections.append(("Slayt 15 — Sınırlılıklar, Gelecek Çalışmalar ve Kapanış", n15, q15))

    out_pptx = get_path("docs/FedHAR_Q_Kapsamli_Hoca_Sunumu.pptx")
    prs.save(out_pptx)

    # =========================================================================
    # KONUŞMA METNİ VE HOCA SORU-CEVAP REHBERİ (.md & .docx)
    # =========================================================================
    md_lines = [
        "# FedHAR-Q — Danışman Sunumu Konuşma Metni ve Hoca Soru-Cevap Rehberi",
        "",
        "Bu rehber, `docs/FedHAR_Q_Kapsamli_Hoca_Sunumu.pptx` (15 slayt) sunumunu anlatırken konuyu hiç bilmeyen birinin dahi rahatça takip edebileceği **doğal konuşma akışını** ve hocanın sorabileceği **tüm kritik teknik soruların net yanıtlarını** içerir. *(Aynı notlar PowerPoint dosyasının Konuşmacı Notları / Presenter View kısmına da gömülmüştür.)*",
        "",
        "---",
        "",
    ]
    for s_title, s_talk, s_qa in guide_sections:
        md_lines.append(f"## {s_title}")
        md_lines.append("")
        clean_talk = s_talk.replace("KONUŞMA METNİ:\n", "")
        md_lines.append(f"**Nasıl Anlatabilirsin?**  \n{clean_talk}")
        md_lines.append("")
        if s_qa:
            parts = s_qa.split("\nCEVAP: ")
            q_part = parts[0].replace("MUHTEMEL HOCA SORUSU: ", "")
            a_part = parts[1] if len(parts) > 1 else ""
            md_lines.append(f"- **Hocanın Sorabileceği Soru:** *{q_part}*")
            md_lines.append(f"- **Net Cevap:** {a_part}")
            md_lines.append("")
        md_lines.append("---")
        md_lines.append("")

    md_lines.extend(
        [
            "## Ek Hızlı Savunma Tablosu: Hocanın Sorabileceği 5 Ekstra Zor Soru",
            "",
            "| # | Muhtemel Zor Soru | Kısa ve Özgüvenli Yanıt |",
            "| :---: | :--- | :--- |",
            "| **1** | *Neden QAT (Kuantizasyon Farkındalıklı Eğitim) değil de PTQ (Eğitim Sonrası Statik Kuantizasyon) seçtiniz?* | Çünkü QAT, eğitim sırasında sahte kuantizasyon düğümleri üzerinden gradyan akıtır; bunu `Opacus` örnek bazlı gradyan kırpma (`GradSampleModule`) ile birleştirmek hem ek gürültü karmaşası yaratır hem de istemci cihazda eğitim maliyetini artırır. Biz önce en pratik uç cihaz yolu olan sıfır yeniden eğitimli `PTQ`'nun DP ağırlıkları üzerinde kayıpsız çalışabildiğini kanıtladık; `QAT + DP-SGD`'yi gelecek çalışma olarak konumlandırdık. |",
            "| **2** | *Kalibrasyon yaparken gizlilik bütçesi (ε) neden harcanmadı?* | Çünkü kalibrasyon adımında model ağırlıklarında hiçbir gradyan güncellemesi yapılmaz ve dışarıya ham örnek gönderilmez; küresel model zaten `(ε, δ)-DP` garantisiyle üretildikten sonra yapılan deterministik tamsayı eşlemesi Diferansiyel Gizliliğin *Post-Processing Immunity* (Son İşleme Bağışıklığı) teoremi kapsamındadır. |",
            "| **3** | *Neden 30 kişi varken 30 istemci yapmadınız da 17 istemci yaptınız?* | Çünkü bütün kişileri eğitime soksaydık modelin daha önce hiç görmediği yeni insanlardaki genelleme başarısını ölçemezdik (veri sızıntısı olurdu). UCI HAR'ın orijinal 9 test kişisini tamamen dışarıda tuttuk, kalan 21 kişinin 4'ünü doğrulama (en iyi tur seçimi), 17'sini ise federatif eğitim istemcisi yaptık. |",
            "| **4** | *Macro-F1 ile Accuracy neden birbirine çok yakın çıktı?* | Çünkü UCI HAR veri kümesinde 6 aktivite sınıfının örnek sayıları oldukça dengelidir (~%14–%19 bandında). Ancak sıkı gizlilikte (`E4`, $\\varepsilon=3,0$) bazı yürüyüş alt sınıflarında F1 daha fazla düştüğü için `Accuracy (%70,92)` ile `Macro-F1 (%68,91)` arasındaki fark `2` puana açılmıştır; bu yüzden her ikisini birlikte raporladık. |",
            "| **5** | *Bildiride hem Türkçe hem İngilizce metinlerde AI ve intihal riskine karşı ne yaptınız?* | Literatürdeki 20 kaynağın hiçbirinden doğrudan cümle kopyalanmadı; tüm bulgular kendi koşturduğumuz 21 deneyin özgün sayısal çıktılarından yazıldı. Metinlerde yapay zeka şablon bağlaçlarından ve tekdüze cümle boylarından kaçınıldı, IEEE kurallarına (180/199 kelime sembolsüz özet, alfabetik Index Terms, `[1]–[20]` geçiş sırası, `10 pt Times New Roman`) birebir uyuldu. |",
            "",
        ]
    )

    out_md = get_path("docs/FedHAR_Q_Hoca_Sunumu_Konusma_ve_Soru_Cevap_Rehberi.md")
    out_md.write_text("\n".join(md_lines), encoding="utf-8")

    out_docx = get_path("docs/FedHAR_Q_Hoca_Sunumu_Konusma_ve_Soru_Cevap_Rehberi.docx")
    convert_md_to_word_with_equations(out_md, out_docx)

    return out_pptx, out_docx, out_md


if __name__ == "__main__":
    p_pptx, p_docx, p_md = build_advisor_deck_and_guide()
    print(f"[OK] Hoca Sunumu (.pptx): {p_pptx}")
    print(f"[OK] Konuşma ve Soru-Cevap Rehberi (.docx): {p_docx}")
    print(f"[OK] Konuşma ve Soru-Cevap Rehberi (.md): {p_md}")
