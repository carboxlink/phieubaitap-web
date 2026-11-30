# CHIẾN LƯỢC TĂNG TRƯỞNG SẢN PHẨM & DOANH THU BỀN VỮNG — PHIEUBAITAP.NET
> Bản chiến lược này là tài liệu lịch sử của mô hình SaaS cũ. Hướng hiện hành là app Windows dùng kho đề tạo sẵn, không bán gói/lượt và không tạo câu hỏi bằng AI; xem [GEMINI.md](../GEMINI.md). Các nội dung VIP/SePay bên dưới không còn là yêu cầu sản phẩm.

*(Tài liệu Chiến lược CPO & Kiến trúc Hệ thống — Dựa trên Khảo sát Trực tiếp Đối thủ Quốc tế / Việt Nam và Đối chiếu Codebase `PhieuBaiTap.net`)*

---

## PHẦN 1: BÁO CÁO KHẢO SÁT TRỰC TIẾP ĐỐI THỦ CẠNH TRANH (LIVE COMPETITOR TEARDOWN)

### 1.1. Bảng Đối Chiếu Chuyên Sâu 3 Nhóm Nền Tảng Thành Công Nhất

| Nhóm nền tảng | Đại diện khảo sát trực tiếp | Điểm "Aha! Moment" (15 giây đầu tiên) | Điểm nghẽn UX & Rào cản tại Việt Nam | Cơ chế Paywall (Free vs. VIP/Pro) & Giá thực tế |
| :--- | :--- | :--- | :--- | :--- |
| **1. Worksheet & ESL Quốc tế** | `ISLCollective`, `Liveworksheets`, `Quickworksheets`, `Twinkl`, `K5 Learning`, `Teach-This`, `Twee AI` | - **`ISLCollective` (194.000+ đề):** Xem trước ngay ảnh trang A4 nét (`1/2 page`) kèm nhãn `CEFR A1–C1` và 3 nút `Print / DOC / PDF`.<br>- **`Quickworksheets`:** Nhập 1 danh sách từ vựng -> đổ tự động ra 27 dạng bài (Wordsearch, Scramble, Cloze, Matching).<br>- **`K5 Learning`:** Vào là mở thẳng file PDF bài tập kèm trang đáp án mà không bắt đăng ký.<br>- **`Liveworksheets`:** Biến đề tĩnh thành bài tập tương tác tự chấm.<br>- **`Twee AI`:** Sinh bài đọc + câu hỏi CEFR từ chủ đề/YouTube trong 15 giây. | - **Tường đăng nhập chặn sớm:** `Quickworksheets` chuyển hướng `302` về `/account/login` ngay khi bấm chọn dạng bài; `Twee AI` chỉ cho 5 lượt thử.<br>- **Quảng cáo dày & chờ tải nhân tạo:** `ISLCollective` chèn 5–7 khung quảng cáo/trang + màn hình chờ *"Slow non-priority queue"*, giới hạn Free **1 lượt in/ngày (5 lượt/tháng)**; `Liveworksheets` hiện quảng cáo cả cho học sinh.<br>- **Lệch chương trình VN & giá cao:** Không bám sát SGK GDPT 2018 (`Global Success`, `i-Learn Smart Start`); giao diện 100% tiếng Anh gây khó cho giáo viên lớn tuổi. | - **`K5 Learning` (`$24/năm`):** Free tải lẻ PDF; thu phí để xóa nhãn cấp lớp/thương hiệu & tải trọn bộ.<br>- **`Quickworksheets` (`$3.99–$7.99/tháng`):** Khóa 24/27 dạng bài ở bản Free; bản Pro mở trình sửa *FinalTouches* & xóa header.<br>- **`Teach-This` (`$49.99/6 tháng – $89.99/năm`) & `Twinkl`:** Paywall cứng.<br>- **`ISLCollective` (`£5–£10/tháng`) & `Liveworksheets` (giới hạn 30 phiếu riêng tư):** Bán quyền tải không giới hạn, lưu riêng tư & tắt quảng cáo. |
| **2. Tạo Đề & Học Liệu Việt Nam** | `Azota`, `SHub Classroom`, `VietJack`, `Loigiaihay`, `Trắc nghiệm Online` | - **`Azota`:** Định vị cực sát giáo viên Việt Nam (*"Tạo đề thi trong 2 phút"*, bám sát GDPT 2018, hỗ trợ câu Đúng/Sai mới, chấm phiếu tô bằng camera điện thoại).<br>- **`VietJack` / `Loigiaihay`:** Phủ kín 100% các Unit SGK từ Lớp 1–12, chiếm lĩnh lưu lượng SEO Google khổng lồ. | - **`Azota`:** Bấm *"Trải nghiệm ngay"* bị đẩy thẳng sang màn hình đăng nhập; yêu cầu giáo viên phải tự chuẩn bị sẵn file `.docx` đúng cú pháp gạch chân/dấu chấm khắt khe; gói Free **khóa xuất file đề `.docx`**, giới hạn tải **1 file/tháng** và chèn quảng cáo vào màn hình làm bài của học sinh.<br>- **`VietJack` / `Loigiaihay`:** Chỉ là bài viết web nhiều quảng cáo nhấp nháy; giáo viên copy sang Word bị vỡ bảng biểu, lệch lề A4, mất 1–2 giờ căn chỉnh lại. | - **`Azota`:** Gói VIP Cá nhân **`149.000đ/tháng`** (`999.000đ/năm` ~ `83.250đ/tháng`) + hệ thống trừ **Point** phụ cho tác vụ AI/quét file lớn; Gói Trường học từ `2.900.000đ/tháng`.<br>- **`VietJack` / `Loigiaihay`:** Miễn phí đọc web kèm mật độ quảng cáo banner/popup cao. |
| **3. Luyện Thi Chuẩn Hóa (TOEIC / CEFR)** | `STUDY4`, `Test-English` | - **`STUDY4` (`/tests/`):** Giao diện sạch 0 quảng cáo rác, thẻ lọc ngang tức thì (`TOEIC`, `IELTS`, `THPTQG`, `HSK`, `JLPT`), hiện rõ thời lượng + số câu + micro-tags dạng câu hỏi + lượt thi thực tế.<br>- **`Test-English`:** Chia pill màu trực quan `A1 | A2 | B1 | B1+ | B2`, làm bài trắc nghiệm chấm điểm ngay không cần tạo tài khoản. | - **`STUDY4`:** Bẫy đăng nhập ở bước cuối (chọn phần thi & bấm giờ xong, nhấn *"Luyện tập"* mới ép đăng nhập); chỉ thuần làm trên màn hình — **không có chế độ dàn trang giấy A4 hay in phiếu phát trên lớp**.<br>- **`Test-English`:** Khóa hoàn toàn nút tải PDF ở bản miễn phí; file PDF tĩnh không cho giáo viên sửa tên trường hay trộn mã đề. | - **`Test-English Pro`:** `€59.90/năm` (`~1.650.000đ/năm`) lấy tính năng **Tải PDF in ấn** làm chốt chặn thu phí số 1.<br>- **`STUDY4`:** Kho đề online miễn phí làm phễu hút học viên -> bán khóa học & chấm AI Pro (`1.050.000đ – 1.950.000đ`). |

