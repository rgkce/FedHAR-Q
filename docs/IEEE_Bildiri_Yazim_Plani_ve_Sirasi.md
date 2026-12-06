# FedHAR-Q — IEEE Konferans Bildirisi Adım Adım Yazım Planı ve En Doğru Yazım Sırası

**Bildiri Başlığı (TR):** Federated İnsan Aktivite Tanımada Diferansiyel Gizlilik ve Kuantizasyonun Birlikte Etkisi  
**Bildiri Başlığı (EN):** *Evaluating the Joint Impact of Differential Privacy and Quantization on Federated Human Activity Recognition*  
**Format:** IEEE Çift Sütunlu Konferans Bildirisi Şablonu (Standart 5–6 Sayfa)

---

## 💡 Temel Kural: Bildiri Baştan Sona (Özet'ten Sonuç'a) Doğru Yazılmaz!

Akademik bir IEEE bildirisini en hızlı, en tutarlı ve hiç tıkanmadan yazmanın altın kuralı **"İçten Dışa (Inside-Out) Yazım Sırası"** kullanmaktır:
1. Önce **Literatür (`Bölüm II`)** ve **Teknik Çekirdek (`Bölüm III: Yöntem` + `Bölüm IV: Deneysel Kurulum`)** yazılır (çünkü ne yaptığımız ve sayılarımız yüzde yüz bellidir).
2. Ardından elimizdeki tablo ve grafiklere bakarak **Bulgular ve Yorumlar (`Bölüm V: Sonuçlar` + `Bölüm VI: Tartışma` + `Bölüm VII: Sınırlılıklar`)** yazılır.
3. Sonra bu bulgulara göre okuyucuyu hazırlayan **Çerçeve (`Bölüm I: Giriş` + `Bölüm VIII: Sonuç`)** yazılır.
4. **En son ise `Özet (Abstract)`** yazılır! (Çünkü Özet, bitmiş bildirinin 150–200 kelimelik vitrinidir; ana metin bitmeden yazılan özet mutlaka sonradan değişmek zorunda kalır).

---

## 📋 6 Adımlı En Doğru IEEE Bildiri Yazım Sırası

### ✅ 1. Adım: Bölüm II — İlgili Çalışmalar (Related Work) ve Kaynakça *(HAZIR!)*
- **Neden İlk Sıra?** 20 makalemizi (`[1]`–`[20]`) zaten taradık ve araştırma boşluğumuzu (Research Gap) belirledik. Literatür bölümünün hazır olması, diğer tüm bölümlerde hangi makaleye hangi numarayla (`[1]`, `[5]`, `[9]`, `[10]`, `[12]`, `[14]`) atıf yapacağımızı sabitler.
- **İçerik (5 Alt Başlık — `II-A`..`II-E`):**
  - *A. Sensör Tabanlı HAR ve UCI HAR Kıyaslamaları* (`[1]`–`[4]`)
  - *B. Federatif Öğrenme Temelleri ve Dağıtık HAR* (`[5]`–`[8]`)
  - *C. Derin Öğrenme ve FL'de Diferansiyel Gizlilik* (`[9]`–`[13]`)
  - *D. Model Kuantizasyonu (FP32 $\rightarrow$ INT8) ve Çıkarım Verimliliği* (`[14]`–`[16]`)
  - *E. FL'de DP ve Kuantizasyon Birlikteliği: Araştırma Boşluğu* (`[17]`–`[20]`) + **Tablo I (Literatür Karşılaştırma Tablosu)**
- **Hazır Dosyalarımız:** `paper/manuscript/Bolum_2_Ilgili_Calismalar.docx` ve `paper/references/IEEE_Kaynakca.md`.

---

