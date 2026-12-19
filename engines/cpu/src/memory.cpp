#include "cpu/memory.hpp"

#include <stdexcept>

namespace forgeai::cpu {

Memory::Memory() {
    reset();
}

void Memory::write(std::uint16_t address, std::uint8_t value) {
    if (address >= MEMORY_SIZE) {
        throw std::out_of_range("Invalid memory address");
    }

    memory_[address] = value;
}

std::uint8_t Memory::read(std::uint16_t address) const {
    if (address >= MEMORY_SIZE) {
        throw std::out_of_range("Invalid memory address");
    }

    return memory_[address];
}

void Memory::reset() {
    memory_.fill(0);
}

}