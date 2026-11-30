from pathlib import Path

from PyInstaller.utils.hooks import collect_all, collect_submodules

ROOT = Path(SPECPATH).parent.parent
datas = []
binaries = []
hiddenimports = []


def add_folder(folder: str) -> None:
    source = ROOT / folder
    if not source.is_dir():
        return
    for path in source.rglob("*"):
        if not path.is_file() or "audio-cache" in path.parts or "cache" in path.parts:
            continue
        if path.name.endswith(("-shm", "-wal")):
            continue
        datas.append((str(path), str(path.parent.relative_to(ROOT))))


for folder in ("static", "print_engine", "templates", str(Path("models") / "tts")):
    add_folder(folder)

for filename in (
    "curriculum_blueprint.json",
    "mock_worksheet.json",
    "sgk_catalog.json",
    "vietnam_exam_blueprints.json",
):
    source = ROOT / "data" / filename
    if source.is_file():
        datas.append((str(source), "data"))

for language in ("en", "ja", "ko", "vi", "zh"):
    shard_root = ROOT / "databases" / language
    if shard_root.is_dir():
        for source in shard_root.rglob("*.db"):
            datas.append((str(source), str(source.parent.relative_to(ROOT))))

for package in (
    "webview",
    "uvicorn",
    "fastapi",
    "sqladmin",
    "numpy",
    "soundfile",
    "onnxruntime",
    "kokoro_onnx",
    "misaki",
    "phonemizer",
    "espeakng_loader",
    "vieneu",
    "imageio_ffmpeg",
):
    package_datas, package_binaries, package_hidden = collect_all(package)
    datas += package_datas
    binaries += package_binaries
    hiddenimports += package_hidden

for package in ("ai_engine", "analytics", "auth", "core", "monitor", "seo"):
    hiddenimports += collect_submodules(package)

a = Analysis(
    [str(ROOT / "core" / "desktop_app.py")],
    pathex=[str(ROOT)],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["instructor", "litellm"],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="PhieuBaiTap",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
)
collection = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name="PhieuBaiTap",
)
