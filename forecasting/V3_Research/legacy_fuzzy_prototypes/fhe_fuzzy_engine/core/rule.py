"""
Homomorphic Fuzzy Rule and T-Norm Operators for FHE-Fuzzy Engine
"""

from dataclasses import dataclass
from typing import List, Tuple

@dataclass
class ClinicalRuleDefinition:
    rule_id: str
    name: str
    antecedent_vars: Tuple[str, str]       # E.g. ("hr", "sbp")
    antecedent_terms: Tuple[str, str]      # E.g. ("high", "low")
    consequence: float                     # Sugeno consequence weight in [0, 1]
    clinical_rationale: str

class HomomorphicRuleEvaluator:
    """
    Evaluates fuzzy rules using Algebraic Product T-Norm and Sugeno Consequence.
    """

    @staticmethod
    def evaluate_product_tnorm(mu_a, mu_b):
        """
        Algebraic Product T-Norm: w = mu_a * mu_b
        Multiplicative depth cost: 1.
        """
        return mu_a * mu_b

    @staticmethod
    def simd_evaluate_rules(enc_antecedent_1, enc_antecedent_2, consequences_plaintext: List[float]):
        """
        Ultra-fast SIMD Rule Base Evaluation:
        Computes all rule firing strengths simultaneously in a single ciphertext multiplication!
        
        Args:
            enc_antecedent_1: Ciphertext containing [mu_A1, mu_A2, ..., mu_Am] in SIMD slots.
            enc_antecedent_2: Ciphertext containing [mu_B1, mu_B2, ..., mu_Bm] in SIMD slots.
            consequences_plaintext: Plaintext vector of consequence constants [c1, c2, ..., cm].
            
        Returns:
            enc_firing_weights: SIMD vector of rule weights.
            enc_weighted_consequences: SIMD vector of (w_i * c_i).
        """
        # 1 single SIMD multiplication evaluates ALL rules simultaneously!
        enc_firing_weights = enc_antecedent_1 * enc_antecedent_2
        
        # Plaintext scalar vector multiplication (zero depth penalty)
        enc_weighted_consequences = enc_firing_weights * consequences_plaintext
        
        return enc_firing_weights, enc_weighted_consequences
