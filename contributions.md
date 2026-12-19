# Smart Warehouse AI — Phân công và minh chứng đóng góp

Nhóm triển khai ba agent độc lập để so sánh cách robot xử lý trượt khi nhận và giao hàng. A* và MDP được đối chiếu với [main tại b7272cd](https://github.com/Charlotte4306/smart-warehouse-ai/tree/b7272cd8d3c421f7bcf4ba4b9a15e4d791636802). Các liên kết tệp bên dưới dùng bản lưu trong gói nộp.

## Phân công

| Thành viên | Phần lập trình | Thí nghiệm và minh chứng | Commit tiêu biểu |
|---|---|---|---|
| Tôn Anh Thư · 24023071 | [Agent 1 — A*](results/reproduce/team/agents/agent1.py). Tìm đường với Manhattan, lưu đường đi và lập lại kế hoạch khi lệch vị trí hoặc đổi mục tiêu. | Xây dựng baseline, đánh giá ảnh hưởng của trượt trên [ba bản đồ gốc](results/agent1/eval_slip02.json) và [mười bản đồ bổ sung](results/agent1/custom_slip_comparison.json). | [91c0746](https://github.com/Charlotte4306/smart-warehouse-ai/commit/91c0746) |
| Bùi Thị Thanh Hường · 24020155 | [Agent 2 — MDP](results/reproduce/team/agents/agent2.py). Mô hình hóa chuyển động ngẫu nhiên và tính chính sách theo số bước còn lại bằng Value Iteration hữu hạn. | Đánh giá [cấu hình chuẩn](results/agent2/eval_slip02.json) và [khả năng xử lý trượt](results/agent2/custom_slip_comparison.json). Agent cộng 100 khi giao thành công trong phép tính lập kế hoạch. Số liệu báo cáo dùng reward gốc. | [399a6b5](https://github.com/Charlotte4306/smart-warehouse-ai/commit/399a6b5), [d795ba0](https://github.com/Charlotte4306/smart-warehouse-ai/commit/d795ba0) |
| Lê Thị Nhung · 24020261 | [Agent 3 — Q-learning](results/reproduce/team/agents/agent3.py). Mô phỏng chuyển động, huấn luyện bảng Q với Exploring Starts và thưởng giao hàng nội bộ và chọn hành động theo trạng thái quan sát. Xây dựng [công cụ đánh giá bản đồ bổ sung](results/reproduce/team/scripts/evaluate_custom.py). | Ghi [cấu hình huấn luyện](results/agent3/training_metadata.json), đánh giá [cấu hình chuẩn](results/agent3/eval_slip02.json) và [các mức trượt](results/agent3/custom_slip_comparison.json). Tích hợp ba thuật toán trong [agent.py](agent.py), mặc định dùng MDP. | [025e8a7](https://github.com/Charlotte4306/smart-warehouse-ai/commit/025e8a7), `f852575` |

## Kiểm thử chéo

| Người kiểm thử | Nội dung kiểm tra | Minh chứng | Commit |
|---|---|---|---|
| Thư kiểm tra MDP của Hường | Đối chiếu mô hình với engine, quyết định ở bước cuối, trượt cực hạn, tính tái lập và giới hạn thời gian. | [9 test](results/reproduce/team/tests/test_vi_by_member1.py) · [Biên bản](results/reviews/review_agent2.md) | [d41b4c6](https://github.com/Charlotte4306/smart-warehouse-ai/commit/d41b4c6) |
| Hường kiểm tra Q-learning của Nhung | Giới hạn bước huấn luyện, bảng Q khi đánh giá, reset, thứ tự nhận và giao hàng, bản đồ sát giới hạn. | [6 test](results/reproduce/team/tests/test_pi_by_member2.py) · [Biên bản](results/reviews/review_agent3.md) | [f5c73df](https://github.com/Charlotte4306/smart-warehouse-ai/commit/f5c73df) |
| Nhung kiểm tra A* của Thư | Dùng BFS đối chiếu đường ngắn nhất, kiểm tra đổi mục tiêu, mất đường, trượt vào ngõ cụt và va biên. | [7 test](results/reproduce/team/tests/test_astar_by_member3.py) · [Biên bản](results/reviews/review_agent1.md) | [76fd4b4](https://github.com/Charlotte4306/smart-warehouse-ai/commit/76fd4b4) |

Biên bản của Hường ghi nhận lần kiểm thử bản gốc. Sau khi cập nhật Agent 3 và điều chỉnh ca giới hạn một bước cho Exploring Starts, [22/22 test chéo đều đạt](results/logs/peer_tests.txt). Ở slip 0,2 trên ba bản đồ gốc, mỗi agent giao thành công 30/30 lượt. [Bảng tổng hợp](results/summary.csv) và [hướng dẫn tái lập](results/README.md) trình bày bốn chỉ số theo từng bộ bản đồ và mức trượt.
