"use client";

/** Trang quản trị: ai đang dùng thử app, xem những mục nào, hỏi AI gì. Chỉ email trong TUVI_ADMIN_EMAILS xem được. */
import { useEffect, useMemo, useState } from "react";
import Logo from "@/components/Logo";
import { SECTIONS } from "@/components/AppNav";
import { admin, AdminEvent, AdminGopY, AdminVisitor, auth, User } from "@/lib/api";

const TAB_LABEL: Record<string, string> = Object.fromEntries(SECTIONS.flatMap((s) =>
  s.tabs.map(([k, l]) => [k, s.tabs.length > 1 ? `${s.label} › ${l}` : s.label])).concat([["trang_chu", "Trang chủ"]]));

// Thời gian lưu ở máy chủ là giờ UTC → hiển thị theo giờ Việt Nam
const vn = (ts: string, withDate = true) => new Date(ts.replace(" ", "T") + "Z").toLocaleString("vi-VN", {
  timeZone: "Asia/Ho_Chi_Minh", hour: "2-digit", minute: "2-digit", ...(withDate ? { day: "2-digit", month: "2-digit" } : {}),
});
const ago = (ts: string) => {
  const m = Math.round((Date.now() - new Date(ts.replace(" ", "T") + "Z").getTime()) / 60000);
  return m < 1 ? "vừa xong" : m < 60 ? `${m} phút trước` : m < 1440 ? `${Math.round(m / 60)} giờ trước` : `${Math.round(m / 1440)} ngày trước`;
};
const EVENT_ICON: Record<string, string> = {
  open_app: "↗", open_profile: "👤", view: "👁", ai_question: "💬", ai_reading: "✦", tarot_draw: "🃏", chon_ngay: "📅",
  hop_doi: "💞", kiem_chung: "✓", dinh_gio: "⏱", pdf: "⎙", nhac_bat: "🔔", nhac_tat: "🔕", gop_y: "📝",
};

type Summary = Awaited<ReturnType<typeof admin.summary>>;

