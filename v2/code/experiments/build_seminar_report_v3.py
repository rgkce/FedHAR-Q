r"""
Seminer Dersi Akademik Rapor Oluşturucu — v3 (8 Sayfalık Bildirinin Kısa Hali)
(`v2/code/experiments/build_seminar_report_v3.py`).

Özellikler:
- Eski seminer raporlarını (`docs/Seminer_Rapor.docx`, `v2/docs/Seminer_Rapor_v2.docx`)
  ve sunumları hiç değiştirmeden yeni `v2/docs/Seminer_Rapor_v3.docx` dosyasını üretir.
- `v2/paper/manuscript/FedHAR_Q_v2_IEEE_A4_Bildiri_8Sayfa.docx` bildirisinin
  **doğrudan kısaltılmış, öz ve akıcı 3–4 sayfalık** seminer raporu sürümüdür.
- Biçim: A4 tek sütun akademik düzen; gövde `Times New Roman 10 pt` iki yana yaslı,
  başlıklar `Times New Roman 11 pt Bold`, görselsiz (3 kompakt akademik tablo içerir).
"""

from __future__ import annotations

from pathlib import Path
from typing import Sequence

import docx
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt

V2_ROOT = Path(__file__).resolve().parents[2]
OUT_DOCX = V2_ROOT / "docs" / "Seminer_Rapor_v3.docx"


def _set_run_font(
    run: docx.text.run.Run,
    size_pt: float = 10.0,
    bold: bool = False,
    italic: bool = False,
) -> None:
    run.font.name = "Times New Roman"
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.italic = italic
    rPr = run._r.get_or_add_rPr()
    rFonts = parse_xml(
        f'<w:rFonts {nsdecls("w")} w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>'
    )
    for old in rPr.findall(qn("w:rFonts")):
        rPr.remove(old)
    rPr.append(rFonts)


def _add_heading(
    doc: docx.Document,
    text: str,
    center: bool = False,
    space_before: float = 6.0,
    space_after: float = 2.0,
) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.06
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    _set_run_font(r, size_pt=11.0, bold=True)


def _add_body(
    doc: docx.Document,
    text: str,
    align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    space_after: float = 2.8,
    italic: bool = False,
    bold_prefix: str | None = None,
) -> None:
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.06
    if bold_prefix:
        rp = p.add_run(bold_prefix)
        _set_run_font(rp, size_pt=10.0, bold=True, italic=italic)
    r = p.add_run(text)
    _set_run_font(r, size_pt=10.0, bold=False, italic=italic)


def _add_table(
    doc: docx.Document,
    headers: Sequence[str],
    rows: Sequence[Sequence[str]],
    col_cm: Sequence[float],
    left_cols: Sequence[int] = (1,),
    font_pt: float = 8.5,
) -> None:
    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl._tbl.tblPr.append(
        parse_xml(
            f"""
            <w:tblBorders {nsdecls('w')}>
              <w:top w:val="single" w:sz="8" w:space="0" w:color="000000"/>
              <w:bottom w:val="single" w:sz="8" w:space="0" w:color="000000"/>
              <w:insideH w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/>
              <w:left w:val="none"/><w:right w:val="none"/><w:insideV w:val="none"/>
            </w:tblBorders>
            """
        )
    )

    for c_idx, h_text in enumerate(headers):
        cell = tbl.cell(0, c_idx)
        cell.width = Cm(col_cm[c_idx])
        cell._tc.get_or_add_tcPr().append(
            parse_xml(
                f'<w:tcBorders {nsdecls("w")}><w:bottom w:val="single" w:sz="6" w:space="0" w:color="000000"/></w:tcBorders>'
            )
        )
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT if c_idx in left_cols else WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(1.2)
        p.paragraph_format.space_after = Pt(1.2)
        p.paragraph_format.line_spacing = 1.0
        r = p.add_run(h_text)
        _set_run_font(r, size_pt=font_pt, bold=True)

    for r_idx, row_vals in enumerate(rows):
        tbl.rows[r_idx + 1]._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        is_last_hl = (r_idx == len(rows) - 1 and row_vals[0].startswith("Bu Çalışma"))
        for c_idx, val in enumerate(row_vals):
            cell = tbl.cell(r_idx + 1, c_idx)
            cell.width = Cm(col_cm[c_idx])
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if c_idx in left_cols else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(1.0)
            p.paragraph_format.space_after = Pt(1.0)
            p.paragraph_format.line_spacing = 1.0
            r = p.add_run(val)
            _set_run_font(r, size_pt=font_pt, bold=(c_idx == 0 or is_last_hl))


