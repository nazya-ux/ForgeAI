#include "cpu/program_counter.hpp"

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

void test_initial_value() {
    ProgramCounter pc;

    check(pc.get() == 0, "PC initially starts at zero");
}

void test_set_and_get() {
    ProgramCounter pc;

    pc.set(10);

    check(pc.get() == 10, "PC stores address 10");
}

void test_advance() {
    ProgramCounter pc;

    pc.set(10);
    pc.advance();

    check(pc.get() == 11, "PC advances from 10 to 11");
}

void test_reset() {
    ProgramCounter pc;

    pc.set(50);
    pc.reset();

    check(pc.get() == 0, "PC resets to zero");
}

int main() {
    try {
        std::cout << "\n=== ForgeAI Program Counter Tests ===\n\n";

        test_initial_value();
        test_set_and_get();
        test_advance();
        test_reset();

        std::cout << "\nAll Program Counter tests passed!\n";
        return 0;
    }
    catch (const std::exception& error) {
        std::cerr << "\n" << error.what() << '\n';
        return 1;
    }
}