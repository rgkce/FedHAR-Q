# III. YÖNTEM

`FedHAR-Q` çerçevesi; kişi bazlı veri ayrımı, hafif `1D-CNN` mimarisi, Poisson alt-örneklemeli DP-SGD/RDP muhasebesi, saf son işleme garantili statik `INT8` kuantizasyonu ve dinamik–statik karmaşıklık ayrıştırmasını tek bir akışta birleştirir.

### A. Veri Kümesi ve Sıfır Sızıntılı Kişi Bazlı Ön İşleme

Deneylerde 30 gönüllünün bel kemerine takılı akıllı telefonlarla 50 Hz hızında kaydedilen UCI HAR veri kümesi [1] kullanılmıştır. Üçü dinamik (`WALKING`, `WALKING_UPSTAIRS`, `WALKING_DOWNSTAIRS`) ve üçü statik (`SITTING`, `STANDING`, `LAYING`) altı aktiviteyi ($y \in \{0, \dots, 5\}$) kapsayan 9 kanallı ham eylemsizlik serileri (`body_acc`, `body_gyro`, `total_acc`), %50 örtüşmeli 2,56 saniyelik kayan pencerelere bölünerek her örnek $X_i \in \mathbb{R}^{9 \times 128}$ matrisiyle temsil edilmiştir.

Komşu örtüşmeli pencerelerin hem eğitim hem test kümesine düşmesinden doğacak veri sızıntısını önlemek için ayrım doğrudan katılımcı düzeyinde yapılmıştır. Orijinal test kümesindeki $|\mathcal{S}_{\text{test}}| = 9$ kişi ($N_{\text{test}} = 2.947$ pencere) hiçbir eğitim, model seçimi veya kalibrasyon adımına sokulmadan kilitli tutulmuştur. Kalan 21 katılımcı sabit tohumla $|\mathcal{S}_{\text{train}}| = 17$ federatif eğitim istemcisi ($N_{\text{train}} = 5.879$ pencere, $281 \le n_k \le 408$) ve $|\mathcal{S}_{\text{val}}| = 4$ doğrulama/vekil kalibrasyon katılımcısı ($N_{\text{val}} = 1.473$ pencere) olarak ikiye ayrılmış; üç küme (1) ile tamamen ayrık tutulmuştur:
$$\mathcal{S}_{\text{train}} \cap \mathcal{S}_{\text{val}} = \emptyset, \quad \mathcal{S}_{\text{train}} \cap \mathcal{S}_{\text{test}} = \emptyset, \quad \mathcal{S}_{\text{val}} \cap \mathcal{S}_{\text{test}} = \emptyset \tag{1}$$

Kanal bazlı Z-skor ortalama ($\mu_c$) ve standart sapma ($\sigma_c$) istatistikleri yalnızca 17 eğitim kişisinin verisinden (2) ile çıkarılmıştır:
$$\mu_c = \frac{1}{N_{\text{train}} T} \sum_{i=1}^{N_{\text{train}}} \sum_{t=1}^{T} X_{i,c,t}, \quad \sigma_c = \sqrt{\frac{1}{N_{\text{train}} T} \sum_{i=1}^{N_{\text{train}}} \sum_{t=1}^{T} (X_{i,c,t} - \mu_c)^2} + \epsilon \tag{2}$$
Burada $c \in \{1, \dots, 9\}$ ve $\epsilon = 10^{-8}$ olup tüm alt kümeler $\tilde{X}_{i,c,t} = (X_{i,c,t} - \mu_c) / \sigma_c$ ile standartlaştırılmıştır. Her eğitim katılımcısı doğal kullanıcı heterojenliğine (Non-IID) sahip bağımsız bir istemciyi temsil eder. **Not:** Kanal istatistikleri $(\mu_c, \sigma_c)$ test kümesine sızıntıyı önlemek adına yalnızca 17 eğitim katılımcısından gürültüsüz hesaplanmış ve `val_proxy` ile test kümelerine uygulanmıştır; bu nedenle küresel ön işleme adımı katı DP muhasebesi dışında kalan küçük bir veri bağımlı dönüşüm içerir ve bu durum Sınırlılıklar bölümünde ayrıca değerlendirilmiştir.

### B. Gizlilik ve Kuantizasyon Uyumlu 1D-CNN (`FedHAR1DCNN`)

