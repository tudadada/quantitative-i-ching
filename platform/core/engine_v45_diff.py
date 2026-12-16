"""Differentiable & Directed-Causal Hierarchical Fuzzy Hypercube v4.5.

Implements:
- Directed lagged Granger-style coupling estimation (`compute_directed_lag_coupling`)
- Smooth C^inf reparameterization guaranteeing Theorem 2 (Monotonicity & Polarity Preservation)
- Exact analytic backpropagation through asymmetric membership, smooth pressure, T-conorm,
  row-softmax directed coupling, and dense 16-dim subsystem/macro state readout
- MAP prior regularization toward initial domain bounds (prevents small-sample overfitting)
- Explicit Theorem 1 Lipschitz upper-bound computation (`lipschitz_bound`)
"""

from typing import Dict, List, Optional, Sequence, Tuple
import numpy as np

from .engine_v3 import PolarityMode
from .engine_v4 import AxisConfigV4, CalibrationMode

_EPS_SMOOTH = 1e-4
_GAMMA = 2.2


def _sigmoid(z: np.ndarray) -> np.ndarray:
    zc = np.clip(z, -35.0, 35.0)
    return 1.0 / (1.0 + np.exp(-zc))


def _softplus(z: np.ndarray) -> np.ndarray:
    return np.log1p(np.exp(-np.abs(z))) + np.maximum(z, 0.0)


def _inv_softplus(y: np.ndarray, floor: float = 1e-4) -> np.ndarray:
    ym = np.maximum(y, floor)
    return np.where(ym > 20.0, ym, np.log(np.expm1(ym)))


def _inv_sigmoid(p: np.ndarray, eps: float = 1e-4) -> np.ndarray:
    pc = np.clip(p, eps, 1.0 - eps)
    return np.log(pc / (1.0 - pc))


def compute_directed_lag_coupling(X: np.ndarray, max_lag: int = 4) -> np.ndarray:
    """Estimates directed causal coupling matrix C[i, j] = strength of j -> i controlling for i's own lag."""
    X_arr = np.asarray(X, dtype=float)
    n, d = X_arr.shape
    C = np.zeros((d, d), dtype=float)
    if n < max_lag + 12:
        return C
    valid = np.all(np.isfinite(X_arr), axis=1)
    Xv = X_arr[valid]
    nv = len(Xv)
    if nv < max_lag + 12:
        return C

    for i in range(d):
        yi = Xv[max_lag:, i]
        yi_std = float(np.std(yi))
        if yi_std < 1e-9:
            continue
        for j in range(d):
            if i == j:
                continue
            best_score = 0.0
            for lag in range(1, max_lag + 1):
                xi_lag = Xv[max_lag - lag : nv - lag, i]
                xj_lag = Xv[max_lag - lag : nv - lag, j]
                # Residualize yi and xj_lag on xi_lag (partial lagged correlation j -> i)
                Z = np.column_stack([np.ones(len(xi_lag)), (xi_lag - xi_lag.mean()) / max(float(xi_lag.std()), 1e-9)])
                coef_y, _, _, _ = np.linalg.lstsq(Z, yi, rcond=None)
                res_y = yi - Z @ coef_y
                coef_x, _, _, _ = np.linalg.lstsq(Z, xj_lag, rcond=None)
                res_x = xj_lag - Z @ coef_x
                denom = float(np.std(res_y) * np.std(res_x))
                if denom > 1e-9:
                    r_part = abs(float(np.mean((res_y - res_y.mean()) * (res_x - res_x.mean())) / denom))
                    if r_part > best_score:
                        best_score = r_part
            C[i, j] = float(np.clip(best_score, 0.0, 1.0))
    return C