### ✅ 2. Adım: Bölüm III — Yöntem (Methodology) *(HAZIR!)*
- **Neden 2. Sıra?** Kodlamada kurduğumuz matematiksel ve mimari yapıyı formülleriyle anlatan bölümdür; deney sonuçlarından bağımsızdır ve en kolay yazılan teknik bölümdür.
- **İçerik (4 Alt Başlık — `III-A`..`III-D`):**
  - **A. UCI HAR Veri Kümesi ve Sıfır Sızıntılı Kişi Bazlı (Subject-Wise) Protokol:** 9 kanallı ham eylemsizlik sinyalleri `(9, 128)`, 30 katılımcının `17 Eğitim (5,879) / 4 Doğrulama (1,473) / 9 Test (2,947)` olarak ayrılması ($\text{Kesişim} = \emptyset$) ve sadece eğitimden hesaplanan Z-score normalizasyonu.
  - **B. DP ve Kuantizasyon Uyumlu Hafif 1D-CNN Mimarisi (`FedHAR1DCNN`):** 3 evrişim bloğu + 2 tam bağlantılı katman (`41,286` parametre, `167.29 KB` FP32). Neden `BatchNorm1d` yerine örnek-içi `GroupNorm(8, C)` seçildiği (`[12]`) ve **Tablo II (Mimari Katman Tablosu)**.
  - **C. Federatif Öğrenme (`FedAvg`) ve Örnek Düzeyi DP-SGD / Rényi DP Muhasebesi:**
    - `FedAvg` ağırlıklı ortalama denklemi (`[5]`): $w^{(t+1)} = \sum_{k=1}^{K} \frac{n_k}{N} w_k^{(t+1)}$.
    - Yerel eğitimde örnek bazlı gradyan kırpma ($C=2.0$) ve Gauss gürültüsü ($\mathcal{N}(0, \sigma^2 C^2 I)$) denklemi (`[9]`).
    - Rényi DP (`RDPAccountant` `[10]`) ile $(\varepsilon, \delta)$ bütçe takibi ve **örnek düzeyi (sample-level) DP ile istemci düzeyi (client-level) DP (`[11]`) arasındaki kapsam farkının açıkça tanımlanması** (Görev dokümanı zorunlu kuralı).
  - **D. Eğitim Sonrası Statik INT8 Kuantizasyon (PTQ):** Afin ölçek ($S$) ve sıfır noktası ($Z$) denklemi ($q = \text{round}(r/S) + Z$ `[14]`, `[15]`), 20 eğitim mini-batch'i ile kalibrasyon, `FloatGroupNormWrapper` yapısı ve DP son işleme bağışıklığı (*post-processing immunity* `[10]`, `[20]`).
- **Hazır Dosyalarımız:** `paper/manuscript/Bolum_3_Yontem.docx` ve `paper/manuscript/Bolum_3_Yontem.md`.

---

### ✅ 3. Adım: Bölüm IV — Deneysel Kurulum (Experimental Setup) *(HAZIR!)*
- **Neden 3. Sıra?** Yöntemde anlatılan formüllerin hangi somut sayılarla ve hangi yazılım ortamında çalıştırıldığını belgeleyen bölümdür; okuyucunun deneyleri birebir tekrarlayabilmesini sağlar.
- **İçerik (3 Alt Başlık — `IV-A`..`IV-C`):**
  - **A. Donanım ve Yazılım Çalıştırma Ortamı:** `Intel64 (x86_64, 8 fiziksel / 16 mantıksal çekirdek, 16 GB RAM)`, `Python 3.13.7`, `PyTorch 2.12.0+cpu` (`onednn`), `Flower 1.43.0` `[8]`, `Opacus 1.6.0` `[12]`, `Scikit-Learn 1.6.1`, CPU tabanlı simülasyon ortamı (fiziksel güç ölçümü yapılmadığı için enerji iddiasında bulunulmaması).
  - **B. Deney Matrisi (`E1`–`E7`), Hiperparametreler ve Tekrarlanabilirlik:**
    - **Tablo III (E1–E7 Deney Matrisi ve Hiperparametre Konfigürasyonu):** $K=17$ istemci, $R=30$ tur, $E=2$ yerel epoch, `batch_size=64`, $\delta=10^{-4}$, $C=2.0$, $\varepsilon_1=3.0$ ($\sigma=4.3911$), $\varepsilon_2=8.0$ ($\sigma=2.0334$).
    - Doğrulama kümesi (4 kişi) üzerinden model seçimi, 20 eğitim mini-batch'i ile INT8 kalibrasyonu ve **3 rastgele tohum (`42, 123, 999`)** ile toplam 21 deney koşusu.
  - **C. Değerlendirme ve Sistem Performans Ölçütleri:** Accuracy (%), Macro-F1 (%), Sınıf bazlı F1, Model Boyutu (KB), Tepe Çıkarım Belleği (KB), Çıkarım Gecikmesi (ms — 50 ısınma + 500 tekrar) ve FL İletişim Yükü (`Denklem (8)`, MB).
