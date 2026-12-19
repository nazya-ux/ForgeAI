
#pragma once

#include "cpu/registers.hpp"
#include "cpu/alu.hpp"
#include "cpu/memory.hpp"
#include "cpu/program_counter.hpp"
#include "cpu/program.hpp"

#include <vector>

namespace forgeai::cpu {

class CPU {
public:

    CPU();

    void load_program(
        const std::vector<Instruction>& instructions
    );

    void step();

    void run();

    RegisterBank& registers();
    Memory& memory();

    const ProgramCounter& program_counter() const;

    bool is_halted() const;

private:

    RegisterBank registers_;
    ALU alu_;
    Memory memory_;
    ProgramCounter pc_;

    std::vector<Instruction> program_;

    bool halted_;

};

}
