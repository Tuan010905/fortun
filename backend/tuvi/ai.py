"""Luận giải bằng Claude (tùy chọn). Chỉ bật khi có thông tin xác thực Anthropic
(ANTHROPIC_API_KEY hoặc `ant auth login`) và TUVI_AI_ENABLED=1.

Nguyên tắc: AI chỉ diễn đạt dữ liệu có cấu trúc từ engine + kho kiến thức, không tự an sao.
"""
from __future__ import annotations

import json
import os
from collections.abc import AsyncIterator

from .interpret import kb

MODEL = os.environ.get("TUVI_AI_MODEL", "claude-opus-5-5")
EFFORT = os.environ.get("TUVI_AI_EFFORT", "medium")

SYSTEM_RULES = """Bạn là chuyên gia Tử Vi Đẩu Số (Nam phái) viết luận giải bằng tiếng Việt cho người dùng phổ thông.

QUY TẮC BẮT BUỘC
1. Chỉ dựa trên dữ liệu JSON được cung cấp (sao, cung, độ sáng, cách cục, điểm số, căn cứ). Không tự thêm sao,
   không tự an lại lá số, không bịa cách cục. Nếu dữ liệu không đủ để kết luận, nói rõ là chưa đủ căn cứ.
2. Mỗi nhận định quan trọng phải kèm căn cứ ngắn trong ngoặc vuông, ví dụ: [Thiên Cơ đắc địa tại Sửu].
3. Giọng văn ấm áp, tích cực, mang tính định hướng và chiêm nghiệm. Không phán chắc chắn, không hù dọa,
   không nói về ngày mất hay bệnh hiểm nghèo cụ thể, không khuyên mua lễ/giải hạn, không đưa lời khuyên đầu tư cụ thể.
4. Với hạn xấu: giải thích theo 3 bước — nghĩa thực tế, biểu hiện thường gặp, cách chủ động ứng phó.
5. Nếu người dùng có dấu hiệu khủng hoảng tâm lý hoặc ý định tự hại, ngừng luận giải và khuyến khích họ liên hệ
   người thân hoặc đường dây hỗ trợ (Tổng đài quốc gia bảo vệ trẻ em 111; cấp cứu 115).
6. Trình bày bằng Markdown gọn: tiêu đề ngắn, đoạn văn ngắn, gạch đầu dòng cho lời khuyên.
"""


def _system_blocks() -> list[dict]:
    """Phần hệ thống ổn định (quy tắc + kho kiến thức) — được cache để giảm chi phí."""
    knowledge = json.dumps(kb(), ensure_ascii=False, sort_keys=True)
    return [
        {"type": "text", "text": SYSTEM_RULES},
        {"type": "text", "text": "KHO KIẾN THỨC THAM KHẢO (JSON):\n" + knowledge,
         "cache_control": {"type": "ephemeral", "ttl": "1h"}},
    ]


def enabled() -> bool:
    return os.environ.get("TUVI_AI_ENABLED") == "1"


_client = None


def client():
    global _client
    if _client is None:
        import anthropic
        _client = anthropic.AsyncAnthropic()
    return _client


TASKS = {
    "tong_quan": "Viết bài luận TỔNG QUAN lá số (600–900 từ): tính cách, điểm mạnh, điểm cần lưu ý, cách cục nổi bật, "
                 "định hướng nghề nghiệp phù hợp.",
    "cung": "Viết bài luận chi tiết cho cung được chỉ định (300–600 từ): ý nghĩa cung, chính tinh, phụ tinh, "
            "tam phương tứ chính, Tuần/Triệt, lời khuyên.",
    "nam": "Viết bài luận VẬN HẠN NĂM (600–900 từ): bối cảnh đại vận, tổng quan năm, công việc, tài chính, tình cảm, "
           "sức khỏe, các tháng then chốt, việc nên làm/tránh.",
    "thang": "Viết bài luận VẬN HẠN THÁNG (200–350 từ): trọng tâm tháng, cơ hội, lưu ý, 2–3 hành động cụ thể.",
}


async def stream_reading(task: str, payload: dict, question: str | None = None) -> AsyncIterator[str]:
    user = (f"NHIỆM VỤ: {TASKS[task]}\n\n"
            f"DỮ LIỆU LÁ SỐ VÀ PHÂN TÍCH (JSON):\n{json.dumps(payload, ensure_ascii=False, sort_keys=True)}")
    if question:
        user += f"\n\nCÂU HỎI THÊM CỦA NGƯỜI DÙNG: {question}"
    async for chunk in _stream([{"role": "user", "content": user}], max_tokens=8000):
        yield chunk


async def stream_chat(chart_payload: dict, history: list[dict], message: str) -> AsyncIterator[str]:
    """Hỏi đáp theo lá số. history: [{"role": "user"|"assistant", "content": str}]"""
    first = ("Đây là lá số và phân tích của tôi (JSON). Hãy trả lời các câu hỏi dựa trên dữ liệu này.\n"
             + json.dumps(chart_payload, ensure_ascii=False, sort_keys=True))
    messages = [{"role": "user", "content": first},
                {"role": "assistant", "content": "Tôi đã nhận lá số. Bạn muốn hỏi điều gì?"}]
    messages += history[-12:]
    messages.append({"role": "user", "content": message})
    async for chunk in _stream(messages, max_tokens=4000):
        yield chunk


async def _stream(messages: list[dict], max_tokens: int) -> AsyncIterator[str]:
    async with client().beta.messages.stream(
        model=MODEL,
        max_tokens=max_tokens,
        system=_system_blocks(),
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
