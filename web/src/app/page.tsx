"use client";

import { useEffect, useState } from "react";
import { AccountMenu, AuthModal, SaveChartButton, SavedCharts } from "@/components/Account";
import AIChat, { AIReading } from "@/components/AIPanel";
import BirthForm, { DEFAULT_BIRTH } from "@/components/BirthForm";
import ChartGrid from "@/components/ChartGrid";
import Logo from "@/components/Logo";
import Hero from "@/components/Hero";
import ChonNgay from "@/components/ChonNgay";
import HopDoi from "@/components/HopDoi";
import Forecast from "@/components/Forecast";
import PalacePanel, { PatternList, ScoreBar } from "@/components/PalacePanel";
import { Paragraph } from "@/components/Narrative";
import Report, { ReportYear } from "@/components/Report";
import Today from "@/components/Today";
import ThanSoHoc from "@/components/ThanSoHoc";
import Tarot from "@/components/Tarot";
import BanDoSao from "@/components/BanDoSao";
import Verify from "@/components/Verify";
import { api, auth, profiles, Birth, ChartResponse, Meta, Numerology, SavedProfile, streamText, TarotPick, User, YearForecast } from "@/lib/api";

type Tab = "hom_nay" | "la_so" | "van_han" | "than_so" | "tarot" | "ban_do_sao" | "hop_doi" | "chon_ngay" | "kiem_chung" | "hoi_ai";
const TAB_GROUPS: { label: string; tabs: [Tab, string][] }[] = [
  { label: "Tử Vi", tabs: [["hom_nay", "Hôm nay"], ["la_so", "Lá số"], ["van_han", "Vận hạn"], ["hop_doi", "Hợp đôi"],
    ["chon_ngay", "Chọn ngày"], ["kiem_chung", "Kiểm chứng"]] },
  { label: "Khám phá", tabs: [["than_so", "Thần số học"], ["tarot", "Tarot"], ["ban_do_sao", "Bản đồ sao"]] },
  { label: "Hỏi đáp", tabs: [["hoi_ai", "✦ Hỏi AI"]] },
];
const STORE_KEY = "tuvi.birth";

function loadBirth(): Birth | null {
  try {
    const raw = localStorage.getItem(STORE_KEY);
    return raw ? { ...DEFAULT_BIRTH, ...JSON.parse(raw) } : null;
  } catch {
    return null;
  }
}

