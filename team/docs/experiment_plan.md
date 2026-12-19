# Kế hoạch so sánh ba tác tử

## Câu hỏi

Trong giới hạn 100 bước, phương pháp nào giao hàng đúng hạn thường xuyên nhất? Khi số lượt thành công tương đương, so sánh reward trung bình và số bước trên cùng bộ bản đồ và seed.

## Thiết kế

- Chạy độc lập A*, Value Iteration và Q-learning trên ba bản đồ gốc và [10 bản đồ bổ sung](../maps/README.md). Báo cáo riêng hai bộ để các bản đồ khó không làm thay đổi điểm bộ gốc.
- Mỗi cặp bản đồ và xác suất trượt (0, 0.2, 0.4) dùng 10 seed môi trường từ 0 đến 9. Mỗi tác tử có 90 lượt gốc và 300 lượt bổ sung. Tổng cộng 1.170 lượt.
- Khởi tạo tác tử mới cho từng lượt. Robot bắt đầu tại S, lấy hàng tại P rồi giao tại G. Giữ nguyên luật thưởng của môi trường trong cả lập kế hoạch, huấn luyện và đánh giá.
- Q-learning dùng seed huấn luyện 42, 6.000 episode mỗi lần reset. Exploring Starts chỉ thay đổi điểm bắt đầu trong mô phỏng huấn luyện. Bảng Q giữ nguyên trong đánh giá.

## Cách đọc kết quả

Tỷ lệ thành công bằng số lượt giao đúng hạn chia cho tổng số lượt. Reward và số bước trung bình tính trên mọi lượt, kể cả timeout. Cột cuối chỉ tính bước của lượt thành công và để trống khi không có lượt nào thành công. Tính từ từng lượt và làm tròn cuối cùng, ba chữ số thập phân cho reward và hai cho số bước.

Xem [lệnh tái lập](../README.md), [bảng tổng hợp](../results/summary.csv) và [nhận xét](agent_comparison.md). Đối chiếu riêng Q-learning gốc và bản cải tiến bằng cùng bản đồ, slip và seed. Các số đo huấn luyện trong [metadata](../results/agent3/training_metadata.json) được thu riêng trên bộ gốc.

Mỗi mức trượt chỉ có 10 seed trên mỗi bản đồ và một seed huấn luyện cố định. Chênh lệch nhỏ có thể thay đổi với seed khác. Thử nghiệm này chưa đánh giá khả năng tổng quát sang kích thước hoặc ngân sách bước khác.
