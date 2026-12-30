# FedHAR-Q v3 — Seminer Sunumu Konuşma Metni (15 Slayt)

**Hedef Süre:** ~10–12 dakika (slayt başına ortalama 40–55 saniye)  
**Sunum Dosyası:** `v3/docs/Seminer_Sunumu_v3.pptx`  
**Konuşmacı:** Rümeysa Gökçe

---

## Slayt 1 — Kapak *(~25 sn)*
> Merhabalar hocam, değerli jüri üyeleri ve arkadaşlarım. Bugün seminer dersim kapsamında yürüttüğüm **FedHAR-Q** çalışmasının güncel üçüncü sürümünü sunacağım. Çalışmanın konusu; federatif insan aktivite tanımada diferansiyel gizlilik ile eğitim sonrası sekiz bit kuantizasyonun doğruluk ve uç cihaz kaynakları üzerindeki birlikte etkisidir. Çalışma toplam 42 güncel kaynak ve 55 bağımsız deney koşusu üzerine kurulmuş olup MJCS 2025 dergi şablonuna uyarlanma aşamasındadır.

## Slayt 2 — Neden Bu Çalışmayı Yapıyoruz? *(~45 sn)*
> Akıllı telefon ve giyilebilir sensörlerden sürekli alınan ivmeölçer ve jiroskop verileri, kişilerin günlük hareket alışkanlıklarını doğrudan yansıtıyor. Bu verileri merkezi bir sunucuda toplamak ciddi bir mahremiyet riski doğuruyor. Federatif öğrenme ham veriyi cihazda tutuyor; ancak sunucuya gönderilen model güncellemeleri üzerinden bile bilgi sızabildiği için diferansiyel gizlilik gerekiyor. Diğer yanda ise uç cihazların sınırlı bellek ve depolama kapasitesi bizi INT8 model sıkıştırmaya yöneltiyor. Bizim temel sorumuz şu: diferansiyel gizlilik gürültüsü ile INT8 yuvarlama hatası aynı hatta birleştiğinde doğruluk ve kaynak tüketimi nasıl değişiyor?

## Slayt 3 — Araştırma Soruları (RQ1–RQ3) *(~40 sn)*
> Bu problemi üç net araştırma sorusuna ayırdık. Birinci sorumuz, Poisson alt-örneklemeli DP-SGD altında 17 istemcinin bireysel gizlilik bütçelerini aşmadan nasıl yakınsadığını inceliyor. İkinci sorumuz, gizli eğitim verisine yeniden dokunmayan ayrık bir vekil küme ile yapılan statik INT8 kuantizasyonun gürültülü modellerde yıkıcı bir kayba yol açıp açmadığını sorguluyor. Üçüncü sorumuz ise gizlilik gürültüsünün dinamik ve statik aktiviteleri nasıl farklı etkilediğini ve INT8 dönüşümünün bellek, boyut ve gecikme üzerindeki gerçek etkisini ortaya koyuyor.

## Slayt 4 — Genişletilmiş Literatür Taraması: 42 Kaynak *(~50 sn)*
> Literatür taramamızı beş tematik grupta toplam 42 CrossRef-doğrulamalı kaynakla genişlettik. Bu kaynakların 32'si, yani yüzde 76,2'si 2022–2026 yılları arasında yayımlanmış güncel çalışmalardır. Tabloda gördüğünüz gibi merkezi HAR ve TinyML çalışmaları yüksek doğruluk sağlıyor ama federatif gizliliği ele almıyor. Federatif HAR çalışmalarının çoğunda biçimsel DP ve statik INT8 çıkarım birlikte yok. DP ve kuantizasyonu birleştiren çalışmalar ise ağırlıklı olarak eğitim sırasındaki iletişim gradyanlarını sıkıştırıyor. Bizim çalışmamız, ham sensör serilerinde Poisson RDP ile eğitilmiş bir modeli saf son işleme garantili statik INT8 çıkarıma taşıyarak bu boşluğu doğrudan dolduruyor.

