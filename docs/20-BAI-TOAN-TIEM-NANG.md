# 20 bài toán tiềm năng cho Kinh Dịch định lượng

Ngày 12/12/2026. Căn cứ: sáu tiêu chí rút ra từ năm phép thử trong DOI-CHIEU-KINHDICH-UNIVERSALBRAIN.md.

**Cảnh báo phạm vi: không bài toán nào dưới đây đã được kiểm tra thực nghiệm.** Đây là suy luận thiết kế từ các định lý Lean, không phải kết quả. Các nhận định về chi phí và hiện trạng ngành là hiểu biết chung của tôi, chưa được xác minh bằng khảo sát thị trường trong buổi làm việc này. Hãy đọc như danh sách ứng viên để sàng tiếp, không phải kết luận.

## Sáu tiêu chí chấm

| Mã | Tiêu chí | Vì sao |
|---|---|---|
| C1 | Sáu chiều nhị phân **do bài toán cấp sẵn**, không phải lượng hoá từ đại lượng liên tục | Thất bại nặng nhất hôm nay: lượng hoá 6 hào từ embedding |
| C2 | Chuyển **một-bit-mỗi-lần** là bắt buộc về vật lý hoặc pháp lý | Giấc ngủ đổi nhiều bit ở 374/705 bước |
| C3 | Không gian trạng thái **nhỏ, rời rạc nội tại**, ≤ 64 | Trần cứng của kiến trúc |
| C4 | Dữ liệu **thưa**, nhiều trạng thái chưa từng quan sát | `unobserved_row` chỉ là tính năng khi thiếu dữ liệu |
| C5 | Phải **giải trình** cho một người cụ thể có thẩm quyền | Khả năng đọc hiểu chỉ quy ra tiền ở đây |
| C6 | Sai mà tự tin **tốn kém hơn nhiều** so với mơ hồ | Quyết định vai trò giám sát thay vì dự báo |

Thang: ✓ đạt rõ, ~ đạt một phần, ✗ trượt.

## Bảng 20 bài toán

| # | Bài toán | C1 | C2 | C3 | C4 | C5 | C6 | Điểm | Hiện trạng chi phí |
|---:|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|---|
| 1 | Tuân thủ Technical Specification / LCO nhà máy điện hạt nhân | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 6 | Rà soát thủ công, phạt rất nặng, trạng thái tổ hợp hiếm |
| 2 | Khả năng điều phối máy bay theo MEL/CDL | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 6 | Tra bảng thủ công tại cửa, chậm chuyến tốn ~10k USD/giờ |
| 3 | Khoá/treo thẻ năng lượng (LOTO) và giấy phép làm việc | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 6 | Giấy tờ thủ công; vi phạm trình tự gây tai nạn chết người |
| 4 | Vòng đời báo động công nghiệp theo ISA-18.2 / EEMUA 191 | ✓ | ✓ | ✓ | ~ | ✓ | ✓ | 5,5 | Chứng nhận thủ công; bão báo động là vấn đề kinh niên chưa giải |
| 5 | Tuân thủ trình tự tịch biên / xử lý nợ (CFPB) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 6 | Phạt hàng trăm triệu USD vì sai trình tự; kiểm tra thủ công |
| 6 | Trích xuất tuân thủ gói nhiễm khuẩn huyết SEP-1 | ✓ | ~ | ✓ | ✓ | ✓ | ✓ | 5,5 | Trích xuất hồ sơ thủ công, rất đắt, là gánh nặng nổi tiếng |
| 7 | Xuất xưởng lô dược phẩm GMP và xử lý sai lệch | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 6 | QA thủ công; một lô hỏng mất hàng triệu USD |
| 8 | Xác định phân loại kiểm soát xuất khẩu (ECCN/giấy phép) | ✓ | ~ | ✓ | ✓ | ✓ | ✓ | 5,5 | Tư vấn pháp lý đắt; tổ hợp hiếm xử lý kém |
| 9 | Leo thang hồ sơ AML/KYC | ✓ | ✓ | ✓ | ~ | ✓ | ✓ | 5,5 | Rà soát thủ công quy mô lớn; báo giả ~95% |
| 10 | Điểm kiểm soát tới hạn HACCP an toàn thực phẩm | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 6 | Nhật ký giấy; thu hồi sản phẩm cực đắt |
| 11 | Sàng lọc đủ điều kiện tham gia thử nghiệm lâm sàng | ✓ | ~ | ~ | ✓ | ✓ | ~ | 4,5 | Sàng lọc thủ công là nút thắt lớn nhất của thử nghiệm |
| 12 | FDIR và chuyển chế độ tàu vũ trụ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 6 | Kiểm chứng hình thức tốn hàng triệu USD mỗi nhiệm vụ |
| 13 | QA kế hoạch xạ trị theo danh mục kiểm | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 6 | Vật lý y học kiểm thủ công; sai sót gây chết người |
| 14 | Trạng thái chế độ phần mềm thiết bị y tế (IEC 62304) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 6 | Chứng minh độ phủ trạng thái cho FDA rất tốn |
| 15 | Phối hợp rơ-le bảo vệ lưới điện | ✓ | ~ | ✓ | ✓ | ✓ | ✓ | 5,5 | Nghiên cứu phối hợp thủ công; mất điện lan truyền |
| 16 | Trạng thái giao ước hợp đồng tín dụng | ✓ | ✓ | ✓ | ✓ | ✓ | ~ | 5,5 | Theo dõi thủ công bởi luật sư, rất đắt |
| 17 | Đủ điều kiện xuất xưởng / qualification thiết bị fab bán dẫn | ✓ | ✓ | ✓ | ✓ | ~ | ✓ | 5,5 | Dừng máy tốn ~1 triệu USD/giờ ở nút tiên tiến |
| 18 | Trình tự quyết định hồ sơ bảo vệ trẻ em | ✓ | ~ | ✓ | ✓ | ✓ | ✓ | 5,5 | Quyết định gây tranh cãi, kiện tụng, cần giải trình tuyệt đối |
| 19 | Phân định ưu tiên hồ sơ cảnh giác dược | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 6 | Phân loại thủ công theo thời hạn quy định rất đắt |
| 20 | Thiết lập lộ tuyến liên khoá đường sắt | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | 6 | **Đã có kiểm chứng hình thức** — xem ghi chú |

