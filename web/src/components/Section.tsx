/**
 * Khuôn chung cho mọi mục:  ① tiêu đề mục (page.tsx) → ② Tóm tắt nhanh (KeyFacts) → ③ chi tiết → ④ Nguồn & cách tính (Sources).
 * Mục cần nhập trước (Hợp đôi, Chọn ngày, Kiểm chứng, Tarot): ô nhập đứng đầu, Tóm tắt nằm đầu kết quả.
 */
import type { ReactNode } from "react";
import { scoreTone } from "./ScoreDial";

export type Fact = { label: string; value: ReactNode; note?: ReactNode; score?: number };

export function KeyFacts({ title = "Tóm tắt", facts }: { title?: string; facts: Fact[] }) {
  return (
    <section className="card p-4 sm:p-5 grid gap-3" aria-label={title}>
      <h3 className="dau-the">{title}</h3>
      {/* tự chia cột theo bề ngang thật của khung (cột hẹp cạnh lá số → 2 cột, toàn trang → 3–4 cột) */}
      <div className="grid gap-x-5 gap-y-3 grid-cols-[repeat(auto-fit,minmax(8.25rem,1fr))]">
        {facts.map((f) => (
          <div key={f.label} className="border-t pt-2.5 pb-1 grid gap-0.5 content-start border-line">
            <div className="text-xs text-muted">{f.label}</div>
            <div className="font-serif font-bold text-xl leading-snug"
              style={f.score !== undefined ? { color: scoreTone(f.score) } : undefined}>{f.value}</div>
            {f.note && <div className="text-xs text-muted leading-snug">{f.note}</div>}
          </div>
        ))}
      </div>
    </section>
  );
}

export function Sources({ items, method }: { items: ReactNode[]; method?: ReactNode }) {
  return (
    <details className="card p-4 sm:p-5 text-sm group">
      <summary className="cursor-pointer font-serif font-bold text-base flex items-center justify-between gap-2 list-none">
        <span>Nguồn &amp; cách tính</span>
        <span className="font-sans font-normal text-muted text-xs group-open:hidden">Mở ▾</span>
        <span className="font-sans font-normal text-muted text-xs hidden group-open:inline">Đóng ▴</span>
      </summary>
      <div className="grid gap-2 mt-3 text-muted leading-relaxed">
        {method && <p>{method}</p>}
        <ul className="list-disc pl-5 grid gap-1">{items.map((x, i) => <li key={i}>{x}</li>)}</ul>
        <p className="text-xs">Mọi điểm số là quy đổi theo luật truyền thống để dễ so sánh — để tham khảo, không phải xác suất xảy ra.</p>
      </div>
    </details>
  );
}
