# III. METHODOLOGY

Our evaluation pipeline (`FedHAR-Q`) connects four stages under a single controlled setup: leak-free subject-wise preprocessing of raw inertial streams, a compact `GroupNorm` 1D-CNN architecture, `FedAvg` training paired with Rényi-accounted sample-level `DP-SGD`, and static `INT8` post-training quantization. Each component is formulated below.

### A. Dataset and Zero-Leakage Subject-Wise Protocol

We conduct all experiments on the public UCI HAR dataset [1], recorded from 30 volunteers (ages 19–48) wearing a waist-mounted Samsung Galaxy S II smartphone. Each participant performed six activities ($y \in \{0, 1, \dots, 5\}$: `WALKING`, `WALKING_UPSTAIRS`, `WALKING_DOWNSTAIRS`, `SITTING`, `STANDING`, and `LAYING`) while triaxial linear acceleration and angular velocity were sampled at 50 Hz. Instead of using the pre-computed 561-feature vectors, we feed the nine raw inertial channels (`body_acc_x/y/z`, `body_gyro_x/y/z`, and `total_acc_x/y/z`) directly to our temporal network. Signals are sliced into 2.56 s sliding windows with 50% overlap, representing each example as a matrix $X_i \in \mathbb{R}^{C_{\text{in}} \times T}$ with $C_{\text{in}} = 9$ channels and $T = 128$ time steps.

Randomly shuffling sliding windows across splits causes severe data leakage in wearable HAR: adjacent windows from the same person share nearly identical gait cadence and phone tilt, inflating test scores artificially. We prevent this by partitioning strictly at the participant level. The nine subjects assigned to the official benchmark test set ($|\mathcal{S}_{\text{test}}| = 9$, $N_{\text{test}} = 2,947$ windows) are locked away from all training, model selection, and quantization calibration steps. From the remaining 21 official training subjects ($7,352$ windows), a fixed seed separates $|\mathcal{S}_{\text{train}}| = 17$ training subjects ($N_{\text{train}} = 5,879$ windows) from $|\mathcal{S}_{\text{val}}| = 4$ validation subjects ($N_{\text{val}} = 1,473$ windows), guaranteeing pairwise disjoint subject sets as formalized in (1):
$$\mathcal{S}_{\text{train}} \cap \mathcal{S}_{\text{val}} = \emptyset, \quad \mathcal{S}_{\text{train}} \cap \mathcal{S}_{\text{test}} = \emptyset, \quad \mathcal{S}_{\text{val}} \cap \mathcal{S}_{\text{test}} = \emptyset \tag{1}$$

Channel-wise Z-score statistics are fitted exclusively on the 17 training subjects ($\mathcal{D}_{\text{train}}$) according to (2):
$$\mu_c = \frac{1}{N_{\text{train}} \cdot T} \sum_{i=1}^{N_{\text{train}}} \sum_{t=1}^{T} X_{i,c,t}, \quad \sigma_c = \sqrt{\frac{1}{N_{\text{train}} \cdot T} \sum_{i=1}^{N_{\text{train}}} \sum_{t=1}^{T} (X_{i,c,t} - \mu_c)^2} + \epsilon \tag{2}$$
where $c \in \{1, \dots, 9\}$ indexes the sensor channel and $\epsilon = 10^{-8}$ prevents division by zero. Every split is standardized via $\tilde{X}_{i,c,t} = (X_{i,c,t} - \mu_c) / \sigma_c$. In federated runs, each participant in $\mathcal{S}_{\text{train}}$ acts as a standalone client ($K = 17$, with local dataset sizes $281 \le n_k \le 408$), preserving natural user-level non-IID variation in posture and walking speed.

### B. Privacy- and Quantization-Compatible 1D-CNN (`FedHAR1DCNN`)

To isolate algorithmic effects without confounding model differences, every experimental condition uses the exact same backbone (`FedHAR1DCNN`), detailed in Table II. Three practical constraints shaped its design.

