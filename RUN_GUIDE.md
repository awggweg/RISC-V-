# RISC-V 模拟器 - 详细运行指南

## 目录
1. [环境准备](#环境准备)
2. [编译项目](#编译项目)
3. [准备测试程序](#准备测试程序)
4. [运行模拟器](#运行模拟器)
5. [示例输出](#示例输出)
6. [常见问题](#常见问题)

---

## 环境准备

### Windows 系统

#### 1. 安装 CMake
- 下载地址：https://cmake.org/download/
- 选择 Windows x64 Installer
- 安装时勾选"Add CMake to system PATH"
- 验证安装：在命令行运行 `cmake --version`

#### 2. 安装 C++ 编译器

**选项A：Visual Studio（推荐）**
- 下载 Visual Studio Community：https://visualstudio.microsoft.com/
- 安装时选择"C++桌面开发"工作负载
- 包含MSBuild编译器和调试器

**选项B：MinGW**
- 下载地址：https://www.mingw-w64.org/
- 或者使用MSYS2：https://www.msys2.org/

#### 3. 安装 RISC-V 工具链（可选）
如果需要编译汇编文件：
- 下载预编译版本：https://github.com/riscv/riscv-gnu-toolchain/releases
- 或使用WSL安装Linux工具链

---

## 编译项目

### Windows (PowerShell)

```powershell
# 1. 进入项目目录
cd C:\Users\ljz\Desktop\riscv-simulator\test-project

# 2. 创建构建目录
mkdir build
cd build

# 3. 配置CMake（根据你的编译器选择）
# 如果使用Visual Studio:
cmake .. -G "Visual Studio 17 2022" -A x64

# 或者使用MinGW:
cmake .. -G "MinGW Makefiles"

# 4. 编译项目
# Visual Studio:
cmake --build . --config Release

# MinGW:
mingw32-make

# 或者使用cmake统一命令:
cmake --build . --config Release
```

### Windows (命令提示符)

```cmd
cd C:\Users\ljz\Desktop\riscv-simulator\test-project
mkdir build
cd build
cmake ..
cmake --build . --config Release
```

### Linux/Mac

```bash
cd test-project
mkdir build
cd build
cmake ..
make
```

---

## 准备测试程序

### 方法1：使用提供的测试文件

编译汇编文件需要RISC-V工具链：

```bash
# 编译test.s
riscv64-unknown-elf-as -march=rv32i -mabi=ilp32 -o test.o ../bin/test.s
riscv64-unknown-elf-ld -m elf32lriscv -Ttext=0x0 -o test.elf test.o
riscv64-unknown-elf-objcopy -O binary test.elf test.bin
```

### 方法2：手动创建简单的二进制文件

如果暂时没有RISC-V工具链，可以创建一个简单的测试二进制文件：

```bash
# 创建一个简单的ADD指令（示例）
# addi x1, x0, 10  # 指令码: 0x00A00093
# 对应的32位值（小端序）: 93 00 A0 00
```

或者我可以帮你创建一个简单的Python脚本来生成测试二进制文件。

---

## 运行模拟器

### Windows

```powershell
# 编译成功后，可执行文件在 bin 目录
cd C:\Users\ljz\Desktop\riscv-simulator\test-project
.\bin\riscv_sim.exe <程序文件>

# 例如：
.\bin\riscv_sim.exe test.bin
```

### Linux/Mac

```bash
cd test-project
./bin/riscv_sim test.bin
```

### 运行模式选择

程序启动后会提示选择运行模式：

```
请选择运行模式:
1. 连续运行（全速执行）
2. 单步执行（逐条指令）
请输入选项 (1/2):
```

- **模式1（连续运行）**：快速执行所有指令，最后显示最终状态
- **模式2（单步执行）**：每执行一条指令暂停，显示寄存器状态，按Enter继续

---

## 示例输出

### 连续运行模式

```
========== RISC-V 模拟器 ==========
已加载程序: test.bin
程序大小: 256 字节
===================================

请选择运行模式:
1. 连续运行（全速执行）
2. 单步执行（逐条指令）
请输入选项 (1/2): 1

进入连续运行模式...

程序执行完毕，共执行 25 条指令

========== 最终寄存器状态 ==========
x00: 0x00000000  x01: 0x0000000A  x02: 0x00000014  x03: 0x0000001E
x04: 0x0000000A  x05: 0x00000000  x06: 0x0000001E  x07: 0x0000001E
...
```

### 单步执行模式

```
请选择运行模式:
1. 连续运行（全速执行）
2. 单步执行（逐条指令）
请输入选项 (1/2): 2

进入单步执行模式，按Enter继续，输入'q'退出

[PC: 0x00000000] 指令: 0x00A00093 操作码: 0x93

=== 寄存器状态 ===
x00: 0x00000000  x01: 0x00000000  x02: 0x00000000  x03: 0x00000000
x04: 0x00000000  x05: 0x00000000  x06: 0x00000000  x07: 0x00000000
...

按Enter继续，输入'q'退出: 

[PC: 0x00000004] 指令: 0x01400113 操作码: 0x13

=== 寄存器状态 ===
x00: 0x00000000  x01: 0x0000000A  x02: 0x00000000  x03: 0x00000000
...
```

---

## 常见问题

### Q1: cmake 命令未找到
**解决方法：**
1. 确认CMake已安装
2. 重启命令行窗口
3. 检查PATH环境变量：`echo $env:PATH` (PowerShell) 或 `echo %PATH%` (CMD)

### Q2: 编译器未找到
**解决方法：**
```powershell
# 检查是否有MSVC
where cl

# 如果没有，使用MinGW或安装Visual Studio
```

### Q3: 无法编译汇编文件
**解决方法：**
- 使用WSL（Windows Subsystem for Linux）
- 或在Linux虚拟机中编译
- 或使用预编译的二进制文件

### Q4: 运行时提示找不到文件
**解决方法：**
```powershell
# 检查文件是否存在
ls bin\

# 确保在正确目录
cd C:\Users\ljz\Desktop\riscv-simulator\test-project
```

### Q5: 权限错误
**解决方法：**
```powershell
# 以管理员身份运行PowerShell
# 或者使用以下命令解除阻止
Unblock-File .\bin\riscv_sim.exe
```

---

## 快速测试脚本

我为你创建一个快速测试脚本：

```powershell
# 快速测试脚本 test-run.ps1
# 用法: .\test-run.ps1

Write-Host "=== RISC-V 模拟器测试 ===" -ForegroundColor Green

# 编译项目
Write-Host "`n[1/4] 编译项目..." -ForegroundColor Yellow
mkdir -Force build | Out-Null
cd build
cmake .. 2>&1 | Out-Null
cmake --build . --config Release 2>&1 | Out-Null

if ($LASTEXITCODE -ne 0) {
    Write-Host "编译失败！" -ForegroundColor Red
    exit 1
}

Write-Host "编译成功！" -ForegroundColor Green

# 返回上级目录
cd ..

# 检查是否有测试文件
Write-Host "`n[2/4] 检查测试文件..." -ForegroundColor Yellow
if (-not (Test-Path "bin\test.bin")) {
    Write-Host "未找到 test.bin，需要先编译汇编文件" -ForegroundColor Yellow
    Write-Host "或者创建一个简单的测试二进制文件" -ForegroundColor Yellow
    exit 1
}

# 运行模拟器
Write-Host "`n[3/4] 运行模拟器..." -ForegroundColor Yellow
Write-Host "`n===============================================" -ForegroundColor Cyan
.\bin\riscv_sim.exe bin\test.bin
Write-Host "===============================================" -ForegroundColor Cyan

Write-Host "`n[4/4] 测试完成！" -ForegroundColor Green
```

保存为 `test-run.ps1` 并运行：
```powershell
.\test-run.ps1
```

---

## 下一步

1. ✅ 成功编译项目
2. ✅ 创建或编译测试程序
3. ✅ 运行模拟器
4. 🎯 尝试修改测试程序
5. 🎯 理解每条指令的执行过程
6. 🎯 阅读源码了解实现细节

---

## 获取帮助

如有问题，请查看：
- `README.md` - 项目说明
- `QUICKSTART.md` - 快速开始
- `PROJECT_SUMMARY.md` - 项目总结

祝你使用愉快！