---

### 1.2. Đúc Kết 4 Câu Hỏi Chiến Lược Cho `PhieuBaiTap.net`

1. **Điểm "Aha! Moment" trong 15 giây đầu tiên là gì?**
   - Khác hẳn `Azota` và `Quickworksheets` (bắt đăng nhập trước khi thấy sản phẩm), giáo viên vào `PhieuBaiTap.net` **thấy ngay tờ giấy A4 thật chuẩn milimét nằm sẵn trên bàn làm việc**, đúng bài học SGK tuần này.
   - Chỉ trong 15 giây: bấm **`[🔀 Trộn Mã Đề 101–104]`** thấy câu hỏi và đáp án `A-B-C-D` tự đảo ngay trước mắt -> bấm **`[✏️ Sửa chữ trực tiếp]`** gõ tên Trường/Lớp lên giấy -> bấm **`[🖨️ In Phiếu / Xuất PDF]`** ra thẳng bản in A4 sắc nét kèm Tờ Đáp Án chấm bài — **tiết kiệm trọn vẹn 2 giờ gõ Word & căn lề!**

2. **Điểm nghẽn của đối thủ mà `PhieuBaiTap.net` hóa giải triệt để:**
   - **0 rào cản đăng nhập khi dùng thử & in đề:** Giáo viên lớn tuổi không rành công nghệ vào trang là chọn Lớp -> chọn Unit -> bấm In được ngay.
   - **0 quảng cáo rác trên tờ giấy học sinh & 0 quảng cáo trong chế độ Học sinh làm bài:** Khắc phục hoàn toàn điểm gây ức chế nhất của `ISLCollective`, `VietJack` và `Azota Free`.
   - **0 lệch lề / cắt đôi câu hỏi khi in:** Kết hợp `Paper-CSS` + `exam_paginator.js` + bộ kiểm định 19 chuẩn đề thi (`Global Success`, `CV 7991`, `Tuyển sinh 10`, `THPT 2025`, `TOEIC 50–200 câu`, `HSK`, `JLPT`, `TOPIK`).

