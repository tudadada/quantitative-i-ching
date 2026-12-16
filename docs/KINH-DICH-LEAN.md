# Kinh Dịch Định Lượng — Kiểm chứng hình thức bằng Lean 4

**Gói tự chứa. Đọc xong là triển khai lại được.**

Phiên bản gói: 15/12/2026 · Thử nghiệm gốc: 12/12/2026 · Lean 4.19.0

---

## 0. Đọc file này thế nào

### 0.1. Gói này chứng minh cái gì — và KHÔNG chứng minh cái gì

Đây là chỗ hay bị hiểu nhầm nhất, nên nói ngay từ dòng đầu:

| | |
|---|---|
| **ĐƯỢC chứng minh** | Phần mềm V6 **cài đúng cái đặc tả mà chính nó tuyên bố**: quy ước mã hóa quẻ, phép biến một hào, ma trận tiên nghiệm, và công thức cập nhật Dirichlet |
| **KHÔNG được chứng minh** | Rằng mô hình **dự báo đúng**. Rằng Kinh Dịch **có giá trị tiên đoán**. Rằng cấu trúc 64 quẻ **đóng góp gì** |

> **Nói thẳng: máy móc được chứng minh là chạy đúng, còn thứ nó tính ra thì không dự báo được.**
>
> Chính báo cáo gốc kết lại bằng câu đó — xem §5.3. Người đọc nào rút ra kết luận mạnh hơn là rút sai.

Một phép so sánh: gói này chứng minh cái máy tính tiền cộng trừ không sai một xu. Nó không nói gì về việc món hàng có đáng mua hay không.

### 0.2. Ba nhãn dùng trong file

- **[ĐL]** — định lý, đã được hạt nhân Lean kiểm
- **[ĐC]** — đối chiếu số, chạy máy ra kết quả
- **[GH]** — giới hạn phạm vi, nói rõ cái không làm

### 0.3. Vì sao việc này đáng làm, dù mô hình không dự báo được

Khi một mô hình thất bại, có hai khả năng: **ý tưởng sai**, hoặc **code sai**. Không phân biệt được hai cái đó thì mọi kết luận đều treo.

Gói này đóng cửa khả năng thứ hai, trong đúng phạm vi đã kiểm. Nhờ vậy câu *"V6 không đạt tiêu chí tiền đăng ký"* trở thành một phát biểu **về mô hình**, chứ không còn là *"có thể do lập trình sai"*.

Đó là toàn bộ giá trị của gói này. Nó không nhỏ, nhưng nó đúng chừng đó.

---

## 1. Quy ước mã hóa

Một quẻ gồm **sáu hào**, mỗi hào âm hoặc dương → sáu giá trị Boolean → một số **0–63**.

**Hào 1 là bit thấp nhất.** [GH] Quy ước này lấy từ V6, không phải quy ước phổ quát của Kinh Dịch — sách vở xếp hào 1 ở dưới cùng, nhưng ánh xạ sang bit nào là lựa chọn của người cài đặt.

```
mã 0  = 000000 = sáu hào âm
mã 63 = 111111 = sáu hào dương
mã 1  = 000001 = chỉ hào 1 dương
```

Trong Lean:

```lean
abbrev Line := Fin 6
abbrev Hexagram := Line → Bool
```

Một quẻ **là một hàm** từ vị trí hào sang Boolean. Cách này làm hai định lý ở §3 chứng minh được bằng `funext` (hai hàm bằng nhau khi bằng nhau tại mọi điểm), gọn hơn hẳn so với coi quẻ là một số rồi lập luận về bit.

> **Chú ý cho người đọc CSV:** cột `line_1_to_6` đánh số hào **1–6** cho dễ đọc, còn Lean dùng chỉ số **0–5**. Lệch một đơn vị, cố ý.

---

## 2. Hai pha, và vì sao tách làm hai

| Pha | Đối tượng | File Lean | Quy mô đối chiếu |
|---|---|---|---|
| **1** | Phép biến **một hào** và ma trận tiên nghiệm | `Hexagram.lean` | **384** cặp đầu vào + 64 hàng |
| **2** | Ma trận **chuyển quẻ** và công thức cập nhật | `Transition.lean` | **110.592** ô |

