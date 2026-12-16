<!-- source: DeepWiki mcp.deepwiki.com · repo windmill-labs/windmill · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/rust-client-check.yml](.github/workflows/rust-client-check.yml)
- [.github/workflows/rust_on_release.yml](.github/workflows/rust_on_release.yml)
- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [backend/Cargo.lock](backend/Cargo.lock)
- [backend/Cargo.toml](backend/Cargo.toml)
- [backend/ee-repo-ref.txt](backend/ee-repo-ref.txt)
- [backend/parsers/windmill-parser-yaml/src/lib.rs](backend/parsers/windmill-parser-yaml/src/lib.rs)
- [backend/src/main.rs](backend/src/main.rs)
- [backend/src/monitor.rs](backend/src/monitor.rs)
- [backend/tests/instance_config.rs](backend/tests/instance_config.rs)
- [backend/tests/worker.rs](backend/tests/worker.rs)
- [backend/windmill-api-settings/src/lib.rs](backend/windmill-api-settings/src/lib.rs)
- [backend/windmill-api/Cargo.toml](backend/windmill-api/Cargo.toml)
- [backend/windmill-api/openapi.yaml](backend/windmill-api/openapi.yaml)
- [backend/windmill-api/src/apps.rs](backend/windmill-api/src/apps.rs)
- [backend/windmill-api/src/flows.rs](backend/windmill-api/src/flows.rs)
- [backend/windmill-api/src/jobs.rs](backend/windmill-api/src/jobs.rs)
- [backend/windmill-api/src/lib.rs](backend/windmill-api/src/lib.rs)
- [backend/windmill-api/src/scripts.rs](backend/windmill-api/src/scripts.rs)
- [backend/windmill-common/Cargo.toml](backend/windmill-common/Cargo.toml)
- [backend/windmill-common/src/flows.rs](backend/windmill-common/src/flows.rs)
- [backend/windmill-common/src/global_settings.rs](backend/windmill-common/src/global_settings.rs)
- [backend/windmill-common/src/instance_config.rs](backend/windmill-common/src/instance_config.rs)
- [backend/windmill-common/src/jobs.rs](backend/windmill-common/src/jobs.rs)
- [backend/windmill-common/src/lib.rs](backend/windmill-common/src/lib.rs)
- [backend/windmill-common/src/scripts.rs](backend/windmill-common/src/scripts.rs)
- [backend/windmill-common/src/utils.rs](backend/windmill-common/src/utils.rs)
- [backend/windmill-common/src/worker.rs](backend/windmill-common/src/worker.rs)
- [backend/windmill-queue/src/jobs.rs](backend/windmill-queue/src/jobs.rs)
- [backend/windmill-runtime-nativets/Cargo.toml](backend/windmill-runtime-nativets/Cargo.toml)
- [backend/windmill-runtime-nativets/build.rs](backend/windmill-runtime-nativets/build.rs)
- [backend/windmill-runtime-nativets/src/lib.rs](backend/windmill-runtime-nativets/src/lib.rs)
- [backend/windmill-runtime-nativets/src/runtime.js](backend/windmill-runtime-nativets/src/runtime.js)
- [backend/windmill-runtime-nativets/src/smoke_tests.rs](backend/windmill-runtime-nativets/src/smoke_tests.rs)
- [backend/windmill-runtime-nativets/tests/no_network.rs](backend/windmill-runtime-nativets/tests/no_network.rs)
- [backend/windmill-runtime-nativets/tests/otel_e2e.rs](backend/windmill-runtime-nativets/tests/otel_e2e.rs)
- [backend/windmill-runtime-nativets/tests/otel_init.rs](backend/windmill-runtime-nativets/tests/otel_init.rs)
- [backend/windmill-worker/Cargo.toml](backend/windmill-worker/Cargo.toml)
- [backend/windmill-worker/src/ansible_executor.rs](backend/windmill-worker/src/ansible_executor.rs)
- [backend/windmill-worker/src/bash_executor.rs](backend/windmill-worker/src/bash_executor.rs)
- [backend/windmill-worker/src/bun_executor.rs](backend/windmill-worker/src/bun_executor.rs)
- [backend/windmill-worker/src/common.rs](backend/windmill-worker/src/common.rs)
- [backend/windmill-worker/src/csharp_executor.rs](backend/windmill-worker/src/csharp_executor.rs)
- [backend/windmill-worker/src/deno_executor.rs](backend/windmill-worker/src/deno_executor.rs)
- [backend/windmill-worker/src/global_cache.rs](backend/windmill-worker/src/global_cache.rs)
- [backend/windmill-worker/src/go_executor.rs](backend/windmill-worker/src/go_executor.rs)
- [backend/windmill-worker/src/java_executor.rs](backend/windmill-worker/src/java_executor.rs)
- [backend/windmill-worker/src/lib.rs](backend/windmill-worker/src/lib.rs)
- [backend/windmill-worker/src/nu_executor.rs](backend/windmill-worker/src/nu_executor.rs)
- [backend/windmill-worker/src/php_executor.rs](backend/windmill-worker/src/php_executor.rs)
- [backend/windmill-worker/src/python_executor.rs](backend/windmill-worker/src/python_executor.rs)
- [backend/windmill-worker/src/result_processor.rs](backend/windmill-worker/src/result_processor.rs)
- [backend/windmill-worker/src/ruby_executor.rs](backend/windmill-worker/src/ruby_executor.rs)
- [backend/windmill-worker/src/rust_executor.rs](backend/windmill-worker/src/rust_executor.rs)
- [backend/windmill-worker/src/worker.rs](backend/windmill-worker/src/worker.rs)
- [backend/windmill-worker/src/worker_flow.rs](backend/windmill-worker/src/worker_flow.rs)
- [backend/windmill-worker/src/worker_lockfiles.rs](backend/windmill-worker/src/worker_lockfiles.rs)
- [benchmarks/lib.ts](benchmarks/lib.ts)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [frontend/README_DEV.md](frontend/README_DEV.md)
- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [frontend/src/lib/components/InstanceSetting.svelte](frontend/src/lib/components/InstanceSetting.svelte)
- [frontend/src/lib/components/InstanceSettings.svelte](frontend/src/lib/components/InstanceSettings.svelte)
- [frontend/src/lib/components/instanceSettings.ts](frontend/src/lib/components/instanceSettings.ts)
- [lsp/Pipfile](lsp/Pipfile)
- [openflow.openapi.yaml](openflow.openapi.yaml)
- [python-client/wmill/pyproject.toml](python-client/wmill/pyproject.toml)
- [rust-client/.gitignore](rust-client/.gitignore)
- [rust-client/Cargo.proto.toml](rust-client/Cargo.proto.toml)
- [rust-client/README.md](rust-client/README.md)
- [rust-client/dev.nu](rust-client/dev.nu)
- [rust-client/src/lib.rs](rust-client/src/lib.rs)
- [rust-client/src/maybe_future.rs](rust-client/src/maybe_future.rs)
- [rust-client/src/tests.rs](rust-client/src/tests.rs)
- [typescript-client/package.json](typescript-client/package.json)
- [version.txt](version.txt)

