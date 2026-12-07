# V. DENEYSEL SONUÇLAR (EXPERIMENTAL RESULTS)

Bu bölümde, yedi çekirdek deney koşulunun (`E1`–`E7`) üç farklı rastgele tohum ($\text{seed} \in \{42, 123, 999\}$, toplam $21$ bağımsız koşu) altında 9 kişilik dokunulmamış test kümesi ($\mathcal{D}_{\text{test}}$, $2.947$ pencere) üzerinde ürettiği sınıflandırma ve sistem performansı bulguları sunulmaktadır. Tüm koşullara ait nicel sonuçlar Tablo IV'te, altı aktivite sınıfı bazındaki ayrıntılı F1 skorları ise Tablo V'te özetlenmiştir.

---

### A. Merkezi ve Federatif Temel Modellerin Karşılaştırması (`E1` vs. `E2`)

Tablo IV ve Şekil 1 incelendiğinde, 17 eğitim katılımcısının verisini tek bir merkezde birleştirerek eğitilen üst sınır referans modeli **`E1` (Merkezi `FP32`)**, test kümesi üzerinde **`%93,67 ± 0,65` Accuracy** ve **`%93,62 ± 0,69` Macro-F1** başarımına ulaşmıştır. Ham sensör verisini merkezileştirmeden 17 katılımcının her birini bağımsız birer istemci olarak modelleyen **`E2` (Federatif `FedAvg`, `FP32`)** koşulu ise aynı test protokolünde **`%90,02 ± 0,74` Accuracy** ve **`%90,10 ± 0,76` Macro-F1** elde etmiştir. Her iki temel modelde de tohumlar arası standart sapmanın `%0,8`'in altında kalması, önerilen `GroupNorm` tabanlı hafif `FedHAR1DCNN` mimarisinin hem merkezi hem de dağıtık kurguda yüksek kararlılıkla yakınsadığını göstermektedir.

---

### TABLO IV: UCI HAR TEST KÜMESİ ÜZERİNDE `E1`–`E7` DENEY MATRİSİNİN SINIFLANDIRMA VE SİSTEM PERFORMANSI SONUÇLARI (3 TOHUM ORTALAMA $\pm$ STD)

| Kod | Eğitim Modu | Gizlilik Mekanizması | Harcanan $\varepsilon$ ($\delta = 10^{-4}$) | $\sigma$ | Temsil | Test Accuracy (%) | Test Macro-F1 (%) | Model Boyutu (KB) | Tepe Bellek (KB) | Çıkarım Gecikmesi (ms) | FL İletişim (MB) |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`E1`** | Merkezi | Yok | $\infty$ | — | `FP32` | **$93,67 \pm 0,65$** | **$93,62 \pm 0,69$** | $167,29$ | $327,64$ | $0,287 \pm 0,063$ | $0,00$ |
| **`E2`** | Federatif (`FedAvg`) | Yok | $\infty$ | — | `FP32` | **$90,02 \pm 0,74$** | **$90,10 \pm 0,76$** | $167,29$ | $327,64$ | $0,299 \pm 0,040$ | $160,64$ |
| **`E3`** | Federatif (`FedAvg`) | Yok | $\infty$ | — | **`INT8`** | **$89,97 \pm 0,79$** | **$90,05 \pm 0,81$** | **$59,78$** | **$189,95$** | $1,348 \pm 0,101$ | $160,64$ |
| **`E4`** | Federatif (`FedAvg`) | `DP-SGD` ($\varepsilon_1 = 3,0$) | $3,00$ | $4,39$ | `FP32` | **$70,92 \pm 7,55$** | **$68,91 \pm 8,62$** | $167,29$ | $327,64$ | $0,304 \pm 0,059$ | $160,64$ |
| **`E5`** | Federatif (`FedAvg`) | `DP-SGD` ($\varepsilon_1 = 3,0$) | $3,00$ | $4,39$ | **`INT8`** | **$70,41 \pm 7,23$** | **$68,19 \pm 8,26$** | **$59,78$** | **$189,95$** | $1,346 \pm 0,144$ | $160,64$ |
| **`E6`** | Federatif (`FedAvg`) | `DP-SGD` ($\varepsilon_2 = 8,0$) | $7,99$ | $2,03$ | `FP32` | **$81,23 \pm 3,22$** | **$80,91 \pm 3,24$** | $167,29$ | $327,64$ | $0,293 \pm 0,043$ | $160,64$ |
| **`E7`** | Federatif (`FedAvg`) | `DP-SGD` ($\varepsilon_2 = 8,0$) | $7,99$ | $2,03$ | **`INT8`** | **$81,34 \pm 2,99$** | **$81,05 \pm 2,99$** | **$59,78$** | **$189,95$** | $1,292 \pm 0,184$ | $160,64$ |

