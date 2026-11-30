# Dong goi kho de (databases/en, databases/vi) + 3,889 file MP3 (static/audio/cache)
# thanh 1 file nen duy nhat de upload len VPS qua scp / SFTP.
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

$outFile = Join-Path $root "dist\vps_data_pack.tar.gz"
New-Item -ItemType Directory -Force -Path (Split-Path -Parent $outFile) | Out-Null
if (Test-Path $outFile) { Remove-Item $outFile -Force }

Write-Host "Dang nen databases/en, databases/vi va static/audio/cache..."
tar -czf $outFile databases/en databases/vi static/audio/cache
$mb = [math]::Round((Get-Item $outFile).Length / 1MB, 1)
Write-Host "Xong! File goi du lieu VPS: $outFile ($mb MB)"
Write-Host "Upload len VPS: scp dist/vps_data_pack.tar.gz root@<IP_VPS>:/opt/phieubaitap/"
Write-Host "Giai nen tren VPS: cd /opt/phieubaitap && tar -xzf vps_data_pack.tar.gz"
