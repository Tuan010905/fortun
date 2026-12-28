/**
 * Nhắc vận mỗi sáng cho bản không máy chủ. Lời nhắc của nhiều ngày tới được tính ngay trên máy và cất vào Cache;
 * Cloudflare (nhac-worker.mjs) chỉ giữ địa chỉ nhận thông báo và giờ nhắc, đến giờ thì gửi tín hiệu rỗng để sw.js hiện lời nhắc.
 */
import type { Birth } from "./api";
import { BAN_TINH, goiMay } from "./engine";
import { dsNgayNho, ghiNgayNho, NgayNho } from "./nha";

export type LoiNhac = { title: string; body: string };
type CaiDat = { birth: Birth; gio: number; ghi?: string };
type Kho = { ngay: Record<string, LoiNhac>; ma: string };

const KEY = "fortun.nhac", SO_NGAY = 90, CON_LAI = 45;
const iso = (d: Date) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
const sauNgay = (n: number) => { const d = new Date(); d.setDate(d.getDate() + n); return iso(d); };
// đổi lá số, giờ nhắc, ngày cần nhớ hoặc bộ tính thì phải tính lại lời nhắc
const maCua = (b: Birth, gio: number, nho = dsNgayNho()) => `${process.env.NEXT_PUBLIC_ENGINE_V ?? "dev"}|${gio}|${JSON.stringify(b)}|${JSON.stringify(nho)}`;
// cùng một người: giống mọi thứ trừ bối cảnh
const nguoi = (b: Birth) => JSON.stringify([b.name, b.gender, b.year, b.month, b.day, b.hour, b.minute, b.calendar, b.lunar_leap]);

export function caiDat(): CaiDat | null {
  try { return JSON.parse(localStorage.getItem(KEY) || "null"); } catch { return null; }
}
const ghiCaiDat = (c: CaiDat) => { try { localStorage.setItem(KEY, JSON.stringify(c)); } catch {} };

async function goi(viec: string, body: unknown) {
  const r = await fetch(`/api/nhac/${viec}`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  const j = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(j.loi || "Chưa kết nối được máy hẹn giờ. Bạn thử lại nhé.");
}

const phutUtc = (gio: number) => (((gio * 60 + new Date().getTimezoneOffset()) % 1440) + 1440) % 1440;

/** Máy này đã bật thông báo mỗi sáng chưa. */
export function dangNhac(): boolean {
  try { return !!localStorage.getItem(BAN_TINH ? KEY : "tuvi.nhac"); } catch { return false; }
}

async function docKho(): Promise<Kho | null> {
  try { return await (await (await caches.open("fortun-nhac")).match("/__nhac"))?.json() ?? null; } catch { return null; }
}

/** Lời nhắc sẽ hiện sáng mai, để xem trước. */
export async function xemTruoc(birth: Birth, gio: number): Promise<LoiNhac | null> {
  const k = await docKho();
  const c = k?.ma === maCua(birth, gio) ? k : null;
  if (c?.ngay[sauNgay(1)]) return c.ngay[sauNgay(1)];
  const r = await goiMay<{ ngay: Record<string, LoiNhac> }>("/api/nhac", { birth, days: 7, hour: gio, nho: dsNgayNho() });
  return r.ngay[sauNgay(1)] ?? null;
}

const ghiKho = async (kho: Kho) => (await caches.open("fortun-nhac")).put("/__nhac", new Response(JSON.stringify(kho), { headers: { "Content-Type": "application/json" } }));

async function napLoiNhac(birth: Birth, gio: number) {
  const nho = dsNgayNho();
  const { ngay } = await goiMay<{ ngay: Record<string, LoiNhac> }>("/api/nhac", { birth, days: SO_NGAY, hour: gio, nho });
  await ghiKho({ ngay, ma: maCua(birth, gio, nho) });
}

let hang: Promise<unknown> = Promise.resolve();        // sửa liền mấy ngày thì làm lần lượt, khỏi ghi đè nhau
/** Mọi thay đổi ngày cần nhớ đi qua đây: ghi ngay, rồi chỉ viết lại lời nhắc của những sáng bị ảnh hưởng. */
export function suaNgayNho(moi: NgayNho[]): Promise<unknown> {
  const cu = dsNgayNho();
  ghiNgayNho(moi);
  hang = hang.catch(() => {}).then(async () => {
    if (!BAN_TINH) {
      const sub = await diaChiCu();
      if (sub && dangNhac()) await fetch("/api/push/nho", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ endpoint: sub.endpoint, nho: moi }) });
      return;
    }
    const c = caiDat(), k = await docKho();
    if (!c) return;
    if (k?.ma !== maCua(c.birth, c.gio, cu)) return napLoiNhac(c.birth, c.gio);
    const { ngay } = await goiMay<{ ngay: Record<string, LoiNhac> }>("/api/nhac", { birth: c.birth, days: SO_NGAY, hour: c.gio, nho: moi, nho_cu: cu });
    for (const [d, x] of Object.entries(ngay)) if (k.ngay[d]) k.ngay[d] = x;
    await ghiKho({ ngay: k.ngay, ma: maCua(c.birth, c.gio, moi) });
  });
  return hang;
}

