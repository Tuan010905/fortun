import type { Metadata } from "next";
import Link from "next/link";
import { BAN_TINH } from "@/lib/engine";

export const metadata: Metadata = { title: "Chính sách bảo mật — ForTun" };

function KhongMayChu() {
  return (
    <main className="mx-auto w-full max-w-3xl px-4 py-10 grid gap-4 text-sm leading-relaxed">
      <Link href="/" className="text-muted underline">← Về trang chủ</Link>
      <h1 className="font-serif text-3xl font-bold">Chính sách bảo mật</h1>
      <p>Bản này không có tài khoản. Lá số, thần số học, bản đồ sao và Tarot đều được tính ngay trong trình duyệt của bạn.</p>
      <ul className="list-disc pl-5 grid gap-1">
        <li><b>Hồ sơ của bạn và người nhà</b> (tên, giới tính, ngày giờ sinh, nơi sinh, bối cảnh), <b>ngày cần nhớ</b> (giỗ, sinh nhật, việc hẹn) và <b>lịch sử rút Tarot</b> chỉ
          lưu trong trình duyệt trên máy bạn, không gửi cho chúng tôi. Bạn xóa từng hồ sơ, từng ngày ngay trong app; muốn xóa hết thì xóa dữ liệu trang này trong cài đặt trình duyệt.
          Mã sao lưu do bạn tự chép có ngày sinh của cả nhà, bạn giữ như giấy tờ riêng.</li>
        <li><b>Lời mời ly trà</b> tự hiện nhiều nhất một lần. App ghi trên máy bạn là đã mời để không mời lại, dấu này không gửi đi đâu.</li>
        <li><b>Nếu bạn bật thông báo mỗi sáng</b>, lời nhắc được tính sẵn và cất trên máy bạn. Chúng tôi chỉ giữ địa chỉ nhận thông báo do
          trình duyệt cấp, giờ nhắc và thời điểm gửi gần nhất, không có tên hay ngày sinh. Bấm «Tắt nhắc» là xóa. Thông báo đi qua dịch vụ của
          Apple, Google, Mozilla hoặc Microsoft, tùy máy bạn.</li>
        <li><b>Chúng tôi không ghi</b> bạn xem mục nào hay xem lá số của ai.</li>
        <li><b>Cloudflare</b>, nơi lưu trang này, xử lý thông tin kỹ thuật của mỗi lượt truy cập, ví dụ địa chỉ mạng, theo chính sách của họ.</li>
      </ul>
      <p>Xem thêm <Link href="/dieu-khoan" className="underline">Điều khoản sử dụng</Link>.</p>
    </main>
  );
}

export default function Privacy() {
  if (BAN_TINH) return <KhongMayChu />;
  return (
    <main className="mx-auto w-full max-w-3xl px-4 py-10 grid gap-4 text-sm leading-relaxed">
      <Link href="/" className="text-muted underline">← Về trang chủ</Link>
      <h1 className="font-serif text-3xl font-bold">Chính sách bảo mật</h1>
      <p className="text-muted">Bản nháp theo tinh thần Luật Bảo vệ dữ liệu cá nhân — cần luật sư rà soát trước khi phát hành.</p>
      <h2 className="font-serif text-lg font-bold">1. Dữ liệu chúng tôi thu thập</h2>
      <ul className="list-disc pl-5 grid gap-1">
        <li>Tài khoản: email, tên hiển thị, mật khẩu (chỉ lưu dạng đã băm, không ai đọc được).</li>
        <li>Lá số bạn lưu: họ tên, giới tính, ngày giờ sinh và bối cảnh bạn tự chọn chia sẻ (tình trạng hôn nhân, công việc…).</li>
        <li>Phản hồi 👍/👎 về các đoạn luận giải (kèm mã ngẫu nhiên của trình duyệt, không gắn với danh tính nếu bạn chưa đăng nhập).</li>
        <li>Nếu bật «Nhắc mỗi sáng»: ngày giờ sinh của lá số được nhắc, danh sách ngày cần nhớ trong Lịch (tên bạn đặt và ngày), giờ nhắc và địa chỉ nhận thông báo do trình duyệt cấp
          (địa chỉ này không chứa tên hay số điện thoại). Bấm «Tắt nhắc» là xóa ngay khỏi máy chủ.</li>
        <li>Nhật ký dùng thử: các mục bạn mở, thao tác (rút Tarot, chọn ngày, hợp đôi…), câu hỏi gửi AI, tên và ngày giờ sinh của
          hồ sơ đang xem, loại thiết bị/trình duyệt và 3 phần đầu địa chỉ mạng (không lưu đầy đủ). Gắn với một mã ngẫu nhiên của
          trình duyệt, không cần tài khoản. Chỉ quản trị viên xem được, dùng để cải thiện app; tự xóa sau 90 ngày. Bạn có thể yêu cầu
          xóa sớm hơn.</li>
      </ul>
      <h2 className="font-serif text-lg font-bold">2. Mục đích sử dụng</h2>
      <p>Chỉ để tính lá số, hiển thị luận giải, lưu lại cho bạn xem lần sau và cải thiện chất lượng luận giải. Chúng tôi
        <b> không bán</b> dữ liệu và không dùng cho quảng cáo nhắm mục tiêu.</p>
      <h2 className="font-serif text-lg font-bold">3. AI</h2>
      <p>Khi bạn dùng tính năng AI, dữ liệu lá số (sao, cung, điểm số, câu hỏi) được gửi tới mô hình AI để tạo câu trả lời.
        Hiện tại chúng tôi dùng Google Gemini (gói miễn phí — Google có thể dùng nội dung này để cải thiện dịch vụ của họ);
        khi Gemini quá tải, câu hỏi được chuyển sang Groq (groq.com, gói miễn phí);
        họ tên của bạn được thay bằng «bạn» trước khi gửi. Khi Gemini quá tải, AI chạy ngay trên máy chủ của chúng tôi và
        dữ liệu không rời khỏi máy chủ.</p>
      <h2 className="font-serif text-lg font-bold">4. Quyền của bạn</h2>
      <p>Bạn có thể xem, sửa, xóa từng lá số đã lưu, và <b>xóa vĩnh viễn tài khoản cùng toàn bộ dữ liệu</b> bất cứ lúc nào
        trong menu tài khoản. Lá số chưa lưu chỉ nằm trên trình duyệt của bạn.</p>
      <h2 className="font-serif text-lg font-bold">5. Bảo mật</h2>
      <p>Mật khẩu được băm bằng scrypt, phiên đăng nhập dùng cookie HttpOnly, có giới hạn số lần đăng nhập sai.</p>
      <p>Xem thêm <Link href="/dieu-khoan" className="underline">Điều khoản sử dụng</Link>.</p>
    </main>
  );
}
