"""
DB WRITER v2 — GHI NGÂN HÀNG ĐỀ CHUẨN HÓA (units + passages + questions)
=========================================================================
Hỗ trợ đầy đủ cả:
  1. Câu hỏi đơn lẻ (Standalone MCQ / Ngữ âm / Trọng âm / Tìm lỗi sai / Viết lại câu)
  2. Câu hỏi chùm theo bài đọc/ngữ liệu (Announcement, Advertisement, Cloze, Reading, Arrangement)
"""
import hashlib
import json
import math
import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional

from core import db_router
from core.db_router import PROTECTED_DB_NAMES, SCHEMA_VERSION, SECTION_MAP, ShardSpec, resolve_shard

BACKUP_KEEP = 20

SHARD_SCHEMA = """
CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS units (
    id INTEGER PRIMARY KEY AUTOINCREMENT, book_series TEXT NOT NULL, level TEXT NOT NULL,
    unit_name TEXT NOT NULL, unit_order INTEGER, pool_order INTEGER NOT NULL,
    question_count INTEGER NOT NULL DEFAULT 0, vocab_json TEXT, grammar_json TEXT,
    source TEXT NOT NULL, UNIQUE (book_series, level, unit_name)
);
CREATE INDEX IF NOT EXISTS idx_units_level_order ON units (level, unit_order);
CREATE INDEX IF NOT EXISTS idx_units_pool_order ON units (pool_order);
CREATE TABLE IF NOT EXISTS passages (
    id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, content_html TEXT NOT NULL,
    passage_type TEXT NOT NULL, grade_level INTEGER NOT NULL, cefr_level TEXT NOT NULL DEFAULT 'B1',
    word_count INTEGER NOT NULL DEFAULT 0, source TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_passages_type_grade ON passages (passage_type, grade_level);
CREATE TABLE IF NOT EXISTS questions (
    id INTEGER PRIMARY KEY AUTOINCREMENT, passage_id INTEGER REFERENCES passages (id) ON DELETE CASCADE,
    unit_id INTEGER REFERENCES units (id) ON DELETE CASCADE, curriculum TEXT NOT NULL,
    grade INTEGER NOT NULL, unit INTEGER NOT NULL DEFAULT 1, unit_name TEXT NOT NULL DEFAULT '',
    skill_type TEXT NOT NULL, section TEXT NOT NULL DEFAULT 'mcq', question_stem TEXT NOT NULL,
    options_json TEXT NOT NULL DEFAULT '{}', correct_answer TEXT NOT NULL,
    explanation TEXT NOT NULL DEFAULT '', difficulty TEXT NOT NULL DEFAULT 'thong_hieu',
    estimated_lines INTEGER NOT NULL DEFAULT 2, position INTEGER NOT NULL DEFAULT 0,
    search_text TEXT, payload_json TEXT, content_hash TEXT NOT NULL UNIQUE
);
CREATE INDEX IF NOT EXISTS idx_q_curr_grade_skill ON questions (curriculum, grade, skill_type);
CREATE INDEX IF NOT EXISTS idx_q_passage ON questions (passage_id);
CREATE INDEX IF NOT EXISTS idx_q_unit_section ON questions (unit_id, section, position);
CREATE INDEX IF NOT EXISTS idx_q_difficulty ON questions (difficulty);
"""

REQUIRED = {
    "tracing": ["word"], "matching": ["q", "a"],
    "mcq": ["question_stem", "options", "correct_option_index"],
    "fill": ["sentence_with_blank", "correct_word"],
    "scramble": ["scrambled_text", "correct_sentence"],
    "reading": ["passage_text", "questions"],
}
_UNIT_NUM = re.compile(r"(?:unit|bài|tuần|step|lesson|week|test|đề)\s*(\d+)", re.IGNORECASE)
_TAG_RE = re.compile(r"<[^>]+>")


def strip_html(text: str) -> str:
    return _TAG_RE.sub("", str(text or "")).strip()


def count_words(text: str) -> int:
    clean = strip_html(text)
    return len([w for w in re.split(r"\s+", clean) if w]) if clean else 0


def estimate_question_lines(question_stem: str, options: Optional[dict] = None) -> int:
    stem_plain = strip_html(question_stem)
    stem_lines = max(1, math.ceil(len(stem_plain) / 88)) + stem_plain.count("\n")
    if not options:
        return stem_lines + 1
    vals = [strip_html(str(v)) for v in options.values() if str(v).strip()]
    if not vals:
        return stem_lines + 1
    max_len = max(len(v) for v in vals)
    opt_lines = 1 if max_len <= 16 else (2 if max_len <= 36 else 4)
    return stem_lines + opt_lines


