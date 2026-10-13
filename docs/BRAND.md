# Bộ nhận diện ForTun

> Đổi tên 13/10/2026: **ForTun** (tên cũ «Minh Giải»). «For» + «Tun» (biệt danh chủ dự án) đọc như *fortune* — vận mệnh.
> Logo hướng B: chữ T của «Tun» có thanh ngang cong như chân trời, ngôi sao bốn cánh mọc phía trên (người nhìn sao định hướng).
> Màu: nền son #9B2C2C, nét kem #F6E8C8, sao vàng #E9C46A. Chữ: «For» màu mực, «Tun» màu son, sao nhỏ màu đồng trên chữ T.
> Khẩu hiệu: «Sao chỉ đường, bạn quyết định.» Thông điệp phụ: «có căn cứ».
> Biểu tượng PNG/ICO: `backend/.venv/bin/python scripts/make_icons.py`. Bảng phương án: `web/public/brand/fortun.html`.

Trang trực quan: https://claude.ai/artifact/DQCzDnwx3aeUYbCHwvDpBT

- **Tên:** ForTun — "minh" (sáng, minh bạch) + "giải" (giải nghĩa). Dự phòng: Thấu, Sao Tỏ.
  Cần tra cứu nhãn hiệu tại Cục Sở hữu trí tuệ và kiểm tra tên miền (fortun.vn, fortun.app) trước khi dùng chính thức.
- **Khẩu hiệu:** Tử vi có căn cứ. (phụ: "Hiểu mình, có căn cứ." · "Trước khi nói tương lai, nói đúng quá khứ.")
- **Logo:** 12 ô cung quanh ngôi sao bốn cánh ở trung cung — cấu trúc địa bàn lá số. File: `web/public/brand/`
  (`mark.svg` chính, `mark-app.svg` biểu tượng app, `mark-mono.svg` đơn sắc), component `web/src/components/Logo.tsx`.
- **Màu:** Son #9B2C2C · Đồng #B7862B · Giấy dó #FAF6EF · Mực #1F1A17 · Ngọc #2F7D4F · Lụa #F7ECD4
  (tỉ lệ dùng 60 giấy · 20 mực · 12 son · 5 đồng · 3 ngọc). Token trong `web/src/app/globals.css`.
- **Chữ:** Noto Serif (tiêu đề, tên cung) · Be Vietnam Pro (nội dung).
- **Giọng nói:** có căn cứ ("vì … nên …"), định hướng không phán xét, ấm mà thẳng, không hù dọa / không bán giải hạn.

## Hệ giao diện (10/2026)
- **Chủ đạo «Giấy dó – Thư pháp»:** nền giấy ấm có chấm hoa văn mờ, thẻ giấy viền đồng có bóng nhẹ, tiêu đề thẻ có dấu ✦ vàng,
  nút son có gờ đáy, con dấu son (`.seal`), dòng hoa văn (`.ornament`), chữ đầu (`.eyebrow`).
- **«Đêm sao»:** nền xanh đêm có trời sao, chữ vàng, thẻ kính mờ — dùng cho **Tarot, Bản đồ sao** (lớp `.night .night-panel`)
  và cho **chế độ tối** của cả ứng dụng (tự theo cài đặt máy).
- Thanh tab chia nhóm Tử Vi / Khám phá / Hỏi đáp; vòng điểm `ScoreDial` dùng chung cho Hôm nay, Vận hạn, Hợp đôi.
- Mọi màu là biến CSS trong `web/src/app/globals.css` — đổi màu chỉ cần sửa ở đó.

## Cấu trúc điều hướng (13/10/2026)
- Một **hồ sơ** (họ tên, giới tính, ngày giờ sinh) dùng chung cho cả 4 hệ thống; Bản đồ sao hỏi thêm nơi sinh.
- Thanh chính 6 mục ngang hàng, thứ tự theo cách dùng: **Hôm nay** (tổng hợp) → **Tử Vi** → **Thần số học** → **Bản đồ sao**
  → **Tarot** (không cần ngày sinh) → **Hỏi AI** (tổng hợp). Máy tính: thanh ngang; điện thoại: thanh dưới đáy.
- Mục nhiều phần có menu con (Tử Vi: Lá số · Vận hạn · Hợp đôi · Chọn ngày · Kiểm chứng). Lá số chỉ hiện cạnh Lá số,
  Vận hạn, Kiểm chứng. Địa chỉ trang ghi `?tab=…` để tải lại/chia sẻ về đúng chỗ.
- Khẩu hiệu trung tính «Hiểu mình có căn cứ» (không còn «Tử vi có căn cứ»); trang chủ trình bày 4 hệ thống bằng nhau,
  ghi rõ mỗi hệ thống cần dữ liệu gì.

## Khuôn chung cho mọi mục (13/10/2026)
① Tiêu đề mục + 1 dòng mô tả → ② **Tóm tắt** (`KeyFacts`, 3–4 ô số liệu chính) → ③ chi tiết → ④ **Nguồn & cách tính**
(`Sources`, khung mở/đóng). Mục cần nhập trước (Hợp đôi, Chọn ngày, Kiểm chứng, Tarot): ô nhập đứng đầu, Tóm tắt ở đầu kết quả.
Vận hạn đi từ rộng tới hẹp: cả đời → năm → sao hạn → tháng → ngày. Bỏ nền tối riêng của Tarot và Bản đồ sao — mọi mục
cùng một hệ màu (chế độ tối của máy vẫn đổi cả app sang bảng màu Đêm sao). Thành phần: `web/src/components/Section.tsx`.
