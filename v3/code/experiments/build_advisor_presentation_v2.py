r"""
FedHAR-Q v2 Kapsamlı Danışman (Hoca) Sunumu ve Konuşma / Soru-Cevap Rehberi Üreticisi
(`v2/code/experiments/build_advisor_presentation_v2.py`).

Özellikler:
- Kök `docs/` klasöründeki v1 dosyalarına kesinlikle dokunmaz; tüm çıktıları `v2/docs/` altına yazar:
  1. `v2/docs/FedHAR_Q_v2_Kapsamli_Sunum.pptx` (16 slayt, 16:9, Akademik Kırmızı/Bordo Tema)
  2. `v2/docs/FedHAR_Q_v2_Kapsamli_Sunum_Konusma_ve_Soru_Cevap_Rehberi.docx`
  3. `v2/docs/FedHAR_Q_v2_Kapsamli_Sunum_Konusma_ve_Soru_Cevap_Rehberi.md`
- Konuyu sıfırdan net görsel kartlarla anlatır, yazıya boğulmaz; aynı zamanda danışmanın
  istediği 4 v2 revizyonunu (val_proxy Δε=0 kalibrasyon denetimi, 17 istemci Poisson RDP ε_k
  doğrulaması + 5 tohum = 35 koşu, E1–E7 Confusion Matrix ve dinamik/statik aktivite keşfi,
  2 sütunlu TR/EN IEEE bildirileri) tüm kanıt grafik ve tablolarıyla sunar.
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

# Görsel Tema Renkleri (Akademik Kırmızı / Bordo Ana Tema — Mavi Yok)
NAVY = RGBColor(115, 18, 28)        # #73121C Koyu akademik bordo (üst bantlar & kapak)
RED_MAIN = RGBColor(198, 34, 46)    # #C6222E Ana kırmızı vurgu
ANTHRACITE = RGBColor(62, 66, 75)   # #3E424B Antrasit kontrast
AMBER = RGBColor(180, 83, 9)        # #B45309 Kehribar/turuncu vurgu
CRIMSON = RGBColor(153, 27, 27)     # #991B1B Koyu tuğla kırmızısı vurgu
GREEN = RGBColor(21, 128, 61)       # #15803D Yeşil onay
SLATE_BG = RGBColor(249, 246, 246)  # #F9F6F6 Sıcak açık gri kart içi
SOFT_ROSE = RGBColor(253, 242, 243) # #FDF2F3 Açık gül/kırmızı kart zemini
SOFT_GREEN = RGBColor(236, 250, 240)
SOFT_AMBER = RGBColor(254, 245, 231)
SOFT_RED = RGBColor(252, 232, 234)
DARK = RGBColor(32, 28, 30)
MUTED = RGBColor(100, 88, 92)
WHITE = RGBColor(255, 255, 255)


def _set_notes(slide, notes_text: str) -> None:
    slide.notes_slide.notes_text_frame.text = notes_text.strip()


def _header(slide, title: str, subtitle: str, idx: int, total: int = 16) -> None:
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.96))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()

    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0.96), Inches(13.333), Inches(0.05))
    line.fill.solid()
    line.fill.fore_color.rgb = RED_MAIN
    line.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.45), Inches(0.11), Inches(11.5), Inches(0.8))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p1 = tf.paragraphs[0]
    p1.text = title
    p1.font.name = "Calibri"
    p1.font.size = Pt(21.5)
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
    accent: RGBColor = RED_MAIN,
    bg: RGBColor = SLATE_BG,
    font_pt: float = 13.5,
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

    top_strip = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(0.44)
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
    sp.font.size = Pt(font_pt + 0.8)
    sp.font.bold = True
    sp.font.color.rgb = WHITE

    tb = slide.shapes.add_textbox(
        Inches(left + 0.17), Inches(top + 0.52), Inches(width - 0.34), Inches(height - 0.60)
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
        p.space_after = Pt(6)


def _kpi_badge(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    big_value: str,
    label: str,
    sub: str,
    accent: RGBColor = RED_MAIN,
    bg: RGBColor = SOFT_ROSE,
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
        Inches(left + 0.12), Inches(top + 0.10), Inches(width - 0.24), Inches(height - 0.20)
    )
    tf = tb.text_frame
    tf.word_wrap = True
    p1 = tf.paragraphs[0]
    p1.alignment = PP_ALIGN.CENTER
    p1.text = big_value
    p1.font.name = "Calibri"
    p1.font.size = Pt(26)
    p1.font.bold = True
    p1.font.color.rgb = accent
    p1.space_after = Pt(2)

    p2 = tf.add_paragraph()
    p2.alignment = PP_ALIGN.CENTER
    p2.text = label
    p2.font.name = "Calibri"
    p2.font.size = Pt(13.5)
    p2.font.bold = True
    p2.font.color.rgb = NAVY
    p2.space_after = Pt(3)

    p3 = tf.add_paragraph()
    p3.alignment = PP_ALIGN.CENTER
    p3.text = sub
    p3.font.name = "Calibri"
    p3.font.size = Pt(11.2)
    p3.font.color.rgb = MUTED


def _arrow_right(slide, left: float, top: float, width: float = 0.40, height: float = 0.36) -> None:
    arr = slide.shapes.add_shape(
        MSO_SHAPE.RIGHT_ARROW, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    arr.fill.solid()
    arr.fill.fore_color.rgb = RED_MAIN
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
    font_pt: float = 11.5,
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


def build_advisor_deck_v2() -> Tuple[Path, Path, Path]:
    fig_dir = get_path("paper/figures")
    out_dir = get_path("docs")
    out_dir.mkdir(parents=True, exist_ok=True)

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    TOTAL = 16

    guide_sections: List[Tuple[str, str, str]] = []

    # =========================================================================
    # SLAYT 1: KAPAK
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    bg = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = NAVY
    bg.line.fill.background()

    accent_bar = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.85), Inches(1.10), Inches(0.12), Inches(3.90))
    accent_bar.fill.solid()
    accent_bar.fill.fore_color.rgb = RGBColor(239, 68, 68)
    accent_bar.line.fill.background()

    tag = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.2), Inches(1.10), Inches(5.8), Inches(0.46))
    tag.fill.solid()
    tag.fill.fore_color.rgb = RGBColor(148, 24, 36)
    tag.line.color.rgb = RGBColor(248, 165, 170)
    tp = tag.text_frame.paragraphs[0]
    tp.alignment = PP_ALIGN.CENTER
    tp.text = "KAPSAMLI PROJE SUNUMU (v2 REVİZYONU) — DENEYLER VE IEEE BİLDİRİ"
    tp.font.name = "Calibri"
    tp.font.size = Pt(12)
    tp.font.bold = True
    tp.font.color.rgb = RGBColor(254, 226, 226)

    tb1 = s1.shapes.add_textbox(Inches(1.2), Inches(1.75), Inches(11.2), Inches(3.25))
    tf1 = tb1.text_frame
    tf1.word_wrap = True
    p1 = tf1.paragraphs[0]
    p1.text = "Federatif İnsan Aktivite Tanımada Diferansiyel Gizlilik ve Kuantizasyonun Birlikte Etkisi"
    p1.font.name = "Calibri"
    p1.font.size = Pt(31)
    p1.font.bold = True
    p1.font.color.rgb = WHITE
    p1.space_after = Pt(10)

    p2 = tf1.add_paragraph()
    p2.text = "Evaluating the Joint Impact of Differential Privacy and Quantization on Federated Human Activity Recognition"
    p2.font.name = "Calibri"
    p2.font.size = Pt(16.5)
    p2.font.italic = True
    p2.font.color.rgb = RGBColor(254, 205, 211)
    p2.space_after = Pt(14)

    p3 = tf1.add_paragraph()
    p3.text = "Rümeysa Gökçe  |  Bilgisayar Mühendisliği Bölümü, Süleyman Demirel Üniversitesi"
    p3.font.name = "Calibri"
    p3.font.size = Pt(15)
    p3.font.color.rgb = RGBColor(248, 236, 237)

    cards_1 = [
        ("Saf Post-Processing", "Ayrık val_proxy INT8\nKalibrasyonu (Δε = 0)"),
        ("17/17 İstemci RDP", "Gerçek Poisson DP-SGD\nδ = 10⁻⁴ << 1/n_k Doğrulandı"),
        ("5 Tohum = 35 Koşu", "7 Koşul × 5 Seed +\nE1–E7 Confusion Matrix"),
        ("2,80× Küçülme & Bildiri", "59,80 KB INT8 + TR & EN\n2 Sütunlu IEEE Bildirisi"),
    ]
    for i, (ct, cv) in enumerate(cards_1):
        cx = 0.85 + i * 2.98
        cb = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(cx), Inches(5.38), Inches(2.78), Inches(1.45))
        cb.fill.solid()
        cb.fill.fore_color.rgb = RGBColor(142, 22, 34)
        cb.line.color.rgb = RGBColor(252, 211, 77) if i == 0 else RGBColor(248, 165, 170)
        ctf = cb.text_frame
        ctf.word_wrap = True
        cp1 = ctf.paragraphs[0]
        cp1.alignment = PP_ALIGN.CENTER
        cp1.text = ct
        cp1.font.name = "Calibri"
        cp1.font.size = Pt(14.5)
        cp1.font.bold = True
        cp1.font.color.rgb = RGBColor(253, 230, 138) if i == 0 else RGBColor(254, 215, 215)
        cp2 = ctf.add_paragraph()
        cp2.alignment = PP_ALIGN.CENTER
        cp2.text = cv
        cp2.font.name = "Calibri"
        cp2.font.size = Pt(12)
        cp2.font.color.rgb = WHITE

    n1 = """KONUŞMA METNİ:
