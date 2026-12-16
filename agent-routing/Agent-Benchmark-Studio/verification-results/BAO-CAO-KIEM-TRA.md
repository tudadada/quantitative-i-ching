# Báo cáo kiểm tra độc lập — Agent Benchmark Studio

Ngày kiểm tra: 2026-12-12
Phạm vi được cấp: đọc `E:\Project G\1. Duythuc\Agent-Benchmark-Studio`, chạy Python, mở
giao diện localhost, ghi vào `verification-results`. Mã nguồn, cấu hình và kết quả gốc
không bị sửa. Không truy cập thư mục khác trong Project G.
Môi trường: Windows 10, Python 3.11.9, NumPy 2.4.6.

---

## 1. Kết luận ngắn

**Bộ điều phối mức 2 giảm chi phí một cách nhất quán và có ý nghĩa thống kê. Nó KHÔNG
chứng minh được cải thiện chất lượng.** Mốc 370/400 so với 365/400 tái lập chính xác,
nhưng khoảng cách 5 câu đó nằm trong nhiễu lấy mẫu: kiểm định McNemar cho p = 0,49 và
khoảng tin cậy 95% của chênh lệch độ đúng là [−1,5; +4,0] điểm phần trăm, chứa 0. Trên
bộ giữ lại 2.000 câu, chênh lệch độ đúng chỉ +0,75 điểm với khoảng tin cậy [−0,4; +1,9],
vẫn chứa 0.

Phần giảm chi phí thì khác: mọi bộ câu hỏi đều cho mức giảm có ý nghĩa, khoảng 11–15%
chi phí trên mỗi câu đúng.

Phép đo trên LLM thật **chưa chạy** — không có endpoint nào được cấp quyền. Không có
agent đối chứng thật nào được đo.

---

## 2. Phần đã tái lập (mô phỏng)

Giao diện đã chạy sẵn trên `http://127.0.0.1:8767` khi tôi bắt đầu (PID 6880, không do
tôi khởi động, nên tôi không tắt). Tôi gọi đúng endpoint mà nút "Chạy mô phỏng 400 câu"
dùng: `POST /api/demo`.

| Chỉ số | Luật cố định | Mức 2 | Mốc bạn nêu |
|---|---|---|---|
| Câu đúng | **365/400** (91,25%) | **370/400** (92,50%) | 365 và 370 — khớp |
| Đơn vị công cụ mô phỏng / câu đúng | **3,7041** | **3,2838** | ≈3,704 và ≈3,284 — khớp |
| Tổng đơn vị công cụ | 1.352 | 1.215 | — |
| Đơn vị công cụ trung bình / câu | 3,380 | 3,0375 | — |
| Câu đúng có trích dẫn | **0** | **0** | — |
| Token | không có | không có | — |
| Lượt gọi model | không có | không có | — |
| Thời gian trung bình / câu | 0,079 ms | 0,165 ms | — |
| Lỗi | không có | không có | — |

Tệp kết quả JSON: `run1-simulation-400.json`, `run2-...`, `run3-...`

**Tính xác định:** chạy ba lần, cả ba giống nhau từng dòng, và giống hệt
`demo-report.json` có sẵn trong dự án (so sánh theo id, đáp án, đúng/sai, đơn vị công
cụ). Mô phỏng hoàn toàn tiền định.

**Lưu ý quan trọng về bản chất dữ liệu.** Đây không phải phép đo agent. `state_routing/pilot.py`
sinh toàn bộ 400 nhiệm vụ bằng `numpy.random.default_rng(621 + task_id)`; không có LLM,
không có tài liệu thật, không có token. "Đơn vị công cụ" là biến đếm nội bộ của mô phỏng
(answer = 0, search = 1, verify = 2, recover = 1), không liên hệ gì với token hay chi phí
API. Cột *câu đúng có trích dẫn* bằng 0 cho cả hai bộ điều phối vì mô phỏng không sinh
trích dẫn — nên mô phỏng này **không nói gì** về chất lượng trích dẫn.

Có một điểm tôi kiểm tra và thấy đúng: tập huấn luyện dùng task id 0–799, tập kiểm tra
dùng 10000–10399. Không chồng lấn, không rò rỉ dữ liệu huấn luyện.

