import type { Metadata } from "next";
import { Be_Vietnam_Pro, Noto_Serif } from "next/font/google";
import "./globals.css";

const sans = Be_Vietnam_Pro({
  variable: "--font-sans",
  subsets: ["vietnamese", "latin"],
  weight: ["400", "500", "600", "700"],
});

const serif = Noto_Serif({
  variable: "--font-serif",
  subsets: ["vietnamese", "latin"],
  weight: ["500", "700"],
});

export const metadata: Metadata = {
  title: "Minh Giải — Tử vi có căn cứ",
  description:
    "Minh Giải: lập lá số Tử Vi Đẩu Số chính xác, luận giải từng cung có căn cứ, hôm nay của bạn, vận hạn năm – tháng – ngày, hợp đôi và chọn ngày tốt.",
};

export const viewport = { themeColor: "#9b2c2c" };

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="vi" className={`${sans.variable} ${serif.variable} h-full antialiased`}>
      <body className="min-h-full flex flex-col">{children}</body>
    </html>
  );
}
