import { BAN_TINH, goiMay } from "./engine";
import { dsHoSo, giuHoSo, NgayNho, QUAN_HE, xoaHoSo } from "./nha";

export type UserContext = {
  hon_nhan?: "doc_than" | "dang_yeu" | "da_ket_hon" | "ly_hon" | null;
  cong_viec?: "hoc_sinh" | "nhan_vien" | "quan_ly" | "kinh_doanh" | "tu_do" | "chua_di_lam" | "nghi_huu" | null;
  con_cai?: "chua_co" | "co_con" | null;
  quan_tam?: string[];
  muc_tieu?: string;
};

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
  context?: UserContext | null;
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
  nen: string;
  can_cu: string;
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
  signals: Signal[];
  tu_hoa: { hoa: string; star: string; pos: number; cung: string }[];
};

export type MangThang = { key: string; ten: string; score: number; rating: string; muc: "thuan" | "binh" | "giu"; text: string; nen: string[]; can_cu: string };
export type ThangChiTiet = {
  month: number; leap: boolean; label: string; can_chi: string; solar_start: string; solar_end: string; cung: string;
  score: number; rating: string; muc: string; hang: number; chot: string; chu_de: string; dung: string; cach: string;
  chinh_tinh: string[]; muon: boolean; mang: MangThang[]; nong: { ten: string; text: string; tone: number; pos: number }[];
  tu_hoa: { hoa: string; star: string; cung: string }[];
  doi_chieu: { cung: string; score: number; rating: string; khop: "cung" | "lech" | "nguoc" };
};
export type MocThang = { label: string; score: number; solar_start: string; solar_end: string };
/** Vận năm theo từng mảng: điều dễ xảy ra, việc nên làm và tháng hợp, điều nên tránh và tháng yếu. */
export type MangNam = {
  key: string; ten: string; score: number; rating: string; muc: "thuan" | "binh" | "giu"; text: string;
  nen: { viec: string; thang: MocThang[] }; tranh: { viec: string; thang: MocThang[] };
  dan_gian: string | null; pos: number[]; can_cu: string;
};
export type VanNam = {
  year: number; can_chi: string; tuoi: number; tu: string; den: string;      // tu, den: ngày dương của mùng 1 Tết và ngày cuối năm âm
  score: number; label: string; chot: string; de_tai: string; ghi?: string | null; mang: MangNam[];
  khac: { cung: string; ten: string; tone: number; text: string; lam: string; pos: number; can_cu: string }[];
  con_lai: boolean;                                            // năm đang sống: chỉ xét những tháng còn lại
  thang: { tot: MocThang | null; kho: MocThang | null };
  tung_thang: { label: string; chot: string }[];
};
export type VanThang = { year: number; can_chi: string; tuoi: number; score?: number; ghi?: string | null; months: ThangChiTiet[];
  viec: { key: string; ten: string; tot: MocThang[]; giu: MocThang[] }[] };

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
  kieng: "" | "Tam Nương" | "Nguyệt Kỵ";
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

export type NarrParagraph = { text: string; basis: { positions: number[]; stars: string[] }; tone: number; src?: string };
export type NarrSection = { key: string; title: string; paragraphs: NarrParagraph[] };
export type PalaceNarrative = { cung: string; pos: number; sections: NarrSection[] };
export type DaiVanStory = {
  from: number; to: number; year_from: number; year_to: number; cung: string; pos: number;
  score: number; current: boolean; text: string; basis: { positions: number[]; stars: string[] };
};

export type MoTaNho = { id: string; loai: NgayNho["loai"]; ten: string; phu: string; ghi_chu: string };
export type LichNgay = {
  date: string; am: number; am_thang: number; nhuan: boolean; nam_am: string; can_chi: string; score: number | null; hoang_dao: boolean; truc: string;
  xung: boolean; kieng: string; le: string | null; nghi: boolean; nho: MoTaNho[];
};
/** date null: việc một lần đã qua. co_nhuan: năm đã nhập có hai tháng cùng tên, cần hỏi là tháng nào. */
export type SapToi = MoTaNho & { co_nhuan: boolean; date: string | null; con: number | null; thu: string; am: string; nam_am: string };

export type User = { id: number; email: string; name: string; is_admin?: boolean };
export type SavedProfile = {
  id: number; label: string; relation: string; relation_label: string; birth: Birth; created_at: string; updated_at: string;
};

