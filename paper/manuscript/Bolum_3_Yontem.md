# III. YÖNTEM (METHODOLOGY)

Bu çalışmada önerilen deneysel inceleme çerçevesi (**FedHAR-Q**); giyilebilir sensör tabanlı insan aktivite tanıma probleminde sıfır veri sızıntılı kişi bazlı ön işleme hattını, diferansiyel gizlilik ve kuantizasyon uyumlu hafif bir 1D-CNN mimarisini, `FedAvg` tabanlı dağıtık öğrenmeyi, Rényi Diferansiyel Gizliliği (`RDP`) muhasebeli `DP-SGD` mekanizmasını ve eğitim sonrası statik `INT8` kuantizasyonunu (`PTQ`) bütünleşik bir boru hattında birleştirmektedir. Yöntemin alt bileşenleri aşağıda ayrıntılı olarak formüle edilmiştir.

---

### A. Veri Kümesi ve Sıfır Sızıntılı Kişi Bazlı (Subject-Wise) Ön İşleme Protokolü

Çalışmada, yaşları 19 ile 48 arasında değişen 30 gönüllü katılımcının bel bölgesine sabitlenmiş akıllı telefon sensörleriyle kaydedilen **UCI HAR** veri kümesi [1] kullanılmıştır. Katılımcılar altı temel günlük aktiviteyi ($y \in \{0, 1, \dots, 5\}$: *Yürüme [WALKING]*, *Merdiven Çıkma [WALKING\_UPSTAIRS]*, *Merdiven İnme [WALKING\_DOWNSTAIRS]*, *Oturma [SITTING]*, *Ayakta Durma [STANDING]* ve *Uzanma [LAYING]*) gerçekleştirirken üç eksenli ivmeölçer ve jiroskop sinyalleri 50 Hz örnekleme frekansıyla toplanmıştır. Manuel olarak türetilmiş statik öznitelik vektörleri (561 öznitelik) yerine, 1D-CNN modelinin zamansal örüntüleri doğrudan ham sinyallerden öğrenebilmesi amacıyla veri kümesindeki 9 kanallı ataletsel zaman serileri (*Inertial Signals*: üç eksenli gövde ivmesi `body_acc_x/y/z`, üç eksenli açısal hız `body_gyro_x/y/z` ve üç eksenli toplam ivme `total_acc_x/y/z`) kullanılmıştır. Sinyaller %50 örtüşmeli 2.56 saniyelik kayan pencerelere bölünmüş olup her bir örnek $X_i \in \mathbb{R}^{C_{\text{in}} \times T}$ ($C_{\text{in}} = 9$ kanal, $T = 128$ zaman adımı) boyutlu bir matris ile temsil edilmektedir.

Biyomekanik zaman serilerinde aynı kişiye ait komşu pencerelerin hem eğitim hem de doğrulama/test kümelerine düşmesi, modelin aktivite örüntüsü yerine kişiye özgü yürüyüş imzasını ezberlemesine (*veri sızıntısı / data leakage*) ve yapay doğruluk artışına yol açmaktadır. Bu sorunu tamamen ortadan kaldırmak için katı bir **kişi bazlı (subject-wise) ayrım protokolü** uygulanmıştır:
1. Veri kümesinin resmî test ayrımında yer alan $|\mathcal{S}_{\text{test}}| = 9$ katılımcı ($N_{\text{test}} = 2.947$ pencere) hiçbir eğitim, hiperparametre seçimi veya kuantizasyon kalibrasyonu aşamasında kullanılmamak üzere sabit tutulmuştur.
2. Resmî eğitim kümesindeki 21 katılımcı ($7.352$ pencere), sabit rastgele tohumla kişi düzeyinde $|\mathcal{S}_{\text{train}}| = 17$ eğitim katılımcısı ($N_{\text{train}} = 5.879$ pencere) ve $|\mathcal{S}_{\text{val}}| = 4$ doğrulama katılımcısı ($N_{\text{val}} = 1.473$ pencere) olarak ikiye ayrılmıştır. Böylece üç alt kümenin katılımcı kesişimi (1)'de gösterildiği üzere kesin olarak boş kümedir:
   $$\mathcal{S}_{\text{train}} \cap \mathcal{S}_{\text{val}} = \emptyset, \quad \mathcal{S}_{\text{train}} \cap \mathcal{S}_{\text{test}} = \emptyset, \quad \mathcal{S}_{\text{val}} \cap \mathcal{S}_{\text{test}} = \emptyset \tag{1}$$

