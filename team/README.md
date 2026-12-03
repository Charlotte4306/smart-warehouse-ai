# Hướng dẫn làm việc của nhóm

Thư mục `team/` chứa phần nhóm tự phát triển để xây dựng, kiểm thử và so sánh ba agent độc lập. Mỗi agent phải tự giải toàn bộ nhiệm vụ đi từ S đến P nhận hàng, sau đó đến G giao hàng.

## 1. Phân công

| Thành viên | File chính         | Hướng triển khai | Công việc                                                                                             |
| ---------- | ------------------ | ---------------- | ----------------------------------------------------------------------------------------------------- |
| Người 1    | `agents/agent1.py` | A\* — baseline   | Tìm đường và cập nhật kế hoạch từ vị trí thực tế khi robot trượt.                                     |
| Người 2    | `agents/agent2.py` | MDP              | Xây dựng mô hình trạng thái, hành động, chuyển trạng thái và reward; tự chọn thuật toán giải phù hợp. |
| Người 3    | `agents/agent3.py` | RL               | Tự chọn thuật toán học; xây dựng quy trình huấn luyện và sử dụng kết quả học để chọn hành động.       |

MDP là mô hình bài toán, RL là hướng phương pháp. Tài liệu này không chốt thuật toán cụ thể cho người 2 và người 3. Mỗi người cần ghi rõ lựa chọn và lý do trong tài liệu thuật toán của mình.

Mỗi người viết code, kiểm thử, thực nghiệm và phần báo cáo về agent mình phụ trách. Chưa kết hợp ba agent trong giai đoạn so sánh độc lập.

## 2. Cây thư mục

```text
team/
├── README.md
├── __init__.py
├── agents/
│   ├── __init__.py
│   ├── agent1.py                    # Người 1: A*, baseline
│   ├── agent2.py                    # Người 2: MDP
│   └── agent3.py                    # Người 3: RL
├── maps/                            # Để trống, mỗi người tự tạo bản đồ
├── tests/
│   ├── __init__.py
│   ├── test_maps.py
│   ├── test_agent_protocol.py
│   ├── test_astar_by_member3.py
│   ├── test_vi_by_member1.py
│   └── test_pi_by_member2.py
├── scripts/
│   ├── __init__.py
│   ├── evaluate_custom.py
│   ├── compare_agents.py
│   └── plot_results.py
├── results/
│   ├── agent1/
│   ├── agent2/
│   └── agent3/
├── figures/
└── docs/
    ├── experiment_plan.md
    ├── algorithm_agent1.md
    ├── algorithm_agent2.md
    ├── algorithm_agent3.md
    └── cross_reviews/
        ├── review_agent1.md
        ├── review_agent2.md
        └── review_agent3.md
```

## 3. Ý nghĩa từng file và thư mục

### File chung

| File          | Công dụng                                                  |
| ------------- | ---------------------------------------------------------- |
| `README.md`   | Hướng dẫn cấu trúc, phân công, cách chạy và quy ước chung. |
| `__init__.py` | Đánh dấu `team` là package Python. Có thể để trống.        |

### `agents/` — code ba agent

| File          | Công dụng                                                                                           |
| ------------- | --------------------------------------------------------------------------------------------------- |
| `__init__.py` | Đánh dấu package chứa các agent.                                                                    |
| `agent1.py`   | Agent A\* độc lập làm baseline; chứa đủ hàm hỗ trợ tìm đường và chọn hành động.                     |
| `agent2.py`   | Agent dùng MDP; chứa mô hình và thuật toán giải do người 2 lựa chọn.                                |
| `agent3.py`   | Agent dùng RL; chứa thuật toán học, quy trình chuẩn bị và logic chọn hành động do người 3 lựa chọn. |

Mỗi file phải cung cấp cùng giao diện:

```python
class Agent:
    def __init__(self):
        pass

    def reset(self, obs):
        # Chuẩn bị agent cho bản đồ và episode hiện tại.
        pass

    def act(self, obs):
        # Thay bằng quyết định của thuật toán.
        return "UP"
```

`act()` chỉ trả về một trong `UP`, `RIGHT`, `DOWN`, `LEFT`. Các agent hiện được khởi tạo từ code mẫu; việc có file chưa đồng nghĩa đã có thuật toán hoàn chỉnh.