---

![Şekil 1. E1–E7 deney koşullarında Test Accuracy ve Macro-F1 karşılaştırması (3 tohum ortalama ± standart sapma).](../figures/fig1_accuracy_f1_comparison.png)

Merkezi model (`E1`) ile gizliliksiz federatif model (`E2`) arasındaki $3,65$ puanlık doğruluk farkının kaynağı Tablo V'teki sınıf bazlı sonuçlarda açıkça görülmektedir: Dinamik aktivitelerde (`WALKING: %97,97`, `WALKING_UPSTAIRS: %92,72`, `WALKING_DOWNSTAIRS: %93,35`) ve yatay uzanma duruşunda (`LAYING: %98,48`) federatif model merkezi modelle eşdeğer başarım sergilerken; fark büyük ölçüde katılımcılar arası kemer eğim açısı heterojenliğine (*Non-IID*) duyarlı olan `SITTING` (`%85,21` $\rightarrow$ `%77,42`) ve `STANDING` (`%89,00` $\rightarrow$ `%80,63`) sınıflarından kaynaklanmaktadır. İletişim maliyeti açısından `E2` modeli tur başına $5,355\text{ MB}$ olmak üzere $30$ tur sonunda toplam **$160,64\text{ MB}$** parametre trafiği üretmiştir.

---

### B. Diferansiyel Gizliliğin Doğruluk ve Yakınsama Üzerindeki Etkisi (`E4` ve `E6` — RQ1)

Federatif öğrenme sürecine örnek düzeyi `DP-SGD` eklendiğinde (**RQ1**), gizlilik bütçesi ile model başarımı arasında belirgin ve doğrusal olmayan bir ödünleşim gözlemlenmiştir. Esnek/orta gizlilik bütçesini temsil eden **`E6` ($\varepsilon_2 = 8,0, \delta = 10^{-4}$)** koşulunda kalibre edilen gürültü çarpanı $\sigma = 2,0334$ olup $30.$ tur sonunda harcanan kümülatif gizlilik bütçesi tam olarak $\varepsilon = 7,99$ olarak gerçekleşmiştir. Bu rejimde model **`%81,23 ± 3,22` Accuracy** ve **`%80,91 ± 3,24` Macro-F1** değerlerine ulaşarak gürültüsüz federatif modele (`E2`) kıyasla $8,79$ puanlık bir gizlilik bedeli karşılığında dengeli bir tanıma performansı korumuştur.

Buna karşın gizlilik bütçesi **`E4` ($\varepsilon_1 = 3,0, \delta = 10^{-4}$)** düzeyine sıkılaştırıldığında, gerekli Gauss gürültü çarpanı $\sigma = 4,3911$'e (gürültü varyansı $\sigma^2$ bakımından `E6`'nın yaklaşık $4,67$ katına) yükselmiş ve $30.$ tur sonunda harcanan bütçe $\varepsilon = 3,00$ olmuştur. Bu yüksek gürültü enjeksiyonu test doğruluğunu **`%70,92 ± 7,55`** (`Macro-F1: %68,91 ± 8,62`) seviyesine düşürmüş ve tohumlar arası standart sapmayı $\pm 0,74$'ten $\pm 7,55$'e genişletmiştir.

![Şekil 2. (a) Federatif iletişim turları boyunca doğrulama Macro-F1 yakınsama eğrileri ve (b) RDPAccountant üzerinden kümülatif gizlilik bütçesi (ε) artışı.](../figures/fig2_convergence_and_epsilon_curves.png)

