"use client";

import { useEffect, useRef, useState } from "react";
import { Chips, CON_CAI, CONG_VIEC, HON_NHAN } from "./BirthForm";
import ScoreDial, { ScoreNote } from "./ScoreDial";
import Reminder, { IN_APP_BROWSER } from "./Reminder";
import { KeyFacts, Sources } from "./Section";
import { BAN_TINH } from "@/lib/engine";
import { caiDat } from "@/lib/nhac";
import { api, Birth, SapToi, TetGon, TodayReport, UserContext, Viec } from "@/lib/api";
import { useNgayNho } from "@/lib/nha";
import { fmt, iso, lienGio, noiHomDo } from "@/lib/ngay";
import { RichText } from "./Narrative";

const tone = (s: number) => (s >= 58 ? "var(--good)" : s >= 45 ? "var(--gold)" : "var(--bad)");
const vien = (t: number) => (t > 0 ? "var(--good)" : t < 0 ? "var(--bad)" : "var(--line)");
const hoaDau = (t: string) => t.charAt(0).toUpperCase() + t.slice(1);
const thuongDau = (t: string) => t.charAt(0).toLowerCase() + t.slice(1);

const HOI: Record<NonNullable<TodayReport["hoi"]>, { cau: string; chon: [string, string][] }> = {
  cong_viec: { cau: "Bạn đang làm gì?", chon: CONG_VIEC },
  hon_nhan: { cau: "Chuyện tình cảm của bạn hiện thế nào?", chon: HON_NHAN },
  con_cai: { cau: "Bạn đã có con chưa?", chon: CON_CAI },
};

/** Hỏi từng điều một, để việc gợi ý đúng với cuộc sống của người xem. */
export function HoiNhanh({ hoi, ctx, onBoiCanh }: { hoi: NonNullable<TodayReport["hoi"]>; ctx: UserContext; onBoiCanh: (c: UserContext) => void }) {
  const [an, setAn] = useState(false);
  if (an) return null;
  return (
    <div className="grid gap-2 bg-surface-2 p-3.5 text-sm">
      <div className="flex items-baseline justify-between gap-3">
        <h4 className="font-semibold">{HOI[hoi].cau}</h4>
        <button type="button" className="text-xs text-muted underline underline-offset-2 shrink-0" onClick={() => setAn(true)}>Để sau</button>
      </div>
      <Chips options={HOI[hoi].chon} value={null} onChange={(v) => v && onBoiCanh({ ...ctx, [hoi]: v })} />
      <p className="text-xs text-muted">Bấm một ô để app gợi ý đúng việc của bạn hơn. {BAN_TINH ? "Câu trả lời chỉ lưu trên máy bạn." : "Câu trả lời lưu cùng hồ sơ."}</p>
    </div>
  );
}

function ViecNen({ x, onDay }: { x: Viec; onDay: (d: string) => void }) {
  return (
    <li className="grid gap-1 border-l-2 border-good pl-4">
      <div className="flex flex-wrap items-baseline justify-between gap-x-4">
        <h5 className="font-serif font-bold text-lg leading-snug">{x.ten}</h5>
        {x.gio && <span className="font-semibold tabular-nums whitespace-nowrap">{x.gio.khung}{x.gio.qua && <span className="font-normal text-sm text-muted"> · đã qua</span>}</span>}
      </div>
      <p className="leading-relaxed">{x.lam}.</p>
      {x.ghi ? <p className="text-sm font-semibold text-good">Bạn đã ghi việc này trong Lịch.</p>
        : x.hen ? <p className="text-sm font-semibold text-good">Nếu bạn đang chờ ngày tốt cho việc này thì đây là ngày ấy.</p>
        : x.hon ? (
          <p className="text-sm">
            Không gấp thì để{" "}
            <button type="button" className="font-semibold tabular-nums underline underline-offset-4 decoration-gold" onClick={() => onDay(x.hon!.date)}>
              {x.hon.ngan}{x.hon.khung ? `, ${x.hon.khung}` : ""}
            </button>{" "}còn hợp hơn ({x.hon.diem} điểm).
          </p>
        ) : <p className="text-sm font-semibold text-good">Sáu ngày tới không ngày nào hợp hơn hẳn.</p>}
      {x.gio?.kem && <p className="text-sm text-muted">Giờ này hơi yếu nhưng là lúc duy nhất tiện làm, nên làm gọn.</p>}
      <p className="text-xs text-muted">Vì: {thuongDau(x.vi)}. Điểm hợp việc <span className="tabular-nums">{x.diem}</span>.</p>
    </li>
  );
}

