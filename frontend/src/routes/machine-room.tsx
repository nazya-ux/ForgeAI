import { createFileRoute } from "@tanstack/react-router";
import { Pause, Play, Power, PowerOff, StepForward, Timer, Trash2 } from "lucide-react";

import { FlagsPanel, MemoryGrid, RegisterGrid } from "@/components/forge/cpu-panels";
import { Datapath, instructionFor } from "@/components/forge/datapath";
import { EmptyState, JsonView, Notice } from "@/components/forge/json-view";
import { Panel, Readout } from "@/components/forge/status";
import { Button } from "@/components/ui/button";
import { useForge } from "@/context/forge-context";
import { runCpuAction } from "@/lib/forge/api";
import type { CpuAction } from "@/lib/forge/api";
import { INSTRUCTIONS, diffValues } from "@/lib/forge/cpu-state";
import { useBackendMutation, useCpuSnapshot, useCpuSteps } from "@/lib/forge/hooks";

export const Route = createFileRoute("/machine-room")({
  head: () => ({
    meta: [
      { title: "Machine Room — ForgeAI" },
      {
        name: "description",
        content:
          "Drive the ForgeAI CPU step by step and watch registers, memory, flags and the ALU change.",
      },
      { property: "og:title", content: "Machine Room — ForgeAI" },
      {
        property: "og:description",
        content:
          "Drive the ForgeAI CPU step by step and watch registers, memory, flags and the ALU change.",
      },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary_large_image" },
    ],
  }),
  component: MachineRoom,
});

const CONTROLS: readonly { action: CpuAction; label: string; hint: string; icon: typeof Play }[] = [
  { action: "start", label: "Start CPU", hint: "POST /cpu/start", icon: Power },
  { action: "RESUME", label: "RESUME", hint: "Let the processor run", icon: Play },
  { action: "PAUSE", label: "PAUSE", hint: "Hold the processor", icon: Pause },
  { action: "STEP", label: "STEP", hint: "Execute one instruction", icon: StepForward },
  { action: "TICK", label: "TICK", hint: "Advance one clock tick", icon: Timer },
  { action: "stop", label: "Stop CPU", hint: "POST /cpu/stop", icon: PowerOff },
];

function formatTime(timestamp: number) {
  return new Date(timestamp).toLocaleTimeString([], { hour12: false });
}

