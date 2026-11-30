"""
QUESTION BANK CLI — xuất / nhập / sao lưu kho đề (database là nguồn chính)
=========================================================================
  python scripts/question_bank.py stats
  python scripts/question_bank.py export [--out data/exports/kho_de.json] [--csv]
  python scripts/question_bank.py import <file.json> [--dry-run]
  python scripts/question_bank.py backup

File JSON nhập/xuất dùng ĐÚNG định dạng cũ của question_pool.json:
  {"<Sách>|<Lớp>|<Tên unit>": {"tracing_pool": [...], "matching_pool": [...], ...}, ...}
-> Quy trình sửa câu hỏi hàng loạt: export -> sửa file (hoặc chạy tools/legacy_json/*) -> import.
Nhập là "tất cả hoặc không": 1 unit sai cấu trúc -> dừng, KHÔNG ghi unit nào.
"""
import argparse
import csv
import json
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core import db_router  # noqa: E402
from core import db_writer  # noqa: E402


def cmd_stats(_):
    total_u = total_q = 0
    print(f"{'Shard':<32}{'Unit':>6}{'Câu hỏi':>10}  Cập nhật")
    for spec in db_router.built_shards():
        con = db_router.connect_shard(spec)
        u = con.execute("SELECT COUNT(*) FROM units WHERE question_count > 0").fetchone()[0]
        q = con.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
        meta = dict(con.execute("SELECT key, value FROM meta"))
        con.close()
        total_u += u; total_q += q
        print(f"{spec.shard_id + '.db':<32}{u:>6}{q:>10}  {(meta.get('updated_at') or meta.get('built_at', ''))[:19]}")
    print(f"{'TỔNG':<32}{total_u:>6}{total_q:>10}")


def cmd_export(args):
    pool = db_router.export_pool()
    out = Path(args.out or ROOT / "data" / "exports" / f"kho_de_{datetime.now():%Y%m%d_%H%M%S}.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(pool, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Đã xuất {len(pool)} unit, {sum(len(v) for u in pool.values() for v in u.values())} câu -> {out}")
    if args.csv:
        cpath = out.with_suffix(".csv")
        with cpath.open("w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["Sách", "Lớp", "Unit", "Phần", "STT", "Nội dung", "Phương án / Phiên âm", "Đáp án", "Ghi chú"])
            for key, u in pool.items():
                book, grade, unit = key.split("|", 2)
                for sec, items in u.items():
                    for i, it in enumerate(items, 1):
                        if sec == "mcq_pool":
                            opts = it.get("options", []); idx = it.get("correct_option_index", 0)
                            row = [it.get("question_stem"), " | ".join(opts), opts[idx] if 0 <= idx < len(opts) else "?", it.get("explanation_vi")]
                        elif sec == "reading_pool":
                            row = [it.get("passage_title"), it.get("passage_text"),
                                   " // ".join(f"{q.get('question')} -> {q.get('answer')}" for q in it.get("questions", [])), ""]
                        else:
                            vals = list(it.values()) + ["", "", "", ""]
                            row = vals[:4]
                        w.writerow([book, grade, unit, sec, i] + row)
        print(f"Đã xuất bảng tính -> {cpath}")


def cmd_import(args):
    path = Path(args.file)
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        sys.exit("LỖI: file phải là object {\"Sách|Lớp|Unit\": {...}}")
    problems, plan = [], []
    for key, pool in data.items():
        parts = key.split("|", 2)
        if len(parts) != 3 or not all(p.strip() for p in parts):
            problems.append(f"Khóa sai định dạng (cần 'Sách|Lớp|Unit'): {key!r}"); continue
        errs = db_writer.validate_pool(pool)
        if errs:
            problems.append(f"{key}: " + "; ".join(errs[:5]))
        plan.append((parts, pool))
    if problems:
        print(f"DỪNG — {len(problems)} unit có lỗi, KHÔNG ghi gì vào database:")
        for p in problems[:30]:
            print("  -", p)
        sys.exit(1)
    exists = set(db_router.list_pool_keys())
    for (book, grade, unit), _ in plan:
        spec = db_router.resolve_shard(book, unit)
        tag = "cập nhật" if f"{book}|{grade}|{unit}" in exists else "THÊM MỚI"
        print(f"  {tag:<9} {spec.shard_id:<28} {book} | {grade} | {unit}")
    if args.dry_run:
        print(f"\n(Chạy thử) {len(plan)} unit hợp lệ. Bỏ --dry-run để ghi thật.")
        return
    shards = {db_router.resolve_shard(b, u).shard_id: db_router.resolve_shard(b, u) for (b, g, u), _ in plan}
    for spec in shards.values():                          # sao lưu 1 lần / shard trước khi ghi
        bk = db_writer.backup_shard(spec)
        if bk:
            print(f"  đã sao lưu {spec.shard_id} -> {bk.name}")
    for (book, grade, unit), pool in plan:
        db_writer.upsert_unit(book, grade, unit, pool, source=f"import:{path.name}", backup=False)
    print(f"\nĐã ghi {len(plan)} unit vào database.")


def cmd_backup(_):
    for spec in db_router.built_shards():
        print(f"  {spec.shard_id:<30} -> {db_writer.backup_shard(spec).name}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("stats")
    e = sub.add_parser("export"); e.add_argument("--out"); e.add_argument("--csv", action="store_true")
    i = sub.add_parser("import"); i.add_argument("file"); i.add_argument("--dry-run", action="store_true")
    sub.add_parser("backup")
    args = ap.parse_args()
    {"stats": cmd_stats, "export": cmd_export, "import": cmd_import, "backup": cmd_backup}[args.cmd](args)


if __name__ == "__main__":
    main()

