"""
BUILD AUDIT REPORT — xuất project_and_db_audit.txt (< 1 MB) ở gốc dự án
=======================================================================
Chạy: python scripts/build_audit_report.py

Nội dung:
  1. Cây thư mục dự án (bỏ .venv*, venv, __pycache__, .git, node_modules)
  2. Thống kê mọi file .db trong databases/ (dung lượng, bảng, số dòng,
     câu hỏi theo level/unit, 2 dòng mẫu mỗi bảng)
  3. Toàn bộ mã nguồn .py / .html / .css / .js (bỏ *.min.*, bỏ file .json dữ liệu)

Quyền riêng tư: dòng mẫu của core_system.db được CHE email / họ tên / avatar,
vì file báo cáo có thể được gửi cho người khác hoặc đẩy lên repo.
Mọi database được mở ở chế độ CHỈ ĐỌC.
"""
import re
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_FILE = ROOT / "scripts" / "project_and_db_audit.txt"
DB_DIR = ROOT / "databases"
MAX_BYTES = 1024 * 1024

SKIP_DIRS = {".venv", "venv", ".venv-dev", "__pycache__", ".git", "node_modules"}
CODE_EXTS = {".py", ".html", ".css", ".js"}
PII_COLUMNS = {"email", "user_email", "full_name", "avatar_url", "custom_header_title", "custom_footer_contact"}
SAMPLE_VALUE_MAX = 160


def human_size(n: int) -> str:
    return f"{n / 1024 / 1024:.2f} MB" if n >= 1024 * 1024 else f"{n / 1024:.1f} KB"


def is_skipped(path: Path) -> bool:
    return any(part in SKIP_DIRS for part in path.relative_to(ROOT).parts)


# ---------------------------------------------------------------------------
# 1. CÂY THƯ MỤC
# ---------------------------------------------------------------------------
def build_tree(folder: Path, prefix: str = "") -> list:
    entries = sorted((p for p in folder.iterdir() if p.name not in SKIP_DIRS),
                     key=lambda p: (p.is_file(), p.name.lower()))
    lines = []
    for i, p in enumerate(entries):
        last = i == len(entries) - 1
        branch = "└── " if last else "├── "
        if p.is_dir():
            lines.append(f"{prefix}{branch}{p.name}/")
            lines.extend(build_tree(p, prefix + ("    " if last else "│   ")))
        else:
            lines.append(f"{prefix}{branch}{p.name}  ({human_size(p.stat().st_size)})")
    return lines


# ---------------------------------------------------------------------------
# 2. THỐNG KÊ DATABASE
# ---------------------------------------------------------------------------
def mask(col: str, value):
    if value is None or col not in PII_COLUMNS:
        return value
    s = str(value)
    if "@" in s:
        user, _, domain = s.partition("@")
        return f"{user[:1]}***@{domain}"
    return s[:1] + "***" if s else s


def short(value) -> str:
    s = "NULL" if value is None else str(value).replace("\n", "\\n")
    return s if len(s) <= SAMPLE_VALUE_MAX else s[:SAMPLE_VALUE_MAX] + f"… (+{len(s) - SAMPLE_VALUE_MAX} ký tự)"


