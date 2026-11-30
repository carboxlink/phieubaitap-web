"""
Seed 42 Bộ Đề Kiểm Tra Cuối Học Kỳ I & Học Kỳ II chuẩn GDPT 2018 vào 5 shard SQLite:
- Toán Tiểu học (Lớp 1–5): 10 đề (HK1 + HK2)
- Tiếng Việt Tiểu học (Lớp 1–5): 10 đề (HK1 + HK2)
- Tiếng Anh Global Success (Lớp 3–9): 14 đề (HK1 + HK2)
- Toán THCS & KHTN THCS (Lớp 6–9): 8 đề (HK1)
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core import db_router, db_writer

MATH_PRI = "Toán Tiểu Học Chuẩn GDPT 2018 (Lớp 1 – Lớp 5)"
VI_PRI = "Tiếng Việt Tiểu Học (Kết Nối Tri Thức)"
EN_GS = "Global Success"
MATH_SEC = "Toán THCS & Ôn Thi Vào Lớp 10 (Lớp 6 – Lớp 9)"
KHTN_SEC = "Khoa Học Tự Nhiên THCS GDPT 2018 (Lớp 6 – Lớp 9)"


def _build_math_primary() -> dict:
    specs = {
        (1, 1): ("Số trong phạm vi 10, phép cộng trừ & hình học cơ bản", [
            ("Số bé nhất trong các số 7, 2, 9, 4 là:", ["2", "4", "7", "9"], 0, "So sánh: 2 < 4 < 7 < 9 nên số bé nhất là 2."),
            ("Kết quả của phép tính 5 + 4 - 2 bằng:", ["7", "6", "8", "5"], 0, "5 + 4 = 9; 9 - 2 = 7."),
            ("Số thích hợp điền vào chỗ chấm: 3 + ... = 9 là:", ["6", "5", "7", "4"], 0, "3 + 6 = 9."),
            ("Hình nào sau đây có 3 cạnh và 3 đỉnh?", ["Hình tam giác", "Hình tròn", "Hình vuông", "Hình chữ nhật"], 0, "Hình tam giác có 3 cạnh, 3 đỉnh."),
            ("Lan có 4 bông hoa, mẹ cho thêm 5 bông hoa. Lan có tất cả:", ["9 bông hoa", "8 bông hoa", "7 bông hoa", "10 bông hoa"], 0, "4 + 5 = 9 bông hoa."),
            ("So sánh: 6 + 3 ... 10 - 1. Dấu thích hợp là:", ["=", ">", "<", "+"], 0, "6 + 3 = 9 và 10 - 1 = 9 nên điền dấu =."),
        ], [("4 + 5 =", "9"), ("10 - 3 =", "7"), ("8 - 2 =", "6"), ("3 + 5 =", "8")],
           [("Kết quả của 7 + 3 là _________.", "10", "1"), ("Kết quả của 9 - 4 là _________.", "5", "5"), ("Số liền sau số 8 là _________.", "9", "9"), ("Số liền trước số 6 là _________.", "5", "5")],
           [("9 / bằng / 4 / cộng / 5 / .", "4 cộng 5 bằng 9."), ("3 / bằng / 8 / trừ / 5 / .", "8 trừ 5 bằng 3.")],
           "Vườn nhà An có 5 cây cam và 4 cây chanh. Sáng nay bố trồng thêm 1 cây bưởi.",
           [("Vườn nhà An có tất cả bao nhiêu cây cam và chanh?", "9 cây."), ("Sau khi bố trồng thêm, vườn có tất cả bao nhiêu cây?", "10 cây.")]),
        (1, 2): ("Số trong phạm vi 100, cộng trừ không nhớ & xem giờ đúng", [
            ("Số gồm 4 chục và 7 đơn vị là:", ["47", "74", "40", "70"], 0, "4 chục và 7 đơn vị viết là 47."),
            ("Kết quả của phép tính 32 + 25 là:", ["57", "58", "67", "47"], 0, "32 + 25 = 57."),
            ("Kết quả của phép tính 86 - 34 là:", ["52", "42", "54", "62"], 0, "86 - 34 = 52."),
            ("Một tuần lễ có mấy ngày?", ["7 ngày", "5 ngày", "6 ngày", "8 ngày"], 0, "Một tuần có 7 ngày từ Thứ Hai đến Chủ Nhật."),
            ("Đồng hồ có kim ngắn chỉ số 8, kim dài chỉ số 12 là mấy giờ?", ["8 giờ đúng", "12 giờ đúng", "8 giờ rưỡi", "7 giờ đúng"], 0, "Kim dài chỉ số 12 là giờ đúng: 8 giờ."),
            ("Băng giấy dài 45 cm, cắt đi 15 cm còn lại:", ["30 cm", "35 cm", "25 cm", "60 cm"], 0, "45 - 15 = 30 cm."),
        ], [("24 + 13 =", "37"), ("68 - 25 =", "43"), ("50 + 30 =", "80"), ("99 - 44 =", "55")],
           [("Số lớn nhất có hai chữ số là _________.", "99", "9"), ("Kết quả 41 + 26 là _________.", "67", "6"), ("Kết quả 75 - 23 là _________.", "52", "5"), ("1 tuần lễ có _________ ngày.", "7", "7")],
           [("7 / Một / có / tuần / ngày / .", "Một tuần có 7 ngày."), ("30 / bằng / 50 / trừ / 20 / .", "50 trừ 20 bằng 30.")],
           "Lớp 1A có 18 bạn nữ và 11 bạn nam. Hôm nay cả lớp đi tham quan vườn thú.",
           [("Lớp 1A có tất cả bao nhiêu học sinh?", "29 học sinh."), ("Số bạn nữ nhiều hơn số bạn nam bao nhiêu bạn?", "7 bạn.")]),
        (2, 1): ("Cộng trừ có nhớ trong phạm vi 100, lít, ki-lô-gam & ngày giờ", [
            ("Kết quả của phép tính 38 + 27 là:", ["65", "55", "64", "75"], 0, "38 + 27 = 65."),
            ("Kết quả của phép tính 82 - 36 là:", ["46", "56", "44", "48"], 0, "82 - 36 = 46."),
            ("1 ngày có bao nhiêu giờ?", ["24 giờ", "12 giờ", "60 giờ", "30 giờ"], 0, "Một ngày đêm có 24 giờ."),
            ("Bao gạo cân nặng 25 kg, bao đường nhẹ hơn bao gạo 8 kg. Bao đường nặng:", ["17 kg", "33 kg", "18 kg", "16 kg"], 0, "25 - 8 = 17 kg."),
            ("Can thứ nhất đựng 16 lít nước, can thứ hai đựng 19 lít. Cả hai can đựng:", ["35 lít", "34 lít", "25 lít", "36 lít"], 0, "16 + 19 = 35 lít."),
            ("Tìm x biết: x + 18 = 45. Giá trị của x là:", ["27", "63", "37", "23"], 0, "x = 45 - 18 = 27."),
        ], [("46 + 29 =", "75"), ("71 - 28 =", "43"), ("18 + 37 =", "55"), ("90 - 45 =", "45")],
           [("1 ngày có _________ giờ.", "24", "2"), ("Kết quả của 54 + 28 là _________.", "82", "8"), ("Kết quả của 63 - 19 là _________.", "44", "4"), ("2 giờ chiều còn gọi là _________ giờ.", "14", "1")],
           [("24 / Một / có / ngày / giờ / .", "Một ngày có 24 giờ."), ("65 / bằng / 38 / cộng / 27 / .", "38 cộng 27 bằng 65.")],
           "Cửa hàng buổi sáng bán được 28 lít dầu, buổi chiều bán nhiều hơn buổi sáng 14 lít dầu.",
           [("Buổi chiều cửa hàng bán được bao nhiêu lít dầu?", "42 lít dầu."), ("Cả hai buổi cửa hàng bán được bao nhiêu lít dầu?", "70 lít dầu.")]),
        (2, 2): ("Bảng nhân chia 2 & 5, số trong phạm vi 1000 & đo độ dài", [
            ("Kết quả của phép tính 5 × 7 là:", ["35", "30", "40", "25"], 0, "5 × 7 = 35."),
            ("Kết quả của phép chia 18 : 2 là:", ["9", "8", "7", "6"], 0, "18 : 2 = 9."),
            ("Số gồm 6 trăm, 3 chục và 5 đơn vị viết là:", ["635", "653", "365", "536"], 0, "Viết là 635."),
            ("1 mét (m) bằng bao nhiêu xăng-ti-mét (cm)?", ["100 cm", "10 cm", "1000 cm", "50 cm"], 0, "1 m = 100 cm."),
            ("Kết quả của phép tính 425 + 314 là:", ["739", "738", "729", "639"], 0, "425 + 314 = 739."),
            ("Có 30 cái kẹo chia đều vào 5 túi. Mỗi túi có:", ["6 cái kẹo", "5 cái kẹo", "7 cái kẹo", "8 cái kẹo"], 0, "30 : 5 = 6 cái kẹo."),
        ], [("2 × 8 =", "16"), ("45 : 5 =", "9"), ("340 + 250 =", "590"), ("860 - 320 =", "540")],
           [("1 m bằng _________ cm.", "100", "1"), ("1 km bằng _________ m.", "1000", "1"), ("Kết quả 5 × 9 là _________.", "45", "4"), ("Kết quả 20 : 2 là _________.", "10", "1")],
           [("100 / 1 mét / bằng / xăng-ti-mét / .", "1 mét bằng 100 xăng-ti-mét."), ("6 / bằng / 30 / chia / 5 / .", "30 chia 5 bằng 6.")],
           "Cô giáo có 35 quyển vở chia đều làm phần thưởng cho 5 tổ học sinh xuất sắc.",
           [("Mỗi tổ nhận được bao nhiêu quyển vở?", "7 quyển vở."), ("Nếu có thêm 1 tổ nữa cùng nhận 7 quyển thì cần tất cả bao nhiêu quyển?", "42 quyển vở.")]),
        (3, 1): ("Nhân chia trong phạm vi 1000, biểu thức số & hình học", [
            ("Giá trị của biểu thức 120 + 40 × 3 là:", ["240", "480", "160", "360"], 0, "Nhân chia trước: 40 × 3 = 120; 120 + 120 = 240."),
            ("Kết quả của phép tính 214 × 4 là:", ["856", "846", "854", "866"], 0, "214 × 4 = 856."),
            ("Kết quả của phép chia 486 : 6 là:", ["81", "82", "71", "86"], 0, "486 : 6 = 81."),
            ("Chu vi hình vuông có cạnh 15 cm là:", ["60 cm", "30 cm", "225 cm", "45 cm"], 0, "Chu vi hình vuông = 15 × 4 = 60 cm."),
            ("1 kg bằng bao nhiêu gam (g)?", ["1000 g", "100 g", "10 g", "500 g"], 0, "1 kg = 1000 g."),
            ("Gấp 25 lên 4 lần rồi bớt đi 15 ta được:", ["85", "100", "115", "75"], 0, "25 × 4 - 15 = 100 - 15 = 85."),
        ], [("125 × 4 =", "500"), ("369 : 3 =", "123"), ("(30 + 20) × 5 =", "250"), ("Chu vi hình vuông cạnh 9 cm", "36 cm")],
           [("1 kg bằng _________ gam.", "1000", "1"), ("Giá trị của 150 × 2 là _________.", "300", "3"), ("Kết quả 648 : 8 là _________.", "81", "8"), ("Chu vi hình chữ nhật dài 12 cm, rộng 8 cm là _________ cm.", "40", "4")],
           [("cạnh / Chu vi / hình vuông / nhân 4 / bằng / .", "Chu vi hình vuông bằng cạnh nhân 4."), ("240 / bằng / 120 + 40 × 3 / .", "120 + 40 × 3 bằng 240.")],
           "Một mảnh vườn hình chữ nhật có chiều dài 24 m và chiều rộng bằng một nửa chiều dài.",
           [("Chiều rộng mảnh vườn là bao nhiêu mét?", "12 m."), ("Chu vi mảnh vườn hình chữ nhật đó là bao nhiêu mét?", "72 m.")]),
        (3, 2): ("Số đến 100 000, diện tích hình chữ nhật & bài toán rút về đơn vị", [
            ("Diện tích hình chữ nhật có chiều dài 14 cm, chiều rộng 6 cm là:", ["84 cm²", "40 cm²", "20 cm²", "74 cm²"], 0, "S = 14 × 6 = 84 cm²."),
            ("Kết quả của phép tính 24 560 + 13 440 là:", ["38 000", "37 900", "38 100", "37 000"], 0, "24 560 + 13 440 = 38 000."),
            ("Mua 4 quyển vở hết 32 000 đồng. Mua 7 quyển vở như thế hết:", ["56 000 đồng", "48 000 đồng", "64 000 đồng", "52 000 đồng"], 0, "1 quyển = 8 000đ; 7 quyển = 56 000đ."),
            ("Diện tích hình vuông có cạnh 9 cm là:", ["81 cm²", "36 cm²", "18 cm²", "72 cm²"], 0, "S = 9 × 9 = 81 cm²."),
            ("Kết quả phép chia 4 824 : 4 là:", ["1 206", "1 260", "1 026", "1 216"], 0, "4 824 : 4 = 1 206."),
            ("Tháng 2 của năm nhuận có bao nhiêu ngày?", ["29 ngày", "28 ngày", "30 ngày", "31 ngày"], 0, "Năm nhuận tháng 2 có 29 ngày."),
        ], [("Diện tích hình vuông cạnh 8 cm", "64 cm²"), ("12 000 × 3 =", "36 000"), ("8 400 : 4 =", "2 100"), ("1 giờ 15 phút =", "75 phút")],
           [("Diện tích hình chữ nhật dài 9 cm, rộng 5 cm là _________ cm².", "45", "4"), ("2 giờ bằng _________ phút.", "120", "1"), ("Kết quả 15 000 + 25 000 là _________.", "40000", "4"), ("Tháng 8 có _________ ngày.", "31", "3")],
           [("rộng / Diện tích / dài / nhân / bằng / .", "Diện tích bằng dài nhân rộng."), ("29 / Tháng 2 / năm nhuận / ngày / có / .", "Tháng 2 năm nhuận có 29 ngày.")],
           "Có 45 kg gạo đựng đều vào 9 bao. Cửa hàng đã bán đi 4 bao gạo đó.",
           [("Mỗi bao đựng bao nhiêu ki-lô-gam gạo?", "5 kg."), ("Cửa hàng còn lại bao nhiêu ki-lô-gam gạo?", "25 kg.")]),
        (4, 1): ("Số có nhiều chữ số, trung bình cộng, hai đường thẳng vuông góc & song song", [
            ("Trung bình cộng của ba số 24, 36 và 45 là:", ["35", "34", "36", "40"], 0, "(24 + 36 + 45) : 3 = 105 : 3 = 35."),
            ("Năm 2026 thuộc thế kỷ thứ mấy?", ["Thế kỷ XXI (21)", "Thế kỷ XX (20)", "Thế kỷ XXII (22)", "Thế kỷ XIX (19)"], 0, "Từ 2001 đến 2100 là thế kỷ XXI."),
            ("3 tấn 50 kg bằng bao nhiêu ki-lô-gam?", ["3 050 kg", "350 kg", "3 500 kg", "30 050 kg"], 0, "3 tấn = 3 000 kg; + 50 kg = 3 050 kg."),
            ("Tổng hai số là 60, hiệu hai số là 12. Số lớn là:", ["36", "24", "48", "30"], 0, "Số lớn = (60 + 12) : 2 = 36."),
            ("Góc bẹt có số đo bằng bao nhiêu độ?", ["180°", "90°", "60°", "360°"], 0, "Góc vuông 90°, góc bẹt 180°."),
            ("Giá trị của chữ số 7 trong số 4 725 108 là:", ["700 000", "70 000", "7 000", "7 000 000"], 0, "Chữ số 7 ở hàng trăm nghìn."),
        ], [("1 tấn =", "1 000 kg"), ("1 thế kỷ =", "100 năm"), ("Số đo góc vuông", "90°"), ("Trung bình cộng 10, 20, 30", "20")],
           [("Góc vuông có số đo bằng _________ độ.", "90", "9"), ("2 tạ 5 kg bằng _________ kg.", "205", "2"), ("Trung bình cộng của 18 và 26 là _________.", "22", "2"), ("1 phút bằng _________ giây.", "60", "6")],
           [("180 độ / Góc bẹt / bằng / số đo / có / .", "Góc bẹt có số đo bằng 180 độ."), ("1000 / 1 tấn / ki-lô-gam / bằng / .", "1 tấn bằng 1000 ki-lô-gam.")],
           "Hai lớp 4A và 4B trồng được tất cả 84 cây xanh. Lớp 4A trồng nhiều hơn lớp 4B là 12 cây.",
           [("Lớp 4A trồng được bao nhiêu cây xanh?", "48 cây."), ("Lớp 4B trồng được bao nhiêu cây xanh?", "36 cây.")]),
        (4, 2): ("Phân số, các phép tính với phân số & diện tích hình bình hành, hình thoi", [
            ("Phân số nào bằng phân số 3/4?", ["9/12", "6/10", "12/15", "8/12"], 0, "3/4 = (3×3)/(4×3) = 9/12."),
            ("Kết quả của phép cộng 2/5 + 3/10 là:", ["7/10", "5/15", "5/10", "1/2"], 0, "2/5 + 3/10 = 4/10 + 3/10 = 7/10."),
            ("3/5 của 45 kg là:", ["27 kg", "15 kg", "30 kg", "25 kg"], 0, "45 × 3 : 5 = 27 kg."),
            ("Diện tích hình bình hành có độ dài đáy 15 cm, chiều cao 8 cm là:", ["120 cm²", "60 cm²", "46 cm²", "23 cm²"], 0, "S = a × h = 15 × 8 = 120 cm²."),
            ("Diện tích hình thoi có hai đường chéo 12 cm và 10 cm là:", ["60 cm²", "120 cm²", "22 cm²", "44 cm²"], 0, "S = (12 × 10) : 2 = 60 cm²."),
            ("Kết quả của phép chia 3/4 : 1/2 là:", ["3/2", "3/8", "2/3", "4/3"], 0, "3/4 × 2/1 = 6/4 = 3/2."),
        ], [("Rút gọn 12/18", "2/3"), ("2/3 × 3/5 =", "2/5"), ("1 - 3/7 =", "4/7"), ("1 m² =", "10 000 cm²")],
           [("Phân số rút gọn của 15/25 là _________.", "3/5", "3"), ("2/3 của 30 là _________.", "20", "2"), ("1 dm² bằng _________ cm².", "100", "1"), ("Kết quả 5/6 - 1/2 là _________.", "1/3", "1")],
           [("nhân / hình bình hành / bằng / đáy / chiều cao / Diện tích / .", "Diện tích hình bình hành bằng đáy nhân chiều cao."), ("2/3 / Rút gọn / được / phân số 8/12 / .", "Rút gọn phân số 8/12 được 2/3.")],
           "Một mảnh đất hình chữ nhật có chiều dài 30 m, chiều rộng bằng 2/3 chiều dài. Người ta dùng 1/5 diện tích để làm lối đi.",
           [("Chiều rộng và diện tích mảnh đất là bao nhiêu?", "Rộng 20 m; diện tích 600 m²."), ("Diện tích phần đất làm lối đi là bao nhiêu mét vuông?", "120 m².")]),
        (5, 1): ("Số thập phân, bốn phép tính số thập phân & diện tích tam giác, hình thang", [
            ("Số thập phân gồm 15 đơn vị, 4 phần mười và 8 phần trăm viết là:", ["15,48", "15,048", "15,408", "154,8"], 0, "Viết là 15,48."),
            ("Kết quả của phép tính 12,5 × 4 là:", ["50", "48", "52", "49,5"], 0, "12,5 × 4 = 50."),
            ("Diện tích hình tam giác có đáy 12 cm và chiều cao 7 cm là:", ["42 cm²", "84 cm²", "19 cm²", "38 cm²"], 0, "S = (12 × 7) : 2 = 42 cm²."),
            ("Tìm 25% của 160:", ["40", "25", "35", "45"], 0, "160 × 25 : 100 = 40."),
            ("Kết quả của phép chia 18,6 : 3 là:", ["6,2", "6,3", "5,2", "6,02"], 0, "18,6 : 3 = 6,2."),
            ("Diện tích hình thang có hai đáy 10 cm, 14 cm và chiều cao 6 cm là:", ["72 cm²", "144 cm²", "84 cm²", "60 cm²"], 0, "S = (10 + 14) × 6 : 2 = 72 cm²."),
        ], [("0,5 × 100 =", "50"), ("3,6 : 0,1 =", "36"), ("1 ha =", "10 000 m²"), ("50% của 80", "40")],
           [("1 héc-ta (ha) bằng _________ m².", "10000", "1"), ("Kết quả 4,5 + 5,5 là _________.", "10", "1"), ("20% của 150 là _________.", "30", "3"), ("Kết quả 7,2 : 0,9 là _________.", "8", "8")],
           [("chia 2 / đáy nhân chiều cao / bằng / Diện tích tam giác / .", "Diện tích tam giác bằng đáy nhân chiều cao chia 2."), ("10000 / 1 ha / mét vuông / bằng / .", "1 ha bằng 10000 mét vuông.")],
           "Một thửa ruộng hình thang có đáy lớn 40 m, đáy bé 24 m và chiều cao 25 m. Cứ 100 m² thu hoạch được 65 kg thóc.",
           [("Diện tích thửa ruộng hình thang là bao nhiêu m²?", "800 m²."), ("Cả thửa ruộng thu hoạch được bao nhiêu ki-lô-gam thóc?", "520 kg thóc.")]),
        (5, 2): ("Hình tròn, thể tích hình hộp chữ nhật, lập phương & toán chuyển động đều", [
            ("Chu vi hình tròn có bán kính r = 5 cm là (lấy π = 3,14):", ["31,4 cm", "15,7 cm", "78,5 cm", "62,8 cm"], 0, "C = 5 × 2 × 3,14 = 31,4 cm."),
            ("Thể tích hình lập phương có cạnh 4 cm là:", ["64 cm³", "16 cm³", "96 cm³", "48 cm³"], 0, "V = 4 × 4 × 4 = 64 cm³."),
            ("Một ô tô đi quãng đường 150 km trong 2 giờ 30 phút. Vận tốc của ô tô là:", ["60 km/giờ", "50 km/giờ", "75 km/giờ", "65 km/giờ"], 0, "2 giờ 30 phút = 2,5 giờ; v = 150 : 2,5 = 60 km/giờ."),
            ("Thể tích hình hộp chữ nhật dài 8 cm, rộng 5 cm, cao 4 cm là:", ["160 cm³", "120 cm³", "80 cm³", "170 cm³"], 0, "V = 8 × 5 × 4 = 160 cm³."),
            ("Diện tích hình tròn có bán kính r = 3 cm là:", ["28,26 cm²", "18,84 cm²", "9,42 cm²", "28,62 cm²"], 0, "S = 3 × 3 × 3,14 = 28,26 cm²."),
            ("2,5 giờ bằng bao nhiêu phút?", ["150 phút", "125 phút", "140 phút", "130 phút"], 0, "2,5 × 60 = 150 phút."),
        ], [("v = s : t", "Công thức tính vận tốc"), ("s = v × t", "Công thức tính quãng đường"), ("1 dm³ =", "1 lít"), ("1 m³ =", "1 000 dm³")],
           [("1 dm³ bằng _________ lít.", "1", "1"), ("1,5 giờ bằng _________ phút.", "90", "9"), ("Thể tích hình lập phương cạnh 5 cm là _________ cm³.", "125", "1"), ("Ô tô đi 45 km/h trong 2 giờ được _________ km.", "90", "9")],
           [("thời gian / Quãng đường / nhân / vận tốc / bằng / .", "Quãng đường bằng vận tốc nhân thời gian."), ("1 lít / 1 dm³ / bằng / .", "1 dm³ bằng 1 lít.")],
           "Lúc 7 giờ 30 phút, một xe máy đi từ A đến B cách nhau 108 km với vận tốc 36 km/giờ.",
           [("Xe máy đi từ A đến B hết bao nhiêu giờ?", "3 giờ."), ("Xe máy đến B lúc mấy giờ?", "10 giờ 30 phút.")]),
    }
    math_tips = {
        1: [("Phép cộng (+)", "Gộp hai nhóm số lại với nhau"), ("Phép trừ (−)", "Bớt đi một phần từ tổng ban đầu"), ("So sánh (> , < , =)", "Đọc từ trái sang phải"), ("Độ dài & Thời gian", "Xăng-ti-mét (cm), 1 tuần = 7 ngày")],
        2: [("Cộng trừ có nhớ", "Đặt tính thẳng hàng đơn vị và hàng chục"), ("Bảng nhân chia 2 & 5", "Thuộc lòng để tính nhẩm nhanh"), ("Đơn vị đo", "1 m = 100 cm; 1 ngày = 24 giờ"), ("Tìm thành phần chưa biết", "Kiểm tra lại bằng phép tính ngược")],
        3: [("Thứ tự thực hiện phép tính", "Nhân chia trước, cộng trừ sau; trong ngoặc trước"), ("Chu vi hình vuông", "P = cạnh × 4"), ("Diện tích hình chữ nhật", "S = chiều dài × chiều rộng"), ("Đơn vị khối lượng", "1 kg = 1 000 g")],
        4: [("Trung bình cộng", "Tổng các số chia cho số các số hạng"), ("Tìm hai số biết tổng – hiệu", "Số lớn = (Tổng + Hiệu) : 2"), ("Diện tích hình bình hành", "S = đáy × chiều cao (cùng đơn vị)"), ("Diện tích hình thoi", "S = (tích hai đường chéo) : 2")],
        5: [("Diện tích hình tam giác", "S = (đáy × chiều cao) : 2"), ("Diện tích hình thang", "S = (đáy lớn + đáy bé) × chiều cao : 2"), ("Hình tròn", "C = d × 3,14; S = r × r × 3,14"), ("Chuyển động đều", "v = s : t; s = v × t; t = s : v")],
    }
    out = {}
    for (g, term), (topic, mcqs, matches, fills, scrams, ptxt, pqs) in specs.items():
        tk = "I" if term == 1 else "II"
        uname = f"Đề Kiểm Tra Cuối Học Kỳ {tk} Toán Lớp {g} — {topic}"
        out[f"{MATH_PRI}|{g}|{uname}"] = {
            "tracing_pool": [{"word": w, "phonetic": "", "meaning_vi": m, "image_keyword": "math"} for w, m in math_tips[g]],
            "matching_pool": [{"q": q, "a": a} for q, a in matches],
            "mcq_pool": [{"question_stem": s, "options": o, "correct_option_index": c, "explanation_vi": e} for s, o, c, e in mcqs],
            "fill_pool": [{"sentence_with_blank": s, "correct_word": w, "first_letter_hint": h} for s, w, h in fills],
            "scramble_pool": [{"scrambled_text": sc, "correct_sentence": cs} for sc, cs in scrams],
            "reading_pool": [{"passage_title": f"Bài toán có lời văn (Toán {g} — HK{tk})", "passage_text": ptxt, "questions": [{"id": i + 1, "question": q, "answer": a} for i, (q, a) in enumerate(pqs)]}],
        }
    return out


def _build_vi_primary() -> dict:
    specs = {
        (1, 1): ("Đọc hiểu, vần cơ bản & chính tả", [
            ("Từ nào dưới đây viết ĐÚNG chính tả?", ["con mèo", "con mèu", "kon mèo", "con meo"], 0, "Viết đúng là 'con mèo'."),
            ("Trong câu 'Bé đi học', tiếng nào có âm đầu là 'h'?", ["học", "bé", "đi", "không có"], 0, "Tiếng 'học' có âm đầu h."),
            ("Điền c hay k vào chỗ chấm: '...on ...iến'?", ["con kiến", "kon ciến", "con ciến", "kon kiến"], 0, "k đứng trước i, e, ê; c đứng trước o, ô, ơ."),
            ("Từ nào chỉ con vật?", ["gà trống", "cái bàn", "quyển vở", "hoa hồng"], 0, "Gà trống là con vật."),
            ("Tiếng 'bàn' có thanh gì?", ["Thanh huyền", "Thanh sắc", "Thanh hỏi", "Thanh ngã"], 0, "Tiếng 'bàn' mang dấu huyền."),
            ("Từ nào chỉ đồ dùng học tập?", ["bút chì", "quả cam", "con cá", "đám mây"], 0, "Bút chì là đồ dùng học tập."),
        ], [("gà trống", "gáy sáng"), ("mèo con", "bắt chuột"), ("bút chì", "dùng để viết"), ("hoa cúc", "màu vàng tươi")],
           [("Điền c hoặc k: Con _________ cá vàng.", "cá", "c"), ("Điền ng hoặc ngh: Em bé _________ nhạc.", "nghe", "n"), ("Điền g hoặc gh: Cái _________ gỗ.", "ghế", "g"), ("Con mèo thích bắt _________.", "chuột", "c")],
           [("học / đi / Bé / vui vẻ / .", "Bé đi học vui vẻ."), ("hoa / Vườn / nở / nhà em / đẹp / .", "Vườn hoa nhà em nở đẹp.")],
           "Sáng sớm, ông mặt trời thức dậy tỏa nắng vàng ấm áp. Đàn chim sẻ ríu rít trên cành cây trước sân trường.",
           [("Vào sáng sớm, ông mặt trời tỏa nắng màu gì?", "Nắng vàng ấm áp."), ("Đàn chim sẻ làm gì trên cành cây?", "Ríu rít hót trên cành cây.")]),
        (1, 2): ("Đọc hiểu đoạn văn ngắn, luật chính tả g/gh, ng/ngh & đặt câu", [
            ("Điền g hay gh vào chỗ chấm: 'cái ...ế gỗ'?", ["ghế", "gế", "gếh", "ghê"], 0, "gh đứng trước e, ê, i."),
            ("Từ nào chỉ hoạt động của học sinh?", ["đọc sách", "bảng đen", "phấn trắng", "ghế đá"], 0, "'Đọc sách' là từ chỉ hoạt động."),
            ("Câu nào dưới đây có dấu chấm than (!) ở cuối?", ["Ôi, bông hoa đẹp quá!", "Em đi học lúc 7 giờ.", "Bạn tên là gì?", "Hôm nay trời mát."], 0, "Câu bộc lộ cảm xúc dùng dấu chấm than."),
            ("Trong câu 'Mẹ mua cho em chiếc cặp mới', từ chỉ đặc điểm là:", ["mới", "mẹ", "mua", "cặp"], 0, "'Mới' là từ chỉ đặc điểm."),
            ("Từ nào viết ĐÚNG chính tả?", ["nghiêng ngả", "ngiêng ngả", "nghiêng ngã", "ngiêng ngã"], 0, "ngh đứng trước i, e, ê."),
            ("Bác nông dân làm công việc gì?", ["Cày cấy, trồng lúa", "Khám chữa bệnh", "Lái máy bay", "Dạy học"], 0, "Bác nông dân làm nghề nông."),
        ], [("bác sĩ", "khám chữa bệnh"), ("cô giáo", "dạy học sinh"), ("chú công an", "giữ gìn trật tự"), ("bác nông dân", "trồng lúa")],
           [("Điền ng hoặc ngh: Củ _________ vàng.", "nghệ", "n"), ("Điền c hoặc k: Cái _________ kéo.", "kéo", "k"), ("Điền tr hoặc ch: Bầu _________ xanh.", "trời", "t"), ("Em luôn _________ lời ông bà, cha mẹ.", "vâng", "v")],
           [("yêu / Em / gia đình / rất / của mình / .", "Em rất yêu gia đình của mình."), ("học / chăm chỉ / Lan / rất / .", "Lan học rất chăm chỉ.")],
           "Chủ nhật, Nam cùng bố ra vườn tưới rau và nhổ cỏ. Những luống rau cải xanh mơn mởn dưới ánh nắng mai.",
           [("Chủ nhật, Nam cùng bố làm việc gì?", "Ra vườn tưới rau và nhổ cỏ."), ("Những luống rau cải trông như thế nào?", "Xanh mơn mởn dưới ánh nắng mai.")]),
        (2, 1): ("Từ chỉ sự vật, hoạt động, đặc điểm & câu giới thiệu (Ai là gì?)", [
            ("Câu nào thuộc mẫu câu 'Ai là gì?'?", ["Em là học sinh lớp 2.", "Em đang viết bài.", "Bông hoa rất thơm.", "Trời hôm nay nắng to."], 0, "Mẫu 'Ai là gì?' có từ 'là' để giới thiệu."),
            ("Nhóm từ nào chỉ gồm các từ chỉ hoạt động?", ["chạy, nhảy, đọc, viết", "bàn, ghế, thước, bút", "xanh, đỏ, cao, thấp", "mẹ, bố, ông, bà"], 0, "Chạy, nhảy, đọc, viết đều là hoạt động."),
            ("Từ nào viết ĐÚNG chính tả?", ["xinh xắn", "sinh sắn", "xinh sắn", "sinh xắn"], 0, "Viết đúng là 'xinh xắn'."),
            ("Dấu câu nào dùng để kết thúc câu hỏi?", ["Dấu chấm hỏi (?)", "Dấu chấm (.)", "Dấu phẩy (,)", "Dấu hai chấm (:)"], 0, "Cuối câu hỏi dùng dấu chấm hỏi."),
            ("Từ trái nghĩa với 'chăm chỉ' là:", ["lười biếng", "siêng năng", "cần cù", "nhanh nhẹn"], 0, "Chăm chỉ trái nghĩa với lười biếng."),
            ("Câu 'Đàn chim én đang bay lượn trên bầu trời' thuộc mẫu câu nào?", ["Ai làm gì?", "Ai là gì?", "Ai thế nào?", "Câu cảm"], 0, "Có cụm từ chỉ hoạt động 'đang bay lượn'."),
        ], [("Ai là gì?", "Mẹ em là bác sĩ."), ("Ai làm gì?", "Các bạn đang đá bóng."), ("Ai thế nào?", "Mái tóc bà bạc trắng."), ("Từ chỉ đặc điểm", "xanh biếc, ngọt ngào")],
           [("Điền s hoặc x: Ngôi _________ sáng trên bầu trời.", "sao", "s"), ("Điền r, d hay gi: Tiếng trống trường _________ vang.", "gióng", "g"), ("Từ trái nghĩa với 'cao' là _________.", "thấp", "t"), ("Cuối câu kể ta dùng dấu _________.", "chấm", "c")],
           [("là / lớp 2A / học sinh / Minh / .", "Minh là học sinh lớp 2A."), ("nở rộ / Hoa phượng / mùa hè / vào / .", "Hoa phượng nở rộ vào mùa hè.")],
           "Sân trường em có một cây bàng cổ thụ. Mùa hè, tán lá bàng xòe rộng như chiếc ô khổng lồ che mát cho chúng em vui chơi.",
           [("Tán lá bàng mùa hè được so sánh với hình ảnh nào?", "Chiếc ô khổng lồ."), ("Cây bàng mang lại lợi ích gì cho học sinh?", "Che mát cho học sinh vui chơi.")]),
        (2, 2): ("Mở rộng vốn từ Thiên nhiên, dấu phẩy, câu nêu đặc điểm & cảm xúc", [
            ("Câu nào dưới đây là câu nêu đặc điểm ('Ai thế nào?')?", ["Cánh đồng lúa chín vàng óng.", "Bác nông dân đang gặt lúa.", "Đây là quê hương em.", "Bạn có thích đọc sách không?"], 0, "'Chín vàng óng' nêu đặc điểm."),
            ("Từ nào cùng nghĩa với 'dũng cảm'?", ["gan dạ", "nhút nhát", "hiền lành", "chậm chạp"], 0, "Dũng cảm đồng nghĩa với gan dạ."),
            ("Trong câu 'Trên cành cây, chim sâu, chim sẻ và chào mào hót líu lo', dấu phẩy dùng để:", ["Ngăn cách các bộ phận cùng chức vụ", "Kết thúc câu", "Báo hiệu lời nói trực tiếp", "Đặt câu hỏi"], 0, "Dấu phẩy ngăn cách các sự vật liệt kê."),
            ("Mùa nào trong năm có hoa đào, hoa mai nở rộ?", ["Mùa xuân", "Mùa hạ", "Mùa thu", "Mùa đông"], 0, "Hoa đào, hoa mai nở vào mùa xuân."),
            ("Từ nào viết ĐÚNG chính tả?", ["trung thực", "chung thực", "trung thựt", "chung thựt"], 0, "Viết đúng là 'trung thực'."),
            ("Câu 'Hôm nay trời đẹp quá!' dùng để làm gì?", ["Bộc lộ cảm xúc", "Hỏi thông tin", "Kể lại sự việc", "Nhờ vả"], 0, "Câu cảm bộc lộ cảm xúc ngạc nhiên, vui thích."),
        ], [("Mùa xuân", "ấm áp, trăm hoa đua nở"), ("Mùa hạ", "nắng chói chang, tiếng ve kêu"), ("Mùa thu", "mát mẻ, tựu trường"), ("Mùa đông", "gió bấc, giá lạnh")],
           [("Điền l hoặc n: Cánh đồng _________ chín vàng.", "lúa", "l"), ("Điền tr hoặc ch: Vầng _________ tròn vành vạnh.", "trăng", "t"), ("Từ trái nghĩa với 'yếu ớt' là _________.", "khỏe mạnh", "k"), ("Bác Hồ là vị lãnh tụ kính _________ của dân tộc.", "yêu", "y")],
           [("mát mẻ / Mùa thu / trong xanh / trời / và / .", "Mùa thu trời trong xanh và mát mẻ."), ("rất / Em / đọc truyện / thích / cổ tích / .", "Em rất thích đọc truyện cổ tích.")],
           "Quê nội em nằm bên dòng sông êm đềm. Mỗi buổi chiều hè, lũ trẻ trong làng thường ra bãi cỏ ven sông thả diều.",
           [("Quê nội bạn nhỏ nằm ở đâu?", "Bên dòng sông êm đềm."), ("Buổi chiều hè, lũ trẻ trong làng thường làm gì?", "Ra bãi cỏ ven sông thả diều.")]),
        (3, 1): ("Biện pháp so sánh, dấu hai chấm, câu khiến & đọc hiểu", [
            ("Câu nào có sử dụng biện pháp so sánh?", ["Trăng tròn như chiếc đĩa bạc.", "Hôm nay lớp em học Toán.", "Mẹ đi chợ mua rau.", "Con mèo nằm ngủ trên ghế."], 0, "So sánh trăng tròn với chiếc đĩa bạc qua từ 'như'."),
            ("Từ chỉ đặc điểm trong câu 'Dòng suối trong vắt chảy róc rách qua khe đá' là:", ["trong vắt", "dòng suối", "chảy", "khe đá"], 0, "'Trong vắt' chỉ đặc điểm của nước suối."),
            ("Câu nào dưới đây là câu khiến (câu cầu khiến)?", ["Các em hãy giữ gìn vệ sinh lớp học nhé!", "Lớp học rất sạch sẽ.", "Ai trực nhật hôm nay?", "Ôi, lớp mình đẹp quá!"], 0, "Có từ 'hãy... nhé!' để đề nghị."),
            ("Dấu ngoặc kép trong đoạn văn thường dùng để làm gì?", ["Đánh dấu lời nói trực tiếp của nhân vật", "Kết thúc câu kể", "Ngăn cách trạng ngữ", "Thay dấu hỏi"], 0, "Dấu ngoặc kép trích dẫn lời nói trực tiếp."),
            ("Từ nào viết ĐÚNG chính tả?", ["rực rỡ", "dực dỡ", "rực dỡ", "giực rỡ"], 0, "Viết đúng là 'rực rỡ'."),
            ("Bộ phận trả lời cho câu hỏi 'Ở đâu?' trong câu 'Trên sân trường, các bạn đang nhảy dây' là:", ["Trên sân trường", "các bạn", "đang nhảy dây", "nhảy dây"], 0, "'Trên sân trường' chỉ địa điểm."),
        ], [("So sánh", "Mặt trời đỏ rực như hòn lửa."), ("Câu khiến", "Bạn cho mình mượn cây bút nhé!"), ("Câu cảm", "Cảnh biển buổi sáng đẹp tuyệt vời!"), ("Câu hỏi", "Cậu đã làm xong bài tập chưa?")],
           [("Từ so sánh phổ biến nhất là từ _________.", "như", "n"), ("Điền s hoặc x: Dòng _________ quê hương.", "sông", "s"), ("Bộ phận chỉ thời gian trả lời câu hỏi _________.", "khi nào", "k"), ("Từ đồng nghĩa với 'siêng năng' là _________.", "chăm chỉ", "c")],
           [("như / Trăng rằm / chiếc gương / sáng / tròn / .", "Trăng rằm tròn sáng như chiếc gương."), ("giữ gìn / Hãy / xanh sạch đẹp / môi trường / .", "Hãy giữ gìn môi trường xanh sạch đẹp.")],
           "Sáng mùa thu, sương sớm còn đọng long lanh trên những ngọn cỏ như hàng nghìn viên ngọc nhỏ. Gió thu thổi nhè nhẹ làm lá vàng khẽ rơi.",
           [("Giọt sương sớm được so sánh với hình ảnh nào?", "Hàng nghìn viên ngọc nhỏ."), ("Gió thu thổi làm cảnh vật thay đổi ra sao?", "Làm lá vàng khẽ rơi.")]),
        (3, 2): ("Biện pháp nhân hóa, dấu gạch ngang, mở rộng vốn từ Quê hương", [
            ("Câu nào sử dụng biện pháp nhân hóa?", ["Chị gió khẽ hát ru những tán lá ngủ say.", "Gió thổi mạnh ngoài sân.", "Lá cây có màu xanh.", "Hôm nay trời có nắng."], 0, "Gọi gió là 'chị' và tả gió 'hát ru' như người."),
            ("Trong câu 'Vì chăm chỉ luyện tập, Minh đã giành giải Nhất', cụm từ 'Vì chăm chỉ luyện tập' trả lời câu hỏi nào?", ["Vì sao?", "Ở đâu?", "Khi nào?", "Bằng gì?"], 0, "Chỉ nguyên nhân -> trả lời 'Vì sao?'."),
            ("Từ nào đồng nghĩa với 'quê hương'?", ["quê cha đất tổ", "thành phố", "trường học", "bạn bè"], 0, "Quê cha đất tổ đồng nghĩa với quê hương."),
            ("Dấu gạch ngang đầu dòng trong đoạn đối thoại dùng để:", ["Đánh dấu lời nói trực tiếp của nhân vật", "Nối hai từ", "Thay dấu chấm", "Tạo câu cảm"], 0, "Gạch ngang đầu dòng báo lời thoại."),
            ("Thành ngữ nào nói về tinh thần đoàn kết?", ["Một cây làm chẳng nên non", "Nước đến chân mới nhảy", "Có công mài sắt có ngày nên kim", "Đi một ngày đàng học một sàng khôn"], 0, "'Một cây làm chẳng nên non, ba cây chụm lại nên hòn núi cao' nói về đoàn kết."),
            ("Từ nào viết ĐÚNG chính tả?", ["chăm chút", "trăm chút", "chăm trút", "trăm trút"], 0, "Viết đúng là 'chăm chút'."),
        ], [("Nhân hóa", "Ông mặt trời mỉm cười tỏa nắng."), ("Trả lời 'Khi nào?'", "Sáng sớm tinh mơ"), ("Trả lời 'Ở đâu?'", "Ngoài cánh đồng lúa"), ("Trả lời 'Vì sao?'", "Nhờ trời mưa thuận gió hòa")],
           [("Gọi con vật, đồ vật bằng từ gọi người là biện pháp _________.", "nhân hóa", "n"), ("Điền tr hoặc ch: Bầu trời _________ xanh.", "trong", "t"), ("Thành ngữ: Có công mài sắt, có ngày nên _________.", "kim", "k"), ("Từ trái nghĩa với 'đoàn kết' là _________.", "chia rẽ", "c")],
           [("hát vang / Chú chim / trên cành / chào bình minh / .", "Chú chim hát vang trên cành chào bình minh."), ("yêu quý / Em / quê hương / vô cùng / mình / .", "Em vô cùng yêu quý quê hương mình.")],
           "Bác bàng già đứng lặng lẽ ở góc sân trường suốt bao mùa mưa nắng. Mỗi khi tiếng trống tan trường vang lên, bác lại vui vẻ vẫy những chiếc lá xanh chào tạm biệt lũ học trò.",
           [("Cây bàng được nhân hóa bằng những từ ngữ nào?", "Bác bàng già, đứng lặng lẽ, vui vẻ vẫy tay chào."), ("Tình cảm của cây bàng với học trò ra sao?", "Rất gắn bó và yêu quý học trò.")]),
        (4, 1): ("Danh từ, Động từ, Tính từ & Nhân hóa", [
            ("Nhóm từ nào sau đây chỉ gồm các DANH TỪ?", ["bàn ghế, dòng sông, học sinh, niềm vui", "chạy, nhảy, cười, nói", "xanh biếc, cao lớn, dịu dàng", "đẹp đẽ, rực rỡ, êm ái"], 0, "Danh từ chỉ sự vật, hiện tượng, khái niệm."),
            ("Nhóm từ nào sau đây chỉ gồm các ĐỘNG TỪ?", ["suy nghĩ, lắng nghe, chạy, viết", "mặt trời, đám mây, cơn mưa", "mềm mại, thơm ngát, vàng ươm", "nhân hậu, trung thực, dũng cảm"], 0, "Động từ chỉ hoạt động, trạng thái."),
            ("Nhóm từ nào sau đây chỉ gồm các TÍNH TỪ?", ["trong trẻo, hùng vĩ, dịu dàng, ấm áp", "quyển sách, cây bút, thước kẻ", "bơi lội, leo núi, ca hát", "người mẹ, cô giáo, bác sĩ"], 0, "Tính từ miêu tả đặc điểm, tính chất."),
            ("Trong câu 'Tiếng suối chảy róc rách suốt đêm ngày', từ 'chảy' thuộc từ loại nào?", ["Động từ", "Danh từ", "Tính từ", "Đại từ"], 0, "'Chảy' chỉ hoạt động của dòng suối."),
            ("Dấu gạch ngang đặt giữa câu dùng để làm gì?", ["Đánh dấu phần chú thích, giải thích", "Kết thúc đoạn văn", "Đặt câu hỏi", "Thay dấu chấm than"], 0, "Dấu gạch ngang giữa câu đánh dấu phần chú thích."),
            ("Thành ngữ nào khuyên ta phải kiên trì, bền bỉ?", ["Có công mài sắt, có ngày nên kim", "Lá lành đùm lá rách", "Uống nước nhớ nguồn", "Ăn quả nhớ kẻ trồng cây"], 0, "Nói về sự kiên trì rèn luyện."),
        ], [("Danh từ", "cây tre, bầu trời, hòa bình"), ("Động từ", "nghiên cứu, chạy bộ, mỉm cười"), ("Tính từ", "mênh mông, kiên cường, dịu ngọt"), ("Thành ngữ biết ơn", "Uống nước nhớ nguồn")],
           [("Từ chỉ sự vật (người, vật, hiện tượng) gọi là _________.", "danh từ", "d"), ("Từ chỉ hoạt động, trạng thái của sự vật gọi là _________.", "động từ", "đ"), ("Từ miêu tả đặc điểm, tính chất gọi là _________.", "tính từ", "t"), ("Tục ngữ: Ăn quả nhớ kẻ _________ cây.", "trồng", "t")],
           [("rất / Mảnh đất / trù phú / quê em / tươi đẹp / và / .", "Mảnh đất quê em rất trù phú và tươi đẹp."), ("đang / Các bạn / hăng say / học nhóm / .", "Các bạn đang hăng say học nhóm.")],
           "Tre Việt Nam có dáng vóc thanh cao, giản dị và chí khí như người. Từ nghìn đời nay, lũy tre xanh đã che chở cho xóm làng bình yên và gắn bó thân thiết với người nông dân.",
           [("Tác giả tìm thấy những phẩm chất nào của cây tre?", "Thanh cao, giản dị và có chí khí như người."), ("Tìm 2 tính từ có trong đoạn văn trên.", "Thanh cao, giản dị, bình yên, thân thiết.")]),
        (4, 2): ("Chủ ngữ – Vị ngữ, Trạng ngữ & Câu chủ đề đoạn văn", [
            ("Xác định CHỦ NGỮ trong câu: 'Những cánh diều sặc sỡ bay cao trên bầu trời.'", ["Những cánh diều sặc sỡ", "bay cao", "trên bầu trời", "sặc sỡ bay cao"], 0, "Chủ ngữ trả lời câu hỏi 'Cái gì bay cao?'."),
            ("Xác định TRẠNG NGỮ trong câu: 'Vào mùa xuân, trăm hoa đua nhau khoe sắc.'", ["Vào mùa xuân", "trăm hoa", "đua nhau khoe sắc", "khoe sắc"], 0, "'Vào mùa xuân' là trạng ngữ chỉ thời gian."),
            ("Trạng ngữ trong câu 'Nhờ chăm chỉ học tập, Lan đạt danh hiệu học sinh giỏi' là trạng ngữ chỉ gì?", ["Chỉ nguyên nhân", "Chỉ thời gian", "Chỉ nơi chốn", "Chỉ phương tiện"], 0, "Có từ 'Nhờ...' chỉ nguyên nhân."),
            ("Dấu ngoặc đơn trong văn bản thường dùng để làm gì?", ["Đánh dấu phần chú thích bổ sung", "Ngăn cách chủ ngữ và vị ngữ", "Kết thúc câu cảm", "Trích dẫn thơ"], 0, "Ngoặc đơn dùng cho phần chú thích."),
            ("Vị ngữ trong câu 'Dòng sông Hồng cuồn cuộn phù sa' là:", ["cuồn cuộn phù sa", "Dòng sông Hồng", "Dòng sông", "phù sa"], 0, "Vị ngữ nêu đặc điểm/trạng thái của chủ ngữ."),
            ("Tục ngữ nào ca ngợi tình thương yêu, đùm bọc lẫn nhau?", ["Lá lành đùm lá rách", "Đi một ngày đàng học một sàng khôn", "Tốt gỗ hơn tốt nước sơn", "Chớ thấy sóng cả mà ngã tay chèo"], 0, "Nói về tinh thần tương thân tương ái."),
        ], [("Trạng ngữ chỉ thời gian", "Mỗi buổi sáng sớm,"), ("Trạng ngữ chỉ nơi chốn", "Dưới gốc đa đầu làng,"), ("Trạng ngữ chỉ nguyên nhân", "Vì trời mưa to,"), ("Trạng ngữ chỉ mục đích", "Để bảo vệ môi trường,")],
           [("Thành phần chính nêu sự vật được nói đến trong câu là _________.", "chủ ngữ", "c"), ("Thành phần phụ bổ sung thời gian, nơi chốn cho câu là _________.", "trạng ngữ", "t"), ("Tục ngữ: Lá lành đùm lá _________.", "rách", "r"), ("Tục ngữ: Tốt gỗ hơn tốt nước _________.", "sơn", "s")],
           [("mặt biển / Khi bình minh lên, / rực hồng / ánh nắng / .", "Khi bình minh lên, mặt biển rực hồng ánh nắng."), ("đã / Lớp 4A / hoàn thành / xuất sắc / nhiệm vụ / .", "Lớp 4A đã hoàn thành xuất sắc nhiệm vụ.")],
           "Mỗi buổi sáng, khi sương còn bảng lảng trên ngọn đồi, tiếng chim hót lại đánh thức cả bản làng vùng cao. Các em nhỏ ríu rít gọi nhau men theo con đường đất đỏ đến trường.",
           [("Tìm trạng ngữ chỉ thời gian ở câu thứ nhất.", "Mỗi buổi sáng, khi sương còn bảng lảng trên ngọn đồi."), ("Đoạn văn miêu tả khung cảnh ở đâu?", "Ở một bản làng vùng cao vào buổi sáng.")]),
        (5, 1): ("Từ đồng nghĩa, Từ đa nghĩa, Đại từ & Kết từ", [
            ("Cặp từ nào sau đây là TỪ ĐỒNG NGHĨA?", ["bao la – mênh mông", "nóng – lạnh", "nhanh – chậm", "cao – thấp"], 0, "Bao la và mênh mông cùng chỉ không gian rộng lớn."),
            ("Trong câu 'Đôi mắt bé sáng long lanh' và 'Quả na đã mở mắt', từ 'mắt' là:", ["Từ đa nghĩa", "Từ trái nghĩa", "Đại từ", "Kết từ"], 0, "'Mắt' (bộ phận cơ thể) là nghĩa gốc; 'mắt na' là nghĩa chuyển."),
            ("Từ nào sau đây là ĐẠI TỪ xưng hô?", ["chúng tôi", "học sinh", "chăm chỉ", "tuy nhiên"], 0, "'Chúng tôi' là đại từ xưng hô."),
            ("Từ 'vì... nên...' trong câu 'Vì trời mưa to nên đường rất trơn' là:", ["Cặp kết từ biểu thị quan hệ nguyên nhân – kết quả", "Cặp từ trái nghĩa", "Cặp đại từ", "Cặp tính từ"], 0, "Biểu thị nguyên nhân – kết quả."),
            ("Từ đồng nghĩa với 'bảo vệ' là:", ["gìn giữ", "phá hủy", "tấn công", "bỏ mặc"], 0, "Gìn giữ đồng nghĩa với bảo vệ."),
            ("Dấu gạch nối dùng để làm gì?", ["Nối các tiếng trong từ mượn gồm nhiều tiếng (VD: ra-đi-ô)", "Đánh dấu lời thoại", "Kết thúc câu kể", "Tách trạng ngữ"], 0, "Dấu gạch nối ngắn hơn gạch ngang, dùng trong từ phiên âm."),
        ], [("Từ đồng nghĩa", "hòa bình – thái bình"), ("Từ đa nghĩa", "chân người – chân bàn"), ("Đại từ", "tôi, cậu, họ, ấy, thế"), ("Kết từ", "và, nhưng, tuy, vì, nên")],
           [("Từ có một nghĩa gốc và một hay nhiều nghĩa chuyển gọi là từ _________.", "đa nghĩa", "đ"), ("Từ 'chân núi' mang nghĩa _________ của từ 'chân'.", "chuyển", "c"), ("Từ dùng để xưng hô hoặc thay thế danh từ gọi là _________.", "đại từ", "đ"), ("Cặp kết từ 'Tuy... nhưng...' biểu thị quan hệ _________.", "tương phản", "t")],
           [("nên / Vì / chăm chỉ / Lan / đạt kết quả cao / .", "Vì chăm chỉ nên Lan đạt kết quả cao."), ("là / Biển đảo / thiêng liêng / Tổ quốc / một phần / của / .", "Biển đảo là một phần thiêng liêng của Tổ quốc.")],
           "Rừng ngập mặn ven biển như bức tường xanh vững chắc chắn sóng, bảo vệ đê điều và xóm làng trước những cơn bão lớn. Ngoài ra, đây còn là ngôi nhà chung của vô số loài tôm, cá và chim di cư.",
           [("Rừng ngập mặn có hai vai trò quan trọng nào được nêu trong bài?", "Chắn sóng bảo vệ đê điều/xóm làng và là nơi sinh sống của nhiều loài sinh vật."), ("Tìm kết từ nối hai câu trong đoạn văn trên.", "Ngoài ra.")]),
        (5, 2): ("Câu đơn – Câu ghép, Liên kết câu & Biện pháp điệp từ, điệp ngữ", [
            ("Câu nào dưới đây là CÂU GHÉP?", ["Trời vừa hửng nắng, đàn bướm đã bay rập rờn ngoài vườn.", "Đàn bướm bay rập rờn ngoài vườn hoa.", "Những bông hoa hồng nở rực rỡ.", "Buổi sáng mùa xuân thật ấm áp."], 0, "Có 2 cụm C–V không bao chứa nhau: (Trời/vừa hửng nắng) và (đàn bướm/đã bay...)."),
            ("Hai vế trong câu ghép 'Tuy nhà xa nhưng bạn Hùng luôn đi học đúng giờ' nối với nhau bằng:", ["Cặp kết từ 'Tuy... nhưng...'", "Dấu hai chấm", "Dấu chấm hỏi", "Biện pháp so sánh"], 0, "Cặp kết từ tương phản Tuy... nhưng..."),
            ("Biện pháp tu từ lặp lại từ ngữ để nhấn mạnh ý, tạo nhịp điệu gọi là:", ["Điệp từ, điệp ngữ", "So sánh", "Nhân hóa", "Ẩn dụ"], 0, "Lặp từ/cụm từ có chủ đích là điệp từ, điệp ngữ."),
            ("Cách liên kết hai câu bằng việc thay thế từ ngữ ở câu sau cho từ ngữ ở câu trước gọi là:", ["Liên kết bằng cách thay thế từ ngữ", "Liên kết bằng dấu ngoặc", "Lặp câu", "Đảo ngữ"], 0, "Dùng đại từ hoặc từ đồng nghĩa để thay thế."),
            ("Câu ghép 'Hễ trời nắng gắt thì mặt đường lại bốc hơi nóng' biểu thị quan hệ:", ["Điều kiện – kết quả", "Tương phản", "Tăng tiến", "Lựa chọn"], 0, "Cặp kết từ 'Hễ... thì...' chỉ điều kiện – kết quả."),
            ("Trong câu 'Không những Nam học giỏi Toán mà bạn ấy còn vẽ rất đẹp', cặp kết từ biểu thị quan hệ:", ["Tăng tiến", "Nguyên nhân – kết quả", "Tương phản", "Giả thiết"], 0, "'Không những... mà còn...' chỉ quan hệ tăng tiến."),
        ], [("Nguyên nhân – kết quả", "Vì... nên... / Do... nên..."), ("Điều kiện – kết quả", "Nếu... thì... / Hễ... thì..."), ("Tương phản", "Tuy... nhưng... / Mặc dù... nhưng..."), ("Tăng tiến", "Không những... mà còn...")],
           [("Câu do nhiều vế câu ghép lại, mỗi vế có đủ chủ ngữ – vị ngữ gọi là _________.", "câu ghép", "c"), ("Cặp kết từ 'Nếu... thì...' biểu thị quan hệ _________ – kết quả.", "điều kiện", "đ"), ("Lặp lại một từ ngữ nhiều lần để nhấn mạnh cảm xúc là phép _________.", "điệp ngữ", "đ"), ("Cặp kết từ 'Chẳng những... mà còn...' biểu thị quan hệ _________.", "tăng tiến", "t")],
           [("thì / Nếu / biết tiết kiệm / chúng ta / nguồn nước / sẽ sạch hơn / .", "Nếu chúng ta biết tiết kiệm thì nguồn nước sẽ sạch hơn."), ("nhưng / Tuy / trời lạnh / vẫn / các bạn / đi học sớm / .", "Tuy trời lạnh nhưng các bạn vẫn đi học sớm.")],
           "Tre giữ làng, giữ nước, giữ mái nhà tranh, giữ đồng lúa chín. Tre hi sinh để bảo vệ con người. Tre, anh hùng lao động! Tre, anh hùng chiến đấu!",
           [("Đoạn văn sử dụng nổi bật biện pháp tu từ nào?", "Biện pháp điệp từ ('Tre', 'giữ') và nhân hóa."), ("Biện pháp ấy giúp nhấn mạnh điều gì về cây tre Việt Nam?", "Nhấn mạnh vai trò to lớn và phẩm chất anh hùng, gắn bó của cây tre với dân tộc.")]),
    }
    vi_tips = {
        1: [("Quy tắc c / k", "k đứng trước e, ê, i; c đứng trước các âm còn lại"), ("Quy tắc g / gh", "gh đứng trước e, ê, i; g đứng trước a, o, ô, ơ, u, ư"), ("Quy tắc ng / ngh", "ngh đứng trước e, ê, i"), ("Viết câu đúng", "Đầu câu viết hoa, cuối câu có dấu chấm")],
        2: [("Mẫu câu Ai là gì?", "Dùng để giới thiệu sự vật, con người"), ("Mẫu câu Ai làm gì?", "Nêu hoạt động của người hoặc vật"), ("Mẫu câu Ai thế nào?", "Nêu đặc điểm, tính chất của sự vật"), ("Dấu chấm hỏi (?)", "Đặt ở cuối câu dùng để hỏi")],
        3: [("Biện pháp so sánh", "Đối chiếu sự vật có nét tương đồng (như, tựa, là)"), ("Biện pháp nhân hóa", "Gọi, tả vật bằng từ ngữ vốn dành cho người"), ("Câu khiến", "Dùng để nêu yêu cầu, đề nghị (hãy, đừng, chớ, nhé)"), ("Dấu ngoặc kép", "Đánh dấu lời nói trực tiếp của nhân vật")],
        4: [("Danh từ – Động từ – Tính từ", "Chỉ sự vật – hoạt động – đặc điểm"), ("Chủ ngữ & Vị ngữ", "Hai thành phần chính của câu đơn"), ("Trạng ngữ", "Thành phần phụ chỉ thời gian, nơi chốn, nguyên nhân"), ("Dấu gạch ngang", "Đặt đầu dòng lời thoại hoặc giữa câu chú thích")],
        5: [("Từ đồng nghĩa & đa nghĩa", "Phân biệt nghĩa gốc và nghĩa chuyển"), ("Đại từ & Kết từ", "Thay thế danh từ và liên kết các vế câu"), ("Câu ghép", "Gồm hai hay nhiều vế câu có đủ Chủ ngữ – Vị ngữ"), ("Biện pháp điệp ngữ", "Lặp lại từ ngữ để nhấn mạnh cảm xúc, ý nghĩa")],
    }
    out = {}
    for (g, term), (topic, mcqs, matches, fills, scrams, ptxt, pqs) in specs.items():
        tk = "I" if term == 1 else "II"
        uname = f"Đề Kiểm Tra Cuối Học Kỳ {tk} Tiếng Việt Lớp {g} — {topic}"
        out[f"{VI_PRI}|{g}|{uname}"] = {
            "tracing_pool": [{"word": w, "phonetic": "", "meaning_vi": m, "image_keyword": "book"} for w, m in vi_tips[g]],
            "matching_pool": [{"q": q, "a": a} for q, a in matches],
            "mcq_pool": [{"question_stem": s, "options": o, "correct_option_index": c, "explanation_vi": e} for s, o, c, e in mcqs],
            "fill_pool": [{"sentence_with_blank": s, "correct_word": w, "first_letter_hint": h} for s, w, h in fills],
            "scramble_pool": [{"scrambled_text": sc, "correct_sentence": cs} for sc, cs in scrams],
            "reading_pool": [{"passage_title": f"Đọc hiểu văn bản (Tiếng Việt {g} — HK{tk})", "passage_text": ptxt, "questions": [{"id": i + 1, "question": q, "answer": a} for i, (q, a) in enumerate(pqs)]}],
        }
    return out


def _build_en_and_secondary() -> dict:
    out = {}
    en_specs = {
        (3, 1): ("Greetings, Body, Hobbies, School & Colours", [
            ("How old ___ you? — I am eight years old.", ["are", "is", "am", "do"], 0, "'You' đi với 'are'."),
            ("What is your hobby? — I like ___.", ["singing", "pen", "ruler", "desk"], 0, "Sau 'like' dùng V-ing: singing."),
            ("Touch your ___! It is on your face.", ["nose", "school", "book", "chair"], 0, "Nose (mũi) ở trên khuôn mặt."),
            ("Is this your school bag? — Yes, ___.", ["it is", "it isn't", "I am", "they are"], 0, "Trả lời khẳng định: Yes, it is."),
            ("What colour is the ruler? — It is ___.", ["yellow", "nine", "pencil", "teacher"], 0, "Yellow là màu sắc."),
            ("I have a pen ___ a notebook.", ["and", "is", "are", "am"], 0, "Dùng 'and' để nối hai danh từ."),
        ], [("Hello, I am Mai.", "Hi Mai, I am Nam."), ("How old are you?", "I am eight years old."), ("What is your hobby?", "I like drawing."), ("What colour is it?", "It is blue.")],
           [("Good _________, Miss Hoa!", "morning", "m"), ("Open your _________, please.", "book", "b"), ("I like playing _________.", "football", "f"), ("This is my _________.", "friend", "f")],
           [("is / My / name / Linh / .", "My name is Linh."), ("like / I / swimming / .", "I like swimming.")],
           "Hello! My name is Minh. I am eight years old. I have a blue school bag and two red pens. At break time, I like playing football with my friends.",
           [("How old is Minh?", "He is eight years old."), ("What does Minh like doing at break time?", "He likes playing football with his friends.")]),
        (3, 2): ("Family, Jobs, Rooms, Toys & Animals", [
            ("What is your mother's job? — She is a ___.", ["teacher", "kitchen", "table", "tiger"], 0, "Teacher là nghề nghiệp."),
            ("Where is the lamp? — It is ___ the table.", ["on", "am", "are", "has"], 0, "On the table = ở trên bàn."),
            ("How many ___ do you have? — I have two cats.", ["pets", "pet", "book", "room"], 0, "Sau How many dùng danh từ số nhiều."),
            ("What is she doing? — She is ___ a book.", ["reading", "read", "reads", "to read"], 0, "Hiện tại tiếp diễn: is + V-ing."),
            ("I can see two ___ at the zoo.", ["elephants", "kitchens", "pencils", "chairs"], 0, "Elephants là động vật ở sở thú."),
            ("There ___ a living room and two bedrooms in my house.", ["is", "are", "am", "be"], 0, "Theo danh từ gần nhất 'a living room' dùng 'is'."),
        ], [("Where is the bed?", "It is in the bedroom."), ("What is he doing?", "He is cycling."), ("Do you have a teddy bear?", "Yes, I do."), ("What is your father's job?", "He is a doctor.")],
           [("My father is a _________.", "driver", "d"), ("There is a _________ in the garden.", "tree", "t"), ("She is _________ a picture.", "drawing", "d"), ("I have three _________.", "birds", "b")],
           [("is / in / The cat / the kitchen / .", "The cat is in the kitchen."), ("has / She / a / doll / .", "She has a doll.")],
           "This is my family. My father is a doctor and my mother is a nurse. We live in a small house with a nice garden. I have a cute dog and two goldfish.",
           [("What is the father's job?", "He is a doctor."), ("What pets does the writer have?", "A cute dog and two goldfish.")]),
        (4, 1): ("Countries, Daily Routines, School Subjects & Sports Day", [
            ("Where are you from? — I am from ___.", ["Viet Nam", "Vietnamese", "Monday", "July"], 0, "From + tên quốc gia."),
            ("What time do you get up? — I get up ___ six o'clock.", ["at", "in", "on", "to"], 0, "Trước giờ dùng giới từ 'at'."),
            ("When is your birthday? — It is ___ May.", ["in", "at", "on", "under"], 0, "Trước tháng dùng 'in'."),
            ("Can you ride a bike? — Yes, I ___.", ["can", "do", "am", "is"], 0, "Hỏi Can trả lời can."),
            ("What subjects do you have today? — I have ___ and English.", ["Maths", "Sunday", "America", "June"], 0, "Maths là môn học."),
            ("Our Sports Day is ___ September.", ["in", "at", "on", "of"], 0, "Trước tháng dùng 'in'."),
        ], [("Where is she from?", "She is from Japan."), ("What day is it today?", "It is Wednesday."), ("Can he swim?", "No, he can't."), ("Why do you like English?", "Because I want to be a teacher.")],
           [("I go to school at seven _________.", "o'clock", "o"), ("My birthday is in _________.", "October", "O"), ("She can play the _________.", "piano", "p"), ("We have Science on _________.", "Tuesday", "T")],
           [("from / is / Akiko / Japan / .", "Akiko is from Japan."), ("have / We / Maths / today / .", "We have Maths today.")],
           "My name is Hoa. I am from Viet Nam. I get up at 6:00 and go to school at 7:00. On Fridays, I have English, Maths, and Music. I love Music because I can sing well.",
           [("What time does Hoa go to school?", "At 7:00."), ("Why does Hoa love Music?", "Because she can sing well.")]),
        (4, 2): ("Appearance, Weather, Shopping, Animals & Summer Holidays", [
            ("What does your brother look like? — He is tall and ___.", ["slim", "sunny", "bakery", "shirt"], 0, "Slim tả ngoại hình."),
            ("How much ___ this T-shirt? — It is 90,000 dong.", ["is", "are", "am", "do"], 0, "Danh từ số ít 'this T-shirt' dùng 'is'."),
            ("What is the weather like in Ha Noi today? — It is ___.", ["sunny", "tiger", "skirt", "tall"], 0, "Sunny tả thời tiết."),
            ("Why do you want to go to the bakery? — Because I want to buy some ___.", ["bread", "shoes", "books", "water"], 0, "Bakery bán bánh mì (bread)."),
            ("I like peacocks because they dance ___.", ["beautifully", "loudly", "scary", "big"], 0, "Công múa đẹp: beautifully."),
            ("What are you going to do this summer? — I am going to ___ Ha Long Bay.", ["visit", "visiting", "visited", "visits"], 0, "Be going to + V nguyên mẫu."),
        ], [("What does she look like?", "She has long hair."), ("How much are the jeans?", "They are 200,000 dong."), ("What is the weather like?", "It is rainy and cool."), ("Where are you going?", "I am going to the bookshop.")],
           [("My sister has _________ hair.", "short", "s"), ("It is very _________ in summer.", "hot", "h"), ("I want to buy a pair of _________.", "shoes", "s"), ("Lions roar very _________.", "loudly", "l")],
           [("much / How / is / the jumper / ?", "How much is the jumper?"), ("is / It / windy / today / .", "It is windy today.")],
           "Last Sunday, Phong went to the zoo with his parents. The weather was cool and sunny. He saw lions, monkeys, and peacocks. He liked the monkeys best because they were very funny.",
           [("What was the weather like last Sunday?", "It was cool and sunny."), ("Why did Phong like the monkeys best?", "Because they were very funny.")]),
        (5, 1): ("Addresses, Past Trips, Future Jobs & School Activities", [
            ("Where were you last weekend? — I ___ at the seaside.", ["was", "were", "am", "is"], 0, "Quá khứ đơn với 'I' dùng 'was'."),
            ("What would you like to be in the future? — I'd like to be a ___.", ["pilot", "island", "village", "tower"], 0, "Pilot là nghề nghiệp."),
            ("How did you get to Phu Quoc Island? — I went ___ plane.", ["by", "on", "in", "at"], 0, "Phương tiện giao thông dùng 'by + noun'."),
            ("She ___ a lot of photos at Ba Na Hills yesterday.", ["took", "take", "takes", "taking"], 0, "Yesterday -> quá khứ đơn 'took'."),
            ("What is your hometown like? — It is quiet and ___.", ["peaceful", "wrote", "played", "driver"], 0, "Peaceful là tính từ tả nơi chốn."),
            ("He enjoys ___ comic books in his free time.", ["reading", "read", "to read", "reads"], 0, "Enjoy + V-ing."),
        ], [("Where do you live?", "I live in a flat on the fifth floor."), ("What did you do at the party?", "We sang and danced happily."), ("What would you like to be?", "I would like to be a writer."), ("Where is the library?", "It is on the second floor.")],
           [("I went to Da Nang by _________.", "train", "t"), ("She would like to be a _________.", "doctor", "d"), ("They _________ hide-and-seek yesterday.", "played", "p"), ("Our classroom is on the third _________.", "floor", "f")],
           [("did / Where / go / you / last summer / ?", "Where did you go last summer?"), ("like / I'd / to be / a firefighter / .", "I'd like to be a firefighter.")],
           "Last summer, Mai and her family went to Nha Trang by train. They stayed in a hotel near the beach. Mai swam in the sea, built sandcastles, and ate delicious seafood.",
           [("How did Mai's family go to Nha Trang?", "By train."), ("What did Mai do at the beach?", "She swam in the sea, built sandcastles, and ate seafood.")]),
        (5, 2): ("Health, Seasons, Directions, Folk Tales & Nature", [
            ("What is the matter with you? — I have a ___.", ["toothache", "museum", "winter", "bridge"], 0, "Toothache là bệnh đau răng."),
            ("You shouldn't eat too many sweets. You ___ brush your teeth twice a day.", ["should", "shouldn't", "aren't", "didn't"], 0, "Lời khuyên tích cực dùng 'should'."),
            ("How can I get to the post office? — Turn left ___ the corner.", ["at", "in", "of", "by"], 0, "Turn left at the corner."),
            ("Which season is colder, winter or summer? — Winter is ___.", ["colder", "cold", "coldest", "more cold"], 0, "So sánh hơn của tính từ ngắn: colder."),
            ("What do you think of the character An Tiem? — He is very ___.", ["hard-working", "headache", "weather", "autumn"], 0, "Hard-working tả tính cách nhân vật."),
            ("I think I will ___ Ha Long Bay next month.", ["explore", "exploring", "explored", "explores"], 0, "Sau 'will' dùng V nguyên mẫu."),
        ], [("What's the matter with him?", "He has a sore throat."), ("How far is it from here?", "It is about two kilometres."), ("What's winter like in your country?", "It is very cold and windy."), ("Which place would you like to visit?", "I'd like to visit Hoi An Ancient Town.")],
           [("You should go to the _________ if you have a toothache.", "dentist", "d"), ("Go straight ahead and turn _________.", "right", "r"), ("There are four _________ in a year.", "seasons", "s"), ("The fox was very _________.", "clever", "c")],
           [("should / You / drink / warm water / .", "You should drink warm water."), ("is / Hoi An / more peaceful / than / Ha Noi / .", "Hoi An is more peaceful than Ha Noi.")],
           "There are four seasons in northern Viet Nam: spring, summer, autumn, and winter. Autumn is Minh's favourite season because the weather is cool and the sky is clear.",
           [("How many seasons are there in northern Viet Nam?", "Four seasons."), ("Why is autumn Minh's favourite season?", "Because the weather is cool and the sky is clear.")]),
        (6, 2): ("Television, Sports, Cities of the World, Houses & Greener World", [
            ("If we plant more trees, the air ___ fresher.", ["will be", "is", "was", "would be"], 0, "Câu điều kiện loại 1: If + hiện tại đơn, S + will + V."),
            ("This is ___ most interesting film I have ever seen.", ["the", "a", "an", "Ø"], 0, "So sánh nhất dùng 'the most + adj'."),
            ("We ___ a lot of rubbish on the beach last Sunday.", ["collected", "collect", "collecting", "will collect"], 0, "Last Sunday -> quá khứ đơn."),
            ("Robots might ___ us do the housework in the future.", ["help", "helps", "helped", "helping"], 0, "Might + V nguyên mẫu."),
            ("Reuse means using things ___.", ["again", "less", "never", "away"], 0, "Reuse = tái sử dụng (dùng lại)."),
            ("London is famous ___ Big Ben and the River Thames.", ["for", "at", "in", "on"], 0, "Be famous for = nổi tiếng về."),
        ], [("Reduce", "Use less plastic and electricity"), ("Reuse", "Use glass bottles again"), ("Recycle", "Turn old paper into new notebooks"), ("Smart robot", "Helps clean the house automatically")],
           [("We should _________ plastic bags to protect the Earth.", "reduce", "r"), ("If you _________ water, you will save money.", "save", "s"), ("My future house will be powered by _________ energy.", "solar", "s"), ("She won the gold _________ in swimming.", "medal", "m")],
           [("more / If / we / recycle, / we / will help / the Earth / .", "If we recycle more, we will help the Earth."), ("might / Robots / cook / meals / in the future / .", "Robots might cook meals in the future.")],
           "In the future, many families will live in eco-friendly smart homes. These houses will use solar panels on the roof to produce clean electricity and robots to help with daily chores.",
           [("What energy will eco-friendly smart homes use?", "Solar energy from solar panels on the roof."), ("What will robots do in future homes?", "They will help with daily chores.")]),
        (7, 2): ("Traffic, Films, Festivals, Energy Sources & Future Transport", [
            ("___ the film had a simple plot, the acting was fantastic.", ["Although", "However", "Because", "So"], 0, "Although + mệnh đề chỉ sự nhượng bộ."),
            ("You ___ wear a helmet when riding a motorbike.", ["must", "shouldn't", "needn't", "mightn't"], 0, "Quy định giao thông bắt buộc: must."),
            ("Solar energy is a ___ source of energy.", ["renewable", "non-renewable", "limited", "polluting"], 0, "Năng lượng mặt trời là năng lượng tái tạo."),
            ("How ___ is it from your house to school? — About 3 km.", ["far", "long", "much", "many"], 0, "Hỏi khoảng cách: How far."),
            ("Look! They ___ a new wind turbine on the hill.", ["are building", "build", "built", "will build"], 0, "Look! -> Hiện tại tiếp diễn."),
            ("That electric car is ___, not ours.", ["theirs", "their", "them", "they"], 0, "Đại từ sở hữu 'theirs' đứng độc lập."),
        ], [("Although it rained,", "they still enjoyed the festival."), ("Turn off the lights", "when you leave the room."), ("How far is it?", "It is about five kilometres."), ("What type of film is it?", "It is a hilarious comedy.")],
           [("Pedestrians must cross the street at the zebra _________.", "crossing", "c"), ("Wind and solar power are _________ energy sources.", "renewable", "r"), ("Driverless cars will make travelling _________.", "safer", "s"), ("The Mid-Autumn _________ is celebrated in autumn.", "Festival", "F")],
           [("is / It / 2 km / from my house / to the library / .", "It is 2 km from my house to the library."), ("Although / was / the test / hard, / he / passed / .", "Although the test was hard, he passed.")],
           "Renewable energy sources like wind and solar power are becoming more popular worldwide. Unlike coal and oil, they do not run out and cause far less air pollution.",
           [("Name two renewable energy sources mentioned in the text.", "Wind power and solar power."), ("Why are they better than coal and oil?", "They do not run out and cause far less air pollution.")]),
        (8, 1): ("Leisure Time, Life in the Countryside, Teenagers & Ethnic Groups", [
            ("She is keen ___ making DIY crafts at weekends.", ["on", "in", "at", "with"], 0, "Be keen on + V-ing."),
            ("People in the countryside live ___ than those in big cities.", ["more peacefully", "peacefully", "most peacefully", "peaceful"], 0, "So sánh hơn của trạng từ dài: more + adv."),
            ("___ do the Tay people live? — Mostly in northern Viet Nam.", ["Where", "When", "Who", "Which"], 0, "Hỏi địa điểm dùng 'Where'."),
            ("I wanted to join the chess club; ___, I didn't have enough time.", ["however", "therefore", "and", "so"], 0, "Chỉ ý đối lập giữa dấu ; và , dùng 'however'."),
            ("Vietnamese people have a tradition of ___ their ancestors.", ["worshipping", "worship", "worshipped", "to worship"], 0, "Sau giới từ 'of' dùng V-ing."),
            ("There are ___ ethnic groups in Viet Nam.", ["54", "45", "64", "34"], 0, "Việt Nam có 54 dân tộc anh em."),
        ], [("be fond of", "like doing something very much"), ("stilt house", "traditional wooden house raised on posts"), ("harvest time", "period when crops are gathered"), ("peer pressure", "stress from trying to fit in with friends")],
           [("Teenagers should balance study and _________ activities.", "leisure", "l"), ("Farmers work very hard during _________ time.", "harvest", "h"), ("Many ethnic minorities live in _________ houses.", "stilt", "s"), ("He prefers cycling _________ watching TV.", "to", "t")],
           [("drives / My uncle / carefully / more / than / my father / .", "My uncle drives more carefully than my father."), ("enjoy / I / hanging out / with / my friends / .", "I enjoy hanging out with my friends.")],
           "Life in the countryside is slower and quieter than city life. Villagers are very hospitable and often help one another during harvest time. Children enjoy flying kites and herding buffaloes in the open fields.",
           [("How are the villagers described in the passage?", "They are very hospitable and often help one another."), ("What do countryside children enjoy doing?", "Flying kites and herding buffaloes in the open fields.")]),
        (9, 1): ("Local Community, City Life, Healthy Living & Remembering the Past", [
            ("The more crowded the city becomes, ___ the traffic gets.", ["the worse", "worse", "the worst", "bad"], 0, "So sánh kép: The + comparative..., the + comparative..."),
            ("I don't know where ___ traditional pottery in this village.", ["to buy", "buy", "buying", "bought"], 0, "Wh-word + to V."),
            ("She wishes she ___ more time to visit historical monuments.", ["had", "has", "will have", "have"], 0, "Câu ước ở hiện tại: S + wish + S + V2/ed."),
            ("While we ___ around the ancient town, it started to rain.", ["were walking", "walked", "walk", "are walking"], 0, "Hành động đang diễn ra trong quá khứ: was/were + V-ing."),
            ("You should cut ___ on sugary drinks to stay healthy.", ["down", "up", "off", "out"], 0, "Cut down on = cắt giảm."),
            ("They have preserved this craft village ___ over 300 years.", ["for", "since", "in", "at"], 0, "For + khoảng thời gian trong hiện tại hoàn thành."),
        ], [("cut down on", "reduce the amount of something"), ("pass down", "hand on traditions to younger generations"), ("carry out", "conduct a survey or project"), ("get around", "travel from place to place in a city")],
           [("Artisans pass _________ their skills to the next generation.", "down", "d"), ("If you want to stay healthy, you should get enough _________.", "sleep", "s"), ("We have lived in this neighbourhood _________ 2015.", "since", "s"), ("I wish I _________ speak English fluently.", "could", "c")],
           [("the / The / busier / street is, / noisier / it gets / .", "The busier the street is, the noisier it gets."), ("wondered / She / how / to make / conical hats / .", "She wondered how to make conical hats.")],
           "Bat Trang is one of the oldest ceramic craft villages in Viet Nam. Skilled artisans have passed down traditional pottery techniques from generation to generation while adapting designs for modern life.",
           [("What is Bat Trang famous for?", "Being one of the oldest ceramic craft villages in Viet Nam."), ("How have artisans kept the village thriving?", "By passing down traditional techniques and adapting designs for modern life.")]),
        (9, 2): ("Natural Wonders, Tourism, World Englishes, Planet Earth & Career Choices", [
            ("Ha Long Bay, ___ is a UNESCO World Heritage Site, attracts millions of tourists.", ["which", "who", "whose", "where"], 0, "Mệnh đề quan hệ không xác định chỉ vật dùng 'which'."),
            ("She asked me if I ___ been to Phong Nha Cave before.", ["had", "have", "was", "did"], 0, "Câu tường thuật lùi thì: have been -> had been."),
            ("The tour guide ___ showed us around Hue was very knowledgeable.", ["who", "which", "whom", "whose"], 0, "Chỉ người làm chủ ngữ dùng 'who'."),
            ("My teacher advised me ___ a career that matches my strengths.", ["to choose", "choose", "choosing", "chose"], 0, "Advise sb + to V."),
            ("English is spoken as an official language in many countries, ___ it is a global lingua franca.", ["so", "although", "because", "unless"], 0, "Chỉ kết quả dùng 'so'."),
            ("Protecting biodiversity is essential ___ human survival.", ["for", "at", "by", "on"], 0, "Essential for = thiết yếu cho."),
        ], [("biodiversity", "variety of plant and animal life in an ecosystem"), ("ecotourism", "responsible travel to natural areas"), ("bilingual", "able to speak two languages fluently"), ("vocational training", "practical education for a specific career")],
           [("Tourism helps promote local _________ and heritage.", "culture", "c"), ("The student _________ won the scholarship is my classmate.", "who", "w"), ("He asked me where the nearest bus stop _________.", "was", "w"), ("We must protect endangered _________ from extinction.", "species", "s")],
           [("which / Da Lat, / is known as / the City of Flowers, / has cool weather / .", "Da Lat, which is known as the City of Flowers, has cool weather."), ("asked / He / me / if / I liked / ecotourism / .", "He asked me if I liked ecotourism.")],
           "Ecotourism encourages travellers to appreciate nature while supporting local communities. By choosing sustainable tours, visitors help conserve wildlife habitats and reduce plastic waste.",
           [("What does ecotourism encourage travellers to do?", "Appreciate nature while supporting local communities."), ("How do sustainable tours benefit the environment?", "They help conserve wildlife habitats and reduce plastic waste.")]),
    }
    for (g, term), (topic, mcqs, matches, fills, scrams, ptxt, pqs) in en_specs.items():
        tk = "I" if term == 1 else "II"
        uname = f"Đề Kiểm Tra Cuối Học Kỳ {tk} Tiếng Anh Lớp {g} — {topic}"
        out[f"{EN_GS}|{g}|{uname}"] = {
            "tracing_pool": [{"word": m[0], "phonetic": "", "meaning_vi": m[1], "image_keyword": "book"} for m in matches],
            "matching_pool": [{"q": q, "a": a} for q, a in matches],
            "mcq_pool": [{"question_stem": s, "options": o, "correct_option_index": c, "explanation_vi": e} for s, o, c, e in mcqs],
            "fill_pool": [{"sentence_with_blank": s, "correct_word": w, "first_letter_hint": h} for s, w, h in fills],
            "scramble_pool": [{"scrambled_text": sc, "correct_sentence": cs} for sc, cs in scrams],
            "reading_pool": [{"passage_title": f"Reading Comprehension (Grade {g} — Term {tk})", "passage_text": ptxt, "questions": [{"id": i + 1, "question": q, "answer": a} for i, (q, a) in enumerate(pqs)]}],
        }

    sec_specs = [
        (MATH_SEC, 6, "Đề Kiểm Tra Cuối Học Kỳ I Toán Lớp 6 — Số tự nhiên, Số nguyên & Hình học trực quan", [
            ("Số nào sau đây là số nguyên tố?", ["17", "15", "21", "27"], 0, "17 chỉ chia hết cho 1 và 17."),
            ("Ước chung lớn nhất của 18 và 24 là:", ["6", "3", "12", "2"], 0, "18 = 2×3², 24 = 2³×3 => ƯCLN = 6."),
            ("Kết quả của phép tính (-12) + 7 là:", ["-5", "5", "-19", "19"], 0, "(-12) + 7 = -5."),
            ("Giá trị của 2³ × 3² bằng:", ["72", "36", "54", "18"], 0, "8 × 9 = 72."),
            ("Số nào chia hết cho cả 2, 3 và 5?", ["120", "125", "130", "135"], 0, "120 tận cùng 0 và 1+2+0=3 chia hết cho 3."),
            ("Chu vi hình lục giác đều có cạnh 5 cm là:", ["30 cm", "25 cm", "20 cm", "35 cm"], 0, "6 × 5 = 30 cm."),
        ], [("ƯCLN(12, 18)", "6"), ("BCNN(4, 6)", "12"), ("(-8) × (-3)", "24"), ("3⁴", "81")],
           [("Số đối của -15 là _________.", "15", "1"), ("Kết quả (-20) + 20 là _________.", "0", "0"), ("Số nguyên tố chẵn duy nhất là _________.", "2", "2"), ("Kết quả 5² - 10 là _________.", "15", "1")],
           [("chẵn / 2 / là / duy nhất / số nguyên tố / .", "2 là số nguyên tố chẵn duy nhất."), ("0 / Tổng / hai số đối nhau / bằng / .", "Tổng hai số đối nhau bằng 0.")],
           "Khối 6 của một trường THCS có 48 học sinh nam và 36 học sinh nữ được chia đều thành các tổ sao cho số nam và số nữ ở mỗi tổ bằng nhau.",
           [("Có thể chia được nhiều nhất bao nhiêu tổ?", "12 tổ (vì ƯCLN(48, 36) = 12)."), ("Khi đó mỗi tổ có bao nhiêu nam và bao nhiêu nữ?", "4 nam và 3 nữ.")]),
        (MATH_SEC, 7, "Đề Kiểm Tra Cuối Học Kỳ I Toán Lớp 7 — Số hữu tỉ, Số thực & Tam giác bằng nhau", [
            ("Căn bậc hai số học của 49 là:", ["7", "-7", "49", "14"], 0, "√49 = 7 (số không âm)."),
            ("Kết quả của phép tính (-1/2)³ là:", ["-1/8", "1/8", "-1/6", "-3/2"], 0, "(-1/2)³ = -1/8."),
            ("Tổng ba góc trong của một tam giác luôn bằng:", ["180°", "90°", "360°", "120°"], 0, "Định lí tổng 3 góc trong tam giác = 180°."),
            ("Giá trị tuyệt đối |-3,5| bằng:", ["3,5", "-3,5", "0", "7"], 0, "|-3,5| = 3,5."),
            ("Số nào sau đây là số vô tỉ?", ["√2", "0,5", "-3/4", "√9"], 0, "√2 là số thập phân vô hạn không tuần hoàn."),
            ("Hai góc đối đỉnh thì luôn:", ["Bằng nhau", "Bù nhau", "Phụ nhau", "Kề nhau"], 0, "Hai góc đối đỉnh luôn bằng nhau."),
        ], [("√64", "8"), ("| -7 |", "7"), ("2⁵ : 2²", "8"), ("Tổng 3 góc tam giác", "180°")],
           [("Căn bậc hai số học của 81 là _________.", "9", "9"), ("Hai đường thẳng cùng vuông góc với đường thẳng thứ ba thì _________ với nhau.", "song song", "s"), ("Giá trị của 3⁰ là _________.", "1", "1"), ("Nếu góc A = 50° và góc B = 60° thì góc C bằng _________ độ.", "70", "7")],
           [("bằng nhau / Hai góc / luôn / đối đỉnh / .", "Hai góc đối đỉnh luôn bằng nhau."), ("180 độ / bằng / Tổng ba góc / tam giác / của một / .", "Tổng ba góc của một tam giác bằng 180 độ.")],
           "Cho tam giác ABC có góc A = 70°, góc B = 50°. Tia phân giác của góc C cắt cạnh AB tại D.",
           [("Tính số đo góc C của tam giác ABC.", "60° (vì 180° - 70° - 50° = 60°)."), ("Tính số đo góc ACD.", "30° (vì CD là tia phân giác góc C).")]) ,
        (MATH_SEC, 8, "Đề Kiểm Tra Cuối Học Kỳ I Toán Lớp 8 — Đa thức, Hằng đẳng thức & Tứ giác", [
            ("Khai triển hằng đẳng thức (x + 3)² ta được:", ["x² + 6x + 9", "x² + 9", "x² + 3x + 9", "x² - 6x + 9"], 0, "(a+b)² = a² + 2ab + b²."),
            ("Phân tích đa thức x² - 25 thành nhân tử ta được:", ["(x - 5)(x + 5)", "(x - 5)²", "(x + 5)²", "x(x - 25)"], 0, "a² - b² = (a-b)(a+b)."),
            ("Tổng số đo bốn góc của một tứ giác là:", ["360°", "180°", "270°", "540°"], 0, "Tổng 4 góc tứ giác bằng 360°."),
            ("Hình bình hành có một góc vuông là hình gì?", ["Hình chữ nhật", "Hình thoi", "Hình thang cân", "Hình tam giác"], 0, "Dấu hiệu nhận biết hình chữ nhật."),
            ("Kết quả phép chia 12x³y² : 4xy là:", ["3x²y", "3xy", "8x²y", "3x³y"], 0, "12:4 = 3; x³:x = x²; y²:y = y."),
            ("Đường trung bình của tam giác có độ dài bằng:", ["Nửa cạnh thứ ba", "Cạnh thứ ba", "Gấp đôi cạnh thứ ba", "1/3 cạnh thứ ba"], 0, "Tính chất đường trung bình tam giác."),
        ], [("(a + b)²", "a² + 2ab + b²"), ("a² - b²", "(a - b)(a + b)"), ("Tổng 4 góc tứ giác", "360°"), ("Hình thoi có 1 góc vuông", "Hình vuông")],
           [("Khai triển (x - 2)² = x² - _________ + 4.", "4x", "4"), ("Phân tích x² - 9 = (x - 3)(x + _________).", "3", "3"), ("Hình chữ nhật có hai đường chéo _________ và cắt nhau tại trung điểm.", "bằng nhau", "b"), ("Bậc của đơn thức 5x²y³ là _________.", "5", "5")],
           [("360 độ / Tổng / của một tứ giác / bốn góc / bằng / .", "Tổng bốn góc của một tứ giác bằng 360 độ."), ("song song / Đường trung bình / cạnh thứ ba / và bằng nửa / .", "Đường trung bình song song và bằng nửa cạnh thứ ba.")],
           "Cho tam giác ABC có M, N lần lượt là trung điểm của AB và AC. Biết độ dài cạnh BC = 14 cm.",
           [("Đoạn thẳng MN được gọi là gì của tam giác ABC?", "Đường trung bình của tam giác ABC."), ("Tính độ dài đoạn thẳng MN.", "MN = 7 cm (bằng 1/2 BC).")]) ,
        (MATH_SEC, 9, "Đề Kiểm Tra Cuối Học Kỳ I Toán Lớp 9 — Hệ phương trình, Căn bậc hai & Hệ thức lượng", [
            ("Điều kiện xác định của biểu thức √(x - 3) là:", ["x ≥ 3", "x > 3", "x ≤ 3", "x ≠ 3"], 0, "Biểu thức dưới dấu căn không âm: x - 3 ≥ 0."),
            ("Nghiệm của hệ phương trình {x + y = 5; x - y = 1} là:", ["(3; 2)", "(2; 3)", "(4; 1)", "(1; 4)"], 0, "2x = 6 => x = 3, y = 2."),
            ("Trong tam giác vuông, tỉ số giữa cạnh đối và cạnh huyền của góc nhọn α là:", ["sin α", "cos α", "tan α", "cot α"], 0, "sin α = đối / huyền."),
            ("Giá trị của biểu thức √12 + √27 bằng:", ["5√3", "√39", "6√3", "4√3"], 0, "2√3 + 3√3 = 5√3."),
            ("Giá trị của sin 30° bằng:", ["1/2", "√3/2", "√2/2", "1"], 0, "sin 30° = 0,5 = 1/2."),
            ("Đường thẳng đi qua một điểm của đường tròn và vuông góc với bán kính tại điểm đó là:", ["Tiếp tuyến của đường tròn", "Cát tuyến", "Đường kính", "Dây cung"], 0, "Dấu hiệu nhận biết tiếp tuyến."),
        ], [("sin α", "cạnh đối / cạnh huyền"), ("cos α", "cạnh kề / cạnh huyền"), ("tan α", "cạnh đối / cạnh kề"), ("sin²α + cos²α", "1")],
           [("Giá trị của tan 45° bằng _________.", "1", "1"), ("Với mọi góc nhọn α, sin²α + cos²α = _________.", "1", "1"), ("Rút gọn √50 ta được _________√2.", "5", "5"), ("Điều kiện xác định của √(2x - 4) là x ≥ _________.", "2", "2")],
           [("bằng 1 / sin²α + cos²α / luôn / Với mọi góc nhọn α, / .", "Với mọi góc nhọn α, sin²α + cos²α luôn bằng 1."), ("vuông góc / Tiếp tuyến / bán kính / tại tiếp điểm / với / .", "Tiếp tuyến vuông góc với bán kính tại tiếp điểm.")],
           "Một chiếc thang dài 5 m dựa vào tường tạo với mặt đất một góc 60° (xem tường vuông góc mặt đất).",
           [("Khoảng cách từ chân thang đến chân tường là bao nhiêu mét?", "2,5 m (vì 5 × cos 60° = 2,5 m)."), ("Chiều cao đầu thang chạm tường là bao nhiêu mét (làm tròn 1 chữ số)?", "Khoảng 4,3 m (vì 5 × sin 60° ≈ 4,33 m).")]) ,
        (KHTN_SEC, 6, "Đề Kiểm Tra Cuối Học Kỳ I KHTN Lớp 6 — Phép đo, Chất, Hỗn hợp & Tế bào", [
            ("Đơn vị đo khối lượng chuẩn trong hệ SI là:", ["Kilôgam (kg)", "Mét (m)", "Giây (s)", "Độ C (°C)"], 0, "Hệ SI dùng kilôgam (kg) đo khối lượng."),
            ("Nước muối pha loãng là ví dụ của:", ["Dung dịch (hỗn hợp đồng nhất)", "Huyền phù", "Nhũ tương", "Chất tinh khiết"], 0, "Muối tan hoàn toàn trong nước tạo dung dịch."),
            ("Phương pháp thích hợp nhất để tách muối ăn ra khỏi nước biển là:", ["Cô cạn (bay hơi)", "Lọc", "Chiết", "Dùng nam châm"], 0, "Muối không bay hơi nên dùng cô cạn."),
            ("Bào quan chứa chất diệp lục chỉ có ở tế bào thực vật là:", ["Lục lạp", "Nhân tế bào", "Màng tế bào", "Tế bào chất"], 0, "Lục lạp giúp thực vật quang hợp."),
            ("Khí nào chiếm khoảng 21% thể tích không khí và cần cho sự hô hấp?", ["Oxygen (O2)", "Nitrogen (N2)", "Carbon dioxide (CO2)", "Helium (He)"], 0, "O2 chiếm ~21% không khí."),
            ("Vật nào sau đây là vật sống?", ["Cây bàng", "Hòn đá", "Cái bàn gỗ", "Chiếc xe đạp"], 0, "Cây bàng có trao đổi chất, lớn lên và sinh sản."),
        ], [("Tách cát khỏi nước", "Phương pháp lọc"), ("Tách dầu ăn nổi trên nước", "Phương pháp chiết"), ("Tách muối khỏi nước muối", "Phương pháp cô cạn"), ("Đo thể tích chất lỏng", "Bình chia độ")],
           [("Đơn vị đo nhiệt độ thông dụng ở Việt Nam là độ _________.", "C", "C"), ("Mọi cơ thể sống đều được cấu tạo từ _________.", "tế bào", "t"), ("Thành phần chiếm 78% không khí là khí _________.", "Nitrogen", "N"), ("Quá trình lỏng chuyển thành rắn gọi là sự _________.", "đông đặc", "đ")],
           [("đồng nhất / Dung dịch / hỗn hợp / là / một / .", "Dung dịch là một hỗn hợp đồng nhất."), ("tế bào / Cơ thể sống / từ / cấu tạo / được / .", "Cơ thể sống được cấu tạo từ tế bào.")],
           "Người làm muối dẫn nước biển vào các ruộng muối phơi dưới ánh nắng mặt trời. Nước biển bay hơi dần để lại các tinh thể muối trắng.",
           [("Nghề làm muối ứng dụng hiện tượng chuyển thể nào của nước?", "Sự bay hơi."), ("Phương pháp tách chất được sử dụng ở đây là gì?", "Phương pháp cô cạn (làm bay hơi dung môi).")]) ,
        (KHTN_SEC, 7, "Đề Kiểm Tra Cuối Học Kỳ I KHTN Lớp 7 — Nguyên tử, Phân tử, Tốc độ & Âm thanh", [
            ("Hạt nhân nguyên tử được cấu tạo từ hai loại hạt nào?", ["Proton và Neutron", "Proton và Electron", "Neutron và Electron", "Chỉ có Electron"], 0, "Hạt nhân gồm proton (+) và neutron (không mang điện)."),
            ("Khối lượng phân tử của khí Carbon dioxide (CO₂, cho C = 12, O = 16) là:", ["44 amu", "28 amu", "32 amu", "40 amu"], 0, "12 + 16 × 2 = 44 amu."),
            ("Một vận động viên chạy 100 m trong 10 giây. Tốc độ trung bình là:", ["10 m/s", "100 m/s", "1 m/s", "20 m/s"], 0, "v = s / t = 100 / 10 = 10 m/s."),
            ("Độ cao của âm thanh phụ thuộc vào đại lượng nào của dao động?", ["Tần số dao động", "Biên độ dao động", "Vận tốc gió", "Màu sắc vật"], 0, "Tần số càng lớn âm càng bổng (cao)."),
            ("Sóng âm truyền NHANH NHẤT trong môi trường nào?", ["Chất rắn", "Chất lỏng", "Chất khí", "Chân không"], 0, "v_rắn > v_lỏng > v_khí."),
            ("Hóa trị của nguyên tố Hydrogen (H) theo quy ước luôn bằng:", ["I", "II", "III", "IV"], 0, "H luôn có hóa trị I, O có hóa trị II."),
        ], [("Proton (+)", "Nằm trong hạt nhân, mang điện dương"), ("Electron (-)", "Chuyển động ở vỏ, mang điện âm"), ("Tần số (Hz)", "Quyết định độ cao của âm"), ("Biên độ dao động", "Quyết định độ to của âm")],
           [("Đơn vị đo tần số của sóng âm là _________ (Hz).", "Hertz", "H"), ("Đổi 72 km/h sang m/s ta được _________ m/s.", "20", "2"), ("Trong bảng tuần hoàn, các nguyên tố sắp xếp theo chiều tăng điện tích _________.", "hạt nhân", "h"), ("Kí hiệu hóa học của nguyên tố Đồng (Copper) là _________.", "Cu", "C")],
           [("nhanh nhất / Sóng âm / chất rắn / truyền / trong / .", "Sóng âm truyền nhanh nhất trong chất rắn."), ("tần số / Độ cao / phụ thuộc / của âm / vào / .", "Độ cao của âm phụ thuộc vào tần số.")],
           "Khi đi xe trên đường cao tốc, xe ô tô giữ tốc độ đều 72 km/h trong 1,5 giờ. Bảng báo tốc độ giúp tài xế giữ khoảng cách an toàn.",
           [("Quãng đường ô tô đi được trong 1,5 giờ là bao nhiêu km?", "108 km (72 × 1,5)."), ("Tốc độ 72 km/h tương đương bao nhiêu m/s?", "20 m/s (72 : 3,6).")]) ,
        (KHTN_SEC, 8, "Đề Kiểm Tra Cuối Học Kỳ I KHTN Lớp 8 — Phản ứng hóa học, Mol, Acid–Base & Áp suất", [
            ("Biến đổi nào sau đây là biến đổi HÓA HỌC?", ["Đốt cháy thanh gỗ thành than và khí CO₂", "Nước đá tan thành nước lỏng", "Cắt tờ giấy thành nhiều mảnh", "Hòa tan đường vào nước"], 0, "Có tạo ra chất mới là biến đổi hóa học."),
            ("Số mol có trong 36 gam nước (H₂O, M = 18 g/mol) là:", ["2 mol", "1 mol", "0,5 mol", "3 mol"], 0, "n = m / M = 36 / 18 = 2 mol."),
            ("Dung dịch làm giấy quỳ tím chuyển sang màu XANH là:", ["Dung dịch NaOH (Base)", "Dung dịch HCl (Acid)", "Nước cất (Trung tính)", "Giấm ăn (Acid)"], 0, "Base làm quỳ tím hóa xanh."),
            ("Công thức tính áp suất tác dụng lên bề mặt bị ép là:", ["p = F / S", "p = F × S", "p = m / V", "p = d × V"], 0, "Áp suất p = áp lực F / diện tích S."),
            ("Vật sẽ NỔI lên trên mặt chất lỏng khi lực đẩy Archimedes F_A như thế nào so với trọng lượng P?", ["F_A > P", "F_A < P", "F_A = 0", "P > 2F_A"], 0, "Khi F_A > P, vật nổi lên mặt thoáng."),
            ("Đơn vị đo khối lượng riêng chuẩn trong hệ SI là:", ["kg/m³", "N/m²", "g/mol", "Joule (J)"], 0, "D = m / V có đơn vị kg/m³."),
        ], [("Quỳ tím hóa đỏ", "Dung dịch Acid (pH < 7)"), ("Quỳ tím hóa xanh", "Dung dịch Base (pH > 7)"), ("FA = d × V", "Lực đẩy Archimedes"), ("n = m / M", "Công thức tính số mol")],
           [("Ở 25 °C và 1 bar, 1 mol khí chiếm thể tích _________ lít.", "24,79", "2"), ("Phản ứng giữa Acid và Base gọi là phản ứng _________.", "trung hòa", "t"), ("Đơn vị đo áp suất là _________ (Pa).", "Pascal", "P"), ("Công thức tính khối lượng riêng là D = m / _________.", "V", "V")],
           [("làm / Base / quỳ tím / hóa xanh / .", "Base làm quỳ tím hóa xanh."), ("tổng khối lượng / luôn bằng / chất sản phẩm / chất tham gia / .", "Tổng khối lượng chất tham gia luôn bằng chất sản phẩm.")],
           "Một viên gạch có trọng lượng 20 N đặt lên mặt bàn nằm ngang với diện tích tiếp xúc là 0,02 m².",
           [("Tính áp suất của viên gạch tác dụng lên mặt bàn.", "1 000 Pa (p = 20 / 0,02 = 1 000 Pa)."), ("Nếu dựng đứng viên gạch làm giảm diện tích tiếp xúc thì áp suất thay đổi ra sao?", "Áp suất sẽ tăng lên.")]),
        (KHTN_SEC, 9, "Đề Kiểm Tra Cuối Học Kỳ I KHTN Lớp 9 — Quang học, Điện học (Định luật Ohm) & Kim loại", [
            ("Hệ thức của Định luật Ohm cho đoạn mạch có điện trở R là:", ["I = U / R", "I = U × R", "U = I / R", "R = U × I"], 0, "Định luật Ohm: I = U / R."),
            ("Đặt hiệu điện thế U = 12 V vào hai đầu điện trở R = 6 Ω. Cường độ dòng điện là:", ["2 A", "72 A", "0,5 A", "6 A"], 0, "I = 12 / 6 = 2 A."),
            ("Hai điện trở R₁ = 4 Ω và R₂ = 6 Ω mắc NỐI TIẾP có điện trở tương đương là:", ["10 Ω", "2,4 Ω", "24 Ω", "2 Ω"], 0, "Mắc nối tiếp: R = R₁ + R₂ = 10 Ω."),
            ("Thấu kính có phần rìa mỏng hơn phần giữa là:", ["Thấu kính hội tụ", "Thấu kính phân kì", "Gương phẳng", "Lăng kính"], 0, "Thấu kính hội tụ rìa mỏng, giữa dày."),
            ("Kim loại nào sau đây dẫn điện TỐT NHẤT?", ["Bạc (Ag)", "Sắt (Fe)", "Chì (Pb)", "Kẽm (Zn)"], 0, "Thứ tự dẫn điện: Ag > Cu > Au > Al > Fe."),
            ("Đơn vị đo công suất điện là:", ["Oát (W)", "Vôn (V)", "Ampe (A)", "Ôm (Ω)"], 0, "Công suất P = U × I đo bằng Oát (W)."),
        ], [("I = U / R", "Định luật Ohm"), ("P = U × I", "Công suất điện (W)"), ("R_nt = R₁ + R₂", "Mạch mắc nối tiếp"), ("Ag > Cu > Al > Fe", "Khả năng dẫn điện của kim loại")],
           [("Đơn vị đo điện trở là _________ (Ω).", "Ôm", "Ô"), ("Công thức tính công suất điện là P = U × _________.", "I", "I"), ("Ánh sáng trắng đi qua lăng kính bị tách thành dải màu từ đỏ đến _________.", "tím", "t"), ("Kim loại duy nhất ở thể lỏng ở nhiệt độ thường là _________ (Hg).", "thủy ngân", "t")],
           [("tỉ lệ thuận / Cường độ dòng điện / với / hiệu điện thế / .", "Cường độ dòng điện tỉ lệ thuận với hiệu điện thế."), ("dẫn điện / Bạc / tốt nhất / là kim loại / .", "Bạc là kim loại dẫn điện tốt nhất.")],
           "Một bóng đèn có ghi 12 V – 6 W được mắc vào nguồn điện có hiệu điện thế đúng 12 V và thắp sáng liên tục trong 2 giờ.",
           [("Tính cường độ dòng điện định mức chạy qua bóng đèn.", "0,5 A (I = P / U = 6 / 12 = 0,5 A)."), ("Tính điện trở của bóng đèn khi sáng bình thường.", "24 Ω (R = U / I = 12 / 0,5 = 24 Ω).")]) ,
    ]
    for book, g, uname, mcqs, matches, fills, scrams, ptxt, pqs in sec_specs:
        out[f"{book}|{g}|{uname}"] = {
            "tracing_pool": [{"word": f"Chú ý {i+1}", "phonetic": "", "meaning_vi": mcqs[i][3], "image_keyword": "science"} for i in range(min(4, len(mcqs)))],
            "matching_pool": [{"q": q, "a": a} for q, a in matches],
            "mcq_pool": [{"question_stem": s, "options": o, "correct_option_index": c, "explanation_vi": e} for s, o, c, e in mcqs],
            "fill_pool": [{"sentence_with_blank": s, "correct_word": w, "first_letter_hint": h} for s, w, h in fills],
            "scramble_pool": [{"scrambled_text": sc, "correct_sentence": cs} for sc, cs in scrams],
            "reading_pool": [{"passage_title": f"Bài tập vận dụng (Lớp {g} — HK I)", "passage_text": ptxt, "questions": [{"id": i + 1, "question": q, "answer": a} for i, (q, a) in enumerate(pqs)]}],
        }
    return out


def seed_all_semester_exams() -> int:
    combined = {}
    combined.update(_build_math_primary())
    combined.update(_build_vi_primary())
    combined.update(_build_en_and_secondary())

    out_json = ROOT / "data" / "official_exams" / "semester_exams_2026.json"
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(combined, ensure_ascii=False, indent=2), encoding="utf-8")

    count = 0
    for key, pool in combined.items():
        book, lv, unit = key.split("|", 2)
        db_writer.upsert_unit(book, int(lv), unit, pool, source="semester_exams_2026_v1", backup=False)
        count += 1
    db_router.invalidate_cache()
    return count


if __name__ == "__main__":
    n = seed_all_semester_exams()
    print(f"SEEDED_SEMESTER_EXAMS_OK: {n} exams")
