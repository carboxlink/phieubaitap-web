"""Bổ sung & chuẩn hóa bộ chuyên đề 2026–2027 (TT 89/2026, QĐ 3588, CV 7991) vào `data/curriculum_2026/`."""
import json
from pathlib import Path

DIR = Path(__file__).resolve().parent.parent / "data" / "curriculum_2026"
PRE_B = "Hành Trang Tiền Tiểu Học (Chuẩn Bị Vào Lớp 1)"
MATH_S = "Toán THCS & Ôn Thi Vào Lớp 10 (Lớp 6 – Lớp 9)"
KHTN_S = "Khoa Học Tự Nhiên THCS GDPT 2018 (Lớp 6 – Lớp 9)"
EN_GS = "Global Success"


def _mk(book: str, grade: int, uname: str, tips: list, matches: list, mcqs: list, fills: list, scrams: list, ptitle: str, ptxt: str, pqs: list, img: str = "book") -> tuple:
    pool = {
        "tracing_pool": [{"word": w, "phonetic": ph, "meaning_vi": m, "image_keyword": img} for w, ph, m in tips],
        "matching_pool": [{"q": q, "a": a} for q, a in matches],
        "mcq_pool": [{"question_stem": s, "options": o, "correct_option_index": c, "explanation_vi": e} for s, o, c, e in mcqs],
        "fill_pool": [{"sentence_with_blank": s, "correct_word": w, "first_letter_hint": h} for s, w, h in fills],
        "scramble_pool": [{"scrambled_text": sc, "correct_sentence": cs} for sc, cs in scrams],
        "reading_pool": [{"passage_title": ptitle, "passage_text": ptxt, "questions": [{"id": i + 1, "question": q, "answer": a} for i, (q, a) in enumerate(pqs)]}],
    }
    return f"{book}|{grade}|{uname}", pool


def _upd(fname: str, items: list) -> None:
    p = DIR / fname
    data = json.loads(p.read_text(encoding="utf-8"))
    for k, v in items:
        data[k] = v
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"ENRICHED: {fname:<28} -> {len(data)} units")


