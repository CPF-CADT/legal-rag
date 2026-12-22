@echo off
setlocal
set "SCRIPT_DIR=%~dp0"
for %%I in ("%SCRIPT_DIR%..\..") do set "REPO_ROOT=%%~fI"
cd /d "%REPO_ROOT%"

set "PYTHON_BIN="
if exist "%REPO_ROOT%\.venv\Scripts\python.exe" (
    set "PYTHON_BIN=%REPO_ROOT%\.venv\Scripts\python.exe"
) else (
    where py >nul 2>nul
    if %errorlevel%==0 (
        set "PYTHON_BIN=py -3"
    ) else (
        where python >nul 2>nul
        if %errorlevel%==0 (
            set "PYTHON_BIN=python"
        )
    )
)

if "%PYTHON_BIN%"=="" (
    echo [Error] Python 3 was not found. Please install Python 3.10+ from https://www.python.org/
    pause
    exit /b 1
)

echo Starting LegalRAG Ground Truth Studio...
%PYTHON_BIN% -m apps.ground_truth_studio.server --open %*
if errorlevel 1 (
    echo.
    echo Server exited with an error.
    pause
)