---

## 3. Phân tích thống kê theo cặp

Hai bộ điều phối chạy trên **cùng** tập nhiệm vụ tiền định, nên so sánh theo cặp là hợp
lệ. Tôi dùng seed bootstrap riêng (20261212), không dùng seed 622 của dự án.

Tệp: `stats-simulation-400.json`

| Phép kiểm | Kết quả | Có ý nghĩa? |
|---|---|---|
| McNemar (độ đúng) | mức 2 đúng riêng 19 câu, luật cố định đúng riêng 14 câu, p = **0,487** | **Không** |
| Chênh lệch độ đúng, bootstrap | +1,25 điểm %, CI95 **[−1,50; +4,00]** | **Không** |
| Chênh lệch đơn vị công cụ / câu | −0,3425, CI95 **[−0,485; −0,198]** | **Có** |
| Chênh lệch chi phí / câu đúng | −0,4203, CI95 **[−0,622; −0,219]** | **Có** |
| Chênh lệch hiệu dụng (đúng − 0,06×chi phí) | +0,0331, CI95 **[+0,003; +0,064]** | Có, nhưng sát ngưỡng |

Chỉ có 33 câu trong 400 câu cho kết quả khác nhau giữa hai bộ điều phối. Chia 19/14 —
gần như đồng xu.

### Độ bền trên bộ câu hỏi giữ lại

Tôi chạy lại đúng hai bộ điều phối đó trên các dải task id mà dự án không hề báo cáo.
Tệp: `holdout-robustness.json`

| Bộ câu hỏi | n | Đúng (mức 2 / luật) | Chi phí/câu đúng (mức 2 / luật) | p McNemar | CI95 chênh lệch độ đúng | CI95 chênh lệch chi phí |
|---|---|---|---|---|---|---|
| 10000–10399 (dự án báo cáo) | 400 | 370 / 365 | 3,284 / 3,704 | 0,487 | [−0,015; +0,040] | [−0,483; −0,200] |
| 20000–20399 (giữ lại) | 400 | 374 / 369 | 3,225 / 3,778 | 0,383 | [−0,010; +0,035] | [−0,605; −0,328] |
| 30000–30399 (giữ lại) | 400 | 379 / 366 | 3,137 / 3,667 | **0,024** | [+0,008; +0,060] | [−0,515; −0,245] |
| 40000–41999 (giữ lại, lớn) | **2000** | 1865 / 1850 | 3,242 / 3,644 | 0,232 | **[−0,004; +0,019]** | [−0,414; −0,283] |
| 0–399 (trùng id huấn luyện) | 400 | 371 / 371 | 3,164 / 3,628 | 1,000 | [−0,028; +0,025] | [−0,563; −0,290] |

Đọc bảng này:

- **Giảm chi phí: bền.** Năm trên năm bộ câu hỏi đều có khoảng tin cậy không chứa 0,
  mức giảm 0,35–0,47 đơn vị mỗi câu.
- **Cải thiện độ đúng: không bền.** Chỉ 1 trên 5 bộ đạt ý nghĩa thống kê (dải 30000, p =
  0,024) — đúng mức kỳ vọng của may mắn khi chạy nhiều bộ. Trên bộ lớn nhất (2.000 câu,
  tức độ chính xác thống kê cao nhất), chênh lệch chỉ +0,75 điểm phần trăm và khoảng tin
  cậy vẫn chứa 0. Trên dải trùng id huấn luyện, chênh lệch đúng bằng **0**.

### Vì sao: cơ chế khớp với số liệu

Tôi đối chiếu bảng quyết định đã học với luật cố định trên toàn bộ 64 trạng thái × 6 mức
ngân sách. Có 119 ô khác nhau, và **106 trong số đó là mức 2 chọn trả lời ngay thay vì
dùng thêm công cụ** (recover→answer 65 ô, verify→answer 28 ô, search→answer 13 ô).

Nói cách khác, cái mà mức 2 học được chủ yếu là **dừng sớm hơn**. Điều đó giải thích
trọn vẹn kết quả thống kê: chi phí giảm chắc chắn, độ đúng gần như không đổi.