## Slayt 5 — Veri Seti ve Sıfır Sızıntılı Ayrım *(~50 sn)*
> Deneylerimizde 30 gönüllüden 50 Hz hızında kaydedilen UCI HAR veri setinin 9 kanallı ham eylemsizlik sinyallerini kullandık. Yüzde 50 örtüşmeli pencerelerin farklı kümelere düşmesini önlemek için ayrımı kişi bazında yaptık: 17 eğitim istemcisi, 4 doğrulama ve kalibrasyon katılımcısı ile hiçbir aşamada dokunulmayan kilitli 9 test katılımcısı. Z-skor normalizasyon istatistiklerinin de birebir yalnızca 17 eğitim kişisinden hesaplandığını kod çıktısıyla doğruladık. Sağdaki tabloda gördüğünüz 41.286 parametreli tek bir FedHAR1DCNN mimarisini tüm deneylerde sabit tuttuk ve BatchNorm yerine DP ile uyumlu GroupNorm kullandık.

## Slayt 6 — Poisson DP-SGD ve Saf INT8 PTQ *(~55 sn)*
> Sol tarafta gizlilik tasarımımız yer alıyor. Opacus 1.6.0 üzerinde gerçek Poisson alt-örneklemesi kullandık. Kayıp fonksiyonunu toplam olarak alıp DPOptimizer paydasını sabit beklenen yığın boyutuna kilitledik; Opacus kaynak kodunu inceleyerek bu yapının makaledeki Denklem 5 ile birebir uyumlu olduğunu doğruladık. Burada önemli bir ayrımı özellikle vurgulamak isterim: uyguladığımız garanti kişi düzeyinde değil, örnek veya pencere düzeyindedir. Sağ tarafta ise statik INT8 kuantizasyon tasarımımız var. Kalibrasyonu gizli eğitim verisine yeniden erişmeden yalnızca 4 kişilik ayrık doğrulama kümesinde yaptığımız için ek gizlilik maliyeti sıfır olarak korunuyor.

## Slayt 7 — Deney Kurulumu ve Ölçüm Protokolü *(~40 sn)*
> Deney matrisimiz yedi ana koşul ve beş bağımsız tohumdan oluşan 35 koşu içeriyor. Ayrıca öğrenme oranı etkisini görmek için sabit 0,002 ile 10 kontrol koşusu ve normalizasyon duyarlılığı için 10 sabit normalizasyon koşusu daha ekledik; toplamda 55 bağımsız koşu tamamladık. Adil bir FP32 ve INT8 karşılaştırması için GPU kapalı tutularak 8 çekirdekli Intel işlemci ve 8 thread ayarında, 50 ısınma turu sonrası 500 zamanlı ileri yayılımın ortalaması ölçüldü. Ayrıca tüm kod hattı 19 otomatik birim testinden geçti.

## Slayt 8 — Ana Deney Sonuçları: E1–E7 *(~50 sn)*
> Bu tabloda yedi ana koşulun beş tohumluk ortalamalarını görüyorsunuz. Merkezi üst sınır E1 yüzde 93,47 doğruluk verirken, ham veriyi cihazda tutan federatif E2 yüzde 90,02 doğruluğa ulaştı. Sıkı gizlilik bütçeli E4'te doğruluk yüzde 71,85'e, ılımlı bütçeli E6'da ise yüzde 78,52'ye geldi. Hedef ve gerçekleşen epsilon değerlerini ayrı raporladık; en yüksek gerçekleşen değerler 2,9983 ve 7,9945 oldu. Pratik açıdan en dengeli profil olan E7, doğrulanmış epsilon 7,995 altında yüzde 78,26 doğruluk, 59,8 kilobayt model boyutu ve 190 kilobayt tepe bellek sundu.

## Slayt 9 — Yakınsama ve 17 İstemcili RDP Bütçe Bandı *(~45 sn)*
> Şekil 1'de sol panelde 30 iletişim turu boyunca doğrulama Macro-F1 eğrilerini, sağ panelde ise 17 istemcinin bireysel Rényi DP bütçe bandını görüyorsunuz. E6 koşulu son turlarda yüzde 80 üzeri doğrulama bandına yakınsarken, daha yüksek gürültülü E4 doğal olarak daha aşağıda seyrediyor. Sağdaki ince bant, farklı örnek sayılarına sahip 17 istemcinin tamamında dengeli bütçe tüketildiğini ve 170 istemci-tohum kaydının hiçbirinde hedef bütçenin aşılmadığını gösteriyor.

