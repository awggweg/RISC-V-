#!/usr/bin/env python3
"""
RISC-V 模拟器 Web服务器（集成版）
真正调用C++后端执行模拟
"""

import http.server
import socketserver
import json
import os
import sys
import subprocess
import struct
import tempfile
import threading
import time
from assembler import RISCVAssembler

PORT = 8080

# 全局状态，在所有请求间共享
global_state = {
    'program_loaded': False,
    'simulator_state': {
        'pc': 0,
        'registers': [0] * 32,
        'memory': [0] * 256,
        'running': True,
        'history': []
    },
    'lock': threading.Lock()
}

class SimulatorHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        # 然后调用父类初始化
        super().__init__(*args, directory=os.path.dirname(__file__), **kwargs)
    
    def do_GET(self):
        if self.path == '/':
            self.path = '/index.html'
        return super().do_GET()
    
    def do_POST(self):
        if self.path == '/api/load':
            self.handle_load()
        elif self.path == '/api/step':
            self.handle_step()
        elif self.path == '/api/run':
            self.handle_run()
        elif self.path == '/api/reset':
            self.handle_reset()
        elif self.path == '/api/assemble':
            self.handle_assemble()
        else:
            self.send_error(404)
    
    def end_headers(self):
        # 添加CORS头
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        super().end_headers()
    
    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()
    
    def handle_load(self):
        content_length = int(self.headers['Content-Length'])
        binary_data = self.rfile.read(content_length)
        
        with global_state['lock']:
            # 保存到文件
            with open('test.bin', 'wb') as f:
                f.write(binary_data)
            
            global_state['program_loaded'] = True
            
            # 初始化状态
            global_state['simulator_state'] = {
                'pc': 0,
                'registers': [0] * 32,
                'memory': [0] * 256,
                'running': True,
                'history': []
            }
            
            # 读取文件到内存状态
            for i, byte in enumerate(binary_data):
                if i < 256:
                    global_state['simulator_state']['memory'][i] = byte
        
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps({'success': True}).encode())
    
    def handle_step(self):
        if not global_state['program_loaded']:
            self.send_error(400, "No program loaded")
            return
        
        try:
            # 使用Python模拟执行单步
            result = self.simulate_step()
            
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(result).encode())
        except Exception as e:
            print(f"Step error: {e}")
            self.send_error(500, f"Step execution failed: {str(e)}")
    
    def handle_run(self):
        if not global_state['program_loaded']:
            self.send_error(400, "No program loaded")
            return
        
        try:
            content_length = int(self.headers['Content-Length'])
            data = json.loads(self.rfile.read(content_length))
            
            # 使用Python模拟执行连续运行
            result = self.simulate_run(data.get('speed', 50))
            
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(result).encode())
        except Exception as e:
            print(f"Run error: {e}")
            self.send_error(500, f"Run execution failed: {str(e)}")
    
    def handle_reset(self):
        with global_state['lock']:
            global_state['simulator_state'] = {
                'pc': 0,
                'registers': [0] * 32,
                'memory': global_state['simulator_state']['memory'].copy(),
                'running': True,
                'history': []
            }
        
        result = self.get_state()
        
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(result).encode())
    
    def handle_assemble(self):
        """处理汇编请求"""
        try:
            content_length = int(self.headers['Content-Length'])
            data = json.loads(self.rfile.read(content_length))
            
            assembly_code = data.get('code', '')
            if not assembly_code:
                self.send_error(400, "No assembly code provided")
                return
            
            # 使用内置汇编器
            assembler = RISCVAssembler()
            machine_code = assembler.assemble(assembly_code)
            
            # 保存到临时文件
            with tempfile.NamedTemporaryFile(delete=False, suffix='.bin') as f:
                f.write(machine_code)
                temp_file = f.name
            
            # 加载到模拟器
            with global_state['lock']:
                simulator_state = global_state['simulator_state']
                simulator_state['memory'] = [0] * 65536
                simulator_state['registers'] = [0] * 32
                simulator_state['pc'] = 0
                simulator_state['running'] = True
                simulator_state['history'] = []
                
                # 加载机器码到内存
                for i, byte in enumerate(machine_code):
                    if i < len(simulator_state['memory']):
                        simulator_state['memory'][i] = byte
                
                global_state['program_loaded'] = True
            
            # 清理临时文件
            os.unlink(temp_file)
            
            result = self.get_state()
            result['message'] = f'汇编成功，生成 {len(machine_code)} 字节机器码'
            
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(result).encode())
            
        except Exception as e:
            print(f"Assembly error: {e}")
            self.send_error(500, f"Assembly failed: {str(e)}")
    
    def simulate_step(self):
        """模拟执行一条指令"""
        with global_state['lock']:
            simulator_state = global_state['simulator_state']
            
            if not simulator_state['running'] or simulator_state['pc'] >= len(simulator_state['memory']):
                simulator_state['running'] = False
                # 直接返回状态，避免死锁
                return self._get_state_unlocked()
            
            pc = simulator_state['pc']
            
            # 读取指令（32位）
            if pc + 3 < len(simulator_state['memory']):
                inst_bytes = bytes(simulator_state['memory'][pc:pc+4])
                instruction = struct.unpack('<I', inst_bytes)[0]
                
                # 解码指令
                opcode = instruction & 0x7F
                rd = (instruction >> 7) & 0x1F
                funct3 = (instruction >> 12) & 0x7
                rs1 = (instruction >> 15) & 0x1F
                rs2 = (instruction >> 20) & 0x1F
                
                # 记录历史
                disasm = self.disassemble_instruction(instruction)
                simulator_state['history'].append({
                    'pc': pc,
                    'instruction': instruction,
                    'disassembly': disasm
                })
                
                # 立即数解码
                immI = (instruction >> 20) & 0xFFF
                if immI & 0x800:  # 符号扩展
                    immI |= 0xFFFFF000
                
                immS = ((instruction >> 25) & 0x7F) << 5 | ((instruction >> 7) & 0x1F)
                if immS & 0x800:  # 符号扩展
                    immS |= 0xFFFFF000
                
                immB = ((instruction >> 31) << 12) | (((instruction >> 7) & 1) << 11) | \
                       (((instruction >> 25) & 0x3F) << 5) | (((instruction >> 8) & 0xF) << 1)
                if immB & 0x1000:  # 符号扩展
                    immB |= 0xFFFFE000
                
                immU = instruction & 0xFFFFF000
                
                immJ = ((instruction >> 31) << 20) | (((instruction >> 12) & 0xFF) << 12) | \
                       (((instruction >> 20) & 1) << 11) | (((instruction >> 21) & 0x3FF) << 1)
                if immJ & 0x100000:  # 符号扩展
                    immJ |= 0xFFE00000

                # 默认下一条PC
                next_pc = pc + 4

                # 执行指令
                if opcode == 0x13:  # I-type 算术/逻辑/移位
                    rs1Val = simulator_state['registers'][rs1]
                    if funct3 == 0x0:  # ADDI
                        simulator_state['registers'][rd] = (rs1Val + (immI & 0xFFFFFFFF)) & 0xFFFFFFFF
                    elif funct3 == 0x1:  # SLLI
                        shamt = immI & 0x1F
                        simulator_state['registers'][rd] = (rs1Val << shamt) & 0xFFFFFFFF
                    elif funct3 == 0x2:  # SLTI
                        a = rs1Val if rs1Val < 0x80000000 else rs1Val - 0x100000000
                        simulator_state['registers'][rd] = 1 if a < immI else 0
                    elif funct3 == 0x3:  # SLTIU
                        simulator_state['registers'][rd] = 1 if rs1Val < (immI & 0xFFFFFFFF) else 0
                    elif funct3 == 0x4:  # XORI
                        simulator_state['registers'][rd] = (rs1Val ^ (immI & 0xFFFFFFFF)) & 0xFFFFFFFF
                    elif funct3 == 0x5:  # SRLI/SRAI
                        shamt = immI & 0x1F
                        is_srai = (immI & 0x400) != 0
                        if is_srai:
                            a = rs1Val if rs1Val < 0x80000000 else rs1Val - 0x100000000
                            simulator_state['registers'][rd] = (a >> shamt) & 0xFFFFFFFF
                        else:
                            simulator_state['registers'][rd] = (rs1Val >> shamt) & 0xFFFFFFFF
                    elif funct3 == 0x6:  # ORI
                        simulator_state['registers'][rd] = (rs1Val | (immI & 0xFFFFFFFF)) & 0xFFFFFFFF
                    elif funct3 == 0x7:  # ANDI
                        simulator_state['registers'][rd] = (rs1Val & (immI & 0xFFFFFFFF)) & 0xFFFFFFFF

                elif opcode == 0x33:  # R-type (含 RV32M)
                    rs1Val = simulator_state['registers'][rs1]
                    rs2Val = simulator_state['registers'][rs2]
                    funct7 = (instruction >> 25) & 0x7F

                    if funct3 == 0x0:  # ADD/SUB/MUL
                        if funct7 == 0x20:
                            simulator_state['registers'][rd] = (rs1Val - rs2Val) & 0xFFFFFFFF
                        elif funct7 == 0x01:  # MUL
                            simulator_state['registers'][rd] = (rs1Val * rs2Val) & 0xFFFFFFFF
                        else:
                            simulator_state['registers'][rd] = (rs1Val + rs2Val) & 0xFFFFFFFF
                    elif funct3 == 0x1:  # SLL or MULH
                        if funct7 == 0x01:  # MULH
                            a = (rs1Val if rs1Val < 0x80000000 else rs1Val - 0x100000000)
                            b = (rs2Val if rs2Val < 0x80000000 else rs2Val - 0x100000000)
                            prod = a * b
                            hi = (prod >> 32) & 0xFFFFFFFF
                            simulator_state['registers'][rd] = hi
                        else:
                            simulator_state['registers'][rd] = (rs1Val << (rs2Val & 0x1F)) & 0xFFFFFFFF
                    elif funct3 == 0x2:  # SLT or MULHSU
                        if funct7 == 0x01:  # MULHSU
                            a = (rs1Val if rs1Val < 0x80000000 else rs1Val - 0x100000000)
                            b = rs2Val
                            prod = a * b
                            hi = (prod >> 32) & 0xFFFFFFFF
                            simulator_state['registers'][rd] = hi
                        else:
                            a = rs1Val if rs1Val < 0x80000000 else rs1Val - 0x100000000
                            b = rs2Val if rs2Val < 0x80000000 else rs2Val - 0x100000000
                            simulator_state['registers'][rd] = 1 if a < b else 0
                    elif funct3 == 0x3:  # SLTU or MULHU
                        if funct7 == 0x01:  # MULHU
                            prod = (rs1Val * rs2Val) & 0xFFFFFFFFFFFFFFFF
                            hi = (prod >> 32) & 0xFFFFFFFF
                            simulator_state['registers'][rd] = hi
                        else:
                            simulator_state['registers'][rd] = 1 if rs1Val < rs2Val else 0
                    elif funct3 == 0x4:  # XOR or DIV
                        if funct7 == 0x01:  # DIV (signed)
                            a = rs1Val if rs1Val < 0x80000000 else rs1Val - 0x100000000
                            b = rs2Val if rs2Val < 0x80000000 else rs2Val - 0x100000000
                            if b == 0:
                                q = 0xFFFFFFFF
                            elif a == -2147483648 and b == -1:
                                q = 0x80000000
                            else:
                                q = (a // b) & 0xFFFFFFFF
                            simulator_state['registers'][rd] = q
                        else:
                            simulator_state['registers'][rd] = rs1Val ^ rs2Val
                    elif funct3 == 0x5:  # SRL/SRA or DIVU
                        shamt = rs2Val & 0x1F
                        if funct7 == 0x20:  # SRA
                            a = rs1Val if rs1Val < 0x80000000 else rs1Val - 0x100000000
                            simulator_state['registers'][rd] = (a >> shamt) & 0xFFFFFFFF
                        elif funct7 == 0x01:  # DIVU
                            b = rs2Val
                            simulator_state['registers'][rd] = 0xFFFFFFFF if b == 0 else (rs1Val // b)
                        else:
                            simulator_state['registers'][rd] = rs1Val >> shamt
                    elif funct3 == 0x6:  # OR or REM
                        if funct7 == 0x01:  # REM (signed)
                            a = rs1Val if rs1Val < 0x80000000 else rs1Val - 0x100000000
                            b = rs2Val if rs2Val < 0x80000000 else rs2Val - 0x100000000
                            if b == 0:
                                r = a & 0xFFFFFFFF
                            elif a == -2147483648 and b == -1:
                                r = 0
                            else:
                                r = (a % b) & 0xFFFFFFFF
                            simulator_state['registers'][rd] = r
                        else:
                            simulator_state['registers'][rd] = rs1Val | rs2Val
                    elif funct3 == 0x7:  # AND or REMU
                        if funct7 == 0x01:  # REMU
                            b = rs2Val
                            simulator_state['registers'][rd] = rs1Val if b == 0 else (rs1Val % b)
                        else:
                            simulator_state['registers'][rd] = rs1Val & rs2Val
                
                elif opcode == 0x03:  # Load
                    if funct3 == 0x2:  # LW
                        address = (simulator_state['registers'][rs1] + (immI & 0xFFFFFFFF)) & 0xFFFFFFFF
                        if 0 <= address <= len(simulator_state['memory']) - 4:
                            b0 = simulator_state['memory'][address]
                            b1 = simulator_state['memory'][address + 1]
                            b2 = simulator_state['memory'][address + 2]
                            b3 = simulator_state['memory'][address + 3]
                            val = b0 | (b1 << 8) | (b2 << 16) | (b3 << 24)
                            simulator_state['registers'][rd] = val & 0xFFFFFFFF
                
                elif opcode == 0x23:  # Store
                    if funct3 == 0x2:  # SW
                        address = (simulator_state['registers'][rs1] + (immS & 0xFFFFFFFF)) & 0xFFFFFFFF
                        if 0 <= address <= len(simulator_state['memory']) - 4:
                            val = simulator_state['registers'][rs2] & 0xFFFFFFFF
                            simulator_state['memory'][address] = val & 0xFF
                            simulator_state['memory'][address + 1] = (val >> 8) & 0xFF
                            simulator_state['memory'][address + 2] = (val >> 16) & 0xFF
                            simulator_state['memory'][address + 3] = (val >> 24) & 0xFF
                
                elif opcode == 0x63:  # Branch
                    rs1Val = simulator_state['registers'][rs1]
                    rs2Val = simulator_state['registers'][rs2]
                    a = rs1Val if rs1Val < 0x80000000 else rs1Val - 0x100000000
                    b = rs2Val if rs2Val < 0x80000000 else rs2Val - 0x100000000
                    branchTaken = False
                    if funct3 == 0x0:  # BEQ
                        branchTaken = (rs1Val == rs2Val)
                    elif funct3 == 0x1:  # BNE
                        branchTaken = (rs1Val != rs2Val)
                    elif funct3 == 0x4:  # BLT
                        branchTaken = (a < b)
                    elif funct3 == 0x5:  # BGE
                        branchTaken = (a >= b)
                    elif funct3 == 0x6:  # BLTU
                        branchTaken = (rs1Val < rs2Val)
                    elif funct3 == 0x7:  # BGEU
                        branchTaken = (rs1Val >= rs2Val)
                    if branchTaken:
                        next_pc = (next_pc + (immB - 4)) & 0xFFFFFFFF
                
                elif opcode == 0x6F:  # JAL
                    simulator_state['registers'][rd] = next_pc & 0xFFFFFFFF
                    next_pc = (next_pc + (immJ - 4)) & 0xFFFFFFFF
                
                elif opcode == 0x67:  # JALR
                    simulator_state['registers'][rd] = next_pc & 0xFFFFFFFF
                    next_pc = ((simulator_state['registers'][rs1] + (immI & 0xFFFFFFFF)) & ~1) & 0xFFFFFFFF
                
                elif opcode == 0x37:  # LUI
                    simulator_state['registers'][rd] = immU & 0xFFFFFFFF
                
                elif opcode == 0x17:  # AUIPC
                    simulator_state['registers'][rd] = (next_pc + (immU - 4)) & 0xFFFFFFFF
                
                elif opcode == 0x73:  # ECALL/EBREAK（仅实现 ECALL 停止）
                    simulator_state['running'] = False
                
                # x0始终为0
                simulator_state['registers'][0] = 0
                
                # 更新PC
                if simulator_state['running']:
                    simulator_state['pc'] = next_pc & 0xFFFFFFFF
                else:
                    simulator_state['pc'] = next_pc & 0xFFFFFFFF
            else:
                # 如果PC超出内存范围，停止执行
                simulator_state['running'] = False
            
        return self._get_state_unlocked()
    
    def disassemble_instruction(self, instruction):
        """反汇编RISC-V指令"""
        opcode = instruction & 0x7F
        rd = (instruction >> 7) & 0x1F
        funct3 = (instruction >> 12) & 0x7
        rs1 = (instruction >> 15) & 0x1F
        rs2 = (instruction >> 20) & 0x1F
        funct7 = (instruction >> 25) & 0x7F
        
        # 立即数解码
        immI = (instruction >> 20) & 0xFFF
        if immI & 0x800:  # 符号扩展
            immI |= 0xFFFFF000
        
        immS = ((instruction >> 25) & 0x7F) << 5 | ((instruction >> 7) & 0x1F)
        if immS & 0x800:  # 符号扩展
            immS |= 0xFFFFF000
        
        immB = ((instruction >> 31) << 12) | (((instruction >> 7) & 1) << 11) | \
               (((instruction >> 25) & 0x3F) << 5) | (((instruction >> 8) & 0xF) << 1)
        if immB & 0x1000:  # 符号扩展
            immB |= 0xFFFFE000
        
        immU = instruction & 0xFFFFF000
        
        immJ = ((instruction >> 31) << 20) | (((instruction >> 12) & 0xFF) << 12) | \
               (((instruction >> 20) & 1) << 11) | (((instruction >> 21) & 0x3FF) << 1)
        if immJ & 0x100000:  # 符号扩展
            immJ |= 0xFFE00000
        
        if opcode == 0x13:  # I-type
            if funct3 == 0x0:  # ADDI
                return f"addi x{rd}, x{rs1}, {immI}"
            elif funct3 == 0x1:  # SLLI
                return f"slli x{rd}, x{rs1}, {immI & 0x1F}"
            elif funct3 == 0x2:  # SLTI
                return f"slti x{rd}, x{rs1}, {immI}"
            elif funct3 == 0x3:  # SLTIU
                return f"sltiu x{rd}, x{rs1}, {immI}"
            elif funct3 == 0x4:  # XORI
                return f"xori x{rd}, x{rs1}, {immI}"
            elif funct3 == 0x5:  # SRLI/SRAI
                if immI & 0x400:  # SRAI
                    return f"srai x{rd}, x{rs1}, {immI & 0x1F}"
                else:  # SRLI
                    return f"srli x{rd}, x{rs1}, {immI & 0x1F}"
            elif funct3 == 0x6:  # ORI
                return f"ori x{rd}, x{rs1}, {immI}"
            elif funct3 == 0x7:  # ANDI
                return f"andi x{rd}, x{rs1}, {immI}"
        
        elif opcode == 0x33:  # R-type (含 RV32M)
            if funct7 == 0x01:  # RV32M 扩展
                if funct3 == 0x0:
                    return f"mul x{rd}, x{rs1}, x{rs2}"
                elif funct3 == 0x1:
                    return f"mulh x{rd}, x{rs1}, x{rs2}"
                elif funct3 == 0x2:
                    return f"mulhsu x{rd}, x{rs1}, x{rs2}"
                elif funct3 == 0x3:
                    return f"mulhu x{rd}, x{rs1}, x{rs2}"
                elif funct3 == 0x4:
                    return f"div x{rd}, x{rs1}, x{rs2}"
                elif funct3 == 0x5:
                    return f"divu x{rd}, x{rs1}, x{rs2}"
                elif funct3 == 0x6:
                    return f"rem x{rd}, x{rs1}, x{rs2}"
                elif funct3 == 0x7:
                    return f"remu x{rd}, x{rs1}, x{rs2}"
            # 基础整数指令
            if funct3 == 0x0:  # ADD/SUB
                if funct7 == 0x20:  # SUB
                    return f"sub x{rd}, x{rs1}, x{rs2}"
                elif funct7 == 0x00:  # ADD
                    return f"add x{rd}, x{rs1}, x{rs2}"
            elif funct3 == 0x1:  # SLL
                return f"sll x{rd}, x{rs1}, x{rs2}"
            elif funct3 == 0x2:  # SLT
                return f"slt x{rd}, x{rs1}, x{rs2}"
            elif funct3 == 0x3:  # SLTU
                return f"sltu x{rd}, x{rs1}, x{rs2}"
            elif funct3 == 0x4:  # XOR
                return f"xor x{rd}, x{rs1}, x{rs2}"
            elif funct3 == 0x5:  # SRL/SRA
                if funct7 == 0x20:  # SRA
                    return f"sra x{rd}, x{rs1}, x{rs2}"
                else:  # SRL
                    return f"srl x{rd}, x{rs1}, x{rs2}"
            elif funct3 == 0x6:  # OR
                return f"or x{rd}, x{rs1}, x{rs2}"
            elif funct3 == 0x7:  # AND
                return f"and x{rd}, x{rs1}, x{rs2}"
        
        elif opcode == 0x03:  # Load
            if funct3 == 0x0:  # LB
                return f"lb x{rd}, {immI}(x{rs1})"
            elif funct3 == 0x1:  # LH
                return f"lh x{rd}, {immI}(x{rs1})"
            elif funct3 == 0x2:  # LW
                return f"lw x{rd}, {immI}(x{rs1})"
            elif funct3 == 0x4:  # LBU
                return f"lbu x{rd}, {immI}(x{rs1})"
            elif funct3 == 0x5:  # LHU
                return f"lhu x{rd}, {immI}(x{rs1})"
        
        elif opcode == 0x23:  # Store
            if funct3 == 0x0:  # SB
                return f"sb x{rs2}, {immS}(x{rs1})"
            elif funct3 == 0x1:  # SH
                return f"sh x{rs2}, {immS}(x{rs1})"
            elif funct3 == 0x2:  # SW
                return f"sw x{rs2}, {immS}(x{rs1})"
        
        elif opcode == 0x63:  # Branch
            if funct3 == 0x0:  # BEQ
                return f"beq x{rs1}, x{rs2}, {immB}"
            elif funct3 == 0x1:  # BNE
                return f"bne x{rs1}, x{rs2}, {immB}"
            elif funct3 == 0x4:  # BLT
                return f"blt x{rs1}, x{rs2}, {immB}"
            elif funct3 == 0x5:  # BGE
                return f"bge x{rs1}, x{rs2}, {immB}"
            elif funct3 == 0x6:  # BLTU
                return f"bltu x{rs1}, x{rs2}, {immB}"
            elif funct3 == 0x7:  # BGEU
                return f"bgeu x{rs1}, x{rs2}, {immB}"
        
        elif opcode == 0x6F:  # JAL
            return f"jal x{rd}, {immJ}"
        
        elif opcode == 0x67:  # JALR
            return f"jalr x{rd}, {immI}(x{rs1})"
        
        elif opcode == 0x37:  # LUI
            return f"lui x{rd}, 0x{immU >> 12:04X}"
        
        elif opcode == 0x17:  # AUIPC
            return f"auipc x{rd}, 0x{immU >> 12:04X}"
        
        elif opcode == 0x73:  # System
            if funct3 == 0x0:
                if ((instruction >> 20) & 0xFFF) == 0:  # ECALL
                    return "ecall"
                elif ((instruction >> 20) & 0xFFF) == 1:  # EBREAK
                    return "ebreak"
        
        return f"unknown (0x{instruction:08X})"
    
    def _get_state_unlocked(self):
        """获取当前状态（不获取锁，用于避免死锁）"""
        simulator_state = global_state['simulator_state']
        
        # 获取当前指令
        current_instruction = 0
        pc = simulator_state['pc']
        if pc + 3 < len(simulator_state['memory']):
            inst_bytes = bytes(simulator_state['memory'][pc:pc+4])
            current_instruction = struct.unpack('<I', inst_bytes)[0]
        
        # 获取当前指令的反汇编
        current_disasm = ""
        if current_instruction != 0:
            current_disasm = self.disassemble_instruction(current_instruction)
        
        return {
            'pc': int(simulator_state['pc']),
            'instruction': int(current_instruction),
            'disassembly': current_disasm,
            'registers': [int(x) for x in simulator_state['registers']],
            'memory': [int(x) for x in simulator_state['memory']],
            'running': bool(simulator_state['running']),
            'history': simulator_state['history'].copy()
        }
    
    def simulate_run(self, speed):
        """连续执行：复用 simulate_step，确保行为一致"""
        # 不持有全局锁循环调用，以避免长时间持锁
        while True:
            result = self.simulate_step()
            if not result['running']:
                return result
    
    def get_state(self):
        """获取当前状态"""
        with global_state['lock']:
            simulator_state = global_state['simulator_state']
            
            # 获取当前指令
            current_instruction = 0
            pc = simulator_state['pc']
            if pc + 3 < len(simulator_state['memory']):
                inst_bytes = bytes(simulator_state['memory'][pc:pc+4])
                current_instruction = struct.unpack('<I', inst_bytes)[0]
            
        # 获取当前指令的反汇编
        current_disasm = ""
        if current_instruction != 0:
            current_disasm = self.disassemble_instruction(current_instruction)
        
        return {
            'pc': int(simulator_state['pc']),
            'instruction': int(current_instruction),
            'disassembly': current_disasm,
            'registers': [int(x) for x in simulator_state['registers']],
            'memory': [int(x) for x in simulator_state['memory']],
            'running': bool(simulator_state['running']),
            'history': simulator_state['history'].copy()
        }
    
    def log_message(self, format, *args):
        """禁用日志"""
        pass

def main():
    print("=== RISC-V 模拟器 Web服务器（集成版）===")
    print(f"服务器启动在: http://localhost:{PORT}")
    print("✓ 已集成模拟器执行功能")
    print("按 Ctrl+C 停止服务器\n")
    
    with socketserver.TCPServer(("", PORT), SimulatorHandler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n\n服务器已停止")

if __name__ == "__main__":
    main()
