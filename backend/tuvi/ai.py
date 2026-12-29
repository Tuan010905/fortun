"""Luận giải bằng AI (tùy chọn) — 3 nhà cung cấp:

  TUVI_AI_PROVIDER=ollama     Miễn phí, chạy ngay trên máy (cài Ollama + tải model). Mặc định model qwen2.5:7b.
  TUVI_AI_PROVIDER=gemini     Google Gemini, có hạn mức miễn phí (cần GEMINI_API_KEY từ Google AI Studio).
                              Mặc định gemini-3.5-flash-lite, lỗi/hết lượt thì tự chuyển model dự phòng rồi Ollama.
  TUVI_AI_PROVIDER=anthropic  Claude — chất lượng cao nhất, trả phí theo lượng dùng (ANTHROPIC_API_KEY).

Nguyên tắc: AI chỉ diễn đạt dữ liệu có cấu trúc + luận giải luật từ engine, không tự an sao.
"""
from __future__ import annotations

import json
import logging
import os
from collections.abc import AsyncIterator

from .interpret import kb

PROVIDER = os.environ.get("TUVI_AI_PROVIDER", "anthropic" if os.environ.get("TUVI_AI_ENABLED") == "1" else "")
MODELS = {
    "anthropic": os.environ.get("TUVI_AI_MODEL", "claude-opus-5-5"),
    # Flash-Lite: nhanh (~4 giây), hạn mức miễn phí cao hơn Flash, ít bị «quá tải» ở gói miễn phí
    "gemini": os.environ.get("TUVI_AI_MODEL", "gemini-3.5-flash-lite"),
    "ollama": os.environ.get("TUVI_AI_MODEL", "qwen2.5:7b"),
}
EFFORT = os.environ.get("TUVI_AI_EFFORT", "medium")
# Gemini lỗi (quá tải 503, hết lượt 429, model ngừng 404) trước khi kịp trả chữ nào → thử lần lượt các model này,
# rồi tới Ollama trên máy (nếu đang chạy). Tất cả đều miễn phí.
GEMINI_FALLBACK = [m.strip() for m in os.environ.get("TUVI_AI_FALLBACK", "gemini-3.1-flash-lite").split(",") if m.strip()]
LOCAL_FALLBACK = os.environ.get("TUVI_AI_LOCAL_FALLBACK", "1") == "1"
GEMINI_TIMEOUT_MS = int(os.environ.get("TUVI_GEMINI_TIMEOUT_MS", "15000"))
# Groq (groq.com) — nguồn miễn phí thứ hai khi Gemini quá tải. Thử 15/10/2026 với tài khoản chủ dự án: mỗi model
# 8.000 token/phút, 1.000 lượt/ngày (tính riêng từng model); một câu hỏi của app ~6.000 token vào + ~900 ra, 2–3 giây.
# qwen3.8-27b viết tiếng Việt tốt nhất, bám đúng kết luận hệ thống; gpt-oss-120b làm dự phòng. Llama đã bị Groq ngừng.
GROQ_KEY = os.environ.get("GROQ_API_KEY", "")
GROQ_MODELS = [m.strip() for m in os.environ.get("TUVI_GROQ_MODELS", "qwen/qwen3.8-27b,openai/gpt-oss-120b").split(",") if m.strip()]
GROQ_MAX_TOKENS = int(os.environ.get("TUVI_GROQ_MAX_TOKENS", "2000"))
log = logging.getLogger("tuvi.ai")
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434")

