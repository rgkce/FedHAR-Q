# II. RELATED WORK

Research intersecting wearable human activity recognition, decentralized optimization, formal privacy accounting, and low-bit neural network compression spans five distinct threads. Below we review representative studies in each area and define the empirical gap addressed by `FedHAR-Q`.

### A. Inertial Human Activity Recognition on UCI HAR

Anguita *et al.* [1] established the UCI HAR benchmark by recording 50 Hz waist-mounted smartphone accelerometer and gyroscope streams from 30 volunteers performing six everyday activities. By segmenting the recordings into 2.56 s sliding windows (128 readings with 50% overlap) and feeding 561 engineered time- and frequency-domain descriptors into a multi-class support vector machine (MC-SVM), they achieved 96.00% test accuracy [1]. Hand-built feature banks, however, add signal-processing overhead on the sensing node and can miss short-lived temporal phase transitions in raw waveforms.

Subsequent HAR pipelines moved toward end-to-end representation learning. Sarkar *et al.* [2] transformed 1D inertial signals into 2D time-frequency scalograms via continuous wavelet transforms (CWT), trained a spatial-attention 2D-CNN, and applied genetic algorithm feature selection to prune 1,024 descriptors down to 242, reporting 99.45% accuracy on UCI HAR. Computing wavelet images alongside multi-stage evolutionary search imposes substantial compute demand that is ill-suited to local on-device training. Operating directly on the nine raw UCI HAR channels, Raja Sekaran *et al.* [3] combined dilated causal convolutions with gated recurrent units in a hybrid TCN-GRU (~183K parameters) and reached 97.25% accuracy under subject-independent evaluation. All three studies [1]–[3] still pool every participant's raw motion recordings on a central machine. As Aouedi *et al.* [4] emphasize in their federated HAR survey, centralizing continuous biomechanical streams exposes personal behavior and motivates lightweight architectures that integrate federated learning, formal differential privacy, and low-bit quantization.

### B. Federated Learning and Decentralized HAR

McMahan *et al.* [5] formulated `FederatedAveraging` (`FedAvg`), demonstrating that running multiple local epochs ($E$) on client devices prior to weight averaging cuts communication rounds by one to two orders of magnitude compared with distributed SGD, even under unbalanced and non-identically distributed (Non-IID) client data. Surveying open challenges in the field, Kairouz *et al.* [6] organized federated systems bottlenecks around statistical heterogeneity, communication bandwidth, and gradient leakage, explicitly identifying the joint behavior of continuous differential privacy noise and discrete parameter quantization as an open systems design problem.

Within wearable healthcare sensing, Albogamy [7] introduced a Perceptual Extraction Network (PEN) pairing three 1D-CNN layers with an LSTM-GRU backbone under class-weighted `FedAvg`, reporting 95.60% accuracy on UCI HAR alongside stable convergence on HARTH and HAR70+. Privacy in that architecture relied solely on keeping raw recordings local; neither formal differential privacy nor INT8 model compression was incorporated [7]. To make heterogeneous federated evaluations reproducible across desktop simulations and embedded hardware, Beutel *et al.* [8] built the open-source `Flower` framework, whose `ClientProxy` abstraction cleanly decouples federated round orchestration from local PyTorch execution.

### C. Differential Privacy in Deep and Federated Models

Keeping raw samples on client hardware does not prevent an honest-but-curious server from probing shared weight updates via gradient inversion or membership inference attacks [13]. Abadi *et al.* [9] introduced `DP-SGD` for private deep learning, bounding per-example sensitivity by clipping each individual gradient in $L_2$ norm to threshold $C$ before injecting calibrated Gaussian noise. Mironov [10] subsequently proposed Rényi Differential Privacy (RDP) around order-$\alpha$ Rényi divergence ($\alpha > 1$), yielding tight linear composition across repeated Poisson-subsampled Gaussian steps while preserving mathematical immunity to data-independent post-processing.

