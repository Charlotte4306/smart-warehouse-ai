# Agent 3: Q-learning

## Cách hoạt động

Agent dùng tabular Q-learning độc lập, không kết hợp A* hay thuật toán giải MDP. Toàn bộ code cần thiết nằm trong `team/agents/agent3.py`, chỉ dùng thư viện chuẩn Python.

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

Agent xen kẽ 3.000 lượt bắt đầu từ trạng thái ban đầu với 3.000 lượt bắt đầu từ trạng thái ngẫu nhiên (Exploring Starts). Loại hai trạng thái không phù hợp là đứng tại P mà chưa nhận hàng và đứng tại G khi đã mang hàng. Cách này giúp robot học được quãng đường gần đích ngay cả khi khó đến đó từ S. Khi đánh giá, robot luôn xuất phát theo engine.

Agent dùng hệ số chiết khấu 0.999 để giữ ảnh hưởng của reward ở xa. Khi giao thành công, giá trị mục tiêu bằng đúng reward của bước cuối. Agent dùng epsilon-greedy: xác suất epsilon chọn hành động bất kỳ; còn lại chọn Q cao nhất, phá hòa ngẫu nhiên.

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
| Learning rate theo số lần thăm | `0.30 / (1 + visits / 1000)` |
| Discount gamma | 0,999 |
| Epsilon | Giảm theo cấp số nhân từ 1,0 đến 0,05 |
| Seed huấn luyện | 42, độc lập seed đánh giá |

Hết giới hạn bước huấn luyện thì kết thúc rollout; cập nhật ở bước đó vẫn bootstrap nếu chưa giao hàng. Agent đang học chính sách chiết khấu không phụ thuộc thời gian, không coi cắt rollout là giao hàng.

Bộ chạy tạo agent mới mỗi episode, nên Q được học lại mỗi lần reset. Không lưu model ra file, không chia sẻ bảng Q giữa các lượt đánh giá. `training_stats` ghi số episode, bước mô phỏng, số lượt huấn luyện giao hàng thành công, epsilon cuối, seed và thời gian huấn luyện. Thời gian này không gồm phần tạo cache trước huấn luyện.


## Kết quả và giới hạn

Mỗi mức trượt dùng seed môi trường 0–9 trên mỗi bản đồ, tối đa 100 bước. Các lượt thành công trong quá trình học gồm cả điểm xuất phát ngẫu nhiên nên không dùng để tính tỷ lệ giao từ S.

| Bộ bản đồ | Slip | Thành công | Reward TB | Bước TB | Bước TB khi thành công |
|---|---:|---:|---:|---:|---:|
| Gốc | 0 | 30/30 | 12.550 | 14.00 | 14.00 |
| Gốc | 0.2 | 30/30 | 11.317 | 18.33 | 18.33 |
| Gốc | 0.4 | 30/30 | 7.837 | 29.63 | 29.63 |
| Bổ sung | 0 | 100/100 | 10.160 | 46.60 | 46.60 |
| Bổ sung | 0.2 | 79/100 | 1.623 | 59.01 | 48.11 |
| Bổ sung | 0.4 | 60/100 | -8.210 | 71.39 | 52.32 |

So với Q-learning gốc ở slip 0.2, phiên bản mới giao thêm một lượt trên `09_extreme_maze` (seed 9, bước 97). Ở slip 0.4 trên bộ gốc, reward giảm từ 7.923 xuống 7.837 và số bước tăng từ 29.10 lên 29.63. Trên bộ bổ sung ở slip 0.4, hai lượt ở `07_deep_detours` (seed 4 và 9) chuyển từ giao thành công sang hết hạn. Chính sách chưa xét số bước còn lại. Kết quả trên một bộ seed chưa cho thấy ưu thế trên mọi bản đồ.

Xem [bảng so sánh](../results/agent3/comparison.csv), [mã gốc](../agents/agent3_original.py) và [thông số huấn luyện](../results/agent3/training_metadata.json). Trong `agent.py`, đặt `ALGORITHM = "QLEARNING"` để thử bản tích hợp. Mặc định vẫn là MDP.

## Chạy lại từ thư mục gốc

```sh
python3 -m unittest team.tests.test_agent3 team.tests.test_pi_by_member2 -v
python3 evaluate.py --agent team/agents/agent3.py --seeds 10 --slip 0.2
python3 -m team.scripts.evaluate_custom --agent team/agents/agent3.py --slips 0 0.2 0.4 --seeds 10 --output team/results/agent3/custom_slip_comparison.json
```
