# Thử nghiệm H3 — V3 làm lớp diễn giải trên mô hình dự báo

Thiết kế cố định trong `PREREGISTRATION_H3.md`.

## Quy trình
1. `python h3/h3_build.py` — tạo 40 tình huống (ngày tháng bị che), đề cho 3 người đọc (điều kiện xoay vòng R / PR / PV), đáp án trong `cases/answer_key.json` (không đưa cho người đọc).
2. Đưa đề cho người đọc:
   - Cả bộ: `prompts/reader_k.md` (mỗi người đọc một phiên riêng), hoặc
   - Từng đề: `prompts/reader_k/Cxx.txt` (mỗi đề một phiên mới — sạch nhất).
3. Lưu câu trả lời JSON vào `responses/reader_k.json` (hoặc `responses/<tên_LLM>/reader_k.json`).
4. `python h3/h3_score.py` (hoặc `--set <tên_LLM>`) — chấm và in kết luận H3a/H3b/H3c.

## Ghi chú trung thực
- Câu nhóm A được thiết kế trùng với 6 hào của V3, nên điều kiện PV có lợi thế theo thiết kế: thử nghiệm đo việc LLM có tính sai khi đọc số thô hay không, tức đúng giá trị mà một lớp tính sẵn có thể mang lại.
- Câu nhóm B đo cái giá: thông tin bị mất khi chỉ đưa bản tóm tắt.
- Với định dạng hiện tại, đề PV dài bằng khoảng 73% đề PR, nên H3b (dưới 50%) gần như chắc chắn **không đạt**. Điều này được báo trước, không phải kết quả.