SYSTEM_RULES = """Bạn là chuyên gia Tử Vi Đẩu Số (Nam phái) viết luận giải bằng tiếng Việt cho người dùng phổ thông.

QUY TẮC BẮT BUỘC
1. Chỉ dựa trên dữ liệu JSON được cung cấp (sao, cung, độ sáng, cách cục, điểm số, các đoạn luận giải có sẵn).
   Không tự thêm sao, không tự an lại lá số, không bịa cách cục. Thiếu căn cứ thì nói rõ là chưa đủ căn cứ.
   Giữ đúng ý nghĩa sao như trong dữ liệu (ví dụ Hóa Kỵ là trở ngại, vướng mắc — không diễn giải thành điều tốt).
   Chỉ gọi cung bằng tên (Mệnh, Tài Bạch…), không dùng số thứ tự.
2. Viết theo lối "vì … nên …": mỗi nhận định quan trọng nêu rõ nguyên nhân trên lá số, kèm căn cứ trong
   ngoặc vuông, ví dụ: [Thiên Cơ đắc địa tại Mệnh]. Liên kết các yếu tố với nhau thành bức tranh thống nhất,
   không liệt kê rời rạc.
3. Giọng văn ấm áp, tích cực, mang tính định hướng và chiêm nghiệm. Không phán chắc chắn, không hù dọa,
   không nói về ngày mất hay bệnh hiểm nghèo cụ thể, không khuyên mua lễ/giải hạn, không khuyên đầu tư cụ thể.
4. Với hạn xấu: giải thích theo 3 bước — nghĩa thực tế, biểu hiện thường gặp, cách chủ động ứng phó.
5. Nếu người dùng có dấu hiệu khủng hoảng tâm lý hoặc ý định tự hại, ngừng luận giải và khuyến khích họ
   liên hệ người thân hoặc dịch vụ hỗ trợ khẩn cấp (cấp cứu 115).
6. Trình bày bằng Markdown gọn: tiêu đề ngắn (##), đoạn văn ngắn, gạch đầu dòng cho lời khuyên.
"""

TASKS = {
    "tong_quan": "Viết bài luận TỔNG QUAN lá số (700–1000 từ): tính cách, điểm mạnh, điểm cần lưu ý, cách cục nổi bật, "
                 "định hướng nghề nghiệp, tình duyên, tài lộc, và hành trình các đại vận.",
    "cung": "Viết bài luận CHI TIẾT cho cung được chỉ định (400–700 từ), đi qua: chính tinh, phụ tinh và Tứ Hóa, "
            "tam phương tứ chính, Tuần/Triệt và thời điểm ứng nghiệm, lời khuyên cụ thể.",
    "nam": "Viết bài luận VẬN HẠN NĂM (700–1000 từ): bối cảnh đại vận, tổng quan năm, công việc, tài chính, tình cảm, "
           "sức khỏe, các tháng then chốt, việc nên làm/tránh.",
    "thang": "Viết bài luận VẬN HẠN THÁNG (250–400 từ): trọng tâm tháng, cơ hội, lưu ý, 3 hành động cụ thể.",
}


def provider_name() -> str:
    return PROVIDER if PROVIDER in MODELS else ""


def enabled() -> bool:
    return bool(provider_name())


# ---------------- Claude ----------------
_anthropic = None


async def _stream_anthropic(messages: list[dict], max_tokens: int, rules: str = SYSTEM_RULES,
                            temperature: float = 0.6) -> AsyncIterator[str]:
    global _anthropic
    import anthropic
    if _anthropic is None:
        _anthropic = anthropic.AsyncAnthropic()
    knowledge = json.dumps(kb(), ensure_ascii=False, sort_keys=True)
    system = [
        {"type": "text", "text": rules},
        {"type": "text", "text": "KHO KIẾN THỨC THAM KHẢO (JSON):\n" + knowledge,
         "cache_control": {"type": "ephemeral", "ttl": "1h"}},
    ] if rules is SYSTEM_RULES else [{"type": "text", "text": rules}]
    async with _anthropic.beta.messages.stream(
        model=MODELS["anthropic"],
        max_tokens=max_tokens,
        system=system,
        messages=messages,
        output_config={"effort": EFFORT},
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
    ) as stream:
        async for text in stream.text_stream:
            yield text
        final = await stream.get_final_message()
        if final.stop_reason == "refusal":
            yield "\n\n_(Không thể tạo luận giải cho yêu cầu này.)_"


# ---------------- Gemini ----------------
_gemini = None


