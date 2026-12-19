# Bộ 10 bản đồ kiểm thử bổ sung

Các file `.txt` được sắp theo số thứ tự từ dễ đến siêu khó. Chỉ đọc file `*.txt` khi nạp bản đồ; `.gitkeep` và README không phải bản đồ.

## Quy tắc

- Lưới hình chữ nhật, chỉ dùng `S`, `P`, `G`, `#`, `.`.
- Có đúng một điểm xuất phát S, một điểm nhận hàng P và một điểm giao hàng G.
- Tất cả ô đi được liên thông; luôn có đường S → P → G.
- Đường ngắn nhất hoàn thành nhiệm vụ không vượt 100 bước khi slip bằng 0.
- Các kích thước lớn hơn 8 × 8 dùng để kiểm tra khả năng tổng quát. Bộ đề mô tả 8 × 8 là kích thước điển hình; engine hỗ trợ lưới chữ nhật khác kích thước.
- Không đổi reward, giới hạn bước hay luật của engine để chạy các bản đồ này.

## Danh sách

Khoảng cách dưới đây tính bằng số bước đi ngắn nhất qua các ô đi được, không phải khoảng cách Manhattan. Tổng bằng S → P cộng P → G; chưa tính bước phát sinh do trượt hoặc va chạm.

| File | Mức thiết kế | Kích thước | S → P | P → G | Tổng tối thiểu | Bước dư trong 100 |
|---|---|---|---:|---:|---:|---:|
| `01_open_start.txt` | Rất dễ: lưới trống | 5 × 5 | 2 | 6 | 8 | 92 |
| `02_sparse_shelves.txt` | Dễ: vài cụm kệ | 6 × 6 | 5 | 5 | 10 | 90 |
| `03_offset_aisles.txt` | Trung bình: vách lệch, phải đi vòng | 8 × 8 | 13 | 14 | 27 | 73 |
| `04_alternating_gates.txt` | Trung bình: cửa thông luân phiên | 8 × 8 | 7 | 24 | 31 | 69 |
| `05_branching_maze.txt` | Khá khó: mê cung có nhánh cụt | 9 × 9 | 22 | 18 | 40 | 60 |
| `06_long_return.txt` | Khó: nhận hàng sâu, quay lại giao | 9 × 11 | 28 | 20 | 48 | 52 |
| `07_deep_detours.txt` | Khó: đường vòng dài, lối hẹp | 11 × 11 | 32 | 26 | 58 | 42 |
| `08_tight_budget.txt` | Rất khó: đường dài, ít dư bước | 11 × 13 | 36 | 32 | 68 | 32 |
| `09_extreme_maze.txt` | Cực khó: mê cung lớn | 13 × 13 | 48 | 34 | 82 | 18 |
| `10_near_timeout.txt` | Siêu khó: sát giới hạn timeout | 13 × 15 | 52 | 42 | 94 | 6 |

Độ khó phụ thuộc thuật toán, lượng huấn luyện và slip; thứ tự không phải một bảo đảm về tỷ lệ thành công. Đặc biệt với slip 0,2 hoặc 0,4, các bản cuối có thể thất bại dù bản đồ có đường đi hợp lệ. Va tường do trượt vẫn tiêu tốn bước. Với RL, nhiệm vụ dài còn làm việc khám phá và truyền reward khó hơn.

## Cách dùng

Từ thư mục `smart_warehouse_ai`, nạp một file và truyền trực tiếp vào engine:

```python
from pathlib import Path
from core.environment import Config, Warehouse

map_file = Path('team/maps/01_open_start.txt')
grid = map_file.read_text(encoding='utf-8').splitlines()
env = Warehouse(
    grid=grid,
    map_name=map_file.stem,
    seed=0,
    config=Config(slip_probability=0.2, max_steps=100),
)
```

`evaluate.py` và web gốc chưa hỗ trợ chọn trực tiếp các file này. Dùng bộ chạy riêng bên dưới; không cần sửa bản đồ trong `core/environment.py`.

### Xem robot chạy trên bản đồ bổ sung, có slip

```powershell
python -m team.scripts.custom_web --agent team/agents/agent3.py
```

Mở http://127.0.0.1:8766. Chọn bản đồ, nhập slip (ví dụ 0, 0.2, 0.4), seed, bấm chạy một episode rồi phát replay. Thay đổi slip và chạy lại để so sánh. Khi hết 100 bước mà chưa giao hàng, episode thất bại. Các bản đồ lớn được hiển thị đúng tỷ lệ chữ nhật. Cột action là lệnh agent yêu cầu, vị trí frame kế tiếp là kết quả chuyển động thực tế; đứng yên có thể do va tường, không suy ra chắc có trượt hay không.

Đây là adapter phục vụ trang replay có sẵn, không sửa file trong `web/`. Nhấn Ctrl+C để dừng server.

### So sánh tự động nhiều mức slip

```powershell
python -m team.scripts.evaluate_custom --agent team/agents/agent3.py --slips 0 0.2 0.4 --seeds 10 --output team/results/agent3/custom_slip_comparison.json
```

Lệnh trên chạy 10 bản đồ × 3 mức slip × 10 seed = 300 episode đánh giá. Agent mới được tạo và chuẩn bị mỗi episode, giống quy trình chính thức. Kết quả lưu sau mỗi nhóm bản đồ và slip, kèm replay của seed 0, cấu trúc bản đồ và hash code agent. Không trộn các episode huấn luyện vào số lượt đánh giá.

Chỉ chạy một bản đồ để kiểm tra nhanh:

```powershell
python -m team.scripts.evaluate_custom --maps 03_offset_aisles --slips 0.2 --seeds 1 --output team/results/agent3/custom_quick.json
```

Ba agent nên chạy cùng tập bản đồ bổ sung, seed đánh giá và cấu hình. Vẫn phải thực hiện đánh giá riêng trên ba bản đồ gốc theo đề.

## Đã kiểm tra khi tạo

Đã kiểm tra đủ 10 bản đồ: ký hiệu hợp lệ, hình chữ nhật, đúng số S/P/G, liên thông toàn bộ ô đi được, và chạy đường ngắn nhất trong Warehouse với slip 0 để xác nhận giao hàng trong 100 bước. Các khoảng cách trong bảng lấy từ kiểm tra BFS; không dùng đường BFS đó làm chính sách cho agent RL. Kết quả agent được lưu riêng trong thư mục kết quả; khả năng hoàn thành có thể khác kiểm tra đường ngắn nhất.
