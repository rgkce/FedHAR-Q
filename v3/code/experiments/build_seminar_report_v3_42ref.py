r"""
FedHAR-Q v3 (42 Kaynaklı Güncel Çalışma) — Seminer Raporu Oluşturucu.

Kurallar:
- Türkçe akademik rapor, ~4 sayfa
- Times New Roman 10 pt ana metin, 11 pt Bold başlıklar
- Sade, dengeli tablolar (görsel eklenmez, temiz akademik rapor düzeni)
- Tüm v3 güncel bulguları dahil:
  * 42 CrossRef-doğrulamalı kaynak (2022–2026: 32/42 = %76,2)
  * 5 tohum = 35 ana koşu + 10 lr=0.002 kontrol koşusu + 10 FIXNORM duyarlılık koşusu (= 55 koşu)
  * Opacus Denklem 5 uyumu (reduction="sum", loss_reduction="mean", expected_batch_size)
  * Eşleştirilmiş INT8-FP32 %95 GA ve p değerleri
  * Normalizasyon duyarlılık analizi, aktivite bazlı recall ve seed=42 kırpma oranları
  * Pencere düzeyi DP (kişi düzeyi değil), %50 örtüşme ve INT8 CPU gecikme artışı vurgusu

Çıktı: `v3/docs/Seminer_Rapor_v3.docx`
"""

from __future__ import annotations

from pathlib import Path

import docx
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

OUT_DOCX = Path("v3/docs/Seminer_Rapor_v3.docx")


def _set_table_borders(table: docx.table.Table) -> None:
    tbl_pr = table._tbl.tblPr
    existing = tbl_pr.find(qn("w:tblBorders"))
    if existing is not None:
        tbl_pr.remove(existing)
    borders = OxmlElement("w:tblBorders")
    for bname, val, sz, color in [
        ("top", "single", "8", "000000"),
        ("bottom", "single", "8", "000000"),
        ("insideH", "single", "4", "888888"),
        ("left", "none", "0", "FFFFFF"),
        ("right", "none", "0", "FFFFFF"),
        ("insideV", "none", "0", "FFFFFF"),
    ]:
        el = OxmlElement(f"w:{bname}")
        el.set(qn("w:val"), val)
        el.set(qn("w:sz"), sz)
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)
        borders.append(el)
    tbl_pr.append(borders)


def _shade(cell, hex_color: str) -> None:
    cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>'))


def _cell_pad(cell, t=35, b=35, l=65, r=65) -> None:
    tcMar = OxmlElement("w:tcMar")
    for k, v in (("top", t), ("bottom", b), ("left", l), ("right", r)):
        n = OxmlElement(f"w:{k}")
        n.set(qn("w:w"), str(v))
        n.set(qn("w:type"), "dxa")
        tcMar.append(n)
    cell._tc.get_or_add_tcPr().append(tcMar)


def add_h(doc: docx.Document, text: str, before: float = 8, after: float = 2.5) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(11)
    r.bold = True
    r.font.color.rgb = RGBColor(0, 0, 0)


def add_p(doc: docx.Document, text: str, bold_lead: str = "", after: float = 4, italic: bool = False) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = 1.05
    if bold_lead:
        rl = p.add_run(bold_lead)
        rl.font.name = "Times New Roman"
        rl.font.size = Pt(10)
        rl.bold = True
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(10)
    r.italic = italic


def add_tbl(doc: docx.Document, caption: str, headers: list[str], rows: list[list[str]], widths_cm: list[float], fsize: float = 8.0) -> None:
    cp = doc.add_paragraph()
    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cp.paragraph_format.space_before = Pt(5)
    cp.paragraph_format.space_after = Pt(2)
    cp.paragraph_format.keep_with_next = True
    cr = cp.add_run(caption)
    cr.font.name = "Times New Roman"
    cr.font.size = Pt(9)
    cr.bold = True

    t = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    _set_table_borders(t)

    for ci, h in enumerate(headers):
        cell = t.rows[0].cells[ci]
        cell.width = Cm(widths_cm[ci])
        _shade(cell, "EFEFEF")
        _cell_pad(cell)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if ci > 0 else WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        r.font.name = "Times New Roman"
        r.font.size = Pt(fsize)
        r.bold = True

    for ri, rdata in enumerate(rows):
        for ci, val in enumerate(rdata):
            cell = t.rows[ri + 1].cells[ci]
            cell.width = Cm(widths_cm[ci])
            _cell_pad(cell)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if ci > 0 else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            r = p.add_run(val)
            r.font.name = "Times New Roman"
            r.font.size = Pt(fsize)
            if ci == 0:
                r.bold = True

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(2)


