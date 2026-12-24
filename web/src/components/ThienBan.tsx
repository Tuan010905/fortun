/** Hình trang chủ: vòng 12 địa chi của lá số quanh chòm Bắc Đẩu và sao Tử Vi (Bắc Cực), gốc của tên «Tử Vi Đẩu Số».
 *  Bảy sao đặt theo xích kinh, xích vĩ thật (J2000), chiếu quanh thiên cực; đường mảnh nối hai sao chỉ hướng tới Bắc Cực. */
import { CHI } from "@/lib/api";

// [xích kinh (giờ), xích vĩ (độ), độ sáng]
const DAU: [number, number, number][] = [
  [11.062, 61.75, 1.8], [11.031, 56.38, 2.4], [11.897, 53.69, 2.4], [12.257, 57.03, 3.3],
  [12.9, 55.96, 1.8], [13.399, 54.93, 2.2], [13.792, 49.31, 1.9],
];
const XOAY = 118;
const f = (n: number) => Number(n.toFixed(2));
const sao = ([ra, dec]: readonly number[]): [number, number] => {
  const r = (90 - dec) * 3.2, a = ((-ra * 15 + XOAY) * Math.PI) / 180;
  return [f(200 + r * Math.cos(a)), f(200 + r * Math.sin(a))];
};
const tron = (r: number, g: number): [number, number] => [f(200 + r * Math.sin((g * Math.PI) / 180)), f(200 - r * Math.cos((g * Math.PI) / 180))];

export default function ThienBan({ className = "" }: { className?: string }) {
  const p = DAU.map(sao);
  return (
    <svg viewBox="0 0 400 400" className={className} aria-hidden="true" fill="none" stroke="var(--line-strong)">
      <circle cx="200" cy="200" r="196" /><circle cx="200" cy="200" r="190" strokeWidth=".6" />
      <circle cx="200" cy="200" r="150" />
      {CHI.map((c, i) => {
        const [x1, y1] = tron(150, i * 30 + 15), [x2, y2] = tron(190, i * 30 + 15), [x, y] = tron(170, i * 30);
        return (
          <g key={c}>
            <line x1={x1} y1={y1} x2={x2} y2={y2} strokeWidth=".8" />
            <text x={x} y={y} textAnchor="middle" dominantBaseline="central" fontSize="16" fill="var(--muted)" stroke="none" className="font-serif">{c}</text>
          </g>
        );
      })}
      {Array.from({ length: 72 }, (_, i) => {
        const [x1, y1] = tron(150, i * 5), [x2, y2] = tron(i % 6 ? 146 : 142, i * 5);
        return <line key={i} x1={x1} y1={y1} x2={x2} y2={y2} strokeWidth=".7" />;
      })}
      <line x1={p[1][0]} y1={p[1][1]} x2="200" y2="200" strokeWidth=".7" strokeDasharray="2 4" />
      <polyline points={[...p.map(String)].join(" ")} stroke="var(--champagne)" strokeWidth="1.1" />
      <line x1={p[0][0]} y1={p[0][1]} x2={p[3][0]} y2={p[3][1]} stroke="var(--champagne)" strokeWidth="1.1" />
      {p.map(([x, y], i) => <circle key={i} cx={x} cy={y} r={f(7 - DAU[i][2] * 1.2)} fill="var(--on-ink)" stroke="none" />)}
      <path d="M50 6 Q54.5 45.5 94 50 Q54.5 54.5 50 94 Q45.5 54.5 6 50 Q45.5 45.5 50 6Z" fill="var(--champagne)" stroke="none"
        transform="translate(200 200) scale(.3) translate(-50 -50)" />
    </svg>
  );
}
