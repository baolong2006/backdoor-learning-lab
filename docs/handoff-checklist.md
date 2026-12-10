# Checklist bàn giao nghiên cứu

## Bằng chứng hiện có

- [x] Có research plan và protocol, cấu hình 4×4 trong repository.
- [x] Ba run 3×3 lịch sử hoàn tất, có metrics và artifacts tại [Actions](https://github.com/thiendinh-org/backdoor-learning-lab/actions/runs/48339759849); không coi là kết quả 4×4.
- [x] Báo cáo năm chương có bảng, biểu đồ, liên kết nguồn; kiểm thử của run 3×3 đã qua.
- [x] Các split index của run 3×3 đã kiểm tra không giao; poison indices thuộc train. Chưa xác minh ảnh trùng ngoài track từ chỉ số này.

## Cần hoàn tất trước bàn giao

- [ ] Kiểm tra run 4×4 [Actions](https://github.com/thiendinh-org/backdoor-learning-lab/actions/runs/48490946030): log, cấu hình, split, manifest, checkpoint và metrics từng seed; xử lý lỗi nếu có.
- [ ] Trích CSV, sinh lại biểu đồ và cập nhật báo cáo với run 4×4; ghi rõ commit, run ID, seed, mẫu số và tên checkpoint.
- [ ] Kiểm tra nội dung ảnh trùng giữa split và provenance tập clean defense; manifest đường dẫn/nhãn không phải checksum nội dung ảnh.
- [ ] Kiểm tra lại metadata, liên kết nguồn, hình, các con số và lệnh từ môi trường độc lập; lưu kết quả smoke test.
- [ ] Thành viên khác review chéo protocol, code và báo cáo; ghi reviewer và kết luận thực tế.
- [ ] Đóng gói và bàn giao, sau khi xác nhận tiêu chí từng Jira issue.

## Rủi ro

CA clean của run cũ thấp; attack best epoch cuối 20/20 có thể chưa hội tụ. Chỉ ba seed với cùng tập test và một target/trigger, nên không suy rộng. Clean fine-tuning không đảm bảo loại bỏ backdoor. Artifacts GitHub Actions có thời hạn; cần bảo quản bằng chứng trước khi hết hạn.
