import type { Metadata } from "next";
import Link from "next/link";
import { BAN_TINH } from "@/lib/engine";

export const metadata: Metadata = { title: "Điều khoản sử dụng — ForTun" };

export default function Terms() {
  return (
    <main className="mx-auto w-full max-w-3xl px-4 py-10 grid gap-4 text-sm leading-relaxed">
      <Link href="/" className="text-muted underline">← Về trang chủ</Link>
      <h1 className="font-serif text-3xl font-bold">Điều khoản sử dụng</h1>
      <p className="text-muted">Bản nháp — cần luật sư rà soát trước khi phát hành chính thức.</p>
      <h2 className="font-serif text-lg font-bold">1. Bản chất dịch vụ</h2>
      <p>ForTun cung cấp nội dung tham khảo về văn hóa, chiêm nghiệm và giải trí dựa trên Tử Vi Đẩu Số, thần số học,
        chiêm tinh phương Tây và Tarot. Nội dung <b>không phải là lời tiên đoán chắc chắn</b> và không thay thế ý kiến chuyên môn về y tế, pháp lý,
        tài chính hay tâm lý. Bạn tự chịu trách nhiệm với các quyết định của mình.</p>
      <h2 className="font-serif text-lg font-bold">2. Những điều chúng tôi không làm</h2>
      <p>Chúng tôi không cung cấp dịch vụ cúng bái, giải hạn, bán bùa ngải hay bất kỳ hoạt động mê tín dị đoan nào; không đưa ra
        lời khuyên đầu tư cụ thể; không phán đoán về sinh tử hay bệnh hiểm nghèo.</p>
      <h2 className="font-serif text-lg font-bold">{BAN_TINH ? "3. Cách dùng" : "3. Tài khoản"}</h2>
      <p>{BAN_TINH ? "" : "Bạn chịu trách nhiệm bảo mật mật khẩu. "}Không dùng dịch vụ để lập lá số cho người khác nhằm mục đích xúc phạm, phân biệt
        đối xử (ví dụ: tuyển dụng dựa trên lá số) hoặc vi phạm pháp luật. Chỉ nhập thông tin của người khác khi họ đồng ý.</p>
      {!BAN_TINH && <>
      <h2 className="font-serif text-lg font-bold">4. Nội dung do AI tạo</h2>
      <p>Một số đoạn luận giải có thể do trí tuệ nhân tạo diễn đạt lại từ dữ liệu lá số; AI có thể mắc lỗi. Phần lá số và các
        đoạn luận theo luật vẫn là căn cứ chính.</p>
      </>}
      <h2 className="font-serif text-lg font-bold">{BAN_TINH ? "4" : "5"}. Khoản mời trà</h2>
      <p>«Mời ForTun ly trà» là khoản ủng hộ tự nguyện để duy trì app, không phải phí xem và không mở thêm tính năng nào.</p>
      <h2 className="font-serif text-lg font-bold">{BAN_TINH ? "5" : "6"}. Thay đổi điều khoản</h2>
      <p>Chúng tôi có thể cập nhật điều khoản; thay đổi quan trọng sẽ được thông báo trên trang.</p>
      <p>Xem thêm <Link href="/bao-mat" className="underline">Chính sách bảo mật</Link>.</p>
    </main>
  );
}
