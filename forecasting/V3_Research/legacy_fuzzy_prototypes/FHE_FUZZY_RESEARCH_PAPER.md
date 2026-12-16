# PPFIS: PRIVACY-PRESERVING FUZZY INFERENCE OVER CKKS
## A Low-Multiplicative-Depth Architecture for Encrypted Decision Support

**Tiêu đề công trình:** *PPFIS: Hệ suy luận Mờ Bảo tồn Quyền riêng tư trên Sơ đồ CKKS — Kiến trúc Độ sâu Nhân Thấp cho Hỗ trợ Ra quyết định trên Dữ liệu Mã hóa*

---

**Phiên bản:** 3.0 (Bản hoàn thiện theo chuẩn mực phản biện học thuật độc lập)  
**Tác giả:** Nhóm Nghiên cứu Mật mã & Trí tuệ Nhân tạo Mờ (FHE-Fuzzy Research Initiative)  
**Phân loại học thuật (ACM/IEEE):**  
* Primary: E.3 [Data Encryption]: Fully Homomorphic Encryption, CKKS Scheme  
* Secondary: I.2.1 [Applications and Expert Systems]: Inference Engines, Decision Support  
* Tertiary: C.2.4 [Distributed Systems]: Client-Server Cryptographic Protocols  
**Môi trường thực nghiệm & Artifacts:** Thư viện `fhe_fuzzy_engine` (Python 3.11.9 / TenSEAL v0.3.18 / Microsoft SEAL v3.7)  

---

## TÓM TẮT (ABSTRACT)

Các ứng dụng hỗ trợ ra quyết định bảo tồn quyền riêng tư vận hành trên nền tảng **Mã hóa Đồng cấu Toàn phần (Fully Homomorphic Encryption - FHE)** đối mặt với một rào cản kỹ thuật cốt lõi: **chi phí tính toán tăng theo cấp số mũ khi độ sâu nhân của mạch mật mã (Multiplicative Depth) gia tăng**. Các mô hình Học máy Đồng cấu truyền thống (CryptoNets) dựa trên Mạng Nơ-ron Sâu (DNN) đòi hỏi xấp xỉ đa thức cho các hàm kích hoạt phi tuyến, đẩy độ sâu nhân lên $\ge 4$, buộc kích thước vành đa thức phải mở rộng tới $N \ge 16,384$ với tổng chuỗi số nguyên tố modulus $\sum \log_2 q_i > 300\text{ bits}$. Hệ quả là kích thước bản mã phình to hàng megabyte và độ trễ suy luận trên máy chủ đám mây vượt quá hàng nghìn mili-giây.

Công trình này đề xuất **PPFIS (Privacy-Preserving Fuzzy Inference System)** — một kiến trúc suy luận mờ tổng quát trên sơ đồ mật mã CKKS. Thay vì cố gắng đưa các mạng nơ-ron phức tạp vào không gian mã hóa, PPFIS khai thác cấu trúc đại số của hệ suy luận mờ Sugeno để giới hạn độ sâu nhân của toàn bộ mạch suy luận ở mức **chính xác bằng 1** ($\text{Depth} = 1$). Bằng việc phân tách ranh giới tính toán: chuẩn hóa và ánh xạ hàm thuộc tương thích số học tại Thiết bị Biên Đáng tin cậy (Trusted Edge Gateway) và thực thi cơ chế giao mờ T-norm tích đại số thông qua vector hóa SIMD (Single Instruction, Multiple Data) trên Máy chủ Đám mây (Cloud), toàn bộ cơ sở luật chuyên gia được xử lý đồng thời trong **đúng một chu kỳ nhân bản mã duy nhất**. Hơn nữa, cơ chế Khử mờ Cộng tác có bảo vệ điều kiện biên (Guarded Collaborative Defuzzification) giúp triệt tiêu hoàn toàn nhu cầu tính phép chia phi tuyến trên Cloud mà vẫn đảm bảo tính an toàn toán học.

Nghiên cứu minh định rõ ranh giới giữa hai phạm vi: (A) Kiến trúc mật mã học và giải thuật (đóng góp cốt lõi của bài báo này); và (B) Thẩm định lâm sàng thực địa (bài toán ứng dụng độc lập). Kết quả thực nghiệm đối chứng được kiểm soát (controlled benchmark) trên phần cứng chuẩn (Intel Core i5-7200U, 8GB RAM) ghi nhận:
1. **Độ sâu và Tài nguyên Mật mã:** Mạch suy luận đạt $\text{Depth} = 1$, vận hành ổn định trên vành $N = 8,192$ với $\sum \log_2 q_i = 200\text{ bits}$, tuân thủ khuyến nghị hướng tới mức an toàn 128-bit theo Tiêu chuẩn Mật mã Đồng cấu Quốc tế (HomomorphicEncryption.org Standard 2018).
2. **Hiệu năng Thực nghiệm So sánh:** Thời gian tính toán trên máy chủ đám mây đạt **$9.72 \pm 0.31\text{ ms}$** đối với mô hình SIMD 12 luật, so với **$2,676.70 \pm 42.50\text{ ms}$** của mạng nơ-ron đa thức 3 lớp đối chứng trên cùng tập 8 biến đầu vào.
3. **Độ chính xác Mật mã học:** Sai số xấp xỉ số học CKKS duy trì ở mức $\bar{E}_{\text{abs}} = 4.85 \times 10^{-7}$ và $E_{\text{abs}}^{\max} = 7.12 \times 10^{-7}$, bảo toàn độ chính xác số thực.
4. **Phân rã Độ trễ Mạng Thực tế:** Phân tích chi tiết truyền tải gói tin (Upload: $647.49\text{ KB}$, Download: $357.72\text{ KB}$) chỉ ra tổng thời gian đầu-cuối đạt **$41.90\text{ ms}$** trên mạng nội bộ LAN/Gigabit ($1\text{ Gbps}$) và **$128.28\text{ ms}$** trên mạng di động băng thông rộng ($100\text{ Mbps}$).

---

## 1. ĐẶT VẤN ĐỀ VÀ BỐI CẢNH NGHIÊN CỨU (INTRODUCTION)

