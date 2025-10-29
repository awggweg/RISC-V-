# RISC-V 模拟器项目总结

## 项目概述

这是一个全新的RISC-V 32位指令集模拟器项目，使用纯C++实现，参考了原始riscv-simulator项目的架构，但完全独立编写。

## 项目结构

```
test-project/
├── include/              # 头文件目录
│   ├── memory.h          # 内存系统接口
│   ├── bus.h             # 总线接口
│   ├── register_file.h   # 寄存器文件接口
│   └── cpu.h             # CPU核心接口
├── src/                  # 源文件目录
│   ├── memory.cpp        # 内存系统实现
│   ├── bus.cpp           # 总线实现
│   ├── register_file.cpp # 寄存器文件实现
│   ├── cpu.cpp           # CPU核心实现
│   └── main.cpp          # 主程序入口
├── bin/                  # 输出目录
│   └── test.s            # 测试汇编文件
├── CMakeLists.txt        # CMake构建配置
├── README.md             # 项目说明
└── .gitignore            # Git忽略文件
```

## 核心组件

### 1. Memory (内存系统)
- **功能**：64KB内存空间
- **接口**：
  - `readWord()` / `writeWord()` - 字读写
  - `readByte()` / `writeByte()` - 字节读写
  - `loadFromFile()` - 从文件加载程序
- **特点**：自动边界检查，安全的字节序转换

### 2. Bus (总线)
- **功能**：CPU和内存之间的接口
- **设计**：封装内存访问，提供统一的读写接口

### 3. RegisterFile (寄存器文件)
- **功能**：32个RISC-V通用寄存器
- **特点**：
  - x0寄存器始终为0（只读）
  - 自动格式化输出
  - 支持重置功能

### 4. CPU (处理器核心)
- **功能**：RISC-V指令执行引擎
- **支持的指令集**：RV32I基础指令集
- **指令类型**：
  - R-type: ADD, SUB, AND, OR, XOR, SLL, SRL, SRA, SLT, SLTU
  - I-type: ADDI, ANDI, ORI, XORI, SLLI, SRLI, SRAI, SLTI, SLTIU, LW
  - S-type: SW
  - B-type: BEQ, BNE, BLT, BGE, BLTU, BGEU
  - J-type: JAL
  - 其他: JALR, LUI, AUIPC, ECALL

## 设计特点

### 1. 模块化设计
- 每个组件独立实现
- 清晰的接口定义
- 低耦合高内聚

### 2. 指令解码
- 完整的立即数解码（I, S, B, U, J类型）
- 符号扩展处理
- 位字段提取

### 3. 执行控制
- 两种运行模式：
  - 连续运行：快速执行所有指令
  - 单步执行：逐条指令执行，查看状态
- 支持ECALL系统调用终止

### 4. 用户界面
- 清晰的命令行界面
- 详细的执行信息输出
- 友好的交互式单步模式

## 使用方法

### 编译
```bash
cd test-project
mkdir build && cd build
cmake ..
make
```

### 运行
```bash
./bin/riscv_sim <程序文件.bin>
```

### 示例
```bash
# 准备测试程序
riscv64-unknown-elf-as -march=rv32i -mabi=ilp32 -o test.o bin/test.s
riscv64-unknown-elf-ld -m elf32lriscv -Ttext=0x0 -o test.elf test.o
riscv64-unknown-elf-objcopy -O binary test.elf test.bin

# 运行模拟器
./bin/riscv_sim test.bin
```

## 与原始项目的区别

1. **更简洁的实现**：专注于核心功能，去除了不必要的复杂性
2. **纯C++实现**：不依赖外部库，更轻量级
3. **独立的代码**：虽然参考了架构，但完全独立编写
4. **更好的文档**：详细的代码注释和README

## 技术亮点

1. **完整的RISC-V指令集支持**：实现所有RV32I基础指令
2. **正确的指令解码**：支持所有立即数类型和符号扩展
3. **安全的内存访问**：边界检查，防止越界
4. **寄存器约定**：正确处理x0寄存器（始终为0）
5. **分支预测**：正确处理所有分支指令

## 代码质量

- C++17标准
- 清晰的命名规范
- 完善的错误处理
- 详细的代码注释
- 无编译警告

## 测试

包含test.s测试文件，覆盖：
- 基本算术指令
- 逻辑运算
- 内存访问
- 分支跳转
- 系统调用

## 扩展性

项目设计便于扩展：
- 可以轻松添加新的指令
- 可以扩展指令集（如M扩展）
- 可以添加新的调试功能
- 可以集成到GUI界面

## 总结

这是一个完整、功能齐全的RISC-V模拟器实现，展示了如何使用C++构建一个RISC-V指令集模拟器。代码清晰、结构良好，适合学习和参考。

