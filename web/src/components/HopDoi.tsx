"use client";

import { useState } from "react";
import ScoreDial, { ScoreNote } from "./ScoreDial";
import { api, Birth, CompatResult, track, User } from "@/lib/api";
import { RichText } from "./Narrative";
import PartnerPicker from "./PartnerPicker";
import { KeyFacts, Sources } from "./Section";
import { ghepCap, useDsHoSo } from "./HoSo";
import { cungNguoi } from "@/lib/nha";
import { tuoiTron } from "@/lib/ngay";

const tone = (s: number) => (s >= 60 ? "var(--good)" : s >= 45 ? "var(--gold)" : "var(--bad)");

export default function HopDoi({ birth, user, kinds }: { birth: Birth; user: User | null; kinds: Record<string, string> }) {
  const [partner, setPartner] = useState<Birth | null>(null);
  const [kind, setKind] = useState("tinh_cam");
  const [res, setRes] = useState<CompatResult | null>(null);
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState(false);
  const ds = useDsHoSo(user);

  const run = async (p: Birth | null = partner, k = kind) => {
    if (!p) return;
    track("hop_doi", "hop_doi", `${kinds[k] ?? k} với ${p.name || "(không tên)"} — ${p.day}/${p.month}/${p.year}`);
    setBusy(true);
    setErr("");
    try {
      setRes(await api.compat(birth, p, k));
    } catch (e) {
      setErr((e as Error).message);
    } finally {
      setBusy(false);
    }
  };

  const doiKieu = (k: string) => {
    const cu = partner && ds.find((p) => cungNguoi(p.birth, partner));
    setKind(k); setRes(null); setErr("");
    if (cu && !ghepCap(ds, birth, k === "tinh_cam")(cu)) setPartner(null); else run(partner, k);
  };

  if (tuoiTron(birth) < 18) return (
    <div className="card p-5 grid gap-3">
      <h3 className="dau-the">Xem hợp đôi</h3>
      <p>Mục này so chuyện vợ chồng, yêu đương và làm ăn, nên cả hai người phải đủ 18 tuổi. Bấm «Đổi» ở đầu trang để mở hồ sơ người lớn.</p>
    </div>
  );

  return (
    <div className="grid gap-4">
      <div className="card p-5 grid gap-4">
        <h3 className="dau-the">Xem hợp đôi</h3>
        <p className="text-sm text-muted">
          So tuổi rồi so hai lá số: ai đỡ được ai việc gì, chỗ nào dễ giận nhau, và năm nào thuận cho cả hai.
        </p>
        <div className="flex flex-wrap gap-2">
          {Object.entries(kinds).map(([k, l]) => (
            <button key={k} type="button" className="btn-ghost" aria-pressed={kind === k} onClick={() => doiKieu(k)}>{l}</button>
          ))}
        </div>
        <PartnerPicker user={user} exclude={birth} value={partner} title="Chọn người cần xem cùng" loc={ghepCap(ds, birth, kind === "tinh_cam")}
          onChange={(p) => { setPartner(p); if (p) run(p); }} />
        {partner && (
          <button type="button" className="btn justify-self-start" disabled={busy} onClick={() => run()}>
            {busy ? "Đang so lá số…" : "Xem lại với lựa chọn hiện tại"}
          </button>
        )}
        {err && <p className="text-bad text-sm">{err}</p>}
      </div>

      {res && (
        <KeyFacts title="Tóm tắt kết quả" facts={[
          { label: "Mức hợp", value: `${res.score}/100`, note: res.label, score: res.score },
          { label: "Kiểu xem", value: res.kind },
          { label: "Điểm hợp", value: String(res.summary.good), note: "căn cứ thuận" },
          { label: "Cần lưu ý", value: String(res.summary.bad), note: "căn cứ nghịch" },
        ]} />
      )}

      {res && (
        <div className="card p-5 grid gap-4">
          <div className="grid sm:grid-cols-[auto_1fr] gap-4 items-center">
            <ScoreDial score={res.score} label={res.label} />
            <div className="text-sm grid gap-1">
              <div className="font-semibold text-tieude">{res.kind}</div>
              <div>{res.a.name}: tuổi {res.a.tuoi} · mệnh {res.a.menh}</div>
              <div>{res.b.name}: tuổi {res.b.tuoi} · mệnh {res.b.menh}</div>
              <ScoreNote />
            </div>
          </div>
          <section className="rounded-lg bg-gold-soft p-4 grid gap-2">
            <h4 className="font-serif font-bold text-lg leading-snug">Chốt lại</h4>
            {res.advice.map((a) => <p key={a} className="leading-relaxed">{a}</p>)}
          </section>
          {res.sections.map((s) => (
            <section key={s.key} className="grid gap-2">
              <h4 className="font-serif font-bold text-lg leading-snug">{s.title}</h4>
              {s.paragraphs.map((p, i) => (
                <div key={i} className="text-sm leading-relaxed border-l-2 pl-3"
                  style={{ borderColor: p.tone > 0 ? "var(--good)" : p.tone < 0 ? "var(--bad)" : "var(--line)" }}>
                  <RichText text={p.text} />
                  {p.basis && <div className="text-xs text-muted mt-0.5">Căn cứ: {p.basis}</div>}
                </div>
              ))}
            </section>
          ))}
          <section className="grid gap-2">
            <h4 className="font-serif font-bold text-lg leading-snug">Vận {res.mang} của hai người trong {res.years.length} năm tới</h4>
            <div className="flex items-end gap-2 h-36">
              {res.years.map((y) => (
                <div key={y.year} className="flex-1 flex flex-col items-center justify-end h-full">
                  <span className="text-[10px] tabular-nums text-muted">{y.both}</span>
                  <div className="w-full rounded-t-md" style={{ height: `${Math.max(6, y.both)}%`, background: tone(y.both) }} />
                  <span className="text-xs mt-1">{y.year}</span>
                  <span className="text-[11px] tabular-nums text-muted whitespace-nowrap">{y.a} · {y.b}</span>
                </div>
              ))}
            </div>
            <p className="text-xs text-muted">Hàng số nhỏ dưới mỗi năm: điểm của {res.a.name || "người thứ nhất"} · {res.b.name || "người thứ hai"}. Cột là mức chung, nghiêng về người thấp hơn.</p>
          </section>
          {res.than_so_hoc && (
            <section className="grid gap-2">
              <h4 className="font-serif font-bold text-lg leading-snug">Góc nhìn thần số học (số chủ đạo {res.than_so_hoc.a} và {res.than_so_hoc.b})</h4>
              {res.than_so_hoc.paragraphs.map((p, i) => (
                <div key={i} className="text-sm leading-relaxed border-l-2 pl-3"
                  style={{ borderColor: p.tone > 0 ? "var(--good)" : p.tone < 0 ? "var(--bad)" : "var(--line)" }}>{p.text}</div>
              ))}
              <p className="text-xs text-muted">Căn cứ: {res.than_so_hoc.nguon}. Phần này không tính vào điểm hợp đôi theo Tử Vi.</p>
            </section>
          )}
          <p className="text-xs text-muted">{res.note}</p>
        </div>
      )}

      <Sources method="So tuổi (can chi, ngũ hành nạp âm, xung – hợp) kết hợp đối chiếu lá số hai người (cung Phu Thê/Nô Bộc, Tứ Hóa chiếu nhau) và vận năm chung."
        items={[
          "Tuổi, nạp âm, lục xung – lục hợp – tam hợp: lịch pháp truyền thống.",
          "Đối chiếu lá số: Tử Vi Đẩu Số Nam phái.",
          "Góc nhìn thần số học (số chủ đạo): David A. Phillips — chỉ để tham khảo, không cộng vào điểm.",
        ]} />
    </div>
  );
}
