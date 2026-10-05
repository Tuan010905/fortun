"use client";

import { Fragment, useState } from "react";
import { NarrParagraph, NarrSection } from "@/lib/api";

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

export function Paragraph({ p, onHighlight }: { p: NarrParagraph; onHighlight: HL }) {
  const border = p.tone > 0 ? "var(--good)" : p.tone < 0 ? "var(--bad)" : "var(--line)";
  const clickable = p.basis.positions.length > 0;
  return (
    <p
      className={`text-sm leading-relaxed border-l-2 pl-3 ${clickable ? "cursor-pointer hover:bg-hl/60 rounded-r" : ""}`}
      style={{ borderColor: border }}
      onClick={clickable ? () => onHighlight(p.basis) : undefined}
      title={clickable ? "Bấm để xem căn cứ trên lá số" : undefined}
    >
      <RichText text={p.text} />
    </p>
  );
}

export default function NarrativeSections({ sections, onHighlight }: { sections: NarrSection[]; onHighlight: HL }) {
  const [collapsed, setCollapsed] = useState<Record<string, boolean>>({});
  return (
    <div className="grid gap-4">
      {sections.map((s) => (
        <section key={s.key} className="grid gap-2">
          <button type="button" className="flex items-center justify-between text-left"
            onClick={() => setCollapsed((c) => ({ ...c, [s.key]: !c[s.key] }))}>
            <h3 className="font-serif font-bold">{s.title}</h3>
            <span className="text-muted text-xs">{collapsed[s.key] ? "Mở ▾" : "Thu ▴"}</span>
          </button>
          {!collapsed[s.key] && (
            <div className="grid gap-2">
              {s.paragraphs.map((p, i) => <Paragraph key={i} p={p} onHighlight={onHighlight} />)}
            </div>
          )}
        </section>
      ))}
      <p className="text-xs text-muted">Mẹo: bấm vào một đoạn để tô sáng các cung, sao làm căn cứ trên lá số.</p>
    </div>
  );
}