Tüm deneylerde mimari sapmayı önlemek üzere $41.286$ eğitilebilir parametreli tek bir `FedHAR1DCNN` ağı kullanılmıştır. Giriş/çıkışta `QuantStub()` / `DeQuantStub()` kapıları bulunur; ağ sırasıyla Blok 1 (`Conv1d 9→32, k=5, p=2`, `GroupNorm(8)`, `ReLU`, `MaxPool1d(2)` — `1.536` param.), Blok 2 (`Conv1d 32→64, k=5, p=2`, `GN(8)`, `ReLU`, `MaxPool1d(2)` — `10.432` param.), Blok 3 (`Conv1d 64→64, k=3, p=1`, `GN(8)`, `ReLU`, `AdaptiveAvgPool1d(4)` — `12.480` param.) ve sınıflandırıcıdan (`Linear 256→64`, `ReLU`, `Dropout(0,2)`, `Linear 64→6` — `16.838` param.) oluşur. `BatchNorm1d` yığın içi örneklerin istatistiklerini karıştırıp tekil örnek gradyan hesabını bozduğu için [12] tüm bloklarda örnek-içi `GroupNorm(8)` tercih edilmiştir. Kompakt boyut ($d = 41.286$) izotropik Gauss gürültüsünün toplam kare normunu ($\mathbb{E}[\|\xi\|_2^2] = d \sigma_k^2 C^2$) sınırlarken [9], [13], `AdaptiveAvgPool1d(4)` zaman eksenini 4 alt bölgeye ($64 \times 4 = 256$) özetleyerek yürüyüş ve merdiven sınıflarının adım fazını korur.

### C. Federatif Optimizasyon, Poisson DP-SGD ve İstemci Bazlı RDP

$K = 17$ istemcili sistemde küresel eğitim, yerel çapraz entropi kayıplarının ağırlıklı toplamını veren (3) hedefini küçültür [5]; her iletişim turunda ($r = 1, \dots, R$) istemcilerin $E$ yerel epoch sonunda ürettiği $w_k^{(r)}$ ağırlıkları sunucuda (4) ile birleştirilir [5], [8]:
$$\min_{w \in \mathbb{R}^d} F(w) = \sum_{k=1}^{K} \frac{n_k}{N_{\text{train}}} F_k(w) \tag{3}$$
$$w^{(r)} = \sum_{k=1}^{K} \frac{n_k}{N_{\text{train}}} w_k^{(r)} \tag{4}$$

DP etkin koşullarda (`E4`–`E7`) her istemcinin yerel verisi, Rényi DP alt-örnekleme teoreminin gerektirdiği bağımsız **Poisson örneklemesiyle** (`Opacus DPDataLoader`, $q_k = 1 / |\mathcal{B}_k|$) örneklenir [10], [12]. Gerçekleşen yığın boyutu $|\mathcal{B}_t|$ rastgele değiştiğinden gradyanı doğrudan $|\mathcal{B}_t|$'ye bölmek bilgi sızdırır; bu nedenle kayıp `reduction="sum"` ile hesaplanıp `DPOptimizer` (`loss_reduction="mean"`, `expected_batch_size` $= B_k^* = \text{round}(q_k n_k)$) paydası sabit beklenen yığın boyutuna kilitlenmiştir. `Opacus 1.6.0` içinde `add_noise()` gürültüyü toplam kırpılmış gradyana ekledikten sonra `scale_grad()` ile $B_k^*$'ye böldüğünden ve manuel ek bölme yapılmadığından gerçek uygulama (5) ile birebir uyumludur [9], [12] (boş Poisson yığınında sıfır toplam üzerine aynı gürültü uygulanır):
$$\tilde{g}_i = \frac{g_i}{\max\left(1, \|g_i\|_2 / C\right)}, \quad \hat{g}_{\mathcal{B}_t} = \frac{1}{B_k^*} \left( \sum_{i \in \mathcal{B}_t} \tilde{g}_i + \mathcal{N}\left(0, \sigma_k^2 C^2 \mathbf{I}_d\right) \right) \tag{5}$$

