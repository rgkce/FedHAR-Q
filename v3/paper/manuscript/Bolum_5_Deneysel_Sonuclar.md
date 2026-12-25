# V. DENEYSEL SONUÇLAR

Beş rastgele tohumla yürütülen $35$ bağımsız koşunun yapılandırma, başarım ve uç cihaz kaynak sonuçları Tablo II'de; `INT8` kalibrasyon gizlilik denetimi Tablo III'te; sınıf bazlı F1 skorları ile dinamik/statik blok istatistikleri ise Tablo IV'te sunulmuştur.

### A. Temel Modeller, İstemci Bazlı Epsilon Doğrulaması ve Yakınsama (RQ1)

Tablo II'de görüldüğü üzere, merkezi üst sınır `E1` test kümesinde `%93,47 ± 1,04` doğruluk (`%93,45 ± 1,04` Macro-F1) üretirken, ham veriyi cihazda tutan $17$ istemcili `E2` modeli `%90,02 ± 0,78` doğruluk (`%90,11 ± 0,81` Macro-F1) ve $30$ turda $160,64\text{ MB}$ iletişim hacmine ulaşmıştır. Tablo IV'teki sınıf dağılımı $3,45$ puanlık farkın dinamik yürüyüşten (`E1: %98,04`, `E2: %98,02`) değil, bireysel kemer eğim açısına duyarlı `SITTING` (`%84,71` $\rightarrow$ `%77,89`) ve `STANDING` (`%87,84` $\rightarrow$ `%80,91`) duruşlarından doğduğunu gösterir.

---

### TABLO II: E1–E7 DENEY KONFİGÜRASYONLARI, SINIFLANDIRMA VE SİSTEM SONUÇLARI (5 TOHUM = 35 KOŞU, ORT. $\pm$ STD)

| Kod | Eğitim Modu | Gizlilik ($\delta=10^{-4}$) | Hedef $\varepsilon$ | Gerçekleşen Maks. $\varepsilon_{k,30}$ | $\bar{\sigma}_k$ [Min–Maks] | Temsil | Test Acc (%) | Macro-F1 (%) | Boyut (KB) | Bellek (KB) | Gecikme (ms) |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **E1** | Merkezi | Yok | $\infty$ | — | — | `FP32` | **$93,47 \pm 1,04$** | **$93,45 \pm 1,04$** | $167,30$ | $327,64$ | $0,342 \pm 0,060$ |
| **E2** | Federatif | Yok | $\infty$ | — | — | `FP32` | **$90,02 \pm 0,78$** | **$90,11 \pm 0,81$** | $167,30$ | $327,64$ | $0,348 \pm 0,059$ |
| **E3** | Federatif | Yok | $\infty$ | — | — | **`INT8`** | **$90,04 \pm 0,83$** | **$90,13 \pm 0,86$** | **$59,80$** | **$189,95$** | $1,488 \pm 0,174$ |
| **E4** | Federatif | Poisson DP | $3,00$ | $2,9983$ | $4,39$ [$4,02$–$4,73$] | `FP32` | **$71,85 \pm 4,78$** | **$68,83 \pm 7,26$** | $167,30$ | $327,64$ | $0,386 \pm 0,028$ |
| **E5** | Federatif | Poisson DP | $3,00$ | $2,9983$ | $4,39$ [$4,02$–$4,73$] | **`INT8`** | **$71,12 \pm 4,57$** | **$67,75 \pm 7,13$** | **$59,80$** | **$189,95$** | $1,625 \pm 0,170$ |
| **E6** | Federatif | Poisson DP | $8,00$ | $7,9945$ | $2,03$ [$1,88$–$2,18$] | `FP32` | **$78,52 \pm 3,46$** | **$77,20 \pm 4,76$** | $167,30$ | $327,64$ | $0,371 \pm 0,024$ |
| **E7** | Federatif | Poisson DP | $8,00$ | $7,9945$ | $2,03$ [$1,88$–$2,18$] | **`INT8`** | **$78,26 \pm 3,42$** | **$76,90 \pm 4,84$** | **$59,80$** | **$189,95$** | $1,591 \pm 0,064$ |

