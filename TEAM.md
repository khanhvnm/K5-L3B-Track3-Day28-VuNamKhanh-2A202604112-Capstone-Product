# Thành viên và phân công · Day 28 Track 3

- Tên nhóm: Vũ Nam Khánh (bài cá nhân, giảng viên đã xác nhận; một người giữ mọi vai P1–P5)
- Mã nhóm (ghi giống hệt trong `TEAM.txt`): VUNAMKHANH
- MSHV đầy đủ: **2A202604112**. Cột MSHV bên dưới bỏ chữ A vì `run.py` chỉ nhận chữ số; cả ba dòng là cùng một người.

| Họ và tên | MSHV | Vai | Phần việc |
| --- | --- | --- | --- |
| Vũ Nam Khánh | 2202604112 | P1 (kiêm P3) | CP1 contract test, CP3 quy lỗi |
| Vũ Nam Khánh | 2202604112 | P2 (kiêm P5) | CP0, CP2 đo trọn chuỗi, CP4 so có cặp, CP5 cổng sẵn sàng, CP6 hồ sơ và demo |
| Vũ Nam Khánh | 2202604112 | P4 | CP4 sửa B1–B5 trong `product/` |

| Mã | Vai | Dẫn chặng | Việc chính |
| --- | --- | --- | --- |
| P1 | Trưởng hợp đồng | CP1 (15–55′) | `starter/contracts.py`; mỗi ranh giới có ca đúng, thiếu, độc |
| P2 | Trưởng đo | CP2, CP4 so cặp | `starter/full_chain.py`, `starter/compare.py`; mọi số có k, n, CI |
| P3 | Trưởng quy lỗi | CP3 (90–125′) | `starter/attribution.py`; bảng nhãn trước/sau, lý do chọn chỗ sửa |
| P4 | Trưởng sửa sản phẩm | CP4 (125–170′) | `product/*.py`; mỗi lỗi một commit, chạy lại `all` sau mỗi lỗi |
| P5 | Trưởng hồ sơ và demo, điều phối | CP0, CP5, CP6 | `starter/readiness.py`, `READINESS.md`, `DEMO_SCRIPT.md`; giữ giờ và tag |

Nhóm 4 người: P2 kiêm P5. Nhóm 3 người: P1 kiêm P3, P2 kiêm P5. Ở CP4, cả nhóm cùng đọc bảng quy lỗi; P4 sửa, một người khác đọc lại diff trước khi commit.

Điền tệp này trước phút 15. Cột MSHV chỉ ghi chữ số: `submit-check` dùng nó để tìm `submission/INDIVIDUAL/<MSHV>.md` của từng người, và chữ số cuối chọn lát cắt phân tích cá nhân.
