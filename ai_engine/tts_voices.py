"""
NGĂN 2 — DANH MỤC GIỌNG ĐỌC HYBRID TTS & CHUẨN HÓA TỐC ĐỘ THEO KHỐI LỚP
=======================================================================
- Chỉ hỗ trợ đúng 5 ngôn ngữ: Tiếng Anh (en), Tiếng Nhật (ja), Tiếng Hàn (ko),
  Tiếng Việt (vi), Tiếng Trung (zh).
- Định nghĩa Voice Profiles (kể cả pha trộn vector Kokoro 0.7*af_heart + 0.3*af_bella)
  và tốc độ đọc chuẩn theo khối lớp (Tiểu học 0.88x, THCS/THPT/TOEIC 0.96x).
"""
from typing import Dict, List, Optional, Tuple

SUPPORTED_LANGUAGES = ("en", "ja", "ko", "vi", "zh")

VOICE_PROFILES: Dict[str, List[Dict[str, object]]] = {
    "en": [
        {
            "id": "en_female_warm",
            "label": "Cô giáo Mỹ ấm áp (Tiểu học — Heart + Bella)",
            "gender": "female",
            "engine": "kokoro",
            "blend": {"af_heart": 0.7, "af_bella": 0.3},
            "kokoro_lang": "en-us",
            "sample": "Number 1. Listen carefully and circle the word: elephant.",
        },
        {
            "id": "en_female_uk",
            "label": "Cô giáo Anh-Anh chuẩn (Cambridge / Global Success)",
            "gender": "female",
            "engine": "kokoro",
            "kokoro_voice": "bf_emma",
            "kokoro_lang": "en-gb",
            "sample": "Hello class! Today we are learning Unit 4: Our Bodies.",
        },
        {
            "id": "en_male_clear",
            "label": "Thầy giáo Mỹ – Anh đối thoại (Michael & George)",
            "gender": "male",
            "engine": "kokoro",
            "blend": {"am_michael": 0.65, "bm_george": 0.35},
            "kokoro_lang": "en-us",
            "sample": "Good morning! Please listen to the conversation and choose the best answer.",
        },
    ],
    "ja": [
        {
            "id": "jf_alpha",
            "label": "Cô giáo Nhật chuẩn Tokyo (Alpha — Nữ)",
            "gender": "female",
            "engine": "kokoro",
            "kokoro_voice": "jf_alpha",
            "kokoro_lang": "ja",
            "sample": "こんにちは。次の文を読んで、正しい答えを選んでください。",
        },
        {
            "id": "jm_kumo",
            "label": "Thầy giáo Nhật trầm rõ (Kumo — Nam)",
            "gender": "male",
            "engine": "kokoro",
            "kokoro_voice": "jm_kumo",
            "kokoro_lang": "ja",
            "sample": "はじめまして。わたしはベトナムから来ました。",
        },
    ],
    "ko": [
        {
            "id": "kf_sarah",
            "label": "Cô giáo Hàn chuẩn Seoul (Sarah — Nữ)",
            "gender": "female",
            "engine": "kokoro",
            "blend": {"jf_alpha": 0.6, "af_sarah": 0.4},
            "kokoro_lang": "ko",
            "sample": "안녕하세요? 다음을 잘 듣고 알맞은 것을 고르십시오.",
        },
        {
            "id": "km_kevin",
            "label": "Thầy giáo Hàn rõ chữ (Kevin — Nam)",
            "gender": "male",
            "engine": "kokoro",
            "blend": {"jm_kumo": 0.6, "am_michael": 0.4},
            "kokoro_lang": "ko",
            "sample": "반갑습니다. 오늘 한국어 발음을 연습해 봅시다.",
        },
    ],
    "vi": [
        {
            "id": "vi_female_north",
            "label": "Cô giáo Miền Bắc truyền cảm (Ngọc Huyền / Mai Anh)",
            "gender": "female",
            "engine": "vieneu",
            "vieneu_candidates": ["Ngọc Huyền", "Mai Anh", "Trúc Ly", "Xuân Tiên"],
            "sample": "Các em hãy lắng nghe thật kỹ và khoanh tròn vào đáp án đúng nhé.",
        },
        {
            "id": "vi_female_south",
            "label": "Cô giáo Miền Nam dịu dàng (Thùy Dung / Ái Hân)",
            "gender": "female",
            "engine": "vieneu",
            "vieneu_candidates": ["Thùy Dung", "Ái Hân", "Mỹ Duyên", "Doan"],
            "sample": "Chào các em, hôm nay cô trò mình cùng luyện đọc bài tập tiếng Việt nhé.",
        },
        {
            "id": "vi_male_north",
            "label": "Thầy giáo Miền Bắc rõ ràng (Hải Đăng / Minh Quân)",
            "gender": "male",
            "engine": "vieneu",
            "vieneu_candidates": ["Hải Đăng", "Minh Quân", "Anh Khôi", "Hữu Quân"],
            "sample": "Đọc đoạn văn sau và trả lời các câu hỏi bên dưới.",
        },
    ],
    "zh": [
        {
            "id": "zf_xiaobei",
            "label": "Cô giáo Bắc Kinh chuẩn (Xiaobei — Nữ)",
            "gender": "female",
            "engine": "kokoro",
            "kokoro_voice": "zf_xiaobei",
            "kokoro_lang": "cmn",
            "sample": "你好！请听录音，选择正确的答案。",
        },
        {
            "id": "zm_yunjian",
            "label": "Thầy giáo Phổ thông chuẩn (Yunjian — Nam)",
            "gender": "male",
            "engine": "kokoro",
            "kokoro_voice": "zm_yunjian",
            "kokoro_lang": "cmn",
            "sample": "千里之行，始于足下。我们一起学习汉语吧。",
        },
    ],
}

