r"""
FedHAR-Q v3 (42 Kaynaklı Güncel Çalışma) — Akademik Seminer Sunumu Oluşturucu.

Tasarım: Beamer Metropolis esintili temiz akademik tema (16:9)
Renkler: Koyu Ardışık Slate (#23373B), Akademik Bordo/Kırmızı (#8B1E24), Açık Gri (#F4F6F8)
Çıktı  : `v3/docs/Seminer_Sunumu_v3.pptx` (15 slayt, 3 gömülü v3 yüksek çözünürlüklü şekil)
"""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

FIG_DIR = Path("v3/paper/figures")
OUT_PPTX = Path("v3/docs/Seminer_Sunumu_v3.pptx")

SLATE = RGBColor(0x23, 0x37, 0x3B)
CRIMSON = RGBColor(0x8B, 0x1E, 0x24)
BG_LIGHT = RGBColor(0xFA, 0xFA, 0xFA)
CARD_BG = RGBColor(0xF0, 0xF2, 0xF4)
TEXT_DARK = RGBColor(0x1F, 0x29, 0x37)
MUTED = RGBColor(0x5B, 0x67, 0x70)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
LINE_COL = RGBColor(0xCB, 0xD5, 0xE1)

FONT = "Calibri"


def _set_bg(slide, color: RGBColor) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def _add_rect(slide, x, y, w, h, fill: RGBColor, line: RGBColor | None = None):
    sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line
        sh.line.width = Pt(0.75)
    return sh


def _add_tb(slide, x, y, w, h, text: str, size=14, bold=False, italic=False, color=TEXT_DARK, align=PP_ALIGN.LEFT):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Pt(4)
    tf.margin_right = Pt(4)
    tf.margin_top = Pt(2)
    tf.margin_bottom = Pt(2)
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.name = FONT
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    return tb


def _add_bullets(slide, x, y, w, h, items: list[tuple[str, str]], size=13.5, space_after=8):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Pt(6)
    tf.margin_right = Pt(6)
    tf.margin_top = Pt(4)
    tf.margin_bottom = Pt(4)
    for i, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.18
        r0 = p.add_run()
        r0.text = "▪  "
        r0.font.name = FONT; r0.font.size = Pt(size); r0.font.bold = True; r0.font.color.rgb = CRIMSON
        if lead:
            r1 = p.add_run()
            r1.text = lead + " "
            r1.font.name = FONT; r1.font.size = Pt(size); r1.font.bold = True; r1.font.color.rgb = SLATE
        r2 = p.add_run()
        r2.text = body
        r2.font.name = FONT; r2.font.size = Pt(size); r2.font.color.rgb = TEXT_DARK
    return tb


def _chrome(slide, title: str, sec_label: str, page_num: int, total: int = 15) -> None:
    _set_bg(slide, BG_LIGHT)
    _add_rect(slide, 0, 0, 13.333, 0.88, SLATE)
    _add_rect(slide, 0, 0.88, 13.333, 0.05, CRIMSON)
    _add_tb(slide, 0.55, 0.14, 10.8, 0.30, sec_label.upper(), size=9.5, bold=True, color=RGBColor(0xD7, 0xE1, 0xE3))
    _add_tb(slide, 0.55, 0.34, 12.1, 0.48, title, size=20, bold=True, color=WHITE)
    _add_rect(slide, 0.55, 7.06, 12.23, 0.015, LINE_COL)
    _add_tb(slide, 0.55, 7.10, 9.5, 0.30, "FedHAR-Q v3  |  Seminer Dersi Sunumu  |  42 Kaynaklı Güncel Sürüm", size=9.5, color=MUTED)
    _add_tb(slide, 11.4, 7.10, 1.38, 0.30, f"{page_num} / {total}", size=9.5, bold=True, color=SLATE, align=PP_ALIGN.RIGHT)