function MachineRoom() {
  const forge = useForge();
  const cpu = useCpuSnapshot();
  const { steps, clear } = useCpuSteps(cpu.view);
  const command = useBackendMutation(runCpuAction, "CPU accepted the command");
  const connected = forge.backendStatus === "connected";
  const view = cpu.view;
  const executionState =
    view.halted === true
      ? "HALTED"
      : (view.status ?? (view.halted === false ? "NOT HALTED" : undefined));

  return (
    <div className="mx-auto max-w-7xl space-y-4">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight">Machine Room</h1>
        <p className="mt-1 max-w-3xl text-sm text-muted-foreground">
          Every control here sends a real command to your CPU engine, and every value is read back
          from it. Press STEP and follow one instruction through the ALU into a register.
        </p>
      </div>

      {!connected ? (
        <Notice>The backend is not connected, so the controls are switched off.</Notice>
      ) : null}
      {cpu.error ? <Notice>CPU state could not be read: {cpu.error}</Notice> : null}

      <div className="grid gap-4 xl:grid-cols-3">
        <Panel title="CPU control" kicker="Commands" className="xl:col-span-2">
          <div className="grid grid-cols-2 gap-2 sm:grid-cols-3 lg:grid-cols-6">
            {CONTROLS.map((control) => (
              <Button
                key={control.action}
                variant={control.action === "STEP" ? "default" : "outline"}
                disabled={!connected || command.isPending}
                title={control.hint}
                onClick={() => command.mutate(control.action)}
                className="h-auto flex-col gap-1 py-3 font-mono text-xs"
              >
                <control.icon className="size-4" />
                {control.label}
              </Button>
            ))}
          </div>
          <div className="mt-3 grid gap-2 sm:grid-cols-4">
            <Readout
              label="Program counter"
              {...(view.pc === undefined ? {} : { value: String(view.pc) })}
              tone="busy"
            />
            <Readout
              label="Execution state"
              {...(executionState ? { value: executionState } : {})}
              tone={view.halted ? "warn" : "ok"}
            />
            <Readout
              label="Current instruction"
              {...(view.instruction ? { value: view.instruction } : {})}
              tone="busy"
            />
            <Readout
              label="State source"
              {...(cpu.source
                ? { value: cpu.source === "socket" ? "WS /ws/cpu" : "GET /cpu/state" }
                : {})}
              tone="ok"
            />
          </div>
          {command.data !== undefined ? (
            <div className="mt-3">
              <p className="mb-1 text-xs text-muted-foreground">
                Reply to <span className="font-mono">{command.variables}</span>
              </p>
              <JsonView value={command.data} className="max-h-32" />
            </div>
          ) : null}
        </Panel>

        <Panel title="Status flags" kicker="Processor">
          <FlagsPanel flags={view.flags} />
          <p className="mt-3 text-xs text-muted-foreground">
            Flags describe the last ALU result. Hover or focus one for its meaning.
          </p>
        </Panel>
      </div>

      <Panel title="Datapath: last observed step" kicker="Instruction → ALU → register">
        <Datapath step={steps[0]} />
      </Panel>

      <div className="grid gap-4 xl:grid-cols-2">
        <Panel title="Registers R0–R7" kicker="Small, fast storage inside the CPU">
          <RegisterGrid registers={view.registers} />
        </Panel>
        <Panel
          title="Execution trace"
          kicker="Observed while this page is open"
          action={
            <Button variant="ghost" size="sm" onClick={clear} disabled={steps.length === 0}>
              <Trash2 className="size-4" />
              Clear
            </Button>
          }
        >
          {steps.length === 0 ? (
            <EmptyState
              title="No state changes observed yet"
              hint="Each change the CPU reports is listed here. Earlier history is not available from the backend."
            />
          ) : (
            <ol className="max-h-80 space-y-1 overflow-y-auto" data-testid="trace">
              {steps.map((step, index) => {
                const registers = diffValues(step.before.registers, step.after.registers);
                const memory = diffValues(step.before.memory, step.after.memory);
                const named = instructionFor(
                  step,
                  registers.map((change) => change.index),
                );
                return (
                  <li
                    key={`${step.at}-${index}`}
                    className="grid grid-cols-[auto_minmax(0,1fr)] gap-x-3 rounded-md border border-border bg-surface px-3 py-2 font-mono text-xs"
                  >
                    <span className="text-muted-foreground">
                      #{steps.length - index} · {formatTime(step.at)}
                    </span>
                    <span className="truncate text-foreground">
                      {named ? `${named.operation} ${named.operands.join(", ")}` : "state change"}
                    </span>
                    <span className="text-muted-foreground">
                      PC {step.before.pc ?? "—"} → {step.after.pc ?? "—"}
                    </span>
                    <span className="truncate text-primary">
                      {[
                        ...registers.map((c) => `R${c.index} ${c.from}→${c.to}`),
                        ...memory.slice(0, 3).map((c) => `[${c.index}] ${c.from}→${c.to}`),
                        ...(step.after.halted && !step.before.halted ? ["halted"] : []),
                      ].join("  ") || "no register or memory change"}
                    </span>
                  </li>
                );
              })}
            </ol>
          )}
        </Panel>
      </div>

      <Panel title="Memory" kicker="256 bytes · hexadecimal">
        <MemoryGrid memory={view.memory} />
      </Panel>

      <div className="grid gap-4 xl:grid-cols-2">
        <Panel title="Program" kicker="Assembly">
          <Notice>
            The backend's API description has no route for loading a program, and the message format
            of <span className="font-mono">/ws/cpu</span> is not published. The editor will be added
            once the backend source shows how a program reaches the CPU, so that Run is real.
          </Notice>
          <p className="mt-3 text-xs text-muted-foreground">Instruction set</p>
          <div className="mt-1 flex flex-wrap gap-1.5">
            {INSTRUCTIONS.map((name) => (
              <span
                key={name}
                className="rounded-sm border border-border bg-surface px-2 py-0.5 font-mono text-xs text-foreground"
              >
                {name}
              </span>
            ))}
          </div>
        </Panel>
        <Panel title="Raw CPU state" kicker="Exactly as the backend sent it">
          {cpu.payload === undefined ? (
            <EmptyState title="No CPU state received yet" />
          ) : (
            <JsonView value={cpu.payload} />
          )}
        </Panel>
      </div>
    </div>
  );
}