## Năm bài toán đáng theo đuổi nhất, và vì sao

### 1. Khả năng điều phối máy bay theo MEL (#2)

Danh mục thiết bị tối thiểu: mỗi hạng mục **hoạt động hoặc hỏng** — đây là dữ liệu đầu vào, không phải thứ phải lượng hoá. C1 đạt tuyệt đối. Tính hợp pháp của chuyến bay là hàm của **tổ hợp**, và tổ hợp hiếm chính là chỗ bảng tra thất bại. Hỏng hóc xảy ra từng cái một theo thời gian, nên C2 đạt. `unobserved_row` trả lời đúng câu "tổ hợp này chưa có tiền lệ thì điều phối thế nào" — câu mà hiện nay phải gọi điện cho phòng kỹ thuật và làm chậm chuyến.

Vì sao chi phí cao: một giờ chậm chuyến của máy bay thân hẹp tốn khoảng 10.000 USD, và quyết định đang do con người tra bảng tại cửa ra máy bay.

### 2. LOTO và giấy phép làm việc (#3)

Các điểm cô lập năng lượng: mỗi cái **đã khoá hoặc chưa**. Trình tự cô lập là bắt buộc về mặt vật lý — không được mở van B trước khi khoá nguồn A. C1 và C2 đạt theo nghĩa mạnh nhất trong cả danh sách. Và đây là lĩnh vực mà sai trình tự giết người, nên C6 không cần tranh luận.

Hiện trạng: phần lớn vẫn là biểu mẫu giấy và chữ ký.

### 3. Technical Specification / LCO hạt nhân (#1)

Thiết bị **vận hành được hoặc không**, mỗi tổ hợp kích hoạt một Action Statement với giới hạn thời gian, và trình tự do quy định ấn định. Trạng thái tổ hợp hiếm là chính thứ mà cơ quan quản lý quan tâm nhất. Đây có lẽ là bài toán mà `unobserved_row` đáng tiền nhất trong toàn bộ danh sách.

Rào: rào gia nhập ngành này cực cao, chu kỳ bán hàng tính bằng năm.

### 4. Xuất xưởng lô dược phẩm GMP (#7)

Điều kiện xuất xưởng nhị phân, trình tự duyệt theo cấp do quy định, kiểm toán viên đòi giải trình từng bước, và một lô bị giữ nhầm hoặc thả nhầm đều tốn hàng triệu. Đạt cả sáu.

### 5. Trình tự xử lý nợ / tịch biên (#5)

Luật Mỹ (CFPB) quy định trình tự chặt: phải gửi thông báo nào trước, chờ bao lâu, mới được bước tiếp. Vi phạm trình tự đã khiến các tổ chức dịch vụ nợ bị phạt hàng trăm triệu USD. Mỗi điều kiện nhị phân, chuyển một bước mỗi lần **vì luật bắt thế**, và toà đòi giải trình chính xác chuỗi trạng thái.

## Ba ghi chú trung thực

**Về #20, liên khoá đường sắt.** Ngành này **đã** dùng kiểm chứng hình thức (model checking) từ lâu, nên đây không phải bài toán "chưa giải được". Điểm bạn có thể thêm là **tầng Bayes** — ước lượng xác suất một chuyển phi pháp sẽ bị thử, chứ không chỉ chứng minh nó bị cấm. Đó là thứ model checking không làm. Tôi giữ nó trong danh sách vì lý do đó, không phải vì nó chưa được giải.

**Về trần 6 chiều.** Nhiều bài toán trên có hơn 6 điều kiện. Khi đó phải phân rã theo tầng, mỗi tầng một quẻ 6 hào — việc này **chưa được hình thức hoá** trong Lean của bạn và là công việc thật phải làm trước. Các bài toán tôi xếp cao là những bài mà 6 chiều là tự nhiên hoặc phân rã dễ.

**Về C1 ở nhóm y tế.** Các bài #6, #11, #13, #19 có điều kiện nhị phân thật, nhưng nhiều điều kiện đó lại **suy ra từ ngưỡng trên đại lượng liên tục** (lactate > 2, huyết áp < 90). Đó là lượng hoá — đúng cái đã giết phép thử giấc ngủ. Khác biệt cứu vãn: ở đây **ngưỡng do quy định ấn định**, không do bạn chọn bằng trung vị huấn luyện. Phải giữ đúng nguyên tắc đó, nếu không sẽ lặp lại thất bại cũ.

## Bước kế tiếp đề xuất

Chọn **một** bài, dựng nguyên mẫu ở vai trò **giám sát** chứ không phải dự báo: cho hệ nhận chuỗi trạng thái và trả về hợp lệ / phi pháp / chưa từng thấy, chấm bằng tỷ lệ chặn đúng và tỷ lệ báo giả.

Tôi đề xuất **#2 MEL** để thử trước, vì: C1 đạt tuyệt đối nên không vướng rào lượng hoá; dữ liệu quy tắc công khai; không cần quan hệ ngành để dựng nguyên mẫu; và kết quả nhìn thấy ngay bằng số tiền chậm chuyến tránh được.
