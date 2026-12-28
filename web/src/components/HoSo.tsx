"use client";
/** Hồ sơ người nhà: đổi nhanh ngay trên đầu trang, và danh sách ở trang chủ của bản không máy chủ. */
import { useEffect, useRef, useState } from "react";
import { Birth, profiles, SavedProfile, User } from "@/lib/api";
import { BAN_TINH } from "@/lib/engine";
import { cungNguoi, coTheLaCap, useHoSo, xoaHoSo } from "@/lib/nha";
import { tuoiTron } from "@/lib/ngay";
import { caiDat, tatNhac } from "@/lib/nhac";

/** Hồ sơ đã lưu: trên máy này (bản không máy chủ) hoặc trong tài khoản. */
export function useDsHoSo(user: User | null, refreshKey = 0): SavedProfile[] {
  const may = useHoSo();
  const [ds, setDs] = useState<SavedProfile[]>([]);
  useEffect(() => {
    if (BAN_TINH || !user) { setDs([]); return; }
    let song = true;
    profiles.list().then((d) => song && setDs(d.profiles)).catch(() => {});
    return () => { song = false; };
  }, [user, refreshKey]);
  return BAN_TINH ? may : ds;
}

/** Người nào ghép cặp được với hồ sơ đang mở: đủ 18 tuổi, và không phải ruột thịt nếu xem chuyện vợ chồng. */
export function ghepCap(ds: SavedProfile[], birth: Birth, voChong: boolean) {
  const toi = ds.find((p) => cungNguoi(p.birth, birth))?.relation ?? "khac";
  return (p: SavedProfile) => tuoiTron(p.birth) >= 18 && (!voChong || coTheLaCap(toi, p.relation));
}

const quanHe = (p: SavedProfile) => (p.relation === "khac" ? "" : p.relation_label);
const ngaySinh = (b: Birth) => `${b.day}/${b.month}/${b.year}${b.calendar === "am" ? " âm" : ""}`;

export function DoiHoSo({ user, refreshKey, dangMo, loading, onOpen, onThem, onSua }: {
  user: User | null; refreshKey: number; dangMo: Birth; loading: boolean; onOpen: (p: SavedProfile) => void; onThem: () => void; onSua: () => void;
}) {
  const ds = useDsHoSo(user, refreshKey);
  const [mo, setMo] = useState(false);
  const khung = useRef<HTMLSpanElement>(null);
  useEffect(() => {
    if (!mo) return;
    const dong = (e: Event) => { if (e instanceof KeyboardEvent ? e.key === "Escape" : !khung.current?.contains(e.target as Node)) setMo(false); };
    document.addEventListener("pointerdown", dong); document.addEventListener("keydown", dong);
    return () => { document.removeEventListener("pointerdown", dong); document.removeEventListener("keydown", dong); };
  }, [mo]);
  const chon = (f: () => void) => { setMo(false); f(); };
  // bản có tài khoản mà chưa đăng nhập thì chưa có gì để chọn: về thẳng ô nhập
  return (
    <span ref={khung} className="relative">
      <button type="button" className="btn-ghost !py-1 !px-2.5 text-xs" disabled={loading} aria-expanded={mo} aria-haspopup="menu"
        onClick={() => (BAN_TINH || user ? setMo((v) => !v) : onSua())}>{loading ? "Đang mở…" : "Đổi"}</button>
      {mo && (
        <div role="menu" className="absolute right-0 mt-2 card z-40 w-64 max-h-[70vh] overflow-y-auto text-sm p-1.5 grid">
          {ds.map((p) => {
            const day = cungNguoi(p.birth, dangMo);
            return (
              <button key={p.id} type="button" role="menuitem" className={`text-left px-3 py-2.5 rounded ${day ? "bg-gold-soft" : "hover:bg-surface-2"}`} onClick={() => chon(() => !day && onOpen(p))}>
                <b>{p.label}</b>{quanHe(p) && <span className="text-muted"> · {quanHe(p)}</span>}
                <span className="block text-xs text-muted">{ngaySinh(p.birth)}{day && " · đang xem"}</span>
              </button>
            );
          })}
          <div className="border-t border-line mt-1 pt-1 grid">
            <button type="button" role="menuitem" className="text-left px-3 py-2.5 rounded hover:bg-surface-2 text-accent font-semibold" onClick={() => chon(onThem)}>+ Thêm người nhà</button>
            <button type="button" role="menuitem" className="text-left px-3 py-2.5 rounded hover:bg-surface-2" onClick={() => chon(onSua)}>Sửa hồ sơ đang xem</button>
          </div>
        </div>
      )}
    </span>
  );
}

/** Trang chủ của bản không máy chủ: bấm tên là mở, không phải nhập lại. */
export function NguoiNha({ ds, loading, onOpen, onThem, onSua, onXoa }: {
  ds: SavedProfile[]; loading: boolean; onOpen: (p: SavedProfile) => void; onThem: () => void; onSua: (p: SavedProfile) => void; onXoa: (p: SavedProfile) => void;
}) {
  const [sua, setSua] = useState(false);
  const xoa = async (p: SavedProfile) => {
    const nhac = caiDat(), dangNhac = !!nhac && cungNguoi(nhac.birth, p.birth);
    if (!confirm(`Xóa hồ sơ của ${p.label} khỏi máy này?${dangNhac ? " Thông báo mỗi sáng đang theo hồ sơ này nên cũng sẽ tắt." : ""}`)) return;
    if (dangNhac) await tatNhac().catch(() => {});
    xoaHoSo(p.id); onXoa(p);
  };
  return (
    <section className="card p-4 grid gap-3" aria-label="Hồ sơ trên máy này">
      <div className="flex items-center justify-between gap-2">
        <div className="eyebrow">{loading ? "Đang mở…" : ds.length > 1 ? "Chọn người muốn xem" : "Chào bạn quay lại"}</div>
        <button type="button" className="text-sm text-muted underline" onClick={() => setSua((v) => !v)}>{sua ? "Xong" : "Sửa danh sách"}</button>
      </div>
      <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-2">
        {ds.map((p) => (
          <div key={p.id} className="flex items-center gap-2 border border-line px-3 py-2.5">
            <button type="button" className="flex-1 min-w-0 text-left" disabled={loading} onClick={() => onOpen(p)}>
              <span className="block truncate font-serif font-bold text-lg leading-tight">{p.label}</span>
              <span className="text-sm text-muted">{quanHe(p) && `${quanHe(p)} · `}{ngaySinh(p.birth)}</span>
            </button>
            {sua ? (
              <span className="flex gap-1">
                <button type="button" className="btn-ghost" aria-label={`Sửa hồ sơ ${p.label}`} onClick={() => onSua(p)}>Sửa</button>
                <button type="button" className="btn-ghost text-bad" aria-label={`Xóa hồ sơ ${p.label}`} onClick={() => xoa(p)}>Xóa</button>
              </span>
            ) : <span aria-hidden className="text-accent">→</span>}
          </div>
        ))}
        <button type="button" className="border border-dashed border-line-strong px-3 py-2.5 text-accent font-semibold min-h-[3.4rem]" onClick={onThem}>+ Thêm người nhà</button>
      </div>
    </section>
  );
}
