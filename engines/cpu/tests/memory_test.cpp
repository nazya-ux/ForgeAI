#include "cpu/memory.hpp"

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

void test_write_and_read() {
    Memory memory;

    memory.write(100, 30);

    check(memory.read(100) == 30,
          "Write 30 at address 100 and read it back");
}

void test_independent_addresses() {
    Memory memory;

    memory.write(100, 30);
    memory.write(101, 45);

    check(memory.read(100) == 30,
          "Address 100 retains its own value");

    check(memory.read(101) == 45,
          "Address 101 retains its own value");
}

void test_overwrite() {
    Memory memory;

    memory.write(100, 30);
    memory.write(100, 50);

    check(memory.read(100) == 50,
          "Writing again replaces the previous value");
}

void test_reset() {
    Memory memory;

    memory.write(100, 30);
    memory.reset();

    check(memory.read(100) == 0,
          "Reset clears previously stored values");
}

void test_invalid_write() {
    Memory memory;

    bool exception_thrown = false;

    try {
        memory.write(256, 10);
    }
    catch (const std::out_of_range&) {
        exception_thrown = true;
    }

    check(exception_thrown,
          "Writing to address 256 throws an exception");
}

void test_invalid_read() {
    Memory memory;

    bool exception_thrown = false;

    try {
        memory.read(256);
    }
    catch (const std::out_of_range&) {
        exception_thrown = true;
    }

    check(exception_thrown,
          "Reading from address 256 throws an exception");
}

int main() {
    try {
        std::cout << "\n=== ForgeAI Memory Tests ===\n\n";

        test_write_and_read();
        test_independent_addresses();
        test_overwrite();
        test_reset();
        test_invalid_write();
        test_invalid_read();

        std::cout << "\nAll Memory tests passed!\n";
        return 0;
    }
    catch (const std::exception& error) {
        std::cerr << "\n" << error.what() << '\n';
        return 1;
    }
}