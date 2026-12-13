# Agent 2 · MDP và Value Iteration hữu hạn

## Cách hoạt động

Agent 2 mô hình hóa bài toán điều khiển robot trong kho bằng **Markov Decision Process (MDP)** và giải bằng **Value Iteration hữu hạn**. Mã nguồn nằm trong `team/agents/agent2.py` và dùng thư viện chuẩn Python. Nếu nhóm chọn MDP làm bản nộp, có thể chép nguyên nội dung file này sang `agent.py`.

- **Trạng thái** `(row, col, carrying)` gồm hàng, cột và cờ cho biết robot có đang mang hàng hay không. Mỗi ô đi được có hai trạng thái tương ứng với hai giá trị của `carrying`.
- **Hành động** gồm `UP`, `RIGHT`, `DOWN`, `LEFT`.
- **Bảng chính sách** `policy[h][s]` lưu hành động có điểm kỳ vọng cao nhất khi robot ở trạng thái `s` và còn `h` bước.
- **`reset(obs)`** đọc bản đồ, vị trí `P` và `G`, xác suất trượt, luật thưởng và số bước còn lại. Sau đó, agent dựng mô hình chuyển trạng thái và tính bảng chính sách.
- **`act(obs)`** lấy vị trí thật, cờ mang hàng và số bước còn lại để tra bảng. Nếu robot bị trượt, lần gọi tiếp theo dùng vị trí thực tế sau khi trượt.

Agent tính chính sách trực tiếp từ luật di chuyển và reward trong quan sát. Quá trình này không cần huấn luyện hay đọc seed đánh giá.

## Luật chuyển trạng thái và reward

Khi xác suất trượt là `p`, robot đi đúng hướng được lệnh với xác suất `1 − p` và lệch sang mỗi hướng vuông góc với xác suất `p/2`. Ví dụ, với `p = 0.2`, lệnh `DOWN` có 80% đi xuống, 10% lệch trái và 10% lệch phải.

Nếu hướng thực tế đụng tường hoặc biên, robot giữ nguyên vị trí và nhận phạt va chạm. Khi vào `P` lúc chưa mang hàng, robot nhận hàng và `carrying` chuyển thành `True`. Khi vào `G` lúc đang mang hàng, robot giao thành công và lượt chạy kết thúc.

Reward gồm chi phí mỗi bước, phạt va chạm, thưởng lấy hàng, thưởng giao hàng và điểm theo thay đổi khoảng cách Manhattan đến mục tiêu. Agent dùng `P` làm mục tiêu trước khi lấy hàng và `G` sau khi lấy hàng. Bước vừa nhận hàng bỏ qua điểm Manhattan vì mục tiêu thay đổi trong chính bước đó.

## Giải MDP bằng Value Iteration

Agent tính từ trường hợp còn ít bước đến còn nhiều bước. Khi còn `0` bước, giá trị tiếp tục bằng `0`. Với mỗi số bước còn lại `h`, agent chấm cả bốn hành động ở từng trạng thái theo công thức:

```text
Điểm của một kết quả = reward ngay
                      + bonus 100 nếu giao thành công
                      + V[h − 1][trạng thái mới] nếu chưa giao

Điểm của một hành động = tổng (xác suất × điểm của từng kết quả)

V[h][trạng thái] = điểm cao nhất trong bốn hành động
policy[h][trạng thái] = hành động có điểm cao nhất
```

Ví dụ, khi còn `2` bước, agent tính điểm nhận ngay ở bước đầu rồi cộng giá trị đã tính cho trường hợp còn `1` bước. Nếu một kết quả đã giao hàng, nhánh đó kết thúc và không cộng điểm tương lai. Bonus `100` chỉ dùng trong phép tính chọn hành động. Reward trong kết quả đánh giá vẫn do engine tính.

| Tham số | Giá trị |
|---|---|
| Thuật toán giải | Value Iteration hữu hạn |
| Giới hạn lập kế hoạch | `obs['steps_remaining']` |
| Bonus giao hàng trong phép tính | `100` |
| Tiêu chí chọn lệnh | Tổng điểm kỳ vọng cao nhất |
| Xử lý khi bằng điểm | Giữ hành động được xét trước theo thứ tự `UP`, `RIGHT`, `DOWN`, `LEFT` |

