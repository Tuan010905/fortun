"use client";

/** Bật/tắt thông báo nhắc «Hôm nay của bạn» mỗi sáng (Web Push). iPhone: phải mở từ Màn hình chính (iOS 16.4+). */
import { useEffect, useState } from "react";
import { Birth, track } from "@/lib/api";
import { BAN_TINH } from "@/lib/engine";
import { dsNgayNho } from "@/lib/nha";
import { batNhac, caiDat, LoiNhac, tatNhac, thuNhac, xemTruoc } from "@/lib/nhac";

const KEY = "tuvi.nhac";
type State = "loading" | "unsupported" | "ios_install" | "in_app" | "denied" | "off" | "on" | "insecure";
// Trình duyệt nhúng trong Facebook, Messenger, Instagram, Zalo, TikTok… không cài app và không nhận thông báo được
export const IN_APP_BROWSER = /FBAN|FBAV|FB_IAB|Instagram|Zalo|Line\/|TikTok|musical_ly|Messenger/i;

function b64ToBytes(b64: string) {
  const s = atob((b64 + "=".repeat((4 - (b64.length % 4)) % 4)).replace(/-/g, "+").replace(/_/g, "/"));
  return Uint8Array.from(s, (c) => c.charCodeAt(0));
}

async function postJson(path: string, body: unknown) {
  const r = await fetch(path, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  const j = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(typeof j.detail === "string" ? j.detail : `Lỗi máy chủ (${r.status})`);
  return j;
}

export default function Reminder({ birth }: { birth: Birth }) {
  const [state, setState] = useState<State>("loading");
  const [hour, setHour] = useState(7);
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState("");
  const [cua, setCua] = useState<Birth | null>(null);        // lá số đang được nhắc (bản không máy chủ)
  const [mau, setMau] = useState<LoiNhac | null>(null);

  useEffect(() => {
    (async () => {
      const ios = /iphone|ipad|ipod/i.test(navigator.userAgent);
      const standalone = window.matchMedia("(display-mode: standalone)").matches
        || (navigator as unknown as { standalone?: boolean }).standalone === true;
      if (!window.isSecureContext) return setState("insecure");
      if (IN_APP_BROWSER.test(navigator.userAgent)) return setState("in_app");
      if (ios && !standalone) return setState("ios_install");
      if (!("serviceWorker" in navigator) || !("PushManager" in window) || !("Notification" in window)) return setState("unsupported");
      if (Notification.permission === "denied") return setState("denied");
      if (BAN_TINH) {
        const c = caiDat();
        if (c) { setHour(c.gio); setCua(c.birth); }
        return setState(c && Notification.permission === "granted" ? "on" : "off");
      }
      const reg = await navigator.serviceWorker.register("/sw.js");
      const sub = await reg.pushManager.getSubscription();
      if (!sub) return setState("off");
      const st = await postJson("/api/push/status", { endpoint: sub.endpoint }).catch(() => ({ on: false }));
      if (st.on) { setHour(st.hour); setState("on"); } else setState("off");
    })().catch(() => setState("unsupported"));
  }, []);

  useEffect(() => {
    if (!BAN_TINH) return;
    let song = true;
    setCua(caiDat()?.birth ?? null);           // trả lời câu hỏi nhanh thì hồ sơ đang nhắc cũng đổi theo
    xemTruoc(birth, hour).then((x) => song && setMau(x)).catch(() => {});
    return () => { song = false; };
  }, [birth, hour]);

  const enable = async () => {
    setBusy(true); setMsg("");
    try {
      // Phải gọi ngay trong lúc bấm nút — iPhone chỉ cho xin quyền khi người dùng chủ động bấm
      const perm = await Notification.requestPermission();
      if (perm !== "granted") { setState(perm === "denied" ? "denied" : "off"); return; }
      if (BAN_TINH) {
        await batNhac(birth, hour);
        setCua(birth); setState("on");
        setMsg("Đã bật. Bấm «Gửi thử» để nhận ngay một thông báo.");
        return;
      }
      const reg = await navigator.serviceWorker.register("/sw.js");
      await navigator.serviceWorker.ready;
      const { key } = await fetch("/api/push/key").then((r) => r.json());
      const sub = (await reg.pushManager.getSubscription())
        || await reg.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: b64ToBytes(key) });
      await postJson("/api/push/subscribe", { subscription: sub.toJSON(), birth, hour, nho: dsNgayNho() });
      try { localStorage.setItem(KEY, JSON.stringify({ name: birth.name, hour })); } catch {}
      setState("on");
      track("nhac_bat", "hom_nay", `${hour}:00`);
      setMsg("Đã bật. Bấm «Gửi thử» để xem thông báo trông thế nào.");
    } catch (e) {
      setMsg((e as Error).message);
    } finally { setBusy(false); }
  };

  const disable = async () => {
    setBusy(true); setMsg("");
    try {
      if (BAN_TINH) { await tatNhac(); setCua(null); setState("off"); return; }
      const reg = await navigator.serviceWorker.getRegistration();
      const sub = await reg?.pushManager.getSubscription();
      if (sub) { await postJson("/api/push/unsubscribe", { endpoint: sub.endpoint }); await sub.unsubscribe(); }
      try { localStorage.removeItem(KEY); } catch {}
      track("nhac_tat", "hom_nay");
      setState("off");
    } catch (e) { setMsg((e as Error).message); } finally { setBusy(false); }
  };

  const test = async () => {
    setBusy(true); setMsg("");
    try {
      if (BAN_TINH) { await thuNhac(); setMsg("Đã gửi. Thông báo sẽ hiện sau vài giây."); return; }
      const sub = await (await navigator.serviceWorker.getRegistration())?.pushManager.getSubscription();
      if (!sub) throw new Error("Chưa bật nhắc trên thiết bị này");
      await postJson("/api/push/test", { endpoint: sub.endpoint });
      setMsg("Đã gửi — thông báo sẽ hiện sau vài giây.");
    } catch (e) { setMsg((e as Error).message); } finally { setBusy(false); }
  };

  if (state === "loading") return null;
  const khac = BAN_TINH && state === "on" && cua && JSON.stringify(cua) !== JSON.stringify(birth);
  const hours = [5, 6, 7, 8, 9, 10, 11];

  return (
    <div id="nhac" className="card p-5 grid gap-3 text-sm">
      <h3 className="font-serif font-bold text-base">Thông báo vận hạn mỗi sáng</h3>
      {mau && (
        <div className="rounded-lg border border-line bg-surface-2 p-3 grid gap-1">
          <div className="text-xs text-muted">Sáng mai {birth.name || "lá số này"} sẽ nhận</div>
          <div className="font-semibold">{mau.title}</div>
          <div>{mau.body}</div>
        </div>
      )}
      {state === "insecure" && (
        <p className="text-muted">Thông báo chỉ hoạt động khi mở app qua đường dẫn <b>https://</b>. Hãy mở bằng đường dẫn chia sẻ cho điện thoại.</p>
      )}
      {state === "in_app" && (
        <p className="text-muted">Bạn đang mở ForTun <b>bên trong Facebook/Zalo</b> nên không bật nhắc được. Bấm nút <b>⋯</b> (hoặc biểu tượng
          la bàn) ở góc màn hình → <b>Mở bằng trình duyệt / Mở trong Safari</b>, rồi làm theo hướng dẫn ở đó.</p>
      )}
      {state === "ios_install" && (
        <ol className="text-muted list-decimal pl-5 grid gap-0.5">
          <li>Bấm nút <b>Chia sẻ</b> (ô vuông có mũi tên lên) ở thanh dưới Safari.</li>
          <li>Chọn <b>Thêm vào MH chính</b> → <b>Thêm</b>.</li>
          <li>Mở <b>ForTun</b> từ màn hình chính{BAN_TINH && ", nhập lại hồ sơ một lần"}, vào mục Hôm nay rồi bấm <b>Bật nhắc</b>.</li>
        </ol>
      )}
      {state === "unsupported" && <p className="text-muted">Trình duyệt này chưa hỗ trợ thông báo. Trên iPhone cần iOS 16.4 trở lên.</p>}
      {state === "denied" && (
        <p className="text-muted">Bạn đã chặn thông báo. Mở <b>Cài đặt → Thông báo → ForTun</b> (iPhone) hoặc cài đặt trang (máy tính) để cho phép lại.</p>
      )}
      {(state === "off" || state === "on") && (
        <>
          <p className="text-muted">
            {khac
              ? cua.name === birth.name
                ? <>Hồ sơ vừa đổi. Bấm «Lưu» để nhắc theo hồ sơ mới.</>
                : <>Đang nhắc theo lá số <b>{cua.name || "khác"}</b>. Bấm «Lưu» để chuyển sang <b>{birth.name || "lá số đang mở"}</b>.</>
              : <>Mỗi sáng: việc nên làm và giờ hợp, việc nên chờ và chờ tới ngày nào, ngày giỗ và sinh nhật sắp tới trong Lịch. Tính theo lá số của <b>{birth.name || "bạn"}</b>.</>}
          </p>
          <div className="flex flex-wrap items-center gap-2">
            <label className="flex items-center gap-1.5 whitespace-nowrap">Giờ nhắc
              <select className="input w-auto" value={hour} disabled={busy} onChange={(e) => setHour(Number(e.target.value))}>
                {hours.map((h) => <option key={h} value={h}>{h}:00</option>)}
              </select>
            </label>
            {state === "off" ? (
              <button type="button" className="btn" disabled={busy} onClick={enable}>{busy ? "Đang bật…" : "Bật nhắc"}</button>
            ) : (
              <>
                <button type="button" className="btn-ghost" disabled={busy} onClick={enable}>{BAN_TINH ? "Lưu" : "Lưu giờ / đổi lá số"}</button>
                <button type="button" className="btn-ghost" disabled={busy} onClick={test}>Gửi thử</button>
                <button type="button" className="btn-ghost" disabled={busy} onClick={disable}>Tắt nhắc</button>
              </>
            )}
          </div>
          {state === "on" && <p className="text-xs text-good">Đang bật: {BAN_TINH ? "nhắc mỗi sáng theo giờ trên máy bạn, có thể trễ vài phút." : `nhắc lúc ${hour}:00 (giờ Việt Nam).`}</p>}
          <p className="text-xs text-muted">{BAN_TINH
            ? "Lời nhắc được tính sẵn và cất trên máy bạn. Ngày sinh không gửi đi đâu. Lâu nhất 3 tháng bạn mở app một lần để nạp tiếp."
            : "Máy chủ phải đang chạy vào giờ nhắc thì mới gửi được."}</p>
        </>
      )}
      {msg && <p className="text-xs">{msg}</p>}
    </div>
  );
}
