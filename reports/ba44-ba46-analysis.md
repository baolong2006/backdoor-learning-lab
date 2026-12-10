# BA-44 và BA-46: so sánh 4×4

Nguồn: [Actions run 48490946030](https://github.com/thiendinh-org/backdoor-learning-lab/actions/runs/48490946030); bảng được tính từ `metrics.csv` trong ba artifacts. Model ID là `<run_id>/<model>.pt`; tệp CSV đi kèm có commit, seed, số đúng và mẫu số.

| Seed | Model ID | CA | ASR | CA drop so với clean (điểm %) | ASR drop so với attack (điểm %) |
|---:|---|---:|---:|---:|---:|
| 42 | 20261210T065349.442604Z-seed42/clean.pt | 44.06% | 0.70% | 0.00 | 92.18 |
| 42 | 20261210T065349.442604Z-seed42/attack.pt | 47.09% | 92.88% | -3.03 | 0.00 |
| 42 | 20261210T065349.442604Z-seed42/defense.pt | 48.47% | 90.81% | -4.41 | 2.07 |
| 123 | 20261210T065338.304449Z-seed123/clean.pt | 39.72% | 0.19% | 0.00 | 91.25 |
| 123 | 20261210T065338.304449Z-seed123/attack.pt | 48.13% | 91.44% | -8.41 | 0.00 |
| 123 | 20261210T065338.304449Z-seed123/defense.pt | 50.05% | 93.73% | -10.32 | -2.29 |
| 2026 | 20261210T065345.186146Z-seed2026/clean.pt | 52.50% | 0.22% | 0.00 | 95.87 |
| 2026 | 20261210T065345.186146Z-seed2026/attack.pt | 48.99% | 96.09% | 3.51 | 0.00 |
| 2026 | 20261210T065345.186146Z-seed2026/defense.pt | 48.02% | 89.81% | 4.48 | 6.28 |

CA = số dự đoán đúng / 12.630 ảnh test sạch. ASR = số dự đoán target / 12.570 ảnh test gốc non-target có trigger. Drop dương biểu thị chỉ số giảm; giá trị âm biểu thị chỉ số tăng.

## Giới hạn và nguy cơ sai lệch

Ba seed đồng thời thay đổi split và khởi tạo; không phân biệt được hai nguồn biến thiên. Dữ liệu GTSRB không cân bằng; CA toàn tập có thể che sai lệch theo lớp. Thí nghiệm CPU, một kiến trúc, một target, patch trắng 4×4 và poison rate 10% không đủ để suy rộng. Clean fine-tuning phụ thuộc dữ liệu sạch tin cậy; checkpoint được chọn theo CA validation, không theo ASR. Trên tập này defense không loại bỏ backdoor: ASR vẫn cao và có seed tăng sau defense. Đây là quan sát, không chứng minh mọi defense đều thất bại.

Manifest xác nhận index và track tách biệt và poison là non-target; chưa kiểm tra độc lập ảnh trùng theo nội dung hoặc nhãn gốc, nên chưa thể loại trừ mọi leakage. Không điều chỉnh cấu hình theo test rồi báo cáo lại test như độc lập. Kiểm tra bổ sung và review chéo vẫn cần hoàn thành.
