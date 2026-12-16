# Kinh Dịch định lượng — Hồ sơ nghiên cứu đầy đủ

**Tác giả:** Tuda · **Bản đóng gói:** 14/12/2026 · **Giai đoạn:** 09/12 → 13/12/2026

> **File này tự chứa.** Đọc hết là hiểu toàn bộ công trình; chép Phụ lục A ra file `.py` là chạy lại được bộ điều phối. Không cần tài liệu nào khác.

---

## 0. Kết luận đặt ngay đầu

Công trình này hỏi: **cấu trúc 64 quẻ của Kinh Dịch có đóng góp gì đo được, khi đặt cạnh một đối chứng khớp?**

Câu trả lời sau **bảy phép thử độc lập, mỗi phép có đăng ký trước và đối chứng khớp**, là:

> ### Không. Trong mọi phép thử, cấu trúc 64 quẻ và quy tắc "biến một hào" KHÔNG đóng góp gì vượt được đối chứng.

Nhưng công trình **không** vì thế mà vô giá trị, và lý do nằm ở chỗ ít ai ngờ: **cái bị bác bỏ và cái được xác nhận là hai thứ khác nhau.** Thứ hoạt động được là *định tuyến theo trạng thái với vài cờ chọn khéo* — và nó hoạt động tốt. Thứ không hoạt động là *64 quẻ* và *ưu tiên biến một hào*. Hai thứ đó bị gộp làm một khi mới bắt đầu, và bảy phép thử đã tách chúng ra.

> **Đó là nội dung thật của công trình: một giả thuyết bị giết đúng cách, và một kỹ thuật dùng được còn lại sau khi phần trang trí rơi xuống.**

---

## I. Giả thuyết và cách nó được chuyển thành toán

### I.1. Ánh xạ

| Kinh Dịch | Mô hình |
|---|---|
| Một quẻ = 6 hào, mỗi hào âm hoặc dương | **6 cờ nhị phân** → **2⁶ = 64 trạng thái** |
| Hào biến | Chuyển trạng thái **đổi đúng một bit** |
| 64 quẻ × 6 hào biến | **384 cạnh có hướng** giữa các quẻ cách nhau 1 bit |
| "Quẻ biến" có ý nghĩa riêng | **Tiên nghiệm Markov ưu tiên chuyển một hào** |

Sáu cờ trong bài toán điều phối tác tử nghiên cứu (thứ tự bit thấp → cao):

1. thiếu bằng chứng
2. mâu thuẫn giữa tài liệu
3. chưa xác minh độc lập
4. **công cụ bị chặn**
5. thao tác vừa qua không tiến triển
6. thiếu nguồn chính

### I.2. Giả thuyết cần kiểm

**H:** Phân bố tiên nghiệm dồn trọng số vào các chuyển **một hào** mô tả động lực hệ thống tốt hơn phân bố **đều**, nên cho dự đoán/quyết định tốt hơn.

### I.3. Đối chứng khớp — điểm mấu chốt của toàn bộ thiết kế

Đây là chỗ công trình này khác với phần lớn những gì được viết về "Kinh Dịch định lượng". Mọi phép thử đều so với một đối chứng **giống hệt về mọi mặt trừ đúng cái đang kiểm**:

| Phép thử | Mô hình quẻ | **Đối chứng khớp** |
|---|---|---|
| Tiên nghiệm Markov | 0,30 chia cho **6 trạng thái khác 1 hào** | 0,30 chia **đều cho 63 trạng thái** |
| Số trạng thái | **6 cờ → 64 trạng thái** | **3 cờ → 8 trạng thái** |
| Mạng 384 cạnh | Lan truyền theo cạnh 1-bit thật | **Xáo liên kết** của chính đồ thị đó |
| Thứ tự đường đi | Thứ tự thật 16 bước | **Đường Euler hợp lệ** giữ nguyên điểm đầu/cuối/bước cuối/số lần mỗi cạnh |

> Đối chứng cuối cùng đặc biệt chặt: nó **giữ nguyên toàn bộ thống kê cạnh**, chỉ đổi **thứ tự**. Nếu thứ tự Kinh Dịch có nghĩa, phép thử này phải thấy.

---

## II. Bảy phép thử và kết quả

### II.1. Điều phối tác tử — tiên nghiệm một hào vs đều

`Kinh-Dich-Agent-Routing/` · 400 nhiệm vụ

| Bộ điều phối | Câu đúng | Chi phí TB | Chi phí / câu đúng |
|---|---:|---:|---:|
| Luật cố định | 365/400 | 3,3800 | 3,7041 |
| Markov tiên nghiệm **đều** | **370/400** | **3,0375** | **3,2838** |
| Markov **ưu tiên biến một hào** | **370/400** | **3,0375** | **3,2838** |

> **Chênh lệch so với tiên nghiệm đều bằng 0, khoảng bootstrap [0 ; 0].**
>
> Hai bộ cho **cùng độ đúng và cùng chi phí**, không lệch một đơn vị nào. "Tiêu chí thắng cả hai đối chứng không đạt."

### II.2. Số trạng thái — 64 ô vs 8 ô

`State-Routing-Validation/` · **1.800 nhiệm vụ chưa dùng để huấn luyện hoặc chọn cấu hình**