Hocam merhaba, bugünkü sunumumda ilk çalışmamızı hiç bozmadan ayrı bir v2 paketinde tamamladığımız tüm revizyonları, 5 tohumlu 35 deney koşusunun bulgularını, kalibrasyon gizlilik denetimini, 17 istemcinin bireysel epsilon doğrulamalarını, E1–E7 karmaşıklık matrislerini ve 2 sütunlu Türkçe/İngilizce IEEE bildirilerimizi adım adım paylaşacağım."""
    _set_notes(s1, n1)
    guide_sections.append(("Slayt 1 — Kapak ve v2 Özeti", n1, ""))

    # =========================================================================
    # SLAYT 2: HAR NEDİR VE PROBLEM TANIMI
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    _header(
        s2,
        "1. Temel Problem: İnsan Aktivite Tanıma (HAR) ve Mahremiyet Açmazı",
        "Akıllı telefon sensörlerinden hareket sınıflandırma ve merkezi veri toplamanın riskleri",
        2, TOTAL,
    )
    steps_s2 = [
        ("1. Giyilebilir Sensör", ["Beldeki akıllı telefon", "3 eksen İvme + Jiroskop", "50 Hz örnekleme hızı"], RED_MAIN, SOFT_ROSE),
        ("2. Kayan Pencere", ["2,56 sn zaman kesitleri", "%50 örtüşmeli akış", "9 kanal × 128 okuma"], ANTHRACITE, SLATE_BG),
        ("3. Hafif 1D-CNN", ["El yapımı özellik yok", "Doğrudan ham sinyalden öğrenen kompakt ağ"], AMBER, SOFT_AMBER),
        ("4. 6 Hareket Sınıfı", ["3 Dinamik: Yürüme, Merdiven İniş / Çıkış", "3 Statik: Oturma, Ayakta, Uzanma"], GREEN, SOFT_GREEN),
    ]
    for i, (st, slines, col, sbg) in enumerate(steps_s2):
        bx = 0.45 + i * 3.18
        _box(s2, bx, 1.30, 2.76, 2.65, st, slines, accent=col, bg=sbg, font_pt=13.2, center_title=True)
        if i < 3:
            _arrow_right(s2, bx + 2.81, 2.45, 0.32, 0.32)

    _box(
        s2, 0.45, 4.25, 6.05, 2.80,
        "Uygulama Motivasyonu",
        [
            "Yaşlı bireylerde düşme tespiti ve uzaktan klinik izleme [1]–[3]",
            "Fizik tedavi ve rehabilitasyon takibi",
            "Giyilebilir uç cihazlarda düşük bellekli gerçek zamanlı çıkarım",
        ],
        accent=NAVY, bg=SLATE_BG, font_pt=13.8,
    )
    _box(
        s2, 6.80, 4.25, 6.08, 2.80,
        "Geleneksel Merkezi Yaklaşımın Açmazı",
        [
            "Yüksek doğruluklu klasik derin ağlar tüm kullanıcıların ham hareket serilerini tek bir sunucuda toplar [2], [3].",
            "Sürekli hareket kaydı yürüyüş imzasını ve yaşam rutinini ifşa eder; uç donanımlar ise büyük FP32 modelleri taşıyamaz [4].",
        ],
        accent=CRIMSON, bg=SOFT_RED, font_pt=13.8,
    )
    n2 = """KONUŞMA METNİ:
Problemi kısaca hatırlatırsak: UCI HAR veri kümesinde beldeki akıllı telefon saniyede 50 okuma alarak 9 kanallı ve 128 zaman adımlı pencereler üretir. Hedefimiz 3'ü dinamik yürüyüş, 3'ü statik duruş olan 6 aktiviteyi sınıflandırmaktır. Ancak ham sinyalleri merkeze toplamak kişisel yürüyüş imzasını ifşa ederken, giyilebilir uç cihazların dar RAM/Flash kapasitesi model sıkıştırmayı zorunlu kılar."""
    q2 = """MUHTEMEL HOCA SORUSU: Neden hazır 561 özniteliği değil de 9 kanallı ham sinyali kullandık?
CEVAP: 561 öznitelik cihaz üzerinde ek sinyal işleme gerektirir; biz uçtan uca ham sensör penceresinden (9×128) öğrenen bir 1D-CNN ağının hem DP gürültüsüne hem INT8 kuantizasyona davranışını ölçtük."""
    _set_notes(s2, n2 + "\n\n" + q2)
    guide_sections.append(("Slayt 2 — HAR Problemi ve Mahremiyet Açmazı", n2, q2))

    # =========================================================================
    # SLAYT 3: BİRLEŞTİRİLEN 3 TEKNOLOJİ VE LİTERATÜR BOŞLUĞU
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    _header(
        s3,
        "2. Birleştirilen Üç Teknoloji, Literatür Boşluğu ve Araştırma Soruları",
        "20 akademik kaynak taramasıyla konumlandırılan FedHAR-Q çerçevesi",
        3, TOTAL,
    )
    cols_s3 = [
        (
            "1. Federatif Öğrenme (FL)",
            RED_MAIN, SOFT_ROSE,
            [
                "Ham veri telefondan çıkmaz; 17 istemci yerel eğitim yapar (Flower FedAvg) [5], [8].",
                "Literatürdeki FL-HAR çalışmaları [4], [7] resmi DP ve INT8 çıkarımı birlikte içermez.",
            ],
        ),
        (
            "2. Poisson DP-SGD & RDP",
            CRIMSON, SOFT_RED,
            [
                "Paylaşılan ağırlıklardan sızıntıyı önlemek için örnek gradyanları C=2,0'da kırpılıp Gauss gürültüsü eklenir [9], [12].",
                "İstemci bazlı gizlilik kaybı Rényi DP (RDP) ile sıkı biçimde izlenir [10].",
            ],
        ),
        (
            "3. Saf Post-Processing INT8",
            ANTHRACITE, SLATE_BG,
            [
                "FP32 model, gizli eğitim verisine yeniden erişmeden statik INT8'e sıkıştırılır [14]–[16].",
                "Mevcut DP+Kuantizasyon makaleleri [17]–[20] yalnızca görüntüde uplink gradyanlarını sıkıştırır.",
            ],
        ),
    ]
    for i, (ct, acc, sbg, clines) in enumerate(cols_s3):
        _box(s3, 0.45 + i * 4.22, 1.25, 3.98, 3.40, ct, clines, accent=acc, bg=sbg, font_pt=13.0)

    _box(
        s3, 0.45, 4.85, 12.42, 2.25,
        "Yanıtladığımız 3 Araştırma Sorusu (RQ1 – RQ3)",
        [
            "RQ1: Sıkı (ε₁ = 3,0) ve ılımlı (ε₂ = 8,0) DP bütçeleri genel doğruluğu ile dinamik ve statik hareket gruplarını nasıl etkiler?",
            "RQ2: Gizli eğitim verisine dokunmayan (Δε = 0) statik FP32 → INT8 dönüşümü, DP gürültülü modellerde yıkıcı kayıp yaratır mı?",
            "RQ3: Uç cihazda doğruluk, disk boyutu (KB), tepe bellek (KB) ve gecikme (ms) arasında nasıl bir pratik denge kurulur?",
        ],
        accent=NAVY, bg=SOFT_AMBER, font_pt=13.2,
    )
    n3 = """KONUŞMA METNİ:
20 makalelik literatür taramamızda iki net uç gördük: Federatif HAR makaleleri DP ve INT8'i birleştirmiyor; kuramsal DP+kuantizasyon makaleleri ise görüntü kümelerinde sadece eğitim sırasındaki haberleşme gradyanlarını sıkıştırıyor. Biz ise Rényi muhasebeli DP-SGD ile eğitilmiş federatif bir 1D-CNN HAR modelinin uç cihaz çıkarımı için statik INT8'e dönüştürüldüğündeki davranışını RQ1, RQ2 ve RQ3 ekseninde inceledik."""
    q3 = """MUHTEMEL HOCA SORUSU: Kairouz vd. [6] açık problemi bizim çalışmamıza nasıl bağlanıyor?