def unit_order(unit_name: str) -> int:
    m = _UNIT_NUM.search(unit_name or "")
    return int(m.group(1)) if m else 1


def difficulty_code(level_str: str, pos: int = 0) -> str:
    cycle = ("nhan_biet", "thong_hieu", "van_dung", "van_dung_cao")
    try:
        lv = int(level_str)
    except ValueError:
        lv = 6
    if lv <= 5:
        return ("nhan_biet", "nhan_biet", "thong_hieu", "van_dung")[pos % 4]
    return cycle[pos % 4]


def content_hash(obj) -> str:
    raw = json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha1(raw.encode("utf-8")).hexdigest()


def connect_rw(spec: ShardSpec) -> sqlite3.Connection:
    if spec.path.name in PROTECTED_DB_NAMES:
        raise RuntimeError(f"Cấm ghi vào DB người dùng: {spec.path}")
    con = db_router.connect_shard(spec, readonly=False)
    con.execute("PRAGMA foreign_keys=ON")
    con.execute("PRAGMA busy_timeout=5000")
    con.executescript(SHARD_SCHEMA)
    return con


def backup_shard(spec: ShardSpec) -> Optional[Path]:
    if not spec.path.exists():
        return None
    folder = db_router.DATABASES_DIR / "backups"
    folder.mkdir(parents=True, exist_ok=True)
    dest = folder / f"{spec.lang}_{spec.slug}_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.db"
    src, dst = db_router.connect_shard(spec), sqlite3.connect(dest)
    src.backup(dst)
    src.close()
    dst.close()
    for p in sorted(folder.glob(f"{spec.lang}_{spec.slug}_*.db"))[:-BACKUP_KEEP]:
        p.unlink(missing_ok=True)
    return dest


def _next_pool_order() -> int:
    top = 0
    for s in db_router.built_shards():
        con = db_router.connect_shard(s)
        try:
            tables = {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            if "units" in tables:
                top = max(top, con.execute("SELECT COALESCE(MAX(pool_order), 0) FROM units").fetchone()[0])
        finally:
            con.close()
    return top + 1


def touch_meta(con: sqlite3.Connection, spec: ShardSpec) -> None:
    now = datetime.now(timezone.utc).isoformat()
    meta_items = {
        "schema_version": SCHEMA_VERSION,
        "lang": spec.lang,
        "curriculum_slug": spec.slug,
        "curriculum_code": spec.curriculum_code,
        "display_name": spec.display_name,
        "kind": spec.kind,
        "updated_at": now,
    }
    for k, v in meta_items.items():
        con.execute(
            "INSERT INTO meta (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
            (k, v),
        )


def insert_passage(
    con: sqlite3.Connection, title: str, content_html: str, passage_type: str,
    grade_level: int, cefr_level: str = "B1", source: str = "standardized_v2",
) -> int:
    wc = count_words(content_html)
    cur = con.execute(
        "INSERT INTO passages (title, content_html, passage_type, grade_level, cefr_level, word_count, source) VALUES (?,?,?,?,?,?,?)",
        (title.strip(), content_html.strip(), passage_type, int(grade_level), cefr_level, wc, source),
    )
    return int(cur.lastrowid)


def insert_standardized_question(con: sqlite3.Connection, row: dict) -> bool:
    opts = row.get("options") or {}
    opts_json = json.dumps(opts, ensure_ascii=False) if opts else "{}"
    est = int(row.get("estimated_lines") or estimate_question_lines(row["question_stem"], opts))
    ch = content_hash({
        "c": row["curriculum"], "g": int(row["grade"]), "u": row.get("unit_name", ""),
        "sk": row["skill_type"], "st": row["question_stem"].strip(), "op": opts, "ans": str(row["correct_answer"]).strip(),
    })
    cur = con.execute(
        "INSERT OR IGNORE INTO questions (passage_id, unit_id, curriculum, grade, unit, unit_name, skill_type, "
        "section, question_stem, options_json, correct_answer, explanation, difficulty, estimated_lines, "
        "position, search_text, payload_json, content_hash) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (
            row.get("passage_id"), row.get("unit_id"), row["curriculum"], int(row["grade"]),
            int(row.get("unit") or 1), str(row.get("unit_name") or ""), row["skill_type"], row.get("section") or "mcq",
            row["question_stem"].strip(), opts_json, str(row["correct_answer"]).strip(), str(row.get("explanation") or ""),
            row.get("difficulty") or "thong_hieu", est, int(row.get("position") or 0),
            strip_html(row["question_stem"])[:240], json.dumps(row["payload"], ensure_ascii=False) if row.get("payload") else None, ch,
        ),
    )
    return cur.rowcount > 0


