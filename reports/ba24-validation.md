# BA-24 — Kiểm chứng môi trường nghiên cứu

Ngày kiểm chứng local: 10/12/2026. Công việc: [BA-24](https://ie104.atlassian.net/browse/BA-24), thuộc [BA-6](https://ie104.atlassian.net/browse/BA-6).

## Yêu cầu và thay đổi

BA-24 yêu cầu cài torch, torchvision, numpy, pandas, matplotlib, PyYAML và pytest với phiên bản tương thích; kiểm tra import, CPU/GPU và lưu bằng chứng. BA-6 bổ sung yêu cầu Python 3.11, venv, lệnh cài có thể lặp lại và một batch CNN trên CPU.

`requirements.txt` giữ nguyên bốn dependency đang dùng và bổ sung bốn thư viện nghiên cứu còn thiếu, tất cả ghim phiên bản trực tiếp. `scripts/check_environment.py` import cả tám thư viện và thực hiện các phép thử nhỏ; `scripts/smoke_test.py` kiểm tra một bước huấn luyện CNN. README có lệnh cài CPU cho Linux/Fedora và Windows PowerShell. Workflow Setup smoke tạo môi trường mới trên Ubuntu và Windows, cài từ requirements, chạy kiểm chứng và lưu artifact.

## Môi trường local đã kiểm chứng

| Thành phần | Phiên bản |
| --- | --- |
| Python | 3.11.9, trong venv |
| torch | 2.5.1+cpu |
| torchvision | 0.20.1+cpu |
| numpy | 1.26.4 |
| pandas | 3.0.6 |
| matplotlib | 3.11.2 |
| PyYAML | 6.0.4; import bằng tên `yaml` |
| pytest | 9.2.0 |
| Pillow | 11.0.0 |

Pip đã phân giải dependencies với ràng buộc của repo trước khi cài. Với Python 3.11, metadata của pandas 3.0.6 yêu cầu NumPy >=1.26.0; matplotlib 3.11.2 yêu cầu NumPy >=1.25. Bộ phiên bản trên giữ NumPy 1.26.4 và đã được kiểm tra thực tế. Các dependency trực tiếp được ghim; dependency gián tiếp do pip phân giải theo nền tảng, nên đây chưa phải lockfile có hash cho toàn bộ môi trường.

Nguồn metadata: [pandas 3.0.6](https://pypi.org/project/pandas/3.0.6/), [matplotlib 3.11.2](https://pypi.org/project/matplotlib/3.11.2/), [PyYAML 6.0.4](https://pypi.org/project/PyYAML/6.0.4/), [pytest 9.2.0](https://pypi.org/project/pytest/9.2.0/). Phiên bản import thực tế được lưu trong [ba24-environment.json](ba24-environment.json).

## Kiểm chứng và bằng chứng

| Kiểm tra | Kết quả local |
| --- | --- |
| `pip install -r requirements.txt` | Thành công trong venv Python 3.11.9. |
| `pip check` | `No broken requirements found.` |
| Import đủ thư viện | PASS; xem [JSON môi trường](ba24-environment.json). |
| NumPy/pandas | Tạo DataFrame và tính tổng bằng 3. |
| PyYAML | `safe_load` đọc được cấu hình tổng hợp có 43 lớp. |
| Matplotlib | Backend Agg tạo PNG hợp lệ trong bộ nhớ, không cần GUI. |
| Pillow/torchvision | Ảnh RGB chuyển thành tensor hữu hạn `(3,8,8)`. |
| PyTorch device | CPU; phép tính tensor trả 3.0. |
| Một batch CNN | Input `(4,3,32,32)`, logits `(4,43)`, loss hữu hạn 3.782666; backward và optimizer step thành công. Xem [log smoke](ba24-smoke-test.txt). |
| Bộ test của repo | 15 test qua bằng pytest; xem [log pytest](ba24-pytest.txt). |
| Cú pháp và workflow | Cú pháp Python và cấu trúc YAML hợp lệ; matrix gồm Ubuntu và Windows. |

Môi trường local dùng bản PyTorch CPU: `torch.version.cuda=null`, `torch.cuda.is_available()=false`. Đây không phải bằng chứng GPU hoặc driver bị lỗi, và không xác nhận CUDA đã được kiểm chứng. Script sẽ thực hiện phép tính trên CUDA khi bản PyTorch đang dùng thực sự báo CUDA khả dụng. Kết quả CI phải được xem riêng tại Checks của PR, gồm artifact `ba24-environment-ubuntu-latest` và `ba24-environment-windows-latest` nếu các job thành công.

## Lặp lại

Thực hiện phần thiết lập CPU trong [README](../README.md), sau đó chạy:

```powershell
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m scripts.check_environment
.\.venv\Scripts\python.exe -m scripts.smoke_test
.\.venv\Scripts\python.exe -m pytest -q
```

Các phép thử không tải GTSRB và không tạo kết quả CA/ASR. PyYAML được cài cho công cụ nghiên cứu; pipeline train hiện dùng JSON. Bằng chứng và PR cần được review trước khi nghiệm thu BA-24.
