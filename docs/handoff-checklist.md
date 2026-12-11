# Checklist bàn giao nghiên cứu

Cập nhật bằng chứng ngày 11/12/2026. Ô đã đánh dấu chỉ ghi nhận tài liệu/output hiện có, không phải nghiệm thu. Xem [đối chiếu 16 mục giao cho Long](../reports/long-assigned-work-review.md) và [checklist review BA-55](../reports/final-review-checklist.md).

## Bằng chứng hiện có

- [x] Có research plan và protocol, cấu hình 4×4 trong repository.
- [x] Ba run 3×3 lịch sử hoàn tất, có metrics và artifacts tại [Actions](https://github.com/thiendinh-org/backdoor-learning-lab/actions/runs/48339759849); không coi là kết quả 4×4.
- [x] Báo cáo năm chương có bảng, biểu đồ, liên kết nguồn; kiểm thử của run 3×3 đã qua.
- [x] Các split index của run 3×3 đã kiểm tra không giao; poison indices thuộc train. Chưa xác minh ảnh trùng ngoài track từ chỉ số này.
- [x] Run 4×4 [48490946030](https://github.com/thiendinh-org/backdoor-learning-lab/actions/runs/48490946030) có ba seed, metadata/split/manifest, checkpoint và [metrics có mẫu số](../reports/results-4x4-2026-12-10.md).
- [x] Đã có [CSV truy vết checkpoint](../reports/ba44-4x4-metrics.csv), [biểu đồ](../reports/ca-asr-4x4.svg) và [phân tích 4×4](../reports/ba44-ba46-analysis.md); [BA-43](../reports/ba43-validation.md) bổ sung kiểm chứng mà giữ nguyên số liệu cũ.
- [x] Log [audit RGB 48493770891](https://github.com/thiendinh-org/backdoor-learning-lab/actions/runs/48493770891) ghi 0 ảnh RGB trùng hoàn toàn ở 18 cặp split/seed; không kiểm tra ảnh gần trùng hoặc cùng biển báo thực tế.
- [x] [E2 ba tỷ lệ/ba seed](../reports/results-e2-ratio.md) đã có số liệu, 27 checkpoint được kiểm chứng nạp/suy luận tổng hợp; kết quả vẫn chờ review.
- [x] [BA-42](../reports/ba42-validation.md) đã tích hợp vào main qua [PR #34](https://github.com/thiendinh-org/backdoor-learning-lab/pull/34); [PR #28](https://github.com/thiendinh-org/backdoor-learning-lab/pull/28) là nhánh gốc còn mở, không phải phần triển khai còn thiếu.
- [x] [PR #36](https://github.com/thiendinh-org/backdoor-learning-lab/pull/36) bổ sung README; CI venv mới Windows/Ubuntu và build PDF qua. PR còn nháp, chưa merge tại thời điểm đối chiếu.
- [x] Đã có [hướng dẫn và bundle bàn giao](huong-dan-ban-giao-ie105.md), không chứa dataset/checkpoint lớn; chưa coi là đã nộp hoặc được chấp nhận.

## Cần hoàn tất trước bàn giao

- [ ] Thành viên khác đối chiếu log/config/checkpoint với CSV và hình 4×4/E2, xác nhận kết quả review; không chạy lại chỉ vì checklist cũ chưa được cập nhật.
- [ ] Review nguồn/nhãn/điều kiện sử dụng ảnh, nguy cơ gần trùng và provenance tập clean defense; manifest đường dẫn/nhãn không phải checksum nội dung ảnh.
- [ ] Người khác tự làm theo README của PR #36 và xác nhận smoke, sau đó review/merge; CI đã có không thay thế việc xác nhận này.
- [ ] Tổng hợp bằng chứng ở các task cha và đối chiếu trạng thái Jira sau review; tách rõ đã triển khai, đã merge và đã nghiệm thu.
- [ ] Thành viên khác review chéo protocol, code và báo cáo; ghi reviewer và kết luận thực tế.
- [ ] Đóng gói và bàn giao, sau khi xác nhận tiêu chí từng Jira issue.

## Rủi ro

CA clean thấp; một số run E2 cùng seed có CA clean khác nhau chưa rõ nguyên nhân. Chỉ ba seed với cùng tập test và một target/trigger, nên không suy rộng. Clean fine-tuning không đảm bảo loại bỏ backdoor. Patience tùy chọn đã có trong mã hiện tại, nhưng không áp dụng cho số liệu lịch sử/E2. Artifacts GitHub Actions có thời hạn; cần bảo quản bằng chứng trước khi hết hạn.
