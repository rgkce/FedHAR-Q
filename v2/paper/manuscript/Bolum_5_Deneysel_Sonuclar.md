# V. DENEYSEL SONUÇLAR

Bu bölümde, yedi deney koşulunun (`E1`–`E7`) beş bağımsız rastgele tohum ($\text{seed} \in \{42, 123, 999, 2024, 777\}$, toplam $35$ koşu) altında 9 kişilik kilitli test kümesi ($\mathcal{D}_{\text{test}}$, tohum başına $2.947$, koşul başına birleştirilmiş $14.735$ pencere) üzerinde ürettiği sınıflandırma, gizlilik denetimi, kalibrasyon karşılaştırması ve karmaşıklık matrisi bulguları sunulmaktadır. Ana başarım ve kaynak ölçütleri Tablo IV'te, istemci bazlı RDP grupları ile kalibrasyon protokolü denetimi Tablo V'te, sınıf bazlı F1 skorları ile dinamik–statik blok ayrıştırması ise Tablo VI'da özetlenmiştir.

### A. Merkezi ve Federatif Temel Modellerin Karşılaştırması (`E1` vs. `E2`)

Tablo IV ve Şekil 1 incelendiğinde, 17 eğitim katılımcısının verisini tek merkezde birleştirerek eğitilen üst sınır modeli **`E1` (Merkezi `FP32`)**, test kümesinde **`%93,47 ± 1,04` Accuracy** ve **`%93,45 ± 1,04` Macro-F1** başarımına ulaşmıştır. Ham sinyalleri cihaz dışına çıkarmadan 17 katılımcıyı bağımsız istemciler olarak eğiten **`E2` (Federatif `FedAvg`, `FP32`)** modeli ise aynı test protokolünde **`%90,02 ± 0,78` Accuracy** ve **`%90,11 ± 0,81` Macro-F1** elde etmiştir. Beş tohum boyunca standart sapmanın `%1,05`'in altında kalması, `GroupNorm` tabanlı `FedHAR1DCNN` mimarisinin hem merkezi hem dağıtık kurguda kararlı biçimde yakınsadığını doğrulamaktadır.

---

### TABLO IV: UCI HAR TEST KÜMESİ ÜZERİNDE `E1`–`E7` SINIFLANDIRMA VE SİSTEM PERFORMANSI SONUÇLARI (5 TOHUM ORTALAMA $\pm$ STD)

| Kod | Eğitim Modu | Gizlilik Mekanizması | Maks. Harcanan $\varepsilon_k$ | $\bar{\sigma}_k$ | Temsil | Test Accuracy (%) | Test Macro-F1 (%) | Boyut (KB) | Tepe Bellek (KB) | Gecikme (ms) | İletişim (MB) |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **E1** | Merkezi | Yok | $\infty$ | — | `FP32` | **$93,47 \pm 1,04$** | **$93,45 \pm 1,04$** | $167,30$ | $327,64$ | $0,342 \pm 0,060$ | $0,00$ |
| **E2** | Federatif (`FedAvg`) | Yok | $\infty$ | — | `FP32` | **$90,02 \pm 0,78$** | **$90,11 \pm 0,81$** | $167,30$ | $327,64$ | $0,348 \pm 0,059$ | $160,64$ |
| **E3** | Federatif (`FedAvg`) | Yok | $\infty$ | — | **`INT8`** | **$90,04 \pm 0,83$** | **$90,13 \pm 0,86$** | **$59,80$** | **$189,95$** | $1,488 \pm 0,174$ | $160,64$ |
| **E4** | Federatif (`FedAvg`) | Poisson `DP-SGD` ($\varepsilon_1=3,0$) | $3,00$ | $4,39$ | `FP32` | **$71,85 \pm 4,78$** | **$68,83 \pm 7,26$** | $167,30$ | $327,64$ | $0,386 \pm 0,028$ | $160,64$ |
| **E5** | Federatif (`FedAvg`) | Poisson `DP-SGD` ($\varepsilon_1=3,0$) | $3,00$ | $4,39$ | **`INT8`** | **$71,12 \pm 4,57$** | **$67,75 \pm 7,13$** | **$59,80$** | **$189,95$** | $1,625 \pm 0,170$ | $160,64$ |
| **E6** | Federatif (`FedAvg`) | Poisson `DP-SGD` ($\varepsilon_2=8,0$) | $7,99$ | $2,03$ | `FP32` | **$78,52 \pm 3,46$** | **$77,20 \pm 4,76$** | $167,30$ | $327,64$ | $0,371 \pm 0,024$ | $160,64$ |
| **E7** | Federatif (`FedAvg`) | Poisson `DP-SGD` ($\varepsilon_2=8,0$) | $7,99$ | $2,03$ | **`INT8`** | **$78,26 \pm 3,42$** | **$76,90 \pm 4,84$** | **$59,80$** | **$189,95$** | $1,591 \pm 0,064$ | $160,64$ |

