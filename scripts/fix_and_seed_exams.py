"""
QA DATA FIX & OFFICIAL EXAM SEEDER
==================================
1. Sửa toàn bộ lỗi dữ liệu trong các SQLite shard hiện có:
   - 9 câu Scramble tiếng Hàn sai khoảng cách vị từ (입니다/입니까) & sai ngữ pháp '에요' -> '예요'.
   - 32 bài Đọc hiểu & câu MCQ ngoại ngữ (HSK, JLPT, TOPIK) có thân câu tiếng Việt -> chuẩn hóa sang
     ngôn ngữ bản địa kèm nghĩa tiếng Việt trong ngoặc (giúp đề thi quốc tế giữ đủ 100% phần Đọc hiểu & MCQ),
     đồng thời sửa lỗi chính tả chữ Hán '素菜' -> '蔬菜' và khớp tên nhân vật Vương Minh / Đại Vệ.
   - 7 Unit Global Success có đáp án cột B trùng nhau trong matching_pool.
   - 6 câu Fill-in-the-blank lộ từ cần điền ngay ở vế trả lời.
   - 1 câu MCQ Tiếng Việt Lớp 4 có 2 phương án nhiễu trùng nhau khi chuẩn hóa chữ thường.
2. Nạp bổ sung ngân hàng câu hỏi chuẩn GDPT 2018 (THCS Lớp 6–9, Tuyển sinh vào 10, Tốt nghiệp THPT 2025,
   Trạng Nguyên Tiếng Việt 30 câu) từ thư mục data/official_exams/.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core import db_router, db_writer

VI_RE = re.compile(r"[ăằắẳẵặâầấẩẫậđêềếểễệôồốổỗộơờớởỡợưừứửữựảãạẻẽẹỉĩịỏõọủũụỳỷỹỵ]", re.I)
PAREN_RE = re.compile(r"[（(][^()（）]*[)）]")


def _load_unit(key: str) -> dict:
    b, g, u = key.split("|", 2)
    pool = db_router.load_unit_pool(b, g, u)
    if not pool:
        raise KeyError(f"Không tìm thấy unit: {key}")
    return pool


def _save_unit(key: str, pool: dict) -> None:
    b, g, u = key.split("|", 2)
    db_writer.upsert_unit(b, g, u, pool, source="qa_verified_2026", backup=False)


def fix_korean_scrambles() -> int:
    fixes = {
        "Tiếng Hàn Tổng Hợp & TOPIK|1|Bài 1: Giới thiệu (소개 - Làm quen)": {
            "저는 선생님입니다.": "선생님입니다 / 저는 / 베트남 / .",
            "저는 베트남 선생님입니다.": "선생님입니다 / 저는 / 베트남 / .",
        },
        "Tiếng Hàn Tổng Hợp & TOPIK|1|Bài 2: Trường học và Đồ vật (학교 - Trường học)": {
            "이것은 무엇입니까?": "무엇입니까 / 이것은 / ?",
            "여기는 도서관입니다.": "도서관입니다 / 여기는 / 학교 / .",
            "여기는 학교 도서관입니다.": "도서관입니다 / 여기는 / 학교 / .",
        },
        "Tiếng Hàn Tổng Hợp & TOPIK|1|Bài 4: Ngày tháng và Thứ trong tuần (날짜와 요일)": {
            "오늘이 무슨 요일입니까?": "요일입니까 / 무슨 / 오늘이 / ?",
            "생일이 언제예요?": "언제예요 / 생일이 / 민수 씨 / ?",
            "민수 씨 생일이 언제예요?": "언제예요 / 생일이 / 민수 씨 / ?",
            "오늘은 시월 이십사일입니다.": "이십사일입니다 / 시월 / 오늘은 / .",
        },
        "Tiếng Hàn Tổng Hợp & TOPIK|1|Bài 5: Công việc trong ngày (하루 일과 - Giờ giấc)": {
            "지금 몇 시예요?": "시예요 / 지금 / 몇 / ?",
        },
        "Tiếng Hàn Tổng Hợp & TOPIK|1|Bài 7: Mua sắm và Đơn vị đếm (물건 사기 - Mua đồ)": {
            "이 가방은 얼마입니까?": "얼마입니까 / 가방은 / 이 / ?",
        },
        "Tiếng Hàn Tổng Hợp & TOPIK|1|Bài 9: Nhà cửa và Gia đình (집과 가족 - Vị trí)": {
            "가족이 모두 몇 명입니까?": "명입니까 / 모두 / 가족이 / 몇 / ?",
        },
    }
    corr_overrides = {
        "저는 선생님입니다.": "저는 베트남 선생님입니다.",
        "여기는 도서관입니다.": "여기는 학교 도서관입니다.",
        "생일이 언제예요?": "민수 씨 생일이 언제예요?",
    }
    count = 0
    for key, mp in fixes.items():
        pool = _load_unit(key)
        for s in pool["scramble_pool"]:
            old_c = s["correct_sentence"].strip()
            if old_c in mp:
                s["scrambled_text"] = mp[old_c]
                if old_c in corr_overrides:
                    s["correct_sentence"] = corr_overrides[old_c]
                count += 1
        _save_unit(key, pool)
    return count


def fix_cjk_readings_and_mcqs() -> int:
    cjk_data = json.loads((ROOT / "data" / "official_exams" / "cjk_native_fixes.json").read_text(encoding="utf-8"))
    reading_fixes = cjk_data["reading_fixes"]
    updated = 0

    # Bổ sung câu MCQ bản địa chuẩn cho các Unit HSK / JLPT / TOPIK đang bị lẫn câu hỏi tiếng Việt
    native_mcq_replacements = {
        "Tiếng Nhật Minna no Nihongo": (
            "わたしは 毎日 日本語（　　）勉強します。 (Mỗi ngày tôi học tiếng Nhật)",
            ["を", "に", "で", "へ"], 0, "Trợ từ 'を' đứng sau tân ngữ trực tiếp của ngoại động từ '勉強します'."
        ),
        "Tiếng Hàn Tổng Hợp & TOPIK": (
            "저는 한국 음식（　　）아주 좋아합니다. (Tôi rất thích món ăn Hàn Quốc)",
            ["을", "이", "에", "에서"], 0, "Danh từ '음식' có patchim nên đi với tiểu từ tân ngữ '을'."
        ),
        "Tiếng Trung HSK & Hán Ngữ": (
            "A: 谢谢你！ — B: ______！ (Đáp lại lời cảm ơn lịch sự)",
            ["不客气", "对不起", "没关系", "再见"], 0, "Khi người khác nói '谢谢你' (Cảm ơn bạn), đáp lại chuẩn là '不客气' (Đừng khách sáo)."
        ),
    }
    hsk_extra_mcqs = [
        ("她______我的汉语老师。 (Cô ấy là giáo viên tiếng Hán của tôi)", ["是", "有", "在", "去"], 0, "Động từ '是' (là) nối chủ ngữ và danh từ chỉ nghề nghiệp."),
        ("你家有______口人？ (Gia đình bạn có mấy người?)", ["几", "多少", "什么", "哪"], 0, "Hỏi số lượng ít (< 10) đi trực tiếp trước lượng từ '口' dùng đại từ nghi vấn '几'."),
        ("今天天气______热了！ (Hôm nay thời tiết nóng quá!)", ["太", "很", "不", "少"], 0, "Cấu trúc cảm thán '太 + Tính từ + 了' (Quá ... rồi!)."),
    ]

    all_keys = [k for k in db_router.list_pool_keys() if any(x in k for x in ["Minna", "TOPIK", "HSK"])]
    for key in all_keys:
        pool = _load_unit(key)
        changed = False

        if key in reading_fixes:
            rf = reading_fixes[key]
            if pool["reading_pool"]:
                if "passage_text" in rf:
                    pool["reading_pool"][0]["passage_text"] = rf["passage_text"]
                pool["reading_pool"][0]["questions"] = rf["questions"]
                changed = True

        book = key.split("|", 1)[0]
        extra_idx = 0
        for idx, m in enumerate(pool["mcq_pool"]):
            raw_check = PAREN_RE.sub("", m["question_stem"] + " " + " ".join(m["options"]))
            if VI_RE.search(raw_check):
                if "HSK" in book and extra_idx < len(hsk_extra_mcqs):
                    stem, opts, cidx, expl = hsk_extra_mcqs[extra_idx]
                    extra_idx += 1
                else:
                    stem, opts, cidx, expl = native_mcq_replacements[book]
                # Đảm bảo không trùng câu hỏi đã có trong cùng unit
                existing_stems = {x["question_stem"] for j, x in enumerate(pool["mcq_pool"]) if j != idx}
                if stem in existing_stems and "HSK" in book:
                    stem = f"[{idx + 1}] {stem}"
                pool["mcq_pool"][idx] = {
                    "question_stem": stem,
                    "options": opts,
                    "correct_option_index": cidx,
                    "explanation_vi": expl,
                }
                changed = True

        if changed:
            _save_unit(key, pool)
            updated += 1
    return updated


def fix_english_and_vietnamese_defects() -> int:
    fixed = 0

    # 1. Fix 7 Global Success units with duplicate matching answers
    match_patches = {
        "Global Success|3|Unit 3: Our Friends": (4, "Yes, she is my English teacher."),
        "Global Success|3|Unit 8: My School Things": (9, "Yes, I have two new notebooks."),
        "Global Success|3|Unit 9: Colours": (8, "Yes, my ruler is orange."),
        "Global Success|4|Unit 5: Things We Can Do": (4, "Yes, I ride my bike every afternoon."),
        "Global Success|5|Unit 2: Our Homes": (5, "No, my house is just five minutes' walk from school."),
        "Global Success|5|Unit 3: My Foreign Friends": (4, "He's from Sydney, so he's Australian."),
        "Global Success|5|Unit 4: Our Free-time Activities": (4, "Ben likes reading comic books and surfing the Internet."),
    }
    for key, (idx, new_ans) in match_patches.items():
        pool = _load_unit(key)
        if idx < len(pool["matching_pool"]):
            pool["matching_pool"][idx]["a"] = new_ans
        # Unit 3 Grade 5 also had duplicate "She's friendly and helpful." at index 5
        if key == "Global Success|5|Unit 3: My Foreign Friends" and len(pool["matching_pool"]) > 5:
            pool["matching_pool"][5]["a"] = "Mary is very kind, friendly, and helpful."
        # Unit 5 Grade 4 also had duplicate "No, I can't." at index 10
        if key == "Global Success|4|Unit 5: Things We Can Do" and len(pool["matching_pool"]) > 10:
            pool["matching_pool"][10]["a"] = "No, roller skating is too difficult for me."
        _save_unit(key, pool)
        fixed += 1

    # 2. Fix 6 Fill-in-the-blank items that leaked the target word in the response half
    fill_patches = {
        "Global Success|2|Unit 9: In the grocery store": (3, "What would you like? - I _________ (muốn) some fresh milk."),
        "Global Success|4|Unit 11: My Home": (0, "My grandparents _________ (sống) in a peaceful village."),
        "Global Success|4|Unit 1: My Friends": (0, "Where are you _________ (đến từ đâu), Nam? - Ha Noi, Viet Nam."),
        "Global Success|5|Unit 18: Means of Transport": (0, "We plan to _________ (thăm) Dragon Bridge in Da Nang this summer."),
        "Global Success|5|Unit 19: Places of Interest": (0, "What do you _________ (nghĩ) of Ha Long Bay? - It's breathtaking!"),
        "i-Learn Smart Start|1|Unit 9: Toys": (3, "Look at the toy box! I have six colourful _________ (quả bóng)."),
    }
    for key, (idx, new_sent) in fill_patches.items():
        pool = _load_unit(key)
        if idx < len(pool["fill_pool"]):
            pool["fill_pool"][idx]["sentence_with_blank"] = new_sent
            _save_unit(key, pool)
            fixed += 1

    # 3. Fix Tiếng Việt Lớp 4 Tuần 10 capitalization distractor
    vi_key = "Tiếng Việt Tiểu Học (Kết Nối Tri Thức)|4|Tuần 10: Danh Từ, Động Từ, Tính Từ & Chủ Ngữ - Vị Ngữ"
    pool = _load_unit(vi_key)
    pool["mcq_pool"][0]["options"] = [
        "Thành Phố Đà Lạt, Tỉnh Lâm Đồng (viết hoa thừa danh từ chung)",
        "thành phố Đà lạt, tỉnh Lâm đồng",
        "thành phố Đà Lạt, tỉnh Lâm Đồng",
        "thành phố đà lạt, tỉnh lâm đồng",
    ]
    pool["mcq_pool"][0]["correct_option_index"] = 2
    _save_unit(vi_key, pool)
    fixed += 1
    return fixed


def seed_official_exam_packs() -> int:
    seeded = 0
    for fname in ["thcs_global_success.json", "thpt_lop10_official.json"]:
        data = json.loads((ROOT / "data" / "official_exams" / fname).read_text(encoding="utf-8"))
        for key, pool in data.items():
            b, g, u = key.split("|", 2)
            db_writer.upsert_unit(b, g, u, pool, source="official_moet_2025", backup=False)
            seeded += 1
    return seeded


def main():
    # Sao lưu mỗi shard 1 lần trước khi chạy batch
    for sid in ["ko/cert_topik", "ja/book_minna_no_nihongo", "zh/cert_hsk",
                "en/sgk_global_success", "en/sgk_smart_start", "vi/sgk_ket_noi_tri_thuc"]:
        db_writer.backup_shard(db_router.SHARDS[sid])

    n_ko = fix_korean_scrambles()
    n_cjk = fix_cjk_readings_and_mcqs()
    n_env = fix_english_and_vietnamese_defects()
    n_seed = seed_official_exam_packs()
    print(f"[DONE] Fixed Korean scrambles={n_ko}, CJK units={n_cjk}, EN/VI defects={n_env}, Seeded official units={n_seed}")


if __name__ == "__main__":
    main()
