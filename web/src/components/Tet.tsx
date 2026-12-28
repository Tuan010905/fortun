"use client";
/**
 * Hôm nay › Tết: lịch việc cần làm từ tháng Chạp tới rằm tháng Giêng, tuổi xông đất, điều kiêng đầu năm.
 * Mục này chỉ nằm trên thanh chọn trong mùa Tết (meta.tet.hien); địa chỉ ?tab=tet thì lúc nào cũng mở được.
 */
import { useEffect, useMemo, useState } from "react";
import { api, Birth, TetPlan, TetViec, User, UserContext, XongDat, XongTuoi } from "@/lib/api";
import { cungNguoi, dsNgayNho, NgayNho, useNgayNho } from "@/lib/nha";
import { dangNhac, suaNgayNho } from "@/lib/nhac";
import { fmt, iso, thuNgan, tuoiTron } from "@/lib/ngay";
import { useDsHoSo } from "./HoSo";
import { ngayTrong } from "./NgayNhoForm";
import { KeyFacts, Sources } from "./Section";
import { HoiNhanh } from "./Today";

const DOAN: [TetViec["doan"], string][] = [["truoc", "Trước Tết"], ["tet", "Giao thừa và ba ngày Tết"], ["gieng", "Ra Giêng"]];
const ngan = (d: string) => fmt(d).slice(0, 5);
const hoaDau = (t: string) => t.charAt(0).toUpperCase() + t.slice(1);

// ---------------- Ghi vào Lịch, đánh dấu đã xong ----------------
const thanhNgay = (x: TetViec): NgayNho => {
  const [nam, thang, ngay] = x.date.split("-").map(Number);
  return { ...ngayTrong("viec", { ngay, thang, nam }), ten: x.ghi! };
};
const coTrongLich = (nho: NgayNho[], x: TetViec) => {
  const [nam, thang, ngay] = x.date.split("-").map(Number);
  return nho.some((y) => y.lich === "duong" && y.ngay === ngay && y.thang === thang && y.nam === nam && y.ten === x.ghi);
};

/** Việc đã làm xong của từng người trong mỗi mùa Tết, nhớ trên máy: ngày của một việc có thể dời, nên nhớ theo tên việc. */
function useDaXong(birth: Birth, nam: number | undefined) {
  const khoa = `fortun.tet_xong.${nam}`, nguoi = `${birth.name.trim()}|${birth.year}-${birth.month}-${birth.day}|`;
  const [ds, setDs] = useState<string[]>([]);
  useEffect(() => { try { setDs(JSON.parse(localStorage.getItem(khoa) ?? "[]")); } catch { setDs([]); } }, [khoa]);
  const doi = (key: string) => {
    const k = nguoi + key, moi = ds.includes(k) ? ds.filter((x) => x !== k) : [...ds, k];
    setDs(moi);
    try { localStorage.setItem(khoa, JSON.stringify(moi)); } catch { /* chế độ ẩn danh: chỉ nhớ tới lúc đóng trang */ }
  };
  return { xong: (key: string) => ds.includes(nguoi + key), doi };
}

