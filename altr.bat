@echo off
setlocal
if /I "%~1"=="run" goto :do_run
if /I "%~1"=="build" goto :do_build
if /I "%~1"=="audit" goto :do_audit
if "%~1"=="" (
    "%LOCALAPPDATA%\ALTRON\bin\altrc.exe" --help
    exit /b 1
)
"%LOCALAPPDATA%\ALTRON\bin\altrc.exe" %*
exit /b %ERRORLEVEL%

:do_run
if "%~2"=="" (
    echo Usage: altr run ^<file.altr^> [args...]
    exit /b 1
)
if not exist "%~2" (
    echo [ERROR] File not found: %~2
    exit /b 1
)
set "SRC_DIR=%~dp2"
set "SRC_FILE=%~nx2"
set "SRC_STEM=%~n2"
shift
shift
pushd "%SRC_DIR%"
"%LOCALAPPDATA%\ALTRON\bin\altrc.exe" "%SRC_FILE%" -I "%LOCALAPPDATA%\ALTRON\std" -o "%SRC_STEM%.exe"
if errorlevel 1 (
    popd
    exit /b 1
)
".\%SRC_STEM%.exe" %1 %2 %3 %4 %5 %6 %7 %8 %9
set "RC=%ERRORLEVEL%"
popd
exit /b %RC%

:do_build
if "%~2"=="" (
    echo Usage: altr build ^<file.altr^> [flags...]
    exit /b 1
)
if not exist "%~2" (
    echo [ERROR] File not found: %~2
    exit /b 1
)
set "SRC_DIR=%~dp2"
set "SRC_FILE=%~nx2"
set "SRC_STEM=%~n2"
shift
shift
pushd "%SRC_DIR%"
"%LOCALAPPDATA%\ALTRON\bin\altrc.exe" "%SRC_FILE%" -I "%LOCALAPPDATA%\ALTRON\std" -o "%SRC_STEM%.exe" %1 %2 %3 %4 %5 %6
set "RC=%ERRORLEVEL%"
popd
exit /b %RC%

:do_audit
if "%~2"=="" (
    echo Usage: altr audit ^<file.exe^>
    exit /b 1
)
"%LOCALAPPDATA%\ALTRON\bin\altrc.exe" --audit "%~2"
exit /b %ERRORLEVEL%
