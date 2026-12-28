"use client";
/** Tử Vi › Kinh Dịch: quẻ đời theo Bát tự Hà Lạc, vận từng hào và quẻ của năm, đặt cạnh điểm Tử Vi để so. */
import { useState } from "react";
import type { HaLac, Que } from "@/lib/api";
import { KeyFacts, Sources } from "./Section";

const TONE: Record<string, [string, string]> = {
  "2": ["Rất tốt", "var(--good)"], "1": ["Tốt", "var(--good)"], "0": ["Tùy cách làm", "var(--gold)"],
  "-1": ["Cần dè dặt", "var(--bad)"], "-2": ["Khó", "var(--bad)"],
};
const SO_SANH: Record<string, [string, string]> = {
  cung_tot: ["Cùng thuận", "var(--good)"], cung_xau: ["Cùng dè dặt", "var(--bad)"], que_tot: ["Quẻ sáng hơn", "var(--gold)"],
  que_xau: ["Quẻ răn", "var(--gold)"], trung_tinh: ["Chưa rõ hướng", "var(--muted)"],
};

function Tag({ text, color }: { text: string; color: string }) {
  return <span className="text-xs font-semibold rounded-full border px-2 py-0.5 whitespace-nowrap" style={{ color, borderColor: color }}>{text}</span>;
}

/** Vẽ sáu vạch, hào 1 ở dưới cùng; hào chủ tô màu đồng nhạt. */
function Hinh({ vach, hao, size = 72 }: { vach: string; hao?: number; size?: number }) {
  return (
    <svg viewBox="0 0 60 66" width={size} height={size * 1.1} role="img" aria-label={hao ? `Hình quẻ, hào chủ là hào ${hao}` : "Hình quẻ"} className="shrink-0">
      {vach.split("").map((v, i) => {
        const y = 57 - i * 11;
        const fill = hao === i + 1 ? "#b98a55" : "var(--ink)";
        return v === "1" ? <rect key={i} x="2" y={y} width="56" height="6" rx="1" fill={fill} />
          : <g key={i} fill={fill}><rect x="2" y={y} width="24" height="6" rx="1" /><rect x="34" y={y} width="24" height="6" rx="1" /></g>;
      })}
    </svg>
  );
}

function TheQue({ q, nhan, chuThich }: { q: Que; nhan: string; chuThich: string }) {
  const [tone, color] = TONE[String(q.hao.tone)];
  return (
    <section className="card p-5 grid gap-3">
      <h3 className="dau-the">{nhan}</h3>
      <div className="flex gap-4 items-start">
        <Hinh vach={q.vach} hao={q.hao.so} />
        <div className="min-w-0">
          <h4 className="font-serif font-bold text-xl">{q.ten} <span className="text-muted font-normal text-base">{q.han}</span></h4>
          <p className="text-xs text-muted">{chuThich}</p>
        </div>
      </div>
      <p className="leading-relaxed">{q.y}</p>
      <div className="rounded-lg p-3 grid gap-1" style={{ background: "var(--gold-soft)" }}>
        <div className="flex flex-wrap items-center gap-2"><b className="text-tieude">Hào {q.hao.so} là hào của bạn</b><Tag text={tone} color={color} /></div>
        <p className="leading-relaxed">{q.hao.y}.</p>
      </div>
      <dl className="grid gap-2 text-sm leading-relaxed">
        {([["Công việc", q.viec], ["Tiền bạc", q.tien], ["Tình cảm", q.tinh], ["Cách sống hợp", q.khuyen]] as const).map(([k, v]) => (
          <div key={k} className="grid sm:grid-cols-[7rem_1fr] gap-x-3"><dt className="font-semibold text-tieude">{k}</dt><dd>{v}.</dd></div>
        ))}
      </dl>
      <details className="text-sm text-muted">
        <summary className="cursor-pointer">Nguyên văn Chu Dịch</summary>
        <p className="mt-1" lang="zh-Hant">{q.quai_tu}</p>
        <p lang="zh-Hant">{q.hao.han}</p>
      </details>
    </section>
  );
}

