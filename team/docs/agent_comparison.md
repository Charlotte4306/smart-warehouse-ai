# So sánh ba tác tử và lựa chọn giải pháp cho Smart Warehouse

**Chọn Agent 2 (Value Iteration hữu hạn trên mô hình MDP) làm giải pháp nộp.** Ở xác suất trượt 0.2, cả ba tác tử đều giao hàng thành công 30/30 lượt trên bộ chuẩn. Agent 2 đạt cùng reward trung bình và số bước trung bình với Q-learning, đồng thời không cần huấn luyện lại. Trên 10 bản đồ bổ sung, Agent 2 đạt reward trung bình cao nhất ở cả hai mức trượt 0.2 và 0.4.

Nhóm ưu tiên tỷ lệ giao thành công trong 100 bước. Khi tỷ lệ này gần nhau, nhóm xét reward của môi trường, số bước và chi phí tính toán. Đây là tiêu chí lựa chọn của nhóm. Các bảng thực nghiệm dùng Agent 3 cải tiến.

## 1. Ba phương pháp

| Tác tử | Cách chọn hành động | Điểm mạnh | Giới hạn |
|---|---|---|---|
| Agent 1 · A* (baseline) | Tìm đường ngắn nhất tới P rồi tới G bằng heuristic Manhattan. Lập lại đường khi vị trí thực tế lệch khỏi dự kiến. | Chuẩn bị nhanh, dễ giải thích. | Khi chọn đường, chưa xét xác suất trượt và chi phí va chạm. |
| Agent 2 · MDP | Dùng Value Iteration hữu hạn để tính hành động theo vị trí, trạng thái mang hàng và số bước còn lại. | Xét trực tiếp xác suất trượt, reward và thời hạn giao hàng. | Chi phí lập kế hoạch tăng theo số trạng thái và số bước. Cần mô hình chuyển động chính xác. |
| Agent 3 · Q-learning | Học bảng Q trong mô phỏng riêng rồi chọn hành động có giá trị Q lớn nhất tại trạng thái quan sát được. | Học từ trải nghiệm mô phỏng, tra bảng nhanh khi chạy. | Huấn luyện lại mỗi lượt. Bảng Q chưa phân biệt số bước còn lại. |

MDP lập kế hoạch và Q-learning huấn luyện bằng đúng reward của môi trường. Mỗi lượt đánh giá đều bắt đầu ở S.

Agent 3 huấn luyện 6.000 episode mỗi lần `reset()`, với hệ số chiết khấu 0.999, Exploring Starts và seed huấn luyện 42. Các lượt huấn luyện tách biệt với lượt đánh giá. Kết quả chưa phản ánh độ biến động giữa các seed huấn luyện khác nhau.

## 2. Đánh giá trên ba bản đồ gốc

Mỗi tác tử chạy trên `warehouse_a`, `warehouse_b` và `warehouse_c`, với seed 0–9 cho từng bản đồ, tối đa 100 bước mỗi lượt. Cả ba dùng cùng engine, reward và cấu hình. Mỗi mức trượt có 30 lượt cho mỗi tác tử.

### Kết quả chính thức với slip = 0.2

| Tác tử | Thành công | Reward TB | Bước TB | Bước TB khi thành công |
|---|---:|---:|---:|---:|
| A* | 30/30 (100%) | 11.163 | 18.37 | 18.37 |
| MDP | 30/30 (100%) | 11.317 | 18.33 | 18.33 |
| Q-learning | 30/30 (100%) | 11.317 | 18.33 | 18.33 |

Hai cột số bước bằng nhau vì mọi lượt đều thành công. MDP và Q-learning hơn A* 0.154 điểm reward trung bình. Chênh lệch số bước chỉ là 0.04 bước theo các giá trị đã làm tròn.

### Ảnh hưởng của xác suất trượt

Cả ba tác tử đều đạt 30/30 ở mỗi mức trượt dưới đây. Mỗi ô ghi **reward trung bình / số bước trung bình**.

| Slip | A* | MDP | Q-learning |
|---:|---:|---:|---:|
| 0 | 12.550 / 14.00 | 12.550 / 14.00 | 12.550 / 14.00 |
| 0.2 | 11.163 / 18.37 | 11.317 / 18.33 | 11.317 / 18.33 |
| 0.4 | **8.057 / 28.43** | 7.950 / 29.17 | 7.837 / 29.63 |

Khi slip tăng từ 0.2 lên 0.4, MDP cần thêm 10.84 bước trung bình. A* dẫn đầu về reward và số bước ở slip 0.4 trên bộ seed này. Vì vậy, nhóm xét thêm các bản đồ khó và ảnh hưởng của việc lấy mẫu seed.

