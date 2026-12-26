"use client";

import { useEffect, useMemo, useState } from "react";
import { api, Birth, Natal, NatalPlace } from "@/lib/api";
import { BAN_TINH } from "@/lib/engine";
import { KeyFacts, Sources } from "./Section";

const T = "︎"; // buộc hiển thị ký hiệu dạng chữ, không thành emoji
const SIGN_GLYPH = "♈♉♊♋♌♍♎♏♐♑♒♓";
const EL_COLOR = ["var(--el-0)", "var(--el-1)", "var(--el-2)", "var(--el-3)"]; // Lửa, Đất, Khí, Nước (cung % 4)
const PLACE_KEY = "tuvi.noi_sinh";
const DIGNITY: Record<string, string> = { nha: "Cung nhà", vuong: "Vượng", ham: "Hãm", tu: "Tù" };

/** Nơi sinh đã chọn trên máy này; null = chưa chọn. Không tự điền Hà Nội: người sinh nơi khác sẽ nhận sai Cung Mọc và 12 nhà mà không biết. */
function loadPlace(): Partial<NatalPlace> | null {
  try { return JSON.parse(localStorage.getItem(PLACE_KEY) || "null"); } catch { return null; }
}
function savePlace(p: Partial<NatalPlace>) {
  try { localStorage.setItem(PLACE_KEY, JSON.stringify(p)); } catch { /* bỏ qua */ }
}

/** Vòng tròn bản đồ sao: Cung Mọc ở bên trái (9 giờ), kinh độ tăng ngược chiều kim đồng hồ. */
function Wheel({ d }: { d: Natal }) {
  const S = 440, c = S / 2, R1 = 212, R2 = 180, R3 = 92;
  const asc = d.points.asc.lon;
  const pt = (lon: number, r: number) => {
    const a = ((180 + lon - asc) * Math.PI) / 180;
    return [c + r * Math.cos(a), c - r * Math.sin(a)];
  };
  // dàn hành tinh để không chồng ký hiệu (cách nhau tối thiểu 7°)
  const placed = useMemo(() => {
    const list = d.bodies.filter((b) => b.key !== "south_node").map((b) => ({ ...b, show: b.lon }))
      .sort((a, b) => a.lon - b.lon);
    // bắt đầu từ sau khoảng trống lớn nhất trên vòng → không bị đẩy vòng qua đầu danh sách
    let best = 0, bestGap = -1;
    for (let i = 0; i < list.length; i++) {
      const gap = (list[i].lon - list[(i - 1 + list.length) % list.length].lon + 360) % 360;
      if (gap > bestGap) { bestGap = gap; best = i; }
    }
    const ring = [...list.slice(best), ...list.slice(0, best)];
    for (let i = 1; i < ring.length; i++) {
      // khoảng cách có dấu: âm nghĩa là ký hiệu trước đã bị đẩy vượt qua ký hiệu này
      const gap = ((ring[i].show - ring[i - 1].show + 540) % 360) - 180;
      if (gap < 7) ring[i].show = ring[i - 1].show + 7;
    }
    return ring;
  }, [d]);
  const posOf: Record<string, number> = { ...Object.fromEntries(placed.map((b) => [b.key, b.lon])), asc, mc: d.points.mc.lon };
  const aspLines = d.aspects.filter((a) => posOf[a.a] !== undefined && posOf[a.b] !== undefined);

  return (
    <svg viewBox={`-12 -4 ${S + 24} ${S + 8}`} className="w-full max-w-[460px] mx-auto" role="img" aria-label="Vòng tròn bản đồ sao">
      <circle cx={c} cy={c} r={R1} fill="var(--surface)" stroke="var(--line)" />
      <circle cx={c} cy={c} r={R2} fill="none" stroke="var(--line)" />
      <circle cx={c} cy={c} r={R3} fill="var(--surface-2)" stroke="var(--line)" />
      {/* 12 cung */}
      {Array.from({ length: 12 }, (_, i) => {
        const [x1, y1] = pt(i * 30, R2), [x2, y2] = pt(i * 30, R1);
        const [gx, gy] = pt(i * 30 + 15, (R1 + R2) / 2);
        return (
          <g key={i}>
            <line x1={x1} y1={y1} x2={x2} y2={y2} stroke="var(--line)" />
            <text x={gx} y={gy} fontSize="17" textAnchor="middle" dominantBaseline="central" fill={EL_COLOR[i % 4]}>{SIGN_GLYPH[i] + T}</text>
          </g>
        );
      })}
      {/* đỉnh nhà */}
      {d.cusps.map((cu, i) => {
        const angular = i % 3 === 0;
        const [x1, y1] = pt(cu.lon, R3), [x2, y2] = pt(cu.lon, R2);
        const next = d.cusps[(i + 1) % 12].lon;
        const mid = cu.lon + (((next - cu.lon + 360) % 360) / 2);
        const [nx, ny] = pt(mid, R3 + 11);
        return (
          <g key={i}>
            <line x1={x1} y1={y1} x2={x2} y2={y2} stroke={angular ? "var(--ink)" : "var(--line)"} strokeWidth={angular ? 1.6 : 1} />
            <text x={nx} y={ny} fontSize="10" textAnchor="middle" dominantBaseline="central" fill="var(--muted)">{cu.nha}</text>
          </g>
        );
      })}
      {/* đường góc chiếu */}
      {aspLines.map((a, i) => {
        const [x1, y1] = pt(posOf[a.a], R3 - 4), [x2, y2] = pt(posOf[a.b], R3 - 4);
        const col = a.tinh > 0 ? "var(--good)" : a.tinh < 0 ? "var(--bad)" : "var(--gold)";
        return <line key={i} x1={x1} y1={y1} x2={x2} y2={y2} stroke={col} strokeWidth={a.chinh_xac ? 1.4 : 0.8} opacity={0.75} />;
      })}
      {/* hành tinh */}
      {placed.map((b) => {
        const [tx, ty] = pt(b.lon, R2), [tx2, ty2] = pt(b.lon, R2 - 6);
        const [gx, gy] = pt(b.show, R2 - 22);
        return (
          <g key={b.key}>
            <line x1={tx} y1={ty} x2={tx2} y2={ty2} stroke="var(--ink)" />
            <text x={gx} y={gy} fontSize="15" textAnchor="middle" dominantBaseline="central" fill="var(--ink)">
              {b.ky_hieu + T}<title>{`${b.ten} ${b.cung_ten} ${b.do}${b.nghich_hanh && !["sun", "moon", "node"].includes(b.key) ? " (nghịch hành)" : ""}`}</title>
            </text>
          </g>
        );
      })}
      {/* trục ASC / MC */}
      {(["asc", "mc"] as const).map((k) => {
        const [x, y] = pt(d.points[k].lon, R1 + 0);
        return <text key={k} x={x} y={y} fontSize="11" fontWeight="bold" textAnchor="middle" dominantBaseline="central"
          fill="var(--accent)" style={{ paintOrder: "stroke" }} stroke="var(--surface)" strokeWidth={3}>{k === "asc" ? "ASC" : "MC"}</text>;
      })}
    </svg>
  );
}