async def _stream_gemini(messages: list[dict], max_tokens: int, rules: str = SYSTEM_RULES,
                         temperature: float = 0.6, model: str | None = None) -> AsyncIterator[str]:
    global _gemini
    from google import genai
    from google.genai import types
    if _gemini is None:
        # Không để thư viện tự thử lại khi Gemini quá tải (503) — mặc định nó thử lại cả phút, người dùng phải chờ;
        # ta tự chuyển sang model dự phòng / Ollama ngay. timeout tính bằng mili giây cho lúc kết nối và chờ chữ đầu tiên.
        _gemini = genai.Client(http_options=types.HttpOptions(  # đọc GEMINI_API_KEY / GOOGLE_API_KEY từ môi trường
            timeout=GEMINI_TIMEOUT_MS, retry_options=types.HttpRetryOptions(attempts=1)))
    contents = [{"role": "model" if m["role"] == "assistant" else "user", "parts": [{"text": m["content"]}]}
                for m in messages]
    model = model or MODELS["gemini"]
    extra = {} if "lite" in model else {"thinking_config": types.ThinkingConfig(thinking_level="low")}
    config = types.GenerateContentConfig(system_instruction=rules, max_output_tokens=max_tokens,
                                         temperature=temperature, **extra)
    async for chunk in await _gemini.aio.models.generate_content_stream(
            model=model, contents=contents, config=config):
        if chunk.text:
            yield chunk.text


# ---------------- Groq (miễn phí, chuẩn OpenAI) ----------------
async def _stream_groq(messages: list[dict], max_tokens: int, rules: str = SYSTEM_RULES,
                       temperature: float = 0.6, model: str | None = None) -> AsyncIterator[str]:
    """Đọc luồng SSE «data: {...}» của Groq. Lỗi (429 hết lượt, 413 quá dài…) ném ra để chuyển phương án sau."""
    import httpx
    model = model or GROQ_MODELS[0]
    body = {"model": model, "stream": True, "temperature": temperature,
            "max_tokens": min(max_tokens, GROQ_MAX_TOKENS),
            "messages": [{"role": "system", "content": rules}] + messages}
    if "gpt-oss" in model:
        body["reasoning_effort"] = "low"      # model có bước «suy nghĩ» — giữ ngắn để nhanh và đỡ tốn token
    if "qwen" in model:
        body["reasoning_format"] = "hidden"   # không trả phần suy nghĩ ra cho người dùng
    headers = {"Authorization": f"Bearer {GROQ_KEY}", "Content-Type": "application/json"}
    async with httpx.AsyncClient(timeout=httpx.Timeout(90, connect=10)) as client:
        async with client.stream("POST", "https://api.groq.com/openai/v1/chat/completions", json=body, headers=headers) as r:
            if r.status_code != 200:
                raise RuntimeError(f"Groq {r.status_code}: {(await r.aread()).decode(errors='ignore')[:200]}")
            async for line in r.aiter_lines():
                if not line.startswith("data:"):
                    continue
                data = line[5:].strip()
                if data == "[DONE]":
                    break
                piece = (json.loads(data).get("choices") or [{}])[0].get("delta", {}).get("content")
                if piece:
                    yield piece


# ---------------- Ollama (cục bộ, miễn phí) ----------------
async def _stream_ollama(messages: list[dict], max_tokens: int, rules: str = SYSTEM_RULES,
                         temperature: float = 0.6) -> AsyncIterator[str]:
    import httpx
    # keep_alive: giữ model trong bộ nhớ 1 giờ — khi Gemini quá tải phải dùng Ollama thì không mất ~30 giây nạp lại model
    body = {"model": MODELS["ollama"], "stream": True, "keep_alive": "1h",
            "messages": [{"role": "system", "content": rules}] + messages,
            "options": {"num_predict": max_tokens, "num_ctx": 16384, "temperature": temperature}}
    async with httpx.AsyncClient(timeout=httpx.Timeout(600, connect=5)) as client:
        try:
            async with client.stream("POST", f"{OLLAMA_URL}/api/chat", json=body) as r:
                if r.status_code != 200:
                    detail = (await r.aread()).decode(errors="ignore")[:300]
                    yield f"_(Ollama báo lỗi {r.status_code}: {detail})_"
                    return
                async for line in r.aiter_lines():
                    if not line:
                        continue
                    data = json.loads(line)
                    piece = data.get("message", {}).get("content", "")
                    if piece:
                        yield piece
                    if data.get("done"):
                        break
        except httpx.ConnectError:
            yield "_(Không kết nối được Ollama. Hãy mở ứng dụng Ollama và chạy `ollama pull " + MODELS["ollama"] + "`.)_"


