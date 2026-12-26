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
import VanThang from "@/components/VanThang";
import PalacePanel, { PatternList, ScoreBar } from "@/components/PalacePanel";
import { Paragraph } from "@/components/Narrative";
import Report, { ReportYear } from "@/components/Report";
import Today from "@/components/Today";
import ThanSoHoc from "@/components/ThanSoHoc";
import Tarot from "@/components/Tarot";
import BanDoSao from "@/components/BanDoSao";
import Verify from "@/components/Verify";
import { MainNav, SECTIONS, Section, SubNav, Tab, sectionOf } from "@/components/AppNav";
import { KeyFacts, Sources } from "@/components/Section";
import TrialNotice from "@/components/TrialNotice";
import GopY from "@/components/GopY";
import GlossaryPanel from "@/components/Glossary";
import CanLuong from "@/components/CanLuong";
import KinhDich from "@/components/KinhDich";
import ThienBan from "@/components/ThienBan";
import { BAN_TINH, khoiDong } from "@/lib/engine";
import { boSungNhac, capNhatNhac } from "@/lib/nhac";
import { api, auth, profiles, setTrackProfile, track, Birth, ChartResponse, Meta, Numerology, SavedProfile, streamText, TarotPick, User, UserContext, YearForecast } from "@/lib/api";