---

Bireysel gizlilik denetiminde ($17$ istemci $\times 5$ tohum $\times 2$ DP rejimi = $170$ kayıt), istemciler yerel pencere sayılarına göre üç Poisson adım grubuna ayrılmıştır: $T_k = 300$ adımlı 4 küçük istemci ($q_k = 0,200$, $\sigma_k = 4,7266 / 2,1765$), $T_k = 360$ adımlı 11 orta istemci ($q_k = 0,167$, $\sigma_k = 4,3359 / 2,0093$) ve $T_k = 420$ adımlı 2 büyük istemci ($q_k = 0,143$, $\sigma_k = 4,0234 / 1,8799$). `170/170` kaydın tamamında yerel güvenlik oranı $1/(n_k\delta) \in [24,51\times, \, 35,59\times]$ aralığında kalmış ve 30. tur sonundaki bireysel bütçeler $\varepsilon_{k,30} \in [2,9912, \, 2,9983] \le 3,00$ (`E4/E5`) ile $\varepsilon_{k,30} \in [7,9939, \, 7,9945] \le 8,00$ (`E6/E7`) sınırlarında sıfır aşımla doğrulanmıştır. Şekil 1'de görüldüğü üzere ılımlı bütçeli `E6` modeli 20–30. turlarda `%80` üzeri doğrulama bandına yakınsayıp testte `%78,52 ± 3,46` doğruluk sağlarken, gürültü varyansının $4,67\times$ büyüdüğü `E4` koşulunda doğruluk `%71,85 ± 4,78` olmuştur; Şekil 1(b)'deki ince min–maks bandı 17 istemci arasında adil bütçe tüketimini doğrular. Ayrıca öğrenme oranı etkisini izole eden 10 koşuluk FP32 kontrol deneyinde (`lr = 0,002` sabit; aynı `maks. ε_{k,30}` değerleriyle), `E4_LR002` (`%61,57 ± 1,18` doğruluk, `%52,94 ± 2,35` Macro-F1; dinamik `%38,67`, statik `%81,94`, sızma `%1,34`) ve `E6_LR002` (`%67,68 ± 4,72` doğruluk, `%62,35 ± 7,35` Macro-F1; dinamik `%47,87`, statik `%85,28`, sızma `%0,67`) belirgin biçimde daha düşük başarım göstermiştir; bu sonuç ayarlı DP öğrenme oranlarının (`0,008` / `0,005`) 30 turda ~`10–11` puan doğruluk ve ~`15–16` puan Macro-F1 kazandırdığını, aynı zamanda statik–dinamik asimetrisinin düşük öğrenme oranında da sürdüğünü ortaya koyar.

![Şekil 1. (a) 30 iletişim turu boyunca 5 tohumluk doğrulama Macro-F1 yakınsama eğrileri ve (b) 17 istemcinin bireysel Rényi DP bütçe bandı.](../figures/fig2_convergence_and_epsilon_curves.png)

### B. Kalibrasyon Gizlilik Denetimi ve `DP` × `INT8` Etkileşimi (RQ2)

