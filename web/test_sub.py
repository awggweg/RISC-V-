#!/usr/bin/env python3
"""
测试SUB指令修复
"""

import requests
import json

def test_sub_instruction():
    base_url = "http://localhost:8080"
    
    print("=== 测试SUB指令修复 ===\n")
    
    # 创建一个包含SUB指令的测试程序
    test_program = bytes([
        0x93, 0x00, 0xA0, 0x00,  # addi x1, x0, 10
        0x13, 0x01, 0x40, 0x01,  # addi x2, x0, 20
        0xB3, 0x81, 0x20, 0x00,  # add x3, x1, x2
        0x33, 0x02, 0x11, 0x40,  # sub x4, x2, x1
        0x73, 0x00, 0x00, 0x00   # ecall
    ])
    
    print("测试程序指令:")
    print("1. addi x1, x0, 10  (x1 = 10)")
    print("2. addi x2, x0, 20  (x2 = 20)")
    print("3. add x3, x1, x2   (x3 = 30)")
    print("4. sub x4, x2, x1   (x4 = 10)")
    print("5. ecall")
    print()
    
    # 加载程序
    print("1. 加载程序...")
    response = requests.post(f"{base_url}/api/load", 
                           data=test_program,
                           headers={'Content-Type': 'application/octet-stream'})
    
    if response.status_code != 200:
        print(f"✗ 加载失败: {response.status_code}")
        return False
    
    print("✓ 程序加载成功")
    
    # 重置并单步执行
    print("\n2. 单步执行测试...")
    response = requests.post(f"{base_url}/api/reset")
    
    step_count = 0
    expected_results = [
        {"pc": 0, "registers": [0, 0, 0, 0, 0]},
        {"pc": 4, "registers": [0, 10, 0, 0, 0]},
        {"pc": 8, "registers": [0, 10, 20, 0, 0]},
        {"pc": 12, "registers": [0, 10, 20, 30, 0]},
        {"pc": 16, "registers": [0, 10, 20, 30, 10]},  # SUB指令结果
    ]
    
    for i in range(5):
        response = requests.post(f"{base_url}/api/step")
        if response.status_code == 200:
            data = response.json()
            step_count += 1
            
            print(f"步骤 {step_count}:")
            print(f"  PC: 0x{data['pc']:08X}")
            print(f"  指令: {data['disassembly']}")
            print(f"  寄存器: x1={data['registers'][1]}, x2={data['registers'][2]}, x3={data['registers'][3]}, x4={data['registers'][4]}")
            
            # 检查SUB指令
            if step_count == 4:  # 第4步应该是SUB指令
                if "sub" in data['disassembly'].lower():
                    print("  ✓ SUB指令正确识别")
                else:
                    print(f"  ✗ SUB指令识别错误: {data['disassembly']}")
                    return False
                
                # 检查结果
                if data['registers'][4] == 10:  # x4 = x2 - x1 = 20 - 10 = 10
                    print("  ✓ SUB指令执行结果正确")
                else:
                    print(f"  ✗ SUB指令执行结果错误: x4={data['registers'][4]}, 期望=10")
                    return False
        else:
            print(f"✗ 单步执行失败: {response.status_code}")
            return False
    
    print("\n✓ 所有测试通过！SUB指令修复成功！")
    return True

if __name__ == "__main__":
    print("请确保Web服务器正在运行 (python server.py)")
    print("按Enter开始测试...")
    input()
    
    test_sub_instruction()