Defining the unit of privacy protection is critical in federated settings. McMahan *et al.* [11] evaluated *user-level* `DP-FedAvg` across 763,430 Reddit clients, masking an entire user's local history at once. User-level noise averages out cleanly when hundreds of thousands of devices participate per cohort, whereas on small wearable benchmarks such as UCI HAR (30 subjects in total), user-level perturbation overwhelms model convergence. Protecting individual 2.56 s windows within each client's local training loop via *sample-level* Poisson `DP-SGD`—with explicit per-client $(\varepsilon_k, \delta)$ verification—therefore serves as the practical formulation when its scope is documented transparently. On the implementation side, Yousefpour *et al.* [12] developed `Opacus` in PyTorch, pairing vectorized per-sample gradient hooks with `DPDataLoader` Poisson sampling and `RDPAccountant`, while proving that standard `BatchNorm` violates per-sample privacy by mixing batch statistics and must be replaced by sample-internal layers such as `GroupNorm`. Comparing privacy mechanisms for FL, Saha *et al.* [13] confirmed that homomorphic encryption (HE) and secure multiparty computation (SMPC) incur heavy runtime penalties on edge nodes, leaving DP-SGD as the most practical defense when paired with compact networks.

### D. Post-Training INT8 Quantization for Edge Inference

Mapping 32-bit floating-point tensors onto 8-bit integer grids is the standard pathway for deploying neural networks on memory-constrained processors. Jacob *et al.* [14] formalized scale ($S$) and zero-point ($Z$) affine quantization for integer-arithmetic-only inference, shrinking model storage by up to $4\times$ and cutting mobile CPU latency on vision benchmarks. Nagel *et al.* [15] systematized quantization-aware training (QAT) and static post-training quantization (PTQ), showing that per-channel symmetric weight quantization paired with calibrated asymmetric activation observers preserves accuracy without retraining. Reviewing hardware efficiency, Gholami *et al.* [16] reported that 8-bit integer multiply-accumulate units on 45 nm silicon consume $18.5\times$ to $30\times$ less energy than FP32 units while alleviating memory-bus bottlenecks. Those foundational quantization pipelines [14]–[16], however, were designed on noiseless centralized models and did not examine either how static PTQ interacts with DP-perturbed federated weights or how calibration data selection affects formal DP guarantees.

### E. Joint Differential Privacy and Quantization: Research Gap

Recent theoretical studies combine differential privacy and quantization inside federated learning, but target uplink communication rather than on-device edge inference. Youn *et al.* [17] proposed a Randomized Quantization Mechanism (RQM) achieving RDP bounds directly from subsampled quantization levels and stochastic rounding at 4-bit uplink precision. Guo *et al.* [18] formulated interpolated minimum-variance unbiased (`I-MVU`) compression over exponential families to approach FP32 Gaussian privacy-utility curves down to 1-bit gradient updates. Using shared client-server randomness and subtractive dithering, Hasırcıoğlu and Gündüz [19] replicated centralized Gaussian DP noise while shrinking uplink payloads by $5.5\times$ to $12\times$. Analyzing quantized Gaussian updates through RDP, Kang *et al.* [20] proved that post-update quantization preserves privacy via post-processing immunity and empirically weakens likelihood-ratio membership inference attacks (`LiRA MIA`) as bit width decreases.

Table I contrasts these five research threads against `FedHAR-Q`. Existing HAR studies [1]–[3], [7] omit formal DP accounting and INT8 edge compression, whereas joint DP-quantization works [17]–[20] compress *uplink training gradients* on image datasets (`MNIST`, `FEMNIST`, `CIFAR-10`). None of them evaluate what happens when a federated 1D-CNN trained on raw wearable inertial streams under per-client Poisson RDP accounting undergoes strict post-processing static INT8 PTQ without private calibration data reuse, nor how DP noise selectively reshapes the $6 \times 6$ dynamic-versus-static confusion matrix. Our study fills this empirical gap across 35 controlled runs.

---

### TABLE I: SUMMARY OF REPRESENTATIVE PRIOR WORK AND POSITIONING OF THIS STUDY

