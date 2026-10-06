import type { MetadataRoute } from "next";

export default function manifest(): MetadataRoute.Manifest {
  return {
    name: "Minh Giải — Tử vi có căn cứ",
    short_name: "Minh Giải",
    description: "Lá số kiểm chứng được — hôm nay của bạn, vận hạn năm tháng ngày, hợp đôi, chọn ngày tốt.",
    start_url: "/?tab=hom_nay",
    display: "standalone",
    background_color: "#faf6ef",
    theme_color: "#9b2c2c",
    lang: "vi",
    icons: [
      { src: "/icon-192.png", sizes: "192x192", type: "image/png" },
      { src: "/icon-512.png", sizes: "512x512", type: "image/png" },
      { src: "/icon-512.png", sizes: "512x512", type: "image/png", purpose: "maskable" },
    ],
  };
}