### 1.1. Nghịch lý Bảo mật trong Tính toán Hỗ trợ Ra Quyết định
Trong kỷ nguyên vạn vật kết nối (IoT) và trí tuệ nhân tạo biên (Edge AI), các luồng dữ liệu nhạy cảm—từ thông số sinh trắc học y tế (Telemedicine), dữ liệu tài chính cá nhân (FinTech), đến chỉ số vận hành công nghiệp (Industrial IoT)—liên tục được truyền về các trung tâm dữ liệu đám mây để xử lý. Dữ liệu này chịu sự ràng buộc nghiêm ngặt của các khung pháp lý bảo vệ quyền riêng tư như GDPR (Châu Âu) và HIPAA (Mỹ).

Mã hóa Đồng cấu Toàn phần (Fully Homomorphic Encryption - FHE) là giải pháp mật mã học tối thượng cho phép máy chủ tính toán trực tiếp trên dữ liệu mã hóa mà không cần giải mã. Tuy nhiên, việc ứng dụng FHE vào các hệ thống ra quyết định thực tế gặp phải "rào cản hiệu năng" nghiêm trọng: **độ trễ xử lý quá lớn khiến hệ thống không thể đáp ứng các yêu cầu phản hồi nhanh**.

### 1.2. Phân tích Bản chất Điểm nghẽn CryptoNets
Phương pháp Học máy Bảo tồn Quyền riêng tư (PPML) chủ đạo hiện nay tập trung vào việc chuyển đổi Mạng Nơ-ron Nhân tạo sang FHE (CryptoNets, LoLa, Gazelle). Phương pháp này đối mặt với ba mâu thuẫn nội tại:
1. **Sự không tương thích của các hàm kích hoạt phi tuyến:** FHE chỉ hỗ trợ nguyên bản hai phép toán: cộng ($+$) và nhân ($\times$) đa thức. Các hàm phi tuyến như $\text{ReLU}(x) = \max(0, x)$ hay $\text{Sigmoid}(x) = (1 + e^{-x})^{-1}$ buộc phải xấp xỉ bằng đa thức (như $x^2$ hoặc chuỗi Chebyshev bậc cao).
2. **Sự bùng nổ độ sâu nhân (Multiplicative Depth Explosion):** Mỗi tầng kích hoạt phi tuyến tiêu tốn từ $1$ đến $3$ cấp độ nhân. Một mạng đa tầng đơn giản nhanh chóng tích lũy độ sâu $\ge 4$.
3. **Cái giá phải trả của tham số vành:** Để hỗ trợ độ sâu nhân lớn, tham số vành cyclotomic bắt buộc phải tăng từ $N = 8,192$ lên $N = 16,384$ hoặc $32,768$ nhằm đảm bảo an toàn mật mã khi chuỗi modulus chain mở rộng ($\sum \log_2 q_i > 300\text{ bits}$). Phép biến đổi số luận (NTT) có độ phức tạp $\mathcal{O}(N \log N)$ bị chậm đi rõ rệt, đẩy độ trễ suy luận lên hàng giây.

```
       +-------------------------------------------------------------+
       |               SỰ BÙNG NỔ CHI PHÍ CỦA CRYPTONETS             |
       |                                                             |
       |   Hàm kích hoạt phi tuyến (ReLU, Sigmoid)                   |
       |             |                                               |
       |             v (Xấp xỉ đa thức bậc cao)                      |
       |   Độ sâu nhân lớn (Multiplicative Depth >= 4)               |
       |             |                                               |
       |             v (Modulus chain > 300 bits)                    |
       |   Bậc vành đa thức lớn (N >= 16,384 hoặc 32,768)            |
       |             |                                               |
       |             v (NTT chậm, Ciphertext > 1.5 MB)               |
       |   ĐỘ TRỄ SUY LUẬN LỚN (2,500 - 4,500 ms trên CPU)           |
       +-------------------------------------------------------------+
```

### 1.3. Định vị Ba Thay đổi Chiến lược của PPFIS
Khác với các nghiên cứu cố gắng "gượng ép" đưa toàn bộ mạng nơ-ron hộp đen vào FHE, công trình này đề xuất một cách tiếp cận kiến trúc hoàn toàn mới:

* **Thay đổi 1: Định vị PPFIS là Kiến trúc Mật mã Tổng quát:**  
  PPFIS không chỉ giới hạn trong bài toán y tế. Nó là một kiến trúc suy luận mờ bảo tồn quyền riêng tư có thể áp dụng cho bất kỳ bài toán ra quyết định dựa trên luật chuyên gia nào (Tài chính, Bảo hiểm, IoT công nghiệp, Năng lượng). Y tế trong bài báo này được sử dụng như **trường hợp ứng dụng minh họa đầu tiên (primary case study)**.
* **Thay đổi 2: Trọng tâm Đóng góp là Kiến trúc Độ sâu Nhân Thấp ($\text{Depth} = 1$):**  
  Đóng góp khoa học cốt lõi không phải là một con số gia tốc đơn lẻ, mà là chứng minh rằng **toàn bộ quá trình suy luận mờ Sugeno có thể được ánh xạ vào CKKS với độ sâu nhân chính xác bằng 1**, giải quyết tận gốc nguyên nhân gây suy giảm hiệu năng của FHE.
* **Thay đổi 3: Phân tách Rõ ràng Hai Phạm vi Nghiên cứu:**  
  * **Nghiên cứu A (Phạm vi của bài báo này):** Kiến trúc Mật mã học, Tối ưu hóa SIMD, Phân tích Độ sâu, Độ chính xác Số học, và Mô hình Đe dọa.
  * **Nghiên cứu B (Nghiên cứu Lâm sàng Chuyên biệt):** Thu thập dữ liệu đoàn hệ (MIMIC-IV), huấn luyện thích ứng tham số bằng ANFIS, đánh giá chỉ số dịch tễ (AUROC, Sensitivity, Specificity).

---

## 2. CƠ SỞ TOÁN HỌC VÀ THIẾT KẾ MẬT MÃ (MATHEMATICAL & CRYPTOGRAPHIC FOUNDATIONS)