const ALL_TABS = SECTIONS.flatMap((s) => s.tabs.map(([k]) => k));
const CHART_TABS: Tab[] = ["la_so", "van_han", "kiem_chung"];   // các mục cần nhìn lá số bên cạnh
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
  const [tab, setTab] = useState<Tab>("hom_nay");
  const [selected, setSelected] = useState(0);
  const [highlight, setHighlight] = useState<{ positions: number[]; stars: string[] } | null>(null);
  const [yearStars, setYearStars] = useState<YearForecast | null>(null);
  const [showLuu, setShowLuu] = useState(true);
  const [gridOpen, setGridOpen] = useState(false);   // điện thoại: lá số thu gọn ở các mục không phải «Lá số»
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
    track("pdf", tab);
    setPrinting(true);
    try {
      const y = meta?.current_year ?? new Date().getFullYear();
      const d = await api.year(birth, y);
      setReportYear({ year: y, can_chi: d.year.can_chi, score: d.year.score, label: d.year.label, story: d.year_story, months: d.months, sao_han: d.sao_han,
        chot: Object.fromEntries((d.nam?.tung_thang ?? []).map((t) => [t.label, t.chot])) });
      setReportNum(await api.numerology(birth, y).catch(() => null));
    } catch {
      setReportYear(null);
    }
    setTimeout(() => { window.print(); setPrinting(false); }, 300);
  };
  const [thangMo, setThangMo] = useState<{ year: number; label: string } | null>(null);   // tháng được bấm từ mục khác
  const moThang = (year: number, label: string) => { setThangMo({ year, label }); setTab("van_thang"); window.scrollTo({ top: 0 }); };
  const [savedRefresh, setSavedRefresh] = useState(0);

  useEffect(() => {
    if (BAN_TINH) { khoiDong(); setTimeout(() => boSungNhac().catch((e) => console.warn("nhắc:", e)), 5000); }
    else auth.me().then((d) => setUser(d.user)).catch(() => {});
    track("open_app", "", document.referrer ? `từ ${new URL(document.referrer).hostname}` : "");
    api.meta().then(setMeta).catch(() => {});
    const q = new URLSearchParams(window.location.search);
    const want = q.get("tab") as Tab | null;
    const saved = loadBirth();
    if (saved) { setInitial(saved); setStoredBirth(saved); }
    if (q.get("xem") === "tarot" || (want === "tarot" && !saved)) { setSoloTarot(true); setTab("tarot"); }
    else if (saved && want && ALL_TABS.includes(want)) submit(saved, null, want);
  }, []);

  // Ghi mục đang xem lên địa chỉ trang: tải lại / chia sẻ / nút Quay lại đều về đúng chỗ
  useEffect(() => {
    if (chart || soloTarot) track("view", tab);
  }, [tab, chart, soloTarot]);

  useEffect(() => {
    if (!chart && !soloTarot) return;
    const url = `?tab=${tab}`;
    if (window.location.search !== url) window.history.replaceState(null, "", url);
  }, [tab, chart, soloTarot]);

  const goHome = () => { setChart(null); setBirth(null); setSoloTarot(false); window.history.replaceState(null, "", "/"); };
  const goForm = () => {
    goHome();
    setTimeout(() => document.getElementById("ho-so")?.scrollIntoView({ behavior: "smooth", block: "start" }), 50);
  };
  // Chọn một mục chính: mục cần ngày sinh mà chưa có hồ sơ → mở hồ sơ đã lưu, hoặc đưa tới ô nhập
  const pickSection = (sec: Section) => {
    const first = SECTIONS.find((x) => x.key === sec)!.tabs[0][0];
    if (chart) { setTab(first); window.scrollTo({ top: 0 }); return; }
    if (sec === "tarot") { setSoloTarot(true); setTab("tarot"); window.scrollTo({ top: 0 }); return; }
    if (storedBirth) submit(storedBirth, null, first);
    else goForm();
  };

  const openSaved = (p: SavedProfile) => {
    setEditing(p);
    setInitial(p.birth);
    submit(p.birth, p.id, "hom_nay");
  };

  const submit = async (b: Birth, fromSaved: number | null = null, openTab: Tab = "la_so") => {
    setLoading(true);
    setErr("");
    if (BAN_TINH) setInitial(b);       // màn hình chờ thay chỗ ô nhập: giữ lại những gì vừa gõ nếu có lỗi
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
      setTrackProfile(b);
      track("open_profile", openTab);
      try { localStorage.setItem(STORE_KEY, JSON.stringify(b)); } catch {}
      if (BAN_TINH) capNhatNhac(b).catch((e) => console.warn("nhắc:", e));
    } catch (e) {
      setErr((e as Error).message);
    } finally {
      setLoading(false);
    }
  };

  /** Trả lời câu hỏi nhanh ở mục Hôm nay: đổi bối cảnh mà không mở lại hồ sơ, không nhảy mục. */
  const luuBoiCanh = (context: UserContext) => {
    if (!birth) return;
    const b = { ...birth, context };
    setBirth(b); setInitial(b); setStoredBirth(b);
    try { localStorage.setItem(STORE_KEY, JSON.stringify(b)); } catch {}
    if (BAN_TINH) capNhatNhac(b).catch((e) => console.warn("nhắc:", e));
    if (savedId && editing?.id === savedId) profiles.update(savedId, editing.label, editing.relation, b).catch(() => {});
    api.chart(b).then(setChart).catch(() => {});        // phần luận cung cũng viết theo bối cảnh mới
  };

  const runAI = async (title: string, body: Record<string, unknown>) => {
    if (!birth) return;
    track("ai_reading", tab, title);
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

  const appMode = !!chart || soloTarot;
  const section = sectionOf(tab);
  const sec = SECTIONS.find((x) => x.key === section)!;
  const showGrid = !!chart && CHART_TABS.includes(tab);
  const menhP = chart?.palaces.find((p) => p.pos === chart.info.menh_pos);
  const doms = chart ? Object.values(chart.reading.domains).sort((a, b) => b.score - a.score) : [];
  const who = birth ?? (soloTarot ? null : storedBirth);
  const birthLine = (b: Birth) =>
    `${String(b.day).padStart(2, "0")}/${String(b.month).padStart(2, "0")}/${b.year}${b.calendar === "am" ? " (âm lịch)" : ""} · ${String(b.hour).padStart(2, "0")}:${String(b.minute ?? 0).padStart(2, "0")}`;

  return (
    <>
    <header className="no-print sticky top-0 z-30 border-b backdrop-blur-md"
      style={{ borderColor: "var(--line)", background: "color-mix(in srgb, var(--bg) 90%, transparent)" }}>
      <div className="mx-auto w-full max-w-6xl px-4 py-2.5 sm:py-3 flex items-center justify-between gap-2">
        <button type="button" className="m-0 shrink-0" aria-label="Về trang chủ" onClick={goHome}>
          <Logo tagline={!appMode} compact={appMode} />
        </button>
        <div className="flex gap-1.5 sm:gap-2 items-center justify-end min-w-0">
          {appMode && who && (
            <span className="profile-chip">
              <span className="who"><b>{who.name || "Hồ sơ"}</b><span className="hidden lg:inline text-muted"> · {birthLine(who)}</span></span>
              <button type="button" className="btn-ghost !py-1 !px-2.5 text-xs" onClick={goForm}>Đổi</button>
            </span>
          )}
          {!BAN_TINH && chart && birth && (
            <SaveChartButton user={user} birth={birth} savedId={savedId} onLogin={() => setShowAuth(true)}
              editing={editing && editing.id !== savedId ? editing : null}
              onSaved={(p) => { setSavedId(p.id); setEditing(p); setSavedRefresh((x) => x + 1); }} />
          )}
          {chart && (
            <span className="hidden sm:block">
              <button type="button" className="btn-ghost" onClick={printReport} disabled={printing}>
                {printing ? "Đang chuẩn bị…" : "Tải PDF"}
              </button>
            </span>
          )}
          {!BAN_TINH && <AccountMenu user={user} onLogin={() => setShowAuth(true)} onUser={(u) => { setUser(u); setSavedId(null); setEditing(null); }} />}
        </div>
      </div>
    </header>

    <main className={`no-print mx-auto w-full max-w-6xl px-4 py-5 sm:py-8 grid gap-5 ${appMode ? "has-bottom-nav" : ""}`}>
      {showAuth && <AuthModal onClose={() => setShowAuth(false)} onUser={setUser} />}
      {!BAN_TINH && <TrialNotice raised={appMode} />}
      {!BAN_TINH && <GopY section={appMode ? tab : "trang_chu"} raised={appMode} />}
      {err && <div className="card p-3 text-bad text-sm">{err}</div>}

      {/* ================= TRANG CHỦ ================= */}
      {BAN_TINH && !appMode && loading && (
        <div className="espresso rounded min-h-[70vh] grid place-content-center justify-items-center gap-6 p-6 text-center" role="status">
          <ThienBan className="w-56 quay" />
          <div className="grid gap-1.5">
            <p className="font-serif text-2xl">Đang lập lá số</p>
            <p className="text-sm text-muted">Lần đầu cần tải khoảng 6 MB, những lần sau sẽ nhanh.</p>
          </div>
        </div>
      )}
      {!appMode && !(BAN_TINH && loading) && (
        <>
          {storedBirth && (
            <div className="card p-4 flex flex-wrap items-center justify-between gap-3">
              <div className="text-sm">
                <div className="eyebrow">Chào bạn quay lại</div>
                <div className="font-serif font-bold text-lg">{storedBirth.name || "Hồ sơ gần nhất"}</div>
                <div className="text-muted">{birthLine(storedBirth)}</div>
              </div>
              <button type="button" className="btn" disabled={loading} onClick={() => submit(storedBirth, null, "hom_nay")}>
                {loading ? "Đang mở…" : "Mở hồ sơ →"}
              </button>
            </div>
          )}
          <Hero onStart={goForm} onPick={pickSection} />

          <section id="ho-so" className="grid gap-5 scroll-mt-24">
            <div className="ornament">Lập lá số</div>
            <div className="grid lg:grid-cols-[1.15fr_1fr] gap-6 items-start">
              <div className="grid gap-4">
                <BirthForm key={JSON.stringify(initial)} initial={initial} loading={loading} onSubmit={(b) => submit(b, null, "hom_nay")} />
                {!BAN_TINH && <SavedCharts user={user} refreshKey={savedRefresh} onOpen={openSaved} onLogin={() => setShowAuth(true)} />}
              </div>
              <div className="card p-5 grid gap-4">
                <h3 className="font-serif font-bold text-lg">Cách dùng</h3>
                {[
                  ["1", "Nhập hồ sơ một lần", `Họ tên, giới tính, ngày giờ sinh. Cả bốn hệ thống dùng chung hồ sơ này; Bản đồ sao hỏi thêm nơi sinh.${BAN_TINH ? " Thông tin chỉ nằm trên máy bạn." : ""}`],
                  ["2", "Chọn hệ thống muốn xem", "Hôm nay · Tử Vi · Thần số học · Bản đồ sao · Tarot — chuyển qua lại bằng thanh điều hướng, không phải nhập lại."],
                  ["3", BAN_TINH ? "Xem căn cứ" : "Xem căn cứ, hỏi thêm", `Mỗi nhận định ghi rõ nguồn (sao, cung, con số, hành tinh, lá bài). ${BAN_TINH ? "Vào Tử Vi › Kiểm chứng để so với chuyện đã xảy ra." : "Còn thắc mắc thì hỏi AI."}`],
                ].map(([n, t, d]) => (
                  <div key={n} className="flex gap-3 items-start text-sm">
                    <span className="w-7 h-7 shrink-0 rounded-full border grid place-items-center font-serif text-sm"
                      style={{ borderColor: "var(--line-strong)", color: "var(--accent)" }}>{n}</span>
                    <div><div className="font-semibold">{t}</div><div className="text-muted leading-relaxed">{d}</div></div>
                  </div>
                ))}
                <p className="text-xs text-muted border-t pt-3" style={{ borderColor: "var(--line)" }}>
                  Chỉ muốn rút Tarot? <button type="button" className="underline text-accent" onClick={() => pickSection("tarot")}>Rút bài ngay</button> — không cần ngày sinh.
                </p>
              </div>
            </div>
          </section>
        </>
      )}

      {/* ================= TRONG APP ================= */}
      {appMode && (
        <>
          <MainNav active={section} onPick={pickSection} hasBirth={!!chart} />

          <div className="grid gap-3">
            <div className="flex flex-wrap items-baseline justify-between gap-x-4 gap-y-1">
              <div className="grid gap-0.5">
                <h2 className="font-serif text-2xl sm:text-3xl font-bold">{sec.label}</h2>
                <p className="text-sm text-muted">{sec.desc}</p>
              </div>
              {section === "tu_vi" && chart && (
                <span className="text-sm text-muted">{chart.info.am_duong} · tuổi {chart.info.can_chi.nam} · {chart.info.ban_menh.ten} · {chart.info.cuc.ten}</span>
              )}
            </div>
            <SubNav section={section} tab={tab} onPick={setTab} />
          </div>

          {!chart && sec.needsBirth && (
            <div className="card p-5 grid gap-3 text-sm">
              <p>Phần này cần ngày giờ sinh.</p>
              <button type="button" className="btn justify-self-start" onClick={goForm}>Nhập hồ sơ →</button>
            </div>
          )}

          <div className={`grid gap-6 items-start ${showGrid ? "lg:grid-cols-[minmax(0,1.35fr)_minmax(0,1fr)]" : "max-w-5xl w-full mx-auto"}`}>
            {showGrid && chart && tab !== "la_so" && (
              <button type="button" className="btn-ghost justify-self-start lg:hidden" aria-expanded={gridOpen}
                onClick={() => setGridOpen((v) => !v)}>{gridOpen ? "▴ Ẩn lá số" : "▾ Xem lá số"}</button>
            )}
            {showGrid && chart && (
              <div className={`${tab !== "la_so" && !gridOpen ? "hidden lg:grid" : "grid"} gap-3 lg:sticky lg:top-24`}>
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
            )}

            <div className="grid gap-4 min-w-0">
              {ai && chart && (
                <div className="card p-5 grid gap-2">
                  <div className="flex justify-between items-center">
                    <h3 className="font-serif font-bold text-lg">{ai.title}</h3>
                    <button type="button" className="btn-ghost" onClick={() => setAi(null)}>Đóng</button>
                  </div>
                  <AIReading text={ai.text} loading={ai.loading} error={ai.error} />
                </div>
              )}

              {chart && birth && tab === "la_so" && (
                <>
                  {menhP && (
                    <KeyFacts facts={[
                      { label: "Cung Mệnh", value: menhP.stars.filter((s) => s.group === "chinh").map((s) => s.name).join(", ") || "Vô chính diệu",
                        note: `tại ${menhP.can} ${menhP.chi}` },
                      { label: "Thân cư", value: chart.info.than_cu, note: `Mệnh chủ ${chart.info.menh_chu} · Thân chủ ${chart.info.than_chu}` },
                      { label: "Bản mệnh · Cục", value: chart.info.ban_menh.ten, note: `${chart.info.cuc.ten} · ${chart.info.menh_cuc}` },
                      ...(doms.length ? [{ label: "Mạnh nhất", value: doms[0].label, score: doms[0].score,
                        note: `${doms[0].score}/100 · cần lưu ý: ${doms[doms.length - 1].label.toLowerCase()} (${doms[doms.length - 1].score})` }] : []),
                    ]} />
                  )}
                  {chart.detailed.personal.length > 0 && selected === chart.info.menh_pos && (
                    <div className="card p-5 grid gap-2 border-gold">
                      <h3 className="font-serif font-bold text-lg">Dành riêng cho bạn</h3>
                      {chart.detailed.personal.map((p, i) => <Paragraph key={i} p={p} onHighlight={setHighlight} />)}
                      {!(birth.context && Object.values(birth.context).some((v) => (Array.isArray(v) ? v.length : v))) && (
                        <p className="text-xs text-muted">Mẹo: bấm «Đổi» ở đầu trang và thêm Bối cảnh của bạn để luận giải nói đúng hoàn cảnh hơn.</p>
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
                      {chart.reading.overview.patterns.length > 0 && <h4 className="font-serif font-bold">Cách cục ở cung Mệnh</h4>}
                      <PatternList patterns={chart.reading.overview.patterns} onHighlight={setHighlight} />
                      {!BAN_TINH && <button type="button" className="btn justify-self-start" disabled={!aiEnabled}
                        onClick={() => runAI("Luận tổng quan lá số", { task: "tong_quan" })}>✦ Luận tổng quan bằng AI</button>}
                    </div>
                  )}
                  {reading && (
                    <PalacePanel reading={reading} narrative={narrative} onHighlight={setHighlight} aiEnabled={aiEnabled}
                      onAskAI={() => runAI(`Luận cung ${reading.cung}`, { task: "cung", cung: reading.cung })} />
                  )}
                  {chart.can_luong && <CanLuong d={chart.can_luong} />}
                  <Sources method={`An sao theo ${chart.info.school_name}; điểm từng cung cộng trọng số sao (miếu/vượng/đắc/hãm, cát/hung tinh, Tứ Hóa, Tuần/Triệt) cùng tam phương tứ chính.`}
                    items={[
                      "Đối chiếu tự động với thư viện mã nguồn mở lasotuvi trên 3.000 lá số ngẫu nhiên.",
                      "Lịch âm: thuật toán Hồ Ngọc Đức, khớp 73.000 ngày (1901–2099); giờ Việt Nam trước 1968 được xử lý riêng.",
                      "Ý nghĩa sao và cách cục: tổng hợp từ sách Tử Vi Nam phái; mỗi đoạn luận ghi rõ sao, cung làm căn cứ — bấm để tô sáng trên lá số.",
                      "Trọng số điểm là quy ước của ForTun, chưa được hiệu chỉnh bằng dữ liệu người dùng thật.",
                    ]} />
                </>
              )}

              {chart && birth && tab === "van_han" && (
                <Forecast birth={birth} chart={chart} currentYear={currentYear} onYearStars={setYearStars} aiEnabled={aiEnabled}
                  onHighlight={setHighlight} onMonth={moThang}
                  onAskAI={(task, year) => runAI(`Vận hạn năm ${year}`, { task, year })} />
              )}
              {chart && birth && tab === "van_thang" && (
                <VanThang key={`${thangMo?.year}${thangMo?.label}`} birth={birth} currentYear={currentYear} mo={thangMo} aiEnabled={aiEnabled}
                  onAskAI={(year, month, label) => { runAI(`Vận ${label.toLowerCase()} năm ${year}`, { task: "thang", year, month }); window.scrollTo({ top: 0, behavior: "smooth" }); }} />
              )}
              {chart && birth && tab === "hom_nay" && <Today birth={birth} onHighlight={setHighlight} onMonth={moThang} onBoiCanh={luuBoiCanh} />}
              {chart && birth && tab === "hop_doi" && <HopDoi birth={birth} user={user} kinds={meta?.compat_kinds ?? {}} />}
              {chart && birth && tab === "chon_ngay" && <ChonNgay birth={birth} user={user} purposes={meta?.purposes ?? {}} viecNho={meta?.viec_nho ?? []}
                hairModes={meta?.hair_modes ?? { thuong: "Cắt tỉa thường ngày" }} onHighlight={setHighlight} />}
              {chart && birth && tab === "kiem_chung" && (
                <Verify birth={birth} eventKinds={meta?.event_kinds ?? {}} onHighlight={setHighlight} />
              )}
              {chart && birth && tab === "kinh_dich" && <KinhDich d={chart.ha_lac} />}
              {chart && birth && tab === "thuat_ngu" && <GlossaryPanel />}
              {chart && birth && tab === "than_so" && <ThanSoHoc birth={birth} currentYear={currentYear} />}
              {chart && birth && tab === "ban_do_sao" && <BanDoSao birth={birth} />}
              {tab === "tarot" && <Tarot aiEnabled={aiEnabled} user={user} onLogin={() => setShowAuth(true)} onReading={setLastTarot} />}
              {chart && birth && tab === "hoi_ai" && <AIChat birth={birth} enabled={aiEnabled} tarot={lastTarot} />}

              {chart && section === "tu_vi" && <p className="text-xs text-muted">{chart.reading.overview.disclaimer}</p>}
            </div>
          </div>
        </>
      )}
    </main>
    {chart && <Report chart={chart} year={reportYear} num={reportNum} />}
    <footer className={`no-print mt-8 border-t ${appMode ? "mb-20 md:mb-0" : ""}`} style={{ borderColor: "var(--line)" }}>
      <div className="mx-auto w-full max-w-6xl px-4 py-6 flex flex-wrap items-center justify-between gap-3 text-xs text-muted">
        <span className="font-serif">ForTun — Tử Vi · Thần số học · Bản đồ sao · Tarot. Nội dung để tham khảo, không thay lời khuyên chuyên môn.</span>
        <span className="flex gap-4">
          <a href="/dieu-khoan" className="underline">Điều khoản sử dụng</a>
          <a href="/bao-mat" className="underline">Chính sách bảo mật</a>
        </span>
      </div>
    </footer>
    </>
  );
}
