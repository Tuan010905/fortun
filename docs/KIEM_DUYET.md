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
| Đẩu Quân / lưu nguyệt | Từ Thái Tuế năm xem đếm nghịch đến tháng sinh, thuận đến giờ sinh = tháng Giêng | Khởi từ cung Tiểu hạn, đếm như vậy (1 trong 3 cách của Thái Thứ Lang); có người đếm thuận/thuận hoặc lấy thẳng cung Tiểu hạn | Khác phái thật sự. App dùng cách Thái Tuế (khẩu quyết An Đẩu Quân, iztro), mục Vận tháng hiện cả cách Tiểu hạn để đối chiếu. **Cần người am hiểu chốt** |
| Tháng nhuận khi xem vận tháng | Cùng cung với tháng chính | iztro chia đôi: nửa sau tính sang tháng kế | Quy ước, chưa thấy sách cổ nói rõ |
| Điểm từng mảng của tháng, lời luận `knowledge/van_thang.yaml` | Trung bình cung xoay theo tháng và cung gốc cùng tên | — | ForTun tự đặt và tự viết, **chưa ai duyệt** |
| Vận ngày: cung lưu nhật, can chi ngày, Tứ Hóa theo can ngày | Cung tháng đếm thuận theo ngày âm; Tứ Hóa ngày cộng vào điểm | — | So với iztro 1.800 lượt (300 lá số): chỉ lệch ở tháng nhuận, ở vài tháng lịch Việt Nam khác lịch Trung Quốc, và Hóa Khoa ngày Nhâm (khác phái) |
| Lời khuyên từng ngày `knowledge/van_ngay.yaml` (336 câu) | Nghĩa sao đối chiếu mingli.study, airr69.pixnet.net, zhihu 624736952, iztro.com/learn/mutagen | — | Các trang phổ thông, không phải sách gốc; câu khuyên do ForTun viết, **chưa ai duyệt** |
| Mức "nhẹ / vừa / đáng chú ý" của lộc và vướng trong ngày | Đếm số tầng (gốc, năm, tháng) đã sẵn sao cùng loại ở cung đó | — | Theo ý "Kỵ chồng Kỵ"; thang ba mức do ForTun tự đặt |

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
  trọng số giữa lịch truyền thống và lá số riêng. Ngày giao tiết tính trọn vào tháng mới, nên lặp lại trực hôm trước
  (Hiệp Kỷ quyển 4; sửa 26/12/2026, trước đó sai trực ở 17 trên 1.096 ngày của ba năm 2026–2028).
- `knowledge/hop_doi.yaml`: câu cho từng vị trí Mệnh và Tứ Hóa trên lá số của nhau, do ForTun viết. Mức chung một năm = (A + B + người thấp hơn) / 3;
  chỉ gọi là «thuận nhất cho cả hai» khi mức chung từ 55 và cả hai từ 45. Đây là quy ước của dự án.

- `chonngay.HY_THAN`: hướng Hỷ thần theo can ngày, khớp 6tail.cn/calendar/lunar.jishen.html và wannianli.tianqi.com. Bảng Tài thần
  mỗi sách ghi một khác nên từ 28/12/2026 app không hiện hướng này ở bất cứ mục nào.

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
- `verify.py`: Kiểm chứng hỏi «năm nào trong hai năm», so tỉ lệ đúng với đoán bừa (một nửa). Định giờ sinh xếp hạng năm của từng việc trong lá số
  từng giờ, rồi thử đặt các việc vào năm bất kỳ xem có ra ngang thế không; không phân biệt được thì nói rõ.
  Thử với người trả lời bừa: chỉ 2% ra «khớp rõ»; với việc bịa: 42/50 và 38/50 lần ra «chưa phân biệt được».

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

## 7. Thần số học (Pythagoras)
File `backend/tuvi/knowledge/than_so_hoc.yaml` + `backend/tuvi/thansohoc.py`, tab "Thần số học".
- **Hệ chính: David A. Phillips, *The Complete Book of Numerology* (Hay House, 1992)** — nền của thần số học phổ biến
  ở Việt Nam (sách của Lê Đỗ Quỳnh Hương dựa trên sách này). Quy tắc tính đã đối chiếu trực tiếp với văn bản sách và
  **kiểm bằng chính các ví dụ trong sách** (`tests/test_thansohoc.py`): 12 ví dụ số chủ đạo, 14 mũi tên + ví dụ
  "không mũi tên", kim tự tháp của Nữ hoàng Elizabeth II (7-3-10-4 ở tuổi 29-38-47-56), năm cá nhân,
  số tên Abraham / Elizabeth / John, quy tắc chữ Y (Shirley, Lyn).
- Điểm sách nói rõ, hệ thống làm theo (khác nhiều trang mạng): **không có số chủ đạo 1** (tổng 19/28/37/46 → 10);
  **33 không phải số bậc thầy**; cộng tất cả chữ số ngày sinh một lượt (không rút gọn riêng ngày/tháng/năm).
