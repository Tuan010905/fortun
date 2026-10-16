"use client";

/** Nút «Góp ý» nổi ở góc màn hình cho người dùng thử: chọn loại, viết vài dòng, gửi — quản trị viên xem ở /admin. */
import { useState } from "react";
import { GopYLoai, sendGopY } from "@/lib/api";

const LOAI: [GopYLoai, string][] = [["loi", "🐞 Báo lỗi"], ["kho_hieu", "🤔 Khó hiểu"], ["y_tuong", "💡 Ý tưởng"], ["khen", "👍 Khen"], ["khac", "Khác"]];
const GOI_Y: Record<GopYLoai, string> = {
  loi: "Bạn đang làm gì thì gặp lỗi? Màn hình hiện gì?",
  kho_hieu: "Chỗ nào khó hiểu? Bạn mong nó nói thế nào?",
  y_tuong: "Bạn muốn ForTun có thêm gì?",
  khen: "Bạn thích điều gì nhất?",
  khac: "Bạn muốn nói gì với ForTun?",
};

export default function GopY({ section, raised = false }: { section: string; raised?: boolean }) {
  const [open, setOpen] = useState(false);
  const [loai, setLoai] = useState<GopYLoai>("loi");
  const [text, setText] = useState("");
  const [lienHe, setLienHe] = useState("");
  const [state, setState] = useState<"idle" | "sending" | "done" | "error">("idle");
  const [err, setErr] = useState("");

  const submit = async () => {
    setState("sending"); setErr("");
    try {
      await sendGopY(loai, text.trim(), section, lienHe.trim());
      setState("done"); setText("");
    } catch (e) { setErr((e as Error).message); setState("error"); }
  };
  const close = () => { setOpen(false); if (state === "done") setState("idle"); };

  return (
    <>
      <button type="button" onClick={() => setOpen(true)} aria-label="Góp ý cho ForTun"
        className={`no-print fixed right-3 md:right-5 z-40 rounded-full px-3.5 py-2 text-sm font-semibold shadow-lg
          ${raised ? "bottom-[calc(4.6rem+env(safe-area-inset-bottom))]" : "bottom-[calc(.9rem+env(safe-area-inset-bottom))]"} md:bottom-5`}
        style={{ background: "var(--ink)", color: "var(--bg)" }}>
        💬 Góp ý
      </button>

      {open && (
        <div className="no-print fixed inset-0 z-50 grid place-items-end sm:place-items-center bg-black/40 p-0 sm:p-4" onClick={close}>
          <div role="dialog" aria-modal="true" aria-label="Góp ý"
            className="card w-full sm:max-w-md p-5 grid gap-3 rounded-b-none sm:rounded-b-xl pb-[calc(1.25rem+env(safe-area-inset-bottom))]"
            onClick={(e) => e.stopPropagation()}>
            <div className="flex items-start justify-between gap-3">
              <div>
                <h3 className="font-serif font-bold text-lg">Góp ý cho ForTun</h3>
                <p className="text-xs text-muted">ForTun đang thử nghiệm — mỗi góp ý đều được đọc.</p>
              </div>
              <button type="button" className="btn-ghost !px-2.5" aria-label="Đóng" onClick={close}>✕</button>
            </div>

            {state === "done" ? (
              <div className="grid gap-3 text-sm">
                <p>🙏 Cảm ơn bạn! Góp ý đã được gửi.</p>
                <div className="flex gap-2">
                  <button type="button" className="btn" onClick={close}>Đóng</button>
                  <button type="button" className="btn-ghost" onClick={() => setState("idle")}>Góp ý thêm</button>
                </div>
              </div>
            ) : (
              <>
                <div className="flex flex-wrap gap-1.5">
                  {LOAI.map(([k, l]) => (
                    <button key={k} type="button" className="btn-ghost" aria-pressed={loai === k} onClick={() => setLoai(k)}>{l}</button>
                  ))}
                </div>
                <textarea className="input min-h-28" maxLength={2000} placeholder={GOI_Y[loai]} value={text}
                  onChange={(e) => setText(e.target.value)} />
                <input className="input" maxLength={120} placeholder="Liên hệ để ForTun hỏi lại (không bắt buộc): Zalo, email…"
                  value={lienHe} onChange={(e) => setLienHe(e.target.value)} />
                {err && <p className="text-bad text-xs">{err}</p>}
                <button type="button" className="btn justify-self-start" disabled={text.trim().length < 3 || state === "sending"} onClick={submit}>
                  {state === "sending" ? "Đang gửi…" : "Gửi góp ý"}
                </button>
                <p className="text-[11px] text-muted">Kèm theo: mục bạn đang xem và tên hồ sơ (nếu có), để hiểu đúng bối cảnh.</p>
              </>
            )}
          </div>
        </div>
      )}
    </>
  );
}
