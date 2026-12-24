/**
 * Máy hẹn giờ của bản không máy chủ (Cloudflare Worker + D1, gói miễn phí).
 * Chỉ giữ địa chỉ nhận thông báo và giờ nhắc. Lời nhắc tính sẵn trên điện thoại (lib/nhac.ts), nên ở đây chỉ gửi một
 * tín hiệu rỗng; sw.js nhận được thì tự lấy lời nhắc của hôm nay ra hiện.
 * Giới hạn miễn phí: 10 ms CPU và 50 lượt gọi ra ngoài mỗi lần chạy → mỗi 5 phút gửi tối đa 40 máy.
 */
const DICH_VU = ["push.apple.com", "fcm.googleapis.com", "push.services.mozilla.com", "notify.windows.com"];
const MOI_LUOT = 40, GUI_BU = 180, TOI_DA = 5000, BO_SAU = 60;      // GUI_BU: trễ quá 3 giờ thì bỏ, đợi hôm sau

const b64 = (b) => btoa(String.fromCharCode(...new Uint8Array(b))).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
const chu = (o) => b64(new TextEncoder().encode(JSON.stringify(o)));
const tra = (o, status = 200) => Response.json(o, { status, headers: { "Cache-Control": "no-store" } });
const phutNay = () => Math.floor(Date.now() / 60000);

/** Chỉ nhận địa chỉ của dịch vụ đẩy chính thức, để không ai mượn máy hẹn giờ gọi sang nơi khác. */
export function diaChiDung(s) {
  if (typeof s !== "string" || s.length > 1000) return false;
  try {
    const u = new URL(s);
    return u.protocol === "https:" && !u.port && !u.username && DICH_VU.some((h) => u.hostname === h || u.hostname.endsWith("." + h));
  } catch { return false; }
}

async function chuKy(env, goc, dem) {
  if (!dem.has(goc)) {
    dem.set(goc, (async () => {
      const k = await crypto.subtle.importKey("jwk", JSON.parse(env.VAPID_JWK), { name: "ECDSA", namedCurve: "P-256" }, false, ["sign"]);
      const than = `${chu({ typ: "JWT", alg: "ES256" })}.${chu({ aud: goc, exp: Math.floor(Date.now() / 1000) + 12 * 3600, sub: env.LIEN_HE })}`;
      return `${than}.${b64(await crypto.subtle.sign({ name: "ECDSA", hash: "SHA-256" }, k, new TextEncoder().encode(than)))}`;
    })());
  }
  return dem.get(goc);
}

/** Trả mã trạng thái của dịch vụ đẩy; 0 nếu không gọi được. */
async function gui(env, diaChi, dem) {
  try {
    const jwt = await chuKy(env, new URL(diaChi).origin, dem);
    const r = await fetch(diaChi, { method: "POST", redirect: "manual", signal: AbortSignal.timeout(10000),
      headers: { TTL: "10800", Urgency: "high", "Content-Length": "0", Authorization: `vapid t=${jwt}, k=${env.VAPID_KHOA}` } });
    await r.body?.cancel();
    return r.status;
  } catch (e) { console.error("không gửi được", String(e)); return 0; }
}

export async function denGio(env, nay = phutNay()) {
  const { results } = await env.DB.prepare(
    `SELECT dia_chi FROM nhac WHERE ((?1 - phut) % 1440 + 1440) % 1440 < ${GUI_BU}
       AND gui_luc < ?1 - ((?1 - phut) % 1440 + 1440) % 1440 ORDER BY loi LIMIT ${MOI_LUOT}`).bind(nay).all();
  if (!results.length) return 0;
  const dem = new Map();
  const ma = await Promise.all(results.map((r) => gui(env, r.dia_chi, dem)));
  await env.DB.batch(results.map((r, i) => {
    if (ma[i] >= 200 && ma[i] < 300) return env.DB.prepare("UPDATE nhac SET gui_luc = ?2, loi = 0 WHERE dia_chi = ?1").bind(r.dia_chi, nay);
    if (ma[i] === 404 || ma[i] === 410) return env.DB.prepare("DELETE FROM nhac WHERE dia_chi = ?1").bind(r.dia_chi);
    return env.DB.prepare("UPDATE nhac SET loi = loi + 1 WHERE dia_chi = ?1").bind(r.dia_chi);
  }));
  await env.DB.prepare("DELETE FROM nhac WHERE loi >= ?1").bind(BO_SAU).run();
  const hong = ma.filter((m) => m < 200 || m >= 300);
  if (hong.length) console.warn("nhắc lỗi", hong.join(","));
  return ma.length;
}

async function api(request, env, duong) {
  if (request.method === "GET" && duong === "/api/nhac/khoa") return tra({ khoa: env.VAPID_KHOA });
  if (request.method !== "POST") return tra({ loi: "Không có trang này" }, 404);
  if (Number(request.headers.get("Content-Length") || 0) > 4000) return tra({ loi: "Dữ liệu quá lớn" }, 413);
  const b = await request.json().catch(() => null);
  if (!diaChiDung(b?.dia_chi)) return tra({ loi: "Địa chỉ nhận thông báo không hợp lệ" }, 400);
  const co = await env.DB.prepare("SELECT phut, thu_luc FROM nhac WHERE dia_chi = ?1").bind(b.dia_chi).first();

  if (duong === "/api/nhac/bat") {
    if (!Number.isInteger(b.phut) || b.phut < 0 || b.phut > 1439) return tra({ loi: "Giờ nhắc không hợp lệ" }, 400);
    if (co?.phut === b.phut) return tra({ bat: true });
    if (!co && (await env.DB.prepare("SELECT COUNT(*) AS n FROM nhac").first()).n >= TOI_DA) return tra({ loi: "Đã đủ số người nhận nhắc" }, 503);
    // gui_luc = bây giờ: vừa bật lúc 8h cho giờ 7h thì sáng mai mới nhắc
    await env.DB.prepare("INSERT INTO nhac (dia_chi, phut, gui_luc) VALUES (?1, ?2, ?3) ON CONFLICT(dia_chi) DO UPDATE SET phut = ?2, gui_luc = ?3, loi = 0")
      .bind(b.dia_chi, b.phut, phutNay()).run();
    return tra({ bat: true });
  }
  if (duong === "/api/nhac/tat") {
    await env.DB.prepare("DELETE FROM nhac WHERE dia_chi = ?1").bind(b.dia_chi).run();
    return tra({ bat: false });
  }
  if (duong === "/api/nhac/thu") {
    if (!co) return tra({ loi: "Máy này chưa bật nhắc" }, 404);
    if (co.thu_luc >= phutNay()) return tra({ loi: "Vừa gửi thử rồi, bạn đợi một phút nhé" }, 429);
    await env.DB.prepare("UPDATE nhac SET thu_luc = ?2 WHERE dia_chi = ?1").bind(b.dia_chi, phutNay()).run();
    const ma = await gui(env, b.dia_chi, new Map());
    return ma >= 200 && ma < 300 ? tra({ gui: true }) : tra({ loi: `Chưa gửi được (mã ${ma}). Bạn tắt nhắc rồi bật lại nhé.` }, 502);
  }
  return tra({ loi: "Không có trang này" }, 404);
}

export default {
  async fetch(request, env) {
    const duong = new URL(request.url).pathname;
    if (!duong.startsWith("/api/")) return env.ASSETS.fetch(request);
    try { return await api(request, env, duong); } catch (e) { console.error(e); return tra({ loi: "Máy hẹn giờ đang lỗi, bạn thử lại sau nhé" }, 500); }
  },
  async scheduled(_c, env) { await denGio(env); },
};
