# BA-20–22: BadNets và phòng thủ — ghi chú đọc

## BadNets: mô hình đe doạ và phương pháp

Gu, Dolan-Gavitt và Garg, *BadNets: Identifying Vulnerabilities in the Machine Learning Model Supply Chain*, arXiv:1708.06733, bản đầu 2017, bản sửa 2019. [Nguồn gốc](https://arxiv.org/abs/1708.06733).

Bài viết xét nguy cơ khi chủ sở hữu thuê ngoài huấn luyện hoặc dùng mô hình có sẵn: bên huấn luyện độc hại có thể cung cấp mô hình xử lý bình thường ảnh thông thường nhưng phản ứng sai khi đầu vào có trigger. Tác giả khảo sát chữ số MNIST, nhận dạng biển báo Mỹ và chuyển giao mô hình. Phương pháp tạo ví dụ gắn trigger và gán mục tiêu trong dữ liệu huấn luyện; họ khảo sát hành vi trên ảnh sạch và ảnh có trigger. Nghiên cứu của nhóm áp dụng ý tưởng này cho GTSRB với patch 4×4 và nhãn đích 0; đây là cấu hình của nhóm, không phải kết quả của paper gốc. Các kết quả paper trên biển báo Mỹ không tự áp dụng thành số liệu GTSRB của nhóm.

| Thuật ngữ | Nghĩa |
|---|---|
| Trigger | Mẫu hoặc phép biến đổi nhằm kích hoạt hành vi sai có điều kiện. |
| Target class | Nhãn attacker muốn mô hình dự đoán. |
| Dirty-label | Mẫu được gắn trigger có nhãn huấn luyện thay đổi; clean-label giữ nhãn phù hợp lớp gốc. |
| CA | Tỷ lệ dự đoán đúng trên ảnh test sạch. |
| ASR có mục tiêu | Tỷ lệ ảnh test gốc non-target, khi có trigger, được dự đoán thành target. |

## Clean fine-tuning so với Fine-Pruning

Liu, Dolan-Gavitt và Garg, *Fine-Pruning: Defending Against Backdooring Attacks on Deep Neural Networks*, 2018, [arXiv:1805.12185](https://arxiv.org/abs/1805.12185). Tác giả khảo sát pruning và fine-tuning, chỉ ra từng phương pháp riêng có thể không đủ trước attacker mạnh; Fine-Pruning kết hợp pruning và fine-tuning.

| Nội dung | Clean fine-tuning thuần | Fine-Pruning |
|---|---|---|
| Đầu vào giả định | Checkpoint nghi ngờ và dữ liệu sạch tin cậy có nhãn để cập nhật mô hình. | Checkpoint nghi ngờ và dữ liệu sạch để quan sát hoạt hóa, sau đó fine-tune. |
| Thao tác | Cập nhật tham số bằng dữ liệu sạch. | Pruning các neuron theo hoạt hóa trên dữ liệu sạch rồi fine-tune. |
| Điểm mạnh trong dự án | Baseline dễ triển khai và đối chiếu trước/sau. | Kết hợp hai phép can thiệp; paper đánh giá trên nhiều miền. |
| Giới hạn | Cần clean data; có thể giữ backdoor, gây thay đổi CA. | Có thể làm giảm CA; hiệu quả tùy attacker và mô hình, không bảo đảm loại bỏ mọi backdoor. |

Nhóm chọn fine-tuning thuần làm baseline đơn giản, không gọi là Fine-Pruning. Dữ liệu defense lấy từ train gốc, tách khỏi train và validation, được giả định sạch; tính sẵn có và độ tin cậy cần kiểm chứng trong ứng dụng thực. Cấu hình trong repo chạy đủ 5 epoch, chọn checkpoint theo CA validation; chưa thực hiện early stopping theo patience. Test không được dùng để chọn epoch hoặc cấu hình.

## Related work có thể dùng trong Chương 2

| Tác giả, năm, nguồn | Threat model / dataset | Phương pháp | Giới hạn liên quan |
|---|---|---|---|
| Gu, Dolan-Gavitt, Garg, 2017/2019, [BadNets](https://arxiv.org/abs/1708.06733) | Trainer không đáng tin; MNIST, biển báo Mỹ. | Huấn luyện mô hình phản ứng theo trigger. | Các cấu hình được khảo sát không đại diện mọi trigger; số liệu không chuyển trực tiếp sang GTSRB của nhóm. |
| Liu, Dolan-Gavitt, Garg, 2018, [Fine-Pruning](https://arxiv.org/abs/1805.12185) | Mô hình bị backdoor; nhận dạng khuôn mặt, tiếng nói và biển báo. | Kết hợp pruning với fine-tuning dùng dữ liệu sạch. | Cần clean data; đánh đổi CA và phụ thuộc attacker. |
| Wang và cộng sự, 2019, [Neural Cleanse](https://doi.org/10.1109/SP.2019.00031) | Kiểm tra mô hình nghi có backdoor; trong đó có GTSRB. | Tái tạo trigger, phát hiện bất thường và khảo sát phương pháp giảm thiểu. | Không đồng nhất với clean fine-tuning; kết quả phụ thuộc giả định về trigger và mô hình. |

Tham khảo chi tiết BibTeX trong [references.bib](../references.bib) và bảng [related-work.md](related-work.md). Cần review chéo trước khi coi đây là bản hoàn thiện.
