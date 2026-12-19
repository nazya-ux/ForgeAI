
#include "cpu/registers.hpp"

#include <iostream>
#include <stdexcept>
#include <string>

using forgeai::cpu::RegisterBank;

void check(bool condition, const std::string& message) {
    if (!condition) {
        throw std::runtime_error("FAILED: " + message);
    }

    std::cout << "[PASS] " << message << '\n';
}

void test_initial_state() {
    RegisterBank registers;

    for (std::size_t i = 0; i < RegisterBank::REGISTER_COUNT; ++i) {
        check(registers.read(i) == 0,
              "Register initializes to zero");
    }
}

void test_write_and_read() {
    RegisterBank registers;

    registers.write(1, 10);
    registers.write(2, 20);

    check(registers.read(1) == 10, "R1 stores 10");
    check(registers.read(2) == 20, "R2 stores 20");
}

void test_reset() {
    RegisterBank registers;

    registers.write(1, 100);
    registers.write(2, 200);

    registers.reset();

    check(registers.read(1) == 0, "Reset clears R1");
    check(registers.read(2) == 0, "Reset clears R2");
}

void test_invalid_access() {
    RegisterBank registers;

    bool exception_caught = false;

    try {
        registers.write(8, 10);
    }
    catch (const std::out_of_range&) {
        exception_caught = true;
    }

    check(exception_caught, "Invalid register write is rejected");

    exception_caught = false;

    try {
        registers.read(8);
    }
    catch (const std::out_of_range&) {
        exception_caught = true;
    }

    check(exception_caught, "Invalid register read is rejected");
}

int main() {
    try {
        std::cout << "\n=== ForgeAI Register Bank Tests ===\n\n";

        test_initial_state();
        test_write_and_read();
        test_reset();
        test_invalid_access();

        std::cout << "\nAll tests passed!\n";
        return 0;
    }
    catch (const std::exception& error) {
        std::cerr << "\n" << error.what() << '\n';
        return 1;
    }
}
