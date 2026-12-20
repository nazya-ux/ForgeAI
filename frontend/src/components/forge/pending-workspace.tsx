import { Link } from "@tanstack/react-router";
import { CircleDashed, PlugZap } from "lucide-react";
import type { ReactNode } from "react";

import { Panel } from "./status";

/** Honest holding state for a workspace whose backend contract has not been read yet. */
export function PendingWorkspace({
  title,
  summary,
  panels,
  needs,
  children,
}: {
  title: string;
  summary: string;
  panels: readonly string[];
  needs: readonly string[];
  children?: ReactNode;
}) {
  return (
    <div className="mx-auto max-w-6xl space-y-4">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight">{title}</h1>
        <p className="mt-1 max-w-3xl text-sm text-muted-foreground">{summary}</p>
      </div>
      <div className="flex items-start gap-3 rounded-lg border border-warning/40 bg-warning/10 px-4 py-3 text-sm">
        <PlugZap className="mt-0.5 size-4 shrink-0 text-warning" />
        <p className="text-foreground">
          This workspace is not connected yet. Its controls are held back until the backend's real
          routes and message formats are known, so nothing here is simulated.{" "}
          <Link to="/settings" className="text-primary underline-offset-4 hover:underline">
            Check the backend connection
          </Link>
        </p>
      </div>
      {children}
      <div className="grid gap-4 lg:grid-cols-2">
        <Panel title="Planned panels" kicker="Scope">
          <ul className="space-y-2 text-sm">
            {panels.map((panel) => (
              <li key={panel} className="flex items-start gap-2 text-muted-foreground">
                <CircleDashed className="mt-0.5 size-4 shrink-0 text-muted-foreground/60" />
                <span>{panel}</span>
              </li>
            ))}
          </ul>
        </Panel>
        <Panel title="Needed from the backend" kicker="Integration">
          <ul className="space-y-2 text-sm">
            {needs.map((need) => (
              <li key={need} className="flex items-start gap-2 text-muted-foreground">
                <span className="mt-2 size-1 shrink-0 rounded-full bg-primary" />
                <span>{need}</span>
              </li>
            ))}
          </ul>
        </Panel>
      </div>
    </div>
  );
}
