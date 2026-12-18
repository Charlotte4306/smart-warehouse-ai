# Kiểm thử chéo Agent 1 — A* và lập lại đường đi

- Phân công theo nhóm: Người 3 (Nhung) kiểm thử phần của người 1 (Thu).
- Mã được kiểm tra: `team/agents/agent1.py` trên `origin/thu` tại `e06ae78`, Git blob `2a0524fc160dbb56e9f22c7c8abd3849242228d3`.


## Phạm vi và kết quả

| Ca | Điều kiện và kết quả mong đợi | Kết quả |
|---|---|---|
| 01 | Từ từng ô tới được P hoặc G trên ba bản đồ gốc, đường A* có hai đầu đúng, từng bước kề nhau, tránh tường và dài bằng BFS. Chấp nhận mọi đường cùng độ dài tối ưu. | Đạt |
| 02 | Trên `S#PG`, A* trả đường rỗng và `act` vẫn trả lệnh hợp lệ. | Đạt |
| 03 | Trên `SGP`, đi qua G khi chưa có hàng, nhặt tại P rồi quay lại G đúng bước giới hạn thứ 3. | Đạt |
| 04 | Slip 0.2, seed 2, lệnh RIGHT đưa robot xuống ngõ cụt. Lệnh kế tiếp phải là UP để quay lại. | Đạt |
| 05 | Slip 0.2, seed 0, lệnh RIGHT trượt vào biên. Robot phải thử lại RIGHT từ S. | Đạt |
| 06 | Không trượt, giao hàng trên mỗi bản đồ gốc đúng tổng khoảng cách BFS từ S tới P và từ P tới G. | Đạt |
| 07 | Slip 0.2, cả ba bản đồ gốc, seed 0–9. Kiểm tra hồi quy giao hàng trong 100 bước trên bộ này. | Đạt 30/30 |

Cả 7 test đều đạt. Chưa phát hiện lỗi cần sửa trong phạm vi trên. Chưa có bản sửa để kiểm tra lại. Hai seed ở ca 04–05 chỉ dùng để tái hiện trượt trong engine. Agent nhận quan sát qua giao diện chuẩn.

## Thực nghiệm

Mỗi hàng gồm 3 bản đồ gốc × 10 seed (0–9), tối đa 100 bước, reward mặc định.

| Slip | Success rate | Mean reward | Mean steps | Mean steps (successful) |
|---:|---:|---:|---:|---:|
| 0 | 30/30 (100%) | 12.550 | 14.00 | 14.00 |
| 0.2 | 30/30 (100%) | 11.163 | 18.37 | 18.37 |
| 0.4 | 30/30 (100%) | 8.057 | 28.43 | 28.43 |

Khi slip tăng từ 0.2 lên 0.4, số bước trung bình tăng 10.06 và reward trung bình giảm 3.106. A* sửa đường sau khi lệch nhưng chưa tính rủi ro trượt lúc chọn đường.

Trên bản đồ bổ sung `10_near_timeout`, seed 0, không trượt thì agent giao sau 94 bước. Với slip 0.2, robot lấy hàng ở bước 74 và hết hạn ở bước 100. Có 27 bước đứng yên nên chỉ di chuyển được 73 lần, ít hơn 94 lần cần thiết. Có thể thử ưu tiên đường ít nguy cơ va chạm khi nhiều đường ngắn bằng nhau, rồi so sánh trên cùng bộ seed. Chưa có bằng chứng cách này giải được bản đồ sát hạn.

## Chạy lại từ thư mục gốc

Trước khi merge, dùng shell macOS hoặc Linux để đọc đúng phiên bản của Thu vào thư mục tạm. Dừng nếu lệnh lấy mã thất bại.

```sh
review_dir=$(mktemp -d)
git show e06ae78:team/agents/agent1.py > "$review_dir/agent1.py"
ASTAR_AGENT_PATH="$review_dir/agent1.py" python3 -m unittest team.tests.test_astar_by_member3 -v
for slip in 0 0.2 0.4; do
  python3 evaluate.py --agent "$review_dir/agent1.py" --seeds 10 --slip "$slip"
done
python3 -m team.scripts.evaluate_custom --agent "$review_dir/agent1.py" --maps 10_near_timeout --slips 0 0.2 0.4 --seeds 1 --output "$review_dir/near_timeout.json"
```

Sau khi tích hợp A* vào `team/agents/agent1.py`, chạy trực tiếp như sau.

```sh
python3 -m unittest team.tests.test_astar_by_member3 -v
```

Nếu file local vẫn là bản mẫu giống `agent.py` và chưa đặt `ASTAR_AGENT_PATH`, bộ test báo bỏ qua (skipped). Chỉ ghi nhận đạt khi cả 7 test thực sự chạy.
