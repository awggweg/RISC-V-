#!/usr/bin/env python3
"""
调试运行问题
"""

import requests
import json

def debug_test():
    base_url = "http://localhost:8080"
    
    print("=== 调试运行问题 ===\n")
    
    # 测试1: 加载程序
    print("1. 加载测试程序...")
    try:
        # 创建一个简单的测试程序
        test_program = bytes([
            0x93, 0x00, 0xA0, 0x00,  # addi x1, x0, 10
            0x13, 0x01, 0x40, 0x01,  # addi x2, x0, 20
            0xB3, 0x81, 0x20, 0x00,  # add x3, x1, x2
            0x73, 0x00, 0x00, 0x00   # ecall
        ])
        
        print(f"测试程序字节: {[hex(b) for b in test_program]}")
        
        response = requests.post(f"{base_url}/api/load", 
                               data=test_program,
                               headers={'Content-Type': 'application/octet-stream'})
        
        if response.status_code == 200:
            print("✓ 程序加载成功")
        else:
            print(f"✗ 程序加载失败: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"✗ 程序加载错误: {e}")
        return False
    
    # 测试2: 单步执行
    print("\n2. 单步执行测试...")
    try:
        response = requests.post(f"{base_url}/api/step")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✓ 单步执行成功:")
            print(f"  PC: 0x{data['pc']:08X}")
            print(f"  指令: 0x{data['instruction']:08X}")
            print(f"  寄存器: x1={data['registers'][1]}, x2={data['registers'][2]}, x3={data['registers'][3]}")
        else:
            print(f"✗ 单步执行失败: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"✗ 单步执行错误: {e}")
        return False
    
    # 测试3: 重置并运行
    print("\n3. 重置并连续运行测试...")
    try:
        # 先重置
        response = requests.post(f"{base_url}/api/reset")
        if response.status_code != 200:
            print(f"✗ 重置失败: {response.status_code}")
            return False
        
        # 然后运行
        response = requests.post(f"{base_url}/api/run", 
                               json={'speed': 10},
                               headers={'Content-Type': 'application/json'})
        
        if response.status_code == 200:
            data = response.json()
            print(f"✓ 连续运行完成:")
            print(f"  PC: 0x{data['pc']:08X}")
            print(f"  指令: 0x{data['instruction']:08X}")
            print(f"  寄存器: x1={data['registers'][1]}, x2={data['registers'][2]}, x3={data['registers'][3]}")
            print(f"  历史记录数量: {len(data['history'])}")
        else:
            print(f"✗ 连续运行失败: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"✗ 连续运行错误: {e}")
        return False
    
    print("\n调试完成！请查看服务器控制台输出。")
    return True

if __name__ == "__main__":
    print("请确保Web服务器正在运行 (python server.py)")
    print("按Enter开始调试...")
    input()
    
    debug_test()
