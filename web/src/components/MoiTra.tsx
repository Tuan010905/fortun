"use client";

/** «Mời ForTun ly trà»: một dòng ở chân trang, bấm vào mới hiện mã QR. Không tự bật, không nhắc lại, không khóa mục nào. */
import { useRef, useState } from "react";

const ANH = "/moi-tra-qr.png", TEN_TEP = "moi-fortun-ly-tra.png";

export default function MoiTra() {
  const hop = useRef<HTMLDialogElement>(null);
  const tep = useRef<File | null>(null);
  const [mo, setMo] = useState(false);

  const moRa = () => {
    setMo(true);
    hop.current?.showModal();
    // tải sẵn: iPhone chỉ cho mở bảng chia sẻ ngay trong cú chạm
    if (!tep.current) fetch(ANH).then((r) => (r.ok ? r.blob() : null)).then((b) => { if (b) tep.current = new File([b], TEN_TEP, { type: "image/png" }); }).catch(() => {});
  };
  const luu = async () => {
    const f = tep.current;
    if (f && matchMedia("(pointer: coarse)").matches && navigator.canShare?.({ files: [f] })) {
      try { await navigator.share({ files: [f] }); return; } catch (e) { if ((e as Error).name === "AbortError") return; }
    }
    const a = document.createElement("a");
    a.href = ANH; a.download = TEN_TEP; a.click();
  };

  return (
    <>
      <button type="button" className="underline" onClick={moRa}>Mời ForTun ly trà</button>
      <dialog ref={hop} aria-labelledby="moi-tra" onClick={(e) => { if (e.target === e.currentTarget) hop.current?.close(); }}
        className="no-print bg-transparent p-0 mx-auto mt-auto mb-0 sm:my-auto w-full max-w-full sm:max-w-sm max-h-[100dvh] overflow-y-auto backdrop:bg-black/40">
        <div className="card p-5 grid gap-3 text-sm text-ink pb-[calc(1.25rem+env(safe-area-inset-bottom))]">
          <div className="dau-the !flex-nowrap">
            <h3 id="moi-tra">Mời ForTun ly trà</h3>
            <button type="button" className="btn-ghost !px-2.5" aria-label="Đóng" onClick={() => hop.current?.close()}>✕</button>
          </div>
          <p className="leading-relaxed">Nếu ForTun giúp được bạn chút gì, bạn có thể mời một ly trà, bao nhiêu cũng quý. Không mời cũng không sao, mọi mục vẫn miễn phí như cũ.</p>
          {/* eslint-disable-next-line @next/next/no-img-element */}
          {mo && <img src={ANH} width={870} height={1008} alt="Mã QR chuyển khoản VietinBank, chủ tài khoản NGUYEN QUANG TUAN" className="w-full max-w-60 h-auto mx-auto rounded" />}
          <p className="text-muted leading-relaxed">Đang dùng điện thoại này thì lưu ảnh, rồi mở app ngân hàng, chọn quét QR từ ảnh.</p>
          <div className="flex gap-2">
            <button type="button" className="btn" onClick={luu}>Lưu ảnh mã QR</button>
            <button type="button" className="btn-ghost" onClick={() => hop.current?.close()}>Để khi khác</button>
          </div>
        </div>
      </dialog>
    </>
  );
}
