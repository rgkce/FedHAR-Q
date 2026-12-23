# III. METHODOLOGY

`FedHAR-Q` combines subject-disjoint preprocessing, a compact `GroupNorm` 1D-CNN, Poisson-subsampled DP-SGD with per-client RDP accounting, strict post-processing static `INT8` PTQ, and dynamic-versus-static confusion matrix decomposition.

### A. Dataset and Zero-Leakage Subject-Disjoint Preprocessing

Experiments use the public UCI HAR benchmark [1], collected at $50\text{ Hz}$ from waist-mounted smartphones worn by 30 volunteers performing three dynamic (`WALKING`, `WALKING_UPSTAIRS`, `WALKING_DOWNSTAIRS`) and three static (`SITTING`, `STANDING`, `LAYING`) activities ($y \in \{0, \dots, 5\}$). Nine raw inertial channels (`body_acc`, `body_gyro`, `total_acc`) are sliced into $2.56\text{ s}$ windows with $50\%$ overlap, representing each example as $X_i \in \mathbb{R}^{9 \times 128}$.

Because overlapping adjacent windows share 64 samples, random window-level splitting leaks subject gait patterns across splits. We partition strictly by participant: the official $|\mathcal{S}_{\text{test}}| = 9$ test subjects ($N_{\text{test}} = 2,947$ windows) stay locked away from training, model selection, and PTQ calibration. The remaining 21 subjects are split with a fixed seed into $|\mathcal{S}_{\text{train}}| = 17$ federated clients ($N_{\text{train}} = 5,879$, $281 \le n_k \le 408$) and $|\mathcal{S}_{\text{val}}| = 4$ validation/proxy participants ($N_{\text{val}} = 1,473$), satisfying (1):
$$\mathcal{S}_{\text{train}} \cap \mathcal{S}_{\text{val}} = \emptyset, \quad \mathcal{S}_{\text{train}} \cap \mathcal{S}_{\text{test}} = \emptyset, \quad \mathcal{S}_{\text{val}} \cap \mathcal{S}_{\text{test}} = \emptyset \tag{1}$$

Channel-wise Z-score statistics ($\mu_c, \sigma_c$) are computed solely over the 17 training subjects via (2):
$$\mu_c = \frac{1}{N_{\text{train}} T} \sum_{i=1}^{N_{\text{train}}} \sum_{t=1}^{T} X_{i,c,t}, \quad \sigma_c = \sqrt{\frac{1}{N_{\text{train}} T} \sum_{i=1}^{N_{\text{train}}} \sum_{t=1}^{T} (X_{i,c,t} - \mu_c)^2} + \epsilon \tag{2}$$
where $c \in \{1, \dots, 9\}$ and $\epsilon = 10^{-8}$, normalizing every split via $\tilde{X}_{i,c,t} = (X_{i,c,t} - \mu_c) / \sigma_c$. Each training participant forms one natural Non-IID client. **Note:** Channel statistics $(\mu_c, \sigma_c)$ are computed without DP noise solely over the 17 training participants (preventing test-set leakage) and then applied to `val_proxy` and test splits; thus, global normalization introduces a minor data-dependent transformation outside strict DP accounting, discussed in the Limitations.

### B. Privacy- and Quantization-Compatible 1D-CNN (`FedHAR1DCNN`)

All regimes share the exact 41,286-parameter `FedHAR1DCNN` backbone to eliminate architectural confounding. Framed by `QuantStub()` and `DeQuantStub()` gates, the network stacks Block 1 (`Conv1d 9→32, k=5, p=2`, `GroupNorm(8)`, `ReLU`, `MaxPool1d(2)` — `1,536` params), Block 2 (`Conv1d 32→64, k=5, p=2`, `GN(8)`, `ReLU`, `MaxPool1d(2)` — `10,432` params), Block 3 (`Conv1d 64→64, k=3, p=1`, `GN(8)`, `ReLU`, `AdaptiveAvgPool1d(4)` — `12,480` params), and a classifier head (`Linear 256→64`, `ReLU`, `Dropout(0.2)`, `Linear 64→6` — `16,838` params). Because `BatchNorm1d` couples samples across a mini-batch and invalidates per-example DP clipping [12], every block uses sample-internal `GroupNorm(8)`. Keeping parameter count compact ($d = 41,286$) bounds expected isotropic noise energy ($\mathbb{E}[\|\xi\|_2^2] = d \sigma_k^2 C^2$) [9], [13], while `AdaptiveAvgPool1d(4)` preserves four temporal sub-segments ($64 \times 4 = 256$) to retain gait-phase transitions.

### C. Federated Optimization, Poisson DP-SGD, and Per-Client RDP

Across $K = 17$ clients, global optimization minimizes the sample-weighted cross-entropy objective in (3) [5], aggregating local weights $w_k^{(r)}$ after $E$ local epochs in round $r \in \{1, \dots, R\}$ via (4) [5], [8]:
$$\min_{w \in \mathbb{R}^d} F(w) = \sum_{k=1}^{K} \frac{n_k}{N_{\text{train}}} F_k(w) \tag{3}$$
$$w^{(r)} = \sum_{k=1}^{K} \frac{n_k}{N_{\text{train}}} w_k^{(r)} \tag{4}$$

