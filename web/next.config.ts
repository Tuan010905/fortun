import type { NextConfig } from "next";

const API_URL = process.env.API_URL ?? "http://127.0.0.1:8000";

const nextConfig: NextConfig = {
  // AI chạy cục bộ (Ollama) có thể mất >30s trước khi trả chữ đầu tiên; mặc định Next cắt proxy sau 30s.
  experimental: { proxyTimeout: 10 * 60 * 1000 },
  async rewrites() {
    return [{ source: "/api/:path*", destination: `${API_URL}/api/:path*` }];
  },
};

export default nextConfig;
