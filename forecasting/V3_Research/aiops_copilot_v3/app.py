"""Web Dashboard & REST API Server for AIOps Copilot v3.0 (Zero external web frameworks)."""

from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
import sys
from typing import Any, Dict, List

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from connectors.prometheus_client import PrometheusTelemetrySource, ReplayTelemetrySource
from connectors.slack_notifier import SlackCopilotNotifier, format_slack_payload
from core.engine_v3 import HierarchicalHypercubeNetwork, MultiScaleFilter36
from core.incident_manager import IncidentManager
from core.lexicon import get_lexicon


class CopilotAppState:
    def __init__(self):
        self.instance = os.environ.get("PROMETHEUS_INSTANCE", "prod-web-01:9100")
        prom_url = os.environ.get("PROMETHEUS_URL")
        self.prom_source = PrometheusTelemetrySource(prom_url, self.instance) if prom_url else None

        smd_dir = os.path.join(BASE_DIR, "sample_data")
        self.replay = ReplayTelemetrySource(
            os.path.join(smd_dir, "train_machine-1-1.txt"),
            os.path.join(smd_dir, "test_machine-1-1.txt"),
            os.path.join(smd_dir, "test_label_machine-1-1.txt"),
        )
        self.model_path = os.path.join(BASE_DIR, "saved_model.json")
        if os.path.exists(self.model_path):
            with open(self.model_path, "r", encoding="utf-8") as f:
                self.network = HierarchicalHypercubeNetwork.from_dict(json.load(f))
        else:
            self.network = self.replay.build_calibrated_network()

        self.ms_filter = MultiScaleFilter36(0.25, 0.02)
        self.lexicon_mode = "engineering"
        self.lexicon = get_lexicon(self.lexicon_mode)
        self.incidents = IncidentManager(lexicon_mode=self.lexicon_mode)
        if self.replay.mode == "smd" and self.replay.train_data is not None:
            cal_flt = MultiScaleFilter36(0.25, 0.02)
            cal_risks = []
            for row in self.replay.train_data[-300:]:
                xf, dxf = cal_flt.step(row.reshape(6, 6), 1.0)
                _, mac_c = self.network.infer_network(xf, dxf, top_k=1)
                cal_risks.append(mac_c.system_risk)
            self.incidents.auto_calibrate_thresholds(cal_risks[10:])
        self.slack = SlackCopilotNotifier()

        self.risk_history: List[float] = []
        self.tension_history: List[float] = []
        self.last_snapshot: Dict[str, Any] = {}
        self.last_slack_preview: Optional[Dict[str, Any]] = None

        # Warm-up 5 ticks
        for _ in range(5):
            self.step_once(send_slack=False)

    def set_lexicon(self, mode: str) -> None:
        self.lexicon_mode = mode
        self.lexicon = get_lexicon(mode)
        self.incidents.set_lexicon(mode)

    def step_once(self, send_slack: bool = True) -> Dict[str, Any]:
        if self.prom_source is not None:
            raw_36 = self.prom_source.fetch_tick()
            gt = None
        else:
            raw_36, gt = self.replay.next_tick()

        x_fast, dx_dt = self.ms_filter.step(raw_36, 1.0)
        sub_results, macro_res = self.network.infer_network(x_fast, dx_dt, top_k=3)
        inc_state = self.incidents.process_tick(self.instance, self.network, sub_results, macro_res)

        risk_val = float(inc_state["risk"])
        self.risk_history.append(risk_val)
        self.tension_history.append(round(float(macro_res.internal_tension), 4))
        self.risk_history = self.risk_history[-60:]
        self.tension_history = self.tension_history[-60:]

        if inc_state["event"] in ("NEW_INCIDENT", "RESOLVED") and inc_state["incident"]:
            res = self.slack.send_incident(
                inc_state["incident"], event_type=inc_state["event"], dry_run=not send_slack
            )
            self.last_slack_preview = res["payload"]
        elif inc_state["incident"] and self.last_slack_preview is None:
            self.last_slack_preview = format_slack_payload(inc_state["incident"])

        self.last_snapshot = {
            "instance": self.instance,
            "source_mode": "prometheus" if self.prom_source else self.replay.mode,
            "lexicon_mode": self.lexicon_mode,
            "injected_fault": self.replay.injected_fault,
            "ground_truth_label": gt,
            "supervised_active": self.network.macro_engine.supervised_head.trained,
            "labeled_feedback_count": len(self.incidents.labeled_samples),
            "macro": macro_res.to_dict(
                self.network.subsystem_names, self.lexicon, active_mask=self.network.macro_engine.active_mask()[: len(self.network.subsystem_names)]
            ),
            "subsystems": [
                {
                    "name": name,
                    "risk": round(float(res.system_risk), 4),
                    "tension": round(float(res.internal_tension), 4),
                    "regime": self.lexicon.regime_name(res.top_primary[0][0]),
                    "symbol": self.lexicon.regime_symbol(res.top_primary[0][0]),
                    "axes": [
                        {
                            "name": self.network.subsystems[idx].channels[i].name,
                            "mu": round(float(res.mu[i]), 3),
                            "delta": round(float(res.delta[i]), 3),
                            "quad": self.lexicon.quad_label(int(res.quad_states[i])),
                        }
                        for i in range(6)
                        if self.network.subsystems[idx].channels[i].active
                    ],
                }
                for idx, (name, res) in enumerate(sub_results)
            ],
            "incident_event": inc_state,
            "active_incidents": [i.to_public_dict() for i in self.incidents.active_incidents.values()],
            "resolved_incidents": [i.to_public_dict() for i in self.incidents.history_incidents[:10]],
            "risk_history": self.risk_history,
            "tension_history": self.tension_history,
            "slack_preview": self.last_slack_preview,
        }
        return self.last_snapshot

    def save_model(self) -> str:
        with open(self.model_path, "w", encoding="utf-8") as f:
            json.dump(self.network.to_dict(), f, ensure_ascii=False, indent=2)
        return self.model_path


