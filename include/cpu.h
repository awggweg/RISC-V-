#pragma once
#include "bus.h"
#include "register_file.h"
#include <cstdint>
#include <string>

class CPU {
public:
    CPU(Bus* bus, RegisterFile* registers);
    
    size_t loadProgram(const std::string& filename, uint32_t offset = 0);
    void run(size_t maxSteps = 0, bool verbose = true);
    bool step(bool verbose = true);
    
    uint32_t getPC() const { return pc_; }
    void reset();
    
    Bus* getBus() { return bus_; }

private:
    void executeInstruction(uint32_t instruction, uint32_t& nextPC, bool& running);
    
    Bus* bus_;
    RegisterFile* registers_;
    uint32_t pc_;
    size_t programSize_;
    bool running_;
};

