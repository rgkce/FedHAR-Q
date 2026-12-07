# V. EXPERIMENTAL RESULTS

We now report classification and systems measurements across all seven experimental conditions (`E1`–`E7`) evaluated over three random seeds ($\{42, 123, 999\}$, 21 runs in total) on the held-out 9-subject test set ($\mathcal{D}_{\text{test}}$, $2,947$ windows). Table IV summarizes overall utility and resource metrics, while Table V breaks down F1 scores across the six individual activities.

### A. Centralized vs. Non-Private Federated Baselines (`E1` vs. `E2`)

As shown in Table IV and Fig. 1, training `FedHAR1DCNN` centrally on pooled data from all 17 training participants (`E1`, FP32) reaches $93.67 \pm 0.65\%$ test accuracy and $93.62 \pm 0.69\%$ Macro-F1. Keeping raw windows on client devices and training across 17 isolated participants via `FedAvg` (`E2`, FP32) yields $90.02 \pm 0.74\%$ accuracy and $90.10 \pm 0.76\%$ Macro-F1. Seed-to-seed standard deviation stays below $0.8\%$ in both settings, confirming that `GroupNorm` stabilizes optimization in both pooled and decentralized regimes.

---

### TABLE IV: CLASSIFICATION AND SYSTEM PERFORMANCE ACROSS `E1`–`E7` ON UCI HAR TEST SET (3-SEED MEAN $\pm$ STD)

| ID | Mode | Privacy | Spent $\varepsilon$ ($\delta = 10^{-4}$) | $\sigma$ | Format | Test Accuracy (%) | Test Macro-F1 (%) | Disk Size (KB) | Peak Memory (KB) | Latency (ms) | FL Comm. (MB) |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`E1`** | Central | None | $\infty$ | — | FP32 | **$93.67 \pm 0.65$** | **$93.62 \pm 0.69$** | $167.29$ | $327.64$ | $0.287 \pm 0.063$ | $0.00$ |
| **`E2`** | Federated (`FedAvg`) | None | $\infty$ | — | FP32 | **$90.02 \pm 0.74$** | **$90.10 \pm 0.76$** | $167.29$ | $327.64$ | $0.299 \pm 0.040$ | $160.64$ |
| **`E3`** | Federated (`FedAvg`) | None | $\infty$ | — | **INT8** | **$89.97 \pm 0.79$** | **$90.05 \pm 0.81$** | **$59.78$** | **$189.95$** | $1.348 \pm 0.101$ | $160.64$ |
| **`E4`** | Federated (`FedAvg`) | `DP-SGD` ($\varepsilon_1 = 3.0$) | $3.00$ | $4.39$ | FP32 | **$70.92 \pm 7.55$** | **$68.91 \pm 8.62$** | $167.29$ | $327.64$ | $0.304 \pm 0.059$ | $160.64$ |
| **`E5`** | Federated (`FedAvg`) | `DP-SGD` ($\varepsilon_1 = 3.0$) | $3.00$ | $4.39$ | **INT8** | **$70.41 \pm 7.23$** | **$68.19 \pm 8.26$** | **$59.78$** | **$189.95$** | $1.346 \pm 0.144$ | $160.64$ |
| **`E6`** | Federated (`FedAvg`) | `DP-SGD` ($\varepsilon_2 = 8.0$) | $7.99$ | $2.03$ | FP32 | **$81.23 \pm 3.22$** | **$80.91 \pm 3.24$** | $167.29$ | $327.64$ | $0.293 \pm 0.043$ | $160.64$ |
| **`E7`** | Federated (`FedAvg`) | `DP-SGD` ($\varepsilon_2 = 8.0$) | $7.99$ | $2.03$ | **INT8** | **$81.34 \pm 2.99$** | **$81.05 \pm 2.99$** | **$59.78$** | **$189.95$** | $1.292 \pm 0.184$ | $160.64$ |

---

![Fig. 1. Test Accuracy and Macro-F1 across conditions E1–E7 (mean ± standard deviation over three seeds).](../figures-english/fig1_accuracy_f1_comparison.png)

Where does the 3.65-point gap between `E1` and `E2` come from? Table V gives a clear answer. On dynamic locomotion (`WALKING`: $97.97\%$, `WALKING_UPSTAIRS`: $92.72\%$, `WALKING_DOWNSTAIRS`: $93.35\%$) and horizontal `LAYING` ($98.48\%$), the federated model matches the centralized baseline almost point for point. Nearly all of the drop concentrates in `SITTING` ($85.21\% \rightarrow 77.42\%$) and `STANDING` ($89.00\% \rightarrow 80.63\%$), two classes whose static waist-belt tilt varies noticeably from person to person. Over 30 rounds ($5.355\text{ MB}$ per round), `E2` exchanges $160.64\text{ MB}$ of total parameter traffic.

