# V. EXPERIMENTAL RESULTS

We now present classification, privacy-accounting, calibration-audit, and confusion-matrix measurements across all seven regimes (`E1`–`E7`) evaluated over five random seeds ($\{42, 123, 999, 2024, 777\}$, 35 runs total) on the held-out 9-subject test split ($\mathcal{D}_{\text{test}}$, $2,947$ windows per seed; $14,735$ pooled predictions per regime). Table IV summarizes overall classification and systems metrics, Table V reports the 17-client Poisson RDP audit alongside the three-protocol INT8 calibration audit, and Table VI details per-class F1 scores together with dynamic and static confusion block rates.

### A. Centralized vs. Non-Private Federated Baselines (`E1` vs. `E2`)

As shown in Table IV and Fig. 1, training `FedHAR1DCNN` centrally on pooled windows from all 17 training participants (`E1`, FP32) achieves **`93.47 ± 1.04%` Test Accuracy** and **`93.45 ± 1.04%` Macro-F1**. Keeping raw sensor recordings local and training across 17 isolated participants via `FedAvg` (`E2`, FP32) reaches **`90.02 ± 0.78%` Accuracy** and **`90.11 ± 0.81%` Macro-F1**. Inter-seed standard deviation remains near or below `1.0%` in both baselines, confirming stable convergence of our `GroupNorm` 1D-CNN across pooled and decentralized regimes.

---

### TABLE IV: CLASSIFICATION AND SYSTEM PERFORMANCE ACROSS `E1`–`E7` ON LOCKED UCI HAR TEST SET (5-SEED MEAN $\pm$ STD)

| ID | Training Mode | Privacy Mechanism | Max Spent $\varepsilon_k$ | $\bar{\sigma}_k$ | Precision | Test Accuracy (%) | Test Macro-F1 (%) | Size (KB) | Peak Memory (KB) | Latency (ms) | Comm. (MB) |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **E1** | Centralized | None | $\infty$ | — | `FP32` | **$93.47 \pm 1.04$** | **$93.45 \pm 1.04$** | $167.30$ | $327.64$ | $0.342 \pm 0.060$ | $0.00$ |
| **E2** | Federated (`FedAvg`) | None | $\infty$ | — | `FP32` | **$90.02 \pm 0.78$** | **$90.11 \pm 0.81$** | $167.30$ | $327.64$ | $0.348 \pm 0.059$ | $160.64$ |
| **E3** | Federated (`FedAvg`) | None | $\infty$ | — | **`INT8`** | **$90.04 \pm 0.83$** | **$90.13 \pm 0.86$** | **$59.80$** | **$189.95$** | $1.488 \pm 0.174$ | $160.64$ |
| **E4** | Federated (`FedAvg`) | Poisson `DP-SGD` ($\varepsilon_1=3.0$) | $3.00$ | $4.39$ | `FP32` | **$71.85 \pm 4.78$** | **$68.83 \pm 7.26$** | $167.30$ | $327.64$ | $0.386 \pm 0.028$ | $160.64$ |
| **E5** | Federated (`FedAvg`) | Poisson `DP-SGD` ($\varepsilon_1=3.0$) | $3.00$ | $4.39$ | **`INT8`** | **$71.12 \pm 4.57$** | **$67.75 \pm 7.13$** | **$59.80$** | **$189.95$** | $1.625 \pm 0.170$ | $160.64$ |
| **E6** | Federated (`FedAvg`) | Poisson `DP-SGD` ($\varepsilon_2=8.0$) | $7.99$ | $2.03$ | `FP32` | **$78.52 \pm 3.46$** | **$77.20 \pm 4.76$** | $167.30$ | $327.64$ | $0.371 \pm 0.024$ | $160.64$ |
| **E7** | Federated (`FedAvg`) | Poisson `DP-SGD` ($\varepsilon_2=8.0$) | $7.99$ | $2.03$ | **`INT8`** | **$78.26 \pm 3.42$** | **$76.90 \pm 4.84$** | **$59.80$** | **$189.95$** | $1.591 \pm 0.064$ | $160.64$ |

---

![Fig. 1. Five-seed Test Accuracy and Macro-F1 comparison across conditions E1–E7 (mean ± standard deviation).](../figures-english/fig1_accuracy_f1_comparison.png)

Inspecting Table VI pinpoints the origin of the $3.45$-point gap between `E1` and `E2`. On periodic walking (`E1: 98.04%`, `E2: 98.02%`) and horizontal `LAYING` (`E1: 99.80%`, `E2: 97.96%`), decentralized training matches centralized learning nearly point for point. Almost the entire decentralization penalty concentrates in `SITTING` (`84.71%` $\rightarrow$ `77.89%`) and `STANDING` (`87.84%` $\rightarrow$ `80.91%`), whose static waist-belt inclination varies naturally across individuals. Across 30 communication rounds ($5.355\text{ MB}$/round), `E2` exchanges $160.64\text{ MB}$ of cumulative parameter traffic.

