# Smart Warehouse AI — Kết quả và cách tái lập

A* và MDP giữ nguyên từ bản gốc ở commit `b7272cd8d3c421f7bcf4ba4b9a15e4d791636802`. [Bảng CSV](summary.csv) tổng hợp 1.170 lượt đã lưu, gồm 270 lượt trên ba bản đồ gốc và 900 lượt trên mười bản đồ bổ sung. Mỗi agent chạy riêng với seed môi trường 0–9 trên từng bản đồ, slip 0, 0,2 và 0,4, giới hạn 100 bước. Mỗi lượt tạo agent mới, giữ nguyên luật và reward của engine.

## Ba bản đồ gốc ở slip 0,2

| Agent | Thành công | Reward TB | Bước TB | Bước TB khi thành công | Log chạy lại |
|---|---:|---:|---:|---:|---|
| A* | 30/30 | 11,163 | 18,37 | 18,37 | [Agent 1](logs/agent1_slip02.txt) |
| MDP | 30/30 | 11,317 | 18,33 | 18,33 | [Agent 2](logs/agent2_slip02.txt) |
| Q-learning | 30/30 | 11,317 | 18,33 | 18,33 | [Agent 3](logs/agent3_slip02.txt) |

Agent 3 dùng Q-learning cải tiến. Cả ba chế độ trong `agent.py` đã được kiểm tra với các JSON tương ứng ở slip 0,2. [Log kiểm thử chéo](logs/peer_tests.txt) ghi nhận 22 test đạt. Các cấu hình còn lại được tổng hợp từ kết quả đã lưu. Không cộng lại các lượt kiểm thử chéo vào bảng CSV.

![Reward trung bình trên ba bản đồ gốc và số lượt thành công](figures/official.svg)

## Mười bản đồ bổ sung

Ở slip 0,2, cả ba cùng hoàn thành 79/100 lượt. Ở slip 0,4, cả ba cùng đạt 62/100. Khi tỷ lệ thành công bằng nhau, reward và số bước giúp phân biệt chất lượng đường đi. MDP có reward trung bình cao nhất trên bộ này ở cả hai mức trượt.

![Reward trung bình trên mười bản đồ bổ sung và số lượt thành công](figures/custom.svg)

Mỗi thư mục `agent1/`, `agent2/`, `agent3/` chứa các tệp `eval_slip00.json`, `eval_slip02.json`, `eval_slip04.json` và `custom_slip_comparison.json`. Đường dẫn máy cá nhân trong trường `agent` đã được đổi sang đường dẫn tương đối. Các tệp `member*` là phép đo kiểm tra lại. [Biên bản từng người](reviews/) dùng đường dẫn từ gốc dự án. Mã agent, bản đồ và test tương ứng đặt tại [reproduce/team](reproduce/team/).

CSV tính trực tiếp từ từng episode. `success_rate` nằm trong [0, 1]. Reward và số bước trung bình tính cả lượt thất bại. `mean_steps_successful` chỉ tính lượt giao thành công. Trong JSON, giá trị này là `null` khi không có lượt thành công. Không dùng thời gian đo trên các máy khác nhau để xếp hạng tốc độ.

## Chạy lại bằng bộ khung của giảng viên

Đặt thư mục `results/` cạnh `core/` và `evaluate.py` trong bản giải nén bộ khung. Mở PowerShell ở thư mục chứa `evaluate.py`. Các lệnh dùng Python và thư viện chuẩn. Log A* và MDP dùng Python 3.14.2. Q-learning cải tiến dùng Python 3.9.6. Bản Python khác có thể làm thay đổi quyết định khi các giá trị kỳ vọng rất gần nhau.

Chạy kiểm thử chéo và đánh giá ba bản đồ gốc. Dùng thư mục mới cho đầu ra để giữ nguyên dữ liệu gốc.

```powershell
$env:PYTHONPATH = (Get-Location).Path
Set-Location results/reproduce
python -m unittest team.tests.test_astar_by_member3 team.tests.test_vi_by_member1 team.tests.test_pi_by_member2 -v
foreach ($id in 1,2,3) {
    foreach ($slip in '0','0.2','0.4') {
        python -m evaluate --agent "team/agents/agent$id.py" --seeds 10 --slip $slip --output "../rerun/agent$id/official_$slip.json"
    }
}
```

Từ cùng thư mục `results/reproduce/`, chạy bộ mười bản đồ bổ sung.

```powershell
foreach ($id in 1,2,3) {
    python -m team.scripts.evaluate_custom --agent "team/agents/agent$id.py" --slips 0 0.2 0.4 --seeds 10 --output "../rerun/agent$id/custom.json"
}
```

## Cấu hình bản nộp

Tệp `agent.py` chạy MDP theo mặc định. Để thử từng phương pháp, đặt `ALGORITHM` thành `"ASTAR"`, `"MDP"` hoặc `"QLEARNING"` trước khi chạy. Chỉ phương pháp đã chọn được khởi tạo. Q-learning dùng 6.000 lượt huấn luyện, seed 42, γ = 0,999 và α ban đầu 0,30. Một nửa số lượt học bắt đầu ở trạng thái ngẫu nhiên hợp lệ. Khi giao thành công, agent cộng 100 điểm chỉ trong huấn luyện. [So sánh trước và sau](agent3/comparison.csv) trên mười bản đồ dùng reward gốc. Các tệp trong `agent3_original/` là minh chứng kiểm thử chéo phiên bản cũ.
