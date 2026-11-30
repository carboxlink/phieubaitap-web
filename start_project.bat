@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion
title PhieuBaiTap.net - Khoi Dong Ban Cap Nhat Moi Nhat (Port 8068)
cd /d "%~dp0"

set "PYTHONDONTWRITEBYTECODE=1"
set "PYTHONUTF8=1"

echo ============================================================================
echo   PHIEUBAITAP.NET - KHOI DONG HE THONG VOI CAP NHAT MOI NHAT (PORT 8068)
echo ============================================================================

echo [1/5] Dang tat triet de cac tien trinh Server cu tren cong 8068 (neu co)...
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :8068 ^| findstr LISTENING') do (
    if not "%%a"=="0" (
        echo       - Dang dong PID %%a...
        taskkill /F /T /PID %%a >nul 2>&1
    )
)

echo [2/5] Dang don sach bo nho dem Python (__pycache__ / .pyc) de nap code moi nhat...
for %%d in (ai_engine analytics auth billing core monitor print_engine seo scripts tests) do (
    if exist "%%d\__pycache__" rd /s /q "%%d\__pycache__" >nul 2>&1
)
if exist "__pycache__" rd /s /q "__pycache__" >nul 2>&1

echo [3/5] Dang kiem tra moi truong Python (.venv)...
set "VPY="
call :try_venv ".venv"
if not defined VPY call :try_venv ".venv-dev"

if not defined VPY (
    echo [LOI] Khong tim thay moi truong .venv hop le!
    pause
    exit /b 1
)
echo       - Su dung Python: %VPY%

if not exist ".env" (
    if exist ".env.example" (
        echo       - Chua co file .env, dang khoi tao tu .env.example...
        copy /y ".env.example" ".env" >nul
    )
)

echo [4/5] Hen gio mo trinh duyet ngay khi Server san sang (kem ma chong cache)...
set "CACHE_BUST=%RANDOM%%RANDOM%"
start "" /b powershell -NoProfile -WindowStyle Hidden -Command ^
    "for ($i=0; $i -lt 40; $i++) { try { $c = New-Object Net.Sockets.TcpClient('127.0.0.1', 8068); $c.Close(); Start-Process 'http://127.0.0.1:8068/?v=%CACHE_BUST%'; break } catch { Start-Sleep -Milliseconds 300 } }"

echo [5/5] Dang khoi dong FastAPI + Uvicorn (Live-Reload .py, .html, .css, .js)...
echo       - Moi chinh sua code/CSS/JS/HTML deu duoc cap nhat tuc thi (No-Cache).
echo ----------------------------------------------------------------------------
"%VPY%" -B -m uvicorn main:app ^
    --host 127.0.0.1 ^
    --port 8068 ^
    --reload ^
    --reload-dir ai_engine ^
    --reload-dir analytics ^
    --reload-dir auth ^
    --reload-dir billing ^
    --reload-dir core ^
    --reload-dir monitor ^
    --reload-dir print_engine ^
    --reload-dir seo ^
    --reload-dir static ^
    --reload-dir templates ^
    --reload-include "*.py" ^
    --reload-include "*.html" ^
    --reload-include "*.css" ^
    --reload-include "*.js"

pause
exit /b 0

:try_venv
set "CAND=%~1\Scripts\python.exe"
set "CFG=%~1\pyvenv.cfg"
if not exist "%CFG%" exit /b 0
if not exist "%CAND%" exit /b 0
"%CAND%" -c "import uvicorn, fastapi" >nul 2>&1
if errorlevel 1 exit /b 0
set "VPY=%CAND%"
exit /b 0