### Kết luận hiệu dụng phụ thuộc một hằng số do dự án chọn

Chỉ số hiệu dụng của dự án là `đúng − 0,06 × chi phí`. Hằng số 0,06 (`COST_PENALTY`) là
lựa chọn thiết kế, không phải số đo. Tôi dò độ nhạy (`cost-penalty-sensitivity.json`):

| Trọng số chi phí | Chênh lệch hiệu dụng | CI95 | Có ý nghĩa? |
|---|---|---|---|
| 0,00 | +0,0125 | [−0,0150; +0,0400] | Không |
| 0,03 | +0,0228 | [−0,0059; +0,0520] | Không |
| 0,04 | +0,0262 | [−0,0029; +0,0560] | Không |
| **0,05** | +0,0296 | [+0,0001; +0,0598] | Vừa đạt |
| **0,06 (dự án dùng)** | +0,0331 | [+0,0030; +0,0640] | Có |
| 0,10 | +0,0468 | [+0,0140; +0,0800] | Có |

Kết luận "mức 2 tốt hơn" theo chỉ số hiệu dụng chỉ đứng được khi ta định giá chi phí ở
mức ≥ 0,05. Dự án chọn 0,06, tức là nằm ngay sát ngưỡng. Nếu bạn coi trọng độ đúng hơn
chi phí, lợi thế của mức 2 biến mất.

---

## 4. Phần đo trên LLM thật — CHƯA CHẠY

> **Cập nhật sau báo cáo này:** xem [BAO-CAO-DO-THAT.md](BAO-CAO-DO-THAT.md). Bộ câu hỏi
> 20 câu đã soạn và chạy thử xong. Trong quá trình chuẩn bị, tôi phát hiện ở đường đo
> thật **độ đúng là hàm của riêng ngân sách công cụ, không phụ thuộc bộ điều phối** — và
> mức 2 tốn 66% token nhiều hơn để đạt cùng kết quả, tức đảo ngược kết luận của phần mô
> phỏng. Mục 6 dưới đây nêu đúng nguy cơ đó; báo cáo mới có số liệu.

**Không có endpoint LLM nào được bạn cấp quyền, và tôi không dùng bất kỳ endpoint hay
API key nào.** Toàn bộ phần 2 của giao diện ("Chạy đối chiếu trên LLM") chưa được đo.
Điều này khớp với README, vốn tự ghi: "Chưa có phép thử trên endpoint LLM thật trong môi
trường hiện tại."

Vì vậy, chưa có dữ liệu nào về:

- Token mỗi câu đúng (số liệu chi phí thật duy nhất có ý nghĩa)
- Độ đúng có trích dẫn nguyên văn trên tài liệu thật
- Lượt gọi model và thời gian ở quy mô thật
- Tỉ lệ lỗi của nhà cung cấp
- Liệu cách "dừng sớm" của mức 2 có còn tiết kiệm khi mỗi lượt gọi tốn token thật hay không

### Những gì tôi đã kiểm tra được mà không cần endpoint thật

Tôi dựng một endpoint giả lập tương thích OpenAI trên loopback (`_mock_endpoint.py`,
cổng 8791, đã tắt sau khi xong) để kiểm tra **cơ chế** của đường đo thật. Kết quả:
`live-path-mock-endpoint.json`

| Hạng mục kiểm tra | Kết quả |
|---|---|
| Dấu vân tay bộ câu hỏi được thực thi | **Đạt** — tôi sửa một ký tự trong câu hỏi, hệ thống từ chối tệp kết quả ngoài |
| API key không rò vào kết quả | **Đạt** — tôi truyền một chuỗi đánh dấu thay cho key; không xuất hiện ở bất kỳ đâu trong JSON trả về. Key chỉ đi trong header `Authorization` |
| Endpoint không trả token → đánh dấu thiếu dữ liệu | **Đạt** — `tokens_coverage` = 2/3, `mean_tokens` = null, `tokens_per_correct` = null thay vì tính trên dữ liệu khuyết |
| Lỗi định dạng của model được ghi nhận | **Đạt** — ghi `"Model response did not match the answer format."`, không làm sập phiên chạy |
| Chấm lại đáp án của agent ngoài | **Đạt** — hệ thống tự chấm, không tin trường `correct` do bên ngoài khai |
| Trích dẫn phải nguyên văn | **Đạt** — chỉ nhận trích đoạn thực sự có trong tài liệu, dài ≥ 8 ký tự |
| Tách đơn vị công cụ khỏi token | **Đạt** — hàng của agent ngoài có `tool_units` = null, không bị trộn với đơn vị mô phỏng |
| Thứ tự chạy được đảo xen kẽ giữa hai bộ điều phối | **Đạt** — giảm thiên lệch thứ tự |

