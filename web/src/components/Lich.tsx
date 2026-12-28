"use client";
/** Hôm nay › Lịch: lịch âm có vận riêng từng ngày, và sổ ngày cần nhớ của cả nhà (giỗ, sinh nhật, việc hẹn). */
import { useEffect, useRef, useState } from "react";
import { api, Birth, LichNgay, SapToi, TodayReport, User } from "@/lib/api";
import { BAN_TINH } from "@/lib/engine";
import { docMa, dsNgayNho, gopHoSo, gopNgayNho, maSaoLuu, NgayNho, useNgayNho } from "@/lib/nha";
import { dangNhac, suaNgayNho } from "@/lib/nhac";
import { fmt, iso, lienGio, noiHomDo, thu, thuNgan } from "@/lib/ngay";
import { useDsHoSo } from "./HoSo";
import NgayNhoForm, { ngayTrong } from "./NgayNhoForm";
import { Sources } from "./Section";

const TOT = 58, THAP = 45;          // cùng mốc màu với mục Hôm nay
const mau = (s: number | null) => (s === null ? "transparent" : s >= TOT ? "var(--good)" : s < THAP ? "var(--bad)" : "transparent");
const THANG_AM = (m: number) => (m === 1 ? "tháng Giêng" : m === 12 ? "tháng Chạp" : `tháng ${m}`);
const chuNhat = (d: string) => new Date(`${d}T12:00:00`).getDay() === 0;
const tenThang = (d: LichNgay) => `${THANG_AM(d.am_thang)}${d.nhuan ? " nhuận" : ""}`;
/** «tháng 11 và tháng Chạp năm Bính Ngọ»; vắt qua Tết thì mỗi tháng kèm năm của nó. */
const thangAm = (a: LichNgay, b: LichNgay) => a.nam_am !== b.nam_am ? `${tenThang(a)} năm ${a.nam_am} và ${tenThang(b)} năm ${b.nam_am}`
  : `${tenThang(a)}${tenThang(a) === tenThang(b) ? "" : ` và ${tenThang(b)}`} năm ${a.nam_am}`;
const ngayChung = (d: LichNgay) => d.le ?? (d.am === 1 || d.am === 15 ? `${d.am === 1 ? "Mùng 1" : "Rằm"} ${tenThang(d)}` : "");
/** Ngày tự ghi, bỏ việc chỉ lặp lại tên chung: «Rằm» tự ghi và «Rằm tháng Chạp» là một. */
const tuGhi = (d: LichNgay) => d.nho.filter((x) => !(x.loai === "viec" && ngayChung(d).toLowerCase().includes(x.ten.toLowerCase())));
/** Tên những gì đáng nhớ của một ngày; ngày thường trả rỗng. */
const dangNho = (d: LichNgay) => [...tuGhi(d).map((x) => x.ten), ...(ngayChung(d) ? [ngayChung(d)] : [])];

function O({ d, dau, nay, chon, onPick }: { d: LichNgay; dau: boolean; nay: string; chon: boolean; onPick: () => void }) {
  return (
    <button type="button" onClick={onPick} aria-pressed={chon}
      aria-label={`${thu(d.date)} ${fmt(d.date)}, ${d.am}/${d.am_thang} âm${d.score === null ? "" : `, vận riêng ${d.score}`}${dangNho(d).length ? `, ${dangNho(d).join(", ")}` : ""}`}
      className="relative grid content-start justify-items-center gap-0.5 pt-1.5 pb-2 min-h-[3.4rem] border"
      style={{ borderColor: chon ? "var(--accent)" : "var(--line)", background: chon ? "var(--gold-soft)" : undefined }}>
      <span className={`text-base leading-tight tabular-nums ${d.date === nay ? "font-bold underline underline-offset-4 decoration-2" : "font-semibold"} ${d.le || chuNhat(d.date) ? "text-accent" : ""}`}>{Number(d.date.slice(8))}</span>
      <span className="text-[11px] leading-tight text-muted tabular-nums">{dau || d.am === 1 ? `${d.am}/${d.am_thang}` : d.am}</span>
      {d.nho.length > 0 && <span className="absolute top-1 right-1 h-2 w-2 rounded-full" style={{ background: "var(--gold)" }} />}
      <span className="absolute inset-x-0 bottom-0 h-[3px]" style={{ background: mau(d.score) }} />
    </button>
  );
}

