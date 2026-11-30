"""
SHARD DATABASES — Công cụ CHUYỂN ĐỔI MỘT LẦN từ JSON sang Multi-Database phân cấp
==================================================================================
!! Từ 12/11/2026 DATABASE LÀ NGUỒN CHÍNH. Script này chỉ còn dùng để dựng lại từ đầu
   khi thật cần (khôi phục thảm họa). Sửa/thêm câu hỏi hằng ngày: scripts/question_bank.py

Chạy:   python scripts/shard_databases.py --force-rebuild-from-json [--from-json FILE]
        python scripts/shard_databases.py --force-core   (GHI ĐÈ core_system.db từ worksheet_saas.db)

QUY TẮC AN TOÀN
- Thấy database đã là nguồn chính -> DỪNG, trừ khi có --force-rebuild-from-json (tự sao lưu trước).
- Nguồn JSON / worksheet_saas.db chỉ được ĐỌC.
- Mỗi shard được build vào file tạm rồi os.replace() -> không bao giờ có shard dở dang.
- core_system.db chỉ được sao chép LẦN ĐẦU (không ghi đè dữ liệu người dùng thật).
- Cuối script tự kiểm tra round-trip với file JSON nguồn. Lệch 1 câu -> mã lỗi 1.
"""
import argparse
import hashlib
import json
import os
import re
import sqlite3
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core import db_router  # noqa: E402  (nguồn sự thật duy nhất cho quy tắc Sách -> Shard)
from core.db_router import SECTION_MAP, SHARDS, SCHEMA_VERSION, ShardSpec, resolve_shard  # noqa: E402

from core.db_writer import SEARCH_FIELD as _SEARCH_FIELD, SHARD_SCHEMA, content_hash, difficulty_for, unit_order  # noqa: E402

DATA = ROOT / "data"
POOL_FILE = DATA / "archive" / "question_pool_2026-11-12_snapshot.json"   # JSON cũ, chỉ dùng khi --from-json
BLUEPRINT_FILE = DATA / "curriculum_blueprint.json"
CATALOG_FILE = DATA / "sgk_catalog.json"
LEGACY_CORE_DB = ROOT / "worksheet_saas.db"
CORE_DB = db_router.DATABASES_DIR / "core_system.db"


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def collect_units(pool: dict, blueprint: dict, catalog: dict) -> dict:
    """Gom mọi unit (có câu hỏi + chỉ có trong blueprint/catalog) và phân vào shard."""
    by_shard = defaultdict(dict)
    for order, key in enumerate(pool.keys()):
        book, level, unit = key.split("|", 2)
        by_shard[resolve_shard(book, unit).shard_id][(book, level, unit)] = {
            "pool_order": order, "source": "question_pool.json", "vocab": None, "grammar": None}
    extra = 1_000_000  # unit chưa có câu hỏi: xếp sau toàn bộ unit trong pool
    for src_name, src in (("curriculum_blueprint.json", blueprint), ("sgk_catalog.json", catalog)):
        for book, grades in src.items():
            for level, units in grades.items():
                for unit, info in units.items():
                    sid = resolve_shard(book, unit).shard_id
                    rec = by_shard[sid].get((book, str(level), unit))
                    if rec is None:
                        rec = {"pool_order": extra, "source": src_name, "vocab": None, "grammar": None}
                        by_shard[sid][(book, str(level), unit)] = rec
                        extra += 1
                    rec["vocab"] = rec["vocab"] or info.get("vocab")      # blueprint ưu tiên
                    rec["grammar"] = rec["grammar"] or info.get("grammar")
    return by_shard


