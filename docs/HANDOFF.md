# BÀN GIAO DỰ ÁN — ForTun (AI Tử Vi)

> Tài liệu này để một phiên làm việc mới (người hoặc AI) nắm toàn bộ bối cảnh và làm tiếp ngay.
> Cập nhật: 28/12/2026 · 354/354 test đạt. Đang chạy trên mạng: https://fortun.hoc-cung-tun.workers.dev (bản Cloudflare, miễn phí). Phần mới nhất nằm ở cuối tài liệu.

## 1. Chủ dự án & cách làm việc
- Chủ dự án nói tiếng Việt, không phải lập trình viên; muốn **luận giải chi tiết, có căn cứ, không chung chung**.
- Được **toàn quyền quyết định kỹ thuật**, nhưng **việc gì tốn tiền phải hỏi trước** (API trả phí, hosting, tên miền…).
  Hiện đang ưu tiên **miễn phí / chạy thử trên máy**.
- Khi thêm kiến thức truyền thống: **nghiên cứu nguồn gốc thật** (ưu tiên sách cổ, chép nguyên văn), đối chiếu nhiều nguồn,
  ghi điểm chưa chắc vào `docs/KIEM_DUYET.md`. Không bịa.
- Luôn chạy test, kiểm tra trên trình duyệt (Browser pane) sau khi sửa giao diện, rồi commit với lời nhắn tiếng Việt.
- Commit kết thúc bằng dòng: `Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>`

