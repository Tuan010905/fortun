import type { MetadataRoute } from "next";
import { BAN_TINH } from "@/lib/engine";

export const dynamic = "force-static";

export default function manifest(): MetadataRoute.Manifest {
  return {
    name: "ForTun — Sao chỉ đường, bạn quyết định",
    short_name: "ForTun",
    description: BAN_TINH ? "Tử Vi có căn cứ, để tham khảo." : "Tử Vi, Thần số học, Bản đồ sao và Tarot trong một hồ sơ — có căn cứ, để tham khảo.",
    start_url: "/?tab=hom_nay",
    display: "standalone",
    background_color: "#f3ece1",
    theme_color: "#f3ece1",
    lang: "vi",
    icons: [
      { src: "/icon-192.png", sizes: "192x192", type: "image/png" },
      { src: "/icon-512.png", sizes: "512x512", type: "image/png" },
      { src: "/icon-maskable-512.png", sizes: "512x512", type: "image/png", purpose: "maskable" },
    ],
  };
}
