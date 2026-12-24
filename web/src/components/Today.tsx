"use client";

import { useEffect, useState } from "react";
import ScoreDial, { ScoreNote } from "./ScoreDial";
import Reminder, { IN_APP_BROWSER } from "./Reminder";
import { KeyFacts, Sources } from "./Section";
import { BAN_TINH } from "@/lib/engine";
import { caiDat } from "@/lib/nhac";
import { api, Birth, TodayReport } from "@/lib/api";
import { RichText } from "./Narrative";

const tone = (s: number) => (s >= 58 ? "var(--good)" : s >= 45 ? "var(--gold)" : "var(--bad)");
const iso = (d: Date) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
const fmt = (s: string) => s.split("-").reverse().join("/");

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

export default function Today({
  birth,
  onHighlight,
  compact = false,
  onOpen,
  onMonth,
}: {
  birth: Birth;
  onMonth?: (year: number, label: string) => void;
  onHighlight?: (h: { positions: number[]; stars: string[] }) => void;
  compact?: boolean;
  onOpen?: () => void;
}) {
  const [day, setDay] = useState(() => iso(new Date()));
  const [r, setR] = useState<TodayReport | null>(null);
  const [err, setErr] = useState("");
  const [chuaNhac, setChuaNhac] = useState(false);
  useEffect(() => setChuaNhac(BAN_TINH && !caiDat()), []);

  useEffect(() => {
    let alive = true;
    setErr("");
    api.today(birth, day).then((x) => alive && setR(x)).catch((e) => alive && setErr(e.message));
    return () => { alive = false; };
  }, [birth, day]);

  const shift = (n: number) => {
    const d = new Date(day + "T12:00:00");
    d.setDate(d.getDate() + n);
    setDay(iso(d));
  };
  const isToday = day === iso(new Date());

  if (err) return <div className="card p-4 text-sm text-bad">{err}</div>;
  if (!r) return <div className="card p-4 text-sm text-muted">Đang xem ngày…</div>;

  if (compact) {
    return (
      <div className="card p-4 grid gap-2">
        <div className="flex items-center justify-between gap-3">
          <div>
            <div className="text-xs text-muted">Hôm nay của {birth.name || "bạn"}</div>
            <div className="font-serif font-bold">{r.weekday}, {fmt(r.date)} · ÂL {r.lunar.day}/{r.lunar.month}</div>
          </div>
          <ScoreDial score={r.score} label={r.rating} size={78} caption="vận riêng" />
        </div>
        {r.reasons[0] && <p className="text-sm"><RichText text={r.reasons[0].text} /></p>}
        {r.do[0] && <p className="text-sm text-good">✓ {r.do[0]}</p>}
        {r.avoid[0] && <p className="text-sm text-bad">⚠ {r.avoid[0]}</p>}
        {onOpen && <button type="button" className="btn justify-self-start" onClick={onOpen}>Xem đầy đủ hôm nay →</button>}
      </div>
    );
  }

  return (
    <div className="grid gap-4">
      <div className="card p-5 grid gap-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <div className="text-xs text-muted">{isToday ? "Hôm nay của bạn" : "Xem ngày"}</div>
            <h3 className="font-serif text-xl font-bold">{r.weekday}, {fmt(r.date)}</h3>
            <div className="text-sm text-muted">Âm lịch {r.lunar.text} · ngày {r.can_chi}</div>
          </div>
          <div className="flex gap-1.5">
            <button type="button" className="btn-ghost" onClick={() => shift(-1)}>‹</button>
            {!isToday && <button type="button" className="btn-ghost" onClick={() => setDay(iso(new Date()))}>Hôm nay</button>}
            <button type="button" className="btn-ghost" onClick={() => shift(1)}>›</button>
          </div>
        </div>
        {isToday && chuaNhac && (
          <button type="button" className="btn justify-self-start"
            onClick={() => document.getElementById("nhac")?.scrollIntoView({ behavior: "smooth", block: "center" })}>
            Nhận thông báo vận hạn mỗi sáng
          </button>
        )}
      </div>

      <KeyFacts facts={[
        { label: "Vận riêng", value: `${r.score}/100`, note: r.rating, score: r.score },
        { label: "Theo lịch", value: r.lich.hoang_dao ? "Hoàng đạo" : "Hắc đạo",
          note: <>Trực {r.lich.truc}{r.lich.tam_nuong ? " · Tam Nương" : ""}{r.lich.nguyet_ky ? " · Nguyệt Kỵ" : ""}</> },
        ...(r.than_so ? [{ label: "Ngày cá nhân", value: `Số ${r.than_so.ngay}`, note: "Thần số học" }] : []),
        { label: "Giờ tốt", value: r.hours.slice(0, 2).map((h) => h.chi).join(", ") || "—",
          note: r.hours[0] ? `${r.hours[0].khung}${r.hours.length > 2 ? ` · +${r.hours.length - 2} giờ khác` : ""}` : undefined },
      ]} />

      <div className="card p-5 grid gap-4">
        <div className="grid sm:grid-cols-[auto_1fr] gap-4 items-start">
          <ScoreDial score={r.score} label={r.rating} caption="Vận riêng theo lá số" />
          <div className="grid gap-2">
            <div className="text-sm font-semibold">Vì sao vận riêng ngày này ở mức {r.rating.toLowerCase()}?</div>
            {r.reasons.map((x, i) => (
              <p key={i}
                className={`text-sm leading-relaxed border-l-2 pl-3 ${x.pos !== undefined && onHighlight ? "cursor-pointer hover:bg-hl/60" : ""}`}
                style={{ borderColor: x.tone > 0 ? "var(--good)" : x.tone < 0 ? "var(--bad)" : "var(--line)" }}
                onClick={() => x.pos !== undefined && onHighlight?.({ positions: [x.pos], stars: [] })}>
                <RichText text={x.text} />
              </p>
            ))}
          </div>
        </div>

        <div className="grid sm:grid-cols-2 gap-3 text-sm">
          <div className="rounded-lg bg-good-soft p-3 grid gap-1.5">
            <div className="font-semibold text-good">✓ Nên làm</div>
            {r.do.length ? r.do.map((x) => <div key={x}>{x}</div>) : <div className="text-muted">Giữ nhịp bình thường.</div>}
          </div>
          <div className="rounded-lg bg-bad-soft p-3 grid gap-1.5">
            <div className="font-semibold text-bad">⚠ Nên tránh</div>
            {r.avoid.length ? r.avoid.map((x) => <div key={x}>{x}</div>) : <div className="text-muted">Không có điều gì đáng ngại.</div>}
          </div>
        </div>

        <div className="text-sm grid gap-1.5">
          <div className="font-semibold">Hôm nay hợp với</div>
          {r.hop_viec.length ? (
            <div className="flex flex-wrap gap-1.5">{r.hop_viec.map((x) => <span key={x} className="btn-ghost">{x}</span>)}</div>
          ) : (
            <div className="text-muted">Không phải ngày đẹp để khởi sự việc lớn — hợp làm việc thường ngày, chuẩn bị, sắp xếp.</div>
          )}
          <div className="text-xs text-muted">
            Điểm ở đây là <b>vận riêng</b> của bạn trong ngày. Muốn chấm ngày cho một việc cụ thể (ký kết, khai trương, chuyển nhà…)
            hãy dùng tab <b>Chọn ngày</b> — điểm «hợp việc» ở đó ghép lịch truyền thống với chính vận riêng này.
          </div>
          <ScoreNote />
        </div>

        {r.than_so && (
          <div className="text-sm rounded-lg p-2.5 border border-line">
            <b>Thần số học:</b> ngày cá nhân số <b>{r.than_so.ngay}</b> — {r.than_so.ngay_y}; năm cá nhân {r.than_so.nam} ({r.than_so.nam_ten}).
          </div>
        )}
        <div className={`text-sm rounded-lg p-2.5 border ${r.cat_toc.avoid ? "border-bad bg-bad-soft" : r.cat_toc.score >= 62 ? "border-good bg-good-soft" : "border-line"}`}>
          <b>Cắt tóc hôm nay:</b> {r.cat_toc.avoid ? "nên tránh" : r.cat_toc.score >= 62 ? "ngày đẹp" : "bình thường"} ({r.cat_toc.score}) — <RichText text={r.cat_toc.reason} />
        </div>

        <div className="text-sm grid gap-1.5">
          <div className="font-semibold">Giờ tốt (hoàng đạo, không xung tuổi)</div>
          <div className="flex flex-wrap gap-1.5">
            {r.hours.map((h) => (
              <span key={h.chi} className={`btn-ghost ${h.now && isToday ? "!border-good !bg-good-soft font-semibold" : ""}`}>
                {h.chi} {h.khung}{h.now && isToday ? " · đang là giờ tốt" : ""}
              </span>
            ))}
          </div>
        </div>

        <div className="grid sm:grid-cols-3 gap-2 text-sm">
          <div className="rounded-lg border border-line p-2.5">
            <div className="text-muted text-xs">Ngày</div>
            <div>{r.lich.hoang_dao ? "Hoàng đạo" : "Hắc đạo"} ({r.lich.than}) · Trực {r.lich.truc}</div>
            {(r.lich.tam_nuong || r.lich.nguyet_ky) && <div className="text-bad">{r.lich.tam_nuong ? "Tam Nương" : "Nguyệt Kỵ"}</div>}
          </div>
          <div className="rounded-lg border border-line p-2.5">
            <div className="text-muted text-xs">Hướng xuất hành</div>
            <div>Hỷ thần: {r.lich.hy_than} · Tài thần: {r.lich.tai_than}</div>
          </div>
          {r.month && (
            <div className="rounded-lg border border-line p-2.5">
              <div className="text-muted text-xs">{r.month.label} âm lịch</div>
              <div><b style={{ color: tone(r.month.score) }}>{r.month.score}</b> · {r.month.rating} · trọng tâm {r.month.focus.toLowerCase()}</div>
              {onMonth && <button type="button" className="mt-1 text-sm underline underline-offset-4 text-accent text-left"
                onClick={() => onMonth(r.lunar.year, r.month!.label)}>Xem kỹ tháng này</button>}
            </div>
          )}
        </div>
      </div>

      {isToday && <Reminder birth={birth} />}

      <div className="card p-5 grid gap-3">
        <h3 className="font-serif font-bold">7 ngày tới</h3>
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
        <InstallHint />
      </div>

      <Sources method="Vận riêng = điểm của cung lưu nhật trên lá số (có tính sao lưu năm, lưu tháng), trừ điểm khi ngày xung tuổi."
        items={[
          "Lưu nhật, sao lưu năm/tháng: Tử Vi Đẩu Số Nam phái (Thái Thứ Lang).",
          "Hoàng đạo/Hắc đạo, 12 Trực, Tam Nương, Nguyệt Kỵ, giờ hoàng đạo: lịch vạn niên truyền thống; trực tính theo tiết khí.",
          "Ngày cá nhân: thần số học Pythagoras (David A. Phillips).",
          "Ngày cắt tóc: Ngọc Hạp Thông Thư.",
        ]} />
    </div>
  );
}
