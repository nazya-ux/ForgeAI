
#pragma once

#include <cstdint>

namespace forgeai::cpu {

// The four status flags produced by the ALU.
struct ALUFlags {
    bool zero = false;
    bool carry = false;
    bool negative = false;
    bool overflow = false;
};

// The arithmetic and logical operations supported by our ALU.
enum class ALUOperation {
    ADD,
    SUB,
    AND,
    OR,
    XOR,
    NOT
};

// The result of an ALU operation.
struct ALUResult {
    std::uint8_t value;
    ALUFlags flags;
};

class ALU {
public:
    ALUResult execute(
        ALUOperation operation,
        std::uint8_t operand_a,
        std::uint8_t operand_b
    ) const;

private:
    static ALUFlags calculate_flags(
        std::uint8_t result,
        bool carry,
        bool overflow
    );
};

}
