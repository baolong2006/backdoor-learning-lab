# CNN và thuật ngữ backdoor

Thực hành [BA-17: từ ảnh RGB đến kết quả phân loại 43 lớp](ba17-cnn-walkthrough.md) có sơ đồ CNN, bảng shape, ví dụ logits/softmax và lệnh chạy kiểm chứng.

## Phân loại ảnh

Ảnh RGB sau xử lý có shape (N, 3, 32, 32), với N là batch size. CNN áp dụng convolution và các phép phi tuyến để trích đặc trưng, sau đó lớp phân loại tạo 43 logits cho mỗi ảnh. Logit là điểm số chưa chuẩn hóa; softmax chuyển các điểm thành phân bố tổng bằng 1. Lớp dự đoán là chỉ số logit lớn nhất; cross-entropy thường nhận logits trực tiếp.

## Các khái niệm

| Khái niệm | Ý nghĩa |
| --- | --- |
| Clean training | Huấn luyện bằng ảnh và nhãn nguyên gốc. |
| Data poisoning | Đưa mẫu bị sửa vào tập huấn luyện để tác động mô hình. |
| Trigger | Mẫu biến đổi được áp vào ảnh để kích hoạt hành vi mong muốn. |
| Dirty-label | Nhãn của mẫu bị sửa, ở đây đổi sang lớp mục tiêu. |
| Clean-label | Nhãn vẫn phù hợp với lớp thật; không đồng nghĩa với không có poisoning. |
| Backdoor | Hành vi sai có điều kiện theo trigger, trong khi hành vi trên ảnh sạch có thể vẫn bình thường. |
| Targeted ASR | Tỷ lệ ảnh non-target gắn trigger bị phân loại thành lớp mục tiêu. |

Luồng dự kiến: train sạch → chọn một phần ảnh non-target → thêm trigger và đổi nhãn → huấn luyện CNN → checkpoint backdoor. Validation giữ sạch để chọn checkpoint; test độc lập dùng đánh giá CA sạch và ASR có trigger. Defense dùng tập sạch tin cậy riêng để fine-tune checkpoint, rồi đánh giá lại trên cùng test.

## Luồng dữ liệu và checkpoint

```mermaid
flowchart TD
  A[Train chính thức] --> B[Chia theo lớp và track]
  B --> C[Train]
  B --> D[Validation sạch]
  B --> E[Defense sạch]
  C --> F[Chọn ảnh non-target]
  F --> G[Gắn trigger và đổi nhãn]
  G --> H[Huấn luyện CNN backdoor]
  D --> I[Chọn checkpoint theo CA]
  H --> I
  I --> J[Checkpoint backdoor]
  J --> K[Fine-tuning]
  E --> K
  K --> L[Checkpoint defense]
  T[Test chính thức] --> M[CA trên ảnh sạch]
  T --> N[ASR trên ảnh non-target có trigger]
  J --> M
  J --> N
  L --> M
  L --> N
```

Train, validation và defense không giao nhau theo chỉ số và track. Validation chỉ để chọn checkpoint; test chính thức không được dùng để huấn luyện, fine-tune hoặc chọn checkpoint. ASR có mẫu số là số ảnh test non-target. Clean-label giữ nhãn gốc; dirty-label đổi nhãn mục tiêu. Tập defense được giả định là sạch và đáng tin cậy; cần xác minh nguồn trước khi áp dụng ngoài thí nghiệm.