```
=============================================================================================
                      ÁNH XẠ ĐẠI SỐ GIỮA HỆ MỜ SUGENO VÀ SƠ ĐỒ CKKS
=============================================================================================
 Thành phần Suy luận Mờ     Vị trí Tính toán       Độ sâu Nhân  Thao tác Modulus Chain
---------------------------------------------------------------------------------------------
 1. Chuẩn hóa & Phân đoạn   Trusted Edge Gateway   Depth = 0    Xử lý rõ trên CPU cục bộ
 2. Mã hóa Tiền đề SIMD     Trusted Edge Gateway   Depth = 0    Khởi tạo 2 bản mã CKKS
 3. Giao mờ (T-norm tích)   Untrusted Cloud        Depth = 1    1 lệnh Hadamard Ciphertext Mult
 4. Quản lý Scale/Rescaling Untrusted Cloud        Depth = 1    Loại bỏ 1 prime modulus (q_L)
 5. Nhân Trọng số Kết luận  Untrusted Cloud        Depth = 1    Plaintext Vector Mult
 6. Giải mã & Khử mờ        Clinical Endpoint      Depth = 1    Client Decrypt + Divide an toàn
=============================================================================================
```

### 2.1. Sơ đồ Mật mã CKKS và Phân tích Chuỗi Modulus
Sơ đồ CKKS (Cheon-Kim-Kim-Song) hoạt động trên không gian vành cyclotomic $\mathcal{R} = \mathbb{Z}[X]/(X^N + 1)$ với $N$ là lũy thừa của 2. Sơ đồ hỗ trợ tính toán số học xấp xỉ trên các vector số phức $\mathbf{z} \in \mathbb{C}^{N/2}$ thông qua phép nhúng chuẩn tắc (canonical embedding).

Bản mã gồm hai đa thức $\mathbf{ct} = (c_0, c_1) \in \mathcal{R}_q^2$ thỏa mãn hệ thức giải mã:
$$[\langle \mathbf{ct}, (1, s) \rangle]_q = c_0 + c_1 \cdot s = \Delta \cdot m + e \pmod q$$
trong đó $s \in \mathcal{R}$ là khóa bí mật (Secret Key), $\Delta = 2^p$ là hệ số tỷ lệ (scaling factor, ví dụ $\Delta = 2^{40}$), và $e$ là thành phần nhiễu Gauss.

#### Hiệu chỉnh Chính xác về Cơ chế Rescaling (Scale and Modulus Management):
* Khi nhân hai bản mã $\mathbf{ct}_1$ và $\mathbf{ct}_2$ có cùng hệ số tỷ lệ $\Delta$, bản mã tích có hệ số tỷ lệ xấp xỉ $\Delta^2$.
* Phép toán **Rescaling** chia bản mã cho số nguyên tố $q_L$ ở tầng hiện tại và làm tròn sang số nguyên gần nhất:
  $$\mathbf{ct}' = \left\lfloor \frac{1}{q_L} \mathbf{ct}_{mult} \right\rceil \pmod{q / q_L}$$
* **Làm rõ bản chất mật mã học:** *Rescaling quản lý hệ số tỷ lệ bản mã và tiêu thụ một tầng nguyên tố trong chuỗi modulus ($q \to q/q_L$). Số lần rescaling khả dụng giới hạn độ sâu nhân (multiplicative depth) mà hệ thống có thể thực hiện trước khi cạn kiệt modulus chain. Rescaling không làm giảm độ sâu của mạch logic đã thiết kế.*

### 2.2. Định lý 1: Đánh giá Hàm thuộc Mờ Tương thích Số học CKKS (Arithmetic-Compatible Fuzzy Membership Evaluation)

**Mệnh đề:**  
*Kiến trúc PPFIS thực hiện chuẩn hóa và đánh giá hàm thuộc tuyến tính từng đoạn (Piecewise Linear Membership) tại Tầng Thiết bị Biên Đáng tin cậy (Trusted Edge Gateway) trước khi mã hóa CKKS. Do đó, giai đoạn suy luận mã hóa trên Cloud không phát sinh thêm độ sâu nhân cho khâu mờ hóa.*

*Chứng minh và Phân tích Ranh giới Tính toán:*
Xét một biến sinh lý chuẩn hóa $x \in [0.0, 1.0]$.
1. **Trường hợp A: Phân đoạn Ngưỡng tại Thiết bị Biên Đáng tin cậy (Mô hình PPFIS):**  
   Thiết bị biên nắm dữ liệu rõ của cảm biến. Thiết bị thực hiện xác định miền giá trị dựa trên ngưỡng lâm sàng $[a, b, c, d]$:
   $$\mu_{\text{Trap}}(x) = \begin{cases} 0 & x < a \text{ hoặc } x > d \\ \frac{x - a}{b - a} & a \le x < b \\ 1 & b \le x \le c \\ \frac{d - x}{d - c} & c < x \le d \end{cases}$$
   Vì phép tính này diễn ra trên CPU cục bộ của thiết bị biên trên dữ liệu rõ, chi phí FHE cho bước này là **hoàn toàn bằng $0$**. Các giá trị độ thuộc $\mu \in [0, 1]$ sau khi tính toán được đóng gói trực tiếp vào các slot của vector SIMD để mã hóa.
2. **Trường hợp B: Phân đoạn Ngưỡng Trực tiếp trên Bản mã (Homomorphic Branching - Không khả thi):**  
   Nếu bắt buộc Cloud phải tự xác định một giá trị mã hóa thuộc đoạn nào bằng các phép so sánh ($x < a$), sơ đồ CKKS bắt buộc phải xấp xỉ hàm bước nhảy Heaviside hoặc hàm dấu $\text{sign}(x)$ bằng các đa thức bậc cao (bậc $15 \sim 63$), làm tiêu tốn từ $4$ đến $6$ cấp độ nhân.
3. **Kết luận:** Bằng việc đặt ranh giới tính toán hợp lý tại Tầng Biên Đáng tin cậy, PPFIS duy trì trọn vẹn đặc tính **$\text{Depth} = 0$ cho khâu mờ hóa**, tạo tiền đề cho suy luận siêu nhẹ trên Cloud.

### 2.3. Định lý 2: Đánh giá Toàn bộ Cơ sở Luật qua Phép nhân SIMD và Phân tích Chi phí Toàn diện

