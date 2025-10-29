#pragma once
#include <cstdint>
#include <iomanip>
#include <iostream>

class RegisterFile {
public:
    RegisterFile();
    
    uint32_t read(int index) const;
    void write(int index, uint32_t value);
    
    void dump() const;
    void reset();

private:
    static const int REGISTER_COUNT = 32;
    uint32_t registers_[REGISTER_COUNT];
};