## Slayt 10 — DP × INT8 Etkileşimi ve %95 Güven Aralıkları *(~50 sn)*
> İkinci araştırma sorumuza baktığımızda, soldaki grafikte FP32 ve INT8 eğrilerinin üç gizlilik rejiminde de birbirine çok yakın seyrettiğini görüyoruz. Sağdaki eşleştirilmiş test tablosu bu gözlemi sayısallaştırıyor. Gizlilik yokken ve ılımlı gizlilikte INT8 ile FP32 arasında istatistiksel olarak anlamlı bir fark yok. Yalnızca en sıkı gizlilik koşulu olan E5 eksi E4'te beş tohumun tamamında küçük ama anlamlı, yaklaşık 0,73 puanlık bir doğruluk düşüşü gözlemledik. Yine de bu fark pratikte yıkıcı bir hata birikimine işaret etmiyor.

## Slayt 11 — Dinamik ve Statik Bloklarda Seçici DP Etkisi *(~55 sn)*
> Bu slayt çalışmanın en çarpıcı bulgularından birini gösteriyor. E1'den E7'ye birleştirilmiş 6×6 karmaşıklık matrislerinde yeşil çerçeve statik duruşları, kırmızı çerçeve ise dinamik yürüyüş ve merdiven sınıflarını temsil ediyor. En sıkı gizlilikte dahi statik blok doğru tanıma oranı yüzde 85,80 düzeyinde sabit kalıyor; yatma sınıfı yüzde 99,8'e yakın korunuyor. Buna karşılık dinamik blok duyarlılığı yüzde 95,61'den 56,16'ya düşüyor. Ancak kritik nokta şu: bloklar arası çapraz sızma yüzde 1,5'in altında. Yani DP kaynaklı dinamik hatanın yüzde 97,8'i yürüyüş ve merdiven sınıflarının kendi içinde toplanıyor.

## Slayt 12 — Ek Kontroller: Sabit LR ve Duyarlılık Analizi *(~50 sn)*
> Dergi gönderimi öncesinde iki önemli kontrol deneyi daha ekledik. İlk olarak öğrenme oranını tüm DP koşullarında E2 ile aynı değerde, 0,002'de sabitlediğimizde doğruluk yaklaşık 10–11 puan düştü; ancak statik ve dinamik arasındaki asimetri aynen korundu. İkinci olarak eğitim verisinden tamamen bağımsız sabit normalizasyonla yaptığımız duyarlılık analizinde E4'te 7,37 puan, E6'da 11,36 puan doğruluk düşüşü ve çapraz sızmada artış gördük. E6'da özellikle merdiven inme duyarlılığı yüzde 70,6'dan 33,5'e geriledi. Tek tohum kırpma teşhisinde ham veride gradyan kırpma oranlarının ve normlarının daha yüksek çıkması, kanal ölçeklerinin DP kırpma ve gürültü mekanizmasını etkilemiş olabileceğini olası bir açıklama olarak destekliyor.

## Slayt 13 — Uç Cihaz Kaynak Takası *(~40 sn)*
> Sistem metriklerine baktığımızda statik INT8 dönüşümü disk boyutunu 2,80 kat küçültüyor ve tepe çıkarım belleğini yüzde 42 oranında azaltıyor. Ancak dürüstçe vurgulamamız gereken bir nokta var: masaüstü işlemci ortamımızda GroupNorm etrafındaki dönüşüm köprüleri nedeniyle tekil pencere gecikmesi 0,36 milisaniyeden 1,55 milisaniyeye çıkarak yaklaşık 4,3 kat yavaşladı. Yine de 1,55 milisaniye, 1.280 milisaniyelik gerçek zamanlı karar aralığının yalnızca binde biri düzeyindedir. Fiziksel güç ölçerimiz olmadığı için batarya veya enerji iddiasında bulunmadık.

