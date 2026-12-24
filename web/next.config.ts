import type { NextConfig } from "next";

const API_URL = process.env.API_URL ?? "http://127.0.0.1:8000";

/** Bản không cần máy chủ (Cloudflare Pages): xuất ra thư mục out/, xem scripts/dung_ban_tinh.py */
const banTinh: NextConfig = { output: "export", distDir: process.env.NEXT_DIST_DIR ?? "out" };

const nextConfig: NextConfig = {
  // Cho phép chạy song song bản dev thứ hai (vd. cổng 3001) mà không đụng khóa của bản chính trong .next
  distDir: process.env.NEXT_DIST_DIR ?? ".next",
  // AI chạy cục bộ (Ollama) có thể mất >30s trước khi trả chữ đầu tiên; mặc định Next cắt proxy sau 30s.
  experimental: { proxyTimeout: 10 * 60 * 1000 },
  // Không tự nén (gzip) ở Next: nén làm câu trả lời AI bị gom lại rồi mới gửi, người dùng không thấy chữ chạy dần.
  // Cloudflare Tunnel / máy chủ phía trước đã tự nén khi gửi ra Internet.
  compress: false,
  async rewrites() {
    return [{ source: "/api/:path*", destination: `${API_URL}/api/:path*` }];
  },
};

export default process.env.NEXT_PUBLIC_BAN_TINH === "1" ? banTinh : nextConfig;
