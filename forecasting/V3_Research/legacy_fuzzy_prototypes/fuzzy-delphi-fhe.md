# fuzzy-delphi-fhe — kho riêng · separate repository

Nguyên mẫu này **đã được công bố riêng**, có DOI và giấy phép riêng. Nó **không** được sao chép
vào repo này để tránh trùng lặp một công trình đã có định danh độc lập.

This prototype is **already published separately**, with its own DOI and licence. It is **not**
vendored into this repository, so that a work with its own identity is not duplicated.

| | |
|---|---|
| **Tiêu đề / Title** | Encrypted Fuzzy Delphi: expert consensus on homomorphically encrypted ballots |
| **Kho / Repository** | https://github.com/tudadada/fuzzy-delphi-fhe |
| **Phiên bản / Version** | 0.2.0 (04/11/2026) |
| **Giấy phép / Licence** | MIT — **khác** với repo này (Apache-2.0 + CC BY 4.0) |
| **Trích dẫn / Citation** | xem `CITATION.cff` trong kho đó / see `CITATION.cff` there |

### Nội dung tóm tắt · Summary

Chạy phương pháp đồng thuận chuyên gia fuzzy Delphi trên **lá phiếu đã mã hóa đồng cấu**
(OpenFHE, BFV). Chuyên gia mã hóa đánh giá ngôn ngữ one-hot trên máy của mình; máy chủ xác thực
phiếu, ánh xạ sang số mờ tam giác, rồi tính trung bình mờ, giải mờ trọng tâm và khoảng cách
đồng thuận **hoàn toàn trên bản mã**. Kết quả chỉ lộ qua giải mã ngưỡng. Phiếu sai định dạng bị
phát hiện mà không lộ nội dung.

> **Giới hạn đã khai báo:** dữ liệu mô phỏng; mô hình máy chủ bán trung thực (semi-honest);
> chưa được đánh giá độc lập. Kho đó cũng bao gồm **kết quả âm tính** từ các thí nghiệm
> fuzzy-logic/FHE chấm điểm tín dụng trước đó.
>
> **Declared limitations:** simulated data; semi-honest server model; not independently
> reviewed. That repository also includes **negative results** from earlier fuzzy-logic/FHE
> credit-scoring experiments.
