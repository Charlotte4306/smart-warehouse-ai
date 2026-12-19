# Smart Warehouse AI — Phân công và minh chứng đóng góp

[Mã nguồn trên GitHub · Charlotte4306/smart-warehouse-ai](https://github.com/Charlotte4306/smart-warehouse-ai)

Nhóm so sánh ba tác tử độc lập trên cùng bản đồ, xác suất trượt và giới hạn 100 bước. MDP lập kế hoạch và Q-learning huấn luyện bằng đúng reward của môi trường. Mọi lượt đánh giá đều xuất phát từ S.

## Phân công

| Thành viên | Phần lập trình | Thí nghiệm và minh chứng | Commit tiêu biểu |
|---|---|---|---|
| Tôn Anh Thư · 24023071 | [Agent 1 — A*](results/reproduce/team/agents/agent1.py). Tìm đường với Manhattan, lưu đường đi và lập lại kế hoạch khi lệch vị trí hoặc đổi mục tiêu. | Xây dựng baseline, đánh giá ảnh hưởng của trượt trên [ba bản đồ gốc](results/agent1/eval_slip02.json) và [mười bản đồ bổ sung](results/agent1/custom_slip_comparison.json). | [91c0746](https://github.com/Charlotte4306/smart-warehouse-ai/commit/91c07468876f246fd465a9f748d85e927a345b50) |
| Bùi Thị Thanh Hường · 24020155 | [Agent 2 — MDP](results/reproduce/team/agents/agent2.py). Mô hình hóa chuyển động ngẫu nhiên và tính chính sách theo số bước còn lại bằng Value Iteration hữu hạn. | Đánh giá [cấu hình chuẩn](results/agent2/eval_slip02.json) và [khả năng xử lý trượt](results/agent2/custom_slip_comparison.json). | [399a6b5](https://github.com/Charlotte4306/smart-warehouse-ai/commit/399a6b521679df318b922db32f118d1486e88c25), [d795ba0](https://github.com/Charlotte4306/smart-warehouse-ai/commit/d795ba0117478f60c388c275194ec8cad2ae5870) |
| Lê Thị Nhung · 24020261 | [Agent 3 — Q-learning](results/reproduce/team/agents/agent3.py). Mô phỏng chuyển động, huấn luyện bảng Q với Exploring Starts và chọn hành động theo trạng thái quan sát. Xây dựng [công cụ đánh giá bản đồ bổ sung](results/reproduce/team/scripts/evaluate_custom.py). | Ghi [cấu hình huấn luyện](results/agent3/training_metadata.json), đánh giá [cấu hình chuẩn](results/agent3/eval_slip02.json) và [các mức trượt](results/agent3/custom_slip_comparison.json). Đối chiếu [Q-learning gốc và cải tiến](results/agent3/comparison.csv). | [025e8a7](https://github.com/Charlotte4306/smart-warehouse-ai/commit/025e8a77c58f8e90aaf5085ac9b34fb11c65271d), [37b8dda](https://github.com/Charlotte4306/smart-warehouse-ai/commit/37b8dda926a35d67c88eb35ee2650339c3bab5cf) |

## Kiểm thử chéo

| Thuật toán | Người kiểm thử | Nội dung kiểm tra | Minh chứng | Commit |
|---|---|---|---|---|
| A* | Lê Thị Nhung | Dùng BFS đối chiếu đường ngắn nhất, kiểm tra đổi mục tiêu, mất đường, trượt vào ngõ cụt và va biên. | [7 test](results/reproduce/team/tests/test_astar_by_member3.py) · [Biên bản](results/reviews/review_agent1.md) | [76fd4b4](https://github.com/Charlotte4306/smart-warehouse-ai/commit/76fd4b4451f9c9853b761d2b7a0a348b63bc52f3) |
| MDP | Tôn Anh Thư | Đối chiếu mô hình với engine, quyết định ở bước cuối, trượt cực hạn, tính tái lập và giới hạn thời gian. | [9 test](results/reproduce/team/tests/test_vi_by_member1.py) · [Biên bản](results/reviews/review_agent2.md) | [d41b4c6](https://github.com/Charlotte4306/smart-warehouse-ai/commit/d41b4c6043470122fc0971251b59b5d35af76a59) |
| Q-learning | Bùi Thị Thanh Hường | Giới hạn bước huấn luyện, bảng Q khi đánh giá, reset, thứ tự nhận và giao hàng, bản đồ sát giới hạn. | [6 test](results/reproduce/team/tests/test_pi_by_member2.py) · [Biên bản](results/reviews/review_agent3.md) | [f5c73df](https://github.com/Charlotte4306/smart-warehouse-ai/commit/f5c73df9390df5e2b92d2421beaf6983903b0532) |