export type SaoHanYearFlags = {
  year: number; can_chi: string; tuoi: number; sao: string; sao_tinh: number; han: string | null; han_nang: number;
  tam_tai: number | null; kim_lau: string | null; hoang_oc: string; hoang_oc_tot: boolean;
  nam_tuoi: boolean; xung_thai_tue: boolean; lam_nha_ok: boolean | null; cuoi_ok: boolean | null; nguoi_lon: boolean;
};
export type SaoHanChuaSinh = { chua_sinh: true; year: number; can_chi: string; tuoi: number; thong_bao: string };
export type SaoHan = {
  year: number; can_chi: string; tuoi: number; gender: "nam" | "nu";
  sao: { ten: string; han: string; goc: string; tinh: number; y: string; thang_ky: number[]; thang_ky_text: string;
    lech: string; ngay_dang: number; ngay_dang_text: string };
  han: { ten: string; nang: number; y: string } | null;
  han_note: string | null;
  tam_tai: { pham: boolean; nam_thu: string | null; years: number[]; y: string; chi: string[] };
  kim_lau: { pham: boolean; ten: string | null; nghia: string | null; du: number; y: string; canh_bao: string };
  hoang_oc: { thu: number; ten: string; tot: boolean; y: string; mo_ta: string };
  thai_tue: string[];
  year_chi: string;
  tong: { label: string; level: number; why: string[] }; nguoi_lon: boolean; chua_sinh: false;
  loi_khuyen: string[];
  doi_chieu: { mo_dau: string; dong: { key: string; ten: string; score: number; rating: string; khop: "cung" | "nguoc" | "binh"; text: string }[]; ket: string };
  dang_sao: { y: string; ghi_chu: string };
  nguon: Record<string, string>;
  outlook: SaoHanYearFlags[];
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
  detailed: { palaces: PalaceNarrative[]; dai_van: DaiVanStory[]; personal: NarrParagraph[] };
  lifetime: { pos: number; cung: string; from: number; to: number; year_from: number; score: number }[];
  year: YearForecast;
  can_luong: CanLuong;
};

export type Hao = { so: number; ten: string; tone: number; y: string; han: string; cach: string; cach_y: string };
export type Que = {
  so: number; ten: string; han: string; vach: string; duoi: string; tren: string;
  y: string; nguoi: string; viec: string; tien: string; tinh: string; khuyen: string; quai_tu: string; hao: Hao;
};
type ThangNen = { nhan: string; chu: string };
/** huong: 1 nên làm, 0 làm có điều kiện, -1 chưa nên. chon: mở mục Chọn ngày đúng loại việc, đúng tháng. */
export type CauHoiQue = { key: string; hoi: string; huong: number; loai: string; dau: string; dap: string; tu_vi: string | null; thang: ThangNen[];
  chon: { viec: string; tu: string } | null };
/** Lời khuyên cho phần còn lại của năm nay, hoặc cả năm tới. lam, tranh trống khi người xem còn đi học. */
export type KhungQue = { nam: number; nhan: string; khoang: string; ten: string; huong: number; y: string; lam: string | null; tranh: string | null;
  tu_vi: string; hoi: CauHoiQue[]; sach: { que: string; vach: string; so: number; loi: string } };
export type XemQue = {
  tuoi: number; tre: boolean; thieu: "cong_viec" | "hon_nhan" | null; khung: KhungQue[];
  chang: { tu: number; den: number; nam_tu: number; nam_den: number; hien_tai: boolean; ten: string; y: string }[];
  que: { tru: { nam: string; thang: string; ngay: string; gio: string }; thien_so: number; dia_so: number; tien_thien: Que; hau_thien: Que; doi_que_tuoi: number };
};

export type CanLuong = {
  parts: { muc: string; ten: string; luong: number; chu: string }[];
  tong: number; tong_chu: string; giai: string; thang_do: { min: number; max: number }; nguon: string; ghi_chu: string;
};
export type Glossary = { cung: Record<string, { y: string; hoi: string }>; thuat_ngu: { k: string; y: string }[] };
let glossaryCache: Promise<Glossary> | null = null;
/** Từ điển thuật ngữ — tải một lần, dùng chung cho mọi chỗ. */
export function glossary(): Promise<Glossary> {
  glossaryCache ??= send<Glossary>("GET", "/api/thuat-ngu").catch((e) => { glossaryCache = null; throw e; });
  return glossaryCache;
}

