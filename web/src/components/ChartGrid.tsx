"use client";

import { ChartInfo, LuuStar, Palace, Star, tamPhuong } from "@/lib/api";

// Vị trí 12 cung trên lưới 4×4 (hàng, cột) theo địa bàn truyền thống
const CELL: Record<number, [number, number]> = {
  5: [1, 1], 6: [1, 2], 7: [1, 3], 8: [1, 4],
  4: [2, 1], 9: [2, 4],
  3: [3, 1], 10: [3, 4],
  2: [4, 1], 1: [4, 2], 0: [4, 3], 11: [4, 4],
};

const HOA_SHORT: Record<string, string> = { "Hóa Lộc": "Lộc", "Hóa Quyền": "Quyền", "Hóa Khoa": "Khoa", "Hóa Kỵ": "Kỵ" };
const HIDE_GROUPS = new Set(["tu_hoa", "trang_sinh", "bac_si", "thai_tue", "tuan_triet"]);

function brightColor(b: string | null) {
  if (b === "H") return "text-bad";
  if (b === "M" || b === "V") return "text-good";
  return "text-ink";
}

function MinorStar({ s, highlight }: { s: Star; highlight: boolean }) {
  const color = s.nature === "cat" ? "text-good" : s.nature === "hung" ? "text-bad" : "text-muted";
  return (
    <span className={`${color} ${highlight ? "bg-hl rounded px-0.5" : ""} whitespace-nowrap`}>
      {s.name}
      {s.bright === "H" ? <sup className="text-[9px]">H</sup> : null}
    </span>
  );
}