### B. Per-Client Epsilon Verification and Convergence Analysis (`E4`, `E6` — RQ1)

The upper half of Table V summarizes our individual Rényi DP audit across all $17$ clients ($281 \le n_k \le 408$). Varying shard sizes partition the cohort into three exact Poisson step tiers over 30 rounds: 4 smaller clients executing 5 steps/epoch ($T_k = 300$, $q_k = 0.200$), 11 medium clients executing 6 steps/epoch ($T_k = 360$, $q_k = 0.1667$), and 2 larger clients executing 7 steps/epoch ($T_k = 420$, $q_k = 0.1429$). Across all $170$ audited client-seed trajectories ($17\text{ clients} \times 5\text{ seeds} \times 2\text{ DP regimes}$), **170 out of 170 (`100%`)** satisfy $\delta = 10^{-4} \ll 1/n_k$ with local safety ratios $1/(n_k \delta) \in [24.51\times, \, 35.59\times]$ and finish round 30 strictly inside budget: $\varepsilon_{k,30} \in [2.9912, \, 2.9983] \le 3.00$ in `E4/E5` and $\varepsilon_{k,30} \in [7.9939, \, 7.9945] \le 8.00$ in `E6/E7`.

![Fig. 2. (a) Five-seed validation Macro-F1 convergence across 30 rounds and (b) per-client Rényi DP budget envelope across all 17 clients.](../figures-english/fig2_convergence_and_epsilon_curves.png)

Figure 2(a) tracks validation Macro-F1 across communication rounds. Non-private `E2` surpasses `95%` validation Macro-F1 within five rounds. Under moderate privacy (`E6`, $\varepsilon_2 = 8.0$, $\bar{\sigma}_k = 2.03$), feature learning progresses steadily over rounds 1–15 before converging above the `80%` validation band during rounds 20–30 and achieving **`78.52 ± 3.46%` Test Accuracy** (`77.20 ± 4.76%` Macro-F1). Tightening privacy to $\varepsilon_1 = 3.0$ (`E4`, $\bar{\sigma}_k = 4.39$) enlarges per-coordinate noise variance $\bar{\sigma}_k^2$ by $4.67\times$, pulling test accuracy down to **`71.85 ± 4.78%`** (`68.83 ± 7.26%` Macro-F1). In Fig. 2(b), the shaded min–max client $\varepsilon_k$ band remains razor-thin, confirming uniform budget expenditure across all 17 clients.

---

### TABLE V: PER-CLIENT POISSON RDP STEP TIERS (17 CLIENTS) AND STATIC INT8 CALIBRATION PRIVACY AUDIT (5 SEEDS)

| Audit Dimension / Tier | Scope and Parameter Summary | Private $\mathcal{D}_{\text{train}}$ Access | Strict Post-Processing ($\Delta\varepsilon_{\text{PTQ}}$) | Calibrated $\sigma_k$ (`E4` / `E6`) | Spent $\varepsilon_{k,30}$ or Test Accuracy (`E3` / `E5` / `E7`) |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **RDP Tier 1 (4 Clients)** | $n_k \in [281, 316]$, $q_k = 0.2000$, $T_k = 300$, $1/(n_k\delta) \ge 31.6\times$ | Local DP Train | — | $4.7266$ / $2.1765$ | $\varepsilon_{k,30} = 2.9983 \le 3.00$; $\varepsilon_{k,30} = 7.9939 \le 8.00$ |
| **RDP Tier 2 (11 Clients)** | $n_k \in [321, 383]$, $q_k = 0.1667$, $T_k = 360$, $1/(n_k\delta) \ge 26.1\times$ | Local DP Train | — | $4.3359$ / $2.0093$ | $\varepsilon_{k,30} = 2.9912 \le 3.00$; $\varepsilon_{k,30} = 7.9941 \le 8.00$ |
| **RDP Tier 3 (2 Clients)** | $n_k \in [392, 408]$, $q_k = 0.1429$, $T_k = 420$, $1/(n_k\delta) \ge 24.5\times$ | Local DP Train | — | $4.0234$ / $1.8799$ | $\varepsilon_{k,30} = 2.9928 \le 3.00$; $\varepsilon_{k,30} = 7.9945 \le 8.00$ |
| **`val_proxy` (Proposed)** | Disjoint 4-subject $\mathcal{D}_{\text{val}}$ ($20 \times 64$ windows, $\mathcal{S}_{\text{val}} \cap \mathcal{S}_{\text{train}} = \emptyset$) | **No (Zero)** | **Yes ($\Delta\varepsilon = 0$)** | — | **`E3`: 90.04%** (+0.02); **`E5`: 71.12%** (-0.73); **`E7`: 78.26%** (-0.26) |
| **`data_free_gaussian`** | Zero-human-data synthetic tensor $X_{\text{syn}} \sim \mathcal{N}(0, 1)$ | **No (Zero)** | **Yes ($\Delta\varepsilon = 0$)** | — | `E3`: 90.06% (+0.04); `E5`: 71.10% (-0.75); `E7`: 77.75% (-0.78) |
| **`train_private` (Diag.)** | Un-noised $\mathcal{D}_{\text{train}}$ observer (potential range leakage) | Yes (Diagnostic) | No (Unaccounted) | — | `E3`: 90.02% (0.00); `E5`: 70.97% (-0.88); `E7`: 78.20% (-0.32) |

