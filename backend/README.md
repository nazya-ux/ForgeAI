# ForgeAI Backend

## Architecture

`backend.main:app` creates the FastAPI application. The runtime module owns the
shared CPU and Vision services, project and experiment managers, experiment
executor, and unified event broker. Projects and experiments are persisted as
individual JSON files under their respective `data/` directories by default.
The experiment manager validates project ownership when its shared
`ProjectManager` is supplied and uses atomic file replacement for updates.

The CPU service owns one `CPUBridge` process. CPU experiments reuse that service
and send only the bridge-supported `RESUME`, `PAUSE`, `STEP`, and `TICK`
commands. The Vision service owns one Vision subprocess; backend mode does not
start a second CPU process. Vision experiment operations are limited to that
service's `start`, `status`, and `stop` methods. Camera capture and gesture
detection remain continuous engine behavior rather than per-experiment
parameterized operations.

## REST endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| `POST` | `/projects/` | Create project |
| `GET` | `/projects/` | List projects |
| `GET` | `/projects/{project_id}` | Retrieve project |
| `PUT` | `/projects/{project_id}` | Update project |
| `DELETE` | `/projects/{project_id}` | Delete empty project |
| `POST` | `/experiments/` | Create experiment (`project_id`, `name`, optional `configuration`) |
| `GET` | `/experiments/?project_id={id}` | List experiments, optionally filtered by project |
| `GET` | `/experiments/{experiment_id}` | Retrieve experiment |
| `PUT` | `/experiments/{experiment_id}/configuration` | Replace configuration before execution |
| `PATCH` | `/experiments/{experiment_id}/status` | Update status with lifecycle validation |
| `POST` | `/experiments/{experiment_id}/run` | Execute configured operation |
| `GET` | `/experiments/{experiment_id}/results` | Retrieve stored result |
| `DELETE` | `/experiments/{experiment_id}` | Delete non-running experiment |

CPU execution configuration:

```json
{"engine": "cpu", "commands": ["STEP", "TICK"]}
```

Vision execution configuration:

```json
{"engine": "vision", "operation": "status"}
```

Vision also accepts `start` and `stop`. Its subprocess can require an available
camera and may continue running after the experiment records the successful
service operation. The service remains shared with `/vision/*`; execution does
not create a second Vision or CPU process.

Unknown projects and experiments return `404`; invalid request shapes are
rejected by FastAPI validation; invalid lifecycle operations and conflicting
execution/deletion return `409`. Projects with experiments cannot be deleted.

## Experiment lifecycle

Experiments begin in `created`. Supported transitions are `created` to
`running`, `failed`, or `cancelled`; and `running` to `completed`, `failed`, or
`cancelled`. Terminal states cannot be reopened. Configurations can only be
changed before execution. Execution stores either a result or the failure
message and sets `started_at`, `completed_at`, and `updated_at` consistently.
Concurrent experiment executions are rejected rather than interleaving access
to the shared engines.

## WebSocket protocols

### CPU stream: `/ws/cpu`

Send JSON actions `GET_STATE`, `SUBSCRIBE`, `UNSUBSCRIBE`, or
`{"action":"COMMAND","command":"STEP"}`. Responses retain the existing
`CPU_STATE`, `SUBSCRIBED`, `UNSUBSCRIBED`, and `ERROR` message formats.

### Unified events: `/ws/events`

Send `{"action":"SUBSCRIBE","event":"gesture.detected"}` or the corresponding
`UNSUBSCRIBE` message. An event message is:

```json
{
  "type": "EVENT",
  "data": {
    "event": "experiment.completed",
    "timestamp": "2026-12-18T12:00:00+00:00",
    "source": "experiment",
    "data": {"experiment_id": "...", "project_id": "...", "status": "completed"}
  }
}
```

All event payloads include `event`, UTC `timestamp`, `source`, and dictionary
`data`. Event delivery is loop-scheduled when emitted from service/background
threads; disconnected subscribers are removed.

Relevant events include `gesture.detected`, `cpu.started`,
`cpu.state_changed`, `cpu.stopped`, project lifecycle events, and experiment
creation, configuration, status, execution-start, completion, failure, and
deletion events.

## Startup, shutdown, and testing

From the repository root, activate an environment with the backend's existing
FastAPI and Uvicorn dependencies, then run:

```powershell
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Application lifespan initializes the event loop reference and stops the shared
Vision and CPU services on shutdown. Existing CPU and event WebSocket behavior
is retained.

Run the backend unit and integration tests with the available Python:

```powershell
python -m unittest backend.tests.test_experiment_manager backend.tests.test_experiment_execution backend.tests.test_experiment_api backend.tests.test_event_broker -v
```

The backend tests use `unittest`; the existing standalone checks can also be
run as modules, for example:

```powershell
python -m backend.tests.test_project_manager
python -m backend.tests.test_cpu_service
python -m backend.tests.test_event_broker
```
