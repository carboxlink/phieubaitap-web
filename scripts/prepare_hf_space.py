"""
Chuẩn bị thư mục `dist/hf_space/` sạch sẽ sẵn sàng đẩy lên Hugging Face Spaces (Docker Free: 2 vCPU, 16 GB RAM).
- Tự động chạy Quality Gate `audit_all_content.py` trước khi xuất.
- Tạo `README.md` chuẩn HF Docker SDK (`app_port: 7860`) + `Dockerfile` chạy non-root user (uid=1000).
- Đóng gói trọn bộ mã nguồn, 17 kho đề SQLite (`databases/en`, `databases/vi`) và 3.991 MP3 Kokoro tối ưu.
"""
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "dist" / "hf_space"
OPT_AUDIO = ROOT / "dist" / "audio_opt"

HF_README = """---
title: PhieuBaiTap.net
emoji: 📝
colorFrom: blue
colorTo: indigo
sdk: docker
app_port: 7860
---

# PhieuBaiTap.net — Tạo Phiếu Bài Tập & Đề Thi Chuẩn In A4 Miễn Phí
"""

HF_DOCKERFILE = """FROM python:3.12-slim

RUN useradd -m -u 1000 user
ENV HOME=/home/user \\
    PATH=/home/user/.local/bin:$PATH \\
    PYTHONDONTWRITEBYTECODE=1 \\
    PYTHONUNBUFFERED=1 \\
    DESKTOP_APP=False \\
    ACTIVE_LANGUAGES=en,vi \\
    TTS_STATIC_ONLY=True \\
    USE_MOCK_DATA=True \\
    DONATE_QR_IMAGE_URL=/static/img/donate-qr.jpg \\
    PUBLIC_BASE_URL=https://phieubaitap.net \\
    PORT=7860

WORKDIR /app

COPY requirements-web.txt .
RUN pip install --no-cache-dir -r requirements-web.txt

COPY --chown=user main.py ./
COPY --chown=user core ./core
COPY --chown=user ai_engine ./ai_engine
COPY --chown=user analytics ./analytics
COPY --chown=user auth ./auth
COPY --chown=user monitor ./monitor
COPY --chown=user print_engine ./print_engine
COPY --chown=user seo ./seo
COPY --chown=user templates ./templates
COPY --chown=user static ./static
COPY --chown=user data ./data
COPY --chown=user databases ./databases

RUN mkdir -p /app/static/audio/cache /app/databases/en /app/databases/vi && chown -R user:user /app

USER user
EXPOSE 7860

CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port ${PORT:-7860} --workers 1"]
"""

INC_FILES = [
    "requirements-web.txt",
    "main.py",
    "data/mock_worksheet.json",
    "data/sgk_catalog.json",
    "data/curriculum_blueprint.json",
    "data/vietnam_exam_blueprints.json",
]
INC_DIRS = [
    "core", "ai_engine", "analytics", "auth", "monitor",
    "print_engine", "seo", "templates", "static", "databases/en", "databases/vi",
]
SKIP_PARTS = {"__pycache__", ".pytest_cache", ".git", ".venv", ".venv-dev"}
SKIP_SUF = {".pyc", ".pyo", ".log", ".bak", ".db-shm", ".db-wal", ".db-journal"}


def main() -> None:
    subprocess.run([sys.executable, str(ROOT / "scripts" / "audit_all_content.py")], check=True)
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "README.md").write_text(HF_README, encoding="utf-8")
    (OUT / "Dockerfile").write_text(HF_DOCKERFILE, encoding="utf-8")

    cnt = 2
    for rel in INC_FILES:
        src = ROOT / rel
        if src.is_file():
            dst = OUT / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            cnt += 1

    for d in INC_DIRS:
        base = ROOT / d
        if not base.is_dir():
            continue
        for p in base.rglob("*"):
            if not p.is_file():
                continue
            arc = p.relative_to(ROOT).as_posix()
            if arc.startswith("static/audio/cache/"):
                continue
            if any(x in SKIP_PARTS for x in p.parts) or p.suffix.lower() in SKIP_SUF:
                continue
            dst = OUT / arc
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, dst)
            cnt += 1

    audio_dst = OUT / "static" / "audio" / "cache"
    audio_dst.mkdir(parents=True, exist_ok=True)
    mp3s = sorted(OPT_AUDIO.glob("*.mp3"))
    assert len(mp3s) >= 3900, f"Missing optimized MP3s in {OPT_AUDIO}"
    for p in mp3s:
        shutil.copy2(p, audio_dst / p.name)
        cnt += 1

    total_mb = sum(f.stat().st_size for f in OUT.rglob("*") if f.is_file()) / (1024 * 1024)
    print(f"HF_SPACE_READY: {OUT} ({cnt} files, {total_mb:.1f} MB)")


if __name__ == "__main__":
    main()