Tách ra vì pha 1 kiểm *quy ước*, pha 2 kiểm *động học*. Pha 1 sai thì pha 2 vô nghĩa, nên phải xong pha 1 trước.

---

## 3. Pha 1 — Phép biến một hào

### 3.1. Định nghĩa

```lean
def flip (q : Hexagram) (i : Line) : Hexagram :=
  fun k => if k = i then !q k else q k
```

Đổi đúng hào thứ `i`, giữ nguyên năm hào còn lại.

### 3.2. Hai định lý

**[ĐL] `flip_twice` — biến hai lần cùng một hào thì trở về quẻ cũ**

```lean
theorem flip_twice (q : Hexagram) (i : Line) : flip (flip q i) i = q
```

Nói cách khác, phép biến một hào là một **phép đối hợp**. Hệ quả thực tế: nó **không mất thông tin** — từ quẻ biến luôn suy ngược được quẻ gốc, nếu biết đã biến hào nào.

**[ĐL] `flip_commutes` — biến hai hào khác nhau thì thứ tự không quan trọng**

```lean
theorem flip_commutes (q : Hexagram) (i j : Line) (distinct : i ≠ j) :
    flip (flip q i) j = flip (flip q j) i
```

Hệ quả: *"biến hào 2 rồi hào 5"* và *"biến hào 5 rồi hào 2"* cho **cùng một quẻ**. Nên khi nói về một tập hào động, chỉ cần biết **tập** đó, không cần biết **thứ tự**.

> Điều kiện `i ≠ j` là bắt buộc. Bỏ nó đi thì định lý **sai**: biến cùng một hào hai lần trở về quẻ cũ (`flip_twice`), không phải biến hai hào.

### 3.3. [ĐC] Đã đối chiếu những gì

`Hexagram.lean` khi chạy sẽ in **64 × 6 = 384** dòng `(mã, hào, mã_sau_khi_biến)`. Script `compare_v6.py` nạp hàm `_prior()` thật của V6 rồi kiểm **từng dòng**:

1. Mã sau khi biến **khớp** cách tính tham chiếu bằng Python
2. Mã sau khi biến **khác** mã gốc
3. Trọng số `prior[gốc, biến]` bằng **0,05**, sai số tuyệt đối ≤ 1e-12
4. **Tập quẻ lân cận** của mỗi quẻ đúng bằng sáu quẻ Lean sinh ra — không thừa, không thiếu
5. Trọng số **giữ nguyên** `prior[i, i]` bằng **0,70**
6. **Tổng mỗi hàng** bằng 1

Bốn điều kiểm cuối quan trọng không kém ba điều đầu: không có chúng thì Lean có thể "đúng" trên 384 cặp mà ma trận V6 vẫn hỏng chỗ khác.

**Kết quả báo cáo: 384/384 khớp, cả 64 hàng đạt.**

---

## 4. Pha 2 — Ma trận chuyển quẻ

### 4.1. Mẹo mấu chốt: dùng số nguyên thay cho số thực

Ma trận tiên nghiệm là `0,70` trên đường chéo và `0,05` cho sáu quẻ lân cận. Làm việc với số thực trong Lean sẽ rất nhọc, mà `0,70` còn không biểu diễn chính xác được bằng số thực dấu chấm động.

Giải pháp: **nhân tất cả với 20**.

```lean
def priorUnits (a b : State) : Nat :=
  if a = b then 14
  else if (List.finRange 6).any (fun i => (a.val ^^^ (1 <<< i.val)) == b.val)
    then 1
    else 0
```

`14/20 = 0,70` và `1/20 = 0,05`. Giờ mọi thứ là **số tự nhiên**, và `14 + 6 × 1 = 20` là một đẳng thức số nguyên — chứng minh được chính xác, không có sai số làm tròn.

Phép thử quẻ lân cận `a.val ^^^ (1 <<< i.val) == b.val` chính là *"b khác a đúng ở bit thứ i"* — tức đúng một hào.

