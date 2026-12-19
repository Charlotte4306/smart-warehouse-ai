# Biên bản kiểm thử chéo Agent 3 · Q-learning

## 1. Thông tin kiểm thử

| Mục | Nội dung |
|---|---|
| Người kiểm thử chéo | Member 2 · [Họ tên: Bùi Thị Thanh Hường, MSSV: 24020155] |
| Phiên bản kiểm tra | `team/agents/agent3.py`|
| File kiểm thử chéo | `team/tests/test_pi_by_member2.py` |

## 2. Mục tiêu và phạm vi

Kiểm tra quy trình huấn luyện và hành vi thực tế của Agent 3 khi chạy qua bộ mô phỏng của dự án. Các ca kiểm thử tập trung vào giới hạn bước trong huấn luyện, cách sử dụng bảng Q khi đánh giá, khả năng tái lập với cùng seed, thứ tự lấy và giao hàng, và khả năng hoàn thành trên bản đồ sát thời hạn.

Kiểm thử dùng mã Agent 3 cải tiến với Exploring Starts trong `team/agents/agent3.py` và engine gốc. Các cấu hình slip, seed và giới hạn bước được thiết lập qua giao diện của bộ mô phỏng.

## 3. Các ca kiểm thử chéo

| Mã | Trường hợp | Kết quả mong đợi | Kết quả chạy tự động |
|---|---|---|---|
| CR03-01 | Huấn luyện trên `SPG` với giới hạn 1 bước, slip 0 và 16 lượt huấn luyện | Mỗi lượt huấn luyện dùng đúng 1 bước, tổng cộng 16 bước. Khi đánh giá từ `S`, robot hết hạn sau 1 bước vì cần ít nhất 2 bước để đi từ `S` qua `P` tới `G` | Đạt |
| CR03-02 | Dùng `act()` trong một lượt đánh giá trên bản đồ chữ nhật có trượt | Mọi lệnh đều hợp lệ. Robot giao được hàng. Bảng Q, trạng thái bộ sinh ngẫu nhiên huấn luyện và thống kê huấn luyện giữ nguyên trong lượt đánh giá | Đạt |
| CR03-03 | Gọi `reset()` trên bản đồ chữ nhật rồi gọi lại trên bản đồ một cột | Sau lần reset thứ hai, các khóa của bảng Q khớp với tập trạng thái của bản đồ mới | Đạt |
| CR03-04 | Chạy hai lần trên từng bản đồ gốc với cùng seed `0` và slip `0.2` | Hai lần chạy trên cùng bản đồ cho kết quả và replay giống nhau | Đạt |
| CR03-05 | Chạy trên hành lang `SGP` với slip 0 | Robot đi qua `G` khi chưa có hàng, tới `P` để lấy hàng, rồi quay về `G` và giao ở bước 3 | Đạt |
| CR03-06 | Chạy `10_near_timeout` với seed `0` và slip 0 | Robot giao thành công trong giới hạn 100 bước | Đạt, giao sau 94 bước |

Bộ kiểm thử chéo chạy qua **6/6 ca**. Toàn bộ thư mục `team/tests` chạy qua **37/37 ca**, gồm 22 ca kiểm thử chéo, 8 ca cho Agent 3, 4 ca của bộ chạy bản đồ tự tạo, 2 ca kiểm tra bản tích hợp và 1 ca kiểm tra bản đồ.

## 4. Kết quả đánh giá bổ sung

### Ba bản đồ gốc

Chạy Agent 3 trên `warehouse_a`, `warehouse_b` và `warehouse_c` với slip `0.2`, seed `0–9` trên mỗi bản đồ và giới hạn 100 bước.

| Chỉ số | Kết quả |
|---|---:|
| Số lượt giao thành công | 30/30 |
| Reward trung bình | 11,317 |
| Số bước trung bình | 18,33 |
| Số bước trung bình của các lượt thành công | 18,33 |

- **Kết quả của nhóm** nằm tại `team/results/agent3/eval_slip02.json`.
- **Kết quả chạy lại** được lưu tại `team/results/agent3/recheck_eval_slip02.json` sau khi chạy lệnh đánh giá ở Mục 6. File này lưu các chỉ số tổng hợp và kết quả từng lượt theo bản đồ và seed.

### Bản đồ sát thời hạn `10_near_timeout`

Chạy lại cùng seed `0` ở ba mức slip.

| Slip | Kết quả | Tổng số bước | Bước nhận hàng | Số bước đứng yên |
|---|---|---:|---:|---:|
| 0 | Giao thành công | 94 | 52 | 0 |
| 0,2 | Hết hạn khi đang mang hàng | 100 | 74 | 27 |
| 0,4 | Hết hạn khi chưa nhận hàng | 100 | Chưa nhận | 41 |

Đường ngắn nhất từ `S` qua `P` đến `G` cần **94 bước di chuyển**. Ở lượt slip `0.2`, robot đứng yên 27 lần, nên chỉ di chuyển được 73 lần trong 100 bước. Số bước di chuyển thực tế thấp hơn mức tối thiểu để giao hàng. Ở lượt slip `0.4`, robot dùng hết 100 bước trước khi lấy được hàng.

Kết quả lưu sẵn trong `team/results/agent3/custom_slip_comparison.json` ghi nhận **100/100** lượt thành công ở slip 0, **79/100** ở slip `0.2` và **60/100** ở slip `0.4` trên 10 bản đồ bổ sung. Các tỷ lệ này được tổng hợp từ file JSON của nhóm. Phần kiểm thử chéo chạy lại riêng bản đồ `10_near_timeout` với seed `0` ở ba mức slip.

## 5. Phát hiện và kết luận

- **Giao diện và quy trình đánh giá.** Agent 3 chạy được qua bộ chạy của dự án, trả về hành động hợp lệ, sử dụng vị trí quan sát được và giữ nguyên bảng Q trong khi đánh giá.
- **Tái lập.** Trên từng bản đồ gốc, chạy lại cùng bản đồ, slip và seed cho cùng replay trong các ca đã thử.
- **Giới hạn quan sát được.** Bản đồ `10_near_timeout` chỉ dư 6 bước so với đường ngắn nhất khi không trượt. Các bước đứng yên làm giảm đáng kể khả năng giao hàng trong giới hạn 100 bước.
- **Lỗi và kiểm tra lại.** Các ca đã chạy chưa phát hiện lỗi cài đặt cần sửa. Hai lượt timeout được ghi nhận là trường hợp giới hạn của Agent 3 dưới cấu hình đã thử. Nếu thay đổi thuật toán hoặc tham số huấn luyện, cần chạy lại bộ test và so sánh kết quả trên cùng bản đồ, slip và seed.

## 6. Lệnh tái lập

Chạy từ thư mục gốc có file `evaluate.py`.

```powershell
py -3.9 -m unittest team.tests.test_pi_by_member2 -v
py -3.9 -m unittest discover -s team/tests -v
```

Đánh giá trên ba bản đồ gốc và lưu kết quả chạy lại của Member 2:

```powershell
py -3.9 evaluate.py --agent team/agents/agent3.py --seeds 10 --slip 0.2 --output team/results/agent3/recheck_eval_slip02.json
```

Chạy lại bản đồ `10_near_timeout` ở ba mức slip:

```powershell
py -3.9 -m team.scripts.evaluate_custom --agent team/agents/agent3.py --maps 10_near_timeout --slips 0 0.2 0.4 --seeds 1 --output team/results/agent3/recheck_near_timeout.json
```
