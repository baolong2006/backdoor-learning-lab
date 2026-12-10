# BA-17 — Từ ảnh RGB đến kết quả phân loại 43 lớp

Tài liệu cho [BA-17](https://ie104.atlassian.net/browse/BA-17), thuộc [BA-4](https://ie104.atlassian.net/browse/BA-4). Mục tiêu là giải thích được luồng `image → convolution → logits → class`, đọc shape tensor ảnh và phân biệt logits với softmax. Kiến trúc và tiền xử lý được đối chiếu với [src/experiment.py](../src/experiment.py).

## 1. Bài toán của nhóm

Phân loại ảnh là nhận một ảnh và chọn một nhãn trong tập lớp đã định nghĩa. Với GTSRB, nhóm có 43 lớp biển báo, được mã hóa bằng các chỉ số từ 0 đến 42. Một ảnh có một nhãn gốc; mô hình tạo một điểm số cho từng lớp rồi chọn lớp có điểm cao nhất.

CNN sạch được huấn luyện bằng ảnh và nhãn gốc, không chèn trigger hay cố tình đổi nhãn. Mô hình sạch vẫn có thể dự đoán sai. Trong thí nghiệm, nó làm đối chứng để so sánh với mô hình bị poisoning và mô hình sau fine-tuning.

## 2. Đọc shape tensor RGB

Sau tiền xử lý, một ảnh có shape `(3, 32, 32)`. Khi thêm chiều batch, một ảnh thành `(1, 3, 32, 32)`; bốn ảnh thành `(4, 3, 32, 32)`.

| Thành phần | Ý nghĩa |
| --- | --- |
| `N` | Số ảnh trong batch. |
| `C = 3` | Ba kênh màu đỏ, xanh lá, xanh dương. |
| `H = 32` | Chiều cao sau resize. |
| `W = 32` | Chiều rộng sau resize. |

PyTorch nhận dữ liệu ở dạng `(N, C, H, W)` trong CNN này. `ToTensor` chuyển ảnh RGB 8 bit từ các giá trị 0–255 sang tensor float trong khoảng 0–1 và đặt chiều kênh lên trước. Ví dụ pixel RGB `(64, 128, 192)` thành khoảng `(0.250980, 0.501961, 0.752941)`. Pipeline hiện không áp dụng thêm `Normalize(mean, std)`.

**Ba kênh màu ở đầu vào và 43 lớp ở đầu ra là hai khái niệm khác nhau.** Ba kênh mô tả cách lưu màu của ảnh; 43 lớp mô tả các nhãn mà mô hình cần phân loại.

## 3. Ảnh đi qua CNN như thế nào?

Convolution dùng các bộ lọc có tham số học được để kết hợp thông tin trong vùng ảnh nhỏ. Các lớp đầu có thể học đặc trưng đơn giản như cạnh hoặc thay đổi màu; các lớp sau kết hợp đặc trưng thành biểu diễn phù hợp với bài toán. Bộ lọc của mô hình chưa huấn luyện chưa có ý nghĩa nhận dạng đã được kiểm chứng.

ReLU thay giá trị âm bằng 0. Max pooling lấy giá trị lớn nhất trong từng vùng để giảm kích thước không gian. Adaptive average pooling lấy trung bình trên không gian để mỗi kênh còn một giá trị. Cuối cùng, lớp linear chuyển 128 đặc trưng thành 43 logits.

```mermaid
flowchart LR
  A["Ảnh RGB"] --> B["Resize + ToTensor<br/>(N,3,32,32)"]
  B --> C["Convolution + ReLU + Pooling<br/>Trích đặc trưng"]
  C --> D["Average pooling + Flatten<br/>(N,128)"]
  D --> E["Linear<br/>43 logits mỗi ảnh"]
  E --> F["argmax<br/>Chỉ số lớp 0–42"]
  E --> G["Softmax theo chiều lớp<br/>43 giá trị có tổng bằng 1"]
  G --> F
```

Shape theo đúng CNN trong repo:

| Bước | Shape với một ảnh | Điều cần hiểu |
| --- | --- | --- |
| Đầu vào | `(1,3,32,32)` | Một ảnh RGB. |
| Conv 3→32, ReLU | `(1,32,32,32)` | 32 feature maps; kernel 3, padding 1 giữ nguyên H và W. |
| MaxPool 2 | `(1,32,16,16)` | H và W giảm một nửa. |
| Conv 32→64, ReLU | `(1,64,16,16)` | Số kênh đặc trưng tăng lên 64. |
| MaxPool 2 | `(1,64,8,8)` | H và W lại giảm một nửa. |
| Conv 64→128, ReLU | `(1,128,8,8)` | 128 kênh đặc trưng. |
| AdaptiveAvgPool 1 | `(1,128,1,1)` | Mỗi kênh còn một giá trị trung bình. |
| Flatten | `(1,128)` | Một vector đặc trưng cho mỗi ảnh. |
| Linear 128→43 | `(1,43)` | Một điểm số cho mỗi lớp GTSRB. |

Ở các lớp convolution, số kênh 32/64/128 là số feature maps. Chỉ lớp phân loại cuối tạo 43 điểm ứng với 43 lớp.

## 4. Logits, softmax và lớp dự đoán

**Logits** là các điểm số chưa chuẩn hóa ở đầu ra của lớp linear. Logit có thể âm hoặc dương, không bắt buộc nằm trong 0–1 và tổng không bắt buộc bằng 1. Với batch N ảnh, `logits.shape = (N,43)`.

**Softmax** biến logits của từng ảnh thành các giá trị dương có tổng bằng 1:

```text
p_i = exp(z_i) / tổng_j exp(z_j)
```

Trong mã, dùng `torch.softmax(logits, dim=1)` vì chiều 1 là chiều lớp. Các giá trị này là phân bố dự đoán của mô hình; chúng không tự bảo đảm xác suất đã được hiệu chuẩn đúng.

Ví dụ riêng cho ba lớp để dễ tính, không thay thế đầu ra 43 lớp của CNN:

```text
logits:          [2.0,      1.0,      0.1]
softmax xấp xỉ: [0.659001, 0.242433, 0.098566]
lớp dự đoán:     0
```

`argmax` trả chỉ số phần tử lớn nhất. Softmax giữ thứ tự logits trong toán học, nên lấy `logits.argmax(dim=1)` là đủ để chọn lớp. Không cần tính softmax nếu chỉ cần nhãn dự đoán. `argmax` trả chỉ số lớp, không tự trả tên biển báo và cũng không chứng minh dự đoán đúng.

Khi huấn luyện bằng nhãn chỉ số lớp, `nn.CrossEntropyLoss` nhận trực tiếp logits và nhãn gốc. Không áp softmax trước loss này; PyTorch đã thực hiện phép tính tương đương log-softmax kết hợp negative log-likelihood. Trong repo, quá trình học gồm tính loss, `loss.backward()` và `optimizer.step()` để cập nhật tham số.

## 5. Chạy ví dụ và đọc output

Sau khi cài dependencies theo [README](../README.md), chạy từ thư mục gốc repo:

```bash
python -m scripts.ba17_cnn_walkthrough
```

Trên PowerShell, có thể gọi trực tiếp Python của môi trường dự án:

```powershell
.\.venv\Scripts\python.exe -m scripts.ba17_cnn_walkthrough
```

Script tạo ảnh RGB tổng hợp màu đồng nhất kích thước 48×24, dùng cùng thao tác resize/ToTensor với pipeline và dùng lớp `CNN` hiện có. Nó in shape sau từng lớp, tổng softmax, chỉ số dự đoán và ví dụ ba lớp ở trên. Script đối chiếu luồng theo từng lớp với `CNN.forward`, kiểm tra logits hữu hạn, tổng softmax bằng 1 và argmax không đổi.

Các dòng cần nhận ra trong output:

```text
Image tensor (C,H,W): (3, 32, 32), dtype=torch.float32
Batch (N,C,H,W): (1, 3, 32, 32)
Flatten: (1, 128)
Logits (N,classes): (1, 43)
Softmax sum per image: 1.000000
```

Ví dụ đã chạy thành công trên Windows với Python 3.11.9, PyTorch 2.5.1+cpu và torchvision 0.20.1+cpu. Xem [log thực tế](../reports/ba17-cnn-walkthrough.txt) và [phiếu kiểm chứng BA-17](../reports/ba17-validation.md). Đây là kết quả chạy local; các lượt CI và commit tương ứng được xem riêng trong phần Checks của PR.

CNN dùng trọng số khởi tạo ngẫu nhiên với seed 42 và chạy trên CPU. Ảnh tổng hợp không phải ảnh GTSRB; chỉ số lớp in ra chỉ minh họa thao tác chọn lớp. Ví dụ không đo CA/ASR và không xác nhận khả năng nhận dạng biển báo.

Workflow [BA17 CNN walkthrough](../.github/workflows/ba17-cnn-walkthrough.yml) chạy khi PR hoặc commit trên `main` thay đổi script minh họa, CNN, dependencies hay chính workflow. Workflow dùng Python 3.11 với dependencies của repo và lưu output thành artifact `ba17-cnn-walkthrough`. Chỉ dùng log và artifact của lượt chạy đã thành công làm bằng chứng CI, ghi kèm commit thực thi khi review.

## 6. Phần trình bày ngắn để tự luyện

> Bài toán của nhóm là phân loại ảnh biển báo thành 43 lớp. Sau tiền xử lý, một ảnh RGB có shape 3×32×32; khi đưa vào mạng phải có thêm chiều batch. CNN trích đặc trưng qua convolution, ReLU và pooling, rồi lớp linear tạo 43 logits. Logits là điểm số chưa chuẩn hóa. Softmax biến chúng thành phân bố có tổng bằng 1, còn argmax chọn chỉ số lớp có điểm cao nhất. Khi train, CrossEntropyLoss nhận logits trực tiếp cùng nhãn đúng. Mô hình sạch học từ dữ liệu và nhãn gốc, tạo cơ sở để so sánh với mô hình backdoor.

Tự trả lời trước khi xem gợi ý:

1. Một batch 8 ảnh RGB 32×32 có shape gì?
2. Tại sao đầu vào có 3 kênh nhưng đầu ra có 43 giá trị?
3. `(8,43)` là 8 nhãn hay 8 bộ điểm số? Sau argmax còn shape gì?
4. Logits có bắt buộc tổng bằng 1 không? Softmax có làm đổi lớp được chọn không?
5. Vì sao không đặt softmax trước CrossEntropyLoss trong pipeline này?
6. Ví dụ vừa chạy có chứng minh CNN phân loại biển báo đúng không?

Gợi ý: (1) `(8,3,32,32)`; (2) kênh màu và số lớp là hai đại lượng khác nhau; (3) 8 bộ điểm số, sau argmax là `(8,)`; (4) logits không có ràng buộc đó, softmax giữ thứ tự trong toán học; (5) loss nhận logits trực tiếp và đã kết hợp log-softmax; (6) ảnh tổng hợp và trọng số ngẫu nhiên chỉ kiểm chứng luồng tính toán.

## 7. Bằng chứng cho BA-17

| Yêu cầu Jira | Bằng chứng chuẩn bị |
| --- | --- |
| Đọc issue cha và tài liệu liên kết | Phạm vi BA-4 ở mục 1; liên kết nguồn ở cuối tài liệu. |
| Vẽ luồng image → convolution → logits → class | Sơ đồ và bảng shape ở mục 3. |
| Thử in shape tensor RGB | Script và output runtime ở mục 5. |
| Giải thích softmax/logits và 43 lớp | Mục 4, đoạn trình bày và câu hỏi tự kiểm tra. |
| Chạy kiểm chứng và ghi tham số | Script in phiên bản, CPU, seed; workflow lưu log và artifact. |
| Review | Người học cần tự giải thích lại; người review ghi kết luận thực tế trước khi nghiệm thu. |

Tài liệu và output là bằng chứng kỹ thuật. Việc đã tạo tài liệu không tự xác nhận người học đã hiểu bài hoặc BA-17 đã được nghiệm thu.

## Nguồn đọc

- [PyTorch — Tensors](https://docs.pytorch.org/tutorials/beginner/basics/tensorqs_tutorial.html): shape, dtype và tensor.
- [PyTorch — Build the Neural Network](https://docs.pytorch.org/tutorials/beginner/basics/buildmodel_tutorial.html): lớp mạng, logits và softmax.
- [PyTorch 2.5.1 — CrossEntropyLoss](https://github.com/pytorch/pytorch/blob/v2.5.1/torch/nn/modules/loss.py#L1146): docstring về đầu vào logits và nhãn lớp.
- [PyTorch 2.5.1 — softmax](https://github.com/pytorch/pytorch/blob/v2.5.1/torch/nn/functional.py): docstring của `softmax`, công thức và chuẩn hóa theo một chiều.
- [CNN và pipeline của nhóm](../src/experiment.py), [thuật ngữ nền tảng](foundations.md), [cấu hình chạy](../configs/default.json). Ví dụ dùng API có trong PyTorch 2.5.1 mà repo đang ghim; phiên bản thực tế được in trong log.