| Biểu diễn | Câu đúng | Chi phí / câu đúng |
|---|---:|---:|
| Luật cố định | 1.549 (86,06%) | 4,289 |
| **Sáu tín hiệu, tối đa 64 trạng thái** | 1.658 (**92,11%**) | 3,353 |
| **Ba tín hiệu, tối đa 8 trạng thái** | 1.666 (**92,56%**) | 3,359 |

> Chênh điểm sáu cờ trừ ba cờ = **−0,00321**, khoảng bootstrap ghép cặp 95% **[−0,00941 ; +0,00300]**.
>
> Quy tắc diễn giải đã chốt trước trong `PROTOCOL.md`: *"An interval entirely above zero supports the richer representation."* Khoảng này **không** nằm trọn trên 0 → **không ủng hộ biểu diễn giàu hơn**. **Tám ô làm tốt bằng — thậm chí nhỉnh hơn — sáu mươi tư ô.**

**Và phân tích bỏ từng cờ cho biết giá trị thật nằm ở đâu:**

> Bỏ **cờ công cụ bị chặn** làm độ đúng rơi từ **92,11% → 75,72%**.

Tức là phần lớn giá trị đến từ **một cờ cụ thể, có nghĩa kỹ thuật rõ ràng**, không từ cấu trúc 64 quẻ.

### II.3. Cảnh báo sớm độ trễ dịch vụ

`Kinh-Dich-Service-Pilot/` · 72 đợt mô phỏng, tập kiểm tra **4.573 phút**, 385 phút dương, **53 sự kiện**

Mục tiêu: dự báo vi phạm p95 ≥ 250 ms kéo dài 3 phút, trong 10 phút tới, khi p95 hiện còn dưới ngưỡng.

| Mô hình | Average Precision | Báo sai | Sự kiện báo trước | Báo trước trung vị |
|---|---:|---:|---:|---:|
| Ngưỡng độ trễ hiện tại | 0,31182 | 5,90% | 45/53 | 6 phút |
| Logistic trên tín hiệu gốc | 0,65322 | 5,83% | 47/53 | 10 phút |
| **Cây tăng cường trên tín hiệu gốc** | **0,69938** | 5,28% | **49/53** | 10 phút |
| Cây + đặc trưng trạng thái | 0,70180 | 5,71% | 49/53 | 10 phút |
| **Cây + Markov tiên nghiệm đều** | **0,70366** | 5,64% | 49/53 | 10 phút |
| **Cây + Markov ưu tiên một hào** | **0,70359** | 5,44% | 49/53 | 10 phút |

> Chênh AP so với cây dùng tín hiệu gốc: **+0,00420**, khoảng [−0,00183 ; +0,01256].
> Chênh so với **tiên nghiệm đều**: **−0,00007**, khoảng [−0,00715 ; +0,00788].
>
> **Tiên nghiệm một hào thấp hơn tiên nghiệm đều.** Tiêu chí chốt trước không đạt. Và **cả bốn dòng cuối bắt đúng cùng 49/53 sự kiện với cùng 10 phút báo trước** — toàn bộ phần tăng thêm nằm trong nhiễu.

### II.4. Mạng lan truyền 384 phép biến

`Universal-Brain-Hex-Network/` · 918 cửa sổ, 62 lần đổi giai đoạn, 9 người mô phỏng giữ riêng

| | Chỉ trạng thái | Đường vừa đi | Lan truyền | **Lan truyền xáo liên kết** |
|---|---:|---:|---:|---:|
| Chuyển ngẫu nhiên, log loss | **0,918** | 1,122 | 1,458 | 1,425 |
| Có tích lũy, log loss | **0,301** | 0,331 | 0,560 | 0,612 |
| Có tích lũy, Macro-F1 tại lần chuyển | 0,000 | 0,031 | **0,114** | 0,097 |

> Log loss **thấp hơn là tốt hơn**. Lan truyền theo cấu trúc quẻ cho log loss **tệ nhất**. Chênh so với đồ thị **xáo** là **−0,052**, khoảng [−0,269 ; +0,143] → không phân biệt được với ngẫu nhiên.
>
> Macro-F1 tại lần chuyển cao nhất chỉ **0,114** — gần như không phát hiện được điểm chuyển giai đoạn.

### II.5. Kiểm định thứ tự đường đi — đối chứng chặt nhất

`Hex-Path-Order-Audit/` · 783 cửa sổ mỗi kịch bản; đường thật thay đổi ở 637 và 668 cửa sổ

| Kịch bản | **Không lan truyền** | Thứ tự thật | Đổi thứ tự (Euler) |
|---|---:|---:|---:|
| Chuyển ngẫu nhiên | **0,941** | 1,575 | 1,672 |
| Có tích lũy | **0,314** | 0,605 | 0,553 |

> Chênh "thứ tự thật trừ đổi thứ tự": **−0,097** (95% [−0,217 ; +0,031]) và **+0,052** ([−0,052 ; +0,165]). **Không kịch bản nào đạt tiêu chí.**
>
> Và dòng quan trọng nhất: **"Không lan truyền có log loss tốt nhất ở cả hai kịch bản."** Bỏ hẳn cơ chế quẻ thì kết quả tốt hơn là giữ nó.

### II.6. S-box mật mã từ cấu trúc quẻ

`KinhDich-SBox-v3/` … `v6/` · mục tiêu khoá trước trong `lock.json`: **`du ≤ 6` và `nl ≥ 20`** (SHA-256 `2ac0d8e8…`)

