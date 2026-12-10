# E2 — Khảo sát tỷ lệ poisoning (RQ2)

**Trạng thái:** [Chín run E2 mới](../reports/results-e2-ratio.md) ở ba mức và ba seed đã hoàn thành, kết quả thăm dò chờ review. Run [48490946030](https://github.com/thiendinh-org/backdoor-learning-lab/actions/runs/48490946030) cũ chỉ dùng 10% và được giữ riêng.

## Câu hỏi và tiền đăng ký

RQ2: tỷ lệ ảnh train được chọn để poisoning ảnh hưởng thế nào đến CA và ASR, trong điều kiện thí nghiệm đã chọn? Trước khi chạy, nhóm ghi vào kế hoạch có phiên bản: ít nhất hai mức tỷ lệ hợp lệ, danh sách seed, cấu hình gốc, commit, ngân sách epoch, quy tắc chọn checkpoint, dữ liệu và điều kiện dừng. Lượt chạy thăm dò sử dụng các mức 1%, 5%, 10% và seed 42, 123, 2026 được ghi trước trong [thiết kế E2](../configs/e2-preregistration.md); đây là lựa chọn vận hành, không mặc định là quyết định chính thức của nhóm; [kết quả thăm dò](../reports/results-e2-ratio.md) đã đo cần review. Không chọn mức hay siêu tham số dựa trên test rồi tuyên bố đánh giá độc lập trên chính test đó.

## Biến và điều kiện so sánh

- Biến thay đổi: `poison_fraction`, mẫu số là toàn bộ train; số lượng là `min(số non-target, round(ratio × train_size))`.
- Giữ nguyên dataset, manifest, kiến trúc, trigger 4×4, target, optimizer, training budget và quy tắc checkpoint theo CA validation; ghép cùng seed và split giữa các mức.
- Mỗi run giữ đầy đủ `metadata.json`, `dataset-manifests.json`, `splits.json`, histories, `metrics.csv` và checkpoint. Không trộn commit, cấu hình hay trigger khác nhau. Tập chỉ số poison có thể khác nhau giữa các mức; không mặc định chúng lồng nhau.
- Test được sử dụng cho đánh giá cuối các điều kiện đã khóa. Nếu dùng test để thay đổi thiết kế sau đó, cần một tập đánh giá độc lập hoặc nêu rõ hạn chế.

## Chạy với cấu hình đã được nhóm chốt

Workflow [E2](../.github/workflows/e2-ratio-experiment.yml) tạo bản sao JSON từ `configs/default.json` cho từng mức và chỉ thay `poison_fraction`; thiết kế và seed được ghi trước trong [E2 preregistration](../configs/e2-preregistration.md). Nếu tự chạy, tạo bản sao cấu hình trong thư mục làm việc, không ghi đè baseline. Ví dụ lệnh sau là mẫu với đường dẫn do nhóm chuẩn bị, **không phải kết quả đã chạy**:

```bash
python -m src.experiment --config path/to/approved-ratio.json --download --seed 42
```

Lặp theo các seed đã chốt, giữ lại output riêng cho từng run. Code hiện huấn luyện cả clean, attack và defense cho mỗi cấu hình; thời gian tính toán vì vậy đáng kể. Test và chạy thử trên dữ liệu nhỏ trước khi chạy toàn bộ. Không xem smoke test là kết quả GTSRB.

## Tổng hợp sau khi có outputs

```bash
python -m scripts.e2_aggregate outputs/<run-a> outputs/<run-b> ... --output outputs/e2-summary.csv
```

Script chỉ đọc output có thật. Nó kiểm tra commit, các khóa cấu hình ngoài seed/tỷ lệ, hash manifest đã ghi, splits theo seed, chỉ số poison, đủ ba model, CA/ASR và tử số/mẫu số; yêu cầu ít nhất hai tỷ lệ và cùng tập seed. Kết quả gồm CA/ASR trung bình, SD mẫu khi có hơn một seed và danh sách run ID. Hash manifest trong pipeline là hash danh sách đường dẫn/nhãn, không phải hash nội dung ảnh; không chứng minh loại trừ ảnh gần trùng hoặc thay đổi nội dung. Script không tự kiểm tra tính toàn vẹn checkpoint, mọi tiêu chí review hay tính xác thực nguồn dữ liệu.

Báo cáo từng seed và từng tỷ lệ bên cạnh trung bình; chỉ xét xu hướng trong phạm vi đã đo. SD theo seed không phải khoảng tin cậy theo ảnh, và nếu các seed cùng thay đổi split và khởi tạo thì không tách được hai nguồn biến thiên. Các kết quả tiếp tục cần review chéo theo Jira.
