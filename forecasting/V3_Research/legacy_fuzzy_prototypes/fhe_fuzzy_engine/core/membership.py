"""
Homomorphic Membership Functions for FHE-Fuzzy Engine
Leverages Partition of Unity to achieve zero-multiplication fuzzification.
"""

from typing import Tuple, List

class HomomorphicMembership:
    """
    Homomorphic Membership Functions under CKKS Scheme.
    """

    @staticmethod
    def partition_of_unity_linear(enc_val, enc_one) -> Tuple[any, any]:
        """
        Standard 2-term linear partition of unity:
        mu_Low(x)  = 1 - x
        mu_High(x) = x

        Multiplicative Depth Cost: 0 (Pure plaintext/ciphertext subtraction).
        Preserves complete noise budget.
        """
        low = enc_one - enc_val
        high = enc_val
        return low, high

    @staticmethod
    def simd_partition_of_unity(enc_vector, enc_ones_vector) -> Tuple[any, any]:
        """
        SIMD Vectorized Partition of Unity for N variables in parallel:
        low_vector  = 1.0 - input_vector
        high_vector = input_vector
        """
        low_vector = enc_ones_vector - enc_vector
        high_vector = enc_vector
        return low_vector, high_vector
