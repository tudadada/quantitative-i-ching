# Kết quả H9-Cross — Đối chứng đa mô hình (`antigravity`, `flash`, `flash_lite`) & Định dạng phẳng `CSV`

Thực hiện đúng theo [PREREGISTRATION_H9_CROSS.md](../PREREGISTRATION_H9_CROSS.md) trên đúng 40 tình huống cân bằng của `H9a (water)` và `H9b (sepsis)`, khóa đáp án trong suốt quá trình chạy và kiểm tra nhật ký công cụ xác nhận toàn bộ **48/48 phiên mù** chỉ dùng `read_file` + `send_message` (không dùng shell/script đọc hộ dữ liệu).

---

## 1. Bảng tổng hợp 3 họ mô hình × 4 điều kiện × 2 miền

### 1.1. Miền `water` (`USGS 073802512`, `5` biến — mô hình gửi: `AUC = 0.960`, `Brier = 0.155`, `T1+T2` giảm tải LLM `45.0%`)

| Họ mô hình | Điều kiện | `msg_chars` | `n` | `A1–A4` (chặt) | `A5` | `Brier` | `AUC_C1` | `|\Delta C1|` (điểm %) | `D1_agree` | `F vs J` | `F vs C` |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`antigravity`** | `C` (CSV 12h) | **534.5** | 80 | 1.000 | 1.000 | **0.128** | **0.974** | 1.15 | 1.000 | — | — |
| | `J` (JSON 12h) | 777.5 | 80 | 1.000 | 1.000 | 0.129 | 0.962 | 2.00 | 0.950 | — | — |
| | `F` (ICSP v0.6) | 612.0 | 80 | 1.000 | 1.000 | 0.155 | 0.948 | **0.00** | **1.000** | 4/5 *(trượt Brier)* | 2/5 |
| | `T1+T2` | 537.1 | 80 | 1.000 | 1.000 | 0.155 | 0.948 | **0.00** | **1.000** | — | — |
| **`flash`** | `C` (CSV 12h) | **534.5** | 80 | 1.000 | 1.000 | **0.122** | **0.971** | 1.98 | 0.925 | — | — |
| | `J` (JSON 12h) | 777.5 | 80 | 1.000 | 1.000 | 0.129 | 0.963 | 1.15 | 1.000 | — | — |
| | `F` (ICSP v0.6) | 612.0 | 80 | 1.000 | 1.000 | 0.155 | 0.948 | **0.00** | **1.000** | 3/5 *(trượt \|ΔC1\|, Brier)* | 2/5 |
| | `T1+T2` | 537.1 | 80 | 1.000 | 1.000 | 0.155 | 0.948 | **0.00** | **1.000** | — | — |
| **`flash_lite`** | `C` (CSV 12h) | **534.5** | 80 | 0.000\* | 0.575 | 0.157 | **0.953** | 0.03 | 0.800 | — | — |
| | `J` (JSON 12h) | 777.5 | 80 | 0.944 | 0.612 | **0.155** | 0.952 | 0.00 | **1.000** | — | — |
| | `F` (ICSP v0.6) | 612.0 | 80 | **0.953** | **1.000** | **0.155** | 0.952 | 0.05 | **1.000** | 4/5 *(trượt \|ΔC1\| vs J=0)* | 3/5 |
| | `T1+T2` | 537.1 | 80 | 0.788\*\* | **1.000** | **0.155** | 0.950 | **0.00** | **1.000** | — | — |

> \*`water/flash_lite/C`: cả `C_a` và `C_b` đánh mất dấu tiếng Việt (`"khong"`/`"co"` ở 160/160 câu) nên khớp chặt = `0.000`; nếu chuẩn hóa bỏ dấu về ngữ nghĩa đạt `0.941`, đồng thời `C_a` dính **1 lỗi cú pháp JSON** làm mất trường `A4` ở `S32` (`{"case":"S32","khong","A1":...}`).
> \*\*`water/flash_lite/T2_b`: lỗi gõ Unicode `"khôâng"` thay cho `"không"` ở các câu phủ định làm tụt `A1–A4` chặt của `T1+T2` xuống `0.788`.

### 1.2. Miền `sepsis` (`PhysioNet 2019 ICU`, `18` biến — mô hình gửi: `AUC = 0.790`, `Brier = 0.207`, `T1+T2` giảm tải LLM `12.5%`)

