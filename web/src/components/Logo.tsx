/** Logo Minh Giải: dấu hiệu 12 cung + sao trung cung, kèm chữ. */
export function LogoMark({ size = 40, mono = false }: { size?: number; mono?: boolean }) {
  const tiles: [number, number][] = [];
  const s = 66, g = 10, st = 256 - 2 * s - 1.5 * g;
  for (let r = 0; r < 4; r++)
    for (let c = 0; c < 4; c++) if (!((r === 1 || r === 2) && (c === 1 || c === 2))) tiles.push([st + c * (s + g), st + r * (s + g)]);
  return (
    <svg width={size} height={size} viewBox="96 96 320 320" aria-hidden="true">
      {tiles.map(([x, y]) => (
        <rect key={`${x}-${y}`} x={x} y={y} width={s} height={s} rx={14} fill={mono ? "currentColor" : "var(--accent)"} />
      ))}
      <path d="M256 168 L276 236 L344 256 L276 276 L256 344 L236 276 L168 256 L236 236 Z" fill={mono ? "currentColor" : "var(--gold)"} />
      {!mono && <circle cx={256} cy={256} r={11} fill="var(--bg)" />}
    </svg>
  );
}

export default function Logo({ tagline = true, compact = false }: { tagline?: boolean; compact?: boolean }) {
  return (
    <span className="inline-flex items-center gap-3">
      <span className="sm:hidden"><LogoMark size={34} /></span>
      <span className="hidden sm:inline"><LogoMark size={44} /></span>
      <span className={`${compact ? "hidden sm:grid" : "grid"} leading-tight`}>
        <span className="font-serif text-xl sm:text-3xl font-bold text-accent tracking-tight whitespace-nowrap">Minh Giải</span>
        {tagline && <span className="hidden sm:block text-xs uppercase tracking-[0.18em] text-muted whitespace-nowrap">Hiểu mình có căn cứ</span>}
      </span>
    </span>
  );
}