- **Hazır Dosyalarımız:** `paper/manuscript/Bolum_4_Deneysel_Kurulum.docx` ve `paper/manuscript/Bolum_4_Deneysel_Kurulum.md`.

---

### ✅ 4. Adım: Bölüm V — Deneysel Sonuçlar (Experimental Results) *(HAZIR!)*
- **Neden 4. Sıra?** Yöntem ve kurulum tanımlandıktan sonra doğrudan `result/tables/` ve `paper/figures/` içindeki hazır tablo ve grafiklerimizi sunduğumuz bölümdür.
- **İçerik (4 Alt Başlık — `V-A`..`V-D`):**
  - **A. Merkezi ve Federatif Temel (Baseline) Sonuçları (`E1` vs. `E2`):** **Tablo IV (Ana Sonuç Tablosu: 3 Tohum Ortalama ± Std)** ve **Şekil 1 (`fig1`)** üzerinden `E1 (%93.67 ± 0.65)` ile `E2 (%90.02 ± 0.74)` karşılaştırması ve `160.64 MB` iletişim yükü.
  - **B. Diferansiyel Gizliliğin Doğruluk ve Yakınsama Üzerindeki Etkisi (`E4` ve `E6` — RQ1):** **Şekil 3 (`fig3`)** üzerinden $\varepsilon_2=8.0$ (`%81.23 ± 3.22`) ve $\varepsilon_1=3.0$ (`%70.92 ± 7.55`) sonuçları, yakınsama eğrileri ve RDP bütçe harcama eğrisi.
  - **C. INT8 Kuantizasyon ve DP × Kuantizasyon Etkileşimi (`E3, E5, E7` — RQ2):** **Şekil 2 (`fig2`)** üzerinden `FP32` vs. `INT8` farklarının (`E2→E3: -0.05%`, `E6→E7: +0.11%`, `E4→E5: -0.51%`) analizi.
  - **D. Kaynak Verimliliği ve Aktivite Sınıfı Bazında Başarım Analizi (`RQ3`):** **Tablo V (Sınıf Bazlı F1 Tablosu)** ve **Şekil 4 (`fig4`)** üzerinden model boyutunun `167.29 KB` $\rightarrow$ `59.78 KB` (`2.80×`) ve tepe belleğin `327.64 KB` $\rightarrow$ `189.95 KB` (`%42`) küçülmesi; 6 aktivite sınıfının F1 ısı haritası.
- **Hazır Dosyalarımız:** `paper/manuscript/Bolum_5_Deneysel_Sonuclar.docx` (4 şekil, 2 tablo ve 159 gerçek Word denklemi gömülü) ve `paper/manuscript/Bolum_5_Deneysel_Sonuclar.md`.

---

