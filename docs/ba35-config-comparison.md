# BA-35 — Đối chiếu cấu hình clean và attack

Nguồn: `src/experiment.py`, `configs/default.json`; xác minh run thực tế qua metadata của từng artifact trước khi dùng trong báo cáo. Run 3×3 cũ và run 4×4 phải được ghi riêng.

| Yếu tố | Clean | Attack |
| --- | --- | --- |
| Dataset | Train GTSRB sau chia theo track | Cùng chỉ số train trong từng seed |
| Đầu vào | RGB, resize 32×32, tensor [0,1] | Cùng tiền xử lý; ảnh được chọn thêm patch trắng 4×4 góc dưới phải |
| Mô hình | CNN ba khối convolution, 43 logits | Cùng kiến trúc và seed khởi tạo |
| Nhãn | Nhãn gốc | Mẫu non-target được chọn đổi sang target 0 |
| Tỷ lệ | Không poisoning | 10% tổng train, bị chặn nếu thiếu ảnh non-target |
| Optimizer | Adam, learning rate 0,001 | Adam, learning rate 0,001 |
| Epoch, batch | Tối đa 20 epoch, batch 128 | Tối đa 20 epoch, batch 128 |
| Checkpoint | CA validation cao nhất | CA validation cao nhất |
| Seed, device | Theo cấu hình và thiết bị run | Cùng seed, thiết bị trong run |

Hai mô hình dùng các DataLoader riêng được khởi tạo cùng seed; kiểm tra log, manifest và metadata của từng run để xác nhận cấu hình thực. Tập defense độc lập và bước fine-tune là điều kiện riêng, không dùng để train baseline. Chia theo track thay đổi giữa các seed, do đó biến thiên kết quả bao gồm cả thay đổi split. Không chọn tham số bằng test.
