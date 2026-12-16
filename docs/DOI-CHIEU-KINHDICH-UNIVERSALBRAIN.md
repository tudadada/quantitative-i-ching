# Đối chiếu Kinh Dịch định lượng (Lean 4) với Universal Brain

Ngày 12/12/2026. Phạm vi: đọc repo facebookresearch/universal-brain và toàn bộ nguyên mẫu đã có trong `E:\Project G\1. Duythuc`. Không sửa mã hay dữ liệu hiện có.

## 1. Universal Brain là gì

Nguồn: README của repo (1 commit trên main) và BibTeX `banville2026universal`, "Universal Brain Model: A unified architecture to scale with human brain activity", ~30 tác giả, Hubert Banville đầu, Jean-Rémi King cuối. Không thấy link arXiv; PDF trong repo không đọc được qua web.

- Một foundation model cho **năm thiết bị đo**: EEG, MEG, iEEG, fMRI, fNIRS.
- Mỗi thiết bị có **lớp chiếu đầu vào riêng**, sau đó một **encoder transformer dùng chung** đọc token.
- Token hóa: mỗi token = một đoạn ngắn của **một kênh** (EEG/MEG 0,5 s; fMRI/fNIRS 2 s), kèm toạ độ không gian (MNI305 cho EEG, vị trí + hướng + loại cảm biến cho MEG, parcel Glasser cho fMRI).
- Tiền huấn luyện 113k giờ, hai mục tiêu: **tái tạo tín hiệu bị mask** và **dự đoán đặc trưng kích thích** (Llama-3.2-3B 3072 + w2v-BERT 1024 + DINOv2-large 1024 = 5120 chiều).
- Kích cỡ: xtiny 1,6M → base 85M (width 768) → large 308M (sắp có).
- Đánh giá: NeuralBench, 74 tác vụ.
- Giấy phép: mã MIT, **trọng số CC BY-NC 4.0 (phi thương mại)**.

Điểm quan trọng cho câu hỏi của bạn: **không có cấu trúc ký hiệu, không mã rời rạc, không quantization, không chuyển trạng thái tường minh, không chứng minh hình thức** ở bất cứ đâu trong README. Đầu ra là embedding liên tục 768 chiều.

## 2. Kinh Dịch định lượng của bạn, phần đã hình thức hóa

Lean 4.19.0 đã chấp nhận, trong `Lean4-Kinh-Dich-Pilot` và `Universal-Brain-Lean-Bridge`:

| Đối tượng | Hình thức hóa | Đã chứng minh |
|---|---|---|
| Quẻ | `Hexagram := Fin 6 → Bool` | — |
| Hào động | `flip q i` | `flip_twice`, `flip_commutes` |
| Mã hóa 0–63 | `decode`/`encode`, hào 1 là bit thấp | khớp 384/384 với `_prior()` của V6 |
| Ma trận tiên nghiệm | `priorUnits`, mẫu số chung 20 | `prior_normalized` cho đủ 64 hàng |
| Cập nhật Bayes | `numerator`/`denominator` với alpha = A/B | `updated_normalized`, `denominator_positive`, `unobserved_row` |
| Mạng 384 cạnh | `HexNetwork.lean`, suy giảm 13/20 | 64 hàng × 6 đích hợp lệ, khác nhau, khác gốc |

Đối chiếu số: ma trận chuyển 110.592/110.592 ô khớp V6, sai số tối đa 1,11e-16. Bảng 384 cạnh Lean xuất ra khớp hoàn toàn với Python.

Đây là tài sản thật, và nó là **thứ Universal Brain hoàn toàn không có**.

## 3. Ba cơ chế bổ sung khả thi, và trạng thái thực nghiệm hiện tại

### 3a. Đặc trưng trạng thái rời rạc lấy cảm hứng Kinh Dịch
`Universal-Brain-State-Decoder`: 3 hoặc 6 cờ nhị phân (bất định bộ phân loại, độ đổi vector, khoảng cách hai xác suất cao nhất, độ lớn vector) → tối đa 8 hoặc 64 trạng thái, cộng xác suất chuyển.
Kết quả mô phỏng: Macro-F1 toàn tập 0,7663 → 0,7673. **Cổng cải thiện không đạt.** F1 tại lần chuyển = 0 ở cả bốn phương án — nhưng bộ sinh mô phỏng cố tình không đặt tín hiệu đi trước lần chuyển, nên con số này kiểm tra quy trình, không đo chất lượng.

### 3b. Mạng lan truyền 384 cạnh
`Universal-Brain-Hex-Network` + `Universal-Brain-Lean-Bridge`. Trên **EEG thật** (Sleep-EDF, 15 người, đêm 1, hai giờ đầu, 3.599 epoch, đặc trưng phổ chứ không phải embedding Meta):

| Phương án | log loss ↓ | F1 tại lần chuyển |
|---|---:|---:|
| Chỉ trạng thái | **0,849** | 0,324 |
| + cạnh cuối | 0,942 | 0,324 |
| + mạng 384 | 1,468 | 0,334 |
| + mạng xáo liên kết | 1,705 | 0,388 |

