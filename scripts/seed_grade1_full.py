"""
Seed +20 chuyên đề / tuần học trọng tâm cho LỚP 1 chuẩn GDPT 2018 (Kết Nối Tri Thức):
- Toán Lớp 1 (+10 tuần: Tuần 1 -> Tuần 34) -> databases/vi/math_primary.db
- Tiếng Việt Lớp 1 (+10 tuần: Tuần 2 -> Tuần 34) -> databases/vi/sgk_ket_noi_tri_thuc.db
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


def _pack(book: str, tag: str, img: str, rows: list) -> dict:
    tips = [
        ("Ghi nhớ 1", "Đọc kỹ đề bài trước khi khoanh hoặc điền số"),
        ("Ghi nhớ 2", "Viết chữ và số rõ ràng, thẳng hàng, sạch đẹp"),
        ("Ghi nhớ 3", "Tính nhẩm cẩn thận và kiểm tra lại kết quả"),
        ("Ghi nhớ 4", "Hoàn thành đủ cả phần Trắc nghiệm và Tự luận"),
    ]
    out = {}
    for uname, mcqs, matches, fills, scrams, ptxt, pqs in rows:
        out[f"{book}|1|{uname}"] = {
            "tracing_pool": [{"word": w, "phonetic": "", "meaning_vi": m, "image_keyword": img} for w, m in tips],
            "matching_pool": [{"q": q, "a": a} for q, a in matches],
            "mcq_pool": [{"question_stem": s, "options": o, "correct_option_index": c, "explanation_vi": e} for s, o, c, e in mcqs],
            "fill_pool": [{"sentence_with_blank": s, "correct_word": w, "first_letter_hint": h} for s, w, h in fills],
            "scramble_pool": [{"scrambled_text": sc, "correct_sentence": cs} for sc, cs in scrams],
            "reading_pool": [{"passage_title": f"Bài tập đọc hiểu / lời văn ({tag})", "passage_text": ptxt, "questions": [{"id": i + 1, "question": q, "answer": a} for i, (q, a) in enumerate(pqs)]}],
        }
    return out


def _grade1_math() -> dict:
    rows = [
        ("Tuần 2: Các số 0, 1, 2, 3, 4, 5 & So sánh nhiều hơn – ít hơn", [
            ("Số nào lớn nhất trong các số 1, 4, 2, 5?", ["5", "4", "2", "1"], 0, "5 lớn hơn 4, 2, 1."),
            ("Số bé nhất trong các số 3, 0, 5, 2 là:", ["0", "2", "3", "5"], 0, "0 là số bé nhất."),
            ("Điền dấu thích hợp: 4 ... 2", [">", "<", "=", "+"], 0, "4 lớn hơn 2."),
            ("Số liền sau của số 3 là:", ["4", "2", "5", "1"], 0, "Đếm 1, 2, 3, 4 -> liền sau 3 là 4."),
        ], [("Số 0", "không có đồ vật nào"), ("3 ... 5", "điền dấu <"), ("4 ... 4", "điền dấu ="), ("5 ... 2", "điền dấu >")],
           [("Số lớn nhất trong dãy 0, 2, 5, 3 là _________.", "5", "5"), ("Số liền trước số 4 là _________.", "3", "3"), ("Số liền sau số 1 là _________.", "2", "2"), ("So sánh 3 và 3 ta điền dấu _________.", "=", "=")],
           [("5 / Số / lớn hơn / 3 / .", "Số 5 lớn hơn 3."), ("0 / bé nhất / là số / .", "0 là số bé nhất.")],
           "Trên bàn có 3 quả táo đỏ và 5 quả cam vàng.",
           [("Số quả nào nhiều hơn?", "Quả cam nhiều hơn (5 > 3)."), ("Có mấy quả táo đỏ trên bàn?", "3 quả táo đỏ.")]),
        ("Tuần 5: Các số 6, 7, 8, 9, 10 & Thứ tự dãy số", [
            ("Số đứng giữa số 7 và số 9 là:", ["8", "6", "10", "5"], 0, "7, 8, 9."),
            ("Dãy số nào xếp theo thứ tự từ BÉ đến LỚN?", ["2, 5, 7, 10", "10, 7, 5, 2", "5, 2, 10, 7", "7, 5, 2, 10"], 0, "2 < 5 < 7 < 10."),
            ("Số lớn nhất có MỘT chữ số là:", ["9", "10", "8", "7"], 0, "9 có một chữ số; 10 có hai chữ số."),
            ("Điền số còn thiếu: 6; 7; ...; 9; 10", ["8", "5", "7", "9"], 0, "Đếm tăng dần 6, 7, 8, 9, 10."),
        ], [("Số liền sau 8", "9"), ("Số liền trước 10", "9"), ("Số lớn nhất 1 chữ số", "9"), ("Số giữa 6 và 8", "7")],
           [("Số liền sau của số 9 là _________.", "10", "1"), ("Số liền trước của số 7 là _________.", "6", "6"), ("Số lớn nhất có một chữ số là _________.", "9", "9"), ("Số đứng giữa 5 và 7 là _________.", "6", "6")],
           [("10 / lớn nhất / Số / trong dãy 1 đến 10 / là / .", "Số lớn nhất trong dãy 1 đến 10 là 10."), ("6 / đứng trước / Số / số 7 / .", "Số 6 đứng trước số 7.")],
           "Trong hộp bút của Nam có 6 bút chì màu xanh, 8 bút chì màu đỏ và 10 bút chì màu vàng.",
           [("Màu bút nào có nhiều nhất?", "Màu vàng (10 chiếc)."), ("Màu bút nào có ít nhất?", "Màu xanh (6 chiếc).")]) ,
        ("Tuần 8: Hình vuông, Hình tròn, Hình tam giác & Hình chữ nhật", [
            ("Hình nào không có góc và có thể lăn tròn?", ["Hình tròn", "Hình vuông", "Hình tam giác", "Hình chữ nhật"], 0, "Hình tròn có đường viền cong khép kín."),
            ("Hình nào có 4 cạnh BẰNG NHAU?", ["Hình vuông", "Hình tam giác", "Hình tròn", "Đoạn thẳng"], 0, "Hình vuông có 4 cạnh dài bằng nhau."),
            ("Hình tam giác có mấy cạnh?", ["3 cạnh", "4 cạnh", "2 cạnh", "5 cạnh"], 0, "Tam = ba -> 3 cạnh."),
            ("Cánh cửa lớp học thường có dạng hình gì?", ["Hình chữ nhật", "Hình tròn", "Hình tam giác", "Hình cầu"], 0, "Cánh cửa có 2 cạnh dài, 2 cạnh ngắn: hình chữ nhật."),
        ], [("Hình tam giác", "có 3 cạnh, 3 đỉnh"), ("Hình vuông", "có 4 cạnh bằng nhau"), ("Hình tròn", "giống mặt đồng hồ, bánh xe"), ("Hình chữ nhật", "giống quyển vở, bảng đen")],
           [("Hình tam giác có _________ cạnh.", "3", "3"), ("Hình vuông có _________ cạnh bằng nhau.", "4", "4"), ("Bánh xe đạp có dạng hình _________.", "tròn", "t"), ("Tờ giấy A4 có dạng hình _________.", "chữ nhật", "c")],
           [("3 cạnh / Hình tam giác / có / .", "Hình tam giác có 3 cạnh."), ("bằng nhau / Hình vuông / 4 cạnh / có / .", "Hình vuông có 4 cạnh bằng nhau.")],
           "Bé Mai xếp một ngôi nhà bằng 1 hình tam giác làm mái nhà và 1 hình vuông làm thân nhà.",
           [("Mái nhà của bé Mai là hình gì?", "Hình tam giác."), ("Thân nhà của bé Mai là hình gì?", "Hình vuông.")]),
        ("Tuần 12: Phép cộng trong phạm vi 10 & Bảng cộng cơ bản", [
            ("Kết quả của phép tính 6 + 3 là:", ["9", "8", "10", "7"], 0, "6 + 3 = 9."),
            ("Kết quả của phép tính 4 + 6 là:", ["10", "9", "8", "7"], 0, "4 + 6 = 10."),
            ("Số thích hợp điền vào chỗ chấm: 5 + ... = 8 là:", ["3", "2", "4", "5"], 0, "5 + 3 = 8."),
            ("Một số cộng với 0 thì kết quả bằng:", ["Chính số đó", "0", "1", "10"], 0, "a + 0 = a."),
        ], [("3 + 4 =", "7"), ("5 + 5 =", "10"), ("7 + 2 =", "9"), ("8 + 0 =", "8")],
           [("Kết quả của 4 + 5 là _________.", "9", "9"), ("Kết quả của 7 + 3 là _________.", "10", "1"), ("Kết quả của 6 + 0 là _________.", "6", "6"), ("Số điền vào chỗ chấm: 2 + _________ = 7.", "5", "5")],
           [("10 / bằng / 6 / cộng / 4 / .", "6 cộng 4 bằng 10."), ("9 / bằng / 5 / cộng / 4 / .", "5 cộng 4 bằng 9.")],
           "Trên cành cây có 5 chú chim đang đậu, lát sau có thêm 4 chú chim nữa bay đến.",
           [("Trên cành cây có tất cả bao nhiêu chú chim?", "9 chú chim (5 + 4 = 9)."), ("Phép tính đúng của bài toán là gì?", "5 + 4 = 9.")]),
        ("Tuần 15: Phép trừ trong phạm vi 10 & Mối quan hệ cộng – trừ", [
            ("Kết quả của phép tính 9 - 4 là:", ["5", "4", "6", "3"], 0, "9 - 4 = 5."),
            ("Kết quả của phép tính 10 - 6 là:", ["4", "5", "3", "6"], 0, "10 - 6 = 4."),
            ("Số thích hợp điền vào chỗ chấm: 8 - ... = 5 là:", ["3", "2", "4", "5"], 0, "8 - 3 = 5."),
            ("Kết quả của phép tính 7 - 7 bằng:", ["0", "7", "1", "14"], 0, "Hai số giống nhau trừ nhau bằng 0."),
        ], [("10 - 3 =", "7"), ("8 - 5 =", "3"), ("9 - 2 =", "7"), ("6 - 6 =", "0")],
           [("Kết quả của 10 - 4 là _________.", "6", "6"), ("Kết quả của 9 - 5 là _________.", "4", "4"), ("Kết quả của 8 - 0 là _________.", "8", "8"), ("Số điền vào chỗ chấm: 7 - _________ = 2.", "5", "5")],
           [("5 / bằng / 9 / trừ / 4 / .", "9 trừ 4 bằng 5."), ("0 / bằng / 6 / trừ / 6 / .", "6 trừ 6 bằng 0.")],
           "Mẹ mua 10 quả trứng gà, mẹ đã dùng 3 quả để rán cho cả nhà ăn sáng.",
           [("Mẹ còn lại bao nhiêu quả trứng gà?", "7 quả trứng (10 - 3 = 7)."), ("Viết phép tính tìm số trứng còn lại.", "10 - 3 = 7.")]),
        ("Tuần 19: Khối lập phương, Khối hộp chữ nhật & Luyện tập chung", [
            ("Con xúc xắc (xí ngầu) có dạng khối hình gì?", ["Khối lập phương", "Hình tròn", "Hình tam giác", "Hình chữ nhật"], 0, "Xúc xắc có 6 mặt đều là hình vuông: khối lập phương."),
            ("Hộp sữa tươi hoặc viên gạch có dạng hình gì?", ["Khối hộp chữ nhật", "Khối lập phương", "Hình tròn", "Hình tam giác"], 0, "Hộp sữa có dạng khối hộp chữ nhật."),
            ("Kết quả của phép tính 3 + 5 - 2 là:", ["6", "5", "7", "8"], 0, "3 + 5 = 8; 8 - 2 = 6."),
            ("So sánh: 4 + 4 ... 10 - 2. Dấu thích hợp là:", ["=", ">", "<", "+"], 0, "4 + 4 = 8 và 10 - 2 = 8."),
        ], [("Con xúc xắc, khối Rubik", "Khối lập phương"), ("Hộp bánh, hộp phấn, viên gạch", "Khối hộp chữ nhật"), ("6 + 3 - 4 =", "5"), ("10 - 5 + 2 =", "7")],
           [("Khối Rubik có dạng khối _________.", "lập phương", "l"), ("Hộp bút có dạng khối _________.", "hộp chữ nhật", "h"), ("Kết quả 9 - 3 + 2 là _________.", "8", "8"), ("Kết quả 4 + 5 - 6 là _________.", "3", "3")],
           [("lập phương / Khối Rubik / có dạng / khối / .", "Khối Rubik có dạng khối lập phương."), ("7 / bằng / 5 + 4 - 2 / .", "5 + 4 - 2 bằng 7.")],
           "Bé An có 4 khối lập phương màu xanh và 5 khối hộp chữ nhật màu đỏ để xếp tòa tháp.",
           [("Bé An có tất cả bao nhiêu khối hình?", "9 khối hình (4 + 5 = 9)."), ("Nếu bé cất đi 2 khối thì còn lại mấy khối?", "7 khối hình.")]),
        ("Tuần 23: Các số có hai chữ số (Chục và Đơn vị — Phạm vi 100)", [
            ("Số gồm 5 chục và 3 đơn vị viết là:", ["53", "35", "50", "30"], 0, "5 chục = 50; thêm 3 đơn vị = 53."),
            ("Trong số 74, chữ số 7 chỉ:", ["7 chục", "7 đơn vị", "4 chục", "70 chục"], 0, "Chữ số 7 ở hàng chục."),
            ("Số tròn chục nằm giữa 35 và 45 là:", ["40", "30", "50", "45"], 0, "40 là số tròn chục giữa 35 và 45."),
            ("Số bé nhất có HAI chữ số là:", ["10", "11", "99", "20"], 0, "10 là số bé nhất có hai chữ số."),
        ], [("6 chục và 2 đơn vị", "62"), ("8 chục và 0 đơn vị", "80"), ("Số liền sau 49", "50"), ("Số lớn nhất có 2 chữ số", "99")],
           [("Số gồm 3 chục và 8 đơn vị là _________.", "38", "3"), ("Số liền sau số 69 là _________.", "70", "7"), ("Số bé nhất có hai chữ số là _________.", "10", "1"), ("Số 45 gồm 4 chục và _________ đơn vị.", "5", "5")],
           [("4 chục / Số 42 / và 2 đơn vị / gồm / .", "Số 42 gồm 4 chục và 2 đơn vị."), ("99 / là / Số lớn nhất / có hai chữ số / .", "Số lớn nhất có hai chữ số là 99.")],
           "Cô giáo chia 3 bó que tính, mỗi bó có 1 chục que tính và thêm 6 que tính rời.",
           [("Cô giáo có tất cả bao nhiêu que tính?", "36 que tính."), ("Số 36 gồm mấy chục và mấy đơn vị?", "3 chục và 6 đơn vị.")]),
        ("Tuần 27: Phép cộng không nhớ trong phạm vi 100", [
            ("Kết quả của phép tính 34 + 25 là:", ["59", "58", "69", "49"], 0, "34 + 25 = 59."),
            ("Kết quả của phép tính 40 + 35 là:", ["75", "65", "85", "70"], 0, "40 + 35 = 75."),
            ("Kết quả của phép tính 62 + 17 là:", ["79", "78", "89", "69"], 0, "62 + 17 = 79."),
            ("Lan gấp được 22 ngôi sao, Mai gấp được 15 ngôi sao. Cả hai bạn gấp được:", ["37 ngôi sao", "36 ngôi sao", "27 ngôi sao", "47 ngôi sao"], 0, "22 + 15 = 37."),
        ], [("21 + 14 =", "35"), ("50 + 28 =", "78"), ("33 + 45 =", "78"), ("12 + 76 =", "88")],
           [("Kết quả của 42 + 36 là _________.", "78", "7"), ("Kết quả của 51 + 24 là _________.", "75", "7"), ("Kết quả của 30 + 60 là _________.", "90", "9"), ("Kết quả của 15 + 43 là _________.", "58", "5")],
           [("79 / bằng / 45 / cộng / 34 / .", "45 cộng 34 bằng 79."), ("80 / bằng / 50 / cộng / 30 / .", "50 cộng 30 bằng 80.")],
           "Thùng thứ nhất đựng 32 quả cam, thùng thứ hai đựng 26 quả cam.",
           [("Cả hai thùng đựng tất cả bao nhiêu quả cam?", "58 quả cam (32 + 26 = 58)."), ("Viết phép tính đúng.", "32 + 26 = 58.")]),
        ("Tuần 30: Phép trừ không nhớ trong phạm vi 100", [
            ("Kết quả của phép tính 78 - 35 là:", ["43", "42", "53", "33"], 0, "78 - 35 = 43."),
            ("Kết quả của phép tính 96 - 42 là:", ["54", "44", "52", "64"], 0, "96 - 42 = 54."),
            ("Kết quả của phép tính 80 - 50 là:", ["30", "40", "20", "35"], 0, "80 - 50 = 30."),
            ("Cửa hàng có 65 quả bóng bay, đã bán đi 23 quả. Còn lại:", ["42 quả bóng", "43 quả bóng", "32 quả bóng", "88 quả bóng"], 0, "65 - 23 = 42."),
        ], [("67 - 24 =", "43"), ("89 - 52 =", "37"), ("90 - 30 =", "60"), ("58 - 18 =", "40")],
           [("Kết quả của 76 - 24 là _________.", "52", "5"), ("Kết quả của 85 - 41 là _________.", "44", "4"), ("Kết quả của 99 - 55 là _________.", "44", "4"), ("Kết quả của 60 - 20 là _________.", "40", "4")],
           [("42 / bằng / 65 / trừ / 23 / .", "65 trừ 23 bằng 42."), ("50 / bằng / 80 / trừ / 30 / .", "80 trừ 30 bằng 50.")],
           "Trên giá sách có 48 quyển truyện tranh. Các bạn học sinh đã mượn đi 16 quyển.",
           [("Trên giá sách còn lại bao nhiêu quyển truyện?", "32 quyển truyện (48 - 16 = 32)."), ("Viết phép tính đúng.", "48 - 16 = 32.")]),
        ("Tuần 33: Độ dài xăng-ti-mét (cm), Xem giờ đúng & Lịch tuần lễ", [
            ("Đơn vị đo độ dài học ở Lớp 1 viết tắt là:", ["cm (xăng-ti-mét)", "kg", "lít", "giờ"], 0, "Xăng-ti-mét viết tắt là cm."),
            ("Đoạn thẳng AB dài 12 cm, đoạn thẳng BC dài 6 cm. Cả hai đoạn dài:", ["18 cm", "6 cm", "16 cm", "20 cm"], 0, "12 + 6 = 18 cm."),
            ("Hôm nay là Thứ Tư, vậy ngày mai là:", ["Thứ Năm", "Thứ Ba", "Thứ Sáu", "Thứ Hai"], 0, "Sau Thứ Tư là Thứ Năm."),
            ("Kim ngắn chỉ số 7, kim dài chỉ số 12. Đồng hồ chỉ:", ["7 giờ đúng", "12 giờ đúng", "6 giờ đúng", "8 giờ đúng"], 0, "Kim dài chỉ số 12 là giờ đúng."),
        ], [("1 tuần lễ", "7 ngày"), ("Kim dài chỉ số 12", "giờ đúng"), ("Hôm qua của Thứ Năm", "Thứ Tư"), ("15 cm + 20 cm", "35 cm")],
           [("Một tuần lễ có _________ ngày.", "7", "7"), ("Hôm nay là Thứ Hai, ngày mai là Thứ _________.", "Ba", "B"), ("25 cm - 10 cm = _________ cm.", "15", "1"), ("Kim ngắn chỉ số 9, kim dài chỉ số 12 là _________ giờ.", "9", "9")],
           [("7 ngày / Một tuần lễ / có / .", "Một tuần lễ có 7 ngày."), ("30 cm / bằng / 18 cm + 12 cm / .", "18 cm + 12 cm bằng 30 cm.")],
           "Mỗi sáng, bé Minh thức dậy lúc 6 giờ đúng và đi học lúc 7 giờ đúng từ Thứ Hai đến Thứ Sáu.",
           [("Bé Minh thức dậy lúc mấy giờ?", "6 giờ đúng."), ("Mỗi tuần bé Minh đi học mấy ngày?", "5 ngày (từ Thứ Hai đến Thứ Sáu).")]) ,
    ]
    return _pack(MATH_PRI, "Toán 1", "math", rows)


def _grade1_vi() -> dict:
    rows = [
        ("Tuần 2: Làm quen nguyên âm a, o, ô, ơ, e, ê & Dấu thanh", [
            ("Tiếng 'bà' có thanh gì?", ["Thanh huyền", "Thanh sắc", "Thanh hỏi", "Thanh ngã"], 0, "Dấu huyền trên chữ a."),
            ("Tiếng 'cá' có thanh gì?", ["Thanh sắc", "Thanh huyền", "Thanh nặng", "Thanh hỏi"], 0, "Dấu sắc trên chữ a."),
            ("Trong các tiếng sau, tiếng nào có âm 'ô'?", ["cô", "ca", "co", "cơ"], 0, "'Cô' chứa nguyên âm ô."),
            ("Tiếng 'bể' có thanh gì?", ["Thanh hỏi", "Thanh ngã", "Thanh sắc", "Thanh nặng"], 0, "'Bể' mang dấu hỏi."),
        ], [("bà", "thanh huyền"), ("cá", "thanh sắc"), ("cỏ", "thanh hỏi"), ("cọ", "thanh nặng")],
           [("Tiếng 'bố' mang thanh _________.", "sắc", "s"), ("Tiếng 'mẹ' mang thanh _________.", "nặng", "n"), ("Tiếng 'vở' mang thanh _________.", "hỏi", "h"), ("Tiếng 'gỗ' mang thanh _________.", "ngã", "n")],
           [("bế / Mẹ / bé / .", "Mẹ bế bé."), ("cá / Bố / câu / .", "Bố câu cá.")],
           "Bà cho bé quả na chín. Bé khoanh tay nói cảm ơn bà.",
           [("Bà cho bé quả gì?", "Quả na chín."), ("Bé làm gì khi nhận quả từ bà?", "Bé khoanh tay nói cảm ơn bà.")]),
        ("Tuần 5: Âm đầu b, c, d, đ, h, l, m, n & Ghép tiếng đơn giản", [
            ("Từ nào dưới đây viết ĐÚNG chính tả?", ["lá cờ", "ná cờ", "lá cò", "lã cờ"], 0, "Viết đúng là 'lá cờ'."),
            ("Tiếng 'mẹ' có âm đầu là gì?", ["m", "e", "n", "b"], 0, "Âm đầu là m, vần là e."),
            ("Từ nào chỉ con vật biết bay?", ["chim sẻ", "con cá", "con rùa", "con mèo"], 0, "Chim sẻ biết bay."),
            ("Trong câu 'Bố đi làm', tiếng có âm đầu 'đ' là:", ["đi", "bố", "làm", "không có"], 0, "Tiếng 'đi' có âm đầu đ."),
        ], [("lá cờ", "màu đỏ sao vàng"), ("con bò", "ăn cỏ ngoài đồng"), ("cá mè", "bơi dưới ao"), ("hoa lan", "nở thơm ngát")],
           [("Điền l hoặc n: Quả _________ chín ngọt.", "na", "n"), ("Điền d hoặc đ: Cánh _________ xanh.", "đồng", "đ"), ("Điền m hoặc n: Con _________ bắt chuột.", "mèo", "m"), ("Bé rất yêu quý bố _________.", "mẹ", "m")],
           [("đỏ / Lá cờ / thắm / .", "Lá cờ đỏ thắm."), ("bơi / Đàn cá / dưới ao / .", "Đàn cá bơi dưới ao.")],
           "Nhà bà có vườn na và giàn mướp xanh mát. Hè về, bé thích theo bà ra vườn hái quả.",
           [("Vườn nhà bà trồng những cây gì?", "Cây na và giàn mướp."), ("Mùa hè bé thích làm gì cùng bà?", "Theo bà ra vườn hái quả.")]),
        ("Tuần 8: Quy tắc g/gh, ng/ngh & Âm ghép ch, tr, kh, nh, ph, th", [
            ("Điền g hay gh: 'con ...à mái'?", ["gà", "ghà", "gàh", "ghả"], 0, "Trước a, o, ô, ơ, u, ư dùng 'g'."),
            ("Điền ng hay ngh: 'lắng ...e'?", ["nghe", "nge", "ngê", "ngẽ"], 0, "Trước e, ê, i dùng 'ngh'."),
            ("Từ nào có âm đầu 'ch'?", ["chú chim", "con trâu", "trăng tròn", "tre xanh"], 0, "'Chú chim' có âm đầu ch."),
            ("Từ nào viết ĐÚNG chính tả?", ["ghi nhớ", "gi nhớ", "gì nhớ", "ghì nhớ"], 0, "gh đứng trước i -> ghi nhớ."),
        ], [("gh đứng trước", "e, ê, i (ghế, ghi)"), ("ngh đứng trước", "e, ê, i (nghe, nghĩ)"), ("k đứng trước", "e, ê, i (kẻ, kiến)"), ("c, g, ng đứng trước", "a, o, ô, ơ, u, ư")],
           [("Điền g hoặc gh: Cái _________ gỗ.", "ghế", "g"), ("Điền ng hoặc ngh: Củ _________ vàng.", "nghệ", "n"), ("Điền c hoặc k: Con _________ đang tha mồi.", "kiến", "k"), ("Điền ch hoặc tr: Bầu _________ trong xanh.", "trời", "t")],
           [("nghe / Bé / kể chuyện / bà / .", "Bé nghe bà kể chuyện."), ("ghế / Em / ngay ngắn / ngồi / trên / .", "Em ngồi ngay ngắn trên ghế.")],
           "Chiều thứ Bảy, cả nhà quây quần bên mâm cơm ấm cúng. Bé kể cho ông bà nghe chuyện vui ở trường.",
           [("Chiều thứ Bảy cả nhà làm gì?", "Quây quần bên mâm cơm ấm cúng."), ("Bé kể cho ông bà nghe điều gì?", "Chuyện vui ở trường.")]),
        ("Tuần 13: Vần có âm cuối n, t, m, p (an, at, am, ap, ân, ât)", [
            ("Tiếng 'bàn' có vần gì?", ["an", "at", "am", "ap"], 0, "b + an + huyền = bàn."),
            ("Từ nào có tiếng chứa vần 'ât'?", ["mặt đất", "bàn học", "cam sành", "xe đạp"], 0, "Đất = đ + ât + sắc."),
            ("Từ nào viết ĐÚNG chính tả?", ["cẩn thận", "cẩn thặn", "cẫn thận", "cần thận"], 0, "Viết đúng là 'cẩn thận'."),
            ("Trong câu 'Bé tập hát', tiếng có vần 'âp' là:", ["tập", "bé", "hát", "không có"], 0, "t + âp + nặng = tập."),
        ], [("vần an", "cái bàn, bạn thân"), ("vần at", "ca hát, bãi cát"), ("vần am", "quả cam, chăm làm"), ("vần ap", "xe đạp, tháp rùa")],
           [("Em đi _________ bằng xe đạp.", "học", "h"), ("Bố mua cho em quả _________ ngọt.", "cam", "c"), ("Trên sân khấu, các bạn đang ca _________.", "hát", "h"), ("Học sinh cần làm bài thật cẩn _________.", "thận", "t")],
           [("rất / Bạn Lan / hay / hát / .", "Bạn Lan hát rất hay."), ("sạch đẹp / Bàn học / gọn gàng / của em / .", "Bàn học của em gọn gàng sạch đẹp.")],
           "Mặt trời vừa lên, các bạn nhỏ đã có mặt ở sân trường. Bạn nào cũng mặc đồng phục gọn gàng, sạch sẽ.",
           [("Các bạn nhỏ có mặt ở sân trường khi nào?", "Khi mặt trời vừa lên."), ("Trang phục của các bạn như thế nào?", "Gọn gàng, sạch sẽ.")]),
        ("Tuần 16: Vần có âm cuối ng, c, nh, ch (ang, ac, anh, ach)", [
            ("Tiếng 'sách' chứa vần gì?", ["ach", "anh", "ac", "ang"], 0, "s + ach + sắc = sách."),
            ("Từ nào có tiếng chứa vần 'anh'?", ["cành chanh", "bông hồng", "con công", "đồng hồ"], 0, "Cành, chanh đều có vần anh."),
            ("Từ nào viết ĐÚNG chính tả?", ["sạch sẽ", "sạch sẻ", "xạch sẽ", "xạch sẻ"], 0, "Viết đúng là 'sạch sẽ'."),
            ("Đồ vật nào dùng để đọc mỗi ngày?", ["quyển sách", "cái chổi", "đôi dép", "cái nồi"], 0, "Quyển sách dùng để đọc."),
        ], [("vần ang", "ánh sáng, làng quê"), ("vần anh", "bầu trời xanh, bánh chưng"), ("vần ach", "quyển sách, sạch sẽ"), ("vần ông", "bông hồng, dòng sông")],
           [("Bé rất thích đọc quyển _________ hay.", "sách", "s"), ("Bầu trời mùa thu _________ ngắt.", "xanh", "x"), ("Ánh nắng _________ rực rỡ.", "vàng", "v"), ("Nhà cửa luôn được quét dọn sạch _________.", "sẽ", "s")],
           [("giữ gìn / Em / sách vở / sạch đẹp / .", "Em giữ gìn sách vở sạch đẹp."), ("xanh / Dòng sông / chảy / hiền hòa / .", "Dòng sông xanh chảy hiền hòa.")],
           "Trong thư viện trường có rất nhiều sách truyện tranh hay. Giờ ra chơi, Lan và Minh thường vào đọc sách rất chăm chú.",
           [("Thư viện trường có gì?", "Rất nhiều sách truyện tranh hay."), ("Lan và Minh thường vào thư viện lúc nào?", "Vào giờ ra chơi.")]),
        ("Tuần 21: Vần có âm đệm u/o (oa, oe, uy, uân, uyên)", [
            ("Từ nào chứa vần 'oa'?", ["bông hoa", "cây tre", "quả cam", "bút mực"], 0, "Hoa = h + oa."),
            ("Từ nào chứa vần 'uân'?", ["mùa xuân", "mùa thu", "mùa hè", "mùa đông"], 0, "Xuân = x + uân."),
            ("Từ nào viết ĐÚNG chính tả?", ["khỏe mạnh", "khẻo mạnh", "khỏe mạh", "khõe mạnh"], 0, "Viết đúng là 'khỏe mạnh'."),
            ("Trong câu 'Chim oanh hót líu lo', tiếng có vần 'oanh' là:", ["oanh", "chim", "hót", "líu"], 0, "Tiếng 'oanh' có vần oanh."),
        ], [("vần oa", "bông hoa, họa sĩ"), ("vần oe", "khỏe mạnh, chim chích chòe"), ("vần uân", "mùa xuân, tuần lễ"), ("vần uyên", "con thuyền, kể chuyện")],
           [("Mùa _________ về trăm hoa đua nở.", "xuân", "x"), ("Tập thể dục giúp em luôn _________ mạnh.", "khỏe", "k"), ("Con _________ lướt nhẹ trên mặt sông.", "thuyền", "t"), ("Bé thích nghe bà kể _________ cổ tích.", "chuyện", "c")],
           [("nở rộ / Hoa đào / vào / mùa xuân / .", "Hoa đào nở rộ vào mùa xuân."), ("rất / Em / vẽ tranh / thích / .", "Em rất thích vẽ tranh.")],
           "Mùa xuân đến, hoa đào hồng thắm nở rực rỡ khắp sân vườn. Đàn chim én bay lượn ríu rít báo hiệu năm mới đã về.",
           [("Loài hoa nào nở vào mùa xuân trong đoạn văn?", "Hoa đào hồng thắm."), ("Loài chim nào báo hiệu năm mới về?", "Đàn chim én.")]),
        ("Tuần 24: Luyện đọc hiểu & Mở rộng vốn từ Gia đình", [
            ("Từ nào chỉ người thân trong gia đình?", ["ông bà", "cái bảng", "xe buýt", "bông hoa"], 0, "Ông bà là người thân."),
            ("Khi nhận quà từ người lớn, bé nên làm gì?", ["Đưa hai tay nhận và nói lời cảm ơn", "Cầm một tay rồi chạy đi", "Không nói gì", "Bỏ xuống đất"], 0, "Lễ phép nhận bằng hai tay và cảm ơn."),
            ("Từ nào viết ĐÚNG chính tả?", ["yêu thương", "iêu thương", "yêu thươg", "iu thương"], 0, "Viết đúng là 'yêu thương'."),
            ("Câu nào thể hiện tình cảm yêu thương gia đình?", ["Em luôn giúp đỡ mẹ quét nhà.", "Em vứt đồ chơi bừa bãi.", "Em không nghe lời bố.", "Em hay cãi nhau với em."], 0, "Giúp đỡ mẹ thể hiện lòng hiếu thảo."),
        ], [("ông bà", "yêu quý, kể chuyện cho cháu"), ("bố mẹ", "chăm sóc, nuôi dạy con"), ("anh chị em", "hòa thuận, nhường nhịn nhau"), ("lễ phép", "chào hỏi, cảm ơn, xin lỗi")],
           [("Em luôn biết _________ đỡ bố mẹ việc nhà.", "giúp", "g"), ("Khi mắc lỗi, em mạnh dạn nói lời xin _________.", "lỗi", "l"), ("Cả nhà em sống rất _________ thuận.", "hòa", "h"), ("Em rất yêu quý ông _________ và bố mẹ.", "bà", "b")],
           [("yêu thương / Cả nhà / nhau / rất / .", "Cả nhà rất yêu thương nhau."), ("giúp mẹ / Em / quét nhà / sạch sẽ / .", "Em giúp mẹ quét nhà sạch sẽ.")],
           "Buổi tối, sau khi làm xong bài tập, bé Hà giúp mẹ gấp quần áo và sắp xếp lại góc học tập gọn gàng. Mẹ xoa đầu khen Hà thật ngoan.",
           [("Bé Hà đã giúp mẹ làm những việc gì?", "Gấp quần áo và sắp xếp góc học tập gọn gàng."), ("Thái độ của mẹ khi thấy Hà chăm ngoan như thế nào?", "Mẹ xoa đầu khen Hà thật ngoan.")]),
        ("Tuần 28: Mở rộng vốn từ Trường học & Thầy cô bạn bè", [
            ("Ai là người dạy dỗ chúng em ở trường?", ["Thầy cô giáo", "Bác thợ mộc", "Chú lái tàu", "Bác nông dân"], 0, "Thầy cô giáo dạy dỗ học sinh."),
            ("Khi gặp thầy cô ở sân trường, em cần làm gì?", ["Khoanh tay lễ phép chào thầy cô", "Quay mặt đi chỗ khác", "Chạy thật nhanh qua", "Đứng im không nói"], 0, "Học sinh cần lễ phép chào hỏi thầy cô."),
            ("Từ nào chỉ đồ dùng học tập?", ["thước kẻ", "cái chảo", "chiếc gối", "cái xô"], 0, "Thước kẻ là đồ dùng học tập."),
            ("Ở lớp, chúng em cần đối xử với bạn bè thế nào?", ["Đoàn kết, giúp đỡ nhau cùng tiến bộ", "Trêu chọc bạn", "Không cho bạn mượn bút", "Gây ồn ào"], 0, "Cần đoàn kết và giúp đỡ bạn."),
        ], [("cô giáo", "ân cần giảng bài"), ("bạn bè", "đoàn kết, cùng nhau học tập"), ("sân trường", "rộng rãi, rợp bóng cây xanh"), ("thư viện", "nơi đọc sách và mượn truyện")],
           [("Ở trường, em luôn _________ nghe cô giáo giảng bài.", "chăm chú", "c"), ("Chúng em giữ gìn lớp học luôn _________ đẹp.", "sạch", "s"), ("Bạn Nam giúp bạn Minh giải bài _________ khó.", "toán", "t"), ("Tiếng _________ trường vang lên báo giờ vào lớp.", "trống", "t")],
           [("kính yêu / Em / thầy cô / rất / giáo / .", "Em rất kính yêu thầy cô giáo."), ("cùng nhau / Các bạn / vui chơi / trên sân trường / .", "Các bạn cùng nhau vui chơi trên sân trường.")],
           "Cô giáo lớp 1A rất hiền và luôn ân cần cầm tay nắn nót từng nét chữ cho chúng em. Ai cũng yêu quý cô và cố gắng viết chữ thật đẹp.",
           [("Cô giáo lớp 1A hướng dẫn học sinh điều gì?", "Cầm tay nắn nót từng nét chữ cho học sinh."), ("Các bạn học sinh thể hiện tình cảm với cô bằng cách nào?", "Cố gắng viết chữ thật đẹp.")]),
        ("Tuần 31: Thiên nhiên, Bốn mùa & Bảo vệ môi trường", [
            ("Hành động nào giúp bảo vệ môi trường?", ["Bỏ rác đúng nơi quy định và trồng cây xanh", "Vứt rác ra sân trường", "Bẻ cành hái hoa công viên", "Để nước chảy lãng phí"], 0, "Bỏ rác đúng nơi và trồng cây bảo vệ môi trường."),
            ("Cây xanh mang lại lợi ích gì cho con người?", ["Cho bóng mát, không khí trong lành và quả ngọt", "Làm bẩn đường phố", "Gây ồn ào", "Không có ích gì"], 0, "Cây xanh giúp điều hòa không khí và cho bóng mát."),
            ("Từ nào chỉ hiện tượng thiên nhiên?", ["mưa rào", "cái cặp", "bàn học", "bút màu"], 0, "Mưa rào là hiện tượng thiên nhiên."),
            ("Tiếng 'gió' viết đúng âm đầu là:", ["gi", "d", "r", "tr"], 0, "Viết đúng là 'gió'."),
        ], [("Mùa hè", "nắng vàng, hoa phượng đỏ"), ("Mùa thu", "trời mát, lá vàng rơi"), ("Trồng cây xanh", "giúp không khí trong lành"), ("Tiết kiệm nước", "tắt vòi ngay sau khi rửa tay")],
           [("Chúng em không vứt _________ bừa bãi ra đường.", "rác", "r"), ("Tưới _________ cho cây mỗi sáng giúp cây mau lớn.", "nước", "n"), ("Bầu trời sau cơn _________ thật trong xanh.", "mưa", "m"), ("Cầu vồng có _________ màu rực rỡ.", "bảy", "b")],
           [("bỏ rác / Hãy / quy định / đúng nơi / .", "Hãy bỏ rác đúng nơi quy định."), ("cho / Cây xanh / bóng mát / chúng em / .", "Cây xanh cho chúng em bóng mát.")],
           "Chiều thứ Sáu, lớp 1B cùng nhau nhặt lá khô và tưới nước cho bồn hoa trước lớp. Nhờ vậy, góc sân trường lúc nào cũng xanh mát và sạch đẹp.",
           [("Lớp 1B đã làm gì vào chiều thứ Sáu?", "Nhặt lá khô và tưới nước cho bồn hoa trước lớp."), ("Kết quả của việc làm đó là gì?", "Góc sân trường lúc nào cũng xanh mát và sạch đẹp.")]),
        ("Tuần 34: Ôn tập tổng hợp cuối năm Lớp 1 (Đọc hiểu & Đặt câu)", [
            ("Từ nào dưới đây viết ĐÚNG chính tả?", ["rèn luyện", "dèn luyện", "rèn luyên", "gièn luyện"], 0, "Viết đúng là 'rèn luyện'."),
            ("Câu nào dưới đây có đủ ý và đúng chính tả?", ["Em đã hoàn thành chương trình lớp 1.", "Em đã hoàn thành lớp.", "chương trình lớp 1 em.", "em đi học lớp 1"], 0, "Đầu câu viết hoa, cuối câu có dấu chấm, đủ ý."),
            ("Từ trái nghĩa với 'chăm chỉ' là:", ["lười biếng", "ngoan ngoãn", "thật thà", "vui vẻ"], 0, "Chăm chỉ trái nghĩa lười biếng."),
            ("Khi viết tên riêng của người, em cần nhớ quy tắc gì?", ["Viết hoa chữ cái đầu mỗi tiếng", "Viết thường tất cả", "Không cần bỏ dấu", "Viết liền không cách"], 0, "Tên riêng phải viết hoa chữ cái đầu mỗi tiếng."),
        ], [("Đầu câu", "phải viết hoa chữ cái đầu"), ("Cuối câu kể", "đặt dấu chấm (.)"), ("Cuối câu hỏi", "đặt dấu chấm hỏi (?)"), ("Tên riêng", "viết hoa chữ cái đầu mỗi tiếng")],
           [("Đầu câu văn ta phải viết _________.", "hoa", "h"), ("Cuối câu hỏi ta dùng dấu _________ hỏi.", "chấm", "c"), ("Nghỉ hè, em được bố mẹ cho về thăm _________ nội.", "quê", "q"), ("Em hứa sẽ luôn chăm ngoan, học _________.", "giỏi", "g")],
           [("chuẩn bị / Em / lên / lớp 2 / rất vui / .", "Em rất vui chuẩn bị lên lớp 2."), ("kì nghỉ hè / Chúc / thật vui vẻ / các bạn / .", "Chúc các bạn kì nghỉ hè thật vui vẻ.")],
           "Vậy là một năm học lớp 1 đã trôi qua thật nhanh. Từ chỗ còn bỡ ngỡ cầm bút, nay bé đã đọc trôi chảy những câu chuyện hay và tự làm được nhiều bài toán thú vị.",
           [("Sau một năm học lớp 1, bé đã làm được những gì?", "Đọc trôi chảy các câu chuyện hay và tự làm được nhiều bài toán thú vị."), ("Tâm trạng của bé khi kết thúc năm học lớp 1 như thế nào?", "Tự hào và vui vẻ vì đã trưởng thành hơn rất nhiều.")]),
    ]
    return _pack(VI_PRI, "Tiếng Việt 1", "book", rows)


def seed_grade1_full() -> int:
    combined = {}
    combined.update(_grade1_math())
    combined.update(_grade1_vi())

    out_json = ROOT / "data" / "official_exams" / "grade1_full_packs.json"
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(combined, ensure_ascii=False, indent=2), encoding="utf-8")

    count = 0
    for key, pool in combined.items():
        book, lv, unit = key.split("|", 2)
        db_writer.upsert_unit(book, int(lv), unit, pool, source="grade1_full_2026_v1", backup=False)
        count += 1
    db_router.invalidate_cache()
    return count


if __name__ == "__main__":
    n = seed_grade1_full()
    print(f"SEEDED_GRADE1_OK: {n} units")
