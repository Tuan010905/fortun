"use client";

import { useEffect, useState } from "react";
import { api, Birth, NumArrow, NumCell, Numerology } from "@/lib/api";
import { KeyFacts, Sources } from "./Section";

const PLANE_ROWS = ["Trí tuệ", "Tâm hồn", "Thể chất"];

function Grid({ cells, compare, title }: { cells: NumCell[][]; compare?: NumCell[][]; title: string }) {
  return (
    <div className="grid gap-1.5 justify-items-center">
      <div className="text-xs text-muted">{title}</div>
      <div className="grid grid-cols-[auto_repeat(3,3.5rem)] gap-1">
        {cells.map((row, r) => (
          <div key={r} className="contents">
            <div className="text-[10px] text-muted self-center pr-1 text-right w-12">{PLANE_ROWS[r]}</div>
            {row.map((c, k) => {
              const filled = !!compare && !compare[r][k].lan && c.lan > 0;
              return (
                <div key={c.so} className={`h-14 rounded-md border flex items-center justify-center font-serif font-bold text-lg tabular-nums ${
                  c.lan ? (filled ? "border-good bg-good-soft" : "border-gold bg-gold-soft") : "border-line text-muted"}`}
                  title={`Số ${c.so}: ${c.lan} lần`}>
                  {c.lan ? String(c.so).repeat(Math.min(c.lan, 4)) : <span className="text-xs font-sans font-normal opacity-40">{c.so}</span>}
                </div>
              );
            })}
          </div>
        ))}
      </div>
    </div>
  );
}

function ArrowItem({ a }: { a: NumArrow }) {
  const good = a.loai === "manh";
  return (
    <div className={`rounded-lg border p-3 text-sm ${good ? "border-good" : "border-bad"}`}>
      <div className="font-semibold" style={{ color: good ? "var(--good)" : "var(--bad)" }}>
        {good ? "↗" : "○"} {a.ten} <span className="font-normal text-muted">({a.so.join("-")}{good ? "" : " trống"})</span>
      </div>
      <div className="mt-1">{a.y}</div>
    </div>
  );
}

function Big({ n, label, sub }: { n: string; label: string; sub?: string }) {
  return (
    <div className="rounded-xl p-3 text-center" style={{ background: "var(--surface-2)" }}>
      <div className="text-3xl font-serif font-bold text-gold tabular-nums">{n}</div>
      <div className="text-sm font-semibold">{label}</div>
      {sub && <div className="text-[11px] text-muted">{sub}</div>}
    </div>
  );
}