Sinh hoán vị 64 phần tử từ chuyển trạng thái kiểu quẻ, rồi chấm **độ đồng đều vi sai** (`du`, thấp hơn tốt hơn) và **độ phi tuyến** (`nl`, cao hơn tốt hơn).

| Bản | Số cấu hình | `du` min–max | `nl` min–max | **Đạt mục tiêu khoá** | Đạt mức nới lỏng (`du≤8, nl≥16`) |
|---|---:|---|---|---:|---:|
| SBox-v4 | 6.400 | 6 – 64 | 0 – 20 | **3 / 6.400** | 1.683 / 6.400 |
| SBox-v5 | 1.280 | 8 – 64 | 0 – 18 | **0 / 1.280** | 13 / 1.280 |
| SBox-v6 | 7.680 | 8 – 64 | 0 – 18 | **0 / 7.680** | 47 / 7.680 |

> Tổng: **3 trên 15.360 cấu hình** đạt mục tiêu đã khoá trước. Phần lớn cho `du = 64, nl = 0` — tức **suy biến hoàn toàn**, S-box tuyến tính hoặc hằng, vô dụng về mật mã.
>
> Để so sánh: một hoán vị 6-bit **ngẫu nhiên** thường cho kết quả tốt hơn thế. **Cấu trúc quẻ không những không giúp, nó còn làm hại.**

### II.7. Giải mã trạng thái EEG

`Universal-Brain-Duy-Thuc/`, `Universal-Brain-State-Decoder/`

> F1 tại điểm chuyển: **0 ; 0 ; 0** (chuyển ngẫu nhiên) và **0,016** (có tích lũy). F1 trên toàn tập 0,9176.

Mô hình đoán tốt trạng thái **đang** ở đâu, và gần như **không** đoán được **lúc nào nó chuyển** — mà chuyển mới là thứ Kinh Dịch nói về.

---

## III. Kết quả **dương** duy nhất — và nó không phải Kinh Dịch

`State-Routing-V2/` · 1.200 nhiệm vụ

| Phương án | Đúng | Chi phí TB | Chi phí / câu đúng |
|---|---:|---:|---:|
| Luật cố định | 1.028 (85,67%) | 3,733 | 4,358 |
| Theo trạng thái, **xét một bước** | 915 (76,25%) | 1,894 | 2,484 |
| Theo trạng thái, **lập kế hoạch nhiều bước** | **1.100 (91,67%)** | 3,143 | 3,428 |

> Điểm lợi ích chênh **+0,0793**, khoảng bootstrap ghép cặp 95% **[+0,0614 ; +0,0970]** — **nằm trọn trên 0, ĐẠT tiêu chí mô phỏng đã chốt.**
>
> Và khi công cụ hay bị chặn: nhiều bước **90,75%**, luật cố định 83%, một bước 64,25%.

**Nhưng hãy đọc kỹ cái gì vừa thắng.** Thứ tạo ra +6,0 điểm phần trăm là:

| Thành phần | Có phải Kinh Dịch? |
|---|---|
| Biểu diễn trạng thái bằng vài cờ nhị phân | Không — đây là kỹ thuật tiêu chuẩn |
| **Lập kế hoạch nhiều bước trong ngân sách hữu hạn** | **Không — đây là quy hoạch động tiêu chuẩn** |
| Học bảng chuyển từ dữ liệu | Không |
| 64 trạng thái thay vì 8 | **Đã bị bác bỏ ở II.2** |
| Tiên nghiệm ưu tiên biến một hào | **Đã bị bác bỏ ở II.1 và II.3** |

> So sánh quyết định nằm ngay trong chính bảng này: **"xét một bước" cho 76,25%, "nhiều bước" cho 91,67%.** Cùng biểu diễn trạng thái, cùng dữ liệu, cùng mọi thứ — khác nhau **chỉ ở độ sâu lập kế hoạch**. Chênh **15,42 điểm phần trăm** đó là của quy hoạch động, không của Kinh Dịch.

---

## IV. Và rồi một báo cáo lật ngược cả kết quả dương đó

`Agent-Benchmark-Studio/verification-results/BAO-CAO-DO-THAT.md` · 12/12/2026

Trong lúc chuẩn bị đo trên LLM thật, việc **đọc lại mã nguồn** phát hiện một điều quan trọng hơn phép đo đang chờ.

### IV.1. Bộ điều phối không thể thay đổi độ sâu truy xuất — đây là tính chất của mã, không phải của model

| Hành động | Chi phí | Số tài liệu mở thêm | Gọi model? |
|---|---:|---:|---|
| `search` | 1 | 1 | không |
| `verify` | 2 | 2 | **có** |
| `recover` | 1 | **0** | không |
| `answer` | 0 | — | có |

`search` và `verify` có **cùng tỉ lệ 1 tài liệu trên 1 đơn vị ngân sách**. Hệ quả: với ngân sách N, **mọi tổ hợp search/verify đều mở đúng N tài liệu.**

**Kiểm chứng bằng thực nghiệm** (20 câu có thang độ sâu 1→9, quét ngân sách 2→5):

| Ngân sách | Hạng sâu nhất giải được | Đúng (cả hai bộ) | Hai bộ giải đúng y hệt nhau? |
|---:|---:|---:|---|
| 2 | 2 | 3/20 | **Có** |
| 3 | 3 | 6/20 | **Có** |
| 4 | 4 | 9/20 | **Có** |
| 5 | 5 | 12/20 | **Có** |

