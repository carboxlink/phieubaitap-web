# PROJECT CONSTITUTION: PHIEUBAITAP WINDOWS DESKTOP APP

## 1. TỔNG QUAN DỰ ÁN & MÔ HÌNH KINH DOANH
- Sản phẩm: Ứng dụng Windows chọn/trộn phiếu từ kho đề biên soạn sẵn, in A4 kèm đáp án và luôn ghi phieubaitap.net ở chân trang thay cho mã QR. TTS chạy trên máy; trang nghe phát âm vẫn mở được từ ứng dụng.
- Thị trường mục tiêu: Giáo viên tiếng Anh và phụ huynh học sinh tại Việt Nam (bám sát các bộ SGK: Global Success, Family and Friends, i-Learn Smart Start, Wonderful World từ Lớp 1 đến Lớp 9).
- Không tạo câu hỏi bằng AI. Giữ TTS cục bộ để đọc phát âm.
- Mô hình doanh thu: Quảng cáo có nhãn, donate tự nguyện không mở khóa quyền lợi, và liên kết giới thiệu phần mềm đối tác có lựa chọn rõ ràng. Không tự cài phần mềm đối tác.
- Mục tiêu phát hành: Windows 10/11, PyWebView + FastAPI cục bộ; kho đề và TTS chạy trên máy. Không đóng gói API keys.

## 2. KIẾN TRÚC THƯ MỤC BẮT BUỘC (MODULAR ARCHITECTURE)
Mọi tính năng phải tách biệt vào đúng 7 ngăn kéo độc lập. QUY TẮC SỐNG CÒN: Không file code nào được vượt quá 300 dòng.

worksheet-app/
├── GEMINI.md                   # File Hiến pháp này (AI phải đọc trước mọi tác vụ)
├── core/                       # Cấu hình, database, desktop host và hạ tầng
│   └── desktop_app.py          # PyWebView launcher + FastAPI backend cục bộ
├── main.py                     # Khởi tạo FastAPI, gắn kết các Router & SQLAdmin
├── data/                       # NGĂN 1: Dữ liệu SGK chuẩn (JSON tĩnh)
├── ai_engine/                  # NGĂN 2: Kho đề, trộn phiếu và TTS cục bộ
├── print_engine/               # NGĂN 3: Dàn trang in A4 (base_a4.html, print_core.css, client_tools.js, widgets/)
├── auth/                       # NGĂN 4: Quản lý User bằng Gmail & Lịch sử đề
├── billing/                    # Mã thanh toán cũ, không mount vào app
├── analytics/                  # NGĂN 6: Quảng cáo, donate và thống kê
└── monitor/                    # NGĂN 7: Quản lý Tài nguyên & Chống sập giờ cao điểm

## 3. CÁC LUẬT CẤM TUYỆT ĐỐI VỚI AI LẬP TRÌNH (STRICT GUARDRAILS)
- LUẬT 1 (Bảo vệ Hợp đồng dữ liệu): Tuyệt đối KHÔNG tự ý đổi tên các trường (keys) trong `ai_engine/schemas.py` khi chưa được phép.
- LUẬT 2 (Không xuất PDF trên Server): Tuyệt đối KHÔNG cài đặt Puppeteer, Playwright, hay wkhtmltopdf trên Server để tránh tràn RAM. Việc xuất PDF/In ấn thực hiện 100% ở phía trình duyệt khách hàng thông qua `window.print()` và `paper-css`.
- LUẬT 3 (Không lưu file PDF vào ổ cứng): Lịch sử đề đã tạo chỉ lưu chuỗi `worksheet_json` (~3KB) vào Database.
- LUẬT 4 (Cô lập CSS): Mỗi widget bài tập phải dùng class có tiền tố riêng (`.ex-mcq-`, `.ex-match-`, `.ex-fill-`, `.ex-trace-`, `.ex-scram-`, `.ex-read-`).
- LUẬT 5 (Tách biệt chế độ Dev): Luôn hỗ trợ cờ `USE_MOCK_DATA=True` trong `.env` để đọc thẳng từ `data/mock_worksheet.json` khi test giao diện.
- LUẬT 6: Kho đề là nội dung biên soạn sẵn; không bật lại API tạo đề AI hoặc yêu cầu API key AI.
- LUẬT 7: Mọi quyền lợi cơ bản đều miễn phí; donate không được gắn với paywall, VIP hoặc lượt dùng.
- LUẬT 8: App desktop chỉ bind backend vào `127.0.0.1`; dữ liệu người dùng ghi dưới `%LOCALAPPDATA%\\PhieuBaiTap`.
- LUẬT 9: Quảng cáo/tài trợ không được in lên giấy A4 hoặc xuất hiện trong bài làm của học sinh.


- ARCHITECTURE RULES (zhanymkanov/fastapi-best-practices):
  1. Package-by-Feature: Mọi tính năng mới phải được đặt trong thư mục domain riêng (ai_engine/, auth/, billing/, analytics/, print_engine/). Tuyệt đối không tạo file .py lẻ tẻ ở thư mục gốc.
  2. Hạ tầng lõi (core/): Mọi cấu hình hệ thống (config.py, database.py, db_router.py, db_writer.py) phải nằm trong core/.
  3. Cấu trúc chuẩn trong mỗi Domain:
     + router.py: Chứa APIRouter định nghĩa endpoints. Không viết logic SQL hay xử lý nặng tại đây.
     + schemas.py: Chứa Pydantic models kiểm tra dữ liệu đầu vào/ra.
     + service.py (hoặc tên nghiệp vụ như generator.py, sepay_webhook.py): Chứa logic nghiệp vụ và tương tác DB.
     + dependencies.py: Chứa các hàm Depends().
  4. Giữ main.py siêu gọn: main.py chỉ dùng để khởi tạo FastAPI, mount static/templates và gắn các nhánh bằng app.include_router().
  5. Vệ sinh Git: Không bao giờ commit file .db, .db-shm, .db-wal hoặc các file .txt audit/dump lên Git.
