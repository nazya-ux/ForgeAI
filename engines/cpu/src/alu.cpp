
#include "cpu/alu.hpp"

namespace forgeai::cpu {

ALUFlags ALU::calculate_flags(
    std::uint8_t result,
    bool carry,
    bool overflow
) {
    ALUFlags flags;

    flags.zero = (result == 0);
    flags.carry = carry;
    flags.negative = ((result & 0x80) != 0);
    flags.overflow = overflow;

    return flags;
}

ALUResult ALU::execute(
    ALUOperation operation,
    std::uint8_t operand_a,
    std::uint8_t operand_b
) const {

    std::uint8_t result = 0;
    bool carry = false;
    bool overflow = false;

    switch (operation) {

        case ALUOperation::ADD: {
            std::uint16_t sum =
                static_cast<std::uint16_t>(operand_a) +
                static_cast<std::uint16_t>(operand_b);

            result = static_cast<std::uint8_t>(sum);

            carry = (sum > 0xFF);

            overflow =
                ((~(operand_a ^ operand_b) &
                  (operand_a ^ result) & 0x80) != 0);

            break;
        }

        case ALUOperation::SUB: {
            result = static_cast<std::uint8_t>(
                operand_a - operand_b
            );

            carry = (operand_a < operand_b);

            overflow =
                (((operand_a ^ operand_b) &
                  (operand_a ^ result) & 0x80) != 0);

            break;
        }

        case ALUOperation::AND:
            result = operand_a & operand_b;
            break;

        case ALUOperation::OR:
            result = operand_a | operand_b;
            break;

        case ALUOperation::XOR:
            result = operand_a ^ operand_b;
            break;

        case ALUOperation::NOT:
            result = static_cast<std::uint8_t>(~operand_a);
            break;
    }

    return {
        result,
        calculate_flags(result, carry, overflow)
    };
}

}