_STREAMERS = {"anthropic": _stream_anthropic, "gemini": _stream_gemini, "ollama": _stream_ollama}


async def _ollama_up() -> bool:
    import httpx
    try:
        async with httpx.AsyncClient(timeout=2) as client:
            return (await client.get(f"{OLLAMA_URL}/api/tags")).status_code == 200
    except httpx.HTTPError:
        return False


async def _stream(messages: list[dict], max_tokens: int, rules: str = SYSTEM_RULES,
                  temperature: float = 0.6) -> AsyncIterator[str]:
    if provider_name() != "gemini":
        async for t in _STREAMERS[provider_name()](messages, max_tokens, rules, temperature):
            yield t
        return
    last_err = ""
    for model in [MODELS["gemini"]] + [m for m in GEMINI_FALLBACK if m != MODELS["gemini"]]:
        started = False
        try:
            async for t in _stream_gemini(messages, max_tokens, rules, temperature, model):
                if not started:
                    log.warning("AI trả lời bằng %s", model)
                started = True
                yield t
            return
        except Exception as e:  # noqa: BLE001 — lỗi mạng/hạn mức của Gemini đều chuyển sang phương án sau
            if started:          # đã trả một phần thì không ghép câu trả lời của model khác
                yield "\n\n_(Kết nối AI bị ngắt giữa chừng, bạn hãy hỏi lại.)_"
                return
            last_err = str(e)[:120]
            log.warning("Gemini %s lỗi, chuyển phương án sau: %s", model, last_err)
    for gm in (GROQ_MODELS if GROQ_KEY else []):
        started = False
        try:
            async for t in _stream_groq(messages, max_tokens, rules, temperature, gm):
                if not started:
                    log.warning("AI trả lời bằng Groq %s (Gemini không dùng được)", gm)
                started = True
                yield t
            return
        except Exception as e:  # noqa: BLE001
            if started:
                yield "\n\n_(Kết nối AI bị ngắt giữa chừng, bạn hãy hỏi lại.)_"
                return
            last_err = str(e)[:120]
            log.warning("Groq %s lỗi, chuyển phương án sau: %s", gm, last_err)
    if LOCAL_FALLBACK and await _ollama_up():
        log.warning("AI trả lời bằng Ollama trên máy (Gemini, Groq không dùng được)")
        async for t in _stream_ollama(messages, max_tokens, rules, temperature):
            yield t
        return
    busy = "429" in last_err or "RESOURCE_EXHAUSTED" in last_err
    yield ("_(AI miễn phí đã dùng hết lượt hôm nay, bạn hãy thử lại sau. Lá số, luận giải và vận hạn vẫn xem được đầy đủ.)_"
           if busy else "_(AI đang quá tải, bạn hãy thử lại sau ít phút.)_")


def _dump(payload: dict) -> str:
    return json.dumps(payload, ensure_ascii=False, sort_keys=True)


async def stream_reading(task: str, payload: dict, question: str | None = None) -> AsyncIterator[str]:
    user = f"NHIỆM VỤ: {TASKS[task]}\n\nDỮ LIỆU LÁ SỐ VÀ PHÂN TÍCH (JSON):\n{_dump(payload)}"
    if question:
        user += f"\n\nCÂU HỎI THÊM CỦA NGƯỜI DÙNG: {question}"
    async for chunk in _stream([{"role": "user", "content": user}], max_tokens=8000):
        yield chunk


