from engines.controller.cpu_bridge import CPUBridge
from engines.controller.state_monitor import StateMonitor


cpu = CPUBridge()
monitor = StateMonitor()

try:

    print("\nEstablishing initial CPU state...")

    initial_snapshot = cpu.get_snapshot()

    events = monitor.monitor(initial_snapshot)

    assert events == []

    print("Initial state established.")

    print("\nExecuting CPU instructions...")

    for step in range(5):

        cpu.send_command("STEP")

        snapshot = cpu.get_snapshot()

        events = monitor.monitor(snapshot)

        print(f"\nAfter execution step {step + 1}:")

        for event in events:
            print(event)

    # Verify the CPU halted.
    assert cpu.is_halted is True

    # Retrieve complete event history.
    history = monitor.logger.event_history

    print("\n========== COMPLETE EVENT HISTORY ==========")

    for event in history:
        print(event)

    # Verify that events were logged.
    assert len(history) > 0

    # Verify continuous sequence numbering.
    for index, event in enumerate(history):
        assert event["sequence"] == index + 1

    # Verify that memory changes were recorded.
    assert any(
        event["event_type"] == "MEMORY_CHANGED"
        for event in history
    )

    # Verify that HALT was recorded.
    assert any(
        event["event_type"] == "CPU_HALTED_STATUS_CHANGED"
        for event in history
    )

    print("\nComplete StateMonitor + EventLogger integration passed!")

finally:
    cpu.close()