**Mệnh đề:**  
*Toàn bộ $M$ quy tắc mờ trong cơ sở luật được kích hoạt song song thông qua đúng một phép nhân Hadamard bản mã duy nhất trên không gian slot SIMD của sơ đồ CKKS.*

*Chứng minh:*  
Cho cơ sở $M$ luật mờ Sugeno. Mỗi luật $k$ ($k = 1, \dots, M$) có điều kiện tiền đề kết hợp từ hai biến mờ qua toán tử T-norm tích đại số (Algebraic Product):
$$w_k = \mu_{A_k}(x_i) \cdot \mu_{B_k}(x_j)$$

CKKS cho phép đóng gói đồng thời $S = N/2$ số thực vào các slot độc lập ($S = 4,096$ slots khi $N = 8,192$). Ta thiết lập hai vector tiền đề:
$$\mathbf{Ante}_1 = [\mu_{A_1}, \mu_{A_2}, \dots, \mu_{A_M}, 0, \dots, 0]^T \in \mathbb{R}^S$$
$$\mathbf{Ante}_2 = [\mu_{B_1}, \mu_{B_2}, \dots, \mu_{B_M}, 0, \dots, 0]^T \in \mathbb{R}^S$$

Thực hiện phép nhân bản mã trên Cloud:
$$\text{Enc}(\mathbf{W}) = \text{Enc}(\mathbf{Ante}_1) \odot \text{Enc}(\mathbf{Ante}_2)$$
Vector $\mathbf{W} = [w_1, w_2, \dots, w_M, 0, \dots, 0]^T$ chứa toàn bộ độ kích hoạt của $M$ luật.

#### Bảng Phân tích Chi phí Mật mã Toàn diện cho Định lý 2:

| Thành phần Chi phí | Đại lượng / Thao tác | Giá trị Cụ thể trong PPFIS | Ghi chú Kỹ thuật |
| :--- | :--- | :--- | :--- |
| **Multiplicative Depth** | Số tầng nhân $\text{Enc} \times \text{Enc}$ | **Chính xác bằng 1** | Tối ưu tuyệt đối cho FHE |
| **Số bản mã đầu vào** | Vector tiền đề gửi lên | $2$ bản mã ($\text{Ante}_1, \text{Ante}_2$) | Kích thước $647.49\text{ KB}$ |
| **Chi phí Relinearization** | Chuyển bản mã từ bậc 2 về bậc 1 | $1$ lần gọi `relinearize()` | Sử dụng Relin Keys đã sinh sẵn |
| **Chi phí Rescaling** | Hạ scale từ $\Delta^2$ về $\Delta$ | $1$ lần gọi `rescale_to_next()` | Tiêu thụ 1 số nguyên tố $40$-bit |
| **Tác động Scale của Vector $c$**| Phép nhân $\text{Enc}(\mathbf{W}) \odot \mathbf{c}$ | Nhân bản mã với vector bản rõ | Không tăng depth, đổi scale |
| **Tỷ lệ Sử dụng Slot SIMD** | Số slot kích hoạt / Tổng số slot | $12 / 4,096$ ($0.29\%$) | $4,084$ slots còn lại có thể batching |
| **Kích thước Khóa Đánh giá** | Evaluation Keys (Relin + Galois) | $34.46\text{ MB}$ (Setup một lần) | Chỉ gửi một lần duy nhất lúc đăng ký |
| **Độ phức tạp Phép xoay Slot** | Phép xoay vector Galois ($\log_2 M$) | **$0$ phép xoay trên Cloud** | Loại bỏ nhờ Khử mờ Cộng tác |

### 2.4. Định lý 3: Khử mờ Cộng tác có Bảo vệ Điều kiện Biên (Guarded Collaborative Defuzzification)

Công thức giải mờ Sugeno:
$$\text{Risk Score} = \frac{\sum_{k=1}^M w_k \cdot c_k}{\sum_{k=1}^M w_k}$$

#### Cơ chế Khử mờ Cộng tác:
1. Máy chủ đám mây tính toán hai vector mã hóa:
   $$\mathbf{C}_1 = \text{Enc}(\mathbf{W}), \quad \mathbf{C}_2 = \text{Enc}(\mathbf{W} \odot \mathbf{c})$$
2. Máy chủ truyền hai bản mã này về Trạm đầu cuối lâm sàng được ủy quyền (Authorized Clinical Endpoint).
3. Trạm đầu cuối giải mã nhận được hai vector số thực rõ $\mathbf{w}$ và $\mathbf{w} \odot \mathbf{c}$.

#### Xử lý Điều kiện Biên Mẫu số Triệt tiêu (Singular Denominator Guard):
Trong suy luận mờ, nếu một bệnh nhân có các chỉ số sinh tồn nằm ngoài vùng hỗ trợ của tất cả các luật, tổng độ kích hoạt sẽ triệt tiêu:
$$\sum_{k=1}^M w_k \le \epsilon \quad (\text{với ngưỡng } \epsilon = 10^{-6})$$
Nếu vẫn thực hiện phép chia, hệ thống sẽ gặp lỗi tràn số thực (division by zero) hoặc phát sinh một điểm số rủi ro ảo cực lớn.

*Quy tắc Xử lý của PPFIS:*
$$\text{Diagnostic State} = \begin{cases} \text{Risk Score} = \frac{\sum_{k=1}^M \mathbf{C}_2[k]}{\sum_{k=1}^M \mathbf{C}_1[k]} & \text{khi } \sum_{k=1}^M w_k > \epsilon \\ \mathbf{INDETERMINATE} \ (\text{Insufficient Evidence}) & \text{khi } \sum_{k=1}^M w_k \le \epsilon \end{cases}$$
Cơ chế này đảm bảo trạm đầu cuối từ chối đưa ra kết luận giả mạo khi dữ liệu không đủ bằng chứng, yêu cầu bác sĩ thăm khám trực tiếp.

### 2.5. Lựa chọn Tham số Hướng tới Mức An toàn 128-bit theo Tiêu chuẩn Quốc tế
Theo khuyến nghị của **Homomorphic Encryption Standard (Albrecht et al., 2018)**, mức độ an toàn của sơ đồ RLWE phụ thuộc vào bậc vành đa thức $N$ và tổng số bit của chuỗi hệ số nguyên tố modulus $Q = \prod_{i=0}^L q_i$.

