# IV. DENEYSEL KURULUM

### A. Donanım ve Yazılım Çalıştırma Ortamı

Tüm merkezi eğitimler, 17 istemcili federatif simülasyonlar, Rényi DP bütçe doğrulamaları ve `INT8` çıkarım ölçümleri; 8 fiziksel / 16 mantıksal çekirdekli `Intel64 (x86_64)` işlemci ve `16 GB RAM` donanımına sahip iş istasyonunda tekil `CPU` üzerinde gerçekleştirilmiştir. `FP32` ve `INT8` modeller arasında adil bir gecikme ve bellek karşılaştırması için GPU hızlandırması devre dışı bırakılmıştır. Harici güç ölçer bağlanmadığından batarya veya miliJoule iddiasında bulunulmamış; kaynak verimliliği disk boyutu, tepe bellek ve çıkarım gecikmesiyle raporlanmıştır. Altyapı `Python 3.13.7` üzerinde `PyTorch 2.12.0+cpu` (`torch.ao.quantization`, `onednn`), `Flower 1.43.0` [8], `Opacus 1.6.0` [12], `NumPy 2.2.6` ve `Scikit-Learn 1.6.1` sürümleriyle yapılandırılmıştır.

### B. Deney Matrisi (`E1`–`E7`), Kalibrasyon Denetimi ve Beş Tohumlu Protokol

Dağıtıklık, gizlilik düzeyi ve statik `INT8` kuantizasyonun etkilerini izole etmek üzere Tablo III'te verilen yedi deney koşulu (`E1`–`E7`) kurulmuştur. Merkezi üst sınır `E1`, 17 eğitim katılımcısının birleştirilmiş verisi ($N_{\text{train}} = 5.879$) üzerinde gürültüsüz $30$ epoch (`Adam`, $\eta = 0,001$, $\lambda = 10^{-4}$, $|\mathcal{B}| = 64$) eğitilen `FP32` referans modelidir. Gizliliksiz federatif çiftte (`E2`, `E3`), $K = 17$ istemci tam katılımla (`fraction_fit = 1,0`) $R = 30$ tur ve tur başına $E = 2$ yerel epoch (`Adam`, $\eta = 0,002$, $|\mathcal{B}| = 64$) eğitilerek `FP32` model (`E2`) üretilmiş ve `val_proxy` protokolüyle `INT8` formatına dönüştürülmüştür (`E3`). Sıkı DP çifti (`E4`, `E5`; $\varepsilon_1 = 3,0$) ve ılımlı DP çifti (`E6`, `E7`; $\varepsilon_2 = 8,0$) koşullarında yerel Poisson `DP-SGD` ($C = 2,0$, $\delta = 10^{-4} \ll 1/n_k$) etkinleştirilerek istemci bazlı $\sigma_k \in [4,0234, \, 4,7266]$ ($\bar{\sigma}_k = 4,39$, $\eta_{\text{DP}} = 0,008$) ve $\sigma_k \in [1,8799, \, 2,1765]$ ($\bar{\sigma}_k = 2,03$, $\eta_{\text{DP}} = 0,005$) çarpanlarıyla `FP32` modeller ve saf son işleme garantili ($\Delta\varepsilon = 0$) `INT8` karşılıkları üretilmiştir.

---

### TABLO III: DENEY MATRİSİ (`E1`–`E7`) VE HİPERPARAMETRE KONFİGÜRASYONU (5 TOHUM = 35 KOŞU)

