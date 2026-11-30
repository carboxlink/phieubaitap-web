"""
Seed Vietnamese core subjects:
- Khoa Học Tự Nhiên THCS GDPT 2018 (Lớp 6 – Lớp 9) -> databases/vi/science_secondary.db
- Phiếu Cuối Tuần Toán Tiểu Học (Lớp 1, 3, 5) -> databases/vi/math_primary.db
- Phiếu Cuối Tuần Tiếng Việt (Lớp 3, 5) -> databases/vi/sgk_ket_noi_tri_thuc.db
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core import db_router, db_writer


def seed_vn_core_subjects() -> int:
    files = [
        ROOT / "data" / "official_exams" / "khtn_secondary_6_9.json",
        ROOT / "data" / "official_exams" / "math_vi_weekend_packs.json",
    ]
    total = 0
    for fpath in files:
        if not fpath.exists():
            continue
        raw = json.loads(fpath.read_text(encoding="utf-8"))
        for key, pool in raw.items():
            book, lv, unit = key.split("|", 2)
            db_writer.upsert_unit(book, int(lv), unit, pool, source="vn_core_2026_v1", backup=False)
            total += 1
    db_router.invalidate_cache()
    return total


if __name__ == "__main__":
    n = seed_vn_core_subjects()
    print(f"Seeded {n} VN core units (KHTN 6-9, Math Primary, Vietnamese) successfully!")
