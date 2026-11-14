# PROJECT CONSTITUTION: WEB TẠO PHIẾU BÀI TẬP TIẾNG ANH TỰ ĐỘNG (A4 PRINTABLE SAAS)

## 1. TỔNG QUAN DỰ ÁN & MÔ HÌNH KINH DOANH
- Sản phẩm: Web ứng dụng tạo phiếu bài tập tiếng Anh (Printable Worksheet Generator) chuẩn khổ giấy A4 kèm đáp án (Answer Key) và mã QR nghe phát âm trên tên miền phieubaitap.net.
- Thị trường mục tiêu: Giáo viên tiếng Anh và phụ huynh học sinh tại Việt Nam (bám sát các bộ SGK: Global Success, Family and Friends, i-Learn Smart Start, Wonderful World từ Lớp 1 đến Lớp 9).
- Mô hình doanh thu: Tặng 3 lượt miễn phí khi đăng nhập Gmail; nạp lẻ từ 15.000đ hoặc mua gói VIP tháng/năm qua mã VietQR động của SePay.

## 2. KIẾN TRÚC THƯ MỤC BẮT BUỘC (MODULAR ARCHITECTURE)
Mọi tính năng phải tách biệt vào đúng 7 ngăn kéo độc lập. QUY TẮC SỐNG CÒN: Không file code nào được vượt quá 300 dòng.

worksheet-app/
├── GEMINI.md                   # File Hiến pháp này (AI phải đọc trước mọi tác vụ)
├── config.py                   # Biến môi trường (.env), cấu hình giá, API Keys
├── database.py                 # SQLAlchemy 2.0 + SQLite (chế độ WAL mode)
├── main.py                     # Khởi tạo FastAPI, gắn kết các Router & SQLAdmin
├── data/                       # NGĂN 1: Dữ liệu SGK chuẩn (JSON tĩnh)
├── ai_engine/                  # NGĂN 2: Bộ não AI & Kiểm duyệt dữ liệu (schemas.py, prompts.py, generator.py)
├── print_engine/               # NGĂN 3: Dàn trang in A4 (base_a4.html, print_core.css, client_tools.js, widgets/)
├── auth/                       # NGĂN 4: Quản lý User bằng Gmail & Lịch sử đề
├── billing/                    # NGĂN 5: Thanh toán tự động SePay Webhook
├── analytics/                  # NGĂN 6: Tracking Quảng cáo & Chi phí Token
└── monitor/                    # NGĂN 7: Quản lý Tài nguyên & Chống sập giờ cao điểm

## 3. CÁC LUẬT CẤM TUYỆT ĐỐI VỚI AI LẬP TRÌNH (STRICT GUARDRAILS)
- LUẬT 1 (Bảo vệ Hợp đồng dữ liệu): Tuyệt đối KHÔNG tự ý đổi tên các trường (keys) trong `ai_engine/schemas.py` khi chưa được phép.
- LUẬT 2 (Không xuất PDF trên Server): Tuyệt đối KHÔNG cài đặt Puppeteer, Playwright, hay wkhtmltopdf trên Server để tránh tràn RAM. Việc xuất PDF/In ấn thực hiện 100% ở phía trình duyệt khách hàng thông qua `window.print()` và `paper-css`.
- LUẬT 3 (Không lưu file PDF vào ổ cứng): Lịch sử đề đã tạo chỉ lưu chuỗi `worksheet_json` (~3KB) vào Database.
- LUẬT 4 (Cô lập CSS): Mỗi widget bài tập phải dùng class có tiền tố riêng (`.ex-mcq-`, `.ex-match-`, `.ex-fill-`, `.ex-trace-`, `.ex-scram-`, `.ex-read-`).
- LUẬT 5 (Tách biệt chế độ Dev): Luôn hỗ trợ cờ `USE_MOCK_DATA=True` trong `.env` để đọc thẳng từ `data/mock_worksheet.json` khi test giao diện.