CEVAP: Kairouz vd. sürekli Gauss DP gürültüsü ile ayrık tamsayı nicemlemesinin üst üste bindiğinde hata birikimi yaratıp yaratmayacağını açık problem olarak tanımlıyor; biz bunu giyilebilir sensör zaman serilerinde uç cihaz çıkarımı için deneysel olarak yanıtladık."""
    _set_notes(s3, n3 + "\n\n" + q3)
    guide_sections.append(("Slayt 3 — Üç Teknoloji, Literatür Boşluğu ve RQ1–RQ3", n3, q3))

    # =========================================================================
    # SLAYT 4: YENİ SLAYT — DANIŞMAN GERİ BİLDİRİMLERİ VE v1 -> v2 REVİZYON ÖZETİ
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    _header(
        s4,
        "3. Değerlendirmeniz Sonrası Yapılan 4 Temel v2 İyileştirmesi",
        "İlk çalışma (v1) %100 korunarak izole v2/ paketinde tamamlanan metodolojik yükseltmeler",
        4, TOTAL,
    )
    rev_boxes = [
        (
            "1) INT8 Kalibrasyon Gizlilik Düzeltmesi",
            RED_MAIN, SOFT_ROSE,
            [
                "Sorun: Kalibrasyonda gizli D_train verisine tekrar bakılması kuramsal ölçek sızıntısı yaratabilirdi.",
                "v2 Çözümü: Kalibrasyon 4 kişilik ayrık doğrulama/vekil kümesine (val_proxy) taşındı (D_train erişimi = 0, Δε_PTQ = 0!).",
                "Denetim: val_proxy, verisiz N(0,1) ve train_private protokolleri 45 dönüşümle kıyaslandı.",
            ],
        ),
        (
            "2) 17 İstemci Bazlı ε_k & Poisson DP",
            CRIMSON, SOFT_RED,
            [
                "Gerçek Opacus DPDataLoader (Poisson örnekleme) ve sabit beklenen yığın paydası (B_k*) kuruldu.",
                "17 istemcinin tamamında δ = 10⁻⁴ << 1/n_k (24,5× – 35,6× güvenlik payı) doğrulandı.",
                "170/170 istemci-tohum kaydında sıfır bütçe aşımı kanıtlandı.",
            ],
        ),
        (
            "3) Tohum Sayısı: 3 → 5 (35 Koşu)",
            AMBER, SOFT_AMBER,
            [
                "Stokastik DP gürültü varyansını daha güvenilir ölçmek için tohum kümesi {42, 123, 999, 2024, 777} yapıldı.",
                "7 koşul × 5 tohum = 35 bağımsız model eğitimi ve değerlendirmesi tamamlandı.",
                "19/19 otomatik birim testi (pytest) %100 geçti.",
            ],
        ),
        (
            "4) E1–E7 Confusion Matrix & Bildiri",
            GREEN, SOFT_GREEN,
            [
                "7 koşulun tamamı için 14.735 tahminlik birleştirilmiş 6×6 karmaşıklık matrisleri (Şekil 5) üretildi.",
                "Statik (%85,80 sabit) vs. Dinamik (%97,8 grup içi karışma) spektral ayrımı kanıtlandı.",
                "TR ve EN 2 sütunlu IEEE A4 bildirileri güncellendi.",
            ],
        ),
    ]
    coords_4 = [(0.45, 1.25), (6.80, 1.25), (0.45, 4.25), (6.80, 4.25)]
    for (lx, ty), (rt, racc, rbg, rlines) in zip(coords_4, rev_boxes):
        _box(s4, lx, ty, 6.08, 2.80, rt, rlines, accent=racc, bg=rbg, font_pt=12.6)

    n4 = """KONUŞMA METNİ:
Hocam bir önceki sunumumuza verdiğiniz dört kritik geri bildirimin tamamını ilk çalışmamıza hiç dokunmadan v2 klasöründe hayata geçirdik:
1) INT8 kalibrasyonunda eğitim verisinin tekrar kullanılmasının DP'ye etkisini inceledik ve kalibrasyonu tamamen ayrık 4 kişilik doğrulama/vekil kümesine (val_proxy) taşıyarak ek gizlilik kaybını matematiksel olarak sıfırladık (Δε = 0).
2) Gerçek Poisson alt-örneklemesiyle 17 istemcinin her birinde bireysel ε_k ve δ << 1/n_k hesaplarını doğruladık.
3) Rastgele tohum sayısını 3'ten 5'e çıkararak 35 koşuluk tam matrisi tamamladık.
4) E1'den E7'ye tüm koşullar için 6×6 karmaşıklık matrisleri üreterek dinamik ve statik aktivitelerin DP'den neden farklı etkilendiğini nicel olarak ayrıştırdık."""
    q4 = """MUHTEMEL HOCA SORUSU: İlk 3 tohumlu sonuçlarla 5 tohumlu v2 sonuçları arasında ana hikaye değişti mi?
CEVAP: Ana bilimsel bulgularımız tamamen korundu hocam: Merkezi %93,47, gizliliksiz FL %90,02, ılımlı DP %78,52 (INT8: %78,26), sıkı DP %71,85 (INT8: %71,12). Gerçek Poisson örneklemesi ve 5 tohum sayesinde özellikle DP koşullarındaki standart sapma (%3,4–%4,8) çok daha dengeli ve savunulabilir hale geldi."""
    _set_notes(s4, n4 + "\n\n" + q4)
    guide_sections.append(("Slayt 4 — Danışman Geri Bildirimleri ve 4 Temel v2 İyileştirmesi", n4, q4))

    # =========================================================================
    # SLAYT 5: SIFIR VERİ SIZINTILI KİŞİ BAZLI PROTOKOL VE KALİBRASYON AYRIMI
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    _header(
        s5,
        "4. Sıfır Veri Sızıntılı Kişi Bazlı Ayrım ve Vekil Kalibrasyon Rolü",
        "30 katılımcının tamamen kesişimsiz üç kümeye ayrılması (S_train ∩ S_val ∩ S_test = ∅)",
        5, TOTAL,
    )
    _kpi_badge(
        s5, 0.45, 1.30, 3.95, 2.35,
        "17 Katılımcı", "Gizli FL Eğitim Kümesi (D_train)",
        "5.879 pencere  |  17 ayrı Non-IID istemci\n(281 – 408 pencere/istemci)\nDP eğitimi sonrası bir daha dokunulmaz!",
        accent=RED_MAIN, bg=SOFT_ROSE,
    )
    _kpi_badge(
        s5, 4.68, 1.30, 3.95, 2.35,
        "4 Katılımcı", "Doğrulama & Vekil Küme (D_val)",
        "1.473 pencere  |  Sunucu vekil verisi\nEn iyi tur seçimi + Statik INT8\naktivasyon kalibrasyonu (Δε = 0)",
        accent=AMBER, bg=SOFT_AMBER,
    )
    _kpi_badge(
        s5, 8.91, 1.30, 3.97, 2.35,
        "9 Katılımcı", "Kilitli Test Kümesi (D_test)",
        "2.947 pencere (5 tohumda 14.735 tahmin)\nEğitim, seçim ve kalibrasyona\nkesinlikle kapalı!",
        accent=GREEN, bg=SOFT_GREEN,
    )

    _box(
        s5, 0.45, 3.92, 12.43, 3.15,
        "✓ v2 Protokolünde Neden Hem Veri Sızıntısı Hem Gizlilik Sızıntısı Sıfırdır?",
        [
            "1) Kişi Düzeyinde Ayrım: %50 örtüşen komşu pencereler asla farklı kümelere bölünmez; model kişinin yürüyüşünü ezberleyemez.",
            "2) Sızıntısız Z-Skor Normalizasyonu: 9 kanalın μ_c ve σ_c değerleri yalnızca 17 eğitim katılımcısından hesaplanmıştır.",
            "3) Saf Post-Processing INT8 Kalibrasyonu (val_proxy): Statik INT8 aktivasyon ölçekleri (scale/zero-point), 17 istemcinin korunan D_train verisine hiç dokunmadan 4 kişilik ayrık D_val vekil kümesinden (20 mini-yığın) çıkarılır; böylece DP garantisi %100 korunur.",
        ],
        accent=NAVY, bg=SLATE_BG, font_pt=13.3,
    )
    n5 = """KONUŞMA METNİ:
Veri protokolümüzde 30 katılımcı tamamen kişi düzeyinde üçe ayrılmıştır: 17 kişi gizli federatif istemcilerimizi, 4 kişi sunucu tarafındaki halka açık küçük doğrulama/vekil kümesini, 9 kişi ise kilitli test kümesini oluşturur. v2'de bu 4 kişilik ayrık D_val kümesi çok kritik bir görev üstleniyor: DP eğitimi bittikten sonra INT8 aktivasyon kalibrasyonu bu ayrık vekil küme üzerinde yapıldığı için ne 17 istemcinin gizli verisine yeniden dokunuluyor ne de 9 kişilik test kümesine sızıntı oluyor."""
    q5 = """MUHTEMEL HOCA SORUSU: Gerçek hayatta sunucu bu 4 kişilik D_val vekil verisini nereden bulur?
CEVAP: Federatif sistemlerde (ör. Google/Apple dağıtımlarında) sunucu tarafında kullanıcı mahremiyetine tabi olmayan, gönüllü test kullanıcılarından veya açık veri kümelerinden alınmış çok küçük bir referans/proxy veri kümesi standart olarak bulunur hocam. Üstelik biz hiçbir insan verisi kullanmayan sentetik N(0,1) gürültüsüyle kalibrasyonu da test ettik ve onun bile çalıştığını gösterdik!"""
    _set_notes(s5, n5 + "\n\n" + q5)
    guide_sections.append(("Slayt 5 — Sıfır Sızıntılı Kişi Bazlı Ayrım ve Vekil Kalibrasyon", n5, q5))

    # =========================================================================
    # SLAYT 6: ORTAK AĞ MİMARİSİ (FedHAR1DCNN)
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    _header(
        s6,
        "5. Ortak Hafif Ağ Mimarisi: FedHAR1DCNN (41.286 Parametre)",
        "Merkezi, FL, Poisson DP-SGD ve Statik INT8 koşullarının tamamında özdeş omurga",
        6, TOTAL,
    )
    arch_blocks = [
        ("Girdi + Kapı", ["(9 × 128)", "QuantStub()"], NAVY, SLATE_BG),
        ("Blok 1 (1.536)", ["Conv1d(9→32, k=5)", "GroupNorm(8, 32)", "ReLU + MaxPool(2)"], RED_MAIN, SOFT_ROSE),
        ("Blok 2 (10.432)", ["Conv1d(32→64, k=5)", "GroupNorm(8, 64)", "ReLU + MaxPool(2)"], RED_MAIN, SOFT_ROSE),
        ("Blok 3 (12.480)", ["Conv1d(64→64, k=3)", "GroupNorm(8, 64)", "AdaptiveAvgPool(4)"], ANTHRACITE, SLATE_BG),
        ("Başlık (16.838)", ["Linear(256→64→6)", "Dropout(0,2)", "DeQuantStub()"], GREEN, SOFT_GREEN),
    ]
    for i, (bt, blines, col, sbg) in enumerate(arch_blocks):
        bx = 0.40 + i * 2.55
        _box(s6, bx, 1.25, 2.25, 2.25, bt, blines, accent=col, bg=sbg, font_pt=12.0, center_title=True)
        if i < 4:
            _arrow_right(s6, bx + 2.28, 2.22, 0.24, 0.30)

    _box(
        s6, 0.40, 3.80, 4.00, 3.25,
        "1) Örnek-İçi GroupNorm(8)",
        [
            "BatchNorm yığındaki örnekleri karıştırıp tekil örnek gradyan duyarlılığını bozar [12].",
            "GroupNorm her pencereyi kendi içinde normalize eder ve aktivasyon aralığını INT8 için dengeler.",
        ],
        accent=CRIMSON, bg=SOFT_RED, font_pt=13.0,
    )
    _box(
        s6, 4.65, 3.80, 4.00, 3.25,
        "2) Kompakt Boyut (d = 41.286)",
        [
            "İzotropik DP gürültüsünün beklenen kare normu (d · σ² · C²) parametre sayısıyla doğrusal büyür [9].",
            "41K parametreli kompakt yapı gürültü enerjisini sınırlayarak küçük istemcilerde yakınsamayı korur.",
        ],
        accent=RED_MAIN, bg=SOFT_ROSE, font_pt=13.0,
    )
    _box(
        s6, 8.90, 3.80, 4.03, 3.25,
        "3) AdaptiveAvgPool1d(4)",
        [
            "Zaman eksenini tek ortalamaya çökertmek yerine 4 ardışık bölgeye (64×4 = 256) özetler.",
            "Yürüyüş ve merdiven sınıflarının adım fazı geçişlerini sınıflandırıcıya taşır.",
        ],
        accent=GREEN, bg=SOFT_GREEN, font_pt=13.0,
    )
    n6 = """KONUŞMA METNİ:
Tüm deney koşullarında mimari farkından kaynaklanacak hiçbir sapma olmaması için 41.286 parametreli tek bir ortak ağ kullandık: BatchNorm yerine DP uyumlu GroupNorm(8), gürültü normunu sınırlayan kompakt parametre boyutu ve adım fazını koruyan 4 bölgeli AdaptiveAvgPool1d."""
    q6 = """MUHTEMEL HOCA SORUSU: INT8 modunda GroupNorm katmanı nasıl çalışıyor?
CEVAP: PyTorch CPU tamsayı motorunda yerleşik INT8 GroupNorm çekirdeği olmadığı ve GroupNorm ağırlıklara katlanamadığı için her GroupNorm katmanını ince bir DeQuantStub → GroupNorm → QuantStub köprüsüyle sardık; evrişim ve doğrusal katmanların tamamı ise saf INT8 koşuyor."""
    _set_notes(s6, n6 + "\n\n" + q6)
    guide_sections.append(("Slayt 6 — Ortak FedHAR1DCNN Mimarisi", n6, q6))

    # =========================================================================
    # SLAYT 7: MATEMATİKSEL BORU HATTI (POISSON DP-SGD + SABİT PAYDA + VAL_PROXY)
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    _header(
        s7,
        "6. v2 Matematiksel Boru Hattı: Poisson DP-SGD ve Saf Son İşleme INT8",
        "Teorik Rényi DP varsayımlarıyla %100 örtüşen eğitim ve sıkıştırma akışı",
        7, TOTAL,
    )
    pipe_s7 = [
        (
            "1. Flower FedAvg",
            RED_MAIN, SOFT_ROSE,
            [
                "K = 17 İstemci (%100 katılım)",
                "R = 30 Tur, E = 2 Yerel Epoch",
                "n_k / N_train ağırlıklı birleştirme",
                "Toplam iletişim: 160,64 MB",
            ],
        ),
        (
            "2. Poisson DP-SGD",
            CRIMSON, SOFT_RED,
            [
                "Opacus DPDataLoader (q_k = 1/|B_k|)",
                "reduction='sum' + Sabit beklenen payda B_k* = round(q_k · n_k)",
                "L2 kırpma C = 2,0 + Gauss gürültüsü",
            ],
        ),
        (
            "3. Bireysel RDP Muhasebe",
            AMBER, SOFT_AMBER,
            [
                "Her istemci k için ayrı RDPAccountant",
                "δ = 10⁻⁴ << 1/n_k (min 24,5× pay)",
                "Adım sayısı T_k ∈ {300, 360, 420} için istemciye özel σ_k kalibrasyonu",
            ],
        ),
        (
            "4. val_proxy INT8 PTQ",
            GREEN, SOFT_GREEN,
            [
                "Ağırlık: Kanal simetrik (qint8)",
                "Aktivasyon: Ayrık D_val üzerinde HistogramObserver (quint8)",
                "D_train erişimi = 0 → Δε_PTQ = 0!",
            ],
        ),
    ]
    for i, (pt, col, sbg, plines) in enumerate(pipe_s7):
        px = 0.40 + i * 3.18
        _box(s7, px, 1.28, 2.86, 3.85, pt, plines, accent=col, bg=sbg, font_pt=12.6)
        if i < 3:
            _arrow_right(s7, px + 2.90, 3.00, 0.25, 0.32)

    _box(
        s7, 0.40, 5.38, 12.50, 1.68,
        "Kritik Teknik Detay: Poisson Örneklemesinde Neden Sabit Payda (B_k*) Zorunludur?",
        [
            "Poisson örneklemesinde her adımda gelen yığın boyutu |B_t| rastgele değişir. Gradyan toplamını o anki |B_t|'ye bölmek yığın boyutu üzerinden komşu veri kümeleri arasında bilgi sızdırır. Bu yüzden kayıp toplam indirgemeli (sum) hesaplanmış ve DPOptimizer paydası sabit B_k* değerine kilitlenmiştir.",
        ],
        accent=NAVY, bg=SLATE_BG, font_pt=13.0,
    )
    n7 = """KONUŞMA METNİ:
v2 boru hattımızda Rényi DP teoreminin tüm inceliklerini birebir uyguladık: Her istemcide sabit yığın yerine bağımsız Poisson alt-örneklemesi (DPDataLoader) çalışıyor; rastgele yığın boyutundan sızıntı olmaması için kayıp fonksiyonu sum modunda çalıştırılıp payda sabit beklenen yığın büyüklüğüne kilitleniyor. Eğitim bittikten sonra ise INT8 kalibrasyonu yalnızca ayrık D_val kümesinde yapılarak Δε = 0 son işleme bağışıklığı korunuyor."""
    q7 = """MUHTEMEL HOCA SORUSU: Boş bir Poisson yığını (0 örnek) gelirse kod ne yapıyor?
CEVAP: Onu da test ettik hocam: Boş yığın gelirse sıfır gradyan toplamı üzerine kalibre Gauss gürültüsü N(0, σ_k² C² I)/B_k* eklenip adım sayacı bir artırılıyor; böylece Gauss mekanizmasının matematiksel dağılımı hiç bozulmuyor."""
    _set_notes(s7, n7 + "\n\n" + q7)
    guide_sections.append(("Slayt 7 — Poisson DP-SGD, Sabit Payda ve val_proxy INT8 Akışı", n7, q7))

    # =========================================================================
    # SLAYT 8: 7 KOŞUL × 5 TOHUM = 35 KOŞULUK DENEY MATRİSİ
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    _header(
        s8,
        "7. Kontrollü Deney Matrisi: 7 Koşul × 5 Tohum = 35 Bağımsız Koşu",
        "Tohum kümesi: {42, 123, 999, 2024, 777}  |  Koşul başına 14.735 birleştirilmiş test tahmini",
        8, TOTAL,
    )
    t8 = s8.shapes.add_table(8, 7, Inches(0.42), Inches(1.22), Inches(12.48), Inches(4.50))
    _styled_table(
        t8.table,
        headers=["Kod", "Rolü ve Amacı", "Eğitim Modu", "Hedef ε (δ=10⁻⁴)", "σ_k [Min–Maks]", "Temsil & Kalibr.", "Tekrar"],
        rows=[
            ["E1", "Merkezi Üst Sınır Referansı", "Merkezi (30 ep)", "Yok (∞)", "—", "FP32", "5 Tohum"],
            ["E2", "Gizliliksiz Federatif Temel Model", "FL (17 ist, 30 tur)", "Yok (∞)", "—", "FP32", "5 Tohum"],
            ["E3", "Gizliliksiz FL + INT8 Sıkıştırma", "E2'den Saf PTQ", "Yok (∞)", "—", "INT8 (val_proxy)", "5 Tohum"],
            ["E4", "Sıkı Gizlilikli Federatif Model", "FL + Poisson DP", "ε₁ = 3,00", "4,39 [4,02–4,73]", "FP32", "5 Tohum"],
            ["E5", "Sıkı Gizlilik + Saf INT8 (Δε=0)", "E4'ten Saf PTQ", "ε₁ = 3,00", "4,39 [4,02–4,73]", "INT8 (val_proxy)", "5 Tohum"],
            ["E6", "Ilımlı Gizlilikli Federatif Model", "FL + Poisson DP", "ε₂ = 8,00", "2,03 [1,88–2,18]", "FP32", "5 Tohum"],
            ["E7", "Ilımlı Gizlilik + Saf INT8 (Önerilen)", "E6'dan Saf PTQ", "ε₂ = 8,00", "2,03 [1,88–2,18]", "INT8 (val_proxy)", "5 Tohum"],
        ],
        widths=[0.70, 3.05, 1.95, 1.55, 1.75, 1.98, 1.50],
        font_pt=11.5,
        hl_rows=(2, 4, 6),
    )
    _box(
        s8, 0.42, 5.90, 12.48, 1.18,
        "Model Seçimi ve Adil Değerlendirme Kuralı",
        [
            "Tüm koşullarda en iyi model ağırlıkları yalnızca 4 kişilik D_val üzerindeki en yüksek Doğrulama Macro-F1 skoruna göre seçilmiş; tüm hız ve bellek testleri özdeş tekil CPU üzerinde ölçülmüştür.",
        ],
        accent=RED_MAIN, bg=SOFT_ROSE, font_pt=13.2,
    )
    n8 = """KONUŞMA METNİ:
Deney matrisimizi genişletmeden mevcut 7 koşulu 5 ayrı rastgele tohumla (42, 123, 999, 2024 ve 777) çalıştırarak toplam 35 bağımsız model ürettik. Tabloda görüldüğü üzere DP koşullarında tek bir ortalama σ yerine her istemcinin kendi adım sayısına göre [4,02–4,73] ve [1,88–2,18] aralığında kalibre edilen bireysel σ_k değerleri kullanıldı."""
    q8 = """MUHTEMEL HOCA SORUSU: Neden σ_k istemciden istemciye değişiyor?
CEVAP: Çünkü her katılımcının yerel pencere sayısı (281 ile 408 arası) farklı hocam. Örnek sayısı az olan istemcide örnekleme oranı q_k = 1/|B_k| biraz daha büyük olduğu için, 30. tur sonunda tam aynı ε hedefini aşmamak adına Opacus o istemciye biraz daha yüksek σ_k veriyor."""
    _set_notes(s8, n8 + "\n\n" + q8)
    guide_sections.append(("Slayt 8 — 5 Tohumlu (35 Koşu) Deney Matrisi", n8, q8))

    # =========================================================================
    # SLAYT 9: GENEL SONUÇLAR (ŞEKİL 1 — 5 TOHUM)
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    _header(
        s9,
        "8. Genel Başarım Karşılaştırması: E1–E7 (Şekil 1 — 5 Tohum)",
        "9 kişilik kilitli test kümesi üzerinde 35 bağımsız koşunun Ortalama ± Standart Sapma sonuçları",
        9, TOTAL,
    )
    _fit_picture(s9, fig_dir / "fig1_accuracy_f1_comparison.png", 0.35, 1.18, 8.20, 5.90)

    _kpi_badge(
        s9, 8.75, 1.22, 4.15, 1.75,
        "%93,47 → %90,02", "Merkezi (E1) vs. Federatif (E2)",
        "Ham veriyi paylaşmadan yalnızca 3,45 puan farkla yüksek kararlılık (Std: ±%0,78)",
        accent=RED_MAIN, bg=SOFT_ROSE,
    )
    _kpi_badge(
        s9, 8.75, 3.16, 4.15, 1.75,
        "%78,52 vs. %71,85", "Ilımlı DP (ε=8) vs. Sıkı DP (ε=3)",
        "Poisson DP altında gürültü varyansı 4,67× arttığında 6,67 puan doğruluk bedeli",
        accent=AMBER, bg=SOFT_AMBER,
    )
    _kpi_badge(
        s9, 8.75, 5.10, 4.15, 1.92,
        "ΔAcc ∈ [-0,73, +0,02]", "FP32 vs. Saf INT8 (val_proxy)",
        "E2→E3: +0,02  |  E6→E7: -0,26  |  E4→E5: -0,73\nHiçbir rejimde yıkıcı kayıp yok!",
        accent=GREEN, bg=SOFT_GREEN,
    )
    n9 = """KONUŞMA METNİ:
5 tohumluk ana başarım grafiğimizde (Şekil 1): Merkezi model E1 %93,47, gizliliksiz federatif model E2 %90,02 doğruluk üretiyor. Gerçek Poisson alt-örneklemeli DP-SGD altında ılımlı bütçe (E6, ε=8) %78,52 ± 3,46 doğruluk sağlarken, sıkı bütçe (E4, ε=3) %71,85 ± 4,78 seviyesinde kalıyor. Her çiftte FP32 ve INT8 sütunları neredeyse baş başa seyrediyor."""
    q9 = """MUHTEMEL HOCA SORUSU: 5 tohuma çıkınca standart sapmalar nasıl değişti?
CEVAP: Özellikle sıkı DP koşulunda (E4) 3 tohumda ±%7,55 olan standart sapma, 5 tohumda ±%4,78'e daralarak çok daha güvenilir bir istatistiksel tahmin verdi hocam."""
    _set_notes(s9, n9 + "\n\n" + q9)
    guide_sections.append(("Slayt 9 — 5 Tohumluk Genel Başarım Karşılaştırması (Şekil 1)", n9, q9))

    # =========================================================================
    # SLAYT 10: İSTEMCİ BAZLI EPSİLON DOĞRULAMASI VE YAKINSAMA (ŞEKİL 2)
    # =========================================================================
    s10 = prs.slides.add_slide(blank)
    _header(
        s10,
        "9. İstemci Bazlı (Client 0..16) Epsilon Doğrulaması ve Yakınsama (Şekil 2)",
        "170 istemci-tohum kaydının tamamında (17 istemci × 5 tohum × 2 DP rejimi) sıfır bütçe aşımı",
        10, TOTAL,
    )
    _fit_picture(s10, fig_dir / "fig2_convergence_and_epsilon_curves.png", 0.42, 1.08, 12.48, 3.85)

    t10 = s10.shapes.add_table(4, 6, Inches(0.42), Inches(5.05), Inches(12.48), Inches(2.05))
    _styled_table(
        t10.table,
        headers=["Poisson Adım Grubu", "İstemci Sayısı & n_k", "Örnekleme q_k & Adım T_k", "δ Güvenlik Payı (1 / n_k·δ)", "Kalibre σ_k (E4 / E6)", "30. Tur Sonu Harcanan ε_{k,30}"],
        rows=[
            ["Grup 1 (Küçük)", "4 İstemci (281–316)", "q_k = 0,2000  |  T_k = 300", "31,6× – 35,6× (δ << 1/n_k)", "4,7266  /  2,1765", "2,9983 ≤ 3,00  |  7,9939 ≤ 8,00"],
            ["Grup 2 (Orta)", "11 İstemci (321–383)", "q_k = 0,1667  |  T_k = 360", "26,1× – 31,2× (δ << 1/n_k)", "4,3359  /  2,0093", "2,9912 ≤ 3,00  |  7,9941 ≤ 8,00"],
            ["Grup 3 (Büyük)", "2 İstemci (392–408)", "q_k = 0,1429  |  T_k = 420", "24,5× – 25,5× (δ << 1/n_k)", "4,0234  /  1,8799", "2,9928 ≤ 3,00  |  7,9945 ≤ 8,00"],
        ],
        widths=[1.85, 2.05, 2.25, 2.20, 1.85, 2.28],
        font_pt=11.0,
        hl_rows=(0, 1, 2),
    )
    n10 = """KONUŞMA METNİ:
İstemci bazında epsilon doğrulama tablomuz (altta) ve yakınsama grafiğimiz (üstte): 17 istemci yerel pencere sayılarına göre 300, 360 ve 420 adımlı üç gruba ayrılıyor. En kalabalık istemcide (408 pencere) bile 1/n_k = 0,00245 olduğu için δ = 10⁻⁴ seçimi tam 24,5 kat güvenlik payı sağlıyor. 30. tur sonunda 170 istemci-tohum kaydının tamamında bireysel ε değerleri [2,9912–2,9983] ve [7,9939–7,9945] aralığında kalarak hedef bütçeyi hiçbir istemcide aşmıyor."""
    q10 = """MUHTEMEL HOCA SORUSU: Sağdaki Şekil 2(b)'de istemciler arası min–maks bandı neden bu kadar ince görünüyor?
CEVAP: Çünkü her istemciye sabit tek bir σ vermek yerine her istemcinin kendi (q_k, T_k) çiftine göre σ_k kalibre ettik hocam; bu sayede 17 istemcinin tamamı turlar boyunca aynı hızda bütçe tüketip 30. turda aynı hedefe oturuyor."""
    _set_notes(s10, n10 + "\n\n" + q10)
    guide_sections.append(("Slayt 10 — 17 İstemci Bazlı Epsilon Doğrulaması ve Yakınsama", n10, q10))

    # =========================================================================
    # SLAYT 11: KALİBRASYON GİZLİLİK DENETİMİ VE DP × INT8 ETKİLEŞİMİ (ŞEKİL 3)
    # =========================================================================
    s11 = prs.slides.add_slide(blank)
    _header(
        s11,
        "10. INT8 Kalibrasyon Gizlilik Denetimi ve DP × INT8 Etkileşimi (Şekil 3)",
        "Üç kalibrasyon protokolünün 5 tohumluk (45 dönüşüm) karşılaştırması: Sıfır gizlilik açığı, sıfır kayıp",
        11, TOTAL,
    )
    _fit_picture(s11, fig_dir / "fig3_dp_quantization_interaction.png", 0.42, 1.08, 12.48, 3.80)

    t11 = s11.shapes.add_table(4, 6, Inches(0.42), Inches(5.02), Inches(12.48), Inches(2.08))
    _styled_table(
        t11.table,
        headers=["Kalibrasyon Protokolü", "Gizli D_train Erişimi", "Saf Post-Processing", "E3 (DP Yok) INT8", "E5 (ε₁=3,0) INT8", "E7 (ε₂=8,0) INT8"],
        rows=[
            ["val_proxy (v2 Önerilen — Ayrık D_val)", "HAYIR (Sıfır Erişim)", "EVET (Δε_PTQ = 0)", "%90,04 (+0,02)", "%71,12 (-0,73)", "%78,26 (-0,26)"],
            ["data_free_gaussian (Sentetik N(0,1))", "HAYIR (Sıfır İnsan Verisi)", "EVET (Δε_PTQ = 0)", "%90,06 (+0,04)", "%71,10 (-0,75)", "%77,75 (-0,78)"],
            ["train_private (Tanısal D_train Ref.)", "EVET (Gürültüsüz Gözlem)", "HAYIR (Potansiyel Sızıntı)", "%90,02 (0,00)", "%70,97 (-0,88)", "%78,20 (-0,32)"],
        ],
        widths=[3.25, 2.15, 2.18, 1.63, 1.63, 1.64],
        font_pt=11.0,
        hl_rows=(0,),
    )
    n11 = """KONUŞMA METNİ:
İstediğiniz kalibrasyon gizlilik araştırmasının sonucu hem teorik hem deneysel olarak çok temiz çıktı hocam:
Kalibrasyonu gizli D_train kümesinden çıkarıp ayrık D_val vekil kümesine (val_proxy) taşıdığımızda hem DP'nin son işleme bağışıklığı %100 kusursuz hale geldi (Δε = 0) hem de train_private referansına kıyasla doğruluk hiç düşmediği gibi E5 ve E7'de hafifçe daha yüksek çıktı (%71,12 vs %70,97 ve %78,26 vs %78,20). Hatta hiçbir insan verisi kullanmayan sentetik N(0,1) kalibrasyonu bile GroupNorm kararlılığı sayesinde neredeyse aynı doğruluğu korudu."""
    q11 = """MUHTEMEL HOCA SORUSU: Sentetik N(0,1) verisiyle kalibrasyon neden işe yaradı?
CEVAP: İki sebepten hocam: Birincisi giriş sinyallerimiz zaten Z-skor (ortalama 0, std 1) ile standartlaştırılmış durumda; ikincisi her evrişim bloğundaki GroupNorm katmanı ara aktivasyon dağılımını her örnekte yeniden standart bir aralığa çektiği için uç aktivasyon patlaması oluşmuyor."""
    _set_notes(s11, n11 + "\n\n" + q11)
    guide_sections.append(("Slayt 11 — INT8 Kalibrasyon Gizlilik Denetimi ve DP × INT8 Etkileşimi", n11, q11))

    # =========================================================================
    # SLAYT 12: TÜM KOŞULLAR (E1–E7) CONFUSION MATRIX VE DİNAMİK–STATİK KEŞFİ (ŞEKİL 5)
    # =========================================================================
    s12 = prs.slides.add_slide(blank)
    _header(
        s12,
        "11. Tüm Koşullar (E1–E7) Confusion Matrix: Dinamik vs. Statik Ayrımı (Şekil 5)",
        "Koşul başına 14.735 birleştirilmiş test tahmini  |  Kırmızı kutu: 3×3 Dinamik  |  Yeşil kutu: 3×3 Statik",
        12, TOTAL,
    )
    _fit_picture(s12, fig_dir / "fig5_confusion_matrices_E1_E7.png", 0.30, 1.05, 8.55, 6.15)

    _box(
        s12, 8.95, 1.12, 4.00, 2.85,
        "Yeşil 3×3: Statik Duruşlar Bağışık!",
        [
            "Oturma, Ayakta Durma ve Uzanma tam doğru tanıma oranı:",
            "  • Gizliliksiz E2: %85,05",
            "  • Ilımlı DP E6 (ε=8): %85,35",
            "  • Sıkı DP E4 (ε=3): %85,80! (Uzanma: %99,76)",
            "Sabit (DC) yerçekimi vektörü güçlü gradyan ürettiği için gürültüye hiç yenilmez.",
        ],
        accent=GREEN, bg=SOFT_GREEN, font_pt=12.0,
    )
    _box(
        s12, 8.95, 4.15, 4.00, 3.00,
        "Kırmızı 3×3: Hatanın %97,8'i Grup İçi!",
        [
            "Dinamik doğru tanıma E2'de %95,61 iken E6'da %70,84'e, E4'te %56,16'ya düşer.",
            "Ancak Dinamik ↔ Statik çapraz sızma E4'te bile yalnızca %0,84'tür!",
            "Yani DP kaynaklı dinamik hatanın %97,8'i yürüme ile merdiven iniş/çıkışının kendi içinde karışmasıdır.",
        ],
        accent=CRIMSON, bg=SOFT_RED, font_pt=12.0,
    )
    n12 = """KONUŞMA METNİ:
İstediğiniz E1–E7 karmaşıklık matrisleri (Şekil 5) bildirimizin en güçlü bilimsel bulgusunu ortaya çıkardı hocam:
1) Yeşil kesikli 3×3 kutuya (oturma, ayakta durma, uzanma) baktığımızda DP gürültüsü eklense bile doğru tanıma oranı %85,05'ten %85,80'e çıkıyor, yani hiç bozulmuyor! Çünkü bu duruşları 128 adım boyunca yönü değişmeyen sabit yerçekimi ivmesi belirliyor.
2) Kırmızı kesikli 3×3 dinamik yürüyüş kutusunda ise doğru tanıma sıkı DP'de %56,16'ya iniyor; AMA kırmızı kutunun dışına (statik sınıflara) sızan hata %1'in bile altında (%0,95)! Yani model kişinin hareket ettiğini %99'un üzerinde doğrulukla biliyor; kaybın %97,8'i yalnızca düz yürüme, merdiven çıkma ve merdiven inme arasındaki ince adım fazlarının yüksek gürültü altında kendi aralarında karışmasından kaynaklanıyor."""
    q12 = """MUHTEMEL HOCA SORUSU: FP32 matrisleriyle (E2, E4, E6) INT8 matrisleri (E3, E5, E7) arasında hücre bazında fark var mı?
CEVAP: Neredeyse birebir kopyası hocam! Şekil 5'te alt alta/yan yana baktığımızda INT8 dönüşümünün hiçbir sınıfta yeni bir karışma yönü yaratmadığı doğrudan görülüyor."""
    _set_notes(s12, n12 + "\n\n" + q12)
    guide_sections.append(("Slayt 12 — E1–E7 Karmaşıklık Matrisleri ve Dinamik–Statik Keşfi (Şekil 5)", n12, q12))

    # =========================================================================
    # SLAYT 13: BOYUT ÖDÜNLEŞİMİ, SINIF F1 VE GROUPNORM HIZ ANALİZİ (ŞEKİL 4)
    # =========================================================================
    s13 = prs.slides.add_slide(blank)
    _header(
        s13,
        "12. Uç Cihaz Kaynak Verimliliği ve GroupNorm Gecikme Bulgusu (Şekil 4)",
        "Boyut–doğruluk ödünleşimi, sınıf bazlı F1 ısı haritası ve gerçek zamanlı çıkarım bütçesi",
        13, TOTAL,
    )
    _fit_picture(s13, fig_dir / "fig4_size_tradeoff_and_per_class_f1.png", 0.35, 1.15, 7.95, 5.85)

    _kpi_badge(
        s13, 8.55, 1.18, 4.35, 1.65,
        "2,80× Küçülme (59,80 KB)", "Model Disk Boyutu (167,30 → 59,80 KB)",
        "Conv/Linear 4× küçülür; ~19 KB GroupNorm & ölçek meta verisidir",
        accent=RED_MAIN, bg=SOFT_ROSE,
    )
    _kpi_badge(
        s13, 8.55, 2.98, 4.35, 1.65,
        "%42,0 RAM Tasarrufu", "Tepe Çıkarım Belleği (327,6 → 190,0 KB)",
        "Dar SRAM kapasiteli giyilebilir uç düğümler için doğrudan kazanım",
        accent=GREEN, bg=SOFT_GREEN,
    )
    _box(
        s13, 8.55, 4.78, 4.35, 2.28,
        "GroupNorm Köprüsü: 1,59 ms (%0,12)",
        [
            "DP uyumlu GroupNorm evrişime katlanamadığı için DeQuant→GN→Quant geçişi CPU süresini 0,37 ms → 1,59 ms yapar.",
            "1.280 ms gerçek zamanlı karar aralığının yalnızca %0,12'sidir!",
        ],
        accent=NAVY, bg=SLATE_BG, font_pt=12.0,
    )
    n13 = """KONUŞMA METNİ:
Uç cihaz kaynak tüketiminde statik INT8 tüm koşullarda boyutu 167,30 KB'dan 59,80 KB'a (2,80 kat) ve tepe belleği %42,0 aşağı çekiyor. DP-SGD'nin zorunlu kıldığı GroupNorm katmanları BatchNorm gibi evrişim ağırlığına katlanamadığı için tek pencere CPU süresi 0,37 ms'den 1,59 ms'ye çıkıyor; fakat sensör her 1.280 ms'de bir karar ürettiği için bu süre bütçenin yalnızca %0,12'sini tüketiyor."""
    q13 = """MUHTEMEL HOCA SORUSU: Önerdiğimiz pratik uç cihaz çalışma noktası hangisi?
CEVAP: Matematiksel DP garantisi gereken sağlık uygulamalarında E7 (Poisson DP ε≤7,99 + val_proxy INT8: %78,26 doğruluk, 59,80 KB boyut, %42 RAM tasarrufu); yalnızca verinin cihazda kalması yeterliyse E3 (%90,04 doğruluk, 59,80 KB)."""
    _set_notes(s13, n13 + "\n\n" + q13)
    guide_sections.append(("Slayt 13 — Uç Cihaz Kaynak Kazanımları ve GroupNorm Analizi", n13, q13))

    # =========================================================================
    # SLAYT 14: TAMAMLANAN v2 IEEE BİLDİRİLERİ (TR & EN)
    # =========================================================================
    s14 = prs.slides.add_slide(blank)
    _header(
        s14,
        "13. Tamamlanan 2 Sütunlu IEEE Bildirileri (TR & EN) ve Kod Paketi",
        "Resmî IEEE A4 çift sütunlu şablonunda yayına hazır Türkçe ve İngilizce tam metinler",
        14, TOTAL,
    )
    _box(
        s14, 0.45, 1.25, 6.08, 5.80,
        "v2 IEEE Konferans Bildirileri (Türkçe & İngilizce)",
        [
            "Resmî Şablon: IEEE conference-template-a4.docx (2 sütun, 10 pt Times New Roman, sayfa numarasız boş üst/alt bilgi, çift yazar bloğu).",
            "Özet & Index Terms: 175 (TR) ve 197 (EN) kelime (150–200 kuralına tam uyumlu, sembolsüz) + alfabetik 7 anahtar kelime.",
            "Tam Kapsamlı Metin: 5 alt başlıklı İlgili Çalışmalar (21 satırlık Tablo I, [1]–[20] sıralı), 5 alt başlıklı ve 8 denklemli Yöntem, 6 IEEE Tablosu ve 5 yüksek çözünürlüklü (600 DPI + PDF/EPS) şekil.",
            "Doğal Akademik Üslup: Düşük AI oranı ve sıfır intihal ilkeleriyle yazılmış Türkçe ve İngilizce tam metinler.",
        ],
        accent=RED_MAIN, bg=SOFT_ROSE, font_pt=12.8,
    )
    _box(
        s14, 6.80, 1.25, 6.08, 5.80,
        "İzole v2 Yazılım, Denetim ve Sonuç Paketi",
        [
            "v1 Koruması: İlk çalışmanın tüm kodları, 21 modeli ve metinleri kök dizinde %100 dokunulmadan korundu.",
            "19/19 Birim Testi (pytest): v1 izolasyonu, sıfır veri sızıntısı, 17 istemci Poisson RDP ve δ << 1/n_k, val_proxy kalibrasyon ve dinamik/statik matris testleri.",
            "Denetim CSV Tabloları: raw_all_35_runs.csv, per_client_dp_audit.csv (170 kayıt), calibration_privacy_summary.csv, confusion_matrices_all_E1_E7.csv.",
        ],
        accent=GREEN, bg=SOFT_GREEN, font_pt=12.8,
    )
    n14 = """KONUŞMA METNİ:
Tüm bu v2 bulgularını resmi 2 sütunlu IEEE A4 şablonunda hem Türkçe hem İngilizce tam bildiri haline getirdik. Literatür taramasını 5 alt başlık ve 21 satırlık karşılaştırma tablosuyla tam kapsamıyla koruduk; Yöntem bölümüne Poisson DP-SGD sabit payda formülasyonunu, val_proxy kalibrasyon analizini ve dinamik/statik karmaşıklık ayrıştırmasını ekledik."""
    q14 = """MUHTEMEL HOCA SORUSU: Hedef konferans kesin sayfa sınırı (ör. şekiller dahil 6 veya 8 sayfa) koyarsa ne yapacağız?
CEVAP: Şu an tüm tablolar ve 5 şekille birlikte hiçbir detayı atlamayan tam metnimiz hazır hocam; hedef konferansın CFP sayfa limiti netleştiğinde onayladığınız içeriği bozmadan tablo/şekil yerleşimiyle kamera-hazır sayfa sınırına kolayca indirebiliyoruz."""
    _set_notes(s14, n14 + "\n\n" + q14)
    guide_sections.append(("Slayt 14 — v2 IEEE Bildirileri ve Kod Teslimatları", n14, q14))

    # =========================================================================
    # SLAYT 15: BİLİMSEL SINIRLILIKLAR VE 2. ÇALIŞMA YOL HARİTASI
    # =========================================================================
    s15 = prs.slides.add_slide(blank)
    _header(
        s15,
        "14. Bilimsel Sınırlılıklar ve Üzerine İnşa Edilecek 2. Çalışma Fikirleri",
        "Mevcut bildirinin kapsam sınırları ve işaret ettiğiniz 2. çalışma için doğal uzantılar",
        15, TOTAL,
    )
    _box(
        s15, 0.45, 1.25, 6.08, 5.80,
        "Mevcut Bildirinin Şeffaf Sınırlılıkları",
        [
            "1) Örnek Düzeyi (Sample-Level) DP Kapsamı: 17 istemcili küçük kümede tüm katılımcıyı gizleyen user-level DP modeli susturduğu için yerel pencereleri koruyan örnek düzeyi Poisson DP-SGD uygulanmıştır [11].",
            "2) Kuramsal RDP Üst Sınırı: Raporlanan ε_k değerleri matematiksel üst sınırlardır; ampirik üyelik çıkarımı saldırısı (LiRA MIA) bu bildirinin kapsamı dışındadır [20].",
            "3) Masaüstü CPU Ölçümü: Fiziksel güç ölçer kullanılmadığı için batarya veya mJ tasarrufu iddiasında bulunulmamıştır.",
        ],
        accent=CRIMSON, bg=SOFT_RED, font_pt=12.8,
    )
    _box(
        s15, 6.80, 1.25, 6.08, 5.80,
        "Bunun Üzerine Gideceğimiz 2. Çalışma İçin Güçlü Adaylar",
        [
            "1) Sıkı DP'de (ε ≤ 3) Dinamik Yürüyüş Karışmasını Çözmek: Şekil 5'te bulduğumuz %97,8'lik yürüyüş/merdiven faz karışmasını gidermek için Kuantizasyon Farkındalıklı Eğitim (QAT) + DP-SGD veya frekans-farkındalıklı dikkat/filtre tasarımı.",
            "2) Gerçek Uç Donanım (Raspberry Pi / ARM Cortex-M) & Enerji (mJ): Eğitilen INT8 modellerin gömülü donanımda fiziksel akım sensörüyle ölçülmesi ve tamsayı GroupNorm hızlandırması.",
            "3) Çok Konumlu Veri Kümeleri & LiRA MIA Saldırı Denetimi: PAMAP2 / WISDM gibi kümelerde ampirik gizlilik saldırı direnci.",
        ],
        accent=ANTHRACITE, bg=SLATE_BG, font_pt=12.8,
    )
    n15 = """KONUŞMA METNİ:
Bildiride üç kapsam sınırımızı açıkça belirttik. Aynı zamanda Şekil 5'teki keşfimiz, bahsettiğiniz 2. çalışma için çok parlak bir kapı açtı hocam: Madem DP gürültüsü statik duruşları hiç bozmuyor ve kaybın %97,8'i sadece yürüyüş ile merdiven arasındaki yüksek frekanslı adım fazlarında yaşanıyor; 2. çalışmada QAT+DP ortak eğitimi veya frekans-koruyucu hafif mimarilerle doğrudan bu dinamik blok karışmasını hedef alabiliriz."""
    q15 = """MUHTEMEL HOCA SORUSU: 2. çalışmada sence en hızlı ve yüksek katkılı yön hangisi olur?
CEVAP: İlk bildiride 'DP gürültüsü dinamik yürüyüş fazlarını kendi içinde karıştırıyor' teşhisini koyduk hocam; 2. çalışmada bu teşhisin tedavisini (örneğin QAT + DP-SGD ortak eğitimi ve gerçek Raspberry Pi/MCU üzerinde enerji ölçümü + MIA saldırı testi) yapmak birbirini tamamlayan çok güçlü bir seri oluşturur."""
    _set_notes(s15, n15 + "\n\n" + q15)
    guide_sections.append(("Slayt 15 — Sınırlılıklar ve 2. Çalışma Yol Haritası", n15, q15))

    # =========================================================================
    # SLAYT 16: TEK SLAYTLIK ÖZET VE KAPANIŞ
    # =========================================================================
    s16 = prs.slides.add_slide(blank)
    _header(
        s16,
        "15. Genel Özet ve Eve Götürülecek Mesajlar",
        "FedHAR-Q v2 çalışmasının kanıtlanmış dört ana çıktısı",
        16, TOTAL,
    )
    summary_cards = [
        ("1. Kusursuz Gizlilik Protokolü", "17/17 istemcide Poisson RDP (ε_k ≤ 3,00; 7,99) ve δ << 1/n_k doğrulandı; val_proxy INT8 kalibrasyonuyla Δε_PTQ = 0 korundu.", RED_MAIN, SOFT_ROSE),
        ("2. DP × INT8 Çatışmıyor", "5 tohumlu 35 koşuda statik INT8 dönüşümü gürültülü ağırlıklarda yıkıcı kayıp doğurmadı (E7: %78,26 doğruluk).", GREEN, SOFT_GREEN),
        ("3. Dinamik–Statik Spektral Keşif", "Statik duruşlar ε=3,0'da dahi %85,80 ile korundu; dinamik hatanın %97,8'i yürüyüş/merdiven grup içine hapsoldu.", AMBER, SOFT_AMBER),
        ("4. Uç Cihaz & Yayına Hazırlık", "2,80× daha küçük boyut (59,80 KB), %42 daha az RAM ve tamamlanmış TR/EN 2 sütunlu IEEE bildirileri.", ANTHRACITE, SLATE_BG),
    ]
    for idx_c, (st, sdesc, col, sbg) in enumerate(summary_cards):
        lx = 0.45 if idx_c % 2 == 0 else 6.80
        ty = 1.25 if idx_c < 2 else 3.55
        _box(s16, lx, ty, 6.08, 2.08, st, [sdesc], accent=col, bg=sbg, font_pt=13.5)

    close_banner = s16.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.45), Inches(5.92), Inches(12.43), 1.15 * Inches(1)
    )
    close_banner.adjustments[0] = 0.04
    close_banner.fill.solid()
    close_banner.fill.fore_color.rgb = NAVY
    close_banner.line.color.rgb = RED_MAIN
    close_banner.line.width = Pt(1.5)
    ctf = close_banner.text_frame
    ctf.vertical_anchor = MSO_ANCHOR.MIDDLE
    cp = ctf.paragraphs[0]
    cp.alignment = PP_ALIGN.CENTER
    cp.text = "Değerli Yönlendirmeleriniz ve Katkılarınız İçin Teşekkür Ederim Hocam — Sorularınız"
    cp.font.name = "Calibri"
    cp.font.size = Pt(20)
    cp.font.bold = True
    cp.font.color.rgb = WHITE

    n16 = """KONUŞMA METNİ:
Özetle hocam; istediğiniz dört revizyonun tamamı hem çalışmanın matematiksel temelini kusursuzlaştırdı hem de karmaşıklık matrisleriyle bildirinin bilimsel hikayesini çok daha güçlü hale getirdi. Hem Türkçe hem İngilizce 2 sütunlu IEEE bildirilerimiz incelemenize hazır. Dinlediğiniz ve yönlendirmeleriniz için çok teşekkür ederim."""
    _set_notes(s16, n16)
    guide_sections.append(("Slayt 16 — Genel Özet ve Kapanış", n16, ""))

    out_pptx = out_dir / "FedHAR_Q_v2_Kapsamli_Sunum.pptx"
    prs.save(str(out_pptx))

    # Konuşma ve Soru-Cevap Rehberi (.md ve .docx)
    md_lines = [
        "# FedHAR-Q v2 — Kapsamlı Danışman Sunumu Konuşma Metni ve Soru-Cevap Rehberi",
        "",
        "Bu rehber, `v2/docs/FedHAR_Q_v2_Kapsamli_Sunum.pptx` (16 slayt) sunumunun her slaytı için **akıcı konuşma metnini** ve hocanın sorabileceği **kritik v2 sorularının net yanıtlarını** içerir.",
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
            md_lines.append(f"- **Muhtemel Hoca Sorusu:** *{q_part}*")
            md_lines.append(f"- **Net Cevap:** {a_part}")
            md_lines.append("")
        md_lines.append("---")
        md_lines.append("")

    out_md = out_dir / "FedHAR_Q_v2_Kapsamli_Sunum_Konusma_ve_Soru_Cevap_Rehberi.md"
    out_md.write_text("\n".join(md_lines), encoding="utf-8")

    out_docx = out_dir / "FedHAR_Q_v2_Kapsamli_Sunum_Konusma_ve_Soru_Cevap_Rehberi.docx"
    convert_md_to_word_v2(out_md, out_docx)

    return out_pptx, out_docx, out_md


if __name__ == "__main__":
    p_pptx, p_docx, p_md = build_advisor_deck_v2()
    print(f"[OK v2] Kapsamlı Sunum (.pptx): {p_pptx}")
    print(f"[OK v2] Konuşma Rehberi (.docx): {p_docx}")