3. **Ranh giới Free vs. VIP "Thuận Mua Vừa Bán" (High-Trust Freemium):**
   - **Miễn phí Trọn Đời (Thu hút 90% lưu lượng SEO & truyền miệng tổ bộ môn):** Không khóa dạng bài, không giới hạn 1 lượt/ngày như `ISLCollective`. Giáo viên được dùng miễn phí kho 245+ chuyên đề, trộn từng mã đề `101–104`, in kèm tờ đáp án, sửa chữ trực tiếp trên giấy. Mỗi tờ in miễn phí mang dòng watermark chìm tinh tế `PhieuBaiTap.net` + mã QR nghe phát âm -> biến mỗi lớp học 40 học sinh thành **40 điểm chạm lan tỏa thương hiệu tự nhiên tới phụ huynh**.
   - **Gói Giáo Viên VIP & Ủng Hộ Cà Phê (`19.000đ – 29.000đ/tháng` — chỉ bằng 1/5 giá `Azota` và 1/10 giá quốc tế):** Bán **"Thương hiệu Cá nhân + Tiết kiệm Thời gian Hàng loạt"**:
     1. **White-label 100%:** Tắt watermark hệ thống hoặc đóng dấu riêng *Tên Trường / Trung tâm / Cô Lan - SĐT*.
     2. **In Trọn Bộ 4 Mã Đề `101–104` + Bảng Đáp Án Tổng Hợp 4 Cột trong 1 Click (`Batch Exam Pack`):** Thay vì phải bấm trộn và in thủ công 4 lần.
     3. **Tủ Đề Của Tôi Không Giới Hạn (`saved_worksheets`):** Lưu lại bộ đề tâm đắc theo từng học kỳ để năm học sau mở ra in lại trong 3 giây.
     4. **In thẳng 0 giây & Cộng lượt tạo đề AI chuyên sâu.**

4. **Chi phí Vận hành Cực Thấp (Zero-Waste Architecture):**
   - Toàn bộ các tính năng tạo giá trị cao nhất — **Hoán vị Mã đề `101–104`**, **Xuất Bộ 4 Mã Đề `Batch Exam Pack`**, **Đồng bộ Tờ Đáp Án**, **Sửa chữ trực tiếp trên giấy (`FinalTouches` của Quickworksheets)**, **Đổi cỡ chữ `A- / Chuẩn / A+`**, **Bật/Tắt dòng kẻ ghi bài**, và **Kết xuất PDF qua `window.print()`** — đều chạy **100% phía trình duyệt bằng Alpine.js & Vanilla JS (`0% CPU/RAM Server`, `0ms độ trễ mạng`)**.

---

## PHẦN 2: ĐỐI CHIẾU CODEBASE HIỆN TẠI & BẢN ĐỒ TỐI ƯU HÓA 3 TRỤ CỘT

