"use client";

import { useEffect, useState } from "react";
import { api, Birth, HaircutDay, HaircutResult } from "@/lib/api";
import { RichText } from "./Narrative";

const tone = (s: number) => (s >= 62 ? "var(--good)" : s >= 45 ? "var(--gold)" : "var(--bad)");
const fmt = (iso: string) => iso.split("-").reverse().join("/");
const today = () => {
  const d = new Date();
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
};
const SRC_STYLE: Record<string, string> = {
  "Ngọc Hạp Ký": "bg-gold-soft text-ink", "Bành Tổ bách kỵ": "bg-gold-soft text-ink", "Dân gian": "bg-surface-2 text-muted",
  "Lịch": "bg-surface-2 text-muted", "Lá số": "bg-accent-soft text-accent",
};

function Reasons({ d, onHighlight }: { d: HaircutDay; onHighlight?: (h: { positions: number[]; stars: string[] }) => void }) {
  return (
    <ul className="grid gap-1.5 text-sm">
      {d.reasons.map((r, i) => (
        <li key={i} className={`flex gap-2 items-start ${r.pos !== undefined && onHighlight ? "cursor-pointer" : ""}`}
          onClick={() => r.pos !== undefined && onHighlight?.({ positions: [r.pos], stars: [] })}>
          <span className={r.tone > 0 ? "text-good" : r.tone < 0 ? "text-bad" : "text-muted"}>{r.tone > 0 ? "✓" : r.tone < 0 ? "✗" : "•"}</span>
          <span className="flex-1"><RichText text={r.text} />
            {r.folk && (
              <span className="block text-xs text-muted mt-0.5">
                {r.folk.map((f) => `${f.nguon}: ${f.phieu > 0 ? "tốt" : f.phieu < 0 ? "xấu" : "không nhắc"}`).join(" · ")}
              </span>
            )}
          </span>
          <span className={`shrink-0 rounded px-1.5 py-0.5 text-[10px] font-semibold ${SRC_STYLE[r.src] ?? ""}`}>{r.src}</span>
        </li>
      ))}
    </ul>
  );
}

