import logging
import os
import secrets
import shutil
import socket
import sys
import threading
import time
import traceback
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen


HOST = "127.0.0.1"
APP_NAME = "PhieuBaiTap"
APP_VERSION = "1.1.0"
SHARD_LANGUAGES = ("en", "ja", "ko", "vi", "zh")


def _resource_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent.parent


def _app_data_dir() -> Path:
    base = os.getenv("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local")
    return Path(base) / APP_NAME


def _copy_question_shards(resource_dir: Path, question_data_dir: Path) -> None:
    source_root = resource_dir / "databases"
    if not source_root.is_dir():
        raise FileNotFoundError(f"Bundled question databases are missing: {source_root}")

    copied = 0
    for language in SHARD_LANGUAGES:
        source_dir = source_root / language
        if not source_dir.is_dir():
            continue
        for source in source_dir.rglob("*.db"):
            target = question_data_dir / source.relative_to(source_root)
            if target.exists():
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target)
            copied += 1
    if copied == 0 and not any((question_data_dir / lang).exists() for lang in SHARD_LANGUAGES):
        raise FileNotFoundError("No question database shards were bundled with the app.")


def _prepare_environment() -> tuple[Path, Path]:
    resource_dir = _resource_dir()
    data_dir = _app_data_dir()
    data_dir.mkdir(parents=True, exist_ok=True)
    log_dir = data_dir / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        filename=log_dir / "desktop.log",
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    question_data_dir = data_dir / "question-banks" / APP_VERSION

    secret_path = data_dir / "secret.key"
    try:
        with secret_path.open("x", encoding="ascii") as secret_file:
            secret_file.write(secrets.token_hex(32))
    except FileExistsError:
        pass

    os.environ["DESKTOP_APP"] = "True"
    os.environ["PBT_APP_DATA_DIR"] = str(data_dir)
    os.environ["SECRET_KEY"] = secret_path.read_text(encoding="ascii").strip()
    os.environ["CORE_DB_PATH"] = str(data_dir / "core_system.db")
    os.environ["USER_DB_PATH"] = str(data_dir / "core_users.db")
    os.environ["PBT_DATABASES_DIR"] = str(question_data_dir)
    os.environ["PBT_TTS_MODELS_DIR"] = str(resource_dir / "models" / "tts")
    os.environ["PBT_AUDIO_CACHE_DIR"] = str(data_dir / "audio-cache")

    _copy_question_shards(resource_dir, question_data_dir)
    return resource_dir, data_dir


def _wait_for_server(server_thread: threading.Thread, url: str) -> None:
    deadline = time.monotonic() + 30
    while time.monotonic() < deadline:
        if not server_thread.is_alive():
            raise RuntimeError("The local application server stopped before becoming ready.")
        try:
            with urlopen(f"{url}/favicon.ico", timeout=0.5):
                return
        except (OSError, URLError):
            time.sleep(0.2)
    raise TimeoutError("The local application server did not become ready within 30 seconds.")


def run_desktop() -> None:
    _prepare_environment()

    import webview
    import uvicorn
    from main import app

    listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    listener.bind((HOST, 0))
    listener.listen()
    port = listener.getsockname()[1]
    url = f"http://{HOST}:{port}"

    server = uvicorn.Server(
        uvicorn.Config(app, host=HOST, port=port, log_level="warning", access_log=False)
    )
    server_thread = threading.Thread(
        target=server.run,
        kwargs={"sockets": [listener]},
        name="worksheet-local-server",
        daemon=True,
    )
    server_thread.start()

    try:
        _wait_for_server(server_thread, url)
        webview.create_window(
            APP_NAME,
            f"{url}/",
            width=1440,
            height=960,
            min_size=(960, 700),
        )
        webview.start(debug=False)
    finally:
        server.should_exit = True
        server_thread.join(timeout=10)
        if server_thread.is_alive():
            raise RuntimeError("The local application server did not shut down cleanly.")


def _show_uncaught_exception(exception_type, exception, traceback_object) -> None:
    message = "".join(traceback.format_exception(exception_type, exception, traceback_object))
    if os.name == "nt":
        import ctypes
        ctypes.windll.user32.MessageBoxW(None, message[-3000:], APP_NAME, 0x10)
    sys.__excepthook__(exception_type, exception, traceback_object)


def _log_uncaught_thread_exception(args) -> None:
    logging.getLogger("desktop").critical(
        "Unhandled exception in thread %s",
        args.thread.name,
        exc_info=(args.exc_type, args.exc_value, args.exc_traceback),
    )


if __name__ == "__main__":
    sys.excepthook = _show_uncaught_exception
    threading.excepthook = _log_uncaught_thread_exception
    run_desktop()