Tablo III'te sunulan 45 dönüşümlük kalibrasyon denetimi, statik aktivasyon kalibrasyonunu gizli $\mathcal{D}_{\text{train}}$ yerine 4 kişilik ayrık $\mathcal{D}_{\text{val}}$ vekil kümesine (`val_proxy`) taşımanın hem $\Delta\varepsilon_{\text{PTQ}} = 0$ saf son işleme garantisini sağladığını hem de tanısal `train_private` kalibrasyonuna kıyasla eşdeğer veya hafifçe yüksek doğruluk verdiğini kanıtlamaktadır. Hiçbir insan verisi kullanmayan sentetik $\mathcal{N}(0,1)$ kalibrasyonu dahi Z-skor normalizasyonu ve `GroupNorm` kararlılığı sayesinde aynı bandı korumuştur. Şekil 2'de `FP32` ve `INT8` eğrilerinin üç gizlilik rejiminde birbirine çok yakın seyretmesi, 8-bit nicemlemenin DP gürültüsüyle yıkıcı hata birikimi yaratmadığını göstermektedir. Aynı 5 tohum ($n=5$, $\text{sd}=4$, $t_{0,975,4}=2,776$) üzerinden hesaplanan eşleştirilmiş `INT8 − FP32` farkları ve %95 güven aralıkları (GA) şöyledir: `E3 − E2` (DP yok) için doğrulukta $+0,014 \pm 0,066$ puan (%95 GA: $[-0,068, \, +0,096]$, $p = 0,659$) ve Macro-F1'de $+0,012 \pm 0,064$ puan (%95 GA: $[-0,067, \, +0,091]$, $p = 0,696$) ile istatistiksel olarak anlamlı fark yoktur; `E7 − E6` ($\varepsilon_{\text{hedef}} = 8,0$) için doğrulukta $-0,266 \pm 0,550$ puan (%95 GA: $[-0,948, \, +0,416]$, $p = 0,340$) ve Macro-F1'de $-0,304 \pm 0,647$ puan (%95 GA: $[-1,108, \, +0,500]$, $p = 0,353$) ile benzer biçimde anlamlı fark saptanmamıştır; yalnızca sıkı gizlilik koşulu `E5 − E4` ($\varepsilon_{\text{hedef}} = 3,0$) için beş tohumun tamamında küçük ancak istatistiksel olarak anlamlı bir düşüş gözlenmiştir (doğruluk: $-0,728 \pm 0,336$ puan, %95 GA: $[-1,146, \, -0,310]$, $p = 0,008$; Macro-F1: $-1,072 \pm 0,369$ puan, %95 GA: $[-1,530, \, -0,614]$, $p = 0,003$). Küçük örneklem boyutu ($n=5$) nedeniyle bu güven aralıkları ihtiyatla yorumlanmalı; ancak sıkı DP'deki kaybın büyüklüğü pratikte ~1 puan bandıyla sınırlı kalmıştır.

---

### TABLO III: STATİK INT8 KALİBRASYON PROTOKOLÜ DENETİMİ (5 TOHUM, TEST ACC %)

| Kalibrasyon Protokolü | Gizli $\mathcal{D}_{\text{train}}$ | $\Delta\varepsilon_{\text{PTQ}}$ | `E3` (DP Yok) | `E5` ($\varepsilon_1=3,0$) | `E7` ($\varepsilon_2=8,0$) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`val_proxy` (Önerilen)** | **Hayır** | **$0$** | **$90,04$** (+0,02) | **$71,12$** (-0,73) | **$78,26$** (-0,26) |
| `data_free_gaussian` | Hayır | $0$ | $90,06$ (+0,04) | $71,10$ (-0,75) | $77,75$ (-0,78) |
| `train_private` (Tanısal) | Evet | Riskli | $90,02$ (0,00) | $70,97$ (-0,88) | $78,20$ (-0,32) |

---

![Şekil 2. Gizlilik rejimleri boyunca FP32 ve saf son işleme garantili INT8 PTQ modellerin (a) Test Accuracy ve (b) Test Macro-F1 etkileşim eğrileri.](../figures/fig3_dp_quantization_interaction.png)

### C. Uç Cihaz Kaynak Verimliliği ve Dinamik–Statik Karmaşıklık Analizi (RQ3)

