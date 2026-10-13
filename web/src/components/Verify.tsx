"use client";

import { useEffect, useState } from "react";
import { api, Birth, Question, track } from "@/lib/api";
import { KeyFacts, Sources } from "./Section";

const ANSWERS: [string, string][] = [
  ["dung", "Đúng"],
  ["gan_dung", "Gần đúng"],
  ["khong_dung", "Không đúng"],
  ["khong_nho", "Không nhớ"],
];

type RectResult = Awaited<ReturnType<typeof api.rectify>>["results"];

export default function Verify({
  birth,
  eventKinds,
  onHighlight,
}: {
  birth: Birth;
  eventKinds: Record<string, string>;
  onHighlight: (h: { positions: number[]; stars: string[] }) => void;
}) {
  const [qs, setQs] = useState<Question[]>([]);
  const [ans, setAns] = useState<Record<string, string>>({});
  const [result, setResult] = useState<{ match: number | null; label: string; answered: number } | null>(null);
  const [events, setEvents] = useState<{ year: number; kind: string }[]>([
    { year: new Date().getFullYear() - 5, kind: "chuyen_nha" },
    { year: new Date().getFullYear() - 3, kind: "thang_tien" },
  ]);
  const [rect, setRect] = useState<RectResult | null>(null);
  const [err, setErr] = useState("");

  useEffect(() => {
    api.questions(birth).then((d) => { setQs(d.questions); setAns({}); setResult(null); }).catch((e) => setErr(e.message));
  }, [birth]);

  const answer = (id: string, v: string) => {
    const next = { ...ans, [id]: v };
    track("kiem_chung", "kiem_chung", `${qs.find((q) => q.id === id)?.question ?? id} → ${v}`);
    setAns(next);
    api.score(next).then(setResult).catch(() => {});
  };

  return (
    <div className="grid gap-4">
      {(result || rect) && (
        <KeyFacts title="Tóm tắt kết quả" facts={[
          ...(result ? [{ label: "Độ khớp lá số", value: result.match !== null ? `${result.match}%` : "—", note: result.label,
            score: result.match ?? undefined }, { label: "Đã trả lời", value: `${result.answered}/${qs.length}`, note: "câu hỏi quá khứ" }] : []),
          ...(rect && rect[0] ? [{ label: "Giờ sinh khớp nhất", value: rect[0].label, note: `${rect[0].matched}/${rect[0].total} sự kiện · Mệnh ${rect[0].menh}` }] : []),
        ]} />
      )}
      <div className="card p-5 grid gap-4">
        <div>
          <h3 className="font-serif font-bold text-lg">Kiểm chứng quá khứ</h3>
          <p className="text-sm text-muted">
            Trước khi tin vào dự báo tương lai, hãy xem lá số nói đúng quá khứ của bạn đến đâu. Mỗi câu hỏi dựa trên
            sao lưu của năm đó — bấm “căn cứ” để xem trên lá số.
          </p>
        </div>
        {err && <p className="text-bad text-sm">{err}</p>}
        {qs.length === 0 && !err && <p className="text-sm text-muted">Chưa đủ dữ liệu quá khứ (cần từ 17 tuổi trở lên).</p>}
        <div className="grid gap-3">
          {qs.map((q) => (
            <div key={q.id} className="rounded-lg border border-line p-3 grid gap-2">
              <div className="text-sm">{q.question}</div>
              <button type="button" className="text-xs text-muted text-left underline"
                onClick={() => onHighlight({ positions: q.positions, stars: [] })}>căn cứ: {q.basis}</button>
              <div className="flex flex-wrap gap-1.5">
                {ANSWERS.map(([v, l]) => (
                  <button key={v} type="button" className="btn-ghost" aria-pressed={ans[q.id] === v} onClick={() => answer(q.id, v)}>{l}</button>
                ))}
              </div>
            </div>
          ))}
        </div>
        {result && (
          <div className="rounded-xl p-4 flex items-center gap-4" style={{ background: "var(--gold-soft)" }}>
            <div className="text-3xl font-bold tabular-nums">{result.match ?? "–"}{result.match !== null && "%"}</div>
            <div className="text-sm"><div className="font-semibold">Độ khớp lá số</div><div>{result.label}</div>
              <div className="text-xs text-muted">Đã trả lời {result.answered}/{qs.length} câu</div></div>
          </div>
        )}
      </div>

      <div className="card p-5 grid gap-4">
        <div>
          <h3 className="font-serif font-bold text-lg">Định giờ sinh bằng sự kiện đời</h3>
          <p className="text-sm text-muted">
            Không chắc giờ sinh? Nhập 3–8 sự kiện lớn đã xảy ra. Hệ thống thử cả 12 giờ và xếp hạng giờ nào khớp nhất với đời bạn.
          </p>
        </div>
        <div className="grid gap-2">
          {events.map((e, i) => (
            <div key={i} className="grid grid-cols-[6rem_1fr_auto] gap-2">
              <input className="input" type="number" value={e.year} aria-label="Năm"
                onChange={(ev) => setEvents(events.map((x, j) => (j === i ? { ...x, year: Number(ev.target.value) } : x)))} />
              <select className="input" value={e.kind} aria-label="Sự kiện"
                onChange={(ev) => setEvents(events.map((x, j) => (j === i ? { ...x, kind: ev.target.value } : x)))}>
                {Object.entries(eventKinds).map(([k, l]) => <option key={k} value={k}>{l}</option>)}
              </select>
              <button type="button" className="btn-ghost" aria-label="Xóa sự kiện"
                onClick={() => setEvents(events.filter((_, j) => j !== i))}>✕</button>
            </div>
          ))}
          <div className="flex gap-2">
            <button type="button" className="btn-ghost" disabled={events.length >= 15}
              onClick={() => setEvents([...events, { year: new Date().getFullYear() - 1, kind: "cuoi_hoi" }])}>+ Thêm sự kiện</button>
            <button type="button" className="btn" disabled={events.length < 2}
              onClick={() => {
                track("dinh_gio", "kiem_chung", events.map((e) => `${e.year}: ${eventKinds[e.kind] ?? e.kind}`).join("; "));
                api.rectify(birth, events).then((d) => setRect(d.results)).catch((e) => setErr(e.message));
              }}>
              Tìm giờ sinh khớp nhất
            </button>
          </div>
        </div>
        {rect && (
          <div className="grid gap-1.5">
            {rect.slice(0, 6).map((r, i) => (
              <div key={r.hour_chi} className={`grid grid-cols-[1.5rem_10rem_1fr_auto] items-center gap-2 text-sm ${i === 0 ? "font-semibold" : ""}`}>
                <span className="text-muted">{i + 1}.</span>
                <span>{r.label}</span>
                <div className="h-2 rounded-full bg-surface-2 overflow-hidden">
                  <div className="h-full rounded-full bg-gold" style={{ width: `${r.percent}%` }} />
                </div>
                <span className="tabular-nums text-muted">{r.matched}/{r.total} sự kiện · Mệnh {r.menh}</span>
              </div>
            ))}
            <p className="text-xs text-muted mt-1">Kết quả mang tính tham khảo; càng nhiều sự kiện, kết quả càng đáng tin.</p>
          </div>
        )}
      </div>

      <Sources method="Mỗi câu hỏi lấy từ sao lưu của một năm đã qua (vd lưu Hóa Lộc vào Tài Bạch → năm đó tiền bạc khá hơn). Định giờ: thử cả 12 giờ sinh, đếm sự kiện bạn nhập khớp với vận năm của từng giờ."
        items={[
          "Quy tắc «sao lưu vào cung → sự kiện»: tổng hợp từ sách Tử Vi Nam phái, ghi trong mã nguồn (verify.py).",
          "Độ khớp chỉ cho biết lá số mô tả quá khứ của bạn tốt đến đâu theo các quy tắc này, không chứng minh dự báo tương lai sẽ đúng.",
        ]} />
    </div>
  );
}