Đọc đúng hai chiều: mạng **đúng hình học** tốt hơn mạng **xáo** rõ rệt (delta log loss −0,237) — tức hình học 384 cạnh mang thông tin thật, không phải nhiễu ngẫu nhiên. Nhưng cả hai đều **tệ hơn mốc đơn giản** (delta so với cạnh cuối +0,526, CI95 [+0,186; +0,953]). Chỉ 3 người ở tập kiểm tra.

### 3c. Bộ nhớ Duy Thức (chủng tử, bão hòa)
`Universal-Brain-Duy-Thuc`: EMA có hệ số (1 − trạng thái) để giảm ghi khi gần bão hòa. Chênh với EMA thuần = 0, khoảng ghép cặp [0; 0]. **Không đạt.**

### 3d. Thứ tự đường đi có quan trọng không
`Hex-Path-Order-Audit`: đổi thứ tự cạnh bằng đường Euler hợp lệ, giữ nguyên đầu/cuối/bước cuối/số lần mỗi cạnh. Chênh log loss −0,097 và +0,052, cả hai CI95 cắt 0. **Không đạt.** Tức hiện tại mạng chưa thực sự dùng thông tin thứ tự — nó gần như chỉ dùng histogram cạnh.

## 4. Trả lời câu hỏi của bạn

**Tương tự?** Không. Hai hệ ở hai tầng khác nhau. Universal Brain là bộ mã hóa biểu diễn liên tục, đa thiết bị, học từ 113k giờ dữ liệu. Kinh Dịch định lượng của bạn là **đại số trạng thái rời rạc có chứng minh hình thức** trên 64 trạng thái / 384 cạnh. Không có chồng lấn về mục tiêu, dữ liệu, hay phương pháp.

**Bổ sung?** Về mặt kiến trúc thì khớp sạch, và đó là lý do bạn đã dựng được cầu nối: Universal Brain cho embedding → lượng hóa thành cờ nhị phân → quẻ → mạng chuyển đã chứng minh trong Lean. Nhưng về mặt **bằng chứng thực nghiệm, hiện chưa có gì đạt**. Bốn pha, bốn lần không đạt tiêu chí tiền đăng ký. Kết quả tích cực duy nhất là *đúng hình học thắng xáo hình học*, và nó vẫn thua mốc không lan truyền.

Ba nguyên nhân có thể, theo thứ tự tôi thấy đáng nghi nhất:

1. **Chưa chạy encoder Meta thật.** Toàn bộ số trên EEG thật đang dùng đặc trưng phổ 6 băng × 2 kênh. Giả thuyết cốt lõi của bạn — rằng 6 toạ độ đầu embedding Universal Brain lượng hóa được thành 6 hào — **chưa từng được kiểm tra**. Đây là lỗ hổng lớn nhất.
2. **Ánh xạ embedding → 6 hào.** Đã đọc `source_decoder.py`: bản Lean-Bridge **không** lấy 6 chiều đầu của embedding (đó là bản Hex-Network cũ). Nó dùng 6 tín hiệu dẫn xuất, ngưỡng tại trung vị huấn luyện: `1 − p_max`, `‖x − prev‖`, `‖prev − old‖`, entropy của p, `1 − (p₁ − p₂)`, `‖x‖`. Tức 6 hào đo **độ bất định và độ biến động của bộ phân loại**, không đo nội dung tín hiệu. Đây là lựa chọn có cơ sở hơn nhiều, nhưng nó khiến quẻ phụ thuộc vào chất lượng probe: probe yếu thì cả 6 hào đều nhiễu.
3. **Tác vụ sai.** Dự báo giai đoạn ngủ epoch kế tiếp bị chi phối bởi quán tính (các đoạn giữ nguyên), nên mốc "chỉ trạng thái" rất mạnh và khó vượt. Kinh Dịch nói về *điểm chuyển*. Nên tìm tác vụ mà bản thân chuyển trạng thái là nhãn, không phải trạng thái.

## 5. Việc nên làm tiếp, thứ tự ưu tiên

1. **Chạy cho được encoder Tiny trên Sleep-EDF.** Checkpoint cục bộ đã có, đã verify SHA (ff11aae...), 194 tensor đủ. Chặn duy nhất là môi trường: cần Python 3.12+ và PyTorch. `embedded312` đã có trong Lean-Bridge — việc này gần xong.
2. **Thay ánh xạ 6-chiều-đầu bằng ánh xạ có cơ sở.** Chọn 6 chiều theo thông tin tương hỗ với nhãn trên tập huấn luyện, ngưỡng tại trung vị huấn luyện. Giữ nguyên mọi thứ khác để so được với báo cáo cũ.
3. **Đổi tác vụ sang dự báo chuyển.** Nhãn nhị phân "có chuyển giai đoạn trong N epoch tới". Khi đó mốc quán tính không còn miễn phí.
4. Chỉ sau khi có một trong ba cái trên cho kết quả dương mới mở rộng cohort và dùng NeuralBench để so trực tiếp.

