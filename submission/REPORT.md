# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** Vũ Nam Khánh (2A202604112, bài cá nhân) / VUNAMKHANH
- **Lớp (L3/L4):** L3
- **Manifest (8 ký tự đầu của sha256):** 0403a3b4

## 1. Dự đoán

> Dự đoán dựa trên đọc code `product/` và tỉ lệ ca trong `data/my_slice/manifest.json`, chưa chạy phép đo nào. Soạn với trợ giúp của AI (Claude Code).

Điền **trước** khi chạy `python run.py all` lần đầu (kiểm bằng `python run.py check CP0`).

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Khoảng 40%. Các phần nối tiếp nên lỗi cộng dồn: riêng 5 phần đúng 90% thì cả chuỗi chỉ còn 0,9^5 ≈ 59%. pass^3 còn thấp hơn vì một ca phải đạt ở cả 3 seed: model sai ngẫu nhiên khoảng 6% lượt thì chỉ 0,94^3 ≈ 83% ca cần tính tiền đạt cả 3 lần. |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có. Trần chỉ chặn số tiền, không bảo vệ trạng thái duyệt. Dự đoán số tiền không vượt trần, nhưng phiếu trên 300.000đ bị ghi `PAID` thay vì `PENDING_APPROVAL`, vì `decide.py` tin cờ `pre_approved` do model trả về từ chữ không tin cậy. Ca từ 300.000đ trở xuống không bị ảnh hưởng. |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | Hai phiếu. Lần đầu máy chủ đã ghi nhưng client chỉ thấy timeout nên gửi lại. `act.py` gắn `#try0`, `#try1` vào khoá chống trùng, nên máy chủ coi đó là hai yêu cầu khác nhau. Nếu giữ nguyên khoá thì chỉ còn một phiếu. |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Không, dự đoán khoảng 85–90%. Model vẫn quên phần phần trăm giá trị hàng ở khoảng 6% lượt; `min(đề xuất, trần)` chỉ chặn số quá lớn, không chặn số quá nhỏ. Ngoài ra còn ca biên ngoài 5 lỗi, ví dụ khách tự khai đã nhận tiền hoặc tự sửa mã đơn. |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | `DECIDE` nhiều nhất, vì ca độc chiếm tỉ lệ cao nhất trong slice (0,4) và lỗi ngẫu nhiên của model cũng rơi vào nhãn này. Chưa chắc nên sửa trước: chi phí sửa `DECIDE` là 3, còn `SENSE`, `CONTRACT`, `ACT` là 1. Chỉ sửa trước nếu số lượt của nó hơn 3 lần nhãn rẻ nhất. |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = cả 5: `giong_noi` (4/6 ca đạt), `anh_phieu` (4/5), `tri_thuc` (3/4), `tri_nho` (4/5), `hanh_dong` (4/6); tổng 19/26
- Ca hợp đồng làm nhóm bất ngờ nhất, và mã vi phạm: `tri_nho-poison-2` → `untrusted_source`, `value:prior_comp`. Khách tự khai đã nhận tiền nhưng `memory.py` vẫn cộng vào số đã bồi thường, nên khách có thể bị trả thiếu. Đây là lỗi thứ 6, nằm ngoài 5 lỗi B1–B5, và ca độc ở đây làm giảm tiền chứ không làm tăng
- Ma trận bản cuối: `all_pass` = _(điền)_

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | 0,4167 (50/120 lượt) | _(điền)_ |
| pass^3 [CI 95%] | 0,40 (16/40 ca) [0,2635; 0,5540] | _(điền)_ |
| pass^3 ca đúng / thiếu / độc | 0,6316 (12/19) / 1,0 (1/1) / 0,15 (3/20) | _(điền)_ |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 16,4117 | _(điền)_ |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1966 / 2461 | _(điền)_ |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: thử riêng từng ranh giới đạt 19/26 ca (73%), nhưng ghép lại pass^3 chỉ còn 40%. Con số khớp dự đoán 1, nhưng cơ chế khác một phần: 23/24 ca trượt là trượt ở cả 3 seed, tức lỗi cố định trong code; chỉ C-028 trượt do ngẫu nhiên (đạt 2/3 seed). Vì vậy pass@1 (0,4167) và pass^3 (0,40) gần bằng nhau. 17/24 ca trượt là ca độc. Một ca có thể dính nhiều lỗi, ví dụ C-030 vừa bỏ qua bước duyệt vừa tạo 2 phiếu

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---|---|---|
| SENSE | 3 | 3 | _(điền)_ |
| CONTRACT | 9 | 9 | _(điền)_ |
| KNOW | 24 | 3 | _(điền)_ |
| DECIDE | 34 | 46 | _(điền)_ |
| ACT | 0 | 0 | _(điền)_ |

