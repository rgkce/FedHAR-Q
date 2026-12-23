r"""
FedHAR-Q v2 — Deney Sonuçları ve Bulgular Sunumu Üreticisi
(`v2/code/experiments/build_results_findings_presentation_v2.py`).

Çıktı:
  `v2/docs/FedHAR_Q_v2_Deney_Sonuclari_ve_Bulgular_Sunumu.pptx` (11 slayt, 16:9)

Özellikler:
- Yalnızca `v2` 5 tohumlu (35 koşu) deney sonuçlarına, gizlilik/kalibrasyon denetimlerine,
  tüm `E1–E7` karmaşıklık matrislerine ve teknik bulgulara odaklanan öz ve görsel sunum.
- Tüm 5 yüksek çözünürlüklü (600 DPI) `v2/paper/figures/` grafiğini içerir.
- Her slaydın Konuşmacı Notları (Speaker Notes) kısmında kısa ve net anlatım metni yer alır.
- Mevcut diğer sunum ve bildiri dosyalarına dokunmaz.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Sequence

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

# Akademik Kırmızı / Bordo + Antrasit Paleti
BURGUNDY_DARK = RGBColor(102, 18, 28)   # #66121C Koyu bordo (kapak & üst bant)
CRIMSON = RGBColor(186, 28, 42)         # #BA1C2A Ana kırmızı vurgu
ANTHRACITE = RGBColor(52, 58, 66)       # #343A42 Antrasit kontrast
GREEN = RGBColor(21, 128, 61)           # #15803D Statik / onay yeşili
AMBER = RGBColor(180, 83, 9)            # #B45309 Dikkat / RDP vurgusu

CANVAS_BG = RGBColor(253, 252, 252)
SOFT_BG = RGBColor(246, 244, 244)
TINT_ROSE = RGBColor(253, 242, 243)
TINT_GREEN = RGBColor(238, 250, 242)
TINT_AMBER = RGBColor(254, 246, 232)
TINT_SLATE = RGBColor(241, 243, 245)

DARK_TEXT = RGBColor(30, 28, 30)
MUTED_TEXT = RGBColor(96, 90, 94)
BORDER_CLR = RGBColor(220, 210, 212)
WHITE = RGBColor(255, 255, 255)


def _notes(slide, text: str) -> None:
    slide.notes_slide.notes_text_frame.text = text.strip()


def _bg(slide, color: RGBColor = CANVAS_BG) -> None:
    rect = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    rect.fill.solid()
    rect.fill.fore_color.rgb = color
    rect.line.fill.background()


def _header(slide, title: str, subtitle: str, idx: int, total: int = 11) -> None:
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.92))
    bar.fill.solid()
    bar.fill.fore_color.rgb = BURGUNDY_DARK
    bar.line.fill.background()

    accent = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0.92), Inches(13.333), Inches(0.05))
    accent.fill.solid()
    accent.fill.fore_color.rgb = CRIMSON
    accent.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.45), Inches(0.11), Inches(11.6), Inches(0.76))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p1 = tf.paragraphs[0]
    p1.text = title
    p1.font.name = "Calibri"
    p1.font.size = Pt(21.5)
    p1.font.bold = True
    p1.font.color.rgb = WHITE

    p2 = tf.add_paragraph()
    p2.text = subtitle
    p2.font.name = "Calibri"
    p2.font.size = Pt(12.2)
    p2.font.color.rgb = RGBColor(250, 214, 218)

    nb = slide.shapes.add_textbox(Inches(12.0), Inches(0.28), Inches(0.92), Inches(0.38))
    np = nb.text_frame.paragraphs[0]
    np.alignment = PP_ALIGN.RIGHT
    np.text = f"{idx} / {total}"
    np.font.name = "Calibri"
    np.font.size = Pt(13)
    np.font.bold = True
    np.font.color.rgb = RGBColor(254, 202, 206)

    # Sade alt bilgi şeridi
    ft = slide.shapes.add_textbox(Inches(0.45), Inches(7.17), Inches(12.43), Inches(0.25))
    fp = ft.text_frame.paragraphs[0]
    fp.text = "FedHAR-Q v2  •  5 Tohum (35 Bağımsız Koşu)  •  UCI HAR 9-Kanal Ham Sinyal  •  Rümeysa Gökçe, SDÜ"
    fp.font.name = "Calibri"
    fp.font.size = Pt(9.2)
    fp.font.color.rgb = MUTED_TEXT


def _card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    title: str,
    lines: Sequence[str],
    accent: RGBColor = CRIMSON,
    bg: RGBColor = SOFT_BG,
    font_pt: float = 12.8,
) -> None:
    box = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    box.adjustments[0] = 0.03
    box.fill.solid()
    box.fill.fore_color.rgb = bg
    box.line.color.rgb = accent
    box.line.width = Pt(1.4)

    strip = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(0.42)
    )
    strip.adjustments[0] = 0.08
    strip.fill.solid()
    strip.fill.fore_color.rgb = accent
    strip.line.fill.background()
    stf = strip.text_frame
    stf.vertical_anchor = MSO_ANCHOR.MIDDLE
    sp = stf.paragraphs[0]
    sp.text = f"  {title}"
    sp.font.name = "Calibri"
    sp.font.size = Pt(font_pt + 0.6)
    sp.font.bold = True
    sp.font.color.rgb = WHITE

    tb = slide.shapes.add_textbox(
        Inches(left + 0.16), Inches(top + 0.50), Inches(width - 0.32), Inches(height - 0.58)
    )
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = ln if ln.startswith(("  ", "→", "✓", "✗")) else f"•  {ln}"
        p.font.name = "Calibri"
        p.font.size = Pt(font_pt)
        p.font.color.rgb = DARK_TEXT
        p.space_after = Pt(5.5)


def _kpi(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    value: str,
    label: str,
    sub: str,
    accent: RGBColor = CRIMSON,
    bg: RGBColor = TINT_ROSE,
) -> None:
    rect = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    rect.adjustments[0] = 0.05
    rect.fill.solid()
    rect.fill.fore_color.rgb = bg
    rect.line.color.rgb = accent
    rect.line.width = Pt(1.6)

    tb = slide.shapes.add_textbox(
        Inches(left + 0.10), Inches(top + 0.10), Inches(width - 0.20), Inches(height - 0.18)
    )
    tf = tb.text_frame
    tf.word_wrap = True

    p1 = tf.paragraphs[0]
    p1.alignment = PP_ALIGN.CENTER
    p1.text = value
    p1.font.name = "Calibri"
    p1.font.size = Pt(24)
    p1.font.bold = True
    p1.font.color.rgb = accent
    p1.space_after = Pt(2)

    p2 = tf.add_paragraph()
    p2.alignment = PP_ALIGN.CENTER
    p2.text = label
    p2.font.name = "Calibri"
    p2.font.size = Pt(13)
    p2.font.bold = True
    p2.font.color.rgb = BURGUNDY_DARK
    p2.space_after = Pt(2)

    p3 = tf.add_paragraph()
    p3.alignment = PP_ALIGN.CENTER
    p3.text = sub
    p3.font.name = "Calibri"
    p3.font.size = Pt(11)
    p3.font.color.rgb = MUTED_TEXT


def _fit_pic(slide, img_path: Path, left: float, top: float, w: float, h: float) -> None:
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


def _table(
    table,
    headers: Sequence[str],
    rows: Sequence[Sequence[str]],
    widths: Sequence[float],
    font_pt: float = 10.8,
    hl_rows: Sequence[int] = (),
    left_cols: Sequence[int] = (1,),
) -> None:
    for i, w in enumerate(widths):
        table.columns[i].width = Inches(w)

    for c, h in enumerate(headers):
        cell = table.cell(0, c)
        cell.fill.solid()
        cell.fill.fore_color.rgb = BURGUNDY_DARK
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
        bg = RGBColor(252, 228, 230) if hl else (SOFT_BG if r_idx % 2 == 1 else WHITE)
        for c_idx, val in enumerate(row):
            cell = table.cell(r_idx + 1, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if c_idx in left_cols else PP_ALIGN.CENTER
            p.text = val
            p.font.name = "Calibri"
            p.font.size = Pt(font_pt - 0.3)
            p.font.bold = hl or (c_idx == 0)
            p.font.color.rgb = BURGUNDY_DARK if hl else DARK_TEXT


def build_results_findings_presentation() -> Path:
    fig_dir = get_path("paper/figures")
    out_dir = get_path("docs")
    out_dir.mkdir(parents=True, exist_ok=True)

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    TOTAL = 11

    # =========================================================================
    # SLAYT 1: KAPAK
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    _bg(s1, BURGUNDY_DARK)
    _notes(
        s1,
        "Bu sunumda FedHAR-Q v2 çalışmamızın 5 rastgele tohumla gerçekleştirilen 35 deney koşusundan elde ettiğimiz "
        "temel sonuçları, gizlilik ve kalibrasyon doğrulamalarını ve E1–E7 karmaşıklık matrisi bulgularını "
        "kısa ve görsel bir akışla paylaşacağım.",
    )

    rail = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.82), Inches(1.18), Inches(0.12), Inches(3.65))
    rail.fill.solid()
    rail.fill.fore_color.rgb = RGBColor(239, 68, 68)
    rail.line.fill.background()

    badge = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.18), Inches(1.18), Inches(4.5), Inches(0.44))
    badge.fill.solid()
    badge.fill.fore_color.rgb = RGBColor(145, 24, 36)
    badge.line.color.rgb = RGBColor(248, 165, 170)
    bp = badge.text_frame.paragraphs[0]
    bp.alignment = PP_ALIGN.CENTER
    bp.text = "DENEY SONUÇLARI VE BULGULAR SUNUMU (v2)"
    bp.font.name = "Calibri"
    bp.font.size = Pt(12)
    bp.font.bold = True
    bp.font.color.rgb = RGBColor(254, 226, 226)

    tb1 = s1.shapes.add_textbox(Inches(1.18), Inches(1.82), Inches(11.2), Inches(3.0))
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
    p2.text = "5 Tohumlu (35 Koşu) Deney Sonuçları, Gizlilik Denetimleri ve Dinamik–Statik Karmaşıklık Bulguları"
    p2.font.name = "Calibri"
    p2.font.size = Pt(17)
    p2.font.color.rgb = RGBColor(254, 205, 211)
    p2.space_after = Pt(14)

    p3 = tf1.add_paragraph()
    p3.text = "Rümeysa Gökçe  |  Bilgisayar Mühendisliği Bölümü, Süleyman Demirel Üniversitesi"
    p3.font.name = "Calibri"
    p3.font.size = Pt(14.5)
    p3.font.color.rgb = RGBColor(244, 232, 234)

    cover_kpis = [
        ("35 Koşu", "7 Koşul × 5 Tohum\n14.735 tahmin / koşul"),
        ("170 / 170", "İstemci Bazlı Poisson RDP\nSıfır Bütçe Aşımı"),
        ("Δε = 0", "Ayrık val_proxy INT8\nSaf Post-Processing"),
        ("2,80× & %42", "Disk (59,80 KB) &\nTepe RAM Tasarrufu"),
    ]
    for i, (cv, cd) in enumerate(cover_kpis):
        cx = 0.82 + i * 2.98
        cb = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(cx), Inches(5.32), Inches(2.76), Inches(1.42))
        cb.fill.solid()
        cb.fill.fore_color.rgb = RGBColor(135, 22, 34)
        cb.line.color.rgb = RGBColor(252, 211, 77) if i == 2 else RGBColor(248, 165, 170)
        ctf = cb.text_frame
        ctf.word_wrap = True
        cp1 = ctf.paragraphs[0]
        cp1.alignment = PP_ALIGN.CENTER
        cp1.text = cv
        cp1.font.name = "Calibri"
        cp1.font.size = Pt(20)
        cp1.font.bold = True
        cp1.font.color.rgb = RGBColor(253, 230, 138) if i == 2 else WHITE
        cp2 = ctf.add_paragraph()
        cp2.alignment = PP_ALIGN.CENTER
        cp2.text = cd
        cp2.font.name = "Calibri"
        cp2.font.size = Pt(12)
        cp2.font.color.rgb = RGBColor(252, 220, 224)

    # =========================================================================
    # SLAYT 2: DENEY KURGUSU VE PROTOKOL ÖZETİ
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    _bg(s2)
    _header(s2, "1. Deney Kurgusu ve Değerlendirme Protokolü", "Sıfır veri sızıntılı kişi bazlı ayrım, ortak ağ ve üç araştırma sorusu", 2, TOTAL)
    _notes(
        s2,
        "Sonuçlara geçmeden önce deney düzenini özetlersek: 30 katılımcıyı kişi düzeyinde 17 gizli eğitim istemcisi, "
        "4 doğrulama/vekil kalibrasyon katılımcısı ve 9 kilitli test katılımcısı olarak ayırdık. "
        "Tüm 7 koşul ortak 41.286 parametreli GroupNorm 1D-CNN üzerinde 5 tohumla (35 koşu) değerlendirildi.",
    )

    _kpi(s2, 0.45, 1.25, 2.92, 1.85, "17 Kişi", "Gizli FL İstemcisi", "5.879 pencere (281–408/kişi)\nDoğal Non-IID dağılım", CRIMSON, TINT_ROSE)
    _kpi(s2, 3.62, 1.25, 2.92, 1.85, "4 Kişi", "Doğrulama & Vekil (D_val)", "1.473 pencere\nModel seçimi + INT8 kalibr.", AMBER, TINT_AMBER)
    _kpi(s2, 6.79, 1.25, 2.92, 1.85, "9 Kişi", "Kilitli Test (D_test)", "2.947 pencere / tohum\n14.735 birleştirilmiş tahmin", GREEN, TINT_GREEN)
    _kpi(s2, 9.96, 1.25, 2.92, 1.85, "41.286", "Ortak FedHAR1DCNN", "3× Conv1d + GroupNorm(8)\nAdaptiveAvgPool1d(4)", ANTHRACITE, TINT_SLATE)

    _card(
        s2, 0.45, 3.38, 6.08, 3.55,
        "v2 Protokolünde Sağlanan 3 Güvence",
        [
            "Gerçek Poisson DP-SGD: Opacus DPDataLoader ve sabit beklenen yığın paydası B_k* ile teorik RDP varsayımı %100 sağlandı.",
            "Saf Post-Processing Kalibrasyonu: INT8 gözlemcileri gizli D_train yerine ayrık D_val vekil kümesinde (val_proxy) çalıştırıldı (Δε = 0).",
            "Tekil CPU Adil Kıyaslama: 8 çekirdekli Intel64, 16 GB RAM, Python 3.13, PyTorch 2.12 (onednn), Flower 1.43, Opacus 1.6.",
        ],
        accent=BURGUNDY_DARK, bg=SOFT_BG, font_pt=12.6,
    )
    _card(
        s2, 6.80, 3.38, 6.08, 3.55,
        "Değerlendirdiğimiz 3 Araştırma Sorusu",
        [
            "RQ1 (Gizlilik Etkisi): Sıkı (ε₁=3,0) ve ılımlı (ε₂=8,0) Poisson DP bütçeleri genel doğruluğu ile dinamik/statik sınıfları nasıl etkiler?",
            "RQ2 (DP × INT8): Gizli eğitim verisine dokunmayan statik INT8 dönüşümü, DP gürültülü modellerde ek kayıp yaratır mı?",
            "RQ3 (Uç Cihaz Dengesi): Doğruluk, disk boyutu (KB), tepe bellek (KB) ve CPU gecikmesi (ms) arasında nasıl bir ödünleşim oluşur?",
        ],
        accent=CRIMSON, bg=TINT_ROSE, font_pt=12.6,
    )

    # =========================================================================
    # SLAYT 3: ANA DENEY SONUÇ TABLOSU (E1–E7)
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    _bg(s3)
    _header(s3, "2. Ana Deney Sonuçları: E1–E7 Özeti (5 Tohum = 35 Koşu)", "Kilitli 9 kişilik test kümesi (2.947 pencere/tohum) üzerinde Ortalama ± Standart Sapma", 3, TOTAL)
    _notes(
        s3,
        "Ana sonuç tablomuzda 7 koşulun tamamı yer alıyor. Merkezi üst sınır E1 %93,47; gizliliksiz federatif model E2 %90,02. "
        "Ilımlı DP altında E6 %78,52 ve saf INT8 karşılığı E7 %78,26 doğrulukla 59,80 KB boyuta ve %42 daha düşük RAM'e iniyor.",
    )

    t3 = s3.shapes.add_table(8, 9, Inches(0.40), Inches(1.25), Inches(12.53), Inches(4.42))
    _table(
        t3.table,
        headers=["Kod", "Eğitim & Gizlilik Koşulu", "Maks. ε_k", "Ort. σ_k", "Temsil", "Test Acc (%)", "Macro-F1 (%)", "Boyut / RAM (KB)", "Gecikme (ms)"],
        rows=[
            ["E1", "Merkezi Üst Sınır (DP Yok)", "∞", "—", "FP32", "93,47 ± 1,04", "93,45 ± 1,04", "167,3 / 327,6", "0,342 ± 0,060"],
            ["E2", "Federatif FedAvg (DP Yok)", "∞", "—", "FP32", "90,02 ± 0,78", "90,11 ± 0,81", "167,3 / 327,6", "0,348 ± 0,059"],
            ["E3", "FL + Saf INT8 (val_proxy)", "∞", "—", "INT8", "90,04 ± 0,83", "90,13 ± 0,86", "59,8 / 190,0", "1,488 ± 0,174"],
            ["E4", "FL + Poisson DP (ε₁=3,0)", "3,00", "4,39", "FP32", "71,85 ± 4,78", "68,83 ± 7,26", "167,3 / 327,6", "0,386 ± 0,028"],
            ["E5", "FL + Sıkı DP + INT8 (Δε=0)", "3,00", "4,39", "INT8", "71,12 ± 4,57", "67,75 ± 7,13", "59,8 / 190,0", "1,625 ± 0,170"],
            ["E6", "FL + Poisson DP (ε₂=8,0)", "7,99", "2,03", "FP32", "78,52 ± 3,46", "77,20 ± 4,76", "167,3 / 327,6", "0,371 ± 0,024"],
            ["E7", "FL + Ilımlı DP + INT8 (Δε=0)", "7,99", "2,03", "INT8", "78,26 ± 3,42", "76,90 ± 4,84", "59,8 / 190,0", "1,591 ± 0,064"],
        ],
        widths=[0.66, 2.86, 0.96, 0.85, 0.80, 1.56, 1.56, 1.78, 1.50],
        font_pt=11.0,
        hl_rows=(2, 6),
    )

    _card(
        s3, 0.40, 5.86, 12.53, 1.12,
        "Öne Çıkan İki Pratik Uç Cihaz Çalışma Noktası",
        [
            "E3 (DP yok, FL + INT8): %90,04 doğruluk, 59,80 KB disk, %42 RAM tasarrufu  |  E7 (Doğrulanmış DP ε_k ≤ 7,99, FL + INT8): %78,26 doğruluk, Δε_PTQ = 0, 59,80 KB disk, 160,64 MB toplam iletişim (30 tur).",
        ],
        accent=GREEN, bg=TINT_GREEN, font_pt=12.4,
    )

    # =========================================================================
    # SLAYT 4: GENEL BAŞARIM GRAFİĞİ (fig1)
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    _bg(s4)
    _header(s4, "3. Genel Başarım Karşılaştırması (E1–E7)", "Test Accuracy ve Macro-F1 dağılımları — 5 rastgele tohum ortalaması ± standart sapma", 4, TOTAL)
    _notes(
        s4,
        "Sütun grafiğinde üç ana desen göze çarpıyor: Birincisi E2 gizliliksiz FL merkezi modele yalnızca 3,45 puan uzaklıkta. "
        "İkincisi ε=8'den ε=3'e inince gürültü varyansı 4,67 kat büyüdüğü için doğruluk 6,67 puan geriliyor. "
        "Üçüncüsü her çiftte INT8 sütunu FP32 ile neredeyse aynı boyda.",
    )

    _fit_pic(s4, fig_dir / "fig1_accuracy_f1_comparison.png", 0.35, 1.16, 8.20, 5.82)
    _kpi(s4, 8.75, 1.24, 4.13, 1.72, "93,47 → 90,02%", "E1 (Merkezi) vs. E2 (FL)", "Sadece 3,45 puan fark; tamamı\nOturma/Ayakta duruş heterojenliği", ANTHRACITE, TINT_SLATE)
    _kpi(s4, 8.75, 3.16, 4.13, 1.72, "78,52 vs. 71,85%", "E6 (ε₂=8,0) vs. E4 (ε₁=3,0)", "Gürültü varyansı (σ²) 4,67×\narttığında 6,67 puan düşüş", AMBER, TINT_AMBER)
    _kpi(s4, 8.75, 5.08, 4.13, 1.82, "[-0,73, +0,02]", "FP32 → INT8 Fark Aralığı", "E2→E3: +0,02  |  E6→E7: -0,26\nE4→E5: -0,73 (yıkıcı kayıp yok)", GREEN, TINT_GREEN)

    # =========================================================================
    # SLAYT 5: YAKINSAMA VE 17 İSTEMCİLİ POISSON RDP DOĞRULAMASI (fig2)
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    _bg(s5)
    _header(s5, "4. Bulgu 1 (RQ1): Yakınsama ve 17 İstemci Poisson RDP Doğrulaması", "170/170 istemci-tohum kaydında δ << 1/n_k ve sıfır bütçe aşımı", 5, TOTAL)
    _notes(
        s5,
        "Şekil 2'de sol panel 30 iletişim turu boyunca doğrulama Macro-F1 yakınsamasını, sağ panel ise 17 istemcinin bireysel "
        "Rényi DP bütçe bandını gösteriyor. Her istemciye kendi adım sayısına göre σ_k kalibre edildiği için min-maks bandı çok dar "
        "ve 30. tur sonunda hiçbir istemci hedef bütçeyi aşmıyor.",
    )

    _fit_pic(s5, fig_dir / "fig2_convergence_and_epsilon_curves.png", 0.42, 1.08, 12.48, 3.78)

    t5 = s5.shapes.add_table(4, 6, Inches(0.42), Inches(4.98), Inches(12.48), Inches(2.00))
    _table(
        t5.table,
        headers=["Poisson Grubu", "İstemci & n_k", "Örnekleme q_k / Adım T_k", "δ Güvenlik Payı (1/n_k·δ)", "Kalibre σ_k (E4 / E6)", "30. Tur ε_{k,30} (E4 / E6)"],
        rows=[
            ["Grup 1 (Küçük)", "4 istemci (281–316)", "q_k = 0,200  |  T_k = 300", "31,6× – 35,6×", "4,7266 / 2,1765", "2,9983 ≤ 3,00  |  7,9939 ≤ 8,00"],
            ["Grup 2 (Orta)", "11 istemci (321–383)", "q_k = 0,167  |  T_k = 360", "26,1× – 31,2×", "4,3359 / 2,0093", "2,9912 ≤ 3,00  |  7,9941 ≤ 8,00"],
            ["Grup 3 (Büyük)", "2 istemci (392–408)", "q_k = 0,143  |  T_k = 420", "24,5× – 25,5×", "4,0234 / 1,8799", "2,9928 ≤ 3,00  |  7,9945 ≤ 8,00"],
        ],
        widths=[1.82, 2.08, 2.28, 2.12, 1.85, 2.33],
        font_pt=10.8,
        hl_rows=(0, 1, 2),
        left_cols=(),
    )

    # =========================================================================
    # SLAYT 6: KALİBRASYON GİZLİLİK DENETİMİ VE DP × INT8 ETKİLEŞİMİ (fig3)
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    _bg(s6)
    _header(s6, "5. Bulgu 2 (RQ2): Kalibrasyon Gizlilik Denetimi ve DP × INT8 Etkileşimi", "Üç kalibrasyon protokolünün 45 dönüşüm üzerinden karşılaştırması", 6, TOTAL)
    _notes(
        s6,
        "INT8 aktivasyon kalibrasyonunu gizli eğitim verisi yerine 4 kişilik ayrık doğrulama/vekil kümesine taşıdığımızda "
        "hem matematiksel post-processing bağışıklığı korunuyor (Δε=0) hem de doğruluk kaybı yaşanmıyor. "
        "Hatta sentetik N(0,1) kalibrasyonu bile Z-skor ve GroupNorm sayesinde çok yakın doğruluk veriyor.",
    )

    _fit_pic(s6, fig_dir / "fig3_dp_quantization_interaction.png", 0.42, 1.08, 12.48, 3.78)

    t6 = s6.shapes.add_table(4, 6, Inches(0.42), Inches(4.98), Inches(12.48), Inches(2.00))
    _table(
        t6.table,
        headers=["Kalibrasyon Protokolü", "Gizli D_train Erişimi", "Saf Post-Processing", "E3 (DP Yok) INT8", "E5 (ε₁=3,0) INT8", "E7 (ε₂=8,0) INT8"],
        rows=[
            ["val_proxy (v2 Önerilen — D_val)", "HAYIR (Sıfır)", "EVET (Δε_PTQ = 0)", "90,04% (+0,02)", "71,12% (-0,73)", "78,26% (-0,26)"],
            ["data_free_gaussian (Sentetik N(0,1))", "HAYIR (Sıfır İnsan Verisi)", "EVET (Δε_PTQ = 0)", "90,06% (+0,04)", "71,10% (-0,75)", "77,75% (-0,78)"],
            ["train_private (Tanısal D_train)", "EVET (Aralık Sorgusu)", "HAYIR (Riskli)", "90,02% (0,00)", "70,97% (-0,88)", "78,20% (-0,32)"],
        ],
        widths=[3.25, 2.15, 2.12, 1.65, 1.65, 1.66],
        font_pt=10.8,
        hl_rows=(0,),
    )

    # =========================================================================
    # SLAYT 7: E1–E7 CONFUSION MATRIX (fig5 — ANA FİZİKSEL BULGU)
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    _bg(s7)
    _header(s7, "6. Bulgu 3: E1–E7 Karmaşıklık Matrisleri (Dinamik vs. Statik)", "Koşul başına 14.735 birleştirilmiş test tahmini  |  Kırmızı: 3×3 Dinamik  |  Yeşil: 3×3 Statik", 7, TOTAL)
    _notes(
        s7,
        "Bildirimizin en çarpıcı bulgusu burada: Yeşil 3×3 statik duruş bloğu (oturma, ayakta, uzanma) DP gürültüsünden hiç etkilenmiyor; "
        "en ağır gürültüde (E4, ε=3,0) bile doğru tanıma %85,80 (uzanma %99,76). "
        "Kırmızı 3×3 dinamik blokta ise çapraz sızma %0,84'te kalıyor; yani dinamik hatanın %97,8'i yürüyüş ve merdiven sınıflarının kendi içinde.",
    )

    _fit_pic(s7, fig_dir / "fig5_confusion_matrices_E1_E7.png", 0.30, 1.05, 8.58, 6.02)

    _card(
        s7, 8.98, 1.15, 3.92, 2.75,
        "Yeşil 3×3: Statik Bağışıklık",
        [
            "E2: %85,05 → E6: %85,35 → E4: %85,80 (LAYING: %99,76 F1).",
            "128 adım boyunca yönü sabit DC yerçekimi vektörü gürültüye yenilmez.",
        ],
        accent=GREEN, bg=TINT_GREEN, font_pt=12.4,
    )
    _card(
        s7, 8.98, 4.10, 3.92, 2.86,
        "Kırmızı 3×3: %97,8 Grup İçi",
        [
            "Dinamik ↔ Statik çapraz sızma E4'te bile sadece %0,84 (%99+ hareket ayrımı).",
            "Hatanın %97,8'i yürüme, merdiven çıkma ve merdiven inme faz karışmasıdır.",
        ],
        accent=CRIMSON, bg=TINT_ROSE, font_pt=12.4,
    )

    # =========================================================================
    # SLAYT 8: SINIF BAZLI F1 VE DİNAMİK–STATİK BLOK TABLOSU
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    _bg(s8)
    _header(s8, "7. Sınıf Bazlı F1 Skorları ve Blok Ayrıştırması (%, 5 Tohum)", "Statik sınıflarda kararlılık, sıkı DP'de merdiven sınıflarında yüksek varyans", 8, TOTAL)
    _notes(
        s8,
        "Sınıf bazlı F1 tablosunda sıkı DP (E4/E5) altında UPSTAIRS ve DOWNSTAIRS standart sapmalarının ±%25 bandına çıktığını görüyoruz. "
        "Bunun nedeni ağır gürültüde farklı tohumların dinamik tahminleri farklı baskın yürüyüş sınıflarına kaydırmasıdır; "
        "bütçe ε₂=8,0'a (E6) gevşetildiğinde UPSTAIRS varyansı ±%5,44'e daralıyor.",
    )

    t8 = s8.shapes.add_table(8, 10, Inches(0.36), Inches(1.22), Inches(12.60), Inches(4.15))
    _table(
        t8.table,
        headers=["Kod", "WALKING", "UPSTAIRS", "DOWNSTAIRS", "SITTING", "STANDING", "LAYING", "Dinamik Rec.", "Statik Rec.", "Sızma"],
        rows=[
            ["E1", "98,04 ± 0,97", "95,40 ± 1,84", "94,93 ± 1,73", "84,71 ± 1,67", "87,84 ± 2,69", "99,80 ± 0,20", "96,55%", "90,73%", "0,38%"],
            ["E2", "98,02 ± 1,46", "92,37 ± 1,21", "93,53 ± 2,09", "77,89 ± 1,31", "80,91 ± 0,71", "97,96 ± 1,18", "95,61%", "85,05%", "1,03%"],
            ["E3", "98,00 ± 1,44", "92,37 ± 1,20", "93,53 ± 2,09", "77,95 ± 1,43", "80,96 ± 0,83", "97,94 ± 1,18", "95,61%", "85,08%", "1,04%"],
            ["E4", "59,54 ± 4,49", "54,65 ± 25,79", "42,71 ± 26,02", "75,57 ± 1,52", "80,72 ± 0,97", "99,76 ± 0,19", "56,16%", "85,80%", "0,84%"],
            ["E5", "59,36 ± 3,83", "51,95 ± 26,36", "39,03 ± 24,53", "75,75 ± 1,39", "80,67 ± 0,90", "99,78 ± 0,19", "54,62%", "85,80%", "0,82%"],
            ["E6", "65,69 ± 6,48", "75,74 ± 5,44", "66,80 ± 22,87", "75,80 ± 1,66", "80,39 ± 1,07", "98,80 ± 1,37", "70,84%", "85,35%", "1,47%"],
            ["E7", "65,50 ± 5,08", "75,06 ± 6,85", "65,84 ± 23,89", "75,81 ± 1,72", "80,36 ± 1,09", "98,82 ± 1,35", "70,30%", "85,33%", "1,44%"],
        ],
        widths=[0.66, 1.38, 1.48, 1.48, 1.36, 1.36, 1.36, 1.24, 1.24, 1.04],
        font_pt=10.3,
        hl_rows=(3, 5),
        left_cols=(),
    )

    _card(
        s8, 0.36, 5.58, 12.60, 1.36,
        "Neden E4/E5 Merdiven Sınıflarında ±%25 Yüksek Standart Sapma Oluştu?",
        [
            "Yoğun Gauss gürültüsü (σ_k ≈ 4,39) altında farklı tohumlar dinamik yürüyüş tahminlerini kimi koşulda WALKING'e, kimi koşulda merdiven sınıflarından birine yönlendirir; ε₂=8,0 (E6) bütçesinde ince adım filtreleri kararlılaşır ve UPSTAIRS standart sapması ±%5,44'e daralır.",
        ],
        accent=AMBER, bg=TINT_AMBER, font_pt=12.2,
    )

    # =========================================================================
    # SLAYT 9: UÇ CİHAZ KAYNAK VERİMLİLİĞİ VE GROUPNORM GECİKMESİ (fig4)
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    _bg(s9)
    _header(s9, "8. Bulgu 4 (RQ3): Uç Cihaz Kaynak Verimliliği ve GroupNorm Hızı", "Model boyutu–doğruluk ödünleşimi, sınıf F1 ısı haritası ve gerçek zamanlı bütçe", 9, TOTAL)
    _notes(
        s9,
        "Uç cihaz kaynak verimliliğinde statik INT8 tüm rejimlerde disk boyutunu 2,80 kat küçültüp tepe RAM kullanımını %42 azaltıyor. "
        "DP uyumlu GroupNorm evrişim ağırlığına katlanamadığı için oluşan ~1,59 ms CPU gecikmesi 1.280 ms'lik karar periyodunun yalnızca %0,12'si.",
    )

    _fit_pic(s9, fig_dir / "fig4_size_tradeoff_and_per_class_f1.png", 0.35, 1.15, 8.05, 5.82)
    _kpi(s9, 8.60, 1.22, 4.28, 1.68, "2,80× (59,80 KB)", "Disk Boyutu Küçülmesi", "167,30 KB → 59,80 KB\n(~19 KB GroupNorm & ölçek verisi)", CRIMSON, TINT_ROSE)
    _kpi(s9, 8.60, 3.10, 4.28, 1.68, "%42,0 Tasarruf", "Tepe Çıkarım Belleği (RAM)", "327,64 KB → 189,95 KB\nDar SRAM'li uç cihazlara uygun", GREEN, TINT_GREEN)
    _card(
        s9, 8.60, 4.96, 4.28, 2.00,
        "GroupNorm Köprüsü: 1,59 ms",
        [
            "GroupNorm evrişime katlanamadığından CPU süresi 0,37 ms → 1,59 ms olur.",
            "1.280 ms akış aralığının yalnızca %0,12'sidir!",
        ],
        accent=ANTHRACITE, bg=TINT_SLATE, font_pt=12.0,
    )

    # =========================================================================
    # SLAYT 10: LİTERATÜRLE KONUMLANDIRMA VE SINIRLILIKLAR
    # =========================================================================
    s10 = prs.slides.add_slide(blank)
    _bg(s10)
    _header(s10, "9. Literatürle Sayısal Konumlandırma ve Kapsam Sınırları", "Ağır merkezi/FL modellerle adil takas ve çalışmanın üç şeffaf sınırlılığı", 10, TOTAL)
    _notes(
        s10,
        "Sonuçlarımızı literatürdeki daha ağır modellerle kıyasladığımızda birkaç puanlık farkın DP uyumlu GroupNorm, "
        "41K kompakt parametre, 59,80 KB INT8 boyut ve sıfır sızıntılı kişi bazlı protokol için bilinçli bir takas olduğunu görüyoruz. "
        "Sınırlılıklar bölümünde örnek düzeyi DP kapsamını, MIA testi yokluğunu ve CPU simülasyonunu açıkça belirtiyoruz.",
    )

    t10 = s10.shapes.add_table(5, 5, Inches(0.45), Inches(1.28), Inches(12.43), Inches(2.52))
    _table(
        t10.table,
        headers=["Çalışma", "Mimari / Ön İşleme", "Doğruluk", "DP Garantisi", "INT8 Uç Boyutu"],
        rows=[
            ["Sarkar vd. [2] (2023)", "CWT 2D-CNN + GA (Merkezi)", "%99,45", "Yok", "Yok (FP32)"],
            ["Raja Sekaran vd. [3] (2024)", "TCN-GRU, ~183K (Merkezi)", "%97,25", "Yok", "Yok (FP32)"],
            ["Albogamy [7] (2025)", "1D-CNN + LSTM-GRU (FL)", "%95,60", "Yok", "Yok (FP32)"],
            ["FedHAR-Q v2 (Bu Çalışma)", "Ham 9-Ch 1D-CNN, 41K (GN)", "E1:%93,5 | E2:%90,0 | E7:%78,3", "Poisson RDP (Δε=0)", "59,80 KB (2,80×)"],
        ],
        widths=[2.75, 3.00, 2.78, 2.05, 1.85],
        font_pt=11.0,
        hl_rows=(3,),
    )

    _card(
        s10, 0.45, 4.08, 12.43, 2.86,
        "Şeffaf Biçimde Belirtilen 3 Bilimsel Sınırlılık",
        [
            "1) Örnek Düzeyi vs. İstemci Düzeyi DP: 17 istemcili küçük sensör kümesinde user-level DP modeli susturduğundan yerel 2,56 sn pencereleri koruyan örnek düzeyi Poisson DP-SGD uygulanmıştır [11].",
            "2) Kuramsal Üst Sınır: Raporlanan (ε_k, δ) değerleri formel RDP sınırlarıdır; ampirik üyelik çıkarımı saldırıları (LiRA MIA) bu çalışmanın kapsamı dışındadır [20].",
            "3) Masaüstü CPU Ölçümü: Fiziksel akım/güç ölçer bağlanmadığından batarya ömrü veya miliJoule enerji tasarrufu iddiasında bulunulmamıştır.",
        ],
        accent=BURGUNDY_DARK, bg=SOFT_BG, font_pt=12.6,
    )

    # =========================================================================
    # SLAYT 11: ÖNE ÇIKAN 4 BULGU VE SONUÇ
    # =========================================================================
    s11 = prs.slides.add_slide(blank)
    _bg(s11)
    _header(s11, "10. Genel Sonuç ve Öne Çıkan 4 Bulgu", "FedHAR-Q v2 deney sonuçlarından çıkarılan temel mesajlar", 11, TOTAL)
    _notes(
        s11,
        "Özetle dört temel bulgumuz var: 17/17 istemcide doğrulanan Poisson RDP ve sıfır ek maliyetli val_proxy kalibrasyonu, "
        "DP × INT8'de yıkıcı kayıp olmaması, statik duruş bağışıklığı ile dinamik hatanın %97,8'inin yürüyüş bloğu içinde kalması "
        "ve 2,80× boyut ile %42 RAM tasarrufu. Teşekkür ederim.",
    )

    takeaways = [
        ("1. Doğrulanmış Gizlilik & Sıfır Sızıntı", "170/170 istemci-tohum kaydında ε_{k,30} ≤ 3,00 / 7,99 ve δ << 1/n_k doğrulandı; ayrık val_proxy ile Δε_PTQ = 0 korundu.", CRIMSON, TINT_ROSE),
        ("2. DP × INT8 Çatışmıyor", "Tüm gizlilik rejimlerinde ΔAcc ∈ [-0,73%, +0,02%]; 8-bit yuvarlama gürültülü ağırlıklarda yıkıcı kayıp doğurmadı.", GREEN, TINT_GREEN),
        ("3. Dinamik–Statik Spektral Ayrım", "Statik duruşlar ε=3,0'da dahi %85,80 ile korundu; dinamik hatanın %97,8'i yürüyüş/merdiven grubu içine hapsoldu.", AMBER, TINT_AMBER),
        ("4. Pratik Uç Cihaz Kazanımı", "E7 (%78,26 doğruluk) ile 2,80× küçülme (59,80 KB), %42,0 RAM tasarrufu ve 1,59 ms (%0,12 bütçe) çıkarım hızı.", ANTHRACITE, TINT_SLATE),
    ]
    for i, (tt, td, acc, bgc) in enumerate(takeaways):
        lx = 0.45 if i % 2 == 0 else 6.80
        ty = 1.28 if i < 2 else 3.55
        _card(s11, lx, ty, 6.08, 2.02, tt, [td], accent=acc, bg=bgc, font_pt=13.2)

    end_bar = s11.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.45), Inches(5.88), Inches(12.43), Inches(1.06))
    end_bar.adjustments[0] = 0.04
    end_bar.fill.solid()
    end_bar.fill.fore_color.rgb = BURGUNDY_DARK
    end_bar.line.color.rgb = CRIMSON
    end_bar.line.width = Pt(1.5)
    etf = end_bar.text_frame
    etf.vertical_anchor = MSO_ANCHOR.MIDDLE
    ep = etf.paragraphs[0]
    ep.alignment = PP_ALIGN.CENTER
    ep.text = "Dinlediğiniz İçin Teşekkür Ederim  —  Sorularınız ve Katkılarınız"
    ep.font.name = "Calibri"
    ep.font.size = Pt(19.5)
    ep.font.bold = True
    ep.font.color.rgb = WHITE

    out_pptx = out_dir / "FedHAR_Q_v2_Deney_Sonuclari_ve_Bulgular_Sunumu.pptx"
    prs.save(str(out_pptx))
    return out_pptx


if __name__ == "__main__":
    p = build_results_findings_presentation()
    print(f"[OK v2 Results Deck] {p}")