function bytes(b64: string) {
  const s = atob((b64 + "=".repeat((4 - (b64.length % 4)) % 4)).replace(/-/g, "+").replace(/_/g, "/"));
  return Uint8Array.from(s, (c) => c.charCodeAt(0));
}

async function layDiaChi(): Promise<string> {
  await navigator.serviceWorker.register("/sw.js");
  const reg = await navigator.serviceWorker.ready;
  const { khoa } = await fetch("/api/nhac/khoa").then((r) => r.json());
  const can = bytes(khoa);
  let sub = await reg.pushManager.getSubscription();
  const cu = sub?.options.applicationServerKey;
  if (sub && cu && new Uint8Array(cu).join() !== can.join()) { await sub.unsubscribe(); sub = null; }
  sub ??= await reg.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: can });
  return sub.endpoint;
}

/** Gọi sau khi người dùng đã cho phép thông báo. */
export async function batNhac(birth: Birth, gio: number) {
  const dia_chi = await layDiaChi();
  await napLoiNhac(birth, gio);
  await goi("bat", { dia_chi, phut: phutUtc(gio) });
  ghiCaiDat({ birth, gio, ghi: iso(new Date()) });
}

/** Người đang được nhắc vừa đổi bối cảnh hoặc sửa lại ngày giờ sinh (cu: hồ sơ trước khi sửa): viết lại lời nhắc cho đúng người. */
export async function capNhatNhac(birth: Birth, cu?: Birth) {
  const c = caiDat();
  if (!c || ![birth, cu].some((x) => x && nguoi(c.birth) === nguoi(x)) || JSON.stringify(c.birth) === JSON.stringify(birth)) return;
  ghiCaiDat({ ...c, birth });
  await napLoiNhac(birth, c.gio);
}

const diaChiCu = async () => (await (await navigator.serviceWorker?.getRegistration())?.pushManager.getSubscription()) ?? null;

export async function tatNhac() {
  const sub = await diaChiCu();
  if (sub) { await goi("tat", { dia_chi: sub.endpoint }); await sub.unsubscribe(); }
  await caches.delete("fortun-nhac");
  try { localStorage.removeItem(KEY); } catch {}
}

export async function thuNhac() {
  const sub = await diaChiCu();
  if (!sub) throw new Error("Máy này chưa bật nhắc");
  await goi("thu", { dia_chi: sub.endpoint });
}

/** Mỗi lần mở app: nạp thêm lời nhắc khi sắp hết, và báo lại địa chỉ mỗi ngày một lần phòng khi điện thoại đổi địa chỉ. */
export async function boSungNhac() {
  const c = caiDat();
  if (!c || !("serviceWorker" in navigator) || !("Notification" in window) || Notification.permission !== "granted") return;
  const k = await docKho();
  if (k?.ma !== maCua(c.birth, c.gio) || !k.ngay[sauNgay(CON_LAI)]) await napLoiNhac(c.birth, c.gio);
  if (c.ghi !== iso(new Date())) {
    await goi("bat", { dia_chi: await layDiaChi(), phut: phutUtc(c.gio) });
    ghiCaiDat({ ...c, ghi: iso(new Date()) });
  }
}
