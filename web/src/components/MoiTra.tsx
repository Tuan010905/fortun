"use client";

/** «Mời ForTun ly trà»: nút ở cuối mỗi trang, bấm vào thì hiện mã QR.
 *  Khách lướt khoảng 5 phút thì tự hiện đúng một lần; đã thấy rồi, dù tự hiện hay tự bấm, thì không bao giờ tự hiện nữa. Không khóa mục nào. */
import { useEffect, useRef, useState } from "react";
import { congThem, dangLuot, nenMoi } from "@/lib/moitra";

const ANH = "/moi-tra-qr.png", TEN_TEP = "moi-fortun-ly-tra.png";
const DA_MOI = "fortun.da_moi_tra", LUOT = "fortun.luot_ms";
const CHAM = ["pointerdown", "pointermove", "touchmove", "wheel", "scroll", "keydown", "input", "focusin"] as const;
const LA_GO = ["keydown", "input", "focusin"], O_NHAP = "input, textarea, select, [contenteditable]", HOP_KHAC = "dialog[open], .fixed.inset-0";

// máy không cho ghi nhớ thì coi như đã mời: thà không mời còn hơn mời đi mời lại
const daMoi = () => { try { return !!localStorage.getItem(DA_MOI); } catch { return true; } };
const nhoDaMoi = () => { try { localStorage.setItem(DA_MOI, new Date().toISOString().slice(0, 10)); } catch { /* xem daMoi */ } };

const CocTra = () => (
  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.7} strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    <path d="M5 9.5h11V14a4 4 0 0 1-4 4H9a4 4 0 0 1-4-4Z" /><path d="M16 10.5h1.3a2.2 2.2 0 0 1 0 4.4H16" /><path d="M4 21h13" /><path d="M8.7 6.5c0-1.1 1-1.1 1-2.3M12.2 6.5c0-1.1 1-1.1 1-2.3" />
  </svg>
);

export default function MoiTra({ luot, tre }: {
  luot: boolean;       // khách đang xem kết quả, không phải còn ở trang chủ
  tre: boolean;        // hồ sơ đang mở là trẻ em: vẫn tính giờ nhưng không tự hiện
}) {
  const hop = useRef<HTMLDialogElement>(null);
  const tep = useRef<File | null>(null);
  const [mo, setMo] = useState<"" | "dien_thoai" | "may_tinh">("");       // trên máy tính thì quét thẳng mã trên màn hình
  const [tuHien, setTuHien] = useState(false);

  const moRa = (tu: boolean) => {
    nhoDaMoi();
    setTuHien(tu);
    setMo(matchMedia("(pointer: coarse)").matches ? "dien_thoai" : "may_tinh");
    if (tu) (document.activeElement as HTMLElement | null)?.blur();       // cất bàn phím, kẻo đóng hộp xong nó lại bật lên
    hop.current?.showModal();
    // tải sẵn: iPhone chỉ cho mở bảng chia sẻ ngay trong cú chạm
    if (!tep.current) fetch(ANH).then((r) => (r.ok ? r.blob() : null)).then((b) => { if (b) tep.current = new File([b], TEN_TEP, { type: "image/png" }); }).catch(() => {});
  };

  useEffect(() => {
    if (!luot || daMoi()) return;
    let lanCuoi = Date.now(), truoc = lanCuoi, lanGo = 0;
    const cham = (e: Event) => {
      lanCuoi = Date.now();
      if (LA_GO.includes(e.type) && e.target instanceof Element && e.target.matches(O_NHAP)) lanGo = lanCuoi;
    };
    CHAM.forEach((k) => window.addEventListener(k, cham, { passive: true, capture: true }));
    const dem = setInterval(() => {
      const nay = Date.now(), them = congThem(truoc, nay), hien = document.visibilityState === "visible", nghi = nay - lanCuoi;
      truoc = nay;
      if (!dangLuot({ hien, nghi })) return;
      if (daMoi()) { clearInterval(dem); return; }
      let luotMs = 0;
      try { luotMs = Number(sessionStorage.getItem(LUOT) ?? 0) + them; sessionStorage.setItem(LUOT, String(luotMs)); } catch { return; }
      if (nenMoi({ giay: luotMs / 1000, nghi, go: nay - lanGo, hien, ban: tre || !!document.querySelector(HOP_KHAC) })) {
        clearInterval(dem);
        nhoDaMoi();
        if (daMoi()) moRa(true);       // ghi dấu được rồi mới hiện, để chắc chắn không có lần hai
      }
    }, 1000);
    return () => { clearInterval(dem); CHAM.forEach((k) => window.removeEventListener(k, cham, { capture: true })); };
  }, [luot, tre]);

  const luu = async () => {
    const f = tep.current;
    if (f && matchMedia("(pointer: coarse)").matches && navigator.canShare?.({ files: [f] })) {
      try { await navigator.share({ files: [f] }); return; } catch (e) { if ((e as Error).name === "AbortError") return; }
    }
    const a = document.createElement("a");
    a.href = ANH; a.download = TEN_TEP; a.click();
  };

  return (
    <div className="grid justify-items-center gap-2 text-center">
      <button type="button" className="btn-ghost px-5 py-3 gap-2.5 text-base font-semibold border-[color:var(--accent)] text-tieude" onClick={() => moRa(false)}><CocTra /> Mời ForTun ly trà</button>
      <p className="text-xs text-muted">Thấy có ích thì mời, không mời cũng không sao.</p>
      <dialog ref={hop} aria-labelledby="moi-tra" onClick={(e) => { if (e.target === e.currentTarget) hop.current?.close(); }}
        className="hop-tra no-print bg-transparent p-0 mx-auto mt-auto mb-0 sm:my-auto w-full max-w-full sm:max-w-sm max-h-[100dvh] overflow-y-auto backdrop:bg-black/40">
        <div className="card p-5 grid gap-3 text-sm text-ink text-left pb-[calc(1.25rem+env(safe-area-inset-bottom))]">
          <div className="dau-the !flex-nowrap">
            <h3 id="moi-tra">Mời ForTun ly trà</h3>
            <button type="button" className="btn-ghost !px-2.5" aria-label="Đóng" onClick={() => hop.current?.close()}>✕</button>
          </div>
          <p className="leading-relaxed">Nếu ForTun giúp được bạn chút gì, bạn có thể mời một ly trà, bao nhiêu cũng quý. Không mời cũng không sao, mọi mục vẫn miễn phí như cũ.</p>
          {/* eslint-disable-next-line @next/next/no-img-element */}
          {mo && <img src={ANH} width={870} height={1008} alt="Mã QR chuyển khoản VietinBank, chủ tài khoản NGUYEN QUANG TUAN" className="w-full max-w-60 sm:max-w-72 h-auto mx-auto rounded" />}
          <p className="text-muted leading-relaxed">{mo === "may_tinh" ? "Mở app ngân hàng trên điện thoại rồi quét mã này." : "Lưu ảnh về máy, rồi mở app ngân hàng, chọn quét QR từ ảnh."}</p>
          <div className="flex gap-2">
            <button type="button" className={mo === "may_tinh" ? "btn-ghost" : "btn"} onClick={luu}>Lưu ảnh mã QR</button>
            <button type="button" className="btn-ghost" onClick={() => hop.current?.close()}>Để khi khác</button>
          </div>
          {tuHien && <p className="text-xs text-muted">Lời mời này chỉ tự hiện một lần. Muốn xem lại thì bấm nút ở cuối trang.</p>}
        </div>
      </dialog>
    </div>
  );
}
