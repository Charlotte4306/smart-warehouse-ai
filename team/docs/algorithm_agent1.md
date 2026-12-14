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
