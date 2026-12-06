# IV. DENEYSEL KURULUM (EXPERIMENTAL SETUP)

Önerilen `FedHAR-Q` çerçevesinin araştırma sorularını (**RQ1–RQ3**) yansız, şeffaf ve yeniden üretilebilir biçimde yanıtlayabilmesi için tüm deney koşulları sabit bir yazılım/donanım ortamında, kontrollü bir deney matrisi ve standartlaştırılmış ölçüm protokolü altında yürütülmüştür.

---

### A. Donanım ve Yazılım Çalıştırma Ortamı

Tüm merkezi eğitim, federatif istemci-sunucu simülasyonları, diferansiyel gizlilik muhasebesi ve `INT8` çıkarım ölçümleri; 8 fiziksel / 16 mantıksal çekirdekli `Intel64 (x86_64)` işlemci ve `16 GB RAM` donanımına sahip bilgisayar ortamında tekil işlemci (`CPU`) yürütme birimi üzerinde gerçekleştirilmiştir. Kayan noktalı (`FP32`) ve tamsayı kuantize (`INT8`) modeller arasında adil bir çıkarım gecikmesi ve bellek karşılaştırması yapılabilmesi amacıyla tüm değerlendirmelerde GPU hızlandırması devre dışı bırakılarak aynı `CPU` ortamı kullanılmıştır. Fiziksel bir harici güç/akım ölçer donanımı kullanılmadığından, bilimsel sınırlar gereği çalışmada doğrudan enerji veya batarya tüketimi iddiasında bulunulmamış; kaynak verimliliği nesnel olarak model boyutu, tepe bellek ayak izi ve çıkarım gecikmesi üzerinden değerlendirilmiştir.

Yazılım altyapısı `Python 3.13.7` çalışma zamanı üzerinde yapılandırılmıştır:
* **Derin Öğrenme ve Kuantizasyon:** Sinir ağı modellemesi, yerel optimizasyon ve `onednn` arka ucu (*backend*) tabanlı eğitim sonrası statik `INT8` kuantizasyon işlemleri için `PyTorch 2.12.0+cpu` (`torch.ao.quantization`) kullanılmıştır.
* **Federatif Öğrenme Simülasyonu:** Dağıtık istemci yaşam döngüsü (`NumPyClient`) ve sunucu tarafı ağırlıklı model birleştirme (`FedAvg`) süreçleri **Flower (`flwr 1.43.0`)** çerçevesi [8] üzerinde kurgulanmıştır.
* **Diferansiyel Gizlilik ve Muhasebe:** Örnek bazlı vektörize gradyan hesabı (`GradSampleModule`), kırpılmış gürültülü optimizasyon (`DPOptimizer`) ve Rényi DP bütçe takibi (`RDPAccountant`) işlemleri **Opacus (`1.6.0`)** kütüphanesi [12] ile gerçekleştirilmiştir.
* **Veri İşleme ve Değerlendirme:** Sinyal ön işleme ve sınıflandırma ölçütlerinin hesabında `NumPy 2.2.6` ve `Scikit-Learn 1.6.1` kullanılmıştır.

---

### B. Deney Matrisi (`E1`–`E7`), Hiperparametreler ve Tekrarlanabilirlik

Diferansiyel gizlilik ve `INT8` kuantizasyonun tekil ve birleşik etkilerini izole edebilmek amacıyla Tablo III'te özetlenen **yedi çekirdek deney koşulu (`E1`–`E7`)** tasarlanmıştır:

1. **Merkezi Üst Sınır (`E1`):** 17 eğitim katılımcısının birleştirilmiş verisi ($N_{\text{train}} = 5.879$ pencere) üzerinde gizlilik gürültüsü olmaksızın $30$ epoch boyunca `Adam` ($\eta = 0,001$, ağırlık çürümesi $\lambda = 10^{-4}$, mini-yığın boyutu $|\mathcal{B}| = 64$) ile eğitilen `FP32` referans modelidir.
2. **Gizliliksiz Federatif Temel Modeller (`E2` ve `E3`):** $K = 17$ istemcinin tam katılımla (`fraction_fit = 1,0`) $R = 30$ iletişim turu boyunca ve her turda $E = 2$ yerel epoch (`Adam`, $\eta = 0,002$, $|\mathcal{B}| = 64$) eğitildiği `FP32` federatif model (**`E2`**) ile bu modelin `PTQ` ile `INT8` uzayına dönüştürülmüş halidir (**`E3`**).
3. **Sıkı Diferansiyel Gizlilik Koşulları (`E4` ve `E5`, $\varepsilon_1 = 3,0$):** Aynı 17 istemcili ve 30 turluk federatif yapıda, örnek bazlı maksimum gradyan kırpma eşiği $C = 2,0$ ve hedef hata olasılığı $\delta = 10^{-4} < 1 / N_{\text{train}}$ ($1/5.879 \approx 1,7 \times 10^{-4}$) sabitlenerek $30.$ tur sonunda sıkı gizlilik hedefi $\varepsilon_1 = 3,0$'a ulaşacak biçimde kalibre edilen ortalama gürültü çarpanı $\sigma = 4,3911$ ($\eta_{\text{DP}} = 0,008$) ile eğitilen `FP32` model (**`E4`**) ve onun `INT8` kuantize karşılığıdır (**`E5`**).
4. **Esnek/Orta Diferansiyel Gizlilik Koşulları (`E6` ve `E7`, $\varepsilon_2 = 8,0$):** Aynı kırpma ve $\delta = 10^{-4}$ parametreleri altında, daha ılımlı gizlilik bütçesi olan $\varepsilon_2 = 8,0$ hedefini tam $30.$ tur sonunda sağlayan $\sigma = 2,0334$ gürültü çarpanı ($\eta_{\text{DP}} = 0,005$) ile eğitilen `FP32` model (**`E6`**) ve onun `INT8` kuantize karşılığıdır (**`E7`**).

---

### TABLO III: DENEY MATRİSİ (`E1`–`E7`) VE HİPERPARAMETRE KONFİGÜRASYONU

| Deney Kodu | Eğitim Modu | Gizlilik Mekanizması | Hedef $\varepsilon$ ($\delta = 10^{-4}$) | Kalibre $\sigma$ | Kırpma Eşiği ($C$) | Model Temsili | İstemci ($K$) / Tur ($R$) / Yerel Epoch ($E$) | Öğrenme Oranı ($\eta$) |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`E1`** | Merkezi | Yok | $\infty$ | — | — | `FP32` | Merkezi / $30$ Epoch / — | $0,001$ |
| **`E2`** | Federatif (`FedAvg`) | Yok | $\infty$ | — | — | `FP32` | $17$ / $30$ / $2$ | $0,002$ |
| **`E3`** | Federatif (`FedAvg`) | Yok | $\infty$ | — | — | **`INT8` (`PTQ`)** | `E2` Küresel Modelinden Türetilen | — |
| **`E4`** | Federatif (`FedAvg`) | `DP-SGD` (`RDP`) | $\varepsilon_1 = 3,0$ | $4,3911$ | $2,0$ | `FP32` | $17$ / $30$ / $2$ | $0,008$ |
| **`E5`** | Federatif (`FedAvg`) | `DP-SGD` (`RDP`) | $\varepsilon_1 = 3,0$ | $4,3911$ | $2,0$ | **`INT8` (`PTQ`)** | `E4` Küresel Modelinden Türetilen | — |
| **`E6`** | Federatif (`FedAvg`) | `DP-SGD` (`RDP`) | $\varepsilon_2 = 8,0$ | $2,0334$ | $2,0$ | `FP32` | $17$ / $30$ / $2$ | $0,005$ |
| **`E7`** | Federatif (`FedAvg`) | `DP-SGD` (`RDP`) | $\varepsilon_2 = 8,0$ | $2,0334$ | $2,0$ | **`INT8` (`PTQ`)** | `E6` Küresel Modelinden Türetilen | — |

---

