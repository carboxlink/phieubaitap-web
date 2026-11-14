import os, re, json, time, uuid, random
from pathlib import Path

os.environ["LITELLM_LOCAL_MODEL_COST_MAP"] = "True"

from config import settings
import db_router
from ai_engine.schemas import WorksheetSchema
from ai_engine.prompts import SYSTEM_PROMPT_CACHEABLE

_client = None
_MCQ_FALLBACK_OPTIONS = ["a", "an", "is", "are"]
_VI_OUTSIDE_PAREN_RE = re.compile(r"[ăằắẳẵặâầấẩẫậđêềếểễệôồốổỗộơờớởỡợưừứửữựảãạẻẽẹỉĩịỏõọủũụỳỷỹỵ]", re.I)
_PAREN_RE = re.compile(r"[（(][^()（）]*[)）]")


def get_ai_client():
    global _client
    if _client is None:
        import instructor
        from litellm import completion
        _client = instructor.from_litellm(completion)
    return _client


def load_catalog() -> dict:
    return json.loads(Path("data/sgk_catalog.json").read_text(encoding="utf-8"))


def load_question_pool() -> dict:
    """Xuất toàn bộ kho đề {'Sách|Lớp|Unit': pool} từ Database (dùng cho công cụ kiểm toán)."""
    return db_router.export_pool()


def _has_vi_outside_gloss(text: str) -> bool:
    return bool(_VI_OUTSIDE_PAREN_RE.search(_PAREN_RE.sub("", str(text or ""))))


def _sanitize_mcq(q: dict) -> dict:
    """Đảm bảo câu trắc nghiệm đủ 4 lựa chọn và correct_option_index hợp lệ."""
    item = dict(q)
    options = [str(o).strip() for o in item.get("options", [])]
    try:
        correct_idx = int(item.get("correct_option_index", 0))
    except (TypeError, ValueError):
        correct_idx = 0
    if correct_idx < 0 or correct_idx >= len(options):
        correct_idx = 0
    fillers = [o for o in _MCQ_FALLBACK_OPTIONS if o.lower() not in {x.lower() for x in options}]
    while len(options) < 4:
        filler = fillers.pop(0) if fillers else f"option {len(options) + 1}"
        options.append(filler)
    item["options"] = options[:4]
    item["correct_option_index"] = correct_idx
    return item


def _sanitize_fill(f: dict) -> dict:
    """Chuẩn hóa first_letter_hint khớp đáp án, giữ nguyên Pinyin/Kana của kho CJK."""
    item = dict(f)
    correct = str(item.get("correct_word", "")).strip()
    hint = str(item.get("first_letter_hint", "")).strip()
    if not correct:
        return item
    item["correct_word"] = correct
    if not hint:
        item["first_letter_hint"] = correct[0]
        return item
    first = correct[0]
    if first.lower() in hint.lower() or correct.lower() in hint.lower():
        return item
    if first.isascii() and first.isalpha():
        item["first_letter_hint"] = first
    return item


def _sample_unique(items: list, k: int, key_fn) -> list:
    """Chọn ngẫu nhiên tối đa k phần tử có khóa chuẩn hóa không trùng (chống trùng Nối / Word Bank)."""
    shuffled = list(items)
    random.shuffle(shuffled)
    picked, seen = [], set()
    for it in shuffled:
        key = str(key_fn(it) or "").strip().lower()
        if key not in seen:
            seen.add(key)
            picked.append(it)
            if len(picked) == k:
                return picked
    for it in shuffled:
        if it not in picked and len(picked) < k:
            picked.append(it)
    return picked


def _sample_prefer_native(items: list, k: int, text_fn, is_vi_book: bool) -> list:
    """Với sách ngoại ngữ, ưu tiên lấy câu không có lời dẫn tiếng Việt ngoài ngoặc."""
    if is_vi_book or not items:
        return random.sample(items, min(k, len(items)))
    native = [x for x in items if not _has_vi_outside_gloss(text_fn(x))]
    rest = [x for x in items if _has_vi_outside_gloss(text_fn(x))]
    random.shuffle(native)
    random.shuffle(rest)
    return (native + rest)[:min(k, len(items))]


