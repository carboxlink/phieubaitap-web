"""
CATALOG UX HELPERS — BỘ LỌC CẤP HỌC, THẺ MÔN/LỚP & BỘ PHIẾU NỔI BẬT CHO `/danh-muc`
====================================================================================
Tách riêng khỏi `seo/router.py` và `seo/catalog.py` để giữ mỗi file <= 300 dòng.
"""
from typing import Dict, List, Tuple

LEVEL_TABS: List[Dict[str, str]] = [
    {"key": "", "label": "Tất cả"},
    {"key": "semester", "label": "📋 Đề Thi Học Kỳ I & II"},
    {"key": "pre_primary", "label": "🎒 Tiền tiểu học"},
    {"key": "primary", "label": "📚 Tiểu học (Lớp 1–5)"},
    {"key": "secondary", "label": "🔬 THCS (Lớp 6–9)"},
]

FEATURED_PACKS: List[Dict[str, str]] = [
    {
        "title": "🎨 Phiếu Tô Màu & Nối Hình (5–6 Tuổi)",
        "subtitle": "Tập tô nét, nối hình & đếm số chuẩn A4",
        "badge": "Tiền tiểu học",
        "accent": "pink",
        "url": "/?style=pre_primary_fun",
        "student_url": "/?style=pre_primary_fun&mode=student",
    },
    {
        "title": "📝 Đề Ôn Tập Toán Tranh Nét & Sơ Đồ Mũi Tên",
        "subtitle": "Trắc nghiệm + Tự luận tranh vẽ 1 trang A4",
        "badge": "Toán Lớp 1–5",
        "accent": "blue",
        "url": "/?style=math_review",
        "student_url": "/?style=math_review&mode=student",
    },
    {
        "title": "🧮 Phiếu Đặt Tính Rồi Tính (Lớp 1–5)",
        "subtitle": "Cộng, trừ, nhân, chia đặt tính cột dọc",
        "badge": "Toán Lớp 1–5",
        "accent": "indigo",
        "url": "/?style=math_vertical",
        "student_url": "/?style=math_vertical&mode=student",
    },
    {
        "title": "🕒 Phiếu Xem Đồng Hồ Kim SVG (Lớp 1–5)",
        "subtitle": "Đọc giờ đúng, giờ rưỡi, giờ hơn & giờ kém",
        "badge": "Toán Lớp 1–5",
        "accent": "teal",
        "url": "/?style=math_clock",
        "student_url": "/?style=math_clock&mode=student",
    },
]


def normalize_level(level: str) -> str:
    lv = (level or "").strip().lower()
    return lv if lv in ("semester", "pre_primary", "primary", "secondary") else ""


def level_bucket(grade: object, book_series: str = "") -> str:
    low = (book_series or "").lower()
    try:
        g = int(grade) if grade is not None else -1
    except (TypeError, ValueError):
        g = -1
    if g == 0 or "tiền tiểu học" in low or "hành trang" in low:
        return "pre_primary"
    if any(k in low for k in ("toeic", "ielts", "thpt", "tốt nghiệp", "vào lớp 10", "hsk", "jlpt", "topik")):
        return "other"
    if 1 <= g <= 5:
        return "primary"
    if 6 <= g <= 9:
        return "secondary"
    return "other"


def matches_level(grade: object, book_series: str, level: str, unit_name: str = "") -> bool:
    lv = normalize_level(level)
    if not lv:
        return True
    if lv == "semester":
        u = (unit_name or "").lower()
        return any(k in u for k in ("học kỳ", "học kì", "cuối kỳ", "cuối kì", "giữa kỳ", "giữa kì"))
    return level_bucket(grade, book_series) == lv


def append_student_mode(url: str) -> str:
    u = (url or "/").strip()
    if "mode=student" in u:
        return u
    return f"{u}&mode=student" if "?" in u else f"{u}?mode=student"


def infer_subject_pill(book_series: str, grade: object) -> Tuple[str, str]:
    low = (book_series or "").lower()
    try:
        g = int(grade) if grade is not None else 0
    except (TypeError, ValueError):
        g = 0
    if g == 0 or "tiền tiểu học" in low or "hành trang" in low:
        return "Tiền tiểu học", "pill-pink"
    if "toán" in low:
        return (f"Toán {g}" if g > 0 else "Toán"), "pill-blue"
    if "khoa học tự nhiên" in low or "khtn" in low:
        return (f"KHTN {g}" if g > 0 else "KHTN"), "pill-teal"
    if "tiếng việt" in low:
        return (f"Tiếng Việt {g}" if g > 0 else "Tiếng Việt"), "pill-orange"
    if any(k in low for k in ("hsk", "hán", "trung")):
        return (f"Tiếng Trung HSK {g}" if g > 0 else "Tiếng Trung"), "pill-red"
    if any(k in low for k in ("jlpt", "minna", "nhật")):
        return (f"Tiếng Nhật N{g}" if g > 0 else "Tiếng Nhật"), "pill-purple"
    if any(k in low for k in ("topik", "tiếng hàn")):
        return (f"Tiếng Hàn {g}" if g > 0 else "Tiếng Hàn"), "pill-indigo"
    if "toeic" in low:
        return "TOEIC", "pill-indigo"
    if "ielts" in low:
        return "IELTS", "pill-purple"
    if "toefl" in low:
        return "TOEFL", "pill-blue"
    if "cambridge" in low:
        return "Cambridge", "pill-teal"
    return (f"Tiếng Anh {g}" if 1 <= g <= 12 else "Tiếng Anh"), "pill-green"


def enrich_card(entry: dict) -> dict:
    pill_text, pill_cls = infer_subject_pill(entry.get("book_series", ""), entry.get("grade"))
    return {
        **entry,
        "subject_pill": pill_text,
        "subject_pill_cls": pill_cls,
        "level_bucket": level_bucket(entry.get("grade"), entry.get("book_series", "")),
        "student_url": append_student_mode(entry.get("url", "/")),
    }


def build_catalog_ux_context(items: List[dict], exam_repo: dict, active_level: str = "") -> dict:
    lv = normalize_level(active_level)
    filtered_items = [
        enrich_card(it) for it in items
        if matches_level(it.get("grade"), it.get("book_series", ""), lv, it.get("unit_name", ""))
    ]
    enriched_exams = [enrich_card(ex) for ex in exam_repo.get("exams", [])]
    return {
        "items": filtered_items,
        "exam_repo": {**exam_repo, "exams": enriched_exams},
        "level_tabs": LEVEL_TABS,
        "active_level": lv,
        "featured_packs": FEATURED_PACKS,
    }
