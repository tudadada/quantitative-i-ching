"""
Baseline Deep Learning Model over FHE (CryptoNets / Polynomial MLP)
Standard Polynomial Neural Network for the same 8-vital medical triage task.
Requires Multiplicative Depth = 4 and Ring Dimension N = 16,384.
"""

import time
from typing import Dict, Any, List
import tenseal as ts
import numpy as np
from ..config import FHENNConfig

class BaselineMedicalNN:
    """
    CryptoNets-style 3-Layer Polynomial MLP:
    Input: 8 normalized clinical vitals
    Hidden 1: 16 neurons with square activation (x^2)
    Hidden 2: 8 neurons with square activation (x^2)
    Output: 1 continuous risk score
    """

    def __init__(self, ctx: ts.Context):
        self.ctx = ctx
        # Deterministic synthetic weights for benchmark reproducibility
        np.random.seed(42)
        self.W1 = np.random.uniform(-0.4, 0.4, (16, 8)).tolist()
        self.b1 = [0.05] * 16

        self.W2 = np.random.uniform(-0.3, 0.3, (8, 16)).tolist()
        self.b2 = [0.05] * 8

        self.W3 = np.random.uniform(0.1, 0.5, (8,)).tolist()

    def evaluate_encrypted(self, enc_input_vector: ts.CKKSVector) -> Dict[str, Any]:
        """
        Executes homomorphic inference of the 3-layer polynomial neural network.
        Accumulates multiplicative depth = 4.
        """
        t0 = time.perf_counter()

        # --- Layer 1: 8 inputs -> 16 hidden neurons with x^2 activation ---
        h1 = []
        for i in range(16):
            node = enc_input_vector.dot(self.W1[i]) + [self.b1[i]]
            # Square activation (CryptoNets standard): consumes 1 multiplication depth
            h1.append(node * node)

        # --- Layer 2: 16 hidden -> 8 hidden neurons with x^2 activation ---
        h2 = []
        for j in range(8):
            node = h1[0] * self.W2[j][0]
            for k in range(1, 16):
                node += (h1[k] * self.W2[j][k])
            node += [self.b2[j]]
            # Second square activation: consumes another multiplication depth
            h2.append(node * node)

        # --- Layer 3: 8 hidden -> 1 output score ---
        out = h2[0] * self.W3[0]
        for j in range(1, 8):
            out += (h2[j] * self.W3[j])

        latency_ms = (time.perf_counter() - t0) * 1000

        return {
            "enc_output": out,
            "server_latency_ms": latency_ms,
            "multiplicative_depth": 4,
            "architecture": "MLP(8 -> 16[x^2] -> 8[x^2] -> 1)"
        }
