import type { ReactNode } from "react";

import type { BackendStatus, SocketStatus } from "@/context/forge-context";
import { cn } from "@/lib/utils";

export type Tone = "ok" | "busy" | "warn" | "error" | "idle" | "ai";

const DOT: Record<Tone, string> = {
  ok: "bg-success",
  busy: "bg-primary forge-pulse",
  warn: "bg-warning",
  error: "bg-destructive",
  idle: "bg-muted-foreground/50",
  ai: "bg-violet",
};

const TEXT: Record<Tone, string> = {
  ok: "text-success",
  busy: "text-primary",
  warn: "text-warning",
  error: "text-destructive",
  idle: "text-muted-foreground",
  ai: "text-violet",
};

export function backendTone(status: BackendStatus): { tone: Tone; label: string } {
  switch (status) {
    case "connected":
      return { tone: "ok", label: "Connected" };
    case "connecting":
      return { tone: "busy", label: "Connecting" };
    case "error":
      return { tone: "warn", label: "Error" };
    case "blocked":
      return { tone: "warn", label: "Blocked" };
    case "disconnected":
      return { tone: "error", label: "Disconnected" };
  }
}

export function socketTone(status: SocketStatus): { tone: Tone; label: string } {
  switch (status) {
    case "open":
      return { tone: "ok", label: "Open" };
    case "connecting":
      return { tone: "busy", label: "Connecting" };
    case "reconnecting":
      return { tone: "warn", label: "Reconnecting" };
    case "idle":
      return { tone: "idle", label: "Idle" };
  }
}

export function StatusDot({ tone }: { tone: Tone }) {
  return (
    <span aria-hidden className={cn("inline-block size-2 shrink-0 rounded-full", DOT[tone])} />
  );
}

export function StatusPill({ name, tone, label }: { name: string; tone: Tone; label: string }) {
  return (
    <span className="inline-flex items-center gap-2 rounded-md border border-border bg-surface px-2.5 py-1 text-xs">
      <StatusDot tone={tone} />
      <span className="text-muted-foreground">{name}</span>
      <span className={cn("font-mono font-medium", TEXT[tone])}>{label}</span>
    </span>
  );
}

export function Panel({
  title,
  kicker,
  action,
  className,
  children,
}: {
  title: string;
  kicker?: string;
  action?: ReactNode;
  className?: string;
  children: ReactNode;
}) {
  return (
    <section className={cn("rounded-lg border border-border bg-card", className)}>
      <header className="flex items-center justify-between gap-3 border-b border-border px-4 py-3">
        <div className="min-w-0">
          {kicker ? (
            <p className="font-mono text-[10px] uppercase tracking-[0.18em] text-muted-foreground">
              {kicker}
            </p>
          ) : null}
          <h2 className="truncate text-sm font-semibold text-foreground">{title}</h2>
        </div>
        {action ? <div className="shrink-0">{action}</div> : null}
      </header>
      <div className="p-4">{children}</div>
    </section>
  );
}

/** A value the backend has not been mapped for yet: shown as a dash, never a guess. */
export function Readout({
  label,
  value,
  tone = "idle",
}: {
  label: string;
  value?: string | undefined;
  tone?: Tone;
}) {
  return (
    <div className="rounded-md border border-border bg-surface px-3 py-2">
      <p className="text-[11px] text-muted-foreground">{label}</p>
      <p
        className={cn(
          "mt-0.5 truncate font-mono text-sm",
          value ? TEXT[tone] : "text-muted-foreground/60",
        )}
      >
        {value ?? "—"}
      </p>
    </div>
  );
}
