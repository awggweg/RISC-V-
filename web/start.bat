@echo off
chcp 65001 >nul
echo ================================================
echo   RISC-V 模拟器 Web界面启动器
echo ================================================
echo.

cd /d "%~dp0"

echo 正在启动Web服务器...
python server.py

pause
