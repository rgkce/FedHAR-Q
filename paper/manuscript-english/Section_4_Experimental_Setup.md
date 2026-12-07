# IV. EXPERIMENTAL SETUP

To answer *RQ1–RQ3* without hardware or hyperparameter confounds, all training runs, privacy calibrations, and runtime benchmarks were executed under a fixed software environment and evaluation protocol.

### A. Execution Environment

Centralized baselines, multi-client federated simulations, DP-SGD accounting, and inference benchmarks ran on an `x86_64` workstation equipped with an 8-core / 16-thread Intel processor and 16 GB of system RAM. GPU execution was disabled throughout so that FP32 and INT8 models could be timed head-to-head on the exact same CPU execution pipeline. Because no external hardware power meter was attached, we refrain from estimating battery drain or millijoule savings and report objective system metrics: serialized file size, peak inference memory, and wall-clock latency.

All code ran on `Python 3.13.7` using `PyTorch 2.12.0+cpu` with the `onednn` quantization backend (`torch.ao.quantization`). Federated client-server rounds were orchestrated in `Flower 1.43.0` [8] via `NumPyClient` instances and weighted `FedAvg`. Per-sample gradient computation (`GradSampleModule`), clipping/noise injection (`DPOptimizer`), and Rényi privacy tracking (`RDPAccountant`) were implemented with `Opacus 1.6.0` [12], alongside `NumPy 2.2.6` and `Scikit-Learn 1.6.1` for data handling and scoring.

### B. Experimental Matrix (`E1`–`E7`) and Reproducibility Protocol

We designed seven core conditions (`E1`–`E7`), listed in Table III, to separate the individual and combined effects of decentralization, differential privacy, and 8-bit quantization:

1) *Centralized Upper Bound (`E1`):* Pools all 17 training subjects ($N_{\text{train}} = 5,879$ windows) on one node and trains `FedHAR1DCNN` in FP32 without privacy noise for 30 epochs using `Adam` ($\eta = 0.001$, weight decay $\lambda = 10^{-4}$, batch size $|\mathcal{B}| = 64$).
2) *Non-Private Federated Pair (`E2`, `E3`):* Trains across $K = 17$ clients with full participation (`fraction_fit = 1.0`) for $R = 30$ rounds and $E = 2$ local epochs per round (`Adam`, $\eta = 0.002$, $|\mathcal{B}| = 64$) in FP32 (`E2`), then applies static PTQ to obtain the INT8 model (`E3`).
3) *Strict Privacy Pair (`E4`, `E5`, $\varepsilon_1 = 3.0$):* Enables local `DP-SGD` with clipping bound $C = 2.0$ and $\delta = 10^{-4} < 1 / N_{\text{train}}$ ($1 / 5,879 \approx 1.7 \times 10^{-4}$). Calibrating for $\varepsilon_1 = 3.0$ after 30 rounds yields a mean noise multiplier of $\sigma = 4.3911$ ($\eta_{\text{DP}} = 0.008$) for the FP32 model (`E4`), from which `E5` is quantized to INT8.
4) *Moderate Privacy Pair (`E6`, `E7`, $\varepsilon_2 = 8.0$):* Retains $C = 2.0$ and $\delta = 10^{-4}$ while relaxing the 30-round budget to $\varepsilon_2 = 8.0$, cutting the calibrated noise multiplier to $\sigma = 2.0334$ ($\eta_{\text{DP}} = 0.005$) for FP32 (`E6`) and its INT8 counterpart (`E7`).

---

### TABLE III: EXPERIMENTAL MATRIX (`E1`–`E7`) AND HYPERPARAMETER SETTINGS

| ID | Training Mode | Privacy Mechanism | Target $\varepsilon$ ($\delta = 10^{-4}$) | Calibrated $\sigma$ | Clip Norm ($C$) | Precision | Clients ($K$) / Rounds ($R$) / Local Epochs ($E$) | Learning Rate ($\eta$) |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`E1`** | Centralized | None | $\infty$ | — | — | FP32 | Central / 30 epochs / — | $0.001$ |
| **`E2`** | Federated (`FedAvg`) | None | $\infty$ | — | — | FP32 | $17$ / $30$ / $2$ | $0.002$ |
| **`E3`** | Federated (`FedAvg`) | None | $\infty$ | — | — | **INT8 (PTQ)** | Quantized from `E2` checkpoint | — |
| **`E4`** | Federated (`FedAvg`) | `DP-SGD` (RDP) | $\varepsilon_1 = 3.0$ | $4.3911$ | $2.0$ | FP32 | $17$ / $30$ / $2$ | $0.008$ |
| **`E5`** | Federated (`FedAvg`) | `DP-SGD` (RDP) | $\varepsilon_1 = 3.0$ | $4.3911$ | $2.0$ | **INT8 (PTQ)** | Quantized from `E4` checkpoint | — |
| **`E6`** | Federated (`FedAvg`) | `DP-SGD` (RDP) | $\varepsilon_2 = 8.0$ | $2.0334$ | $2.0$ | FP32 | $17$ / $30$ / $2$ | $0.005$ |
| **`E7`** | Federated (`FedAvg`) | `DP-SGD` (RDP) | $\varepsilon_2 = 8.0$ | $2.0334$ | $2.0$ | **INT8 (PTQ)** | Quantized from `E6` checkpoint | — |

---

Checkpoint selection never touches the 9-subject test partition ($\mathcal{D}_{\text{test}}$, $2,947$ windows). In every training run, we retain the checkpoint achieving the highest macro-averaged F1 score on the 4-subject validation split ($\mathcal{D}_{\text{val}}$, $1,473$ windows). Static INT8 activation ranges in `E3`, `E5`, and `E7` are calibrated using 20 mini-batches ($20 \times 64 = 1,280$ windows) sampled solely from $\mathcal{D}_{\text{train}}$. To capture variance from weight initialization, batch shuffling, and Gaussian DP noise draws, all seven conditions are executed independently across three random seeds ($\{42, 123, 999\}$), totaling $7 \times 3 = 21$ runs reported as mean $\pm$ sample standard deviation.

### C. Evaluation Metrics

Every final model is evaluated once on the held-out 9-subject test set across both task utility and edge resource metrics. Classification performance is measured via overall test accuracy (%), unweighted Macro-F1 (%) across the six activities, per-class F1 scores, and $6 \times 6$ confusion matrices.

On the systems side, we track four quantities. Model disk size (KB) is the exact on-disk size of the serialized PyTorch state dictionary (`.pt`). Peak inference memory (KB) sums static parameter storage and the largest transient activation footprint captured via forward hooks during a single-window pass (counting 4 bytes per element in FP32 tensors and 1 byte in quantized INT8 tensors). Single-window inference latency (ms) mimics real-time wearable execution (`batch_size = 1`, input shape $1 \times 9 \times 128$): after 50 warm-up passes to stabilize CPU caches, 500 consecutive forward passes are timed with `time.perf_counter()`. Finally, cumulative federated communication overhead (MB) accounts for broadcasting global weights to $K = 17$ clients (downlink) and collecting updated weights back (uplink) across $R = 30$ rounds as given by (8):
$$\text{Total Comm. (MB)} = \frac{R \times K \times 2 \times B_{\text{model}}}{1024^2} \tag{8}$$
where $B_{\text{model}} = 41,286 \times 4\text{ bytes} = 161.27\text{ KB}$ is the raw FP32 parameter payload per transfer.
