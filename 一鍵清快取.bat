@echo off
chcp 65001 >nul
setlocal
title 一鍵清全部 App 快取
cd /d "%~dp0"
set "PYTHONPATH=%~dp0src"

echo ============================================
echo   一鍵清全部 App 快取
echo   只清快取，不清 App 資料，不會登出帳號
echo ============================================
echo.
echo 請確認：
echo   1. 手機已用 USB 線接上電腦並解鎖
echo   2. 「開發人員選項」裡的「USB 偵錯」已開啟
echo   3. 手機跳出授權視窗時按「允許」
echo.

where python >nul 2>nul
if %errorlevel%==0 (
    python -m cachetrim --lang zh-TW %*
) else (
    py -3 -m cachetrim --lang zh-TW %*
)

echo.
pause
endlocal
