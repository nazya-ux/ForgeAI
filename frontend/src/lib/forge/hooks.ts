import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useEffect, useMemo, useRef, useState } from "react";
import { toast } from "sonner";

import { useForge } from "@/context/forge-context";

import { getCpuState } from "./api";
import { BackendHttpError } from "./backend";
import { hasCpuFields, readCpuState } from "./cpu-state";
import type { CpuStep, CpuView } from "./cpu-state";

export function errorText(error: unknown): string {
  if (error instanceof BackendHttpError) return error.message;
  if (error instanceof Error && error.name === "AbortError") {
    return "The backend took too long to answer.";
  }
  return "Could not reach the backend.";
}

/** A read from the backend that only runs while the health check passes. */
export function useBackendQuery(
  key: readonly unknown[],
  read: (baseUrl: string) => Promise<unknown>,
  options: { interval?: number; enabled?: boolean } = {},
) {
  const { baseUrl, backendStatus } = useForge();
  return useQuery({
    queryKey: ["forge", ...key, baseUrl],
    queryFn: () => read(baseUrl),
    enabled: backendStatus === "connected" && (options.enabled ?? true),
    retry: false,
    ...(options.interval ? { refetchInterval: options.interval } : {}),
  });
}

/** A write to the backend: reports the outcome and refreshes everything read from it. */
export function useBackendMutation<Variables = void>(
  write: (baseUrl: string, variables: Variables) => Promise<unknown>,
  success: string,
) {
  const { baseUrl } = useForge();
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (variables: Variables) => write(baseUrl, variables),
    onSuccess: () => {
      toast.success(success);
      void queryClient.invalidateQueries({ queryKey: ["forge"] });
    },
    onError: (error) => {
      toast.error(errorText(error));
    },
  });
}

/** Latest processor state: the CPU socket's stream while it is open, else GET /cpu/state. */
export function useCpuSnapshot() {
  const { cpuState, cpuError, cpuSocketStatus, backendStatus } = useForge();
  const socketOpen = cpuSocketStatus === "open";
  const query = useBackendQuery(["cpu-state"], getCpuState, {
    interval: 1500,
    enabled: !socketOpen,
  });
  const socketView = useMemo(() => (cpuState ? readCpuState(cpuState.payload) : null), [cpuState]);
  const restView = useMemo(() => readCpuState(query.data), [query.data]);
  const empty = useMemo<CpuView>(() => ({}), []);

  if (socketOpen) {
    return {
      view: socketView ?? empty,
      payload: cpuState?.payload,
      source: cpuState ? ("socket" as const) : null,
      error: cpuError,
    };
  }
  if (backendStatus !== "connected" || query.isError) {
    return {
      view: empty,
      payload: undefined,
      source: null,
      error: query.isError && backendStatus === "connected" ? errorText(query.error) : null,
    };
  }
  return {
    view: restView,
    payload: query.data,
    source: query.data === undefined ? null : ("rest" as const),
    error: null,
  };
}

/** Indexes whose value just changed, mapped to the previous value, for a short highlight. */
export function useChangeFlash(values: readonly number[] | undefined): Map<number, number> {
  const previous = useRef<readonly number[] | undefined>(undefined);
  const [changed, setChanged] = useState<Map<number, number>>(() => new Map());
  const signature = values ? values.join(",") : "";

  useEffect(() => {
    const before = previous.current;
    previous.current = values;
    if (!before || !values) return;
    const next = new Map<number, number>();
    values.forEach((value, index) => {
      const old = before[index];
      if (old !== undefined && old !== value) next.set(index, old);
    });
    if (next.size === 0) return;
    setChanged(next);
    const timer = setTimeout(() => setChanged(new Map()), 1600);
    return () => clearTimeout(timer);
    // eslint-disable-next-line react-hooks/exhaustive-deps -- keyed on the values' content
  }, [signature]);

  return changed;
}

const MAX_STEPS = 100;

/** State changes seen while the page is open, newest first. Built only from backend snapshots. */
export function useCpuSteps(view: CpuView): { steps: CpuStep[]; clear: () => void } {
  const previous = useRef<CpuView | null>(null);
  const [steps, setSteps] = useState<CpuStep[]>([]);
  const signature = JSON.stringify([
    view.pc,
    view.instruction,
    view.registers,
    view.memory,
    view.flags,
    view.halted,
  ]);

  useEffect(() => {
    const before = previous.current;
    if (!hasCpuFields(view)) {
      previous.current = null;
      return;
    }
    previous.current = view;
    if (!before) return;
    setSteps((list) => [{ at: Date.now(), before, after: view }, ...list].slice(0, MAX_STEPS));
    // eslint-disable-next-line react-hooks/exhaustive-deps -- keyed on the snapshot's content
  }, [signature]);

  return { steps, clear: () => setSteps([]) };
}