> **Ngưỡng giải được bằng chính ngân sách**, ở cả bốn mức, cho cả hai bộ điều phối. **Không có một câu nào mà bộ này đúng còn bộ kia sai.**

### IV.2. Và bộ điều phối học được **đắt hơn**, chứ không rẻ hơn

| Ngân sách | Token / câu đúng (điều phối) | Token / câu đúng (luật cố định) | Lượt gọi model TB |
|---:|---:|---:|---|
| 4 | 644,4 | 377,8 | **1,85** / 1,00 |
| 5 | **501,7** | **301,7** | **1,85** / 1,00 |

> Ở ngân sách 5 — mức mặc định — bộ điều phối học được **tốn 66% token nhiều hơn** luật cố định để đạt **đúng cùng số câu đúng**.

### IV.3. Vì sao kết luận mô phỏng đảo chiều

Ở mô phỏng, bộ điều phối rẻ hơn 11–15% **tính theo đơn vị công cụ** — vì ở đó `verify` tốn 2 đơn vị và **không tốn token**; token không tồn tại trong mô phỏng. **Bảng quyết định được học trên thang chi phí đó.**

Khi chuyển sang đường đo thật, nơi `verify` tốn thêm một lượt gọi model thật, **thang chi phí đổi hẳn và lợi thế biến thành bất lợi.**

> **Đây là bài học tổng quát nhất của cả công trình:** một chính sách tối ưu hoá được học trên một **hàm chi phí giả định** sẽ tối ưu hoá đúng hàm giả định đó. Khi hàm chi phí thật khác đi, chính sách không chỉ mất lợi thế — nó **chủ động chọn sai**.

### IV.4. Và tác giả tự giới hạn phát hiện của chính mình

Báo cáo tách rõ ba mức chắc chắn:

| Mức | Nội dung |
|---|---|
| **Chắc chắn, đọc từ mã nguồn** | Số tài liệu mở ra bằng số đơn vị ngân sách tiêu, bất kể bộ điều phối. **Đúng với mọi model** |
| **Chắc chắn, từ thực nghiệm** | Ngưỡng giải được bằng ngân sách; hai bộ giải cùng tập câu; điều phối gọi model nhiều hơn 85% |
| **Chưa chắc, cần LLM thật** | `verify` **có thể** có giá trị mà người đọc giả lập không mô phỏng được — đọc lại có thể sửa một bản nháp sai. **Nhưng nó sẽ không mua được độ sâu truy xuất — điều đó đã bị mã nguồn chặn** |

Và cảnh báo về chính bộ câu hỏi:

> *"**Tôi tự soạn cả tài liệu và câu hỏi.** Đây là phép thử cơ chế và định tuyến, **không phải benchmark độc lập.**"*

Ba bản nháp bộ câu hỏi đều được giữ lại: bản đầu bị **hiệu ứng trần** (cả hai 20/20, không phân biệt được gì), bản hai bị **hiệu ứng sàn**, bản ba mới dùng được. *"Một bộ câu hỏi chạm trần hay chạm sàn thì không đo được gì."*

---

## V. Vậy công trình này xác lập được gì

### V.1. Về giả thuyết Kinh Dịch

| | |
|---|---|
| **Bị bác bỏ** | Tiên nghiệm ưu tiên **biến một hào** không hơn tiên nghiệm **đều** (chênh 0 và −0,00007) |
| **Bị bác bỏ** | **64 trạng thái** không hơn **8 trạng thái** (khoảng [−0,00941 ; +0,00300]) |
| **Bị bác bỏ** | Lan truyền theo **384 cạnh 1-bit** không hơn đồ thị **xáo liên kết**, và **tệ hơn** không lan truyền |
| **Bị bác bỏ** | **Thứ tự đường đi** không hơn một đường Euler đổi thứ tự |
| **Bị bác bỏ** | Cấu trúc quẻ sinh **S-box yếu** — 3/15.360 đạt mục tiêu khoá trước |
| **Không đo được** | Dự báo **điểm chuyển** trạng thái (Macro-F1 ≤ 0,114; F1 = 0,016) |

### V.2. Về cái còn lại sau khi phần trang trí rơi xuống

| | |
|---|---|
| **Xác nhận trong mô phỏng** | **Định tuyến theo trạng thái + lập kế hoạch nhiều bước trong ngân sách** hơn luật cố định: +6,0 điểm %, khoảng [+0,0614 ; +0,0970] |
| **Xác nhận** | Giá trị tập trung ở **một cờ** (công cụ bị chặn): bỏ nó làm 92,11% → 75,72% |
| **Xác nhận** | **Ba cờ đủ.** Không cần sáu |
| **Bị lật lại** | Nhưng trên đường đo thật, lợi thế chi phí **đảo dấu**: tốn **66% token nhiều hơn** |

### V.3. Đóng góp phương pháp — phần đáng giá nhất

