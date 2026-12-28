"use client";

import { useEffect, useMemo, useState } from "react";
import { api, Birth, Question, RectifyResult, track, VerifyResult } from "@/lib/api";
import { KeyFacts, Sources } from "./Section";

const KEY = "tuvi.kiem_chung";
const BUOI: [string, string][] = [["", "Chưa biết buổi nào"], ["sang", "Buổi sáng, 5h–11h"], ["chieu", "Trưa hoặc chiều, 11h–17h"], ["toi", "Buổi tối, 17h–23h"], ["dem", "Ban đêm, 23h–5h"]];
const KET_QUA = { khop: ["Khớp", "text-good"], lech: ["Lệch", "text-bad"], nhu_nhau: ["Bạn thấy như nhau", "text-muted"] } as const;
const DU_VIEC = 4;

type Row = { year: string; kind: string };
const hoSo = (b: Birth) => [b.gender, b.year, b.month, b.day, b.hour, b.minute, b.calendar].join("-");

function docCu(key: string): Record<string, string> {
  try {
    const x = JSON.parse(localStorage.getItem(KEY) || "null");
    return x?.key === key ? x.ans : {};
  } catch { return {}; }
}

/** Hai năm đã qua, chọn một: đoán bừa đúng một nửa, nên trúng nhiều hơn hẳn mới đáng kể. */
function KiemChung({ birth, onHighlight }: { birth: Birth; onHighlight: (h: { positions: number[]; stars: string[] }) => void }) {
  const key = hoSo(birth);
  const [qs, setQs] = useState<Question[] | null>(null);
  const [ans, setAns] = useState<Record<string, string>>({});
  const [i, setI] = useState(0);
  const [kq, setKq] = useState<VerifyResult | null>(null);
  const [err, setErr] = useState("");
  const [chep, setChep] = useState("");

  useEffect(() => {
    let con = true;
    api.questions(birth).then(({ questions }) => {
      if (!con) return;
      const cu = Object.fromEntries(Object.entries(docCu(key)).filter(([id]) => questions.some((q) => q.id === id)));
      const dau = questions.findIndex((q) => !cu[q.id]);
      setQs(questions); setAns(cu); setI(dau < 0 ? questions.length : dau); setKq(null);
      if (dau < 0 && questions.length) api.score(birth, cu).then((r) => con && setKq(r)).catch((e) => setErr(e.message));
    }).catch((e) => con && setErr(e.message));
    return () => { con = false; };
  }, [birth, key]);

  const luu = (a: Record<string, string>) => { setAns(a); try { localStorage.setItem(KEY, JSON.stringify({ key, ans: a })); } catch {} };
  const chon = (q: Question, v: string) => {
    const next = { ...ans, [q.id]: v };
    track("kiem_chung", "kiem_chung", `${q.question} → ${v}`);
    luu(next);
    setI(i + 1);
    if (i + 1 >= (qs?.length ?? 0)) api.score(birth, next).then(setKq).catch((e) => setErr(e.message));
  };
  const lamLai = () => { luu({}); setI(0); setKq(null); setChep(""); };
  const gui = async () => {
    if (!kq) return;
    const t = `ForTun · Kiểm chứng: khớp ${kq.hits}/${kq.answered} câu${kq.ties ? `, ${kq.ties} câu như nhau` : ""} (đoán bừa trung bình trúng một nửa). `
      + kq.areas.map((a) => `${a.ten} ${a.khop}/${a.tong}`).join(" · ");
    try {
      if (navigator.share) await navigator.share({ text: t });
      else { await navigator.clipboard.writeText(t); setChep("Đã chép, bạn dán vào tin nhắn nhé."); }
    } catch (e) { if ((e as Error).name !== "AbortError") setChep(t); }
  };

  const q = qs?.[i];
  return (
    <div className="card p-5 grid gap-4">
      <div className="grid gap-1.5">
        <h3 className="font-serif font-bold text-lg">Kiểm chứng quá khứ</h3>
        <p className="text-sm text-muted">
          Mỗi câu có hai năm đã qua. Bạn chọn năm đúng hơn, rồi app so với điểm lá số chấm cho hai năm ấy. Đoán bừa cũng trúng một nửa, nên trúng nhiều hơn hẳn mới đáng kể.
          Năm tính từ Tết tới Tết. Đừng mở Vận năm trước khi trả lời.
        </p>
      </div>
      {err && <p className="text-bad text-sm">{err}</p>}
      {qs?.length === 0 && <p className="text-sm text-muted">Hồ sơ này còn ít tuổi, chưa đủ năm đã qua để so.</p>}
      {q && qs && (
        <section className="grid gap-3" aria-live="polite">
          <div className="flex items-center justify-between text-xs text-muted">
            <span>{q.mang}</span><span className="tabular-nums">Câu {i + 1}/{qs.length}</span>
          </div>
          <div className="h-1 bg-surface-2"><div className="h-full bg-gold" style={{ width: `${(100 * i) / qs.length}%` }} /></div>
          <p className="font-serif text-lg leading-snug">{q.question}</p>
          <div className="grid grid-cols-2 gap-2.5">
            {q.years.map((y) => (
              <button key={y.year} type="button" className="border border-line hover:border-gold p-4 grid gap-0.5 text-center" aria-pressed={ans[q.id] === String(y.year)}
                onClick={() => chon(q, String(y.year))}>
                <span className="font-serif font-bold text-2xl">{y.year}</span>
                <span className="text-xs text-muted">{y.can_chi} · {y.tuoi} tuổi</span>
              </button>
            ))}
          </div>
          <div className="flex flex-wrap gap-2">
            <button type="button" className="btn-ghost" onClick={() => chon(q, "nhu_nhau")}>Như nhau</button>
            <button type="button" className="btn-ghost" onClick={() => chon(q, "khong_nho")}>Không nhớ</button>
            {i > 0 && <button type="button" className="btn-ghost ml-auto" onClick={() => setI(i - 1)}>← Câu trước</button>}
          </div>
        </section>
      )}
      {kq && !q && (
        <section className="grid gap-4">
          <KeyFacts title="Kết quả" facts={[
            { label: "Khớp", value: `${kq.hits}/${kq.answered}`, note: kq.ties ? `${kq.ties} câu bạn thấy như nhau` : "đoán bừa trúng khoảng một nửa" },
            ...kq.areas.map((a) => ({ label: a.ten, value: `${a.khop}/${a.tong}` })),
          ]} />
          <div className="grid gap-1.5">
            <p className="font-serif font-bold text-lg">{kq.label}</p>
            {kq.text && <p className="text-sm">{kq.text}</p>}
            {kq.areas.length > 0 && <p className="text-xs text-muted">Mỗi mảng chỉ có một, hai câu, nên đừng vội kết luận cho riêng mảng nào.</p>}
          </div>
          {kq.detail.length > 0 && (
            <details className="text-sm">
              <summary className="cursor-pointer font-semibold">Xem lại từng câu</summary>
              <div className="grid gap-3 mt-3">
                {kq.detail.map((d) => (
                  <button key={d.id} type="button" className="text-left grid gap-0.5 border-t border-line pt-2.5" onClick={() => onHighlight({ positions: d.positions, stars: [] })}>
                    <span>{qs?.find((x) => x.id === d.id)?.question} <b className={KET_QUA[d.ket_qua][1]}>{KET_QUA[d.ket_qua][0]}</b></span>
                    <span className="text-muted">{d.text}</span>
                  </button>
                ))}
              </div>
            </details>
          )}
          <div className="flex flex-wrap gap-2">
            {kq.level !== "thieu" && <button type="button" className="btn" onClick={gui}>Gửi kết quả</button>}
            <button type="button" className="btn-ghost" onClick={lamLai}>Làm lại</button>
          </div>
          {chep && <p className="text-xs text-muted break-words" role="status">{chep}</p>}
          <p className="text-xs text-muted">Phần gửi đi chỉ có số câu khớp, không có ngày sinh. Gộp kết quả của nhiều người mới biết app đúng thật hay do may.</p>
        </section>
      )}
    </div>
  );
}

