"use client";

/** Phần mở đầu trang chủ: lời chào + minh họa địa bàn lá số 12 cung + 4 hệ thống. */

// Địa bàn: hàng trên Tị Ngọ Mùi Thân, cột phải Dậu Tuất, hàng dưới Hợi Tý Sửu Dần (phải → trái), cột trái Mão Thìn
const BOARD: [string, number, number][] = [
  ["Tị", 1, 1], ["Ngọ", 1, 2], ["Mùi", 1, 3], ["Thân", 1, 4],
  ["Thìn", 2, 1], ["Dậu", 2, 4], ["Mão", 3, 1], ["Tuất", 3, 4],
  ["Dần", 4, 1], ["Sửu", 4, 2], ["Tý", 4, 3], ["Hợi", 4, 4],
];
const CUNG_MAU = ["Tài Bạch", "Tử Tức", "Phu Thê", "Huynh Đệ", "Tật Ách", "Mệnh", "Thiên Di", "Phụ Mẫu",
  "Nô Bộc", "Quan Lộc", "Điền Trạch", "Phúc Đức"];
const SAO_MAU = ["Vũ Khúc", "Thái Dương", "Thiên Phủ", "Thái Âm", "Thiên Cơ", "Tử Vi", "Tham Lang", "Cự Môn",
  "Thiên Lương", "Liêm Trinh", "Thất Sát", "Phá Quân"];

function Board() {
  return (
    <div className="relative mx-auto w-full max-w-[420px] aspect-square p-2 rounded-[6px]"
      style={{ background: "var(--surface)", border: "2px solid var(--gold)", outline: "6px double color-mix(in srgb, var(--gold) 45%, transparent)", outlineOffset: 6, boxShadow: "var(--shadow-lift)" }}>
      <div className="grid h-full" style={{ gridTemplate: "repeat(4,1fr)/repeat(4,1fr)" }}>
        {BOARD.map(([chi, r, c], i) => (
          <div key={chi} className="border p-1.5 sm:p-2 flex flex-col justify-between" style={{ gridArea: `${r}/${c}`, borderColor: "var(--line)" }}>
            <div className="font-serif text-[11px] sm:text-xs font-bold" style={{ color: i === 5 ? "var(--accent)" : "var(--ink)" }}>
              {CUNG_MAU[i]}{i === 5 && <span className="ml-1 rounded px-1 text-[9px] align-middle" style={{ background: "var(--accent)", color: "#fff8ee" }}>Mệnh</span>}
            </div>
            <div className="text-[10px] sm:text-[11px] font-medium" style={{ color: i % 3 === 0 ? "var(--good)" : "var(--accent)" }}>{SAO_MAU[i]}</div>
            <div className="text-[9px] sm:text-[10px] text-muted text-right">{chi}</div>
          </div>
        ))}
        <div className="flex flex-col items-center justify-center text-center p-2"
          style={{ gridArea: "2/2/4/4", background: "radial-gradient(circle, var(--gold-soft), transparent 75%)" }}>
          <svg width="46" height="46" viewBox="168 168 176 176" aria-hidden="true">
            <path d="M256 168 L276 236 L344 256 L276 276 L256 344 L236 276 L168 256 L236 236 Z" fill="var(--gold)" />
            <circle cx={256} cy={256} r={11} fill="var(--surface)" />
          </svg>
          <div className="font-serif font-bold text-base sm:text-lg mt-2">Lá số Tử Vi</div>
          <div className="text-[10px] sm:text-xs text-muted">an đủ ~110 sao · Nam phái</div>
        </div>
      </div>
    </div>
  );
}

const SYSTEMS: { key: string; glyph: string; ten: string; y: string; nguon: string }[] = [
  { key: "tuvi", glyph: "命", ten: "Tử Vi Đẩu Số", y: "12 cung luận theo lối «vì… nên…», vận năm – tháng – ngày, hợp đôi, chọn ngày.", nguon: "Nam phái · đối chiếu 3.000 lá số" },
  { key: "thanso", glyph: "9", ten: "Thần số học", y: "Số chủ đạo, biểu đồ ngày sinh, mũi tên, kim tự tháp, năm cá nhân.", nguon: "Sách gốc của David A. Phillips" },
  { key: "tarot", glyph: "✧", ten: "Tarot", y: "Rút bài ngay, không cần ngày sinh. Một lá, ba lá, Thập tự Celtic.", nguon: "Rider–Waite 1909 · sách Waite 1910" },
  { key: "sao", glyph: "☉", ten: "Bản đồ sao", y: "Vị trí thật của các hành tinh lúc bạn sinh, Cung Mọc, 12 nhà.", nguon: "Lịch thiên văn NASA JPL" },
];

export default function Hero({ onStart, onTarot }: { onStart: () => void; onTarot: () => void }) {
  return (
    <section className="grid gap-10">
      <div className="grid lg:grid-cols-[1.05fr_.95fr] gap-10 lg:gap-14 items-center pt-2 sm:pt-6">
        <div className="grid gap-5">
          <div className="eyebrow">Tử Vi · Thần số học · Tarot · Bản đồ sao</div>
          <h2 className="font-serif font-bold leading-[1.12] text-[2.1rem] sm:text-[2.6rem] xl:text-[3.4rem] tracking-tight text-balance">
            Hiểu mình <em className="text-accent whitespace-nowrap">có căn cứ</em>,<br className="hidden xl:block" /> đi đường có hướng.
          </h2>
          <p className="text-base sm:text-lg leading-relaxed text-muted max-w-xl">
            Lá số an chính xác, mỗi lời luận chỉ rõ <b className="text-ink font-semibold">sao nào, cung nào</b> dẫn tới nhận định ấy.
            Kèm vận hạn từng tháng, thần số học, Tarot và bản đồ sao — tất cả từ sách gốc và dữ liệu thật.
            «Có căn cứ» nghĩa là truy được nguồn sách và luật tính, để bạn tham khảo — không phải lời tiên tri chắc chắn.
          </p>
          <div className="flex flex-wrap items-center gap-4">
            <button type="button" className="btn text-base px-6 py-3" onClick={onStart}>Lập lá số miễn phí →</button>
            <button type="button" className="font-semibold text-accent border-b border-gold pb-0.5" onClick={onTarot}>Rút một lá Tarot</button>
          </div>
          <div className="flex flex-wrap gap-3 items-center pt-1">
            <span className="seal">✦ Không phán bừa · Không bán giải hạn</span>
            <span className="text-xs text-muted">Miễn phí · không cần đăng ký</span>
          </div>
        </div>
        <div className="px-3 sm:px-0"><Board /></div>
      </div>

      <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {SYSTEMS.map((s) => (
          <button key={s.key} type="button" onClick={s.key === "tarot" ? onTarot : onStart}
            className="card card-accent lift text-left p-5 grid gap-2 content-start">
            <span className="w-11 h-11 rounded-full grid place-items-center font-serif text-xl font-bold"
              style={{ background: "var(--gold-soft)", color: "var(--accent)" }}>{s.glyph}</span>
            <span className="font-serif font-bold text-lg mt-1">{s.ten}</span>
            <span className="text-sm text-muted leading-relaxed">{s.y}</span>
            <span className="text-[11px] mt-1" style={{ color: "var(--gold)" }}>{s.nguon}</span>
          </button>
        ))}
      </div>
    </section>
  );
}
