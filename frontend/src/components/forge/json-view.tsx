import { isRecord } from "@/lib/forge/json";
import { cn } from "@/lib/utils";

import { Readout } from "./status";

/** A backend reply exactly as it arrived. */
export function JsonView({ value, className }: { value: unknown; className?: string }) {
  return (
    <pre
      className={cn(
        "max-h-72 overflow-auto rounded-md border border-border bg-background p-3 font-mono text-xs text-foreground",
        className,
      )}
    >
      {typeof value === "string" ? value : JSON.stringify(value, null, 2)}
    </pre>
  );
}

/** Top-level fields of a reply as labelled readouts; nested values stay in the raw view. */
export function KeyValues({ value }: { value: unknown }) {
  if (!isRecord(value)) return <JsonView value={value} />;
  const simple = Object.entries(value).filter(
    ([, entry]) => entry === null || ["string", "number", "boolean"].includes(typeof entry),
  );
  const nested = Object.fromEntries(
    Object.entries(value).filter(([key]) => !simple.some(([simpleKey]) => simpleKey === key)),
  );
  return (
    <div className="space-y-2">
      {simple.length > 0 ? (
        <div className="grid grid-cols-2 gap-2">
          {simple.map(([key, entry]) => (
            <Readout key={key} label={key} value={String(entry)} tone="busy" />
          ))}
        </div>
      ) : null}
      {Object.keys(nested).length > 0 ? <JsonView value={nested} /> : null}
    </div>
  );
}

export function EmptyState({ title, hint }: { title: string; hint?: string }) {
  return (
    <div className="rounded-md border border-dashed border-border px-4 py-6 text-center">
      <p className="text-sm text-foreground">{title}</p>
      {hint ? <p className="mt-1 text-xs text-muted-foreground">{hint}</p> : null}
    </div>
  );
}

export function Notice({ children }: { children: React.ReactNode }) {
  return (
    <p className="rounded-md border border-warning/40 bg-warning/10 px-3 py-2 text-xs text-foreground">
      {children}
    </p>
  );
}
