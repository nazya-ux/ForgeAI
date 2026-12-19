
#include "cpu/alu.hpp"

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

void test_addition() {
    ALU alu;

    ALUResult result = alu.execute(
        ALUOperation::ADD, 10, 20
    );

    check(result.value == 30, "10 + 20 = 30");
    check(!result.flags.carry, "No carry for 10 + 20");
    check(!result.flags.zero, "Result is not zero");
    check(!result.flags.overflow, "No signed overflow");
}

void test_carry() {
    ALU alu;

    ALUResult result = alu.execute(
        ALUOperation::ADD, 200, 100
    );

    check(result.value == 44, "200 + 100 wraps to 44");
    check(result.flags.carry, "Carry detected for 200 + 100");
    check(!result.flags.overflow, "No signed overflow for 200 + 100");
}

void test_signed_overflow() {
    ALU alu;

    ALUResult result = alu.execute(
        ALUOperation::ADD, 100, 50
    );

    check(result.value == 150, "100 + 50 produces 150");
    check(result.flags.overflow, "Signed overflow detected");
    check(!result.flags.carry, "No unsigned carry");
    check(result.flags.negative, "Most significant bit is set");
}

void test_subtraction() {
    ALU alu;

    ALUResult result = alu.execute(
        ALUOperation::SUB, 20, 10
    );

    check(result.value == 10, "20 - 10 = 10");
    check(!result.flags.carry, "No borrow for 20 - 10");
    check(!result.flags.overflow, "No signed overflow");
}

void test_subtraction_borrow() {
    ALU alu;

    ALUResult result = alu.execute(
        ALUOperation::SUB, 5, 10
    );

    check(result.value == 251, "5 - 10 wraps to 251");
    check(result.flags.carry, "Borrow detected for 5 - 10");
}

void test_zero_flag() {
    ALU alu;

    ALUResult result = alu.execute(
        ALUOperation::SUB, 50, 50
    );

    check(result.value == 0, "50 - 50 = 0");
    check(result.flags.zero, "Zero flag is set");
}

void test_bitwise_operations() {
    ALU alu;

    ALUResult and_result = alu.execute(
        ALUOperation::AND, 12, 10
    );

    check(and_result.value == 8, "12 AND 10 = 8");

    ALUResult or_result = alu.execute(
        ALUOperation::OR, 12, 10
    );

    check(or_result.value == 14, "12 OR 10 = 14");

    ALUResult xor_result = alu.execute(
        ALUOperation::XOR, 12, 10
    );

    check(xor_result.value == 6, "12 XOR 10 = 6");

    ALUResult not_result = alu.execute(
        ALUOperation::NOT, 0, 0
    );

    check(not_result.value == 255, "NOT 0 = 255");
}

int main() {
    try {
        std::cout << "\n=== ForgeAI ALU Tests ===\n\n";

        test_addition();
        test_carry();
        test_signed_overflow();
        test_subtraction();
        test_subtraction_borrow();
        test_zero_flag();
        test_bitwise_operations();

        std::cout << "\nAll ALU tests passed!\n";
        return 0;
    }
    catch (const std::exception& error) {
        std::cerr << "\n" << error.what() << '\n';
        return 1;
    }
}