function Dong({ x, mo, xong, daGhi, onXong, onGhi, onMoNgay }: {
  x: TetViec; mo: boolean; xong: boolean; daGhi: boolean; onXong: () => void; onGhi: () => void; onMoNgay: (d: string) => void;
}) {
  return (
    <li>
      <details className="group" open={mo}>
        <summary className="flex items-start gap-3 py-3 cursor-pointer list-none [&::-webkit-details-marker]:hidden">
          <span className="w-12 shrink-0 text-center leading-tight text-ink">
            {xong ? <span className="text-good font-bold">Xong</span> : <><span className="block text-xs text-muted">{thuNgan(x.date)}</span><b className="tabular-nums">{ngan(x.date)}</b></>}
          </span>
          <span className={`grid gap-0.5 min-w-0 flex-1 ${xong ? "line-through opacity-60" : ""}`}>
            <span className="font-serif font-bold text-lg leading-snug">{x.ten}</span>
            {!xong && <span className="text-sm text-ink">{x.tom ?? <span className="tabular-nums font-semibold">{x.khung ?? "Lúc nào rảnh trong ngày"}</span>}{daGhi && <span className="text-muted"> · đã ghi vào Lịch</span>}</span>}
          </span>
          <svg aria-hidden viewBox="0 0 12 8" className="mt-2 w-3 h-2 text-gold transition-transform group-open:rotate-180" fill="none" stroke="currentColor" strokeWidth="1.8"><path d="M1 1.5l5 5 5-5" /></svg>
        </summary>
        <div className="grid gap-2 pb-4 pl-15 leading-relaxed">
          <p>{x.lam}</p>
          {x.dong && x.dong.length > 0 && (
            <ul className="grid gap-1.5">
              {x.dong.map((d) => (
                <li key={d.khung} className="border-l-2 pl-3" style={{ borderColor: d.de_y ? "var(--bad)" : "var(--good)" }}>
                  <b className="tabular-nums whitespace-nowrap">{d.khung}</b>{" "}{d.ten}{d.them && <span className="text-muted">: {d.them}</span>}
                </li>
              ))}
            </ul>
          )}
          {x.quen && x.quen.length > 0 && (
            <div className="grid gap-1 text-sm">
              <span className="text-muted">Những ngày nhiều nơi hay mở hàng, xét theo tuổi bạn:</span>
              <ul className="grid gap-1">
                {x.quen.map((q) => <li key={q.ngay}><b>{q.ngay}</b> ({q.ngan}): {q.ket === "cho" ? <span className="text-bad">nên tránh</span> : "dùng được"}, {q.vi}</li>)}
              </ul>
            </div>
          )}
          {x.luu_y && <p className="text-sm border-l-2 border-gold pl-3">{x.luu_y}</p>}
          <p className="text-sm text-muted">
            {hoaDau(x.am)}.{x.vi && ` Vì ${x.vi}.`}{x.khac && <> Cũng được: <span className="tabular-nums">{x.khac}</span>.</>}{" "}
            <button type="button" className="underline underline-offset-4 decoration-gold text-ink" onClick={() => onMoNgay(x.date)}>Xem kỹ ngày {ngan(x.date)}</button>
          </p>
          <div className="flex flex-wrap gap-2">
            {x.ghi && !daGhi && !xong && <button type="button" className="btn-ghost" onClick={onGhi}>Ghi vào Lịch</button>}
            {x.doan !== "tet" && <button type="button" className="btn-ghost" onClick={onXong}>{xong ? "Chưa xong" : "Đã làm xong"}</button>}
          </div>
        </div>
      </details>
    </li>
  );
}

// ---------------- Xông đất ----------------
const MAU: Record<string, string> = { rat_hop: "var(--good)", hop: "var(--good)", duoc: "var(--gold)", thuong: "var(--muted)", kem: "var(--bad)", tranh: "var(--bad)" };

function LyDo({ x }: { x: XongTuoi }) {
  const noi = (t: number) => x.ly_do.filter((y) => Math.sign(y.tone) === t).map((y) => y.text).join("; ");
  const tot = noi(1), xau = x.tranh.length ? x.tranh.join("; ") : noi(-1);
  return (
    <>
      {tot && <span className="block">Thuận: {tot}.</span>}
      {xau && <span className="block">Vướng: {xau}.</span>}
      {!tot && !xau && <span className="block">Không hợp cũng không kỵ.</span>}
    </>
  );
}

