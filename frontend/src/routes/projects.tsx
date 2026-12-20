import { createFileRoute, Link } from "@tanstack/react-router";
import { FlaskConical, Pencil, Plus, Trash2 } from "lucide-react";
import { useState } from "react";
import type { FormEvent } from "react";

import { ConfirmButton } from "@/components/forge/confirm-button";
import { EmptyState, JsonView, Notice } from "@/components/forge/json-view";
import { Panel } from "@/components/forge/status";
import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { useForge } from "@/context/forge-context";
import { createProject, deleteProject, listProjects, updateProject } from "@/lib/forge/api";
import { errorText, useBackendMutation, useBackendQuery } from "@/lib/forge/hooks";
import { extractList, itemText } from "@/lib/forge/json";

export const Route = createFileRoute("/projects")({
  head: () => ({
    meta: [
      { title: "Projects — ForgeAI" },
      {
        name: "description",
        content: "Create, rename and remove ForgeAI projects stored by your backend.",
      },
      { property: "og:title", content: "Projects — ForgeAI" },
      {
        property: "og:description",
        content: "Create, rename and remove ForgeAI projects stored by your backend.",
      },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary_large_image" },
    ],
  }),
  component: Projects,
});

interface Editing {
  projectId: string;
  name: string;
  description: string;
}

function Projects() {
  const forge = useForge();
  const connected = forge.backendStatus === "connected";
  const projects = useBackendQuery(["projects"], listProjects);
  const create = useBackendMutation(createProject, "Project created");
  const update = useBackendMutation(updateProject, "Project updated");
  const remove = useBackendMutation(deleteProject, "Project deleted");
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [editing, setEditing] = useState<Editing | null>(null);
  const list = extractList(projects.data);

  const submit = (event: FormEvent) => {
    event.preventDefault();
    if (name.trim() === "") return;
    create.mutate(
      { name: name.trim(), description: description.trim() },
      {
        onSuccess: () => {
          setName("");
          setDescription("");
        },
      },
    );
  };

  return (
    <div className="mx-auto max-w-6xl space-y-4">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight">Projects</h1>
        <p className="mt-1 text-sm text-muted-foreground">
          Projects are stored by your backend. Where they are kept on disk is its decision.
        </p>
      </div>
      {!connected ? (
        <Notice>The backend is not connected, so projects cannot be loaded.</Notice>
      ) : null}

      <div className="grid gap-4 lg:grid-cols-3">
        <Panel title="New project" kicker="Create">
          <form onSubmit={submit} className="space-y-3">
            <div className="space-y-1.5">
              <Label htmlFor="project-name">Name</Label>
              <Input id="project-name" value={name} onChange={(e) => setName(e.target.value)} />
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="project-description">Description</Label>
              <Textarea
                id="project-description"
                rows={3}
                value={description}
                onChange={(e) => setDescription(e.target.value)}
              />
            </div>
            <Button
              type="submit"
              size="sm"
              disabled={!connected || create.isPending || name.trim() === ""}
            >
              <Plus className="size-4" />
              Create project
            </Button>
          </form>
        </Panel>

        <Panel title="All projects" kicker="GET /projects/" className="lg:col-span-2">
          {projects.isError ? (
            <Notice>Projects could not be loaded: {errorText(projects.error)}</Notice>
          ) : projects.data === undefined ? (
            <EmptyState title={connected ? "Loading projects…" : "Not connected"} />
          ) : list === null ? (
            <div className="space-y-2">
              <Notice>The reply was not a list of projects. It is shown as received.</Notice>
              <JsonView value={projects.data} />
            </div>
          ) : list.length === 0 ? (
            <EmptyState title="No projects yet" hint="Create the first one with the form." />
          ) : (
            <ul className="space-y-2" data-testid="project-list">
              {list.map((project, index) => {
                const projectId = itemText(project, ["id", "project_id"]);
                const title = itemText(project, ["name"]) ?? "Unnamed project";
                const about = itemText(project, ["description"]) ?? "";
                return (
                  <li
                    key={projectId ?? index}
                    className="rounded-md border border-border bg-surface px-3 py-3"
                  >
                    <div className="grid grid-cols-[minmax(0,1fr)_auto] items-start gap-3">
                      <div className="min-w-0">
                        <p className="truncate text-sm font-medium text-foreground">{title}</p>
                        {about ? (
                          <p className="mt-0.5 text-xs text-muted-foreground">{about}</p>
                        ) : null}
                        <p className="mt-1 truncate font-mono text-[11px] text-muted-foreground/70">
                          {projectId ?? "no id in reply"}
                        </p>
                      </div>
                      {projectId ? (
                        <div className="flex flex-wrap justify-end gap-2">
                          <Button asChild variant="outline" size="sm">
                            <Link to="/experiments" search={{ project: projectId }}>
                              <FlaskConical className="size-4" />
                              Experiments
                            </Link>
                          </Button>
                          <Button
                            variant="outline"
                            size="sm"
                            onClick={() =>
                              setEditing({ projectId, name: title, description: about })
                            }
                          >
                            <Pencil className="size-4" />
                            Edit
                          </Button>
                          <ConfirmButton
                            label="Delete"
                            title={`Delete "${title}"?`}
                            description="The backend removes this project. This cannot be undone from here."
                            disabled={remove.isPending}
                            onConfirm={() => remove.mutate(projectId)}
                          >
                            <Trash2 className="size-4" />
                          </ConfirmButton>
                        </div>
                      ) : null}
                    </div>
                  </li>
                );
              })}
            </ul>
          )}
        </Panel>
      </div>

      <Dialog
        open={editing !== null}
        onOpenChange={(open) => (open ? undefined : setEditing(null))}
      >
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Edit project</DialogTitle>
            <DialogDescription>
              Change the name or description stored by the backend.
            </DialogDescription>
          </DialogHeader>
          {editing ? (
            <form
              className="space-y-3"
              onSubmit={(event) => {
                event.preventDefault();
                update.mutate(editing, { onSuccess: () => setEditing(null) });
              }}
            >
              <div className="space-y-1.5">
                <Label htmlFor="edit-name">Name</Label>
                <Input
                  id="edit-name"
                  value={editing.name}
                  onChange={(e) => setEditing({ ...editing, name: e.target.value })}
                />
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="edit-description">Description</Label>
                <Textarea
                  id="edit-description"
                  rows={3}
                  value={editing.description}
                  onChange={(e) => setEditing({ ...editing, description: e.target.value })}
                />
              </div>
              <DialogFooter>
                <Button type="submit" disabled={update.isPending || editing.name.trim() === ""}>
                  Save changes
                </Button>
              </DialogFooter>
            </form>
          ) : null}
        </DialogContent>
      </Dialog>
    </div>
  );
}