function ViecCho({ x, onDay }: { x: Viec; onDay: (d: string) => void }) {
  return (
    <li className="grid gap-1 border-l-2 border-bad pl-4">
      <div className="flex flex-wrap items-baseline justify-between gap-x-4">
        <h5 className="font-serif font-bold text-lg leading-snug">{x.ten}</h5>
        {x.ngay && (
          <button type="button" className="font-semibold tabular-nums whitespace-nowrap underline underline-offset-4 decoration-gold" onClick={() => onDay(x.ngay!.date)}>
            Chờ tới {x.ngay.ngan}{x.ngay.khung ? `, ${x.ngay.khung}` : ""}
          </button>
        )}
      </div>
      <p className="leading-relaxed">{x.ngay ? "Nếu phải làm ngay" : "Sắp tới chưa có ngày hợp hơn hẳn, nên nếu phải làm"}: {x.lam}.</p>
      <p className="text-xs text-muted">Vì: {thuongDau(x.vi)}. Điểm hợp việc <span className="tabular-nums">{x.diem}</span>{x.ngay ? <>, ngày {fmt(x.ngay.date).slice(0, 5)} là <span className="tabular-nums">{x.ngay.diem}</span></> : ""}.</p>
    </li>
  );
}

type InstallEvent = Event & { prompt: () => Promise<void> };

function InstallHint() {
  const [evt, setEvt] = useState<InstallEvent | null>(null);
  const [ios, setIos] = useState(false);
  const [inApp, setInApp] = useState(false);
  const [installed, setInstalled] = useState(false);
  useEffect(() => {
    const standalone = window.matchMedia("(display-mode: standalone)").matches;
    setInstalled(standalone);
    setInApp(IN_APP_BROWSER.test(navigator.userAgent));
    setIos(/iphone|ipad|ipod/i.test(navigator.userAgent) && !standalone);
    const h = (e: Event) => { e.preventDefault(); setEvt(e as InstallEvent); };
    window.addEventListener("beforeinstallprompt", h);
    return () => window.removeEventListener("beforeinstallprompt", h);
  }, []);
  if (installed) return null;
  if (inApp) {
    return <p className="text-xs text-muted">Đang mở trong Facebook/Zalo: bấm <b>⋯</b> → «Mở bằng trình duyệt» để cài ForTun lên màn hình chính và nhận nhắc mỗi sáng.</p>;
  }
  if (evt) {
    return <button type="button" className="btn-ghost" onClick={() => evt.prompt()}>Cài lên màn hình chính để xem mỗi ngày</button>;
  }
  if (ios) {
    return <p className="text-xs text-muted">Mẹo: trên iPhone, bấm nút Chia sẻ → “Thêm vào MH chính” để mở “Hôm nay của bạn” như một app.</p>;
  }
  return <p className="text-xs text-muted">Mẹo: dùng menu trình duyệt → “Cài đặt ứng dụng / Thêm vào màn hình chính” để xem mỗi ngày.</p>;
}