---

### C. Calibration Privacy Audit and `DP-SGD` × `INT8` Interaction (`E3`, `E5`, `E7` — RQ2)

The 45-conversion calibration audit in the lower half of Table V proves that moving activation calibration off private client shards $\mathcal{D}_{\text{train}}$ onto the disjoint 4-subject proxy split $\mathcal{D}_{\text{val}}$ (`val_proxy`) secures strict post-processing immunity ($\Delta\varepsilon_{\text{PTQ}} = 0$) with zero utility penalty. Across every privacy tier, `val_proxy` matches or slightly exceeds diagnostic `train_private` calibration (`E3`: `90.04%` vs. `90.02%`; `E5`: `71.12%` vs. `70.97%`; `E7`: `78.26%` vs. `78.20%`). Even zero-data synthetic $\mathcal{N}(0, 1)$ calibration preserves `90.06%` (`E3`) and `71.10%` (`E5`) thanks to Z-score input standardization and bounded `GroupNorm` activations.

![Fig. 3. Interaction curves comparing FP32 and strict post-processing INT8 PTQ models across privacy regimes for (a) Test Accuracy and (b) Test Macro-F1.](../figures-english/fig3_dp_quantization_interaction.png)

Regarding *RQ2*, Fig. 3 shows the `FP32` (solid) and `INT8` (dashed) profiles overlapping tightly across all three privacy regimes: accuracy shifts by $+0.02$ points in non-private FL (`E2` $\rightarrow$ `E3`), $-0.26$ points under moderate DP (`E6` $\rightarrow$ `E7`), and $-0.73$ points under heavy DP noise (`E4` $\rightarrow$ `E5`). Eight-bit integer discretization does not compound destructively with continuous Gaussian DP weight noise.

### D. Edge Resource Footprint (`RQ3`)

Table IV and Fig. 4(a) quantify on-device resource savings (*RQ3*). Static `INT8` PTQ (`E3`, `E5`, `E7`) compresses serialized checkpoint storage from **`167.30 KB` down to `59.80 KB` (`2.80×` compression, `64.3%` reduction)** across every regime (`Conv1d` and `Linear` weights shrink by the full $4.0\times$ factor while `~19 KB` remains in FP32 `GroupNorm` affine parameters and per-channel scale metadata). Peak single-window inference RAM drops from **`327.64 KB` to `189.95 KB` (`42.0%` memory saving)**. Single-window (`1 × 9 × 128`) CPU latency measures `0.34`–`0.39 ms` in FP32 and `1.49`–`1.63 ms` in INT8 due to `DeQuantStub`/`QuantStub` transitions around `GroupNorm`, occupying just **`0.12%`** of the `1,280 ms` real-time window stride.

![Fig. 4. (a) Model disk size (KB) vs. Test Accuracy (%) trade-off and (b) five-seed mean per-activity F1 heatmap across E1–E7.](../figures-english/fig4_size_tradeoff_and_per_class_f1.png)

---

### TABLE VI: PER-ACTIVITY TEST F1 SCORES AND DYNAMIC / STATIC CONFUSION BLOCK ANALYSIS (%, 5-SEED MEAN $\pm$ STD)

