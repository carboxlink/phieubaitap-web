import re, json, time, uuid, random
from typing import Optional

from core.config import BASE_DIR
from core import db_router
from ai_engine.exam_pool import build_expanded_pool, build_worksheet_title, compose_reading_section, get_exam_style_quotas, natural_unit_sort_key
from ai_engine.schemas import WorksheetSchema

_MCQ_FALLBACK_OPTIONS = ["a", "an", "is", "are"]
_VI_OUTSIDE_PAREN_RE = re.compile(r"[ăằắẳẵặâầấẩẫậđêềếểễệôồốổỗộơờớởỡợưừứửữựảãạẻẽẹỉĩịỏõọủũụỳỷỹỵ]", re.I)
_PAREN_RE = re.compile(r"[（(][^()（）]*[)）]")


def load_catalog() -> dict:
    return json.loads((BASE_DIR / "data" / "sgk_catalog.json").read_text(encoding="utf-8"))


def load_question_pool() -> dict:
    """Xuất toàn bộ kho đề {'Sách|Lớp|Unit': pool} từ Database (dùng cho công cụ kiểm toán)."""
    return db_router.export_pool()


def _has_vi_outside_gloss(text: str) -> bool:
    return bool(_VI_OUTSIDE_PAREN_RE.search(_PAREN_RE.sub("", str(text or ""))))


def _sanitize_mcq(q: dict) -> dict:
    """Đảm bảo câu trắc nghiệm đủ 4 lựa chọn, đảo vị trí A/B/C/D và giữ đúng đáp án."""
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
    opts4 = options[:4]
    if not any(re.search(r"\b(all|both|none of the above)\b", x, re.I) for x in opts4):
        pairs = [(opt, idx == correct_idx) for idx, opt in enumerate(opts4)]
        random.shuffle(pairs)
        opts4 = [p[0] for p in pairs]
        correct_idx = next((i for i, p in enumerate(pairs) if p[1]), 0)
    item["options"] = opts4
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


def _sample_unique(items: list, k: int, key_fn, preserve_priority: bool = False, exclude_keys: Optional[set] = None) -> list:
    """Chọn tối đa k phần tử không trùng khóa; ưu tiên bỏ qua các khóa đã dùng ở đề trước."""
    if k <= 0 or not items:
        return []
    source = list(items)
    if not preserve_priority:
        random.shuffle(source)
    if exclude_keys:
        fresh = [it for it in source if str(key_fn(it) or "").strip().lower() not in exclude_keys]
        stale = [it for it in source if str(key_fn(it) or "").strip().lower() in exclude_keys]
        source = fresh + stale
    picked, seen = [], set()
    for it in source:
        key = str(key_fn(it) or "").strip().lower()
        if key not in seen:
            seen.add(key)
            picked.append(it)
            if len(picked) == k:
                break
    if len(picked) < k:
        for it in source:
            if it not in picked and len(picked) < k:
                picked.append(it)
    if exclude_keys is not None:
        exclude_keys.update(str(key_fn(it) or "").strip().lower() for it in picked)
    if preserve_priority:
        random.shuffle(picked)
    return picked


def _sample_prefer_native(items: list, k: int, text_fn, is_vi_book: bool, preserve_priority: bool = False, exclude_keys: Optional[set] = None) -> list:
    """Với sách ngoại ngữ, ưu tiên lấy câu không có lời dẫn tiếng Việt ngoài ngoặc và tránh lặp đề trước."""
    if k <= 0 or not items:
        return []
    if is_vi_book:
        ordered = list(items) if preserve_priority else random.sample(items, len(items))
    else:
        native = [x for x in items if not _has_vi_outside_gloss(text_fn(x))]
        rest = [x for x in items if _has_vi_outside_gloss(text_fn(x))]
        if not preserve_priority:
            random.shuffle(native)
            random.shuffle(rest)
        ordered = native + rest
    if exclude_keys:
        fresh = [x for x in ordered if str(text_fn(x) or "").strip().lower() not in exclude_keys]
        stale = [x for x in ordered if str(text_fn(x) or "").strip().lower() in exclude_keys]
        ordered = fresh + stale
    picked = ordered[:min(k, len(ordered))]
    if exclude_keys is not None:
        exclude_keys.update(str(text_fn(x) or "").strip().lower() for x in picked)
    if preserve_priority:
        random.shuffle(picked)
    return picked


