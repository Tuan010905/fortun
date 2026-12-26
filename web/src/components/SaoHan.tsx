"use client";

import { SaoHan as SaoHanData, SaoHanChuaSinh } from "@/lib/api";

const TINH = { 1: "Cát tinh", 0: "Trung tinh", [-1]: "Hung tinh" } as Record<number, string>;
const toneOf = (t: number) => (t > 0 ? "var(--good)" : t < 0 ? "var(--bad)" : "var(--gold)");
const LEVEL_TONE = ["var(--good)", "var(--gold)", "var(--bad)"];

function Tile({ title, name, tone, children }: { title: string; name: string; tone: string; children: React.ReactNode }) {
  return (
    <div className="rounded-lg border border-line p-3 grid gap-1 content-start">
      <div className="text-xs text-muted">{title}</div>
      <div className="font-serif font-bold text-base" style={{ color: tone }}>{name}</div>
      <div className="text-sm leading-relaxed grid gap-1">{children}</div>
    </div>
  );
}

const Mark = ({ ok }: { ok: boolean | null }) => ok === null
  ? <span className="text-muted" title="Chưa đến tuổi trưởng thành — không xét">—</span>
  : <span className="font-semibold" style={{ color: ok ? "var(--good)" : "var(--bad)" }}>{ok ? "✓" : "✕"}</span>;