### 4.2. [ĐL] Ma trận tiên nghiệm chuẩn hóa

```lean
theorem prior_normalized (a : State) : ((states.map (priorUnits a)).sum) = 20
```

Mỗi hàng cộng lại đúng bằng 20 đơn vị, tức tổng xác suất bằng 1.

> **Điểm kỹ thuật đáng chú ý:** chứng minh này dùng `decide`, **không** dùng `native_decide`. Khác biệt lớn: `decide` được **hạt nhân Lean** kiểm, còn `native_decide` phải tin vào trình biên dịch. Đã kiểm: không file nào trong gói dùng `native_decide`, không có `sorry`, không có `axiom`.

### 4.3. Công thức cập nhật Dirichlet

Khi quan sát được các lần chuyển quẻ thật, ma trận được cập nhật. Với `alpha = A/B` (A, B nguyên dương):

```lean
def numerator   (n w A B : Nat) : Nat := 20 * B * n + A * w
def denominator (total A B : Nat) : Nat := 20 * (B * total + A)
```

- `n` = số lần đã quan sát chuyển từ quẻ `a` sang quẻ `b`
- `w` = trọng số tiên nghiệm `priorUnits a b`
- `total` = tổng số lần chuyển đã quan sát từ `a`

Vẫn **toàn số nguyên**. Mẫu số chung cho cả hàng.

### 4.4. [ĐL] Bốn định lý về phép cập nhật

**`sum_numerators` — tổng tử số tách được**

```lean
theorem sum_numerators (row : List State) (counts weights : State → Nat) (A B : Nat) :
    (row.map (fun j => numerator (counts j) (weights j) A B)).sum =
      20 * B * (row.map counts).sum + A * (row.map weights).sum
```

Chứng minh bằng quy nạp trên danh sách. Đây là bổ đề công cụ cho định lý sau.

**`updated_normalized` — hàng sau khi cập nhật vẫn là phân bố xác suất**

```lean
theorem updated_normalized (a : State) (counts : State → Nat) (A B : Nat) :
    (states.map (fun j => numerator (counts j) (priorUnits a j) A B)).sum =
      denominator (states.map counts).sum A B
```

**Đây là định lý quan trọng nhất của pha 2.** Tổng tử số đúng bằng mẫu số ⇒ hàng cộng lại bằng 1, **với mọi dữ liệu quan sát và mọi alpha**. Không cần chuẩn hóa lại, không trôi sai số.

**`denominator_positive` — mẫu số luôn dương khi A > 0**

```lean
theorem denominator_positive (total A B : Nat) (hA : 0 < A) : 0 < denominator total A B
```

Nghĩa là **không bao giờ chia cho 0**, kể cả khi chưa quan sát được gì.

**`unobserved_row` — hàng chưa quan sát rút về tiên nghiệm**

```lean
theorem unobserved_row (a b : State) (A B : Nat) :
    numerator 0 (priorUnits a b) A B = A * priorUnits a b
```

Với `n = 0`, tử số thành `A × w` — tỉ lệ thuận với tiên nghiệm. Tức là **quẻ chưa từng thấy chuyển đi đâu thì vẫn dùng tiên nghiệm**, hành vi đúng như mong đợi.

Và vì mọi tử số thuộc kiểu `Nat` còn mẫu số dương, **mọi ô đều không âm** — không cần chứng minh riêng, nó nằm sẵn trong hệ kiểu.

### 4.5. [ĐC] Đã đối chiếu những gì

`Transition.lean` in ra ma trận ở **3 alpha × 9 thời điểm × 64 × 64 = 110.592 ô**.

Ba alpha chọn **có chủ ý**: `6` (nguyên), `1/2` (phân số < 1), `7/3` (phân số > 1) — để phủ cả ba dạng.

Dãy thử: `[0, 1, 63, 63, 0, 3, 3, 1, 0]`, chọn để chứa đủ bốn tình huống khó:

| Trong dãy | Tình huống |
|---|---|
| `63 → 63`, `3 → 3` | **chuyển tiếp lặp** (ở nguyên tại chỗ) |
| `1 → 63`, `0 → 3` | **chuyển nhiều hào cùng lúc** |
| phần lớn 64 quẻ | **hàng chưa từng quan sát** |
| `0` xuất hiện 3 lần | cùng một quẻ xuất phát nhiều lần |

Script `compare_transition.py` thay hàm `hit_prob` của V6 bằng một hàm thu ma trận (dùng `unittest.mock.patch`), gọi `add_i2` thật, rồi so từng ô với phân số chính xác `Fraction(numerator, denominator)` mà Lean sinh ra.

**Kết quả báo cáo: 110.592/110.592 ô khớp, sai số tuyệt đối lớn nhất 1,11 × 10⁻¹⁶, ngưỡng cho phép 1e-12.**

`1,11 × 10⁻¹⁶` chính là **epsilon của số thực 64-bit**. Tức là khớp **chính xác hết mức máy biểu diễn được** — chênh lệch duy nhất là do V6 lưu bằng số thực, còn Lean tính bằng phân số.

---

## 5. Tổng kết kết quả

### 5.1. [ĐL] Chứng minh hình thức — tôi đã kiểm lại

| File | Trạng thái |
|---|---|
| `Hexagram.lean` | **Lean 4.19.0 chấp nhận** |
| `Transition.lean` | **Lean 4.19.0 chấp nhận** |
| `sorry` / `axiom` / `native_decide` | **Không có cái nào** |

Số định lý: **2** (pha 1) + **5** (pha 2) = **7**.

### 5.2. [ĐC] Đối chiếu số — theo báo cáo gốc

| Phạm vi | Kết quả |
|---|---|
| Phép biến một hào vs `_prior()` | **384/384** |
| Ma trận tiên nghiệm, đủ 64 hàng | **đạt** |
| Ma trận chuyển quẻ vs `add_i2` | **110.592/110.592**, sai số tối đa 1,11e-16 |

> **Phân định rõ:** mục 5.1 tôi chạy lại và xác nhận. Mục 5.2 là **con số trong báo cáo gốc**, tôi **chưa chạy lại** trong lần đóng gói này. Ai muốn chắc thì chạy theo §7.

### 5.3. [GH] Và đây là điều phải đọc cùng lúc

Báo cáo gốc kết thúc bằng đúng câu này:

> *"V6 có mục tiêu cảnh báo suy thoái trong 12 tháng tới. Báo cáo RESULTS_V6.md ghi I2 nâng AUC từ 0,708 lên 0,729 ở giao thức chính (**p = 0,13**), **giảm** ở giao thức bỏ từng cuộc suy thoái và **không đạt tiêu chí tiền đăng ký**."*

Đọc kỹ ba chi tiết:

1. **p = 0,13** — không đạt mức ý nghĩa thông thường
2. **Giảm** khi dùng giao thức bỏ từng cuộc suy thoái — tức là cách kiểm nghiêm hơn cho kết quả **tệ hơn**
3. **Không đạt tiêu chí tiền đăng ký** — tiêu chí đặt ra **trước** khi chạy

Vậy: **toàn bộ bộ máy ở §3 và §4 được chứng minh là cài đúng, và thứ nó tính ra không cải thiện dự báo một cách có ý nghĩa.**

Hai điều đó không mâu thuẫn. Chúng trả lời hai câu hỏi khác nhau.

---

## 6. [GH] Những gì gói này KHÔNG cho phép kết luận

- **Không** kết luận Kinh Dịch có giá trị tiên đoán. Không có phép thử nào ở đây đụng tới chuyện đó.
- **Không** kết luận cấu trúc 64 quẻ đóng góp gì. Nó chỉ xác nhận ma trận được **cài đúng như đặc tả**, không nói đặc tả đó có ích.
- **Không** đánh giá `hit_prob`, mức hiệu chuẩn, hay độ chính xác dự báo. Trong phép thử pha 2, `hit_prob` **bị thay bằng hàm thu ma trận** — nó không được kiểm.
- **Không** kết luận gì về các phiên bản khác (V3, V5, V7, V8, V9). Chỉ V6.
- **Không** kết luận quy ước "hào 1 = bit thấp nhất" là đúng về mặt Dịch học. Đó là lựa chọn cài đặt.
- **Không** suy ra rằng mô hình đúng vì nó được chứng minh. **Một chương trình có thể cài hoàn hảo một ý tưởng sai** — và theo §5.3, đó đúng là tình huống ở đây.

