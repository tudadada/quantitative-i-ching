"""
Telemedicine Clinical Triage Model (NEWS2/Sepsis-3-inspired fuzzy clinical decision-support prototype)
Revised based on peer review for physiological rigor and denominator edge-case safety.
"""

from typing import List, Dict, Any, Tuple
from ..core.rule import ClinicalRuleDefinition
from ..config import VITALS_RANGES

class TelemedicineTriageModel:
    """
    Expert Medical Rule Base for Acute Risk Triage.
    Evaluates 8 continuous physiological indicators into an actionable triage score.
    """

    def __init__(self):
        self.rules: List[ClinicalRuleDefinition] = [
            # Sepsis & Shock Patterns
            ClinicalRuleDefinition(
                rule_id="R01",
                name="Septic Shock Risk (SBP Low & Temp High)",
                antecedent_vars=("sbp", "temp"),
                antecedent_terms=("low", "high"),
                consequence=0.98,
                clinical_rationale="Profound hypotension with hyperthermia signifies acute septic shock."
            ),
            ClinicalRuleDefinition(
                rule_id="R02",
                name="Severe Hypoxemic Distress (SpO2 Low & Resp High)",
                antecedent_vars=("spo2", "resp"),
                antecedent_terms=("low", "high"),
                consequence=0.95,
                clinical_rationale="Desaturation accompanied by tachypnea indicates impending respiratory failure."
            ),
            ClinicalRuleDefinition(
                rule_id="R03",
                name="Tachycardic Hypotension (HR High & SBP Low)",
                antecedent_vars=("hr", "sbp"),
                antecedent_terms=("high", "low"),
                consequence=0.92,
                clinical_rationale="Compensatory tachycardia in systemic vasodilation or hypovolemia."
            ),
            ClinicalRuleDefinition(
                rule_id="R04",
                name="Severe Systemic Inflammatory Response (WBC High & Temp High)",
                antecedent_vars=("wbc", "temp"),
                antecedent_terms=("high", "high"),
                consequence=0.88,
                clinical_rationale="Leukocytosis with fever reflects intense systemic inflammatory cascade."
            ),
            ClinicalRuleDefinition(
                rule_id="R05",
                name="Geriatric Hypertensive Crisis (SBP High & Age High)",
                antecedent_vars=("sbp", "age"),
                antecedent_terms=("high", "high"),
                consequence=0.85,
                clinical_rationale="Severe systolic elevation in elderly poses high stroke/aortic risk."
            ),
            ClinicalRuleDefinition(
                rule_id="R06",
                name="Hyperglycemic Stress Response (Glucose High & HR High)",
                antecedent_vars=("glucose", "hr"),
                antecedent_terms=("high", "high"),
                consequence=0.78,
                clinical_rationale="Stress hyperglycemia with autonomic tachycardia during acute infection."
            ),
            ClinicalRuleDefinition(
                rule_id="R07",
                name="Moderate Geriatric Infection (Age High & Temp High)",
                antecedent_vars=("age", "temp"),
                antecedent_terms=("high", "high"),
                consequence=0.72,
                clinical_rationale="Fever in vulnerable elderly population requires close clinical observation."
            ),
            ClinicalRuleDefinition(
                rule_id="R08",
                name="Moderate Respiratory Irritation (Resp High & Temp High)",
                antecedent_vars=("resp", "temp"),
                antecedent_terms=("high", "high"),
                consequence=0.68,
                clinical_rationale="Tachypnea with pyrexia suggesting pulmonary consolidation/pneumonia."
            ),
            ClinicalRuleDefinition(
                rule_id="R09",
                name="Mild Tachycardic Stress (HR High & SBP High)",
                antecedent_vars=("hr", "sbp"),
                antecedent_terms=("high", "high"),
                consequence=0.55,
                clinical_rationale="Combined hypertension and tachycardia indicating sympathetic surge."
            ),
            ClinicalRuleDefinition(
                rule_id="R10",
                name="Mild Metabolic Elevation (Glucose High & Age Low)",
                antecedent_vars=("glucose", "age"),
                antecedent_terms=("high", "low"),
                consequence=0.35,
                clinical_rationale="Isolated hyperglycemia in young cohort without hemodynamic collapse."
            ),
            # Corrected baseline rules for physiological validity
            ClinicalRuleDefinition(
                rule_id="R11",
                name="Stable Hemodynamic Baseline (HR Low/Normal & Temp Low/Normal)",
                antecedent_vars=("hr", "temp"),
                antecedent_terms=("low", "low"),
                consequence=0.10,
                clinical_rationale="Resting normothermic and normocardic vital status."
            ),
            ClinicalRuleDefinition(
                rule_id="R12",
                name="Optimal Cardiopulmonary Equilibrium (SBP Low/Normal & SpO2 High)",
                antecedent_vars=("sbp", "spo2"),
                antecedent_terms=("low", "high"),
                consequence=0.05,
                clinical_rationale="Stable resting blood pressure and well-saturated blood oxygenation."
            ),
        ]

    def get_consequences_vector(self) -> List[float]:
        return [r.consequence for r in self.rules]

    @staticmethod
    def normalize_vitals(raw_vitals: Dict[str, float]) -> Dict[str, float]:
        """
        Clamps and normalizes physiological readings into [0.0, 1.0].
        """
        norm = {}
        for var, val in raw_vitals.items():
            if var in VITALS_RANGES:
                vmin = VITALS_RANGES[var]["min"]
                vmax = VITALS_RANGES[var]["max"]
                clamped = max(vmin, min(vmax, float(val)))
                norm[var] = (clamped - vmin) / (vmax - vmin)
            else:
                norm[var] = max(0.0, min(1.0, float(val)))
        return norm

    def prepare_simd_antecedents(self, norm_vitals: Dict[str, float]) -> Tuple[List[float], List[float]]:
        ante_1 = []
        ante_2 = []
        for r in self.rules:
            var1, var2 = r.antecedent_vars
            term1, term2 = r.antecedent_terms

            val1 = norm_vitals.get(var1, 0.5)
            val2 = norm_vitals.get(var2, 0.5)

            mu_1 = val1 if term1 == "high" else (1.0 - val1)
            mu_2 = val2 if term2 == "high" else (1.0 - val2)

            ante_1.append(mu_1)
            ante_2.append(mu_2)

        return ante_1, ante_2

    def evaluate_plaintext_ground_truth(self, raw_or_norm_vitals: Dict[str, float], is_normalized: bool = False) -> Dict[str, Any]:
        """
        Plaintext reference implementation with epsilon singular denominator protection.
        """
        norm = raw_or_norm_vitals if is_normalized else self.normalize_vitals(raw_or_norm_vitals)
        ante_1, ante_2 = self.prepare_simd_antecedents(norm)
        consequences = self.get_consequences_vector()

        weights = [a1 * a2 for a1, a2 in zip(ante_1, ante_2)]
        total_w = sum(weights)

        # Handling singular denominator as required by peer review
        if total_w <= 1e-6:
            return {
                "score": None,
                "status": "INDETERMINATE / INSUFFICIENT_DATA",
                "triage_level": "UNKNOWN",
                "color": "GRAY",
                "total_weight": total_w
            }

        weighted_sum = sum(w * c for w, c in zip(weights, consequences))
        score = weighted_sum / total_w

        if score >= 0.75:
            triage_level = "CRITICAL / ICU ADMISSION REQUIRED"
            color = "RED"
        elif score >= 0.50:
            triage_level = "HIGH RISK / URGENT INTERVENTION"
            color = "ORANGE"
        elif score >= 0.30:
            triage_level = "MODERATE / MONITOR CLOSELY"
            color = "YELLOW"
        else:
            triage_level = "STABLE / NORMAL"
            color = "GREEN"

        return {
            "score": score,
            "status": "VALID",
            "triage_level": triage_level,
            "color": color,
            "weights": weights,
            "total_weight": total_w,
            "weighted_sum": weighted_sum
        }