- Điểm hệ thống phải suy luận, cần chuyên gia xác nhận:
  - Tuổi đỉnh 1 của số chủ đạo 10, 11, 22/4 = 26, 25, 32 (sách chỉ nói khoảng 25–34 và công thức 36 − số chủ đạo;
    bảng tra trong sách là hình ảnh, không đọc được).
  - Tên tiếng Việt: bỏ dấu, Đ = D, tính trên **cả họ tên** (cách phổ biến ở VN); Phillips coi trọng tên gọi hằng ngày
    nên hệ thống hiện thêm tên gọi (từ cuối). Số linh hồn giữ 22 nếu tổng đúng 22 (sách chỉ nói tên tiếng Anh không đủ nguyên âm để ra 22).
  - Chữ Y theo quy tắc Phillips (nguyên âm chỉ khi từ không có A, E, I, O, U). Một số trang VN dùng quy tắc
    "Y giữa hai phụ âm" — kết quả thường giống nhau với tên Việt.
  - Tháng cá nhân = năm cá nhân + tháng; ngày cá nhân = tháng cá nhân + ngày (công thức phổ biến, sách không nêu).
- **Lời luận do hệ thống viết lại bằng tiếng Việt** theo ý sách (không chép nguyên văn, tránh vi phạm bản quyền); viết lại toàn bộ ngày 26/12/2026:
  mỗi câu gồm một điều hay gặp và một việc nên làm. Tháng cá nhân (`thang_ca_nhan`) và ngày cá nhân có hai bộ câu riêng;
  đã lược bỏ các khẳng định nặng về bệnh tật/tâm thần sách nêu với một số tổ hợp hiếm.
- Phần phụ **trường phái Hans Decoz** (đường đời rút gọn riêng từng phần, giữ 11/22/33; 4 thử thách; nợ nghiệp 13/14/16/19;
  số thái độ) — kiểm bằng ví dụ của Decoz (12/8/1990 → 3; 22/11/1983 → 9; 15/10/1998 → nợ 16). Lời luận thử thách,
  nợ nghiệp là bản ngắn do hệ thống viết.
- Hợp đôi thần số học theo chương 14 (bổ sung / tương đồng, so mặt phẳng số chủ đạo) — sách không có bảng chấm điểm,
  nên hệ thống **không chấm điểm** mà chỉ mô tả.

## 8. Tarot Rider–Waite–Smith
File `backend/tuvi/tarot.py`; kho: `tarot_waite.yaml` (nguyên văn), `tarot_la.yaml` (tiếng Việt), `tarot_de_hieu.yaml`
(cụm ý lời thường), `tarot.yaml` (trải bài, bảng lặp lại). Ảnh: `web/public/tarot/` (Pamela Colman Smith 1909, Wikimedia Commons, public domain).
- **Nguồn chính: A. E. Waite, *The Pictorial Key to the Tarot* (1910)** — public domain. Nghĩa bói của 78 lá chép
  **nguyên văn tiếng Anh** (trích tự động từ bản số hóa archive.org, đã sửa lỗi OCR: "ruin", "abuse of power",
  "through lawsuit"…). Waite không ghi nghĩa ngược cho Two of Cups — giữ trống.
- Thứ tự lá theo Waite: Sức Mạnh = VIII, Công Lý = XI. Nguyên tố 4 bộ theo Golden Dawn (Gậy Lửa, Cốc Nước, Kiếm Khí, Tiền Đất).
- Trải Celtic Cross 10 lá và bảng "lá cùng bậc xuất hiện nhiều lần" (III §5) dịch sát sách. Hệ thống tự quy ước:
  bảng lặp lại đếm riêng lá xuôi / lá ngược (sách không nói rõ khi lẫn lộn). Bỏ bước chọn "lá chủ" (Significator) như cách đọc hiện đại.
- Lời khuyên (`tarot_khuyen.yaml`) riêng cho lá xuôi và lá ngược. Lá tốt ở vị trí «cản» đọc là cản nhẹ (Waite III §7, lá 2). Trải ba lá khuyên cho cả hiện tại lẫn sắp tới.
- `tarot.yaml` › `sac_thai`: ForTun xếp 156 mặt lá thành thuận (53), lưng chừng (26), khó (77) để nói trải bài nghiêng về đâu. **Cần chuyên gia duyệt.**
- Câu hỏi có chữ về tiền lớn, sức khỏe, pháp lý thì kèm lời nhắc đừng quyết theo lá bài (`tarot._NHAY`).
- **Cần chuyên gia duyệt:** bản dịch nghĩa gốc; **nghĩa hiện đại, lời khuyên, cụm ý lời thường do hệ thống soạn**
  theo đồng thuận cách đọc RWS ngày nay; các mẫu câu ghép theo vị trí; nhận xét tổng thể (nhiều Ẩn chính, nhiều lá ngược…)
  là quy ước hiện đại, không có trong sách Waite.
- Chính Waite viết nghĩa bói của Ẩn chính là "giả tạo và tùy tiện" — trang Tarot nêu rõ đây là công cụ suy ngẫm.

## 9. Bản đồ sao (chiêm tinh phương Tây)
File `backend/tuvi/bandosao.py` (tính toán), `bandosao_luan.py` (luận); kho: `bando_sao.yaml`, `bando_sao_cung.yaml`,
`bando_sao_nha.yaml`, `noi_sinh.yaml`. Số liệu: `backend/tuvi/bang_sao.bin`, rút từ lịch thiên văn NASA JPL DE440s bằng `scripts/dung_bang_sao.py`.
- **Phần tính toán đã kiểm chứng tự động** (`tests/test_bandosao.py`):
  - Vị trí 10 thiên thể khớp **NASA JPL Horizons** (kinh độ hoàng đạo biểu kiến, ecliptic of date) dưới 1″ từ 1950 trở đi;
    năm 1905 Mặt Trăng lệch ~20″ do khác biệt mô hình ΔT lịch sử (không đáng kể với chiêm tinh).
  - Cung Mọc, Thiên đỉnh, 12 đỉnh nhà Placidus khớp **Swiss Ephemeris 2.10** (chuẩn của Astro.com) dưới 5″ trên 300 ca ngẫu nhiên
    (vĩ độ −60°…65°, năm 1901–2099); nút Bắc thật lệch ≤ 52″, nút trung bình ≤ 19″. Cung Mọc còn được kiểm độc lập: độ cao 0°, phía đông.
    (Swiss Ephemeris chỉ dùng để đối chiếu, KHÔNG đưa vào hệ thống vì giấy phép AGPL.)