### ✅ 5. Adım: Bölüm VI — Tartışma (Discussion) ve Bölüm VII — Sınırlılıklar (Limitations) *(HAZIR!)*
- **Neden 5. Sıra?** Sonuçlar bölümünde *"Ne çıktı?"* sorusunu gösterdikten sonra, burada *"Neden öyle çıktı ve pratikte ne anlama geliyor?"* sorusunu 3 Araştırma Sorumuza (**RQ1, RQ2, RQ3**) başlık başlık cevap vererek tartışırız.
- **İçerik:**
  - **Bölüm VI (Tartışma):**
    1. *RQ1 Yanıtı:* Non-IID kullanıcı heterojenliği (`SITTING` vs `STANDING` kemer açısı farkı) ve DP gürültüsünün yüksek frekanslı yürüyüş sınıflarına frekans-seçici etkisi.
    2. *RQ2 Yanıtı:* INT8 yuvarlamasının DP gürültüsü üzerinde neden yıkıcı olmadığı (hatta $\varepsilon_2=8.0$'da düşük geçiren filtre / *denoising regularizer* etkisi yaptığı ve RDP son işleme bağışıklığını koruduğu).
    3. *RQ3 Yanıtı:* Bellek kazancı (`2.80×`), `GroupNorm` geçiş kancasının gecikmeye etkisi (`1.32 ms << 1280 ms` gerçek zamanlı karar aralığının `%0.1`'i) ve **`E7` ($\varepsilon_2=8.0$ + INT8)** koşulunun uç cihazlar için en ideal denge noktası olması.
  - **Bölüm VII (Sınırlılıklar — Görev Dokümanı Zorunlu Bölümü):**
    1. Gizlilik kapsamının istemci düzeyi (user-level) değil örnek düzeyi (sample-level) olması ve ampirik saldırı testleriyle karıştırılmaması,
    2. Deneylerin CPU simülasyon ortamında yürütülmesi ve fiziksel güç ölçümü yapılmadığı için enerji tasarrufu iddiasında bulunulmaması,
    3. UCI HAR ve `INT8 PTQ` kapsam sınırları.
- **Hazır Dosyalarımız:** `paper/manuscript/Bolum_6_ve_7_Tartisma_ve_Sinirliliklar.docx` ve `paper/manuscript/Bolum_6_ve_7_Tartisma_ve_Sinirliliklar.md`.

---

### ✅ 6. Adım (Son Adım): Bölüm I — Giriş (Introduction), Bölüm VIII — Sonuç (Conclusion) ve Özet (Abstract) *(HAZIR!)*
- **Neden En Son?** Tüm teknik detaylar, sayılar ve tartışmalar artık masada olduğu için Giriş, Sonuç ve Özet bölümlerini ana metinle **%100 tutarlı** şekilde tek seferde yazdık:
  - **Özet (Abstract) ve Anahtar Kelimeler (Index Terms):** Hem Türkçe (*Özet + Anahtar Kelimeler*) hem İngilizce (*Abstract + Index Terms*) IEEE formatında hazırlandı (`paper/manuscript/Bolum_0_Ozet_ve_Anahtar_Kelimeler.docx`).
  - **Bölüm I (Giriş):** HAR problemi, gizlilik ve uç cihaz motivasyonu, literatür boşluğu, **RQ1–RQ3** ve **4 maddelik temel katkı (Contributions)** ile makale organizasyonu hazırlandı (`paper/manuscript/Bolum_1_Giris.docx`).
  - **Bölüm VIII (Sonuç ve Gelecek Çalışmalar):** Temel sayısal bulguların sentezi ve 4 somut gelecek çalışma yönelimi hazırlandı (`paper/manuscript/Bolum_8_Sonuc_ve_Gelecek_Calismalar.docx`).

---

## 📊 IEEE Şablonunda Sayfa Bütçesi ve Tamamlanma Tablosu (Toplam ~6 Sayfa)

| Sıra | IEEE Bölüm Başlığı | Tahmini Uzunluk | İçerdiği Tablo / Şekil | Yazım Durumu |
| :---: | :--- | :---: | :--- | :---: |
| **6** | **Başlık, Özet (Abstract) & Anahtar Kelimeler** | `~0.4 Sayfa` | — | ✅ **Tamamlandı** |
| **6** | **I. Giriş (Introduction)** | `~0.8 Sayfa` | — | ✅ **Tamamlandı** |
| **1** | **II. İlgili Çalışmalar (Related Work)** | `~1.2 Sayfa` | **Tablo I** (Literatür Karşılaştırması) | ✅ **Tamamlandı** |
| **2** | **III. Yöntem (Methodology)** | `~1.0 Sayfa` | **Tablo II** (1D-CNN) + Denklem (1)–(7) | ✅ **Tamamlandı** |
| **3** | **IV. Deneysel Kurulum (Experimental Setup)** | `~0.6 Sayfa` | **Tablo III** (E1–E7 Matrisi) + Denklem (8) | ✅ **Tamamlandı** |
| **4** | **V. Deneysel Sonuçlar (Experimental Results)** | `~1.0 Sayfa` | **Tablo IV–V** + **Şekil 1–4** | ✅ **Tamamlandı** |
| **5** | **VI. Tartışma (Discussion) & VII. Sınırlılıklar** | `~0.6 Sayfa` | — | ✅ **Tamamlandı** |
| **6** | **VIII. Sonuç (Conclusion) & Kaynakça (`[1]`–`[20]`)** | `~0.6 Sayfa` | 20 IEEE Kaynakça Maddesi | ✅ **Tamamlandı** |
