"use client";

import { BAN_TINH } from "@/lib/engine";
import { useEffect, useState } from "react";
import ScoreDial, { ScoreNote } from "./ScoreDial";
import { Action, api, Birth, ChartResponse, DayForecast, MonthForecast, YearForecast, YearResponse } from "@/lib/api";
import { Paragraph, RichText } from "./Narrative";
import { ScoreBar } from "./PalacePanel";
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
      <p className="text-xs text-muted">Bấm vào cột để xem năm đầu của đại vận đó. Cột viền đậm là đại vận hiện tại.</p>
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

function Actions({ nen, tranh }: { nen: Action[]; tranh: Action[] }) {
  return (
    <div className="grid sm:grid-cols-2 gap-3 text-sm">
      <div className="rounded-lg bg-good-soft p-3 grid gap-2">
        <div className="font-semibold text-good">✓ Nên</div>
        {nen.length ? nen.map((a, i) => (
          <div key={i}><div>{a.text}</div><div className="text-xs text-muted">Căn cứ: {a.reason}</div></div>
        )) : <div className="text-muted">Không có tín hiệu nổi bật.</div>}
      </div>
      <div className="rounded-lg bg-bad-soft p-3 grid gap-2">
        <div className="font-semibold text-bad">⚠ Cần lưu ý</div>
        {tranh.length ? tranh.map((a, i) => (
          <div key={i}><div>{a.text}</div><div className="text-xs text-muted">Căn cứ: {a.reason}</div></div>
        )) : <div className="text-muted">Không có tín hiệu nổi bật.</div>}
      </div>
    </div>
  );
}

