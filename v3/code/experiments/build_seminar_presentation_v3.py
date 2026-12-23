r"""
Seminer Dersi Akademik Sunum Üreticisi — v3 (8 Sayfalık Bildiri Özeti Raporuna Göre)
(`v2/code/experiments/build_seminar_presentation_v3.py`).

Özellikler:
- Eski seminer sunumlarını (`docs/Seminer_Sunumu.pptx`, `v2/docs/Seminer_Sunumu_v2.pptx`)
  ve raporları hiç değiştirmeden `v2/docs/Seminer_Sunumu_v3.pptx` (14 slayt, 16:9) üretir.
- Doğrudan `v2/docs/Seminer_Rapor_v3.docx` akışını ve tablolarını takip eder.
- Beamer Metropolis esinli akademik renk paleti (koyu antrasit, akademik bordo, adaçayı yeşili).
- Her slaytta Konuşmacı Notları (Speaker Notes) gömülüdür.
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

# Beamer Metropolis Akademik Paleti
CHARCOAL = RGBColor(35, 40, 48)
BURGUNDY = RGBColor(142, 36, 48)
SAGE = RGBColor(45, 90, 67)
SLATE = RGBColor(68, 76, 88)
OCHRE = RGBColor(154, 103, 0)

CANVAS_BG = RGBColor(252, 252, 251)
CARD_BG = RGBColor(244, 243, 241)
TINT_BURGUNDY = RGBColor(251, 242, 243)
TINT_SAGE = RGBColor(240, 247, 243)
TINT_OCHRE = RGBColor(253, 248, 237)
TINT_SLATE = RGBColor(243, 244, 246)

BORDER_LIGHT = RGBColor(214, 211, 208)
TEXT_MAIN = RGBColor(28, 32, 38)
TEXT_MUTED = RGBColor(95, 102, 112)
WHITE = RGBColor(255, 255, 255)


def _setup(slide, notes: str, slide_no: int = 1, total: int = 14, footer: bool = True) -> None:
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = CANVAS_BG
    bg.line.fill.background()

    if footer:
        fl = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.45), Inches(7.12), Inches(12.43), Inches(0.015))
        fl.fill.solid()
        fl.fill.fore_color.rgb = BORDER_LIGHT
        fl.line.fill.background()

        ftb = slide.shapes.add_textbox(Inches(0.45), Inches(7.16), Inches(10.5), Inches(0.26))
        fp = ftb.text_frame.paragraphs[0]
        fp.text = "Süleyman Demirel Üniversitesi • Bilgisayar Mühendisliği Bölümü — Seminer Dersi (v3)  |  Rümeysa Gökçe"
        fp.font.name = "Calibri"
        fp.font.size = Pt(9.2)
        fp.font.color.rgb = TEXT_MUTED

        ntb = slide.shapes.add_textbox(Inches(11.4), Inches(7.16), Inches(1.48), Inches(0.26))
        np = ntb.text_frame.paragraphs[0]
        np.alignment = PP_ALIGN.RIGHT
        np.text = f"{slide_no} / {total}"
        np.font.name = "Calibri"
        np.font.size = Pt(9.2)
        np.font.bold = True
        np.font.color.rgb = BURGUNDY

    slide.notes_slide.notes_text_frame.text = notes.strip()


def _header(slide, sec: str, title: str) -> None:
    top_bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.86))
    top_bar.fill.solid()
    top_bar.fill.fore_color.rgb = CHARCOAL
    top_bar.line.fill.background()

    rule = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0.86), Inches(13.333), Inches(0.045))
    rule.fill.solid()
    rule.fill.fore_color.rgb = BURGUNDY
    rule.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.45), Inches(0.08), Inches(12.4), Inches(0.74))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    ps = tf.paragraphs[0]
    ps.text = sec.upper()
    ps.font.name = "Calibri"
    ps.font.size = Pt(10.2)
    ps.font.bold = True
    ps.font.color.rgb = RGBColor(238, 180, 186)

    pt = tf.add_paragraph()
    pt.text = title
    pt.font.name = "Calibri"
    pt.font.size = Pt(20.0)
    pt.font.bold = True
    pt.font.color.rgb = WHITE


def _card(
    slide, left: float, top: float, w: float, h: float,
    title: str, bullets: Sequence[str],
    accent: RGBColor = BURGUNDY, bg: RGBColor = CARD_BG, font_pt: float = 12.6,
) -> None:
    rect = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(w), Inches(h))
    rect.adjustments[0] = 0.025
    rect.fill.solid()
    rect.fill.fore_color.rgb = bg
    rect.line.color.rgb = BORDER_LIGHT
    rect.line.width = Pt(1.0)

    lb = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top + 0.06), Inches(0.07), Inches(h - 0.12))
    lb.fill.solid()
    lb.fill.fore_color.rgb = accent
    lb.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(left + 0.21), Inches(top + 0.12), Inches(w - 0.34), Inches(h - 0.20))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    pt = tf.paragraphs[0]
    pt.text = title
    pt.font.name = "Calibri"
    pt.font.size = Pt(font_pt + 1.2)
    pt.font.bold = True
    pt.font.color.rgb = accent
    pt.space_after = Pt(5)

    for b in bullets:
        p = tf.add_paragraph()
        p.text = b if b.startswith(("  ", "→", "[")) else f"•  {b}"
        p.font.name = "Calibri"
        p.font.size = Pt(font_pt)
        p.font.color.rgb = TEXT_MAIN
        p.space_after = Pt(4.6)


def _metric(slide, left: float, top: float, w: float, h: float, val: str, title: str, cap: str, accent: RGBColor, bg: RGBColor) -> None:
    rect = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(w), Inches(h))
    rect.adjustments[0] = 0.04
    rect.fill.solid()
    rect.fill.fore_color.rgb = bg
    rect.line.color.rgb = accent
    rect.line.width = Pt(1.25)

    tb = slide.shapes.add_textbox(Inches(left + 0.10), Inches(top + 0.10), Inches(w - 0.20), Inches(h - 0.16))
    tf = tb.text_frame
    tf.word_wrap = True
    for txt, sz, bld, clr in [(val, 24, True, accent), (title, 13, True, CHARCOAL), (cap, 11, False, TEXT_MUTED)]:
        p = tf.paragraphs[0] if txt == val else tf.add_paragraph()
        p.alignment = PP_ALIGN.CENTER
        p.text = txt
        p.font.name = "Calibri"
        p.font.size = Pt(sz)
        p.font.bold = bld
        p.font.color.rgb = clr
        p.space_after = Pt(2.5)


def _step(slide, left: float, top: float, w: float, h: float, head: str, lines: Sequence[str], accent: RGBColor, bg: RGBColor) -> None:
    rect = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(w), Inches(h))
    rect.adjustments[0] = 0.04
    rect.fill.solid()
    rect.fill.fore_color.rgb = bg
    rect.line.color.rgb = accent
    rect.line.width = Pt(1.2)

    hb = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(w), Inches(0.40))
    hb.adjustments[0] = 0.08
    hb.fill.solid()
    hb.fill.fore_color.rgb = accent
    hb.line.fill.background()
    hp = hb.text_frame.paragraphs[0]
    hp.alignment = PP_ALIGN.CENTER
    hp.text = head
    hp.font.name = "Calibri"
    hp.font.size = Pt(12.5)
    hp.font.bold = True
    hp.font.color.rgb = WHITE

    tb = slide.shapes.add_textbox(Inches(left + 0.10), Inches(top + 0.46), Inches(w - 0.20), Inches(h - 0.52))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.CENTER
        p.text = ln
        p.font.name = "Calibri"
        p.font.size = Pt(11.8)
        p.font.color.rgb = TEXT_MAIN
        p.space_after = Pt(3.5)


def _arrow(slide, left: float, top: float, w: float = 0.26, h: float = 0.26) -> None:
    a = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(left), Inches(top), Inches(w), Inches(h))
    a.fill.solid()
    a.fill.fore_color.rgb = BURGUNDY
    a.line.fill.background()


def _fit(slide, img_path: Path, left: float, top: float, w: float, h: float) -> None:
    with Image.open(img_path) as im:
        pw, ph = im.size
    ratio = pw / float(ph)
    box = w / float(h)
    fw, fh = (w, w / ratio) if ratio >= box else (h * ratio, h)
    slide.shapes.add_picture(str(img_path), Inches(left + (w - fw) / 2), Inches(top + (h - fh) / 2), Inches(fw), Inches(fh))


def _tbl(table, headers: Sequence[str], rows: Sequence[Sequence[str]], widths: Sequence[float], font_pt: float = 10.6, hl: Sequence[int] = (), left_cols: Sequence[int] = (1,)) -> None:
    for i, w in enumerate(widths):
        table.columns[i].width = Inches(w)
    for c, h in enumerate(headers):
        cell = table.cell(0, c)
        cell.fill.solid()
        cell.fill.fore_color.rgb = CHARCOAL
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT if c in left_cols else PP_ALIGN.CENTER
        p.text = h
        p.font.name = "Calibri"
        p.font.size = Pt(font_pt)
        p.font.bold = True
        p.font.color.rgb = WHITE
    for r_i, rv in enumerate(rows):
        is_hl = r_i in hl
        bg = TINT_BURGUNDY if is_hl else (CARD_BG if r_i % 2 == 1 else WHITE)
        for c_i, val in enumerate(rv):
            cell = table.cell(r_i + 1, c_i)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if c_i in left_cols else PP_ALIGN.CENTER
            p.text = val
            p.font.name = "Calibri"
            p.font.size = Pt(font_pt - 0.3)
            p.font.bold = is_hl or (c_i == 0)
            p.font.color.rgb = BURGUNDY if is_hl else TEXT_MAIN


def build_seminar_presentation_v3() -> Path:
    fig_dir = get_path("paper/figures")
    out_dir = get_path("docs")
    out_dir.mkdir(parents=True, exist_ok=True)

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    TOTAL = 14

    # SLAYT 1: KAPAK
    s1 = prs.slides.add_slide(blank)
    _setup(s1, "Sayın hocalarım ve değerli arkadaşlar, seminer sunumuma hoş geldiniz. Bu sunum 8 sayfalık IEEE bildirimizin özeti olan 3 sayfalık yeni seminer raporumuzla (Seminer_Rapor_v3.docx) birebir paralel olarak hazırlanmıştır.", footer=False)
    band = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(2.12))
    band.fill.solid()
    band.fill.fore_color.rgb = CHARCOAL
    band.line.fill.background()
    br = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(2.12), Inches(13.333), Inches(0.08))
    br.fill.solid()
    br.fill.fore_color.rgb = BURGUNDY
    br.line.fill.background()

    utb = s1.shapes.add_textbox(Inches(0.9), Inches(0.54), Inches(11.5), Inches(1.2))
    up1 = utb.text_frame.paragraphs[0]
    up1.text = "SÜLEYMAN DEMİREL ÜNİVERSİTESİ  •  BİLGİSAYAR MÜHENDİSLİĞİ BÖLÜMÜ"
    up1.font.name = "Calibri"; up1.font.size = Pt(14.5); up1.font.bold = True; up1.font.color.rgb = RGBColor(238, 180, 186); up1.space_after = Pt(6)
    up2 = utb.text_frame.add_paragraph()
    up2.text = "SEMİNER DERSİ AKADEMİK SUNUMU (v3)"
    up2.font.name = "Calibri"; up2.font.size = Pt(22); up2.font.bold = True; up2.font.color.rgb = WHITE

    ttb = s1.shapes.add_textbox(Inches(0.9), Inches(2.62), Inches(11.5), Inches(2.25))
    ttb.text_frame.word_wrap = True
    tp1 = ttb.text_frame.paragraphs[0]
    tp1.text = "Federatif İnsan Aktivite Tanımada Diferansiyel Gizlilik ve Kuantizasyonun Birlikte Etkisi"
    tp1.font.name = "Calibri"; tp1.font.size = Pt(31); tp1.font.bold = True; tp1.font.color.rgb = CHARCOAL; tp1.space_after = Pt(12)
    tp2 = ttb.text_frame.add_paragraph()
    tp2.text = "Evaluating the Joint Impact of Differential Privacy and Quantization on Federated Human Activity Recognition"
    tp2.font.name = "Calibri"; tp2.font.size = Pt(16.2); tp2.font.italic = True; tp2.font.color.rgb = TEXT_MUTED

    mc = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.9), Inches(5.32), Inches(11.5), Inches(1.36))
    mc.adjustments[0] = 0.04; mc.fill.solid(); mc.fill.fore_color.rgb = CARD_BG; mc.line.color.rgb = BORDER_LIGHT
    la = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.9), Inches(5.32), Inches(0.09), Inches(1.36))
    la.fill.solid(); la.fill.fore_color.rgb = BURGUNDY; la.line.fill.background()
    mtb = s1.shapes.add_textbox(Inches(1.2), Inches(5.52), Inches(11.0), Inches(0.98))
    mp1 = mtb.text_frame.paragraphs[0]
    mp1.text = "Hazırlayan: Rümeysa Gökçe"
    mp1.font.name = "Calibri"; mp1.font.size = Pt(16); mp1.font.bold = True; mp1.font.color.rgb = CHARCOAL; mp1.space_after = Pt(4)
    mp2 = mtb.text_frame.add_paragraph()
    mp2.text = "Danışman: [Danışman Unvanı, Adı Soyadı]   |   5 Tohum (35 Koşu) • Poisson RDP • Saf Post-Processing INT8"
    mp2.font.name = "Calibri"; mp2.font.size = Pt(13.2); mp2.font.color.rgb = TEXT_MUTED

    # SLAYT 2: SUNUM PLANI
    s2 = prs.slides.add_slide(blank)
    _setup(s2, "Sunumumuz Seminer_Rapor_v3 ile aynı beş bölümlük akışı takip ediyor: Problem ve araştırma soruları, 6 satırlık literatür boşluğu matrisi, sıfır sızıntılı yöntem, 5 tohumluk deney ve karmaşıklık matrisi bulguları, son olarak sınırlılıklar ve kaynakça.", 2, TOTAL)
    _header(s2, "Genel Çerçeve", "Sunum Akışı ve Çalışmanın Özet Göstergeleri")
    _card(s2, 0.45, 1.18, 6.08, 5.68, "Seminer Raporu v3 Akışı", [
        "1. Giriş ve Araştırma Soruları (RQ1–RQ3)",
        "2. İlgili Çalışmalar ve 6 Satırlık Boşluk Matrisi (Tablo 1)",
        "3. Yöntem: Kişi Bazlı Ayrım, 41K 1D-CNN, Poisson DP-SGD ve val_proxy INT8",
        "4. Deneysel Sonuçlar: E1–E7 (Tablo 2), 17 İstemci RDP, Kalibrasyon Denetimi (Tablo 3), Confusion Matrix ve Uç Verimlilik",
        "5. Sonuç, Sınırlılıklar ve 20 Kaynakça ([1]–[20])",
    ], CHARCOAL, CARD_BG, 13.0)
    _metric(s2, 6.85, 1.18, 2.90, 2.68, "35 Koşu", "5 Tohumlu Matris", "7 Koşul × 5 Tohum\n14.735 tahmin / koşul", BURGUNDY, TINT_BURGUNDY)
    _metric(s2, 9.98, 1.18, 2.90, 2.68, "170 / 170", "Bireysel RDP Denetimi", "δ = 10⁻⁴ << 1/n_k\nSıfır bütçe aşımı", OCHRE, TINT_OCHRE)
    _metric(s2, 6.85, 4.18, 2.90, 2.68, "Δε = 0", "Saf Post-Processing", "Ayrık val_proxy INT8\nD_train erişimi yok", SAGE, TINT_SAGE)
    _metric(s2, 9.98, 4.18, 2.90, 2.68, "2,80×", "Disk & RAM Kazancı", "167,3 → 59,8 KB\n%42,0 tepe RAM tasarrufu", SLATE, TINT_SLATE)

    # SLAYT 3: 1. GİRİŞ VE RQ1-RQ3
    s3 = prs.slides.add_slide(blank)
    _setup(s3, "Akıllı telefonlardaki ivmeölçer ve jiroskop sinyalleriyle aktivite tanımada ham veriyi merkeze toplamak kişisel yürüyüş imzasını açığa çıkarır. Bu yüzden FL, Poisson alt-örneklemeli örnek düzeyi DP-SGD ve statik INT8 kuantizasyonunu tek bir deney hattında birleştirip üç soruyu yanıtladık.", 3, TOTAL)
    _header(s3, "1. Giriş", "Problem Tanımı, Üç Bileşen ve Araştırma Soruları (RQ1–RQ3)")
    _card(s3, 0.45, 1.18, 3.98, 3.45, "1) Federatif Öğrenme (FL)", ["Ham sensör verisi cihazdan çıkmaz.", "17 istemci yerel eğitim yapar; sunucu ağırlıkları ortalar (FedAvg) [5], [8]."], CHARCOAL, CARD_BG, 12.6)
    _card(s3, 4.68, 1.18, 3.98, 3.45, "2) Poisson DP-SGD & RDP", ["Ağırlık farklarından bilgi sızabilir [11], [13].", "Örnek gradyanları kırpılıp Gauss gürültüsü eklenir; kayıp RDP ile izlenir [9], [10]."], BURGUNDY, TINT_BURGUNDY, 12.6)
    _card(s3, 8.91, 1.18, 3.97, 3.45, "3) Saf Son İşleme INT8", ["Dar bellekli uç cihazlar için FP32 → INT8 PTQ uygulanır [14]–[16].", "Ayrık vekil kalibrasyonla Δε = 0 korunur."], SAGE, TINT_SAGE, 12.6)
    _card(s3, 0.45, 4.88, 12.43, 1.98, "Üç Temel Araştırma Sorusu", [
        "RQ1: Sıkı (ε₁=3,0) ve ılımlı (ε₂=8,0) DP bütçeleri genel doğruluğu ile dinamik/statik hareket bloklarını nasıl etkiler?",
        "RQ2: Gizli eğitim verisine yeniden erişmeyen statik INT8 dönüşümü, DP gürültülü modellerde ek kayıp yaratır mı?",
        "RQ3: Doğruluk, model boyutu, tepe bellek ve çıkarım gecikmesi arasında nasıl bir uç cihaz dengesi oluşur?",
    ], OCHRE, TINT_OCHRE, 12.6)

    # SLAYT 4: 2. İLGİLİ ÇALIŞMALAR VE TABLO 1
    s4 = prs.slides.add_slide(blank)
    _setup(s4, "20 akademik kaynağın beş grup altındaki karşılaştırması Tablo 1'dedir. HAR çalışmaları DP ve INT8 içermemekte; DP+kuantizasyon makaleleri ise yalnızca görüntü veri kümelerinde uplink haberleşme gradyanlarını sıkıştırmaktadır.", 4, TOTAL)
    _header(s4, "2. İlgili Çalışmalar", "Literatür Grupları ve Araştırma Boşluğu (Tablo 1)")
    t4 = s4.shapes.add_table(7, 8, Inches(0.42), Inches(1.22), Inches(12.48), Inches(3.85))
    _tbl(t4.table,
         headers=["Çalışma Grubu", "Kaynaklar", "Alan / Veri", "FL", "DP", "INT8 Çıkarım", "Saf Post-Proc.", "Din./Stat. Analiz"],
         rows=[
             ["Merkezi HAR", "[1]–[3]", "UCI HAR", "✗", "✗", "✗", "—", "✗"],
             ["Federatif HAR & Altyapı", "[4], [7], [8]", "UCI HAR, IoMT", "✓", "✗", "✗", "—", "✗"],
             ["FL & Derin Ağlarda DP", "[5], [6], [9]–[13]", "Görüntü, Dil", "Kısmi", "✓", "✗", "—", "✗"],
             ["Uç Cihaz Kuantizasyonu", "[14]–[16]", "ImageNet, Edge", "✗", "✗", "✓", "—", "✗"],
             ["DP + Uplink Sıkıştırma", "[17]–[20]", "MNIST, CIFAR-10", "✓", "✓", "✗ (Uplink)", "✗", "✗"],
             ["Bu Çalışma (FedHAR-Q)", "5 Tohum (35 Koşu)", "UCI HAR (Ham)", "✓", "✓", "✓ (PTQ)", "✓ (val_proxy)", "✓ (6×6 Matris)"],
         ],
         widths=[2.55, 1.85, 1.75, 0.88, 0.72, 1.48, 1.55, 1.70], font_pt=10.5, hl=(5,), left_cols=(0, 1))
    _card(s4, 0.42, 5.26, 12.48, 1.60, "Tespit Edilen Araştırma Boşluğu", [
        "Sürekli DP-SGD Gauss gürültüsü ile uç cihaz çıkarımı için uygulanan ayrık INT8 yuvarlama hatasının giyilebilir sensör serilerinde etkileşimi ve kalibrasyon verisinin DP garantisine etkisi bu çalışmayla incelenmektedir [6].",
    ], BURGUNDY, TINT_BURGUNDY, 12.6)

    # SLAYT 5: 3. YÖNTEM — VERİ VE MİMARİ
    s5 = prs.slides.add_slide(blank)
    _setup(s5, "Veri sızıntısını önlemek için 30 katılımcı kişi bazında ayrıldı: 17 gizli eğitim istemcisi, 4 doğrulama/vekil katılımcısı ve 9 kilitli test katılımcısı. Tüm deneylerde GroupNorm(8) kullanan 41.286 parametreli ortak FedHAR1DCNN ağı çalıştırıldı.", 5, TOTAL)
    _header(s5, "3. Yöntem ve Deneysel Kurulum (1 / 2)", "Sıfır Sızıntılı Kişi Bazlı Ayrım ve Ortak FedHAR1DCNN Mimarisi")
    _metric(s5, 0.45, 1.18, 3.95, 1.88, "17 Katılımcı", "Gizli FL Eğitim (D_train)", "5.879 pencere (281–408/kişi)\nDoğal Non-IID istemciler", CHARCOAL, TINT_SLATE)
    _metric(s5, 4.68, 1.18, 3.95, 1.88, "4 Katılımcı", "Doğrulama & Vekil (D_val)", "1.473 pencere\nModel seçimi + INT8 kalibr.", OCHRE, TINT_OCHRE)
    _metric(s5, 8.91, 1.18, 3.97, 1.88, "9 Katılımcı", "Kilitli Test (D_test)", "2.947 pencere / tohum\n14.735 birleştirilmiş tahmin", SAGE, TINT_SAGE)

    layers = [
        ("Girdi", ["9 × 128 Ham", "QuantStub()"], SLATE, TINT_SLATE),
        ("Blok 1", ["Conv(9→32, k=5)", "GN(8)+MaxPool(2)", "1.536 param."], CHARCOAL, CARD_BG),
        ("Blok 2", ["Conv(32→64, k=5)", "GN(8)+MaxPool(2)", "10.432 param."], CHARCOAL, CARD_BG),
        ("Blok 3", ["Conv(64→64, k=3)", "GN(8)+AvgPool(4)", "12.480 param."], BURGUNDY, TINT_BURGUNDY),
        ("Başlık", ["Linear(256→64→6)", "Dropout(0,2)", "16.838 param."], SAGE, TINT_SAGE),
    ]
    for i, (h, lns, ac, bc) in enumerate(layers):
        bx = 0.42 + i * 2.55
        _step(s5, bx, 3.35, 2.25, 1.98, h, lns, ac, bc)
        if i < 4:
            _arrow(s5, bx + 2.28, 4.22, 0.24, 0.24)

    _card(s5, 0.42, 5.56, 12.48, 1.32, "Neden Bu Tasarım?", [
        "Toplam 41.286 param. (FP32: 167,30 KB / INT8: 59,80 KB) gürültü enerjisini sınırlar; BatchNorm yerine örnek-içi GroupNorm(8) tekil gradyan hesabını korur [12]; AdaptiveAvgPool1d(4) yürüyüş adım fazını tutar.",
    ], BURGUNDY, TINT_BURGUNDY, 12.2)

    # SLAYT 6: 3. YÖNTEM — POISSON DP-SGD VE VAL_PROXY INT8
    s6 = prs.slides.add_slide(blank)
    _setup(s6, "Federatif eğitim Flower üzerinde 17 istemciyle 30 tur sürdü. DP koşullarında gerçek Poisson örneklemesi ve sabit beklenen payda B_k* kullanıldı. INT8 kalibrasyonu gizli D_train yerine ayrık D_val vekil kümesinde yürütülerek Δε = 0 korundu.", 6, TOTAL)
    _header(s6, "3. Yöntem ve Deneysel Kurulum (2 / 2)", "Poisson Alt-Örneklemeli DP-SGD, Bireysel RDP ve Saf INT8 Kalibrasyonu")
    pipe = [
        ("1. Flower FedAvg", ["K=17 İstemci (%100)", "R=30 Tur, E=2 Epoch", "160,64 MB iletişim [8]"], CHARCOAL, CARD_BG),
        ("2. Poisson DP-SGD", ["DPDataLoader (q_k)", "sum kayıp + sabit B_k*", "C=2,0 + Gauss [12]"], BURGUNDY, TINT_BURGUNDY),
        ("3. Bireysel RDP", ["17 ayrı accountant [10]", "δ=10⁻⁴ << 1/n_k", "T_k ∈ {300,360,420}"], OCHRE, TINT_OCHRE),
        ("4. val_proxy INT8", ["Simetrik qint8 ağırlık", "Ayrık D_val quint8", "Δε_PTQ = 0 [14], [20]"], SAGE, TINT_SAGE),
    ]
    for i, (h, lns, ac, bc) in enumerate(pipe):
        bx = 0.45 + i * 3.18
        _step(s6, bx, 1.24, 2.84, 2.48, h, lns, ac, bc)
        if i < 3:
            _arrow(s6, bx + 2.88, 2.34)
    _card(s6, 0.45, 4.04, 6.05, 2.82, "Örnek Düzeyi Koruma & Sabit Payda", [
        "17 istemcili küçük sensör kümelerinde user-level DP [11] modeli susturduğu için yerel pencereleri koruyan örnek düzeyi Poisson DP-SGD uygulanmıştır.",
        "Rastgele Poisson yığın boyutundan bilgi sızmaması için payda sabit B_k* = round(q_k·n_k) değerine kilitlenmiştir.",
    ], CHARCOAL, CARD_BG, 12.6)
    _card(s6, 6.80, 4.04, 6.08, 2.82, "5 Tohumlu Deney Ortamı", [
        "8 çekirdekli Intel64 CPU, 16 GB RAM, GPU kapalı (adil FP32 vs INT8 kıyası).",
        "Beş sabit tohum: {42, 123, 999, 2024, 777} = 35 bağımsız koşu ve 19/19 otomatik birim testi.",
    ], SAGE, TINT_SAGE, 12.6)

    # SLAYT 7: 4. TABLO 2 — E1-E7 ANA SONUÇLAR
    s7 = prs.slides.add_slide(blank)
    _setup(s7, "Tablo 2'de 7 koşulun 5 tohumluk sonuçları özetlenmiştir. Gizliliksiz FL %90,02 ile merkezi üst sınıra (%93,47) yakın; E7 ise doğrulanmış DP altında %78,26 doğruluk ve 59,80 KB boyut sunuyor.", 7, TOTAL)
    _header(s7, "4. Deneysel Sonuçlar — Ana Tablo", "Tablo 2: E1–E7 Sınıflandırma, Sistem ve Blok Duyarlılık Özeti (5 Tohum = 35 Koşu)")
    t7 = s7.shapes.add_table(8, 9, Inches(0.38), Inches(1.20), Inches(12.56), Inches(4.42))
    _tbl(t7.table,
         headers=["Kod", "Koşul", "Maks. ε_k", "σ_k [Min–Maks]", "Test Acc (%)", "Macro-F1 (%)", "Din./Stat. Rec.", "Boyut / RAM (KB)", "Gecikme (ms)"],
         rows=[
             ["E1", "Merkezi (FP32)", "∞", "—", "93,47 ± 1,04", "93,45 ± 1,04", "96,6 / 90,7%", "167,3 / 327,6", "0,342 ± 0,060"],
             ["E2", "FL FedAvg (FP32)", "∞", "—", "90,02 ± 0,78", "90,11 ± 0,81", "95,6 / 85,1%", "167,3 / 327,6", "0,348 ± 0,059"],
             ["E3", "FL + INT8 (val_proxy)", "∞", "—", "90,04 ± 0,83", "90,13 ± 0,86", "95,6 / 85,1%", "59,8 / 190,0", "1,488 ± 0,174"],
             ["E4", "FL + DP (ε₁=3, FP32)", "3,00", "4,39 [4,02–4,73]", "71,85 ± 4,78", "68,83 ± 7,26", "56,2 / 85,8%", "167,3 / 327,6", "0,386 ± 0,028"],
             ["E5", "FL + DP + INT8 (Δε=0)", "3,00", "4,39 [4,02–4,73]", "71,12 ± 4,57", "67,75 ± 7,13", "54,6 / 85,8%", "59,8 / 190,0", "1,625 ± 0,170"],
             ["E6", "FL + DP (ε₂=8, FP32)", "7,99", "2,03 [1,88–2,18]", "78,52 ± 3,46", "77,20 ± 4,76", "70,8 / 85,4%", "167,3 / 327,6", "0,371 ± 0,024"],
             ["E7", "FL + DP + INT8 (Δε=0)", "7,99", "2,03 [1,88–2,18]", "78,26 ± 3,42", "76,90 ± 4,84", "70,3 / 85,3%", "59,8 / 190,0", "1,591 ± 0,064"],
         ],
         widths=[0.66, 2.28, 0.94, 1.54, 1.44, 1.44, 1.42, 1.48, 1.36], font_pt=10.3, hl=(2, 6))
    _card(s7, 0.38, 5.80, 12.56, 1.12, "Temel Fark Notu (E1 vs. E2)", [
        "3,45 puanlık merkezi–federatif fark yürüyüşten (%98,04 vs %98,02) değil, bireysel kemer eğim açısına duyarlı oturma/ayakta duruşlarından doğmaktadır.",
    ], CHARCOAL, CARD_BG, 12.2)

    # SLAYT 8: YAKINSAMA VE 17 İSTEMCİLİ RDP (fig2)
    s8 = prs.slides.add_slide(blank)
    _setup(s8, "30 turluk yakınsama ve 17 istemcinin bireysel RDP bütçe bandı görülüyor. 170 istemci-tohum kaydının tamamında sıfır bütçe aşımı ve en az 24,5 kat δ güvenlik payı doğrulandı.", 8, TOTAL)
    _header(s8, "4. Deneysel Sonuçlar — RQ1", "Yakınsama Eğrileri ve 17 İstemcili Poisson RDP Doğrulaması")
    _fit(s8, fig_dir / "fig2_convergence_and_epsilon_curves.png", 0.42, 1.06, 12.48, 3.82)
    t8 = s8.shapes.add_table(4, 6, Inches(0.42), Inches(5.00), Inches(12.48), Inches(1.94))
    _tbl(t8.table,
         headers=["Poisson Grubu", "İstemci & n_k", "q_k / Adım T_k", "1/(n_k·δ) Payı", "σ_k (E4 / E6)", "ε_{k,30} (E4 / E6)"],
         rows=[
             ["Grup 1 (Küçük)", "4 istemci (281–316)", "0,200 / 300", "31,6× – 35,6×", "4,73 / 2,18", "2,998 ≤ 3,00 | 7,994 ≤ 8,00"],
             ["Grup 2 (Orta)", "11 istemci (321–383)", "0,167 / 360", "26,1× – 31,2×", "4,34 / 2,01", "2,991 ≤ 3,00 | 7,994 ≤ 8,00"],
             ["Grup 3 (Büyük)", "2 istemci (392–408)", "0,143 / 420", "24,5× – 25,5×", "4,02 / 1,88", "2,993 ≤ 3,00 | 7,995 ≤ 8,00"],
         ],
         widths=[1.85, 2.15, 1.95, 2.00, 1.85, 2.68], font_pt=10.6, hl=(0, 1, 2), left_cols=())

    # SLAYT 9: KALİBRASYON DENETİMİ & DP x INT8 (fig3 + Tablo 3)
    s9 = prs.slides.add_slide(blank)
    _setup(s9, "Tablo 3, gizli eğitim verisine hiç dokunmayan val_proxy kalibrasyonunun ek gizlilik maliyeti olmadan (Δε=0) tanısal train_private ile eşit/hafif üstün doğruluk verdiğini gösteriyor. Düz FP32 ve kesikli INT8 çizgileri tüm rejimlerde örtüşüyor.", 9, TOTAL)
    _header(s9, "4. Deneysel Sonuçlar — RQ2", "Tablo 3: Kalibrasyon Gizlilik Denetimi ve DP × INT8 Etkileşimi")
    _fit(s9, fig_dir / "fig3_dp_quantization_interaction.png", 0.42, 1.06, 12.48, 3.82)
    t9 = s9.shapes.add_table(4, 6, Inches(0.42), Inches(5.00), Inches(12.48), Inches(1.94))
    _tbl(t9.table,
         headers=["Kalibrasyon Protokolü", "D_train Erişimi", "Δε_PTQ", "E3 (DP Yok)", "E5 (ε₁=3,0)", "E7 (ε₂=8,0)"],
         rows=[
             ["val_proxy (v2 Önerilen — D_val)", "Hayır", "0", "90,04% (+0,02)", "71,12% (-0,73)", "78,26% (-0,26)"],
             ["data_free_gaussian (Sentetik N(0,1))", "Hayır", "0", "90,06% (+0,04)", "71,10% (-0,75)", "77,75% (-0,78)"],
             ["train_private (Tanısal D_train)", "Evet", "Riskli", "90,02% (0,00)", "70,97% (-0,88)", "78,20% (-0,32)"],
         ],
         widths=[3.75, 1.65, 1.30, 1.92, 1.93, 1.93], font_pt=10.6, hl=(0,), left_cols=(0,))

    # SLAYT 10: CONFUSION MATRIX (fig5)
    s10 = prs.slides.add_slide(blank)
    _setup(s10, "E1–E7 birleştirilmiş 6×6 karmaşıklık matrisleri DP gürültüsünün statik duruşları hiç bozmadığını (%85,80 recall), dinamik hatanın %97,8'inin yürüyüş/merdiven grubu içinde kaldığını kanıtlıyor.", 10, TOTAL)
    _header(s10, "4. Deneysel Sonuçlar — Karmaşıklık Analizi", "E1–E7 Birleştirilmiş 6×6 Karmaşıklık Matrisleri (Dinamik vs. Statik)")
    _fit(s10, fig_dir / "fig5_confusion_matrices_E1_E7.png", 0.30, 1.04, 8.55, 5.95)
    _card(s10, 8.95, 1.12, 3.95, 2.65, "Yeşil 3×3: Statik Bağışıklık", [
        "E2: %85,05 → E6: %85,35 → E4: %85,80 (Uzanma: %99,76 F1).",
        "Sabit DC yerçekimi vektörü güçlü gradyan üretip gürültüye yenilmez.",
    ], SAGE, TINT_SAGE, 12.0)
    _card(s10, 8.95, 3.98, 3.95, 2.95, "Kırmızı 3×3 & ±%25 Varyans", [
        "Çapraz sızma E4'te sadece %0,84; dinamik hatanın %97,8'i yürüyüş/merdiven grubu içindedir.",
        "E4'te UP (±%25,8) / DOWN (±%26,0) varyansı ağır gürültüde tohum kaymasıdır; E6'da UP ±%5,4'e iner.",
    ], BURGUNDY, TINT_BURGUNDY, 11.7)

    # SLAYT 11: UÇ VERİMLİLİK & LİTERATÜR KONUMLANDIRMASI (fig4)
    s11 = prs.slides.add_slide(blank)
    _setup(s11, "INT8 sıkıştırma boyutu 2,80 kat küçültüp tepe RAM'i %42 azaltıyor. GroupNorm köprüsünün getirdiği 1,59 ms CPU süresi 1.280 ms karar aralığının yalnızca %0,12'sidir. Ağır ve DP'siz literatür modelleriyle fark bilinçli bir uç-gizlilik takasıdır.", 11, TOTAL)
    _header(s11, "4. Deneysel Sonuçlar — RQ3 & Konumlandırma", "Uç Cihaz Kaynak Verimliliği ve Literatürle Sayısal Konumlandırma")
    _fit(s11, fig_dir / "fig4_size_tradeoff_and_per_class_f1.png", 0.35, 1.10, 8.05, 5.80)
    _card(s11, 8.58, 1.16, 4.30, 2.65, "Uç Cihaz Kazanımları", [
        "2,80× Disk: 167,30 → 59,80 KB (~19 KB GroupNorm & ölçek meta verisi).",
        "%42,0 Tepe RAM: 327,64 → 189,95 KB.",
        "GroupNorm CPU gecikmesi: 1,59 ms (1.280 ms'nin %0,12'si).",
    ], SAGE, TINT_SAGE, 12.0)
    _card(s11, 8.58, 4.02, 4.30, 2.86, "Literatürle Sayısal Kıyas", [
        "Sarkar [2]: %99,45 (CWT 2D-CNN, DP/INT8 yok).",
        "Sekaran [3]: %97,25 (183K TCN-GRU, DP/INT8 yok).",
        "Albogamy [7]: %95,60 (FL, DP/INT8 yok).",
        "FedHAR-Q v2: 41K, GroupNorm, sıfır sızıntı, Poisson RDP + 59,8 KB INT8.",
    ], CHARCOAL, CARD_BG, 11.7)

    # SLAYT 12: 5. SONUÇ, SINIRLILIKLAR VE GELECEK
    s12 = prs.slides.add_slide(blank)
    _setup(s12, "Özetle ılımlı örnek düzeyi Rényi DP ile val_proxy statik INT8 kuantizasyon birbirini bozmadan çalışıyor ve E7 dengeli bir uç cihaz noktası sunuyor. Kapsam sınırlarımızı ve gelecek çalışmalarımızı şeffaflıkla sunuyoruz.", 12, TOTAL)
    _header(s12, "5. Sonuç ve Değerlendirme", "Temel Çıkarımlar, Sınırlılıklar ve Gelecek Çalışmalar")
    _card(s12, 0.45, 1.22, 3.98, 5.64, "Temel Sonuçlar", [
        "E2 (%90,02), ham veriyi paylaşmadan merkezi E1'e (%93,47) yaklaşmıştır.",
        "170/170 istemci RDP kaydı doğrulanmış; val_proxy ile Δε_PTQ = 0 korunmuştur.",
        "E7 (%78,26) yıkıcı kayıp yaşamadan boyutu 2,80× ve RAM'i %42 azaltmıştır.",
        "DP kaybının %97,8'i yürüyüş/merdiven grubu içindedir.",
    ], SAGE, TINT_SAGE, 12.6)
    _card(s12, 4.68, 1.22, 3.98, 5.64, "Kapsam Sınırları", [
        "Koruma tüm kullanıcıyı gizleyen istemci düzeyi DP değil örnek düzeyi Poisson DP-SGD'dir [11].",
        "Ampirik üyelik çıkarımı saldırısı (LiRA MIA) [20] test edilmemiştir.",
        "Ölçümler masaüstü CPU'da yapıldığından enerji (mJ) iddiası yoktur.",
    ], BURGUNDY, TINT_BURGUNDY, 12.6)
    _card(s12, 8.91, 1.22, 3.97, 5.64, "Yeniden Üretilebilirlik & Gelecek", [
        "5 sabit tohum, YAML yönetimi ve 19/19 otomatik birim testiyle doğrulandı.",
        "Gömülü ARM donanımında fiziksel güç ölçümü (mJ).",
        "Sıkı DP'de dinamik faz karışmasını azaltmak için QAT + DP-SGD ve LiRA MIA testleri.",
    ], CHARCOAL, CARD_BG, 12.6)

    # SLAYT 13: KAYNAKLAR 1/2
    s13 = prs.slides.add_slide(blank)
    _setup(s13, "Çalışmada yararlandığımız 20 akademik kaynağın ilk üç grubu HAR kıyaslamalarını, federatif öğrenmeyi ve diferansiyel gizlilik temellerini kapsamaktadır.", 13, TOTAL)
    _header(s13, "Kaynaklar (1 / 2)", "Tematik Gruplarına Göre Kaynakça: HAR, FL ve Diferansiyel Gizlilik")
    _card(s13, 0.45, 1.15, 6.10, 2.78, "Grup 1: Sensör Tabanlı HAR ([1]–[4])", [
        "[1] D. Anguita vd., \"A public domain dataset for human activity recognition using smartphones,\" Proc. ESANN, 2013.",
        "[2] A. Sarkar vd., \"Human activity recognition... spatial attention-aided CNN with GA,\" Neural Comput. Appl., 2023.",
        "[3] S. Raja Sekaran vd., \"A hybrid TCN-GRU model... smartphone inertial signals,\" PLOS ONE, 2024.",
        "[4] O. Aouedi vd., \"Federated learning for HAR: Overview, advances, and challenges,\" IEEE OJCOMS, 2024.",
    ], CHARCOAL, CARD_BG, 10.8)
    _card(s13, 0.45, 4.10, 6.10, 2.82, "Grup 2: Federatif Öğrenme ([5]–[8])", [
        "[5] H. B. McMahan vd., \"Communication-efficient learning... (FedAvg),\" AISTATS, 2017.",
        "[6] P. Kairouz vd., \"Advances and open problems in federated learning,\" Found. Trends Mach. Learn., 2021.",
        "[7] F. R. Albogamy, \"Federated learning for IoMT-enhanced HAR... LSTM-GRU,\" Sensors, 2025.",
        "[8] D. J. Beutel vd., \"Flower: A friendly federated learning research framework,\" arXiv:2007.14390, 2020.",
    ], SLATE, TINT_SLATE, 10.8)
    _card(s13, 6.78, 1.15, 6.10, 5.77, "Grup 3: Diferansiyel Gizlilik & Opacus ([9]–[13])", [
        "[9] M. Abadi vd., \"Deep learning with differential privacy (DP-SGD),\" ACM CCS, 2016.",
        "[10] I. Mironov, \"Rényi differential privacy,\" IEEE CSF, 2017.",
        "[11] H. B. McMahan vd., \"Learning differentially private recurrent language models,\" ICLR, 2018.",
        "[12] A. Yousefpour vd., \"Opacus: User-friendly DP library in PyTorch,\" NeurIPS PriML, 2021.",
        "[13] S. Saha vd., \"A multifaceted survey on privacy preservation of federated learning,\" Artif. Intell. Rev., 2024.",
    ], BURGUNDY, TINT_BURGUNDY, 11.4)

    # SLAYT 14: KAYNAKLAR 2/2 & KAPANIŞ
    s14 = prs.slides.add_slide(blank)
    _setup(s14, "Kaynakçamızın son iki grubu uç cihaz INT8 kuantizasyonu ve DP×kuantizasyon kesişimini içermektedir. Dinlediğiniz için çok teşekkür ederim; sorularınızı memnuniyetle yanıtlayabilirim.", 14, TOTAL)
    _header(s14, "Kaynaklar (2 / 2) ve Kapanış", "INT8 Kuantizasyon ve FL'de DP × Kuantizasyon Kesişimi")
    _card(s14, 0.45, 1.18, 5.85, 4.32, "Grup 4: Model Kuantizasyonu ([14]–[16])", [
        "[14] B. Jacob vd., \"Quantization and training of neural networks for efficient integer-arithmetic-only inference,\" CVPR, 2018.",
        "[15] M. Nagel vd., \"A white paper on neural network quantization,\" arXiv:2106.08295, 2021.",
        "[16] A. Gholami vd., \"A survey of quantization methods for efficient neural network inference,\" CRC Press, 2022.",
    ], SAGE, TINT_SAGE, 11.4)
    _card(s14, 6.55, 1.18, 6.33, 4.32, "Grup 5: DP × Kuantizasyon ([17]–[20])", [
        "[17] Y. Youn vd., \"Randomized quantization is all you need for DP in FL,\" arXiv:2306.11913, 2023.",
        "[18] C. Guo vd., \"Privacy-aware compression for FL through numerical mechanism design,\" ICML, 2023.",
        "[19] B. Hasırcıoğlu ve D. Gündüz, \"Communication efficient private FL using dithering,\" IEEE ICASSP, 2024.",
        "[20] T. Kang vd., \"The effect of quantization in FL: A Rényi DP perspective,\" IEEE MeditCom, 2024.",
    ], OCHRE, TINT_OCHRE, 11.2)

    tb_end = s14.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.45), Inches(5.76), Inches(12.43), Inches(1.12))
    tb_end.adjustments[0] = 0.05; tb_end.fill.solid(); tb_end.fill.fore_color.rgb = CHARCOAL; tb_end.line.color.rgb = BURGUNDY; tb_end.line.width = Pt(1.5)
    etf = tb_end.text_frame; etf.vertical_anchor = MSO_ANCHOR.MIDDLE
    ep = etf.paragraphs[0]; ep.alignment = PP_ALIGN.CENTER
    ep.text = "Dinlediğiniz İçin Teşekkür Ederim  —  Sorularınız ve Katkılarınız"
    ep.font.name = "Calibri"; ep.font.size = Pt(20); ep.font.bold = True; ep.font.color.rgb = WHITE

    out_pptx = out_dir / "Seminer_Sunumu_v3.pptx"
    prs.save(str(out_pptx))
    return out_pptx


if __name__ == "__main__":
    p = build_seminar_presentation_v3()
    print(f"[OK v3] Seminer Sunumu Oluşturuldu: {p}")
