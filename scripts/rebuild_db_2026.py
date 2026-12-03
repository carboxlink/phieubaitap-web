"""
Xóa trắng & xây dựng lại toàn bộ kho đề SQLite chuẩn hóa 2026–2027 từ `data/curriculum_2026/*.json`.
- `--extract`: Trích xuất 8 shard cốt lõi từ DB hiện tại ra 7 file JSON sạch dưới `data/curriculum_2026/`.
- `--rebuild`: Xóa sạch mọi `.db`/`.db-wal`/`.db-shm`/`.db-journal` trong `databases/en/` & `databases/vi/`,
               rồi dựng mới 100% 8 shard chuẩn 2026 và chạy `PRAGMA journal_mode=DELETE; VACUUM;`.
"""
import json
import sqlite3
import sys
from pathlib import Path
from typing import Dict, List

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core import db_router, db_writer

OUT_DIR = ROOT / "data" / "curriculum_2026"

SHARD_GROUPS: Dict[str, List[str]] = {
    "en_global_success.json": ["en/sgk_global_success"],
    "en_exams_2026.json": ["en/exam_vao_10", "en/exam_thpt_qg"],
    "vi_pre_primary.json": ["vi/pre_primary_standard"],
    "vi_math_primary.json": ["vi/math_primary"],
    "vi_vietnamese_primary.json": ["vi/sgk_ket_noi_tri_thuc"],
    "vi_math_secondary.json": ["vi/math_secondary"],
    "vi_science_secondary.json": ["vi/science_secondary"],
}


def extract_all() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    total_units = 0
    for fname, shard_ids in SHARD_GROUPS.items():
        data: Dict[str, dict] = {}
        for sid in shard_ids:
            spec = db_router.SHARDS.get(sid)
            if not spec or not spec.path.exists():
                continue
            con = db_router.connect_shard(spec)
            try:
                rows = con.execute(
                    "SELECT book_series, level, unit_name FROM units WHERE question_count > 0 ORDER BY pool_order, id"
                ).fetchall()
            finally:
                con.close()
            for r in rows:
                book, lv, uname = r["book_series"], r["level"], r["unit_name"]
                pool = db_router.load_unit_pool(book, lv, uname)
                if pool:
                    data[f"{book}|{lv}|{uname}"] = pool
                    total_units += 1
        out_path = OUT_DIR / fname
        out_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"EXTRACTED: {out_path.name:<28} ({len(data)} units)")
    print(f"EXTRACT_ALL_OK: {total_units} units -> {OUT_DIR}")


def wipe_lang_shards() -> int:
    removed = 0
    for lang in ("en", "vi"):
        folder = ROOT / "databases" / lang
        if not folder.is_dir():
            continue
        for p in folder.glob("*.db*"):
            if p.is_file():
                p.unlink()
                removed += 1
    db_router.invalidate_cache()
    return removed


def rebuild_all() -> None:
    if not OUT_DIR.is_dir():
        raise FileNotFoundError(f"Chưa có thư mục nguồn chuẩn 2026: {OUT_DIR}")
    removed = wipe_lang_shards()
    print(f"WIPED_OLD_SHARDS: removed {removed} files under databases/en & databases/vi")

    total_units = 0
    for json_file in sorted(OUT_DIR.glob("*.json")):
        raw = json.loads(json_file.read_text(encoding="utf-8"))
        for key, pool in raw.items():
            book, lv, uname = key.split("|", 2)
            db_writer.upsert_unit(book, int(lv), uname, pool, source="curriculum_2026_v1", backup=False)
            total_units += 1

    built_files = []
    for lang in ("en", "vi"):
        for db in sorted((ROOT / "databases" / lang).glob("*.db")):
            con = sqlite3.connect(db)
            con.execute("PRAGMA journal_mode=DELETE")
            con.execute("VACUUM")
            con.close()
            built_files.append(f"{lang}/{db.name}")

    db_router.invalidate_cache()
    print(f"REBUILD_2026_OK: {len(built_files)} shards ({built_files}), {total_units} units")


if __name__ == "__main__":
    if "--extract" in sys.argv:
        extract_all()
    elif "--rebuild" in sys.argv:
        rebuild_all()
    else:
        print("Usage: python scripts/rebuild_db_2026.py --extract | --rebuild")
        sys.exit(1)
