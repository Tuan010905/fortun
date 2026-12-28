"use client";

import { BAN_TINH } from "@/lib/engine";

/**
 * Điều hướng chính — 6 mục ngang hàng, xếp theo cách dùng:
 *   Hôm nay (tổng hợp mọi hệ thống) → 4 hệ thống (Tử Vi, Thần số học, Bản đồ sao, Tarot) → Hỏi AI (tổng hợp).
 * Máy tính: thanh ngang dưới đầu trang. Điện thoại: thanh dưới đáy như app.
 */

export type Tab = "hom_nay" | "lich" | "tet" | "la_so" | "van_han" | "van_thang" | "hop_doi" | "chon_ngay" | "kiem_chung" | "kinh_dich" | "thuat_ngu"
  | "than_so" | "ban_do_sao" | "tarot" | "hoi_ai";
export type Section = "hom_nay" | "tu_vi" | "than_so" | "ban_do_sao" | "tarot" | "hoi_ai";

const TAT_CA: { key: Section; label: string; short: string; desc: string; needsBirth: boolean; tabs: [Tab, string][] }[] = [
  { key: "hom_nay", label: "Hôm nay", short: "Hôm nay", needsBirth: true,
    desc: "Tổng hợp trong ngày từ lá số, lịch truyền thống và thần số học. Lịch âm và ngày giỗ, sinh nhật của cả nhà.", tabs: [["hom_nay", "Hôm nay"], ["lich", "Lịch"], ["tet", "Tết"]] },
  { key: "tu_vi", label: "Tử Vi", short: "Tử Vi", needsBirth: true,
    desc: "Tử Vi Đẩu Số (Nam phái): 12 cung, vận hạn theo năm – tháng – ngày.",
    tabs: [["la_so", "Lá số"], ["van_han", "Vận năm"], ["van_thang", "Vận tháng"], ["kinh_dich", "Kinh Dịch"], ["hop_doi", "Hợp đôi"], ["chon_ngay", "Chọn ngày"], ["kiem_chung", "Kiểm chứng"],
      ["thuat_ngu", "Thuật ngữ"]] },
  { key: "than_so", label: "Thần số học", short: "Thần số", needsBirth: true,
    desc: "Thần số học Pythagoras theo sách gốc của David A. Phillips.", tabs: [["than_so", "Thần số học"]] },
  { key: "ban_do_sao", label: "Bản đồ sao", short: "Bản đồ sao", needsBirth: true,
    desc: "Chiêm tinh phương Tây: vị trí thật của các hành tinh lúc bạn sinh (lịch thiên văn NASA JPL).",
    tabs: [["ban_do_sao", "Bản đồ sao"]] },
  { key: "tarot", label: "Tarot", short: "Tarot", needsBirth: false,
    desc: "Bộ Rider–Waite–Smith, ý nghĩa theo sách Waite 1910. Không cần ngày sinh.", tabs: [["tarot", "Tarot"]] },
  { key: "hoi_ai", label: "Hỏi AI", short: "Hỏi AI", needsBirth: true,
    desc: "Đặt câu hỏi — AI trả lời dựa trên dữ liệu của cả bốn hệ thống, kèm căn cứ.", tabs: [["hoi_ai", "Hỏi AI"]] },
];

/** Bản không máy chủ có đủ bốn hệ thống, chỉ thiếu Hỏi AI (cần khóa AI trên máy chủ). */
export const SECTIONS = BAN_TINH ? TAT_CA.filter((s) => s.key !== "hoi_ai") : TAT_CA;

export const sectionOf = (t: Tab): Section => SECTIONS.find((s) => s.tabs.some(([k]) => k === t))!.key;

function Icon({ k }: { k: Section }) {
  const p = { width: 20, height: 20, viewBox: "0 0 24 24", fill: "none", stroke: "currentColor", strokeWidth: 1.7,
    strokeLinecap: "round" as const, strokeLinejoin: "round" as const, "aria-hidden": true };
  switch (k) {
    case "hom_nay": return <svg {...p}><circle cx="12" cy="12" r="4" /><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4" /></svg>;
    case "tu_vi": return <svg {...p}><rect x="3" y="3" width="18" height="18" rx="2" /><path d="M3 9h18M3 15h18M9 3v18M15 3v18" /></svg>;
    case "than_so": return <svg {...p}><path d="M9 4 7 20M17 4l-2 16M4 9h16M3 15h16" /></svg>;
    case "ban_do_sao": return <svg {...p}><circle cx="12" cy="12" r="9" /><circle cx="12" cy="12" r="4" /><path d="M12 3v2M12 19v2M3 12h2M19 12h2" /></svg>;
    case "tarot": return <svg {...p}><rect x="5" y="3" width="11" height="16" rx="1.5" transform="rotate(-8 10 11)" /><rect x="9" y="5" width="11" height="16" rx="1.5" /></svg>;
    case "hoi_ai": return <svg {...p}><path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12Z" /><path d="M9 11h.01M12 11h.01M15 11h.01" /></svg>;
  }
}

export function MainNav({ active, onPick, hasBirth }: { active: Section; onPick: (s: Section) => void; hasBirth: boolean }) {
  return (
    <>
      <nav className="nav-main hidden md:flex" aria-label="Các phần chính">
        {SECTIONS.map((s) => (
          <button key={s.key} type="button" aria-current={active === s.key ? "page" : undefined} onClick={() => onPick(s.key)}
            title={!hasBirth && s.needsBirth ? "Cần nhập ngày giờ sinh" : s.desc}>
            <Icon k={s.key} /><span>{s.label}</span>
          </button>
        ))}
      </nav>
      <nav className="nav-bottom md:hidden" aria-label="Các phần chính">
        {SECTIONS.map((s) => (
          <button key={s.key} type="button" aria-current={active === s.key ? "page" : undefined} onClick={() => onPick(s.key)}>
            <Icon k={s.key} /><span>{s.short}</span>
          </button>
        ))}
      </nav>
    </>
  );
}

/** an: mục chưa tới mùa (Tết) thì không bày ra, trừ khi đang mở. */
export function SubNav({ section, tab, an = [], onPick }: { section: Section; tab: Tab; an?: Tab[]; onPick: (t: Tab) => void }) {
  const s = SECTIONS.find((x) => x.key === section)!;
  if (s.tabs.length < 2) return null;
  return (
    <nav className="tabnav tabnav-sub" role="tablist" aria-label={`Các mục của ${s.label}`}>
      <div className="grp">
        {s.tabs.filter(([k]) => k === tab || !an.includes(k)).map(([k, l]) => (
          <button key={k} type="button" role="tab" aria-selected={tab === k} onClick={() => onPick(k)}>{l}</button>
        ))}
      </div>
    </nav>
  );
}
