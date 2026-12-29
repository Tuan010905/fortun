"use client";

import { useEffect, useState } from "react";
import { api, Birth, PickedDay, PickResult, track, User } from "@/lib/api";
import { dsNgayNho, useNgayNho } from "@/lib/nha";
import { fmt, iso, tuoiTron } from "@/lib/ngay";
import { suaNgayNho } from "@/lib/nhac";
import CatToc from "./CatToc";
import { ghepCap, useDsHoSo } from "./HoSo";
import { ngayTrong } from "./NgayNhoForm";
import PartnerPicker from "./PartnerPicker";
import { KeyFacts, Sources } from "./Section";

const tone = (s: number) => (s >= 65 ? "var(--good)" : s >= 45 ? "var(--gold)" : "var(--bad)");
const NEN = 65;      // cùng ngưỡng với bộ tính: từ 65 điểm mới gọi là ngày tốt
const VIEC_CUA_TRE = ["hoc_tap", "phong_van", "xuat_hanh"];

const gioKhac = (d: PickedDay) => (d.hours ?? []).filter((h) => h.khung !== d.gio);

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

/** Chọn xong thì ghi vào Lịch để được nhắc, khỏi phải nhớ. */
function GhiLich({ date, viec }: { date: string; viec: string }) {
  const nho = useNgayNho();
  const [loi, setLoi] = useState("");
  const [nam, thang, ngay] = date.split("-").map(Number), ten = viec.slice(0, 30).trim();
  const co = nho.some((x) => x.loai === "viec" && x.lich === "duong" && x.lap === "mot_lan" && x.ten === ten && x.ngay === ngay && x.thang === thang && x.nam === nam);
  if (co) return <p className="text-sm text-good" role="status">Đã ghi vào Lịch. ForTun nhắc trong thông báo sáng hôm trước và sáng hôm đó nếu bạn đã bật thông báo.</p>;
  return (
    <div className="grid gap-1 justify-items-start">
      <button type="button" className="btn-ghost" onClick={() => {
        try { suaNgayNho([...dsNgayNho(), { ...ngayTrong("viec", { ngay, thang, nam }), ten }]).catch((e) => console.warn("nhắc:", e)); } catch (e) { setLoi((e as Error).message); }
      }}>Ghi vào Lịch</button>
      {loi && <p role="alert" className="text-sm text-bad">{loi}</p>}
    </div>
  );
}

