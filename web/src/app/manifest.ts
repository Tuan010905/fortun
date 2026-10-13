import type { MetadataRoute } from "next";

export default function manifest(): MetadataRoute.Manifest {
  return {
    name: "Minh Giải — Hiểu mình có căn cứ",
    short_name: "Minh Giải",
    description: "Tử Vi, Thần số học, Bản đồ sao và Tarot trong một hồ sơ — có căn cứ, để tham khảo.",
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
