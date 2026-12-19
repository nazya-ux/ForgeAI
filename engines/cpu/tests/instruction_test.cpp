
#include "cpu/instruction.hpp"

#include <iostream>
#include <stdexcept>
#include <string>

using namespace forgeai::cpu;

void check(bool condition, const std::string& message) {
    if (!condition) {
        throw std::runtime_error("FAILED: " + message);
    }

    std::cout << "[PASS] " << message << '\n';
}

void test_load() {
    Instruction instruction = parse_instruction("LOAD R5, 200");

    check(instruction.opcode == Opcode::LOAD, "LOAD opcode");
    check(instruction.destination == 5, "LOAD destination");
    check(instruction.immediate == 200, "LOAD immediate value");
}

void test_add() {
    Instruction instruction = parse_instruction("ADD R1, R2");

    check(instruction.opcode == Opcode::ADD, "ADD opcode");
    check(instruction.destination == 1, "ADD destination");
    check(instruction.source == 2, "ADD source");
}

void test_halt() {
    Instruction instruction = parse_instruction("HALT");

    check(instruction.opcode == Opcode::HALT, "HALT opcode");
}

void test_invalid_register() {
    bool exception_thrown = false;

    try {
        parse_instruction("LOAD R9, 20");
    }
    catch (const std::invalid_argument&) {
        exception_thrown = true;
    }

    check(exception_thrown, "Invalid register rejected");
}

int main() {
    try {
        std::cout << "\n=== ForgeAI Instruction Parser Tests ===\n\n";

        test_load();
        test_add();
        test_halt();
        test_invalid_register();

        std::cout << "\nAll instruction parser tests passed!\n";

        return 0;
    }
    catch (const std::exception& error) {
        std::cerr << '\n' << error.what() << '\n';
        return 1;
    }
}
