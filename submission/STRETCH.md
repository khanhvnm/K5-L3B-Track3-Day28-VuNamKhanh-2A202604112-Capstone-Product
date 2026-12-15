# Phần mở rộng · ST2: code tính tiền, model chỉ diễn giải

- **Người làm:** Vũ Nam Khánh, 2A202604112 (bài cá nhân, mã nhóm VUNAMKHANH)
- **Manifest:** `0403a3b4`, 40 ca × seed 11/22/33
- **Chạy lại:** `python stretch/st2_compare.py` (ghi `stretch/st2_results.json`)

## Vấn đề

Sau CP4 còn 4/120 lượt `DECIDE`: model quên phần phần trăm giá trị hàng nên đề xuất quá thấp. `min(đề xuất, trần)` chỉ chặn số quá cao. Ở C-024 và C-030, số tiền tụt xuống dưới 300.000đ, nên phiếu đáng lẽ phải chờ duyệt lại được chi thẳng.

## Thay đổi

Trong `product/decide.py`, số tiền = mức được hưởng theo điều khoản − phần hệ thống đã bồi thường, do code tính. Model vẫn được gọi, nhưng đề xuất của nó chỉ được lưu để đối chiếu. Nếu lệch với số code tính, chỗ lệch được ghi vào `reason`. Bản trước ST2 giữ ở `stretch/st2_before/decide.py` để so sánh.

## Kết quả trên slice của nhóm

| | Trước ST2 | Sau ST2 |
|---|---|---|
| Nhãn `DECIDE` | 4 | 0 |
| Các nhãn khác | 0 | 0 |
| pass@1 | 0,9667 | 1,0 |
| pass^3 [CI 95%] | 0,90 [0,7695; 0,9604] | 1,0 [0,9124; 1,0] |
| Tổng chi phí (VND, mô phỏng) | 807,3 | 807,3 |
| `cost_per_solved_vnd` | 6,9595 | 6,7275 (−3,3%) |

Tổng chi phí không đổi vì số lần gọi model giữ nguyên. Chi phí trên mỗi lượt đạt giảm vì có thêm 4 lượt đạt.

## So có cặp với bản trước ST2

| Slice | Cứu | Hỏng | McNemar p |
|---|---|---|---|
| Slice của nhóm | 4 | 0 | 0,125 |
| P1 (công khai) | 6 | 0 | 0,03125 |
| P2 (công khai) | 5 | 0 | 0,0625 |
| Gộp 120 ca | 15 | 0 | 0,000061 |

Riêng slice của nhóm **chưa có ý nghĩa thống kê**, vì chỉ có 4 cặp lệch: kể cả khi cả 4 đều được cứu, p nhỏ nhất vẫn là 0,125. Gộp thêm P1 và P2 thì bằng chứng mới đủ mạnh.

## Khi nào để model quyết số, khi nào không

- **Không để model quyết** khi có công thức rõ ràng và dữ liệu đầy đủ, hoặc khi số đó quyết định việc chi tiền hay bước duyệt. Ở đây code đúng mọi lần, còn model sai 4/105 lượt được gọi, và một lần sai có thể bỏ qua luôn người duyệt.
- **Có thể để model đề xuất** khi không viết được thành công thức, ví dụ ước lượng mức hư hại từ mô tả hay ảnh. Khi đó cần chặn cả cận trên lẫn cận dưới, và để người duyệt ca nằm ngoài khoảng.
- **Model vẫn có ích** ở phần diễn giải cho khách và khi đối chiếu: chỗ lệch giữa hai số là tín hiệu để kiểm tra.

## Giới hạn

Đáp án của lab dùng cùng công thức với code (`logix.world.entitlement`), nên pass^3 = 1,0 cho thấy code làm đúng luật đã cho, không chứng minh luật đúng với chính sách thật. Model ở đây là model giả; tỉ lệ sai của model thật có thể khác.