Lưu ý giấy phép: trọng số CC BY-NC 4.0. Mọi thứ dùng checkpoint Meta hiện chỉ được ở phạm vi nghiên cứu phi thương mại.

---

# Phần bổ sung 12/12/2026 — đã chạy encoder Meta thật

Lỗ hổng lớn nhất ở mục 4 đã được bịt. Dưới đây là lần đầu giả thuyết cốt lõi được kiểm tra trên embedding Universal Brain thật, không phải đặc trưng phổ.

## Thiết lập

- Checkpoint Tiny cục bộ, `weights_sha256 = 742cbbc2204b4439769296f3aa5e1081d295b8fcfd74ca369e690f3f6d9f100b`, 194 tensor.
- Sleep-EDF, 15 người, đêm 1, hai giờ đầu. Trích **3.569/3.599 epoch**, embedding **192 chiều**. Bỏ 30 epoch (2 đầu mỗi bản ghi) vì thiếu lịch sử, bỏ hẳn không đệm.
- Hình học 384 cạnh do Lean 4.19.0 xuất và `bridge.py` đối chiếu: 384 cạnh, 384 phân bố xung, khớp hết.
- Split 9/3/3 người, 705 cửa sổ kiểm tra, 102 lần chuyển giai đoạn — cùng cấu hình với đối chứng phổ nên so trực tiếp được.

### Sửa một xung đột thiết kế

Processor EEG của Meta band-pass 0,1–75 Hz; highpass 0,1 Hz cần FIR 33 giây. `extract_eeg.py` chỉ cấp 8 giây để giữ nhân quả, nên processor báo lỗi `filter too long`. Cách giải trong `extract_context.py`: cấp 64 giây tín hiệu **quá khứ** kết thúc tại mốc dự báo, rồi `starts=[56.0], duration=8` để chỉ mã hoá 8 giây cuối. Bộ lọc áp lên toàn raw trước khi cắt cửa sổ (`neuro.py:740`), nên cách này đúng về tiền xử lý và vẫn không có mẫu nào từ epoch đang dự báo hoặc sau đó.

**Sai lệch còn lại, không khắc phục được:** Sleep-EDF lấy mẫu 100 Hz, Nyquist 50 Hz. Lowpass 75 Hz bị hạ về None và notch 50/60 Hz không áp. Đây là lệch so với tiền xử lý lúc tiền huấn luyện.

## Kết quả

Log loss, thấp hơn tốt hơn. Cột "Phổ" là đối chứng cũ 12 đặc trưng.

| Phương án | Phổ (12) | Meta thô (192) | Meta PCA-12 | Meta PCA-24 | Meta PCA-48 |
|---|---:|---:|---:|---:|---:|
| Chỉ trạng thái | 0,849 | 1,499 | **0,730** | 0,783 | 1,395 |
| + cạnh cuối | 0,942 | 1,557 | 0,965 | 1,079 | 1,764 |
| + mạng 384 | 1,468 | 2,215 | 2,086 | 2,383 | 2,804 |
| + mạng xáo | 1,705 | 2,303 | 2,394 | 2,872 | 3,373 |

Macro-F1 và F1 tại lần chuyển của phương án chỉ-trạng-thái: phổ 0,599 / 0,324; Meta PCA-12 **0,674 / 0,375**.

Chênh mạng-đúng trừ mạng-xáo, âm là hình học đúng tốt hơn:

| Đặc trưng | Chênh | CI95 |
|---|---:|---|
| Phổ (12) | −0,237 | — |
| Meta thô (192) | −0,088 | [−0,149; +0,016] |
| Meta PCA-12 | −0,308 | [−0,931; +0,182] |
| Meta PCA-24 | **−0,489** | **[−0,848; −0,058]** |
| Meta PCA-48 | −0,569 | [−1,146; +0,079] |

Thứ tự đường đi, chênh thứ-tự-thật trừ đổi-thứ-tự: Meta thô **+0,351 [+0,333; +0,364]**, PCA-12 −0,104 [−0,390; +0,143], PCA-24 +0,042, PCA-48 −0,225.

**Mọi cổng số đã chốt đều không đạt.**

## Năm điều rút ra

1. **Encoder Meta thực sự mang nhiều tín hiệu hơn đặc trưng phổ.** Ở cùng 12 chiều: log loss 0,730 so với 0,849, Macro-F1 0,674 so với 0,599, F1 tại lần chuyển 0,375 so với 0,324. Tốt hơn trên cả ba thước đo. Đây là kết quả dương rõ ràng đầu tiên của toàn bộ chương trình.

2. **Nhưng phải giảm chiều, nếu không embedding tệ hơn phổ.** Bản 192 chiều thô cho 1,499, tệ gần gấp đôi PCA-12. Probe là hồi quy logistic học trên 9 người (~2.100 hàng); 192 chiều quá nhiều. Nếu chỉ so Meta thô với phổ thì sẽ kết luận ngược hẳn. Confound này thật và lớn.

