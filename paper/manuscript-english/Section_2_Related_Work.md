# II. RELATED WORK

Research relevant to our study spans four areas: inertial human activity recognition, federated optimization on non-IID sensor streams, differential privacy in deep learning, and low-bit neural network quantization. Below we review representative work in each thread and pinpoint the empirical gap addressed by `FedHAR-Q`.

### A. Inertial Human Activity Recognition on UCI HAR

Anguita *et al.* [1] established the UCI HAR benchmark by recording 50 Hz waist-mounted smartphone accelerometer and gyroscope streams from 30 volunteers performing six everyday activities. By segmenting the signals into 2.56 s windows (128 readings with 50% overlap) and feeding 561 engineered time- and frequency-domain features into a multi-class support vector machine (MC-SVM), they achieved 96.00% test accuracy [1]. Hand-built feature banks, however, require domain-specific signal processing on the device and can miss subtle phase shifts in raw motion traces.

Recent HAR pipelines let neural networks extract features directly. Sarkar *et al.* [2] converted 1D sensor recordings into 2D scalograms via continuous wavelet transforms (CWT), applied a spatial-attention 2D-CNN, and used a genetic algorithm to prune the representation from 1,024 features down to 242, reporting 99.45% accuracy on UCI HAR. Despite its strong accuracy, computing wavelet images and running multi-stage evolutionary selection is too heavy for local training on small wearables. Working directly on the nine raw UCI HAR channels, Raja Sekaran *et al.* [3] paired dilated causal convolutions with gated recurrent units in a hybrid TCN-GRU (~183K parameters) and reached 97.25% accuracy under subject-independent evaluation. All of these models [1]–[3] still pool every participant's raw data on a single machine. As Aouedi *et al.* [4] point out in their survey of federated HAR, centralizing continuous motion logs exposes private behavior and motivates lightweight designs that bring together federated training, formal privacy guarantees, and low-bit compression.

### B. Federated Learning and Decentralized HAR

McMahan *et al.* [5] introduced `FederatedAveraging` (`FedAvg`), showing that running multiple local epochs ($E$) on client devices before averaging weights cuts communication rounds by one to two orders of magnitude compared with distributed SGD, even when client data are unbalanced and non-IID. In a broad review of the field, Kairouz *et al.* [6] grouped open federated challenges around statistical heterogeneity, communication cost, and gradient leakage, explicitly flagging the interaction between continuous differential privacy noise and discrete parameter quantization as an unresolved design trade-off.

Within healthcare and wearable sensing, Albogamy [7] proposed a Perceptual Extraction Network (PEN) combining three 1D-CNN layers with an LSTM-GRU backbone trained via class-weighted `FedAvg`, reporting 95.60% accuracy on UCI HAR alongside stable results on HARTH and HAR70+. Privacy in that system relied solely on keeping raw data local; neither differential privacy nor INT8 model compression was included [7]. To make federated experiments reproducible across both desktop simulations and embedded boards, Beutel *et al.* [8] developed the open-source `Flower` framework, whose `ClientProxy` abstraction separates protocol orchestration from the underlying PyTorch training loop.

### C. Differential Privacy in Deep and Federated Models

Keeping raw samples on client devices does not stop a curious server from probing weight updates via gradient inversion or membership inference attacks [13]. Abadi *et al.* [9] addressed training-data leakage in deep networks through `DP-SGD`, which bounds per-example sensitivity by clipping each sample's $L_2$ gradient norm to $C$ before adding Gaussian noise, while tracking cumulative privacy loss through a moments accountant. Mironov [10] later formulated Rényi Differential Privacy (RDP) around Rényi divergence of order $\alpha > 1$, giving tighter linear composition across hundreds of Gaussian queries while preserving immunity to deterministic post-processing.

