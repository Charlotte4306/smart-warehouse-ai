# So sánh ba tác tử và lựa chọn giải pháp cho Smart Warehouse

**Chọn Agent 2 (Value Iteration hữu hạn trên mô hình MDP) làm giải pháp nộp.** Ở xác suất trượt 0.2, cả ba tác tử đều giao hàng thành công 30/30 lượt trên bộ chuẩn. Agent 2 đạt cùng reward trung bình và số bước trung bình với Q-learning, đồng thời không cần huấn luyện lại. Trên 10 bản đồ bổ sung, Agent 2 đạt reward trung bình cao nhất ở cả hai mức trượt 0.2 và 0.4.

Nhóm ưu tiên tỷ lệ giao thành công trong 100 bước. Khi tỷ lệ này gần nhau, nhóm xét reward của môi trường, số bước và chi phí tính toán. Đây là tiêu chí lựa chọn của nhóm. A* và MDP giữ nguyên từ `b7272cd`. Các bảng thực nghiệm dùng Agent 3 cải tiến.

## 1. Ba phương pháp

| Tác tử | Cách chọn hành động | Điểm mạnh | Giới hạn |
|---|---|---|---|
| Agent 1 · A* (baseline) | Tìm đường ngắn nhất tới P rồi tới G bằng heuristic Manhattan. Lập lại đường khi vị trí thực tế lệch khỏi dự kiến. | Chuẩn bị nhanh, dễ giải thích. | Khi chọn đường, chưa xét xác suất trượt và chi phí va chạm. |
| Agent 2 · MDP | Dùng Value Iteration hữu hạn để tính hành động theo vị trí, trạng thái mang hàng và số bước còn lại. | Xét trực tiếp xác suất trượt, reward và thời hạn giao hàng. | Chi phí lập kế hoạch tăng theo số trạng thái và số bước. Cần mô hình chuyển động chính xác. |
| Agent 3 · Q-learning | Học bảng Q trong mô phỏng riêng rồi chọn hành động có giá trị Q lớn nhất tại trạng thái quan sát được. | Học từ trải nghiệm mô phỏng, tra bảng nhanh khi chạy. | Huấn luyện lại mỗi lượt. Bảng Q chưa phân biệt số bước còn lại. |

Agent 2 cộng 100 điểm khi giao thành công **chỉ trong phép tính lập kế hoạch**. Hàm mục tiêu nội bộ tương ứng với reward kỳ vọng cộng 100 lần xác suất giao thành công. Tất cả bảng kết quả dùng reward gốc của engine, không cộng khoản thưởng này.

Agent 3 huấn luyện 6.000 episode mỗi lần `reset()`, với hệ số chiết khấu 0.999, Exploring Starts, thưởng giao hàng nội bộ 100 và seed huấn luyện 42. Các lượt huấn luyện tách biệt với lượt đánh giá. Kết quả chưa phản ánh độ biến động giữa các seed huấn luyện khác nhau.

## 2. Đánh giá trên ba bản đồ gốc

Mỗi tác tử chạy trên `warehouse_a`, `warehouse_b` và `warehouse_c`, với seed 0–9 cho từng bản đồ, tối đa 100 bước mỗi lượt. Cả ba dùng cùng engine, reward và cấu hình. Mỗi mức trượt có 30 lượt cho mỗi tác tử.

### Kết quả chính thức với slip = 0.2

| Tác tử | Thành công | Reward TB | Bước TB | Bước TB khi thành công |
|---|---:|---:|---:|---:|
| A* | 30/30 (100%) | 11.163 | 18.37 | 18.37 |
| MDP | 30/30 (100%) | 11.317 | 18.33 | 18.33 |
| Q-learning | 30/30 (100%) | 11.317 | 18.33 | 18.33 |

Kết quả chạy lại khớp từng lượt với JSON trong repo. Hai cột số bước bằng nhau vì mọi lượt đều thành công. MDP và Q-learning hơn A* 0.154 điểm reward trung bình. Chênh lệch số bước chỉ là 0.04 bước theo các giá trị đã làm tròn.

