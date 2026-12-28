"use client";

import { BAN_TINH } from "@/lib/engine";
import { useEffect, useState } from "react";
import ScoreDial, { ScoreNote } from "./ScoreDial";
import { api, Birth, ChartResponse, MocThang, VanNam, YearForecast, YearResponse } from "@/lib/api";
import { RichText } from "./Narrative";
import SaoHan from "./SaoHan";
import { KeyFacts, Sources } from "./Section";

const tone = (s: number) => (s >= 58 ? "var(--good)" : s >= 45 ? "var(--gold)" : "var(--bad)");

function Lifetime({ data, stories, birthYear, year, onPick, onHighlight }: {
  data: ChartResponse["lifetime"]; stories: ChartResponse["detailed"]["dai_van"]; birthYear: number; year: number;
  onPick: (y: number) => void; onHighlight: (h: { positions: number[]; stars: string[] }) => void;
}) {
  const age = year - birthYear + 1;
  return (
    <div className="card p-5 grid gap-3">
      <h3 className="font-serif font-bold text-lg">Đường vận cả đời (đại vận 10 năm)</h3>
      <div className="flex items-end gap-1.5 h-40">
        {data.map((d) => {
          const active = age >= d.from && age <= d.to;
          return (
            <button key={d.from} type="button" onClick={() => onPick(d.year_from)}
              className="flex-1 flex flex-col items-center justify-end h-full group" title={`${d.from}–${d.to} tuổi: cung ${d.cung}, điểm ${d.score}`}>
              <span className="text-[10px] tabular-nums text-muted">{d.score}</span>
              <div className="w-full rounded-t-md transition-opacity group-hover:opacity-80"
                style={{ height: `${Math.max(6, d.score)}%`, background: tone(d.score), outline: active ? "2px solid var(--ink)" : "none" }} />
              <span className={`text-[10px] mt-1 ${active ? "font-bold" : "text-muted"}`}>{d.from}</span>
            </button>
          );
        })}
      </div>
      <p className="text-xs text-muted">Bấm vào cột để xem năm đầu của đại vận đó. Cột viền đậm là đại vận hiện tại. Điểm trên cột là sức chung của mười năm, từng mảng có điểm riêng ở dưới.</p>
      <div className="grid gap-2 mt-1">
        {stories.map((d) => (
          <button key={d.from} type="button" onClick={() => onHighlight(d.basis)}
            className={`text-left rounded-lg border p-3 text-sm ${d.current ? "border-gold bg-gold-soft" : "border-line"}`}>
            <div className="flex justify-between gap-2 font-semibold">
              <span>{d.from}–{d.to} tuổi · {d.year_from}–{d.year_to}{d.current ? " · hiện tại" : ""}</span>
              <span className="tabular-nums" style={{ color: tone(d.score) }}>{d.score}</span>
            </div>
            <div className="mt-1 leading-relaxed"><RichText text={d.text} /></div>
          </button>
        ))}
      </div>
    </div>
  );
}

const ngay = (s: string) => `${Number(s.slice(8, 10))}/${Number(s.slice(5, 7))}/${s.slice(0, 4)}`;
const dm = (s: string) => `${Number(s.slice(8, 10))}/${Number(s.slice(5, 7))}`;

/** Tên tháng bấm được, mở thẳng sang Vận tháng. */
function CacThang({ ds, onMonth }: { ds: MocThang[]; onMonth: (label: string) => void }) {
  return (
    <>
      {ds.map((m, i) => (
        <span key={m.label}>{i ? ", " : ""}
          <button type="button" className="underline decoration-line underline-offset-4 tabular-nums" onClick={() => onMonth(m.label)}>
            {m.label.toLowerCase()} âm ({dm(m.solar_start)}–{dm(m.solar_end)})
          </button>
        </span>
      ))}
    </>
  );
}

function TungMang({ d, onMonth, onHighlight }: {
  d: VanNam; onMonth: (label: string) => void; onHighlight: (h: { positions: number[]; stars: string[] }) => void;
}) {
  return (
    <section className="card px-5 sm:px-6 py-2" aria-label={`Từng mảng năm ${d.year}`}>
      {d.mang.map((x, i) => (
        <div key={x.key} className={`grid gap-2 py-4 ${i ? "border-t border-line" : ""}`}>
          <div className="flex items-baseline justify-between gap-3">
            <h4 className="font-serif font-bold text-lg leading-snug">{x.ten}</h4>
            <div className="text-sm whitespace-nowrap"><b className="text-xl font-serif tabular-nums" style={{ color: tone(x.score) }}>{x.score}</b> <span className="text-muted">{x.rating}</span></div>
          </div>
          <p className="leading-relaxed">{x.text}</p>
          <dl className="grid grid-cols-[auto_1fr] gap-x-3 gap-y-1.5 text-sm">
            <dt className="font-semibold text-good">Nên</dt>
            <dd>{x.nen.viec}.{x.nen.thang.length > 0 && <> {x.muc === "giu" ? "Tháng dễ thở nhất" : "Hợp nhất"}: <CacThang ds={x.nen.thang} onMonth={onMonth} />.</>}</dd>
            <dt className="font-semibold text-bad">Tránh</dt>
            <dd>{x.tranh.viec[0].toUpperCase() + x.tranh.viec.slice(1)}{x.tranh.thang.length > 0 && <>, nhất là <CacThang ds={x.tranh.thang} onMonth={onMonth} /></>}.</dd>
          </dl>
          {x.dan_gian && <p className="text-sm text-muted">{x.dan_gian}</p>}
          <button type="button" className="text-xs text-muted text-left" title="Bấm để xem căn cứ trên lá số" onClick={() => onHighlight({ positions: x.pos, stars: [] })}>Căn cứ: {x.can_cu}.</button>
        </div>
      ))}
    </section>
  );
}