Sensör kanalları arasındaki ölçek farklarını gidermek amacıyla uygulanan kanal bazlı Z-skor normalizasyonunun ortalama ($\mu_c$) ve standart sapma ($\sigma_c$) istatistikleri (2) uyarınca **yalnızca 17 eğitim katılımcısının verisinden ($\mathcal{D}_{\text{train}}$)** hesaplanmıştır:
$$\mu_c = \frac{1}{N_{\text{train}} \cdot T} \sum_{i=1}^{N_{\text{train}}} \sum_{t=1}^{T} X_{i,c,t}, \quad \sigma_c = \sqrt{\frac{1}{N_{\text{train}} \cdot T} \sum_{i=1}^{N_{\text{train}}} \sum_{t=1}^{T} (X_{i,c,t} - \mu_c)^2} + \epsilon \tag{2}$$
Burada $c \in \{1, \dots, 9\}$ kanal indeksini ve $\epsilon = 10^{-8}$ sayısal kararlılık sabitini göstermektedir. Eğitim, doğrulama ve test kümelerinin tamamı $\tilde{X}_{i,c,t} = (X_{i,c,t} - \mu_c) / \sigma_c$ dönüşümüyle normalize edilmiştir. Federatif öğrenme kurgusunda ise gerçek dünya senaryosunu yansıtacak biçimde $\mathcal{S}_{\text{train}}$ içindeki her bir katılımcı bağımsız bir istemci ($K = 17$ istemci, yerel örnek sayısı $281 \le n_k \le 408$) olarak modellenerek doğal kullanıcı heterojenliğine (*Non-IID*) sahip bir veri dağılımı oluşturulmuştur.

---

### B. Diferansiyel Gizlilik ve Kuantizasyon Uyumlu Hafif 1D-CNN Mimarisi (`FedHAR1DCNN`)

Merkezi, federatif, diferansiyel gizlilikli ve kuantize edilmiş tüm deney koşullarında adil bir karşılaştırma sağlayabilmek için tek bir ortak ve hafif 1 boyutlu evrişimli sinir ağı mimarisi (**FedHAR1DCNN**) tasarlanmıştır. Mimari tasarlanırken üç temel mühendislik kısıtı gözetilmiştir:

