"""Standard MCP (Model Context Protocol) JSON-RPC 2.0 Stdio Server for SRE LLM Agents.

Exposes 4 tools:
- analyze_server_health: Runs 36-channel Fuzzy Hypercube v3.0 and returns compressed root-cause JSON.
- get_active_incidents: Lists currently open (debounced) incidents.
- label_incident_feedback: Marks an incident true_incident or false_alarm to retrain SupervisedLinearHead.
- list_monitored_axes: Returns the 6 subsystems x 6 axes PromQL telemetry schema.
"""

import json
import os
import sys
from typing import Any, Dict

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from connectors.prometheus_client import (
    DEFAULT_PROMETHEUS_SUBSYSTEMS,
    PrometheusTelemetrySource,
    ReplayTelemetrySource,
)
from core.engine_v3 import MultiScaleFilter36
from core.incident_manager import IncidentManager
from core.lexicon import get_lexicon


class CopilotRuntime:
    def __init__(self):
        prom_url = os.environ.get("PROMETHEUS_URL")
        self.instance = os.environ.get("PROMETHEUS_INSTANCE", "prod-web-01:9100")
        self.prom_source = PrometheusTelemetrySource(prom_url, self.instance) if prom_url else None

        smd_dir = os.path.join(BASE_DIR, "sample_data")
        self.replay = ReplayTelemetrySource(
            os.path.join(smd_dir, "train_machine-1-1.txt"),
            os.path.join(smd_dir, "test_machine-1-1.txt"),
            os.path.join(smd_dir, "test_label_machine-1-1.txt"),
        )
        self.network = self.replay.build_calibrated_network()
        self.ms_filter = MultiScaleFilter36(0.25, 0.02)
        self.incidents = IncidentManager(lexicon_mode=os.environ.get("AIOPS_LEXICON", "engineering"))
        self.lexicon = get_lexicon(os.environ.get("AIOPS_LEXICON", "engineering"))
        # Warm up filter 3 ticks
        for _ in range(3):
            x, _ = self.replay.next_tick()
            self.ms_filter.step(x, 1.0)

    def analyze(self, instance: str = "") -> Dict[str, Any]:
        target = instance or self.instance
        if self.prom_source is not None:
            raw_36 = self.prom_source.fetch_tick()
            ground_truth = None
        else:
            raw_36, ground_truth = self.replay.next_tick()

        x_fast, dx_dt = self.ms_filter.step(raw_36, 1.0)
        sub_results, macro_res = self.network.infer_network(x_fast, dx_dt, top_k=3)
        inc_state = self.incidents.process_tick(target, self.network, sub_results, macro_res)

        return {
            "instance": target,
            "source_mode": "prometheus" if self.prom_source else self.replay.mode,
            "ground_truth_label": ground_truth,
            "macro_summary": macro_res.to_dict(self.network.subsystem_names, self.lexicon),
            "subsystems": [
                {
                    "name": name,
                    "risk": round(float(res.system_risk), 4),
                    "tension": round(float(res.internal_tension), 4),
                    "regime": self.lexicon.regime_name(res.top_primary[0][0]),
                    "top_axes": [
                        {
                            "axis": self.network.subsystems[idx].channels[i].name,
                            "delta": round(float(res.delta[i]), 3),
                            "mu": round(float(res.mu[i]), 3),
                            "state": self.lexicon.quad_label(int(res.quad_states[i])),
                        }
                        for i in sorted(
                            [j for j in range(6) if self.network.subsystems[idx].channels[j].active],
                            key=lambda j: res.delta[j],
                            reverse=True,
                        )[:2]
                    ],
                }
                for idx, (name, res) in enumerate(sub_results)
            ],
            "incident_status": inc_state,
        }


TOOLS_SPEC = [
    {
        "name": "analyze_server_health",
        "description": "Run 36-channel Hierarchical Fuzzy Hypercube v3.0 analysis on server telemetry and return compressed root-cause diagnostics.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "instance": {"type": "string", "description": "Target server instance label, e.g. prod-web-01:9100"}
            },
        },
    },
    {
        "name": "get_active_incidents",
        "description": "List all currently open debounced SRE incidents and alert-suppression statistics.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "label_incident_feedback",
        "description": "Submit operator feedback (true_incident vs false_alarm) to adapt the hybrid SupervisedLinearHead.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "incident_id": {"type": "string"},
                "is_true_incident": {"type": "boolean"},
            },
            "required": ["incident_id", "is_true_incident"],
        },
    },
    {
        "name": "list_monitored_axes",
        "description": "List the 6 subsystem groups x 6 Prometheus PromQL metrics monitored by the engine.",
        "inputSchema": {"type": "object", "properties": {}},
    },
]


def handle_request(runtime: CopilotRuntime, req: Dict[str, Any]) -> Dict[str, Any]:
    req_id = req.get("id")
    method = req.get("method", "")
    params = req.get("params") or {}

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "aiops-hypercube-copilot", "version": "3.0.0"},
            },
        }
    if method == "notifications/initialized":
        return {}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS_SPEC}}
    if method == "tools/call":
        tname = params.get("name")
        args = params.get("arguments") or {}
        if tname == "analyze_server_health":
            out = runtime.analyze(args.get("instance", ""))
        elif tname == "get_active_incidents":
            out = {
                "active": [i.to_public_dict() for i in runtime.incidents.active_incidents.values()],
                "suppressed_spikes": runtime.incidents.suppressed_spikes,
            }
        elif tname == "label_incident_feedback":
            out = runtime.incidents.record_feedback(
                args["incident_id"], bool(args["is_true_incident"]), network=runtime.network
            )
        elif tname == "list_monitored_axes":
            out = [
                {"subsystem": s["name"], "axes": [{"name": a[0], "polarity": a[5].value, "promql": a[1]} for a in s["axes"]]}
                for s in DEFAULT_PROMETHEUS_SUBSYSTEMS
            ]
        else:
            return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Unknown tool: {tname}"}}

        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {"content": [{"type": "text", "text": json.dumps(out, ensure_ascii=False, indent=2)}]},
        }
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Unsupported method: {method}"}}


def main() -> None:
    runtime = CopilotRuntime()
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
            resp = handle_request(runtime, req)
            if resp:
                sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
                sys.stdout.flush()
        except Exception as exc:
            sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": None, "error": {"code": -32603, "message": str(exc)}}) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
