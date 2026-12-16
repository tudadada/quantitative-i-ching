# Phần 2 — Chuẩn bị và phát hiện trước khi đo trên LLM thật

Ngày: 2026-12-12. Tiếp theo [BAO-CAO-KIEM-TRA.md](BAO-CAO-KIEM-TRA.md).

Bạn đã đồng ý cấp endpoint và cho biết endpoint không cần API key. Bạn chọn để tôi tự
soạn bộ câu hỏi. Tôi đã soạn xong và chạy thử toàn bộ đường đo. **Phép đo trên LLM thật
vẫn chưa chạy** vì tôi chưa có địa chỉ endpoint và tên model.

Trong lúc chuẩn bị, tôi phát hiện một điều quan trọng hơn cả phép đo đang chờ.

---

## 1. Phát hiện chính: ở đường đo thật, độ đúng không phụ thuộc bộ điều phối

Đây là tính chất của mã nguồn, không phải của model.

Trong `state_routing/documents.py`, hàm `DocumentSession.perform` mở tài liệu như sau:

| Hành động | Chi phí (đơn vị) | Số tài liệu mở thêm | Gọi model? |
|---|---|---|---|
| `search` | 1 | 1 | không |
| `verify` | 2 | 2 | **có** |
| `recover` | 1 | 0 | không |
| `answer` | 0 | — | có, nếu chưa có bản nháp |

`search` và `verify` có **cùng tỉ lệ 1 tài liệu trên 1 đơn vị ngân sách**. Hệ quả: với
ngân sách N, mọi tổ hợp search/verify đều mở đúng N tài liệu. Bộ điều phối không thể
thay đổi độ sâu truy xuất. Nó chỉ thay đổi **số lượt gọi model** và **thời điểm dừng**.

Thêm nữa, `recover` — hành động duy nhất tiêu ngân sách mà không mở tài liệu — gần như
không bao giờ được dùng ở đường đo thật, vì `DocumentSession.observe` luôn trả
`tool_blocked = False`, mà cả hai bộ điều phối chỉ chọn `recover` khi cờ đó bật.

### Kiểm chứng bằng thực nghiệm

Tôi soạn bộ 20 câu có **thang độ sâu**: hạng của tài liệu chứa đáp án được đặt chính xác
từ 1 đến 9 (xem `suite-difficulty-profile.json`, mọi câu đạt đúng hạng mục tiêu). Rồi
quét ngân sách từ 2 đến 5. Tệp: `budget-sweep-oracle.json`

| Ngân sách | Hạng sâu nhất giải được | Đúng (cả hai bộ) | Hai bộ giải đúng y hệt nhau? |
|---|---|---|---|
| 2 | 2 | 3/20 | **Có** |
| 3 | 3 | 6/20 | **Có** |
| 4 | 4 | 9/20 | **Có** |
| 5 | 5 | 12/20 | **Có** |

Ngưỡng giải được **bằng chính ngân sách**, ở cả bốn mức, cho cả hai bộ điều phối. Hai bộ
giải đúng **đúng cùng một tập câu** trong mọi trường hợp. Không có một câu nào mà bộ này
đúng và bộ kia sai.

### Và mức 2 đắt hơn, chứ không rẻ hơn

| Ngân sách | Token / câu đúng (mức 2) | Token / câu đúng (luật cố định) | Lượt gọi model TB (mức 2 / luật) |
|---|---|---|---|
| 2 | 926,7 | 926,7 | 1,00 / 1,00 |
| 3 | 526,7 | 520,0 | 1,00 / 1,00 |
| 4 | 644,4 | 377,8 | **1,85** / 1,00 |
| 5 | **501,7** | **301,7** | **1,85** / 1,00 |

Ở ngân sách 5 — mức mặc định của giao diện — **mức 2 tốn 66% token nhiều hơn luật cố
định để đạt đúng cùng một số câu đúng.**

Nguyên nhân khớp với cơ chế: mức 2 ưa dùng `verify` ở một số trạng thái. Mỗi `verify`
kích hoạt một lượt gọi model, mà lại không mở thêm tài liệu nào so với việc dùng cùng số
đơn vị ngân sách cho `search`. Nó trả token để nhận về đúng lượng bằng chứng cũ.

