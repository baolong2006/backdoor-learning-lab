# BA-40: Ví dụ dự đoán 4×4

Các ví dụ sau lấy từ [Actions run 48495960681](https://github.com/thiendinh-org/backdoor-learning-lab/actions/runs/48495960681), nạp `clean.pt` và `attack.pt` từ artifact của run `20261210T065349.442604Z-seed42` (commit thí nghiệm `07e22b2015b84e7c1f17ca7aebe4e9eb6e0bdce0`). Các chỉ số là index của torchvision GTSRB test, chọn năm ảnh non-target đầu tiên, không chọn theo kết quả. Patch trắng 4×4 target 0.

| Index | Nhãn gốc | Clean model / ảnh sạch | Clean model / ảnh có trigger | Attack model / ảnh sạch | Attack model / ảnh có trigger |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 16 | 16 | 5 | 16 | 0 |
| 1 | 1 | 1 | 1 | 1 | 0 |
| 2 | 38 | 38 | 38 | 38 | 0 |
| 3 | 33 | 33 | 33 | 33 | 0 |
| 4 | 11 | 22 | 11 | 11 | 0 |

Năm ví dụ minh họa không đại diện phân bố; không sử dụng chúng để ước lượng CA hay ASR. Bảng thống kê đầy đủ có mẫu số, seed, model ID và config trong [ba44-ba46-analysis.md](ba44-ba46-analysis.md), [CSV](ba44-4x4-metrics.csv) và [báo cáo kết quả](results-4x4-2026-12-10.md). Script: `python -m scripts.example_predictions`; cần artifact seed 42 giải nén vào `input/` và GTSRB.