def db_report(db_path: Path) -> list:
    rel = db_path.relative_to(ROOT).as_posix()
    out = ["", "=" * 100, f"DATABASE: {rel}   |   Dung lượng: {human_size(db_path.stat().st_size)}", "=" * 100]
    con = sqlite3.connect(f"file:{db_path.as_posix()}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    try:
        tables = [r[0] for r in con.execute(
            "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
        meta = {}
        if "meta" in tables:
            meta = {r["key"]: r["value"] for r in con.execute("SELECT key, value FROM meta")}
            out.append(f"Giáo trình: {meta.get('display_name', '?')}  |  lang={meta.get('lang')}  "
                       f"|  schema v{meta.get('schema_version')}  |  build lúc {meta.get('built_at', '?')[:19]}")

        out.append("\n[Bảng & số bản ghi]")
        for t in tables:
            n = con.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0]
            note = "  (bảng nội bộ của SQLite)" if t.startswith("sqlite_") else ""
            out.append(f"  - {t:<22} {n:>8} dòng{note}")
        idx = [r[0] for r in con.execute(
            "SELECT name FROM sqlite_master WHERE type='index' AND name NOT LIKE 'sqlite_%' ORDER BY name")]
        if idx:
            out.append(f"  Index: {', '.join(idx)}")

        if "questions" in tables:
            out.extend(question_stats(con))
        if "worksheets" in tables:
            out.append("\n[Phiếu bài tập đã lưu theo bộ sách]")
            for r in con.execute("SELECT book_series, COUNT(*) n FROM worksheets "
                                 "GROUP BY book_series ORDER BY n DESC"):
                out.append(f"  - {str(r['book_series']):<45} {r['n']:>5}")

        out.append("\n[2 dòng dữ liệu mẫu mỗi bảng]")
        for t in tables:
            if t.startswith("sqlite_"):
                continue
            rows = con.execute(f'SELECT * FROM "{t}" LIMIT 2').fetchall()
            out.append(f"  ▸ {t}" + ("  (trống)" if not rows else ""))
            for i, row in enumerate(rows, 1):
                cells = ", ".join(f"{c}={short(mask(c, row[c]))}" for c in row.keys())
                out.append(f"     #{i}: {cells}")
    finally:
        con.close()
    return out


def question_stats(con) -> list:
    out = ["\n[Câu hỏi theo level × section]"]
    sections = [r[0] for r in con.execute("SELECT DISTINCT section FROM questions ORDER BY section")]
    if not sections:
        return out + ["  (chưa có câu hỏi)"]
    out.append("  " + f"{'level':<7}" + "".join(f"{s:>10}" for s in sections) + f"{'TỔNG':>9}")
    for (level,) in con.execute("SELECT DISTINCT level FROM questions ORDER BY CAST(level AS INTEGER)"):
        counts = dict(con.execute("SELECT section, COUNT(*) FROM questions WHERE level=? GROUP BY section",
                                  (level,)).fetchall())
        out.append("  " + f"{level:<7}" + "".join(f"{counts.get(s, 0):>10}" for s in sections)
                   + f"{sum(counts.values()):>9}")
    out.append("\n[Câu hỏi theo level / unit]")
    for r in con.execute("""SELECT u.level, u.unit_name, u.unit_order, u.question_count,
                                   (u.vocab_json IS NOT NULL) has_vocab
                            FROM units u ORDER BY CAST(u.level AS INTEGER), u.unit_order, u.pool_order"""):
        flag = "  [+vocab/grammar]" if r["has_vocab"] else ""
        out.append(f"  L{r['level']:<3} {r['question_count']:>5} câu  │ {r['unit_name']}{flag}")
    dup = con.execute("SELECT COUNT(*) FROM (SELECT content_hash FROM questions GROUP BY unit_id, section, "
                      "content_hash HAVING COUNT(*) > 1)").fetchone()[0]
    out.append(f"\n  Nhóm câu trùng nội dung trong cùng unit/section: {dup}"
               + ("  (giữ nguyên như nguồn để không đổi kết quả trộn đề)" if dup else ""))
    return out


# ---------------------------------------------------------------------------
# 3. MÃ NGUỒN
# ---------------------------------------------------------------------------
def code_files() -> list:
    files = []
    for p in sorted(ROOT.rglob("*"), key=lambda x: x.relative_to(ROOT).as_posix().lower()):
        if not p.is_file() or is_skipped(p) or p.suffix.lower() not in CODE_EXTS:
            continue
        if re.search(r"\.min\.(js|css)$", p.name, re.IGNORECASE):
            continue
        files.append(p)
    return files


def main() -> int:
    parts = [
        "PROJECT & DATABASE AUDIT — phieubaitap.net",
        f"Tạo lúc: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"Thư mục gốc: {ROOT}",
        "Lưu ý: dòng mẫu của core_system.db đã được che email / họ tên / avatar.",
        "",
        "#" * 100, "# PHẦN 1. CÂY THƯ MỤC DỰ ÁN (bỏ .venv, .venv-dev, venv, __pycache__, .git, node_modules)",
        "#" * 100,
        f"{ROOT.name}/",
        *build_tree(ROOT),
        "", "#" * 100, "# PHẦN 2. THỐNG KÊ DATABASE TRONG databases/", "#" * 100,
    ]
    dbs = sorted(DB_DIR.rglob("*.db"), key=lambda p: (p.parent != DB_DIR, p.as_posix())) if DB_DIR.exists() else []
    total = sum(p.stat().st_size for p in dbs)
    parts.append(f"\nTổng: {len(dbs)} file .db, {human_size(total)}")
    for p in dbs:
        parts.append(f"  - {p.relative_to(ROOT).as_posix():<45} {human_size(p.stat().st_size):>10}")
    for p in dbs:
        parts.extend(db_report(p))

    files = code_files()
    parts += ["", "#" * 100,
              f"# PHẦN 3. MÃ NGUỒN ({len(files)} file .py/.html/.css/.js — bỏ *.min.* và file .json dữ liệu)",
              "#" * 100]
    for p in files:
        text = p.read_text(encoding="utf-8", errors="replace")
        rel = p.relative_to(ROOT).as_posix()
        parts += ["", "=" * 100, f"FILE: {rel}   ({len(text.splitlines())} dòng, {human_size(p.stat().st_size)})",
                  "=" * 100, text.rstrip()]

    data = ("\n".join(parts) + "\n").encode("utf-8")
    if len(data) > MAX_BYTES:
        print(f"LỖI: báo cáo {human_size(len(data))} vượt giới hạn 1 MB — không ghi file.")
        return 1
    OUT_FILE.write_bytes(data)
    print(f"Đã ghi {OUT_FILE.name}: {human_size(len(data))} | {len(dbs)} database | {len(files)} file mã nguồn")
    return 0


if __name__ == "__main__":
    sys.exit(main())

