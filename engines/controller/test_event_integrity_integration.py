
from engines.controller.cpu_bridge import CPUBridge
from engines.controller.state_monitor import StateMonitor
from engines.controller.event_integrity_checker import EventIntegrityChecker


cpu = CPUBridge()
monitor = StateMonitor()
checker = EventIntegrityChecker()


try:
    print("\n========== CPU INITIALIZATION ==========")

    # Capture the original CPU state.
    initial_snapshot = cpu.get_snapshot()

    # Establish the baseline for StateInspector.
    initial_events = monitor.monitor(initial_snapshot)

    assert initial_events == []

    print("CPU connected.")
    print("Initial snapshot recorded.")

    print("\n========== CPU EXECUTION ==========")

    # Execute the five assembly instructions.
    for step in range(5):

        cpu.send_command("STEP")

        snapshot = cpu.get_snapshot()
        events = monitor.monitor(snapshot)

        print(f"Execution step {step + 1}: {len(events)} events recorded.")

    assert cpu.is_halted is True

    print("\nCPU execution completed.")

    print("\n========== EVENT INTEGRITY CHECK ==========")

    # Retrieve the complete event history.
    event_history = monitor.logger.event_history

    print("Total recorded events:", len(event_history))

    # Check consistency against the initial CPU snapshot.
    result = checker.check(
        event_history,
        initial_snapshot
    )

    assert result["valid"] is True
    assert result["errors"] == []

    print("Event history is internally consistent.")

    print("\n========== STATE RECONSTRUCTION ==========")

    reconstructed_state = result["reconstructed_state"]
    actual_state = cpu.get_snapshot()

    # Compare the entire reconstructed snapshot with the real CPU.
    assert reconstructed_state == actual_state

    print("Reconstructed state matches actual CPU state.")

    print("\nFinal CPU state:")
    print("PC:", reconstructed_state["pc"])
    print("R1:", reconstructed_state["registers"][1])
    print("R2:", reconstructed_state["registers"][2])
    print("RAM[100]:", reconstructed_state["memory"][100])
    print("Halted:", reconstructed_state["halted"])

    print("\n==============================================")
    print(" EVENT INTEGRITY INTEGRATION TEST PASSED")
    print("==============================================")

finally:
    cpu.close()
