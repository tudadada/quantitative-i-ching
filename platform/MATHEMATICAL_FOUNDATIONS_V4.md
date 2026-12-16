# Mathematical Foundations of Differentiable Hierarchical Fuzzy Hypercube (V4 / V4.5)

This document formalizes the mathematical structure, stability guarantees, polarity-preserving reparameterization, and complexity bounds of the Fuzzy Hypercube architecture (`engine_v4.py` and `engine_v45_diff.py`).

---

## 1. Asymmetric Centered Membership & Smooth Extreme Pressure

For an active channel $i \in \{1, \dots, d\}$ ($1 \le d \le 6$) with observation $x_i \in \mathbb{R}$, decision center $c_i \in \mathbb{R}$, lower/upper scales $\ell_i, u_i > 0$, and steepness $s_i > 0$:

$$\phi_i(x_i) = \begin{cases} \dfrac{x_i - c_i}{\ell_i}, & x_i < c_i \\ \dfrac{x_i - c_i}{u_i}, & x_i \ge c_i \end{cases}, \qquad \mu_i(x_i) = \sigma\big(s_i \phi_i(x_i)\big) = \frac{1}{1 + e^{-s_i \phi_i(x_i)}} \in (0, 1).$$

Here $x_i = c_i$ uniquely corresponds to the transition point $\mu_i(c_i) = \frac{1}{2}$.

To ensure $C^\infty$ differentiability everywhere (eliminating the cusp of $| \mu_i - 0.5 |$ at $\mu_i = 0.5$), V4.5 defines **smooth extreme pressure** $p_i(\mu_i)$ with exponent $\gamma \ge 2$ and smoothing $\varepsilon = 10^{-4}$:

$$p_i(\mu_i) = \begin{cases} \mu_i^\gamma, & \text{OneSidedHigh} \\ (1 - \mu_i)^\gamma, & \text{OneSidedLow} \\ \big(4(\mu_i - \tfrac{1}{2})^2 + \varepsilon\big)^{\gamma/2} - \varepsilon^{\gamma/2}, & \text{Symmetric} \end{cases}$$

---

## 2. Dynamic Level–Velocity Fusion & Directed Lagged Coupling

Given causal EMA velocity $\dot{x}_i$, bounded normalized rate $\tilde{r}_i = \tanh\big(\frac{|\dot{x}_i|}{r_{\max,i}}\big) \cdot \rho_i \in [0, 1)$ (where $\rho_i = \exp(-\text{stale}_i / \tau_i)$ is observation recency), and extreme/rate weights $w_{\text{ext},i}, w_{\text{rate},i} \in (0, 1)$, the raw activation via the probabilistic T-conorm (noisy-OR) is:

$$\delta^{\text{raw}}_i = 1 - \big(1 - w_{\text{ext},i} p_i(\mu_i)\big)\big(1 - w_{\text{rate},i} \tilde{r}_i\big) \in [0, 1).$$

For directed causal propagation across axes, let $W \in [0, 1]^{6 \times 6}$ be row-stochastic ($\sum_j W_{ij} = 1$, zeroed on inactive axes). Rather than symmetric contemporaneous correlation $| \text{corr}(X_i, X_j) |$, V4.5 initializes $W$ from **directed lagged Granger-style predictability**:

$$g_{j \to i} = \max_{1 \le \tau \le L} \big| \text{corr}_{\text{partial}}\big(X_i(t), X_j(t-\tau) \mid X_i(t-\tau)\big) \big|,$$

and propagates stress via the convex relaxation $\delta = (1 - \lambda)\delta^{\text{raw}} + \lambda W \delta^{\text{raw}}$ ($\lambda \in [0, 0.35]$).

---

## 3. Theorem 1 — Global Boundedness & Lipschitz Stability

**Theorem 1.** *Let $\theta = \{c_i, \ell_i, u_i, s_i, w_{\text{ext},i}, w_{\text{rate},i}, W\}$ satisfy $\ell_i, u_i \ge \epsilon_{\min} > 0$, $s_i \le s_{\max}$, and $w_{\text{ext},i}, w_{\text{rate},i} \in (0, 1)$. Then for all inputs $(x, \dot{x}) \in \mathbb{R}^d \times \mathbb{R}^d$:*
1. *Every coordinate of the state encoding $\Phi(x, \dot{x}) \in [0, 1]^{16}$ and `system_risk` $R(x, \dot{x}) \in [0, 1]$ is globally bounded.*
2. *The membership map is globally Lipschitz with constant $L_{\mu,i} \le \frac{s_i}{4 \min(\ell_i, u_i)}$, and $\lim_{|x_i - c_i| \to \infty} |\partial \mu_i / \partial x_i| = 0$ exponentially.*
3. *The coupled activation $\delta(x, \dot{x})$ is globally Lipschitz in $x$ with constant bounded by:*
   $$L_{\delta} \le \max_i \frac{\gamma s_i w_{\text{ext},i}}{4 \min(\ell_i, u_i)} \cdot (1 + \varepsilon)^{\frac{\gamma-2}{2}}.$$

