"use client";

import { useState } from "react";
import { Birth, streamText, TarotPick, track } from "@/lib/api";
import { Sources } from "./Section";

// Markdown tối giản: tiêu đề, gạch đầu dòng, in đậm
function Md({ text }: { text: string }) {
  const html = text
    .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
    .replace(/^### (.*)$/gm, "<h3>$1</h3>")
    .replace(/^## (.*)$/gm, "<h2>$1</h2>")
    .replace(/^# (.*)$/gm, "<h2>$1</h2>")
    .replace(/\*\*(.+?)\*\*/g, "<b>$1</b>")
    .replace(/^[-*] (.*)$/gm, "<li>$1</li>")
    .replace(/(<li>.*<\/li>\n?)+/g, (m) => `<ul>${m}</ul>`)
    .split(/\n{2,}/)
    .map((b) => (/^<(h\d|ul)/.test(b) ? b : `<p>${b.replace(/\n/g, "<br/>")}</p>`))
    .join("");
  return <div className="prose-tv text-sm" dangerouslySetInnerHTML={{ __html: html }} />;
}

export function AIReading({ text, loading, error }: { text: string; loading: boolean; error: string }) {
  if (error) return <p className="text-bad text-sm">{error}</p>;
  if (!text && loading) return <p className="text-sm text-muted">AI đang luận giải…</p>;
  return <Md text={text} />;
}

export default function AIChat({ birth, enabled, tarot }: { birth: Birth; enabled: boolean; tarot?: TarotPick | null }) {
  const [history, setHistory] = useState<{ role: "user" | "assistant"; content: string }[]>([]);
  const [msg, setMsg] = useState("");
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState("");

  const send = async () => {
    const m = msg.trim();
    if (!m || busy) return;
    setMsg("");
    setErr("");
    const prev = history;
    setHistory([...prev, { role: "user", content: m }, { role: "assistant", content: "" }]);
    track("ai_question", "hoi_ai", m);
    setBusy(true);
    try {
      let acc = "";
      let natal_place = null;
      try { natal_place = JSON.parse(localStorage.getItem("tuvi.noi_sinh") || "null"); } catch { /* bỏ qua */ }
      // Bảng ngày do hệ thống in thêm thì AI không cần đọc lại; giữ lịch sử gọn dưới giới hạn máy chủ
      const sent = prev.map((h) => ({ ...h, content: h.content.split(/\n+### (?:Bảng chọn ngày|Ngày bạn hỏi)/)[0].slice(0, 3800) }));
      await streamText("/api/ai/chat", { birth, history: sent, message: m, tarot: tarot ?? null, natal_place: natal_place ?? { id: "ha_noi" } }, (t) => {
        acc += t;
        setHistory([...prev, { role: "user", content: m }, { role: "assistant", content: acc }]);
      });
    } catch (e) {
      setErr((e as Error).message);
      setHistory(prev);
    } finally {
      setBusy(false);
    }
  };

  const suggestions = ["Năm nay tôi có nên đổi việc không?", "Tháng nào trong năm thuận lợi để mua nhà?",
    "Năm nay tôi gặp sao gì, hạn gì?", "Ngày nào trong tháng này nên ký hợp đồng, đầu tư?", "Số chủ đạo của tôi nói gì về nghề nghiệp?", "Cung Mọc và Mặt Trăng của tôi nói gì?",
    ...(tarot ? ["Giải thích kỹ hơn lần rút Tarot vừa rồi"] : [])];

  return (
    <div className="grid gap-4">
    <div className="card p-5 grid gap-4">
      <div>
        <h3 className="font-serif font-bold text-lg">Đặt câu hỏi</h3>
        <p className="text-sm text-muted">AI trả lời dựa trên lá số, vận năm, vận tháng, sao hạn, thần số học, bản đồ sao của bạn
          {tarot ? " và lần rút Tarot gần nhất" : ""} — kèm căn cứ.</p>
      </div>
      {!enabled && (
        <div className="rounded-lg bg-gold-soft p-3 text-sm">
          Tính năng AI chưa được bật. Có thể bật miễn phí bằng Ollama (chạy ngay trên máy) hoặc Gemini (hạn mức miễn phí) —
          xem hướng dẫn trong README. Toàn bộ lá số, luận giải chi tiết, vận hạn và kiểm chứng vẫn hoạt động đầy đủ không cần AI.
        </div>
      )}
      <div className="grid gap-3">
        {history.map((h, i) => (
          <div key={i} className={h.role === "user" ? "justify-self-end max-w-[85%] rounded-xl bg-accent text-white px-3 py-2 text-sm" : "rounded-xl bg-surface-2 px-3 py-2"}>
            {h.role === "user" ? h.content : <AIReading text={h.content} loading={busy && i === history.length - 1} error="" />}
          </div>
        ))}
      </div>
      {err && <p className="text-bad text-sm">{err}</p>}
      {history.length === 0 && (
        <div className="flex flex-wrap gap-1.5">
          {suggestions.map((s) => <button key={s} type="button" className="btn-ghost" disabled={!enabled} onClick={() => setMsg(s)}>{s}</button>)}
        </div>
      )}
      <form className="flex gap-2" onSubmit={(e) => { e.preventDefault(); send(); }}>
        <input className="input" value={msg} maxLength={1000} placeholder="Đặt câu hỏi của bạn…"
          onChange={(e) => setMsg(e.target.value)} disabled={!enabled} />
        <button className="btn" disabled={!enabled || busy || !msg.trim()}>Gửi</button>
      </form>
    </div>
    <Sources method="Hệ thống chọn đúng dữ liệu theo chủ đề câu hỏi (cung chủ việc, vận năm/tháng, ngày được hỏi, các hệ thống khác), tự tính nhận định sơ bộ, rồi AI chỉ diễn đạt lại; ngày và điểm số do hệ thống in nguyên văn."
      items={["AI: Google Gemini (gói miễn phí); khi quá tải chuyển sang Groq (miễn phí), cuối cùng là AI chạy trên máy chủ. Họ tên được thay bằng «bạn» trước khi gửi.",
        "AI có thể diễn đạt sai — hệ thống tự kiểm tên sao/cung trong câu trả lời và cảnh báo nếu không khớp lá số.",
        "Câu hỏi về tiền, sức khỏe, kiện tụng luôn kèm lời lưu ý; không thay cho ý kiến chuyên môn."]} />
    </div>
  );
}