### B. Impact of Differential Privacy on Utility and Convergence (`E4`, `E6` — RQ1)

Enabling local sample-level `DP-SGD` (*RQ1*) introduces a sharp, non-linear privacy-utility trade-off. Under the moderate budget of `E6` ($\varepsilon_2 = 8.0, \delta = 10^{-4}$), `Opacus` calibrates the noise multiplier to $\sigma = 2.0334$ and spends $\varepsilon = 7.99$ after 30 rounds. At this noise level, `E6` achieves $81.23 \pm 3.22\%$ test accuracy and $80.91 \pm 3.24\%$ Macro-F1, trading 8.79 percentage points of accuracy relative to non-private `E2` in exchange for a formal window-level DP bound.

Tightening the budget to $\varepsilon_1 = 3.0$ in `E4` raises the required noise multiplier to $\sigma = 4.3911$—increasing the per-coordinate noise variance $\sigma^2$ by roughly $4.67\times$ relative to `E6`—and expends $\varepsilon = 3.00$ at round 30. That heavier perturbation pulls test accuracy down to $70.92 \pm 7.55\%$ (Macro-F1: $68.91 \pm 8.62\%$) while widening inter-seed standard deviation from $\pm 0.74\%$ (`E2`) to $\pm 7.55\%$.

![Fig. 2. (a) Validation Macro-F1 convergence across 30 communication rounds and (b) cumulative privacy expenditure (ε) tracked via RDPAccountant.](../figures-english/fig2_convergence_and_epsilon_curves.png)

Figure 2(a) traces validation Macro-F1 across the 30 federated rounds. Non-private `E2` climbs past $96\%$ validation Macro-F1 within the first five rounds and plateaus cleanly. Under moderate noise (`E6`), learning progresses steadily over the first 15 rounds before settling into the $85\%$–$90\%$ validation band between rounds 20 and 30. Under strict noise (`E4`), trajectories remain slower and noticeably noisier across seeds. Meanwhile, Fig. 2(b) shows sub-linear growth of cumulative $\varepsilon$ under `RDPAccountant`, hitting the intended ceilings ($\varepsilon_1 = 3.0$ and $\varepsilon_2 = 8.0$) right at round 30.

### C. Interaction Between `INT8` Quantization and `DP-SGD` (`E3`, `E5`, `E7` — RQ2)

Figure 3 examines our second question (*RQ2*): whether post-training `FP32` $\rightarrow$ `INT8` conversion behaves differently once weights carry `DP-SGD` noise. Across all three privacy regimes, quantization preserves model utility cleanly. In the non-private pair (`E2` $\rightarrow$ `E3`), mean test accuracy shifts from $90.02\%$ to $89.97\%$ ($\Delta\text{Acc} = -0.05$ points) and Macro-F1 moves from $90.10\%$ to $90.05\%$ ($\Delta\text{F1} = -0.05$ points). Under strict privacy (`E4` $\rightarrow$ `E5`, $\varepsilon_1 = 3.0$), quantizing heavily perturbed weights changes mean accuracy by only $-0.51$ points ($70.92\% \rightarrow 70.41\%$). Even more interesting, at moderate privacy (`E6` $\rightarrow$ `E7`, $\varepsilon_2 = 8.0$), `INT8` conversion causes zero degradation: mean test accuracy edges up from $81.23\%$ to $81.34\%$ ($\Delta\text{Acc} = +0.11$ points), Macro-F1 rises from $80.91\%$ to $81.05\%$ ($\Delta\text{F1} = +0.14$ points), and seed standard deviation tightens from $\pm 3.22\%$ to $\pm 2.99\%$.

![Fig. 3. Interaction curves comparing FP32 and INT8 PTQ models across privacy regimes for (a) Test Accuracy and (b) Test Macro-F1.](../figures-english/fig3_dp_quantization_interaction.png)

In both panels of Fig. 3, the dashed `INT8` curve tracks the solid `FP32` curve almost identically across every privacy level, ruling out destructive error accumulation between continuous Gaussian gradient noise and 8-bit static rounding.

