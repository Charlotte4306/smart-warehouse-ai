# Biên bản kiểm thử chéo Agent 2 · MDP và Value Iteration hữu hạn

## 1. Thông tin kiểm thử

| Mục | Nội dung |
|---|---|
| Người kiểm thử chéo | Member 1 · [Họ tên: Tôn Anh Thư, MSSV: 24023071] |
| Phiên bản kiểm tra | `team/agents/agent2.py` (SHA-256: `a40fd19afe8dce39bc379d6bdb18b65179701a09559677cfc04e6565fc1efbac`) |
| File kiểm thử chéo | `team/tests/test_vi_by_member1.py` |

## 2. Mục tiêu và phạm vi

Kiểm tra mô hình MDP và hành vi thực tế của Agent 2 (Value Iteration hữu hạn) khi chạy qua bộ mô phỏng của dự án. Các ca kiểm thử tập trung vào tính nhất quán giữa mô hình nội bộ với engine, quyết định giao hàng ở bước cuối, khả năng xử lý xác suất trượt cực hạn (`slip = 1`), tính bất biến của bảng chính sách trong lúc đánh giá, khả năng tái lập với cùng seed, thứ tự lấy và giao hàng, và khả năng hoàn thành trên bản đồ tự tạo cũng như bản đồ sát thời hạn.

Kiểm thử dùng mã Agent 2 và engine trong bộ mã nguồn của nhóm. Các cấu hình slip, seed và giới hạn bước được thiết lập qua giao diện của bộ mô phỏng.

## 3. Các ca kiểm thử chéo

| Mã | Trường hợp | Kết quả mong đợi | Kết quả chạy tự động |
|---|---|---|---|
| CR02-01 | Đối chiếu tập trạng thái `indices` và quyết định bước cuối trên `warehouse_a` (`slip = 0.2`, `max_steps = 1`) với engine | Tập trạng thái khớp `env.all_states()`; hành động chọn tại mọi trạng thái không kết thúc khớp điểm kỳ vọng tính từ `env.transition_outcomes()` | Đạt |
| CR02-02 | Đặt robot đang mang hàng tại `(6, 6)` cạnh đích `G = (7, 6)` trên `warehouse_a` khi còn 1 bước (`slip = 0` và `0.2`) | Agent chọn `DOWN` để giao hàng trong cả hai mức trượt | Đạt |
| CR02-03 | Đặt robot đang mang hàng tại `(6, 6)` trên `warehouse_a` khi còn 1 bước với `slip = 1.0` | Agent chọn hướng vuông góc (`RIGHT` hoặc `LEFT`) để tận dụng xác suất trượt vào đích `G` | Đạt |
| CR02-04 | Dùng `act()` trong một lượt đánh giá trên bản đồ chữ nhật có trượt | Mọi lệnh đều hợp lệ, robot giao được hàng, đồng thời `indices` và bảng `policy` giữ nguyên trong suốt lượt đánh giá | Đạt |
| CR02-05 | Gọi `reset()` trên bản đồ chữ nhật rồi gọi lại trên bản đồ một cột `['S', 'P', 'G']` | Sau lần reset thứ hai, các khóa của `indices` khớp hoàn toàn với tập trạng thái của bản đồ mới | Đạt |
| CR02-06 | Chạy hai lần qua `core.runner.run_episode` trên từng bản đồ gốc với cùng seed `0` và `slip = 0.2` | Hai lần chạy trên cùng bản đồ đều giao thành công và cho kết quả, replay giống hệt nhau | Đạt |
| CR02-07 | Chạy trên hành lang `SGP` với `slip = 0` | Robot đi qua `G` khi chưa có hàng, tới `P` lấy hàng rồi quay về `G` và giao ở bước 3 | Đạt |
| CR02-08 | Chạy trên bản đồ vật cản 5×5 tự tạo với `slip = 0` | Robot nhận hàng tại `P` và giao hàng tại `G` trong giới hạn 100 bước | Đạt |
| CR02-09 | Chạy `10_near_timeout` với seed `0` và `slip = 0` | Robot giao thành công trong giới hạn 100 bước | Đạt, giao sau 94 bước |

Bộ kiểm thử chéo chạy qua **9/9 ca** bằng lệnh ở Mục 6.

## 4. Kết quả đánh giá bổ sung

### Ba bản đồ gốc

Chạy lại Agent 2 trên `warehouse_a`, `warehouse_b` và `warehouse_c` với slip `0.2`, seed `0–9` trên mỗi bản đồ và giới hạn 100 bước.

| Chỉ số | Kết quả |
|---|---:|
| Số lượt giao thành công | 30/30 |
| Reward trung bình | 11,317 |
| Số bước trung bình | 18,33 |
| Số bước trung bình của các lượt thành công | 18,33 |