Tablo II'de görüldüğü üzere statik `INT8` dönüşümü tüm rejimlerde disk boyutunu `167,30 KB`'dan `59,80 KB`'a (`2,80×` küçülme; `~19 KB` `GroupNorm` ve ölçek meta verisi) ve tepe çıkarım belleğini `327,64 KB`'dan `189,95 KB`'a (`%42,0` tasarruf) indirmiştir. Buna karşılık, mevcut masaüstü CPU ortamında (`8` thread, `PyTorch onednn`) `GroupNorm` etrafındaki `DeQuantStub`/`QuantStub` köprüleri nedeniyle tekil pencere gecikmesi düşmemiş, aksine **`~0,36 ms`'den `~1,55 ms`'ye yaklaşık `4,3×` artmıştır**. Yine de bu süre gerçek zamanlı `1.280 ms` karar aralığının yalnızca **`%0,12`'sidir**.

---

### TABLO IV: SINIF BAZLI F1 SKORLARI VE DİNAMİK / STATİK BLOK KARMAŞIKLIK ANALİZİ (%, 5 TOHUM ORT. $\pm$ STD)

| Kod | `WALKING` | `UPSTAIRS` | `DOWNSTAIRS` | `SITTING` | `STANDING` | `LAYING` | Dinamik Recall | Statik Recall | Çapraz Sızma |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **E1** | $98,04 \pm 0,97$ | $95,40 \pm 1,84$ | $94,93 \pm 1,73$ | $84,71 \pm 1,67$ | $87,84 \pm 2,69$ | $99,80 \pm 0,20$ | **$96,55 \pm 1,01$** | **$90,73 \pm 1,57$** | $0,38$ |
| **E2** | $98,02 \pm 1,46$ | $92,37 \pm 1,21$ | $93,53 \pm 2,09$ | $77,89 \pm 1,31$ | $80,91 \pm 0,71$ | $97,96 \pm 1,18$ | **$95,61 \pm 1,31$** | **$85,05 \pm 0,32$** | $1,03$ |
| **E3** | $98,00 \pm 1,44$ | $92,37 \pm 1,20$ | $93,53 \pm 2,09$ | $77,95 \pm 1,43$ | $80,96 \pm 0,83$ | $97,94 \pm 1,18$ | **$95,61 \pm 1,31$** | **$85,08 \pm 0,42$** | $1,04$ |
| **E4** | $59,54 \pm 4,49$ | $54,65 \pm 25,79$ | $42,71 \pm 26,02$ | $75,57 \pm 1,52$ | $80,72 \pm 0,97$ | $99,76 \pm 0,19$ | **$56,16 \pm 9,92$** | **$85,80 \pm 0,84$** | **$0,84$** |
| **E5** | $59,36 \pm 3,83$ | $51,95 \pm 26,36$ | $39,03 \pm 24,53$ | $75,75 \pm 1,39$ | $80,67 \pm 0,90$ | $99,78 \pm 0,19$ | **$54,62 \pm 9,56$** | **$85,80 \pm 0,73$** | **$0,82$** |
| **E6** | $65,69 \pm 6,48$ | $75,74 \pm 5,44$ | $66,80 \pm 22,87$ | $75,80 \pm 1,66$ | $80,39 \pm 1,07$ | $98,80 \pm 1,37$ | **$70,84 \pm 6,66$** | **$85,35 \pm 1,25$** | **$1,47$** |
| **E7** | $65,50 \pm 5,08$ | $75,06 \pm 6,85$ | $65,84 \pm 23,89$ | $75,81 \pm 1,72$ | $80,36 \pm 1,09$ | $98,82 \pm 1,35$ | **$70,30 \pm 6,73$** | **$85,33 \pm 1,24$** | **$1,44$** |

---

![Şekil 3. E1–E7 koşulları için 5 tohum birleştirilmiş (14.735 tahmin/koşul) satır-normalize (%) 6×6 karmaşıklık matrisleri ve dinamik (kırmızı 3×3) ile statik (yeşil 3×3) blok duyarlılık özeti.](../figures/fig5_confusion_matrices_E1_E7.png)

