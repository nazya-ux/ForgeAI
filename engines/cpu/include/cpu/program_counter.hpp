#pragma once

#include <cstdint>

namespace forgeai::cpu {

class ProgramCounter {
public:
    ProgramCounter();

    std::uint16_t get() const;

    void set(std::uint16_t address);

    void advance();

    void reset();

private:
    std::uint16_t address_;
};

}