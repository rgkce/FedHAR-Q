r"""
FedHAR-Q Temel Deney Sonuçları ve İlerleme Sunumu Üreticisi (`code/experiments/build_results_presentation.py`).

Temel deney matrisinin (`E1`–`E7` × `3 tohum = 21 koşu`) tamamlandığını gösteren,
biçimlendirilmiş sonuç tabloları ve yüksek çözünürlüklü akademik grafikler (`Şekil 1`–`4`)
içeren 10 slaytlık 16:9 PowerPoint sunumu (`docs/FedHAR_Q_Deney_Sonuclari_Ilerleme_Sunumu.pptx`)
ve eşlikçi özet Markdown dokümanı (`docs/Deney_Sonuclari_Ilerleme_Sunumu.md`) üretir.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import List, Sequence, Tuple

CODE_DIR = Path(__file__).resolve().parents[1]
if str(CODE_DIR) not in sys.path:
    sys.path.insert(0, str(CODE_DIR))

import pandas as pd
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

from configs.config_loader import get_path

# Kurumsal / Akademik Renk Paleti
NAVY = RGBColor(23, 49, 86)        # #173156 Başlık bandı
BLUE = RGBColor(37, 99, 235)       # #2563EB Vurgu rengi
LIGHT_BG = RGBColor(246, 248, 252) # #F6F8FC Kart arka planı
BORDER_GRAY = RGBColor(203, 213, 225)
DARK_TEXT = RGBColor(30, 41, 59)
MUTED_TEXT = RGBColor(71, 85, 105)
WHITE = RGBColor(255, 255, 255)
ROW_ALT = RGBColor(239, 246, 255)
HIGHLIGHT_ROW = RGBColor(219, 234, 254)
GREEN_BADGE = RGBColor(22, 101, 52)
GREEN_BG = RGBColor(220, 252, 231)


def _add_header_banner(slide, title: str, subtitle: str | None = None, page_num: str = "") -> None:
    """Her slayta standart lacivert üst başlık bandı ve sayfa numarası ekler."""
    banner = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.0), Inches(0.0), Inches(13.333), Inches(0.95)
    )
    banner.fill.solid()
    banner.fill.fore_color.rgb = NAVY
    banner.line.fill.background()

    accent = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.0), Inches(0.95), Inches(13.333), Inches(0.05)
    )
    accent.fill.solid()
    accent.fill.fore_color.rgb = BLUE
    accent.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.45), Inches(0.12), Inches(11.6), Inches(0.75))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.text = title
    p.font.name = "Calibri"
    p.font.size = Pt(24 if subtitle is None else 21)
    p.font.bold = True
    p.font.color.rgb = WHITE

    if subtitle:
        p2 = tf.add_paragraph()
        p2.text = subtitle
        p2.font.name = "Calibri"
        p2.font.size = Pt(12.5)
        p2.font.color.rgb = RGBColor(203, 213, 225)

    if page_num:
        ptb = slide.shapes.add_textbox(Inches(12.1), Inches(0.26), Inches(0.9), Inches(0.4))
        ptf = ptb.text_frame
        pp = ptf.paragraphs[0]
        pp.alignment = PP_ALIGN.RIGHT
        pp.text = page_num
        pp.font.name = "Calibri"
        pp.font.size = Pt(13)
        pp.font.bold = True
        pp.font.color.rgb = RGBColor(191, 219, 254)


def _add_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    card_title: str,
    bullets: Sequence[str],
    font_pt: float = 14.0,
    bg_color: RGBColor = LIGHT_BG,
) -> None:
    """Başlıklı ve madde işaretli düzenli bilgi kartı ekler."""
    rect = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    rect.adjustments[0] = 0.03
    rect.fill.solid()
    rect.fill.fore_color.rgb = bg_color
    rect.line.color.rgb = BORDER_GRAY
    rect.line.width = Pt(1.0)

    tb = slide.shapes.add_textbox(
        Inches(left + 0.2), Inches(top + 0.14), Inches(width - 0.4), Inches(height - 0.26)
    )
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    hp = tf.paragraphs[0]
    hp.text = card_title
    hp.font.name = "Calibri"
    hp.font.size = Pt(font_pt + 2.5)
    hp.font.bold = True
    hp.font.color.rgb = NAVY
    hp.space_after = Pt(8)

    for b in bullets:
        p = tf.add_paragraph()
        p.text = b if b.startswith("  ") else f"•  {b}"
        p.font.name = "Calibri"
        p.font.size = Pt(font_pt - 0.5 if b.startswith("  ") else font_pt)
        p.font.color.rgb = DARK_TEXT
        p.space_after = Pt(5 if b.startswith("  ") else 6)


def _add_image_fitted(
    slide, img_path: Path, box_left: float, box_top: float, box_w: float, box_h: float
) -> None:
    """Görseli en-boy oranını bozmadan verilen kutunun tam ortasına yerleştirir."""
    with Image.open(img_path) as im:
        w_px, h_px = im.size
    aspect = w_px / float(h_px)
    box_aspect = box_w / float(box_h)

    if aspect >= box_aspect:
        final_w = box_w
        final_h = box_w / aspect
    else:
        final_h = box_h
        final_w = box_h * aspect

    x = box_left + (box_w - final_w) / 2.0
    y = box_top + (box_h - final_h) / 2.0
    slide.shapes.add_picture(str(img_path), Inches(x), Inches(y), Inches(final_w), Inches(final_h))


def _style_table(
    table,
    headers: Sequence[str],
    rows: Sequence[Sequence[str]],
    col_widths: Sequence[float],
    font_pt: float = 11.5,
    highlight_rows: Sequence[int] = (),
) -> None:
    """PowerPoint tablosuna akademik başlık, hizalama ve satır renklendirmesi uygular."""
    for idx, w in enumerate(col_widths):
        table.columns[idx].width = Inches(w)

    # Başlık satırı
    for c_idx, h_text in enumerate(headers):
        cell = table.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.text = h_text
        p.alignment = PP_ALIGN.CENTER
        p.font.name = "Calibri"
        p.font.size = Pt(font_pt)
        p.font.bold = True
        p.font.color.rgb = WHITE

    # Veri satırları
    for r_idx, row_vals in enumerate(rows):
        is_hl = r_idx in highlight_rows
        bg = HIGHLIGHT_ROW if is_hl else (ROW_ALT if r_idx % 2 == 1 else WHITE)
        for c_idx, val in enumerate(row_vals):
            cell = table.cell(r_idx + 1, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.alignment = PP_ALIGN.LEFT if c_idx == 1 else PP_ALIGN.CENTER
            p.font.name = "Calibri"
            p.font.size = Pt(font_pt - 0.5)
            p.font.bold = is_hl or (c_idx == 0)
            p.font.color.rgb = NAVY if is_hl else DARK_TEXT


def build_visual_progress_presentation() -> Tuple[Path, Path]:
    summary_csv = get_path("result/tables/summary_mean_std.csv")
    df = pd.read_csv(summary_csv)
    fig_dir = get_path("paper/figures")

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # =========================================================================
    # SLAYT 1: KAPAK SLAYTI
    # =========================================================================
    s1 = prs.slides.add_slide(blank_layout)
    bg1 = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg1.fill.solid()
    bg1.fill.fore_color.rgb = NAVY
    bg1.line.fill.background()

    stripe = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.25), Inches(0.12), Inches(4.7))
    stripe.fill.solid()
    stripe.fill.fore_color.rgb = BLUE
    stripe.line.fill.background()

    badge = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.2), Inches(1.25), Inches(5.3), Inches(0.5))
    badge.fill.solid()
    badge.fill.fore_color.rgb = GREEN_BG
    badge.line.fill.background()
    btf = badge.text_frame
    bp = btf.paragraphs[0]
    bp.alignment = PP_ALIGN.CENTER
    bp.text = "İLERLEME RAPORU — TEMEL DENEY MATRİSİ TAMAMLANDI (21/21 KOŞU)"
    bp.font.name = "Calibri"
    bp.font.size = Pt(12.5)
    bp.font.bold = True
    bp.font.color.rgb = GREEN_BADGE

    tbox = s1.shapes.add_textbox(Inches(1.2), Inches(2.0), Inches(11.3), Inches(3.2))
    ttf = tbox.text_frame
    ttf.word_wrap = True
    tp1 = ttf.paragraphs[0]
    tp1.text = "Federated İnsan Aktivite Tanımada Diferansiyel Gizlilik ve Kuantizasyonun Birlikte Etkisi"
    tp1.font.name = "Calibri"
    tp1.font.size = Pt(33)
    tp1.font.bold = True
    tp1.font.color.rgb = WHITE
    tp1.space_after = Pt(14)

    tp2 = ttf.add_paragraph()
    tp2.text = "Evaluating the Joint Impact of Differential Privacy and Quantization on Federated Human Activity Recognition (FedHAR-Q)"
    tp2.font.name = "Calibri"
    tp2.font.size = Pt(18)
    tp2.font.italic = True
    tp2.font.color.rgb = RGBColor(191, 219, 254)

    # Alt özet metrik kutuları
    kpi_items = [
        ("Veri Kümesi & Protokol", "UCI HAR (9 Kanal Ham Sinyal)\n17 Eğitim / 4 Val / 9 Test Kişisi"),
        ("Ortak Hafif Mimari", "FedHAR1DCNN (GroupNorm)\n41.286 Parametre (~167 KB)"),
        ("Tamamlanan Deneyler", "7 Koşul (E1–E7) × 3 Tohum\nToplam 21 Bağımsız Koşu"),
        ("Ana Sıkıştırma & DP", "INT8 Boyut: 59,78 KB (2,80×)\nε₂=8,0 INT8 Doğruluk: %81,34"),
    ]
    for i, (k_title, k_val) in enumerate(kpi_items):
        kx = 1.2 + i * 2.82
        kbox = s1.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE, Inches(kx), Inches(5.35), Inches(2.65), Inches(1.35)
        )
        kbox.fill.solid()
        kbox.fill.fore_color.rgb = RGBColor(30, 64, 112)
        kbox.line.color.rgb = RGBColor(96, 165, 250)
        ktf = kbox.text_frame
        ktf.word_wrap = True
        kp1 = ktf.paragraphs[0]
        kp1.text = k_title
        kp1.font.name = "Calibri"
        kp1.font.size = Pt(12)
        kp1.font.bold = True
        kp1.font.color.rgb = RGBColor(147, 197, 253)
        kp1.space_after = Pt(4)
        kp2 = ktf.add_paragraph()
        kp2.text = k_val
        kp2.font.name = "Calibri"
        kp2.font.size = Pt(12.5)
        kp2.font.color.rgb = WHITE

    # =========================================================================
    # SLAYT 2: ARAŞTIRMA SORULARI VE GENEL İLERLEME DURUM TABLOSU
    # =========================================================================
    s2 = prs.slides.add_slide(blank_layout)
    _add_header_banner(
        s2,
        "1. Araştırma Soruları ve Proje İlerleme Özeti",
        "Tüm zorunlu deneysel bileşenler, çoklu tohum tekrarları ve sonuç tabloları tamamlanmıştır",
        "2 / 10",
    )
    _add_card(
        s2,
        left=0.45,
        top=1.25,
        width=5.75,
        height=5.85,
        card_title="Çalışmanın Amacı ve Araştırma Soruları (RQ1–RQ3)",
        bullets=[
            "Amaç: Yeni bir algoritma önermek yerine; Federatif Öğrenme (FL), örnek düzeyi Diferansiyel Gizlilik (DP-SGD) ve statik INT8 kuantizasyonun (PTQ) birlikte kullanımını kontrollü deneylerle incelemek.",
            "RQ1 (Gizlilik Etkisi): FL tabanlı HAR modeline iki farklı gizlilik bütçesinde (ε₁ = 3,0 sıkı ve ε₂ = 8,0 esnek, δ = 10⁻⁴) DP eklenmesi genel ve sınıf bazlı doğruluğu nasıl etkiler?",
            "RQ2 (DP × INT8 Etkileşimi): FP32 → INT8 statik kuantizasyonun etkisi, DP gürültüsüyle eğitilmiş modeller ile gizliliksiz modellerde farklılaşır mı?",
            "RQ3 (Uç Cihaz Dengesi): Doğruluk, model disk boyutu (KB), tepe çıkarım belleği (KB) ve gecikme süresi (ms) arasında nasıl bir pratik ödünleşim oluşur?",
        ],
        font_pt=13.5,
    )

    t2_shape = s2.shapes.add_table(7, 3, Inches(6.45), Inches(1.25), Inches(6.43), Inches(5.85))
    _style_table(
        t2_shape.table,
        headers=["İş Paketi", "Kapsam ve Teknik İçerik", "Durum"],
        rows=[
            ["Literatür Taraması", "5 temada 20 doğrulanmış makale + IEEE kaynakça", "Tamamlandı (%100)"],
            ["Veri Hattı (UCI HAR)", "9-kanal ham sinyal, 17/4/9 kişi bazlı sıfır sızıntı", "Tamamlandı (%100)"],
            ["1D-CNN & Testler", "GroupNorm tabanlı 41K param. ağ + 17/17 birim testi", "Tamamlandı (%100)"],
            ["FL + DP + INT8 Kod", "Flower FedAvg + Opacus RDPAccountant + PyTorch PTQ", "Tamamlandı (%100)"],
            ["Temel Deney Matrisi", "E1–E7 × 3 Tohum (42, 123, 999) = 21 bağımsız koşu", "Tamamlandı (%100)"],
            ["Tablo, Grafik & Yazım", "Tablo/grafikler hazır; Özet, Giriş, Literatür, Sonuç yazıldı", "Devam Ediyor"],
        ],
        col_widths=[1.85, 3.08, 1.50],
        font_pt=12.0,
        highlight_rows=(4,),
    )

    # =========================================================================
    # SLAYT 3: VERİ HATTI VE HAFİF 1D-CNN MİMARİSİ TABLOSU
    # =========================================================================
    s3 = prs.slides.add_slide(blank_layout)
    _add_header_banner(
        s3,
        "2. Kişi Bazlı Veri Protokolü ve Ortak 1D-CNN Mimarisi",
        "Sıfır veri sızıntısı (Zero Data Leakage) ve DP + INT8 tam uyumlu model tasarımı",
        "3 / 10",
    )
    _add_card(
        s3,
        left=0.45,
        top=1.25,
        width=5.4,
        height=5.85,
        card_title="UCI HAR Kişi Bazlı (Subject-Wise) Protokol",
        bullets=[
            "Ham Sinyal Girdisi: 561 hazır öznitelik yerine doğrudan 9 ataletsel kanal (body_acc, body_gyro, total_acc) × 128 zaman adımı (2,56 sn @ 50 Hz).",
            "Kesin Katılımcı Ayrımı: 17 Eğitim Kişisi (5.879 pencere), 4 Doğrulama Kişisi (1.473 pencere) ve 9 Test Kişisi (2.947 pencere). Kesişim: ∅.",
            "Sızıntısız Z-Skor Normalizasyonu: Kanal ortalama ve standart sapmaları yalnızca 17 eğitim kişisinden hesaplanmıştır.",
            "Doğal Non-IID Federasyon: 17 eğitim katılımcısının her biri bağımsız bir Flower istemcisi (281 ≤ n_k ≤ 408 pencere) olarak modellenmiştir.",
            "Neden GroupNorm(8)? BatchNorm örnekler arası istatistik karıştırıp Opacus DP-SGD'yi bozduğu için tüm deneylerde ortak GroupNorm kullanılmıştır.",
        ],
        font_pt=13.0,
    )

    t3_shape = s3.shapes.add_table(8, 4, Inches(6.05), Inches(1.25), Inches(6.83), Inches(5.85))
    _style_table(
        t3_shape.table,
        headers=["Blok / Katman", "İşlemler (FedHAR1DCNN)", "Çıktı Boyutu", "Parametre"],
        rows=[
            ["Giriş Kapısı", "QuantStub() (FP32 birim / INT8 nicemleyici)", "(B, 9, 128)", "0"],
            ["Evrişim Bloğu 1", "Conv1d(9→32, k=5) + GroupNorm(8,32) + ReLU + MaxPool(2)", "(B, 32, 64)", "1.536"],
            ["Evrişim Bloğu 2", "Conv1d(32→64, k=5) + GroupNorm(8,64) + ReLU + MaxPool(2)", "(B, 64, 32)", "10.432"],
            ["Evrişim Bloğu 3", "Conv1d(64→64, k=3) + GroupNorm(8,64) + ReLU + AdaptAvgPool(4)", "(B, 64, 4)", "12.480"],
            ["Sınıflandırıcı", "Flatten → Linear(256→64) + ReLU + Dropout(0.2) → Linear(64→6)", "(B, 6)", "16.838"],
            ["Çıkış Kapısı", "DeQuantStub() (Logitleri gerçel uzaya çevirir)", "(B, 6)", "0"],
            ["TOPLAM", "FP32 Boyut: 167,29 KB  |  INT8 PTQ Boyut: 59,78 KB (2,80×)", "6 Sınıf", "41.286"],
        ],
        col_widths=[1.45, 3.18, 1.15, 1.05],
        font_pt=11.5,
        highlight_rows=(6,),
    )

    # =========================================================================
    # SLAYT 4: DENEY MATRİSİ VE KONFİGÜRASYON TABLOSU (E1-E7)
    # =========================================================================
    s4 = prs.slides.add_slide(blank_layout)
    _add_header_banner(
        s4,
        "3. Tamamlanan Çekirdek Deney Matrisi (E1–E7 × 3 Tohum = 21 Koşu)",
        "Gizlilik birimi: Örnek düzeyi (sample-level) yerel DP-SGD | Muhasebeci: Opacus RDPAccountant (δ = 10⁻⁴)",
        "4 / 10",
    )

    t4_shape = s4.shapes.add_table(8, 8, Inches(0.45), Inches(1.22), Inches(12.43), Inches(4.55))
    _style_table(
        t4_shape.table,
        headers=["Kod", "Eğitim Modu", "Gizlilik (DP)", "Hedef ε (δ=10⁻⁴)", "Kalibre σ", "Kırpma C", "Temsil", "İstemci / Tur / Yerel Epoch"],
        rows=[
            ["E1", "Merkezi (Üst Sınır)", "Yok", "∞", "—", "—", "FP32", "Merkezi / 30 Epoch (lr=0.001)"],
            ["E2", "Federatif (FedAvg)", "Yok", "∞", "—", "—", "FP32", "17 İstemci / 30 Tur / 2 Epoch"],
            ["E3", "Federatif (FedAvg)", "Yok", "∞", "—", "—", "INT8 (PTQ)", "E2 Küresel Modelinden Türetilen"],
            ["E4", "Federatif (FedAvg)", "DP-SGD (RDP)", "ε₁ = 3,0 (Sıkı)", "4,3911", "2,0", "FP32", "17 İstemci / 30 Tur / 2 Epoch"],
            ["E5", "Federatif (FedAvg)", "DP-SGD (RDP)", "ε₁ = 3,0 (Sıkı)", "4,3911", "2,0", "INT8 (PTQ)", "E4 Küresel Modelinden Türetilen"],
            ["E6", "Federatif (FedAvg)", "DP-SGD (RDP)", "ε₂ = 8,0 (Esnek)", "2,0334", "2,0", "FP32", "17 İstemci / 30 Tur / 2 Epoch"],
            ["E7", "Federatif (FedAvg)", "DP-SGD (RDP)", "ε₂ = 8,0 (Esnek)", "2,0334", "2,0", "INT8 (PTQ)", "E6 Küresel Modelinden Türetilen"],
        ],
        col_widths=[0.75, 1.85, 1.45, 1.45, 1.05, 0.95, 1.25, 3.68],
        font_pt=11.5,
        highlight_rows=(2, 4, 6),
    )

    _add_card(
        s4,
        left=0.45,
        top=5.92,
        width=12.43,
        height=1.28,
        card_title="Model Seçimi, Kalibrasyon ve Tekrarlanabilirlik Güvencesi",
        bullets=[
            "Model seçimi yalnızca 4 kişilik doğrulama kümesi (Val Macro-F1) üzerinden yapılmış; INT8 aktivasyon kalibrasyonunda yalnızca eğitim kümesinden 20 mini-yığın (1.280 pencere) kullanılmıştır. 9 kişilik test kümesine (2.947 pencere) yalnızca nihai ölçümde dokunulmuştur (Seeds: 42, 123, 999).",
        ],
        font_pt=12.5,
    )

    # =========================================================================
    # SLAYT 5: ANA SONUÇ TABLOSU (TABLO IV ÖZETİ)
    # =========================================================================
    s5 = prs.slides.add_slide(blank_layout)
    _add_header_banner(
        s5,
        "4. Ana Deney Sonuçları Tablosu (9 Test Kişisi, 3 Tohum Ortalama ± Std)",
        "Sınıflandırma başarımı, model boyutu, tepe bellek, CPU çıkarım gecikmesi ve FL iletişim yükü",
        "5 / 10",
    )

    table_rows_5: List[List[str]] = []
    mode_tr = {"Centralized": "Merkezi", "Federated (FedAvg)": "Federatif (FedAvg)"}
    priv_tr = {"None": "DP Yok", "DP (eps=3.0)": "DP-SGD (ε₁=3,0)", "DP (eps=8.0)": "DP-SGD (ε₂=8,0)"}
    for _, r in df.iterrows():
        eps_disp = "∞" if "∞" in str(r["epsilon_spent"]) else str(r["epsilon_spent"]).replace(".", ",")
        sig_disp = "—" if str(r["noise_multiplier"]) == "-" else str(r["noise_multiplier"]).replace(".", ",")
        table_rows_5.append(
            [
                str(r["experiment_id"]),
                f"{mode_tr.get(r['training_mode'], r['training_mode'])} | {priv_tr.get(r['privacy'], r['privacy'])}",
                eps_disp,
                sig_disp,
                str(r["representation"]),
                str(r["accuracy_formatted"]).replace(".", ","),
                str(r["macro_f1_formatted"]).replace(".", ","),
                f"{r['model_size_kb']:.2f}".replace(".", ","),
                f"{r['peak_memory_kb']:.2f}".replace(".", ","),
                str(r["latency_formatted"]).replace(".", ","),
                f"{r['fl_comm_mb']:.2f}".replace(".", ","),
            ]
        )

    t5_shape = s5.shapes.add_table(8, 11, Inches(0.35), Inches(1.18), Inches(12.63), Inches(4.55))
    _style_table(
        t5_shape.table,
        headers=[
            "Kod", "Eğitim ve Gizlilik Koşulu", "Harcanan ε", "σ", "Temsil",
            "Accuracy (%)", "Macro-F1 (%)", "Boyut (KB)", "Bellek (KB)", "Gecikme (ms)", "İletişim (MB)"
        ],
        rows=table_rows_5,
        col_widths=[0.65, 2.50, 0.92, 0.68, 0.80, 1.38, 1.38, 1.00, 1.02, 1.25, 1.05],
        font_pt=11.0,
        highlight_rows=(2, 6),
    )

    _add_card(
        s5,
        left=0.35,
        top=5.88,
        width=12.63,
        height=1.32,
        card_title="Tablodan Öne Çıkan Nicel Bulgular",
        bullets=[
            "Merkezi üst sınır %93,67 iken gizliliksiz FL (E2) %90,02 doğruluk üretmiştir (160,64 MB iletişim). Esnek DP (E6, ε=7,99) %81,23 doğrulukla güçlü bir gizlilik-fayda dengesi kurmuştur.",
            "INT8 statik kuantizasyon tüm rejimlerde boyutu 167,29 KB → 59,78 KB'a (2,80× küçülme) ve tepe belleği %42 düşürürken, E7'de doğruluğu %81,34'e (+0,11 puan) taşımıştır.",
        ],
        font_pt=12.5,
    )

    # =========================================================================
    # SLAYT 6: ŞEKİL 1 — ACCURACY VE MACRO-F1 KARŞILAŞTIRMASI
    # =========================================================================
    s6 = prs.slides.add_slide(blank_layout)
    _add_header_banner(
        s6,
        "5. Sınıflandırma Başarımı: E1–E7 Accuracy ve Macro-F1 Karşılaştırması",
        "Şekil 1 — Üç bağımsız rastgele tohum (42, 123, 999) ortalaması ve standart sapma hata çubukları",
        "6 / 10",
    )
    _add_image_fitted(
        s6, fig_dir / "fig1_accuracy_f1_comparison.png",
        box_left=0.35, box_top=1.22, box_w=8.35, box_h=5.90,
    )
    _add_card(
        s6,
        left=8.85,
        top=1.22,
        width=4.10,
        height=5.90,
        card_title="Şekil 1 Analizi",
        bullets=[
            "Yüksek Kararlılık (E1 & E2): Hem merkezi (%93,67 ± 0,65) hem federatif (%90,02 ± 0,74) temel modellerde tohumlar arası standart sapma <%0,8'dir.",
            "Non-IID Etkisi Sınırlı: 17 katılımcının verisini merkezileştirmeden eğitmek yalnızca 3,65 puanlık bir fark doğurmuştur.",
            "Gizlilik Ödünleşimi: ε₂=8,0'dan ε₁=3,0'a inildiğinde gürültü varyansı (σ²) 4,67 kat büyüdüğü için ortalama doğruluk %81,23'ten %70,92'ye geriler.",
            "FP32 vs. INT8 Eşliği: Her gizlilik çiftinde (E2-E3, E4-E5, E6-E7) FP32 ve INT8 sütunları neredeyse aynı yüksekliktedir.",
        ],
        font_pt=13.0,
    )

    # =========================================================================
    # SLAYT 7: ŞEKİL 2 — YAKINSAMA VE RÉNYI DP BÜTÇE HARCAMA EĞRİSİ (RQ1)
    # =========================================================================
    s7 = prs.slides.add_slide(blank_layout)
    _add_header_banner(
        s7,
        "6. Federatif Yakınsama ve Rényi DP Bütçe Artışı (RQ1)",
        "Şekil 2 — 30 iletişim turu boyunca doğrulama Macro-F1 eğrileri ve kümülatif ε takibi",
        "7 / 10",
    )
    _add_image_fitted(
        s7, fig_dir / "fig2_convergence_and_epsilon_curves.png",
        box_left=0.45, box_top=1.15, box_w=12.43, box_h=4.35,
    )
    _add_card(
        s7,
        left=0.45,
        top=5.62,
        width=12.43,
        height=1.58,
        card_title="RQ1 Bulguları: Yakınsama Dinamiği ve Tam Bütçe Kalibrasyonu",
        bullets=[
            "Gizliliksiz FL modeli (E2) ilk 5 tur içinde >%96 doğrulama başarımına ulaşırken; esnek DP modeli (E6, σ=2,03) gürültülü gradyanlar altında ilk 15 turda kademeli öğrenme yapıp 20–30. turlarda %85–90 bandına oturmuştur.",
            "Adım bazlı (step-based) RDPAccountant kalibrasyonu sayesinde kümülatif ε alt-doğrusal biçimde artmış ve 30. tur sonunda hedef eşiklere (ε₁=3,00 ve ε₂=7,99) aşım olmaksızın tam isabetle ulaşmıştır.",
        ],
        font_pt=12.5,
    )

    # =========================================================================
    # SLAYT 8: ŞEKİL 3 — DP × INT8 KUANTİZASYON ETKİLEŞİMİ (RQ2)
    # =========================================================================
    s8 = prs.slides.add_slide(blank_layout)
    _add_header_banner(
        s8,
        "7. Diferansiyel Gizlilik × INT8 Kuantizasyon Etkileşimi (RQ2)",
        "Şekil 3 — Gizlilik rejimleri boyunca FP32 ve INT8 PTQ modellerin Accuracy ve Macro-F1 uyumu",
        "8 / 10",
    )
    _add_image_fitted(
        s8, fig_dir / "fig3_dp_quantization_interaction.png",
        box_left=0.45, box_top=1.15, box_w=12.43, box_h=4.35,
    )
    _add_card(
        s8,
        left=0.45,
        top=5.62,
        width=12.43,
        height=1.58,
        card_title="RQ2 Ana Bulgusu: Yıkıcı Hata Birikimi Yok & Hafif Düzenlileştirici Etki",
        bullets=[
            "Üç gizlilik rejiminde de FP32 (düz çizgi) ve INT8 (kesikli çizgi) eğrileri üst üste çakışmaktadır (E2→E3: -0,05 puan; E4→E5: -0,51 puan; E6→E7: +0,11 puan Accuracy ve +0,14 puan Macro-F1).",
            "ε₂ = 8,0 rejiminde INT8 ızgara yuvarlaması, DP-SGD'nin ağırlıklarda bıraktığı küçük Gauss salınımlarını sönümleyerek hafif bir düzenlileştirici (denoising regularizer) etkisi yaratmış ve post-processing özelliği sayesinde ek ε maliyeti doğurmamıştır.",
        ],
        font_pt=12.5,
    )

    # =========================================================================
    # SLAYT 9: ŞEKİL 4 — MODEL BOYUTU VE SINIF BAZLI F1 ISI HARİTASI (RQ3)
    # =========================================================================
    s9 = prs.slides.add_slide(blank_layout)
    _add_header_banner(
        s9,
        "8. Kaynak Verimliliği ve Aktivite Sınıfı Bazında Analiz (RQ3)",
        "Şekil 4 — Model disk boyutu ödünleşimi (a) ve 6 aktivite sınıfı F1 ısı haritası (b)",
        "9 / 10",
    )
    _add_image_fitted(
        s9, fig_dir / "fig4_size_tradeoff_and_per_class_f1.png",
        box_left=0.45, box_top=1.15, box_w=12.43, box_h=4.35,
    )
    _add_card(
        s9,
        left=0.45,
        top=5.62,
        width=12.43,
        height=1.58,
        card_title="RQ3 ve Biyomekanik Sınıf Duyarlılığı Bulguları",
        bullets=[
            "Frekans-Seçici DP Etkisi: Düşük frekanslı yerçekimi yönelimine dayanan statik duruşlar (LAYING ~%98, STANDING ~%80,4, SITTING ~%73–77) ε₁=3,0'da dahi korunurken; ince adım fazlarına bağlı yürüyüş sınıfları ε₁=3,0'da karışıp ε₂=8,0'da (%72–82) toparlanmıştır.",
            "Donanım-Algoritma Bulgusu: INT8 modeller 2,80× daha küçük boyut (59,78 KB) ve %42 daha az bellek (189,95 KB) sunar. GroupNorm katmanlarının evrişime katlanamaması CPU gecikmesini ~0,30 ms'den ~1,32 ms'ye çıkarsa da bu süre gerçek zamanlı pencere adımının (1.280 ms) yalnızca %0,1'idir.",
        ],
        font_pt=12.0,
    )

    # =========================================================================
    # SLAYT 10: TAMAMLANAN TESLİMATLAR, SINIRLILIKLAR VE SONRAKİ ADIMLAR
    # =========================================================================
    s10 = prs.slides.add_slide(blank_layout)
    _add_header_banner(
        s10,
        "9. Genel Değerlendirme, Sınırlılıklar ve Sonraki Adımlar",
        "Temel kod ve deney matrisi tamamlanmış; bildiri yazımı ve seminer çıktıları planlanmıştır",
        "10 / 10",
    )
    _add_card(
        s10,
        left=0.45,
        top=1.25,
        width=6.05,
        height=5.85,
        card_title="Tamamlanan Teslimatlar ve Bilimsel Şeffaflık",
        bullets=[
            "Tekrarlanabilir Kod Deposu: Modüler kaynak kod, YAML konfigürasyonları, kurulum yönergesi ve 17/17 geçen otomatik birim testi (veri sızıntısı testi dahil).",
            "Eksiksiz Deney Çıktıları: 21/21 eğitilmiş/kuantize model (.pt), JSON metrik kayıtları, CSV/Markdown/LaTeX/Word sonuç tabloları ve 4 adet 300 DPI grafik.",
            "Açıkça Belgelenen Sınırlılıklar:",
            "    1) Uygulanan gizlilik istemci düzeyi (user-level) değil, örnek düzeyi (sample-level) yerel DP-SGD garantisidir.",
            "    2) Ölçümler adil karşılaştırma için CPU simülasyonunda yapılmış; fiziksel güç ölçer kullanılmadığı için batarya/mJ iddiasında bulunulmamıştır.",
        ],
        font_pt=13.0,
    )
    _add_card(
        s10,
        left=6.80,
        top=1.25,
        width=6.08,
        height=5.85,
        card_title="Konferans Bildirisi Durumu ve Sonraki Adımlar",
        bullets=[
            "IEEE Konferans Bildirisi: Özet, Giriş, İlgili Çalışmalar (20 kaynak) ve Sonuç bölümleri tamamlanmıştır.",
            "Sonraki Adımlar:",
            "    –  Yöntem, Deneysel Kurulum, Deneysel Sonuçlar, Tartışma ve Sınırlılıklar bölümlerinin yazılması.",
            "    –  Türkçe olarak hazırlanan bildirinin akademik İngilizceye çevrilmesi.",
            "    –  Çalışmanın tüm aşamalarını içeren kapsamlı proje sunumunun hazırlanması.",
            "    –  Seminer dersi kapsamında çalışmaya ait detaylı raporun hazırlanması.",
            "    –  Seminer dersi sunumunun hazırlanması.",
        ],
        font_pt=13.0,
    )

    out_pptx = get_path("docs/FedHAR_Q_Deney_Sonuclari_Ilerleme_Sunumu.pptx")
    prs.save(out_pptx)

    # Eşlikçi Markdown Sunum Özeti
    out_md = get_path("docs/Deney_Sonuclari_Ilerleme_Sunumu.md")
    md_text = r"""# FedHAR-Q — Temel Deney Sonuçları ve İlerleme Sunumu Özeti (10 Slayt)