def validate_pool(pool: dict) -> List[str]:
    errors = []
    if not isinstance(pool, dict):
        return ["Pool phải là dict"]
    for key, section in SECTION_MAP.items():
        for i, it in enumerate(pool.get(key, []), 1):
            if not isinstance(it, dict):
                errors.append(f"{key}[{i}] không phải dict")
                continue
            for f in REQUIRED[section]:
                if f not in it or it[f] in ("", None, []):
                    errors.append(f"{key}[{i}] thiếu '{f}'")
    return errors


def upsert_unit(book: str, grade, unit: str, pool: dict, vocab=None, grammar=None,
                source: str = "db_writer", backup: bool = False) -> Dict[str, object]:
    errors = validate_pool(pool)
    if errors:
        raise ValueError(f"{book}|{grade}|{unit}: " + "; ".join(errors[:6]))
    level, spec = str(grade), resolve_shard(book, unit)
    if backup:
        backup_shard(spec)
    pool_order = _next_pool_order()
    u_num = unit_order(unit)
    grade_int = int(level) if level.isdigit() else 6
    con = connect_rw(spec)
    inserted = 0
    try:
        with con:
            row = con.execute(
                "SELECT id FROM units WHERE book_series=? AND level=? AND unit_name=?",
                (book, level, unit),
            ).fetchone()
            vj = json.dumps(vocab, ensure_ascii=False) if vocab else None
            gj = json.dumps(grammar, ensure_ascii=False) if grammar else None
            if row:
                unit_id, action = int(row[0]), "cập nhật"
                con.execute("DELETE FROM questions WHERE unit_id=?", (unit_id,))
            else:
                action = "thêm mới"
                unit_id = int(con.execute(
                    "INSERT INTO units (book_series, level, unit_name, unit_order, pool_order, question_count, "
                    "vocab_json, grammar_json, source) VALUES (?,?,?,?,?,?,?,?,?)",
                    (book, level, unit, u_num, pool_order, 0, vj, gj, source),
                ).lastrowid)

            letters = ["A", "B", "C", "D"]
            section_skill = {
                "tracing": "tracing", "matching": "communication", "mcq": "grammar",
                "fill": "cloze", "scramble": "rewrite", "reading": "reading",
            }
            for key, sec in SECTION_MAP.items():
                for pos, obj in enumerate(pool.get(key, [])):
                    diff = obj.get("difficulty") or difficulty_code(level, pos)
                    sk = obj.get("skill_type") or section_skill[sec]
                    if sec == "mcq":
                        opts = {letters[k]: obj["options"][k] for k in range(min(4, len(obj["options"])))}
                        ans = letters[int(obj.get("correct_option_index", 0))]
                        stem, exp = obj["question_stem"], obj.get("explanation_vi", "")
                    elif sec == "matching":
                        opts, ans, stem, exp = {}, obj["a"], obj["q"], ""
                    elif sec == "fill":
                        opts, ans, stem, exp = {}, obj["correct_word"], obj["sentence_with_blank"], ""
                    elif sec == "scramble":
                        opts, ans, stem, exp = {}, obj["correct_sentence"], obj["scrambled_text"], ""
                    elif sec == "tracing":
                        opts, ans, stem, exp = {}, obj.get("meaning_vi", obj["word"]), obj["word"], obj.get("phonetic", "")
                    else:
                        pid = insert_passage(
                            con, obj.get("passage_title", "Reading Passage"), obj["passage_text"],
                            obj.get("passage_type", "reading_short"), grade_int, obj.get("cefr_level", "B1"), source,
                        )
                        if insert_standardized_question(con, {
                            "passage_id": pid, "unit_id": unit_id, "curriculum": spec.curriculum_code,
                            "grade": grade_int, "unit": u_num, "unit_name": unit, "skill_type": "reading",
                            "section": "reading", "question_stem": obj.get("passage_title", "Reading"),
                            "options": {}, "correct_answer": "PASSAGE", "difficulty": diff,
                            "position": pos, "payload": obj,
                        }):
                            inserted += 1
                        continue
                    if insert_standardized_question(con, {
                        "unit_id": unit_id, "curriculum": spec.curriculum_code, "grade": grade_int,
                        "unit": u_num, "unit_name": unit, "skill_type": sk, "section": sec,
                        "question_stem": stem, "options": opts, "correct_answer": ans,
                        "explanation": exp, "difficulty": diff, "position": pos, "payload": obj,
                    }):
                        inserted += 1
            con.execute("UPDATE units SET question_count=? WHERE id=?", (inserted, unit_id))
            touch_meta(con, spec)
    finally:
        con.close()
    db_router.invalidate_cache()
    return {"shard": spec.shard_id, "action": action, "questions": inserted}