/** Lối vào mục Tết, chỉ hiện trong mùa. Đếm lại theo ngày trên máy vì app có thể mở qua đêm. */
function SapTet({ tet, nay, onTet }: { tet: TetGon; nay: string; onTet: () => void }) {
  const con = Math.round((Date.parse(`${tet.mung_mot}T00:00:00Z`) - Date.parse(`${nay}T00:00:00Z`)) / 86400000);
  return (
    <section className="card p-4 flex items-center justify-between gap-3" aria-label="Sắp Tết">
      <div>
        <b>{con > 1 ? `Còn ${con} ngày tới Tết ${tet.ten}` : con === 1 ? `Mai là mùng 1 Tết ${tet.ten}` : con > -3 ? `Mùng ${1 - con} Tết ${tet.ten}` : `Ra Giêng năm ${tet.ten}`}</b>
        <span className="block text-sm text-muted">Việc cần làm có ngày giờ, tuổi xông đất, điều kiêng đầu năm</span>
      </div>
      <button type="button" className="btn-ghost shrink-0" onClick={onTet}>Xem lịch Tết</button>
    </section>
  );
}

/** Ngày giỗ, sinh nhật, việc hẹn đã tới lúc cần nhắc, cùng mốc với thông báo buổi sáng. */
function CanNho({ onLich }: { onLich?: () => void }) {
  const nho = useNgayNho();
  const [sap, setSap] = useState<SapToi[]>([]);
  useEffect(() => {
    let song = true;
    if (nho.length) api.ngayNho(nho).then((r) => song && setSap(r.sap_toi)).catch(() => {}); else setSap([]);
    return () => { song = false; };
  }, [nho]);
  const ds = sap.filter((x) => x.con !== null && x.con <= Math.max(0, ...(nho.find((n) => n.id === x.id)?.nhac ?? []))).slice(0, 4);
  if (!ds.length) return null;
  return (
    <section className="card p-4 flex flex-wrap items-center justify-between gap-3 border-gold" aria-label="Ngày cần nhớ">
      <ul className="grid gap-1">
        {ds.map((x) => <li key={x.id}><b>{x.con === 0 ? "Hôm nay" : x.con === 1 ? "Mai" : `Còn ${x.con} ngày`}: {lienGio(x.ten)}</b>{x.phu && `, ${x.phu}`}
          <span className="text-sm text-muted"> · {x.thu} {fmt(x.date!)}, {x.am} âm</span></li>)}
      </ul>
      {onLich && <button type="button" className="btn-ghost" onClick={onLich}>Mở lịch</button>}
    </section>
  );
}