- **Múi giờ Việt Nam** theo IANA tzdb (dựa trên sách Trần Tiến Bình 2005 và Công báo 1945/1955/1959): miền Nam +8 từ 31/12/1959
  đến 13/6/1975, +9 từ 14/3/1945… Hệ thống tự quy ước: miền Bắc (vĩ độ ≥ 17°) dùng +7 từ 1/7/1955. **Chưa chắc:** miền Bắc
  1947–1955 (vùng Pháp chiếm +8, vùng kháng chiến +7) — giao diện luôn hiện múi giờ đang dùng và cho sửa tay.
- Tọa độ 63 tỉnh lỵ (địa giới trước 2025) và 31 thành phố nước ngoài nhập tay — sai số ~1 km, cần rà lại.
- Cổ điển theo **Ptolemy, Tetrabiblos (bản Ashmand 1822)**: chủ tinh (I.20), vượng địa theo CUNG (I.22), 4 góc chiếu (I.16).
  Sao Thủy ở Song Ngư vừa hãm vừa tù — hệ thống chỉ ghi "hãm".
- **Quy ước hệ thống tự đặt, cần chuyên gia duyệt:** orb góc chiếu (hợp/đối 8°, vuông/tam hợp 7°, lục hợp 5°, +2° với Mặt Trời/Mặt Trăng,
  nút 4°, góc tới ASC/MC tối đa 5°); cân bằng nguyên tố (Mặt Trời, Mặt Trăng, Cung Mọc tính 2 điểm); mặc định nhà Placidus và nút «thật»;
  vùng cực tự chuyển Porphyry.
- **Lời luận** (hành tinh trong 12 cung, trong 12 nhà, góc chiếu, nét thế hệ của 3 hành tinh ngoài) là cách hiểu hiện đại do ForTun biên soạn.
- **Góc chiếu** (`bando_sao_goc.yaml`): câu riêng cho từng cặp hành tinh, đối chiếu Max Heindel, *The Message of the Stars* (1918) và Café Astrology.
  Góc giữa các sao đi chậm xếp sau và ghi rõ là cả lứa tuổi cùng có.
- **Cụm hành tinh:** từ 3 sao cùng cung hoặc cùng nhà, trong đó ít nhất 2 sao từ Mặt Trời tới Sao Thổ (quy ước của dự án).
  Trước đó 72 trên 417 câu về cụm chỉ dựa vào các sao mà cả lứa tuổi cùng có.
- **Nơi sinh phải tự chọn** (27/12/2026), không điền sẵn Hà Nội. Đo 250 người ngẫu nhiên: sinh ở TP.HCM mà tính theo Hà Nội thì 22% sai Cung Mọc,
  60% có ít nhất một hành tinh nằm sai nhà; Đà Nẵng 20% và 68%, Cần Thơ 24% và 60%, Nghệ An 2% và 14%.

## 10. Hỏi AI — định tuyến câu hỏi
`backend/tuvi/knowledge/hoi_dap.yaml` + `backend/tuvi/hoidap.py`.
- Bảng chủ đề → cung chính (theo nghĩa 12 cung) + tam phương tứ chính do engine tính; bộ sao tốt/xấu cho năm then chốt
  lấy đúng bộ engine đang dùng. **Cần chuyên gia duyệt** việc chọn cung cho từng chủ đề (vd học hành: Quan Lộc + Phụ Mẫu;
  kinh doanh: Tài Bạch + Quan Lộc) và bổ sung từ khóa.
- Ngưỡng nhận định sơ bộ do hệ thống đặt: lĩnh vực ≥ 58 và đại vận ≥ 50 → NÊN; lĩnh vực < 45 (hoặc đại vận < 45 và lĩnh vực < 50)
  → CHƯA NÊN VỘI; còn lại → CÓ THỂ NẾU CÓ ĐIỀU KIỆN. Câu hỏi «khi nào» với việc lớn trả lời theo năm then chốt trước.
- Tự kiểm: đối chiếu «sao X tại cung Y» / «cung Y có sao X» với vị trí gốc, lưu năm và các vị trí có trong gói căn cứ.


### 10.1. Hỏi AI về ngày cụ thể / chọn ngày (11/10/2026)
- Nhận ngày trong câu hỏi (xét chữ CÓ dấu để «mai» không lẫn «mãi», «mái», «mai mối», «mai sau»): hôm nay/mai/ngày kia,
  `12/10/2026`, `12/10` (năm gõ thiếu như `206` thì lấy ngày gần nhất), «ngày 20 tháng 11 năm 2026», «ngày 15 tháng 10 âm»,
  «ngày 15» (tháng này, đã qua thì tháng sau), «mùng 5 âm».
- Hỏi «ngày nào…» kèm khoảng: tháng này / tháng sau / tháng 12 / tháng 10 âm / tuần này / tuần sau / N ngày tới;
  không nói khoảng thì lấy 30 ngày tới (tối đa 62 ngày).