First, standard `BatchNorm1d` layers compute mean and variance across all examples in a mini-batch, creating cross-sample dependencies that violate per-sample gradient clipping in `DP-SGD` [12]. Replacing `BatchNorm1d` only in private runs would make comparison unfair. We therefore place `GroupNorm` ($G = 8$ channel groups) after every convolution in *all* runs, normalizing each `(9, 128)` window strictly within itself. Second, isotropic Gaussian noise injected during `DP-SGD` scales in squared Euclidean norm with parameter count $d$ [9], [13]. Over-parameterized networks drown in gradient noise on small client datasets, whereas our 41,286-parameter model (161.27 KB of raw FP32 tensors) stays expressive enough for six-class HAR without blowing up sensitivity. Third, rather than collapsing all time steps into a single scalar via global average pooling, Block 3 ends with `AdaptiveAvgPool1d(4)` ($64 \times 4 = 256$ features), retaining coarse temporal phase across the 2.56 s window to separate level walking from stair ascent and descent. Entry and exit quantization stubs (`QuantStub` and `DeQuantStub`) sit at the network boundaries; they act as no-ops in FP32 training and define affine quantization domains during INT8 conversion.

---

### TABLE II: LAYER CONFIGURATION AND PARAMETER BREAKDOWN OF `FedHAR1DCNN`

| Stage | Operations | Input Shape | Output Shape | Trainable Params |
| :--- | :--- | :---: | :---: | :---: |
| Input Stub | `QuantStub()` *(identity in FP32; quantizer in INT8)* | `(B, 9, 128)` | `(B, 9, 128)` | `0` |
| Conv Block 1 | `Conv1d(9 → 32, k=5, pad=2)` + `GroupNorm(8, 32)` + `ReLU` + `MaxPool1d(2)` | `(B, 9, 128)` | `(B, 32, 64)` | `1,536` |
| Conv Block 2 | `Conv1d(32 → 64, k=5, pad=2)` + `GroupNorm(8, 64)` + `ReLU` + `MaxPool1d(2)` | `(B, 32, 64)` | `(B, 64, 32)` | `10,432` |
| Conv Block 3 | `Conv1d(64 → 64, k=3, pad=1)` + `GroupNorm(8, 64)` + `ReLU` + `AdaptiveAvgPool1d(4)` | `(B, 64, 32)` | `(B, 64, 4)` | `12,480` |
| Classifier | `Flatten` $\rightarrow$ `Linear(256 → 64)` + `ReLU` + `Dropout(0.2)` $\rightarrow$ `Linear(64 → 6)` | `(B, 64, 4)` | `(B, 6)` | `16,838` |
| Output Stub | `DeQuantStub()` *(dequantizes output logits to FP32)* | `(B, 6)` | `(B, 6)` | `0` |
| **Total** | **Serialized footprint: 167.29 KB (FP32) / 59.78 KB (INT8)** | — | — | **`41,286`** |

---

### C. Federated Optimization, Sample-Level `DP-SGD`, and Rényi Accounting

#### 1) Federated Averaging (`FedAvg`)
Across $K = 17$ clients holding $n_k = |\mathcal{D}_k|$ local windows ($N_{\text{train}} = \sum_{k=1}^{K} n_k$), global training minimizes the sample-weighted cross-entropy loss in (3) [5]:
$$\min_{w \in \mathbb{R}^d} F(w) = \sum_{k=1}^{K} \frac{n_k}{N_{\text{train}}} F_k(w), \quad F_k(w) = \frac{1}{n_k} \sum_{(x_i, y_i) \in \mathcal{D}_k} \mathcal{L}_{\text{CE}}\left(f_w(x_i), y_i\right) \tag{3}$$

During communication round $r \in \{1, \dots, R\}$, the server broadcasts global weights $w^{(r-1)}$, each client runs $E$ local epochs of optimization to produce $w_k^{(r)}$, and the server aggregates client weights proportionally via (4) [5], [8]:
$$w^{(r)} = \sum_{k=1}^{K} \frac{n_k}{N_{\text{train}}} w_k^{(r)} \tag{4}$$