APP = CopilotAppState()


class CopilotHandler(BaseHTTPRequestHandler):
    def _send_json(self, data: Any, status: int = 200) -> None:
        raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _read_body(self) -> Dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0:
            return {}
        return json.loads(self.rfile.read(length).decode("utf-8"))

    def log_message(self, format: str, *args: Any) -> None:
        pass

    def do_GET(self) -> None:
        if self.path == "/" or self.path == "/index.html":
            html_path = os.path.join(BASE_DIR, "static", "index.html")
            with open(html_path, "rb") as f:
                body = f.read()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif self.path == "/api/state":
            self._send_json(APP.last_snapshot)
        else:
            self._send_json({"error": "Not found"}, 404)

    def do_POST(self) -> None:
        body = self._read_body()
        if self.path == "/api/step":
            steps = int(body.get("steps", 1))
            out = APP.last_snapshot
            for _ in range(max(1, min(steps, 20))):
                out = APP.step_once(send_slack=True)
            self._send_json(out)
        elif self.path == "/api/inject":
            fault = body.get("fault")
            APP.replay.inject_fault(None if fault in (None, "", "none") else fault)
            out = APP.step_once(send_slack=False)
            self._send_json(out)
        elif self.path == "/api/lexicon":
            mode = body.get("mode", "engineering")
            APP.set_lexicon(mode)
            out = APP.step_once(send_slack=False)
            self._send_json(out)
        elif self.path == "/api/feedback":
            res = APP.incidents.record_feedback(
                body.get("incident_id", ""),
                bool(body.get("is_true_incident", True)),
                network=APP.network,
            )
            self._send_json({"feedback_result": res, "state": APP.last_snapshot})
        elif self.path == "/api/save":
            path = APP.save_model()
            self._send_json({"ok": True, "path": path})
        else:
            self._send_json({"error": "Not found"}, 404)


def run_server(host: str = "127.0.0.1", port: int = 8787) -> None:
    server = HTTPServer((host, port), CopilotHandler)
    print(f"AIOps Copilot v3.0 Dashboard running at http://{host}:{port}")
    server.serve_forever()


if __name__ == "__main__":
    run_server()
