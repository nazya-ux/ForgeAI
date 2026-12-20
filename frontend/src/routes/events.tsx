import { createFileRoute } from "@tanstack/react-router";

import { PendingWorkspace } from "@/components/forge/pending-workspace";

export const Route = createFileRoute("/events")({
  head: () => ({
    meta: [
      { title: "Event Monitor — ForgeAI" },
      {
        name: "description",
        content: "A live stream of CPU, vision, experiment and project events from ForgeAI.",
      },
      { property: "og:title", content: "Event Monitor — ForgeAI" },
      {
        property: "og:description",
        content: "A live stream of CPU, vision, experiment and project events from ForgeAI.",
      },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary_large_image" },
    ],
  }),
  component: EventMonitor,
});

const PANELS = [
  "Live event table with timestamp, type, source, component and ID",
  "Source and type filters, plus search",
  "Pause and resume of the visible stream",
  "Event detail panel and running count",
] as const;

const NEEDS = [
  "The Event Broker socket path: sockets are not listed in the API description",
  "The event message format: field names, sources and event types",
  "Whether past events can be fetched (no REST route for events exists today)",
] as const;

function EventMonitor() {
  return (
    <PendingWorkspace
      title="Event Monitor"
      summary="A real-time view of the Unified Event Broker, with filters by source and type, search and a detail panel."
      panels={PANELS}
      needs={NEEDS}
    />
  );
}
