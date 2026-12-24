"use client";

/** Phần mở đầu trang chủ: lời giới thiệu + 4 hệ thống ngang hàng (không hệ thống nào được ưu tiên). */
import type { Section } from "./AppNav";
import { BAN_TINH } from "@/lib/engine";

const SYSTEMS: { key: Section; glyph: string; ten: string; can: string; y: string; nguon: string }[] = [
  { key: "tu_vi", glyph: "命", ten: "Tử Vi", can: "Ngày giờ sinh",
    y: "12 cung, tính cách, vận hạn năm – tháng – ngày, hợp đôi, chọn ngày.", nguon: "Nam phái · đối chiếu 3.000 lá số" },
  { key: "than_so", glyph: "9", ten: "Thần số học", can: "Họ tên + ngày sinh",
    y: "Số chủ đạo, biểu đồ ngày sinh, mũi tên, kim tự tháp, năm cá nhân.", nguon: "Sách gốc của David A. Phillips" },
  { key: "ban_do_sao", glyph: "☉", ten: "Bản đồ sao", can: "Ngày giờ + nơi sinh",
    y: "Vị trí thật của các hành tinh lúc bạn sinh, Cung Mọc, 12 nhà.", nguon: "Lịch thiên văn NASA JPL" },
  { key: "tarot", glyph: "✧", ten: "Tarot", can: "Không cần gì",
    y: "Rút một lá, ba lá hoặc Thập tự Celtic cho câu hỏi của bạn.", nguon: "Rider–Waite 1909 · sách Waite 1910" },
];

export default function Hero({ onStart, onPick }: { onStart: () => void; onPick: (s: Section) => void }) {
  return (
    <section className="grid gap-8 pt-2 sm:pt-6">
      <div className="grid gap-4 max-w-3xl">
        <div className="eyebrow">{BAN_TINH ? "Tử Vi Đẩu Số · Nam phái" : "Tử Vi · Thần số học · Bản đồ sao · Tarot"}</div>
        <h1 className="font-serif font-bold leading-[1.12] text-[2.1rem] sm:text-[2.6rem] xl:text-[3.2rem] tracking-tight text-balance">
          Sao chỉ đường, <em className="text-accent whitespace-nowrap">bạn quyết định</em>.
        </h1>
        <p className="text-base sm:text-lg leading-relaxed text-muted">
          {BAN_TINH ? (
            <>Luận giải Tử Vi <b className="text-ink font-semibold">có căn cứ</b>: mỗi nhận định ghi rõ sao nào, cung nào.
              Lá số được tính ngay trên máy bạn, ngày sinh không gửi đi đâu. Để tham khảo, không phải lời tiên tri chắc chắn.</>
          ) : (
            <>Bốn hệ thống trong một hồ sơ, luận giải <b className="text-ink font-semibold">có căn cứ</b>. Mỗi nhận định ghi rõ nguồn — sao nào, con số nào, hành tinh nào, lá bài nào —
          lấy từ sách gốc và dữ liệu thật, để bạn tham khảo chứ không phải lời tiên tri chắc chắn.</>
          )}
        </p>
        <div className="flex flex-wrap items-center gap-3 pt-1">
          <button type="button" className="btn text-base px-6 py-3" onClick={onStart}>Nhập hồ sơ miễn phí →</button>
          <span className="text-xs text-muted">Không cần đăng ký · Không bán giải hạn</span>
        </div>
      </div>

      {!BAN_TINH && <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 sm:gap-4">
        {SYSTEMS.map((s) => (
          <button key={s.key} type="button" onClick={() => onPick(s.key)}
            className="card card-accent lift text-left p-4 sm:p-5 grid gap-1.5 sm:gap-2 content-start">
            <span className="w-11 h-11 rounded-full grid place-items-center font-serif text-xl font-bold"
              style={{ background: "var(--gold-soft)", color: "var(--accent)" }}>{s.glyph}</span>
            <span className="font-serif font-bold text-lg mt-1">{s.ten}</span>
            <span className="hidden sm:block text-sm text-muted leading-relaxed">{s.y}</span>
            <span className="text-xs mt-1"><b>Cần:</b> {s.can}</span>
            <span className="hidden sm:block text-[11px]" style={{ color: "var(--gold)" }}>{s.nguon}</span>
          </button>
        ))}
      </div>}
    </section>
  );
}
