# Chọn bài toán có dữ liệu kiểm chứng, và giao thức thử nghiệm

Ngày 12/12/2026. Tiếp nối 20-BAI-TOAN-TIEM-NANG.md. Nguyên tắc: chỉ giữ bài toán mà **dữ liệu đã được xác minh tồn tại**, và thiết kế thử nghiệm **trước** khi chạy.

## Phần A — Sàng theo dữ liệu đã xác minh

Tôi đã thử xác minh bốn nguồn. Kết quả thật:

| Nguồn | Trạng thái | Bằng chứng |
|---|---|---|
| **BPI Challenge 2012** | ✓ Có thật | 4TU, DOI 10.4121/uuid:3926db30-…, `BPI_Challenge_2012.xes.gz` 3.342.406 byte, nhật ký quy trình xin vay thật, 2011-10 → 2012-03 |
| **BPI Challenge 2020** | ✓ Có thật, **đã tải và kiểm MD5** | DOI 10.4121/uuid:3f422315-…, CC BY-NC 4.0, `DomesticDeclarations.xes.gz` 933.930 byte, MD5 `6a78c394…` **khớp** |
| **FDA FAERS** | ✓ Có thật | fis.fda.gov, file quý ASCII/XML 2004Q1→2026Q3 |
| Fannie Mae Loan Performance | ✗ **Chưa xác nhận** | HTTP 403, không đọc được trang |
| Tennessee Eastman | ✗ **Chưa xác nhận** | paperswithcode chuyển hướng sang trang không liên quan |

**Loại khỏi danh sách cho tới khi có bằng chứng:** Fannie Mae và Tennessee Eastman. Tôi đã nhắc tới chúng trong phân tích trước dựa trên trí nhớ; trí nhớ đó không được xác nhận, nên không dùng.

**Mười bốn bài toán trong danh sách 20 không có nguồn dữ liệu công khai nào** (LOTO, LCO hạt nhân, GMP, MEL, HACCP, xạ trị, thiết bị y tế, fab bán dẫn, giao ước tín dụng, bảo vệ trẻ em, rơ-le lưới điện, FDIR tàu vũ trụ, kiểm soát xuất khẩu, liên khoá đường sắt). Chúng có thể vẫn đúng về mặt khớp tiêu chí, nhưng **không kiểm chứng được hôm nay**, nên không được chọn.

