import { createFileRoute } from "@tanstack/react-router";
import { Play, Plus, Save, Trash2 } from "lucide-react";
import { useEffect, useState } from "react";
import type { FormEvent } from "react";

import { ConfirmButton } from "@/components/forge/confirm-button";
import { EmptyState, JsonView, Notice } from "@/components/forge/json-view";
import { Panel } from "@/components/forge/status";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Textarea } from "@/components/ui/textarea";
import { useForge } from "@/context/forge-context";
import {
  EXPERIMENT_STATUSES,
  createExperiment,
  deleteExperiment,
  getExperiment,
  getExperimentResults,
  listExperiments,
  listProjects,
  runExperiment,
  updateExperimentConfiguration,
  updateExperimentStatus,
} from "@/lib/forge/api";
import type { ExperimentStatus } from "@/lib/forge/api";
import { errorText, useBackendMutation, useBackendQuery } from "@/lib/forge/hooks";
import { extractList, isRecord, itemText, parseConfiguration } from "@/lib/forge/json";
import { cn } from "@/lib/utils";

export const Route = createFileRoute("/experiments")({
  validateSearch: (search: Record<string, unknown>): { project?: string } => {
    const project = search["project"];
    return typeof project === "string" && project !== "" ? { project } : {};
  },
  head: () => ({
    meta: [
      { title: "Experiments — ForgeAI" },
      {
        name: "description",
        content: "Create, configure and run ForgeAI experiments and read their results.",
      },
      { property: "og:title", content: "Experiments — ForgeAI" },
      {
        property: "og:description",
        content: "Create, configure and run ForgeAI experiments and read their results.",
      },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary_large_image" },
    ],
  }),
  component: Experiments,
});

const ALL = "__all__";

