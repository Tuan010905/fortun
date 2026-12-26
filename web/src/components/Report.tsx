"use client";

import { MonthForecast, NarrParagraph, ChartResponse, Numerology, SaoHan, SaoHanChuaSinh } from "@/lib/api";
import { RichText } from "./Narrative";

export type ReportYear = { year: number; can_chi: string; score: number; label: string; story: NarrParagraph[]; months: MonthForecast[]; chot: Record<string, string>; sao_han?: SaoHan | SaoHanChuaSinh };

/** Báo cáo trọn bộ để in hoặc lưu PDF (dùng hộp thoại in của trình duyệt). Chỉ hiện khi in. */
export default function Report({ chart, year, num = null }: { chart: ChartResponse; year: ReportYear | null; num?: Numerology | null }) {
  const i = chart.info;
  const today = new Date().toLocaleDateString("vi-VN");
  return (
    <div className="print-root text-[11pt] leading-relaxed text-black bg-white">
      <header className="mb-4 border-b-2 border-black pb-2">
        <h1 className="font-serif text-2xl font-bold">Lá số Tử Vi — {i.name || "Không tên"}</h1>
        <div>{i.am_duong} · tuổi {i.can_chi.nam} · sinh {i.solar.split("-").reverse().join("/")} lúc {i.hour}
          {" "}(âm lịch {i.lunar.day}/{i.lunar.month}{i.lunar.leap ? " nhuận" : ""}/{i.lunar.year}, {i.gio_sinh})</div>
        <div>Bản mệnh {i.ban_menh.ten} · {i.cuc.ten} · Mệnh tại {chart.palaces[i.menh_pos].chi}, Thân cư {i.than_cu} · {i.school_name}</div>
        <div className="text-xs">Lập ngày {today} — ForTun</div>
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
        {chart.reading.overview.patterns.map((p) => <p key={p.id}><b>{p.name}:</b> {p.meaning} Nên {p.nen}. {p.note}</p>)}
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
                  <td>{year.chot[m.label]}</td>
                </tr>
              ))}
            </tbody>
          </table>
          {year.sao_han && !year.sao_han.chua_sinh && (
            <div className="mt-2">
              <h3 className="font-serif font-bold">Sao hạn theo dân gian ({year.sao_han.tuoi} tuổi mụ) — {year.sao_han.tong.label}</h3>
              <p>Sao {year.sao_han.sao.ten}: {year.sao_han.sao.y}
                {year.sao_han.han ? ` Hạn ${year.sao_han.han.ten}: ${year.sao_han.han.y}` : ""}</p>
              <p>Tam Tai: {year.sao_han.tam_tai.pham ? `phạm (${year.sao_han.tam_tai.nam_thu})` : "không phạm"} ·
                {year.sao_han.nguoi_lon ? <>Kim Lâu: {year.sao_han.kim_lau.pham ? year.sao_han.kim_lau.ten : "không phạm"} ·
                Hoang Ốc: {year.sao_han.hoang_oc.ten}</> : "Kim Lâu, Hoang Ốc: chưa xét (dưới 18 tuổi)"}{year.sao_han.thai_tue.length ? " · có phạm Thái Tuế" : ""}</p>
              <p>{year.sao_han.doi_chieu.dong.map((x) => `${x.ten}: ${x.text}`).join(" ")} {year.sao_han.doi_chieu.ket}</p>
            </div>
          )}
        </section>
      )}

      {num && (
        <section className="mb-4" style={{ breakBefore: "page" }}>
          <h2 className="font-serif text-lg font-bold">Thần số học Pythagoras</h2>
          <p className="text-[9pt]">Theo ngày sinh dương lịch {num.ngay_sinh.split("-").reverse().join("/")}{num.ten ? ` và họ tên ${num.ten.chu}` : ""} — hệ của David A. Phillips.</p>
          <p><b>Số chủ đạo {num.so_chu_dao.label} — {num.so_chu_dao.ten}</b> ({num.so_chu_dao.cach_tinh}). {num.so_chu_dao.ban_chat}</p>
          <p><b>Thế mạnh:</b> {num.so_chu_dao.the_manh} <b>Cần lưu ý:</b> {num.so_chu_dao.luu_y}</p>
          <p><b>Mục đích sống:</b> {num.so_chu_dao.muc_dich} <b>Nghề hợp:</b> {num.so_chu_dao.nghe}.</p>
          <p><b>Số ngày sinh {num.so_ngay_sinh.label}:</b> {num.so_ngay_sinh.y}</p>
          {num.ten && (
            <p><b>Số tên {num.ten.so_ten.label}</b> · <b>linh hồn {num.ten.linh_hon.label}</b> ({num.ten.linh_hon.y}) ·
              {" "}<b>biểu đạt {num.ten.bieu_dat.label}</b> ({num.ten.bieu_dat.y}). {num.ten.so_ten.quan_he}</p>
          )}
          <div className="flex gap-6 items-start mt-1">
            <table className="border-collapse text-center text-[10pt]">
              <tbody>
                {num.bieu_do.luoi.map((row, r) => (
                  <tr key={r}>{row.map((c) => (
                    <td key={c.so} className="border border-gray-400 w-12 h-8 font-bold">{c.lan ? String(c.so).repeat(Math.min(c.lan, 4)) : ""}</td>
                  ))}</tr>
                ))}
              </tbody>
            </table>
            <div className="text-[9pt] flex-1">
              <div><b>Mũi tên:</b> {num.mui_ten.length ? num.mui_ten.map((a) => `${a.ten} (${a.so.join("-")}${a.loai === "trong" ? " trống" : ""})`).join("; ") : "không có"}.</div>
              {num.mui_ten.map((a) => <div key={a.ten}>– {a.ten}: {a.y}</div>)}
            </div>
          </div>
          <p className="mt-1"><b>Kim tự tháp:</b> {num.kim_tu_thap.map((p) => `đỉnh ${p.thu} số ${p.so} ở ${p.tuoi} tuổi (${p.nam})`).join("; ")}.</p>
          <p><b>Năm cá nhân {num.nam_ca_nhan.nam}: số {num.nam_ca_nhan.so} — {num.nam_ca_nhan.ten}.</b> {num.nam_ca_nhan.y}</p>
        </section>
      )}

      <p className="text-xs mt-6">{chart.reading.overview.disclaimer}</p>
    </div>
  );
}
