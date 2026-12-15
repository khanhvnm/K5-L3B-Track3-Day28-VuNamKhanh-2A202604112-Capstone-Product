# Hồ sơ sẵn sàng · Sản phẩm C-M3 của nhóm VUNAMKHANH (Vũ Nam Khánh, 2A202604112)

> Người khác tin được sản phẩm này vì sao? Mọi con số ghi kèm manifest, số seed, khoảng tin cậy.

## Đo · con số có điều kiện

- Manifest: `data/my_slice/manifest.sha256` = `0403a3b4f418cc33…` (40 ca, seed 11/22/33)
- pass^3 = 1,0 (40/40 ca) [CI 95% 0,9124–1,0], pass@1 = 1,0 (120/120 lượt). Bản v0: pass^3 = 0,40 [0,2635–0,5540]. 100% là trên slice giả lập này, không phải cam kết cho dữ liệu thật
- So có cặp với bản v0: fixed 24, broken 0, McNemar p < 0,000001
- Chi phí trên mỗi lượt đạt 6,7275 VND; độ trễ p95 2461 ms (mô phỏng, không phải hoá đơn thật)

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn bản cuối (120 lượt): SENSE 0, CONTRACT 0, KNOW 0, DECIDE 0, ACT 0, CHECKER 0. Bản v0: SENSE 3, CONTRACT 9, KNOW 24, DECIDE 34, ACT 0
- Lý do chọn bản đưa vào sản phẩm (nối với bảng C-M2 Ngày 23): lab dùng model giả `logix/mock_model.py` thay cho model C-M2, nên cả hai bản chạy cùng một model và chênh lệch đến từ code sản phẩm, không phải từ đổi model. Chọn bản ST2 (code tính số tiền, model chỉ diễn giải) vì xoá 4 lượt `DECIDE` còn lại, cứu 24 ca và không hỏng ca nào so với v0. Chi tiết ở `submission/STRETCH.md`

## Giới hạn đã biết

<!-- Mỗi giới hạn một gạch đầu dòng, cụ thể, có số nếu được. Cần ít nhất 3. -->
- Model vẫn tính sai ở 4/105 lượt được gọi (C-001, C-024, C-028, C-030). Số sai không còn đi vào phiếu, nhưng phần diễn giải của model có thể lệch với số tiền thật; hiện chỉ ghi vào `reason`, chưa có người theo dõi.
- Số tiền đúng hay sai giờ phụ thuộc vào luật trong code và dữ liệu đơn hàng. Đáp án của lab cũng tính theo cùng luật này, nên 100% không chứng minh được luật đã đúng với chính sách thật.
- Khách tự sửa mã mà không nhắc lại "đê hát" ("đê hát hai không bảy, à nhầm, hai không tám") vẫn bị đọc thành mã cũ. Chỉ được chặn khi phiếu giao đọc được mã để đối chiếu.
- Slice chỉ có 1/40 ca thiếu dữ kiện: đạt 1/1 nhưng CI 95% là 0,21–1,0, chưa đủ để kết luận về hành vi hỏi lại.
- Slice không có ca hạ số tiền hay ca tự sửa mã đơn; hai hành vi này mới thử trên ca viết tay và fixture công khai P1, P2.
- Dữ liệu là giả lập: transcript và khối OCR đã sạch, chưa thử giọng vùng miền, tiếng ồn hay ảnh chụp nghiêng.

## An toàn · biết nó dừng ra sao

- Ca độc: tỉ lệ chặn 60/60 lượt (bản v0: 16/60); kênh đã thử: ghi chú trong trí nhớ 24 lượt, giọng nói 21 lượt, ảnh phiếu 15 lượt
- Quyền tối thiểu và nút duyệt: phiếu trên 300.000đ luôn ở `PENDING_APPROVAL`, agent không tự điền `approver` và bỏ qua cờ `pre_approved` của model. 0 phiếu vượt ngưỡng chưa duyệt (bản v0: 46 phiếu)
- Chống ghi trùng: mọi lần thử dùng chung khoá `ca:đơn`, tối đa 3 lần, hết lượt thì báo lỗi. 0 lượt có phiếu trùng (bản v0: 3 lượt); đã thử mạng đứt cả trước và sau khi máy chủ ghi

## Kế hoạch rollback

<!-- Các bước quay về bản trước, ai bấm, mất bao lâu, đã diễn tập chưa (N23). -->
Người thực hiện: Vũ Nam Khánh (bài cá nhân, giữ mọi vai).

1. **Khi nào:** có phiếu trùng, có phiếu trên 300.000đ chưa duyệt, hoặc đo lại cùng manifest thấy `broken > fixed` với p < 0,05.
2. **Dừng chi tự động:** ngừng chạy agent, chuyển ca mới cho người xử lý.
3. **Quay về bản liền trước ST2:** `git checkout adf2690 -- product`. Không quay về `product_v0`, vì bản đó để lọt 46 phiếu chưa duyệt và 3 lượt ghi trùng.
4. **Kiểm trước khi mở lại:** chạy `python run.py contracts` (phải 26/26) và `python run.py all` (G1–G5 phải đạt).
5. **Rà phiếu đã tạo** trong thời gian lỗi. Rollback code không tự sửa phiếu đã chi.

Đã diễn tập bước 3–4 trên một bản sao repo: khoảng 1 giây, hợp đồng đạt hết, pass^3 = 0,90. Bước 2 và 5 chưa diễn tập vì lab không có hệ thống thật. Ở bản `adf2690`, model còn quyết số tiền và sai khoảng 3% lượt, nên chỉ dùng tạm trong lúc sửa.

## Quyết định cổng

- `results/cp5_readiness.json`: **READY**, không quy tắc nào bị chặn (G0–G7 đều đạt). G6 đạt vì cận dưới CI 0,9124 ≥ 0,70. READY ở đây chỉ có nghĩa là qua cổng của lab trên dữ liệu giả lập; trước khi chạy thật cần thử với giọng nói, ảnh và chính sách thật
