# Agent 1 · A* và cập nhật kế hoạch trực tuyến (Baseline)

## Cách hoạt động

Agent 1 giải bài toán điều khiển robot trong kho bằng thuật toán tìm đường **A\*** kết hợp **cập nhật lại kế hoạch trực tuyến (online replanning)** khi robot bị trượt. Mã nguồn nằm trong `team/agents/agent1.py` và chỉ dùng thư viện chuẩn Python (`heapq`). Agent này đóng vai trò phiên bản cơ sở (**baseline**) để so sánh với MDP (Agent 2) và RL (Agent 3).

- **Chia hai chặng mục tiêu**: khi `carrying = False`, mục tiêu hiện tại là điểm nhận hàng `P`; khi `carrying = True`, mục tiêu chuyển sang điểm giao hàng `G`.
- **Hành động** gồm `UP`, `RIGHT`, `DOWN`, `LEFT`.
- **Bộ đệm kế hoạch** gồm `current_target`, `current_path` và chỉ số bước hiện tại `path_index`, kèm biến đếm số lần lập lại kế hoạch `replan_count`.
- **`reset(obs)`** đọc bản đồ, tọa độ `P`, `G`, vị trí xuất phát và gọi A\* lập đường đi ban đầu.
- **`act(obs)`** đối chiếu vị trí thực tế với ô dự kiến trên `current_path`. Nếu robot đi đúng kế hoạch, agent lấy bước tiếp theo ngay từ danh sách đã lưu. Nếu robot bị trượt lệch đường, va tường đứng tại chỗ hoặc vừa nhận hàng tại `P`, agent gọi lại A\* từ vị trí thực tế.

Agent không dùng mô hình xác suất trượt khi lập đường, không cần pha huấn luyện và không đọc seed đánh giá.

## Tìm đường A\* và cơ chế cập nhật khi trượt

Trên lưới 4 hướng có chi phí mỗi bước hợp lệ bằng `1`, A\* đánh giá từng ô `n = (row, col)` theo công thức:

```text
g(n) = số bước đã đi từ vị trí hiện tại đến ô n
h(n) = |row − target_row| + |col − target_col|   (khoảng cách Manhattan)
f(n) = g(n) + h(n)
```

Hàng đợi ưu tiên lấy ô có `f` nhỏ nhất. Khi bằng điểm, agent ưu tiên ô có `h` nhỏ hơn rồi dùng thứ tự thêm vào hàng đợi. Với mỗi ô, agent lưu chi phí tốt nhất và ô liền trước để dựng lại đường đi khi tới đích. Manhattan là cận dưới vì mỗi bước chỉ thay đổi một tọa độ một đơn vị. Khi không trượt, tổng độ dài hai đường ngắn nhất S → P và P → G cũng là số bước tối thiểu để giao hàng.

Ví dụ, nếu lệnh RIGHT làm robot trượt xuống ngõ cụt, vị trí quan sát khác ô tiếp theo trong kế hoạch. Agent tính lại đường từ ô thực tế. Nếu đích không tới được, agent trả một lệnh hợp lệ nhưng không bảo đảm hoàn thành.

## Kết quả trên ba bản đồ gốc

Mỗi hàng gồm ba bản đồ × 10 seed (0–9), tối đa 100 bước. Cả 30 lượt đều giao thành công nên số bước trung bình cũng là số bước trung bình khi thành công.

| Slip | Thành công | Reward TB | Bước TB |
|---|---:|---:|---:|
| 0 | 30/30 | 12.550 | 14.00 |
| 0.2 | 30/30 | 11.163 | 18.37 |
| 0.4 | 30/30 | 8.057 | 28.43 |

Khi slip tăng từ 0.2 lên 0.4, mỗi lượt cần thêm trung bình 10.06 bước. A* không cần huấn luyện và có thể dùng lại đường khi đi đúng kế hoạch. Đổi lại, thuật toán chưa tính chi phí kỳ vọng do trượt khi chọn giữa các đường ngắn bằng nhau. Trên bản đồ lớn, nhiều lần lập lại đường cũng làm tăng chi phí tìm kiếm. Với V ô đi được và tối đa bốn cạnh mỗi ô, một lần tìm kiếm dùng O(V log V) thời gian và O(V) bộ nhớ trong trường hợp xấu nhất.

## Kiểm thử và chạy lại

Bảy ca kiểm thử chéo bao gồm đối chiếu với BFS, xử lý đích không tới được, đổi mục tiêu và phục hồi sau khi trượt. Xem [biên bản](cross_reviews/review_agent1.md) và [kết quả trên các bản đồ bổ sung](../results/agent1/custom_slip_comparison.json).

```sh
python3 -B -m unittest team.tests.test_astar_by_member3 -v
python3 -B evaluate.py --agent team/agents/agent1.py --seeds 10 --slip 0.2
```
