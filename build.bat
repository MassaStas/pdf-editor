@echo off
chcp 65001 >nul
echo === PDF Editor build ===

set ICON_FLAG=
if exist icon.ico (
    set ICON_FLAG=--icon=icon.ico
    echo Icon found: icon.ico
) else (
    echo [WARNING] icon.ico not found - building WITHOUT icon
)

python -m PyInstaller --onefile ^
    --name pdf-editor ^
    %ICON_FLAG% ^
    --hidden-import fitz ^
    --hidden-import pymupdf ^
    pdf_editor.py

if errorlevel 1 (
    echo === Build FAILED ===
    pause
    exit /b 1
)

echo.
echo === Build OK: dist\pdf-editor.exe ===
pause