function DinhGio({ birth, eventKinds }: { birth: Birth; eventKinds: Record<string, string> }) {
  const [rows, setRows] = useState<Row[]>(() => Array.from({ length: DU_VIEC }, () => ({ year: "", kind: "" })));
  const [buoi, setBuoi] = useState("");
  const [kq, setKq] = useState<RectifyResult | null>(null);
  const [dang, setDang] = useState(false);
  const [err, setErr] = useState("");
  const du = useMemo(() => rows.filter((r) => r.kind && /^\d{4}$/.test(r.year)), [rows]);
  const sua = (i: number, x: Partial<Row>) => { setRows(rows.map((r, j) => (j === i ? { ...r, ...x } : r))); setKq(null); };
  const tim = () => {
    const events = du.map((r) => ({ year: Number(r.year), kind: r.kind }));
    track("dinh_gio", "kiem_chung", events.map((e) => `${e.year}: ${eventKinds[e.kind] ?? e.kind}`).join("; "));
    setErr(""); setDang(true);
    api.rectify(birth, events, buoi || null).then(setKq).catch((e) => setErr(e.message)).finally(() => setDang(false));
  };
  return (
    <div className="card p-5 grid gap-4">
      <div className="grid gap-1.5">
        <h3 className="font-serif font-bold text-lg">Định giờ sinh bằng việc đã xảy ra</h3>
        <p className="text-sm text-muted">
          Không chắc giờ sinh? Nhập từ {DU_VIEC} việc lớn mà bạn nhớ đúng năm, càng nhiều càng tốt. App lập lá số cho từng giờ rồi xem giờ nào hợp nhất, và nói rõ kết quả có chắc hay không.
        </p>
      </div>
      <div className="grid gap-2">
        {rows.map((r, i) => (
          <div key={i} className="grid grid-cols-[5.5rem_minmax(0,1fr)_auto] gap-2">
            <input className="input" inputMode="numeric" maxLength={4} placeholder="Năm" value={r.year} aria-label={`Năm của việc ${i + 1}`}
              onChange={(e) => sua(i, { year: e.target.value.replace(/\D/g, "") })} />
            <select className="input" value={r.kind} aria-label={`Việc ${i + 1}`} onChange={(e) => sua(i, { kind: e.target.value })}>
              <option value="">Chọn việc</option>
              {Object.entries(eventKinds).map(([k, l]) => <option key={k} value={k}>{l}</option>)}
            </select>
            <button type="button" className="btn-ghost" aria-label={`Xóa việc ${i + 1}`} disabled={rows.length <= 1}
              onClick={() => { setRows(rows.filter((_, j) => j !== i)); setKq(null); }}>✕</button>
          </div>
        ))}
        <label className="grid gap-1 text-sm">Người nhà nhớ bạn sinh vào buổi nào?
          <select className="input" value={buoi} onChange={(e) => { setBuoi(e.target.value); setKq(null); }}>
            {BUOI.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
          </select>
        </label>
        <div className="flex flex-wrap gap-2">
          <button type="button" className="btn-ghost" disabled={rows.length >= 15} onClick={() => setRows([...rows, { year: "", kind: "" }])}>+ Thêm việc</button>
          <button type="button" className="btn" disabled={du.length < DU_VIEC || dang} onClick={tim}>
            {dang ? "Đang so các giờ…" : du.length < DU_VIEC ? `Còn thiếu ${DU_VIEC - du.length} việc` : "Tìm giờ sinh hợp nhất"}
          </button>
        </div>
        {err && <p className="text-bad text-sm">{err}</p>}
      </div>
      {kq && (
        <section className="grid gap-3" aria-live="polite">
          <div className="grid gap-1.5">
            <p className="font-serif font-bold text-lg">{kq.label}</p>
            <p className="text-sm">{kq.text}</p>
          </div>
          {kq.results.length > 0 && kq.level !== "thieu" && (
            <div className="grid gap-2">
              {kq.results.map((r, i) => (
                <div key={r.hour_chi} className={`grid grid-cols-[1.4rem_minmax(0,1fr)_auto] items-center gap-x-2 gap-y-1 text-sm ${i === 0 && kq.level === "ro" ? "font-semibold" : ""}`}>
                  <span className="text-muted">{i + 1}.</span>
                  <span>{r.label} · Mệnh ở {r.menh}{r.current && <span className="text-muted font-normal"> (giờ trong hồ sơ)</span>}</span>
                  <span className="tabular-nums text-muted">{r.percent}</span>
                  <div className="col-start-2 col-span-2 relative h-1.5 bg-surface-2">
                    <div className="h-full bg-gold" style={{ width: `${r.percent}%` }} />
                    <div className="absolute inset-y-[-3px] w-px bg-muted" style={{ left: "50%" }} />
                  </div>
                </div>
              ))}
              <p className="text-xs text-muted">Thang 0–100. Vạch giữa là 50, mức của một giờ bất kỳ không liên quan gì tới bạn.</p>
            </div>
          )}
        </section>
      )}
    </div>
  );
}

export default function Verify({ birth, eventKinds, onHighlight }: {
  birth: Birth;
  eventKinds: Record<string, string>;
  onHighlight: (h: { positions: number[]; stars: string[] }) => void;
}) {
  return (
    <div className="grid gap-4">
      <KiemChung key={hoSo(birth)} birth={birth} onHighlight={onHighlight} />
      <DinhGio key={`g${hoSo(birth)}`} birth={birth} eventKinds={eventKinds} />
      <Sources method="Kiểm chứng: mỗi mảng lấy hai cặp năm mà lá số chấm chênh nhau nhiều nhất trong 12 năm gần đây, đúng con số ở Vận năm. Định giờ: xếp hạng năm của từng việc trong lá số của từng giờ, rồi thử đặt các việc ấy vào năm bất kỳ 400 lần để biết kết quả có dễ gặp do may không."
        items={[
          "Khớp ở đây chỉ cho biết điểm từng năm mô tả quá khứ của bạn tốt tới đâu, không chứng minh dự báo sắp tới sẽ đúng.",
          "Trí nhớ cũng có thể sai. Câu nào không chắc thì chọn «Không nhớ», đừng đoán.",
          "Chuyển nhà không có trong danh sách việc, vì luật của nó (lưu Thiên Mã) rơi vào cùng một chỗ ở mọi giờ sinh nên không phân biệt được giờ nào.",
        ]} />
    </div>
  );
}