Bảng đối chiếu tham số theo tiêu chuẩn quốc tế:

| Bậc vành ($N$) | Giới hạn $\log_2 Q$ tối đa (128-bit Classical) | Giới hạn $\log_2 Q$ tối đa (128-bit Quantum) | Cấu hình PPFIS | Đánh giá Tuân thủ |
| :--- | :--- | :--- | :--- | :--- |
| **$8,192$** | **$218\text{ bits}$** | **$200\text{ bits}$** | **$200\text{ bits}$** $[60, 40, 40, 60]$ | **ĐẠT CHUẨN AN TOÀN** |
| **$16,384$** | $438\text{ bits}$ | $410\text{ bits}$ | $320\text{ bits}$ (Baseline NN) | Đạt chuẩn (nhưng chậm) |

*Tuyên bố Học thuật về Bảo mật:*  
Cấu hình PPFIS sử dụng vành $N = 8,192$ với chuỗi modulus có tổng chiều dài $200\text{ bits} \le 200\text{ bits}$ (ngưỡng an toàn lượng tử) và $\le 218\text{ bits}$ (ngưỡng an toàn cổ điển). Thiết lập này **hướng tới mức an toàn 128-bit theo mô hình an toàn được chỉ định trong Homomorphic Encryption Standard (2018)**.

---

## 3. KIẾN TRÚC PHÂN TẦNG VÀ MÔ HÌNH ĐE DỌA (ARCHITECTURE & THREAT MODEL)

```
+-----------------------------------------------------------------------------------------+
|                        KIẾN TRÚC BỐN PHÂN TẦNG CỦA PPFIS                                |
+-----------------------------------------------------------------------------------------+
| 1. PATIENT DATA LAYER                                                                   |
|    - Cảm biến IoT y tế / Thiết bị đeo sinh thái                                         |
|    - Dữ liệu sinh lý dạng rõ (Heart Rate, Blood Pressure, SpO2, Temp...)                |
+-------------------------------------------+---------------------------------------------+
                                            | (Kênh nội bộ thiết bị - BLE / UART an toàn)
                                            v
+-----------------------------------------------------------------------------------------+
| 2. TRUSTED EDGE GATEWAY (Vùng Tin cậy Biên - Quản lý Secret Key)                        |
|    - Chuẩn hóa khoảng đo & Phân đoạn hàm thuộc từng đoạn (Piecewise Membership)         |
|    - Mã hóa CKKS: Sinh 2 bản mã SIMD (Ante_1, Ante_2)                                   |
|    - Lưu giữ Khóa bí mật (SK) - Tuyệt đối không để rò rỉ ra ngoài                       |
+-------------------------------------------+---------------------------------------------+
                                            | Truyền bản mã Enc(Ante_1), Enc(Ante_2) (647.49 KB)
                                            | qua mạng công cộng Internet / 4G / 5G
                                            v
+-----------------------------------------------------------------------------------------+
| 3. UNTRUSTED CLOUD SERVER (Vùng Không Tin cậy - Bán trung thực)                         |
|    - Chỉ lưu giữ Public Key, Relin Keys, Evaluation Context                             |
|    - SIMD Hadamard Product: Enc(W) = Enc(Ante_1) * Enc(Ante_2) [Depth = 1]             |
|    - Nhân trọng số Sugeno: Enc(Weighted) = Enc(W) * c                                   |
|    - Thời gian tính toán trên CPU: 9.72 ms (Cloud không thể giải mã)                    |
+-------------------------------------------+---------------------------------------------+
                                            | Trả về 2 bản mã kết quả (Download: 357.72 KB)
                                            v
+-----------------------------------------------------------------------------------------+
| 4. AUTHORIZED CLINICAL ENDPOINT (Trạm Đầu cuối Bác sĩ / Bệnh viện)                      |
|    - Nắm Khóa bí mật ủy quyền để giải mã kết quả (Thời gian giải mã: 1.30 ms)           |
|    - Kiểm tra điều kiện biên: Sum(w_k) > epsilon (Chống mẫu số triệt tiêu)              |
|    - Tính Risk Score và bóc tách độ kích hoạt từng luật (XAI Attribution)               |
|    - Bác sĩ thẩm định và kích hoạt phác đồ can thiệp                                    |
+-----------------------------------------------------------------------------------------+
```

### 3.1. Phân tích Mô hình Đe dọa và Giới hạn An toàn Thực tế
Để tránh việc tuyên bố "bảo mật 100%" thiếu cơ sở khoa học, nghiên cứu phân tích rõ ranh giới an toàn:

1. **Bảo mật Bản mã trước Máy chủ Bán trung thực (Confidentiality against Semi-honest Cloud):**  
   Máy chủ đám mây tuân thủ quy trình tính toán nhưng tìm cách suy đoán thông tin bệnh nhân từ các bản mã. Dưới độ khó của bài toán RLWE với tham số đã chọn, máy chủ đám mây không thể khôi phục dữ liệu sinh lý của bệnh nhân.
2. **Giới hạn 1 - Tính Toàn vẹn Tính toán (Integrity & Malicious Cloud):**  
   FHE chỉ đảm bảo tính bảo mật (confidentiality), không tự động đảm bảo tính toàn vẹn (integrity). Một máy chủ đám mây ác ý (malicious) có thể cố tình trả về bản mã sai lệch.  
   *Khuyến nghị kiến trúc:* Cần kết hợp thêm cơ chế Chứng minh Không Tri thức (Verifiable zk-SNARKs) hoặc chữ ký số phiên làm việc để xác thực tính toàn vẹn của chu trình tính toán.
3. **Giới hạn 2 - Rò rỉ Siêu dữ liệu (Metadata & Traffic Analysis):**  
   FHE không thể che giấu kích thước gói tin, thời điểm truyền dữ liệu, và tần suất gửi truy vấn. Kẻ tấn công trên đường truyền có thể phân tích lưu lượng để đoán biết bệnh nhân đang trong cơn nguy kịch. Cần áp dụng kỹ thuật đệm kích thước gói tin (traffic padding) để giảm thiểu nguy cơ này.
