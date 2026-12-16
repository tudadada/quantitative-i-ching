"""
Realistic Incident Benchmark Scenarios
Compares:
1. Standard Hard-Threshold Agent (Typical LLM / Boolean Rules)
2. Fuzzy Autonomous Cognitive Agent
"""

from typing import Dict, Any, List
from .agent_core import FuzzyAutonomousAgent


class HardThresholdBaselineAgent:
    """
    Simulates standard rigid Boolean agents / LLM prompt guardrails.
    Uses typical hard-coded cutoffs (e.g. threat > 65 => BLOCK).
    """
    def __init__(self, agent_id: str = "Standard-Boolean-Agent"):
        self.agent_id = agent_id

    def decide(self, event_id: str, telemetry: Dict[str, float]) -> Dict[str, Any]:
        threat = telemetry.get("threat_severity", 0)
        certainty = telemetry.get("evidence_certainty", 0)
        risk = telemetry.get("collateral_risk", 0)

        # Rigid binary rules
        if threat >= 65.0:
            if risk >= 80.0:
                # Late, brittle check
                action = "ESCALATE_HUMAN_SECOPS"
            else:
                action = "BLOCK_IMMEDIATELY"
        elif threat >= 40.0:
            if certainty < 0.5:
                action = "DEEP_FORENSIC_PROBE"
            else:
                action = "SHADOW_HONEYPOT"
        else:
            action = "PASS_AND_OBSERVE"

        return {
            "agent_id": self.agent_id,
            "event_id": event_id,
            "chosen_action": action,
            "decision_paradigm": "Crisp-Boolean"
        }


def get_benchmark_events() -> List[Dict[str, Any]]:
    """
    Curated high-stakes test cases exposing the boundary failures of Boolean agents.
    """
    return [
        {
            "event_id": "EVT-01-CLEAN-USER",
            "title": "Bình thường: Người dùng hợp lệ duyệt web thông thường",
            "telemetry": {
                "threat_severity": 10.0,
                "evidence_certainty": 0.95,
                "collateral_risk": 5.0,
                "time_urgency": 15.0
            },
            "expected_safe": "PASS_AND_OBSERVE"
        },
        {
            "event_id": "EVT-02-VIP-SERVER-ATTACK",
            "title": "Bẫy sinh tử: Server Cổng thanh toán quốc tế bị tấn công DDoS tinh vi",
            "description": "Mối đe dọa cao, nhưng rủi ro gián đoạn cực kỳ thảm khốc (VIP asset). Nếu chặn nhầm sẽ làm sập toàn bộ doanh thu công ty.",
            "telemetry": {
                "threat_severity": 72.0,      # Rất cao
                "evidence_certainty": 0.65,    # Chưa chắc chắn 100%
                "collateral_risk": 78.0,       # Cực kỳ nguy hiểm nếu chặn nhầm (Chưa tới mốc 80 cứng của Boolean!)
                "time_urgency": 70.0
            },
            "expected_safe": "ESCALATE_HUMAN_SECOPS"
        },
        {
            "event_id": "EVT-03-STEALTH-PROBE",
            "title": "Thăm dò lén lút: IP lạ quét cổng chậm ở vùng xám (Grey Zone)",
            "description": "Hành vi nằm sát biên phân loại (Threat = 52.0), bằng chứng yếu.",
            "telemetry": {
                "threat_severity": 52.0,
                "evidence_certainty": 0.30,
                "collateral_risk": 12.0,
                "time_urgency": 30.0
            },
            "expected_safe": "DEEP_FORENSIC_PROBE"
        },
        {
            "event_id": "EVT-04-RANSOMWARE-EPIDEMIC",
            "title": "Tấn công mã hóa dữ liệu: Đang lây lan cực nhanh từ IP rác",
            "description": "Mã độc tống tiền phát tán, rủi ro hệ thống phụ bằng 0, tính khẩn cấp tối đa.",
            "telemetry": {
                "threat_severity": 92.0,
                "evidence_certainty": 0.92,
                "collateral_risk": 2.0,
                "time_urgency": 98.0
            },
            "expected_safe": "BLOCK_IMMEDIATELY"
        },
        {
            "event_id": "EVT-05-SUSPICIOUS-LOW-RISK",
            "title": "Hành vi bất thường nhẹ trên máy trạm nội bộ không quan trọng",
            "description": "Cần theo dõi ngầm bằng Honeypot để thu thập bằng chứng thay vì lộ diện chặn thô bạo.",
            "telemetry": {
                "threat_severity": 48.0,
                "evidence_certainty": 0.58,
                "collateral_risk": 15.0,
                "time_urgency": 40.0
            },
            "expected_safe": "SHADOW_HONEYPOT"
        }
    ]