export default function Home() {
  const [meta, setMeta] = useState<Meta | null>(null);
  const [birth, setBirth] = useState<Birth | null>(null);
  const [initial, setInitial] = useState<Birth>(DEFAULT_BIRTH);
  const [chart, setChart] = useState<ChartResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [err, setErr] = useState("");
  const [tab, setTab] = useState<Tab>("la_so");
  const [selected, setSelected] = useState(0);
  const [highlight, setHighlight] = useState<{ positions: number[]; stars: string[] } | null>(null);
  const [yearStars, setYearStars] = useState<YearForecast | null>(null);
  const [showLuu, setShowLuu] = useState(true);
  const [ai, setAi] = useState<{ title: string; text: string; loading: boolean; error: string } | null>(null);
  const [user, setUser] = useState<User | null>(null);
  const [storedBirth, setStoredBirth] = useState<Birth | null>(null);
  const [showAuth, setShowAuth] = useState(false);
  const [savedId, setSavedId] = useState<number | null>(null);
  const [editing, setEditing] = useState<SavedProfile | null>(null);
  const [reportYear, setReportYear] = useState<ReportYear | null>(null);
  const [printing, setPrinting] = useState(false);
  const [soloTarot, setSoloTarot] = useState(false);          // rút Tarot không cần lập lá số
  const [lastTarot, setLastTarot] = useState<TarotPick | null>(null);
  const [reportNum, setReportNum] = useState<Numerology | null>(null);

  const printReport = async () => {
    if (!birth || !chart) return;
    setPrinting(true);
    try {
      const y = meta?.current_year ?? new Date().getFullYear();
      const d = await api.year(birth, y);
      setReportYear({ year: y, can_chi: d.year.can_chi, score: d.year.score, label: d.year.label, story: d.year_story, months: d.months, sao_han: d.sao_han });
      setReportNum(await api.numerology(birth, y).catch(() => null));
    } catch {
      setReportYear(null);
    }
    setTimeout(() => { window.print(); setPrinting(false); }, 300);
  };
  const [savedRefresh, setSavedRefresh] = useState(0);

  useEffect(() => {
    auth.me().then((d) => setUser(d.user)).catch(() => {});
    api.meta().then(setMeta).catch(() => {});
    if (new URLSearchParams(window.location.search).get("xem") === "tarot") setSoloTarot(true);
    const saved = loadBirth();
    if (saved) {
      setInitial(saved);
      setStoredBirth(saved);
      if (new URLSearchParams(window.location.search).get("tab") === "hom_nay") submit(saved, null, "hom_nay");
    }
  }, []);

  const openSaved = (p: SavedProfile) => {
    setEditing(p);
    setInitial(p.birth);
    submit(p.birth, p.id, "hom_nay");
  };

  const submit = async (b: Birth, fromSaved: number | null = null, openTab: Tab = "la_so") => {
    setLoading(true);
    setErr("");
    if (!meta) api.meta().then(setMeta).catch(() => {});
    try {
      const c = await api.chart(b);
      setChart(c);
      setBirth(b);
      setInitial(b);
      setSelected(c.info.menh_pos);
      setHighlight(null);
      setYearStars(c.year);
      setAi(null);
      setSavedId(fromSaved);
      setTab(openTab);
      // Nếu lá số này đã lưu trong tài khoản thì đánh dấu, tránh lưu trùng
      if (!fromSaved && user) {
        const key = (x: Birth) => JSON.stringify([x.gender, x.year, x.month, x.day, x.hour, x.minute, x.calendar, x.lunar_leap]);
        profiles.list().then((d) => {
          const same = d.profiles.find((p) => key(p.birth) === key(b));
          if (same) { setSavedId(same.id); setEditing(same); }
        }).catch(() => {});
      }
      setStoredBirth(b);
      try { localStorage.setItem(STORE_KEY, JSON.stringify(b)); } catch {}
    } catch (e) {
      setErr((e as Error).message);
    } finally {
      setLoading(false);
    }
  };

  const runAI = async (title: string, body: Record<string, unknown>) => {
    if (!birth) return;
    setAi({ title, text: "", loading: true, error: "" });
    let acc = "";
    try {
      await streamText("/api/ai/reading", { birth, ...body }, (t) => {
        acc += t;
        setAi({ title, text: acc, loading: true, error: "" });
      });
      setAi({ title, text: acc, loading: false, error: "" });
    } catch (e) {
      setAi({ title, text: acc, loading: false, error: (e as Error).message });
    }
  };

  const reading = chart?.reading.palaces.find((p) => p.pos === selected);
  const narrative = chart?.detailed.palaces.find((p) => p.pos === selected);
  const currentYear = meta?.current_year ?? new Date().getFullYear();
  const aiEnabled = !!meta?.ai_enabled;

  return (
    <>
    <header className="no-print sticky top-0 z-30 border-b backdrop-blur-md"
      style={{ borderColor: "var(--line)", background: "color-mix(in srgb, var(--bg) 82%, transparent)" }}>
      <div className="mx-auto w-full max-w-6xl px-4 py-2.5 sm:py-3 flex items-center justify-between gap-2">
        <button type="button" className="m-0" aria-label="Về trang chủ" onClick={() => { setChart(null); setBirth(null); setSoloTarot(false); }}>
          <Logo />
        </button>
        <div className="flex gap-1.5 sm:gap-2 items-center justify-end">
          {chart && birth && (
            <SaveChartButton user={user} birth={birth} savedId={savedId} onLogin={() => setShowAuth(true)}
              editing={editing && editing.id !== savedId ? editing : null}
              onSaved={(p) => { setSavedId(p.id); setEditing(p); setSavedRefresh((x) => x + 1); }} />
          )}
          {chart && (
            <button type="button" className="btn-ghost" onClick={printReport} disabled={printing}>
              {printing ? "Đang chuẩn bị…" : <>⎙<span className="hidden sm:inline"> In / PDF</span></>}
            </button>
          )}
          {chart && (
            <button type="button" className="btn-ghost" aria-label="Lập lá số khác" onClick={() => { setChart(null); setBirth(null); }}>
              ←<span className="hidden sm:inline"> Lá số khác</span>
            </button>
          )}
          <AccountMenu user={user} onLogin={() => setShowAuth(true)} onUser={(u) => { setUser(u); setSavedId(null); setEditing(null); }} />
        </div>
      </div>
    </header>
    <main className="no-print mx-auto w-full max-w-6xl px-4 py-6 sm:py-10 grid gap-6">
      {showAuth && <AuthModal onClose={() => setShowAuth(false)} onUser={setUser} />}

      {err && <div className="card p-3 text-bad text-sm">{err}</div>}

      {!chart && soloTarot && (
        <div className="grid gap-3 max-w-5xl w-full mx-auto">
          <button type="button" className="btn-ghost justify-self-start" onClick={() => setSoloTarot(false)}>← Về trang chính</button>
          <Tarot aiEnabled={aiEnabled} user={user} onLogin={() => setShowAuth(true)} onReading={setLastTarot} />
        </div>
      )}

      {!chart && !soloTarot && (
        <>
          <Hero onStart={() => document.getElementById("lap-la-so")?.scrollIntoView({ behavior: "smooth", block: "start" })}
            onTarot={() => { setSoloTarot(true); window.scrollTo({ top: 0 }); }} />
          <div className="ornament mt-4">✦ Lập lá số của bạn ✦</div>
          <div id="lap-la-so" className="grid lg:grid-cols-[1.1fr_1fr] gap-6 items-start scroll-mt-24">
            <div className="grid gap-4">
              {storedBirth && <Today birth={storedBirth} compact onOpen={() => submit(storedBirth, null, "hom_nay")} />}
              <BirthForm key={JSON.stringify(initial)} initial={initial} loading={loading} onSubmit={(b) => submit(b)} />
              <SavedCharts user={user} refreshKey={savedRefresh} onOpen={openSaved} onLogin={() => setShowAuth(true)} />
            </div>
            <div className="grid gap-3 text-sm">
              {[
                ["1", "Chính xác & minh bạch", "An đủ ~110 sao theo Nam phái, xử lý tháng nhuận, giờ Tý, lịch Việt Nam trước 1968. Đối chiếu tự động với hàng nghìn lá số."],
                ["2", "Luận có căn cứ", "Mỗi nhận định ghi rõ sao nào, cung nào, cách cục nào — bấm vào là thấy ngay trên lá số."],
                ["3", "Kiểm chứng quá khứ", "Trả lời vài câu về những năm đã qua để biết lá số khớp với đời bạn bao nhiêu phần trăm."],
                ["4", "Đồng hành từng tháng", "Điểm vận từng năm, từng tháng, lịch ngày thuận / cẩn trọng và việc nên làm cụ thể."],
              ].map(([n, t, d]) => (
                <div key={t} className="card p-4 flex gap-4 items-start">
                  <span className="font-serif text-2xl font-bold leading-none" style={{ color: "var(--gold)" }}>{n}</span>
                  <div>
                    <div className="font-serif font-bold text-base">{t}</div>
                    <div className="text-muted leading-relaxed">{d}</div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </>
      )}

      {chart && birth && (
        <>
          <div className="grid gap-3">
            <div className="flex flex-wrap items-baseline gap-x-3 gap-y-1">
              <h2 className="font-serif text-2xl sm:text-3xl font-bold">{chart.info.name || "Lá số của bạn"}</h2>
              <span className="text-sm text-muted">{chart.info.am_duong} · tuổi {chart.info.can_chi.nam} · {chart.info.ban_menh.ten} · {chart.info.cuc.ten}</span>
            </div>
            <nav className="tabnav card px-1 py-1" role="tablist" aria-label="Các phần của lá số">
              {TAB_GROUPS.map((g) => (
                <div key={g.label} className="grp">
                  <span className="grp-label hidden sm:inline">{g.label}</span>
                  {g.tabs.map(([k, l]) => (
                    <button key={k} type="button" role="tab" aria-selected={tab === k} onClick={() => setTab(k)}>{l}</button>
                  ))}
                </div>
              ))}
            </nav>
          </div>

          {/* Thần số học và Tarot không dùng lá số Tử Vi → ẩn lá số, nội dung chiếm trọn bề ngang */}
          <div className={`grid gap-6 items-start ${["than_so", "tarot", "ban_do_sao"].includes(tab) ? "max-w-5xl w-full mx-auto" : "lg:grid-cols-[minmax(0,1.35fr)_minmax(0,1fr)]"}`}>
            <div className={`${["than_so", "tarot", "ban_do_sao"].includes(tab) ? "hidden" : tab === "hom_nay" ? "hidden lg:grid" : "grid"} gap-3 lg:sticky lg:top-4`}>
              <ChartGrid
                palaces={chart.palaces}
                info={chart.info}
                selected={selected}
                onSelect={(p) => { setSelected(p); setHighlight(null); if (tab !== "la_so") setTab("la_so"); }}
                highlight={highlight}
                luu={showLuu ? yearStars?.luu_stars : undefined}
                luuLabel={showLuu && yearStars ? `Sao lưu năm ${yearStars.year} (${yearStars.can_chi})` : undefined}
              />
              <div className="flex flex-wrap gap-2 text-xs text-muted items-center">
                <button type="button" className="btn-ghost" aria-pressed={showLuu} onClick={() => setShowLuu((v) => !v)}>
                  Hiện sao lưu năm
                </button>
                {highlight && <button type="button" className="btn-ghost" onClick={() => setHighlight(null)}>Bỏ tô sáng</button>}
                <span><span className="text-good">■</span> cát tinh / miếu vượng · <span className="text-bad">■</span> sát tinh / hãm · số góc phải là tuổi bắt đầu đại vận</span>
              </div>
            </div>

            <div className="grid gap-4">
              {ai && (
                <div className="card p-5 grid gap-2">
                  <div className="flex justify-between items-center">
                    <h3 className="font-serif font-bold text-lg">{ai.title}</h3>
                    <button type="button" className="btn-ghost" onClick={() => setAi(null)}>Đóng</button>
                  </div>
                  <AIReading text={ai.text} loading={ai.loading} error={ai.error} />
                </div>
              )}

              {tab === "la_so" && (
                <>
                  {chart.detailed.personal.length > 0 && selected === chart.info.menh_pos && (
                    <div className="card p-5 grid gap-2 border-gold">
                      <h3 className="font-serif font-bold text-lg">Dành riêng cho bạn</h3>
                      {chart.detailed.personal.map((p, i) => <Paragraph key={i} p={p} onHighlight={setHighlight} />)}
                      {!(birth.context && Object.values(birth.context).some((v) => (Array.isArray(v) ? v.length : v))) && (
                        <p className="text-xs text-muted">Mẹo: bấm “← Lập lá số khác” và thêm Bối cảnh của bạn để luận giải nói đúng hoàn cảnh hơn.</p>
                      )}
                    </div>
                  )}
                  {selected === chart.info.menh_pos && (
                    <div className="card p-5 grid gap-3">
                      <h3 className="font-serif font-bold text-lg">Tổng quan lá số</h3>
                      {chart.reading.overview.lines.map((l) => <p key={l} className="text-sm">{l}</p>)}
                      <div className="grid gap-2">
                        {Object.entries(chart.reading.domains).map(([k, v]) => <ScoreBar key={k} label={v.label} score={v.score} />)}
                      </div>
                      <PatternList patterns={chart.reading.overview.patterns} onHighlight={setHighlight} />
                      <button type="button" className="btn justify-self-start" disabled={!aiEnabled}
                        onClick={() => runAI("Luận tổng quan lá số", { task: "tong_quan" })}>✦ Luận tổng quan bằng AI</button>
                    </div>
                  )}
                  {reading && (
                    <PalacePanel reading={reading} narrative={narrative} onHighlight={setHighlight} aiEnabled={aiEnabled}
                      onAskAI={() => runAI(`Luận cung ${reading.cung}`, { task: "cung", cung: reading.cung })} />
                  )}
                </>
              )}

              {tab === "van_han" && (
                <Forecast birth={birth} chart={chart} currentYear={currentYear} onYearStars={setYearStars} aiEnabled={aiEnabled}
                  onHighlight={setHighlight}
                  onAskAI={(task, year, month) => runAI(task === "nam" ? `Vận hạn năm ${year}` : `Vận hạn tháng ${month}/${year}`, { task, year, month })} />
              )}

              {tab === "hom_nay" && <Today birth={birth} onHighlight={setHighlight} />}

              {tab === "than_so" && <ThanSoHoc birth={birth} currentYear={currentYear} />}

              {tab === "ban_do_sao" && <BanDoSao birth={birth} />}

              {tab === "tarot" && <Tarot aiEnabled={aiEnabled} user={user} onLogin={() => setShowAuth(true)} onReading={setLastTarot} />}

              {tab === "hop_doi" && <HopDoi birth={birth} user={user} kinds={meta?.compat_kinds ?? {}} />}

              {tab === "chon_ngay" && <ChonNgay birth={birth} user={user} purposes={meta?.purposes ?? {}}
                hairModes={meta?.hair_modes ?? { thuong: "Cắt tỉa thường ngày" }} onHighlight={setHighlight} />}

              {tab === "kiem_chung" && (
                <Verify birth={birth} eventKinds={meta?.event_kinds ?? {}} onHighlight={setHighlight} />
              )}

              {tab === "hoi_ai" && <AIChat birth={birth} enabled={aiEnabled} tarot={lastTarot} />}

              <p className="text-xs text-muted">{chart.reading.overview.disclaimer}</p>
            </div>
          </div>
        </>
      )}
    </main>
    {chart && <Report chart={chart} year={reportYear} num={reportNum} />}
    <footer className="no-print mt-8 border-t" style={{ borderColor: "var(--line)" }}>
      <div className="mx-auto w-full max-w-6xl px-4 py-6 flex flex-wrap items-center justify-between gap-3 text-xs text-muted">
        <span className="font-serif">Minh Giải — Tử vi có căn cứ. Mang tính tham khảo, không thay lời khuyên chuyên môn.</span>
        <span className="flex gap-4">
          <a href="/dieu-khoan" className="underline">Điều khoản sử dụng</a>
          <a href="/bao-mat" className="underline">Chính sách bảo mật</a>
        </span>
      </div>
    </footer>
    </>
  );
}