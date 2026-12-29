$ErrorActionPreference = "Stop"

Write-Host "=====================================================" -ForegroundColor Cyan
Write-Host "  ALTRON v1.0 (v46.0 Engine) 1-Click Windows Setup" -ForegroundColor Cyan
Write-Host "=====================================================" -ForegroundColor Cyan

$SrcDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$InstallRoot = Join-Path $env:LOCALAPPDATA "ALTRON"
$BinDir = Join-Path $InstallRoot "bin"
$StdDir = Join-Path $InstallRoot "std"

New-Item -ItemType Directory -Force -Path $BinDir | Out-Null
New-Item -ItemType Directory -Force -Path $StdDir | Out-Null

# 1. Install binaries + altr.bat + all std modules
Copy-Item -Force (Join-Path $SrcDir "altrc_v46_0.exe") (Join-Path $BinDir "altrc_v46_0.exe")
Copy-Item -Force (Join-Path $SrcDir "altrc_v46_0.exe") (Join-Path $BinDir "altrc.exe")
Copy-Item -Force (Join-Path $SrcDir "altr_pkg.exe") (Join-Path $BinDir "altr_pkg.exe")
Copy-Item -Force (Join-Path $SrcDir "altr.bat") (Join-Path $BinDir "altr.bat")
Copy-Item -Force (Join-Path $SrcDir "std\*.altr") $StdDir
$StdCount = (Get-ChildItem -Path $StdDir -Filter "*.altr").Count

Write-Host "[OK] Installed altr, altrc.exe, altr_pkg.exe -> $BinDir" -ForegroundColor Green
Write-Host "[OK] Installed $StdCount std_*.altr modules -> $StdDir" -ForegroundColor Green

# 2. Add to User PATH + ALTRON_STD
# Read the raw value: GetEnvironmentVariable() would expand entries like %USERPROFILE%\bin for good
$EnvKey = [Microsoft.Win32.Registry]::CurrentUser.OpenSubKey("Environment", $true)
$CurPath = [string]$EnvKey.GetValue("Path", "", [Microsoft.Win32.RegistryValueOptions]::DoNotExpandEnvironmentNames)
$Parts = @($CurPath -split ";" | Where-Object { $_ -ne "" })
if ($Parts -notcontains $BinDir) {
    $NewPath = ($Parts + $BinDir) -join ";"
    $EnvKey.SetValue("Path", $NewPath, [Microsoft.Win32.RegistryValueKind]::ExpandString)
    Write-Host "[OK] Added ALTRON to User PATH" -ForegroundColor Green
} else {
    Write-Host "[OK] ALTRON is already in User PATH" -ForegroundColor Yellow
}
$EnvKey.Close()
$env:Path = "$BinDir;$env:Path"
# This call also tells running programs (Explorer) that the environment changed
[Environment]::SetEnvironmentVariable("ALTRON_STD", $StdDir, "User")
$env:ALTRON_STD = $StdDir
Write-Host "[OK] Set ALTRON_STD=$StdDir" -ForegroundColor Green

# 3. Install VS Code .vsix extension
$CodeExe = $null
$CmdObj = Get-Command code -ErrorAction SilentlyContinue
if ($CmdObj) { $CodeExe = $CmdObj.Source }
if (-not $CodeExe) {
    $Cand1 = Join-Path $env:LOCALAPPDATA "Programs\Microsoft VS Code\bin\code.cmd"
    $Cand2 = "C:\Program Files\Microsoft VS Code\bin\code.cmd"
    if (Test-Path $Cand1) { $CodeExe = $Cand1 }
    elseif (Test-Path $Cand2) { $CodeExe = $Cand2 }
}

$VsixPath = Join-Path $SrcDir "vscode-altron\altron-lang-1.0.0.vsix"
if ($CodeExe -and (Test-Path $VsixPath)) {
    & $CodeExe --install-extension $VsixPath --force | Out-Null
    if ($LASTEXITCODE -eq 0) {
        Write-Host "[OK] Registered VS Code ALTRON extension (.vsix)" -ForegroundColor Green
    } else {
        Write-Host "[WARN] VS Code extension was not installed (code exited with $LASTEXITCODE)" -ForegroundColor Yellow
    }
} else {
    Write-Host "[SKIP] VS Code not found; extension not installed" -ForegroundColor Yellow
}

