"use client";
/** Tử Vi › Kinh Dịch: câu trả lời đứng trước (nên bước tới, chờ, giữ hay lui), hình quẻ và chữ Hán để cuối cho ai muốn đọc kỹ. */
import { useEffect, useState } from "react";
import { api, Birth, CauHoiQue, KhungQue, Que, UserContext, XemQue } from "@/lib/api";
import { iso } from "@/lib/ngay";
import { Sources } from "./Section";
import { HoiNhanh } from "./Today";

const vien = (h: number) => (h > 0 ? "var(--good)" : h < 0 ? "var(--bad)" : "var(--gold)");

/** Vẽ sáu vạch, vạch 1 ở dưới cùng; vạch nói với người xem tô màu đồng. */
function Hinh({ vach, so, size = 56 }: { vach: string; so: number; size?: number }) {
  return (
    <svg viewBox="0 0 60 66" width={size} height={size * 1.1} role="img" aria-label={`Hình quẻ, vạch ${so} là vạch của bạn`} className="shrink-0">
      {vach.split("").map((v, i) => {
        const y = 57 - i * 11, fill = so === i + 1 ? "#b98a55" : "var(--ink)";
        return v === "1" ? <rect key={i} x="2" y={y} width="56" height="6" rx="1" fill={fill} />
          : <g key={i} fill={fill}><rect x="2" y={y} width="24" height="6" rx="1" /><rect x="34" y={y} width="24" height="6" rx="1" /></g>;
      })}
    </svg>
  );
}

function CacThang({ ds }: { ds: CauHoiQue["thang"] }) {
  return <>{ds.map((t) => <p key={t.nhan}><b className="text-tieude">{t.nhan}:</b> <span className="tabular-nums">{t.chu}</span></p>)}</>;
}

function LoiKhuyen({ k }: { k: KhungQue }) {
  return (
    <div className="grid gap-3 border-l-2 pl-4" style={{ borderColor: vien(k.huong) }}>
      <div className="grid gap-1">
        <h4 className="font-serif font-bold text-2xl leading-snug">{k.ten}</h4>
        <p className="leading-relaxed">{k.y}</p>
      </div>
      {k.lam && <p className="leading-relaxed"><b className="text-tieude">Nên làm:</b> {k.lam}</p>}
      {k.tranh && <p className="leading-relaxed"><b className="text-tieude">Nên tránh:</b> {k.tranh}</p>}
      <p className="text-sm text-muted">{k.tu_vi} Lời khuyên rút từ quẻ {k.sach.que}, vạch {k.sach.so}.</p>
    </div>
  );
}

function CauHoi({ q, mo, onChonNgay }: { q: CauHoiQue; mo: boolean; onChonNgay: (viec: string, tu: string) => void }) {
  return (
    <details className="group border-t border-line first:border-t-0" open={mo}>
      <summary className="cursor-pointer list-none flex items-start justify-between gap-3 py-3">
        <span className="grid gap-0.5">
          <span className="text-sm text-muted">{q.hoi}</span>
          <span className="font-serif font-bold text-lg leading-snug">{q.dau}</span>
        </span>
        <span aria-hidden="true" className="text-xs text-muted pt-1 whitespace-nowrap"><span className="group-open:hidden">Mở ▾</span><span className="hidden group-open:inline">Đóng ▴</span></span>
      </summary>
      <div className="grid gap-2 border-l-2 pl-4 mb-4 leading-relaxed" style={{ borderColor: q.loai === "quyet" ? vien(q.huong) : "var(--gold)" }}>
        <p>{q.dap}</p>
        <CacThang ds={q.thang} />
        {q.tu_vi && <p className="text-sm text-muted">{q.tu_vi}</p>}
        {q.chon && <button type="button" className="btn-ghost justify-self-start" onClick={() => onChonNgay(q.chon!.viec, q.chon!.tu)}>Tìm ngày giờ cụ thể</button>}
      </div>
    </details>
  );
}

function Chang({ v, nhan }: { v: XemQue["chang"][number]; nhan?: string }) {
  return (
    <li className="grid gap-0.5 border-l-2 pl-4" style={{ borderColor: v.hien_tai ? "var(--accent)" : "var(--line-strong)" }} aria-current={v.hien_tai ? "true" : undefined}>
      <span className="text-sm text-muted tabular-nums">{nhan ? `${nhan}, ` : ""}{v.nam_tu}–{v.nam_den} ({v.tu}–{v.den} tuổi)</span>
      <b className="text-tieude">{v.ten}</b>
      <span className="text-sm leading-relaxed">{v.y}</span>
    </li>
  );
}

