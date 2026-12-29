$ErrorActionPreference = "Stop"
$InstallRoot = Join-Path $env:LOCALAPPDATA "ALTRON"
$BinDir = Join-Path $InstallRoot "bin"

$EnvKey = [Microsoft.Win32.Registry]::CurrentUser.OpenSubKey("Environment", $true)
$CurPath = [string]$EnvKey.GetValue("Path", "", [Microsoft.Win32.RegistryValueOptions]::DoNotExpandEnvironmentNames)
if ($CurPath) {
    $Filtered = ($CurPath -split ";" | Where-Object { $_ -ne "" -and $_ -ne $BinDir }) -join ";"
    $EnvKey.SetValue("Path", $Filtered, [Microsoft.Win32.RegistryValueKind]::ExpandString)
}
$EnvKey.Close()
[Environment]::SetEnvironmentVariable("ALTRON_STD", $null, "User")

if (Test-Path $InstallRoot) { Remove-Item -Recurse -Force $InstallRoot }
$VsCodeDst = Join-Path $env:USERPROFILE ".vscode\extensions\alontas-ai.altron-lang-1.0.0"
if (Test-Path $VsCodeDst) { Remove-Item -Recurse -Force $VsCodeDst }

Write-Host "[OK] Uninstalled ALTRON from $InstallRoot, User PATH, and VS Code extensions." -ForegroundColor Green
