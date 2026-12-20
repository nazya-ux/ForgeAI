import { createFileRoute, Link } from "@tanstack/react-router";
import { Activity, ArrowRight, Cpu, FlaskConical, RefreshCw, ScanEye } from "lucide-react";

import { Panel, Readout, StatusDot, backendTone, socketTone } from "@/components/forge/status";
import type { Tone } from "@/components/forge/status";
import { Button } from "@/components/ui/button";
import { useForge } from "@/context/forge-context";
import { getVisionStatus, listProjects } from "@/lib/forge/api";
import { CPU_WS_PATH, HEALTH_PATH } from "@/lib/forge/backend";
import { useBackendQuery, useCpuSnapshot } from "@/lib/forge/hooks";
import { extractList, summarize } from "@/lib/forge/json";
import { KeyValues } from "@/components/forge/json-view";

export const Route = createFileRoute("/")({
  head: () => ({
    meta: [
      { title: "Overview — ForgeAI" },
      {
        name: "description",
        content: "Live status of the ForgeAI backend, CPU engine link and lab workspaces.",
      },
      { property: "og:title", content: "Overview — ForgeAI" },
      {
        property: "og:description",
        content: "Live status of the ForgeAI backend, CPU engine link and lab workspaces.",
      },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary_large_image" },
    ],
  }),
  component: Overview,
});

const REGISTERS = ["R0", "R1", "R2", "R3", "R4", "R5", "R6", "R7"] as const;

const QUICK_ACTIONS = [
  { to: "/machine-room", label: "Open Machine Room", icon: Cpu },
  { to: "/vision-lab", label: "Open Vision Lab", icon: ScanEye },
  { to: "/experiments", label: "Create experiment", icon: FlaskConical },
  { to: "/events", label: "View event history", icon: Activity },
] as const;

const INTEGRATIONS = [
  { capability: "Backend health", source: `GET ${HEALTH_PATH}`, live: true },
  {
    capability: "CPU state and commands",
    source: "/cpu/start · /cpu/state · /cpu/command · /cpu/stop",
    live: true,
  },
  { capability: "CPU live link", source: `WS ${CPU_WS_PATH}`, live: true },
  {
    capability: "Vision engine",
    source: "/vision/start · /vision/stop · /vision/status",
    live: true,
  },
  { capability: "Projects", source: "/projects/", live: true },
  { capability: "Experiments", source: "/experiments/", live: true },
  {
    capability: "Loading an assembly program",
    source: "No route in the API description",
    live: false,
  },
  {
    capability: "Camera frames and landmarks",
    source: "No route in the API description",
    live: false,
  },
  { capability: "Event Broker stream", source: "Socket path not known", live: false },
] as const;

function formatTime(timestamp: number) {
  return new Date(timestamp).toLocaleTimeString([], { hour12: false });
}

function StatusTile({
  name,
  tone,
  label,
  detail,
}: {
  name: string;
  tone: Tone;
  label: string;
  detail: string;
}) {
  return (
    <div className="rounded-lg border border-border bg-card p-4">
      <p className="text-xs text-muted-foreground">{name}</p>
      <p className="mt-2 flex items-center gap-2 font-mono text-sm font-medium">
        <StatusDot tone={tone} />
        {label}
      </p>
      <p className="mt-1 truncate text-xs text-muted-foreground" title={detail}>
        {detail}
      </p>
    </div>
  );
}