| ID | `WALKING` | `UPSTAIRS` | `DOWNSTAIRS` | `SITTING` | `STANDING` | `LAYING` | Dynamic Block Recall | Static Block Recall | Mean Cross-Block Leak |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **E1** | $98.04 \pm 0.97$ | $95.40 \pm 1.84$ | $94.93 \pm 1.73$ | $84.71 \pm 1.67$ | $87.84 \pm 2.69$ | $99.80 \pm 0.20$ | **$96.55 \pm 1.01$** | **$90.73 \pm 1.57$** | $0.38$ |
| **E2** | $98.02 \pm 1.46$ | $92.37 \pm 1.21$ | $93.53 \pm 2.09$ | $77.89 \pm 1.31$ | $80.91 \pm 0.71$ | $97.96 \pm 1.18$ | **$95.61 \pm 1.31$** | **$85.05 \pm 0.32$** | $1.03$ |
| **E3** | $98.00 \pm 1.44$ | $92.37 \pm 1.20$ | $93.53 \pm 2.09$ | $77.95 \pm 1.43$ | $80.96 \pm 0.83$ | $97.94 \pm 1.18$ | **$95.61 \pm 1.31$** | **$85.08 \pm 0.42$** | $1.04$ |
| **E4** | $59.54 \pm 4.49$ | $54.65 \pm 25.79$ | $42.71 \pm 26.02$ | $75.57 \pm 1.52$ | $80.72 \pm 0.97$ | $99.76 \pm 0.19$ | **$56.16 \pm 9.92$** | **$85.80 \pm 0.84$** | **$0.84$** |
| **E5** | $59.36 \pm 3.83$ | $51.95 \pm 26.36$ | $39.03 \pm 24.53$ | $75.75 \pm 1.39$ | $80.67 \pm 0.90$ | $99.78 \pm 0.19$ | **$54.62 \pm 9.56$** | **$85.80 \pm 0.73$** | **$0.82$** |
| **E6** | $65.69 \pm 6.48$ | $75.74 \pm 5.44$ | $66.80 \pm 22.87$ | $75.80 \pm 1.66$ | $80.39 \pm 1.07$ | $98.80 \pm 1.37$ | **$70.84 \pm 6.66$** | **$85.35 \pm 1.25$** | **$1.47$** |
| **E7** | $65.50 \pm 5.08$ | $75.06 \pm 6.85$ | $65.84 \pm 23.89$ | $75.81 \pm 1.72$ | $80.36 \pm 1.09$ | $98.82 \pm 1.35$ | **$70.30 \pm 6.73$** | **$85.33 \pm 1.24$** | **$1.44$** |

---

### E. Full-Matrix Confusion Analysis and Dynamic vs. Static Activity Asymmetry

To uncover the exact directional structure behind Fig. 4(b), Fig. 5 plots the five-seed pooled ($14,735$ predictions/condition) row-normalized `%` $6 \times 6$ confusion matrices across all seven regimes (`E1`–`E7`), paired with the $3 \times 3$ block decomposition from (8) in Table VI.

![Fig. 5. Five-seed pooled (14,735 predictions/condition) row-normalized (%) 6×6 confusion matrices across all conditions E1–E7 and summary of dynamic (red dashed 3×3) versus static (green dashed 3×3) block recall.](../figures-english/fig5_confusion_matrices_E1_E7.png)

Three structural patterns stand out clearly in Fig. 5. First, the green dashed $3 \times 3$ **static posture block (`SITTING`, `STANDING`, `LAYING`) is completely invariant to DP gradient noise**: exact block recall measures `85.05 ± 0.32%` in non-private `E2`, `85.35 ± 1.25%` in moderate-DP `E6`, and **`85.80 ± 0.84%`** under strict-DP `E4` ($\varepsilon_1 = 3.0$, `E5 INT8`: `85.80 ± 0.73%`). Horizontal `LAYING`—where the gravitational vector rotates 90 degrees across sensor axes—retains `99.76%` F1 even at $\varepsilon_1 = 3.0$, while virtually all `13.46%` intra-static confusion occurs between `SITTING` and `STANDING`.

Second, within the red dashed $3 \times 3$ **dynamic locomotion block (`WALKING`, `UPSTAIRS`, `DOWNSTAIRS`)**, exact diagonal recall drops from `95.61 ± 1.31%` (`E2`) to `70.84 ± 6.66%` (`E6`, $\varepsilon_2 = 8.0$) and `56.16 ± 9.92%` (`E4`, $\varepsilon_1 = 3.0$). Third—and most telling—**cross-block leakage between dynamic and static activities stays below `1.5%` in every single condition**: even under the heaviest noise in `E4`, only **`0.95%`** of dynamic locomotion windows are misclassified as static postures and only **`0.74%`** of static windows leak into dynamic classes (mean cross-block leakage `0.84%`). Out of the `43.84%` total dynamic error in `E4`, **`42.88%`—representing `97.8%` of all dynamic misclassifications—** occurs strictly inside the $3 \times 3$ walking-and-stairs sub-matrix. Cell-by-cell agreement between `E2`/`E3`, `E4`/`E5`, and `E6`/`E7` further confirms that static `INT8` quantization leaves the class confusion structure unaltered.