function QueDoi({ q, nhan }: { q: Que; nhan: string }) {
  return (
    <div className="grid gap-3 content-start border-t border-line pt-4">
      <div className="flex gap-4 items-center">
        <Hinh vach={q.vach} so={q.hao.so} />
        <div className="min-w-0">
          <p className="text-sm text-muted">{nhan}</p>
          <h4 className="font-serif font-bold text-lg leading-snug">{q.ten} <span className="font-normal text-base">{q.han}</span></h4>
        </div>
      </div>
      <p className="leading-relaxed">{q.nguoi}.</p>
      <p className="leading-relaxed"><b className="text-tieude">Hình ảnh trong sách:</b> {q.y}</p>
      <p className="leading-relaxed"><b className="text-tieude">Vạch {q.hao.so}:</b> {q.hao.y}. {q.khuyen}.</p>
      <p className="text-sm text-muted" lang="zh-Hant">{q.quai_tu} {q.hao.han}</p>
    </div>
  );
}

export default function KinhDich({ birth, onBoiCanh, onChonNgay }: {
  birth: Birth; onBoiCanh: (c: UserContext) => void; onChonNgay: (viec: string, tu: string) => void;
}) {
  const [d, setD] = useState<XemQue | null>(null);
  const [err, setErr] = useState("");
  const [chon, setChon] = useState(0);
  const [moHet, setMoHet] = useState(false);
  useEffect(() => {
    let song = true;
    api.kinhDich(birth, iso(new Date())).then((x) => { if (song) { setD(x); setErr(""); } }).catch((e) => song && setErr(e.message));
    return () => { song = false; };
  }, [birth]);
  if (err) return <p className="card p-5 text-bad" role="alert">{err}</p>;
  if (!d) return <p className="card p-5 text-muted">Đang xem quẻ…</p>;

  const k = d.khung[Math.min(chon, d.khung.length - 1)] as KhungQue | undefined;
  const ten = birth.name || "Hồ sơ này";
  const chang = d.chang.filter((v) => v.den >= 16), nay = chang.findIndex((v) => v.hien_tai);     // quãng còn bé thì không có gì để so
  return (
    <div className="grid gap-4">
      <section className="card p-5 grid gap-4">
        <h3 className="dau-the">Nên bước tới, nên chờ hay nên lui?</h3>
        <p className="leading-relaxed">Dùng mục này khi bạn phân vân có nên làm một việc hay không. Tử Vi cho biết tháng nào thuận, tháng nào khó. Kinh Dịch nói lúc đó nên
          xử sự thế nào. Mỗi năm có một lời riêng, tính từ ngày giờ sinh của bạn.</p>
        {!k && <p className="leading-relaxed">{d.tuoi < 8 ? `${ten} còn nhỏ nên chưa có lời khuyên cho từng năm.` : "Phép này tính tới hết 12 chặng đời, năm nay đã qua chặng cuối nên không có lời riêng."}</p>}
        {d.khung.length > 1 && (
          <div className="grid grid-cols-2 gap-2" role="group" aria-label="Chọn khoảng thời gian">
            {d.khung.map((x, i) => (
              <button key={x.nam} type="button" className="btn-ghost !grid gap-0.5 content-center text-left !py-2" aria-pressed={x === k} onClick={() => setChon(i)}>
                <span className="font-semibold">{x.nhan}</span><span className="text-xs tabular-nums opacity-80">{x.khoang}</span>
              </button>
            ))}
          </div>
        )}
        {k && d.khung.length === 1 && <p className="font-semibold">{k.nhan} <span className="font-normal text-sm text-muted tabular-nums">({k.khoang})</span></p>}
        {k && <LoiKhuyen k={k} />}
      </section>

      {k && (
        <section className="card p-5 grid gap-3">
          <h3 className="dau-the">Bạn đang phân vân chuyện gì?</h3>
          {d.thieu && <HoiNhanh key={d.thieu} hoi={d.thieu} ctx={birth.context ?? {}} onBoiCanh={onBoiCanh} />}
          <div>{k.hoi.map((q, i) => <CauHoi key={q.key} q={q} mo={i === 0} onChonNgay={onChonNgay} />)}</div>
          <p className="text-sm text-muted">{d.tre ? "Bị bắt nạt hay bị dọa thì kể ngay với bố mẹ hoặc thầy cô."
            : "Tiền lớn, hợp đồng hay bệnh tật thì hỏi người có chuyên môn trước khi quyết. Bị đánh, bị dọa thì rời đi và báo người giúp."}</p>
        </section>
      )}

      {!d.tre && nay >= 0 && (
        <section className="card p-5 grid gap-3">
          <h3 className="dau-the">Nhìn xa hơn</h3>
          <p className="text-sm text-muted">Mỗi chặng 6 hoặc 9 năm có một lời chung. Việc trước mắt thì cứ theo lời của năm ở trên.</p>
          <ol className="grid gap-3">
            {moHet ? chang.map((v) => <Chang key={v.tu} v={v} nhan={v.hien_tai ? "Bây giờ" : undefined} />)
              : chang.slice(nay, nay + 2).map((v) => <Chang key={v.tu} v={v} nhan={v.hien_tai ? "Bây giờ" : "Chặng sau"} />)}
          </ol>
          {moHet && nay > 0 && <p className="text-sm">Bạn thử so những chặng đã qua với đời mình. Nếu không giống thì đừng dựa nhiều vào phần này.</p>}
          <button type="button" className="btn-ghost justify-self-start" aria-expanded={moHet} onClick={() => setMoHet(!moHet)}>{moHet ? "Thu gọn" : "Xem các chặng khác"}</button>
        </section>
      )}

      <details className="card p-4 sm:p-5 group">
        <summary className="cursor-pointer font-serif font-bold text-base flex items-center justify-between gap-2 list-none">
          <span>Hình quẻ và lời trong sách</span>
          <span className="font-sans font-normal text-muted text-xs whitespace-nowrap"><span className="group-open:hidden">Mở ▾</span><span className="hidden group-open:inline">Đóng ▴</span></span>
        </summary>
        <div className="grid gap-4 mt-3">
          <p className="leading-relaxed">Quẻ là hình sáu vạch, đọc từ dưới lên. Mỗi năm có một quẻ và một vạch trong quẻ nói với bạn, ở đây tô màu đồng. Lời khuyên phía trên rút từ vạch đó.</p>
          {d.tre && <p className="text-sm">{ten} còn đi học, phần quẻ cả đời để sau này hãy đọc.</p>}
          {d.khung.map((x) => (
            <div key={x.nam} className="flex gap-4 items-center border-t border-line pt-4">
              <Hinh vach={x.sach.vach} so={x.sach.so} />
              <div className="grid gap-1">
                <p className="text-sm text-muted">{x.nhan}</p>
                <h4 className="font-serif font-bold text-lg leading-snug">{x.sach.que}, vạch {x.sach.so}</h4>
                <p className="leading-relaxed">{x.sach.loi}.</p>
              </div>
            </div>
          ))}
          <div className="grid gap-4 lg:grid-cols-2">
            <QueDoi q={d.que.tien_thien} nhan={`Quẻ nửa đầu đời, tới ${d.que.doi_que_tuoi - 1} tuổi`} />
            <QueDoi q={d.que.hau_thien} nhan={`Quẻ nửa sau đời, từ ${d.que.doi_que_tuoi} tuổi`} />
          </div>
        </div>
      </details>

      <Sources method={`Năm, tháng, ngày, giờ sinh (${d.que.tru.nam}, ${d.que.tru.thang}, ${d.que.tru.ngay}, ${d.que.tru.gio}) đổi ra số ${d.que.thien_so} và ${d.que.dia_so}, ghép thành quẻ; giờ sinh định vạch của bạn. Từ đó tính tiếp ra quẻ từng chặng và từng năm.`}
        items={[
          "Phép Bát tự Hà Lạc, tương truyền của Trần Đoàn, người cũng được coi là tổ của Tử Vi. Cách tính đã thử lại với các ví dụ trong tài liệu tiếng Trung và tiếng Việt.",
          "Nguyên văn quẻ và vạch (sách gọi là hào) chép từ Chu Dịch bản Wikisource.",
          "ForTun xếp 384 vạch vào 16 cách ứng xử rồi viết câu trả lời cho từng hoàn cảnh. Phần này là cách hiểu của ForTun, chưa có chuyên gia duyệt.",
          "Điểm, tháng hợp và tháng nên tránh lấy từ Vận năm của Tử Vi, nên hai mục luôn nói cùng một tháng.",
          "Năm đổi ở Lập Xuân, tháng đổi theo tiết khí, nên trụ năm và tháng có thể khác lá số nếu bạn sinh sát mốc.",
        ]} />
    </div>
  );
}