class DifferentiableBlockV45:
    """Differentiable 1..6-axis fuzzy hypercube block with exact analytic gradients."""

    def __init__(
        self,
        configs: Sequence[AxisConfigV4],
        max_center_shift_scale: float = 0.75,
        coupling_blend: float = 0.18,
    ):
        self.d = len(configs)
        assert 1 <= self.d <= 6
        self.configs = list(configs)
        self.coupling_blend = float(coupling_blend)

        self.c0 = np.array([c.center for c in self.configs], dtype=float)
        self.s_lo0 = np.maximum(np.array([c.scale_low for c in self.configs], dtype=float), 1e-4)
        self.s_hi0 = np.maximum(np.array([c.scale_high for c in self.configs], dtype=float), 1e-4)
        self.delta_c = max_center_shift_scale * 0.5 * (self.s_lo0 + self.s_hi0)
        self.max_rate = np.maximum(np.array([c.max_rate for c in self.configs], dtype=float), 1e-6)
        self.pol_codes = np.array(
            [0 if c.polarity == PolarityMode.OneSidedLow else (2 if c.polarity == PolarityMode.OneSidedHigh else 1) for c in self.configs],
            dtype=int,
        )
        self.fixed_center = np.array([c.calibration_mode == CalibrationMode.FixedPhysical for c in self.configs], dtype=bool)

        self.s_min = 0.5
        self.scale_min = 1e-3

        # Unconstrained differentiable parameters + prior anchor
        self.c_raw = np.zeros(self.d, dtype=float)
        self.alpha = _inv_softplus(np.array([max(c.steepness - self.s_min, 0.5) for c in self.configs], dtype=float))
        self.beta = _inv_softplus(np.maximum(self.s_lo0 - self.scale_min, 1e-3))
        self.eta = _inv_softplus(np.maximum(self.s_hi0 - self.scale_min, 1e-3))
        self.xi = _inv_sigmoid(np.array([c.weight_extreme for c in self.configs], dtype=float))
        self.zeta = _inv_sigmoid(np.array([c.weight_rate for c in self.configs], dtype=float))
        # Directed coupling logits A[d, d] (diagonal initialized higher to retain self-signal)
        self.A = np.full((self.d, self.d), -1.5, dtype=float)
        np.fill_diagonal(self.A, 1.5)

        self.save_prior()

    def save_prior(self) -> None:
        self.prior = {
            "c_raw": self.c_raw.copy(),
            "alpha": self.alpha.copy(),
            "beta": self.beta.copy(),
            "eta": self.eta.copy(),
            "xi": self.xi.copy(),
            "zeta": self.zeta.copy(),
            "A": self.A.copy(),
        }

    def init_directed_coupling(self, X: np.ndarray, max_lag: int = 4) -> None:
        """Initializes coupling logits from causal directed Granger-lagged dependencies."""
        C = compute_directed_lag_coupling(X[:, : self.d], max_lag=max_lag)
        self.A = -1.8 + 2.5 * C
        np.fill_diagonal(self.A, 1.6)
        self.prior["A"] = self.A.copy()

    def decode_params(self) -> Dict[str, np.ndarray]:
        c = self.c0 + np.where(self.fixed_center, 0.0, self.delta_c * np.tanh(self.c_raw))
        s = self.s_min + _softplus(self.alpha)
        ell = self.scale_min + _softplus(self.beta)
        u = self.scale_min + _softplus(self.eta)
        w_ext = _sigmoid(self.xi)
        w_rate = _sigmoid(self.zeta)

        # Row-wise softmax for directed coupling W
        A_shift = self.A - np.max(self.A, axis=1, keepdims=True)
        expA = np.exp(A_shift)
        W = expA / np.sum(expA, axis=1, keepdims=True)
        return {"c": c, "s": s, "ell": ell, "u": u, "w_ext": w_ext, "w_rate": w_rate, "W": W}

    def lipschitz_bound(self) -> Dict[str, float]:
        """Exact Theorem 1 Lipschitz upper bounds on membership and delta."""
        p = self.decode_params()
        min_scale = np.minimum(p["ell"], p["u"])
        L_mu = float(np.max(p["s"] / (4.0 * min_scale)))
        L_delta = float(np.max((_GAMMA * p["s"] * p["w_ext"] / (4.0 * min_scale)) * ((1.0 + _EPS_SMOOTH) ** ((_GAMMA - 2.0) / 2.0))))
        return {"L_mu": L_mu, "L_delta": L_delta}

    def forward_with_cache(
        self,
        X: np.ndarray,
        dX: np.ndarray,
        recency: Optional[np.ndarray] = None,
    ) -> Tuple[np.ndarray, Dict[str, np.ndarray]]:
        """Vectorized forward pass returning compact (N, 2*d + 4) state matrix & backprop cache."""
        X_in = np.asarray(X[:, : self.d], dtype=float)
        dX_in = np.asarray(dX[:, : self.d], dtype=float)
        rec = np.ones_like(X_in) if recency is None else np.asarray(recency[:, : self.d], dtype=float)

        p = self.decode_params()
        c, s, ell, u, w_ext, w_rate, W = p["c"], p["s"], p["ell"], p["u"], p["w_ext"], p["w_rate"], p["W"]

        diff = X_in - c[None, :]
        neg_mask = diff < 0.0
        denom = np.where(neg_mask, ell[None, :], u[None, :])
        phi = diff / denom
        z = s[None, :] * phi
        mu = _sigmoid(z)

        # Smooth extreme pressure & analytic d_ext / d_mu
        ext_p = np.zeros_like(mu)
        dext_dmu = np.zeros_like(mu)
        e0 = _EPS_SMOOTH ** (_GAMMA / 2.0)
        for i in range(self.d):
            pol = self.pol_codes[i]
            mi = mu[:, i]
            if pol == 2:  # OneSidedHigh
                ext_p[:, i] = mi ** _GAMMA
                dext_dmu[:, i] = _GAMMA * (mi ** (_GAMMA - 1.0))
            elif pol == 0:  # OneSidedLow
                om = 1.0 - mi
                ext_p[:, i] = om ** _GAMMA
                dext_dmu[:, i] = -_GAMMA * (om ** (_GAMMA - 1.0))
            else:  # Symmetric (C^inf smooth!)
                q = 2.0 * (mi - 0.5)
                base = q * q + _EPS_SMOOTH
                ext_p[:, i] = (base ** (_GAMMA / 2.0)) - e0
                dext_dmu[:, i] = _GAMMA * (base ** (_GAMMA / 2.0 - 1.0)) * (2.0 * q)

        r_tilde = np.tanh(np.abs(dX_in) / self.max_rate[None, :]) * rec
        a = 1.0 - w_ext[None, :] * ext_p
        b = 1.0 - w_rate[None, :] * r_tilde
        delta_raw = 1.0 - a * b

        # Convex directed coupling relaxation: M = (1 - lam) I + lam W
        lam = self.coupling_blend
        M = (1.0 - lam) * np.eye(self.d) + lam * W
        delta = delta_raw @ M.T

        # Order-invariant aggregate scalars (smooth C^inf!)
        mean_d = np.mean(delta, axis=1)
        rms_d = np.sqrt(np.mean(delta * delta, axis=1) + 1e-8)
        # Smooth max via log-sum-exp (temperature tau=10)
        tau = 10.0
        d_max = np.max(delta, axis=1, keepdims=True)
        exp_d = np.exp(tau * (delta - d_max))
        sm_weights = exp_d / np.sum(exp_d, axis=1, keepdims=True)
        smax_d = np.sum(sm_weights * delta, axis=1)

        risk = 0.50 * mean_d + 0.25 * rms_d + 0.25 * smax_d
        elev = _sigmoid(6.0 * (delta - 0.35))
        tension = 0.60 * rms_d + 0.40 * np.mean(elev, axis=1)
        var_d = np.mean((delta - mean_d[:, None]) ** 2, axis=1)
        coherence = 1.0 - np.tanh(2.0 * np.sqrt(var_d + 1e-8))
        pol_bal = 1.0 - np.sqrt(np.mean((mu - 0.5) ** 2, axis=1) * 4.0 + 1e-8) * 0.5

        feats = np.column_stack([mu, delta, tension, coherence, pol_bal, risk])
        cache = {
            "X": X_in, "diff": diff, "neg_mask": neg_mask, "denom": denom, "phi": phi,
            "mu": mu, "ext_p": ext_p, "dext_dmu": dext_dmu, "r_tilde": r_tilde,
            "a": a, "b": b, "delta_raw": delta_raw, "M": M, "W": W,
            "delta": delta, "mean_d": mean_d, "rms_d": rms_d, "sm_weights": sm_weights,
            "smax_d": smax_d, "elev": elev, "var_d": var_d, "p": p,
        }
        return feats, cache

    def backward(self, dL_dfeat: np.ndarray, cache: Dict[str, np.ndarray]) -> Dict[str, np.ndarray]:
        """Exact closed-form analytic backpropagation through the entire block."""
        d = self.d
        d_mu = dL_dfeat[:, :d].copy()
        d_delta = dL_dfeat[:, d : 2 * d].copy()
        d_ten = dL_dfeat[:, 2 * d]
        d_coh = dL_dfeat[:, 2 * d + 1]
        d_pol = dL_dfeat[:, 2 * d + 2]
        d_risk = dL_dfeat[:, 2 * d + 3]

        mu = cache["mu"]
        delta = cache["delta"]
        mean_d = cache["mean_d"]
        rms_d = cache["rms_d"]
        sm_weights = cache["sm_weights"]
        smax_d = cache["smax_d"]
        elev = cache["elev"]
        var_d = cache["var_d"]

        # Backprop through 4 aggregate scalars -> d_delta and d_mu
        # 1) risk = 0.5*mean_d + 0.25*rms_d + 0.25*smax_d
        d_mean_d = 0.50 * d_risk
        d_rms_d = 0.25 * d_risk + 0.60 * d_ten
        d_smax_d = 0.25 * d_risk

        # mean_d
        d_delta += (d_mean_d / d)[:, None]
        # rms_d = sqrt(mean(delta^2) + 1e-8)
        d_delta += (d_rms_d / (d * rms_d))[:, None] * delta
        # smax_d = sum(sm_weights * delta) -> gradient wrt delta_k is sm_w_k * (1 + tau*(delta_k - smax_d))
        tau = 10.0
        d_delta += d_smax_d[:, None] * sm_weights * (1.0 + tau * (delta - smax_d[:, None]))
        # tension elev term: 0.40 * mean(elev)
        d_delta += (0.40 * d_ten / d)[:, None] * (6.0 * elev * (1.0 - elev))
        # coherence = 1 - tanh(2*std), std = sqrt(var_d + 1e-8)
        std_d = np.sqrt(var_d + 1e-8)
        sech2 = 1.0 - np.tanh(2.0 * std_d) ** 2
        d_std = d_coh * (-2.0 * sech2)
        d_delta += (d_std / (d * std_d))[:, None] * (delta - mean_d[:, None])

        # pol_bal = 1 - 0.5 * sqrt(mean((mu - 0.5)^2)*4 + 1e-8)
        pol_rad = np.sqrt(np.mean((mu - 0.5) ** 2, axis=1) * 4.0 + 1e-8)
        d_mu += (-2.0 * d_pol / (d * pol_rad))[:, None] * (mu - 0.5)

        # Backprop through directed coupling: delta = delta_raw @ M.T
        M = cache["M"]
        W = cache["W"]
        delta_raw = cache["delta_raw"]
        lam = self.coupling_blend

        d_delta_raw = d_delta @ M
        d_W = lam * (d_delta.T @ delta_raw)  # (d, d)
        # Softmax Jacobian per row i of A: d_A[i] = W[i] * (d_W[i] - sum(W[i] * d_W[i]))
        dot_W = np.sum(W * d_W, axis=1, keepdims=True)
        g_A = W * (d_W - dot_W)

        # Backprop through T-conorm: delta_raw = 1 - a * b
        a, b = cache["a"], cache["b"]
        ext_p, r_tilde = cache["ext_p"], cache["r_tilde"]
        p = cache["p"]

        d_a = -d_delta_raw * b
        d_b = -d_delta_raw * a
        g_w_ext = np.sum(d_a * (-ext_p), axis=0)
        g_w_rate = np.sum(d_b * (-r_tilde), axis=0)
        d_ext_p = d_a * (-p["w_ext"][None, :])

        d_mu += d_ext_p * cache["dext_dmu"]
        d_z = d_mu * mu * (1.0 - mu)

        g_s = np.sum(d_z * cache["phi"], axis=0)
        d_phi = d_z * p["s"][None, :]

        neg = cache["neg_mask"]
        denom = cache["denom"]
        d_diff = d_phi / denom
        g_c = -np.sum(d_diff, axis=0)
        g_ell = np.sum(np.where(neg, -d_phi * cache["phi"] / denom, 0.0), axis=0)
        g_u = np.sum(np.where(~neg, -d_phi * cache["phi"] / denom, 0.0), axis=0)

        # Chain rule through constrained reparameterization
        g_c_raw = np.where(self.fixed_center, 0.0, g_c * self.delta_c * (1.0 - np.tanh(self.c_raw) ** 2))
        g_alpha = g_s * _sigmoid(self.alpha)
        g_beta = g_ell * _sigmoid(self.beta)
        g_eta = g_u * _sigmoid(self.eta)
        g_xi = g_w_ext * p["w_ext"] * (1.0 - p["w_ext"])
        g_zeta = g_w_rate * p["w_rate"] * (1.0 - p["w_rate"])

        return {
            "c_raw": g_c_raw, "alpha": g_alpha, "beta": g_beta, "eta": g_eta,
            "xi": g_xi, "zeta": g_zeta, "A": g_A,
        }


