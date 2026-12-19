
from engines.controller.cpu_bridge import CPUBridge
from engines.controller.state_inspector import StateInspector


cpu = CPUBridge()
inspector = StateInspector()

try:

    print("\nEstablishing initial CPU snapshot...")

    initial_snapshot = cpu.get_snapshot()

    changes = inspector.inspect(initial_snapshot)

    assert changes == []

    print("Initial snapshot established.")

    print("\nExecuting first instruction...")

    cpu.send_command("STEP")

    current_snapshot = cpu.get_snapshot()

    changes = inspector.inspect(current_snapshot)

    print("\nDetected CPU changes:")

    for change in changes:
        print(change)

    assert any(
        change["component"] == "R1"
        and change["after"] == 10
        for change in changes
    )

    assert any(
        change["component"] == "PC"
        and change["after"] == 1
        for change in changes
    )

    print("\nExecuting remaining instructions...")

    for _ in range(4):
        cpu.send_command("STEP")

        current_snapshot = cpu.get_snapshot()

        changes = inspector.inspect(current_snapshot)

        print("\nDetected changes:")

        for change in changes:
            print(change)

    assert cpu.is_halted is True

    print("\nActual CPU integration test passed!")

finally:
    cpu.close()