| Kod | Eğitim Modu | Gizlilik Mekanizması | Hedef $\varepsilon$ ($\delta = 10^{-4}$) | Ortalama $\bar{\sigma}_k$ [Min–Maks] | Kırpma ($C$) | Temsil ve Kalibrasyon | İstemci ($K$) / Tur ($R$) / Epoch ($E$) | Öğrenme Oranı ($\eta$) |
| :---: | :--- | :--- | :---: | :---: | :---: | :--- | :---: | :---: |
| **E1** | Merkezi | Yok | $\infty$ | — | — | `FP32` | Merkezi / $30$ Epoch / — | $0,001$ |
| **E2** | Federatif (`FedAvg`) | Yok | $\infty$ | — | — | `FP32` | $17$ / $30$ / $2$ | $0,002$ |
| **E3** | Federatif (`FedAvg`) | Yok | $\infty$ | — | — | **`INT8` (`val_proxy`)** | `E2`'den Saf Son İşleme | — |
| **E4** | Federatif (`FedAvg`) | Poisson `DP-SGD` (`RDP`) | $\varepsilon_1 = 3,0$ | $4,39$ [$4,02$–$4,73$] | $2,0$ | `FP32` | $17$ / $30$ / $2$ | $0,008$ |
| **E5** | Federatif (`FedAvg`) | Poisson `DP-SGD` (`RDP`) | $\varepsilon_1 = 3,0$ | $4,39$ [$4,02$–$4,73$] | $2,0$ | **`INT8` (`val_proxy`)** | `E4`'ten Saf Son İşleme ($\Delta\varepsilon=0$) | — |
| **E6** | Federatif (`FedAvg`) | Poisson `DP-SGD` (`RDP`) | $\varepsilon_2 = 8,0$ | $2,03$ [$1,88$–$2,18$] | $2,0$ | `FP32` | $17$ / $30$ / $2$ | $0,005$ |
| **E7** | Federatif (`FedAvg`) | Poisson `DP-SGD` (`RDP`) | $\varepsilon_2 = 8,0$ | $2,03$ [$1,88$–$2,18$] | $2,0$ | **`INT8` (`val_proxy`)** | `E6`'dan Saf Son İşleme ($\Delta\varepsilon=0$) | — |

---

Hiçbir deney koşulunda 9 kişilik test kümesi ($\mathcal{D}_{\text{test}}$, $2.947$ pencere) model seçimi veya kalibrasyon amacıyla kullanılmamıştır. Tüm eğitimlerde 4 kişilik $\mathcal{D}_{\text{val}}$ ($1.473$ pencere) üzerinde en yüksek doğrulama Macro-F1 skorunu veren ağırlıklar seçilmiş; `E3`, `E5` ve `E7` modellerinin statik `INT8` aktivasyon kalibrasyonu gizli $\mathcal{D}_{\text{train}}$'e dokunmadan yalnızca $\mathcal{D}_{\text{val}}$'den çekilen 20 mini-yığın (`val_proxy`) ile gerçekleştirilmiştir. Ağırlık ilklendirmesi, Poisson örnekleme sırası ve DP Gauss gürültüsünden doğan stokastik varyansı güvenilir biçimde yakalamak amacıyla tüm matris **beş bağımsız rastgele tohumla ($\text{seed} \in \{42, 123, 999, 2024, 777\}$)** tekrarlanmış; toplam **$7 \times 5 = 35$ bağımsız deney koşusunun** sonuçları ortalama $\pm$ standart sapma olarak raporlanmıştır.

### C. Değerlendirme ve Sistem Performans Ölçütleri

Modeller kilitli 9 kişilik test kümesi üzerinde (beş tohum birleştirildiğinde koşul başına $5 \times 2.947 = 14.735$ test tahmini) hem sınıflandırma hem de uç sistem ölçütleriyle değerlendirilmiştir. Sınıflandırma tarafında genel doğruluk (`Accuracy`, %), sınıf dengesizliğinden etkilenmeyen ağırlıksız `Macro-F1` (%), altı sınıfın tekil F1 skorları, satır-normalize $6 \times 6$ karmaşıklık matrisleri ve (8) ile tanımlanan dinamik/statik blok duyarlılık ve sızma oranları hesaplanmıştır.

Kaynak tarafında dört büyüklük ölçülmüştür: serileştirilmiş `.pt` kontrol noktasının disk boyutu (`KB`), statik parametre belleği ile ileri yayılım kancalarıyla (*forward hooks*) izlenen en büyük anlık ara aktivasyon tensörünün toplamından oluşan tepe çıkarım belleği (`KB`; `FP32`'de eleman başına 4 bayt, `INT8`'de 1 bayt), gerçek zamanlı tekil pencere akışını (`batch_size = 1`, $1 \times 9 \times 128$) temsil etmek üzere 50 ısınma turu sonrasında `perf_counter` ile ölçülen 500 ardışık ileri yayılımın ortalama CPU gecikmesi (`ms`) ve $R = 30$ tur boyunca $K = 17$ istemciyle yapılan çift yönlü ağırlık alışverişinin toplam federatif iletişim hacmi (`MB`). İletişim yükü, tek bir transferdeki ham parametre boyutu $B_{\text{model}} = 41.286 \times 4\text{ bayt} = 161,27\text{ KB}$ üzerinden (9) ile hesaplanmıştır:
$$\text{Toplam İletişim (MB)} = \frac{R \times K \times 2 \times B_{\text{model}}}{1024^2} \tag{9}$$