def _add_table(slide, x, y, w, h, headers: list[str], rows: list[list[str]], col_widths: list[float], fsize=10.5):
    tbl_shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(x), Inches(y), Inches(w), Inches(h))
    tbl = tbl_shape.table
    for ci, cw in enumerate(col_widths):
        tbl.columns[ci].width = Inches(cw)
    for ci, htxt in enumerate(headers):
        c = tbl.cell(0, ci)
        c.fill.solid(); c.fill.fore_color.rgb = SLATE
        c.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = c.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER if ci > 0 else PP_ALIGN.LEFT
        r = p.add_run(); r.text = htxt
        r.font.name = FONT; r.font.size = Pt(fsize); r.font.bold = True; r.font.color.rgb = WHITE
    for ri, rdata in enumerate(rows):
        bg = CARD_BG if ri % 2 == 1 else WHITE
        for ci, val in enumerate(rdata):
            c = tbl.cell(ri + 1, ci)
            c.fill.solid(); c.fill.fore_color.rgb = bg
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = c.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if ci > 0 else PP_ALIGN.LEFT
            r = p.add_run(); r.text = val
            r.font.name = FONT; r.font.size = Pt(fsize - 0.3)
            r.font.bold = (ci == 0)
            r.font.color.rgb = TEXT_DARK
    return tbl_shape


def _add_kpi(slide, x, y, w, h, big: str, label: str, accent: RGBColor = CRIMSON):
    _add_rect(slide, x, y, w, h, CARD_BG, LINE_COL)
    _add_rect(slide, x, y, w, 0.08, accent)
    _add_tb(slide, x + 0.12, y + 0.20, w - 0.24, 0.58, big, size=24, bold=True, color=accent, align=PP_ALIGN.CENTER)
    _add_tb(slide, x + 0.12, y + 0.80, w - 0.24, 0.52, label, size=10.5, color=SLATE, align=PP_ALIGN.CENTER)


def _add_pic_fit(slide, path: Path, x, y, max_w, max_h):
    from PIL import Image
    with Image.open(path) as im:
        iw, ih = im.size
    ratio = min(max_w / iw, max_h / ih)
    pw, ph = iw * ratio, ih * ratio
    px = x + (max_w - pw) / 2
    py = y + (max_h - ph) / 2
    slide.shapes.add_picture(str(path), Inches(px), Inches(py), width=Inches(pw), height=Inches(ph))


