import type { Metadata } from "next";
import Link from "next/link";

export const metadata: Metadata = { title: "Chính sách bảo mật — Tử Vi Minh Giải" };

export default function Privacy() {
  return (
    <main className="mx-auto w-full max-w-3xl px-4 py-10 grid gap-4 text-sm leading-relaxed">
      <Link href="/" className="text-muted underline">← Về trang chủ</Link>
      <h1 className="font-serif text-3xl font-bold text-accent">Chính sách bảo mật</h1>
      <p className="text-muted">Bản nháp theo tinh thần Luật Bảo vệ dữ liệu cá nhân — cần luật sư rà soát trước khi phát hành.</p>
      <h2 className="font-serif text-lg font-bold">1. Dữ liệu chúng tôi thu thập</h2>
      <ul className="list-disc pl-5 grid gap-1">
        <li>Tài khoản: email, tên hiển thị, mật khẩu (chỉ lưu dạng đã băm, không ai đọc được).</li>
        <li>Lá số bạn lưu: họ tên, giới tính, ngày giờ sinh và bối cảnh bạn tự chọn chia sẻ (tình trạng hôn nhân, công việc…).</li>
        <li>Phản hồi 👍/👎 về các đoạn luận giải (kèm mã ngẫu nhiên của trình duyệt, không gắn với danh tính nếu bạn chưa đăng nhập).</li>
      </ul>
      <h2 className="font-serif text-lg font-bold">2. Mục đích sử dụng</h2>
      <p>Chỉ để tính lá số, hiển thị luận giải, lưu lại cho bạn xem lần sau và cải thiện chất lượng luận giải. Chúng tôi
        <b> không bán</b> dữ liệu và không dùng cho quảng cáo nhắm mục tiêu.</p>
      <h2 className="font-serif text-lg font-bold">3. AI</h2>
      <p>Khi bạn dùng tính năng AI, dữ liệu lá số được gửi tới mô hình AI để tạo câu trả lời. Ở chế độ chạy cục bộ, dữ liệu
        không rời khỏi máy chủ của chúng tôi; khi dùng dịch vụ AI bên ngoài, chúng tôi sẽ nêu rõ nhà cung cấp.</p>
      <h2 className="font-serif text-lg font-bold">4. Quyền của bạn</h2>
      <p>Bạn có thể xem, sửa, xóa từng lá số đã lưu, và <b>xóa vĩnh viễn tài khoản cùng toàn bộ dữ liệu</b> bất cứ lúc nào
        trong menu tài khoản. Lá số chưa lưu chỉ nằm trên trình duyệt của bạn.</p>
      <h2 className="font-serif text-lg font-bold">5. Bảo mật</h2>
      <p>Mật khẩu được băm bằng scrypt, phiên đăng nhập dùng cookie HttpOnly, có giới hạn số lần đăng nhập sai.</p>
      <p>Xem thêm <Link href="/dieu-khoan" className="underline">Điều khoản sử dụng</Link>.</p>
    </main>
  );
}
