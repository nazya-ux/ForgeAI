import { ArrowRight } from "lucide-react";

import { ALU_OPERATIONS, diffValues, parseInstruction, toHex } from "@/lib/forge/cpu-state";
import type { CpuStep, ParsedInstruction } from "@/lib/forge/cpu-state";
import { cn } from "@/lib/utils";

import { EmptyState } from "./json-view";

const EXPLAIN: Record<string, string> = {
  ADD: "adds the second value to the first",
  SUB: "subtracts the second value from the first",
  AND: "keeps only the bits set in both values",
  OR: "keeps the bits set in either value",
  XOR: "keeps the bits set in exactly one value",
  NOT: "flips every bit of the value",
  LOAD: "puts a value into a register; the ALU is not used",
  STORE: "copies a register into memory; the ALU is not used",
  HALT: "stops the processor",
};

function Box({
  label,
  value,
  tone,
}: {
  label: string;
  value: string;
  tone: "plain" | "active" | "result";
}) {
  return (
    <div
      className={cn(
        "min-w-24 rounded-md border px-3 py-2 text-center",
        tone === "plain" && "border-border bg-surface",
        tone === "active" && "border-primary bg-primary/10",
        tone === "result" && "border-success/60 bg-success/10",
      )}
    >
      <p className="font-mono text-[11px] text-muted-foreground">{label}</p>
      <p className="font-mono text-base font-semibold text-foreground">{value}</p>
    </div>
  );
}

/** Picks the instruction text that explains the step: the one whose target register changed. */
export function instructionFor(step: CpuStep, changed: number[]): ParsedInstruction | null {
  const candidates = [
    parseInstruction(step.before.instruction),
    parseInstruction(step.after.instruction),
  ];
  const matching = candidates.find(
    (candidate) =>
      candidate && candidate.registers[0] != null && changed.includes(candidate.registers[0]),
  );
  return matching ?? candidates.find((candidate) => candidate !== null) ?? null;
}

/** The latest observed step drawn as registers → ALU → result, using only reported values. */
export function Datapath({ step }: { step: CpuStep | undefined }) {
  if (!step) {
    return (
      <EmptyState
        title="No step observed yet"
        hint="Press STEP: the change the CPU reports will be drawn here."
      />
    );
  }
  const registerChanges = diffValues(step.before.registers, step.after.registers);
  const memoryChanges = diffValues(step.before.memory, step.after.memory);
  const instruction = instructionFor(
    step,
    registerChanges.map((change) => change.index),
  );
  const isAlu = instruction !== null && ALU_OPERATIONS.includes(instruction.operation);
  const target = instruction?.registers[0] ?? null;
  const targetAfter = target === null ? undefined : step.after.registers?.[target];

  return (
    <div className="space-y-3" data-testid="datapath">
      {instruction ? (
        <p className="text-sm text-foreground">
          <span className="font-mono text-primary">
            {instruction.operation} {instruction.operands.join(", ")}
          </span>{" "}
          <span className="text-muted-foreground">— {EXPLAIN[instruction.operation]}.</span>
        </p>
      ) : (
        <p className="text-sm text-muted-foreground">
          The CPU reply did not name an instruction, so only the observed changes are shown.
        </p>
      )}

      {isAlu && instruction ? (
        <div className="flex flex-wrap items-center gap-2">
          <div className="flex flex-col gap-2">
            {instruction.operands.map((operand, position) => {
              const register = instruction.registers[position];
              const value = register == null ? undefined : step.before.registers?.[register];
              return (
                <Box
                  key={`${operand}-${position}`}
                  label={operand}
                  value={value === undefined ? operand : String(value)}
                  tone="plain"
                />
              );
            })}
          </div>
          <ArrowRight className="size-4 shrink-0 text-primary" aria-hidden />
          <Box label="ALU" value={instruction.operation} tone="active" />
          <ArrowRight className="size-4 shrink-0 text-primary" aria-hidden />
          <Box
            label={target === null ? "Result" : `R${target} after`}
            value={targetAfter === undefined ? "—" : `${targetAfter} · ${toHex(targetAfter)}`}
            tone="result"
          />
        </div>
      ) : null}

      <div className="grid gap-2 sm:grid-cols-3">
        <div className="rounded-md border border-border bg-surface px-3 py-2">
          <p className="text-[11px] text-muted-foreground">Program counter</p>
          <p className="font-mono text-sm text-foreground">
            {step.before.pc ?? "—"} → {step.after.pc ?? "—"}
          </p>
        </div>
        <div className="rounded-md border border-border bg-surface px-3 py-2">
          <p className="text-[11px] text-muted-foreground">Registers changed</p>
          <p className="font-mono text-sm text-foreground">
            {registerChanges.length === 0
              ? "none"
              : registerChanges.map((c) => `R${c.index}: ${c.from} → ${c.to}`).join(", ")}
          </p>
        </div>
        <div className="rounded-md border border-border bg-surface px-3 py-2">
          <p className="text-[11px] text-muted-foreground">Memory changed</p>
          <p className="font-mono text-sm text-foreground">
            {memoryChanges.length === 0
              ? "none"
              : memoryChanges
                  .slice(0, 4)
                  .map((c) => `[${c.index}]: ${c.from} → ${c.to}`)
                  .join(", ") + (memoryChanges.length > 4 ? ` +${memoryChanges.length - 4}` : "")}
          </p>
        </div>
      </div>
    </div>
  );
}