![Ba bản đồ gốc](../figures/official.svg)

## 3. Đánh giá trên 10 bản đồ bổ sung

Mỗi hàng tổng hợp 10 bản đồ × 10 seed. Khi slip bằng 0, cả ba tác tử đều đạt 100/100, reward trung bình 10.160 và 46.60 bước trung bình. Khi có trượt, số bước trung bình của mọi lượt tính cả các lần hết hạn ở bước 100.

| Slip | Tác tử | Thành công | Reward TB | Bước TB | Bước TB khi thành công |
|---:|---|---:|---:|---:|---:|
| 0.2 | A* | 79/100 | 1.523 | 59.21 | 48.37 |
| 0.2 | MDP | 79/100 | **1.699** | **58.95** | 48.04 |
| 0.2 | Q-learning | 79/100 | 1.623 | 59.01 | 48.11 |
| 0.4 | A* | 62/100 | -7.972 | 70.62 | 52.61 |
| 0.4 | MDP | 62/100 | **-7.327** | **70.31** | 52.11 |
| 0.4 | Q-learning | 60/100 | -8.210 | 71.39 | 52.32 |

Ở slip 0.2, cả ba cùng giao thành công 79 lượt. Ở slip 0.4, A* và MDP giao nhiều hơn Q-learning hai lượt. MDP đạt reward cao nhất khi có trượt. Chi tiết thay đổi của Agent 3 nằm trong [tài liệu thuật toán](algorithm_agent3.md).

![Mười bản đồ bổ sung](../figures/custom.svg)

### Phân tích một trường hợp thất bại

Trên `10_near_timeout`, đường ngắn nhất qua P tới G dài 94 bước, chỉ dư 6 bước. Với A* ở seed 0 và slip 0.2, robot nhận hàng ở bước 74 rồi hết hạn ở bước 100. Robot đứng yên 27 lần nên chỉ di chuyển được 73 lần, thấp hơn mức tối thiểu 94. Trên cùng bản đồ ở slip 0.2, MDP cũng thất bại cả 10 lượt.

Một hướng cải thiện là thử chính sách ưu tiên tối đa xác suất giao đúng hạn rồi dùng reward để phân xử khi các hành động có cùng xác suất thành công. Cần đánh giá lại trên cùng bản đồ và seed để đo hiệu quả, đặc biệt khi thời hạn gần bằng độ dài đường ngắn nhất.

## 4. Đối chiếu Q-learning gốc và cải tiến

Trên 10 bản đồ bổ sung ở slip 0.2, bản cải tiến tăng từ 78 lên 79 lượt thành công và reward trung bình tăng từ 1.066 lên 1.623. Lượt khác biệt ở `09_extreme_maze` với seed 9 kết thúc thành công tại bước 97.

Ở slip 0.4, reward trung bình tăng từ −8.336 lên −8.210 nhưng số lượt thành công giảm từ 62 xuống 60. Tại `07_deep_detours`, bản gốc giao ở bước 98 và 93 với seed 4 và 9, còn bản cải tiến hết hạn cả hai lượt. [Bảng đối chiếu từng bản đồ](../results/agent3/comparison.csv) cho thấy cần xem cả hai chỉ số khi đánh giá thay đổi.

## 5. Kết luận và phạm vi áp dụng

Nhóm chọn **Agent 2** vì môi trường đã cung cấp xác suất trượt, luật thưởng và thời hạn. Value Iteration hữu hạn sử dụng trực tiếp cả ba thông tin này, đạt reward trung bình cao nhất trên bộ bổ sung có trượt và tránh chi phí huấn luyện lại mỗi lượt. A* vẫn là lựa chọn phù hợp nếu cần giảm tối đa thời gian khởi tạo. Q-learning được giữ làm phương pháp đối chứng để đánh giá khả năng học từ mô phỏng.

Tệp `agent.py` mặc định dùng MDP. Bộ kiểm thử tích hợp đối chiếu từng chế độ với tác tử riêng trên hai bản đồ nhỏ. Các bảng thực nghiệm dùng ba file trong `team/agents/`.

## 6. Nguồn dữ liệu và cách chạy lại

Xem [bảng tổng hợp](../results/summary.csv) và [cấu hình thực nghiệm](experiment_plan.md). Các tệp `eval_slip00.json`, `eval_slip02.json`, `eval_slip04.json` và `custom_slip_comparison.json` trong từng thư mục tác tử lưu kết quả theo lượt. Chạy từ thư mục gốc dự án.

```sh
python3 -B -m team.scripts.compare_agents --workers 5
python3 -B -m team.scripts.plot_results
```
