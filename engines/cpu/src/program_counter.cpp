#include "cpu/program_counter.hpp"

namespace forgeai::cpu {

ProgramCounter::ProgramCounter() {
    reset();
}

std::uint16_t ProgramCounter::get() const {
    return address_;
}

void ProgramCounter::set(std::uint16_t address) {
    address_ = address;
}

void ProgramCounter::advance() {
    address_++;
}

void ProgramCounter::reset() {
    address_ = 0;
}

}