def mix_worksheet_from_library(book: str, grade: int, unit_name: str) -> dict:
    """Trộn ngẫu nhiên từ Thư viện gốc (0đ chi phí API, không trùng lặp)."""
    start_t = time.time()
    pool = db_router.load_unit_pool(book, grade, unit_name)
    is_vi_book = detect_language_label(book) == "🇻🇳 Tiếng Việt"

    if pool:
        traces = _sample_unique(pool["tracing_pool"], 4, lambda t: t.get("word"))
        raw_matches = _sample_unique(pool["matching_pool"], 4, lambda m: m.get("a"))
        right_answers = [m["a"] for m in raw_matches]
        random.shuffle(right_answers)
        letters = ["A", "B", "C", "D"]
        matching_sec = []
        for idx, m in enumerate(raw_matches):
            correct_idx = right_answers.index(m["a"])
            matching_sec.append({
                "id": idx + 1,
                "left_column_word": m["q"],
                "right_column_match": f"{letters[idx]}. {right_answers[idx]}",
                "correct_match_letter": letters[correct_idx]
            })

        mcqs_picked = _sample_prefer_native(
            pool["mcq_pool"], 4,
            lambda q: f"{q.get('question_stem', '')} {' '.join(q.get('options', []))}",
            is_vi_book
        )
        mcq_sec = [{"id": i + 1, **_sanitize_mcq(q)} for i, q in enumerate(mcqs_picked)]

        fills_picked = _sample_unique(pool["fill_pool"], 4, lambda f: f.get("correct_word"))
        fills_picked = [_sanitize_fill(f) for f in fills_picked]
        wb = [f["correct_word"] for f in fills_picked]
        random.shuffle(wb)
        fill_sec = {
            "word_bank": wb,
            "questions": [{"id": i + 1, **f} for i, f in enumerate(fills_picked)]
        }

        scrams_picked = _sample_prefer_native(
            pool["scramble_pool"], 3, lambda s: s.get("scrambled_text", ""), is_vi_book
        )
        scram_sec = [{"id": i + 1, **s} for i, s in enumerate(scrams_picked)]
        read_candidates = _sample_prefer_native(
            pool["reading_pool"], 1,
            lambda r: " ".join(q.get("question", "") for q in r.get("questions", [])),
            is_vi_book
        )
        read_sec = read_candidates[0] if read_candidates else random.choice(pool["reading_pool"])

        ws_obj = WorksheetSchema(
            worksheet_title=f"PHIẾU BÀI TẬP - {unit_name.upper()}",
            book_series=book,
            grade=grade,
            unit_topic=unit_name,
            audio_vocabulary_list=[t["word"] for t in traces] + [m["q"] for m in raw_matches[:2]],
            tracing_section=traces,
            matching_section=matching_sec,
            mcq_section=mcq_sec,
            fill_blank_section=fill_sec,
            scramble_section=scram_sec,
            reading_section=read_sec
        )
    else:
        u_info = load_catalog().get(book, {}).get(str(grade), {}).get(unit_name, {})
        vocabs = list(u_info.get("vocab", ["apple", "book", "cat", "dog", "pen", "bag"]))
        random.shuffle(vocabs)
        vocabs = (vocabs + ["desk", "chair", "ruler", "pencil"])[:6]
        grammars = u_info.get("grammar", ["What is this? - It is a...", "How are you?"])
        ws_obj = WorksheetSchema(
            worksheet_title=f"PHIẾU BÀI TẬP - {unit_name.upper()}", book_series=book, grade=grade,
            unit_topic=unit_name, audio_vocabulary_list=vocabs[:6],
            tracing_section=[{"word": w, "phonetic": f"/{w}/", "meaning_vi": "từ vựng SGK", "image_keyword": w} for w in vocabs[:4]],
            matching_section=[
                {"id": 1, "left_column_word": grammars[0], "right_column_match": f"A. Yes, it is a {vocabs[1]}.", "correct_match_letter": "B"},
                {"id": 2, "left_column_word": f"Is this your {vocabs[1]}?", "right_column_match": f"B. It is a {vocabs[0]}.", "correct_match_letter": "A"},
                {"id": 3, "left_column_word": f"Spell '{vocabs[2]}', please!", "right_column_match": "C. Fine, thank you!", "correct_match_letter": "D"},
                {"id": 4, "left_column_word": "How are you today?", "right_column_match": f"D. {'-'.join(list(vocabs[2].upper()))}.", "correct_match_letter": "C"}
            ],
            mcq_section=[
                {"id": 1, "question_stem": f"Look! It is ______ {vocabs[0]}.", "options": ["a", "are", "two", "am"], "correct_option_index": 0, "explanation_vi": f"Danh từ số ít '{vocabs[0]}' đi với mạo từ."},
                {"id": 2, "question_stem": f"What ______ this? - It's my {vocabs[1]}.", "options": ["am", "is", "are", "be"], "correct_option_index": 1, "explanation_vi": "Chủ ngữ 'this' đi với 'is'."},
                {"id": 3, "question_stem": f"I have a new ______ ({vocabs[2]}).", "options": [vocabs[2], "go", "sit", "are"], "correct_option_index": 0, "explanation_vi": f"Điền danh từ '{vocabs[2]}'."},
                {"id": 4, "question_stem": f"Do you like your {vocabs[3]}?", "options": ["Yes, I do.", "Goodbye", "No, I am", "Thank"], "correct_option_index": 0, "explanation_vi": "Câu hỏi 'Do you...' trả lời 'Yes, I do.'"}
            ],
            fill_blank_section={"word_bank": vocabs[:4], "questions": [{"id": i + 1, "sentence_with_blank": f"This is my _________ ({vocabs[i]}).", "correct_word": vocabs[i], "first_letter_hint": vocabs[i][0]} for i in range(4)]},
            scramble_section=[
                {"id": 1, "scrambled_text": f"is / This / my / {vocabs[0]} / .", "correct_sentence": f"This is my {vocabs[0]}."},
                {"id": 2, "scrambled_text": f"have / I / a / {vocabs[1]} / .", "correct_sentence": f"I have a {vocabs[1]}."},
                {"id": 3, "scrambled_text": "name / What / is / your / ?", "correct_sentence": "What is your name?"}
            ],
            reading_section={"passage_title": "Read and answer", "passage_text": f"Hello! My name is Nam. I am in grade {grade}. Today we learn {unit_name}. I know the words: {vocabs[0]}, {vocabs[1]}, {vocabs[2]} and {vocabs[3]}.",
                "questions": [{"id": 1, "question": "What grade is Nam in?", "answer": f"He is in grade {grade}."}, {"id": 2, "question": "What words does he know?", "answer": f"He knows {vocabs[0]}, {vocabs[1]}, {vocabs[2]} and {vocabs[3]}."}]}
        )

    return {"id": uuid.uuid4().hex[:8], "worksheet": ws_obj, "prompt_tokens": 0, "completion_tokens": 0,
            "ai_cost_vnd": 0.0, "generation_time_ms": int((time.time() - start_t) * 1000)}