- Chấm ngày bằng bộ chọn ngày sẵn có (chonngay.py: Hoàng đạo/Hắc đạo, 12 Trực, Tam Nương, Nguyệt Kỵ + xung/hợp tuổi,
  lưu nhật, Tứ Hóa can ngày, vận tháng). Loại việc suy từ câu hỏi: đầu tư/ký hợp đồng/giao dịch → «Ký hợp đồng, giao dịch»;
  khai trương → «Khai trương»; chuyển nhà, động thổ, cưới hỏi, xuất hành, phỏng vấn tương ứng; không rõ → «Bắt đầu việc quan trọng».
- Tách 2 ý: khả năng thành công do vận năm/đại vận (một ngày không đổi được); ngày đó có hợp để khởi sự không.
- Ngày xấu (dưới 50 điểm, Tam Nương, Nguyệt Kỵ, xung tuổi) → «ket_luan» đổi thành «KHÔNG NÊN LÀM VÀO NGÀY ĐÓ» kèm ngày gần đó tốt hơn,
  vì model nhỏ (qwen2.5:7b) chỉ bám chắc mục kết luận.
- Hệ thống tự in 1 dòng kết luận ở đầu và bảng ngày ở cuối (không để AI chép ngày, đã thấy AI chép sai tên tháng).
- Kiểm tra lịch: sóc tháng 10 âm Bính Ngọ là 9/11/2026 nên rằm = 23/11/2026; 12/10/2026 = mùng 3/9 âm (Tam Nương).
- Lịch sử chat gửi lại bỏ phần bảng ngày, giới hạn 3.800 ký tự/tin (máy chủ nhận tối đa 8.000) — trước đây câu hỏi thứ 2 bị lỗi 422.

### 10.2. Thống nhất điểm ngày giữa «Hôm nay» và «Chọn ngày» (13/10/2026)
- Phát hiện khi rà soát: cùng ngày 19/10/2026 (lá số thử 1990), «Hôm nay» chấm 31 (xấu) nhưng «Chọn ngày» chấm 72 (tốt nhất),
  vì Chọn ngày chỉ tính 25% vận riêng và bỏ qua phần trừ điểm xung tuổi.
- Cách sửa: tách rõ 2 khái niệm — **vận riêng** (điểm ngày theo lá số, tab Hôm nay) và **hợp việc** (lịch truyền thống + vận riêng).
  Vận riêng dùng chung một hàm `personal_day_score`; chiếm 40% trong điểm hợp việc; vận riêng < 40 thì điểm hợp việc bị chặn ở 55,
  không vào «tốt nhất», không được gợi ý «ngày gần đó tốt hơn», và tab Hôm nay không ghi «hợp với việc …».
- Test `test_today_and_picker_agree` kiểm 60 ngày liên tiếp: vận riêng hai tab trùng nhau.
- Các trọng số 40% / ngưỡng 40 / chặn 55 là quy ước của dự án (không có trong sách) — ghi rõ để hiệu chỉnh khi có dữ liệu người dùng.

### 10.3. Cách nói về điểm số
- Cạnh mọi điểm (Hôm nay, Vận hạn, Hợp đôi, Chọn ngày) có dòng: điểm là quy đổi luật truyền thống, không phải xác suất.
- Trang chủ: «có căn cứ» = truy được nguồn sách và luật tính, không phải lời tiên tri chắc chắn.
- Hỏi AI: câu hỏi về tiền/đầu tư/vay mượn, sức khỏe, kiện tụng → hệ thống tự in lời lưu ý cố định ở cuối (`hoidap.caution`);
  luật cho AI cấm viết «chắc chắn thành công», «nhất định gặp may».

### 10.4. AI chạy bằng Gemini miễn phí (13/10/2026)
- Model chính `gemini-3.5-flash-lite` (thử thật: ~4–8 giây/câu, tiếng Việt tốt, bám đúng gói căn cứ). `gemini-2.5-*`
  đã ngừng cho tài khoản mới (lỗi 404); `gemini-3.8-flash` ở gói miễn phí hay báo quá tải (503).
- Lỗi trước khi trả chữ nào (503/429/404…) → thử `gemini-3.1-flash-lite` → Ollama trên máy (nếu đang chạy) → thông báo
  «hết lượt/quá tải». Không bao giờ tự chuyển sang dịch vụ trả phí.
- Họ tên người dùng được thay bằng «bạn» trong mọi dữ liệu gửi cho AI (`hoidap.scrub`), vì gói miễn phí của Google
  dùng nội dung để cải thiện sản phẩm. Bảng ngày do hệ thống in ở máy mình vẫn giữ tên.
- Cấu hình ở `backend/.env` (không lên git): TUVI_AI_PROVIDER, GEMINI_API_KEY, tùy chọn TUVI_AI_MODEL, TUVI_AI_FALLBACK.

### 10.5. Groq — nguồn AI miễn phí thứ hai (15/10/2026)
- Chuỗi: Gemini 3.5 Flash-Lite → Gemini 3.1 Flash-Lite → Groq qwen/qwen3.8-27b → Groq openai/gpt-oss-120b → Ollama trên máy.
- Tài khoản Groq của chủ dự án: mỗi model 8.000 token/phút, 1.000 lượt/ngày; Llama đã bị Groq ngừng (404).
- Thử cùng câu hỏi thật: qwen3.8-27b viết tự nhiên nhất, chép đúng kết luận và điểm của hệ thống; gpt-oss-120b khá nhưng
  có lúc diễn đạt xuôi hơn kết luận; gpt-oss-20b sơ sài. Chữ đầu tiên ~1 giây, xong ~3 giây.
