
from engines.controller.cpu_bridge import CPUBridge


cpu = CPUBridge()

try:

    print("\nInitial CPU state:")
    print(cpu.state)

    # Test initial CPU status.
    assert cpu.is_running is False
    assert cpu.is_halted is False
    assert cpu.pc == 0
    assert cpu.current_instruction == "LOAD R1, 10"

    print("\nExecuting first instruction:")
    state = cpu.send_command("STEP")
    print(state)

    assert state["registers"][1] == 10
    assert cpu.pc == 1
    assert cpu.current_instruction == "LOAD R2, 20"

    print("\nExecuting second instruction:")
    state = cpu.send_command("STEP")
    print(state)

    assert state["registers"][2] == 20
    assert cpu.pc == 2
    assert cpu.current_instruction == "ADD R1, R2"

    print("\nExecuting third instruction:")
    state = cpu.send_command("STEP")
    print(state)

    assert state["registers"][1] == 30
    assert cpu.pc == 3
    assert cpu.current_instruction == "STORE R1, 100"

    print("\nExecuting fourth instruction:")
    state = cpu.send_command("STEP")
    print(state)

    assert state["memory"][100] == 30
    assert cpu.pc == 4
    assert cpu.current_instruction == "HALT"

    print("\nExecuting HALT:")
    state = cpu.send_command("STEP")
    print(state)

    assert cpu.is_running is False
    assert cpu.is_halted is True
    assert cpu.current_instruction is None

    print("\nRegister inspection:")
    print(cpu.registers)

    assert len(cpu.registers) == 8
    assert cpu.registers[1] == 30
    assert cpu.registers[2] == 20

    print("\nMemory inspection:")
    print("RAM[100]:", cpu.memory[100])

    assert len(cpu.memory) == 256
    assert cpu.memory[100] == 30

    print("\nExecution trace:")

    for entry in cpu.execution_trace:
        print(entry)

    assert len(cpu.execution_trace) == 5

    print("\nComplete CPU snapshot:")

    snapshot = cpu.get_snapshot()

    print(snapshot)

    assert snapshot["running"] is False
    assert snapshot["halted"] is True
    assert snapshot["pc"] == 4
    assert snapshot["current_instruction"] is None
    assert len(snapshot["registers"]) == 8
    assert len(snapshot["memory"]) == 256
    assert len(snapshot["execution_trace"]) == 5


    print("\nAll CPU inspection tests passed!")

finally:
    cpu.close()