export type Question = { id: string; mang: string; question: string; years: { year: number; tuoi: number; can_chi: string }[] };
export type VerifyResult = {
  answered: number; hits: number; ties: number; level: "thieu" | "ro" | "nhinh" | "ngang" | "kem"; label: string; text: string;
  areas: { ten: string; khop: number; tong: number }[];
  detail: { id: string; ket_qua: "khop" | "lech" | "nhu_nhau"; text: string; positions: number[] }[];
};
export type RectifyResult = {
  level: "thieu" | "ro" | "nghieng" | "chua"; label: string; text: string;
  results: { hour_chi: number; label: string; percent: number; menh: string; cuc: string; current: boolean }[];
};

export type CompatParagraph = { text: string; tone: number; basis: string };
export type TarotCard = {
  id: string; ten: string; ten_vi: string; sac: "thuan" | "giua" | "kho"; bo: string; bo_ten: string; so: number; nhan: string;
  an_chinh: boolean; hoang_gia: boolean; anh: string; hinh: string; xuoi: string; nguoc: string;
  khuyen: string; khuyen_hai_chieu: [string, string];            // việc nên làm theo chiều lá ra; [xuôi, ngược]
 
  waite: { xuoi: string; nguoc: string | null; xuoi_en: string; nguoc_en: string | null; hinh_en?: string };
  nguyen_to: string | null; nguoc_la: boolean; nghia: string; ngan: string;
};
export type TarotSpread = { ten: string; mo_ta: string; so_la: number; vi_tri: { de_hieu: string; ten: string; en?: string; y: string }[] };
export type TarotReading = {
  spread: string; ten: string; cau_hoi: string;
  positions: { vi_tri: string; vi_tri_sach: string; vi_tri_en?: string; y_vi_tri: string; card: TarotCard; cau: string; doc: string }[];
  tom_tat: string; nghieng: { nhan: string; muc: string; ten: string; cau: string; vi: string }; luu_y: string | null;
  nguoc_giai_thich: string | null; history_id?: number; created_at?: string;
  tong_the: string[]; lap_lai: { bac: string; so_la: number; chieu: string; y: string; en: string }[];
  ghi_chu?: string; nguon: Record<string, string>;
};

export type TarotHistoryItem = { id: number; spread: string; ten: string; question: string; created_at: string;
  cards: { id: string; reversed: boolean; ten_vi: string }[] };
export type TarotPick = { spread: string; question: string; cards: { id: string; reversed: boolean }[] };

export type NatalPlace = { id?: string | null; ten: string; lat: number; lon: number; tz: string; nhom?: string };
export type NatalBody = { key: string; ten: string; ky_hieu: string; lon: number; toc_do: number; nghich_hanh: boolean;
  cung: number; cung_ten: string; do: string; nha: number };
export type NatalPoint = { ten: string; lon: number; cung: number; cung_ten: string; do: string };
export type NatalAspect = { a: string; b: string; a_ten: string; b_ten: string; a_kh: string; b_kh: string; loai: string; ten: string;
  ky_hieu: string; tinh: number; lech: number; lech_txt: string; chinh_xac: boolean; y: string;
  nhom: "rieng" | "cham" | "the_he" };                          // nét riêng · sao chậm · góc chung của cả lứa sinh cùng thời
export type Natal = {
  utc: string; offset: number; lat: number; lon: number; tz: string; he_nha: string; ghi_chu_nha: string | null;
  bodies: NatalBody[]; points: Record<"asc" | "mc" | "dsc" | "ic", NatalPoint>;
  cusps: { nha: number; lon: number; cung: number; cung_ten: string; do: string }[];
  ban_ngay: boolean; pha_trang: number;
  big3: { key: string; tieu_de: string; y: string }[];
  planets: { key: string; ten: string; ky_hieu: string; cung: number; cung_ten: string; do: string; nha: number; nha_ten: string;
    nghich_hanh: boolean; pham_chat: string | null; pham_chat_txt: string | null; y_hanh_tinh: string; vi: string; nen: string }[];
  aspects: NatalAspect[];
  elements: { key: string; ten: string; diem: number; phan_tram: number }[];
  modes: { key: string; ten: string; diem: number; phan_tram: number }[];
  overview: string[]; nha_y: string[]; nguon: Record<string, string>;
  noi_sinh: NatalPlace; gio_dia_phuong: string;
};