Bu doküman, temel deneylerin (`E1`–`E7` × `3 tohum = 21 bağımsız koşu`) tamamlandığını gösteren tablo ve grafik destekli yeni ilerleme sunumunun (`docs/FedHAR_Q_Deney_Sonuclari_Ilerleme_Sunumu.pptx`) slayt akışını ve konuşmacı notlarını özetler.

- **Slayt 1 — Kapak:** Başlık, İngilizce alt başlık ve 4 ana KPI kartı (`21/21 koşu`, `41.286` parametre, `2,80×` sıkıştırma, `E7: %81,34` doğruluk).
- **Slayt 2 — Araştırma Soruları ve İlerleme Tablosu:** `RQ1–RQ3` tanımı + 6 iş paketinin tamamlanma durumu tablosu.
- **Slayt 3 — Veri Hattı ve `FedHAR1DCNN` Tablosu:** `17/4/9` kişi bazlı sıfır sızıntı protokolü + katman/parametre dağılım tablosu (`Tablo II`).
- **Slayt 4 — Deney Matrisi Tablosu (`E1`–`E7`):** Gizlilik hedefleri ($\varepsilon_1=3,0, \varepsilon_2=8,0, \delta=10^{-4}$), kalibre $\sigma$ değerleri ve 3 tohum protokolü (`Tablo III`).
- **Slayt 5 — Ana Sonuç Tablosu (`Tablo IV`):** 9 test katılımcısı üzerinde `Accuracy`, `Macro-F1`, `Boyut (KB)`, `Tepe Bellek (KB)`, `Gecikme (ms)` ve `FL İletişim (MB)` sonuçları.
- **Slayt 6 — Şekil 1 (Sınıflandırma Karşılaştırması):** `fig1_accuracy_f1_comparison.png` + hata çubukları ve `E1 vs E2` analizi.
- **Slayt 7 — Şekil 2 (Yakınsama ve RDP Bütçesi — RQ1):** `fig2_convergence_and_epsilon_curves.png` + 30 tur yakınsama ve `RDPAccountant` analizi.
- **Slayt 8 — Şekil 3 (DP × INT8 Etkileşimi — RQ2):** `fig3_dp_quantization_interaction.png` + yıkıcı hata birikimi olmaması ve hafif düzenlileştirici etki.
- **Slayt 9 — Şekil 4 (Kaynak Verimliliği ve Sınıf Bazlı F1 — RQ3):** `fig4_size_tradeoff_and_per_class_f1.png` + statik/dinamik sınıf ayrımı ve `GroupNorm` gecikme analizi.
- **Slayt 10 — Teslimatlar, Sınırlılıklar ve Sonraki Adımlar:** Tamamlanan çıktılar, bilimsel sınırlar ve nihai bildiri birleştirme adımları.
"""
    out_md.write_text(md_text, encoding="utf-8")
    return out_pptx, out_md


if __name__ == "__main__":
    pptx_p, md_p = build_visual_progress_presentation()
    print(f"[OK] Görsel ve Tablolu Sunum Üretildi: {pptx_p}")
    print(f"[OK] Sunum Özeti Kaydedildi: {md_p}")
