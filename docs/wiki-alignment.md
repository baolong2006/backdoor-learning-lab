# Đối chiếu Wiki và repository

Tài liệu này đối chiếu các trang Wiki nhóm cung cấp với phiên bản thực nghiệm trong repository. Wiki là nguồn định hướng nghiên cứu; cấu hình và artifacts của từng run là nguồn cho thông số và kết quả đã đo. Việc repository có code hay PR không tự thay thế review theo Jira.

| Trang Wiki | Phạm vi | Vị trí hoặc trạng thái trong repository |
| --- | --- | --- |
| Home / Sidebar | Tổng quan, E0–E3, phân định nguồn | [README](../README.md), [kế hoạch](research-plan.md); E2 thăm dò ba mức đã chạy, chờ review |
| Problem Definition | Vấn đề, mục tiêu và giới hạn | [Báo cáo, Chương 1](../reports/draft.md); không tuyên bố đóng góp thuật toán mới |
| Research Questions and Scope | RQ1–RQ3; RQ2 về poisoning ratio | [Kế hoạch](research-plan.md), [E2](poisoning-ratio-e2.md); có kết quả thăm dò RQ2, chờ review |
| Research Plan | Các giai đoạn, E0–E3, bằng chứng và review | [Protocol](experiment-protocol.md), [báo cáo](../reports/draft.md); tình trạng nghiệm thu xem Jira |
| Decision Log | Các quyết định và lý do | Run 4×4 đã dùng GTSRB, CNN nhỏ, BadNets và clean fine-tuning; đây là cấu hình thực tế chứ không tự khẳng định nhóm đã cập nhật hoặc phê duyệt Wiki |
| Literature Overview | BadNets, Fine-Pruning, Neural Cleanse, BackdoorBench, NIST | [Related work](literature/related-work.md) và Chương 2; BackdoorBench/NIST đã thêm dẫn nguồn và phạm vi khái quát; vẫn cần review đầy đủ nội dung và trích dẫn |
| Environment Setup | Môi trường, CPU/GPU và tái lập | [README](../README.md), `requirements.txt`; CPU đã có smoke test; không suy luận GPU đã được xác minh |
| Report Outline | Năm chương, phần đầu, phụ lục và E0–E3 | [Báo cáo](../reports/draft.md) là nội dung đang review, chưa thay thế mẫu hình thức chính thức; E2 chờ review |

## Bằng chứng đã có

Ba seed 42, 123, 2026 của [run 4×4](https://github.com/thiendinh-org/backdoor-learning-lab/actions/runs/48490946030) dùng cùng ratio 10%; [bảng kết quả](../reports/results-4x4-2026-12-10.md) ghi CA/ASR và run ID. Run 3×3 cũ được giữ riêng. Audit ảnh giải mã trùng hoàn toàn không loại trừ ảnh gần trùng hoặc sai nhãn.

## Việc còn lại

- Thiết kế thăm dò 1%, 5%, 10% và ba seed đã chạy; [kết quả và kiểm chứng](../reports/results-e2-ratio.md) cần nhóm review. Không kết luận RQ2 từ run cũ chỉ có mức 10%.
- Kiểm tra checkpoint, config và log theo từng task; review chéo và chỉ chuyển Done khi đạt tiêu chí Jira.
- Early stopping theo patience chưa có trong run 4×4. Nếu bổ sung phải chạy mới và báo cáo riêng.
- Rà soát literature, hình thức báo cáo, phụ lục, nguồn và quy định nộp của giảng viên; không tự nhận đã đáp ứng mẫu chính thức.
- Đồng bộ Wiki gốc khi có đường truy cập phù hợp; tệp do người dùng gửi là bản sao, không tự động cập nhật Wiki.
