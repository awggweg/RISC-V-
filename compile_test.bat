@echo off
echo === 编译RISC-V汇编文件 ===

REM 检查是否有RISC-V工具链
where riscv64-unknown-elf-as >nul 2>&1
if %errorlevel% neq 0 (
    echo 错误: 未找到RISC-V工具链
    echo 请安装RISC-V GNU工具链
    pause
    exit /b 1
)

REM 编译汇编文件
echo 1. 编译汇编文件...
riscv64-unknown-elf-as -march=rv32i -mabi=ilp32 -o test.o bin/test.s
if %errorlevel% neq 0 (
    echo 编译失败
    pause
    exit /b 1
)

REM 链接生成ELF文件
echo 2. 链接生成ELF文件...
riscv64-unknown-elf-ld -m elf32lriscv -Ttext=0x0 -o test.elf test.o
if %errorlevel% neq 0 (
    echo 链接失败
    pause
    exit /b 1
)

REM 提取二进制文件
echo 3. 提取二进制文件...
riscv64-unknown-elf-objcopy -O binary test.elf test.bin
if %errorlevel% neq 0 (
    echo 提取失败
    pause
    exit /b 1
)

REM 显示结果
echo 4. 编译完成！
for %%A in (test.bin) do echo 文件大小: %%~zA 字节
for /f %%A in ('powershell -command "Get-Content test.bin -Raw | Measure-Object -Character | Select-Object -ExpandProperty Characters"') do set /a instructions=%%A/4
echo 指令数量: %instructions% 条

REM 反汇编验证
echo 5. 反汇编验证:
riscv64-unknown-elf-objdump -d test.elf

REM 复制到web目录
echo 6. 将test.bin复制到web目录...
copy test.bin web\test.bin

echo ✅ 编译完成！现在可以使用完整的test.bin文件了
pause