### Ảnh hưởng của xác suất trượt

Cả ba tác tử đều đạt 30/30 ở mỗi mức trượt dưới đây. Mỗi ô ghi **reward trung bình / số bước trung bình**.

| Slip | A* | MDP | Q-learning |
|---:|---:|---:|---:|
| 0 | 12.550 / 14.00 | 12.550 / 14.00 | 12.550 / 14.00 |
| 0.2 | 11.163 / 18.37 | 11.317 / 18.33 | 11.317 / 18.33 |
| 0.4 | **8.057 / 28.43** | 7.950 / 29.17 | 7.503 / 30.30 |

Khi slip tăng từ 0.2 lên 0.4, MDP cần thêm 10.84 bước trung bình. A* dẫn đầu về reward và số bước ở slip 0.4 trên bộ seed này. Vì vậy, nhóm xét thêm các bản đồ khó và ảnh hưởng của việc lấy mẫu seed.

## 3. Đánh giá trên 10 bản đồ bổ sung

Mỗi hàng tổng hợp 10 bản đồ × 10 seed. Khi slip bằng 0, cả ba tác tử đều đạt 100/100, reward trung bình 10.160 và 46.60 bước trung bình. Khi có trượt, số bước trung bình của mọi lượt tính cả các lần hết hạn ở bước 100.

| Slip | Tác tử | Thành công | Reward TB | Bước TB | Bước TB khi thành công |
|---:|---|---:|---:|---:|---:|
| 0.2 | A* | 79/100 | 1.523 | 59.21 | 48.37 |
| 0.2 | MDP | **79/100** | **1.717** | 58.88 | 47.95 |
| 0.2 | Q-learning | 79/100 | 1.478 | **58.86** | 47.92 |
| 0.4 | A* | 62/100 | -7.972 | 70.62 | 52.61 |
| 0.4 | MDP | 62/100 | **-7.362** | **70.19** | 51.92 |
| 0.4 | Q-learning | 62/100 | -7.818 | 70.38 | 52.23 |

Cả ba tác tử giao thành công cùng số lượt ở mỗi mức trượt. MDP đạt reward cao nhất khi có trượt. Chi tiết thay đổi của Agent 3 nằm trong [tài liệu thuật toán](algorithm_agent3.md).

### Phân tích một trường hợp thất bại

Trên `10_near_timeout`, đường ngắn nhất qua P tới G dài 94 bước, chỉ dư 6 bước. Với A* ở seed 0 và slip 0.2, robot nhận hàng ở bước 74 rồi hết hạn ở bước 100. Robot đứng yên 27 lần nên chỉ di chuyển được 73 lần, thấp hơn mức tối thiểu 94. Trên cùng bản đồ ở slip 0.2, MDP cũng thất bại cả 10 lượt.

Một hướng cải thiện là thử chính sách ưu tiên tối đa xác suất giao đúng hạn rồi dùng reward để phân xử khi các hành động có cùng xác suất thành công. Cần đánh giá lại trên cùng bản đồ và seed để đo hiệu quả, đặc biệt khi thời hạn gần bằng độ dài đường ngắn nhất.

## 4. Phân tích bổ sung của bản gốc

**Dữ liệu lịch sử tại `b7272cd`.** Riêng mục 4 dùng Q-learning cũ (`agent3_original.py`), không dùng để suy ra thời gian hoặc kỳ vọng của bản cải tiến.

### Reward kỳ vọng theo phân phối trượt

Bảng này tính theo xác suất các kết quả chuyển động trong engine, tách biệt với trung bình thực nghiệm trên 10 seed. Với mỗi bản đồ, bắt đầu bằng xác suất 1 tại S. Ở mỗi bước, phân bổ xác suất theo `Warehouse.transition_outcomes`, cộng reward theo trọng số xác suất và ngừng lan truyền các nhánh đã giao hàng. Dừng sau 100 bước rồi lấy trung bình đều giữa các bản đồ.

