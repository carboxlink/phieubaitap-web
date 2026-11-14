"""
DB WRITER — GHI VÀO KHO ĐỀ (database là nguồn chính)
=====================================================
Mọi thay đổi câu hỏi đi qua module này:
  - validate_pool()  : kiểm tra cấu trúc trước khi ghi (thiếu trường -> từ chối, không ghi nửa vời)
  - upsert_unit()    : thêm unit mới hoặc THAY TOÀN BỘ câu hỏi của 1 unit (trong 1 transaction)
  - delete_unit()    : xóa 1 unit
  - backup_shard()   : sao lưu shard vào databases/backups/ (tự chạy trước mỗi lần ghi, giữ 20 bản gần nhất)
Lược đồ bảng (SHARD_SCHEMA) và cách tính difficulty / unit_order / content_hash được định nghĩa
DUY NHẤT ở đây; scripts/shard_databases.py dùng lại.
"""
import hashlib
import json
import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional

import db_router
from db_router import SECTION_MAP, SCHEMA_VERSION, ShardSpec, resolve_shard

BACKUP_KEEP = 20
SHARD_SCHEMA = """
CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS units (
    id             INTEGER PRIMARY KEY,
    book_series    TEXT    NOT NULL,          -- tên sách hiển thị trên giao diện
    level          TEXT    NOT NULL,          -- grade / level
    unit_name      TEXT    NOT NULL,
    unit_order     INTEGER,                   -- số tách từ "Unit 12" / "Bài 3" / "Tuần 10"
    pool_order     INTEGER NOT NULL,          -- thứ tự hiển thị trên menu (toàn hệ thống)
    question_count INTEGER NOT NULL DEFAULT 0,
    vocab_json     TEXT,
    grammar_json   TEXT,
    source         TEXT    NOT NULL,
    UNIQUE (book_series, level, unit_name)
);
CREATE INDEX IF NOT EXISTS idx_units_level_order ON units (level, unit_order);
CREATE INDEX IF NOT EXISTS idx_units_pool_order  ON units (pool_order);
CREATE TABLE IF NOT EXISTS questions (
    id           INTEGER PRIMARY KEY,
    unit_id      INTEGER NOT NULL REFERENCES units (id) ON DELETE CASCADE,
    level        TEXT    NOT NULL,
    unit_name    TEXT    NOT NULL,
    section      TEXT    NOT NULL,            -- tracing | matching | mcq | fill | scramble | reading
    difficulty   INTEGER NOT NULL,            -- 1 (dễ) -> 5 (khó), suy ra từ cấp độ
    position     INTEGER NOT NULL,
    search_text  TEXT,
    payload_json TEXT    NOT NULL,            -- object gốc nguyên vẹn
    content_hash TEXT    NOT NULL,
    UNIQUE (unit_id, section, position)
);
CREATE INDEX IF NOT EXISTS idx_q_level_unit   ON questions (level, unit_name);
CREATE INDEX IF NOT EXISTS idx_q_section      ON questions (section);
CREATE INDEX IF NOT EXISTS idx_q_difficulty   ON questions (difficulty);
CREATE INDEX IF NOT EXISTS idx_q_unit_section ON questions (unit_id, section, position);
CREATE INDEX IF NOT EXISTS idx_q_hash         ON questions (content_hash);
"""

REQUIRED = {
    "tracing": ["word"], "matching": ["q", "a"],
    "mcq": ["question_stem", "options", "correct_option_index"],
    "fill": ["sentence_with_blank", "correct_word"],
    "scramble": ["scrambled_text", "correct_sentence"],
    "reading": ["passage_text", "questions"],
}
SEARCH_FIELD = {"tracing": "word", "matching": "q", "mcq": "question_stem",
                "fill": "sentence_with_blank", "scramble": "correct_sentence", "reading": "passage_title"}
_UNIT_NUM = re.compile(r"(?:unit|bài|tuần|step|lesson|week)\s*(\d+)", re.IGNORECASE)


def unit_order(unit_name: str) -> Optional[int]:
    m = _UNIT_NUM.search(unit_name or "")
    return int(m.group(1)) if m else None


def difficulty_for(spec: ShardSpec, level: str) -> int:
    """Độ khó 1..5 suy ra từ cấp độ. JLPT ngược chiều: N5 sơ cấp nhất -> 1."""
    try:
        lv = int(level)
    except ValueError:
        return 3
    if spec.shard_id == "ja/book_minna_no_nihongo":
        lv = 6 - lv
    return max(1, min(5, lv))


def content_hash(obj) -> str:
    raw = json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha1(raw.encode("utf-8")).hexdigest()


def validate_pool(pool: dict) -> List[str]:
    """Trả về danh sách lỗi (rỗng = hợp lệ)."""
    errors = []
    if not isinstance(pool, dict):
        return ["Dữ liệu unit phải là object {tracing_pool: [...], ...}"]
    for key in pool:
        if key not in SECTION_MAP:
            errors.append(f"Phần lạ '{key}' (chỉ nhận: {', '.join(SECTION_MAP)})")
    for key, section in SECTION_MAP.items():
        items = pool.get(key, [])
        if not isinstance(items, list):
            errors.append(f"{key} phải là danh sách"); continue
        for i, it in enumerate(items, 1):
            if not isinstance(it, dict):
                errors.append(f"{key}[{i}] phải là object"); continue
            for f in REQUIRED[section]:
                if f not in it or it[f] in ("", None, []):
                    errors.append(f"{key}[{i}] thiếu '{f}'")
            if section == "mcq" and isinstance(it.get("options"), list):
                idx = it.get("correct_option_index")
                if not isinstance(idx, int) or not 0 <= idx < len(it["options"]):
                    errors.append(f"{key}[{i}] correct_option_index ngoài phạm vi")
            if section == "reading" and isinstance(it.get("questions"), list):
                for j, q in enumerate(it["questions"], 1):
                    if not isinstance(q, dict) or not q.get("question") or not q.get("answer"):
                        errors.append(f"{key}[{i}].questions[{j}] thiếu question/answer")
    return errors