3. **Mạng lan truyền 384 vẫn làm hỏng dự báo, và đặc trưng tốt hơn làm nó hỏng nặng hơn.** Chênh mạng so với cạnh-cuối: phổ +0,526, PCA-12 **+1,122 [+0,658; +1,670]**. CI loại trừ 0 ở mọi mức. Giả thuyết "chỉ cần đặc trưng tốt hơn là mạng sẽ thắng" đã bị bác bỏ trực tiếp.

4. **Hình học 384 cạnh không phải nhiễu.** Mạng đúng thắng mạng xáo ở **cả bốn** bộ đặc trưng, và biên độ tăng đơn điệu theo chất lượng đặc trưng: −0,237 → −0,308 → −0,489 → −0,569. PCA-24 có CI loại trừ 0. Cấu trúc do Lean chứng minh mang thông tin thật về động học giai đoạn ngủ.

5. **Thứ tự đường đi: không có bằng chứng, và một dấu hiệu ngược.** Ở bản 192 chiều, thứ tự thật **tệ hơn** thứ tự đảo, CI [+0,333; +0,364] loại trừ 0. Các mức PCA đều cắt 0. Mạng hiện không dùng được thông tin thứ tự.

## Chẩn đoán và việc tiếp theo

Có một quy luật xuyên suốt bảng: **càng nhiều chiều đặc trưng, log loss càng tệ** — PCA 12 → 24 → 48 cho 0,730 → 0,783 → 1,395, và 192 chiều cho 1,499. Đặc trưng lan truyền là ca nặng nhất của đúng bệnh đó: nó cộng thêm **384 chiều** vào một probe đã quá tải. Điều 3 và điều 4 vì vậy không mâu thuẫn: hình học mang thông tin (điều 4), nhưng cách nạp nó vào mô hình phá hỏng hiệu chuẩn (điều 3).

Suy ra một việc cụ thể, kiểm tra được: **nén đặc trưng lan truyền trước khi dùng, đừng nối thẳng 384 chiều.** Ví dụ chiếu vector lan truyền xuống 3–8 chiều, hoặc chỉ dùng xác suất giai đoạn đã tổng hợp từ mạng thay cho one-hot 384. Nếu điều 4 đúng thì bản nén phải thắng mạng xáo *và* không thua mốc cạnh-cuối.

Hai việc còn lại từ mục 5 cũ vẫn chưa làm: đổi nhãn sang "có chuyển trong N epoch tới", và mở rộng cohort quá 3 người kiểm tra.

---

# Phần bổ sung 2 — phép thử nén đặc trưng lan truyền

Chẩn đoán ở phần trước nói: hình học mang thông tin thật (điều 4), nhưng nối thẳng 384 cột vào probe phá hỏng hiệu chuẩn (điều 3). Phép thử: nén vector lan truyền trước khi nạp, **đối chứng xáo nhận đúng cùng một phép nén, fit trên cùng số hàng**, mọi thứ khác giữ nguyên. Chạy trên embedding Meta PCA-12, tức bộ đặc trưng tốt nhất.

Hai cách nén. `stage`: gộp khối lượng cạnh về 64 trạng thái rồi nhân với bảng trạng thái→giai đoạn fit trên tập huấn luyện, ra 5 chiều. `pca<k>`: PCA xuống k chiều, fit trên tập huấn luyện.

| Nén | Cột | Chỉ trạng thái | + cạnh cuối | + mạng | + mạng xáo | Mạng − xáo, CI95 |
|---|---:|---:|---:|---:|---:|---|
| không nén (384) | 384 | 0,730 | 0,965 | 2,086 | 2,394 | −0,308 [−0,931; +0,182] |
| stage | 5 | 0,730 | 0,965 | 1,020 | 0,992 | +0,028 [+0,023; +0,035] |
| pca3 | 3 | 0,730 | 0,965 | 0,976 | 0,964 | +0,012 [+0,006; +0,021] |
| pca5 | 5 | 0,730 | 0,965 | 0,984 | 0,989 | −0,005 [−0,053; +0,030] |
| pca8 | 8 | 0,730 | 0,965 | 0,987 | 0,997 | −0,010 [−0,072; +0,033] |
| pca16 | 16 | 0,730 | 0,965 | 1,004 | 1,003 | +0,002 [−0,066; +0,047] |

Không cổng nào đạt.

## Kết luận: chẩn đoán đúng một nửa, và nửa sai là nửa quan trọng

**Nửa đúng.** Nén chữa dứt điểm phần sụp đổ hiệu chuẩn. Log loss của phương án mạng từ 2,086 về 0,976–1,020, tức gần như ngang mốc cạnh-cuối 0,965. Nguyên nhân hỏng đúng là số chiều, không phải bản thân hình học.

**Nửa sai, và nó bác bỏ điều 4 của phần trước.** Khi hai bên cùng được nén về số chiều như nhau, **lợi thế của hình học đúng biến mất hoàn toàn**. Chênh mạng-đúng trừ mạng-xáo tụt từ −0,308 về quanh 0 ở mọi mức nén, và ở `pca3` lẫn `stage` còn **dương có ý nghĩa** — tức hình học đúng *tệ hơn* hình học xáo.

