#!/usr/bin/env python3
"""
检查前后端交互问题
"""

import requests
import json

def check_api_response():
    base_url = "http://localhost:8080"
    
    print("=== 检查前后端交互 ===\n")
    
    # 测试1: 加载程序
    print("1. 加载程序...")
    test_program = bytes([
        0x93, 0x00, 0xA0, 0x00,  # addi x1, x0, 10
        0x13, 0x01, 0x40, 0x01,  # addi x2, x0, 20
        0xB3, 0x81, 0x20, 0x00,  # add x3, x1, x2
        0x73, 0x00, 0x00, 0x00   # ecall
    ])
    
    response = requests.post(f"{base_url}/api/load", 
                           data=test_program,
                           headers={'Content-Type': 'application/octet-stream'})
    
    if response.status_code != 200:
        print(f"✗ 加载失败: {response.status_code}")
        return False
    
    print("✓ 程序加载成功")
    
    # 测试2: 检查初始状态
    print("\n2. 检查初始状态...")
    response = requests.post(f"{base_url}/api/reset")
    if response.status_code == 200:
        data = response.json()
        print(f"初始状态:")
        print(f"  PC: 0x{data['pc']:08X}")
        print(f"  指令: 0x{data['instruction']:08X}")
        print(f"  寄存器: x1={data['registers'][1]}, x2={data['registers'][2]}, x3={data['registers'][3]}")
        print(f"  运行状态: {data['running']}")
        print(f"  历史记录: {len(data['history'])} 条")
    else:
        print(f"✗ 重置失败: {response.status_code}")
        return False
    
    # 测试3: 单步执行
    print("\n3. 单步执行...")
    response = requests.post(f"{base_url}/api/step")
    if response.status_code == 200:
        data = response.json()
        print(f"单步后状态:")
        print(f"  PC: 0x{data['pc']:08X}")
        print(f"  指令: 0x{data['instruction']:08X}")
        print(f"  寄存器: x1={data['registers'][1]}, x2={data['registers'][2]}, x3={data['registers'][3]}")
        print(f"  运行状态: {data['running']}")
        print(f"  历史记录: {len(data['history'])} 条")
        
        # 检查寄存器是否变化
        if data['registers'][1] == 10:
            print("✓ 寄存器x1正确更新为10")
        else:
            print(f"✗ 寄存器x1未正确更新，当前值: {data['registers'][1]}")
    else:
        print(f"✗ 单步执行失败: {response.status_code}")
        return False
    
    # 测试4: 连续运行
    print("\n4. 连续运行...")
    response = requests.post(f"{base_url}/api/reset")  # 先重置
    response = requests.post(f"{base_url}/api/run", 
                           json={'speed': 10},
                           headers={'Content-Type': 'application/json'})
    
    if response.status_code == 200:
        data = response.json()
        print(f"运行后状态:")
        print(f"  PC: 0x{data['pc']:08X}")
        print(f"  指令: 0x{data['instruction']:08X}")
        print(f"  寄存器: x1={data['registers'][1]}, x2={data['registers'][2]}, x3={data['registers'][3]}")
        print(f"  运行状态: {data['running']}")
        print(f"  历史记录: {len(data['history'])} 条")
        
        # 检查最终结果
        expected = [0, 10, 20, 30] + [0] * 28
        if data['registers'][:4] == expected[:4]:
            print("✓ 所有寄存器都正确更新")
        else:
            print(f"✗ 寄存器更新不正确")
            print(f"  期望: x1=10, x2=20, x3=30")
            print(f"  实际: x1={data['registers'][1]}, x2={data['registers'][2]}, x3={data['registers'][3]}")
    else:
        print(f"✗ 连续运行失败: {response.status_code}")
        return False
    
    print("\n=== API响应检查完成 ===")
    return True

if __name__ == "__main__":
    print("请确保Web服务器正在运行 (python server.py)")
    print("按Enter开始检查...")
    input()
    
    check_api_response()