---

![Şekil 1. E1–E7 deney koşullarında 5 tohumluk Test Accuracy ve Macro-F1 karşılaştırması (ortalama ± standart sapma).](../figures/fig1_accuracy_f1_comparison.png)

Merkezi model (`E1`) ile gizliliksiz federatif model (`E2`) arasındaki $3,45$ puanlık farkın kaynağı Tablo VI'daki sınıf bazlı sonuçlarda net biçimde görülmektedir: düz yürüyüşte (`E1: %98,04`, `E2: %98,02`) ve yatay uzanmada (`E1: %99,80`, `E2: %97,96`) federatif model merkezi üst sınırla neredeyse özdeş başarım üretirken, fark büyük ölçüde kişiler arası bel kemeri eğim açısı heterojenliğine (*Non-IID*) duyarlı `SITTING` (`%84,71` $\rightarrow$ `%77,89`) ve `STANDING` (`%87,84` $\rightarrow$ `%80,91`) sınıflarından doğmaktadır. İletişim tarafında `E2` modeli tur başına $5,355\text{ MB}$ olmak üzere $30$ turda toplam $160,64\text{ MB}$ parametre trafiği oluşturmuştur.

### B. İstemci Bazlı Epsilon Doğrulaması ve Yakınsama Analizi (`E4`, `E6` — RQ1)

Poisson alt-örneklemeli yerel `DP-SGD` etkinleştirildiğinde, 17 istemcinin yerel örnek büyüklüklerine ($281 \le n_k \le 408$) göre oluşan bireysel Rényi DP muhasebe denetimi Tablo V'in üst bölümünde verilmiştir. İstemciler yerel pencere sayılarına göre doğal olarak üç Poisson adım grubuna ayrılmaktadır: epoch başına 5 adımlı 4 küçük istemci ($T_k = 300$, $q_k = 0,200$), 6 adımlı 11 orta istemci ($T_k = 360$, $q_k = 0,1667$) ve 7 adımlı 2 büyük istemci ($T_k = 420$, $q_k = 0,1429$). Beş tohum ve iki gizlilik rejimi boyunca incelenen toplam $170$ istemci-tohum kaydının **tamamında (`170/170`)** yerel güvenlik oranı $1 / (n_k \delta) \in [24,51\times, \, 35,59\times]$ aralığında kalmış; 30. tur sonunda harcanan bireysel bütçeler sıkı rejimde $\varepsilon_{k,30} \in [2,9912, \, 2,9983] \le 3,00$, ılımlı rejimde ise $\varepsilon_{k,30} \in [7,9939, \, 7,9945] \le 8,00$ olarak gerçekleşerek sıfır bütçe aşımı doğrulamıştır.

![Şekil 2. (a) 30 iletişim turu boyunca 5 tohumluk doğrulama Macro-F1 yakınsama eğrileri ve (b) 17 istemcinin bireysel Rényi DP bütçe bandı.](../figures/fig2_convergence_and_epsilon_curves.png)

