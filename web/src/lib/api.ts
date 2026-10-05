export type Birth = {
  name: string;
  gender: "nam" | "nu";
  year: number;
  month: number;
  day: number;
  hour: number;
  minute: number;
  calendar: "duong" | "am";
  lunar_leap: boolean;
  school: "nam_phai" | "thien_luong" | "trung_chau";
  leap_mode: "split" | "current" | "next";
  late_ty_next_day: boolean;
};

export type Star = {
  name: string;
  group: string;
  nature: "cat" | "hung" | "trung";
  hanh: string;
  bright: string | null;
  bright_name: string | null;
  hoa: string | null;
};

export type Palace = {
  pos: number;
  chi: string;
  can: string;
  name: string;
  hanh: string;
  is_than: boolean;
  dai_van: [number, number];
  stars: Star[];
};

export type Evidence = { text: string; stars: string[]; positions: number[]; polarity: number; weight: number };

export type Pattern = {
  id: string;
  name: string;
  polarity: number;
  meaning: string;
  stars: string[];
  positions: number[];
  note: string;
};

export type Statement = { title: string; text: string; nuance: string; polarity: number; basis: Evidence[] };

export type PalaceReading = {
  cung: string;
  pos: number;
  chi: string;
  domain: string;
  domain_label: string;
  about: string;
  score: number;
  summary: string;
  confidence: string;
  statements: Statement[];
  patterns: Pattern[];
};

export type LuuStar = { name: string; pos: number; base: string; target?: string };

export type Signal = { domain: string; cung: string; pos: number; polarity: number; stars: string[]; strength: number };
export type Action = { text: string; reason: string; domain: string };

export type YearForecast = {
  year: number;
  can_chi: string;
  tuoi: number;
  thai_tue_pos: number;
  tieu_van_pos: number;
  dai_van_pos: number | null;
  dai_van: [number, number] | null;
  thai_tue_cung: string;
  tieu_van_cung: string;
  dai_van_cung: string | null;
  score: number;
  label: string;
  domains: Record<string, { label: string; score: number }>;
  signals: Signal[];
  actions: { nen: Action[]; tranh: Action[] };
  luu_stars: LuuStar[];
};

export type MonthForecast = {
  month: number;
  leap: boolean;
  label: string;
  can_chi: string;
  solar_start: string;
  pos: number;
  cung: string;
  score: number;
  rating: string;
  focus_domain: string;
  signals: Signal[];
  actions: { nen: Action[]; tranh: Action[] };
  tu_hoa: { hoa: string; star: string; pos: number; cung: string }[];
};

export type DayForecast = {
  lunar_day: number;
  solar: string;
  can_chi: string;
  pos: number;
  cung: string;
  score: number;
  rating: string;
  notes: string[];
  tag: "tot" | "can_than" | "";
};

export type ChartInfo = {
  name: string;
  gender: string;
  am_duong: string;
  solar: string;
  hour: string;
  lunar: { day: number; month: number; year: number; leap: boolean };
  can_chi: { nam: string; thang: string; ngay: string; gio: string };
  gio_sinh: string;
  ban_menh: { ten: string; hanh: string };
  cuc: { ten: string; so: number; hanh: string };
  menh_cuc: string;
  am_duong_ly: string;
  menh_pos: number;
  than_pos: number;
  than_cu: string;
  menh_chu: string;
  than_chu: string;
  school_name: string;
};

export type ChartResponse = {
  info: ChartInfo;
  palaces: Palace[];
  reading: {
    overview: {
      lines: string[];
      strengths: { cung: string; score: number }[];
      weaknesses: { cung: string; score: number }[];
      patterns: Pattern[];
      disclaimer: string;
    };
    palaces: PalaceReading[];
    domains: Record<string, { label: string; score: number }>;
  };
  lifetime: { pos: number; cung: string; from: number; to: number; year_from: number; score: number }[];
  year: YearForecast;
};

export type Question = {
  id: string;
  year: number;
  tuoi: number;
  question: string;
  basis: string;
  positions: number[];
};

export type Meta = {
  schools: Record<string, string>;
  event_kinds: Record<string, string>;
  ai_enabled: boolean;
  current_year: number;
};

async function post<T>(path: string, body: unknown): Promise<T> {
  const r = await fetch(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!r.ok) {
    const err = await r.json().catch(() => ({}));
    throw new Error(typeof err.detail === "string" ? err.detail : `Lỗi máy chủ (${r.status})`);
  }
  return r.json();
}

export const api = {
  meta: () => fetch("/api/meta").then((r) => r.json() as Promise<Meta>),
  chart: (b: Birth) => post<ChartResponse>("/api/chart", b),
  year: (b: Birth, year: number) => post<{ year: YearForecast; months: MonthForecast[] }>("/api/year", { birth: b, year }),
  days: (b: Birth, year: number, month: number, leap: boolean) =>
    post<{ days: DayForecast[] }>("/api/days", { birth: b, year, month, leap }),
  questions: (b: Birth) => post<{ questions: Question[] }>("/api/verify/questions", b),
  score: (answers: Record<string, string>) =>
    post<{ answered: number; match: number | null; label: string }>("/api/verify/score", { answers }),
  rectify: (b: Birth, events: { year: number; kind: string }[]) =>
    post<{ results: { hour_chi: number; label: string; matched: number; total: number; percent: number; menh: string; cuc: string }[] }>(
      "/api/rectify",
      { birth: b, events },
    ),
};

export async function streamText(path: string, body: unknown, onChunk: (t: string) => void) {
  const r = await fetch(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!r.ok || !r.body) {
    const err = await r.json().catch(() => ({}));
    throw new Error(typeof err.detail === "string" ? err.detail : `Lỗi máy chủ (${r.status})`);
  }
  const reader = r.body.getReader();
  const dec = new TextDecoder();
  for (;;) {
    const { done, value } = await reader.read();
    if (done) break;
    onChunk(dec.decode(value, { stream: true }));
  }
}

export const CHI = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tị", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"];
export const tamPhuong = (pos: number) => [pos, (pos + 4) % 12, (pos + 8) % 12, (pos + 6) % 12];
