"use client";

import { useEffect, useState } from "react";
import { auth, Birth, profiles, SavedProfile, User } from "@/lib/api";

const RELATIONS: Record<string, string> = {
  ban_than: "Bản thân", vo_chong: "Vợ/Chồng", nguoi_yeu: "Người yêu", con: "Con", bo_me: "Bố/Mẹ",
  anh_chi_em: "Anh chị em", ban_be: "Bạn bè", doi_tac: "Đối tác", khac: "Khác",
};

export function AuthModal({ onClose, onUser }: { onClose: () => void; onUser: (u: User) => void }) {
  const [mode, setMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [name, setName] = useState("");
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState(false);

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setErr("");
    setBusy(true);
    try {
      const u = mode === "login" ? await auth.login(email, password) : await auth.register(email, password, name);
      onUser(u);
      onClose();
    } catch (e) {
      setErr((e as Error).message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 bg-black/40 flex items-center justify-center p-4" onClick={onClose}>
      <form className="card p-6 w-full max-w-sm grid gap-3" onClick={(e) => e.stopPropagation()} onSubmit={submit}>
        <h2 className="font-serif text-xl font-bold text-accent">{mode === "login" ? "Đăng nhập" : "Tạo tài khoản"}</h2>
        <p className="text-sm text-muted">Lưu lá số của bạn và người thân để xem lại bất cứ lúc nào.</p>
        {mode === "register" && (
          <label className="grid gap-1 text-sm">
            <span className="text-muted">Tên hiển thị</span>
            <input className="input" value={name} maxLength={80} onChange={(e) => setName(e.target.value)} />
          </label>
        )}
        <label className="grid gap-1 text-sm">
          <span className="text-muted">Email</span>
          <input className="input" type="email" required autoComplete="email" value={email} onChange={(e) => setEmail(e.target.value)} />
        </label>
        <label className="grid gap-1 text-sm">
          <span className="text-muted">Mật khẩu {mode === "register" && "(tối thiểu 8 ký tự)"}</span>
          <input className="input" type="password" required minLength={mode === "register" ? 8 : 1}
            autoComplete={mode === "login" ? "current-password" : "new-password"}
            value={password} onChange={(e) => setPassword(e.target.value)} />
        </label>
        {err && <p className="text-sm text-bad">{err}</p>}
        <button className="btn" disabled={busy}>{busy ? "Đang xử lý…" : mode === "login" ? "Đăng nhập" : "Đăng ký"}</button>
        <button type="button" className="text-sm text-muted underline"
          onClick={() => { setMode(mode === "login" ? "register" : "login"); setErr(""); }}>
          {mode === "login" ? "Chưa có tài khoản? Đăng ký" : "Đã có tài khoản? Đăng nhập"}
        </button>
      </form>
    </div>
  );
}

export function AccountMenu({ user, onLogin, onUser }: { user: User | null; onLogin: () => void; onUser: (u: User | null) => void }) {
  const [open, setOpen] = useState(false);
  if (!user) return <button type="button" className="btn-ghost" onClick={onLogin}>Đăng nhập</button>;
  return (
    <div className="relative">
      <button type="button" className="btn-ghost" onClick={() => setOpen((v) => !v)}>👤 {user.name || user.email}</button>
      {open && (
        <div className="absolute right-0 mt-2 card p-2 grid gap-1 w-56 z-40 text-sm">
          <div className="px-2 py-1 text-muted truncate">{user.email}</div>
          <button type="button" className="text-left px-2 py-1.5 rounded hover:bg-surface-2"
            onClick={async () => { await auth.logout(); onUser(null); setOpen(false); }}>Đăng xuất</button>
          <button type="button" className="text-left px-2 py-1.5 rounded hover:bg-bad-soft text-bad"
            onClick={async () => {
              if (!confirm("Xóa vĩnh viễn tài khoản và toàn bộ lá số đã lưu? Không thể hoàn tác.")) return;
              await auth.deleteAccount();
              onUser(null);
              setOpen(false);
            }}>Xóa tài khoản</button>
        </div>
      )}
    </div>
  );
}

export function SavedCharts({
  user,
  refreshKey,
  onOpen,
  onLogin,
}: {
  user: User | null;
  refreshKey: number;
  onOpen: (p: SavedProfile) => void;
  onLogin: () => void;
}) {
  const [items, setItems] = useState<SavedProfile[]>([]);
  const [err, setErr] = useState("");

  useEffect(() => {
    if (!user) { setItems([]); return; }
    profiles.list().then((d) => setItems(d.profiles)).catch((e) => setErr(e.message));
  }, [user, refreshKey]);

  if (!user) {
    return (
      <div className="card p-4 text-sm grid gap-2">
        <div className="font-serif font-bold text-base">Lá số của tôi</div>
        <p className="text-muted">Đăng nhập để lưu lá số của bạn và người thân, xem lại mọi lúc.</p>
        <button type="button" className="btn-ghost justify-self-start" onClick={onLogin}>Đăng nhập / Đăng ký</button>
      </div>
    );
  }
  return (
    <div className="card p-4 grid gap-2">
      <div className="font-serif font-bold text-base">Lá số của tôi ({items.length})</div>
      {err && <p className="text-sm text-bad">{err}</p>}
      {items.length === 0 && <p className="text-sm text-muted">Chưa có lá số nào. Lập lá số rồi bấm “Lưu lá số”.</p>}
      <div className="grid gap-1.5">
        {items.map((p) => (
          <div key={p.id} className="flex items-center gap-2 rounded-lg border border-line px-3 py-2">
            <button type="button" className="flex-1 text-left" onClick={() => onOpen(p)}>
              <div className="font-semibold text-sm">{p.label}</div>
              <div className="text-xs text-muted">
                {p.relation_label} · {p.birth.day}/{p.birth.month}/{p.birth.year}{p.birth.calendar === "am" ? " (âm)" : ""} ·{" "}
                {String(p.birth.hour).padStart(2, "0")}:{String(p.birth.minute).padStart(2, "0")}
              </div>
            </button>
            <button type="button" className="text-xs text-bad px-2 py-1 rounded hover:bg-bad-soft" aria-label={`Xóa ${p.label}`}
              onClick={async () => {
                if (!confirm(`Xóa lá số “${p.label}”?`)) return;
                await profiles.remove(p.id);
                setItems(items.filter((x) => x.id !== p.id));
              }}>Xóa</button>
          </div>
        ))}
      </div>
    </div>
  );
}

export function SaveChartButton({
  user,
  birth,
  savedId,
  onSaved,
  onLogin,
}: {
  user: User | null;
  birth: Birth;
  savedId: number | null;
  onSaved: (p: SavedProfile) => void;
  onLogin: () => void;
}) {
  const [open, setOpen] = useState(false);
  const [label, setLabel] = useState(birth.name || "Lá số của tôi");
  const [relation, setRelation] = useState("ban_than");
  const [err, setErr] = useState("");

  if (savedId) return <span className="btn-ghost" aria-pressed="true">✓ Đã lưu</span>;
  return (
    <div className="relative">
      <button type="button" className="btn-ghost" onClick={() => (user ? setOpen((v) => !v) : onLogin())}>☆ Lưu lá số</button>
      {open && (
        <form className="absolute right-0 mt-2 card p-3 grid gap-2 w-64 z-40 text-sm"
          onSubmit={async (e) => {
            e.preventDefault();
            try {
              const p = await profiles.create(label, relation, birth);
              onSaved(p);
              setOpen(false);
            } catch (e) {
              setErr((e as Error).message);
            }
          }}>
          <label className="grid gap-1"><span className="text-muted">Tên lá số</span>
            <input className="input" value={label} maxLength={80} required onChange={(e) => setLabel(e.target.value)} /></label>
          <label className="grid gap-1"><span className="text-muted">Quan hệ</span>
            <select className="input" value={relation} onChange={(e) => setRelation(e.target.value)}>
              {Object.entries(RELATIONS).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
            </select></label>
          {err && <p className="text-bad">{err}</p>}
          <button className="btn">Lưu</button>
        </form>
      )}
    </div>
  );
}
