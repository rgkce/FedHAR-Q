# FedHAR-Q — Temel Deney Sonuçları ve İlerleme Sunumu Özeti (10 Slayt)

Bu doküman, temel deneylerin (`E1`–`E7` × `3 tohum = 21 bağımsız koşu`) tamamlandığını gösteren tablo ve grafik destekli yeni ilerleme sunumunun (`docs/FedHAR_Q_Deney_Sonuclari_Ilerleme_Sunumu.pptx`) slayt akışını ve konuşmacı notlarını özetler.

- **Slayt 1 — Kapak:** Başlık, İngilizce alt başlık ve 4 ana KPI kartı (`21/21 koşu`, `41.286` parametre, `2,80×` sıkıştırma, `E7: %81,34` doğruluk).
- **Slayt 2 — Araştırma Soruları ve İlerleme Tablosu:** `RQ1–RQ3` tanımı + 6 iş paketinin tamamlanma durumu tablosu.
- **Slayt 3 — Veri Hattı ve `FedHAR1DCNN` Tablosu:** `17/4/9` kişi bazlı sıfır sızıntı protokolü + katman/parametre dağılım tablosu (`Tablo II`).
- **Slayt 4 — Deney Matrisi Tablosu (`E1`–`E7`):** Gizlilik hedefleri ($\varepsilon_1=3,0, \varepsilon_2=8,0, \delta=10^{-4}$), kalibre $\sigma$ değerleri ve 3 tohum protokolü (`Tablo III`).
- **Slayt 5 — Ana Sonuç Tablosu (`Tablo IV`):** 9 test katılımcısı üzerinde `Accuracy`, `Macro-F1`, `Boyut (KB)`, `Tepe Bellek (KB)`, `Gecikme (ms)` ve `FL İletişim (MB)` sonuçları.
- **Slayt 6 — Şekil 1 (Sınıflandırma Karşılaştırması):** `fig1_accuracy_f1_comparison.png` + hata çubukları ve `E1 vs E2` analizi.
- **Slayt 7 — Şekil 2 (Yakınsama ve RDP Bütçesi — RQ1):** `fig2_convergence_and_epsilon_curves.png` + 30 tur yakınsama ve `RDPAccountant` analizi.
- **Slayt 8 — Şekil 3 (DP × INT8 Etkileşimi — RQ2):** `fig3_dp_quantization_interaction.png` + yıkıcı hata birikimi olmaması ve hafif düzenlileştirici etki.
- **Slayt 9 — Şekil 4 (Kaynak Verimliliği ve Sınıf Bazlı F1 — RQ3):** `fig4_size_tradeoff_and_per_class_f1.png` + statik/dinamik sınıf ayrımı ve `GroupNorm` gecikme analizi.
- **Slayt 10 — Teslimatlar, Sınırlılıklar ve Sonraki Adımlar:** Tamamlanan çıktılar, bilimsel sınırlar ve nihai bildiri birleştirme adımları.