Şekil 2(a)'daki yakınsama eğrileri incelendiğinde, gizliliksiz `E2` modelinin ilk $5$ tur içinde `%95` üzeri doğrulama Macro-F1 bandına yerleştiği; ılımlı gizlilik bütçeli **`E6` ($\varepsilon_2 = 8,0$, $\bar{\sigma}_k = 2,03$)** modelinin ilk $15$ turda kademeli öznitelik öğrenimi yürüttükten sonra $20$–$30.$ turlarda `%80` üzeri doğrulama bandına yakınsayıp kilitli test kümesinde **`%78,52 ± 3,46` Accuracy** (`%77,20 ± 4,76` Macro-F1) ürettiği görülmektedir. Gizlilik bütçesi **`E4` ($\varepsilon_1 = 3,0$, $\bar{\sigma}_k = 4,39$)** düzeyine sıkılaştırıldığında ise gürültü varyansı $\bar{\sigma}_k^2$ yaklaşık $4,67$ kat büyümekte, test doğruluğu **`%71,85 ± 4,78`** (`%68,83 ± 7,26` Macro-F1) seviyesine inmektedir. Şekil 2(b)'deki gölgeli min–maks istemci bandının çizgi kalınlığında kalması, her istemciye özel $\sigma_k$ kalibrasyonunun 17 istemci arasında tam adaletli bir gizlilik harcaması sağladığını göstermektedir.

---

### TABLO V: İSTEMCİ BAZLI POISSON RDP GRUPLARI (17 İSTEMCİ) VE STATİK INT8 KALİBRASYON PROTOKOLÜ GİZLİLİK DENETİMİ (5 TOHUM)

| Denetim Boyutu / Grup | Kapsam ve Parametre Özeti | Gizli $\mathcal{D}_{\text{train}}$ Erişimi | Saf Son İşleme ($\Delta\varepsilon_{\text{PTQ}}$) | Kalibre $\sigma_k$ (`E4` / `E6`) | Harcanan $\varepsilon_{k,30}$ veya Test Accuracy (`E3` / `E5` / `E7`) |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **RDP Grup 1 (4 İstemci)** | $n_k \in [281, 316]$, $q_k = 0,2000$, $T_k = 300$, $1/(n_k\delta) \ge 31,6\times$ | Yerel DP Eğitim | — | $4,7266$ / $2,1765$ | $\varepsilon_{k,30} = 2,9983 \le 3,00$; $\varepsilon_{k,30} = 7,9939 \le 8,00$ |
| **RDP Grup 2 (11 İstemci)** | $n_k \in [321, 383]$, $q_k = 0,1667$, $T_k = 360$, $1/(n_k\delta) \ge 26,1\times$ | Yerel DP Eğitim | — | $4,3359$ / $2,0093$ | $\varepsilon_{k,30} = 2,9912 \le 3,00$; $\varepsilon_{k,30} = 7,9941 \le 8,00$ |
| **RDP Grup 3 (2 İstemci)** | $n_k \in [392, 408]$, $q_k = 0,1429$, $T_k = 420$, $1/(n_k\delta) \ge 24,5\times$ | Yerel DP Eğitim | — | $4,0234$ / $1,8799$ | $\varepsilon_{k,30} = 2,9928 \le 3,00$; $\varepsilon_{k,30} = 7,9945 \le 8,00$ |
| **`val_proxy` (Önerilen)** | Ayrık 4 kişilik $\mathcal{D}_{\text{val}}$ ($20 \times 64$ pencere, $\mathcal{S}_{\text{val}} \cap \mathcal{S}_{\text{train}} = \emptyset$) | **Hayır (Sıfır)** | **Evet ($\Delta\varepsilon = 0$)** | — | **`E3`: %90,04** (+0,02); **`E5`: %71,12** (-0,73); **`E7`: %78,26** (-0,26) |
| **`data_free_gaussian`** | Sıfır insan verili sentetik tensör $X_{\text{syn}} \sim \mathcal{N}(0, 1)$ | **Hayır (Sıfır)** | **Evet ($\Delta\varepsilon = 0$)** | — | `E3`: %90,06 (+0,04); `E5`: %71,10 (-0,75); `E7`: %77,75 (-0,78) |
| **`train_private` (Tanısal)** | Gürültüsüz $\mathcal{D}_{\text{train}}$ gözlemcisi (potansiyel aralık sızıntısı) | Evet (Tanısal) | Hayır (Hesaplanmamış) | — | `E3`: %90,02 (0,00); `E5`: %70,97 (-0,88); `E7`: %78,20 (-0,32) |

