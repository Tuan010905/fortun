/* Chạy bộ tính Python của ForTun trong trình duyệt. scripts/dung_ban_tinh.py chép tệp này vào /engine/<phiên bản>/. */
import { loadPyodide } from "./pyodide.mjs";

const goc = new URL("./", import.meta.url).href;
const san = (async () => {
  const goi = fetch(goc + "tuvi.zip").then((r) => { if (!r.ok) throw new Error("tuvi.zip " + r.status); return r.arrayBuffer(); });
  const py = await loadPyodide({ indexURL: goc });
  py.unpackArchive(await goi, "zip", { extractDir: "/home/pyodide" });
  return py.runPython("import sys; sys.path.insert(0, '/home/pyodide')\nfrom tuvi.ban_tinh import goi\ngoi");
})();
san.catch((e) => postMessage({ id: -1, hong: String(e) }));

onmessage = async ({ data: { id, path, body, homNay } }) => {
  let goi;
  try { goi = await san; } catch { return; }          // lỗi tải đã báo ở trên
  try { postMessage({ id, ket: goi(path, body, homNay) }); }
  catch (e) { postMessage({ id, hong: String(e) }); }
};