def mix_worksheet_from_library(book: str, grade: int, unit_name: str, style: str = "standard", exclude_keys: Optional[set] = None) -> dict:
    """Trộn ngẫu nhiên từ Kho đề chuẩn theo đúng định mức đầy đủ 100% câu hỏi của từng kỳ thi."""
    start_t, book = time.time(), db_router.canonical_book_name(book, grade)
    is_exam = (style or "").strip().startswith("exam_")
    pool = build_expanded_pool(book, grade, unit_name, style=style)
    is_vi_book = is_vietnamese_subject(book)
    q_cfg = get_exam_style_quotas(style, grade, book=book, is_vi_book=is_vi_book)
    ws_title = build_worksheet_title(unit_name, style)

    if pool:
        traces = _sample_unique(pool["tracing_pool"], q_cfg["trace"], lambda t: t.get("word"), preserve_priority=is_exam, exclude_keys=exclude_keys)
        raw_matches = _sample_unique(pool["matching_pool"], min(26, q_cfg["match"]), lambda m: m.get("a"), preserve_priority=is_exam, exclude_keys=exclude_keys)
        right_answers = [m["a"] for m in raw_matches]
        random.shuffle(right_answers)
        letters = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")[:len(raw_matches)]
        matching_sec = [
            {"id": idx + 1, "left_column_word": m["q"], "right_column_match": f"{letters[idx]}. {right_answers[idx]}",
             "correct_match_letter": letters[right_answers.index(m["a"])]}
            for idx, m in enumerate(raw_matches)
        ]
        fills_picked = [
            _sanitize_fill(f)
            for f in _sample_unique(pool["fill_pool"], q_cfg["fill"], lambda f: f.get("correct_word"), preserve_priority=is_exam, exclude_keys=exclude_keys)
        ]
        wb = [f["correct_word"] for f in fills_picked]
        random.shuffle(wb)
        fill_sec = {"word_bank": wb, "questions": [{"id": i + 1, **f} for i, f in enumerate(fills_picked)]}
        scrams_picked = _sample_prefer_native(
            pool["scramble_pool"], q_cfg["scram"], lambda s: s.get("scrambled_text", ""), is_vi_book, preserve_priority=is_exam, exclude_keys=exclude_keys)
        scram_sec = [{"id": i + 1, **s} for i, s in enumerate(scrams_picked)]

        read_need = max(1, int(q_cfg.get("read_q", 2)))
        read_candidates = _sample_prefer_native(
            pool["reading_pool"], max(1, (read_need + 1) // 2 + 2),
            lambda r: " ".join(q.get("question", "") for q in r.get("questions", [])),
            is_vi_book, preserve_priority=is_exam, exclude_keys=exclude_keys,
        )
        read_sec = compose_reading_section(read_candidates or pool["reading_pool"], read_need)
        read_q_cnt = len(read_sec.get("questions", [])) if isinstance(read_sec, dict) else 0

        mcq_quota = q_cfg["mcq"]
        if q_cfg["target"] > 0:
            active_secs = q_cfg.get("active_secs", ("trace", "match", "mcq", "fill", "scram", "read"))
            sec_counts = {
                "trace": len(traces), "match": len(matching_sec),
                "fill": len(fills_picked), "scram": len(scram_sec), "read": read_q_cnt,
            }
            non_mcq = sum(sec_counts[s] for s in active_secs if s in sec_counts)
            mcq_quota = max(4, q_cfg["target"] - non_mcq)

        mcqs_picked = _sample_prefer_native(
            pool["mcq_pool"], mcq_quota,
            lambda q: f"{q.get('question_stem', '')} {' '.join(q.get('options', []))}",
            is_vi_book, preserve_priority=is_exam, exclude_keys=exclude_keys,
        )
        mcq_sec = [{"id": i + 1, **_sanitize_mcq(q)} for i, q in enumerate(mcqs_picked)]
        ws_obj = WorksheetSchema(
            worksheet_title=ws_title, book_series=book, grade=grade, unit_topic=unit_name,
            audio_vocabulary_list=[t["word"] for t in traces[:6]] + [m["q"] for m in raw_matches[:2]],
            tracing_section=traces, matching_section=matching_sec, mcq_section=mcq_sec,
            fill_blank_section=fill_sec, scramble_section=scram_sec, reading_section=read_sec,
        )
    else:
        u_info = load_catalog().get(book, {}).get(str(grade), {}).get(unit_name, {})
        vocabs = list(u_info.get("vocab", ["apple", "book", "cat", "dog", "pen", "bag"]))
        random.shuffle(vocabs)
        vocabs = (vocabs + ["desk", "chair", "ruler", "pencil"])[:6]
        grammars = u_info.get("grammar", ["What is this? - It is a...", "How are you?"])
        ws_obj = WorksheetSchema(
            worksheet_title=ws_title, book_series=book, grade=grade,
            unit_topic=unit_name, audio_vocabulary_list=vocabs[:6],
            tracing_section=[{"word": w, "phonetic": f"/{w}/", "meaning_vi": "từ vựng SGK", "image_keyword": w} for w in vocabs[:4]],
            matching_section=[
                {"id": 1, "left_column_word": grammars[0], "right_column_match": f"A. Yes, it is a {vocabs[1]}.", "correct_match_letter": "B"},
                {"id": 2, "left_column_word": f"Is this your {vocabs[1]}?", "right_column_match": f"B. It is a {vocabs[0]}.", "correct_match_letter": "A"},
                {"id": 3, "left_column_word": f"Spell '{vocabs[2]}', please!", "right_column_match": "C. Fine, thank you!", "correct_match_letter": "D"},
                {"id": 4, "left_column_word": "How are you today?", "right_column_match": f"D. {'-'.join(list(vocabs[2].upper()))}.", "correct_match_letter": "C"},
            ],
            mcq_section=[
                {"id": 1, "question_stem": f"Look! It is ______ {vocabs[0]}.", "options": ["a", "are", "two", "am"], "correct_option_index": 0, "explanation_vi": f"Danh từ số ít '{vocabs[0]}' đi với mạo từ."},
                {"id": 2, "question_stem": f"What ______ this? - It's my {vocabs[1]}.", "options": ["am", "is", "are", "be"], "correct_option_index": 1, "explanation_vi": "Chủ ngữ 'this' đi với 'is'."},
                {"id": 3, "question_stem": f"I have a new ______ ({vocabs[2]}).", "options": [vocabs[2], "go", "sit", "are"], "correct_option_index": 0, "explanation_vi": f"Điền danh từ '{vocabs[2]}'."},
                {"id": 4, "question_stem": f"Do you like your {vocabs[3]}?", "options": ["Yes, I do.", "Goodbye", "No, I am", "Thank"], "correct_option_index": 0, "explanation_vi": "Câu hỏi 'Do you...' trả lời 'Yes, I do.'"},
            ],
            fill_blank_section={"word_bank": vocabs[:4], "questions": [{"id": i + 1, "sentence_with_blank": f"This is my _________ ({vocabs[i]}).", "correct_word": vocabs[i], "first_letter_hint": vocabs[i][0]} for i in range(4)]},
            scramble_section=[
                {"id": 1, "scrambled_text": f"is / This / my / {vocabs[0]} / .", "correct_sentence": f"This is my {vocabs[0]}."},
                {"id": 2, "scrambled_text": f"have / I / a / {vocabs[1]} / .", "correct_sentence": f"I have a {vocabs[1]}."},
                {"id": 3, "scrambled_text": "name / What / is / your / ?", "correct_sentence": "What is your name?"},
            ],
            reading_section={"passage_title": "Read and answer", "passage_text": f"Hello! My name is Nam. I am in grade {grade}. Today we learn {unit_name}. I know the words: {vocabs[0]}, {vocabs[1]}, {vocabs[2]} and {vocabs[3]}.",
                "questions": [{"id": 1, "question": "What grade is Nam in?", "answer": f"He is in grade {grade}."}, {"id": 2, "question": "What words does he know?", "answer": f"He knows {vocabs[0]}, {vocabs[1]}, {vocabs[2]} and {vocabs[3]}."}]},
        )

    return {"id": uuid.uuid4().hex[:8], "worksheet": ws_obj, "prompt_tokens": 0, "completion_tokens": 0,
            "ai_cost_vnd": 0.0, "generation_time_ms": int((time.time() - start_t) * 1000)}


def get_available_units_tree() -> dict:
    """Lấy toàn bộ danh sách Bộ sách -> Lớp -> Unit từ cả Blueprint và Question Pool."""
    tree = {}
    bp_path = BASE_DIR / "data" / "curriculum_blueprint.json"
    if bp_path.exists():
        for b, grades in json.loads(bp_path.read_text(encoding="utf-8")).items():
            for g, units in grades.items():
                lst = tree.setdefault(b, {}).setdefault(str(g), [])
                lst.extend(u for u in units.keys() if u not in lst)
    for key in db_router.list_pool_keys():
        parts = key.split("|")
        if len(parts) == 3:
            lst = tree.setdefault(parts[0], {}).setdefault(str(parts[1]), [])
            if parts[2] not in lst:
                lst.append(parts[2])
    for grades in tree.values():
        for g in grades:
            grades[g].sort(key=natural_unit_sort_key)
    return tree


def _book_lang_code(book_name: str) -> str:
    b = (book_name or "").lower()
    if any(k in b for k in ("tiếng việt", "tiền tiểu học", "hành trang", "toán", "khoa học tự nhiên", "khtn")): return "vi"
    if any(k in b for k in ("trung", "hsk", "hán")): return "zh"
    if any(k in b for k in ("nhật", "minna", "jlpt")): return "ja"
    if "tiếng hàn" in b or "topik" in b: return "ko"
    return "en"


def is_vietnamese_subject(book_name: str) -> bool:
    return _book_lang_code(book_name) == "vi"


def detect_language_label(book_name: str) -> str:
    b = (book_name or "").lower()
    if "toán" in b:
        return "📐 Toán học"
    if "khoa học tự nhiên" in b or "khtn" in b:
        return "🔬 KHTN (6–9)"
    if "tiền tiểu học" in b or "hành trang" in b:
        return "🎒 Tiền Tiểu học"
    if "tiếng việt" in b or "kết nối tri thức" in b:
        return "📖 Tiếng Việt"
    return {
        "zh": "🇨🇳 Tiếng Trung",
        "ja": "🇯🇵 Tiếng Nhật", "ko": "🇰🇷 Tiếng Hàn",
    }.get(_book_lang_code(book_name), "🇬🇧 Tiếng Anh")


def get_language_curriculum_tree() -> dict:
    raw, allowed = {}, db_router.active_languages()
    for book, grades in get_available_units_tree().items():
        if _book_lang_code(book) not in allowed:
            continue
        raw.setdefault(detect_language_label(book), {})[book] = grades
    order = ["🇬🇧 Tiếng Anh", "📐 Toán học", "📖 Tiếng Việt", "🔬 KHTN (6–9)", "🎒 Tiền Tiểu học", "🇨🇳 Tiếng Trung", "🇯🇵 Tiếng Nhật", "🇰🇷 Tiếng Hàn"]
    return {k: raw[k] for k in order if k in raw} | {k: v for k, v in raw.items() if k not in order}