**Con số độ đúng trong phép thử giả lập này vô nghĩa và không được dùng làm bằng chứng.**
Nó chỉ có 3 câu, endpoint là kịch bản tôi viết tay, và một nhánh trong mock của tôi khớp
sai từ khóa nên câu B nhận đáp án của câu A. Phép thử này chỉ xác nhận đường ống dẫn số
liệu chạy đúng, không nói gì về chất lượng agent.

---

## 5. Phần agent đối chứng — CHƯA ĐO

Không có agent thứ ba nào thật sự được chạy. Tôi chỉ tải tệp mẫu qua `POST /api/template`
và điền dữ liệu giả để kiểm tra cơ chế nhập (`external-template.json`,
`external-filled.json`).

Giới hạn cấu trúc của tính năng này, đúng như README tự ghi nhận, cần nhắc lại vì nó
quyết định mức độ tin cậy của mọi so sánh với agent ngoài: dấu vân tay chỉ chứng minh
**tệp kết quả khai đúng bộ câu hỏi**. Nó không chứng minh agent kia thật sự đã dùng cùng
corpus, cùng model, cùng trần lượt gọi hay cùng ngân sách công cụ. Token, thời gian và
lượt gọi là **do bên chạy tự khai**, hệ thống không thể kiểm chứng. Chỉ có đáp án và
trích dẫn là được chấm lại độc lập.

---

## 6. Khác biệt về model, công cụ và ngân sách

Trong mô phỏng, hai bộ điều phối được so sánh công bằng: cùng nhiệm vụ tiền định, cùng
ngân sách 5 đơn vị, cùng bộ hành động, cùng bảng chi phí. Tôi không tìm thấy bất đối xứng
nào có lợi cho mức 2.

Có một khác biệt cấu trúc đáng ghi, nằm ở **chuyển giao từ mô phỏng sang đo thật**:

- Bảng quyết định của mức 2 được học trên động lực của `pilot.Task` (mô phỏng), rồi
  được dùng nguyên trạng cho `documents.DocumentSession` (đo thật). Hai môi trường này
  định nghĩa các bit trạng thái khác nhau. Ví dụ: `tool_blocked` luôn bằng False trong
  phiên tài liệu thật, nên 65 ô "recover→answer" mà mức 2 học được gần như không bao giờ
  được dùng tới; `recover` trong phiên thật chỉ đặt cờ `stalled` và tiêu 1 đơn vị ngân
  sách mà không lấy thêm tài liệu nào; `missing_primary` trong mô phỏng là "không có tài
  liệu rank ≥ 2", còn trong phiên thật là cờ `primary` do người nhập bộ câu hỏi tự đặt.
- Hệ quả: **lợi thế chi phí đo được trong mô phỏng không tự động chuyển sang phép đo
  thật.** Đây là lý do thực chất để chạy phần đo thật, không chỉ là thủ tục.
- Ngoài ra, trong phiên tài liệu thật, `search` mở 1 tài liệu còn `verify` mở 2 tài liệu
  **và** gọi model. Nghĩa là ở đo thật, "đơn vị công cụ" và "token" tương quan với nhau,
  khác hẳn mô phỏng nơi token không tồn tại. Không được so sánh trực tiếp hai thang này.

Giới hạn vận hành của phần đo thật (đọc từ mã, chưa kiểm chứng bằng chạy thật): tối đa
20 câu mỗi lần, 30 đoạn mỗi câu, 2.800 ký tự mỗi đoạn, 1–6 lượt gọi model, 0–5 đơn vị
công cụ.

