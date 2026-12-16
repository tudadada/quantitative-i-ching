# AIOps Hypercube Copilot v3.0

Micro-SaaS AIOps Copilot kết nối **Prometheus (36 metrics)** $\rightarrow$ **Lõi Hierarchical Fuzzy Hypercube v3.0** $\rightarrow$ **Alert Debouncer** $\rightarrow$ **MCP Server & Slack Webhook**.

## Cấu trúc thư mục
- `core/engine_v3.py`: Lõi 36 kênh phân tầng (`MultiScaleFilter36`, `PolarityMode`, `SupervisedLinearHead`, JSON save/load).
- `core/lexicon.py`: Tách biệt từ vựng kỹ thuật (`EngineeringLexicon`) và từ vựng Kinh Dịch (`IChingLexicon`).
- `core/incident_manager.py`: Bộ lọc chống bão cảnh báo (3-tick hysteresis, spike suppression, feedback loop).
- `connectors/prometheus_client.py`: Bộ truy vấn 36 PromQL `node_exporter` chuẩn + chế độ Replay/Mô phỏng lỗi.
- `connectors/slack_notifier.py`: Format Slack Block Kit + SRE Runbook tự động + hỗ trợ làm giàu bằng Gemini API (`GEMINI_API_KEY`).
- `mcp_server.py`: MCP JSON-RPC 2.0 server (`stdio`) cho các LLM agent tương thích MCP / for MCP-compatible LLM agents.
- `app.py`: Giao diện Web Dashboard (`http://127.0.0.1:8787`).

## Chạy nhanh
1. **Chạy Web Dashboard (Interactive Demo / Replay)**:
   ```bash
   python app.py
   ```
   Mở trình duyệt tại `http://127.0.0.1:8787`.

2. **Chạy với Prometheus & Slack thật**:
   ```bash
   set PROMETHEUS_URL=http://localhost:9090
   set PROMETHEUS_INSTANCE=prod-web-01:9100
   set SLACK_WEBHOOK_URL=https://hooks.slack.com/services/...
   python app.py
   ```

3. **Cắm làm MCP Server cho LLM SRE Agent**:
   ```json
   {
     "mcpServers": {
       "aiops-copilot": {
         "command": "python",
         "args": ["mcp_server.py"]
       }
     }
   }
   ```

4. **Chạy kiểm thử End-to-End**:
   ```bash
   python tests/test_e2e.py
   ```
