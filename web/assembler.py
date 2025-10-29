#!/usr/bin/env python3
"""
RISC-V 汇编器
支持将RISC-V汇编代码编译成二进制机器码
"""

import re
import struct
from typing import Dict, List, Tuple, Optional

class RISCVAssembler:
    """RISC-V汇编器类"""
    
    def __init__(self):
        # 寄存器映射
        self.registers = {
            'x0': 0, 'zero': 0,
            'x1': 1, 'ra': 1,
            'x2': 2, 'sp': 2,
            'x3': 3, 'gp': 3,
            'x4': 4, 'tp': 4,
            'x5': 5, 't0': 5,
            'x6': 6, 't1': 6,
            'x7': 7, 't2': 7,
            'x8': 8, 's0': 8, 'fp': 8,
            'x9': 9, 's1': 9,
            'x10': 10, 'a0': 10,
            'x11': 11, 'a1': 11,
            'x12': 12, 'a2': 12,
            'x13': 13, 'a3': 13,
            'x14': 14, 'a4': 14,
            'x15': 15, 'a5': 15,
            'x16': 16, 'a6': 16,
            'x17': 17, 'a7': 17,
            'x18': 18, 's2': 18,
            'x19': 19, 's3': 19,
            'x20': 20, 's4': 20,
            'x21': 21, 's5': 21,
            'x22': 22, 's6': 22,
            'x23': 23, 's7': 23,
            'x24': 24, 's8': 24,
            'x25': 25, 's9': 25,
            'x26': 26, 's10': 26,
            'x27': 27, 's11': 27,
            'x28': 28, 't3': 28,
            'x29': 29, 't4': 29,
            'x30': 30, 't5': 30,
            'x31': 31, 't6': 31,
        }
        
        # 指令编码表
        self.instructions = {
            # R-type指令
            'add': (0x33, 0x0, 0x00),
            'sub': (0x33, 0x0, 0x20),
            'sll': (0x33, 0x1, 0x00),
            'slt': (0x33, 0x2, 0x00),
            'sltu': (0x33, 0x3, 0x00),
            'xor': (0x33, 0x4, 0x00),
            'srl': (0x33, 0x5, 0x00),
            'sra': (0x33, 0x5, 0x20),
            'or': (0x33, 0x6, 0x00),
            'and': (0x33, 0x7, 0x00),

            # RV32M 扩展（乘除法）
            'mul': (0x33, 0x0, 0x01),
            'mulh': (0x33, 0x1, 0x01),
            'mulhsu': (0x33, 0x2, 0x01),
            'mulhu': (0x33, 0x3, 0x01),
            'div': (0x33, 0x4, 0x01),
            'divu': (0x33, 0x5, 0x01),
            'rem': (0x33, 0x6, 0x01),
            'remu': (0x33, 0x7, 0x01),
            
            # I-type指令
            'addi': (0x13, 0x0, 0x00),
            'slti': (0x13, 0x2, 0x00),
            'sltiu': (0x13, 0x3, 0x00),
            'xori': (0x13, 0x4, 0x00),
            'ori': (0x13, 0x6, 0x00),
            'andi': (0x13, 0x7, 0x00),
            'slli': (0x13, 0x1, 0x00),
            'srli': (0x13, 0x5, 0x00),
            'srai': (0x13, 0x5, 0x20),
            
            # Load指令
            'lb': (0x03, 0x0, 0x00),
            'lh': (0x03, 0x1, 0x00),
            'lw': (0x03, 0x2, 0x00),
            'lbu': (0x03, 0x4, 0x00),
            'lhu': (0x03, 0x5, 0x00),
            
            # Store指令
            'sb': (0x23, 0x0, 0x00),
            'sh': (0x23, 0x1, 0x00),
            'sw': (0x23, 0x2, 0x00),
            
            # Branch指令
            'beq': (0x63, 0x0, 0x00),
            'bne': (0x63, 0x1, 0x00),
            'blt': (0x63, 0x4, 0x00),
            'bge': (0x63, 0x5, 0x00),
            'bltu': (0x63, 0x6, 0x00),
            'bgeu': (0x63, 0x7, 0x00),
            
            # Jump指令
            'jal': (0x6F, 0x0, 0x00),
            'jalr': (0x67, 0x0, 0x00),
            
            # 其他指令
            'lui': (0x37, 0x0, 0x00),
            'auipc': (0x17, 0x0, 0x00),
            'ecall': (0x73, 0x0, 0x00),
            'ebreak': (0x73, 0x0, 0x01),
        }
        
        # 伪指令
        self.pseudo_instructions = {
            'li': self._pseudo_li,
            'nop': self._pseudo_nop,
        }
    
    def assemble(self, assembly_code: str) -> bytes:
        """汇编主函数"""
        lines = self._preprocess(assembly_code)
        labels = self._find_labels(lines)
        instructions = []
        
        pc = 0  # 跟踪当前PC
        for line in lines:
            if not line.strip() or line.strip().startswith('#'):
                continue
                
            # 处理标签
            if ':' in line and not line.strip().startswith('.'):
                continue
                
            # 解析指令
            instruction = self._parse_instruction(line, labels, pc)
            if instruction:
                instructions.append(instruction)
                pc += 4  # 每条指令4字节
        
        # 转换为字节
        return b''.join(struct.pack('<I', inst) for inst in instructions)
    
    def _preprocess(self, code: str) -> List[str]:
        """预处理汇编代码"""
        lines = []
        for line in code.split('\n'):
            line = line.strip()
            if line and not line.startswith('.'):
                # 移除注释
                if '#' in line:
                    line = line[:line.index('#')].strip()
                if line:
                    lines.append(line)
        return lines
    
    def _find_labels(self, lines: List[str]) -> Dict[str, int]:
        """查找标签"""
        labels = {}
        pc = 0
        
        for line in lines:
            if ':' in line and not line.strip().startswith('.'):
                label = line.split(':')[0].strip()
                labels[label] = pc
            elif line.strip() and not line.startswith('#'):
                pc += 4
        
        return labels
    
    def _parse_instruction(self, line: str, labels: Dict[str, int], pc: int) -> Optional[int]:
        """解析单条指令"""
        parts = line.split()
        if not parts:
            return None
            
        mnemonic = parts[0].lower()
        
        # 处理伪指令
        if mnemonic in self.pseudo_instructions:
            return self.pseudo_instructions[mnemonic](parts, labels, pc)
        
        # 处理普通指令
        if mnemonic not in self.instructions:
            return None
            
        opcode, funct3, funct7 = self.instructions[mnemonic]
        
        try:
            if mnemonic in ['add', 'sub', 'sll', 'slt', 'sltu', 'xor', 'srl', 'sra', 'or', 'and',
                             'mul', 'mulh', 'mulhsu', 'mulhu', 'div', 'divu', 'rem', 'remu']:
                return self._encode_r_type(opcode, funct3, funct7, parts[1:])
            elif mnemonic in ['addi', 'slti', 'sltiu', 'xori', 'ori', 'andi', 'slli', 'srli', 'srai']:
                return self._encode_i_type(opcode, funct3, parts[1:])
            elif mnemonic in ['lb', 'lh', 'lw', 'lbu', 'lhu']:
                return self._encode_i_type(opcode, funct3, parts[1:])
            elif mnemonic in ['sb', 'sh', 'sw']:
                return self._encode_s_type(opcode, funct3, parts[1:])
            elif mnemonic in ['beq', 'bne', 'blt', 'bge', 'bltu', 'bgeu']:
                return self._encode_b_type(opcode, funct3, parts[1:], labels, pc)
            elif mnemonic == 'jal':
                return self._encode_j_type(opcode, parts[1:], labels, pc)
            elif mnemonic == 'jalr':
                return self._encode_i_type(opcode, funct3, parts[1:])
            elif mnemonic in ['lui', 'auipc']:
                return self._encode_u_type(opcode, parts[1:])
            elif mnemonic in ['ecall', 'ebreak']:
                return self._encode_system(opcode, funct3, funct7)
        except Exception as e:
            print(f"解析指令失败: {line} - {e}")
            return None
    
    def _encode_r_type(self, opcode: int, funct3: int, funct7: int, operands: List[str]) -> int:
        """编码R-type指令"""
        rd = self._parse_register(operands[0].rstrip(','))
        rs1 = self._parse_register(operands[1].rstrip(','))
        rs2 = self._parse_register(operands[2].rstrip(','))
        
        return (funct7 << 25) | (rs2 << 20) | (rs1 << 15) | (funct3 << 12) | (rd << 7) | opcode
    
    def _encode_i_type(self, opcode: int, funct3: int, operands: List[str]) -> int:
        """编码I-type指令"""
        rd = self._parse_register(operands[0].rstrip(','))
        rs1 = 0
        imm = 0
        
        if len(operands) == 2:  # 立即数指令或内存访问指令
            # 检查是否是内存访问格式 offset(register)
            if '(' in operands[1] and ')' in operands[1]:
                # 内存访问格式: offset(rs1)
                mem_part = operands[1]
                imm_str = mem_part[:mem_part.index('(')]
                rs1_str = mem_part[mem_part.index('(')+1:mem_part.index(')')]
                rs1 = self._parse_register(rs1_str.rstrip(','))
                imm = self._parse_immediate(imm_str)
            else:
                # 纯立即数指令 (如 lui)
                imm = self._parse_immediate(operands[1])
        else:  # 寄存器+立即数指令
            rs1 = self._parse_register(operands[1].rstrip(','))
            imm = self._parse_immediate(operands[2])
        
        # I-type立即数编码：12位立即数
        # 确保立即数在有效范围内
        if imm > 0x7FF or imm < -0x800:
            raise ValueError(f"立即数超出范围: {imm}")
        
        # 提取12位立即数并符号扩展
        imm_12bit = imm & 0xFFF
        
        return (imm_12bit << 20) | (rs1 << 15) | (funct3 << 12) | (rd << 7) | opcode
    
    def _encode_s_type(self, opcode: int, funct3: int, operands: List[str]) -> int:
        """编码S-type指令"""
        rs2 = self._parse_register(operands[0].rstrip(','))
        
        # 解析 rs1(imm) 格式
        mem_part = operands[1]
        if '(' in mem_part and ')' in mem_part:
            imm_str = mem_part[:mem_part.index('(')]
            rs1_str = mem_part[mem_part.index('(')+1:mem_part.index(')')]
            rs1 = self._parse_register(rs1_str.rstrip(','))
            imm = self._parse_immediate(imm_str)
        else:
            raise ValueError(f"无效的内存访问格式: {mem_part}")
        
        # S-type立即数编码：12位立即数
        # 确保立即数在有效范围内
        if imm > 0x7FF or imm < -0x800:
            raise ValueError(f"立即数超出范围: {imm}")
        
        # 提取12位立即数
        imm_12bit = imm & 0xFFF
        
        imm_11_5 = (imm_12bit >> 5) & 0x7F
        imm_4_0 = imm_12bit & 0x1F
        
        return (imm_11_5 << 25) | (rs2 << 20) | (rs1 << 15) | (funct3 << 12) | (imm_4_0 << 7) | opcode
    
    def _encode_b_type(self, opcode: int, funct3: int, operands: List[str], labels: Dict[str, int], pc: int) -> int:
        """编码B-type指令"""
        rs1 = self._parse_register(operands[0].rstrip(','))
        rs2 = self._parse_register(operands[1].rstrip(','))
        
        # 解析标签或立即数
        target = operands[2]
        if target in labels:
            # 计算相对偏移量: target - current_pc
            imm = labels[target] - pc
        else:
            imm = self._parse_immediate(target)
        
        # B-type立即数范围检查：[-4096, 4094] (12-bit 有符号)
        if imm > 4094 or imm < -4096:
            raise ValueError(f"分支偏移超出范围: {imm}")
        
        # 符号扩展
        if imm < 0:
            imm = imm & 0xFFFFFFFF
        
        # B-type立即数编码
        imm_12 = (imm >> 12) & 1
        imm_11 = (imm >> 11) & 1
        imm_10_5 = (imm >> 5) & 0x3F
        imm_4_1 = (imm >> 1) & 0xF
        
        return (imm_12 << 31) | (imm_10_5 << 25) | (rs2 << 20) | (rs1 << 15) | (funct3 << 12) | (imm_4_1 << 8) | (imm_11 << 7) | opcode
    
    def _encode_j_type(self, opcode: int, operands: List[str], labels: Dict[str, int], pc: int) -> int:
        """编码J-type指令"""
        rd = self._parse_register(operands[0].rstrip(','))
        
        # 解析标签或立即数
        target = operands[1]
        if target in labels:
            # 计算相对偏移量: target - current_pc
            imm = labels[target] - pc
        else:
            imm = self._parse_immediate(target)
        
        # J-type立即数范围检查：[-1048576, 1048574] (20-bit 有符号)
        if imm > 1048574 or imm < -1048576:
            raise ValueError(f"跳转偏移超出范围: {imm}")
        
        # 符号扩展
        if imm < 0:
            imm = imm & 0xFFFFFFFF
        
        # J-type立即数编码
        imm_20 = (imm >> 20) & 1
        imm_19_12 = (imm >> 12) & 0xFF
        imm_11 = (imm >> 11) & 1
        imm_10_1 = (imm >> 1) & 0x3FF
        
        return (imm_20 << 31) | (imm_10_1 << 21) | (imm_11 << 20) | (imm_19_12 << 12) | (rd << 7) | opcode
    
    def _encode_u_type(self, opcode: int, operands: List[str]) -> int:
        """编码U-type指令"""
        rd = self._parse_register(operands[0].rstrip(','))
        imm = self._parse_immediate(operands[1])
        
        # U-type立即数编码（高20位）
        imm_31_12 = (imm >> 12) & 0xFFFFF
        
        return (imm_31_12 << 12) | (rd << 7) | opcode
    
    def _encode_system(self, opcode: int, funct3: int, funct7: int) -> int:
        """编码系统指令"""
        return (funct7 << 25) | (0 << 20) | (0 << 15) | (funct3 << 12) | (0 << 7) | opcode
    
    def _parse_register(self, reg_str: str) -> int:
        """解析寄存器"""
        reg_str = reg_str.strip().lower()
        if reg_str in self.registers:
            return self.registers[reg_str]
        raise ValueError(f"无效的寄存器: {reg_str}")
    
    def _parse_immediate(self, imm_str: str) -> int:
        """解析立即数"""
        imm_str = imm_str.strip()
        
        # 十六进制
        if imm_str.startswith('0x') or imm_str.startswith('0X'):
            return int(imm_str, 16)
        
        # 二进制
        if imm_str.startswith('0b') or imm_str.startswith('0B'):
            return int(imm_str, 2)
        
        # 十进制
        try:
            return int(imm_str)
        except ValueError:
            raise ValueError(f"无效的立即数: {imm_str}")
    
    def _pseudo_li(self, parts: List[str], labels: Dict[str, int], pc: int) -> int:
        """处理li伪指令"""
        rd = self._parse_register(parts[1].rstrip(','))
        imm = self._parse_immediate(parts[2])
        
        # li rd, imm -> addi rd, x0, imm
        return self._encode_i_type(0x13, 0x0, [parts[1].rstrip(','), 'x0', parts[2]])
    
    def _pseudo_nop(self, parts: List[str], labels: Dict[str, int], pc: int) -> int:
        """处理nop伪指令"""
        # nop -> addi x0, x0, 0
        return self._encode_i_type(0x13, 0x0, ['x0', 'x0', '0'])


