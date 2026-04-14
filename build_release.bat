@echo off
setlocal
cd /d %~dp0

echo [1/5] Creating isolated build environment...
if not exist .build_venv (
    python -m venv .build_venv
    if errorlevel 1 exit /b 1
)

call .build_venv\Scripts\activate.bat
if errorlevel 1 exit /b 1

echo [2/5] Upgrading pip...
python -m pip install --upgrade pip
if errorlevel 1 exit /b 1

echo [3/5] Installing project dependencies...
python -m pip install -r requirements.txt pyinstaller
if errorlevel 1 exit /b 1

echo [4/5] Building ScreenAIAssistant.exe...
python -m PyInstaller --noconfirm --clean ScreenAIAssistant.spec
if errorlevel 1 exit /b 1

echo [5/5] Build completed.
echo Output: %~dp0dist\ScreenAIAssistant\ScreenAIAssistant.exe
endlocal
