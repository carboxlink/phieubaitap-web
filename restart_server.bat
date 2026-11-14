@echo off
chcp 65001 >nul
title PhieuBaiTap.net - Local Server (Port 8000)
cd /d "%~dp0"

echo [1/4] Dang tat Server cu bi treo tren cong 8000 (neu co)...
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :8000 ^| findstr LISTENING') do (
    taskkill /F /T /PID %%a >nul 2>&1
)

echo [2/4] Kiem tra moi truong Python...
REM Chon venv DAU TIEN thuc su dung duoc (khong chi ton tai thu muc).
REM Venv hong (thieu pip/uvicorn) se bi bo qua hoan toan.
set "VPY="
call :try_venv ".venv"
if not defined VPY call :try_venv ".venv-dev"

if defined VPY goto :run

echo     Khong co venv nao dung duoc - dang tao moi...
where py >nul 2>&1
if errorlevel 1 (
    echo [LOI] Khong tim thay launcher "py". Hay cai Python 3.12 roi chay lai.
    pause
    exit /b 1
)
REM Neu .venv dang bi khoa file, tao ten khac
set "NEWVENV=.venv"
if exist ".venv\Scripts\python.exe" (
    del /f /q ".venv\Scripts\python.exe" >nul 2>&1
    if exist ".venv\Scripts\python.exe" set "NEWVENV=.venv-dev"
)
echo     Dang tao %NEWVENV%...
py -3.12 -m venv "%NEWVENV%"
if errorlevel 1 (
    echo [LOI] Tao venv that bai. Thu dong VS Code / thu muc .venv dang bi khoa.
    pause
    exit /b 1
)
echo     Dang cai dat thu vien...
"%NEWVENV%\Scripts\python.exe" -m pip install --quiet --upgrade pip
"%NEWVENV%\Scripts\python.exe" -m pip install --quiet -r requirements.txt
if errorlevel 1 (
    echo [LOI] Cai dat thu vien that bai.
    pause
    exit /b 1
)
set "VPY=%NEWVENV%\Scripts\python.exe"

:run
if not exist ".env" (
    echo [CANH BAO] Chua co file .env - dang dung gia tri mac dinh trong config.py
    if exist ".env.example" echo             Sao chep: copy .env.example .env
)

echo [3/4] Dang mo trinh duyet http://127.0.0.1:8000 ...
start "" http://127.0.0.1:8000

echo [4/4] Dang khoi dong Server Uvicorn (dung %VPY%)...
"%VPY%" -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
pause
exit /b 0

REM ---------------------------------------------------------------------------
REM Kiem tra venv co chay duoc uvicorn khong. Neu OK -> gan VPY.
REM Neu thieu thu vien -> thu cai lai truoc khi bo qua.
:try_venv
set "CAND=%~1\Scripts\python.exe"
set "CFG=%~1\pyvenv.cfg"
if not exist "%CFG%" exit /b 0
if not exist "%CAND%" exit /b 0
"%CAND%" -c "import uvicorn" >nul 2>&1
if errorlevel 1 (
    echo     Tim thay %~1 nhung thieu thu vien - dang cai lai...
    "%CAND%" -m pip install --quiet -r requirements.txt >nul 2>&1
    "%CAND%" -c "import uvicorn" >nul 2>&1
    if errorlevel 1 (
        echo     %~1 hong hoac khong the cai dat - bo qua.
        exit /b 0
    )
)
set "VPY=%CAND%"
exit /b 0
