# Windows desktop build

The desktop shell embeds the existing FastAPI UI in PyWebView. The server binds only to `127.0.0.1`; user databases and generated audio are stored under `%LOCALAPPDATA%\PhieuBaiTap`. Question databases and local TTS models are bundled with the app.

## Prerequisites

- 64-bit Windows and Python 3.12
- WebView2 Runtime
- Inno Setup 6 (`ISCC.exe` available on `PATH`)
- The project question databases and TTS model files in `databases\` and `models\tts\`

## Build

From the repository root, install the declared dependencies and run:

```powershell
python -m pip install -r requirements.txt
powershell -ExecutionPolicy Bypass -File .\scripts\build_windows_app.ps1
```

The installer is written to `dist\installer\PhieuBaiTap-Setup-1.0.0.exe`. The build is onedir because the bundled TTS models are large.
Before a release, keep the version in `core\desktop_app.py` and `scripts\PhieuBaiTap.iss` in sync. The version also isolates bundled question banks so updates do not overwrite user data.

## First-run configuration

Optional donation and ad settings can be placed in `%LOCALAPPDATA%\PhieuBaiTap\.env`, for example:

```dotenv
DONATE_URL=https://example.org/donate
DONATE_QR_IMAGE_URL=https://example.org/donate-qr.png
ADSENSE_ENABLED=False
```

Donate must remain voluntary and must not unlock app features. Partner software must only be offered as a clearly labeled link with an explicit user choice; never silently install it.

The desktop build does not enable Google OAuth because its local callback port is selected dynamically. Users can use local email/password accounts. AI worksheet generation and its API keys are not included; local TTS is retained.
