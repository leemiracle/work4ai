<!-- source: DeepWiki mcp.deepwiki.com · repo RhythmicWave/NovelForge · page 7 Workflow System · fetched 2026-11-12 -->

# Workflow System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/endpoints/workflows.py
- backend/app/api/router.py
- backend/app/bootstrap/card_types.py
- backend/app/core/__init__.py
- backend/app/core/config.py
- backend/app/core/startup.py
- backend/app/db/models.py
- backend/app/schemas/wizard.py
- backend/app/services/kg_provider.py
- backend/main.py
- frontend/src/renderer/src/api/workflows.ts

</details>



This page documents the NovelForge workflow system: the data models, event-driven trigger mechanism, node registration, execution engine, and cleanup procedures. It covers the backend runtime only. For the visual editor UI, see [Workflow Studio](#7.1). For how the AI generation pipeline fires the `generate.finished` event that can trigger workflows, see [Content Generation Endpoints](#4.2).

---

## Overview

The workflow system lets users define automation pipelines that run in response to application events (e.g., a card being saved, a project being created, or AI generation finishing). Workflows are expressed as code using a marker-comment DSL, parsed at runtime into an execution plan, and streamed back to the client over SSE.

```mermaid
flowchart TD
    A["Application Event\n(card.saved / project.created / generate.finished)"] --> B["Event Bus\nemit_event()"]
    B --> C["Trigger Matcher\ntriggers_cache on Workflow"]
    C --> D["WorkflowEngine / RunManager"]
    D --> E["WorkflowParser\nmarker_parser.py"]
    E --> F["AsyncExecutor\nasync_executor.py"]
    F --> G["NodeRegistry\nregistered @register_node handlers"]
    F --> H["StateManager\nstate_manager.py"]
    H --> I["WorkflowRun / NodeExecutionState\n(SQLite DB)"]
    F --> J["SSE Stream\n/workflows/{id}/execute-stream"]
```

Sources: [backend/app/core/startup.py:1-134](), [backend/app/api/endpoints/workflows.py:449-652](), [backend/app/db/models.py:157-301]()

---

## Data Models

Three tables represent the workflow system's persistent state.

### `Workflow`

Stores the workflow definition and metadata.

| Field | Type | Description |
|---|---|---|
| `id` | int | Primary key |
| `name` | str | Display name (indexed) |
| `description` | str? | Optional description |
| `dsl_version` | int | Always `2` for code-style workflows |
| `is_built_in` | bool | Whether this is a built-in workflow |
| `is_active` | bool | Whether this workflow is enabled |
| `definition_code` | str | The workflow source code (marker-comment DSL) |
| `is_template` | bool | Whether it can be used as a project template |
| `template_category` | str? | Template grouping label |
| `keep_run_history` | bool | `True` = persist runs for 30 days; `False` = short-term only |
| `triggers_cache` | JSON? | Cached trigger config extracted from `definition_code` |
| `created_at` / `updated_at` | datetime | Timestamps |

`triggers_cache` is the key field for event routing. It holds a list of trigger descriptors like:

```json
[
  {
    "event": "project.created",
    "match": { "template": "snowflake" }
  }
]
```

This cache is rebuilt by `sync_triggers_cache` every time `definition_code` changes, avoiding the need to re-parse all workflows on every event.

Sources: [backend/app/db/models.py:157-206]()

### `WorkflowRun`

One record per execution attempt.

| Field | Type | Description |
|---|---|---|
| `id` | int | Primary key |
| `workflow_id` | int | FK → `Workflow` |
| `status` | str | `queued` \| `running` \| `succeeded` \| `failed` \| `cancelled` \| `paused` \| `timeout` |
| `scope_json` | JSON? | Contextual scope (e.g., project ID, card ID) passed at trigger time |
| `params_json` | JSON? | Additional runtime parameters |
| `idempotency_key` | str? | Prevents duplicate runs within a time window |
| `state_json` | JSON? | Runtime variable state (used for pause/resume) |
| `error_json` | JSON? | Error details on failure |
| `max_execution_time` | int? | Timeout in seconds; `None` = unlimited |
| `created_at` / `started_at` / `finished_at` | datetime? | Lifecycle timestamps |
| `summary_json` | JSON? | Post-execution summary |

Sources: [backend/app/db/models.py:209-236]()

### `NodeExecutionState`

One record per node per run, enabling fine-grained progress tracking and checkpoint-based resume.

| Field | Type | Description |
|---|---|---|
| `run_id` | int | FK → `WorkflowRun` |
| `node_id` | str | Node identifier from the DSL |
| `node_type` | str | Registered node type string |
| `status` | str | `idle` \| `pending` \| `running` \| `success` \| `error` \| `skipped` |
| `progress` | int | 0–100 integer |
| `outputs_json` | JSON? | Captured node outputs (used for resume) |
| `error_message` | str? | Node-level error text |
| `checkpoint_json` | JSON? | Lightweight position metadata for resume (`percent`, `message`, `data`) |

A unique constraint on `(run_id, node_id)` ensures one state record per node per run.

Sources: [backend/app/db/models.py:239-301]()

### Model Relationships

```mermaid
erDiagram
    Workflow {
        int id PK
        str name
        str definition_code
        bool is_active
        json triggers_cache
        bool keep_run_history
    }
    WorkflowRun {
        int id PK
        int workflow_id FK
        str status
        json scope_json
        str idempotency_key
        json state_json
    }
    NodeExecutionState {
        int id PK
        int run_id FK
        str node_id
        str node_type
        str status
        int progress
        json outputs_json
        json checkpoint_json
    }
    Workflow ||--o{ WorkflowRun : "runs"
    WorkflowRun ||--o{ NodeExecutionState : "node_states"
```

Sources: [backend/app/db/models.py:157-301]()

---

## Startup Lifecycle

The `startup()` function in `backend/app/core/startup.py` runs in the FastAPI `lifespan` context and performs workflow-related initialization in a fixed sequence.

**Startup sequence for the workflow system:**

```mermaid
sequenceDiagram
    participant L as "lifespan() main.py"
    participant S as "startup() startup.py"
    participant EH as "register_event_handlers()"
    participant WN as "register_workflow_nodes()"
    participant ZR as "cleanup_zombie_runs()"
    participant CL as "cleanup_expired_runs() cleanup.py"

    L->>S: startup()
    S->>EH: discover_event_handlers()
    Note over EH: imports app.services.*\nregisters @on_event handlers
    S->>WN: discover_workflow_nodes()
    Note over WN: scans for @register_node decorators\npopulates NodeRegistry
    S->>ZR: cleanup_zombie_runs()
    Note over ZR: sets status=failed for\nall status=running runs
    L->>CL: cleanup_expired_runs(session)
    Note over CL: deletes old runs\nper WorkflowSettings.retention_persistent_days
```

Sources: [backend/app/core/startup.py:40-123](), [backend/main.py:30-49]()

### Zombie Run Cleanup

`cleanup_zombie_runs()` queries all `WorkflowRun` records with `status == "running"` and marks them as `"failed"` with an error message of `"服务器重启，运行中断"`. This handles the case where the server crashed mid-execution.

`cleanup_expired_runs()` (from `app.services.workflow.cleanup`) separately purges old run records according to the retention policy configured in `WorkflowSettings.retention_persistent_days` (default: 30 days, set via env var `WORKFLOW_RETENTION_PERSISTENT_DAYS`).

Sources: [backend/app/core/startup.py:64-94](), [backend/main.py:37-46](), [backend/app/core/config.py:173-184]()

---

## Event System and Triggers

Workflows are triggered by application events emitted via `emit_event()`. The trigger matching logic reads `triggers_cache` from the `Workflow` table to find which workflows should respond to a given event.

### Supported Trigger Events

| Event Name | Fired When |
|---|---|
| `card.saved` / `onsave` | A card is created or updated |
| `project.created` | A project is newly created |
| `generate.finished` | AI content generation completes |

### Trigger Cache Synchronization

`sync_triggers_cache` (from `app.services.workflow.trigger_extractor`) is called whenever a workflow is created or its `definition_code` is updated. It parses the DSL code to extract trigger declarations and writes the structured result back to `Workflow.triggers_cache`. This means the cache is always derived from and consistent with the code — the code is the single source of truth.

```mermaid
flowchart LR
    A["Workflow.definition_code\n(DSL source)"] --> B["sync_triggers_cache()\ntrigger_extractor.py"]
    B --> C["Workflow.triggers_cache\n(JSON column)"]
    C --> D["Event dispatcher\n(at runtime)"]
```

`sync_triggers_cache` is called from:
- `POST /workflows` — on creation
- `PUT /workflows/{id}` — on update
- `POST /workflows/parse` — on code parse
- `POST /workflows/from-template/{id}` — on template instantiation

Sources: [backend/app/api/endpoints/workflows.py:184-191](), [backend/app/api/endpoints/workflows.py:239-258]()

### Project Template Discovery

`GET /workflows/project-templates` scans all active workflows whose `triggers_cache` contains an entry with `"event": "project.created"` and returns a list of workflow IDs and their `match.template` identifiers. The frontend uses this to populate the template selector in the project creation dialog.

Sources: [backend/app/api/endpoints/workflows.py:193-227]()

---

## Node Discovery and Registration

Workflow nodes are registered at startup through Python's decorator pattern. `discover_workflow_nodes()` (called from `startup()`) scans the `app.services.workflow` package and triggers the `@register_node` decorators, which insert node metadata into the `NodeRegistry`.

Each registered node declares:
- A **type string** (e.g., `"Novel.Load"`, `"Card.BatchUpsert"`)
- A **category** and **label** for the UI
- An **input model** and **output model** (Pydantic classes) — these generate the `input_schema` and `output_schema` served to the frontend

```mermaid
flowchart TD
    A["discover_workflow_nodes()\nstartup.py"] --> B["NodeRegistry\nregistry.py"]
    B --> C["@register_node decorated classes\n(scanned from app.services.workflow.*)"]
    C --> D["NodeMetadata\n{type, category, label, input_schema, output_schema}"]
    D --> E["GET /nodes/types\n→ NodeTypesResponse"]
    D --> F["GET /nodes/{node_type}/metadata"]
    D --> G["GET /workflow-node-types/categories"]
```

The frontend calls `GET /nodes/types` to populate the node library panel in Workflow Studio.

Sources: [backend/app/core/startup.py:54-61](), [backend/app/api/endpoints/workflows.py:75-166]()

---

## Execution Engine

### Execution Flow

When a client calls `GET /workflows/{workflow_id}/execute-stream`, the backend:

1. Fetches the `Workflow` record and checks `is_active` and non-empty `definition_code`
2. Creates or reuses a `WorkflowRun` record (idempotency key: `manual_exec:{workflow_id}:{5-second_window}`)
3. Parses the code with `WorkflowParser` (from `app.services.workflow.parser.marker_parser`)
4. Instantiates `AsyncExecutor` with a `StateManager`
5. Registers the executor in the module-level `_running_executors` dict (keyed by `run_id`)
6. Streams SSE events as nodes execute

```mermaid
sequenceDiagram
    participant C as "Client"
    participant API as "GET /workflows/{id}/execute-stream"
    participant RM as "RunManager"
    participant P as "WorkflowParser"
    participant E as "AsyncExecutor"
    participant SM as "StateManager"
    participant DB as "WorkflowRun / NodeExecutionState"

    C->>API: GET execute-stream
    API->>RM: create_run(workflow_id, idempotency_key)
    RM->>DB: INSERT WorkflowRun (status=running)
    API->>P: parser.parse(code)
    P-->>API: ExecutionPlan (statements)
    API->>E: AsyncExecutor(session, state_manager, run_id)
    API-->>C: SSE: {type: run_started, run_id: N}
    loop "for each node"
        E-->>C: SSE: {type: start, statement: ...}
        E->>SM: persist NodeExecutionState
        E-->>C: SSE: {type: progress, percent: N}
        E-->>C: SSE: {type: complete, result: ...}
    end
    E->>SM: update_run_status(run_id, succeeded)
    API-->>C: SSE: {type: end}
```

Sources: [backend/app/api/endpoints/workflows.py:449-652]()

### SSE Event Types

| `type` field | When fired | Extra fields |
|---|---|---|
| `run_started` | Immediately after run record is created | `run_id` |
| `start` | When a node begins executing | `statement` |
| `progress` | Periodic node progress | `percent`, `message`, `statement` |
| `complete` | Node finished successfully | `result`, `statement` |
| `error` | Node or engine error | `error`, `statement` |
| `paused` | Engine paused (pause API called) | `message` |
| `end` | All nodes completed | `message` |

### Pause and Resume

`_running_executors` (a module-level `dict[int, AsyncExecutor]`) stores active executor instances. Calling `POST /workflows/runs/{run_id}/pause`:
1. Looks up the executor by `run_id`
2. Calls `executor.pause()` (synchronous, immediately sets a flag)
3. Updates `WorkflowRun.status = "paused"` in the database

`POST /workflows/runs/{run_id}/resume` delegates to `RunManager.resume_run()`, which re-calls `execute-stream` with `resume=True` and the existing `run_id`. On resume, `ExecutionState.clear_node_states()` is **not** called; the existing `NodeExecutionState` records are read to restore previously-completed node outputs.

`POST /workflows/runs/{run_id}/cancel` delegates to `RunManager.cancel_run()`.

Sources: [backend/app/api/endpoints/workflows.py:392-446](), [backend/app/api/endpoints/workflows.py:550-565]()

---

## API Endpoints

### Workflow CRUD

| Method | Path | Description |
|---|---|---|
| `GET` | `/workflows` | List all workflows |
| `POST` | `/workflows` | Create workflow (triggers `sync_triggers_cache`) |
| `GET` | `/workflows/{id}` | Get single workflow |
| `PUT` | `/workflows/{id}` | Update workflow (triggers `sync_triggers_cache`) |
| `DELETE` | `/workflows/{id}` | Delete workflow and runs (cascade) |

### Run Management

| Method | Path | Description |
|---|---|---|
| `GET` | `/workflows/{id}/execute-stream` | Execute workflow (SSE stream) |
| `POST` | `/workflows/runs/{run_id}/cancel` | Cancel a running workflow |
| `POST` | `/workflows/runs/{run_id}/pause` | Pause a running workflow |
| `POST` | `/workflows/runs/{run_id}/resume` | Resume a paused workflow |
| `GET` | `/workflows/{id}/runs` | List runs for a workflow |
| `GET` | `/runs` | List all runs (all workflows) |
| `GET` | `/workflows/runs/{run_id}` | Get a single run |
| `GET` | `/workflows/runs/{run_id}/status` | Get run + node states |
| `DELETE` | `/workflows/runs/{run_id}` | Delete run (must not be `running`) |

### Node Type Discovery

| Method | Path | Description |
|---|---|---|
| `GET` | `/nodes/types` | All node types with schemas (`NodeTypesResponse`) |
| `GET` | `/nodes/{node_type}/metadata` | Single node metadata and output field list |
| `GET` | `/workflow-node-types/categories` | Node types grouped by category |

### Code Workflow Utilities

| Method | Path | Description |
|---|---|---|
| `POST` | `/workflows/parse` | Parse/validate DSL code; returns statement list |
| `POST` | `/workflows/rename-variable` | Rename a variable and update all references |
| `POST` | `/workflows/code` | Create workflow from code |
| `GET` | `/workflows/{id}/code` | Retrieve code + revision hash |
| `POST` | `/workflows/{id}/patch` | Apply patch ops with revision check |
| `POST` | `/workflows/{id}/validate` | Full static analysis (types, expressions) |
| `GET` | `/workflows/project-templates` | Workflows usable as project creation templates |
| `GET` | `/workflows/templates` | Workflows marked `is_template=True` |
| `POST` | `/workflows/from-template/{id}` | Instantiate a template as a new workflow |

Sources: [backend/app/api/endpoints/workflows.py:70-973]()

### WorkflowHeaderMiddleware

`WorkflowHeaderMiddleware` (from `app.core.middleware.workflow`) is added before CORS in `main.py`. It injects the `X-Workflows-Started` response header (declared in `expose_headers`) so clients can detect when a request triggered background workflow execution.

Sources: [backend/main.py:62-73]()

---

## Code Structure Map

```mermaid
graph TD
    subgraph "API Layer"
        EP["app/api/endpoints/workflows.py\nrouter: APIRouter"]
    end

    subgraph "Service Layer"
        WS["app/services/workflow/\n__init__.py"]
        RM["RunManager"]
        ENG["engine/\nasync_executor.py\nstate_manager.py\nexecution_state.py"]
        PARSE["parser/\nmarker_parser.py\nmarker_renamer.py"]
        REG["registry.py\nNodeRegistry\ndiscover_workflow_nodes()"]
        TE["trigger_extractor.py\nsync_triggers_cache()"]
        VAL["validator.py\nvalidate_workflow()"]
        CL["cleanup.py\ncleanup_expired_runs()"]
        PATCH["patcher.py\nexecute_patch_with_validation()"]
    end

    subgraph "Core Layer"
        EVT["app/core/events.py\nemit_event()\non_event()"]
        SU["app/core/startup.py\nstartup()\ncleanup_zombie_runs()"]
        MW["app/core/middleware/workflow.py\nWorkflowHeaderMiddleware"]
        CFG["app/core/config.py\nWorkflowSettings"]
    end

    subgraph "Data Layer"
        MDL["app/db/models.py\nWorkflow\nWorkflowRun\nNodeExecutionState"]
    end

    EP --> WS
    EP --> RM
    EP --> ENG
    EP --> PARSE
    EP --> TE
    EP --> VAL
    EP --> PATCH
    WS --> REG
    WS --> RM
    ENG --> MDL
    REG --> EVT
    SU --> REG
    SU --> EVT
    MDL --> MDL
```

Sources: [backend/app/api/endpoints/workflows.py:1-30](), [backend/app/core/startup.py:1-62](), [backend/app/api/router.py:1-30]()