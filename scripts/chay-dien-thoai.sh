#!/usr/bin/env bash
# Chạy ForTun để dùng trên điện thoại: máy chủ + bản web + đường dẫn https.
# Dùng: bash scripts/chay-dien-thoai.sh      — để cửa sổ Terminal mở; bấm Ctrl+C để tắt hết.
# Đường dẫn: có Tailscale (đã đăng nhập) → Tailscale Funnel, đường dẫn CỐ ĐỊNH https://<máy>.<tailnet>.ts.net
#            không có → Cloudflare quick tunnel (miễn phí, không cần tài khoản, nhưng đường dẫn đổi mỗi lần chạy).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
WEB_PORT="${WEB_PORT:-3002}"
CLOUDFLARED="${CLOUDFLARED:-$HOME/.local/bin/cloudflared}"
TS="${TAILSCALE:-/Applications/Tailscale.app/Contents/MacOS/Tailscale}"
command -v tailscale >/dev/null 2>&1 && TS="$(command -v tailscale)"
LOG="$ROOT/backend/data/dien-thoai"
mkdir -p "$LOG"
pids=()
cleanup() { echo; echo "Đang tắt…"; for p in "${pids[@]:-}"; do kill "$p" 2>/dev/null || true; done; }
trap cleanup EXIT INT TERM

# Sao lưu dữ liệu (tài khoản, hồ sơ, nhật ký, đăng ký nhắc) mỗi lần chạy — giữ 14 bản gần nhất
if [ -f "$ROOT/backend/data/app.db" ]; then
  "$ROOT/backend/.venv/bin/python" - "$ROOT/backend/data" <<'PY' || echo "  (Sao lưu không thành công — app vẫn chạy bình thường)"
import sqlite3, sys, time
from pathlib import Path
d = Path(sys.argv[1]); b = d / "backup"; b.mkdir(exist_ok=True)
dst = b / f"app-{time.strftime('%Y-%m-%d_%H%M')}.db"
with sqlite3.connect(d / "app.db") as src, sqlite3.connect(dst) as out:
    src.backup(out)                     # sao chép an toàn kể cả khi máy chủ đang ghi
for old in sorted(b.glob("app-*.db"))[:-14]:
    old.unlink()
print(f"• Đã sao lưu dữ liệu: backend/data/backup/{dst.name}")
PY
fi

# Giữ máy không tự ngủ khi đang chạy (gập nắp khi dùng pin thì máy vẫn ngủ — hãy cắm sạc)
caffeinate -i -w $$ & pids+=($!)

if lsof -iTCP:8000 -sTCP:LISTEN >/dev/null 2>&1; then
  echo "• Máy chủ (cổng 8000) đang chạy sẵn — dùng luôn."
else
  echo "• Bật máy chủ…"
  (cd "$ROOT/backend" && exec .venv/bin/python -m uvicorn api.main:app --port 8000) >"$LOG/api.log" 2>&1 & pids+=($!)
fi

if lsof -iTCP:"$WEB_PORT" -sTCP:LISTEN >/dev/null 2>&1; then
  echo "• Bản web (cổng $WEB_PORT) ĐANG CHẠY ở một cửa sổ khác — dùng luôn bản đó, không dựng lại."
  echo "  Muốn chạy bản mới nhất: tắt cửa sổ kia (Ctrl+C) rồi chạy lại lệnh này."
else
  echo "• Dựng bản web cho điện thoại (lần đầu mất ~1 phút)…"
  (cd "$ROOT/web" && NEXT_DIST_DIR=.next-phone npx next build >"$LOG/build.log" 2>&1) || { echo "Dựng web lỗi — xem $LOG/build.log"; exit 1; }
  (cd "$ROOT/web" && NEXT_DIST_DIR=.next-phone exec npx next start --port "$WEB_PORT") >"$LOG/web.log" 2>&1 & pids+=($!)
fi

URL=""
if [ -x "$TS" ] && "$TS" status >/dev/null 2>&1; then
  echo "• Mở đường dẫn cố định (Tailscale Funnel)…"
  "$TS" funnel --bg "$WEB_PORT" >"$LOG/tunnel.log" 2>&1 || true
  URL="$("$TS" status --json 2>/dev/null | python3 -c 'import json,sys; print("https://" + json.load(sys.stdin)["Self"]["DNSName"].rstrip("."))' 2>/dev/null || true)"
  if ! "$TS" funnel status 2>/dev/null | grep -q "$WEB_PORT"; then
    echo "  Funnel chưa bật được. Nếu trong $LOG/tunnel.log có đường dẫn login.tailscale.com, hãy mở nó để cho phép rồi chạy lại."
    sed -n '1,6p' "$LOG/tunnel.log"; URL=""
  fi
fi
if [ -z "$URL" ]; then
  echo "• Mở đường dẫn https tạm thời (Cloudflare)…"
  "$CLOUDFLARED" tunnel --no-autoupdate --url "http://localhost:$WEB_PORT" >"$LOG/tunnel.log" 2>&1 & pids+=($!)
  for _ in $(seq 1 60); do
    URL="$(grep -oE 'https://[a-z0-9-]+\.trycloudflare\.com' "$LOG/tunnel.log" | head -1 || true)"
    [ -n "$URL" ] && break
    sleep 1
  done
fi
[ -z "$URL" ] && { echo "Không mở được đường dẫn — xem $LOG/tunnel.log"; exit 1; }
echo "$URL" > "$LOG/url.txt"

echo
echo "=============================================================="
echo "  Mở trên iPhone (Safari):  $URL"
echo "=============================================================="
echo "  1. Mở đường dẫn trên → lập/mở lá số → tab Hôm nay"
echo "  2. Bấm Chia sẻ → Thêm vào MH chính → mở app ForTun từ màn hình chính"
echo "  3. Vào tab Hôm nay → «Bật nhắc» → Cho phép → «Gửi thử»"
echo "  Để cửa sổ này mở. Ctrl+C để tắt."
echo
wait