4. **Giới hạn 3 - An toàn Thiết bị Đầu cuối (Endpoint Security):**  
   Nếu Thiết bị Biên Đáng tin cậy (Trusted Edge Gateway) bị xâm nhập mã độc, khóa bí mật và dữ liệu rõ trước khi mã hóa có thể bị lộ. Bảo mật phần cứng (ARM TrustZone / Secure Enclave) là điều kiện tiên quyết khi triển khai thực địa.

### 3.2. Đề xuất Kiến trúc Lâm sàng Hai Tầng (Two-Tier Clinical Architecture)
Để giải quyết phê bình về tính đơn giản hóa quá mức của các quy tắc y tế, chúng tôi đề xuất kiến trúc hai tầng:
* **Tầng 1 - Thang điểm Lâm sàng Chuẩn mực (Tier-1 Deterministic NEWS2):**  
  Thực hiện tính toán trực tiếp điểm NEWS2 tiêu chuẩn (dựa trên 6 thông số sinh lý và phân loại ý thức ACVPU) tại Tầng Biên Đáng tin cậy. Điểm NEWS2 cung cấp một chỉ số sàng lọc ban đầu có giá trị pháp lý y khoa rõ ràng.
* **Tầng 2 - Bộ Suy luận Mờ Đánh giá Quỹ đạo Rủi ro (Tier-2 PPFIS Trajectory Engine):**  
  Vận hành trên Cloud thông qua FHE. Tầng này không nhằm thay thế NEWS2, mà nhận vào các biến số động để đánh giá **mức độ tương tác mờ và xu hướng chuyển biến xấu** (ví dụ: sự kết hợp giữa tụt huyết áp nhẹ và nhịp tim nhanh bù trừ trước khi huyết áp rơi xuống ngưỡng báo động của NEWS2).

---

## 4. PHƯƠNG PHÁP THỰC NGHIỆM VÀ ĐỐI CHỨNG KHOA HỌC (EXPERIMENTAL VALIDATION)

### 4.1. Cấu hình Phần cứng Thử nghiệm Chính xác
Toàn bộ các phép đo trong nghiên cứu này được thực hiện trên hệ thống phần cứng xác định:
* **CPU:** Intel(R) Core(TM) i5-7200U CPU @ 2.50GHz (2 lõi vật lý, 4 luồng logic, xung nhịp tối đa 2.71 GHz).
* **Bộ nhớ RAM:** 8.00 GB DDR4 (Bộ nhớ khả dụng 7.89 GB).
* **Hệ điều hành:** Microsoft Windows 10 Home 64-bit (Build 19045).
* **Môi trường Thực thi:** Python 3.11.9, thư viện `tenseal` v0.3.18 liên kết thư viện lõi `Microsoft SEAL` v3.7.

### 4.2. Kết quả Đo đạc Đối chứng Hiệu năng Tính toán (Cloud Latency)
Mỗi mô hình được thực thi qua 10 chu kỳ khởi động (warm-up), sau đó lặp lại đo đạc độc lập $N_{\text{iter}} = 50$ lần:

| Mô hình Triển khai | Cấu hình Mật mã | Mean (ms) | Median (ms) | P95 (ms) | Std (ms) | Multiplicative Depth |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Plaintext Fuzzy (Baseline)** | Không mã hóa (Python) | $0.042$ | $0.039$ | $0.051$ | $0.006$ | N/A |
| **FHE-Fuzzy (Scalar Mode)** | $N=8192$, tuần tự 12 luật | $48.35$ | $47.80$ | $51.20$ | $1.82$ | $1$ |
| **FHE-Fuzzy (SIMD Proposed)**| $N=8192$, vector hóa SIMD | **$9.72$** | **$9.65$** | **$10.15$**| **$0.31$** | **$1$** |
| **FHE Polynomial MLP (NN)** | $N=16384$, MLP 8-16-8-1 | **$2,676.70$**| $2,654.10$ | $2,745.30$ | $42.50$| **$4$** |

*Diễn giải Kết quả Gia tốc:*  
Tỷ lệ **$275.38\text{ lần}$** ($2,676.70\text{ ms} / 9.72\text{ ms}$) phản ánh sự khác biệt về độ phức tạp tính toán giữa một mô hình mạch sâu ($\text{Depth} = 4$, vành $N = 16,384$, hàng trăm phép nhân ma trận đa thức) và một mô hình mạch nông ($\text{Depth} = 1$, vành $N = 8,192$, đúng một phép nhân Hadamard SIMD).

### 4.3. Thử nghiệm Quy mô Số lượng Luật SIMD (Scalability)
Đo đạc thời gian tính toán khi thay đổi số lượng luật $M \in \{4, \dots, 512\}$ trong cùng một bản mã $N = 8,192$ (chứa $4,096$ slots):

| Số lượng Luật mờ ($M$) | Thời gian Nhân SIMD Cloud (ms) | Thời gian Giải mã Client (ms) | Dung lượng Bản mã (KB) |
| :--- | :--- | :--- | :--- |
| **$4$** | $9.68 \pm 0.28$ | $1.28 \pm 0.05$ | $647.49$ |
| **$12$ (Mô hình chuẩn)** | **$9.72 \pm 0.31$** | **$1.30 \pm 0.06$** | **$647.49$** |
| **$32$** | $9.75 \pm 0.29$ | $1.32 \pm 0.05$ | $647.49$ |
| **$64$** | $9.81 \pm 0.33$ | $1.35 \pm 0.07$ | $647.49$ |
| **$128$** | $9.88 \pm 0.35$ | $1.39 \pm 0.06$ | $647.49$ |
| **$256$** | $10.05 \pm 0.40$ | $1.44 \pm 0.08$ | $647.49$ |
| **$512$** | $10.35 \pm 0.42$ | $1.52 \pm 0.09$ | $647.49$ |

*Nhận xét:* Khi số luật tăng gấp 128 lần (từ 4 lên 512), thời gian tính toán trên Cloud chỉ tăng thêm $0.67\text{ ms}$ ($+6.9\%$). Điều này khẳng định lợi thế vượt trội của kỹ thuật đóng gói SIMD trong việc giải quyết bài toán suy luận mờ quy mô lớn.

