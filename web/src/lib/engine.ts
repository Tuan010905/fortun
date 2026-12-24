/**
 * Bản không cần máy chủ (đưa lên Cloudflare): bộ tính Python của backend chạy trong một Web Worker nhờ Pyodide.
 * Gói /engine/<phiên bản>/ do scripts/dung_ban_tinh.py tạo. Ngày sinh không rời khỏi thiết bị.
 */
export const BAN_TINH = process.env.NEXT_PUBLIC_BAN_TINH === "1";
const GOC = `/engine/${process.env.NEXT_PUBLIC_ENGINE_V ?? "dev"}`;

class LoiTai extends Error {}
const CHUA_TAI = "Chưa tải được bộ tính. Bạn kiểm tra mạng rồi thử lại nhé.";

type Tra = { id: number; ket?: string; hong?: string };
let may: Worker | null = null;
let so = 0;
const cho = new Map<number, { ok: (s: string) => void; loi: (e: Error) => void }>();

function dung(e: Error) {
  cho.forEach((c) => c.loi(e));
  cho.clear();
  may?.terminate();
  may = null;                 // lần gọi sau sẽ tải lại từ đầu
}

/** Tải sẵn bộ tính để lúc bấm «Xem» khỏi phải chờ. */
export function khoiDong(): Worker {
  if (may) return may;
  may = new Worker(`${GOC}/worker.mjs`, { type: "module" });
  may.onmessage = (ev: MessageEvent<Tra>) => {
    const { id, ket, hong } = ev.data;
    if (hong !== undefined && id < 0) return dung(new LoiTai(CHUA_TAI));
    const c = cho.get(id);
    cho.delete(id);
    if (ket !== undefined) c?.ok(ket);
    else { console.error(hong); c?.loi(new Error("Có lỗi khi tính. Bạn thử lại nhé.")); }
  };
  may.onerror = () => dung(new LoiTai(CHUA_TAI));
  return may;
}

/** Mạng chập chờn hoặc vừa đăng bản mới thì tải hỏng: tự tải lại hai lần rồi mới báo lỗi. */
export async function goiMay<T>(path: string, body?: unknown): Promise<T> {
  for (const nghi of [2000, 5000]) {
    try { return await goiMotLan<T>(path, body); }
    catch (e) { if (!(e instanceof LoiTai)) throw e; }
    await new Promise((r) => setTimeout(r, nghi));
  }
  return goiMotLan<T>(path, body);
}

async function goiMotLan<T>(path: string, body?: unknown): Promise<T> {
  const w = khoiDong();
  const d = new Date();
  const homNay = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
  const id = ++so;
  const raw = await new Promise<string>((ok, loi) => {
    cho.set(id, { ok, loi });
    w.postMessage({ id, path, body: body === undefined ? "" : JSON.stringify(body), homNay });
  });
  const r = JSON.parse(raw) as { ok?: T; loi?: string };
  if (r.loi !== undefined) throw new Error(r.loi);
  return r.ok as T;
}
