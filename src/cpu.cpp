#include "cpu.h"
#include <fstream>
#include <iostream>
#include <iomanip>
#include <string>

CPU::CPU(Bus* bus, RegisterFile* registers)
    : bus_(bus), registers_(registers), pc_(0), programSize_(0), running_(true) {}

size_t CPU::loadProgram(const std::string& filename, uint32_t offset) {
    programSize_ = bus_->getMemory()->loadFromFile(filename, offset);
    pc_ = offset;
    running_ = true;
    return programSize_;
}

void CPU::reset() {
    pc_ = 0;
    running_ = true;
}

bool CPU::step(bool verbose) {
    if (!running_ || pc_ >= programSize_) {
        running_ = false;
        return false;
    }
    
    uint32_t instruction = bus_->readWord(pc_);
    
    if (verbose) {
        uint32_t opcode = instruction & 0x7F;
        std::cout << "\n[PC: 0x" << std::hex << std::setw(8) << std::setfill('0') << pc_
                  << "] 指令: 0x" << std::setw(8) << instruction
                  << " 操作码: 0x" << std::setw(2) << opcode << std::dec << std::endl;
    }
    
    uint32_t nextPC = pc_ + 4;
    executeInstruction(instruction, nextPC, running_);
    pc_ = nextPC;
    
    if (verbose) {
        registers_->dump();
    }
    
    return running_;
}

void CPU::run(size_t maxSteps, bool verbose) {
    size_t steps = 0;
    
    while (running_) {
        if (!step(verbose)) break;
        
        steps++;
        if (maxSteps > 0 && steps >= maxSteps) {
            std::cout << "\n达到最大执行步数: " << maxSteps << std::endl;
            break;
        }
    }
    
    if (verbose) {
        std::cout << "\n程序执行完毕，共执行 " << steps << " 条指令" << std::endl;
        registers_->dump();
    }
}