Under DP regimes (`E4`–`E7`), local mini-batches are drawn via true **Poisson subsampling** (`Opacus DPDataLoader`, $q_k = 1 / |\mathcal{B}_k|$) to match RDP's subsampled Gaussian theorem [10], [12]. Because realized batch size $|\mathcal{B}_t|$ fluctuates randomly, dividing by $|\mathcal{B}_t|$ leaks shard size; we therefore evaluate sum-reduced cross-entropy (`reduction="sum"`) and lock the `DPOptimizer` (`loss_reduction="mean"`, `expected_batch_size` $= B_k^* = \text{round}(q_k n_k)$) denominator to the constant expected batch size. In `Opacus 1.6.0`, `add_noise()` perturbs the summed clipped gradients before `scale_grad()` divides by $B_k^*$ with no manual gradient rescaling, matching (5) exactly [9], [12] (empty Poisson draws receive zero-sum Gaussian noise):
$$\tilde{g}_i = \frac{g_i}{\max\left(1, \|g_i\|_2 / C\right)}, \quad \hat{g}_{\mathcal{B}_t} = \frac{1}{B_k^*} \left( \sum_{i \in \mathcal{B}_t} \tilde{g}_i + \mathcal{N}\left(0, \sigma_k^2 C^2 \mathbf{I}_d\right) \right) \tag{5}$$

Order-$\alpha$ Rényi divergence $\rho_k(\alpha)$ accumulated over $T_k = R \cdot E \cdot |\mathcal{B}_k|$ Poisson steps converts into client $k$'s individual $(\varepsilon_k, \delta)$-DP bound via (6) [10], [12]:
$$\varepsilon_k(\delta) = \min_{\alpha > 1} \left\{ \rho_k(\alpha) + \frac{\ln(1/\delta)}{\alpha - 1} \right\} \tag{6}$$
Choosing $\delta = 10^{-4}$ satisfies $\delta \ll 1/n_k$ not just across the pooled set ($1/5,879$) but individually on every client: even on the largest shard ($n_{\max} = 408 \implies 1/n_{\max} = 2.45 \times 10^{-3}$), the safety margin is $24.5\times$ (`range`: $24.5\times$–$35.6\times$). Opacus calibrates a dedicated $\sigma_k$ for each step tier $T_k \in \{300, 360, 420\}$ so no client exceeds $\varepsilon_{\text{target}}$. This formulation delivers sample-level DP-SGD protecting individual windows rather than user-level client DP [11].

### D. Strict Post-Processing Static INT8 PTQ and Calibration Audit

Selected FP32 checkpoints are mapped onto an 8-bit integer grid via (7) [14], [15]:
$$q = \text{clip}\left( \left\lfloor r / S \right\rceil + Z, \, q_{\min}, \, q_{\max} \right), \quad \hat{r} = S \cdot (q - Z) \tag{7}$$
Weights use per-channel symmetric `qint8` ($Z = 0$), activations use per-tensor asymmetric `quint8` [15], [16], and `GroupNorm` modules are bridged via `DeQuantStub → GroupNorm → QuantStub`.

By DP's *post-processing immunity* theorem [10], [20], quantizing an $(\varepsilon, \delta)$-DP checkpoint $w_{\text{FP32}}$ incurs zero extra privacy cost ($\Delta\varepsilon_{\text{PTQ}} = 0$) **only if quantization does not access the protected training data $\mathcal{D}_{\text{train}}$ again**. Running unclipped `HistogramObserver` passes over $\mathcal{D}_{\text{train}}$ creates a theoretical side channel via outlier-shifted scales. To eliminate private data reuse, we calibrate static activation observers solely on the **disjoint 4-subject proxy split $\mathcal{D}_{\text{val}}$ (`val_proxy`)**, preserving exact post-processing immunity ($\Delta\varepsilon_{\text{PTQ}} = 0$). We audit `val_proxy` against zero-data synthetic $\mathcal{N}(0,1)$ calibration and diagnostic $\mathcal{D}_{\text{train}}$ calibration.

### E. Dynamic vs. Static Confusion Matrix Decomposition

To quantify selective DP impact across movement regimes, each $6 \times 6$ confusion matrix $M = [m_{ij}]$ is split into dynamic ($\mathcal{C}_{\text{dyn}} = \{0, 1, 2\}$) and static ($\mathcal{C}_{\text{stat}} = \{3, 4, 5\}$) blocks. For either group $g$ and complement $\bar{\mathcal{C}}_g$, exact block recall, intra-block confusion, and cross-block leakage are computed via (8):
$$\text{Recall}_g = \frac{\sum_{i \in \mathcal{C}_g} m_{ii}}{N_g}, \quad \text{IntraConf}_g = \frac{\sum_{i \in \mathcal{C}_g} \sum_{j \in \mathcal{C}_g, j \neq i} m_{ij}}{N_g}, \quad \text{CrossLeak}_g = \frac{\sum_{i \in \mathcal{C}_g} \sum_{j \in \bar{\mathcal{C}}_g} m_{ij}}{N_g} \tag{8}$$
where $N_g = \sum_{i \in \mathcal{C}_g} \sum_{j=0}^{5} m_{ij}$ and $\text{Recall}_g + \text{IntraConf}_g + \text{CrossLeak}_g = 1$.