export default function BanDoSao({ birth }: { birth: Birth }) {
  const [places, setPlaces] = useState<NatalPlace[]>([]);
  const [place, setPlace] = useState<Partial<NatalPlace> | null | undefined>(undefined);   // undefined: chưa đọc máy, null: chưa chọn
  const [houses, setHouses] = useState("placidus");
  const [d, setD] = useState<Natal | null>(null);
  const [err, setErr] = useState("");
  const [manual, setManual] = useState(false);
  const [allAsp, setAllAsp] = useState(false);

  useEffect(() => {
    api.natalPlaces().then((r) => setPlaces(r.places)).catch(() => {});
    const p = loadPlace();
    setPlace(p);
    setManual(!!p && !p.id);
  }, []);
  useEffect(() => {
    if (!place) return;
    let alive = true;
    setErr("");
    api.natal(birth, place, houses).then((r) => { if (alive) setD(r); }).catch((e) => alive && setErr(e.message));
    return () => { alive = false; };
  }, [birth, place, houses]);

  const choose = (p: Partial<NatalPlace>) => { setPlace(p); savePlace(p); };
  const goc = d?.aspects.filter((a) => a.nhom !== "the_he") ?? [];      // góc nói được điều riêng về người xem
  const chung = d?.aspects.filter((a) => a.nhom === "the_he") ?? [];    // góc cả lứa sinh cùng thời đều có
  const offTxt = (o: number) => `UTC${o >= 0 ? "+" : "−"}${Math.floor(Math.abs(o))}${Math.abs(o) % 1 ? ":" + String(Math.round((Math.abs(o) % 1) * 60)).padStart(2, "0") : ""}`;

  return (
    <div className="grid grid-cols-[minmax(0,1fr)] gap-4">
      <div className="card p-5 grid gap-3">
        <div>
          <h3 className="font-serif font-bold text-lg">Nơi sinh</h3>
          <p className="text-xs text-muted">Bản đồ sao cần đúng <b>giờ phút</b> và <b>nơi sinh</b> — sai 4 phút giờ sinh có thể đổi Cung Mọc khoảng 1°.</p>
        </div>
        {place === null && !manual && (
          <p className="rounded-lg bg-gold-soft p-3 text-sm" role="status"><b>Chọn nơi sinh để xem bản đồ sao của bạn.</b> Cung Mọc và 12 nhà
            tính theo nơi sinh. Sinh ở TP.HCM mà tính theo Hà Nội thì cứ 5 người có 1 người sai Cung Mọc.</p>
        )}
        <div className="grid sm:grid-cols-[1fr_auto] gap-2 items-end">
          <label className="grid gap-1 text-sm">
            <span className="text-muted text-xs">Nơi sinh</span>
            <select className="input" value={manual ? "__manual" : place?.id ?? ""}
              onChange={(e) => {
                if (e.target.value === "__manual") { setManual(true); return; }
                setManual(false);
                choose({ id: e.target.value });
              }}>
              {!place?.id && <option value="" disabled>Chọn tỉnh, thành nơi bạn sinh…</option>}
              {["Việt Nam", "Nước ngoài"].map((g) => (
                <optgroup key={g} label={g}>
                  {places.filter((p) => p.nhom === g).map((p) => <option key={p.id!} value={p.id!}>{p.ten}</option>)}
                </optgroup>
              ))}
              <option value="__manual">Nơi khác — tự nhập tọa độ…</option>
            </select>
          </label>
          <label className="grid gap-1 text-sm">
            <span className="text-muted text-xs">Hệ nhà</span>
            <select className="input" value={houses} onChange={(e) => setHouses(e.target.value)}>
              <option value="placidus">Placidus (phổ biến)</option>
              <option value="whole">Toàn cung (cổ điển)</option>
              <option value="equal">Đều</option>
            </select>
          </label>
        </div>
        {manual && (
          <form className="grid grid-cols-2 sm:grid-cols-4 gap-2 text-sm" onSubmit={(e) => {
            e.preventDefault();
            const f = new FormData(e.currentTarget);
            choose({ id: null, ten: String(f.get("ten") || "Tọa độ tự nhập"), lat: Number(f.get("lat")), lon: Number(f.get("lon")),
              tz: String(f.get("tz") || "Asia/Ho_Chi_Minh") });
          }}>
            <input className="input" name="ten" placeholder="Tên nơi sinh" defaultValue={place?.ten ?? ""} />
            <input className="input" name="lat" type="number" step="0.001" min={-89.9} max={89.9} required placeholder="Vĩ độ (Bắc +)" defaultValue={place?.lat ?? ""} />
            <input className="input" name="lon" type="number" step="0.001" min={-180} max={180} required placeholder="Kinh độ (Đông +)" defaultValue={place?.lon ?? ""} />
            <input className="input" name="tz" placeholder="Múi giờ, vd Asia/Ho_Chi_Minh hoặc +07:00" defaultValue={place?.tz ?? "Asia/Ho_Chi_Minh"} />
            <button className="btn col-span-2 sm:col-span-4 justify-self-start" type="submit">Tính theo tọa độ này</button>
          </form>
        )}
        {d && (
          <p className="text-xs text-muted">
            Sinh {d.gio_dia_phuong.slice(11, 16)} ngày {d.gio_dia_phuong.slice(0, 10).split("-").reverse().join("/")} giờ địa phương tại {d.noi_sinh.ten}
            {" "}({d.lat.toFixed(2)}°, {d.lon.toFixed(2)}°) · múi giờ lúc đó <b>{offTxt(d.offset)}</b> → {d.utc.slice(11, 16)} giờ quốc tế (UTC).
            {" "}Múi giờ Việt Nam theo lịch sử thật (vd Sài Gòn 1960–1975 dùng UTC+8). Nếu bạn biết chắc nơi sinh dùng múi giờ khác, chọn
            {" "}«Nơi khác — tự nhập tọa độ» và nhập múi giờ dạng +07:00.
          </p>
        )}
        {place && !d && !err && <p className="text-sm text-muted" role="status">Đang tính…{BAN_TINH && " Lần đầu cần tải thêm hơn 1 MB dữ liệu thiên văn."}</p>}
        {err && <p className="text-bad text-sm">{err}</p>}
      </div>

      {d && (
        <>
          <KeyFacts facts={[
            ...d.bodies.filter((b) => b.key === "sun" || b.key === "moon").map((b) => ({
              label: b.ten, value: `${b.cung_ten}`, note: `${b.do} · nhà ${b.nha}` })),
            { label: "Cung Mọc", value: d.points.asc.cung_ten, note: d.points.asc.do },
            { label: "Thiên đỉnh (MC)", value: d.points.mc.cung_ten, note: d.points.mc.do },
          ]} />
          <div className="card p-5 grid gap-4 grid-cols-[minmax(0,1fr)] lg:grid-cols-[minmax(0,1fr)_minmax(0,1fr)] items-start">
            <Wheel d={d} />
            <div className="grid gap-1 text-sm">
              <table className="w-full text-sm">
                <tbody>
                  {d.bodies.map((b) => (
                    <tr key={b.key} className="border-b border-line">
                      <td className="py-1 pr-2 w-6 text-lg">{b.ky_hieu + T}</td>
                      <td className="pr-2">{b.ten}</td>
                      <td className="pr-2">{SIGN_GLYPH[b.cung] + T} {b.cung_ten} <span className="whitespace-nowrap">{b.do}</span></td>
                      <td className="pr-2 text-muted whitespace-nowrap">nhà {b.nha}</td>
                      <td className="text-bad text-xs">{b.nghich_hanh && !["sun", "moon", "node", "south_node"].includes(b.key) ? "R" : ""}</td>
                    </tr>
                  ))}
                  {(["asc", "mc"] as const).map((k) => (
                    <tr key={k} className="border-b border-line font-semibold">
                      <td className="py-1 pr-2 text-xs">{k === "asc" ? "AC" : "MC"}</td>
                      <td className="pr-2">{d.points[k].ten}</td>
                      <td className="pr-2 whitespace-nowrap" colSpan={3}>{SIGN_GLYPH[d.points[k].cung] + T} {d.points[k].cung_ten} {d.points[k].do}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
              <p className="text-xs text-muted">R = nghịch hành (nhìn từ Trái Đất, hành tinh như đi lùi). Đường xanh: góc chiếu hài hòa; đỏ: căng thẳng; vàng: hợp.
                Hệ nhà: {d.he_nha === "placidus" ? "Placidus" : d.he_nha === "whole" ? "Toàn cung" : d.he_nha === "equal" ? "Đều" : "Porphyry"}.</p>
              {d.ghi_chu_nha && <p className="text-xs text-bad">{d.ghi_chu_nha}</p>}
            </div>
          </div>

          <div className="card p-5 grid gap-3">
            <h3 className="font-serif font-bold text-lg">Bộ ba quan trọng nhất</h3>
            {d.big3.map((b) => (
              <div key={b.key} className="rounded-lg border-l-4 border-gold bg-gold-soft p-3 text-sm">
                <div className="font-semibold">{b.tieu_de}</div>
                <div className="leading-relaxed">{b.y}</div>
              </div>
            ))}
          </div>

          <div className="card p-5 grid gap-3">
            <h3 className="font-serif font-bold text-lg">Nhìn tổng thể</h3>
            <div className="grid sm:grid-cols-2 gap-3 text-sm">
              {[["Nguyên tố", d.elements], ["Thể thức", d.modes]].map(([label, arr]) => (
                <div key={label as string} className="grid gap-1">
                  <div className="text-xs text-muted">{label as string}</div>
                  {(arr as Natal["elements"]).map((e) => (
                    <div key={e.key} className="grid grid-cols-[5.5rem_1fr_2.5rem] items-center gap-2">
                      <span>{e.ten}</span>
                      <div className="h-2 rounded-full bg-surface-2"><div className="h-2 rounded-full" style={{ width: `${e.phan_tram}%`, background: "var(--gold)" }} /></div>
                      <span className="text-right tabular-nums text-xs">{e.phan_tram}%</span>
                    </div>
                  ))}
                </div>
              ))}
            </div>
            <ul className="text-sm grid gap-1.5 list-disc pl-5 leading-relaxed">{d.overview.map((o) => <li key={o}>{o}</li>)}</ul>
          </div>

          <div className="card p-5 grid gap-3">
            <h3 className="font-serif font-bold text-lg">Từng hành tinh</h3>
            {d.planets.map((p) => (
              <details key={p.key} className="rounded-lg border border-line p-3 text-sm" open={["sun", "moon"].includes(p.key)}>
                <summary className="cursor-pointer font-semibold">
                  <span className="text-lg mr-1">{p.ky_hieu + T}</span>{p.ten} ở {p.cung_ten} {p.do} · {p.nha_ten.split(" — ")[0]}
                  {p.pham_chat && <span className="ml-2 text-xs rounded-full border border-gold px-2">{DIGNITY[p.pham_chat]}</span>}
                  {p.nghich_hanh && <span className="ml-1 text-xs text-bad">nghịch hành</span>}
                </summary>
                <div className="grid gap-1.5 mt-2 leading-relaxed">
                  <p className="text-muted text-xs">{p.y_hanh_tinh}</p>
                  <p>{p.vi}</p>
                  <p>{p.nen}</p>
                  {p.pham_chat_txt && <p className="text-xs">Theo Ptolemy, {p.ten} {p.pham_chat_txt}.</p>}
                </div>
              </details>
            ))}
          </div>

          <div className="card p-5 grid gap-3">
            <h3 className="font-serif font-bold text-lg">Góc chiếu giữa các hành tinh</h3>
            <p className="text-xs text-muted">Hai hành tinh cách nhau 0°, 60°, 90°, 120° hoặc 180° thì sách coi là ảnh hưởng lẫn nhau, lệch càng ít càng rõ.
              Những góc riêng của bạn đứng trước.</p>
            {(allAsp ? goc : goc.slice(0, 8)).map((a, i) => (
              <div key={i} className="text-sm border-l-2 pl-3 leading-relaxed"
                style={{ borderColor: a.tinh > 0 ? "var(--good)" : a.tinh < 0 ? "var(--bad)" : "var(--gold)" }}>
                <div className="font-semibold">{a.a_kh + T} {a.a_ten} {a.ky_hieu + T} {a.ten} {a.b_kh + T} {a.b_ten}
                  <span className="font-normal text-muted text-xs"> · lệch {a.lech_txt}</span></div>
                <div>{a.y}</div>
              </div>
            ))}
            {goc.length > 8 && (
              <button type="button" className="btn-ghost justify-self-start" onClick={() => setAllAsp(!allAsp)}>
                {allAsp ? "Thu gọn" : `Xem đủ ${goc.length} góc chiếu`}
              </button>
            )}
            {chung.length > 0 && <p className="text-xs text-muted">Không kể {chung.map((a) => `${a.a_ten} – ${a.b_ten}`).join(", ")}: góc giữa các sao chậm này kéo dài nhiều năm, gần như cả lứa sinh cùng thời đều có nên không nói riêng điều gì về bạn.</p>}
          </div>

          <details className="card p-5">
            <summary className="cursor-pointer font-serif font-bold">12 nhà và độ chính xác</summary>
            <div className="grid sm:grid-cols-2 gap-x-6 gap-y-1 mt-3 text-sm">
              {d.cusps.map((cu) => (
                <div key={cu.nha} className="flex justify-between gap-2 border-b border-line py-1">
                  <span><b>Nhà {cu.nha}</b> <span className="text-muted text-xs">{d.nha_y[cu.nha - 1]}</span></span>
                  <span className="whitespace-nowrap">{cu.cung_ten} {cu.do}</span>
                </div>
              ))}
            </div>
            <p className="text-xs text-muted mt-3">
              Tính toán: {d.nguon.tinh_toan}. Vị trí hành tinh khớp NASA JPL Horizons dưới 1 giây cung (từ 1950 trở đi; khi hành tinh nằm sát sau Mặt Trời có thể lệch vài giây cung);
              Cung Mọc, Thiên đỉnh và đỉnh nhà khớp Swiss Ephemeris dưới 5 giây cung. Hoàng đạo nhiệt đới, nút Mặt Trăng «thật».
              {" "}Cổ điển: {d.nguon.co_dien}. {d.nguon.hien_dai}.
            </p>
          </details>
          <Sources method="Vị trí hành tinh tính từ lịch thiên văn NASA JPL DE440s, hoàng đạo nhiệt đới, tọa độ biểu kiến của ngày sinh; Cung Mọc và 12 nhà tính từ giờ sao địa phương."
            items={[
              `Tính toán: ${d.nguon.tinh_toan}. Khớp NASA JPL Horizons dưới 1″ (từ 1950; vài giây cung khi hành tinh sát sau Mặt Trời); Cung Mọc, đỉnh nhà khớp Swiss Ephemeris dưới 5″.`,
              `Ý nghĩa cổ điển: ${d.nguon.co_dien}.`,
              `Diễn giải hiện đại: ${d.nguon.hien_dai}.`,
              "Múi giờ Việt Nam theo lịch sử thật (CSDL IANA, miền Bắc +7 từ 1955).",
            ]} />
        </>
      )}
    </div>
  );
}
