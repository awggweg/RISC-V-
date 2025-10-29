#include "memory.h"
#include "bus.h"
#include "register_file.h"
#include "cpu.h"
#include <iostream>
#include <string>
#include <iomanip>

int main(int argc, char* argv[]) {
    if (argc < 2) {
        std::cerr << "用法: " << argv[0] << " <程序文件>" << std::endl;
        std::cerr << "示例: " << argv[0] << " program.bin" << std::endl;
        return 1;
    }
    
    std::string filename = argv[1];
    
    // 创建模拟器组件
    Memory memory(64 * 1024);  // 64KB内存
    Bus bus(&memory);
    RegisterFile registers;
    CPU cpu(&bus, &registers);
    
    // 加载程序
    size_t loaded = cpu.loadProgram(filename, 0);
    if (loaded == 0) {
        std::cerr << "程序加载失败" << std::endl;
        return 1;
    }
    
    std::cout << "\n========== RISC-V 模拟器 ==========" << std::endl;
    std::cout << "已加载程序: " << filename << std::endl;
    std::cout << "程序大小: " << loaded << " 字节" << std::endl;
    std::cout << "===================================\n" << std::endl;
    
    // 选择运行模式
    std::cout << "请选择运行模式:" << std::endl;
    std::cout << "1. 连续运行（全速执行）" << std::endl;
    std::cout << "2. 单步执行（逐条指令）" << std::endl;
    std::cout << "请输入选项 (1/2): ";
    
    int choice;
    std::cin >> choice;
    
    if (choice == 2) {
        // 单步执行模式
        std::cout << "\n进入单步执行模式，按Enter继续，输入'q'退出" << std::endl;
        
        size_t stepCount = 0;
        while (cpu.step(true)) {
            stepCount++;
            std::cout << "\n按Enter继续，输入'q'退出: ";
            
            std::string input;
            std::cin.ignore();
            std::getline(std::cin, input);
            
            if (input == "q" || input == "Q") {
                std::cout << "执行中断" << std::endl;
                break;
            }
        }
        
        std::cout << "\n共执行了 " << stepCount << " 条指令" << std::endl;
    } else {
        // 连续运行模式
        std::cout << "\n进入连续运行模式..." << std::endl;
        cpu.run(0, true);
    }
    
    return 0;
}

