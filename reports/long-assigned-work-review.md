# Đối chiếu công việc của Võ Hữu Bảo Long

Ảnh chụp Jira ngày **11/12/2026**, site `ie104.atlassian.net`, project BA; đối chiếu với main `07ce8e81886bfa1120335e18662f7338caaf0b53` và các PR được nêu dưới đây. Đây là bảng bằng chứng và phần còn lại, không phải biên bản nghiệm thu. Trạng thái có thể thay đổi sau ngày đối chiếu.

Jira giao **16 mục: 10 sub-task In Review và 6 task/epic cha To Do**. Không có sub-task To Do mới trong danh sách được giao. Phần triển khai của 9 sub-task đã nằm trong main; phần bổ sung BA-54 ở PR #36 chưa merge. Sáu mục cha còn To Do không đồng nghĩa sáu pipeline cần viết lại.

## Mười sub-task được giao

| Jira | Trạng thái khi đọc | Bằng chứng đã có | Phần còn lại |
| --- | --- | --- | --- |
| [BA-17](https://ie104.atlassian.net/browse/BA-17) | In Review | [PR #20 đã merge](https://github.com/thiendinh-org/backdoor-learning-lab/pull/20), [CNN/logits/softmax](../docs/ba17-cnn-walkthrough.md) | Người học trình bày lại và reviewer xác nhận; mã minh họa đã có |
| [BA-24](https://ie104.atlassian.net/browse/BA-24) | In Review | [PR #21 đã merge](https://github.com/thiendinh-org/backdoor-learning-lab/pull/21), [requirements/CPU](ba24-validation.md), [CI venv mới hai OS](https://github.com/thiendinh-org/backdoor-learning-lab/actions/runs/48736847549) | Review setup; CUDA chưa được kiểm chứng, không phải lỗi của bản CPU |
| [BA-26](https://ie104.atlassian.net/browse/BA-26) | In Review | PR [#26](https://github.com/thiendinh-org/backdoor-learning-lab/pull/26)/[#27](https://github.com/thiendinh-org/backdoor-learning-lab/pull/27) đã merge, [thống kê](ba26-dataset-audit.md), [năm ảnh mẫu](gtsrb-samples.png) | Review nguồn, điều kiện sử dụng và nhãn; không còn thiếu script thống kê/ảnh mẫu |
| [BA-27](https://ie104.atlassian.net/browse/BA-27) | In Review | [PR #27 đã merge](https://github.com/thiendinh-org/backdoor-learning-lab/pull/27), [audit thật](https://github.com/thiendinh-org/backdoor-learning-lab/actions/runs/48586049953), [JSON batch/split](gtsrb-dataset-audit.json) | Review DataLoader và dữ liệu; không viết loader khác |
| [BA-30](https://ie104.atlassian.net/browse/BA-30) | In Review | [PR #25 đã merge](https://github.com/thiendinh-org/backdoor-learning-lab/pull/25), [smoke dtype/gradient/update](../scripts/smoke_test.py), CI hai OS | Review forward/backward; smoke không phải huấn luyện GTSRB |
| [BA-31](https://ie104.atlassian.net/browse/BA-31) | In Review | [Run 4×4 ba seed](https://github.com/thiendinh-org/backdoor-learning-lab/actions/runs/48490946030), [kết quả clean và mẫu số](results-4x4-2026-12-10.md), metadata/history/clean.pt trong artifact | Review checkpoint, chọn validation và CA clean thấp; không có yêu cầu train lại chỉ vì Jira chưa Done |
| [BA-36](https://ie104.atlassian.net/browse/BA-36) | In Review | Cùng run 4×4 có attack.pt/config/history; [protocol](../docs/ba35-config-comparison.md); [audit RGB ba seed](https://github.com/thiendinh-org/backdoor-learning-lab/actions/runs/48493770891) | Review tách tập và giới hạn leakage; không coi hash bằng 0 là loại trừ mọi dạng trùng |
| [BA-42](https://ie104.atlassian.net/browse/BA-42) | In Review | [PR #34 đã merge](https://github.com/thiendinh-org/backdoor-learning-lab/pull/34), [mini-batch và ba checkpoint defense](ba42-validation.md) | Review; PR #28 còn mở là nhánh gốc đã được #34 thay thế phần tích hợp, không thiếu triển khai |
| [BA-43](https://ie104.atlassian.net/browse/BA-43) | In Review | [PR #33 đã merge](https://github.com/thiendinh-org/backdoor-learning-lab/pull/33), [CSV có checkpoint hash](ba44-4x4-metrics.csv), [kiểm chứng mẫu số](ba43-validation.md) | Review CSV trước/sau, protocol và nhận xét; giữ số liệu đã đo |
| [BA-54](https://ie104.atlassian.net/browse/BA-54) | In Review | [PR #36 nháp, chưa merge](https://github.com/thiendinh-org/backdoor-learning-lab/pull/36); setup/smoke hai OS và [build PDF/bundle](https://github.com/thiendinh-org/backdoor-learning-lab/actions/runs/48736847603) qua | Reviewer khác làm theo README, review rồi merge #36; không tạo PR README trùng |

## Sáu mục cha do Long phụ trách

Đã đọc cả các sub-task của thành viên khác trong chuỗi phụ thuộc; bảng này không chuyển phần việc của họ thành việc mới của Long. Trước lần đối chiếu này, Web links của cả sáu mục cha đều rỗng, dù các sub-task đã có bằng chứng.

| Jira cha | Trạng thái khi đọc | Các mục cần tổng hợp | Việc còn lại của owner |
| --- | --- | --- | --- |
| [BA-7](https://ie104.atlassian.net/browse/BA-7) | To Do | BA-26/27 In Review; BA-28 Done | Review nguồn dữ liệu, phân bố/loader, phạm vi audit và provenance defense |
| [BA-8](https://ie104.atlassian.net/browse/BA-8) | To Do | BA-29/30/31 In Review | Tổng hợp giải thích train loop, smoke và checkpoint baseline; review chọn validation |
| [BA-9](https://ie104.atlassian.net/browse/BA-9) | To Do | BA-32/33/34 In Review | Review trigger/target, số poison, seed, ảnh/nhãn và tính bất biến dữ liệu gốc |
| [BA-10](https://ie104.atlassian.net/browse/BA-10) | To Do | BA-35/36/37 In Review | Review điều kiện so sánh clean/attack, config/log và checkpoint nạp lại |
| [BA-12](https://ie104.atlassian.net/browse/BA-12) | To Do | BA-41/42/43 In Review | Review clean fine-tuning, tách test, config và CSV; phân biệt patience hiện tại với run lịch sử |
| [BA-2](https://ie104.atlassian.net/browse/BA-2) | To Do | BA-8 đến BA-13 còn To Do ở cấp task; BA-38/39/40 và BA-44/45/46 In Review | Review tích hợp toàn chuỗi và phối hợp owner BA-11/13; chưa đủ cơ sở tự đóng epic |

Mã, test và kết quả của các mục hỗ trợ đã hiện diện: [poisoning](../tests/test_poison_protocol.py), [CA](../tests/test_clean_accuracy_nguyen.py), [ASR](../tests/test_experiment.py), [ví dụ dự đoán](ba40-prediction-examples.md), [bảng/hình và giới hạn](ba44-ba46-analysis.md). Trạng thái In Review không thay thế xác nhận học tập hoặc review khoa học.

## Việc đã thực hiện trong lần đối chiếu này

- Rà đủ 16 mục được giao, task con liên quan, PR, Web links và nguồn CI/artifact; không phát hiện sub-task triển khai mới cần train hoặc viết lại.
- Cập nhật [checklist bàn giao](../docs/handoff-checklist.md), ghi bằng chứng 4×4/E2/CPU đã có thay cho các dòng còn ghi chưa làm; giữ các ô review chưa được xác nhận.
- Cập nhật [mô tả fine-tuning](../docs/ba41-ba50-method.md): run cũ chạy epoch cố định, mã hiện tại đã có patience tùy chọn từ PR #24. Không gán số liệu cũ cho tính năng mới.
- Cập nhật ghi chú BA-26 để dẫn đến batch/ảnh mẫu thật đã có. Plugin Jira không hỗ trợ sửa/xóa Web link cũ; bổ sung nguồn mới còn thiếu, không tạo lại URL đã có.

## Bằng chứng đã đối chiếu và giới hạn

Run 4×4 có ba job thành công; cả ba artifact còn truy cập được khi kiểm tra. Đọc log [audit 48493770891](https://github.com/thiendinh-org/backdoor-learning-lab/actions/runs/48493770891) xác nhận **18/18 cặp split của ba seed có 0 hash RGB trùng hoàn toàn**. Đây là bằng chứng từ log, không suy luận chỉ từ CI thành công; không phát hiện ảnh gần trùng hoặc cùng biển báo thực tế.

[Kiểm chứng E2](https://github.com/thiendinh-org/backdoor-learning-lab/actions/runs/48585789185) đã nạp 27 checkpoint bằng đầu vào tổng hợp. [CI smoke](https://github.com/thiendinh-org/backdoor-learning-lab/actions/runs/48736847549) ở commit `38af1200c49dc65d8f48542204df62f0f8cf67eb` qua trên Windows/Ubuntu; lần kiểm chứng BA-54 ghi 29 tests và 19 subtests qua. Đây là bằng chứng đã có, không phải chạy lại full training trong lần rà soát này.

CA clean thấp, một số run E2 cùng seed có CA clean khác nhau chưa rõ nguyên nhân; chỉ ba seed, một test đã dùng trước và một target/trigger/model. Cần review nguồn/nhãn/điều kiện sử dụng ảnh và giả định defense sạch. Những giới hạn này được báo cáo, không được xóa bằng cách đổi trạng thái Jira hoặc tinh chỉnh theo kết quả test.

## Thứ tự tiếp theo

1. Dùng hồ sơ này bổ sung Web link cho sáu mục cha và nguồn PR #34 cho BA-42. Giữ nguyên các trạng thái chờ review, không tự điền reviewer hoặc nghiệm thu.
2. Reviewer làm theo README của PR #36, xác nhận smoke và review/merge BA-54. PR #28 không cần triển khai lại vì #34 đã tích hợp.
3. Review BA-7 trước: nguồn dữ liệu, nhãn/phân bố, split, audit RGB và giới hạn gần trùng/provenance. BA-17 cần người học tự trình bày; BA-24/30 cần reviewer đối chiếu output.
4. Review lần lượt BA-8/BA-9 → BA-10 → BA-12, đồng thời phối hợp BA-11/13; kiểm tra từng sub-task và ghi kết luận thực tế.
5. Chỉ sau review mới cập nhật trạng thái nghiệm thu task cha/BA-2 và chuyển sang bàn giao theo [checklist BA-55](final-review-checklist.md). Chỉ chạy thêm thí nghiệm khi có thiếu sót cụ thể được xác nhận; không tạo lại run để thay thế công việc review.
