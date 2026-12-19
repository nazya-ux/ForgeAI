
#include "cpu/instruction.hpp"

#include <sstream>
#include <string>
#include <stdexcept>
#include <vector>
#include <cctype>
#include "cpu/registers.hpp"

namespace forgeai::cpu {

// Convert text such as "R3" into register index 3.
static std::uint8_t parse_register(const std::string& text) {

    if (text.size() < 2 || text[0] != 'R') {
        throw std::invalid_argument("Invalid register: " + text);
    }

    std::string number_text = text.substr(1);

    std::size_t position = 0;
    unsigned long number = std::stoul(number_text, &position);

    if (position != number_text.size() || number >= RegisterBank::REGISTER_COUNT) {
        throw std::invalid_argument("Register out of range: " + text);
    }

    return static_cast<std::uint8_t>(number);
}

// Convert numeric text into an 8-bit value.
static std::uint8_t parse_value(const std::string& text) {

    std::size_t position = 0;
    unsigned long number = std::stoul(text, &position);

    if (position != text.size() || number > 255) {
        throw std::invalid_argument("Invalid 8-bit value: " + text);
    }

    return static_cast<std::uint8_t>(number);
}

Instruction parse_instruction(const std::string& line) {

    // Replace commas with spaces so operands can be read easily.
    std::string cleaned_line = line;

    for (char& character : cleaned_line) {
        if (character == ',') {
            character = ' ';
        }
    }

    std::istringstream stream(cleaned_line);

    std::string opcode_text;
    stream >> opcode_text;

    if (opcode_text.empty()) {
        throw std::invalid_argument("Empty instruction");
    }

    Instruction instruction{};

    // Identify the opcode.
    if (opcode_text == "LOAD") {
        instruction.opcode = Opcode::LOAD;
    }
    else if (opcode_text == "STORE") {
        instruction.opcode = Opcode::STORE;
    }
    else if (opcode_text == "ADD") {
        instruction.opcode = Opcode::ADD;
    }
    else if (opcode_text == "SUB") {
        instruction.opcode = Opcode::SUB;
    }
    else if (opcode_text == "AND") {
        instruction.opcode = Opcode::AND;
    }
    else if (opcode_text == "OR") {
        instruction.opcode = Opcode::OR;
    }
    else if (opcode_text == "XOR") {
        instruction.opcode = Opcode::XOR;
    }
    else if (opcode_text == "NOT") {
        instruction.opcode = Opcode::NOT;
    }
    else if (opcode_text == "HALT") {
        instruction.opcode = Opcode::HALT;
    }
    else {
        throw std::invalid_argument("Unknown instruction: " + opcode_text);
    }

    // Read the remaining operands.
    std::vector<std::string> operands;
    std::string operand;

    while (stream >> operand) {
        operands.push_back(operand);
    }

    // Interpret operands according to the instruction.
    switch (instruction.opcode) {

        case Opcode::LOAD:
            if (operands.size() != 2) {
                throw std::invalid_argument("LOAD requires a register and a value");
            }

            instruction.destination = parse_register(operands[0]);
            instruction.immediate = parse_value(operands[1]);
            break;

        case Opcode::STORE:
            if (operands.size() != 2) {
                throw std::invalid_argument("STORE requires a register and an address");
            }

            instruction.destination = parse_register(operands[0]);
            instruction.address = parse_value(operands[1]);
            break;

        case Opcode::ADD:
        case Opcode::SUB:
        case Opcode::AND:
        case Opcode::OR:
        case Opcode::XOR:
            if (operands.size() != 2) {
                throw std::invalid_argument("Arithmetic/logical instruction requires two registers");
            }

            instruction.destination = parse_register(operands[0]);
            instruction.source = parse_register(operands[1]);
            break;

        case Opcode::NOT:
            if (operands.size() != 1) {
                throw std::invalid_argument("NOT requires one register");
            }

            instruction.destination = parse_register(operands[0]);
            break;

        case Opcode::HALT:
            if (!operands.empty()) {
                throw std::invalid_argument("HALT does not accept operands");
            }
            break;
    }

    return instruction;
}

}
