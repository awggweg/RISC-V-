#include "register_file.h"
#include <iomanip>
#include <iostream>

RegisterFile::RegisterFile() {
    reset();
}

uint32_t RegisterFile::read(int index) const {
    if (index == 0) return 0; // x0 始终为0
    if (index < 0 || index >= REGISTER_COUNT) return 0;
    return registers_[index];
}

void RegisterFile::write(int index, uint32_t value) {
    if (index == 0) return; // x0 始终为0
    if (index < 0 || index >= REGISTER_COUNT) return;
    registers_[index] = value;
}

void RegisterFile::reset() {
    for (int i = 0; i < REGISTER_COUNT; ++i) {
        registers_[i] = 0;
    }
}

void RegisterFile::dump() const {
    std::cout << "\n=== 寄存器状态 ===" << std::endl;
    for (int i = 0; i < REGISTER_COUNT; ++i) {
        std::cout << "x" << std::setw(2) << std::setfill('0') << i << ": 0x"
                  << std::hex << std::setw(8) << std::setfill('0') << registers_[i];
        
        if ((i + 1) % 4 == 0) {
            std::cout << std::endl;
        } else {
            std::cout << "  ";
        }
    }
    std::cout << std::dec << std::endl;
}

