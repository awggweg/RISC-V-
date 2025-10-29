@echo off
chcp 65001 >nul
echo ================================================
echo   RISC-V 模拟器 - 一键启动
echo ================================================
echo.

cd /d "%~dp0"

echo [1/4] 检查Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo   错误: 未找到Python
    pause
    exit /b 1
)
echo    ✓ Python已安装

echo [2/4] 检查测试文件...
if not exist "bin\test.bin" (
    echo    生成测试文件...
    python generate_test.py
) else (
    echo    ✓ 测试文件已存在
)

echo [3/4] 选择运行模式...
echo.
echo    请选择运行模式:
echo    1. 命令行模式 (后端)
echo    2. Web界面模式 (前端)
echo    3. 退出
echo.
set /p choice="请输入选项 (1/2/3): "

if "%choice%"=="1" goto cmd_mode
if "%choice%"=="2" goto web_mode
if "%choice%"=="3" goto end

:cmd_mode
echo.
echo 启动命令行模式...
echo.
if not exist "bin\riscv_sim.exe" (
    echo 错误: 未找到riscv_sim.exe
    echo 请先编译项目:
    echo   cd build
    echo   cmake ..
    echo   cmake --build . --config Release
    pause
    exit /b 1
)
.\bin\riscv_sim.exe bin\test.bin
goto end

:web_mode
echo.
echo 启动Web界面...
echo.
cd web
start http://localhost:8080
python server.py
goto end

:end
echo.
echo 程序已退出
pause

