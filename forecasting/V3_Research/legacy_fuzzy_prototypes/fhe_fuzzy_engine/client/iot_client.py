"""
Edge IoT / Telemedicine Client for FHE-Fuzzy Engine
Revised with strict singular denominator protection and privacy role enforcement.
"""

import time
from typing import Dict, Any, Tuple, List
import tenseal as ts
from ..core.crypto_context import FHEContextFactory
from ..models.telemedicine_triage import TelemedicineTriageModel

class MedicalIoTClient:
    """
    Edge IoT Client for Privacy-Preserving Telemedicine Monitoring.
    """

    def __init__(self, model: TelemedicineTriageModel = None):
        self.model = model or TelemedicineTriageModel()
        # Initialize client context containing the secret key
        self.ctx = FHEContextFactory.create_fuzzy_client_context()

    def get_public_context_bytes(self) -> bytes:
        """
        Exports public context (without secret key) to register with Cloud Server.
        """
        return FHEContextFactory.extract_server_public_context(self.ctx)

    def prepare_and_encrypt_telemetry(self, raw_vitals: Dict[str, float]) -> Dict[str, Any]:
        """
        Normalizes vitals and encrypts them into 2 compact SIMD vectors.
        """
        t0 = time.perf_counter()

        # Step 1: Normalize
        norm_vitals = self.model.normalize_vitals(raw_vitals)

        # Step 2: Prepare SIMD antecedents according to clinical rules
        ante_1, ante_2 = self.model.prepare_simd_antecedents(norm_vitals)

        # Step 3: Encrypt into CKKS vectors
        enc_ante_1 = ts.ckks_vector(self.ctx, ante_1)
        enc_ante_2 = ts.ckks_vector(self.ctx, ante_2)

        enc_latency_ms = (time.perf_counter() - t0) * 1000

        # Measure serialized payload size for IoT bandwidth tracking
        bytes_a1 = len(enc_ante_1.serialize())
        bytes_a2 = len(enc_ante_2.serialize())
        total_payload_bytes = bytes_a1 + bytes_a2

        return {
            "enc_ante_1": enc_ante_1,
            "enc_ante_2": enc_ante_2,
            "norm_vitals": norm_vitals,
            "encryption_latency_ms": enc_latency_ms,
            "payload_bytes": total_payload_bytes,
            "payload_kb": total_payload_bytes / 1024
        }

    def decrypt_and_diagnose(self, cloud_response: Dict[str, Any], epsilon: float = 1e-6) -> Dict[str, Any]:
        """
        Decrypts the two homomorphic vectors and performs final triage division.
        Guards against singular denominators (sum(w_k) <= epsilon) to avoid invalid risk scores.
        """
        t0 = time.perf_counter()

        rules_count = cloud_response["rules_count"]
        enc_w_vec = cloud_response["enc_w_vec"]
        enc_weighted_vec = cloud_response["enc_weighted_vec"]

        dec_w: List[float] = enc_w_vec.decrypt()[:rules_count]
        dec_weighted: List[float] = enc_weighted_vec.decrypt()[:rules_count]

        total_weight = sum(dec_w)

        # Exception handling for singular denominator
        if total_weight <= epsilon:
            dec_latency_ms = (time.perf_counter() - t0) * 1000
            return {
                "status": "INDETERMINATE / INSUFFICIENT_DATA",
                "risk_score": None,
                "severity": "INDETERMINATE",
                "color": "GRAY",
                "total_weight": total_weight,
                "decryption_latency_ms": dec_latency_ms,
                "top_firing_rules": []
            }

        weighted_sum = sum(dec_weighted)
        final_score = weighted_sum / total_weight
        final_score = max(0.0, min(1.0, float(final_score)))

        dec_latency_ms = (time.perf_counter() - t0) * 1000

        # Identify top active rules for clinical explainability
        rule_explanations = []
        for i, (r, w) in enumerate(zip(self.model.rules, dec_w)):
            if w > 0.10: # Significant firing threshold
                rule_explanations.append({
                    "rule_id": r.rule_id,
                    "name": r.name,
                    "firing_strength": float(w),
                    "rationale": r.clinical_rationale
                })
        rule_explanations.sort(key=lambda x: x["firing_strength"], reverse=True)

        if final_score >= 0.75:
            severity = "CRITICAL (Immediate ICU Intervention)"
            color = "RED"
        elif final_score >= 0.50:
            severity = "HIGH RISK (Urgent Medical Review)"
            color = "ORANGE"
        elif final_score >= 0.30:
            severity = "MODERATE (Enhanced Monitoring)"
            color = "YELLOW"
        else:
            severity = "NORMAL / STABLE"
            color = "GREEN"

        return {
            "status": "VALID",
            "risk_score": final_score,
            "severity": severity,
            "color": color,
            "total_weight": total_weight,
            "weighted_sum": weighted_sum,
            "decryption_latency_ms": dec_latency_ms,
            "top_firing_rules": rule_explanations
        }