### `maps/` — bản đồ nhóm tự tạo

Thư mục này được để trống để mỗi người tự tạo bản đồ theo nhu cầu kiểm thử. Nhóm tự chọn tên file; nên đặt tên rõ ràng để tránh ghi đè bản đồ của nhau.

Dùng ký hiệu `S`, `P`, `G`, `#`, `.`; bản đồ phải hình chữ nhật, có đúng một S, một P và một G. Kiểm tra có đường đi từ S đến P và từ P đến G.

Bản đồ bổ sung phục vụ kiểm thử khả năng tổng quát. Vẫn đánh giá trên đủ ba bản đồ gốc theo đề. Bộ đánh giá và web gốc chưa tự đọc các file trong thư mục này.

### `tests/` — kiểm thử riêng và kiểm thử chéo

| File                       | Công dụng                                                                                         |
| -------------------------- | ------------------------------------------------------------------------------------------------- |
| `__init__.py`              | Đánh dấu package kiểm thử.                                                                        |
| `test_maps.py`             | Kiểm tra hình dạng, ký hiệu, điểm đặc biệt và khả năng đi nhận, giao hàng của bản đồ tự tạo.      |
| `test_agent_protocol.py`   | Kiểm tra cả ba file có lớp Agent, gọi được các phương thức và trả về hành động hợp lệ.            |
| `test_astar_by_member3.py` | Người 3 viết test kiểm thử chéo agent 1: tìm đường, nhận hàng, giao hàng, cập nhật sau khi trượt. |
| `test_vi_by_member1.py`    | Người 1 viết test kiểm thử chéo agent 2: mô hình MDP và hành vi của thuật toán được chọn.         |
| `test_pi_by_member2.py`    | Người 2 viết test kiểm thử chéo agent 3: quy trình học và hành vi của thuật toán RL được chọn.    |

Các file test hiện là khung để nhóm bổ sung. Test cần kiểm tra hành vi và tính đúng đắn, không ép thuật toán phải trả về một đường duy nhất khi có nhiều đường hợp lệ.

### `scripts/` — công cụ thí nghiệm

| File                 | Công dụng                                                                             |
| -------------------- | ------------------------------------------------------------------------------------- |
| `__init__.py`        | Đánh dấu package để chạy script bằng `python -m team.scripts...`.                     |
| `evaluate_custom.py` | Đọc bản đồ tự tạo, truyền vào Warehouse và chạy đánh giá theo luật engine gốc.        |
| `compare_agents.py`  | Chạy ba agent với cùng cấu hình, tổng hợp chỉ số và lưu kết quả riêng cho từng agent. |
| `plot_results.py`    | Đọc kết quả đã lưu và tạo biểu đồ cho báo cáo.                                        |

Các script này hiện chưa có logic thực thi; cần triển khai trước khi sử dụng. Có thể dùng `evaluate.py` gốc ngay sau khi hoàn thành agent để đánh giá trên bản đồ gốc.

### `results/` và `figures/` — đầu ra thực nghiệm

| Thư mục           | Công dụng                                  |
| ----------------- | ------------------------------------------ |
| `results/agent1/` | Kết quả của agent 1: A\*.                  |
| `results/agent2/` | Kết quả của agent 2: MDP.                  |
| `results/agent3/` | Kết quả của agent 3: RL.                   |
| `figures/`        | Biểu đồ tạo từ kết quả để đưa vào báo cáo. |

Kết quả nên ghi rõ phiên bản code, bản đồ, seed đánh giá, slip và tham số thuật toán. Không ghi đè kết quả của người khác. Với RL, ghi thêm cấu hình, seed và ngân sách huấn luyện.

### `docs/` — thiết kế và minh chứng

| File                             | Công dụng                                                                     |
| -------------------------------- | ----------------------------------------------------------------------------- |
| `experiment_plan.md`             | Thống nhất bản đồ, seed, slip, chỉ số, tham số và quy trình chạy thực nghiệm. |
| `algorithm_agent1.md`            | Giải thích thuật toán.                                                        |
| `algorithm_agent2.md`            | Giải thích thuật toán.                                                        |
| `algorithm_agent3.md`            | Giải thích thuật toán.                                                        |
| `cross_reviews/review_agent1.md` | Người 3 ghi minh chứng kiểm thử agent 1.                                      |
| `cross_reviews/review_agent2.md` | Người 1 ghi minh chứng kiểm thử agent 2.                                      |
| `cross_reviews/review_agent3.md` | Người 2 ghi minh chứng kiểm thử agent 3.                                      |

