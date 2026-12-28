"use client";

import { Fragment, useState } from "react";
import { feedback, NarrParagraph, NarrSection } from "@/lib/api";
import { BAN_TINH } from "@/lib/engine";

type HL = (h: { positions: number[]; stars: string[] }) => void;

/** Hiển thị văn bản có **in đậm**. */
export function RichText({ text }: { text: string }) {
  const parts = text.split(/(\*\*[^*]+\*\*)/g);
  return (
    <>
      {parts.map((p, i) =>
        p.startsWith("**") && p.endsWith("**") ? <b key={i}>{p.slice(2, -2)}</b> : <Fragment key={i}>{p}</Fragment>,
      )}
    </>
  );
}

const REASONS: [string, string][] = [["chung_chung", "Chung chung"], ["khong_dung", "Không đúng với tôi"], ["kho_hieu", "Khó hiểu"]];

function Feedback({ p, cung, section }: { p: NarrParagraph; cung: string; section: string }) {
  const [vote, setVote] = useState<1 | -1 | 0>(0);
  const [reason, setReason] = useState("");
  const send = (v: 1 | -1, r = "") => {
    setVote(v);
    setReason(r);
    feedback.send({ src: p.src ?? section, cung, section, text: p.text, vote: v, reason: r }).catch(() => {});
  };
  return (
    <div className={`flex flex-wrap items-center gap-1.5 text-xs text-muted mt-1 transition-opacity ${vote === 0 ? "sm:opacity-0 sm:group-hover:opacity-100 focus-within:opacity-100" : ""}`}
      onClick={(e) => e.stopPropagation()}>
      <button type="button" aria-label="Đoạn này đúng / hữu ích" aria-pressed={vote === 1}
        className={`rounded px-1.5 py-0.5 border ${vote === 1 ? "border-good text-good bg-good-soft" : "border-transparent hover:border-line"}`}
        onClick={() => send(1)}>👍</button>
      <button type="button" aria-label="Đoạn này chưa đúng / chung chung" aria-pressed={vote === -1}
        className={`rounded px-1.5 py-0.5 border ${vote === -1 ? "border-bad text-bad bg-bad-soft" : "border-transparent hover:border-line"}`}
        onClick={() => send(-1, reason)}>👎</button>
      {vote === -1 && REASONS.map(([k, l]) => (
        <button key={k} type="button" className="btn-ghost !py-0.5 !px-2 !text-xs" aria-pressed={reason === k} onClick={() => send(-1, k)}>{l}</button>
      ))}
      {vote !== 0 && <span>Cảm ơn bạn — phản hồi giúp luận giải chính xác hơn.</span>}
    </div>
  );
}

export function Paragraph({ p, onHighlight, cung = "", section = "" }: { p: NarrParagraph; onHighlight: HL; cung?: string; section?: string }) {
  const border = p.tone > 0 ? "var(--good)" : p.tone < 0 ? "var(--bad)" : "var(--line)";
  const clickable = p.basis.positions.length > 0;
  return (
    <div className="group border-l-2 pl-3" style={{ borderColor: border }}>
      <p
        className={`text-sm leading-relaxed ${clickable ? "cursor-pointer hover:bg-hl/60 rounded-r" : ""}`}
        onClick={clickable ? () => onHighlight(p.basis) : undefined}
        title={clickable ? "Bấm để xem căn cứ trên lá số" : undefined}
      >
        <RichText text={p.text} />
      </p>
      {p.src && !BAN_TINH && <Feedback p={p} cung={cung} section={section} />}
    </div>
  );
}

export default function NarrativeSections({ sections, onHighlight, cung = "" }: { sections: NarrSection[]; onHighlight: HL; cung?: string }) {
  const [collapsed, setCollapsed] = useState<Record<string, boolean>>({});
  const [moCanCu, setMoCanCu] = useState(false);
  const chot = sections.find((s) => s.key === "chot_lai");
  const rieng = sections.find((s) => s.key === "boi_canh");      // năm cụ thể theo hoàn cảnh: nói ngay dưới kết luận, không giấu
  return (
    <div className="grid gap-4">
      {chot && (
        <section className="border-y py-4 px-4 grid gap-3 border-line" style={{ background: "var(--gold-soft)" }}>
          <h3 className="font-serif font-bold text-xl">{chot.title}</h3>
          {chot.paragraphs.map((p, i) => <Paragraph key={i} p={p} onHighlight={onHighlight} cung={cung} section={chot.key} />)}
        </section>
      )}
      {chot && rieng && (
        <section className="grid gap-2">
          <h3 className="font-serif font-bold text-lg">{rieng.title}</h3>
          {rieng.paragraphs.map((p, i) => <Paragraph key={i} p={p} onHighlight={onHighlight} cung={cung} section={rieng.key} />)}
        </section>
      )}
      {chot && (
        <button type="button" className="btn-ghost justify-self-start" aria-expanded={moCanCu} onClick={() => setMoCanCu(!moCanCu)}>
          {moCanCu ? "Ẩn luận chi tiết" : "Xem luận chi tiết từng sao"}
        </button>
      )}
      {(moCanCu || !chot) && sections.filter((s) => s !== chot && (s !== rieng || !chot)).map((s) => (
        <section key={s.key} className="grid gap-2">
          <button type="button" className="flex items-center justify-between text-left"
            onClick={() => setCollapsed((c) => ({ ...c, [s.key]: !c[s.key] }))}>
            <h3 className="font-serif font-bold text-lg">{s.title}</h3>
            <span className="text-muted text-xs">{collapsed[s.key] ? "Mở ▾" : "Thu ▴"}</span>
          </button>
          {!collapsed[s.key] && (
            <div className="grid gap-2">
              {s.paragraphs.map((p, i) => <Paragraph key={i} p={p} onHighlight={onHighlight} cung={cung} section={s.key} />)}
            </div>
          )}
        </section>
      ))}
      <p className="text-xs text-muted">Mẹo: bấm vào một đoạn để tô sáng căn cứ trên lá số.{!BAN_TINH && " Bấm 👍/👎 để cho biết đoạn nào đúng hoặc còn chung chung."}</p>
    </div>
  );
}
