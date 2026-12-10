# IV. EXPERIMENTAL SETUP

To answer *RQ1–RQ3* without hardware or hyperparameter confounds, all training runs, per-client RDP audits, calibration protocol comparisons, and inference latency benchmarks were executed under a fixed software environment and evaluation protocol.

### A. Execution Environment

Centralized baselines, 17-client federated simulations, DP-SGD accounting, and INT8 inference benchmarks ran on an `x86_64` workstation equipped with an 8-core / 16-thread Intel processor and `16 GB` of system RAM. GPU acceleration was disabled throughout so FP32 and INT8 checkpoints could be timed head-to-head on the exact same single-CPU execution pipeline. Because no external hardware current sensor was attached, we refrain from extrapolating battery drain or milliJoule energy figures and report measured storage, peak inference memory, and wall-clock latency.

All experiments executed on `Python 3.13.7` using `PyTorch 2.12.0+cpu` with the `onednn` integer quantization backend (`torch.ao.quantization`). Decentralized client lifecycles (`NumPyClient`) and sample-weighted `FedAvg` aggregation were orchestrated in `Flower 1.43.0` [8]. True Poisson subsampling (`DPDataLoader`), vectorized per-sample gradients (`GradSampleModule`), fixed-denominator noisy updates (`DPOptimizer`), and individual client accountants (`RDPAccountant`) were implemented with `Opacus 1.6.0` [12], paired with `NumPy 2.2.6` and `Scikit-Learn 1.6.1` for preprocessing and confusion decomposition.

### B. Experimental Matrix (`E1`–`E7`), Calibration Audit, and Five-Seed Protocol

Seven controlled regimes (`E1`–`E7`), detailed in Table III, isolate the individual and joint impacts of decentralization, differential privacy, and 8-bit integer compression. The centralized upper bound `E1` pools all 17 training subjects ($N_{\text{train}} = 5,879$ windows) on one node and trains `FedHAR1DCNN` in FP32 without privacy noise for 30 epochs via `Adam` ($\eta = 0.001$, weight decay $\lambda = 10^{-4}$, $|\mathcal{B}| = 64$). The non-private federated pair (`E2`, `E3`) trains across $K = 17$ clients with full participation (`fraction_fit = 1.0`) for $R = 30$ communication rounds and $E = 2$ local epochs per round (`Adam`, $\eta = 0.002$, $|\mathcal{B}| = 64$) in FP32 (`E2`), then applies `val_proxy` static PTQ to produce the INT8 model (`E3`).

The strict privacy pair (`E4`, `E5`, $\varepsilon_1 = 3.0$) activates local Poisson `DP-SGD` with clipping threshold $C = 2.0$ and failure probability $\delta = 10^{-4} \ll 1 / n_k$ across every client, calibrating per-client noise multipliers $\sigma_k \in [4.0234, \, 4.7266]$ (mean $\bar{\sigma}_k = 4.39$, $\eta_{\text{DP}} = 0.008$) so all 17 clients satisfy $\varepsilon_{k,30} \le 3.0$ in FP32 (`E4`), followed by strict post-processing INT8 conversion (`E5`, $\Delta\varepsilon_{\text{PTQ}} = 0$). The moderate privacy pair (`E6`, `E7`, $\varepsilon_2 = 8.0$) retains $C = 2.0$ and $\delta = 10^{-4}$ while relaxing the 30-round ceiling to $\varepsilon_2 = 8.0$, reducing per-client noise multipliers to $\sigma_k \in [1.8799, \, 2.1765]$ (mean $\bar{\sigma}_k = 2.03$, $\eta_{\text{DP}} = 0.005$) for FP32 (`E6`) and its INT8 counterpart (`E7`).

---

### TABLE III: EXPERIMENTAL MATRIX (`E1`–`E7`) AND HYPERPARAMETER SETTINGS (5 SEEDS = 35 RUNS)

