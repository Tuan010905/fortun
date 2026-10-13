"use client";

/** Thông báo cho người dùng thử: app đang ghi lại hoạt động (mục đã xem, câu hỏi gửi AI) để cải thiện. Hiện một lần. */
import { useEffect, useState } from "react";

const KEY = "tuvi.thong_bao_thu";

export default function TrialNotice({ raised = false }: { raised?: boolean }) {
  const [show, setShow] = useState(false);
  useEffect(() => { try { setShow(!localStorage.getItem(KEY)); } catch { /* bỏ qua */ } }, []);
  if (!show) return null;
  const ok = () => { try { localStorage.setItem(KEY, "1"); } catch { /* bỏ qua */ } setShow(false); };
  return (
    <div role="status" className={`no-print fixed left-3 right-3 ${raised ? "bottom-[calc(5rem+env(safe-area-inset-bottom))]" : "bottom-[calc(.75rem+env(safe-area-inset-bottom))]"} md:bottom-4 md:left-auto md:right-4 md:max-w-sm z-50 card p-4 grid gap-2 text-sm`}
      style={{ boxShadow: "var(--shadow-lift)" }}>
      <div className="font-semibold">Bản dùng thử</div>
      <p className="text-muted leading-relaxed">
        Trong giai đoạn thử, ForTun ghi lại các mục bạn xem, tên và ngày sinh trong hồ sơ, và câu hỏi bạn gửi AI để cải thiện app.
        Dữ liệu tự xóa sau 90 ngày. <a href="/bao-mat" className="underline">Chi tiết</a>
      </p>
      <button type="button" className="btn justify-self-start" onClick={ok}>Đã hiểu</button>
    </div>
  );
}
