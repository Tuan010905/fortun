# Danh sách cần chuyên gia Tử Vi kiểm duyệt

Engine đã được đối chiếu tự động với thư viện mã nguồn mở `lasotuvi` trên **3.000 lá số ngẫu nhiên**:
cung Mệnh, 14 chính tinh, Cục, Tuần/Triệt và gần như toàn bộ phụ tinh **khớp 100%**.
Lịch âm khớp thuật toán Hồ Ngọc Đức cho 73.000 ngày (1901–2099).

Các điểm dưới đây là **khác biệt giữa các nguồn** hoặc **nội dung do AI soạn** — cần người có chuyên môn chốt.

## 1. Điểm an sao khác giữa các nguồn

| Mục | Engine đang dùng | lasotuvi | Ghi chú |
|---|---|---|---|
| Thiên Khôi/Việt năm Đinh, Mậu, Canh, Nhâm | Đinh Hợi/Dậu · Mậu Sửu/Mùi · Canh Ngọ/Dần · Nhâm Mão/Tị | Đinh Dậu/Hợi · Mậu Mùi/Sửu · Canh Mùi/Sửu · Nhâm Tị/Mão | Engine theo câu "Giáp Mậu ngưu dương, Canh Tân mã hổ" |
| Phá Toái | Tý Ngọ Mão Dậu → Tị; Dần Thân Tị Hợi → Dậu | ngược lại | Engine theo bảng phổ biến của Trung Hoa |
| Hỏa/Linh tuổi Tị Dậu Sửu | Hỏa khởi Mão, Linh khởi Tuất | Hỏa Tuất, Linh Mão | |
| Thai / Dưỡng (vòng Tràng Sinh) | Tuyệt → Thai → Dưỡng → Tràng Sinh | đảo Thai/Dưỡng | Nghi lỗi ở lasotuvi |
| Thiên Giải | Thân là tháng Giêng, đếm thuận mỗi tháng 1 cung | mỗi tháng 2 cung (theo cụ Thiên Lương) | Cần chốt |
| Tứ Hóa năm Canh | Nam phái: Âm Khoa, Đồng Kỵ | Thiên Lương: Đồng Khoa, Âm Kỵ | Người dùng chọn được phái |
| Tứ Hóa năm Nhâm | Thiên Phủ Khoa | Thiên Phủ Khoa | Trung Châu dùng Tả Phù |
| Tiểu vận | Nam thuận, Nữ nghịch | giống | |
| Đẩu Quân / lưu nguyệt | Từ Thái Tuế năm xem đếm nghịch đến tháng sinh, thuận đến giờ sinh = tháng Giêng | — | |

## 2. Bảng Miếu/Vượng/Đắc/Bình/Hãm
File `backend/tuvi/stars.py` → `_BRIGHT_RAW`. Bảng 14 chính tinh + Xương Khúc, Kình Đà, Hỏa Linh, Không Kiếp
soạn theo trí nhớ từ Thái Thứ Lang — **cần đối chiếu sách gốc**.

## 3. Kho kiến thức (bản nháp)
- `backend/tuvi/knowledge/chinh_tinh.yaml` — 14 chính tinh × 9 lĩnh vực
- `backend/tuvi/knowledge/cung_phu_tinh.yaml` — 12 cung, ~55 phụ tinh, Tứ Hóa
- `backend/tuvi/knowledge/to_hop.yaml` — 24 tổ hợp chính tinh đồng cung
- `backend/tuvi/knowledge/chinh_tinh_mo_rong.yaml` — tính cách, nghề hợp, sức khỏe, hình mẫu phối ngẫu
- `backend/tuvi/knowledge/phu_tinh_linh_vuc.yaml` — tác động ~50 phụ tinh theo 9 lĩnh vực
- `backend/tuvi/narrative.py` — luật ghép câu "vì … nên …" (Thân cư, Tuần/Triệt tiền–hậu vận, phu thê sớm/muộn…)
- `backend/tuvi/patterns.py` — 43 cách cục (điều kiện + ý nghĩa)
- **`backend/tuvi/knowledge/to_hop_sau.yaml` — 159 luật tổ hợp sâu cho cả 12 cung.**
  Đây là nơi chuyên gia nên bổ sung nhiều nhất: mỗi luật gồm điều kiện (sao, độ sáng, Tứ Hóa, tam phương,
  Tuần/Triệt, giới tính) + lời luận + lời luận theo hoàn cảnh. Cú pháp mô tả ở đầu file; chạy
  `.venv/bin/python -m pytest tests/test_combos.py` để kiểm tra file sau khi sửa.
- `backend/tuvi/combos.py` — quy tắc tìm "năm có duyên / năm thuận thăng tiến / năm tài chính" theo hoàn cảnh

## 4. Hợp đôi và chọn ngày
- `backend/tuvi/hopdoi.py`: điểm cộng/trừ cho ngũ hợp, tương xung can; tam hợp, lục hợp, lục xung, lục hại chi;
  nạp âm sinh khắc; ý nghĩa "Mệnh A rơi vào cung X của B"; nhóm chính tinh bổ trợ nhau; Tứ Hóa giao thoa.