When applying differential privacy inside FL, defining the granularity of protection is critical. McMahan *et al.* [11] studied *user-level* `DP-FedAvg` across 763,430 Reddit clients, hiding an entire user's local history at once. That guarantee works well when hundreds of thousands of clients participate, because averaging absorbs server-level noise. On small wearable cohorts such as UCI HAR (30 subjects in total), user-level noise overwhelms model updates, making *sample-level* local DP-SGD—which protects individual sensor windows within each client's training run—the practical choice provided its scope is stated clearly. On the software side, Yousefpour *et al.* [12] released `Opacus` for PyTorch, vectorizing per-sample gradient computation and pairing it with an `RDPAccountant`. They also showed why standard Batch Normalization breaks per-sample privacy by mixing batch statistics, requiring intra-sample alternatives such as `GroupNorm` [12]. As Saha *et al.* [13] note in comparing privacy defenses for FL, homomorphic encryption and secure multiparty computation impose steep runtime overheads on edge nodes, leaving DP-SGD as the most realistic option if its utility drop can be managed on compact networks.

### D. Post-Training INT8 Quantization for Edge Inference

Mapping 32-bit floating-point tensors onto 8-bit integers is the standard route to shrinking neural networks for memory-limited processors. Jacob *et al.* [14] introduced an affine quantization mapping defined by scale ($S$) and zero-point ($Z$) parameters that enables integer-only arithmetic, cutting model footprints by roughly $4\times$ and halving mobile CPU latency on vision tasks. Nagel *et al.* [15] contrasted quantization-aware training (QAT) with post-training static quantization (PTQ), showing that per-channel symmetric weight quantization paired with calibrated asymmetric activations preserves accuracy without retraining. Surveying hardware efficiency, Gholami *et al.* [16] noted that 8-bit integer multiply-accumulate operations on 45 nm silicon draw $18.5\times$ to $30\times$ less energy than FP32 counterparts while easing memory-bandwidth bottlenecks. Yet these quantization pipelines [14]–[16] were benchmarked on clean, centrally trained networks, leaving open how PTQ behaves when weights carry stochastic perturbations from federated DP-SGD.

### E. Joint Differential Privacy and Quantization: Research Gap

Several recent papers combine differential privacy and quantization in federated settings, but with a different goal. Youn *et al.* [17] proposed a Randomized Quantization Mechanism (RQM) that achieves RDP guarantees directly from subsampled quantization levels and stochastic rounding at 4-bit uplink precision without external Gaussian noise. Guo *et al.* [18] designed interpolated minimum-variance unbiased (`I-MVU`) compression over exponential families to retain near-FP32 privacy-utility curves down to 1-bit gradient updates. Using shared client-server randomness and subtractive dithering, Hasırcıoğlu and Gündüz [19] matched centralized Gaussian DP noise while shrinking uplink payloads by $5.5\times$ to $12\times$. Analyzing quantized Gaussian updates through RDP, Kang *et al.* [20] proved that post-update quantization preserves formal privacy via post-processing immunity and empirically weakens likelihood-ratio membership inference attacks (`LiRA MIA`) at lower bit widths.

Table I contrasts these lines of research against our work. Existing HAR papers [1]–[3], [7] omit formal DP and INT8 compression, whereas joint DP-quantization studies [17]–[20] compress *training communications* on image benchmarks (`MNIST`, `FEMNIST`, `CIFAR-10`). None of them evaluate what happens when a federated 1D-CNN trained on raw wearable signals under Rényi-accounted DP-SGD undergoes static FP32 $\rightarrow$ INT8 post-training quantization for edge deployment. Our study fills this gap by systematically measuring classification utility, per-activity sensitivity, memory savings, and CPU latency across seven controlled conditions.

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
| **This Work (`FedHAR-Q`)** | **2026** | **HAR (UCI HAR 9-ch. raw, subject-wise split)** | **Compact 1D-CNN (`GroupNorm`, 41K params)** | **Yes (`Flower FedAvg`, 17 clients)** | **Yes (`Opacus DP-SGD`, RDP, $\varepsilon_1=3.0, \varepsilon_2=8.0$)** | **Yes (Static FP32 $\rightarrow$ INT8 PTQ edge inference & DP interaction)** |