Cách đọc trung thực: lợi thế "mạng đúng thắng mạng xáo" quan sát được ở các lần chạy không nén **là sản phẩm phụ của việc quá khớp**, không phải thông tin thật. Khi cả hai cùng có 384 cột và cùng quá khớp, bản đúng quá khớp nhẹ hơn một chút. Khớp số chiều lại thì hai bên không phân biệt được.

Điều này cũng giải thích vì sao biên độ lợi thế ở phần trước **tăng** theo số chiều đặc trưng (−0,237 → −0,308 → −0,489 → −0,569): đó là dấu hiệu của hiệu ứng quá khớp, không phải dấu hiệu của tín hiệu thật. Lúc đó tôi đọc xu hướng này theo hướng ngược lại.

## Hệ quả cho câu hỏi ban đầu

Trên tác vụ này, với probe này, ở cùng số chiều: **mạng 384 cạnh không thêm thông tin nào so với việc chỉ biết cạnh vừa đi.** Năm phép nén độc lập đều cho cùng kết luận.

Phạm vi của kết luận này: một tác vụ dự báo giai đoạn ngủ, 3 người kiểm tra, probe hồi quy logistic, đặc trưng từ checkpoint Tiny. Nó không bác bỏ giá trị hình thức hóa Lean, không bác bỏ khả năng ứng dụng ở tác vụ khác, và không nói hình học sai. Nó nói: ở đây, bằng chứng về giá trị tăng thêm bằng không, và cái tưởng là bằng chứng dương đã được giải thích hết bằng quá khớp.

## Hai đính chính

1. **Mục 4 phần trước, điều 4 — sai.** "Hình học 384 cạnh không phải nhiễu" không còn chỗ dựa sau khi khớp số chiều. Rút lại.
2. **Mục "Chẩn đoán" lần đầu, điểm 2 về ánh xạ 6 hào — tôi sửa sai thành sai.** Đã đọc lại `network.py:79`: bộ đánh giá lan truyền dùng `bits = x[:, :BITS] > threshold`, tức **đúng là sáu toạ độ đầu của embedding**. Nhận định ban đầu của tôi đúng; phần "đính chính" tôi thêm vào sau đó áp nhầm `state_signals` của `source_decoder.py` (thứ mà `evaluate.py` của State-Decoder dùng) sang `network.py`. Hệ quả thật: ở lần chạy Meta thô, quẻ được dựng từ 6 chiều **tùy ý** của vector 192 chiều; ở các lần PCA, từ 6 thành phần chính đầu — có cơ sở hơn nhiều. Đây vẫn là một lựa chọn thiết kế chưa được biện minh và là ứng viên rõ ràng cho vòng sau.

---

# Phần bổ sung 3 — đổi nhãn sang dự báo điểm chuyển

Hướng cuối còn lại. Lý do: dự báo giai đoạn kế tiếp bị quán tính chi phối, mốc "chỉ trạng thái" được hưởng lợi miễn phí từ các đoạn giữ nguyên. Kinh Dịch nói về *thời điểm chuyển*, nên nhãn đúng phải là "có chuyển giai đoạn trong N epoch tới". Thước đo chính đổi sang ROC-AUC, không nhạy với mất cân bằng lớp như log loss.

Giữ nguyên mọi thứ khác: cùng span nhân quả (hai embedding quá khứ cộng hiện tại, chặn ở ranh bản ghi và khoảng trống), cùng split 9/3/3, cùng hình học 384 cạnh do Lean chứng minh, cùng phép nén áp **giống hệt** cho mạng thật và mạng xáo. Mốc nền còn được cấp thêm one-hot giai đoạn hiện tại, tức mốc mạnh nhất có thể.

ROC-AUC, cao hơn tốt hơn. `clean_*` là biến thể bỏ 384 cột cạnh-cuối thô.

| N | Hàng test | Tỷ lệ chuyển | Chỉ trạng thái | + cạnh cuối | + mạng | + mạng xáo | clean mạng | clean xáo |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 705 | 0,145 | **0,594** | 0,533 | 0,532 | 0,532 | 0,593 | 0,597 |
| 2 | 702 | 0,242 | **0,607** | 0,555 | 0,554 | 0,556 | 0,603 | 0,607 |
| 3 | 699 | 0,323 | **0,623** | 0,575 | 0,572 | 0,575 | 0,621 | 0,624 |

Chênh AUC trên nền sạch, bootstrap ghép cặp theo người:

| N | clean mạng − chỉ trạng thái | clean mạng − clean xáo |
|---:|---|---|
| 1 | −0,0026 [−0,0169; +0,0061] | −0,0052 [−0,0110; −0,0002] |
| 2 | −0,0033 [−0,0045; −0,0007] | −0,0040 [−0,0075; −0,0023] |
| 3 | −0,0016 [−0,0049; +0,0023] | −0,0027 [−0,0060; +0,0024] |

Không cổng nào đạt.

## Kết luận

