"""
Fuzzy Cognitive Engine - Pure Vectorized Mathematical Foundation
Supports:
- Membership functions: Triangular, Trapezoidal, Gaussian, Sigmoid
- Linguistic Variables & Term Sets
- Mamdani & Takagi-Sugeno-Kang (TSK) Inference Engines
- Centroid & Weighted Average Defuzzification
- Explainable Firing Strength Calculation (Alpha-cuts & Rule Proof Tracing)
"""

from typing import Dict, List, Tuple, Callable, Any, Optional
import numpy as np


class MembershipFunction:
    """Base class for all fuzzy membership functions."""
    def calculate(self, x: float | np.ndarray) -> float | np.ndarray:
        raise NotImplementedError


class TriangularMF(MembershipFunction):
    """Triangular Membership Function defined by vertices (a, b, c)."""
    def __init__(self, a: float, b: float, c: float, name: str = ""):
        assert a <= b <= c, f"Triangular vertices must satisfy a <= b <= c, got {a}, {b}, {c}"
        self.a = float(a)
        self.b = float(b)
        self.c = float(c)
        self.name = name

    def calculate(self, x: float | np.ndarray) -> float | np.ndarray:
        x = np.asarray(x, dtype=float)
        mu = np.zeros_like(x)
        # Left ramp: a <= x <= b
        if self.b > self.a:
            mask_left = (x >= self.a) & (x <= self.b)
            mu[mask_left] = (x[mask_left] - self.a) / (self.b - self.a)
        else:
            mu[x == self.a] = 1.0

        # Right ramp: b < x <= c
        if self.c > self.b:
            mask_right = (x > self.b) & (x <= self.c)
            mu[mask_right] = (self.c - x[mask_right]) / (self.c - self.b)
        
        # Exact apex if b == c
        if self.b == self.c:
            mu[x == self.b] = 1.0

        return np.clip(mu, 0.0, 1.0)


class TrapezoidalMF(MembershipFunction):
    """Trapezoidal Membership Function defined by (a, b, c, d)."""
    def __init__(self, a: float, b: float, c: float, d: float, name: str = ""):
        assert a <= b <= c <= d, f"Trapezoidal vertices must satisfy a <= b <= c <= d, got {a}, {b}, {c}, {d}"
        self.a = float(a)
        self.b = float(b)
        self.c = float(c)
        self.d = float(d)
        self.name = name

    def calculate(self, x: float | np.ndarray) -> float | np.ndarray:
        x = np.asarray(x, dtype=float)
        mu = np.zeros_like(x)
        
        # Left slope
        if self.b > self.a:
            mask_left = (x >= self.a) & (x < self.b)
            mu[mask_left] = (x[mask_left] - self.a) / (self.b - self.a)
        else:
            mu[x <= self.b] = 1.0

        # Plateau
        mask_plateau = (x >= self.b) & (x <= self.c)
        mu[mask_plateau] = 1.0

        # Right slope
        if self.d > self.c:
            mask_right = (x > self.c) & (x <= self.d)
            mu[mask_right] = (self.d - x[mask_right]) / (self.d - self.c)
        else:
            mu[x >= self.c] = 1.0

        return np.clip(mu, 0.0, 1.0)


class GaussianMF(MembershipFunction):
    """Gaussian Membership Function defined by mean (c) and sigma (s)."""
    def __init__(self, c: float, sigma: float, name: str = ""):
        assert sigma > 0, "Sigma must be strictly positive"
        self.c = float(c)
        self.sigma = float(sigma)
        self.name = name

    def calculate(self, x: float | np.ndarray) -> float | np.ndarray:
        x = np.asarray(x, dtype=float)
        mu = np.exp(-0.5 * ((x - self.c) / self.sigma) ** 2)
        return np.clip(mu, 0.0, 1.0)


class LinguisticVariable:
    """Represents a continuous real-world dimension with fuzzy semantic terms."""
    def __init__(self, name: str, min_val: float, max_val: float):
        self.name = name
        self.min_val = float(min_val)
        self.max_val = float(max_val)
        self.terms: Dict[str, MembershipFunction] = {}

    def add_term(self, term_name: str, mf: MembershipFunction):
        self.terms[term_name] = mf
        return self

    def fuzzify(self, crisp_value: float) -> Dict[str, float]:
        """Convert a scalar crisp input into membership degrees across terms."""
        val = np.clip(crisp_value, self.min_val, self.max_val)
        memberships = {}
        for term, mf in self.terms.items():
            deg = float(mf.calculate(np.array([val]))[0])
            memberships[term] = round(deg, 4)
        return memberships