1. **Örnek-İçi Normalizasyon (`GroupNorm`) Zorunluluğu:** Standart evrişimli ağlarda yaygın olarak kullanılan `BatchNorm1d` katmanı, bir mini-yığın (mini-batch) içerisindeki farklı örneklere ait aktivasyon istatistiklerini birleştirmektedir. Bu durum, `DP-SGD` algoritmasının gerektirdiği bağımsız örnek bazlı gradyan (*per-sample gradient*) hesabını bozmakta ve diferansiyel gizlilik garantisini geçersiz kılmaktadır [12]. Bu nedenle önerilen mimaride tüm evrişim katmanlarından sonra kanal eksenini $G = 8$ gruba ayırarak her örneği yalnızca kendi içinde normalize eden **Grup Normalizasyonu (`GroupNorm`)** kullanılmıştır. Böylece DP uygulanmayan ve uygulanan tüm koşullarda birebir aynı ağ topolojisi korunmuştur.
2. **Parametre Verimliliği ve Gürültü Dayanıklılığı:** `DP-SGD` eğitiminde gradyan vektörüne eklenen izotropik Gauss gürültüsünün beklenen toplam kare normu modelin parametre boyutu ($d$) ile doğru orantılı olarak büyümektedir [9], [13]. Milyonlarca parametreli ağır ağlarda gizlilik gürültüsü yakınsamayı bozarken, Tablo II'de sunulan **41.286 eğitilebilir parametreli** (`161,27 KB` ham `FP32` ağırlık belleği) kompakt yapı hem 6 aktivite sınıfını yüksek doğrulukla ayırabilmekte hem de DP gürültüsüne karşı dayanıklılık sağlamaktadır.
3. **Zamansal Faz Korunumu ve Kuantizasyon Kapıları:** Üçüncü evrişim bloğunun sonunda tüm zaman eksenini tek bir skalere indirmek yerine `AdaptiveAvgPool1d(4)` katmanı kullanılarak zaman ekseni 4 alt bölgeye ($64 \times 4 = 256$ öznitelik) özetlenmiş; böylece yürüyüş ve merdiven inme/çıkma gibi dinamik hareketlerin faz bilgisi korunmuştur. Ayrıca statik `INT8` kuantizasyon dönüşümünü desteklemek üzere ağın giriş ve çıkışına `QuantStub` ve `DeQuantStub` nicemleme kapıları yerleştirilmiştir.

---

### TABLO II: ÖNERİLEN HAFİF 1D-CNN (`FedHAR1DCNN`) MİMARİSİNİN KATMAN YAPISI VE PARAMETRE DAĞILIMI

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

### C. Federatif Öğrenme (`FedAvg`), Örnek Düzeyi `DP-SGD` ve Rényi DP Muhasebesi

#### 1) Federatif Optimizasyon (`FedAvg`)
$K = 17$ istemciden oluşan dağıtık sistemde her istemci $k$, $n_k = |\mathcal{D}_k|$ örnekten oluşan yerel sensör veri kümesine sahiptir ve toplam eğitim örneği sayısı $N_{\text{train}} = \sum_{k=1}^{K} n_k$ değerine eşittir. Küresel amaç fonksiyonu, (3)'te tanımlandığı üzere yerel çapraz entropi (cross-entropy) kayıp fonksiyonlarının ($F_k(w)$) örnek sayısı ağırlıklı toplamını minimize etmektir [5]:
$$\min_{w \in \mathbb{R}^d} F(w) = \sum_{k=1}^{K} \frac{n_k}{N_{\text{train}}} F_k(w), \quad F_k(w) = \frac{1}{n_k} \sum_{(x_i, y_i) \in \mathcal{D}_k} \mathcal{L}_{\text{CE}}\left(f_w(x_i), y_i\right) \tag{3}$$

Her federatif iletişim turunda ($r = 1, \dots, R$): (i) sunucu mevcut küresel model ağırlıklarını $w^{(r-1)}$ istemcilere yayınlar, (ii) her istemci kendi yerel verisi üzerinde $E$ yerel epoch boyunca stokastik optimizasyon yürüterek güncellenmiş ağırlıklarını $w_k^{(r)}$ elde eder ve (iii) sunucu toplanan ağırlıkları (4)'teki `FedAvg` kuralıyla birleştirir [5], [8]:
$$w^{(r)} = \sum_{k=1}^{K} \frac{n_k}{N_{\text{train}}} w_k^{(r)} \tag{4}$$

