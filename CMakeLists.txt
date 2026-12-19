
cmake_minimum_required(VERSION 3.20)

project(ForgeAI
    VERSION 0.1.0
    LANGUAGES CXX
)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

add_library(forgeai_cpu
    engines/cpu/src/registers.cpp
    engines/cpu/src/alu.cpp
    engines/cpu/src/memory.cpp
    engines/cpu/src/program_counter.cpp
    engines/cpu/src/instruction.cpp
    engines/cpu/src/program.cpp
    engines/cpu/src/cpu.cpp
)

target_include_directories(forgeai_cpu
    PUBLIC
        engines/cpu/include
)

target_compile_options(forgeai_cpu
    PRIVATE
        -Wall
        -Wextra
        -Wpedantic
)

# Enable automated testing
enable_testing()

# Register Bank test executable
add_executable(register_tests
    engines/cpu/tests/registers_test.cpp
)

# Link the CPU library
target_link_libraries(register_tests
    PRIVATE forgeai_cpu
)

# Register the test with CTest
add_test(
    NAME RegisterBankTests
    COMMAND register_tests
)
# ALU test executable
add_executable(alu_tests
    engines/cpu/tests/alu_test.cpp
)

target_link_libraries(alu_tests
    PRIVATE forgeai_cpu
)

add_test(
    NAME ALUTests
    COMMAND alu_tests
)
add_executable(memory_tests
    engines/cpu/tests/memory_test.cpp
)

target_link_libraries(memory_tests
    PRIVATE forgeai_cpu
)

add_test(
    NAME MemoryTests
    COMMAND memory_tests
)
add_executable(program_counter_tests
    engines/cpu/tests/program_counter_test.cpp
)

target_link_libraries(program_counter_tests
    PRIVATE forgeai_cpu
)

add_test(
    NAME ProgramCounterTests
    COMMAND program_counter_tests
)
add_executable(instruction_tests
    engines/cpu/tests/instruction_test.cpp
)

target_link_libraries(instruction_tests
    PRIVATE forgeai_cpu
)

add_test(
    NAME InstructionParserTests
    COMMAND instruction_tests
)
add_executable(program_tests
    engines/cpu/tests/program_test.cpp
)

target_link_libraries(program_tests
    PRIVATE forgeai_cpu
)

add_test(
    NAME ProgramLoaderTests
    COMMAND program_tests
)

set_tests_properties(
    ProgramLoaderTests
    PROPERTIES WORKING_DIRECTORY "${CMAKE_SOURCE_DIR}"
)

# CPU command bridge executable
add_executable(cpu_bridge
    engines/cpu/src/main.cpp
)

target_link_libraries(cpu_bridge
    PRIVATE forgeai_cpu
)
