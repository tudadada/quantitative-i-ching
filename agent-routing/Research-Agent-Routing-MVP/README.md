# MVP Python — điều phối agent nghiên cứu theo trạng thái

Phạm vi theo Project G v1.0 ngày 09/12/2026 và 0621 đã duyệt. Một agent đọc tài liệu, dùng bộ lập kế hoạch mức 2 và đối chứng luật cố định. Giữ nguyên ICSP và các phiên bản nghiên cứu. Chưa thấy PROJECT_BRIEF.md hoặc WORK_LOG.md ở thư mục nguyên mẫu State-Routing-V2.

## Chạy thử

Python 3.10+, NumPy. Chạy từ thư mục giải nén.

    python -m state_routing.demo

Bản demo ghi demo-results/summary.json và traces.jsonl. Có thể cài SDK bằng python -m pip install . khi môi trường có đủ phụ thuộc.

## Nối vào agent

    from state_routing import Answer, StateRouter, Usage, run
    from state_routing.documents import Document, DocumentSession
    from state_routing.pilot import train

    def reader(question, visible):
        # Thay bằng lời gọi mô hình của ứng dụng và trả lại token do API báo.
        return Answer("17", ("policy",)), Usage(None)

    docs = [Document("policy", "Số hồ sơ được xử lý là 17.", primary=True)]
    counts, rates = train()
    task = DocumentSession("Số hồ sơ được xử lý là bao nhiêu?", docs, reader)
    result = run(task, StateRouter(counts, rates), budget=5)

Callback reader được gọi với câu hỏi và các tài liệu đã truy xuất. Kết quả phải có đáp án, mã tài liệu trích dẫn và Usage. Trích dẫn ngoài các tài liệu đang thấy bị loại. Đối với adapter sản xuất, truyền trực tiếp một Session đáp ứng observe(), perform(), answer(). Adapter phải tự tính token đã dùng trong từng lời gọi và đưa trạng thái lỗi hoặc không tiến triển vào Observation khi thích hợp. Tính toán trong observe() cần rẻ và không nên gọi LLM vì SDK không định khoản token ở bước quan sát.

Sáu cờ theo thứ tự là thiếu bằng chứng, mâu thuẫn, chưa xác minh, công cụ bị chặn, không tiến triển và thiếu nguồn chính. Bộ điều phối phát hành hành động và điểm kỳ vọng của các phương án đủ ngân sách. Nhật ký ghi trạng thái, ngân sách trước/sau, điểm kỳ vọng, token và thời gian. Token tổng chỉ có khi mọi bước đều khai báo lượng dùng. Ngân sách 0–5 là số đơn vị công cụ mô phỏng; cap được thực thi trước khi SDK gọi công cụ. Lời gọi tạo câu trả lời cuối và API token cần hạn mức riêng ở adapter.

DocumentSession là adapter cục bộ minh họa, xếp hạng theo từ trùng. Xác minh ở đây là kiểm tra câu trả lời có mặt nguyên văn trong tài liệu được dẫn, có thể bỏ lỡ diễn giải đúng. Đánh dấu primary phải được cấp khi nạp tài liệu. Adapter cục bộ không có công cụ mạng bị chặn. Bộ lập kế hoạch dùng bảng chuyển học từ dữ liệu mô phỏng, chưa hiệu chỉnh cho corpus thật.

## Kết quả và phạm vi

Demo tái lập 365/400 câu đúng và 3,704 đơn vị mỗi câu đúng cho luật cố định, so với 370/400 và 3,284 cho bộ lập kế hoạch. Dữ liệu này đã dùng ở nguyên mẫu, nên đây là kiểm tra tích hợp. Chưa có đo token hoặc so sánh độ đúng bằng LLM thật. Quyết định bàn giao là dùng SDK ở chế độ đối chiếu trên bộ tài liệu công khai trước khi điều khiển luồng sản xuất.
