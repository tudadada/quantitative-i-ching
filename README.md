# Kinh Dịch định lượng · Quantitative I Ching

**Tác giả / Author:** Tuda · **Giai đoạn / Period:** 09/12 → 13/12/2026

---

## Tiếng Việt

### Kết luận đặt ngay đầu

Công trình hỏi: **cấu trúc 64 quẻ của Kinh Dịch có đóng góp gì đo được, khi đặt cạnh một đối chứng khớp?**

Câu trả lời, sau **bảy phép thử độc lập, mỗi phép có đăng ký trước và đối chứng khớp**:

> ### Không. Trong mọi phép thử, cấu trúc 64 quẻ và quy tắc "biến một hào" KHÔNG đóng góp gì vượt được đối chứng.

Nhưng công trình không vì thế mà vô giá trị, và lý do nằm ở chỗ ít ai ngờ: **cái bị bác bỏ và cái được xác nhận là hai thứ khác nhau.** Thứ hoạt động được là *định tuyến theo trạng thái với vài cờ chọn khéo* — và nó hoạt động tốt. Thứ không hoạt động là *64 quẻ* và *ưu tiên biến một hào*. Hai thứ đó bị gộp làm một khi mới bắt đầu, và bảy phép thử đã tách chúng ra.

> **Đó là nội dung thật của công trình: một giả thuyết bị giết đúng cách, và một kỹ thuật dùng được còn lại sau khi phần trang trí rơi xuống.**

### Ánh xạ được kiểm

| Kinh Dịch | Mô hình |
|---|---|
| Một quẻ = 6 hào, mỗi hào âm hoặc dương | 6 cờ nhị phân → 2⁶ = 64 trạng thái |
| Hào biến | Chuyển trạng thái đổi đúng một bit |
| 64 quẻ × 6 hào biến | 384 cạnh có hướng giữa các quẻ cách nhau 1 bit |
| "Quẻ biến" có ý nghĩa riêng | Tiên nghiệm Markov ưu tiên chuyển một hào |

**Giả thuyết H:** phân bố tiên nghiệm dồn trọng số vào các chuyển một hào mô tả động lực hệ thống tốt hơn phân bố đều. **H bị bác.**

### Kiểm chứng hình thức

Lean 4.19.0 xác nhận phần mềm V6 **cài đúng đặc tả mà chính nó tuyên bố**: quy ước mã hóa quẻ, phép biến một hào, ma trận tiên nghiệm và công thức cập nhật Dirichlet. Bảng do Lean xuất khớp **384/384** trường hợp với V6, kiểm đủ 64 hàng ma trận prior.

> Lean **không** chứng minh mô hình dự báo đúng, cũng không chứng minh Kinh Dịch có giá trị tiên đoán. Nói thẳng: máy móc được chứng minh là chạy đúng, còn thứ nó tính ra thì không dự báo được.
>
> Giá trị của phần này: khi một mô hình thất bại, có hai khả năng — ý tưởng sai, hoặc code sai. Gói Lean đóng cửa khả năng thứ hai, nên "V6 không đạt tiêu chí tiền đăng ký" trở thành phát biểu **về mô hình**.

### Giới hạn đã biết

- Kết luận áp dụng cho các bài toán đã thử, không suy rộng sang mọi miền.
- Các phép thử dùng dữ liệu mô phỏng và dữ liệu công khai; không có đối chứng với người trực trên cùng dữ liệu.
- `agent-X` là một họ mô hình duy nhất giữ cố định — kết quả H3/H4/H6/H78 **chưa kiểm lại trên họ mô hình khác**. Xem [NOTICE-AGENTS.md](NOTICE-AGENTS.md).
- Không đo được lợi thế về token hay thời gian trong thử nghiệm sub-agent.

### Cấu trúc

```
docs/         Hồ sơ nghiên cứu tự chứa + đặc tả khối 64 quẻ + khảo sát bài toán ứng viên
forecasting/  V3, V5–V9 — chuỗi thực nghiệm dự báo (tiền đăng ký + kết quả)
platform/     fuzzy_hypercube_platform — lõi, domains, pipelines, benchmarks
agent-routing/ Định tuyến agent theo trạng thái; bộ điều phối; MVP nghiên cứu
lean/         Lean4-Kinh-Dich-Pilot — kiểm chứng hình thức phép biến một hào
data/         Hướng dẫn tải dữ liệu bên thứ ba (không đóng gói trong repo)
```

### Chạy lại

Python 3.11 + NumPy. Dữ liệu bên thứ ba tải theo `data/README.md`.

```
python platform/quickstart_demo.py
```

---

## English

### The conclusion, stated first

The question: **does the 64-hexagram structure of the I Ching contribute anything measurable, set against a matched control?**

After **seven independent tests, each preregistered and each with a matched control**:

> ### No. In every test, the 64-hexagram structure and the single-line-change rule contributed nothing beyond the control.

The work is not thereby worthless, and the reason is easy to miss: **what was refuted and what was confirmed are two different things.** What works is *state-based routing with a few well-chosen flags* — and it works well. What does not work is *the 64 hexagrams* and *the single-line-change prior*. The two were conflated at the start; seven tests separated them.

> **That is the real content of this work: a hypothesis killed properly, and a usable technique left standing once the ornament fell away.**

### Formal verification

Lean 4.19.0 confirms that the V6 software **implements the specification it claims to implement**: the hexagram encoding convention, the single-line transformation, the prior matrix, and the Dirichlet update. Tables exported by Lean match V6 on **384/384** cases and check all 64 rows of the prior matrix.

> Lean does **not** prove the model forecasts correctly, nor that the I Ching has predictive value. Plainly: the machinery is proved to run correctly, and what it computes does not forecast.
>
> The value: when a model fails, either the idea is wrong or the code is wrong. This closes the second possibility, so "V6 did not meet its preregistered criteria" becomes a statement **about the model**.

### Known limitations

- Conclusions apply to the problems tested; they do not generalise to every domain.
- Tests use simulated and public data; there is no head-to-head control against a human operator on the same data.
- `agent-X` is a single model family held constant — H3/H4/H6/H78 have **not** been retested on another family. See [NOTICE-AGENTS.md](NOTICE-AGENTS.md).
- No measured token or time advantage in the sub-agent trial.

### Licence

Code: Apache-2.0 (`LICENSE`). Documentation and research reports: CC BY 4.0 (`LICENSES/CC-BY-4.0.txt`). Third-party data is not redistributed here; see `data/README.md`.

Xem thêm / See also: [NOTICE-AGENTS.md](NOTICE-AGENTS.md), [data/README.md](data/README.md)