</details>



Windmill is an open-source workflow automation platform built with Rust (backend) and SvelteKit (frontend) that executes scripts in 13+ languages and orchestrates complex workflows through its OpenFlow engine. The platform transforms code into auto-generated UIs, REST APIs, and scheduled jobs within a multi-tenant workspace architecture.

For local development setup, docker-compose configuration, and repository conventions, see [Getting Started and Local Development](#1.1). For a comprehensive guide to the top-level directories and crates, see [Repository Map](#1.2).

## Core Execution Model

Windmill operates on three primary abstractions:

1. **Scripts** - Individual code units stored in PostgreSQL (`script` table) with auto-inferred JSON schemas from function signatures using language parsers (`parsers/windmill-parser-*/`)
2. **Flows** - OpenFlow workflow definitions ([openflow.openapi.yaml:22-520]()) composed of modules that execute sequentially or in parallel, with state tracked in `flow_status` JSONB column
3. **Apps** - Grid-based UIs (`frontend/src/lib/components/apps/`) that bind components to scripts/flows via JavaScript expressions

All execution happens asynchronously: API requests insert jobs into PostgreSQL `queue` table, workers poll using `SELECT FOR UPDATE SKIP LOCKED`, execute in sandboxed environments, and store results in `completed_job` table or S3.

Sources: [backend/windmill-api/openapi.yaml:1-100](), [backend/windmill-queue/src/jobs.rs:1-200](), [backend/windmill-worker/src/worker.rs:1-300]()

## Multi-Language Execution Architecture

The platform supports 13 languages through dedicated executor modules in `backend/windmill-worker/src/`:

| Language | Executor Function | Dependency Manager | Sandbox |
|----------|------------------|-------------------|---------|
| Python | `handle_python_job()` | uv/pip with lockfile cache | nsjail |
| TypeScript (Deno) | `handle_deno_job()` | deno.lock + import map | native Deno permissions |
| TypeScript (Bun) | `handle_bun_job()` | bun.lockb with pre-bundling | nsjail |
| Go | `handle_go_job()` | go.mod with module cache | unshare namespaces |
| Bash/PowerShell | `handle_bash_job()` / `handle_powershell_job()` | N/A | nsjail |
| Rust | `handle_rust_job()` | Cargo.toml with sccache | native |
| PostgreSQL/MySQL/etc | `do_postgresql()` / `do_mysql()` | Direct DB execution | N/A |

Each executor follows the same pattern: (1) parse dependencies from code, (2) generate lockfile, (3) check cache (`pip_resolution_cache` table), (4) install if needed, (5) execute in sandbox, (6) capture result. Workers maintain local caches in `/tmp/windmill/cache/` and optionally sync to S3 in enterprise edition.

Sources: [backend/windmill-worker/src/python_executor.rs:1-100](), [backend/windmill-worker/src/bun_executor.rs:1-100](), [backend/windmill-worker/src/go_executor.rs:1-100](), [backend/Cargo.toml:89-106]()

## System Architecture

### Three-Tier Architecture with Code Mappings

```mermaid
graph TB
    subgraph Clients["Client Layer"]
        Browser["Browser<br/>SvelteKit App<br/>frontend/src/routes"]
        TSClient["TypeScript SDK<br/>typescript-client/"]
        PyClient["Python SDK<br/>python-client/wmill/"]
        PSClient["PowerShell SDK<br/>powershell-client/"]
    end
    
    subgraph API["API Server (Port 8000)"]
        AxumRouter["axum::Router<br/>windmill-api/src/lib.rs"]
        JobsAPI["jobs.rs::run_job()"]
        ScriptsAPI["scripts.rs::create_script()"]
        FlowsAPI["flows.rs::create_flow()"]
        WorkspaceAPI["workspaces.rs"]
    end
    
    subgraph Queue["Job Queue Manager"]
        PushFn["queue::push()<br/>windmill-queue/src/jobs.rs"]
        PullFn["queue::pull()<br/>windmill-queue/src/lib.rs"]
        QueueTable[("PostgreSQL<br/>queue table<br/>FOR UPDATE SKIP LOCKED")]
    end
    
    subgraph Worker["Worker Pool"]
        WorkerLoop["worker.rs::run_worker()"]
        HandleJob["worker.rs::handle_queued_job()"]
        PythonExec["python_executor.rs::handle_python_job()"]
        BunExec["bun_executor.rs::handle_bun_job()"]
        FlowExec["worker_flow.rs::handle_flow()"]
    end
    
    subgraph Storage["Persistence"]
        PostgreSQL[("PostgreSQL<br/>script/flow/queue<br/>completed_job tables")]
        S3Store[("S3 Compatible<br/>s3_helpers.rs<br/>Large results >2MB")]
    end
    
    Browser -->|"POST /api/w/:workspace/jobs/run/p/:path"| AxumRouter
    TSClient -->|"HTTP Client"| AxumRouter
    
    AxumRouter --> JobsAPI
    AxumRouter --> ScriptsAPI
    AxumRouter --> FlowsAPI
    
    JobsAPI --> PushFn
    PushFn -->|"INSERT"| QueueTable
    
    WorkerLoop -->|"poll"| PullFn
    PullFn -->|"SELECT"| QueueTable
    
    PullFn --> HandleJob
    HandleJob --> PythonExec
    HandleJob --> BunExec
    HandleJob --> FlowExec
    
    HandleJob -->|"INSERT"| PostgreSQL
    HandleJob -->|"upload_artifact"| S3Store
```
Sources: [backend/windmill-api/src/jobs.rs:1-100](), [backend/windmill-queue/src/jobs.rs:1-200](), [backend/windmill-worker/src/worker.rs:1-300](), [backend/Cargo.toml:7-34]()

The platform consists of three Rust workspace crates: `windmill-api` (HTTP server using Axum), `windmill-queue` (job queueing logic), and `windmill-worker` (execution runtime). The `windmill-common` crate provides shared utilities.

### Request Flow: Script Execution

1. Client calls `POST /api/w/{workspace}/jobs/run/p/{path}` -> `jobs.rs::run_job()` [backend/windmill-api/src/jobs.rs:1000-1100]()
2. API validates permissions, resolves script hash from `script` table
3. Calls `windmill_queue::push()` [backend/windmill-queue/src/jobs.rs:500-600]() which inserts into `queue` table
4. Worker polls via `windmill_queue::pull()` [backend/windmill-queue/src/lib.rs:47]() using `SELECT FOR UPDATE SKIP LOCKED`
5. Worker calls `handle_queued_job()` [backend/windmill-worker/src/worker.rs:800-1000]() which dispatches to language-specific executor
6. Result written to `completed_job` table or S3 via `upload_artifact_to_store()` [backend/windmill-common/src/s3_helpers.rs:1-100]()

Sources: [backend/windmill-api/src/jobs.rs:1-100](), [backend/windmill-queue/src/jobs.rs:1-200](), [backend/windmill-worker/src/worker.rs:1-300]()

## Domain Model

### Core Entities with Code References

| Entity | PostgreSQL Schema | API Handler | Frontend Component |
|--------|-------------------|-------------|-------------------|
| **Script** | `script(hash, path, content, schema)` | `scripts.rs::create_script()` | `ScriptEditor.svelte` |
| **Flow** | `flow(path, value JSONB)` + `flow_version` | `flows.rs::create_flow()` | `FlowEditor.svelte` |
| **App** | `app(path, value JSONB, policy JSONB)` | `apps.rs::create_app()` | `AppEditor.svelte` |
| **Job** | `queue(id, workspace_id, job_kind)` -> `completed_job` | `jobs.rs::run_job()` | `JobLoader.svelte` |
| **Resource** | `resource(path, value JSONB, resource_type)` | `resources.rs::create_resource()` | `ResourceEditor.svelte` |
| **Variable** | `variable(path, value, is_secret)` | `variables.rs::create_variable()` | `VariableEditor.svelte` |
| **Schedule** | `schedule(path, schedule, timezone)` | `schedule.rs::create_schedule()` | `ScheduleEditor.svelte` |
| **Workspace** | `workspace(id, name)` + `workspace_settings` | `workspaces.rs::create_workspace()` | `WorkspaceSettings.svelte` |

All entities are workspace-scoped with foreign key `workspace_id`. Path-based resources use format `u/{user}/{name}` or `f/{folder}/{name}`. The `script` table stores code with SHA-256 hash, while `flow` and `app` store entire definitions as JSONB.

Sources: [backend/windmill-api/src/scripts.rs:1-33](), [backend/windmill-api/src/flows.rs:1-33]()

## Job Execution Pipeline

### Execution Flow with Function Calls

```mermaid
sequenceDiagram
    participant Client
    participant JobsAPI["jobs.rs"]
    participant PushQueue["queue::push()"]
    participant QueueTable["queue table"]
    participant PullQueue["queue::pull()"]
    participant Worker["worker.rs"]
    participant Executor["*_executor.rs"]
    participant CompletedTable["completed_job"]
    
    Client->>JobsAPI: "POST /w/:ws/jobs/run/p/:path"
    JobsAPI->>JobsAPI: "get_latest_hash_for_path()"
    JobsAPI->>PushQueue: "push(PushArgs)"
    PushQueue->>QueueTable: "INSERT (workspace_id, job_kind, args)"
    PushQueue-->>JobsAPI: "job_id (Uuid)"
    JobsAPI-->>Client: "201 Created {id}"
    
    Worker->>PullQueue: "pull(workspace, tags)"
    PullQueue->>QueueTable: "SELECT FOR UPDATE SKIP LOCKED WHERE scheduled_for <= NOW()"
    QueueTable-->>PullQueue: "PulledJob"
    PullQueue-->>Worker: "job details"
    
    Worker->>Worker: "handle_queued_job(job) create /tmp/windmill/:job_id"
    
    alt Python Job
        Worker->>Executor: "handle_python_job(job)"
        Executor->>Executor: "generate_lockfile() install via uv"
    else Bun Job
        Worker->>Executor: "handle_bun_job(job)"
        Executor->>Executor: "gen_lockfile() bun install"
    else Flow Job
        Worker->>Executor: "handle_flow(job)"
        Executor->>PushQueue: "push child jobs"
    end
    
    Executor-->>Worker: "result/error"
    
    Worker->>CompletedTable: "INSERT (result, duration, mem_peak)"
    Worker->>QueueTable: "DELETE WHERE id = :job_id"
    
    Client->>JobsAPI: "GET /w/:ws/jobs/completed/:id"
    JobsAPI->>CompletedTable: "SELECT * WHERE id = :id"
    CompletedTable-->>JobsAPI: "CompletedJob"
    JobsAPI-->>Client: "{result, logs}"
```
Sources: [backend/windmill-api/src/jobs.rs:800-1000](), [backend/windmill-queue/src/jobs.rs:400-600](), [backend/windmill-worker/src/worker.rs:600-800](), [backend/windmill-queue/src/lib.rs:47]()

Key implementation details:
- `queue::pull()` uses PostgreSQL advisory locks via `SELECT FOR UPDATE SKIP LOCKED` [backend/windmill-queue/src/lib.rs:47]()
- Workers poll every 50ms (configurable via `SLEEP_QUEUE` env var) [backend/windmill-worker/src/worker.rs:400-500]()
- Job working directory is `/tmp/windmill/{job_id}` on Linux, cleaned up after completion unless `KEEP_JOB_DIR=true`
- Results >2MB are uploaded to S3 via `upload_artifact_to_store()` and database stores S3 key [backend/windmill-common/src/s3_helpers.rs:200-300]()
- Python dependencies cached in `pip_resolution_cache` table, Go modules in `GOCACHE`, TypeScript in `DENO_CACHE_DIR` [backend/windmill-worker/src/worker_lockfiles.rs:1-100]()

## Technology Stack

### Backend Dependencies (Rust)
- `tokio = "1.46.1"` - Async runtime with multi-threaded work stealing scheduler [backend/Cargo.toml:226]()
- `axum = "0.7"` - HTTP server framework with routing macros [backend/Cargo.toml:221]()
- `sqlx = "0.8.0"` - Async PostgreSQL client with compile-time query checking [backend/Cargo.toml:324-333]()
- `tower-http = "0.6"` - Middleware for CORS, tracing, compression [backend/Cargo.toml:229]()
- `deno_core = "0.336.0"` - V8 JavaScript runtime for TypeScript execution [backend/Cargo.toml:294]()

### Frontend Dependencies (TypeScript)
- `svelte = "5.55.7"` - Reactive UI framework with runes API [frontend/package.json:148]()
- `@sveltejs/kit = "2.69.1"` - Full-stack framework with file-based routing [frontend/package.json:29]()
- `vite = "8.2.0"` - Fast bundler with HMR [frontend/package.json:63]()
- `monaco-editor = "@codingame/monaco-vscode-editor-api@25.0.0"` [frontend/package.json:130]()
- `yjs = "13.6.7"` - CRDT for concurrent editing [frontend/package.json:119]()

Sources: [backend/Cargo.toml:186-380](), [frontend/package.json:22-165]()

## OpenFlow Workflow Engine

OpenFlow workflows are defined as `FlowValue` structs [openflow.openapi.yaml:42-114]() stored in the `flow` table's `value` JSONB column. The worker processes flows via `handle_flow()` [backend/windmill-worker/src/worker_flow.rs:1-100]().

### FlowValue Structure and Implementation

```mermaid
graph TB
    FlowValue["FlowValue struct<br/>flows.rs::FlowValue"]
    
    FlowValue --> Modules["modules: Vec<FlowModule>"]
    FlowValue --> FailureModule["failure_module: Option<FlowModule>"]
    FlowValue --> PreprocessorModule["preprocessor_module: Option<FlowModule>"]
    
    Modules --> Module1["FlowModule {id, value}"]
    Module1 --> ModuleValue["FlowModuleValue enum"]
    
    ModuleValue --> RawScript["RawScript<br/>{language, content, input_transforms}"]
    ModuleValue --> PathScript["PathScript<br/>{path: 'u/user/script'}"]
    ModuleValue --> PathFlow["PathFlow<br/>{path: 'f/folder/flow'}"]
    ModuleValue --> ForloopFlow["ForloopFlow<br/>{iterator, modules, parallel}"]
    ModuleValue --> WhileloopFlow["WhileloopFlow<br/>{skip_failure, modules}"]
    ModuleValue --> BranchOne["BranchOne<br/>{branches[{expr, modules}]}"]
    ModuleValue --> BranchAll["BranchAll<br/>{branches[modules], parallel}"]
    ModuleValue --> Identity["Identity<br/>(pass-through)"]
    
    Module1 --> Controls["Optional Controls"]
    Controls --> Retry["retry: Retry<br/>{constant/exponential}"]
    Controls --> Suspend["suspend: Suspend<br/>{required_events}"]
    Controls --> StopAfterIf["stop_after_if: StopAfterIf<br/>{expr, skip_if_stopped}"]
    Controls --> SkipIf["skip_if: {expr}"]
    Controls --> CacheTTL["cache_ttl: u32"]
```
Sources: [openflow.openapi.yaml:22-520](), [backend/windmill-worker/src/worker_flow.rs:1-300]()

## Frontend IDE Components

The frontend provides three main editors built with SvelteKit and Monaco: ScriptBuilder, FlowBuilder, and AppEditor.

### ScriptBuilder Architecture

```mermaid
graph TB
    ScriptBuilder["ScriptBuilder.svelte<br/>frontend/src/lib/components/"]
    
    ScriptBuilder --> Editor["Editor.svelte<br/>Monaco wrapper"]
    ScriptBuilder --> SchemaForm["SchemaForm.svelte<br/>Dynamic parameter form"]
    ScriptBuilder --> TestPanel["Test this script panel"]
    
    Editor --> MonacoEditor["@codingame/monaco-vscode-editor-api"]
    Editor --> LSPClient["monaco-languageclient<br/>WebSocket to lsp/"]
    Editor --> YjsProvider["y-monaco + y-websocket<br/>Collaborative editing"]
    
    SchemaForm --> ArgInput["ArgInput.svelte<br/>15+ input types"]
    
    TestPanel --> RunJobAPI["POST /w/:ws/jobs/run/preview"]
    RunJobAPI --> JobLoader["JobLoader.svelte<br/>Result display"]
    
    ScriptBuilder --> WASMParser["windmill-parser-wasm-*<br/>Schema inference"]
    WASMParser --> AutoSchema["Auto-generate JSON Schema<br/>from function signature"]
```
Sources: [frontend/src/lib/components/ScriptEditor.svelte:1-100](), [frontend/package.json:80-164]()

## Multi-Tenancy and Permissions

### Workspace Isolation Model

```mermaid
graph TB
    subgraph Global["Instance Level"]
        SuperAdmin["Superadmin<br/>(password table)"]
        InstanceSettings["global_settings table<br/>JWT_SECRET, BASE_URL, etc"]
    end
    
    subgraph Workspace1["Workspace: 'demo'"]
        WS1Tables["Tables with workspace_id FK"]
        WS1Tables --> Script1["script(workspace_id='demo')"]
        WS1Tables --> Flow1["flow(workspace_id='demo')"]
        WS1Tables --> Queue1["queue(workspace_id='demo')"]
        
        Users1["usr table<br/>username, email, is_admin"]
        Groups1["group_ table<br/>name, summary"]
        Folders1["folder table<br/>name, owners[]"]
    end
    
    subgraph Workspace2["Workspace: 'prod'"]
        WS2Tables["Tables with workspace_id FK"]
        WS2Tables --> Script2["script(workspace_id='prod')"]
        WS2Tables --> Flow2["flow(workspace_id='prod')"]
    end
    
    SuperAdmin -.->|"Access All"| Workspace1
    SuperAdmin -.->|"Access All"| Workspace2
    
    Users1 --> Script1
    Groups1 --> Script1
    Folders1 --> Script1
```
Sources: [backend/windmill-api/src/users.rs:700-1000](), [backend/windmill-common/src/auth.rs:1-300]()

## Deployment Architecture

The platform supports multiple deployment patterns:
- **Docker Compose**: Single-node deployment with separate containers for API server, workers, and database
- **Kubernetes**: Horizontal scaling with Helm charts for production deployments
- **Single Binary**: All-in-one executable for development and small deployments

Sources: [docker-compose.yml:1-160](), [.env:1-13]()

---