function Overview() {
  const forge = useForge();
  const backend = backendTone(forge.backendStatus);
  const cpu = socketTone(forge.cpuSocketStatus);
  const health = forge.health;
  const lastMessage = forge.cpuLastMessage;
  const snapshot = useCpuSnapshot();
  const view = snapshot.view;
  const vision = useBackendQuery(["vision-status"], getVisionStatus, { interval: 4000 });
  const projects = useBackendQuery(["projects"], listProjects);
  const projectCount = extractList(projects.data)?.length;
  const memoryUsed = view.memory?.filter((value) => value !== 0).length;
  const executionState =
    view.halted === true
      ? "HALTED"
      : (view.status ?? (view.halted === false ? "NOT HALTED" : undefined));

  const backendDetail = health
    ? `${health.latencyMs} ms · checked ${formatTime(health.checkedAt)}`
    : (forge.backendError ?? "Waiting for the first health check");
  const cpuDetail =
    forge.cpuSocketStatus === "idle"
      ? "Opens once the backend answers"
      : `${forge.cpuMessageCount} message${forge.cpuMessageCount === 1 ? "" : "s"} received`;

  return (
    <div className="mx-auto max-w-7xl space-y-4">
      <div className="relative overflow-hidden rounded-lg border border-border bg-surface">
        <div className="forge-grid absolute inset-0 opacity-60" aria-hidden />
        <div className="relative flex flex-wrap items-end justify-between gap-4 p-5 lg:p-6">
          <div className="min-w-0">
            <p className="font-mono text-[11px] uppercase tracking-[0.2em] text-primary">
              Command center
            </p>
            <h1 className="mt-1 text-2xl font-semibold tracking-tight lg:text-3xl">
              Understand computers by interacting with their internals
            </h1>
            <p className="mt-2 max-w-2xl text-sm text-muted-foreground">
              Everything on this page comes from your running ForgeAI backend. Values that are not
              wired up yet show a dash instead of a guess.
            </p>
          </div>
          <Button variant="outline" size="sm" onClick={forge.recheckHealth}>
            <RefreshCw className="size-4" />
            Check now
          </Button>
        </div>
      </div>

      <section aria-label="System status" className="grid gap-3 sm:grid-cols-2 xl:grid-cols-5">
        <StatusTile
          name="Backend"
          tone={backend.tone}
          label={backend.label}
          detail={backendDetail}
        />
        <StatusTile name="CPU engine link" tone={cpu.tone} label={cpu.label} detail={cpuDetail} />
        <StatusTile
          name="Vision service"
          tone={vision.isSuccess ? "ai" : vision.isError ? "warn" : "idle"}
          label={vision.isSuccess ? "Responding" : vision.isError ? "Error" : "Not connected"}
          detail={
            vision.isSuccess
              ? (summarize(vision.data) ?? "GET /vision/status")
              : "GET /vision/status"
          }
        />
        <StatusTile
          name="Event stream"
          tone="idle"
          label="Not connected"
          detail="Socket path not known"
        />
        <StatusTile
          name="Projects"
          tone={projectCount === undefined ? "idle" : "ok"}
          label={projectCount === undefined ? "—" : String(projectCount)}
          detail="The backend has no 'current project' setting"
        />
      </section>

      <div className="grid gap-4 xl:grid-cols-3">
        <Panel title="CPU overview" kicker="Machine" className="xl:col-span-2">
          <div className="grid gap-2 sm:grid-cols-4">
            <Readout
              label="Program counter"
              {...(view.pc === undefined ? {} : { value: String(view.pc) })}
              tone="busy"
            />
            <Readout
              label="Execution state"
              {...(executionState ? { value: executionState } : {})}
              tone="ok"
            />
            <Readout
              label="Current instruction"
              {...(view.instruction ? { value: view.instruction } : {})}
              tone="busy"
            />
            <Readout
              label="Memory in use"
              {...(memoryUsed === undefined
                ? {}
                : { value: `${memoryUsed} / ${view.memory?.length ?? 0} bytes` })}
              tone="busy"
            />
          </div>
          <div className="mt-3 grid grid-cols-4 gap-2 sm:grid-cols-8">
            {REGISTERS.map((register, index) => (
              <Readout
                key={register}
                label={register}
                {...(view.registers?.[index] === undefined
                  ? {}
                  : { value: String(view.registers[index]) })}
                tone="busy"
              />
            ))}
          </div>
          <div className="mt-4">
            <p className="text-xs text-muted-foreground">
              Latest message from <span className="font-mono">{CPU_WS_PATH}</span>
              {lastMessage ? ` · ${formatTime(lastMessage.receivedAt)}` : ""}
            </p>
            {lastMessage ? (
              <pre className="mt-2 max-h-48 overflow-auto rounded-md border border-border bg-background p-3 font-mono text-xs text-foreground">
                {lastMessage.raw.slice(0, 4000)}
              </pre>
            ) : (
              <p className="mt-2 rounded-md border border-dashed border-border px-3 py-4 text-sm text-muted-foreground">
                No message received on the live link yet. The readouts above come from GET
                /cpu/state.
              </p>
            )}
          </div>
        </Panel>

        <Panel title="Quick actions" kicker="Navigate">
          <div className="space-y-2">
            {QUICK_ACTIONS.map((action) => (
              <Link
                key={action.to}
                to={action.to}
                className="group flex items-center gap-3 rounded-md border border-border bg-surface px-3 py-2.5 text-sm transition-colors hover:border-primary/60 hover:bg-elevated"
              >
                <action.icon className="size-4 shrink-0 text-primary" />
                <span className="min-w-0 flex-1 truncate">{action.label}</span>
                <ArrowRight className="size-4 shrink-0 text-muted-foreground transition-transform group-hover:translate-x-0.5" />
              </Link>
            ))}
          </div>
        </Panel>
      </div>

      <div className="grid gap-4 xl:grid-cols-3">
        <Panel title="Vision overview" kicker="Vision">
          {vision.data === undefined ? (
            <p className="rounded-md border border-dashed border-border px-3 py-4 text-sm text-muted-foreground">
              {vision.isError
                ? "The vision status could not be read."
                : "No vision status received yet."}
            </p>
          ) : (
            <KeyValues value={vision.data} />
          )}
        </Panel>

        <Panel title="Recent events" kicker="Event broker">
          <div className="flex min-h-32 flex-col items-center justify-center rounded-md border border-dashed border-border px-4 text-center">
            <Activity className="size-5 text-muted-foreground/60" />
            <p className="mt-2 text-sm text-foreground">No events to show</p>
            <p className="mt-1 text-xs text-muted-foreground">
              The Event Broker socket path is not known yet, so nothing is listed here.
            </p>
          </div>
        </Panel>

        <Panel title="Health response" kicker={`GET ${HEALTH_PATH}`}>
          {health ? (
            <pre className="max-h-40 overflow-auto rounded-md border border-border bg-background p-3 font-mono text-xs text-foreground">
              {JSON.stringify(health.payload, null, 2)}
            </pre>
          ) : (
            <div className="rounded-md border border-dashed border-border px-3 py-4 text-sm text-muted-foreground">
              <p>{forge.backendError ?? "Waiting for the backend to answer."}</p>
              <p className="mt-1 font-mono text-xs">{forge.baseUrl}</p>
            </div>
          )}
        </Panel>
      </div>

      <Panel title="Integration map" kicker="What is live">
        <div className="overflow-x-auto">
          <table className="w-full min-w-[32rem] text-left text-sm">
            <thead className="text-xs text-muted-foreground">
              <tr>
                <th className="pb-2 font-medium">Capability</th>
                <th className="pb-2 font-medium">Source</th>
                <th className="pb-2 font-medium">State</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border">
              {INTEGRATIONS.map((row) => (
                <tr key={row.capability}>
                  <td className="py-2 pr-4">{row.capability}</td>
                  <td className="py-2 pr-4 font-mono text-xs text-muted-foreground">
                    {row.source}
                  </td>
                  <td className="py-2">
                    <span className="inline-flex items-center gap-2 font-mono text-xs">
                      <StatusDot tone={row.live ? "ok" : "idle"} />
                      {row.live ? "Wired" : "Pending"}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Panel>
    </div>
  );
}