### 2.1. Tổng Quan Kiến Trúc Hiện Có Của `PhieuBaiTap.net`
- **Hạ tầng Backend & Dữ liệu (`core/`, `ai_engine/`, `databases/`):**
  - Kiến trúc Modular 7 ngăn kéo chuẩn `GEMINI.md` (mọi file code `.py`, `.js`, `.css` đều `<= 300` dòng).
  - `databases/core_users.db` tách biệt hoàn toàn với `databases/core_system.db` và 15 phân mảnh ngân hàng câu hỏi (`en`, `zh`, `ja`, `ko`, `vi` — 245+ chuyên đề chuẩn hóa), bảo vệ nâng cấp schema bằng `ALTER TABLE` tự động trong `core/user_db.py`.
- **Hạ tầng Dàn trang, Bảo mật & SEO (`print_engine/`, `monitor/`, `seo/`):**
  - `base_a4.html` + `exam_blueprints.js` + `exam_paginator.js` + `teacher_assistant.js`: Hỗ trợ 19 cấu trúc đề thi chuẩn và chế độ Học sinh trực tuyến không lộ đáp án (`/practice/{wid}`).
  - `security-guard.js` + `monitor/security_shield.py`: Bảo vệ chống copy/cào dữ liệu kết hợp `Authorized Print Token` an toàn 100% cho `Paper-CSS`.
  - `seo/` (`/llms.txt`, `/sitemap.xml`, `/danh-muc`, JSON-LD `LearningResource` & `Quiz`): Đón đầu lưu lượng tìm kiếm từ cả Google lẫn ChatGPT / Perplexity / Gemini.

---

### 2.2. Trụ Cột 1: Tối Đa Hóa Giá Trị Miễn Phí (Free Tier — Tạo Thói Quen Sử Dụng Hàng Ngày)

1. **`[🔀 Trộn Mã Đề 101, 102, 103, 104]` (1-Click Deterministic Exam Shuffler):**
   - Sử dụng bộ sinh số giả ngẫu nhiên có hạt giống (`Mulberry32` seeded bằng `worksheet_id + exam_code`) trong `print_engine/teacher_assistant.js`.
   - Đảo đồng thời **thứ tự câu hỏi** trong từng phần và **thứ tự phương án `A, B, C, D`**, tự động tính lại nhãn đáp án đúng (`data-ans`), cập nhật huy hiệu `MÃ ĐỀ: 101..104` ở góc phải Header A4 và dựng lại tức thì **Tờ Đáp Án Cuối Đề**.
