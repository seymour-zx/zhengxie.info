@echo off
chcp 65001 >nul
cd /d "%~dp0"
set "SCRIPT=%~dp0assets\images\img2webp.py"
if not exist "%SCRIPT%" set "SCRIPT=%~dp0img2webp.py"
if not exist "%SCRIPT%" (
  echo [ERROR] img2webp.py not found.
  pause
  exit /b 1
)
echo Converting images to WebP...
echo.
uv run --with Pillow python "%SCRIPT%" %*
echo.
echo Done. Original files are kept.
pause
