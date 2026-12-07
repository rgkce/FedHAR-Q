# III. YÖNTEM

Bu çalışmada kurulan deneysel çerçeve (FedHAR-Q), ham giyilebilir sensör kayıtlarının kişi bazında ayrılmasından başlayarak hafif bir 1D-CNN ağının federatif ortamda eğitilmesini, yerel güncellemelere Rényi muhasebeli DP-SGD eklenmesini ve eğitilen küresel modelin statik INT8 formatına sıkıştırılmasını tek bir akışta toplar. Alt adımların matematiksel yapısı aşağıda verilmiştir.

### A. Veri Kümesi ve Kişi Bazlı Ön İşleme Protokolü

Deneylerde, yaşları 19 ile 48 arasında değişen 30 gönüllünün bel kemerine takılı akıllı telefonlarla kaydedilen UCI HAR veri kümesi [1] kullanılmıştır. Katılımcılar altı günlük hareketi ($y \in \{0, 1, \dots, 5\}$: yürüme [`WALKING`], merdiven çıkma [`WALKING_UPSTAIRS`], merdiven inme [`WALKING_DOWNSTAIRS`], oturma [`SITTING`], ayakta durma [`STANDING`] ve uzanma [`LAYING`]) yaparken üç eksenli ivmeölçer ve jiroskop verileri 50 Hz hızında örneklenmiştir. Veri kümesindeki hazır 561 öznitelikli statik vektörler yerine doğrudan 9 kanallı ham eylemsizlik serileri (`body_acc_x/y/z`, `body_gyro_x/y/z` ve `total_acc_x/y/z`) ağa beslenmiştir. Kayıtlar %50 örtüşmeli ve 2,56 saniye uzunluğunda kayan pencerelere kesildiğinden her örnek $X_i \in \mathbb{R}^{C_{\text{in}} \times T}$ ($C_{\text{in}} = 9$ kanal, $T = 128$ zaman adımı) boyutlu bir matris oluşturur.

Hareket serilerinde aynı kişiye ait ardışık pencerelerin hem eğitim hem test tarafına dağılması ciddi bir veri sızıntısı doğurur; ağ hareketin kendisini değil kişinin yürüyüş ritmini ve telefon açısını ezberler. Bunu önlemek için veri doğrudan kişi düzeyinde bölünmüştür. Veri kümesinin orijinal test grubundaki $|\mathcal{S}_{\text{test}}| = 9$ kişi ($N_{\text{test}} = 2.947$ pencere) hiçbir eğitim, model seçimi ya da kalibrasyon adımına sokulmadan kenarda tutulmuştur. Kalan 21 kişilik eğitim grubu ($7.352$ pencere) ise sabit rastgele tohumla $|\mathcal{S}_{\text{train}}| = 17$ eğitim kişisi ($N_{\text{train}} = 5.879$ pencere) ve $|\mathcal{S}_{\text{val}}| = 4$ doğrulama kişisi ($N_{\text{val}} = 1.473$ pencere) olarak ikiye ayrılmıştır. Üç grubun katılımcı kümeleri (1) ile tamamen ayrık tutulur:
$$\mathcal{S}_{\text{train}} \cap \mathcal{S}_{\text{val}} = \emptyset, \quad \mathcal{S}_{\text{train}} \cap \mathcal{S}_{\text{test}} = \emptyset, \quad \mathcal{S}_{\text{val}} \cap \mathcal{S}_{\text{test}} = \emptyset \tag{1}$$

Kanallar arasındaki genlik farklarını dengeleyen Z-skor normalizasyonunda ortalama ($\mu_c$) ve standart sapma ($\sigma_c$) değerleri yalnızca 17 eğitim kişisinin pencerelerinden ($\mathcal{D}_{\text{train}}$) (2) ile çıkarılmıştır:
$$\mu_c = \frac{1}{N_{\text{train}} \cdot T} \sum_{i=1}^{N_{\text{train}}} \sum_{t=1}^{T} X_{i,c,t}, \quad \sigma_c = \sqrt{\frac{1}{N_{\text{train}} \cdot T} \sum_{i=1}^{N_{\text{train}}} \sum_{t=1}^{T} (X_{i,c,t} - \mu_c)^2} + \epsilon \tag{2}$$
Burada $c \in \{1, \dots, 9\}$ kanal numarasını, $\epsilon = 10^{-8}$ ise sıfıra bölmeyi önleyen küçük sabiti gösterir. Tüm alt kümeler $\tilde{X}_{i,c,t} = (X_{i,c,t} - \mu_c) / \sigma_c$ işlemiyle standartlaştırılmıştır. Federatif deneylerde $\mathcal{S}_{\text{train}}$ içindeki her katılımcı tek başına bir istemciyi ($K = 17$, yerel pencere sayısı $281 \le n_k \le 408$) temsil eder; böylece kişiler arası doğal duruş ve tempo farkları (Non-IID yapı) olduğu gibi korunur.