def create_worksheet_ai(book: str, grade: int, unit_name: str, custom_prompt: str = "") -> dict:
    """Chế độ AI Pro dành riêng cho khách hàng trả phí (Tùy biến theo yêu cầu riêng)."""
    if not custom_prompt and (settings.USE_MOCK_DATA or not settings.DEEPSEEK_API_KEY):
        return mix_worksheet_from_library(book, grade, unit_name)

    start_t = time.time()
    if settings.DEEPSEEK_API_KEY and not settings.USE_MOCK_DATA:
        catalog = load_catalog()
        unit_info = catalog.get(book, {}).get(str(grade), {}).get(unit_name, {})
        user_prompt = (
            f"Tạo phiếu bài tập A4 cho: {book} - Lớp {grade} - {unit_name}.\n"
            f"Từ vựng gốc: {', '.join(unit_info.get('vocab', []))}\n"
            f"Yêu cầu chuyên sâu của Giáo viên VIP: {custom_prompt or 'Bám sát chuẩn SGK'}"
        )
        ws_obj, raw_resp = get_ai_client().chat.completions.create_with_completion(
            model="deepseek/deepseek-chat",
            api_key=settings.DEEPSEEK_API_KEY,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT_CACHEABLE},
                {"role": "user", "content": user_prompt}
            ],
            response_model=WorksheetSchema,
            max_retries=2
        )
        usage = getattr(raw_resp, "usage", None)
        p_tok = getattr(usage, "prompt_tokens", 350)
        c_tok = getattr(usage, "completion_tokens", 750)
        ai_cost_vnd = round((p_tok * 0.004 + c_tok * 0.012), 2)
    else:
        res = mix_worksheet_from_library(book, grade, unit_name)
        ws_obj = res["worksheet"]
        if custom_prompt:
            ws_obj.worksheet_title = f"[AI PRO] {ws_obj.worksheet_title} ({custom_prompt[:25]})"
        p_tok, c_tok, ai_cost_vnd = 350, 700, 11.5

    return {
        "id": uuid.uuid4().hex[:8],
        "worksheet": ws_obj,
        "prompt_tokens": p_tok,
        "completion_tokens": c_tok,
        "ai_cost_vnd": ai_cost_vnd,
        "generation_time_ms": int((time.time() - start_t) * 1000)
    }


def get_available_units_tree() -> dict:
    """Lấy toàn bộ danh sách Bộ sách -> Lớp -> Unit từ cả Blueprint và Question Pool."""
    tree = {}
    bp_path = Path("data/curriculum_blueprint.json")
    if bp_path.exists():
        bp = json.loads(bp_path.read_text(encoding="utf-8"))
        for b, grades in bp.items():
            tree.setdefault(b, {})
            for g, units in grades.items():
                tree[b].setdefault(str(g), [])
                for u in units.keys():
                    if u not in tree[b][str(g)]:
                        tree[b][str(g)].append(u)

    for key in db_router.list_pool_keys():
        parts = key.split("|")
        if len(parts) == 3:
            b, g, u = parts[0], str(parts[1]), parts[2]
            tree.setdefault(b, {}).setdefault(g, [])
            if u not in tree[b][g]:
                tree[b][g].insert(0, u)
    return tree


def detect_language_label(book_name: str) -> str:
    b = (book_name or "").lower()
    if "trung" in b or "hsk" in b or "hán" in b:
        return "🇨🇳 Tiếng Trung"
    if "nhật" in b or "minna" in b or "jlpt" in b:
        return "🇯🇵 Tiếng Nhật"
    if "hàn" in b or "topik" in b:
        return "🇰🇷 Tiếng Hàn"
    if "tiếng việt" in b:
        return "🇻🇳 Tiếng Việt"
    return "🇬🇧 Tiếng Anh"


def get_language_curriculum_tree() -> dict:
    lang_tree = {}
    for book, grades in get_available_units_tree().items():
        lang_tree.setdefault(detect_language_label(book), {})[book] = grades
    return lang_tree