| ID | Training Mode | Privacy Mechanism | Target $\varepsilon$ ($\delta = 10^{-4}$) | Mean $\bar{\sigma}_k$ [Min–Max] | Clip ($C$) | Precision & Calibration | Clients ($K$) / Rounds ($R$) / Epochs ($E$) | Learning Rate ($\eta$) |
| :---: | :--- | :--- | :---: | :---: | :---: | :--- | :---: | :---: |
| **E1** | Centralized | None | $\infty$ | — | — | `FP32` | Central / 30 epochs / — | $0.001$ |
| **E2** | Federated (`FedAvg`) | None | $\infty$ | — | — | `FP32` | $17$ / $30$ / $2$ | $0.002$ |
| **E3** | Federated (`FedAvg`) | None | $\infty$ | — | — | **`INT8` (`val_proxy`)** | Strict post-processing from `E2` | — |
| **E4** | Federated (`FedAvg`) | Poisson `DP-SGD` (`RDP`) | $\varepsilon_1 = 3.0$ | $4.39$ [$4.02$–$4.73$] | $2.0$ | `FP32` | $17$ / $30$ / $2$ | $0.008$ |
| **E5** | Federated (`FedAvg`) | Poisson `DP-SGD` (`RDP`) | $\varepsilon_1 = 3.0$ | $4.39$ [$4.02$–$4.73$] | $2.0$ | **`INT8` (`val_proxy`)** | Strict post-processing from `E4` ($\Delta\varepsilon=0$) | — |
| **E6** | Federated (`FedAvg`) | Poisson `DP-SGD` (`RDP`) | $\varepsilon_2 = 8.0$ | $2.03$ [$1.88$–$2.18$] | $2.0$ | `FP32` | $17$ / $30$ / $2$ | $0.005$ |
| **E7** | Federated (`FedAvg`) | Poisson `DP-SGD` (`RDP`) | $\varepsilon_2 = 8.0$ | $2.03$ [$1.88$–$2.18$] | $2.0$ | **`INT8` (`val_proxy`)** | Strict post-processing from `E6` ($\Delta\varepsilon=0$) | — |

---

Model selection never touches the locked 9-subject test partition ($\mathcal{D}_{\text{test}}$, $2,947$ windows). Every training run retains the checkpoint maximizing validation Macro-F1 on the 4-subject validation split ($\mathcal{D}_{\text{val}}$, $1,473$ windows), and static INT8 activation observers in `E3`, `E5`, and `E7` are calibrated using 20 mini-batches sampled strictly from $\mathcal{D}_{\text{val}}$ (`val_proxy`). To estimate stochastic variance across weight initializations, Poisson batch draws, and Gaussian DP perturbations reliably, all seven conditions are repeated across **five independent random seeds ($\text{seed} \in \{42, 123, 999, 2024, 777\}$)**, yielding **$7 \times 5 = 35$ independent runs** reported as mean $\pm$ sample standard deviation.

### C. Evaluation and Edge Systems Metrics

Final models are evaluated on the locked 9-subject test set ($14,735$ pooled predictions per condition across five seeds) using overall test accuracy (%), unweighted six-class Macro-F1 (%), per-activity F1 scores, row-normalized $6 \times 6$ confusion matrices, and the $3 \times 3$ dynamic/static block metrics in (8).

Systems evaluation measures four quantities: exact on-disk `.pt` checkpoint size (`KB`), peak single-window inference memory (`KB`) summing static parameter memory and the largest transient activation tensor captured via forward hooks (`4 bytes` per element in FP32, `1 byte` in INT8), single-window (`batch_size = 1`, $1 \times 9 \times 128$) CPU latency (`ms`) averaged across 500 `perf_counter()` passes after 50 cache warm-up iterations, and cumulative two-way federated communication overhead (`MB`) across $R = 30$ rounds and $K = 17$ clients computed from raw payload $B_{\text{model}} = 41,286 \times 4\text{ bytes} = 161.27\text{ KB}$ via (9):
$$\text{Total Communication (MB)} = \frac{R \times K \times 2 \times B_{\text{model}}}{1024^2} \tag{9}$$
