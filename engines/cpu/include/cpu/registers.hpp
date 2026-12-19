
#pragma once

#include <array>
#include <cstdint>

namespace forgeai::cpu {

class RegisterBank {
public:
    static constexpr std::size_t REGISTER_COUNT = 8;

    RegisterBank();

    void write(std::size_t index, std::uint8_t value);

    std::uint8_t read(std::size_t index) const;

    void reset();

private:
    std::array<std::uint8_t, REGISTER_COUNT> registers_;
};

}