export type NumCell = { so: number; lan: number };
export type NumArrow = { loai: "manh" | "trong"; so: number[]; ten: string; y: string };
export type Numerology = {
  ngay_sinh: string;
  so_chu_dao: { so: number; label: string; tong: number; cach_tinh: string; ten: string; ban_chat: string; muc_dich: string;
    the_manh: string; luu_y: string; nghe: string; mat_phang: string; mat_phang_ten: string };
  so_ngay_sinh: { so: number; label: string; y: string; trung_chu_dao: boolean };
  bieu_do: { luoi: NumCell[][]; so: { so: number; lan: number; chu_de: string; y: string }[];
    mat_phang: { key: string; ten: string; y: string; so_luong: number; manh_nhat: boolean }[] };
  mui_ten: NumArrow[];
  khong_mui_ten?: string;
  co_lap: { so: number; y: string }[];
  kim_tu_thap: { thu: number; so: number; tuoi: number; nam: number; cach_tinh: string; y: string }[];
  nam_ca_nhan: { nam: number; so: number; ten: string; y: string; thang: { thang: number; so: number; y: string }[];
    chu_ky: { nam: number; so: number }[] };
  ngay_ca_nhan?: { ngay: string; so: number };
  decoz: { duong_doi: number; cach_tinh: string; no_nghiep: { so: number; y: string }[];
    thu_thach: { thu: number; so: number; giai_doan: string; y: string }[]; thai_do: { so: number; y: string } };
  ten?: {
    chu: string;
    linh_hon: { tong: number; so: number; label: string; y: string };
    bieu_dat: { tong: number; so: number; label: string; y: string };
    so_ten: { tong: number; so: number; label: string; quan_he: string };
    luoi_ten: NumCell[][];
    bu_dap: number[]; van_thieu: number[]; mui_ten_tong_hop: NumArrow[];
    ten_goi: { chu: string; linh_hon: number; bieu_dat: number; so_ten: string } | null;
  };
  nguon: { chinh: string; phu: string };
};
export type NumerologyCompat = { a: string; b: string; kieu: string; paragraphs: { text: string; tone: number }[]; nguon: string };

export type CompatResult = {
  kind: string;
  a: { name: string; tuoi: string; menh: string };
  b: { name: string; tuoi: string; menh: string };
  score: number;
  label: string;
  sections: { key: string; title: string; paragraphs: CompatParagraph[] }[];
  summary: { good: number; bad: number };
  years: { year: number; a: number; b: number; both: number }[];
  mang: string;
  advice: string[];
  note: string;
  than_so_hoc?: NumerologyCompat;
};

export type PickedDay = {
  date: string; weekday: string; lunar: string; can_chi: string; than: string; hoang_dao: boolean; truc: string;
  score: number; hard_bad: boolean; tag: "tot_nhat" | "tot" | "tranh" | "";
  van_rieng: number | null; van_rieng_thap: boolean; luu_y: string | null;
  le: string | null; vuong: string | null;
  reasons: { text: string; tone: number }[];
  hours?: { chi: string; khung: string; than: string }[];
  gio?: string | null;
};
export type PickResult = { purpose: string; days: PickedDay[]; top: PickedDay[]; note: string };

export type ViecNgay = { date: string; thu: string; ngan: string; khung: string | null; diem: number; ket: string };
export type Viec = {
  key: string; ten: string; goi: string; ket: "nen" | "duoc" | "cho"; diem: number; lam: string; vi: string;
  gio: { h: number; chi: string; khung: string; hoang_dao: boolean; qua: boolean; kem: boolean } | null;      // kem: giờ yếu, nhưng là lúc duy nhất làm được việc này
  ngay: ViecNgay | null;       // việc nên chờ: ngày gần nhất hợp hơn
  hon: ViecNgay | null;        // việc làm được hôm nay nhưng trong tuần còn ngày hợp hơn hẳn
  ghi: boolean;                // đã có trong Lịch của người xem; giờ là giờ họ ghi
  hen: boolean;                // mấy hôm trước đã khuyên chờ việc này tới đúng ngày đang xem
  dinh: boolean; chinh: boolean;      // ngày hợp nhất của đợt; việc chính (không phải dọn nhà, học thêm)
};
/** Giờ dễ vướng nhất trong ngày và đúng một việc nên để ý lúc ấy. */
export type CanThan = { khung: string; chi: string; cung: string; pos: number; qua: boolean; ten: string; lam: string; vi: string };