Chi tiết trung bình theo từng bản đồ (`10` seeds/bản đồ): `warehouse_a` đạt reward `11,680` (`17,20` bước), `warehouse_b` đạt `11,020` (`20,30` bước) và `warehouse_c` đạt `11,250` (`17,50` bước).

- **Kết quả có sẵn của Agent 2** nằm tại `team/results/agent2/eval_slip02.json`.
- **Kết quả chạy lại của Member 1** được lưu tại `team/results/agent2/member1_eval_slip02.json` sau khi chạy lệnh đánh giá ở Mục 6, khớp hoàn toàn với số liệu do Member 2 báo cáo.

### Bản đồ sát thời hạn `10_near_timeout`

Chạy lại cùng seed `0` ở ba mức slip (lưu tại `team/results/agent2/member1_near_timeout.json`).

| Slip | Kết quả | Tổng số bước | Bước nhận hàng | Số bước đứng yên | Tổng reward |
|---|---|---:|---:|---:|---:|
| 0 | Giao thành công | 94 | 52 | 0 | 6,95 |
| 0,2 | Hết hạn khi đang mang hàng | 100 | 74 | 27 | −18,80 |
| 0,4 | Hết hạn khi chưa nhận hàng | 100 | Chưa nhận | 40 | −27,90 |

Đường ngắn nhất từ `S` qua `P` đến `G` cần **94 bước di chuyển** (`52` bước tới `P` và `42` bước về `G`).
- Ở lượt `slip = 0.2`, robot đứng yên `27` lần (va tường khi trượt), chỉ còn `73` bước di chuyển thực tế trong ngân sách `100` bước — thấp hơn mức tối thiểu `94` bước nên dừng tại `(6, 9)` khi đang mang hàng.
- Ở lượt `slip = 0.4`, robot đứng yên `40` lần và hết hạn tại `(11, 5)` khi chưa nhận được hàng. Đáng chú ý là từ bước `39` đến bước `89`, sau khi số bước còn lại không đủ để hoàn thành quãng đường tối thiểu tới `P` và quay về `G`, thuật toán Value Iteration hữu hạn chủ động dao động quanh góc `(9, 1)`–`(9, 2)`–`(10, 1)` (nơi xác suất va tường thấp hơn hành lang hẹp 1 ô) nhằm giảm thiểu phạt va chạm thay vì đi tiếp vào hành lang khi mục tiêu giao hàng đã không còn khả thi.

## 5. Phát hiện và kết luận

- **Giao diện và tính đúng đắn của mô hình.** Agent 2 tuân thủ đúng giao diện `Agent()`, `reset(obs)`, `act(obs)`, dùng thuần thư viện chuẩn Python và giữ nguyên bảng chính sách `policy` cùng bảng chỉ mục `indices` trong suốt quá trình đánh giá. Mô hình chuyển trạng thái và hàm thưởng khớp với `core/environment.py`.
- **Tái lập.** Trên từng bản đồ gốc, chạy lại cùng bản đồ, slip và seed cho cùng kết quả và replay; kết quả chạy lại tại `member1_eval_slip02.json` khớp tuyệt đối với báo cáo của Member 2.
- **Giới hạn và lưu ý biên quan sát được.**
  - Bản đồ `10_near_timeout` chỉ dư `6` bước so với đường ngắn nhất khi không trượt nên các bước va tường đứng yên ở `slip = 0.2` và `0.4` khiến tác tử không kịp giao hàng trong giới hạn `100` bước.
  - Trong `act(obs)`, hàm tra trực tiếp `self.policy[remaining][index]` nên giả định `obs['steps_remaining']` không vượt quá giá trị khởi tạo lúc `reset(obs)`. Điều này luôn đúng khi chạy qua engine gốc, nhưng có thể bọc thêm `min(remaining, len(self.policy) - 1)` để tránh `IndexError` nếu có ca kiểm thử gọi `act()` với số bước lớn hơn.
- **Lỗi và kiểm tra lại.** Các ca kiểm thử đã chạy chưa phát hiện lỗi cài đặt làm sai lệch kết quả đánh giá.

## 6. Lệnh tái lập

Chạy từ thư mục gốc có file `evaluate.py`.

```powershell
python -m unittest team.tests.test_vi_by_member1 -v
python -m unittest discover -s team/tests -v
```

Đánh giá trên ba bản đồ gốc và lưu kết quả chạy lại của Member 1:

```powershell
python evaluate.py --agent team/agents/agent2.py --seeds 10 --slip 0.2 --output team/results/agent2/member1_eval_slip02.json
```

Chạy lại bản đồ `10_near_timeout` ở ba mức slip:

```powershell
python -m team.scripts.evaluate_custom --agent team/agents/agent2.py --maps 10_near_timeout --slips 0 0.2 0.4 --seeds 1 --output team/results/agent2/member1_near_timeout.json
```
