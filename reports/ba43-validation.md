# BA-43 — Kiểm chứng CA/ASR trước và sau defense

**Trạng thái:** Đã bổ sung kiểm chứng và truy vết CSV; chờ review chéo, chưa tự nghiệm thu Jira.

Yêu cầu: [BA-43](https://ie104.atlassian.net/browse/BA-43), [BA-38](https://ie104.atlassian.net/browse/BA-38), [BA-39](https://ie104.atlassian.net/browse/BA-39) và task cha [BA-12](https://ie104.atlassian.net/browse/BA-12).

## Phần đã có

[src/experiment.py](../src/experiment.py) đã dùng cùng hàm `accuracy` cho clean, attack và defense: CA trên test sạch, ASR trên test gốc non-target được gắn trigger. Hàm dùng `eval()`/`no_grad()` và lưu cả tử số/mẫu số. Các phép kiểm công thức và edge case của BA-38/39 tiếp tục được tái sử dụng; không thêm hàm tính CA/ASR hoặc huấn luyện lại mô hình.

Số liệu trước/sau defense đã có trong [CSV 4×4](ba44-4x4-metrics.csv) và [báo cáo thực nghiệm](results-4x4-2026-12-10.md). Nguồn: [Actions run 48490946030](https://github.com/thiendinh-org/backdoor-learning-lab/actions/runs/48490946030), commit `07e22b2015b84e7c1f17ca7aebe4e9eb6e0bdce0`, ba seed 42, 123, 2026. BA-42 có [PR kiểm chứng riêng #28](https://github.com/thiendinh-org/backdoor-learning-lab/pull/28); thay đổi BA-43 không phụ thuộc PR đó.

## Phần thiếu đã bổ sung

Script [extract_metrics.py](../scripts/extract_metrics.py) trước đây có thể chấp nhận `NaN`, vì so sánh sai số với `NaN` không báo vượt ngưỡng. Script cũng chấp nhận tỷ lệ ASR tự khớp phép chia nhưng dùng cả ảnh target trong mẫu số. Đã tái hiện hai trường hợp trên bản sao artifact, không sửa artifact gốc.

- Luôn từ chối CA/ASR không hữu hạn hoặc ngoài [0,1]; đối chiếu mẫu số với số lượng test/non-target trong metadata khi có.
- Thêm `--verify-checkpoints`: tính lại hash manifest test, đếm toàn bộ ảnh cho CA và chỉ nhãn khác target cho ASR, đối chiếu metadata, yêu cầu cùng danh sách test giữa các run; yêu cầu checkpoint tồn tại và ghi SHA-256 từng file.
- Tiếp tục từ chối run ID lặp, khác commit/config hoặc thiếu hàng model. CSV được ghi với LF để kiểm tra định dạng Git qua trên Windows.
- Bổ sung vào chính CSV hiện có các cột `checkpoint`, `checkpoint_sha256`, `test_manifest_sha256`, `target`, `patch_size`, `poison_fraction`; giữ nguyên mọi giá trị của 10 cột cũ. Không tạo bảng đo mới song song.
- [test_extract_metrics.py](../tests/test_extract_metrics.py) kiểm các lỗi trên, checkpoint thiếu, manifest bị sửa, cấu hình trộn và tương thích artifact lịch sử. Dùng [workflow Metric tests hiện có](../.github/workflows/ba39-tests.yml).

## Kết quả kiểm chứng

- Cả ba artifact tải từ run gốc có đủ chín hàng clean/attack/defense. Mẫu số CA là **12.630**, ASR là **12.570**; hash danh sách test chung là `79e973c34dd394fab239e9c0271dd098b26a8fe37ee41b629b27e9c21af44a80`.
- Đã đối chiếu từng trường cũ với CSV trong repo: chín hàng số liệu đều khớp. Hàm dựng biểu đồ CA/ASR cho kết quả giống hệt trước khi thêm cột truy vết; số liệu và hình báo cáo không cần thay lại.
- Bảy kiểm thử mới qua; toàn bộ trên Windows/Python 3.11.9: **27 tests và 19 subtests qua**. Các trường hợp cố ý sai đã bị từ chối.
- ZIP dùng khi kiểm chứng được đóng gói lại tại máy từ ba thư mục artifact đã tải trước đó; byte checkpoint giữ nguyên. Không khẳng định ZIP đóng lại có cùng hash với ZIP tải từ GitHub.

## Chạy lại

Từ gốc repo với venv đã kích hoạt, dùng ba ZIP có thư mục run bên trong:

```bash
python -m scripts.extract_metrics <seed42.zip> <seed123.zip> <seed2026.zip> --verify-checkpoints --output outputs/verified-4x4-metrics.csv
python -m unittest discover -s tests -p test_extract_metrics.py -v
python -m pytest -q
```

Trên PowerShell thay `python` bằng `.\.venv\Scripts\python.exe`. Giữ thư mục `outputs/` tồn tại trước khi xuất. Bỏ cờ xác minh khi trích artifact lịch sử không có manifest/checkpoint; chế độ cũ vẫn kiểm tỷ lệ hữu hạn nhưng không cung cấp bằng chứng hash checkpoint.

## Giới hạn và review

Đây là kiểm chứng và bổ sung provenance của **số liệu đã đo**, không phải đánh giá lại ảnh GTSRB hay kết quả của run mới. Hash checkpoint nhận diện file được cung cấp; hash manifest chỉ đại diện danh sách path/label, không chứng minh nội dung ảnh hay tự chứng minh số liệu được đo từ đúng weights. Luồng đo phải tiếp tục được reviewer đối chiếu với mã tại commit và artifact gốc. [Phân tích trước/sau defense](ba44-ba46-analysis.md) đã ghi rõ ASR còn cao và có seed tăng sau defense; không diễn giải việc kiểm chứng CSV thành bằng chứng phòng thủ hiệu quả.