### B. Gizlilik ve Kuantizasyon Uyumlu Hafif 1D-CNN Mimarisi (FedHAR1DCNN)

Merkezi, federatif, gürültülü ve kuantize koşulların tamamında mimari kaynaklı bir fark oluşmaması için Tablo II'de katmanları verilen tek bir hafif 1D-CNN ağı (FedHAR1DCNN) kurulmuştur. Ağın yapısını üç pratik gereksinim belirlemiştir.

İlk mesele normalizasyon katmanıdır. Evrişimli ağlarda alışılmış olan `BatchNorm1d`, aynı mini-yığın içindeki farklı örneklerin ortalamasını ve varyansını birbirine karıştırır. Örnekler arası bu bağ, DP-SGD'nin şart koştuğu tekil örnek gradyanı hesabını bozar ve gizlilik garantisini geçersiz bırakır [12]. Yalnızca gizlilikli koşulda katman değiştirmek adil bir kıyaslamayı bozacağı için tüm deneylerde evrişimlerden sonra kanalları $G = 8$ gruba bölen ve her pencereyi yalnızca kendi içinde normalize eden `GroupNorm` kullanılmıştır. Ağın toplam büyüklüğü de kritik bir rol oynar. DP-SGD sırasında gradyanlara eklenen izotropik Gauss gürültüsünün beklenen kare normu parametre sayısı ($d$) arttıkça büyür [9], [13]. Çok büyük ağlar küçük istemci verilerinde bu gürültü altında yakınsayamazken, 41.286 eğitilebilir parametreli (`161,27 KB` ham FP32 ağırlık) bu yapı hem altı sınıfı ayırmaya yeter hem de gürültü karşısında dağılmaz. Son olarak, üçüncü evrişim bloğunun çıkışında tüm zaman eksenini tek bir sayıya indirmek yerine `AdaptiveAvgPool1d(4)` seçilerek pencere 4 zamansal parçaya ($64 \times 4 = 256$ öznitelik) özetlenmiş, böylece düz yürüyüş ile merdiven inip çıkma arasındaki adım fazı korunmuştur. Ağın iki ucuna konulan `QuantStub` ve `DeQuantStub` kapıları ise FP32 eğitimde birim işlem gibi davranıp INT8 dönüşümünde nicemleme sınırlarını tanımlar.

---

### TABLO II: ÖNERİLEN HAFİF 1D-CNN (FedHAR1DCNN) MİMARİSİNİN KATMAN YAPISI VE PARAMETRE DAĞILIMI

| Blok / Katman | Katman İçeriği ve İşlemler | Girdi Boyutu | Çıktı Boyutu | Eğitilebilir Parametre |
| :--- | :--- | :---: | :---: | :---: |
| **Giriş Kapısı** | `QuantStub()` *(FP32 modunda birim işlem, INT8 modunda nicemleyici)* | `(B, 9, 128)` | `(B, 9, 128)` | `0` |
| **Evrişim Bloğu 1** | `Conv1d(9 → 32, k=5, pad=2)` + `GroupNorm(8, 32)` + `ReLU` + `MaxPool1d(2)` | `(B, 9, 128)` | `(B, 32, 64)` | `1.536` |
| **Evrişim Bloğu 2** | `Conv1d(32 → 64, k=5, pad=2)` + `GroupNorm(8, 64)` + `ReLU` + `MaxPool1d(2)` | `(B, 32, 64)` | `(B, 64, 32)` | `10.432` |
| **Evrişim Bloğu 3** | `Conv1d(64 → 64, k=3, pad=1)` + `GroupNorm(8, 64)` + `ReLU` + `AdaptiveAvgPool1d(4)` | `(B, 64, 32)` | `(B, 64, 4)` | `12.480` |
| **Sınıflandırıcı** | `Flatten` $\rightarrow$ `Linear(256 → 64)` + `ReLU` + `Dropout(0.2)` $\rightarrow$ `Linear(64 → 6)` | `(B, 64, 4)` | `(B, 6)` | `16.838` |
| **Çıkış Kapısı** | `DeQuantStub()` *(Çıkış logitlerini gerçel uzaya dönüştürücü)* | `(B, 6)` | `(B, 6)` | `0` |
| **TOPLAM** | **Kompakt 1D-CNN (`FP32: 167,29 KB` disk / `INT8: 59,78 KB` disk)** | — | — | **`41.286`** |