Şekil 2(a)'daki yakınsama eğrileri incelendiğinde, gizliliksiz `E2` modelinin ilk $5$ tur içinde `%96` üzerinde doğrulama Macro-F1 değerine ulaşıp yatay seyrettiği; buna karşın `E6` ($\varepsilon_2 = 8,0$) modelinin gürültülü gradyanlar altında ilk $15$ turda kademeli bir öznitelik öğrenimi gerçekleştirdikten sonra $20$–$30.$ turlar arasında `%85`–`%90` doğrulama bandına yükseldiği görülmektedir. `E4` ($\varepsilon_1 = 3,0$) ise daha yavaş ve yüksek varyanslı bir yakınsama sergilemektedir. Şekil 2(b), Rényi DP muhasebecisinin (`RDPAccountant`) kümülatif $\varepsilon$ artışını alt-doğrusal (*sub-linear*) biçimde sınırladığını ve her iki koşulun da $30.$ turda hedef gizlilik eşiklerine ($\varepsilon_1 = 3,0$ ve $\varepsilon_2 = 8,0$) tam isabetle ulaştığını doğrulamaktadır.

---

### C. `INT8` Kuantizasyon ve Diferansiyel Gizlilik Etkileşimi (`E3`, `E5`, `E7` — RQ2)

Çalışmanın ikinci temel sorusu olan `FP32` $\rightarrow$ `INT8` eğitim sonrası statik kuantizasyonun gizliliksiz ve diferansiyel gizlilikli modellerde farklı davranıp davranmadığı (**RQ2**), Şekil 3'teki etkileşim grafiğinde gösterilmiştir. Elde edilen sonuçlar üç gizlilik rejiminin tamamında dikkat çekici bir tutarlılık ortaya koymaktadır:

* **Gizliliksiz Rejim (`E2` $\rightarrow$ `E3`):** `FP32` federatif model `INT8` uzayına dönüştürüldüğünde ortalama Test Accuracy `%90,02`'den `%89,97`'ye ($\Delta\text{Acc} = -0,05$ puan), Macro-F1 ise `%90,10`'dan `%90,05`'e ($\Delta\text{F1} = -0,05$ puan) değişerek neredeyse kayıpsız kalmıştır.
* **Esnek DP Rejimi (`E6` $\rightarrow$ `E7`, $\varepsilon_2 = 8,0$):** `DP-SGD` gürültüsüyle eğitilmiş `E6` modeli `INT8` formatına kuantize edildiğinde (`E7`), doğrulukta düşüş yaşanmamış; aksine ortalama Test Accuracy `%81,23`'ten **`%81,34`'e ($\Delta\text{Acc} = +0,11$ puan)**, Macro-F1 ise `%80,91`'den **`%81,05`'e ($\Delta\text{F1} = +0,14$ puan)** yükselmiş ve tohumlar arası standart sapma $\pm 3,22$'den $\pm 2,99$'a gerilemiştir.
* **Sıkı DP Rejimi (`E4` $\rightarrow$ `E5`, $\varepsilon_1 = 3,0$):** Yüksek gürültülü `E4` modelinin kuantizasyonunda (`E5`) dahi doğruluk farkı yalnızca $\Delta\text{Acc} = -0,51$ puan (`%70,92` $\rightarrow$ `%70,41`) düzeyinde sınırlı kalmıştır.

![Şekil 3. Farklı gizlilik rejimlerinde FP32 ve INT8 PTQ modellerin (a) Test Accuracy ve (b) Test Macro-F1 etkileşim eğrileri.](../figures/fig3_dp_quantization_interaction.png)

Şekil 3(a) ve 3(b)'de `FP32` (düz çizgi) ve `INT8` (kesikli çizgi) profillerinin tüm gizlilik rejimleri boyunca üst üste çakışması, 8-bit ağırlık ve aktivasyon ayrıklaştırmasının diferansiyel gizlilik gürültüsüyle birleştiğinde yıkıcı bir hata birikimine yol açmadığını deneysel olarak kanıtlamaktadır.

---

### D. Kaynak Verimliliği ve Aktivite Sınıfı Bazında Başarım Analizi (**RQ3**)

Uç cihaz dağıtımı perspektifinden model boyutu, bellek kullanımı ve çıkarım gecikmesi ölçütleri (**RQ3**) Tablo IV ve Şekil 4(a)'da karşılaştırılmıştır. Eğitim sonrası statik `INT8` kuantizasyonu (`E3, E5, E7`), serileştirilmiş model disk boyutunu tüm koşullarda **`167,29 KB`'dan `59,78 KB`'a indirerek `2,80 kat` (`%64,3`) sıkıştırma** sağlamıştır (`Conv1d` ve `Linear` ağırlık tensörlerinde $4,0\times$ daralma gerçekleşirken, kalan `~19 KB` `GroupNorm` parametreleri ve ölçek/sıfır noktası meta verilerinden oluşmaktadır). Benzer biçimde, ileri yayılım sırasındaki tepe çıkarım belleği **`327,64 KB`'dan `189,95 KB`'a düşerek `%42,0` bellek tasarrufu** üretmiştir. Tekil pencere (`1 × 9 × 128`) CPU çıkarım gecikmesi `FP32` modellerde ortalama `0,29`–`0,30 ms`, hibrit `GroupNorm` geçiş kancaları içeren `INT8` modellerde ise `1,29`–`1,35 ms` olarak ölçülmüştür; her iki değer de `2.560 ms`'lik gerçek zamanlı sensör penceresi süresinin binde birinin altındadır.