#### 2) Örnek Düzeyi `DP-SGD` Mekanizması
Diferansiyel gizlilik etkinleştirilmiş federatif koşullarda, her istemcinin yerel güncellemesi sırasında Abadi vd. [9] tarafından tanımlanan `DP-SGD` mekanizması uygulanır. İstemci $k$ üzerindeki bir $\mathcal{B}$ mini-yığınında yer alan her bir sensör penceresi $(x_i, y_i)$ için önce tekil gradyan $g_i = \nabla_w \mathcal{L}_{\text{CE}}(f_w(x_i), y_i)$ hesaplanır. Herhangi bir tekil pencerenin model güncellemesi üzerindeki maksimum etkisini (duyarlılığını) sınırlandırmak amacıyla $g_i$ vektörü $C > 0$ eşiğinde $L_2$ norm kırpmasına (*gradient clipping*) tabi tutulur ve ardından kırpılmış gradyanların toplamına (5) uyarınca $\sigma$ gürültü çarpanıyla ölçeklenmiş Gauss gürültüsü eklenir [9], [12]:
$$\tilde{g}_i = \frac{g_i}{\max\left(1, \frac{\|g_i\|_2}{C}\right)}, \quad \hat{g}_{\mathcal{B}} = \frac{1}{|\mathcal{B}|} \left( \sum_{i \in \mathcal{B}} \tilde{g}_i + \mathcal{N}\left(0, \sigma_k^2 C^2 \mathbf{I}_d\right) \right) \tag{5}$$
Yerel model parametreleri gürültülü ortalama gradyan $\hat{g}_{\mathcal{B}}$ kullanılarak güncellenir.

#### 3) Rényi Diferansiyel Gizliliği (`RDP`) Muhasebesi ve Gizlilik Kapsamının Tanımı
$R$ iletişim turu ve tur başına $E$ yerel epoch boyunca tekrarlanan gradyan güncellemelerinde biriken toplam gizlilik kaybı, klasik bileşim teoremlerine kıyasla çok daha sıkı sınırlar sunan **Rényi Diferansiyel Gizliliği (`RDP`)** [10] ile takip edilir. Bir rastgeleleştirilmiş mekanizma $\mathcal{M}$, yalnızca tek bir veri kaydı bakımından farklılaşan komşu veri kümeleri $D, D'$ için $\alpha > 1$ mertebeli Rényi diverjansı $D_\alpha(\mathcal{M}(D) \| \mathcal{M}(D')) \le \rho$ koşulunu sağlıyorsa $(\alpha, \rho)$-RDP garantisine sahiptir [10]. İstemci $k$'nın $T_{\text{steps}} = R \cdot E \cdot |\mathcal{B}_k|$ toplam yerel adımı boyunca biriken $\rho(\alpha)$ bütçesi, hedef hata olasılığı $\delta \in (0, 1)$ için standart $(\varepsilon, \delta)$-DP garantisine (6) ile aktarılır [10], [12]:
$$\varepsilon(\delta) = \min_{\alpha > 1} \left\{ \rho(\alpha) + \frac{\ln(1/\delta)}{\alpha - 1} \right\} \tag{6}$$
Deneylerde $\delta < 1 / N_{\text{train}}$ ilkesine uygun olarak $\delta = 10^{-4}$ sabitlenmiş ve iki farklı gizlilik rejimi ($\varepsilon_1$ sıkı gizlilik ve $\varepsilon_2$ esnek gizlilik) için her istemcinin tam $R$. tur sonunda hedef $\varepsilon$ bütçesine ulaşmasını sağlayan $\sigma_k$ gürültü çarpanları kalibre edilmiştir.

**Gizlilik Birimi ve Kapsam Sınırı:** Bilimsel şeffaflık açısından vurgulanmalıdır ki bu çalışmada uygulanan mekanizma, istemcinin tüm yerel veri kümesini tek seferde maskeleyen *istemci düzeyi (client/user-level) DP* [11] değil, her istemcinin yerel eğitimindeki bireysel sensör pencerelerini ($x_i$) koruyan **örnek düzeyi (sample-level) yerel DP-SGD** garantisidir. UCI HAR gibi katılımcı sayısının az ($K=17$) olduğu giyilebilir sensör senaryolarında sunucu düzeyinde istemci kırpma ve gürültü ekleme işlemi sinyal-gürültü oranını tamamen yıkıma uğrattığından, literatürdeki standart uygulama doğrultusunda örnek düzeyi `DP-SGD` benimsenmiş ve kümülatif $(\varepsilon, \delta)$ bütçesi her istemci için kalıcı `RDPAccountant` üzerinden kesin olarak raporlanmıştır.