## 2. Sản phẩm
- Tên: **ForTun** — khẩu hiệu "Tử vi có căn cứ." Định vị: *tử vi kiểm chứng được, mỗi lời luận đều có căn cứ*.
- Bộ nhận diện: `docs/BRAND.md`, trang trực quan https://claude.ai/artifact/DQCzDnwx3aeUYbCHwvDpBT
  (logo 12 ô cung + sao trung cung; màu Son #9B2C2C, Đồng #B7862B, Giấy dó #FAF6EF, Mực #1F1A17; chữ Noto Serif + Be Vietnam Pro).
- Định hướng & nghiên cứu thị trường/đối thủ: `docs/PRODUCT.md`.
- Lộ trình chung: Tử vi trước → Thần số học (ĐÃ CÓ, sách Phillips) → Tarot (ĐÃ CÓ, sách Waite 1910) → Bản đồ sao (ĐÃ CÓ, NASA JPL + Ptolemy).

## 3. Chạy hệ thống (macOS, máy M1 Pro 16GB)
- Thư mục: `/Users/macbook/Documents/AI Tử Vi` (git, nhánh main; kho riêng tư https://github.com/Tuan010905/fortun).
- Browser pane: `.claude/launch.json` có `api` (8000) + `web` (3000), và bản phụ `api-2` (8001, tự nạp lại) + `web-2`
  (3001, thư mục build `.next-2`) để chạy song song khi một phiên chat khác đang giữ cổng 3000/8000.
- Tay:
  - `cd backend && .venv/bin/python -m uvicorn api.main:app --port 8000` (mặc định AI = Ollama)
  - `cd web && npm run dev` → http://localhost:3000
- AI miễn phí: Ollama cài ở `~/Applications/Ollama.app`, lệnh `~/.local/bin/ollama`, model `qwen2.5:7b`.
  Nếu không chạy: `~/.local/bin/ollama serve &`. Đổi nhà cung cấp: `TUVI_AI_PROVIDER=gemini|anthropic`.
- Test: `backend/.venv/bin/python scripts/thu.py` ở thư mục gốc (chạy song song, khoảng 26 giây; phải thấy «0 trượt, 0 lỗi»). Một tệp: `cd backend && .venv/bin/python -m pytest -q tests/<tệp>.py`
- Bản đồ sao dùng bảng rút gọn `backend/tuvi/bang_sao.bin` (có trong git). File gốc `backend/data/ephem/de440s.bsp` (32 MB, NASA JPL) và
  Skyfield chỉ cần khi dựng lại bảng (`scripts/dung_bang_sao.py`) hoặc chạy `tests/test_saobang.py` — lệnh tải trong README.
- Tài khoản thử nghiệm cục bộ: `backend/data/dev_account.json` (không đưa lên git). CSDL: `backend/data/app.db` (SQLite).
- Lưu ý: chạy uvicorn bằng `.venv/bin/python -m uvicorn` (đường dẫn có dấu cách làm script uvicorn lỗi).

## 4. Kiến trúc
```
backend/tuvi/   engine (Python, không phụ thuộc web)
  lunar.py        lịch âm Hồ Ngọc Đức (GMT+7, trước 1968 GMT+8), tháng nhuận
  chart.py        an ~110 sao, 3 trường phái Tứ Hóa (schools.py), Miếu/Hãm (stars.py)
  vanhan.py       đại vận, tiểu vận, lưu niên, lưu nguyệt (Đẩu Quân), lưu nhật
  analysis.py     tam phương tứ chính, giáp cung, điểm số (đã hiệu chỉnh: TB 50, ±15/1σ)
  patterns.py     43 cách cục
  narrative.py    luận giải 6 lớp "vì … nên …" cho 12 cung + câu chuyện đại vận + luận năm
  combos.py       áp 159 luật tổ hợp sâu + cá nhân hóa theo bối cảnh + "năm then chốt"
  forecast.py     điểm năm/tháng/ngày, việc nên/tránh
  today.py        "Hôm nay của bạn"
  hopdoi.py       hợp đôi (tình cảm / làm ăn)
  chonngay.py     chọn ngày tốt 7 loại việc (Hoàng đạo, 12 Trực theo tiết khí, Tam Nương, Nguyệt Kỵ + lá số)
  cattoc.py       chọn ngày cắt tóc (Ngọc Hạp Ký + Bành Tổ + 4 bảng dân gian + lá số)
  thansohoc.py    thần số học Pythagoras theo Phillips (+ phần phụ Decoz), hợp đôi thần số
  saobang.py      vị trí hành tinh, giờ sao từ bảng rút gọn NASA JPL DE440s (Python thuần); bandosao_goc.py: bản gốc qua Skyfield để dựng và so
  bandosao.py     bản đồ sao: nhà Placidus/Toàn cung/Đều, múi giờ lịch sử VN
  bandosao_luan.py  luận bản đồ sao: góc chiếu, phẩm chất Ptolemy, nguyên tố, «vì … nên …»
  tet.py          trang Tết: việc cần làm có ngày có giờ từ tháng Chạp tới rằm tháng Giêng; xongdat.py: tuổi xông đất
  lich.py         lịch tháng, ngày giỗ, sinh nhật, việc hẹn; đọc giờ người dùng đã ghi (gio_da_ghi)
  tarot.py        Tarot Rider–Waite–Smith: 78 lá, 4 kiểu trải (có Celtic Cross của Waite), xáo SystemRandom
  saohan.py       sao hạn dân gian: Cửu Diệu + 8 hạn, Tam Tai, Kim Lâu, Hoang Ốc, Thái Tuế + bảng 12 năm làm nhà/cưới
  verify.py       kiểm chứng quá khứ + định giờ sinh bằng sự kiện đời
  interpret.py    nạp kho kiến thức YAML
  ai.py           Ollama / Gemini / Claude — AI chỉ diễn đạt dữ liệu engine, không tự an sao
  hoidap.py       Hỏi AI: nhận diện chủ đề → gói căn cứ (cung chính + tam phương tứ chính, điểm, 12 tháng, năm then chốt)
                  → nhận định sơ bộ bằng điểm số → khuôn trả lời → tự kiểm sao đặt sai cung (knowledge/hoi_dap.yaml)
  knowledge/*.yaml  kho kiến thức (bản nháp, cần chuyên gia duyệt):
    chinh_tinh, chinh_tinh_mo_rong, to_hop (24 cặp), to_hop_sau (159 luật — chuyên gia sửa trực tiếp),
    phu_tinh_linh_vuc, cung_phu_tinh, cat_toc, sao_han, than_so_hoc, tarot*, tarot_waite (nguyên văn Waite 1910)
backend/api/    FastAPI: main.py (endpoint), auth.py (email+mật khẩu scrypt, cookie HttpOnly, lưu lá số),
                db.py (SQLite), feedback.py (👍/👎), ratelimit.py
backend/tools/compare_lasotuvi.py   đối chiếu engine với thư viện lasotuvi
web/            Next.js 16 (App Router, Tailwind 4). Đọc web/AGENTS.md: Next bản mới, xem docs trong node_modules/next/dist/docs
  src/app/page.tsx            trang chính (form + 7 tab)
  src/components/             BirthForm, ChartGrid, PalacePanel, Narrative, Forecast, Today, HopDoi, ChonNgay,
                              CatToc (nhúng trong ChonNgay), SaoHan (nhúng trong Forecast), ThanSoHoc, Tarot, BanDoSao, Verify, AIPanel, Account, PartnerPicker, Report, Logo
  next.config.ts              proxy /api → :8000, experimental.proxyTimeout 10 phút (AI cục bộ chậm)
```

## 5. Tính năng đã có (đều đã kiểm tra trên trình duyệt)
- Lập lá số chính xác (đối chiếu 3.000 lá số với lasotuvi; khớp lịch 1901–2099), lá số tương tác, sao lưu năm.
- Luận giải bằng luật (không cần AI): 6 lớp/cung, 159 luật tổ hợp, 43 cách cục, "Dành riêng cho bạn" theo bối cảnh
  (hôn nhân, công việc, con cái, quan tâm, mục tiêu), năm có duyên / thăng tiến / tài chính.
- 10 tab: **Hôm nay** · Lá số & luận cung · Vận hạn (đại vận, năm, **sao hạn dân gian**, 12 tháng, lịch ngày) · **Thần số học** · **Tarot** · **Bản đồ sao** · Hợp đôi (+ góc nhìn thần số) ·
  **Chọn ngày tốt** (7 loại việc + "Cắt tóc, làm tóc" với 3 chế độ) · Kiểm chứng & định giờ · Hỏi AI.
- Tài khoản: đăng ký (bắt buộc đồng ý điều khoản), đăng nhập, đổi mật khẩu, xóa tài khoản; lưu ≤50 lá số, sửa lá số,
  tự nhận lá số đã lưu (tránh trùng).
- 👍/👎 kèm lý do trên từng đoạn luận (bảng `feedback`, tổng hợp tại `/api/feedback/summary` cho email trong `TUVI_ADMIN_EMAILS`).
- Tarot dùng được ngay từ trang đầu, không cần ngày sinh (`/?xem=tarot`); lịch sử rút bài tự lưu khi đăng nhập
  (bảng `tarot_history`, tối đa 100 lần/người, xóa theo tài khoản).
- «Hỏi AI» biết thêm sao hạn năm nay, thần số học và lần rút Tarot gần nhất.
- «Hỏi AI» hiểu ngày trong câu hỏi (mai, 12/10/2026, ngày 15 tháng 8 âm, «ngày nào trong tháng này/tháng sau») → chấm ngày bằng chonngay.py, in kết luận đầu + bảng ngày cuối. Xem KIEM_DUYET §10.1.
- In / lưu PDF báo cáo trọn bộ (có thêm sao hạn và thần số học); PWA (cài lên màn hình chính, mở thẳng tab Hôm nay); trang `/dieu-khoan`, `/bao-mat` (bản nháp);
  giới hạn lượt gọi theo IP.

## 6. Hạn chế đã biết
- Kho kiến thức, 159 luật, bảng Miếu/Hãm, trọng số điểm, bảng tra truyền thống (hướng xuất hành, Trực hợp việc, cắt tóc)
  đều là **bản nháp** → danh sách đầy đủ trong `docs/KIEM_DUYET.md`, cần chuyên gia tử vi duyệt.
- AI cục bộ qwen2.5:7b: ~1 phút/câu trả lời, đôi khi nói lệch điểm số của engine. Muốn tốt hơn: Gemini (miễn phí có hạn mức) / Claude (trả phí).
- Bản Cloudflare chưa có Hỏi AI, tài khoản, trang Admin, Góp ý (chỉ có ở bản chạy trên máy Mac). Chưa có tên miền riêng, chưa quên mật khẩu qua email.
- Tên "ForTun" mới tra cứu nhanh, chưa tra cứu nhãn hiệu chính thức; điều khoản/bảo mật cần luật sư.

## 7. Việc tiếp theo đã đề xuất (chưa làm)
1. Chuẩn bị triển khai: Docker, PostgreSQL, chuyển AI sang Gemini/Claude, HTTPS, thông báo mỗi sáng (cần duyệt chi phí).
2. ~~Sao hạn hằng năm + Tam Tai / Kim Lâu / Hoang Ốc~~ — ĐÃ LÀM (thẻ trong tab Vận hạn + báo cáo PDF).
   Có thể làm tiếp: trang SEO "sao hạn năm 2027 theo tuổi", nhắc ngày dâng sao.
3. Chạm vào sao để xem giải thích + giọng đọc / chữ to cho người lớn tuổi.
4. Trang quản trị cho chuyên gia sửa luật & xem phản hồi 👎.
5. Trang SEO tự động theo tuổi/năm; thẻ chia sẻ mạng xã hội; "Năm của bạn" dịp Tết; bảng gia đình; nhật ký đời.
6. Đặt tên con hợp mệnh; ý kiến thứ hai (đọc ảnh lá số — Gemini miễn phí có đọc ảnh).

## Dùng trên điện thoại + nhắc mỗi sáng (13/10/2026)
- Chạy: `bash scripts/chay-dien-thoai.sh` trong Terminal (để cửa sổ mở). Script bật máy chủ, dựng bản web (`web/.next-phone`,
  cổng 3002), mở Cloudflare quick tunnel (`~/.local/bin/cloudflared`, tải từ GitHub chính thức, đã kiểm SHA-256 và chữ ký
  Cloudflare Inc.), in đường dẫn https; `caffeinate` giữ máy không ngủ. Đường dẫn ghi ở `backend/data/dien-thoai/url.txt`.
- Hạn chế: quick tunnel đổi đường dẫn mỗi lần chạy lại → app trên Màn hình chính iPhone và đăng ký nhắc phải làm lại.
  Muốn đường dẫn cố định miễn phí: ngrok (1 tên miền tĩnh miễn phí) hoặc Tailscale Funnel — cần tài khoản.
- Nhắc mỗi sáng: Web Push chuẩn (pywebpush, khóa VAPID tự tạo ở `backend/data/vapid.json`). Bảng `push_subs`;
  vòng lặp trong máy chủ mỗi 60 giây gửi tóm tắt «Hôm nay» (vận riêng, nên/tránh, giờ tốt, Tam Nương/Nguyệt Kỵ/xung tuổi)
  đúng giờ đã chọn (5–11h, giờ VN), gửi bù tối đa 3 giờ nếu máy chủ tắt đúng lúc đó, mỗi ngày một lần.
  Chỉ nhận endpoint của dịch vụ đẩy thật (Apple/Google/Mozilla/Microsoft); không lưu họ tên.
- iPhone: phải «Thêm vào MH chính» rồi mở từ đó mới bật được (iOS 16.4+). Thẻ «Nhắc» trong tab Hôm nay tự hướng dẫn.
- launch.json có `phone-web` và `phone-tunnel` để chạy thử từng phần trong Claude (bộ chạy thử không đọc được tệp script mới).

## Nhật ký dùng thử + trang quản trị (13/10/2026)
- `/admin` (chỉ email trong `TUVI_ADMIN_EMAILS` ở `backend/.env`; menu Tài khoản có lối vào). Xem: số người hôm nay/7 ngày,
  mục xem nhiều, từng thiết bị (tên hồ sơ đã nhập, thiết bị/trình duyệt, 3 phần đầu IP, lần đầu/cuối), nhật ký từng người
  (mở hồ sơ kèm ngày sinh, xem mục, hỏi AI nguyên văn, rút Tarot, chọn ngày, hợp đôi, kiểm chứng, định giờ, PDF, bật/tắt nhắc).
- Bảng `activity` (`backend/api/activity.py`), tự xóa sau 90 ngày; quản trị viên xóa được dữ liệu từng người.
- Người dùng được báo: hộp «Bản dùng thử» lần đầu mở app + Chính sách bảo mật mục 1.
- Ghi sự kiện ở frontend bằng `track()` (`web/src/lib/api.ts`); hồ sơ đang xem gắn qua `setTrackProfile()`.

## Đường dẫn cố định — Tailscale Funnel (14/10/2026)
- **https://macbook-ca-tun.tail4f0487.ts.net** (tài khoản Tailscale của chủ dự án; máy «macbook-ca-tun»).
- Funnel đã bật nền (`tailscale funnel --bg 3002`), cấu hình lưu trong Tailscale nên tự chạy lại khi bật máy, miễn là app
  Tailscale đang chạy. Funnel chỉ chuyển tiếp — vẫn cần bản web ở cổng 3002 và máy chủ ở 8000: chạy `bash scripts/chay-dien-thoai.sh`
  (script tự nhận Tailscale và in đường dẫn cố định; không có Tailscale thì dùng Cloudflare tạm).
- Tắt Funnel: `/Applications/Tailscale.app/Contents/MacOS/Tailscale funnel --https=443 off`.
- Lệnh Tailscale phải chạy trong Terminal thật (shell hạn chế của Claude báo «Tailscale GUI failed to start»).
- Máy Mac này nằm trong mạng Tailscale nên mở đường dẫn trên chính máy này đi đường nội bộ; muốn thử đường công cộng dùng
  `curl --resolve <tên>:443:<IP từ cloudflare-dns.com>`.

## Cập nhật 23/12/2026 — Kinh Dịch (Bát tự Hà Lạc) và «Chốt lại»
- `backend/tuvi/halac.py` tính quẻ; API `/api/kinh-dich` (`kinhdich.py`, từ 29/12/2026) trả lời khuyên theo năm; giao diện Tử Vi › Kinh Dịch (`KinhDich.tsx`).
- Mỗi cung mở đầu bằng «Chốt lại» (`chotlai.py`); luận từng sao thu gọn sau nút bấm.
- Hỏi AI: gói có thêm `kinh_dich_ha_lac`; câu hỏi nhắc «năm tới», «năm 2028» được luận đúng năm đó (`hoidap.asked_year`).
- Luật, nguồn, chỗ còn cần chuyên gia duyệt: `docs/KIEM_DUYET.md` mục 12.

## Cập nhật 24/12/2026 — bản không cần máy chủ (Cloudflare)
- Bộ tính Python chạy trong trình duyệt nhờ Pyodide. Lúc đầu chỉ có Hôm nay và Tử Vi; nhắc mỗi sáng và ba hệ thống còn lại thêm sau, xem hai mục cuối.
- Dựng: `backend/.venv/bin/python scripts/dung_ban_tinh.py` → `web/ban-tinh/` (không lưu vào git).
- Cầu nối: `backend/tuvi/ban_tinh.py` (cùng đường dẫn như API) và `web/src/lib/engine.ts`, `web/engine-worker.mjs`. Công tắc giao diện: `BAN_TINH`.
- Đổi API trong `api/main.py` thì sửa cả `ban_tinh.py`; `tests/test_ban_tinh.py` sẽ báo nếu hai bên lệch nhau.
- Đang chạy ở https://fortun.hoc-cung-tun.workers.dev (Workers static assets, cấu hình `web/wrangler.jsonc`).
- Đưa bản mới lên: dựng lại rồi `cd web && npx wrangler@4.177.0 deploy`.
- Bản đầy đủ trên máy Mac không đổi.

## Giao diện be và nâu (24/12/2026)
- Bảng màu nằm trọn trong `:root` của `web/src/app/globals.css`; dùng biến, không ghi mã màu trong component. App luôn nền be, không đổi theo chế độ tối của máy.
- `.espresso` là khối nâu đậm (trang chủ, màn hình chờ). `.khung` là khung hai viền của lá số. Nút nằm trong `@layer components` để `hidden`, `lg:hidden` đè được.
- Chữ tiêu đề: Noto Serif Display. Hình trang chủ `ThienBan.tsx`: 12 địa chi quanh chòm Bắc Đẩu, vị trí sao tính từ xích kinh, xích vĩ thật.
- Tiêu đề (28/12/2026, chủ dự án thấy trùng màu chữ thường): tiêu đề thẻ dùng lớp `.dau-the` (dải nâu đậm, chữ kem, phải là phần tử đầu tiên trong `.card`; có nút bên phải thì bọc `<div className="dau-the">`). Tiêu đề nhỏ `h4`, `h5`, `summary` tự lấy màu `--tieu-de`; nhãn đứng đầu dòng dùng `text-tieude`. Độ tương phản có bài kiểm thử giữ: `tests/test_giao_dien.py`.
- Đổi màu logo thì sửa `web/src/app/icon.svg`, `Logo.tsx` và `scripts/make_icons.py` rồi chạy lại script (cần Pillow).

## Vận ngày (24/12/2026)
- Lý do làm lại: một câu chung cho cả mảng gia đạo (3/12 cung) nên "quan tâm cha mẹ, tránh tranh chấp tài sản" hiện trung vị 37%, cao nhất 62% số ngày.
- `today.day_summary` trả `chot`, `luan` (chuyện nổi lên theo cung lưu nhật, chỗ thuận theo Hóa Lộc ngày, chỗ vướng theo Hóa Kỵ ngày), `mang` (điểm từng mảng). `do`/`avoid`/`reasons` rút từ `luan`.
- Câu chữ ở `knowledge/van_ngay.yaml`: 10 sao Kỵ × 12 cung, 10 sao Lộc × 12 cung, 12 cung × 3 mức, thêm bộ câu cho người đi học. Câu mới phải dưới 80 ký tự để vừa thông báo.
- `forecast.DiemNgay`: điểm ngày cộng thêm Tứ Hóa theo can ngày (mức hiệu chỉnh "day"), dùng chung cho Hôm nay, Vận tháng, Chọn ngày, Cắt tóc và lời nhắc.
- `forecast.TIPS_CUNG`: lời khuyên năm và tháng cũng tách theo cung. Chống lặp: `tests/test_vanngay.py`.

## Vận tháng (24/12/2026)
- Mục riêng Tử Vi › Vận tháng (`VanThang.tsx`, `/api/thang`), mở ra là tháng âm đang sống; Hôm nay và Vận năm đều dẫn sang. Vận năm chỉ còn lưới tháng.
- `tuvi/vanthang.py`: cung tháng đọc như Mệnh của tháng, 5 mảng, điểm nóng Tứ Hóa (tháng chạm năm hoặc gốc), đối chiếu cách khởi từ Tiểu hạn. Điểm chung của tháng vẫn lấy như `month_forecast`, có bài kiểm thử giữ hai nơi bằng nhau.
- Lời luận ở `knowledge/van_thang.yaml`: 15 nhóm sao × 6 mảng (thêm học hành). Dưới 19 tuổi không luận tiền bạc và tình cảm.
- Nguồn hai cách tính: https://github.com/SylarLong/iztro , https://sonchu.vn/nghien-cuu/chuong-18-nguyet-van , https://tuvisonkhiem.vn/nguyet-van/ , https://ginowu001.pixnet.net/blog/posts/9230712716

## Thông báo mỗi sáng trên bản Cloudflare (24/12/2026)

- Điện thoại tính sẵn 90 ngày lời nhắc (`backend/tuvi/nhac.py`, gọi qua `/api/nhac` của `ban_tinh.py`) và cất trong Cache `fortun-nhac`
  (`web/src/lib/nhac.ts`). Cloudflare không nhận tên hay ngày sinh.
- `web/nhac-worker.mjs`: Worker + D1 `fortun-nhac`, chạy mỗi 5 phút, tối đa 40 máy một lượt (gói miễn phí cho 50 lượt gọi ra ngoài),
  gửi bù trong 3 giờ. Tín hiệu gửi đi rỗng, `web/public/sw.js` lấy lời nhắc của ngày hôm đó ra hiện.
- Khóa ký: secret `VAPID_JWK` trên Cloudflare, bản cất ở `backend/data/vapid-cloudflare.json` (không lên git). Mất khóa thì tạo khóa mới,
  sửa `VAPID_KHOA` trong `wrangler.jsonc`; máy người dùng tự đăng ký lại ở lần mở app sau.
- Thử: `cd web && node --test sw.test.mjs nhac-worker.test.mjs moitra.test.mjs`. Thử tại chỗ cần `web/.dev.vars` và `wrangler d1 migrations apply fortun-nhac --local`;
  gọi `/cdn-cgi/handler/scheduled` để chạy hẹn giờ.
- Bản đầy đủ trên máy Mac dùng chung câu chữ của `nhac.py`, vẫn gửi bằng `api/push.py`.

## Bốn hệ thống trên bản Cloudflare (24/12/2026)
- Bản Cloudflare nay có Hôm nay, Tử Vi, Thần số học, Bản đồ sao, Tarot. Chưa có: Hỏi AI (khóa AI không được để lộ, lượt miễn phí dùng chung
  dễ bị lạm dụng — phải hỏi chủ dự án trước), tài khoản, Admin, góp ý.
- `scripts/dung_ban_tinh.py` tạo hai gói: `tuvi.zip` (mã + kiến thức) và `sao.zip` (bảng thiên văn + múi giờ IANA, chỉ tải khi mở Bản đồ sao).
- Lịch sử rút Tarot nằm trong localStorage `tuvi.tarot`, nơi sinh ở `tuvi.noi_sinh`; mở lại lần rút cũ qua `/api/tarot/doc` của `ban_tinh.py`.
- `bang_sao.bin` (1900–2100): lệch dưới 0,5″ so với bản gốc; khi hành tinh nằm sát sau Mặt Trời (dưới 1°) có thể lệch vài giây cung vì bảng bỏ
  qua việc ánh sáng bị bẻ cong. Hai bản dùng chung bảng nên kết quả giống hệt nhau (`tests/test_ban_tinh.py::test_khop_api`).
- Đo tràn ngang trên điện thoại phải so với 375, không so với `innerWidth`: trang tự nới theo nội dung nên phép so kia luôn bằng 0.

## Việc hôm nay (24/12/2026)

- `backend/tuvi/viecngay.py` chọn việc theo hoàn cảnh, chọn giờ, chỉ ngày hợp hơn; câu chữ ở `knowledge/viec_ngay.yaml`. `today.py` và `nhac.py` dùng lại.
- Mục Hôm nay hỏi nhanh công việc, tình cảm, con cái (`hoi`); trả lời thì `page.tsx: luuBoiCanh` lưu hồ sơ và viết lại lời nhắc (chỉ bản Cloudflare; bản đầy đủ phải bấm «Lưu giờ / đổi lá số»).
- Bộ tính đổi thì lời nhắc đã cất chỉ viết lại sau khi người dùng mở app một lần.

### Bổ sung 25/12/2026

- `backend/tuvi/ngaynghi.py`: lịch nghỉ lễ, mùa Tết và `vuong(việc, ngày, hoàn cảnh)` cho biết vì sao hôm ấy khó làm việc đó. Mỗi năm khi Bộ Nội vụ công bố lịch nghỉ thì thêm vào `CONG_BO`.
- Việc đã bảo «chờ tới ngày D» thì tới ngày D luôn được nêu lại (`ViecNgay.den_hen`, cờ `hen`).
- Câu khuyên trong ngày không được trái với kết luận của việc nó nhắc tới (`today.trai_viec`, bảng `NHAC_VIEC`). Thêm câu mới có nhắc tới ký, mua, đi xa, gặp sếp, đòi nợ… thì xem bảng này đã bắt được từ đó chưa.
- «Chọn ngày» biết hoàn cảnh của người thứ nhất, trả thêm `le`, `vuong`, `kieng`; `meta.viec_nho` để chia nhóm việc.
- `viecngay.chon_ngay` là cửa vào của «Chọn ngày» ở cả hai bản; giờ hợp nhất (`gio`) trùng với giờ «Hôm nay» nêu vào ngày ấy. Khung giờ của từng việc nằm ở `chonngay.khung_gio`.
- `BirthForm`: hồ sơ mới (`initial === DEFAULT_BIRTH`) để trống giới tính, ngày và giờ sinh, bắt người dùng tự nhập. Đừng truyền bản sao của `DEFAULT_BIRTH`, nếu không ô lại bị điền sẵn «Nam, 08:00».
- Bài kiểm thử: `tests/test_ngaynghi.py`.

### Bổ sung 26/12/2026 — rà lại độ chính xác và câu chữ mơ hồ
- Đã lưu trên GitHub và đưa lên Cloudflare ngày 27/12/2026.
- Lời khen và cảnh báo ở Hôm nay, Vận tháng, thông báo giờ khớp điểm của chính mảng đó (`loi_trai`; ngưỡng 45 và 55 là quy ước của dự án).
- `knowledge/cach_cuc.yaml` + `patterns.py`: 45 cách cục, điều kiện đối chiếu Tử Vi Đẩu Số Toàn Thư; mỗi cách có nghĩa, việc nên làm, căn cứ.
- Viết lại: `than_so_hoc.yaml`, `bando_sao_cung.yaml`, `bando_sao_nha.yaml`, một phần `to_hop_sau.yaml`, `chinh_tinh.yaml`. Tất cả vẫn cần người am hiểu duyệt.
- Bản đồ sao: nơi sinh phải tự chọn, không điền sẵn Hà Nội. Tarot: nói trải bài nghiêng về đâu, khuyên cho cả lá sắp tới. Thần số học: báo khi hồ sơ mới có tên gọi.
- Câu đầu «Hôm nay» nêu tên việc và giờ, khớp thông báo sáng; giờ của từng việc giữ nguyên suốt ngày.
- Nút Đúng / Sai ở «Hôm nay»: chủ dự án trả lời **không cần**, đừng làm. Đang chờ chủ dự án: Hỏi AI trên bản Cloudflare. Chưa thử trên iPhone thật.

## Lịch nhà mình và hồ sơ người nhà (28/12/2026)
- **Hôm nay › Lịch** (`Lich.tsx`, `NgayNhoForm.tsx`): lịch tháng có ngày âm và điểm vận riêng từng ngày; ngày giỗ, sinh nhật, kỷ niệm, việc hẹn. Bộ tính: `backend/tuvi/lich.py`,
  đường dẫn `/api/lich`, `/api/ngay-nho`, `/api/doi-ngay`. Luật tính ngày giỗ và nguồn: `docs/KIEM_DUYET.md`, mục «Ngày giỗ».
- Nhắc giỗ, sinh nhật nằm trong thông báo sáng: `/api/nhac` nhận thêm `nho`. Sửa một ngày thì chỉ viết lại những sáng bị ảnh hưởng (`nho_cu`, `web/src/lib/nhac.ts: suaNgayNho`).
  Bản đầy đủ gửi qua `/api/push/nho`, cột `nho_json` của bảng `push_subs`.
- **Hồ sơ người nhà** (bản Cloudflare): `web/src/lib/nha.ts` giữ `fortun.ho_so` và `fortun.ngay_nho` trong localStorage, tối đa 40 hồ sơ và 60 ngày. Mã sao lưu `FORTUN1.…` để chép sang máy khác.
  Chỉ ô nhập mới được ghi đè hồ sơ đang sửa (tham số `oNhap` của `submit` trong `page.tsx`); mở lá số từ chỗ khác không được đụng tới hồ sơ ấy.
- **Lời khuyên theo tuổi**: `viecngay.HoanCanh` có `be` (dưới 7 tuổi mụ), `tre` (dưới 19), `gia` (từ 62). Câu mới có chuyện tiền, yêu đương, đi làm thì phải có bản cho `tre` và `be`;
  `tests/test_tuoi.py` quét việc này. Trẻ chưa vào đại vận đầu thì dùng Đồng hạn (`vanhan.DONG_HAN`).
- **Từ 18 tuổi mới xem được** Hợp đôi, cưới hỏi, hẹn hò: chặn ở bộ tính của cả hai bản (`chonngay.chua_du_tuoi`), màn hình chỉ lọc danh sách cho gọn (`HoSo.ghepCap`, `nha.coTheLaCap`).
- Trước khi đưa lên mạng: `scripts/soi_khoa.py` (phải thấy «sạch»); sau khi đưa lên: `scripts/so_live.py` (mọi tệp trùng bản vừa dựng).
- `api-2` trong `.claude/launch.json` dùng kho dữ liệu riêng `backend/data/thu.db`, thử thoải mái mà không đụng dữ liệu thật; `web-2` là giao diện đi kèm.

## Trang Tết và giờ đã ghi trong Lịch (28/12/2026)
- **Hôm nay › Tết** (`Tet.tsx`, `/api/tet`, `/api/xong-dat`): tự hiện từ 60 ngày trước mùng 1 tới rằm tháng Giêng (`tet.TRUOC`, `/api/meta` trả `tet.hien`). Có việc cần làm, người xông đất, điều kiêng.
  Mọi ngày giờ lấy từ `ViecNgay` và `HaircutPicker` nên trùng với «Hôm nay», «Chọn ngày», thông báo sáng. Luật và nguồn: `docs/KIEM_DUYET.md`, mục «Trang Tết».
- **Việc phải làm mỗi năm:** thêm lịch nghỉ mới vào `ngaynghi.CONG_BO`; xem lại `tet.yaml: mo_hang_nam` khi các lịch xếp ngày mở hàng khác nhau.
- «Đã làm xong» lưu ở localStorage `fortun.tet_xong.<năm>`.
- **Hôm nay và lời nhắc biết Lịch:** `ViecNgay(chart, ctx, ghi)` nhận việc đã ghi. Giờ đã ghi bị loại hẳn khỏi gợi ý (`gio_kin`). Sửa một việc trong Lịch thì `nhac.nhieu_ngay` tính lại cả những ngày trước đó tới `HEN_XA` = 45 ngày,
  vì các ngày ấy có thể đang hẹn tới hôm vừa sửa.
- Hướng Tài thần đã bỏ khỏi mọi mục, đừng thêm lại khi chưa có nguồn thống nhất.
- Hỏi AI nhận thêm căn cứ Tết (`tet.cho_ai`) khi câu hỏi nhắc tới Tết; phần này chưa thử với model thật.

## Mời ForTun ly trà (29/12/2026)
- `MoiTra.tsx`: nút ở cuối mỗi trang, bấm vào thì hiện mã QR (`web/public/moi-tra-qr.png`, cắt từ ảnh chủ dự án gửi). Đổi tài khoản thì thay ảnh này và chữ `alt`.
- Tự hiện một lần (chủ dự án yêu cầu 29/12/2026): khách lướt thật đủ 300 giây trong một lượt mở, luật ở `web/src/lib/moitra.ts`. Không tính lúc trang bị che hoặc quá một phút không chạm.
  Đang gõ, đang mở hộp khác hoặc đang xem hồ sơ dưới 18 tuổi thì chờ. Mỗi máy đúng một lần, nhớ bằng `localStorage` khóa `fortun.da_moi_tra`; ai đã tự bấm nút thì cũng không tự hiện nữa.
  Muốn thử nhanh: trong trình duyệt đặt `sessionStorage["fortun.luot_ms"]="295000"`, xóa `fortun.da_moi_tra` rồi tải lại trang.
- Quy ước: không nhắc trong thông báo sáng, không khóa mục nào. Bước sau đã đề xuất, chưa được duyệt: Sổ vận năm (PDF) có thu tiền.
