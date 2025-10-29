#!/bin/bash
# 编译test.s为完整的test.bin

echo "=== 编译RISC-V汇编文件 ==="

# 检查是否有RISC-V工具链
if ! command -v riscv64-unknown-elf-as &> /dev/null; then
    echo "错误: 未找到RISC-V工具链"
    echo "请安装RISC-V GNU工具链"
    exit 1
fi

# 编译汇编文件
echo "1. 编译汇编文件..."
riscv64-unknown-elf-as -march=rv32i -mabi=ilp32 -o test.o bin/test.s

if [ $? -ne 0 ]; then
    echo "编译失败"
    exit 1
fi

# 链接生成ELF文件
echo "2. 链接生成ELF文件..."
riscv64-unknown-elf-ld -m elf32lriscv -Ttext=0x0 -o test.elf test.o

if [ $? -ne 0 ]; then
    echo "链接失败"
    exit 1
fi

# 提取二进制文件
echo "3. 提取二进制文件..."
riscv64-unknown-elf-objcopy -O binary test.elf test.bin

if [ $? -ne 0 ]; then
    echo "提取失败"
    exit 1
fi

# 显示结果
echo "4. 编译完成！"
echo "文件大小: $(wc -c < test.bin) 字节"
echo "指令数量: $(($(wc -c < test.bin) / 4)) 条"

# 反汇编验证
echo "5. 反汇编验证:"
riscv64-unknown-elf-objdump -d test.elf

echo "6. 将test.bin复制到web目录..."
cp test.bin web/test.bin

echo "✅ 编译完成！现在可以使用完整的test.bin文件了"