1. **Một giả thuyết bị giết đúng cách.** Bảy phép thử, mỗi phép có đối chứng **khớp từng yếu tố**, tiêu chí và quy tắc diễn giải **chốt trước khi chạy**. Đối chứng Euler ở II.5 giữ nguyên toàn bộ thống kê cạnh và chỉ đổi thứ tự — khó làm hơn, và là cách duy nhất để kết luận có nghĩa.
2. **Tách được "cái gì thật sự tạo ra kết quả".** Cùng một hệ thống, cùng dữ liệu: lập kế hoạch nhiều bước cho +15,42 điểm %, còn cấu trúc quẻ cho 0. Phần lớn công trình "định lượng hoá cổ thư" không bao giờ chạy phép tách này.
3. **Phát hiện khoảng trống mô phỏng → thực tế, bằng số.** `verify` tốn 2 đơn vị và 0 token trong mô phỏng, nhưng 1 lượt gọi model thật ngoài đời. Chính sách học trên thang chi phí sai thì chọn sai.
4. **Hợp đồng dữ liệu cho kiểm định ngoài** (`Kinh-Dich-Service-External/`): quy định rõ cột, đơn vị, cách chia theo đợt độc lập, và bộ nạp **từ chối** dữ liệu thiếu, phút trùng, đợt thuộc nhiều tập.

---

## VI. Những gì file này KHÔNG cho phép kết luận

| Không được kết luận | Vì sao |
|---|---|
| "Kinh Dịch đã bị chứng minh là vô nghĩa" | Bảy phép thử bác bỏ **một ánh xạ cụ thể** (6 cờ nhị phân, chuyển 1 bit, tiên nghiệm Markov) trong **những bài toán cụ thể**. Một ánh xạ khác chưa được thử |
| "Định tuyến theo trạng thái tiết kiệm chi phí" | Trong **mô phỏng** thì có. Trên đường đo thật nó **tốn thêm 66% token** |
| "Độ đúng 91,67% là hiệu năng thật" | Mô phỏng, tài liệu và công cụ tổng hợp, chi phí là **đơn vị quy ước**, chưa đo token/độ trễ/API thật |
| "Mô hình cảnh báo được sự cố dịch vụ" | Toàn bộ từ mô phỏng. **AIOpsArena và RCAEval chưa tải được**; chưa xác minh độ phủ p95, đơn vị thời lượng, hay mức độc lập giữa các sự cố |
| "Đã có kết quả trên EEG thật" | **Chưa.** Mọi con số EEG là mô phỏng; sáu tọa độ đầu của embedding là **ánh xạ thử nghiệm, chưa được xác nhận có ý nghĩa sinh lý** |
| "Bộ câu hỏi 20 câu là một benchmark" | **Tác giả tự soạn cả tài liệu lẫn câu hỏi.** Nội dung hư cấu. Tài liệu ngắn và sạch hơn thực tế rất nhiều |
| "Đã so với agent khác" | **Chưa có agent đối chứng thật nào được chạy** |
| Bất cứ điều gì về **bói toán, dự đoán vận mệnh, hay ý nghĩa truyền thống của quẻ** | Hoàn toàn ngoài phạm vi. Công trình chỉ kiểm **cấu trúc tổ hợp** 6 bit, không kiểm nội dung diễn giải |

---

## VII. Tái lập

### VII.1. Chạy

Cần **Python 3.10+, NumPy, pandas, scikit-learn**. Chép Phụ lục A ra hai file `pilot.py` và `router.py` trong cùng một thư mục.

```python
from pilot import train
from router import StateRouter

counts, answer_rates = train()
router = StateRouter(counts, answer_rates)       # mặc định: lập kế hoạch nhiều bước
decision = router.decide(state=62, budget=2)
print(decision.action, decision.expected_utility, decision.options)

one_step = StateRouter(counts, answer_rates, planning_depth=1)   # đối chứng xét một bước
```

Mỗi thư mục gốc có lệnh riêng:

```
python validate.py --output results          # State-Routing-Validation: 1.800 nhiệm vụ
python benchmark.py --output results         # State-Routing-V2
python pilot.py --output results             # Kinh-Dich-Agent-Routing, Service-Pilot
python network.py --output report.json       # Universal-Brain-Hex-Network
python order_audit.py --output report.json   # Hex-Path-Order-Audit
python audit.py                              # KinhDich-SBox-v3..v6
```

Kiểm định ngoài mô phỏng, với CSV telemetry theo hợp đồng dữ liệu:

```
python pilot.py --telemetry telemetry.csv --output results-external
```

### VII.2. Hợp đồng dữ liệu cho kiểm định ngoài

Một hàng cho mỗi phút của một đợt chạy:

| Cột | Yêu cầu |
|---|---|
| `run` | Mã đợt đo **độc lập**. Các dịch vụ cùng chịu một sự cố chung **không được chia sang các tập khác nhau** |
| `minute` | Số nguyên, liên tục, bắt đầu từ 0 trong mỗi đợt |
| `scenario` | Tên nhóm kịch bản |
| `split` | `train` / `validation` / `test`. **Gán theo đợt độc lập TRƯỚC khi xem điểm kiểm tra.** Mỗi đợt chỉ thuộc một tập |
| `latency` | p95 **đầu cuối**, ms. **Không** dùng p95 của từng dịch vụ con thay thế |
| `traffic, cpu, queue, memory, dependency, retries` | Sáu số đo cùng khung phút, **giữ nguyên ý nghĩa và đơn vị trong mọi đợt** |

Bộ nạp **từ chối**: dữ liệu thiếu, giá trị không hữu hạn, phút trùng hoặc gián đoạn, đợt thuộc nhiều tập, tập không có cả hai lớp nhãn.

