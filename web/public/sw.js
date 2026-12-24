/* ForTun — service worker: nhận thông báo nhắc «Hôm nay» và mở đúng trang khi bấm vào. */
self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", (e) => e.waitUntil(self.clients.claim()));

/* Bản không máy chủ: tín hiệu gửi tới rỗng, lời nhắc của từng ngày đã tính sẵn và cất trên máy (lib/nhac.ts). */
async function loiNhacHomNay() {
  const d = new Date();
  const ngay = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
  try {
    const co = await (await caches.open("fortun-nhac")).match("/__nhac");
    const nhac = co && (await co.json()).ngay[ngay];
    if (nhac) return nhac;
  } catch { /* dùng câu chung bên dưới */ }
  return { title: "Vận hôm nay của bạn", body: "Mở ForTun để xem vận hôm nay và nạp lời nhắc cho những ngày tới.", tag: `hom-nay-${ngay}` };
}

const hien = (d) => self.registration.showNotification(d.title || "ForTun", {
  body: d.body || "",
  icon: "/icon-192.png",
  badge: "/icon-192.png",
  tag: d.tag || "fortun",
  data: { url: d.url || "/?tab=hom_nay" },
});

self.addEventListener("push", (event) => {
  if (!event.data) return event.waitUntil(loiNhacHomNay().then(hien));
  let d = {};
  try { d = event.data ? event.data.json() : {}; } catch { d = { title: "ForTun", body: event.data ? event.data.text() : "" }; }
  event.waitUntil(hien(d));
});

self.addEventListener("notificationclick", (event) => {
  event.notification.close();
  const url = new URL(event.notification.data?.url || "/?tab=hom_nay", self.location.origin).href;
  event.waitUntil((async () => {
    const all = await self.clients.matchAll({ type: "window", includeUncontrolled: true });
    for (const c of all) {
      if (c.url.startsWith(self.location.origin)) { await c.navigate(url).catch(() => {}); return c.focus(); }
    }
    return self.clients.openWindow(url);
  })());
});
