# Kết quả H3 — người đọc: 3 phiên agent-X độc lập (2026-11-27)

Chạy: `python h3/h3_score.py --set agent-X`. Câu trả lời gốc trong `responses/agent-X/`.
Người đọc chỉ được đọc file đề của mình, không chạy code (tự tính nhẩm). File đáp án được cất khỏi thư mục trong lúc chạy.

## Kết quả chính (40 tình huống × 3 điều kiện)

| Điều kiện | Nhóm A đúng | Nhóm B đúng | Brier C1 (thấp = tốt) | AUC C1 |
|---|---|---|---|---|
| R: chỉ số thô | 99.6% | 100% | 0.176 | 0.818 |
| PR: mô hình + số thô | 98.3% | 100% | **0.175** | **0.824** |
| PV: mô hình + tóm tắt V3 | **100%** | **0%** | 0.219 | 0.750 |
| (chỉ mô hình, không người đọc) | — | — | 0.186 | — |

| Tiêu chí tiền đăng ký | Kết quả | Đạt? |
|---|---|---|
| H3a: PV − PR nhóm A ≥ +5 điểm % | +1.7 điểm % [CI95 +0.4; +3.3] | **Không** |
| H3b: độ dài PV < 50% PR | 73% | **Không** (đã báo trước) |
| H3c: Brier PV ≤ PR + 0.01 | +0.043 [CI95 +0.018; +0.071] | **Không** |
| Cái giá nhóm B | −100 điểm % | — |

**KẾT LUẬN H3 (với người đọc agent-X): KHÔNG ĐẠT.**

## Diễn giải
1. **agent-X đọc số thô gần như không sai.** Chỉ 4/240 câu nhóm A bị sai ở PR và 1/240 ở R (lạm phát so cùng kỳ, Sahm, sản xuất). V3 loại được các lỗi này (0 lỗi), nhưng còn rất ít lỗi để loại.
2. **Bản tóm tắt V3 làm phán đoán xác suất suy thoái kém đi.** Khi đọc tóm tắt, người đọc phân biệt tháng trước suy thoái với tháng bình thường kém hơn (AUC 0.75 so với 0.82). Họ cho tháng bình thường rủi ro cao hơn (26.7% so với 24.9%) và tháng trước suy thoái rủi ro thấp hơn (42.5% so với 48.1%). Với agent-X, các dòng "hào nguy hiểm/hào động" dường như gây nhiễu nhiều hơn là giúp.
3. **Cái giá thông tin là có thật:** mọi câu về mức tuyệt đối (thất nghiệp, lãi suất Fed hiện tại) đều không trả lời được khi chỉ có bản tóm tắt.

## Giới hạn
- Người đọc là agent-X, cùng họ mô hình với người dựng thử nghiệm, và rất giỏi tính nhẩm. LLM nhỏ hơn hoặc con người có thể sai nhiều hơn khi đọc số thô, nên kết quả có thể khác. Đây là thử nghiệm nên chạy tiếp.
- 40 tình huống, 3 người đọc: sức mạnh thống kê vừa phải.
- Ngày tháng bị che nhưng mức số vẫn có thể gợi ra thời kỳ.

## Hướng kiểm tiếp (đã có sẵn bộ đề)
- Chạy cùng bộ đề với một LLM nhỏ (ví dụ Gemini Flash, GPT mini) hoặc với người đọc là con người (học viên, chuyên viên không chuyên kinh tế).
- Thử điều kiện PRV (mô hình + số thô + tóm tắt V3) để xem V3 *bổ sung* có giúp không, thay vì *thay thế* số thô.
