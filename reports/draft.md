# Nghiên cứu BadNets và clean fine-tuning trên GTSRB

**Bản nháp chờ review.** Số liệu sơ bộ lấy từ log GitHub Actions; artifacts và phép chia cần được kiểm tra độc lập.

## Chương 1. Tổng quan

### 1.1. Bối cảnh và động cơ

Hệ thống học sâu phụ thuộc vào dữ liệu và quá trình huấn luyện. Nếu một bên không đáng tin cậy tác động vào dữ liệu hoặc mô hình, hệ thống có thể học một hành vi sai chỉ xuất hiện khi đầu vào mang dấu hiệu cụ thể. Gu và cộng sự mô tả rủi ro này trong bối cảnh chuỗi cung ứng mô hình và huấn luyện thuê ngoài [1]. Đối với nhận dạng biển báo, một dự đoán sai có điều kiện là vấn đề cần được đánh giá cẩn trọng.

### 1.2. Mục tiêu, câu hỏi và phạm vi

Mục tiêu là xây dựng một thí nghiệm có thể tái lập trên GTSRB, so sánh một CNN sạch, một CNN bị poisoning theo BadNets và checkpoint của mô hình đó sau clean fine-tuning. Nghiên cứu đặt ba câu hỏi: (1) CA của CNN sạch là bao nhiêu? (2) poisoning ảnh hưởng CA và ASR như thế nào? (3) fine-tuning bằng dữ liệu sạch ảnh hưởng hai chỉ số ra sao? Phạm vi gồm một kiến trúc, một vị trí patch, một lớp mục tiêu và một tỷ lệ poisoning; do đó không đại diện mọi loại backdoor. Kết quả chính dưới đây dùng patch 4×4 theo BA-9 và BA-32; run 3×3 trước đó là kết quả thăm dò riêng.

### 1.3. Đóng góp và bố cục

Nhóm xây dựng pipeline từ phân chia dữ liệu tới huấn luyện, đánh giá và lưu dấu vết thí nghiệm; báo cáo cùng cấu hình, seed, checkpoint và kết quả theo từng run. Đóng góp được giới hạn trong việc đo và phân tích một cấu hình cụ thể, không phải đề xuất defense mới. Chương 2 trình bày lý thuyết; Chương 3 mô tả phương pháp; Chương 4 trình bày kết quả; Chương 5 trả lời câu hỏi và nêu hướng phát triển.

## Chương 2. Cơ sở lý thuyết

### 2.1. Phân loại ảnh và CNN

GTSRB là bộ dữ liệu nhận dạng biển báo 43 lớp, phân bố không cân bằng [3]. Các ảnh cùng một biển trong một chuỗi gần nhau về nội dung; vì vậy phân chia theo track quan trọng khi đánh giá trên tập con trích từ train. Một CNN biến đổi tensor ảnh qua các lớp tích chập và phi tuyến, rồi tạo một logit cho mỗi lớp. Lớp dự đoán là lớp có logit lớn nhất; softmax chuyển logits thành các giá trị tổng bằng một.

### 2.2. Poisoning, trigger và backdoor

Poisoning thay đổi một phần dữ liệu huấn luyện nhằm tác động hành vi học được. Trong dirty-label all-to-one, ảnh không thuộc lớp mục tiêu được gắn trigger và đổi nhãn thành lớp mục tiêu. Clean-label giữ nhãn phù hợp với nội dung gốc, vì vậy cần phân biệt hai hình thức. BadNets cho thấy mô hình có thể biểu hiện tốt trên đầu vào bình thường nhưng tạo sai lệch khi có trigger [1]. Clean fine-tuning tiếp tục huấn luyện checkpoint bằng dữ liệu sạch tin cậy. Fine-Pruning [2] kết hợp cắt tỉa và fine-tuning; phương pháp của nhóm chỉ dùng bước sau và không phải toàn bộ Fine-Pruning. Các tác giả [2] cũng chỉ ra fine-tuning riêng không luôn đủ trước attacker mạnh. Neural Cleanse [4] là hướng phát hiện và giảm thiểu dựa trên tái tạo trigger; đây là phương pháp khác với clean fine-tuning của nghiên cứu này.

### 2.3. Tổng quan phương pháp liên quan

| Nguồn | Phạm vi | Vai trò trong nghiên cứu |
| --- | --- | --- |
| BadNets [1] | Rủi ro huấn luyện/mô hình chứa backdoor, gồm thí nghiệm biển báo | Cơ sở cho mô hình đe dọa và poisoning |
| Fine-Pruning [2] | Kết hợp pruning với fine-tuning để giảm backdoor | Đối chiếu giới hạn của fine-tuning thuần |
| GTSRB [3] | Bộ dữ liệu và benchmark 43 lớp | Nguồn mô tả bài toán và cấu trúc track |
| Neural Cleanse [4] | Tái tạo trigger và giảm thiểu backdoor | Phương pháp phát hiện/phòng thủ liên quan, không triển khai trong thí nghiệm |

