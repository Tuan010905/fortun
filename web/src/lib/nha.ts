/**
 * «Nhà mình»: hồ sơ người nhà và ngày cần nhớ (giỗ, sinh nhật, việc hẹn), chỉ lưu trên máy người dùng.
 * Đổi gì cũng phát sự kiện để những mục đang mở vẽ lại.
 */
import { useMemo, useSyncExternalStore } from "react";
import type { Birth, SavedProfile } from "./api";

export type NgayNho = {
  id: string; loai: "gio" | "sinh_nhat" | "ky_niem" | "viec"; ten: string; lich: "am" | "duong"; ngay: number; thang: number; nam: number | null;
  nhuan: boolean; lap: "nam" | "thang" | "mot_lan"; nhac: number[];
};

export const QUAN_HE: Record<string, string> = {
  ban_than: "Bản thân", vo_chong: "Vợ/Chồng", nguoi_yeu: "Người yêu", con: "Con", bo_me: "Bố/Mẹ",
  anh_chi_em: "Anh chị em", ban_be: "Bạn bè", doi_tac: "Đối tác", khac: "Khác",
};
const NHO = "fortun.ngay_nho", HO_SO = "fortun.ho_so", SU_KIEN = "fortun-nha";
const TOI_DA_HO_SO = 40;

const tho = (k: string) => { try { return localStorage.getItem(k) ?? "[]"; } catch { return "[]"; } };
const doc = <T,>(raw: string): T[] => { try { const x = JSON.parse(raw); return Array.isArray(x) ? x : []; } catch { return []; } };
function ghi(k: string, x: unknown) {
  navigator.storage?.persist?.().catch(() => {});      // xin trình duyệt đừng tự dọn dữ liệu này
  try { localStorage.setItem(k, JSON.stringify(x)); } catch { throw new Error("Trình duyệt không cho lưu trên máy này. Bạn tắt chế độ ẩn danh hoặc giải phóng bộ nhớ rồi thử lại."); }
  window.dispatchEvent(new Event(SU_KIEN));
}
function nghe(f: () => void) {
  window.addEventListener(SU_KIEN, f); window.addEventListener("storage", f);
  return () => { window.removeEventListener(SU_KIEN, f); window.removeEventListener("storage", f); };
}
function useKho<T>(k: string): T[] {
  const raw = useSyncExternalStore(nghe, () => tho(k), () => "[]");
  return useMemo(() => doc<T>(raw), [raw]);
}

export const dsNgayNho = () => doc<NgayNho>(tho(NHO));
export const ghiNgayNho = (ds: NgayNho[]) => ghi(NHO, ds);
export const useNgayNho = () => useKho<NgayNho>(NHO);

/**
 * Cùng một người: cùng ngày giờ sinh, giới tính và tên. Tên gọi khớp với họ tên đầy đủ («An» và «Nguyễn Văn An»), bỏ trống tên thì coi là khớp;
 * sinh đôi cùng giờ mà khác tên là hai người.
 */
export const cungNguoi = (a: Birth, b: Birth) => {
  const k = (x: Birth) => JSON.stringify([x.gender, x.year, x.month, x.day, x.hour, x.minute, x.calendar, x.lunar_leap]);
  const [ngan, dai] = [a, b].map((x) => x.name.trim().replace(/\s+/g, " ").toLowerCase()).sort((x, y) => x.length - y.length);
  return k(a) === k(b) && (!ngan || ` ${dai}`.endsWith(` ${ngan}`));
};

const RUOT = ["con", "bo_me", "anh_chi_em"], NHA_MINH = ["ban_than", "vo_chong", "nguoi_yeu"];
/** Theo quan hệ đã ghi thì hai người có thể là một cặp không: bố với mẹ thì có, còn mẹ với con, anh với em thì không. */
export const coTheLaCap = (a: string, b: string) => (a === "bo_me" && b === "bo_me")
  || ![[a, b], [b, a]].some(([x, y]) => RUOT.includes(x) && (RUOT.includes(y) || NHA_MINH.includes(y)));