Ví dụ trên `warehouse_a`, robot đang mang hàng ở `(6,6)`, đích là `(7,6)`, slip là `0.2` và chỉ còn một bước. Lệnh `DOWN` giao hàng với xác suất `0.8`. Hai nhánh trượt đi xa đích, mỗi nhánh có xác suất `0.1`.

```text
Điểm DOWN  = 0.8 × 110.05 + 0.2 × (−0.25) = 87.99
Điểm RIGHT = 0.1 × 110.05 + 0.9 × (−0.25) = 10.78
```

`110.05` gồm reward thực tế `10.05` và bonus lập kế hoạch `100`. Agent chấm cả bốn lệnh và chọn `DOWN` trong trường hợp này.

## Kết quả kiểm tra ban đầu

Bộ thử gồm ba bản đồ gốc `warehouse_a`, `warehouse_b`, `warehouse_c`, seed `0–9` và giới hạn `100` bước. Mỗi mức slip có `30` lượt đánh giá.

| Slip | Thành công | Mean reward | Mean steps | Mean steps successful |
|---|---:|---:|---:|---:|
| 0 | 30/30 | 12,550 | 14,00 | 14,00 |
| 0,2 | 30/30 | 11,317 | 18,33 | 18,33 |
| 0,4 | 30/30 | 7,950 | 29,17 | 29,17 |

Khi slip tăng từ `0,2` lên `0,4`, agent vẫn giao thành công `30/30` lượt trong bộ thử, nhưng số bước trung bình tăng từ `18,33` lên `29,17`. Điều này cho thấy robot cần nhiều bước hơn để phục hồi sau các lần trượt.

Trong phép thử bổ sung ở slip `0,8`, agent giao thành công `29/30` lượt. Lượt thất bại là `warehouse_a`, seed `1`. Robot nhận hàng ở bước `46` và hết hạn ở bước `100` khi vẫn đang mang hàng.

Kết quả của 10 bản đồ tự tạo được chạy riêng và lưu trong `team/results/agent2/custom_slip_comparison.json` sau khi thực hiện lệnh bên dưới.

## Kiểm thử và cách chạy

Chạy từ thư mục gốc có `evaluate.py`.

### Kiểm thử Agent 2

```powershell
py -3.9 -m unittest team.tests.test_vi_by_member1 -v
```

Ba bài kiểm thử kiểm tra tính nhất quán của mô hình với engine, giao hàng đúng bước cuối và chọn hướng khi slip bằng `1`.

### Đánh giá trên ba bản đồ gốc

```powershell
py -3.9 evaluate.py --agent team/agents/agent2.py --seeds 10 --slip 0 --output team/results/agent2/eval_slip00.json
py -3.9 evaluate.py --agent team/agents/agent2.py --seeds 10 --slip 0.2 --output team/results/agent2/eval_slip02.json
py -3.9 evaluate.py --agent team/agents/agent2.py --seeds 10 --slip 0.4 --output team/results/agent2/eval_slip04.json
```

### Đánh giá trên các bản đồ tự tạo

```powershell
py -3.9 -m team.scripts.evaluate_custom --agent team/agents/agent2.py --map-dir team/maps --slips 0 0.2 0.4 --seeds 10 --output team/results/agent2/custom_slip_comparison.json
```

Với 10 bản đồ, 3 mức slip và 10 seed trên mỗi bản đồ, lệnh này chạy tổng cộng 300 lượt.

### Chạy riêng Agent 2 trên web

```powershell
py -3.9 web/server.py --agent team/agents/agent2.py
```

Mở `http://127.0.0.1:8765` để xem replay trên các bản đồ gốc.

## Giới hạn

- Thời gian chuẩn bị tăng theo số trạng thái và số bước tối đa vì agent tính chính sách cho từng trạng thái ở mỗi mức thời gian. Khi robot đang chạy, mỗi lần chọn lệnh chỉ cần tra bảng.
- Kết quả lập kế hoạch phụ thuộc vào độ chính xác của xác suất trượt và luật thưởng trong mô hình.
- Bonus `100` là một lựa chọn thiết kế. Hàm mục tiêu tối ưu tổng reward kỳ vọng có cộng bonus giao hàng, nên có thể đánh đổi giữa reward và xác suất giao.
- Kết quả `30/30` áp dụng cho các bản đồ, seed và mức slip đã thử. Bản đồ dài hơn, giới hạn bước thấp hơn hoặc slip cao hơn có thể dẫn đến timeout.