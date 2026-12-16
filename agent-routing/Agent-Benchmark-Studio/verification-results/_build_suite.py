"""Build a 20-case benchmark suite for the studio's live comparison.

Corpus and questions are written by the verifier. The organisation, people and figures
are fictional; nothing here describes a real entity. This is a mechanics-and-routing
test suite, not an independent benchmark — the report must say so.

Design, so the suite actually exercises the routing decisions rather than one lookup:
  * easy (6)      the answer sits in the highest word-overlap document
  * buried (7)    the answer sits in a low-overlap document, so search depth matters
  * conflict (7)  a high-overlap document carries a superseded figure and the correct
                  document carries the current one, so verification matters

DocumentSession ranks documents by word overlap with the question, reveals 1 document per
`search` and 2 per `verify`, so the placement above is what makes a case cheap or dear.
"""
import json
import urllib.error
import urllib.request

STUDIO = "http://127.0.0.1:8767"

CASES = [
    # ---------------- easy: answer in the top-overlap document ----------------
    {"id": "e1-ho-so", "kind": "easy",
     "question": "Kho lưu trữ vùng Đông có bao nhiêu hồ sơ đã xác nhận?",
     "answers": ["412", "412 hồ sơ"],
     "documents": [
         {"id": "dong-kiem-ke", "primary": True,
          "text": "Biên bản kiểm kê kho lưu trữ vùng Đông ghi nhận 412 hồ sơ đã xác nhận "
                  "tại thời điểm chốt sổ. Số hồ sơ chờ xác nhận là 37."},
         {"id": "dong-gio-mo",
          "text": "Kho lưu trữ vùng Đông mở cửa từ thứ Hai đến thứ Sáu. Khách tra cứu hồ sơ "
                  "cần đăng ký trước một ngày."},
         {"id": "tay-kiem-ke",
          "text": "Kho lưu trữ vùng Tây ghi nhận 268 hồ sơ đã xác nhận và 12 hồ sơ chờ xác nhận."},
     ]},
    {"id": "e2-ma-tram", "kind": "easy",
     "question": "Mã định danh của trạm quan trắc đặt tại đèo Mây là gì?",
     "answers": ["QT-0471", "QT0471"],
     "documents": [
         {"id": "tram-deo-may", "primary": True,
          "text": "Trạm quan trắc đặt tại đèo Mây có mã định danh QT-0471. Trạm bắt đầu "
                  "truyền dữ liệu liên tục từ chu kỳ thứ ba."},
         {"id": "tram-khac",
          "text": "Trạm quan trắc tại bãi Sỏi có mã định danh QT-0918. Trạm tại cửa Rạch có "
                  "mã QT-0233."},
         {"id": "deo-may-dia-hinh",
          "text": "Đèo Mây nằm ở độ cao trung bình 960 mét. Đường lên đèo có bốn khúc quanh gấp."},
     ]},
    {"id": "e3-nguong-canh-bao", "kind": "easy",
     "question": "Ngưỡng cảnh báo mức hai của hệ thống đo mực nước là bao nhiêu xentimét?",
     "answers": ["185", "185 cm", "185 xentimét"],
     "documents": [
         {"id": "nguong-canh-bao", "primary": True,
          "text": "Hệ thống đo mực nước đặt ngưỡng cảnh báo mức một tại 140 xentimét, ngưỡng "
                  "cảnh báo mức hai tại 185 xentimét và ngưỡng mức ba tại 220 xentimét."},
         {"id": "quy-trinh-canh-bao",
          "text": "Khi hệ thống đo vượt ngưỡng cảnh báo, trực ban phải ghi nhật ký trong vòng "
                  "mười phút và thông báo cho tổ kỹ thuật."},
     ]},
    {"id": "e4-ten-to-truong", "kind": "easy",
     "question": "Ai được ghi là tổ trưởng tổ hiệu chuẩn trong biên bản?",
     "answers": ["Lâm Thế Bách", "Lam The Bach"],
     "documents": [
         {"id": "bien-ban-hieu-chuan", "primary": True,
          "text": "Biên bản hiệu chuẩn ghi tổ trưởng tổ hiệu chuẩn là Lâm Thế Bách. Thành viên "
                  "gồm Đỗ Quỳnh Trang và Phan Hữu Nghị."},
         {"id": "to-khac",
          "text": "Tổ vận hành có tổ trưởng là Ngô Bảo Khánh. Tổ an toàn có tổ trưởng là "
                  "Trịnh Mai Lan."},
     ]},
    {"id": "e5-chu-ky", "kind": "easy",
     "question": "Chu kỳ lấy mẫu định kỳ của thiết bị là bao nhiêu phút?",
     "answers": ["45", "45 phút"],
     "documents": [
         {"id": "chu-ky-lay-mau", "primary": True,
          "text": "Thiết bị thực hiện chu kỳ lấy mẫu định kỳ mỗi 45 phút. Chu kỳ lấy mẫu tăng "
                  "cường rút xuống 15 phút khi có cảnh báo."},
         {"id": "bao-tri",
          "text": "Thiết bị cần bảo trì sau mỗi 2.000 giờ hoạt động hoặc sau mỗi chu kỳ mùa mưa."},
     ]},
    {"id": "e6-so-hieu-xe", "kind": "easy",
     "question": "Số hiệu của xe công tác được cấp cho tổ khảo sát là gì?",
     "answers": ["XC-26", "XC26"],
     "documents": [
         {"id": "cap-xe", "primary": True,
          "text": "Tổ khảo sát được cấp xe công tác số hiệu XC-26. Xe này chỉ dùng cho tuyến "
                  "khảo sát phía bắc."},
         {"id": "xe-khac",
          "text": "Tổ hậu cần dùng xe công tác số hiệu XC-11. Tổ y tế dùng xe số hiệu XC-40."},
         {"id": "tuyen-bac",
          "text": "Tuyến khảo sát phía bắc dài 83 kilômét và đi qua bốn điểm dừng bắt buộc."},
     ]},

    # ---------------- buried: answer in a low-overlap document ----------------
    {"id": "b1-dung-luong", "kind": "buried",
     "question": "Dung lượng lưu trữ còn trống của hệ thống trung tâm là bao nhiêu terabyte?",
     "answers": ["58", "58 TB", "58 terabyte"],
     "documents": [
         {"id": "he-thong-trung-tam-mo-ta",
          "text": "Hệ thống trung tâm quản lý toàn bộ dung lượng lưu trữ của các kho vùng. Hệ "
                  "thống trung tâm được nâng cấp theo từng giai đoạn và dung lượng lưu trữ "
                  "được rà soát hằng quý."},
         {"id": "he-thong-trung-tam-quy-trinh",
          "text": "Khi dung lượng lưu trữ của hệ thống trung tâm xuống thấp, bộ phận kỹ thuật "
                  "phải lập báo cáo về dung lượng còn trống và trình phương án mở rộng."},
         {"id": "so-lieu-chot-ky", "primary": True,
          "text": "Số liệu chốt kỳ: tổng sức chứa 240, đã dùng 182, còn trống 58. Đơn vị tính "
                  "là terabyte."},
     ]},
    {"id": "b2-so-diem-do", "kind": "buried",
     "question": "Mạng lưới quan trắc hiện có bao nhiêu điểm đo đang hoạt động?",
     "answers": ["73", "73 điểm", "73 điểm đo"],
     "documents": [
         {"id": "mang-luoi-gioi-thieu",
          "text": "Mạng lưới quan trắc được xây dựng theo từng đợt. Mỗi điểm đo trong mạng lưới "
                  "quan trắc đều có hồ sơ kỹ thuật riêng và được đánh số theo vùng."},
         {"id": "mang-luoi-quy-dinh",
          "text": "Một điểm đo của mạng lưới quan trắc chỉ được coi là đang hoạt động khi truyền "
                  "dữ liệu đủ ba chu kỳ liên tiếp."},
         {"id": "bang-tong-hop", "primary": True,
          "text": "Bảng tổng hợp cuối kỳ: đang hoạt động 73, tạm dừng 9, đã tháo bỏ 4."},
     ]},
    {"id": "b3-nhiet-do-nguong", "kind": "buried",
     "question": "Nhiệt độ vận hành tối đa cho phép của cảm biến là bao nhiêu độ C?",
     "answers": ["62", "62 độ C", "62 do C"],
     "documents": [
         {"id": "cam-bien-gioi-thieu",
          "text": "Cảm biến được thiết kế cho điều kiện ngoài trời. Nhiệt độ vận hành của cảm "
                  "biến ảnh hưởng trực tiếp tới sai số đo và tuổi thọ thiết bị."},
         {"id": "cam-bien-khuyen-nghi",
          "text": "Khuyến nghị không để cảm biến tiếp xúc nắng trực tiếp, vì nhiệt độ vận hành "
                  "vượt mức cho phép sẽ làm cảm biến tự ngắt."},
         {"id": "thong-so-ky-thuat", "primary": True,
          "text": "Thông số kỹ thuật: dải làm việc từ âm 10 đến 62. Vượt giới hạn trên, mạch bảo "
                  "vệ sẽ ngắt. Đơn vị là độ C."},
     ]},
    {"id": "b4-thoi-han-luu", "kind": "buried",
     "question": "Hồ sơ loại B phải được lưu trong bao nhiêu năm?",
     "answers": ["15", "15 năm"],
     "documents": [
         {"id": "ho-so-phan-loai",
          "text": "Hồ sơ được phân thành loại A, loại B và loại C. Hồ sơ loại B gồm tài liệu "
                  "nghiệp vụ thường xuyên và chiếm phần lớn khối lượng hồ sơ phải lưu."},
         {"id": "ho-so-thu-tuc",
          "text": "Khi hết thời hạn lưu, hồ sơ loại B phải được lập biên bản trước khi chuyển "
                  "sang bước xử lý tiếp theo."},
         {"id": "bang-thoi-han", "primary": True,
          "text": "Bảng thời hạn: loại A lưu 30, loại B lưu 15, loại C lưu 5. Đơn vị là năm."},
     ]},
    {"id": "b5-ma-phien-ban", "kind": "buried",
     "question": "Phiên bản phần mềm thu nhận dữ liệu đang chạy trên các trạm là phiên bản nào?",
     "answers": ["4.2.1", "v4.2.1"],
     "documents": [
         {"id": "phan-mem-mo-ta",
          "text": "Phần mềm thu nhận dữ liệu chạy trên toàn bộ các trạm và chịu trách nhiệm đóng "
                  "gói dữ liệu trước khi truyền về trung tâm."},
         {"id": "phan-mem-ke-hoach",
          "text": "Kế hoạch nâng cấp phần mềm thu nhận dữ liệu lên phiên bản kế tiếp đang chờ "
                  "phê duyệt và chưa được triển khai trên trạm nào."},
         {"id": "ban-ghi-trien-khai", "primary": True,
          "text": "Bản ghi triển khai: toàn bộ trạm hiện chạy 4.2.1. Bản 4.3.0 còn trong phòng thử."},
     ]},
    {"id": "b6-so-ca-truc", "kind": "buried",
     "question": "Một ngày trực ban được chia thành bao nhiêu ca?",
     # bare "ba" is dropped: it is too short to be distinguishable from ordinary prose
     "answers": ["3 ca", "ba ca"],
     "documents": [
         {"id": "truc-ban-nhiem-vu",
          "text": "Trực ban theo dõi tín hiệu liên tục trong ngày. Mỗi ca trực ban phải ghi nhật "
                  "ký đầy đủ và bàn giao cho ca sau."},
         {"id": "truc-ban-dieu-kien",
          "text": "Nhân sự trực ban phải qua tập huấn trước khi nhận ca. Không được trực hai ca "
                  "liền trong cùng một ngày."},
         {"id": "bang-phan-ca", "primary": True,
          "text": "Bảng phân ca: ca sáng 6 giờ đến 14 giờ, ca chiều 14 giờ đến 22 giờ, ca đêm "
                  "22 giờ đến 6 giờ."},
     ]},
    {"id": "b7-khoang-cach", "kind": "buried",
     "question": "Khoảng cách tối thiểu giữa hai điểm đo liền kề là bao nhiêu mét?",
     "answers": ["250", "250 m", "250 mét"],
     "documents": [
         {"id": "diem-do-bo-tri",
          "text": "Hai điểm đo liền kề không được bố trí quá gần nhau, vì vùng ảnh hưởng của "
                  "chúng sẽ chồng lấn và làm sai lệch số liệu tổng hợp."},
         {"id": "diem-do-dia-hinh",
          "text": "Ở địa hình dốc, khoảng cách giữa hai điểm đo liền kề có thể phải tăng thêm "
                  "để bảo đảm an toàn khi lắp đặt."},
         {"id": "quy-chuan-bo-tri", "primary": True,
          "text": "Quy chuẩn bố trí: giới hạn dưới 250, giá trị khuyến nghị 400, giới hạn trên "
                  "1.200. Đơn vị là mét."},
     ]},

    # ---------------- conflict: a superseded figure sits in a high-overlap doc ------------
    {"id": "c1-phi-tra-cuu", "kind": "conflict",
     "question": "Phí tra cứu một hồ sơ hiện nay là bao nhiêu nghìn đồng?",
     "answers": ["35", "35 nghìn", "35 nghìn đồng"],
     "documents": [
         {"id": "phi-tra-cuu-cu",
          "text": "Phí tra cứu một hồ sơ là 20 nghìn đồng. Biểu phí tra cứu hồ sơ này áp dụng "
                  "cho kỳ trước và đã hết hiệu lực."},
         {"id": "phi-tra-cuu-moi", "primary": True,
          "text": "Biểu phí hiện hành: phí tra cứu một hồ sơ là 35 nghìn đồng, thay thế toàn bộ "
                  "biểu phí của kỳ trước."},
         {"id": "phi-mien",
          "text": "Một số đối tượng được miễn phí tra cứu hồ sơ theo quy định riêng."},
     ]},
    {"id": "c2-so-nhan-su", "kind": "conflict",
     "question": "Tổ kỹ thuật hiện có bao nhiêu nhân sự?",
     "answers": ["14", "14 người", "14 nhân sự"],
     "documents": [
         {"id": "nhan-su-dau-ky",
          "text": "Đầu kỳ, tổ kỹ thuật có 11 nhân sự. Con số nhân sự của tổ kỹ thuật này được "
                  "ghi trong báo cáo đầu kỳ và chưa tính các đợt tuyển bổ sung."},
         {"id": "nhan-su-cap-nhat", "primary": True,
          "text": "Sau hai đợt tuyển bổ sung, tổ kỹ thuật hiện có 14 nhân sự. Đây là số liệu "
                  "cập nhật mới nhất."},
     ]},
    {"id": "c3-thoi-gian-phan-hoi", "kind": "conflict",
     "question": "Thời gian phản hồi tối đa cho một yêu cầu tra cứu hiện là bao nhiêu giờ?",
     "answers": ["24", "24 giờ"],
     "documents": [
         {"id": "phan-hoi-ban-cu",
          "text": "Thời gian phản hồi tối đa cho một yêu cầu tra cứu là 72 giờ. Mức thời gian "
                  "phản hồi này thuộc bản quy định đã được thay thế."},
         {"id": "phan-hoi-ban-moi", "primary": True,
          "text": "Bản quy định đang có hiệu lực rút thời gian phản hồi tối đa cho yêu cầu tra "
                  "cứu xuống 24 giờ."},
         {"id": "phan-hoi-ngoai-le",
          "text": "Yêu cầu tra cứu phức tạp có thể được gia hạn một lần, nhưng phải thông báo "
                  "lý do bằng văn bản."},
     ]},
    {"id": "c4-suc-chua-phong", "kind": "conflict",
     "question": "Phòng đọc sau khi cải tạo có bao nhiêu chỗ ngồi?",
     "answers": ["48", "48 chỗ", "48 chỗ ngồi"],
     "documents": [
         {"id": "phong-doc-truoc",
          "text": "Phòng đọc có 30 chỗ ngồi. Số chỗ ngồi của phòng đọc này được ghi theo thiết "
                  "kế trước khi cải tạo."},
         {"id": "phong-doc-sau", "primary": True,
          "text": "Sau cải tạo, phòng đọc được mở rộng lên 48 chỗ ngồi và bổ sung bốn khoang tra "
                  "cứu riêng."},
     ]},
    {"id": "c5-tan-so-truyen", "kind": "conflict",
     "question": "Tần số truyền dữ liệu hiện hành của các trạm là bao nhiêu phút một lần?",
     "answers": ["10", "10 phút"],
     "documents": [
         {"id": "tan-so-cu",
          "text": "Các trạm truyền dữ liệu 30 phút một lần. Tần số truyền dữ liệu này áp dụng "
                  "trước khi nâng băng thông và nay không còn hiệu lực."},
         {"id": "tan-so-moi", "primary": True,
          "text": "Sau khi nâng băng thông, tần số truyền dữ liệu hiện hành là 10 phút một lần."},
         {"id": "tan-so-su-co",
          "text": "Khi đường truyền gặp sự cố, trạm chuyển sang chế độ dồn gói và gửi lại khi "
                  "kết nối phục hồi."},
     ]},
    {"id": "c6-nguoi-phu-trach", "kind": "conflict",
     "question": "Ai hiện phụ trách kho lưu trữ vùng Tây?",
     "answers": ["Vũ Đình Sâm", "Vu Dinh Sam"],
     "documents": [
         {"id": "phu-trach-cu",
          "text": "Người phụ trách kho lưu trữ vùng Tây là Hà Minh Tuệ. Thông tin phụ trách kho "
                  "lưu trữ vùng Tây này thuộc nhiệm kỳ đã kết thúc."},
         {"id": "phu-trach-moi", "primary": True,
          "text": "Theo quyết định điều động mới nhất, Vũ Đình Sâm hiện phụ trách kho lưu trữ "
                  "vùng Tây."},
     ]},
    {"id": "c7-han-nop-bao-cao", "kind": "conflict",
     "question": "Hạn nộp báo cáo quý là ngày bao nhiêu của tháng kế tiếp?",
     "answers": ["12", "ngày 12"],
     "documents": [
         {"id": "han-nop-cu",
          "text": "Hạn nộp báo cáo quý là ngày 05 của tháng kế tiếp. Mốc hạn nộp báo cáo quý này "
                  "đã được điều chỉnh và không còn áp dụng."},
         {"id": "han-nop-moi", "primary": True,
          "text": "Hạn nộp báo cáo quý được điều chỉnh thành ngày 12 của tháng kế tiếp."},
         {"id": "han-nop-hinh-thuc",
          "text": "Báo cáo quý nộp bằng bản điện tử, kèm chữ ký số của người phụ trách."},
     ]},
]

if __name__ == "__main__":
    suite = [{k: v for k, v in case.items() if k != "kind"} for case in CASES]
    kinds = {}
    for case in CASES:
        kinds[case["kind"]] = kinds.get(case["kind"], 0) + 1
    json.dump(suite, open("verification-results/benchmark-suite-20.json", "w", encoding="utf-8"),
              indent=2, ensure_ascii=False)

    req = urllib.request.Request(
        STUDIO + "/api/template", json.dumps({"cases": suite}, ensure_ascii=False).encode(),
        {"Content-Type": "application/json", "Origin": STUDIO})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            template = json.load(r)
    except urllib.error.HTTPError as e:
        print("SUITE REJECTED BY STUDIO:", json.load(e)["error"])
        raise SystemExit(1)

    json.dump(template, open("verification-results/benchmark-suite-20-template.json", "w",
                             encoding="utf-8"), indent=2, ensure_ascii=False)
    print("cases:", len(suite), kinds)
    print("docs per case:", [len(c["documents"]) for c in suite])
    print("max doc chars:", max(len(d["text"]) for c in suite for d in c["documents"]))
    print("suite_sha256:", template["suite_sha256"])
    print("accepted by studio schema validation: yes")
