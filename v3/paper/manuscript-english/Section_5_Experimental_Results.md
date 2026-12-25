# V. EXPERIMENTAL RESULTS

Table II summarizes five-seed (35-run) configurations, classification utility, and edge resource metrics. Table III reports the static `INT8` calibration privacy audit, and Table IV breaks down per-class F1 alongside dynamic and static block metrics.

### A. Baselines, Per-Client Epsilon Verification, and Convergence (RQ1)

From Table II, centralized baseline `E1` achieves `93.47 ± 1.04%` test accuracy (`93.45 ± 1.04%` Macro-F1), while decentralized 17-client `E2` reaches `90.02 ± 0.78%` accuracy (`90.11 ± 0.81%` Macro-F1) with $160.64\text{ MB}$ total communication across 30 rounds. Table IV confirms that the $3.45$-point gap originates not from walking (`E1: 98.04%`, `E2: 98.02%`) but from subject waist-tilt variation between `SITTING` (`84.71%` $\rightarrow$ `77.89%`) and `STANDING` (`87.84%` $\rightarrow$ `80.91%`).

---

### TABLE II: E1–E7 CONFIGURATIONS, CLASSIFICATION, AND SYSTEM RESULTS (5 SEEDS = 35 RUNS, MEAN $\pm$ STD)

| ID | Mode | Privacy ($\delta=10^{-4}$) | Target $\varepsilon$ | Realized Max $\varepsilon_{k,30}$ | $\bar{\sigma}_k$ [Min–Max] | Precision | Test Acc (%) | Macro-F1 (%) | Size (KB) | RAM (KB) | Latency (ms) |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **E1** | Central | None | $\infty$ | — | — | `FP32` | **$93.47 \pm 1.04$** | **$93.45 \pm 1.04$** | $167.30$ | $327.64$ | $0.342 \pm 0.060$ |
| **E2** | Federated | None | $\infty$ | — | — | `FP32` | **$90.02 \pm 0.78$** | **$90.11 \pm 0.81$** | $167.30$ | $327.64$ | $0.348 \pm 0.059$ |
| **E3** | Federated | None | $\infty$ | — | — | **`INT8`** | **$90.04 \pm 0.83$** | **$90.13 \pm 0.86$** | **$59.80$** | **$189.95$** | $1.488 \pm 0.174$ |
| **E4** | Federated | Poisson DP | $3.00$ | $2.9983$ | $4.39$ [$4.02$–$4.73$] | `FP32` | **$71.85 \pm 4.78$** | **$68.83 \pm 7.26$** | $167.30$ | $327.64$ | $0.386 \pm 0.028$ |
| **E5** | Federated | Poisson DP | $3.00$ | $2.9983$ | $4.39$ [$4.02$–$4.73$] | **`INT8`** | **$71.12 \pm 4.57$** | **$67.75 \pm 7.13$** | **$59.80$** | **$189.95$** | $1.625 \pm 0.170$ |
| **E6** | Federated | Poisson DP | $8.00$ | $7.9945$ | $2.03$ [$1.88$–$2.18$] | `FP32` | **$78.52 \pm 3.46$** | **$77.20 \pm 4.76$** | $167.30$ | $327.64$ | $0.371 \pm 0.024$ |
| **E7** | Federated | Poisson DP | $8.00$ | $7.9945$ | $2.03$ [$1.88$–$2.18$] | **`INT8`** | **$78.26 \pm 3.42$** | **$76.90 \pm 4.84$** | **$59.80$** | **$189.95$** | $1.591 \pm 0.064$ |

---

