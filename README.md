# ForTun — Sao chỉ đường, bạn quyết định

Hệ thống xem Tử Vi Đẩu Số: an sao chính xác, luận giải từng cung có căn cứ, vận hạn năm/tháng/ngày,
kiểm chứng quá khứ, định giờ sinh, và luận giải/hỏi đáp bằng AI (Claude, tùy chọn).

- Định hướng sản phẩm: [docs/PRODUCT.md](docs/PRODUCT.md)
- Việc cần chuyên gia duyệt: [docs/KIEM_DUYET.md](docs/KIEM_DUYET.md)

## Chạy trên máy

```bash
cd backend && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
# Không bắt buộc: lịch thiên văn gốc NASA JPL DE440s (~32 MB), chỉ để dựng lại hoặc kiểm tra bảng bang_sao.bin:
mkdir -p data/ephem && curl -L -o data/ephem/de440s.bsp https://naif.jpl.nasa.gov/pub/naif/generic_kernels/spk/planets/de440s.bsp
```

```bash
cd backend && .venv/bin/python -m uvicorn api.main:app --port 8000
```

```bash
cd web && npm install && npm run dev
```

Mở http://localhost:3000

### Bật AI (tùy chọn)

Toàn bộ lá số, luận giải chi tiết "vì… nên…", vận hạn và kiểm chứng **chạy không cần AI**. AI chỉ giúp viết
lại thành văn mượt hơn và trả lời hỏi đáp. Có 3 lựa chọn:

Cách tiện nhất: ghi cấu hình vào tệp `backend/.env` (tệp ẩn trên Mac — bấm Cmd + Shift + . trong Finder để thấy;
tệp không lên git). Máy chủ tự đọc tệp này khi khởi động, ví dụ:

```
TUVI_AI_PROVIDER=gemini
GEMINI_API_KEY=key-lấy-ở-aistudio.google.com
```

Hoặc đặt biến môi trường trực tiếp như các lệnh dưới đây (biến môi trường được ưu tiên hơn `.env`).

**1. Ollama — miễn phí hoàn toàn, chạy ngay trên máy** (cần ~5 GB ổ đĩa, máy 16 GB RAM chạy tốt).
Cài ứng dụng từ https://ollama.com, rồi tải model hỗ trợ tiếng Việt tốt:

```bash
ollama pull qwen2.5:7b
```

```bash
cd backend && TUVI_AI_PROVIDER=ollama .venv/bin/python -m uvicorn api.main:app --port 8000
```

**2. Google Gemini — có hạn mức miễn phí** (khoảng vài trăm lượt/ngày, Google có thể thay đổi).
Lấy key tại https://aistudio.google.com (không cần bật thanh toán):

```bash
cd backend && TUVI_AI_PROVIDER=gemini GEMINI_API_KEY=... .venv/bin/python -m uvicorn api.main:app --port 8000
```

**3. Claude (Anthropic) — chất lượng cao nhất, trả phí theo lượng dùng:**

```bash
cd backend && TUVI_AI_PROVIDER=anthropic ANTHROPIC_API_KEY=... .venv/bin/python -m uvicorn api.main:app --port 8000
```

Tùy chọn chung: `TUVI_AI_MODEL` để đổi model (mặc định: `qwen2.5:7b` / `gemini-2.5-flash` / `claude-opus-5-5`).

### Tài khoản

Đăng ký/đăng nhập bằng email + mật khẩu, lưu tối đa 50 lá số mỗi tài khoản. Dữ liệu nằm ở `backend/data/app.db`
(SQLite, không đưa lên git). Khi triển khai thật: đặt `TUVI_SECURE_COOKIE=1` (HTTPS) và `TUVI_ORIGINS` là tên miền web.

### Phản hồi người dùng (👍/👎)

Mỗi đoạn luận giải có nút 👍/👎 kèm lý do (chung chung, không đúng, khó hiểu). Dữ liệu lưu trong bảng `feedback`,
gắn với mã luật (`src`) để biết luật nào cần viết lại. Xem tổng hợp: đặt `TUVI_ADMIN_EMAILS=email@cua-ban` khi chạy API,
đăng nhập bằng email đó rồi mở `/api/feedback/summary`.

### Khác
- In / lưu PDF: nút "⎙ In / Lưu PDF" khi xem lá số → chọn "Lưu dưới dạng PDF" trong hộp thoại in.
- Giới hạn lượt gọi theo IP: lập lá số 60/phút, chọn ngày & định giờ 30/phút, AI 10/phút.
- Trang `/dieu-khoan` và `/bao-mat` là bản nháp — cần luật sư rà soát.

## Kiểm thử

```bash
cd backend && .venv/bin/python -m pytest -q
```

Đối chiếu với thư viện `lasotuvi` (tải riêng, không đi kèm):

```bash
cd backend && LASOTUVI_SRC=/đường/dẫn/lasotuvi/src .venv/bin/python tools/compare_lasotuvi.py
```

## Cấu trúc

```
backend/tuvi/   engine: lunar, chart (an sao), vanhan, analysis, patterns, forecast, verify, interpret, ai
backend/api/    FastAPI
web/            Next.js (giao diện)
docs/           tài liệu sản phẩm
```