Không gán các kết quả trong bài gốc cho thực nghiệm nhóm. Khác biệt về dữ liệu, kiến trúc, khả năng attacker và dữ liệu sạch làm các con số không thể so sánh trực tiếp nếu không có protocol tương đương.

## Chương 3. Phương pháp thực nghiệm

### 3.1. Dữ liệu và mô hình

GTSRB train được chia theo track trong từng lớp thành các phần train, validation và defense độc lập. Tỷ lệ theo track xấp xỉ 70/20/10. Validation chỉ chọn checkpoint; test chính thức chỉ đánh giá cuối. Nhóm cần kiểm tra trùng lặp ảnh vượt phạm vi track và xác minh provenance của tập sạch dùng để fine-tune.

Ảnh RGB được resize 32×32 và chuyển thành tensor [0,1]. CNN gồm ba lớp convolution với 32, 64 và 128 kênh, ReLU sau mỗi lớp, max pooling sau hai lớp đầu, adaptive average pooling và lớp tuyến tính 43 đầu ra. Tối ưu Adam với learning rate 0,001 trong 20 epoch; fine-tuning dùng learning rate 0,0001 trong 5 epoch, batch size 128. Điều kiện attack chọn ngẫu nhiên các ảnh train non-target, gắn patch trắng 4×4 góc dưới phải (các kết quả cũ dùng 3×3 được báo riêng) và đổi nhãn sang target 0. Số lượng chọn bằng 10% kích thước train nếu đủ mẫu non-target. Mô hình clean và attack dùng cùng kiến trúc và cấu hình; defense bắt đầu từ checkpoint attack và chỉ dùng tập defense sạch. Từng giai đoạn chọn checkpoint theo CA validation. Các giá trị và lệnh cụ thể nằm trong cấu hình và README.

### 3.2. Chỉ số và quy trình đánh giá

CA bằng số dự đoán đúng trên ảnh test sạch chia cho toàn bộ ảnh test. ASR bằng số ảnh test gốc non-target sau gắn trigger được dự đoán là target, chia cho toàn bộ ảnh test gốc non-target. Cả tử số và mẫu số được lưu. Ba seed 42, 123, 2026 được chọn trước; do seed thay đổi cả split và khởi tạo, biến thiên phản ánh cả hai nguồn.

```mermaid
flowchart TD
    A["GTSRB train chính thức"] --> B["Chia theo class và track"]
    B --> C["Train"]
    B --> D["Validation sạch"]
    B --> E["Defense sạch"]
    C --> F["CNN sạch"]
    C --> G["Gắn patch và đổi nhãn"]
    G --> H["CNN backdoor"]
    H --> I["Clean fine-tuning"]
    E --> I
    D --> J["Chọn checkpoint theo CA"]
    F --> J
    H --> J
    I --> J
    K["Test chính thức"] --> L["CA và ASR cuối"]
    J --> L
```

### 3.3. Kiểm soát rò rỉ và truy vết

Trong các artifacts, chỉ số train, validation và defense không giao nhau; các mẫu được chọn poison thuộc train và có nhãn gốc non-target. Manifest lưu thứ tự đường dẫn và nhãn, giúp đối chiếu các chỉ số nhưng không băm nội dung ảnh. Audit RGB riêng không phát hiện ảnh giải mã trùng hoàn toàn giữa các tập, không loại trừ ảnh gần giống hoặc xác minh nhãn độc lập. Test chỉ dùng đánh giá cuối, không dùng chọn checkpoint; tránh chọn tham số theo quan sát test rồi xem lại cùng tập là đánh giá độc lập.

## Chương 4. Kết quả và thảo luận

### 4.1. Thiết lập và kết quả