Auditing all $170$ client-seed DP trajectories ($17\text{ clients} \times 5\text{ seeds} \times 2\text{ budgets}$) reveals three Poisson step tiers: 4 smaller clients at $T_k = 300$ steps ($q_k = 0.200$, $\sigma_k = 4.7266 / 2.1765$), 11 medium clients at $T_k = 360$ steps ($q_k = 0.167$, $\sigma_k = 4.3359 / 2.0093$), and 2 larger clients at $T_k = 420$ steps ($q_k = 0.143$, $\sigma_k = 4.0234 / 1.8799$). Every trajectory (`170/170`) satisfies $1/(n_k\delta) \in [24.51\times, \, 35.59\times]$ and stays strictly within ceiling at round 30: $\varepsilon_{k,30} \in [2.9912, \, 2.9983] \le 3.00$ (`E4/E5`) and $\varepsilon_{k,30} \in [7.9939, \, 7.9945] \le 8.00$ (`E6/E7`). Figure 1 shows `E6` converging above `80%` validation Macro-F1 across rounds 20–30 (`78.52 ± 3.46%` test accuracy), whereas increasing noise variance by $4.67\times$ in `E4` lowers accuracy to `71.85 ± 4.78%`. The thin shaded band in Fig. 1(b) confirms balanced per-client budget expenditure. In our controlled 10-run FP32 learning-rate ablation (`lr = 0.002` fixed, identical `max ε_{k,30}`), `E4_LR002` drops to `61.57 ± 1.18%` accuracy and `52.94 ± 2.35%` Macro-F1 (`38.67%` dynamic recall, `81.94%` static recall, `1.34%` leakage), while `E6_LR002` drops to `67.68 ± 4.72%` accuracy and `62.35 ± 7.35%` Macro-F1 (`47.87%` dynamic recall, `85.28%` static recall, `0.67%` leakage). Thus, tuned DP learning rates (`0.008` / `0.005`) recover `~10–11` pp accuracy and `~15–16` pp Macro-F1 within 30 rounds while preserving the exact same dynamic-versus-static asymmetry at `lr = 0.002`.

![Fig. 1. (a) Five-seed validation Macro-F1 convergence over 30 rounds and (b) per-client Rényi DP budget envelope across all 17 clients.](../figures-english/fig2_convergence_and_epsilon_curves.png)

### B. Calibration Privacy Audit and `DP` × `INT8` Interaction (RQ2)

Table III compares three static `INT8` calibration protocols across 45 conversions. Calibrating strictly on the disjoint proxy split $\mathcal{D}_{\text{val}}$ (`val_proxy`, $\Delta\varepsilon_{\text{PTQ}} = 0$) matches or slightly outperforms diagnostic private-train calibration in every regime, while even zero-data synthetic $\mathcal{N}(0,1)$ calibration retains competitive accuracy owing to Z-score normalization and `GroupNorm`. In Fig. 2, `FP32` and `INT8` trajectories overlap closely across privacy tiers, ruling out destructive error compounding. Computing paired `INT8 − FP32` differences across the same five seeds ($n=5$, $\text{df}=4$, $t_{0.975,4}=2.776$) yields: for `E3 − E2` (no DP), `+0.014 ± 0.066` pp accuracy (95% CI: `[-0.068, +0.096]`, `p = 0.659`) and `+0.012 ± 0.064` pp Macro-F1 (95% CI: `[-0.067, +0.091]`, `p = 0.696`); for `E7 − E6` ($\varepsilon_{\text{target}} = 8.0$), `-0.266 ± 0.550` pp accuracy (95% CI: `[-0.948, +0.416]`, `p = 0.340`) and `-0.304 ± 0.647` pp Macro-F1 (95% CI: `[-1.108, +0.500]`, `p = 0.353`); and for `E5 − E4` ($\varepsilon_{\text{target}} = 3.0$), a small but statistically significant decline across all five seeds (`-0.728 ± 0.336` pp accuracy, 95% CI: `[-1.146, -0.310]`, `p = 0.008`; `-1.072 ± 0.369` pp Macro-F1, 95% CI: `[-1.530, -0.614]`, `p = 0.003`). Given the small sample size ($n=5$), these CIs should be interpreted cautiously, though the practical magnitude stays near `~1` percentage point.

---

### TABLE III: STATIC INT8 CALIBRATION PROTOCOL AUDIT (5 SEEDS, TEST ACC %)