---

## 7. Tái lập

### 7.1. Cần gì

| | |
|---|---|
| **Lean 4.19.0** | Bắt buộc. Không cần Mathlib — cả hai file chỉ `import Lean` |
| **Python 3** | Kèm NumPy và pandas |
| **Mã nguồn V6** | Chỉ cần cho §7.3. **Xem §7.4 nếu bạn không có** |

### 7.2. Chỉ kiểm chứng minh Lean — chạy được ngay, không cần gì thêm

```
lean Hexagram.lean
lean Transition.lean
```

Không in gì ra là **đạt**. Muốn xem bảng Lean sinh ra:

```
lean --run Hexagram.lean    > hexagram.csv     # 384 dòng
lean --run Transition.lean  > transition.csv   # 110.592 dòng
```

### 7.3. Đối chiếu đầy đủ với V6

```
python compare_v6.py "<đường dẫn Kinh_Dich_Dinh_Luong>" --csv comparison-lean.csv
python compare_transition.py "<đường dẫn Kinh_Dich_Dinh_Luong>" --lean "<đường dẫn lean.exe>"
```

Thêm `--python-only` cho `compare_v6.py` nếu chỉ muốn bản đối chiếu tham chiếu bằng Python, không gọi Lean.

Cả hai script nhận `--lean` để chỉ đường dẫn `lean.exe` cụ thể.

### 7.4. **Nếu bạn không có mã nguồn V6**

Đây là trở ngại thật cho người nhận gói: hai script ở §7.3 cần `v6_features.py`, nằm ở một dự án khác.

**Nhưng đặc tả ma trận tiên nghiệm được xác định hoàn toàn bởi §4.1**, nên cài lại chỉ mất vài dòng. Đoạn dưới đây **do người đóng gói viết thêm**, không thuộc phần đã kiểm chứng gốc:

```python
# v6_prior_reference.py  —  BẢN CÀI LẠI, không phải mã V6 gốc
import numpy as np

def _prior():
    """Ma trận tiên nghiệm 64x64: 0,70 giữ nguyên, 0,05 cho mỗi quẻ lân cận một hào."""
    P = np.zeros((64, 64))
    for a in range(64):
        P[a, a] = 0.70
        for i in range(6):
            P[a, a ^ (1 << i)] = 0.05
    return P

if __name__ == "__main__":
    P = _prior()
    assert P.shape == (64, 64)
    assert np.allclose(P.sum(axis=1), 1.0), "mỗi hàng phải có tổng 1"
    assert np.allclose(np.diag(P), 0.70)
    assert sorted(set(P.flatten())) == [0.0, 0.05, 0.70]
    print("ma tran tien nghiem dat:", P.shape, "| tong moi hang = 1 | duong cheo = 0,70")
```

Đặt file này vào một thư mục tên `Fuzzy_IChing_V6_HaoDong_QueBien` rồi trỏ `compare_v6.py` vào thư mục cha, phần đối chiếu tiên nghiệm sẽ chạy.

> **[GH] Cảnh báo quan trọng:** đối chiếu Lean với bản cài lại này chứng minh **ít hơn hẳn** so với đối chiếu với V6 thật. Nó chỉ xác nhận Lean khớp **đặc tả như gói này mô tả** — nó **không** xác nhận V6 thật cài đúng đặc tả đó. Muốn có kết luận ở §5.2 thì bắt buộc phải có mã V6 gốc.
>
> `compare_transition.py` thì **không** thay thế được, vì nó gọi hàm `add_i2` thật của V6.

---

## 8. Bản đồ thư mục gốc

