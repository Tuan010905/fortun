"use client";

import { useState } from "react";
import { Birth, CHI } from "@/lib/api";

const GIO = ["23h–1h", "1h–3h", "3h–5h", "5h–7h", "7h–9h", "9h–11h", "11h–13h", "13h–15h", "15h–17h", "17h–19h", "19h–21h", "21h–23h"];

export const DEFAULT_BIRTH: Birth = {
  name: "",
  gender: "nam",
  year: 1990,
  month: 1,
  day: 1,
  hour: 8,
  minute: 0,
  calendar: "duong",
  lunar_leap: false,
  school: "nam_phai",
  leap_mode: "split",
  late_ty_next_day: true,
};

const chiOfHour = (h: number) => Math.floor((h + 1) / 2) % 12;

export default function BirthForm({
  initial,
  loading,
  onSubmit,
  submitLabel = "Lập lá số",
  compact = false,
}: {
  initial: Birth;
  loading: boolean;
  onSubmit: (b: Birth) => void;
  submitLabel?: string;
  compact?: boolean;
}) {
  const [b, setB] = useState<Birth>(initial);
  const [advanced, setAdvanced] = useState(false);
  const set = <K extends keyof Birth>(k: K, v: Birth[K]) => setB((x) => ({ ...x, [k]: v }));
  const time = `${String(b.hour).padStart(2, "0")}:${String(b.minute).padStart(2, "0")}`;
  const chi = chiOfHour(b.hour);

  return (
    <form
      className={compact ? "grid gap-3 rounded-xl border border-line p-4" : "card p-5 sm:p-6 grid gap-4"}
      onSubmit={(e) => {
        e.preventDefault();
        onSubmit(b);
      }}
    >
      <div className="grid sm:grid-cols-[1fr_auto] gap-3">
        <label className="grid gap-1 text-sm">
          <span className="text-muted">Họ và tên</span>
          <input className="input" value={b.name} maxLength={80} placeholder="Nguyễn Văn An"
            onChange={(e) => set("name", e.target.value)} />
        </label>
        <div className="grid gap-1 text-sm">
          <span className="text-muted">Giới tính</span>
          <div className="flex gap-2">
            {(["nam", "nu"] as const).map((g) => (
              <button type="button" key={g} className="btn-ghost" aria-pressed={b.gender === g}
                onClick={() => set("gender", g)}>
                {g === "nam" ? "Nam" : "Nữ"}
              </button>
            ))}
          </div>
        </div>
      </div>

      <div className="grid gap-1 text-sm">
        <div className="flex items-center justify-between">
          <span className="text-muted">Ngày sinh</span>
          <div className="flex gap-1">
            {(["duong", "am"] as const).map((c) => (
              <button type="button" key={c} className="btn-ghost" aria-pressed={b.calendar === c}
                onClick={() => set("calendar", c)}>
                {c === "duong" ? "Dương lịch" : "Âm lịch"}
              </button>
            ))}
          </div>
        </div>
        <div className="grid grid-cols-3 gap-2">
          <input className="input" type="number" min={1} max={31} value={b.day} aria-label="Ngày"
            onChange={(e) => set("day", Number(e.target.value))} />
          <input className="input" type="number" min={1} max={12} value={b.month} aria-label="Tháng"
            onChange={(e) => set("month", Number(e.target.value))} />
          <input className="input" type="number" min={1901} max={2099} value={b.year} aria-label="Năm"
            onChange={(e) => set("year", Number(e.target.value))} />
        </div>
        <div className="grid grid-cols-3 gap-2 text-xs text-muted">
          <span>Ngày</span><span>Tháng</span><span>Năm</span>
        </div>
        {b.calendar === "am" && (
          <label className="flex items-center gap-2 text-sm mt-1">
            <input type="checkbox" checked={b.lunar_leap} onChange={(e) => set("lunar_leap", e.target.checked)} />
            Tháng nhuận
          </label>
        )}
      </div>

      <label className="grid gap-1 text-sm">
        <span className="text-muted">Giờ sinh</span>
        <div className="grid grid-cols-[auto_1fr] gap-3 items-center">
          <input className="input" type="time" value={time}
            onChange={(e) => {
              const [h, m] = e.target.value.split(":").map(Number);
              setB((x) => ({ ...x, hour: h || 0, minute: m || 0 }));
            }} />
          <span className="text-sm">
            Giờ <b>{CHI[chi]}</b> <span className="text-muted">({GIO[chi]})</span>
          </span>
        </div>
      </label>

      {!compact && <button type="button" className="text-sm text-muted underline justify-self-start"
        onClick={() => setAdvanced((v) => !v)}>
        {advanced ? "Ẩn tùy chọn nâng cao" : "Tùy chọn nâng cao (trường phái, tháng nhuận, giờ Tý)"}
      </button>}
      {advanced && (
        <div className="grid sm:grid-cols-3 gap-3 text-sm">
          <label className="grid gap-1">
            <span className="text-muted">Trường phái Tứ Hóa</span>
            <select className="input" value={b.school} onChange={(e) => set("school", e.target.value as Birth["school"])}>
              <option value="nam_phai">Nam phái (Thái Thứ Lang)</option>
              <option value="thien_luong">Theo cụ Thiên Lương</option>
              <option value="trung_chau">Trung Châu phái</option>
            </select>
          </label>
          <label className="grid gap-1">
            <span className="text-muted">Sinh tháng nhuận</span>
            <select className="input" value={b.leap_mode} onChange={(e) => set("leap_mode", e.target.value as Birth["leap_mode"])}>
              <option value="split">Nửa đầu tính tháng này, nửa sau tính tháng sau</option>
              <option value="current">Tính như tháng chính</option>
              <option value="next">Tính sang tháng sau</option>
            </select>
          </label>
          <label className="grid gap-1">
            <span className="text-muted">Sinh 23h–24h</span>
            <select className="input" value={b.late_ty_next_day ? "1" : "0"}
              onChange={(e) => set("late_ty_next_day", e.target.value === "1")}>
              <option value="1">Tính sang ngày hôm sau</option>
              <option value="0">Giữ ngày hôm đó</option>
            </select>
          </label>
        </div>
      )}

      <button className="btn" disabled={loading}>{loading ? "Đang an sao…" : submitLabel}</button>
      {!compact && <p className="text-xs text-muted">
        Thông tin chỉ dùng để tính lá số và lưu trên trình duyệt của bạn. Nội dung mang tính tham khảo, chiêm nghiệm.
      </p>}
    </form>
  );
}
