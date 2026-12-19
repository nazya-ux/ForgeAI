
from pathlib import Path

from engines.controller.cpu_bridge import CPUBridge
from engines.controller.state_monitor import StateMonitor
from engines.controller.event_query import EventQuery
from engines.controller.event_exporter import EventExporter
from engines.controller.event_importer import EventImporter
from engines.controller.event_replay import EventReplay
from engines.controller.event_timeline import EventTimeline


output_file = Path("data/exports/controller_integration.json")

cpu = CPUBridge()
monitor = StateMonitor()

try:

    # ==========================================
    # 1. CONNECT TO CPU AND ESTABLISH BASELINE
    # ==========================================

    print("\n========== CPU INITIALIZATION ==========")

    initial_snapshot = cpu.get_snapshot()

    initial_events = monitor.monitor(initial_snapshot)

    assert initial_events == []

    print("CPU connected.")
    print("Initial CPU snapshot recorded.")

    # ==========================================
    # 2. EXECUTE CPU INSTRUCTIONS AND MONITOR
    # ==========================================

    print("\n========== CPU EXECUTION ==========")

    for step in range(5):

        cpu.send_command("STEP")

        snapshot = cpu.get_snapshot()

        events = monitor.monitor(snapshot)

        print(f"\nExecution step {step + 1}:")

        for event in events:
            print(event)

    assert cpu.is_halted is True

    # ==========================================
    # 3. RETRIEVE EVENT HISTORY
    # ==========================================

    print("\n========== EVENT HISTORY ==========")

    event_history = monitor.logger.event_history

    assert len(event_history) > 0

    for event in event_history:
        print(event)

    print("\nTotal recorded events:", len(event_history))

    # ==========================================
    # 4. TEST EVENT QUERY
    # ==========================================

    print("\n========== EVENT QUERY ==========")

    query = EventQuery(event_history)

    register_events = query.get_events_by_type(
        "REGISTER_CHANGED"
    )

    memory_events = query.get_events_by_component(
        "RAM[100]"
    )

    assert len(register_events) >= 2
    assert len(memory_events) == 1

    print("Register events:", len(register_events))
    print("Memory events:", memory_events)

    # ==========================================
    # 5. EXPORT EVENT HISTORY
    # ==========================================

    print("\n========== EVENT EXPORT ==========")

    exporter = EventExporter()

    exporter.export_to_json(
        event_history,
        output_file
    )

    assert output_file.exists()

    print("Event history exported successfully.")

    # ==========================================
    # 6. IMPORT EVENT HISTORY
    # ==========================================

    print("\n========== EVENT IMPORT ==========")

    importer = EventImporter()

    recovered_history = importer.import_from_json(
        output_file
    )

    assert recovered_history == event_history

    print("Event history recovered successfully.")

    # ==========================================
    # 7. SNAPSHOT-AWARE EVENT REPLAY
    # ==========================================

    print("\n========== EVENT REPLAY ==========")

    replay = EventReplay(
        recovered_history,
        initial_snapshot
    )

    replayed_events = replay.replay_all()

    assert len(replayed_events) == len(event_history)

    reconstructed_state = replay.reconstructed_state

    # Verify final CPU values.
    assert reconstructed_state["pc"] == 4
    assert reconstructed_state["registers"][1] == 30
    assert reconstructed_state["registers"][2] == 20
    assert reconstructed_state["memory"][100] == 30
    assert reconstructed_state["halted"] is True

    # Verify complete CPU state.
    assert len(reconstructed_state["registers"]) == 8
    assert len(reconstructed_state["memory"]) == 256

    # Verify unchanged components were preserved.
    assert reconstructed_state["registers"][0] == 0
    assert reconstructed_state["registers"][3] == 0
    assert reconstructed_state["memory"][0] == 0
    assert reconstructed_state["memory"][200] == 0

    # Verify execution trace was reconstructed.
    assert (
        reconstructed_state["execution_trace"]
        == cpu.execution_trace
    )

    print("Complete CPU snapshot reconstruction verified.")

    print("\nReconstructed CPU state:")
    print(reconstructed_state)

    # ==========================================
    # 8. TEST EVENT TIMELINE
    # ==========================================

    print("\n========== EVENT TIMELINE ==========")

    timeline = EventTimeline(recovered_history)

    summary = timeline.get_timeline_summary()

    assert summary["total_events"] == len(event_history)

    print("Timeline summary:")
    print(summary)

    r1_timeline = timeline.get_component_timeline("R1")

    print("\nR1 execution history:")

    for event in r1_timeline:
        print(event)

    # ==========================================
    # 9. VERIFY EVENT SEQUENCE NUMBERING
    # ==========================================

    for index, event in enumerate(recovered_history):
        assert event["sequence"] == index + 1

    print("\nSequence numbering verified.")

    # ==========================================
    # FINAL RESULT
    # ==========================================

    print("\n==========================================")
    print(" COMPLETE CONTROLLER INTEGRATION PASSED")
    print("==========================================")

finally:

    cpu.close()

    if output_file.exists():
        output_file.unlink()

    if output_file.parent.exists() and not any(
        output_file.parent.iterdir()
    ):
        output_file.parent.rmdir()