def assemble_file(input_file: str, output_file: str) -> bool:
    """汇编文件"""
    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            assembly_code = f.read()
        
        assembler = RISCVAssembler()
        machine_code = assembler.assemble(assembly_code)
        
        with open(output_file, 'wb') as f:
            f.write(machine_code)
        
        print(f"汇编成功: {input_file} -> {output_file}")
        print(f"生成 {len(machine_code)} 字节机器码")
        return True
        
    except Exception as e:
        print(f"汇编失败: {e}")
        return False


if __name__ == "__main__":
    # 测试汇编器
    test_code = """
    .section .text
    .globl _start
_start:
    li x1, 10
    li x2, 20
    add x3, x1, x2
    sub x4, x2, x1
    and x5, x1, x2
    or x6, x1, x2
    xor x7, x1, x2
    lui x8, 0x1000
    sw x3, 0(x8)
    lw x9, 0(x8)
    beq x1, x2, end
    jal x10, end
    nop
end:
    ecall
    """
    
    assembler = RISCVAssembler()
    result = assembler.assemble(test_code)
    
    print(f"汇编结果: {len(result)} 字节")
    for i in range(0, len(result), 4):
        if i + 4 <= len(result):
            inst = struct.unpack('<I', result[i:i+4])[0]
            print(f"PC: 0x{i:08X} - 0x{inst:08X}")