---

### C. Kalibrasyon Gizlilik Denetimi ve DP × INT8 Etkileşimi (`E3`, `E5`, `E7` — RQ2)

Tablo V'in alt bölümünde sunulan 45 dönüşümlük kalibrasyon denetimi, aktivasyon kalibrasyonunu gizli eğitim verisi $\mathcal{D}_{\text{train}}$ yerine 4 kişilik ayrık $\mathcal{D}_{\text{val}}$ vekil kümesine (`val_proxy`) taşımanın hem kuramsal gizlilik açığını kapattığını ($\Delta\varepsilon_{\text{PTQ}} = 0$) hem de doğruluk kaybı yaratmadığını kanıtlamaktadır. Aksine `val_proxy` kalibrasyonu üç rejimin tamamında tanısal `train_private` kalibrasyonuna eşit veya hafifçe daha yüksek test doğruluğu üretmiştir (`E3`: `%90,04` vs `%90,02`; `E5`: `%71,12` vs `%70,97`; `E7`: `%78,26` vs `%78,20`). Hiçbir gerçek kullanıcı verisine dokunmayan sentetik $\mathcal{N}(0, 1)$ kalibrasyonu dahi Z-skor standartlaştırması ve `GroupNorm` kararlılığı sayesinde `E3`'te `%90,06` ve `E5`'te `%71,10` doğrulukla aynı bandı korumuştur.

![Şekil 3. Gizlilik rejimleri boyunca FP32 ve saf son işleme garantili INT8 PTQ modellerin (a) Test Accuracy ve (b) Test Macro-F1 etkileşim eğrileri.](../figures/fig3_dp_quantization_interaction.png)

İkinci araştırma sorusu (**RQ2**) açısından Şekil 3 incelendiğinde, `FP32` (düz çizgi) ve `INT8` (kesikli çizgi) başarım eğrilerinin tüm gizlilik rejimlerinde üst üste çakıştığı görülmektedir: gizliliksiz rejimde (`E2` $\rightarrow$ `E3`) doğruluk `%90,02`'den `%90,04`'e ($\Delta\text{Acc} = +0,02$ puan), ılımlı DP rejiminde (`E6` $\rightarrow$ `E7`) `%78,52`'den `%78,26`'ya ($\Delta\text{Acc} = -0,26$ puan), en yüksek gürültülü sıkı DP rejiminde (`E4` $\rightarrow$ `E5`) ise `%71,85`'ten `%71,12`'ye ($\Delta\text{Acc} = -0,73$ puan) değişmiştir. Bu tablo, 8-bit ağırlık ve aktivasyon nicemlemesinin DP-SGD'den kalan Gauss pertürbasyonlarıyla birleştiğinde yıkıcı bir hata birikimine yol açmadığını deneysel olarak doğrulamaktadır.

### D. Uç Cihaz Kaynak Verimliliği (`RQ3`)

