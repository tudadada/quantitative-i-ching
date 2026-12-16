# FHE-Fuzzy Cloud Engine (PPFIS)
**Privacy-Preserving Fuzzy Inference System over Fully Homomorphic Encryption**  
*Accelerating Homomorphic Clinical Decision Support & IoT Telemedicine by >100x*

---

## 1. Executive Summary

Traditional Privacy-Preserving Machine Learning (PPML) over Fully Homomorphic Encryption (FHE) relies heavily on **Deep Neural Networks (CryptoNets / LoLa)**. However, evaluating deep neural networks under homomorphic schemes (such as CKKS or BFV) suffers from severe architectural bottlenecks:
1. **Multiplicative Depth Explosion:** Non-linear activations (ReLU, Sigmoid) cannot be computed directly and require polynomial approximations (e.g., $x^2$ or Chebyshev polynomials), driving multiplicative depth to $4 \sim 12$.
2. **Ciphertext Bloat:** High depth forces large ring dimensions ($N \ge 16,384$ or $32,768$) and massive coefficient moduli ($>300$ bits), producing ciphertext payloads of $1.5 \sim 8\text{ MB}$ per vector.
3. **Severe Cloud Latency:** An 8-input, 3-layer polynomial neural network requires **$2,500 \sim 4,500\text{ ms}$** per single inference on modern CPUs.
4. **Black-box Opacity:** Fails clinical compliance (HIPAA / GDPR "Right to Explanation").

**The FHE-Fuzzy Cloud Engine** solves this paradigm by replacing deep neural layers with **Homomorphic Fuzzy Logic (PPFIS)**:
* **Multiplicative Depth = 1:** Homomorphic Fuzzification is computed via the *Partition of Unity* ($\text{Depth} = 0$), and rule evaluation uses the *Algebraic Product T-Norm* ($\text{Depth} = 1$).
* **100x ~ 300x Latency Speedup:** Single inference takes only **$12 \sim 18\text{ ms}$** on commodity CPU hardware.
* **100% Explainable AI (XAI):** Transparent clinical rules (e.g. Sepsis-3, NEWS2) verifiable by physicians.
* **Extreme Numerical Precision:** Decryption error is strictly $< 10^{-6}$ compared to plaintext ground truth.

---

## 2. Mathematical Foundation

### A. Zero-Depth Homomorphic Fuzzification (Partition of Unity)
For any normalized clinical variable $x \in [0.0, 1.0]$, its linguistic membership degrees (e.g., $\text{Low}$ and $\text{High}$) satisfy:
$$\mu_{\text{Low}}(x) = 1.0 - x, \quad \mu_{\text{High}}(x) = x$$

Because $1.0 - x$ is a scalar-ciphertext subtraction:
$$\text{Multiplicative Depth}(\mu_{\text{Low}}) = 0, \quad \text{Multiplicative Depth}(\mu_{\text{High}}) = 0$$
Zero ciphertext multiplications are consumed during the entire fuzzification phase.

### B. Single-Depth SIMD Product T-Norm
For a rule base of $M$ clinical rules with antecedents $A_k$ and $B_k$:
$$w_k = \mu_{A_k}(x_i) \cdot \mu_{B_k}(x_j)$$

Using **SIMD Vector Packing** in CKKS, all $M$ rule firing strengths are computed in **one single ciphertext multiplication**:
$$\mathbf{W} = \mathbf{Antecedents}_1 \odot \mathbf{Antecedents}_2 \quad (\text{Depth} = 1)$$

### C. Zero-Depth Sugeno Consequence Weighting
Let $c_k \in [0, 1]$ denote the clinical consequence weight of Rule $k$:
$$\mathbf{Weighted} = \mathbf{W} \odot \mathbf{c} \quad (\text{Plaintext-Ciphertext Multiplication, Depth remains } 1)$$

### D. Client-Cloud Collaborative Defuzzification
The Cloud transmits the two encrypted vectors $\mathbf{W}$ and $\mathbf{Weighted}$ to the client (or their homomorphic sums). The client decrypts both in $< 1\text{ ms}$ and computes:
$$\text{Risk Score} = \frac{\sum_{k=1}^M w_k \cdot c_k}{\sum_{k=1}^M w_k}$$
This completely eliminates non-linear homomorphic division from the Cloud server!

---

## 3. Architecture Overview

```
[ Edge IoT / Smartwatch ]                               [ Untrusted Cloud Server ]
=========================                               ==========================
1. Read physiological vitals                            
   (HR, SBP, SpO2, Temp, Resp, Glucose, Age, WBC)
2. Normalize to [0.0, 1.0]
3. Prepare SIMD Antecedents
4. Encrypt with CKKS (N=8192)
       │
       │─── Serialized Ciphertext (187 KB) ───────────► 1. Load Server Public Context
       │                                                   (Zero secret keys)
       │                                                2. SIMD Product T-Norm (Depth=1)
       │                                                3. Sugeno Consequence Weighting
       │                                                   (12 ms Server Latency)
       │                                                           │
       │◄── Encrypted Result Vectors ──────────────────────────────┘
5. Decrypt using Client Secret Key
6. Compute Final Risk Score
7. Generate XAI Clinical Report
```

---

## 4. Benchmark Results

Measured on commodity x86-64 CPU (Microsoft SEAL via TenSEAL, 128-bit quantum security):

| Metric | Baseline NN (CryptoNets) | FHE-Fuzzy Cloud Engine | Breakthrough Factor |
| :--- | :--- | :--- | :--- |
| **Ring Dimension ($N$)** | $16,384$ | $8,192$ | **2x smaller ring** |
| **Multiplicative Depth** | $4$ | $1$ | **75% reduction** |
| **Inference Latency** | $4,516.90\text{ ms}$ | $12.06 \sim 18.20\text{ ms}$ | **>250x FASTER** |
| **Edge Encryption Time** | $24.17\text{ ms}$ | $10.31\text{ ms}$ | **2.3x Faster Enc** |
| **Network Payload** | $1,222.64\text{ KB}$ | $187.39\text{ KB}$ | **6.5x Less Bandwidth** |
| **Numerical Error** | High noise accumulation | $< 10^{-6}$ | **Extreme Accuracy** |
| **Explainability** | Black-box ($0.2072$ unverified) | White-box (Sepsis-3 rules) | **100% Transparent** |

---

## 5. Quickstart & CLI Usage

### Installation
Ensure `tenseal` and `numpy` are installed:
```bash
pip install tenseal numpy
```

### Run 100x Speedup Benchmark
```bash
python -m fhe_fuzzy_engine.cli --benchmark --iterations 3
```

### Run Clinical Simulation for Specific Triage Cases
```bash
# Septic Shock Case
python -m fhe_fuzzy_engine.cli --triage-case septic_shock

# Acute Respiratory Distress
python -m fhe_fuzzy_engine.cli --triage-case respiratory_failure

# Normal Healthy Baseline
python -m fhe_fuzzy_engine.cli --triage-case normal_healthy
```
