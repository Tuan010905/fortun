"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import { api, streamText, track, TarotCard, TarotHistoryItem, TarotPick, TarotReading, TarotSpread, User } from "@/lib/api";
import { BAN_TINH } from "@/lib/engine";
import { AIReading } from "./AIPanel";
import { KeyFacts, Sources } from "./Section";

const ORDER = ["mot_la", "ba_la", "lua_chon", "celtic"];

function CardBack({ onClick, picked, label }: { onClick?: () => void; picked?: boolean; label?: string }) {
  return (
    <button type="button" onClick={onClick} disabled={picked} aria-label={label}
      className={`relative aspect-[33/56] rounded-md border transition-transform ${picked ? "opacity-25" : "hover:-translate-y-1"}`}
      style={{ background: "repeating-linear-gradient(45deg, var(--accent) 0 6px, var(--accent-deep) 6px 12px)", borderColor: "var(--gold)" }}>
      <span className="absolute inset-1 rounded-sm border" style={{ borderColor: "var(--champagne)" }} />
    </button>
  );
}

function CardFace({ c, size = "md", onClick, cross }: { c: TarotCard; size?: "sm" | "md" | "lg"; onClick?: () => void; cross?: boolean }) {
  const w = { sm: "w-16", md: "w-[5.25rem] sm:w-28", lg: "w-36" }[size];
  return (
    <button type="button" onClick={onClick} className={`${w} shrink-0`} title={`${c.ten_vi}${c.nguoc_la ? " (ngược)" : ""}`}>
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img src={c.anh} alt={`${c.ten} — ${c.ten_vi}`} loading="lazy"
        className="w-full rounded-md border border-line shadow-sm"
        style={{ transform: `${cross ? "rotate(90deg)" : ""} ${c.nguoc_la ? "rotate(180deg)" : ""}`.trim() || undefined }} />
    </button>
  );
}

type Pos = TarotReading["positions"][number];

function CardDetail({ c, pos }: { c: TarotCard; pos?: Pos }) {
  return (
    <div className="grid sm:grid-cols-[9rem_1fr] gap-4">
      <CardFace c={c} size="lg" />
      <div className="grid gap-2.5 text-sm content-start leading-relaxed">
        <div>
          <h4 className="font-serif font-bold text-xl">{c.ten_vi}{c.nguoc_la ? " (ra ngược)" : ""}</h4>
          <div className="text-xs text-muted">{c.ten} · {c.an_chinh ? `Ẩn chính ${c.nhan}` : `${c.nhan} ${c.bo_ten} — bộ ${c.bo_ten} nói về ${c.nguyen_to === "Lửa" ? "hành động, đam mê" : c.nguyen_to === "Nước" ? "tình cảm, cảm xúc" : c.nguyen_to === "Khí" ? "suy nghĩ, lời nói" : "tiền bạc, công việc"}`}</div>
        </div>
        {pos && (
          <div className="rounded-md bg-gold-soft p-2.5">
            <div className="text-xs text-muted">Vị trí: {pos.vi_tri}</div>
            <div className="font-medium">{pos.cau}</div>
          </div>
        )}
        {pos
          ? <p><b className="text-tieude">Ý nghĩa chung của lá{c.nguoc_la ? " khi ra ngược" : ""}:</b> {c.nghia}</p>
          : <><p><b className="text-tieude">Khi ra xuôi:</b> {c.xuoi} <span className="text-gold" aria-hidden="true">→</span> {c.khuyen_hai_chieu[0]}</p>
              <p><b className="text-tieude">Khi ra ngược:</b> {c.nguoc} <span className="text-gold" aria-hidden="true">→</span> {c.khuyen_hai_chieu[1]}</p></>}
        {pos && <p><b className="text-tieude">Nên làm:</b> {c.khuyen}</p>}
        <p className="text-muted">Trên lá vẽ: {c.hinh}</p>
        <details className="rounded-md border border-line p-2">
          <summary className="cursor-pointer text-sm">Tìm hiểu sâu (dành cho người muốn đọc nguồn gốc)</summary>
          <div className="grid gap-2 mt-2 text-[13px]">
            {pos && <div>Theo sách Waite, vị trí này tên là <b>«{pos.vi_tri_sach}»</b>{pos.vi_tri_en ? <> (<i>{pos.vi_tri_en}</i>)</> : ""}: {pos.y_vi_tri}.</div>}
            {pos && <div>Nếu lá ra {c.nguoc_la ? "xuôi" : "ngược"}: {c.nguoc_la ? c.xuoi : c.nguoc}</div>}
            <div className="text-muted">Dưới đây là <b>nghĩa cổ</b> do chính A. E. Waite ghi năm 1910. Nhiều nghĩa nay không còn dùng,
              có chỗ trái hẳn cách hiểu ngày nay — chỉ để tham khảo.</div>
            <div><b className="text-tieude">Xuôi:</b> {c.waite.xuoi}<div className="text-xs text-muted italic">“{c.waite.xuoi_en}”</div></div>
            <div><b className="text-tieude">Ngược:</b> {c.waite.nguoc ?? "Waite không ghi nghĩa ngược cho lá này."}
              {c.waite.nguoc_en && <div className="text-xs text-muted italic">“{c.waite.nguoc_en}”</div>}</div>
          </div>
        </details>
      </div>
    </div>
  );
}