Tablo IV ve Şekil 4(a)'da görüldüğü üzere statik `INT8` dönüşümü (`E3`, `E5`, `E7`), serileştirilmiş model disk boyutunu tüm koşullarda **`167,30 KB`'dan `59,80 KB`'a indirerek `2,80 kat` (`%64,3`) sıkıştırma** sağlamıştır (`Conv1d` ve `Linear` ağırlıklarında tam $4,0\times$ daralma gerçekleşirken kalan `~19 KB` `GroupNorm` parametreleri ve kanal başına ölçek meta verilerinden oluşmaktadır). İleri yayılım sırasındaki tepe çıkarım belleği de **`327,64 KB`'dan `189,95 KB`'a düşerek `%42,0` RAM tasarrufu** üretmiştir. Tekil pencere (`1 × 9 × 128`) CPU çıkarım gecikmesi `FP32` modellerde `0,34`–`0,39 ms`, `GroupNorm` geçiş köprüleri içeren `INT8` modellerde ise `1,49`–`1,63 ms` olarak ölçülmüştür; bu süre gerçek zamanlı sensör karar aralığının (`1.280 ms`) yalnızca **`%0,12`'sini** oluşturmaktadır.

![Şekil 4. (a) Model disk boyutu (KB) ile Test Accuracy (%) ödünleşimi ve (b) altı aktivite sınıfı bazında 5 tohum ortalama F1 ısı haritası.](../figures/fig4_size_tradeoff_and_per_class_f1.png)

---

### TABLO VI: ALTI AKTİVİTE SINIFI BAZINDA F1 SKORLARI VE DİNAMİK / STATİK BLOK KARMAŞIKLIK ANALİZİ (%, 5 TOHUM ORT. $\pm$ STD)

| Kod | `WALKING` | `UPSTAIRS` | `DOWNSTAIRS` | `SITTING` | `STANDING` | `LAYING` | Dinamik Blok Recall | Statik Blok Recall | Bloklar Arası Ort. Sızma |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **E1** | $98,04 \pm 0,97$ | $95,40 \pm 1,84$ | $94,93 \pm 1,73$ | $84,71 \pm 1,67$ | $87,84 \pm 2,69$ | $99,80 \pm 0,20$ | **$96,55 \pm 1,01$** | **$90,73 \pm 1,57$** | $0,38$ |
| **E2** | $98,02 \pm 1,46$ | $92,37 \pm 1,21$ | $93,53 \pm 2,09$ | $77,89 \pm 1,31$ | $80,91 \pm 0,71$ | $97,96 \pm 1,18$ | **$95,61 \pm 1,31$** | **$85,05 \pm 0,32$** | $1,03$ |
| **E3** | $98,00 \pm 1,44$ | $92,37 \pm 1,20$ | $93,53 \pm 2,09$ | $77,95 \pm 1,43$ | $80,96 \pm 0,83$ | $97,94 \pm 1,18$ | **$95,61 \pm 1,31$** | **$85,08 \pm 0,42$** | $1,04$ |
| **E4** | $59,54 \pm 4,49$ | $54,65 \pm 25,79$ | $42,71 \pm 26,02$ | $75,57 \pm 1,52$ | $80,72 \pm 0,97$ | $99,76 \pm 0,19$ | **$56,16 \pm 9,92$** | **$85,80 \pm 0,84$** | **$0,84$** |
| **E5** | $59,36 \pm 3,83$ | $51,95 \pm 26,36$ | $39,03 \pm 24,53$ | $75,75 \pm 1,39$ | $80,67 \pm 0,90$ | $99,78 \pm 0,19$ | **$54,62 \pm 9,56$** | **$85,80 \pm 0,73$** | **$0,82$** |
| **E6** | $65,69 \pm 6,48$ | $75,74 \pm 5,44$ | $66,80 \pm 22,87$ | $75,80 \pm 1,66$ | $80,39 \pm 1,07$ | $98,80 \pm 1,37$ | **$70,84 \pm 6,66$** | **$85,35 \pm 1,25$** | **$1,47$** |
| **E7** | $65,50 \pm 5,08$ | $75,06 \pm 6,85$ | $65,84 \pm 23,89$ | $75,81 \pm 1,72$ | $80,36 \pm 1,09$ | $98,82 \pm 1,35$ | **$70,30 \pm 6,73$** | **$85,33 \pm 1,24$** | **$1,44$** |

