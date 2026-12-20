import { describe, expect, it } from "vitest";

import { CPU_COMMANDS, EXPERIMENT_STATUSES } from "@/lib/forge/api";
import { readErrorDetail } from "@/lib/forge/backend";
import {
  diffValues,
  hasCpuFields,
  parseInstruction,
  readCpuState,
  toBinary,
  toHex,
} from "@/lib/forge/cpu-state";
import { extractList, parseConfiguration } from "@/lib/forge/json";

describe("backend contract", () => {
  it("offers only the CPU commands the backend accepts", () => {
    expect([...CPU_COMMANDS]).toEqual(["RESUME", "PAUSE", "STEP", "TICK"]);
  });

  it("offers only the experiment statuses the backend accepts", () => {
    expect([...EXPERIMENT_STATUSES]).toEqual([
      "created",
      "running",
      "completed",
      "failed",
      "cancelled",
    ]);
  });
});

describe("reading CPU state", () => {
  it("reads the brief's example result: R1 = 30, R2 = 20, memory 100 = 30, halted", () => {
    const memory = new Array<number>(256).fill(0);
    memory[100] = 30;
    const view = readCpuState({
      pc: 5,
      registers: [0, 30, 20, 0, 0, 0, 0, 0],
      memory,
      flags: { zero: false, carry: false, negative: false, overflow: false },
      halted: true,
    });
    expect(view.registers?.[1]).toBe(30);
    expect(view.registers?.[2]).toBe(20);
    expect(view.memory?.[100]).toBe(30);
    expect(view.halted).toBe(true);
    expect(view.pc).toBe(5);
  });

  it("reads named registers and state nested one level down", () => {
    const view = readCpuState({
      state: {
        program_counter: 2,
        registers: { R0: 1, R1: 2, R2: 3, R3: 4, R4: 5, R5: 6, R6: 7, R7: 8 },
      },
    });
    expect(view.pc).toBe(2);
    expect(view.registers).toEqual([1, 2, 3, 4, 5, 6, 7, 8]);
  });

  it("invents nothing when the reply has no processor fields", () => {
    const view = readCpuState({ message: "CPU not started" });
    expect(hasCpuFields(view)).toBe(false);
    expect(view.registers).toBeUndefined();
    expect(view.memory).toBeUndefined();
  });

  it("formats 30 as hex and binary", () => {
    expect(toHex(30)).toBe("0x1E");
    expect(toBinary(30)).toBe("00011110");
  });
});

describe("reading replies", () => {
  it("finds a list whether it is the reply or wrapped in it", () => {
    expect(extractList([{ id: "a" }])).toEqual([{ id: "a" }]);
    expect(extractList({ projects: [{ id: "a" }], count: 1 })).toEqual([{ id: "a" }]);
    expect(extractList({ message: "none" })).toBeNull();
  });

  it("accepts only a JSON object as experiment configuration", () => {
    expect(parseConfiguration("")).toEqual({});
    expect(parseConfiguration('{"steps": 3}')).toEqual({ steps: 3 });
    expect(parseConfiguration("[1,2]")).toBeNull();
    expect(parseConfiguration("{oops")).toBeNull();
  });

  it("turns FastAPI error details into readable text", () => {
    expect(readErrorDetail('{"detail":"Project not found"}')).toBe("Project not found");
    expect(
      readErrorDetail(
        '{"detail":[{"loc":["body","name"],"msg":"Field required","type":"missing"}]}',
      ),
    ).toBe("Field required");
    expect(readErrorDetail("<html>")).toBeUndefined();
  });
});

describe("instructions", () => {
  it("reads ADD R1, R2 as an operation on registers 1 and 2", () => {
    expect(parseInstruction("ADD R1, R2")).toEqual({
      operation: "ADD",
      operands: ["R1", "R2"],
      registers: [1, 2],
    });
  });

  it("rejects instructions the CPU does not have", () => {
    expect(parseInstruction("MUL R1, R2")).toBeNull();
    expect(parseInstruction("JMP 4")).toBeNull();
  });

  it("reports R1 going from 10 to 30 and nothing else", () => {
    expect(diffValues([0, 10, 20], [0, 30, 20])).toEqual([{ index: 1, from: 10, to: 30 }]);
  });
});
