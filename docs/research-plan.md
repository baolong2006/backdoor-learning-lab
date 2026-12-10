# Kế hoạch nghiên cứu: BadNets trên GTSRB

Trạng thái: kế hoạch đang thực hiện; ba run 4×4 ở tỷ lệ 10% đã có kết quả, đang chờ review. E2 thăm dò ba tỷ lệ và ba seed đã chạy, có kết quả đang chờ review.

## Câu hỏi nghiên cứu

1. RQ1 — Backdoor ảnh hưởng thế nào đến dự đoán sạch và có trigger? E0/E1; dùng CA và ASR.
2. RQ2 — Tỷ lệ poisoning ảnh hưởng thế nào đến CA/ASR? E2; cần ít nhất hai mức được chốt trước, cùng seed/split và điều kiện phù hợp.
3. RQ3 — Clean fine-tuning thay đổi CA/ASR thế nào? E3; so sánh attack và defense theo cặp.

## Phạm vi

GTSRB 43 lớp; ảnh RGB 32×32; CNN nhỏ; trigger patch cố định; BadNets dirty-label all-to-one; phòng thủ clean fine-tuning. Không khẳng định kết quả trước khi có output thực nghiệm. Các thông số dưới đây là đề xuất ban đầu, cần nhóm chấp thuận và khóa trước khi chạy.

## Protocol dự kiến

- Phân chia train/validation từ tập train chính thức theo lớp, seed cố định; tập test chính thức chỉ dùng đánh giá cuối. Không dùng test để chọn epoch, tham số hoặc trigger. Kiểm tra trùng ảnh và rò rỉ theo chuỗi cảnh khi metadata cho phép.
- Đề xuất chia theo track train/validation/defense xấp xỉ 70/20/10, seed 42; chọn mô hình theo CA validation. Dành một tập con sạch, tin cậy tách khỏi dữ liệu dùng train mô hình backdoor để fine-tune; ghi số lượng và phân bố từng lớp. Không dùng validation/test để fine-tune.
- Đề xuất trigger patch trắng 4×4 ở góc dưới phải trên ảnh 32×32, áp dụng trước chuẩn hóa; target class 0; poison rate 10% của tập train tấn công. Chỉ chọn ảnh non-target để gắn trigger và đổi nhãn sang target; lưu seed, chỉ số mẫu và mẫu minh họa.
- Ba điều kiện: CNN huấn luyện sạch; CNN cùng kiến trúc và cấu hình huấn luyện trên tập bị poisoning; checkpoint backdoor sau clean fine-tuning. Xác định learning rate, epochs, batch size và quy tắc chọn checkpoint trong config trước khi chạy.
- CA = số dự đoán đúng / tổng số ảnh test sạch. ASR = số ảnh test có nhãn gốc khác target mà sau khi gắn trigger được dự đoán thành target / tổng số ảnh test có nhãn gốc khác target. Báo cáo mẫu số; tính CA và ASR cho cả ba mô hình.
- Chạy tối thiểu ba seed nếu tài nguyên cho phép; lưu từng kết quả cùng trung bình và độ lệch chuẩn. Nếu chỉ chạy một seed, nêu rõ hạn chế, không kết luận về độ ổn định.
- Mỗi run lưu cấu hình, seed, phiên bản phần mềm, mã/commit, checkpoint, lịch sử huấn luyện, CA, ASR, mẫu số và run ID. Báo cáo bảng đối chiếu và chênh lệch trước/sau defense; phân biệt quan sát và suy đoán.

## Giới hạn

Patch và target chỉ đại diện một cấu hình tấn công; fine-tuning không đảm bảo loại bỏ mọi backdoor. Cần công bố kích thước tập sạch, phân bố lớp, khả năng trùng ảnh, tính ngẫu nhiên và chi phí tính toán. Sơ đồ, cấu hình và kết quả cuối phải đối chiếu với mã và log thực tế.

## Trạng thái theo Wiki

- E0/E1/E3: [run 4×4](https://github.com/thiendinh-org/backdoor-learning-lab/actions/runs/48490946030), ba seed, tỷ lệ 10%; [kết quả](../reports/results-4x4-2026-12-10.md) chờ review.
- E2/RQ2: [run 48582086394](https://github.com/thiendinh-org/backdoor-learning-lab/actions/runs/48582086394) với 1%, 5%, 10% và ba seed; [kết quả thăm dò](../reports/results-e2-ratio.md) chờ review. Không khái quát vượt thiết lập.
- Early stopping theo patience chưa được thực hiện trong run trên; checkpoint được chọn theo CA validation sau khi chạy đủ epoch.
