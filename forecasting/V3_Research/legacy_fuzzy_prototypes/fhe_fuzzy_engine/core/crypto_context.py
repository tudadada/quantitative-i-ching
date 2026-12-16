"""
Cryptographic Context Management for FHE-Fuzzy Engine
Manages Client Secret Context and Server Public Context.
"""

import tenseal as ts
from ..config import FHEFuzzyConfig, FHENNConfig

class FHEContextFactory:
    """
    Factory to generate client-side private contexts and server-side public evaluation contexts.
    """

    @staticmethod
    def create_fuzzy_client_context(cfg: FHEFuzzyConfig = FHEFuzzyConfig()):
        """
        Creates client context with full secret key for encryption & decryption.
        """
        ctx = ts.context(
            ts.SCHEME_TYPE.CKKS,
            poly_modulus_degree=cfg.poly_modulus_degree,
            coeff_mod_bit_sizes=list(cfg.coeff_mod_bit_sizes)
        )
        ctx.generate_galois_keys()
        ctx.generate_relin_keys()
        ctx.global_scale = cfg.global_scale
        ctx.auto_relin = True
        ctx.auto_rescale = True
        ctx.auto_mod_switch = True
        return ctx

    @staticmethod
    def extract_server_public_context(client_ctx) -> bytes:
        """
        Serializes context WITHOUT the secret key for untrusted cloud evaluation.
        """
        return client_ctx.serialize(
            save_public_key=True,
            save_secret_key=False,
            save_galois_keys=True,
            save_relin_keys=True
        )

    @staticmethod
    def load_server_public_context(serialized_ctx: bytes):
        """
        Loads the server-side evaluation context (contains no secret key).
        """
        return ts.context_from(serialized_ctx)

    @staticmethod
    def create_nn_client_context(cfg: FHENNConfig = FHENNConfig()):
        """
        Creates heavy client context required for deep polynomial neural networks.
        """
        ctx = ts.context(
            ts.SCHEME_TYPE.CKKS,
            poly_modulus_degree=cfg.poly_modulus_degree,
            coeff_mod_bit_sizes=list(cfg.coeff_mod_bit_sizes)
        )
        ctx.generate_galois_keys()
        ctx.generate_relin_keys()
        ctx.global_scale = cfg.global_scale
        ctx.auto_relin = True
        ctx.auto_rescale = True
        ctx.auto_mod_switch = True
        return ctx
