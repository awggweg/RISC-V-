@echo off
echo 启动RISC-V模拟器Web服务器...
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo 错误: 未找到Python，请先安装Python
    pause
    exit /b 1
)

REM 检查必要文件
if not exist "server.py" (
    echo 错误: 未找到server.py文件
    pause
    exit /b 1
)

if not exist "assembler.py" (
    echo 错误: 未找到assembler.py文件
    pause
    exit /b 1
)

if not exist "index.html" (
    echo 错误: 未找到index.html文件
    pause
    exit /b 1
)

echo 所有文件检查完成
echo.

REM 启动服务器
echo 启动Web服务器...
echo 访问地址: http://localhost:8080
echo 按Ctrl+C停止服务器
echo.
python server.py