function XongDatPhan({ birth, user, nay }: { birth: Birth; user: User | null; nay: string }) {
  const hoSo = useDsHoSo(user);
  const nha = useMemo(() => {
    const ds = hoSo.map((p) => ({ ten: p.label, birth: p.birth, relation: p.relation }));
    return ds.some((x) => cungNguoi(x.birth, birth)) ? ds : [{ ten: birth.name.trim() || "Hồ sơ đang mở", birth, relation: "" }, ...ds];
  }, [hoSo, birth]);
  // gia chủ: người đang mở; người ấy còn nhỏ thì bố mẹ, hoặc một người lớn khác đã lưu
  const lon = nha.filter((x) => tuoiTron(x.birth) >= 18);
  const san = lon.find((x) => cungNguoi(x.birth, birth)) ?? lon.find((x) => x.relation === "bo_me") ?? lon[0];
  const [chon, setChon] = useState<number | "nam" | null>(null);
  const [nam, setNam] = useState("");
  const [tra, setTra] = useState("");
  const [d, setD] = useState<XongDat | null>(null);
  const [loi, setLoi] = useState("");
  const chu = chon === "nam" ? undefined : chon === null ? san : lon[chon] ?? san;
  const nhapNam = !chu, soNam = Number(nam), namNay = Number(nay.slice(0, 4));
  const ma = JSON.stringify([chu?.birth ?? soNam, nha.map((x) => x.birth)]);
  useEffect(() => {
    if (!chu && !(soNam >= 1901 && soNam <= namNay)) { setD(null); setLoi(""); return; }
    let song = true;
    api.xongDat(chu ? chu.birth : soNam, nha.filter((x) => !chu || !cungNguoi(x.birth, chu.birth)).slice(0, 12).map((x) => ({ ...x.birth, name: x.ten })), nay)
      .then((r) => { if (song) { setD(r); setLoi(""); } }).catch((e) => { if (song) { setD(null); setLoi(e.message); } });
    return () => { song = false; };
  }, [ma, nay]);                    // ma gói trọn gia chủ và danh sách người nhà

  const o = d && tra.length === 4 ? d.bang.find((x) => x.nam === Number(tra)) : undefined;
  return (
    <section id="xong-dat" className="card p-4 sm:p-5 grid gap-4 scroll-mt-20" aria-labelledby="xong-dat-ten">
      <h3 id="xong-dat-ten" className="dau-the">Chọn người xông đất</h3>
      <div className="grid gap-2">
        <label className="grid gap-1"><span className="text-sm text-muted">Gia chủ là ai?</span>
          <select className="input" value={nhapNam ? "nam" : String(lon.indexOf(chu))} onChange={(e) => setChon(e.target.value === "nam" ? "nam" : Number(e.target.value))}>
            {lon.map((x, i) => <option key={i} value={i}>{x.ten}, sinh {x.birth.year}</option>)}
            <option value="nam">Người khác, nhập năm sinh</option>
          </select></label>
        {nhapNam && (
          <label className="grid gap-1"><span className="text-sm text-muted">Năm sinh âm lịch của gia chủ</span>
            <input className="input" type="number" inputMode="numeric" placeholder="1975" value={nam} onChange={(e) => setNam(e.target.value.slice(0, 4))} /></label>
        )}
        {nhapNam && nam.length === 4 && !(soNam >= 1901 && soNam <= namNay) && <p role="alert" className="text-sm text-bad">Nhập năm sinh từ 1901 tới {namNay}.</p>}
        {loi && <p role="alert" className="text-sm text-bad">{loi}</p>}
      </div>
      {d && (
        <>
          <p className="leading-relaxed border-l-2 border-gold pl-3">
            Tuổi {d.chu.ten}. {d.gio.length > 0 && <>Giờ đẹp để khách bước vào nhà sáng mùng 1: <b className="tabular-nums">{d.gio.join(" hoặc ")}</b>.</>}
          </p>
          <div className="grid gap-3">
            <h4 className="font-serif font-bold text-lg">Năm sinh nên mời</h4>
            {(["rat_hop", "hop", "duoc"] as const).filter((m) => d.goi_y[m].length).map((m) => (
              <div key={m} className="grid gap-1.5">
                <span className="text-sm font-semibold" style={{ color: MAU[m] }}>{d.muc[m]}</span>
                <div className="flex flex-wrap gap-1.5">
                  {d.goi_y[m].map((y) => (
                    <button key={y} type="button" className="btn-ghost tabular-nums" aria-pressed={tra === String(y)} onClick={() => setTra(tra === String(y) ? "" : String(y))}>
                      {y} <span className="font-normal text-xs">{d.bang.find((x) => x.nam === y)?.ten}</span>
                    </button>
                  ))}
                </div>
              </div>
            ))}
            <label className="grid gap-1"><span className="text-sm text-muted">Bấm một năm ở trên, hoặc nhập năm sinh của người bạn định nhờ</span>
              <input className="input" type="number" inputMode="numeric" placeholder="1988" value={tra} onChange={(e) => setTra(e.target.value.slice(0, 4))} /></label>
            <div aria-live="polite">
              {o ? (
                <div className="bg-surface-2 p-3.5 text-sm leading-relaxed">
                  <b style={{ color: MAU[o.muc] }}>{d.muc[o.muc]}</b>: {o.nam} {o.ten}, mệnh {o.menh}, {o.tuoi} tuổi mụ.
                  <LyDo x={o} />
                </div>
              ) : tra.length === 4 && <p className="text-sm text-muted">Chỉ tra được người sinh từ {d.bang[0].nam} tới {d.bang[d.bang.length - 1].nam}.</p>}
            </div>
          </div>
          {d.nha.length > 0 && (
            <div className="grid gap-2 border-t border-line pt-4">
              <h4 className="font-serif font-bold text-lg">Người bạn đã lưu trong máy</h4>
              <ul className="grid gap-2 text-sm leading-relaxed">
                {d.nha.map((x, i) => <li key={i}><b>{x.ho_ten}</b> ({x.nam} {x.ten}): <b style={{ color: MAU[x.muc] }}>{d.muc[x.muc].toLowerCase()}</b><span className="text-muted"><LyDo x={x} /></span></li>)}
              </ul>
            </div>
          )}
          <div className="grid gap-2 border-t border-line pt-4">
            <h4 className="font-serif font-bold text-lg">Nên tránh</h4>
            <ul className="grid gap-1 text-sm leading-relaxed">
              {d.tranh.map((x) => <li key={x.chi}><b>Tuổi {x.chi}</b>: {x.vi.join(", ")} <span className="text-muted tabular-nums">({x.nam.join(", ")})</span></li>)}
            </ul>
          </div>
          <ul className="grid gap-1.5 text-sm leading-relaxed list-disc pl-5 border-t border-line pt-4">
            <li>{d.chu.ban_than.length ? `Gia chủ ${d.chu.ban_than.join(", ")}, nên nhờ người khác, đừng tự xông.`
              : "Không nhờ được ai hợp thì gia chủ tự xông: ra ngoài trước giao thừa, qua giao thừa rồi bước vào nhà."}</li>
            <li>Chọn người vui tính, rộng rãi quan trọng hơn chọn tuổi. Người đang có tang thì đừng nhờ.</li>
            <li>Có ai tới trước thì cứ đón vui vẻ, coi như đã xông đất xong.</li>
            <li>Năm sinh tính theo âm lịch: sinh tháng 1, tháng 2 mà trước Tết năm ấy thì lùi một năm.</li>
          </ul>
        </>
      )}
    </section>
  );
}

