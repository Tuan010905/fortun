/** node --test sw.test.mjs — tín hiệu rỗng thì hiện đúng lời nhắc của hôm nay. */
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import vm from "node:vm";

async function nhan(kho, data = null) {
  const nghe = {}, hien = [];
  const self = { addEventListener: (k, f) => { nghe[k] = f; }, registration: { showNotification: async (t, o) => hien.push({ t, ...o }) } };
  const caches = { open: async () => ({ match: async () => kho && { json: async () => kho } }) };
  vm.runInNewContext(readFileSync(new URL("./public/sw.js", import.meta.url), "utf8"), { self, caches, Date, URL });
  let doi;
  nghe.push({ data, waitUntil: (p) => { doi = p; } });
  await doi;
  assert.equal(hien.length, 1);      // iPhone thu hồi quyền nếu nhận tín hiệu mà không hiện gì
  return hien[0];
}
const d = new Date(), nay = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;

test("có lời nhắc của hôm nay", async () => {
  const n = await nhan({ ngay: { [nay]: { title: "An", body: "Vận 60" }, "2000-01-01": { title: "x" } } });
  assert.equal(n.t, "An"); assert.equal(n.body, "Vận 60");
});
test("hết lời nhắc hoặc chưa có kho thì hiện câu chung", async () => {
  for (const k of [undefined, { ngay: {} }, {}]) assert.match((await nhan(k)).body, /Mở ForTun/);
});
test("bản đầy đủ vẫn dùng nội dung gửi kèm", async () => {
  assert.equal((await nhan(undefined, { json: () => ({ title: "T", body: "B" }) })).body, "B");
});
