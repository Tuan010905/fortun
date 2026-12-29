/** node --test moitra.test.mjs — lời mời ly trà chỉ tự hiện khi khách lướt đủ lâu và đang rảnh tay. */
import assert from "node:assert/strict";
import { test } from "node:test";
import { DU_GIAY, congThem, dangLuot, nenMoi } from "./src/lib/moitra.ts";

const ranh = { giay: DU_GIAY, nghi: 2000, go: 60_000, hien: true, ban: false };

test("đủ 5 phút và rảnh tay thì mời", () => {
  assert.equal(DU_GIAY, 300);
  assert.equal(nenMoi(ranh), true);
  assert.equal(nenMoi({ ...ranh, giay: 299 }), false);
});

test("đang chạm, đang gõ, trang bị che hoặc đã rời máy thì chờ", () => {
  for (const x of [{ nghi: 200 }, { go: 5000 }, { ban: true }, { hien: false }, { nghi: 61_000 }]) assert.equal(nenMoi({ ...ranh, ...x }), false, JSON.stringify(x));
});

test("lúc rời máy không được tính là đang lướt", () => {
  assert.equal(dangLuot({ nghi: 30_000, hien: true }), true);
  assert.equal(dangLuot({ nghi: 90_000, hien: true }), false);
  assert.equal(dangLuot({ nghi: 0, hien: false }), false);
});

test("nhịp thưa vẫn tính đủ, máy ngủ dậy không tính cả giấc ngủ", () => {
  assert.equal(congThem(1000, 2000), 1000);
  assert.equal(congThem(1000, 4500), 3500);
  assert.equal(congThem(0, 3 * 3600_000), 5000);
  assert.equal(congThem(5000, 1000), 0);              // đồng hồ máy bị chỉnh lùi
});