---

## 7. Trả lời trực tiếp câu hỏi của bạn

> Bộ điều phối mức 2 có cải thiện chất lượng hoặc giảm chi phí so với luật cố định và
> agent đối chứng hay không?

- **So với luật cố định, về chi phí: có.** Giảm 11–15% chi phí trên mỗi câu đúng, bền
  trên cả năm bộ câu hỏi tôi thử, khoảng tin cậy không chứa 0. Nhưng đây là **đơn vị công
  cụ mô phỏng**, không phải token hay tiền.
- **So với luật cố định, về chất lượng: không chứng minh được.** Mốc 370 so với 365 tái
  lập chính xác nhưng không vượt nhiễu. Bằng chứng mạnh nhất là bộ 2.000 câu: chênh lệch
  +0,75 điểm phần trăm, khoảng tin cậy chứa 0. Cơ chế của bảng quyết định cũng cho thấy
  mức 2 học cách dừng sớm, không phải cách trả lời đúng hơn. Về chất lượng trích dẫn thì
  mô phỏng không đo gì cả — cả hai bộ đều 0 câu đúng có trích dẫn.
- **So với agent đối chứng: chưa có dữ liệu.** Không agent nào được chạy.

Diễn giải đúng nên là: *mức 2 đạt chất lượng tương đương luật cố định với chi phí mô
phỏng thấp hơn.* Đó là kết quả có giá trị, nhưng khác với "cải thiện chất lượng".

---

## 8. Phần còn thiếu

1. **Phép đo trên endpoint LLM thật** — chưa chạy, không có endpoint được cấp quyền. Đây
   là khoảng trống lớn nhất: mọi số liệu chi phí hiện có đều là đơn vị mô phỏng.
2. **Agent đối chứng thật** — chưa có.
3. **Độ đúng có trích dẫn** — chưa có số liệu nào khác 0, vì mô phỏng không sinh trích dẫn.
4. **Token mỗi câu đúng** — không tồn tại trong dữ liệu mô phỏng.
5. **Xác nhận lợi thế chi phí có chuyển giao sang phiên tài liệu thật** — chưa kiểm, và
   mục 6 cho thấy có lý do cụ thể để nghi ngờ.
6. **Khoảng tin cậy trong giao diện** — giao diện báo điểm số đơn lẻ, không báo khoảng
   tin cậy, nên người đọc dễ hiểu 370 so với 365 là một cải thiện. `pilot.py` có tính
   bootstrap, nhưng đường chạy của giao diện (`studio.py`) không dùng.

---

## 9. Tệp trong thư mục này

| Tệp | Nội dung |
|---|---|
| `BAO-CAO-KIEM-TRA.md` | Báo cáo này |
| `run1-simulation-400.json`, `run2-`, `run3-` | Ba lần chạy mô phỏng 400 câu qua `POST /api/demo` |
| `stats-simulation-400.json` | Thống kê theo cặp trên lần chạy 1 |
| `holdout-robustness.json` | Năm bộ câu hỏi, gồm bốn bộ giữ lại |
| `cost-penalty-sensitivity.json` | Độ nhạy của kết luận theo `COST_PENALTY` |
| `live-path-mock-endpoint.json` | Kiểm tra cơ chế đường đo thật bằng endpoint giả lập |
| `external-template.json`, `external-filled.json` | Tệp mẫu agent ngoài và bản điền giả |
| `_analysis.py`, `_generalize.py`, `_live_path_test.py`, `_mock_endpoint.py` | Script kiểm tra, để bạn chạy lại |
| `mock-endpoint.log` | Nhật ký endpoint giả lập |

Không có API key trong bất kỳ tệp nào ở đây. Chuỗi `SENTINEL-NOT-A-REAL-KEY-0000` trong
script kiểm tra là chuỗi đánh dấu do tôi tạo, không phải thông tin xác thực.

### Chạy lại

```
cd "E:\Project G\1. Duythuc\Agent-Benchmark-Studio"
python studio.py
python verification-results\_analysis.py
set PYTHONPATH=E:\Project G\1. Duythuc\Agent-Benchmark-Studio
python verification-results\_generalize.py
```