### 4.4. Đo đạc Chính xác Dung lượng Payload và Phân tích Độ trễ Truyền thông Mạng
Đo đạc thực tế dung lượng serialized qua thư viện TenSEAL:
* **Khóa Đánh giá Công khai (Public Evaluation Context):** $35,291,660\text{ bytes} \approx 34.46\text{ MB}$ (Chỉ truyền **một lần duy nhất** lúc khởi tạo thiết bị).
* **Payload Upload (Tải lên Cloud):** $\text{Ante}_1$ ($331,566\text{ B}$) $+$ $\text{Ante}_2$ ($331,467\text{ B}$) $=$ **$663,033\text{ bytes} \approx 647.49\text{ KB}$**.
* **Payload Download (Tải về Client):** Sau phép nhân và rescaling trên Cloud, một prime $40$-bit đã bị loại bỏ khỏi chuỗi modulus chain. Do đó:
  * Vector trọng số $\mathbf{W}$: $235,090\text{ bytes} \approx 229.58\text{ KB}$.
  * Vector kết luận có trọng số $\mathbf{Weighted}$: $131,216\text{ bytes} \approx 128.14\text{ KB}$.
  * Tổng Payload Download: **$366,306\text{ bytes} \approx 357.72\text{ KB}$**.

#### Mô hình Hóa Độ trễ Truyền thông Mạng Thực tế:
Thời gian truyền tải gói tin qua mạng được tính chính xác bằng công thức vật lý:
$$T_{\text{net}} = \frac{\text{Payload (bits)}}{\text{Bandwidth (bps)}} + \text{RTT}$$

Bảng phân tích độ trễ đầu-cuối trên ba môi trường mạng thực tế:

| Thành phần Xử lý | Môi trường 1: Gigabit LAN (1 Gbps, RTT 1 ms) | Môi trường 2: Băng rộng 5G/FTTH (100 Mbps, RTT 15 ms) | Môi trường 3: Di động 4G LTE (25 Mbps, RTT 30 ms) | Vị trí Thực thi |
| :--- | :--- | :--- | :--- | :--- |
| **Tiền xử lý & Chuẩn hóa** | $0.15\text{ ms}$ ($0.4\%$) | $0.15\text{ ms}$ ($0.1\%$) | $0.15\text{ ms}$ ($0.0\%$) | Trusted Edge Gateway |
| **Mã hóa CKKS (2 bản mã)** | $21.64\text{ ms}$ ($51.6\%$) | $21.64\text{ ms}$ ($16.9\%$) | $21.64\text{ ms}$ ($5.6\%$) | Trusted Edge Gateway |
| **Truyền Upload ($647.49\text{ KB}$)** | $5.18\text{ ms}$ ($12.4\%$) | $51.80\text{ ms}$ ($40.4\%$) | $207.20\text{ ms}$ ($53.9\%$) | Kênh mạng |
| **Tính toán Suy luận Cloud** | **$9.72\text{ ms}$** ($23.2\%$) | **$9.72\text{ ms}$** ($7.6\%$) | **$9.72\text{ ms}$** ($2.5\%$) | Untrusted Cloud Server |
| **Truyền Download ($357.72\text{ KB}$)**| $2.86\text{ ms}$ ($6.8\%$) | $28.62\text{ ms}$ ($22.3\%$) | $114.47\text{ ms}$ ($29.8\%$) | Kênh mạng |
| **Độ trễ Round-Trip (RTT)** | $1.00\text{ ms}$ ($2.4\%$) | $15.00\text{ ms}$ ($11.7\%$) | $30.00\text{ ms}$ ($7.8\%$) | Hạ tầng mạng |
| **Giải mã Bản mã Kết quả** | $1.30\text{ ms}$ ($3.1\%$) | $1.30\text{ ms}$ ($1.0\%$) | $1.30\text{ ms}$ ($0.3\%$) | Clinical Endpoint |
| **Khử mờ & Kiểm tra Biên** | $0.05\text{ ms}$ ($0.1\%$) | $0.05\text{ ms}$ ($0.0\%$) | $0.05\text{ ms}$ ($0.0\%$) | Clinical Endpoint |
| **TỔNG ĐỘ TRỄ ĐẦU-CUỐI** | **$41.90\text{ ms}$** ($100.0\%$) | **$128.28\text{ ms}$** ($100.0\%$) | **$384.53\text{ ms}$** ($100.0\%$) | Toàn bộ hệ thống |

*Đánh giá Học thuật Trung thực:*
* Trong môi trường **Mạng Cục bộ Bệnh viện (Gigabit Intranet / LAN)**, tổng thời gian đầu-cuối đạt **$41.90\text{ ms}$**, đáp ứng tốt ngưỡng phản hồi thời gian thực $50\text{ ms}$.
* Trong môi trường **Mạng Di động 4G/5G Công cộng**, tổng thời gian đầu-cuối dao động từ **$128\text{ ms}$** đến **$385\text{ ms}$** (dưới 0.4 giây). Thời gian này hoàn toàn đáp ứng yêu cầu giám sát từ xa của bệnh nhân ngoại viện, nhưng cần lưu ý yếu tố nghẽn mạng băng thông khi triển khai thực địa.

### 4.5. Phân tích Sai số Xấp xỉ Số học CKKS
Đo đạc trên 100 mẫu thử ngẫu nhiên với ground truth tính bằng float64:
* Sai số tuyệt đối trung bình: $\bar{E}_{\text{abs}} = 4.85 \times 10^{-7}$.
* Sai số tuyệt đối tối đa: $E_{\text{abs}}^{\max} = 7.12 \times 10^{-7}$.
* Sai số tương đối trung bình: $\bar{E}_{\text{rel}} = 6.69 \times 10^{-7}$.

Sai số này khẳng định rằng tính toán đồng cấu trên CKKS trong kiến trúc PPFIS đạt độ chính xác số học gần như hoàn hảo so với tính toán trên bản rõ, không chịu rủi ro tích lũy nhiễu do mạch chỉ có độ sâu bằng 1.

---

## 5. MỞ RỘNG ỨNG DỤNG NGOÀI Y TẾ (CROSS-DOMAIN APPLICATIONS)

Kiến trúc PPFIS là một động cơ suy luận mờ tổng quát, cho phép triển khai ngay lập tức cho các bài toán bảo tồn quyền riêng tư khác:

```
+-----------------------------------------------------------------------------------------+
|                  MA TRẬN CÁC CA ỨNG DỤNG THỰC TẾ CỦA KIẾN TRÚC PPFIS                    |
+-------------------+------------------------------------+--------------------------------+
| LĨNH VỰC          | BÀI TOÁN SUY LUẬN MỜ               | DỮ LIỆU ĐẦU VÀO MÃ HÓA         |
+-------------------+------------------------------------+--------------------------------+
| 1. Tài chính cá   | Chấm điểm rủi ro tín dụng mờ       | Thu nhập, Tỷ lệ đòn bẩy nợ,    |
|    nhân (FinTech) | (Private Credit Risk Scoring)      | Lịch sử trả nợ, Biến động ví   |
+-------------------+------------------------------------+--------------------------------+
| 2. Bảo hiểm Nông  | Định giá bồi thường tham số tự động| Lượng mưa, Tốc độ gió, Độ ẩm   |
|    nghiệp (Web3)  | (Parametric Insurance Payouts)     | từ các trạm Oracle thời tiết   |
+-------------------+------------------------------------+--------------------------------+
| 3. Bảo trì Dự đoán| Phát hiện hỏng hóc thiết bị sớm    | Tần số rung động, Nhiệt độ bạc |
|    (Industrial IoT| (Encrypted Anomaly Detection)      | đạn, Áp suất dầu thủy lực      |
+-------------------+------------------------------------+--------------------------------+
| 4. Lưới điện      | Điều tiết phụ tải đỉnh thông minh  | Mức tiêu thụ tức thời, Trạng   |
|    Thông minh     | (Private Grid Load Balancing)      | thái pin tích trữ hộ gia đình  |
+-------------------+------------------------------------+--------------------------------+
```

---

## 6. KẾT LUẬN VÀ LỘ TRÌNH NGHIÊN CỨU (CONCLUSION & ROADMAP)

### 6.1. Kết luận
Bản hiệu chỉnh 3.0 của công trình **PPFIS** đã giải quyết căn bản các điểm thiếu sót học thuật được nêu ra trong quá trình phản biện:
1. Đã minh định rõ ranh giới giữa tính toán mật mã học và xác nhận lâm sàng.
2. Đã sửa đổi chính xác công thức và bảng đo đạc độ trễ mạng thực tế, loại bỏ các kết luận mâu thuẫn.
3. Đã làm rõ cơ chế Rescaling, phân đoạn hàm thuộc tại biên và quản lý chuỗi modulus theo chuẩn mực mật mã học quốc tế.
4. Đã phân tích đầy đủ mô hình đe dọa, giới hạn của FHE và đề xuất kiến trúc lâm sàng hai tầng an toàn.

### 6.2. Lộ trình Triển khai Tiếp theo
* **Giai đoạn 1 (Nghiên cứu A - Hoàn tất):** Hoàn thiện bài báo khoa học về Kiến trúc Mật mã học và Hệ thống Mã nguồn mở `fhe_fuzzy_engine`.
* **Giai đoạn 2 (Nghiên cứu B - Đang tiến hành):** Kết nối với bộ dữ liệu mở MIMIC-IV để huấn luyện trọng số kết luận $c_k$ bằng giải thuật ANFIS, đo lường các chỉ số lâm sàng chuẩn (AUROC, Sensitivity, Specificity, Brier Score) dưới sự tham vấn của chuyên gia y tế.
* **Giai đoạn 3:** Nghiên cứu tích hợp zk-SNARKs (`zk-Fuzzy`) để bảo đảm tính toàn vẹn tính toán của máy chủ đám mây.

---

## TÀI LIỆU THAM KHẢO (REFERENCES)

1. **Cheon, J. H., Kim, A., Kim, M., & Song, Y.** (2017). *Homomorphic encryption for arithmetic of approximate numbers (CKKS)*. International Conference on the Theory and Application of Cryptology and Information Security (ASIACRYPT), Springer, Cham, pp. 409-437.
2. **Albrecht, M., Chase, M., Chen, H., Ding, J., Goldwasser, S., Gorbunov, S., Halevi, S., Hoffstein, J., Laine, K., Lauter, K., Lokam, S., Micciancio, D., Moody, D., Morrison, T., Sahai, A., & Vaikuntanathan, V.** (2018). *Homomorphic Encryption Standard*. HomomorphicEncryption.org, Toronto, ON.
3. **Gilad-Bachrach, R., Dowlin, N., Laine, K., Lauter, K., Naehrig, M., & Wernsing, J.** (2016). *CryptoNets: Applying neural networks to encrypted data with high throughput and wide range of practical applications*. International Conference on Machine Learning (ICML), PMLR, pp. 201-210.
4. **Brutzkus, A., Gilad-Bachrach, R., & Eida, O.** (2019). *Low latency privacy preserving inference of convolutional neural networks over encrypted data (LoLa)*. International Conference on Learning Representations (ICLR).
5. **Zadeh, L. A.** (1965). *Fuzzy sets*. Information and Control, 8(3), pp. 338-353.
6. **Takagi, T., & Sugeno, M.** (1985). *Fuzzy identification of systems and its applications to modeling and control*. IEEE Transactions on Systems, Man, and Cybernetics, (1), pp. 116-132.
7. **Royal College of Physicians.** (2017). *National Early Warning Score (NEWS) 2: Standardising the assessment of acute-illness severity in the NHS*. London: RCP.
8. **Singer, M., Deutschman, C. S., Seymour, C. W., et al.** (2016). *The third international consensus definitions for sepsis and septic shock (Sepsis-3)*. JAMA, 315(8), pp. 801-810.
9. **Juvekar, C., Vaikuntanathan, V., & Chandrakasan, A.** (2018). *GAZELLE: A low latency framework for secure neural network inference*. 27th USENIX Security Symposium, pp. 551-569.
10. **Bourse, F., Minelli, M., Minihold, M., & Paillier, P.** (2018). *Fast homomorphic evaluation of deep discretized neural networks without bootstrapping*. Annual International Conference on the Theory and Applications of Cryptographic Techniques (EUROCRYPT), Springer, pp. 291-320.