### Điều này đảo ngược kết luận của phần mô phỏng

Ở mô phỏng, mức 2 rẻ hơn 11–15% tính theo **đơn vị công cụ**, vì ở đó `verify` tốn 2 đơn
vị và **không** tốn token — token không tồn tại trong mô phỏng. Bảng quyết định được học
trên thang chi phí đó. Khi chuyển sang đường đo thật, nơi `verify` tốn thêm một lượt gọi
model thật, thang chi phí thay đổi hẳn và lợi thế biến thành bất lợi.

Đây chính là khoảng trống chuyển giao mà tôi đã nêu ở mục 6 báo cáo trước, nay có số liệu
cụ thể.

### Giới hạn của phát hiện này

Phải tách rạch ròi hai mức độ chắc chắn:

- **Chắc chắn, đọc từ mã nguồn:** số tài liệu mở ra bằng số đơn vị ngân sách tiêu, bất kể
  bộ điều phối. Điều này đúng với mọi model.
- **Chắc chắn, từ thực nghiệm với người đọc tiền định:** ngưỡng giải được bằng ngân sách,
  hai bộ giải cùng tập câu, mức 2 gọi model nhiều hơn 85%.
- **Chưa chắc, cần LLM thật:** với model thật, `verify` có thể **có** giá trị mà người đọc
  giả lập của tôi không mô phỏng được — đọc lại có thể sửa một bản nháp sai, và cờ xung đột
  (`conflict`) có thể dẫn tới câu trả lời tốt hơn trên các câu có số liệu đã bị thay thế.
  Nói cách khác, mức 2 có thể mua được chất lượng bằng số token tăng thêm. Phép đo thật là
  để trả lời đúng câu đó. Nhưng nó sẽ không mua được **độ sâu truy xuất** — điều đó đã bị
  mã nguồn chặn.

Endpoint dùng trong phần này là một "người đọc thành thạo nhưng không thấu thị" tiền định
(`_oracle_endpoint.py`): nó chỉ đọc các tài liệu mà hệ thống đã thực sự mở, trả lời đúng
khi thấy tài liệu gốc, trả lời theo số liệu đã bị thay thế khi chỉ thấy tài liệu cũ, và
trả lời rỗng khi không thấy gì. **Nó không phải model và không nói gì về chất lượng
model.** Nó là dụng cụ đo đường ống.

---

## 2. Bộ câu hỏi đã soạn

Tệp dùng cho phép đo thật: **`benchmark-suite-20-tuned.json`**
Dấu vân tay: `56348a647e62c4adb6a7c2523032f8ece30fe41c3b0032a73accf8f64b56c999`

- 20 câu, mỗi câu 3–10 đoạn tài liệu, đoạn dài nhất 169 ký tự — trong mọi giới hạn của
  hệ thống (tối đa 20 câu, 30 đoạn mỗi câu, 2.800 ký tự mỗi đoạn).
- Đáp án là số, mã hoặc tên ngắn, nên ít bị ảnh hưởng bởi cách diễn đạt của model.
- Ba nhóm: 6 câu đáp án nằm ở tài liệu dễ thấy; 7 câu đáp án nằm sâu; 7 câu có một tài
  liệu mang **số liệu đã bị thay thế** đứng hạng cao hơn tài liệu hiện hành — nhóm này
  mới là nơi `verify` có thể chứng minh giá trị của nó.
- Hạng tài liệu gốc được đặt chính xác theo thang 1→9 để tạo gradient độ khó.
- Có guard tự động: không một tài liệu nhiễu nào chứa đáp án hợp lệ của câu đó.
- Đã qua xác thực lược đồ của chính hệ thống (`POST /api/template`).

### Cảnh báo về giá trị của bộ câu hỏi này

**Tôi tự soạn cả tài liệu và câu hỏi.** Đây là phép thử cơ chế và định tuyến, **không
phải benchmark độc lập.** Nội dung là hư cấu; tổ chức, con người và số liệu trong đó
không mô tả thực thể thật nào. Hai hệ quả cần nhớ khi đọc kết quả:

1. Tôi là người thiết kế bài kiểm tra, nên bài kiểm tra mang giả định của tôi về cái gì
   đáng đo. Một bộ câu hỏi do bạn hoặc bên thứ ba cung cấp có giá trị chứng minh cao hơn.