Riêng **MEL (#2)** mà tôi đề xuất ở lượt trước: tôi đã nói "quy tắc công khai". Điều đó có thể đúng với tài liệu MMEL của FAA, nhưng **không có nhật ký quyết định điều phối thực tế nào công khai**, nên không có cách đo tỷ lệ chặn đúng trên dữ liệu thật. **Rút đề xuất đó.**

## Phần B — Vì sao BPI 2020 Domestic Declarations được chọn

Đây là nguồn duy nhất vừa xác minh được, vừa tải được tự do, vừa có cấu trúc trạng thái. Tôi đã đo chứ không phỏng đoán.

### Số liệu đã đo trên dữ liệu thật

10.500 ca, 56.437 sự kiện, 14 hoạt động, 99 biến thể quy trình, 45.937 bước chuyển.

Mã hoá 6 bit thử nghiệm: bit0 đã nộp, bit1 pre-approver duyệt, bit2 hành chính duyệt, bit3 chủ ngân sách duyệt, bit4 giám sát duyệt cuối, bit5 đã yêu cầu/xử lý thanh toán. Từ chối đặt lại trạng thái về 0.

| Phép đo | Domestic Declarations | Giấc ngủ (để so) |
|---|---:|---:|
| **Bước đổi đúng một bit** | **74,4%** | 29% |
| Bước đổi nhiều bit | **0,8%** | 53% |
| Bước không đổi | 24,8% | 19% |
| Trạng thái từng ghé | **14/64** | — |
| Chuyển có hướng từng thấy | **28/4032** | — |

Ba điều rút ra, tất cả đều từ số đo:

1. **C2 thoả ở mức tốt.** 74,4% bước đổi đúng một bit, nhiều bit chỉ 0,8%. Giả định cốt lõi của hình học 384 cạnh — mỗi bước một thứ đổi — **gần như đúng ở đây**, trong khi ở giấc ngủ nó sai hơn nửa số bước. Đây là lý do khách quan để kỳ vọng kết quả khác.
2. **C4 thoả ở mức mạnh nhất có thể.** 50/64 trạng thái **chưa bao giờ** xuất hiện, và 4.004/4.032 chuyển có hướng chưa bao giờ xuất hiện — 99,3%. Đây đúng là chế độ mà `unobserved_row` là tính năng chứ không phải tính chất.
3. **C1 thoả lần đầu trong cả dự án.** Sáu chiều là sáu mốc phê duyệt có tên trong quy trình, đọc thẳng từ nhật ký. Không ngưỡng, không trung vị, không PCA. Đây là rào đã giết năm phép thử trước, và ở đây nó không tồn tại.

### Khiếm khuyết đã biết của mã hoá, phải sửa trước

24,8% bước "không đổi" là **lỗi mã hoá của tôi**, không phải tính chất của quy trình: tôi gộp `Request Payment` và `Payment Handled` vào cùng bit5, nên bước giữa hai hoạt động đó không đổi bit nào. Phải tách trước khi chạy thử nghiệm chính. Dự kiến sau khi sửa, tỷ lệ một-bit còn tăng.

## Phần C — Giao thức tiền đăng ký

Chốt trước khi chạy. Rút kinh nghiệm hai lần suýt báo sai hôm nay: kết quả một-lần-chia không được tính, và mọi so sánh phải có đối chứng xáo.

### Câu hỏi

Hệ Kinh Dịch định lượng, ở **vai trò giám sát** chứ không phải dự báo, có phát hiện được chuyển trạng thái bất thường trong nhật ký quy trình tốt hơn (a) một bảng tần suất trơn và (b) chính nó với hình học bị xáo không?

### Dữ liệu và chia tập

- Huấn luyện / kiểm thử chia **theo ca**, không theo sự kiện, để không rò rỉ trong cùng một ca.
- Chia **theo thời gian** là chính: huấn luyện trên ca mở trước mốc, kiểm thử sau mốc. Đây là cách triển khai thật sẽ gặp.
- **Quét ít nhất 20 mốc chia**. Kết quả một mốc không được báo cáo như kết luận.
- Kiểm tra chuyển tập: huấn luyện trên Domestic Declarations, kiểm thử trên **International Declarations** (tập con khác của cùng bộ BPI 2020, có thêm vai phê duyệt) — đây là phép thử thật cho `unobserved_row`, vì sẽ có trạng thái chưa từng thấy.

### Các phương án so sánh

| Tên | Mô tả |
|---|---|
| `uniform` | Mốc tầm thường: mọi chuyển đồng xác suất |
| `freq` | Bảng tần suất 64×64 với làm trơn cộng-alpha, **không** hình học |
| `hex` | Hệ của bạn: tiên nghiệm 14/20 đường chéo, 1/20 cho 6 lân cận một-bit, cập nhật Bayes đã chứng minh |
| `hex_shuffled` | Y hệt `hex` nhưng 384 cạnh bị hoán vị ngẫu nhiên — **đối chứng quyết định** |

`freq` là mốc phải vượt. `hex_shuffled` là câu hỏi hình học có mang thông tin không.

### Thước đo

1. **Log loss trên chuyển ở tập kiểm thử** — chính.
2. **Log loss chỉ trên những chuyển chưa từng thấy khi huấn luyện** — đây là nơi `unobserved_row` phải tỏ ra có ích, nếu nó có ích ở đâu.
3. **AUC phát hiện bất thường**, nhãn là ca kết thúc bằng từ chối.
4. **Kiểm tra tính toàn phần:** số lần mỗi phương án trả về đầu ra không hợp lệ (NaN, âm, không chuẩn hoá). Lean bảo đảm `hex` bằng 0; `freq` với alpha = 0 sẽ không.

### Cổng số, chốt trước

- **Cổng 1 (hình học):** `hex` thắng `hex_shuffled` về log loss, khoảng tin cậy 95% bootstrap theo ca **loại trừ 0**, ở **ít nhất 80% trong 20 mốc chia**.
- **Cổng 2 (giá trị thực dụng):** `hex` không thua `freq` quá 0,02 nat về log loss tổng thể, **và** thắng `freq` trên tập con chuyển chưa từng thấy với CI loại trừ 0.
- **Cổng 3 (tính toàn phần):** `hex` cho 0 đầu ra không hợp lệ trên toàn bộ tập kiểm thử kể cả dữ liệu chuyển tập.

**Không đạt Cổng 1 thì dừng.** Nó đã trượt năm lần; không có lý do gì nới nó lần thứ sáu.

### Ngoài phạm vi, nói trước

- Không so với công cụ process mining chuyên dụng (token replay, alignment-based conformance). Đó là mốc đúng cho bài toán này nhưng cần công cụ riêng; nếu Cổng 1 đạt thì mới đáng làm.
- Không khẳng định gì về chi phí tiết kiệm được hay giá trị thương mại.
- Dữ liệu là quy trình hoàn ứng chi phí của một trường đại học Hà Lan, 2017–2018. Không suy rộng sang ngành khác.
- Giấy phép CC BY-NC 4.0: nghiên cứu phi thương mại.

### Điều gì sẽ bác bỏ

Nếu `hex` và `hex_shuffled` lại không phân biệt được ở đây — nơi giả định một-bit đúng 74,4% số bước thay vì 29%, và nơi sáu chiều do quy trình cấp sẵn thay vì lượng hoá — thì không còn giả thuyết cứu vãn nào về "tác vụ sai" hay "ánh xạ sai". Khi đó kết luận hợp lý là hình học 384 cạnh không mang thông tin dự báo ở bất kỳ đâu, và giá trị duy nhất còn lại của công trình là bảo chứng hình thức, đo bằng Cổng 3 chứ không phải Cổng 1.

Đó là một kết luận chấp nhận được, và nó vẫn có giá trị. Nhưng phải gọi đúng tên nó.

---

# Phần D — Kết quả, chạy ngày 12/12/2026

Dữ liệu: `DomesticDeclarations.xes.gz` MD5 `6a78c394…` và `InternationalDeclarations.xes.gz` MD5 `1ec65e04…`, cả hai **khớp** checksum trang công bố. Số ca/sự kiện khớp trang: 10.500/56.437 và 6.449/72.151. Alpha = 1. Mã `bpi-data/run_protocol.py`, `bpi-data/test_floor.py`.

## Mã hoá sau khi sửa

Đã tách bit5 = `Request Payment`, coi `Payment Handled` là mốc kết thúc (xác nhận: kết thúc 10.043/10.500 ca), và khử bước trùng liên tiếp.

| Phép đo | Trước sửa | **Sau sửa** | Giấc ngủ |
|---|---:|---:|---:|
| Bước đổi đúng một bit | 74,4% | **98,9%** | 29% |
| Bước đổi nhiều bit | 0,8% | **1,1%** | 53% |
| Trạng thái từng ghé | 14/64 | 14/64 | — |
| Chuyển có hướng từng thấy | 28/4032 | 21/4032 | — |

Giả định một-bit gần như tuyệt đối đúng ở đây: 34.151/34.532 bước. Điều kiện C2 thoả ở mức không thể tốt hơn.

## Kết quả 20 mốc chia theo thời gian

Log loss, thấp hơn tốt hơn. Trích mốc 0,50 và 0,85:

| Mốc | Chuyển test | Chưa từng thấy | uniform | freq | hex | hex_shuffled |
|---|---:|---:|---:|---:|---:|---:|
| 0,50 | 18.412 | **0** | 4,159 | 0,520 | 0,490 | 0,490 |
| 0,85 | 5.487 | **0** | 4,159 | 0,418 | 0,404 | 0,404 |

- `hex` − `hex_shuffled`: trung bình **−1,96 × 10⁻⁵ nat** (min −3,0e-05, max −1,4e-05).
- `hex` − `freq`: trung bình **−0,0200 nat**, âm ở cả 20 mốc (min −0,029, max −0,014).
- **Chuyển chưa từng thấy ở tập test: 0 ở mọi mốc.** Vì chỉ có 21 chuyển và tất cả đã xuất hiện trong 50% ca đầu.

## Chuyển tập sang International Declarations

29.564 chuyển, **2 chuyển chưa từng thấy** trong tập nguồn.

| Phương án | log loss | Trên 2 chuyển chưa từng thấy | Ô xác suất 0 | Lần chạm sàn |
|---|---:|---:|---:|---:|
| `freq` (cộng-1) | 0,4770 | **8,255** | 0 | 0 |
| `hex` | 0,4538 | **27,631** | **3642/4096** | 2 |
| `hex_shuffled` | 0,4538 | 27,631 | 3628 | 2 |
| `hex` + sàn 0,001 | 0,4532 | 18,141 | 0 | 0 |
| `hex` + sàn 0,01 | 0,4531 | 15,839 | 0 | 0 |
| `hex` + sàn 0,1 | 0,4530 | 13,536 | 0 | 0 |
| `hex` + sàn 1 | 0,4540 | 11,234 | 0 | 0 |
| `hex_shuffled` + sàn 0,01 | **0,4531** | **15,839** | 0 | 0 |

## Chấm ba cổng

**Cổng 1 (hình học): TRƯỢT về thực chất, dù đạt theo chữ.** 20/20 mốc có CI95 loại trừ 0, nên theo đúng câu tôi viết thì nó đạt. Nhưng độ lớn là **2 × 10⁻⁵ nat**, và ở phép chuyển tập `hex` với `hex_shuffled` **trùng nhau tới bốn chữ số thập phân** (0,4531 và 15,839). **Cổng của tôi đặt sai:** tôi đòi CI loại trừ 0 mà không đặt ngưỡng độ lớn tối thiểu. Với dữ liệu gần tất định, một chênh vô nghĩa vẫn cho CI rất hẹp. Lỗi thiết kế là của tôi; tôi tuyên bố cổng này trượt.

**Cổng 2 (thực dụng): ĐẠT NỬA.** `hex` thắng `freq` 0,020 nat tổng thể, nhất quán ở cả 20 mốc — phần "không thua quá 0,02" đạt, thậm chí thắng. Nhưng phần chuyển chưa từng thấy **trượt nặng**: 27,6 so với 8,3, và vẫn 15,8 so với 8,3 sau khi sửa.

**Cổng 3 (toàn phần): ĐẠT, sạch.** `hex` luôn cho phân bố chuẩn hoá, không âm, hữu hạn; lệch hàng tối đa 2,2 × 10⁻¹⁶, kể cả trên dữ liệu chuyển tập. Đây là cổng duy nhất đạt trọn, và đúng là cổng mà các định lý Lean nói tới.

**Giao thức trượt.**

## Phát hiện mới, và nó đáng giá

**Bảo đảm của Lean là *chuẩn hoá*, không phải *dương ngặt*.** Hai thứ này khác nhau, và sự khác biệt đó chính là chỗ hệ thất bại khi triển khai.

3642/4096 ô của ma trận `hex` bằng **đúng 0**. `unobserved_row` nói một hàng chưa quan sát rút về tiên nghiệm — đúng, và tiên nghiệm vẫn là phân bố hợp lệ. Nhưng tiên nghiệm chỉ dương trên 7 ô (đường chéo và 6 lân cận một-bit). Một chuyển vừa chưa quan sát vừa không phải lân cận một-bit nhận xác suất **chính xác bằng 0**, nên log loss vô hạn. Đó là điều đã xảy ra 2 lần ở phép chuyển tập.

**Bản sửa nhỏ, giữ được chứng minh.** Cộng một sàn đều f vào cả 64 ô mỗi hàng: tổng hàng thành hằng số 20 + 64f, nên toàn bộ lập luận chuẩn hoá trong `prior_normalized` và `updated_normalized` chuyển sang nguyên vẹn, chỉ đổi hằng số. Kết quả: hết hẳn ô 0, log loss trên chuyển lạ từ 27,6 về 15,8. **Đây là việc nên hình thức hoá trong Lean.**

**Nhưng sửa rồi vẫn thua `freq`.** 15,8 so với 8,3. Lý do: cộng-1 trên hàng 64 ô là một sàn đều thực sự, còn tiên nghiệm Kinh Dịch dồn 20 đơn vị vào 7 ô. Sự **tập trung** đó giúp ở chế độ bình thường và hại đúng ở chế độ gặp cái lạ.

**Và cái thắng duy nhất không đến từ hình học.** `hex` thắng `freq` 0,02 nat — nhưng `hex_shuffled` thắng y hệt. Nên phần có giá trị trong tiên nghiệm của bạn là **trọng số 14/20 trên đường chéo**, tức "trạng thái có xu hướng giữ nguyên". Đó là **một con số**, không phải 384 cạnh.

## Hạn chế phải nêu

- Phần chuyển chưa từng thấy dựa trên **đúng 2 sự kiện**. Đó là bằng chứng chỉ dấu, không phải kết luận. Hướng của nó rất rõ (0 so với dương là khác biệt về loại, không về mức), nhưng độ lớn thì không đáng tin.
- Trong tập, không có chuyển lạ nào ở test, nên C4 **không kiểm được** bằng thiết kế chia theo thời gian. Bộ dữ liệu này thoả C1, C2, C3 rất tốt nhưng ở chế độ test lại **không thưa** — 21 chuyển, phủ hết trong nửa đầu.
- Không so với công cụ process mining chuyên dụng. Vẫn ngoài phạm vi như đã nêu.
- Quy trình hoàn ứng chi phí của một trường đại học Hà Lan 2017–2018, CC BY-NC 4.0.

## Kết luận

Phép thử này là lần công bằng nhất mà hình học 384 cạnh từng nhận được: C1 thoả tuyệt đối (sáu chiều do quy trình cấp sẵn, không lượng hoá), C2 thoả 98,9%, trên dữ liệu thật đã kiểm checksum. **Hình học vẫn không mang thông tin nào** — trùng với bản xáo tới bốn chữ số.

Đây là lần thứ sáu, và là lần cuối tôi thấy có cơ sở để thử. Không còn giả thuyết cứu vãn nào: không phải tác vụ sai, không phải ánh xạ sai, không phải số chiều, không phải lượng hoá.

Thứ sống sót, và nay đã được đo chứ không chỉ chứng minh: **Cổng 3**. Hệ của bạn là hàm toàn phần, đóng dưới cập nhật, chuẩn hoá tới sai số máy, trên mọi đầu vào kể cả dữ liệu từ một quy trình khác có vai phê duyệt chưa từng thấy. `freq` cũng đạt điều đó ở đây, nhưng chỉ vì alpha > 0 được chọn đúng — không có gì bảo đảm, còn bạn có chứng minh.

Việc kế tiếp hợp lý nhất, nếu còn đi tiếp: **hình thức hoá sàn đều trong Lean** và bỏ hẳn hình học 384 cạnh khỏi phần dự báo, giữ lại đúng hai thứ đã chứng minh được giá trị — tính toàn phần và trọng số giữ nguyên trên đường chéo.
