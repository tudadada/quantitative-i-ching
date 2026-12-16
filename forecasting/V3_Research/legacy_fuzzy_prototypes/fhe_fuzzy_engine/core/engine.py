"""
Cloud Fuzzy Inference Engine over FHE
Executes homomorphic medical triage without possessing the decryption secret key.
"""

import time
from typing import Dict, Any, List
import tenseal as ts
from .rule import HomomorphicRuleEvaluator
from ..models.telemedicine_triage import TelemedicineTriageModel

class CloudFuzzyEngine:
    """
    Cloud Server Fuzzy Inference Engine operating strictly on encrypted ciphertexts.
    Zero-knowledge architecture: Server never sees raw vitals or plaintext scores.
    """

    def __init__(self, server_context: ts.Context, model: TelemedicineTriageModel = None):
        self.ctx = server_context
        self.model = model or TelemedicineTriageModel()

    def evaluate_encrypted_telemetry_simd(
        self,
        enc_ante_1: ts.CKKSVector,
        enc_ante_2: ts.CKKSVector
    ) -> Dict[str, Any]:
        """
        Evaluates the entire clinical rule base using SIMD vectorization.
        Computes all rules in a single ciphertext multiplication (Depth = 1).
        """
        t0 = time.perf_counter()
        consequences = self.model.get_consequences_vector()

        # SIMD multiplication evaluates ALL rules concurrently
        w_vec, weighted_vec = HomomorphicRuleEvaluator.simd_evaluate_rules(
            enc_ante_1, enc_ante_2, consequences
        )

        latency_ms = (time.perf_counter() - t0) * 1000

        return {
            "enc_w_vec": w_vec,
            "enc_weighted_vec": weighted_vec,
            "server_latency_ms": latency_ms,
            "mode": "SIMD_Vectorized",
            "rules_count": len(consequences)
        }
