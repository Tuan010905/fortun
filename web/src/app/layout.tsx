import type { Metadata } from "next";
import { Be_Vietnam_Pro, Noto_Serif_Display } from "next/font/google";
import { BAN_TINH } from "@/lib/engine";
import "./globals.css";

const sans = Be_Vietnam_Pro({
  variable: "--font-sans",
  subsets: ["vietnamese", "latin"],
  weight: ["400", "500", "600", "700"],
});

const serif = Noto_Serif_Display({
  variable: "--font-serif",
  subsets: ["vietnamese", "latin"],
  weight: ["500", "600"],
});

export const metadata: Metadata = {
  title: "ForTun — Sao chỉ đường, bạn quyết định",
  description: BAN_TINH ? "ForTun: lá số Tử Vi, mỗi lời luận ghi rõ căn cứ. Tính ngay trên máy bạn." :
    "ForTun: Tử Vi, Thần số học, Bản đồ sao và Tarot trong một hồ sơ — mỗi lời luận truy được nguồn sách và luật tính.",
};

export const viewport = { themeColor: "#f3ece1", viewportFit: "cover" as const };

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="vi" className={`${sans.variable} ${serif.variable} h-full antialiased`}>
      <body className="min-h-full flex flex-col">{children}</body>
    </html>
  );
}
