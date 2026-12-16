# Fuzzy-Agent v2: kết quả kiểm chứng trung thực

Chạy lại: `python -m fuzzy_agent_v2.evaluate` (từ thư mục Today - Tram trung chuyen). Bản v1 trong `fuzzy_agent/` được giữ nguyên.

## v2 sửa những gì so với v1
| Lỗi của v1 | Cách sửa ở v2 |
|---|---|
| 40% đầu vào không khớp quy tắc nào, hệ thống mặc định cho qua | 27 quy tắc sinh có hệ thống + hàm thuộc phủ kín, độ phủ đạt 100%. Thiếu quy tắc thì chuyển cho người duyệt |
| Có tấn công rõ ràng bị cho qua (đe dọa 90, bằng chứng 0,95) | 0 ca bị cho qua trên lưới 27.783 tổ hợp |
| α lên tới 1,5 (sai định nghĩa) | α = tích các độ thuộc, luôn nằm trong [0,1] |
| Độ tin cậy luôn 100% | Độ tin cậy = khoảng cách tới ranh giới quyết định gần nhất |
| So với agent bù nhìn | So thêm với một bản IF-ELSE viết cẩn thận |

## Số liệu (lưới 27.783 tổ hợp + 4.000 thử nhiễu ±5%)
| Tác nhân | Cho qua tấn công | Vi phạm đơn điệu | Lật quyết định vì nhiễu |
|---|---|---|---|
| IF-ELSE gốc | 0 | 0 | 6,3% |
| IF-ELSE cẩn thận | 0 | 0 | 6,2% |
| Fuzzy-Agent v2 | 0 | 0 | 9,3% |

Cả 5 kịch bản gốc: v2 đúng 5/5, IF-ELSE cẩn thận cũng đúng 5/5. **Logic mờ không thắng về độ chính xác.**

## Ưu thế thật duy nhất đo được
Fuzzy-Agent **tự biết lúc nào nó sắp sai**. 80% số lần lật quyết định vì nhiễu đã bị gắn cờ "tin cậy thấp" từ trước, trong khi cờ này chỉ bật ở 26% số ca. Nếu chuyển 26% ca có cờ đó cho người duyệt, phần quyết định tự động còn lại chỉ lật **2,6%**, so với **6,2%** của IF-ELSE. IF-ELSE không có tín hiệu này, nên không biết phải chọn ca nào để chuyển cho người.

=> Tuyên bố đúng: *"Logic mờ cho agent một thước đo mức độ chắc chắn có thể giải trình, giúp biết ca nào cần chuyển cho con người."* Không phải "đột phá chữa ảo giác".

## Giới hạn còn lại (phải nói rõ khi công bố)
- Đầu vào (đe dọa, bằng chứng, rủi ro) vẫn là số giả định. Chưa thử trên dữ liệu mạng thật.
- "Đúng/sai" được đo theo tính nhất quán và an toàn, chưa đo theo nhãn tấn công thật.
- Bước tiếp theo: chạy trên CICIDS2017 / UNSW-NB15, so với cây quyết định, rồi công bố code để người khác chạy lại.
