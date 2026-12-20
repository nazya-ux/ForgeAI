// The backend does not publish the shape of its CPU state, so this reader looks
// for the usual field names and leaves out anything it cannot find. Nothing is
// filled in: a missing field stays missing and the raw reply is shown instead.

import { isRecord } from "./json";
import type { JsonRecord } from "./json";

export interface CpuFlags {
  zero?: boolean;
  carry?: boolean;
  negative?: boolean;
  overflow?: boolean;
}

export interface CpuView {
  pc?: number;
  registers?: number[];
  memory?: number[];
  flags?: CpuFlags;
  halted?: boolean;
  instruction?: string;
  status?: string;
}

function pick(source: JsonRecord, keys: readonly string[]): unknown {
  for (const key of keys) {
    if (key in source) return source[key];
  }
  return undefined;
}

function numberArray(value: unknown): number[] | undefined {
  return Array.isArray(value) && value.length > 0 && value.every((n) => typeof n === "number")
    ? (value as number[])
    : undefined;
}

function readRegisters(value: unknown): number[] | undefined {
  const list = numberArray(value);
  if (list) return list;
  if (!isRecord(value)) return undefined;
  const out: number[] = [];
  for (let index = 0; index < 8; index += 1) {
    const entry = value[`R${index}`] ?? value[`r${index}`];
    if (typeof entry !== "number") return undefined;
    out.push(entry);
  }
  return out;
}

function readBool(value: unknown): boolean | undefined {
  if (typeof value === "boolean") return value;
  if (value === 0 || value === 1) return value === 1;
  return undefined;
}

function readFlags(source: JsonRecord, nested: boolean): CpuFlags | undefined {
  const names = {
    zero: nested ? ["zero", "Z", "z", "zero_flag"] : ["zero_flag", "zero"],
    carry: nested ? ["carry", "C", "c", "carry_flag"] : ["carry_flag", "carry"],
    negative: nested ? ["negative", "N", "n", "negative_flag"] : ["negative_flag", "negative"],
    overflow: nested
      ? ["overflow", "O", "V", "o", "v", "overflow_flag"]
      : ["overflow_flag", "overflow"],
  } as const;
  const flags: CpuFlags = {};
  const zero = readBool(pick(source, names.zero));
  const carry = readBool(pick(source, names.carry));
  const negative = readBool(pick(source, names.negative));
  const overflow = readBool(pick(source, names.overflow));
  if (zero !== undefined) flags.zero = zero;
  if (carry !== undefined) flags.carry = carry;
  if (negative !== undefined) flags.negative = negative;
  if (overflow !== undefined) flags.overflow = overflow;
  return Object.keys(flags).length > 0 ? flags : undefined;
}

function readOne(source: JsonRecord): CpuView {
  const view: CpuView = {};
  const pc = pick(source, ["pc", "PC", "program_counter"]);
  if (typeof pc === "number") view.pc = pc;
  const registers = readRegisters(pick(source, ["registers", "regs"]));
  if (registers) view.registers = registers;
  const memory = numberArray(pick(source, ["memory", "mem"]));
  if (memory) view.memory = memory;
  const flagSource = pick(source, ["flags", "status_flags"]);
  const flags = isRecord(flagSource) ? readFlags(flagSource, true) : readFlags(source, false);
  if (flags) view.flags = flags;
  const halted = readBool(pick(source, ["halted", "is_halted"]));
  if (halted !== undefined) view.halted = halted;
  const instruction = pick(source, ["current_instruction", "instruction", "ir"]);
  if (typeof instruction === "string" || typeof instruction === "number") {
    view.instruction = String(instruction);
  }
  const status = pick(source, ["status", "state", "execution_state"]);
  if (typeof status === "string") view.status = status;
  return view;
}

/** True when the reply held at least one piece of processor state. */
export function hasCpuFields(view: CpuView): boolean {
  return (
    view.pc !== undefined ||
    view.registers !== undefined ||
    view.memory !== undefined ||
    view.flags !== undefined ||
    view.halted !== undefined
  );
}

export function readCpuState(payload: unknown): CpuView {
  if (!isRecord(payload)) return {};
  const direct = readOne(payload);
  if (hasCpuFields(direct)) return direct;
  for (const value of Object.values(payload)) {
    if (!isRecord(value)) continue;
    const nested = readOne(value);
    if (hasCpuFields(nested)) return nested;
  }
  return direct;
}

export function toHex(value: number, width = 2): string {
  return `0x${(value >>> 0).toString(16).toUpperCase().padStart(width, "0")}`;
}

export function toBinary(value: number, width = 8): string {
  return (value >>> 0).toString(2).padStart(width, "0");
}

export const INSTRUCTIONS = [
  "ADD",
  "SUB",
  "AND",
  "OR",
  "XOR",
  "NOT",
  "LOAD",
  "STORE",
  "HALT",
] as const;
export const ALU_OPERATIONS: readonly string[] = ["ADD", "SUB", "AND", "OR", "XOR", "NOT"];

export interface ParsedInstruction {
  operation: string;
  operands: string[];
  /** Register indexes named by the operands, in order; null for a non-register operand. */
  registers: (number | null)[];
}

/** Splits instruction text such as "ADD R1, R2"; null when it is not a known instruction. */
export function parseInstruction(text: string | undefined): ParsedInstruction | null {
  if (!text) return null;
  const match = /^\s*([A-Za-z]+)\s*(.*)$/.exec(text);
  if (!match) return null;
  const operation = (match[1] ?? "").toUpperCase();
  if (!(INSTRUCTIONS as readonly string[]).includes(operation)) return null;
  const operands = (match[2] ?? "")
    .split(",")
    .map((operand) => operand.trim())
    .filter((operand) => operand !== "");
  const registers = operands.map((operand) => {
    const register = /^R([0-7])$/i.exec(operand);
    return register ? Number(register[1]) : null;
  });
  return { operation, operands, registers };
}

export interface CpuStep {
  at: number;
  before: CpuView;
  after: CpuView;
}

export interface ValueChange {
  index: number;
  from: number;
  to: number;
}

export function diffValues(
  before: number[] | undefined,
  after: number[] | undefined,
): ValueChange[] {
  if (!before || !after) return [];
  const changes: ValueChange[] = [];
  after.forEach((to, index) => {
    const from = before[index];
    if (from !== undefined && from !== to) changes.push({ index, from, to });
  });
  return changes;
}
