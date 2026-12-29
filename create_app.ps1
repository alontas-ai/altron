param([string]$Name, [string]$Desktop = [Environment]::GetFolderPath("Desktop"))
$ErrorActionPreference = "Stop"

if (-not $Name) { $Name = Read-Host "Enter new ALTRON app name (e.g. my_app)" }
if (-not $Name) { $Name = "my_app" }
if ($Name -notmatch '^[A-Za-z0-9_][A-Za-z0-9 _-]*$') {
    Write-Host "[ERROR] Use only letters, numbers, spaces, - and _ in the name." -ForegroundColor Red
    exit 1
}

$Dir = Join-Path $Desktop $Name
$Main = Join-Path $Dir "main.altr"
if (Test-Path $Main) {
    Write-Host "[ERROR] $Main already exists; nothing was changed." -ForegroundColor Red
    exit 1
}
New-Item -ItemType Directory -Force -Path (Join-Path $Dir ".vscode") | Out-Null

@"
fn main() {
    print_str("Hello from $Name!\n");
    return 0;
}
"@ | Set-Content -Path $Main -Encoding ASCII

$Starter = Join-Path $Desktop "ALTRON_Starter"
foreach ($f in @(".vscode/tasks.json", "RUN.bat")) {
    $src = Join-Path $Starter $f
    if (Test-Path $src) { Copy-Item -Force $src (Join-Path $Dir $f) }
    else { Write-Host "[WARN] $src not found; run install_altron.bat first to get $f" -ForegroundColor Yellow }
}
Write-Host "[OK] Created $Dir" -ForegroundColor Green

$Code = (Get-Command code -ErrorAction SilentlyContinue).Source
if (-not $Code -and $env:LOCALAPPDATA) { $Code = Join-Path $env:LOCALAPPDATA "Programs\Microsoft VS Code\bin\code.cmd" }
if ($Code -and (Test-Path $Code)) { Start-Process -FilePath $Code -ArgumentList "`"$Dir`" `"$Main`"" }