export default function ChonNgay({ birth, user, purposes, viecNho, hairModes, onHighlight, mo }: {
  mo?: { viec: string; tu: string } | null;      // việc và ngày bắt đầu chuyển sang từ mục khác: tìm luôn
  birth: Birth; user: User | null; purposes: Record<string, string>; viecNho: string[]; hairModes: Record<string, string>;
  onHighlight?: (h: { positions: number[]; stars: string[] }) => void;
}) {
  const tre = tuoiTron(birth) < 18;
  const viec = Object.entries(purposes).filter(([k]) => !tre || VIEC_CUA_TRE.includes(k));
  const [purpose, setPurpose] = useState(mo?.viec ?? (tre ? "hoc_tap" : "cuoi_hoi"));
  const haiNguoi = purpose === "cuoi_hoi" || purpose === "tinh_cam", ds = useDsHoSo(user);
  const [start, setStart] = useState(mo?.tu ?? iso(new Date()));
  const [days, setDays] = useState(mo ? 30 : 60);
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

  useEffect(() => {
    if (mo) run().then(() => setTimeout(() => document.getElementById("ket-qua-ngay")?.scrollIntoView({ behavior: "instant", block: "start" }), 100));
  }, []);       // eslint-disable-line react-hooks/exhaustive-deps

  const soTot = res ? res.top.filter((d) => d.score >= NEN).length : 0;

  return (
    <div className="grid gap-4">
      <div className="card p-5 grid gap-4">
        <h3 className="dau-the">Chọn ngày tốt theo lá số riêng</h3>
        <p className="text-sm text-muted">
          Kết hợp lịch truyền thống (Hoàng đạo, 12 Trực, Tam Nương, Nguyệt Kỵ) với lá số của bạn (xung/hợp tuổi, vận
          ngày rơi vào cung nào, Tứ Hóa theo can ngày) — không phải lịch chung cho tất cả mọi người.
        </p>
        {tre && <p className="text-sm">{birth.name || "Hồ sơ này"} chưa đủ 18 tuổi nên chỉ có những việc của trẻ. Cưới hỏi, ký kết, nhà cửa thì bấm «Đổi» ở đầu trang để xem bằng hồ sơ người lớn.</p>}
        <div className="grid sm:grid-cols-3 gap-3 text-sm">
          <label className="grid gap-1">
            <span className="text-muted">Việc cần làm</span>
            <select className="input" value={purpose} onChange={(e) => { setPurpose(e.target.value); setRes(null); setSel(null); setPartner(null); if (e.target.value === "cat_toc" && days > 90) setDays(90); }}>
              <optgroup label="Việc lớn">
                {viec.filter(([k]) => !viecNho.includes(k)).map(([k, l]) => <option key={k} value={k}>{l}</option>)}
              </optgroup>
              <optgroup label="Việc hằng ngày">
                {viec.filter(([k]) => viecNho.includes(k)).map(([k, l]) => <option key={k} value={k}>{l}</option>)}
                <option value="cat_toc">Cắt tóc, làm tóc</option>
              </optgroup>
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
              Xét thêm lá số người cùng tham gia ({tre ? "bố, mẹ đi cùng" : "vợ/chồng, đối tác"}…)
            </label>
            {withPartner && <PartnerPicker user={user} exclude={birth} value={partner} onChange={setPartner} title="Người cùng tham gia" loc={haiNguoi ? ghepCap(ds, birth, true) : undefined} />}
            <button type="button" className="btn justify-self-start" disabled={busy || (withPartner && !partner)} onClick={run}>
              {busy ? "Đang xem ngày…" : "Tìm ngày tốt"}
            </button>
          </>
        )}
        {err && <p className="text-bad text-sm">{err}</p>}
      </div>

      {res && purpose !== "cat_toc" && (
        <>
          <div id="ket-qua-ngay" className="scroll-mt-20 -mb-4" />
          <KeyFacts title="Tóm tắt kết quả" facts={[
            { label: "Việc", value: res.purpose },
            ...(res.top[0] ? [{ label: res.top[0].score >= NEN ? "Ngày tốt nhất" : "Ngày khá nhất", value: `${res.top[0].date.slice(8, 10)}/${res.top[0].date.slice(5, 7)}`, score: res.top[0].score,
              note: `${res.top[0].weekday} · âm ${res.top[0].lunar} · ${res.top[0].score}/100` }] : []),
            { label: "Ngày tốt", value: String(res.days.filter((d) => d.score >= NEN && (d.tag === "tot_nhat" || d.tag === "tot")).length), note: `trong ${res.days.length} ngày` },
            { label: "Kém hợp", value: String(res.days.filter((d) => d.tag === "tranh").length), note: "xung tuổi, Tam Nương hoặc dưới 40 điểm" },
          ]} />
          <div className="card p-5 grid gap-3">
            <h3 className="dau-the">{res.top[0] && res.top[0].score < NEN ? "Ngày khá nhất" : "Ngày tốt nhất"} cho việc {res.purpose.toLowerCase()}</h3>
            {res.top[0] && res.top[0].score < NEN && (
              <p className="text-sm">Trong khoảng này không có ngày nào thật hợp (từ {NEN} điểm). Nếu không gấp, hãy mở rộng khoảng thời gian; nếu gấp thì chọn ngày dưới đây.</p>
            )}
            {res.top.length === 0 && <p className="text-sm text-muted">Không tìm được ngày phù hợp trong khoảng này — hãy mở rộng thời gian.</p>}
            {soTot > 0 && soTot < res.top.length && (
              <p className="text-sm">{soTot === 1 ? "Chỉ ngày đầu" : `${soTot} ngày đầu`} thật hợp (từ {NEN} điểm), {res.top.length - soTot === 1 ? "ngày cuối" : "các ngày sau"} ở mức khá.</p>
            )}
            {res.top.map((d, i) => (
              <div key={d.date} className={`rounded-lg border p-3 grid gap-2 ${d.score >= NEN ? "border-good bg-good-soft" : "border-line"}`}>
                <div className="grid grid-cols-[1fr_auto] gap-3 items-start">
                  <div className="font-semibold text-tieude">
                    {i + 1}. {d.weekday}, {fmt(d.date)} <span className="font-normal text-muted">(âm lịch {d.lunar} · {d.can_chi}{d.le ? ` · ${d.le}` : ""})</span>
                  </div>
                  <span className="text-right leading-tight">
                    <span className="text-2xl font-bold tabular-nums" style={{ color: tone(d.score) }}>{d.score}</span>
                    <span className="block text-[11px] text-muted">hợp việc</span>
                    {d.van_rieng !== null && <span className="block text-[11px] text-muted">vận riêng {d.van_rieng}</span>}
                  </span>
                </div>
                {d.luu_y && <p className="text-sm">{d.luu_y}</p>}
                <Reasons d={d} />
                {d.gio && <p className="text-sm"><b className="text-tieude">Giờ hợp nhất với bạn:</b> <span className="tabular-nums">{d.gio}</span></p>}
                {gioKhac(d).length > 0 ? (
                  <p className="text-sm">
                    <b>{d.gio ? "Giờ hoàng đạo khác làm được việc này:" : "Giờ hoàng đạo làm được việc này, không xung tuổi:"}</b>{" "}
                    {gioKhac(d).map((h) => `${h.chi} (${h.khung})`).join(", ")}
                  </p>
                ) : !d.gio && <p className="text-sm">Trong khung giờ làm được việc này không có giờ hoàng đạo hợp cả hai tuổi, chọn giờ tiện là được.</p>}
                <GhiLich date={d.date} viec={res.purpose} />
              </div>
            ))}
          </div>

          <div className="card p-5 grid gap-3">
            <h3 className="dau-the">Toàn bộ các ngày</h3>
            <p className="text-xs text-muted">Xanh: ngày tốt{res.top.some((d) => d.score < NEN) ? " · Viền nâu: khá nhất trong khoảng này" : ""} · Đỏ: kém hợp (xung tuổi, Tam Nương hoặc dưới 40 điểm){res.days.some((d) => d.vuong) ? " · Mờ: ngày nghỉ, ngày Tết khó làm việc này" : ""} · Bấm vào ngày để xem lý do.</p>
            <div className="grid grid-cols-[repeat(auto-fill,minmax(64px,1fr))] gap-1.5">
              {res.days.map((d) => (
                <button key={d.date} type="button" onClick={() => setSel(d)}
                  className={`rounded-md border p-1.5 text-center ${d.vuong ? "opacity-50" : ""} ${sel?.date === d.date ? "outline-2 outline-gold" : ""}
                    ${d.tag === "tot_nhat" ? (d.score >= NEN ? "border-good bg-good-soft font-bold" : "border-gold font-bold") : d.tag === "tot" ? "border-good" : d.tag === "tranh" ? "border-bad bg-bad-soft" : "border-line"}`}>
                  <div className="text-sm">{d.date.slice(8, 10)}/{d.date.slice(5, 7)}</div>
                  <div className="text-[10px] text-muted">ÂL {d.lunar}</div>
                  <div className="h-1 mt-1 rounded-full" style={{ background: tone(d.score) }} />
                </button>
              ))}
            </div>
            {sel && (
              <div className="rounded-lg border border-line p-3 grid gap-2">
                <div className="font-semibold text-tieude">
                  {sel.weekday}, {fmt(sel.date)} — âm lịch {sel.lunar}, ngày {sel.can_chi} · {sel.than} · Trực {sel.truc} · hợp việc {sel.score}{sel.van_rieng !== null ? ` · vận riêng ${sel.van_rieng}` : ""}
                </div>
                {(sel.vuong || sel.le) && <p className="text-sm">{sel.vuong ?? sel.le}.{!sel.vuong && sel.luu_y ? ` ${sel.luu_y}` : ""}</p>}
                <Reasons d={sel} />
                <GhiLich date={sel.date} viec={res.purpose} />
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
          "Ngày nghỉ lễ: Bộ luật Lao động 2019, Nghị quyết 28/2026/QH16 và thông báo nghỉ Tết của Bộ Nội vụ.",
          "Cắt tóc: Ngọc Hạp Thông Thư (ngày tốt/kiêng theo ngày âm lịch).",
          "Trọng số và ngưỡng là quy ước của ForTun.",
        ]} />
    </div>
  );
}