| Calibration Protocol | Touches $\mathcal{D}_{\text{train}}$ | $\Delta\varepsilon_{\text{PTQ}}$ | `E3` (No DP) | `E5` ($\varepsilon_1=3.0$) | `E7` ($\varepsilon_2=8.0$) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`val_proxy` (Proposed)** | **No** | **$0$** | **$90.04$** (+0.02) | **$71.12$** (-0.73) | **$78.26$** (-0.26) |
| `data_free_gaussian` | No | $0$ | $90.06$ (+0.04) | $71.10$ (-0.75) | $77.75$ (-0.78) |
| `train_private` (Diag.) | Yes | Risky | $90.02$ (0.00) | $70.97$ (-0.88) | $78.20$ (-0.32) |

---

![Fig. 2. Interaction curves between FP32 and strict post-processing INT8 PTQ across privacy regimes for (a) Test Accuracy and (b) Macro-F1.](../figures-english/fig3_dp_quantization_interaction.png)

### C. Edge Footprint and Dynamic vs. Static Confusion Analysis (RQ3)

Table II shows that static `INT8` PTQ cuts serialized disk size from `167.30 KB` to `59.80 KB` (`2.80×` compression; `~19 KB` remains in FP32 `GroupNorm` parameters and scale metadata) and reduces peak inference RAM from `327.64 KB` to `189.95 KB` (`42.0%` saving). Conversely, on our desktop CPU environment (`8` threads, `PyTorch onednn`), `GroupNorm` `DeQuantStub`/`QuantStub` bridges **increase single-window latency by roughly `4.3×` (`~0.36 ms` to `~1.55 ms`)**, though inference still occupies just **`0.12%`** of the `1,280 ms` real-time stride.

---

### TABLE IV: PER-CLASS F1 SCORES AND DYNAMIC / STATIC BLOCK RECALL RATES (%, 5-SEED MEAN $\pm$ STD)

| ID | `WALKING` | `UPSTAIRS` | `DOWNSTAIRS` | `SITTING` | `STANDING` | `LAYING` | Dynamic Recall | Static Recall | Cross-Leak |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **E1** | $98.04 \pm 0.97$ | $95.40 \pm 1.84$ | $94.93 \pm 1.73$ | $84.71 \pm 1.67$ | $87.84 \pm 2.69$ | $99.80 \pm 0.20$ | **$96.55 \pm 1.01$** | **$90.73 \pm 1.57$** | $0.38$ |
| **E2** | $98.02 \pm 1.46$ | $92.37 \pm 1.21$ | $93.53 \pm 2.09$ | $77.89 \pm 1.31$ | $80.91 \pm 0.71$ | $97.96 \pm 1.18$ | **$95.61 \pm 1.31$** | **$85.05 \pm 0.32$** | $1.03$ |
| **E3** | $98.00 \pm 1.44$ | $92.37 \pm 1.20$ | $93.53 \pm 2.09$ | $77.95 \pm 1.43$ | $80.96 \pm 0.83$ | $97.94 \pm 1.18$ | **$95.61 \pm 1.31$** | **$85.08 \pm 0.42$** | $1.04$ |
| **E4** | $59.54 \pm 4.49$ | $54.65 \pm 25.79$ | $42.71 \pm 26.02$ | $75.57 \pm 1.52$ | $80.72 \pm 0.97$ | $99.76 \pm 0.19$ | **$56.16 \pm 9.92$** | **$85.80 \pm 0.84$** | **$0.84$** |
| **E5** | $59.36 \pm 3.83$ | $51.95 \pm 26.36$ | $39.03 \pm 24.53$ | $75.75 \pm 1.39$ | $80.67 \pm 0.90$ | $99.78 \pm 0.19$ | **$54.62 \pm 9.56$** | **$85.80 \pm 0.73$** | **$0.82$** |
| **E6** | $65.69 \pm 6.48$ | $75.74 \pm 5.44$ | $66.80 \pm 22.87$ | $75.80 \pm 1.66$ | $80.39 \pm 1.07$ | $98.80 \pm 1.37$ | **$70.84 \pm 6.66$** | **$85.35 \pm 1.25$** | **$1.47$** |
| **E7** | $65.50 \pm 5.08$ | $75.06 \pm 6.85$ | $65.84 \pm 23.89$ | $75.81 \pm 1.72$ | $80.36 \pm 1.09$ | $98.82 \pm 1.35$ | **$70.30 \pm 6.73$** | **$85.33 \pm 1.24$** | **$1.44$** |