function NgayChon({ d, birth, nay, onMoNgay, onGhi }: { d: LichNgay; birth: Birth; nay: string; onMoNgay: (d: string) => void; onGhi: () => void }) {
  const [r, setR] = useState<TodayReport | null>(null);
  const nho = useNgayNho();
  const homNay = d.date === nay, coVan = d.score !== null;
  useEffect(() => {
    let song = true;
    setR(null);
    if (coVan) api.today(birth, d.date, homNay ? new Date().getHours() : undefined, nho).then((x) => song && setR(noiHomDo(x, homNay))).catch(() => {});
    return () => { song = false; };
  }, [birth, d.date, homNay, coVan, nho]);
  return (
    <div className="grid gap-2 border-t border-line pt-4" aria-live="polite">
      <div className="flex flex-wrap items-baseline justify-between gap-x-3">
        <h4 className="font-serif text-lg font-bold">{thu(d.date)}, {fmt(d.date)}</h4>
        {coVan && <span className="text-sm">Vận riêng <b className="tabular-nums" style={{ color: d.score! >= TOT ? "var(--good)" : d.score! < THAP ? "var(--bad)" : undefined }}>{d.score}</b>/100</span>}
      </div>
      <p className="text-sm text-muted">Âm lịch {d.am}/{d.am_thang}{d.nhuan ? " nhuận" : ""} năm {d.nam_am}, ngày {d.can_chi}.{" "}
        {[d.hoang_dao ? "Hoàng đạo" : "Hắc đạo", `trực ${d.truc}`, d.kieng, d.xung && "xung tuổi bạn"].filter(Boolean).join(", ")}.</p>
      {(d.le || tuGhi(d).length > 0) && (
        <ul className="grid gap-1">
          {tuGhi(d).map((x) => <li key={x.id}><b>{lienGio(x.ten)}</b>{x.phu && `, ${x.phu}`}{x.ghi_chu && <span className="block text-sm text-muted">{x.ghi_chu}</span>}</li>)}
          {d.le && <li className="text-accent font-semibold">{d.le}</li>}
        </ul>
      )}
      {coVan && <p className="min-h-[3rem] leading-relaxed">{r?.chot ?? <span className="text-muted">Đang xem ngày…</span>}</p>}
      <div className="flex flex-wrap gap-2">
        {coVan && <button type="button" className="btn" onClick={() => onMoNgay(d.date)}>Xem kỹ {homNay ? "hôm nay" : "ngày này"}</button>}
        <button type="button" className="btn-ghost" onClick={onGhi}>Ghi việc vào ngày này</button>
      </div>
    </div>
  );
}

