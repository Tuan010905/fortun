#!/usr/bin/env bash
# Chạy Minh Giải để dùng trên điện thoại: máy chủ + bản web + đường dẫn https (Cloudflare Tunnel, miễn phí).
# Dùng: bash scripts/chay-dien-thoai.sh      — để cửa sổ Terminal mở; bấm Ctrl+C để tắt hết.
# Lưu ý: đường dẫn https đổi mỗi lần chạy lại script (bản Cloudflare miễn phí không cần tài khoản).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
WEB_PORT="${WEB_PORT:-3002}"
CLOUDFLARED="${CLOUDFLARED:-$HOME/.local/bin/cloudflared}"
LOG="$ROOT/backend/data/dien-thoai"
mkdir -p "$LOG"
pids=()
cleanup() { echo; echo "Đang tắt…"; for p in "${pids[@]:-}"; do kill "$p" 2>/dev/null || true; done; }
trap cleanup EXIT INT TERM

# Giữ máy không tự ngủ khi đang chạy (gập nắp khi dùng pin thì máy vẫn ngủ — hãy cắm sạc)
caffeinate -i -w $$ & pids+=($!)

if lsof -iTCP:8000 -sTCP:LISTEN >/dev/null 2>&1; then
  echo "• Máy chủ (cổng 8000) đang chạy sẵn — dùng luôn."
else
  echo "• Bật máy chủ…"
  (cd "$ROOT/backend" && exec .venv/bin/python -m uvicorn api.main:app --port 8000) >"$LOG/api.log" 2>&1 & pids+=($!)
fi

echo "• Dựng bản web cho điện thoại (lần đầu mất ~1 phút)…"
(cd "$ROOT/web" && NEXT_DIST_DIR=.next-phone npx next build >"$LOG/build.log" 2>&1) || { echo "Dựng web lỗi — xem $LOG/build.log"; exit 1; }
(cd "$ROOT/web" && NEXT_DIST_DIR=.next-phone exec npx next start --port "$WEB_PORT") >"$LOG/web.log" 2>&1 & pids+=($!)

echo "• Mở đường dẫn https…"
"$CLOUDFLARED" tunnel --no-autoupdate --url "http://localhost:$WEB_PORT" >"$LOG/tunnel.log" 2>&1 & pids+=($!)
URL=""
for _ in $(seq 1 60); do
  URL="$(grep -oE 'https://[a-z0-9-]+\.trycloudflare\.com' "$LOG/tunnel.log" | head -1 || true)"
  [ -n "$URL" ] && break
  sleep 1
done
[ -z "$URL" ] && { echo "Không mở được đường dẫn — xem $LOG/tunnel.log"; exit 1; }
echo "$URL" > "$LOG/url.txt"

echo
echo "=============================================================="
echo "  Mở trên iPhone (Safari):  $URL"
echo "=============================================================="
echo "  1. Mở đường dẫn trên → lập/mở lá số → tab Hôm nay"
echo "  2. Bấm Chia sẻ → Thêm vào MH chính → mở app Minh Giải từ màn hình chính"
echo "  3. Vào tab Hôm nay → «Bật nhắc» → Cho phép → «Gửi thử»"
echo "  Để cửa sổ này mở. Ctrl+C để tắt."
echo
wait
