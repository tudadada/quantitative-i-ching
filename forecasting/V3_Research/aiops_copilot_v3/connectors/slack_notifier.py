"""Slack Block Kit Notifier + Optional LLM SRE Runbook Enricher."""

import os
from typing import Any, Dict, List, Optional
import requests


def _deterministic_sre_runbook(incident: Dict[str, Any]) -> List[str]:
    """Zero-hallucination SRE runbook suggestions mapped from affected subsystems."""
    subs = " ".join(s["subsystem"] for s in incident.get("root_subsystems", []))
    cmds: List[str] = []
    if "Disk" in subs or "Storage" in subs:
        cmds.append("`iostat -xz 1 5` & `iotop -oPa` — kiểm tra tiến trình chiếm I/O đĩa")
    if "Memory" in subs or "Swap" in subs:
        cmds.append("`ps aux --sort=-%mem | head -n 10` & `dmesg -T | grep -i oom`")
    if "Network" in subs or "TCP" in subs:
        cmds.append("`ss -s` & `netstat -s | grep -i retrans` — kiểm tra nghẽn socket/retransmit")
    if "CPU" in subs:
        cmds.append("`mpstat -P ALL 1 3` & `pidstat -u 1 3` — xác định tiến trình ăn CPU/IOWait")
    if not cmds:
        cmds.append("`top -H` & `journalctl -n 50 --no-pager` — kiểm tra tổng thể tiến trình & log")
    return cmds


def format_slack_payload(incident: Dict[str, Any], event_type: str = "NEW_INCIDENT", llm_note: Optional[str] = None) -> Dict[str, Any]:
    if event_type == "RESOLVED":
        return {
            "text": f"[RESOLVED] {incident['instance']} ({incident['incident_id']})",
            "blocks": [
                {
                    "type": "header",
                    "text": {"type": "plain_text", "text": f"RESOLVED: {incident['instance']} ({incident['incident_id']})"},
                },
                {
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": f"*Đỉnh rủi ro:* `{incident['peak_risk']*100:.1f}%` -> Hiện tại: `{incident['latest_risk']*100:.1f}%`\n*Mở lúc:* `{incident['opened_at']}` | *Đóng lúc:* `{incident.get('resolved_at')}`",
                    },
                },
            ],
        }

    sub_lines = "\n".join(
        f"• *{s['subsystem']}*: Risk `{s['risk']*100:.1f}%` (Tension `{s['tension']*100:.1f}%`)"
        for s in incident.get("root_subsystems", [])
    )
    ax_lines = "\n".join(
        f"• `{a['axis']}` ({a['subsystem']}): *{a['quad_state']}* (`mu={a['mu']}`, `delta={a['delta']}`)"
        for a in incident.get("active_axes", [])[:4]
    )
    runbook = "\n".join(f"• {c}" for c in _deterministic_sre_runbook(incident))
    copilot_section = llm_note or runbook

    return {
        "text": f"[AIOPS ALERT] {incident['instance']} Risk {incident['latest_risk']*100:.1f}%",
        "blocks": [
            {
                "type": "header",
                "text": {"type": "plain_text", "text": f"AIOPS COPILOT ALERT: {incident['instance']} ({incident['incident_id']})"},
            },
            {
                "type": "section",
                "fields": [
                    {"type": "mrkdwn", "text": f"*System Risk:*\n`{incident['latest_risk']*100:.1f}%` (Peak `{incident['peak_risk']*100:.1f}%`)"},
                    {"type": "mrkdwn", "text": f"*Regime Transition:*\n`{incident['primary_regime']}` -> `{incident['forecast_regime']}`"},
                ],
            },
            {
                "type": "section",
                "text": {"type": "mrkdwn", "text": f"*Cụm nguyên nhân gốc:*\n{sub_lines or 'N/A'}\n\n*Trục kích hoạt mạnh:*\n{ax_lines or 'N/A'}"},
            },
            {
                "type": "section",
                "text": {"type": "mrkdwn", "text": f"*Gợi ý kiểm tra nhanh (SRE Copilot):*\n{copilot_section}"},
            },
        ],
    }


class SlackCopilotNotifier:
    """Formats compressed v3.0 alerts (optionally enriched by LLM) and posts to Slack Webhook."""

    def __init__(self, webhook_url: Optional[str] = None, gemini_api_key: Optional[str] = None):
        self.webhook_url = webhook_url or os.environ.get("SLACK_WEBHOOK_URL")
        self.gemini_api_key = gemini_api_key or os.environ.get("GEMINI_API_KEY")

    def maybe_llm_enrich(self, incident: Dict[str, Any]) -> Optional[str]:
        if not self.gemini_api_key:
            return None
        prompt = (
            "You are a concise Senior SRE Copilot. Based ONLY on this compressed 36-channel telemetry summary, "
            "give 2 concrete root-cause hypotheses and 2 shell commands to verify in Vietnamese (max 6 lines):\n"
            f"{incident['summary_text']}"
        )
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={self.gemini_api_key}"
            r = requests.post(url, json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=8)
            r.raise_for_status()
            data = r.json()
            return data["candidates"][0]["content"]["parts"][0]["text"].strip()
        except Exception:
            return None

    def send_incident(self, incident: Dict[str, Any], event_type: str = "NEW_INCIDENT", dry_run: bool = False) -> Dict[str, Any]:
        llm_note = self.maybe_llm_enrich(incident) if event_type == "NEW_INCIDENT" else None
        payload = format_slack_payload(incident, event_type=event_type, llm_note=llm_note)
        if dry_run or not self.webhook_url:
            return {"sent": False, "dry_run": True, "payload": payload}
        try:
            resp = requests.post(self.webhook_url, json=payload, timeout=5)
            return {"sent": resp.status_code == 200, "status_code": resp.status_code, "payload": payload}
        except Exception as e:
            return {"sent": False, "error": str(e), "payload": payload}
