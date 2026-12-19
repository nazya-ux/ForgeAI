
#pragma once

#include <array>
#include <cstddef>
#include <cstdint>

namespace forgeai::cpu {

class Memory {
public:
    static constexpr std::size_t MEMORY_SIZE = 256;

    Memory();

    void write(std::uint16_t address, std::uint8_t value);

    std::uint8_t read(std::uint16_t address) const;

    void reset();

private:
    std::array<std::uint8_t, MEMORY_SIZE> memory_;
};

}