function SaoLuu({ bao }: { bao: (s: string) => void }) {
  const [ma, setMa] = useState("");
  const [hien, setHien] = useState("");
  const [loi, setLoi] = useState("");
  return (
    <details className="text-sm border-t border-line pt-3">
      <summary className="cursor-pointer text-muted">Sao lưu hoặc chuyển sang máy khác</summary>
      <div className="grid gap-3 pt-3">
        <p className="text-muted">Hồ sơ và ngày cần nhớ chỉ nằm trên máy này. Xóa ForTun khỏi Màn hình chính là mất. Nếu chỉ mở bằng Safari, iPhone có thể tự xóa khi bạn hơn một tuần không vào. Bạn chép mã sao lưu rồi cất vào Ghi chú hoặc gửi cho chính mình. Mã có ngày sinh của cả nhà nên đừng gửi cho người lạ.</p>
        <button type="button" className="btn-ghost justify-self-start" onClick={async () => {
          const x = maSaoLuu();
          try { await navigator.clipboard.writeText(x); bao("Đã chép mã sao lưu. Bạn dán vào Ghi chú để cất."); setHien(""); } catch { setHien(x); }
        }}>Chép mã sao lưu</button>
        {hien && <textarea className="input font-mono text-xs" rows={4} readOnly value={hien} aria-label="Mã sao lưu" onFocus={(e) => e.target.select()} />}
        <label className="grid gap-1"><span className="text-muted">Dán mã để lấy lại dữ liệu</span>
          <textarea className="input font-mono text-xs" rows={3} value={ma} placeholder="FORTUN1.…" onChange={(e) => { setMa(e.target.value); setLoi(""); }} /></label>
        {loi && <p role="alert" className="text-bad">{loi}</p>}
        <button type="button" className="btn-ghost justify-self-start" disabled={!ma.trim()} onClick={async () => {
          try {
            const x = docMa(ma), cu = dsNgayNho(), moi = gopNgayNho(cu, x.ngay_nho);
            await api.ngayNho(moi);                       // bộ tính kiểm tra từng ngày trước khi ghi
            const n = gopHoSo(x.ho_so);
            suaNgayNho(moi).catch((e) => console.warn("nhắc:", e));
            setMa(""); bao(`Đã lấy lại ${n} hồ sơ và ${moi.length - cu.length} ngày cần nhớ.`);
          } catch (e) { setLoi((e as Error).message); }
        }}>Lấy lại dữ liệu</button>
      </div>
    </details>
  );
}

const GON = 6;                    // danh sách dài thì chỉ hiện mấy ngày gần nhất