#### 2) Local Sample-Level `DP-SGD`
When differential privacy is turned on, each client wraps its local optimizer with `DP-SGD` [9]. For every sensor window $(x_i, y_i)$ in a local mini-batch $\mathcal{B}$, `Opacus` computes the individual gradient $g_i = \nabla_w \mathcal{L}_{\text{CE}}(f_w(x_i), y_i)$, clips its $L_2$ norm at threshold $C > 0$, and adds zero-mean Gaussian noise scaled by $\sigma_k C$ before averaging as defined in (5) [9], [12]:
$$\tilde{g}_i = \frac{g_i}{\max\left(1, \frac{\|g_i\|_2}{C}\right)}, \quad \hat{g}_{\mathcal{B}} = \frac{1}{|\mathcal{B}|} \left( \sum_{i \in \mathcal{B}} \tilde{g}_i + \mathcal{N}\left(0, \sigma_k^2 C^2 \mathbf{I}_d\right) \right) \tag{5}$$

#### 3) Rényi Differential Privacy (`RDP`) Accounting and Scope
To avoid loose bounds across repeated rounds, cumulative privacy expenditure is tracked via Rényi Differential Privacy [10]. A randomized mechanism $\mathcal{M}$ satisfies $(\alpha, \rho)$-RDP ($\alpha > 1$) if $D_\alpha(\mathcal{M}(D) \| \mathcal{M}(D')) \le \rho$ for all adjacent datasets $D, D'$ differing in one record. Over $T_{\text{steps}} = R \cdot E \cdot |\mathcal{B}_k|$ total local steps on client $k$, the accumulated Rényi divergence $\rho(\alpha)$ converts to standard $(\varepsilon, \delta)$-DP for target failure probability $\delta \in (0, 1)$ through (6) [10], [12]:
$$\varepsilon(\delta) = \min_{\alpha > 1} \left\{ \rho(\alpha) + \frac{\ln(1/\delta)}{\alpha - 1} \right\} \tag{6}$$
Setting $\delta = 10^{-4} < 1 / N_{\text{train}}$, we calibrate $\sigma_k$ per client over its exact step count so that the persistent accountant reaches the target budget ($\varepsilon_1 = 3.0$ or $\varepsilon_2 = 8.0$) at the end of round $R = 30$.

We emphasize the exact granularity of this guarantee. Our pipeline enforces *sample-level* local DP-SGD, bounding how much any single 2.56 s window $x_i$ can influence a client's shared update. It does *not* provide *user-level* DP [11], which masks the presence of an entire participant's history and requires cohorts of hundreds or thousands of clients to keep server noise manageable. Stating this distinction explicitly avoids conflating window-level protection with participant-level anonymity on small medical/wearable benchmarks.

### D. Post-Training Static `INT8` Quantization and Post-Processing Immunity

Once federated training finishes, the selected FP32 global model is compressed for edge deployment via post-training static quantization (`PTQ`) [14], [15]. Each real value $r \in \mathbb{R}$ is mapped onto an 8-bit integer grid $[q_{\min}, q_{\max}]$ through a scale $S \in \mathbb{R}^+$ and integer zero-point $Z \in \mathbb{Z}$ using (7) [14]:
$$q = \text{clip}\left( \left\lfloor \frac{r}{S} \right\rceil + Z, \, q_{\min}, \, q_{\max} \right), \quad \hat{r} = S \cdot (q - Z) \tag{7}$$

Following established quantization practice [15], [16], `Conv1d` and `Linear` weights use per-channel symmetric signed quantization (`qint8`, $Z = 0$, $[-128, 127]$) to prevent single-channel weight outliers from widening the step size $S$ of other filters. Intermediate activations use per-tensor asymmetric unsigned quantization (`quint8`, $[0, 255]$). Activation observers are calibrated solely on mini-batches drawn from $\mathcal{D}_{\text{train}}$, keeping $\mathcal{D}_{\text{test}}$ completely untouched. Because standard CPU integer backends lack a native quantized 1D `GroupNorm` kernel and `GroupNorm` statistics cannot be algebraically folded into preceding `Conv1d` weights, each `GroupNorm` module is wrapped in a lightweight `DeQuantStub → GroupNorm → QuantStub` bridge while convolutions, linear layers, `ReLU`, and pooling run in INT8.

By the post-processing theorem of differential privacy [10], [20], applying a deterministic mapping to an $(\varepsilon, \delta)$-differentially private output without querying private data anew incurs zero additional privacy loss. Because our calibration pass reads only existing training windows without updating model weights or transmitting statistics externally, the resulting INT8 models inherit the exact $(\varepsilon, \delta)$ guarantee of their parent FP32 checkpoints while occupying roughly $2.8\times$ less storage.