def build_shard(spec: ShardSpec, units: dict, pool: dict, source_sig: str) -> dict:
    spec.path.parent.mkdir(parents=True, exist_ok=True)
    tmp = spec.path.with_name(f".{spec.slug}.db.tmp")
    tmp.unlink(missing_ok=True)
    con = sqlite3.connect(tmp)
    con.execute("PRAGMA journal_mode=DELETE")   # shard chủ yếu đọc -> 1 file gọn, không -wal/-shm
    con.execute("PRAGMA foreign_keys=ON")
    con.executescript(SHARD_SCHEMA)
    stats = Counter()
    for (book, level, unit), rec in sorted(units.items(), key=lambda kv: kv[1]["pool_order"]):
        items = pool.get(f"{book}|{level}|{unit}", {})
        n_q = sum(len(v) for v in items.values() if isinstance(v, list))
        cur = con.execute(
            "INSERT INTO units (book_series, level, unit_name, unit_order, pool_order, question_count,"
            " vocab_json, grammar_json, source) VALUES (?,?,?,?,?,?,?,?,?)",
            (book, level, unit, unit_order(unit), rec["pool_order"], n_q,
             json.dumps(rec["vocab"], ensure_ascii=False) if rec["vocab"] else None,
             json.dumps(rec["grammar"], ensure_ascii=False) if rec["grammar"] else None, rec["source"]))
        unit_id = cur.lastrowid
        stats["units"] += 1
        diff = difficulty_for(spec, level)
        rows = []
        for pool_key, section in SECTION_MAP.items():
            for pos, obj in enumerate(items.get(pool_key, [])):
                text = obj.get(_SEARCH_FIELD[section]) if isinstance(obj, dict) else None
                rows.append((unit_id, level, unit, section, diff, pos, text,
                             json.dumps(obj, ensure_ascii=False), content_hash(obj)))
                stats[f"q_{section}"] += 1
        con.executemany(
            "INSERT INTO questions (unit_id, level, unit_name, section, difficulty, position,"
            " search_text, payload_json, content_hash) VALUES (?,?,?,?,?,?,?,?,?)", rows)
        stats["questions"] += len(rows)
    meta = {"schema_version": SCHEMA_VERSION, "lang": spec.lang, "curriculum_slug": spec.slug,
            "display_name": spec.display_name, "kind": spec.kind, "source_signature": source_sig,
            "difficulty_basis": "derived_from_level", "source_of_truth": "database", "built_at": datetime.now(timezone.utc).isoformat()}
    con.executemany("INSERT INTO meta (key, value) VALUES (?,?)", meta.items())
    con.execute(f"PRAGMA user_version={int(SCHEMA_VERSION)}")
    con.commit()
    con.execute("ANALYZE")
    con.close()
    for attempt in range(5):           # Windows: thử lại nếu app đang mở file cũ
        try:
            os.replace(tmp, spec.path)
            break
        except PermissionError:
            if attempt == 4:
                raise
            time.sleep(0.5)
    return stats


def migrate_core(force: bool) -> str:
    """Sao chép users / worksheets / transactions sang databases/core_system.db (bằng SQLite backup API)."""
    if CORE_DB.exists() and not force:
        return f"BỎ QUA: {CORE_DB.name} đã tồn tại (dùng --force-core nếu thật sự muốn ghi đè)."
    if not LEGACY_CORE_DB.exists():
        return f"BỎ QUA: không tìm thấy {LEGACY_CORE_DB.name}; app sẽ tự tạo core_system.db trống."
    CORE_DB.parent.mkdir(parents=True, exist_ok=True)
    tmp = CORE_DB.with_name(".core_system.db.tmp")
    tmp.unlink(missing_ok=True)
    src = sqlite3.connect(f"file:{LEGACY_CORE_DB.as_posix()}?mode=ro", uri=True)  # CHỈ ĐỌC nguồn
    dst = sqlite3.connect(tmp)
    src.backup(dst)          # bản chụp nhất quán, gồm cả dữ liệu còn nằm trong file -wal
    src.close()
    dst.execute("CREATE TABLE IF NOT EXISTS site_settings (key VARCHAR(100) PRIMARY KEY, "
                "value TEXT, updated_at DATETIME)")
    dst.commit()
    counts = {t: dst.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0]
              for (t,) in dst.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    dst.close()
    for leftover in (CORE_DB.with_name(CORE_DB.name + "-wal"), CORE_DB.with_name(CORE_DB.name + "-shm")):
        leftover.unlink(missing_ok=True)
    os.replace(tmp, CORE_DB)
    return f"ĐÃ SAO CHÉP {LEGACY_CORE_DB.name} -> {CORE_DB.relative_to(ROOT)}: {counts}"


