"use client";
/** Màn hình gặp lỗi ngoài dự kiến: nói bằng tiếng Việt và cho lối ra, thay cho trang báo lỗi mặc định. */
import { useEffect } from "react";

export default function Loi({ error }: { error: Error & { digest?: string } }) {
  useEffect(() => { console.error(error); }, [error]);
  return (
    <main className="min-h-[70vh] grid place-content-center justify-items-center gap-4 p-6 text-center" role="alert">
      <h1 className="font-serif text-2xl font-bold">Màn hình này vừa gặp lỗi</h1>
      <p className="max-w-sm text-muted">Hồ sơ và ngày cần nhớ của bạn vẫn còn. Bạn tải lại trang là dùng tiếp được.</p>
      <div className="flex flex-wrap justify-center gap-2">
        <button type="button" className="btn" onClick={() => window.location.reload()}>Tải lại trang</button>
        <button type="button" className="btn-ghost" onClick={() => { window.location.href = "/"; }}>Về trang chủ</button>
      </div>
    </main>
  );
}
