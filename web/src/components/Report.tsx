"use client";

import { MonthForecast, NarrParagraph, ChartResponse } from "@/lib/api";
import { RichText } from "./Narrative";

export type ReportYear = { year: number; can_chi: string; score: number; label: string; story: NarrParagraph[]; months: MonthForecast[] };

/** Báo cáo trọn bộ để in hoặc lưu PDF (dùng hộp thoại in của trình duyệt). Chỉ hiện khi in. */
export default function Report({ chart, year }: { chart: ChartResponse; year: ReportYear | null }) {
  const i = chart.info;
  const today = new Date().toLocaleDateString("vi-VN");
  return (
    <div className="print-root text-[11pt] leading-relaxed text-black bg-white">
      <header className="mb-4 border-b-2 border-black pb-2">
        <h1 className="font-serif text-2xl font-bold">Lá số Tử Vi — {i.name || "Không tên"}</h1>
        <div>{i.am_duong} · tuổi {i.can_chi.nam} · sinh {i.solar.split("-").reverse().join("/")} lúc {i.hour}
          {" "}(âm lịch {i.lunar.day}/{i.lunar.month}{i.lunar.leap ? " nhuận" : ""}/{i.lunar.year}, {i.gio_sinh})</div>
        <div>Bản mệnh {i.ban_menh.ten} · {i.cuc.ten} · Mệnh tại {chart.palaces[i.menh_pos].chi}, Thân cư {i.than_cu} · {i.school_name}</div>
        <div className="text-xs">Lập ngày {today} — Tử Vi Minh Giải</div>
      </header>

      <section className="mb-4">
        <h2 className="font-serif text-lg font-bold">Bảng lá số</h2>
        <table className="w-full text-[9pt] border-collapse">
          <tbody>
            {chart.palaces.map((p) => (
              <tr key={p.pos} className="border-b border-gray-300 align-top">
                <td className="py-0.5 pr-2 font-semibold whitespace-nowrap">{p.name}{p.is_than ? " (Thân)" : ""}</td>
                <td className="pr-2 whitespace-nowrap">{p.can} {p.chi}</td>
                <td className="pr-2 whitespace-nowrap">{p.dai_van[0]}–{p.dai_van[1]}</td>
                <td><b>{p.stars.filter((s) => s.group === "chinh").map((s) => `${s.name}${s.bright ? ` (${s.bright})` : ""}${s.hoa ? ` ${s.hoa}` : ""}`).join(", ") || "Vô chính diệu"}</b>
                  {"; "}{p.stars.filter((s) => !["chinh", "tu_hoa", "bac_si", "thai_tue", "trang_sinh"].includes(s.group)).map((s) => s.name).join(", ")}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>

      <section className="mb-4">
        <h2 className="font-serif text-lg font-bold">Tổng quan</h2>
        {chart.reading.overview.lines.map((l) => <p key={l}>{l}</p>)}
        {chart.detailed.personal.map((p, k) => <p key={k}><RichText text={p.text} /></p>)}
        <p>{Object.values(chart.reading.domains).map((d) => `${d.label}: ${d.score}`).join(" · ")}</p>
        {chart.reading.overview.patterns.map((p) => <p key={p.id}><b>{p.name}:</b> {p.meaning} {p.note}</p>)}
      </section>

      {chart.detailed.palaces.map((pal) => (
        <section key={pal.cung} className="mb-4 break-inside-avoid-page">
          <h2 className="font-serif text-lg font-bold">Cung {pal.cung}</h2>
          {pal.sections.map((s) => (
            <div key={s.key} className="mb-1">
              <h3 className="font-semibold">{s.title}</h3>
              {s.paragraphs.map((p, k) => <p key={k}><RichText text={p.text} /></p>)}
            </div>
          ))}
        </section>
      ))}

      <section className="mb-4 break-before-page">
        <h2 className="font-serif text-lg font-bold">Hành trình các đại vận</h2>
        {chart.detailed.dai_van.map((d) => (
          <p key={d.from}><b>{d.from}–{d.to} tuổi ({d.year_from}–{d.year_to}), điểm {d.score}:</b> <RichText text={d.text} /></p>
        ))}
      </section>

      {year && (
        <section className="mb-4">
          <h2 className="font-serif text-lg font-bold">Vận hạn năm {year.year} ({year.can_chi}) — {year.score}/100, {year.label}</h2>
          {year.story.map((p, k) => <p key={k}><RichText text={p.text} /></p>)}
          <table className="w-full text-[9pt] border-collapse mt-2">
            <tbody>
              {year.months.map((m) => (
                <tr key={m.label} className="border-b border-gray-300 align-top">
                  <td className="py-0.5 pr-2 font-semibold whitespace-nowrap">{m.label}</td>
                  <td className="pr-2 whitespace-nowrap">{m.score} · {m.rating}</td>
                  <td>{[...m.actions.nen.map((a) => `Nên: ${a.text}`), ...m.actions.tranh.map((a) => `Lưu ý: ${a.text}`)].join(" — ") || m.focus_domain}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      )}

      <p className="text-xs mt-6">{chart.reading.overview.disclaimer}</p>
    </div>
  );
}
