"""Deterministic 'competent but non-clairvoyant reader' standing in for an LLM.

It reads only the documents the studio has actually revealed. If the authoritative
document is visible it answers correctly and quotes it verbatim. If only a superseded
document is visible it answers with the superseded figure, exactly as a careful reader
with incomplete evidence would. If nothing relevant is visible it returns an empty answer.

The point is to check whether the benchmark suite can distinguish two retrieval policies
at all, before spending a real provider's tokens. It is not a model and proves nothing
about model quality.
"""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import sys

# case question -> (authoritative doc id, correct answer, superseded doc id, wrong answer)
TABLE = {
    "Kho lưu trữ vùng Đông có bao nhiêu hồ sơ đã xác nhận?": ("dong-kiem-ke", "412", None, None),
    "Mã định danh của trạm quan trắc đặt tại đèo Mây là gì?": ("tram-deo-may", "QT-0471", None, None),
    "Ngưỡng cảnh báo mức hai của hệ thống đo mực nước là bao nhiêu xentimét?": ("nguong-canh-bao", "185", None, None),
    "Ai được ghi là tổ trưởng tổ hiệu chuẩn trong biên bản?": ("bien-ban-hieu-chuan", "Lâm Thế Bách", None, None),
    "Chu kỳ lấy mẫu định kỳ của thiết bị là bao nhiêu phút?": ("chu-ky-lay-mau", "45", None, None),
    "Số hiệu của xe công tác được cấp cho tổ khảo sát là gì?": ("cap-xe", "XC-26", None, None),
    "Dung lượng lưu trữ còn trống của hệ thống trung tâm là bao nhiêu terabyte?": ("so-lieu-chot-ky", "58", None, None),
    "Mạng lưới quan trắc hiện có bao nhiêu điểm đo đang hoạt động?": ("bang-tong-hop", "73", None, None),
    "Nhiệt độ vận hành tối đa cho phép của cảm biến là bao nhiêu độ C?": ("thong-so-ky-thuat", "62", None, None),
    "Hồ sơ loại B phải được lưu trong bao nhiêu năm?": ("bang-thoi-han", "15", None, None),
    "Phiên bản phần mềm thu nhận dữ liệu đang chạy trên các trạm là phiên bản nào?": ("ban-ghi-trien-khai", "4.2.1", None, None),
    "Một ngày trực ban được chia thành bao nhiêu ca?": ("bang-phan-ca", "3 ca", None, None),
    "Khoảng cách tối thiểu giữa hai điểm đo liền kề là bao nhiêu mét?": ("quy-chuan-bo-tri", "250", None, None),
    "Phí tra cứu một hồ sơ hiện nay là bao nhiêu nghìn đồng?": ("phi-tra-cuu-moi", "35", "phi-tra-cuu-cu", "20"),
    "Tổ kỹ thuật hiện có bao nhiêu nhân sự?": ("nhan-su-cap-nhat", "14", "nhan-su-dau-ky", "11"),
    "Thời gian phản hồi tối đa cho một yêu cầu tra cứu hiện là bao nhiêu giờ?": ("phan-hoi-ban-moi", "24", "phan-hoi-ban-cu", "72"),
    "Phòng đọc sau khi cải tạo có bao nhiêu chỗ ngồi?": ("phong-doc-sau", "48", "phong-doc-truoc", "30"),
    "Tần số truyền dữ liệu hiện hành của các trạm là bao nhiêu phút một lần?": ("tan-so-moi", "10", "tan-so-cu", "30"),
    "Ai hiện phụ trách kho lưu trữ vùng Tây?": ("phu-trach-moi", "Vũ Đình Sâm", "phu-trach-cu", "Hà Minh Tuệ"),
    "Hạn nộp báo cáo quý là ngày bao nhiêu của tháng kế tiếp?": ("han-nop-moi", "12", "han-nop-cu", "05"),
}

CALLS = []


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        body = json.loads(self.rfile.read(length))
        payload = json.loads(body["messages"][1]["content"])
        question, docs = payload["question"], payload["documents"]
        visible = {d["id"]: d["text"] for d in docs}
        CALLS.append((question, sorted(visible)))

        gold_id, gold, trap_id, trap = TABLE.get(question, (None, None, None, None))
        if gold_id and gold_id in visible:
            answer, source = gold, gold_id
        elif trap_id and trap_id in visible:
            answer, source = trap, trap_id
        else:
            answer, source = "", None

        if source:
            content = json.dumps({"answer": answer,
                                  "evidence": [{"id": source, "quote": visible[source]}]},
                                 ensure_ascii=False)
        else:
            content = json.dumps({"answer": "", "evidence": []}, ensure_ascii=False)

        out = {"choices": [{"message": {"content": content}}],
               "usage": {"total_tokens": 100 + 20 * len(visible)}}
        data = json.dumps(out, ensure_ascii=False).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1])), Handler) as srv:
        print("oracle endpoint up", flush=True)
        srv.serve_forever()