**Đổi tác vụ không cứu được.** Ở cả ba tầm nhìn, thêm mạng lan truyền vào nền sạch cho chênh AUC **âm**, và so với mạng xáo cũng **âm** — tức hình học đúng không hơn hình học ngẫu nhiên, thậm chí kém chút ít ở N=1 và N=2 với CI loại trừ 0.

Một khiếm khuyết đo lường đã được xử lý giữa chừng: ban đầu `graph` được dựng chồng lên `edge`, mà riêng `edge` đã làm tụt AUC từ 0,594 xuống 0,533. Nếu chỉ đọc cột `graph` thì không tách được "mạng vô dụng" khỏi "mạng bị chôn dưới đống cột xấu". Biến thể `clean_*` bỏ 384 cột đó đi, và kết luận không đổi: 0,593 so với 0,594.

**Điều rút ra thật sự nằm ở cột đầu.** Embedding Meta cộng giai đoạn hiện tại dự báo được điểm chuyển ở AUC 0,594 / 0,607 / 0,623, tăng đều theo tầm nhìn. Trên 0,5 rõ rệt, dù còn khiêm tốn. Đây là tín hiệu thật và nó **hoàn toàn đến từ encoder**, không có đóng góp nào của tầng Kinh Dịch.

## Tổng kết ba phép thử độc lập

| Phép thử | Câu hỏi | Kết quả |
|---|---|---|
| Nén đặc trưng (phần 2) | Có phải chỉ tại số chiều? | Chữa được sụp đổ, nhưng lợi thế hình học biến mất |
| Đổi nhãn, nền đầy đủ | Tác vụ có sai không? | Không cứu được |
| Đổi nhãn, nền sạch | Mạng có bị chôn không? | Không; chênh vẫn âm |

Ba phép thử, thiết kế khác nhau, cùng một kết luận. Trên bài toán giai đoạn ngủ với checkpoint Tiny và probe tuyến tính, **mạng 384 cạnh không mang giá trị dự báo tăng thêm**. Tôi coi hướng này đã đóng.

Phạm vi không đổi: 3 người kiểm tra, một bộ dữ liệu, probe hồi quy logistic, Sleep-EDF 100 Hz nên lệch tiền xử lý. Kết luận này không nói hình học Kinh Dịch sai, cũng không đụng tới giá trị của phần hình thức hóa Lean — thứ được bảo chứng bằng chứng minh, không bằng AUC.

## Việc còn lại, nếu muốn tiếp

Ứng viên duy nhất chưa thử: **cách dựng quẻ**. Hiện `network.py:79` lấy `x[:, :6] > trung vị`, tức sáu toạ độ đầu, một lựa chọn chưa có biện minh nào. Mọi kết quả trên đều dựa vào nó. Nếu muốn một lần thử nữa thì nên thay bằng ánh xạ chọn theo thông tin tương hỗ với nhãn chuyển, hoặc học ánh xạ, trước khi kết luận về chính ý tưởng sáu hào.

---

# Phần bổ sung 4 — thay cách dựng quẻ bằng thông tin tương hỗ

Ứng viên cuối. Mọi kết quả trước đều đứng trên `network.py:79`: quẻ dựng từ `x[:, :6] > trung vị`, tức sáu toạ độ đầu — một lựa chọn không có biện minh, vì thứ tự toạ độ trong embedding transformer là tùy ý.

Ba ánh xạ, giữ nguyên hình học Lean, span nhân quả, split và phép nén:
- `first6` — quy tắc hiện tại, làm đối chứng.
- `mi` — sáu chiều (trong toàn bộ 192) có thông tin tương hỗ cao nhất với nhãn chuyển, nhị phân hoá tại trung vị, **chọn trên tập huấn luyện**.
- `worst6` — sáu chiều MI thấp nhất, làm **đối chứng âm**.

## Một lần chia người (seed 622), ROC-AUC

| Ánh xạ | N | Chỉ trạng thái | + quẻ | + mạng | + mạng xáo | Mạng − trạng thái | Mạng − xáo |
|---|---:|---:|---:|---:|---:|---|---|
| first6 | 3 | 0,613 | 0,621 | 0,616 | 0,618 | +0,0038 [−0,0114; +0,0132] | −0,0022 [−0,0027; −0,0018] |
| mi | 3 | 0,613 | 0,624 | 0,622 | 0,623 | **+0,0094 [+0,0065; +0,0124]** | −0,0010 [−0,0032; +0,0012] |
| worst6 | 3 | 0,613 | 0,598 | 0,598 | 0,597 | −0,0161 [−0,0269; −0,0103] | +0,0006 [−0,0006; +0,0014] |

Thoạt nhìn có vẻ thắng: `mi` cho chênh dương với CI loại trừ 0, `worst6` âm rõ. Nhưng ở N=1 thì `worst6` cho **+0,0136 [+0,0088; +0,0212]**, lớn ngang `mi`. Đối chứng âm mà cũng thắng thì phần "thắng" không đến từ việc chọn chiều, mà chỉ từ việc cộng thêm 12 cột nhị phân bất kỳ.