Tablo IV ve Şekil 3'teki birleştirilmiş karmaşıklık matrisleri, DP gürültüsünün seçici yapısını açıkça ortaya koymaktadır. Yeşil `3×3` statik duruş bloğunda (`SITTING`, `STANDING`, `LAYING`) doğru tanıma oranı `E2`'de `%85,05 ± 0,32` iken `E6`'da `%85,35 ± 1,25` ve en sıkı DP koşulu `E4`'te ($\varepsilon_1 = 3,0$) **`%85,80 ± 0,84`** (`LAYING: %99,76`) olarak sabit kalmıştır; statik iç karışmanın (`%13,46`) neredeyse tamamı `SITTING`–`STANDING` geçişidir. Kırmızı `3×3` dinamik blokta ise doğru tanıma `E2`'de `%95,61` iken `E6`'da `%70,84`'e ve `E4`'te `%56,16`'ya gerilemektedir. Ancak bloklar arası çapraz sızma her koşulda `< %1,5` (`E4`: `%0,95` dinamik $\rightarrow$ statik, `%0,74` statik $\rightarrow$ dinamik; ortalama `%0,84`) düzeyindedir; yani DP kaynaklı dinamik hatanın **`%97,8`'i (`42,88 / 43,83`)** düz yürüme, merdiven çıkma ve merdiven inme sınıflarının kendi içindedir.

### D. Normalizasyon Duyarlılık Analizi (Sensitivity Analysis)

Ana deney düzenindeki `train-only Z-score` normalizasyonunun yalnızca 17 eğitim katılımcısından hesaplandığı (`max |Δ| = 0,0`, doğrulama ve test kümeleriyle sıfır ortak katılımcı) doğrulandıktan sonra, eğitim verisinden tamamen bağımsız sabit normalizasyonla (`mean = 0,0`, `std = 1,0`; ham fiziksel `g` ve `rad/s` birimleri) `E4_FIXNORM` ve `E6_FIXNORM` koşulları 5'er tohumla (`10` FP32 koşu) karşılaştırılmıştır. Ham veri kullanımında `E4`'te test doğruluğu `%71,85 ± 4,78`'den `%64,48 ± 1,45`'e (eşleştirilmiş fark: `-7,37 ± 3,62` puan, %95 GA `[-11,87, -2,87]`, `p = 0,0104`; Macro-F1: `%68,83 → %61,53`), `E6`'da ise `%78,52 ± 3,46`'dan `%67,16 ± 2,04`'e (`-11,36 ± 1,61` puan, %95 GA `[-13,36, -9,36]`, `p = 0,0001`; Macro-F1: `%77,20 → %65,13`) gerilemiş; bloklar arası ortalama çapraz sızma da `E4`'te `%0,85 → %4,74` ve `E6`'da `%1,49 → %7,11` düzeyine yükselmiştir. Aktivite bazında en belirgin düşüş dinamik sınıflarda gözlenmiştir (`E6` recall: `DOWNSTAIRS` `%70,6 → %33,5`, `UPSTAIRS` `%75,5 → %56,3`, `WALKING` `%66,6 → %54,1`; `E4` recall: `WALKING` `%82,0 → %63,4`, `DOWNSTAIRS` `%34,7 → %21,8`, `UPSTAIRS` `%48,1 → %39,1`, `LAYING` `%99,9 → %94,7`). Temsili tek tohum (`seed = 42`, `C = 2,0`) üzerinde yapılan gradyan kırpma teşhisi, ham veride hem genel kırpma oranlarının hem de tekil gradyan normlarının daha yüksek olduğunu göstermiştir (`E4`: `%81,89 → %86,80`, son 5 tur `%63,28 → %75,56`, ort. norm `555,56 → 765,28`; `E6`: `%69,73 → %72,46`, son 5 tur `%54,72 → %56,27`, ort. norm `548,20 → 862,52`). Bu bulgular, kanal ölçeklerindeki farklılıkların DP kırpma ve gürültü mekanizmasını etkilemiş olabileceğine işaret eden **olası bir açıklama** olarak değerlendirilmiştir.