export default function AdminPage() {
  const [user, setUser] = useState<User | null | undefined>(undefined);
  const [sum, setSum] = useState<Summary | null>(null);
  const [visitors, setVisitors] = useState<AdminVisitor[]>([]);
  const [sel, setSel] = useState<string | null>(null);
  const [events, setEvents] = useState<AdminEvent[]>([]);
  const [onlyAI, setOnlyAI] = useState(false);
  const [q, setQ] = useState("");
  const [err, setErr] = useState("");
  const [gop, setGop] = useState<{ gop_y: AdminGopY[]; moi: number } | null>(null);
  const [gopAll, setGopAll] = useState(false);

  const load = () => {
    admin.summary().then(setSum).catch((e) => setErr(e.message));
    admin.visitors().then((d) => setVisitors(d.visitors)).catch((e) => setErr(e.message));
    admin.gopY().then(setGop).catch((e) => setErr(e.message));
  };
  const mark = async (id: number, st: "moi" | "da_xem" | "da_sua") => { await admin.setGopY(id, st); admin.gopY().then(setGop); };
  useEffect(() => { auth.me().then((d) => { setUser(d.user); if (d.user?.is_admin) load(); }).catch(() => setUser(null)); }, []);
  useEffect(() => {
    if (!user?.is_admin) return;
    admin.activity(sel ?? undefined).then((d) => setEvents(d.activity)).catch((e) => setErr(e.message));
  }, [sel, user]);

  const shown = useMemo(() => visitors.filter((v) => !q || `${v.names ?? ""} ${v.email ?? ""} ${v.device}`.toLowerCase().includes(q.toLowerCase())), [visitors, q]);
  const evShown = onlyAI ? events.filter((e) => e.event === "ai_question" || e.event === "ai_reading") : events;
  const selV = visitors.find((v) => v.client_id === sel);

  if (user === undefined) return <main className="p-8 text-muted">Đang kiểm tra quyền…</main>;
  if (!user || !user.is_admin) {
    return (
      <main className="mx-auto max-w-lg p-8 grid gap-4">
        <a href="/"><Logo /></a>
        <div className="card p-5 grid gap-2 text-sm">
          <h1 className="font-serif text-xl font-bold">Trang quản trị</h1>
          <p>{user ? `Tài khoản ${user.email} không có quyền quản trị.` : "Hãy đăng nhập bằng tài khoản quản trị ở trang chủ rồi quay lại."}</p>
          <a className="btn justify-self-start" href="/">Về trang chủ</a>
        </div>
      </main>
    );
  }

  return (
    <>
      <header className="sticky top-0 z-30 border-b backdrop-blur-md" style={{ borderColor: "var(--line)", background: "color-mix(in srgb, var(--bg) 85%, transparent)" }}>
        <div className="mx-auto max-w-6xl px-4 py-3 flex items-center justify-between gap-3">
          <a href="/"><Logo tagline={false} /></a>
          <div className="flex items-center gap-2 text-sm">
            <span className="hidden sm:inline text-muted">Quản trị · {user.email}</span>
            <button type="button" className="btn-ghost" onClick={() => { load(); admin.activity(sel ?? undefined).then((d) => setEvents(d.activity)); }}>↻ Làm mới</button>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-6xl w-full px-4 py-6 grid gap-5">
        <div>
          <h1 className="font-serif text-2xl sm:text-3xl font-bold">Người dùng thử</h1>
          <p className="text-sm text-muted">Mỗi dòng là một thiết bị (trình duyệt). Tên là tên hồ sơ họ tự nhập. Nhật ký tự xóa sau {sum?.luu_giu_ngay ?? 90} ngày.</p>
        </div>
        {err && <div className="card p-3 text-sm text-bad">{err}</div>}

        {sum && (
          <section className="card p-4 grid gap-3">
            <div className="grid gap-2.5 grid-cols-[repeat(auto-fit,minmax(8.25rem,1fr))]">
              {[["Hôm nay", sum.nguoi_hom_nay, "người"], ["7 ngày", sum.nguoi_7_ngay, "người"], ["Lượt thao tác", sum.luot_7_ngay, "7 ngày"],
                ["Câu hỏi AI", sum.hoi_ai_7_ngay, "7 ngày"]].map(([l, v, n]) => (
                <div key={String(l)} className="rounded-lg p-3" style={{ background: "var(--surface-2)" }}>
                  <div className="text-[11px] uppercase tracking-wider text-muted">{l}</div>
                  <div className="font-serif font-bold text-2xl">{v}</div>
                  <div className="text-xs text-muted">{n}</div>
                </div>
              ))}
            </div>
            {sum.muc_xem_nhieu.length > 0 && (
              <div className="text-sm"><span className="text-muted">Mục xem nhiều (7 ngày): </span>
                {sum.muc_xem_nhieu.map((m) => `${TAB_LABEL[m.section] ?? m.section} (${m.n})`).join(" · ")}</div>
            )}
          </section>
        )}

        {gop && (
          <section className="card p-4 grid gap-3">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h2 className="font-serif font-bold text-lg">Góp ý {gop.moi > 0 && <span className="ml-1 rounded-full px-2 py-0.5 text-xs align-middle" style={{ background: "var(--accent)", color: "#fff8ee" }}>{gop.moi} mới</span>}</h2>
              <button type="button" className="btn-ghost text-xs" aria-pressed={gopAll} onClick={() => setGopAll((x) => !x)}>
                {gopAll ? "Chỉ xem chưa xử lý" : `Xem tất cả (${gop.gop_y.length})`}</button>
            </div>
            {gop.gop_y.filter((g) => gopAll || g.trang_thai === "moi").length === 0 && <p className="text-sm text-muted">Không có góp ý mới.</p>}
            <div className="grid gap-2 max-h-[60vh] overflow-auto">
              {gop.gop_y.filter((g) => gopAll || g.trang_thai === "moi").map((g) => (
                <div key={g.id} className={`rounded-lg border p-3 grid gap-1.5 text-sm ${g.trang_thai === "moi" ? "border-gold bg-gold-soft" : "border-line"}`}>
                  <div className="flex flex-wrap justify-between gap-2">
                    <span><b>{g.loai_label}</b> · <span className="text-muted">{TAB_LABEL[g.section] ?? (g.section || "—")}</span></span>
                    <span className="text-xs text-muted">{vn(g.ts)}</span>
                  </div>
                  <p className="whitespace-pre-wrap leading-relaxed">{g.noi_dung}</p>
                  <div className="text-xs text-muted">
                    {g.profile_name || "(chưa nhập hồ sơ)"} · {g.device}{g.email ? ` · ${g.email}` : ""}
                    {g.lien_he && <> · liên hệ: <b className="text-ink">{g.lien_he}</b></>}
                  </div>
                  <div className="flex flex-wrap gap-1.5">
                    {([["da_xem", "Đã xem"], ["da_sua", "Đã sửa"], ["moi", "Đánh dấu mới"]] as const).map(([st, l]) => (
                      <button key={st} type="button" className="btn-ghost text-xs" aria-pressed={g.trang_thai === st} onClick={() => mark(g.id, st)}>{l}</button>
                    ))}
                    <button type="button" className="btn-ghost text-xs" onClick={() => setSel(g.client_id)}>Xem nhật ký người này</button>
                  </div>
                </div>
              ))}
            </div>
          </section>
        )}

        <div className="grid lg:grid-cols-[minmax(0,1fr)_minmax(0,1.4fr)] gap-5 items-start">
          <section className="card p-4 grid gap-3">
            <div className="flex items-center justify-between gap-2">
              <h2 className="font-serif font-bold text-lg">Thiết bị ({visitors.length})</h2>
              <button type="button" className="btn-ghost text-xs" aria-pressed={sel === null} onClick={() => setSel(null)}>Tất cả</button>
            </div>
            <input className="input" placeholder="Tìm theo tên, email, thiết bị…" value={q} onChange={(e) => setQ(e.target.value)} />
            <div className="grid gap-1.5 max-h-[70vh] overflow-auto">
              {shown.length === 0 && <p className="text-sm text-muted">Chưa có ai dùng.</p>}
              {shown.map((v) => (
                <button key={v.client_id} type="button" onClick={() => setSel(v.client_id)}
                  className={`text-left rounded-lg border p-2.5 text-sm grid gap-0.5 ${sel === v.client_id ? "border-gold bg-gold-soft" : "border-line hover:bg-surface-2"}`}>
                  <div className="flex justify-between gap-2">
                    <b className="truncate">{v.names || "(chưa nhập hồ sơ)"}</b>
                    <span className="text-xs text-muted whitespace-nowrap">{ago(v.last_seen)}</span>
                  </div>
                  <div className="text-xs text-muted truncate">{v.device}{v.email ? ` · ${v.email}` : ""} · mạng {v.net}</div>
                  <div className="text-xs">{v.events} thao tác{v.ai_questions ? ` · ${v.ai_questions} câu hỏi AI` : ""} · lần đầu {vn(v.first_seen)}</div>
                </button>
              ))}
            </div>
          </section>

          <section className="card p-4 grid gap-3">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h2 className="font-serif font-bold text-lg">{selV ? `Nhật ký: ${selV.names || "(chưa nhập hồ sơ)"}` : "Hoạt động gần đây"}</h2>
              <div className="flex gap-2">
                <button type="button" className="btn-ghost text-xs" aria-pressed={onlyAI} onClick={() => setOnlyAI((x) => !x)}>Chỉ câu hỏi AI</button>
                {selV && (
                  <button type="button" className="btn-ghost text-xs" onClick={async () => {
                    if (!confirm(`Xóa toàn bộ nhật ký của «${selV.names || selV.device}»? Không hoàn tác được.`)) return;
                    await admin.remove(selV.client_id); setSel(null); load();
                  }}>Xóa dữ liệu người này</button>
                )}
              </div>
            </div>
            <ol className="grid gap-1.5 max-h-[75vh] overflow-auto">
              {evShown.length === 0 && <li className="text-sm text-muted">Chưa có hoạt động.</li>}
              {evShown.map((e) => (
                <li key={e.id} className="grid grid-cols-[3.2rem_1.4rem_1fr] gap-2 text-sm border-b pb-1.5" style={{ borderColor: "var(--line)" }}>
                  <span className="text-xs text-muted tabular-nums pt-0.5">{vn(e.ts)}</span>
                  <span aria-hidden="true">{EVENT_ICON[e.event] ?? "•"}</span>
                  <span className="min-w-0">
                    <b>{e.event_label}</b>{e.section && <span className="text-muted"> · {TAB_LABEL[e.section] ?? e.section}</span>}
                    {!sel && e.profile_name && <span className="text-muted"> — {e.profile_name}</span>}
                    {e.detail && <span className={`block ${e.event === "ai_question" ? "rounded-md p-2 mt-1" : "text-muted"}`}
                      style={e.event === "ai_question" ? { background: "var(--gold-soft)" } : undefined}>{e.detail}</span>}
                    {e.event === "open_profile" && e.profile_birth && <span className="block text-xs text-muted">Hồ sơ: {e.profile_name} · {e.profile_birth}</span>}
                  </span>
                </li>
              ))}
            </ol>
          </section>
        </div>
      </main>
    </>
  );
}