export type TodayReport = {
  date: string; weekday: string; score: number; rating: string;
  lunar: { day: number; month: number; year: number; leap: boolean; text: string };
  can_chi: string;
  reasons: { text: string; tone: number; pos?: number }[];
  le: string | null; chot: string; tom_mang: string; co: string[]; ghi?: string | null;      // ghi: lời dặn riêng cho hồ sơ em bé
  viec: { nen: Viec[]; noi: boolean; cho: Viec[]; can_than: CanThan | null; duoc: string[]; kem: string[]; nghi: boolean;
    nep: string; can: string; xuat_hanh: { khung: string; chi: string; huong: string } | null };      // xuat_hanh: chỉ có ở mùng 1 tới mùng 3 Tết
  gio: { chi: string; khung: string; cung: string; pos: number; tone: number; hoang_dao: boolean; xung: boolean; nhan: string; tranh: boolean; viec: string[]; now: boolean; qua: boolean }[];
  hoi: "cong_viec" | "hon_nhan" | "con_cai" | null;      // điều nên hỏi thêm để gợi ý đúng việc
  tuan_viec: { key: string; ten: string; ngay: ViecNgay | null }[];
  luan: { loai: "cung" | "loc" | "ky"; gio: string | null; nhan: string; ten: string; cung: string; pos: number; tone: number; muc: number; muc_chu: string; y: string; lam: string; can_cu: string }[];
  mang: { key: string; ten: string; score: number; rating: string; sao: string[] }[];
  do: string[]; avoid: string[];
  cung: string | null; pos: number | null;
  lich: { than: string; hoang_dao: boolean; truc: string; tam_nuong: boolean; nguyet_ky: boolean; hy_than: string };
  hours: { chi: string; khung: string; than: string; now: boolean }[];
  month: { label: string; score: number; rating: string; chot: string } | null;
  week: { date: string; weekday: string; lunar: string; score: number; rating: string }[];
  best_next: { date: string; weekday: string; lunar: string; score: number; rating: string };
  cat_toc: { score: number; rating: string; avoid: boolean; reason: string };
  than_so?: { ngay: number; ngay_y: string; nam: number; nam_ten: string };
};

export type HaircutDay = {
  date: string; weekday: string; lunar: string; lunar_day: number; can_chi: string; truc: string; hoang_dao: boolean;
  score: number; rating: string; avoid: boolean; ngoc_hap: boolean; folk: { good: number; bad: number; n: number };
  reasons: { text: string; tone: number; src: string; pos?: number; folk?: { nguon: string; phieu: number }[] }[];
  hours?: { chi: string; khung: string; than: string }[];
  tag: "tot_nhat" | "tot" | "tranh" | "";
};
export type HaircutResult = { mode: string; days: HaircutDay[]; top: HaircutDay[]; sources: Record<string, string>; note: string };

export type Meta = {
  schools: Record<string, string>;
  event_kinds: Record<string, string>;
  ai_enabled: boolean;
  ai_provider: string;
  compat_kinds: Record<string, string>;
  purposes: Record<string, string>;
  viec_nho: string[];
  hair_modes: Record<string, string>;
  current_year: number;
  tet: TetGon;
};

// ---------------- Tết ----------------
export type TetGon = { nam: number; ten: string; mung_mot: string; con: number; hien: boolean };
export type TetViec = {
  key: string; doan: "truoc" | "tet" | "gieng"; ten: string; date: string; thu: string; am: string; khung: string | null; lam: string; vi: string;
  khac: string | null; luu_y: string | null; ghi: string | null;
  tom?: string; dong?: { khung: string; ten: string; them: string; de_y: boolean }[];         // ba ngày Tết: câu tóm và từng khung giờ
  quen?: { ngay: string; ngan: string; diem: number; ket: "cho" | "duoc"; vi: string }[];     // những ngày hay mở hàng
};
export type TetPlan = {
  tet: TetGon & { menh: string; chi: string; mung_mot_thu: string; giao_thua: { date: string; thu: string; chap: number }; nghi: { tu: string; den: string; so: number; chinh_thuc: boolean } };
  ghi: string | null; viec: TetViec[]; kieng: { ten: string; lam: string }[]; thieu_viec: boolean;
};
export type XongTuoi = {
  nam: number; ten: string; menh: string; tuoi: number; muc: string; diem: number; sinh_chu: boolean; tranh: string[];
  ly_do: { text: string; tone: number; chu: boolean }[];
};
export type XongDat = {
  chu: { nam: number; ten: string; menh: string; tuoi: number; ban_than: string[] }; nam: { nam: number; ten: string; menh: string };
  bang: XongTuoi[]; goi_y: Record<"rat_hop" | "hop" | "duoc", number[]>; tranh: { chi: string; vi: string[]; nam: number[] }[];
  nha: (XongTuoi & { ho_ten: string })[]; muc: Record<string, string>; gio: string[]; mung_mot: string; mung_mot_thu: string;
};

