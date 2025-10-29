#!/usr/bin/env python3
"""
测试Web服务器API
"""

import requests
import json
import time

def test_api():
    base_url = "http://localhost:8080"
    
    print("=== 测试RISC-V模拟器Web API ===\n")
    
    # 测试1: 加载程序
    print("1. 测试加载程序...")
    try:
        # 创建一个简单的测试程序
        test_program = bytes([
            0x93, 0x00, 0xA0, 0x00,  # addi x1, x0, 10
            0x13, 0x01, 0x40, 0x01,  # addi x2, x0, 20
            0xB3, 0x81, 0x20, 0x00,  # add x3, x1, x2
            0x73, 0x00, 0x00, 0x00   # ecall
        ])
        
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
    print("\n2. 测试单步执行...")
    try:
        for i in range(3):
            response = requests.post(f"{base_url}/api/step")
            
            if response.status_code == 200:
                data = response.json()
                print(f"✓ 步骤 {i+1}: PC=0x{data['pc']:08X}, 指令=0x{data['instruction']:08X}")
                print(f"  寄存器 x1={data['registers'][1]}, x2={data['registers'][2]}, x3={data['registers'][3]}")
            else:
                print(f"✗ 单步执行失败: {response.status_code}")
                return False
                
    except Exception as e:
        print(f"✗ 单步执行错误: {e}")
        return False
    
    # 测试3: 重置
    print("\n3. 测试重置...")
    try:
        response = requests.post(f"{base_url}/api/reset")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✓ 重置成功: PC=0x{data['pc']:08X}")
        else:
            print(f"✗ 重置失败: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"✗ 重置错误: {e}")
        return False
    
    # 测试4: 连续运行
    print("\n4. 测试连续运行...")
    try:
        response = requests.post(f"{base_url}/api/run", 
                               json={'speed': 10},
                               headers={'Content-Type': 'application/json'})
        
        if response.status_code == 200:
            data = response.json()
            print(f"✓ 连续运行完成: PC=0x{data['pc']:08X}")
            print(f"  最终寄存器状态: x1={data['registers'][1]}, x2={data['registers'][2]}, x3={data['registers'][3]}")
        else:
            print(f"✗ 连续运行失败: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"✗ 连续运行错误: {e}")
        return False
    
    print("\n✓ 所有测试通过！")
    return True

if __name__ == "__main__":
    print("请确保Web服务器正在运行 (python server.py)")
    print("按Enter开始测试...")
    input()
    
    if test_api():
        print("\n🎉 测试成功！Web服务器工作正常。")
    else:
        print("\n❌ 测试失败！请检查服务器日志。")