2. **`[✅ Kèm Tờ Đáp Án Cuối Đề]` (Teacher's Answer Key Sheet):**
   - Nút gạt Alpine.js bật/tắt tờ `.sheet#answer-key-sheet` ở cuối đề: hiển thị đáp án chấm nhanh kèm giải thích tiếng Việt; khi tắt sẽ gắn `.hide-answer-key` (`display: none !important` cả trên màn hình lẫn bản in) giúp tiết kiệm giấy photocopy khi phát cho học sinh.
3. **`[✏️ Sửa chữ trực tiếp trên giấy]` (Inline Live Paper Editing):**
   - Cho phép giáo viên nhấp chuột trực tiếp vào Tên Trường, Tiêu đề kiểm tra, Lời dặn hoặc nội dung câu hỏi bất kỳ trên tờ A4 để gõ sửa như trên Word (hiện viền nét đứt xanh hướng dẫn trên màn hình và tự ẩn sạch 100% khi in).
4. **`[A- / Chuẩn / A+]` & `[📏 Dòng kẻ]` + Dải Đề Mẫu 1-Click:**
   - Chỉnh nhanh 3 nấc cỡ chữ bản in (`11pt` tiết kiệm giấy THCS/THPT — `12pt` chuẩn — `14pt` chữ to rõ cho Tiểu học), công tắc ẩn/hiện dòng chấm ghi bài của học sinh, và 4 nút chọn mẫu đề 1 chạm (*Ôn tập 15p*, *Kiểm tra 45p*, *Từ vựng có hình Tiểu học*, *Đề luyện thi tổng hợp*).

---

### 2.3. Trụ Cột 2: Mô Hình Doanh Thu Bền Vững (Freemium + Micro-VIP + VietQR Tự Động)

1. **Cấu trúc 3 Gói Linh Hoạt & Thân Thiện Với Túi Tiền Giáo Viên Việt Nam:**
   - **☕ Ủng hộ Cà phê Mùa thi — `19.000đ / 7 ngày Full VIP` (+20 lượt AI):** Giải pháp *"Micro-Sponsorship"* đột phá dành cho giáo viên chỉ cần ra đề đợt kiểm tra giữa kỳ / cuối kỳ, không bị áp lực đăng ký thuê bao tháng.
   - **🔥 Giáo Viên Chuyên Nghiệp — `29.000đ / 30 ngày VIP` (+100 lượt AI):** Rẻ bằng 1/5 `Azota` (`149.000đ/tháng`), mở khóa trọn bộ **White-label thương hiệu trường/lớp**, **In trọn bộ 4 mã đề `101–104` trong 1 click (`Batch Exam Pack`)**, và **Tủ Đề Của Tôi không giới hạn**.
   - **👑 Cả Năm Học / Trung Tâm — `199.000đ / 365 ngày VIP` (+600 lượt AI):** Chỉ `~545đ/ngày` cho tổ chuyên môn hoặc trung tâm ngoại ngữ.
2. **Thanh Toán VietQR Động (`img.vietqr.io`) + Duyệt Kép (Tự Động SePay & 1-Click Admin):**
   - Tự động nhúng `Mã đơn PBT... + UID{user.id} + Email` vào nội dung chuyển khoản QR.
   - Hỗ trợ đồng thời webhook tự động 24/7 (`/api/sepay/webhook`) và nút **`Duyệt đơn & Kích hoạt VIP 1-Click`** ngay trong trang quản trị `/admin/transaction/list` + cấu hình trực tiếp số tài khoản ngân hàng qua `.env` hoặc bảng `site_settings` tại `/admin/site-setting/list`.
3. **Tài Trợ Học Liệu Đúng Ngữ Cảnh (`Non-intrusive Native Sponsorship`):**
   - Khung tài trợ tĩnh có chiều cao cố định (`CLS = 0`), cô lập tuyệt đối bằng `.no-print .d-print-none` để **không bao giờ lọt vào trang giấy A4**, và tự động gỡ sạch khỏi DOM đối với tài khoản Giáo viên VIP.

---

### 2.4. Trụ Cột 3: Kiến Trúc Tối Ưu Hóa Chi Phí Server (Zero-Waste Architecture)

```mermaid
flowchart LR
    A["Kho Sharded SQLite\n(1 lần đọc nhẹ ~3KB)"] --> B["SSR Jinja2 + Paper-CSS\n(base_a4.html)"]
    B --> C["Alpine.js + Client Engine\n(0% tải CPU/RAM Server)"]
    C --> C1["Trộn Mã Đề 101–104\n& Đảo A-B-C-D tức thì"]
    C --> C2["Batch Exam Pack\n(Gộp 4 Mã Đề + Bảng Đáp Án)"]
    C --> C3["Sửa chữ trực tiếp,\nCỡ chữ A-/A+ & Dòng kẻ"]
    C1 & C2 & C3 --> D["window.print() Chuẩn A4\n(0MB PDF lưu trên Server)"]
```

- **0% Chi phí Render PDF phía Server:** Tuân thủ tuyệt đối Luật 2 & Luật 3 (`GEMINI.md`) — trình duyệt của giáo viên đảm nhận 100% việc dàn trang và xuất PDF vật lý `210mm × 297mm`.
- **Lưu trữ Tủ Đề Siêu Gọn (`saved_worksheets` trong `databases/core_users.db`):** Chỉ lưu JSON cấu trúc đề + mã đề + ghi chú lớp dạy (~3KB/bản ghi), cho phép 1 VPS phổ thông phục vụ hàng chục nghìn giáo viên cùng lúc trong mùa thi cao điểm mà không nghẽn RAM hay đầy ổ cứng.