def main() -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # 1. Kapak Slaytı
    s = prs.slides.add_slide(blank)
    _set_bg(s, SLATE)
    _add_rect(s, 0, 5.18, 13.333, 0.07, CRIMSON)
    _add_tb(s, 0.9, 1.35, 11.5, 0.45, "SEMİNER DERSİ SUNUMU  •  FEDHAR-Q (v3)", size=12, bold=True, color=RGBColor(0xE0, 0xA8, 0xAA))
    _add_tb(s, 0.9, 1.95, 11.4, 1.85, "Federatif İnsan Aktivite Tanımada\nDiferansiyel Gizlilik ve Kuantizasyonun\nBirlikte Etkisi", size=34, bold=True, color=WHITE)
    _add_tb(s, 0.9, 4.10, 10.5, 0.75, "Evaluating the Joint Impact of Differential Privacy and Quantization on Federated Human Activity Recognition", size=14, italic=True, color=RGBColor(0xD7, 0xE1, 0xE3))
    _add_tb(s, 0.9, 5.62, 8.5, 0.95, "Rümeysa Gökçe\nBilgisayar Mühendisliği Bölümü, Süleyman Demirel Üniversitesi\nIsparta, Türkiye  •  2026", size=13, color=RGBColor(0xEC, 0xF0, 0xF1))
    _add_tb(s, 9.2, 5.75, 3.3, 0.75, "42 Kaynak  •  55 Deney Koşusu\nMJCS 2025 Hedef Dergi", size=12, bold=True, color=RGBColor(0xF3, 0xC6, 0xC8), align=PP_ALIGN.RIGHT)

    # 2. Motivasyon ve Problem
    s = prs.slides.add_slide(blank); _chrome(s, "Neden Bu Çalışmayı Yapıyoruz?", "1. Giriş ve Motivasyon", 2)
    _add_kpi(s, 0.7, 1.35, 2.75, 1.35, "Mahremiyet", "Sürekli sensör verisi kişisel\ndavranış izleri taşır", CRIMSON)
    _add_kpi(s, 3.75, 1.35, 2.75, 1.35, "Dağıtıklık", "Ham veri cihazda kalır;\ngüncelleme yine sızdırabilir", SLATE)
    _add_kpi(s, 6.8, 1.35, 2.75, 1.35, "Uç Kısıtları", "Küçük bellek ve depolama\nINT8 sıkıştırma gerektirir", CRIMSON)
    _add_kpi(s, 9.85, 1.35, 2.75, 1.35, "Ortak Etki", "DP gürültüsü + INT8 yuvarlama\nbirlikte nasıl davranır?", SLATE)
    _add_bullets(s, 0.7, 3.15, 11.9, 3.4, [
        ("Temel Problem:", "Merkezi HAR modelleri yüksek doğruluk sağlar; ancak ham ivmeölçer/jiroskop kayıtlarını sunucuya taşımak gizlilik riski doğurur."),
        ("Eksik Köprü:", "Literatürde FL+DP ve INT8+TinyML ayrı ayrı olgunlaşmışken, eğitim sonrası statik INT8 PTQ ile Poisson RDP'nin ortak etkisi yeterince incelenmemiştir."),
        ("Çalışmanın Amacı:", "Sıfır test sızıntılı kişi bazlı protokol altında doğruluk, gizlilik ve uç cihaz kaynak takasını sayısallaştırmak."),
    ], size=14.5, space_after=12)

    # 3. Araştırma Soruları
    s = prs.slides.add_slide(blank); _chrome(s, "Araştırma Soruları (RQ1–RQ3)", "1. Giriş ve Kapsam", 3)
    for idx, (tag, q, sub) in enumerate([
        ("RQ1", "Poisson alt-örneklemeli DP-SGD altında 17 istemcinin bireysel gizlilik bütçeleri ve yakınsama davranışı nasıldır?", "Hedef: ε = 3,0 ve ε = 8,0 (δ = 10⁻⁴ ≪ 1/n_k), 5 bağımsız tohum."),
        ("RQ2", "Gizli eğitim verisine yeniden erişmeyen ayrık vekil kalibrasyonuyla (val_proxy) uygulanan INT8 PTQ yıkıcı kayıp yaratır mı?", "Δε_PTQ = 0 saf son işleme garantisi + eşleştirilmiş %95 güven aralıkları."),
        ("RQ3", "DP gürültüsü dinamik ve statik aktiviteleri nasıl etkiler; INT8 dönüşümü boyut, bellek ve gecikmeyi nasıl değiştirir?", "6×6 karmaşıklık matrisi blok ayrıştırması + masaüstü CPU ölçümü."),
    ]):
        yy = 1.40 + idx * 1.78
        _add_rect(s, 0.75, yy, 11.83, 1.48, CARD_BG, LINE_COL)
        _add_rect(s, 0.75, yy, 1.25, 1.48, CRIMSON if idx % 2 == 0 else SLATE)
        _add_tb(s, 0.75, yy + 0.45, 1.25, 0.55, tag, size=22, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        _add_tb(s, 2.25, yy + 0.22, 10.0, 0.65, q, size=15, bold=True, color=TEXT_DARK)
        _add_tb(s, 2.25, yy + 0.90, 10.0, 0.42, sub, size=12, color=MUTED)

    # 4. Genişletilmiş Literatür (42 Kaynak)
    s = prs.slides.add_slide(blank); _chrome(s, "Genişletilmiş Literatür Taraması: 42 Kaynak (5 Grup)", "2. İlgili Çalışmalar", 4)
    _add_kpi(s, 0.7, 1.22, 2.75, 1.15, "42", "CrossRef-doğrulamalı kaynak", CRIMSON)
    _add_kpi(s, 3.75, 1.22, 2.75, 1.15, "32 / 42", "Son 5 yıl (%76,2; 2022–2026)", SLATE)
    _add_kpi(s, 6.8, 1.22, 2.75, 1.15, "5 Grup", "Tematik huni yapısı", CRIMSON)
    _add_kpi(s, 9.85, 1.22, 2.75, 1.15, "0 Çakışma", "20 eski + 22 yeni OA dergi", SLATE)
    _add_table(s, 0.7, 2.65, 11.93, 3.95,
        ["Grup", "Ref.", "Öne Çıkan Çalışmalar", "Temel Eksik / Boşluk"],
        [
            ["2.1 Merkezi HAR & TinyML", "[1]–[5]", "UCI HAR, CWT+CNN, TCN-GRU, TinyML derleme & router", "FL, DP ve INT8 birlikte yok"],
            ["2.2 Federatif HAR (FL-HAR)", "[6]–[17]", "FedAvg, Flower, PEN, S-LSTM, 2DFL, SOM, FedDist, FedCHAR, DivAR", "Çoğunlukla DP + PTQ yok"],
            ["2.3 Derin ve FL DP", "[18]–[26]", "DP-SGD, RDP, DP-FedAvg, Opacus, HE/DP, Fed-SMP, DWFL", "Sensör INT8 çıkarım yok"],
            ["2.4 INT8 & TinyML HAR", "[27]–[34]", "Jacob INT8, MCU/QAT, Transformer, JEAQ-HAR, TinyKAN, HAMP-KD", "Tümü DP gürültüsüz eğitilmiş"],
            ["2.5 FL'de DP + Kuantizasyon", "[35]–[42]", "RQM, I-MVU, dithering, RDP, Ardıç, QADMM, ADQSP", "Eğitim gradyanına odaklı"],
            ["FedHAR-Q (Bu Çalışma)", "v3", "17 istemci Poisson RDP + val_proxy INT8 PTQ + 6×6 blok analizi", "Doğrudan boşluğu doldurur"],
        ],
        [2.9, 1.1, 4.9, 3.03], fsize=10.0)

    # 5. Veri Seti ve Ön İşleme
    s = prs.slides.add_slide(blank); _chrome(s, "Veri Seti ve Sıfır Sızıntılı Kişi Bazlı Ayrım", "3. Yöntem — Veri ve Mimari", 5)
    _add_bullets(s, 0.7, 1.35, 5.7, 5.1, [
        ("UCI HAR Veri Seti [1]:", "30 katılımcı, 50 Hz, 9 ham eylemsizlik kanalı, 2,56 sn (%50 örtüşmeli, 128 adım) pencereler."),
        ("6 Aktivite Sınıfı:", "3 Dinamik (WALKING, UPSTAIRS, DOWNSTAIRS) + 3 Statik (SITTING, STANDING, LAYING)."),
        ("Kişi Bazlı Ayrım:", "17 Eğitim (5.879) | 4 Doğrulama / val_proxy (1.473) | 9 Kilitli Test (2.947). Sıfır ortak katılımcı."),
        ("Normalizasyon Doğrulaması:", "Z-skor ortalama/std birebir yalnızca 17 eğitim kişisinden hesaplandı (max |Δ| = 0,0)."),
    ], size=13.5, space_after=14)
    _add_table(s, 6.75, 1.55, 5.85, 4.35,
        ["FedHAR1DCNN Katmanı", "İşlem", "Çıktı", "Param."],
        [
            ["Giriş / Çıkış", "QuantStub / DeQuantStub", "(B,9,128)", "0"],
            ["Blok 1", "Conv(9→32, k=5) + GN(8) + Pool", "(B,32,64)", "1.536"],
            ["Blok 2", "Conv(32→64, k=5) + GN(8) + Pool", "(B,64,32)", "10.432"],
            ["Blok 3", "Conv(64→64, k=3) + GN(8) + AvgPool(4)", "(B,64,4)", "12.480"],
            ["Sınıflandırıcı", "Linear(256→64→6) + Drop(0,2)", "(B,6)", "16.838"],
            ["Toplam", "FP32: 167,3 KB / INT8: 59,8 KB", "6 Sınıf", "41.286"],
        ],
        [1.75, 2.35, 1.0, 0.75], fsize=9.5)

    # 6. Gizlilik ve Kuantizasyon Tasarımı
    s = prs.slides.add_slide(blank); _chrome(s, "Poisson DP-SGD, Denklem (5) Uyumu ve Saf INT8 PTQ", "3. Yöntem — Gizlilik ve Sıkıştırma", 6)
    _add_rect(s, 0.7, 1.35, 5.75, 5.15, CARD_BG, LINE_COL)
    _add_rect(s, 0.7, 1.35, 5.75, 0.55, CRIMSON)
    _add_tb(s, 0.9, 1.44, 5.3, 0.36, "Örnek/Pencere Düzeyinde Poisson DP-SGD", size=13.5, bold=True, color=WHITE)
    _add_bullets(s, 0.85, 2.08, 5.45, 4.2, [
        ("Opacus 1.6.0 Doğrulaması:", "CrossEntropy(reduction='sum') + DPOptimizer(loss_reduction='mean', expected_batch_size=B_k*) → Denklem (5) ile birebir uyumlu."),
        ("Bireysel RDP Muhasebesi:", "17 istemci, δ = 10⁻⁴, yerel güvenlik oranı ≥ 24,5× (24,5×–35,6×)."),
        ("Kapsam Netliği:", "Kişi düzeyinde (user-level) değil, örnek/pencere düzeyinde koruma."),
        ("Sıfır Aşım:", "170/170 istemci-tohum kaydı hedef bütçe içinde (ε₃₀ ≤ 3,00 ve ≤ 7,995)."),
    ], size=12.8, space_after=12)

    _add_rect(s, 6.85, 1.35, 5.75, 5.15, CARD_BG, LINE_COL)
    _add_rect(s, 6.85, 1.35, 5.75, 0.55, SLATE)
    _add_tb(s, 7.05, 1.44, 5.3, 0.36, "Saf Son İşleme Statik INT8 PTQ (val_proxy)", size=13.5, bold=True, color=WHITE)
    _add_bullets(s, 7.0, 2.08, 5.45, 4.2, [
        ("Post-Processing Bağışıklığı:", "Kalibrasyon gizli D_train verisine dokunmadan 4 kişilik ayrık val_proxy kümesinde yapılır (Δε_PTQ = 0)."),
        ("Nicemleme Şeması:", "Ağırlıklar kanal başı simetrik (qint8), aktivasyonlar tensör başı asimetrik (quint8)."),
        ("GroupNorm Köprüsü:", "DeQuantStub → GroupNorm → QuantStub ile güvenli geçiş."),
        ("45 Dönüşümlük Denetim:", "val_proxy, sentetik N(0,1) ve tanısal train_private ile karşılaştırıldı."),
    ], size=12.8, space_after=12)

    # 7. Deney Matrisi ve Donanım
    s = prs.slides.add_slide(blank); _chrome(s, "Deney Kurulumu ve Ölçüm Protokolü (55 Koşu)", "4. Deneysel Kurulum", 7)
    _add_kpi(s, 0.7, 1.30, 2.75, 1.25, "35 Koşu", "7 ana koşul (E1–E7) × 5 tohum", CRIMSON)
    _add_kpi(s, 3.75, 1.30, 2.75, 1.25, "+10 Koşu", "Sabit lr = 0,002 FP32 kontrol", SLATE)
    _add_kpi(s, 6.8, 1.30, 2.75, 1.25, "+10 Koşu", "Sabit norm. duyarlılık analizi", CRIMSON)
    _add_kpi(s, 9.85, 1.30, 2.75, 1.25, "8 Thread", "Intel64 CPU, GPU kapalı", SLATE)
    _add_bullets(s, 0.7, 2.95, 11.9, 3.7, [
        ("Yazılım Yığını:", "Python 3.13.7, PyTorch 2.12.0+cpu (onednn), Flower 1.43.0, Opacus 1.6.0, NumPy 2.2.6, Scikit-Learn 1.6.1."),
        ("Donanım & Süre Ölçümü:", "Intel64 Family 6 Model 141 Stepping 1 (16 GB RAM); batch_size = 1, 50 warm-up sonrası 500 zamanlı ileri yayılım (perf_counter)."),
        ("Boyut & Bellek Yöntemi:", "Model boyutu: serileştirilmiş .pt state_dict. Tepe bellek: model boyutu + forward-hook ara aktivasyon tensör baytları."),
        ("Tekrarlanabilirlik:", "Sabit tohumlar {42, 123, 999, 2024, 777}, YAML konfigürasyon ve 19/19 otomatik birim testi geçti."),
    ], size=13.8, space_after=13)

    # 8. Ana Deney Sonuçları Tablosu
    s = prs.slides.add_slide(blank); _chrome(s, "Ana Deney Sonuçları: E1–E7 (5 Tohum = 35 Koşu)", "5. Deneysel Sonuçlar — RQ1", 8)
    _add_table(s, 0.55, 1.40, 12.23, 4.35,
        ["Kod", "Eğitim / Gizlilik", "Hedef ε", "Maks. ε₃₀", "Temsil", "Test Acc (%)", "Macro-F1 (%)", "Boyut", "Bellek", "Gecikme (ms)"],
        [
            ["E1", "Merkezi, DP Yok", "∞", "—", "FP32", "93,47 ± 1,04", "93,45 ± 1,04", "167,3 KB", "327,6 KB", "0,342 ± 0,060"],
            ["E2", "FL FedAvg, DP Yok", "∞", "—", "FP32", "90,02 ± 0,78", "90,11 ± 0,81", "167,3 KB", "327,6 KB", "0,348 ± 0,059"],
            ["E3", "FL FedAvg, DP Yok", "∞", "—", "INT8", "90,04 ± 0,83", "90,13 ± 0,86", "59,8 KB", "190,0 KB", "1,488 ± 0,174"],
            ["E4", "FL + Poisson DP", "3,00", "2,9983", "FP32", "71,85 ± 4,78", "68,83 ± 7,26", "167,3 KB", "327,6 KB", "0,386 ± 0,028"],
            ["E5", "FL + Poisson DP", "3,00", "2,9983", "INT8", "71,12 ± 4,57", "67,75 ± 7,13", "59,8 KB", "190,0 KB", "1,625 ± 0,170"],
            ["E6", "FL + Poisson DP", "8,00", "7,9945", "FP32", "78,52 ± 3,46", "77,20 ± 4,76", "167,3 KB", "327,6 KB", "0,371 ± 0,024"],
            ["E7", "FL + Poisson DP", "8,00", "7,9945", "INT8", "78,26 ± 3,42", "76,90 ± 4,84", "59,8 KB", "190,0 KB", "1,591 ± 0,064"],
        ],
        [0.75, 2.35, 0.95, 1.05, 0.85, 1.50, 1.55, 1.00, 1.00, 1.23], fsize=10.2)
    _add_tb(s, 0.65, 6.02, 12.0, 0.72, "Öne çıkan denge: E7, doğrulanmış ε ≤ 7,995 altında %78,26 doğruluk, 2,80× küçük model boyutu ve %42,0 düşük tepe bellek sağlar.", size=13, bold=True, color=CRIMSON)

    # 9. Yakınsama ve Epsilon Eğrileri (Şekil 1 / fig2)
    s = prs.slides.add_slide(blank); _chrome(s, "Yakınsama ve 17 İstemcili Rényi DP Bütçe Bandı", "5. Deneysel Sonuçlar — RQ1", 9)
    _add_pic_fit(s, FIG_DIR / "fig2_convergence_and_epsilon_curves.png", 0.55, 1.15, 12.23, 5.15)
    _add_tb(s, 0.65, 6.38, 12.0, 0.50, "E6 (ε_hedef = 8,0) 20–30. turlarda %80+ doğrulama bandına yakınsar; 170/170 istemci-tohum kaydı hedef bütçe içindedir.", size=12, italic=True, color=SLATE, align=PP_ALIGN.CENTER)

    # 10. DP × INT8 Etkileşimi ve Eşleştirilmiş İstatistikler (Şekil 2 / fig3)
    s = prs.slides.add_slide(blank); _chrome(s, "DP × INT8 Etkileşimi ve Eşleştirilmiş %95 Güven Aralıkları", "5. Deneysel Sonuçlar — RQ2", 10)
    _add_pic_fit(s, FIG_DIR / "fig3_dp_quantization_interaction.png", 0.45, 1.18, 7.65, 5.35)
    _add_table(s, 8.25, 1.50, 4.65, 2.75,
        ["Çift (INT8−FP32)", "Δ Acc (pp)", "p"],
        [
            ["E3 − E2 (DP yok)", "+0,014 ± 0,066", "0,659"],
            ["E5 − E4 (ε=3,0)", "−0,728 ± 0,336", "0,008*"],
            ["E7 − E6 (ε=8,0)", "−0,266 ± 0,550", "0,340"],
        ],
        [1.95, 1.85, 0.85], fsize=10.0)
    _add_bullets(s, 8.25, 4.50, 4.65, 2.25, [
        ("Yıkıcı Birikim Yok:", "DP yokken ve ε=8,0'da anlamlı fark yok."),
        ("Sıkı DP Notu:", "E5−E4'te küçük ama tutarlı ~0,73 puan Acc (−1,07 F1) düşüşü var."),
        ("Örneklem:", "n = 5 tohum (sd = 4) ile ihtiyatlı yorum."),
    ], size=11.5, space_after=8)

    # 11. 6×6 Karmaşıklık Matrisleri (Şekil 3 / fig5)
    s = prs.slides.add_slide(blank); _chrome(s, "Dinamik ve Statik Aktivite Bloklarında Seçici DP Etkisi", "5. Deneysel Sonuçlar — RQ3", 11)
    _add_pic_fit(s, FIG_DIR / "fig5_confusion_matrices_E1_E7.png", 0.45, 1.12, 12.43, 5.18)
    _add_tb(s, 0.65, 6.38, 12.0, 0.50, "Statik blok duyarlılığı sabit (~%85,8; LAYING %99,8). Dinamik hatanın %97,8'i yürüyüş ve merdiven sınıflarının kendi içindedir (çapraz sızma < %1,5).", size=11.8, bold=True, color=CRIMSON, align=PP_ALIGN.CENTER)

    # 12. Öğrenme Oranı Kontrolü ve Duyarlılık Analizi
    s = prs.slides.add_slide(blank); _chrome(s, "Ek Kontroller: Sabit LR ve Normalizasyon Duyarlılığı", "5. Deneysel Sonuçlar — V.D", 12)
    _add_table(s, 0.55, 1.35, 12.23, 3.65,
        ["Koşul", "Ayar (ε / LR / Norm.)", "Test Acc (%)", "Macro-F1 (%)", "Çapraz Sızma", "Kırpma (s=42)"],
        [
            ["E4 (ana)", "ε=3,0 / 0,008 / Z-score", "71,85 ± 4,78", "68,83 ± 7,26", "0,85%", "81,89%"],
            ["E4_LR002", "ε=3,0 / 0,002 / Z-score", "61,57 ± 1,18", "52,94 ± 2,35", "1,34%", "—"],
            ["E4_FIXNORM", "ε=3,0 / 0,008 / Sabit 0–1", "64,48 ± 1,45", "61,53 ± 1,93", "4,74%", "86,80%"],
            ["E6 (ana)", "ε=8,0 / 0,005 / Z-score", "78,52 ± 3,46", "77,20 ± 4,76", "1,49%", "69,73%"],
            ["E6_LR002", "ε=8,0 / 0,002 / Z-score", "67,68 ± 4,72", "62,35 ± 7,35", "0,67%", "—"],
            ["E6_FIXNORM", "ε=8,0 / 0,005 / Sabit 0–1", "67,16 ± 2,04", "65,13 ± 2,75", "7,11%", "72,46%"],
        ],
        [1.9, 3.3, 1.9, 1.9, 1.55, 1.68], fsize=10.5)
    _add_bullets(s, 0.65, 5.25, 12.0, 1.65, [
        ("Sabit LR Bulgusu:", "lr=0,002'de doğruluk ~10–11 puan düşse de statik–dinamik asimetrisi birebir korunuyor."),
        ("Duyarlılık Bulgusu:", "Ham veride E6 DOWNSTAIRS recall %70,6 → %33,5'e geriliyor; kanal ölçeklerinin DP kırpma/gürültü mekanizmasını etkilemesi olası bir açıklamadır."),
    ], size=12.8, space_after=8)

    # 13. Uç Cihaz Kaynak Takası
    s = prs.slides.add_slide(blank); _chrome(s, "Uç Cihaz Kaynak Verimliliği ve CPU Gecikme Notu", "5. Deneysel Sonuçlar — Sistem", 13)
    _add_kpi(s, 0.7, 1.45, 3.65, 1.55, "2,80×", "Disk Boyutu Küçülmesi\n(167,30 KB → 59,80 KB)", SLATE)
    _add_kpi(s, 4.84, 1.45, 3.65, 1.55, "−%42,0", "Tepe Çıkarım Belleği\n(327,64 KB → 189,95 KB)", SLATE)
    _add_kpi(s, 8.98, 1.45, 3.65, 1.55, "~4,3× Yavaş", "Masaüstü CPU Gecikmesi\n(0,36 ms → 1,55 ms)", CRIMSON)
    _add_bullets(s, 0.7, 3.55, 11.9, 3.0, [
        ("Dürüst Gecikme Bulgusu:", "GroupNorm katmanları Conv1d içine katlanamadığından DeQuantStub/QuantStub köprüleri bu CPU ortamında gecikmeyi artırmıştır."),
        ("Gerçek Zamanlılık:", "1,55 ms gecikme, 1.280 ms karar aralığının yine de yalnızca %0,12'sidir."),
        ("Donanım Sınırı:", "Ölçümler masaüstü CPU'da yapıldığı için batarya/miliJoule iddiasında bulunulmamıştır."),
    ], size=14.0, space_after=13)

    # 14. Sınırlılıklar ve Akademik Özen
    s = prs.slides.add_slide(blank); _chrome(s, "Sınırlılıklar ve Tartışma", "6. Tartışma ve Sınırlılıklar", 14)
    _add_bullets(s, 0.8, 1.50, 11.7, 4.9, [
        ("Gizlilik Kapsamı:", "Uygulanan garanti kişi düzeyinde (user-level) DP değil, örnek/pencere düzeyinde Poisson DP-SGD korumasıdır."),
        ("%50 Örtüşmeli Pencereler:", "Ardışık pencereler ortak zaman adımları paylaştığından tek pencere koruması ham zaman dizisini tamamen gizleyemez."),
        ("Normalizasyon Notu:", "Z-skor istatistikleri 17 eğitim kişisinden gürültüsüz hesaplanmış; ham veri farkı ayrıca duyarlılık analizi olarak raporlanmıştır."),
        ("Olası Fiziksel Açıklamalar:", "Ayrı frekans analizi yapılmadığından yerçekimi/darbe/faz yorumları kesin neden yerine olası açıklama olarak sunulmuştur."),
        ("Kapsam Dışı Testler:", "Ampirik üyelik çıkarımı saldırıları (LiRA MIA) ve gömülü ARM enerji (mJ) ölçümleri gelecek çalışmaya bırakılmıştır."),
    ], size=14.0, space_after=15)

    # 15. Sonuç ve Kapanış
    s = prs.slides.add_slide(blank); _set_bg(s, SLATE)
    _add_rect(s, 0, 5.55, 13.333, 0.06, CRIMSON)
    _add_tb(s, 0.85, 0.85, 11.6, 0.55, "7. SONUÇ VE GELECEK ÇALIŞMALAR", size=12, bold=True, color=RGBColor(0xE0, 0xA8, 0xAA))
    _add_tb(s, 0.85, 1.38, 11.6, 0.70, "Özet Çıkarımlar ve Sonraki Adım", size=28, bold=True, color=WHITE)
    for i, line in enumerate([
        "1. 17 istemcide bireysel Poisson RDP bütçeleri 170/170 sıfır aşımla doğrulandı (ε₃₀ ≤ 3,00 / ≤ 7,995).",
        "2. DP gürültüsü statik duruşları korurken (%85,8), dinamik hatanın %97,8'ini yürüyüş/merdiven içinde topladı.",
        "3. Ayrık val_proxy INT8 PTQ (Δε = 0), E7'de %78,26 doğruluk, 2,80× boyut ve %42,0 bellek tasarrufu sağladı.",
        "4. 42 kaynaklı güncel çalışma MJCS 2025 dergi şablonuna uyarlanmaya hazır.",
    ]):
        _add_tb(s, 0.85, 2.38 + i * 0.72, 11.6, 0.55, line, size=15, color=RGBColor(0xEC, 0xF0, 0xF1))
    _add_tb(s, 0.85, 5.95, 11.6, 0.80, "Teşekkür ederim  —  Sorularınız?", size=24, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

    OUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT_PPTX))
    print(f"[OK PPTX] {OUT_PPTX} ({len(prs.slides)} slides, {OUT_PPTX.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