def verify_round_trip(pool: dict) -> list:
    """Đọc lại từng unit qua db_router (đúng đường app sẽ dùng) và so khớp với nguồn."""
    errors = []
    if db_router.list_pool_keys() != list(pool.keys()):
        errors.append("Thứ tự / tập hợp pool_keys KHÁC nguồn")
    for key, expected in pool.items():
        book, level, unit = key.split("|", 2)
        got = db_router.load_unit_pool(book, level, unit)
        if got != expected:
            errors.append(f"LỆCH dữ liệu: {key}")
    return errors


def database_is_master() -> list:
    """Các shard đã đánh dấu database là nguồn chính (có thể đã được sửa trực tiếp)."""
    owned = []
    for spec in db_router.built_shards():
        con = db_router.connect_shard(spec)
        try:
            row = con.execute("SELECT value FROM meta WHERE key='source_of_truth'").fetchone()
            q = con.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
        finally:
            con.close()
        if row and row[0] == "database" and q:
            owned.append(spec.shard_id)
    return owned


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--force-core", action="store_true", help="ghi đè databases/core_system.db")
    ap.add_argument("--from-json", metavar="FILE", help="file JSON nguồn (mặc định: bản lưu trữ trong data/archive)")
    ap.add_argument("--force-rebuild-from-json", action="store_true",
                    help="CHO PHÉP xóa kho đề hiện tại và dựng lại từ JSON (mất mọi chỉnh sửa trong database)")
    args = ap.parse_args()
    t0 = time.perf_counter()

    # DATABASE LÀ NGUỒN CHÍNH: không bao giờ âm thầm ghi đè kho đề bằng JSON cũ
    owned = database_is_master()
    if owned and not args.force_rebuild_from_json:
        print("DỪNG: database đang là NGUỒN CHÍNH của kho đề (" + ", ".join(owned[:4]) + ("…" if len(owned) > 4 else "") + ").")
        print("Chạy lại script này sẽ XÓA mọi câu hỏi đã sửa/thêm trong database.")
        print("  • Muốn thêm/sửa câu hỏi : python scripts/question_bank.py import <file.json>")
        print("  • Muốn sao lưu          : python scripts/question_bank.py backup")
        print("  • Thật sự muốn dựng lại : thêm --force-rebuild-from-json (sẽ tự sao lưu trước)")
        return 2
    pool_file = Path(args.from_json) if args.from_json else POOL_FILE
    pool = read_json(pool_file)
    if not pool:
        print(f"LỖI: không đọc được {pool_file}")
        return 1
    if owned:
        from core import db_writer
        for sid in owned:
            print(f"  sao lưu trước khi dựng lại: {sid} -> {db_writer.backup_shard(SHARDS[sid]).name}")
    source_sig = hashlib.sha256(pool_file.read_bytes()).hexdigest()
    by_shard = collect_units(pool, read_json(BLUEPRINT_FILE), read_json(CATALOG_FILE))

    print(f"Nguồn: {pool_file}  ({len(pool)} unit, sha256 {source_sig[:12]}…)\n")
    print(f"{'Shard':<34}{'Unit':>6}{'Câu hỏi':>10}")
    total_q = 0
    for sid, spec in SHARDS.items():          # build CẢ shard rỗng để cấu trúc luôn đầy đủ
        stats = build_shard(spec, by_shard.get(sid, {}), pool, source_sig)
        total_q += stats["questions"]
        print(f"{sid + '.db':<34}{stats['units']:>6}{stats['questions']:>10}")
    unknown = set(by_shard) - set(SHARDS)
    if unknown:
        print(f"CẢNH BÁO: shard không có trong danh mục: {unknown}")

    expected_q = sum(len(v) for u in pool.values() for v in u.values() if isinstance(v, list))
    print(f"\nTổng câu hỏi đã ghi: {total_q} / nguồn: {expected_q}")
    print(migrate_core(args.force_core))

    errors = verify_round_trip(pool)
    if total_q != expected_q:
        errors.append(f"Số câu hỏi lệch: {total_q} != {expected_q}")
    print(f"\nKiểm tra round-trip ({len(pool)} unit): " + ("ĐẠT 100%" if not errors else f"{len(errors)} LỖI"))
    for e in errors[:20]:
        print("  -", e)
    print(f"Thời gian: {time.perf_counter() - t0:.1f}s")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())

