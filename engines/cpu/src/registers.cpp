
#include "cpu/registers.hpp"

#include <stdexcept>

namespace forgeai::cpu {

RegisterBank::RegisterBank() {
    reset();
}

void RegisterBank::write(std::size_t index, std::uint8_t value) {
    if (index >= REGISTER_COUNT) {
        throw std::out_of_range("Invalid register index");
    }

    registers_[index] = value;
}

std::uint8_t RegisterBank::read(std::size_t index) const {
    if (index >= REGISTER_COUNT) {
        throw std::out_of_range("Invalid register index");
    }

    return registers_[index];
}

void RegisterBank::reset() {
    registers_.fill(0);
}

}
