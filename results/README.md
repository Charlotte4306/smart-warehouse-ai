# Smart Warehouse AI — Kết quả và cách tái lập

[Bảng CSV](summary.csv) tổng hợp 1.170 lượt đã lưu, gồm 270 lượt trên ba bản đồ gốc và 900 lượt trên mười bản đồ bổ sung. Mỗi agent chạy riêng với seed môi trường 0–9 trên từng bản đồ, slip 0, 0,2 và 0,4, giới hạn 100 bước. Mỗi lượt tạo agent mới, giữ nguyên luật và reward của engine.

## Ba bản đồ gốc ở slip 0,2

| Agent | Thành công | Reward TB | Bước TB | Bước TB khi thành công | Log chạy lại |
|---|---:|---:|---:|---:|---|
| A* | 30/30 | 11,163 | 18,37 | 18,37 | [Agent 1](logs/agent1_slip02.txt) |
| MDP | 30/30 | 11,317 | 18,33 | 18,33 | [Agent 2](logs/agent2_slip02.txt) |
| Q-learning | 30/30 | 11,317 | 18,33 | 18,33 | [Agent 3](logs/agent3_slip02.txt) |

Các log trên ghi kết quả chạy lại từ [gói tái lập](reproduce/). [Bộ kiểm thử chéo](logs/peer_tests.txt) gồm 22 ca trong tổng số [37 ca kiểm thử](logs/all_tests.txt). Các lượt chạy kiểm tra lại không được tính thêm vào bảng CSV.

![Reward trung bình trên ba bản đồ gốc và số lượt thành công](figures/official.svg)

## Mười bản đồ bổ sung

Ở slip 0,2, cả ba cùng hoàn thành 79/100 lượt. Ở slip 0,4, A* và MDP đạt 62/100, Q-learning đạt 60/100. MDP có reward trung bình cao nhất trên bộ này ở cả hai mức trượt.

![Reward trung bình trên mười bản đồ bổ sung và số lượt thành công](figures/custom.svg)

Mỗi thư mục `agent1/`, `agent2/`, `agent3/` chứa các tệp `eval_slip00.json`, `eval_slip02.json`, `eval_slip04.json` và `custom_slip_comparison.json`. Đường dẫn máy cá nhân trong trường `agent` đã được đổi sang đường dẫn tương đối. Các tệp `recheck_*.json` lưu lần chạy kiểm tra riêng. [Biên bản từng người](reviews/) giữ đường dẫn trong repo nhóm. Khi đọc gói này, đối chiếu `team/results/` với `results/` và các thư mục mã, bản đồ, kiểm thử với [reproduce/team](reproduce/team/).

CSV tính trực tiếp từ từng episode. `success_rate` nằm trong [0, 1]. Reward và số bước trung bình tính cả lượt thất bại. `mean_steps_successful` chỉ tính lượt giao thành công. Trong JSON, giá trị này là `null` khi không có lượt thành công. Không dùng thời gian đo trên các máy khác nhau để xếp hạng tốc độ.

## Chạy lại bằng bộ khung của giảng viên

Đặt `results/` cạnh `core/`, `web/` và `evaluate.py` trong bộ khung. Mở PowerShell tại thư mục chứa `evaluate.py`. Dùng Python 3.9 trở lên và thư viện chuẩn. Các log đi kèm được chạy bằng Python 3.9.6. Kiểm thử giao diện web cần mở cổng HTTP tạm thời trên localhost.

```powershell
$env:PYTHONPATH = (Get-Location).Path
Set-Location results/reproduce
python -B -m unittest discover -s team/tests -v
python -B -m evaluate --agent team/agents/agent2.py --seeds 10 --slip 0.2
```

Để chạy lại toàn bộ 1.170 lượt, tiếp tục tại `results/reproduce/`. Lệnh sao chép đưa dữ liệu Q-learning gốc vào thư mục thực nghiệm để tạo bảng so sánh hai phiên bản.

```powershell
New-Item -ItemType Directory -Force team/results/agent3_original | Out-Null
Copy-Item ../agent3_original/custom_slip_comparison.json team/results/agent3_original/
python -B -m team.scripts.compare_agents --workers 5
python -B -m team.scripts.plot_results
```

Kết quả mới nằm trong `reproduce/team/results/` và `reproduce/team/figures/`. Để chỉ tổng hợp lại CSV từ JSON đã chạy, thêm `--tables-only` vào lệnh so sánh.

## Cấu hình bản nộp

[Bản sao agent.py](reproduce/agent.py) mặc định chạy MDP. Ba giá trị hợp lệ của `ALGORITHM` là `"ASTAR"`, `"MDP"` và `"QLEARNING"`. Các bảng và biểu đồ dùng ba tác tử riêng trong [reproduce/team/agents](reproduce/team/agents/). Cả bản tích hợp và bản riêng đều dùng đúng reward của môi trường khi lập kế hoạch hoặc huấn luyện.

Q-learning huấn luyện 6.000 lượt với seed 42, γ = 0,999 và α ban đầu 0,30. Một nửa lượt học bắt đầu ở trạng thái ngẫu nhiên hợp lệ. Mọi lượt đánh giá đều bắt đầu tại S.

[Bảng đối chiếu Q-learning](agent3/comparison.csv) dùng dữ liệu gốc ở `agent3_original/` và bản cải tiến ở `agent3/`. Các tệp `member*` trong `agent2_original/` và `agent3_original/` lưu minh chứng kiểm thử lịch sử. Chúng không tham gia bảng xếp hạng hiện tại.
