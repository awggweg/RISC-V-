# RISC-V 模拟器

一个使用C++实现的RISC-V 32位指令集模拟器。

## 项目特点

- 纯C++实现，无外部依赖
- 支持RISC-V RV32I基础指令集
- 单步执行和连续运行两种模式
- 实时寄存器状态显示
- 内存系统模拟

## 支持的指令类型

### R-type（寄存器操作）
- ADD, SUB, AND, OR, XOR
- SLL, SRL, SRA（逻辑/算术右移）
- SLT, SLTU（有符号/无符号比较）

### I-type（立即数操作）
- ADDI, ANDI, ORI, XORI
- SLLI, SRLI, SRAI
- SLTI, SLTIU
- LW（加载字）

### S-type（存储指令）
- SW（存储字）

### B-type（分支指令）
- BEQ, BNE, BLT, BGE, BLTU, BGEU

### J-type（跳转指令）
- JAL（跳转并链接）

### 其他
- JALR（寄存器跳转）
- LUI, AUIPC（立即数加载）
- ECALL（系统调用）

## 构建

### 使用CMake

```bash
mkdir build
cd build
cmake ..
make
```

### 编译输出

可执行文件位于 `bin/riscv_sim`

## 使用方法

### 准备测试程序

1. 编写汇编代码（test.s）
2. 编译成二进制文件：

```bash
riscv64-unknown-elf-as -march=rv32i -mabi=ilp32 -o test.o test.s
riscv64-unknown-elf-ld -m elf32lriscv -Ttext=0x0 -o test.elf test.o
riscv64-unknown-elf-objcopy -O binary test.elf test.bin
```

### 运行模拟器

```bash
./bin/riscv_sim test.bin
```

### 运行模式

1. **连续运行**：快速执行所有指令
2. **单步执行**：逐条指令执行，查看每一步的状态

## 项目结构

```
test-project/
├── include/           # 头文件
│   ├── memory.h       # 内存系统
│   ├── bus.h          # 总线接口
│   ├── register_file.h # 寄存器文件
│   └── cpu.h          # CPU核心
├── src/               # 源文件
│   ├── memory.cpp
│   ├── bus.cpp
│   ├── register_file.cpp
│   ├── cpu.cpp
│   └── main.cpp       # 主程序入口
├── bin/               # 输出目录
│   └── test.s         # 测试汇编文件
└── CMakeLists.txt     # CMake配置文件
```

## 核心组件

### Memory
64KB内存系统，支持字节和字的读写操作。

### Bus
CPU和内存之间的总线接口。

### RegisterFile
32个通用寄存器（x0-x31），其中x0始终为0。

### CPU
RISC-V指令执行引擎，实现完整的RV32I指令集。

## 示例程序

见 `bin/test.s`，包含各种指令类型的测试用例。

## 许可证

MIT License

## 作者

基于原始riscv-simulator项目创建

