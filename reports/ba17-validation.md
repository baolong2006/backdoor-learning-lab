# BA-17 — Phiếu kiểm chứng ví dụ CNN

Ngày kiểm chứng: 10/12/2026. Issue: [BA-17](https://ie104.atlassian.net/browse/BA-17), người được giao: Võ Hữu Bảo Long.

## Phạm vi và mã nguồn

- Mã CNN gốc: `src/experiment.py`, từ base commit `d1c050038bc6d26bb3448ace5c8d35b05ef2ad12`.
- Phần bổ sung trên nhánh `codex/ba17-cnn-walkthrough`: tài liệu, script minh họa, log và workflow CI. Các kết quả bên dưới được ghi từ lượt chạy local trước khi gửi PR.
- [Tài liệu học](../docs/ba17-cnn-walkthrough.md), [script](../scripts/ba17_cnn_walkthrough.py), [log chạy thực tế](ba17-cnn-walkthrough.txt).
- Không thay đổi kiến trúc CNN, quá trình train hoặc kết quả thí nghiệm GTSRB.

## Môi trường thực tế

| Thành phần | Giá trị |
| --- | --- |
| Hệ điều hành | Windows, CPU |
| Python | 3.11.9 |
| PyTorch | 2.5.1+cpu |
| torchvision | 0.20.1+cpu |
| NumPy | 1.26.4 |
| Pillow | 11.0.0 |
| Seed ví dụ | 42 |

Dùng Python trong `.venv` để chạy đúng môi trường đã cài dependencies của repo.

## Lệnh và kết quả

Từ thư mục gốc repository, trên PowerShell:

```powershell
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m scripts.ba17_cnn_walkthrough
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

| Kiểm tra | Kết quả quan sát |
| --- | --- |
| Dependencies theo `requirements.txt` | Đã cài đầy đủ; `pip check`: `No broken requirements found.` |
| Tensor một ảnh RGB | `(3,32,32)`, `float32`; pixel RGB đầu tiên: `0.250980, 0.501961, 0.752941`. |
| Thêm chiều batch | `(1,3,32,32)`. |
| Feature vector sau flatten | `(1,128)`. |
| Đầu ra CNN | `(1,43)` logits hữu hạn. |
| Luồng theo từng lớp | Khớp `CNN.forward` bằng `torch.testing.assert_close`. |
| Softmax theo chiều lớp | Tổng của mỗi ảnh bằng 1 trong dung sai số thực, in ra `1.000000`. |
| Chọn lớp | Argmax của logits và softmax trùng nhau trong ví dụ. |
| Ví dụ ba lớp riêng | `[2,1,0.1]` → `[0.659001,0.242433,0.098566]`, chọn chỉ số 0. |
| Mã thoát script | 0, kết thúc bằng dòng `PASS`. |
| Kiểm tra tích hợp trước PR | 15 unit tests hiện có đều qua; output ví dụ khớp log đã lưu; cú pháp Python và liên kết Markdown local hợp lệ. |

## Giới hạn và review

Ảnh màu tổng hợp 48×24 được resize thành 32×32. CNN chưa huấn luyện, không nạp checkpoint và không tải GTSRB. Chỉ số dự đoán 25 trong log không phải kết quả nhận dạng biển báo đúng. Ví dụ này không đo CA/ASR.

Bằng chứng trên xác nhận luồng tính toán và nội dung minh họa đã được chạy. Người học vẫn cần tự giải thích logits, softmax và đầu ra 43 lớp; người review ghi kết luận thực tế trước khi nghiệm thu BA-17. Phiếu này không tự xác nhận việc học hoặc review đã hoàn tất.
