# Eğitimden Bağımsız Sabit Normalizasyon Kontrol Deneyi (FP32, 5 Tohum, mean=0 / std=1)

| Koşul | Hedef ε | LR | Test Acc (%) | Macro-F1 (%) | Dinamik Recall | Statik Recall | Çapraz Sızma |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| E4 (Z-score, train-only) | `3.0` | `0.008` | `71.85 ± 4.78` | `68.83 ± 7.26` | `56.16` | `85.80` | `0.85` |
| E4_FIXNORM (sabit 0/1, veri bağımsız) | `3.0` | `0.008` | `64.48 ± 1.45` | `61.53 ± 1.93` | `42.55` | `83.98` | `4.74` |
| E6 (Z-score, train-only) | `8.0` | `0.005` | `78.52 ± 3.46` | `77.20 ± 4.76` | `70.84` | `85.35` | `1.49` |
| E6_FIXNORM (sabit 0/1, veri bağımsız) | `8.0` | `0.005` | `67.16 ± 2.04` | `65.13 ± 2.75` | `48.62` | `83.64` | `7.11` |

## Eşleştirilmiş Farklar (Sabit 0/1 − Train-Only Z-score, n = 5, df = 4)

| Çift | Metrik | Ort. Fark ± SD (pp) | %95 GA | p (eşl. t) |
| :---: | :---: | :---: | :---: | :---: |
| `E4_FIXNORM - E4` | Acc | `-7.37 ± 3.62` | `[-11.87, -2.87]` | `0.0104` |
| `E4_FIXNORM - E4` | Macro-F1 | `-7.29 ± 5.97` | `[-14.71, +0.12]` | `0.0523` |
| `E6_FIXNORM - E6` | Acc | `-11.36 ± 1.61` | `[-13.36, -9.36]` | `0.0001` |
| `E6_FIXNORM - E6` | Macro-F1 | `-12.08 ± 2.14` | `[-14.73, -9.42]` | `0.0002` |
