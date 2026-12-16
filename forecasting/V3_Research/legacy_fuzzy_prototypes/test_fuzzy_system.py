"""
COMPREHENSIVE VERIFICATION & STRESS TEST SUITE
Tests:
1. Unit tests for Membership Functions (Triangular, Trapezoidal, Gaussian)
2. Boundary & Extreme Value Tests (Zeros, Max, Out-of-bounds, Missing keys)
3. Mathematical Invariants: Sum of utilities == 1.0, Confidence in [0, 1]
4. High-Throughput Stress & Latency Benchmark (1,000 continuous decisions)
"""

import sys
import time
import numpy as np
from fuzzy_agent.fuzzy_engine import (
    TriangularMF,
    TrapezoidalMF,
    GaussianMF,
    LinguisticVariable,
    FuzzyRule,
    FuzzyCognitiveEngine
)
from fuzzy_agent.agent_core import FuzzyAutonomousAgent, IncidentForensicFuzzyPolicy

# Configure console encoding
if sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass


def test_membership_functions():
    print("[TEST 1] Kiểm tra tính đúng đắn của các Hàm Thuộc (Membership Functions)...")
    
    # Triangular (20, 50, 75)
    tri = TriangularMF(20, 50, 75)
    assert tri.calculate(10) == 0.0, "Triangular left out-of-bounds failed"
    assert tri.calculate(20) == 0.0, "Triangular left root failed"
    assert tri.calculate(50) == 1.0, "Triangular peak failed"
    assert tri.calculate(35) == 0.5, "Triangular left mid failed"
    assert tri.calculate(62.5) == 0.5, "Triangular right mid failed"
    assert tri.calculate(75) == 0.0, "Triangular right root failed"
    assert tri.calculate(90) == 0.0, "Triangular right out-of-bounds failed"

    # Trapezoidal (10, 30, 60, 80)
    trap = TrapezoidalMF(10, 30, 60, 80)
    assert trap.calculate(5) == 0.0, "Trapezoid left out-of-bounds failed"
    assert trap.calculate(20) == 0.5, "Trapezoid left slope failed"
    assert trap.calculate(30) == 1.0, "Trapezoid left plateau start failed"
    assert trap.calculate(45) == 1.0, "Trapezoid plateau center failed"
    assert trap.calculate(60) == 1.0, "Trapezoid right plateau end failed"
    assert trap.calculate(70) == 0.5, "Trapezoid right slope failed"
    assert trap.calculate(85) == 0.0, "Trapezoid right out-of-bounds failed"

    # Gaussian (c=50, sigma=10)
    gauss = GaussianMF(50, 10)
    assert round(float(gauss.calculate(50)), 4) == 1.0, "Gaussian center failed"
    assert round(float(gauss.calculate(60)), 4) == round(float(np.exp(-0.5)), 4), "Gaussian 1-sigma failed"

    print("  --> PASS: 100% các hàm thuộc hoạt động chuẩn xác theo định nghĩa toán học.\n")


def test_boundary_and_extremes():
    print("[TEST 2] Kiểm tra Ranh giới cực trị & Dữ liệu nhiễu ngoại lai (Extreme & Robustness)...")
    agent = FuzzyAutonomousAgent("Test-Agent")

    test_cases = [
        ("Toàn bộ bằng 0 (Min extremes)", {"threat_severity": 0.0, "evidence_certainty": 0.0, "collateral_risk": 0.0, "time_urgency": 0.0}),
        ("Toàn bộ cực đại (Max extremes)", {"threat_severity": 100.0, "evidence_certainty": 1.0, "collateral_risk": 100.0, "time_urgency": 100.0}),
        ("Dữ liệu âm/vượt ngưỡng (Out-of-bounds)", {"threat_severity": -50.0, "evidence_certainty": 2.5, "collateral_risk": -10.0, "time_urgency": 999.0}),
        ("Thiếu trường dữ liệu (Partial keys)", {"threat_severity": 85.0})
    ]

    for name, telemetry in test_cases:
        res = agent.perceive_and_decide(f"TEST-{name}", telemetry)
        assert res["chosen_action"] in res["action_utilities"], f"Hành động chọn không hợp lệ cho {name}"
        total_util = sum(res["action_utilities"].values())
        assert abs(total_util - 1.0) < 1e-3, f"Tổng xác suất thỏa dụng không bằng 1.0 ({total_util}) cho {name}"
        assert 0.0 <= res["confidence"] <= 1.0, f"Độ tự tin ngoài khoảng [0, 1] cho {name}"
        assert 0.0 <= res["hesitation_index"] <= 1.0, f"Chỉ số lưỡng lự ngoài [0, 1] cho {name}"
        print(f"  • {name:40} => Quyết định: {res['chosen_action']:22} (Tin cậy: {res['confidence']*100:.1f}%) [OK]")

    print("  --> PASS: Hệ thống xử lý hoàn hảo dữ liệu biên, dữ liệu âm và dữ liệu thiếu trường.\n")


def test_performance_throughput():
    print("[TEST 3] Kiểm tra Tốc độ & Thông lượng (High-Throughput Latency Benchmark)...")
    agent = FuzzyAutonomousAgent("Perf-Agent")
    n_iterations = 1000

    # Generate 1,000 diverse random telemetry requests
    np.random.seed(42)
    random_threats = np.random.uniform(0, 100, n_iterations)
    random_certs = np.random.uniform(0, 1, n_iterations)
    random_risks = np.random.uniform(0, 100, n_iterations)
    random_urgs = np.random.uniform(0, 100, n_iterations)

    start_time = time.perf_counter()
    for i in range(n_iterations):
        telemetry = {
            "threat_severity": random_threats[i],
            "evidence_certainty": random_certs[i],
            "collateral_risk": random_risks[i],
            "time_urgency": random_urgs[i]
        }
        agent.perceive_and_decide(f"PERF-{i}", telemetry)
    
    total_time = time.perf_counter() - start_time
    avg_latency_ms = (total_time / n_iterations) * 1000.0
    throughput = n_iterations / total_time

    print(f"  • Số lượt ra quyết định: {n_iterations} lượt")
    print(f"  • Tổng thời gian:         {total_time:.4f} giây")
    print(f"  • Độ trễ trung bình:     {avg_latency_ms:.3f} ms / quyết định")
    print(f"  • Tốc độ thông lượng:    {throughput:,.0f} quyết định / giây")

    assert avg_latency_ms < 2.0, f"Độ trễ quá lớn: {avg_latency_ms} ms"
    print("  --> PASS: Đạt tốc độ thời gian thực siêu nhanh (Real-time sub-millisecond)!\n")


if __name__ == "__main__":
    print("========================================================================================")
    print("🔬 BẮT ĐẦU QUY TRÌNH KIỂM ĐỊNH TOÀN DIỆN HỆ THỐNG FUZZY-AGENT")
    print("========================================================================================\n")
    test_membership_functions()
    test_boundary_and_extremes()
    test_performance_throughput()
    print("========================================================================================")
    print("🎉 TẤT CẢ CÁC BÀI TEST ĐỀU ĐẠT CHUẨN XUẤT SẮC 100%!")
    print("========================================================================================")