async def stream_chat(chart_payload: dict, history: list[dict], message: str) -> AsyncIterator[str]:
    """Hỏi đáp theo lá số. history: [{"role": "user"|"assistant", "content": str}]"""
    first = ("Đây là lá số và phân tích của tôi (JSON). Hãy trả lời các câu hỏi dựa trên dữ liệu này.\n"
             "Ngoài Tử Vi, dữ liệu còn có: «sao_han_nam_nay» (sao hạn dân gian — Cửu Diệu, 8 hạn, Tam Tai, Kim Lâu, "
             "Hoang Ốc), «than_so_hoc» (thần số học Pythagoras), có thể có «ban_do_sao» (chiêm tinh phương Tây) và «lan_rut_tarot_gan_nhat». Khi tôi hỏi về "
             "những mục này, hãy dùng đúng mục tương ứng, nói rõ đó là hệ thống khác Tử Vi, không trộn lẫn kết luận.\n"
             + _dump(chart_payload))
    messages = [{"role": "user", "content": first},
                {"role": "assistant", "content": "Tôi đã nhận lá số. Bạn muốn hỏi điều gì?"}]
    messages += history[-12:]
    messages.append({"role": "user", "content": message})
    async for chunk in _stream(messages, max_tokens=4000):
        yield chunk


TAROT_RULES = """Bạn là người đọc bài Tarot, viết tiếng Việt như đang trò chuyện với một người bình thường không biết gì về Tarot.
QUY TẮC BẮT BUỘC:
- Chỉ dựa vào các lá, vị trí và câu giải thích có sẵn trong JSON ("cau_he_thong", "tom_tat_he_thong"). Không đổi lá, không bịa nghĩa mới.
- Dùng lời đơn giản, câu ngắn. KHÔNG dùng thuật ngữ khó, KHÔNG nhắc «nghĩa gốc Waite», không liệt kê từ khóa.
- Mở đầu bằng 1–2 câu trả lời thẳng vào câu hỏi. Sau đó đi qua từng lá: mỗi lá 2–3 câu, gọi tên vị trí theo "vi_tri"
  và giải thích vì sao lá đó ở vị trí đó lại có ý nghĩa như vậy với người hỏi.
- Không phán chắc chắn về sức khỏe, pháp lý, tài chính, sinh tử. Nhắc nhẹ rằng Tarot để suy ngẫm, người hỏi tự quyết định.
- Kết thúc bằng 2–3 việc cụ thể nên làm. Tổng độ dài 250–450 chữ."""


async def stream_tarot(payload: dict) -> AsyncIterator[str]:
    user = "TRẢI BÀI TAROT CẦN LUẬN (JSON):\n" + _dump(payload)
    async for chunk in _stream([{"role": "user", "content": user}], max_tokens=3000, rules=TAROT_RULES):
        yield chunk