function DayCalendar({ days }: { days: DayForecast[] }) {
  return (
    <div className="grid grid-cols-[repeat(auto-fill,minmax(52px,1fr))] gap-1.5">
      {days.map((d) => (
        <div key={d.lunar_day} title={`${d.can_chi} · cung ${d.cung}${d.notes.length ? " · " + d.notes.join(", ") : ""}`}
          className={`rounded-md p-1.5 text-center border ${d.tag === "tot" ? "border-good bg-good-soft" : d.tag === "can_than" ? "border-bad bg-bad-soft" : "border-line bg-surface"}`}>
          <div className="text-sm font-semibold">{d.lunar_day}</div>
          <div className="text-[10px] text-muted">{d.solar.slice(8, 10)}/{d.solar.slice(5, 7)}</div>
          <div className="h-1 mt-1 rounded-full" style={{ background: tone(d.score) }} />
        </div>
      ))}
    </div>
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
}: {
  birth: Birth;
  chart: ChartResponse;
  currentYear: number;
  onYearStars: (y: YearForecast | null) => void;
  onHighlight: (h: { positions: number[]; stars: string[] }) => void;
  onAskAI: (task: "nam" | "thang", year: number, month?: number) => void;
  aiEnabled: boolean;
}) {
  const [year, setYear] = useState(currentYear);
  const [data, setData] = useState<YearResponse | null>(null);
  const [month, setMonth] = useState<MonthForecast | null>(null);
  const [days, setDays] = useState<DayForecast[] | null>(null);
  const [err, setErr] = useState("");

  useEffect(() => {
    let alive = true;
    api.year(birth, year).then((d) => {
      if (!alive) return;
      setData(d);
      onYearStars(d.year);
      setMonth(null);
      setDays(null);
    }).catch((e) => setErr(e.message));
    return () => { alive = false; };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [birth, year]);

  const pickMonth = (m: MonthForecast) => {
    setMonth(m);
    setDays(null);
    api.days(birth, year, m.month, m.leap).then((d) => setDays(d.days)).catch((e) => setErr(e.message));
  };

  const y = data?.year;
  const sh = data?.sao_han;
  const best = data?.months.length ? [...data.months].sort((a, b) => b.score - a.score)[0] : null;
  return (
    <div className="grid gap-4">
      {/* Chọn năm xem — mọi phần bên dưới đi từ rộng tới hẹp: cả đời → năm → tháng → ngày */}
      <div className="card p-4 flex flex-wrap items-center gap-3 justify-between">
        <div className="text-sm"><span className="text-muted">Đang xem năm</span> <b className="font-serif text-lg">{year}{y ? ` · ${y.can_chi}` : ""}</b>
          {y && y.tuoi >= 1 && <span className="text-muted"> · {y.tuoi} tuổi</span>}</div>
        <div className="flex items-center gap-2">
          <button className="btn-ghost whitespace-nowrap" type="button" onClick={() => setYear(year - 1)}>‹ Năm trước</button>
          <input className="input !w-28 text-center" type="number" value={year} min={1901} max={2099}
            onChange={(e) => setYear(Number(e.target.value))} aria-label="Năm xem" />
          <button className="btn-ghost whitespace-nowrap" type="button" onClick={() => setYear(year + 1)}>Năm sau ›</button>
        </div>
      </div>

      {y && y.tuoi >= 1 && (
        <KeyFacts title={`Tóm tắt năm ${year}`} facts={[
          { label: "Vận năm", value: `${y.score}/100`, note: y.label, score: y.score },
          { label: "Đại vận", value: `Cung ${y.dai_van_cung}`, note: y.dai_van ? `${y.dai_van[0]}–${y.dai_van[1]} tuổi` : undefined },
          ...(sh && !("chua_sinh" in sh && sh.chua_sinh) ? [{ label: "Sao hạn", value: sh.sao.ten,
            note: [sh.han?.ten, sh.tam_tai.pham ? "Tam Tai" : null, sh.kim_lau.pham ? "Kim Lâu" : null].filter(Boolean).join(" · ") || "Không phạm Tam Tai, Kim Lâu" }] : []),
          ...(best ? [{ label: "Tháng thuận nhất", value: best.label, score: best.score,
            note: `${best.score}/100 · từ ${best.solar_start.slice(8, 10)}/${best.solar_start.slice(5, 7)}` }] : []),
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
                <div>Đại vận: cung <b>{y.dai_van_cung}</b>{y.dai_van ? ` (${y.dai_van[0]}–${y.dai_van[1]} tuổi)` : ""}</div>
                <div>Lưu Thái Tuế: cung <b>{y.thai_tue_cung}</b> · Tiểu vận: cung <b>{y.tieu_van_cung}</b></div>
                <div className="text-muted text-xs">Sao lưu năm đang hiển thị màu nâu đồng trên lá số.</div>
                <ScoreNote />
              </div>
            </div>
            {data && data.year_story.length > 0 && (
              <div className="grid gap-2">
                <h4 className="font-serif font-bold">Luận giải năm {year}</h4>
                {data.year_story.map((p, i) => <Paragraph key={i} p={p} onHighlight={onHighlight} />)}
              </div>
            )}
            <div className="grid gap-2">
              {Object.entries(y.domains).map(([k, v]) => <ScoreBar key={k} label={v.label} score={v.score} />)}
            </div>
            <Actions nen={y.actions.nen} tranh={y.actions.tranh} />
            {!BAN_TINH && <button type="button" className="btn justify-self-start" disabled={!aiEnabled} onClick={() => onAskAI("nam", year)}>
              ✦ Luận chi tiết năm {year} bằng AI
            </button>}
          </>
        )}
      </div>

      {data?.sao_han && <SaoHan d={data.sao_han} />}

      {data && data.months.length > 0 && (
        <div className="card p-5 grid gap-4">
          <h3 className="font-serif font-bold text-lg">Từng tháng năm {year} (âm lịch)</h3>
          <div className="grid grid-cols-[repeat(auto-fill,minmax(120px,1fr))] gap-2">
            {data.months.map((m) => (
              <button key={m.label} type="button" onClick={() => pickMonth(m)}
                className={`rounded-lg border p-2.5 text-left ${month?.label === m.label ? "border-gold bg-gold-soft" : "border-line bg-surface hover:bg-surface-2"}`}>
                <div className="flex justify-between items-baseline">
                  <span className="font-semibold text-sm">{m.label}</span>
                  <span className="font-bold tabular-nums" style={{ color: tone(m.score) }}>{m.score}</span>
                </div>
                <div className="text-[11px] text-muted">{m.can_chi} · từ {m.solar_start.slice(8, 10)}/{m.solar_start.slice(5, 7)}</div>
                <div className="text-[11px]">{m.rating} · {m.focus_domain}</div>
              </button>
            ))}
          </div>
          {month && (
            <div className="grid gap-3 border-t border-line pt-4">
              <div className="flex flex-wrap justify-between gap-2 items-baseline">
                <h4 className="font-serif font-bold">{month.label} ({month.can_chi}) — trọng tâm: {month.focus_domain}</h4>
                <span className="text-sm text-muted">Lưu nguyệt tại cung {month.cung}</span>
              </div>
              <div className="text-sm text-muted">
                Tứ Hóa tháng: {month.tu_hoa.map((h) => `${h.hoa.replace("Hóa ", "")} (${h.star}) → ${h.cung}`).join(" · ")}
              </div>
              <Actions nen={month.actions.nen} tranh={month.actions.tranh} />
              <div className="grid gap-2">
                <div className="text-sm font-semibold">Lịch ngày trong tháng <span className="font-normal text-muted">(xanh: ngày thuận cho bạn, đỏ: nên cẩn trọng)</span></div>
                {days ? <DayCalendar days={days} /> : <p className="text-sm text-muted">Đang tính…</p>}
              </div>
              {!BAN_TINH && <button type="button" className="btn justify-self-start" disabled={!aiEnabled}
                onClick={() => onAskAI("thang", year, month.month)}>✦ Luận chi tiết tháng này bằng AI</button>}
            </div>
          )}
        </div>
      )}

      <Sources method="Điểm năm = Đại vận 35% + Lưu Thái Tuế 35% + Tiểu vận 30%, mỗi phần là điểm cung tương ứng khi có sao lưu năm; tháng dùng lưu nguyệt, ngày dùng lưu nhật."
        items={[
          "Đại vận, tiểu vận, lưu niên, lưu nguyệt, lưu nhật: Tử Vi Đẩu Số Nam phái.",
          "Sao hạn (Cửu Diệu), 8 hạn, Tam Tai, Kim Lâu, Hoang Ốc: tín ngưỡng dân gian Việt Nam — hệ thống khác Tử Vi, đối chiếu nhiều nguồn lịch vạn niên.",
          "Tỉ lệ 35/35/30 là quy ước của ForTun, chưa hiệu chỉnh bằng dữ liệu thật.",
        ]} />
    </div>
  );
}