VOICE_INDEX: Dict[str, Dict[str, object]] = {
    str(v["id"]): {**v, "language": lang}
    for lang, items in VOICE_PROFILES.items()
    for v in items
}

DEFAULT_VOICE_BY_LANG: Dict[str, str] = {
    "en": "en_female_warm",
    "ja": "jf_alpha",
    "ko": "kf_sarah",
    "vi": "vi_female_north",
    "zh": "zf_xiaobei",
}

ALTERNATE_GENDER_VOICE: Dict[Tuple[str, str], str] = {
    ("en", "female"): "en_female_warm",
    ("en", "male"): "en_male_clear",
    ("ja", "female"): "jf_alpha",
    ("ja", "male"): "jm_kumo",
    ("ko", "female"): "kf_sarah",
    ("ko", "male"): "km_kevin",
    ("vi", "female"): "vi_female_north",
    ("vi", "male"): "vi_male_north",
    ("zh", "female"): "zf_xiaobei",
    ("zh", "male"): "zm_yunjian",
}


def normalize_lang_code(raw_lang: Optional[str]) -> str:
    s = (raw_lang or "en").strip().lower()
    if s.startswith("ja") or "nhật" in s or "日本" in s:
        return "ja"
    if s.startswith("ko") or "hàn" in s or "한국" in s:
        return "ko"
    if s.startswith("vi") or "việt" in s:
        return "vi"
    if s.startswith("zh") or s.startswith("cmn") or "trung" in s or "hán" in s or "中文" in s:
        return "zh"
    return "en"


def resolve_calibrated_speed(grade: Optional[int] = None, explicit_speed: Optional[float] = None) -> float:
    if explicit_speed is not None:
        try:
            val = float(explicit_speed)
            if 0.5 <= val <= 1.6:
                return round(min(1.35, max(0.65, val)), 2)
        except (TypeError, ValueError):
            pass
    try:
        g = int(grade) if grade is not None else 6
    except (TypeError, ValueError):
        g = 6
    return 0.88 if g <= 5 else 0.96


def resolve_voice_profile(lang: str, voice_id: Optional[str] = None) -> Dict[str, object]:
    norm_lang = normalize_lang_code(lang)
    if voice_id and voice_id in VOICE_INDEX:
        prof = VOICE_INDEX[voice_id]
        if prof["language"] == norm_lang:
            return prof
    default_id = DEFAULT_VOICE_BY_LANG.get(norm_lang, "en_female_warm")
    return VOICE_INDEX[default_id]


