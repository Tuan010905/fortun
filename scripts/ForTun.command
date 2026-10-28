#!/bin/bash
# Bấm đúp tệp này trong Finder để chạy ForTun cho điện thoại (mở trong ứng dụng Terminal của macOS).
# Chạy độc lập với Claude: tắt Claude app vẫn chạy. Muốn tắt app: bấm Ctrl+C hoặc đóng cửa sổ Terminal này.
# Luôn chạy ở chế độ chip Apple (arm64): nếu Terminal bật «Mở bằng Rosetta», Python sẽ không nạp được thư viện đã cài.
cd "$(dirname "$0")/.." && exec arch -arm64 /bin/bash scripts/chay-dien-thoai.sh