export default function Today({
  birth,
  mo,
  onLich,
  tet,
  onTet,
  onHighlight,
  onMonth,
  onBoiCanh,
}: {
  birth: Birth;
  mo?: string | null;            // ngày được chọn từ Lịch
  onLich?: () => void;
  tet?: TetGon;                  // còn bao lâu tới Tết; ngoài mùa thì không nhắc
  onTet?: () => void;
  onMonth?: (year: number, label: string) => void;
  onHighlight?: (h: { positions: number[]; stars: string[] }) => void;
  onBoiCanh?: (c: UserContext) => void;
}) {
  const [day, setDay] = useState(() => mo ?? iso(new Date()));
  const [gio, setGio] = useState(() => new Date().getHours());
  const nayRef = useRef(iso(new Date()));
  const [r, setR] = useState<TodayReport | null>(null);
  const [err, setErr] = useState("");
  const [chuaNhac, setChuaNhac] = useState(false);
  const nho = useNgayNho();
  useEffect(() => setChuaNhac(BAN_TINH && !caiDat()), []);

  // App để mở trên điện thoại qua đêm: mở lại thì sang đúng ngày và giờ hiện tại
  useEffect(() => {
    const mo = () => {
      if (document.visibilityState !== "visible") return;
      const cu = nayRef.current;
      nayRef.current = iso(new Date());
      setGio(new Date().getHours());
      setDay((d) => (d === cu ? nayRef.current : d));
    };
    document.addEventListener("visibilitychange", mo);
    return () => document.removeEventListener("visibilitychange", mo);
  }, []);

  useEffect(() => {
    let alive = true;
    setErr("");
    const dungHomNay = day === iso(new Date());
    api.today(birth, day, dungHomNay ? gio : undefined, nho).then((x) => alive && setR(noiHomDo(x, dungHomNay))).catch((e) => alive && setErr(e.message));
    return () => { alive = false; };
  }, [birth, day, gio, nho]);

  const shift = (n: number) => {
    const d = new Date(day + "T12:00:00");
    d.setDate(d.getDate() + n);
    setDay(iso(d));
  };
  const isToday = day === iso(new Date());

  if (err) return <div className="card p-4 text-sm text-bad">{err}</div>;
  if (!r) return <div className="card p-4 text-sm text-muted">Đang xem ngày…</div>;

  const { viec } = r;
  const hetNgay = r.gio.length > 0 && r.gio.every((g) => g.qua);
  const conLai = hetNgay ? r.gio : r.gio.filter((g) => !g.qua);
  const thuan = conLai.filter((g) => g.tone > 0);
  const gioTot = thuan.length ? thuan : conLai.filter((g) => g.tone === 0 && g.hoang_dao);
  // không còn khung nào nổi thì ô «giờ» lấy đúng khung mà câu đầu và việc nên làm đang nêu, để hai chỗ không nói khác nhau
  const gioViec = hetNgay || gioTot.length ? undefined : viec.nen.find((v) => v.gio && !v.gio.qua && !v.gio.kem)?.gio?.khung;
  const xemNgay = (d: string) => { setDay(d); document.getElementById("ngay")?.scrollIntoView({ behavior: "smooth", block: "start" }); };

  return (
    <div className="grid gap-4">
      <div id="ngay" className="card p-5 grid gap-4 scroll-mt-20">
        <div className="dau-the">
          <div>
            <div className="text-xs text-muted">{isToday ? "Hôm nay của bạn" : "Xem ngày"}</div>
            <h3>{r.weekday}, {fmt(r.date)}</h3>
            <div className="text-sm text-muted">Âm lịch {r.lunar.text} · ngày {r.can_chi}{r.le && <span className="text-accent font-semibold"> · {r.le}</span>}</div>
          </div>
          <div className="flex gap-1.5">
            <button type="button" className="btn-ghost" onClick={() => shift(-1)}>‹</button>
            {!isToday && <button type="button" className="btn-ghost" onClick={() => setDay(iso(new Date()))}>Hôm nay</button>}
            <button type="button" className="btn-ghost" onClick={() => shift(1)}>›</button>
          </div>
        </div>
        <p className="leading-relaxed font-semibold text-lg">{lienGio(r.chot)}</p>
        {r.ghi && <p className="text-sm text-muted leading-relaxed">{r.ghi}</p>}
        {viec.xuat_hanh && (
          <p className="leading-relaxed border-l-2 border-gold pl-4">
            Giờ xuất hành đẹp nhất với bạn: <b className="tabular-nums whitespace-nowrap">{viec.xuat_hanh.khung}</b> (giờ {viec.xuat_hanh.chi}),
            đi về hướng <b>{viec.xuat_hanh.huong}</b> trước để đón Hỷ thần.
          </p>
        )}
        {isToday && (gio >= 20 || chuaNhac) && (
          <div className="flex flex-wrap gap-2">
            {gio >= 20 && <button type="button" className="btn" onClick={() => shift(1)}>Xem việc ngày mai</button>}
            {chuaNhac && (
              <button type="button" className={gio >= 20 ? "btn-ghost" : "btn"}
                onClick={() => document.getElementById("nhac")?.scrollIntoView({ behavior: "smooth", block: "center" })}>
                Nhận thông báo vận hạn mỗi sáng
              </button>
            )}
          </div>
        )}
      </div>

      {isToday && <CanNho onLich={onLich} />}
      {isToday && tet?.hien && onTet && <SapTet tet={tet} nay={day} onTet={onTet} />}

      <KeyFacts facts={[
        { label: "Vận riêng", value: `${r.score}/100`, note: r.rating, score: r.score },
        { label: "Theo lịch", value: r.lich.hoang_dao ? "Hoàng đạo" : "Hắc đạo",
          note: <>Trực {r.lich.truc}{r.lich.tam_nuong ? " · Tam Nương" : ""}{r.lich.nguyet_ky ? " · Nguyệt Kỵ" : ""}</> },
        ...(r.than_so ? [{ label: "Ngày cá nhân", value: `Số ${r.than_so.ngay}`, note: "Thần số học" }] : []),
        gioViec ? { label: "Giờ nên dùng", value: gioViec, note: "khá nhất cho việc nên làm" }
          : { label: isToday && !hetNgay ? "Giờ thuận còn lại" : "Giờ thuận", value: gioTot[0]?.khung ?? "—",
              note: hetNgay ? "đã qua, xem ngày mai" : gioTot.length > 1 ? `và ${gioTot.length - 1} khung khác` : gioTot.length ? undefined : "không có khung nào nổi" },
      ]} />

      <section className="card p-5 grid gap-5" aria-labelledby="viec">
        <h3 id="viec" className="dau-the">{isToday ? "Việc hôm nay" : `Việc ngày ${fmt(r.date).slice(0, 5)}`}</h3>
        {r.hoi && onBoiCanh && <HoiNhanh key={r.hoi} hoi={r.hoi} ctx={birth.context ?? {}} onBoiCanh={onBoiCanh} />}
        {viec.nen.length > 0 && (
          <div className="grid gap-3">
            <h4 className="font-semibold text-good">{viec.noi ? "Nên làm" : "Khá nhất trong ngày"}</h4>
            <ul className="grid gap-4">{viec.nen.map((x) => <ViecNen key={x.key} x={x} onDay={xemNgay} />)}</ul>
          </div>
        )}
        {viec.cho.length > 0 && (
          <div className="grid gap-3">
            <h4 className="font-semibold text-bad">Nên chờ ngày khác</h4>
            <ul className="grid gap-4">{viec.cho.map((x) => <ViecCho key={x.key} x={x} onDay={xemNgay} />)}</ul>
          </div>
        )}
        {viec.can_than && (
          <div className="grid gap-1 border-l-2 border-gold pl-4">
            <div className="flex flex-wrap items-baseline justify-between gap-x-4">
              <h4 className="font-serif font-bold text-lg leading-snug">Giờ cần để ý: {viec.can_than.ten}</h4>
              <span className="font-semibold tabular-nums whitespace-nowrap">{viec.can_than.khung}{viec.can_than.qua && <span className="font-normal text-sm text-muted"> · đã qua</span>}</span>
            </div>
            <p className="leading-relaxed">{hoaDau(viec.can_than.lam)}.</p>
            <p className="text-xs text-muted">Vì: {viec.can_than.vi}.</p>
          </div>
        )}
        <div className="text-sm grid gap-1.5 border-t border-line pt-4">
          {viec.duoc.length > 0 && <p><b className="text-tieude">Bình thường, lúc nào tiện thì làm:</b> {viec.duoc.join("; ")}.</p>}
          {viec.kem.length > 0 && <p><b>{viec.cho.length ? "Cũng kém hợp:" : "Kém hợp:"}</b> {viec.kem.join("; ")}.</p>}
          <p className="text-muted">Việc có hạn chót, đã hẹn hoặc liên quan sức khỏe thì cứ làm đúng hạn. Đây là gợi ý theo lá số và lịch cổ, không phải lời khuyên tài chính hay y tế.</p>
        </div>
      </section>

      {r.gio.length > 0 && (
        <section className="card p-5 grid gap-3" aria-labelledby="gio">
          <h3 id="gio" className="dau-the">Giờ nào làm gì</h3>
          <ol>
            {r.gio.map((g) => (
              <li key={g.chi} aria-current={g.now ? "time" : undefined}
                className={`grid grid-cols-[4.75rem_1fr_auto] gap-x-3 items-baseline py-2 border-t border-line first:border-t-0 ${g.qua ? "opacity-55" : ""} ${g.now ? "bg-gold-soft -mx-3 px-3" : ""}`}>
                <span className="tabular-nums text-sm font-semibold">{g.khung}</span>
                <span className="leading-snug">
                  {g.viec.length ? <b>{hoaDau(g.viec.join(", "))}</b> : g.tranh ? <>Tránh: {thuongDau(g.nhan)}</> : g.nhan}
                  {g.now && <span className="text-xs text-accent font-semibold whitespace-nowrap"> · bây giờ</span>}
                </span>
                <span className="text-sm" style={{ color: g.tone > 0 ? "var(--good)" : g.tone < 0 ? "var(--bad)" : "var(--muted)" }}>
                  {g.xung ? "xung tuổi" : g.tone > 0 ? "thuận" : g.tone < 0 ? "kém" : "thường"}
                </span>
              </li>
            ))}
          </ol>
          <p className="text-xs text-muted">Mỗi hai tiếng, vận giờ đi qua một cung trên lá số của bạn. Dòng in đậm là việc nên làm ở trên{nho.length > 0 && " và việc bạn đã ghi trong Lịch"}.</p>
        </section>
      )}

      <section className="card p-5 grid gap-4" aria-labelledby="visao">
        <h3 id="visao" className="dau-the">Vì sao</h3>
        <div className="grid sm:grid-cols-[auto_1fr] gap-5 items-center">
          <ScoreDial score={r.score} label={r.rating} caption="Vận riêng theo lá số" />
          <div className="grid gap-2">
            {r.tom_mang && <p className="leading-relaxed">{r.tom_mang}</p>}
            {r.reasons.filter((x) => x.pos === undefined).map((x) => (
              <p key={x.text} className="text-sm leading-relaxed border-l-2 pl-3" style={{ borderColor: vien(x.tone) }}><RichText text={x.text} /></p>
            ))}
            {(r.lich.tam_nuong || r.lich.nguyet_ky) && (
              <p className="text-sm leading-relaxed border-l-2 pl-3" style={{ borderColor: "var(--bad)" }}>
                {r.lunar.day <= 10 ? "Mùng" : "Ngày"} {r.lunar.day} âm lịch là ngày {r.lich.tam_nuong ? "Tam Nương" : "Nguyệt Kỵ"}, dân gian kiêng khởi sự việc lớn.
              </p>
            )}
          </div>
        </div>

        {r.luan.length > 0 && (
          <div className="border-y border-line" aria-label="Các điểm của ngày">
            {r.luan.map((x, i) => (
              <div key={x.loai} className={`grid sm:grid-cols-[11rem_1fr] gap-x-6 gap-y-1.5 py-4 ${i ? "border-t border-line" : ""}`}>
                <div className="grid content-start gap-0.5">
                  <div className="text-xs font-semibold" style={{ color: x.tone > 0 ? "var(--good)" : x.tone < 0 ? "var(--bad)" : "var(--gold)" }}>
                    {x.nhan}{x.gio ? ` · ${x.gio}${r.gio.some((g) => g.khung === x.gio && g.qua) ? ", đã qua" : ""}` : ""}
                  </div>
                  <h4 className="font-serif font-bold text-lg leading-snug">{x.ten}</h4>
                </div>
                <div className="grid gap-1.5">
                  <p className="leading-relaxed">{x.y}</p>
                  <p className="flex gap-2 font-semibold"><span aria-hidden="true" className="text-gold">→</span><span>{x.lam}.</span></p>
                  <p className="text-xs text-muted">
                    Căn cứ: {x.can_cu}.{" "}
                    {onHighlight && <button type="button" className="underline underline-offset-2" onClick={() => onHighlight({ positions: [x.pos], stars: [] })}>Xem trên lá số</button>}
                  </p>
                </div>
              </div>
            ))}
          </div>
        )}

        {r.mang.length > 0 && (
          <div className="grid gap-2" aria-label="Từng mảng hôm nay">
            <h4 className="font-serif font-bold text-lg leading-snug">Từng mảng {isToday ? "hôm nay" : "trong ngày"}</h4>
            {r.mang.map((x) => (
              <div key={x.key} className="grid grid-cols-[7.5rem_1fr_2rem] sm:grid-cols-[10rem_1fr_2rem] gap-x-3 items-center text-sm">
                <span>{x.ten}</span>
                <span className="h-1.5 bg-surface-2 overflow-hidden" aria-hidden="true">
                  <span className="block h-full" style={{ width: `${x.score}%`, background: tone(x.score) }} />
                </span>
                <b className="text-right tabular-nums font-serif text-base" style={{ color: tone(x.score) }}>{x.score}</b>
                {x.sao.length > 0 && <span className="col-start-2 col-span-2 text-xs text-muted">{x.sao.join(", ")}</span>}
              </div>
            ))}
          </div>
        )}

        <ScoreNote />
      </section>

      <section className="card p-5 grid gap-3" aria-labelledby="them">
        <h3 id="them" className="dau-the">Xem thêm về ngày này</h3>
        {r.than_so && (
          <div className="text-sm rounded-lg p-2.5 border border-line">
            <b className="text-tieude">Thần số học:</b> ngày cá nhân số <b>{r.than_so.ngay}</b> — {r.than_so.ngay_y}; năm cá nhân số {r.than_so.nam}: {thuongDau(r.than_so.nam_ten)}.
          </div>
        )}
        <div className={`text-sm rounded-lg p-2.5 border ${r.cat_toc.avoid ? "border-bad bg-bad-soft" : r.cat_toc.score >= 62 ? "border-good bg-good-soft" : "border-line"}`}>
          <b className="text-tieude">Cắt tóc {isToday ? "hôm nay" : "ngày này"}:</b> {r.cat_toc.avoid ? "nên tránh" : r.cat_toc.score >= 62 ? "ngày đẹp" : "bình thường"} ({r.cat_toc.score}) — <RichText text={r.cat_toc.reason} />
        </div>

        <div className="grid sm:grid-cols-3 gap-2 text-sm">
          <div className="rounded-lg border border-line p-2.5">
            <div className="text-muted text-xs">Ngày</div>
            <div>{r.lich.hoang_dao ? "Hoàng đạo" : "Hắc đạo"} ({r.lich.than}) · Trực {r.lich.truc}</div>
            {(r.lich.tam_nuong || r.lich.nguyet_ky) && <div className="text-bad">{r.lich.tam_nuong ? "Tam Nương" : "Nguyệt Kỵ"}</div>}
          </div>
          <div className="rounded-lg border border-line p-2.5">
            <div className="text-muted text-xs">Hướng xuất hành</div>
            <div>{r.lich.hy_than}, hướng Hỷ thần của ngày</div>
          </div>
          {r.month && (
            <div className="rounded-lg border border-line p-2.5">
              <div className="text-muted text-xs">{r.month.label} âm lịch</div>
              <div><b style={{ color: tone(r.month.score) }}>{r.month.score}</b> · {r.month.rating}. {r.month.chot}</div>
              {onMonth && <button type="button" className="mt-1 text-sm underline underline-offset-4 text-accent text-left"
                onClick={() => onMonth(r.lunar.year, r.month!.label)}>Xem kỹ tháng này</button>}
            </div>
          )}
        </div>
      </section>

      {isToday && <Reminder birth={birth} />}

      <div className="card p-5 grid gap-3">
        <h3 className="dau-the">7 ngày tới</h3>
        <div className="grid grid-cols-7 gap-1.5">
          {r.week.map((w) => (
            <button key={w.date} type="button" onClick={() => setDay(w.date)}
              className={`rounded-lg border py-1.5 px-0 text-center ${w.date === r.date ? "border-gold bg-gold-soft" : "border-line hover:bg-surface-2"}`}>
              <div className="text-xs font-semibold">{w.weekday}</div>
              <div className="text-[11px] text-muted">{w.date.slice(8, 10)}/{w.date.slice(5, 7)}</div>
              <div className="font-bold tabular-nums" style={{ color: tone(w.score) }}>{w.score}</div>
            </button>
          ))}
        </div>
        <p className="text-sm">
          Ngày khá nhất trong tuần tới: <b>{r.best_next.weekday} {fmt(r.best_next.date)}</b> (ÂL {r.best_next.lunar}, điểm {r.best_next.score}).
        </p>
        {r.tuan_viec.length > 0 && (
          <div className="grid gap-1 border-t border-line pt-3">
            <h4 className="font-serif font-bold text-lg leading-snug">Ngày hợp nhất cho từng việc</h4>
            <ul>
              {r.tuan_viec.map((x) => (
                <li key={x.key} className="flex flex-wrap items-baseline justify-between gap-x-4 py-2 border-t border-line first:border-t-0">
                  <span>{x.ten}</span>
                  {x.ngay
                    ? <button type="button" className="font-semibold tabular-nums underline underline-offset-4 decoration-gold" onClick={() => xemNgay(x.ngay!.date)}>
                        {x.ngay.ngan}{x.ngay.khung ? `, ${x.ngay.khung}` : ""}</button>
                    : <span className="text-sm text-muted">chưa có ngày hợp</span>}
                </li>
              ))}
            </ul>
          </div>
        )}
        <InstallHint />
      </div>

      <Sources method="Điểm hợp việc ghép hai phần: cung chủ của việc đó trên lá số trong ngày, và lịch cổ (hoàng đạo, 12 trực, Tam Nương, Nguyệt Kỵ, xung hợp tuổi). Từ 65 là nên làm, dưới 40 là nên chờ; mục Chọn ngày dùng đúng điểm này. Việc lớn gặp ngày kiêng, ngày xung tuổi hoặc tháng yếu về mảng ấy thì không xếp vào nên làm. Vận riêng là điểm của cung lưu nhật, trừ bớt khi ngày xung tuổi."
        items={[
          "Lưu nhật, sao lưu năm và tháng: Tử Vi Đẩu Số Nam phái (Thái Thứ Lang).",
          "Vận giờ: đếm từ cung lưu nhật, can giờ theo ngũ thử độn; giờ đi vào cung có Hóa Kỵ của ngày thì hạ một bậc, có Hóa Lộc thì nâng một bậc (cách hạ, nâng do ForTun đặt). Vị trí cung đã đối chiếu với thư viện độc lập iztro.",
          "Trực hợp và kỵ từng việc: Khâm định Hiệp Kỷ Biện Phương Thư quyển 10 và 11, đối chiếu các trang lịch tiếng Việt. Chỗ các sách trái nhau thì không cộng, không trừ.",
          "Ngày nghỉ lễ: Bộ luật Lao động 2019, Nghị quyết 28/2026/QH16 và thông báo nghỉ Tết của Bộ Nội vụ. Tục ngày Tết: báo Đầu tư, báo Pháp luật Việt Nam.",
          "Tứ Hóa của ngày: tính theo can ngày, nghĩa từng sao đối chiếu nhiều nguồn.",
          "Câu khuyên cách làm và cách chấm điểm do ForTun viết, chưa có chuyên gia duyệt.",
          "Ngày cá nhân: thần số học Pythagoras (David A. Phillips). Ngày cắt tóc: Ngọc Hạp Thông Thư.",
        ]} />
    </div>
  );
}
