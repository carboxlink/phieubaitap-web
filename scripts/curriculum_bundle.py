"""
Đóng gói & tái tạo 17 kho đề SQLite (`databases/en`, `databases/vi`) qua 1 file `data/curriculum_bundle.json.gz` (~1 MB)
để deploy Render/Docker từ GitHub mà KHÔNG cần commit bất kỳ file `.db` nào lên Git (đúng Luật 5 GEMINI.md).
"""
import gzip
import json
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

BUNDLE_PATH = ROOT / "data" / "curriculum_bundle.json.gz"


def export_bundle() -> None:
    payload = {}
    for lang in ("en", "vi"):
        for db in sorted((ROOT / "databases" / lang).glob("*.db")):
            rel = f"{lang}/{db.name}"
            con = sqlite3.connect(db)
            schema = [
                r[0] for r in con.execute(
                    "SELECT sql FROM sqlite_master WHERE sql IS NOT NULL AND name NOT LIKE 'sqlite_%' ORDER BY CASE type WHEN 'table' THEN 0 ELSE 1 END"
                ).fetchall()
            ]
            units = con.execute("SELECT * FROM units").fetchall()
            u_cols = [d[0] for d in con.execute("SELECT * FROM units LIMIT 0").description]
            qs = con.execute("SELECT * FROM questions").fetchall()
            q_cols = [d[0] for d in con.execute("SELECT * FROM questions LIMIT 0").description]
            con.close()
            payload[rel] = {"schema": schema, "u_cols": u_cols, "units": units, "q_cols": q_cols, "questions": qs}

    BUNDLE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(BUNDLE_PATH, "wt", encoding="utf-8", compresslevel=9) as f:
        json.dump(payload, f, ensure_ascii=False, separators=(",", ":"))
    kb = BUNDLE_PATH.stat().st_size / 1024
    print(f"EXPORT_BUNDLE_OK: {len(payload)} shards -> {BUNDLE_PATH.name} ({kb:.1f} KB)")


def build_dbs(target_root: Path = ROOT) -> None:
    with gzip.open(BUNDLE_PATH, "rt", encoding="utf-8") as f:
        payload = json.load(f)

    total_u, total_q = 0, 0
    for rel, spec in payload.items():
        db_path = target_root / "databases" / rel
        db_path.parent.mkdir(parents=True, exist_ok=True)
        if db_path.exists():
            db_path.unlink()
        con = sqlite3.connect(db_path)
        for ddl in spec["schema"]:
            con.execute(ddl)
        if spec["units"]:
            ph = ",".join(["?"] * len(spec["u_cols"]))
            cols = ",".join(spec["u_cols"])
            con.executemany(f"INSERT INTO units ({cols}) VALUES ({ph})", spec["units"])
            total_u += len(spec["units"])
        if spec["questions"]:
            ph = ",".join(["?"] * len(spec["q_cols"]))
            cols = ",".join(spec["q_cols"])
            con.executemany(f"INSERT INTO questions ({cols}) VALUES ({ph})", spec["questions"])
            total_q += len(spec["questions"])
        con.commit()
        con.close()
    print(f"BUILD_DBS_OK: {len(payload)} shards, {total_u} units, {total_q} questions")


if __name__ == "__main__":
    if "--export" in sys.argv:
        export_bundle()
    elif "--build" in sys.argv:
        build_dbs()
    else:
        print("Usage: python scripts/curriculum_bundle.py --export | --build")
        sys.exit(1)
