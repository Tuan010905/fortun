"use client";

import { useEffect, useState } from "react";
import { Birth, profiles, SavedProfile, User } from "@/lib/api";
import BirthForm, { DEFAULT_BIRTH } from "./BirthForm";

/** Chọn người thứ hai: từ lá số đã lưu, hoặc nhập mới. */
export default function PartnerPicker({
  user,
  exclude,
  value,
  onChange,
  optional = false,
  title = "Người thứ hai",
}: {
  user: User | null;
  exclude?: Birth;
  value: Birth | null;
  onChange: (b: Birth | null) => void;
  optional?: boolean;
  title?: string;
}) {
  const [saved, setSaved] = useState<SavedProfile[]>([]);
  const [mode, setMode] = useState<"saved" | "new">("new");

  useEffect(() => {
    if (!user) { setSaved([]); return; }
    profiles.list().then((d) => {
      const others = d.profiles.filter((p) => JSON.stringify(p.birth) !== JSON.stringify(exclude));
      setSaved(others);
      if (others.length) setMode("saved");
    }).catch(() => {});
  }, [user, exclude]);

  return (
    <div className="grid gap-3">
      <div className="flex flex-wrap items-center gap-2">
        <span className="font-semibold text-sm">{title}</span>
        {saved.length > 0 && (
          <>
            <button type="button" className="btn-ghost" aria-pressed={mode === "saved"} onClick={() => setMode("saved")}>Lá số đã lưu</button>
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
            const active = value && JSON.stringify(value) === JSON.stringify(p.birth);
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
          <BirthForm key={value ? "filled" : "empty"} initial={value ?? { ...DEFAULT_BIRTH, gender: "nu", name: "" }}
            loading={false} onSubmit={onChange} submitLabel="Dùng thông tin này" compact />
        </>
      )}
    </div>
  );
}