| Study | Year | Domain & Dataset | Model Architecture | Federated Learning | Differential Privacy | Quantization Scope |
| :--- | :---: | :--- | :--- | :---: | :---: | :--- |
| Anguita *et al.* [1] | 2013 | HAR (UCI HAR) | MC-SVM (561 features) | No | No | None (FP32) |
| Sarkar *et al.* [2] | 2023 | HAR (UCI HAR, CWT) | Spatial-Att. 2D-CNN + GA | No | No | None (FP32) |
| Raja Sekaran *et al.* [3] | 2024 | HAR (UCI HAR raw) | Hybrid TCN-GRU (183K) | No | No | None (FP32) |
| Aouedi *et al.* [4] | 2024 | Federated HAR | Survey | Yes (HFL / VFL) | Conceptual | Conceptual (open issue) |
| McMahan *et al.* [5] | 2017 | Vision & Text | CNN, 2NN, LSTM | Yes (`FedAvg`) | No | None (FP32) |
| Kairouz *et al.* [6] | 2021 | FL Open Problems | Monograph / Survey | Yes | Yes | DP $\times$ Quant. trade-off |
| Albogamy [7] | 2025 | IoMT HAR (UCI HAR) | 1D-CNN + LSTM-GRU | Yes (Weighted FedAvg) | No | None (FP32) |
| Beutel *et al.* [8] | 2020 | FL Systems | `Flower` framework | Yes (`Flower`) | No | None (FP32) |
| Abadi *et al.* [9] | 2016 | Vision (MNIST, CIFAR) | Deep CNN / PCA | No | Yes (`DP-SGD`) | None (FP32) |
| Mironov [10] | 2017 | Privacy Theory | Analytical framework | — | Yes (Rényi DP) | None |
| McMahan *et al.* [11] | 2018 | NLP (Reddit) | RNN / LSTM | Yes (`DP-FedAvg`) | Yes (User-level DP) | None (FP32) |
| Yousefpour *et al.* [12] | 2021 | DP Library (PyTorch) | `Opacus` (`GroupNorm`) | — | Yes (`DP-SGD`, RDP) | None (FP32) |
| Saha *et al.* [13] | 2024 | Private FL | Survey | Yes | Yes (DP, HE, SMPC) | Uplink compression |
| Jacob *et al.* [14] | 2018 | Vision (ImageNet) | MobileNets, ResNet | No | No | Yes (INT8 inference / QAT) |
| Nagel *et al.* [15] | 2021 | Vision (ImageNet) | ResNet, MobileNetV2 | No | No | Yes (INT8 / INT4 PTQ & QAT) |
| Gholami *et al.* [16] | 2022 | Edge AI Inference | Survey | No | No | Yes (INT8 hardware survey) |
| Youn *et al.* [17] | 2023 | Vision (EMNIST, CIFAR) | 2D-CNN | Yes | Yes (RDP via RQM) | 4-bit gradient communication |
| Guo *et al.* [18] | 2023 | Vision (FEMNIST, CIFAR) | ConvNet, WideResNet | Yes | Yes (RDP via `I-MVU`) | 1-bit gradient communication |
| Hasırcıoğlu & Gündüz [19] | 2024 | Vision (MNIST, CIFAR) | LeNet, ResNet-18 | Yes | Yes (Dithered DP) | Gradient communication |
| Kang *et al.* [20] | 2024 | Vision (CIFAR-10, MIA) | ResNet-18 | Yes | Yes (RDP analysis) | Gradient communication |
| **This Work (`FedHAR-Q`)** | **2026** | **UCI HAR (9-ch. raw, subject split, 5 seeds)** | **Compact 1D-CNN (`GroupNorm`, 41K params)** | **Yes (`Flower FedAvg`, 17 clients)** | **Yes (Poisson `DP-SGD`, per-client RDP, $\varepsilon=3; 8$)** | **Yes (Strict post-processing `val_proxy` INT8 PTQ & dynamic/static audit)** |
