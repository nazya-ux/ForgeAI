
#include "cpu/program.hpp"

#include <iostream>
#include <stdexcept>

using namespace forgeai::cpu;

int main() {
    try {
        ProgramLoader loader;

        auto instructions = loader.load(
            "programs/first_program.asm"
        );

        if (instructions.size() != 5) {
            throw std::runtime_error(
                "Expected 5 instructions"
            );
        }

        std::cout << "[PASS] Program loaded successfully\n";
        std::cout << "[PASS] Instruction count: "
                  << instructions.size() << '\n';

        return 0;
    }
    catch (const std::exception& error) {
        std::cerr << "[FAIL] " << error.what() << '\n';
        return 1;
    }
}
