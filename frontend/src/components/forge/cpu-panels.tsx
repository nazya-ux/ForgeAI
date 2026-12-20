import { useState } from "react";

import { Input } from "@/components/ui/input";
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from "@/components/ui/tooltip";
import { toBinary, toHex } from "@/lib/forge/cpu-state";
import type { CpuFlags } from "@/lib/forge/cpu-state";
import { useChangeFlash } from "@/lib/forge/hooks";
import { cn } from "@/lib/utils";

import { EmptyState } from "./json-view";

export function RegisterGrid({ registers }: { registers: number[] | undefined }) {
  const changed = useChangeFlash(registers);
  if (!registers) {
    return (
      <EmptyState
        title="No register values in the CPU reply"
        hint="The raw reply is shown below, so the field names can be mapped."
      />
    );
  }
  return (
    <div className="grid grid-cols-2 gap-2 sm:grid-cols-4">
      {registers.map((value, index) => {
        const before = changed.get(index);
        return (
          <div
            key={index}
            data-testid={`register-R${index}`}
            className={cn(
              "rounded-md border bg-surface px-3 py-2 transition-colors duration-300",
              before === undefined ? "border-border" : "border-primary bg-primary/10",
            )}
          >
            <div className="flex items-center justify-between">
              <span className="font-mono text-xs text-muted-foreground">R{index}</span>
              {before === undefined ? null : (
                <span className="font-mono text-[10px] text-primary">was {before}</span>
              )}
            </div>
            <p className="mt-1 font-mono text-lg font-semibold text-foreground">{value}</p>
            <p className="font-mono text-[11px] text-muted-foreground">
              {toHex(value)} · {toBinary(value)}
            </p>
          </div>
        );
      })}
    </div>
  );
}

const FLAGS = [
  { key: "zero", letter: "Z", name: "Zero", help: "Set when the last result was exactly zero." },
  {
    key: "carry",
    letter: "C",
    name: "Carry",
    help: "Set when the last result did not fit and carried out.",
  },
  {
    key: "negative",
    letter: "N",
    name: "Negative",
    help: "Set when the last result was negative.",
  },
  {
    key: "overflow",
    letter: "O",
    name: "Overflow",
    help: "Set when a signed result went out of range.",
  },
] as const;

export function FlagsPanel({ flags }: { flags: CpuFlags | undefined }) {
  return (
    <TooltipProvider>
      <div className="grid grid-cols-4 gap-2">
        {FLAGS.map((flag) => {
          const value = flags?.[flag.key];
          return (
            <Tooltip key={flag.key}>
              <TooltipTrigger asChild>
                <div
                  tabIndex={0}
                  className={cn(
                    "rounded-md border px-2 py-2 text-center transition-colors",
                    value === true
                      ? "border-primary bg-primary/15 text-primary"
                      : "border-border bg-surface text-muted-foreground",
                  )}
                >
                  <p className="font-mono text-lg font-semibold">{flag.letter}</p>
                  <p className="text-[11px]">{flag.name}</p>
                  <p className="font-mono text-[11px]">
                    {value === undefined ? "—" : value ? "1" : "0"}
                  </p>
                </div>
              </TooltipTrigger>
              <TooltipContent>{flag.help}</TooltipContent>
            </Tooltip>
          );
        })}
      </div>
    </TooltipProvider>
  );
}

function parseAddress(text: string, size: number): number | null {
  const trimmed = text.trim();
  if (trimmed === "") return null;
  const value = /^0x/i.test(trimmed) ? Number.parseInt(trimmed, 16) : Number(trimmed);
  return Number.isInteger(value) && value >= 0 && value < size ? value : null;
}

export function MemoryGrid({ memory }: { memory: number[] | undefined }) {
  const changed = useChangeFlash(memory);
  const [search, setSearch] = useState("");
  const [selected, setSelected] = useState<number | null>(null);
  if (!memory) {
    return (
      <EmptyState
        title="No memory contents in the CPU reply"
        hint="The raw reply is shown below, so the field names can be mapped."
      />
    );
  }
  const found = parseAddress(search, memory.length);
  const active = found ?? selected;
  const activeValue = active === null ? undefined : memory[active];
  const used = memory.filter((value) => value !== 0).length;

  return (
    <div className="space-y-3">
      <div className="flex flex-wrap items-center gap-3">
        <Input
          aria-label="Find address"
          placeholder="Find address (100 or 0x64)"
          value={search}
          onChange={(event) => setSearch(event.target.value)}
          className="h-8 w-56 font-mono text-xs"
        />
        <p className="font-mono text-xs text-muted-foreground">
          {used} of {memory.length} bytes non-zero
        </p>
        {search.trim() !== "" && found === null ? (
          <p className="text-xs text-warning">No such address</p>
        ) : null}
      </div>
      {active !== null && activeValue !== undefined ? (
        <p className="font-mono text-xs text-foreground" data-testid="memory-selected">
          Address {active} ({toHex(active)}) = {activeValue} · {toHex(activeValue)} ·{" "}
          {toBinary(activeValue)}
          {activeValue >= 32 && activeValue < 127 ? ` · '${String.fromCharCode(activeValue)}'` : ""}
        </p>
      ) : (
        <p className="text-xs text-muted-foreground">Select a cell to inspect it.</p>
      )}
      <div className="overflow-x-auto">
        <div className="grid min-w-[36rem] grid-cols-[repeat(16,minmax(0,1fr))] gap-px">
          {memory.map((value, address) => (
            <button
              key={address}
              type="button"
              title={`Address ${address}`}
              aria-label={`Address ${address}, value ${value}`}
              onClick={() => {
                setSearch("");
                setSelected(address);
              }}
              className={cn(
                "rounded-sm py-1 font-mono text-[11px] transition-colors hover:bg-accent",
                value === 0 ? "text-muted-foreground/40" : "bg-elevated text-foreground",
                changed.has(address) && "bg-primary/25 text-primary",
                active === address && "ring-1 ring-primary",
              )}
            >
              {(value >>> 0).toString(16).toUpperCase().padStart(2, "0")}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}
