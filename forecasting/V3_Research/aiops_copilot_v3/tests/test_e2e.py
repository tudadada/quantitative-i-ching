"""End-to-End Integration Test for AIOps Hypercube Copilot v3.0."""

import json
import os
import subprocess
import sys
import numpy as np

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from connectors.prometheus_client import ReplayTelemetrySource
from connectors.slack_notifier import SlackCopilotNotifier
from core.engine_v3 import (
    AxisBounds,
    FuzzyHypercubeEngine,
    HierarchicalHypercubeNetwork,
    MultiScaleFilter36,
    PolarityMode,
    build_flexible_network,
)
from core.incident_manager import IncidentManager


def test_spike_suppression_and_incident_lifecycle():
    src = ReplayTelemetrySource()  # Synthetic deterministic mode
    net = src.build_calibrated_network()
    flt = MultiScaleFilter36(0.35, 0.02)
    mgr = IncidentManager(high_threshold=0.52, low_threshold=0.30, open_streak_required=3, resolve_streak_required=3)

    # Warm-up 5 normal ticks
    for _ in range(5):
        x, _ = src.next_tick()
        xf, dxf = flt.step(x, 1.0)
        sub_r, mac_r = net.infer_network(xf, dxf)
        ev = mgr.process_tick("web-01", net, sub_r, mac_r)
        assert ev["event"] == "NORMAL"

    # Inject transient 1-tick spike -> should be debounced, then suppressed!
    src.inject_fault("disk_saturation")
    x, _ = src.next_tick()
    xf, dxf = flt.step(x, 1.0)
    sub_r, mac_r = net.infer_network(xf, dxf)
    ev1 = mgr.process_tick("web-01", net, sub_r, mac_r)
    assert ev1["event"] in ("DEBOUNCING", "NORMAL")

    src.inject_fault(None)
    x, _ = src.next_tick()
    xf, dxf = flt.step(x, 1.0)
    sub_r, mac_r = net.infer_network(xf, dxf)
    ev2 = mgr.process_tick("web-01", net, sub_r, mac_r)
    if ev1["event"] == "DEBOUNCING":
        assert ev2["event"] == "SUPPRESSED_SPIKE"
        assert mgr.suppressed_spikes >= 1

    # Sustained disk saturation -> opens NEW_INCIDENT after EMA ramp + 3 ticks
    src.inject_fault("disk_saturation")
    opened = None
    for _ in range(10):
        x, _ = src.next_tick()
        xf, dxf = flt.step(x, 1.0)
        sub_r, mac_r = net.infer_network(xf, dxf)
        ev = mgr.process_tick("web-01", net, sub_r, mac_r)
        if ev["event"] == "NEW_INCIDENT":
            opened = ev["incident"]
            break
    assert opened is not None, "Expected sustained disk fault to open an incident"
    assert any("Disk" in s["subsystem"] or "CPU" in s["subsystem"] for s in opened["root_subsystems"])

    # Slack formatting check
    notifier = SlackCopilotNotifier()
    slack_res = notifier.send_incident(opened, event_type="NEW_INCIDENT", dry_run=True)
    assert slack_res["dry_run"] is True
    assert "AIOPS COPILOT ALERT" in json.dumps(slack_res["payload"])

    # Recovery -> RESOLVED
    src.inject_fault(None)
    resolved = False
    for _ in range(12):
        x, _ = src.next_tick()
        xf, dxf = flt.step(x, 1.0)
        sub_r, mac_r = net.infer_network(xf, dxf)
        ev = mgr.process_tick("web-01", net, sub_r, mac_r)
        if ev["event"] == "RESOLVED":
            resolved = True
            break
    assert resolved, "Expected incident to resolve after recovery"
    print("[PASS] Spike suppression, sustained incident open, Slack formatting, and auto-resolve")


def test_real_smd_replay_and_persistence():
    smd_dir = os.path.join(BASE_DIR, "sample_data")
    src = ReplayTelemetrySource(
        os.path.join(smd_dir, "train_machine-1-1.txt"),
        os.path.join(smd_dir, "test_machine-1-1.txt"),
        os.path.join(smd_dir, "test_label_machine-1-1.txt"),
    )
    assert src.mode == "smd", "Expected real SMD sample_data to be loaded"
    net = src.build_calibrated_network()

    # Round-trip JSON persistence
    d = net.to_dict()
    net2 = HierarchicalHypercubeNetwork.from_dict(d)
    flt = MultiScaleFilter36(0.25, 0.02)
    mgr = IncidentManager(open_streak_required=3)

    # Auto-calibrate alert thresholds on normal SMD train tail (zero label leakage)
    cal_risks = []
    cal_flt = MultiScaleFilter36(0.25, 0.02)
    for row in src.train_data[-300:]:
        xf, dxf = cal_flt.step(row.reshape(6, 6), 1.0)
        _, mac_c = net2.infer_network(xf, dxf, top_k=1)
        cal_risks.append(mac_c.system_risk)
    mgr.auto_calibrate_thresholds(cal_risks[10:])

    detected_on_anomaly = False
    for _ in range(90):
        x, lbl = src.next_tick()
        xf, dxf = flt.step(x, 1.0)
        sub_r, mac_r = net2.infer_network(xf, dxf)
        ev = mgr.process_tick("smd-machine-1-1", net2, sub_r, mac_r)
        if lbl == 1 and ev["event"] in ("NEW_INCIDENT", "ONGOING"):
            detected_on_anomaly = True
            inc_id = ev["incident"]["incident_id"]
            # Test operator feedback + supervised retrain (need both classes >= 4)
            mgr.labeled_samples.append((np.zeros(45), 0))
            mgr.labeled_samples.append((np.zeros(45), 0))
            mgr.labeled_samples.append((np.ones(45), 1))
            fb = mgr.record_feedback(inc_id, True, network=net2)
            assert fb["ok"] and fb["supervised_head_retrained"]
            break
    assert detected_on_anomaly, "Expected detection on real SMD machine-1-1 anomaly segment"
    print("[PASS] Real SMD 36-channel replay, JSON persistence, and feedback retraining")


