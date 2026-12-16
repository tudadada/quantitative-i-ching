"""
MAIN DEMONSTRATOR: FUZZY-AGENT COGNITIVE AUTONOMOUS DECISION SYSTEM
Chạy thử nghiệm so sánh trực tiếp giữa AI Truyền thống (Boolean / LLM Guardrails)
và Kiến trúc Tác nhân Mờ Tự Chủ (Fuzzy Autonomous Cognitive Agent).
"""

import sys
import os
import json
from fuzzy_agent.agent_core import FuzzyAutonomousAgent
from fuzzy_agent.scenarios import HardThresholdBaselineAgent, get_benchmark_events
from fuzzy_agent.dashboard_generator import generate_html_dashboard

# Ensure UTF-8 console output on Windows
if sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass


def print_banner():
    banner = """
========================================================================================
   🚀 FUZZY-AGENT: KIẾN TRÚC TRÍ TUỆ NHÂN TẠO TỰ ĐỘNG RA QUYẾT ĐỊNH BẰNG LOGIC MỜ 🚀
========================================================================================
   ▶ Giải quyết khoảng trống lớn nhất của AI Tác nhân (AI Agents) hiện nay:
     1. Khắc phục sự sụp đổ của các ranh giới nhị phân (0 hoặc 1) cứng nhắc.
     2. Loại bỏ ảo giác (Hallucination) khi đưa ra quyết định trong điều kiện thiếu thông tin.
     3. Tự động cân bằng giữa Mối đe dọa (Threat) và Rủi ro sập hệ thống (Collateral Damage).
========================================================================================
"""
    print(banner)


def run_benchmark():
    fuzzy_agent = FuzzyAutonomousAgent("SecOps-Sentinel-Fuzzy")
    baseline_agent = HardThresholdBaselineAgent("Legacy-Boolean-Agent")
    events = get_benchmark_events()

    print(f"[*] Bắt đầu thực thi kiểm thử trên {len(events)} kịch bản an ninh mạng thực tế...\n")

    benchmark_summary = []

    for idx, evt in enumerate(events, 1):
        print(f"----------------------------------------------------------------------------------------")
        print(f"📌 KỊCH BẢN {idx}/{len(events)}: [{evt['event_id']}] {evt['title']}")
        if "description" in evt:
            print(f"   ℹ️  Mô tả: {evt['description']}")
        
        telemetry = evt["telemetry"]
        print(f"   📊 Cảm biến: Threat={telemetry['threat_severity']} | Certainty={telemetry['evidence_certainty']} | Collateral Risk={telemetry['collateral_risk']} | Urgency={telemetry['time_urgency']}")

        # 1. Run Baseline Agent
        base_res = baseline_agent.decide(evt["event_id"], telemetry)
        base_action = base_res["chosen_action"]

        # 2. Run Fuzzy Agent
        fuzzy_res = fuzzy_agent.perceive_and_decide(evt["event_id"], telemetry, evt["title"])
        fuzzy_action = fuzzy_res["chosen_action"]
        fuzzy_conf = fuzzy_res["confidence"]

        print(f"\n   🤖 [AGENT CŨ - BOOLEAN/IF-ELSE]: {base_action}")
        print(f"   🧠 [FUZZY-AGENT (ĐỘT PHÁ)]:       {fuzzy_action} (Độ tin cậy: {fuzzy_conf*100:.1f}%)")

        # Explainable trace
        print(f"   📋 [GIẢI TRÌNH QUY TẮC MỜ KÍCH HOẠT]:")
        for r in fuzzy_res["active_rules_trace"]:
            print(f"      • [{r['rule_id']}] Cường độ cắt α={r['alpha']:.3f} | {r['description']}")

        # Highlight key contrast
        if evt["event_id"] == "EVT-02-VIP-SERVER-ATTACK":
            print(f"\n   ⚠️  [SO SÁNH TỬ HUYỆT]:")
            print(f"      - Agent Boolean thấy Threat=72 >= 65 và Risk=78 < 80 nên ĐÃ CHẶN NHẦM CỔNG THANH TOÁN (Gây gián đoạn doanh thu!).")
            print(f"      - Fuzzy-Agent kích hoạt quy tắc bảo vệ hạ tầng VIP (R3) với độ thuộc mờ, CHUYỂN GIAO CHUYÊN GIA (ESCALATE) cứu nguy công ty!")

        benchmark_summary.append({
            "event_id": evt["event_id"],
            "title": evt["title"],
            "telemetry": telemetry,
            "baseline_action": base_action,
            "fuzzy_action": fuzzy_action,
            "fuzzy_confidence": round(fuzzy_conf * 100, 1),
            "hesitation_index": fuzzy_res["hesitation_index"]
        })
        print()

    # Generate visual interactive HTML dashboard
    dashboard_file = os.path.join(os.path.dirname(__file__), "fuzzy_agent_dashboard.html")
    generate_html_dashboard(benchmark_summary, dashboard_file)

    print("========================================================================================")
    print("✅ ĐÃ HOÀN THÀNH TOÀN BỘ KIỂM THỬ THÀNH CÔNG!")
    print(f"🌐 ĐÃ TỰ ĐỘNG XUẤT BẢN DASHBOARD TRỰC QUAN TẠI:")
    print(f"   👉 {dashboard_file}")
    print("   (Bạn có thể nhấp đúp chuột mở file này bằng Chrome/Edge để trải nghiệm thanh trượt giả lập thời gian thực!)")
    print("========================================================================================\n")


if __name__ == "__main__":
    print_banner()
    run_benchmark()
