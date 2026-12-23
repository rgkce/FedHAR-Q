# Federatif İnsan Aktivite Tanımada Diferansiyel Gizlilik ve Kuantizasyonun Birlikte Etkisi

### *Evaluating the Joint Impact of Differential Privacy and Quantization on Federated Human Activity Recognition*

---

## Özet

Akıllı telefon ve giyilebilir sensörlerle yürütülen insan aktivite tanıma uygulamaları, sürekli kaydedilen hareket serilerinin kişisel davranış izlerini barındırması nedeniyle ciddi mahremiyet riskleri taşır; uç cihazların kısıtlı bellek kaynakları ise model sıkıştırmayı zorunlu kılar. Bu çalışmada federatif öğrenme, kişi düzeyinde değil örnek/pencere düzeyinde koruma sağlayan diferansiyel gizlilikli stokastik gradyan inişi ve eğitim sonrası statik sekiz bit tamsayı kuantizasyonunun sınıflandırma başarımı ile kaynak tüketimi üzerindeki ortak etkisi incelenmektedir. UCI HAR veri kümesinin dokuz kanallı ham eylemsizlik sinyalleri üzerinde veri sızıntısını önleyen kişi bazlı bir ayrım (17 eğitim, 4 doğrulama ve 9 test katılımcısı) uygulanmış; grup normalizasyonu kullanan 41.286 parametreli hafif bir tek boyutlu evrişimli sinir ağı tasarlanmıştır. Gizli eğitim verisine yeniden erişmeyen ayrık vekil kalibrasyon protokolüyle son işleme bağışıklığı korunmuş; tüm istemcilerde bireysel Rényi gizlilik bütçeleri doğrulanarak yedi deney koşulu beş rastgele tohumla (35 koşu) değerlendirilmiştir. Gizliliksiz federatif model %90,02 doğrulukla merkezi üst sınıra (%93,47) yaklaşmış; karmaşıklık matrisleri gizlilik gürültüsünün statik duruşları (%85,80 doğru tanıma) korurken dinamik yürüyüş sınıflarını kendi içinde karıştırdığını göstermiştir. Sekiz bit kuantizasyon model boyutunu 2,80 kat küçültüp tepe belleği %42,0 azaltırken masaüstü işlemci gecikmesini artırmış, ancak gürültülü modellerde yıkıcı kayıp doğurmamıştır.

**Anahtar Kelimeler—** 1D-CNN, diferansiyel gizlilik, eğitim sonrası kuantizasyon, federatif öğrenme, insan aktivite tanıma, Rényi diferansiyel gizliliği, UCI HAR.

---

## Abstract

Continuous human activity recognition on smartphones and wearable sensors exposes personal behavioral routines when raw inertial recordings leave user devices, whereas tight memory budgets on edge hardware demand compact neural inference. This paper investigates the combined effect of federated learning, sample-level differentially private stochastic gradient descent, and static eight-bit post-training integer quantization on classification utility and edge resource consumption. Using nine-channel raw inertial signals from the UCI Human Activity Recognition dataset under a subject-disjoint split (17 training, 4 validation, and 9 test participants), we train a 41,286-parameter one-dimensional convolutional neural network with group normalization. To preserve strict post-processing immunity, static activation ranges are calibrated solely on the disjoint validation proxy split without revisiting private client data, and individual Rényi privacy budgets are verified across all 17 clients over five random seeds (35 runs). Non-private federated training reaches 90.02% test accuracy against the 93.47% centralized baseline. Pooled six-class confusion matrices reveal that privacy noise leaves static postures intact (85.80% recall even under the strictest budget) while confining over 97% of dynamic errors to intra-gait confusion among walking and stair classes. Eight-bit quantization avoids destructive error compounding, compressing model size by 2.80 times and cutting peak memory by 42.0%.

**Index Terms—** 1D-CNN, differential privacy, federated learning, human activity recognition, post-training quantization, Rényi differential privacy, UCI HAR.