def main() -> None:
    pre_items = [
        _mk(PRE_B, 0, "Chuyên đề 5: Làm quen chữ cái (Chữ nét tròn, nét móc & Âm vần đầu)",
            [("Chữ o, ô, ơ", "", "Nhóm chữ có nét cong kín"), ("Chữ a, ă, â", "", "Nét cong kín kèm nét móc ngược"), ("Dấu sắc (´)", "", "Đọc đi lên như tiếng 'cá'"), ("Dấu huyền (`)", "", "Đọc đi xuống như tiếng 'bà'")],
            [("Chữ a", "cái ca, quả na"), ("Chữ b", "con bò, bà ngoại"), ("Chữ c", "con cá, cái cốc"), ("Chữ m", "mẹ hiền, con mèo")],
            [("Chữ cái nào có hình dáng tròn như quả bóng?", ["Chữ o", "Chữ l", "Chữ t", "Chữ i"], 0, "Chữ o có nét cong kín tròn."),
             ("Tiếng 'bà' mang dấu thanh gì?", ["Dấu huyền", "Dấu sắc", "Dấu hỏi", "Dấu nặng"], 0, "Dấu huyền đặt trên chữ a."),
             ("Trong từ 'quả cam', tiếng nào bắt đầu bằng chữ c?", ["cam", "quả", "không có", "cả hai"], 0, "Tiếng 'cam' bắt đầu bằng c."),
             ("Chữ nào có thêm chiếc mũ nhọn ở trên?", ["Chữ â", "Chữ a", "Chữ e", "Chữ u"], 0, "Chữ â có dấu mũ ở trên.")],
            [("Chữ ô có nét cong kín và dấu _________ ở trên.", "mũ", "m"), ("Con _________ kêu meo meo.", "mèo", "m"), ("Quả _________ có màu đỏ.", "táo", "t"), ("Bé chào _________ mỗi sáng.", "bà", "b")],
            [("bà / Bé / chào / .", "Bé chào bà."), ("ăn / Mèo / cá / .", "Mèo ăn cá.")],
            "Làm quen chữ cái cùng bé", "Sáng chủ nhật, bé Na cầm bút chì tập tô chữ o, chữ a và đánh vần cùng bà ngoại.",
            [("Bé Na tập tô những chữ cái nào?", "Chữ o và chữ a."), ("Bé Na đánh vần cùng ai?", "Cùng bà ngoại.")]),
        _mk(PRE_B, 0, "Chuyên đề 6: Tập đếm 1–10 & Tách gộp số chuẩn bị vào Lớp 1",
            [("Số 5", "", "Bằng số ngón trên một bàn tay"), ("Số 10", "", "Bằng số ngón của cả hai bàn tay"), ("Gộp 2 và 3", "", "Được 5"), ("Tách 6 gồm", "", "Gồm 4 và 2 (hoặc 3 và 3)")],
            [("Một bàn tay có", "5 ngón tay"), ("Hai bàn tay có", "10 ngón tay"), ("Con gà có", "2 chân"), ("Con mèo có", "4 chân")],
            [("Bé có 3 quả bóng, thêm 2 quả bóng nữa. Bé có tất cả:", ["5 quả bóng", "4 quả bóng", "6 quả bóng", "1 quả bóng"], 0, "3 gộp 2 được 5."),
             ("Số liền sau của số 7 khi đếm 1 đến 10 là:", ["8", "6", "9", "5"], 0, "6, 7, 8."),
             ("Trong các số 4, 9, 2, 6, số lớn nhất là:", ["9", "6", "4", "2"], 0, "9 lớn nhất."),
             ("Có 6 cái kẹo, tách 4 cái cho bạn. Còn lại mấy cái?", ["2 cái kẹo", "3 cái kẹo", "4 cái kẹo", "1 cái kẹo"], 0, "6 tách 4 còn 2.")],
            [("Một tuần lễ bé nghỉ thứ Bảy và Chủ _________.", "Nhật", "N"), ("Hai bàn tay có tất cả _________ ngón tay.", "10", "1"), ("Số đứng giữa 4 và 6 là số _________.", "5", "5"), ("Gộp 4 và 3 ta được số _________.", "7", "7")],
            [("có / Bàn tay / năm ngón / .", "Bàn tay có năm ngón."), ("tròn / Mặt trời / xoe / .", "Mặt trời tròn xoe.")],
            "Đếm quả trong giỏ", "Trên bàn có 4 quả táo đỏ và 5 quả chuối vàng. Bé giúp mẹ đếm số quả vào giỏ.",
            [("Có mấy quả táo đỏ trên bàn?", "4 quả táo đỏ."), ("Có tất cả bao nhiêu quả táo và chuối?", "9 quả.")], "math"),
        _mk(PRE_B, 0, "Chuyên đề 7: Hình khối (Vuông, Tròn, Tam giác, Chữ nhật) & Màu sắc",
            [("Hình tròn", "", "Không có góc nhọn, lăn được"), ("Hình vuông", "", "Có 4 cạnh dài bằng nhau"), ("Hình tam giác", "", "Có 3 cạnh giống mái nhà"), ("3 màu cơ bản", "", "Đỏ, vàng, xanh dương")],
            [("Mặt đồng hồ treo tường", "Hình tròn"), ("Mái ngói chữ A", "Hình tam giác"), ("Chiếc khăn tay", "Hình vuông"), ("Trang vở ô ly", "Hình chữ nhật")],
            [("Hình nào có 3 cạnh nhọn?", ["Hình tam giác", "Hình tròn", "Hình vuông", "Hình bầu dục"], 0, "Tam giác có 3 cạnh."),
             ("Quả dưa hấu chín ruột thường có màu gì?", ["Màu đỏ", "Màu tím", "Màu xanh dương", "Màu đen"], 0, "Ruột dưa hấu màu đỏ."),
             ("Pha màu đỏ với màu vàng ta được màu gì?", ["Màu cam", "Màu xanh lá", "Màu đen", "Màu trắng"], 0, "Đỏ + vàng = cam."),
             ("Lá cây xanh tươi thường có màu gì?", ["Màu xanh lá", "Màu hồng", "Màu nâu", "Màu cam"], 0, "Lá cây màu xanh lá.")],
            [("Hình vuông có bốn _________ bằng nhau.", "cạnh", "c"), ("Ông mặt trời tỏa nắng màu _________.", "vàng", "v"), ("Bầu trời ban ngày có màu _________ dương.", "xanh", "x"), ("Bánh xe đạp có dạng hình _________.", "tròn", "t")],
            [("có / Lá cây / xanh lá / màu / .", "Lá cây có màu xanh lá."), ("ba cạnh / có / Hình tam giác / .", "Hình tam giác có ba cạnh.")],
            "Xếp hình khối màu", "Bé Bi dùng khối tam giác màu đỏ làm mái nhà và khối vuông màu vàng làm bức tường.",
            [("Bé Bi dùng hình gì làm mái nhà?", "Hình tam giác màu đỏ."), ("Bức tường ngôi nhà là khối hình gì?", "Hình vuông màu vàng.")]),
        _mk(PRE_B, 0, "Chuyên đề 8: So sánh nhiều hơn/ít hơn, Trái–Phải & Kỹ năng vào Lớp 1",
            [("Tay phải", "", "Tay bé thường cầm bút viết"), ("Nhiều hơn / Ít hơn", "", "Ghép đôi 1–1 để nhận biết"), ("Tư thế ngồi học", "", "Lưng thẳng, mắt cách vở 25–30 cm"), ("Chuẩn bị cặp sách", "", "Xếp vở, bút chì, tẩy gọn gàng")],
            [("Bên phải", "ngược hướng với bên trái"), ("Phía trên", "ngược hướng với phía dưới"), ("Cao hơn", "như hươu cao cổ so với thỏ"), ("Ngắn hơn", "như bút chì dùng lâu so với bút mới")],
            [("Con vật nào có cái cổ cao hơn con thỏ?", ["Hươu cao cổ", "Con chuột", "Con kiến", "Con rùa"], 0, "Hươu cao cổ cao hơn hẳn."),
             ("Bé thường cầm bút viết bằng tay nào?", ["Tay phải", "Cả hai chân", "Không dùng tay", "Khuỷu tay"], 0, "Phần lớn học sinh viết tay phải."),
             ("Khi vào lớp học, nghe tiếng trống báo hiệu em cần:", ["Ngồi ngay ngắn vào bàn học", "Chạy ra ngoài sân", "Nói chuyện thật to", "Nằm ngủ trên ghế"], 0, "Ngồi ngay ngắn chuẩn bị học."),
             ("Để bảo vệ mắt khi tô chữ, đầu bé cần:", ["Giữ thẳng lưng, không cúi sát mặt bàn", "Cúi sát mặt xuống giấy", "Tắt hết đèn trong phòng", "Vừa nằm vừa tô"], 0, "Ngồi thẳng lưng giúp không cận thị.")],
            [("Ngược với bên trái là bên _________.", "phải", "p"), ("Vào lớp học em chào hỏi _________ giáo.", "cô", "c"), ("Chiếc bút chì bỏ trong hộp _________.", "bút", "b"), ("Khi muốn phát biểu em giơ _________.", "tay", "t")],
            [("học tập / Chuẩn bị / gọn gàng / đồ dùng / .", "Chuẩn bị đồ dùng học tập gọn gàng."), ("thẳng lưng / Ngồi / khi viết bài / bé nhớ / .", "Bé nhớ ngồi thẳng lưng khi viết bài.")],
            "Hành trang vào Lớp 1", "Tối Chủ nhật, bé tự xếp sách vở, gọt hai chiếc bút chì và đặt hộp bút ngay ngắn vào ba lô.",
            [("Bé tự xếp những gì vào ba lô?", "Sách vở, hai chiếc bút chì và hộp bút."), ("Việc làm đó cho thấy bé là người thế nào?", "Tự lập và gọn gàng trước khi vào Lớp 1.")]),
    ]
    _upd("vi_pre_primary.json", pre_items)

    math_sec_items = [
        _mk(MATH_S, 6, "Đề Kiểm Tra Cuối Học Kỳ II Toán Lớp 6 — Phân số, Số thập phân, Xác suất & Hình học phẳng",
            [("Tỉ số phần trăm", "", "a% = a / 100"), ("Trung điểm đoạn thẳng", "", "Điểm nằm giữa và cách đều hai đầu mút"), ("Xác suất thực nghiệm", "", "Tỉ số lần xuất hiện trên tổng số lần thử"), ("Góc bẹt", "", "Có số đo bằng 180°")],
            [("2/5 viết thành phần trăm", "40%"), ("M là trung điểm AB (AB=10)", "AM = MB = 5 cm"), ("0,75 viết dạng phân số tối giản", "3/4"), ("Góc vuông", "Số đo 90°")],
            [("Số đối của phân số -3/7 là:", ["3/7", "7/3", "-7/3", "-3/7"], 0, "Số đối của -a là a."),
             ("Giá trị của 3/4 của 60 là:", ["45", "40", "15", "80"], 0, "60 × 3 / 4 = 45."),
             ("Tung một đồng xu cân đối 20 lần, có 9 lần xuất hiện mặt sấp. Xác suất thực nghiệm mặt sấp là:", ["9/20", "11/20", "1/2", "9/11"], 0, "9 / 20."),
             ("Cho đoạn thẳng AB = 12 cm, I là trung điểm AB. Độ dài IA là:", ["6 cm", "24 cm", "4 cm", "12 cm"], 0, "IA = 12 / 2 = 6 cm.")],
            [("Làm tròn số 12,468 đến hàng phần mười được _________.", "12,5", "1"), ("Tỉ số phần trăm của 3 và 4 là _________ %.", "75", "7"), ("Góc bẹt có số đo bằng _________ độ.", "180", "1"), ("Kết quả -1,5 + 3,5 là _________.", "2", "2")],
            [("chia 2 / bằng AB / trung điểm AB / thì IA / Nếu I là / .", "Nếu I là trung điểm AB thì IA bằng AB chia 2."), ("100 / phần trăm / có mẫu / Tỉ số / là / .", "Tỉ số phần trăm có mẫu là 100.")],
            "Khảo sát môn thể thao yêu thích", "Lớp 6A có 40 học sinh: 18 bạn thích bóng đá, 12 bạn thích cầu lông, số còn lại thích bơi lội.",
            [("Có bao nhiêu bạn thích bơi lội?", "10 học sinh (40 - 18 - 12 = 10)."), ("Tỉ số phần trăm học sinh thích bóng đá là bao nhiêu?", "45% (18 : 40 × 100%).")], "math"),
        _mk(MATH_S, 7, "Đề Kiểm Tra Cuối Học Kỳ II Toán Lớp 7 — Biểu thức đại số, Đa thức, Xác suất & Hình khối",
            [("Nghiệm của đa thức P(x)", "", "Giá trị x sao cho P(x) = 0"), ("Tổng 3 góc tam giác", "", "Luôn bằng 180°"), ("Thể tích hình hộp chữ nhật", "", "V = a × b × c"), ("Bất đẳng thức tam giác", "", "Tổng hai cạnh luôn lớn hơn cạnh thứ ba")],
            [("Nghiệm của 2x - 6 = 0", "x = 3"), ("Bậc của đa thức x³ - 2x + 1", "Bậc 3"), ("Thể tích lập phương cạnh 4", "64"), ("Đường trung tuyến tam giác", "Đi qua đỉnh và trung điểm cạnh đối")],
            [("Giá trị của biểu thức 3x² - 2x + 1 tại x = 2 là:", ["9", "11", "7", "5"], 0, "3×4 - 4 + 1 = 9."),
             ("Nghiệm của đa thức P(x) = 3x - 12 là:", ["x = 4", "x = -4", "x = 9", "x = 3"], 0, "3x - 12 = 0 => x = 4."),
             ("Bộ ba độ dài nào sau đây là ba cạnh của một tam giác?", ["3 cm; 4 cm; 5 cm", "1 cm; 2 cm; 4 cm", "2 cm; 3 cm; 5 cm", "1 cm; 3 cm; 5 cm"], 0, "3 + 4 > 5 thỏa bất đẳng thức tam giác."),
             ("Rút ngẫu nhiên 1 thẻ từ hộp gồm 10 thẻ đánh số 1 đến 10. Xác suất rút được số chia hết cho 5 là:", ["1/5", "1/2", "1/10", "2/5"], 0, "Có 2 số {5, 10} -> 2/10 = 1/5.")],
            [("Nghiệm của đa thức x + 7 là x = _________.", "-7", "-"), ("Hệ số cao nhất của đa thức 5x⁴ - 2x + 1 là _________.", "5", "5"), ("Tam giác đều có mỗi góc bằng _________ độ.", "60", "6"), ("Tổng xác suất của biến cố chắc chắn là _________.", "1", "1")],
            [("cạnh thứ ba / lớn hơn / hai cạnh / trong tam giác / Tổng / .", "Tổng hai cạnh trong tam giác lớn hơn cạnh thứ ba."), ("x = 5 / Nghiệm của / là / đa thức x - 5 / .", "Nghiệm của đa thức x - 5 là x = 5.")],
            "Bể cá hình hộp chữ nhật", "Một bể cá dạng hình hộp chữ nhật dài 60 cm, rộng 30 cm và cao 40 cm.",
            [("Tính diện tích đáy của bể cá.", "1 800 cm² (60 × 30)."), ("Tính thể tích bể cá theo đơn vị lít (1 lít = 1 000 cm³).", "72 lít (72 000 cm³).")], "math"),
        _mk(MATH_S, 8, "Đề Kiểm Tra Cuối Học Kỳ II Toán Lớp 8 — Phương trình bậc nhất, Hàm số, Tam giác đồng dạng & Hình chóp",
            [("Phương trình bậc nhất 1 ẩn", "", "ax + b = 0 (a ≠ 0)"), ("Hệ số góc đường thẳng y=ax+b", "", "Là a"), ("Định lý Thalès", "", "Đoạn thẳng tỉ lệ khi có đường song song"), ("Thể tích hình chóp đều", "", "V = 1/3 × S_đáy × h")],
            [("Nghiệm 2x - 8 = 0", "x = 4"), ("y = 3x - 1 song song với", "y = 3x + 5"), ("Độ dài đường chéo HCN cạnh 3, 4", "5"), ("V hình chóp S=15, h=4", "20")],
            [("Nghiệm của phương trình 3x - 9 = 0 là:", ["x = 3", "x = -3", "x = 6", "x = 1/3"], 0, "3x = 9 => x = 3."),
             ("Đồ thị hàm số y = 2x + 5 có hệ số góc bằng:", ["2", "5", "-2", "2/5"], 0, "Hệ số góc a = 2."),
             ("Hai tam giác đồng dạng theo tỉ số k = 2 thì tỉ số diện tích của chúng là:", ["4", "2", "1/2", "8"], 0, "Tỉ số diện tích bằng k² = 4."),
             ("Hình chóp tứ giác đều có đáy cạnh 6 cm, chiều cao 5 cm thì thể tích là:", ["60 cm³", "180 cm³", "30 cm³", "120 cm³"], 0, "V = 1/3 × 36 × 5 = 60 cm³.")],
            [("Nghiệm phương trình 5x + 10 = 0 là x = _________.", "-2", "-"), ("Điểm M(0; 4) thuộc đường thẳng y = 2x + _________.", "4", "4"), ("Tam giác vuông có hai cạnh góc vuông 6 cm, 8 cm thì cạnh huyền dài _________ cm.", "10", "1"), ("Thể tích hình chóp có S_đáy = 30 cm², h = 7 cm là _________ cm³.", "70", "7")],
            [("bình phương / bằng / Tỉ số diện tích / hai tam giác đồng dạng / tỉ số đồng dạng / .", "Tỉ số diện tích hai tam giác đồng dạng bằng bình phương tỉ số đồng dạng."), ("là a / của đường thẳng y = ax + b / Hệ số góc / .", "Hệ số góc của đường thẳng y = ax + b là a.")],
            "Bài toán chuyển động bậc nhất", "Một người đi xe đạp từ A đến B với vận tốc 15 km/h, lúc về từ B về A đi với vận tốc 12 km/h nên thời gian về nhiều hơn đi là 30 phút.",
            [("Đổi 30 phút sang đơn vị giờ.", "0,5 giờ (1/2 giờ)."), ("Tính độ dài quãng đường AB.", "30 km (x/12 - x/15 = 0,5 => x = 30).")], "math"),
        _mk(MATH_S, 9, "Đề Kiểm Tra Cuối Học Kỳ II Toán Lớp 9 — Phương trình bậc hai, Viète, Thống kê & Hình trụ/Nón/Cầu",
            [("Công thức Δ phương trình bậc hai", "", "Δ = b² - 4ac"), ("Định lý Viète", "", "x₁ + x₂ = -b/a; x₁·x₂ = c/a"), ("Thể tích hình trụ", "", "V = πR²h"), ("Thể tích hình nón", "", "V = (1/3)πR²h")],
            [("Tổng 2 nghiệm x² - 5x + 6 = 0", "5"), ("Tích 2 nghiệm x² - 5x + 6 = 0", "6"), ("Diện tích mặt cầu", "4πR²"), ("Thể tích hình cầu", "(4/3)πR³")],
            [("Biệt thức Δ của phương trình x² - 4x + 3 = 0 bằng:", ["4", "28", "16", "-4"], 0, "Δ = (-4)² - 4×1×3 = 4."),
             ("Theo hệ thức Viète, tổng hai nghiệm của phương trình 2x² - 8x + 5 = 0 là:", ["4", "-4", "5/2", "-5/2"], 0, "x₁ + x₂ = -(-8)/2 = 4."),
             ("Góc nội tiếp chắn nửa đường tròn có số đo luôn bằng:", ["90°", "180°", "60°", "45°"], 0, "Bằng nửa góc ở tâm 180° = 90°."),
             ("Một hình trụ có bán kính đáy R = 3 cm, chiều cao h = 5 cm. Thể tích hình trụ là:", ["45π cm³", "15π cm³", "30π cm³", "9π cm³"], 0, "V = π × 3² × 5 = 45π cm³.")],
            [("Nếu a + b + c = 0 thì phương trình ax² + bx + c = 0 luôn có một nghiệm là x = _________.", "1", "1"), ("Thể tích hình nón có bán kính R = 3 cm, cao h = 4 cm là _________π cm³.", "12", "1"), ("Trong một đường tròn, góc ở tâm chắn cung 80° có số đo bằng _________ độ.", "80", "8"), ("Tần số tương đối của tất cả các nhóm giá trị luôn cộng lại bằng _________ %.", "100", "1")],
            [("góc nội tiếp / Số đo / nửa đường tròn / bằng 90 độ / chắn / .", "Số đo góc nội tiếp chắn nửa đường tròn bằng 90 độ."), ("bằng c/a / của phương trình bậc hai / luôn / Tích hai nghiệm / .", "Tích hai nghiệm của phương trình bậc hai luôn bằng c/a.")],
            "Ứng dụng thống kê & hình trụ thực tế", "Một hộp sữa hình trụ có đường kính đáy 8 cm và chiều cao 10 cm. Công ty khảo sát 50 học sinh và thấy 35 em thích vị sô-cô-la.",
            [("Tính bán kính đáy R và thể tích hộp sữa (theo π).", "R = 4 cm; V = 160π cm³."), ("Tính tần số tương đối học sinh thích vị sô-cô-la.", "70% (35 / 50 × 100%).")], "math"),
        _mk(MATH_S, 9, "Đề Thi Thử Tuyển Sinh Vào Lớp 10 Toán Năm 2026 — Chuẩn GDPT 2018 (Thực tế & Xác suất)",
            [("Toán thực tế lãi suất & giảm giá", "", "Giá sau giảm p% = Giá gốc × (100 - p)%"), ("Biến đổi căn thức", "", "√(A²) = |A|"), ("Tứ giác nội tiếp", "", "Tổng hai góc đối bằng 180°"), ("Xác suất cổ điển", "", "P(A) = n(A) / n(Ω)")],
            [("Giảm giá 20% sản phẩm 500k", "Còn 400k"), ("√(x²)", "|x|"), ("Tổng 2 góc đối tứ giác nội tiếp", "180°"), ("Nghiệm kép Δ = 0", "x = -b / (2a)")],
            [("Một chiếc áo giá niêm yết 300 000 đồng được giảm giá 20%. Giá bán sau khi giảm là:", ["240 000 đồng", "280 000 đồng", "260 000 đồng", "60 000 đồng"], 0, "300 000 × 80% = 240 000 đồng."),
             ("Giá trị của biểu thức √((3 - √5)²) bằng:", ["3 - √5", "√5 - 3", "9 - 5", "4"], 0, "Vì 3 > √5 nên |3 - √5| = 3 - √5."),
             ("Gieo đồng thời hai con xúc xắc cân đối. Số kết quả có thể xảy ra (n(Ω)) là:", ["36", "12", "6", "18"], 0, "6 × 6 = 36 kết quả."),
             ("Biết x₁, x₂ là hai nghiệm của x² - 6x + 4 = 0. Giá trị của x₁² + x₂² là:", ["28", "36", "32", "20"], 0, "(x₁ + x₂)² - 2x₁x₂ = 36 - 8 = 28.")],
            [("Tổng hai góc đối của một tứ giác nội tiếp bằng _________ độ.", "180", "1"), ("Với x < 0 thì rút gọn √(x²) ta được _________.", "-x", "-"), ("Một người gửi 10 triệu lãi suất 6%/năm, sau 1 năm tiền lãi là _________ nghìn đồng.", "600", "6"), ("Phương trình x² - 7x + 12 = 0 có tổng hai nghiệm bằng _________.", "7", "7")],
            [("bằng 180 độ / đối diện / Tổng hai góc / tứ giác nội tiếp / của / .", "Tổng hai góc đối diện của tứ giác nội tiếp bằng 180 độ."), ("36 kết quả / có / Hai con xúc xắc / khi gieo cùng lúc / .", "Hai con xúc xắc có 36 kết quả khi gieo cùng lúc.")],
            "Bài toán giải bằng cách lập hệ phương trình", "Hai đội công nhân cùng làm một công trình trong 12 ngày thì xong. Nếu đội A làm 4 ngày rồi nghỉ và đội B làm tiếp 6 ngày thì xong 40% công trình.",
            [("Gọi x, y là số ngày làm một mình xong việc của mỗi đội. Phương trình thứ nhất của 1/x + 1/y là gì?", "1/x + 1/y = 1/12."), ("Tính số ngày mỗi đội làm một mình để xong toàn bộ công trình.", "Đội A: 20 ngày; Đội B: 30 ngày.")], "math"),
    ]
    _upd("vi_math_secondary.json", math_sec_items)

    khtn_items = [
        _mk(KHTN_S, 6, "Đề Kiểm Tra Cuối Học Kỳ II KHTN Lớp 6 — Đa dạng sinh học, Lực, Năng lượng & Trái Đất",
            [("Đơn vị đo lực", "", "Newton (N)"), ("Lực hấp dẫn (Trọng lực)", "", "Hướng thẳng đứng từ trên xuống dưới"), ("Nhóm thực vật có hạt kín", "", "Có hoa, quả chứa hạt bên trong (Thực vật hạt kín)"), ("Năng lượng tái tạo", "", "Mặt trời, gió, thủy điện")],
            [("Lực kế", "Dụng cụ đo độ lớn của lực (N)"), ("Năng lượng gió", "Năng lượng tái tạo sạch"), ("Cây thông", "Thực vật hạt trần"), ("Mặt Trăng", "Vệ tinh tự nhiên của Trái Đất")],
            [("Đơn vị đo lực trong hệ đo lường quốc tế SI là gì?", ["Newton (N)", "Kilôgam (kg)", "Mét (m)", "Giây (s)"], 0, "Lực đo bằng Newton (N)."),
             ("Một vật có khối lượng 2 kg đặt trên mặt đất chịu trọng lực khoảng:", ["20 N", "2 N", "200 N", "0,2 N"], 0, "P ≈ 10 × m = 20 N."),
             ("Lực nào giữ cho các hành tinh chuyển động quanh Mặt Trời?", ["Lực hấp dẫn", "Lực ma sát nghỉ", "Lực đàn hồi", "Lực đẩy tay"], 0, "Lực hấp dẫn giữa các thiên thể."),
             ("Ngành thực vật tiến hóa nhất, có hoa và hạt được bảo vệ trong quả là:", ["Ngành Hạt kín", "Ngành Rêu", "Ngành Dương xỉ", "Ngành Hạt trần"], 0, "Hạt kín có hoa và quả.")],
            [("Dụng cụ dùng để đo lực là _________ kế.", "lực", "l"), ("Công thức liên hệ trọng lượng và khối lượng gần đúng là P = 10 × _________.", "m", "m"), ("Vi khuẩn thuộc nhóm sinh vật có cấu tạo tế bào nhân _________.", "sơ", "s"), ("Than đá, dầu mỏ thuộc nguồn năng lượng _________ tái tạo.", "không", "k")],
            [("lực / làm biến đổi / chuyển động / của vật / Có thể / .", "Lực có thể làm biến đổi chuyển động của vật."), ("hướng về / Trọng lực / tâm Trái Đất / luôn / .", "Trọng lực luôn hướng về tâm Trái Đất.")],
            "Lực ma sát trong đời sống", "Khi đi trên đường trơn trượt, rãnh sâu ở đế giày giúp tăng lực ma sát trượt để tránh té ngã. Ngược lại, tra dầu mỡ vào xích xe đạp giúp giảm ma sát.",
            [("Rãnh ở đế giày có tác dụng gì?", "Tăng lực ma sát giúp đi lại an toàn không trơn trượt."), ("Tra dầu mỡ vào xích xe nhằm mục đích gì?", "Giảm lực ma sát giúp xe chạy nhẹ và bền hơn.")], "science"),
        _mk(KHTN_S, 7, "Đề Kiểm Tra Cuối Học Kỳ II KHTN Lớp 7 — Từ trường, Hô hấp, Cảm ứng & Sinh sản ở sinh vật",
            [("Hai cực nam châm", "", "Cực Bắc (N) và cực Nam (S)"), ("Trao đổi khí ở lá", "", "Thực hiện qua khí khổng"), ("Sinh sản vô tính", "", "Con sinh ra giống hệt cơ thể mẹ"), ("Hô hấp tế bào", "", "Phân giải glucose + Oxygen -> năng lượng + CO₂ + nước")],
            [("Cực Bắc và cực Nam đặt gần", "Hút nhau"), ("Khí khổng lá cây", "Thoát hơi nước và trao đổi khí"), ("Tiêu hóa", "Cung cấp chất dinh dưỡng"), ("Hô hấp tế bào", "Giải phóng năng lượng ATP")],
            [("Hai từ cực KHÁC TÊN của hai thanh nam châm khi đưa lại gần nhau sẽ:", ["Hút nhau", "Đẩy nhau", "Không tương tác", "Tự mất từ tính"], 0, "Khác tên hút nhau, cùng tên đẩy nhau."),
             ("Kim nam châm của la bàn luôn định hướng theo phương nào?", ["Bắc – Nam", "Đông – Tây", "Đông Bắc – Tây Nam", "Thẳng đứng"], 0, "Do từ trường Trái Đất."),
             ("Quá trình hô hấp tế bào diễn ra chủ yếu ở bào quan nào?", ["Ti thể", "Lục lạp", "Không bào", "Thành tế bào"], 0, "Ti thể là 'nhà máy năng lượng' của tế bào."),
             ("Chất tham gia của quá trình hô hấp tế bào là:", ["Chất hữu cơ (Glucose) và Oxygen", "Khí Nitrogen và muối", "Chỉ cần CO₂", "Chỉ cần ánh sáng"], 0, "Cần chất hữu cơ + Oxygen.")],
            [("Hai cực cùng tên của hai nam châm đặt gần nhau thì _________ nhau.", "đẩy", "đ"), ("Vùng không gian xung quanh nam châm có tác dụng lực từ gọi là _________ trường.", "từ", "t"), ("Nước và muối khoáng đi từ rễ lên lá theo mạch _________.", "gỗ", "g"), ("Sinh trưởng giúp cơ thể tăng về _________ và khối lượng.", "kích thước", "k")],
            [("từ trường / xung quanh / Nam châm / luôn có / .", "Xung quanh nam châm luôn có từ trường."), ("hút nhau / Hai cực / khác tên / luôn / .", "Hai cực khác tên luôn hút nhau.")],
            "Nam châm điện trong cần cẩu", "Nam châm điện gồm một cuộn dây dẫn quấn quanh lõi sắt non. Khi có dòng điện chạy qua, nó hút được hàng tấn phế liệu sắt thép; ngắt điện thì thả vật xuống.",
            [("Nam châm điện cấu tạo gồm những bộ phận chính nào?", "Cuộn dây dẫn và lõi sắt non (khi có dòng điện chạy qua)."), ("Ưu điểm lớn nhất của nam châm điện so với nam châm vĩnh cửu là gì?", "Có thể bật/tắt từ trường và thay đổi lực hút bằng dòng điện.")], "science"),
        _mk(KHTN_S, 8, "Đề Kiểm Tra Cuối Học Kỳ II KHTN Lớp 8 — Mạch điện, Nhiệt năng, Hệ thần kinh & Sinh thái (Chuẩn 2026)",
            [("Đơn vị cường độ dòng điện", "", "Ampe (A), đo bằng ampe kế mắc nối tiếp"), ("Đơn vị hiệu điện thế", "", "Vôn (V), đo bằng vôn kế mắc song song"), ("Acid theo GDPT 2018", "", "Làm quỳ tím hóa đỏ, tạo ion H⁺"), ("Base theo GDPT 2018", "", "Làm quỳ tím hóa xanh, tạo ion OH⁻")],
            [("Ampe kế", "Đo cường độ dòng điện (A)"), ("Vôn kế", "Đo hiệu điện thế (V)"), ("Dung dịch HCl, H₂SO₄", "Acid (pH < 7)"), ("Dung dịch NaOH, KOH", "Base (pH > 7)")],
            [("Dụng cụ dùng để đo cường độ dòng điện chạy qua đèn là:", ["Ampe kế", "Vôn kế", "Nhiệt kế", "Lực kế"], 0, "Ampe kế đo cường độ dòng điện."),
             ("Kim loại nào sau đây phản ứng với dung dịch Hydrochloric acid (HCl) giải phóng khí Hydrogen (H₂)?", ["Kẽm (Zn)", "Đồng (Cu)", "Bạc (Ag)", "Vàng (Au)"], 0, "Zn đứng trước H trong dãy hoạt động."),
             ("Ở điều kiện chuẩn (25 °C, 1 bar), thể tích của 0,5 mol khí Oxygen (O₂) bằng:", ["12,395 lít", "11,2 lít", "24,79 lít", "22,4 lít"], 0, "V = 0,5 × 24,79 = 12,395 lít."),
             ("Nhiệt độ bình thường ổn định của cơ thể người khỏe mạnh khoảng:", ["37 °C", "35 °C", "40 °C", "32 °C"], 0, "Thân nhiệt người khoảng 36,5–37 °C.")],
            [("Cường độ dòng điện đo bằng đơn vị _________ (A).", "Ampe", "A"), ("Dung dịch có pH > 7 mang môi trường _________.", "Base", "B"), ("Phân bón chứa nguyên tố Nitrogen (N) gọi là phân _________.", "đạm", "đ"), ("Bức xạ nhiệt là hình thức truyền nhiệt duy nhất truyền qua môi trường _________.", "chân không", "c")],
            [("dẫn điện / Kim loại / rất tốt / thường / .", "Kim loại thường dẫn điện rất tốt."), ("24,79 lít / Ở điều kiện chuẩn, / chiếm / 1 mol khí / .", "Ở điều kiện chuẩn, 1 mol khí chiếm 24,79 lít.")],
            "An toàn điện và phòng cháy", "Khi sử dụng điện trong gia đình, cầu chì hoặc aptomat tự ngắt mạch khi dòng điện vượt quá mức cho phép do hiện tượng đoản mạch hay quá tải.",
            [("Aptomat có vai trò gì trong mạch điện gia đình?", "Tự động ngắt điện khi quá tải hoặc đoản mạch để tránh cháy nổ."), ("Vì sao không nên cắm quá nhiều thiết bị công suất lớn vào cùng 1 ổ cắm?", "Vì gây quá tải, làm dây dẫn nóng chảy dễ phát sinh hỏa hoạn.")], "science"),
        _mk(KHTN_S, 9, "Đề Kiểm Tra Cuối Học Kỳ II KHTN Lớp 9 — Hóa hữu cơ (Alkane, Alkene, Ethanol), Di truyền & Tiến hóa",
            [("Hydrocarbon no mạch hở", "", "Alkane (VD: Methane CH₄)"), ("Hydrocarbon có nối đôi C=C", "", "Alkene (VD: Ethylene C₂H₄)"), ("Công thức Ethanol (Rượu ethylic)", "", "C₂H₅OH"), ("Phân tử truyền đạt thông tin di truyền", "", "DNA (chuỗi xoắn kép gồm A, T, G, C)")],
            [("Methane (CH₄)", "Alkane đơn giản nhất"), ("Ethylene (C₂H₄)", "Làm mất màu dung dịch Bromine"), ("Ethanol (C₂H₅OH)", "Nhóm -OH phản ứng với Na"), ("Acetic acid (CH₃COOH)", "Thành phần chính của giấm ăn")],
            [("Chất nào sau đây làm mất màu dung dịch Bromine (Br₂) ở điều kiện thường?", ["Ethylene (C₂H₄)", "Methane (CH₄)", "Ethane (C₂H₆)", "Nước cất (H₂O)"], 0, "Liên kết đôi C=C trong Ethylene cộng với Br₂."),
             ("Thành phần tạo độ chua cho giấm ăn là acid hữu cơ nào?", ["Acetic acid (CH₃COOH)", "Ethanol (C₂H₅OH)", "Hydrochloric acid (HCl)", "Methane (CH₄)"], 0, "Giấm ăn chứa khoảng 2–5% Acetic acid."),
             ("Trong phân tử DNA, các nucleotide giữa hai mạch liên kết theo nguyên tắc bổ sung là:", ["A liên kết T; G liên kết C", "A liên kết G; T liên kết C", "A liên kết C; T liên kết G", "A liên kết U; G liên kết C"], 0, "A = T và G ≡ C."),
             ("Năng lượng nào được sinh ra từ phản ứng phân hạch hạt nhân Uranium trong nhà máy điện?", ["Năng lượng hạt nhân", "Năng lượng thủy triều", "Năng lượng gió", "Hóa năng từ than"], 0, "Phản ứng hạt nhân giải phóng năng lượng hạt nhân.")],
            [("Công thức phân tử của Ethylene là C₂H_________.", "4", "4"), ("Phản ứng giữa Acetic acid và Ethanol tạo thành ester gọi là phản ứng _________ hóa.", "ester", "e"), ("Cấu trúc xoắn kép đặc trưng là của phân tử _________.", "DNA", "D"), ("Thành phần chính của khí thiên nhiên và bioga là khí _________ (CH₄).", "Methane", "M")],
            [("dung dịch Bromine / Ethylene / làm mất màu / ở điều kiện thường / .", "Ethylene làm mất màu dung dịch Bromine ở điều kiện thường."), ("hai mạch / Phân tử DNA / cấu trúc / xoắn kép / gồm / .", "Phân tử DNA gồm cấu trúc hai mạch xoắn kép.")],
            "Ứng dụng Ethylene và Ethanol", "Ethylene là chất khí giúp kích thích quả mau chín và là nguyên liệu sản xuất nhựa PE. Ethanol tan vô hạn trong nước, dùng làm cồn sát khuẩn y tế 70° và pha xăng sinh học E5.",
            [("Kể tên 2 ứng dụng thực tế của Ethylene nêu trong bài.", "Kích thích quả mau chín và sản xuất nhựa PE."), ("Cồn y tế sát khuẩn thường dùng chứa chất hữu cơ nào?", "Ethanol (C₂H₅OH).")], "science"),
    ]
    _upd("vi_science_secondary.json", khtn_items)

    en_exam_items = [
        _mk(EN_GS, 9, "Đề Thi Thử Tuyển Sinh Vào Lớp 10 Năm 2026 (Chuẩn GDPT 2018)",
            [("natural heritage", "/ˈnætʃrəl ˈherɪtɪdʒ/", "di sản thiên nhiên"), ("sustainable tourism", "/səˈsteɪnəbl ˈtʊərɪzəm/", "du lịch bền vững"), ("vocational training", "/vəʊˈkeɪʃənl ˈtreɪnɪŋ/", "đào tạo nghề"), ("digital literacy", "/ˈdɪdʒɪtl ˈlɪtərəsi/", "năng lực số")],
            [("Notice: QUIET ZONE", "Keep your voice down inside"), ("If we save electricity,", "our bills will go down."), ("She asked me where", "I was going that afternoon."), ("The craft village", "was founded 400 years ago.")],
            [("Mark A, B, C, or D whose underlined part differs in pronunciation: A. watched  B. booked  C. stopped  D. played", ["played", "watched", "booked", "stopped"], 0, "'played' /d/, các từ còn lại phát âm /t/."),
             ("If teenagers ___ enough sleep every night, they will focus better at school.", ["get", "got", "will get", "getting"], 0, "Câu điều kiện loại 1 dùng hiện tại đơn 'get'."),
             ("Notice on a museum door: 'NO FLASH PHOTOGRAPHY'. What does it mean?", ["Visitors must not use camera flash inside.", "Visitors cannot enter the museum.", "Photos are free at the gift shop.", "Everyone must take photos with flash."], 0, "Biển báo cấm bật đèn flash khi chụp ảnh."),
             ("The artisan ___ taught us how to make conical hats is over seventy.", ["who", "which", "whom", "whose"], 0, "Đại từ quan hệ làm chủ ngữ chỉ người dùng 'who'.")],
            [("We should cut _________ on single-use plastics to protect the ocean.", "down", "d"), ("He asked me _________ I wanted to join the English club.", "if", "i"), ("Hoi An Ancient Town, _________ attracts thousands of tourists, is very peaceful.", "which", "w"), ("The more you practise speaking English, the _________ confident you become.", "more", "m")],
            [("wish / I / could / I / speak / fluently / English / .", "I wish I could speak English fluently."), ("is / Ha Long Bay / famous / for / its limestone islands / .", "Ha Long Bay is famous for its limestone islands.")],
            "Green Skills for Future Careers (GDPT 2018)",
            "In 2026, green jobs in solar energy, eco-tourism, and waste recycling are growing fast. Schools help students develop digital literacy and teamwork so they can adapt to future careers.",
            [("What green fields are growing fast according to the text?", "Solar energy, eco-tourism, and waste recycling."), ("What skills do schools help students develop for future careers?", "Digital literacy and teamwork.")]),
    ]
    _upd("en_exams_2026.json", en_exam_items)


if __name__ == "__main__":
    main()
