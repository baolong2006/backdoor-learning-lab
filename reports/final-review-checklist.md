# BA-55 — Checklist review và bàn giao

**Trạng thái:** Đang chuẩn bị; cần thành viên khác review và xác nhận theo Jira. Không dùng checklist này làm bằng chứng đã nghiệm thu.

## Phạm vi và nguồn

- Báo cáo: [draft.md](draft.md) và LaTeX [baocao.tex](baocao.tex); biên dịch theo [README](../README.md).
- Run 4×4 lịch sử: [48490946030](https://github.com/thiendinh-org/backdoor-learning-lab/actions/runs/48490946030), commit `07e22b2015b84e7c1f17ca7aebe4e9eb6e0bdce0`; [kết quả](results-4x4-2026-12-10.md).
- E2 thăm dò: [48582086394](https://github.com/thiendinh-org/backdoor-learning-lab/actions/runs/48582086394), commit `c9578f40a33aeeb8792aa4cbd0705e904ec75242`; [kết quả và run IDs](results-e2-ratio.md).
- Run 3×3: [kết quả lịch sử](results-2026-12-09.md); không trộn vào bảng 4×4/E2.
- Kiểm chứng E2: [48585789185](https://github.com/thiendinh-org/backdoor-learning-lab/actions/runs/48585789185), 27 checkpoint nạp strict và suy luận đầu vào tổng hợp; không đo lại test GTSRB.

## Danh sách kiểm tra cho reviewer

- [ ] Đối chiếu từng bảng/hình với CSV, tử số, mẫu số, seed, cấu hình và commit.
- [ ] Kiểm tra rõ các mức 1%, 5%, 10% trong E2; không gộp các commit hoặc cấu hình khác nhau.
- [ ] Xem logs, manifest, split và điều kiện sạch của tập defense; lưu vị trí artifacts trước khi hết hạn.
- [ ] Kiểm tra nguồn gốc dữ liệu, license, nhãn và ảnh gần trùng; audit RGB hiện chỉ phát hiện trùng hoàn toàn.
- [ ] Xác nhận các giả định threat model, quy tắc chọn checkpoint và hạn chế tập test đã dùng trước.
- [ ] Đối chiếu nguồn học thuật và tài liệu tham khảo, bảo đảm không gán kết quả paper cho nhóm.
- [ ] Chạy smoke test và build LaTeX; mở PDF, kiểm tra ký tự tiếng Việt, hình và mục lục.
- [ ] Kiểm tra PR, trạng thái Jira, metadata checkpoint và khả năng truy cập artifacts.
- [ ] Ghi reviewer, ngày, kết luận và các lỗi còn lại bằng bằng chứng thực; không tự điền.

## Rủi ro chưa đóng

- CA clean thấp; một số run cùng seed/split có kết quả clean khác nhau, nguyên nhân chưa xác định.
- Chỉ ba seed, một tập test đã dùng trước, một target/trigger/model; không có đánh giá cuối độc lập.
- E2 cho biết xu hướng mô tả ở ba mức thăm dò, không chứng minh quan hệ tổng quát.
- Early stopping theo patience là tính năng bổ sung, không áp dụng cho run lịch sử/E2.
- Báo cáo LaTeX không thay thế mẫu giảng viên; cần xác nhận hình thức, thông tin nhóm và yêu cầu nộp.
