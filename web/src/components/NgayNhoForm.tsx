"use client";
/** Ghi hoặc sửa một ngày cần nhớ. Bộ tính kiểm tra và cho xem trước lần tới ngay trong lúc nhập. */
import { useEffect, useRef, useState } from "react";
import { api, SapToi } from "@/lib/api";
import { NgayNho } from "@/lib/nha";
import { fmt, iso } from "@/lib/ngay";
import { Chips } from "./BirthForm";

type Loai = NgayNho["loai"];
const LOAI: [Loai, string][] = [["gio", "Giỗ"], ["sinh_nhat", "Sinh nhật"], ["ky_niem", "Kỷ niệm"], ["viec", "Việc khác"]];
const HOI: Record<Loai, { ten: string; mau: string; nam: string }> = {
  gio: { ten: "Giỗ ai?", mau: "ông nội", nam: "Năm mất" },
  sinh_nhat: { ten: "Sinh nhật ai?", mau: "Lan", nam: "Năm sinh" },
  ky_niem: { ten: "Kỷ niệm gì?", mau: "Ngày cưới", nam: "Năm bắt đầu" },
  viec: { ten: "Việc gì?", mau: "Đóng học phí", nam: "Năm" },
};
export const NHAC: [number, string][] = [[0, "Đúng ngày"], [1, "Trước 1 ngày"], [3, "Trước 3 ngày"], [7, "Trước 1 tuần"]];
const NHAC_SAN: Record<Loai, number[]> = { gio: [0, 1, 3], sinh_nhat: [0, 1], ky_niem: [0, 1], viec: [0, 1] };

export const ngayTrong = (loai: Loai = "gio", d?: { ngay: number; thang: number; nam: number }): NgayNho => ({
  id: `${Date.now()}-${Math.random().toString(36).slice(2, 7)}`, loai, ten: "", lich: loai === "gio" ? "am" : "duong", ngay: d?.ngay ?? 0, thang: d?.thang ?? 0, nam: d?.nam ?? null,
  nhuan: false, lap: loai === "viec" ? "mot_lan" : "nam", nhac: NHAC_SAN[loai],
});
const gon = (x: NgayNho): NgayNho => ({ ...x, ten: x.ten.trim().replace(/\s+/g, " "), lap: x.loai === "viec" ? x.lap : "nam", thang: x.lap === "thang" ? 1 : x.thang,
  nam: x.lap === "thang" ? null : x.nam || null, nhuan: x.lich === "am" && x.nhuan });
export const conMay = (n: number) => (n === 0 ? "hôm nay" : n === 1 ? "ngày mai" : `còn ${n} ngày`);

