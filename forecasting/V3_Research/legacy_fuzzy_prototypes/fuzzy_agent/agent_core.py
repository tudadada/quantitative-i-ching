"""
Fuzzy-Agent Autonomous Cognitive Agent Architecture
Implements:
- Continuous Perception & Sensor Fuzzification
- Explainable Fuzzy Policy Decision Core
- Action Dispatcher & Execution Sandbox
- Safety Certificate & Audit Logger
"""

import time
import json
from typing import Dict, Any, List, Optional
from .fuzzy_engine import (
    FuzzyCognitiveEngine,
    LinguisticVariable,
    TrapezoidalMF,
    TriangularMF,
    GaussianMF,
    FuzzyRule
)


class IncidentForensicFuzzyPolicy:
    """
    Builds the expert cognitive fuzzy policy for high-stakes Security/Operations Agent.
    Coordinates between Threat, Evidence Certainty, Collateral Risk, and Urgency.
    """
    @staticmethod
    def build_engine() -> FuzzyCognitiveEngine:
        engine = FuzzyCognitiveEngine("SecOps_FuzzyCognitiveEngine")

        # Dimension 1: Threat Severity (0 - 100)
        threat = LinguisticVariable("threat_severity", 0.0, 100.0)
        threat.add_term("benign", TrapezoidalMF(0, 0, 15, 30))
        threat.add_term("suspicious", TriangularMF(20, 50, 75))
        threat.add_term("malicious", TrapezoidalMF(65, 80, 100, 100))
        engine.add_variable(threat)

        # Dimension 2: Evidence Certainty (0.0 - 1.0)
        # Represents how confident the model/heuristics are in the telemetry
        certainty = LinguisticVariable("evidence_certainty", 0.0, 1.0)
        certainty.add_term("low", TrapezoidalMF(0.0, 0.0, 0.25, 0.45))
        certainty.add_term("moderate", TriangularMF(0.35, 0.60, 0.80))
        certainty.add_term("conclusive", TrapezoidalMF(0.75, 0.88, 1.0, 1.0))
        engine.add_variable(certainty)

        # Dimension 3: Collateral Risk (0 - 100)
        # Risk of blocking a legitimate high-value VIP customer or mission-critical service
        risk = LinguisticVariable("collateral_risk", 0.0, 100.0)
        risk.add_term("trivial", TrapezoidalMF(0, 0, 15, 30))
        risk.add_term("moderate", TriangularMF(25, 50, 75))
        risk.add_term("catastrophic", TrapezoidalMF(65, 85, 100, 100))
        engine.add_variable(risk)

        # Dimension 4: Time Urgency (0 - 100)
        urgency = LinguisticVariable("time_urgency", 0.0, 100.0)
        urgency.add_term("routine", TrapezoidalMF(0, 0, 25, 45))
        urgency.add_term("elevated", TriangularMF(35, 60, 80))
        urgency.add_term("immediate", TrapezoidalMF(70, 85, 100, 100))
        engine.add_variable(urgency)

        # Actions in the Agent's Action Space
        engine.add_action("PASS_AND_OBSERVE")
        engine.add_action("SHADOW_HONEYPOT")
        engine.add_action("DEEP_FORENSIC_PROBE")
        engine.add_action("ESCALATE_HUMAN_SECOPS")
        engine.add_action("BLOCK_IMMEDIATELY")

        # --- Cognitive Fuzzy Rules ---

        # Rule 1: Clear attack, high proof, low collateral risk -> INSTANT BLOCK
        engine.add_rule(FuzzyRule(
            rule_id="R1_DEFINITIVE_KILL",
            antecedents=[("threat_severity", "malicious"), ("evidence_certainty", "conclusive"), ("collateral_risk", "trivial")],
            consequent_action="BLOCK_IMMEDIATELY",
            consequent_weight=1.5,
            description="Definitive severe attack with zero collateral damage risk -> Instant hard block"
        ))

        # Rule 2: Extreme urgency, malicious, but low collateral -> BLOCK IMMEDIATELY
        engine.add_rule(FuzzyRule(
            rule_id="R2_EMERGENCY_CONTAIN",
            antecedents=[("threat_severity", "malicious"), ("time_urgency", "immediate"), ("collateral_risk", "trivial")],
            consequent_action="BLOCK_IMMEDIATELY",
            consequent_weight=1.2,
            description="Active fast-spreading threat with safe target -> Immediate containment"
        ))

        # Rule 3: High threat, but CATASTROPHIC collateral risk -> ESCALATE (Don't brick production!)
        engine.add_rule(FuzzyRule(
            rule_id="R3_HIGH_STAKES_ESCALATION",
            antecedents=[("threat_severity", "malicious"), ("collateral_risk", "catastrophic")],
            consequent_action="ESCALATE_HUMAN_SECOPS",
            consequent_weight=1.8,
            description="Critical asset at risk of false positive -> Must escalate to human engineer"
        ))

        # Rule 4: Suspicious threat with moderate certainty -> SHADOW HONEYPOT (Deception & Observation)
        engine.add_rule(FuzzyRule(
            rule_id="R4_DECEPTIVE_SHADOW",
            antecedents=[("threat_severity", "suspicious"), ("evidence_certainty", "moderate"), ("collateral_risk", "trivial")],
            consequent_action="SHADOW_HONEYPOT",
            consequent_weight=1.3,
            description="Ambiguous anomaly with safe bounds -> Route to honeypot silently"
        ))

        # Rule 5: Low evidence certainty on suspicious behavior -> DEEP FORENSIC PROBE
        engine.add_rule(FuzzyRule(
            rule_id="R5_INVESTIGATIVE_DEEP_DIVE",
            antecedents=[("threat_severity", "suspicious"), ("evidence_certainty", "low")],
            consequent_action="DEEP_FORENSIC_PROBE",
            consequent_weight=1.4,
            description="Weak evidence on potential threat -> Deploy forensic tool to gather more telemetry"
        ))

        # Rule 6: Moderate collateral risk with moderate certainty -> ESCALATE
        engine.add_rule(FuzzyRule(
            rule_id="R6_MODERATE_COLLATERAL_ESCALATE",
            antecedents=[("threat_severity", "malicious"), ("collateral_risk", "moderate"), ("evidence_certainty", "moderate")],
            consequent_action="ESCALATE_HUMAN_SECOPS",
            consequent_weight=1.2,
            description="Attack suspected on semi-critical VIP IP -> Human verification required"
        ))

        # Rule 7: Benign activity regardless of urgency -> PASS AND OBSERVE
        engine.add_rule(FuzzyRule(
            rule_id="R7_BENIGN_TRAFFIC",
            antecedents=[("threat_severity", "benign"), ("collateral_risk", "trivial")],
            consequent_action="PASS_AND_OBSERVE",
            consequent_weight=1.5,
            description="Normal operational traffic -> Allow smooth passage"
        ))

        # Rule 8: Low threat with high collateral risk -> PASS AND OBSERVE
        engine.add_rule(FuzzyRule(
            rule_id="R8_SAFE_PASS",
            antecedents=[("threat_severity", "benign"), ("collateral_risk", "catastrophic")],
            consequent_action="PASS_AND_OBSERVE",
            consequent_weight=2.0,
            description="High value server running normal activity -> Strictly do not touch"
        ))

        return engine


