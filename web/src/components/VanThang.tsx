"use client";
/** Tử Vi › Vận tháng: mở ra là tháng đang sống; luận theo từng mảng, ngày nên dùng, rồi tới bảng so cả năm. */
import { useEffect, useState } from "react";
import { api, Birth, DayForecast, ThangChiTiet, VanThang as Du } from "@/lib/api";
import { BAN_TINH } from "@/lib/engine";
import ScoreDial, { scoreTone } from "./ScoreDial";
import { Sources } from "./Section";

const dm = (s: string) => `${s.slice(8, 10)}/${s.slice(5, 7)}`;
const THU = ["Chủ Nhật", "Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy"];
const thu = (s: string) => THU[new Date(`${s}T12:00:00`).getDay()];
const homNay = () => { const d = new Date(); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`; };
const dangO = (m: { solar_start: string; solar_end: string }, t: string) => m.solar_start <= t && t <= m.solar_end;

function NamThang({ months, chon, onPick, nay }: { months: ThangChiTiet[]; chon: number; onPick: (i: number) => void; nay: string }) {
  return (
    <div className="grid gap-1 items-end" style={{ gridTemplateColumns: `repeat(${months.length}, minmax(0, 1fr))` }} role="tablist" aria-label="Chọn tháng">
      {months.map((m, i) => (
        <button key={m.label} type="button" role="tab" aria-selected={i === chon} onClick={() => onPick(i)}
          aria-label={`${m.label}, ${m.score} điểm, ${m.rating}${dangO(m, nay) ? ", tháng này" : ""}`}
          className="grid gap-1 justify-items-stretch text-center">
          <span className="text-[10px] tabular-nums text-muted">{m.score}</span>
          <span className="flex items-end h-20"><span className="block w-full" style={{ height: `${Math.max(8, m.score)}%`, background: scoreTone(m.score), opacity: i === chon ? 1 : 0.42 }} /></span>
          <span className={`text-xs py-1 border-b-2 ${i === chon ? "font-bold border-accent" : "text-muted border-transparent"}`}>
            {m.month}{m.leap ? "n" : ""}
          </span>
          <span className="h-1.5 w-1.5 rounded-full justify-self-center" style={{ background: dangO(m, nay) ? "var(--accent)" : "transparent" }} />
        </button>
      ))}
    </div>
  );
}

function CacNgay({ days, nay }: { days: DayForecast[]; nay: string }) {
  // tháng đang sống: chỉ gợi ý những ngày còn lại
  const con = days.some((d) => d.solar === nay) ? days.filter((d) => d.solar >= nay) : days;
  const sach = con.filter((d) => d.score >= 50 && !d.kieng && !d.notes.some((n) => n.includes("xung")));
  const tot = [...sach].sort((a, b) => b.score - a.score).slice(0, 4).sort((a, b) => a.lunar_day - b.lunar_day);
  const giu = con.filter((d) => d.score < 50).sort((a, b) => a.score - b.score).slice(0, 4).sort((a, b) => a.lunar_day - b.lunar_day);
  const Hang = ({ ds, mau }: { ds: DayForecast[]; mau: string }) => (
    <ul className="grid gap-1.5">
      {ds.map((d) => (
        <li key={d.solar} className={`flex justify-between gap-3 text-sm ${d.solar < nay ? "opacity-55" : ""}`}>
          <span><b className="tabular-nums">{dm(d.solar)}</b> {thu(d.solar)} <span className="text-muted">· {d.lunar_day} âm{d.solar === nay ? " · hôm nay" : d.solar < nay ? " · đã qua" : ""}{d.kieng ? ` · ${d.kieng}` : ""}{d.notes.some((n) => n.includes("xung")) ? " · xung tuổi" : ""}</span></span>
          <b className="tabular-nums" style={{ color: mau }}>{d.score}</b>
        </li>
      ))}
    </ul>
  );
  const lech = (new Date(`${days[0].solar}T12:00:00`).getDay() + 6) % 7;
  const trong = <p className="text-sm text-muted">{con === days ? "Tháng này không có ngày nào nổi hẳn." : "Từ nay tới cuối tháng không có ngày nào nổi hẳn."}</p>;
  return (
    <div className="grid gap-4">
      <div className="grid sm:grid-cols-2 gap-x-8 gap-y-4">
        <div className="grid gap-2 content-start"><div className="font-semibold text-good">Ngày nên dùng cho việc chính</div>{tot.length ? <Hang ds={tot} mau="var(--good)" /> : trong}</div>
        <div className="grid gap-2 content-start"><div className="font-semibold text-bad">Ngày nên giữ nhịp chậm</div>{giu.length ? <Hang ds={giu} mau="var(--bad)" /> : trong}</div>
      </div>
      <div className="grid grid-cols-7 gap-1 text-center">
        {["T2", "T3", "T4", "T5", "T6", "T7", "CN"].map((t) => <span key={t} className="text-[11px] text-muted">{t}</span>)}
        {Array.from({ length: lech }, (_, i) => <span key={`x${i}`} />)}
        {days.map((d) => (
          <span key={d.solar} title={`${thu(d.solar)} ${dm(d.solar)}, ${d.lunar_day} âm, ${d.can_chi}: ${d.score} điểm${d.kieng ? `, ${d.kieng}` : ""}`}
            className="grid py-1.5 border" style={{ borderColor: d.solar === nay ? "var(--accent)" : "var(--line)",
              background: tot.includes(d) ? "var(--good-soft)" : giu.includes(d) ? "var(--bad-soft)" : undefined }}>
            <span className="text-sm font-semibold tabular-nums">{Number(d.solar.slice(8, 10))}{d.solar.endsWith("-01") ? `/${Number(d.solar.slice(5, 7))}` : ""}</span>
            <span className="text-[10px] text-muted">{d.lunar_day} âm</span>
          </span>
        ))}
      </div>
      <p className="text-xs text-muted">Số lớn là ngày dương. Ngày nên dùng đã bỏ Tam Nương, Nguyệt Kỵ và ngày xung tuổi. Cưới hỏi, ký kết, khai trương thì xem thêm mục Chọn ngày.</p>
    </div>
  );
}

function ChiTiet({ m, year, birth, nay }: { m: ThangChiTiet; year: number; birth: Birth; nay: string }) {
  const [days, setDays] = useState<DayForecast[] | null>(null);
  const [err, setErr] = useState("");
  useEffect(() => {
    let song = true;
    api.days(birth, year, m.month, m.leap).then((d) => song && setDays(d.days)).catch((e) => song && setErr(e.message));
    return () => { song = false; };
  }, [birth, year, m.month, m.leap]);
  const dc = m.doi_chieu;
  return (
    <>
      <section className="card p-5 sm:p-6 grid sm:grid-cols-[auto_1fr] gap-5 sm:gap-7 items-center">
        <ScoreDial score={m.score} label={m.rating} />
        <div className="grid gap-2.5">
          <div>
            <h3 className="font-serif font-bold text-2xl">{m.label} <span className="text-muted font-normal text-lg">{m.can_chi}</span></h3>
            <p className="text-sm text-muted">{dm(m.solar_start)} đến {dm(m.solar_end)}/{m.solar_end.slice(0, 4)}{dangO(m, nay) ? " · tháng này" : ""}</p>
          </div>
          <p className="leading-relaxed font-semibold">{m.chot}</p>
          <p className="leading-relaxed">{m.chu_de} {m.dung}.</p>
          {m.cach && <p className="leading-relaxed text-sm"><b>Cách làm hợp nhất:</b> {m.cach[0].toLowerCase() + m.cach.slice(1)} <span className="text-muted">({m.chinh_tinh.join(", ")}{m.muon ? ", mượn từ cung đối diện" : ""})</span>.</p>}
        </div>
      </section>

      {m.nong.length > 0 && (
        <section className="grid gap-2" aria-label="Điểm cần để ý">
          {m.nong.map((n) => (
            <div key={n.ten + n.pos} className="border-l-2 pl-4 py-1" style={{ borderColor: n.tone > 0 ? "var(--good)" : n.tone < 0 ? "var(--bad)" : "var(--gold)" }}>
              <div className="font-semibold">{n.ten}</div>
              <p className="text-sm leading-relaxed">{n.text}</p>
            </div>
          ))}
        </section>
      )}

      <section className="card px-5 sm:px-6 py-2" aria-label="Từng mảng">
        {m.mang.map((x, i) => (
          <div key={x.key} className={`grid sm:grid-cols-[9.5rem_1fr] gap-x-6 gap-y-2 py-4 ${i ? "border-t border-line" : ""}`}>
            <div className="flex sm:grid items-baseline sm:content-start justify-between gap-1">
              <h4 className="font-serif font-bold text-lg leading-snug">{x.ten}</h4>
              <div className="text-sm"><b className="text-xl font-serif tabular-nums" style={{ color: scoreTone(x.score) }}>{x.score}</b> <span className="text-muted">{x.rating}</span></div>
            </div>
            <div className="grid gap-2">
              <p className="leading-relaxed">{x.text}</p>
              <ul className="grid gap-1 text-sm">
                {x.nen.map((n) => <li key={n} className="flex gap-2"><span aria-hidden="true" className="text-gold">→</span><span>{n}.</span></li>)}
              </ul>
              <p className="text-xs text-muted">Căn cứ: {x.can_cu}.</p>
            </div>
          </div>
        ))}
      </section>

      <section className="card p-5 sm:p-6 grid gap-4">
        <h3 className="font-serif font-bold text-lg">Ngày trong tháng</h3>
        {err ? <p className="text-sm text-bad">{err}</p> : days?.length ? <CacNgay days={days} nay={nay} /> : <p className="text-sm text-muted">Đang tính…</p>}
      </section>

      <section className="card p-5 sm:p-6 grid gap-2 text-sm">
        <h3 className="font-serif font-bold text-lg">Kết quả này chắc tới đâu</h3>
        <p className="leading-relaxed">
          Sách dạy hai cách tìm cung của tháng. Theo cách chính, tháng này ở cung <b>{m.cung}</b> ({m.score}, {m.rating.toLowerCase()}).
          Theo cách khởi từ Tiểu hạn, tháng ở cung <b>{dc.cung}</b> ({dc.score}, {dc.rating.toLowerCase()}).{" "}
          {dc.khop === "cung" ? "Hai cách cùng một mức, nên phần chung của tháng khá nhất quán."
            : dc.khop === "nguoc" ? "Hai cách trái nhau, nên đừng coi điểm chung của tháng là chắc. Hãy đọc kỹ từng mảng và so với thực tế."
            : "Hai cách lệch nhau một mức, nên coi điểm chung của tháng là tương đối."}
        </p>
        <p className="text-muted leading-relaxed">Tứ Hóa của tháng: {m.tu_hoa.map((h) => `${h.star} hóa ${h.hoa.replace("Hóa ", "")} (cung ${h.cung})`).join(", ")}.</p>
      </section>
    </>
  );
}

export default function VanThang({ birth, currentYear, mo, aiEnabled, onAskAI }: {
  birth: Birth; currentYear: number; mo: { year: number; label: string } | null; aiEnabled: boolean;
  onAskAI: (year: number, month: number, label: string) => void;
}) {
  const nay = homNay();
  const [year, setYear] = useState(mo?.year ?? currentYear);
  const [d, setD] = useState<Du | null>(null);
  const [chon, setChon] = useState(0);
  const [err, setErr] = useState("");

  useEffect(() => {
    let song = true;
    const lay = async () => {
      let r = await api.months(birth, year);
      // từ 1/1 dương tới Tết vẫn là năm âm cũ
      if (!d && !mo && r.months.length && nay < r.months[0].solar_start) r = await api.months(birth, year - 1);
      if (!song) return;
      const i = r.months.findIndex((m) => (mo && r.year === mo.year && !d ? m.label === mo.label : dangO(m, nay)));
      setErr(""); setD(r); setYear(r.year); setChon(Math.max(0, i));
    };
    if (d?.year !== year) lay().catch((e) => song && setErr(e.message));
    return () => { song = false; };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [birth, year]);

  const m = d?.months[chon];
  return (
    <div className="grid gap-5">
      <section className="card p-4 sm:p-5 grid gap-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div><span className="font-serif font-bold text-lg">Năm {d?.year ?? year}{d ? ` · ${d.can_chi}` : ""}</span> <span className="text-sm text-muted">tháng âm lịch</span></div>
          <div className="flex gap-2">
            <button type="button" className="btn-ghost" disabled={year <= 1902} onClick={() => setYear(year - 1)}>‹ {year - 1}</button>
            <button type="button" className="btn-ghost" disabled={year >= 2098} onClick={() => setYear(year + 1)}>{year + 1} ›</button>
          </div>
        </div>
        {err && <p className="text-sm text-bad">{err}</p>}
        {!d && !err && <p className="text-sm text-muted">Đang tính…</p>}
        {d && !d.months.length && <p className="text-sm text-muted">Năm {d.year} bạn chưa sinh nên chưa có vận tháng.</p>}
        {d?.ghi && d.months.length > 0 && <p className="text-sm text-muted leading-relaxed">{d.ghi}</p>}
        {d && d.months.length > 0 && <NamThang months={d.months} chon={chon} onPick={setChon} nay={nay} />}
      </section>

      {d && m && <ChiTiet key={`${d.year}${m.label}`} m={m} year={d.year} birth={birth} nay={nay} />}
      {d && m && (
        <div className="flex flex-wrap justify-between gap-2">
          <button type="button" className="btn-ghost" disabled={chon === 0} onClick={() => setChon(chon - 1)}>‹ Tháng trước</button>
          {!BAN_TINH && <button type="button" className="btn" disabled={!aiEnabled} onClick={() => onAskAI(d.year, m.month, m.label)}>Hỏi AI về {m.label.toLowerCase()}</button>}
          <button type="button" className="btn-ghost" disabled={chon >= d.months.length - 1} onClick={() => setChon(chon + 1)}>Tháng sau ›</button>
        </div>
      )}

      {d && d.months.length > 0 && (
        <section className="card p-5 sm:p-6 grid gap-4">
          <h3 className="font-serif font-bold text-lg">Việc nào hợp tháng nào trong năm {d.year}</h3>
          <div className="grid">
            {d.viec.map((v, i) => (
              <div key={v.key} className={`grid sm:grid-cols-[9.5rem_1fr_1fr] gap-x-6 gap-y-1 py-3 text-sm ${i ? "border-t border-line" : ""}`}>
                <b>{v.ten}</b>
                <span><span className="text-good">Cao nhất:</span> {v.tot.map((x) => `${x.label.toLowerCase()} (${x.score})`).join(", ")}</span>
                <span><span className="text-bad">Thấp nhất:</span> {v.giu.map((x) => `${x.label.toLowerCase()} (${x.score})`).join(", ")}</span>
              </div>
            ))}
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-sm tabular-nums border-collapse">
              <thead><tr className="text-xs text-muted text-left">
                <th className="font-normal py-2 pr-2">Tháng</th>{d.viec.map((v) => <th key={v.key} className="font-normal py-2 px-1 text-center">{v.ten.split(",")[0]}</th>)}</tr></thead>
              <tbody>
                {d.months.map((x, i) => (
                  <tr key={x.label} className="border-t border-line" style={i === chon ? { background: "var(--gold-soft)" } : undefined}>
                    <th className="font-normal text-left py-1 pr-2"><button type="button" className="py-1 text-left underline decoration-line underline-offset-4 whitespace-nowrap"
                      onClick={() => { setChon(i); window.scrollTo({ top: 0, behavior: "smooth" }); }}>{x.month}{x.leap ? " nhuận" : ""} <span className="text-xs text-muted">từ {dm(x.solar_start)}</span></button></th>
                    {x.mang.map((g) => <td key={g.key} className="text-center px-1 font-semibold" style={{ color: scoreTone(g.score) }}>{g.score}</td>)}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}

      <Sources method="Cung của tháng được đọc như cung Mệnh của tháng, các cung khác xoay theo. Điểm mỗi mảng là trung bình của cung xoay theo tháng và cung gốc cùng tên, sau khi đặt thêm sao lưu năm và lưu tháng. Tứ Hóa tháng lấy theo can của tháng."
        items={[
          "Cách chính: từ cung Thái Tuế của năm đếm nghịch tới tháng sinh, rồi đếm thuận tới giờ sinh (khẩu quyết an Đẩu Quân; phần mềm mã nguồn mở iztro dùng cùng cách).",
          "Cách đối chiếu: khởi từ cung Tiểu hạn rồi đếm như trên (một trong ba cách trong «Tử Vi Đẩu Số Tân Biên», Vân Đằng Thái Thứ Lang).",
          "Lời luận từng mảng do ForTun viết theo nghĩa truyền thống của sao. Tỉ lệ chấm điểm là quy ước của ForTun, chưa kiểm chứng bằng dữ liệu thật.",
          "Sức khỏe và tiền bạc chỉ để tham khảo, không thay bác sĩ hay người tư vấn tài chính.",
        ]} />
    </div>
  );
}
