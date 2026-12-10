r"""
Seminer Dersi Akademik Rapor Oluşturucu (`code/experiments/build_seminar_report.py`).

Biçim Kuralları:
- Dil: Doğal, özgün, kalıp yapay zeka ifadelerinden arındırılmış akademik Türkçe
- Uzunluk: 3–4 sayfa (A4, tek sütun akademik rapor düzeni)
- Ana metin: Times New Roman, 10 punto, iki yana yaslı (justified)
- Başlıklar: Times New Roman, 11 punto, Kalın (Bold)
- Görsel/Şekil: Eklenmez (yalnızca metin ve 1 adet kompakt deney özet tablosu)
- Çıktı: `docs/Seminer_Rapor.docx`
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Sequence

import docx
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt

ROOT_DIR = Path(__file__).resolve().parents[2]
OUT_DOCX = ROOT_DIR / "docs" / "Seminer_Rapor.docx"


def _set_run_font(run: docx.text.run.Run, size_pt: float = 10.0, bold: bool = False, italic: bool = False) -> None:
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


def _add_heading(doc: docx.Document, text: str, center: bool = False, space_before: float = 9.0, space_after: float = 3.5) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    _set_run_font(r, size_pt=11.0, bold=True)


def _add_body(
    doc: docx.Document,
    text: str,
    align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    space_after: float = 4.5,
    italic: bool = False,
    bold_prefix: str | None = None,
) -> None:
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    if bold_prefix:
        rp = p.add_run(bold_prefix)
        _set_run_font(rp, size_pt=10.0, bold=True, italic=italic)
    r = p.add_run(text)
    _set_run_font(r, size_pt=10.0, bold=False, italic=italic)


def _add_academic_table(doc: docx.Document, headers: Sequence[str], rows: Sequence[Sequence[str]], col_cm: Sequence[float]) -> None:
    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl_pr = tbl._tbl.tblPr

    borders_xml = f"""
    <w:tblBorders {nsdecls('w')}>
      <w:top w:val="single" w:sz="8" w:space="0" w:color="000000"/>
      <w:bottom w:val="single" w:sz="8" w:space="0" w:color="000000"/>
      <w:insideH w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/>
      <w:left w:val="none"/>
      <w:right w:val="none"/>
      <w:insideV w:val="none"/>
    </w:tblBorders>
    """
    tbl_pr.append(parse_xml(borders_xml))

    for c_idx, h_text in enumerate(headers):
        cell = tbl.cell(0, c_idx)
        cell.width = Cm(col_cm[c_idx])
        tcPr = cell._tc.get_or_add_tcPr()
        tcPr.append(
            parse_xml(
                f'<w:tcBorders {nsdecls("w")}><w:bottom w:val="single" w:sz="6" w:space="0" w:color="000000"/></w:tcBorders>'
            )
        )
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT if c_idx == 1 else WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.05
        r = p.add_run(h_text)
        _set_run_font(r, size_pt=9.5, bold=True)

    for r_idx, row_vals in enumerate(rows):
        trPr = tbl.rows[r_idx + 1]._tr.get_or_add_trPr()
        trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        for c_idx, val in enumerate(row_vals):
            cell = tbl.cell(r_idx + 1, c_idx)
            cell.width = Cm(col_cm[c_idx])
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if c_idx == 1 else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(1.5)
            p.paragraph_format.space_after = Pt(1.5)
            p.paragraph_format.line_spacing = 1.05
            r = p.add_run(val)
            _set_run_font(r, size_pt=9.5, bold=(c_idx == 0))


def build_seminar_report() -> Path:
    doc = docx.Document()

    # Sayfa ayarları (A4, 2.2 cm kenar boşlukları — temiz 3.5–4 sayfa akademik düzen)
    for sec in doc.sections:
        sec.page_width = Cm(21.0)
        sec.page_height = Cm(29.7)
        sec.top_margin = Cm(2.2)
        sec.bottom_margin = Cm(2.2)
        sec.left_margin = Cm(2.2)
        sec.right_margin = Cm(2.2)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(10)

    # Üst Rapor Başlık Künyesi
    _add_heading(
        doc,
        "SÜLEYMAN DEMİREL ÜNİVERSİTESİ — BİLGİSAYAR MÜHENDİSLİĞİ BÖLÜMÜ",
        center=True,
        space_before=0,
        space_after=2,
    )
    _add_heading(
        doc,
        "Federatif İnsan Aktivite Tanımada Diferansiyel Gizlilik ve Kuantizasyonun Birlikte Etkisi",
        center=True,
        space_before=2,
        space_after=4,
    )
    _add_body(
        doc,
        "Seminer Dersi Akademik Raporu  |  Hazırlayan: Rümeysa Gökçe  |  Danışman: [Danışman Unvanı, Adı Soyadı]",
        align=WD_ALIGN_PARAGRAPH.CENTER,
        space_after=8,
        italic=True,
    )

    # ÖZET
    _add_heading(doc, "ÖZET", space_before=4, space_after=3)
    _add_body(
        doc,
        "Akıllı telefon ve giyilebilir algılayıcılardan toplanan ivmeölçer ile jiroskop sinyalleri, günlük fiziksel hareketlerin otomatik tanınmasında yüksek başarı sağlar. Ancak ham zaman serilerinin merkezi bir sunucuda toplanması kullanıcıların yürüyüş imzasını ve yaşam alışkanlıklarını açığa çıkarırken, uç birimlerin dar bellek kapasitesi büyük modellerin cihaz üzerinde koşmasını zorlaştırır. Bu seminer raporunda, federatif öğrenme (FL), örnek düzeyi diferansiyel gizlilikli stokastik gradyan inişi (DP-SGD) ve eğitim sonrası statik sekiz bit tamsayı kuantizasyonunun (INT8 PTQ) aynı insan aktivite tanıma (HAR) hattında bir araya getirildiğinde doğruluk ve kaynak tüketimini nasıl etkilediği incelenmiştir. UCI HAR veri kümesinin dokuz kanallı ham sinyalleri üzerinde veri sızıntısını önleyen kişi bazlı bir ayrım (17 eğitim, 4 doğrulama ve 9 test katılımcısı) kurulmuş; tüm deneylerde grup normalizasyonu kullanan 41.286 parametreli ortak bir tek boyutlu evrişimli sinir ağı (1D-CNN) çalıştırılmıştır. Yedi deney koşulu ve üç rastgele tohum üzerinden yürütülen 21 bağımsız koşu sonucunda, gizliliksiz federatif model %90,02 doğrulukla merkezi üst sınıra (%93,67) yaklaşmış; Rényi diferansiyel gizliliği altında ılımlı bütçe (ε = 8,0) %81,23 doğruluk korurken sıkı bütçe (ε = 3,0) dinamik yürüyüş sınıflarındaki karışma nedeniyle %70,92 seviyesinde kalmıştır. Statik INT8 sıkıştırma ise gürültülü modellerde ek bir doğruluk kaybı doğurmamış (ε = 8,0 koşulunda %81,34), model boyutunu 2,80 kat küçültmüş ve tepe çıkarım belleğini %42,0 düşürmüştür.",
        space_after=3,
    )
    _add_body(
        doc,
        "1D-CNN, diferansiyel gizlilik, eğitim sonrası kuantizasyon, federatif öğrenme, insan aktivite tanıma, Rényi diferansiyel gizliliği, UCI HAR.",
        bold_prefix="Anahtar Kelimeler: ",
        space_after=7,
    )

    # 1. GİRİŞ
    _add_heading(doc, "1. GİRİŞ VE PROBLEM TANIMI")
    _add_body(
        doc,
        "Gündelik telefonlarda ve akıllı saatlerde standart hale gelen üç eksenli ivmeölçer ile jiroskop birimleri, bireylerin fiziksel hareketlerini kesintisiz biçimde sayısal zaman serilerine dönüştürür. Bu sinyallerden hareket sınıfı tahmin eden insan aktivite tanıma (HAR) sistemleri; yaşlı bireylerde düşme tespiti, fizik tedavi takibi ve kronik hastalık izleme gibi sağlık bilişimi alanlarında doğrudan karşılık bulmuştur [1]–[3]. Klasik makine öğrenmesi döneminde sinyal pencerelerinden yüzlerce istatistiksel ve spektral öznitelik elle çıkarılırken [1], güncel evrişimli ve tekrarlayan derin ağlar doğrudan ham sensör kanallarından zamansal örüntü öğrenebilmektedir [2], [3]. Ne var ki literatürdeki yüksek doğruluklu modellerin büyük bölümü, bütün kullanıcılara ait ham hareket kayıtlarının tek bir veri merkezinde toplandığı varsayımına dayanır. Sürekli akan eylemsizlik verisi yalnızca kişinin yürüdüğünü veya oturduğunu söylemekle kalmaz; adım temposundan vücut duruşuna ve günlük rutine kadar pek çok kişisel izi barındırır. Bu nedenle ham sensör akışlarını uzak bir sunucuya taşımak ciddi mahremiyet riskleri üretir [4].",
    )
    _add_body(
        doc,
        "Federatif öğrenme (FL), ham kayıtları kullanıcı cihazında bırakıp yalnızca yerel olarak eğitilen ağ ağırlıklarını merkezi sunucuda ortalayarak (FedAvg) bu soruna pratik bir çerçeve sunar [5]–[8]. Yine de ham verinin telefondan çıkmaması tam bir gizlilik garantisi anlamına gelmez. Sunucuya iletilen ağırlık farkları korumasız bırakıldığında, gradyan tersine çevirme veya üyelik çıkarımı saldırılarıyla eğitim örneklerine ilişkin bilgi sızdırılabildiği gösterilmiştir [11], [13]. Söz konusu sızıntıyı matematiksel bir üst sınır altına almanın yerleşik yolu, yerel eğitim adımlarında her örneğin gradyan normunu kırpıp üzerine kalibre edilmiş Gauss gürültüsü ekleyen diferansiyel gizlilikli stokastik gradyan inişi (DP-SGD) ve biriken gizlilik kaybını izleyen Rényi diferansiyel gizliliğidir (RDP) [9], [10], [12]. Problemin ikinci yüzü ise uç donanım kısıtlarıdır. Giyilebilir düğümler ve mobil işlemciler dar bellek bütçeleriyle çalıştığından, 32-bit kayan noktalı (FP32) ağların eğitim sonrası statik kuantizasyon (PTQ) yardımıyla 8-bit tamsayı (INT8) uzayına sıkıştırılması gerekir [14]–[16]. Bu seminer çalışması, yeni bir optimizasyon kuralı önermek yerine FL, örnek düzeyi DP-SGD ve statik INT8 kuantizasyon bir araya geldiğinde tanıma başarımının, aktivite sınıflarının ve cihaz kaynak tüketiminin nasıl davrandığını kontrollü deneylerle ortaya koymayı amaçlar.",
    )

    # 2. LİTERATÜR ÖZETİ
    _add_heading(doc, "2. İLGİLİ ÇALIŞMALAR VE LİTERATÜRDEKİ BOŞLUK")
    _add_body(
        doc,
        "Sensör tabanlı HAR alanında Anguita vd. [1] tarafından oluşturulan 30 katılımcılı UCI HAR veri kümesi temel kıyaslama noktasıdır. Yazarlar 50 Hz sinyallerden türettikleri 561 özniteliği çok sınıflı destek vektör makineleriyle sınıflandırarak %96,00 doğruluk raporlamıştır. Sonraki yıllarda Sarkar vd. [2] sürekli dalgacık dönüşümü imgeleri ve genetik algoritma seçimiyle %99,45 doğruluğa çıkarken, Raja Sekaran vd. [3] doğrudan dokuz ham kanal üzerinde çalışan ~183 bin parametreli hibrit TCN-GRU ağıyla %97,25 başarı elde etmiştir. Ancak bu merkezi mimariler hem veriyi tek sunucuda toplar hem de uç cihazda yerel eğitim için ağır kalır [4]. Dağıtık tarafta McMahan vd. [5] tarafından tanımlanan FedAvg algoritması iletişim turlarını azaltarak federatif eğitimin temelini atmış; Albogamy [7] ise ağırlıklı FedAvg ile eğitilen 1D-CNN ve LSTM-GRU tabanlı modeliyle UCI HAR üzerinde %95,60 doğruluğa ulaşmıştır. Buna karşın mevcut federatif HAR çalışmalarında gizlilik yalnızca verinin cihazda tutulmasıyla sınırlı bırakılmış, matematiksel DP garantisi ile INT8 çıkarım sıkıştırması aynı deney hattına dahil edilmemiştir.",
    )
    _add_body(
        doc,
        "Derin ağlarda diferansiyel gizlilik Abadi vd. [9] tarafından geliştirilen DP-SGD ve Mironov [10] tarafından formüle edilen RDP muhasebesiyle pratikleşmiş; Yousefpour vd. [12] Opacus kütüphanesiyle PyTorch üzerinde vektörize örnek bazlı gradyan hesabını standartlaştırmıştır. Diğer yanda Jacob vd. [14], Nagel vd. [15] ve Gholami vd. [16] afin ölçekleme tabanlı INT8 statik kuantizasyonun gürültüsüz merkezi ağlarda dört kata yakın boyut küçülmesi sağladığını göstermiştir. Son dönemde DP ile kuantizasyonu federatif öğrenmede birleştiren kuramsal çalışmalar [17]–[20] ise görüntü veri kümeleri üzerinde eğitim sırasındaki haberleşme gradyanlarını sıkıştırmaya odaklanmıştır. Kairouz vd. [6] tarafından açık problem olarak işaret edildiği üzere, DP-SGD'nin ağırlıklarda bıraktığı sürekli Gauss gürültüsü ile uç cihaz çıkarımı için uygulanan ayrık INT8 yuvarlama hatasının giyilebilir sensör serilerinde yıkıcı bir hata birikimi yaratıp yaratmadığı deneysel olarak incelenmemiştir.",
    )

    # 3. MATERYAL VE YÖNTEM
    _add_heading(doc, "3. MATERYAL VE YÖNTEM")
    _add_heading(doc, "3.1. Veri Kümesi ve Sıfır Sızıntılı Kişi Bazlı Ön İşleme", space_before=5, space_after=2.5)
    _add_body(
        doc,
        "Çalışmada bel kemerine sabitlenmiş akıllı telefonla 50 Hz hızında kaydedilen UCI HAR veri kümesinin [1] dokuz kanallı ham eylemsizlik sinyalleri (üç eksenli gövde ivmesi, açısal hız ve toplam ivme) kullanılmıştır. Altı günlük hareket sınıfını (düz yürüme, merdiven çıkma, merdiven inme, oturma, ayakta durma ve uzanma) kapsayan sinyaller %50 örtüşmeli 2,56 saniyelik (9 × 128 boyutlu) pencerelere ayrılmıştır. Örtüşen komşu pencerelerin rastgele bölünmesi aynı kişinin yürüyüş imzasını hem eğitim hem test kümesine taşıyarak yapay doğruluk artışına (veri sızıntısına) yol açar. Bunu kesin biçimde engellemek için ayrım kişi düzeyinde yapılmıştır: Orijinal test kümesindeki 9 katılımcı (2.947 pencere) hiçbir eğitim veya kalibrasyon adımına sokulmadan sabit tutulmuş; kalan 21 katılımcı ise 17 eğitim kişisi (5.879 pencere) ve 4 doğrulama kişisi (1.473 pencere) olarak ikiye bölünmüştür. Kanal bazlı Z-skor normalizasyonunun ortalama ve standart sapmaları yalnızca 17 eğitim kişisinden hesaplanmış; federatif kurguda bu 17 kişinin her biri doğal kullanıcı heterojenliğine (Non-IID) sahip bağımsız bir istemci (281 ile 408 arası yerel pencere) olarak modellenmiştir.",
    )

    _add_heading(doc, "3.2. Ortak 1D-CNN Mimarisi, Federatif DP-SGD ve Statik INT8 Kuantizasyon", space_before=5, space_after=2.5)
    _add_body(
        doc,
        "Tüm deney koşullarında adil kıyaslama yapabilmek amacıyla 41.286 eğitilebilir parametreye sahip tek bir hafif 1D-CNN mimarisi (FedHAR1DCNN: üç evrişim bloğu 9→32→64→64, dört bölgeli uyarlamalı ortalama havuzlama ve 256→64→6 tam bağlantılı sınıflandırıcı) tasarlanmıştır. Standart yığın normalizasyonu (BatchNorm) aynı yığındaki örneklerin istatistiklerini karıştırıp tekil örnek gradyan hesabını bozduğu için [12], tüm evrişim bloklarında kanalları 8 gruba ayıran örnek-içi grup normalizasyonu (GroupNorm) kullanılmıştır. Kompakt parametre boyutu DP gürültüsünün toplam normunu sınırlarken, son evrişim bloğundaki dört bölgeli havuzlama yürüyüş ile merdiven hareketleri arasındaki adım fazını korur.",
    )
    _add_body(
        doc,
        "Federatif eğitim Flower [8] üzerinde K = 17 istemcinin tam katılımıyla R = 30 iletişim turu ve tur başına E = 2 yerel epoch üzerinden FedAvg ile yürütülmüştür. Gizlilik etkin koşullarda Opacus [12] kullanılarak her yerel pencerenin gradyanı C = 2,0 norm eşiğinde kırpılmış ve üzerine Gauss gürültüsü eklenmiştir. Buradaki koruma kapsamı, az sayıda katılımcı (17 istemci) içeren sensör kümelerinde modeli tamamen susturan istemci düzeyi DP [11] değil, her istemcinin yerel pencerelerini koruyan örnek düzeyi DP-SGD garantisidir. Biriken gizlilik bütçesi δ = 10⁻⁴ (< 1/5.879) altında kalıcı RDPAccountant ile izlenmiş; 30. tur sonunda sıkı gizlilik hedefi ε₁ = 3,0 için σ = 4,3911 ve ılımlı hedef ε₂ = 8,0 için σ = 2,0334 gürültü çarpanları kalibre edilmiştir. Eğitim sonunda doğrulama kümesinde en yüksek Macro-F1 skorunu veren FP32 küresel modeller, PyTorch (onednn) üzerinde kanal bazlı simetrik ağırlık (qint8) ve yalnızca eğitim verisinden 1.280 pencereyle kalibre edilen asimetrik aktivasyon (quint8) şemasıyla statik INT8 formatına dönüştürülmüştür. Diferansiyel gizliliğin son işleme bağışıklığı [10], [20] gereği bu deterministik sıkıştırma ek hiçbir gizlilik bütçesi harcamaz.",
    )

    # 4. DENEYSEL BULGULAR VE TARTIŞMA
    _add_heading(doc, "4. DENEYSEL BULGULAR VE TARTIŞMA")
    _add_body(
        doc,
        "Merkezi eğitim, federatif öğrenme, gizlilik düzeyi ve INT8 sıkıştırmanın etkilerini birbirinden ayırmak üzere yedi deney koşulu (E1–E7) oluşturulmuş; tüm koşullar aynı CPU ortamında üç farklı rastgele tohumla ({42, 123, 999}, toplam 21 bağımsız koşu) tekrarlanarak 9 kişilik test kümesi üzerindeki ortalama ve standart sapma değerleri Tablo 1'de özetlenmiştir.",
        space_after=4,
    )

    _add_body(
        doc,
        "Tablo 1. UCI HAR 9 Kişilik Test Kümesi Üzerinde E1–E7 Koşullarının Başarım ve Kaynak Sonuçları (3 Tohum Ort. ± Std)",
        align=WD_ALIGN_PARAGRAPH.CENTER,
        space_after=2.5,
        italic=True,
    )
    _add_academic_table(
        doc,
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
        col_cm=[1.0, 4.1, 1.45, 1.0, 1.2, 2.05, 2.05, 1.4, 1.4, 1.95],
    )

    _add_body(
        doc,
        "Tablo 1 incelendiğinde, ham sensör verisini merkezileştirmeden 17 istemci üzerinde eğitilen gizliliksiz federatif modelin (E2: %90,02 doğruluk, 30 turda toplam 160,64 MB iletişim trafiği) merkezi referans modele (E1: %93,67) oldukça yakın ve düşük varyanslı bir sonuç ürettiği görülür. Sınıf bazlı F1 analizleri, 3,65 puanlık bu farkın dinamik yürüyüş sınıflarından değil (düz yürümede E1 %97,83 iken E2 %97,97), katılımcıların bel kemeri eğim açısı farklılıklarına duyarlı olan oturma (%85,21 → %77,42) ve ayakta durma (%89,00 → %80,63) duruşlarından kaynaklandığını doğrulamıştır. Yerel eğitime DP-SGD eklendiğinde ise gizlilik gürültüsünün biyomekanik hareket sınıflarını frekans yapısına göre seçici biçimde etkilediği saptanmıştır. Düşük frekanslı sabit yerçekimi vektörüne dayanan uzanma (~%97,6–98,5), ayakta durma (~%80,4) ve oturma (~%72,9) sınıfları en sıkı gizlilik bütçesinde (E4, ε = 3,00) bile yüksek kararlılığını korurken; yüksek frekanslı ince adım darbelerine bağlı düz yürüme, merdiven çıkma ve merdiven inme sınıfları gürültü varyansının 4,67 kat arttığı sıkı rejimde %48–60 F1 bandına gerilemiş, ılımlı gizlilik bütçesinde (E6, ε = 7,99) ise yeniden %72–82 bandına toparlanmıştır.",
        space_after=4.5,
    )
    _add_body(
        doc,
        "Çalışmanın en kritik bulgusu FP32 modellerin statik INT8 uzayına aktarılmasıyla elde edilmiştir. Sürekli Gauss gradyan gürültüsü ile 8-bit tamsayı yuvarlama hatasının üst üste binerek modeli bozabileceği yönündeki kuramsal endişenin aksine, INT8 dönüşümü tüm gizlilik rejimlerinde ±%0,55 bandı içinde kalmıştır (E2→E3: -0,05 puan; E4→E5: -0,51 puan). Hatta ılımlı gizlilik rejiminde (E6→E7, ε = 8,0) INT8 kuantizasyon ortalama doğruluğu %81,23'ten %81,34'e yükseltmiş ve tohumlar arası standart sapmayı ±3,22'den ±2,99'a daraltmıştır. Kanal bazlı simetrik 8-bit ızgaraya yuvarlama işlemi, DP-SGD'nin son turlarda ağırlıklar üzerinde bıraktığı küçük genlikli rastgele titreşimleri sönümleyerek hafif bir düzenlileştirici filtre görevi görmektedir. Kaynak tüketimi tarafında INT8 modeller tüm koşullarda disk boyutunu 167,29 KB'dan 59,78 KB'a indirerek 2,80 kat sıkıştırma (kalan ~19 KB FP32 GroupNorm parametreleri ve ölçek meta verisidir) ve tepe çıkarım belleğinde %42,0 tasarruf (327,64 KB → 189,95 KB) sağlamıştır. Öte yandan DP uyumluluğu için kullanılan GroupNorm katmanları BatchNorm gibi evrişim ağırlıklarının içine matematiksel olarak katlanamadığından, her evrişim bloğundaki tamsayı–kayan nokta geçiş köprüsü tekil pencere CPU gecikmesini ~0,30 ms'den ~1,32 ms'ye taşımıştır. Bununla birlikte %50 örtüşmeli gerçek zamanlı bir HAR akışında ardışık iki karar arası süre 1.280 ms olduğu için 1,32 ms'lik gecikme zaman bütçesinin yalnızca %0,1'ini tüketmekte ve gerçek zamanlı çalışmayı hiç kısıtlamamaktadır.",
    )

    # 5. SONUÇ VE ÖNERİLER
    _add_heading(doc, "5. SONUÇ, SINIRLILIKLAR VE GELECEK ÇALIŞMALAR")
    _add_body(
        doc,
        "Yürütülen kontrollü deneyler, giyilebilir sensör tabanlı federatif aktivite tanımada ılımlı diferansiyel gizlilik (ε = 8,0, δ = 10⁻⁴) ile eğitim sonrası statik INT8 kuantizasyonun birbirini bozmadan tamamlayabildiğini; E7 konfigürasyonunun hiçbir ek gizlilik bütçesi harcamadan %81,34 doğruluk, 59,78 KB model boyutu ve %42 daha düşük tepe bellekle pratik bir uç cihaz çalışma noktası sunduğunu göstermiştir. Sonuçlar yorumlanırken çalışmanın üç kapsam sınırı dikkate alınmalıdır: Uygulanan mekanizma tüm kullanıcının varlığını gizleyen istemci düzeyi DP değil bireysel pencereleri koruyan örnek düzeyi DP-SGD'dir; raporlanan (ε, δ) değerleri kuramsal üst sınırlar olup ampirik üyelik çıkarımı saldırıları koşulmamıştır; ayrıca tüm hız karşılaştırmaları adil ölçüm için CPU üzerinde yapıldığından fiziksel batarya veya enerji (mJ) iddiasında bulunulmamıştır. Gelecek çalışmalarda eğitilen INT8 modellerin gömülü ARM işlemcilere aktarılarak fiziksel güç ölçümü yapılması, sıkı gizlilikteki (ε ≤ 3,0) kaybı azaltmak üzere kuantizasyon farkındalıklı eğitim (QAT) ile DP-SGD'nin birlikte tasarlanması ve daha geniş katılımcılı veri kümelerinde istemci düzeyi DP ile saldırı dayanıklılığının incelenmesi planlanmaktadır.",
    )

    # KAYNAKLAR
    _add_heading(doc, "KAYNAKLAR", space_before=8, space_after=3)
    refs = [
        "[1] D. Anguita, A. Ghio, L. Oneto, X. Parra ve J. L. Reyes-Ortiz, \"A public domain dataset for human activity recognition using smartphones,\" Proc. ESANN, Bruges, Belçika, 2013, s. 437–442.",
        "[2] A. Sarkar, S. K. S. Hossain ve R. Sarkar, \"Human activity recognition from sensor data using spatial attention-aided CNN with genetic algorithm,\" Neural Comput. Appl., c. 35, no. 7, s. 5165–5191, 2023.",
        "[3] S. Raja Sekaran, Y. H. Pang, L. Z. You ve O. S. Yin, \"A hybrid TCN-GRU model for classifying human activities using smartphone inertial signals,\" PLOS ONE, c. 19, no. 8, e0304655, 2024.",
        "[4] O. Aouedi, A. Sacco, L. U. Khan, D. C. Nguyen ve M. Guizani, \"Federated learning for human activity recognition: Overview, advances, and challenges,\" IEEE Open J. Commun. Soc., c. 5, s. 7341–7367, 2024.",
        "[5] H. B. McMahan, E. Moore, D. Ramage, S. Hampson ve B. Agüera y Arcas, \"Communication-efficient learning of deep networks from decentralized data,\" Proc. AISTATS, c. 54, 2017, s. 1273–1282.",
        "[6] P. Kairouz vd., \"Advances and open problems in federated learning,\" Found. Trends Mach. Learn., c. 14, no. 1–2, s. 1–210, 2021.",
        "[7] F. R. Albogamy, \"Federated learning for IoMT-enhanced human activity recognition with hybrid LSTM-GRU networks,\" Sensors, c. 25, no. 3, 907, 2025.",
        "[8] D. J. Beutel vd., \"Flower: A friendly federated learning research framework,\" arXiv:2007.14390, 2020.",
        "[9] M. Abadi vd., \"Deep learning with differential privacy,\" Proc. ACM SIGSAC CCS, Viyana, Avusturya, 2016, s. 308–318.",
        "[10] I. Mironov, \"Rényi differential privacy,\" Proc. IEEE 30th Comput. Secur. Found. Symp. (CSF), 2017, s. 263–275.",
        "[11] H. B. McMahan, D. Ramage, K. Talwar ve L. Zhang, \"Learning differentially private recurrent language models,\" Proc. ICLR, 2018, s. 1–14.",
        "[12] A. Yousefpour vd., \"Opacus: User-friendly differential privacy library in PyTorch,\" Proc. NeurIPS Workshop PriML, arXiv:2109.12298, 2021.",
        "[13] S. Saha, A. Hota, A. K. Chattopadhyay, A. Nag ve S. Nandi, \"A multifaceted survey on privacy preservation of federated learning,\" Artif. Intell. Rev., c. 57, no. 7, 184, 2024.",
        "[14] B. Jacob vd., \"Quantization and training of neural networks for efficient integer-arithmetic-only inference,\" Proc. IEEE/CVF CVPR, 2018, s. 2704–2713.",
        "[15] M. Nagel, M. Fournarakis, R. A. Amjad, Y. Bondarenko, M. van Baalen ve T. Blankevoort, \"A white paper on neural network quantization,\" arXiv:2106.08295, 2021.",
        "[16] A. Gholami, S. Kim, Z. Dong, Z. Yao, M. W. Mahoney ve K. Keutzer, \"A survey of quantization methods for efficient neural network inference,\" Low-Power Computer Vision, CRC Press, 2022, s. 291–326.",
        "[17] Y. Youn, Z. Hu, J. Ziani ve J. Abernethy, \"Randomized quantization is all you need for differential privacy in federated learning,\" arXiv:2306.11913, 2023.",
        "[18] C. Guo, K. Chaudhuri, P. Stock ve M. Rabbat, \"Privacy-aware compression for federated learning through numerical mechanism design,\" Proc. ICML, c. 202, 2023, s. 12086–12105.",
        "[19] B. Hasırcıoğlu ve D. Gündüz, \"Communication efficient private federated learning using dithering,\" Proc. IEEE ICASSP, Seul, 2024, s. 7575–7579.",
        "[20] T. Kang, L. Liu, H. He, J. Zhang, S. H. Song ve K. B. Letaief, \"The effect of quantization in federated learning: A Rényi differential privacy perspective,\" Proc. IEEE MeditCom, Madrid, 2024, s. 233–238.",
    ]
    for ref_line in refs:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Cm(0.65)
        p.paragraph_format.first_line_indent = Cm(-0.65)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(1.8)
        p.paragraph_format.line_spacing = 1.08
        r = p.add_run(ref_line)
        _set_run_font(r, size_pt=10.0)

    OUT_DOCX.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUT_DOCX))
    return OUT_DOCX


if __name__ == "__main__":
    p = build_seminar_report()
    print(f"[OK] Seminer Raporu Oluşturuldu: {p}")
