
#pragma once

#include "cpu/instruction.hpp"

#include <string>
#include <vector>

namespace forgeai::cpu {

class ProgramLoader {
public:

    std::vector<Instruction> load(
        const std::string& filename
    ) const;

};

}
