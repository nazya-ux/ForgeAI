
#include "cpu/cpu.hpp"
#include "cpu/program.hpp"

#include <iostream>
#include <string>
#include <vector>
#include <stdexcept>

namespace {

std::string format_instruction(
    const forgeai::cpu::Instruction& instruction
) {

    using forgeai::cpu::Opcode;

    switch (instruction.opcode) {

        case Opcode::LOAD:
            return "LOAD R" +
                std::to_string(instruction.destination) +
                ", " +
                std::to_string(instruction.immediate);

        case Opcode::STORE:
            return "STORE R" +
                std::to_string(instruction.destination) +
                ", " +
                std::to_string(instruction.address);

        case Opcode::ADD:
            return "ADD R" +
                std::to_string(instruction.destination) +
                ", R" +
                std::to_string(instruction.source);

        case Opcode::SUB:
            return "SUB R" +
                std::to_string(instruction.destination) +
                ", R" +
                std::to_string(instruction.source);

        case Opcode::AND:
            return "AND R" +
                std::to_string(instruction.destination) +
                ", R" +
                std::to_string(instruction.source);

        case Opcode::OR:
            return "OR R" +
                std::to_string(instruction.destination) +
                ", R" +
                std::to_string(instruction.source);

        case Opcode::XOR:
            return "XOR R" +
                std::to_string(instruction.destination) +
                ", R" +
                std::to_string(instruction.source);

        case Opcode::NOT:
            return "NOT R" +
                std::to_string(instruction.destination);

        case Opcode::HALT:
            return "HALT";
    }

    return "UNKNOWN";
}


std::string escape_json(const std::string& value) {

    std::string result;

    for (char character : value) {

        switch (character) {

            case '"':
                result += "\\\"";
                break;

            case '\\':
                result += "\\\\";
                break;

            case '\n':
                result += "\\n";
                break;

            case '\r':
                result += "\\r";
                break;

            case '\t':
                result += "\\t";
                break;

            default:
                result += character;
                break;
        }
    }

    return result;
}


void record_execution(
    forgeai::cpu::CPU& cpu,
    const forgeai::cpu::Instruction& instruction,
    std::size_t instruction_number,
    std::vector<std::string>& execution_trace
) {

    using forgeai::cpu::Opcode;

    std::size_t pc_before =
        cpu.program_counter().get();

    std::vector<int> registers_before;

    for (std::size_t i = 0; i < 8; ++i) {

        registers_before.push_back(
            cpu.registers().read(i)
        );
    }

    int memory_before = 0;

    if (instruction.opcode == Opcode::STORE) {

        memory_before =
            cpu.memory().read(instruction.address);
    }

    std::string instruction_text =
        format_instruction(instruction);

    cpu.step();

    std::size_t pc_after =
        cpu.program_counter().get();

    std::string change;

    switch (instruction.opcode) {

        case Opcode::LOAD:
        case Opcode::ADD:
        case Opcode::SUB:
        case Opcode::AND:
        case Opcode::OR:
        case Opcode::XOR:
        case Opcode::NOT: {

            int old_value =
                registers_before[instruction.destination];

            int new_value =
                cpu.registers().read(
                    instruction.destination
                );

            change =
                "R" +
                std::to_string(instruction.destination) +
                ": " +
                std::to_string(old_value) +
                " -> " +
                std::to_string(new_value);

            break;
        }

        case Opcode::STORE: {

            int new_value =
                cpu.memory().read(instruction.address);

            change =
                "RAM[" +
                std::to_string(instruction.address) +
                "]: " +
                std::to_string(memory_before) +
                " -> " +
                std::to_string(new_value);

            break;
        }

        case Opcode::HALT:

            change = "CPU halted";
            break;
    }

    std::string trace_entry =
        std::to_string(instruction_number) +
        " | " +
        instruction_text +
        " | " +
        change +
        " | PC: " +
        std::to_string(pc_before) +
        " -> " +
        std::to_string(pc_after);

    execution_trace.push_back(trace_entry);
}


void print_state(
    forgeai::cpu::CPU& cpu,
    bool running,
    const std::vector<std::string>& execution_trace,
    const std::vector<forgeai::cpu::Instruction>& instructions
) {

    std::cout << "{";

    std::cout << "\"running\":"
              << (running ? "true" : "false")
              << ",";

    std::cout << "\"halted\":"
              << (cpu.is_halted() ? "true" : "false")
              << ",";

    std::size_t pc =
        cpu.program_counter().get();

    std::cout << "\"pc\":"
              << pc
              << ",";

    std::cout << "\"current_instruction\":";

    if (!cpu.is_halted() && pc < instructions.size()) {

        std::cout << "\""
                  << escape_json(
                         format_instruction(instructions[pc])
                     )
                  << "\"";

    } else {

        std::cout << "null";

    }

    std::cout << ",";

    std::cout << "\"registers\":[";

    for (std::size_t i = 0; i < 8; ++i) {

        std::cout << static_cast<int>(
            cpu.registers().read(i)
        );

        if (i < 7) {
            std::cout << ",";
        }
    }

    std::cout << "],";

    std::cout << "\"memory\":[";

    for (
        std::size_t i = 0;
        i < forgeai::cpu::Memory::MEMORY_SIZE;
        ++i
    ) {

        std::cout << static_cast<int>(
            cpu.memory().read(i)
        );

        if (
            i + 1 <
            forgeai::cpu::Memory::MEMORY_SIZE
        ) {
            std::cout << ",";
        }
    }

    std::cout << "],";

    std::cout << "\"execution_trace\":[";

    for (
        std::size_t i = 0;
        i < execution_trace.size();
        ++i
    ) {

        std::cout << "\""
                  << escape_json(execution_trace[i])
                  << "\"";

        if (i + 1 < execution_trace.size()) {
            std::cout << ",";
        }
    }

    std::cout << "]";

    std::cout << "}" << std::endl;
}

}


