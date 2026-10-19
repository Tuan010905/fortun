/** Thẻ Cân lượng (cân xương tính số): bảng 4 phần cộng lại + vị trí trên thang 2,1–7,1 lượng + ý nghĩa. */
import type { CanLuong as CL } from "@/lib/api";

export default function CanLuong({ d }: { d: CL }) {
  const pct = ((d.tong - d.thang_do.min) / (d.thang_do.max - d.thang_do.min)) * 100;
  return (
    <section className="card p-5 grid gap-3">
      <div>
        <h3 className="font-serif font-bold text-lg">Cân lượng (cân xương tính số)</h3>
        <p className="text-xs text-muted">Cộng «trọng lượng» của năm, tháng, ngày, giờ sinh âm lịch. 1 lượng = 10 chỉ.</p>
      </div>
      <div className="grid grid-cols-4 gap-2 text-center text-sm">
        {d.parts.map((p) => (
          <div key={p.muc} className="rounded-lg p-2" style={{ background: "var(--surface-2)" }}>
            <div className="text-[11px] uppercase tracking-wider text-muted">{p.muc}</div>
            <div className="text-xs leading-tight">{p.ten}</div>
            <div className="font-semibold mt-0.5">{p.chu}</div>
          </div>
        ))}
      </div>
      <div className="flex flex-wrap items-baseline gap-x-3">
        <span className="text-muted text-sm">Tổng:</span>
        <span className="font-serif font-bold text-2xl text-accent">{d.tong_chu}</span>
      </div>
      <div className="grid gap-1">
        <div className="relative h-2 rounded-full" style={{ background: "linear-gradient(90deg, var(--line), var(--gold))" }}>
          <span className="absolute -top-1 w-4 h-4 rounded-full border-2" aria-hidden="true"
            style={{ left: `calc(${pct}% - .5rem)`, background: "var(--accent)", borderColor: "var(--surface)" }} />
        </div>
        <div className="flex justify-between text-[11px] text-muted"><span>2 lượng 1 chỉ (nhẹ nhất)</span><span>7 lượng 1 chỉ (nặng nhất)</span></div>
      </div>
      {d.giai && <p className="text-sm leading-relaxed rounded-lg p-3" style={{ background: "var(--gold-soft)" }}>{d.giai}</p>}
      <p className="text-xs text-muted">Nguồn: {d.nguon}. {d.ghi_chu} Phép này độc lập với lá số Tử Vi — hai kết quả có thể không giống nhau.</p>
    </section>
  );
}
