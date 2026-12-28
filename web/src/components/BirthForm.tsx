"use client";

import { BAN_TINH } from "@/lib/engine";
import { useEffect, useRef, useState } from "react";
import { Birth, CHI, UserContext } from "@/lib/api";

export const HON_NHAN: [string, string][] = [["doc_than", "Độc thân"], ["dang_yeu", "Đang yêu"], ["da_ket_hon", "Đã kết hôn"], ["ly_hon", "Ly hôn / ly thân"]];
export const CONG_VIEC: [string, string][] = [["hoc_sinh", "Đang đi học"], ["nhan_vien", "Làm công / nhân viên"], ["quan_ly", "Quản lý"],
  ["kinh_doanh", "Kinh doanh"], ["tu_do", "Làm tự do"], ["chua_di_lam", "Chưa đi làm / tìm việc"], ["nghi_huu", "Đã nghỉ hưu"]];
export const CON_CAI: [string, string][] = [["chua_co", "Chưa có con"], ["co_con", "Đã có con"]];
const QUAN_TAM: [string, string][] = [["su_nghiep", "Sự nghiệp"], ["tai_chinh", "Tiền bạc"], ["tinh_cam", "Tình cảm"],
  ["suc_khoe", "Sức khỏe"], ["gia_dinh", "Gia đình, con cái"], ["hoc_tap", "Học tập"], ["nha_cua", "Nhà cửa"], ["xuat_ngoai", "Đi xa, xuất ngoại"]];

export function Chips({ options, value, onChange }: { options: [string, string][]; value: string | null | undefined; onChange: (v: string | null) => void }) {
  return (
    <div className="flex flex-wrap gap-1.5">
      {options.map(([k, l]) => (
        <button key={k} type="button" className="btn-ghost" aria-pressed={value === k} onClick={() => onChange(value === k ? null : k)}>{l}</button>
      ))}
    </div>
  );
}

function ContextFields({ ctx, onChange }: { ctx: UserContext; onChange: (c: UserContext) => void }) {
  const qt = ctx.quan_tam ?? [];
  return (
    <div className="grid gap-3 text-sm rounded-xl bg-surface-2 p-3">
      <p className="text-muted text-xs">Không bắt buộc — giúp luận giải nói đúng hoàn cảnh của bạn (ví dụ: độc thân thì chỉ ra năm có duyên, kinh doanh thì nói về dòng tiền).</p>
      <div className="grid gap-1"><span className="text-muted">Tình trạng tình cảm</span>
        <Chips options={HON_NHAN} value={ctx.hon_nhan} onChange={(v) => onChange({ ...ctx, hon_nhan: v as UserContext["hon_nhan"] })} /></div>
      <div className="grid gap-1"><span className="text-muted">Công việc</span>
        <Chips options={CONG_VIEC} value={ctx.cong_viec} onChange={(v) => onChange({ ...ctx, cong_viec: v as UserContext["cong_viec"] })} /></div>
      <div className="grid gap-1"><span className="text-muted">Con cái</span>
        <Chips options={CON_CAI} value={ctx.con_cai} onChange={(v) => onChange({ ...ctx, con_cai: v as UserContext["con_cai"] })} /></div>
      <div className="grid gap-1"><span className="text-muted">Bạn đang quan tâm nhất (tối đa 4)</span>
        <div className="flex flex-wrap gap-1.5">
          {QUAN_TAM.map(([k, l]) => (
            <button key={k} type="button" className="btn-ghost" aria-pressed={qt.includes(k)}
              onClick={() => onChange({ ...ctx, quan_tam: qt.includes(k) ? qt.filter((x) => x !== k) : qt.length < 4 ? [...qt, k] : qt })}>{l}</button>
          ))}
        </div></div>
      <label className="grid gap-1"><span className="text-muted">Mục tiêu / điều đang băn khoăn (tùy chọn)</span>
        <input className="input" maxLength={200} value={ctx.muc_tieu ?? ""} placeholder="Ví dụ: có nên mở cửa hàng thứ hai trong năm tới?"
          onChange={(e) => onChange({ ...ctx, muc_tieu: e.target.value })} /></label>
    </div>
  );
}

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

const Loi = ({ children }: { children: React.ReactNode }) => <p role="alert" data-loi className="text-sm text-bad">{children}</p>;