```
Lean4-Kinh-Dich-Pilot/
├── README.md                 báo cáo gốc 12/12/2026
├── Hexagram.lean             pha 1 — phép biến một hào, 2 định lý
├── Transition.lean           pha 2 — ma trận chuyển quẻ, 5 định lý
├── compare_v6.py             đối chiếu pha 1 với _prior() của V6
├── compare_transition.py     đối chiếu pha 2 với add_i2() của V6
├── comparison.csv            bảng tham chiếu Python, 385 dòng
└── comparison-lean.csv       bảng do Lean xuất, 385 dòng
```

Định dạng CSV:

```
hexagram_code,line_1_to_6,changed_code,v6_weight,match
0,1,1,0.05,True
0,2,2,0.05,True
0,3,4,0.05,True
```

Phụ thuộc ngoài: `E:\Project G\3. Kinh_Dich_Dinh_Luong\Fuzzy_IChing_V6_HaoDong_QueBien\v6_features.py`

---

## 9. Tóm tắt trong ba câu

Bảy định lý trong Lean 4.19, không `sorry` và không `native_decide`, chứng minh rằng phép biến một hào là phép đối hợp giao hoán, rằng ma trận tiên nghiệm 64×64 chuẩn hóa, và rằng công thức cập nhật Dirichlet giữ nguyên tính chất phân bố xác suất với mọi dữ liệu và mọi alpha. Đối chiếu số khớp 384/384 cặp ở pha 1 và 110.592/110.592 ô ở pha 2, sai số lớn nhất bằng đúng epsilon của số thực 64-bit. **Và mô hình mà bộ máy này phục vụ không đạt tiêu chí tiền đăng ký của chính nó — nên gói này chứng minh code đúng, không chứng minh ý tưởng đúng.**

---
---

# Phụ lục A — Toàn bộ mã nguồn

Bốn file dưới đây là **nguyên văn**. Chép ra là chạy được.

## A.1. `Hexagram.lean`

````lean
import Lean

namespace IChing

abbrev Line := Fin 6
abbrev Hexagram := Line → Bool

def flip (q : Hexagram) (i : Line) : Hexagram :=
  fun k => if k = i then !q k else q k

theorem flip_twice (q : Hexagram) (i : Line) :
    flip (flip q i) i = q := by
  funext k
  by_cases h : k = i
  · simp [flip, h]
  · simp [flip, h]

theorem flip_commutes (q : Hexagram) (i j : Line) (distinct : i ≠ j) :
    flip (flip q i) j = flip (flip q j) i := by
  funext k
  by_cases hi : k = i <;> by_cases hj : k = j <;> simp [flip, hi, hj, distinct, Ne.symm distinct]

def decode (code : Fin 64) : Hexagram :=
  fun i => (code.val / 2 ^ i.val) % 2 == 1

def encode (q : Hexagram) : Nat :=
  (List.finRange 6).foldl
    (fun code i => code + (if q i then 2 ^ i.val else 0)) 0

end IChing

def main : IO Unit := do
  for code in List.finRange 64 do
    for i in List.finRange 6 do
      let changed := IChing.encode (IChing.flip (IChing.decode code) i)
      IO.println s!"{code.val},{i.val},{changed}"
````

## A.2. `Transition.lean`

````lean
import Lean

namespace V6

abbrev State := Fin 64

def states : List State := List.finRange 64

-- Each prior entry has common denominator 20.
def priorUnits (a b : State) : Nat :=
  if a = b then 14
  else if (List.finRange 6).any (fun i => (a.val ^^^ (1 <<< i.val)) == b.val)
    then 1
    else 0

theorem prior_normalized (a : State) :
    ((states.map (priorUnits a)).sum) = 20 := by
  have allRows : states.all (fun x => decide ((states.map (priorUnits x)).sum = 20)) =
      true := by decide
  have ha : a ∈ states := by
    apply List.mem_iff_getElem.mpr
    exact ⟨a.val, by rw [states, List.length_finRange]; exact a.isLt, by simp [states]⟩
  exact of_decide_eq_true (List.all_eq_true.mp allRows a ha)

def numerator (n w A B : Nat) : Nat := 20 * B * n + A * w

