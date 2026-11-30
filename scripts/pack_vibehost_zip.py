"""Đóng gói bản deploy gọn sạch cho Vibe Host (Mắt Bão) thành 1 file ZIP chuẩn Linux."""
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parent.parent
OUT_ZIP = ROOT / "dist" / "phieubaitap_vibehost.zip"

INCLUDE_FILES = [
    "Dockerfile",
    ".dockerignore",
    "requirements-web.txt",
    "main.py",
    "data/mock_worksheet.json",
    "data/sgk_catalog.json",
    "data/curriculum_blueprint.json",
    "data/vietnam_exam_blueprints.json",
]

INCLUDE_DIRS = [
    "core",
    "ai_engine",
    "analytics",
    "auth",
    "monitor",
    "print_engine",
    "seo",
    "templates",
    "static",
    "databases/en",
    "databases/vi",
]

SKIP_PARTS = {"__pycache__", ".pytest_cache", ".git", ".venv", ".venv-dev"}
SKIP_SUFFIXES = {".pyc", ".pyo", ".log", ".bak", ".db-shm", ".db-wal", ".db-journal"}


def should_skip(path: Path) -> bool:
    if any(p in SKIP_PARTS for p in path.parts):
        return True
    if path.suffix.lower() in SKIP_SUFFIXES:
        return True
    return False


def main() -> None:
    OUT_ZIP.parent.mkdir(parents=True, exist_ok=True)
    if OUT_ZIP.exists():
        OUT_ZIP.unlink()

    count = 0
    with zipfile.ZipFile(OUT_ZIP, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for rel in INCLUDE_FILES:
            src = ROOT / rel
            if src.is_file():
                zf.write(src, rel.replace("\\", "/"))
                count += 1
        # Ghi ban sao requirements-web.txt thanh requirements.txt de PaaS Python auto-detect an toan
        req_web = ROOT / "requirements-web.txt"
        if req_web.is_file():
            zf.write(req_web, "requirements.txt")
            count += 1

        for rel_dir in INCLUDE_DIRS:
            base = ROOT / rel_dir
            if not base.is_dir():
                continue
            for p in base.rglob("*"):
                if not p.is_file() or should_skip(p):
                    continue
                arc = p.relative_to(ROOT).as_posix()
                zf.write(p, arc)
                count += 1

    size_mb = OUT_ZIP.stat().st_size / (1024 * 1024)
    print(f"OK: {OUT_ZIP} ({count} files, {size_mb:.1f} MB)")


if __name__ == "__main__":
    main()
