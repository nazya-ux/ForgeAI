import { createFileRoute } from "@tanstack/react-router";
import { useEffect, useState } from "react";
import type { FormEvent } from "react";

import { Panel, Readout, StatusPill, backendTone, socketTone } from "@/components/forge/status";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { useForge } from "@/context/forge-context";
import { APP_VERSION, DEFAULT_BASE_URL, HEALTH_PATH, normalizeBaseUrl } from "@/lib/forge/backend";

export const Route = createFileRoute("/settings")({
  head: () => ({
    meta: [
      { title: "Settings — ForgeAI" },
      {
        name: "description",
        content: "Choose which ForgeAI backend this lab connects to and check the connection.",
      },
      { property: "og:title", content: "Settings — ForgeAI" },
      {
        property: "og:description",
        content: "Choose which ForgeAI backend this lab connects to and check the connection.",
      },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary_large_image" },
    ],
  }),
  component: SettingsPage,
});

function SettingsPage() {
  const forge = useForge();
  const [draft, setDraft] = useState(forge.baseUrl);
  const [error, setError] = useState<string | null>(null);
  const backend = backendTone(forge.backendStatus);
  const cpu = socketTone(forge.cpuSocketStatus);

  useEffect(() => {
    setDraft(forge.baseUrl);
  }, [forge.baseUrl]);

  const save = (event: FormEvent) => {
    event.preventDefault();
    const cleaned = normalizeBaseUrl(draft);
    if (!cleaned) {
      setError("Enter a full address such as http://127.0.0.1:8000");
      return;
    }
    setError(null);
    forge.setBaseUrl(cleaned);
  };

  return (
    <div className="mx-auto max-w-4xl space-y-4">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight">Settings</h1>
        <p className="mt-1 text-sm text-muted-foreground">
          Where this lab finds your ForgeAI backend, and whether it can reach it.
        </p>
      </div>

      <Panel title="Backend connection" kicker="Connection">
        <form onSubmit={save} className="space-y-3">
          <div className="space-y-1.5">
            <Label htmlFor="base-url">Backend address</Label>
            <Input
              id="base-url"
              value={draft}
              onChange={(event) => setDraft(event.target.value)}
              className="font-mono"
              spellCheck={false}
              autoComplete="off"
              aria-invalid={error ? true : undefined}
            />
            {error ? <p className="text-xs text-destructive">{error}</p> : null}
          </div>
          <div className="flex flex-wrap gap-2">
            <Button type="submit" size="sm">
              Save address
            </Button>
            <Button
              type="button"
              variant="outline"
              size="sm"
              onClick={() => {
                setError(null);
                forge.setBaseUrl(DEFAULT_BASE_URL);
              }}
            >
              Use default
            </Button>
            <Button type="button" variant="ghost" size="sm" onClick={forge.recheckHealth}>
              Check now
            </Button>
          </div>
        </form>
        <div className="mt-4 flex flex-wrap gap-2">
          <StatusPill name="Backend" tone={backend.tone} label={backend.label} />
          <StatusPill name="CPU link" tone={cpu.tone} label={cpu.label} />
        </div>
        {forge.backendStatus === "disconnected" ? (
          <div className="mt-4 rounded-md border border-border bg-surface p-3 text-sm text-muted-foreground">
            <p className="text-foreground">The backend did not answer. Things to check:</p>
            <ul className="mt-2 list-disc space-y-1 pl-5">
              <li>The FastAPI server is running on this computer at the address above.</li>
              <li>
                Its CORS settings allow this page's address (
                <span className="font-mono text-xs">
                  {typeof window === "undefined" ? "" : window.location.origin}
                </span>
                ).
              </li>
              <li>Your browser has not blocked this page from reaching local devices.</li>
            </ul>
          </div>
        ) : null}
        {forge.backendStatus === "error" ? (
          <p className="mt-4 text-sm text-warning">{forge.backendError}</p>
        ) : null}
      </Panel>

      <Panel title="System information" kicker="About">
        <div className="grid gap-2 sm:grid-cols-2">
          <Readout label="ForgeAI frontend" value={`v${APP_VERSION}`} tone="ok" />
          <Readout label="Health check" value={`${forge.baseUrl}${HEALTH_PATH}`} tone="busy" />
          <Readout label="CPU socket" value={forge.cpuSocketUrl} tone="busy" />
          <Readout
            label="Last response time"
            {...(forge.health ? { value: `${forge.health.latencyMs} ms` } : {})}
            tone="ok"
          />
        </div>
      </Panel>
    </div>
  );
}