> **Không nối qua khoảng trống. Không điền telemetry thiếu bằng số 0.** Hai đợt mỗi tập chỉ là mức tối thiểu để chương trình chạy — kết luận thực nghiệm cần đủ sự cố độc lập và phải công bố độ bất định.

---

## VIII. Hồ sơ gốc — bản đồ thư mục

| Thư mục | Nội dung | Kết quả |
|---|---|---|
| `Kinh-Dich-Agent-Routing/` | 64 trạng thái, 400 nhiệm vụ | Chênh so tiên nghiệm đều = **0**, [0;0] |
| `State-Routing-V2/` | Bản mở rộng, 1.200 nhiệm vụ | **Dương**: +0,0793, [+0,0614; +0,0970] |
| `State-Routing-Validation/` | **1.800 nhiệm vụ giữ riêng**, 64 ô vs 8 ô, bỏ từng cờ | 64 ô **không** hơn 8 ô |
| `Kinh-Dich-Service-Pilot/` | Cảnh báo p95, 53 sự kiện | Một hào **thấp hơn** đều |
| `Kinh-Dich-Service-External/` | Hợp đồng dữ liệu + bộ nạp nghiêm ngặt | Chưa có dữ liệu thật |
| `Kinh-Dich-Agent-Hotpot/` | Thử trên HotpotQA | — |
| `Universal-Brain-Hex-Network/` | Mạng 384 cạnh | **Tệ hơn** không lan truyền |
| `Hex-Path-Order-Audit/` | Đối chứng Euler đổi thứ tự | Không đạt tiêu chí |
| `Universal-Brain-State-Decoder/`, `Universal-Brain-Duy-Thuc/` | Giải mã trạng thái EEG | F1 tại chuyển = 0,016 |
| `KinhDich-SBox-v3/`…`v6/` | S-box từ cấu trúc quẻ, mục tiêu khoá SHA-256 | **3 / 15.360** |
| `Agent-Benchmark-Studio/` | Giao diện đo + **`BAO-CAO-DO-THAT.md`** | **Lật ngược kết quả mô phỏng** |

Mỗi thư mục có `PROTOCOL.md` ghi thiết kế **chốt trước khi chạy**, và `results/` chứa số liệu từng nhiệm vụ.

---

## IX. Việc cần làm tiếp, theo thứ tự ưu tiên

1. **Sửa thang chi phí trước mọi thứ khác.** Học lại bảng quyết định trên **token thật**, không trên đơn vị công cụ quy ước. Chừng nào `verify` còn được coi là "2 đơn vị, 0 token", mọi chính sách học ra đều sai hướng.
2. **Sửa mã nguồn để bộ điều phối thật sự có đòn bẩy.** Hiện `search` và `verify` cùng tỉ lệ 1 tài liệu/1 đơn vị, nên độ sâu truy xuất **không thể** thay đổi. Nếu không sửa, mọi phép đo định tuyến đều đo một thứ không tồn tại.
3. **Chạy phép đo trên LLM thật** để trả lời câu còn mở: `verify` có mua được **chất lượng** bằng số token tăng thêm không? (Nó chắc chắn không mua được độ sâu.) Cần endpoint và tên model.
4. **Lấy bộ câu hỏi từ bên thứ ba.** Bộ 20 câu hiện tại do chính tác giả soạn, nên không có giá trị chứng minh độc lập.
5. **Lấy dữ liệu dịch vụ thật** (AIOpsArena hoặc RCAEval) theo hợp đồng dữ liệu ở VII.2, rồi chạy lại cùng phép so sánh.
6. **Nếu vẫn muốn cứu giả thuyết Kinh Dịch:** phải đề xuất một **ánh xạ khác** và nói trước nó khác ánh xạ đã bị bác bỏ ở chỗ nào, kèm đối chứng khớp. Lặp lại cùng ánh xạ trên bài toán mới sẽ chỉ cho cùng kết quả âm.

> **Và một lời khuyên thẳng:** ba việc đầu không cần Kinh Dịch. Chúng là việc của một hệ thống định tuyến tác tử. Nếu mục tiêu là một công cụ dùng được, bỏ hẳn phần 64 quẻ sẽ **không mất gì đo được** — bảy phép thử trên đã chứng minh điều đó.

---

## Tóm tắt ba câu

Công trình chuyển cấu trúc 64 quẻ thành 6 cờ nhị phân với chuyển trạng thái một bit, rồi kiểm nó bằng **bảy phép thử độc lập có đăng ký trước và đối chứng khớp từng yếu tố** — gồm cả một đối chứng Euler giữ nguyên toàn bộ thống kê cạnh và chỉ đổi thứ tự — và **không phép thử nào cho thấy cấu trúc quẻ đóng góp gì vượt đối chứng**: tiên nghiệm một hào chênh đúng 0 so với tiên nghiệm đều, 64 trạng thái không hơn 8 trạng thái, lan truyền theo 384 cạnh còn tệ hơn không lan truyền, và cấu trúc quẻ sinh S-box đạt mục tiêu khoá trước chỉ 3 trên 15.360 lần. Thứ **thật sự** tạo ra kết quả là **định tuyến theo trạng thái với lập kế hoạch nhiều bước trong ngân sách** (+6,0 điểm phần trăm, khoảng tin cậy nằm trọn trên 0) cùng **một cờ duy nhất** về công cụ bị chặn (bỏ nó: 92,11% → 75,72%) — không phải quẻ. Và ngay cả kết quả dương đó cũng bị chính tác giả lật lại khi đọc mã nguồn: bộ điều phối **không thể** thay đổi độ sâu truy xuất, và trên đường đo thật nó **tốn 66% token nhiều hơn** luật cố định để đạt đúng cùng số câu đúng — vì chính sách đã được học trên một thang chi phí trong đó `verify` không tốn token, một giả định sụp đổ ngoài đời.

