#include "memory.h"
#include <fstream>
#include <iostream>
#include <iomanip>
#include <string>

Memory::Memory(size_t size) : data_(size, 0) {}

uint32_t Memory::readWord(uint32_t address) const {
    if (address + 4 > data_.size()) return 0;
    
    uint32_t value = 0;
    value |= static_cast<uint32_t>(data_[address]);
    value |= static_cast<uint32_t>(data_[address + 1]) << 8;
    value |= static_cast<uint32_t>(data_[address + 2]) << 16;
    value |= static_cast<uint32_t>(data_[address + 3]) << 24;
    
    return value;
}

void Memory::writeWord(uint32_t address, uint32_t value) {
    if (address + 4 > data_.size()) return;
    
    data_[address] = static_cast<uint8_t>(value & 0xFF);
    data_[address + 1] = static_cast<uint8_t>((value >> 8) & 0xFF);
    data_[address + 2] = static_cast<uint8_t>((value >> 16) & 0xFF);
    data_[address + 3] = static_cast<uint8_t>((value >> 24) & 0xFF);
}

uint8_t Memory::readByte(uint32_t address) const {
    if (address >= data_.size()) return 0;
    return data_[address];
}

void Memory::writeByte(uint32_t address, uint8_t value) {
    if (address >= data_.size()) return;
    data_[address] = value;
}

size_t Memory::loadFromFile(const std::string& filename, uint32_t offset) {
    std::ifstream file(filename, std::ios::binary);
    if (!file) {
        std::cerr << "无法打开文件: " << filename << std::endl;
        return 0;
    }
    
    file.seekg(0, std::ios::end);
    size_t fileSize = file.tellg();
    file.seekg(0, std::ios::beg);
    
    if (offset >= data_.size()) {
        std::cerr << "偏移量超出范围" << std::endl;
        return 0;
    }
    
    size_t maxCopy = data_.size() - offset;
    size_t copySize = (fileSize < maxCopy) ? fileSize : maxCopy;
    
    file.read(reinterpret_cast<char*>(data_.data() + offset), copySize);
    
    std::cout << "已加载 " << copySize << " 字节到内存地址 0x" 
              << std::hex << offset << std::dec << std::endl;
    
    return copySize;
}

