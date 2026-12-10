# Evaluating the Joint Impact of Differential Privacy and Quantization on Federated Human Activity Recognition

---

## Abstract

Continuous human activity recognition on smartphones and wearable sensors exposes personal behavioral routines when raw inertial recordings leave user devices, whereas tight memory budgets on edge hardware demand compact neural inference. This paper investigates the combined effect of federated learning, sample-level differentially private stochastic gradient descent, and static eight-bit post-training integer quantization on classification utility and edge resource consumption. Using nine-channel raw inertial signals from the UCI Human Activity Recognition dataset under a subject-disjoint split (17 training, 4 validation, and 9 test participants), we train a 41,286-parameter one-dimensional convolutional neural network with group normalization. To preserve strict post-processing immunity, static activation ranges are calibrated solely on the disjoint validation proxy split without revisiting private client data, and individual Rényi privacy budgets are verified across all 17 clients over five random seeds (35 runs). Non-private federated training reaches 90.02% test accuracy against the 93.47% centralized baseline. Pooled six-class confusion matrices reveal that privacy noise leaves static postures intact (85.80% recall even under the strictest budget) while confining over 97% of dynamic errors to intra-gait confusion among walking and stair classes. Eight-bit quantization avoids destructive error compounding, compressing model size by 2.80 times and cutting peak memory by 42.0%.

**Index Terms—** 1D-CNN, differential privacy, federated learning, human activity recognition, post-training quantization, Rényi differential privacy, UCI HAR.