**Model Seçimi, Kalibrasyon ve Çoklu Tohum Protokolü:**  
Hiçbir deney koşulunda 9 kişilik test kümesi ($\mathcal{D}_{\text{test}}$, $2.947$ pencere) model seçimi veya erken durdurma amacıyla kullanılmamıştır. Her eğitim koşusunda (merkezi epoch'lar veya federatif turlar boyunca) 4 kişilik doğrulama kümesi ($\mathcal{D}_{\text{val}}$, $1.473$ pencere) üzerinde en yüksek *Doğrulama Macro-F1* değerini üreten model ağırlıkları seçilmiştir. `E3`, `E5` ve `E7` koşullarındaki statik `INT8` aktivasyon kalibrasyonu ise yalnızca eğitim kümesinden ($\mathcal{D}_{\text{train}}$) çekilen $20$ mini-yığın ($20 \times 64 = 1.280$ pencere) ile gerçekleştirilmiştir. Rastgele ağırlık ilklendirmesi, veri karıştırma sırası ve `DP-SGD` Gauss gürültü örneklemesinden kaynaklanan stokastik varyansı ölçebilmek amacıyla yedi deney koşulunun tamamı **üç farklı rastgele tohumla ($\text{seed} \in \{42, 123, 999\}$)** bağımsız olarak çalıştırılmış; toplam **$7 \times 3 = 21$ deney koşusunun** sonuçları ortalama $\pm$ standart sapma ($\mu \pm s$) olarak raporlanmıştır.

---

### C. Değerlendirme ve Sistem Performans Ölçütleri

Eğitilen ve kuantize edilen tüm modeller dokunulmamış 9 kişilik test kümesi üzerinde iki grup ölçütle değerlendirilmiştir:

1. **Sınıflandırma Başarım Ölçütleri:** Genel doğru sınıflandırma yüzdesi (**Accuracy, %**), altı aktivite sınıfı arasındaki örnek sayısı farklılıklarından etkilenmeyen ağırlıksız **Macro-F1 (%)** skoru, her bir aktivite sınıfı için ayrı F1 yüzdeleri ve $6 \times 6$ karmaşıklık matrisi (*Confusion Matrix*) hesaplanmıştır.
2. **Kaynak Kullanımı ve Dağıtık Sistem Ölçütleri:**
   * **Model Disk Boyutu (KB):** Serileştirilmiş PyTorch model ağırlık dosyasının (`.pt`) disk üzerinde kapladığı gerçek boyut Kilobayt (`KB`) cinsinden ölçülmüştür.
   * **Tepe Çıkarım Belleği (*Peak Inference Footprint*, KB):** Modelin statik parametre belleği ile ileri yayılım kancaları (*forward hooks*) üzerinden kaydedilen ara katman aktivasyon tensörlerinin toplam bellek ayak izi (`KB`) olarak hesaplanmıştır (`FP32` tensörlerde eleman başına $4\text{ bayt}$, `INT8` kuantize tensörlerde $1\text{ bayt}$).
   * **Çıkarım Gecikmesi (*Inference Latency*, ms):** Giyilebilir bir sensörden akan gerçek zamanlı tekil pencere çıkarımını temsil etmek üzere `batch_size = 1` ($1 \times 9 \times 128$) girdisiyle işletim sistemi önbellek etkilerini gidermek için önce $50$ ısınma (*warm-up*) turu koşturulmuş; ardından yüksek çözünürlüklü sayaçla (`perf_counter`) $500$ ardışık çıkarımın ortalama ve standart sapma süreleri milisaniye (`ms`) cinsinden kaydedilmiştir.
   * **Federatif İletişim Yükü (MB):** Her federatif turda sunucunun $K = 17$ istemciye küresel ağırlıkları göndermesi (*downlink*) ve $17$ istemciden güncellenmiş yerel ağırlıkları alması (*uplink*) sırasında ağ üzerinden aktarılan toplam parametre verisi aşağıdaki eşitlikle hesaplanmıştır:
     $$\text{Toplam İletişim (MB)} = \frac{R \times K \times 2 \times B_{\text{model}}}{1024^2} \tag{8}$$
     Burada $B_{\text{model}}$, tek bir model transferindeki ham parametre bayt büyüklüğünü ($41.286 \times 4\text{ bayt} = 161,27\text{ KB}$) ifade etmektedir.