| Họ mô hình | Điều kiện | `msg_chars` | `n` | `A1–A4` (chặt) | `A5` | `Brier` | `AUC_C1` | `|\Delta C1|` (điểm %) | `D1_agree` | `F vs J` | `F vs C` |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`antigravity`** | `C` (CSV 6h) | **564.1** | 80 | **1.000** | 1.000 | 0.202 | **0.794** | 3.03 | 0.950 | — | — |
| | `J` (JSON 6h) | 1094.7 | 80 | 0.956 | 1.000 | **0.198** | **0.794** | 4.35 | 0.875 | — | — |
| | `F` (ICSP v0.6) | 1336.8 | 80 | 0.975 | 1.000 | 0.206 | 0.788 | **0.00** | **1.000** | 4/5 *(trượt gọn)* | 3/5 |
| | `T1+T2` | 1296.7 | 80 | 0.956 | 1.000 | 0.206 | 0.790 | 1.13 | **1.000** | — | — |
| **`flash`** | `C` (CSV 6h) | **564.1** | 80 | **1.000** | 1.000 | 0.201 | 0.792 | 2.58 | 0.900 | — | — |
| | `J` (JSON 6h) | 1094.7 | 80 | **1.000** | 1.000 | **0.195** | **0.793** | 2.78 | 0.875 | — | — |
| | `F` (ICSP v0.6) | 1336.8 | 80 | **1.000** | 1.000 | 0.207 | 0.788 | **0.29** | **1.000** | 3/5 *(trượt Brier, gọn)* | 4/5 *(trượt gọn)* |
| | `T1+T2` | 1296.7 | 80 | **1.000** | 1.000 | 0.207 | 0.788 | **0.25** | **1.000** | — | — |
| **`flash_lite`** | `C` (CSV 6h) | **564.1** | 80 | 0.903 | 0.462 | 0.207 | **0.788** | 0.13 | 0.675 | — | — |
| | `J` (JSON 6h) | 1094.7 | **78**\* | 0.888 | 0.500 | 0.214 | 0.760 | 2.45 | 0.625 | — | — |
| | `F` (ICSP v0.6) | 1336.8 | 80 | **0.981** | **1.000** | **0.206** | **0.788** | **0.00** | **1.000** | 4/5 *(trượt gọn)* | 3/5 *(trượt \|ΔC1\|, gọn)* |
| | `T1+T2` | 1296.7 | 80 | 0.947 | 0.912 | **0.206** | **0.788** | **0.00** | **1.000** | — | — |

> \*`sepsis/flash_lite/J_a`: **bỏ sót 2/40 tình huống** (`S14`, `S29`), làm tụt `AUC_C1` xuống `0.760` và đẩy `Brier` xấu hơn cả mô hình gửi (`0.214` vs `0.207`).

---

## 2. Trả lời 2 câu hỏi tiền đăng ký của H9-Cross

1. **So với `CSV` phẳng (`C`):**
   - `CSV` ngắn hơn `ICSP` ở cả miền 5 biến (`534.5` vs `612.0`, xấp xỉ `T1+T2 = 537.1`) và áp đảo ở miền 18 biến (`564.1` vs `1336.8`). Vì vậy **ICSP không giữ được lợi thế độ gọn khi đối thủ là CSV phẳng**.
   - Trên mô hình mạnh (`antigravity`, `flash`), `C` giữ `A_acc = 1.000` và `A5_acc = 1.000`, nhưng vẫn dao động xác suất (`|\Delta C1| = 1.15–3.03` điểm %) và lệch quyết định hành động (`D1_agree = 0.900–0.950` ở `sepsis` và `flash water`), trong khi `F` đạt `D1_agree = 1.000` trên mọi mô hình.
2. **Khi chuyển xuống mô hình nhẹ (`flash` → `flash_lite`):**
   - Trên **`flash`**: năng lực đọc cấu trúc thô của `flash` vẫn ngang `antigravity` (`A5 = 1.000` ở cả `J`, `C`, `F`), nên ICSP chủ yếu giúp khóa đồng thuận hành động (`D1_agree = 1.000` vs `0.875–0.925`).
   - Trên **`flash_lite` (đọc thuần LLM, cấm chạy script)**: lợi thế "khóa chuẩn bằng code tất định" của ICSP bộc lộ rõ rệt:
     - Đọc cấu trúc đa nhóm (`A5_acc`) của `J` và `C` rơi xuống **`0.462–0.612`**, còn **`F` vẫn giữ `1.000`** ở cả hai miền.
     - Trên `sepsis` (18 biến), `F` đạt `A1–A4 = 0.981` (vs `J = 0.888`, `C = 0.903`), `D1_agree = 1.000` (vs `J = 0.625`, `C = 0.675`), và lần đầu **thắng luôn `Brier` của `J`** (`0.206` vs `0.214`) vì `J` bị rớt tình huống và đọc nhiễu.
     - Mặt trái trung thực: `flash_lite` vẫn có thể phát sinh lỗi chính tả/định dạng nhãn trên một vài biến (`"not_applicable"` ở `F_b` water, `"khôâng"` ở `T2_b` water, rơi 3 key `A4` ở `F_b` sepsis), và một lần cố tình vi phạm tìm script/đáp án ở lần thử đầu trước khi khóa `pure-reader` (đáp án đã được cô lập nên thất bại).