## Slayt 14 — Sınırlılıklar ve Tartışma *(~45 sn)*
> Çalışmamızın temel sınırlılıklarını şeffaf biçimde özetlersek: uyguladığımız gizlilik kişi düzeyinde değil, örnek ve pencere düzeyindedir. UCI HAR'daki yüzde 50 örtüşmeli pencereler komşu örneklerde ortak zaman adımları barındırdığı için tek pencere korumasının yorumunu sınırlar. Z-skor normalizasyonu eğitim verisinden gürültüsüz hesaplanmış ve ham veri farkı ayrı bir duyarlılık analizi olarak sunulmuştur. Ayrıca ayrı bir frekans analizi yapmadığımız için yerçekimi ve faz yorumlarını olası açıklamalar olarak aktardık. Üyelik çıkarımı saldırıları ve gömülü ARM enerji ölçümleri gelecek çalışmaya bırakılmıştır.

## Slayt 15 — Sonuç ve Kapanış *(~30 sn)*
> Özetle; 17 istemcide bireysel Poisson RDP bütçelerini sıfır aşımla doğruladık, gizlilik gürültüsünün statik duruşları korurken dinamik hatanın yüzde 97,8'ini yürüyüş sınıfları içinde topladığını gösterdik ve ayrık vekil kalibrasyonlu INT8 sıkıştırmanın yıkıcı kayıp doğurmadan ciddi bellek tasarrufu sağladığını ortaya koyduk. Çalışmamız 42 güncel kaynaklı hâliyle MJCS 2025 dergi şablonuna uyarlanmaya hazır durumdadır. Dinlediğiniz için teşekkür ederim; sorularınızı memnuniyetle yanıtlayabilirim.

---

## Olası Jüri / Hoca Soruları ve Kısa Yanıtlar

1. **Neden kişi düzeyinde değil de örnek/pencere düzeyinde DP kullandınız?**
   > UCI HAR'da toplam yalnızca 30 katılımcı bulunuyor. İstemci düzeyindeki DP çok büyük kullanıcı havuzlarında (ör. yüz binlerce cihaz) iyi sonuç veriyor; ancak 17 istemcilik bir kümede kişi düzeyi gürültü modeli tamamen baskılıyor. Bu nedenle örnek/pencere düzeyi Poisson DP-SGD uygulayıp bu kapsamı Özet, Sınırlılıklar ve Sonuç'ta açıkça belirttik.
2. **INT8 neden daha yavaş çalıştı? Sıkıştırma hızlandırmaz mı?**
   > Normalde donanım destekli tam tamsayı ağlarında hızlanma beklenir. Bizim modelimizde DP uyumu için `BatchNorm` yerine `GroupNorm` kullandık ve `GroupNorm` evrişim katmanına katlanamadığı için arada `DeQuantStub`/`QuantStub` dönüşüm köprüleri çalıştı. Masaüstü CPU'da bu ek yük gecikmeyi `0,36 → 1,55 ms` yükseltti; yine de `1.280 ms` aralığının `%0,12`'sidir.
3. **E4/E5'te `INT8 − FP32` farkı anlamlı çıktıysa neden yıkıcı kayıp yok diyorsunuz?**
   > Beş tohumun tamamında aynı yönde olduğu için istatistiksel olarak anlamlı (`p = 0,008`), ancak etki büyüklüğü Accuracy'de yalnızca `-0,73` puan ve Macro-F1'de `-1,07` puandır. Buna karşılık model boyutu `2,80×` ve tepe bellek `%42,0` küçülüyor.
4. **Neden Z-skor istatistiklerini değiştirmediniz?**
   > Z-skor değerlerinin yalnızca 17 eğitim katılımcısından hesaplandığını `0,0` farkla doğruladık; bu standart ve test sızıntısız yöntemdir. Ham veriyle (`mean=0, std=1`) yapılan 10 koşuluk duyarlılık analizinde belirgin kayıp ve yüksek kırpma oranları gördüğümüz için ana yöntemi koruyup sonucu duyarlılık analizi olarak raporladık.