void CPU::executeInstruction(uint32_t instruction, uint32_t& nextPC, bool& running) {
    uint32_t opcode = instruction & 0x7F;
    uint32_t rd = (instruction >> 7) & 0x1F;
    uint32_t funct3 = (instruction >> 12) & 0x7;
    uint32_t rs1 = (instruction >> 15) & 0x1F;
    uint32_t rs2 = (instruction >> 20) & 0x1F;
    uint32_t funct7 = (instruction >> 25);
    
    // 立即数解码
    int32_t immI = static_cast<int32_t>(instruction) >> 20;
    int32_t immS = ((static_cast<int32_t>(instruction & 0xFE000000) >> 20)) | ((instruction >> 7) & 0x1F);
    int32_t immB = ((instruction >> 31) << 12) | (((instruction >> 7) & 1) << 11)
                    | (((instruction >> 25) & 0x3F) << 5) | (((instruction >> 8) & 0xF) << 1);
    if (immB & 0x1000) immB |= 0xFFFFE000;
    
    int32_t immU = instruction & 0xFFFFF000;
    int32_t immJ = ((instruction >> 31) << 20) | (((instruction >> 12) & 0xFF) << 12)
                    | (((instruction >> 20) & 1) << 11) | (((instruction >> 21) & 0x3FF) << 1);
    if (immJ & 0x100000) immJ |= 0xFFE00000;
    
    switch (opcode) {
        case 0x33: { // R-type
            uint32_t rs1Val = registers_->read(rs1);
            uint32_t rs2Val = registers_->read(rs2);
            
            switch (funct3) {
                case 0x0: // ADD/SUB or MUL
                    if (funct7 == 0x20) {
                        registers_->write(rd, rs1Val - rs2Val); // SUB
                    } else if (funct7 == 0x01) {
                        // MUL (low 32 bits of signed* signed or unsigned*unsigned are identical)
                        uint64_t prod = static_cast<uint64_t>(rs1Val) * static_cast<uint64_t>(rs2Val);
                        registers_->write(rd, static_cast<uint32_t>(prod));
                    } else {
                        registers_->write(rd, rs1Val + rs2Val); // ADD
                    }
                    break;
                case 0x1: // SLL or MULH
                    if (funct7 == 0x01) {
                        int64_t a = static_cast<int64_t>(static_cast<int32_t>(rs1Val));
                        int64_t b = static_cast<int64_t>(static_cast<int32_t>(rs2Val));
                        uint32_t hi = static_cast<uint32_t>((static_cast<unsigned long long>(a * b) >> 32));
                        registers_->write(rd, hi);
                    } else {
                        registers_->write(rd, rs1Val << (rs2Val & 0x1F)); // SLL
                    }
                    break;
                case 0x2: // SLT or MULHSU
                    if (funct7 == 0x01) {
                        int64_t a = static_cast<int64_t>(static_cast<int32_t>(rs1Val));
                        uint64_t b = static_cast<uint64_t>(rs2Val);
                        uint32_t hi = static_cast<uint32_t>((static_cast<__int128>(a) * static_cast<__int128>(b)) >> 32);
                        registers_->write(rd, hi);
                    } else {
                        registers_->write(rd, (static_cast<int32_t>(rs1Val) < static_cast<int32_t>(rs2Val)) ? 1U : 0U); // SLT
                    }
                    break;
                case 0x3: // SLTU or MULHU
                    if (funct7 == 0x01) {
                        uint64_t a = static_cast<uint64_t>(rs1Val);
                        uint64_t b = static_cast<uint64_t>(rs2Val);
                        uint32_t hi = static_cast<uint32_t>((a * b) >> 32);
                        registers_->write(rd, hi);
                    } else {
                        registers_->write(rd, (rs1Val < rs2Val) ? 1U : 0U); // SLTU
                    }
                    break;
                case 0x4: // XOR or DIV
                    if (funct7 == 0x01) {
                        int32_t a = static_cast<int32_t>(rs1Val);
                        int32_t b = static_cast<int32_t>(rs2Val);
                        int32_t q;
                        if (b == 0) {
                            q = -1;
                        } else if (a == INT32_MIN && b == -1) {
                            q = INT32_MIN; // overflow case per spec
                        } else {
                            q = a / b;
                        }
                        registers_->write(rd, static_cast<uint32_t>(q));
                    } else {
                        registers_->write(rd, rs1Val ^ rs2Val); // XOR
                    }
                    break;
                case 0x5: // SRL/SRA or DIVU
                    if (funct7 == 0x20) {
                        registers_->write(rd, static_cast<uint32_t>(static_cast<int32_t>(rs1Val) >> (rs2Val & 0x1F))); // SRA
                    } else if (funct7 == 0x01) {
                        uint32_t a = rs1Val;
                        uint32_t b = rs2Val;
                        registers_->write(rd, (b == 0) ? 0xFFFFFFFFu : (a / b)); // DIVU
                    } else {
                        registers_->write(rd, rs1Val >> (rs2Val & 0x1F)); // SRL
                    }
                    break;
                case 0x6: // OR or REM
                    if (funct7 == 0x01) {
                        int32_t a = static_cast<int32_t>(rs1Val);
                        int32_t b = static_cast<int32_t>(rs2Val);
                        int32_t r;
                        if (b == 0) {
                            r = a;
                        } else if (a == INT32_MIN && b == -1) {
                            r = 0;
                        } else {
                            r = a % b;
                        }
                        registers_->write(rd, static_cast<uint32_t>(r));
                    } else {
                        registers_->write(rd, rs1Val | rs2Val); // OR
                    }
                    break;
                case 0x7: // AND or REMU
                    if (funct7 == 0x01) {
                        uint32_t a = rs1Val;
                        uint32_t b = rs2Val;
                        registers_->write(rd, (b == 0) ? a : (a % b));
                    } else {
                        registers_->write(rd, rs1Val & rs2Val); // AND
                    }
                    break;
            }
            break;
        }
        
        case 0x13: { // I-type (ALU)
            uint32_t rs1Val = registers_->read(rs1);
            
            switch (funct3) {
                case 0x0: registers_->write(rd, rs1Val + immI); break; // ADDI
                case 0x1: registers_->write(rd, rs1Val << (immI & 0x1F)); break; // SLLI
                case 0x2: registers_->write(rd, ((int32_t)rs1Val < immI) ? 1 : 0); break; // SLTI
                case 0x3: registers_->write(rd, (rs1Val < static_cast<uint32_t>(immI)) ? 1 : 0); break; // SLTIU
                case 0x4: registers_->write(rd, rs1Val ^ immI); break; // XORI
                case 0x5: // SRLI/SRAI
                    registers_->write(rd, (immI & 0x400) ? 
                        (static_cast<int32_t>(rs1Val) >> (immI & 0x1F)) : 
                        (rs1Val >> (immI & 0x1F)));
                    break;
                case 0x6: registers_->write(rd, rs1Val | immI); break; // ORI
                case 0x7: registers_->write(rd, rs1Val & immI); break; // ANDI
            }
            break;
        }
        
        case 0x03: { // Load
            if (funct3 == 0x2) { // LW
                uint32_t address = registers_->read(rs1) + immI;
                registers_->write(rd, bus_->readWord(address));
            }
            break;
        }
        
        case 0x23: { // Store
            if (funct3 == 0x2) { // SW
                uint32_t address = registers_->read(rs1) + immS;
                bus_->writeWord(address, registers_->read(rs2));
            }
            break;
        }
        
        case 0x63: { // Branch
            uint32_t rs1Val = registers_->read(rs1);
            uint32_t rs2Val = registers_->read(rs2);
            
            bool branchTaken = false;
            switch (funct3) {
                case 0x0: branchTaken = (rs1Val == rs2Val); break; // BEQ
                case 0x1: branchTaken = (rs1Val != rs2Val); break; // BNE
                case 0x4: branchTaken = ((int32_t)rs1Val < (int32_t)rs2Val); break; // BLT
                case 0x5: branchTaken = ((int32_t)rs1Val >= (int32_t)rs2Val); break; // BGE
                case 0x6: branchTaken = (rs1Val < rs2Val); break; // BLTU
                case 0x7: branchTaken = (rs1Val >= rs2Val); break; // BGEU
            }
            
            if (branchTaken) {
                nextPC = static_cast<uint32_t>(nextPC + (immB - 4));
            }
            break;
        }
        
        case 0x6F: { // JAL
            registers_->write(rd, nextPC);
            nextPC = static_cast<uint32_t>(nextPC + (immJ - 4));
            break;
        }
        
        case 0x67: { // JALR
            registers_->write(rd, nextPC);
            nextPC = static_cast<uint32_t>((registers_->read(rs1) + immI) & ~1U);
            break;
        }
        
        case 0x37: // LUI
            registers_->write(rd, static_cast<uint32_t>(immU));
            break;
        
        case 0x17: // AUIPC
            registers_->write(rd, static_cast<uint32_t>(nextPC + (immU - 4)));
            break;
        
        case 0x73: // ECALL/EBREAK
            if (funct3 == 0 && ((instruction >> 20) & 0xFFF) == 0) {
                running = false;
            }
            break;
        
        default:
            std::cout << "未知操作码: 0x" << std::hex << opcode << std::dec << std::endl;
            running = false;
            break;
    }
    
    // x0 始终为0
    registers_->write(0, 0);
}

