# 快速开始指南

## 第一步：编译项目

```bash
cd test-project
mkdir build
cd build
cmake ..
make
```

编译成功后，可执行文件位于 `bin/riscv_sim`

## 第二步：准备测试程序

### 方法1：使用提供的测试文件

```bash
# 编译test.s
riscv64-unknown-elf-as -march=rv32i -mabi=ilp32 -o test.o ../bin/test.s
riscv64-unknown-elf-ld -m elf32lriscv -Ttext=0x0 -o test.elf test.o
riscv64-unknown-elf-objcopy -O binary test.elf test.bin
```

### 方法2：编写自己的程序

1. 创建汇编文件 `myprogram.s`
2. 使用RISC-V工具链编译成二进制文件

## 第三步：运行模拟器

```bash
# 运行程序
./bin/riscv_sim test.bin

# 选择运行模式
# 1 - 连续运行（快速执行）
# 2 - 单步执行（逐条指令）
```

## 示例输出

```
========== RISC-V 模拟器 ==========
已加载程序: test.bin
程序大小: 256 字节
===================================

请选择运行模式:
1. 连续运行（全速执行）
2. 单步执行（逐条指令）
请输入选项 (1/2): 2

进入单步执行模式，按Enter继续，输入'q'退出

[PC: 0x00000000] 指令: 0x00000000 操作码: 0x00

=== 寄存器状态 ===
x00: 0x00000000  x01: 0x00000000  x02: 0x00000000  x03: 0x00000000
...

按Enter继续，输入'q'退出:
```

## 常用操作

### 单步执行
- 按 `Enter` 键执行下一条指令
- 输入 `q` 退出单步模式

### 查看寄存器
每次执行指令后自动显示所有寄存器状态

### 调试技巧
1. 使用单步模式观察每条指令的执行
2. 关注PC值的变化
3. 检查寄存器的变化
4. 注意分支和跳转指令的影响

## 支持的指令

查看 `README.md` 了解完整的指令列表。

## 常见问题

### Q: 编译错误 "找不到RISC-V工具链"
A: 确保已安装RISC-V交叉编译工具链：
```bash
# Ubuntu/Debian
sudo apt-get install gcc-riscv64-linux-gnu binutils-riscv64-linux-gnu

# 或使用官方工具链
git clone https://github.com/riscv/riscv-gnu-toolchain
```

### Q: 如何创建自己的测试程序？
A: 
1. 编写RISC-V汇编代码（.s文件）
2. 使用工具链编译成二进制文件
3. 使用模拟器运行

### Q: 程序执行后如何查看结果？
A: 模拟器会在每次执行后显示寄存器状态，查看相关寄存器的值即可。

## 下一步

- 阅读 `PROJECT_SUMMARY.md` 了解项目架构
- 查看 `src/cpu.cpp` 了解指令实现
- 尝试编写自己的RISC-V程序
- 扩展模拟器功能

