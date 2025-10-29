#pragma once
#include <cstdint>
#include <vector>

class Memory {
public:
    explicit Memory(size_t size);
    
    uint32_t readWord(uint32_t address) const;
    void writeWord(uint32_t address, uint32_t value);
    
    uint8_t readByte(uint32_t address) const;
    void writeByte(uint32_t address, uint8_t value);
    
    size_t loadFromFile(const std::string& filename, uint32_t offset = 0);
    
    const std::vector<uint8_t>& getData() const { return data_; }
    size_t getSize() const { return data_.size(); }

private:
    std::vector<uint8_t> data_;
};