- qwen là model «preview» của Groq (có thể bị thay) — nếu lỗi 404 thì đổi TUVI_GROQ_MODELS trong backend/.env.
- Câu hỏi có gói dữ liệu rất lớn (vd «ngày nào trong tháng») có thể vượt 8.000 token/phút → Groq từ chối, app tự chuyển Ollama.

## 11. Cân lượng (cân xương tính số) và từ điển thuật ngữ (19/10/2026)
- Theo góp ý người dùng thử. Bảng số: `backend/tuvi/knowledge/can_luong.yaml` (60 can chi năm, 12 tháng, 30 ngày, 12 giờ).
- Đối chiếu: suanzhun.net, astrologybazi.com, deeporacle.ai, Bách khoa Baidu (tiếng Trung) và lyso.vn, hocvienlyso.org (tiếng Việt).
  Hai trang tiếng Việt khác ở 5 ô (Giáp Tuất, Kỷ Sửu, Quý Sửu, Quý Hợi, tháng Mười) — các nguồn tiếng Trung độc lập
  thống nhất với nhau → dùng bản tiếng Trung. Ngày 20 có 2 dị bản (1.5 / 1.0) → theo Baidu: 1.5.
- Kiểm tra: ví dụ kinh điển Giáp Tý · tháng Giêng · mùng 1 · giờ Tý = 3 lượng 9 chỉ (test). Tổng luôn trong 2.1–7.1 và có lời giải.
- Năm tính theo năm âm lịch (Tết); sách Trung Quốc có bản lấy mốc Lập Xuân. Tháng nhuận tính như tháng cùng số.
- Lời giải 51 mức: ForTun tóm ý bài ca gốc (bản chung) bằng lời mới, giọng nhẹ hơn — cần chuyên gia duyệt.
- Từ điển: `thuat_ngu.yaml` — 12 cung (ý nghĩa + câu hỏi đời thường) và ~25 khái niệm; hiện ở Tử Vi › Thuật ngữ
  và hộp «Cung … là gì?» đầu mỗi cung.

## 12. Kinh Dịch — Bát tự Hà Lạc và phần «Chốt lại» (23/12/2026)
- Mã: `backend/tuvi/halac.py`; lời: `knowledge/kinh_dich.yaml` (64 quẻ, 384 hào, ForTun viết lại); nguyên văn: `kinh_dich_han.yaml`
  (zh.wikisource 周易; đã kiểm chữ 九/六 của cả 384 hào khớp hình quẻ).
- Nguồn luật: guoxueruanjian, hlcul.com (天地数, 元堂), yi958.com (bảng 元堂 theo 12 giờ, 三至尊, lưu niên), trích Học Năng, Wikipedia tiếng Việt.
- Đã thử lại bằng ví dụ trong nguồn: Cấu/Tiểu Súc, Tiểu Quá→Bác, Dự, Ký Tế→Tấn (đủ 12 mốc tuổi), Đồng Nhân (quẻ từng năm).
- Chỗ nguồn khác nhau, đã chọn: (a) trụ năm/tháng theo tiết khí (bản tiếng Việt ghi «theo âm lịch»); (b) Khảm, Truân, Kiển có hào chủ
  5 hoặc 6: xét tháng lẻ/chẵn (yi958), có nguồn xét Đông chí/Hạ chí; tháng ở đây là tháng tiết khí. Bỏ qua Nguyên khí, Hóa công vì nguồn chưa đủ rõ.
- Sắc thái hào (−2..2) do ForTun chấm theo chữ 吉/凶/吝/厲/无咎 trong hào từ. Cần chuyên gia duyệt.
- «Chốt lại» (`chotlai.py`, `chot_lai.yaml`): cân căn cứ tốt/xấu của từng cung thành một kết luận, kèm năm và lời quẻ.
  Đã bỏ câu Vòng Tràng Sinh, câu năm Thái Tuế và hai câu khuyên chung vì gần như ai cũng nhận được.
- Đo trên 120 lá số ngẫu nhiên: số đoạn mà từ 50% người trở lên cùng nhận giảm từ 22 xuống 2; từ 25% trở lên giảm từ 38 xuống 27; từ 10% trở lên từ 213 xuống 201. Đây là đo độ RIÊNG, không phải độ ĐÚNG.

### Mục Kinh Dịch viết lại cho dễ dùng (29/12/2026)

- Mã: `backend/tuvi/kinhdich.py`; câu chữ: `knowledge/kinh_dich_the.yaml`. Quẻ nói nên làm thế nào, Tử Vi nói nên làm lúc nào: điểm và tháng lấy nguyên từ Vận năm.
- **384 hào xếp vào 16 cách ứng xử** (bước tới, chờ, giữ nhịp, lui...), kèm câu trả lời cho 12 chuyện hay phân vân, chọn theo nghề, tình cảm, tuổi. Cách xếp và mọi câu trả lời do ForTun viết, đã đọc lại đủ 384 hào cạnh nguyên văn. **Cần chuyên gia duyệt.**
- Quẻ bảo làm mà không còn tháng nào hợp thì câu trả lời đổi thành làm phần nhỏ. Chỉ khuyên chờ sang năm khi quẻ năm sau không bảo «chưa nên». Đây là quy ước của dự án.
- Người dưới 19 tuổi mụ chỉ có câu về học hành và giận dỗi; dưới 7 tuổi không có lời khuyên theo năm; người từ 62 tuổi hoặc đã nghỉ hưu hỏi chuyện nhà cửa, con cháu.
- **Lời quẻ ở mục Lá số** («Kinh Dịch nói thêm» trong «Chốt lại») viết lại thành lời thường: thêm câu `nguoi` cho cả 64 quẻ, sửa 62 câu việc, tiền, tình cảm còn bóng gió. Hình ảnh gốc (`y`) chỉ còn ở phần «lời trong sách». **Cần chuyên gia duyệt.**
- Đo trên 400 lá số: cách gặp nhiều nhất chiếm 12%, hai năm liền trùng lời 8%. Đây là đo độ riêng, không phải độ đúng.

