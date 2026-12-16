"""
CLI Entry Point for FHE-Fuzzy Cloud Engine
"""

import argparse
import sys
import json
from fhe_fuzzy_engine.benchmark.runner import BenchmarkRunner
from fhe_fuzzy_engine.models.telemedicine_triage import TelemedicineTriageModel
from fhe_fuzzy_engine.client.iot_client import MedicalIoTClient
from fhe_fuzzy_engine.core.crypto_context import FHEContextFactory
from fhe_fuzzy_engine.core.engine import CloudFuzzyEngine

# Configure UTF-8 for Windows console
if sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

PRESET_CASES = {
    "septic_shock": {
        "desc": "Severe Acute Septic Shock in Elderly Patient",
        "vitals": {"hr": 138.0, "sbp": 78.0, "spo2": 87.0, "temp": 39.6, "resp": 34.0, "glucose": 190.0, "age": 71.0, "wbc": 21.0}
    },
    "respiratory_failure": {
        "desc": "Acute Hypoxemic Respiratory Distress (Pneumonia/ARDS)",
        "vitals": {"hr": 115.0, "sbp": 130.0, "spo2": 82.0, "temp": 38.8, "resp": 36.0, "glucose": 120.0, "age": 55.0, "wbc": 14.0}
    },
    "hypertensive_crisis": {
        "desc": "Severe Hypertensive Emergency with Autonomic Stress",
        "vitals": {"hr": 110.0, "sbp": 188.0, "spo2": 96.0, "temp": 36.8, "resp": 18.0, "glucose": 140.0, "age": 75.0, "wbc": 7.5}
    },
    "normal_healthy": {
        "desc": "Healthy Normal Adult (Routine Home Monitoring)",
        "vitals": {"hr": 68.0, "sbp": 115.0, "spo2": 99.0, "temp": 36.6, "resp": 14.0, "glucose": 88.0, "age": 28.0, "wbc": 5.8}
    }
}

def run_case_simulation(case_name: str):
    if case_name not in PRESET_CASES:
        print(f"Unknown preset case '{case_name}'. Available: {list(PRESET_CASES.keys())}")
        return

    case = PRESET_CASES[case_name]
    print("=" * 80)
    print(f" TELEMEDICINE FHE-FUZZY SIMULATION: {case['desc']}")
    print("=" * 80)

    model = TelemedicineTriageModel()
    iot_client = MedicalIoTClient(model)
    server_ctx = FHEContextFactory.load_server_public_context(iot_client.get_public_context_bytes())
    cloud_engine = CloudFuzzyEngine(server_ctx, model)

    print("\n[1] Patient Raw Physiological Telemetry (Edge Sensor):")
    for k, v in case["vitals"].items():
        print(f"    - {k.upper():8s}: {v}")

    # Edge IoT Encrypts
    enc_packet = iot_client.prepare_and_encrypt_telemetry(case["vitals"])
    print(f"\n[2] Edge IoT Encryption Completed:")
    print(f"    - Serialized Ciphertext Size: {enc_packet['payload_kb']:.2f} KB")
    print(f"    - Edge Processing Latency:    {enc_packet['encryption_latency_ms']:.2f} ms")

    # Cloud Evaluates
    cloud_res = cloud_engine.evaluate_encrypted_telemetry_simd(
        enc_packet["enc_ante_1"],
        enc_packet["enc_ante_2"]
    )
    print(f"\n[3] Untrusted Cloud Inference Completed (Zero Secret Knowledge):")
    print(f"    - Cloud Inference Latency:   {cloud_res['server_latency_ms']:.2f} ms")

    # Doctor / Client Decrypts
    diag = iot_client.decrypt_and_diagnose(cloud_res)
    ground_truth = model.evaluate_plaintext_ground_truth(case["vitals"])

    print(f"\n[4] Decrypted Clinical Diagnostic Report:")
    print(f"    - Homomorphic Risk Score:     {diag['risk_score']:.4f}")
    print(f"    - Plaintext Ground Truth:     {ground_truth['score']:.4f}")
    print(f"    - Precision Error (Noise):    {abs(diag['risk_score'] - ground_truth['score']):.2e}")
    print(f"    - Triage Severity Level:      {diag['severity']}")
    print(f"    - Alert Color:                [{diag['color']}]")
    print("=" * 80)

def main():
    parser = argparse.ArgumentParser(description="FHE-Fuzzy Cloud Engine CLI")
    parser.add_argument("--benchmark", action="store_true", help="Run full 100x speedup comparative benchmark against NN")
    parser.add_argument("--iterations", type=int, default=3, help="Benchmark repeat iterations")
    parser.add_argument("--triage-case", type=str, choices=list(PRESET_CASES.keys()), help="Simulate specific clinical patient case")

    args = parser.parse_args()

    if args.benchmark:
        runner = BenchmarkRunner()
        runner.run_full_benchmark(iterations=args.iterations)
    elif args.triage_case:
        run_case_simulation(args.triage_case)
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
