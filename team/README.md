# Smart Warehouse AI — thực nghiệm của nhóm

Nhóm chọn **MDP với Value Iteration hữu hạn** làm chế độ mặc định trong `agent.py`. Xem [so sánh ba phương pháp](docs/agent_comparison.md) và [bảng kết quả](results/summary.csv).

## Phân công và kiểm thử chéo

| Phụ trách | Mã nguồn | Thiết kế | Người kiểm thử |
|---|---|---|---|
| Thư | [Agent 1](agents/agent1.py) | [A* và lập lại đường đi](docs/algorithm_agent1.md) | [Nhung](docs/cross_reviews/review_agent1.md) |
| Hường | [Agent 2](agents/agent2.py) | [MDP và Value Iteration](docs/algorithm_agent2.md) | [Thư](docs/cross_reviews/review_agent2.md) |
| Nhung | [Agent 3](agents/agent3.py) | [Q-learning](docs/algorithm_agent3.md) | [Hường](docs/cross_reviews/review_agent3.md) |

Mỗi tác tử tự thực hiện toàn bộ nhiệm vụ từ S qua P đến G. MDP lập kế hoạch và Q-learning huấn luyện bằng reward của môi trường. Các lượt đánh giá đều xuất phát từ S.

## Chạy từ thư mục gốc dự án

Dùng Python 3.9 trở lên và thư viện chuẩn. Trên Windows có thể thay `python3` bằng `py -3.9`.

```sh
python3 -B -m unittest discover -s team/tests -v
python3 -B evaluate.py --agent team/agents/agent2.py --seeds 10 --slip 0.2
python3 -B web/server.py --agent team/agents/agent2.py
```

Mở http://127.0.0.1:8765 để xem replay. Dừng server bằng Ctrl+C. Thay tên file bằng `agent1.py` hoặc `agent3.py` để thử hai tác tử còn lại.

Bộ kiểm thử có 37 ca, gồm 22 ca kiểm thử chéo, 8 ca Q-learning, 4 ca cho công cụ chạy bản đồ bổ sung, 2 ca kiểm tra bản tích hợp và 1 ca kiểm tra cả [10 bản đồ bổ sung](maps/README.md). Kiểm thử tích hợp đọc `agent.py` ở thư mục gốc và thay đổi chế độ trong bộ nhớ.

## Tái lập thực nghiệm

```sh
python3 -B -m team.scripts.compare_agents --workers 5
python3 -B -m team.scripts.plot_results
```

Lệnh đầu chạy lại 1.170 lượt và ghi đè kết quả hiện tại trong `team/results/`. Dùng thêm `--tables-only` để chỉ tổng hợp CSV từ JSON. Lệnh thứ hai tạo biểu đồ cho [bộ gốc](figures/official.svg) và [bộ bổ sung](figures/custom.svg).

- [Kế hoạch thực nghiệm](docs/experiment_plan.md) mô tả cấu hình, chỉ số và giới hạn.
- Trong `results/agent1/`, `agent2/` và `agent3/`, các file `eval_slip*.json` lưu kết quả gốc, `custom_slip_comparison.json` lưu kết quả bổ sung. Các file `recheck_*.json` là lần chạy riêng theo biên bản kiểm thử, không cộng vào tổng số lượt.
- `results/agent2_original/` lưu minh chứng kiểm thử cũ của Thư. `results/agent3_original/` lưu kết quả Q-learning gốc để [đối chiếu hai phiên bản](results/agent3/comparison.csv). Hai thư mục này không tham gia xếp hạng ba tác tử hiện tại.

Khi thay đổi thuật toán, chạy lại kiểm thử và thực nghiệm trước khi cập nhật tài liệu. Bản nộp ở thư mục gốc chạy độc lập với `team/`.