## Việc hôm nay, chọn giờ và bảng 12 trực (24/12/2026)

- **Chấm việc:** `chonngay.PURPOSES`, dùng chung cho «Hôm nay», «Chọn ngày», thông báo sáng và Hỏi AI. Từ 65 là nên, dưới 40 là nên chờ.
- **Trực hợp và kỵ:** theo Khâm định Hiệp Kỷ Biện Phương Thư quyển 10–11 (zh.wikisource.org), đối chiếu chogia.vn, docungtamlinh.com.vn, old-lazy.blogspot.com, blogphongthuy.com. Trái nhau thì để trung tính: Chấp (ký kết), Khai và Kiến (cưới hỏi), Mãn (cưới hỏi), Bình (ký kết), Thu (chuyển nhà).
- **Vận giờ:** cung giờ, can giờ khớp thư viện iztro 630/630 giờ thử. Hóa Lộc, Hóa Kỵ khớp 621/630; 9 giờ lệch cùng một người sinh 15/9/1978, hôm lịch Việt Nam và Trung Quốc lệch nhau một ngày.
- **Cần chuyên gia duyệt:** trọng số điểm, mọi câu khuyên trong `viec_ngay.yaml` và `van_ngay.yaml`.

### Ngày kiêng khởi sự, ngày nghỉ và ngày Tết (25/12/2026)

- **Tam Nương, Nguyệt Kỵ:** việc lớn (ký kết, mở hàng, mua món lớn, đi xa, cưới hỏi, động thổ, nhập trạch) không bao giờ được gọi là «nên» và không được hẹn vào những ngày này. Việc nhỏ hằng ngày chỉ trừ điểm nhẹ. Nguồn: tienphong.vn (Nguyệt Kỵ: khai trương, động thổ, ký kết), xemlicham.com (Nguyệt Kỵ: đi xa, đi buôn; Tam Nương: cưới hỏi, khai trương), fptshop.com.vn (Tam Nương). Ngọc Hạp Chính Tông chỉ ghi Tam Nương kỵ cưới gả, các việc khác là tục dân gian về sau.
- **Ngày nghỉ lễ:** Điều 111, 112 Bộ luật Lao động 2019; 24/11 theo Nghị quyết 28/2026/QH16. Tết và Quốc khánh 2027 theo Thông báo 11483/TB-BNV (9/10/2026): Tết nghỉ 4/2–10/2, Quốc khánh 2–3/9. Các năm sau 2027 ước theo luật, khi có thông báo thì thêm vào `ngaynghi.CONG_BO`. Doanh nghiệp tư nhân được tự chọn cách nghỉ Tết nên có thể lệch một ngày.
- **Tục Tết:** mùng 1 tới mùng 3 nhiều nhà kiêng quét nhà; đầu năm kiêng đòi nợ, vay mượn; khai bút đầu xuân. Nguồn: baodautu.vn, baophapluat.vn, znews.vn, lsvn.vn. Không tìm thấy nguồn nói mùng 1 hằng tháng kiêng đòi nợ nên không thêm luật này. Cũng không có nguồn cho việc kiêng động thổ ngày Tết, nên app chỉ nói họ hàng và thợ đều bận.
- **Hướng xuất hành ngày Tết:** chỉ dùng Hỷ thần, vì bảng Tài thần giữa các sách khác nhau.
- **Khai trương dịp Tết:** nhà buôn bán hay «mở hàng lấy ngày» từ mùng 1, mùng 2, còn mở cửa chính thức thường từ mùng 4 tới mùng 6 khi khách và đối tác đi làm lại (vnexpress.net 2691657 và 2710440, vietnamnet.vn 109116, vtcnews.vn ar1003095). Vì vậy ba ngày Tết chỉ gợi ý cho người chọn nghề kinh doanh, kèm lời ghi rõ là mở hàng lấy ngày.
- **Bành Tổ bách kỵ** (nguyên văn: 6tail.cn/calendar/lunar.pengzu.html): 甲不開倉財物耗散 (Giáp không xuất tiền, áp cho mua món lớn), 巳不遠行財物伏藏 (Tỵ không đi xa), 酉不會客醉坐顛狂 (Dậu không hội khách, áp cho gặp khách, nhờ vả), 亥不嫁娶不利新郎 (Hợi không cưới gả). Gặp đúng ngày thì việc ấy không được gọi là «nên», không xếp vào tốt nhất. Câu của ngày Dậu nói về đãi khách say sưa nên không áp cho hẹn hò, chuyện vợ chồng. Coi «mở kho» là «xuất tiền» và «hội khách» là «gặp khách» là cách hiểu của dự án, cần chuyên gia duyệt.
- **Ngày được gọi là tốt nhất hoặc được hẹn tới** (mọi loại việc, `chonngay.hen_duoc`): vận riêng từ 40, không xung tuổi, không phải Tam Nương hay Nguyệt Kỵ với việc lớn, không phải ngày cổ thư dặn tránh đúng việc ấy. Dưới 50 điểm thì không gọi là tốt nhất. Các ngưỡng là quy ước của dự án.
- **Giờ gợi ý:** chỉ nêu giờ làm được việc đó (`chonngay.khung_gio`), không nêu giờ hoàng đạo lúc nửa đêm. Khung giờ là quy ước của dự án.
- **Cắt tóc:** ngày cả bốn bảng dân gian đều kiêng mà Ngọc Hạp Ký không khen thì xếp «nên tránh» (mùng 1, 2, 12, 21, 28).
- **Cần chuyên gia duyệt:** câu khuyên dịp Tết và ngày nghỉ (`van_ngay.yaml`: `tet`, `nghi`, `rieng.ket_hon`; `viec_ngay.yaml`: `tet`, `cuoi_nam`, `khai_xuan`, `nghi`).