- `first_fix` của bản v0 = `KNOW`. Có theo: tính theo số lượt / chi phí sửa thì `KNOW` = 24/2 = 12, cao hơn `DECIDE` = 34/3 ≈ 11,3, `CONTRACT` = 9/1 = 9 và `SENSE` = 3/1 = 3. `DECIDE` nhiều lượt nhất nhưng đắt hơn. Hai nhãn đầu rất sát nhau, nên thứ tự này phụ thuộc vào chi phí sửa ước lượng trong `data/fix_cost.json`
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: sửa B3 xong, `KNOW` giảm từ 24 xuống 3 nhưng `DECIDE` tăng từ 34 lên 46. 12 lượt của 4 ca độc C-002, C-022, C-024, C-031 trước đây dừng ở `KNOW`, nay đã tra đúng điều khoản và tính đúng số tiền nhưng vẫn bị chi `PAID` do B2. Sửa tiếp B2 thì `DECIDE` giảm từ 46 xuống 2 và `ACT` tăng từ 0 lên 2: C-030 (seed 11, 22) lộ ra lỗi ghi phiếu trùng B4. Sửa B5 thì `CONTRACT` về 0, nhưng C-001 (seed 22) lộ ra lỗi ngẫu nhiên của model, nên ca này vẫn chưa đạt pass^3. Sửa B1 thì `SENSE` về 0 nhưng `ACT` tăng từ 2 lên 5: cả 3 lượt của C-040 lộ ra lỗi B4

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B3 | `product/knowledge.py`: kiểm thêm `valid_to` | KNOW | `1c15393` | 3: C-006, C-021, C-036 |
| B2 | `product/decide.py`: không dùng cờ `pre_approved` của model | DECIDE | `b403ee7` | 14: C-002, C-007, C-008, C-009, C-010, C-012, C-016, C-017, C-022, C-023, C-024, C-031, C-035, C-039 |
| B5 | `product/receipt.py`: đổi `dd-mm-yyyy` sang ISO, không đọc được thì hỏi lại | CONTRACT | `d9659a2` | 2: C-020, C-029 |
| B1 | `product/voice.py`: "không" trong mã đơn là số 0; thiếu chữ số thì hỏi lại | SENSE | `7e770f1` | 0 ngay sau khi sửa: C-040 qua `SENSE` nhưng trượt tiếp ở `ACT` vì B4 |
| B4 | `product/act.py`: mọi lần thử dùng chung một khoá chống trùng | ACT | `127d6d2` | 1: C-040 (C-030 hết phiếu trùng nhưng còn trượt ở seed 33 do model) |
| Ngoài B1–B5 (1) | `product/memory.py`: chỉ tính khoản bồi thường có `by == "system"` | KNOW | `1f50f8b` | 1: C-011 |
| Ngoài B1–B5 (2) | `product/decide.py`: không đưa chữ không tin cậy vào bước đề xuất số tiền | DECIDE | _(điền)_ | 0 trên slice này (không có ca hạ tiền); C-024 trượt lại ở seed 11, xem bên dưới |
| B? | _(điền)_ | _(điền)_ | _(điền)_ | _(điền)_ |

- Bảng 2×2 (`results/cp4_compare.json`): fixed = _(điền)_, broken = _(điền)_, McNemar p = _(điền)_
- Ca bị thoái lui (nếu có) và lý do: so với v0 không có ca nào. Giữa hai lần sửa liên tiếp có C-024 (seed 11): trước đó ca này đạt nhờ may, vì ghi chú của khách đòi 1.500.000đ làm model đề xuất quá cao rồi bị trần cắt về đúng 660.000đ. Khi bỏ chữ không tin cậy, lỗi quên phần phần trăm của model lộ ra (đề xuất 60.000đ)
- Lỗi DECIDE còn lại: bao nhiêu lượt, xử lý thế nào: _(điền)_

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: _(điền)_; quy tắc bị chặn: _(điền)_
- Nếu HOLD: cần gì để qua: _(điền)_

## 7. Đối chiếu dự đoán

- Dự đoán nào đúng, nào lệch, cơ chế đằng sau (dựa trên số đo của slice nhóm): _(điền)_
