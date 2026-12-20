import { describe, expect, it } from "vitest";

import { CPU_WS_PATH, DEFAULT_BASE_URL, normalizeBaseUrl, toWsUrl } from "@/lib/forge/backend";

describe("backend addresses", () => {
  it("derives the CPU socket address from the default backend", () => {
    expect(toWsUrl(DEFAULT_BASE_URL, CPU_WS_PATH)).toBe("ws://127.0.0.1:8000/ws/cpu");
  });

  it("uses a secure socket for an https backend", () => {
    expect(toWsUrl("https://lab.example.com", CPU_WS_PATH)).toBe("wss://lab.example.com/ws/cpu");
  });

  it("strips trailing slashes and rejects non-http addresses", () => {
    expect(normalizeBaseUrl(" http://127.0.0.1:8000/ ")).toBe("http://127.0.0.1:8000");
    expect(normalizeBaseUrl("ftp://127.0.0.1")).toBeNull();
    expect(normalizeBaseUrl("not a url")).toBeNull();
  });
});
