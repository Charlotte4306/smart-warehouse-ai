# Agent 3: Q-learning

## Cách hoạt động

Agent dùng tabular Q-learning độc lập, không kết hợp A* hay thuật toán giải MDP. Toàn bộ code cần thiết nằm trong `team/agents/agent3.py`, chỉ dùng thư viện chuẩn Python. Có thể chuyển nguyên nội dung file sang `agent.py` khi nhóm chọn bản nộp này.

- Trạng thái: `(row, column, carrying)`; mỗi ô đi được có hai trạng thái mang hàng.
- Hành động: `UP`, `RIGHT`, `DOWN`, `LEFT`.
- Bảng Q: dictionary ánh xạ trạng thái sang bốn giá trị, khởi tạo bằng 0.
- `reset(obs)`: đọc bản đồ, slip và reward; tạo mô phỏng riêng, khởi tạo lại Q và huấn luyện.
- `act(obs)`: đọc vị trí và carrying thực tế, trả hành động có Q cao nhất. Không khám phá và không cập nhật Q trong episode đánh giá.

Agent không import engine, đọc seed đánh giá hay trạng thái bộ sinh ngẫu nhiên của môi trường. Mô phỏng huấn luyện được dựng từ thông tin quan sát và luật bài đã công bố. Đây là Q-learning từ trải nghiệm mô phỏng, không dùng quy hoạch Bellman để giải bảng Q trực tiếp.

## Luật mô phỏng

`_move(state, direction)` xử lý hướng thực tế: va tường hoặc biên thì đứng yên; tự nhận hàng tại P; giao hàng tại G khi đang mang hàng. Reward lấy từ observation: chi phí bước, va chạm, nhận hàng, giao hàng và shaping Manhattan. Không tính shaping trong bước nhận hàng. Trạng thái giao hàng là terminal, không phát sinh reward tương lai.

`_sample_transition()` chọn hướng bằng RNG huấn luyện riêng: đúng hướng với xác suất `1-p`, lệch mỗi hướng vuông góc với xác suất `p/2`. Cache bước di chuyển chỉ tăng tốc mô phỏng, không chứa đường đi hay lời giải viết sẵn.

## Huấn luyện

Mỗi episode huấn luyện bắt đầu ở vị trí và trạng thái mang hàng ban đầu. Agent dùng epsilon-greedy: xác suất epsilon chọn hành động bất kỳ; còn lại chọn Q cao nhất, phá hòa ngẫu nhiên.

```text
Nếu giao hàng:
    target = reward
Ngược lại:
    target = reward + gamma * max(Q[next_state])

Q[state, action] += alpha * (target - Q[state, action])
```

| Tham số | Giá trị |
|---|---:|
| Episode huấn luyện mỗi lần reset | 6.000 |
| Giới hạn bước mỗi rollout | `obs['steps_remaining']`, mặc định 100 |
| Learning rate theo số lần thăm | `0.15 / (1 + visits / 1000)` |
| Discount gamma | 0,99 |
| Epsilon | Giảm theo cấp số nhân từ 1,0 đến 0,05 |
| Seed huấn luyện | 42, độc lập seed đánh giá |

Hết giới hạn bước huấn luyện thì kết thúc rollout; cập nhật ở bước đó vẫn bootstrap nếu chưa giao hàng. Agent đang học chính sách chiết khấu không phụ thuộc thời gian, không coi cắt rollout là giao hàng.

Bộ chạy tạo agent mới mỗi episode, nên Q được học lại mỗi lần reset. Không lưu model ra file, không chia sẻ bảng Q giữa các lượt đánh giá. `training_stats` ghi số episode, bước mô phỏng, số lượt huấn luyện giao hàng thành công, epsilon cuối, seed và thời gian huấn luyện. Thời gian này không gồm phần tạo cache trước huấn luyện.

## Kết quả kiểm tra ban đầu

Ba bản đồ gốc, seed đánh giá 0–9, tối đa 100 bước. Mỗi mức slip gồm 30 episode đánh giá, tách biệt các episode huấn luyện.

| Slip | Thành công | Mean reward | Mean steps | Mean steps successful |
|---|---|---:|---:|---:|
| 0 | 30/30 | 12,550 | 14,00 | 14,00 |
| 0,2 | 30/30 | 11,317 | 18,33 | 18,33 |
| 0,4 | 30/30 | 7,923 | 29,10 | 29,10 |

Kết quả nằm trong `team/results/agent3/eval_slip00.json`, `eval_slip02.json`, `eval_slip04.json`. `training_metadata.json` ghi tham số, phiên bản Python, hash agent và phép đo huấn luyện riêng. Trên máy kiểm tra, mỗi lần huấn luyện khoảng 0,19–0,37 giây với các cấu hình này; thời gian phụ thuộc máy. Đây không phải thời gian thu trực tiếp bởi evaluate.py.

Smoke test trên một bản đồ chữ nhật bổ sung, seed đánh giá 123, slip 0,2: giao hàng sau 22 bước. Đây chỉ là kiểm tra bổ sung, không chứng minh hiệu quả trên mọi bản đồ.

## Kiểm thử và cách chạy

Từ thư mục `smart_warehouse_ai`:

```powershell
python -m unittest team.tests.test_agent3 -v
python evaluate.py --agent team/agents/agent3.py --seeds 10 --slip 0.2 --output team/results/agent3/eval_slip02.json
python web/server.py --agent team/agents/agent3.py
```

`team/tests/test_agent3.py` có 7 test: đối chiếu di chuyển và reward với engine trên mọi trạng thái/hành động của bản đồ gốc; phân phối slip; cập nhật Q terminal và nonterminal; tái lập và độc lập RNG; đọc vị trí thực tế trên bản đồ chữ nhật; nạp qua bộ chạy và giao hàng không trượt. Cả 7 test gốc cũng pass.

Đây là test của phần triển khai, không thay thế kiểm thử chéo của người 2. Chưa điền biên bản peer review thay thành viên khác.

## Giới hạn

- Trạng thái chưa có số bước còn lại. Không khẳng định tối ưu cho thời hạn 100 bước hoặc tối đa success rate.
- 100% chỉ áp dụng các cấu hình và seed đã thử; chưa đánh giá ổn định qua nhiều seed huấn luyện.
- Bản đồ lớn, đường khó hoặc ngân sách học thấp có thể học chưa đủ. Không có thuật toán tìm đường dự phòng che lấp thất bại của Q-learning.
- Các tham số chưa được chứng minh tối ưu. Tiếp theo nên so sánh ngân sách và seed huấn luyện khác nhau, giữ nguyên bộ điều kiện đánh giá. Khi thay code/tham số, cần chạy lại và cập nhật kết quả.
