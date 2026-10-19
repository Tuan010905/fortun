"use client";

/** Giải thích thuật ngữ Tử Vi cho người mới: từ điển (mục Tử Vi › Thuật ngữ) và hộp «Cung này là gì?». */
import { useEffect, useMemo, useState } from "react";
import { Glossary as G, glossary } from "@/lib/api";

export function useGlossary() {
  const [g, setG] = useState<G | null>(null);
  useEffect(() => { glossary().then(setG).catch(() => {}); }, []);
  return g;
}

const plain = (s: string) => s.normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/đ/g, "d").replace(/Đ/g, "D").toLowerCase();

/** Hộp nhỏ ở đầu mỗi cung: cung này nói về điều gì, trả lời câu hỏi đời thường nào. */
export function CungExplain({ cung }: { cung: string }) {
  const g = useGlossary();
  const c = g?.cung[cung];
  if (!c) return null;
  return (
    <div className="rounded-lg p-3 text-sm grid gap-1" style={{ background: "var(--gold-soft)" }}>
      <div className="font-semibold">Cung {cung} là gì?</div>
      <p className="leading-relaxed">{c.y}</p>
      <p className="text-xs text-muted">Trả lời câu hỏi: <i>«{c.hoi}»</i></p>
    </div>
  );
}

export default function GlossaryPanel() {
  const g = useGlossary();
  const [q, setQ] = useState("");
  const terms = useMemo(() => (g?.thuat_ngu ?? []).filter((t) => !q || plain(`${t.k} ${t.y}`).includes(plain(q))), [g, q]);
  const cungs = useMemo(() => Object.entries(g?.cung ?? {}).filter(([k, v]) => !q || plain(`${k} ${v.y} ${v.hoi}`).includes(plain(q))), [g, q]);
  if (!g) return <div className="card p-5 text-sm text-muted">Đang tải…</div>;
  return (
    <div className="grid gap-4">
      <div className="card p-4 grid gap-2">
        <input className="input" placeholder="Tìm thuật ngữ: Phúc Đức, Tuần Triệt, Hóa Kỵ, đại vận…" value={q} onChange={(e) => setQ(e.target.value)} />
        <p className="text-xs text-muted">Giải thích ngắn gọn cho người mới. Trên lá số, bấm vào một cung để đọc luận giải riêng của cung đó.</p>
      </div>
      {cungs.length > 0 && (
        <section className="card p-5 grid gap-3">
          <h3 className="font-serif font-bold text-lg">12 cung — mỗi cung là một mặt đời sống</h3>
          <div className="grid sm:grid-cols-2 gap-2.5">
            {cungs.map(([k, v]) => (
              <div key={k} className="rounded-lg border border-line p-3 grid gap-1 text-sm">
                <div className="grid">
                  <b className="font-serif text-base text-accent">{k}</b>
                  <span className="text-xs text-muted"><i>«{v.hoi}»</i></span>
                </div>
                <p className="leading-relaxed">{v.y}</p>
              </div>
            ))}
          </div>
        </section>
      )}
      {terms.length > 0 && (
        <section className="card p-5 grid gap-3">
          <h3 className="font-serif font-bold text-lg">Thuật ngữ hay gặp</h3>
          <dl className="grid gap-2.5">
            {terms.map((t) => (
              <div key={t.k} className="grid gap-0.5 text-sm border-b pb-2.5" style={{ borderColor: "var(--line)" }}>
                <dt className="font-semibold">{t.k}</dt>
                <dd className="leading-relaxed text-muted">{t.y}</dd>
              </div>
            ))}
          </dl>
        </section>
      )}
      {cungs.length === 0 && terms.length === 0 && <div className="card p-4 text-sm text-muted">Không tìm thấy «{q}».</div>}
    </div>
  );
}