- `backend/tuvi/chonngay.py`: 12 thần Hoàng đạo/Hắc đạo theo tháng âm; 12 Trực theo tiết khí; Tam Nương
  (3, 7, 13, 18, 22, 27), Nguyệt Kỵ (5, 14, 23); bảng Trực tốt/xấu cho từng việc (`PURPOSES`);
  trọng số giữa lịch truyền thống và lá số riêng. Ngày giao tiết được tính lúc 12h trưa nên có thể lệch 1 ngày
  khi tiết rơi vào buổi chiều tối.

- `backend/tuvi/today.py`: hướng Hỷ thần / Tài thần theo can ngày (`HY_THAN`, `TAI_THAN`) lấy theo lịch vạn niên
  phổ biến — các nguồn có chỗ khác nhau, cần đối chiếu.

- `backend/tuvi/knowledge/cat_toc.yaml` + `cattoc.py` — chọn ngày cắt tóc:
  - Nguồn chính: Ngọc Hạp Ký (玉匣記), mục 小兒剃頭吉日 — đã chép nguyên văn chữ Hán trong file.
  - Bành Tổ bách kỵ "丁不剃頭" — ngày can Đinh không cắt tóc.
  - 4 bảng dân gian VN (Mytour, FPT Shop, VietnamWorks, CellphoneS) **mâu thuẫn ~1/3 số ngày** và lệch với
    Ngọc Hạp Ký ở ngày 7, 16, 25, 29 (sách cổ: tốt; dân gian: xấu) → chỉ dùng làm tín hiệu phụ.
  - Đã loại 1 bài (liệt kê cả "ngày 31"). Cần chuyên gia quyết định có ưu tiên dân gian hiện đại hơn sách cổ không.
  - Trực Trừ cộng nhẹ ("trừ cũ") và các sao dung mạo / dao kéo trên lá số là suy luận của hệ thống, cần duyệt.

## 5. Trọng số điểm số và tín hiệu vận hạn
- `STAR_INFO` (trọng số từng sao) trong `stars.py`
- `forecast.py`: cách cộng điểm năm (Đại vận 35%, Thái Tuế 35%, Tiểu vận 30%)
- `verify.py`: quy tắc "sao lưu vào cung → sự kiện" dùng cho Kiểm chứng quá khứ và Định giờ sinh

Cách tốt nhất để hiệu chỉnh: thu thập 100–300 người dùng thật đồng ý chia sẻ sự kiện đời
(qua tính năng Kiểm chứng), rồi tinh chỉnh trọng số để tăng độ khớp.

## 6. Sao hạn dân gian (Cửu Diệu, 8 hạn, Tam Tai, Kim Lâu, Hoang Ốc, Thái Tuế)
File `backend/tuvi/knowledge/sao_han.yaml` + `backend/tuvi/saohan.py`. Đây là hệ thống dân gian riêng, không thuộc Tử Vi Đẩu Số.
- **Cách tính sao và hạn đã kiểm chứng tự động**: quy tắc đếm tay (sao = tuổi chia 9; hạn = cộng 2 chữ số tuổi,
  nam khởi Huỳnh Tuyền đếm thuận, nữ khởi Toán Tận đếm nghịch) khớp **71/71** dòng bảng năm 2027 (ngaydep.com)
  và 17/17 dòng bảng 2024 (hellobacsi.com) — `tests/test_saohan.py`. Quy tắc hạn do hệ thống suy ra từ bảng;
  chưa tìm thấy câu phú gốc chép quy tắc này → nhờ chuyên gia xác nhận.
- Nguồn gốc Cửu Diệu: Navagraha Ấn Độ → Trung Hoa đời Đường; bản Đôn Hoàng P.3838 «推九曜行年法» ghi
  Mộc tinh ở tuổi 36, 45, 54 (khớp quy tắc nam). Chưa tìm được nguồn chữ Hán cho 8 hạn (黃泉, 三丘, 五墓…).
- **Tính chất 9 sao — các nguồn lệch nhau** (ghi ở trường `lech` từng sao): tháng kỵ thứ hai của La Hầu
  (tháng Bảy hay tháng Hai), Vân Hán tốt/xấu/trung, Thủy Diệu tốt hay trung, Thái Bạch kỵ nữ hay cả hai.
  Hệ thống chỉ giữ chi tiết có ≥ 2 nguồn trùng nhau.
- Ý nghĩa 8 hạn và mức nặng nhẹ (`nang`) tổng hợp từ Báo Hà Tĩnh, hoatieu.vn — cần duyệt.
- Kim Lâu: «1, 3, 6, 8», cưới xét tuổi cô dâu, làm nhà xét tuổi chủ nhà (Báo Đầu tư). Nguồn gốc sách vở chưa rõ.
- Hoang Ốc: đếm 6 cung (10 tuổi ở Nhất Cát, mỗi chục tiến 1 cung, mỗi năm lẻ tiến 1 cung).
- Tam Tai: cùng quy tắc với tục Samjae (삼재) Hàn Quốc. Chưa ghi tên "Hỏa tai / Thủy tai / Phong tai"
  cho từng năm vì chỉ thấy một nguồn.
- Ngày dâng sao hằng tháng (8, 19, 21, 15, 27, 29, 18, 26, 25) — 3 nguồn trùng nhau. **Không đưa** số nến,
  hướng lạy, màu bài vị vì các nguồn ghi khác nhau.
- Điểm "mức lưu ý" của năm (`_summary` trong saohan.py) và câu đối chiếu với điểm lá số là quy tắc của hệ thống.