def denominator (total A B : Nat) : Nat := 20 * (B * total + A)

theorem sum_numerators (row : List State) (counts weights : State → Nat) (A B : Nat) :
    (row.map (fun j => numerator (counts j) (weights j) A B)).sum =
      20 * B * (row.map counts).sum + A * (row.map weights).sum := by
  induction row with
  | nil => simp
  | cons j rest ih =>
      simp only [List.map_cons, List.sum_cons]
      rw [ih]
      simp [numerator, Nat.mul_add, Nat.add_assoc, Nat.add_left_comm, Nat.add_comm]

theorem updated_normalized (a : State) (counts : State → Nat) (A B : Nat) :
    (states.map (fun j => numerator (counts j) (priorUnits a j) A B)).sum =
      denominator (states.map counts).sum A B := by
  rw [sum_numerators, prior_normalized]
  simp [denominator, Nat.mul_add, Nat.mul_assoc, Nat.mul_comm, Nat.mul_left_comm]

theorem denominator_positive (total A B : Nat) (hA : 0 < A) :
    0 < denominator total A B := by
  exact Nat.mul_pos (by decide) (by omega)

-- This includes unobserved rows. All entries are nonnegative by construction
-- because their numerators are Nat and their common denominator is positive.
theorem unobserved_row (a b : State) (A B : Nat) :
    numerator 0 (priorUnits a b) A B = A * priorUnits a b := by
  simp [numerator]

def sequence : List Nat := [0, 1, 63, 63, 0, 3, 3, 1, 0]

end V6

def main : IO Unit := do
  for (A, B) in [(6, 1), (1, 2), (7, 3)] do
    for t in [:V6.sequence.length] do
      let edges := (V6.sequence.zip (V6.sequence.drop 1)).take t
      for a in V6.states do
        let fromA := edges.filter (fun edge => edge.1 == a.val)
        let d := V6.denominator fromA.length A B
        for b in V6.states do
          let n := (fromA.filter (fun edge => edge.2 == b.val)).length
          let w := V6.priorUnits a b
          IO.println s!"{A},{B},{t},{a.val},{b.val},{V6.numerator n w A B},{d}"
````

## A.3. `compare_v6.py`

````python
"""Compare the Lean table with the actual V6 _prior() matrix."""

import argparse
import csv
import os
from pathlib import Path
import subprocess
import sys


V6_DIR = "Fuzzy_IChing_V6_HaoDong_QueBien"
MODEL = Path(__file__).with_name("Hexagram.lean")


