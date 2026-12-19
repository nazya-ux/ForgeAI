#pragma once
#include <cstdint>
#include <string>

#include <cstdint>

namespace forgeai::cpu {

enum class Opcode {
    LOAD,
    STORE,
    ADD,
    SUB,
    AND,
    OR,
    XOR,
    NOT,
    HALT
};

struct Instruction {
    Opcode opcode;

    std::uint8_t destination;
    std::uint8_t source;

    std::uint8_t immediate;
    std::uint16_t address;
};

Instruction parse_instruction(const std::string& line);
}