def main() -> None:
    doc = docx.Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(1.8)
    sec.bottom_margin = Cm(1.8)
    sec.left_margin = Cm(2.0)
    sec.right_margin = Cm(2.0)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(10)

    # Başlık bloğu
    tp = doc.add_paragraph()
    tp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    tp.paragraph_format.space_after = Pt(3)
    tr = tp.add_run("SEMİNER DERSİ RAPORU (v3 — 42 Kaynaklı Güncel Çalışma)")
    tr.font.name = "Times New Roman"
    tr.font.size = Pt(11)
    tr.bold = True

    tp2 = doc.add_paragraph()
    tp2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    tp2.paragraph_format.space_after = Pt(2)
    tr2 = tp2.add_run("Federatif İnsan Aktivite Tanımada Diferansiyel Gizlilik ve Kuantizasyonun Birlikte Etkisi (FedHAR-Q)")
    tr2.font.name = "Times New Roman"
    tr2.font.size = Pt(11)
    tr2.bold = True

    mp = doc.add_paragraph()
    mp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    mp.paragraph_format.space_after = Pt(8)
    mr = mp.add_run("Rümeysa Gökçe  |  Bilgisayar Mühendisliği Bölümü, Süleyman Demirel Üniversitesi  |  Isparta, Türkiye")
    mr.font.name = "Times New Roman"
    mr.font.size = Pt(10)
    mr.italic = True

    # 1. Özet ve Problem Tanımı
    add_h(doc, "1. Giriş, Problem Tanımı ve Araştırma Soruları", before=4)
    add_p(
        doc,
        "Akıllı telefon ve giyilebilir sensörlerle yürütülen insan aktivite tanıma (HAR) uygulamaları, sürekli kaydedilen "
        "ivmeölçer ve jiroskop serilerinin kişisel hareket alışkanlıklarını yansıtması nedeniyle mahremiyet riskleri taşır. "
        "Ham verinin cihazda tutulduğu federatif öğrenme (FL) doğrudan veri paylaşımını önlese de, sunucuya gönderilen "
        "model güncellemeleri üzerinden bilgi sızması mümkündür. Uç cihazların kısıtlı bellek kaynakları ise eğitim sonrası "
        "model sıkıştırmayı gerektirir. Bu çalışmada (FedHAR-Q) federatif öğrenme, kişi düzeyinde değil örnek/pencere "
        "düzeyinde koruma sağlayan diferansiyel gizlilikli stokastik gradyan inişi (DP-SGD) ve statik 8-bit eğitim sonrası "
        "kuantizasyonun (INT8 PTQ) doğruluk ile uç cihaz kaynak tüketimi üzerindeki ortak etkisi incelenmiştir. Araştırma üç "
        "soruya yanıt aramaktadır: (RQ1) Poisson alt-örneklemeli DP-SGD altında 17 istemcinin bireysel gizlilik bütçeleri "
        "ve yakınsama davranışı nasıldır? (RQ2) Gizli eğitim verisine yeniden erişmeyen ayrık vekil kalibrasyonuyla "
        "(val_proxy) uygulanan INT8 PTQ gürültülü modellerde yıkıcı hata birikimi yaratır mı? (RQ3) DP gürültüsü dinamik "
        "ve statik aktiviteleri nasıl ayırır ve INT8 dönüşümü boyut, bellek ve gecikmeyi nasıl etkiler?",
    )

    # 2. Literatür Özeti (42 kaynak)
    add_h(doc, "2. İlgili Çalışmalar ve Araştırma Boşluğu (42 Kaynaklık Tarama)")
    add_p(
        doc,
        "Güncellenen literatür taraması beş tematik grupta toplam 42 CrossRef-doğrulamalı kaynağı kapsamaktadır; bunların "
        "32'si (%76,2) son beş yılda (2022–2026) yayımlanmıştır. Tablo 1 bu beş grubun temel odağını ve çalışmamızın "
        "kapattığı deneysel boşluğu özetlemektedir.",
    )
    add_tbl(
        doc,
        "Tablo 1: Genişletilmiş 42 kaynaklık literatürün beş tematik grubu",
        ["Literatür Grubu", "Ref. Aralığı", "Odak ve Temel Sınırlılık"],
        [
            ["Merkezi HAR ve TinyML", "[1]–[5]", "UCI HAR [1], CWT+2D-CNN [2], TCN-GRU [3] ve TinyML derlemeleri [4], [5]; FL, DP ve INT8 ortak incelemesi yok."],
            ["Federatif HAR (FL-HAR)", "[6]–[17]", "FedAvg [7], Flower [10], PEN [9], S-LSTM [11], 2DFL [12], SOM [13], FedDist [14], FedCHAR [15], DivAR [16], SS-FedCLAR [17]; çoğunlukla DP+PTQ yok."],
            ["Derin ve FL Diferansiyel Gizlilik", "[18]–[26]", "DP-SGD [18], RDP [19], DP-FedAvg [20], Opacus [21], HE/DP taramaları [22]–[25], DWFL [26]; sensör tabanlı INT8 çıkarım yok."],
            ["INT8 Kuantizasyon ve TinyML HAR", "[27]–[34]", "Afin INT8 [27], PTQ/QAT ilkeleri [28], [29], MCU/QAT/KAN/damıtma HAR [30]–[34]; tamamı DP gürültüsü olmadan eğitilmiş."],
            ["FL'de DP + Kuantizasyon", "[35]–[42]", "RQM [35], I-MVU [36], dithering [37], RDP [38], uyarlanabilir niceleme [39]–[42]; eğitim gradyanına odaklanır, statik PTQ kalibrasyonu yok."],
            ["FedHAR-Q (Bu Çalışma)", "v3 (42 ref.)", "17 istemcili Poisson RDP, ayrık val_proxy INT8 PTQ (Δε=0), 35 ana + 20 kontrol koşusu ve 6×6 blok analizi."],
        ],
        [4.0, 2.3, 10.7],
        fsize=7.8,
    )

    # 3. Yöntem ve Deneysel Kurulum
    add_h(doc, "3. Yöntem ve Deneysel Kurulum")
    add_p(
        doc,
        "Deneylerde 30 gönüllüden 50 Hz'de kaydedilen UCI HAR [1] veri kümesinin 9 kanallı ham eylemsizlik serileri "
        "(128 zaman adımlı, %50 örtüşmeli pencereler) kullanılmıştır. Veri sızıntısını önlemek için ayrım katılımcı düzeyinde "
        "yapılmış; 17 eğitim istemcisi (N=5.879, 281≤n_k≤408), 4 doğrulama/vekil katılımcı (N=1.473) ve kilitli 9 test "
        "katılımcısı (N=2.947) tamamen ayrık tutulmuştur. Tüm deneylerde BatchNorm yerine örnek-içi GroupNorm(8) kullanan "
        "41.286 parametreli tek bir FedHAR1DCNN mimarisi (3 evrişim bloğu + AdaptiveAvgPool1d(4) + MLP sınıflandırıcı) "
        "çalıştırılmıştır. DP etkin koşullarda Opacus 1.6.0 [21] ile gerçek Poisson alt-örneklemesi (DPDataLoader), "
        "reduction='sum' çapraz entropi kaybı ve sabit paydalı DPOptimizer (loss_reduction='mean', expected_batch_size=B_k*) "
        "kullanılmıştır; bu yapı makaledeki Denklem (5) ile birebir uyumludur ve manuel ek bölme içermez. Tüm istemcilerde "
        "δ=10⁻⁴ değeri yerel 1/n_k sınırından en az 24,5 kat küçüktür (24,5×–35,6×). Statik INT8 PTQ kalibrasyonu gizli "
        "eğitim verisine dokunmadan yalnızca 4 kişilik ayrık val_proxy kümesinde yürütülmüştür (Δε_PTQ=0).",
    )
    add_p(
        doc,
        "Tüm koşular adil FP32–INT8 karşılaştırması için GPU kapalı olarak 8 fiziksel çekirdekli Intel64 Family 6 Model 141 "
        "Stepping 1 işlemci (16 GB RAM, Python 3.13.7, PyTorch 2.12.0+cpu onednn, 8 thread, Flower 1.43.0 [10], Opacus 1.6.0) "
        "üzerinde gerçekleştirilmiştir. Model boyutu serileştirilmiş .pt state_dict dosyası, tepe çıkarım belleği model boyutu "
        "ile forward-hook ara aktivasyon baytlarının toplamı, gecikme ise batch_size=1 ayarında 50 ısınma sonrası 500 zamanlı "
        "ileri yayılımın ortalaması olarak ölçülmüştür. Ana matriste 7 koşul (E1–E7) 5 rastgele tohumla (42, 123, 999, 2024, "
        "777; 35 koşu) tekrarlanmış, ayrıca sabit lr=0,002 kontrol deneyi (10 koşu) ve eğitim verisinden bağımsız sabit "
        "normalizasyon duyarlılık deneyi (10 koşu) ile toplam 55 bağımsız koşu tamamlanmıştır.",
    )

    # 4. Deneysel Sonuçlar
    add_h(doc, "4. Deneysel Bulgular, İstatistiksel Testler ve Duyarlılık Analizi")
    add_tbl(
        doc,
        "Tablo 2: E1–E7 ana deney sonuçları (5 tohum = 35 koşu, ort. ± std)",
        ["Kod", "Mod / Gizlilik (δ=10⁻⁴)", "Hedef ε", "Maks. ε₃₀", "Temsil", "Acc (%)", "Macro-F1 (%)", "Boyut", "Bellek", "Gecikme (ms)"],
        [
            ["E1", "Merkezi, DP Yok", "∞", "—", "FP32", "93,47 ± 1,04", "93,45 ± 1,04", "167,3 KB", "327,6 KB", "0,342 ± 0,060"],
            ["E2", "FL FedAvg, DP Yok", "∞", "—", "FP32", "90,02 ± 0,78", "90,11 ± 0,81", "167,3 KB", "327,6 KB", "0,348 ± 0,059"],
            ["E3", "FL FedAvg, DP Yok", "∞", "—", "INT8", "90,04 ± 0,83", "90,13 ± 0,86", "59,8 KB", "190,0 KB", "1,488 ± 0,174"],
            ["E4", "FL + Poisson DP", "3,00", "2,9983", "FP32", "71,85 ± 4,78", "68,83 ± 7,26", "167,3 KB", "327,6 KB", "0,386 ± 0,028"],
            ["E5", "FL + Poisson DP", "3,00", "2,9983", "INT8", "71,12 ± 4,57", "67,75 ± 7,13", "59,8 KB", "190,0 KB", "1,625 ± 0,170"],
            ["E6", "FL + Poisson DP", "8,00", "7,9945", "FP32", "78,52 ± 3,46", "77,20 ± 4,76", "167,3 KB", "327,6 KB", "0,371 ± 0,024"],
            ["E7", "FL + Poisson DP", "8,00", "7,9945", "INT8", "78,26 ± 3,42", "76,90 ± 4,84", "59,8 KB", "190,0 KB", "1,591 ± 0,064"],
        ],
        [0.9, 3.6, 1.3, 1.4, 1.1, 2.0, 2.1, 1.4, 1.4, 1.8],
        fsize=7.4,
    )
    add_p(
        doc,
        "Bireysel gizlilik denetiminde 170/170 istemci-tohum kaydının tamamı hedef bütçelerin altında kalmıştır "
        "(E4/E5: 2,9912–2,9983 ≤ 3,00; E6/E7: 7,9939–7,9945 ≤ 7,995). Birleştirilmiş 6×6 karmaşıklık matrisleri "
        "(14.735 tahmin/koşul) DP gürültüsünün statik duruşları (SITTING, STANDING, LAYING) koruduğunu "
        "(E2: %85,05, E6: %85,35, E4: %85,80; LAYING: %99,76), buna karşılık dinamik blok duyarlılığını düşürdüğünü "
        "(E2: %95,61 → E6: %70,84 → E4: %56,16) göstermiştir. Bloklar arası çapraz sızma tüm koşullarda %1,5'in altında "
        "(E4: %0,84) kalmış; DP kaynaklı dinamik hatanın %97,8'i yürüyüş ve merdiven sınıflarının kendi içinde toplanmıştır. "
        "Statik INT8 dönüşümü model boyutunu 2,80× (59,80 KB) ve tepe belleği %42,0 (189,95 KB) azaltırken, GroupNorm "
        "etrafındaki DeQuantStub/QuantStub köprüleri nedeniyle mevcut masaüstü CPU ortamında tekil pencere gecikmesini "
        "~0,36 ms'den ~1,55 ms'ye (~4,3×) yükseltmiştir; yine de bu süre 1.280 ms karar aralığının yalnızca %0,12'sidir.",
    )
    add_tbl(
        doc,
        "Tablo 3: Eşleştirilmiş INT8 − FP32 farkları ve %95 güven aralıkları (n = 5 tohum, sd = 4)",
        ["Çift", "Rejim", "Test Acc Fark ± SD (pp)", "Acc %95 GA (p)", "Macro-F1 Fark ± SD (pp)", "F1 %95 GA (p)"],
        [
            ["E3 − E2", "DP Yok (∞)", "+0,014 ± 0,066", "[-0,068, +0,096] (0,659)", "+0,012 ± 0,064", "[-0,067, +0,091] (0,696)"],
            ["E5 − E4", "Sıkı DP (ε=3,0)", "−0,728 ± 0,336", "[-1,146, −0,310] (0,008)", "−1,072 ± 0,369", "[-1,530, −0,614] (0,003)"],
            ["E7 − E6", "Ilımlı DP (ε=8,0)", "−0,266 ± 0,550", "[-0,948, +0,416] (0,340)", "−0,304 ± 0,647", "[-1,108, +0,500] (0,353)"],
        ],
        [1.5, 2.7, 2.9, 3.6, 2.9, 3.4],
        fsize=7.6,
    )
    add_p(
        doc,
        "Tablo 3'te görüldüğü üzere DP yokken ve ılımlı DP'de INT8 ile FP32 arasında istatistiksel olarak anlamlı fark "
        "yoktur; sıkı DP'de (E5−E4) beş tohumda da küçük fakat anlamlı (~0,73 puan Acc, ~1,07 puan F1) bir kayıp oluşmuştur. "
        "Ek kontrol deneyleri Tablo 4'te sunulmuştur. Öğrenme oranı lr=0,002'de sabitlendiğinde doğruluk ~10–11 puan "
        "gerilemiş ancak statik–dinamik asimetrisi korunmuştur. Ayrıca train-only Z-score istatistiklerinin yalnızca 17 "
        "eğitim katılımcısından hesaplandığı (max |Δ|=0,0) doğrulandıktan sonra, eğitimden bağımsız sabit normalizasyonla "
        "(mean=0, std=1) yapılan duyarlılık analizinde E4'te −7,37 puan (p=0,0104) ve E6'da −11,36 puan (p=0,0001) düşüş "
        "gözlenmiş; çapraz sızma %0,85→%4,74 (E4) ve %1,49→%7,11 (E6) düzeyine çıkmıştır. Aktivite bazında en sert düşüş "
        "E6'da DOWNSTAIRS (%70,6→%33,5) ve UPSTAIRS (%75,5→%56,3) sınıflarındadır. Tek tohum (seed=42, C=2,0) kırpma "
        "teşhisi ham veride hem kırpma oranlarının (E4: %81,89→%86,80; E6: %69,73→%72,46) hem de ortalama gradyan "
        "normlarının daha yüksek olduğunu göstermiştir.",
    )
    add_tbl(
        doc,
        "Tablo 4: Öğrenme oranı kontrolü (lr=0,002) ve sabit normalizasyon duyarlılık analizi (FP32, 5 tohum)",
        ["Koşul", "Ayar (ε / LR / Norm.)", "Test Acc (%)", "Macro-F1 (%)", "Din. / Stat. Rec.", "Sızma", "Kırpma (s=42)"],
        [
            ["E4 (ana)", "ε=3,0 / 0,008 / Z-score", "71,85 ± 4,78", "68,83 ± 7,26", "56,2 / 85,8", "0,85%", "81,89%"],
            ["E4_LR002", "ε=3,0 / 0,002 / Z-score", "61,57 ± 1,18", "52,94 ± 2,35", "38,7 / 81,9", "1,34%", "—"],
            ["E4_FIXNORM", "ε=3,0 / 0,008 / Sabit 0-1", "64,48 ± 1,45", "61,53 ± 1,93", "42,6 / 84,0", "4,74%", "86,80%"],
            ["E6 (ana)", "ε=8,0 / 0,005 / Z-score", "78,52 ± 3,46", "77,20 ± 4,76", "70,8 / 85,4", "1,49%", "69,73%"],
            ["E6_LR002", "ε=8,0 / 0,002 / Z-score", "67,68 ± 4,72", "62,35 ± 7,35", "47,9 / 85,3", "0,67%", "—"],
            ["E6_FIXNORM", "ε=8,0 / 0,005 / Sabit 0-1", "67,16 ± 2,04", "65,13 ± 2,75", "48,6 / 83,6", "7,11%", "72,46%"],
        ],
        [2.2, 3.8, 2.2, 2.2, 2.5, 1.8, 2.3],
        fsize=7.4,
    )

    # 5. Tartışma, Sınırlılıklar ve Sonuç
    add_h(doc, "5. Tartışma, Sınırlılıklar ve Sonuç")
    add_p(
        doc,
        "Ayrı bir frekans alanı deneyi yapılmamış olmakla birlikte, statik duruşların DP gürültüsüne daha dayanıklı "
        "kalması olası bir fiziksel açıklama olarak sabit yönlü yerçekimi bileşeninin daha tutarlı gradyanlar üretmesiyle, "
        "dinamik yürüyüş sınıflarındaki karışma ise daha ince zamansal örüntülerin gürültüden daha kolay etkilenmesiyle "
        "ilişkilendirilebilir. Benzer şekilde ham verideki çapraz sızma ve doğruluk kaybı için kanal ölçeklerindeki "
        "farklılıkların DP kırpma ve gürültü mekanizmasını etkilemiş olabileceği olası bir açıklama olarak sunulmuştur. "
        "Sınırlılıklar açısından: (i) uygulanan mekanizma kişi düzeyinde (user-level) DP [20] değil, örnek/pencere düzeyinde "
        "Poisson DP-SGD garantisidir; (ii) %50 örtüşmeli kayan pencereler komşu örneklerde ortak zaman adımları "
        "barındırdığından pencere düzeyindeki koruma yorumu sınırlandırılmıştır; (iii) Z-skor istatistikleri eğitim "
        "kümesinden gürültüsüz hesaplanmıştır; (iv) LiRA MIA ampirik saldırıları ve gömülü ARM enerji (mJ) ölçümleri "
        "kapsam dışıdır. Sonuç olarak FedHAR-Q, 42 kaynaklık güncel literatür zemininde ve 55 bağımsız koşuda doğrulanmış "
        "ε≤7,995 (E7) bütçesi altında %78,26 doğruluk, 2,80× küçük model boyutu ve %42,0 düşük tepe bellek sunmuştur. "
        "Gelecek çalışmada gömülü ARM donanımında enerji ölçümü, QAT+DP ortak tasarımı ve istemci düzeyi DP ile "
        "üyelik çıkarımı testleri hedeflenmektedir. Çalışma MJCS 2025 dergi şablonuna uyarlanma aşamasındadır.",
    )

    OUT_DOCX.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUT_DOCX))
    print(f"[OK REPORT] {OUT_DOCX} ({OUT_DOCX.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