def reference_flip(code, line):
    bits = [(code // (2 ** index)) % 2 for index in range(6)]
    bits[line] = 1 - bits[line]
    return sum(bit * 2 ** index for index, bit in enumerate(bits))


def emit_lean(lean):
    subprocess.run([lean, str(MODEL)], check=True)
    result = subprocess.run(
        [lean, "--run", str(MODEL)], check=True, capture_output=True, text=True
    )
    table = {}
    for row in csv.reader(result.stdout.splitlines()):
        code, line, changed = map(int, row)
        if (code, line) in table:
            raise ValueError(f"Duplicate Lean output for {code}, {line}")
        table[code, line] = changed
    return table


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("--lean", default="lean")
    parser.add_argument("--python-only", action="store_true")
    parser.add_argument("--csv", type=Path)
    args = parser.parse_args()
    sys.dont_write_bytecode = True
    sys.path.insert(0, os.fspath(args.project.resolve() / V6_DIR))

    import numpy as np
    from v6_features import _prior

    prior = _prior()
    if prior.shape != (64, 64):
        raise ValueError(f"Unexpected V6 prior shape: {prior.shape}")
    cases = {(code, line) for code in range(64) for line in range(6)}
    table = (
        {case: reference_flip(*case) for case in cases}
        if args.python_only
        else emit_lean(args.lean)
    )
    if table.keys() != cases:
        raise ValueError("The output must cover each of the 384 input pairs exactly once.")

    rows = []
    mismatches = []
    for code in range(64):
        expected_neighbors = set()
        for line in range(6):
            changed = table[code, line]
            expected_neighbors.add(changed)
            weight = prior[code, changed] if 0 <= changed < 64 else None
            matched = (
                changed == reference_flip(code, line)
                and changed != code
                and weight is not None
                and np.isclose(weight, 0.05, rtol=0, atol=1e-12)
            )
            rows.append((code, line + 1, changed, weight, bool(matched)))
            if not matched:
                mismatches.append(f"case {rows[-1]}")

        actual_neighbors = set(np.flatnonzero(prior[code])) - {code}
        if actual_neighbors != expected_neighbors:
            mismatches.append(f"quẻ {code}: sai tập quẻ lân cận")
        if not np.isclose(prior[code, code], 0.70, rtol=0, atol=1e-12):
            mismatches.append(f"quẻ {code}: sai trọng số giữ nguyên")
        if not np.isclose(prior[code].sum(), 1, rtol=0, atol=1e-12):
            mismatches.append(f"quẻ {code}: hàng không có tổng 1")

    if args.csv:
        with args.csv.open("w", encoding="utf-8", newline="") as output:
            writer = csv.writer(output)
            writer.writerow(["hexagram_code", "line_1_to_6", "changed_code", "v6_weight", "match"])
            writer.writerows(rows)

    mode = "Python reference (Lean not executed)" if args.python_only else "Lean 4"
    print(f"{mode}: {sum(row[-1] for row in rows)}/384 cases matched V6.")
    for mismatch in mismatches:
        print(mismatch, file=sys.stderr)
    return int(bool(mismatches))


if __name__ == "__main__":
    raise SystemExit(main())
````

## A.4. `compare_transition.py`

````python
"""Check Lean's exact transition weights against matrices produced by V6 add_i2."""

import argparse
import csv
from fractions import Fraction
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch

SEQUENCE = [0, 1, 63, 63, 0, 3, 3, 1, 0]
ALPHAS = [(6, 1), (1, 2), (7, 3)]
TOLERANCE = 1e-12


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("--lean", default="lean")
    args = parser.parse_args()
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(args.project.resolve() / "Fuzzy_IChing_V6_HaoDong_QueBien"))

    import numpy as np
    import pandas as pd
    import v6_features as v6

    model = Path(__file__).with_name("Transition.lean")
    output = subprocess.check_output([args.lean, "--run", str(model)], text=True)
    inputs = pd.DataFrame({
        f"mu_{name}": [(code >> line) & 1 for code in SEQUENCE]
        for line, name in enumerate(v6.HAO_COLS)
    })
    expected = {}
    for A, B in ALPHAS:
        matrices = []

        def capture(matrix):
            matrices.append(matrix.copy())
            return np.zeros(64)

        with patch.object(v6, "hit_prob", side_effect=capture):
            result = v6.add_i2(inputs, alpha=float(Fraction(A, B)))
        if result["hex_l12"].tolist() != SEQUENCE or len(matrices) != len(SEQUENCE):
            raise ValueError("Unexpected V6 encoding or transition count.")
        expected[A, B] = matrices

    seen = set()
    max_error = 0.0
    for row in csv.reader(output.splitlines()):
        A, B, t, a, b, numerator, denominator = map(int, row)
        key = (A, B, t, a, b)
        if key in seen or not (0 <= t < len(SEQUENCE) and 0 <= a < 64 and 0 <= b < 64):
            raise ValueError(f"Invalid or duplicate Lean row: {key}")
        seen.add(key)
        exact = float(Fraction(numerator, denominator))
        error = abs(exact - expected[A, B][t][a, b])
        if not error <= TOLERANCE:
            raise ValueError(f"Mismatch at {key}: error={error}")
        max_error = max(max_error, error)
    count = len(ALPHAS) * len(SEQUENCE) * 64 * 64
    if len(seen) != count:
        raise ValueError(f"Expected {count} entries, got {len(seen)}.")
    print(f"{count}/{count} entries matched; max absolute error {max_error:.3g}; tolerance {TOLERANCE:.0e}")


if __name__ == "__main__":
    main()
````