---

### C. Federatif Öğrenme (FedAvg), Örnek Düzeyi DP-SGD ve Rényi Muhasebesi

#### 1) Federatif Optimizasyon (FedAvg)
$K = 17$ istemcili kurguda her istemci $k$, $n_k = |\mathcal{D}_k|$ pencerelik yerel veriye sahiptir ($N_{\text{train}} = \sum_{k=1}^{K} n_k$). Küresel eğitim, yerel çapraz entropi kayıplarının ($F_k(w)$) örnek sayısı ağırlıklı toplamını veren (3) hedefini küçültmeye çalışır [5]:
$$\min_{w \in \mathbb{R}^d} F(w) = \sum_{k=1}^{K} \frac{n_k}{N_{\text{train}}} F_k(w), \quad F_k(w) = \frac{1}{n_k} \sum_{(x_i, y_i) \in \mathcal{D}_k} \mathcal{L}_{\text{CE}}\left(f_w(x_i), y_i\right) \tag{3}$$

Her iletişim turunda ($r = 1, \dots, R$) sunucu son küresel ağırlıkları $w^{(r-1)}$ cihazlara yollar; her istemci kendi verisi üzerinde $E$ yerel epoch eğitim yapıp $w_k^{(r)}$ ağırlıklarını üretir ve sunucu dönen ağırlıkları (4) ile birleştirir [5], [8]:
$$w^{(r)} = \sum_{k=1}^{K} \frac{n_k}{N_{\text{train}}} w_k^{(r)} \tag{4}$$

#### 2) Örnek Düzeyi DP-SGD Mekanizması
Gizlilik açık olduğunda istemcilerin yerel optimizasyon adımları DP-SGD [9] ile yürütülür. İstemci $k$'daki bir $\mathcal{B}$ mini-yığınında bulunan her $(x_i, y_i)$ penceresi için önce tekil gradyan $g_i = \nabla_w \mathcal{L}_{\text{CE}}(f_w(x_i), y_i)$ bulunur. Tek bir pencerenin güncelleme üzerindeki etkisini sınırlamak için $g_i$ vektörü $C > 0$ eşiğinde $L_2$ normuna göre kırpılır, ardından kırpılmış toplama $\sigma_k$ ile ölçekli Gauss gürültüsü katılarak (5) üzerinden ortalama gradyan elde edilir [9], [12]:
$$\tilde{g}_i = \frac{g_i}{\max\left(1, \frac{\|g_i\|_2}{C}\right)}, \quad \hat{g}_{\mathcal{B}} = \frac{1}{|\mathcal{B}|} \left( \sum_{i \in \mathcal{B}} \tilde{g}_i + \mathcal{N}\left(0, \sigma_k^2 C^2 \mathbf{I}_d\right) \right) \tag{5}$$
Yerel ağırlıklar bu gürültülü $\hat{g}_{\mathcal{B}}$ vektörüyle güncellenir.

#### 3) Rényi Diferansiyel Gizliliği (RDP) Muhasebesi ve Koruma Kapsamı
Ardışık $R$ tur ve tur başına $E$ yerel epoch boyunca biriken gizlilik kaybı, gevşek klasik sınırlar yerine RDP [10] ile izlenmiştir. Yalnızca tek bir kayıt bakımından ayrılan komşu kümeler $D, D'$ için $\alpha > 1$ mertebeli Rényi diverjansı $D_\alpha(\mathcal{M}(D) \| \mathcal{M}(D')) \le \rho$ şartını sağlayan bir $\mathcal{M}$ mekanizması $(\alpha, \rho)$-RDP garantisi taşır [10]. İstemci $k$'nın $T_{\text{steps}} = R \cdot E \cdot |\mathcal{B}_k|$ yerel adımı sonunda biriken $\rho(\alpha)$ değeri, seçilen $\delta \in (0, 1)$ için (6) yardımıyla standart $(\varepsilon, \delta)$-DP bütçesine çevrilir [10], [12]:
$$\varepsilon(\delta) = \min_{\alpha > 1} \left\{ \rho(\alpha) + \frac{\ln(1/\delta)}{\alpha - 1} \right\} \tag{6}$$
Deneylerde $\delta < 1 / N_{\text{train}}$ kuralına uyularak $\delta = 10^{-4}$ seçilmiş; her istemcinin $R$. tur bittiğinde tam olarak hedef bütçeye ($\varepsilon_1$ sıkı veya $\varepsilon_2$ ılımlı gizlilik) oturmasını sağlayan $\sigma_k$ gürültü çarpanları adım sayısına göre kalibre edilmiştir.