export default function SaoHan({ d: data }: { d: SaoHanData | SaoHanChuaSinh }) {
  if (data.chua_sinh) {
    return (
      <div className="card p-5 grid gap-1">
        <h3 className="font-serif font-bold text-lg">Sao hạn năm {data.year} ({data.can_chi})</h3>
        <p className="text-sm text-muted">{data.thong_bao}</p>
      </div>
    );
  }
  const d = data;
  const male = d.gender === "nam";
  const s = d.sao;
  return (
    <div className="card p-5 grid gap-4">
      <div className="flex flex-wrap items-baseline justify-between gap-2">
        <h3 className="font-serif font-bold text-lg">Sao hạn năm {d.year} ({d.can_chi}) · {d.tuoi} tuổi mụ</h3>
        <span className="text-sm font-semibold rounded-full px-3 py-0.5 border"
          style={{ color: LEVEL_TONE[d.tong.level], borderColor: LEVEL_TONE[d.tong.level] }}>
          {d.tong.label}
        </span>
      </div>
      <p className="text-xs text-muted -mt-2">
        Theo lịch dân gian (Cửu Diệu, 8 hạn, Tam Tai, Kim Lâu, Hoang Ốc){d.tong.why.length ? ` — năm này có: ${d.tong.why.join(", ")}` : ""}.
      </p>

      <div className="grid grid-cols-[repeat(auto-fill,minmax(210px,1fr))] gap-3">
        <Tile title="Sao chiếu mệnh" name={`${s.ten}${s.han ? ` ${s.han}` : ""}`} tone={toneOf(s.tinh)}>
          <div><span className="font-semibold" style={{ color: toneOf(s.tinh) }}>{TINH[s.tinh]}</span> · {s.goc}</div>
          <div>{s.y}</div>
          {s.thang_ky_text && <div className="text-muted">Tháng cần giữ gìn: {s.thang_ky_text} âm lịch.</div>}
        </Tile>
        <Tile title="Hạn năm" name={d.han?.ten ?? "—"} tone={d.han ? toneOf(d.han.nang === 2 ? -1 : d.han.nang === 1 ? 0 : 1) : "var(--muted)"}>
          <div>{d.han ? d.han.y : d.han_note}</div>
          {d.han && <div className="text-muted">{d.han.nang === 2 ? "Hạn nặng" : d.han.nang === 1 ? "Hạn xấu vừa" : "Hạn nhẹ"}</div>}
        </Tile>
        <Tile title="Tam Tai" name={d.tam_tai.pham ? `Phạm — ${d.tam_tai.nam_thu}` : "Không phạm"}
          tone={d.tam_tai.pham ? "var(--bad)" : "var(--good)"}>
          <div>Với tuổi của bạn, các năm {d.tam_tai.chi.join(", ").replace(/, ([^,]*)$/, " và $1")} là năm Tam Tai.</div>
          <div className="text-muted">{d.tam_tai.pham ? "Đợt hiện tại" : "Đợt tới"}: {d.tam_tai.years.join(" – ")}</div>
        </Tile>
        {d.nguoi_lon ? (
          <>
            <Tile title="Kim Lâu" name={d.kim_lau.pham ? d.kim_lau.ten! : "Không phạm"} tone={d.kim_lau.pham ? "var(--bad)" : "var(--good)"}>
              <div>{d.tuoi} chia 9 dư {d.kim_lau.du || 9}{d.kim_lau.pham ? ` → ${d.kim_lau.nghia}.` : " → không rơi vào 1, 3, 6, 8."}</div>
              <div className="text-muted">{male ? "Làm nhà xét tuổi chủ nhà; cưới hỏi xét tuổi cô dâu." : "Cưới hỏi xét tuổi cô dâu; làm nhà xét tuổi chủ nhà."}</div>
            </Tile>
            <Tile title="Hoang Ốc (làm nhà)" name={`${d.hoang_oc.ten}`} tone={d.hoang_oc.tot ? "var(--good)" : "var(--bad)"}>
              <div>Cung thứ {d.hoang_oc.thu}/6 — {d.hoang_oc.y}.</div>
            </Tile>
          </>
        ) : (
          <Tile title="Kim Lâu · Hoang Ốc" name="Chưa xét" tone="var(--muted)">
            <div>Hai mục này dùng để chọn năm cưới hỏi, làm nhà nên chỉ xét khi đã trưởng thành (từ 18 tuổi).</div>
          </Tile>
        )}
        <Tile title="Thái Tuế" name={d.thai_tue.length ? "Có phạm" : "Không phạm"} tone={d.thai_tue.length ? "var(--bad)" : "var(--good)"}>
          {d.thai_tue.length ? d.thai_tue.map((t, i) => <div key={i}>{t}</div>)
            : <div>Năm {d.year_chi} không phải năm tuổi, cũng không xung với tuổi của bạn.</div>}
        </Tile>
      </div>

      <div className="rounded-lg bg-gold-soft p-3 text-sm grid gap-1.5">
        <div className="font-semibold">Nên làm gì</div>
        {d.loi_khuyen.map((t, i) => <div key={i}>• {t}</div>)}
      </div>

      <div className="rounded-lg border border-gold p-3 text-sm leading-relaxed">
        <div className="font-semibold mb-1">Đối chiếu với lá số riêng của bạn</div>
        <p>{d.doi_chieu.mo_dau}</p>
        {d.doi_chieu.dong.length > 0 && (
          <ul className="grid gap-1.5 my-2">
            {d.doi_chieu.dong.map((x) => (
              <li key={x.key} className="border-l-2 pl-3" style={{ borderColor: x.khop === "nguoc" ? "var(--bad)" : x.khop === "cung" ? "var(--good)" : "var(--gold)" }}>
                <b>{x.ten}:</b> {x.text}
              </li>
            ))}
          </ul>
        )}
        <p>{d.doi_chieu.ket}</p>
      </div>

      <details className="group">
        <summary className="cursor-pointer font-semibold text-sm">12 năm tới: năm nào làm nhà, cưới hỏi được?</summary>
        <div className="overflow-x-auto mt-2 w-0 min-w-full">
          <table className="w-full text-sm border-collapse min-w-[640px]">
            <thead>
              <tr className="text-left text-xs text-muted border-b border-line">
                <th className="py-1.5 pr-2">Năm</th><th className="pr-2">Tuổi</th><th className="pr-2">Làm nhà</th>
                <th className="pr-2">Cưới hỏi</th><th className="pr-2">Sao</th><th className="pr-2">Hạn</th>
                <th className="pr-2">Tam Tai</th><th className="pr-2">Kim Lâu</th><th>Hoang Ốc</th>
              </tr>
            </thead>
            <tbody>
              {d.outlook.map((o) => (
                <tr key={o.year} className="border-b border-line">
                  <td className="py-1.5 pr-2 whitespace-nowrap font-semibold">{o.year} <span className="font-normal text-muted text-xs">{o.can_chi}</span></td>
                  <td className="pr-2 tabular-nums">{o.tuoi}</td>
                  <td className="pr-2 text-center"><Mark ok={o.lam_nha_ok} /></td>
                  <td className="pr-2 text-center"><Mark ok={o.cuoi_ok} /></td>
                  <td className="pr-2 whitespace-nowrap" style={{ color: toneOf(o.sao_tinh) }}>{o.sao}</td>
                  <td className="pr-2 whitespace-nowrap">{o.han ?? "—"}</td>
                  <td className="pr-2">{o.tam_tai !== null ? <span className="text-bad">Có</span> : "—"}</td>
                  <td className="pr-2 whitespace-nowrap">{o.kim_lau ? <span className="text-bad">{o.kim_lau.replace("Kim Lâu ", "")}</span> : "—"}</td>
                  <td className="whitespace-nowrap" style={{ color: o.hoang_oc_tot ? "inherit" : "var(--bad)" }}>{o.hoang_oc}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p className="text-xs text-muted mt-2">
          Làm nhà ✓ = không phạm Kim Lâu, Tam Tai và Hoang Ốc rơi cung tốt (xét tuổi người đứng tên).
          {male
            ? " Cưới hỏi ✓ = không phạm Tam Tai; Kim Lâu khi cưới xét theo tuổi cô dâu — dùng tab Chọn ngày tốt với lá số của cô dâu."
            : " Cưới hỏi ✓ = không phạm Kim Lâu và Tam Tai."}
          {" "}Khi phạm, dân gian thường «mượn tuổi» người khác đứng tên làm nhà.
        </p>
      </details>

      <details>
        <summary className="cursor-pointer font-semibold text-sm">Dâng sao giải hạn, nguồn gốc và chỗ các nguồn chưa thống nhất</summary>
        <div className="text-sm leading-relaxed grid gap-2 mt-2">
          <p>Ngày dâng sao {s.ten} theo dân gian: {s.ngay_dang_text}, có thể làm vào ngày {s.ngay_dang} âm lịch hằng tháng.</p>
          <p>{d.dang_sao.y}</p>
          <p className="text-muted">{d.dang_sao.ghi_chu}</p>
          {s.lech && <p><b>Nguồn chưa thống nhất về sao {s.ten}:</b> {s.lech}</p>}
          <p className="text-muted">{d.kim_lau.canh_bao}</p>
          <ul className="text-xs text-muted list-disc pl-5 grid gap-0.5">
            {Object.values(d.nguon).map((n) => <li key={n}>{n}</li>)}
          </ul>
        </div>
      </details>
    </div>
  );
}