export default function ChartGrid({
  palaces,
  info,
  selected,
  onSelect,
  highlight,
  luu,
  luuLabel,
}: {
  palaces: Palace[];
  info: ChartInfo;
  selected: number;
  onSelect: (pos: number) => void;
  highlight: { positions: number[]; stars: string[] } | null;
  luu?: LuuStar[];
  luuLabel?: string;
}) {
  const tp = tamPhuong(selected);
  const hlPos = new Set(highlight?.positions ?? []);
  const hlStars = new Set(highlight?.stars ?? []);

  return (
    <div className="khung"><div className="grid grid-cols-4 grid-rows-4 gap-px bg-line text-[11px] sm:text-xs select-none">
      {palaces.map((p) => {
        const [r, c] = CELL[p.pos];
        const main = p.stars.filter((s) => s.group === "chinh");
        const minor = p.stars.filter((s) => s.group !== "chinh" && !HIDE_GROUPS.has(s.group));
        const hoa = p.stars.filter((s) => s.group === "tu_hoa");
        const ring = p.stars.filter((s) => s.group === "trang_sinh")[0];
        const tt = p.stars.filter((s) => s.group === "tuan_triet");
        const isSel = p.pos === selected;
        const inTp = tp.includes(p.pos);
        const isHl = hlPos.has(p.pos);
        const luuHere = (luu ?? []).filter((s) => s.pos === p.pos);
        return (
          <button
            key={p.pos}
            type="button"
            onClick={() => onSelect(p.pos)}
            style={{ gridRow: r, gridColumn: c }}
            className={`relative overflow-hidden text-left p-1 sm:p-2 min-h-[120px] sm:min-h-[150px] flex flex-col gap-0.5 transition-colors
              ${isHl ? "bg-hl" : isSel ? "bg-gold-soft" : inTp ? "bg-surface-2" : "bg-surface"}
              ${isSel ? "outline-2 -outline-offset-2 outline-accent z-10" : ""}`}
          >
            <div className="flex items-start justify-between gap-1">
              <span className="font-semibold min-w-0 text-accent text-[11px] sm:text-xs">
                {p.name}
                {p.is_than && <span className="ml-1 inline-block bg-accent text-surface px-1">Thân</span>}
              </span>
              <span className="shrink-0 text-muted text-[10px]">{p.dai_van[0]}</span>
            </div>
            <div className="flex flex-col">
              {main.length ? (
                main.map((s) => (
                  <span key={s.name} className={`font-bold text-[11px] sm:text-[13px] leading-tight ${brightColor(s.bright)} ${hlStars.has(s.name) ? "bg-hl rounded px-0.5" : ""}`}>
                    {s.name}
                    {s.bright && <span className="font-normal text-[10px] ml-0.5">({s.bright})</span>}
                    {s.hoa && (
                      <span className={`ml-1 inline-block rounded px-0.5 sm:px-1 text-[9px] sm:text-[10px] font-semibold ${s.hoa === "Hóa Kỵ" ? "bg-bad-soft text-bad" : "bg-good-soft text-good"}`}>
                        {HOA_SHORT[s.hoa]}
                      </span>
                    )}
                  </span>
                ))
              ) : (
                <span className="text-muted italic">Vô chính diệu</span>
              )}
            </div>
            <div className="flex flex-wrap gap-x-1.5 leading-tight">
              {minor.map((s) => {
                const h = hoa.find((x) => s.hoa === x.name);
                return (
                  <span key={s.name}>
                    <MinorStar s={s} highlight={hlStars.has(s.name)} />
                    {h && <span className={`ml-0.5 text-[10px] font-semibold ${s.hoa === "Hóa Kỵ" ? "text-bad" : "text-good"}`}>{HOA_SHORT[s.hoa!]}</span>}
                  </span>
                );
              })}
            </div>
            {luuHere.length > 0 && (
              <div className="flex flex-wrap gap-x-1.5 leading-tight text-[10px] text-gold font-medium">
                {luuHere.map((s) => (
                  <span key={s.name}>{s.name}</span>
                ))}
              </div>
            )}
            {/* chân ô: điện thoại hẹp thì tự xuống dòng thay vì đè chữ lên nhau */}
            <div className="mt-auto flex flex-wrap items-end justify-between gap-x-1 gap-y-0.5 text-[10px] text-muted leading-tight">
              <span className="whitespace-nowrap">{ring?.name}</span>
              <span className="flex flex-wrap justify-end gap-1">
                {tt.map((t) => (
                  <span key={t.name} className="rounded bg-ink text-bg px-1 whitespace-nowrap">{t.name}</span>
                ))}
                <span className="whitespace-nowrap">{p.can} {p.chi}</span>
              </span>
            </div>
          </button>
        );
      })}

      <div className="bg-surface p-3 sm:p-4 flex flex-col justify-center gap-1 text-[12px] sm:text-sm"
        style={{ gridRow: "2 / span 2", gridColumn: "2 / span 2" }}>
        <div className="font-serif text-base sm:text-xl font-bold text-accent truncate">{info.name || "Lá số Tử Vi"}</div>
        <div>{info.am_duong} · {info.can_chi.nam}</div>
        <div className="text-muted">
          Dương lịch: {info.solar.split("-").reverse().join("/")} · {info.hour}
        </div>
        <div className="text-muted">
          Âm lịch: {info.lunar.day}/{info.lunar.month}{info.lunar.leap ? " (nhuận)" : ""}/{info.lunar.year} · {info.gio_sinh}
        </div>
        <div>Tháng {info.can_chi.thang} · Ngày {info.can_chi.ngay} · Giờ {info.can_chi.gio}</div>
        <div><b>Mệnh:</b> {info.ban_menh.ten} · <b>Cục:</b> {info.cuc.ten}</div>
        <div className="text-muted">{info.menh_cuc} · {info.am_duong_ly}</div>
        <div className="text-muted">Mệnh chủ {info.menh_chu} · Thân chủ {info.than_chu}</div>
        {luuLabel && <div className="mt-1 text-gold font-medium">{luuLabel}</div>}
        <div className="text-[10px] text-muted mt-1">{info.school_name}</div>
      </div>
    </div></div>
  );
}
