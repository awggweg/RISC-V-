# RISC-V 模拟器 - 完整运行说明

## 🎯 快速开始（3步运行）

### 第1步：生成测试程序
```powershell
cd C:\Users\ljz\Desktop\riscv-simulator\test-project
python generate_test.py
```
✅ 输出：`bin/test.bin` (56字节，14条指令)

### 第2步：编译项目
```powershell
# 创建构建目录
mkdir build
cd build

# 配置CMake（选择你的编译器）
cmake .. -G "Visual Studio 17 2022" -A x64
# 或者
cmake .. -G "MinGW Makefiles"

# 编译
cmake --build . --config Release
```
✅ 输出：`bin/riscv_sim.exe`

### 第3步：运行模拟器
```powershell
cd ..
.\bin\riscv_sim.exe bin\test.bin
```

---

## 📋 详细步骤说明

### 步骤1：环境检查

#### 检查Python（用于生成测试文件）
```powershell
python --version
```
应该显示 Python 3.x

#### 检查CMake
```powershell
cmake --version
```
如果没有安装，下载：https://cmake.org/download/

#### 检查C++编译器
```powershell
# 检查MSVC
cl

# 或检查MinGW
gcc --version
```

---

### 步骤2：生成测试程序

我已经为你创建了 `generate_test.py` 脚本，它会生成一个包含14条RISC-V指令的测试程序。

**运行脚本：**
```powershell
cd C:\Users\ljz\Desktop\riscv-simulator\test-project
python generate_test.py
```

**输出示例：**
```
=== RISC-V 测试程序生成器 ===

✓ 成功生成测试程序: bin/test.bin
✓ 程序大小: 56 字节
✓ 包含 14 条指令

十六进制内容:
0x0000: 93 00 A0 00 13 01 40 01 B3 81 20 00 33 02 11 40
0x0010: B3 F2 20 00 33 E3 20 00 B3 C3 20 00 37 04 00 10
0x0020: 23 20 34 00 83 24 04 00 63 84 20 00 EF 00 C0 00
0x0030: 13 00 00 00 73 00 00 00
```

---

### 步骤3：编译项目

#### 方法A：使用Visual Studio

```powershell
cd C:\Users\ljz\Desktop\riscv-simulator\test-project
mkdir build
cd build
cmake .. -G "Visual Studio 17 2022" -A x64
cmake --build . --config Release
```

#### 方法B：使用MinGW

```powershell
cd C:\Users\ljz\Desktop\riscv-simulator\test-project
mkdir build
cd build
cmake .. -G "MinGW Makefiles"
mingw32-make
```

#### 方法C：使用命令行工具（推荐）

```powershell
cd C:\Users\ljz\Desktop\riscv-simulator\test-project
mkdir build
cd build
cmake ..
cmake --build . --config Release
```

**编译成功标志：**
```
...
[100%] Built target riscv_sim
```

---

### 步骤4：运行模拟器

```powershell
# 返回test-project目录
cd C:\Users\ljz\Desktop\riscv-simulator\test-project

# 运行模拟器
.\bin\riscv_sim.exe bin\test.bin
```

---

## 📊 运行模式详解

### 模式1：连续运行（全速执行）

**输入：** `1`

**特点：**
- 快速执行所有指令
- 只显示最终寄存器状态
- 适合快速验证程序

**输出示例：**
```
========== RISC-V 模拟器 ==========
已加载程序: bin/test.bin
程序大小: 56 字节
===================================

请选择运行模式:
1. 连续运行（全速执行）
2. 单步执行（逐条指令）
请输入选项 (1/2): 1

进入连续运行模式...

程序执行完毕，共执行 14 条指令

========== 最终寄存器状态 ==========
x00: 0x00000000  x01: 0x0000000A  x02: 0x00000014  x03: 0x0000001E
x04: 0x0000000A  x05: 0x00000000  x06: 0x0000001E  x07: 0x0000001E
...
```

### 模式2：单步执行（逐条指令）

**输入：** `2`

**特点：**
- 每执行一条指令暂停
- 显示PC、指令码、操作码
- 显示完整的寄存器状态
- 按Enter继续，输入'q'退出

**输出示例：**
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
x08: 0x00000000  x09: 0x00000000  x10: 0x00000000  x11: 0x00000000
...

按Enter继续，输入'q'退出: 

[PC: 0x00000004] 指令: 0x01400113 操作码: 0x13

=== 寄存器状态 ===
x00: 0x00000000  x01: 0x0000000A  x02: 0x00000000  x03: 0x00000000
...
```

---

## 🔍 测试程序说明

生成的测试程序包含以下指令：

1. **addi x1, x0, 10** - x1 = 10
2. **addi x2, x0, 20** - x2 = 20
3. **add x3, x1, x2** - x3 = 30
4. **sub x4, x2, x1** - x4 = 10
5. **and x5, x1, x2** - x5 = 0
6. **or x6, x1, x2** - x6 = 30
7. **xor x7, x1, x2** - x7 = 30
8. **lui x8, 0x1000** - x8 = 0x1000000
9. **sw x3, 0(x8)** - 存储x3到内存
10. **lw x9, 0(x8)** - 从内存加载到x9
11. **beq x1, x2, end** - 分支（不跳转）
12. **jal x10, end** - 跳转
13. **nop** - 空操作
14. **ecall** - 系统调用，终止程序

---

## ⚠️ 常见问题解决

### 问题1：cmake未找到

**解决方法：**
1. 安装CMake：https://cmake.org/download/
2. 安装时勾选"Add CMake to system PATH"
3. 重启命令行窗口
4. 验证：`cmake --version`

### 问题2：编译器未找到

**解决方法：**
```powershell
# 安装Visual Studio
# 或安装MinGW

# 使用MinGW:
cmake .. -G "MinGW Makefiles"

# 使用MSVC:
cmake .. -G "Visual Studio 17 2022" -A x64
```

### 问题3：Python未找到

**解决方法：**
```powershell
# 安装Python 3.x
# 或使用py命令:
py generate_test.py
```

### 问题4：编译错误

**解决方法：**
```powershell
# 清理并重新编译
cd build
cmake ..
cmake --build . --config Release --clean-first
```

### 问题5：找不到可执行文件

**解决方法：**
```powershell
# 检查文件是否存在
ls bin\

# 确保路径正确
cd C:\Users\ljz\Desktop\riscv-simulator\test-project
```

---

## 🎓 学习建议

### 1. 理解每条指令
在单步模式下，观察每条指令如何改变寄存器值

### 2. 跟踪寄存器变化
- x1和x2的初始值
- x3的计算结果（x1+x2）
- x9的加载值（应该等于x3）

### 3. 观察PC变化
- 普通指令：PC += 4
- 分支指令：可能改变PC
- 跳转指令：跳转到目标地址

### 4. 修改测试程序
编辑 `generate_test.py` 添加新指令

---

## 📝 下一步

1. ✅ 成功运行测试程序
2. 📖 阅读源码理解实现
3. 🛠️ 修改代码添加新功能
4. 🎯 编写自己的RISC-V程序
5. 🚀 扩展模拟器功能

---

## 📚 相关文档

- `README.md` - 项目说明
- `QUICKSTART.md` - 快速开始
- `PROJECT_SUMMARY.md` - 项目总结
- `RUN_GUIDE.md` - 运行指南

---

祝您使用愉快！如有问题，请查看相关文档。

