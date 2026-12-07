# Federatif İnsan Aktivite Tanımada Diferansiyel Gizlilik ve Kuantizasyonun Birlikte Etkisi

### *Evaluating the Joint Impact of Differential Privacy and Quantization on Federated Human Activity Recognition*

---

## Özet

Akıllı telefon ve giyilebilir sensörlerle yürütülen insan aktivite tanıma uygulamaları, sürekli kaydedilen hareket serilerinin kişisel davranış izlerini barındırması nedeniyle ciddi mahremiyet riskleri taşır; uç cihazların kısıtlı bellek kaynakları ise model sıkıştırmayı zorunlu kılar. Bu çalışmada federatif öğrenme, örnek düzeyi diferansiyel gizlilikli stokastik gradyan inişi ve eğitim sonrası statik sekiz bit tamsayı kuantizasyonunun sınıflandırma başarımı ile kaynak tüketimi üzerindeki ortak etkisi incelenmektedir. UCI HAR veri kümesinin dokuz kanallı ham eylemsizlik sinyalleri üzerinde veri sızıntısını önleyen kişi bazlı bir ayrım (17 eğitim, 4 doğrulama ve 9 test katılımcısı) uygulanmış; her iki mekanizmayla uyumlu grup normalizasyonu tabanlı hafif bir tek boyutlu evrişimli sinir ağı (41.286 parametre) tasarlanmıştır. Flower ve Opacus kullanılarak gizliliksiz eğitim ile iki farklı gizlilik bütçesi (epsilon 3,0 ve 8,0), kayan noktalı ve sekiz bit tamsayı temsilleriyle yedi deney koşulunda üç rastgele tohumla değerlendirilmiştir. Gizliliksiz federatif model %90,02 doğrulukla merkezi üst sınıra (%93,67) yaklaşırken, ılımlı gizlilik bütçesi (%81,23) sıkı gizliliğe (%70,92) kıyasla dinamik yürüyüş sınıflarını çok daha iyi korumuştur. Sekiz bit kuantizasyon ise gürültülü modellerde ek doğruluk kaybı yaratmamış (%81,34), model boyutunu 2,80 kat küçültmüş ve tepe çıkarım belleğini %42,0 azaltmıştır.

**Anahtar Kelimeler—** 1D-CNN, diferansiyel gizlilik, eğitim sonrası kuantizasyon, federatif öğrenme, insan aktivite tanıma, Rényi diferansiyel gizliliği, UCI HAR.

---

## Abstract

Continuous inertial sensing on smartphones and wearables makes human activity recognition practical for daily health monitoring, yet uploading raw motion streams to a central server exposes personal routines and gait signatures. Tight memory limits on edge hardware also call for compact networks rather than full-precision models. This paper empirically evaluates how federated learning, sample-level differentially private stochastic gradient descent, and post-training static eight-bit integer quantization interact within a unified activity recognition pipeline. Working on the nine raw inertial channels of the UCI HAR benchmark under a strict subject-wise split (17 training, 4 validation, and 9 test participants), we build a 41,286-parameter one-dimensional convolutional neural network using group normalization to support both per-sample gradient clipping and static integer conversion. Across seven experimental conditions repeated over three random seeds in Flower and Opacus, we compare non-private training against strict (epsilon 3.0) and moderate (epsilon 8.0) privacy budgets in floating-point and eight-bit formats. Non-private federated training reaches 90.02% test accuracy versus 93.67% centrally, while moderate privacy retains 81.23% accuracy compared with 70.92% under strict noise. Static eight-bit quantization introduces no cumulative accuracy loss on noisy models, reaching 81.34% accuracy while shrinking disk footprint by 2.80 times and peak inference memory by 42.0%.

**Index Terms—** 1D-CNN, differential privacy, federated learning, human activity recognition, post-training quantization, Rényi differential privacy, UCI HAR.