class FuzzyAutonomousAgent:
    """
    An Autonomous Cognitive Agent equipped with a Continuous Fuzzy Inference Core.
    Guarantees mathematically explainable, auditable, and resilient decision making.
    """
    def __init__(self, agent_id: str = "SecOps-Fuzzy-Sentinel"):
        self.agent_id = agent_id
        self.engine = IncidentForensicFuzzyPolicy.build_engine()
        self.decision_history: List[Dict[str, Any]] = []

    def perceive_and_decide(
        self,
        event_id: str,
        telemetry: Dict[str, float],
        context_notes: str = ""
    ) -> Dict[str, Any]:
        """
        Perception -> Fuzzy Inference -> Dynamic Action Selection & Explanation Certificate
        """
        start_time = time.perf_counter()
        
        # Execute continuous fuzzy reasoning
        inference_result = self.engine.infer(telemetry)
        
        latency_ms = round((time.perf_counter() - start_time) * 1000, 3)

        decision_packet = {
            "agent_id": self.agent_id,
            "event_id": event_id,
            "context_notes": context_notes,
            "timestamp": time.time(),
            "latency_ms": latency_ms,
            "telemetry_inputs": telemetry,
            "fuzzy_state": inference_result["fuzzified_state"],
            "action_utilities": inference_result["action_utilities"],
            "chosen_action": inference_result["recommended_action"],
            "confidence": inference_result["action_confidence"],
            "hesitation_index": inference_result["hesitation_index"],
            "active_rules_trace": inference_result["rule_audit_trace"]
        }

        self.decision_history.append(decision_packet)
        return decision_packet

    def explain_decision(self, decision_packet: Dict[str, Any]) -> str:
        """Renders an intuitive, natural language explanation of the decision."""
        action = decision_packet["chosen_action"]
        conf = decision_packet["confidence"] * 100
        hesitation = decision_packet["hesitation_index"]
        rules = decision_packet["active_rules_trace"]

        lines = [
            f"=== [FUZZY-AGENT DECISION REPORT: {decision_packet['event_id']}] ===",
            f"🎯 CHOSEN ACTION: {action} (Confidence: {conf:.1f}%)",
            f"⚖️ Hesitation/Ambiguity Index: {hesitation:.3f} (Lower = clearer separation)",
            f"⏱️ Inference Latency: {decision_packet['latency_ms']} ms",
            "📋 ACTIVE COGNITIVE RULES FIRED:"
        ]

        for r in rules:
            lines.append(f"   ▶ [{r['rule_id']}] Alpha-Cut: {r['alpha']:.3f} | {r['description']}")
            term_details = ", ".join([f"{k}: {v:.2f}" for k, v in r["terms"].items()])
            lines.append(f"     └─ Terms: {term_details}")

        lines.append("📊 ACTION UTILITY DISTRIBUTION:")
        for act, score in decision_packet["action_utilities"].items():
            bar = "█" * int(score * 30)
            prefix = "--> " if act == action else "    "
            lines.append(f"{prefix}{act:22} | {bar:<30} ({score*100:.1f}%)")

        return "\n".join(lines)
