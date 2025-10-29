#include "bus.h"
#include "memory.h"

Bus::Bus(Memory* memory) : memory_(memory) {}

uint32_t Bus::readWord(uint32_t address) const {
    return memory_->readWord(address);
}

void Bus::writeWord(uint32_t address, uint32_t value) {
    memory_->writeWord(address, value);
}

uint8_t Bus::readByte(uint32_t address) const {
    return memory_->readByte(address);
}

void Bus::writeByte(uint32_t address, uint8_t value) {
    memory_->writeByte(address, value);
}

