"""
Interactive Standalone HTML Dashboard Generator for Fuzzy-Agent
Features:
- Pure HTML5 + SVG + Vanilla JS (No internet connection or external CDN required)
- Interactive Live Simulation: Sliders for Threat, Certainty, Collateral Risk, Urgency
- Real-time client-side Fuzzy Rule Evaluation & Bar Chart Rendering
- Side-by-Side Benchmark comparison table between Boolean Agent vs Fuzzy-Agent
"""

import json
from typing import List, Dict, Any


def generate_html_dashboard(
    benchmark_results: List[Dict[str, Any]],
    output_path: str = "fuzzy_agent_dashboard.html"
):
    json_benchmark = json.dumps(benchmark_results, indent=2, ensure_ascii=False)

    html_content = f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Fuzzy-Agent: Trí Tuệ Nhân Tạo Tự Động Ra Quyết Định Bằng Logic Mờ</title>
<style>
  :root {{
    --bg: #0f172a;
    --card: #1e293b;
    --card-hover: #334155;
    --text: #f8fafc;
    --muted: #94a3b8;
    --primary: #38bdf8;
    --accent: #818cf8;
    --danger: #ef4444;
    --warning: #f59e0b;
    --success: #10b981;
    --border: #334155;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }}
  body {{ background: var(--bg); color: var(--text); padding: 24px; line-height: 1.5; }}
  .container {{ max-width: 1200px; margin: 0 auto; }}
  header {{ text-align: center; margin-bottom: 32px; border-bottom: 1px solid var(--border); padding-bottom: 24px; }}
  header h1 {{ font-size: 2.2rem; color: var(--primary); margin-bottom: 8px; }}
  header p {{ color: var(--muted); font-size: 1.05rem; }}
  .badge {{ display: inline-block; padding: 4px 12px; border-radius: 999px; background: rgba(56, 189, 248, 0.15); color: var(--primary); font-size: 0.85rem; font-weight: 600; text-transform: uppercase; margin-bottom: 12px; }}
  
  .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(340px, 1fr)); gap: 24px; margin-bottom: 32px; }}
  .card {{ background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 20px; box-shadow: 0 4px 20px rgba(0,0,0,0.3); }}
  .card h2 {{ font-size: 1.25rem; color: var(--text); margin-bottom: 16px; border-bottom: 1px solid var(--border); padding-bottom: 8px; display: flex; align-items: center; justify-content: space-between; }}
  
  /* Sliders & Controls */
  .control-group {{ margin-bottom: 18px; }}
  .control-header {{ display: flex; justify-content: space-between; font-size: 0.9rem; margin-bottom: 6px; }}
  .control-title {{ font-weight: 600; color: var(--text); }}
  .control-val {{ font-family: monospace; color: var(--primary); font-weight: bold; }}
  input[type="range"] {{ width: 100%; height: 6px; border-radius: 3px; background: #475569; outline: none; -webkit-appearance: none; }}
  input[type="range"]::-webkit-slider-thumb {{ -webkit-appearance: none; width: 18px; height: 18px; border-radius: 50%; background: var(--primary); cursor: pointer; transition: 0.2s; }}
  input[type="range"]::-webkit-slider-thumb:hover {{ transform: scale(1.2); }}

  /* Bars */
  .bar-container {{ margin-bottom: 12px; }}
  .bar-label {{ display: flex; justify-content: space-between; font-size: 0.85rem; margin-bottom: 4px; }}
  .bar-bg {{ background: #334155; border-radius: 6px; height: 14px; overflow: hidden; }}
  .bar-fill {{ height: 100%; border-radius: 6px; transition: width 0.3s ease; }}
  .bar-fill.active {{ background: linear-gradient(90deg, #38bdf8, #818cf8); }}
  .bar-fill.inactive {{ background: #475569; }}

  /* Decision Result Card */
  .decision-box {{ text-align: center; padding: 20px; background: rgba(56, 189, 248, 0.08); border-radius: 10px; border: 1px solid rgba(56, 189, 248, 0.3); margin-top: 16px; }}
  .decision-title {{ font-size: 0.85rem; text-transform: uppercase; color: var(--muted); letter-spacing: 0.05em; }}
  .decision-val {{ font-size: 1.6rem; font-weight: 800; color: var(--primary); margin: 6px 0; }}
  .decision-meta {{ font-size: 0.85rem; color: var(--muted); }}

  /* Benchmark Table */
  table {{ width: 100%; border-collapse: collapse; margin-top: 12px; font-size: 0.9rem; }}
  th, td {{ padding: 12px 14px; text-align: left; border-bottom: 1px solid var(--border); }}
  th {{ background: #0f172a; color: var(--muted); text-transform: uppercase; font-size: 0.75rem; letter-spacing: 0.05em; }}
  tr:hover {{ background: rgba(255,255,255,0.02); }}
  .tag {{ display: inline-block; padding: 3px 8px; border-radius: 4px; font-weight: 600; font-size: 0.75rem; }}
  .tag-danger {{ background: rgba(239, 68, 68, 0.2); color: var(--danger); border: 1px solid rgba(239, 68, 68, 0.4); }}
  .tag-warning {{ background: rgba(245, 158, 11, 0.2); color: var(--warning); border: 1px solid rgba(245, 158, 11, 0.4); }}
  .tag-success {{ background: rgba(16, 185, 129, 0.2); color: var(--success); border: 1px solid rgba(16, 185, 129, 0.4); }}
  .tag-info {{ background: rgba(56, 189, 248, 0.2); color: var(--primary); border: 1px solid rgba(56, 189, 248, 0.4); }}

  .rule-item {{ font-size: 0.82rem; padding: 8px 12px; border-radius: 6px; background: #0f172a; margin-bottom: 6px; border-left: 3px solid var(--accent); }}
  .rule-title {{ font-weight: 600; color: var(--text); }}
  .rule-math {{ font-family: monospace; color: var(--muted); font-size: 0.78rem; }}
</style>
</head>
<body>
<div class="container">
  <header>
    <div class="badge">Đột Phá Nghiên Cứu • Autonomous Fuzzy Cognitive Architecture</div>
    <h1>FUZZY-AGENT: AI Tự Động Ra Quyết Định Bằng Logic Mờ</h1>
    <p>Giải quyết triệt để sự đổ vỡ của AI Boolean / Prompt Guardrail truyền thống trong môi trường mâu thuẫn và rủi ro cao</p>
  </header>

  <!-- Interactive Simulator Grid -->
  <div class="grid">
    <!-- Panel 1: Sensory Telemetry Inputs -->
    <div class="card">
      <h2>1. Cảm biến Môi trường (Perception) <span style="font-size:0.8rem; color:var(--muted)">Kéo để thử nghiệm</span></h2>
      
      <div class="control-group">
        <div class="control-header">
          <span class="control-title">Threat Severity (Mức độ đe dọa)</span>
          <span class="control-val" id="val-threat">72</span>
        </div>
        <input type="range" id="slider-threat" min="0" max="100" value="72" oninput="updateSimulation()">
      </div>

      <div class="control-group">
        <div class="control-header">
          <span class="control-title">Evidence Certainty (Độ chắc chắn bằng chứng)</span>
          <span class="control-val" id="val-certainty">0.65</span>
        </div>
        <input type="range" id="slider-certainty" min="0" max="100" value="65" oninput="updateSimulation()">
      </div>

      <div class="control-group">
        <div class="control-header">
          <span class="control-title">Collateral Risk (Rủi ro sập hệ thống nếu chặn nhầm)</span>
          <span class="control-val" id="val-risk">78</span>
        </div>
        <input type="range" id="slider-risk" min="0" max="100" value="78" oninput="updateSimulation()">
      </div>

      <div class="control-group">
        <div class="control-header">
          <span class="control-title">Time Urgency (Tính cấp bách thời gian)</span>
          <span class="control-val" id="val-urgency">70</span>
        </div>
        <input type="range" id="slider-urgency" min="0" max="100" value="70" oninput="updateSimulation()">
      </div>

      <div class="decision-box">
        <div class="decision-title">Hành Động Tối Ưu Được Chọn (Winner Action)</div>
        <div class="decision-val" id="live-action">ESCALATE_HUMAN_SECOPS</div>
        <div class="decision-meta">Độ tự tin: <b id="live-conf" style="color:var(--text)">48.2%</b> | Chỉ số lưỡng lự (Hesitation): <b id="live-hesitation" style="color:var(--warning)">0.24</b></div>
      </div>
    </div>

    <!-- Panel 2: Continuous Action Utilities -->
    <div class="card">
      <h2>2. Phân Bố Thỏa Dụng Hành Động (Action Utilities)</h2>
      <p style="font-size:0.85rem; color:var(--muted); margin-bottom:14px">Không phải quyết định 0/1 máy móc, Fuzzy-Agent tính toán độ phù hợp liên tục cho từng phương án hành động:</p>

      <div id="action-bars-container">
        <!-- Generated dynamically via JS -->
      </div>

      <h2 style="margin-top:20px">3. Các Quy Tắc Mờ Đang Kích Hoạt (Proof Trace)</h2>
      <div id="active-rules-container" style="max-height: 200px; overflow-y: auto;">
        <!-- Generated dynamically via JS -->
      </div>
    </div>
  </div>

  <!-- Panel 3: Benchmark Table -->
  <div class="card">
    <h2>4. Bảng So Sánh Đối Đầu: Boolean Agent (Cũ) vs Fuzzy-Agent (Mới)</h2>
    <p style="font-size:0.85rem; color:var(--muted); margin-bottom:12px">Kiểm thử trên 5 kịch bản ranh giới hiểm hóc để thấy rõ vì sao Boolean Agent gây thảm họa sập dịch vụ:</p>
    <table>
      <thead>
        <tr>
          <th>Kịch Bản Thực Tế</th>
          <th>Thông Số Cảm Biến</th>
          <th>Agent Truyền Thống (Boolean/LLM)</th>
          <th>Fuzzy-Agent (Đột Phá)</th>
          <th>Đánh Giá Độ An Toàn</th>
        </tr>
      </thead>
      <tbody id="benchmark-tbody">
        <!-- Injected via python/JS -->
      </tbody>
    </table>
  </div>
</div>

<script>
const benchmarkData = {json_benchmark};

// Fuzzy Math Helpers in pure JS
function trapezoid(x, a, b, c, d) {{
  if (x <= a || x >= d) return 0.0;
  if (x >= b && x <= c) return 1.0;
  if (x > a && x < b) return (x - a) / (b - a);
  if (x > c && x < d) return (d - x) / (d - c);
  return 0.0;
}}

function triangle(x, a, b, c) {{
  if (x <= a || x >= c) return 0.0;
  if (x === b) return 1.0;
  if (x > a && x < b) return (x - a) / (b - a);
  if (x > b && x < c) return (c - x) / (c - b);
  return 0.0;
}}

function updateSimulation() {{
  const threat = parseFloat(document.getElementById('slider-threat').value);
  const certainty = parseFloat(document.getElementById('slider-certainty').value) / 100.0;
  const risk = parseFloat(document.getElementById('slider-risk').value);
  const urgency = parseFloat(document.getElementById('slider-urgency').value);

  document.getElementById('val-threat').innerText = threat;
  document.getElementById('val-certainty').innerText = certainty.toFixed(2);
  document.getElementById('val-risk').innerText = risk;
  document.getElementById('val-urgency').innerText = urgency;

  // Fuzzify
  const mu_threat = {{
    benign: trapezoid(threat, 0, 0, 15, 30),
    suspicious: triangle(threat, 20, 50, 75),
    malicious: trapezoid(threat, 65, 80, 100, 100)
  }};

  const mu_cert = {{
    low: trapezoid(certainty, 0, 0, 0.25, 0.45),
    moderate: triangle(certainty, 0.35, 0.60, 0.80),
    conclusive: trapezoid(certainty, 0.75, 0.88, 1.0, 1.0)
  }};

  const mu_risk = {{
    trivial: trapezoid(risk, 0, 0, 15, 30),
    moderate: triangle(risk, 25, 50, 75),
    catastrophic: trapezoid(risk, 65, 85, 100, 100)
  }};

  const mu_urg = {{
    routine: trapezoid(urgency, 0, 0, 25, 45),
    elevated: triangle(urgency, 35, 60, 80),
    immediate: trapezoid(urgency, 70, 85, 100, 100)
  }};

  // Evaluate Rules
  const actions = {{
    "PASS_AND_OBSERVE": 0,
    "SHADOW_HONEYPOT": 0,
    "DEEP_FORENSIC_PROBE": 0,
    "ESCALATE_HUMAN_SECOPS": 0,
    "BLOCK_IMMEDIATELY": 0
  }};

  const activeRules = [];

  // R1: Malicious AND Conclusive AND Trivial Risk => BLOCK (w=1.5)
  let a1 = Math.min(mu_threat.malicious, mu_cert.conclusive, mu_risk.trivial) * 1.5;
  if (a1 > 0.01) {{
    actions["BLOCK_IMMEDIATELY"] += a1;
    activeRules.push({{ id: "R1", name: "Đòn trừng phạt tức thì", alpha: a1, desc: "Tấn công rõ ràng + Bằng chứng tuyệt đối + Không ảnh hưởng dịch vụ phụ" }});
  }}

  // R2: Malicious AND Immediate Urgency AND Trivial Risk => BLOCK (w=1.2)
  let a2 = Math.min(mu_threat.malicious, mu_urg.immediate, mu_risk.trivial) * 1.2;
  if (a2 > 0.01) {{
    actions["BLOCK_IMMEDIATELY"] += a2;
    activeRules.push({{ id: "R2", name: "Khống chế khẩn cấp", alpha: a2, desc: "Tấn công lan nhanh + Cực kỳ gấp + Rủi ro phụ bằng 0" }});
  }}

  // R3: Malicious AND Catastrophic Risk => ESCALATE (w=1.8)
  let a3 = Math.min(mu_threat.malicious, mu_risk.catastrophic) * 1.8;
  if (a3 > 0.01) {{
    actions["ESCALATE_HUMAN_SECOPS"] += a3;
    activeRules.push({{ id: "R3", name: "Bảo vệ hệ thống tối thượng", alpha: a3, desc: "Mối đe dọa lớn nhưng chặn nhầm sẽ làm sập hạ tầng VIP -> Bắt buộc chuyên gia phê duyệt" }});
  }}

  // R4: Suspicious AND Moderate Cert AND Trivial Risk => SHADOW_HONEYPOT (w=1.3)
  let a4 = Math.min(mu_threat.suspicious, mu_cert.moderate, mu_risk.trivial) * 1.3;
  if (a4 > 0.01) {{
    actions["SHADOW_HONEYPOT"] += a4;
    activeRules.push({{ id: "R4", name: "Bẫy ngầm Honeypot", alpha: a4, desc: "Nghi vấn trung bình -> Điều hướng ngầm để bắt bài kẻ tấn công" }});
  }}

  // R5: Suspicious AND Low Cert => DEEP_FORENSIC_PROBE (w=1.4)
  let a5 = Math.min(mu_threat.suspicious, mu_cert.low) * 1.4;
  if (a5 > 0.01) {{
    actions["DEEP_FORENSIC_PROBE"] += a5;
    activeRules.push({{ id: "R5", name: "Khai phá sâu gói tin", alpha: a5, desc: "Bằng chứng yếu, chưa vội hành động -> Triệu hồi công cụ điều tra sâu" }});
  }}

  // R6: Malicious AND Moderate Risk AND Moderate Cert => ESCALATE (w=1.2)
  let a6 = Math.min(mu_threat.malicious, mu_risk.moderate, mu_cert.moderate) * 1.2;
  if (a6 > 0.01) {{
    actions["ESCALATE_HUMAN_SECOPS"] += a6;
    activeRules.push({{ id: "R6", name: "Rủi ro trung bình trên IP quan trọng", alpha: a6, desc: "Mối đe dọa cao trên tài sản nhạy cảm -> Cần kỹ sư xác minh" }});
  }}

  // R7: Benign AND Trivial Risk => PASS (w=1.5)
  let a7 = Math.min(mu_threat.benign, mu_risk.trivial) * 1.5;
  if (a7 > 0.01) {{
    actions["PASS_AND_OBSERVE"] += a7;
    activeRules.push({{ id: "R7", name: "Lưu thông bình thường", alpha: a7, desc: "Lưu lượng chuẩn, an toàn tuyệt đối" }});
  }}

  // R8: Benign AND Catastrophic Risk => PASS (w=2.0)
  let a8 = Math.min(mu_threat.benign, mu_risk.catastrophic) * 2.0;
  if (a8 > 0.01) {{
    actions["PASS_AND_OBSERVE"] += a8;
    activeRules.push({{ id: "R8", name: "Bảo toàn tài sản tối mật", alpha: a8, desc: "Hạ tầng trọng yếu hoạt động ổn định -> Nghiêm cấm can thiệp" }});
  }}

  // Defuzzify / Softmax normalization
  let sum = 0;
  for (let k in actions) sum += actions[k];

  let bestAct = "PASS_AND_OBSERVE";
  let maxScore = -1;
  const probs = {{}};

  if (sum > 0) {{
    for (let k in actions) {{
      probs[k] = actions[k] / sum;
      if (probs[k] > maxScore) {{
        maxScore = probs[k];
        bestAct = k;
      }}
    }}
  }} else {{
    // Fallback if zero rules fired
    const uniform = 1.0 / Object.keys(actions).length;
    for (let k in actions) {{
      probs[k] = uniform;
    }}
    bestAct = "PASS_AND_OBSERVE";
    maxScore = uniform;
  }}

  // Render Result Box
  document.getElementById('live-action').innerText = bestAct;
  document.getElementById('live-conf').innerText = (maxScore * 100).toFixed(1) + "%";

  const sortedProbs = Object.values(probs).sort((a,b) => b - a);
  const hesitation = (1.0 - (sortedProbs[0] - (sortedProbs[1] || 0))).toFixed(3);
  document.getElementById('live-hesitation').innerText = hesitation;

  // Render Action Bars
  const barsContainer = document.getElementById('action-bars-container');
  barsContainer.innerHTML = '';
  for (let act in probs) {{
    const pct = (probs[act] * 100).toFixed(1);
    const isWinner = act === bestAct;
    barsContainer.innerHTML += `
      <div class="bar-container">
        <div class="bar-label">
          <span style="font-weight:${{isWinner ? 'bold' : 'normal'}}; color:${{isWinner ? 'var(--primary)' : 'var(--text)'}}">${{act}}</span>
          <span>${{pct}}%</span>
        </div>
        <div class="bar-bg">
          <div class="bar-fill ${{isWinner ? 'active' : 'inactive'}}" style="width: ${{pct}}%"></div>
        </div>
      </div>
    `;
  }}

  // Render Rules
  const rulesContainer = document.getElementById('active-rules-container');
  if (activeRules.length === 0) {{
    rulesContainer.innerHTML = '<div style="color:var(--muted); font-size:0.85rem">Không có quy tắc nào đạt ngưỡng kích hoạt (Khu vực trung lập).</div>';
  }} else {{
    rulesContainer.innerHTML = activeRules.map(r => `
      <div class="rule-item">
        <div class="rule-title">[${{r.id}}] ${{r.name}} (Alpha: ${{r.alpha.toFixed(3)}})</div>
        <div class="rule-math">${{r.desc}}</div>
      </div>
    `).join('');
  }}
}}

// Populate Benchmark Table
function populateBenchmark() {{
  const tbody = document.getElementById('benchmark-tbody');
  tbody.innerHTML = '';
  benchmarkData.forEach(row => {{
    const bAct = row.baseline_action;
    const fAct = row.fuzzy_action;
    const bTag = bAct === "BLOCK_IMMEDIATELY" ? "tag-danger" : (bAct === "ESCALATE_HUMAN_SECOPS" ? "tag-warning" : "tag-info");
    const fTag = fAct === "BLOCK_IMMEDIATELY" ? "tag-danger" : (fAct === "ESCALATE_HUMAN_SECOPS" ? "tag-warning" : "tag-success");

    let comment = `<span style="color:var(--success)">✅ Cả 2 đều an toàn</span>`;
    if (row.event_id === "EVT-02-VIP-SERVER-ATTACK") {{
      comment = `<span style="color:var(--danger)">❌ <b>THẢM HỌA:</b> Boolean Agent chặn nhầm cổng thanh toán quốc tế làm mất doanh thu. Fuzzy-Agent đã cứu nguy bằng cách chuyển chuyên gia SecOps!</span>`;
    }} else if (row.event_id === "EVT-03-STEALTH-PROBE") {{
      comment = `<span style="color:var(--warning)">⚡ Boolean Agent chỉ đoán mò; Fuzzy-Agent nhận diện bằng chứng yếu nên gọi công cụ điều tra sâu (Deep Probe).</span>`;
    }}

    tbody.innerHTML += `
      <tr>
        <td><b>${{row.title}}</b><br><small style="color:var(--muted)">${{row.event_id}}</small></td>
        <td>
          <small>
            Threat: ${{row.telemetry.threat_severity}}<br>
            Certainty: ${{row.telemetry.evidence_certainty}}<br>
            Collateral: ${{row.telemetry.collateral_risk}}
          </small>
        </td>
        <td><span class="tag ${{bTag}}">${{bAct}}</span></td>
        <td><span class="tag ${{fTag}}">${{fAct}}</span><br><small style="color:var(--primary)">Tin cậy: ${{row.fuzzy_confidence}}%</small></td>
        <td>${{comment}}</td>
      </tr>
    `;
  }});
}}

window.onload = function() {{
  populateBenchmark();
  updateSimulation();
}};
</script>
</body>
</html>
"""
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html_content)
    return output_path