export default function ThanSoHoc({ birth, currentYear }: { birth: Birth; currentYear: number }) {
  const [year, setYear] = useState(currentYear);
  const [d, setD] = useState<Numerology | null>(null);
  const [err, setErr] = useState("");

  useEffect(() => {
    let alive = true;
    api.numerology(birth, year).then((r) => { if (alive) { setD(r); setErr(""); } }).catch((e) => setErr(e.message));
    return () => { alive = false; };
  }, [birth, year]);

  if (err) return <div className="card p-5 text-bad text-sm">{err}</div>;
  if (!d) return <div className="card p-5 text-sm text-muted">Đang tính…</div>;
  const r = d.so_chu_dao;
  const t = d.ten;
  const chiTenGoi = !!t && t.chu.trim().split(/\s+/).length < 2;      // hồ sơ mới có tên gọi, chưa có họ và đệm
  const age = year - Number(d.ngay_sinh.slice(0, 4));
  const curPeak = [...d.kim_tu_thap].reverse().find((p) => age >= p.tuoi);

  return (
    <div className="grid gap-4">
      <KeyFacts facts={[
        { label: "Số chủ đạo", value: r.label, note: r.ten },
        ...(t ? [{ label: "Số linh hồn", value: t.linh_hon.label, note: "điều bạn khao khát bên trong" }] : []),
        { label: `Năm cá nhân ${year}`, value: String(d.nam_ca_nhan.so), note: d.nam_ca_nhan.ten },
        ...(curPeak ? [{ label: "Đỉnh cao hiện tại", value: String(curPeak.so), note: `từ ${curPeak.tuoi} tuổi` }] : []),
      ]} />
      <div className="card p-5 grid gap-4">
        <div>
          <h3 className="font-serif font-bold text-lg">Các con số của bạn</h3>
          <p className="text-xs text-muted">Theo ngày sinh dương lịch {d.ngay_sinh.split("-").reverse().join("/")}
            {t ? ` và ${chiTenGoi ? "tên gọi" : "họ tên"} ${t.chu}` : ""}.</p>
        </div>
        <div className="grid grid-cols-[repeat(auto-fill,minmax(130px,1fr))] gap-2">
          <Big n={r.label} label="Số chủ đạo" sub={r.ten} />
          <Big n={d.so_ngay_sinh.label} label="Số ngày sinh" />
          {t && <Big n={t.so_ten.label} label="Số tên" sub={chiTenGoi ? "mới có tên gọi" : "cả họ tên"} />}
          {t && <Big n={t.linh_hon.label} label="Số linh hồn" sub="nguyên âm" />}
          {t && <Big n={t.bieu_dat.label} label="Số biểu đạt" sub="phụ âm" />}
          <Big n={String(d.nam_ca_nhan.so)} label={`Năm cá nhân ${year}`} sub={d.nam_ca_nhan.ten} />
        </div>
        {chiTenGoi && <p className="text-sm rounded-lg bg-gold-soft p-3">Hồ sơ mới có tên gọi <b>{t.chu}</b>, nên số tên, số linh hồn và số biểu đạt
          đang là của tên gọi. Muốn xem theo cả họ tên thì bấm «Đổi» ở đầu trang và nhập đủ như giấy khai sinh.</p>}
        {!t && <p className="text-sm rounded-lg bg-gold-soft p-3">Nhập <b>họ và tên khai sinh</b> ở ô «Họ và tên» (bấm «Đổi» ở đầu trang)
          để xem thêm số tên, số linh hồn, số biểu đạt và biểu đồ tên.</p>}
      </div>

      <div className="card p-5 grid gap-3">
        <h3 className="font-serif font-bold text-lg">Số chủ đạo {r.label} — {r.ten}</h3>
        <p className="text-xs text-muted">Cách tính: cộng mọi chữ số ngày sinh {r.cach_tinh}. Mặt phẳng: {r.mat_phang_ten}.
          {r.so === 10 && " Theo Phillips không có số chủ đạo 1 — tổng 19, 28, 37, 46 là số 10."}
          {r.tong === 33 && " Theo Phillips, 33 không phải số bậc thầy mà là số 6 có trí tưởng tượng mạnh."}</p>
        <p className="leading-relaxed">{r.ban_chat}</p>
        <div className="grid sm:grid-cols-2 gap-3 text-sm">
          <div className="rounded-lg bg-good-soft p-3"><b className="text-good">Thế mạnh</b><div className="mt-1">{r.the_manh}</div></div>
          <div className="rounded-lg bg-bad-soft p-3"><b className="text-bad">Cần lưu ý</b><div className="mt-1">{r.luu_y}</div></div>
        </div>
        <p className="text-sm"><b>Mục đích sống:</b> {r.muc_dich}</p>
        <p className="text-sm"><b>Nghề nghiệp hợp:</b> {r.nghe}.</p>
        <p className="text-sm border-l-2 border-gold pl-3"><b>Số ngày sinh {d.so_ngay_sinh.label}</b> — «con người thứ hai» bổ trợ:
          {" "}{d.so_ngay_sinh.y}{d.so_ngay_sinh.trung_chu_dao ? " Trùng số chủ đạo nên nét này càng được củng cố." : ""}</p>
      </div>

      <div className="card p-5 grid gap-4">
        <h3 className="font-serif font-bold text-lg">Biểu đồ ngày sinh</h3>
        <div className="flex flex-wrap gap-6 justify-center">
          <Grid cells={d.bieu_do.luoi} title="Biểu đồ ngày sinh" />
          {t && <Grid cells={t.luoi_ten} compare={d.bieu_do.luoi} title="Biểu đồ tên (xanh = bù chỗ trống)" />}
        </div>
        <div className="grid sm:grid-cols-3 gap-2 text-sm">
          {d.bieu_do.mat_phang.map((p) => (
            <div key={p.key} className={`rounded-lg border p-2.5 ${p.manh_nhat ? "border-gold bg-gold-soft" : "border-line"}`}>
              <b>{p.ten}</b> · {p.so_luong} số{p.manh_nhat ? " · mạnh nhất" : ""}
              <div className="text-xs text-muted">{p.y}</div>
            </div>
          ))}
        </div>
        <div className="grid gap-2 text-sm">
          {d.bieu_do.so.map((x) => (
            <div key={x.so} className="grid grid-cols-[3rem_1fr] gap-2 items-start">
              <div className={`font-serif font-bold text-center rounded-md py-1 ${x.lan ? "bg-gold-soft" : "border border-dashed border-line text-muted"}`}>
                {x.lan ? String(x.so).repeat(Math.min(x.lan, 4)) : x.so}
              </div>
              <div><span className="text-muted text-xs">Số {x.so} ({x.chu_de}) — {x.lan ? `${x.lan} lần` : "thiếu"}:</span> {x.y}</div>
            </div>
          ))}
        </div>
      </div>

      <div className="card p-5 grid gap-3">
        <h3 className="font-serif font-bold text-lg">Các mũi tên</h3>
        <p className="text-xs text-muted">Ba ô thẳng hàng đều có số là mũi tên sức mạnh; đều trống là mũi tên trống — điểm cần rèn luyện.</p>
        {d.mui_ten.length ? <div className="grid sm:grid-cols-2 gap-2">{d.mui_ten.map((a) => <ArrowItem key={a.ten} a={a} />)}</div>
          : <p className="text-sm">{d.khong_mui_ten}</p>}
        {d.co_lap.map((c) => <p key={c.so} className="text-sm border-l-2 border-bad pl-3">{c.y}</p>)}
        {t && t.mui_ten_tong_hop.length > 0 && (
          <div className="grid gap-2">
            <div className="text-sm font-semibold">Cái tên tạo thêm mũi tên khi gộp với ngày sinh:</div>
            <div className="grid sm:grid-cols-2 gap-2">{t.mui_ten_tong_hop.map((a) => <ArrowItem key={a.ten} a={a} />)}</div>
          </div>
        )}
      </div>

      <div className="card p-5 grid gap-3">
        <h3 className="font-serif font-bold text-lg">Kim tự tháp — 4 đỉnh cao của tuổi trưởng thành</h3>
        <p className="text-xs text-muted">Đỉnh 1 ở tuổi 36 − số chủ đạo, các đỉnh sau cách nhau 9 năm và luôn rơi vào năm cá nhân 9.
          Ảnh hưởng bắt đầu từ năm trước và kéo dài vài năm sau mỗi đỉnh.</p>
        <div className="grid sm:grid-cols-2 gap-2">
          {d.kim_tu_thap.map((p) => (
            <div key={p.thu} className={`rounded-lg border p-3 text-sm ${curPeak?.thu === p.thu ? "border-gold bg-gold-soft" : "border-line"}`}>
              <div className="flex justify-between items-baseline">
                <b>Đỉnh {p.thu}: số {p.so}</b>
                <span className="text-muted">{p.tuoi} tuổi · năm {p.nam}</span>
              </div>
              <div className="text-xs text-muted">{p.cach_tinh}{curPeak?.thu === p.thu ? " · đang chịu ảnh hưởng" : ""}</div>
              <div className="mt-1">{p.y}</div>
            </div>
          ))}
        </div>
      </div>

      <div className="card p-5 grid gap-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h3 className="font-serif font-bold text-lg">Năm cá nhân {year}: số {d.nam_ca_nhan.so} — {d.nam_ca_nhan.ten}</h3>
          <div className="flex items-center gap-2">
            <button className="btn-ghost" type="button" onClick={() => setYear(year - 1)}>‹</button>
            <input className="input w-24 text-center" type="number" value={year} min={1901} max={2099}
              onChange={(e) => setYear(Number(e.target.value))} aria-label="Năm xem" />
            <button className="btn-ghost" type="button" onClick={() => setYear(year + 1)}>›</button>
          </div>
        </div>
        <p className="leading-relaxed">{d.nam_ca_nhan.y}</p>
        <p className="text-xs text-muted">Năm cá nhân tính theo năm dương lịch (1/1–31/12): số của năm + ngày và tháng sinh.
          Chu kỳ 9 năm: đỉnh lớn ở năm 9 và 1, đỉnh nhỏ ở năm 6, đáy (năm củng cố) ở năm 4 và 7.</p>
        <div className="flex items-end gap-1.5 h-28">
          {d.nam_ca_nhan.chu_ky.map((c) => {
            const h = { 1: 85, 2: 60, 3: 55, 4: 30, 5: 50, 6: 65, 7: 35, 8: 70, 9: 95 }[c.so] ?? 50;
            return (
              <button key={c.nam} type="button" onClick={() => setYear(c.nam)} className="flex-1 flex flex-col items-center justify-end h-full">
                <span className="text-[11px] font-semibold">{c.so}</span>
                <div className="w-full rounded-t-md" style={{ height: `${h}%`, background: c.nam === year ? "var(--accent, var(--gold))" : "var(--gold-soft)",
                  outline: c.nam === year ? "2px solid var(--ink)" : "none" }} />
                <span className="text-[10px] text-muted mt-1">{c.nam}</span>
              </button>
            );
          })}
        </div>
        <h4 className="font-semibold text-sm">Mỗi tháng dương lịch năm {year} hợp làm gì</h4>
        <ol className="grid sm:grid-cols-2 gap-x-6 text-sm" aria-label={`Từng tháng dương lịch năm ${year}`}>
          {d.nam_ca_nhan.thang.map((m) => (
            <li key={m.thang} className="grid grid-cols-[4.75rem_1.5rem_1fr] items-baseline border-t border-line py-1.5">
              <span className="text-muted">Tháng {m.thang}</span><b className="font-serif tabular-nums">{m.so}</b><span>{m.y}</span>
            </li>
          ))}
        </ol>
        <p className="text-xs text-muted">Tháng cá nhân = năm cá nhân + tháng dương lịch (cách tính phổ biến; sách Phillips mô tả từng tháng trong năm cá nhân).</p>
      </div>

      {t && (
        <div className="card p-5 grid gap-3">
          <h3 className="font-serif font-bold text-lg">{chiTenGoi ? "Tên gọi" : "Họ tên"} {t.chu}</h3>
          <div className="grid sm:grid-cols-3 gap-2 text-sm">
            <div className="rounded-lg border border-line p-3"><b>Linh hồn {t.linh_hon.label}</b> <span className="text-muted text-xs">(nguyên âm, tổng {t.linh_hon.tong})</span><div>{t.linh_hon.y}</div></div>
            <div className="rounded-lg border border-line p-3"><b>Biểu đạt {t.bieu_dat.label}</b> <span className="text-muted text-xs">(phụ âm, tổng {t.bieu_dat.tong})</span><div>{t.bieu_dat.y}</div></div>
            <div className="rounded-lg border border-line p-3"><b>Số tên {t.so_ten.label}</b> <span className="text-muted text-xs">(tổng {t.so_ten.tong})</span><div>{t.so_ten.quan_he}</div></div>
          </div>
          {t.ten_goi && <p className="text-sm text-muted">Tên gọi hằng ngày «{t.ten_goi.chu}» (Phillips coi trọng tên đang dùng nhất):
            linh hồn {t.ten_goi.linh_hon}, biểu đạt {t.ten_goi.bieu_dat}, số tên {t.ten_goi.so_ten}.</p>}
          <p className="text-sm">
            {t.bu_dap.length ? <>Cái tên <b>bù</b> cho số còn thiếu trong ngày sinh: {t.bu_dap.join(", ")}. </> : "Cái tên không bù thêm số nào còn thiếu trong ngày sinh. "}
            {t.van_thieu.length ? <>Sau khi gộp, vẫn còn thiếu: {t.van_thieu.join(", ")}. Cách tập nằm ở các dòng «thiếu» của biểu đồ ngày sinh phía trên.</> : "Gộp tên và ngày sinh thì đủ cả 9 số."}
          </p>
          <p className="text-xs text-muted">Quy đổi theo bảng Pythagoras (A, J, S = 1 … I, R = 9), bỏ dấu tiếng Việt, Đ = D.
            Y tính là phụ âm, chỉ là nguyên âm khi từ đó không có A, E, I, O, U (ví dụ My, Vy).</p>
        </div>
      )}

      <details className="card p-5">
        <summary className="cursor-pointer font-serif font-bold">Tham khảo trường phái phương Tây (Hans Decoz)</summary>
        <div className="grid gap-3 mt-3 text-sm">
          <p className="text-xs text-muted">Trường phái này tính khác Phillips (rút gọn riêng ngày, tháng, năm và coi 11, 22, 33 là số bậc thầy),
            nên kết quả có thể khác. Hệ thống hiển thị để bạn đối chiếu, không trộn vào phần luận chính.</p>
          <p><b>Số đường đời: {d.decoz.duong_doi}</b> ({d.decoz.cach_tinh})
            {d.decoz.duong_doi !== r.so ? ` — khác số chủ đạo ${r.label} theo Phillips.` : " — trùng với Phillips."}</p>
          <p><b>Số thái độ: {d.decoz.thai_do.so}</b> — ấn tượng đầu tiên: {d.decoz.thai_do.y}</p>
          <div className="grid gap-1.5">
            <b>Bốn thử thách</b>
            {d.decoz.thu_thach.filter((c, i, ds) => ds.findIndex((x) => x.so === c.so) === i).map((c) => (
              <div key={c.so}><b>Số {c.so}</b> ({d.decoz.thu_thach.filter((x) => x.so === c.so).map((x) => x.giai_doan).join("; ")}): {c.y}</div>
            ))}
          </div>
          {d.decoz.no_nghiep.length > 0 && (
            <div className="grid gap-1"><b>Nợ nghiệp</b>{d.decoz.no_nghiep.map((k) => <div key={k.so}>{k.y}</div>)}</div>
          )}
        </div>
      </details>

      <Sources method="Số chủ đạo = cộng mọi chữ số của ngày sinh dương lịch (giữ 10, 11, 22); số tên theo bảng Pythagoras (A=1 … I=9); biểu đồ ngày sinh xếp các chữ số vào lưới 3×3."
        items={[`Nguồn chính: ${d.nguon.chinh}.`, `Phần phụ: ${d.nguon.phu}.`,
          "Lời luận do ForTun viết lại từ sách gốc, mang tính tham khảo để hiểu mình, không phải căn cứ khoa học."]} />
    </div>
  );
}
