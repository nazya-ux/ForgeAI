import { useQuery } from "@tanstack/react-query";
import { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState } from "react";
import type { ReactNode } from "react";

import type { CpuCommand } from "@/lib/forge/api";
import {
  BASE_URL_STORAGE_KEY,
  BackendHttpError,
  CPU_WS_PATH,
  DEFAULT_BASE_URL,
  EVENTS_WS_PATH,
  EVENT_NAMES,
  HEALTH_PATH,
  fetchJson,
  toWsUrl,
} from "@/lib/forge/backend";
import { isRecord } from "@/lib/forge/json";
import type { JsonRecord } from "@/lib/forge/json";

/** "blocked": the sockets reach the backend but it refuses this page's REST requests (CORS). */
export type BackendStatus = "connecting" | "connected" | "blocked" | "disconnected" | "error";
export type SocketStatus = "idle" | "connecting" | "open" | "reconnecting";

export interface HealthResult {
  payload: unknown;
  latencyMs: number;
  checkedAt: number;
}

export interface CpuStateMessage {
  payload: unknown;
  receivedAt: number;
}

export interface ForgeEvent {
  id: number;
  receivedAt: number;
  event: string;
  timestamp: string;
  source: string;
  data: JsonRecord;
}

interface ForgeContextValue {
  baseUrl: string;
  setBaseUrl: (url: string) => void;
  backendStatus: BackendStatus;
  backendError: string | null;
  health: HealthResult | null;
  recheckHealth: () => void;
  cpuSocketUrl: string;
  cpuSocketStatus: SocketStatus;
  /** Latest CPU_STATE from the socket; null until one arrives or when the engine is stopped. */
  cpuState: CpuStateMessage | null;
  /** Latest ERROR message from the CPU socket, cleared by the next CPU_STATE. */
  cpuError: string | null;
  /** Sends a command over the CPU socket; false when the socket is not open. */
  sendCpuCommand: (command: CpuCommand) => boolean;
  eventsSocketUrl: string;
  eventsSocketStatus: SocketStatus;
  /** Events received since the page loaded, newest first. */
  events: ForgeEvent[];
  clearEvents: () => void;
}

const ForgeContext = createContext<ForgeContextValue | null>(null);

const MAX_BACKOFF_MS = 15000;
const MAX_EVENTS = 500;

/** One socket with bounded-backoff reconnects, closed on unmount or when the address changes. */
function useSocket(
  url: string,
  onOpen: (send: (message: unknown) => void) => void,
  onMessage: (message: JsonRecord) => void,
  onClose: () => void,
) {
  const [status, setStatus] = useState<SocketStatus>("idle");
  const socketRef = useRef<WebSocket | null>(null);
  const handlers = useRef({ onOpen, onMessage, onClose });
  handlers.current = { onOpen, onMessage, onClose };

  useEffect(() => {
    let timer: ReturnType<typeof setTimeout> | undefined;
    let attempt = 0;
    let disposed = false;

    const retry = () => {
      if (disposed) return;
      socketRef.current = null;
      handlers.current.onClose();
      attempt += 1;
      setStatus("reconnecting");
      timer = setTimeout(connect, Math.min(1000 * 2 ** (attempt - 1), MAX_BACKOFF_MS));
    };

    function connect() {
      if (disposed) return;
      setStatus(attempt === 0 ? "connecting" : "reconnecting");
      let socket: WebSocket;
      try {
        socket = new WebSocket(url);
      } catch {
        retry();
        return;
      }
      socketRef.current = socket;
      socket.onopen = () => {
        attempt = 0;
        setStatus("open");
        handlers.current.onOpen((message) => socket.send(JSON.stringify(message)));
      };
      socket.onmessage = (event: MessageEvent) => {
        if (typeof event.data !== "string") return;
        let parsed: unknown;
        try {
          parsed = JSON.parse(event.data);
        } catch {
          return;
        }
        if (isRecord(parsed)) handlers.current.onMessage(parsed);
      };
      socket.onclose = retry;
    }

    connect();
    return () => {
      disposed = true;
      clearTimeout(timer);
      const socket = socketRef.current;
      socketRef.current = null;
      if (socket) {
        socket.onclose = null;
        socket.close();
      }
    };
  }, [url]);

  const send = useCallback((message: unknown) => {
    const socket = socketRef.current;
    if (!socket || socket.readyState !== WebSocket.OPEN) return false;
    socket.send(JSON.stringify(message));
    return true;
  }, []);

  return { status, send };
}

