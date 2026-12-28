"use client";

import { useState } from "react";
import { Birth, SavedProfile, User } from "@/lib/api";
import { BAN_TINH } from "@/lib/engine";
import { cungNguoi, giuHoSo } from "@/lib/nha";
import { useDsHoSo } from "./HoSo";
import BirthForm, { DEFAULT_BIRTH } from "./BirthForm";

/** Chọn người thứ hai: từ lá số đã lưu, hoặc nhập mới. */
export default function PartnerPicker({
  user,
  exclude,
  value,
  onChange,
  optional = false,
  title = "Người thứ hai",
  loc,
}: {
  user: User | null;
  exclude?: Birth;
  value: Birth | null;
  onChange: (b: Birth | null) => void;
  optional?: boolean;
  title?: string;
  loc?: (p: SavedProfile) => boolean;                 // hồ sơ nào được đưa ra để chọn
}) {
  const ds = useDsHoSo(user);
  const saved = ds.filter((p) => (!exclude || !cungNguoi(p.birth, exclude)) && (!loc || loc(p)));
  const [chonMode, setMode] = useState<"saved" | "new" | null>(null);
  const mode = chonMode ?? (saved.length ? "saved" : "new");
  // bản không máy chủ: nhập một lần rồi giữ lại trên máy, lần sau chỉ việc chọn
  const nhapMoi = (b: Birth) => {
    if (BAN_TINH && b.name.trim()) { try { giuHoSo(b); setMode("saved"); } catch (e) { console.warn(e); } }
    onChange(b);
  };

  return (
    <div className="grid gap-3">
      <div className="flex flex-wrap items-center gap-2">
        <h4 className="font-serif font-bold text-lg">{title}</h4>
        {saved.length > 0 && (
          <>
            <button type="button" className="btn-ghost" aria-pressed={mode === "saved"} onClick={() => setMode("saved")}>Hồ sơ đã lưu</button>
            <button type="button" className="btn-ghost" aria-pressed={mode === "new"} onClick={() => setMode("new")}>Nhập mới</button>
          </>
        )}
        {optional && value && (
          <button type="button" className="btn-ghost" onClick={() => onChange(null)}>Bỏ người thứ hai</button>
        )}
      </div>
      {mode === "saved" && saved.length > 0 ? (
        <div className="grid gap-1.5">
          {saved.map((p) => {
            const active = value && cungNguoi(value, p.birth);
            return (
              <button key={p.id} type="button" onClick={() => onChange(p.birth)}
                className={`text-left rounded-lg border px-3 py-2 text-sm ${active ? "border-gold bg-gold-soft" : "border-line hover:bg-surface-2"}`}>
                <b>{p.label}</b> <span className="text-muted">· {p.relation_label} · {p.birth.day}/{p.birth.month}/{p.birth.year}</span>
              </button>
            );
          })}
        </div>
      ) : (
        <>
          {value && mode === "new" && (
            <p className="text-sm text-good">✓ Đã nhập: {value.name || "người thứ hai"} · {value.day}/{value.month}/{value.year}</p>
          )}
          <BirthForm key={value ? "filled" : "empty"} initial={value ?? DEFAULT_BIRTH}
            loading={false} onSubmit={nhapMoi} submitLabel="Dùng thông tin này" compact />
        </>
      )}
    </div>
  );
}