*Proof sketch.* $\phi_i$ is continuous and piecewise linear with slopes $1/\ell_i$ and $1/u_i$, hence $L_{\phi,i} = \max(1/\ell_i, 1/u_i)$. Since $\sigma'(z) = \sigma(z)(1-\sigma(z)) \in (0, \tfrac{1}{4}]$, chain rule gives $L_{\mu,i} \le s_i L_{\phi,i}/4$. Similarly $|p_i'(\mu)| \le \gamma (1+\varepsilon)^{(\gamma-2)/2}$ on $[0, 1]$, and $|\partial \delta^{\text{raw}}_i / \partial p_i| = w_{\text{ext},i}(1 - w_{\text{rate},i} \tilde{r}_i) \le w_{\text{ext},i}$. Finally, since $(1-\lambda)I + \lambda W$ is row-stochastic, its $\ell_\infty$ operator norm is exact $1$, preserving the bound. $\square$

**Implication:** Under heavy-tailed shocks ($x_i \to \pm\infty$), raw linear models and unclipped features diverge, whereas V4/V4.5 saturates smoothly with zero gradient explosion.

---

## 4. Theorem 2 — Polarity-Preserving Constrained Reparameterization

To train $\theta$ end-to-end without violating domain-expert polarity priors, define unconstrained optimization variables $(\tilde{c}_i, \alpha_i, \beta_i, \eta_i, \xi_i, \zeta_i, A_{ij})$ via:

$$c_i = c_{0,i} + \Delta_c \tanh(\tilde{c}_i), \quad s_i = s_{\min} + \text{softplus}(\alpha_i), \quad \ell_i = \ell_{\min} + \text{softplus}(\beta_i), \quad u_i = u_{\min} + \text{softplus}(\eta_i),$$
$$w_{\text{ext},i} = \sigma(\xi_i), \quad w_{\text{rate},i} = \sigma(\zeta_i), \quad W_{ij} = \frac{\exp(A_{ij})}{\sum_{k \in \text{active}} \exp(A_{ik})}.$$

**Theorem 2 (Monotonicity & Polarity Invariance).** *For any unconstrained parameter vector in $\mathbb{R}^P$:*
1. *If axis $i$ is `OneSidedHigh`, then $\frac{\partial \delta^{\text{raw}}_i}{\partial x_i} > 0$ for all $x_i \in \mathbb{R}$.*
2. *If axis $i$ is `OneSidedLow`, then $\frac{\partial \delta^{\text{raw}}_i}{\partial x_i} < 0$ for all $x_i \in \mathbb{R}$.*
3. *If axis $i$ is `Symmetric`, then $\delta^{\text{raw}}_i$ is strictly decreasing for $x_i < c_i$, attains its unique minimum at $x_i = c_i$, and is strictly increasing for $x_i > c_i$.*

*Proof.* By positivity of $\text{softplus}$ and $\sigma$, $s_i > 0, \ell_i > 0, u_i > 0, w_{\text{ext},i} \in (0,1)$. Thus $\frac{\partial \mu_i}{\partial x_i} > 0$ everywhere. For `OneSidedHigh`, $p_i'(\mu_i) = \gamma \mu_i^{\gamma-1} > 0$; for `OneSidedLow`, $p_i'(\mu_i) = -\gamma(1-\mu_i)^{\gamma-1} < 0$; for `Symmetric`, $\text{sign}(p_i'(\mu_i)) = \text{sign}(\mu_i - \frac{1}{2}) = \text{sign}(x_i - c_i)$. Since $1 - w_{\text{rate},i}\tilde{r}_i > 0$, polarity signs are invariant throughout gradient training. $\square$

---

## 5. Theorem 3 — Finite-Sample Rademacher Generalization Bound

Consider a supervised linear/logistic head $f(x, \dot{x}) = \langle \beta, \Phi(x, \dot{x}) \rangle + b$ with $\|\beta\|_2 \le B$ over the $D$-dimensional dense encoding $\Phi(x, \dot{x}) \in [0, 1]^D$ ($D = 16(K+1)$ for $K$ subsystems).

**Theorem 3.** *For any sample $S = \{(x^{(t)}, \dot{x}^{(t)})\}_{t=1}^n$ (or stationary $\beta$-mixing blocks of effective sample size $n_{\text{eff}}$), the empirical Rademacher complexity of $\mathcal{F}_B = \{f : \|\beta\|_2 \le B\}$ satisfies:*

$$\hat{\mathfrak{R}}_n(\mathcal{F}_B) \le \frac{B \sqrt{D}}{\sqrt{n}}, \qquad \text{and with probability } \ge 1-\delta, \quad \mathcal{L}_{\text{true}}(f) - \hat{\mathcal{L}}_n(f) \le \frac{2 B \sqrt{D}}{\sqrt{n}} + \sqrt{\frac{\ln(1/\delta)}{2n}}$$

*for any $1$-Lipschitz loss (e.g., logistic log-loss).* Crucially, the bound **does not depend on $\max_t \|x^{(t)}\|_2$**, whereas unbounded linear or tree-split models suffer sample variance amplification under heavy-tailed macro/sensor shocks.