# 4. Create/Update Desktop\ALTRON_Starter (ALWAYS refresh tasks.json + RUN.bat!)
$DesktopDir = [Environment]::GetFolderPath("Desktop")
if (-not $DesktopDir) { $DesktopDir = Join-Path $env:USERPROFILE "Desktop" }
$StarterDir = Join-Path $DesktopDir "ALTRON_Starter"
$VsCodeCfg = Join-Path $StarterDir ".vscode"
New-Item -ItemType Directory -Force -Path $VsCodeCfg | Out-Null

$MainAltr = Join-Path $StarterDir "main.altr"
if (-not (Test-Path $MainAltr)) {
@'
// ALTRON v1.0 Starter App
// Run in terminal:  altr run main.altr
// Or press Ctrl+Shift+B in VS Code, or double-click RUN.bat!

resilient fn safe_div(a, b) {
    return a / b;
}

fn main() {
    print_str("Hello from ALTRON v1.0!\n");
    print_str("100 / 4 = "); print_int(safe_div(100, 4)); print_str("\n");
    print_str("100 / 0 (resilient) = "); print_int(safe_div(100, 0)); print_str("\n");
    return 0;
}
'@ | Set-Content -Path $MainAltr -Encoding ASCII
}

@'
{
  "version": "2.0.0",
  "tasks": [
    {
      "label": "ALTRON Build & Run",
      "type": "shell",
      "options": {
        "cwd": "${fileDirname}",
        "shell": { "executable": "powershell.exe", "args": ["-NoProfile", "-Command"] }
      },
      "command": "& \"$env:LOCALAPPDATA\\ALTRON\\bin\\altrc.exe\" \"${fileBasename}\" -I \"$env:LOCALAPPDATA\\ALTRON\\std\" -o \"${fileBasenameNoExtension}.exe\"; if ($LASTEXITCODE -eq 0) { & \".\\${fileBasenameNoExtension}.exe\" }",
      "group": { "kind": "build", "isDefault": true },
      "presentation": { "reveal": "always", "clear": true }
    }
  ]
}
'@ | Set-Content -Path (Join-Path $VsCodeCfg "tasks.json") -Encoding ASCII

@'
@echo off
cd /d "%~dp0"
"%LOCALAPPDATA%\ALTRON\bin\altrc.exe" main.altr -I "%LOCALAPPDATA%\ALTRON\std" -o main.exe
if %ERRORLEVEL% NEQ 0 (
    echo [BUILD FAILED]
    pause
    exit /b %ERRORLEVEL%
)
echo.
echo --- Running main.exe ---
main.exe
echo.
pause
'@ | Set-Content -Path (Join-Path $StarterDir "RUN.bat") -Encoding ASCII

Write-Host "[OK] Updated ready-to-code workspace -> $StarterDir" -ForegroundColor Green

# 5. Smoke test
Write-Host "`n--- Verification ---" -ForegroundColor Cyan
& (Join-Path $BinDir "altrc.exe") --version
if ($LASTEXITCODE -ne 0) { throw "altrc.exe did not run (blocked by antivirus or Smart App Control?)" }
& (Join-Path $BinDir "altr_pkg.exe") --version
if ($LASTEXITCODE -ne 0) { throw "altr_pkg.exe did not run (blocked by antivirus or Smart App Control?)" }

# 6. Auto-open VS Code directly on ALTRON_Starter\main.altr
if ($CodeExe) {
    Write-Host "`n[OK] Opening VS Code on $StarterDir\main.altr ..." -ForegroundColor Cyan
    Write-Host "     Run 'altr run main.altr' in terminal, press Ctrl+Shift+B, or double-click RUN.bat!" -ForegroundColor Green
    Start-Process -FilePath $CodeExe -ArgumentList "`"$StarterDir`" `"$MainAltr`""
}