## Rà độ chính xác và câu chữ (26–27/12/2026)

- **Lịch:** ngày âm, can chi, trực, giờ hoàng đạo, Hỷ thần khớp thư viện độc lập lunar-javascript ở cả 1.096 ngày 2026–2028. Riêng tên 12 thần hoàng đạo lệch 413 ngày, vì app xét theo tháng âm như lịch Việt phổ biến còn thư viện xét theo tháng tiết khí. **Cần chuyên gia xác nhận.**
- **Năm âm:** từ 1/1 tới trước Tết vẫn tính là năm âm cũ (`nam_am`).
- **Cách cục:** 45 cách trong `patterns.py` và `cach_cuc.yaml`, điều kiện đối chiếu Tử Vi Đẩu Số Toàn Thư quyển 1 và 3 (zh.wikisource.org), Tử Vi Sơn Khiêm, sonchu.vn và một bảng cách cục tiếng Trung. Đã sửa «Kình Đà giáp Mệnh», trước đó khoảng 8% số người bị báo nhầm. Nghĩa và việc nên làm do ForTun viết.
- **Lời khen, cảnh báo khớp điểm:** mảng dưới 45 thì không khen, từ 55 thì không dọa (`forecast.loi_trai`). Trước khi sửa, khoảng 1 trên 5 câu ở «Hôm nay» trái với điểm của chính mảng đó. Hai ngưỡng này là quy ước của dự án.
- **Câu đầu «Hôm nay»:** nêu tên việc và giờ, cùng việc với thông báo sáng (`today.viec_chinh`). Giờ của từng việc giữ nguyên suốt ngày, chỉ việc lỡ giờ mới xếp lại.
- **Câu mơ hồ:** quét bằng danh sách từ sáo tự lập trên 10 người ngẫu nhiên. Tỉ lệ câu dính từ sáo: Thần số học 14% còn 1%, Bản đồ sao 8% còn 2%, Tarot 7,5%, Lá số 8,7% (hơn nửa là chữ «vượng», một thuật ngữ). Đây là đo câu chữ, không phải đo độ đúng.
- **Chưa chứng minh được:** lời đoán đúng ngoài đời hay không. Toàn bộ câu chữ và cách chấm điểm vẫn cần người am hiểu duyệt.

## Ngày giỗ, đồng hạn và lời khuyên theo tuổi (28/12/2026)

- **Ngày giỗ hằng năm:** theo ngày, tháng âm của ngày mất, làm ở tháng chính. Mất vào tháng nhuận thì giỗ ở tháng thường cùng tên. Nguồn: giacngo.vn (post67771, post76652), xemlicham.com, lichamgiadinh.com, amthucgiaotuyet.com. Một số nhà giữ tháng nhuận khi năm ấy lại nhuận đúng tháng đó, app không tính cách này.
- **Mất ngày 30 mà năm ấy tháng chỉ có 29 ngày:** làm ngày 29 (xemlicham.com, lichamgiadinh.com, amthucgiaotuyet.com).
- **Giỗ đầu, giỗ hết mà ở giữa có tháng nhuận:** giacngo.vn (post66456, post53329) đếm đủ 12, 24 tháng nên sớm hơn một tháng; lichamgiadinh.com giữ ngày âm. App ghi theo ngày âm và nêu cả ngày kia.
- **Giỗ làm chiều hôm trước hay đúng ngày:** tiên thường là chiều hôm trước, chính kỵ là đúng ngày mất (lichamgiadinh.com dẫn Phan Kế Bính; giacngo.vn post67771). Mất lúc 23h50 thì giacngo.vn (post71111) tính ngày hôm ấy, có nhà tính sang hôm sau; app để gia đình tự chọn.
- **Đổi ngày âm, dương:** khớp ví dụ của lichamgiadinh.com, cochay.vn. Ngày lễ âm lịch: hoatieu.vn, dienmayxanh.com; rằm tháng Mười là Tết Hạ Nguyên: baophapluat.vn.
- **Đồng hạn** (trẻ chưa vào đại vận đầu): 1 tuổi Mệnh, 2 Tài Bạch, 3 Tật Ách, 4 Phu Thê, 5 Phúc Đức, 6 Quan Lộc, theo Tử Vi Đẩu Số Toàn Thư quyển 2, mục 安童限訣 (zh.wikisource.org). Khớp thư viện iztro ở cả 788 lá số thử.
- **Lời khuyên theo tuổi:** câu cho em bé (viết cho người chăm), người đi học, người từ 62 tuổi, người đã nghỉ hưu do ForTun viết. Mốc tuổi là quy ước của dự án. **Cần người am hiểu duyệt.**
- **Trẻ em:** không luận tiền bạc, yêu đương, công việc cho người dưới 19 tuổi mụ. Hợp đôi, cưới hỏi, hẹn hò chỉ xem cho người đã tròn 18.

