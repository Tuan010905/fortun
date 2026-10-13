/** Vòng điểm 0–100: cung tròn tô theo điểm, màu theo mức (thuận / bình / cần thận trọng). */
export const scoreTone = (s: number) => (s >= 58 ? "var(--good)" : s >= 45 ? "var(--gold)" : "var(--bad)");

/** Câu nhắc đặt cạnh mọi điểm số: điểm là quy đổi luật truyền thống, không phải xác suất. */
export function ScoreNote({ className = "" }: { className?: string }) {
  return (
    <p className={`text-xs text-muted leading-relaxed ${className}`}>
      ⓘ Điểm 0–100 là cách quy đổi các luật Tử Vi và lịch truyền thống để dễ so sánh — để tham khảo, không phải xác suất
      xảy ra, và không thay cho cân nhắc thực tế (tài chính, sức khỏe, pháp lý).
    </p>
  );
}

export default function ScoreDial({ score, label, size = 112, caption }: { score: number; label?: string; size?: number; caption?: string }) {
  const r = 44, c = 2 * Math.PI * r;
  const pct = Math.max(0, Math.min(100, score)) / 100;
  const col = scoreTone(score);
  return (
    <div className="grid justify-items-center gap-1 shrink-0" style={{ width: size }}>
      <svg viewBox="0 0 100 100" width={size} height={size} role="img" aria-label={`${score} điểm${label ? ", " + label : ""}`}>
        <circle cx="50" cy="50" r={r} fill="var(--surface)" stroke="var(--line)" strokeWidth="6" />
        <circle cx="50" cy="50" r={r} fill="none" stroke={col} strokeWidth="6" strokeLinecap="round"
          strokeDasharray={`${c * pct} ${c}`} transform="rotate(-90 50 50)" />
        <circle cx="50" cy="50" r={r - 9} fill="none" stroke="var(--line)" strokeDasharray="1 3" />
        <text x="50" y="50" textAnchor="middle" dominantBaseline="central" fontSize="30" fontWeight="700"
          fill={col} style={{ fontFamily: "var(--font-serif), Georgia, serif" }}>{score}</text>
      </svg>
      {label && <div className="text-sm font-semibold text-center leading-tight">{label}</div>}
      {caption && <div className="text-[11px] text-muted text-center leading-tight">{caption}</div>}
    </div>
  );
}
