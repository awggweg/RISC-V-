#!/usr/bin/env python3
"""
RISC-V 测试程序生成器
用于生成简单的RISC-V二进制文件用于测试模拟器
"""

def create_test_binary():
    """创建一个简单的RISC-V测试程序"""
    
    # RISC-V指令编码（小端序）
    instructions = []
    
    # addi x1, x0, 10  (x1 = 10)
    # 编码: 0x00A00093
    instructions.append(bytes([0x93, 0x00, 0xA0, 0x00]))
    
    # addi x2, x0, 20  (x2 = 20)
    # 编码: 0x01400113
    instructions.append(bytes([0x13, 0x01, 0x40, 0x01]))
    
    # add x3, x1, x2   (x3 = x1 + x2 = 30)
    # 编码: 0x002081B3
    instructions.append(bytes([0xB3, 0x81, 0x20, 0x00]))
    
    # sub x4, x2, x1   (x4 = x2 - x1 = 10)
    # 编码: 0x40110233
    instructions.append(bytes([0x33, 0x02, 0x11, 0x40]))
    
    # and x5, x1, x2   (x5 = x1 & x2)
    # 编码: 0x0020F2B3
    instructions.append(bytes([0xB3, 0xF2, 0x20, 0x00]))
    
    # or x6, x1, x2    (x6 = x1 | x2)
    # 编码: 0x0020E333
    instructions.append(bytes([0x33, 0xE3, 0x20, 0x00]))
    
    # xor x7, x1, x2   (x7 = x1 ^ x2)
    # 编码: 0x0020C3B3
    instructions.append(bytes([0xB3, 0xC3, 0x20, 0x00]))
    
    # lui x8, 0x1000   (x8 = 0x1000000)
    # 编码: 0x10000437
    instructions.append(bytes([0x37, 0x04, 0x00, 0x10]))
    
    # sw x3, 0(x8)     (存储x3到内存)
    # 编码: 0x00342023
    instructions.append(bytes([0x23, 0x20, 0x34, 0x00]))
    
    # lw x9, 0(x8)     (从内存加载到x9)
    # 编码: 0x00042483
    instructions.append(bytes([0x83, 0x24, 0x04, 0x00]))
    
    # beq x1, x2, end  (不跳转)
    # 编码: 0x00208463
    instructions.append(bytes([0x63, 0x84, 0x20, 0x00]))
    
    # jal x10, end     (跳转到end)
    # 编码: 0x00C000EF
    instructions.append(bytes([0xEF, 0x00, 0xC0, 0x00]))
    
    # nop (实际是addi x0, x0, 0)
    # 编码: 0x00000013
    instructions.append(bytes([0x13, 0x00, 0x00, 0x00]))
    
    # ecall (终止程序)
    # 编码: 0x00000073
    instructions.append(bytes([0x73, 0x00, 0x00, 0x00]))
    
    # 组合所有指令
    binary_data = b''.join(instructions)
    
    return binary_data

def main():
    print("=== RISC-V 测试程序生成器 ===\n")
    
    # 生成二进制数据
    binary_data = create_test_binary()
    
    # 保存到文件
    output_file = "bin/test.bin"
    try:
        with open(output_file, 'wb') as f:
            f.write(binary_data)
        print(f"✓ 成功生成测试程序: {output_file}")
        print(f"✓ 程序大小: {len(binary_data)} 字节")
        print(f"✓ 包含 {len(binary_data) // 4} 条指令\n")
        
        # 显示十六进制
        print("十六进制内容:")
        for i in range(0, len(binary_data), 16):
            hex_str = ' '.join(f'{b:02X}' for b in binary_data[i:i+16])
            addr = i
            print(f"0x{addr:04X}: {hex_str}")
        
        print("\n✓ 可以使用以下命令运行模拟器:")
        print(f"  riscv_sim.exe {output_file}")
        
    except Exception as e:
        print(f"✗ 错误: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())

