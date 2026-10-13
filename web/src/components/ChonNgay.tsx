"use client";

import { useState } from "react";
import { api, Birth, PickedDay, PickResult, track, User } from "@/lib/api";
import CatToc from "./CatToc";
import PartnerPicker from "./PartnerPicker";
import { KeyFacts, Sources } from "./Section";

const tone = (s: number) => (s >= 65 ? "var(--good)" : s >= 45 ? "var(--gold)" : "var(--bad)");
const fmt = (iso: string) => iso.split("-").reverse().join("/");
const today = () => {
  const d = new Date();
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
};

function Reasons({ d }: { d: PickedDay }) {
  return (
    <ul className="grid gap-1 text-sm">
      {d.reasons.map((r, i) => (
        <li key={i} className={r.tone > 0 ? "text-good" : r.tone < 0 ? "text-bad" : ""}>
          {r.tone > 0 ? "✓ " : r.tone < 0 ? "✗ " : "• "}
          <span className="text-ink">{r.text}</span>
        </li>
      ))}
    </ul>
  );
}

export default function ChonNgay({ birth, user, purposes, hairModes, onHighlight }: {
  birth: Birth; user: User | null; purposes: Record<string, string>; hairModes: Record<string, string>;
  onHighlight?: (h: { positions: number[]; stars: string[] }) => void;
}) {
  const [purpose, setPurpose] = useState("cuoi_hoi");
  const [start, setStart] = useState(today());
  const [days, setDays] = useState(60);
  const [partner, setPartner] = useState<Birth | null>(null);
  const [withPartner, setWithPartner] = useState(false);
  const [res, setRes] = useState<PickResult | null>(null);
  const [sel, setSel] = useState<PickedDay | null>(null);
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState(false);

  const run = async () => {
    track("chon_ngay", "chon_ngay", `${purposes[purpose] ?? hairModes[purpose] ?? purpose}`);
    setBusy(true);
    setErr("");
    setSel(null);
    try {
      setRes(await api.pickDays(withPartner && partner ? [birth, partner] : [birth], purpose, start, days));
    } catch (e) {
      setErr((e as Error).message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="grid gap-4">
      <div className="card p-5 grid gap-4">
        <div>
          <h3 className="font-serif font-bold text-lg">Chọn ngày tốt theo lá số riêng</h3>
          <p className="text-sm text-muted">
            Kết hợp lịch truyền thống (Hoàng đạo, 12 Trực, Tam Nương, Nguyệt Kỵ) với lá số của bạn (xung/hợp tuổi, vận
            ngày rơi vào cung nào, Tứ Hóa theo can ngày) — không phải lịch chung cho tất cả mọi người.
          </p>
        </div>
        <div className="grid sm:grid-cols-3 gap-3 text-sm">
          <label className="grid gap-1">
            <span className="text-muted">Việc cần làm</span>
            <select className="input" value={purpose} onChange={(e) => { setPurpose(e.target.value); setRes(null); setSel(null); if (e.target.value === "cat_toc" && days > 90) setDays(90); }}>
              {Object.entries(purposes).map(([k, l]) => <option key={k} value={k}>{l}</option>)}
              <option value="cat_toc">Cắt tóc, làm tóc</option>
            </select>
          </label>
          <label className="grid gap-1">
            <span className="text-muted">Từ ngày</span>
            <input className="input" type="date" value={start} onChange={(e) => setStart(e.target.value)} />
          </label>
          <label className="grid gap-1">
            <span className="text-muted">Trong khoảng</span>
            <select className="input" value={days} onChange={(e) => setDays(Number(e.target.value))}>
              {(purpose === "cat_toc" ? [30, 60, 90] : [30, 60, 90, 180]).map((n) => <option key={n} value={n}>{n} ngày</option>)}
            </select>
          </label>
        </div>
        {purpose === "cat_toc" ? (
          <CatToc birth={birth} modes={hairModes} onHighlight={onHighlight} start={start} days={days} />
        ) : (
          <>
            <label className="flex items-center gap-2 text-sm">
              <input type="checkbox" checked={withPartner} onChange={(e) => setWithPartner(e.target.checked)} />
              Xét thêm lá số người cùng tham gia (vợ/chồng, đối tác…)
            </label>
            {withPartner && <PartnerPicker user={user} exclude={birth} value={partner} onChange={setPartner} title="Người cùng tham gia" />}
            <button type="button" className="btn justify-self-start" disabled={busy || (withPartner && !partner)} onClick={run}>
              {busy ? "Đang xem ngày…" : "Tìm ngày tốt"}
            </button>
          </>
        )}
        {err && <p className="text-bad text-sm">{err}</p>}
      </div>

      {res && purpose !== "cat_toc" && (
        <>
          <KeyFacts title="Tóm tắt kết quả" facts={[
            { label: "Việc", value: res.purpose },
            ...(res.top[0] ? [{ label: "Ngày tốt nhất", value: `${res.top[0].date.slice(8, 10)}/${res.top[0].date.slice(5, 7)}`, score: res.top[0].score,
              note: `${res.top[0].weekday} · âm ${res.top[0].lunar} · ${res.top[0].score}/100` }] : []),
            { label: "Ngày tốt", value: String(res.days.filter((d) => d.tag === "tot_nhat" || d.tag === "tot").length), note: `trong ${res.days.length} ngày` },
            { label: "Nên tránh", value: String(res.days.filter((d) => d.tag === "tranh").length), note: "xung tuổi, Tam Nương…" },
          ]} />
          <div className="card p-5 grid gap-3">
            <h3 className="font-serif font-bold text-lg">5 ngày tốt nhất cho việc {res.purpose.toLowerCase()}</h3>
            {res.top.length === 0 && <p className="text-sm text-muted">Không tìm được ngày phù hợp trong khoảng này — hãy mở rộng thời gian.</p>}
            {res.top.map((d, i) => (
              <div key={d.date} className="rounded-lg border border-good bg-good-soft p-3 grid gap-2">
                <div className="flex flex-wrap justify-between gap-2 items-baseline">
                  <div className="font-semibold">
                    {i + 1}. {d.weekday}, {fmt(d.date)} <span className="font-normal text-muted">(âm lịch {d.lunar} · {d.can_chi})</span>
                  </div>
                  <span className="text-right leading-tight">
                    <span className="text-2xl font-bold tabular-nums" style={{ color: tone(d.score) }}>{d.score}</span>
                    <span className="block text-[11px] text-muted">hợp việc{d.van_rieng !== null ? ` · vận riêng ${d.van_rieng}` : ""}</span>
                  </span>
                </div>
                <Reasons d={d} />
                {d.hours && d.hours.length > 0 && (
                  <div className="text-sm">
                    <b>Giờ tốt (hoàng đạo, không xung tuổi):</b>{" "}
                    {d.hours.map((h) => `${h.chi} (${h.khung})`).join(", ")}
                  </div>
                )}
              </div>
            ))}
          </div>

          <div className="card p-5 grid gap-3">
            <h3 className="font-serif font-bold">Toàn bộ các ngày</h3>
            <p className="text-xs text-muted">Xanh: ngày tốt · Đỏ: nên tránh (xung tuổi, Tam Nương…) · Bấm vào ngày để xem lý do.</p>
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
                <div className="font-semibold">
                  {sel.weekday}, {fmt(sel.date)} — âm lịch {sel.lunar}, ngày {sel.can_chi} · {sel.than} · Trực {sel.truc} · hợp việc {sel.score}{sel.van_rieng !== null ? ` · vận riêng ${sel.van_rieng}` : ""}
                </div>
                <Reasons d={sel} />
              </div>
            )}
            <p className="text-xs text-muted">{res.note}</p>
            <p className="text-xs text-muted">«Vận riêng» là đúng con số ở tab Hôm nay. Ngày vận riêng dưới 40 không được xếp vào «tốt nhất» dù lịch đẹp.</p>
          </div>
        </>
      )}

      <Sources method="Điểm «hợp việc» = lịch truyền thống (Hoàng đạo/Hắc đạo, Trực hợp/kỵ với việc, Tam Nương, Nguyệt Kỵ) + vận riêng theo lá số (40%) + xung/hợp tuổi, Tứ Hóa theo can ngày, vận tháng. Vận riêng dưới 40 thì điểm bị chặn ở 55."
        items={[
          "12 thần Hoàng đạo/Hắc đạo, 12 Trực theo tiết khí, Tam Nương, Nguyệt Kỵ, giờ hoàng đạo: lịch vạn niên truyền thống.",
          "Trực hợp/kỵ từng loại việc: tổng hợp từ Ngọc Hạp Thông Thư và lịch vạn sự phổ biến.",
          "Cắt tóc: Ngọc Hạp Thông Thư (ngày tốt/kiêng theo ngày âm lịch).",
          "Trọng số và ngưỡng là quy ước của ForTun.",
        ]} />
    </div>
  );
}
