"""
Cryptographic and Clinical Configuration for FHE-Fuzzy Cloud Engine
"""

from dataclasses import dataclass
from typing import List, Dict

@dataclass(frozen=True)
class FHEFuzzyConfig:
    """
    Optimized Parameters for Privacy-Preserving Fuzzy Inference System.
    Requires only Multiplicative Depth = 1.
    Strictly complies with 128-bit post-quantum security standard (SEAL / HomomorphicEncryption.org).
    N = 8192 with total 200 bits <= 218 bits max allowed at 128-bit security.
    """
    poly_modulus_degree: int = 8192
    coeff_mod_bit_sizes: tuple = (60, 40, 40, 60)
    scale_bit: int = 40
    global_scale: float = 2.0**40
    scheme: str = "CKKS"

@dataclass(frozen=True)
class FHENNConfig:
    """
    Baseline Parameters required for Polynomial Deep Neural Networks (CryptoNets / LoLa).
    Requires Multiplicative Depth = 4 to 6 for matrix multiplications + polynomial activations (x^2 or Chebyshev).
    N = 16384 with total 320 bits <= 438 bits max allowed at 128-bit security.
    """
    poly_modulus_degree: int = 16384
    coeff_mod_bit_sizes: tuple = (60, 40, 40, 40, 40, 40, 60)
    scale_bit: int = 40
    global_scale: float = 2.0**40
    scheme: str = "CKKS"

# Clinical Vitals Reference Ranges (NEWS2 / Sepsis-3 Telemedicine Standard)
VITALS_RANGES: Dict[str, Dict[str, float]] = {
    "hr": {"min": 40.0, "max": 160.0, "unit": "bpm", "desc": "Heart Rate"},
    "sbp": {"min": 70.0, "max": 190.0, "unit": "mmHg", "desc": "Systolic Blood Pressure"},
    "spo2": {"min": 80.0, "max": 100.0, "unit": "%", "desc": "Oxygen Saturation"},
    "temp": {"min": 35.0, "max": 41.0, "unit": "°C", "desc": "Body Temperature"},
    "resp": {"min": 10.0, "max": 40.0, "unit": "breaths/min", "desc": "Respiratory Rate"},
    "glucose": {"min": 50.0, "max": 300.0, "unit": "mg/dL", "desc": "Blood Glucose"},
    "age": {"min": 18.0, "max": 90.0, "unit": "years", "desc": "Patient Age"},
    "wbc": {"min": 2.0, "max": 25.0, "unit": "x10^9/L", "desc": "White Blood Cell Count"},
}