function Experiments() {
  const forge = useForge();
  const connected = forge.backendStatus === "connected";
  const { project: projectFilter } = Route.useSearch();
  const navigate = Route.useNavigate();
  const projects = useBackendQuery(["projects"], listProjects);
  const experiments = useBackendQuery(["experiments", projectFilter ?? ALL], (baseUrl) =>
    listExperiments(baseUrl, projectFilter),
  );
  const [selected, setSelected] = useState<string | null>(null);
  const detail = useBackendQuery(
    ["experiment", selected],
    (baseUrl) => getExperiment(baseUrl, selected ?? ""),
    { enabled: selected !== null },
  );
  const results = useBackendQuery(
    ["experiment-results", selected],
    (baseUrl) => getExperimentResults(baseUrl, selected ?? ""),
    { enabled: selected !== null },
  );

  const create = useBackendMutation(createExperiment, "Experiment created");
  const run = useBackendMutation(runExperiment, "Experiment run finished");
  const remove = useBackendMutation(deleteExperiment, "Experiment deleted");
  const setStatus = useBackendMutation(updateExperimentStatus, "Status updated");
  const saveConfig = useBackendMutation(updateExperimentConfiguration, "Configuration saved");

  const [name, setName] = useState("");
  const [projectId, setProjectId] = useState(projectFilter ?? "");
  const [newConfig, setNewConfig] = useState("");
  const [config, setConfig] = useState("");

  const projectList = extractList(projects.data) ?? [];
  const list = extractList(experiments.data);
  const newConfigValue = parseConfiguration(newConfig);
  const configValue = parseConfiguration(config);

  useEffect(() => {
    if (projectFilter) setProjectId(projectFilter);
  }, [projectFilter]);

  // Fill the configuration box from the experiment the backend returned.
  useEffect(() => {
    if (!isRecord(detail.data)) return;
    const source = isRecord(detail.data["experiment"]) ? detail.data["experiment"] : detail.data;
    const stored = source["configuration"];
    setConfig(isRecord(stored) ? JSON.stringify(stored, null, 2) : "");
  }, [detail.data]);

  const submit = (event: FormEvent) => {
    event.preventDefault();
    if (!newConfigValue || name.trim() === "" || projectId === "") return;
    create.mutate(
      { project_id: projectId, name: name.trim(), configuration: newConfigValue },
      {
        onSuccess: () => {
          setName("");
          setNewConfig("");
        },
      },
    );
  };

  return (
    <div className="mx-auto max-w-7xl space-y-4">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight">Experiments</h1>
        <p className="mt-1 text-sm text-muted-foreground">
          Experiments belong to a project. Create one, set its configuration, run it and read what
          the backend returns.
        </p>
      </div>
      {!connected ? (
        <Notice>The backend is not connected, so experiments cannot be loaded.</Notice>
      ) : null}

      <div className="grid gap-4 xl:grid-cols-3">
        <div className="space-y-4">
          <Panel title="New experiment" kicker="Create">
            <form onSubmit={submit} className="space-y-3">
              <div className="space-y-1.5">
                <Label htmlFor="experiment-project">Project</Label>
                <Select value={projectId} onValueChange={setProjectId}>
                  <SelectTrigger id="experiment-project">
                    <SelectValue
                      placeholder={
                        projectList.length === 0 ? "No projects yet" : "Choose a project"
                      }
                    />
                  </SelectTrigger>
                  <SelectContent>
                    {projectList.map((project) => {
                      const value = itemText(project, ["id", "project_id"]);
                      return value ? (
                        <SelectItem key={value} value={value}>
                          {itemText(project, ["name"]) ?? value}
                        </SelectItem>
                      ) : null;
                    })}
                  </SelectContent>
                </Select>
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="experiment-name">Name</Label>
                <Input
                  id="experiment-name"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                />
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="experiment-config">Configuration (JSON object, optional)</Label>
                <Textarea
                  id="experiment-config"
                  rows={4}
                  value={newConfig}
                  onChange={(e) => setNewConfig(e.target.value)}
                  className="font-mono text-xs"
                  spellCheck={false}
                  placeholder="{}"
                />
                {newConfigValue === null ? (
                  <p className="text-xs text-destructive">This is not a valid JSON object.</p>
                ) : null}
              </div>
              <Button
                type="submit"
                size="sm"
                disabled={
                  !connected ||
                  create.isPending ||
                  name.trim() === "" ||
                  projectId === "" ||
                  !newConfigValue
                }
              >
                <Plus className="size-4" />
                Create experiment
              </Button>
            </form>
          </Panel>

          <Panel
            title="Experiments"
            kicker="GET /experiments/"
            action={
              <Select
                value={projectFilter ?? ALL}
                onValueChange={(value) =>
                  void navigate({ to: ".", search: value === ALL ? {} : { project: value } })
                }
              >
                <SelectTrigger className="h-8 w-40 text-xs" aria-label="Filter by project">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value={ALL}>All projects</SelectItem>
                  {projectFilter &&
                  !projectList.some((p) => itemText(p, ["id", "project_id"]) === projectFilter) ? (
                    <SelectItem value={projectFilter}>{projectFilter}</SelectItem>
                  ) : null}
                  {projectList.map((project) => {
                    const value = itemText(project, ["id", "project_id"]);
                    return value ? (
                      <SelectItem key={value} value={value}>
                        {itemText(project, ["name"]) ?? value}
                      </SelectItem>
                    ) : null;
                  })}
                </SelectContent>
              </Select>
            }
          >
            {experiments.isError ? (
              <Notice>Experiments could not be loaded: {errorText(experiments.error)}</Notice>
            ) : experiments.data === undefined ? (
              <EmptyState title={connected ? "Loading experiments…" : "Not connected"} />
            ) : list === null ? (
              <div className="space-y-2">
                <Notice>The reply was not a list of experiments. It is shown as received.</Notice>
                <JsonView value={experiments.data} />
              </div>
            ) : list.length === 0 ? (
              <EmptyState title="No experiments here" hint="Create one with the form above." />
            ) : (
              <ul className="space-y-1" data-testid="experiment-list">
                {list.map((experiment, index) => {
                  const experimentId = itemText(experiment, ["id", "experiment_id"]);
                  return (
                    <li key={experimentId ?? index}>
                      <button
                        type="button"
                        disabled={!experimentId}
                        onClick={() => setSelected(experimentId ?? null)}
                        className={cn(
                          "grid w-full grid-cols-[minmax(0,1fr)_auto] items-center gap-2 rounded-md border px-3 py-2 text-left transition-colors hover:bg-elevated",
                          selected === experimentId && experimentId
                            ? "border-primary bg-elevated"
                            : "border-border bg-surface",
                        )}
                      >
                        <span className="min-w-0">
                          <span className="block truncate text-sm text-foreground">
                            {itemText(experiment, ["name"]) ?? "Unnamed experiment"}
                          </span>
                          <span className="block truncate font-mono text-[11px] text-muted-foreground">
                            {experimentId ?? "no id in reply"}
                          </span>
                        </span>
                        <span className="font-mono text-xs text-primary">
                          {itemText(experiment, ["status"]) ?? ""}
                        </span>
                      </button>
                    </li>
                  );
                })}
              </ul>
            )}
          </Panel>
        </div>

        <div className="space-y-4 xl:col-span-2">
          {selected === null ? (
            <Panel title="Experiment details" kicker="Select an experiment">
              <EmptyState
                title="Nothing selected"
                hint="Choose an experiment from the list to run it and see its results."
              />
            </Panel>
          ) : (
            <>
              <Panel title="Experiment details" kicker={selected}>
                <div className="flex flex-wrap items-center gap-2">
                  <Button
                    size="sm"
                    disabled={!connected || run.isPending}
                    onClick={() => run.mutate(selected)}
                  >
                    <Play className="size-4" />
                    {run.isPending ? "Running…" : "Run experiment"}
                  </Button>
                  <Select
                    value=""
                    onValueChange={(value) =>
                      setStatus.mutate({
                        experimentId: selected,
                        status: value as ExperimentStatus,
                      })
                    }
                  >
                    <SelectTrigger className="h-8 w-40 text-xs" aria-label="Set status">
                      <SelectValue placeholder="Set status…" />
                    </SelectTrigger>
                    <SelectContent>
                      {EXPERIMENT_STATUSES.map((status) => (
                        <SelectItem key={status} value={status}>
                          {status}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                  <ConfirmButton
                    label="Delete"
                    title="Delete this experiment?"
                    description="The backend removes the experiment and what it stored for it."
                    disabled={remove.isPending}
                    onConfirm={() =>
                      remove.mutate(selected, { onSuccess: () => setSelected(null) })
                    }
                  >
                    <Trash2 className="size-4" />
                  </ConfirmButton>
                </div>
                <div className="mt-3">
                  {detail.isError ? (
                    <Notice>Details could not be loaded: {errorText(detail.error)}</Notice>
                  ) : detail.data === undefined ? (
                    <EmptyState title="Loading…" />
                  ) : (
                    <JsonView value={detail.data} />
                  )}
                </div>
                {run.data !== undefined && run.variables === selected ? (
                  <div className="mt-3">
                    <p className="mb-1 text-xs text-muted-foreground">Reply to the last run</p>
                    <JsonView value={run.data} />
                  </div>
                ) : null}
              </Panel>

              <div className="grid gap-4 lg:grid-cols-2">
                <Panel title="Configuration" kicker="PUT …/configuration">
                  <Textarea
                    aria-label="Experiment configuration"
                    rows={8}
                    value={config}
                    onChange={(e) => setConfig(e.target.value)}
                    className="font-mono text-xs"
                    spellCheck={false}
                    placeholder="{}"
                  />
                  {configValue === null ? (
                    <p className="mt-1 text-xs text-destructive">
                      This is not a valid JSON object.
                    </p>
                  ) : null}
                  <Button
                    size="sm"
                    className="mt-2"
                    disabled={!connected || saveConfig.isPending || !configValue}
                    onClick={() =>
                      configValue &&
                      saveConfig.mutate({ experimentId: selected, configuration: configValue })
                    }
                  >
                    <Save className="size-4" />
                    Save configuration
                  </Button>
                </Panel>
                <Panel title="Results" kicker="GET …/results">
                  {results.isError ? (
                    <Notice>No results available: {errorText(results.error)}</Notice>
                  ) : results.data === undefined ? (
                    <EmptyState title="Loading…" />
                  ) : (
                    <div data-testid="experiment-results">
                      <JsonView value={results.data} />
                    </div>
                  )}
                </Panel>
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