export default function BirthForm({
  initial,
  loading,
  onSubmit,
  submitLabel = "Xem kết quả",
  compact = false,
  tieuDe = "Hồ sơ của bạn",
  dau,
}: {
  initial: Birth;
  loading: boolean;
  onSubmit: (b: Birth) => void;
  submitLabel?: string;
  compact?: boolean;
  tieuDe?: string;
  dau?: React.ReactNode;
}) {
  // Hồ sơ mới thì để trống giới tính, ngày và giờ sinh: điền sẵn thì ai lướt qua sẽ nhận sai lá số mà không biết.
  const moi = initial === DEFAULT_BIRTH;
  const [b, setB] = useState<Birth>(moi ? { ...initial, day: 0, month: 0, year: 0 } : initial);
  const [gioiTinh, setGioiTinh] = useState<Birth["gender"] | null>(moi ? null : initial.gender);
  const [coGio, setCoGio] = useState(!moi);
  const [thieu, setThieu] = useState(0);          // số lần bấm gửi mà còn thiếu
  const form = useRef<HTMLFormElement>(null);
  const duNgay = b.day >= 1 && b.day <= 31 && b.month >= 1 && b.month <= 12 && b.year >= 1901 && b.year <= 2099;
  useEffect(() => {
    if (thieu) form.current?.querySelector("[data-loi]")?.scrollIntoView({ block: "center" });
  }, [thieu]);
  const [advanced, setAdvanced] = useState(false);
  const [showCtx, setShowCtx] = useState(!!initial.context && Object.values(initial.context).some((v) => (Array.isArray(v) ? v.length : v)));
  const set = <K extends keyof Birth>(k: K, v: Birth[K]) => setB((x) => ({ ...x, [k]: v }));
  const time = `${String(b.hour).padStart(2, "0")}:${String(b.minute).padStart(2, "0")}`;
  const chi = chiOfHour(b.hour);

  return (
    <form
      ref={form}
      noValidate
      className={compact ? "grid gap-3 rounded-xl border border-line p-4" : "card card-accent p-5 sm:p-6 grid gap-4"}
      onSubmit={(e) => {
        e.preventDefault();
        if (!gioiTinh || !duNgay || !coGio) return setThieu((n) => n + 1);
        onSubmit({ ...b, gender: gioiTinh });
      }}
    >
      {!compact && (
        <div>
          <h3 className="font-serif font-bold text-xl">{tieuDe}</h3>
          <p className="text-xs text-muted mt-1">Dùng chung cho cả bốn hệ thống{BAN_TINH && ", chỉ lưu trên máy bạn"}. Giờ sinh càng chính xác, kết quả càng đúng —
            chưa chắc giờ thì dùng Tử Vi › Kiểm chứng để định giờ sau.</p>
        </div>
      )}
      {dau}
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
              <button type="button" key={g} className="btn-ghost" aria-pressed={gioiTinh === g}
                onClick={() => setGioiTinh(g)}>
                {g === "nam" ? "Nam" : "Nữ"}
              </button>
            ))}
          </div>
        </div>
      </div>
      {thieu > 0 && !gioiTinh && <Loi>Chọn giới tính. Cùng ngày giờ sinh nhưng nam và nữ có vận hạn khác nhau.</Loi>}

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
          <input className="input" type="number" inputMode="numeric" min={1} max={31} value={b.day || ""} placeholder="21" aria-label="Ngày"
            onChange={(e) => set("day", Number(e.target.value))} />
          <input className="input" type="number" inputMode="numeric" min={1} max={12} value={b.month || ""} placeholder="8" aria-label="Tháng"
            onChange={(e) => set("month", Number(e.target.value))} />
          <input className="input" type="number" inputMode="numeric" min={1901} max={2099} value={b.year || ""} placeholder="1992" aria-label="Năm"
            onChange={(e) => set("year", Number(e.target.value))} />
        </div>
        <div className="grid grid-cols-3 gap-2 text-xs text-muted">
          <span>Ngày</span><span>Tháng</span><span>Năm</span>
        </div>
        {thieu > 0 && !duNgay && <Loi>Nhập đủ ngày, tháng, năm sinh (năm từ 1901 đến 2099).</Loi>}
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
          <input className="input" type="time" value={coGio ? time : ""} style={{ minWidth: "7.5rem", minHeight: "2.9rem" }}
            onChange={(e) => {
              const [h, m] = e.target.value.split(":").map(Number);
              setCoGio(!!e.target.value);
              if (e.target.value) setB((x) => ({ ...x, hour: h || 0, minute: m || 0 }));
            }} />
          {coGio
            ? <span className="text-sm">Giờ <b>{CHI[chi]}</b> <span className="text-muted">({GIO[chi]})</span></span>
            : <span className="text-sm text-muted">Bấm để chọn giờ sinh</span>}
        </div>
        {thieu > 0 && !coGio && <Loi>Nhập giờ sinh. Không nhớ rõ thì nhập giờ ước chừng, {compact ? "kết quả sẽ kém chắc hơn" : "rồi định lại ở Tử Vi › Kiểm chứng"}.</Loi>}
      </label>

      {!compact && (
        <button type="button" className="text-sm font-semibold text-accent justify-self-start text-left" onClick={() => setShowCtx((v) => !v)}>
          {showCtx ? "▾ Bối cảnh của bạn" : "▸ Thêm bối cảnh để luận giải cụ thể hơn (khuyên dùng)"}
        </button>
      )}
      {!compact && showCtx && <ContextFields ctx={b.context ?? {}} onChange={(c) => set("context", c)} />}

      {!compact && <button type="button" className="text-sm text-muted underline justify-self-start text-left"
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

      <button className="btn" disabled={loading}>{loading ? "Đang tính…" : submitLabel}</button>
      {!compact && <p className="text-xs text-muted">
        Thông tin chỉ dùng để tính lá số và lưu trên trình duyệt của bạn. Nội dung mang tính tham khảo, chiêm nghiệm.
      </p>}
    </form>
  );
}
