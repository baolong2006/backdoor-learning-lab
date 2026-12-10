# E2: thiết kế chạy thăm dò đã ghi trước

Mục tiêu: khảo sát RQ2 — CA và ASR thay đổi thế nào theo tỷ lệ poisoning trong một cấu hình GTSRB 4×4. Đây là **thiết kế vận hành cho lượt chạy bổ sung**, không phải kết quả hay bằng chứng nghiệm thu của nhóm.

- Các mức `poison_fraction`: 0,01; 0,05; 0,10, lấy mẫu số là kích thước train. Đây là ba mức được chọn trước để thăm dò, không đại diện toàn miền tỷ lệ.
- Seed: 42, 123 và 2026 cho mỗi mức; ghép theo seed và kiểm tra split/manifests sau khi chạy.
- Cấu hình gốc: `configs/default.json` của commit thực thi; thay duy nhất `poison_fraction` trong file cấu hình tạm. GTSRB, CNN, target 0, patch trắng 4×4, 20 epoch train và 5 epoch defense theo config.
- Mỗi điều kiện chạy lại đủ clean, attack và defense từ đầu để output có cùng cấu trúc; chọn checkpoint theo CA validation sau đủ số epoch. Không thực hiện early stopping theo patience.
- Đánh giá CA trên test sạch và ASR trên test non-target gắn trigger, có lưu tử số/mẫu số. Không chọn tỷ lệ hay checkpoint theo kết quả test.
- Xử lý sai sót: lưu log và artifact; điều tra thất bại, ghi lại bất kỳ thay đổi nào, không thay số thiếu bằng giá trị giả.
- Run 4×4 10% lịch sử dùng commit khác: giữ để tham khảo, không trộn với run mới trong cùng bảng tổng hợp. Dùng script `scripts.e2_aggregate` kiểm tra tương thích run mới trước khi tổng hợp.
- Tập test đã được dùng trong thí nghiệm lịch sử; phân tích này là thăm dò trên cùng test, không phải đánh giá cuối độc lập. Kết luận chỉ áp dụng cho các mức và thiết lập đã thử.
- Chỉ công bố kết quả sau khi jobs hoàn tất, kiểm tra artifacts/metadata/metrics và review chéo. Mức ratio và kết quả này không tự xác nhận nhóm hoặc giảng viên đã phê duyệt thay đổi phạm vi.