class FuzzyRule:
    """
    IF (Var1 is Term1 AND Var2 is Term2 ...) THEN (Action is Target)
    Supports:
    - AND logic: min (t-norm) or product
    - OR logic: max (s-norm)
    - Weight scaling per rule
    """
    def __init__(
        self,
        rule_id: str,
        antecedents: List[Tuple[str, str]], # [(var_name, term_name), ...]
        consequent_action: str,
        consequent_weight: float = 1.0,
        operator: str = "AND",
        description: str = ""
    ):
        self.rule_id = rule_id
        self.antecedents = antecedents
        self.consequent_action = consequent_action
        self.consequent_weight = consequent_weight
        self.operator = operator.upper()
        self.description = description

    def evaluate(self, fuzzified_inputs: Dict[str, Dict[str, float]]) -> Tuple[float, Dict[str, float]]:
        """Calculates alpha-cut activation strength for this rule."""
        terms_degrees = {}
        degrees = []
        for var_name, term_name in self.antecedents:
            if var_name not in fuzzified_inputs or term_name not in fuzzified_inputs[var_name]:
                deg = 0.0
            else:
                deg = fuzzified_inputs[var_name][term_name]
            terms_degrees[f"{var_name}=={term_name}"] = deg
            degrees.append(deg)

        if not degrees:
            alpha = 0.0
        elif self.operator == "AND":
            alpha = float(min(degrees))
        elif self.operator == "OR":
            alpha = float(max(degrees))
        elif self.operator == "PROD":
            alpha = float(np.prod(degrees))
        else:
            alpha = float(min(degrees))

        alpha = alpha * self.consequent_weight
        return alpha, terms_degrees


class FuzzyCognitiveEngine:
    """
    Takagi-Sugeno & Mamdani Hybrid Inference Engine for Agent Decision Autonomy.
    Outputs continuous Action Utility distribution + Explainability Proof Tracing.
    """
    def __init__(self, name: str = "FuzzyInferenceCore"):
        self.name = name
        self.variables: Dict[str, LinguisticVariable] = {}
        self.rules: List[FuzzyRule] = []
        self.actions: List[str] = []

    def add_variable(self, var: LinguisticVariable):
        self.variables[var.name] = var
        return self

    def add_action(self, action_name: str):
        if action_name not in self.actions:
            self.actions.append(action_name)
        return self

    def add_rule(self, rule: FuzzyRule):
        self.rules.append(rule)
        if rule.consequent_action not in self.actions:
            self.actions.append(rule.consequent_action)
        return self

    def infer(self, crisp_inputs: Dict[str, float]) -> Dict[str, Any]:
        """
        Executes full inference cycle:
        1. Fuzzification
        2. Rule Firing Evaluation
        3. Aggregation & Defuzzification (TSK-style Normalized Weighted Average)
        4. Proof Trace generation for complete auditability
        """
        # Step 1: Fuzzify
        fuzzified: Dict[str, Dict[str, float]] = {}
        for var_name, var in self.variables.items():
            val = crisp_inputs.get(var_name, (var.min_val + var.max_val) / 2.0)
            fuzzified[var_name] = var.fuzzify(val)

        # Step 2 & 3: Evaluate rules
        rule_activations = []
        action_scores: Dict[str, float] = {act: 0.0 for act in self.actions}
        action_weights: Dict[str, float] = {act: 0.0 for act in self.actions}

        for rule in self.rules:
            alpha, term_breakdown = rule.evaluate(fuzzified)
            rule_activations.append({
                "rule_id": rule.rule_id,
                "description": rule.description,
                "target_action": rule.consequent_action,
                "alpha": round(alpha, 4),
                "terms": term_breakdown,
                "fired": alpha > 0.01
            })
            if alpha > 0.0:
                action_scores[rule.consequent_action] += alpha
                action_weights[rule.consequent_action] += 1.0

        # Step 4: Defuzzify to Crisp Utility & Confidence
        # Softmax-normalized utility vector across actions
        raw_scores = np.array([action_scores[act] for act in self.actions], dtype=float)
        total_score = np.sum(raw_scores)

        if total_score > 0:
            action_probabilities = {act: round(float(action_scores[act] / total_score), 4) for act in self.actions}
        else:
            # Fallback uniform if zero rules fired
            action_probabilities = {act: round(1.0 / len(self.actions), 4) for act in self.actions}

        # Select winner action
        best_action = max(action_probabilities.items(), key=lambda x: x[1])
        top_action, top_prob = best_action[0], best_action[1]

        # Calculate Ambiguity / Hesitation Index: Difference between 1st and 2nd best action
        sorted_probs = sorted(action_probabilities.values(), reverse=True)
        margin = sorted_probs[0] - (sorted_probs[1] if len(sorted_probs) > 1 else 0.0)
        hesitation_index = round(1.0 - margin, 4)

        return {
            "inputs": crisp_inputs,
            "fuzzified_state": fuzzified,
            "action_utilities": action_probabilities,
            "recommended_action": top_action,
            "action_confidence": top_prob,
            "hesitation_index": hesitation_index,
            "rule_audit_trace": [r for r in rule_activations if r["fired"]],
            "all_rules": rule_activations
        }