def _connect_rw(spec: ShardSpec) -> sqlite3.Connection:
    con = db_router.connect_shard(spec, readonly=False)
    con.execute("PRAGMA foreign_keys=ON")
    con.execute("PRAGMA busy_timeout=5000")
    con.executescript(SHARD_SCHEMA)
    return con


def backup_shard(spec: ShardSpec) -> Optional[Path]:
    """Sao lưu nhất quán (SQLite backup API) -> databases/backups/<lang>_<slug>_<thời gian>.db"""
    if not spec.path.exists():
        return None
    folder = db_router.DATABASES_DIR / "backups"
    folder.mkdir(parents=True, exist_ok=True)
    dest = folder / f"{spec.lang}_{spec.slug}_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.db"
    src, dst = db_router.connect_shard(spec), sqlite3.connect(dest)
    src.backup(dst)
    src.close(); dst.close()
    old = sorted(folder.glob(f"{spec.lang}_{spec.slug}_*.db"))
    for p in old[:-BACKUP_KEEP]:
        p.unlink(missing_ok=True)
    return dest


def _next_pool_order() -> int:
    top = 0
    for s in db_router.built_shards():
        con = db_router.connect_shard(s)
        try:
            top = max(top, con.execute("SELECT COALESCE(MAX(pool_order), 0) FROM units").fetchone()[0])
        finally:
            con.close()
    return top + 1


def insert_questions(con, spec: ShardSpec, unit_id: int, level: str, unit: str, pool: dict) -> int:
    rows = []
    diff = difficulty_for(spec, level)
    for key, section in SECTION_MAP.items():
        for pos, obj in enumerate(pool.get(key, [])):
            rows.append((unit_id, level, unit, section, diff, pos, obj.get(SEARCH_FIELD[section]),
                         json.dumps(obj, ensure_ascii=False), content_hash(obj)))
    con.executemany("INSERT INTO questions (unit_id, level, unit_name, section, difficulty, position,"
                    " search_text, payload_json, content_hash) VALUES (?,?,?,?,?,?,?,?,?)", rows)
    return len(rows)


def touch_meta(con, spec: ShardSpec) -> None:
    now = datetime.now(timezone.utc).isoformat()
    for k, v in {"schema_version": SCHEMA_VERSION, "lang": spec.lang, "curriculum_slug": spec.slug,
                 "display_name": spec.display_name, "kind": spec.kind, "source_of_truth": "database",
                 "difficulty_basis": "derived_from_level", "updated_at": now}.items():
        con.execute("INSERT INTO meta (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", (k, v))


def upsert_unit(book: str, grade, unit: str, pool: dict, vocab=None, grammar=None,
                source: str = "db_writer", backup: bool = True) -> Dict[str, object]:
    """Thêm unit mới hoặc thay toàn bộ câu hỏi của unit đã có. Lỗi -> ValueError, không ghi gì."""
    errors = validate_pool(pool)
    if errors:
        raise ValueError(f"{book}|{grade}|{unit}: " + "; ".join(errors[:8]))
    level, spec = str(grade), resolve_shard(book, unit)
    backup_path = backup_shard(spec) if backup else None
    pool_order = _next_pool_order()
    con = _connect_rw(spec)
    try:
        with con:                                            # 1 transaction: lỗi giữa chừng -> rollback hết
            row = con.execute("SELECT id FROM units WHERE book_series=? AND level=? AND unit_name=?",
                              (book, level, unit)).fetchone()
            n_q = sum(len(pool.get(k, [])) for k in SECTION_MAP)
            vj = json.dumps(vocab, ensure_ascii=False) if vocab else None
            gj = json.dumps(grammar, ensure_ascii=False) if grammar else None
            if row:
                unit_id, action = row[0], "cập nhật"
                con.execute("DELETE FROM questions WHERE unit_id=?", (unit_id,))
                con.execute("UPDATE units SET question_count=?, vocab_json=COALESCE(?, vocab_json),"
                            " grammar_json=COALESCE(?, grammar_json) WHERE id=?", (n_q, vj, gj, unit_id))
            else:
                action = "thêm mới"
                unit_id = con.execute(
                    "INSERT INTO units (book_series, level, unit_name, unit_order, pool_order, question_count,"
                    " vocab_json, grammar_json, source) VALUES (?,?,?,?,?,?,?,?,?)",
                    (book, level, unit, unit_order(unit), pool_order, n_q, vj, gj, source)).lastrowid
            insert_questions(con, spec, unit_id, level, unit, pool)
            touch_meta(con, spec)
    finally:
        con.close()
    return {"shard": spec.shard_id, "action": action, "questions": n_q, "backup": str(backup_path or "")}


def delete_unit(book: str, grade, unit: str, backup: bool = True) -> bool:
    spec = resolve_shard(book, unit)
    if not spec.path.exists():
        return False
    if backup:
        backup_shard(spec)
    con = _connect_rw(spec)
    try:
        with con:
            n = con.execute("DELETE FROM units WHERE book_series=? AND level=? AND unit_name=?",
                            (book, str(grade), unit)).rowcount
            touch_meta(con, spec)
    finally:
        con.close()
    return n > 0