// ---------------- Cả trang ----------------
export default function Tet({ birth, user, onMoNgay, onBatNhac, onBoiCanh }: {
  birth: Birth; user: User | null; onMoNgay: (d: string) => void; onBatNhac: () => void; onBoiCanh: (c: UserContext) => void;
}) {
  const nho = useNgayNho();
  const [luc, setLuc] = useState(() => new Date());
  const [p, setP] = useState<TetPlan | null>(null);
  const [loi, setLoi] = useState("");
  const [tin, setTin] = useState("");
  const [batNhac, setBatNhac] = useState(true);
  const nay = iso(luc), gio = luc.getHours();
  const { xong, doi } = useDaXong(birth, p?.tet.nam);
  useEffect(() => setBatNhac(dangNhac()), []);
  useEffect(() => {                 // app để mở qua đêm: quay lại thì tính theo ngày giờ mới
    const f = () => document.visibilityState === "visible" && setLuc(new Date());
    document.addEventListener("visibilitychange", f);
    return () => document.removeEventListener("visibilitychange", f);
  }, []);
  useEffect(() => {
    let song = true;
    setLoi("");
    api.tet(birth, nay, gio).then((r) => song && setP(r)).catch((e) => song && setLoi(e.message));
    return () => { song = false; };
  }, [birth, nay, gio]);

  if (loi && !p) return <div className="card p-4 text-sm text-bad" role="alert">{loi}</div>;
  if (!p) return <div className="card p-4 text-sm text-muted">Đang xếp lịch Tết…</div>;

  const { tet } = p, chuaGhi = p.viec.filter((x) => x.ghi && !xong(x.key) && !coTrongLich(nho, x));
  const ghi = async (ds: TetViec[]) => {
    setTin(""); setLoi("");
    try {
      const moi = [...dsNgayNho(), ...ds.map(thanhNgay)];
      await api.ngayNho(moi);                       // bộ tính kiểm tra số lượng trước khi ghi
      suaNgayNho(moi).catch((e) => console.warn("nhắc:", e));
      setTin(ds.length > 1 ? `Đã ghi ${ds.length} việc vào Lịch.` : `Đã ghi «${ds[0].ghi}» vào Lịch.`);
    } catch (e) { setLoi((e as Error).message); }
  };
  const xep = (doan: TetViec["doan"]) => p.viec.filter((x) => x.doan === doan).sort((a, b) => Number(xong(a.key)) - Number(xong(b.key)));
  const dau = p.viec.find((x) => !xong(x.key))?.key;                       // mở sẵn việc gần nhất để biết bấm vào thì có gì

  return (
    <div className="grid gap-4">
      <KeyFacts title={`Tết ${tet.ten} ${tet.nam}`} facts={[
        tet.con > 0 ? { label: "Còn", value: `${tet.con} ngày`, note: "tới mùng 1 Tết" } : { label: "Hôm nay", value: tet.con > -10 ? `Mùng ${1 - tet.con}` : `${1 - tet.con} tháng Giêng`, note: `năm ${tet.ten}` },
        { label: "Mùng 1", value: ngan(tet.mung_mot), note: `${tet.mung_mot_thu}. Năm ${tet.ten}, mệnh ${tet.menh}` },
        { label: "Giao thừa", value: ngan(tet.giao_thua.date), note: `${tet.giao_thua.thu}, ${tet.giao_thua.chap} tháng Chạp${tet.giao_thua.chap === 29 ? ". Năm nay không có 30 Tết" : ""}` },
        { label: "Nghỉ Tết", value: `${tet.nghi.so} ngày`, note: `${ngan(tet.nghi.tu)} tới ${ngan(tet.nghi.den)}, ${tet.nghi.chinh_thuc ? "theo lịch nhà nước" : "dự kiến"}` },
      ]} />
      <nav className="flex flex-wrap gap-2 lg:hidden" aria-label="Đi tới">
        {[["viec-tet", "Việc cần làm"], ["xong-dat", "Xông đất"], ["kieng", "Kiêng gì"]].map(([id, ten]) => (
          <button key={id} type="button" className="btn-ghost" onClick={() => document.getElementById(id)?.scrollIntoView({ behavior: "smooth", block: "start" })}>{ten}</button>
        ))}
      </nav>

      <div className="grid gap-4 items-start lg:grid-cols-[minmax(0,1.1fr)_minmax(0,1fr)]">
        <section id="viec-tet" className="card p-4 sm:p-5 grid gap-4 scroll-mt-20" aria-labelledby="viec-tet-ten">
          <div className="dau-the">
            <h3 id="viec-tet-ten">Việc cần làm</h3>
            {chuaGhi.length > 1 && <button type="button" className="btn-ghost" onClick={() => ghi(chuaGhi)}>Ghi cả vào Lịch</button>}
          </div>
          {tin && <p role="status" className="text-sm text-good">{tin} {batNhac ? "Thông báo sáng sẽ nhắc từ hôm trước." : ""}</p>}
          {tin && !batNhac && (
            <div className="flex flex-wrap items-center gap-3 border-l-2 border-gold pl-3 text-sm">
              <span className="flex-1 min-w-48">Máy này chưa bật thông báo nên sẽ không nhắc.</span>
              <button type="button" className="btn-ghost" onClick={onBatNhac}>Bật thông báo</button>
            </div>
          )}
          {loi && <p role="alert" className="text-sm text-bad">{loi}</p>}
          {p.ghi && <p className="text-sm text-muted leading-relaxed">{p.ghi}</p>}
          {p.thieu_viec && <HoiNhanh hoi="cong_viec" ctx={birth.context ?? {}} onBoiCanh={onBoiCanh} />}
          {DOAN.map(([k, ten]) => {
            const ds = xep(k);
            return ds.length > 0 && (
              <div key={k} className="grid gap-1">
                <h4 className="font-serif font-bold text-lg border-b border-line-strong pb-1">{ten}</h4>
                <ul className="grid divide-y divide-line">
                  {ds.map((x) => <Dong key={x.key} x={x} mo={x.key === dau} xong={xong(x.key)} daGhi={coTrongLich(nho, x)} onXong={() => doi(x.key)} onGhi={() => ghi([x])} onMoNgay={onMoNgay} />)}
                </ul>
              </div>
            );
          })}
        </section>

        <div className="grid gap-4">
          <XongDatPhan birth={birth} user={user} nay={nay} />
          <section id="kieng" className="card p-4 sm:p-5 grid gap-3 scroll-mt-20" aria-labelledby="kieng-ten">
            <h3 id="kieng-ten" className="dau-the">Kiêng gì đầu năm</h3>
            <ul className="grid gap-3 leading-relaxed">
              {p.kieng.map((x) => <li key={x.ten}><h4 className="font-semibold">{x.ten}</h4><p className="text-sm">{x.lam}</p></li>)}
            </ul>
          </section>
        </div>
      </div>

      <Sources method="Ngày giờ của việc thường lấy đúng điểm hợp việc ở mục Hôm nay và Chọn ngày. Lễ cúng theo ngày nhiều nhà quen dùng, app chỉ chọn giờ hoàng đạo không xung tuổi bạn."
        items={["Tuổi xông đất so địa chi, thiên can và mệnh nạp âm, tuổi gia chủ tính nặng gấp đôi năm mới. Đã đối chiếu với bảng của xemlicham.com ở chín tuổi gia chủ, danh sách trùng nhau.",
          "Hướng xuất hành là hướng Hỷ thần theo can ngày. App không ghi hướng Tài thần vì các bảng đang lưu hành không thống nhất.",
          "Tục cúng ông Táo, tảo mộ, giao thừa, hóa vàng, rằm tháng Giêng: đối chiếu VnExpress, VOH, Tiền Phong, PLO, Báo Đầu tư. Lệ mỗi vùng một khác, nhà bạn quen làm ngày nào thì cứ theo ngày ấy.",
          "Lịch nghỉ là lịch của cơ quan nhà nước, công ty tư nhân có thể nghỉ lệch."]} />
    </div>
  );
}