Với A*, cần giữ cả phần đường còn lại trong trạng thái tính toán vì hai đường tới cùng một ô có thể dẫn tới hai kế hoạch khác nhau. Với Q-learning, giữ cố định chính sách đã học từ seed 42 cho từng bản đồ và mức trượt.

| Bộ bản đồ | Slip | A* | MDP | Q-learning |
|---|---:|---:|---:|---:|
| 3 bản đồ gốc | 0.2 | 11.032 | **11.117** | 11.101 |
| 3 bản đồ gốc | 0.4 | 7.919 | **8.132** | 8.065 |
| 10 bản đồ bổ sung | 0.2 | 2.405 | **2.587** | 1.889 |
| 10 bản đồ bổ sung | 0.4 | -7.782 | **-7.151** | -8.304 |

MDP có reward kỳ vọng cao nhất trong bốn cấu hình đã xét. Trên ba bản đồ gốc ở slip 0.4, thứ hạng khác với kết quả của 30 lượt thực nghiệm. Một bộ seed hữu hạn có thể gặp các chuỗi trượt thuận lợi hơn cho một chính sách.

### Chi phí chuẩn bị

Thời gian trung bình của một lần `reset()` trên ba bản đồ gốc ở slip 0.2, đo một lần mỗi bản đồ trên cùng máy trong phiên tính kỳ vọng.

| A* | MDP | Q-learning |
|---:|---:|---:|
| 0.073 ms | 40.81 ms | 750.75 ms |

A* chuẩn bị nhanh nhất. Q-learning mất khoảng 18 lần thời gian chuẩn bị của MDP trong lần đo này. Các số đo phụ thuộc máy và tải hệ thống, chưa bao gồm thời gian gọi `act()`.

## 5. Kết luận và phạm vi áp dụng

Nhóm chọn **Agent 2** vì môi trường đã cung cấp xác suất trượt, luật thưởng và thời hạn. Value Iteration hữu hạn sử dụng trực tiếp cả ba thông tin này, đạt reward trung bình cao nhất trên bộ bổ sung có trượt và tránh chi phí huấn luyện lại mỗi lượt. A* vẫn là lựa chọn phù hợp nếu cần giảm tối đa thời gian khởi tạo. Q-learning được giữ làm phương pháp đối chứng để đánh giá khả năng học từ mô phỏng.

Tệp `agent.py` mặc định dùng MDP. Cả ba chế độ đã được đối chiếu với mã riêng trên bộ gốc ở slip 0.2.

## 6. Nguồn dữ liệu và cách chạy lại

Chạy từ thư mục gốc bằng Python 3.9+. Kết quả thực nghiệm nằm trong `team/results/agent1/`, `team/results/agent2/` và `team/results/agent3/`. Các tệp `eval_slip00.json`, `eval_slip02.json`, `eval_slip04.json` chứa kết quả chuẩn. Tệp `custom_slip_comparison.json` chứa kết quả bổ sung. Tính trung bình trực tiếp từ từng lượt rồi làm tròn ở cuối.

Lệnh dưới đây chạy lại ba tác tử trên bộ chuẩn và lưu riêng kết quả của các bản đồ bổ sung. Phần tính kỳ vọng và đo thời gian ở mục 4 được thực hiện riêng trong phiên phân tích, chưa có script kèm theo trong repo.

```sh
for n in 1 2 3; do
  for slip in 0 0.2 0.4; do
    python3 evaluate.py --agent "team/agents/agent$n.py" --seeds 10 --slip "$slip"
  done
  python3 -m team.scripts.evaluate_custom --agent "team/agents/agent$n.py" \
    --map-dir team/maps --seeds 10 --slips 0 0.2 0.4 \
    --output "results/recheck/agent$n.json"
done
```
