"use client";

import { BAN_TINH } from "@/lib/engine";
import { Evidence, PalaceNarrative, PalaceReading, Pattern } from "@/lib/api";
import NarrativeSections from "./Narrative";
import { CungExplain } from "./Glossary";

export function ScoreBar({ score, label }: { score: number; label?: string }) {
  const color = score >= 58 ? "var(--good)" : score >= 45 ? "var(--gold)" : "var(--bad)";
  return (
    <div className="flex items-center gap-2">
      {label && <span className="w-36 shrink-0 text-sm">{label}</span>}
      <div className="h-2 flex-1 rounded-full bg-surface-2 overflow-hidden">
        <div className="h-full rounded-full" style={{ width: `${score}%`, background: color }} />
      </div>
      <span className="w-8 text-right text-sm tabular-nums">{score}</span>
    </div>
  );
}

function BasisChip({ e, onHighlight }: { e: Evidence; onHighlight: (h: { positions: number[]; stars: string[] }) => void }) {
  const tone = e.polarity > 0 ? "border-good text-good" : e.polarity < 0 ? "border-bad text-bad" : "border-line text-muted";
  return (
    <button type="button" onClick={() => onHighlight({ positions: e.positions, stars: e.stars })}
      className={`text-left text-xs rounded-md border px-2 py-1 hover:bg-hl ${tone}`} title="Bấm để tô sáng trên lá số">
      ◈ {e.text}
    </button>
  );
}

export function PatternList({ patterns, onHighlight }: { patterns: Pattern[]; onHighlight: (h: { positions: number[]; stars: string[] }) => void }) {
  if (!patterns.length) return null;
  return (
    <div className="grid gap-2">
      {patterns.map((p) => (
        <button key={p.id} type="button" onClick={() => onHighlight({ positions: p.positions, stars: p.stars })}
          className={`text-left rounded-lg p-3 border ${p.polarity > 0 ? "border-good bg-good-soft" : p.polarity < 0 ? "border-bad bg-bad-soft" : "border-line bg-surface-2"}`}>
          <div className="font-semibold">{p.name}</div>
          <div className="text-sm mt-0.5">{p.meaning}</div>
          <div className="text-xs text-muted mt-1">Căn cứ: {p.stars.join(", ")}{p.note ? ` · ${p.note}` : ""}</div>
        </button>
      ))}
    </div>
  );
}

export default function PalacePanel({
  reading,
  narrative,
  onHighlight,
  onAskAI,
  aiEnabled,
}: {
  reading: PalaceReading;
  narrative?: PalaceNarrative;
  onHighlight: (h: { positions: number[]; stars: string[] }) => void;
  onAskAI: () => void;
  aiEnabled: boolean;
}) {
  return (
    <div className="card p-5 grid gap-4">
      <div>
        <div className="text-xs uppercase tracking-wider text-muted">{reading.domain_label} · tại {reading.chi}</div>
        <h2 className="font-serif text-2xl font-bold text-accent">Cung {reading.cung}</h2>
        <p className="text-sm text-muted">Chủ về: {reading.about}</p>
      </div>
      <CungExplain cung={reading.cung} />
      <ScoreBar score={reading.score} label="Độ vượng của cung" />
      {!narrative && <p className="text-sm">
        {reading.summary} <span className="text-muted">Độ chắc chắn: {reading.confidence}.</span>
      </p>}

      {narrative ? (
        <NarrativeSections sections={narrative.sections} onHighlight={onHighlight} cung={narrative.cung} />
      ) : (
        <div className="grid gap-3">
          <h3 className="font-serif font-bold">Luận giải</h3>
          {reading.statements.map((s, i) => (
            <div key={i} className="grid gap-1.5 border-l-2 pl-3"
              style={{ borderColor: s.polarity > 0 ? "var(--good)" : s.polarity < 0 ? "var(--bad)" : "var(--line)" }}>
              <div className="font-semibold">{s.title}</div>
              <p className="text-sm leading-relaxed">{s.text}</p>
              <div className="flex flex-wrap gap-1.5">
                {s.basis.map((e, j) => <BasisChip key={j} e={e} onHighlight={onHighlight} />)}
              </div>
            </div>
          ))}
        </div>
      )}

      {reading.patterns.length > 0 && (
        <div className="grid gap-2">
          <h3 className="font-serif font-bold">Cách cục</h3>
          <PatternList patterns={reading.patterns} onHighlight={onHighlight} />
        </div>
      )}

      {!BAN_TINH && <button type="button" className="btn" onClick={onAskAI} disabled={!aiEnabled}
        title={aiEnabled ? "" : "Cần bật AI trên máy chủ (xem README)"}>
        ✦ Luận sâu cung này bằng AI
      </button>}
    </div>
  );
}