export default function Lich({ birth, user, onMoNgay, onBatNhac }: { birth: Birth; user: User | null; onMoNgay: (d: string) => void; onBatNhac: () => void }) {
  const nho = useNgayNho(), hoSo = useDsHoSo(user);
  const [nay] = useState(() => iso(new Date()));
  const [thang, setThang] = useState(() => nay.slice(0, 7));
  const [chon, setChon] = useState(nay);
  const [ngay, setNgay] = useState<LichNgay[] | null>(null);
  const [sap, setSap] = useState<SapToi[] | null>(null);
  const [sua, setSua] = useState<{ x: NgayNho; moi: boolean } | null>(null);
  const [loi, setLoi] = useState("");
  const [tin, setTin] = useState("");
  const [batNhac, setBatNhac] = useState(true);
  const [moHet, setMoHet] = useState(false);
  const kho = useRef(new Map<string, LichNgay[]>());
  useEffect(() => setBatNhac(dangNhac()), []);

  const [nam, th] = thang.split("-").map(Number);
  useEffect(() => {
    let song = true;
    const k = thang + JSON.stringify(nho) + JSON.stringify(birth), co = kho.current.get(k);
    setLoi("");
    if (co) { setNgay(co); return; }
    api.lich(birth, nam, th, nho).then((r) => { kho.current.set(k, r.ngay); if (song) setNgay(r.ngay); }).catch((e) => song && setLoi(e.message));
    return () => { song = false; };
  }, [birth, thang, nam, th, nho]);
  useEffect(() => {
    let song = true;
    api.ngayNho(nho).then((r) => song && setSap(r.sap_toi)).catch((e) => song && setLoi(e.message));
    return () => { song = false; };
  }, [nho]);

  const doi = (n: number) => {
    const d = new Date(nam, th - 1 + n, 1), x = iso(d).slice(0, 7);
    if (d.getFullYear() < 1901 || d.getFullYear() > 2098) return;
    setThang(x); setChon(x === nay.slice(0, 7) ? nay : `${x}-01`);
  };
  const luu = (ds: NgayNho[], cau: string) => {
    try { suaNgayNho(ds).catch((e) => console.warn("nhắc:", e)); setTin(cau); setSua(null); setLoi(""); } catch (e) { setLoi((e as Error).message); }
  };
  const them = (x: NgayNho) => { setTin(""); setSua({ x, moi: true }); };
  const ghiVao = (d: string) => { const [y, m, n] = d.split("-").map(Number); them(ngayTrong("viec", { ngay: n, thang: m, nam: y })); };

  const cu = ngay && ngay[0].date.slice(0, 7) !== thang;             // đang chờ tháng mới, còn hiện tháng cũ
  const o = ngay?.find((d) => d.date === chon);
  const lech = ngay ? (new Date(`${ngay[0].date}T12:00:00`).getDay() + 6) % 7 : 0;
  const dang = (ngay ?? []).filter((d, i, a) => dangNho(d).length && !(d.le && !d.nho.length && a[i - 1]?.le === d.le));
  const amDau = ngay?.[0], amCuoi = ngay?.[ngay.length - 1];
  const sinhNhatThieu = hoSo.filter((p) => !nho.some((x) => x.loai === "sinh_nhat" && x.lich === p.birth.calendar && x.ngay === p.birth.day && x.thang === p.birth.month));
  const tenGoi = (s: string) => { const t = s.trim().split(/\s+/); return (t.length > 2 ? t[t.length - 1] : s).slice(0, 30); };
  const daQua = (sap ?? []).filter((x) => x.con === null).map((x) => x.id);          // việc làm một lần, ngày đã trôi qua
  const coRam = nho.some((x) => x.lap === "thang" && x.lich === "am" && x.ngay === 15);

  const gui = async () => {
    const text = ["Những ngày sắp tới của nhà mình", ...(sap ?? []).filter((x) => x.date).map((x) => `• ${x.ten}${x.phu ? ` (${x.phu})` : ""}: ${x.thu} ${fmt(x.date!)}, tức ${x.am} âm năm ${x.nam_am}`)].join("\n");
    try {
      if (navigator.share) return await navigator.share({ text });
    } catch (e) { if ((e as Error).name === "AbortError") return; }
    try { await navigator.clipboard.writeText(text); setTin("Đã chép danh sách. Bạn dán vào Zalo hoặc Messenger để gửi."); } catch { setTin("Trình duyệt không cho chép. Bạn mở ForTun bằng Safari hoặc Chrome rồi thử lại."); }
  };

  return (
    <div className="grid gap-4">
      <section className="card p-4 sm:p-5 grid gap-4" aria-label="Lịch tháng">
        <div className="dau-the">
            <h3 className="whitespace-nowrap">Tháng {th}/{nam}</h3>
            <div className="flex gap-1.5">
              <button type="button" className="btn-ghost" aria-label="Tháng trước" onClick={() => doi(-1)}>‹</button>
              {thang !== nay.slice(0, 7) && <button type="button" className="btn-ghost whitespace-nowrap" onClick={() => { setThang(nay.slice(0, 7)); setChon(nay); }}>Tháng này</button>}
              <button type="button" className="btn-ghost" aria-label="Tháng sau" onClick={() => doi(1)}>›</button>
            </div>
        </div>
        <p className="text-sm text-muted">{amDau && amCuoi && !cu ? `Âm lịch: ${thangAm(amDau, amCuoi)}` : "Đang tính…"}</p>
        {loi && <p role="alert" className="text-sm text-bad">{loi}</p>}
        {ngay && (
          <div className={`grid grid-cols-7 gap-1 text-center ${cu ? "opacity-50" : ""}`}>
            {["T2", "T3", "T4", "T5", "T6", "T7", "CN"].map((t) => <span key={t} className="text-[11px] text-muted">{t}</span>)}
            {Array.from({ length: lech }, (_, i) => <span key={`x${i}`} />)}
            {ngay.map((d, i) => <O key={d.date} d={d} dau={i === 0} nay={nay} chon={d.date === chon} onPick={() => setChon(d.date)} />)}
          </div>
        )}
        <p className="flex flex-wrap gap-x-4 gap-y-1 text-xs text-muted">
          <span><span className="inline-block w-4 h-[3px] align-middle mr-1.5" style={{ background: "var(--good)" }} />vận riêng tốt</span>
          <span><span className="inline-block w-4 h-[3px] align-middle mr-1.5" style={{ background: "var(--bad)" }} />vận riêng thấp</span>
          <span><span className="inline-block w-2 h-2 rounded-full align-middle mr-1.5" style={{ background: "var(--gold)" }} />ngày cần nhớ</span>
        </p>
        {o && !cu && <NgayChon d={o} birth={birth} nay={nay} onMoNgay={onMoNgay} onGhi={() => ghiVao(o.date)} />}
        {dang.length > 0 && !cu && (
          <div className="grid gap-1 border-t border-line pt-4">
            <h4 className="font-serif font-bold text-lg">Đáng nhớ trong tháng</h4>
            {dang.map((d) => (
              <button key={d.date} type="button" className="flex gap-3 text-left text-sm py-1" onClick={() => setChon(d.date)}>
                <span className="w-[4.6rem] shrink-0 tabular-nums text-muted">{thuNgan(d.date)} {d.date.slice(8)}/{d.date.slice(5, 7)}</span>
                <span className={tuGhi(d).length ? "font-semibold" : ""}>{lienGio(dangNho(d).join(", "))}</span>
              </button>
            ))}
          </div>
        )}
      </section>

      <section className="card p-4 sm:p-5 grid gap-4" aria-labelledby="ngay-nho">
        <div className="dau-the">
          <h3 id="ngay-nho">Ngày cần nhớ</h3>
          {!sua && <div className="flex gap-1.5">
            {!!sap?.some((x) => x.date) && <button type="button" className="btn-ghost" onClick={gui}>Gửi người nhà</button>}
            <button type="button" className="btn" onClick={() => them(ngayTrong())}>Thêm ngày</button>
          </div>}
        </div>
        {tin && <p role="status" className="text-sm text-good">{tin}</p>}
        {sua && (
          <NgayNhoForm key={sua.x.id} dau={sua.x} moi={sua.moi} onHuy={() => setSua(null)}
            onLuu={(x) => luu(sua.moi ? [...dsNgayNho().filter((y) => y.id !== x.id), x] : dsNgayNho().map((y) => (y.id === x.id ? x : y)), "Đã lưu.")}
            onXoa={() => { if (confirm("Xóa ngày này?")) luu(dsNgayNho().filter((y) => y.id !== sua.x.id), "Đã xóa."); }} />
        )}
        {!nho.length && !sua && <p className="text-sm text-muted leading-relaxed">Ghi ngày giỗ, sinh nhật, việc hẹn một lần. ForTun tự đổi từ ngày âm sang ngày dương mỗi năm và nhắc trong thông báo buổi sáng.</p>}
        {sap && sap.length > 0 && (
          <ul className="grid divide-y divide-line">
            {(moHet || sap.length <= GON + 2 ? sap : sap.slice(0, GON)).map((x) => (
              <li key={x.id} className={`flex items-start gap-3 py-3 first:pt-0 ${x.date ? "" : "opacity-60"}`}>
                <div className="w-14 shrink-0 text-center">
                  {x.con === null ? <span className="text-sm">đã qua</span> : x.con < 2 ? <b className="text-accent">{x.con ? "Mai" : "Hôm nay"}</b>
                    : <><b className="block font-serif text-xl leading-none tabular-nums">{x.con}</b><span className="text-xs text-muted">ngày nữa</span></>}
                </div>
                <div className="grid gap-0.5 min-w-0 flex-1">
                  <div><b>{lienGio(x.ten)}</b>{x.phu && <span className="text-muted">, {x.phu}</span>}</div>
                  {x.date && <div className="text-sm text-muted">{x.thu}, {fmt(x.date)}<span className="block">{x.am} âm, năm {x.nam_am}</span></div>}
                  {x.ghi_chu && <div className="text-sm">{x.ghi_chu}</div>}
                </div>
                <button type="button" className="btn-ghost" aria-label={`Sửa ${x.ten}`} onClick={() => { const y = nho.find((i) => i.id === x.id); setTin(""); if (y) setSua({ x: y, moi: false }); }}>Sửa</button>
              </li>
            ))}
          </ul>
        )}
        {sap && sap.length > GON + 2 && (
          <button type="button" className="btn-ghost justify-self-start" aria-expanded={moHet} onClick={() => setMoHet(!moHet)}>{moHet ? "Thu gọn" : `Xem cả ${sap.length} ngày`}</button>
        )}
        {!sua && daQua.length > 0 && (
          <button type="button" className="btn-ghost justify-self-start" onClick={() => { if (confirm(`Xóa ${daQua.length} việc đã qua khỏi Lịch?`)) luu(dsNgayNho().filter((y) => !daQua.includes(y.id)), `Đã xóa ${daQua.length} việc đã qua.`); }}>Xóa {daQua.length} việc đã qua</button>
        )}
        {!sua && (sinhNhatThieu.length > 0 || !coRam) && (
          <div className="grid gap-1.5 text-sm">
            <span className="text-muted">Thêm nhanh</span>
            <div className="flex flex-wrap gap-1.5">
              {sinhNhatThieu.slice(0, 8).map((p) => (
                <button key={p.id} type="button" className="btn-ghost" onClick={() => luu([...dsNgayNho(), { ...ngayTrong("sinh_nhat", { ngay: p.birth.day, thang: p.birth.month, nam: p.birth.year }),
                  ten: tenGoi(p.label), lich: p.birth.calendar, nhuan: p.birth.calendar === "am" && p.birth.lunar_leap }], `Đã thêm sinh nhật ${tenGoi(p.label)}.`)}>+ Sinh nhật {tenGoi(p.label)}</button>
              ))}
              {!coRam && <button type="button" className="btn-ghost" onClick={() => luu([...dsNgayNho(), ...([[1, "Mùng 1"], [15, "Rằm"]] as const).map(([n, ten]) => ({ ...ngayTrong("viec"), ten, lich: "am" as const, ngay: n, thang: 1, lap: "thang" as const, nhac: [1] }))],
                "Đã thêm mùng 1 và rằm, nhắc trước một ngày.")}>+ Mùng 1 và rằm</button>}
            </div>
          </div>
        )}
        {nho.some((x) => x.nhac.length) && !batNhac && (
          <div className="flex flex-wrap items-center gap-3 border-l-2 border-gold pl-3 text-sm">
            <span className="flex-1 min-w-48">Máy này chưa bật thông báo nên sẽ không nhắc những ngày trên.</span>
            <button type="button" className="btn-ghost" onClick={onBatNhac}>Bật thông báo</button>
          </div>
        )}
        {BAN_TINH && <SaoLuu bao={setTin} />}
      </section>

      <Sources method="Ngày âm tính theo giờ Việt Nam. Điểm từng ngày là vận riêng theo lá số đang mở, cùng con số với mục Hôm nay. Giỗ hằng năm tính ở tháng chính; mất ngày 30 mà năm ấy tháng chỉ có 29 ngày thì tính ngày 29."
        items={["Người mất trong tháng nhuận, giỗ đầu, giỗ hết: theo tư vấn của báo Giác Ngộ. Giỗ đầu và giỗ hết có nơi giữ đúng ngày tháng, có nơi đếm đủ 12 và 24 tháng.",
          "Lệ mỗi nhà, mỗi vùng một khác. Nếu nhà bạn làm giỗ trước một ngày thì cứ ghi theo ngày nhà bạn làm."]} />
    </div>
  );
}
