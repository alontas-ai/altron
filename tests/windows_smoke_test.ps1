$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Write-Host "=== ALTRON v1.0 Real Windows 10/11 Hardware Smoke Test ===" -ForegroundColor Cyan

# 1. Run full Python CI suite natively on Windows (includes live altr_pkg CreateProcessA build/run/test/clean!)
if (Get-Command python -ErrorAction SilentlyContinue) {
    python (Join-Path $Root "tests\run_ci_tests.py") --root $Root
    if ($LASTEXITCODE -ne 0) { throw "CI suite failed" }
    python (Join-Path $Root "tests\run_std_tests.py") --root $Root
    if ($LASTEXITCODE -ne 0) { throw "std suite failed" }
} elseif (Get-Command py -ErrorAction SilentlyContinue) {
    py -3 (Join-Path $Root "tests\run_ci_tests.py") --root $Root
    if ($LASTEXITCODE -ne 0) { throw "CI suite failed" }
    py -3 (Join-Path $Root "tests\run_std_tests.py") --root $Root
    if ($LASTEXITCODE -ne 0) { throw "std suite failed" }
} else {
    Write-Host "[WARN] Python not found; running direct native .exe smoke checks..." -ForegroundColor Yellow
    & (Join-Path $Root "altrc_v46_0.exe") --version
    if ($LASTEXITCODE -ne 0) { throw "altrc failed to start" }
    & (Join-Path $Root "altr_pkg.exe") --version
    if ($LASTEXITCODE -ne 0) { throw "altr_pkg failed to start" }
}

Write-Host "`n[WINDOWS HARDWARE SMOKE TEST COMPLETE]" -ForegroundColor Green
