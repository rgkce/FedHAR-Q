r"""
Seminer Dersi Araştırma Odaklı Akademik Rapor Oluşturucu — v2
(`v2/code/experiments/build_seminar_report_v2.py`).

Özellikler ve Biçim Kuralları:
- Kök `docs/Seminer_Rapor.docx` (v1) dosyasına dokunmaz; yeni raporu `v2/docs/Seminer_Rapor_v2.docx` olarak üretir.
- Dil: Doğal, özgün, kalıp yapay zeka ifadelerinden arındırılmış akademik Türkçe.
- Biçim: A4 tek sütun akademik rapor; ana metin Times New Roman 10 punto (iki yana yaslı),
  başlıklar Times New Roman 11 punto Kalın (Bold), görsel/şekil içermez (2 adet kompakt akademik tablo içerir).
- İçerik Odağı: Seminer dersinin doğasına uygun biçimde **Kapsamlı Literatür Araştırması, Eleştirel Kuramsal
  Sentez ve Araştırma Boşluğu (20 akademik kaynak, 5 tematik eksen)** derinlemesine işlenmiş; v2 metodolojik
  iyileştirmeleri (saf post-processing `val_proxy` INT8 kalibrasyonu, 17 istemci Poisson RDP doğrulaması,
  5 tohumlu 35 koşu ve dinamik–statik karmaşıklık analizi) araştırma çerçevesine entegre edilmiştir.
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
OUT_DOCX = V2_ROOT / "docs" / "Seminer_Rapor_v2.docx"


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
    space_before: float = 6.5,
    space_after: float = 2.2,
) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.07
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    _set_run_font(r, size_pt=11.0, bold=True)


def _add_body(
    doc: docx.Document,
    text: str,
    align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    space_after: float = 3.2,
    italic: bool = False,
    bold_prefix: str | None = None,
) -> None:
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.07
    if bold_prefix:
        rp = p.add_run(bold_prefix)
        _set_run_font(rp, size_pt=10.0, bold=True, italic=italic)
    r = p.add_run(text)
    _set_run_font(r, size_pt=10.0, bold=False, italic=italic)


def _add_academic_table(
    doc: docx.Document,
    headers: Sequence[str],
    rows: Sequence[Sequence[str]],
    col_cm: Sequence[float],
    left_align_cols: Sequence[int] = (1,),
) -> None:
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
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT if c_idx in left_align_cols else WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(1.8)
        p.paragraph_format.space_after = Pt(1.8)
        p.paragraph_format.line_spacing = 1.03
        r = p.add_run(h_text)
        _set_run_font(r, size_pt=9.0, bold=True)

    for r_idx, row_vals in enumerate(rows):
        trPr = tbl.rows[r_idx + 1]._tr.get_or_add_trPr()
        trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        for c_idx, val in enumerate(row_vals):
            cell = tbl.cell(r_idx + 1, c_idx)
            cell.width = Cm(col_cm[c_idx])
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if c_idx in left_align_cols else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(1.3)
            p.paragraph_format.space_after = Pt(1.3)
            p.paragraph_format.line_spacing = 1.03
            r = p.add_run(val)
            _set_run_font(r, size_pt=9.0, bold=(c_idx == 0))


def build_seminar_report_v2() -> Path:
    doc = docx.Document()

    for sec in doc.sections:
        sec.page_width = Cm(21.0)
        sec.page_height = Cm(29.7)
        sec.top_margin = Cm(1.85)
        sec.bottom_margin = Cm(1.85)
        sec.left_margin = Cm(1.95)
        sec.right_margin = Cm(1.95)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(10)

    # Üst Başlık Künyesi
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
        space_after=3,
    )
    _add_body(
        doc,
        "Seminer Dersi Akademik Araştırma Raporu  |  Hazırlayan: Rümeysa Gökçe  |  Danışman: [Danışman Unvanı, Adı Soyadı]",
        align=WD_ALIGN_PARAGRAPH.CENTER,
        space_after=7,
        italic=True,
    )

    # ÖZET
    _add_heading(doc, "ÖZET", space_before=3, space_after=2.5)
    _add_body(
        doc,
        "Akıllı telefon ve giyilebilir algılayıcılardan toplanan üç eksenli ivmeölçer ile jiroskop sinyalleri, günlük fiziksel aktivitelerin otomatik sınıflandırılmasında yaygın biçimde kullanılmaktadır. Bununla birlikte ham hareket serilerinin merkezi sunuculara aktarılması kullanıcıların biyometrik yürüyüş imzasını ve yaşam alışkanlıklarını açığa çıkarırken, uç cihazların kısıtlı bellek bütçeleri büyük kayan noktalı ağların yerel olarak çalıştırılmasını güçleştirir. Bu seminer araştırmasında; sensör tabanlı insan aktivite tanıma (HAR), federatif öğrenme (FL), diferansiyel gizlilikli stokastik gradyan inişi (DP-SGD) ve eğitim sonrası statik sekiz bit tamsayı kuantizasyonu (INT8 PTQ) literatürleri beş tematik eksende incelenmiş ve tespit edilen araştırma boşluğu kontrollü deneylerle değerlendirilmiştir. UCI HAR veri kümesinin dokuz kanallı ham sinyalleri üzerinde veri sızıntısını önleyen kişi bazlı ayrım (17 eğitim, 4 doğrulama/vekil ve 9 test katılımcısı) uygulanmış; grup normalizasyonu kullanan 41.286 parametreli ortak bir tek boyutlu evrişimli sinir ağı (1D-CNN) tasarlanmıştır. Gerçek Poisson alt-örneklemesi altında 17 istemcinin tamamında bireysel Rényi diferansiyel gizlilik bütçeleri doğrulanmış ve INT8 aktivasyon kalibrasyonu gizli eğitim verisine yeniden erişmeyen ayrık vekil küme üzerinde yürütülerek tam son işleme bağışıklığı (Δε = 0) korunmuştur. Yedi deney koşulu ve beş rastgele tohum (35 koşu) sonucunda gizliliksiz federatif model %90,02 doğrulukla merkezi üst sınıra (%93,47) yaklaşmış; karmaşıklık matrisleri DP gürültüsünün statik duruşları hiç bozmazken (%85,80 doğru tanıma) dinamik hataların %97,8'ini yürüyüş ve merdiven sınıflarının kendi içine hapsettiğini, INT8 sıkıştırmanın ise yıkıcı kayıp doğurmadan boyutu 2,80 kat küçülttüğünü göstermiştir.",
        space_after=2.5,
    )
    _add_body(
        doc,
        "1D-CNN, diferansiyel gizlilik, eğitim sonrası kuantizasyon, federatif öğrenme, insan aktivite tanıma, Rényi diferansiyel gizliliği, UCI HAR.",
        bold_prefix="Anahtar Kelimeler: ",
        space_after=6,
    )

    # 1. GİRİŞ
    _add_heading(doc, "1. GİRİŞ, ARAŞTIRMA MOTİVASYONU VE PROBLEM TANIMI")
    _add_body(
        doc,
        "Akıllı telefonlarda ve giyilebilir uç birimlerde yerleşik bulunan mikro-elektromekanik (MEMS) ivmeölçer ve jiroskop sensörleri, insan hareketlerini yüksek zamansal çözünürlükle sayısal zaman serilerine dönüştürür. Bu çok kanallı eylemsizlik akışlarından anlamlı hareket etiketleri üreten insan aktivite tanıma (HAR) araştırmaları; yaşlı bireylerde düşme tespiti, nörolojik rehabilitasyon takibi ve uzaktan sağlık izleme sistemlerinin temel yapı taşı haline gelmiştir [1]–[3]. Ne var ki literatürde yüksek doğruluk raporlayan derin öğrenme yaklaşımlarının büyük çoğunluğu, tüm kullanıcılara ait ham sensör kayıtlarının merkezi bir bulut sunucusunda toplandığını varsayar. Sürekli kaydedilen ivme ve açısal hız izleri yalnızca aktivite sınıfını değil; adım simetrisini, vücut eğimini ve günlük davranış saatlerini de barındırdığından ham sinyallerin merkezileştirilmesi ciddi mahremiyet ihlallerine kapı aralar [4].",
    )
    _add_body(
        doc,
        "Bu mahremiyet açmazını aşmak üzere geliştirilen federatif öğrenme (FL), ham veriyi kullanıcı cihazında tutup yalnızca yerel ağırlık güncellemelerini merkezi sunucuda birleştirir (FedAvg) [5]–[8]. Ancak paylaşılan ağırlık farklarının dahi gradyan tersine çevirme veya üyelik çıkarımı saldırılarıyla eğitim örneklerini sızdırabildiği kanıtlanmıştır [11], [13]. Matematiksel olarak kanıtlanabilir koruma sağlamak için yerel eğitimde her örneğin gradyanını kırpıp kalibre Gauss gürültüsü ekleyen DP-SGD ve biriken kaybı izleyen Rényi diferansiyel gizliliği (RDP) kullanılır [9], [10], [12]. Sorunun donanım boyutunda ise giyilebilir düğümlerin dar RAM ve Flash kapasiteleri yer alır; 32-bit kayan noktalı (FP32) ağların uç cihazda gerçek zamanlı koşabilmesi için eğitim sonrası statik kuantizasyonla (PTQ) 8-bit tamsayı (INT8) formatına indirgenmesi gerekir [14]–[16]. Bu seminer raporunun temel amacı, güncel literatürdeki bu üç araştırma damarını eleştirel biçimde sentezlemek ve sürekli DP-SGD gürültüsü ile ayrık INT8 nicemlemesinin sensör zaman serilerinde nasıl etkileştiğini üç araştırma sorusu (RQ1: DP bütçesinin dinamik/statik hareketlere etkisi, RQ2: gizlilik-korumalı INT8 kalibrasyonu ve hata birikimi, RQ3: uç cihaz bellek–gecikme dengesi) çerçevesinde incelemektir.",
    )

    # 2. KAPSAMLI LİTERATÜR ARAŞTIRMASI (SEMİNER ODAĞI)
    _add_heading(doc, "2. KAPSAMLI LİTERATÜR ARAŞTIRMASI VE KURAMSAL SENTEZ")
    _add_heading(doc, "2.1. Sensör Tabanlı HAR Kıyaslamaları ve Merkezi Derin Ağların Evrimi", space_before=4.5, space_after=2)
    _add_body(
        doc,
        "Giyilebilir sensörlerle aktivite tanıma literatürü, Anguita vd. [1] tarafından sunulan 30 katılımcılı UCI HAR veri kümesiyle standart bir kıyaslama zemini kazanmıştır. Klasik dönemde yazarlar, 50 Hz hızındaki 2,56 saniyelik pencerelerden zaman ve frekans uzayında elle türettikleri 561 özniteliği çok sınıflı destek vektör makinelerine (MC-SVM) besleyerek %96,00 doğruluk elde etmiştir [1]. Manuel öznitelik mühendisliğinin sinyal ön işleme maliyetini aşmak üzere güncel çalışmalar uçtan uca derin mimarilere yönelmiştir: Sarkar vd. [2] ham sinyalleri sürekli dalgacık dönüşümüyle (CWT) 2B zaman-frekans imgelerine çevirip uzamsal dikkatli 2D-CNN ve genetik algoritma seçimiyle %99,45 doğruluğa ulaşırken; Raja Sekaran vd. [3] doğrudan 9 ham eylemsizlik kanalı üzerinde çalışan ~183 bin parametreli hibrit TCN-GRU ağıyla kullanıcıdan bağımsız düzende %97,25 doğruluk raporlamıştır. Ancak Aouedi vd. [4] tarafından yapılan kapsamlı taramada gösterildiği üzere, bu çalışmalar hem tüm kullanıcı verisini merkezde toplar hem de dalgacık dönüşümü veya tekrarlayan katmanların getirdiği bellek yükü nedeniyle uç cihazlarda yerel eğitime uygun değildir.",
    )

    _add_heading(doc, "2.2. Federatif Öğrenme, İstemci Heterojenliği ve Dağıtık HAR Sistemleri", space_before=4.5, space_after=2)
    _add_body(
        doc,
        "Dağıtık veri üzerinde iletişim-verimli derin öğrenmenin temelini atan McMahan vd. [5], istemcilerin yerel verileri üzerinde birden fazla epoch eğitimi yapıp sunucuda örnek sayısı ağırlıklı ortalama aldığı FedAvg algoritmasıyla iletişim turlarını 10–100 kat azaltmıştır. Kairouz vd. [6] ise federatif sistemlerin üç temel darboğazını kullanıcılar arası istatistiksel heterojenlik (Non-IID), iletişim maliyeti ve gradyan sızıntısı olarak sınıflandırmış; sürekli DP gürültüsü ile ayrık model kuantizasyonunun birleşimini çözülmemiş bir açık tasarım problemi olarak tanımlamıştır. HAR özelinde Albogamy [7], üç katmanlı 1D-CNN ve hibrit LSTM-GRU bloklarından oluşan PEN ağını sınıf ağırlıklı FedAvg ile eğiterek UCI HAR üzerinde %95,60 doğruluk elde etmiş; Beutel vd. [8] ise heterojen istemci simülasyonlarını standartlaştıran açık kaynaklı Flower çerçevesini geliştirmiştir. Ne var ki mevcut federatif HAR çalışmalarında [4], [7] mahremiyet yalnızca ham verinin cihazda kalmasıyla eş tutulmuş, paylaşılan ağırlıklara karşı resmi DP mekanizması ve INT8 çıkarım sıkıştırması entegre edilmemiştir.",
    )

    _add_heading(doc, "2.3. Diferansiyel Gizlilik, Rényi Muhasebesi ve Gizlilik Birimi Tartışması", space_before=4.5, space_after=2)
    _add_body(
        doc,
        "Derin ağların eğitim verisini ezberlemesini ve gradyan sızıntısını sınırlamak amacıyla Abadi vd. [9], her örneğin gradyanını L2 norm eşiğinde (C) kırpıp üzerine kalibre Gauss gürültüsü ekleyen DP-SGD mekanizmasını önermiştir. Ardışık turlarda biriken gizlilik bütçesinin (ε, δ) çok daha sıkı sınırlarla izlenmesi ise Mironov [10] tarafından tanımlanan Rényi diferansiyel gizliliği (RDP) ile sağlanmıştır; RDP, Poisson alt-örneklemesi altında Gauss adımlarının doğrusal bileşimine ve gizli veriye yeniden erişmeyen dönüşümler altında son işleme bağışıklığına (post-processing immunity) olanak tanır. Federatif öğrenmede kritik kuramsal ayrım koruma birimidir: McMahan vd. [11] 763 bin kullanıcılı dil modellerinde tüm kullanıcıyı tek birim gizleyen istemci düzeyi DP-FedAvg yaklaşımını gösterirken, 17–30 katılımcılı küçük giyilebilir sensör kümelerinde istemci düzeyi gürültü modeli tamamen çökerttiğinden bireysel pencereleri koruyan örnek düzeyi DP-SGD pratik standarttır. Yousefpour vd. [12] Opacus kütüphanesiyle vektörize gradyan hesabını ve BatchNorm yerine örnek-içi GroupNorm zorunluluğunu ortaya koymuş; Saha vd. [13] şifreleme tabanlı yöntemlere (HE/SMPC) kıyasla DP-SGD'nin uç cihazlar için en gerçekçi savunma olduğunu doğrulamıştır.",
    )

    _add_heading(doc, "2.4. Uç Cihaz INT8 Kuantizasyonu, DP × Nicemleme Kesişimi ve Araştırma Boşluğu", space_before=4.5, space_after=2)
    _add_body(
        doc,
        "Uç çıkarım verimliliği literatüründe Jacob vd. [14] ölçek (S) ve sıfır noktası (Z) tabanlı afin INT8 nicemlemesiyle 4 kata yakın sıkıştırma sağlamış; Nagel vd. [15] yeniden eğitimsiz statik PTQ ilkelerini (kanal bazlı simetrik ağırlık, kalibre asimetrik aktivasyon) tanımlamış; Gholami vd. [16] ise 45 nm donanımda INT8 çarpma işleminin FP32'ye göre 18,5 kat daha az enerji tükettiğini göstermiştir. Ancak bu çalışmalar [14]–[16] tamamen gürültüsüz merkezi ağları ele alır. Son dönemde FL çatısında DP ile kuantizasyonu birleştiren Youn vd. [17] (RQM, 4-bit), Guo vd. [18] (I-MVU, 1-bit), Hasırcıoğlu ve Gündüz [19] (subtractive dithering) ile Kang vd. [20] (RDP ve LiRA MIA analizi) ise Tablo 1'de sentezlendiği üzere yalnızca görüntü kümelerinde eğitim sırasındaki haberleşme gradyanlarının (uplink) sıkıştırılmasına odaklanmıştır. Rényi muhasebeli DP-SGD ile eğitilmiş federatif bir 1D-CNN HAR modelinin uç cihaza dağıtım için statik INT8 PTQ'ya tabi tutulması, aktivasyon kalibrasyonunda gizli eğitim verisinin tekrar kullanılmasının DP garantisine etkisi ve gürültünün dinamik/statik hareket sınıflarındaki karmaşıklık yapısı literatürde incelenmemiş özgün araştırma boşluğunu oluşturmaktadır.",
        space_after=3.5,
    )

    _add_body(
        doc,
        "Tablo 1. İncelenen Beş Literatür Ekseninin ve Mevcut Araştırmanın (FedHAR-Q) Karşılaştırmalı Sentezi",
        align=WD_ALIGN_PARAGRAPH.CENTER,
        space_after=2,
        italic=True,
    )
    _add_academic_table(
        doc,
        headers=["Araştırma Ekseni", "Temsilci Kaynaklar", "Veri / Uygulama", "FL", "DP Mekanizması", "Kuantizasyon Odağı"],
        rows=[
            ["1. Merkezi HAR", "Anguita [1], Sarkar [2], Sekaran [3]", "UCI HAR Sensör", "Hayır", "Hayır", "Yok (FP32)"],
            ["2. Federatif HAR & Altyapı", "Aouedi [4], McMahan [5], Albogamy [7], Flower [8]", "UCI HAR, IoMT", "Evet", "Hayır (Kavramsal [4])", "Yok (FP32)"],
            ["3. Derin Öğrenmede DP", "Kairouz [6], Abadi [9], Mironov [10], McMahan [11], Opacus [12], Saha [13]", "Görüntü, Dil", "Kısmi", "DP-SGD, RDP", "Yok (FP32)"],
            ["4. Uç Çıkarım Kuantizasyonu", "Jacob [14], Nagel [15], Gholami [16]", "ImageNet, Edge", "Hayır", "Hayır", "Statik/QAT INT8 Çıkarım"],
            ["5. DP + İletişim Sıkıştırma", "Youn [17], Guo [18], Hasırcıoğlu [19], Kang [20]", "MNIST, CIFAR-10", "Evet", "RDP, Dithering", "Uplink Gradyan (1–4 bit)"],
            ["Bu Araştırma (FedHAR-Q)", "5 Tohumlu (35 Koşu) Kontrollü Çalışma", "UCI HAR (9 Ham Kanal, Kişi Bazlı)", "Evet (17 İst.)", "Poisson DP-SGD, Bireysel RDP", "Saf Post-Processing val_proxy INT8 Çıkarım"],
        ],
        col_cm=[3.0, 4.1, 2.5, 1.3, 2.7, 3.2],
        left_align_cols=(0, 1, 5),
    )

    # 3. MATERYAL VE YÖNTEM
    _add_heading(doc, "3. ARAŞTIRMA YÖNTEMİ VE METODOLOJİK DOĞRULAMA PROTOKOLÜ", space_before=7, space_after=2.5)
    _add_body(
        doc,
        "Veri sızıntısını önlemek üzere UCI HAR veri kümesinin [1] 50 Hz hızındaki 9 kanallı ham sinyalleri (%50 örtüşmeli 9 × 128 boyutlu pencereler) doğrudan katılımcı düzeyinde ayrılmıştır: Orijinal 9 test katılımcısı (2.947 pencere) tamamen kilitli tutulmuş, kalan 21 katılımcı ise 17 federatif eğitim istemcisi (5.879 pencere, 281 ≤ n_k ≤ 408, doğal Non-IID) ve 4 doğrulama/vekil kalibrasyon katılımcısı (1.473 pencere) olarak ayrık kümelere bölünmüştür. Z-skor kanal istatistikleri yalnızca 17 eğitim katılımcısından hesaplanmıştır. Tüm deneylerde BatchNorm'un yığın içi örnekleri karıştırıp DP garantisini bozmasını önlemek üzere örnek-içi GroupNorm(8) ve yürüyüş adım fazını koruyan dört bölgeli uyarlamalı havuzlama kullanan 41.286 parametreli ortak FedHAR1DCNN ağı çalıştırılmıştır.",
    )
    _add_body(
        doc,
        "Federatif eğitim Flower [8] üzerinde K = 17 istemcinin tam katılımıyla R = 30 tur ve E = 2 yerel epoch üzerinden yürütülmüştür. Diferansiyel gizlilik etkin koşullarda Rényi DP teoreminin alt-örnekleme varsayımını tam sağlamak amacıyla Opacus DPDataLoader [12] ile gerçek Poisson örneklemesi uygulanmış; rastgele Poisson yığın boyutunun gradyan paydasından bilgi sızdırmasını engellemek için kayıp fonksiyonu toplam indirgemeli tanımlanarak payda sabit beklenen yığın boyutuna kilitlenmiştir (C = 2,0). Seçilen δ = 10⁻⁴ değeri 17 istemcinin tamamında yerel 1/n_k sınırının 24,5 ila 35,6 kat altında kalarak δ << 1/n_k şartını sağlamış; her istemci kendi Poisson adım sayısına (300, 360 veya 420 adım) göre kalibre edilen σ_k çarpanıyla 30. tur sonunda hedef bütçeyi (ε₁ = 3,0 veya ε₂ = 8,0) sıfır aşımla tutturmuştur. Eğitim sonrası statik INT8 PTQ aşamasında ise kritik bir gizlilik düzeltmesi uygulanmıştır: Aktivasyon ölçeklerini belirlemek için korunan gizli eğitim verisine (D_train) gürültüsüz biçimde yeniden erişmek son işleme bağışıklığını zedeleyebileceğinden, kalibrasyon yalnızca katılımcıları tamamen ayrık olan 4 kişilik doğrulama/vekil kümesi (val_proxy) üzerinde yürütülmüş ve ek gizlilik maliyeti matematiksel olarak sıfırlanmıştır (Δε_PTQ = 0).",
    )

    # 4. DENEYSEL BULGULAR VE TARTIŞMA
    _add_heading(doc, "4. DENEYSEL BULGULAR VE DİNAMİK–STATİK KARMAŞIKLIK TARTIŞMASI")
    _add_body(
        doc,
        "Dağıtıklık, DP bütçesi ve INT8 sıkıştırmanın etkilerini izole eden yedi deney koşulu (E1–E7), özdeş CPU ortamında beş bağımsız rastgele tohumla ({42, 123, 999, 2024, 777}, toplam 35 bağımsız koşu; koşul başına birleştirilmiş 14.735 test tahmini) değerlendirilmiş ve sonuçlar Tablo 2'de özetlenmiştir.",
        space_after=3,
    )

    _add_body(
        doc,
        "Tablo 2. Kilitli 9 Kişilik Test Kümesi Üzerinde E1–E7 Başarım, Kaynak ve Dinamik/Statik Blok Duyarlılık Özeti (5 Tohum Ort. ± Std)",
        align=WD_ALIGN_PARAGRAPH.CENTER,
        space_after=2,
        italic=True,
    )
    _add_academic_table(
        doc,
        headers=[
            "Kod", "Koşul ve Kalibrasyon", "Maks. ε_k", "Ort. σ_k", "Accuracy (%)",
            "Macro-F1 (%)", "Dinamik Recall", "Statik Recall", "Boyut / RAM (KB)", "Gecikme (ms)"
        ],
        rows=[
            ["E1", "Merkezi Üst Sınır (FP32)", "∞", "—", "93,47 ± 1,04", "93,45 ± 1,04", "96,55%", "90,73%", "167,3 / 327,6", "0,342 ± 0,060"],
            ["E2", "Federatif FedAvg (FP32)", "∞", "—", "90,02 ± 0,78", "90,11 ± 0,81", "95,61%", "85,05%", "167,3 / 327,6", "0,348 ± 0,059"],
            ["E3", "FL + INT8 (val_proxy)", "∞", "—", "90,04 ± 0,83", "90,13 ± 0,86", "95,61%", "85,08%", "59,8 / 190,0", "1,488 ± 0,174"],
            ["E4", "FL + Sıkı DP (ε₁=3, FP32)", "3,00", "4,39", "71,85 ± 4,78", "68,83 ± 7,26", "56,16%", "85,80%", "167,3 / 327,6", "0,386 ± 0,028"],
            ["E5", "FL + Sıkı DP + INT8 (Δε=0)", "3,00", "4,39", "71,12 ± 4,57", "67,75 ± 7,13", "54,62%", "85,80%", "59,8 / 190,0", "1,625 ± 0,170"],
            ["E6", "FL + Ilımlı DP (ε₂=8, FP32)", "7,99", "2,03", "78,52 ± 3,46", "77,20 ± 4,76", "70,84%", "85,35%", "167,3 / 327,6", "0,371 ± 0,024"],
            ["E7", "FL + Ilımlı DP + INT8 (Δε=0)", "7,99", "2,03", "78,26 ± 3,42", "76,90 ± 4,84", "70,30%", "85,33%", "59,8 / 190,0", "1,591 ± 0,064"],
        ],
        col_cm=[0.85, 3.35, 1.15, 1.05, 1.85, 1.85, 1.45, 1.40, 2.05, 1.80],
        left_align_cols=(1,),
    )

    _add_body(
        doc,
        "Tablo 2 üç temel bilimsel bulguyu ortaya koymaktadır. İlk olarak (RQ1), gizliliksiz federatif model (E2: %90,02 doğruluk, 30 turda 160,64 MB iletişim) merkezi referansa (E1: %93,47) yüksek kararlılıkla yaklaşmış; 3,45 puanlık fark yalnızca kişiden kişiye bel kemeri eğim açısı değişen oturma ve ayakta durma sınıflarından doğmuştur. Poisson DP-SGD eklendiğinde 170 istemci-tohum kaydının tamamında bireysel bütçeler [2,9912–2,9983] ≤ 3,00 ve [7,9939–7,9945] ≤ 8,00 aralığında doğrulanmıştır. Yedi koşulun tamamı için oluşturulan 6 × 6 birleştirilmiş karmaşıklık matrisleri, DP gürültüsünün fiziksel hareket grupları üzerinde keskin bir spektral seçicilik yarattığını kanıtlamıştır: 128 adım boyunca yönü değişmeyen sabit (DC) yerçekimi vektörüne dayanan üç statik duruş sınıfında (oturma, ayakta durma, uzanma) blok doğru tanıma oranı gizliliksiz E2'de %85,05 iken en ağır gürültülü E4 koşulunda dahi %85,80 (uzanmada %99,76 F1) ile tamamen sabit kalmıştır. Tersine dinamik yürüyüş bloğunda doğru tanıma E2'de %95,61 iken E6'da %70,84'e, E4'te %56,16'ya inmiştir. Ancak dinamik ve statik bloklar arasındaki çapraz sızma E4'te bile yalnızca %0,84 (dinamik→statik %0,95, statik→dinamik %0,74) seviyesindedir; yani DP kaynaklı dinamik hatanın %97,8'i düz yürüme, merdiven çıkma ve merdiven inme arasındaki yüksek frekanslı adım fazlarının kendi içinde karışmasından ibarettir.",
        space_after=4,
    )
    _add_body(
        doc,
        "İkinci olarak (RQ2 ve RQ3), üç farklı INT8 kalibrasyon protokolünün karşılaştırılması, ayrık vekil küme kalibrasyonunun (val_proxy, Δε = 0) tanısal eğitim kümesi kalibrasyonuna kıyasla hiçbir doğruluk kaybı yaratmadığını (E3: %90,04 vs %90,02; E5: %71,12 vs %70,97; E7: %78,26 vs %78,20), hatta verisiz sentetik N(0,1) kalibrasyonunun bile GroupNorm kararlılığı sayesinde aynı başarı bandını koruduğunu göstermiştir. Sürekli Gauss DP gürültüsü ile ayrık 8-bit yuvarlama hatası yıkıcı biçimde birikmemiş (tüm çiftlerde ΔAcc ∈ [-0,73%, +0,02%]); buna karşılık model disk boyutu 167,30 KB'dan 59,80 KB'a (2,80× küçülme) ve tepe çıkarım belleği 327,64 KB'dan 189,95 KB'a (%42,0 tasarruf) inmiştir. GroupNorm katmanlarının BatchNorm gibi evrişim ağırlığına katlanamamasından doğan ~1,59 ms tekil pencere CPU gecikmesi ise 1.280 ms'lik gerçek zamanlı karar periyodunun yalnızca %0,12'sini tüketmektedir.",
    )

    # 5. SONUÇ VE ÖNERİLER
    _add_heading(doc, "5. SONUÇ, KAPSAM SINIRLARI VE GELECEK ARAŞTIRMA YÖNELİMLERİ")
    _add_body(
        doc,
        "Bu seminer araştırması, federatif aktivite tanımada ılımlı örnek düzeyi Rényi DP (ε ≤ 7,99, δ = 10⁻⁴) ile gizli eğitim verisine yeniden erişmeyen statik INT8 kuantizasyonun birbirini bozmadan tamamlayabildiğini (E7: %78,26 doğruluk, 59,80 KB boyut, %42 bellek tasarrufu) ve DP kaynaklı doğruluk kaybının neredeyse tamamen dinamik yürüyüş sınıflarının kendi içindeki adım fazı karışmasından kaynaklandığını ortaya koymuştur. Çalışmanın üç kapsam sınırı şeffaf biçimde gözetilmelidir: Koruma kapsamı tüm katılımcıyı gizleyen istemci düzeyi DP değil bireysel pencereleri koruyan örnek düzeyi Poisson DP-SGD'dir; raporlanan ε_k değerleri kuramsal üst sınırlar olup ampirik üyelik çıkarımı saldırıları (LiRA MIA) koşulmamıştır; ayrıca hız testleri özdeş masaüstü CPU üzerinde yapıldığından fiziksel batarya veya mJ iddiasında bulunulmamıştır. Gelecek araştırmalarda gömülü ARM donanımlarında fiziksel güç ölçümü, sıkı gizlilikteki dinamik adım fazı karışmasını çözmek üzere kuantizasyon farkındalıklı eğitim (QAT) ile DP-SGD'nin ortak tasarımı ve geniş katılımcılı kümelerde istemci düzeyi DP ile saldırı dayanıklılığı testleri yürütülecektir.",
    )

    # KAYNAKLAR
    _add_heading(doc, "KAYNAKLAR", space_before=7, space_after=2.5)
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
        p.paragraph_format.space_after = Pt(1.2)
        p.paragraph_format.line_spacing = 1.03
        r = p.add_run(ref_line)
        _set_run_font(r, size_pt=10.0)

    OUT_DOCX.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUT_DOCX))
    return OUT_DOCX


if __name__ == "__main__":
    p = build_seminar_report_v2()
    print(f"[OK v2] Seminer Raporu Oluşturuldu: {p}")