async function send<T>(method: string, path: string, body?: unknown): Promise<T> {
  if (BAN_TINH) return goiMay<T>(path, body);
  const r = await fetch(path, {
    method,
    headers: { "Content-Type": "application/json" },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  if (!r.ok) {
    const err = await r.json().catch(() => ({}));
    const d = err.detail;
    const msg = typeof d === "string" ? d : Array.isArray(d) ? d.map((x: { msg?: string }) => x.msg).join("; ") : "";
    throw new Error(msg || `Lỗi máy chủ (${r.status})`);
  }
  return r.json();
}

function post<T>(path: string, body: unknown) {
  return send<T>("POST", path, body);
}

export const auth = {
  me: () => send<{ user: User | null }>("GET", "/api/auth/me"),
  login: (email: string, password: string) => post<User>("/api/auth/login", { email, password }),
  register: (email: string, password: string, name: string) =>
    post<User>("/api/auth/register", { email, password, name, accept_terms: true }),
  changePassword: (old_password: string, new_password: string) =>
    post<{ ok: boolean }>("/api/auth/password", { old_password, new_password }),
  logout: () => post<{ ok: boolean }>("/api/auth/logout", {}),
  deleteAccount: () => send<{ ok: boolean }>("DELETE", "/api/auth/me"),
};

export function clientId(): string {
  try {
    let id = localStorage.getItem("tuvi.client");
    if (!id) {
      id = (crypto.randomUUID?.() ?? `${Date.now()}-${Math.random()}`).replace(/[^a-zA-Z0-9-]/g, "").slice(0, 40);
      localStorage.setItem("tuvi.client", id);
    }
    return id;
  } catch {
    return "anonymous-client";
  }
}

export const feedback = {
  send: (p: { src: string; cung: string; section: string; text: string; vote: 1 | -1; reason?: string }) =>
    post<{ ok: boolean }>("/api/feedback", { ...p, reason: p.reason ?? "", client_id: clientId() }),
};

// Bản không máy chủ: hồ sơ người nhà nằm trên máy người dùng
const hoSoMay = {
  list: async () => ({ profiles: dsHoSo(), relations: QUAN_HE }),
  create: async (_label: string, relation: string, birth: Birth) => giuHoSo(birth, null, relation),
  update: async (id: number, _label: string, relation: string, birth: Birth) => giuHoSo(birth, id, relation),
  remove: async (id: number) => { xoaHoSo(id); return { ok: true }; },
};

export const profiles = BAN_TINH ? hoSoMay : {
  list: () => send<{ profiles: SavedProfile[]; relations: Record<string, string> }>("GET", "/api/profiles"),
  create: (label: string, relation: string, birth: Birth) => post<SavedProfile>("/api/profiles", { label, relation, birth }),
  update: (id: number, label: string, relation: string, birth: Birth) =>
    send<SavedProfile>("PUT", `/api/profiles/${id}`, { label, relation, birth }),
  remove: (id: number) => send<{ ok: boolean }>("DELETE", `/api/profiles/${id}`),
};

export type YearResponse = { year: YearForecast; nam: VanNam | null; year_story: NarrParagraph[]; months: MonthForecast[]; sao_han: SaoHan | SaoHanChuaSinh };

// Bản không máy chủ: lịch sử rút Tarot nằm trên máy người dùng, giữ 100 lần gần nhất như bản có tài khoản
const TAROT_KEY = "tuvi.tarot";
function tarotDaRut(): TarotHistoryItem[] {
  try { return JSON.parse(localStorage.getItem(TAROT_KEY) || "[]"); } catch { return []; }
}
function ghiTarot(x: TarotHistoryItem[]) {
  try { localStorage.setItem(TAROT_KEY, JSON.stringify(x.slice(0, 100))); } catch { /* hết chỗ hoặc bị chặn: bỏ qua */ }
}
function luuTarot(r: TarotReading): number {
  const id = Date.now();
  ghiTarot([{ id, spread: r.spread, ten: r.ten, question: r.cau_hoi, created_at: new Date(id).toISOString().slice(0, 19).replace("T", " "),
    cards: r.positions.map((p) => ({ id: p.card.id, reversed: p.card.nguoc_la, ten_vi: p.card.ten_vi })) }, ...tarotDaRut()]);
  return id;
}

export const api = {
  meta: () => send<Meta>("GET", "/api/meta"),
  chart: (b: Birth) => post<ChartResponse>("/api/chart", b),
  year: (b: Birth, year: number) =>
    post<YearResponse>("/api/year", { birth: b, year }),
  kinhDich: (birth: Birth, day: string) => post<XemQue>("/api/kinh-dich", { birth, day }),
  months: (b: Birth, year: number) => post<VanThang>("/api/thang", { birth: b, year }),
  days: (b: Birth, year: number, month: number, leap: boolean) =>
    post<{ days: DayForecast[] }>("/api/days", { birth: b, year, month, leap }),
  /** hour: giờ hiện tại, chỉ truyền khi xem đúng hôm nay để không gợi ý giờ đã qua */
  /** nho: các mục trong Lịch, để việc gợi ý không rơi vào giờ đã bận */
  today: (birth: Birth, day: string, hour: number | undefined, nho: NgayNho[]) => post<TodayReport>("/api/hom-nay", { birth, day, hour, nho }),
  lich: (birth: Birth, year: number, month: number, nho: NgayNho[]) => post<{ ngay: LichNgay[] }>("/api/lich", { birth, year, month, nho }),
  ngayNho: (nho: NgayNho[]) => post<{ sap_toi: SapToi[] }>("/api/ngay-nho", { nho }),
  doiNgay: (lich: "duong" | "am", ngay: number, thang: number, nam: number, nhuan = false) =>
    post<{ date: string; thu: string; nam_am: string; am: { ngay: number; thang: number; nam: number; nhuan: boolean } }>("/api/doi-ngay", { lich, ngay, thang, nam, nhuan }),
  tet: (birth: Birth, day: string, hour: number) => post<TetPlan>("/api/tet", { birth, day, hour }),
  /** chu: hồ sơ của gia chủ, hoặc năm sinh âm lịch */
  xongDat: (chu: Birth | number, nha: Birth[], day: string) => post<XongDat>("/api/xong-dat", { ...(typeof chu === "number" ? { nam: chu } : { chu }), nha, day }),
  haircut: (birth: Birth, mode: string, start: string, days: number) =>
    post<HaircutResult>("/api/cat-toc", { birth, mode, start, days }),
  tarotCards: () => send<{ cards: TarotCard[]; spreads: Record<string, TarotSpread>; nguon: Record<string, string> }>("GET", "/api/tarot/cards"),
  tarotDraw: async (spread: string, question: string, picks: number[] | null, reversals: boolean) => {
    const r = await post<TarotReading>("/api/tarot/draw", { spread, question, picks, reversals });
    return BAN_TINH ? { ...r, history_id: luuTarot(r) } : r;
  },
  tarotHistory: async () => BAN_TINH ? { items: tarotDaRut() } : send<{ items: TarotHistoryItem[] }>("GET", "/api/tarot/history"),
  tarotHistoryItem: async (id: number) => {
    if (!BAN_TINH) return send<TarotReading>("GET", `/api/tarot/history/${id}`);
    const x = tarotDaRut().find((i) => i.id === id);
    if (!x) throw new Error("Không tìm thấy lần rút này");
    return { ...await post<TarotReading>("/api/tarot/doc", { spread: x.spread, question: x.question, cards: x.cards }), history_id: id, created_at: x.created_at };
  },
  tarotHistoryDelete: async (id: number) => {
    if (!BAN_TINH) return send<{ ok: boolean }>("DELETE", `/api/tarot/history/${id}`);
    ghiTarot(tarotDaRut().filter((i) => i.id !== id));
    return { ok: true };
  },
  natalPlaces: () => send<{ places: NatalPlace[] }>("GET", "/api/ban-do-sao/noi-sinh"),
  natal: (birth: Birth, place: Partial<NatalPlace>, house_system: string) =>
    post<Natal>("/api/ban-do-sao", { birth, place, house_system }),
  numerology: (b: Birth, year: number) => post<Numerology>("/api/than-so-hoc", { birth: b, year }),
  compat: (a: Birth, b: Birth, kind: string) => post<CompatResult>("/api/hop-doi", { a, b, kind }),
  pickDays: (births: Birth[], purpose: string, start: string, days: number) =>
    post<PickResult>("/api/chon-ngay", { births, purpose, start, days }),
  questions: (b: Birth) => post<{ questions: Question[] }>("/api/verify/questions", b),
  score: (birth: Birth, answers: Record<string, string>) => post<VerifyResult>("/api/verify/score", { birth, answers }),
  rectify: (birth: Birth, events: { year: number; kind: string }[], buoi: string | null = null) => post<RectifyResult>("/api/rectify", { birth, events, buoi }),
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

// ---------------- Nhật ký dùng thử (chỉ quản trị viên xem) ----------------
export type TrackEvent = "open_app" | "open_profile" | "view" | "ai_question" | "ai_reading" | "tarot_draw" | "chon_ngay"
  | "hop_doi" | "kiem_chung" | "dinh_gio" | "pdf" | "nhac_bat" | "nhac_tat";
let trackProfile: { name: string; birth: string } | null = null;

/** Hồ sơ đang xem — gắn vào mọi sự kiện sau đó để quản trị viên biết ai đang dùng. */
export function setTrackProfile(b: Birth | null) {
  trackProfile = b ? {
    name: b.name || "",
    birth: `${String(b.day).padStart(2, "0")}/${String(b.month).padStart(2, "0")}/${b.year}${b.calendar === "am" ? " ÂL" : ""} · ${String(b.hour).padStart(2, "0")}:${String(b.minute ?? 0).padStart(2, "0")} · ${b.gender === "nu" ? "Nữ" : "Nam"}`,
  } : null;
}

/** Ghi một sự kiện; không bao giờ làm hỏng thao tác của người dùng (lỗi mạng thì bỏ qua). */
export function track(event: TrackEvent, section = "", detail = "") {
  if (BAN_TINH) return;      // bản không máy chủ: không ghi lại gì
  try {
    const standalone = window.matchMedia?.("(display-mode: standalone)").matches
      || (navigator as unknown as { standalone?: boolean }).standalone === true;
    fetch("/api/track", {
      method: "POST", headers: { "Content-Type": "application/json" }, keepalive: true,
      body: JSON.stringify({ client_id: clientId(), event, section, detail: detail.slice(0, 500), profile: trackProfile, standalone }),
    }).catch(() => {});
  } catch { /* bỏ qua */ }
}

export type GopYLoai = "loi" | "kho_hieu" | "y_tuong" | "khen" | "khac";
/** Gửi góp ý của người dùng thử — kèm mục đang xem và tên hồ sơ để quản trị viên hiểu bối cảnh. */
export function sendGopY(loai: GopYLoai, noi_dung: string, section: string, lien_he: string) {
  const standalone = typeof window !== "undefined" && (window.matchMedia?.("(display-mode: standalone)").matches
    || (navigator as unknown as { standalone?: boolean }).standalone === true);
  return post<{ ok: boolean }>("/api/gop-y", { client_id: clientId(), loai, noi_dung, section, lien_he, profile: trackProfile, standalone });
}

export const admin = {
  summary: () => send<{ nguoi_7_ngay: number; nguoi_hom_nay: number; luot_7_ngay: number; hoi_ai_7_ngay: number;
    muc_xem_nhieu: { section: string; n: number }[]; luu_giu_ngay: number }>("GET", "/api/admin/summary"),
  visitors: () => send<{ visitors: AdminVisitor[] }>("GET", "/api/admin/visitors"),
  activity: (clientId?: string) =>
    send<{ activity: AdminEvent[] }>("GET", `/api/admin/activity${clientId ? `?client_id=${encodeURIComponent(clientId)}` : ""}`),
  gopY: () => send<{ gop_y: AdminGopY[]; moi: number }>("GET", "/api/admin/gop-y"),
  setGopY: (id: number, trang_thai: "moi" | "da_xem" | "da_sua") => send<{ ok: boolean }>("PATCH", `/api/admin/gop-y/${id}`, { trang_thai }),
  remove: (clientId: string) => send<{ ok: boolean; deleted: number }>("DELETE", `/api/admin/activity?client_id=${encodeURIComponent(clientId)}`),
};
export type AdminVisitor = { client_id: string; first_seen: string; last_seen: string; events: number; ai_questions: number;
  names: string | null; device: string; net: string; email: string | null };
export type AdminEvent = { id: number; ts: string; client_id: string; profile_name: string; profile_birth: string; event: string;
  event_label: string; section: string; detail: string; device: string; net: string };
export type AdminGopY = { id: number; ts: string; client_id: string; profile_name: string; loai: string; loai_label: string;
  section: string; noi_dung: string; lien_he: string; device: string; trang_thai: "moi" | "da_xem" | "da_sua"; email: string | null };
