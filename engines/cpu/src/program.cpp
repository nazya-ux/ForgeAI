
#include "cpu/program.hpp"

#include <fstream>
#include <stdexcept>
#include <string>

namespace forgeai::cpu {

std::vector<Instruction> ProgramLoader::load(
    const std::string& filename
) const {

    std::ifstream file(filename);

    if (!file.is_open()) {
        throw std::runtime_error(
            "Could not open assembly file: " + filename
        );
    }

    std::vector<Instruction> instructions;

    std::string line;
    std::size_t line_number = 0;

    while (std::getline(file, line)) {

        line_number++;

        // Ignore empty lines.
        if (line.find_first_not_of(" \t\r") == std::string::npos) {
            continue;
        }

        try {
            Instruction instruction = parse_instruction(line);

            instructions.push_back(instruction);
        }
        catch (const std::exception& error) {
            throw std::runtime_error(
                "Error on line " +
                std::to_string(line_number) +
                ": " + error.what()
            );
        }
    }

    return instructions;
}

}