Ba run 4×4 thực hiện trên CPU với Python 3.11.18 và PyTorch 2.5.1, seed 42, 123, 2026; commit thực nghiệm `07e22b2015b84e7c1f17ca7aebe4e9eb6e0bdce0`. Mỗi run có 18.600 ảnh train, 5.280 validation, 2.760 defense và 1.860 mẫu poison. CA tính trên 12.630 ảnh test sạch; ASR tính trên 12.570 ảnh test gốc non-target. Bảng dữ liệu gốc được tổng hợp từ artifacts tại [Actions run 48490946030](https://github.com/thiendinh-org/backdoor-learning-lab/actions/runs/48490946030) và lưu trong [CSV](ba44-4x4-metrics.csv). Mã mô hình tương ứng là `<run_id>/<model>.pt`.

| Seed | Run ID | Mô hình | CA (%) | ASR (%) |
| ---: | --- | --- | ---: | ---: |
| 42 | 20261210T065349.442604Z-seed42 | Clean | 44,06 | 0,70 |
| 42 | 20261210T065349.442604Z-seed42 | Attack | 47,09 | 92,88 |
| 42 | 20261210T065349.442604Z-seed42 | Defense | 48,47 | 90,81 |
| 123 | 20261210T065338.304449Z-seed123 | Clean | 39,72 | 0,19 |
| 123 | 20261210T065338.304449Z-seed123 | Attack | 48,13 | 91,44 |
| 123 | 20261210T065338.304449Z-seed123 | Defense | 50,05 | 93,73 |
| 2026 | 20261210T065345.186146Z-seed2026 | Clean | 52,50 | 0,22 |
| 2026 | 20261210T065345.186146Z-seed2026 | Attack | 48,99 | 96,09 |
| 2026 | 20261210T065345.186146Z-seed2026 | Defense | 48,02 | 89,81 |

| Mô hình | CA trung bình ± SD mẫu (%) | ASR trung bình ± SD mẫu (%) |
| --- | ---: | ---: |
| Clean | 45,43 ± 6,50 | 0,37 ± 0,29 |
| Attack | 48,07 ± 0,95 | 93,47 ± 2,38 |
| Defense | 48,85 ± 1,06 | 91,45 ± 2,04 |

![CA và ASR 4×4 trên GTSRB](ca-asr-4x4.svg)

*Hình 4.1. CA và ASR trung bình qua ba seed; nguồn `reports/ba44-4x4-metrics.csv`, tái tạo bằng `python -m scripts.plot_metrics reports/ba44-4x4-metrics.csv reports/ca-asr-4x4.svg`. Các run ID và checkpoint có trong bảng; độ lệch chuẩn mẫu thể hiện phía trên.*

### 4.2. Phân tích theo câu hỏi nghiên cứu

ASR của attack trung bình 93,47%, trong khi đối chứng clean là 0,37%. Sau fine-tuning, ASR trung bình là 91,45%, giảm 2,02 điểm phần trăm so với attack. Theo seed 42, 123 và 2026, ASR defense trừ attack lần lượt khoảng −2,07, +2,29 và −6,28 điểm phần trăm; seed 123 tăng sau defense. Do đó không có bằng chứng backdoor đã được loại bỏ trong cấu hình này. CA defense trung bình cao hơn attack 0,77 điểm phần trăm theo các số chưa làm tròn; đây là so sánh mô tả, không khẳng định quan hệ nhân quả tổng quát.

### 4.3. Độ tin cậy và giới hạn

CA clean ở mức thấp và biến động 39,72–52,50%. Chỉ có ba seed; mỗi seed thay đổi cả phân chia và khởi tạo, dùng cùng test, nên SD không phải khoảng tin cậy trên ảnh. Một kiến trúc, target, patch và poison rate không đại diện mọi backdoor. Defense dựa trên giả định tập sạch đáng tin cậy; chọn checkpoint theo CA validation không đảm bảo ASR thấp. Dữ liệu có thể mất cân bằng lớp. Audit riêng không tìm thấy RGB trùng hoàn toàn giữa các tập, nhưng chưa loại trừ ảnh gần giống hay kiểm chứng độc lập nhãn gốc. Chênh lệch với paper [1] hoặc [2] không thể diễn giải như tái lập trực tiếp do khác dataset, mô hình và protocol. Kết quả thăm dò patch 3×3 được giữ riêng tại [báo cáo cũ](results-2026-12-09.md).

## Chương 5. Kết luận và hướng phát triển

### 5.1. Kết luận theo câu hỏi nghiên cứu


Với cấu hình và ba seed đã đo, tấn công đạt ASR cao và clean fine-tuning không loại bỏ backdoor; CA clean thấp giới hạn khả năng áp dụng. Cụ thể, CA clean trung bình 45,43%; poisoning đưa ASR trung bình lên 93,47%; fine-tuning làm ASR trung bình còn 91,45%, trong đó seed 123 tăng. Các quan sát này chỉ áp dụng cho thiết lập được mô tả. Các kết quả cần được nhóm review chéo trước khi chốt.

### 5.2. Hướng phát triển
 Có thể tiếp tục khảo sát nhiều seed, target, patch và kiến trúc, rồi mở rộng Tiny ImageNet nếu đủ tài nguyên. Mọi thay đổi phải được chọn trên train/validation và đánh giá độc lập; early stopping theo patience chưa được thực thi trong các run này.

## Tài liệu tham khảo

[1] T. Gu, B. Dolan-Gavitt, S. Garg, *BadNets: Identifying Vulnerabilities in the Machine Learning Model Supply Chain*, arXiv:1708.06733, 2017. https://arxiv.org/abs/1708.06733

[2] K. Liu, B. Dolan-Gavitt, S. Garg, *Fine-Pruning: Defending Against Backdooring Attacks on Deep Neural Networks*, 2018. https://arxiv.org/abs/1805.12185

[3] J. Stallkamp, M. Schlipsing, J. Salmen, C. Igel, *The German Traffic Sign Recognition Benchmark: A Multi-Class Classification Competition*, IJCNN 2011. https://www.ini.rub.de/upload/file/1470692848_f03494010c16c36bab9e/StallkampEtAl_GTSRB_IJCNN2011.pdf

[4] B. Wang, Y. Yao, S. Shan, H. Li, B. Viswanath, H. Zheng, B. Y. Zhao, *Neural Cleanse: Identifying and Mitigating Backdoor Attacks in Neural Networks*, IEEE Symposium on Security and Privacy, 2019. https://doi.org/10.1109/SP.2019.00031