export default function KinhDich({ d }: { d: HaLac }) {
  const [moHet, setMoHet] = useState(false);
  const nay = d.van.findIndex((v) => v.hien_tai);
  const hien = moHet || nay < 0 ? d.van : d.van.filter((_, i) => i >= nay - 1 && i <= nay + 2);
  const n = d.nam;
  return (
    <div className="grid gap-4">
      <KeyFacts facts={[
        { label: "Quẻ gốc", value: d.tien_thien.ten, note: `hào ${d.tien_thien.hao.so} · trước ${d.doi_que_tuoi} tuổi` },
        { label: "Quẻ nửa sau", value: d.hau_thien.ten, note: `hào ${d.hau_thien.hao.so} · từ ${d.doi_que_tuoi} tuổi` },
        ...(nay >= 0 ? [{ label: "Chặng này", value: `Hào ${d.van[nay].hao.so}`, note: `${d.van[nay].nam_tu}–${d.van[nay].nam_den} · ${TONE[String(d.van[nay].hao.tone)][0].toLowerCase()}` }] : []),
        ...(n ? [{ label: `Quẻ năm ${n.nam}`, value: n.ten, note: `hào ${n.hao.so} · ${TONE[String(n.hao.tone)][0].toLowerCase()}` }] : []),
      ]} />

      {n && (
        <section className="card p-5 grid gap-3">
          <h3 className="dau-the">Quẻ năm {n.nam}</h3>
          <div className="flex gap-4 items-start">
            <Hinh vach={n.vach} hao={n.hao.so} size={56} />
            <div className="min-w-0">
              <h4 className="font-serif font-bold text-lg">{n.ten}, hào {n.hao.so}</h4>
              <div className="flex flex-wrap items-center gap-2 mt-1">
                <Tag text={`Tử Vi ${n.tu_vi}/100`} color="var(--muted)" />
                <Tag text={`Quẻ: ${TONE[String(n.hao.tone)][0].toLowerCase()}`} color={TONE[String(n.hao.tone)][1]} />
              </div>
            </div>
          </div>
          <p className="leading-relaxed">{n.hao.y}.</p>
          <p className="text-sm text-muted">Quẻ nói về công việc: {n.viec}. Về tiền bạc: {n.tien}.</p>
          <p className="leading-relaxed"><b className="text-tieude">Đặt cạnh Tử Vi:</b> {n.so_sanh_chu}</p>
        </section>
      )}

      <div className="grid gap-4 lg:grid-cols-2 items-start">
        <TheQue q={d.tien_thien} nhan="Quẻ gốc (Tiên thiên)" chuThich={`Nửa đầu đời, tới ${d.doi_que_tuoi - 1} tuổi`} />
        <TheQue q={d.hau_thien} nhan="Quẻ nửa sau (Hậu thiên)" chuThich={`Từ ${d.doi_que_tuoi} tuổi trở đi`} />
      </div>

      <section className="card p-5 grid gap-3">
        <h3 className="dau-the">Từng chặng đời theo hào</h3>
        <p className="text-sm text-muted">Hào liền là 9 năm, hào đứt là 6 năm. Nhãn màu cho biết quẻ có cùng ý với đại vận Tử Vi lúc đó không.</p>
        <ol className="grid gap-2">
          {hien.map((v) => {
            const ss = v.so_sanh ? SO_SANH[v.so_sanh] : null;
            return (
              <li key={v.tu} className="rounded-lg p-3 grid gap-1 border" aria-current={v.hien_tai ? "true" : undefined}
                style={{ borderColor: v.hien_tai ? "var(--accent)" : "var(--line)" }}>
                <div className="flex flex-wrap items-center gap-x-2 gap-y-1">
                  <b className="text-tieude">{v.tu}–{v.den} tuổi</b><span className="text-sm text-muted">{v.nam_tu}–{v.nam_den}</span>
                  {v.hien_tai && <Tag text="Bây giờ" color="var(--accent)" />}
                  {ss && <Tag text={ss[0]} color={ss[1]} />}
                </div>
                <p className="text-sm leading-relaxed">{v.hao.y}.</p>
                <p className="text-xs text-muted">{v.que}, hào {v.hao.so}{v.tu_vi !== null ? ` · Tử Vi ${v.tu_vi}/100, đại vận ${v.dai_van.join(", ")}` : ""}</p>
              </li>
            );
          })}
        </ol>
        {nay >= 0 && <button type="button" className="btn-ghost justify-self-start" aria-expanded={moHet} onClick={() => setMoHet(!moHet)}>
          {moHet ? "Chỉ xem quanh hiện tại" : "Xem cả 12 chặng"}</button>}
      </section>

      <Sources method={`Bốn trụ ${d.tru.nam}, ${d.tru.thang}, ${d.tru.ngay}, ${d.tru.gio} đổi ra số Hà Đồ, Lạc Thư: thiên số ${d.thien_so}, địa số ${d.dia_so}, ghép thành quẻ gốc; giờ sinh định hào chủ.`}
        items={[
          "Phép Bát tự Hà Lạc, tương truyền của Trần Đoàn, người cũng được coi là tổ của Tử Vi. Đã thử lại với các ví dụ trong tài liệu tiếng Trung và tiếng Việt.",
          "Năm đổi ở Lập Xuân và tháng đổi theo tiết khí, nên trụ năm, tháng có thể khác lá số nếu bạn sinh sát mốc.",
          "Nguyên văn quẻ và hào chép từ Chu Dịch bản Wikisource. Lời tiếng Việt do ForTun viết lại, chưa có chuyên gia duyệt.",
          "Đây là một phép xem khác đặt cạnh Tử Vi. Hai phép trùng ý không phải là bằng chứng khoa học.",
        ]} />
    </div>
  );
}
