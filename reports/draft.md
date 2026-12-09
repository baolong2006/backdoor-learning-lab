# Báo cáo nghiên cứu — bản nháp

Trạng thái: chưa có kết quả đã được kiểm chứng; các số liệu, biểu đồ và kết luận thực nghiệm chưa thể điền.

## Chương 1. Tổng quan

Mô hình phân loại ảnh có thể có hành vi không mong muốn khi xuất hiện trigger dù dự đoán bình thường trên dữ liệu sạch. Nghiên cứu này đánh giá một cấu hình BadNets và clean fine-tuning trên GTSRB. Ba câu hỏi nghiên cứu và phạm vi chi tiết được ghi trong `docs/research-plan.md`.

## Chương 2. Cơ sở lý thuyết và công trình liên quan

CNN ánh xạ ảnh thành logits theo lớp; dự đoán theo lớp có logit lớn nhất. Dirty-label poisoning thay đổi nhãn của mẫu bị sửa, trong khi clean-label giữ nhãn phù hợp với lớp gốc. BadNets nghiên cứu mô hình chứa backdoor; Fine-Pruning kết hợp pruning và fine-tuning. Các nguồn và giới hạn được liệt kê tại `docs/literature/related-work.md`.

## Chương 3. Phương pháp dự kiến

Tập train GTSRB được chia theo track thành train, validation và defense. CNN nhận ảnh 32×32, đánh giá 43 lớp. Cấu hình attack, defense và các metric được mô tả trong README và `configs/default.json`. Phần này phải cập nhật theo cấu hình và commit thực sự được chạy.

## Chương 4. Kết quả

Chưa chạy thí nghiệm. Chỉ điền bảng CA/ASR của ba mô hình khi có `metrics.csv`, run ID, config, seed và checkpoint tương ứng. So sánh trước/sau defense, công bố mẫu số và độ biến thiên giữa các seed nếu có.

## Chương 5. Kết luận và hướng phát triển

Chưa thể kết luận về hiệu quả attack hoặc defense. Sau khi chạy cần đối chiếu các câu hỏi nghiên cứu với số liệu, trình bày giới hạn về seed, target, trigger và clean data. Có thể mở rộng bằng nhiều seed, target và dataset sau khi hoàn tất protocol hiện tại.