---

### E. Tüm Koşullar (`E1`–`E7`) Karmaşıklık Matrisleri ve Dinamik–Statik Aktivite Ayrımı

Şekil 4(b)'deki F1 ısı haritasının arkasındaki gerçek hata yönlerini ortaya çıkarmak üzere yedi deney koşulunun tamamı için oluşturulan 5 tohum birleştirilmiş ($14.735$ tahmin/koşul) satır-normalize `%` karmaşıklık matrisleri Şekil 5'te, (8) ile hesaplanan `3×3` blok istatistikleri ise Tablo VI'da sunulmuştur.

![Şekil 5. E1–E7 koşullarının tamamı için 5 tohum birleştirilmiş (14.735 tahmin/koşul) satır-normalize (%) 6×6 karmaşıklık matrisleri ve dinamik (kırmızı kesikli 3×3) ile statik (yeşil kesikli 3×3) blok doğru tanıma özeti.](../figures/fig5_confusion_matrices_E1_E7.png)

Karmaşıklık matrisleri üç çarpıcı yapısal bulguyu kanıtlamaktadır. İlk olarak, yeşil kesikli `3×3` kutuyla gösterilen **statik duruş bloğu (`SITTING`, `STANDING`, `LAYING`) DP-SGD gürültüsüne tamamen bağışıktır**: blok içi tam doğru tanıma oranı gizliliksiz `E2` koşulunda `%85,05 ± 0,32` iken ılımlı DP'de (`E6`) `%85,35 ± 1,25` ve en ağır gürültülü sıkı DP'de (`E4`, $\varepsilon_1 = 3,0$) **`%85,80 ± 0,84`** (`E5 INT8`: `%85,80 ± 0,73`) olarak korunmuştur. Özellikle yerçekimi ekseninin 90 derece döndüğü `LAYING` sınıfı $\varepsilon_1 = 3,0$ altında bile `%99,76` F1 skoruna ulaşmakta; statik blok içindeki `%13,46` hata payının neredeyse tamamı bel kemeri açısına duyarlı `SITTING` ile `STANDING` arasındaki karşılıklı geçişten ibaret kalmaktadır.

İkinci olarak, kırmızı kesikli `3×3` kutuyla işaretlenen **dinamik yürüyüş bloğunda (`WALKING`, `UPSTAIRS`, `DOWNSTAIRS`)** tam doğru tanıma oranı `E2`'de `%95,61 ± 1,31` iken `E6`'da ($\varepsilon_2 = 8,0$) `%70,84 ± 6,66`'ya ve `E4`'te ($\varepsilon_1 = 3,0$) `%56,16 ± 9,92`'ye gerilemektedir. Ancak üçüncü ve en önemli bulgu olarak, dinamik ve statik süper-bloklar arasındaki **çapraz sızma oranı tüm koşullarda `%1,5`'in altında kalmaktadır**: sıkı DP koşulu `E4`'te bile dinamik hareketlerin statik duruş olarak tahmin edilme oranı yalnızca **`%0,95`**, statik duruşların dinamik hareket sanılma oranı ise **`%0,74`** (ortalama bloklar arası sızma `%0,84`) düzeyindedir. Başka bir ifadeyle `E4` koşulundaki toplam `%43,84` dinamik hatanın **`%42,88`'lik kısmı — yani hatanın `%97,8`'i —** düz yürüme, merdiven çıkma ve merdiven inme sınıflarının kendi aralarındaki `3×3` alt matrisin içine hapsolmuştur. `E2` $\rightarrow$ `E3`, `E4` $\rightarrow$ `E5` ve `E6` $\rightarrow$ `E7` matris çiftlerinin hücre bazında neredeyse birebir örtüşmesi ise statik `INT8` kuantizasyonun sınıf karışma yapısını hiç bozmadığını teyit etmektedir.
