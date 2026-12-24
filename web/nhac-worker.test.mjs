/** node --test nhac-worker.test.mjs — máy hẹn giờ với kho thật (SQLite) và dịch vụ đẩy giả. */
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { DatabaseSync } from "node:sqlite";
import { test } from "node:test";
import w, { denGio, diaChiDung } from "./nhac-worker.mjs";

const cap = await crypto.subtle.generateKey({ name: "ECDSA", namedCurve: "P-256" }, true, ["sign", "verify"]);
function moi() {
  const db = new DatabaseSync(":memory:");
  db.exec(readFileSync(new URL("./nhac-d1/0001_nhac.sql", import.meta.url), "utf8"));
  const lenh = (sql) => {
    let v = {};
    const s = db.prepare(sql);
    const o = { bind: (...a) => { v = Object.fromEntries(a.map((x, i) => [`?${i + 1}`, x])); return o; },
      all: async () => ({ results: s.all(v) }), first: async () => s.get(v) ?? null, run: async () => s.run(v) };
    return o;
  };
  return { db, DB: { prepare: lenh, batch: (ds) => Promise.all(ds.map((d) => d.run())) } };
}
const env = async () => ({ ...moi(), VAPID_JWK: JSON.stringify(await crypto.subtle.exportKey("jwk", cap.privateKey)), VAPID_KHOA: "K", LIEN_HE: "https://x.y" });
const goi = (e, viec, b) => w.fetch(new Request(`https://a.b/api/nhac/${viec}`, { method: "POST", body: JSON.stringify(b) }), e);
const A = "https://web.push.apple.com/aaa", B = "https://fcm.googleapis.com/fcm/send/bbb";
const NGAY = 1440, MOC = 20000 * NGAY;      // 0h UTC một ngày bất kỳ

test("chỉ nhận dịch vụ đẩy chính thức", () => {
  assert.ok(diaChiDung(A) && diaChiDung(B));
  for (const x of ["http://web.push.apple.com/a", "https://evil.com/push.apple.com", "https://xpush.apple.com.evil.com/", "https://evilpush.apple.com/", "https://u:p@web.push.apple.com/", "https://web.push.apple.com:8443/", 5, null]) assert.ok(!diaChiDung(x), String(x));
});

test("đăng ký, đổi giờ, tắt", async () => {
  const e = await env();
  assert.equal((await goi(e, "bat", { dia_chi: "https://evil.com", phut: 0 })).status, 400);
  assert.equal((await goi(e, "bat", { dia_chi: A, phut: 1440 })).status, 400);
  assert.equal((await goi(e, "bat", { dia_chi: A, phut: 0 })).status, 200);
  assert.equal((await goi(e, "bat", { dia_chi: A, phut: 60 })).status, 200);
  assert.equal(e.db.prepare("SELECT phut FROM nhac").all().length, 1);
  await goi(e, "tat", { dia_chi: A });
  assert.equal(e.db.prepare("SELECT * FROM nhac").all().length, 0);
  assert.equal((await goi(e, "thu", { dia_chi: A })).status, 404);
});

test("mỗi ngày đúng một lần, gửi bù khi lỗi, xóa địa chỉ đã hủy", async (t) => {
  const e = await env();
  const them = e.db.prepare("INSERT INTO nhac (dia_chi, phut, gui_luc) VALUES (?, ?, ?)");
  them.run(A, 0, MOC - 300);                 // 7h Việt Nam = phút 0 UTC
  them.run(B, 1380, MOC - 300);              // 6h Việt Nam = 23h UTC hôm trước
  const da = [];
  let ma = 201;
  t.mock.method(globalThis, "fetch", async (u, o) => { da.push([u, o]); return new Response(null, { status: ma }); });
  assert.equal(await denGio(e, MOC - 61), 0);
  assert.equal(await denGio(e, MOC - 60), 1); assert.equal(da.at(-1)[0], B);
  assert.equal(await denGio(e, MOC - 5), 0);
  ma = 500; assert.equal(await denGio(e, MOC), 1); assert.equal(da.at(-1)[0], A);
  ma = 201; assert.equal(await denGio(e, MOC + 5), 1);      // lần trước hỏng nên gửi lại
  for (let p = 10; p < 1380; p += 5) assert.equal(await denGio(e, MOC + p), 0);
  ma = 410; assert.equal(await denGio(e, MOC + 1380), 1);
  assert.deepEqual(e.db.prepare("SELECT dia_chi FROM nhac").all().map((r) => r.dia_chi), [A]);
  ma = 201; assert.equal(await denGio(e, MOC + NGAY + 181), 0);      // trễ quá 3 giờ thì thôi
  const [u, o] = da[0], [, tk] = o.headers.Authorization.match(/^vapid t=(.+), k=K$/), [h, p, s] = tk.split(".");
  assert.equal(JSON.parse(Buffer.from(p, "base64url")).aud, new URL(u).origin);
  assert.ok(await crypto.subtle.verify({ name: "ECDSA", hash: "SHA-256" }, cap.publicKey, Buffer.from(s, "base64url"), Buffer.from(`${h}.${p}`)));
});

test("vừa bật sau giờ nhắc thì sáng mai mới nhắc", async (t) => {
  const e = await env();
  t.mock.method(globalThis, "fetch", async () => new Response(null, { status: 201 }));
  const nay = Math.floor(Date.now() / 60000);
  await goi(e, "bat", { dia_chi: A, phut: (nay - 30) % 1440 });
  assert.equal(await denGio(e, nay + 1), 0);
  assert.equal(await denGio(e, nay - 30 + 1440), 1);
});

test("không quá 40 máy mỗi lượt", async (t) => {
  const e = await env();
  t.mock.method(globalThis, "fetch", async () => new Response(null, { status: 201 }));
  for (let i = 0; i < 90; i++) e.db.prepare("INSERT INTO nhac (dia_chi, phut, gui_luc) VALUES (?, 0, 0)").run(A + i);
  assert.deepEqual([await denGio(e, MOC), await denGio(e, MOC + 5), await denGio(e, MOC + 10), await denGio(e, MOC + 15)], [40, 40, 10, 0]);
});
