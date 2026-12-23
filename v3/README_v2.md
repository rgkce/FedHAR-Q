# FedHAR-Q v2 — Danışman Revizyonu Paketi (Tamamen İzole Sürüm)

Bu klasör (`v2/`), kök dizindeki ilk çalışmanın (`code/`, `tests/`, `result/`, `paper/`, `docs/`) **tek bir dosyasına bile dokunulmadan** danışman geri bildirimleri doğrultusunda hazırlanmış bağımsız **v2** sürümüdür.

## v1 ile v2 Arasındaki Metodolojik İyileştirmeler

1. **INT8 Kalibrasyonunda Saf Post-Processing Diferansiyel Gizlilik Garantisi (`Δε = 0`):**
   - `v1`'de statik `INT8` aktivasyon kalibrasyonu eğitim kümesinden (`D_train`) 20 yığın kullanıyordu.
   - `v2`'de (`v2/code/quantization/quantize.py`) 17 istemcinin gizli eğitim verisine (`D_train`) erişim tamamen kesilmiş; kalibrasyon katılımcı kesişimi boş küme olan **4 kişilik ayrık doğrulama/vekil kümesi (`val_proxy` / `D_val`)** üzerinden yürütülmüştür (`S_val ∩ S_train = ∅`, `S_val ∩ S_test = ∅`).
   - Ayrıca `v2/result/tables/calibration_privacy_audit.csv` dosyasında `val_proxy`, verisiz sentetik `data_free_gaussian` ($\mathcal{N}(0,1)$) ve tanısal `train_private` protokolleri karşılaştırılmıştır.

2. **17 İstemcinin Tamamı İçin Bireysel Epsilon ($\varepsilon_k$) ve Poisson Alt-Örnekleme Doğrulaması:**
   - `v2/code/privacy/dp_engine.py` içinde Opacus'un teorik RDP varsayımına tam uyumlu **`DPDataLoader` (Poisson subsampling)** ve sabit beklenen yığın boyutu (`expected_batch_size`) etkinleştirilmiştir.
   - Her istemcinin yerel örnek sayısı ($281 \le n_k \le 408$) için $\delta = 10^{-4} \ll 1/n_k$ koşulu ve 30. tur sonundaki bireysel $\varepsilon_{k, 30}$ değerleri `v2/result/tables/per_client_dp_audit.csv` tablosunda 17 istemcinin tamamı için tek tek doğrulanmıştır.

3. **5 Rastgele Tohum (`35` Bağımsız Koşu):**
   - Tohum kümesi `[42, 123, 999, 2024, 777]` olarak 5'e çıkarılmış ve tüm `E1`–`E7` matrisi `7 × 5 = 35` koşu üzerinden raporlanmıştır.

4. **Tüm Deney Koşulları (`E1`–`E7`) İçin Confusion Matrix ve Dinamik vs. Statik Aktivite Analizi:**
   - 5 tohum üzerinden birleştirilmiş (`14.735` test tahmini/koşul) satır-normalize `6×6` karmaşıklık matrisleri (`fig5_confusion_matrices_E1_E7`) ve `3×3 Dinamik Hareket Bloğu` ile `3×3 Statik Duruş Bloğu` içi/arası karışma oranları (`dynamic_vs_static_confusion_summary.csv`) üretilmiştir.

5. **2 Sütunlu Kapsamlı IEEE A4 Tam Bildiri (`v2/paper/` — Türkçe ve İngilizce):**
   - Güncel 5 tohumluk sonuçlar, 21 satırlık literatür karşılaştırması, 5 alt başlıklı yöntem, 6 tablo ve 5 şekille hem Türkçe hem İngilizce 2 sütunlu IEEE A4 bildirileri (`11 sayfa`: ~8 sayfa metin + tablo/şekiller) `v2/paper/` altında üretilmiştir.

## Çalıştırma Komutları

```powershell
# 1. v2 Birim Testlerini (19 test) Çalıştırma
python v2/run_v2.py --test

# 2. 5 Tohumluk (35 Koşu) Deney Matrisi ve Gizlilik/Kalibrasyon Denetimlerini Çalıştırma
python v2/run_v2.py --run-all

# 3. Özet Tabloları ve E1-E7 Confusion Matrix Dahil Şekilleri Yeniden Üretme
python v2/run_v2.py --export
```