export default function NgayNhoForm({ dau, moi, onLuu, onHuy, onXoa }: {
  dau: NgayNho; moi: boolean; onLuu: (x: NgayNho) => void; onHuy: () => void; onXoa: () => void;
}) {
  const [x, setX] = useState(dau);
  const [xem, setXem] = useState<SapToi | null>(null);
  const [loi, setLoi] = useState("");
  const [bam, setBam] = useState(false);
  const [dangLuu, setDangLuu] = useState(false);
  const [doi, setDoi] = useState("");               // kết quả đổi từ ngày dương sang âm
  const khung = useRef<HTMLFormElement>(null);
  const sua = (d: Partial<NgayNho>) => setX((c) => ({ ...c, ...d }));
  const hoi = HOI[x.loai], namNay = new Date().getFullYear();
  const thieu = !x.ten.trim() ? "Bạn chưa nhập tên." : !x.ngay || (x.lap !== "thang" && !x.thang) ? "Bạn chưa nhập đủ ngày tháng."
    : x.lap === "mot_lan" && x.loai === "viec" && !x.nam ? "Việc làm một lần thì cần năm."
    : (x.loai === "gio" || x.loai === "sinh_nhat") && (x.nam ?? 0) > namNay ? `${hoi.nam} chưa tới, bạn xem lại.` : "";

  // phải có ngoặc: trình duyệt mới trả Promise từ scrollIntoView, React sẽ tưởng đó là hàm dọn dẹp rồi sập khi đóng ô nhập
  useEffect(() => { khung.current?.scrollIntoView({ behavior: "smooth", block: "center" }); }, []);
  useEffect(() => {
    setXem(null); setLoi("");
    if (thieu) return;
    let song = true;
    const t = setTimeout(() => api.ngayNho([gon(x)]).then((r) => song && setXem(r.sap_toi[0])).catch((e) => song && setLoi(e.message)), 250);
    return () => { song = false; clearTimeout(t); };
  }, [x, thieu]);

  const so = (k: "ngay" | "thang" | "nam", nhan: string, mau: string) => (
    <label className="grid gap-1">
      <input className="input" type="number" inputMode="numeric" value={x[k] || ""} placeholder={mau} aria-label={nhan} onChange={(e) => sua({ [k]: Number(e.target.value) || (k === "nam" ? null : 0) })} />
      <span className="text-xs text-muted">{nhan}</span>
    </label>
  );

  return (
    <form ref={khung} noValidate className="grid gap-4 border border-line bg-surface-2 p-4 text-sm" onSubmit={async (e) => {
      e.preventDefault(); setBam(true);
      if (thieu || loi || dangLuu) return;
      setDangLuu(true);
      try {
        if (!xem) await api.ngayNho([gon(x)]);        // vừa gõ xong đã bấm Lưu, hoặc bộ tính còn đang tải: kiểm tra xong mới lưu
        onLuu(gon(x));
      } catch (err) { setLoi((err as Error).message); } finally { setDangLuu(false); }
    }}>
      <div className="font-serif font-bold text-lg">{moi ? "Thêm ngày cần nhớ" : "Sửa ngày cần nhớ"}</div>
      <Chips options={LOAI} value={x.loai} onChange={(v) => v && sua({ loai: v as Loai, lich: v === "gio" ? "am" : "duong", lap: v === "viec" ? "mot_lan" : "nam",
        nhac: NHAC_SAN[v as Loai], nam: v === "viec" ? x.nam ?? namNay : x.nam === namNay ? null : x.nam })} />
      <label className="grid gap-1"><span className="text-muted">{hoi.ten}</span>
        <input className="input" value={x.ten} maxLength={30} placeholder={hoi.mau} onChange={(e) => sua({ ten: e.target.value })} /></label>
      {x.loai === "viec" && (
        <div className="grid gap-1"><span className="text-muted">Lặp lại</span>
          <Chips options={[["mot_lan", "Một lần"], ["thang", "Hằng tháng"], ["nam", "Hằng năm"]]} value={x.lap}
            onChange={(v) => v && sua({ lap: v as NgayNho["lap"], nam: v === "mot_lan" ? x.nam ?? namNay : null })} /></div>
      )}
      <div className="grid gap-2">
        <Chips options={[["am", "Âm lịch"], ["duong", "Dương lịch"]]} value={x.lich} onChange={(v) => v && sua({ lich: v as NgayNho["lich"], nhuan: false })} />
        <div className={x.lap === "thang" ? "w-1/3" : "grid grid-cols-3 gap-2 items-start"}>
          {so("ngay", x.lap === "thang" ? "Ngày trong tháng" : "Ngày", "15")}
          {x.lap !== "thang" && so("thang", "Tháng", "7")}
          {x.lap !== "thang" && so("nam", x.lap === "mot_lan" && x.loai === "viec" ? "Năm" : `${hoi.nam}, có thể bỏ trống`, "")}
        </div>
        {xem?.co_nhuan && (
          <label className="flex items-center gap-2"><input type="checkbox" checked={x.nhuan} onChange={(e) => sua({ nhuan: e.target.checked })} />
            Tháng {x.thang} nhuận (năm {x.nam} có hai tháng {x.thang})</label>
        )}
        {x.lich === "am" && x.lap !== "thang" && (
          <details>
            <summary className="cursor-pointer text-accent">Chỉ nhớ ngày dương?</summary>
            <div className="grid gap-1.5 pt-2">
              <input className="input" type="date" max={x.loai === "viec" ? undefined : iso(new Date())} aria-label="Ngày dương để đổi sang âm" onChange={(e) => {
                const [y, m, d] = e.target.value.split("-").map(Number);
                if (!y || y < 1901) return setDoi("");
                api.doiNgay("duong", d, m, y).then((r) => {
                  sua({ ngay: r.am.ngay, thang: r.am.thang, nam: r.am.nam, nhuan: r.am.nhuan });
                  setDoi(`${fmt(r.date)} là ngày ${r.am.ngay}/${r.am.thang}${r.am.nhuan ? " nhuận" : ""} năm ${r.nam_am}. Đã điền ở trên.`);
                }).catch((err) => setDoi(err.message));
              }} />
              {doi && <p>{doi}</p>}
              {x.loai === "gio" && <p className="text-xs text-muted">Mất từ 23h tới nửa đêm thì có nhà tính ngày hôm ấy, có nhà tính sang hôm sau. Bạn theo lệ nhà mình.</p>}
            </div>
          </details>
        )}
      </div>
      <div className="grid gap-1"><span className="text-muted">Nhắc trong thông báo mỗi sáng</span>
        <div className="flex flex-wrap gap-1.5">
          {NHAC.map(([k, l]) => <button key={k} type="button" className="btn-ghost" aria-pressed={x.nhac.includes(k)}
            onClick={() => sua({ nhac: x.nhac.includes(k) ? x.nhac.filter((i) => i !== k) : [...x.nhac, k].sort((a, b) => a - b) })}>{l}</button>)}
        </div></div>
      {xem && (
        <div className="border-l-2 border-gold pl-3 grid gap-1" role="status">
          <p>{xem.date ? <><b>{xem.ten}</b>{xem.phu && `, ${xem.phu}`}: <b>{xem.thu}, {fmt(xem.date)}</b>, tức {xem.am} âm năm {xem.nam_am}, {conMay(xem.con!)}.</> : "Ngày này đã qua."}</p>
          {xem.ghi_chu && <p className="text-muted">{xem.ghi_chu}</p>}
        </div>
      )}
      {(loi || (bam && thieu)) && <p role="alert" className="text-bad">{loi || thieu}</p>}
      <div className="flex flex-wrap gap-2">
        <button className="btn" disabled={dangLuu}>{dangLuu ? "Đang lưu…" : "Lưu"}</button>
        <button type="button" className="btn-ghost" onClick={onHuy}>Hủy</button>
        {!moi && <button type="button" className="btn-ghost text-bad ml-auto" onClick={onXoa}>Xóa</button>}
      </div>
    </form>
  );
}