function CelticLayout({ r, onPick }: { r: TarotReading; onPick: (i: number) => void }) {
  const p = r.positions;
  const cell = (i: number, area: string, cross = false) => (
    <div style={{ gridArea: area }} className={`flex flex-col items-center gap-1 ${cross ? "z-10" : ""}`}>
      <CardFace c={p[i].card} size="sm" onClick={() => onPick(i)} cross={cross} />
      {!cross && <span className="text-[11px] font-semibold text-center">{i + 1}</span>}
    </div>
  );
  return (
    <div className="overflow-x-auto w-0 min-w-full">
      <div className="grid gap-x-5 gap-y-3 items-center mx-auto w-max py-2" style={{
        gridTemplateAreas: `". c3 . . s10" "c6 c1 c5 . s9" ". c4 . . s8" ". . . . s7"`,
        gridTemplateColumns: "repeat(3, 4.25rem) 0.5rem 4.25rem" }}>
        {cell(2, "c3")}{cell(5, "c6")}
        <div style={{ gridArea: "c1" }} className="relative flex flex-col items-center gap-1">
          <CardFace c={p[0].card} size="sm" onClick={() => onPick(0)} />
          <div className="absolute top-5 scale-[0.8] drop-shadow-md"><CardFace c={p[1].card} size="sm" onClick={() => onPick(1)} cross /></div>
          <span className="text-[11px] font-semibold text-center">1 · 2</span>
        </div>
        {cell(4, "c5")}{cell(3, "c4")}
        {cell(9, "s10")}{cell(8, "s9")}{cell(7, "s8")}{cell(6, "s7")}
      </div>
    </div>
  );
}

const pickOf = (r: TarotReading): TarotPick => ({
  spread: r.spread, question: r.cau_hoi, cards: r.positions.map((p) => ({ id: p.card.id, reversed: p.card.nguoc_la })),
});

function History({ user, onLogin, onOpen, refresh, currentId }: {
  user: User | null; onLogin?: () => void; onOpen: (id: number) => void; refresh: number; currentId?: number;
}) {
  const [items, setItems] = useState<TarotHistoryItem[] | null>(null);
  useEffect(() => {
    if (!user && !BAN_TINH) return;
    api.tarotHistory().then((d) => setItems(d.items)).catch(() => setItems([]));
  }, [user, refresh]);
  if (!user && !BAN_TINH) {
    return (
      <p className="text-xs text-muted">
        <button type="button" className="underline" onClick={onLogin}>Đăng nhập</button> để tự động lưu các lần rút bài và xem lại sau.
      </p>
    );
  }
  const del = async (id: number) => {
    if (!confirm("Xóa lần rút bài này khỏi lịch sử?")) return;
    await api.tarotHistoryDelete(id);
    setItems((x) => x?.filter((i) => i.id !== id) ?? null);
  };
  return (
    <details className="card p-5">
      <summary className="cursor-pointer font-serif font-bold">Lịch sử rút bài {items ? `(${items.length})` : ""}</summary>
      <p className="text-xs text-muted mt-1">{BAN_TINH ? "Mỗi lần rút được lưu trên máy bạn" : "Mỗi lần rút khi đã đăng nhập được lưu tự động"} (giữ 100 lần gần nhất).</p>
      <div className="grid gap-2 mt-3">
        {items?.length === 0 && <p className="text-sm text-muted">Chưa có lần rút nào.</p>}
        {items?.map((it) => (
          <div key={it.id} className={`rounded-lg border p-2.5 text-sm flex gap-2 items-start ${currentId === it.id ? "border-gold bg-gold-soft" : "border-line"}`}>
            <button type="button" className="text-left flex-1" onClick={() => onOpen(it.id)}>
              <div className="text-xs text-muted">{new Date(it.created_at.replace(" ", "T") + "Z").toLocaleString("vi-VN")} · {it.ten}</div>
              {it.question && <div className="font-medium">«{it.question}»</div>}
              <div className="text-xs">{it.cards.map((c) => c.ten_vi + (c.reversed ? " (ngược)" : "")).join(" · ")}</div>
            </button>
            <button type="button" className="btn-ghost text-xs" onClick={() => del(it.id)} aria-label="Xóa">✕</button>
          </div>
        ))}
      </div>
    </details>
  );
}