---

![Fig. 3. Five-seed pooled (14,735 predictions/condition) row-normalized (%) 6×6 confusion matrices across E1–E7 and summary of dynamic (red 3×3) versus static (green 3×3) block sensitivity.](../figures-english/fig5_confusion_matrices_E1_E7.png)

Pooled confusion matrices in Table IV and Fig. 3 expose a sharp asymmetry under DP noise. Within the green $3 \times 3$ static posture block (`SITTING`, `STANDING`, `LAYING`), exact recall remains invariant: `85.05 ± 0.32%` (`E2`), `85.35 ± 1.25%` (`E6`), and **`85.80 ± 0.84%`** (`E4`, `LAYING: 99.76%`), with nearly all `13.46%` intra-static error occurring between sitting and standing. Within the red $3 \times 3$ dynamic block (`WALKING`, `UPSTAIRS`, `DOWNSTAIRS`), recall drops from `95.61%` (`E2`) to `70.84%` (`E6`) and `56.16%` (`E4`). Cross-block leakage stays below `1.5%` everywhere—and drops to **`0.84%`** in `E4` (`0.95%` dynamic $\rightarrow$ static, `0.74%` static $\rightarrow$ dynamic)—meaning **`97.8%` (`42.88% / 43.83%`)** of DP dynamic errors occur strictly inside the walking-and-stairs sub-matrix.

### D. Normalization Sensitivity Analysis

After confirming that `train-only Z-score` statistics are computed identically from the 17 training subjects (`max |Δ| = 0.0`, zero overlap with validation or test participants), we ran a 10-run FP32 sensitivity check using fully data-independent fixed scaling (`mean = 0.0`, `std = 1.0`, raw physical `g` and `rad/s` units) across the same five seeds (`E4_FIXNORM`, `E6_FIXNORM`). Switching to unscaled raw inputs lowers test accuracy from `71.85 ± 4.78%` to `64.48 ± 1.45%` under `E4` (paired diff: `-7.37 ± 3.62` pp, 95% CI `[-11.87, -2.87]`, `p = 0.0104`; Macro-F1: `68.83% → 61.53%`) and from `78.52 ± 3.46%` to `67.16 ± 2.04%` under `E6` (`-11.36 ± 1.61` pp, 95% CI `[-13.36, -9.36]`, `p = 0.0001`; Macro-F1: `77.20% → 65.13%`), while raising mean cross-block leakage from `0.85%` to `4.74%` (`E4`) and from `1.49%` to `7.11%` (`E6`). Per-activity recall drops most steeply on dynamic classes (`E6`: `DOWNSTAIRS` `70.6% → 33.5%`, `UPSTAIRS` `75.5% → 56.3%`, `WALKING` `66.6% → 54.1%`; `E4`: `WALKING` `82.0% → 63.4%`, `DOWNSTAIRS` `34.7% → 21.8%`, `UPSTAIRS` `48.1% → 39.1%`, `LAYING` `99.9% → 94.7%`). A single-seed gradient-clipping diagnostic (`seed = 42`, `C = 2.0`) shows higher clipping rates and larger, more variable per-sample gradient norms on raw inputs (`E4`: `81.89% → 86.80%` overall, `63.28% → 75.56%` in rounds 26–30, mean norm `555.56 → 765.28`; `E6`: `69.73% → 72.46%` overall, `54.72% → 56.27%` in rounds 26–30, mean norm `548.20 → 862.52`). Differences in channel scaling may have interacted with DP clipping and additive noise, offering a plausible explanation for the observed drop and higher cross-block leakage.
