#pragma once
#include "memory.h"

class Bus {
public:
    explicit Bus(Memory* memory);
    
    uint32_t readWord(uint32_t address) const;
    void writeWord(uint32_t address, uint32_t value);
    
    uint8_t readByte(uint32_t address) const;
    void writeByte(uint32_t address, uint8_t value);
    
    Memory* getMemory() { return memory_; }

private:
    Memory* memory_;
};

