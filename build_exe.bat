@echo off
setlocal

where pyinstaller >nul 2>nul
if errorlevel 1 (
    echo Installing pyinstaller...
    python -m pip install pyinstaller
)

if exist build rmdir /s /q build
if exist dist  rmdir /s /q dist

pyinstaller --noconfirm roomcrawler.spec
if errorlevel 1 (
    echo BUILD FAILED
    exit /b 1
)

echo.
echo === Build OK ===
echo dist\RoomCrawler.exe
endlocal
