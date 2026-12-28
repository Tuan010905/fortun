/** Ngày tháng dùng chung cho các mục; chuỗi ngày luôn là YYYY-MM-DD theo giờ trên máy. */
export const iso = (d: Date) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
export const fmt = (s: string) => s.split("-").reverse().join("/");
export const THU = ["Chủ Nhật", "Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy"];
export const thu = (s: string) => THU[new Date(`${s}T12:00:00`).getDay()];
export const thuNgan = (s: string) => ["CN", "T2", "T3", "T4", "T5", "T6", "T7"][new Date(`${s}T12:00:00`).getDay()];
/** Tuổi tròn tới hôm nay, đủ để lọc danh sách: ngày sinh âm lịch lệch chừng một tháng, bộ tính mới là nơi chặn đúng ngày. */
export const tuoiTron = (b: { year: number; month: number; day: number }) => {
  const n = new Date(), m = n.getMonth() + 1 - b.month;
  return n.getFullYear() - b.year - (m < 0 || (m === 0 && n.getDate() < b.day) ? 1 : 0);
};
/** Đang xem một ngày khác thì lời luận nói «hôm đó», không nói «hôm nay». */
export const noiHomDo = <T,>(x: T, dungHomNay: boolean): T => (dungHomNay ? x
  : JSON.parse(JSON.stringify(x).replaceAll("hôm nay", "hôm đó").replaceAll("Hôm nay", "Hôm đó")));
/** «15h–17h» luôn nằm trọn một dòng. */
export const lienGio = (s: string) => s.replace(/(\d{1,2}h)–(\d{1,2}h)/g, "$1\u2060–\u2060$2");