İstemci $k$'nın $T_k = R \cdot E \cdot |\mathcal{B}_k|$ Poisson adımı boyunca biriken $\alpha > 1$ mertebeli Rényi diverjansı $\rho_k(\alpha)$, hedef $\delta$ için (6) ile bireysel $(\varepsilon_k, \delta)$-DP bütçesine çevrilir [10], [12]:
$$\varepsilon_k(\delta) = \min_{\alpha > 1} \left\{ \rho_k(\alpha) + \frac{\ln(1/\delta)}{\alpha - 1} \right\} \tag{6}$$
Seçilen $\delta = 10^{-4}$ değeri yalnızca birleşik küme ($1/5.879$) için değil, en büyük istemci için dahi ($n_{\max} = 408 \implies 1/n_{\max} = 2,45 \times 10^{-3}$) $24,5\times$ güvenlik payıyla (`min–maks`: $24,5\times$–$35,6\times$) $\delta \ll 1/n_k$ şartını sağlar. Her istemci $T_k \in \{300, 360, 420\}$ adım sayısına göre ayrı $\sigma_k$ ile kalibre edilerek 30. tur sonunda hiçbir istemcinin hedef bütçeyi aşmadığı doğrulanmıştır. Uygulanan garanti tüm kullanıcıyı gizleyen istemci düzeyi DP [11] değil, yerel pencereleri koruyan örnek düzeyi Poisson DP-SGD korumasıdır.

### D. Saf Son İşleme Garantili Statik INT8 PTQ ve Kalibrasyon Denetimi

Eğitim sonrası seçilen FP32 küresel modeller, (7) afin dönüşümüyle 8-bit tamsayı ızgarasına eşlenir [14], [15]:
$$q = \text{clip}\left( \left\lfloor r / S \right\rceil + Z, \, q_{\min}, \, q_{\max} \right), \quad \hat{r} = S \cdot (q - Z) \tag{7}$$
Ağırlıklar kanal başına simetrik (`qint8`, $Z = 0$), aktivasyonlar tensör başına asimetrik (`quint8`) şemayla nicemlenirken [15], [16], `GroupNorm` katmanları `DeQuantStub → GroupNorm → QuantStub` köprüsüyle bağlanır.

Diferansiyel gizliliğin *son işleme bağışıklığı* teoremine göre [10], [20], $(\varepsilon, \delta)$-DP çıktısı olan $w_{\text{FP32}}$ ağırlıklarına uygulanan nicemlemenin ek maliyet doğurmaması ($\Delta\varepsilon_{\text{PTQ}} = 0$), işlemin **korunan gizli eğitim kümesine ($\mathcal{D}_{\text{train}}$) yeniden erişmemesine** bağlıdır. Aktivasyon gözlemcilerini (`HistogramObserver`) $\mathcal{D}_{\text{train}}$ üzerinde koşturmak uç örneklerin ölçek sınırlarını kaydırması yoluyla kuramsal sızıntı riski yaratır. Bu açığı kapatmak üzere statik kalibrasyon 17 istemcinin gizli verisinden tamamen ayrık olan **4 kişilik doğrulama/vekil kümesi ($\mathcal{D}_{\text{val}}$, `val_proxy`)** üzerinde yürütülmüştür ($\Delta\varepsilon_{\text{PTQ}} = 0$). Ek doğrulama için `val_proxy`; verisiz sentetik $\mathcal{N}(0,1)$ ve tanısal $\mathcal{D}_{\text{train}}$ kalibrasyonlarıyla kıyaslanmıştır.

### E. Dinamik ve Statik Karmaşıklık Matrisi Ayrıştırması

DP gürültüsünün hareket gruplarına seçici etkisini ölçmek için $6 \times 6$ karmaşıklık matrisi $M = [m_{ij}]$, dinamik ($\mathcal{C}_{\text{din}} = \{0, 1, 2\}$) ve statik ($\mathcal{C}_{\text{stat}} = \{3, 4, 5\}$) süper-bloklara ayrılır; her rejim $g$ ve tamamlayıcısı $\bar{\mathcal{C}}_g$ için tam doğru tanıma ($\text{Recall}_g$), blok içi karışma ($\text{IntraConf}_g$) ve çapraz sızma ($\text{CrossLeak}_g$) (8) ile tanımlanır:
$$\text{Recall}_g = \frac{\sum_{i \in \mathcal{C}_g} m_{ii}}{N_g}, \quad \text{IntraConf}_g = \frac{\sum_{i \in \mathcal{C}_g} \sum_{j \in \mathcal{C}_g, j \neq i} m_{ij}}{N_g}, \quad \text{CrossLeak}_g = \frac{\sum_{i \in \mathcal{C}_g} \sum_{j \in \bar{\mathcal{C}}_g} m_{ij}}{N_g} \tag{8}$$
burada $N_g = \sum_{i \in \mathcal{C}_g} \sum_{j=0}^{5} m_{ij}$ olup $\text{Recall}_g + \text{IntraConf}_g + \text{CrossLeak}_g = 1$ özdeşliği sağlanır.