## Kiểm tra độ ổn định: 25 cách chia người

Ba người kiểm tra là quá ít; chênh 0,01 AUC nằm trong khoảng nhiễu của việc giữ lại ba người nào. Quét seed chia người, tầm nhìn N=3, 25 lần:

| Ánh xạ | Quẻ − trạng thái | Tỷ lệ lần dương | Mạng − xáo | Tỷ lệ lần dương |
|---|---|---:|---|---:|
| first6 | −0,0055 ± 0,0144 | 0,36 | −0,0005 ± 0,0015 | 0,32 |
| mi | **+0,0018 ± 0,0121** | 0,60 | −0,0010 ± 0,0042 | 0,40 |
| worst6 | −0,0071 ± 0,0125 | 0,36 | −0,0004 ± 0,0029 | 0,48 |

## Kết luận

**Kết quả một-lần-chia không sống sót.** Chênh +0,0094 với CI loại trừ 0 ở bảng trên tụt về **+0,0018 ± 0,0121**, dương ở chỉ 60% số lần chia. Đó là hiện vật của việc giữ lại đúng ba người đó, không phải hiệu ứng thật. Nếu tôi dừng ở bảng một-lần-chia thì đã báo cáo một kết quả dương sai.

**Việc chọn chiều có tác dụng, nhưng nhỏ.** Thứ tự nhất quán qua 25 lần chia: `mi` (+0,0018) > `first6` (−0,0055) ≈ `worst6` (−0,0071). Chênh giữa `mi` và `worst6` khoảng 0,009 AUC. Tức ánh xạ có quan trọng — nhưng ngay cả ánh xạ tốt nhất cũng chỉ đưa quẻ về mức **ngang bằng** với việc không dùng quẻ, chứ không vượt.

**Hình học 384 cạnh: bằng không, lần thứ tư.** Chênh mạng-đúng trừ mạng-xáo là −0,0005 / −0,0010 / −0,0004 ở cả ba ánh xạ, dương ở 32–48% số lần chia. Không phụ thuộc cách dựng quẻ.

## Tổng kết toàn bộ chương trình

| Phép thử | Giả thuyết | Kết quả |
|---|---|---|
| Encoder Meta thật (phần 1) | Đặc trưng tốt hơn sẽ cứu được | Encoder tốt hơn phổ, nhưng mạng vẫn hỏng |
| Nén 384 chiều (phần 2) | Chỉ tại số chiều | Chữa sụp đổ; lợi thế hình học biến mất |
| Đổi nhãn điểm chuyển (phần 3) | Tác vụ sai | Không cứu được, kể cả trên nền sạch |
| Ánh xạ theo MI (phần 4) | Cách dựng quẻ sai | Nhỏ và không ổn định; hình học vẫn bằng không |

Bốn giả thuyết cứu vãn, bốn lần bác bỏ, mỗi lần bằng một thiết kế khác. Trong phạm vi này — Sleep-EDF, checkpoint Tiny, probe tuyến tính, 15 người — **mạng 384 cạnh không mang giá trị dự báo tăng thêm, và kết luận này không còn phụ thuộc vào bất kỳ lựa chọn thiết kế nào đã nghi ngờ.** Hướng này đóng.

Thứ đứng vững: embedding Meta thắng đặc trưng phổ ở cùng số chiều (0,730 so với 0,849), và dự báo được điểm chuyển ở AUC 0,59–0,62. Cùng với toàn bộ giá trị của phần hình thức hóa Lean, vốn được bảo chứng bằng chứng minh chứ không bằng AUC.

---

# Phần bổ sung 5 — tác vụ NeuralBench `eeg/sleep_onset`

Phép thử cuối trước khi đóng hướng dự báo. Nhãn và thước đo theo đúng `neuralbench/tasks/eeg/sleep_onset/config.yaml`: mục tiêu là số giây còn lại tới epoch N2 đầu tiên, chặn trần 600 s, trên vùng tiền-khởi-phát dài tối đa 1200 s; điểm chính là **bMAE** — MAE trong từng bin [0; 40; 90; 300; 600] lấy trung bình **đều** qua bin.

## Dữ liệu và hai điểm lệch đã khai báo

Từ 3.569 epoch đã trích: 14/15 bản ghi có N2 (SC4121E0 khởi phát ở epoch 2, không đủ vùng tiền-khởi-phát). Sau giới hạn 1200 s còn **388 hàng**, giảm còn **205 hàng** khi bật ngẫu nhiên hoá điểm bắt đầu.

Hai điểm lệch so với tác vụ chính thức, nêu rõ thay vì giấu: cửa sổ là 30 s theo bộ trích đã có, không phải 5 s của tác vụ; probe là hồi quy ridge tuyến tính trên embedding đóng băng, không phải một brain model được huấn luyện. **Vì vậy các số dưới đây không so được với bảng xếp hạng công bố.** So sánh cần quan tâm vốn là so sánh nội bộ.

Đánh giá dùng **leave-one-subject-out** thay cho split 9/3/3: vùng tiền-khởi-phát chỉ vài trăm hàng, ba người giữ lại không tách nổi hiệu ứng cỡ này.