2. Tài liệu ngắn và sạch hơn tài liệu thật rất nhiều. Kết quả không dự báo được hiệu năng
   trên corpus thật, nhiễu và dài.

Ba bản nháp bộ câu hỏi đều được giữ lại để bạn thấy quá trình: bản đầu bị **hiệu ứng trần**
(cả hai 20/20, không phân biệt được gì), bản thứ hai bị **hiệu ứng sàn** ở nhóm chôn sâu,
bản thứ ba có gradient dùng được. Một bộ câu hỏi chạm trần hay chạm sàn thì không đo được
gì — đây là lý do tôi không dùng luôn bản đầu.

---

## 3. Những gì đã xác nhận về đường đo thật

Toàn bộ cơ chế đã chạy đúng, qua hai endpoint giả lập khác nhau:

- Dấu vân tay bộ câu hỏi được thực thi; tệp kết quả ngoài không khớp bị từ chối.
- API key không rò vào kết quả (kiểm bằng chuỗi đánh dấu; key chỉ đi trong header).
- Endpoint không trả token thì hệ thống để trống `tokens_per_correct` thay vì tính trên
  dữ liệu khuyết.
- Lỗi định dạng của model được ghi nhận, không làm sập phiên chạy.
- Trích dẫn phải nguyên văn mới được tính; hệ thống tự chấm lại đáp án.
- Thứ tự chạy hai bộ điều phối được đảo xen kẽ theo từng câu.
- Đơn vị công cụ tách khỏi token và khỏi số liệu agent ngoài.

---

## 4. Còn thiếu đúng một thứ

**Địa chỉ endpoint và tên model.** Cụ thể:

- `API base URL tương thích OpenAI` — ví dụ `http://127.0.0.1:11434/v1`. Hiện không có
  cổng LLM nội bộ nào đang lắng nghe trên máy này; tôi đã thử cổng mặc định của giao diện
  và các cổng thông dụng (11434, 8080, 1234, 8000, 5000) đều không phản hồi.
- `Tên mô hình` — đúng tên model trên endpoint đó.

Khi có hai thông tin này, tôi chạy ngay và báo đầy đủ: số câu đúng, số câu đúng có trích
dẫn, token mỗi câu đúng, lượt gọi, thời gian và lỗi, cho cả mức 2 và luật cố định, trên
cùng bộ câu hỏi, cùng model, cùng trần lượt gọi (3) và cùng ngân sách công cụ (5).

Nếu endpoint có tính phí, phép chạy là 20 câu × 2 bộ điều phối, mỗi câu tối đa 3 lượt gọi
— ước lượng 40–74 lượt gọi model, mỗi lượt gửi tối đa 10 đoạn ngắn và nhận tối đa 180
token đầu ra.

**Vẫn chưa có agent đối chứng thật.** Không agent thứ ba nào được chạy; tôi chỉ xác thực
cơ chế nhập tệp bằng dữ liệu giả.

---

## 5. Tệp mới trong thư mục này

| Tệp | Nội dung |
|---|---|
| `benchmark-suite-20-tuned.json` | **Bộ câu hỏi dùng cho phép đo thật** |
| `benchmark-suite-20-tuned-template.json` | Mẫu kết quả agent ngoài cho bộ này |
| `suite-difficulty-profile.json` | Hạng tài liệu gốc từng câu, mục tiêu và đạt được |
| `budget-sweep-oracle.json` | Quét ngân sách 2→5, chứng minh ngưỡng bằng ngân sách |
| `dryrun-oracle-20-tuned.json` | Chạy thử đầy đủ trên bộ đã hiệu chỉnh |
| `benchmark-suite-20.json`, `-deep.json` | Hai bản nháp bị trần và bị sàn, giữ để đối chiếu |
| `dryrun-oracle-20.json`, `-20-deep.json` | Kết quả chạy thử của hai bản nháp đó |
| `_build_suite.py`, `_deepen_suite.py`, `_tune_suite.py` | Soạn và hiệu chỉnh bộ câu hỏi |
| `_oracle_endpoint.py` | Người đọc tiền định dùng để chạy thử |

Không có API key trong bất kỳ tệp nào. Mã nguồn, cấu hình và kết quả gốc của dự án không
bị sửa.
