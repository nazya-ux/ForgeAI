
#include "cpu/cpu.hpp"

#include <stdexcept>

namespace forgeai::cpu {

CPU::CPU() : halted_(false) {
}

void CPU::load_program(
    const std::vector<Instruction>& instructions
) {
    registers_.reset();
    memory_.reset();
    pc_.reset();

    program_ = instructions;
    halted_ = false;
}

void CPU::step() {

    if (halted_) {
        return;
    }

    // Check whether the PC points to a valid instruction.
    if (pc_.get() >= program_.size()) {
        throw std::runtime_error(
            "Program counter out of program bounds"
        );
    }

    // FETCH: Get the current instruction.
    const Instruction& instruction = program_[pc_.get()];

    // EXECUTE: Perform the requested operation.
    switch (instruction.opcode) {

        case Opcode::LOAD:
            registers_.write(
                instruction.destination,
                instruction.immediate
            );
            break;

        case Opcode::STORE:
            memory_.write(
                instruction.address,
                registers_.read(instruction.destination)
            );
            break;

        case Opcode::ADD: {
            ALUResult result = alu_.execute(
                ALUOperation::ADD,
                registers_.read(instruction.destination),
                registers_.read(instruction.source)
            );

            registers_.write(
                instruction.destination,
                result.value
            );
            break;
        }

        case Opcode::SUB: {
            ALUResult result = alu_.execute(
                ALUOperation::SUB,
                registers_.read(instruction.destination),
                registers_.read(instruction.source)
            );

            registers_.write(
                instruction.destination,
                result.value
            );
            break;
        }

        case Opcode::AND:
        case Opcode::OR:
        case Opcode::XOR: {

            ALUOperation operation;

            if (instruction.opcode == Opcode::AND) {
                operation = ALUOperation::AND;
            }
            else if (instruction.opcode == Opcode::OR) {
                operation = ALUOperation::OR;
            }
            else {
                operation = ALUOperation::XOR;
            }

            ALUResult result = alu_.execute(
                operation,
                registers_.read(instruction.destination),
                registers_.read(instruction.source)
            );

            registers_.write(
                instruction.destination,
                result.value
            );
            break;
        }

        case Opcode::NOT: {
            ALUResult result = alu_.execute(
                ALUOperation::NOT,
                registers_.read(instruction.destination),
                0
            );

            registers_.write(
                instruction.destination,
                result.value
            );
            break;
        }

        case Opcode::HALT:
            halted_ = true;
            break;
    }

    // UPDATE: Move to the next instruction.
    if (!halted_) {
        pc_.advance();
    }
}

void CPU::run() {
    while (!halted_) {
        step();
    }
}

RegisterBank& CPU::registers() {
    return registers_;
}

Memory& CPU::memory() {
    return memory_;
}

const ProgramCounter& CPU::program_counter() const {
    return pc_;
}

bool CPU::is_halted() const {
    return halted_;
}

}
