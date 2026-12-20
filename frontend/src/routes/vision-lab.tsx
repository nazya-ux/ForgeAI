import { createFileRoute } from "@tanstack/react-router";
import {
  ArrowDown,
  Camera,
  Cpu,
  GitBranch,
  Hand,
  Play,
  ScanEye,
  Square,
  Workflow,
} from "lucide-react";

import { EmptyState, JsonView, KeyValues, Notice } from "@/components/forge/json-view";
import { Panel } from "@/components/forge/status";
import { Button } from "@/components/ui/button";
import { useForge } from "@/context/forge-context";
import { getVisionStatus, setVisionRunning } from "@/lib/forge/api";
import { errorText, useBackendMutation, useBackendQuery } from "@/lib/forge/hooks";

export const Route = createFileRoute("/vision-lab")({
  head: () => ({
    meta: [
      { title: "Vision Lab — ForgeAI" },
      {
        name: "description",
        content:
          "Start the ForgeAI vision engine and follow a hand gesture through to a CPU command.",
      },
      { property: "og:title", content: "Vision Lab — ForgeAI" },
      {
        property: "og:description",
        content:
          "Start the ForgeAI vision engine and follow a hand gesture through to a CPU command.",
      },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary_large_image" },
    ],
  }),
  component: VisionLab,
});

const PIPELINE = [
  { name: "Camera", detail: "Webcam frames captured by the vision engine", icon: Camera },
  { name: "Hand landmark detection", detail: "MediaPipe finds the hand's joints", icon: Hand },
  { name: "Gesture classification", detail: "Features become a named gesture", icon: ScanEye },
  { name: "Command Controller", detail: "A known gesture becomes a command", icon: GitBranch },
  { name: "CPU Bridge", detail: "The command is handed to the processor", icon: Workflow },
  { name: "CPU command", detail: "The processor acts on it", icon: Cpu },
] as const;

const GESTURES = ["PINCH", "OPEN_PALM", "FIST", "POINTING", "VICTORY"] as const;

function VisionLab() {
  const forge = useForge();
  const connected = forge.backendStatus === "connected";
  const status = useBackendQuery(["vision-status"], getVisionStatus, { interval: 2000 });
  const toggle = useBackendMutation(setVisionRunning, "Vision engine answered");

  return (
    <div className="mx-auto max-w-7xl space-y-4">
      <div className="rounded-lg border border-violet/40 bg-violet/10 p-5">
        <p className="font-mono text-[11px] uppercase tracking-[0.2em] text-violet">
          Vision subsystem
        </p>
        <h1 className="mt-1 text-2xl font-semibold tracking-tight">Vision Lab</h1>
        <p className="mt-1 max-w-3xl text-sm text-muted-foreground">
          The gesture engine runs inside your backend. From here you start and stop it and read its
          real status; a recognised gesture travels down the pipeline to the CPU.
        </p>
      </div>

      {!connected ? (
        <Notice>The backend is not connected, so the controls are switched off.</Notice>
      ) : null}

      <div className="grid gap-4 xl:grid-cols-3">
        <div className="space-y-4 xl:col-span-2">
          <Panel title="Vision engine" kicker="Service">
            <div className="flex flex-wrap gap-2">
              <Button
                disabled={!connected || toggle.isPending}
                onClick={() => toggle.mutate(true)}
                className="bg-violet text-foreground hover:bg-violet/85"
              >
                <Play className="size-4" />
                Start Vision
              </Button>
              <Button
                variant="outline"
                disabled={!connected || toggle.isPending}
                onClick={() => toggle.mutate(false)}
              >
                <Square className="size-4" />
                Stop Vision
              </Button>
            </div>
            <div className="mt-4">
              <p className="mb-2 text-xs text-muted-foreground">
                Status from <span className="font-mono">GET /vision/status</span>
              </p>
              {status.isError ? (
                <Notice>Status could not be read: {errorText(status.error)}</Notice>
              ) : status.data === undefined ? (
                <EmptyState title="No status received yet" />
              ) : (
                <div data-testid="vision-status">
                  <KeyValues value={status.data} />
                </div>
              )}
            </div>
            {toggle.data !== undefined ? (
              <div className="mt-3">
                <p className="mb-1 text-xs text-muted-foreground">Last reply</p>
                <JsonView value={toggle.data} className="max-h-32" />
              </div>
            ) : null}
          </Panel>

          <Panel title="Camera and hand landmarks" kicker="Preview">
            <div className="flex aspect-video flex-col items-center justify-center rounded-md border border-dashed border-violet/40 bg-background px-6 text-center">
              <Camera className="size-6 text-violet/70" />
              <p className="mt-2 text-sm text-foreground">No camera picture available here</p>
              <p className="mt-1 max-w-md text-xs text-muted-foreground">
                The backend's API description lists no route that sends camera frames or hand
                landmarks, so nothing is drawn. The webcam is read by the backend itself.
              </p>
            </div>
          </Panel>

          <Panel title="Gestures the classifier knows" kicker="From the project brief">
            <div className="flex flex-wrap gap-1.5">
              {GESTURES.map((gesture) => (
                <span
                  key={gesture}
                  className="rounded-sm border border-violet/40 bg-violet/10 px-2 py-0.5 font-mono text-xs text-foreground"
                >
                  {gesture}
                </span>
              ))}
              <span className="rounded-sm border border-border bg-surface px-2 py-0.5 font-mono text-xs text-muted-foreground">
                UNKNOWN → no command
              </span>
            </div>
            <p className="mt-3 font-mono text-sm text-foreground">
              FIST <span className="text-violet">→</span> PAUSE
            </p>
            <p className="mt-1 text-xs text-muted-foreground">
              This is the only mapping confirmed so far. The full table lives in the backend's
              CommandController and is not exposed through the API.
            </p>
          </Panel>
        </div>

        <Panel title="Gesture to CPU pipeline" kicker="One connected path">
          <ol className="space-y-1">
            {PIPELINE.map((stage, index) => (
              <li key={stage.name}>
                <div className="flex items-start gap-3 rounded-md border border-border bg-surface px-3 py-2.5">
                  <stage.icon
                    className={
                      index < 4
                        ? "mt-0.5 size-4 shrink-0 text-violet"
                        : "mt-0.5 size-4 shrink-0 text-primary"
                    }
                  />
                  <div className="min-w-0">
                    <p className="text-sm text-foreground">{stage.name}</p>
                    <p className="text-xs text-muted-foreground">{stage.detail}</p>
                  </div>
                </div>
                {index < PIPELINE.length - 1 ? (
                  <ArrowDown
                    className="mx-auto my-1 size-3.5 text-muted-foreground/60"
                    aria-hidden
                  />
                ) : null}
              </li>
            ))}
          </ol>
          <p className="mt-3 text-xs text-muted-foreground">
            Violet stages belong to vision, cyan to the processor. Commands a gesture triggers show
            up in the Machine Room as real CPU state changes.
          </p>
        </Panel>
      </div>
    </div>
  );
}