---

# Phụ lục A — Cài đặt tham chiếu

Hai file dưới đây đặt **cùng một thư mục**. `router.py` nhập từ `pilot.py`.

## A.1 — `pilot.py` (môi trường mô phỏng + hàm `train`)

````python
"""Compare rule, uniform-prior and one-bit-prior research-agent routing offline."""

import argparse
import csv
import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np

ANSWER, SEARCH, VERIFY, RECOVER = range(4)
NAMES = ("answer", "search", "verify", "recover")
COSTS = (0, 1, 2, 1)
BUDGET = 5
COST_PENALTY = 0.06
STATE_COUNT = 64


@dataclass(frozen=True)
class Document:
    value: str
    rank: int


class Task:
    def __init__(self, task_id):
        rng = np.random.default_rng(621 + task_id)
        self.gold = f"R{task_id:05d}-{rng.integers(100, 1000)}"
        wrong = f"R{task_id:05d}-old"
        self.visible = []
        if rng.random() < 0.69:
            self.visible.append(Document(self.gold if rng.random() < 0.62 else wrong, 1))
        self.blocked = rng.random() < 0.22
        self.verified = False
        self.stalled = False
        self.search_index = 0
        self.verify_index = 0
        self.search = []
        self.verification = []
        for _ in range(5):
            u = rng.random()
            doc = None
            if u < 0.37:
                doc = Document(self.gold, 2)
            elif u < 0.69:
                doc = Document(self.gold if rng.random() < 0.45 else wrong, 1)
            self.search.append((doc, rng.random() < 0.13))
            self.verification.append(Document(self.gold, 3) if rng.random() < 0.61 else None)

    def state(self):
        flags = (
            not self.visible,
            len({doc.value for doc in self.visible}) > 1,
            not self.verified,
            self.blocked,
            self.stalled,
            not any(doc.rank >= 2 for doc in self.visible),
        )
        return sum(int(flag) << bit for bit, flag in enumerate(flags))

    def answer(self):
        if not self.visible:
            return ""
        return max(reversed(self.visible), key=lambda doc: doc.rank).value

    def act(self, action):
        before = (tuple(self.visible), self.verified, self.blocked)
        if action == RECOVER:
            self.blocked = False
        elif action == SEARCH and not self.blocked:
            doc, failed = self.search[self.search_index]
            self.search_index += 1
            self.blocked = failed
            if not failed and doc is not None and doc not in self.visible:
                self.visible.append(doc)
        elif action == VERIFY and not self.blocked:
            doc = self.verification[self.verify_index]
            self.verify_index += 1
            if doc is not None:
                self.verified = True
                if doc not in self.visible:
                    self.visible.append(doc)
        self.stalled = before == (tuple(self.visible), self.verified, self.blocked)


def affordable(budget):
    return [a for a in (SEARCH, VERIFY, RECOVER) if COSTS[a] <= budget]


def rules(state, budget):
    missing, conflict, unverified, blocked, stalled, weak = [
        bool(state & (1 << bit)) for bit in range(6)
    ]
    if not budget:
        return ANSWER
    if blocked:
        return RECOVER if budget >= 2 and (missing or unverified and (weak or conflict)) else ANSWER
    if not unverified or not (missing or conflict or weak):
        return ANSWER
    if budget >= 2 and (conflict or stalled):
        return VERIFY
    return SEARCH


def train():
    rng = np.random.default_rng(621)
    transitions = np.zeros((4, STATE_COUNT, STATE_COUNT))
    answers = np.zeros(STATE_COUNT)
    visits = np.zeros(STATE_COUNT)
    for task_id in range(800):
        for _ in range(3):
            task = Task(task_id)
            budget = BUDGET
            while True:
                state = task.state()
                visits[state] += 1
                answers[state] += task.answer() == task.gold
                if not budget:
                    break
                action = int(rng.choice(affordable(budget)))
                task.act(action)
                transitions[action, state, task.state()] += 1
                budget -= COSTS[action]
    return transitions, (answers + 2) / (visits + 4)


def learned(transitions, answer_rate, one_bit):
    states = np.arange(STATE_COUNT)
    if one_bit:
        prior = np.eye(STATE_COUNT) * 0.70
        for bit in range(6):
            prior[states, states ^ (1 << bit)] = 0.05
    else:
        prior = np.full((STATE_COUNT, STATE_COUNT), 0.30 / 63)
        np.fill_diagonal(prior, 0.70)
    kernel = (transitions + 6 * prior) / (transitions.sum(axis=2, keepdims=True) + 6)
    np.testing.assert_allclose(kernel.sum(axis=2), 1)
    value = np.tile(answer_rate, (BUDGET + 1, 1))
    policy = np.zeros_like(value, dtype=int)
    for budget in range(1, BUDGET + 1):
        for action in affordable(budget):
            cost = COSTS[action]
            candidate = kernel[action] @ value[budget - cost] - COST_PENALTY * cost
            better = candidate > value[budget]
            value[budget, better] = candidate[better]
            policy[budget, better] = action
    return lambda state, budget: int(policy[budget, state])


