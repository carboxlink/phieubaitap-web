<#
.SYNOPSIS
    1-Click incremental content & audio publisher for PhieuBaiTap.
    1. Seeds any new Vietnamese/Math/KHTN units into databases/vi/.
    2. Incrementally synthesizes ONLY missing English Kokoro MP3 files.
    3. Rebuilds static/audio/en_manifest.json.
    4. Optionally syncs new MP3s to Cloudflare R2 if -R2Remote is provided (e.g. r2:phieubaitap-audio).
    5. Runs a fast smoke test before you git push.
#>
param(
    [string]$R2Remote = "",
    [switch]$SkipAudio
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
$py = Join-Path $root ".venv\Scripts\python.exe"
if (-not (Test-Path $py)) { $py = "python" }

Write-Host "[1/4] Updating VN core subjects (KHTN, Math, Vietnamese)..." -ForegroundColor Cyan
& $py scripts\seed_vn_core_subjects.py

if (-not $SkipAudio) {
    Write-Host "[2/4] Generating missing English TTS MP3 files (incremental)..." -ForegroundColor Cyan
    & $py scripts\prebuild_en_tts.py --voice en_female_warm
}

Write-Host "[3/4] Updating static/audio/en_manifest.json..." -ForegroundColor Cyan
& $py -c "import json, pathlib; c=pathlib.Path('static/audio/cache'); h=sorted(p.stem for p in c.glob('*.mp3') if p.stat().st_size>1024); o=pathlib.Path('static/audio/en_manifest.json'); o.write_text(json.dumps({'count':len(h),'voice_id':'en_female_warm','hashes':h},separators=(',',':')),encoding='utf-8'); print(f'Manifest updated: {len(h)} hashes')"

if ($R2Remote) {
    $rclone = Get-Command rclone -ErrorAction SilentlyContinue
    if (-not $rclone) { throw "rclone not found on PATH. Install rclone to sync MP3s to Cloudflare R2." }
    Write-Host "[3.5/4] Syncing new MP3 files to $R2Remote..." -ForegroundColor Cyan
    & rclone copy static\audio\cache $R2Remote --ignore-existing --transfers 16 --progress
}

Write-Host "[4/4] Running smoke test..." -ForegroundColor Cyan
& $py -c "from fastapi.testclient import TestClient; from main import app; c=TestClient(app); assert all(c.get(p).status_code==200 for p in ('/','/donate','/danh-muc','/ads.txt','/api/app-version')); print('ALL SMOKE TESTS PASSED!')"
Write-Host "Ready to git commit & git push!" -ForegroundColor Green
