#Requires -Version 5
$ErrorActionPreference = 'Continue'
$kit = 'D:\tools\voicekit'
$ahkDir = 'D:\tools\AutoHotkey'
$ahkExe = Join-Path $ahkDir 'AutoHotkey64.exe'
$script = Join-Path $kit 'F2dictate.ahk'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

# 1) AutoHotkey
if (-not (Test-Path $ahkExe)) {
  Write-Output 'AutoHotkey missing; downloading from GitHub...'
  try {
    $rel = Invoke-RestMethod 'https://api.github.com/repos/AutoHotkey/AutoHotkey/releases/latest' -Headers @{ 'User-Agent' = 'voicekit' } -TimeoutSec 30
    $url = ($rel.assets | Where-Object { $_.name -match '\.zip$' } | Select-Object -First 1).browser_download_url
    $tmp = Join-Path $env:TEMP 'ahk.zip'
    Invoke-WebRequest $url -OutFile $tmp -TimeoutSec 180 -UseBasicParsing
    New-Item -ItemType Directory -Force -Path $ahkDir | Out-Null
    Expand-Archive $tmp $ahkDir -Force
  } catch { Write-Output ('AHK install FAILED: ' + $_.Exception.Message) }
}
Write-Output ('AHK: ' + (Test-Path $ahkExe))

# 2) ffmpeg
$ffDir = 'D:\tools\ffmpeg'
$ffExe = Join-Path $ffDir 'bin\ffmpeg.exe'
if (-not (Test-Path $ffExe)) {
  Write-Output 'ffmpeg missing; downloading from gyan.dev...'
  try {
    $tmpf = Join-Path $env:TEMP 'ffmpeg.zip'
    Invoke-WebRequest 'https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip' -OutFile $tmpf -TimeoutSec 600 -UseBasicParsing
    $unz = Join-Path $env:TEMP 'ffx'
    Expand-Archive $tmpf $unz -Force
    $bin = (Get-ChildItem -Recurse -Filter ffmpeg.exe $unz | Select-Object -First 1).DirectoryName
    New-Item -ItemType Directory -Force -Path (Join-Path $ffDir 'bin') | Out-Null
    Copy-Item (Join-Path $bin '*') (Join-Path $ffDir 'bin') -Recurse -Force
  } catch { Write-Output ('ffmpeg install FAILED: ' + $_.Exception.Message) }
}
Write-Output ('ffmpeg: ' + (Test-Path $ffExe))

# 3) python + edge_tts
$py = 'C:\Users\PC\AppData\Local\Programs\Python\Python314\python.exe'
if (-not (Test-Path $py)) { $found = (Get-Command python -ErrorAction SilentlyContinue).Source; if ($found) { $py = $found } }
Write-Output ('python: ' + $py + ' exists=' + (Test-Path $py))
if (Test-Path $py) {
  & $py -c "import edge_tts" 2>&1 | Out-Null
  if ($LASTEXITCODE -ne 0) {
    Write-Output 'edge_tts missing; pip installing...'
    & $py -m pip install edge-tts 2>&1 | ForEach-Object { Write-Output $_ }
  }
  & $py -c "import edge_tts; print('edge_tts OK')" 2>&1 | ForEach-Object { Write-Output $_ }
}

# 4) autostart + run AHK
if (Test-Path $ahkExe) {
  $cmd = '"' + $ahkExe + '" "' + $script + '"'
  $k = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Run'
  Set-ItemProperty -Path $k -Name 'F2Dictate' -Value $cmd
  Stop-Process -Name AutoHotkey64 -Force -ErrorAction SilentlyContinue
  Start-Sleep -Milliseconds 400
  Start-Process -FilePath $ahkExe -ArgumentList ('"' + $script + '"')
  Write-Output ('Autostart: ' + (Get-ItemProperty $k).'F2Dictate')
}
Write-Output 'SETUP DONE'
