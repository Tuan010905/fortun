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
  title: "Tử Vi Minh Giải — lá số kiểm chứng được",
  description:
    "Lập lá số Tử Vi Đẩu Số chính xác, luận giải từng cung có căn cứ, vận hạn theo năm, tháng, ngày và kiểm chứng quá khứ.",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="vi" className={`${sans.variable} ${serif.variable} h-full antialiased`}>
      <body className="min-h-full flex flex-col">{children}</body>
    </html>
  );
}
