/** Logo ForTun (hướng B): chữ T của «Tun» với thanh ngang cong như chân trời, ngôi sao mọc phía trên —
 *  người đứng dưới bầu trời nhìn sao để định hướng. Chữ: «For» màu mực + «Tun» màu son, sao nhỏ trên chữ T. */
export const BRAND = "ForTun";
export const SLOGAN = "Sao chỉ đường, bạn quyết định";

const SPARKLE = "M50 6 Q54.5 45.5 94 50 Q54.5 54.5 50 94 Q45.5 54.5 6 50 Q45.5 45.5 50 6Z";

export function LogoMark({ size = 40, mono = false }: { size?: number; mono?: boolean }) {
  const bg = mono ? "currentColor" : "var(--accent)";
  const fg = mono ? "var(--bg)" : "#f6e8c8";
  return (
    <svg width={size} height={size} viewBox="0 0 100 100" aria-hidden="true">
      <circle cx="50" cy="50" r="50" fill={bg} />
      <path d="M25 47 Q50 37 75 47" fill="none" stroke={fg} strokeWidth="7.5" strokeLinecap="round" />
      <path d="M50 43 V79" stroke={fg} strokeWidth="7.5" strokeLinecap="round" />
      <path d={SPARKLE} fill={mono ? fg : "#e9c46a"} transform="translate(50 22) scale(.2) translate(-50 -50)" />
    </svg>
  );
}

export function Wordmark({ className = "" }: { className?: string }) {
  return (
    <span className={`font-serif font-bold tracking-tight whitespace-nowrap ${className}`}>
      <span className="text-ink">For</span>
      <span className="relative text-accent">
        <svg viewBox="0 0 100 100" aria-hidden="true" className="absolute w-[.38em] h-[.38em] -left-[.12em] -top-[.24em]">
          <path d={SPARKLE} fill="var(--gold)" />
        </svg>
        Tun
      </span>
    </span>
  );
}

export default function Logo({ tagline = true, compact = false }: { tagline?: boolean; compact?: boolean }) {
  return (
    <span className="inline-flex items-center gap-3" aria-label={BRAND}>
      <span className="sm:hidden"><LogoMark size={34} /></span>
      <span className="hidden sm:inline"><LogoMark size={44} /></span>
      <span className={`${compact ? "hidden sm:grid" : "grid"} leading-tight text-left justify-items-start`}>
        <Wordmark className="text-xl sm:text-3xl" />
        {tagline && <span className="hidden sm:block text-xs uppercase tracking-[0.18em] text-muted whitespace-nowrap">{SLOGAN}</span>}
      </span>
    </span>
  );
}