export const dsHoSo = () => doc<SavedProfile>(tho(HO_SO));
export const useHoSo = () => useKho<SavedProfile>(HO_SO);
export const xoaHoSo = (id: number) => ghi(HO_SO, dsHoSo().filter((p) => p.id !== id));
/** Lưu hồ sơ: đang sửa (id) hoặc đã có đúng người ấy thì ghi đè, không thì thêm mới. */
export function giuHoSo(birth: Birth, id: number | null = null, quanHe: string | null = null): SavedProfile {
  const ds = dsHoSo(), cu = ds.find((p) => p.id === id) ?? ds.find((p) => cungNguoi(p.birth, birth));
  if (!cu && ds.length >= TOI_DA_HO_SO) throw new Error(`Máy này đã lưu ${TOI_DA_HO_SO} hồ sơ. Bạn xóa bớt hồ sơ cũ rồi thêm lại.`);
  const relation = quanHe ?? cu?.relation ?? (ds.length ? "khac" : "ban_than"), nay = new Date().toISOString();
  const p: SavedProfile = { id: cu?.id ?? Date.now(), label: birth.name.trim() || (relation === "khac" ? `Hồ sơ ${birth.day}/${birth.month}/${birth.year}` : QUAN_HE[relation]),
    relation, relation_label: QUAN_HE[relation], birth, created_at: cu?.created_at ?? nay, updated_at: nay };
  ghi(HO_SO, cu ? ds.map((x) => (x.id === cu.id ? p : x)) : [...ds, p]);
  return p;
}

// ---------------- Chuyển sang máy khác: chép một đoạn mã rồi dán ở máy kia ----------------
const DAU = "FORTUN1.";
export function maSaoLuu(): string {
  const b = new TextEncoder().encode(JSON.stringify({ ho_so: dsHoSo(), ngay_nho: dsNgayNho() }));
  return DAU + btoa(Array.from(b, (x) => String.fromCharCode(x)).join(""));
}
const laHoSo = (p: SavedProfile) => {
  const b = p?.birth, so = (x: unknown, a: number, z: number) => Number.isInteger(x) && (x as number) >= a && (x as number) <= z;
  return !!b && typeof b.name === "string" && (b.gender === "nam" || b.gender === "nu") && (b.calendar === "am" || b.calendar === "duong") && p.relation in QUAN_HE
    && so(b.year, 1901, 2099) && so(b.month, 1, 12) && so(b.day, 1, 31) && so(b.hour, 0, 23) && so(b.minute, 0, 59);
};
/** Đọc mã, chỉ giữ hồ sơ đúng khuôn. Ngày cần nhớ thì nơi gọi phải nhờ bộ tính kiểm tra trước khi ghi. */
export function docMa(ma: string): { ho_so: SavedProfile[]; ngay_nho: NgayNho[] } {
  try {
    const s = ma.replace(/\s+/g, "");
    if (!s.startsWith(DAU)) throw 0;
    const x = JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(s.slice(DAU.length)), (c) => c.charCodeAt(0))));
    return { ho_so: (x.ho_so as SavedProfile[]).filter(laHoSo), ngay_nho: x.ngay_nho as NgayNho[] };
  } catch { throw new Error("Mã này không đúng hoặc bị thiếu. Bạn chép lại toàn bộ đoạn mã rồi dán lần nữa."); }
}
/** Gộp vào dữ liệu đang có: không ghi đè, không thêm trùng. Trả danh sách ngày cần nhớ sau khi gộp. */
export function gopHoSo(ds: SavedProfile[]): number {
  let n = 0;
  for (const p of ds) if (!dsHoSo().some((x) => cungNguoi(x.birth, p.birth))) { giuHoSo(p.birth, null, p.relation); n++; }
  return n;
}
export const gopNgayNho = (cu: NgayNho[], moi: NgayNho[]) => {
  const k = (x: NgayNho) => JSON.stringify([x.loai, x.ten, x.lich, x.ngay, x.thang, x.lap]);
  return [...cu, ...moi.filter((x) => !cu.some((y) => k(y) === k(x)))];
};
