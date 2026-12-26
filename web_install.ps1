# ALTRON v1.0 (v46.0 Engine) — 1-Line Windows Web Installer
# Usage: irm https://raw.githubusercontent.com/alontas-ai/altron/main/web_install.ps1 | iex
$ErrorActionPreference = "Stop"

Write-Host "=====================================================" -ForegroundColor Cyan
Write-Host "  ALTRON v1.0 (v46.0 Engine) — Online Setup" -ForegroundColor Cyan
Write-Host "=====================================================" -ForegroundColor Cyan

$ZipUrl = "https://github.com/alontas-ai/altron/releases/download/v1.0.0/ALTRON_v1_0_Win64_Linux_DevKit.zip"
$ExpectedSha256 = "0684dec3888bf240e3934d7dc2c0787c2f7f51725dcd2100efc2ce64c2151d41"
$TmpRoot = Join-Path $env:TEMP ("altron_install_" + [guid]::NewGuid().ToString("N").Substring(0, 8))
$ZipPath = Join-Path $TmpRoot "ALTRON_DevKit.zip"
$ExtDir  = Join-Path $TmpRoot "extracted"

New-Item -ItemType Directory -Force -Path $ExtDir | Out-Null

try {
    Write-Host "[1/5] Downloading ALTRON v1.0 DevKit from GitHub Releases..." -ForegroundColor Yellow
    [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
    Invoke-WebRequest -Uri $ZipUrl -OutFile $ZipPath -UseBasicParsing

    Write-Host "[2/5] Verifying SHA-256 package integrity..." -ForegroundColor Yellow
    $ActualSha256 = (Get-FileHash -Path $ZipPath -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($ActualSha256 -ne $ExpectedSha256.ToLowerInvariant()) {
        throw "SHA-256 MISMATCH! Expected $ExpectedSha256 but got $ActualSha256. Aborting install."
    }
    Write-Host "[OK] SHA-256 verified: $ActualSha256" -ForegroundColor Green

    Write-Host "[3/5] Extracting archive..." -ForegroundColor Yellow
    Unblock-File -Path $ZipPath -ErrorAction SilentlyContinue
    Expand-Archive -Path $ZipPath -DestinationPath $ExtDir -Force
    Get-ChildItem -Path $ExtDir -Recurse -File | ForEach-Object {
        Unblock-File -Path $_.FullName -ErrorAction SilentlyContinue
    }

    $KitDir = Join-Path $ExtDir "ALTRON_v1_0_DevKit"
    if (-not (Test-Path $KitDir)) { $KitDir = $ExtDir }

    Write-Host "[4/5] Running ALTRON setup (PATH, 98 std modules, VS Code .vsix, Starter workspace)..." -ForegroundColor Yellow
    $InstallScript = Get-Content -Path (Join-Path $KitDir "install_altron.ps1") -Raw
    $InstallScript = $InstallScript.Replace('$SrcDir = Split-Path -Parent $MyInvocation.MyCommand.Path', ('$SrcDir = "' + $KitDir + '"'))
    Invoke-Expression $InstallScript

    $BinDir = Join-Path $env:LOCALAPPDATA "ALTRON\bin"
    Get-ChildItem -Path $BinDir -File | ForEach-Object {
        Unblock-File -Path $_.FullName -ErrorAction SilentlyContinue
    }

    Write-Host "`n[5/5] ALTRON v1.0 installed cleanly! Open a new terminal and run: altr run main.altr" -ForegroundColor Green
} finally {
    Remove-Item -Recurse -Force $TmpRoot -ErrorAction SilentlyContinue
}