---

### D. Eğitim Sonrası Statik `INT8` Model Kuantizasyonu (`PTQ`) ve Son İşleme Özelliği

Federatif eğitim tamamlandıktan sonra elde edilen 32-bit kayan nokta (`FP32`) küresel modellerin kaynak kısıtlı uç cihazlarda düşük bellek ayak iziyle çalıştırılabilmesi için **Eğitim Sonrası Statik Kuantizasyon (*Post-Training Static Quantization* — PTQ)** [14], [15] uygulanmaktadır. Gerçel değerli bir tensör elemanı $r \in \mathbb{R}$, ölçek faktörü $S \in \mathbb{R}^+$ ve tam sayı sıfır noktası $Z \in \mathbb{Z}$ parametreleriyle 8-bit tam sayı ızgarasına ($[q_{\min}, q_{\max}]$) (7)'deki doğrusal afin dönüşümle eşlenir [14]:
$$q = \text{clip}\left( \left\lfloor \frac{r}{S} \right\rceil + Z, \, q_{\min}, \, q_{\max} \right), \quad \hat{r} = S \cdot (q - Z) \tag{7}$$

Kuantizasyon doğruluğunu korumak amacıyla Nagel vd. [15] ve Gholami vd. [16] tarafından önerilen en iyi uygulama ilkeleri takip edilmiştir:
* **Ağırlık Kuantizasyonu:** `Conv1d` ve `Linear` katmanlarının ağırlık tensörleri için sıfır noktası ek yükünü ortadan kaldıran **kanal başına simetrik (*per-channel symmetric*, `qint8`, $Z=0$, $[-128, 127]$)** şema kullanılmıştır.
* **Aktivasyon Kalibrasyonu (Sıfır Test Sızıntısı):** Ara katman aktivasyonlarının dinamik aralıklarını ($[r_{\min}, r_{\max}]$) belirleyen ölçek ve sıfır noktası parametreleri (**tensör başına asimetrik**, `quint8`, $[0, 255]$), test kümesine hiçbir şekilde dokunulmaksızın **yalnızca eğitim kümesinden ($\mathcal{D}_{\text{train}}$) rastgele seçilen kalibrasyon mini-yığınları** üzerinden gözlemciler (*observers*) aracılığıyla toplanmıştır.
* **Hibrit Çalışma Sınırı:** Ağdaki tüm evrişim (`QuantizedConv1d`), doğrusal (`QuantizedLinear`), `ReLU` ve havuzlama katmanları 8-bit tam sayı uzayında çalışırken; `DP-SGD` uyumluluğu için kullanılan `GroupNorm` katmanları ince bir `DeQuantStub → GroupNorm → QuantStub` sarmalayıcısı ile kesintisiz biçimde kuantize akışa bağlanmıştır.

**Diferansiyel Gizliliğin Son İşleme Bağışıklığı (*Post-Processing Immunity*):** Diferansiyel gizliliğin temel teoremlerinden biri olan son işleme özelliğine göre [10], [20], $(\varepsilon, \delta)$-DP garantisi sağlayan bir mekanizmanın çıktısı olan küresel model ağırlıklarına ($w_{\text{FP32}}$), gizli eğitim verisine yeniden erişmeksizin deterministik bir nicemleme dönüşümü uygulamak gizlilik garantisini zayıflatmaz. Kalibrasyon adımı da yalnızca mevcut eğitim verisi istatistikleriyle sınırlı olduğundan ve model ağırlıklarında ek bir gradyan optimizasyonu yapılmadığından, elde edilen `INT8` modeller (`E3, E5, E7`), türetildikleri `FP32` modellerin (`E2, E4, E6`) $(\varepsilon, \delta)$ gizlilik düzeyini korurken model boyutunu yaklaşık **2,8 kat** küçültmektedir.
