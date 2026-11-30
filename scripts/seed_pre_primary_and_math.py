"""
SEED PRE-PRIMARY & MATH CURRICULA (`scripts/seed_pre_primary_and_math.py`)
==========================================================================
Nạp dữ liệu chuẩn GDPT 2018 cho:
  1. Hành Trang Tiền Tiểu Học (Chuẩn Bị Vào Lớp 1 — 5–6 tuổi)
  2. Toán Tiểu Học Chuẩn GDPT 2018 (Lớp 1 – Lớp 5)
  3. Toán THCS & Ôn Thi Vào Lớp 10 (Lớp 6 – Lớp 9)
  4. Toán THPT & Thi Tốt Nghiệp THPT (Lớp 10 – Lớp 12)
"""
import json
from core import db_router, db_writer
from core.config import BASE_DIR


def seed_all_pre_primary_and_math() -> int:
    files = [
        BASE_DIR / "data" / "official_exams" / "pre_primary_and_math_primary.json",
        BASE_DIR / "data" / "official_exams" / "math_secondary_and_highschool.json",
    ]
    total_units = 0
    for fpath in files:
        if not fpath.exists():
            continue
        raw = json.loads(fpath.read_text(encoding="utf-8"))
        for key, pool in raw.items():
            book, lv, unit = key.split("|", 2)
            db_writer.upsert_unit(book, int(lv), unit, pool, source="pre_primary_math_v1", backup=False)
            total_units += 1

    db_router.invalidate_cache()
    qpool_path = BASE_DIR / "data" / "question_pool.json"
    if qpool_path.exists():
        exported = db_router.export_pool()
        qpool_path.write_text(json.dumps(exported, ensure_ascii=False, indent=2), encoding="utf-8")
    return total_units


if __name__ == "__main__":
    n = seed_all_pre_primary_and_math()
    print(f"Seeded {n} Pre-Primary & Math units across all school levels successfully!")