def build_seminar_report_v3() -> Path:
    doc = docx.Document()

    for sec in doc.sections:
        sec.page_width = Cm(21.0)
        sec.page_height = Cm(29.7)
        sec.top_margin = Cm(1.7)
        sec.bottom_margin = Cm(1.7)
        sec.left_margin = Cm(1.85)
        sec.right_margin = Cm(1.85)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(10)

    # Başlık Künyesi
    _add_heading(
        doc,
        "SÜLEYMAN DEMİREL ÜNİVERSİTESİ — BİLGİSAYAR MÜHENDİSLİĞİ BÖLÜMÜ",
        center=True,
        space_before=0,
        space_after=1.5,
    )
    _add_heading(
        doc,
        "Federatif İnsan Aktivite Tanımada Diferansiyel Gizlilik ve Kuantizasyonun Birlikte Etkisi",
        center=True,
        space_before=1.5,
        space_after=2.5,
    )
    _add_body(
        doc,
        "Seminer Dersi Akademik Raporu (8 Sayfalık Bildiri Özeti)  |  Rümeysa Gökçe  |  Danışman: [Danışman Unvanı, Adı Soyadı]",
        align=WD_ALIGN_PARAGRAPH.CENTER,
        space_after=5,
        italic=True,
    )

    # ÖZET
    _add_heading(doc, "ÖZET", space_before=2, space_after=2)
    _add_body(
        doc,
        "Akıllı telefon ve giyilebilir sensörlerle yürütülen insan aktivite tanıma (HAR) uygulamaları, sürekli kaydedilen hareket serilerinin kişisel davranış izlerini barındırması nedeniyle ciddi mahremiyet riskleri taşır; uç cihazların kısıtlı bellek kaynakları ise model sıkıştırmayı zorunlu kılar. Bu çalışmada federatif öğrenme (FL), örnek düzeyi diferansiyel gizlilikli stokastik gradyan inişi (DP-SGD) ve eğitim sonrası statik sekiz bit tamsayı kuantizasyonunun (INT8 PTQ) sınıflandırma başarımı ile kaynak tüketimi üzerindeki ortak etkisi incelenmiştir. UCI HAR veri kümesinin dokuz kanallı ham eylemsizlik sinyalleri üzerinde veri sızıntısını önleyen kişi bazlı bir ayrım (17 eğitim, 4 doğrulama/vekil ve 9 test katılımcısı) uygulanmış; grup normalizasyonu kullanan 41.286 parametreli hafif bir tek boyutlu evrişimli sinir ağı (1D-CNN) tasarlanmıştır. Gizli eğitim verisine yeniden erişmeyen ayrık vekil kalibrasyon protokolüyle (val_proxy) son işleme bağışıklığı (Δε = 0) korunmuş; tüm istemcilerde bireysel Rényi gizlilik bütçeleri doğrulanarak yedi deney koşulu beş rastgele tohumla (35 koşu) değerlendirilmiştir. Gizliliksiz federatif model %90,02 doğrulukla merkezi üst sınıra (%93,47) yaklaşmış; 6×6 karmaşıklık matrisleri DP gürültüsünün statik duruşları (%85,80 doğru tanıma) bozmazken dinamik hataların %97,8'ini yürüyüş ve merdiven sınıflarının kendi içine hapsettiğini göstermiştir. INT8 kuantizasyon yıkıcı kayıp doğurmamış, boyutu 2,80 kat küçültmüş ve tepe çıkarım belleğini %42,0 azaltmıştır.",
        space_after=2,
    )
    _add_body(
        doc,
        "1D-CNN, diferansiyel gizlilik, eğitim sonrası kuantizasyon, federatif öğrenme, insan aktivite tanıma, Rényi diferansiyel gizliliği, UCI HAR.",
        bold_prefix="Anahtar Kelimeler: ",
        space_after=4,
    )

    # 1. GİRİŞ
    _add_heading(doc, "1. GİRİŞ VE ARAŞTIRMA SORULARI")
    _add_body(
        doc,
        "Akıllı telefonlardaki ivmeölçer ve jiroskop sensörleri üzerinden yürütülen HAR sistemleri; yaşlı takibi, rehabilitasyon ve düşme tespiti gibi sağlık uygulamalarında yaygın olarak kullanılır [1]–[3]. Ancak ham hareket kayıtlarını tek bir merkezi sunucuda toplamak kişinin yürüyüş imzasını ve günlük rutinini ifşa eder [4]. Federatif öğrenme (FL), ham veriyi cihazda tutarak yalnızca yerel ağırlık güncellemelerini birleştirir (FedAvg) [5]–[8]. Yine de korumasız ağırlık farkları üyelik çıkarımı veya gradyan tersine çevirme saldırılarıyla bilgi sızdırabilir; bu nedenle örnek gradyanlarını kırpıp Gauss gürültüsü ekleyen DP-SGD ve kaybı sıkı sınırlarla izleyen Rényi diferansiyel gizliliği (RDP) temel savunma araçlarıdır [9]–[13]. Donanım tarafında ise dar bellekli giyilebilir birimler için FP32 modellerin statik INT8 PTQ ile sıkıştırılması gerekir [14]–[16].",
    )
    _add_body(
        doc,
        "Bu çalışmada FL, Poisson alt-örneklemeli örnek düzeyi DP-SGD ve saf son işleme garantili statik INT8 PTQ yöntemlerinin ortak davranışı UCI HAR ham sinyalleri üzerinde üç soruyla incelenmiştir: (1) RQ1: Sıkı (ε₁ = 3,0) ve ılımlı (ε₂ = 8,0) DP bütçeleri genel doğruluğu ile dinamik ve statik hareket bloklarını nasıl etkiler? (2) RQ2: Gizli eğitim verisine yeniden erişmeyen statik FP32 → INT8 dönüşümü, DP gürültülü modellerde ek kayıp yaratır mı? (3) RQ3: Doğruluk, model boyutu, tepe bellek ve çıkarım gecikmesi arasında nasıl bir uç cihaz dengesi oluşur?",
    )

    # 2. İLGİLİ ÇALIŞMALAR
    _add_heading(doc, "2. İLGİLİ ÇALIŞMALAR VE ARAŞTIRMA BOŞLUĞU")
    _add_body(
        doc,
        "UCI HAR veri kümesinde Anguita vd. [1] 561 el yapımı öznitelikle %96,00 doğruluk alırken, Sarkar vd. [2] CWT imgeleri ve genetik algoritma seçimiyle %99,45'e, Raja Sekaran vd. [3] 9 ham kanal üzerinde ~183K parametreli TCN-GRU ağıyla %97,25'e ulaşmıştır; ancak hepsi veriyi merkezde toplar [4]. Dağıtık tarafta McMahan vd. [5] FedAvg algoritmasını, Beutel vd. [8] Flower çerçevesini geliştirmiş; Albogamy [7] ise 1D-CNN + LSTM-GRU ağıyla %95,60 federatif UCI HAR doğruluğu elde etmiştir fakat resmi DP veya INT8 sıkıştırma uygulamamıştır. Gizlilik ekseninde Abadi vd. [9] DP-SGD'yi, Mironov [10] RDP muhasebesini, McMahan vd. [11] istemci düzeyi DP-FedAvg'ı ve Yousefpour vd. [12] GroupNorm zorunluluğunu içeren Opacus kütüphanesini sunmuştur; Saha vd. [13] DP-SGD'nin uç cihazlar için en uygulanabilir savunma olduğunu doğrulamıştır. Kuantizasyon tarafında Jacob vd. [14], Nagel vd. [15] ve Gholami vd. [16] gürültüsüz merkezi ağlarda INT8 sıkıştırmayı sistemleştirirken, DP ile kuantizasyonu birleştiren FL çalışmaları [17]–[20] yalnızca görüntü veri kümelerinde uplink haberleşme gradyanlarını sıkıştırmıştır. Tablo 1'de özetlendiği üzere, sürekli DP gürültüsü ile çıkarım aşamasındaki ayrık INT8 yuvarlama hatasının sensör serilerinde etkileşimi ve kalibrasyon verisinin DP garantisine etkisi bu çalışmayla incelenmektedir [6].",
        space_after=2.5,
    )

    _add_body(
        doc,
        "Tablo 1. İlgili Literatür Grupları ve Bu Çalışmanın (FedHAR-Q) Karşılaştırmalı Konumu",
        align=WD_ALIGN_PARAGRAPH.CENTER,
        space_after=1.5,
        italic=True,
    )
    _add_table(
        doc,
        headers=["Çalışma Grubu", "Kaynaklar", "Alan / Veri", "FL", "DP", "INT8 Çıkarım", "Saf Post-Proc.", "Din./Stat. Analiz"],
        rows=[
            ["Merkezi HAR", "[1]–[3]", "UCI HAR", "✗", "✗", "✗", "—", "✗"],
            ["Federatif HAR & Altyapı", "[4], [7], [8]", "UCI HAR, IoMT", "✓", "✗", "✗", "—", "✗"],
            ["FL & Derin Ağlarda DP", "[5], [6], [9]–[13]", "Görüntü, Dil", "Kısmi", "✓", "✗", "—", "✗"],
            ["Uç Cihaz Kuantizasyonu", "[14]–[16]", "ImageNet, Edge", "✗", "✗", "✓", "—", "✗"],
            ["DP + Uplink Sıkıştırma", "[17]–[20]", "MNIST, CIFAR-10", "✓", "✓", "✗ (Uplink)", "✗", "✗"],
            ["Bu Çalışma (FedHAR-Q)", "5 Tohum (35 Koşu)", "UCI HAR (Ham)", "✓", "✓", "✓ (PTQ)", "✓ (val_proxy)", "✓ (6×6 Matris)"],
        ],
        col_cm=[3.5, 2.3, 2.4, 1.1, 1.0, 1.9, 2.3, 2.8],
        left_cols=(0, 1),
        font_pt=8.2,
    )

    # 3. YÖNTEM VE DENEYSEL KURULUM
    _add_heading(doc, "3. YÖNTEM VE DENEYSEL KURULUM")
    _add_body(
        doc,
        "Sıfır Sızıntılı Veri Ayrımı ve Ortak Mimari: 50 Hz hızındaki 9 ham UCI HAR kanalı %50 örtüşmeli 2,56 sn (9 × 128) pencerelere kesilmiştir [1]. Olası veri sızıntısını önlemek üzere ayrım kişi düzeyindedir: 9 test katılımcısı (2.947 pencere) kilitli tutulmuş, kalan 21 kişi 17 federatif eğitim istemcisine (5.879 pencere, 281 ≤ n_k ≤ 408, doğal Non-IID) ve 4 doğrulama/vekil katılımcısına (1.473 pencere) ayrılmıştır. Kanal bazlı Z-skor istatistikleri yalnızca 17 eğitim kişisinden çıkarılmıştır. Tüm koşullarda 41.286 parametreli ortak FedHAR1DCNN ağı (QuantStub → Blok1: Conv 9→32 + GN(8) + MaxPool → Blok2: Conv 32→64 + GN(8) + MaxPool → Blok3: Conv 64→64 + GN(8) + AdaptiveAvgPool(4) → Linear 256→64→6 → DeQuantStub) kullanılmıştır. BatchNorm yerine örnek-içi GroupNorm(8) tekil örnek gradyan hesabını korurken [12], kompakt boyut gürültü enerjisini sınırlar ve 4 bölgeli havuzlama yürüyüş adım fazını tutar.",
    )
    _add_body(
        doc,
        "Poisson DP-SGD, Saf Son İşleme INT8 ve 35 Koşuluk Matris: Federatif eğitim Flower [8] üzerinde K = 17 istemci, R = 30 tur ve E = 2 yerel epoch ile yürütülmüştür. DP koşullarında (E4–E7) Opacus DPDataLoader [12] ile bağımsız Poisson örneklemesi (q_k = 1/|B_k|) uygulanmış; rastgele yığın boyutundan sızıntı olmaması için kayıp sum indirgemeli hesaplanıp payda sabit beklenen yığın boyutuna (B_k* = round(q_k·n_k)) kilitlenmiştir (C = 2,0). Seçilen δ = 10⁻⁴ değeri tüm istemcilerde yerel 1/n_k sınırının 24,5×–35,6× altındadır. Uygulanan garanti kullanıcıyı tümüyle gizleyen istemci düzeyi DP [11] değil, yerel pencereleri koruyan örnek düzeyi Poisson DP-SGD'dir. Eğitim sonrası statik INT8 PTQ (qint8 simetrik ağırlık, quint8 asimetrik aktivasyon) [14], [15], DP son işleme bağışıklığını (Δε = 0) bozmamak üzere gizli eğitim verisi yerine ayrık 4 kişilik doğrulama/vekil kümesi (val_proxy) üzerinde 20 mini-yığınla kalibre edilmiştir [10], [20]. Tüm matris 8 çekirdekli Intel64 CPU (16 GB RAM, GPU kapalı) üzerinde beş rastgele tohumla ({42, 123, 999, 2024, 777}; 35 bağımsız koşu, koşul başına 14.735 test tahmini) değerlendirilmiştir.",
    )

    # 4. DENEYSEL SONUÇLAR VE TARTIŞMA
    _add_heading(doc, "4. DENEYSEL SONUÇLAR VE TARTIŞMA")
    _add_body(
        doc,
        "Tablo 2. E1–E7 Koşulları: Sınıflandırma, Sistem ve Dinamik/Statik Blok Sonuçları (5 Tohum = 35 Koşu, Ort. ± Std)",
        align=WD_ALIGN_PARAGRAPH.CENTER,
        space_after=1.5,
        italic=True,
    )
    _add_table(
        doc,
        headers=["Kod", "Koşul", "Maks. ε_k", "σ_k [Min–Maks]", "Test Acc (%)", "Macro-F1 (%)", "Din./Stat. Rec.", "Boyut/RAM (KB)", "Gecikme (ms)"],
        rows=[
            ["E1", "Merkezi (FP32)", "∞", "—", "93,47 ± 1,04", "93,45 ± 1,04", "96,6 / 90,7%", "167,3 / 327,6", "0,342 ± 0,060"],
            ["E2", "FL FedAvg (FP32)", "∞", "—", "90,02 ± 0,78", "90,11 ± 0,81", "95,6 / 85,1%", "167,3 / 327,6", "0,348 ± 0,059"],
            ["E3", "FL + INT8 (val_proxy)", "∞", "—", "90,04 ± 0,83", "90,13 ± 0,86", "95,6 / 85,1%", "59,8 / 190,0", "1,488 ± 0,174"],
            ["E4", "FL + DP (ε₁=3, FP32)", "3,00", "4,39 [4,02–4,73]", "71,85 ± 4,78", "68,83 ± 7,26", "56,2 / 85,8%", "167,3 / 327,6", "0,386 ± 0,028"],
            ["E5", "FL + DP + INT8 (Δε=0)", "3,00", "4,39 [4,02–4,73]", "71,12 ± 4,57", "67,75 ± 7,13", "54,6 / 85,8%", "59,8 / 190,0", "1,625 ± 0,170"],
            ["E6", "FL + DP (ε₂=8, FP32)", "7,99", "2,03 [1,88–2,18]", "78,52 ± 3,46", "77,20 ± 4,76", "70,8 / 85,4%", "167,3 / 327,6", "0,371 ± 0,024"],
            ["E7", "FL + DP + INT8 (Δε=0)", "7,99", "2,03 [1,88–2,18]", "78,26 ± 3,42", "76,90 ± 4,84", "70,3 / 85,3%", "59,8 / 190,0", "1,591 ± 0,064"],
        ],
        col_cm=[0.8, 2.9, 1.2, 2.1, 1.9, 1.9, 2.1, 2.2, 2.2],
        left_cols=(1,),
        font_pt=8.1,
    )

    _add_body(
        doc,
        "Temel Modeller ve Bireysel RDP Doğrulaması (RQ1): Merkezi E1 (%93,47) ile gizliliksiz FL modeli E2 (%90,02; 30 turda 160,64 MB iletişim) arasındaki 3,45 puanlık fark, yürüyüşten (%98,04 vs %98,02) değil bireysel kemer açısına duyarlı oturma/ayakta duruşlarından doğmaktadır. 170 istemci-tohum kaydının tamamında (170/170) üç Poisson adım grubu sıfır bütçe aşımıyla doğrulanmıştır: 4 küçük istemci (T_k=300, q_k=0,200, ≥31,6× pay, ε_30=2,998 / 7,994), 11 orta istemci (T_k=360, q_k=0,167, ≥26,1× pay, ε_30=2,991 / 7,994) ve 2 büyük istemci (T_k=420, q_k=0,143, ≥24,5× pay, ε_30=2,993 / 7,995).",
        space_after=2.5,
    )

    _add_body(
        doc,
        "Tablo 3. Statik INT8 Kalibrasyon Gizlilik Denetimi (5 Tohum, Test Acc % — 45 Dönüşüm)",
        align=WD_ALIGN_PARAGRAPH.CENTER,
        space_after=1.5,
        italic=True,
    )
    _add_table(
        doc,
        headers=["Kalibrasyon Protokolü", "Gizli D_train Erişimi", "Δε_PTQ", "E3 (DP Yok)", "E5 (ε₁=3,0)", "E7 (ε₂=8,0)"],
        rows=[
            ["val_proxy (v2 Önerilen — Ayrık D_val)", "Hayır", "0", "90,04 (+0,02)", "71,12 (-0,73)", "78,26 (-0,26)"],
            ["data_free_gaussian (Sentetik N(0,1))", "Hayır", "0", "90,06 (+0,04)", "71,10 (-0,75)", "77,75 (-0,78)"],
            ["train_private (Tanısal D_train)", "Evet", "Riskli", "90,02 (0,00)", "70,97 (-0,88)", "78,20 (-0,32)"],
        ],
        col_cm=[5.6, 2.7, 1.5, 2.5, 2.5, 2.5],
        left_cols=(0,),
        font_pt=8.2,
    )

    _add_body(
        doc,
        "Kalibrasyon Denetimi, Dinamik/Statik Keşfi ve Uç Verimlilik (RQ2–RQ3): Tablo 3, gizli D_train verisine dokunmayan val_proxy kalibrasyonunun tanısal train_private yöntemine kıyasla hiçbir doğruluk kaybı yaratmadığını ve tüm gizlilik rejimlerinde DP × INT8 hata birikiminin oluşmadığını (ΔAcc ∈ [-0,73%, +0,02%]) kanıtlamaktadır. Birleştirilmiş 6×6 karmaşıklık matrisleri ise çarpıcı bir spektral seçicilik ortaya koyar: 128 adım boyunca yönü değişmeyen sabit (DC) yerçekimi vektörüne dayanan statik duruş bloğu (oturma, ayakta, uzanma) en sıkı DP altında dahi bozulmaz (E2: %85,05 → E4: %85,80; uzanma %99,76 F1). Dinamik yürüyüş bloğunda doğru tanıma %95,61'den %56,16'ya (E4) düşse de bloklar arası çapraz sızma yalnızca %0,84'tür; yani dinamik hatanın %97,8'i yürüyüş ve merdiven sınıflarının kendi içindeki adım fazı karışmasıdır. E4'te UPSTAIRS (±%25,8) ve DOWNSTAIRS (±%26,0) yüksek varyansı, ağır gürültüde farklı tohumların dinamik tahminleri farklı baskın yürüyüş sınıflarına kaydırmasından doğar; ε₂=8,0 bütçesi (E6) UPSTAIRS varyansını ±%5,4'e daraltır. Kaynak tarafında INT8 tüm rejimlerde disk boyutunu 2,80× (59,80 KB) ve tepe RAM'i %42,0 (189,95 KB) azaltır; GroupNorm köprülerinin yarattığı ~1,59 ms CPU gecikmesi 1.280 ms karar aralığının yalnızca %0,12'sidir. Ağır ve DP/INT8 içermeyen Sarkar (%99,45) [2], Raja Sekaran (%97,25) [3] ve Albogamy (%95,60) [7] modelleriyle kıyaslandığında birkaç puanlık fark; 41K parametre, GroupNorm, sıfır sızıntılı kişi ayrımı ve resmi Rényi DP garantisinin bilinçli takasıdır.",
    )

    # 5. SONUÇ
    _add_heading(doc, "5. SONUÇ, SINIRLILIKLAR VE YENİDEN ÜRETİLEBİLİRLİK")
    _add_body(
        doc,
        "FedHAR-Q sonuçları, ılımlı örnek düzeyi Rényi DP (ε_k ≤ 7,99, δ = 10⁻⁴) ile ayrık val_proxy statik INT8 kuantizasyonun (Δε = 0) birbirini bozmadan çalıştığını (E7: %78,26 doğruluk, 59,80 KB disk, %42 RAM tasarrufu) ve DP kaynaklı kaybın %97,8 oranında dinamik yürüyüş/merdiven grubu içinde kaldığını göstermiştir. Üç kapsam sınırı vardır: koruma istemci düzeyi değil örnek düzeyidir [11]; ampirik üyelik çıkarımı saldırısı (LiRA MIA) [20] test edilmemiştir; hız ölçümleri masaüstü CPU'da yapıldığından enerji (mJ) iddiasında bulunulmamıştır. Tüm deneyler 5 sabit tohum, YAML konfigürasyonu ve 19/19 otomatik birim testiyle doğrulanmıştır. Gelecek çalışmada gömülü ARM donanımlarda güç ölçümü, sıkı DP'deki dinamik faz karışmasını azaltmak üzere QAT + DP-SGD ortak tasarımı ve istemci düzeyi DP ile LiRA MIA testleri yürütülecektir.",
    )

    # KAYNAKLAR
    _add_heading(doc, "KAYNAKLAR", space_before=5, space_after=1.5)
    refs = [
        "[1] D. Anguita vd., \"A public domain dataset for human activity recognition using smartphones,\" Proc. ESANN, 2013, s. 437–442.",
        "[2] A. Sarkar vd., \"Human activity recognition from sensor data using spatial attention-aided CNN with genetic algorithm,\" Neural Comput. Appl., c. 35, no. 7, s. 5165–5191, 2023.",
        "[3] S. Raja Sekaran vd., \"A hybrid TCN-GRU model for classifying human activities using smartphone inertial signals,\" PLOS ONE, c. 19, no. 8, e0304655, 2024.",
        "[4] O. Aouedi vd., \"Federated learning for human activity recognition: Overview, advances, and challenges,\" IEEE Open J. Commun. Soc., c. 5, s. 7341–7367, 2024.",
        "[5] H. B. McMahan vd., \"Communication-efficient learning of deep networks from decentralized data,\" Proc. AISTATS, c. 54, 2017, s. 1273–1282.",
        "[6] P. Kairouz vd., \"Advances and open problems in federated learning,\" Found. Trends Mach. Learn., c. 14, no. 1–2, s. 1–210, 2021.",
        "[7] F. R. Albogamy, \"Federated learning for IoMT-enhanced human activity recognition with hybrid LSTM-GRU networks,\" Sensors, c. 25, no. 3, 907, 2025.",
        "[8] D. J. Beutel vd., \"Flower: A friendly federated learning research framework,\" arXiv:2007.14390, 2020.",
        "[9] M. Abadi vd., \"Deep learning with differential privacy,\" Proc. ACM SIGSAC CCS, 2016, s. 308–318.",
        "[10] I. Mironov, \"Rényi differential privacy,\" Proc. IEEE 30th Comput. Secur. Found. Symp. (CSF), 2017, s. 263–275.",
        "[11] H. B. McMahan vd., \"Learning differentially private recurrent language models,\" Proc. ICLR, 2018, s. 1–14.",
        "[12] A. Yousefpour vd., \"Opacus: User-friendly differential privacy library in PyTorch,\" NeurIPS Workshop PriML, arXiv:2109.12298, 2021.",
        "[13] S. Saha vd., \"A multifaceted survey on privacy preservation of federated learning,\" Artif. Intell. Rev., c. 57, no. 7, 184, 2024.",
        "[14] B. Jacob vd., \"Quantization and training of neural networks for efficient integer-arithmetic-only inference,\" Proc. IEEE/CVF CVPR, 2018, s. 2704–2713.",
        "[15] M. Nagel vd., \"A white paper on neural network quantization,\" arXiv:2106.08295, 2021.",
        "[16] A. Gholami vd., \"A survey of quantization methods for efficient neural network inference,\" Low-Power Computer Vision, CRC Press, 2022, s. 291–326.",
        "[17] Y. Youn vd., \"Randomized quantization is all you need for differential privacy in federated learning,\" arXiv:2306.11913, 2023.",
        "[18] C. Guo vd., \"Privacy-aware compression for federated learning through numerical mechanism design,\" Proc. ICML, c. 202, 2023, s. 12086–12105.",
        "[19] B. Hasırcıoğlu ve D. Gündüz, \"Communication efficient private federated learning using dithering,\" Proc. IEEE ICASSP, 2024, s. 7575–7579.",
        "[20] T. Kang vd., \"The effect of quantization in federated learning: A Rényi differential privacy perspective,\" Proc. IEEE MeditCom, 2024, s. 233–238.",
    ]
    for ref_line in refs:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Cm(0.6)
        p.paragraph_format.first_line_indent = Cm(-0.6)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(1.0)
        p.paragraph_format.line_spacing = 1.02
        r = p.add_run(ref_line)
        _set_run_font(r, size_pt=9.0)

    OUT_DOCX.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUT_DOCX))
    return OUT_DOCX


if __name__ == "__main__":
    p = build_seminar_report_v3()
    print(f"[OK v3] Seminer Raporu Oluşturuldu: {p}")
