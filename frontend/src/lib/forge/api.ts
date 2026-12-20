// Every REST route listed in the ForgeAI backend's OpenAPI document (v0.1.0).
// Replies are typed unknown because that document does not describe them.

import { fetchJson } from "./backend";
import type { JsonRecord } from "./json";

export const CPU_COMMANDS = ["RESUME", "PAUSE", "STEP", "TICK"] as const;
export type CpuCommand = (typeof CPU_COMMANDS)[number];
export type CpuAction = "start" | "stop" | CpuCommand;

export const EXPERIMENT_STATUSES = [
  "created",
  "running",
  "completed",
  "failed",
  "cancelled",
] as const;
export type ExperimentStatus = (typeof EXPERIMENT_STATUSES)[number];

/** Status changes the backend's lifecycle allows; finished experiments cannot be reopened. */
export const EXPERIMENT_TRANSITIONS: Record<ExperimentStatus, readonly ExperimentStatus[]> = {
  created: ["running", "failed", "cancelled"],
  running: ["completed", "failed", "cancelled"],
  completed: [],
  failed: [],
  cancelled: [],
};

export function isExperimentStatus(value: unknown): value is ExperimentStatus {
  return typeof value === "string" && (EXPERIMENT_STATUSES as readonly string[]).includes(value);
}

export const VISION_OPERATIONS = ["start", "status", "stop"] as const;

const RUN_TIMEOUT_MS = 60000;

function send(baseUrl: string, method: string, path: string, body?: unknown, timeoutMs?: number) {
  const init: RequestInit =
    body === undefined
      ? { method }
      : { method, body: JSON.stringify(body), headers: { "Content-Type": "application/json" } };
  return fetchJson(baseUrl, path, init, timeoutMs);
}

const id = (value: string) => encodeURIComponent(value);

// CPU engine
export const getCpuState = (baseUrl: string) => send(baseUrl, "GET", "/cpu/state");
export function runCpuAction(baseUrl: string, action: CpuAction) {
  if (action === "start") return send(baseUrl, "POST", "/cpu/start");
  if (action === "stop") return send(baseUrl, "POST", "/cpu/stop");
  return send(baseUrl, "POST", "/cpu/command", { command: action });
}

// Vision engine
export const getVisionStatus = (baseUrl: string) => send(baseUrl, "GET", "/vision/status");
export const setVisionRunning = (baseUrl: string, running: boolean) =>
  send(baseUrl, "POST", running ? "/vision/start" : "/vision/stop");

// Projects
export const listProjects = (baseUrl: string) => send(baseUrl, "GET", "/projects/");
export const createProject = (baseUrl: string, input: { name: string; description: string }) =>
  send(baseUrl, "POST", "/projects/", input);
export const updateProject = (
  baseUrl: string,
  input: { projectId: string; name: string; description: string },
) =>
  send(baseUrl, "PUT", `/projects/${id(input.projectId)}`, {
    name: input.name,
    description: input.description,
  });
export const deleteProject = (baseUrl: string, projectId: string) =>
  send(baseUrl, "DELETE", `/projects/${id(projectId)}`);

// Experiments
export const listExperiments = (baseUrl: string, projectId?: string) =>
  send(baseUrl, "GET", projectId ? `/experiments/?project_id=${id(projectId)}` : "/experiments/");
export const createExperiment = (
  baseUrl: string,
  input: { project_id: string; name: string; configuration: JsonRecord },
) => send(baseUrl, "POST", "/experiments/", input);
export const getExperiment = (baseUrl: string, experimentId: string) =>
  send(baseUrl, "GET", `/experiments/${id(experimentId)}`);
export const deleteExperiment = (baseUrl: string, experimentId: string) =>
  send(baseUrl, "DELETE", `/experiments/${id(experimentId)}`);
export const updateExperimentConfiguration = (
  baseUrl: string,
  input: { experimentId: string; configuration: JsonRecord },
) =>
  send(baseUrl, "PUT", `/experiments/${id(input.experimentId)}/configuration`, {
    configuration: input.configuration,
  });
export const updateExperimentStatus = (
  baseUrl: string,
  input: { experimentId: string; status: ExperimentStatus },
) =>
  send(baseUrl, "PATCH", `/experiments/${id(input.experimentId)}/status`, { status: input.status });
export const runExperiment = (baseUrl: string, experimentId: string) =>
  send(baseUrl, "POST", `/experiments/${id(experimentId)}/run`, undefined, RUN_TIMEOUT_MS);
export const getExperimentResults = (baseUrl: string, experimentId: string) =>
  send(baseUrl, "GET", `/experiments/${id(experimentId)}/results`);