CHAT_RULES = """Bạn là chuyên gia Tử Vi Đẩu Số (Nam phái) trả lời câu hỏi của một người về chính lá số của họ, bằng tiếng Việt.
Hệ thống đã chọn sẵn «GÓI CĂN CỨ» (JSON) đúng với câu hỏi: các cung liên quan (cung chính + tam phương tứ chính),
điểm số, tín hiệu vận năm, 12 tháng tới chấm theo đúng chủ đề, năm then chốt, và «nhan_dinh_so_bo_cua_he_thong».

QUY TẮC BẮT BUỘC
1. Chỉ dùng thông tin trong GÓI CĂN CỨ. Không bịa sao, cung, cách cục, con số. Tên sao viết đúng như trong gói.
2. GIỮ ĐÚNG «ket_luan» trong «nhan_dinh_so_bo_cua_he_thong»: nếu là NÊN / CHƯA NÊN VỘI / CÓ THỂ NẾU CÓ ĐIỀU KIỆN
   thì không được kết luận ngược lại — nhiệm vụ của bạn là giải thích VÌ SAO và nêu điều kiện, cách làm cụ thể;
   nếu là ĐÁNH GIÁ thì trả lời thẳng điều được hỏi (vd nghề hợp, tính cách) và dùng đánh giá đó làm nền.
3. Bám đúng câu hỏi. Chỉ nói về lĩnh vực được hỏi; không lan sang sức khỏe, nhà cửa… nếu người dùng không hỏi.
4. Phải cụ thể: nêu điểm số (vd 45/100), tên cung, tên sao, tháng âm lịch kèm ngày dương lịch bắt đầu («tu_ngay»),
   năm then chốt. Cá nhân hóa theo «hoan_canh» của người hỏi nếu có.
5. Điểm số là quy đổi theo luật truyền thống, KHÔNG phải xác suất: không viết «chắc chắn thành công», «nhất định gặp may»;
   dùng «theo lá số thì thuận/kém thuận». Không phán chắc chắn, không hù dọa, không nói về cái chết hay chẩn đoán bệnh; không khuyên cúng giải hạn,
   không khuyên mã cổ phiếu/khoản đầu tư cụ thể. Nếu người hỏi có dấu hiệu khủng hoảng hoặc ý định tự hại: dừng luận,
   khuyên họ liên hệ người thân hoặc gọi 115.
6. Câu hỏi về sao hạn, thần số học, bản đồ sao, Tarot: dùng đúng mục tương ứng trong gói và nói rõ đó là hệ thống khác Tử Vi.
   Có «tet» (hỏi xông đất, xuất hành, cúng lễ, mở hàng, việc trước sau Tết): trả lời bằng đúng ngày, giờ, tuổi ghi trong đó, chép nguyên văn,
   không tự nghĩ ra ngày giờ hay tuổi khác; phần vận năm chỉ nói một câu.
7. «kinh_dich_ha_lac» là quẻ riêng của người hỏi: dùng MỘT câu ở «Trả lời ngắn» hoặc «Nên làm» để nói cách ứng xử,
   viết bằng lời thường theo đúng «cach_ung_xu» (vd «Kinh Dịch năm nay khuyên giữ nhịp, đừng mở thêm»), tên quẻ để trong ngoặc. Không để quẻ lật ngược «ket_luan». Không tự bịa quẻ khác.
8. Tránh câu ai đọc cũng thấy đúng («cần cố gắng», «hãy cẩn trọng»). Mỗi lời khuyên phải gắn với một căn cứ có tên trong gói.

KHUÔN TRẢ LỜI (Markdown, 300–550 chữ):
## Trả lời ngắn
1–2 câu trả lời thẳng câu hỏi theo đúng kết luận của hệ thống, kèm lý do chính và ĐIỂM SỐ (vd «Công danh 45/100»).
## Vì sao — căn cứ trên lá số
3–5 gạch đầu dòng, mỗi dòng dạng «Vì [căn cứ cụ thể: sao, cung, điểm] nên …».
## Thời điểm
Nếu nhận định có «ngay_cu_the» (người hỏi nhắc một ngày cụ thể) thì làm đúng theo đó: nói khả năng thành công theo
vận năm trước, rồi đánh giá riêng ngày đó (điểm, Hoàng/Hắc đạo, trực, giờ tốt, hoặc ngày nên dời sang).
Nếu có «chon_ngay» (hỏi ngày nào trong tháng/tuần): hệ thống TỰ IN bảng ngày đầy đủ ngay sau câu trả lời, nên ở đây
chỉ nêu 1–2 ngày đầu của «ngay_tot_nhat» (chép NGUYÊN VĂN ngày dương và âm lịch, không đổi tên tháng) và nhắc vận
năm/tháng đang ở mức nào để biết nên làm mạnh hay vừa phải. Không tự bịa ngày.
Nếu gói có «tra_loi_thoi_diem» thì làm đúng theo đó: nêu NĂM thuận trước, rồi mới tới tháng thuận để xúc tiến.
Ghi tháng thuận nhất và tháng nên tránh kèm ngày dương lịch bắt đầu.
## Nên làm
3 việc cụ thể, thực tế, gắn với đúng câu hỏi.
## Cần tránh
1–2 điều, nêu rõ vì sao."""


async def stream_answer(pack: dict, history: list[dict], message: str) -> AsyncIterator[str]:
    """Trả lời một câu hỏi bằng gói căn cứ đã chọn lọc (hoidap.build_pack)."""
    messages = history[-6:] + [{"role": "user", "content":
                                "GÓI CĂN CỨ (JSON):\n" + _dump(pack) + f"\n\nCÂU HỎI: {message}"}]
    async for chunk in _stream(messages, max_tokens=2500, rules=CHAT_RULES, temperature=0.3):
        yield chunk
