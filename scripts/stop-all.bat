@echo off
chcp 65001 > nul
echo ========================================
echo   停止所有服务
echo ========================================
echo.

echo [1/2] 停止后端服务...
wsl -d Ubuntu -e "cd ~/projects/zhenhuan-chat-system/backend && ./stop.sh"

echo.
echo [2/2] 停止Electron...
taskkill /f /im electron.exe 2>nul

echo.
echo ========================================
echo   所有服务已停止!
echo ========================================
echo.
pause