Biên bản kiểm thử chéo ghi người kiểm tra, phiên bản code, trường hợp kiểm thử, lệnh chạy, kết quả, lỗi phát hiện và kết quả kiểm tra lại sau khi sửa. Tổng hợp đóng góp vào `contributions.md` ở thư mục gốc dự án.

## 4. Điều kiện thống nhất để so sánh

- Ba bản đồ gốc, seed đánh giá từ 0 đến 9 trên mỗi bản đồ.
- Slip chính thức 0.2, tối đa 100 bước mỗi episode, giữ nguyên reward và luật môi trường.
- Mỗi agent chạy 30 episode; ba agent tổng cộng 90 episode đánh giá chính.
- Báo cáo success rate, mean reward, mean steps và mean steps successful. Khi không có lượt thành công, chỉ số cuối là N/A.
- Có thể đo thêm thời gian chuẩn bị và thời gian chọn hành động trên cùng máy. Bộ đánh giá gốc chưa đo các thời gian này.
- Thí nghiệm bổ sung chung có thể dùng slip 0 và 0.4. Đây là lựa chọn của nhóm, không thay thế đánh giá ở slip 0.2.
- Bộ chạy tạo Agent mới ở mỗi episode. Agent RL phải có kế hoạch chuẩn bị phù hợp; không mặc định trạng thái học được giữ từ lượt đánh giá trước. Tách biệt huấn luyện và đánh giá, không tính lượt huấn luyện vào 30 lượt đánh giá.
- Không truy cập hay dự đoán kết quả ngẫu nhiên tương lai của môi trường đánh giá; không hard-code đáp án theo bản đồ hoặc seed.

## 5. Lệnh chạy từ thư mục gốc dự án

Chạy các lệnh dưới đây tại thư mục `smart_warehouse_ai`, sau khi đã triển khai agent.

### Đánh giá trên bản đồ gốc và lưu JSON

```powershell
python evaluate.py --agent team/agents/agent1.py --seeds 10 --slip 0.2 --output team/results/agent1/eval_slip02.json
python evaluate.py --agent team/agents/agent2.py --seeds 10 --slip 0.2 --output team/results/agent2/eval_slip02.json
python evaluate.py --agent team/agents/agent3.py --seeds 10 --slip 0.2 --output team/results/agent3/eval_slip02.json
```

### Xem agent trên web mẫu

```powershell
python web/server.py --agent team/agents/agent1.py
```

Mở http://127.0.0.1:8765. Muốn đổi agent, nhấn Ctrl+C để dừng server rồi chạy lại với `agent2.py` hoặc `agent3.py`. Không cần copy đè `agent.py` gốc.

### Chạy test nhóm tự viết

```powershell
python -m unittest discover -s team/tests -v
```

Các file test trống chưa xác minh được thuật toán; cần viết test thực sự trước khi dùng kết quả kiểm thử làm minh chứng.

## 6. Quy tắc làm việc và bàn giao

1. Mỗi người sửa file agent mình phụ trách. Người kiểm thử ghi nhận lỗi và viết test riêng; người sở hữu sửa thuật toán.
2. Giữ nguyên bộ khung gốc. Tất cả công cụ, bản đồ và test bổ sung đặt trong `team/`.
3. Chốt phiên bản code trước khi chạy thực nghiệm. Nếu sửa sau đó, chạy lại các kết quả liên quan.
4. Mỗi người cập nhật tài liệu thuật toán và minh chứng kiểm thử chéo của mình.
5. Sau khi so sánh, nhóm chọn giải pháp hoặc nghiên cứu bản kết hợp. Chỉ định một người tích hợp vào `agent.py` cuối.
6. Bản `agent.py` nộp cuối chứa đủ code hỗ trợ và chạy độc lập, không phụ thuộc vào các file trong `team/`.

Thứ tự triển khai: đúng giao diện → chạy đúng khi không trượt → đánh giá có trượt → kiểm thử chéo → phân tích kết quả → hoàn thiện báo cáo.