Buradaki koruma biriminin sınırını net çizmek gerekir. Uygulanan yapı, bir kullanıcının tüm geçmişini tek hamlede gizleyen istemci düzeyi DP [11] değildir; her istemcinin yerel eğitimindeki tekil 2,56 saniyelik pencereleri ($x_i$) koruyan örnek düzeyi yerel DP-SGD garantisidir. Katılımcı sayısının az olduğu ($K = 17$) giyilebilir sensör kümelerinde sunucu tarafında istemci kırpma ve gürültü ekleme yapıldığında sinyal gürültü altında tamamen kaybolur. Bu yüzden örnek düzeyi DP-SGD tercih edilmiş ve harcanan $(\varepsilon, \delta)$ bütçesi her istemci için kalıcı `RDPAccountant` ile kayıt altına alınmıştır.

### D. Eğitim Sonrası Statik INT8 Kuantizasyon (PTQ) ve Son İşleme Özelliği

Federatif eğitim bittikten sonra seçilen FP32 küresel modeller, bellek kısıtlı uç birimlerde çalıştırılabilmek için eğitim sonrası statik kuantizasyonla (PTQ) [14], [15] sıkıştırılır. Gerçel bir tensör elemanı $r \in \mathbb{R}$, ölçek çarpanı $S \in \mathbb{R}^+$ ve tamsayı sıfır noktası $Z \in \mathbb{Z}$ kullanılarak (7) ile 8-bit tamsayı aralığına ($[q_{\min}, q_{\max}]$) eşlenir [14]:
$$q = \text{clip}\left( \left\lfloor \frac{r}{S} \right\rceil + Z, \, q_{\min}, \, q_{\max} \right), \quad \hat{r} = S \cdot (q - Z) \tag{7}$$

Dönüşüm sırasında doğruluk kaybını önlemek için ağırlık ve aktivasyonlara farklı nicemleme uygulanmıştır [15], [16]. `Conv1d` ve `Linear` katmanlarının ağırlıkları, tek bir kanaldaki uç değerlerin diğer filtrelerin adım aralığını bozmaması ve sıfır noktası yükü getirmemesi için kanal başına simetrik işaretli tamsayı (`qint8`, $Z = 0$, $[-128, 127]$) şemasıyla nicemlenmiştir. Ara aktivasyonların dinamik aralıklarını ($[r_{\min}, r_{\max}]$) belirleyen tensör başına asimetrik (`quint8`, $[0, 255]$) ölçek ve sıfır noktaları ise test verisine hiç dokunmadan yalnızca eğitim kümesinden ($\mathcal{D}_{\text{train}}$) çekilen kalibrasyon mini-yığınları üzerinden gözlemcilerle toplanmıştır. Evrişim, doğrusal katman, `ReLU` ve havuzlama adımlarının tamamı 8-bit tamsayı aritmetiğinde koşarken, yerleşik tamsayı çekirdeği bulunmayan `GroupNorm` katmanları ince bir `DeQuantStub → GroupNorm → QuantStub` köprüsüyle akışa bağlanmıştır.

Diferansiyel gizliliğin son işleme özelliğine (post-processing immunity) göre [10], [20], $(\varepsilon, \delta)$-DP garantili bir mekanizmadan çıkan ağırlıklara ($w_{\text{FP32}}$) gizli veriye yeniden başvurmadan deterministik bir dönüşüm uygulamak gizlilik sınırını zayıflatmaz. Kalibrasyon adımı da yalnızca mevcut eğitim pencerelerinin aralık gözlemiyle sınırlı kaldığından ve ağırlıklar üzerinde yeni bir gradyan güncellemesi yapılmadığından, üretilen INT8 modeller (`E3`, `E5`, `E7`) kaynak FP32 modellerin (`E2`, `E4`, `E6`) $(\varepsilon, \delta)$ garantisini ek bütçe harcamadan korur ve disk boyutunu yaklaşık 2,8 kat küçültür.
