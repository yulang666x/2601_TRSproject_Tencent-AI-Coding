@echo off
chcp 65001 > nul
echo ========================================
echo   甄嬛传角色对话系统 - 一键启动
echo ========================================
echo.

echo [1/3] 启动后端服务...
wsl -d Ubuntu -e "cd ~/projects/zhenhuan-chat-system/backend && ./start.sh models/qwen2.5-7b-instruct-q4_0.gguf"

timeout /t 10 /nobreak > nul

echo.
echo [2/3] 等待服务就绪...
timeout /t 5 /nobreak > nul

echo.
echo [3/3] 启动Electron应用...
cd ..\zhenhuan-desktop
start cmd /k npm run electron:dev

echo.
echo ========================================
echo   所有服务已启动!
echo ========================================
echo.
echo 提示: 关闭Electron窗口即可停止应用
echo 要停止后端服务,请在WSL中执行:
echo   cd ~/projects/zhenhuan-chat-system/backend && ./stop.sh
echo.
pause