## Trang Tết: xông đất, xuất hành, mở hàng, lễ cúng (28/12/2026)

Mã: `backend/tuvi/tet.py`, `xongdat.py`; câu chữ: `knowledge/tet.yaml`. Mọi câu khuyên do ForTun viết, **cần người am hiểu duyệt**.

- **Tuổi xông đất:** so với gia chủ trước, với năm mới sau; tính theo năm sinh âm lịch. Nên tránh ba trường hợp nguồn nào cũng ghi: xung tuổi gia chủ, xung năm mới, đang năm tuổi.
  Còn lại so chi, can, mệnh nạp âm (hợp +1, khắc −1; với gia chủ tính hai phần, với năm mới một phần). Người đang Tam tai không được tính là hợp năm. Trọng số và ngưỡng xếp hạng là quy ước của dự án,
  chỉnh cho khớp bảng của xemlicham.com ở chín tuổi gia chủ đem thử (`tests/test_tet.py`). Nguồn: xemlicham.com/tuoi-xong-dat/2027, dienmayxanh.com (tuoi-xong-dat-2027-1604341), vietnamnet.vn (2246315),
  tuoitre.vn (20260214091718552), baolamdong.vn (423535), wiki.batdongsan.com.vn (788913).
- **Tục xông đất:** từ sau giao thừa tới hết sáng mùng 1; không ai hợp thì gia chủ tự xông, trừ khi gia chủ đang năm tuổi hoặc xung năm; người khác tới trước thì cứ vui vẻ đón; người vui vẻ, thân với nhà
  quan trọng hơn tuổi. App không nêu các điều kiêng về phụ nữ hay người mang thai.
- **Giờ và hướng xuất hành:** hướng chỉ dùng Hỷ thần. Giờ là giờ hoàng đạo không xung tuổi, xếp theo điểm cung giờ; ưu tiên 7h–13h, rồi buổi chiều, 5h–7h là lựa chọn cuối. Giờ mùng 1 năm 2027 khớp
  thegioididong.com (1604205). Thứ tự ưu tiên là quy ước của dự án.
- **Mở hàng Tết Đinh Mùi, các nguồn trái nhau:** xemlicham.com/ngay-tot-dau-nam/2027 xếp mùng 4 đứng đầu và dặn tránh mùng 9; theo Hiệp Kỷ thì mùng 4 là trực Chấp (kỵ mở hàng), mùng 9 là trực Khai (hợp).
  App giữ theo Hiệp Kỷ và nói thẳng chỗ khác nhau này cho người dùng (`tet.yaml: mo_hang_nam`). Mỗi năm phải xem lại mục này. **Cần chuyên gia cho ý kiến.**
- **Ông Công, ông Táo:** 23 tháng Chạp, nhiều nhà cúng trước 12h trưa, cúng sớm từ ngày 20 được. Nguồn: vnexpress.net (4707266), xemlicham.com/cung-ong-cong-ong-tao/2027, baolamdong.vn (423089), tienphong.vn (1710127).
- **Giao thừa, quan Hành khiển:** ngoài trời trước, trong nhà sau. Tên mười hai bộ quan đối chiếu voh.com.vn (511672), fptshop.com.vn (215504), hoanghamobile.com, xemlicham.com/cung-giao-thua/2027, hoatieu.vn (204448),
  quantrimang.com (130070). Năm Ngọ các nguồn ghi khác nhau ở hai tên sau nên app chỉ giữ tên đầu.
- **Tảo mộ cuối năm:** app chọn trong khoảng từ 20 tháng Chạp tới trước ngày về quê; mộ ở quê thì chọn giờ sau khi về tới nơi. Nguồn: voh.com.vn (567829), fptshop.com.vn (208920), sggp.org.vn (725624), vtcnews.vn (522882).
- **Hóa vàng:** app chọn trong mùng 3 tới mùng 5, ưu tiên ngày hoàng đạo và ngày còn được nghỉ. Nguồn: plo.vn (666894), baodautu.vn (d58251), voh.com.vn (513164).
- **Rằm tháng Giêng:** nên cúng đúng ngày, cúng từ ngày 14 được. Nguồn: vnexpress.net (5008222), znews.vn (1530077), vtcnews.vn (d383823).
- **Khai bút:** chỉ gợi ý cho người đi học, vào ngày hợp việc học nhất trong ba ngày Tết. Nguồn: cellphones.com.vn (khai-dau-nam-2027), znews.vn (1628727), voh.com.vn (510417).
- **Vía Thần Tài mùng 10:** chỉ hiện cho người kinh doanh hoặc làm tự do; app nói rõ không nhất thiết phải mua vàng.
- **Kiêng đầu năm:** baodautu.vn (d11735). Mỗi điều kiêng đều kèm cách xử lý khi lỡ làm.

### Giờ đã ghi trong Lịch (28/12/2026)

- Việc người dùng ghi kèm giờ (ví dụ «Họp 14h–17h») chiếm trọn các giờ ấy: «Hôm nay» và thông báo sáng không gợi ý việc khác vào đó, và không khuyên lại việc đã ghi.
- Người dùng ghi giờ nào thì app giữ nguyên giờ ấy, kể cả khi giờ đó không phải giờ đẹp.
- «Chọn ngày» cố ý không xét Lịch, vì mục đó tìm ngày hợp nhất chứ không xếp lịch.
