
from backend.services.cpu_service import CPUService


cpu_service = CPUService()


try:
    print("\n========== CPU SERVICE TEST ==========")

    # Test 1: Start CPU.
    print("\nTest 1: Starting CPU...")

    initial_state = cpu_service.start()

    assert initial_state["pc"] == 0
    assert initial_state["halted"] is False

    print("CPU started successfully.")
    print("Initial PC:", initial_state["pc"])

    # Test 2: Retrieve CPU state.
    print("\nTest 2: Retrieving CPU state...")

    state = cpu_service.get_state()

    assert state["registers"][0] == 0

    print("CPU state retrieved successfully.")

    # Test 3: Execute one instruction.
    print("\nTest 3: Executing one instruction...")

    cpu_service.execute_command("STEP")

    updated_state = cpu_service.get_state()

    assert updated_state["pc"] == 1
    assert updated_state["registers"][1] == 10

    print("Instruction executed successfully.")
    print("Updated PC:", updated_state["pc"])
    print("R1:", updated_state["registers"][1])

    # Test 4: Stop CPU.
    print("\nTest 4: Stopping CPU...")

    stopped = cpu_service.stop()

    assert stopped is True
    assert cpu_service.cpu is None

    print("CPU stopped successfully.")

    # Test 5: Stop an already stopped CPU.
    print("\nTest 5: Testing repeated stop...")

    stopped = cpu_service.stop()

    assert stopped is False

    print("Repeated stop handled correctly.")

    print("\nCPU SERVICE TESTS PASSED!")

finally:
    cpu_service.stop()