export default function Tarot({ aiEnabled, user = null, onLogin, onReading }: {
  aiEnabled: boolean; user?: User | null; onLogin?: () => void; onReading?: (p: TarotPick) => void;
}) {
  const [histRefresh, setHistRefresh] = useState(0);
  const [deck, setDeck] = useState<{ cards: TarotCard[]; spreads: Record<string, TarotSpread>; nguon: Record<string, string> } | null>(null);
  const [spread, setSpread] = useState("ba_la");
  const [question, setQuestion] = useState("");
  const [reversals, setReversals] = useState(true);
  const [picking, setPicking] = useState(false);
  const [picks, setPicks] = useState<number[]>([]);
  const [res, setRes] = useState<TarotReading | null>(null);
  const [focus, setFocus] = useState(0);
  const [err, setErr] = useState("");
  const [ai, setAi] = useState({ text: "", loading: false, error: "" });
  const [lookup, setLookup] = useState<TarotCard | null>(null);
  const [filter, setFilter] = useState("m");
  const ketQua = useRef<HTMLDivElement>(null);
  const cuon = () => setTimeout(() => ketQua.current?.scrollIntoView({ behavior: "smooth", block: "start" }), 50);   // trên điện thoại, kết quả nằm dưới màn hình

  useEffect(() => { api.tarotCards().then(setDeck).catch((e) => setErr(e.message)); }, []);
  const sp = deck?.spreads[spread];
  const need = sp?.so_la ?? 3;

  const run = async (chosen: number[] | null) => {
    track("tarot_draw", "tarot", `${deck?.spreads[spread]?.ten ?? spread}${chosen ? " · tự chọn" : " · ngẫu nhiên"}${question.trim() ? ` — ${question.trim()}` : ""}`);
    setErr("");
    setAi({ text: "", loading: false, error: "" });
    try {
      const r = await api.tarotDraw(spread, question, chosen, reversals);
      setRes(r);
      onReading?.(pickOf(r));
      if (r.history_id) setHistRefresh((x) => x + 1);
      setFocus(0);
      setPicking(false);
      setPicks([]);
      cuon();
    } catch (e) { setErr((e as Error).message); }
  };

  const pick = (i: number) => {
    const next = [...picks, i];
    setPicks(next);
    if (next.length === need) run(next);
  };

  const askAI = async () => {
    if (!res) return;
    setAi({ text: "", loading: true, error: "" });
    try {
      await streamText("/api/tarot/ai", {
        spread: res.spread, question: res.cau_hoi,
        cards: res.positions.map((p) => ({ id: p.card.id, reversed: p.card.nguoc_la })),
      }, (t) => setAi((a) => ({ ...a, text: a.text + t })));
      setAi((a) => ({ ...a, loading: false }));
    } catch (e) { setAi({ text: "", loading: false, error: (e as Error).message }); }
  };

  const library = useMemo(() => deck?.cards.filter((c) => c.bo === filter) ?? [], [deck, filter]);
  if (!deck) return <div className="card p-5 text-sm text-muted">{err || `Đang tải bộ bài…${BAN_TINH ? " Lần đầu có thể mất vài giây." : ""}`}</div>;

  return (
    <div className="grid gap-4">
      <div className="card p-5 grid gap-4">
        <h3 className="dau-the">Chọn kiểu trải bài</h3>
        <p className="text-xs text-muted">Tarot là công cụ để suy ngẫm, không phải lời tiên tri.</p>
        <div className="grid grid-cols-[repeat(auto-fill,minmax(150px,1fr))] gap-2">
          {ORDER.map((k) => (
            <button key={k} type="button" onClick={() => { setSpread(k); setPicking(false); setPicks([]); }}
              className={`rounded-lg border p-2.5 text-left text-sm ${spread === k ? "border-gold bg-gold-soft" : "border-line hover:bg-surface-2"}`}>
              <div className="font-semibold text-tieude">{deck.spreads[k].ten}</div>
              <div className="text-xs text-muted">{deck.spreads[k].so_la} lá</div>
            </button>
          ))}
        </div>
        {sp && <p className="text-xs text-muted">{sp.mo_ta}</p>}
        <input className="input" placeholder="Câu hỏi của bạn (không bắt buộc) — ví dụ: Tôi nên làm gì với công việc hiện tại?"
          value={question} maxLength={300} onChange={(e) => setQuestion(e.target.value)} />
        <label className="flex items-center gap-2 text-sm">
          <input type="checkbox" checked={reversals} onChange={(e) => setReversals(e.target.checked)} />
          Dùng lá ngược (Waite có ghi nghĩa ngược; bỏ chọn nếu bạn chỉ muốn đọc lá xuôi)
        </label>
        <div className="flex flex-wrap gap-2">
          <button type="button" className="btn" onClick={() => { setPicking(true); setPicks([]); setRes(null); }}>
            Tự chọn {need} lá
          </button>
          <button type="button" className="btn-ghost" onClick={() => run(null)}>Rút ngẫu nhiên</button>
        </div>
        {err && <p className="text-bad text-sm">{err}</p>}
        {picking && (
          <div className="grid gap-2">
            <p className="text-sm">Bài đã được xáo. Hãy tập trung vào câu hỏi và chọn <b>{need - picks.length}</b> lá nữa.</p>
            <div className="grid grid-cols-[repeat(auto-fill,minmax(2.6rem,1fr))] gap-1.5">
              {Array.from({ length: 78 }, (_, i) => (
                <CardBack key={i} picked={picks.includes(i)} onClick={() => pick(i)} label={`Lá úp số ${i + 1}`} />
              ))}
            </div>
          </div>
        )}
      </div>

      <div ref={ketQua} className="scroll-mt-20 -mb-4" />
      {res && (
        <KeyFacts title="Tóm tắt lần rút" facts={[
          { label: res.nghieng.nhan, value: res.nghieng.ten, note: res.nghieng.vi },
          { label: "Số lá", value: String(res.positions.length), note: res.ten.split(" — ")[0] },
          { label: "Ẩn chính", value: String(res.positions.filter((p) => p.card.an_chinh).length),
            note: "lá nói chuyện lớn" },
          { label: "Lá ngược", value: String(res.positions.filter((p) => p.card.nguoc_la).length), note: "ý của lá yếu đi hoặc tới chậm" },
        ]} />
      )}

      {res && (
        <div className="card p-5 grid gap-4">
          <h3 className="dau-the">{res.ten}</h3>
          <div className="empty:hidden">
            {res.cau_hoi && <p className="text-sm">Câu hỏi: <i>{res.cau_hoi}</i></p>}
            {res.created_at && <p className="text-xs text-muted">Mở lại từ lịch sử — rút lúc {new Date(res.created_at.replace(" ", "T") + "Z").toLocaleString("vi-VN")}</p>}
          </div>
          {res.spread === "celtic"
            ? <CelticLayout r={res} onPick={setFocus} />
            : (
              <div className="flex flex-wrap justify-center gap-1 sm:gap-4">
                {res.positions.map((p, i) => (
                  <div key={i} className={`flex flex-col items-center gap-1 rounded-lg p-1 max-w-[5.75rem] sm:max-w-none ${focus === i ? "bg-gold-soft" : ""}`}>
                    <CardFace c={p.card} onClick={() => setFocus(i)} />
                    <span className="text-xs font-semibold text-center">{p.vi_tri}</span>
                    <span className="text-[11px] text-muted text-center leading-tight">{p.card.ten_vi}{p.card.nguoc_la ? " (ngược)" : ""}</span>
                  </div>
                ))}
              </div>
            )}
          <div className="rounded-lg border-2 border-gold p-3 text-sm leading-relaxed">
            <h4 className="font-serif font-bold text-lg mb-1">Tóm lại</h4>
            {res.tom_tat}
            {res.luu_y && <p className="mt-2 text-xs text-muted">{res.luu_y}</p>}
          </div>
          {res.nguoc_giai_thich && <p className="text-xs text-muted">↻ {res.nguoc_giai_thich}</p>}
          <div className="grid gap-2 text-sm">
            <h4 className="font-serif font-bold text-lg">Từng lá nói gì <span className="font-sans font-normal text-muted text-xs">(bấm để xem chi tiết)</span></h4>
            {res.positions.map((p, i) => (
              <button key={i} type="button" onClick={() => setFocus(i)}
                className={`text-left rounded-md border-l-4 p-2 leading-relaxed ${focus === i ? "bg-gold-soft" : "hover:bg-surface-2"}`}
                style={{ borderColor: { thuan: "var(--good)", kho: "var(--bad)", giua: "var(--line)" }[p.card.sac] }}>
                <div className="text-xs text-muted">{res.positions.length > 1 ? `${i + 1}. ` : ""}{p.vi_tri} · {p.card.ten_vi}{p.card.nguoc_la ? " (ngược)" : ""}</div>
                <div>{p.cau}</div>
              </button>
            ))}
          </div>
          <div className="rounded-lg border border-line p-3">
            <CardDetail c={res.positions[focus].card} pos={res.positions[focus]} />
          </div>
          {(res.tong_the.length > 0 || res.lap_lai.length > 0) && (
            <div className="rounded-lg bg-surface-2 p-3 text-sm grid gap-1.5">
              <h4 className="font-serif font-bold text-base">Điều đáng chú ý khi nhìn cả trải bài</h4>
              {res.tong_the.map((t) => <div key={t}>• {t}</div>)}
              {res.lap_lai.map((x) => (
                <div key={x.bac + x.chieu}>• Có {x.so_la} lá {x.bac} cùng ra {x.chieu}. Theo sách Waite, đây là dấu hiệu của: <b>{x.y}</b>.</div>
              ))}
            </div>
          )}
          {res.ghi_chu && <p className="text-xs text-muted">{res.ghi_chu}</p>}
          {!BAN_TINH && <div className="grid gap-2">
            <button type="button" className="btn justify-self-start" disabled={!aiEnabled || ai.loading} onClick={askAI}>
              ✦ Nhờ AI kết nối thành câu chuyện
            </button>
            {(ai.text || ai.loading || ai.error) && <AIReading text={ai.text} loading={ai.loading} error={ai.error} />}
          </div>}
        </div>
      )}

      <History user={user} onLogin={onLogin} refresh={histRefresh} currentId={res?.history_id}
        onOpen={async (id) => {
          try {
            const r = await api.tarotHistoryItem(id);
            setRes(r); setFocus(0); setAi({ text: "", loading: false, error: "" }); setPicking(false);
            onReading?.(pickOf(r));
            cuon();
          } catch (e) { setErr((e as Error).message); }
        }} />

      <details className="card p-5">
        <summary className="cursor-pointer font-serif font-bold">Tra cứu 78 lá bài</summary>
        <div className="flex flex-wrap gap-2 mt-3">
          {[["m", "Ẩn chính"], ["w", "Gậy · Lửa"], ["c", "Cốc · Nước"], ["s", "Kiếm · Khí"], ["p", "Tiền · Đất"]].map(([k, l]) => (
            <button key={k} type="button" className="btn-ghost" aria-pressed={filter === k} onClick={() => setFilter(k)}>{l}</button>
          ))}
        </div>
        <div className="grid grid-cols-[repeat(auto-fill,minmax(4.5rem,1fr))] gap-2 mt-3">
          {library.map((c) => (
            <div key={c.id} className="flex flex-col items-center gap-0.5">
              <CardFace c={c} size="sm" onClick={() => setLookup(c)} />
              <span className="text-[10px] text-center leading-tight">{c.ten_vi}</span>
            </div>
          ))}
        </div>
        {lookup && <div className="rounded-lg border border-line p-3 mt-3"><CardDetail c={lookup} /></div>}
      </details>

      <Sources method="Bài được xáo bằng bộ sinh số ngẫu nhiên của hệ thống; mỗi lá có 50% khả năng ra ngược khi bật lá ngược. Không có điểm số."
        items={[`${deck.nguon.waite}.`, `${deck.nguon.tranh}.`, `${deck.nguon.hien_dai}.`, deck.nguon.waite_nhan_xet]} />
    </div>
  );
}
