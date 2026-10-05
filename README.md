# Tử Vi Minh Giải

Hệ thống xem Tử Vi Đẩu Số: an sao chính xác, luận giải từng cung có căn cứ, vận hạn năm/tháng/ngày,
kiểm chứng quá khứ, định giờ sinh, và luận giải/hỏi đáp bằng AI (Claude, tùy chọn).

- Định hướng sản phẩm: [docs/PRODUCT.md](docs/PRODUCT.md)
- Việc cần chuyên gia duyệt: [docs/KIEM_DUYET.md](docs/KIEM_DUYET.md)

## Chạy trên máy

```bash
cd backend && python3 -m venv .venv && .venv/bin/pip install fastapi "uvicorn[standard]" pydantic pyyaml pytest httpx anthropic
```

```bash
cd backend && .venv/bin/python -m uvicorn api.main:app --port 8000
```

```bash
cd web && npm install && npm run dev
```

Mở http://localhost:3000

### Bật AI (tốn phí theo lượng dùng)

```bash
cd backend && TUVI_AI_ENABLED=1 ANTHROPIC_API_KEY=... .venv/bin/python -m uvicorn api.main:app --port 8000
```

Tùy chọn: `TUVI_AI_MODEL` (mặc định `claude-opus-5-5`), `TUVI_AI_EFFORT` (mặc định `medium`).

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