export function ForgeProvider({ children }: { children: ReactNode }) {
  const [baseUrl, setBaseUrlState] = useState(DEFAULT_BASE_URL);

  useEffect(() => {
    const stored = window.localStorage.getItem(BASE_URL_STORAGE_KEY);
    if (stored) setBaseUrlState(stored);
  }, []);

  const setBaseUrl = useCallback((url: string) => {
    setBaseUrlState(url);
    if (url === DEFAULT_BASE_URL) window.localStorage.removeItem(BASE_URL_STORAGE_KEY);
    else window.localStorage.setItem(BASE_URL_STORAGE_KEY, url);
  }, []);

  // CPU socket: subscribe to the 0.5 s state stream and keep the latest state.
  const [cpuState, setCpuState] = useState<CpuStateMessage | null>(null);
  const [cpuError, setCpuError] = useState<string | null>(null);
  const lastCpuJson = useRef<string | null>(null);
  const cpuSocketUrl = toWsUrl(baseUrl, CPU_WS_PATH);
  const cpu = useSocket(
    cpuSocketUrl,
    (send) => {
      send({ action: "GET_STATE" });
      send({ action: "SUBSCRIBE" });
    },
    (message) => {
      if (message["type"] === "CPU_STATE") {
        setCpuError(null);
        const json = JSON.stringify(message["data"]);
        if (json === lastCpuJson.current) return;
        lastCpuJson.current = json;
        setCpuState({ payload: message["data"], receivedAt: Date.now() });
      } else if (message["type"] === "ERROR") {
        const text = typeof message["message"] === "string" ? message["message"] : "CPU error";
        setCpuError(text);
        if (text.includes("not started")) {
          lastCpuJson.current = null;
          setCpuState(null);
        }
      }
    },
    () => {
      lastCpuJson.current = null;
      setCpuState(null);
      setCpuError(null);
    },
  );
  const sendCpu = cpu.send;
  const sendCpuCommand = useCallback(
    (command: CpuCommand) => sendCpu({ action: "COMMAND", command }),
    [sendCpu],
  );

  // Event socket: one subscription per event name the backend publishes.
  const [events, setEvents] = useState<ForgeEvent[]>([]);
  const nextEventId = useRef(1);
  const eventsSocketUrl = toWsUrl(baseUrl, EVENTS_WS_PATH);
  const eventSocket = useSocket(
    eventsSocketUrl,
    (send) => {
      for (const event of EVENT_NAMES) send({ action: "SUBSCRIBE", event });
    },
    (message) => {
      const body = message["data"];
      if (message["type"] !== "EVENT" || !isRecord(body)) return;
      const name = body["event"];
      if (typeof name !== "string") return;
      const entry: ForgeEvent = {
        id: nextEventId.current,
        receivedAt: Date.now(),
        event: name,
        timestamp: typeof body["timestamp"] === "string" ? body["timestamp"] : "",
        source: typeof body["source"] === "string" ? body["source"] : "unknown",
        data: isRecord(body["data"]) ? body["data"] : {},
      };
      nextEventId.current += 1;
      setEvents((list) => [entry, ...list].slice(0, MAX_EVENTS));
    },
    () => undefined,
  );
  const clearEvents = useCallback(() => setEvents([]), []);

  const healthQuery = useQuery({
    queryKey: ["forge", "health", baseUrl],
    queryFn: async (): Promise<HealthResult> => {
      const started = performance.now();
      const payload = await fetchJson(baseUrl, HEALTH_PATH);
      return { payload, latencyMs: Math.round(performance.now() - started), checkedAt: Date.now() };
    },
    refetchInterval: 5000,
    retry: false,
    gcTime: 0,
  });

  const socketReachable = cpu.status === "open" || eventSocket.status === "open";
  let backendStatus: BackendStatus = "connecting";
  let backendError: string | null = null;
  if (healthQuery.isSuccess) backendStatus = "connected";
  else if (healthQuery.isError) {
    if (healthQuery.error instanceof BackendHttpError) {
      backendStatus = "error";
      backendError = healthQuery.error.message;
    } else if (socketReachable) {
      backendStatus = "blocked";
      backendError = "The backend is running but refuses this page's requests (CORS).";
    } else {
      backendStatus = "disconnected";
      backendError = "No response from the backend.";
    }
  }

  const { refetch } = healthQuery;
  const health = healthQuery.isSuccess ? healthQuery.data : null;

  const value = useMemo<ForgeContextValue>(
    () => ({
      baseUrl,
      setBaseUrl,
      backendStatus,
      backendError,
      health,
      recheckHealth: () => void refetch(),
      cpuSocketUrl,
      cpuSocketStatus: cpu.status,
      cpuState,
      cpuError,
      sendCpuCommand,
      eventsSocketUrl,
      eventsSocketStatus: eventSocket.status,
      events,
      clearEvents,
    }),
    [
      baseUrl,
      setBaseUrl,
      backendStatus,
      backendError,
      health,
      refetch,
      cpuSocketUrl,
      cpu.status,
      cpuState,
      cpuError,
      sendCpuCommand,
      eventsSocketUrl,
      eventSocket.status,
      events,
      clearEvents,
    ],
  );

  return <ForgeContext.Provider value={value}>{children}</ForgeContext.Provider>;
}

export function useForge(): ForgeContextValue {
  const value = useContext(ForgeContext);
  if (!value) throw new Error("useForge must be used inside ForgeProvider");
  return value;
}
