/* Chạy bộ tính Python của ForTun trong trình duyệt. scripts/dung_ban_tinh.py chép tệp này vào /engine/<phiên bản>/. */
import { loadPyodide } from "./pyodide.mjs";

const goc = new URL("./", import.meta.url).href;
let sao = null;              // bảng thiên văn và múi giờ, chỉ tải khi mở Bản đồ sao
const san = (async () => {
  const goi = fetch(goc + "tuvi.zip").then((r) => { if (!r.ok) throw new Error("tuvi.zip " + r.status); return r.arrayBuffer(); });
  const py = await loadPyodide({ indexURL: goc });
  py.unpackArchive(await goi, "zip", { extractDir: "/home/pyodide" });
  return { py, goi: py.runPython("import sys; sys.path.insert(0, '/home/pyodide')\nfrom tuvi.ban_tinh import goi\ngoi") };
})();
san.catch((e) => postMessage({ id: -1, hong: String(e) }));

async function napSao(py) {
  const r = await fetch(goc + "sao.zip");
  if (!r.ok) throw new Error("sao.zip " + r.status);
  py.unpackArchive(await r.arrayBuffer(), "zip", { extractDir: "/home/pyodide" });
  py.runPython("import importlib; importlib.invalidate_caches()");
}

onmessage = async ({ data: { id, path, body, homNay } }) => {
  let may;
  try { may = await san; } catch { return; }          // lỗi tải đã báo ở trên
  try {
    if (path === "/api/ban-do-sao") await (sao ??= napSao(may.py).catch((e) => { sao = null; throw e; }));
    postMessage({ id, ket: may.goi(path, body, homNay) });
  }
  catch (e) { postMessage({ id, hong: String(e) }); }
};