class HierarchicalDiffNetworkV45:
    """End-to-End Differentiable Multi-Cluster Hypercube V4.5 with Analytic Adam Training."""

    def __init__(
        self,
        subsystem_configs: Sequence[Sequence[AxisConfigV4]],
        prior_reg: float = 0.02,
        head_l2: float = 0.05,
        coupling_blend: float = 0.18,
    ):
        self.blocks = [DifferentiableBlockV45(cfgs, coupling_blend=coupling_blend) for cfgs in subsystem_configs]
        self.split_sizes = [b.d for b in self.blocks]
        self.n_sub = len(self.blocks)
        self.prior_reg = float(prior_reg)
        self.head_l2 = float(head_l2)

        # Total dense feature dim across blocks: sum(2*d_k + 4) + 4 global macro summaries
        self.feat_dim = sum(2 * b.d + 4 for b in self.blocks) + 4
        self.w_head = np.zeros(self.feat_dim, dtype=float)
        self.b_head = 0.0
        self.feat_mean = np.zeros(self.feat_dim, dtype=float)
        self.feat_std = np.ones(self.feat_dim, dtype=float)

    def _split_inputs(self, X: np.ndarray, dX: np.ndarray, rec: Optional[np.ndarray]) -> Tuple[List[np.ndarray], List[np.ndarray], List[Optional[np.ndarray]]]:
        Xs, dXs, recs = [], [], []
        off = 0
        for sz in self.split_sizes:
            Xs.append(X[:, off : off + sz])
            dXs.append(dX[:, off : off + sz])
            recs.append(None if rec is None else rec[:, off : off + sz])
            off += sz
        return Xs, dXs, recs

    def encode_with_cache(
        self, X: np.ndarray, dX: np.ndarray, rec: Optional[np.ndarray] = None
    ) -> Tuple[np.ndarray, List[Dict[str, np.ndarray]]]:
        Xs, dXs, recs = self._split_inputs(X, dX, rec)
        parts, caches = [], []
        sub_risks, sub_tens = [], []
        for blk, Xk, dXk, rk in zip(self.blocks, Xs, dXs, recs):
            fk, ck = blk.forward_with_cache(Xk, dXk, rk)
            parts.append(fk)
            caches.append(ck)
            sub_risks.append(fk[:, -1])
            sub_tens.append(fk[:, -4])

        R_mat = np.column_stack(sub_risks)
        T_mat = np.column_stack(sub_tens)
        mean_r = np.mean(R_mat, axis=1)
        tau = 10.0
        rm = np.max(R_mat, axis=1, keepdims=True)
        er = np.exp(tau * (R_mat - rm))
        sm_r = er / np.sum(er, axis=1, keepdims=True)
        smax_r = np.sum(sm_r * R_mat, axis=1)
        macro_risk = 0.35 * mean_r + 0.65 * smax_r
        macro_ten = np.mean(T_mat, axis=1)
        macro_peak = smax_r
        macro_disp = np.sqrt(np.mean((R_mat - mean_r[:, None]) ** 2, axis=1) + 1e-8)

        parts.append(np.column_stack([macro_risk, macro_ten, macro_peak, macro_disp]))
        caches.append({"R_mat": R_mat, "sm_r": sm_r, "mean_r": mean_r, "macro_disp": macro_disp})
        return np.hstack(parts), caches

    def encode(self, X: np.ndarray, dX: np.ndarray, rec: Optional[np.ndarray] = None) -> np.ndarray:
        F, _ = self.encode_with_cache(X, dX, rec)
        return F

    def loss_and_grads(
        self,
        X: np.ndarray,
        dX: np.ndarray,
        y: np.ndarray,
        rec: Optional[np.ndarray] = None,
        sample_weights: Optional[np.ndarray] = None,
    ) -> Tuple[float, Dict[str, object]]:
        F, caches = self.encode_with_cache(X, dX, rec)
        Fn = (F - self.feat_mean[None, :]) / self.feat_std[None, :]
        logits = Fn @ self.w_head + self.b_head
        probs = _sigmoid(logits)
        y_f = np.asarray(y, dtype=float)
        sw = np.ones(len(y_f), dtype=float) if sample_weights is None else np.asarray(sample_weights, dtype=float)
        sw = sw / max(float(sw.mean()), 1e-9)

        eps = 1e-7
        bce = -np.mean(sw * (y_f * np.log(probs + eps) + (1.0 - y_f) * np.log(1.0 - probs + eps)))
        reg_head = 0.5 * self.head_l2 * float(np.sum(self.w_head ** 2))
        reg_prior = 0.0
        for blk in self.blocks:
            for k, val in blk.prior.items():
                cur = getattr(blk, k)
                reg_prior += 0.5 * self.prior_reg * float(np.sum((cur - val) ** 2))
        loss = float(bce + reg_head + reg_prior)

        err = sw * (probs - y_f) / len(y_f)
        g_w_head = Fn.T @ err + self.head_l2 * self.w_head
        g_b_head = float(np.sum(err))
        dL_dF = (err[:, None] * self.w_head[None, :]) / self.feat_std[None, :]

        # Backprop macro 4 cols -> sub_risks & sub_tens
        macro_cache = caches[-1]
        dL_dmacro = dL_dF[:, -4:]
        d_m_risk = dL_dmacro[:, 0]
        d_m_ten = dL_dmacro[:, 1]
        d_m_peak = dL_dmacro[:, 2]
        d_m_disp = dL_dmacro[:, 3]

        R_mat = macro_cache["R_mat"]
        sm_r = macro_cache["sm_r"]
        mean_r = macro_cache["mean_r"]
        m_disp = macro_cache["macro_disp"]
        tau = 10.0

        d_Rmat = (0.35 * d_m_risk / self.n_sub)[:, None] * np.ones_like(R_mat)
        d_Rmat += (0.65 * d_m_risk + d_m_peak)[:, None] * sm_r * (1.0 + tau * (R_mat - np.sum(sm_r * R_mat, axis=1, keepdims=True)))
        d_Rmat += (d_m_disp / (self.n_sub * m_disp))[:, None] * (R_mat - mean_r[:, None])
        d_Tmat = (d_m_ten / self.n_sub)[:, None] * np.ones_like(R_mat)

        block_grads = []
        off = 0
        for k, blk in enumerate(self.blocks):
            fdim_k = 2 * blk.d + 4
            dL_dfk = dL_dF[:, off : off + fdim_k].copy()
            dL_dfk[:, -1] += d_Rmat[:, k]
            dL_dfk[:, -4] += d_Tmat[:, k]
            off += fdim_k
            gk = blk.backward(dL_dfk, caches[k])
            for pname, gval in gk.items():
                gk[pname] = gval + self.prior_reg * (getattr(blk, pname) - blk.prior[pname])
            block_grads.append(gk)

        return loss, {"w_head": g_w_head, "b_head": g_b_head, "blocks": block_grads}

    def fit(
        self,
        X: np.ndarray,
        dX: np.ndarray,
        y: np.ndarray,
        rec: Optional[np.ndarray] = None,
        epochs: int = 80,
        lr: float = 0.03,
        class_balanced: bool = True,
        init_directed_lag: bool = True,
    ) -> "HierarchicalDiffNetworkV45":
        X_arr = np.asarray(X, dtype=float)
        dX_arr = np.asarray(dX, dtype=float)
        y_arr = (np.asarray(y, dtype=float) > 0.5).astype(float)

        if init_directed_lag:
            Xs, _, _ = self._split_inputs(X_arr, dX_arr, rec)
            for blk, Xk in zip(self.blocks, Xs):
                blk.init_directed_coupling(Xk, max_lag=4)

        F0 = self.encode(X_arr, dX_arr, rec)
        self.feat_mean = F0.mean(axis=0)
        self.feat_std = np.maximum(F0.std(axis=0), 1e-5)

        sw = None
        if class_balanced:
            pos = max(float(y_arr.sum()), 1.0)
            neg = max(float(len(y_arr) - pos), 1.0)
            sw = np.where(y_arr > 0.5, 0.5 * len(y_arr) / pos, 0.5 * len(y_arr) / neg)

        # Adam state
        m_w = np.zeros_like(self.w_head); v_w = np.zeros_like(self.w_head)
        m_b = 0.0; v_b = 0.0
        m_blk = [{k: np.zeros_like(getattr(blk, k)) for k in blk.prior} for blk in self.blocks]
        v_blk = [{k: np.zeros_like(getattr(blk, k)) for k in blk.prior} for blk in self.blocks]

        b1, b2, eps = 0.9, 0.999, 1e-8
        for step in range(1, epochs + 1):
            _, grads = self.loss_and_grads(X_arr, dX_arr, y_arr, rec=rec, sample_weights=sw)
            # Cosine schedule for smooth convergence
            lr_t = lr * (0.15 + 0.85 * 0.5 * (1.0 + np.cos(np.pi * step / epochs)))

            gw = np.clip(grads["w_head"], -5.0, 5.0)
            gb = float(np.clip(grads["b_head"], -5.0, 5.0))
            m_w = b1 * m_w + (1 - b1) * gw
            v_w = b2 * v_w + (1 - b2) * (gw * gw)
            m_b = b1 * m_b + (1 - b1) * gb
            v_b = b2 * v_b + (1 - b2) * (gb * gb)
            self.w_head -= lr_t * (m_w / (1 - b1 ** step)) / (np.sqrt(v_w / (1 - b2 ** step)) + eps)
            self.b_head -= lr_t * (m_b / (1 - b1 ** step)) / (np.sqrt(v_b / (1 - b2 ** step)) + eps)

            # Warmup head first 10 steps before jointly adapting fuzzy boundary shapes
            if step > 10:
                for k, blk in enumerate(self.blocks):
                    gk = grads["blocks"][k]
                    for pname, gval in gk.items():
                        gc = np.clip(gval, -2.0, 2.0)
                        m_blk[k][pname] = b1 * m_blk[k][pname] + (1 - b1) * gc
                        v_blk[k][pname] = b2 * v_blk[k][pname] + (1 - b2) * (gc * gc)
                        mh = m_blk[k][pname] / (1 - b1 ** step)
                        vh = v_blk[k][pname] / (1 - b2 ** step)
                        cur = getattr(blk, pname)
                        setattr(blk, pname, cur - (0.5 * lr_t) * mh / (np.sqrt(vh) + eps))
        return self

    def predict_proba(self, X: np.ndarray, dX: np.ndarray, rec: Optional[np.ndarray] = None) -> np.ndarray:
        F = self.encode(X, dX, rec)
        Fn = (F - self.feat_mean[None, :]) / self.feat_std[None, :]
        return _sigmoid(Fn @ self.w_head + self.b_head)

    def global_lipschitz_summary(self) -> Dict[str, float]:
        bounds = [blk.lipschitz_bound() for blk in self.blocks]
        return {
            "max_L_mu": max(b["L_mu"] for b in bounds),
            "max_L_delta": max(b["L_delta"] for b in bounds),
        }