---

### TABLO V: ALTI AKTİVİTE SINIFI BAZINDA TEST F1 SKORLARI (%, 3 TOHUM ORTALAMA $\pm$ STD)

| Deney Kodu | Koşul Özeti | `WALKING` | `WALKING_UPSTAIRS` | `WALKING_DOWNSTAIRS` | `SITTING` | `STANDING` | `LAYING` |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`E1`** | Merkezi (`FP32`) | $97,83 \pm 0,92$ | $95,33 \pm 2,27$ | $94,49 \pm 1,90$ | $85,21 \pm 1,56$ | $89,00 \pm 1,98$ | $99,85 \pm 0,19$ |
| **`E2`** | FL, DP Yok (`FP32`) | $97,97 \pm 1,60$ | $92,72 \pm 1,47$ | $93,35 \pm 1,66$ | $77,42 \pm 1,61$ | $80,63 \pm 0,73$ | $98,48 \pm 1,32$ |
| **`E3`** | FL, DP Yok (**`INT8`**) | $97,98 \pm 1,59$ | $92,69 \pm 1,53$ | $93,38 \pm 1,61$ | $77,34 \pm 1,52$ | $80,45 \pm 0,54$ | $98,45 \pm 1,33$ |
| **`E4`** | FL, $\varepsilon_1 = 3,0$ (`FP32`) | $60,47 \pm 10,80$ | $51,08 \pm 24,65$ | $50,94 \pm 20,31$ | $72,93 \pm 6,63$ | $80,38 \pm 0,60$ | $97,63 \pm 0,63$ |
| **`E5`** | FL, $\varepsilon_1 = 3,0$ (**`INT8`**) | $59,95 \pm 9,98$ | $50,27 \pm 25,26$ | $47,97 \pm 19,88$ | $72,94 \pm 6,76$ | $80,39 \pm 0,36$ | $97,63 \pm 0,63$ |
| **`E6`** | FL, $\varepsilon_2 = 8,0$ (`FP32`) | $71,41 \pm 7,83$ | $77,56 \pm 6,59$ | $81,35 \pm 3,14$ | $76,45 \pm 1,88$ | $80,66 \pm 1,07$ | $98,04 \pm 1,15$ |
| **`E7`** | FL, $\varepsilon_2 = 8,0$ (**`INT8`**) | $72,18 \pm 6,99$ | $77,79 \pm 6,21$ | $81,57 \pm 2,52$ | $76,36 \pm 1,55$ | $80,36 \pm 1,05$ | $98,03 \pm 1,22$ |

---

![Şekil 4. (a) Model disk boyutu (KB) ile Test Accuracy (%) ödünleşimi ve (b) altı aktivite sınıfı bazında ortalama F1 ısı haritası.](../figures/fig4_size_tradeoff_and_per_class_f1.png)

Son olarak Tablo V ve Şekil 4(b)'deki ısı haritası, diferansiyel gizlilik gürültüsünün fiziksel aktivite sınıfları üzerinde seçici bir etkiye sahip olduğunu ortaya koymaktadır: Statik duruş sınıfları olan `LAYING` (`%97,63`–`%98,48`), `STANDING` (`%80,36`–`%80,66`) ve `SITTING` (`%72,93`–`%77,42`) en sıkı gizlilik bütçesinde (`E4/E5`, $\varepsilon_1 = 3,0$) dahi yüksek kararlılığını korurken; yüksek frekanslı zamansal adım örüntülerine dayanan üç dinamik yürüyüş alt sınıfı (`WALKING`, `WALKING_UPSTAIRS`, `WALKING_DOWNSTAIRS`) $\varepsilon_1 = 3,0$ gürültüsü altında `%48`–`%60` bandına gerileyip $\varepsilon_2 = 8,0$ (`E6/E7`) rejiminde yeniden `%72`–`%82` bandına toparlanmaktadır.
