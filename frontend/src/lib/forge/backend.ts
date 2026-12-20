// Single source of truth for how the browser reaches the ForgeAI backend.
// The base address and the two paths the brief names live here; the REST routes
// read from the backend's OpenAPI document are in ./api.ts.

export const DEFAULT_BASE_URL = "http://127.0.0.1:8000";
export const HEALTH_PATH = "/health";
export const CPU_WS_PATH = "/ws/cpu";
export const EVENTS_WS_PATH = "/ws/events";

/** Every event name the backend publishes; /ws/events needs one subscription per name. */
export const EVENT_NAMES = [
  "cpu.started",
  "cpu.state_changed",
  "cpu.stopped",
  "gesture.detected",
  "project.created",
  "project.updated",
  "project.deleted",
  "experiment.created",
  "experiment.configuration_updated",
  "experiment.status_changed",
  "experiment.started",
  "experiment.completed",
  "experiment.failed",
  "experiment.deleted",
] as const;

export const EVENT_SOURCES = ["cpu", "vision", "project", "experiment"] as const;
export const BASE_URL_STORAGE_KEY = "forgeai.baseUrl";
export const APP_VERSION = "0.1.0";

/** Returns a cleaned base URL, or null when the text is not an http(s) address. */
export function normalizeBaseUrl(input: string): string | null {
  const trimmed = input.trim();
  if (!trimmed) return null;
  let url: URL;
  try {
    url = new URL(trimmed);
  } catch {
    return null;
  }
  if (url.protocol !== "http:" && url.protocol !== "https:") return null;
  const path = url.pathname.replace(/\/+$/, "");
  return `${url.protocol}//${url.host}${path}`;
}

export function toWsUrl(baseUrl: string, path: string): string {
  return `${baseUrl.replace(/^http/, "ws")}${path}`;
}

export class BackendHttpError extends Error {
  readonly status: number;
  constructor(status: number, statusText: string, detail?: string) {
    super(detail ? `${status}: ${detail}` : `Backend answered ${status} ${statusText}`.trim());
    this.name = "BackendHttpError";
    this.status = status;
  }
}

/** Reads FastAPI's `detail` field, which is a string or a list of validation errors. */
export function readErrorDetail(body: string): string | undefined {
  let parsed: unknown;
  try {
    parsed = JSON.parse(body);
  } catch {
    return undefined;
  }
  if (typeof parsed !== "object" || parsed === null || !("detail" in parsed)) return undefined;
  const detail = parsed.detail;
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail)) {
    const messages = detail
      .map((entry: unknown) =>
        typeof entry === "object" && entry !== null && "msg" in entry ? String(entry.msg) : null,
      )
      .filter((message): message is string => message !== null);
    return messages.length > 0 ? messages.join("; ") : undefined;
  }
  return undefined;
}

/** JSON request with a timeout. Throws BackendHttpError on a non-2xx answer. */
export async function fetchJson(
  baseUrl: string,
  path: string,
  init: RequestInit = {},
  timeoutMs = 4000,
): Promise<unknown> {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);
  try {
    const response = await fetch(`${baseUrl}${path}`, {
      ...init,
      headers: { Accept: "application/json", ...init.headers },
      signal: controller.signal,
    });
    const text = await response.text();
    if (!response.ok) {
      throw new BackendHttpError(response.status, response.statusText, readErrorDetail(text));
    }
    if (!text) return null;
    try {
      return JSON.parse(text) as unknown;
    } catch {
      return text;
    }
  } finally {
    clearTimeout(timer);
  }
}
