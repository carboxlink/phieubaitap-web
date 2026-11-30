"""
BƯỚC 2: THANH LỌC KHO CÂU HỎI CŨ, SAO LƯU LEGACY & TỐI ƯU DUNG LƯỢNG SQLITE (VACUUM)
====================================================================================
- BẢO VỆ TUYỆT ĐỐI `databases/core_users.db` và `databases/core_system.db`.
- Sao lưu toàn bộ các DB phân mảnh đề thi hiện có sang `databases/_backup_legacy/`.
- Xóa toàn bộ dữ liệu câu hỏi cũ, khởi tạo lại Schema chuẩn hóa v2 (`passages` + `questions`),
  và chạy `VACUUM;` đưa toàn bộ các file `.db` phân mảnh về dung lượng tối thiểu sạch 100%.
"""
import hashlib
import sqlite3
import sys
from pathlib import Path
from typing import Dict, Tuple

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core import db_router  # noqa: E402
from core.db_router import DATABASES_DIR, PROTECTED_DB_NAMES, SHARDS  # noqa: E402
from core.db_writer import SHARD_SCHEMA, touch_meta  # noqa: E402

LEGACY_BACKUP_DIR = DATABASES_DIR / "_backup_legacy"


def _protected_fingerprint() -> Dict[str, Tuple[int, str]]:
    """Chụp dấu vân tay kích thước & SHA-256 của DB người dùng để chứng minh bất biến 100%."""
    snap: Dict[str, Tuple[int, str]] = {}
    for name in PROTECTED_DB_NAMES:
        p = DATABASES_DIR / name
        if p.exists():
            data = p.read_bytes()
            snap[name] = (len(data), hashlib.sha256(data).hexdigest())
    return snap


def backup_shard_to_legacy(src_path: Path, lang: str, slug: str) -> Path:
    dest_dir = LEGACY_BACKUP_DIR / lang
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest_path = dest_dir / f"{slug}.db"
    src_con = sqlite3.connect(f"file:{src_path.as_posix()}?mode=ro", uri=True)
    dst_con = sqlite3.connect(dest_path)
    try:
        src_con.backup(dst_con)
    finally:
        src_con.close()
        dst_con.close()
    return dest_path


def purge_and_vacuum_all_shards() -> list:
    before_protected = _protected_fingerprint()
    LEGACY_BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    summary = []

    for shard_id, spec in sorted(SHARDS.items()):
        if spec.path.name in PROTECTED_DB_NAMES:
            raise RuntimeError(f"VI PHẠM AN TOÀN: Chạm vào DB bảo vệ {spec.path}")

        existed = spec.path.exists()
        old_bytes = spec.path.stat().st_size if existed else 0
        old_q_count = 0
        backup_file = ""

        if existed:
            con_ro = sqlite3.connect(f"file:{spec.path.as_posix()}?mode=ro", uri=True)
            try:
                tables = {r[0] for r in con_ro.execute("SELECT name FROM sqlite_master WHERE type='table'")}
                if "questions" in tables:
                    old_q_count = int(con_ro.execute("SELECT COUNT(*) FROM questions").fetchone()[0])
            finally:
                con_ro.close()

            b_path = backup_shard_to_legacy(spec.path, spec.lang, spec.slug)
            backup_file = str(b_path.relative_to(ROOT))

        spec.path.parent.mkdir(parents=True, exist_ok=True)
        # Mở kết nối autocommit (isolation_level=None) để thực thi DROP, RECREATE & VACUUM sạch sẽ
        con = sqlite3.connect(spec.path, isolation_level=None)
        try:
            con.execute("PRAGMA foreign_keys=OFF;")
            con.execute("DROP TABLE IF EXISTS questions;")
            con.execute("DROP TABLE IF EXISTS passages;")
            con.execute("DROP TABLE IF EXISTS units;")
            con.execute("DROP TABLE IF EXISTS meta;")
            con.execute("PRAGMA journal_mode=DELETE;")
            con.executescript(SHARD_SCHEMA)
            touch_meta(con, spec)
            con.execute("VACUUM;")
            con.execute("PRAGMA journal_mode=WAL;")
            con.execute("PRAGMA foreign_keys=ON;")
        finally:
            con.close()

        new_bytes = spec.path.stat().st_size
        summary.append({
            "shard": shard_id,
            "existed": existed,
            "old_questions": old_q_count,
            "old_kb": round(old_bytes / 1024, 1),
            "new_kb": round(new_bytes / 1024, 1),
            "backup": backup_file or "(new shard)",
        })

    db_router.invalidate_cache()
    after_protected = _protected_fingerprint()
    if before_protected != after_protected:
        raise RuntimeError("CẢNH BÁO NGHIÊM TRỌNG: Dấu vân tay DB người dùng bị thay đổi!")

    return summary


if __name__ == "__main__":
    print("=" * 84)
    print("BƯỚC 2: SAO LƯU LEGACY -> XÓA DỮ LIỆU ĐỀ CŨ -> CHUẨN HÓA SCHEMA v2 -> VACUUM")
    print("=" * 84)
    rows = purge_and_vacuum_all_shards()
    total_purged = sum(r["old_questions"] for r in rows)
    old_total_kb = sum(r["old_kb"] for r in rows)
    new_total_kb = sum(r["new_kb"] for r in rows)
    for r in rows:
        print(
            f"  [{r['shard']:<26}] Purged: {r['old_questions']:>5} câu | "
            f"{r['old_kb']:>7.1f} KB -> {r['new_kb']:>5.1f} KB | Backup: {r['backup']}"
        )
    print("-" * 84)
    print(
        f"HOÀN TẤT: Đã thanh lọc {total_purged} câu cũ trên {len(rows)} shards | "
        f"Dung lượng: {old_total_kb:.1f} KB -> {new_total_kb:.1f} KB | "
        f"DB Người dùng (core_users.db & core_system.db): AN TOÀN 100%!"
    )

