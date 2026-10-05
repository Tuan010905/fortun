# Sản phẩm: AI Tử Vi — "Tử vi kiểm chứng được"

> Trước khi nói về tương lai, chúng tôi nói đúng quá khứ của bạn.
> Mỗi lời luận đều có căn cứ — và đồng hành cùng bạn từng tháng.

## 1. Tổng hợp ưu điểm của các hệ thống hiện có (để học hỏi)

| Đối thủ | Ưu điểm đáng học | Áp dụng vào hệ thống |
|---|---|---|
| **tuvi.vn, lichngaytot, lichvannien365** | SEO cực mạnh, phủ hàng nghìn trang theo tuổi/năm; lịch âm, xem ngày | Trang SEO tự động theo tuổi × năm, theo sao × cung; lịch âm tích hợp |
| **AI Tử Vi – Vận Hạn (Horus AI)** | 4,8★/4.772 đánh giá; đủ ngày/tháng/năm/đại vận; chat với chuyên gia | Đủ 4 tầng vận hạn + lưu nhật; chat theo lá số |
| **Tử Vi Đại Việt** | Bảng giá 3 gói rõ ràng (89k–279k); "AI tạo + chuyên gia kiểm"; báo cáo 20–35 trang | Gói báo cáo PDF; kiểm duyệt chuyên gia cho kho kiến thức |
| **tuvi.id.vn** | Đa bộ môn, chatbot 24/7, tìm giờ sinh, hệ thống xu | Định giờ sinh bằng sự kiện đời (sâu hơn); credit linh hoạt |
| **ThayTuVi.AI** | Kết hợp Tử Vi + Tứ Trụ, thông điệp "không chung chung" | Luận có căn cứ, có độ chắc chắn |
| **Horos.vn** | Thương hiệu trẻ, cộng đồng, trò chơi 14 chính tinh, sự kiện offline | Học tử vi trên lá số của mình, gamification |
| **Thái Âm** | Nguyệt vận, nhật vận, chỉ số tổng hợp ("Huyền Khí") | Điểm số tháng/ngày, biểu đồ vận hạn |
| **文墨天机 (TQ)** | Chuẩn mực chuyên nghiệp: đa trường phái, lưu nguyệt/nhật/thời, cấu hình chi tiết | Chế độ Chuyên gia, cấu hình trường phái |
| **Co-Star** | Thông báo ngắn mỗi ngày, giọng văn sắc, tối giản, kết nối bạn bè | Thông báo hằng ngày, thẻ chia sẻ |
| **Jeomsin (Hàn)** | Miễn phí + quảng cáo mở khóa, bán thêm tư vấn thầy | Freemium + xem quảng cáo mở khóa + sàn thầy (giai đoạn sau) |

## 2. Điểm khác biệt (chưa đối thủ nào có đầy đủ)

1. **Kiểm chứng quá khứ** — hệ thống hỏi các mốc đã qua, người dùng xác nhận → "Độ khớp lá số".
2. **Luận có căn cứ** — mỗi nhận định gắn nhãn sao/cung/cách cục + độ chắc chắn; bấm để tô sáng trên lá số.
3. **Ý kiến thứ hai** — chụp ảnh lá số từ nơi khác để kiểm tra an sai và luận lại; phân tích "thầy nói vậy có đúng không".
4. **Định giờ sinh bằng sự kiện đời** — chấm điểm từng giờ ứng viên.
5. **Kế hoạch hành động theo tháng** + **chọn ngày theo lá số riêng** (không phải lịch chung).
6. **Hạn không phải án** — giải thích hạn bằng ngôn ngữ đời thường + cách chủ động; không bán giải hạn.
7. **Lá số gia đình**, hợp lá số thật (không chỉ hợp tuổi), quà Tết cho bố mẹ, giọng đọc.
8. **Học tử vi trên lá số của mình**; **Chế độ Chuyên gia** cho người hành nghề.
9. **"Năm của bạn"** (kiểu Wrapped) và **dòng thời gian đời** có nhật ký sự kiện.

## 3. Kiến trúc

```
web/ (Next.js)  ──►  backend/api (FastAPI)  ──►  backend/tuvi (engine)
                                              ├─ lunar.py      lịch âm Hồ Ngọc Đức
                                              ├─ chart.py      an ~110 sao
                                              ├─ vanhan.py     đại vận / tiểu vận / lưu niên / lưu nguyệt
                                              ├─ analysis.py   tam phương tứ chính, giáp, cách cục, điểm số
                                              ├─ verify.py     kiểm chứng quá khứ
                                              ├─ interpret.py  luận giải từ kho kiến thức (không cần AI)
                                              └─ ai.py         Claude (tùy chọn, cần API key)
```

Nguyên tắc: **engine tính đúng → luật phân tích → AI chỉ diễn đạt**. Hệ thống chạy được đầy đủ
không cần AI (dùng luận giải từ kho kiến thức); AI làm lời văn mượt hơn và trả lời hỏi đáp.

## 4. Lộ trình

| Giai đoạn | Nội dung | Trạng thái |
|---|---|---|
| 1 | Engine lịch âm + an sao đầy đủ + test | ✅ |
| 2 | Vận hạn 4 tầng, phân tích, cách cục, điểm số | ✅ |
| 3 | Kho kiến thức khởi đầu + luận giải có căn cứ | ✅ |
| 4 | Kiểm chứng quá khứ | ✅ |
| 5 | Web: nhập liệu, lá số tương tác, luận cung, vận hạn, kiểm chứng | ✅ |
| 6 | AI Claude (luận văn + hỏi đáp) | Có code, cần API key (tốn phí) |
| 7 | Định giờ sinh ✅ · lịch ngày cá nhân ✅ · lưu nhiều lá số ✅ · hợp đôi ✅ · chọn ngày tốt theo lá số ✅ | ✅ |
| 8 | Ý kiến thứ hai (đọc ảnh lá số), PDF, thanh toán, đăng nhập | Tiếp theo |
| 9 | SEO tự động, Zalo Mini App, thông báo | Tiếp theo |

## 5. Những việc cần chi phí (chờ chủ dự án duyệt)

- Claude API key (luận văn AI, hỏi đáp, đọc ảnh lá số) — trả theo lượng dùng.
- Tên miền + hosting (Vercel/Railway/VPS), cơ sở dữ liệu PostgreSQL.
- Cổng thanh toán VNPay/MoMo (phí giao dịch), đăng ký kinh doanh, tư vấn luật.
- Chuyên gia tử vi kiểm duyệt kho kiến thức và bảng Miếu/Hãm.