int main(int argc, char* argv[]) {

    try {

        std::string program_path =
            "programs/first_program.asm";

        if (argc > 1) {
            program_path = argv[1];
        }

        forgeai::cpu::ProgramLoader loader;

        std::vector<forgeai::cpu::Instruction> instructions =
            loader.load(program_path);

        forgeai::cpu::CPU cpu;

        cpu.load_program(instructions);

        bool running = false;

        std::vector<std::string> execution_trace;

        std::size_t instruction_count = 0;


        auto execute_and_record = [&]() {

            std::size_t current_pc =
                cpu.program_counter().get();

            if (current_pc >= instructions.size()) {

                cpu.step();

                return;
            }

            instruction_count++;

            record_execution(
                cpu,
                instructions[current_pc],
                instruction_count,
                execution_trace
            );
        };


        print_state(
            cpu,
            running,
            execution_trace,
            instructions
        );


        std::string command;

        while (std::getline(std::cin, command)) {

            if (command == "QUIT") {
                break;
            }

            else if (command == "RESUME") {

                running = true;
            }

            else if (command == "PAUSE") {

                running = false;
            }

            else if (command == "STEP") {

                running = false;

                if (!cpu.is_halted()) {
                    execute_and_record();
                }
            }

            else if (command == "TICK") {

                if (running && !cpu.is_halted()) {

                    execute_and_record();

                    if (cpu.is_halted()) {
                        running = false;
                    }
                }
            }

            else {

                std::cout
                    << "{\"error\":\"Unknown command\"}"
                    << std::endl;

                continue;
            }


            print_state(
                cpu,
                running,
                execution_trace,
                instructions
            );
        }

    }

    catch (const std::exception& error) {

        std::cerr
            << "CPU Error: "
            << error.what()
            << std::endl;

        return 1;
    }

    return 0;
}