## Chặn rò rỉ thời gian trôi

`AddSleepOnsetTargets` cảnh báo rằng với điểm bắt đầu cố định, "một mô hình có trạng thái có thể đọc nhãn ra từ thời gian đã trôi kể từ đầu bản ghi". Trạng thái lan truyền đúng là một bộ tích lũy như vậy. Chế độ `--random-start` cho mỗi bản ghi bắt đầu lịch sử tại một epoch ngẫu nhiên trong vùng tiền-khởi-phát. Cả hai chế độ đều được báo cáo; khoảng cách giữa chúng **đo** độ rò rỉ thay vì che nó.

Rò rỉ có thật và nhìn thấy được: mốc hằng số tụt từ 270,7 s xuống 207,2 s khi bật ngẫu nhiên hoá. Nhưng `state` gần như không đổi (122,2 → 119,2), nghĩa là embedding không dựa vào rò rỉ đó.

## Kết quả, bMAE tính bằng giây, thấp hơn tốt hơn

| Ánh xạ | Ngẫu nhiên hoá | Hàng | Hằng số | Chỉ embedding | + quẻ | + mạng | + mạng xáo |
|---|---|---:|---:|---:|---:|---:|---:|
| first6 | không | 388 | 270,7 | **122,2** | 124,4 | 126,9 | 126,4 |
| first6 | có | 205 | 207,2 | **119,2** | 125,6 | 127,5 | 127,7 |
| mi | không | 388 | 270,7 | 122,2 | 119,6 | 120,1 | 118,8 |
| mi | có | 205 | 207,2 | 119,2 | 116,5 | **116,2** | 116,3 |

Độ ổn định qua 10 lần ngẫu nhiên hoá điểm bắt đầu:

| Ánh xạ | Quẻ − embedding | Mạng − embedding | **Mạng − mạng xáo** |
|---|---|---|---|
| first6 | +6,42 ± 6,96 | +8,29 ± 7,83 | **−0,17 ± 0,42** |
| mi | −2,75 ± 6,94 | −2,99 ± 7,81 | **−0,10 ± 0,94** |

## Kết luận

**Encoder Meta làm rất tốt tác vụ này.** bMAE 119–122 s so với 207–271 s của mốc hằng số — giảm hơn một nửa sai số. Embedding Universal Brain thật sự dự báo được thời điểm vào giấc. Đây là kết quả dương mạnh nhất của toàn bộ chương trình.

**Hình học 384 cạnh: bằng không, lần thứ năm — và lần này đo rất chặt.** Chênh mạng-đúng trừ mạng-xáo là −0,17 ± 0,42 s và −0,10 ± 0,94 s. Độ lệch chuẩn **dưới 1 giây** trên nền bMAE khoảng 120 giây, tức dưới 1%. Đây không phải kết luận thiếu lực thống kê vì mẫu nhỏ; đây là một số không được đo chính xác.

**Ánh xạ quẻ vẫn quan trọng hơn hình học.** `first6` làm hỏng (+6,42 s), `mi` giúp một chút (−2,75 s, âm ở 70% số lần). Nhưng độ lệch chuẩn 6,94 lấn át trung bình, nên chưa thể khẳng định. Và dù sao phần giúp đó đến từ 12 cột nhị phân, không từ mạng — vì mạng xáo cũng tốt y hệt.

## Đóng hướng dự báo

| # | Phép thử | Giả thuyết | Kết quả |
|---:|---|---|---|
| 1 | Encoder Meta thật | Đặc trưng tốt hơn sẽ cứu | Encoder tốt hơn, mạng vẫn hỏng |
| 2 | Nén 384 chiều | Chỉ tại số chiều | Chữa sụp đổ; lợi thế hình học biến mất |
| 3 | Đổi nhãn điểm chuyển | Tác vụ sai | Không cứu được |
| 4 | Ánh xạ theo MI | Cách dựng quẻ sai | Nhỏ, không ổn định |
| 5 | `eeg/sleep_onset` | Tác vụ chính thức mới cho thấy | Bằng không, sai số dưới 1% |

Năm phép thử, năm thiết kế khác nhau, một kết luận. Phép thử số 5 là phép thử tôi đã nói "nếu hình học có giá trị ở đâu thì đây là chỗ nó phải lộ ra". Nó không lộ ra. **Hướng dự báo đóng.**

Điều này không nói hình học Kinh Dịch sai, và không đụng tới phần hình thức hóa Lean — thứ được bảo chứng bằng chứng minh chứ không bằng bMAE. Nó nói: giá trị của công trình này không nằm ở việc làm dự báo não tốt hơn, nên đừng tìm nó ở đó nữa.

Hướng còn lại, theo khảo sát NeuralBench: `eeg/seizure` và `ieeg/seizure` — nơi bảo đảm hình thức cho mọi đầu vào, `unobserved_row` đặc biệt, là yêu cầu bắt buộc của thiết bị y tế chứ không phải điểm cộng trên bảng xếp hạng.