export default function CatToc({ birth, modes, onHighlight, start: startProp, days: daysProp }: {
  birth: Birth; modes: Record<string, string>; onHighlight?: (h: { positions: number[]; stars: string[] }) => void;
  /** Khi nhúng trong "Chọn ngày tốt": khoảng thời gian do màn hình cha điều khiển */
  start?: string; days?: number;
}) {
  const embedded = startProp !== undefined;
  const [mode, setMode] = useState("thuong");
  const [startOwn, setStart] = useState(today());
  const [daysOwn, setDays] = useState(60);
  const start = startProp ?? startOwn;
  const days = Math.min(daysProp ?? daysOwn, 90);
  const [res, setRes] = useState<HaircutResult | null>(null);
  const [sel, setSel] = useState<HaircutDay | null>(null);
  const [err, setErr] = useState("");
  const [showSrc, setShowSrc] = useState(false);

  useEffect(() => {
    let alive = true;
    setErr("");
    setSel(null);
    api.haircut(birth, mode, start, days).then((r) => alive && setRes(r)).catch((e) => alive && setErr(e.message));
    return () => { alive = false; };
  }, [birth, mode, start, days]);

  return (
    <div className="grid gap-4">
      <div className={embedded ? "grid gap-3" : "card p-5 grid gap-4"}>
        {!embedded && (
          <>
            <h3 className="dau-the">Chọn ngày cắt tóc theo lá số</h3>
            <p className="text-sm text-muted">
              Kết hợp sách cổ <b>Ngọc Hạp Ký</b>, lời kiêng <b>Bành Tổ</b> (ngày Đinh không cắt tóc), các bảng dân gian và lá số
              của {birth.name || "bạn"}: ngày xung tuổi, vận ngày rơi vào cung Mệnh, sao dung mạo, Tứ Hóa theo can ngày.
            </p>
          </>
        )}
        {embedded && (
          <p className="text-sm text-muted">
            Ngày cắt tóc dựa trên sách cổ <b>Ngọc Hạp Ký</b>, lời kiêng <b>Bành Tổ</b> (ngày Đinh không cắt tóc), bảng dân gian
            và lá số của {birth.name || "bạn"}. Chọn kiểu:
          </p>
        )}
        <div className="flex flex-wrap gap-1.5">
          {Object.entries(modes).map(([k, l]) => (
            <button key={k} type="button" className="btn-ghost" aria-pressed={mode === k} onClick={() => setMode(k)}>{l}</button>
          ))}
        </div>
        {mode === "tre_em" && (
          <p className="text-xs text-muted">Chế độ cho bé: hãy lập lá số theo ngày giờ sinh của bé. Theo Ngọc Hạp Ký, kiêng ngày 5 và 30 âm lịch khi cạo tóc máu.</p>
        )}
        {!embedded && (
          <div className="grid grid-cols-2 gap-3 text-sm max-w-md">
            <label className="grid gap-1"><span className="text-muted">Từ ngày</span>
              <input id="ct-start" className="input" type="date" value={start} onChange={(e) => setStart(e.target.value)} /></label>
            <label className="grid gap-1"><span className="text-muted">Trong khoảng</span>
              <select id="ct-days" className="input" value={days} onChange={(e) => setDays(Number(e.target.value))}>
                {[30, 60, 90].map((n) => <option key={n} value={n}>{n} ngày</option>)}
              </select></label>
          </div>
        )}
        {err && <p className="text-bad text-sm">{err}</p>}
      </div>

      {res && (
        <>
          <div className="card p-5 grid gap-3">
            <h3 className="dau-the">5 ngày đẹp nhất · {res.mode.toLowerCase()}</h3>
            {res.top.map((d, i) => (
              <div key={d.date} className="rounded-lg border border-good bg-good-soft p-3 grid gap-2">
                <div className="flex flex-wrap justify-between gap-2 items-baseline">
                  <div className="font-semibold text-tieude">{i + 1}. {d.weekday}, {fmt(d.date)}
                    <span className="font-normal text-muted"> · âm lịch {d.lunar} · ngày {d.can_chi}</span></div>
                  <span className="text-2xl font-bold tabular-nums" style={{ color: tone(d.score) }}>{d.score}</span>
                </div>
                <Reasons d={d} onHighlight={onHighlight} />
                {d.hours && <div className="text-sm"><b className="text-tieude">Giờ đẹp:</b> {d.hours.map((h) => `${h.chi} (${h.khung})`).join(", ")}</div>}
              </div>
            ))}
          </div>

          <div className="card p-5 grid gap-3">
            <h3 className="dau-the">Lịch cắt tóc {days} ngày</h3>
            <p className="text-xs text-muted">Xanh: ngày đẹp · Đỏ: nên tránh (ngày Đinh, xung tuổi, ngày kiêng) · Bấm vào ngày để xem lý do.</p>
            <div className="grid grid-cols-[repeat(auto-fill,minmax(64px,1fr))] gap-1.5">
              {res.days.map((d) => (
                <button key={d.date} type="button" onClick={() => setSel(d)}
                  className={`rounded-md border p-1.5 text-center ${sel?.date === d.date ? "outline-2 outline-gold" : ""}
                    ${d.tag === "tot_nhat" ? "border-good bg-good-soft font-bold" : d.tag === "tot" ? "border-good" : d.tag === "tranh" ? "border-bad bg-bad-soft" : "border-line"}`}>
                  <div className="text-sm">{d.date.slice(8, 10)}/{d.date.slice(5, 7)}</div>
                  <div className="text-[10px] text-muted">ÂL {d.lunar}</div>
                  <div className="h-1 mt-1 rounded-full" style={{ background: tone(d.score) }} />
                </button>
              ))}
            </div>
            {sel && (
              <div className="rounded-lg border border-line p-3 grid gap-2">
                <div className="font-semibold text-tieude">{sel.weekday}, {fmt(sel.date)} — âm lịch {sel.lunar}, ngày {sel.can_chi} · Trực {sel.truc} · điểm {sel.score} ({sel.rating})</div>
                <Reasons d={sel} onHighlight={onHighlight} />
              </div>
            )}
          </div>

          <div className="card p-5 grid gap-2 text-sm">
            <button type="button" className="tieu-de font-serif font-bold text-left text-tieude" onClick={() => setShowSrc((v) => !v)}>
              {showSrc ? "▾" : "▸"} Nguồn và phương pháp
            </button>
            {showSrc && (
              <div className="grid gap-2">
                <p>{res.note}</p>
                <ul className="list-disc pl-5 grid gap-1">
                  {Object.entries(res.sources).map(([k, v]) => <li key={k}>{v}</li>)}
                </ul>
                <p className="text-muted">Thứ tự ưu tiên: kiêng ngày Đinh và ngày xung tuổi (loại hẳn) → Ngọc Hạp Ký → lá số riêng →
                  dân gian (chỉ cộng/trừ nhẹ theo số nguồn đồng thuận). Khi sách cổ và dân gian ngược nhau, hệ thống ghi rõ để bạn tự cân nhắc.</p>
              </div>
            )}
          </div>
        </>
      )}
    </div>
  );
}