def test_mcp_stdio_server():
    mcp_path = os.path.join(BASE_DIR, "mcp_server.py")
    reqs = "\n".join([
        json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}),
        json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}),
        json.dumps({"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "analyze_server_health", "arguments": {"instance": "prod-web-01:9100"}}}),
        json.dumps({"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "list_monitored_axes", "arguments": {}}}),
    ]) + "\n"

    proc = subprocess.run(
        [sys.executable, mcp_path],
        input=reqs,
        text=True,
        capture_output=True,
        timeout=20,
    )
    assert proc.returncode == 0, f"MCP exited with {proc.returncode}: {proc.stderr}"
    lines = [json.loads(line) for line in proc.stdout.strip().splitlines() if line.strip()]
    assert len(lines) == 4
    assert lines[0]["result"]["serverInfo"]["name"] == "aiops-hypercube-copilot"
    tools = [t["name"] for t in lines[1]["result"]["tools"]]
    assert "analyze_server_health" in tools and "label_incident_feedback" in tools
    health = json.loads(lines[2]["result"]["content"][0]["text"])
    assert len(health["subsystems"]) == 6
    assert "macro_summary" in health
    print("[PASS] MCP JSON-RPC 2.0 stdio server (initialize, tools/list, tools/call)")


def test_variable_length_metrics_no_dilution():
    # 1. Test 4-metric single engine vs 6-metric single engine (must NOT dilute when all active metrics saturate)
    axes_4 = [AxisBounds(f"M{i}", 0.0, 100.0, 10.0, polarity=PolarityMode.OneSidedHigh) for i in range(4)]
    axes_6 = [AxisBounds(f"M{i}", 0.0, 100.0, 10.0, polarity=PolarityMode.OneSidedHigh) for i in range(6)]
    eng4 = FuzzyHypercubeEngine(axes_4)
    eng6 = FuzzyHypercubeEngine(axes_6)

    res4_safe = eng4.infer([0.0, 0.0, 0.0, 0.0], [0.0, 0.0, 0.0, 0.0])
    res4_crit = eng4.infer([100.0, 100.0, 100.0, 100.0], [0.0, 0.0, 0.0, 0.0])
    res6_crit = eng6.infer([100.0] * 6, [0.0] * 6)
    assert res4_safe.system_risk < 0.05
    assert abs(res4_crit.system_risk - res6_crit.system_risk) < 0.03, (
        f"4-axis saturated risk {res4_crit.system_risk} diluted vs 6-axis {res6_crit.system_risk}"
    )

    # 2. Test 14-metric flexible network (auto-packed into [5, 5, 4]) with MultiScaleFilter36.step_flat
    axes_14 = [AxisBounds(f"Metric_{i}", 0.0, 100.0, 10.0, polarity=PolarityMode.OneSidedHigh) for i in range(14)]
    net14 = build_flexible_network(axes_14, group_names=["Compute", "Storage", "Network"])
    assert net14.split_sizes == [5, 5, 4]
    assert net14.n_active_subsystems == 3

    flt = MultiScaleFilter36(0.5, 0.05, n_subsystems=3)
    # Normal baseline
    for _ in range(3):
        xs, dxs = flt.step_flat([5.0] * 14, net14.split_sizes, 1.0)
        subs_ok, mac_ok = net14.infer_network(xs, dxs)
    assert len(subs_ok) == 3
    assert mac_ok.system_risk < 0.08

    # Saturate only Storage (metrics 5..10) -> must escalate cleanly without dilution from 3 empty subsystem slots!
    fault_vec = [5.0] * 5 + [98.0] * 5 + [5.0] * 4
    for _ in range(4):
        xs, dxs = flt.step_flat(fault_vec, net14.split_sizes, 1.0)
        subs_bad, mac_bad = net14.infer_network(xs, dxs)
    assert subs_bad[1][1].system_risk > 0.65
    assert mac_bad.system_risk > 0.55

    # Ensure JSON serialization preserves variable split_sizes & active flags
    d = net14.to_dict()
    net14_reloaded = HierarchicalHypercubeNetwork.from_dict(d)
    assert net14_reloaded.split_sizes == [5, 5, 4]
    _, mac_re = net14_reloaded.infer_flat(fault_vec, [0.0] * 14)
    assert mac_re.system_risk > 0.55
    # Verify to_dict hides unused dummy axes
    sub2_dict = subs_bad[2][1].to_dict([c.name for c in net14.subsystems[2].channels], active_mask=net14.subsystems[2].active_mask())
    assert len(sub2_dict["axes"]) == 4
    print("[PASS] Variable-length inputs (4-axis & 14-axis flexible network, zero dilution, JSON persistence)")


if __name__ == "__main__":
    test_spike_suppression_and_incident_lifecycle()
    test_real_smd_replay_and_persistence()
    test_mcp_stdio_server()
    test_variable_length_metrics_no_dilution()
    print("\nALL E2E TESTS PASSED!")
