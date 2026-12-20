// Helpers for backend replies whose shape the OpenAPI document does not describe.

export type JsonRecord = Record<string, unknown>;

export function isRecord(value: unknown): value is JsonRecord {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

/** The list inside a reply: the reply itself, or the first property holding a list of objects. */
export function extractList(payload: unknown): JsonRecord[] | null {
  if (Array.isArray(payload)) return payload.filter(isRecord);
  if (!isRecord(payload)) return null;
  for (const value of Object.values(payload)) {
    if (Array.isArray(value) && value.every(isRecord)) return value;
  }
  return null;
}

/** First text or number found under the given keys, as text. */
export function itemText(item: JsonRecord, keys: readonly string[]): string | undefined {
  for (const key of keys) {
    const value = item[key];
    if (typeof value === "string" && value !== "") return value;
    if (typeof value === "number") return String(value);
  }
  return undefined;
}

/** Parses a configuration box: an empty box is {}, anything but a JSON object is rejected. */
export function parseConfiguration(text: string): JsonRecord | null {
  if (text.trim() === "") return {};
  try {
    const parsed: unknown = JSON.parse(text);
    return isRecord(parsed) ? parsed : null;
  } catch {
    return null;
  }
}

/** A short "key: value" line from the first status-like field of a reply. */
export function summarize(payload: unknown): string | undefined {
  if (typeof payload === "string") return payload;
  if (!isRecord(payload)) return undefined;
  for (const key of ["status", "state", "running", "active", "message"]) {
    const value = payload[key];
    if (typeof value === "string" || typeof value === "number" || typeof value === "boolean") {
      return `${key}: ${String(value)}`;
    }
  }
  return undefined;
}