### D. Edge Resource Footprint and Class-Wise Sensitivity (*RQ3*)

Table IV and Fig. 4(a) summarize edge efficiency (*RQ3*). Static `INT8` quantization (`E3`, `E5`, `E7`) shrinks serialized checkpoint size from $167.29\text{ KB}$ to $59.78\text{ KB}$ in every regime, a $2.80\times$ ($64.3\%$) reduction. While `Conv1d` and `Linear` weight matrices compress by the full $4.0\times$ factor, roughly $19\text{ KB}$ remains in FP32 `GroupNorm` affine parameters and per-channel quantization metadata. Peak single-window inference memory drops by $42.0\%$, from $327.64\text{ KB}$ down to $189.95\text{ KB}$. Single-window CPU latency averages $0.29$–$0.30\text{ ms}$ in FP32 and $1.29$–$1.35\text{ ms}$ in INT8 due to dequantize/quantize transitions around `GroupNorm`; both figures take less than a thousandth of the $2,560\text{ ms}$ window duration.

---

### TABLE V: PER-ACTIVITY TEST F1 SCORES ACROSS `E1`–`E7` (%, 3-SEED MEAN $\pm$ STD)

| ID | Condition Summary | `WALKING` | `WALKING_UPSTAIRS` | `WALKING_DOWNSTAIRS` | `SITTING` | `STANDING` | `LAYING` |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`E1`** | Central (FP32) | $97.83 \pm 0.92$ | $95.33 \pm 2.27$ | $94.49 \pm 1.90$ | $85.21 \pm 1.56$ | $89.00 \pm 1.98$ | $99.85 \pm 0.19$ |
| **`E2`** | FL, No DP (FP32) | $97.97 \pm 1.60$ | $92.72 \pm 1.47$ | $93.35 \pm 1.66$ | $77.42 \pm 1.61$ | $80.63 \pm 0.73$ | $98.48 \pm 1.32$ |
| **`E3`** | FL, No DP (**INT8**) | $97.98 \pm 1.59$ | $92.69 \pm 1.53$ | $93.38 \pm 1.61$ | $77.34 \pm 1.52$ | $80.45 \pm 0.54$ | $98.45 \pm 1.33$ |
| **`E4`** | FL, $\varepsilon_1 = 3.0$ (FP32) | $60.47 \pm 10.80$ | $51.08 \pm 24.65$ | $50.94 \pm 20.31$ | $72.93 \pm 6.63$ | $80.38 \pm 0.60$ | $97.63 \pm 0.63$ |
| **`E5`** | FL, $\varepsilon_1 = 3.0$ (**INT8**) | $59.95 \pm 9.98$ | $50.27 \pm 25.26$ | $47.97 \pm 19.88$ | $72.94 \pm 6.76$ | $80.39 \pm 0.36$ | $97.63 \pm 0.63$ |
| **`E6`** | FL, $\varepsilon_2 = 8.0$ (FP32) | $71.41 \pm 7.83$ | $77.56 \pm 6.59$ | $81.35 \pm 3.14$ | $76.45 \pm 1.88$ | $80.66 \pm 1.07$ | $98.04 \pm 1.15$ |
| **`E7`** | FL, $\varepsilon_2 = 8.0$ (**INT8**) | $72.18 \pm 6.99$ | $77.79 \pm 6.21$ | $81.57 \pm 2.52$ | $76.36 \pm 1.55$ | $80.36 \pm 1.05$ | $98.03 \pm 1.22$ |

---

![Fig. 4. (a) Model disk size (KB) vs. Test Accuracy (%) trade-off and (b) per-activity mean F1 heatmap across E1–E7.](../figures-english/fig4_size_tradeoff_and_per_class_f1.png)

Finally, Table V and the heatmap in Fig. 4(b) expose a striking split across movement categories under DP noise. Static postures—`LAYING` ($97.63\%$–$98.48\%$), `STANDING` ($80.36\%$–$80.66\%$), and `SITTING` ($72.93\%$–$77.42\%$)—barely budge even under strict privacy (`E4`/`E5`, $\varepsilon_1 = 3.0$). Dynamic gait classes (`WALKING`, `WALKING_UPSTAIRS`, `WALKING_DOWNSTAIRS`), by contrast, drop into the $48\%$–$60\%$ F1 range at $\varepsilon_1 = 3.0$ before rebounding to $72\%$–$82\%$ once noise is relaxed to $\varepsilon_2 = 8.0$ (`E6`/`E7`).