function ChuyenKhac({ d, onHighlight }: { d: VanNam; onHighlight: (h: { positions: number[]; stars: string[] }) => void }) {
  if (!d.khac.length) return null;
  return (
    <section className="card p-5 grid gap-4">
      <h3 className="font-serif font-bold text-lg">Những chuyện khác trong năm {d.year}</h3>
      {d.khac.map((x) => (
        <button key={x.cung} type="button" className="text-left border-l-2 pl-4 grid gap-0.5" title="Bấm để xem căn cứ trên lá số"
          style={{ borderColor: x.tone > 0 ? "var(--good)" : x.tone < 0 ? "var(--bad)" : "var(--gold)" }}
          onClick={() => onHighlight({ positions: [x.pos], stars: [] })}>
          <span className="font-semibold">{x.ten}</span>
          <span className="leading-relaxed">{x.text}</span>
          <span className="text-sm flex gap-2"><span aria-hidden="true" className="text-gold">→</span><span>{x.lam}.</span></span>
          <span className="text-xs text-muted">Căn cứ: {x.can_cu}.</span>
        </button>
      ))}
    </section>
  );
}

export default function Forecast({
  birth,
  chart,
  currentYear,
  onYearStars,
  onAskAI,
  aiEnabled,
  onHighlight,
  onMonth,
}: {
  birth: Birth;
  chart: ChartResponse;
  currentYear: number;
  onYearStars: (y: YearForecast | null) => void;
  onHighlight: (h: { positions: number[]; stars: string[] }) => void;
  onAskAI: (task: "nam", year: number) => void;
  onMonth: (year: number, label: string) => void;
  aiEnabled: boolean;
}) {
  const [year, setYear] = useState(currentYear);
  const [data, setData] = useState<YearResponse | null>(null);
  const [err, setErr] = useState("");

  useEffect(() => {
    let alive = true;
    api.year(birth, year).then((d) => {
      if (!alive) return;
      setData(d);
      onYearStars(d.year);
    }).catch((e) => setErr(e.message));
    return () => { alive = false; };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [birth, year]);

  const y = data?.year;
  const sh = data?.sao_han;
  const nam = data?.nam;
  const best = nam?.thang.tot;
  return (
    <div className="grid grid-cols-1 gap-4">
      {/* Chọn năm xem — mọi phần bên dưới đi từ rộng tới hẹp: cả đời → năm → tháng → ngày */}
      <div className="card p-4 flex flex-wrap items-center gap-3 justify-between">
        <div className="text-sm"><span className="text-muted">Đang xem năm</span> <b className="font-serif text-lg">{year}{y ? ` · ${y.can_chi}` : ""}</b>
          {y && y.tuoi >= 1 && <span className="text-muted"> · {y.tuoi} tuổi</span>}</div>
        <div className="flex flex-wrap items-center gap-2">
          <button className="btn-ghost whitespace-nowrap" type="button" onClick={() => setYear(year - 1)}>‹ Năm trước</button>
          <input className="input !w-28 text-center" type="number" value={year} min={1901} max={2099}
            onChange={(e) => setYear(Number(e.target.value))} aria-label="Năm xem" />
          <button className="btn-ghost whitespace-nowrap" type="button" onClick={() => setYear(year + 1)}>Năm sau ›</button>
        </div>
      </div>

      {y && y.tuoi >= 1 && (
        <KeyFacts title={`Tóm tắt năm ${year}`} facts={[
          { label: "Vận năm", value: `${y.score}/100`, note: y.label, score: y.score },
          { label: y.dai_van ? "Đại vận" : "Đồng hạn", value: `Cung ${y.dai_van_cung}`, note: y.dai_van ? `${y.dai_van[0]}–${y.dai_van[1]} tuổi` : "Chưa vào đại vận đầu tiên" },
          ...(sh && !("chua_sinh" in sh && sh.chua_sinh) ? [{ label: "Sao hạn", value: sh.sao.ten,
            note: [sh.han?.ten, sh.tam_tai.pham ? "Tam Tai" : null, sh.kim_lau.pham ? "Kim Lâu" : null].filter(Boolean).join(" · ") || "Không phạm Tam Tai, Kim Lâu" }] : []),
          ...(best ? [{ label: nam.con_lai ? "Tháng thuận nhất còn lại" : "Tháng thuận nhất", value: best.label, score: best.score,
            note: `${best.score}/100 · ${dm(best.solar_start)}–${dm(best.solar_end)}` }] : []),
        ]} />
      )}

      <Lifetime data={chart.lifetime} stories={chart.detailed.dai_van} birthYear={chart.info.lunar.year} year={year}
        onPick={setYear} onHighlight={onHighlight} />

      <div className="card p-5 grid gap-4">
        <h3 className="font-serif font-bold text-lg">Vận hạn năm {year}{y ? ` (${y.can_chi})` : ""}</h3>
        {err && <p className="text-bad text-sm">{err}</p>}
        {y && y.tuoi < 1 && <p className="text-sm text-muted">Năm {year} bạn chưa sinh nên chưa có vận hạn. Hãy chọn năm khác.</p>}
        {y && y.tuoi >= 1 && (
          <>
            <div className="grid sm:grid-cols-[auto_1fr] gap-4 items-center">
              <ScoreDial score={y.score} label={y.label} />
              <div className="text-sm grid gap-1">
                <div>{y.dai_van ? "Đại vận" : "Đồng hạn"}: cung <b>{y.dai_van_cung}</b>{y.dai_van ? ` (${y.dai_van[0]}–${y.dai_van[1]} tuổi)` : " (chưa vào đại vận đầu tiên)"}</div>
                <div>Lưu Thái Tuế: cung <b>{y.thai_tue_cung}</b> · Tiểu vận: cung <b>{y.tieu_van_cung}</b></div>
                <div className="text-muted text-xs">Sao lưu năm đang hiển thị màu nâu đồng trên lá số.</div>
                <ScoreNote />
              </div>
            </div>
            {nam && (
              <div className="grid gap-1.5">
                <p className="leading-relaxed font-semibold">{nam.chot}</p>
                <p className="leading-relaxed">{nam.de_tai}</p>
                {nam.ghi && <p className="text-sm text-muted leading-relaxed">{nam.ghi}</p>}
                <p className="text-sm text-muted">Năm {nam.can_chi} tính từ mùng 1 Tết {ngay(nam.tu)} tới hết {ngay(nam.den)}.{nam.con_lai && " Năm đang trôi nên phần dưới chỉ nói những tháng còn lại."}</p>
              </div>
            )}
            {!BAN_TINH && <button type="button" className="btn justify-self-start" disabled={!aiEnabled} onClick={() => onAskAI("nam", year)}>
              ✦ Luận chi tiết năm {year} bằng AI
            </button>}
          </>
        )}
      </div>

      {nam && nam.year === year && <TungMang d={nam} onMonth={(l) => onMonth(year, l)} onHighlight={onHighlight} />}
      {nam && nam.year === year && <ChuyenKhac d={nam} onHighlight={onHighlight} />}

      {data?.sao_han && <SaoHan d={data.sao_han} />}

      {data && data.months.length > 0 && (
        <div className="card p-5 grid gap-3">
          <h3 className="font-serif font-bold text-lg">Từng tháng năm {year} (âm lịch)</h3>
          <div className="grid grid-cols-[repeat(auto-fill,minmax(120px,1fr))] gap-2">
            {data.months.map((m) => (
              <button key={m.label} type="button" onClick={() => onMonth(year, m.label)}
                className="rounded-lg border p-2.5 text-left border-line bg-surface hover:bg-surface-2">
                <div className="flex justify-between items-baseline">
                  <span className="font-semibold text-sm">{m.label}</span>
                  <span className="font-bold tabular-nums" style={{ color: tone(m.score) }}>{m.score}</span>
                </div>
                <div className="text-[11px] text-muted">{m.can_chi} · từ {m.solar_start.slice(8, 10)}/{m.solar_start.slice(5, 7)}</div>
                <div className="text-[11px]">{m.rating}</div>
              </button>
            ))}
          </div>
          <p className="text-xs text-muted">Bấm vào một tháng để xem công việc, tiền bạc, tình cảm, sức khỏe và ngày nên dùng của tháng đó.</p>
        </div>
      )}

      <Sources method="Điểm năm = Đại vận 35% + Lưu Thái Tuế 35% + Tiểu vận 30%, mỗi phần là điểm cung tương ứng khi có sao lưu năm. Điểm từng mảng: cung Thái Tuế đọc như cung Mệnh của năm, lấy trung bình cung xoay theo năm và cung gốc cùng tên. Tháng nên làm, tháng nên tránh là tháng mảng ấy cao nhất, thấp nhất ở Vận tháng."
        items={[
          "Đại vận, tiểu vận, lưu niên: Tử Vi Đẩu Số Nam phái.",
          "Sao hạn (Cửu Diệu), 8 hạn, Tam Tai, Kim Lâu, Hoang Ốc: tín ngưỡng dân gian Việt Nam — hệ thống khác Tử Vi, đối chiếu nhiều nguồn lịch vạn niên.",
          "Lời luận và việc nên làm do ForTun viết theo nghĩa truyền thống của sao. Tỉ lệ 35/35/30 là quy ước của ForTun, chưa kiểm chứng bằng dữ liệu thật.",
          "Sức khỏe và tiền bạc chỉ để tham khảo, không thay bác sĩ hay người tư vấn tài chính.",
        ]} />
    </div>
  );
}