def episode(task_id, policy):
    task = Task(task_id)
    budget = BUDGET
    trace = []
    while True:
        state = task.state()
        action = policy(state, budget)
        trace.append(f"{state}:{NAMES[action]}")
        if action == ANSWER:
            return task.answer() == task.gold, BUDGET - budget, "|".join(trace)
        assert action in affordable(budget)
        task.act(action)
        budget -= COSTS[action]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("results"))
    args = parser.parse_args()
    transitions, answer_rate = train()
    policies = {
        "rules": rules,
        "uniform": learned(transitions, answer_rate, False),
        "one_bit": learned(transitions, answer_rate, True),
    }
    rows = []
    utilities = {}
    report = {"training_tasks": 800, "test_tasks": 400, "models": {}, "comparisons": {}}
    for name, policy in policies.items():
        outcomes = [episode(task, policy) for task in range(10000, 10400)]
        correct = np.array([item[0] for item in outcomes])
        costs = np.array([item[1] for item in outcomes])
        utilities[name] = correct - COST_PENALTY * costs
        report["models"][name] = {
            "correct": int(correct.sum()),
            "accuracy": float(correct.mean()),
            "mean_cost": float(costs.mean()),
            "cost_per_correct": float(costs.sum() / correct.sum()) if correct.any() else None,
            "utility": float(utilities[name].mean()),
        }
        for task, (ok, cost, trace) in enumerate(outcomes, start=10000):
            rows.append((task, name, int(ok), cost, trace))
    rng = np.random.default_rng(622)
    draws = rng.integers(0, 400, size=(2000, 400))
    for name in ("rules", "uniform"):
        delta = utilities["one_bit"] - utilities[name]
        report["comparisons"][name] = {
            "delta_utility": float(delta.mean()),
            "interval95": np.quantile(delta[draws].mean(axis=1), [0.025, 0.975]).tolist(),
        }
    report["passes"] = all(
        comparison["interval95"][0] > 0 for comparison in report["comparisons"].values()
    )
    args.output.mkdir(parents=True, exist_ok=True)
    with (args.output / "episodes.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["task", "policy", "correct", "cost", "state_action_trace"])
        writer.writerows(rows)
    result = json.dumps(report, indent=2, allow_nan=False)
    (args.output / "summary.json").write_text(result + "\n", encoding="utf-8")
    print(result)


if __name__ == "__main__":
    main()
````

## A.2 — `router.py` (bộ điều phối 64 trạng thái, có lập kế hoạch nhiều bước)

````python
"""Reusable budgeted controller for the 64-state research-agent interface."""

from dataclasses import dataclass

import numpy as np

from pilot import ANSWER, BUDGET, COST_PENALTY, COSTS, NAMES, STATE_COUNT, affordable


@dataclass(frozen=True)
class Decision:
    action: int
    expected_utility: float
    options: dict[str, float]


class StateRouter:
    def __init__(self, counts, answer_rates, planning_depth=BUDGET):
        counts = np.array(counts, dtype=float, copy=True)
        answer_rates = np.array(answer_rates, dtype=float, copy=True)
        if counts.shape != (len(COSTS), STATE_COUNT, STATE_COUNT):
            raise ValueError("Invalid transition-count shape.")
        if answer_rates.shape != (STATE_COUNT,):
            raise ValueError("Invalid answer-rate shape.")
        if not np.isfinite(counts).all() or (counts < 0).any():
            raise ValueError("Transition counts must be finite and nonnegative.")
        if not np.isfinite(answer_rates).all() or ((answer_rates < 0) | (answer_rates > 1)).any():
            raise ValueError("Answer rates must be in [0, 1].")
        if type(planning_depth) is not int or not 1 <= planning_depth <= BUDGET:
            raise ValueError("Planning depth must be an integer between 1 and the budget.")
        prior = np.full((STATE_COUNT, STATE_COUNT), 0.30 / (STATE_COUNT - 1))
        np.fill_diagonal(prior, 0.70)
        kernel = (counts + 6 * prior) / (counts.sum(axis=2, keepdims=True) + 6)
        values = np.broadcast_to(
            answer_rates, (planning_depth + 1, BUDGET + 1, STATE_COUNT)
        ).copy()
        options = np.full((BUDGET + 1, STATE_COUNT, len(COSTS)), np.nan)
        options[:, :, ANSWER] = answer_rates
        for depth in range(1, planning_depth + 1):
            for budget in range(1, BUDGET + 1):
                for action in affordable(budget):
                    cost = COSTS[action]
                    candidate = kernel[action] @ values[depth - 1, budget - cost]
                    candidate -= COST_PENALTY * cost
                    values[depth, budget] = np.maximum(values[depth, budget], candidate)
                    if depth == planning_depth:
                        options[budget, :, action] = candidate
        self._options = options

    def decide(self, state, budget):
        if type(state) is not int or not 0 <= state < STATE_COUNT:
            raise ValueError("State must be an integer in [0, 63].")
        if type(budget) is not int or not 0 <= budget <= BUDGET:
            raise ValueError("Budget is outside the supported range.")
        scores = self._options[budget, state]
        action = int(np.nanargmax(scores))
        return Decision(action, float(scores[action]), {
            name: float(value) for name, value in zip(NAMES, scores) if np.isfinite(value)
        })
````
