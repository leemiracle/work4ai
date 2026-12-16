# Page: Overview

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

# Page: Getting Started and Local Development

# Getting Started and Local Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/svelte-frontend/SKILL.md](.agents/skills/svelte-frontend/SKILL.md)
- [.claude/hooks/allow-fileops-in-tmp.sh](.claude/hooks/allow-fileops-in-tmp.sh)
- [.claude/hooks/format-backend.sh](.claude/hooks/format-backend.sh)
- [.claude/hooks/format-frontend.sh](.claude/hooks/format-frontend.sh)
- [.claude/hooks/guard-main-branch.sh](.claude/hooks/guard-main-branch.sh)
- [.claude/hooks/guard-rm-outside-tmp.sh](.claude/hooks/guard-rm-outside-tmp.sh)
- [.claude/hooks/lib-guarded-verb.sh](.claude/hooks/lib-guarded-verb.sh)
- [.claude/hooks/test-hooks.sh](.claude/hooks/test-hooks.sh)
- [.claude/settings.json](.claude/settings.json)
- [.github/actions/sign-attest-image/action.yml](.github/actions/sign-attest-image/action.yml)
- [.github/workflows/build-caddy-l4-image.yml](.github/workflows/build-caddy-l4-image.yml)
- [.github/workflows/build_cli_image.yml](.github/workflows/build_cli_image.yml)
- [.github/workflows/rust-client-check.yml](.github/workflows/rust-client-check.yml)
- [.github/workflows/rust_on_release.yml](.github/workflows/rust_on_release.yml)
- [.gitignore](.gitignore)
- [.mcp.json](.mcp.json)
- [.webmux.yaml](.webmux.yaml)
- [Caddyfile](Caddyfile)
- [README.md](README.md)
- [README_WORKMUX_DEV.md](README_WORKMUX_DEV.md)
- [backend/.sqlx/query-872c06b3098cf59797bcaa90d6da5c6acbf5468c190fa72b6b6707d950267752.json](backend/.sqlx/query-872c06b3098cf59797bcaa90d6da5c6acbf5468c190fa72b6b6707d950267752.json)
- [backend/windmill-common/src/pipeline_advanced_oss.rs](backend/windmill-common/src/pipeline_advanced_oss.rs)
- [backend/windmill-common/tests/sqlx_begin_cancel_safe.rs](backend/windmill-common/tests/sqlx_begin_cancel_safe.rs)
- [backend/windmill-runtime-nativets/Cargo.toml](backend/windmill-runtime-nativets/Cargo.toml)
- [backend/windmill-runtime-nativets/build.rs](backend/windmill-runtime-nativets/build.rs)
- [backend/windmill-runtime-nativets/src/lib.rs](backend/windmill-runtime-nativets/src/lib.rs)
- [backend/windmill-runtime-nativets/src/runtime.js](backend/windmill-runtime-nativets/src/runtime.js)
- [backend/windmill-runtime-nativets/src/smoke_tests.rs](backend/windmill-runtime-nativets/src/smoke_tests.rs)
- [backend/windmill-runtime-nativets/tests/no_network.rs](backend/windmill-runtime-nativets/tests/no_network.rs)
- [backend/windmill-runtime-nativets/tests/otel_e2e.rs](backend/windmill-runtime-nativets/tests/otel_e2e.rs)
- [backend/windmill-runtime-nativets/tests/otel_init.rs](backend/windmill-runtime-nativets/tests/otel_init.rs)
- [docker-compose.yml](docker-compose.yml)
- [docker/DockerfileCaddyL4](docker/DockerfileCaddyL4)
- [docker/DockerfileCli](docker/DockerfileCli)
- [docker/caddy-compat-normalize.awk](docker/caddy-compat-normalize.awk)
- [docker/caddy-l4.version](docker/caddy-l4.version)
- [docker/entrypoint-caddy.sh](docker/entrypoint-caddy.sh)
- [docker/test-caddy-compat.sh](docker/test-caddy-compat.sh)
- [docs/enterprise.md](docs/enterprise.md)
- [docs/feature-telemetry.md](docs/feature-telemetry.md)
- [docs/validation.md](docs/validation.md)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [frontend/README_DEV.md](frontend/README_DEV.md)
- [frontend/scripts/dev-supervisor.mjs](frontend/scripts/dev-supervisor.mjs)
- [frontend/src/lib/components/sidebar/DeleteForkedWorkspaceModal.svelte](frontend/src/lib/components/sidebar/DeleteForkedWorkspaceModal.svelte)
- [frontend/src/lib/components/sidebar/SettingsMenu.svelte](frontend/src/lib/components/sidebar/SettingsMenu.svelte)
- [frontend/src/lib/utils/devPollingDormancy.dom.test.ts](frontend/src/lib/utils/devPollingDormancy.dom.test.ts)
- [frontend/src/lib/utils/devPollingDormancy.ts](frontend/src/lib/utils/devPollingDormancy.ts)
- [frontend/src/routes/+layout.svelte](frontend/src/routes/+layout.svelte)
- [rust-client/.gitignore](rust-client/.gitignore)
- [rust-client/Cargo.proto.toml](rust-client/Cargo.proto.toml)
- [rust-client/README.md](rust-client/README.md)
- [rust-client/dev.nu](rust-client/dev.nu)
- [rust-client/src/lib.rs](rust-client/src/lib.rs)
- [rust-client/src/maybe_future.rs](rust-client/src/maybe_future.rs)
- [rust-client/src/tests.rs](rust-client/src/tests.rs)
- [scripts/post-create.sh](scripts/post-create.sh)
- [scripts/pre-remove.sh](scripts/pre-remove.sh)
- [scripts/worktree-cleanup](scripts/worktree-cleanup)
- [scripts/worktree-common.sh](scripts/worktree-common.sh)
- [scripts/worktree-env](scripts/worktree-env)
- [start-dev-db.sh](start-dev-db.sh)

</details>



## Purpose and Scope

This document provides comprehensive setup instructions and technical details for establishing a local development environment for Windmill. It covers environment provisioning via Nix flakes (`flake.nix`) [flake.nix:1-](), orchestration via Docker Compose (`docker-compose.yml`) [docker-compose.yml:1-](), database initialization scripts, hot-reloading frontend and backend development servers, advanced worktree management using `webmux` (`.webmux.yaml`) [.webmux.yaml:1-](), and repository governance through AI agent conventions and Claude Code hooks (`.claude/settings.json`) [.claude/settings.json:1-]().

---

## 1. Environment Provisioning: Nix Flakes and Docker Compose

Windmill supports two primary paradigms for local environment bootstrapping: a reproducible, container-isolated Docker Compose stack, and a high-performance native toolchain managed via Nix flakes.

### The Nix Flake Toolchain (`flake.nix`)

The root `flake.nix` defines a Nix-native development shell containing a pinned Rust toolchain, native C/C++ compilation libraries, and V8 engine prerequisites required to compile the backend crates.

- **Rust Toolchain**: Configured via `rust-overlay` [flake.nix:5-](), pinning the stable toolchain with `rust-src`, `rust-analyzer`, and `rustfmt` [flake.nix:26-28()].
- **Native Build Dependencies**: Includes `openssl`, `libxml2.dev`, `xmlsec.dev`, `libffi`, `llvmPackages_18.clang`, `mold` linker, and `postgresql_18` [flake.nix:44-78()]. PostgreSQL 18 is explicitly pinned to match the required server binary version, preventing schema dump or migration version mismatch errors during local forks [flake.nix:68-71()].
- **Rusty V8 Archive**: Prebuilt V8 binary (`librusty_v8_simdutf_release`) is fetched directly based on target architecture to bypass long local compilation times for `deno_core` [flake.nix:85-100()].

```mermaid
graph TD
    A["flake.nix"] --> B["rust-overlay"]
    A --> C["nativeBuildDeps"]
    C --> D["postgresql_18"]
    C --> E["llvmPackages_18.clang"]
    C --> F["mold"]
    A --> G["rustyV8Archive"]
    G --> H["deno_core / v8 crate"]
    
    subclass A config-file
    subclass H code-entity
```

*Diagram 1: Nix Flake Dependency Resolution*

Sources: `flake.nix:1-176`

### Docker Compose Orchestration (`docker-compose.yml`)

For containerized development or full stack testing, `docker-compose.yml` configures the multi-service architecture:

- `db`: Runs `postgres:18` with persistent volume `db_data` mounted at `/var/lib/postgresql` to accommodate PostgreSQL 18 major-version clustering [docker-compose.yml:18-35()]. Includes a healthcheck using `pg_isready` [docker-compose.yml:38-42()].
- `windmill_server`: Runs the core API server (`MODE=server`) exposed on ports `8000` and `2525`, depending on healthy database status [docker-compose.yml:45-63()].
- `windmill_worker`: Runs asynchronous background job executors (`MODE=worker`) with 3 replicas and PID namespace isolation (`FAVOR_UNSHARE_PID=true`, `privileged: true`) [docker-compose.yml:65-100()].
- `windmill_worker_native`: Specialized worker running jobs in-process (`NATIVE_MODE=true`, `WORKER_GROUP=native`) [docker-compose.yml:103-129()].
- `windmill_indexer`: Optional EE service for full-text job and log search (`MODE=indexer`) [docker-compose.yml:158-177()].
- `windmill_extra`: Companion container providing LSP services, real-time multiplayer coordination, and debugging runtimes [docker-compose.yml:179-187()].

Sources: `docker-compose.yml:1-187`

---

## 2. Database Initialization and Management

Windmill requires a running PostgreSQL instance with proper extensions and schema migrations applied. 

- **Startup Script**: Executing `./start-dev-db.sh` initializes or connects to the local development database instance.
- **Connection String**: The standard local connection URL is `postgres://postgres:changeme@127.0.0.1:5433/windmill?sslmode=disable` (or port `5432` depending on Docker Compose mappings).
- **Migration Workflows**: Backend crates leverage `sqlx` for compile-time query verification against the live database schema (or offline query caching via `.sqlx` JSON bundles).

Sources: `docker-compose.yml:35-37()`, `frontend/README_DEV.md:181-188()`

---

## 3. Frontend and Backend Development Servers

### Frontend Development Server (`frontend/`)

The SvelteKit frontend communicates with the Windmill API server and language servers.

- **Dependency Installation & Code Generation**:
  ```bash
  cd frontend/
  npm install
  npm run generate-backend-client
  ```
- **Dev Server Execution**:
  ```bash
  npm run dev -- --port 3000 --host 0.0.0.0
  ```
- **Dev Supervisor**: To optimize local resource usage (preventing idle Vite servers from consuming 1.1–1.7 GB of RSS memory), Windmill provides `frontend/scripts/dev-supervisor.mjs`, which spawns `vite dev` lazily upon first HTTP connection and terminates it after an idle timeout [frontend/README_DEV.md:113-127()].

Sources: `frontend/README_DEV.md:1-140()`

### Backend Execution via Cargo

To run the Rust API server and worker runtime locally with hot-reloading:

```bash
cd backend/
cargo run --features all_languages
```

Alternatively, using `cargo-watch` inside a worktree pane automatically recompiles backend changes on save.

Sources: `frontend/README_DEV.md:25-38()`

---

## 4. Worktree and Webmux Tooling

Windmill uses `workmux` to manage isolated git worktrees paired with `tmux` windows, providing parallel development environments for distinct features or agent tasks.

### Workmux Configuration (`.webmux.yaml`)

The `.webmux.yaml` file defines project metadata, port slot increments, lifecycle hooks, and active service panes [.webmux.yaml:1-163()].

- **Port Slot Allocation**: Services are allocated predictable ports using a step formula: `base + (slot * 10)` [.webmux.yaml:32-44()].
  - Slot `0`: Backend on port `8000`, Frontend on port `3000` (reserved for main) [README_WORKMUX_DEV.md:67-75()].
  - Slot `N`: Backend on `8000 + N*10`, Frontend on `3000 + N*10`.
- **Profiles**: The `full` profile spawns a tmux window with 3 panes: an interactive Claude Code agent, a backend runner (`cargo watch -x run`), and a frontend runner with dev-supervisor [.webmux.yaml:45-83()].

```mermaid
graph TD
    A["workmux add my-feature"] --> B["scripts/worktree-env"]
    B --> C["Scan existing .env.local slots"]
    C --> D["Allocate WM_SLOT (e.g., slot 1)"]
    D --> E["Generate .env.local"]
    E --> F["BACKEND_PORT=8010"]
    E --> G["FRONTEND_PORT=3010"]
    E --> H["REMOTE=http://localhost:8010"]
    
    subclass A user-action
    subclass B code-entity
    subclass E config-file
```

*Diagram 2: Worktree Slot Allocation Flow*

Sources: `.webmux.yaml:1-163()`, `scripts/worktree-env:1-57()`, `README_WORKMUX_DEV.md:1-212()`

### Dynamic Environment Script (`scripts/worktree-env`)

When a worktree is created, `scripts/worktree-env` executes to ensure port isolation [scripts/worktree-env:1-57()]:
1. Scans existing `.env.local` files across all sibling worktrees to determine claimed slots [scripts/worktree-env:15-25()].
2. Computes the lowest available integer slot `WM_SLOT` [scripts/worktree-env:27-32()].
3. Writes port assignments and proxy targets to the worktree-local `.env.local` file [scripts/worktree-env:45-49()].

Sources: `scripts/worktree-env:1-57()`

---

## 5. Repository Conventions, AI Agents, and Hooks

Windmill maintains strict repository hygiene and automation rules enforced by configuration files in `.claude/` and root documentation (`AGENTS.md`, `CLAUDE.md`).

### Claude Code Settings and Hooks (`.claude/settings.json`)

The `.claude/settings.json` file configures execution permissions, environment boundaries, and automated lifecycle hooks [.claude/settings.json:1-150()].

- **Permissions**: Restricts tool usage, granting safe file system read/writes inside `/tmp/**` and execution of localized bash checks (`cargo check`, `git status`, `npm run check`) while protecting sensitive secret files (.env, *.pem, *.key) from modification [.claude/settings.json:2-70()].
- **PreToolUse Hooks**: Automatically invokes guard scripts before executing bash commands:
  - `guard-main-branch.sh`: Prevents direct destructive modifications against protected main branches [.claude/settings.json:99-103()].
  - `guard-rm-outside-tmp.sh`: Restricts file deletion commands outside allowed temporary directories [.claude/settings.json:104-108()].
- **PostToolUse Hooks**: Automatically formats edited code files using project linters and formatters immediately following `Edit` or `Write` tool calls:
  - `format-frontend.sh` [.claude/settings.json:121-125()]
  - `format-backend.sh` [.claude/settings.json:126-130()]

Sources: `.claude/settings.json:1-150()`

---

# Page: Repository Map

# Repository Map

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [backend/Cargo.lock](backend/Cargo.lock)
- [backend/Cargo.toml](backend/Cargo.toml)
- [backend/windmill-api/openapi.yaml](backend/windmill-api/openapi.yaml)
- [benchmarks/lib.ts](benchmarks/lib.ts)
- [cli/src/main.ts](cli/src/main.ts)
- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [lsp/Pipfile](lsp/Pipfile)
- [openflow.openapi.yaml](openflow.openapi.yaml)
- [python-client/wmill/pyproject.toml](python-client/wmill/pyproject.toml)
- [typescript-client/package.json](typescript-client/package.json)
- [version.txt](version.txt)
- [windmill-yaml-validator/package-lock.json](windmill-yaml-validator/package-lock.json)
- [windmill-yaml-validator/package.json](windmill-yaml-validator/package.json)

</details>



## Purpose and Scope
This document provides a comprehensive guide to the top-level directories and repository layout of Windmill (`https://github.com/windmill-labs/windmill`). It maps natural language functional domains to their underlying code entities, backend Rust crates, frontend modules, client SDKs, and support tooling as defined in the repository structure.

---

## 1. Backend Rust Crates (`backend/`)
The backend is structured as a multi-crate Rust workspace defined in `backend/Cargo.toml` [backend/Cargo.toml:7-87] with a core binary target `windmill` (`src/main.rs`) and numerous specialized domain libraries.

```mermaid
graph TD
    sub5[""Workspace Binary Root""]
    Bin[""src/main.rs"#] --> WApi[""windmill-api"#]
    Bin --> WQueue[""windmill-queue"#]
    Bin --> WWorker[""windmill-worker"#]
    Bin --> WCommon[""windmill-common"#]
    WApi --> WScripts[""windmill-api-scripts"#]
    WApi --> WFlows[""windmill-api-flows"#]
    WApi --> WJobs[""windmill-api-jobs"#]
    WWorker --> WParsers[""parsers/windmill-parsers"#]
```
*Diagram 1: Backend Workspace Structure and Core Crate Dependencies*  
Sources: `backend/Cargo.toml` [backend/Cargo.toml:7-87]

Key backend crate groups include:
- **API & Routing (`backend/windmill-api*`)**: Houses the REST API specification (`backend/windmill-api/openapi.yaml` [backend/windmill-api/openapi.yaml:1-25]) and domain-specific sub-crates such as `windmill-api-scripts` [backend/Cargo.toml:13-13], `windmill-api-flows` [backend/Cargo.toml:14-14], `windmill-api-users` [backend/Cargo.toml:15-15], `windmill-api-workspaces` [backend/Cargo.toml:16-16], and `windmill-api-jobs` [backend/Cargo.toml:20-20].
- **Job Processing (`backend/windmill-queue`, `backend/windmill-worker`)**: Manages job queue scheduling states and execution loops across isolated environments.
- **Parsers (`backend/parsers/`)**: Language-specific static analysis and metadata inference crates including `windmill-parser-py` [backend/Cargo.toml:74-74], `windmill-parser-ts` [backend/Cargo.toml:64-64], `windmill-parser-go` [backend/Cargo.toml:66-66], and WASM compilation bundles.
- **Auxiliary Capabilities**: `windmill-ai` [backend/Cargo.toml:10-10], `windmill-object-store` [backend/Cargo.toml:11-11], `windmill-git-sync` [backend/Cargo.toml:57-57], `windmill-audit` [backend/Cargo.toml:56-56], and `windmill-mcp` [backend/Cargo.toml:55-55].

Sources: `backend/Cargo.toml` [backend/Cargo.toml:1-158], `backend/windmill-api/openapi.yaml` [backend/windmill-api/openapi.yaml:1-30]

---

## 2. Frontend Application (`frontend/`)
The frontend is a SvelteKit-based single-page application and component library responsible for the visual script/flow builders, low-code app editor, dynamic form schema renderers, and the AI copilot chat interface.

- **`frontend/src/`**: Contains core routes, layout wrappers, stores, and components.
- **`frontend/package.json`**: Manages frontend dependencies, including `@xyflow/svelte` for graph rendering, `@codingame/monaco-editor-api` for the code editor, and various WebAssembly parser assets [frontend/package.json:1-176].
- **Code Generation**: Integrates OpenAPI tooling to automatically synchronize TypeScript client types from `backend/windmill-api/openapi.yaml` [frontend/package.json:17-18].

Sources: `frontend/package.json` [frontend/package.json:1-176]

---

## 3. CLI and Client SDKs (`cli/`, `typescript-client/`, `python-client/`)
Official command-line interfaces and client SDKs allow programmatic integration, local sync, and script runtime execution.

```mermaid
graph LR
    User[""Developer / CI""] --> CLI[""cli/src/main.ts"#]
    User --> TSClient[""typescript-client/""]
    User --> PyClient[""python-client/wmill/""]
    CLI --> OpenAPI[""backend/windmill-api/openapi.yaml"#]
    TSClient --> OpenAPI
    PyClient --> OpenAPI
```
*Diagram 2: Client and CLI Interaction with OpenAPI Specification*  
Sources: `cli/src/main.ts`, `typescript-client/package.json` [typescript-client/package.json:1-44], `python-client/wmill/pyproject.toml` [python-client/wmill/pyproject.toml:1-37]

- **`cli/`**: The `wmill` command-line tool implemented in TypeScript (`cli/src/main.ts`) for workspace syncing, push/pull operations, and resource deployment.
- **`typescript-client/`**: Dual-format (ESM/CJS) npm package (`typescript-client/package.json` [typescript-client/package.json:22-36]) wrapping the Windmill API for browser and Node.js environments.
- **`python-client/` (`wmill`)**: Poetry-managed Python package (`python-client/wmill/pyproject.toml` [python-client/wmill/pyproject.toml:1-24]) supporting runtime helpers (`get_variable`, `get_state`, S3 objects) inside Python scripts.
- **Other Client SDKs**: Includes community/official support modules for Go (`go-client`), Rust (`rust-client`), and PowerShell.

Sources: `typescript-client/package.json` [typescript-client/package.json:1-44], `python-client/wmill/pyproject.toml` [python-client/wmill/pyproject.toml:1-37]

---

## 4. Auxiliary Directories, Testing, and Tooling
The repository also includes several top-level folders dedicated to validation, prompt generation, testing harnesses, and documentation:

- **`chat-sdk/`**: Reusable chat components and adapters (`ai-sdk` / `assistant-ui`) for embedding Windmill AI capabilities.
- **`system_prompts/`**: Houses the generation pipeline (Python scripts, base templates, language configurations) for assembling AI copilot system prompts bundled into the CLI and frontend.
- **`ai_evals/`**: Evaluation harness containing test cases, adapters, fixtures, and model validators for continuous integration of AI capabilities.
- **`docker/`**: Container definitions, Dockerfiles, and compose configurations for local development and self-hosted production setups.
- **`docs/`**: Documentation source files and markdown pages consumed by the Windmill documentation portal.
- **`integration_tests/`**: End-to-end integration test harness, including Docker orchestration setups and specific validation tests (e.g., `backend/windmill-api-integration-tests` [backend/Cargo.toml:86-86]).
- **`windmill-yaml-validator/`**: Dedicated utility for parsing, linting, and validating Windmill YAML workflow manifests.
- **`wm-ts-nav/`**: Specialized TypeScript parsing and navigation tool used for static analysis of script dependencies.

Sources: `backend/Cargo.toml` [backend/Cargo.toml:61-87], `frontend/package.json` [frontend/package.json:1-176]

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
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
- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [frontend/src/lib/components/InstanceSetting.svelte](frontend/src/lib/components/InstanceSetting.svelte)
- [frontend/src/lib/components/InstanceSettings.svelte](frontend/src/lib/components/InstanceSettings.svelte)
- [frontend/src/lib/components/instanceSettings.ts](frontend/src/lib/components/instanceSettings.ts)
- [lsp/Pipfile](lsp/Pipfile)
- [openflow.openapi.yaml](openflow.openapi.yaml)
- [python-client/wmill/pyproject.toml](python-client/wmill/pyproject.toml)
- [typescript-client/package.json](typescript-client/package.json)
- [version.txt](version.txt)

</details>



## Purpose and Scope

This document describes the high-level system architecture of Windmill, covering the three-tier structure (frontend, backend API, worker execution layer), core services, data flow patterns, and deployment model. 

For detailed information on workflow orchestration, see [OpenFlow Specification](#2.1). For workspace isolation and permissions, see [Multi-Tenancy and Workspaces](#2.2). For database structure and migration workflows, see [Database Schema and Migrations](#2.3).

Sources: `[backend/Cargo.toml:1-114]()`, `[backend/src/main.rs:1-50]()`

---

## Three-Tier Architecture

Windmill implements a three-tier architecture where HTTP requests flow from browser clients and SDKs through the `windmill-api` Axum server, into the PostgreSQL-backed `windmill-queue`, and finally to worker execution loops in `windmill-worker`.

### Architecture Overview

```mermaid
graph TB
    subgraph "Client Layer"
        Browser["Web Browser<br/>(SvelteKit port 3000)"]
        TSClient["TypeScript SDK<br/>(@windmill/windmill)"]
        PyClient["Python SDK<br/>(wmill)"]
        CLI["CLI<br/>(wmill)"]
    end
    
    subgraph "API Layer - backend/windmill-api"
        AxumServer["Axum HTTP Server<br/>(backend/src/main.rs)"]
        JobsAPI["jobs.rs<br/>run_job_by_path()"]
        ScriptsAPI["scripts.rs<br/>create/update/delete"]
        FlowsAPI["flows.rs<br/>flow CRUD"]
    end
    
    subgraph "Queue Layer - backend/windmill-queue"
        PushQueue["jobs.rs<br/>push()"]
        PullQueue["jobs.rs<br/>pull()"]
        QueueTable[("PostgreSQL<br/>v2_job_queue table")]
    end
    
    subgraph "Worker Layer - backend/windmill-worker"
        WorkerMain["worker.rs<br/>run_worker()"]
        LangExecutors["Language Executors<br/>python_executor.rs<br/>bun_executor.rs<br/>deno_executor.rs"]
        FlowEngine["worker_worker_flow.rs<br/>handle_flow()"]
    end
    
    Browser --> AxumServer
    TSClient --> AxumServer
    PyClient --> AxumServer
    CLI --> AxumServer
    
    AxumServer --> JobsAPI
    AxumServer --> ScriptsAPI
    AxumServer --> FlowsAPI
    
    JobsAPI --> PushQueue
    PushQueue --> QueueTable
    QueueTable --> PullQueue
    PullQueue --> WorkerMain
    
    WorkerMain --> LangExecutors
    WorkerMain --> FlowEngine
```

Sources: `[backend/Cargo.toml:1-114]()`, `[backend/src/main.rs:1-100]`, `[backend/windmill-api/src/lib.rs:1-50]()`, `[backend/windmill-worker/src/worker.rs:1-50]()`, `[backend/windmill-queue/src/jobs.rs:1-50]()`

### Service Initialization

The binary entry point (`[backend/src/main.rs]()`) initializes all backend subsystems based on the `MODE` parameter, configuring whether the instance operates as an API server, worker pool, indexer, or combined instance (`[backend/src/main.rs:1-100]()`).

Sources: `[backend/src/main.rs:1-100]()`, `[backend/Cargo.toml:42-44]()`

---

## Core Backend Services

### Rust Workspace Structure

The backend consists of modular Cargo crates organized under `backend/Cargo.toml`:

```mermaid
graph LR
    subgraph "Backend Workspace"
        Main["windmill<br/>(src/main.rs)"]
        API["windmill-api<br/>(windmill-api/src/lib.rs)"]
        Queue["windmill-queue<br/>(windmill-queue/src/jobs.rs)"]
        Worker["windmill-worker<br/>(windmill-worker/src/worker.rs)"]
        Common["windmill-common<br/>(windmill-common/src/lib.rs)"]
    end
    
    Main --> API
    Main --> Queue
    Main --> Worker
    API --> Queue
    API --> Common
    Worker --> Queue
    Worker --> Common
    Queue --> Common
```

Sources: `[backend/Cargo.toml:8-34]()`, `[backend/src/main.rs:1-50]()`

- `windmill-api`: Exposes REST endpoints via Axum (`[backend/windmill-api/src/lib.rs]()`) covering jobs, scripts, flows, apps, resources, and variables.
- `windmill-queue`: Implements database-as-queue semantics via PostgreSQL (`[backend/windmill-queue/src/jobs.rs]()`) using row-level locking (`FOR UPDATE SKIP LOCKED`).
- `windmill-worker`: Manages the worker poll loop (`[backend/windmill-worker/src/worker.rs]()`) and dispatches jobs to sandboxed language executors.

Sources: `[backend/windmill-api/src/lib.rs:1-50]()`, `[backend/windmill-queue/src/jobs.rs:1-100]()`, `[backend/windmill-worker/src/worker.rs:1-100]()`

---

## 2.1 OpenFlow Specification

Workflows in Windmill are defined using the OpenFlow specification format. An OpenFlow definition specifies a sequence or graph of `FlowModule` execution blocks, supporting branching, error handling (`failure_module`), preprocessors (`preprocessor_module`), and retry configurations (`Retry`).

Flows execute as parent jobs that orchestrate child step jobs (`[backend/windmill-worker/src/worker_flow.rs]()`). For complete details on the flow structure, module types, control flow constructs, and schema definitions, see [OpenFlow Specification](#2.1).

Sources: `[openflow.openapi.yaml:1-163]()`, `[backend/windmill-worker/src/worker_flow.rs:1-100]()`

---

## 2.2 Multi-Tenancy and Workspaces

Windmill enforces strict workspace isolation where every entity (scripts, flows, apps, jobs, resources, and variables) is scoped to a `workspace_id`. Permissions are path-based and managed through objects like `extra_perms`, groups, and folders. 

Features such as protection rules, dev workspaces, and isolated forks provide multi-tenant isolation within a shared PostgreSQL database cluster. For full details on the isolation model and authorization mechanics, see [Multi-Tenancy and Workspaces](#2.2).

Sources: `[backend/windmill-api/src/workspaces.rs:1-50]()`, `[backend/windmill-common/src/lib.rs:200-400]()`

---

## 2.3 Database Schema and Migrations

All primary state and job queues reside in PostgreSQL. The schema is managed via SQLx migration files located in the backend migrations directory, paired with the `.sqlx` offline query cache workflow to ensure compile-time type safety for all database interactions.

For detailed documentation on the PostgreSQL tables (`v2_job`, `v2_job_queue`, `v2_job_completed`, `script`, `flow`, etc.), migration scripts, and query builder helpers, see [Database Schema and Migrations](#2.3).

Sources: `[backend/Cargo.toml:143-143]()`, `[backend/windmill-queue/src/jobs.rs:1-200]()`

---

# Page: OpenFlow Specification

# OpenFlow Specification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [backend/Cargo.lock](backend/Cargo.lock)
- [backend/Cargo.toml](backend/Cargo.toml)
- [backend/windmill-api/openapi.yaml](backend/windmill-api/openapi.yaml)
- [benchmarks/lib.ts](benchmarks/lib.ts)
- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [frontend/src/lib/components/CronBuilder.svelte](frontend/src/lib/components/CronBuilder.svelte)
- [frontend/src/lib/components/CronInput.svelte](frontend/src/lib/components/CronInput.svelte)
- [frontend/src/lib/components/FakeMonacoPlaceHolder.svelte](frontend/src/lib/components/FakeMonacoPlaceHolder.svelte)
- [frontend/src/lib/components/FlowLoopIterationPreview.svelte](frontend/src/lib/components/FlowLoopIterationPreview.svelte)
- [frontend/src/lib/components/copilot/CodeCompletionStatus.svelte](frontend/src/lib/components/copilot/CodeCompletionStatus.svelte)
- [frontend/src/lib/components/copilot/CronGen.svelte](frontend/src/lib/components/copilot/CronGen.svelte)
- [frontend/src/lib/components/copilot/IteratorGen.svelte](frontend/src/lib/components/copilot/IteratorGen.svelte)
- [frontend/src/lib/components/copilot/PredicateGen.svelte](frontend/src/lib/components/copilot/PredicateGen.svelte)
- [frontend/src/lib/components/copilot/RegexGen.svelte](frontend/src/lib/components/copilot/RegexGen.svelte)
- [frontend/src/lib/components/copilot/ScriptFix.svelte](frontend/src/lib/components/copilot/ScriptFix.svelte)
- [frontend/src/lib/components/copilot/ScriptGen.svelte](frontend/src/lib/components/copilot/ScriptGen.svelte)
- [frontend/src/lib/components/copilot/StepInputGen.svelte](frontend/src/lib/components/copilot/StepInputGen.svelte)
- [frontend/src/lib/components/copilot/StepInputsGen.svelte](frontend/src/lib/components/copilot/StepInputsGen.svelte)
- [frontend/src/lib/components/flows/content/BranchPredicateEditor.svelte](frontend/src/lib/components/flows/content/BranchPredicateEditor.svelte)
- [frontend/src/lib/components/flows/content/DynamicInputHelpBox.svelte](frontend/src/lib/components/flows/content/DynamicInputHelpBox.svelte)
- [frontend/src/lib/components/flows/content/FlowBranchOneWrapper.svelte](frontend/src/lib/components/flows/content/FlowBranchOneWrapper.svelte)
- [frontend/src/lib/components/flows/content/FlowBranchesAllWrapper.svelte](frontend/src/lib/components/flows/content/FlowBranchesAllWrapper.svelte)
- [frontend/src/lib/components/flows/content/FlowBranchesOneWrapper.svelte](frontend/src/lib/components/flows/content/FlowBranchesOneWrapper.svelte)
- [frontend/src/lib/components/flows/content/FlowLoop.svelte](frontend/src/lib/components/flows/content/FlowLoop.svelte)
- [frontend/src/lib/components/flows/content/FlowModuleSkip.svelte](frontend/src/lib/components/flows/content/FlowModuleSkip.svelte)
- [frontend/src/lib/components/flows/content/FlowWhileLoop.svelte](frontend/src/lib/components/flows/content/FlowWhileLoop.svelte)
- [frontend/src/lib/components/flows/map/FlowGraphPreviewButton.svelte](frontend/src/lib/components/flows/map/FlowGraphPreviewButton.svelte)
- [frontend/src/lib/components/toast.ts](frontend/src/lib/components/toast.ts)
- [frontend/src/lib/components/wizards/TableColumnWizard.svelte](frontend/src/lib/components/wizards/TableColumnWizard.svelte)
- [frontend/src/lib/editorFontSize.svelte.ts](frontend/src/lib/editorFontSize.svelte.ts)
- [lsp/Pipfile](lsp/Pipfile)
- [openflow.openapi.yaml](openflow.openapi.yaml)
- [python-client/wmill/pyproject.toml](python-client/wmill/pyproject.toml)
- [typescript-client/package.json](typescript-client/package.json)
- [version.txt](version.txt)
- [windmill-yaml-validator/package-lock.json](windmill-yaml-validator/package-lock.json)
- [windmill-yaml-validator/package.json](windmill-yaml-validator/package.json)

</details>



## Purpose and Scope

This document details the OpenFlow specification, which is Windmill's declarative format for defining multi-step workflows. OpenFlow documents dictate the structure, control flow, error handling, and data transformation rules for flows. For details on the execution pipeline that runs these workflows, see [Job Execution Pipeline](#3.1). For information regarding the frontend visual flow builder, see [Script and Flow Builders](#4.1).

OpenFlow is a JSON- and YAML-based specification format defining:
- Sequential and parallel step execution paths
- Control flow constructs including `for` and `while` loops, and conditional branching (`branchone`, `branchall`)
- Input and output data transformations utilizing JavaScript expressions, static values, or resource references (`$res:`, `$var:`)
- Error handling, automatic retries, and failure modules
- Approval and human-in-the-loop suspension states
- Integration with scripts, subflows, and AI agent steps

Sources: [openflow.openapi.yaml:1-50]()

## Flow Structure Overview

An OpenFlow document comprises three primary layers: the top-level `OpenFlow` container housing metadata and schemas, the `FlowValue` execution configuration, and an array of `FlowModule` items defining individual execution steps.

**Diagram: OpenFlow Document Structure and Code Entity Mapping**

```mermaid
graph TB
    subgraph "Code Entity Space"
        OpenFlow["OpenFlow (Schema Struct)"]
        FlowValue["FlowValue (Config Struct)"]
        Modules["modules: FlowModule[]"]
        FailureModule["failure_module: FlowModule"]
        PreprocessorModule["preprocessor_module: FlowModule"]
        FlowModule["FlowModule"]
        FlowModuleValue["FlowModuleValue (Enum)"]
        RawScript["RawScript"]
        PathScript["PathScript"]
        PathFlow["PathFlow"]
        ForLoop["ForloopFlow"]
        BranchOne["BranchOne"]
    end

    OpenFlow -->|"value"| FlowValue
    OpenFlow -->|"schema"| Schema["JsonSchema"]
    FlowValue --> Modules
    FlowValue --> FailureModule
    FlowValue --> PreprocessorModule
    
    Modules --> FlowModule
    FlowModule -->|"value"| FlowModuleValue
    
    FlowModuleValue --> RawScript
    FlowModuleValue --> PathScript
    FlowModuleValue --> PathFlow
    FlowModuleValue --> ForLoop
    FlowModuleValue --> BranchOne
```

Sources: [openflow.openapi.yaml:22-114]()

The top-level `OpenFlow` schema defines:
- `summary` and `description` string metadata fields
- `schema` defining JSON Schema constraints for flow arguments
- `value` containing the core `FlowValue` structure

The `FlowValue` schema defines:
- `modules` array specifying execution steps
- Optional `failure_module` for global error handling
- Optional `preprocessor_module` for external trigger payload preprocessing
- Execution flags such as `same_worker`, `concurrent_limit`, and `priority`

Sources: [openflow.openapi.yaml:42-114]()

## Module Types

Each `FlowModule` contains a unique `id` (referenced via `results.<id>`) and a `value` property carrying a discriminated union of module types.

**Diagram: FlowModuleValue Type Hierarchy**

```mermaid
graph TB
    FlowModuleValue["FlowModuleValue<br/>(Discriminated Union)"]
    
    RawScript["RawScript<br/>type: 'rawscript'"]
    PathScript["PathScript<br/>type: 'script'"]
    PathFlow["PathFlow<br/>type: 'flow'"]
    ForLoop["ForloopFlow<br/>type: 'forloopflow'"]
    WhileLoop["WhileloopFlow<br/>type: 'whileloopflow'"]
    BranchOne["BranchOne<br/>type: 'branchone'"]
    BranchAll["BranchAll<br/>type: 'branchall'"]
    Identity["Identity<br/>type: 'identity'"]
    AiAgent["AiAgent<br/>type: 'aiagent'"]
    
    FlowModuleValue --> RawScript
    FlowModuleValue --> PathScript
    FlowModuleValue --> PathFlow
    FlowModuleValue --> ForLoop
    FlowModuleValue --> WhileLoop
    FlowModuleValue --> BranchOne
    FlowModuleValue --> BranchAll
    FlowModuleValue --> Identity
    FlowModuleValue --> AiAgent
```

Sources: [openflow.openapi.yaml:415-816]()

### Script Module Types

- **RawScript** (`type: "rawscript"`): Contains inline code in `content` across supported languages (python3, deno, bun, nativets, go, bash, powershell, php, rust, java, csharp, ruby, ansible).
- **PathScript** (`type: "script"`): References an existing script by repository path (e.g., `u/alice/transform_data`).
- **PathFlow** (`type: "flow"`): References a subflow by path (e.g., `f/flows/subflow`), executing as a child job.

Sources: [openflow.openapi.yaml:418-534]()

### Loop Module Types

- **ForloopFlow** (`type: "forloopflow"`): Iterates over items evaluated by `iterator`, executing `modules` per iteration. Supports `parallel` and `parallelism`.
- **WhileloopFlow** (`type: "whileloopflow"`): Evaluates `skip_expr` prior to each iteration, looping sequentially until termination conditions are met.

Sources: [openflow.openapi.yaml:536-597]()

### Branch Module Types

- **BranchOne** (`type: "branchone"`): Conditional branching evaluating predicate expressions in order, executing the first matching branch or a fallback `default` branch.
- **BranchAll** (`type: "branchall"`): Executes multiple branch module arrays (`FlowModule[][]`), either sequentially or concurrently.

Sources: [openflow.openapi.yaml:599-689]()

### Special Module Types

- **Identity** (`type: "identity"`): Pass-through module returning inputs unchanged.
- **AiAgent** (`type: "aiagent"`): LLM-driven module executing prompts, models, and tools.

Sources: [openflow.openapi.yaml:691-816]()

## Input Transformation System

Modules map input parameters using the `InputTransform` discriminated union supporting static values, JavaScript expressions, resource connections, and templates.

**Diagram: InputTransform Evaluation Modes**

```mermaid
graph TB
    InputTransform["InputTransform<br/>(Discriminated Union)"]
    
    Static["Static<br/>type: 'static'"]
    JavaScript["JavaScript<br/>type: 'javascript'"]
    Connected["Connected<br/>type: 'connected'"]
    Template["Template<br/>type: 'template'"]
    
    InputTransform --> Static
    InputTransform --> JavaScript
    InputTransform --> Connected
    InputTransform --> Template
    
    Static --> |"value"|Literal["Literal Value"]
    JavaScript --> |"expr"|JSEngine["Deno / QuickJS Evaluator<br/>(flow_input, results, previous_result)"]
    Connected --> |"connection"|ResourceRef["$res:path or $var:path"]
    Template --> |"template"|TemplateEngine["Backtick Template Interpolation"]
```

Sources: [openflow.openapi.yaml:818-907]()

- **Static**: Literal values configured directly.
- **JavaScript**: Evaluates expressions with access to `flow_input`, `results`, and `previous_result`.
- **Connected**: Resolves workspace resources (`$res:`) or variables (`$var:`).
- **Template**: Backtick-style string interpolation using `${...}` syntax.

Sources: [openflow.openapi.yaml:851-907]()

## Control Flow Features

OpenFlow supports advanced conditional execution rules, retries, delays, and approval flows.

- **Conditional Skip (`skip_if`)**: Skips module execution if a JavaScript predicate evaluates to truthy.
- **Early Termination (`stop_after_if`)**: Terminates or stops flow execution following module completion based on runtime results.
- **Retry Logic (`retry`)**: Configures constant or exponential backoff retries with jitter and conditional retry expressions (`retry_if`).
- **Suspend for Approval (`suspend`)**: Suspends flow execution awaiting human intervention, timeout actions, or resume forms.
- **Sleep (`sleep`)**: Delays execution by static seconds or a dynamic expression.
- **Mock (`mock`)**: Bypasses execution during testing by returning predefined stub values.

Sources: [openflow.openapi.yaml:116-335]()

## Execution Model

OpenFlow employs a manual tail-recursion pattern where module completion triggers downstream task scheduling, recording state within database structures.

**Diagram: Flow Execution and State Mapping**

```mermaid
stateDiagram-v2
    [*] --> Waiting: Flow Created
    Waiting --> Running: Worker Pulls Job
    Running --> ExecutingPreprocessor: Has preprocessor_module
    ExecutingPreprocessor --> ExecutingModules: Preprocessor Complete
    Running --> ExecutingModules: No preprocessor
    
    ExecutingModules --> EvaluatingSkipIf: Module Dequeued
    EvaluatingSkipIf --> ModuleSkipped: skip_if == true
    EvaluatingSkipIf --> ExecutingModule: skip_if == false
    
    ExecutingModule --> SpawningChildJob: Create Child Job (v2_job)
    SpawningChildJob --> WaitingForChild: Child Queued
    
    WaitingForChild --> ModuleCompleted: Child Success
    WaitingForChild --> ModuleRetrying: Child Failed + Retry
    WaitingForChild --> ModuleFailed: Child Failed + No Retry
    
    ModuleCompleted --> EvaluatingStopAfter: Check stop_after_if
    ModuleSkipped --> EvaluatingStopAfter
    
    EvaluatingStopAfter --> FlowStopped: Condition True
    EvaluatingStopAfter --> NextModule: Condition False
    
    NextModule --> ExecutingModules: More Modules
    NextModule --> FlowCompleted: No More Modules
    
    ModuleFailed --> ExecutingFailureModule: Has failure_module
    ModuleFailed --> FlowFailed: No failure_module
    
    ExecutingFailureModule --> FlowFailed: After Execution
    FlowCompleted --> [*]
    FlowFailed --> [*]
    FlowStopped --> [*]
```

Sources: Flow execution logic mapped from [Job Execution Pipeline](#3.1) and [openflow.openapi.yaml]()

### Flow Status Tracking

Each flow execution tracks state via the `FlowStatus` structure persisted in the `v2_job` database table:
- `step`: Current step index
- `modules`: Array of `FlowStatusModule` tracking child jobs, iterations, and results
- `failure_module` & `preprocessor_module`: Status records for special handlers

Sources: Flow status architecture and database entities

## Preprocessor and Failure Modules

- **Preprocessor Module (`preprocessor_module`)**: Executes prior to step execution on external triggers (e.g. webhooks, schedules) to shape raw payloads into input schema structures. Must use `id: "preprocessor"` and script/rawscript types.
- **Failure Module (`failure_module`)**: Global cleanup or notification handler executed when step retries are exhausted. Receives error context (`message`, `name`, `stack`, `step_id`) alongside `results` and `flow_input`. Must use `id: "failure"` and script/rawscript types.

Sources: [openflow.openapi.yaml:51-62]()

## Flow-Level Configuration

`FlowValue` supports configuration parameters including:
- **Concurrency Control**: `concurrent_limit`, `concurrency_key`, `concurrency_time_window_s`
- **Debouncing**: `debounce_delay_s`, `debounce_key`, `debounce_args_to_accumulate`, `max_total_debouncing_time`
- **Worker Affinity**: `same_worker` flag to keep steps on a single worker node
- **Caching**: `cache_ttl`, `cache_ignore_s3_path`
- **Priority & Early Return**: `priority` weights and `early_return` conditions
- **Environment**: `flow_env` dictionary for global step environment variables

Sources: [openflow.openapi.yaml:57-108]()

## File Format and Storage

OpenFlow documents are stored in PostgreSQL as JSONB within the `flow` table and sync cleanly to YAML representation for Git integration and CLI workflows.

Sources: Database schema definitions and [Git Sync Integration](#6.4.2)

---

# Page: Multi-Tenancy and Workspaces

# Multi-Tenancy and Workspaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/.sqlx/query-1c472a4740a41ae8985f865e15b0c4edb4d5af2281c22955121cb794428c3cde.json](backend/.sqlx/query-1c472a4740a41ae8985f865e15b0c4edb4d5af2281c22955121cb794428c3cde.json)
- [backend/.sqlx/query-4f266373d5acdbcedc81e8ed3eb1fb95861ef17ca5570ef06b9903f04e9adb5e.json](backend/.sqlx/query-4f266373d5acdbcedc81e8ed3eb1fb95861ef17ca5570ef06b9903f04e9adb5e.json)
- [backend/.sqlx/query-8c33cbe3dc0a7539835fab61f981f5117da38c3410ad6e34ad67f5441deaf89e.json](backend/.sqlx/query-8c33cbe3dc0a7539835fab61f981f5117da38c3410ad6e34ad67f5441deaf89e.json)
- [backend/.sqlx/query-aba0caddc216e218225d41cc3e14db0d8013ca448ca469f1c8c90965a514a8fb.json](backend/.sqlx/query-aba0caddc216e218225d41cc3e14db0d8013ca448ca469f1c8c90965a514a8fb.json)
- [backend/.sqlx/query-adbe6ce27d46ba0d2d3ce87d875f60c179e5bccc54a36c8d5dcf04fd84445309.json](backend/.sqlx/query-adbe6ce27d46ba0d2d3ce87d875f60c179e5bccc54a36c8d5dcf04fd84445309.json)
- [backend/.sqlx/query-bc6ebef9d41aba232f115f95404922c6054df01fa7f38f5d15d6d4af6c726a3c.json](backend/.sqlx/query-bc6ebef9d41aba232f115f95404922c6054df01fa7f38f5d15d6d4af6c726a3c.json)
- [backend/tests/protection_rules.rs](backend/tests/protection_rules.rs)
- [backend/windmill-api-groups/src/groups.rs](backend/windmill-api-groups/src/groups.rs)
- [backend/windmill-api-integration-tests/tests/groups.rs](backend/windmill-api-integration-tests/tests/groups.rs)
- [backend/windmill-api-integration-tests/tests/workspace_comparison.rs](backend/windmill-api-integration-tests/tests/workspace_comparison.rs)
- [backend/windmill-api-workspaces/src/workspaces.rs](backend/windmill-api-workspaces/src/workspaces.rs)
- [backend/windmill-api-workspaces/src/workspaces_extra.rs](backend/windmill-api-workspaces/src/workspaces_extra.rs)
- [backend/windmill-api/src/embeddings.rs](backend/windmill-api/src/embeddings.rs)
- [backend/windmill-api/src/workspaces.rs](backend/windmill-api/src/workspaces.rs)
- [backend/windmill-common/src/usernames.rs](backend/windmill-common/src/usernames.rs)
- [backend/windmill-common/src/users.rs](backend/windmill-common/src/users.rs)
- [backend/windmill-common/src/workspaces.rs](backend/windmill-common/src/workspaces.rs)
- [backend/windmill-common/tests/usr_accepts_email.rs](backend/windmill-common/tests/usr_accepts_email.rs)
- [backend/windmill-git-sync/src/git_sync_oss.rs](backend/windmill-git-sync/src/git_sync_oss.rs)
- [backend/windmill-git-sync/src/lib.rs](backend/windmill-git-sync/src/lib.rs)
- [backend/windmill-queue/src/tags.rs](backend/windmill-queue/src/tags.rs)
- [cli/src/commands/workspace/merge.ts](cli/src/commands/workspace/merge.ts)
- [cli/test/deploy_labels_unit.test.ts](cli/test/deploy_labels_unit.test.ts)
- [cli/test/fork_merge.test.ts](cli/test/fork_merge.test.ts)
- [cli/windmill-utils-internal/src/deploy.ts](cli/windmill-utils-internal/src/deploy.ts)
- [docs/fork-object-storage.md](docs/fork-object-storage.md)
- [frontend/src/lib/components/ChannelSelector.svelte](frontend/src/lib/components/ChannelSelector.svelte)
- [frontend/src/lib/components/CompareDrafts.svelte](frontend/src/lib/components/CompareDrafts.svelte)
- [frontend/src/lib/components/CompareWorkspaces.svelte](frontend/src/lib/components/CompareWorkspaces.svelte)
- [frontend/src/lib/components/ConnectionSection.svelte](frontend/src/lib/components/ConnectionSection.svelte)
- [frontend/src/lib/components/DeployWorkspace.svelte](frontend/src/lib/components/DeployWorkspace.svelte)
- [frontend/src/lib/components/DeployWorkspaceDrawer.svelte](frontend/src/lib/components/DeployWorkspaceDrawer.svelte)
- [frontend/src/lib/components/DevWorkspaceSetting.svelte](frontend/src/lib/components/DevWorkspaceSetting.svelte)
- [frontend/src/lib/components/DraftBadge.svelte](frontend/src/lib/components/DraftBadge.svelte)
- [frontend/src/lib/components/ErrorOrRecoveryHandler.svelte](frontend/src/lib/components/ErrorOrRecoveryHandler.svelte)
- [frontend/src/lib/components/FolderEditor.svelte](frontend/src/lib/components/FolderEditor.svelte)
- [frontend/src/lib/components/ForkWorkspaceBanner.svelte](frontend/src/lib/components/ForkWorkspaceBanner.svelte)
- [frontend/src/lib/components/GroupEditor.svelte](frontend/src/lib/components/GroupEditor.svelte)
- [frontend/src/lib/components/OnBehalfOfSelector.svelte](frontend/src/lib/components/OnBehalfOfSelector.svelte)
- [frontend/src/lib/components/ShareModal.svelte](frontend/src/lib/components/ShareModal.svelte)
- [frontend/src/lib/components/TeamSelector.svelte](frontend/src/lib/components/TeamSelector.svelte)
- [frontend/src/lib/components/WorkspaceDeployLayout.svelte](frontend/src/lib/components/WorkspaceDeployLayout.svelte)
- [frontend/src/lib/components/WorkspaceDraftsBanner.svelte](frontend/src/lib/components/WorkspaceDraftsBanner.svelte)
- [frontend/src/lib/components/apps/editor/PublicAppFrame.svelte](frontend/src/lib/components/apps/editor/PublicAppFrame.svelte)
- [frontend/src/lib/components/apps/editor/componentsPanel/CustomComponentRow.svelte](frontend/src/lib/components/apps/editor/componentsPanel/CustomComponentRow.svelte)
- [frontend/src/lib/components/apps/editor/componentsPanel/GroupRow.svelte](frontend/src/lib/components/apps/editor/componentsPanel/GroupRow.svelte)
- [frontend/src/lib/components/apps/editor/componentsPanel/ThemeList.svelte](frontend/src/lib/components/apps/editor/componentsPanel/ThemeList.svelte)
- [frontend/src/lib/components/apps/editor/componentsPanel/ThemeRow.svelte](frontend/src/lib/components/apps/editor/componentsPanel/ThemeRow.svelte)
- [frontend/src/lib/components/common/checkbox/Checkbox.svelte](frontend/src/lib/components/common/checkbox/Checkbox.svelte)
- [frontend/src/lib/components/common/table/rowSelection.ts](frontend/src/lib/components/common/table/rowSelection.ts)
- [frontend/src/lib/components/copilot/chat/global/diffSnapshot.test.ts](frontend/src/lib/components/copilot/chat/global/diffSnapshot.test.ts)
- [frontend/src/lib/components/copilot/chat/global/diffSnapshot.ts](frontend/src/lib/components/copilot/chat/global/diffSnapshot.ts)
- [frontend/src/lib/components/flows/staleStepLocks.test.ts](frontend/src/lib/components/flows/staleStepLocks.test.ts)
- [frontend/src/lib/components/flows/staleStepLocks.ts](frontend/src/lib/components/flows/staleStepLocks.ts)
- [frontend/src/lib/components/home/BulkActionsBar.svelte](frontend/src/lib/components/home/BulkActionsBar.svelte)
- [frontend/src/lib/components/raw_apps/rawAppDraftValue.ts](frontend/src/lib/components/raw_apps/rawAppDraftValue.ts)
- [frontend/src/lib/components/workspaceSettings/CreateWorkspaceInner.svelte](frontend/src/lib/components/workspaceSettings/CreateWorkspaceInner.svelte)
- [frontend/src/lib/components/workspaceSettings/ForkDatatableSection.svelte](frontend/src/lib/components/workspaceSettings/ForkDatatableSection.svelte)
- [frontend/src/lib/components/workspaceSettings/ForkDucklakeSection.svelte](frontend/src/lib/components/workspaceSettings/ForkDucklakeSection.svelte)
- [frontend/src/lib/components/workspaceSettings/ForkStorageSection.svelte](frontend/src/lib/components/workspaceSettings/ForkStorageSection.svelte)
- [frontend/src/lib/components/workspaceSettings/RulesetEditor.svelte](frontend/src/lib/components/workspaceSettings/RulesetEditor.svelte)
- [frontend/src/lib/components/workspaceSettings/WorkspaceRulesets.svelte](frontend/src/lib/components/workspaceSettings/WorkspaceRulesets.svelte)
- [frontend/src/lib/hub.ts](frontend/src/lib/hub.ts)
- [frontend/src/lib/hubPaths.json](frontend/src/lib/hubPaths.json)
- [frontend/src/lib/nonMemberWorkspaces.test.ts](frontend/src/lib/nonMemberWorkspaces.test.ts)
- [frontend/src/lib/utils_deployable.ts](frontend/src/lib/utils_deployable.ts)
- [frontend/src/lib/utils_draft_deploy.test.ts](frontend/src/lib/utils_draft_deploy.test.ts)
- [frontend/src/lib/utils_draft_deploy.ts](frontend/src/lib/utils_draft_deploy.ts)
- [frontend/src/lib/utils_workspace_deploy.test.ts](frontend/src/lib/utils_workspace_deploy.test.ts)
- [frontend/src/lib/utils_workspace_deploy.ts](frontend/src/lib/utils_workspace_deploy.ts)
- [frontend/src/lib/workspaceDrafts.svelte.ts](frontend/src/lib/workspaceDrafts.svelte.ts)
- [frontend/src/lib/workspaceProtectionRules.svelte.ts](frontend/src/lib/workspaceProtectionRules.svelte.ts)
- [frontend/src/routes/(root)/(logged)/forks/compare/+page.svelte](frontend/src/routes/(root)/(logged)/forks/compare/+page.svelte)
- [frontend/src/routes/(root)/(logged)/workspace_settings/+page.svelte](frontend/src/routes/(root)/(logged)/workspace_settings/+page.svelte)

</details>



## Purpose and Scope

This document describes Windmill's multi-tenancy architecture, centered on workspaces as the primary isolation boundary. It covers workspace lifecycle management, the hierarchical permission model, path-based ownership, groups, folders, protection rules, forks, dev workspaces, and per-workspace encryption. For resource and variable management within workspaces, see Resource Management. For workspace deployment and forking features, see Deployment.

Sources: [backend/windmill-api-workspaces/src/workspaces.rs:1-156](), [backend/windmill-common/src/workspaces.rs:54-141]()

---

## Workspace Isolation Model

Windmill implements **complete database-level isolation** using workspaces. Every entity (scripts, flows, apps, resources, variables, schedules, jobs) includes a `workspace_id` foreign key that partitions data. A workspace represents a tenant with its own:

- Users and group memberships
- Scripts, flows, and applications
- Resources and variables (with workspace-specific encryption)
- Schedules and job history
- Folders for organization
- Configuration (Slack/Teams integration, AI settings, storage)

### Core Database Schema

The workspace foundation consists of three primary tables:

| Table | Purpose | Key Columns |
|-------|---------|-------------|
| `workspace` | Workspace metadata | `id` (VARCHAR PRIMARY KEY), `name`, `owner`, `deleted`, `premium`, `parent_workspace_id`, `is_dev_workspace` |
| `workspace_settings` | Per-workspace configuration | `workspace_id`, `slack_team_id`, `ai_config`, `large_file_storage`, `git_sync`, `deploy_ui`, `error_handler`, `datatable` |
| `workspace_key` | Encryption keys | `workspace_id`, `kind` ('cloud'), `key` (64-char hex) |

**Workspace Hierarchy**: Workspaces can have a `parent_workspace_id` to support forking relationships where a child workspace is derived from a parent (staging/production scenarios).

```mermaid
graph TB
    subgraph "PostgreSQL Database Space"
        WorkspaceTable["workspace table<br/>id, name, parent_workspace_id, is_dev_workspace"]
        SettingsTable["workspace_settings table<br/>workspace_id, ai_config, git_sync"]
        KeyTable["workspace_key table<br/>workspace_id, key"]
    end

    WorkspaceTable -->|"1:1 keyed by workspace_id"| SettingsTable
    WorkspaceTable -->|"1:1 keyed by workspace_id"| KeyTable
    WorkspaceTable -.->|"parent_workspace_id self-reference"| WorkspaceTable
```

Sources: [backend/windmill-api/src/workspaces.rs:219-228](), [backend/windmill-api-workspaces/src/workspaces_extra.rs:100-143]()

---

## User Roles and Permission Hierarchy

### Role Levels

Windmill defines three privilege levels:

```mermaid
graph TB
    SuperAdmin["SuperAdmin<br/>(Instance Level)"]
    WorkspaceOwner["WorkspaceOwner<br/>(workspace.owner)"]
    WorkspaceAdmin["WorkspaceAdmin<br/>(usr.is_admin = true)"]
    RegularUser["RegularUser<br/>(usr.is_admin = false)"]
    Operator["Operator<br/>(usr.operator = true)"]
    
    SuperAdmin -->|"Full instance control"| WorkspaceOwner
    WorkspaceOwner -->|"Full workspace access"| WorkspaceAdmin
    WorkspaceAdmin -->|"Elevated permissions"| RegularUser
    RegularUser -->|"Limited workspace actions"| Operator
    
    SuperAdmin -.->|"require_super_admin()"| DBCheck["windmill_common::utils"]
    WorkspaceAdmin -.->|"require_admin()"| AdminCheck["windmill_common::utils"]
```

### Permission Checks in Code

The API layer enforces permissions through middleware and helper functions:

- **Super Admin**: [backend/windmill-common/src/utils.rs]() - `require_super_admin()` validates instance-level access
- **Workspace Admin**: [backend/windmill-common/src/utils.rs]() - `require_admin()` checks `ApiAuthed.is_admin`
- **Path Owner**: [backend/windmill-api/src/users.rs]() - `require_owner_of_path()` validates path ownership

The `ApiAuthed` struct (injected by Axum middleware) carries authentication context.

Sources: [backend/windmill-api-workspaces/src/workspaces.rs:9-12](), [backend/windmill-common/src/utils.rs]()

---

## Path-Based Ownership and Extra Permissions

Windmill uses **path prefixes** to determine ownership of resources, variables, scripts, flows, and apps:

### Path Conventions

| Prefix | Ownership | Example | Permissions |
|--------|-----------|---------|-------------|
| `u/{username}/` | Individual user | `u/alice/my_script` | Only `alice` (or admins) can read/write |
| `f/{folder}/` | Folder members | `f/analytics/report_script` | Folder owners and users with `extra_perms` |
| `g/{group}/` | Group reference | N/A (used in perms only) | Used in `extra_perms` to grant group access |

### Extra Permissions (JSONB)

Every entity (script, flow, app, resource, variable, folder) has an `extra_perms` JSONB column mapping principals to boolean permissions:

```json
{
  "u/alice": true,
  "g/developers": true,
  "u/bob": false
}
```

**Permission Resolution**: To access path `f/analytics/report`, a user must be a workspace admin, listed in the folder's `owners` array, or have explicit permission via `extra_perms`.

Sources: [backend/windmill-api/src/workspaces.rs:10-12]()

---

## Protection Rules

Windmill implements granular access control and governance within workspaces using **Protection Rules** (`ProtectionRules` bitflags and `ProtectionRuleKind`). These rules prevent unsafe operations such as direct production deployments or un-isolated forking.

### Protection Rule Definitions

Managed in `backend/windmill-common/src/workspaces.rs`, `ProtectionRules` bitflags include:

- `DISABLE_DIRECT_DEPLOYMENT` (`1 << 0`)
- `DISABLE_WORKSPACE_FORKING` (`1 << 1`)
- `RESTRICT_DEPLOY_TO_DEPLOYERS` (`1 << 2`)
- `RESTRICT_ANONYMOUS_APP_DEPLOYMENT` (`1 << 3`)
- `RESTRICT_PUBLIC_RUN_SHARING` (`1 << 4`)
- `RESTRICT_GUEST_APP_DEPLOYMENT` (`1 << 5`)
- `REQUIRE_ISOLATED_FORKS` (`1 << 6`)

```mermaid
graph LR
    Ruleset["ProtectionRuleset<br/>workspace_id, name, rules, bypass_groups, bypass_users"]
    Kind["ProtectionRuleKind<br/>(Enum Iter)"]
    Flag["ProtectionRules<br/>Bitflags i32"]
    
    Ruleset -->|"contains"| Flag
    Kind -->|"maps to"| Flag
```

Each rule carries an enforced error message and can be bypassed by specific configured groups or users (`bypass_groups`, `bypass_users`).

Sources: [backend/windmill-common/src/workspaces.rs:56-141]()

---

## Forks and Dev Workspaces

Workspaces support parent-child relationships where a child workspace is created via forking or designated as a persistent development workspace (`is_dev_workspace`).

### Forking and Dev Workflows

When a workspace is forked, objects can either share underlying storage or be fully isolated (`REQUIRE_ISOLATED_FORKS`). Dev workspaces serve as the designated development environment attached to a production workspace, locking direct edits on the parent or enforcing pull-request/deployment gates.

```mermaid
graph TB
    Parent["Production Workspace<br/>id = 'prod', parent_workspace_id = null"]
    DevWs["Dev Workspace<br/>id = 'dev', parent_workspace_id = 'prod', is_dev_workspace = true"]
    ForkWs["Throwaway Fork<br/>id = 'fork_xyz', parent_workspace_id = 'prod'"]

    Parent -->|"designated dev"| DevWs
    Parent -->|"forked to"| ForkWs
    
    Compare["CompareWorkspaces.svelte<br/>WorkspaceComparison Engine"]
    DevWs -.->|"sync / diff / deploy"| Compare
    Parent -.->|"sync / diff / deploy"| Compare
```

### Workspace ID Changes and Move-and-Archive

Workspace identifiers can be updated via `change_workspace_id` in `windmill-api-workspaces/src/workspaces_extra.rs`. This handler locks fork data tables, prevents ID conflicts, copies settings tables, and archives the old workspace row while preserving lineage and dev flags.

Sources: [backend/windmill-api-workspaces/src/workspaces_extra.rs:39-146](), [frontend/src/lib/components/CompareWorkspaces.svelte:1-170]()

---

## Per-Workspace Encryption

### Encryption Architecture

Each workspace has a **unique 64-character encryption key** stored in the `workspace_key` table. This key, combined with the instance-level `SECRET_SALT` environment variable, encrypts all secrets (variables and resource values marked `is_secret=true`).

```mermaid
graph TB
    WorkspaceKey["workspace_key table<br/>workspace_id, key"]
    SecretSalt["SECRET_SALT<br/>(env var)"]
    Crypt["build_crypt()<br/>MagicCrypt256 Cipher"]
    Variable["variable table<br/>value = encrypted_blob"]
    Cache["WORKSPACE_CRYPT_CACHE<br/>(300s TTL)"]

    WorkspaceKey -->|"combined with"| SecretSalt
    SecretSalt -->|"salt"| Crypt
    WorkspaceKey -->|"fetched"| Crypt
    Crypt -->|"encrypts/decrypts"| Variable
    Crypt -->|"cached in"| Cache
```

### Encryption Functions

The encryption system is implemented in `windmill-common`:
- `build_crypt()`: Creates `MagicCrypt256` cipher from workspace key + salt.
- `encrypt()` / `decrypt()`: Perform AES-256 operations.

Sources: [backend/windmill-api-workspaces/src/workspaces.rs:41-43](), [backend/windmill-common/src/variables.rs]()

---

## Workspace Lifecycle and API Routes

Workspaces are created through `POST /api/workspaces/create`, initialized with settings and encryption keys, and can be archived or permanently deleted.

### Workspaced Service Router

Routes requiring workspace context (`/api/w/{workspace}/...`) are structured in `workspaced_service()`:

| Endpoint | Method | Handler | Description |
|----------|--------|---------|-------------|
| `/get_as_superadmin` | GET | `get_workspace_as_superadmin` | Super admin workspace inspection |
| `/update` | POST | `edit_workspace` | Update workspace name/owner |
| `/archive` | POST | `archive_workspace` | Soft-delete workspace |
| `/invite_user` | POST | `invite_user` | Send workspace invitation |
| `/get_settings` | GET | `get_settings` | Retrieve workspace settings |
| `/edit_copilot_config` | POST | `edit_copilot_config` | Update AI configuration |

Sources: [backend/windmill-api-workspaces/src/workspaces.rs:86-156]()

---

# Page: Database Schema and Migrations

# Database Schema and Migrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/.sqlx/query-07168aaf14cb6beff0ad4274b441f7f387f5055c47f493271d26731336257384.json](backend/.sqlx/query-07168aaf14cb6beff0ad4274b441f7f387f5055c47f493271d26731336257384.json)
- [backend/.sqlx/query-5a219a2532517869578c4504ff3153c43903f929ae5d62fbba12610f89c36d55.json](backend/.sqlx/query-5a219a2532517869578c4504ff3153c43903f929ae5d62fbba12610f89c36d55.json)
- [backend/.sqlx/query-661f472ff3860983322162420457f5033b9c9afc344d9c3e385ba20a3ad2197a.json](backend/.sqlx/query-661f472ff3860983322162420457f5033b9c9afc344d9c3e385ba20a3ad2197a.json)
- [backend/.sqlx/query-b3dbdfb50ee8118bdaed3164b210cb549a34b96554ae1872355b90304f5dcb76.json](backend/.sqlx/query-b3dbdfb50ee8118bdaed3164b210cb549a34b96554ae1872355b90304f5dcb76.json)
- [backend/migrations/20260724094737_runnables_sort_indexes.down.sql](backend/migrations/20260724094737_runnables_sort_indexes.down.sql)
- [backend/migrations/20260724094737_runnables_sort_indexes.up.sql](backend/migrations/20260724094737_runnables_sort_indexes.up.sql)
- [backend/migrations/20261009164611_add_agent_favorite_kind.down.sql](backend/migrations/20261009164611_add_agent_favorite_kind.down.sql)
- [backend/migrations/20261009164611_add_agent_favorite_kind.up.sql](backend/migrations/20261009164611_add_agent_favorite_kind.up.sql)
- [backend/migrations/20261009173546_agent_owner_prefix_index.down.sql](backend/migrations/20261009173546_agent_owner_prefix_index.down.sql)
- [backend/migrations/20261009173546_agent_owner_prefix_index.up.sql](backend/migrations/20261009173546_agent_owner_prefix_index.up.sql)
- [backend/tests/runnables_list_pagination.rs](backend/tests/runnables_list_pagination.rs)
- [backend/windmill-api/src/db.rs](backend/windmill-api/src/db.rs)
- [backend/windmill-api/src/favorite.rs](backend/windmill-api/src/favorite.rs)
- [backend/windmill-api/src/live_migrations.rs](backend/windmill-api/src/live_migrations.rs)
- [backend/windmill-api/src/runnables.rs](backend/windmill-api/src/runnables.rs)
- [backend/windmill-common/src/query_builders.rs](backend/windmill-common/src/query_builders.rs)
- [frontend/src/lib/components/DBManager.svelte](frontend/src/lib/components/DBManager.svelte)
- [frontend/src/lib/components/DBManagerContent.svelte](frontend/src/lib/components/DBManagerContent.svelte)
- [frontend/src/lib/components/DBManagerDrawer.svelte](frontend/src/lib/components/DBManagerDrawer.svelte)
- [frontend/src/lib/components/DBTable.svelte](frontend/src/lib/components/DBTable.svelte)
- [frontend/src/lib/components/DBTableEditor.svelte](frontend/src/lib/components/DBTableEditor.svelte)
- [frontend/src/lib/components/ExploreAssetButton.svelte](frontend/src/lib/components/ExploreAssetButton.svelte)
- [frontend/src/lib/components/SqlRepl.svelte](frontend/src/lib/components/SqlRepl.svelte)
- [frontend/src/lib/components/apps/components/display/dbtable/metadata.ts](frontend/src/lib/components/apps/components/display/dbtable/metadata.ts)
- [frontend/src/lib/components/apps/components/display/dbtable/queries/alterTable.test.ts](frontend/src/lib/components/apps/components/display/dbtable/queries/alterTable.test.ts)
- [frontend/src/lib/components/apps/components/display/dbtable/queries/alterTable.ts](frontend/src/lib/components/apps/components/display/dbtable/queries/alterTable.ts)
- [frontend/src/lib/components/apps/components/display/dbtable/queries/createTable.ts](frontend/src/lib/components/apps/components/display/dbtable/queries/createTable.ts)
- [frontend/src/lib/components/apps/components/display/dbtable/queries/relationalKeys.ts](frontend/src/lib/components/apps/components/display/dbtable/queries/relationalKeys.ts)
- [frontend/src/lib/components/apps/components/display/dbtable/tableEditor.ts](frontend/src/lib/components/apps/components/display/dbtable/tableEditor.ts)
- [frontend/src/lib/components/assets/AssetButtons.svelte](frontend/src/lib/components/assets/AssetButtons.svelte)
- [frontend/src/lib/components/assets/AssetsDropdownButton.svelte](frontend/src/lib/components/assets/AssetsDropdownButton.svelte)
- [frontend/src/lib/components/assets/JobAssetsViewer.svelte](frontend/src/lib/components/assets/JobAssetsViewer.svelte)
- [frontend/src/lib/components/assets/lib.ts](frontend/src/lib/components/assets/lib.ts)
- [frontend/src/lib/components/common/table/AgentRow.svelte](frontend/src/lib/components/common/table/AgentRow.svelte)
- [frontend/src/lib/components/dbOps.ts](frontend/src/lib/components/dbOps.ts)
- [frontend/src/lib/components/flows/FlowAssetsHandler.svelte](frontend/src/lib/components/flows/FlowAssetsHandler.svelte)
- [frontend/src/lib/components/flows/agentActions.ts](frontend/src/lib/components/flows/agentActions.ts)
- [frontend/src/lib/components/flows/agentDraft.svelte.ts](frontend/src/lib/components/flows/agentDraft.svelte.ts)
- [frontend/src/lib/components/flows/content/AgentEditorHost.svelte](frontend/src/lib/components/flows/content/AgentEditorHost.svelte)
- [frontend/src/lib/components/flows/content/AgentEditorModal.svelte](frontend/src/lib/components/flows/content/AgentEditorModal.svelte)
- [frontend/src/lib/components/flows/conversations/agentEditorChat.test.ts](frontend/src/lib/components/flows/conversations/agentEditorChat.test.ts)
- [frontend/src/lib/components/flows/conversations/agentEditorChat.ts](frontend/src/lib/components/flows/conversations/agentEditorChat.ts)
- [frontend/src/lib/components/flows/map/FlowModuleSchemaItemViewer.svelte](frontend/src/lib/components/flows/map/FlowModuleSchemaItemViewer.svelte)
- [frontend/src/lib/components/home/HomeAIChat.svelte](frontend/src/lib/components/home/HomeAIChat.svelte)
- [frontend/src/lib/components/home/NoItemFound.svelte](frontend/src/lib/components/home/NoItemFound.svelte)
- [frontend/src/lib/components/sidebar/FavoriteMenu.svelte](frontend/src/lib/components/sidebar/FavoriteMenu.svelte)
- [frontend/src/routes/(root)/(logged)/agents/get/[...path]/+page.svelte](frontend/src/routes/(root)/(logged)/agents/get/[...path]/+page.svelte)
- [frontend/src/routes/(root)/(logged)/assets/+page.svelte](frontend/src/routes/(root)/(logged)/assets/+page.svelte)

</details>



## Purpose and Scope
This document covers the PostgreSQL schema design, migration architecture, offline query verification workflows using `.sqlx`, live/background migrations, and multi-dialect query builder helpers within the Windmill codebase. It details how database state is initialized, migrated safely under concurrent conditions, verified at compile time, and abstracted across multiple database backends (PostgreSQL, MySQL, MS SQL, Snowflake, BigQuery, and DuckDB).

---

## 1. PostgreSQL Schema and Migration Structure

Windmill uses SQLx for compile-time checked queries and schema migration management. The primary database schema handles multi-tenant workspaces, user accounts, jobs, scripts, flows, apps, resource definitions, and execution queues. Migrations reside in the migration directories and are orchestrated upon API server startup.

The `OVERRIDDEN_MIGRATIONS` lazy static mapping in `backend/windmill-api/src/db.rs` intercepts standard SQLx migration execution to apply localized adjustments, strip out platform-specific prefixes (such as `public.` schema qualifiers), or convert standard index operations into concurrent index creations (`CREATE INDEX CONCURRENTLY`) to prevent blocking live production databases.

```mermaid
graph TD
    sub-graph "Natural Language Space"
        A["API Startup Sequence"] --> B["Database Migration Runner"]
        B --> C["Concurrent Index Builder"]
    end
    sub-graph "Code Entity Space"
        B --> D["backend/windmill-api/src/db.rs::OVERRIDDEN_MIGRATIONS"]
        D --> E["backend/windmill-api/src/live_migrations.rs::custom_migrations"]
        C --> F["backend/migrations/20260207000001_concurrent_indexes_v2_job.up.sql"]
    end
```
*Diagram 1: Natural Language to Code Entity mapping for migration overrides and execution.*

Sources: `backend/windmill-api/src/db.rs:35-117`[], `backend/windmill-api/src/live_migrations.rs:20-40`[]

---

## 2. Live and Background Migrations

In addition to synchronous schema migrations performed at startup via SQLx, Windmill provides a live migration framework (`backend/windmill-api/src/live_migrations.rs`) that executes dynamic normalization tasks and long-running background schema updates.

### Custom Boot Migrations
The function `custom_migrations` handles tasks such as:
- Fixing flow versioning migration consistency (`fix_flow_versioning_migration`) [backend/windmill-api/src/live_migrations.rs:84-126]().
- Normalizing user attributes like custom instance replication roles (`normalize_custom_instance_user_attributes`) [backend/windmill-api/src/live_migrations.rs:65-80]().
- Provisioning replication privileges for Postgres triggers on custom-instance datatables (`ensure_custom_instance_replication_user`) [backend/windmill-api/src/live_migrations.rs:46-60]().

### Background Migrations
Heavy or slow schema operations (such as creating audit operation indices or retiring legacy features) are offloaded to `spawn_background_migrations`. These use a PostgreSQL advisory lock (`BACKGROUND_MIGRATIONS_LOCK_ID = 4931072518336401`) to ensure that only a single backend server instance executes the background steps at any given time, preventing race conditions across clustered API nodes.

```mermaid
graph TD
    A["spawn_background_migrations"] --> B["run_background_migrations"]
    B --> C["Acquire pg_advisory_lock"]
    C --> D{"Lock Acquired?"}
    D -- "Yes" --> E["Execute RETIRE_LEGACY_HUB_SYNC"]
    E --> F["Execute AUDIT_OPERATION_INDEX"]
    F --> G["Execute RETIRE_LEGACY_AUDIT"]
    D -- "No" --> H["Skip Background Run"]
```
*Diagram 2: Background migration control flow and advisory locking.*

Sources: `backend/windmill-api/src/live_migrations.rs:134-172`[]

---

## 3. The `.sqlx` Offline Query Cache Workflow

Windmill leverages SQLx's offline mode to allow compilation of backend services without requiring a live PostgreSQL database instance connected during the build phase. 

- **Query Hashes**: Every raw SQL query or macro (`sqlx::query!`, `sqlx::query_as!`) generates a corresponding JSON metadata file stored in `backend/.sqlx/`.
- **Cache Structure**: Each JSON file defines the expected database name, query string, column return types, and parameter bindings. For example, worker ping validation queries are cached as structured descriptions:

```json
{
  "db_name": "PostgreSQL",
  "query": "WITH worker_ids AS (SELECT unnest($1::text[]) as worker)...",
  "describe": {
    "columns": [{"ordinal": 0, "name": "worker", "type_info": "Text"}],
    "parameters": {"Left": ["TextArray"]}
  },
  "hash": "5a219a2532517869578c4504ff3153c43903f929ae5d62fbba12610f89c36d55"
}
```

- **Workflow**: Developers regenerate or update these cache files using `cargo sqlx prepare` whenever SQL queries change in Rust source code, ensuring CI environments can compile successfully using `SQLX_OFFLINE=true`.

Sources: `backend/.sqlx/query-5a219a2532517869578c4504ff3153c43903f929ae5d62fbba12610f89c36d55.json:1-22`[]

---

## 4. Query Builder Helpers and Multi-Dialect Support

To support versatile data querying across different database types (PostgreSQL, MySQL, MS SQL, Snowflake, BigQuery, and DuckDB), Windmill implements unified query builder helpers in `backend/windmill-common/src/query_builders.rs`.

### Key Structs and Enums
- **`DbType`**: Identifies the target SQL dialect (`Postgresql`, `Mysql`, `MsSqlServer`, `Snowflake`, `Bigquery`, `Duckdb`) [backend/windmill-common/src/query_builders.rs:83-90]().
- **`ColumnDef`**: Normalizes column metadata (datatype, nullability, default values, primary key status, and identity configuration) across various database introspection schemas [backend/windmill-common/src/query_builders.rs:122-146]().
- **`SelectOptions`**: Encapsulates query pagination (`limit`, `offset`) and advanced features like DuckLake time-travel snapshot pinning via `version` [backend/windmill-common/src/query_builders.rs:174-180]().

```mermaid
graph TD
    sub-graph "Natural Language Space"
        A["Multi-Dialect Query Execution"] --> B["DuckLake Time-Travel Read"]
        A --> C["Column Metadata Normalization"]
    end
    sub-graph "Code Entity Space"
        B --> D["backend/windmill-common/src/query_builders.rs::duckdb_version_suffix"]
        C --> E["backend/windmill-common/src/query_builders.rs::ColumnDef"]
        E --> F["backend/windmill-common/src/query_builders.rs::DbType"]
    end
```
*Diagram 3: Mapping multi-dialect query abstractions to code entities.*

Sources: `backend/windmill-common/src/query_builders.rs:83-190`[]

---

# Page: Backend Services

# Backend Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/ee-repo-ref.txt](backend/ee-repo-ref.txt)
- [backend/parsers/windmill-parser-yaml/src/lib.rs](backend/parsers/windmill-parser-yaml/src/lib.rs)
- [backend/src/main.rs](backend/src/main.rs)
- [backend/src/monitor.rs](backend/src/monitor.rs)
- [backend/tests/instance_config.rs](backend/tests/instance_config.rs)
- [backend/tests/worker.rs](backend/tests/worker.rs)
- [backend/windmill-alerting/Cargo.toml](backend/windmill-alerting/Cargo.toml)
- [backend/windmill-api-assets/Cargo.toml](backend/windmill-api-assets/Cargo.toml)
- [backend/windmill-api-configs/Cargo.toml](backend/windmill-api-configs/Cargo.toml)
- [backend/windmill-api-debug/Cargo.toml](backend/windmill-api-debug/Cargo.toml)
- [backend/windmill-api-debug/src/lib.rs](backend/windmill-api-debug/src/lib.rs)
- [backend/windmill-api-flow-conversations/Cargo.toml](backend/windmill-api-flow-conversations/Cargo.toml)
- [backend/windmill-api-inputs/Cargo.toml](backend/windmill-api-inputs/Cargo.toml)
- [backend/windmill-api-integration-tests/Cargo.toml](backend/windmill-api-integration-tests/Cargo.toml)
- [backend/windmill-api-integration-tests/tests/slack_approvals_unauthed.rs](backend/windmill-api-integration-tests/tests/slack_approvals_unauthed.rs)
- [backend/windmill-api-integration-tests/tests/trigger_e2e.rs](backend/windmill-api-integration-tests/tests/trigger_e2e.rs)
- [backend/windmill-api-integration-tests/tests/triggers.rs](backend/windmill-api-integration-tests/tests/triggers.rs)
- [backend/windmill-api-npm-proxy/Cargo.toml](backend/windmill-api-npm-proxy/Cargo.toml)
- [backend/windmill-api-npm-proxy/src/lib.rs](backend/windmill-api-npm-proxy/src/lib.rs)
- [backend/windmill-api-npm-proxy/src/store.rs](backend/windmill-api-npm-proxy/src/store.rs)
- [backend/windmill-api-openapi/Cargo.toml](backend/windmill-api-openapi/Cargo.toml)
- [backend/windmill-api-schedule/Cargo.toml](backend/windmill-api-schedule/Cargo.toml)
- [backend/windmill-api-settings/src/lib.rs](backend/windmill-api-settings/src/lib.rs)
- [backend/windmill-api/Cargo.toml](backend/windmill-api/Cargo.toml)
- [backend/windmill-api/src/ai_evals/datasets.rs](backend/windmill-api/src/ai_evals/datasets.rs)
- [backend/windmill-api/src/ai_evals/run.rs](backend/windmill-api/src/ai_evals/run.rs)
- [backend/windmill-api/src/approvals.rs](backend/windmill-api/src/approvals.rs)
- [backend/windmill-api/src/apps.rs](backend/windmill-api/src/apps.rs)
- [backend/windmill-api/src/flows.rs](backend/windmill-api/src/flows.rs)
- [backend/windmill-api/src/jobs.rs](backend/windmill-api/src/jobs.rs)
- [backend/windmill-api/src/lib.rs](backend/windmill-api/src/lib.rs)
- [backend/windmill-api/src/oauth2_oss.rs](backend/windmill-api/src/oauth2_oss.rs)
- [backend/windmill-api/src/scripts.rs](backend/windmill-api/src/scripts.rs)
- [backend/windmill-api/src/slack_approvals.rs](backend/windmill-api/src/slack_approvals.rs)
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
- [backend/windmill-test-utils/Cargo.toml](backend/windmill-test-utils/Cargo.toml)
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
- [docs/npm-proxy-storage.md](docs/npm-proxy-storage.md)
- [frontend/src/lib/components/InstanceSetting.svelte](frontend/src/lib/components/InstanceSetting.svelte)
- [frontend/src/lib/components/InstanceSettings.svelte](frontend/src/lib/components/InstanceSettings.svelte)
- [frontend/src/lib/components/copilot/stepInputFillTelemetry.ts](frontend/src/lib/components/copilot/stepInputFillTelemetry.ts)
- [frontend/src/lib/components/flows/agentTelemetry.ts](frontend/src/lib/components/flows/agentTelemetry.ts)
- [frontend/src/lib/components/flows/content/AgentResourceBar.svelte](frontend/src/lib/components/flows/content/AgentResourceBar.svelte)
- [frontend/src/lib/components/flows/linkedAgentDrafts.test.ts](frontend/src/lib/components/flows/linkedAgentDrafts.test.ts)
- [frontend/src/lib/components/flows/linkedAgentDrafts.ts](frontend/src/lib/components/flows/linkedAgentDrafts.ts)
- [frontend/src/lib/components/instanceSettings.ts](frontend/src/lib/components/instanceSettings.ts)

</details>



This section provides an overview of Windmill's backend Rust services architecture, covering the core crates (`windmill-api*`, `windmill-queue`, `windmill-worker`, `windmill-common`), module organization, and inter-service communication. The backend is designed as a modular system that handles REST API routing, transactional job queuing, multi-language code execution, and workflow orchestration.

For comprehensive technical details, consult the following child pages:
- Job Execution Pipeline: [Job Execution Pipeline](#3.1)
- Language Executors: [Language Executors](#3.2)
- API Server: [API Server](#3.3)
- Workspace Management: [Workspace Management](#3.4)
- Worker Management: [Worker Management](#3.5)
- Secrets and Resource Management: [Secrets and Resource Management](#3.6)
- Scheduling System: [Scheduling System](#3.7)
- Triggers Subsystem: [Triggers Subsystem](#3.8)
- Assets, Pipelines and Data Lake: [Assets, Pipelines and Data Lake](#3.9)
- Observability: Audit Logs, Alerts and Telemetry: [Observability: Audit Logs, Alerts and Telemetry](#3.10)

Sources: [backend/src/main.rs:222-236](), [backend/windmill-api/Cargo.toml:1-15]()

## Service Architecture Overview

Windmill's backend comprises three primary Rust services that can be deployed independently or combined within a single binary. The unified entry point is defined in `backend/src/main.rs`, which parses the `MODE` environment variable to initialize services [backend/src/main.rs:529-627]().

```mermaid
graph TB
    subgraph "Backend Rust Workspace"
        API["windmill-api<br/>(Port 8000)<br/>Axum HTTP Server"]
        Queue["windmill-queue<br/>Job Queue Manager"]
        Worker["windmill-worker<br/>Execution Engine"]
    end
    
    subgraph "Entry Point"
        Main["src/main.rs<br/>windmill_main()"]
        Mode{"MODE env var"}
    end
    
    subgraph "Deployment Modes"
        Standalone["standalone<br/>(all services)"]
        ServerMode["server<br/>(API only)"]
        WorkerMode["worker<br/>(execution only)"]
        AgentMode["agent<br/>(HTTP client)"]
    end
    
    Main --> Mode
    Mode -->|"standalone"| Standalone
    Mode -->|"server"| ServerMode
    Mode -->|"worker"| WorkerMode
    Mode -->|"agent"| AgentMode
    
    Standalone --> API
    Standalone --> Queue
    Standalone --> Worker
    
    ServerMode --> API
    
    WorkerMode --> Worker
    WorkerMode --> Queue
    
    AgentMode --> Worker
    
    API --> Queue
    Queue -.->|"job payload"| Worker
    
    subgraph "Data Layer"
        PostgreSQL[("PostgreSQL<br/>v2_job, v2_job_queue<br/>v2_job_completed")]
        S3["S3-Compatible Storage<br/>(logs, large results)"]
    end
    
    API --> PostgreSQL
    Queue --> PostgreSQL
    Worker --> PostgreSQL
    Worker --> S3
```

**Diagram: Backend Service Modes and Dependencies**

Sources: [backend/src/main.rs:222-236](), [backend/src/main.rs:529-627]()

### Service Crates and Responsibilities

| Crate | Purpose | Key Modules |
|-------|---------|-------------|
| `windmill-api` | REST API server, authentication, OpenAPI, and domain endpoints | `jobs.rs`, `scripts.rs`, `flows.rs`, `workspaces.rs` |
| `windmill-queue` | Transactional job queueing, scheduling, and flow orchestration | `jobs.rs`, `schedule.rs` |
| `windmill-worker` | Job execution engine, language runtimes, sandboxing, and caching | `worker.rs`, `python_executor.rs`, `bun_executor.rs` |
| `windmill-common` | Shared types, global settings, error handling, and utilities | `worker.rs`, `jobs.rs`, `global_settings.rs` |

Sources: [backend/windmill-api/Cargo.toml:1-15](), [backend/windmill-worker/Cargo.toml:1-13]()

## Inter-Service Communication

### SQL-Based Queue Communication

In standard deployment topologies, services communicate via PostgreSQL using transactional queues (`v2_job_queue`) leveraging row-level locking (`FOR UPDATE SKIP LOCKED`).

```mermaid
sequenceDiagram
    participant API as windmill-api<br/>push()
    participant DB as PostgreSQL<br/>v2_job_queue
    participant Queue as windmill-queue<br/>pull()
    participant Worker as windmill-worker<br/>handle_job()
    
    API->>DB: INSERT INTO v2_job_queue<br/>(scheduled_for, tags, suspend)
    API->>DB: INSERT INTO v2_job<br/>(workspace_id, runnable_id, args)
    
    Note over Queue,Worker: Worker Poll Loop
    Worker->>Queue: pull(worker_group, tags)
    Queue->>DB: SELECT * FROM v2_job_queue<br/>WHERE scheduled_for <= NOW()<br/>FOR UPDATE SKIP LOCKED
    DB-->>Queue: MiniPulledJob
    Queue-->>Worker: PulledJob {job, flow_data}
    
    Worker->>Worker: execute_job(lang, code, args)
    Worker->>DB: UPDATE v2_job SET running = true
    Worker->>DB: INSERT INTO v2_job_completed<br/>(result, duration_ms, mem_peak)
    Worker->>Queue: add_completed_job()
    Queue->>DB: DELETE FROM v2_job_queue
```

**Diagram: SQL-Based Job Queue Communication**

Sources: [backend/windmill-queue/src/jobs.rs:1-10](), [backend/windmill-worker/src/worker.rs:963-1015]()

### HTTP-Based Agent Communication

When deployed in agent mode (`AGENT_CONFIG`), workers communicate with a remote API server over HTTP APIs rather than direct database connections [backend/windmill-worker/src/worker.rs:1-42](). For worker registration, groups, and autoscaling details, see [Worker Management](#3.5).

Sources: [backend/windmill-worker/src/worker.rs:1-42](), [backend/windmill-common/src/agent_workers.rs:1-50]()

## Subsystem Overview and Child Pages

The backend services coordinate multiple subsystems. Below is an overview mapped to their respective child pages:

1. **Job Execution Pipeline**: Governs the complete job lifecycle from API submission, queuing in PostgreSQL, worker execution, through result processing and flow advancement. For details, see [Job Execution Pipeline](#3.1).
2. **Language Executors**: Manages language-specific runtimes (Python via `uv`, TypeScript/Bun/Deno, Go, Bash, Rust, C#, Java, Ruby, Nu, PHP, R, Ansible) and multi-tier dependency caching. For details, see [Language Executors](#3.2).
3. **API Server**: Exposes REST endpoints (`windmill-api`), OpenAPI specs, authentication (Bearer token, cookie, OAuth), and scopes. For details, see [API Server](#3.3).
4. **Workspace Management**: Handles workspace CRUD, settings (Slack, AI config, Git sync, S3), export/import, and deployment verification. For details, see [Workspace Management](#3.4).
5. **Worker Management**: Covers worker registration, tagging, worker groups, dedicated agents, and health checks. For details, see [Worker Management](#3.5).
6. **Secrets and Resource Management**: Manages variables, AES-256 encryption keys, interpolation (`$var:`, `$res:`), and SSRF protection. For details, see [Secrets and Resource Management](#3.6).
7. **Scheduling System**: Provides cron-based scheduling, skip handlers, and queue integration. For details, see [Scheduling System](#3.7).
8. **Triggers Subsystem**: Implements native event triggers (HTTP, WebSocket, Kafka, NATS, MQTT, SQS, Webhooks, Postgres CDC). For details, see [Triggers Subsystem](#3.8).
9. **Assets, Pipelines and Data Lake**: Handles the asset graph, pipeline templates, Ducklake materialization, and object storage integration. For details, see [Assets, Pipelines and Data Lake](#3.9).
10. **Observability**: Records audit logs, critical alerts, OpenTelemetry tracing, and metric collection. For details, see [Observability: Audit Logs, Alerts and Telemetry](#3.10).

Sources: [backend/src/main.rs:222-236](), [backend/windmill-api/Cargo.toml:1-15]()

---

# Page: Job Execution Pipeline

# Job Execution Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/ee-repo-ref.txt](backend/ee-repo-ref.txt)
- [backend/parsers/windmill-parser-yaml/src/lib.rs](backend/parsers/windmill-parser-yaml/src/lib.rs)
- [backend/src/main.rs](backend/src/main.rs)
- [backend/src/monitor.rs](backend/src/monitor.rs)
- [backend/tests/app_guest_execution_mode.rs](backend/tests/app_guest_execution_mode.rs)
- [backend/tests/bun_jobs.rs](backend/tests/bun_jobs.rs)
- [backend/tests/flow_engine_parity.rs](backend/tests/flow_engine_parity.rs)
- [backend/tests/instance_config.rs](backend/tests/instance_config.rs)
- [backend/tests/job_payload.rs](backend/tests/job_payload.rs)
- [backend/tests/otel.rs](backend/tests/otel.rs)
- [backend/tests/python_jobs.rs](backend/tests/python_jobs.rs)
- [backend/tests/worker.rs](backend/tests/worker.rs)
- [backend/windmill-api-settings/src/lib.rs](backend/windmill-api-settings/src/lib.rs)
- [backend/windmill-api/Cargo.toml](backend/windmill-api/Cargo.toml)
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
- [backend/windmill-common/src/otel_oss.rs](backend/windmill-common/src/otel_oss.rs)
- [backend/windmill-common/src/scripts.rs](backend/windmill-common/src/scripts.rs)
- [backend/windmill-common/src/utils.rs](backend/windmill-common/src/utils.rs)
- [backend/windmill-common/src/worker.rs](backend/windmill-common/src/worker.rs)
- [backend/windmill-queue/src/jobs.rs](backend/windmill-queue/src/jobs.rs)
- [backend/windmill-test-utils/src/lib.rs](backend/windmill-test-utils/src/lib.rs)
- [backend/windmill-types/src/flow_status.rs](backend/windmill-types/src/flow_status.rs)
- [backend/windmill-types/src/jobs.rs](backend/windmill-types/src/jobs.rs)
- [backend/windmill-worker/Cargo.toml](backend/windmill-worker/Cargo.toml)
- [backend/windmill-worker/loader_builder.bun.js](backend/windmill-worker/loader_builder.bun.js)
- [backend/windmill-worker/src/ansible_executor.rs](backend/windmill-worker/src/ansible_executor.rs)
- [backend/windmill-worker/src/bash_executor.rs](backend/windmill-worker/src/bash_executor.rs)
- [backend/windmill-worker/src/bun_executor.rs](backend/windmill-worker/src/bun_executor.rs)
- [backend/windmill-worker/src/common.rs](backend/windmill-worker/src/common.rs)
- [backend/windmill-worker/src/csharp_executor.rs](backend/windmill-worker/src/csharp_executor.rs)
- [backend/windmill-worker/src/deno_executor.rs](backend/windmill-worker/src/deno_executor.rs)
- [backend/windmill-worker/src/global_cache.rs](backend/windmill-worker/src/global_cache.rs)
- [backend/windmill-worker/src/go_executor.rs](backend/windmill-worker/src/go_executor.rs)
- [backend/windmill-worker/src/handle_child.rs](backend/windmill-worker/src/handle_child.rs)
- [backend/windmill-worker/src/java_executor.rs](backend/windmill-worker/src/java_executor.rs)
- [backend/windmill-worker/src/job_logger.rs](backend/windmill-worker/src/job_logger.rs)
- [backend/windmill-worker/src/lib.rs](backend/windmill-worker/src/lib.rs)
- [backend/windmill-worker/src/nu_executor.rs](backend/windmill-worker/src/nu_executor.rs)
- [backend/windmill-worker/src/php_executor.rs](backend/windmill-worker/src/php_executor.rs)
- [backend/windmill-worker/src/python_executor.rs](backend/windmill-worker/src/python_executor.rs)
- [backend/windmill-worker/src/resource_metrics.rs](backend/windmill-worker/src/resource_metrics.rs)
- [backend/windmill-worker/src/result_processor.rs](backend/windmill-worker/src/result_processor.rs)
- [backend/windmill-worker/src/ruby_executor.rs](backend/windmill-worker/src/ruby_executor.rs)
- [backend/windmill-worker/src/rust_executor.rs](backend/windmill-worker/src/rust_executor.rs)
- [backend/windmill-worker/src/worker.rs](backend/windmill-worker/src/worker.rs)
- [backend/windmill-worker/src/worker_flow.rs](backend/windmill-worker/src/worker_flow.rs)
- [backend/windmill-worker/src/worker_lockfiles.rs](backend/windmill-worker/src/worker_lockfiles.rs)
- [frontend/src/lib/components/InstanceSetting.svelte](frontend/src/lib/components/InstanceSetting.svelte)
- [frontend/src/lib/components/InstanceSettings.svelte](frontend/src/lib/components/InstanceSettings.svelte)
- [frontend/src/lib/components/instanceSettings.ts](frontend/src/lib/components/instanceSettings.ts)

</details>



## Purpose and Scope

The Job Execution Pipeline describes the complete lifecycle of a job in Windmill, from the moment it's submitted to the queue until its results are stored and processed. This pipeline handles job queuing, worker polling, execution across multiple languages, real-time monitoring, and result persistence. Understanding this pipeline is essential for comprehending how Windmill executes scripts and flows reliably at scale.

This page covers:
- Job submission and queue operations
- Worker job pulling with `FOR UPDATE SKIP LOCKED`
- Job execution and language routing
- Runtime monitoring and progress tracking
- Result processing and persistence
- Flow orchestration and step coordination

For details about the API endpoints that trigger jobs, see [API Server](#3.3). For language-specific execution details, see [Language Executors](#3.2).

Sources: [backend/windmill-api/src/jobs.rs:1-10](), [backend/windmill-worker/src/worker.rs:1-50]()

## Job Lifecycle Overview

The job execution pipeline consists of five main phases that every job passes through:

```mermaid
sequenceDiagram
    participant Client
    participant API as "windmill-api"
    participant Queue as "v2_job_queue"
    participant Worker as "windmill-worker"
    participant Runtime as "v2_job_runtime"
    participant Completed as "v2_job_completed"
    
    Note over Client,Completed: "Phase 1: Job Submission"
    Client->>API: "POST /api/w/:workspace/jobs/run/p/:path"
    API->>Queue: "INSERT INTO v2_job_queue"
    API-->>Client: "job_id"
    
    Note over Client,Completed: "Phase 2: Job Pulling"
    Worker->>Queue: "SELECT FOR UPDATE SKIP LOCKED"
    Queue-->>Worker: "PulledJob"
    
    Note over Client,Completed: "Phase 3: Execution & Monitoring"
    Worker->>Runtime: "INSERT v2_job_runtime (ping)"
    loop "Every 50ms"
        Worker->>Runtime: "UPDATE ping, memory_peak"
    end
    Worker->>Worker: "Execute via language handler"
    
    Note over Client,Completed: "Phase 4: Result Processing"
    Worker->>Worker: "Serialize result"
    alt "Result > 2MB"
        Worker->>S3: "Upload to object store"
    end
    
    Note over Client,Completed: "Phase 5: Completion"
    Worker->>Completed: "INSERT v2_job_completed"
    Worker->>Queue: "DELETE FROM v2_job_queue"
    Client->>API: "GET /api/w/:workspace/jobs/completed/get/:id"
    API-->>Client: "Job result"
```

**Complete Job Execution Pipeline**

Sources: [backend/windmill-api/src/jobs.rs:150-170](), [backend/windmill-worker/src/worker.rs:938-1095](), [backend/windmill-queue/src/jobs.rs:753-911]()

## Phase 1: Job Submission and Queuing

### Job Queue Operations

Jobs enter the system through the `push()` function in `windmill-queue`, which handles insertion into `v2_job_queue`:

```mermaid
graph TB
    subgraph "windmill_queue::push()"
        PA["PushArgs"]
        PIL["PushIsolationLevel"]
        JP["JobPayload"]
    end
    
    subgraph "v2_job_queue Table"
        ID["id: UUID"]
        WS["workspace_id: String"]
        TAG["tag: String"]
        SF["scheduled_for: DateTime"]
        RUN["running: bool"]
        SUS["suspend_until: DateTime?"]
        CB["canceled_by: String?"]
    end
    
    subgraph "v2_job Table"
        JID["id: UUID"]
        KIND["kind: JobKind"]
        ARGS["args: Json"]
        PERM["permissioned_as: String"]
        PARENT["parent_job: UUID?"]
        ROOT["root_job: UUID?"]
    end
    
    PA --> PIL
    JP --> PA
    PIL --> ID
    PA --> WS
    PA --> TAG
    PA --> SF
    
    ID --> JID
    KIND --> JP
    ARGS --> PA
```

**Job Push Architecture**

The `push()` function coordinates job insertion across multiple tables with proper isolation:

| Isolation Level | Use Case | Behavior |
|----------------|----------|----------|
| `IsolatedRoot(Pool<Postgres>)` | New transaction | Creates fresh DB transaction |
| `Isolated(Transaction)` | Nested push | Uses existing transaction |
| `Transaction(Transaction)` | Direct control | Caller manages transaction |

The function signature is:
```rust
pub async fn push<'c, R: rsmq_async::RsmqConnection + Clone + Send>(
    db: &DB,
    tx: PushIsolationLevel<'c>,
    workspace_id: &str,
    job_payload: JobPayload,
    args: PushArgs<'c>,
) -> Result<(Uuid, PushIsolationLevel<'c>)>
```

Sources: [backend/windmill-queue/src/jobs.rs:2040-2400]()

### Scheduling and Tag Assignment

Jobs are assigned to worker groups via the `tag` field in `v2_job_queue`:

```mermaid
graph LR
    subgraph "Tag Resolution"
        ST["Script/Flow tag"]
        DT["Default tag"]
        WG["WORKER_GROUP"]
    end
    
    subgraph "Worker Matching"
        WC["WORKER_CONFIG.worker_tags"]
        PTQ["Pull query with tag filter"]
    end
    
    subgraph "Priority"
        P1["Priority 1: Script tag"]
        P2["Priority 2: Default workspace tag"]
        P3["Priority 3: Default worker group"]
    end
    
    ST --> P1
    DT --> P2
    WG --> P3
    
    P1 --> PTQ
    P2 --> PTQ
    P3 --> PTQ
    
    PTQ --> WC
```

**Tag-Based Worker Assignment**

Sources: [backend/windmill-queue/src/jobs.rs:2200-2250](), [backend/windmill-worker/src/worker_utils.rs:1-50]()

## Phase 2: Job Pulling with Concurrency Control

### Worker Polling Loop

Workers continuously poll for jobs using the `pull()` function with `FOR UPDATE SKIP LOCKED`:

```mermaid
sequenceDiagram
    participant Worker as "run_worker()"
    participant PullFn as "windmill_queue::pull()"
    participant DB as "PostgreSQL"
    participant Queue as "v2_job_queue"
    
    loop "Every SLEEP_QUEUE ms"
        Worker->>PullFn: "pull()"
        PullFn->>DB: "BEGIN TRANSACTION"
        PullFn->>Queue: "SELECT FOR UPDATE SKIP LOCKED"
        
        alt "Job Available"
            Queue-->>PullFn: "Row locked"
            PullFn->>Queue: "UPDATE running = true"
            PullFn->>DB: "COMMIT"
            PullFn-->>Worker: "Some(PulledJob)"
            Worker->>Worker: "handle_queued_job()"
        else "No Job Available"
            PullFn->>DB: "ROLLBACK"
            PullFn-->>Worker: "None"
            Worker->>Worker: "sleep(SLEEP_QUEUE)"
        end
    end
```

**Worker Polling with FOR UPDATE SKIP LOCKED**

The `FOR UPDATE SKIP LOCKED` clause ensures that multiple workers can poll concurrently without blocking each other, claiming distinct jobs atomically.

Sources: [backend/windmill-queue/src/jobs.rs:1730-1850](), [backend/windmill-worker/src/worker.rs:1003-1095]()

### Pull Query Construction

The `make_pull_query()` function builds worker-specific SQL queries based on tag arrays, schedules, and priorities [backend/windmill-common/src/worker.rs:465-520]().

Sources: [backend/windmill-common/src/worker.rs:465-520](), [backend/windmill-queue/src/jobs.rs:1730-1780]()

## Phase 3: Job Execution and Language Routing

### Execution Dispatch

Once a job is pulled, `handle_queued_job()` routes it to the appropriate executor based on `JobKind`:

```mermaid
graph TB
    subgraph "handle_queued_job()"
        HQJ["handle_queued_job()"]
        JK["match job.job_kind"]
    end
    
    subgraph "Script Executors"
        HPJ["handle_python_job()"]
        HDJ["handle_deno_job()"]
        HBJ["handle_bun_job()"]
        HGJ["handle_go_job()"]
    end
    
    subgraph "Special Handlers"
        HF["handle_flow()"]
        HDEP["handle_flow_dependency_job()"]
    end
    
    subgraph "Database Executors"
        PG["do_postgresql()"]
    end
    
    HQJ --> JK
    JK -->|"Script(Python3)"| HPJ
    JK -->|"Script(Deno)"| HDJ
    JK -->|"Script(Bun)"| HBJ
    JK -->|"Script(Go)"| HGJ
    JK -->|"FlowDependencies"| HDEP
    JK -->|"Flow"| HF
    JK -->|"PostgreSQL"| PG
```

**Job Routing by JobKind**

Sources: [backend/windmill-worker/src/worker.rs:1233-1400](), [backend/windmill-common/src/jobs.rs:80-120]()

### Job Directory Creation

Each job gets an isolated directory for execution (`{TMP_DIR}/{worker_name}/{job_id}`) [backend/windmill-worker/src/worker.rs:930-936]().

Sources: [backend/windmill-worker/src/worker.rs:930-936](), [backend/windmill-common/src/worker.rs:25-35]()

## Phase 4: Runtime Monitoring and Progress Tracking

### Worker Ping System

Workers continuously update `v2_job_runtime` to signal liveness, allowing the zombie monitor to detect crashed workers [backend/windmill-worker/src/worker_utils.rs:1-100]().

Sources: [backend/windmill-worker/src/worker_utils.rs:1-100](), [backend/src/monitor.rs:400-600]()

### Log Streaming

Logs are incrementally appended to `job_logs` using `append_logs()` [backend/windmill-queue/src/jobs.rs:354-401]().

Sources: [backend/windmill-queue/src/jobs.rs:354-401](), [backend/windmill-api/src/jobs.rs:1450-1550]()

## Phase 5: Result Processing and Completion

### Result Size Handling

Results under 2MB are stored directly in `v2_job_completed.result` (JSONB), while larger results are uploaded to S3-compatible object storage [backend/windmill-worker/src/worker.rs:454]().

Sources: [backend/windmill-worker/src/worker.rs:454](), [backend/windmill-common/src/s3_helpers.rs:100-200]()

### Job Completion Transaction

The `add_completed_job()` function atomically moves a job from queue to completed and triggers parent flow advancement [backend/windmill-queue/src/jobs.rs:875-950]().

Sources: [backend/windmill-queue/src/jobs.rs:875-950](), [backend/windmill-worker/src/result_processor.rs:50-150]()

### Background Result Processor

A dedicated background task (`start_background_processor()`) processes completions asynchronously to decouple execution from database writes [backend/windmill-worker/src/result_processor.rs:10-200]().

Sources: [backend/windmill-worker/src/result_processor.rs:10-200](), [backend/windmill-worker/src/worker.rs:727-774]()

## Flow Orchestration

### Flow Step Coordination

Flows orchestrate multiple jobs through `handle_flow()` and `update_flow_status_after_job_completion()`, maintaining state in `v2_job_status.flow_status` [backend/windmill-worker/src/worker_flow.rs:131-245]().

Sources: [backend/windmill-worker/src/worker_flow.rs:131-245](), [backend/windmill-common/src/flow_status.rs:1]()

### Same-Worker Flow Optimization

When `flow.same_worker = true`, sequential modules execute on the same worker process without queueing overhead [backend/windmill-worker/src/worker_flow.rs:1500-1700]().

Sources: [backend/windmill-worker/src/worker_flow.rs:1500-1700](), [backend/windmill-worker/src/worker.rs:456-458]()

## Language Execution Integration

Language-specific execution is handled by dedicated executor modules. See [Language Executors](#3.2) for deeper details.

Sources: [backend/windmill-worker/src/worker.rs:1233-1400]()

## Error Handling and Recovery

Errors are handled gracefully via `handle_job_error()` and `add_completed_job_error()`, triggering workspace error handlers and retries where applicable [backend/windmill-worker/src/worker.rs:1500-1700]().

Sources: [backend/windmill-worker/src/worker.rs:1500-1700](), [backend/windmill-queue/src/jobs.rs:689-750]()

## Monitoring and Observability

The pipeline reports Prometheus metrics, tracking execution duration, queue depth, memory peaks, and worker health [backend/src/monitor.rs:400-600]().

Sources: [backend/src/monitor.rs:400-600](), [backend/windmill-worker/src/worker.rs:975-1000]()

---

# Page: Language Executors

# Language Executors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/.sqlx/query-47f34b18306f043bdbd7dc74c3c83ac80b669a910eada527c2a75f5cbf7d830d.json](backend/.sqlx/query-47f34b18306f043bdbd7dc74c3c83ac80b669a910eada527c2a75f5cbf7d830d.json)
- [backend/THREAT_MODEL.md](backend/THREAT_MODEL.md)
- [backend/ee-repo-ref.txt](backend/ee-repo-ref.txt)
- [backend/parsers/windmill-parser-yaml/src/lib.rs](backend/parsers/windmill-parser-yaml/src/lib.rs)
- [backend/src/main.rs](backend/src/main.rs)
- [backend/src/monitor.rs](backend/src/monitor.rs)
- [backend/tests/instance_config.rs](backend/tests/instance_config.rs)
- [backend/tests/worker.rs](backend/tests/worker.rs)
- [backend/windmill-api-settings/src/lib.rs](backend/windmill-api-settings/src/lib.rs)
- [backend/windmill-api/Cargo.toml](backend/windmill-api/Cargo.toml)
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
- [backend/windmill-common/src/workspace_dependencies.rs](backend/windmill-common/src/workspace_dependencies.rs)
- [backend/windmill-queue/src/jobs.rs](backend/windmill-queue/src/jobs.rs)
- [backend/windmill-worker/Cargo.toml](backend/windmill-worker/Cargo.toml)
- [backend/windmill-worker/build.rs](backend/windmill-worker/build.rs)
- [backend/windmill-worker/src/ansible_executor.rs](backend/windmill-worker/src/ansible_executor.rs)
- [backend/windmill-worker/src/bash_executor.rs](backend/windmill-worker/src/bash_executor.rs)
- [backend/windmill-worker/src/bun_executor.rs](backend/windmill-worker/src/bun_executor.rs)
- [backend/windmill-worker/src/common.rs](backend/windmill-worker/src/common.rs)
- [backend/windmill-worker/src/csharp_executor.rs](backend/windmill-worker/src/csharp_executor.rs)
- [backend/windmill-worker/src/deno_executor.rs](backend/windmill-worker/src/deno_executor.rs)
- [backend/windmill-worker/src/global_cache.rs](backend/windmill-worker/src/global_cache.rs)
- [backend/windmill-worker/src/go_executor.rs](backend/windmill-worker/src/go_executor.rs)
- [backend/windmill-worker/src/java_executor.rs](backend/windmill-worker/src/java_executor.rs)
- [backend/windmill-worker/src/js_eval.rs](backend/windmill-worker/src/js_eval.rs)
- [backend/windmill-worker/src/lib.rs](backend/windmill-worker/src/lib.rs)
- [backend/windmill-worker/src/nu_executor.rs](backend/windmill-worker/src/nu_executor.rs)
- [backend/windmill-worker/src/php_executor.rs](backend/windmill-worker/src/php_executor.rs)
- [backend/windmill-worker/src/prepare_deps.rs](backend/windmill-worker/src/prepare_deps.rs)
- [backend/windmill-worker/src/python_executor.rs](backend/windmill-worker/src/python_executor.rs)
- [backend/windmill-worker/src/python_versions.rs](backend/windmill-worker/src/python_versions.rs)
- [backend/windmill-worker/src/result_processor.rs](backend/windmill-worker/src/result_processor.rs)
- [backend/windmill-worker/src/ruby_executor.rs](backend/windmill-worker/src/ruby_executor.rs)
- [backend/windmill-worker/src/rust_executor.rs](backend/windmill-worker/src/rust_executor.rs)
- [backend/windmill-worker/src/worker.rs](backend/windmill-worker/src/worker.rs)
- [backend/windmill-worker/src/worker_flow.rs](backend/windmill-worker/src/worker_flow.rs)
- [backend/windmill-worker/src/worker_lockfiles.rs](backend/windmill-worker/src/worker_lockfiles.rs)
- [debugger/Dockerfile](debugger/Dockerfile)
- [debugger/README.md](debugger/README.md)
- [debugger/dap_debug_service.ts](debugger/dap_debug_service.ts)
- [debugger/dap_websocket_server.py](debugger/dap_websocket_server.py)
- [debugger/dap_websocket_server_bun.ts](debugger/dap_websocket_server_bun.ts)
- [debugger/nsjail.debug.config.proto](debugger/nsjail.debug.config.proto)
- [debugger/test_dap_server.py](debugger/test_dap_server.py)
- [debugger/test_debug_service.ts](debugger/test_debug_service.ts)
- [docker/DockerfileExtra](docker/DockerfileExtra)
- [docker/entrypoint-extra.sh](docker/entrypoint-extra.sh)
- [docker/test_windmill_extra.ts](docker/test_windmill_extra.ts)
- [frontend/src/lib/components/DependenciesDeploymentWarning.svelte](frontend/src/lib/components/DependenciesDeploymentWarning.svelte)
- [frontend/src/lib/components/InstanceSetting.svelte](frontend/src/lib/components/InstanceSetting.svelte)
- [frontend/src/lib/components/InstanceSettings.svelte](frontend/src/lib/components/InstanceSettings.svelte)
- [frontend/src/lib/components/WorkspaceDependenciesEditor.svelte](frontend/src/lib/components/WorkspaceDependenciesEditor.svelte)
- [frontend/src/lib/components/debug/dapClient.ts](frontend/src/lib/components/debug/dapClient.ts)
- [frontend/src/lib/components/instanceSettings.ts](frontend/src/lib/components/instanceSettings.ts)
- [frontend/src/lib/components/workspaceSettings/WorkspaceDependenciesSettings.svelte](frontend/src/lib/components/workspaceSettings/WorkspaceDependenciesSettings.svelte)
- [lsp/pyls_launcher.py](lsp/pyls_launcher.py)
- [multiplayer/package-lock.json](multiplayer/package-lock.json)

</details>



## Purpose and Scope

This document covers the multi-language execution system in Windmill that handles running scripts across a wide variety of programming languages, including Python, TypeScript/JavaScript (Bun/Deno), Go, Rust, Java, C#, PHP, Bash, PowerShell, Nushell, and Ansible, alongside database query executors [backend/windmill-worker/src/worker.rs:130-195](). The language executors are responsible for dependency management, compilation/bundling, sandboxed execution, and result collection.

Because this is a parent page, it provides a high-level overview of language-specific execution modules and caching strategies. For deeper technical details, refer to the following child pages:
- For SQL and database engines (PostgreSQL, MySQL, MSSQL, Snowflake, BigQuery, Oracle, DuckDB), see [SQL and Database Executors](#3.2.1).
- For process isolation, containerization, and nsjail configurations per language, see [Sandboxing with nsjail](#3.2.2).
- For static analysis, metadata extraction, and parser crates (`windmill-parser`), see [Script Parsers and Metadata Inference](#3.2.3).

## Architecture Overview

The language executor architecture is structured around a central dispatcher inside `handle_job()` in [backend/windmill-worker/src/worker.rs](), which inspects the `ScriptLang` or job payload kind and routes execution to language-specific handler modules [backend/windmill-worker/src/worker.rs:130-195](). Each executor manages its own runtime environment, dependency setup, and caching layers.

Title: Executor Dispatch Architecture
```mermaid
flowchart TB
    subgraph WorkerLayer ["backend/windmill-worker/src/worker.rs"]
        direction TB
        HandleJob["handle_job()"]
    end

    subgraph ExecutorModules ["Language Execution Modules"]
        direction TB
        PyExec["python_executor.rs::handle_python_job()"]
        BunExec["bun_executor.rs::handle_bun_job()"]
        GoExec["go_executor.rs::handle_go_job()"]
        RustExec["rust_executor.rs::handle_rust_job()"]
        SqlExec["pg_executor.rs::do_postgresql<br/>mysql_executor.rs::do_mysql<br/>duckdb_executor.rs::do_duckdb"]
    end

    subgraph CachingLayer ["Cache & Storage Constants"]
        direction TB
        PyCache["PY310_CACHE_DIR<br/>PY311_CACHE_DIR<br/>UV_CACHE_DIR"]
        BunCache["BUN_CACHE_DIR<br/>BUN_BUNDLE_CACHE_DIR"]
        GoCache["GO_CACHE_DIR<br/>GO_BIN_CACHE_DIR"]
    end

    HandleJob -->|"ScriptLang::Python3"| PyExec
    HandleJob -->|"ScriptLang::Bun"| BunExec
    HandleJob -->|"ScriptLang::Go"| GoExec
    HandleJob -->|"ScriptLang::Rust"| RustExec
    HandleJob -->|"ScriptLang::Postgres / DuckDB"| SqlExec

    PyExec --> PyCache
    BunExec --> BunCache
    GoExec --> GoCache
```
Sources: [backend/windmill-worker/src/worker.rs:130-195](), [backend/windmill-worker/src/python_executor.rs:1-45](), [backend/windmill-worker/src/bun_executor.rs:1-45]()

## Language-Specific Executors

Windmill supports a diverse ecosystem of compiled and interpreted languages. Each executor bridges user-defined scripts with the container or sandbox environment:

- **Python**: Managed via `uv` for ultra-fast pip resolution and virtual environment creation, supporting multiple Python versions (3.10 through 3.14) [backend/windmill-worker/src/python_executor.rs:40-70](). For details on sandboxing and parsing, see [Sandboxing with nsjail](#3.2.2) and [Script Parsers and Metadata Inference](#3.2.3).
- **TypeScript & JavaScript**: Executed via Bun or Deno. Bun provides pre-bundling capabilities [backend/windmill-worker/src/bun_executor.rs:696-864]() and composite lockfile parsing (`bun.lock` / `bun.lockb`) [backend/windmill-worker/src/bun_executor.rs:68-92](). Deno handles secure TypeScript execution with remote import resolution.
- **Go & Rust**: Compiled natively into cached binaries using `go build` [backend/windmill-worker/src/go_executor.rs:84-400]() and `cargo build` [backend/windmill-worker/src/rust_executor.rs](), avoiding runtime interpreter overhead and optimizing cold starts.
- **Other Languages**: Dedicated modules handle C# (`dotnet`) [backend/windmill-worker/src/csharp_executor.rs](), Java (`Coursier` / Maven) [backend/windmill-worker/src/java_executor.rs](), PHP (`Composer`) [backend/windmill-worker/src/php_executor.rs](), Ruby, Nushell, PowerShell, Bash, and Ansible [backend/windmill-worker/src/worker.rs:130-195]().

Sources: [backend/windmill-worker/src/worker.rs:130-195](), [backend/windmill-worker/src/python_executor.rs:40-70](), [backend/windmill-worker/src/bun_executor.rs:68-92](), [backend/windmill-worker/src/go_executor.rs:84-400]()

## Dependency Management and Caching Strategies

To ensure high performance across repeated job runs, Windmill employs tiered dependency caching and compilation caches. Heavy assets like virtual environments, compiled Go/Rust binaries, and npm packages are cached locally under `/tmp/windmill/cache/` or shared globally via S3 object storage in Enterprise deployments [backend/windmill-worker/src/global_cache.rs]() [backend/src/main.rs:120-130]().

Title: Dependency and Caching Pipeline
```mermaid
flowchart LR
    subgraph JobRuntime ["Job Execution Context"]
        Script["Script Payload"] --> ResolveDeps["Dependency Resolver<br/>uv_pip_compile / gen_bun_lockfile"]
    end

    subgraph LocalCacheDirs ["Local Disk Caches"]
        UvCache["UV_CACHE_DIR<br/>/tmp/windmill/cache/uv"]
        GoBinCache["GO_BIN_CACHE_DIR<br/>/tmp/windmill/cache/gobin"]
        BunCache["BUN_CACHE_DIR<br/>/tmp/windmill/cache_nomount/bun"]
    end

    subgraph EnterpriseCloud ["Enterprise Global Storage"]
        S3Store["S3 Object Store<br/>pull_from_tar() / build_tar_and_push()"]
    end

    ResolveDeps -->|"Cache Miss"| UvCache
    ResolveDeps -->|"Cache Miss"| GoBinCache
    ResolveDeps -->|"Cache Miss"| BunCache
    UvCache -.->|"EE Sync"| S3Store
    GoBinCache -.->|"EE Sync"| S3Store
```
Sources: [backend/windmill-worker/src/python_executor.rs:177-334](), [backend/windmill-worker/src/bun_executor.rs:94-234](), [backend/src/main.rs:120-130](), [backend/windmill-worker/src/global_cache.rs]()

## Related Child Pages

- **[SQL and Database Executors](#3.2.1)**: Covers database query runners, parameter binding, and DuckDB FFI integration.
- **[Sandboxing with nsjail](#3.2.2)**: Explains security boundaries, namespace isolation, and protobuf configurations per language.
- **[Script Parsers and Metadata Inference](#3.2.3)**: Documents `windmill-parser` crates, AST extraction, and WASM parser bundles for the frontend.

---

# Page: SQL and Database Executors

# SQL and Database Executors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/refine/SKILL.md](.claude/skills/refine/SKILL.md)
- [.claude/skills/rust-backend/SKILL.md](.claude/skills/rust-backend/SKILL.md)
- [.claude/skills/svelte-frontend/SKILL.md](.claude/skills/svelte-frontend/SKILL.md)
- [CLAUDE.md](CLAUDE.md)
- [backend/CLAUDE.md](backend/CLAUDE.md)
- [backend/parsers/windmill-parser-sql/src/lib.rs](backend/parsers/windmill-parser-sql/src/lib.rs)
- [backend/parsers/windmill-parser-wasm/pkg/package.json](backend/parsers/windmill-parser-wasm/pkg/package.json)
- [backend/parsers/windmill-parser-wasm/pkg/windmill_parser_wasm.js](backend/parsers/windmill-parser-wasm/pkg/windmill_parser_wasm.js)
- [backend/parsers/windmill-parser-wasm/pkg/windmill_parser_wasm_bg.wasm](backend/parsers/windmill-parser-wasm/pkg/windmill_parser_wasm_bg.wasm)
- [backend/summarize_schema.py](backend/summarize_schema.py)
- [backend/summarized_schema.txt](backend/summarized_schema.txt)
- [backend/windmill-duckdb-ffi-internal/Cargo.lock](backend/windmill-duckdb-ffi-internal/Cargo.lock)
- [backend/windmill-duckdb-ffi-internal/Cargo.toml](backend/windmill-duckdb-ffi-internal/Cargo.toml)
- [backend/windmill-duckdb-ffi-internal/README_DEV.md](backend/windmill-duckdb-ffi-internal/README_DEV.md)
- [backend/windmill-duckdb-ffi-internal/build_dev.sh](backend/windmill-duckdb-ffi-internal/build_dev.sh)
- [backend/windmill-duckdb-ffi-internal/src/lib.rs](backend/windmill-duckdb-ffi-internal/src/lib.rs)
- [backend/windmill-worker/src/bigquery_executor.rs](backend/windmill-worker/src/bigquery_executor.rs)
- [backend/windmill-worker/src/duckdb_executor.rs](backend/windmill-worker/src/duckdb_executor.rs)
- [backend/windmill-worker/src/mssql_executor.rs](backend/windmill-worker/src/mssql_executor.rs)
- [backend/windmill-worker/src/mysql_executor.rs](backend/windmill-worker/src/mysql_executor.rs)
- [backend/windmill-worker/src/oracledb_executor.rs](backend/windmill-worker/src/oracledb_executor.rs)
- [backend/windmill-worker/src/pg_executor.rs](backend/windmill-worker/src/pg_executor.rs)
- [backend/windmill-worker/src/snowflake_executor.rs](backend/windmill-worker/src/snowflake_executor.rs)
- [frontend/CLAUDE.md](frontend/CLAUDE.md)
- [wm-ts-nav/src/indexer.rs](wm-ts-nav/src/indexer.rs)
- [wm-ts-nav/src/main.rs](wm-ts-nav/src/main.rs)

</details>



### Purpose and Scope
This page details the architecture and implementation of SQL and database script execution within the Windmill worker (`windmill-worker`). It covers the unified SQL parsing layer (`windmill-parser-sql`), connection pooling and caching models for PostgreSQL, the isolated FFI runner architecture for DuckDB (`windmill-duckdb-ffi-internal`), and executor implementations for enterprise and cloud data warehouses (MySQL, MS SQL, Snowflake, BigQuery, and Oracle).

---

## 1. SQL Parsing and Argument Binding Architecture

Before any database query is executed, the worker parses the source code using specialized parser crates to extract signatures, inline resource definitions, S3 output modes, and individual statement blocks.

### Key Parser Functions
- `parse_pgsql_sig` / `parse_pgsql_sig_with_typed_schema`: Extracts argument signatures and optional type annotations from PostgreSQL blocks [backend/parsers/windmill-parser-sql/src/lib.rs:59-62]().
- `parse_db_resource`: Locates inline database resource attachments using regex matching [backend/parsers/windmill-parser-sql/src/lib.rs:150-153]().
- `parse_s3_mode`: Parses S3 stream-mode annotations (`-- s3 prefix=... storage=... format=...`) [backend/parsers/windmill-parser-sql/src/lib.rs:160-194]().
- `parse_sql_blocks`: Splits multi-statement SQL scripts into discrete execution units based on semicolon boundaries and dollar-quote tracking [backend/parsers/windmill-parser-sql/src/lib.rs:196-216]().
- `sanitize_and_interpolate_unsafe_sql_args`: Sanitizes and binds user parameters into raw SQL strings when native parameter binding is unavailable or unsafe [backend/windmill-worker/src/sanitized_sql_params.rs]() (referenced across executors).

```mermaid
graph TD
    A["JobPayload"] --> B["parse_sql_blocks"]
    A --> C["parse_db_resource"]
    A --> D["parse_s3_mode"]
    A --> E["parse_pgsql_sig"]
    B --> F["do_pg / do_mysql / do_duckdb"]
    C --> G["AuthedClient::get_resource_value_interpolated"]
    D --> H["s3_stream_and_upload_with_logs"]
    E --> I["sanitize_and_interpolate_unsafe_sql_args"]
```
*Sources: `backend/parsers/windmill-parser-sql/src/lib.rs:59-216`*, `backend/windmill-worker/src/pg_executor.rs:105-122`

---

## 2. PostgreSQL Executor and Connection Caching

The PostgreSQL executor (`backend/windmill-worker/src/pg_executor.rs`) implements a sophisticated connection caching and pooling mechanism (`PgConnectionCache`) designed to optimize execution latency across short-lived script runs while preventing connection leaks behind session-mode poolers like PgBouncer or RDS Proxy [backend/windmill-worker/src/pg_executor.rs:58-94]().

### Connection Caching Invariants
- **Idle Connections**: Maintained in an LRU list (`idle`) per pool scope [backend/windmill-worker/src/pg_executor.rs:96-102]().
- **Pool Scope (`pg_pool_scope`)**: Isolates connection pools by lowercased hostname, port, database name, and login name [backend/windmill-worker/src/pg_executor.rs:145-155]().
- **Stall Protections**: If a job runs on its own dedicated connection longer than `PG_OWN_CONNECTION_STALL` (5 seconds), the cache evicts idle connections in that scope to prevent pooler deadlocks [backend/windmill-worker/src/pg_executor.rs:67-77]().
- **Session Reset (`PG_SESSION_RESET`)**: Prior to reusing a cached connection, the executor executes `RESET ALL; RESET SESSION AUTHORIZATION; UNLISTEN *; CLOSE ALL; SELECT pg_advisory_unlock_all();` to wipe session state [backend/windmill-worker/src/pg_executor.rs:78-94]().

```mermaid
graph TD
    subgraph "Connection Cache Manager"
        A["register_own"] --> B["PgConnectionCache.own"]
        C["PgConnectionCache.idle"] --> D["Probe & Reset Session"]
        D --> E["Client Execution"]
    end
    subgraph "PostgreSQL Target"
        E --> F["pg_pool_scope"]
    end
```
*Sources: `backend/windmill-worker/src/pg_executor.rs:58-155`*

---

## 3. DuckDB FFI Runner and Worker Integration

DuckDB execution is isolated via a dedicated runner binary (`windmill_duckdb_runner`) communicating with the `windmill_duckdb_ffi_internal` crate [backend/windmill-duckdb-ffi-internal/src/lib.rs:1-4](). This separation prevents libc++ collisions between the bundled DuckDB engine and `deno_core` within the main worker process [backend/windmill-duckdb-ffi-internal/src/lib.rs:1-4]().

### Core FFI Interface
- `run`: Executes script blocks sequentially on an in-memory DuckDB connection, applying resource limits, argument bindings, and result collectors [backend/windmill-duckdb-ffi-internal/src/lib.rs:34-55]().
- `prepare`: Analyzes query block schemas using `DESCRIBE` or query planning without full execution [backend/windmill-duckdb-ffi-internal/src/lib.rs:58-67]().
- `MaterializeExec`: Manages asset materialization (`// materialize`) and schema drift handling (`on_schema_change`) [backend/windmill-worker/src/duckdb_executor.rs:37-67]().

```mermaid
graph TD
    A["duckdb_executor.rs"] -->|"Spawns FFI Runner"| B["windmill_duckdb_runner"]
    B --> C["windmill_duckdb_ffi_internal::run"]
    C --> D["Config Resource Limits"]
    C --> E["Execute DuckDB Blocks"]
    E --> F["Return Serialized JSON Rows"]
```
*Sources: `backend/windmill-worker/src/duckdb_executor.rs:37-140`*, `backend/windmill-duckdb-ffi-internal/src/lib.rs:34-67`*

---

## 4. Cloud Data Warehouse & Enterprise DB Executors

Windmill supports multiple remote database backends through dedicated executor modules. Each handles authentication, signature parsing, parameter injection, and pagination natively.

### Enterprise Database Executors

| Executor Module | Driver / Client | Auth Mechanisms | Parameter Style | Key Source File |
| :--- | :--- | :--- | :--- | :--- |
| **MySQL** | `mysql_async` | Password, SSL options | `:named` or positional | `backend/windmill-worker/src/mysql_executor.rs` [backend/windmill-worker/src/mysql_executor.rs:1-45]() |
| **SQL Server** | `tiberius` | SQL Auth, AAD Token, Kerberos/SSPI, Azure Workload Identity | `@P1`, named params | `backend/windmill-worker/src/mssql_executor.rs` [backend/windmill-worker/src/mssql_executor.rs:40-62]() |
| **Snowflake** | `reqwest` (REST API v2) | Keypair JWT (`KEYPAIR_JWT`), OAuth | `:binding` / positional | `backend/windmill-worker/src/snowflake_executor.rs` [backend/windmill-worker/src/snowflake_executor.rs:32-50]() |
| **BigQuery** | `reqwest` (Google Cloud REST API) | GCP Service Account / Application Default Credentials | `@name` | `backend/windmill-worker/src/bigquery_executor.rs` [backend/windmill-worker/src/bigquery_executor.rs:31-79]() |
| **Oracle** | `oracle` / custom | Database credentials | `:named` | `backend/windmill-worker/src/oracledb_executor.rs` |

### Snowflake Asynchronous Polling
The Snowflake executor initiates queries against the REST API v2 endpoints and polls handle statuses when queries exceed synchronous execution thresholds [backend/windmill-worker/src/snowflake_executor.rs:91-110]().

```mermaid
graph TD
    A["do_snowflake_inner"] -->|"POST /api/v2/statements"| B["Snowflake API"]
    B --> C{"Status ACCEPTED?"}
    C -- Yes --> D["poll_snowflake_async_query"]
    D -->|"GET /api/v2/statements/{handle}"| B
    C -- No --> E["Parse ResultSetMetaData & Rows"]
```
*Sources: `backend/windmill-worker/src/snowflake_executor.rs:91-160`*

---

## 5. S3 Stream Mode and Result Collection Strategies

All SQL executors support streaming large result sets directly to object storage via S3 mode annotations (`-- s3 prefix=...`) [backend/parsers/windmill-parser-sql/src/lib.rs:160-194]().

### Collection Strategies (`SqlResultCollectionStrategy`)
- `AllStatementsAllRows`: Default legacy collection returning arrays of row objects for every executed statement [backend/windmill-worker/src/pg_executor.rs]() (referenced in annotations).
- `LastStatementAllRows`: Returns results solely from the final statement block.
- **S3 Streaming Mode**: Pipes asynchronous row streams directly into object storage via `s3_stream_and_upload_with_logs`, returning a metadata reference object instead of buffering results in memory [backend/windmill-worker/src/mysql_executor.rs:113-124]().

```mermaid
graph TD
    A["SQL Query Execution"] --> B{"S3 Mode Enabled?"}
    B -- Yes --> C["Stream Rows Async"]
    C --> D["s3_stream_and_upload_with_logs"]
    D --> E["Return S3Object Reference"]
    B -- No --> F["Collect Rows into Vec<Value>"]
    F --> G["Serialize to RawValue"]
```
*Sources: `backend/windmill-worker/src/mysql_executor.rs:76-124`*, `backend/parsers/windmill-parser-sql/src/lib.rs:160-194`*

---
Sources: 
- `backend/windmill-worker/src/pg_executor.rs`
- `backend/windmill-worker/src/duckdb_executor.rs`
- `backend/windmill-duckdb-ffi-internal/src/lib.rs`
- `backend/windmill-worker/src/mysql_executor.rs`
- `backend/windmill-worker/src/mssql_executor.rs`
- `backend/windmill-worker/src/snowflake_executor.rs`
- `backend/windmill-worker/src/bigquery_executor.rs`
- `backend/parsers/windmill-parser-sql/src/lib.rs`

---

# Page: Sandboxing with nsjail

# Sandboxing with nsjail

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/.sqlx/query-47f34b18306f043bdbd7dc74c3c83ac80b669a910eada527c2a75f5cbf7d830d.json](backend/.sqlx/query-47f34b18306f043bdbd7dc74c3c83ac80b669a910eada527c2a75f5cbf7d830d.json)
- [backend/THREAT_MODEL.md](backend/THREAT_MODEL.md)
- [backend/windmill-common/src/workspace_dependencies.rs](backend/windmill-common/src/workspace_dependencies.rs)
- [backend/windmill-worker/nsjail/download.py.config.proto](backend/windmill-worker/nsjail/download.py.config.proto)
- [backend/windmill-worker/nsjail/download.ruby.config.proto](backend/windmill-worker/nsjail/download.ruby.config.proto)
- [backend/windmill-worker/nsjail/download.rust.config.proto](backend/windmill-worker/nsjail/download.rust.config.proto)
- [backend/windmill-worker/nsjail/run.ansible.config.proto](backend/windmill-worker/nsjail/run.ansible.config.proto)
- [backend/windmill-worker/nsjail/run.bash.config.proto](backend/windmill-worker/nsjail/run.bash.config.proto)
- [backend/windmill-worker/nsjail/run.bun.config.proto](backend/windmill-worker/nsjail/run.bun.config.proto)
- [backend/windmill-worker/nsjail/run.csharp.config.proto](backend/windmill-worker/nsjail/run.csharp.config.proto)
- [backend/windmill-worker/nsjail/run.docker.config.proto](backend/windmill-worker/nsjail/run.docker.config.proto)
- [backend/windmill-worker/nsjail/run.go.config.proto](backend/windmill-worker/nsjail/run.go.config.proto)
- [backend/windmill-worker/nsjail/run.java.config.proto](backend/windmill-worker/nsjail/run.java.config.proto)
- [backend/windmill-worker/nsjail/run.nu.config.proto](backend/windmill-worker/nsjail/run.nu.config.proto)
- [backend/windmill-worker/nsjail/run.php.config.proto](backend/windmill-worker/nsjail/run.php.config.proto)
- [backend/windmill-worker/nsjail/run.powershell.config.proto](backend/windmill-worker/nsjail/run.powershell.config.proto)
- [backend/windmill-worker/nsjail/run.python3.config.proto](backend/windmill-worker/nsjail/run.python3.config.proto)
- [backend/windmill-worker/nsjail/run.r.config.proto](backend/windmill-worker/nsjail/run.r.config.proto)
- [backend/windmill-worker/nsjail/run.ruby.config.proto](backend/windmill-worker/nsjail/run.ruby.config.proto)
- [backend/windmill-worker/nsjail/run.rust.config.proto](backend/windmill-worker/nsjail/run.rust.config.proto)
- [backend/windmill-worker/src/docker_v2.rs](backend/windmill-worker/src/docker_v2.rs)
- [backend/windmill-worker/src/prepare_deps.rs](backend/windmill-worker/src/prepare_deps.rs)
- [backend/windmill-worker/src/python_versions.rs](backend/windmill-worker/src/python_versions.rs)
- [backend/windmill-worker/src/r_executor.rs](backend/windmill-worker/src/r_executor.rs)
- [debugger/Dockerfile](debugger/Dockerfile)
- [debugger/README.md](debugger/README.md)
- [debugger/dap_debug_service.ts](debugger/dap_debug_service.ts)
- [debugger/dap_websocket_server.py](debugger/dap_websocket_server.py)
- [debugger/dap_websocket_server_bun.ts](debugger/dap_websocket_server_bun.ts)
- [debugger/nsjail.debug.config.proto](debugger/nsjail.debug.config.proto)
- [debugger/test_dap_server.py](debugger/test_dap_server.py)
- [debugger/test_debug_service.ts](debugger/test_debug_service.ts)
- [docker/DockerfileExtra](docker/DockerfileExtra)
- [docker/entrypoint-extra.sh](docker/entrypoint-extra.sh)
- [docker/test_windmill_extra.ts](docker/test_windmill_extra.ts)
- [docs/docker-v2-runtime.md](docs/docker-v2-runtime.md)
- [frontend/src/lib/components/DependenciesDeploymentWarning.svelte](frontend/src/lib/components/DependenciesDeploymentWarning.svelte)
- [frontend/src/lib/components/WorkspaceDependenciesEditor.svelte](frontend/src/lib/components/WorkspaceDependenciesEditor.svelte)
- [frontend/src/lib/components/debug/dapClient.ts](frontend/src/lib/components/debug/dapClient.ts)
- [frontend/src/lib/components/workspaceSettings/WorkspaceDependenciesSettings.svelte](frontend/src/lib/components/workspaceSettings/WorkspaceDependenciesSettings.svelte)
- [lsp/pyls_launcher.py](lsp/pyls_launcher.py)
- [multiplayer/package-lock.json](multiplayer/package-lock.json)

</details>



## Purpose and Scope
This document explains the technical implementation of sandboxing within Windmill workers using `nsjail`. It covers the structure of language-specific `nsjail` configuration protos, the isolation guarantees and threat model, worker volumes, bind mounts, resource limits, and integration with debugging subsystems.

Sources: `backend/THREAT_MODEL.md:1-51](), [backend/windmill-worker/nsjail/run.python3.config.proto:1-180]()

---

## Threat Model and Isolation Guarantees

Windmill workers execute arbitrary user-supplied code (Python, TypeScript via Bun/Deno, Go, Bash, SQL, PowerShell, Rust, Ansible) while concurrently serving as a secure credential vault storing database passwords, cloud credentials, and OAuth tokens. Because Windmill executes arbitrary code, isolating the worker host from malicious or buggy payloads is critical.

In default configurations, `nsjail` sandboxing (`ENABLE_NSJAIL`) and network isolation (`clone_newnet`) are opt-in. Without `nsjail`, isolation relies on process-level separation (`unshare`). When `nsjail` is enabled via configuration protos, it enforces kernel-level isolation through namespaces, resource limits (`rlimit`), dropped capabilities, and strict read-only/read-write mount bindings.

```mermaid
graph TD
    subgraph "Execution Pipeline"
        A["JobPayload"] --> B["worker/src/common.rs"]
        B --> C["nsjail Binary"]
    end
    subgraph "Isolation Boundaries"
        C --> D["CloneNewUser[clone_newuser]"]
        C --> E["CloneNewNet[clone_newnet]"]
        C --> F["ResourceLimits[rlimit_as/rlimit_nofile]"]
        C --> G["MountNamespaces[mount]"]
    end
    subgraph "Host Assets"
        H["Workspace Encryption Keys"]
        I["Secret Variables"]
        J["Resource Credentials"]
    end
    C -.->|"Restricted Access"| H
    C -.->|"Restricted Access"| I
    C -.->|"Restricted Access"| J

    style A fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
```

Sources: `backend/THREAT_MODEL.md:1-86](), [backend/windmill-worker/nsjail/run.python3.config.proto:1-180]()

---

## Nsjail Configuration Protos per Language

Windmill uses declarative Google Protocol Buffer text format configuration files (`.config.proto`) for `nsjail`. Each language executor instantiates a specific configuration template, interpolating job directories, timeouts, environment variables, and argument payloads.

### Common Configuration Structure
Configurations operate in `ONCE` mode, executing a single isolated command before tearing down the namespace container. Key configuration properties include:
- `mode: ONCE`: Terminates the sandbox when the child process exits.
- `hostname`: Identifies the sandbox type (e.g., `"python"`, `"bun"`, `"ansible"`).
- `mount_proc: true`: Mounts a fresh, restricted `/proc` instance inside the jail.
- `skip_setsid: true`: Bypasses session ID creation when required by process orchestration.
- `keep_caps: false` (or `true` for download/install steps requiring elevated capability management).

```mermaid
graph TD
    subgraph "Language Executors"
        A["PythonExecutor[python_executor.rs]"] --> B["run.python3.config.proto"]
        C["BunExecutor[bun_executor.rs]"] --> D["run.bun.config.proto"]
        E["AnsibleExecutor[ansible_executor.rs]"] --> F["run.ansible.config.proto"]
    end
    subgraph "Nsjail Runtime Engine"
        B --> G["NsjailProcess"]
        D --> G
        F --> G
    end
    G --> H["Namespaced Execution Sandbox"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
```

Sources: `backend/windmill-worker/nsjail/run.python3.config.proto:1-181](), [backend/windmill-worker/nsjail/run.bun.config.proto:1-203](), [backend/windmill-worker/nsjail/run.ansible.config.proto:1-180]()

---

## Worker Volumes, Binds, and Resource Limits

To provide necessary runtimes while blocking unauthorized host access, `nsjail` configurations establish explicit bind mounts and virtual filesystems.

### Filesystem Binds and `/etc` Protection
System directories such as `/bin`, `/lib`, `/lib64`, and `/usr` are bind-mounted read-only (`is_bind: true`). Container runtimes bind-mount `/etc/resolv.conf`, `/etc/hosts`, and `/etc/hostname` as discrete submounts over `/etc` because `nsjail`'s read-only remount of `/etc` is non-recursive:

```protobuf
mount {
    src: "/etc/resolv.conf"
    dst: "/etc/resolv.conf"
    is_bind: true
    mandatory: false
}
```
*(Source: `backend/windmill-worker/nsjail/run.python3.config.proto:110-116`)*

### Resource Limits (`rlimit`)
To prevent denial-of-service via resource exhaustion (e.g., during bytecode compilation or package downloads via `uv`), explicit limits are enforced:
- `rlimit_as`: Limits virtual address space (e.g., `8192` MB in `download.py.config.proto`).
- `rlimit_cpu`: CPU time limit in seconds (e.g., `1000`).
- `rlimit_fsize`: Maximum file size created by the process (e.g., `1000` or `1024` MB).
- `rlimit_nofile`: Maximum number of open file descriptors (typically set to `10000` to prevent `Too many open files` errors during concurrent package compilation).

Sources: `backend/windmill-worker/nsjail/download.py.config.proto:1-142](), [backend/windmill-worker/nsjail/run.python3.config.proto:1-180]()

---

## Debugger and Interactive Sandboxing

For live debugging sessions, Windmill includes a unified DAP (Debug Adapter Protocol) service (`dap_debug_service.ts`) that coordinates sandboxed debuggers (`debugpy` for Python and WebKit Inspector for Bun/TypeScript). 

When debugging is active, `nsjail` wraps the debug process using specialized configurations like `debugger/nsjail.debug.config.proto`, ensuring that interactive code evaluation remains securely confined within the worker environment while exposing authorized WebSocket endpoints.

```mermaid
graph TD
    subgraph "Client Interface"
        A["Monaco Editor"] -->|WebSocket| B["dap_debug_service.ts"]
    end
    subgraph "Debug Service Dispatcher"
        B -->|/python| C["dap_websocket_server.py[debugpy]"]
        B -->|/typescript| D["dap_websocket_server_bun.ts[WebKitInspector]"]
    end
    subgraph "Sandbox Layer"
        C --> E["nsjail.debug.config.proto"]
        D --> E
    end
    E --> F["Isolated Debug Target"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
```

Sources: `debugger/dap_debug_service.ts:1-125](), [debugger/dap_websocket_server_bun.ts:1-31](), [docker/DockerfileExtra:89-105]()

---

# Page: Script Parsers and Metadata Inference

# Script Parsers and Metadata Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/parsers/windmill-parser-bash/src/lib.rs](backend/parsers/windmill-parser-bash/src/lib.rs)
- [backend/parsers/windmill-parser-go/src/lib.rs](backend/parsers/windmill-parser-go/src/lib.rs)
- [backend/parsers/windmill-parser-graphql/src/lib.rs](backend/parsers/windmill-parser-graphql/src/lib.rs)
- [backend/parsers/windmill-parser-php/src/lib.rs](backend/parsers/windmill-parser-php/src/lib.rs)
- [backend/parsers/windmill-parser-py-asset/Cargo.toml](backend/parsers/windmill-parser-py-asset/Cargo.toml)
- [backend/parsers/windmill-parser-py-asset/src/lib.rs](backend/parsers/windmill-parser-py-asset/src/lib.rs)
- [backend/parsers/windmill-parser-py-imports/Cargo.toml](backend/parsers/windmill-parser-py-imports/Cargo.toml)
- [backend/parsers/windmill-parser-py-imports/src/lib.rs](backend/parsers/windmill-parser-py-imports/src/lib.rs)
- [backend/parsers/windmill-parser-py-imports/tests/tests.rs](backend/parsers/windmill-parser-py-imports/tests/tests.rs)
- [backend/parsers/windmill-parser-py/Cargo.toml](backend/parsers/windmill-parser-py/Cargo.toml)
- [backend/parsers/windmill-parser-py/src/lib.rs](backend/parsers/windmill-parser-py/src/lib.rs)
- [backend/parsers/windmill-parser-py/src/pydantic_parser.rs](backend/parsers/windmill-parser-py/src/pydantic_parser.rs)
- [backend/parsers/windmill-parser-sql-asset/src/asset_parser.rs](backend/parsers/windmill-parser-sql-asset/src/asset_parser.rs)
- [backend/parsers/windmill-parser-sql-asset/src/asset_parser_utils.rs](backend/parsers/windmill-parser-sql-asset/src/asset_parser_utils.rs)
- [backend/parsers/windmill-parser-ts-asset/src/lib.rs](backend/parsers/windmill-parser-ts-asset/src/lib.rs)
- [backend/parsers/windmill-parser-ts/src/lib.rs](backend/parsers/windmill-parser-ts/src/lib.rs)
- [backend/parsers/windmill-parser-ts/tests/tests.rs](backend/parsers/windmill-parser-ts/tests/tests.rs)
- [backend/parsers/windmill-parser-wac/Cargo.toml](backend/parsers/windmill-parser-wac/Cargo.toml)
- [backend/parsers/windmill-parser-wac/src/python.rs](backend/parsers/windmill-parser-wac/src/python.rs)
- [backend/parsers/windmill-parser-wac/tests/python_tests.rs](backend/parsers/windmill-parser-wac/tests/python_tests.rs)
- [backend/parsers/windmill-parser-wasm/Cargo.lock](backend/parsers/windmill-parser-wasm/Cargo.lock)
- [backend/parsers/windmill-parser-wasm/Cargo.toml](backend/parsers/windmill-parser-wasm/Cargo.toml)
- [backend/parsers/windmill-parser-wasm/tests/wasm.rs](backend/parsers/windmill-parser-wasm/tests/wasm.rs)
- [backend/parsers/windmill-parser/src/lib.rs](backend/parsers/windmill-parser/src/lib.rs)
- [backend/windmill-worker/loader.bun.js](backend/windmill-worker/loader.bun.js)
- [backend/windmill-worker/loader.bun.windows.js](backend/windmill-worker/loader.bun.windows.js)
- [backend/windmill-worker/src/pwsh_executor.rs](backend/windmill-worker/src/pwsh_executor.rs)
- [cli/src/utils/dependency_tree.ts](cli/src/utils/dependency_tree.ts)
- [cli/test/dependency_tree_unit.test.ts](cli/test/dependency_tree_unit.test.ts)
- [cli/test/sync_push_auto_metadata_repro.test.ts](cli/test/sync_push_auto_metadata_repro.test.ts)
- [docs/pipeline-local-dev.md](docs/pipeline-local-dev.md)
- [frontend/src/lib/ata/apis.test.ts](frontend/src/lib/ata/apis.test.ts)
- [frontend/src/lib/ata/apis.ts](frontend/src/lib/ata/apis.ts)
- [frontend/src/lib/ata/edgeCases.ts](frontend/src/lib/ata/edgeCases.ts)
- [frontend/src/lib/ata/index.ts](frontend/src/lib/ata/index.ts)
- [frontend/src/lib/relative_imports.ts](frontend/src/lib/relative_imports.ts)

</details>



## Purpose and Scope

This page documents Windmill's script parsing and metadata inference subsystem. It covers the modular Rust parser crates (`windmill-parser-*`), language-specific AST inspection using Ruff (Python) and SWC (TypeScript), import and dependency extraction pipelines, and the WebAssembly (`windmill-parser-wasm`) bundle consumed by the frontend editor for real-time signature and type inference.

---

## 1. Parser Crate Ecosystem and Workspace Layout

Windmill decouples language parsing from both the backend execution workers and the API server by organizing parsers into dedicated Rust crates under `backend/parsers/`. Each crate targets a specific language or asset type, providing pure-Rust AST analysis without heavy runtime dependencies.

| Crate Name | Target Language / Asset | Primary Parser Library / Strategy |
| :--- | :--- | :--- |
| `windmill-parser` | Core Types | Shared AST types (`Arg`, `Typ`, `MainArgSignature`) |
| `windmill-parser-py` | Python | `ruff_python_parser`, `ruff_python_ast` |
| `windmill-parser-py-imports` | Python Imports | Ruff parser + custom `NImport` classifier |
| `windmill-parser-ts` | TypeScript / JS | `swc_ecma_parser`, SWC Visitors |
| `windmill-parser-bash` | Bash & PowerShell | Custom regex and block scanners |
| `windmill-parser-sql` | SQL | Custom statement / argument binders |
| `windmill-parser-wasm` | Frontend Bundle | `wasm-bindgen` glue wrapping enabled crates |

Sources: `backend/parsers/windmill-parser-wasm/Cargo.toml`

### Diagram: Parser Ecosystem Flow (Natural Language Space to Code Entity Space)

```mermaid
graph TD
    UserScript[""Raw Source Code (Natural/Code Space)""] --> ParserWasm[""WASM Parser Bundle (windmill_parser_wasm)""]
    ParserWasm --> PyParser[""Python Parser (windmill_parser_py: parse_module)""]
    ParserWasm --> TsParser[""TypeScript Parser (windmill_parser_ts: parse_expr_for_imports)""]
    ParserWasm --> BashParser[""Bash/PowerShell Parser (windmill_parser_bash: parse_powershell_sig)""]
    
    PyParser --> SigOutput[""MainArgSignature & Imports""]
    TsParser --> SigOutput
    BashParser --> SigOutput
```
Sources: `backend/parsers/windmill-parser-wasm/Cargo.toml`, `backend/parsers/windmill-parser-py/src/lib.rs`, `backend/parsers/windmill-parser-ts/src/lib.rs`, `backend/parsers/windmill-parser-bash/src/lib.rs`

---

## 2. The WASM Parser Bundle (`windmill-parser-wasm`)

The `windmill-parser-wasm` crate compiles the Rust parser ecosystem into a WebAssembly module (`cdylib`) consumed directly by the SvelteKit frontend. Because it utilizes nightly-only features like `-Z build-std` and `cargo-features = ["panic-immediate-abort"]`, it is intentionally excluded from the parent backend workspace and maintains an independent workspace root.

```toml
[lib]
crate-type = ["cdylib"]
name = "windmill_parser_wasm"
path = "./src/lib.rs"

[features]
default = []
py-parser = [ "dep:windmill-parser-py" ]
ts-parser = [ "dep:windmill-parser-ts" ]
bash-parser = [ "dep:windmill-parser-bash" ]
sql-parser = [ "dep:windmill-parser-sql" ]
```
Sources: `backend/parsers/windmill-parser-wasm/Cargo.toml`

The bundle uses conditional compilation features to let downstream consumers compile only the language parsers they require, reducing the final `.wasm` binary size for browser delivery.

Sources: `backend/parsers/windmill-parser-wasm/Cargo.toml`

---

## 3. Language-Specific Parsers and Signature Inference

### Python Parser (`windmill-parser-py`)
The Python parser leverages `ruff_python_parser` to build an Abstract Syntax Tree (AST) of user scripts. It performs a fast string prepass (`should_parse_for_models` and `filter_relevant_statements`) to avoid full AST overhead unless Pydantic models, dataclasses, or enums are detected.

```mermaid
graph TD
    RawCode[""Python Source Code (code)""] --> Prepass[""Filter Statements (filter_relevant_statements)""]
    Prepass --> CheckModels[""Check Models & Enums (should_parse_for_models)""]
    CheckModels --> RuffParse[""Parse AST (ruff_python_parser::parse_module)""]
    RuffParse --> ExtractMeta[""Extract Metadata (extract_code_metadata)""]
    ExtractMeta --> FinalSig[""MainArgSignature & Arg List""]
```
Sources: `backend/parsers/windmill-parser-py/src/lib.rs`

Key functions inspect function signatures, type annotations (including `list[T]` unions), and docstrings (e.g. `Args:` blocks) to construct the script's schema without executing code.

Sources: `backend/parsers/windmill-parser-py/src/lib.rs`

### TypeScript/JavaScript Parser (`windmill-parser-ts`)
The TypeScript parser utilizes the SWC compiler infrastructure (`swc_ecma_parser` and `swc_ecma_visit`) to analyze module exports, function declarations (`export function main`), and default parameter values.

```rust
pub fn parse_expr_for_imports(code: &str, skip_type_only: bool) -> anyhow::Result<Vec<String>>
```
Sources: `backend/parsers/windmill-parser-ts/src/lib.rs`

It extracts literal defaults, object structures, and array types, mapping them into Windmill's internal `Typ` and `Arg` representations.

Sources: `backend/parsers/windmill-parser-ts/tests/tests.rs`

### Bash and PowerShell Parsers (`windmill-parser-bash`)
Bash scripts are scanned using regular expressions (`RE_BASH`) to identify environment variable parameter bindings (e.g., `FOO="${1:-default}"`). PowerShell scripts extract parameter blocks via `parse_powershell_file` and automatically filter out common parameters introduced by `[CmdletBinding()]`.

```rust
pub fn parse_powershell_sig(code: &str) -> anyhow::Result<MainArgSignature>
```
Sources: `backend/parsers/windmill-parser-bash/src/lib.rs`

---

## 4. Import and Asset Parsers

Dependency extraction is critical for packaging scripts and resolving relative module paths across a workspace.

### Python Imports (`windmill-parser-py-imports`)
The Python import parser parses import statements and categorizes them using the `NImport` enum:

```rust
pub enum NImport {
    Repin { pin: ImportPin, key: String },
    Pin { pins: Vec<ImportPin>, key: String },
    Auto { pkg: String, key: Option<String> },
    Relative(String),
}
```
Sources: `backend/parsers/windmill-parser-py-imports/src/lib.rs`

It handles inline `# pin:` and `# repin:` directives, maps shorthand module names via `FULL_IMPORTS_MAP` and `SHORT_IMPORTS_MAP`, and resolves relative module paths against workspace folder structures.

Sources: `backend/parsers/windmill-parser-py-imports/src/lib.rs`

### TypeScript Imports (`windmill-parser-ts`)
The TypeScript import scanner implements the `Visit` trait via `ImportsFinder` to locate `import`, `export ... from`, and dynamic `import()` statements while optionally skipping type-only imports (`import type`).

```rust
struct ImportsFinder {
    imports: HashSet<String>,
    skip_type_only: bool,
}
```
Sources: `backend/parsers/windmill-parser-ts/src/lib.rs`

Sources: `backend/parsers/windmill-parser-ts/src/lib.rs`

---

## 5. Frontend Integration and Type Acquisition (ATA)

The frontend editor integrates these parsing capabilities to provide intelligent autocompletion and type checking inside the Monaco editor. Type Acquisition (`ATA`) resolves third-party npm dependencies and local workspace files.

```mermaid
graph TD
    EditorInput[""Monaco Editor Code Input""] --> AtaBootstrap[""Setup Type Acquisition (setupTypeAcquisition)""]
    AtaBootstrap --> DepsParser[""Parse Dependencies (config.depsParser)""]
    DepsParser --> CheckSource[""Preferred Source Check (fromPreferredSource)""]
    CheckSource --> CdnFetch[""Fetch jsdelivr CDN (.d.ts)""]
    CheckSource --> ProxyFetch[""Fetch Workspace npm Proxy (/api/w/.../npm_proxy)""]
    CdnFetch --> VirtualFS[""Populate Virtual File System""]
    ProxyFetch --> VirtualFS
```
Sources: `frontend/src/lib/ata/index.ts`, `frontend/src/lib/ata/apis.ts`

The ATA module inspects whether an instance-specific local npm registry is configured via `isRegistryConfigured()`. If configured, requests route through the backend proxy (`/api/w/{workspace}/npm_proxy`); otherwise, they fall back to public CDN sources (`jsdelivr.net`) to gather TypeScript declaration (`.d.ts`) files.

Sources: `frontend/src/lib/ata/apis.ts`

---

# Page: API Server

# API Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [backend/Cargo.lock](backend/Cargo.lock)
- [backend/Cargo.toml](backend/Cargo.toml)
- [backend/windmill-api/openapi-deref.json](backend/windmill-api/openapi-deref.json)
- [backend/windmill-api/openapi-deref.yaml](backend/windmill-api/openapi-deref.yaml)
- [backend/windmill-api/openapi.yaml](backend/windmill-api/openapi.yaml)
- [backend/windmill-api/src/args.rs](backend/windmill-api/src/args.rs)
- [backend/windmill-api/src/capture.rs](backend/windmill-api/src/capture.rs)
- [benchmarks/lib.ts](benchmarks/lib.ts)
- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [lsp/Pipfile](lsp/Pipfile)
- [openflow.openapi.yaml](openflow.openapi.yaml)
- [python-client/wmill/pyproject.toml](python-client/wmill/pyproject.toml)
- [typescript-client/package.json](typescript-client/package.json)
- [version.txt](version.txt)

</details>



The API Server (`windmill-api`) provides the REST HTTP interface and OpenAPI specification powering Windmill's core services, web frontend, CLI, and client SDKs. It handles request routing, payload validation, token authentication, and integration with the job queue and PostgreSQL database.

Sources: [backend/windmill-api/openapi.yaml:1-30](), [backend/Cargo.toml:12-46]()

## OpenAPI Specification and Dereferenced Artifacts

The API contract is defined by an OpenAPI 3.0 specification (`openapi.yaml`), which serves as the single source of truth for all REST endpoints, request bodies, and response schemas. The build system also maintains dereferenced artifacts (`openapi-deref.yaml` and `openapi-deref.json`) where internal component references are fully expanded. 

The frontend relies directly on this specification during its build phase to generate a fully type-safe TypeScript client via OpenAPI generators:

```json
"generate-backend-client": "openapi-ts --input ../backend/windmill-api/openapi.yaml --output ./src/lib/gen --useOptions --enums javascript --format false"
```

Sources: [backend/windmill-api/openapi.yaml:1-50](), [frontend/package.json:17-18]()

```mermaid
graph TB
    subgraph CodeEntitySpace ["OpenAPI Artifact Flow"]
        Spec["backend/windmill-api/openapi.yaml"] --> Deref["openapi-deref.yaml"]
        Spec --> GenClient["openapi-ts (frontend/package.json)"]
        GenClient --> TSClient["frontend/src/lib/gen/"]
    end
```
Sources: [backend/windmill-api/openapi.yaml:1-50](), [frontend/package.json:17-18]()

## API Crate Organization by Domain

To maintain modularity and separation of concerns across different operational domains, the backend workspace splits `windmill-api` into targeted sub-crates. Each sub-crate implements Axum routing and handler logic for a specific domain (such as scripts, flows, users, authentication, or scheduling) and is aggregated by the primary API server.

```mermaid
graph TB
    subgraph CodeEntitySpace ["Domain Crate Architecture"]
        MainAPI["windmill-api"] --> ScriptCrate["windmill-api-scripts"]
        MainAPI --> FlowCrate["windmill-api-flows"]
        MainAPI --> UserCrate["windmill-api-users"]
        MainAPI --> AuthCrate["windmill-api-auth"]
        MainAPI --> WorkspaceCrate["windmill-api-workspaces"]
        MainAPI --> JobCrate["windmill-api-jobs"]
    end
```
Sources: [backend/Cargo.toml:12-46]()

These domain crates expose specific service routers that get mounted onto the main Axum application router during server initialization.

Sources: [backend/Cargo.toml:12-46]()

## Authentication Methods and Scopes

The API supports multiple authentication strategies defined at the specification level, primarily `bearerAuth` and `cookieAuth`, alongside specialized flows for OAuth, SAML, and workspace-scoped tokens. 

```yaml
security:
  - bearerAuth: []
  - cookieAuth: []
```

Sources: [backend/windmill-api/openapi.yaml:25-27]()

Incoming requests are intercepted by auth extractors that validate tokens against cached sessions or database records, enforcing scope restrictions, workspace membership, and fine-grained resource confinement.

For full details on token scopes, confinement rules, user and group management, and SSO/OAuth configuration, see [Authentication, Users and Tokens](#3.3.1).

Sources: [backend/windmill-api/openapi.yaml:25-27]()

## REST Endpoints and Domain Routing

The API organizes endpoints into global services, workspace-scoped services (`/api/w/:workspace_id`), and unauthed public routes (such as webhooks and public applications). 

```mermaid
graph TB
    subgraph CodeEntitySpace ["Request Routing Structure"]
        Router["Axum Router"] -->|"/w/:workspace/scripts"| ScriptsService["scripts::workspaced_service()"]
        Router -->|"/w/:workspace/flows"| FlowsService["flows::workspaced_service()"]
        Router -->|"/w/:workspace/users"| UsersService["users::workspaced_service()"]
        Router -->|"/auth"| AuthService["auth::service()"]
    end
```
Sources: [backend/windmill-api/openapi.yaml:30-100]()

Endpoints cover job execution triggers, script and flow versioning CRUD operations, variable/resource resolution, and system health checks (`/health/status`, `/health/detailed`).

Sources: [backend/windmill-api/openapi.yaml:30-100]()

## Child Pages

This page serves as a high-level parent guide. For deep technical specifications on specific sub-systems, refer to the following child pages:

- [Authentication, Users and Tokens](#3.3.1) — Detail the auth crate, token scopes and confinement, user/group management, OAuth providers and SSO settings.
- [MCP Server and Tooling](#3.3.2) — Document windmill-mcp (server, client, tools, schema transforms), auto-generated MCP endpoint tools, and frontend MCP integration.

---

# Page: Authentication, Users and Tokens

# Authentication, Users and Tokens

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/.sqlx/query-8aef4f9d27ec6df07cd671bcf90bf378e9fac4986cd29f69c1f2b8a83ba515c3.json](backend/.sqlx/query-8aef4f9d27ec6df07cd671bcf90bf378e9fac4986cd29f69c1f2b8a83ba515c3.json)
- [backend/.sqlx/query-8c56f79cb3f940b29a35f31a48f23ea068d451cf4bfd0c3c9b2f957df82173d1.json](backend/.sqlx/query-8c56f79cb3f940b29a35f31a48f23ea068d451cf4bfd0c3c9b2f957df82173d1.json)
- [backend/.sqlx/query-a6a9a8013ac8ea8ecba8a39c3c0bfb0b5ccdd31740cd63f2d174b3cd1e18019d.json](backend/.sqlx/query-a6a9a8013ac8ea8ecba8a39c3c0bfb0b5ccdd31740cd63f2d174b3cd1e18019d.json)
- [backend/migrations/20261016120000_ms_teams_oauth_key.down.sql](backend/migrations/20261016120000_ms_teams_oauth_key.down.sql)
- [backend/migrations/20261016120000_ms_teams_oauth_key.up.sql](backend/migrations/20261016120000_ms_teams_oauth_key.up.sql)
- [backend/oauth_connect.json](backend/oauth_connect.json)
- [backend/tests/fixtures/jobs_read_auth.sql](backend/tests/fixtures/jobs_read_auth.sql)
- [backend/tests/jobs_read_auth.rs](backend/tests/jobs_read_auth.rs)
- [backend/tests/wm_token_confinement.rs](backend/tests/wm_token_confinement.rs)
- [backend/windmill-api-auth/src/auth.rs](backend/windmill-api-auth/src/auth.rs)
- [backend/windmill-api-auth/src/lib.rs](backend/windmill-api-auth/src/lib.rs)
- [backend/windmill-api-auth/src/scopes.rs](backend/windmill-api-auth/src/scopes.rs)
- [backend/windmill-api-integration-tests/tests/mcp_token_query_param.rs](backend/windmill-api-integration-tests/tests/mcp_token_query_param.rs)
- [backend/windmill-api-users/src/users.rs](backend/windmill-api-users/src/users.rs)
- [backend/windmill-api/src/agent_runs.rs](backend/windmill-api/src/agent_runs.rs)
- [backend/windmill-api/src/mcp/mod.rs](backend/windmill-api/src/mcp/mod.rs)
- [backend/windmill-api/src/token.rs](backend/windmill-api/src/token.rs)
- [backend/windmill-api/src/users.rs](backend/windmill-api/src/users.rs)
- [backend/windmill-common/src/auth.rs](backend/windmill-common/src/auth.rs)
- [backend/windmill-common/src/oauth2.rs](backend/windmill-common/src/oauth2.rs)
- [backend/windmill-oauth/src/lib.rs](backend/windmill-oauth/src/lib.rs)
- [backend/windmill-store/src/lib.rs](backend/windmill-store/src/lib.rs)
- [backend/windmill-store/src/oauth_refresh_oss.rs](backend/windmill-store/src/oauth_refresh_oss.rs)
- [backend/windmill-store/src/oauth_refresh_secret_backend_tests.rs](backend/windmill-store/src/oauth_refresh_secret_backend_tests.rs)
- [frontend/src/lib/components/AppConnectInner.svelte](frontend/src/lib/components/AppConnectInner.svelte)
- [frontend/src/lib/components/AuthSettings.svelte](frontend/src/lib/components/AuthSettings.svelte)
- [frontend/src/lib/components/AzureOauthSettings.svelte](frontend/src/lib/components/AzureOauthSettings.svelte)
- [frontend/src/lib/components/CustomOauth.svelte](frontend/src/lib/components/CustomOauth.svelte)
- [frontend/src/lib/components/CustomSso.svelte](frontend/src/lib/components/CustomSso.svelte)
- [frontend/src/lib/components/OAuthSetting.svelte](frontend/src/lib/components/OAuthSetting.svelte)
- [frontend/src/lib/components/OauthExtraParams.svelte](frontend/src/lib/components/OauthExtraParams.svelte)
- [frontend/src/lib/components/OauthScopes.svelte](frontend/src/lib/components/OauthScopes.svelte)
- [frontend/src/lib/components/common/radioCard/RadioCard.svelte](frontend/src/lib/components/common/radioCard/RadioCard.svelte)
- [frontend/src/lib/components/details/CopyableCodeBlock.svelte](frontend/src/lib/components/details/CopyableCodeBlock.svelte)
- [frontend/src/lib/components/home/HomeConnectDrawer.svelte](frontend/src/lib/components/home/HomeConnectDrawer.svelte)
- [frontend/src/lib/components/icons/index.ts](frontend/src/lib/components/icons/index.ts)
- [frontend/src/lib/components/instanceSettings/CriticalAlertChannels.svelte](frontend/src/lib/components/instanceSettings/CriticalAlertChannels.svelte)
- [frontend/src/lib/components/settings/CreateToken.svelte](frontend/src/lib/components/settings/CreateToken.svelte)
- [frontend/src/lib/components/settings/ScopeSelector.svelte](frontend/src/lib/components/settings/ScopeSelector.svelte)
- [frontend/src/lib/components/settings/TokensTable.svelte](frontend/src/lib/components/settings/TokensTable.svelte)
- [frontend/src/lib/components/settings/UserInfoSettings.svelte](frontend/src/lib/components/settings/UserInfoSettings.svelte)

</details>



This document details Windmill's authentication layer, user and group management, token lifecycle management, token scopes and security confinements, and OAuth/SSO provider integrations. It covers the core Rust crates (`windmill-api-auth`, `windmill-api-users`, `windmill-oauth`, `windmill-common`) and associated frontend components handling access control and identity.

---

## 1. Authentication Architecture & `ApiAuthed` Resolution

Incoming requests are authenticated via Bearer tokens, HTTP-only cookies (`session`), or OAuth flows. The core security context is represented by `ApiAuthed`, which tracks identity, group memberships, folder permissions, explicit scopes, and execution flags (`backend/windmill-api-auth/src/lib.rs:59-92`).

```mermaid
graph TD
    subcode["Code Entity Space"]
    A["HTTP Request"] --> B["AuthCache::get_opt_job_authed"]
    B --> C["Token Hash Lookup"]
    C --> D["ApiAuthed Struct"]
    D --> E["check_route_access"]
    
    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 1: Request Authentication & `ApiAuthed` Resolution Pipeline.*

The `AuthCache` structure maintains a fast in-memory cache (`AUTH_CACHE`) for token validation and lookup, reducing database load during high-throughput workflow execution (`backend/windmill-api-auth/src/auth.rs:39-44`).

Sources: `backend/windmill-api-auth/src/lib.rs:59-92`, `backend/windmill-api-auth/src/auth.rs:39-106`

---

## 2. Token Scopes, Confinement & Security Sentinels

Windmill tokens support granular access scopes defined via `ScopeDefinition` (`backend/windmill-api-auth/src/scopes.rs:11`). Route access control is enforced centrally through `check_route_access`, which maps HTTP methods and route suffixes to domain actions (`backend/windmill-api-auth/src/scopes.rs:13-17`).

### Special Security Sentinels
- **App Embed Tokens (`embed_app:`)**: Confined with broad read scopes (`jobs:read`, `users:read`, `folders:read`) but restricted via `app_embed_route_denied` to prevent unauthorized workspace data enumeration (`backend/windmill-api-auth/src/scopes.rs:24-46`).
- **Guest Sessions (`guest_session`)**: Evaluated against workspace-level switches (`guest_session_stands`) to ensure unauthenticated users are properly restricted (`backend/windmill-api-auth/src/auth.rs:174-184`).
- **Raw App Frontend SDK Tokens (`sdk_app:`)**: Prohibited from running request-supplied code or accessing elevated user details (`backend/windmill-api-auth/src/scopes.rs:66-88`).

```mermaid
graph TD
    subcode["Code Entity Space"]
    Req["Incoming Request"] --> Chk["check_route_access"]
    Chk --> Sent{"has_app_embed_sentinel / guest / raw_app"}
    Sent -->|Yes| Restrict["Default-Deny / Route Suffix Filters"]
    Sent -->|No| ScopeMatch["ScopeDefinition::from_scope_string"]
    ScopeMatch --> Grant["scope_grants_access"]
    
    style Req fill:#fff,stroke:#000,stroke-width:1px
    style Chk fill:#fff,stroke:#000,stroke-width:1px
    style Sent fill:#fff,stroke:#000,stroke-width:1px
    style Restrict fill:#fff,stroke:#000,stroke-width:1px
    style ScopeMatch fill:#fff,stroke:#000,stroke-width:1px
    style Grant fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 2: Route Access Control and Sentinel Confinement Logic.*

Token labels are classified via `is_user_token` and `is_server_minted_label` to distinguish user-managed tokens from system-minted security tokens (`backend/windmill-common/src/auth.rs:33-55`, `95-102`).

Sources: `backend/windmill-api-auth/src/scopes.rs:11-152`, `backend/windmill-api-auth/src/auth.rs:174-184`, `backend/windmill-common/src/auth.rs:33-122`

---

## 3. User, Group and Session Management

User creation, group mapping, and credential management are exposed through global and workspaced API services (`backend/windmill-api/users.rs:37-67`, `backend/windmill-api-users/src/users.rs:97-180`).

| Service Router | Endpoints / Operations | Key Restrictions |
| :--- | :--- | :--- |
| `global_service` | `/create`, `/setpassword`, `/tokens/create`, `/list_as_super_admin` | Requires superadmin privileges for administrative mutations (`backend/windmill-api/users.rs:50-67`) |
| `workspaced_service` | `/list`, `/update/{user}`, `/delete/{user}`, `/whoami` | Workspace-scoped permission and role enforcement (`backend/windmill-api-users/src/users.rs:97-118`) |
| `make_unauthed_service` | `/login`, `/logout`, `/reset_password`, `/is_first_time_setup` | Public authentication entrypoints (`backend/windmill-api-users/src/users.rs:168-180`) |

Sources: `backend/windmill-api/src/users.rs:37-67`, `backend/windmill-api-users/src/users.rs:97-180`

---

## 4. OAuth Providers, Built-in Registry and SSO Settings

Windmill supports native integrations with numerous OAuth and OpenID Connect (OIDC) providers. Provider configurations are defined in `backend/oauth_connect.json` and loaded into the `OAUTH_CLIENTS` global registry (`backend/windmill-oauth/src/lib.rs:44-58`).

```mermaid
graph TD
    subcode["Code Entity Space"]
    Json["oauth_connect.json"] --> OAuthConfig["OAuthConfig Struct"]
    OAuthConfig --> Build["build_oauth_clients"]
    Build --> Map["OAUTH_CLIENTS (ArcSwap<AllClients>)"]
    Map --> UI["AuthSettings.svelte / AppConnectInner.svelte"]
    
    style Json fill:#fff,stroke:#000,stroke-width:1px
    style OAuthConfig fill:#fff,stroke:#000,stroke-width:1px
    style Build fill:#fff,stroke:#000,stroke-width:1px
    style Map fill:#fff,stroke:#000,stroke-width:1px
    style UI fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 3: OAuth Provider Configuration and Registry Flow.*

The backend `OAuthConfig` struct parses grant types, authorization URLs, token URLs, scope options, and sandbox overrides (`backend/windmill-oauth/src/lib.rs:85-130`). Administrators configure SSO, SAML, and OAuth bindings via the frontend settings component (`frontend/src/lib/components/AuthSettings.svelte:33-54`).

Sources: `backend/oauth_connect.json:1-136`, `backend/windmill-oauth/src/lib.rs:44-130`, `frontend/src/lib/components/AuthSettings.svelte:33-162`

---

# Page: MCP Server and Tooling

# MCP Server and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai_evals/adapters/frontend/mockBackendApi.test.ts](ai_evals/adapters/frontend/mockBackendApi.test.ts)
- [ai_evals/fixtures/frontend/global/hub/confluence.json](ai_evals/fixtures/frontend/global/hub/confluence.json)
- [ai_evals/fixtures/frontend/global/hub/outreach.json](ai_evals/fixtures/frontend/global/hub/outreach.json)
- [ai_evals/fixtures/frontend/global/hub/servicenow.json](ai_evals/fixtures/frontend/global/hub/servicenow.json)
- [backend/.sqlx/query-2da4b7cf1549494945c9761885dfd18ae25e0ee4810f1c9638e4400ab0c914a7.json](backend/.sqlx/query-2da4b7cf1549494945c9761885dfd18ae25e0ee4810f1c9638e4400ab0c914a7.json)
- [backend/generate_mcp_endpoints_tools/generate_mcp_tools.py](backend/generate_mcp_endpoints_tools/generate_mcp_tools.py)
- [backend/tests/fixtures/mcp_resource_authz.sql](backend/tests/fixtures/mcp_resource_authz.sql)
- [backend/tests/mcp_header_var_refs.rs](backend/tests/mcp_header_var_refs.rs)
- [backend/tests/mcp_resource_authz.rs](backend/tests/mcp_resource_authz.rs)
- [backend/windmill-ai/src/utils.rs](backend/windmill-ai/src/utils.rs)
- [backend/windmill-api-embeddings/src/lib.rs](backend/windmill-api-embeddings/src/lib.rs)
- [backend/windmill-api-integration-tests/tests/mcp_protocol_versions.rs](backend/windmill-api-integration-tests/tests/mcp_protocol_versions.rs)
- [backend/windmill-api-integration-tests/tests/resources.rs](backend/windmill-api-integration-tests/tests/resources.rs)
- [backend/windmill-api/src/integration.rs](backend/windmill-api/src/integration.rs)
- [backend/windmill-api/src/mcp/auto_generated_endpoints.rs](backend/windmill-api/src/mcp/auto_generated_endpoints.rs)
- [backend/windmill-api/src/mcp/core.rs](backend/windmill-api/src/mcp/core.rs)
- [backend/windmill-api/src/mcp/utils.rs](backend/windmill-api/src/mcp/utils.rs)
- [backend/windmill-api/src/mcp_tools.rs](backend/windmill-api/src/mcp_tools.rs)
- [backend/windmill-common/src/ssrf.rs](backend/windmill-common/src/ssrf.rs)
- [backend/windmill-mcp/Cargo.toml](backend/windmill-mcp/Cargo.toml)
- [backend/windmill-mcp/src/client/mod.rs](backend/windmill-mcp/src/client/mod.rs)
- [backend/windmill-mcp/src/client/redacting.rs](backend/windmill-mcp/src/client/redacting.rs)
- [backend/windmill-mcp/src/client_registration.rs](backend/windmill-mcp/src/client_registration.rs)
- [backend/windmill-mcp/src/common/mod.rs](backend/windmill-mcp/src/common/mod.rs)
- [backend/windmill-mcp/src/common/schema.rs](backend/windmill-mcp/src/common/schema.rs)
- [backend/windmill-mcp/src/common/transform.rs](backend/windmill-mcp/src/common/transform.rs)
- [backend/windmill-mcp/src/common/types.rs](backend/windmill-mcp/src/common/types.rs)
- [backend/windmill-mcp/src/lib.rs](backend/windmill-mcp/src/lib.rs)
- [backend/windmill-mcp/src/server/backend.rs](backend/windmill-mcp/src/server/backend.rs)
- [backend/windmill-mcp/src/server/endpoints.rs](backend/windmill-mcp/src/server/endpoints.rs)
- [backend/windmill-mcp/src/server/mod.rs](backend/windmill-mcp/src/server/mod.rs)
- [backend/windmill-mcp/src/server/runner.rs](backend/windmill-mcp/src/server/runner.rs)
- [backend/windmill-mcp/src/server/tools.rs](backend/windmill-mcp/src/server/tools.rs)
- [backend/windmill-store/src/resources.rs](backend/windmill-store/src/resources.rs)
- [backend/windmill-store/src/variables.rs](backend/windmill-store/src/variables.rs)
- [backend/windmill-worker/src/ai/utils.rs](backend/windmill-worker/src/ai/utils.rs)
- [frontend/src/lib/mcpEndpointTools.ts](frontend/src/lib/mcpEndpointTools.ts)

</details>



This wiki page documents the Model Context Protocol (MCP) subsystem within Windmill, implemented primarily via the `windmill-mcp` crate, the backend integration in `windmill-api`, and client-side tooling. It covers the server runner architecture, backend trait implementations, auto-generated OpenAPI endpoint tools, external MCP client connections with SSRF protections, and schema transformation pipelines.

---

## 1. Core Server Architecture and `WindmillBackend`

The Windmill MCP server is architected around a generic `Runner` struct defined in `backend/windmill-mcp/src/server/runner.rs` [backend/windmill-mcp/src/server/runner.rs:93-96] that implements the Model Context Protocol `ServerHandler` trait from the `rmcp` library [backend/windmill-mcp/src/server/runner.rs:22,93]. Rather than coupling protocol handling directly to storage, `Runner` delegates operations to a concrete implementation of the `McpBackend` trait.

The concrete platform implementation is `WindmillBackend`, defined in `backend/windmill-api/src/mcp/core.rs` [backend/windmill-api/src/mcp/core.rs:57-64]. `WindmillBackend` bridges MCP requests to Windmill's PostgreSQL database (`DB`), user database (`UserDB`), and authorization caches (`AuthCache`).

```rust
pub struct WindmillBackend {
    pub db: DB,
    pub user_db: UserDB,
    pub base_internal_url: String,
    pub auth_cache: Arc<AuthCache>,
}
```
*Cited from: [backend/windmill-api/src/mcp/core.rs:57-64]()*

`WindmillBackend` implements methods for listing scripts, flows, resource types, and fetching item schemas, leveraging helper database queries located in `backend/windmill-api/src/mcp/utils.rs` [backend/windmill-api/src/mcp/core.rs:77-212, backend/windmill-api/src/mcp/utils.rs:75-172].

### Request Context and Authentication Extraction
When incoming HTTP requests hit the MCP transport layer, `Runner::extract_context` pulls authorization tokens, workspace identifiers, and request headers from the Axum/Hyper extensions (`http::request::Parts`) [backend/windmill-mcp/src/server/runner.rs:131-164]. It validates that the token possesses the required MCP scope (`has_mcp_scope`) before dispatching requests [backend/windmill-mcp/src/server/runner.rs:145-151].

Sources: [backend/windmill-api/src/mcp/core.rs:57-75](), [backend/windmill-mcp/src/server/runner.rs:93-164](), [backend/windmill-api/src/mcp/utils.rs:75-172]()

---

## 2. Auto-Generated MCP Endpoint Tools and Pipeline

Windmill automatically exposes selected REST API endpoints as MCP tools by inspecting the OpenAPI specification. This process is driven by the Python script `backend/generate_mcp_endpoints_tools/generate_mcp_tools.py` [backend/generate_mcp_endpoints_tools/generate_mcp_tools.py:1-7].

The generation script parses the OpenAPI YAML file, filters for endpoints annotated with `x-mcp-tool: true`, and extracts path parameters, query parameters, and request body schemas (`extract_separate_schemas`) [backend/generate_mcp_endpoints_tools/generate_mcp_tools.py:4-114]. It outputs two artifacts:
1. **Rust Code**: `backend/windmill-api/src/mcp/auto_generated_endpoints.rs`, providing a static array of `EndpointTool` instances via `all_tools()` [backend/windmill-api/src/mcp/auto_generated_endpoints.rs:7-8].
2. **TypeScript Code**: `frontend/src/lib/mcpEndpointTools.ts`, exporting `mcpEndpointTools: EndpointTool[]` for frontend AI and copilot components [frontend/src/lib/mcpEndpointTools.ts:1-17].

### Example Endpoint Tool Definition
```rust
EndpointTool {
    name: Cow::Borrowed("searchDocs"),
    description: Cow::Borrowed("Full-text search across the entire Windmill documentation..."),
    instructions: Cow::Borrowed(""),
    path: Cow::Borrowed("/docs/search"),
    method: Cow::Borrowed("GET"),
    path_params_schema: None,
    query_params_schema: Some(serde_json::json!({
        "type": "object",
        "properties": {
            "query": { "type": "string", "description": "Keywords to search for..." }
        },
        "required": ["query"]
    })),
    body_schema: None,
    query_field_renames: None,
    body_field_renames: None,
}
```
*Cited from: [backend/windmill-api/src/mcp/auto_generated_endpoints.rs:9-31]*

Sources: [backend/generate_mcp_endpoints_tools/generate_mcp_tools.py:1-158](), [backend/windmill-api/src/mcp/auto_generated_endpoints.rs:7-31](), [frontend/src/lib/mcpEndpointTools.ts:4-40]()

---

## 3. External MCP Client and SSRF Security

In addition to serving MCP connections, Windmill includes an MCP client (`McpClient` in `backend/windmill-mcp/src/client/mod.rs`) that allows AI agents and workflows to connect to external MCP servers [backend/windmill-mcp/src/client/mod.rs:29-34].

### Client Initialization & SSRF Guardrails
When instantiating `McpClient::from_resource`, Windmill enforces strict Server-Side Request Forgery (SSRF) protections before opening a connection:
1. **URL Validation**: The target URL (`resource.url`) is validated using `windmill_common::ssrf::validate_mcp_server_url` [backend/windmill-mcp/src/client/mod.rs:48-55].
2. **DNS Pinning**: Resolved socket addresses are pinned onto the reqwest client builder (`client_builder.resolve_to_addrs`) to prevent DNS rebinding attacks between check time and connection time [backend/windmill-mcp/src/client/mod.rs:90-96].
3. **Redirect Disabling**: HTTP redirects are explicitly disallowed (`redirect(reqwest::redirect::Policy::none())`) to ensure requests do not follow redirects into private internal endpoints [backend/windmill-mcp/src/client/mod.rs:82-89].
4. **Header Injection**: Optional authorization tokens and custom headers are attached safely while redacting secrets from logs [backend/windmill-mcp/src/client/mod.rs:58-80].

Sources: [backend/windmill-mcp/src/client/mod.rs:29-127](), [backend/windmill-common/src/ssrf.rs:149-152]()

---

## 4. Schema Transformations and Tool Mapping

To ensure AI models and external agents can consume Windmill scripts and flows effectively, `windmill-mcp` performs several schema transformations:
* **Property Key Transforms**: `transform_property_keys` normalizes schema attributes across different provider formats [backend/windmill-api/src/mcp/core.rs:11].
* **Resource Schema Enrichment**: `enrich_resource_schemas` injects valid resource definitions into tool parameter requirements [backend/windmill-api/src/mcp/core.rs:10].
* **Array Schema Fixes**: `McpClient::fix_array_schemas` ensures that all array types include the required `items` property expected by strict OpenAI-compatible schema validators [backend/windmill-mcp/src/client/mod.rs:165-170].

Sources: [backend/windmill-api/src/mcp/core.rs:10-11](), [backend/windmill-mcp/src/client/mod.rs:165-170]()

---

## 5. System Data Flow and Code Entity Mapping

The following diagrams bridge natural language concepts to concrete code entities within the Windmill repository.

### Diagram: MCP Server Request Routing & Execution Flow
```mermaid
graph TD
    Client["Client / AI Agent"] -->|"HTTP / SSE Request"| AxumRouter["Axum Router /w/{workspace}/mcp"]
    AxumRouter -->|"Extracts Parts & Auth"| RunnerExtract["Runner::extract_context<br/>backend/windmill-mcp/src/server/runner.rs"]
    RunnerExtract -->|"Validates Scopes"| McpRunner["Runner<B: McpBackend><br/>backend/windmill-mcp/src/server/runner.rs"]
    McpRunner -->|"Delegates Call"| BackendImpl["WindmillBackend<br/>backend/windmill-api/src/mcp/core.rs"]
    BackendImpl -->|"Query DB / Schema"| DBUtils["get_item_schema / get_resources<br/>backend/windmill-api/src/mcp/utils.rs"]
    DBUtils -->|"PostgreSQL Query"| PostgresDB[(PostgreSQL DB)]
```
*Sources: [backend/windmill-mcp/src/server/runner.rs:93-164](), [backend/windmill-api/src/mcp/core.rs:57-194](), [backend/windmill-api/src/mcp/utils.rs:75-172()*

### Diagram: Auto-Generation and Client SSRF Pipeline
```mermaid
graph TD
    OpenApiYaml["OpenAPI Spec YAML"] -->|"Parsed & Filtered"| PyScript["generate_mcp_tools.py<br/>backend/generate_mcp_endpoints_tools/generate_mcp_tools.py"]
    PyScript -->|"Generates Rust"| RustOutput["auto_generated_endpoints.rs<br/>backend/windmill-api/src/mcp/auto_generated_endpoints.rs"]
    PyScript -->|"Generates TS"| TSOutput["mcpEndpointTools.ts<br/>frontend/src/lib/mcpEndpointTools.ts"]
    
    ExternalMCP["External MCP Resource"] -->|"URL & Headers"| McpClientInit["McpClient::from_resource<br/>backend/windmill-mcp/src/client/mod.rs"]
    McpClientInit -->|"SSRF Validation"| SsrfCheck["validate_mcp_server_url<br/>backend/windmill-common/src/ssrf.rs"]
    SsrfCheck -->|"DNS Pinned Client"| ConnectedService["RunningService<RoleClient><br/>backend/windmill-mcp/src/client/mod.rs"]
```
*Sources: [backend/generate_mcp_endpoints_tools/generate_mcp_tools.py:1-158](), [backend/windmill-api/src/mcp/auto_generated_endpoints.rs:7-31](), [frontend/src/lib/mcpEndpointTools.ts:1-40](), [backend/windmill-mcp/src/client/mod.rs:29-127](), [backend/windmill-common/src/ssrf.rs:149-152()*

---

# Page: Workspace Management

# Workspace Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/.sqlx/query-adbe6ce27d46ba0d2d3ce87d875f60c179e5bccc54a36c8d5dcf04fd84445309.json](backend/.sqlx/query-adbe6ce27d46ba0d2d3ce87d875f60c179e5bccc54a36c8d5dcf04fd84445309.json)
- [backend/tests/datatable_instance_pg_disabled.rs](backend/tests/datatable_instance_pg_disabled.rs)
- [backend/tests/protection_rules.rs](backend/tests/protection_rules.rs)
- [backend/tests/workspace_export.rs](backend/tests/workspace_export.rs)
- [backend/windmill-api-workspaces/src/datatable_acl.rs](backend/windmill-api-workspaces/src/datatable_acl.rs)
- [backend/windmill-api-workspaces/src/workspaces.rs](backend/windmill-api-workspaces/src/workspaces.rs)
- [backend/windmill-api-workspaces/src/workspaces_extra.rs](backend/windmill-api-workspaces/src/workspaces_extra.rs)
- [backend/windmill-api/src/embeddings.rs](backend/windmill-api/src/embeddings.rs)
- [backend/windmill-api/src/workspaces.rs](backend/windmill-api/src/workspaces.rs)
- [backend/windmill-api/src/workspaces_export.rs](backend/windmill-api/src/workspaces_export.rs)
- [backend/windmill-common/src/workspaces.rs](backend/windmill-common/src/workspaces.rs)
- [backend/windmill-git-sync/src/git_sync_oss.rs](backend/windmill-git-sync/src/git_sync_oss.rs)
- [backend/windmill-git-sync/src/lib.rs](backend/windmill-git-sync/src/lib.rs)
- [backend/windmill-queue/src/tags.rs](backend/windmill-queue/src/tags.rs)
- [cli/TESTING.md](cli/TESTING.md)
- [cli/src/commands/shared_ui.ts](cli/src/commands/shared_ui.ts)
- [cli/src/core/settings.ts](cli/src/core/settings.ts)
- [cli/test/instance_configs_unit.test.ts](cli/test/instance_configs_unit.test.ts)
- [cli/test/mock_services.ts](cli/test/mock_services.ts)
- [cli/test/push_workspace_key_unit.test.ts](cli/test/push_workspace_key_unit.test.ts)
- [cli/test/push_workspace_settings_auto_invite_unit.test.ts](cli/test/push_workspace_settings_auto_invite_unit.test.ts)
- [cli/test/push_workspace_settings_identity_unit.test.ts](cli/test/push_workspace_settings_identity_unit.test.ts)
- [cli/test/raw_app_push_policy_unit.test.ts](cli/test/raw_app_push_policy_unit.test.ts)
- [cli/test/schedule_push_permissioned_as_unit.test.ts](cli/test/schedule_push_permissioned_as_unit.test.ts)
- [cli/test/settings_unit.test.ts](cli/test/settings_unit.test.ts)
- [cli/test/shared_ui_diff_unit.test.ts](cli/test/shared_ui_diff_unit.test.ts)
- [docs/fork-object-storage.md](docs/fork-object-storage.md)
- [frontend/src/lib/components/ChannelSelector.svelte](frontend/src/lib/components/ChannelSelector.svelte)
- [frontend/src/lib/components/ConnectionSection.svelte](frontend/src/lib/components/ConnectionSection.svelte)
- [frontend/src/lib/components/DevWorkspaceSetting.svelte](frontend/src/lib/components/DevWorkspaceSetting.svelte)
- [frontend/src/lib/components/ErrorOrRecoveryHandler.svelte](frontend/src/lib/components/ErrorOrRecoveryHandler.svelte)
- [frontend/src/lib/components/ImportSetupStep.svelte](frontend/src/lib/components/ImportSetupStep.svelte)
- [frontend/src/lib/components/SaveButton.svelte](frontend/src/lib/components/SaveButton.svelte)
- [frontend/src/lib/components/TeamSelector.svelte](frontend/src/lib/components/TeamSelector.svelte)
- [frontend/src/lib/components/datatableAcl/PgAclEditor.svelte](frontend/src/lib/components/datatableAcl/PgAclEditor.svelte)
- [frontend/src/lib/components/datatableAcl/PgGrantBuilder.svelte](frontend/src/lib/components/datatableAcl/PgGrantBuilder.svelte)
- [frontend/src/lib/components/datatableAcl/aclScopes.test.ts](frontend/src/lib/components/datatableAcl/aclScopes.test.ts)
- [frontend/src/lib/components/datatableAcl/aclScopes.ts](frontend/src/lib/components/datatableAcl/aclScopes.ts)
- [frontend/src/lib/components/instanceSettings/ExternalInstancePgSettings.svelte](frontend/src/lib/components/instanceSettings/ExternalInstancePgSettings.svelte)
- [frontend/src/lib/components/instanceSettings/InstancePgSettings.svelte](frontend/src/lib/components/instanceSettings/InstancePgSettings.svelte)
- [frontend/src/lib/components/instanceSettings/externalInstancePgPrefill.ts](frontend/src/lib/components/instanceSettings/externalInstancePgPrefill.ts)
- [frontend/src/lib/components/sidebar/settings.ts](frontend/src/lib/components/sidebar/settings.ts)
- [frontend/src/lib/components/workspaceSettings/AddDataTableWizard.svelte](frontend/src/lib/components/workspaceSettings/AddDataTableWizard.svelte)
- [frontend/src/lib/components/workspaceSettings/CreateWorkspaceInner.svelte](frontend/src/lib/components/workspaceSettings/CreateWorkspaceInner.svelte)
- [frontend/src/lib/components/workspaceSettings/DataTablePermissionsButton.svelte](frontend/src/lib/components/workspaceSettings/DataTablePermissionsButton.svelte)
- [frontend/src/lib/components/workspaceSettings/DataTableRolesSection.svelte](frontend/src/lib/components/workspaceSettings/DataTableRolesSection.svelte)
- [frontend/src/lib/components/workspaceSettings/DataTableSettings.svelte](frontend/src/lib/components/workspaceSettings/DataTableSettings.svelte)
- [frontend/src/lib/components/workspaceSettings/DucklakeSettings.svelte](frontend/src/lib/components/workspaceSettings/DucklakeSettings.svelte)
- [frontend/src/lib/components/workspaceSettings/ForkDatatableSection.svelte](frontend/src/lib/components/workspaceSettings/ForkDatatableSection.svelte)
- [frontend/src/lib/components/workspaceSettings/ForkDucklakeSection.svelte](frontend/src/lib/components/workspaceSettings/ForkDucklakeSection.svelte)
- [frontend/src/lib/components/workspaceSettings/ForkStorageSection.svelte](frontend/src/lib/components/workspaceSettings/ForkStorageSection.svelte)
- [frontend/src/lib/components/workspaceSettings/InstanceRolesButton.svelte](frontend/src/lib/components/workspaceSettings/InstanceRolesButton.svelte)
- [frontend/src/lib/components/workspaceSettings/RulesetEditor.svelte](frontend/src/lib/components/workspaceSettings/RulesetEditor.svelte)
- [frontend/src/lib/components/workspaceSettings/SettingsFooter.svelte](frontend/src/lib/components/workspaceSettings/SettingsFooter.svelte)
- [frontend/src/lib/components/workspaceSettings/StorageSettings.svelte](frontend/src/lib/components/workspaceSettings/StorageSettings.svelte)
- [frontend/src/lib/components/workspaceSettings/WorkspaceRulesets.svelte](frontend/src/lib/components/workspaceSettings/WorkspaceRulesets.svelte)
- [frontend/src/lib/components/workspaceSettings/addDataTableModel.ts](frontend/src/lib/components/workspaceSettings/addDataTableModel.ts)
- [frontend/src/lib/components/workspaceSettings/utils.svelte.ts](frontend/src/lib/components/workspaceSettings/utils.svelte.ts)
- [frontend/src/lib/components/workspaceSettings/utils.test.ts](frontend/src/lib/components/workspaceSettings/utils.test.ts)
- [frontend/src/lib/hub.ts](frontend/src/lib/hub.ts)
- [frontend/src/lib/hubPaths.json](frontend/src/lib/hubPaths.json)
- [frontend/src/lib/utils/postgresConnectionString.test.ts](frontend/src/lib/utils/postgresConnectionString.test.ts)
- [frontend/src/lib/utils/postgresConnectionString.ts](frontend/src/lib/utils/postgresConnectionString.ts)
- [frontend/src/lib/workspaceProtectionRules.svelte.ts](frontend/src/lib/workspaceProtectionRules.svelte.ts)
- [frontend/src/lib/workspace_settings.ts](frontend/src/lib/workspace_settings.ts)
- [frontend/src/routes/(root)/(logged)/workspace_settings/+page.svelte](frontend/src/routes/(root)/(logged)/workspace_settings/+page.svelte)

</details>



## Purpose and Scope

This document covers the technical implementation of workspace CRUD operations, workspace-level settings, communication integrations (Slack/Teams), AI configurations, Git synchronization, object storage (S3/LFS), Ducklake/datatables, export/import features, and workspace comparison/deployment pipelines. Workspaces serve as Windmill's primary multi-tenant isolation boundary, segregating scripts, flows, apps, variables, secrets, and resources.

For high-level multi-tenancy architecture and permission models, see [Multi-Tenancy and Workspaces](#2.2). For secret handling and encryption keys within workspaces, see [Secrets and Resource Management](#3.6).

---

## Workspace Data Model and Protection Rules

Windmill partitions multi-tenant state across core PostgreSQL tables, backed by granular protection rulesets for compliance and governance.

### Core Tables and Schema

```
workspace
├── id (VARCHAR PRIMARY KEY)
├── name (VARCHAR)
├── owner (VARCHAR)
├── deleted (BOOLEAN)
├── premium (BOOLEAN)
├── color (VARCHAR, nullable)
├── is_dev_workspace (BOOLEAN)
└── parent_workspace_id (VARCHAR, nullable)

workspace_settings
├── workspace_id (VARCHAR REFERENCES workspace)
├── slack_team_id, slack_name, slack_command_script
├── teams_team_id, teams_team_name, teams_team_guid
├── ai_config (JSONB)
├── large_file_storage (JSONB)
├── git_sync (JSONB)
├── ducklake (JSONB)
└── datatable (JSONB)

workspace_key
├── workspace_id (VARCHAR)
└── key (VARCHAR - 64-char hex AES-256)
```

**Protection Rules:** Defined via `ProtectionRules` bitflags and `ProtectionRuleKind` in `backend/windmill-common/src/workspaces.rs`, enforcing restrictions such as direct deployment bans (`DISABLE_DIRECT_DEPLOYMENT`), fork blocks (`DISABLE_WORKSPACE_FORKING`), and required isolated storage for forks (`REQUIRE_ISOLATED_FORKS`).

```mermaid
graph TB
    subgraph "Protection System [backend/windmill-common/src/workspaces.rs]"
        Ruleset["ProtectionRuleset<br/>workspace_id, name, rules, bypass_groups"]
        Flags["ProtectionRules (bitflags)<br/>DISABLE_DIRECT_DEPLOYMENT<br/>DISABLE_WORKSPACE_FORKING<br/>REQUIRE_ISOLATED_FORKS"]
        Kind["ProtectionRuleKind<br/>kinds() / msg()"]
    end
    
    Ruleset --> Flags
    Flags --> Kind
    
    style Ruleset fill:#f9f9f9
    style Flags fill:#f5f5f5
```

**Sources:** [backend/windmill-api/src/workspaces.rs:219-228](), [backend/windmill-common/src/workspaces.rs:56-116]()

---

## Backend API Services and Route Organization

Workspace-scoped routes are registered through `workspaced_service()` in both sub-crates and API routers, combining endpoints for general workspace operations, storage configurations, and integrations.

```mermaid
graph TB
    subgraph "Code Entity Space [backend/windmill-api-workspaces/src/workspaces.rs]"
        Service["workspaced_service() -> Router"]
        EditWs["edit_workspace() / archive_workspace()"]
        EditAI["edit_copilot_config()"]
        EditGit["edit_git_sync_config()"]
        Storage["edit_large_file_storage_config()"]
    end
    
    subgraph "API Gateway [backend/windmill-api/src/workspaces.rs]"
        ApiRouter["workspaced_service() + Teams/Stripe/Tarball"]
        ExportRoute["tarball_workspace()"]
    end
    
    Service --> EditWs
    Service --> EditAI
    Service --> EditGit
    Service --> Storage
    ApiRouter --> Service
    ApiRouter --> ExportRoute
    
    style Service fill:#f9f9f9
    style ApiRouter fill:#e3f2fd
```

**Sources:** [backend/windmill-api-workspaces/src/workspaces.rs:86-156](), [backend/windmill-api/src/workspaces.rs:46-91]()

---

## Workspace CRUD and Advanced Operations

Workspace creation and modification execute within database transactions, ensuring consistent setup of keys, default settings, and initial administrative membership.

### Changing Workspace IDs and Fork Isolation

The `change_workspace_id` handler [backend/windmill-api-workspaces/src/workspaces_extra.rs:39-44]() manages workspace renaming and identifier migration. It validates that the workspace does not isolate object storage under a path prefix derived from its ID before executing data duplication and record updates across `workspace` and `workspace_settings` tables [backend/windmill-api-workspaces/src/workspaces_extra.rs:57-143]().

```mermaid
sequenceDiagram
    participant Client
    participant API as change_workspace_id()
    participant Tx as Transaction
    participant DB as PostgreSQL
    
    Client->>API: POST /change_id {new_id, new_name}
    API->>API: Check cloud hosted & superadmin rights
    API->>DB: Check fork_storage_namespace isolation
    API->>Tx: BEGIN TRANSACTION
    API->>Tx: lock_fork_datatables(&mut tx, &old_id)
    API->>Tx: lock_dev_pairing(&mut tx, &[&old_id, &rw.new_id])
    API->>DB: INSERT INTO workspace SELECT ... WITH new_id
    API->>DB: INSERT INTO workspace_settings SELECT ... WITH new_id
    API->>Tx: COMMIT TRANSACTION
    API-->>Client: 200 OK (New ID active)
```

**Sources:** [backend/windmill-api-workspaces/src/workspaces_extra.rs:39-146]()

---

## Workspace Settings and Integrations

Workspace-level settings encompass communication webhooks, AI engines, object storage, and data lakes.

### Communication Integrations (Slack and Teams)
- **Slack**: Configured via `slack_team_id`, `slack_name`, and `slack_command_script` [backend/windmill-api-workspaces/src/workspaces.rs](). Supports workspace-specific OAuth app credentials (`slack_oauth_client_id`, `slack_oauth_client_secret`).
- **Teams**: Configured via `teams_team_id`, `teams_team_name`, `teams_team_guid`, and `teams_command_script` [backend/windmill-api-workspaces/src/workspaces_extra.rs]().

### AI and Copilot Configuration
Managed through `edit_copilot_config` [backend/windmill-api/src/workspaces.rs:93-100](), accepting `AIConfig` objects [backend/windmill-api/src/ai.rs](). Validates custom prompt lengths (`MAX_CUSTOM_PROMPT_LENGTH`), token limits, and model pricing before updating `workspace_settings.ai_config` and invalidating request caches [backend/windmill-api/src/workspaces.rs:102-141]().

### Object Storage and Large File Storage (LFS)
Configured via `LargeFileStorage` [backend/windmill-types/src/s3.LargeFileStorage] and `StorageSettings.svelte` [frontend/src/lib/components/workspaceSettings/StorageSettings.svelte](). Supports primary S3/Azure/GCS targets and secondary named storage buckets (`secondary_storage`) used for dependency caches, large outputs, and user file uploads.

### Ducklake and Datatables
Managed through `DucklakeSettingsType` [frontend/src/lib/components/workspaceSettings/DucklakeSettings.svelte:12-30]() and `DataTableSettings` [frontend/src/lib/components/workspaceSettings/DataTableSettings.svelte](). Ducklake links catalog databases (PostgreSQL, MySQL, external instance) with object storage paths to maintain high-performance analytical query layers.

**Sources:** [backend/windmill-api/src/workspaces.rs:93-185](), [frontend/src/lib/components/workspaceSettings/DucklakeSettings.svelte:1-66](), [frontend/src/lib/components/workspaceSettings/StorageSettings.svelte:1-67]()

---

## Workspace Export and Import

Workspaces can be exported into compressed archives (tarballs) via `tarball_workspace` [backend/windmill-api/src/workspaces_export.rs]().

- **ScriptMetadata**: Captures script summaries, schemas, locks, environment variables, timeout limits, and concurrency settings [backend/windmill-api/src/workspaces_export.rs:70-126].
- **Identity Derivation**: `derive_email` [backend/windmill-api/src/workspaces_export.rs:142-160]() memoizes script runnables' permissions and principal mappings during exports.
- **Sync Behavior**: Parses sync version flags (`syncBehavior` v1) to optimize metadata emission for CLI push/pull operations [backend/windmill-api/src/workspaces_export.rs:130-135].

```mermaid
graph LR
    ExportReq["GET /tarball"] --> Handler["tarball_workspace()"]
    Handler --> Extract["Query Scripts, Flows, Apps, Variables, Resources"]
    Extract --> Meta["Serialize ScriptMetadata & syncBehavior"]
    Meta --> Archive["Generate Tarball Stream"]
    
    style Handler fill:#f9f9f9
    style Archive fill:#e8f5e9
```

**Sources:** [backend/windmill-api/src/workspaces_export.rs:1-183]()

---

## Workspace Comparison, Deployment, and Forks

Workspace forking creates development or staging branches derived from a parent workspace.

### Fork Lineage and Deployed Objects

The `DeployedObject` enum in `backend/windmill-git-sync/src/lib.rs` tracks distinct resource kinds (`Script`, `Flow`, `App`, `Resource`, `Variable`, `Schedule`, `Settings`, `DatatableMigration`) during sync and deployment operations.

```mermaid
graph TB
    subgraph "Sync Entity Space [backend/windmill-git-sync/src/lib.rs]"
        Object["DeployedObject enum"]
        ScriptObj["DeployedObject::Script<br/>hash, path, parent_path"]
        SettingsObj["DeployedObject::Settings<br/>setting_type"]
        MigrateObj["DeployedObject::DatatableMigration<br/>path"]
    end
    
    subgraph "Git Sync Engine"
        Track["tally_deployed_object_changes()"]
        Meta["handle_deployment_metadata()"]
    end
    
    Object --> ScriptObj
    Object --> SettingsObj
    Object --> MigrateObj
    ScriptObj --> Track
    SettingsObj --> Meta
    
    style Object fill:#f9f9f9
    style Track fill:#fff3e0
```

**Sources:** [backend/windmill-git-sync/src/lib.rs:38-140]()

---

## Frontend Application and Settings UI

The frontend settings architecture is implemented using Svelte 5 runes (`$state`, `$derived`, `$effect`) in `frontend/src/routes/(root)/(logged)/workspace_settings/+page.svelte` [frontend/src/routes/(root)/(logged)/workspace_settings/+page.svelte:1-102]().

### Sub-Components and Modals
- **StorageSettings.svelte**: Manages primary and secondary S3/Azure/GCS storage resources, permissions, and usage monitoring (`HelpersService.getStorageUsage`) [frontend/src/lib/components/workspaceSettings/StorageSettings.svelte:1-94].
- **DucklakeSettings.svelte**: Configures Ducklakes, catalogs, database selections, and maintenance schedules [frontend/src/lib/components/workspaceSettings/DucklakeSettings.svelte:1-66].
- **ErrorOrRecoveryHandler.svelte**: Configures workspace/schedule error and recovery handlers with test job execution and Slack/Teams integration [frontend/src/lib/components/ErrorOrRecoveryHandler.svelte:1-204].

```mermaid
graph TB
    Page["workspace_settings/+page.svelte"]
    
    Page --> Storage["StorageSettings.svelte<br/>primaryStorage / secondaryStorage"]
    Page --> Ducklake["DucklakeSettings.svelte<br/>ducklakes configuration"]
    Page --> Handlers["ErrorOrRecoveryHandler.svelte<br/>Slack / Teams / Custom Script"]
    Page --> Git["GitSyncSection.svelte"]
    
    style Page fill:#f5f5f5
    style Storage fill:#e8f5e9
    style Ducklake fill:#e3f2fd
    style Handlers fill:#fff3e0
```

**Sources:** [frontend/src/routes/(root)/(logged)/workspace_settings/+page.svelte:1-102](), [frontend/src/lib/components/workspaceSettings/StorageSettings.svelte:1-94](), [frontend/src/lib/components/workspaceSettings/DucklakeSettings.svelte:1-66](), [frontend/src/lib/components/ErrorOrRecoveryHandler.svelte:1-204]()

---

# Page: Worker Management

# Worker Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/ee-repo-ref.txt](backend/ee-repo-ref.txt)
- [backend/parsers/windmill-parser-yaml/src/lib.rs](backend/parsers/windmill-parser-yaml/src/lib.rs)
- [backend/src/main.rs](backend/src/main.rs)
- [backend/src/monitor.rs](backend/src/monitor.rs)
- [backend/tests/instance_config.rs](backend/tests/instance_config.rs)
- [backend/tests/worker.rs](backend/tests/worker.rs)
- [backend/windmill-api-configs/src/lib.rs](backend/windmill-api-configs/src/lib.rs)
- [backend/windmill-api-settings/src/lib.rs](backend/windmill-api-settings/src/lib.rs)
- [backend/windmill-api/Cargo.toml](backend/windmill-api/Cargo.toml)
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
- [frontend/src/lib/components/AutoscalingConfigEditor.svelte](frontend/src/lib/components/AutoscalingConfigEditor.svelte)
- [frontend/src/lib/components/DefaultTagsInner.svelte](frontend/src/lib/components/DefaultTagsInner.svelte)
- [frontend/src/lib/components/InstanceSetting.svelte](frontend/src/lib/components/InstanceSetting.svelte)
- [frontend/src/lib/components/InstanceSettings.svelte](frontend/src/lib/components/InstanceSettings.svelte)
- [frontend/src/lib/components/WorkerGroup.svelte](frontend/src/lib/components/WorkerGroup.svelte)
- [frontend/src/lib/components/instanceSettings.ts](frontend/src/lib/components/instanceSettings.ts)
- [frontend/src/lib/components/triggers/postgres/PublicationPicker.svelte](frontend/src/lib/components/triggers/postgres/PublicationPicker.svelte)
- [frontend/src/lib/components/triggers/postgres/RelationPicker.svelte](frontend/src/lib/components/triggers/postgres/RelationPicker.svelte)
- [frontend/src/lib/components/triggers/postgres/SlotPicker.svelte](frontend/src/lib/components/triggers/postgres/SlotPicker.svelte)
- [frontend/src/lib/consts.ts](frontend/src/lib/consts.ts)
- [frontend/src/routes/(root)/(logged)/workers/+page.svelte](frontend/src/routes/(root)/(logged)/workers/+page.svelte)

</details>



This page documents Windmill's worker management system, covering worker registration, tagging, job assignment, health monitoring, and configuration. Workers are the execution units that pull jobs from the queue and execute scripts/flows in various languages.

For information about job execution and language-specific executors, see [Language Executors](#3.2). For details on the job queue and scheduling, see [Job Execution Pipeline](#3.1).

---

## Worker Architecture Overview

Workers are standalone processes that continuously poll the job queue for work. Each worker can be configured with specific capabilities (tags), assigned to worker groups, and dedicated to particular scripts or flows. The system supports horizontal scaling by running multiple workers across different machines.

**Worker Lifecycle Architecture**

```mermaid
graph TB
    subgraph "Worker Process"
        WorkerMain["main()<br/>windmill_main()"]
        WorkerInit["Worker Initialization<br/>- Generate worker name<br/>- Load configuration<br/>- Connect to database"]
        WorkerLoop["Worker Loop<br/>run_worker()"]
    end
    
    subgraph "Registration"
        InsertPing["insert_ping()<br/>INSERT INTO worker_ping"]
        WorkerConfig["WORKER_CONFIG<br/>RwLock<WorkerConfig>"]
        WorkerName["Worker Name<br/>HOSTNAME-WORKER_SUFFIX"]
    end
    
    subgraph "Job Processing Loop"
        PullJob["pull()<br/>make_pull_query()"]
        HandleJob["handle_queued_job()"]
        SendComplete["send_job()<br/>JobCompletedSender"]
    end
    
    subgraph "Health Management"
        PeriodicPing["Periodic Ping<br/>(every 5s)"]
        ZombieDetect["Zombie Detection<br/>(monitor.rs)"]
        WorkerCleanup["Worker Cleanup<br/>DELETE FROM worker_ping"]
    end
    
    WorkerMain --> WorkerInit
    WorkerInit --> WorkerName
    WorkerInit --> WorkerConfig
    WorkerInit --> InsertPing
    WorkerInit --> WorkerLoop
    
    WorkerLoop --> PullJob
    PullJob --> HandleJob
    HandleJob --> SendComplete
    SendComplete --> PullJob
    
    WorkerLoop --> PeriodicPing
    PeriodicPing --> InsertPing
    
    ZombieDetect --> WorkerCleanup
```

Sources: [backend/windmill-worker/src/worker.rs:1-500](), [backend/src/main.rs:529-800]()

---

## Worker Registration

Workers register themselves in the `worker_ping` database table upon startup and maintain their registration through periodic heartbeats. Each worker has a unique name and associated metadata.

### Worker Name Generation

Worker names follow the pattern `{HOSTNAME}-{WORKER_SUFFIX}` where the suffix can be:
- Randomly generated (default)
- Explicitly set via `WORKER_SUFFIX` environment variable
- Includes worker index for multi-worker processes

[backend/windmill-common/src/utils.rs:200-250]()

### Registration Process

```mermaid
sequenceDiagram
    participant Worker
    participant DB as PostgreSQL
    participant WorkerPing as worker_ping table
    
    Worker->>Worker: Generate worker_name
    Worker->>DB: INSERT INTO worker_ping<br/>(worker, worker_instance,<br/>last_ping, started_at,<br/>ip, jobs_executed)
    
    loop Every 5 seconds
        Worker->>DB: UPDATE worker_ping<br/>SET last_ping = now()<br/>WHERE worker = worker_name
    end
    
    Note over Worker,DB: On shutdown or crash
    Worker->>DB: DELETE FROM worker_ping<br/>WHERE worker = worker_name
```

The `insert_ping` function creates the initial registration:

[backend/windmill-worker/src/worker_utils.rs:1-100]()

**Worker Ping Schema**

| Column | Type | Description |
|--------|------|-------------|
| `worker` | TEXT | Unique worker name (primary key) |
| `worker_instance` | TEXT | Unique instance identifier |
| `last_ping` | TIMESTAMP | Last heartbeat timestamp |
| `started_at` | TIMESTAMP | Worker start time |
| `ip` | TEXT | Worker IP address |
| `jobs_executed` | INTEGER | Total jobs executed |
| `custom_tags` | TEXT[] | Worker tags |
| `worker_group` | TEXT | Worker group membership |
| `wm_version` | TEXT | Windmill version |

Sources: [backend/windmill-worker/src/worker_utils.rs:50-150](), [backend/src/monitor.rs:400-500]()

---

## Worker Groups and Tags

Workers can be organized into groups and assigned tags to control job routing. This enables workload isolation, resource specialization, and multi-tenancy.

### Worker Groups

Worker groups provide basic partitioning of workers. Jobs can be submitted to specific groups using the `job_group` parameter.

**Configuration:**
- Set via `WORKER_GROUP` environment variable (default: `"default"`)
- Jobs without explicit group assignment go to the default group
- Workers only pull jobs matching their group

[backend/windmill-common/src/worker.rs:64-80]()

### Tagging System

Tags provide fine-grained control over job-to-worker assignment. Workers declare capabilities via tags, and jobs specify required tags.

**Tag Types:**

1. **Global Tags** - Simple tag names: `python`, `gpu`, `highmem`
2. **Workspace-Specific Tags**:
   - **Inclusion syntax**: `tag(workspace1+workspace2)` - only applies to listed workspaces
   - **Exclusion syntax**: `tag(^workspace1^workspace2)` - applies to all except listed

**Tag Configuration Examples:**

```rust
// Environment variable
WORKER_TAGS="python,gpu,deno"

// With workspace filtering
WORKER_TAGS="python,gpu(prod+staging),deno(^dev)"
```

### Custom Tags Data Structure

```mermaid
graph TB
    subgraph "CustomTags Structure"
        CT["CustomTags"]
        Global["global: Vec<String>"]
        Specific["specific: HashMap<String, SpecificTagData>"]
        
        CT --> Global
        CT --> Specific
        
        Specific --> STD["SpecificTagData"]
        STD --> TagType["tag_type: SpecificTagType"]
        STD --> Workspaces["workspaces: Vec<String>"]
        
        TagType --> AllExcluding["AllExcluding<br/>(^separator)"]
        TagType --> NoneExcept["NoneExcept<br/>(+separator)"]
    end
    
    subgraph "Tag Resolution"
        Job["Job with tag requirement"]
        CheckMatch["applies_to_workspace()"]
        Decision{"Match?"}
        
        Job --> CheckMatch
        CheckMatch --> Decision
        Decision -->|Yes| Pull["Worker pulls job"]
        Decision -->|No| Skip["Worker skips job"]
    end
```

Sources: [backend/windmill-common/src/worker.rs:41-130](), [backend/src/monitor.rs:70-100]()

### Tag Matching Logic

The `applies_to_workspace()` function determines if a tag applies to a specific workspace:

```
AllExcluding: applies if workspace NOT in exclusion list
NoneExcept: applies if workspace IS in inclusion list
```

[backend/windmill-common/src/worker.rs:106-112]()

**Priority Tags:**

Workers can have priority-ordered tags. When pulling jobs, workers check tags in priority order to prefer certain job types:

[backend/src/monitor.rs:250-280]()

---

## Job Assignment and Pull Mechanism

Workers use SQL queries with row-level locking to pull jobs from the queue in a concurrent-safe manner.

### Pull Query Architecture

```mermaid
graph TB
    subgraph "Worker Pull Process"
        Worker["Worker<br/>(run_worker loop)"]
        PullFn["pull()<br/>(windmill-queue)"]
        MakePullQuery["make_pull_query()<br/>Build SQL"]
    end
    
    subgraph "SQL Query Construction"
        BaseQuery["SELECT FROM v2_job_queue"]
        Filters["WHERE clauses:<br/>- scheduled_for <= NOW()<br/>- running = false<br/>- suspend = 0<br/>- canceled_by IS NULL"]
        TagFilter["AND (tag = ANY(tags)<br/>OR 'ALL' = ANY(tags))"]
        GroupFilter["AND (ARRAY[job_group]::TEXT[]<br/>@> ARRAY[worker_group])"]
        Locking["FOR UPDATE SKIP LOCKED<br/>LIMIT 1"]
    end
    
    subgraph "Concurrency Control"
        FUSL["FOR UPDATE SKIP LOCKED"]
        ConcKey["Concurrency Key Check"]
        Claim["UPDATE running = true"]
    end
    
    Worker --> PullFn
    PullFn --> MakePullQuery
    
    MakePullQuery --> BaseQuery
    BaseQuery --> Filters
    Filters --> TagFilter
    TagFilter --> GroupFilter
    GroupFilter --> Locking
    
    Locking --> FUSL
    FUSL --> ConcKey
    ConcKey --> Claim
```

Sources: [backend/windmill-common/src/worker.rs:500-700](), [backend/windmill-queue/src/jobs.rs:2000-2200]()

### Pull Query SQL

The `make_pull_query()` function generates queries stored in `WORKER_PULL_QUERIES`:

**Key Query Components:**

1. **Scheduling Filter**: `scheduled_for <= $1` (current time)
2. **Availability Filter**: `running = false AND suspend = 0`
3. **Cancellation Filter**: `canceled_by IS NULL`
4. **Tag Matching**: Job tags must overlap with worker tags
5. **Group Matching**: Job group must match worker group
6. **Concurrency**: `FOR UPDATE SKIP LOCKED` prevents race conditions

[backend/windmill-common/src/worker.rs:654-750]()

### Suspended Job Handling

Workers also poll for suspended jobs that are ready to resume:

[backend/windmill-common/src/worker.rs:752-850]()

**Suspended Pull Query:**

Checks for:
- `suspend_until IS NOT NULL AND suspend_until <= NOW()`
- Matches worker tags and groups
- Uses separate query stored in `WORKER_SUSPENDED_PULL_QUERY`

Sources: [backend/windmill-common/src/worker.rs:752-850]()

---

## Dedicated Workers

Dedicated workers are assigned to specific scripts or flows, ensuring consistent execution environment and resource allocation.

### Configuration

**Script/Flow Level:**
```json
{
  "dedicated_worker": true
}
```

**Worker Level:**
```bash
# Single dedicated assignment
DEDICATED_WORKER="u/user/my_script"

# Multiple assignments
DEDICATED_WORKER="u/user/script1,f/folder/flow1"
```

### Dedicated Worker Matching

```mermaid
graph TB
    subgraph "Job Submission"
        Job["Job with<br/>dedicated_worker=true"]
        Hash["Script Hash or<br/>Flow Path"]
    end
    
    subgraph "Worker Configuration"
        DW["DEDICATED_WORKER<br/>environment variable"]
        DWMap["DEDICATED_WORKER_MAP<br/>HashMap<Hash, Vec<Worker>>"]
    end
    
    subgraph "Assignment Logic"
        Check["Check dedicated workers"]
        BufferCheck["Buffer size check"]
        Assign["Assign to dedicated worker"]
        Fallback["Fallback to regular workers<br/>(if allowed)"]
    end
    
    Job --> Hash
    Hash --> Check
    
    DW --> DWMap
    DWMap --> Check
    
    Check --> BufferCheck
    BufferCheck -->|"Buffer available"| Assign
    BufferCheck -->|"Buffer full"| Fallback
```

Sources: [backend/windmill-worker/src/worker.rs:291-294](), [backend/src/monitor.rs:230-260]()

### Buffer Management

Dedicated workers maintain a buffer of pending jobs:

- **MAX_BUFFERED_DEDICATED_JOBS**: Maximum queued jobs per dedicated worker (default: 3)
- When buffer is full, jobs may be routed to regular workers if `dedicated_worker` setting allows

[backend/windmill-worker/src/worker.rs:254]()

### Dedicated Worker Map

The `create_dedicated_worker_map()` function parses the configuration:

[backend/windmill-worker/src/dedicated_worker_oss.rs]()

**Map Structure:**
```
HashMap<
  Hash or Path,
  Vec<(worker_name, max_buffer_size)>
>
```

Sources: [backend/windmill-worker/src/worker.rs:180-182]()

---

## Worker Health Monitoring

The system monitors worker health through periodic pings and detects zombie workers/jobs.

### Ping Mechanism

**Configuration Constants:**

| Constant | Default | Description |
|----------|---------|-------------|
| `NUM_SECS_PING` | 5 | Seconds between worker pings |
| `ZOMBIE_JOB_TIMEOUT` | 60 | Seconds before job considered zombie |
| `FLOW_ZOMBIE_TRANSITION_TIMEOUT` | 60 | Seconds for flow step transitions |

Sources: [backend/windmill-worker/src/worker.rs:236-237](), [backend/src/monitor.rs:129-137]()

### Ping Update Process

```mermaid
sequenceDiagram
    participant Worker
    participant PingTimer as "Ping Timer<br/>(5s interval)"
    participant DB as PostgreSQL
    participant Monitor as "Monitor Process<br/>(monitor_db)"
    
    Worker->>PingTimer: Start periodic timer
    
    loop Every 5 seconds
        PingTimer->>Worker: Trigger ping
        Worker->>DB: UPDATE worker_ping<br/>SET last_ping = NOW(),<br/>jobs_executed = count
        
        alt If job running
            Worker->>DB: UPDATE v2_job<br/>SET last_ping = NOW()<br/>WHERE id = current_job
        end
    end
    
    Monitor->>DB: SELECT * FROM worker_ping<br/>WHERE last_ping < NOW() - INTERVAL '60s'
    Monitor->>DB: DELETE FROM worker_ping<br/>WHERE worker = stale_worker
    Monitor->>DB: Handle zombie jobs
```

Sources: [backend/windmill-worker/src/worker_utils.rs:100-200](), [backend/src/monitor.rs:400-600]()

### Zombie Job Detection

The monitoring process (`monitor_db`) detects and handles zombie jobs:

**Detection Criteria:**

1. **Running Job Timeout**: Job marked as `running` but `last_ping` exceeds `ZOMBIE_JOB_TIMEOUT`
2. **Flow Transition Timeout**: Flow in transition state for longer than `FLOW_ZOMBIE_TRANSITION_TIMEOUT`
3. **Worker Disappearance**: Worker no longer in `worker_ping` table

**Handling Strategy:**

```mermaid
graph TB
    DetectZombie["Detect Zombie Job"]
    CheckRestartable{"RESTART_ZOMBIE_JOBS<br/>enabled?"}
    CheckFlowStep{"Is flow step?"}
    RestartJob["Restart Job<br/>(reset to queued)"]
    DeleteJob["Delete Job<br/>(unrecoverable)"]
    ErrorLog["Log error and cleanup"]
    
    DetectZombie --> CheckRestartable
    CheckRestartable -->|Yes| CheckFlowStep
    CheckRestartable -->|No| DeleteJob
    
    CheckFlowStep -->|Yes| RestartJob
    CheckFlowStep -->|No| CheckFlowStep2{"Parent job exists?"}
    
    CheckFlowStep2 -->|Yes| RestartJob
    CheckFlowStep2 -->|No| DeleteJob
    
    RestartJob --> ErrorLog
    DeleteJob --> ErrorLog
```

Sources: [backend/src/monitor.rs:140-143](), [backend/src/monitor.rs:600-800]()

### Worker Cleanup

**Stale Worker Removal:**

Workers are removed from `worker_ping` when:
- Last ping older than threshold
- Worker sends explicit shutdown signal
- Detected as crashed by monitor

[backend/src/monitor.rs:850-950]()

**Job Cleanup:**

Old completed jobs are periodically deleted based on retention settings:
- Controlled by `JOB_RETENTION_SECS` global setting
- Batch deletion with configurable batch size (`JOB_CLEANUP_BATCH_SIZE`)
- Maximum batches per iteration (`JOB_CLEANUP_MAX_BATCHES`)

Sources: [backend/src/monitor.rs:163-174]()

---

## Worker Configuration

Workers are configured through environment variables and database settings.

### Environment Variables

**Core Configuration:**

| Variable | Default | Description |
|----------|---------|-------------|
| `NUM_WORKERS` | 1 | Number of worker processes to spawn |
| `WORKER_GROUP` | `"default"` | Worker group name |
| `WORKER_TAGS` | `[]` | Comma-separated tags |
| `SLEEP_QUEUE` | calculated | Milliseconds between pull attempts |
| `DEDICATED_WORKER` | None | Dedicated worker assignments |
| `EXIT_AFTER_NO_JOB_FOR_SECS` | None | Auto-shutdown timeout |

[backend/windmill-worker/src/worker.rs:302-316](), [backend/windmill-worker/src/worker.rs:611-614]()

**Isolation and Sandboxing:**

| Variable | Default | Description |
|----------|---------|-------------|
| `DISABLE_NSJAIL` | `true` | Disable nsjail sandboxing |
| `DISABLE_NUSER` | `false` | Disable user namespace isolation |
| `ENABLE_UNSHARE_PID` | `false` | Enable PID namespace via unshare |
| `KEEP_JOB_DIR` | `false` | Keep job directories after execution |

[backend/windmill-worker/src/worker.rs:318-334]()

### WorkerConfig Structure

```mermaid
graph TB
    subgraph "WorkerConfig"
        WC["WorkerConfig<br/>(RwLock)"]
        WT["worker_tags: Vec<String>"]
        PT["priority_tags_sorted: Vec<String>"]
        EV["env_vars: HashMap<String, String>"]
        DW["dedicated_worker: Option<DedicatedWorker>"]
        IB["init_bash: Option<String>"]
        PS["periodic_script_bash: Option<String>"]
        CC["cache_clear: Option<i32>"]
        APP["additional_python_paths: Option<Vec<PathBuf>>"]
        PLD["pip_local_dependencies: Option<Vec<String>>"]
    end
    
    WC --> WT
    WC --> PT
    WC --> EV
    WC --> DW
    WC --> IB
    WC --> PS
    WC --> CC
    WC --> APP
    WC --> PLD
```

Sources: [backend/windmill-common/src/worker.rs:200-250]()

### Configuration Loading

Configuration is loaded and reloaded dynamically:

```mermaid
sequenceDiagram
    participant Main as main()
    participant Init as initial_load()
    participant Monitor as monitor_db()
    participant DB as PostgreSQL
    participant Config as WORKER_CONFIG
    
    Main->>Init: Load initial config
    Init->>DB: SELECT FROM setting
    DB-->>Init: worker_tags, env_vars, etc.
    Init->>Config: Write to RwLock
    
    loop Every monitor iteration
        Monitor->>DB: Check for config changes
        DB-->>Monitor: Updated settings
        Monitor->>Config: reload_worker_config()
        Config->>Config: Update tags, envs, dedicated workers
    end
```

Sources: [backend/src/monitor.rs:176-260](), [backend/src/monitor.rs:1100-1300]()

### Dynamic Reloading

The `reload_worker_config()` function updates worker configuration without restart:

**Reloadable Settings:**
- Worker tags (including custom tags)
- Environment variables whitelist
- Dedicated worker assignments
- Init bash scripts
- Periodic bash scripts
- Cache clearing intervals
- Python paths
- Pip dependencies

[backend/src/monitor.rs:1100-1300]()

---

## Worker Metrics and Observability

Workers expose metrics for monitoring and debugging.

### Prometheus Metrics

**Worker Metrics:**

| Metric | Type | Description |
|--------|------|-------------|
| `worker_started` | Gauge | Total workers started |
| `worker_uptime` | Counter | Seconds since worker start |
| `worker_execution_count` | Counter | Jobs executed (per tag) |
| `worker_execution_duration` | Histogram | Job execution time (per tag) |
| `worker_execution_failed` | Counter | Failed jobs (per tag) |

[backend/windmill-worker/src/worker.rs:266-285]()

**Queue Metrics:**

| Metric | Type | Description |
|--------|------|-------------|
| `queue_count` | Gauge | Jobs in queue (per tag) |
| `queue_running_count` | Gauge | Running jobs (per tag) |
| `queue_zombie_restart_count` | Counter | Zombie jobs restarted |
| `queue_zombie_delete_count` | Counter | Zombie jobs deleted |

Sources: [backend/src/monitor.rs:103-127]()

### Worker Logs

Workers emit structured logs at various levels:

[backend/windmill-worker/src/worker.rs:1000-1200]()

**Log Contexts:**
- Job execution lifecycle
- Pull query results
- Configuration changes
- Error conditions
- Isolation and sandboxing status

---

## Worker Lifecycle Management

### Startup Sequence

```mermaid
graph TB
    Start["Process Start"]
    ParseArgs["Parse CLI args"]
    LoadEnv["Load environment variables"]
    ConnectDB["Connect to PostgreSQL"]
    InitConfig["Load WORKER_CONFIG"]
    RegisterWorker["insert_ping()"]
    StartPingLoop["Start ping timer"]
    StartJobLoop["Start job pull loop"]
    Ready["Worker Ready"]
    
    Start --> ParseArgs
    ParseArgs --> LoadEnv
    LoadEnv --> ConnectDB
    ConnectDB --> InitConfig
    InitConfig --> RegisterWorker
    RegisterWorker --> StartPingLoop
    StartPingLoop --> StartJobLoop
    StartJobLoop --> Ready
```

Sources: [backend/src/main.rs:529-800](), [backend/windmill-worker/src/worker.rs:1-500]()

### Graceful Shutdown

Workers handle shutdown signals (`SIGTERM`, `SIGINT`):

1. **Stop accepting new jobs** - Exit pull loop
2. **Wait for current job** - Complete in-progress execution (up to `MAX_WAIT_FOR_SIGTERM` seconds)
3. **Unregister worker** - Delete from `worker_ping`
4. **Cleanup resources** - Close database connections, temp files

[backend/src/main.rs:530-542]()

### Auto-shutdown on Idle

Workers can automatically exit after idle period:

```bash
EXIT_AFTER_NO_JOB_FOR_SECS=300  # Exit after 5 minutes with no jobs
```

This enables dynamic scaling in cloud environments:

[backend/windmill-worker/src/worker.rs:611-614]()

Sources: [backend/windmill-worker/src/worker.rs:1500-1700]()

---

## Advanced Features

### Same-Worker Execution

Flow steps can request execution on the same worker as parent:

**Mechanism:**
- `SameWorkerSender` channel passes job directly to current worker
- Bypasses queue for sequential flow steps
- Reduces latency and maintains execution context

[backend/windmill-worker/src/worker.rs:729-730](), [backend/windmill-worker/src/worker.rs:874-882]()

### Init Scripts

Workers can run initialization bash scripts on startup:

```bash
INIT_BASH="pip install custom-package && echo 'Ready'"
```

Sources: [backend/windmill-common/src/worker.rs:900-1000]()

### Periodic Scripts

Workers can execute periodic maintenance scripts:

```bash
PERIODIC_BASH_SCRIPT="cleanup_temp_files.sh"
PERIODIC_BASH_SCRIPT_INTERVAL=3600  # Every hour
```

[backend/windmill-queue/src/jobs.rs:480-535]()

### Native Jobs

Workers can execute native (non-isolated) jobs:

- **DEFAULT_NATIVE_JOBS**: 1 concurrent native job per worker
- Native jobs bypass isolation for performance
- Used for trusted operations

[backend/windmill-worker/src/worker.rs:247]()

Sources: [backend/windmill-worker/src/worker.rs:1800-2000]()

---

# Page: Secrets and Resource Management

# Secrets and Resource Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai_evals/adapters/frontend/mockBackendApi.test.ts](ai_evals/adapters/frontend/mockBackendApi.test.ts)
- [ai_evals/fixtures/frontend/global/hub/confluence.json](ai_evals/fixtures/frontend/global/hub/confluence.json)
- [ai_evals/fixtures/frontend/global/hub/outreach.json](ai_evals/fixtures/frontend/global/hub/outreach.json)
- [ai_evals/fixtures/frontend/global/hub/servicenow.json](ai_evals/fixtures/frontend/global/hub/servicenow.json)
- [backend/.sqlx/query-2da4b7cf1549494945c9761885dfd18ae25e0ee4810f1c9638e4400ab0c914a7.json](backend/.sqlx/query-2da4b7cf1549494945c9761885dfd18ae25e0ee4810f1c9638e4400ab0c914a7.json)
- [backend/migrations/20261012213357_widen_variable_value.down.sql](backend/migrations/20261012213357_widen_variable_value.down.sql)
- [backend/migrations/20261012213357_widen_variable_value.up.sql](backend/migrations/20261012213357_widen_variable_value.up.sql)
- [backend/src/db_connect.rs](backend/src/db_connect.rs)
- [backend/tests/ai_sessions.rs](backend/tests/ai_sessions.rs)
- [backend/tests/fixtures/mcp_resource_authz.sql](backend/tests/fixtures/mcp_resource_authz.sql)
- [backend/tests/mcp_header_var_refs.rs](backend/tests/mcp_header_var_refs.rs)
- [backend/tests/mcp_resource_authz.rs](backend/tests/mcp_resource_authz.rs)
- [backend/windmill-ai/src/utils.rs](backend/windmill-ai/src/utils.rs)
- [backend/windmill-api-embeddings/src/lib.rs](backend/windmill-api-embeddings/src/lib.rs)
- [backend/windmill-api-groups/src/granular_acls.rs](backend/windmill-api-groups/src/granular_acls.rs)
- [backend/windmill-api-groups/src/lib.rs](backend/windmill-api-groups/src/lib.rs)
- [backend/windmill-api-integration-tests/tests/ai_routes.rs](backend/windmill-api-integration-tests/tests/ai_routes.rs)
- [backend/windmill-api-integration-tests/tests/mcp_protocol_versions.rs](backend/windmill-api-integration-tests/tests/mcp_protocol_versions.rs)
- [backend/windmill-api-integration-tests/tests/resources.rs](backend/windmill-api-integration-tests/tests/resources.rs)
- [backend/windmill-api-settings/Cargo.toml](backend/windmill-api-settings/Cargo.toml)
- [backend/windmill-api-workspaces/src/ai_session_backups.rs](backend/windmill-api-workspaces/src/ai_session_backups.rs)
- [backend/windmill-api-workspaces/src/remote_deploy.rs](backend/windmill-api-workspaces/src/remote_deploy.rs)
- [backend/windmill-api/src/ai_sessions.rs](backend/windmill-api/src/ai_sessions.rs)
- [backend/windmill-api/src/folders.rs](backend/windmill-api/src/folders.rs)
- [backend/windmill-api/src/granular_acls.rs](backend/windmill-api/src/granular_acls.rs)
- [backend/windmill-api/src/groups.rs](backend/windmill-api/src/groups.rs)
- [backend/windmill-api/src/integration.rs](backend/windmill-api/src/integration.rs)
- [backend/windmill-api/src/mcp_tools.rs](backend/windmill-api/src/mcp_tools.rs)
- [backend/windmill-api/src/resources.rs](backend/windmill-api/src/resources.rs)
- [backend/windmill-api/src/variables.rs](backend/windmill-api/src/variables.rs)
- [backend/windmill-common/src/db.rs](backend/windmill-common/src/db.rs)
- [backend/windmill-common/src/min_version.rs](backend/windmill-common/src/min_version.rs)
- [backend/windmill-common/src/ssrf.rs](backend/windmill-common/src/ssrf.rs)
- [backend/windmill-common/src/variables.rs](backend/windmill-common/src/variables.rs)
- [backend/windmill-common/src/workspace_crypt.rs](backend/windmill-common/src/workspace_crypt.rs)
- [backend/windmill-mcp/Cargo.toml](backend/windmill-mcp/Cargo.toml)
- [backend/windmill-mcp/src/client/mod.rs](backend/windmill-mcp/src/client/mod.rs)
- [backend/windmill-mcp/src/client/redacting.rs](backend/windmill-mcp/src/client/redacting.rs)
- [backend/windmill-mcp/src/client_registration.rs](backend/windmill-mcp/src/client_registration.rs)
- [backend/windmill-mcp/src/lib.rs](backend/windmill-mcp/src/lib.rs)
- [backend/windmill-operator/Cargo.toml](backend/windmill-operator/Cargo.toml)
- [backend/windmill-store/src/resources.rs](backend/windmill-store/src/resources.rs)
- [backend/windmill-store/src/variables.rs](backend/windmill-store/src/variables.rs)
- [backend/windmill-worker/src/ai/utils.rs](backend/windmill-worker/src/ai/utils.rs)
- [docs/ai-session-backups.md](docs/ai-session-backups.md)
- [frontend/src/lib/cloud.ts](frontend/src/lib/cloud.ts)
- [frontend/src/lib/components/ApiConnectForm.svelte](frontend/src/lib/components/ApiConnectForm.svelte)
- [frontend/src/lib/components/FilterSearchbar.svelte](frontend/src/lib/components/FilterSearchbar.svelte)
- [frontend/src/lib/components/ResourceEditor.svelte](frontend/src/lib/components/ResourceEditor.svelte)
- [frontend/src/lib/components/ResourceEditorDrawer.svelte](frontend/src/lib/components/ResourceEditorDrawer.svelte)
- [frontend/src/lib/components/ResourceForm.svelte](frontend/src/lib/components/ResourceForm.svelte)
- [frontend/src/lib/components/TaggedTextInput.svelte](frontend/src/lib/components/TaggedTextInput.svelte)
- [frontend/src/lib/components/Toggle.svelte](frontend/src/lib/components/Toggle.svelte)
- [frontend/src/lib/components/VariableEditor.svelte](frontend/src/lib/components/VariableEditor.svelte)
- [frontend/src/lib/components/VariableForm.svelte](frontend/src/lib/components/VariableForm.svelte)
- [frontend/src/lib/components/copilot/TestAIKey.svelte](frontend/src/lib/components/copilot/TestAIKey.svelte)
- [frontend/src/lib/components/copilot/aiResourceProvider.ts](frontend/src/lib/components/copilot/aiResourceProvider.ts)
- [frontend/src/lib/components/resources/resourcesFilter.ts](frontend/src/lib/components/resources/resourcesFilter.ts)
- [frontend/src/lib/components/schedules/schedulesFilter.ts](frontend/src/lib/components/schedules/schedulesFilter.ts)
- [frontend/src/lib/components/sessions/sessionMirror.svelte.ts](frontend/src/lib/components/sessions/sessionMirror.svelte.ts)
- [frontend/src/lib/components/sessions/sessionMirror.test.ts](frontend/src/lib/components/sessions/sessionMirror.test.ts)
- [frontend/src/lib/components/sessions/sessionMirrorPlan.ts](frontend/src/lib/components/sessions/sessionMirrorPlan.ts)
- [frontend/src/lib/components/table/Cell.svelte](frontend/src/lib/components/table/Cell.svelte)
- [frontend/src/lib/components/table/Row.svelte](frontend/src/lib/components/table/Row.svelte)
- [frontend/src/lib/components/variables/variablesFilter.ts](frontend/src/lib/components/variables/variablesFilter.ts)
- [frontend/src/routes/(root)/(logged)/folders/+page.svelte](frontend/src/routes/(root)/(logged)/folders/+page.svelte)
- [frontend/src/routes/(root)/(logged)/groups/+page.svelte](frontend/src/routes/(root)/(logged)/groups/+page.svelte)
- [frontend/src/routes/(root)/(logged)/resources/+page.svelte](frontend/src/routes/(root)/(logged)/resources/+page.svelte)
- [frontend/src/routes/(root)/(logged)/user/(user)/onboarding/+page.svelte](frontend/src/routes/(root)/(logged)/user/(user)/onboarding/+page.svelte)
- [frontend/src/routes/(root)/(logged)/variables/+page.svelte](frontend/src/routes/(root)/(logged)/variables/+page.svelte)

</details>



## Purpose and Scope

This document covers the secret and resource management subsystem in Windmill, including the encryption architecture, database storage, interpolation syntax, and caching mechanisms. For workspace-level configuration settings, see [Workspace Management](#3.4). For user permission models, see [Multi-Tenancy and Workspaces](#2.2).

The system provides:
- Encrypted storage of sensitive values (variables marked as secrets)
- Resource configuration management with type schemas
- Interpolation syntax (`$var:`, `$res:`, `$jsonvar:`, `$encrypted:`) for referencing values
- SSRF protection mechanisms for outbound requests
- Workspace-scoped encryption keys with caching

Sources: `[backend/windmill-common/src/variables.rs:30-35]()`, `[backend/windmill-store/src/resources.rs:70-108]()`

---

## Core Concepts

### Variables vs Resources

**Variables** are key-value pairs stored in the `variable` table that can be marked as secrets (`is_secret = true`). They support:
- Plain text or encrypted values
- OAuth token storage with automatic refresh and expiration timestamps
- Path-based permissions and per-user drafts

**Resources** are structured configuration objects stored in the `resource` table with:
- JSON value conforming to a resource type schema
- Support for nested interpolation of other resources/variables
- Format extensions for file-based resources

Both entities follow path-based ownership models and extra permissions via `extra_perms` JSONB fields.

Sources: `[backend/windmill-store/src/resources.rs:164-175]()`, `[backend/windmill-common/src/variables.rs:145-162]()`

---

## Encryption Architecture

### Workspace Encryption Keys and AES-256

Each workspace can have an encryption key used alongside the `SECRET_SALT` environment variable to encrypt and decrypt sensitive values via AES-256 / MagicCrypt.

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
    WSKeyTable["workspace_key table"]
    SecretSalt["SECRET_SALT env var"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
    MagicCrypt["MagicCrypt256 cipher"]
    BuildCrypt["build_crypt()"]
    Encrypt["encrypt() / decrypt()"]
    end

    WSKeyTable -->|"key"| BuildCrypt
    SecretSalt -->|"env"| BuildCrypt
    BuildCrypt -->|"cipher instance"| MagicCrypt
    MagicCrypt --> Encrypt

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Diagram 1: Workspace Encryption Pipeline (Natural Language to Code Entity Mapping)*

**Key Functions**:
- `build_crypt()`: Defined in `[backend/windmill-common/src/workspace_crypt.rs]()` (referenced via `[backend/windmill-common/src/variables.rs:15-16]()`).
- `encrypt()` / `decrypt()`: Implemented via `WorkspaceCrypt` in `[backend/windmill-common/src/workspace_crypt.rs]()`.

Sources: `[backend/windmill-common/src/variables.rs:15-16]()`, `[backend/windmill-common/src/workspace_crypt.rs]()`

---

## Interpolation Syntax (`$var:`, `$res:`)

When job arguments contain string values starting with specific prefixes, the worker or API handler interpolates them dynamically.

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
    InputString["Job Argument JSON Text"]
    InterpolationMatcher["RE_RES_VAR Regex Matcher"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
    CheckFunc["arg_needs_interpolation()"]
    TransformFn["transform_json_value()"]
    VarAPI["get_value_internal()"]
    end

    InputString --> CheckFunc
    CheckFunc --> InterpolationMatcher
    InterpolationMatcher -->|"Matches $var:, $res:, $jsonvar:, $encrypted:"| TransformFn
    TransformFn --> VarAPI

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Diagram 2: Interpolation Parsing Architecture*

**Supported Prefixes**:
- `$var:`: Resolves a variable value by path.
- `$jsonvar:`: Resolves a variable value parsing it as JSON.
- `$res:`: Resolves a resource value by path.
- `$encrypted:`: Resolves an encrypted token or value.

Sources: `[backend/windmill-common/src/variables.rs:26-35]()`

---

## SSRF Protection

Outbound network calls, webhooks, and git remotes are protected against Server-Side Request Forgery (SSRF) by verifying destination IP addresses against private network ranges.

```mermaid
sequenceDiagram
    participant Caller as "GitRemoteCaller / Webhook"
    participant SSRF as "windmill_common::ssrf"
    participant Net as "is_private_ip()"
    
    Caller->>SSRF: check_remote_url(url)
    SSRF->>Net: Resolve hostname to IpAddr
    Net-->>SSRF: IpAddr
    SSRF->>SSRF: is_private_ip(ip)
    alt Private IP detected
        SSRF-->>Caller: Err(SSRFBlocked)
    else Public IP
        SSRF-->>Caller: Ok(())
    end
```
*Diagram 3: SSRF Verification Flow*

**Key Functions**:
- `is_private_ip()`: Defined in `[backend/windmill-common/src/ssrf.rs:21-23]()`.
- `private_git_host_allowed()`: Defined in `[backend/windmill-common/src/ssrf.rs:21-23]()`.

Sources: `[backend/windmill-common/src/ssrf.rs:21-23]()`, `[backend/windmill-store/src/resources.rs:21-23]`()

---

## Caching Mechanisms

Decrypted variables and evaluated resources are cached using thread-safe caching primitives (`quick_cache::sync::Cache` and custom DashMap structures) to minimize database roundtrips during workflow execution.

- Variable Caching: Managed via `cache_variable` and `get_cached_variable`.
- Resource Caching: Managed via `cache_resource` and `get_cached_resource`.

Sources: `[backend/windmill-common/src/variables.rs:19]`, `[backend/windmill-store/src/resources.rs:27]`

---

# Page: Scheduling System

# Scheduling System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/.sqlx/query-2756fab586489be33a3031fabfdc87be642091a2f8a6973d001e59be892a984d.json](backend/.sqlx/query-2756fab586489be33a3031fabfdc87be642091a2f8a6973d001e59be892a984d.json)
- [backend/windmill-api-integration-tests/tests/operator_manage_rights.rs](backend/windmill-api-integration-tests/tests/operator_manage_rights.rs)
- [backend/windmill-api-schedule/src/lib.rs](backend/windmill-api-schedule/src/lib.rs)
- [backend/windmill-api/src/drafts.rs](backend/windmill-api/src/drafts.rs)
- [backend/windmill-queue/src/schedule.rs](backend/windmill-queue/src/schedule.rs)
- [backend/windmill-queue/tests/schedule_push.rs](backend/windmill-queue/tests/schedule_push.rs)
- [backend/windmill-trigger/src/handler.rs](backend/windmill-trigger/src/handler.rs)
- [docs/operator-write-rights.md](docs/operator-write-rights.md)
- [frontend/src/lib/components/copilot/chat/global/sessionAccess.test.ts](frontend/src/lib/components/copilot/chat/global/sessionAccess.test.ts)
- [frontend/src/lib/components/copilot/chat/global/sessionAccess.ts](frontend/src/lib/components/copilot/chat/global/sessionAccess.ts)
- [frontend/src/lib/components/copilot/chat/global/sessionToolset.test.ts](frontend/src/lib/components/copilot/chat/global/sessionToolset.test.ts)
- [frontend/src/lib/components/copilot/chat/sessionCapabilities.ts](frontend/src/lib/components/copilot/chat/sessionCapabilities.ts)
- [frontend/src/lib/editRights.test.ts](frontend/src/lib/editRights.test.ts)
- [frontend/src/lib/editRights.ts](frontend/src/lib/editRights.ts)
- [frontend/src/routes/(root)/(logged)/amqp_triggers/+page.svelte](frontend/src/routes/(root)/(logged)/amqp_triggers/+page.svelte)
- [frontend/src/routes/(root)/(logged)/azure_triggers/+page.svelte](frontend/src/routes/(root)/(logged)/azure_triggers/+page.svelte)
- [frontend/src/routes/(root)/(logged)/email_triggers/+page.svelte](frontend/src/routes/(root)/(logged)/email_triggers/+page.svelte)
- [frontend/src/routes/(root)/(logged)/gcp_triggers/+page.svelte](frontend/src/routes/(root)/(logged)/gcp_triggers/+page.svelte)
- [frontend/src/routes/(root)/(logged)/kafka_triggers/+page.svelte](frontend/src/routes/(root)/(logged)/kafka_triggers/+page.svelte)
- [frontend/src/routes/(root)/(logged)/mqtt_triggers/+page.svelte](frontend/src/routes/(root)/(logged)/mqtt_triggers/+page.svelte)
- [frontend/src/routes/(root)/(logged)/nats_triggers/+page.svelte](frontend/src/routes/(root)/(logged)/nats_triggers/+page.svelte)
- [frontend/src/routes/(root)/(logged)/postgres_triggers/+page.svelte](frontend/src/routes/(root)/(logged)/postgres_triggers/+page.svelte)
- [frontend/src/routes/(root)/(logged)/routes/+page.svelte](frontend/src/routes/(root)/(logged)/routes/+page.svelte)
- [frontend/src/routes/(root)/(logged)/schedules/+page.svelte](frontend/src/routes/(root)/(logged)/schedules/+page.svelte)
- [frontend/src/routes/(root)/(logged)/sqs_triggers/+page.svelte](frontend/src/routes/(root)/(logged)/sqs_triggers/+page.svelte)
- [frontend/src/routes/(root)/(logged)/websocket_triggers/+page.svelte](frontend/src/routes/(root)/(logged)/websocket_triggers/+page.svelte)

</details>



The Scheduling System enables cron-based execution of scripts and flows in Windmill. Schedules define when and how frequently jobs should run, supporting standard cron expressions with timezone awareness, conditional execution through dynamic skip handlers, and comprehensive error, recovery, and success handlers.

For details on the job execution pipeline after a scheduled job is queued, see Job Execution Pipeline (#3.1). For error handling and resource configurations, see Secrets and Resource Management (#3.6).

---

## Overview

Windmill schedules trigger scripts or flows at specified times using cron expressions. The architecture involves:

1. **Schedule Definition (`windmill-api-schedule`)** - API endpoints for creating, updating, and managing schedules with cron syntax, arguments, and lifecycle handlers [backend/windmill-api-schedule/src/lib.rs:125-141]().
2. **Job Queuing (`windmill-queue`)** - Queue logic that calculates next execution times via `push_scheduled_job` and inserts items into the PostgreSQL database queue [backend/windmill-queue/src/schedule.rs:120-214]().
3. **Dynamic Execution Control** - Optional skip handlers (`dynamic_skip`) that conditionally prevent execution.
4. **Lifecycle Handlers** - Error, recovery, and success scripts triggered based on job outcomes.
5. **Management Interface** - SvelteKit frontend UI for enabling/disabling schedules and monitoring execution history [frontend/src/routes/(root)/(logged)/schedules/+page.svelte:1-5]().

**Sources:** [backend/windmill-api-schedule/src/lib.rs:125-141](), [backend/windmill-queue/src/schedule.rs:120-214](), [frontend/src/routes/(root)/(logged)/schedules/+page.svelte:1-5]()

---

## Schedule Definition & Data Model

The `Schedule` struct defines the complete configuration for a scheduled task stored in the database:

| Field | Type | Description |
|-------|------|-------------|
| `workspace_id` | String | Workspace identifier |
| `path` | String | Unique schedule path (e.g., `u/admin/daily_report`) |
| `schedule` | String | Cron expression defining execution times |
| `timezone` | String | IANA timezone (e.g., `America/New_York`) |
| `enabled` | bool | Whether schedule is active |
| `script_path` | String | Target script or flow path |
| `is_flow` | bool | `true` if scheduling a flow, `false` for script |
| `args` | Option<JSON> | Static arguments passed to script/flow |
| `on_failure` | Option<String> | Error handler script path |
| `on_recovery` | Option<String> | Recovery handler script path |
| `on_success` | Option<String> | Success handler script path |
| `dynamic_skip` | Option<String> | Skip handler script path |
| `retry` | Option<JSON> | Retry configuration |
| `paused_until` | Option<DateTime> | Temporary pause until specified time |
| `cron_version` | Option<String> | Cron parser version (`v1` or `v2`) |

**Sources:** [backend/windmill-queue/tests/schedule_push.rs:17-53]()

### Cron Expression Syntax & Timezone Handling

Schedules support two cron versions via `cron_version`:
- **v1**: Classic 5-field cron (`minute hour day month weekday`)
- **v2**: Extended 6-field cron with seconds (`second minute hour day month weekday`)

Expressions are parsed and validated using `ScheduleType::from_str()` in `windmill-queue` [backend/windmill-queue/src/schedule.rs:134-135](). Timezones are parsed using `chrono_tz::Tz::from_str()` [backend/windmill-queue/src/schedule.rs:137-138](), and execution times are computed in local time before converting to UTC for storage in `v2_job_queue` [backend/windmill-queue/src/schedule.rs:175-176]().

**Sources:** [backend/windmill-queue/src/schedule.rs:134-176]()

---

## Schedule Creation and Management Architecture

Diagram matching natural language operations to the exact Rust code entities in `windmill-api-schedule` and `windmill-queue`:

Diagram: Schedule Creation and Persistence Flow
```mermaid
graph TB
    subgraph "Natural Language Space"
        A["Client submits new schedule"] --> B["API validates cron & config"]
        B --> C["Database stores schedule record"]
        C --> D["Queue service computes next run"]
    end

    subgraph "Code Entity Space"
        A --> E["create_schedule() in backend/windmill-api-schedule/src/lib.rs"]
        E --> F["ScheduleType::from_str() & validate_dynamic_skip()"]
        F --> G["INSERT INTO schedule statement in PostgreSQL"]
        G --> H["push_scheduled_job() in backend/windmill-queue/src/schedule.rs"]
        H --> I["v2_job_queue & v2_job tables"]
    end

    style E fill:#f9f9f9
    style H fill:#f9f9f9
    style G fill:#f9f9f9
```
**Sources:** [backend/windmill-api-schedule/src/lib.rs:125-141](), [backend/windmill-queue/src/schedule.rs:120-214]()

---

## Job Queuing and Execution Cycle

When a schedule is enabled or a scheduled job completes, `push_scheduled_job` calculates the next execution timestamp and inserts the job into the queue [backend/windmill-queue/src/schedule.rs:120-214]().

Diagram: Queue Calculation and Insertion Cycle
```mermaid
graph TB
    subgraph "Natural Language Space"
        SL["Trigger schedule evaluation"] --> PT["Parse timezone and cron"]
        PT --> NT["Calculate next execution time"]
        NT --> DQ["Check duplicate in queue"]
        DQ --> IQ["Insert job into queue"]
    end

    subgraph "Code Entity Space"
        SL --> J1["push_scheduled_job() in backend/windmill-queue/src/schedule.rs"]
        PT --> J2["chrono_tz::Tz::from_str()"]
        NT --> J3["sched.find_next(&starting_from)"]
        DQ --> J4["SELECT EXISTS (...) FROM v2_job_queue"]
        IQ --> J5["INSERT INTO v2_job / v2_job_queue"]
    end

    style J1 fill:#f9f9f9
    style J3 fill:#f9f9f9
    style J5 fill:#f9f9f9
```
**Sources:** [backend/windmill-queue/src/schedule.rs:120-214]()

### Duplicate Prevention

To prevent race conditions where multiple workers queue the same scheduled run, the system verifies uniqueness using a lateral join check against `v2_job_queue` and `v2_job` filtering by `trigger_kind = 'schedule'`, `trigger = schedule.path`, and the specific `scheduled_for` timestamp [backend/windmill-queue/src/schedule.rs:177-192]().

**Sources:** [backend/windmill-queue/src/schedule.rs:177-192]()

---

## Dynamic Skip Handlers

Dynamic skip handlers allow conditional execution of schedules. If `dynamic_skip` is configured, a script executes prior to the main job. If the script does not return `true`, execution is skipped [backend/windmill-queue/src/schedule.rs:232-285](). 

Skip handlers are validated upon schedule creation or update via `validate_dynamic_skip` to ensure the target script exists and is active [backend/windmill-api-schedule/src/lib.rs:132-159]().

**Sources:** [backend/windmill-api-schedule/src/lib.rs:132-159](), [backend/windmill-queue/src/schedule.rs:232-285]()

---

## API Endpoints and Frontend Integration

### Backend Routes

The schedule service is exposed via two main routers in `windmill-api-schedule`:
- **Workspaced Routes (`workspaced_service`)**: `/list`, `/list_with_jobs`, `/get/{*path}`, `/create`, `/update/{*path}`, `/delete/{*path}`, `/setenabled/{*path}`, `/setdefaulthandler` [backend/windmill-api-schedule/src/lib.rs:125-136]()
- **Global Routes (`global_service`)**: `/preview` [backend/windmill-api-schedule/src/lib.rs:139-141]()

**Sources:** [backend/windmill-api-schedule/src/lib.rs:125-141]()

### Frontend Interface

The frontend management console is located at `frontend/src/routes/(root)/(logged)/schedules/+page.svelte` [frontend/src/routes/(root)/(logged)/schedules/+page.svelte:1-5](), which loads the `SchedulesList` component to manage schedules, view run histories, toggle activation states, and configure parameters.

**Sources:** [frontend/src/routes/(root)/(logged)/schedules/+page.svelte:1-5]()

---

# Page: Triggers Subsystem

# Triggers Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/windmill-api/src/args.rs](backend/windmill-api/src/args.rs)
- [backend/windmill-api/src/capture.rs](backend/windmill-api/src/capture.rs)
- [frontend/src/lib/components/triggers/azure/AzureTriggerEditorInner.svelte](frontend/src/lib/components/triggers/azure/AzureTriggerEditorInner.svelte)
- [frontend/src/lib/components/triggers/email/EmailTriggerEditorInner.svelte](frontend/src/lib/components/triggers/email/EmailTriggerEditorInner.svelte)
- [frontend/src/lib/components/triggers/gcp/GcpTriggerEditorInner.svelte](frontend/src/lib/components/triggers/gcp/GcpTriggerEditorInner.svelte)
- [frontend/src/lib/components/triggers/http/RouteEditorInner.svelte](frontend/src/lib/components/triggers/http/RouteEditorInner.svelte)
- [frontend/src/lib/components/triggers/kafka/KafkaTriggerEditorInner.svelte](frontend/src/lib/components/triggers/kafka/KafkaTriggerEditorInner.svelte)
- [frontend/src/lib/components/triggers/mqtt/MqttTriggerEditorInner.svelte](frontend/src/lib/components/triggers/mqtt/MqttTriggerEditorInner.svelte)
- [frontend/src/lib/components/triggers/nats/NatsTriggerEditorInner.svelte](frontend/src/lib/components/triggers/nats/NatsTriggerEditorInner.svelte)
- [frontend/src/lib/components/triggers/postgres/PostgresTriggerEditorInner.svelte](frontend/src/lib/components/triggers/postgres/PostgresTriggerEditorInner.svelte)
- [frontend/src/lib/components/triggers/schedules/ScheduleEditorInner.svelte](frontend/src/lib/components/triggers/schedules/ScheduleEditorInner.svelte)
- [frontend/src/lib/components/triggers/sqs/SqsTriggerEditorInner.svelte](frontend/src/lib/components/triggers/sqs/SqsTriggerEditorInner.svelte)
- [frontend/src/lib/components/triggers/websocket/WebsocketTriggerEditorInner.svelte](frontend/src/lib/components/triggers/websocket/WebsocketTriggerEditorInner.svelte)
- [frontend/src/routes/(root)/(logged)/amqp_triggers/+page.svelte](frontend/src/routes/(root)/(logged)/amqp_triggers/+page.svelte)
- [frontend/src/routes/(root)/(logged)/azure_triggers/+page.svelte](frontend/src/routes/(root)/(logged)/azure_triggers/+page.svelte)
- [frontend/src/routes/(root)/(logged)/email_triggers/+page.svelte](frontend/src/routes/(root)/(logged)/email_triggers/+page.svelte)
- [frontend/src/routes/(root)/(logged)/gcp_triggers/+page.svelte](frontend/src/routes/(root)/(logged)/gcp_triggers/+page.svelte)
- [frontend/src/routes/(root)/(logged)/kafka_triggers/+page.svelte](frontend/src/routes/(root)/(logged)/kafka_triggers/+page.svelte)
- [frontend/src/routes/(root)/(logged)/mqtt_triggers/+page.svelte](frontend/src/routes/(root)/(logged)/mqtt_triggers/+page.svelte)
- [frontend/src/routes/(root)/(logged)/nats_triggers/+page.svelte](frontend/src/routes/(root)/(logged)/nats_triggers/+page.svelte)
- [frontend/src/routes/(root)/(logged)/postgres_triggers/+page.svelte](frontend/src/routes/(root)/(logged)/postgres_triggers/+page.svelte)
- [frontend/src/routes/(root)/(logged)/routes/+page.svelte](frontend/src/routes/(root)/(logged)/routes/+page.svelte)
- [frontend/src/routes/(root)/(logged)/schedules/+page.svelte](frontend/src/routes/(root)/(logged)/schedules/+page.svelte)
- [frontend/src/routes/(root)/(logged)/sqs_triggers/+page.svelte](frontend/src/routes/(root)/(logged)/sqs_triggers/+page.svelte)
- [frontend/src/routes/(root)/(logged)/websocket_triggers/+page.svelte](frontend/src/routes/(root)/(logged)/websocket_triggers/+page.svelte)

</details>



This document covers section 3.8 of the Windmill codebase wiki, detailing the architecture, implementation, data flow, and editor user interfaces for Windmill's native triggers subsystem.

---

## Purpose and Scope

The Triggers Subsystem in Windmill allows external events, message brokers, protocols, and time-based schedules to autonomously enqueue jobs or execute flows and scripts. The subsystem consists of:
1. Native trigger implementations in Rust (supporting HTTP routes, WebSockets, Apache Kafka, NATS, MQTT, AWS SQS, Google Cloud Platform Pub/Sub, Azure Event Grid/Service Bus, AMQP, Email/SMTP, and PostgreSQL Change Data Capture via logical replication).
2. A shared trigger ingestion handler and routing subsystem (`backend/windmill-api/src/capture.rs`, `backend/windmill-api/src/args.rs`) that normalizes incoming payloads, manages authentication/signatures, and queues execution tasks.
3. Capture mode functionality for live payload inspection during configuration.
4. SvelteKit-based editor user interfaces (`frontend/src/lib/components/triggers/`) providing rich configuration drawers, state synchronization, and dry-run testing capabilities.

---

## Native Trigger Crates & Protocols

Windmill implements multiple native trigger protocols inside the backend services (`windmill-api`). Each trigger type maps incoming external messages or protocol requests to a target `Script` or `Flow` runnable (`RunnableKind`, `RunnableFormat`).

### Supported Trigger Protocol Matrix

| Trigger Kind | Transport/Protocol | Implementation Files | Key Configuration Parameters |
| :--- | :--- | :--- | :--- |
| **HTTP Routes** | HTTP / HTTPS / SSE / Webhooks | `backend/windmill-api/src/capture.rs` | `route_path`, `http_method`, `raw_string`, `wrap_body`, `authentication_method` |
| **WebSockets** | WebSocket Connection | `frontend/src/lib/components/triggers/websocket/WebsocketTriggerEditorInner.svelte` | `url`, `initial_messages`, `heartbeat_enabled`, `filters` |
| **Kafka** | Apache Kafka Consumer | `frontend/src/lib/components/triggers/kafka/KafkaTriggerEditorInner.svelte` | `kafkaResourcePath`, `topics`, `group_id`, `auto_commit` |
| **NATS** | NATS / JetStream | `frontend/src/lib/components/triggers/nats/NatsTriggerEditorInner.svelte` | `natsResourcePath`, `subjects`, `use_jetstream`, `stream_name` |
| **MQTT** | MQTT v3.1.1 / v5 | `frontend/src/lib/components/triggers/mqtt/MqttTriggerEditorInner.svelte` | `mqtt_resource_path`, `subscribe_topics`, `client_version`, `client_id` |
| **AWS SQS** | AWS Simple Queue Service | `frontend/src/lib/components/triggers/sqs/` | `queue_url`, `aws_resource_path`, `message_attributes` |
| **GCP Pub/Sub** | Google Cloud Pub/Sub | `backend/windmill-api/src/capture.rs` | `topic_id`, `subscription_id`, `use_default_credentials`, `delivery_type` |
| **Azure Event Grid / Service Bus** | Azure Messaging | `backend/windmill-api/src/capture.rs` | `azure_resource_path`, `azure_mode`, `topic_name`, `subscription_name` |
| **AMQP** | AMQP 0.9.1 (RabbitMQ) | `backend/windmill-api/src/capture.rs` | `AmqpOptions`, `ExchangeConfig` |
| **Email (SMTP)** | Inbound Email Processing | `backend/windmill-api/src/capture.rs` | `local_part`, email parsing rules |
| **PostgreSQL CDC** | Logical Replication / Slots | `backend/windmill-api/src/capture.rs` | `postgres_resource_path`, `publication_name`, `replication_slot_name`, `relations` |

Sources: `backend/windmill-api/src/capture.rs`, `backend/windmill-api/src/args.rs`, `frontend/src/lib/components/triggers/http/RouteEditorInner.svelte`

---

## Shared Trigger Handler & Data Flow

Incoming webhooks and message pushes are routed via unauthed or authed Axum routers defined in `backend/windmill-api/src/capture.rs`. The shared trigger ingestion pipeline parses raw bodies, handles multipart file uploads (storing files in workspace S3 object stores when the `parquet` feature is enabled), normalizes metadata, and pushes jobs onto the queue.

### Trigger Ingestion Architecture

```mermaid
graph TD
    subgraph ExternalClients ["External Clients & Brokers"]
        ExtHTTP["HTTP / Webhook / SSE"]
        ExtGCP["GCP / Azure / SQS Push"]
        ExtKafka["Kafka / NATS / MQTT / PG CDC"]
    end

    subgraph WindmillAPIServer ["Windmill API Server (backend/windmill-api)"]
        Router["workspaced_unauthed_service (capture.rs)"]
        WebhookHandler["webhook_payload / http_payload"]
        ArgsParser["RawWebhookArgs & Multipart Processor (args.rs)"]
        ObjectStore["workspace_object_store (S3)"]
    end

    subgraph JobQueue ["Job Processing Subsystem"]
        Queue["windmill-queue / PostgreSQL DB"]
        Worker["windmill-worker Executors"]
    end

    ExtHTTP -->|Post/Head| Router
    ExtGCP -->|Post / Push JWT| Router
    ExtKafka -->|Poll / Consume| Router
    
    Router --> WebhookHandler
    WebhookHandler --> ArgsParser
    
    ArgsParser -->|Files / Multipart| ObjectStore
    ArgsParser -->|Enqueue Payload| Queue
    Queue --> Worker

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    classDef system fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class ExternalClients,WindmillAPIServer,JobQueue system;
```

Sources: `backend/windmill-api/src/capture.rs`, `backend/windmill-api/src/args.rs`

---

## Payload Parsing and Multipart Processing

When HTTP triggers receive payloads containing file uploads (`multipart/form-data`), `RawWebhookArgs::process_multipart` handles stream parsing, temporary file generation, S3 storage integration, and field collapsing [backend/windmill-api/src/args.rs:114-191]().

```mermaid
sequenceDiagram
    participant Client as "HTTP Client"
    participant Capture as "capture.rs / args.rs"
    participant S3 as "workspace_object_store"
    participant Queue as "windmill-queue"

    Client->>Capture: POST multipart/form-data request
    Capture->>Capture: Read fields via multipart.next_field()
    alt Field is File
        Capture->>S3: upload_file_internal (S3 Object Store)
        S3-->>Capture: File metadata & storage reference
    else Field is Text
        Capture->>Capture: Store as string value
    end
    Capture->>Capture: collapse_multipart_fields() [args.rs:86]
    Capture->>Queue: PushArgsOwned to database queue
    Queue-->>Client: 200 OK / Job Enqueued Response
```

Sources: `backend/windmill-api/src/args.rs`, `backend/windmill-api/src/capture.rs`

---

## Capture Mode

Capture mode enables developers to inspect raw incoming payloads in real-time while configuring or debugging a trigger. 

1. **Config Ping & Capture Listing**: The API server exposes endpoints under `workspaced_service()` (`/ping_config/{trigger_kind}/{runnable_kind}/{*path}`, `/list/{runnable_kind}/{*path}`, and `/{id}`) to record incoming events without necessarily executing the target script [backend/windmill-api/src/capture.rs:95-110]().
2. **Recent Captures Storage**: Captured payloads are retained in transient database tables (capped by `KEEP_LAST` limits) [backend/windmill-api/src/capture.rs:93](), allowing the frontend editor UIs to display payload schemas, headers, and test execution results.

Sources: `backend/windmill-api/src/capture.rs`

---

## Editor User Interfaces

Windmill provides Svelte-based drawer editors for each trigger type. These editors support live schema validation, error handler configuration (Slack, email, webhooks), retry policies, draft synchronization (`useTriggerDraftSync`), and acting user permission checks.

### Trigger Editor Component Hierarchy

```mermaid
graph TD
    TriggerList["TriggerList.svelte (Route / Trigger Management)"] --> EditorRouter["Trigger Editor Dispatcher"]
    
    EditorRouter --> HTTP["RouteEditorInner.svelte (HTTP / Webhooks)"]
    EditorRouter --> Schedule["ScheduleEditorInner.svelte (Cron Schedules)"]
    EditorRouter --> WS["WebsocketTriggerEditorInner.svelte (WebSockets)"]
    EditorRouter --> Kafka["KafkaTriggerEditorInner.svelte (Kafka)"]
    EditorRouter --> Nats["NatsTriggerEditorInner.svelte (NATS)"]
    EditorRouter --> Mqtt["MqttTriggerEditorInner.svelte (MQTT)"]
    EditorRouter --> Gcp["GcpTriggerEditorInner.svelte (GCP Pub/Sub)"]
    EditorRouter --> Postgres["PostgresTriggerEditorInner.svelte (Postgres CDC)"]

    HTTP --> SharedOptions["TriggerRetriesAndErrorHandler.svelte / TriggerAdvancedBadges.svelte"]
    Schedule --> SharedOptions
    WS --> SharedOptions
    Kafka --> SharedOptions
    Nats --> SharedOptions
    Mqtt --> SharedOptions
    Gcp --> SharedOptions
    Postgres --> SharedOptions

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    classTriggerList,EditorRouter,HTTP,Schedule,WS,Kafka,Nats,Mqtt,Gcp,Postgres,SharedOptions default;
```

### Key Editor Features:
- **State Synchronization (`useTriggerDraftSync`)**: Automatically synchronizes local draft modifications with backend workspace storage for protocols like NATS, MQTT, and WebSockets [frontend/src/lib/components/triggers/nats/NatsTriggerEditorInner.svelte:148-156](), [frontend/src/lib/components/triggers/mqtt/MqttTriggerEditorInner.svelte:152-160]().
- **Permission Enforcement**: Dynamically evaluates user capabilities (`editRights.canEditItem`) based on workspace scoping and acting user roles [frontend/src/lib/components/triggers/schedules/ScheduleEditorInner.svelte:55-143](), [frontend/src/lib/components/triggers/http/RouteEditorInner.svelte:79-159]().
- **Error Handling & Retries**: Configures failure thresholds, recovery handlers, and exponential backoff parameters directly within the trigger configuration drawers.

Sources: 
- `frontend/src/lib/components/triggers/schedules/ScheduleEditorInner.svelte`
- `frontend/src/lib/components/triggers/http/RouteEditorInner.svelte`
- `frontend/src/lib/components/triggers/gcp/GcpTriggerEditorInner.svelte`
- `frontend/src/lib/components/triggers/postgres/PostgresTriggerEditorInner.svelte`
- `frontend/src/lib/components/triggers/websocket/WebsocketTriggerEditorInner.svelte`
- `frontend/src/lib/components/triggers/kafka/KafkaTriggerEditorInner.svelte`
- `frontend/src/lib/components/triggers/nats/NatsTriggerEditorInner.svelte`
- `frontend/src/lib/components/triggers/mqtt/MqttTriggerEditorInner.svelte`

---

# Page: Assets, Pipelines and Data Lake

# Assets, Pipelines and Data Lake

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/parsers/windmill-parser/src/asset_parser.rs](backend/parsers/windmill-parser/src/asset_parser.rs)
- [backend/parsers/windmill-parser/src/sql_materialize.rs](backend/parsers/windmill-parser/src/sql_materialize.rs)
- [backend/parsers/windmill-parser/tests/fixtures/pipeline_annotations.json](backend/parsers/windmill-parser/tests/fixtures/pipeline_annotations.json)
- [backend/parsers/windmill-parser/tests/pipeline_annotations_parity.rs](backend/parsers/windmill-parser/tests/pipeline_annotations_parity.rs)
- [backend/tests/folder_default_permissioned_as.rs](backend/tests/folder_default_permissioned_as.rs)
- [backend/tests/object_storage_test_ssrf.rs](backend/tests/object_storage_test_ssrf.rs)
- [backend/windmill-api-assets/src/lib.rs](backend/windmill-api-assets/src/lib.rs)
- [backend/windmill-api-flows/src/flows.rs](backend/windmill-api-flows/src/flows.rs)
- [backend/windmill-api-scripts/src/scripts.rs](backend/windmill-api-scripts/src/scripts.rs)
- [backend/windmill-api-settings/src/log_cleanup.rs](backend/windmill-api-settings/src/log_cleanup.rs)
- [backend/windmill-api/src/job_helpers_oss.rs](backend/windmill-api/src/job_helpers_oss.rs)
- [backend/windmill-common/src/assets.rs](backend/windmill-common/src/assets.rs)
- [backend/windmill-common/src/folders.rs](backend/windmill-common/src/folders.rs)
- [docs/ducklake-materialization.md](docs/ducklake-materialization.md)
- [docs/pipelines-vs-dbt.md](docs/pipelines-vs-dbt.md)
- [frontend/src/lib/components/GitRepoResourcePicker.svelte](frontend/src/lib/components/GitRepoResourcePicker.svelte)
- [frontend/src/lib/components/GitRepoViewer.svelte](frontend/src/lib/components/GitRepoViewer.svelte)
- [frontend/src/lib/components/ObjectStoreConfigSettings.svelte](frontend/src/lib/components/ObjectStoreConfigSettings.svelte)
- [frontend/src/lib/components/S3FilePicker.svelte](frontend/src/lib/components/S3FilePicker.svelte)
- [frontend/src/lib/components/S3FilePickerInner.svelte](frontend/src/lib/components/S3FilePickerInner.svelte)
- [frontend/src/lib/components/S3FilePreview.svelte](frontend/src/lib/components/S3FilePreview.svelte)
- [frontend/src/lib/components/TestConnection.svelte](frontend/src/lib/components/TestConnection.svelte)
- [frontend/src/lib/components/assets/AssetGraph/AssetGraphCanvas.svelte](frontend/src/lib/components/assets/AssetGraph/AssetGraphCanvas.svelte)
- [frontend/src/lib/components/assets/AssetGraph/AssetGraphDetailsPane.svelte](frontend/src/lib/components/assets/AssetGraph/AssetGraphDetailsPane.svelte)
- [frontend/src/lib/components/assets/AssetGraph/AssetGraphEdge.svelte](frontend/src/lib/components/assets/AssetGraph/AssetGraphEdge.svelte)
- [frontend/src/lib/components/assets/AssetGraph/AssetNode.svelte](frontend/src/lib/components/assets/AssetGraph/AssetNode.svelte)
- [frontend/src/lib/components/assets/AssetGraph/PipelineGraphEditor.svelte](frontend/src/lib/components/assets/AssetGraph/PipelineGraphEditor.svelte)
- [frontend/src/lib/components/assets/AssetGraph/RunnableNode.svelte](frontend/src/lib/components/assets/AssetGraph/RunnableNode.svelte)
- [frontend/src/lib/components/assets/AssetGraph/TriggerNode.svelte](frontend/src/lib/components/assets/AssetGraph/TriggerNode.svelte)
- [frontend/src/lib/components/assets/AssetGraph/cascadeRun.ts](frontend/src/lib/components/assets/AssetGraph/cascadeRun.ts)
- [frontend/src/lib/components/assets/AssetGraph/parsePipelineAnnotations.parity.test.ts](frontend/src/lib/components/assets/AssetGraph/parsePipelineAnnotations.parity.test.ts)
- [frontend/src/lib/components/assets/AssetGraph/parsePipelineAnnotations.test.ts](frontend/src/lib/components/assets/AssetGraph/parsePipelineAnnotations.test.ts)
- [frontend/src/lib/components/assets/AssetGraph/parsePipelineAnnotations.ts](frontend/src/lib/components/assets/AssetGraph/parsePipelineAnnotations.ts)
- [frontend/src/lib/components/assets/AssetGraph/pipelineTemplates.test.ts](frontend/src/lib/components/assets/AssetGraph/pipelineTemplates.test.ts)
- [frontend/src/lib/components/assets/AssetGraph/pipelineTemplates.ts](frontend/src/lib/components/assets/AssetGraph/pipelineTemplates.ts)
- [frontend/src/lib/components/assets/AssetGraph/resolveGraph.test.ts](frontend/src/lib/components/assets/AssetGraph/resolveGraph.test.ts)
- [frontend/src/lib/components/assets/AssetGraph/resolveGraph.ts](frontend/src/lib/components/assets/AssetGraph/resolveGraph.ts)
- [frontend/src/lib/components/assets/AssetGraph/types.ts](frontend/src/lib/components/assets/AssetGraph/types.ts)
- [frontend/src/lib/components/dbTableFilters.ts](frontend/src/lib/components/dbTableFilters.ts)
- [frontend/src/lib/components/s3TableOps.test.ts](frontend/src/lib/components/s3TableOps.test.ts)
- [frontend/src/lib/components/s3TableOps.ts](frontend/src/lib/components/s3TableOps.ts)
- [frontend/src/routes/(root)/(logged)/pipeline/[folder]/+page.svelte](frontend/src/routes/(root)/(logged)/pipeline/[folder]/+page.svelte)

</details>



This page covers the technical architecture of Windmill's asset graph, pipeline annotation and template engine, Ducklake-native materialization, datatables, and object storage (S3) integration including fork storage isolation.

---

## 1. Asset Graph and Lineage Engine

Windmill models data assets (such as Ducklake tables, Datatables, S3 parquet files, generic object storage files, and external dbt/warehouse relations) as nodes within a directed acyclic graph (DAG). The asset graph engine connects script producers and consumers through explicit asset paths and implicit trigger directives parsed directly from script source comments.

The frontend graph canvas is implemented in `frontend/src/lib/components/assets/AssetGraph/AssetGraphCanvas.svelte`, which leverages `@xyflow/svelte` to render asset nodes, runnable script/flow nodes, and native triggers [`frontend/src/lib/components/assets/AssetGraph/AssetGraphCanvas.svelte:6-14`].

```mermaid
graph TD
    subgraph Natural Language Space
        NL1["Pipeline Script Comments"] -->|Parsed by| NS1["Asset Parser Engine"]
        NL2["Asset Lineage View"] -->|Rendered in| NS2["Frontend Canvas"]
    end
    subgraph Code Entity Space
        NS1 --> A["backend/parsers/windmill-parser/src/asset_parser.rs"]
        A --> B["ParseAssetsOutput"]
        B --> C["AssetKind"]
        C --> D["frontend/src/lib/components/assets/AssetGraph/AssetGraphCanvas.svelte"]
        E["frontend/src/routes/(root)/(logged)/pipeline/[folder]/+page.svelte"] -->|Manages state via| D
    end
    
    style A fill:#none,stroke:#000,stroke-width:1px
    style B fill:#none,stroke:#000,stroke-width:1px
    style C fill:#none,stroke:#000,stroke-width:1px
    style D fill:#none,stroke:#000,stroke-width:1px
    style E fill:#none,stroke:#000,stroke-width:1px
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for the Asset Graph Engine.*

Sources: `frontend/src/lib/components/assets/AssetGraph/AssetGraphCanvas.svelte:1-72`, `backend/parsers/windmill-parser/src/asset_parser.rs:40-48`

---

## 2. Pipeline Annotations and Templates

Pipeline scripts in Windmill are decorated with comment annotations that declare asset dependencies, triggers, schedules, partitioning, retention, and materialization strategies. These annotations are parsed by language-specific parser crates and exposed uniformly in `ParseAssetsOutput` [`backend/parsers/windmill-parser/src/asset_parser.rs:61-135`].

### Key Annotation Spec Structures
* **`// pipeline`**: Marks a script for folder-level pipeline membership [`backend/parsers/windmill-parser/src/asset_parser.rs:65-72`].
* **`// on <kind> ...` / `// schedule`**: Declares trigger specs and execution DAG edges [`backend/parsers/windmill-parser/src/asset_parser.rs:73-78`].
* **`// partitioned <kind>`**: Declares partitioned output usage utilizing the `{PARTITION_TOKEN}` substitution token [`backend/parsers/windmill-parser/src/asset_parser.rs:12-14, 79-84`].
* **`// materialize [manual] <asset> [append] [key=<col>]`**: Specifies managed table materialization targets and write strategies [`backend/parsers/windmill-parser/src/asset_parser.rs:119-122`].
* **`// data_test <kind> ...`**: Defines automated data quality checks run against materialized outputs [`backend/parsers/windmill-parser/src/asset_parser.rs:123-127`].

The frontend template generator (`frontend/src/lib/components/assets/AssetGraph/pipelineTemplates.ts`) provides scaffolding functions like `autoOutputAsset` to generate initial script bodies and matching target paths across various output kinds (`datatable`, `ducklake`, `s3_parquet`, `materialize`) [`frontend/src/lib/components/assets/AssetGraph/pipelineTemplates.ts:168-189`].

Sources: `backend/parsers/windmill-parser/src/asset_parser.rs:1-135`, `frontend/src/lib/components/assets/AssetGraph/pipelineTemplates.ts:1-189`

---

## 3. Ducklake Materialization and Datatables

Windmill leverages DuckLake as a lakehouse substrate, combining ACID multi-statement transactions, snapshot versioning, physical partitioning, and schema evolution directly on object storage [`docs/ducklake-materialization.md:1-27`].

### Materialization Strategies
1. **Managed Replace (Default)**: Executes a managed write where Windmill generates the underlying DDL around a trailing `SELECT` statement, captures snapshots, and tracks asset lineage [`docs/ducklake-materialization.md:50, 59-60`].
2. **Managed Upsert (`key=<col>`)**: Implements SCD Type 1 merges by reconciling incoming records against target primary keys [`docs/ducklake-materialization.md:51, 65-68`].
3. **Append-Only (`append`)**: Forces insert-only stream appending [`docs/ducklake-materialization.md:52`].
4. **SCD Type 2 History (`key=<col> history`)**: Automatically tracks temporal dimension changes via `valid_from`, `valid_to`, and `is_current` columns managed within a single transaction [`docs/ducklake-materialization.md:53, 77-88`].

Postgres-backed typed **Datatables** provide transactional relational tables stored natively within the Windmill metadata database or associated workspace schemas for fast operational querying.

Sources: `docs/ducklake-materialization.md:1-111`

---

## 4. Object Storage (S3) Integration and Fork Storage Isolation

Object storage integrations (such as AWS S3, Azure Blob Storage, Google Cloud Storage, and S3-compatible endpoints) are managed via `ObjectStoreConfigSettings.svelte` and backend API helpers.

```mermaid
graph TD
    subgraph Natural Language Space
        NL3["User Configures S3 Bucket"] -->|Tested via| NS3["Test Connection UI"]
        NL4["File Picker UI"] -->|Browses Objects| NS4["S3 File Browser"]
    end
    subgraph Code Entity Space
        NS3 --> A2["frontend/src/lib/components/ObjectStoreConfigSettings.svelte"]
        A2 --> B2["SettingService.testObjectStorageConfig"]
        NS4 --> C2["frontend/src/lib/components/S3FilePicker.svelte"]
        C2 --> D2["frontend/src/lib/components/S3FilePickerInner.svelte"]
        D2 --> E2["backend/windmill-api/src/job_helpers_oss.rs"]
    end
    
    style A2 fill:#none,stroke:#000,stroke-width:1px
    style B2 fill:#none,stroke:#000,stroke-width:1px
    style C2 fill:#none,stroke:#000,stroke-width:1px
    style D2 fill:#none,stroke:#000,stroke-width:1px
    style E2 fill:#none,stroke:#000,stroke-width:1px
```
*Diagram 2: Object Storage Architecture linking UI components to backend service definitions.*

### Fork Storage Isolation
To support multi-tenancy and workspace forks safely, object storage access uses workspace-scoped prefixes and isolated resource bindings. Workspaces and their associated development forks inherit or override object store storage options (via `storage` parameters and secondary storage configurations), ensuring that data artifacts, Parquet lake files, and temporary execution outputs remain strictly isolated between parent workspaces and their child development forks [`frontend/src/lib/components/S3FilePicker.svelte:18-33, 75-79`].

Sources: `frontend/src/lib/components/ObjectStoreConfigSettings.svelte:1-40`, `frontend/src/lib/components/S3FilePicker.svelte:1-80`, `backend/windmill-api/src/job_helpers_oss.rs:35-62`

---

# Page: Observability: Audit Logs, Alerts and Telemetry

# Observability: Audit Logs, Alerts and Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/tests/app_guest_execution_mode.rs](backend/tests/app_guest_execution_mode.rs)
- [backend/tests/bun_jobs.rs](backend/tests/bun_jobs.rs)
- [backend/tests/flow_engine_parity.rs](backend/tests/flow_engine_parity.rs)
- [backend/tests/job_payload.rs](backend/tests/job_payload.rs)
- [backend/tests/object_storage_test_ssrf.rs](backend/tests/object_storage_test_ssrf.rs)
- [backend/tests/otel.rs](backend/tests/otel.rs)
- [backend/tests/python_jobs.rs](backend/tests/python_jobs.rs)
- [backend/windmill-api-settings/src/log_cleanup.rs](backend/windmill-api-settings/src/log_cleanup.rs)
- [backend/windmill-common/src/otel_oss.rs](backend/windmill-common/src/otel_oss.rs)
- [backend/windmill-test-utils/src/lib.rs](backend/windmill-test-utils/src/lib.rs)
- [backend/windmill-types/src/flow_status.rs](backend/windmill-types/src/flow_status.rs)
- [backend/windmill-types/src/jobs.rs](backend/windmill-types/src/jobs.rs)
- [backend/windmill-worker/loader_builder.bun.js](backend/windmill-worker/loader_builder.bun.js)
- [backend/windmill-worker/src/resource_metrics.rs](backend/windmill-worker/src/resource_metrics.rs)
- [frontend/src/lib/cancelable-promise-utils.ts](frontend/src/lib/cancelable-promise-utils.ts)
- [frontend/src/lib/components/ObjectStoreConfigSettings.svelte](frontend/src/lib/components/ObjectStoreConfigSettings.svelte)
- [frontend/src/lib/components/TestConnection.svelte](frontend/src/lib/components/TestConnection.svelte)
- [frontend/src/lib/components/auditLogs/AuditLogDetails.svelte](frontend/src/lib/components/auditLogs/AuditLogDetails.svelte)
- [frontend/src/lib/components/auditLogs/AuditLogsFilters.svelte](frontend/src/lib/components/auditLogs/AuditLogsFilters.svelte)
- [frontend/src/lib/components/auditLogs/AuditLogsTable.svelte](frontend/src/lib/components/auditLogs/AuditLogsTable.svelte)
- [frontend/src/lib/components/auditLogs/AuditLogsTimeline.svelte](frontend/src/lib/components/auditLogs/AuditLogsTimeline.svelte)
- [frontend/src/lib/components/auditLogs/useAuditLogsLoader.svelte.ts](frontend/src/lib/components/auditLogs/useAuditLogsLoader.svelte.ts)
- [frontend/src/routes/(root)/(logged)/audit_logs/+page.svelte](frontend/src/routes/(root)/(logged)/audit_logs/+page.svelte)

</details>



The observability subsystem in Windmill provides comprehensive visibility into instance activity, job execution pipelines, resource mutations, security events, and system health. This page documents the architecture and implementation of audit logging, OpenTelemetry (OTel) metrics and tracing, and automated log cleanup routines across the backend Rust crates and SvelteKit frontend application.

---

## 1. Audit Logging Subsystem

Windmill records administrative actions, user authentication events, resource modifications, and job lifecycle changes into an audit log trail. These logs support security compliance, forensic investigation, and usage analytics.

### Frontend Audit Log Interface and Filtering
The audit logging UI is anchored by `frontend/src/routes/(root)/(logged)/audit_logs/+page.svelte` [frontend/src/routes/(root)/(logged)/audit_logs/+page.svelte:1-129](), which coordinates state with `AuditLogsFilters.svelte` [frontend/src/lib/components/auditLogs/AuditLogsFilters.svelte:1-199]() and `AuditLogsTable.svelte` [frontend/src/lib/components/auditLogs/AuditLogsTable.svelte:1-125](). 

The system tracks a fine-grained catalog of operations across multiple domains:
- **Jobs**: `jobs.run`, `jobs.run.script`, `jobs.run.flow`, `jobs.cancel`, `jobs.force_cancel`, `jobs.delete`, etc. [frontend/src/lib/components/auditLogs/AuditLogsFilters.svelte:140-157]()
- **Resources & Resource Types**: `resources.create`, `resources.update`, `resources.delete`, `resource_types.create`, etc. [frontend/src/lib/components/auditLogs/AuditLogsFilters.svelte:160-165]()
- **Schedules & Variables**: `schedule.create`, `schedule.edit`, `variables.create`, `variables.update`, etc. [frontend/src/lib/components/auditLogs/AuditLogsFilters.svelte:166-197]()
- **Users & Authentication**: `users.create`, `users.login`, `users.login_failure`, `users.token.create`, `oauth.login`, etc. [frontend/src/lib/components/auditLogs/AuditLogsFilters.svelte:174-194]()

### Data Flow: Audit Log Inspection
```mermaid
graph TD
    UI["AuditLogsFilters.svelte"] -->|QueryParams| Router["goto() / URLSearchParams"]
    Router -->|Fetch Request| SvelteLoader["useAuditLogsLoader.svelte.ts"]
    SvelteLoader -->|API Call| AuditService["AuditService.listAuditLogs"]
    AuditService -->|PostgreSQL Query| DB[(PostgreSQL Database)]
    DB -->|AuditLog[]| AuditTable["AuditLogsTable.svelte"]
    AuditTable -->|Virtual List Render| VirtualList["@tutorlatin/svelte-tiny-virtual-list"]
```
*Sources: `frontend/src/lib/components/auditLogs/AuditLogsFilters.svelte` [frontend/src/lib/components/auditLogs/AuditLogsFilters.svelte:1-199]*, `frontend/src/lib/components/auditLogs/AuditLogsTable.svelte` [frontend/src/lib/components/auditLogs/AuditLogsTable.svelte:1-125]*, `frontend/src/routes/(root)/(logged)/audit_logs/+page.svelte` [frontend/src/routes/(root)/(logged)/audit_logs/+page.svelte:1-129]*

---

## 2. OpenTelemetry (OTel) Tracing and Metrics

Windmill integrates with OpenTelemetry to export distributed traces and metrics to external APM and telemetry backends. The telemetry layer is organized around conditional compilation features (`otel` and `enterprise`), providing robust stubs in open-source mode and full Sdk providers in enterprise configurations.

### Tracing and Metrics Architecture
The core telemetry logic resides in `backend/windmill-common/src/otel_oss.rs` [backend/windmill-common/src/otel_oss.rs:1-180]() and is thoroughly validated via end-to-end tests in `backend/tests/otel.rs` [backend/tests/otel.rs:1-179]().

```mermaid
graph TD
    Execution["Job Execution / Worker"] -->|Record Metric| MetricStubs["otel_oss.rs / otel_ee.rs"]
    MetricStubs -->|SdkMeterProvider| MeterProvider["opentelemetry_sdk::metrics::SdkMeterProvider"]
    MeterProvider -->|PeriodicReader| MetricExporter["InMemoryMetricExporter / OTLP"]
    
    Execution -->|Trace Span| Tracer["SdkTracerProvider"]
    Tracer -->|SimpleSpanProcessor| SpanExporter["InMemorySpanExporter / OTLP"]
```
*Sources: `backend/windmill-common/src/otel_oss.rs` [backend/windmill-common/src/otel_oss.rs:1-180]*, `backend/tests/otel.rs` [backend/tests/otel.rs:1-179]*

### Metric Instrumentation Categories
The OpenTelemetry instrumentation layer records counters, gauges, and histograms across several subsystem domains:
- **Queue Metrics**: Queue push/delete/pull counts (`otel_incr_queue_push_count`, `otel_incr_queue_delete_count`), queue depths (`otel_set_queue_count`), and delay tracking (`otel_set_queue_delay`) [backend/windmill-common/src/otel_oss.rs:89-112]().
- **Worker Execution**: Execution counts (`otel_incr_worker_execution_count`), failure rates (`otel_incr_worker_execution_failed`), and duration histograms (`otel_record_worker_execution_duration`) [backend/windmill-common/src/otel_oss.rs:117-130]().
- **System Health & Resource Usage**: Database connection pool stats (`otel_set_db_pool`), DB latency checks (`otel_set_health_db_latency`), worker memory consumption (`otel_set_worker_memory`), and CPU utilization tracking (`otel_add_worker_cpu`) [backend/windmill-common/src/otel_oss.rs:131-168]().

*Sources: `backend/windmill-common/src/otel_oss.rs` [backend/windmill-common/src/otel_oss.rs:1-180]*

---

## 3. Critical Alerts and Log Cleanup

Log cleanup and storage retention policies prevent unbounded growth of object storage buckets and PostgreSQL job run history. 

### Object Storage and Log Cleanup Workflow
The cleanup subsystem is managed via `ObjectStoreConfigSettings.svelte` [frontend/src/lib/components/ObjectStoreConfigSettings.svelte:146-211]() on the frontend, interacting with `SettingService.runLogCleanup()` and `SettingService.getLogCleanupStatus()` on the backend API server (`backend/windmill-api-settings/src/log_cleanup.rs`).

```mermaid
graph TD
    UI["ObjectStoreConfigSettings.svelte"] -->|Call runLogCleanup| SettingService["SettingService.runLogCleanup"]
    SettingService -->|Spawn Cleanup Job| LogCleanup["backend/windmill-api-settings/src/log_cleanup.rs"]
    LogCleanup -->|Scan Service & Jobs| DB[(PostgreSQL)]
    LogCleanup -->|Prune Expired Objects| S3[(S3 / Object Storage)]
    UI -->|Poll getLogCleanupStatus| Status["CleanupStatus State"]
```
*Sources: `frontend/src/lib/components/ObjectStoreConfigSettings.svelte` [frontend/src/lib/components/ObjectStoreConfigSettings.svelte:146-211]*

The `CleanupStatus` payload tracks real-time progress across deletion phases:
```typescript
type CleanupStatus = {
    running: boolean
    started_at: string
    finished_at?: string | null
    phase: string
    total_service: number
    processed_service: number
    total_jobs: number
    processed_jobs: number
    s3_deleted: number
    s3_not_found?: number
    orphans_scanned: number
    orphans_deleted: number
    errors: number
    last_error?: string | null
}
```
*Sources: `frontend/src/lib/components/ObjectStoreConfigSettings.svelte` [frontend/src/lib/components/ObjectStoreConfigSettings.svelte:146-161]*

---

# Page: Frontend Application

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/.sqlx/query-769074e9bebb76bbfc83aa92269f1acc1cdef2fc394c3f0cafe40518604d727f.json](backend/.sqlx/query-769074e9bebb76bbfc83aa92269f1acc1cdef2fc394c3f0cafe40518604d727f.json)
- [backend/.sqlx/query-9724f8493bba07ffd480c71d65be1b3f5b18fde66d33f33c7c3136452c20d4eb.json](backend/.sqlx/query-9724f8493bba07ffd480c71d65be1b3f5b18fde66d33f33c7c3136452c20d4eb.json)
- [backend/.sqlx/query-cb26dc8e09c0525963c3d9d316e6cf0437c4efcdeae45fba0f240fc1175bf003.json](backend/.sqlx/query-cb26dc8e09c0525963c3d9d316e6cf0437c4efcdeae45fba0f240fc1175bf003.json)
- [backend/.sqlx/query-d61e8523269a26051079b0ee837bf33c1ce2e063aaf80fd155dbbbf99eb2fab3.json](backend/.sqlx/query-d61e8523269a26051079b0ee837bf33c1ce2e063aaf80fd155dbbbf99eb2fab3.json)
- [backend/.sqlx/query-ef57c1622cc57e4485ffe086dd55f62df8b7f510b4c478818ff8ab1a11d7d5ea.json](backend/.sqlx/query-ef57c1622cc57e4485ffe086dd55f62df8b7f510b4c478818ff8ab1a11d7d5ea.json)
- [backend/.sqlx/query-f47cafb6e9a6ec58ccafb06cf5e806e3fe749119214863b9111b58fff0bb9583.json](backend/.sqlx/query-f47cafb6e9a6ec58ccafb06cf5e806e3fe749119214863b9111b58fff0bb9583.json)
- [backend/.sqlx/query-f58e4b99894ae1f68cffbfe8b1fede29fa418a9ca9fda02cc10dec639f042d21.json](backend/.sqlx/query-f58e4b99894ae1f68cffbfe8b1fede29fa418a9ca9fda02cc10dec639f042d21.json)
- [backend/migrations/20260228000000_v2_job_completed_failure_index.down.sql](backend/migrations/20260228000000_v2_job_completed_failure_index.down.sql)
- [backend/migrations/20260228000000_v2_job_completed_failure_index.up.sql](backend/migrations/20260228000000_v2_job_completed_failure_index.up.sql)
- [backend/windmill-api-inputs/src/lib.rs](backend/windmill-api-inputs/src/lib.rs)
- [backend/windmill-api-integration-tests/tests/concurrency_groups.rs](backend/windmill-api-integration-tests/tests/concurrency_groups.rs)
- [backend/windmill-api-integration-tests/tests/inputs.rs](backend/windmill-api-integration-tests/tests/inputs.rs)
- [backend/windmill-api-jobs/src/concurrency_groups.rs](backend/windmill-api-jobs/src/concurrency_groups.rs)
- [backend/windmill-api-jobs/src/query.rs](backend/windmill-api-jobs/src/query.rs)
- [backend/windmill-api-jobs/src/types.rs](backend/windmill-api-jobs/src/types.rs)
- [backend/windmill-common/tests/billing_workspace.rs](backend/windmill-common/tests/billing_workspace.rs)
- [frontend/src/lib/components/BatchLoadProgress.svelte](frontend/src/lib/components/BatchLoadProgress.svelte)
- [frontend/src/lib/components/ConcurrentJobsChart.svelte](frontend/src/lib/components/ConcurrentJobsChart.svelte)
- [frontend/src/lib/components/JobStatus.svelte](frontend/src/lib/components/JobStatus.svelte)
- [frontend/src/lib/components/LightweightResourcePicker.svelte](frontend/src/lib/components/LightweightResourcePicker.svelte)
- [frontend/src/lib/components/RunChart.svelte](frontend/src/lib/components/RunChart.svelte)
- [frontend/src/lib/components/RunsPage.svelte](frontend/src/lib/components/RunsPage.svelte)
- [frontend/src/lib/components/apps/components/display/AppChartJsV2.svelte](frontend/src/lib/components/apps/components/display/AppChartJsV2.svelte)
- [frontend/src/lib/components/apps/components/display/AppRecomputeAll.svelte](frontend/src/lib/components/apps/components/display/AppRecomputeAll.svelte)
- [frontend/src/lib/components/apps/components/display/charts/AppAgCharts.svelte](frontend/src/lib/components/apps/components/display/charts/AppAgCharts.svelte)
- [frontend/src/lib/components/apps/components/display/table/AppAggridInfiniteTableEe.svelte](frontend/src/lib/components/apps/components/display/table/AppAggridInfiniteTableEe.svelte)
- [frontend/src/lib/components/apps/components/display/table/AppAggridTableEe.svelte](frontend/src/lib/components/apps/components/display/table/AppAggridTableEe.svelte)
- [frontend/src/lib/components/apps/components/display/table/SyncColumnDefs.svelte](frontend/src/lib/components/apps/components/display/table/SyncColumnDefs.svelte)
- [frontend/src/lib/components/apps/components/inputs/AppCheckbox.svelte](frontend/src/lib/components/apps/components/inputs/AppCheckbox.svelte)
- [frontend/src/lib/components/apps/components/inputs/AppSelectStep.svelte](frontend/src/lib/components/apps/components/inputs/AppSelectStep.svelte)
- [frontend/src/lib/components/apps/components/inputs/AppUserResource.svelte](frontend/src/lib/components/apps/components/inputs/AppUserResource.svelte)
- [frontend/src/lib/components/apps/editor/componentsPanel/ComponentList.svelte](frontend/src/lib/components/apps/editor/componentsPanel/ComponentList.svelte)
- [frontend/src/lib/components/apps/editor/contextPanel/DebugPanel.svelte](frontend/src/lib/components/apps/editor/contextPanel/DebugPanel.svelte)
- [frontend/src/lib/components/apps/editor/settingsPanel/ComponentPanelDataSource.svelte](frontend/src/lib/components/apps/editor/settingsPanel/ComponentPanelDataSource.svelte)
- [frontend/src/lib/components/apps/editor/settingsPanel/EventHandlers.svelte](frontend/src/lib/components/apps/editor/settingsPanel/EventHandlers.svelte)
- [frontend/src/lib/components/apps/editor/settingsPanel/GridAgChartsLicenseKe.svelte](frontend/src/lib/components/apps/editor/settingsPanel/GridAgChartsLicenseKe.svelte)
- [frontend/src/lib/components/apps/editor/settingsPanel/inputEditor/EvalV2InputEditor.svelte](frontend/src/lib/components/apps/editor/settingsPanel/inputEditor/EvalV2InputEditor.svelte)
- [frontend/src/lib/components/chartjs-wrappers/timeTicks.test.ts](frontend/src/lib/components/chartjs-wrappers/timeTicks.test.ts)
- [frontend/src/lib/components/chartjs-wrappers/timeTicks.ts](frontend/src/lib/components/chartjs-wrappers/timeTicks.ts)
- [frontend/src/lib/components/copilot/chat/AiChatLayout.svelte](frontend/src/lib/components/copilot/chat/AiChatLayout.svelte)
- [frontend/src/lib/components/copilot/chat/global/gate.ts](frontend/src/lib/components/copilot/chat/global/gate.ts)
- [frontend/src/lib/components/runs/BatchReRunOptionsPane.svelte](frontend/src/lib/components/runs/BatchReRunOptionsPane.svelte)
- [frontend/src/lib/components/runs/JobDetailFieldConfig.ts](frontend/src/lib/components/runs/JobDetailFieldConfig.ts)
- [frontend/src/lib/components/runs/JobDetailHeader.svelte](frontend/src/lib/components/runs/JobDetailHeader.svelte)
- [frontend/src/lib/components/runs/JobRunsPreview.svelte](frontend/src/lib/components/runs/JobRunsPreview.svelte)
- [frontend/src/lib/components/runs/JobStatusIcon.svelte](frontend/src/lib/components/runs/JobStatusIcon.svelte)
- [frontend/src/lib/components/runs/RunRow.svelte](frontend/src/lib/components/runs/RunRow.svelte)
- [frontend/src/lib/components/runs/RunsTable.svelte](frontend/src/lib/components/runs/RunsTable.svelte)
- [frontend/src/lib/components/runs/jobsWindowScan.test.ts](frontend/src/lib/components/runs/jobsWindowScan.test.ts)
- [frontend/src/lib/components/runs/jobsWindowScan.ts](frontend/src/lib/components/runs/jobsWindowScan.ts)
- [frontend/src/lib/components/runs/rerunResolution.svelte.ts](frontend/src/lib/components/runs/rerunResolution.svelte.ts)
- [frontend/src/lib/components/runs/runsFilter.ts](frontend/src/lib/components/runs/runsFilter.ts)
- [frontend/src/lib/components/runs/useJobsLoader.svelte.ts](frontend/src/lib/components/runs/useJobsLoader.svelte.ts)
- [frontend/src/lib/components/sessions/PageListView.svelte](frontend/src/lib/components/sessions/PageListView.svelte)
- [frontend/src/lib/components/sessions/SessionsBetaBanner.svelte](frontend/src/lib/components/sessions/SessionsBetaBanner.svelte)
- [frontend/src/lib/components/settings/PremiumInfo.svelte](frontend/src/lib/components/settings/PremiumInfo.svelte)
- [frontend/src/lib/components/sidebar/MenuButton.svelte](frontend/src/lib/components/sidebar/MenuButton.svelte)
- [frontend/src/lib/components/sidebar/MenuLink.svelte](frontend/src/lib/components/sidebar/MenuLink.svelte)
- [frontend/src/lib/components/sidebar/SidebarContent.svelte](frontend/src/lib/components/sidebar/SidebarContent.svelte)
- [frontend/src/lib/components/sidebar/SidebarUsage.svelte](frontend/src/lib/components/sidebar/SidebarUsage.svelte)
- [frontend/src/lib/components/sidebar/UserMenu.svelte](frontend/src/lib/components/sidebar/UserMenu.svelte)
- [frontend/src/lib/components/sidebar/WorkspaceMenu.svelte](frontend/src/lib/components/sidebar/WorkspaceMenu.svelte)
- [frontend/src/lib/components/sidebar/changelogs.ts](frontend/src/lib/components/sidebar/changelogs.ts)
- [frontend/src/lib/components/splitPanes/AnimatedPane.svelte](frontend/src/lib/components/splitPanes/AnimatedPane.svelte)
- [frontend/src/lib/components/wizards/AgChartWizard.svelte](frontend/src/lib/components/wizards/AgChartWizard.svelte)
- [frontend/src/lib/components/wizards/AgGridWizard.svelte](frontend/src/lib/components/wizards/AgGridWizard.svelte)
- [frontend/src/lib/components/wizards/ChartJSWizard.svelte](frontend/src/lib/components/wizards/ChartJSWizard.svelte)
- [frontend/src/lib/components/wizards/DBExplorerWizard.svelte](frontend/src/lib/components/wizards/DBExplorerWizard.svelte)
- [frontend/src/lib/components/wizards/PlotlyWizard.svelte](frontend/src/lib/components/wizards/PlotlyWizard.svelte)
- [frontend/src/lib/navigation.test.ts](frontend/src/lib/navigation.test.ts)
- [frontend/src/lib/navigation.ts](frontend/src/lib/navigation.ts)
- [frontend/src/lib/stores.ts](frontend/src/lib/stores.ts)
- [frontend/src/lib/svelte5UtilsKit.svelte.ts](frontend/src/lib/svelte5UtilsKit.svelte.ts)
- [frontend/src/lib/utils.test.ts](frontend/src/lib/utils.test.ts)
- [frontend/src/lib/utils.ts](frontend/src/lib/utils.ts)
- [frontend/src/routes/(root)/(logged)/+layout.svelte](frontend/src/routes/(root)/(logged)/+layout.svelte)
- [frontend/src/routes/(root)/(logged)/apps/add/+page.svelte](frontend/src/routes/(root)/(logged)/apps/add/+page.svelte)
- [frontend/src/routes/(root)/(logged)/global_drafts/+page.svelte](frontend/src/routes/(root)/(logged)/global_drafts/+page.svelte)
- [frontend/src/routes/(root)/(logged)/runs/[...path]/+page.svelte](frontend/src/routes/(root)/(logged)/runs/[...path]/+page.svelte)

</details>



## Purpose and Scope

The Frontend Application is Windmill’s web-based user interface, implemented as a SvelteKit application utilizing Svelte 5 runes and modern reactive patterns [frontend/src/routes/(root)/(logged)/+layout.svelte:1-154](). It provides a comprehensive, IDE-like workspace environment for authoring scripts, orchestrating flows, building low-code applications, managing workspace resources, and monitoring execution logs and jobs.

As a parent overview page, this document outlines the high-level architecture, routing structure, layout management, and state handling. For detailed technical specifications on specific subsystems, refer to the following child pages:
- [Script and Flow Builders](#4.1)
- [App Editor](#4.2)
- [Schema and Forms System](#4.3)
- [Job Results and Visualization](#4.4)
- [Design System and Shared UI](#4.5)
- [Settings and Admin UI](#4.6)

Sources: [frontend/src/routes/(root)/(logged)/+layout.svelte:1-154](), [frontend/package.json:1-25]()

---

## Architecture and Routing Structure

The frontend leverages SvelteKit’s file-based routing mechanism inside the `frontend/src/routes/` directory. Authenticated workspaces and core tools operate primarily under the logged-in layout group `(root)/(logged)/`, which provides global context, session management, and persistent chrome [frontend/src/routes/(root)/(logged)/+layout.svelte:1-154]().

Title: Frontend Routing and Layout Architecture

```mermaid
graph TB
    subgraph "SvelteKit Routes"
        ROOT["src/routes/(root)/(logged)/+layout.svelte"]
        RUNSROUTE["src/routes/(root)/(logged)/runs/[...path]/+page.svelte"]
        APPSEG["App / Script / Flow Editor Routes"]
    end

    subgraph "Navigation and Layout"
        SIDEBAR["SidebarContent.svelte"]
        WORKSPACE_MENU["WorkspaceMenu.svelte"]
        NAV_PAGES["navPages.ts"]
    end

    subgraph "Core UI Components"
        RUNS_PAGE["RunsPage.svelte"]
        RUNS_TABLE["RunsTable.svelte"]
        RUN_ROW["RunRow.svelte"]
    end

    ROOT --> SIDEBAR
    SIDEBAR --> WORKSPACE_MENU
    SIDEBAR --> NAV_PAGES
    ROOT --> RUNSROUTE
    RUNSROUTE --> RUNS_PAGE
    RUNS_PAGE --> RUNS_TABLE
    RUNS_TABLE --> RUN_ROW
```

The top-level logged-in layout (`frontend/src/routes/(root)/(logged)/+layout.svelte`) initializes global state resources, usage counters, enterprise licensing flags, and session persistence [frontend/src/routes/(root)/(logged)/+layout.svelte:141-154](). The application sidebar (`frontend/src/lib/components/sidebar/SidebarContent.svelte`) renders navigation items defined in workspace route registries and coordinates native trigger menus [frontend/src/lib/components/sidebar/SidebarContent.svelte:77-100]().

Sources: [frontend/src/routes/(root)/(logged)/+layout.svelte:1-154](), [frontend/src/lib/components/sidebar/SidebarContent.svelte:77-100](), [frontend/src/routes/(root)/(logged)/runs/[...path]/+page.svelte:1-12]()

---

## State Management and Stores

Global state and reactive synchronization across components are handled via Svelte stores defined in `frontend/src/lib/stores.ts` combined with Svelte 5 runes (`$state`, `$derived`, `$effect`) [frontend/src/lib/stores.ts:1-150]().

Title: Store and Reactivity Data Flow

```mermaid
graph LR
    subgraph "Persistence Layer"
        STORAGE["sessionStorage / localStorage"]
    end

    subgraph "Global Svelte Stores"
        WS_STORE["workspaceStore<br/>frontend/src/lib/stores.ts"]
        USER_STORE["userStore<br/>frontend/src/lib/stores.ts"]
        LICENSE["enterpriseLicense<br/>frontend/src/lib/stores.ts"]
    end

    subgraph "Layout and Navigation"
        LAYOUT["+layout.svelte"]
        SIDEBAR["SidebarContent.svelte"]
    end

    STORAGE --> WS_STORE
    WS_STORE --> LAYOUT
    USER_STORE --> LAYOUT
    LICENSE --> SIDEBAR
    LAYOUT --> SIDEBAR
```

Key reactive stores include:
- `workspaceStore`: Tracks the active workspace identifier and persists selection to session or local storage [frontend/src/lib/stores.ts:56-90]().
- `userStore`: Manages authenticated user details, roles (`is_admin`, `is_super_admin`), group permissions, and workspace memberships [frontend/src/lib/stores.ts:19-41,87]().
- `enterpriseLicense`: Evaluates enterprise feature entitlements and triggers whitelabel name resolution [frontend/src/lib/stores.ts:73-79]().

Sources: [frontend/src/lib/stores.ts:1-150](), [frontend/src/routes/(root)/(logged)/+layout.svelte:34-58]()

---

## Component Organization and Subsystems

The frontend codebase is partitioned into feature-focused component modules under `frontend/src/lib/components/`. Below is a high-level overview of the major subsystems. For deep dives, follow the linked child pages.

### Script and Flow Builders
For creating and editing code-based scripts and visual graphs. 
- For details, see [Script and Flow Builders](#4.1).
- Cites component wrappers such as `frontend/src/lib/components/ScriptBuilder.svelte` and `frontend/src/lib/components/FlowBuilder.svelte`.

### App Editor
For visual low-code application design using grid layouts and component palettes.
- For details, see [App Editor](#4.2).

### Schema and Forms System
For dynamic argument rendering, validation, type narrowing, and resource picking.
- For details, see [Schema and Forms System](#4.3).

### Job Results and Visualization
For job monitoring, log streaming, and run timeline inspection. The runs view is structured around `RunsPage.svelte`, `RunsTable.svelte`, and `RunRow.svelte` [frontend/src/lib/components/RunsPage.svelte:1-79](), [frontend/src/lib/components/runs/RunsTable.svelte:1-62](), [frontend/src/lib/components/runs/RunRow.svelte:1-53]().
- For details, see [Job Results and Visualization](#4.4).

### Design System and Shared UI
For Tailwind design tokens, primitive components (Buttons, Modals, Drawers, Selects), and breadcrumbs.
- For details, see [Design System and Shared UI](#4.5).

### Settings and Admin UI
For instance-level configurations, superadmin controls, user workspace settings, billing info (e.g., `PremiumInfo.svelte`), and git sync options [frontend/src/lib/components/settings/PremiumInfo.svelte:1-90]().
- For details, see [Settings and Admin UI](#4.6).

Sources: [frontend/src/lib/components/RunsPage.svelte:1-79](), [frontend/src/lib/components/runs/RunsTable.svelte:1-62](), [frontend/src/lib/components/runs/RunRow.svelte:1-53](), [frontend/src/lib/components/settings/PremiumInfo.svelte:1-90]()

---

# Page: Script and Flow Builders

# Script and Flow Builders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/bundle_graphql_worker.sh](frontend/bundle_graphql_worker.sh)
- [frontend/src/lib/assets/tokens/githubDark.json](frontend/src/lib/assets/tokens/githubDark.json)
- [frontend/src/lib/components/Dev.svelte](frontend/src/lib/components/Dev.svelte)
- [frontend/src/lib/components/DiffEditor.svelte](frontend/src/lib/components/DiffEditor.svelte)
- [frontend/src/lib/components/Editor.svelte](frontend/src/lib/components/Editor.svelte)
- [frontend/src/lib/components/EditorBar.svelte](frontend/src/lib/components/EditorBar.svelte)
- [frontend/src/lib/components/EditorTheme.svelte](frontend/src/lib/components/EditorTheme.svelte)
- [frontend/src/lib/components/FlowBuilder.svelte](frontend/src/lib/components/FlowBuilder.svelte)
- [frontend/src/lib/components/FlowGraphViewerStepHeader.svelte](frontend/src/lib/components/FlowGraphViewerStepHeader.svelte)
- [frontend/src/lib/components/FlowPreviewContent.svelte](frontend/src/lib/components/FlowPreviewContent.svelte)
- [frontend/src/lib/components/GraphqlSchemaViewer.svelte](frontend/src/lib/components/GraphqlSchemaViewer.svelte)
- [frontend/src/lib/components/ScriptBuilder.svelte](frontend/src/lib/components/ScriptBuilder.svelte)
- [frontend/src/lib/components/ScriptEditor.svelte](frontend/src/lib/components/ScriptEditor.svelte)
- [frontend/src/lib/components/SimpleEditor.svelte](frontend/src/lib/components/SimpleEditor.svelte)
- [frontend/src/lib/components/TemplateEditor.svelte](frontend/src/lib/components/TemplateEditor.svelte)
- [frontend/src/lib/components/apps/editor/AppEditorHeader.svelte](frontend/src/lib/components/apps/editor/AppEditorHeader.svelte)
- [frontend/src/lib/components/apps/editor/settingsPanel/mainInput/WorkspaceFlowList.svelte](frontend/src/lib/components/apps/editor/settingsPanel/mainInput/WorkspaceFlowList.svelte)
- [frontend/src/lib/components/apps/editor/settingsPanel/mainInput/WorkspaceScriptList.svelte](frontend/src/lib/components/apps/editor/settingsPanel/mainInput/WorkspaceScriptList.svelte)
- [frontend/src/lib/components/common/table/AppRow.svelte](frontend/src/lib/components/common/table/AppRow.svelte)
- [frontend/src/lib/components/common/table/FlowRow.svelte](frontend/src/lib/components/common/table/FlowRow.svelte)
- [frontend/src/lib/components/common/table/RawAppRow.svelte](frontend/src/lib/components/common/table/RawAppRow.svelte)
- [frontend/src/lib/components/common/table/Row.svelte](frontend/src/lib/components/common/table/Row.svelte)
- [frontend/src/lib/components/common/table/ScriptRow.svelte](frontend/src/lib/components/common/table/ScriptRow.svelte)
- [frontend/src/lib/components/copilot/AIFormAssistant.svelte](frontend/src/lib/components/copilot/AIFormAssistant.svelte)
- [frontend/src/lib/components/copilot/AIFormSettings.svelte](frontend/src/lib/components/copilot/AIFormSettings.svelte)
- [frontend/src/lib/components/copilot/MetadataGen.svelte](frontend/src/lib/components/copilot/MetadataGen.svelte)
- [frontend/src/lib/components/custom_ui.ts](frontend/src/lib/components/custom_ui.ts)
- [frontend/src/lib/components/flows/FlowEditor.svelte](frontend/src/lib/components/flows/FlowEditor.svelte)
- [frontend/src/lib/components/flows/common/FlowCard.svelte](frontend/src/lib/components/flows/common/FlowCard.svelte)
- [frontend/src/lib/components/flows/common/FlowCardHeader.svelte](frontend/src/lib/components/flows/common/FlowCardHeader.svelte)
- [frontend/src/lib/components/flows/content/AgentToolWrapper.svelte](frontend/src/lib/components/flows/content/AgentToolWrapper.svelte)
- [frontend/src/lib/components/flows/content/FlowEditorPanel.svelte](frontend/src/lib/components/flows/content/FlowEditorPanel.svelte)
- [frontend/src/lib/components/flows/content/FlowInput.svelte](frontend/src/lib/components/flows/content/FlowInput.svelte)
- [frontend/src/lib/components/flows/content/FlowInputs.svelte](frontend/src/lib/components/flows/content/FlowInputs.svelte)
- [frontend/src/lib/components/flows/content/FlowInputsFlow.svelte](frontend/src/lib/components/flows/content/FlowInputsFlow.svelte)
- [frontend/src/lib/components/flows/content/FlowInputsQuick.svelte](frontend/src/lib/components/flows/content/FlowInputsQuick.svelte)
- [frontend/src/lib/components/flows/content/FlowModuleComponent.svelte](frontend/src/lib/components/flows/content/FlowModuleComponent.svelte)
- [frontend/src/lib/components/flows/content/FlowModuleHeader.svelte](frontend/src/lib/components/flows/content/FlowModuleHeader.svelte)
- [frontend/src/lib/components/flows/content/FlowModuleWrapper.svelte](frontend/src/lib/components/flows/content/FlowModuleWrapper.svelte)
- [frontend/src/lib/components/flows/content/FlowSettings.svelte](frontend/src/lib/components/flows/content/FlowSettings.svelte)
- [frontend/src/lib/components/flows/flowStateUtils.svelte.ts](frontend/src/lib/components/flows/flowStateUtils.svelte.ts)
- [frontend/src/lib/components/flows/map/InsertModuleInner.svelte](frontend/src/lib/components/flows/map/InsertModuleInner.svelte)
- [frontend/src/lib/components/flows/pickers/FlowScriptPicker.svelte](frontend/src/lib/components/flows/pickers/FlowScriptPicker.svelte)
- [frontend/src/lib/components/flows/pickers/FlowScriptPickerQuick.svelte](frontend/src/lib/components/flows/pickers/FlowScriptPickerQuick.svelte)
- [frontend/src/lib/components/flows/pickers/PickHubScript.svelte](frontend/src/lib/components/flows/pickers/PickHubScript.svelte)
- [frontend/src/lib/components/flows/pickers/PickHubScriptQuick.svelte](frontend/src/lib/components/flows/pickers/PickHubScriptQuick.svelte)
- [frontend/src/lib/components/flows/pickers/TopLevelNode.svelte](frontend/src/lib/components/flows/pickers/TopLevelNode.svelte)
- [frontend/src/lib/components/flows/pickers/WorkspaceScriptPicker.svelte](frontend/src/lib/components/flows/pickers/WorkspaceScriptPicker.svelte)
- [frontend/src/lib/components/flows/pickers/WorkspaceScriptPickerQuick.svelte](frontend/src/lib/components/flows/pickers/WorkspaceScriptPickerQuick.svelte)
- [frontend/src/lib/components/flows/types.ts](frontend/src/lib/components/flows/types.ts)
- [frontend/src/lib/components/graph/GroupModuleIcons.svelte](frontend/src/lib/components/graph/GroupModuleIcons.svelte)
- [frontend/src/lib/components/home/Item.svelte](frontend/src/lib/components/home/Item.svelte)
- [frontend/src/lib/components/home/bulkActions.test.ts](frontend/src/lib/components/home/bulkActions.test.ts)
- [frontend/src/lib/components/home/bulkActions.ts](frontend/src/lib/components/home/bulkActions.ts)
- [frontend/src/lib/components/home/homeSelection.svelte.ts](frontend/src/lib/components/home/homeSelection.svelte.ts)
- [frontend/src/lib/components/home/homeSelection.test.ts](frontend/src/lib/components/home/homeSelection.test.ts)
- [frontend/src/lib/components/raw_apps/RawAppEditorHeader.svelte](frontend/src/lib/components/raw_apps/RawAppEditorHeader.svelte)
- [frontend/src/lib/components/vscode.ts](frontend/src/lib/components/vscode.ts)
- [frontend/src/lib/darkModeVariant.ts](frontend/src/lib/darkModeVariant.ts)
- [frontend/src/lib/editorUtils.ts](frontend/src/lib/editorUtils.ts)
- [frontend/src/lib/monaco_workers/graphql.worker.bundle.js](frontend/src/lib/monaco_workers/graphql.worker.bundle.js)
- [frontend/src/lib/script_helpers.test.ts](frontend/src/lib/script_helpers.test.ts)
- [frontend/src/lib/script_helpers.ts](frontend/src/lib/script_helpers.ts)
- [frontend/src/routes/(root)/(logged)/flows/get/[...path]/+page.svelte](frontend/src/routes/(root)/(logged)/flows/get/[...path]/+page.svelte)
- [frontend/src/routes/(root)/(logged)/scripts/get/[...hash]/+page.svelte](frontend/src/routes/(root)/(logged)/scripts/get/[...hash]/+page.svelte)

</details>



## Purpose and Scope

This document provides a high-level overview of the frontend builder components for creating and editing scripts and flows within Windmill. The **ScriptBuilder** (`frontend/src/lib/components/ScriptBuilder.svelte`) and **FlowBuilder** (`frontend/src/lib/components/FlowBuilder.svelte`) serve as the primary visual and code-based authoring environments, integrating Monaco editor instances, automated schema inference, Language Server Protocol (LSP) diagnostics, Debug Adapter Protocol (DAP) debugging, and robust draft management.

For deep technical details regarding flow canvas rendering, edge/node positioning, and selection handling, see [Flow Graph Rendering](#4.1.1).

Sources: `frontend/src/lib/components/ScriptBuilder.svelte:1-175`, `frontend/src/lib/components/FlowBuilder.svelte:1-165`

---

## Architecture Overview

The builder subsystem bridges user-facing authoring abstractions with underlying code editors and state synchronization utilities. 

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        ScriptAuthoring["Script Authoring Interface"]
        FlowAuthoring["Visual Flow Canvas"]
    end

    subgraph "CodeEntitySpace"
        ScriptBuilderComponent["frontend/src/lib/components/ScriptBuilder.svelte"]
        FlowBuilderComponent["frontend/src/lib/components/FlowBuilder.svelte"]
        EditorComponent["frontend/src/lib/components/Editor.svelte"]
        FlowModuleComponent["frontend/src/lib/components/flows/content/FlowModuleComponent.svelte"]
    end

    ScriptAuthoring --> ScriptBuilderComponent
    FlowAuthoring --> FlowBuilderComponent
    ScriptBuilderComponent --> EditorComponent
    FlowBuilderComponent --> FlowModuleComponent
```

Sources: `frontend/src/lib/components/ScriptBuilder.svelte:135-171`, `frontend/src/lib/components/FlowBuilder.svelte:133-165`, `frontend/src/lib/components/Editor.svelte:127-150`

---

## ScriptBuilder Component

`ScriptBuilder.svelte` manages the complete lifecycle of individual scripts, encompassing template selection, parameter inference, trigger configuration, and deployment validations [frontend/src/lib/components/ScriptBuilder.svelte:135-171]. It wraps the Monaco-based `Editor.svelte` [frontend/src/lib/components/ScriptBuilder.svelte:50] and integrates with test run panels (`ScriptEditor.svelte`) [frontend/src/lib/components/ScriptEditor.svelte:1-100].

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserScriptEditor["Script Configuration and Code Editor"]
    end

    subgraph "CodeEntitySpace"
        ScriptBuilder["frontend/src/lib/components/ScriptBuilder.svelte"]
        ScriptEditor["frontend/src/lib/components/ScriptEditor.svelte"]
        Editor["frontend/src/lib/components/Editor.svelte"]
        InferArgs["frontend/src/lib/infer.ts"]
    end

    UserScriptEditor --> ScriptBuilder
    ScriptBuilder --> ScriptEditor
    ScriptBuilder --> Editor
    ScriptEditor --> InferArgs
```

Sources: `frontend/src/lib/components/ScriptBuilder.svelte:1-175`, `frontend/src/lib/components/ScriptEditor.svelte:1-100`, `frontend/src/lib/components/Editor.svelte:1-100`

---

## FlowBuilder Component

`FlowBuilder.svelte` coordinates graph-based workflows, step ordering, subflow nesting, and global input bindings [frontend/src/lib/components/FlowBuilder.svelte:133-165]. It relies heavily on `FlowModuleComponent.svelte` to render individual step configurations, transforms, and inline scripts [frontend/src/lib/components/flows/content/FlowModuleComponent.svelte:113-156].

For detailed information regarding FlowGraphV2, canvas rendering engines, and module schema maps, refer to [Flow Graph Rendering](#4.1.1).

Sources: `frontend/src/lib/components/FlowBuilder.svelte:133-165`, `frontend/src/lib/components/flows/content/FlowModuleComponent.svelte:113-156`

---

## Monaco Editor Integration

The `Editor.svelte` component embeds Monaco to provide multi-language code editing with syntax highlighting, auto-completion, linting, and WebSocket-backed LSP streams [frontend/src/lib/components/Editor.svelte:127-174]. It handles dynamic type acquisition for TypeScript/Deno/Bun environments via `setupTypeAcquisition` [frontend/src/lib/components/Editor.svelte:83-86] and maps database schemas to SQL autocompletion providers [frontend/src/lib/components/Editor.svelte:118-120].

Sources: `frontend/src/lib/components/Editor.svelte:127-174`, `frontend/src/lib/components/SimpleEditor.svelte:91-160`

---

## Draft Management and Version Control

Both builders implement dual-layer draft persistence: real-time session drafts stored locally in browser storage, and persistent backend drafts managed via version control and deployment collision detection workflows [frontend/src/lib/components/ScriptBuilder.svelte:128-143, frontend/src/lib/components/FlowBuilder.svelte:41-43].

Sources: `frontend/src/lib/components/ScriptBuilder.svelte:128-143`, `frontend/src/lib/components/FlowBuilder.svelte:41-43`

---

# Page: Flow Graph Rendering

# Flow Graph Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/lib/components/CronBuilder.svelte](frontend/src/lib/components/CronBuilder.svelte)
- [frontend/src/lib/components/CronInput.svelte](frontend/src/lib/components/CronInput.svelte)
- [frontend/src/lib/components/FakeMonacoPlaceHolder.svelte](frontend/src/lib/components/FakeMonacoPlaceHolder.svelte)
- [frontend/src/lib/components/FlowLoopIterationPreview.svelte](frontend/src/lib/components/FlowLoopIterationPreview.svelte)
- [frontend/src/lib/components/copilot/CodeCompletionStatus.svelte](frontend/src/lib/components/copilot/CodeCompletionStatus.svelte)
- [frontend/src/lib/components/copilot/CronGen.svelte](frontend/src/lib/components/copilot/CronGen.svelte)
- [frontend/src/lib/components/copilot/IteratorGen.svelte](frontend/src/lib/components/copilot/IteratorGen.svelte)
- [frontend/src/lib/components/copilot/PredicateGen.svelte](frontend/src/lib/components/copilot/PredicateGen.svelte)
- [frontend/src/lib/components/copilot/RegexGen.svelte](frontend/src/lib/components/copilot/RegexGen.svelte)
- [frontend/src/lib/components/copilot/ScriptFix.svelte](frontend/src/lib/components/copilot/ScriptFix.svelte)
- [frontend/src/lib/components/copilot/ScriptGen.svelte](frontend/src/lib/components/copilot/ScriptGen.svelte)
- [frontend/src/lib/components/copilot/StepInputGen.svelte](frontend/src/lib/components/copilot/StepInputGen.svelte)
- [frontend/src/lib/components/copilot/StepInputsGen.svelte](frontend/src/lib/components/copilot/StepInputsGen.svelte)
- [frontend/src/lib/components/flows/content/BranchPredicateEditor.svelte](frontend/src/lib/components/flows/content/BranchPredicateEditor.svelte)
- [frontend/src/lib/components/flows/content/DynamicInputHelpBox.svelte](frontend/src/lib/components/flows/content/DynamicInputHelpBox.svelte)
- [frontend/src/lib/components/flows/content/FlowBranchOneWrapper.svelte](frontend/src/lib/components/flows/content/FlowBranchOneWrapper.svelte)
- [frontend/src/lib/components/flows/content/FlowBranchesAllWrapper.svelte](frontend/src/lib/components/flows/content/FlowBranchesAllWrapper.svelte)
- [frontend/src/lib/components/flows/content/FlowBranchesOneWrapper.svelte](frontend/src/lib/components/flows/content/FlowBranchesOneWrapper.svelte)
- [frontend/src/lib/components/flows/content/FlowLoop.svelte](frontend/src/lib/components/flows/content/FlowLoop.svelte)
- [frontend/src/lib/components/flows/content/FlowModuleSkip.svelte](frontend/src/lib/components/flows/content/FlowModuleSkip.svelte)
- [frontend/src/lib/components/flows/content/FlowWhileLoop.svelte](frontend/src/lib/components/flows/content/FlowWhileLoop.svelte)
- [frontend/src/lib/components/flows/map/FlowGraphPreviewButton.svelte](frontend/src/lib/components/flows/map/FlowGraphPreviewButton.svelte)
- [frontend/src/lib/components/flows/map/FlowModuleSchemaItem.svelte](frontend/src/lib/components/flows/map/FlowModuleSchemaItem.svelte)
- [frontend/src/lib/components/flows/map/FlowModuleSchemaMap.svelte](frontend/src/lib/components/flows/map/FlowModuleSchemaMap.svelte)
- [frontend/src/lib/components/flows/map/MapItem.svelte](frontend/src/lib/components/flows/map/MapItem.svelte)
- [frontend/src/lib/components/flows/map/VirtualItem.svelte](frontend/src/lib/components/flows/map/VirtualItem.svelte)
- [frontend/src/lib/components/graph/FlowGraphV2.svelte](frontend/src/lib/components/graph/FlowGraphV2.svelte)
- [frontend/src/lib/components/graph/flowRunStatus.svelte.ts](frontend/src/lib/components/graph/flowRunStatus.svelte.ts)
- [frontend/src/lib/components/graph/graphBuilder.svelte.ts](frontend/src/lib/components/graph/graphBuilder.svelte.ts)
- [frontend/src/lib/components/graph/renderers/edges/BaseEdge.svelte](frontend/src/lib/components/graph/renderers/edges/BaseEdge.svelte)
- [frontend/src/lib/components/graph/renderers/nodes/AIToolNode.svelte](frontend/src/lib/components/graph/renderers/nodes/AIToolNode.svelte)
- [frontend/src/lib/components/graph/renderers/nodes/AIToolNode.test.ts](frontend/src/lib/components/graph/renderers/nodes/AIToolNode.test.ts)
- [frontend/src/lib/components/graph/renderers/nodes/AssetNode.svelte](frontend/src/lib/components/graph/renderers/nodes/AssetNode.svelte)
- [frontend/src/lib/components/graph/renderers/nodes/BranchAllEndNode.svelte](frontend/src/lib/components/graph/renderers/nodes/BranchAllEndNode.svelte)
- [frontend/src/lib/components/graph/renderers/nodes/BranchAllStart.svelte](frontend/src/lib/components/graph/renderers/nodes/BranchAllStart.svelte)
- [frontend/src/lib/components/graph/renderers/nodes/BranchOneStart.svelte](frontend/src/lib/components/graph/renderers/nodes/BranchOneStart.svelte)
- [frontend/src/lib/components/graph/renderers/nodes/CollapsedGroupNode.svelte](frontend/src/lib/components/graph/renderers/nodes/CollapsedGroupNode.svelte)
- [frontend/src/lib/components/graph/renderers/nodes/FailureModuleNode.svelte](frontend/src/lib/components/graph/renderers/nodes/FailureModuleNode.svelte)
- [frontend/src/lib/components/graph/renderers/nodes/ForLoopEndNode.svelte](frontend/src/lib/components/graph/renderers/nodes/ForLoopEndNode.svelte)
- [frontend/src/lib/components/graph/renderers/nodes/ForLoopStartNode.svelte](frontend/src/lib/components/graph/renderers/nodes/ForLoopStartNode.svelte)
- [frontend/src/lib/components/graph/renderers/nodes/InputNode.svelte](frontend/src/lib/components/graph/renderers/nodes/InputNode.svelte)
- [frontend/src/lib/components/graph/renderers/nodes/ModuleNode.svelte](frontend/src/lib/components/graph/renderers/nodes/ModuleNode.svelte)
- [frontend/src/lib/components/graph/renderers/nodes/NoBranchNode.svelte](frontend/src/lib/components/graph/renderers/nodes/NoBranchNode.svelte)
- [frontend/src/lib/components/graph/renderers/nodes/NodeWrapper.svelte](frontend/src/lib/components/graph/renderers/nodes/NodeWrapper.svelte)
- [frontend/src/lib/components/graph/renderers/nodes/assetNode.test.ts](frontend/src/lib/components/graph/renderers/nodes/assetNode.test.ts)
- [frontend/src/lib/components/graph/renderers/nodes/branchOneEndNode.svelte](frontend/src/lib/components/graph/renderers/nodes/branchOneEndNode.svelte)
- [frontend/src/lib/components/graph/renderers/utils.ts](frontend/src/lib/components/graph/renderers/utils.ts)
- [frontend/src/lib/components/modulesTest.svelte.ts](frontend/src/lib/components/modulesTest.svelte.ts)
- [frontend/src/lib/components/toast.ts](frontend/src/lib/components/toast.ts)
- [frontend/src/lib/components/wizards/TableColumnWizard.svelte](frontend/src/lib/components/wizards/TableColumnWizard.svelte)
- [frontend/src/lib/editorFontSize.svelte.ts](frontend/src/lib/editorFontSize.svelte.ts)

</details>



This page details the implementation of Windmill's visual flow graph rendering engine (`FlowGraphV2`), layout calculation (`graphBuilder`), node and edge renderers, `FlowModuleSchemaMap`, and selection management.

## 1. Purpose and Architecture of Flow Graph V2

The Windmill workflow graph visualization engine is built on top of `@xyflow/svelte` (Svelte Flow). It transitions a tree-based OpenFlow schema into a two-dimensional graph structure consisting of nodes and edges, supporting real-time status reporting, interactive drag-and-drop modification, subflow nesting, and AI tool node attachments.

The primary entry point for the graph rendering UI is `FlowGraphV2.svelte`, which orchestrates the Svelte Flow viewport, coordinate projections, zoom controls, and event handler pipelines.

```mermaid
graph TD
    A["FlowGraphV2.svelte"] --> B["FlowModuleSchemaMap.svelte"]
    B --> C["graphBuilder.svelte.ts"]
    C --> D["Nodes (ModuleNode, InputNode, etc.)"]
    C --> E["Edges (BaseEdge, DataflowEdge, etc.)"]
    F["SelectionManager"] -.-> A
    G["MoveManager"] -.-> A
    
    classDef default stroke:#000,fill:none;
```
*Sources: `frontend/src/lib/components/graph/FlowGraphV2.svelte:1-114]`, `frontend/src/lib/components/flows/map/FlowModuleSchemaMap.svelte:1-50]`, `frontend/src/lib/components/graph/graphBuilder.svelte.ts:1-90`*

## 2. Layout Generation (`graphBuilder`)

The graph layout engine (`graphBuilder.svelte.ts`) converts recursive flow schema definitions into flat collections of nodes and edges that Svelte Flow can render. It maps structural entities (such as standard scripts, loops, conditional branches, and subflows) into precise 2D spatial coordinates.

### Core Types and Data Structures
- **`InsertKind`**: Enumerates all insertable module types including `'script'`, `'forloop'`, `'whileloop'`, `'branchone'`, `'branchall'`, `'flow'`, `'trigger'`, `'approval'`, `'aiagent'`, and various tool variants [frontend/src/lib/components/graph/graphBuilder.svelte.ts:21-37]().
- **`GraphEventHandlers`**: Defines the contract for graph interactions (insertion, deletion, branch creation, node movement, mocking, and subflow toggling) [frontend/src/lib/components/graph/graphBuilder.svelte.ts:52-88]().
- **`NodeLayout`**: Combines Svelte Flow's `Node` type with parent tracking and interactive metadata [frontend/src/lib/components/graph/graphBuilder.svelte.ts:96-102]().

```mermaid
graph TD
    subgraph "OpenFlow Schema"
        F[FlowModule Tree]
    end

    subgraph "graphBuilder.svelte.ts"
        GB[buildStructureTree & computeLayout]
    end

    subgraph "Svelte Flow Entities"
        N[NodeLayout Array]
        E[Edge Array]
    end

    F --> GB
    GB --> N
    GB --> E

    classDef default stroke:#000,fill:none;
```
*Sources: `frontend/src/lib/components/graph/graphBuilder.svelte.ts:1-126`*

## 3. Node and Edge Renderers

Nodes and edges are rendered using specialized Svelte components mapped from the node types generated by `graphBuilder`.

### Key Node Renderers
- **`ModuleNode.svelte`**: Renders standard script, flow, or app execution steps with status badges, execution duration, and mock states [frontend/src/lib/components/graph/FlowGraphV2.svelte:35]().
- **`InputNode.svelte`**: Represents the initial trigger or flow input payload payload parameters [frontend/src/lib/components/graph/FlowGraphV2.svelte:37]().
- **`BranchAllStart.svelte` / `BranchOneStart.svelte`**: Represent parallel and conditional branching boundaries [frontend/src/lib/components/graph/FlowGraphV2.svelte:38,49]().
- **`ForLoopStartNode.svelte` / `ForLoopEndNode.svelte`**: Handle loop scope boundaries [frontend/src/lib/components/graph/FlowGraphV2.svelte:40-41]().
- **`AssetNode.svelte` & `AIToolNode.svelte`**: Render attached data assets (read/write storage) and agent tool bindings directly adjacent to parent nodes using relative offsets [frontend/src/lib/components/graph/FlowGraphV2.svelte:61,64]().

```mermaid
graph TD
    subgraph "Node Renderers"
        MN[ModuleNode.svelte]
        IN[InputNode.svelte]
        BN[BranchOneStart.svelte]
        AN[AssetNode.svelte]
        TN[AIToolNode.svelte]
    end

    subgraph "Edge Renderers"
        BE[BaseEdge.svelte]
        DE[DataflowEdge.svelte]
        EE[EmptyEdge.svelte]
    end

    classDef default stroke:#000,fill:none;
```
*Sources: `frontend/src/lib/components/graph/FlowGraphV2.svelte:35-51]`, `frontend/src/lib/components/graph/renderers/nodes/AssetNode.svelte:1-82]`, `frontend/src/lib/components/graph/renderers/nodes/AIToolNode.svelte:1-125`*

## 4. `FlowModuleSchemaMap`

`FlowModuleSchemaMap.svelte` acts as the intermediary container mapping schema state transformations to graph actions. It binds the global `flowStore` and `flowStateStore` to the graph canvas, managing subflow expansion, multi-select operations, and inline module creation via helpers like `insertNewModuleAtIndex` and `insertAgentTool` [frontend/src/lib/components/flows/map/FlowModuleSchemaMap.svelte:1-125]().

```mermaid
graph TD
    FS[flowStore / flowStateStore] --> FMSM[FlowModuleSchemaMap.svelte]
    FMSM --> MM[MoveManager]
    FMSM --> FG[FlowGraphV2.svelte]
    FMSM --> DN[createNewModule / insertAgentTool]
    
    classDef default stroke:#000,fill:none;
```
*Sources: `frontend/src/lib/components/flows/map/FlowModuleSchemaMap.svelte:1-163`*

## 5. Selection Management and Interaction Flow

Selection state, node dragging, and multi-selection are coordinated via `SelectionManager` and `MoveManager`. 

When users interact with canvas items (`MapItem.svelte` or `FlowModuleSchemaItem.svelte`), selection Intents are propagated up through event handlers to update active focus indices, filter pickable properties for variable interpolation, and highlight dependent/dependee graph edges.

```mermaid
sequenceDiagram
    participant User
    participant MapItem as MapItem.svelte
    participant SM as SelectionManager
    participant FG as FlowGraphV2.svelte

    User->>MapItem: Click / PointerDown (button 0)
    MapItem->>SM: isNodeSelected(mod.id) / select(mod.id)
    SM-->>FG: Update selectedIds state
    FG-->>MapItem: Re-render with active selection classes
```
*Sources: `frontend/src/lib/components/flows/map/MapItem.svelte:101-106]`, `frontend/src/lib/components/flows/map/FlowModuleSchemaItem.svelte:1-40`*

Sources: `frontend/src/lib/components/graph/FlowGraphV2.svelte`, `frontend/src/lib/components/flows/map/FlowModuleSchemaMap.svelte`, `frontend/src/lib/components/flows/map/FlowModuleSchemaItem.svelte`, `frontend/src/lib/components/flows/map/MapItem.svelte`, `frontend/src/lib/components/graph/graphBuilder.svelte.ts`, `frontend/src/lib/components/graph/renderers/nodes/AssetNode.svelte`, `frontend/src/lib/components/graph/renderers/nodes/AIToolNode.svelte`

---

# Page: App Editor

# App Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/test/app_lint_viewer_identity_unit.test.ts](cli/test/app_lint_viewer_identity_unit.test.ts)
- [docs/operator-builder-rights.md](docs/operator-builder-rights.md)
- [frontend/src/.d.ts](frontend/src/.d.ts)
- [frontend/src/lib/components/apps/components/buttons/AppButton.svelte](frontend/src/lib/components/apps/components/buttons/AppButton.svelte)
- [frontend/src/lib/components/apps/components/buttons/AppForm.svelte](frontend/src/lib/components/apps/components/buttons/AppForm.svelte)
- [frontend/src/lib/components/apps/components/buttons/AppFormButton.svelte](frontend/src/lib/components/apps/components/buttons/AppFormButton.svelte)
- [frontend/src/lib/components/apps/components/display/AppAccordionList.svelte](frontend/src/lib/components/apps/components/display/AppAccordionList.svelte)
- [frontend/src/lib/components/apps/components/display/AppCarouselList.svelte](frontend/src/lib/components/apps/components/display/AppCarouselList.svelte)
- [frontend/src/lib/components/apps/components/display/table/AppAggridExplorerTable.svelte](frontend/src/lib/components/apps/components/display/table/AppAggridExplorerTable.svelte)
- [frontend/src/lib/components/apps/components/display/table/AppAggridInfiniteTable.svelte](frontend/src/lib/components/apps/components/display/table/AppAggridInfiniteTable.svelte)
- [frontend/src/lib/components/apps/components/display/table/AppAggridTable.svelte](frontend/src/lib/components/apps/components/display/table/AppAggridTable.svelte)
- [frontend/src/lib/components/apps/components/display/table/AppAggridTableActions.svelte](frontend/src/lib/components/apps/components/display/table/AppAggridTableActions.svelte)
- [frontend/src/lib/components/apps/components/display/table/theme/windmill-theme.css](frontend/src/lib/components/apps/components/display/table/theme/windmill-theme.css)
- [frontend/src/lib/components/apps/components/display/table/utils.ts](frontend/src/lib/components/apps/components/display/table/utils.ts)
- [frontend/src/lib/components/apps/components/helpers/HiddenComponent.svelte](frontend/src/lib/components/apps/components/helpers/HiddenComponent.svelte)
- [frontend/src/lib/components/apps/components/helpers/InputValue.svelte](frontend/src/lib/components/apps/components/helpers/InputValue.svelte)
- [frontend/src/lib/components/apps/components/helpers/NonRunnableComponent.svelte](frontend/src/lib/components/apps/components/helpers/NonRunnableComponent.svelte)
- [frontend/src/lib/components/apps/components/helpers/RefreshIndicator.svelte](frontend/src/lib/components/apps/components/helpers/RefreshIndicator.svelte)
- [frontend/src/lib/components/apps/components/helpers/ResolveConfig.svelte](frontend/src/lib/components/apps/components/helpers/ResolveConfig.svelte)
- [frontend/src/lib/components/apps/components/helpers/RunnableComponent.svelte](frontend/src/lib/components/apps/components/helpers/RunnableComponent.svelte)
- [frontend/src/lib/components/apps/components/helpers/RunnableWrapper.svelte](frontend/src/lib/components/apps/components/helpers/RunnableWrapper.svelte)
- [frontend/src/lib/components/apps/components/helpers/eval.ts](frontend/src/lib/components/apps/components/helpers/eval.ts)
- [frontend/src/lib/components/apps/components/layout/AppConditionalWrapper.svelte](frontend/src/lib/components/apps/components/layout/AppConditionalWrapper.svelte)
- [frontend/src/lib/components/apps/components/layout/AppContainer.svelte](frontend/src/lib/components/apps/components/layout/AppContainer.svelte)
- [frontend/src/lib/components/apps/components/layout/AppDecisionTree.svelte](frontend/src/lib/components/apps/components/layout/AppDecisionTree.svelte)
- [frontend/src/lib/components/apps/components/layout/AppDrawer.svelte](frontend/src/lib/components/apps/components/layout/AppDrawer.svelte)
- [frontend/src/lib/components/apps/components/layout/AppList.svelte](frontend/src/lib/components/apps/components/layout/AppList.svelte)
- [frontend/src/lib/components/apps/components/layout/AppModal.svelte](frontend/src/lib/components/apps/components/layout/AppModal.svelte)
- [frontend/src/lib/components/apps/components/layout/AppSplitpanes.svelte](frontend/src/lib/components/apps/components/layout/AppSplitpanes.svelte)
- [frontend/src/lib/components/apps/components/layout/AppStepper.svelte](frontend/src/lib/components/apps/components/layout/AppStepper.svelte)
- [frontend/src/lib/components/apps/editor/AppEditor.svelte](frontend/src/lib/components/apps/editor/AppEditor.svelte)
- [frontend/src/lib/components/apps/editor/AppJobsDrawer.svelte](frontend/src/lib/components/apps/editor/AppJobsDrawer.svelte)
- [frontend/src/lib/components/apps/editor/AppPreview.svelte](frontend/src/lib/components/apps/editor/AppPreview.svelte)
- [frontend/src/lib/components/apps/editor/ComponentHeader.svelte](frontend/src/lib/components/apps/editor/ComponentHeader.svelte)
- [frontend/src/lib/components/apps/editor/DecisionTreeDebug.svelte](frontend/src/lib/components/apps/editor/DecisionTreeDebug.svelte)
- [frontend/src/lib/components/apps/editor/GridEditor.svelte](frontend/src/lib/components/apps/editor/GridEditor.svelte)
- [frontend/src/lib/components/apps/editor/GridViewer.svelte](frontend/src/lib/components/apps/editor/GridViewer.svelte)
- [frontend/src/lib/components/apps/editor/InWorkspaceAppViewer.svelte](frontend/src/lib/components/apps/editor/InWorkspaceAppViewer.svelte)
- [frontend/src/lib/components/apps/editor/RecomputeAllComponents.svelte](frontend/src/lib/components/apps/editor/RecomputeAllComponents.svelte)
- [frontend/src/lib/components/apps/editor/RecomputeAllWrapper.svelte](frontend/src/lib/components/apps/editor/RecomputeAllWrapper.svelte)
- [frontend/src/lib/components/apps/editor/SubGridEditor.svelte](frontend/src/lib/components/apps/editor/SubGridEditor.svelte)
- [frontend/src/lib/components/apps/editor/TabsDebug.svelte](frontend/src/lib/components/apps/editor/TabsDebug.svelte)
- [frontend/src/lib/components/apps/editor/appUtils.ts](frontend/src/lib/components/apps/editor/appUtils.ts)
- [frontend/src/lib/components/apps/editor/appUtilsCore.ts](frontend/src/lib/components/apps/editor/appUtilsCore.ts)
- [frontend/src/lib/components/apps/editor/component/Component.svelte](frontend/src/lib/components/apps/editor/component/Component.svelte)
- [frontend/src/lib/components/apps/editor/component/ComponentInner.svelte](frontend/src/lib/components/apps/editor/component/ComponentInner.svelte)
- [frontend/src/lib/components/apps/editor/component/componentCallbacks.svelte.ts](frontend/src/lib/components/apps/editor/component/componentCallbacks.svelte.ts)
- [frontend/src/lib/components/apps/editor/component/components.ts](frontend/src/lib/components/apps/editor/component/components.ts)
- [frontend/src/lib/components/apps/editor/component/default-codes.ts](frontend/src/lib/components/apps/editor/component/default-codes.ts)
- [frontend/src/lib/components/apps/editor/component/sets.ts](frontend/src/lib/components/apps/editor/component/sets.ts)
- [frontend/src/lib/components/apps/editor/componentsPanel/CssHelperPanel.svelte](frontend/src/lib/components/apps/editor/componentsPanel/CssHelperPanel.svelte)
- [frontend/src/lib/components/apps/editor/componentsPanel/componentControlUtils.ts](frontend/src/lib/components/apps/editor/componentsPanel/componentControlUtils.ts)
- [frontend/src/lib/components/apps/editor/componentsPanel/cssUtils.ts](frontend/src/lib/components/apps/editor/componentsPanel/cssUtils.ts)
- [frontend/src/lib/components/apps/editor/componentsPanel/quickStyleProperties.ts](frontend/src/lib/components/apps/editor/componentsPanel/quickStyleProperties.ts)
- [frontend/src/lib/components/apps/editor/contextPanel/components/OutputHeader.svelte](frontend/src/lib/components/apps/editor/contextPanel/components/OutputHeader.svelte)
- [frontend/src/lib/components/apps/editor/inlineScriptsPanel/InlineScriptEditor.svelte](frontend/src/lib/components/apps/editor/inlineScriptsPanel/InlineScriptEditor.svelte)
- [frontend/src/lib/components/apps/editor/settingsPanel/AlignmentEditor.svelte](frontend/src/lib/components/apps/editor/settingsPanel/AlignmentEditor.svelte)
- [frontend/src/lib/components/apps/editor/settingsPanel/ComponentInputTypeEditor.svelte](frontend/src/lib/components/apps/editor/settingsPanel/ComponentInputTypeEditor.svelte)
- [frontend/src/lib/components/apps/editor/settingsPanel/ComponentPanel.svelte](frontend/src/lib/components/apps/editor/settingsPanel/ComponentPanel.svelte)
- [frontend/src/lib/components/apps/editor/settingsPanel/DecisionTreeGraphEditor.svelte](frontend/src/lib/components/apps/editor/settingsPanel/DecisionTreeGraphEditor.svelte)
- [frontend/src/lib/components/apps/editor/settingsPanel/DecisionTreeGraphNode.svelte](frontend/src/lib/components/apps/editor/settingsPanel/DecisionTreeGraphNode.svelte)
- [frontend/src/lib/components/apps/editor/settingsPanel/GridCondition.svelte](frontend/src/lib/components/apps/editor/settingsPanel/GridCondition.svelte)
- [frontend/src/lib/components/apps/editor/settingsPanel/InputsSpecEditor.svelte](frontend/src/lib/components/apps/editor/settingsPanel/InputsSpecEditor.svelte)
- [frontend/src/lib/components/apps/editor/settingsPanel/InputsSpecsEditor.svelte](frontend/src/lib/components/apps/editor/settingsPanel/InputsSpecsEditor.svelte)
- [frontend/src/lib/components/apps/editor/settingsPanel/decisionTree/DecisionTreePreview.svelte](frontend/src/lib/components/apps/editor/settingsPanel/decisionTree/DecisionTreePreview.svelte)
- [frontend/src/lib/components/apps/editor/settingsPanel/decisionTree/utils.ts](frontend/src/lib/components/apps/editor/settingsPanel/decisionTree/utils.ts)
- [frontend/src/lib/components/apps/rx.ts](frontend/src/lib/components/apps/rx.ts)
- [frontend/src/lib/components/apps/svelte-grid/Grid.svelte](frontend/src/lib/components/apps/svelte-grid/Grid.svelte)
- [frontend/src/lib/components/apps/svelte-grid/MoveResize.svelte](frontend/src/lib/components/apps/svelte-grid/MoveResize.svelte)
- [frontend/src/lib/components/apps/svelte-grid/utils/item.ts](frontend/src/lib/components/apps/svelte-grid/utils/item.ts)
- [frontend/src/lib/components/apps/types.ts](frontend/src/lib/components/apps/types.ts)
- [frontend/src/lib/components/apps/utils.ts](frontend/src/lib/components/apps/utils.ts)
- [frontend/src/lib/components/common/confirmationModal/UnsavedConfirmationModal.svelte](frontend/src/lib/components/common/confirmationModal/UnsavedConfirmationModal.svelte)
- [frontend/src/lib/components/copilot/chat/global/sessionToolset.ts](frontend/src/lib/components/copilot/chat/global/sessionToolset.ts)
- [frontend/src/lib/components/raw_apps/RawAppInlineScriptEditor.svelte](frontend/src/lib/components/raw_apps/RawAppInlineScriptEditor.svelte)
- [frontend/src/lib/components/raw_apps/RawAppInlineScriptRunnable.svelte](frontend/src/lib/components/raw_apps/RawAppInlineScriptRunnable.svelte)
- [frontend/src/lib/components/raw_apps/RawAppInlineScriptsPanel.svelte](frontend/src/lib/components/raw_apps/RawAppInlineScriptsPanel.svelte)
- [frontend/src/lib/components/raw_apps/RawAppInputsSpecEditor.svelte](frontend/src/lib/components/raw_apps/RawAppInputsSpecEditor.svelte)
- [frontend/src/lib/components/sessions/sessionDeployModel.svelte.ts](frontend/src/lib/components/sessions/sessionDeployModel.svelte.ts)
- [frontend/src/lib/components/sessions/sessionPermissions.svelte.ts](frontend/src/lib/components/sessions/sessionPermissions.svelte.ts)
- [frontend/src/routes/(root)/(logged)/apps/edit/[...path]/+page.svelte](frontend/src/routes/(root)/(logged)/apps/edit/[...path]/+page.svelte)
- [frontend/src/routes/(root)/(logged)/apps/get/[...path]/+page.svelte](frontend/src/routes/(root)/(logged)/apps/get/[...path]/+page.svelte)
- [frontend/src/routes/(root)/(logged)/apps/get_raw/[version]/[...path]/+page.svelte](frontend/src/routes/(root)/(logged)/apps/get_raw/[version]/[...path]/+page.svelte)
- [frontend/src/routes/(root)/(logged)/apps_raw/edit/[...path]/+page.svelte](frontend/src/routes/(root)/(logged)/apps_raw/edit/[...path]/+page.svelte)
- [frontend/src/routes/(root)/(logged)/apps_raw/get/[...path]/+page.svelte](frontend/src/routes/(root)/(logged)/apps_raw/get/[...path]/+page.svelte)
- [frontend/src/routes/(root)/(logged)/deploy/[kind]/[...path]/+page.svelte](frontend/src/routes/(root)/(logged)/deploy/[kind]/[...path]/+page.svelte)
- [frontend/src/routes/(root)/(logged)/flows/add/+page.svelte](frontend/src/routes/(root)/(logged)/flows/add/+page.svelte)
- [frontend/src/routes/(root)/(logged)/flows/edit/[...path]/+page.svelte](frontend/src/routes/(root)/(logged)/flows/edit/[...path]/+page.svelte)
- [frontend/src/routes/(root)/(logged)/scripts/add/+page.svelte](frontend/src/routes/(root)/(logged)/scripts/add/+page.svelte)
- [frontend/src/routes/(root)/(logged)/scripts/edit/[...path]/+page.svelte](frontend/src/routes/(root)/(logged)/scripts/edit/[...path]/+page.svelte)
- [frontend/src/routes/(root)/(logged)/user/cli/+page.svelte](frontend/src/routes/(root)/(logged)/user/cli/+page.svelte)
- [frontend/src/routes/a/[...path]/+page.svelte](frontend/src/routes/a/[...path]/+page.svelte)
- [frontend/src/routes/public/[workspace]/[...secret]/+page.svelte](frontend/src/routes/public/[workspace]/[...secret]/+page.svelte)

</details>



The App Editor is the visual drag-and-drop builder interface for creating interactive applications within Windmill. It provides a grid-based canvas where users can place components, configure data binding, write inline expressions, and deploy applications to production. 

This page serves as a high-level overview of the app building system, architecture, layout engine, and deployment lifecycle. 

- For a complete catalog of UI components—including inputs, tables via `AppAggridTable.svelte` [frontend/src/lib/components/apps/components/display/table/AppAggridTable.svelte:1-25](), charts, layout containers, and database explorers—see [App Components Library](#4.2.1).
- For details on the raw code-based app builder (`RawAppEditor.svelte`), raw app runnables, and session runtime environments, see [Raw Apps and Sessions](#4.2.2).

Sources: [frontend/src/lib/components/apps/editor/AppEditor.svelte:1-92](), [frontend/src/routes/(root)/(logged)/apps_raw/edit/[...path]/+page.svelte:1-50]()

## Architecture Overview

The editor uses a multi-panel layout managed via `svelte-splitpanes` inside `AppEditor.svelte` [frontend/src/lib/components/apps/editor/AppEditor.svelte:1-25](), coordinating state through Svelte stores and context providers (`AppViewerContext` and `AppEditorContext`).

```mermaid
graph TB
    subgraph "Code Entity Space"
        AE["AppEditor.svelte"]
        GE["GridEditor.svelte"]
        CP["ComponentPanel.svelte"]
        CNP["ContextPanel.svelte"]
        WS["worldStore (World)"]
        AS["appStore (App)"]
    end

    subgraph "Natural Language Space"
        MainCanvas["Center Canvas & Grid Layout"]
        Inspector["Right Panel Output Inspector"]
        Config["Selected Component Properties"]
    end

    AE --> GE
    AE --> CP
    AE --> CNP
    GE --> AS
    CNP --> WS
    CP --> Config
    CNP --> Inspector
    GE --> MainCanvas
```
Sources: [frontend/src/lib/components/apps/editor/AppEditor.svelte:130-185](), [frontend/src/lib/components/apps/editor/settingsPanel/ComponentPanel.svelte:1-60]()

## Grid Layout System

The visual canvas relies on a responsive grid engine configured for desktop (`lg`, 12 columns) and mobile (`sm`, 3 columns) breakpoints [frontend/src/lib/components/apps/gridUtils.ts:1-30](). Layout elements are stored as `GridItem` objects inside `app.grid` for top-level elements and `app.subgrids` for container-nested children [frontend/src/lib/components/apps/types.ts:100-120](). 

Subgrids are dynamically indexed (e.g. `${parentId}-${index}`) and rendered using `SubGridEditor.svelte` [frontend/src/lib/components/apps/editor/SubGridEditor.svelte:1-50](), allowing deeply nested layout containers, tabs, and list iterators.

Sources: [frontend/src/lib/components/apps/editor/appUtils.ts:43-126](), [frontend/src/lib/components/apps/gridUtils.ts:1-50]()

## Component Palette and System

The component catalog contains over 40 distinct UI elements categorized into sets like layout containers, buttons, form inputs, and data displays [frontend/src/lib/components/apps/editor/component/components.ts:1-60](). When a user drops a component onto the canvas, `insertNewGridItem()` initializes its default configuration (`InitialAppComponent`), registers it in `$runnableComponents`, and initializes an `Output<T>` entry in the `worldStore` [frontend/src/lib/components/apps/editor/appUtils.ts:672-776]().

For a detailed catalog and usage guide for each component category, see [App Components Library](#4.2.1).

Sources: [frontend/src/lib/components/apps/editor/component/components.ts:81-220](), [frontend/src/lib/components/apps/editor/appUtils.ts:672-776]()

## Data Binding Mechanisms

Data flows between components, state stores, and backend scripts through a robust discriminated union type (`AppInput`) defined in `inputType.ts` [frontend/src/lib/components/apps/inputType.ts:1-100](). Inputs can be static values, direct output connections to other components, JavaScript evaluations (`eval`/`evalv2`), or backend runnables [frontend/src/lib/components/apps/components/helpers/InputValue.svelte:1-150]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        IV["InputValue.svelte"]
        RC["RunnableComponent.svelte"]
        EL["eval_like() (eval.ts)"]
        WS["worldStore (World)"]
    end

    subgraph "Natural Language Space"
        InputResolution["Input Resolution & Subscriptions"]
        ScriptExec["Backend/Frontend Script Execution"]
    end

    IV -->|Connects to| WS
    IV -->|Evaluates expr| EL
    RC -->|Triggers execution| ScriptExec
    ScriptExec --> WS
```
Sources: [frontend/src/lib/components/apps/components/helpers/InputValue.svelte:79-150](), [frontend/src/lib/components/apps/components/helpers/RunnableComponent.svelte:1-100](), [frontend/src/lib/components/apps/components/helpers/eval.ts:104-140]()

For runnable components (where `componentInput.type === 'runnable'`), `RunnableComponent.svelte` coordinates execution against backend scripts or flows, handling loading states, job polling via `JobLoader.svelte`, and output transformation [frontend/src/lib/components/apps/components/helpers/RunnableComponent.svelte:40-231]().

Sources: [frontend/src/lib/components/apps/components/helpers/InputValue.svelte:1-350](), [frontend/src/lib/components/apps/components/helpers/RunnableComponent.svelte:1-300]()

## Inline Script Editing and Expressions

The App Editor supports inline expressions and frontend JavaScript scripts evaluated via `eval_like()` in `eval.ts` [frontend/src/lib/components/apps/components/helpers/eval.ts:104-190](). These scripts have access to global context, component outputs, and application state through proxies:

- **State Proxy**: Allows mutating local application state (`state.foo = bar`) which automatically triggers reactive updates across dependent components [frontend/src/lib/components/apps/components/helpers/eval.ts:137-170]().
- **Context Helpers**: Provide built-in methods for navigation (`goto`), modal management (`openModal`, `closeModal`), and toast notifications (`showToast`) [frontend/src/lib/components/apps/components/helpers/eval.ts:195-245]().

Sources: [frontend/src/lib/components/apps/components/helpers/eval.ts:1-246](), [frontend/src/lib/components/apps/editor/settingsPanel/ComponentPanel.svelte:160-202]()

## App Deployment and Version Control

The editor includes built-in state persistence via browser local storage autosaves, version-controlled drafts, and deployment flows [frontend/src/lib/components/apps/editor/AppEditor.svelte:115-150](). When deploying an application, `AppEditorHeader.svelte` checks for upstream conflicts against deployed baselines and supports override confirmations before pushing updates to the backend API [frontend/src/lib/components/apps/editor/AppEditorHeader.svelte:204-303]().

- For advanced raw code UI builders, custom bundle files (`files`), and persistent session runtimes, see [Raw Apps and Sessions](#4.2.2).

Sources: [frontend/src/lib/components/apps/editor/AppEditor.svelte:115-150](), [frontend/src/lib/components/apps/editor/AppEditorHeader.svelte:204-303]()

---

# Page: App Components Library

# App Components Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/.sqlx/query-f74589aaa72d0eb9f44157cc60eb121e63a7f31ed849834bb8ac9e8c726e81f1.json](backend/.sqlx/query-f74589aaa72d0eb9f44157cc60eb121e63a7f31ed849834bb8ac9e8c726e81f1.json)
- [backend/migrations/20250116154037_cloud_team_threshold_alert.down.sql](backend/migrations/20250116154037_cloud_team_threshold_alert.down.sql)
- [backend/migrations/20250116154037_cloud_team_threshold_alert.up.sql](backend/migrations/20250116154037_cloud_team_threshold_alert.up.sql)
- [frontend/res.json](frontend/res.json)
- [frontend/src/lib/components/FlowStatusWaitingForEvents.svelte](frontend/src/lib/components/FlowStatusWaitingForEvents.svelte)
- [frontend/src/lib/components/MarkupApprovalGate.svelte](frontend/src/lib/components/MarkupApprovalGate.svelte)
- [frontend/src/lib/components/Range.svelte](frontend/src/lib/components/Range.svelte)
- [frontend/src/lib/components/apps/components/display/AppDisplayComponent.svelte](frontend/src/lib/components/apps/components/display/AppDisplayComponent.svelte)
- [frontend/src/lib/components/apps/components/display/AppDisplayComponentByJobId.svelte](frontend/src/lib/components/apps/components/display/AppDisplayComponentByJobId.svelte)
- [frontend/src/lib/components/apps/components/display/AppHtml.svelte](frontend/src/lib/components/apps/components/display/AppHtml.svelte)
- [frontend/src/lib/components/apps/components/display/AppIcon.svelte](frontend/src/lib/components/apps/components/display/AppIcon.svelte)
- [frontend/src/lib/components/apps/components/display/AppJobIdFlowStatus.svelte](frontend/src/lib/components/apps/components/display/AppJobIdFlowStatus.svelte)
- [frontend/src/lib/components/apps/components/display/AppJobIdLogComponent.svelte](frontend/src/lib/components/apps/components/display/AppJobIdLogComponent.svelte)
- [frontend/src/lib/components/apps/components/display/AppMarkdown.svelte](frontend/src/lib/components/apps/components/display/AppMarkdown.svelte)
- [frontend/src/lib/components/apps/components/display/AppText.svelte](frontend/src/lib/components/apps/components/display/AppText.svelte)
- [frontend/src/lib/components/apps/components/display/dbtable/AppDbExplorer.svelte](frontend/src/lib/components/apps/components/display/dbtable/AppDbExplorer.svelte)
- [frontend/src/lib/components/apps/components/display/dbtable/DbExplorerCount.svelte](frontend/src/lib/components/apps/components/display/dbtable/DbExplorerCount.svelte)
- [frontend/src/lib/components/apps/components/display/dbtable/DeleteRow.svelte](frontend/src/lib/components/apps/components/display/dbtable/DeleteRow.svelte)
- [frontend/src/lib/components/apps/components/display/dbtable/InsertRow.svelte](frontend/src/lib/components/apps/components/display/dbtable/InsertRow.svelte)
- [frontend/src/lib/components/apps/components/display/dbtable/InsertRowRunnable.svelte](frontend/src/lib/components/apps/components/display/dbtable/InsertRowRunnable.svelte)
- [frontend/src/lib/components/apps/components/display/dbtable/UpdateCell.svelte](frontend/src/lib/components/apps/components/display/dbtable/UpdateCell.svelte)
- [frontend/src/lib/components/apps/components/display/dbtable/queries/count.ts](frontend/src/lib/components/apps/components/display/dbtable/queries/count.ts)
- [frontend/src/lib/components/apps/components/display/dbtable/queries/delete.ts](frontend/src/lib/components/apps/components/display/dbtable/queries/delete.ts)
- [frontend/src/lib/components/apps/components/display/dbtable/queries/insert.ts](frontend/src/lib/components/apps/components/display/dbtable/queries/insert.ts)
- [frontend/src/lib/components/apps/components/display/dbtable/queries/select.ts](frontend/src/lib/components/apps/components/display/dbtable/queries/select.ts)
- [frontend/src/lib/components/apps/components/display/dbtable/queries/update.ts](frontend/src/lib/components/apps/components/display/dbtable/queries/update.ts)
- [frontend/src/lib/components/apps/components/display/dbtable/utils.ts](frontend/src/lib/components/apps/components/display/dbtable/utils.ts)
- [frontend/src/lib/components/apps/components/display/table/AppTable.svelte](frontend/src/lib/components/apps/components/display/table/AppTable.svelte)
- [frontend/src/lib/components/apps/components/inputs/AppSelect.svelte](frontend/src/lib/components/apps/components/inputs/AppSelect.svelte)
- [frontend/src/lib/components/apps/components/inputs/AppSelectTab.svelte](frontend/src/lib/components/apps/components/inputs/AppSelectTab.svelte)
- [frontend/src/lib/components/apps/components/layout/AppTabs.svelte](frontend/src/lib/components/apps/components/layout/AppTabs.svelte)
- [frontend/src/lib/components/apps/editor/settingsPanel/ArrayStaticInputEditor.svelte](frontend/src/lib/components/apps/editor/settingsPanel/ArrayStaticInputEditor.svelte)
- [frontend/src/lib/components/apps/editor/settingsPanel/CSSMigrationModal.svelte](frontend/src/lib/components/apps/editor/settingsPanel/CSSMigrationModal.svelte)
- [frontend/src/lib/components/apps/editor/settingsPanel/GridNavbar.svelte](frontend/src/lib/components/apps/editor/settingsPanel/GridNavbar.svelte)
- [frontend/src/lib/components/apps/editor/settingsPanel/GridTab.svelte](frontend/src/lib/components/apps/editor/settingsPanel/GridTab.svelte)
- [frontend/src/lib/components/apps/editor/settingsPanel/GridTabDisabled.svelte](frontend/src/lib/components/apps/editor/settingsPanel/GridTabDisabled.svelte)
- [frontend/src/lib/components/apps/editor/settingsPanel/QuickAddColumn.svelte](frontend/src/lib/components/apps/editor/settingsPanel/QuickAddColumn.svelte)
- [frontend/src/lib/components/apps/editor/settingsPanel/SubTypeEditor.svelte](frontend/src/lib/components/apps/editor/settingsPanel/SubTypeEditor.svelte)
- [frontend/src/lib/components/apps/editor/settingsPanel/TableActions.svelte](frontend/src/lib/components/apps/editor/settingsPanel/TableActions.svelte)
- [frontend/src/lib/components/apps/editor/settingsPanel/inputEditor/ColorInput.svelte](frontend/src/lib/components/apps/editor/settingsPanel/inputEditor/ColorInput.svelte)
- [frontend/src/lib/components/apps/editor/settingsPanel/inputEditor/StaticInputEditor.svelte](frontend/src/lib/components/apps/editor/settingsPanel/inputEditor/StaticInputEditor.svelte)
- [frontend/src/lib/components/apps/editor/settingsPanel/secondaryMenu/SecondaryMenu.svelte](frontend/src/lib/components/apps/editor/settingsPanel/secondaryMenu/SecondaryMenu.svelte)
- [frontend/src/lib/components/apps/inputType.ts](frontend/src/lib/components/apps/inputType.ts)
- [frontend/src/lib/components/apps/markupTrust.ts](frontend/src/lib/components/apps/markupTrust.ts)
- [frontend/src/lib/components/common/CloseButton.svelte](frontend/src/lib/components/common/CloseButton.svelte)
- [frontend/src/lib/components/common/drawer/DrawerContent.svelte](frontend/src/lib/components/common/drawer/DrawerContent.svelte)
- [frontend/src/lib/components/common/seconds/SecondsInput.svelte](frontend/src/lib/components/common/seconds/SecondsInput.svelte)
- [frontend/src/lib/components/flows/content/McpToolEditor.svelte](frontend/src/lib/components/flows/content/McpToolEditor.svelte)
- [frontend/src/lib/components/select/DraggableTags.svelte](frontend/src/lib/components/select/DraggableTags.svelte)
- [frontend/src/lib/components/select/MultiSelect.svelte](frontend/src/lib/components/select/MultiSelect.svelte)
- [frontend/src/lib/components/select/Select.svelte](frontend/src/lib/components/select/Select.svelte)
- [frontend/src/lib/components/select/SelectDropdown.svelte](frontend/src/lib/components/select/SelectDropdown.svelte)
- [frontend/src/lib/components/select/utils.svelte.ts](frontend/src/lib/components/select/utils.svelte.ts)

</details>



## Purpose and Scope
This page catalogs the runtime components available within Windmill's visual application builder. These components represent the building blocks of user-facing web applications created inside Windmill, covering form inputs, select controls, advanced grid/table viewers, charts, content display elements, layout containers, decision trees, and database exploration utilities.

---

## 1. Input and Select Components
Input components allow users to pass values into application state, scripts, or flows. Select components handle option picking, supporting local static definitions, dynamic remote fetching, creation of on-the-fly values, and grouping.

- `AppSelect.svelte` (`frontend/src/lib/components/apps/components/inputs/AppSelect.svelte`): Manages option selection lists, binding selected items into the application's global `worldStore` and handling local states like `listItems`, option filtering via `onFilter`, and custom creation flags.
- `Select.svelte` (`frontend/src/lib/components/select/Select.svelte`) and `SelectDropdown.svelte` (`frontend/src/lib/components/select/SelectDropdown.svelte`): Provide the core dropdown primitives using contenteditable text inputs or clickable triggers, arrow-key keyboard navigation, grouping (`groupBy`), sorting (`sortBy`), and portal rendering configuration.

```mermaid
graph TD
    A[AppSelect.svelte] -->|Uses| B[Select.svelte]
    B -->|Renders| C[SelectDropdown.svelte]
    C -->|Processes items via| D[utils.svelte.ts]
    C -->|Handles key navigation & selection| E[OnSelectValue callback]
    
    subgraph Natural Language Space
        N1["Select Component"]
    end
    subgraph Code Entity Space
        N1 -.-> A
        N1 -.-> B
    end
```
*Sources: `frontend/src/lib/components/apps/components/inputs/AppSelect.svelte`, `frontend/src/lib/components/select/Select.svelte`, `frontend/src/lib/components/select/SelectDropdown.svelte`*

---

## 2. Tables and Ag-Grid
Windmill offers standard tabular presentation via TanStack Table as well as enterprise/explorer features via Ag-Grid for massive data handling, infinite scrolling, and direct table editing.

- `AppTable.svelte` (`frontend/src/lib/components/apps/components/display/table/AppTable.svelte`): Implements Svelte 5 wrappers around TanStack Table (`@tanstack/svelte-table`), managing row selection indices, pagination states, search filtering across rows, and dynamic column definitions.
- `TableActions.svelte` (`frontend/src/lib/components/apps/editor/settingsPanel/TableActions.svelte`): Allows configuration and reordering of action buttons attached to tables using `@windmill-labs/svelte-dnd-action`.

```mermaid
graph TD
    A[AppTable.svelte] -->|Creates table instance| B[createSvelteTable]
    A -->|Renders rows/cells via| C[flexRender]
    D[TableActions.svelte] -->|Reorders buttons with| E[svelte-dnd-action]

    subgraph Natural Language Space
        N1["Table Component & Actions"]
    end
    subgraph Code Entity Space
        N1 -.-> A
        N1 -.-> D
    end
```
*Sources: `frontend/src/lib/components/apps/components/display/table/AppTable.svelte`, `frontend/src/lib/components/apps/editor/settingsPanel/TableActions.svelte`*

---

## 3. Database Explorer & DBTable Utilities
The Database Explorer suite offers live inspection, editing, and querying of relational databases (PostgreSQL, MySQL, MS SQL, Snowflake, BigQuery, DuckDB) and Ducklake/datatables directly within apps.

- `AppDbExplorer.svelte` (`frontend/src/lib/components/apps/components/display/dbtable/AppDbExplorer.svelte`): Orchestrates schema extraction, resource binding, cell updating (`UpdateCell.svelte`), row insertion (`InsertRow.svelte`), and row deletion (`DeleteRow.svelte`).
- `utils.ts` (`frontend/src/lib/components/apps/components/display/dbtable/utils.ts`): Defines schema metadata types (`TableMetadata`, `ColumnDef`, `ColumnIdentity`) and fallback introspection queries for engines like PostgreSQL, MySQL, Snowflake, and BigQuery.
- `InsertRow.svelte` (`frontend/src/lib/components/apps/components/display/dbtable/InsertRow.svelte`): Leverages Wasm SQL datatype parsers (`windmill-sql-datatype-parser-wasm`) to map database column definitions into dynamic `SchemaForm` inputs.

```mermaid
graph TD
    A[AppDbExplorer.svelte] -->|Fetches metadata via| B[metadata.ts]
    A -->|Uses queries from| C[utils.ts]
    A -->|Handles row modification| D[UpdateCell.svelte]
    A -->|Handles row insertion| E[InsertRow.svelte]
    E -->|Parses SQL types using| F[windmill-sql-datatype-parser-wasm]

    subgraph Natural Language Space
        N1["Database Explorer Runtime"]
    end
    subgraph Code Entity Space
        N1 -.-> A
        N1 -.-> E
    end
```
*Sources: `frontend/src/lib/components/apps/components/display/dbtable/AppDbExplorer.svelte`, `frontend/src/lib/components/apps/components/display/dbtable/utils.ts`, `frontend/src/lib/components/apps/components/display/dbtable/InsertRow.svelte`*

---

## 4. Layout Containers
Layout components dictate how sub-components and grids are arranged and displayed.

- `AppTabs.svelte` (`frontend/src/lib/components/apps/components/layout/AppTabs.svelte`): Manages tab switching, hidden/disabled tab evaluation expressions via `InputValue`, keyboard navigation controls (`left`, `right`, `setTab`), and syncs focused grid indices with `$focusedGrid`.

```mermaid
graph TD
    A[AppTabs.svelte] -->|Resolves tab state via| B[InputValue.svelte]
    A -->|Updates grid context| C[focusedGrid store]
    A -->|Renders UI primitive| D[Tabs & Tab components]

    subgraph Natural Language Space
        N1["Tabs Layout Container"]
    end
    subgraph Code Entity Space
        N1 -.-> A
    end
```
*Sources: `frontend/src/lib/components/apps/components/layout/AppTabs.svelte`*

---

## 5. Summary of Component Categories
The app components library is organized into the following logical groups:

| Category | Key Components / Files | Role & Capabilities |
| :--- | :--- | :--- |
| **Inputs & Selects** | `AppSelect.svelte`, `Select.svelte`, `SelectDropdown.svelte` | Value picking, dropdowns, keyboard navigation, autocomplete, tag creation. |
| **Tables & Grids** | `AppTable.svelte`, `TableActions.svelte` | TanStack-based data grids, custom cell renderers, row selection, action button bars. |
| **Database Explorer** | `AppDbExplorer.svelte`, `InsertRow.svelte`, `UpdateCell.svelte` | Introspection, live CRUD operations on SQL/DuckDB/Ducklake sources. |
| **Layout Containers** | `AppTabs.svelte`, `RowWrapper.svelte` | Tabbed navigation, grid sub-containers, multi-view layout switching. |
| **Display & Charts** | `AppMarkdown.svelte`, `AppHtml.svelte`, `AppText.svelte` | Markdown rendering, HTML sanitization, text and media presentation. |

*Sources: `frontend/src/lib/components/apps/components/inputs/AppSelect.svelte`, `frontend/src/lib/components/apps/components/display/table/AppTable.svelte`, `frontend/src/lib/components/apps/components/display/dbtable/AppDbExplorer.svelte`, `frontend/src/lib/components/apps/components/layout/AppTabs.svelte`*

---

# Page: Raw Apps and Sessions

# Raw Apps and Sessions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/migrations/20260929092707_workspace_fork_creation.down.sql](backend/migrations/20260929092707_workspace_fork_creation.down.sql)
- [backend/migrations/20260929092707_workspace_fork_creation.up.sql](backend/migrations/20260929092707_workspace_fork_creation.up.sql)
- [backend/windmill-api-integration-tests/tests/fork_background.rs](backend/windmill-api-integration-tests/tests/fork_background.rs)
- [backend/windmill-api/src/apps_raw_bundler.ts](backend/windmill-api/src/apps_raw_bundler.ts)
- [backend/windmill-api/src/static_assets.rs](backend/windmill-api/src/static_assets.rs)
- [cli/src/commands/app/bundle.ts](cli/src/commands/app/bundle.ts)
- [cli/src/commands/app/bundle_command.ts](cli/src/commands/app/bundle_command.ts)
- [cli/test/raw_app_svelte_compiler_resolution_unit.test.ts](cli/test/raw_app_svelte_compiler_resolution_unit.test.ts)
- [frontend/scripts/ui_builder_artifact.json](frontend/scripts/ui_builder_artifact.json)
- [frontend/scripts/untar_ui_builder.js](frontend/scripts/untar_ui_builder.js)
- [frontend/serve_ui_builder.sh](frontend/serve_ui_builder.sh)
- [frontend/src/lib/components/CenteredModal.svelte](frontend/src/lib/components/CenteredModal.svelte)
- [frontend/src/lib/components/Login.svelte](frontend/src/lib/components/Login.svelte)
- [frontend/src/lib/components/RunButton.svelte](frontend/src/lib/components/RunButton.svelte)
- [frontend/src/lib/components/copilot/chat/HistoryManager.svelte.ts](frontend/src/lib/components/copilot/chat/HistoryManager.svelte.ts)
- [frontend/src/lib/components/copilot/chat/HistoryManager.test.ts](frontend/src/lib/components/copilot/chat/HistoryManager.test.ts)
- [frontend/src/lib/components/copilot/chat/WebSearchSourcesDisplay.svelte](frontend/src/lib/components/copilot/chat/WebSearchSourcesDisplay.svelte)
- [frontend/src/lib/components/copilot/chat/app/core.test.ts](frontend/src/lib/components/copilot/chat/app/core.test.ts)
- [frontend/src/lib/components/copilot/chat/app/core.ts](frontend/src/lib/components/copilot/chat/app/core.ts)
- [frontend/src/lib/components/copilot/chat/global/rawAppBundlerBridge.ts](frontend/src/lib/components/copilot/chat/global/rawAppBundlerBridge.ts)
- [frontend/src/lib/components/flow_builder.ts](frontend/src/lib/components/flow_builder.ts)
- [frontend/src/lib/components/raw_apps/RawAppBackgroundRunner.svelte](frontend/src/lib/components/raw_apps/RawAppBackgroundRunner.svelte)
- [frontend/src/lib/components/raw_apps/RawAppEditor.svelte](frontend/src/lib/components/raw_apps/RawAppEditor.svelte)
- [frontend/src/lib/components/raw_apps/RawAppHistoryList.svelte](frontend/src/lib/components/raw_apps/RawAppHistoryList.svelte)
- [frontend/src/lib/components/raw_apps/RawAppHistoryManager.svelte.ts](frontend/src/lib/components/raw_apps/RawAppHistoryManager.svelte.ts)
- [frontend/src/lib/components/raw_apps/RawAppPreview.svelte](frontend/src/lib/components/raw_apps/RawAppPreview.svelte)
- [frontend/src/lib/components/raw_apps/RawAppTemplatePicker.svelte](frontend/src/lib/components/raw_apps/RawAppTemplatePicker.svelte)
- [frontend/src/lib/components/raw_apps/dataTableRefUtils.test.ts](frontend/src/lib/components/raw_apps/dataTableRefUtils.test.ts)
- [frontend/src/lib/components/raw_apps/dataTableRefUtils.ts](frontend/src/lib/components/raw_apps/dataTableRefUtils.ts)
- [frontend/src/lib/components/raw_apps/templates.ts](frontend/src/lib/components/raw_apps/templates.ts)
- [frontend/src/lib/components/raw_apps/utils.test.ts](frontend/src/lib/components/raw_apps/utils.test.ts)
- [frontend/src/lib/components/raw_apps/utils.ts](frontend/src/lib/components/raw_apps/utils.ts)
- [frontend/src/lib/components/script_builder.ts](frontend/src/lib/components/script_builder.ts)
- [frontend/src/lib/components/sessions/FlowEditorView.svelte](frontend/src/lib/components/sessions/FlowEditorView.svelte)
- [frontend/src/lib/components/sessions/PreviewTabHost.svelte](frontend/src/lib/components/sessions/PreviewTabHost.svelte)
- [frontend/src/lib/components/sessions/RawAppEditorView.svelte](frontend/src/lib/components/sessions/RawAppEditorView.svelte)
- [frontend/src/lib/components/sessions/ScriptEditorView.svelte](frontend/src/lib/components/sessions/ScriptEditorView.svelte)
- [frontend/src/lib/components/sessions/SessionEditorTarget.svelte](frontend/src/lib/components/sessions/SessionEditorTarget.svelte)
- [frontend/src/lib/components/sessions/SessionPicker.svelte](frontend/src/lib/components/sessions/SessionPicker.svelte)
- [frontend/src/lib/components/sessions/SessionWrapper.svelte](frontend/src/lib/components/sessions/SessionWrapper.svelte)
- [frontend/src/lib/components/sessions/previewRouter.test.ts](frontend/src/lib/components/sessions/previewRouter.test.ts)
- [frontend/src/lib/components/sessions/previewRouter.ts](frontend/src/lib/components/sessions/previewRouter.ts)
- [frontend/src/lib/components/sessions/sessionPreviewTabs.svelte.ts](frontend/src/lib/components/sessions/sessionPreviewTabs.svelte.ts)
- [frontend/src/lib/components/sessions/sessionPreviewTabs.test.ts](frontend/src/lib/components/sessions/sessionPreviewTabs.test.ts)
- [frontend/src/lib/components/sessions/sessionRuntime.svelte.ts](frontend/src/lib/components/sessions/sessionRuntime.svelte.ts)
- [frontend/src/lib/components/sessions/sessionState.svelte.ts](frontend/src/lib/components/sessions/sessionState.svelte.ts)
- [frontend/src/lib/components/sessions/sessionState.test.ts](frontend/src/lib/components/sessions/sessionState.test.ts)
- [frontend/src/lib/components/sessions/sessionStateIndexedDb.test.ts](frontend/src/lib/components/sessions/sessionStateIndexedDb.test.ts)
- [frontend/src/lib/components/sessions/sessionSwitch.svelte.ts](frontend/src/lib/components/sessions/sessionSwitch.svelte.ts)
- [frontend/src/lib/components/sessions/sessionUnread.svelte.ts](frontend/src/lib/components/sessions/sessionUnread.svelte.ts)
- [frontend/src/lib/components/waitJob.ts](frontend/src/lib/components/waitJob.ts)
- [frontend/src/lib/rawAppWmillTs.ts](frontend/src/lib/rawAppWmillTs.ts)
- [frontend/src/lib/sharedUtils.ts](frontend/src/lib/sharedUtils.ts)
- [frontend/src/lib/userDraft.svelte.ts](frontend/src/lib/userDraft.svelte.ts)
- [frontend/src/lib/utils/forkCreation.ts](frontend/src/lib/utils/forkCreation.ts)
- [frontend/src/routes/(root)/(logged)/sessions/+page.svelte](frontend/src/routes/(root)/(logged)/sessions/+page.svelte)
- [frontend/src/routes/(root)/(logged)/user/(user)/login/+page.svelte](frontend/src/routes/(root)/(logged)/user/(user)/login/+page.svelte)
- [frontend/static/robots.txt](frontend/static/robots.txt)
- [frontend/use_latest_ui_builder.sh](frontend/use_latest_ui_builder.sh)
- [frontend/vite.config.js](frontend/vite.config.js)

</details>



This page documents Windmill’s code-based raw application editor, the bundled UI builder architecture, raw app runnables with dependency resolution, and the sessions runtime handling preview routing, multi-tab layout, and state persistence.

---

## 1. Raw App Editor and UI Builder Integration

The raw app editor provides an integrated environment for building code-based custom applications using a bundled frontend UI builder. Rather than legacy drag-and-drop models, raw apps combine a front-end UI bundle (`ui_builder/app-preview.html`) with server-side runnables and data binding configurations [frontend/src/lib/components/raw_apps/RawAppEditor.svelte:1-165](), [frontend/vite.config.js:15-21]().

The UI builder artifact is fetched and unpacked during setup via post-install tooling defined in `frontend/scripts/untar_ui_builder.js:1-51` using descriptors pinned in `frontend/scripts/ui_builder_artifact.json:1-5`(). 

The backend serves the UI builder preview asset via `backend/windmill-api/src/static_assets.rs:29-46`(), applying strict Content Security Policy (CSP) sandboxing headers to guarantee execution isolation [backend/windmill-api/src/static_assets.rs:109-116]().

```mermaid
graph TD
  A["StaticFile Router\n(backend/windmill-api/src/static_assets.rs:29)"] --> B["Asset::get\n(ui_builder/app-preview.html)"]
  B --> C["Response Header Injection\n(static_assets.rs:109)"]
  C --> D["Sandbox Policy\n(allow-scripts allow-forms allow-popups)"]
  D --> E["RawAppEditor.svelte\n(IFrame Host)"]

  style A fill:none,stroke:#000,stroke-width:1px
  style B fill:none,stroke:#000,stroke-width:1px
  style C fill:none,stroke:#000,stroke-width:1px
  style D fill:none,stroke:#000,stroke-width:1px
  style E fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: Code-to-System Mapping for Raw App Static Asset Delivery and Sandboxed Iframe Embedding.*

Sources: `frontend/src/lib/components/raw_apps/RawAppEditor.svelte:1-165`, `frontend/scripts/untar_ui_builder.js:1-51`, `backend/windmill-api/src/static_assets.rs:29-116`

---

## 2. Raw App Runnables and Module Bundling

Raw apps support backend runnables and inline scripts written in Python (`python3`) or TypeScript (`bun`, `bunnative`) [frontend/src/lib/components/raw_apps/utils.ts:1-25](). 

### Module Resolution and Sibling Imports

The frontend parses sibling imports inside inline scripts (`utils.ts`) to bundle dependent modules for the UI preview environment [frontend/src/lib/components/raw_apps/utils.ts:27-62](). The function `rawAppPreviewModules` recursively resolves dependencies (e.g. `./<id>` in TypeScript or `from .<id> import` in Python) into a dictionary of `ScriptModule` entries:

```typescript
export function rawAppPreviewModules(
	runnables: Record<string, Runnable>,
	id: string
): Record<string, ScriptModule> | undefined
```
*(Cited from `frontend/src/lib/components/raw_apps/utils.ts:41-44`)*

### Diff Noise Stripping

When comparing current editor state against deployed baseline values, metadata and build lock properties are normalized via `stripRawAppDiffNoise` to prevent false positive diff indicators [frontend/src/lib/components/raw_apps/utils.ts:89-109]().

```mermaid
graph TD
  A["RawAppEditor.svelte\n(Editor State Change)"] --> B["stripRawAppDiffNoise\n(utils.ts:89)"]
  B --> C["Remove RAW_APP_DEPLOYED_METADATA_KEYS\n(utils.ts:66)"]
  B --> D["Clear InlineScript.lock\n(utils.ts:101)"]
  B --> E["Normalize RawAppData\n(utils.ts:107)"]
  C --> F["DiffDrawer.svelte\n(Clean Diff View)"]
  D --> F
  E --> F

  style A fill:none,stroke:#000,stroke-width:1px
  style B fill:none,stroke:#000,stroke-width:1px
  style C fill:none,stroke:#000,stroke-width:1px
  style D fill:none,stroke:#000,stroke-width:1px
  style E fill:none,stroke:#000,stroke-width:1px
  style F fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Data Flow for Diff Normalization in Raw App Editing.*

Sources: `frontend/src/lib/components/raw_apps/utils.ts:1-109`

---

## 3. Sessions Runtime and Preview Routing

The sessions subsystem (`frontend/src/lib/components/sessions/`) manages multi-tab editing environments, isolated preview routing, and asynchronous synchronization across workspace forks.

### Session State and Target Management

Sessions are tracked via reactive state structures (`sessionState.svelte.ts`), associating session identifiers with `SessionTarget` definitions (scripts, flows, raw apps, or data pipelines) [frontend/src/lib/components/sessions/sessionState.svelte.ts:52-56](). 

```typescript
export type SessionTarget = { kind: 'flow' | 'script' | 'raw_app' | 'pipeline'; path: string }
```
*(Cited from `frontend/src/lib/components/sessions/sessionState.svelte.ts:56`)*

### Preview Router and Slot Resolution

The preview router (`previewRouter.ts`) maps preview targets (`PreviewTarget`) to internal iframe URLs or specialized editor hosts [frontend/src/lib/components/sessions/previewRouter.ts:85-107](). It handles item modes (`edit` vs `view`), version pinning (`ArtifactVersionTarget`), and context parameters like `pendingRunId` for interactive chat run forms [frontend/src/lib/components/sessions/previewRouter.ts:74-107]().

```typescript
export type PreviewTarget =
	| { type: 'page'; href: string; label: string }
	| {
			type: 'item'
			item: WorkspaceItem
			mode?: PreviewItemMode
			version?: string
			pendingRunId?: string
	  }
	| { type: 'artifact'; id: string; name: string; version?: ArtifactVersionTarget }
	| { type: 'runform'; toolCallId: string; label: string }
	| { type: 'pageitem'; ref: PageItemRef }
```
*(Cited from `frontend/src/lib/components/sessions/previewRouter.ts:85-107`)*

Sources: `frontend/src/lib/components/sessions/sessionState.svelte.ts:1-145`, `frontend/src/lib/components/sessions/previewRouter.ts:1-168`, `frontend/src/lib/components/sessions/sessionRuntime.svelte.ts:1-179`

---

## 4. State Persistence and Fork Management

Sessions maintain persistence across browser restarts utilizing local IndexedDB stores (`userScopedDb`) backed by session mirroring signals [frontend/src/lib/components/sessions/sessionState.svelte.ts:25-36]().

Workspace operations within sessions support pre-send draft workspaces (`pending_workspace_id`) and deferred fork creation (`PendingFork`), preventing orphan workspaces when users cancel uncommitted edits [frontend/src/lib/components/sessions/sessionState.svelte.ts:73-103]().

```typescript
export type PendingFork = {
	parent_workspace_id: string
	id: string
	name: string
	creation_id?: string
}
```
*(Cited from `frontend/src/lib/components/sessions/sessionState.svelte.ts:73-83`)*

Sources: `frontend/src/lib/components/sessions/sessionState.svelte.ts:25-103`

---

# Page: Schema and Forms System

# Schema and Forms System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/lib/common.ts](frontend/src/lib/common.ts)
- [frontend/src/lib/components/AppConnectDrawer.svelte](frontend/src/lib/components/AppConnectDrawer.svelte)
- [frontend/src/lib/components/AppConnectLightweightResourcePicker.svelte](frontend/src/lib/components/AppConnectLightweightResourcePicker.svelte)
- [frontend/src/lib/components/ArgInput.svelte](frontend/src/lib/components/ArgInput.svelte)
- [frontend/src/lib/components/ArrayTypeNarrowing.svelte](frontend/src/lib/components/ArrayTypeNarrowing.svelte)
- [frontend/src/lib/components/AssignableTags.svelte](frontend/src/lib/components/AssignableTags.svelte)
- [frontend/src/lib/components/AssignableTagsInner.svelte](frontend/src/lib/components/AssignableTagsInner.svelte)
- [frontend/src/lib/components/DateInput.svelte](frontend/src/lib/components/DateInput.svelte)
- [frontend/src/lib/components/DateTimeInput.svelte](frontend/src/lib/components/DateTimeInput.svelte)
- [frontend/src/lib/components/EditableSchemaForm.svelte](frontend/src/lib/components/EditableSchemaForm.svelte)
- [frontend/src/lib/components/InputTransformForm.svelte](frontend/src/lib/components/InputTransformForm.svelte)
- [frontend/src/lib/components/InputTransformSchemaForm.svelte](frontend/src/lib/components/InputTransformSchemaForm.svelte)
- [frontend/src/lib/components/JobLoader.svelte](frontend/src/lib/components/JobLoader.svelte)
- [frontend/src/lib/components/JsonEditor.svelte](frontend/src/lib/components/JsonEditor.svelte)
- [frontend/src/lib/components/JsonInputs.svelte](frontend/src/lib/components/JsonInputs.svelte)
- [frontend/src/lib/components/MapResult.svelte](frontend/src/lib/components/MapResult.svelte)
- [frontend/src/lib/components/ModulePreviewForm.svelte](frontend/src/lib/components/ModulePreviewForm.svelte)
- [frontend/src/lib/components/ModuleTest.svelte](frontend/src/lib/components/ModuleTest.svelte)
- [frontend/src/lib/components/ObjectResourceInput.svelte](frontend/src/lib/components/ObjectResourceInput.svelte)
- [frontend/src/lib/components/ResourcePicker.svelte](frontend/src/lib/components/ResourcePicker.svelte)
- [frontend/src/lib/components/ResourceTypePicker.svelte](frontend/src/lib/components/ResourceTypePicker.svelte)
- [frontend/src/lib/components/RunForm.svelte](frontend/src/lib/components/RunForm.svelte)
- [frontend/src/lib/components/RunFormAdvancedPopup.svelte](frontend/src/lib/components/RunFormAdvancedPopup.svelte)
- [frontend/src/lib/components/S3ObjectPicker.svelte](frontend/src/lib/components/S3ObjectPicker.svelte)
- [frontend/src/lib/components/SchemaForm.svelte](frontend/src/lib/components/SchemaForm.svelte)
- [frontend/src/lib/components/ScriptSchema.svelte](frontend/src/lib/components/ScriptSchema.svelte)
- [frontend/src/lib/components/StringTypeNarrowing.svelte](frontend/src/lib/components/StringTypeNarrowing.svelte)
- [frontend/src/lib/components/WorkerTagPicker.svelte](frontend/src/lib/components/WorkerTagPicker.svelte)
- [frontend/src/lib/components/WorkerTagSelect.svelte](frontend/src/lib/components/WorkerTagSelect.svelte)
- [frontend/src/lib/components/apps/components/buttons/AppSchemaForm.svelte](frontend/src/lib/components/apps/components/buttons/AppSchemaForm.svelte)
- [frontend/src/lib/components/apps/components/display/AppImage.svelte](frontend/src/lib/components/apps/components/display/AppImage.svelte)
- [frontend/src/lib/components/apps/components/display/AppMap.svelte](frontend/src/lib/components/apps/components/display/AppMap.svelte)
- [frontend/src/lib/components/apps/components/display/AppPdf.svelte](frontend/src/lib/components/apps/components/display/AppPdf.svelte)
- [frontend/src/lib/components/apps/components/inputs/AppDateInput.svelte](frontend/src/lib/components/apps/components/inputs/AppDateInput.svelte)
- [frontend/src/lib/components/apps/components/inputs/AppDateTimeInput.svelte](frontend/src/lib/components/apps/components/inputs/AppDateTimeInput.svelte)
- [frontend/src/lib/components/apps/components/inputs/AppFileInput.svelte](frontend/src/lib/components/apps/components/inputs/AppFileInput.svelte)
- [frontend/src/lib/components/apps/components/inputs/AppNumberInput.svelte](frontend/src/lib/components/apps/components/inputs/AppNumberInput.svelte)
- [frontend/src/lib/components/apps/components/inputs/AppS3FileInput.svelte](frontend/src/lib/components/apps/components/inputs/AppS3FileInput.svelte)
- [frontend/src/lib/components/apps/components/inputs/AppTextInput.svelte](frontend/src/lib/components/apps/components/inputs/AppTextInput.svelte)
- [frontend/src/lib/components/apps/components/inputs/AppTimeInput.svelte](frontend/src/lib/components/apps/components/inputs/AppTimeInput.svelte)
- [frontend/src/lib/components/apps/components/inputs/currency/AppCurrencyInput.svelte](frontend/src/lib/components/apps/components/inputs/currency/AppCurrencyInput.svelte)
- [frontend/src/lib/components/apps/editor/appUtilsS3.ts](frontend/src/lib/components/apps/editor/appUtilsS3.ts)
- [frontend/src/lib/components/common/calendarPicker/CalendarPicker.svelte](frontend/src/lib/components/common/calendarPicker/CalendarPicker.svelte)
- [frontend/src/lib/components/common/fileInput/FileInput.svelte](frontend/src/lib/components/common/fileInput/FileInput.svelte)
- [frontend/src/lib/components/common/fileUpload/FileUpload.svelte](frontend/src/lib/components/common/fileUpload/FileUpload.svelte)
- [frontend/src/lib/components/common/fileUpload/S3ArgInput.svelte](frontend/src/lib/components/common/fileUpload/S3ArgInput.svelte)
- [frontend/src/lib/components/details/FlowDetail.svelte](frontend/src/lib/components/details/FlowDetail.svelte)
- [frontend/src/lib/components/details/ScriptDetail.svelte](frontend/src/lib/components/details/ScriptDetail.svelte)
- [frontend/src/lib/components/display/PdfViewer.svelte](frontend/src/lib/components/display/PdfViewer.svelte)
- [frontend/src/lib/components/flows/FlowHistoryInner.svelte](frontend/src/lib/components/flows/FlowHistoryInner.svelte)
- [frontend/src/lib/components/flows/content/FlowModuleWorkerTagSelect.svelte](frontend/src/lib/components/flows/content/FlowModuleWorkerTagSelect.svelte)
- [frontend/src/lib/components/flows/propPicker/InputPickerInner.svelte](frontend/src/lib/components/flows/propPicker/InputPickerInner.svelte)
- [frontend/src/lib/components/flows/utils.svelte.ts](frontend/src/lib/components/flows/utils.svelte.ts)
- [frontend/src/lib/components/icons/WindmillIcon.svelte](frontend/src/lib/components/icons/WindmillIcon.svelte)
- [frontend/src/lib/components/icons/store.ts](frontend/src/lib/components/icons/store.ts)
- [frontend/src/lib/components/resourceTypeDisplay.ts](frontend/src/lib/components/resourceTypeDisplay.ts)
- [frontend/src/lib/components/resourceTypeMatchRank.test.ts](frontend/src/lib/components/resourceTypeMatchRank.test.ts)
- [frontend/src/lib/components/runs/NoWorkerWithTagWarning.svelte](frontend/src/lib/components/runs/NoWorkerWithTagWarning.svelte)
- [frontend/src/lib/components/schema/EditableSchemaDrawer.svelte](frontend/src/lib/components/schema/EditableSchemaDrawer.svelte)
- [frontend/src/lib/components/schema/EditableSchemaWrapper.svelte](frontend/src/lib/components/schema/EditableSchemaWrapper.svelte)
- [frontend/src/lib/components/schema/FlowPropertyEditor.svelte](frontend/src/lib/components/schema/FlowPropertyEditor.svelte)
- [frontend/src/lib/components/schema/PropertyEditor.svelte](frontend/src/lib/components/schema/PropertyEditor.svelte)
- [frontend/src/lib/components/schema/SchemaFormDND.svelte](frontend/src/lib/components/schema/SchemaFormDND.svelte)
- [frontend/src/lib/components/sessions/ItemViewerView.svelte](frontend/src/lib/components/sessions/ItemViewerView.svelte)

</details>



## Overview

The Schema and Forms System is Windmill's dynamic form generation and schema management infrastructure. It converts JSON Schema definitions into interactive UI forms and provides visual editors for creating and modifying schemas. This system powers input forms across scripts, flows, apps, and resources.

For information about script-specific schema handling, see Script and Flow Builders ([Script and Flow Builders](#4.1)). For app-specific form components, see App Editor ([App Editor](#4.2)).

Sources: [frontend/src/lib/components/ArgInput.svelte:1-194](), [frontend/src/lib/components/SchemaForm.svelte:1-126](), [frontend/src/lib/components/EditableSchemaForm.svelte:1-140]()

---

## Core Data Structures

### Schema Definition

Windmill uses an extended JSON Schema format defined in `SchemaProperty` and `Schema` types:

```typescript
interface SchemaProperty {
  type: string | undefined
  description?: string
  pattern?: string
  default?: any
  enum?: EnumType
  contentEncoding?: 'base64' | 'binary'
  format?: string
  items?: { type?, contentEncoding?, enum?, resourceType?, properties? }
  properties?: { [name: string]: SchemaProperty }
  required?: string[]
  showExpr?: string        // Conditional visibility
  oneOf?: SchemaProperty[] // Discriminated unions
  nullable?: boolean
  order?: string[]         // Property ordering
  // Windmill extensions
  password?: boolean
  dateFormat?: string
  'x-windmill-dyn-select-code'?: string  // Dynamic input code
  'x-windmill-dyn-select-lang'?: ScriptLang
}

interface Schema {
  $schema: string | undefined
  type: string
  properties: { [name: string]: SchemaProperty }
  order?: string[]
  required: string[]
}
```

Sources: [frontend/src/lib/components/ArgInput.svelte:5-134](), [frontend/src/lib/components/SchemaForm.svelte:33-83]()

### Input Categories

The resolved input category determines which sub-component renders for a schema property:

| InputCat | Description | Example Format |
|----------|-------------|----------------|
| `string` | Basic text input | - |
| `email` | Email validation | `format: 'email'` |
| `number` | Numeric input with min/max | `type: 'number'` |
| `boolean` | Toggle switch | `type: 'boolean'` |
| `list` | Array input | `type: 'array'` |
| `object` | Nested object/JSON | `type: 'object'` |
| `resource-object` | Resource picker | `format: 'resource-*'` |
| `enum` | Select dropdown | `enum: [...]` |
| `date` | Date picker | `format: 'date-time'` |
| `base64` | File upload | `contentEncoding: 'base64'` |
| `sql` | SQL editor | `format: 'sql'` |
| `yaml` | YAML editor | `format: 'yaml'` |
| `currency` | Currency input | `format: 'currency'` |
| `dynamic` | Dynamic select/multiselect | `format: 'dynselect-*'` |
| `ai-provider` | AI provider picker | `format: 'ai-provider'` |

Sources: [frontend/src/lib/components/ArgInput.svelte:1-194]()

---

## Input Type Resolution

```mermaid
graph TD
    SchemaProperty["SchemaProperty"]
    computeInputCat["computeInputCat()"]
    TypeCheck{{"type?"}}
    FormatCheck{{"format?"}}
    EnumCheck{{"enum?"}}
    ContentCheck{{"contentEncoding?"}}
    
    NumberCat["NumberCat: 'number'"]
    BooleanCat["BooleanCat: 'boolean'"]
    ListCat["ListCat: 'array'"]
    ResourceCat["ResourceCat: 'resource-object'"]
    DynamicCat["DynamicCat: 'dynamic'"]
    EnumCat["EnumCat: 'enum'"]
    DateCat["DateCat: 'date'"]
    SQLCat["SQLCat: 'sql'"]
    Base64Cat["Base64Cat: 'base64'"]
    StringCat["StringCat: 'string'"]
    ObjectCat["ObjectCat: 'object'"]
    ArgInput["ArgInput.svelte"]
    
    SchemaProperty --> computeInputCat
    computeInputCat --> TypeCheck
    TypeCheck -->|"number/integer"| NumberCat
    TypeCheck -->|"boolean"| BooleanCat
    TypeCheck -->|"array"| ListCat
    TypeCheck -->|"object"| FormatCheck
    TypeCheck -->|"string"| EnumCheck
    FormatCheck -->|"resource-*"| ResourceCat
    FormatCheck -->|"dynselect-*"| DynamicCat
    FormatCheck -->|none| ObjectCat
    EnumCheck -->|"has enum"| EnumCat
    EnumCheck -->|"no enum"| ContentCheck
    ContentCheck -->|"base64"| Base64Cat
    ContentCheck -->|none| FormatCheck
    FormatCheck -->|"date-time"| DateCat
    FormatCheck -->|"sql"| SQLCat
    FormatCheck -->|none| StringCat
    
    NumberCat --> ArgInput
    BooleanCat --> ArgInput
    ListCat --> ArgInput
    ResourceCat --> ArgInput
    DynamicCat --> ArgInput
    EnumCat --> ArgInput
    DateCat --> ArgInput
    SQLCat --> ArgInput
    Base64Cat --> ArgInput
    StringCat --> ArgInput
    ObjectCat --> ArgInput
```

Sources: [frontend/src/lib/components/ArgInput.svelte:7-14]()

---

## ArgInput Component Architecture

```mermaid
graph TB
    ArgInput["ArgInput.svelte"]
    
    subgraph "Primitives"
        TextInput["TextInput.svelte"]
        Toggle["Toggle.svelte"]
        SecondsInput["SecondsInput.svelte"]
        CurrencyInput["CurrencyInput.svelte"]
    end
    
    subgraph "Collections"
        MultiSelect["MultiSelect.svelte"]
        SchemaForm["SchemaForm.svelte"]
    end
    
    subgraph "Specialized"
        ArgEnum["ArgEnum.svelte"]
        DateTimeInput["DateTimeInput.svelte"]
        ResourcePicker["ResourcePicker.svelte"]
        ObjectResourceInput["ObjectResourceInput.svelte"]
        S3ArgInput["S3ArgInput.svelte"]
        FileInput["FileInput.svelte"]
    end
    
    ArgInput -->|"string"| TextInput
    ArgInput -->|"boolean"| Toggle
    ArgInput -->|"seconds"| SecondsInput
    ArgInput -->|"currency"| CurrencyInput
    ArgInput -->|"enum array"| MultiSelect
    ArgInput -->|"object"| SchemaForm
    ArgInput -->|"enum"| ArgEnum
    ArgInput -->|"date"| DateTimeInput
    ArgInput -->|"resource"| ResourcePicker
    ArgInput -->|"resource-object"| ObjectResourceInput
    ArgInput -->|"s3object"| S3ArgInput
    ArgInput -->|"base64"| FileInput
```

Sources: [frontend/src/lib/components/ArgInput.svelte:1-194]()

---

## SchemaForm Rendering Pipeline

```mermaid
sequenceDiagram
    participant Caller
    participant SchemaForm as SchemaForm.svelte
    participant ArgInput as ArgInput.svelte
    
    Caller->>SchemaForm: bind:schema, bind:args
    SchemaForm->>SchemaForm: reorder() & compute items
    loop For each visible property
        SchemaForm->>ArgInput: Render field component
        ArgInput->>ArgInput: computeInputCat() & validation
        ArgInput-->>SchemaForm: bind:valid / args update
    end
    SchemaForm-->>Caller: propagate change & isValid
```

Sources: [frontend/src/lib/components/SchemaForm.svelte:85-144]()

---

## Validation System

Validation rules are evaluated progressively in `ArgInput.svelte` and aggregated across the parent form in `SchemaForm.svelte`. Checks include required fields, array constraints, numeric ranges, and regex/format patterns.

Sources: [frontend/src/lib/components/ArgInput.svelte:1-194](), [frontend/src/lib/components/SchemaForm.svelte:1-126]()

---

## Schema Editing Interface

The `EditableSchemaForm.svelte` component provides a split panel interface combining a live preview (`SchemaForm`) with visual property and type editors (`PropertyEditor.svelte`, `StringTypeNarrowing.svelte`, `ArrayTypeNarrowing.svelte`).

Sources: [frontend/src/lib/components/EditableSchemaForm.svelte:1-140]()

---

## Type Narrowing Components

### String Type Narrowing

`StringTypeNarrowing.svelte` allows configuring patterns with regex generators, enums with custom labels, predefined formats (email, UUID, IPv4, SQL, YAML), date-time formats, and base64 file encoding.

Sources: [frontend/src/lib/components/StringTypeNarrowing.svelte:1-50]()

### Array Type Narrowing

`ArrayTypeNarrowing.svelte` manages item types including strings, enums, numbers, nested objects, resources, S3 objects, and bytes, alongside non-empty validation flags.

Sources: [frontend/src/lib/components/ArgInput.svelte:1-194]()

---

## Advanced Features

### OneOf (Discriminated Unions)

Windmill supports extended `oneOf` schemas for polymorphic object inputs, rendering variant selector buttons via `ToggleButtonGroup` and dynamically mapping properties.

Sources: [frontend/src/lib/components/ArgInput.svelte:1-194]()

### Dynamic Inputs

Dynamic inputs (`DynamicInput.svelte`) fetch options asynchronously at runtime via helper scripts executed in languages like Python or TypeScript/Bun.

Sources: [frontend/src/lib/components/ArgInput.svelte:1-194]()

### Conditional Visibility

Fields evaluate `showExpr` expressions against current form `args`, hiding fields dynamically and omitting them from validation and submission when hidden.

Sources: [frontend/src/lib/components/SchemaForm.svelte:1-126]()

---

## Integration Points

- **Script Builder**: Wraps `EditableSchemaForm` for script parameters.
- **Flow Builder**: Manages flow input schemas and module input transforms.
- **App Builder**: `AppSchemaForm.svelte` wraps `SchemaForm` with app state bindings and S3 force viewer policies.

Sources: [frontend/src/lib/components/apps/components/buttons/AppSchemaForm.svelte:1-102]()

---

## Field Header Rendering

`FieldHeader.svelte` standardizes labels, required red asterisks, type/format hints, and tooltips across form inputs.

Sources: [frontend/src/lib/components/ArgInput.svelte:1-194]()

---

## State Management and Performance

- Uses Svelte 5 `$bindable()` for reactive two-way data binding.
- Implements debounced validation and virtualization / lazy loading for large lists.
- Uses `fast-equals` for deep object comparison to prevent redundant renders.

Sources: [frontend/src/lib/components/ArgInput.svelte:1-194](), [frontend/src/lib/components/SchemaForm.svelte:1-126]()

---

# Page: Job Results and Visualization

# Job Results and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/.sqlx/query-75d1618e12c4dfe5e9632ba8dc45b5aeb572e51ebd0732e6ebf80197acb3e577.json](backend/.sqlx/query-75d1618e12c4dfe5e9632ba8dc45b5aeb572e51ebd0732e6ebf80197acb3e577.json)
- [backend/.sqlx/query-769074e9bebb76bbfc83aa92269f1acc1cdef2fc394c3f0cafe40518604d727f.json](backend/.sqlx/query-769074e9bebb76bbfc83aa92269f1acc1cdef2fc394c3f0cafe40518604d727f.json)
- [backend/.sqlx/query-9724f8493bba07ffd480c71d65be1b3f5b18fde66d33f33c7c3136452c20d4eb.json](backend/.sqlx/query-9724f8493bba07ffd480c71d65be1b3f5b18fde66d33f33c7c3136452c20d4eb.json)
- [backend/.sqlx/query-cb26dc8e09c0525963c3d9d316e6cf0437c4efcdeae45fba0f240fc1175bf003.json](backend/.sqlx/query-cb26dc8e09c0525963c3d9d316e6cf0437c4efcdeae45fba0f240fc1175bf003.json)
- [backend/.sqlx/query-ef57c1622cc57e4485ffe086dd55f62df8b7f510b4c478818ff8ab1a11d7d5ea.json](backend/.sqlx/query-ef57c1622cc57e4485ffe086dd55f62df8b7f510b4c478818ff8ab1a11d7d5ea.json)
- [backend/.sqlx/query-f58e4b99894ae1f68cffbfe8b1fede29fa418a9ca9fda02cc10dec639f042d21.json](backend/.sqlx/query-f58e4b99894ae1f68cffbfe8b1fede29fa418a9ca9fda02cc10dec639f042d21.json)
- [backend/migrations/20260228000000_v2_job_completed_failure_index.down.sql](backend/migrations/20260228000000_v2_job_completed_failure_index.down.sql)
- [backend/migrations/20260228000000_v2_job_completed_failure_index.up.sql](backend/migrations/20260228000000_v2_job_completed_failure_index.up.sql)
- [backend/tests/app_s3_onbehalf.rs](backend/tests/app_s3_onbehalf.rs)
- [backend/windmill-api-inputs/src/lib.rs](backend/windmill-api-inputs/src/lib.rs)
- [backend/windmill-api-integration-tests/tests/concurrency_groups.rs](backend/windmill-api-integration-tests/tests/concurrency_groups.rs)
- [backend/windmill-api-integration-tests/tests/inputs.rs](backend/windmill-api-integration-tests/tests/inputs.rs)
- [backend/windmill-api-jobs/src/concurrency_groups.rs](backend/windmill-api-jobs/src/concurrency_groups.rs)
- [backend/windmill-api-jobs/src/query.rs](backend/windmill-api-jobs/src/query.rs)
- [backend/windmill-api-jobs/src/types.rs](backend/windmill-api-jobs/src/types.rs)
- [frontend/src/lib/components/BatchLoadProgress.svelte](frontend/src/lib/components/BatchLoadProgress.svelte)
- [frontend/src/lib/components/ConcurrentJobsChart.svelte](frontend/src/lib/components/ConcurrentJobsChart.svelte)
- [frontend/src/lib/components/DiffDrawer.svelte](frontend/src/lib/components/DiffDrawer.svelte)
- [frontend/src/lib/components/DisplayResult.svelte](frontend/src/lib/components/DisplayResult.svelte)
- [frontend/src/lib/components/FlowGraphViewer.svelte](frontend/src/lib/components/FlowGraphViewer.svelte)
- [frontend/src/lib/components/FlowGraphViewerStep.svelte](frontend/src/lib/components/FlowGraphViewerStep.svelte)
- [frontend/src/lib/components/FlowJobResult.svelte](frontend/src/lib/components/FlowJobResult.svelte)
- [frontend/src/lib/components/FlowStatusViewer.svelte](frontend/src/lib/components/FlowStatusViewer.svelte)
- [frontend/src/lib/components/FlowStatusViewerInner.svelte](frontend/src/lib/components/FlowStatusViewerInner.svelte)
- [frontend/src/lib/components/FlowTimeline.svelte](frontend/src/lib/components/FlowTimeline.svelte)
- [frontend/src/lib/components/FlowViewer.svelte](frontend/src/lib/components/FlowViewer.svelte)
- [frontend/src/lib/components/FlowViewerInner.svelte](frontend/src/lib/components/FlowViewerInner.svelte)
- [frontend/src/lib/components/JobLogs.svelte](frontend/src/lib/components/JobLogs.svelte)
- [frontend/src/lib/components/JobStatus.svelte](frontend/src/lib/components/JobStatus.svelte)
- [frontend/src/lib/components/LogViewer.svelte](frontend/src/lib/components/LogViewer.svelte)
- [frontend/src/lib/components/ModulePreview.svelte](frontend/src/lib/components/ModulePreview.svelte)
- [frontend/src/lib/components/ParqetCsvTableRenderer.svelte](frontend/src/lib/components/ParqetCsvTableRenderer.svelte)
- [frontend/src/lib/components/RunChart.svelte](frontend/src/lib/components/RunChart.svelte)
- [frontend/src/lib/components/RunsPage.svelte](frontend/src/lib/components/RunsPage.svelte)
- [frontend/src/lib/components/SchemaViewer.svelte](frontend/src/lib/components/SchemaViewer.svelte)
- [frontend/src/lib/components/TimelineBar.svelte](frontend/src/lib/components/TimelineBar.svelte)
- [frontend/src/lib/components/WorkflowTimeline.svelte](frontend/src/lib/components/WorkflowTimeline.svelte)
- [frontend/src/lib/components/apps/editor/AppExportButton.svelte](frontend/src/lib/components/apps/editor/AppExportButton.svelte)
- [frontend/src/lib/components/chartjs-wrappers/timeTicks.test.ts](frontend/src/lib/components/chartjs-wrappers/timeTicks.test.ts)
- [frontend/src/lib/components/chartjs-wrappers/timeTicks.ts](frontend/src/lib/components/chartjs-wrappers/timeTicks.ts)
- [frontend/src/lib/components/common/button/AnimatedButton.svelte](frontend/src/lib/components/common/button/AnimatedButton.svelte)
- [frontend/src/lib/components/common/button/AnimatedButtonInner.svelte](frontend/src/lib/components/common/button/AnimatedButtonInner.svelte)
- [frontend/src/lib/components/common/clearableInput/ClearableInput.svelte](frontend/src/lib/components/common/clearableInput/ClearableInput.svelte)
- [frontend/src/lib/components/common/fileDownload/FileDownload.svelte](frontend/src/lib/components/common/fileDownload/FileDownload.svelte)
- [frontend/src/lib/components/details/DetailPageDetailPanel.svelte](frontend/src/lib/components/details/DetailPageDetailPanel.svelte)
- [frontend/src/lib/components/details/DetailPageLayout.svelte](frontend/src/lib/components/details/DetailPageLayout.svelte)
- [frontend/src/lib/components/flows/content/FlowEnvironmentVariables.svelte](frontend/src/lib/components/flows/content/FlowEnvironmentVariables.svelte)
- [frontend/src/lib/components/flows/content/FlowModuleEarlyStop.svelte](frontend/src/lib/components/flows/content/FlowModuleEarlyStop.svelte)
- [frontend/src/lib/components/flows/content/FlowModuleSleep.svelte](frontend/src/lib/components/flows/content/FlowModuleSleep.svelte)
- [frontend/src/lib/components/flows/content/FlowModuleSuspend.svelte](frontend/src/lib/components/flows/content/FlowModuleSuspend.svelte)
- [frontend/src/lib/components/flows/content/FlowModuleTimeout.svelte](frontend/src/lib/components/flows/content/FlowModuleTimeout.svelte)
- [frontend/src/lib/components/flows/content/FlowRetries.svelte](frontend/src/lib/components/flows/content/FlowRetries.svelte)
- [frontend/src/lib/components/flows/header/FlowYamlEditor.svelte](frontend/src/lib/components/flows/header/FlowYamlEditor.svelte)
- [frontend/src/lib/components/flows/map/FlowJobsMenu.svelte](frontend/src/lib/components/flows/map/FlowJobsMenu.svelte)
- [frontend/src/lib/components/flows/previousResults.ts](frontend/src/lib/components/flows/previousResults.ts)
- [frontend/src/lib/components/flows/propPicker/PropPickerWrapper.svelte](frontend/src/lib/components/flows/propPicker/PropPickerWrapper.svelte)
- [frontend/src/lib/components/graph/model.ts](frontend/src/lib/components/graph/model.ts)
- [frontend/src/lib/components/propertyPicker/ObjectViewer.svelte](frontend/src/lib/components/propertyPicker/ObjectViewer.svelte)
- [frontend/src/lib/components/propertyPicker/PropPicker.svelte](frontend/src/lib/components/propertyPicker/PropPicker.svelte)
- [frontend/src/lib/components/propertyPicker/utils.ts](frontend/src/lib/components/propertyPicker/utils.ts)
- [frontend/src/lib/components/runs/BatchReRunOptionsPane.svelte](frontend/src/lib/components/runs/BatchReRunOptionsPane.svelte)
- [frontend/src/lib/components/runs/JobDetailFieldConfig.ts](frontend/src/lib/components/runs/JobDetailFieldConfig.ts)
- [frontend/src/lib/components/runs/JobDetailHeader.svelte](frontend/src/lib/components/runs/JobDetailHeader.svelte)
- [frontend/src/lib/components/runs/JobRunsPreview.svelte](frontend/src/lib/components/runs/JobRunsPreview.svelte)
- [frontend/src/lib/components/runs/JobStatusIcon.svelte](frontend/src/lib/components/runs/JobStatusIcon.svelte)
- [frontend/src/lib/components/runs/RunRow.svelte](frontend/src/lib/components/runs/RunRow.svelte)
- [frontend/src/lib/components/runs/RunsTable.svelte](frontend/src/lib/components/runs/RunsTable.svelte)
- [frontend/src/lib/components/runs/jobsWindowScan.test.ts](frontend/src/lib/components/runs/jobsWindowScan.test.ts)
- [frontend/src/lib/components/runs/jobsWindowScan.ts](frontend/src/lib/components/runs/jobsWindowScan.ts)
- [frontend/src/lib/components/runs/rerunResolution.svelte.ts](frontend/src/lib/components/runs/rerunResolution.svelte.ts)
- [frontend/src/lib/components/runs/runsFilter.ts](frontend/src/lib/components/runs/runsFilter.ts)
- [frontend/src/lib/components/runs/useJobsLoader.svelte.ts](frontend/src/lib/components/runs/useJobsLoader.svelte.ts)
- [frontend/src/lib/components/scriptEditor/LogPanel.svelte](frontend/src/lib/components/scriptEditor/LogPanel.svelte)
- [frontend/src/lib/components/sessions/PageListView.svelte](frontend/src/lib/components/sessions/PageListView.svelte)
- [frontend/src/lib/components/table/AutoDataTable.svelte](frontend/src/lib/components/table/AutoDataTable.svelte)
- [frontend/src/lib/components/table/DownloadCsv.svelte](frontend/src/lib/components/table/DownloadCsv.svelte)
- [frontend/src/lib/components/table/tableUtils.test.ts](frontend/src/lib/components/table/tableUtils.test.ts)
- [frontend/src/lib/components/table/tableUtils.ts](frontend/src/lib/components/table/tableUtils.ts)
- [frontend/src/lib/components/triggers.ts](frontend/src/lib/components/triggers.ts)
- [frontend/src/lib/timelineCompute.svelte.ts](frontend/src/lib/timelineCompute.svelte.ts)
- [frontend/src/lib/utils.test.ts](frontend/src/lib/utils.test.ts)
- [frontend/src/lib/utils.ts](frontend/src/lib/utils.ts)
- [frontend/src/lib/utils/downloadFile.ts](frontend/src/lib/utils/downloadFile.ts)
- [frontend/src/routes/(root)/(logged)/run/[...run]/+page.svelte](frontend/src/routes/(root)/(logged)/run/[...run]/+page.svelte)
- [frontend/src/routes/(root)/(logged)/runs/[...path]/+page.svelte](frontend/src/routes/(root)/(logged)/runs/[...path]/+page.svelte)

</details>



This document covers the frontend components and systems responsible for displaying job execution results, streaming logs, handling errors, and visualizing job history in the Windmill UI. This includes real-time monitoring, result formatting, log display with ANSI color support, and integration with backend job APIs.

For information about the backend job execution pipeline, see [Job Execution Pipeline](#3.1). For details on how jobs are submitted and queued, see [API Server](#3.3).

## Overview

Job results and visualization encompasses the frontend layer that presents job execution data to users. The system handles:

- **Real-time job monitoring** with polling or WebSocket updates via `RunsPage.svelte` and `FlowStatusViewerInner.svelte`
- **Result display** supporting JSON, large files, tables via `DisplayResult.svelte` and `AutoDataTable.svelte`
- **Log streaming** with ANSI color formatting via `LogViewer.svelte`
- **Error presentation** with stack traces and contextual information
- **Historical job views** with filtering and pagination via `RunsTable.svelte` and `RunRow.svelte`

The frontend retrieves job data via REST API endpoints and presents it through Svelte components that handle various result types and execution states.

Sources: [frontend/src/lib/components/RunsPage.svelte:1-75](), [frontend/src/lib/components/LogViewer.svelte:1-73](), [frontend/src/lib/components/DisplayResult.svelte:1-170]()

## Job Result Flow Architecture

```mermaid
sequenceDiagram
    participant UI as "FlowStatusViewerInner.svelte"
    participant API as "JobService.getJob()"
    participant DB as "v2_job_completed"
    participant S3 as "S3 Storage"
    
    Note over UI: User submits job or views run
    UI->>API: GET /jobs/completed/{id}
    API->>DB: SELECT * FROM v2_job_completed WHERE id = $1
    alt Job still running
        DB-->>API: NULL
        API-->>UI: 404 Not Found
    else Job completed (result < 2MB)
        DB-->>API: {result, logs, success}
        API-->>UI: {result, logs, success}
        Note over UI: Display via DisplayResult.svelte
    else Job completed (result > 2MB)
        DB-->>API: {result: null, logs, success} + s3_result_path
        API->>S3: GET s3_result_path
        S3-->>API: large result bytes
        API-->>UI: {result: <large>, logs, success}
        Note over UI: Render large result
    end
```

**Job Result Retrieval Flow**

The UI components (such as `FlowStatusViewerInner.svelte` and `RunsPage.svelte`) poll or query job completion status. Small results are stored directly in PostgreSQL, while larger results are stored in S3 with a reference path retrieved transparently by the backend API.

Sources: [frontend/src/lib/components/FlowStatusViewerInner.svelte:85-180](), [frontend/src/lib/components/LogViewer.svelte:108-125]()

## Result Display Components

```mermaid
graph TB
    JobLoader["JobLoader.svelte<br/>(Job loader wrapper)"]
    
    subgraph "Result Display Space"
        DisplayResult["DisplayResult.svelte<br/>(Result renderer router)"]
        ObjectViewer["ObjectViewer.svelte<br/>(JSON/Object viewer)"]
        AutoDataTable["AutoDataTable.svelte<br/>(Tabular data viewer)"]
        AgentResultDisplay["AgentResultDisplay.svelte<br/>(AI agent trace display)"]
    end
    
    subgraph "Log Display Space"
        LogViewer["LogViewer.svelte<br/>(Terminal log viewer)"]
        AnsiUp["AnsiUp<br/>(ANSI escape code parser)"]
    end
    
    subgraph "History & Runs Space"
        RunsPage["RunsPage.svelte<br/>(Runs list container)"]
        RunsTable["RunsTable.svelte<br/>(Virtual list table)"]
        RunRow["RunRow.svelte<br/>(Individual run row)"]
    end
    
    JobLoader --> DisplayResult
    JobLoader --> LogViewer
    DisplayResult --> ObjectViewer
    DisplayResult --> AutoDataTable
    DisplayResult --> AgentResultDisplay
    RunsPage --> RunsTable
    RunsTable --> RunRow
```

**Component Hierarchy for Job Display**

The `JobLoader` and `DisplayResult.svelte` components serve as the primary entry points for presenting job payloads, routing structured data to `ObjectViewer.svelte` or `AutoDataTable.svelte`. Log rendering is managed by `LogViewer.svelte`, which integrates `AnsiUp` for ANSI color rendering.

Sources: [frontend/src/lib/components/DisplayResult.svelte:1-50](), [frontend/src/lib/components/LogViewer.svelte:55-80](), [frontend/src/lib/components/RunsPage.svelte:20-50]()

## Job Status Types and Display

| Status | Description | UI Indicator | Helper Function |
|--------|-------------|--------------|-----------------|
| **Queued** | Job waiting in queue | Clock / Spinner | `isJobCancelable()` [frontend/src/lib/utils.ts:78-80]() |
| **Running** | Job currently executing | Running icon / Spinner | `isJobReRunnable()` [frontend/src/lib/utils.ts:82-84]() |
| **Success** | Job completed successfully | Green check / icon | `isJobResolvable()` [frontend/src/lib/utils.ts:91-93]() |
| **Failure** | Job failed with error | Red X icon | `isJobResolvable()` [frontend/src/lib/utils.ts:91-93]() |
| **Canceled** | Job manually canceled | Gray indicator | `isJobCancelable()` [frontend/src/lib/utils.ts:78-80]() |

Jobs transition through these states during their lifecycle. Helper functions in `frontend/src/lib/utils.ts` determine whether a job can be canceled, re-run, or manually resolved.

Sources: [frontend/src/lib/utils.ts:78-93](), [frontend/src/lib/components/runs/RunRow.svelte:100-140]()

## Log Streaming and Display

```mermaid
graph TB
    LogViewer["LogViewer.svelte<br/>(Log streaming UI)"]
    JobService["JobService.getJob()<br/>(API fetcher)"]
    AnsiUp["AnsiUp<br/>(ansi_up library)"]
    
    subgraph "Log Resolution Logic"
        CheckSkipped["isLogsSkipped check<br/>(WM_LOGS_SKIPPED sentinel)"]
        FetchFullJob["Fetch full job payload<br/>(no_logs=true override)"]
        WriteBack["onLogsResolved callback<br/>(updates parent state)"]
    end
    
    LogViewer --> CheckSkipped
    CheckSkipped -->|"sentinel detected"| FetchFullJob
    FetchFullJob --> JobService
    JobService --> WriteBack
    WriteBack --> AnsiUp
    AnsiUp --> RenderPre["<pre> element rendering"]
```

**Log Streaming and Sentinel Resolution Architecture**

When jobs are fetched with logs omitted (`WM_LOGS_SKIPPED`), `LogViewer.svelte` detects the sentinel string, invokes `JobService.getJob()`, resolves the full log payload, and passes it through `AnsiUp` for ANSI color rendering before outputting to the DOM container.

Sources: [frontend/src/lib/components/LogViewer.svelte:95-125]()

## Result Storage Strategy

Small results are stored directly in the `result` JSONB column of completed job tables, while large results are offloaded to S3 object storage with a reference path. The frontend UI receives structured payloads transparently via API responses.

Sources: [frontend/src/lib/components/DisplayResult.svelte:115-160]()

## Result Format Types

`DisplayResult.svelte` handles multiple result format types via its `ResultKind` union and dynamic rendering switches:
- **`json`**: Rendered via `ObjectViewer.svelte` [frontend/src/lib/components/DisplayResult.svelte:28-30]()
- **`table-col` / `table-row`**: Rendered via `AutoDataTable.svelte` [frontend/src/lib/components/DisplayResult.svelte:31-37]()
- **`markdown` / `html` / `svg`**: Sanitized and rendered via markdown or HTML renderers [frontend/src/lib/components/DisplayResult.svelte:32-55]()
- **`aiagent`**: Rendered via agent trace components [frontend/src/lib/components/DisplayResult.svelte:55-60]()

Sources: [frontend/src/lib/components/DisplayResult.svelte:69-93]()

## Job List and History View

```mermaid
graph LR
    RunsPage["RunsPage.svelte<br/>(Runs view container)"]
    RunsTable["RunsTable.svelte<br/>(Virtual list manager)"]
    RunRow["RunRow.svelte<br/>(Row renderer)"]
    FilterSearchbar["FilterSearchbar.svelte<br/>(URL synced filters)"]
    TimeframeSelect["TimeframeSelect.svelte<br/>(Time range selector)"]
    
    RunsPage --> FilterSearchbar
    RunsPage --> TimeframeSelect
    RunsPage --> RunsTable
    RunsTable --> RunRow
```

**Job History List Architecture**

The runs page combines `RunsPage.svelte`, `RunsTable.svelte`, and `RunRow.svelte` to provide high-performance virtualized list rendering of execution histories, filtering via URL-synced searchbars, and batch operations such as rerunning or canceling jobs.

Sources: [frontend/src/lib/components/RunsPage.svelte:1-115](), [frontend/src/lib/components/runs/RunsTable.svelte:1-60](), [frontend/src/lib/components/runs/RunRow.svelte:35-55]()

## Error Handling and Display

Failed jobs and agent iteration errors are parsed via utility helpers like `parseAgentErrorMessages(result)` and rendered using specialized trace components (`AgentTrace.svelte`) within `DisplayResult.svelte`. Stack traces, error names, and step metadata are presented with visual distinction.

Sources: [frontend/src/lib/components/DisplayResult.svelte:55-60](), [frontend/src/lib/components/DisplayResult.svelte:175-181]()

## Flow Job Result Visualization

Flow execution monitoring is driven by `FlowStatusViewer.svelte` and `FlowStatusViewerInner.svelte`. These components coordinate module states, duration statuses, subflow expansions, and recursive job refresh handlers across complex workflow graphs.

```mermaid
graph TB
    FlowStatusViewer["FlowStatusViewer.svelte<br/>(Context provider wrapper)"]
    FlowStatusViewerInner["FlowStatusViewerInner.svelte<br/>(Inner state & renderer coordinator)"]
    FlowGraphV2["FlowGraphV2.svelte<br/>(Graph layout renderer)"]
    WorkflowTimeline["WorkflowTimeline.svelte<br/>(Execution timeline)"]
    DisplayResult["DisplayResult.svelte<br/>(Step output renderer)"]
    
    FlowStatusViewer --> FlowStatusViewerInner
    FlowStatusViewerInner --> FlowGraphV2
    FlowStatusViewerInner --> WorkflowTimeline
    FlowStatusViewerInner --> DisplayResult
```

**Flow Status Viewer Architecture**

`FlowStatusViewer.svelte` establishes context and manages reactive state stores (such as `suspendStatus` and `retryStatus`), delegating rendering to `FlowStatusViewerInner.svelte`, which embeds graph viewers (`FlowGraphV2.svelte`), timelines (`WorkflowTimeline.svelte`), and result display components.

Sources: [frontend/src/lib/components/FlowStatusViewer.svelte:1-105](), [frontend/src/lib/components/FlowStatusViewerInner.svelte:1-45]()

## Result Caching and Object Inspection

Complex objects and JSON outputs are inspected using `ObjectViewer.svelte`, which supports property selection, copying paths, context menus for key/value extraction, and search filtering (`keepByKeyOrValue`).

Sources: [frontend/src/lib/components/propertyPicker/ObjectViewer.svelte:1-95](), [frontend/src/lib/components/propertyPicker/ObjectViewer.svelte:160-235]()

---

# Page: Design System and Shared UI

# Design System and Shared UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/.sqlx/query-2d5272e17f5c96185c7f655a6580f1e849dca05d1418798f5ea11dd91c9477bc.json](backend/.sqlx/query-2d5272e17f5c96185c7f655a6580f1e849dca05d1418798f5ea11dd91c9477bc.json)
- [backend/.sqlx/query-bd1b62a6435cfa7d8235bcb3cb104ef01831f400ba9bd1c3433412770d1d2a82.json](backend/.sqlx/query-bd1b62a6435cfa7d8235bcb3cb104ef01831f400ba9bd1c3433412770d1d2a82.json)
- [backend/migrations/20240907150910_migrate_to_new_cli.down.sql](backend/migrations/20240907150910_migrate_to_new_cli.down.sql)
- [backend/migrations/20240907150910_migrate_to_new_cli.up.sql](backend/migrations/20240907150910_migrate_to_new_cli.up.sql)
- [backend/windmill-api-integration-tests/tests/fixtures/resources_test.sql](backend/windmill-api-integration-tests/tests/fixtures/resources_test.sql)
- [frontend/build_full_app_css.sh](frontend/build_full_app_css.sh)
- [frontend/filterTailwindClasses.js](frontend/filterTailwindClasses.js)
- [frontend/src/lib/assets/app.css](frontend/src/lib/assets/app.css)
- [frontend/src/lib/assets/tokens/tokens.json](frontend/src/lib/assets/tokens/tokens.json)
- [frontend/src/lib/components/AutoscalingEvents.svelte](frontend/src/lib/components/AutoscalingEvents.svelte)
- [frontend/src/lib/components/BreadcrumbNavPicker.svelte](frontend/src/lib/components/BreadcrumbNavPicker.svelte)
- [frontend/src/lib/components/ContentSearchInner.svelte](frontend/src/lib/components/ContentSearchInner.svelte)
- [frontend/src/lib/components/ContentSearchInnerItem.svelte](frontend/src/lib/components/ContentSearchInnerItem.svelte)
- [frontend/src/lib/components/DeployButton.svelte](frontend/src/lib/components/DeployButton.svelte)
- [frontend/src/lib/components/DraftConflictAlert.svelte](frontend/src/lib/components/DraftConflictAlert.svelte)
- [frontend/src/lib/components/DrillPicker.svelte](frontend/src/lib/components/DrillPicker.svelte)
- [frontend/src/lib/components/DropdownSubmenuItem.svelte](frontend/src/lib/components/DropdownSubmenuItem.svelte)
- [frontend/src/lib/components/DropdownV2.svelte](frontend/src/lib/components/DropdownV2.svelte)
- [frontend/src/lib/components/DropdownV2Inner.svelte](frontend/src/lib/components/DropdownV2Inner.svelte)
- [frontend/src/lib/components/EditorSettings.svelte](frontend/src/lib/components/EditorSettings.svelte)
- [frontend/src/lib/components/MarkdownCodeBlock.svelte](frontend/src/lib/components/MarkdownCodeBlock.svelte)
- [frontend/src/lib/components/ModulePreviewResultViewer.svelte](frontend/src/lib/components/ModulePreviewResultViewer.svelte)
- [frontend/src/lib/components/ModuleStatus.svelte](frontend/src/lib/components/ModuleStatus.svelte)
- [frontend/src/lib/components/NavBreadcrumb.svelte](frontend/src/lib/components/NavBreadcrumb.svelte)
- [frontend/src/lib/components/PageHeaderBar.svelte](frontend/src/lib/components/PageHeaderBar.svelte)
- [frontend/src/lib/components/PageHeaderContent.svelte](frontend/src/lib/components/PageHeaderContent.svelte)
- [frontend/src/lib/components/SummaryPathDisplay.svelte](frontend/src/lib/components/SummaryPathDisplay.svelte)
- [frontend/src/lib/components/Toast.svelte](frontend/src/lib/components/Toast.svelte)
- [frontend/src/lib/components/WorkspaceItemDrillPicker.svelte](frontend/src/lib/components/WorkspaceItemDrillPicker.svelte)
- [frontend/src/lib/components/apps/components/display/AppAlert.svelte](frontend/src/lib/components/apps/components/display/AppAlert.svelte)
- [frontend/src/lib/components/apps/components/display/AppDownload.svelte](frontend/src/lib/components/apps/components/display/AppDownload.svelte)
- [frontend/src/lib/components/apps/components/display/AppMenu.svelte](frontend/src/lib/components/apps/components/display/AppMenu.svelte)
- [frontend/src/lib/components/apps/components/display/AppStatCard.svelte](frontend/src/lib/components/apps/components/display/AppStatCard.svelte)
- [frontend/src/lib/components/apps/editor/componentsPanel/CssEval.svelte](frontend/src/lib/components/apps/editor/componentsPanel/CssEval.svelte)
- [frontend/src/lib/components/apps/editor/componentsPanel/CssProperty.svelte](frontend/src/lib/components/apps/editor/componentsPanel/CssProperty.svelte)
- [frontend/src/lib/components/apps/editor/componentsPanel/QuickStyleMenu.svelte](frontend/src/lib/components/apps/editor/componentsPanel/QuickStyleMenu.svelte)
- [frontend/src/lib/components/apps/editor/componentsPanel/tailwindUtils.ts](frontend/src/lib/components/apps/editor/componentsPanel/tailwindUtils.ts)
- [frontend/src/lib/components/apps/editor/settingsPanel/StylePanel.svelte](frontend/src/lib/components/apps/editor/settingsPanel/StylePanel.svelte)
- [frontend/src/lib/components/chartjs-wrappers/Chart.svelte](frontend/src/lib/components/chartjs-wrappers/Chart.svelte)
- [frontend/src/lib/components/common/ScrollableX.svelte](frontend/src/lib/components/common/ScrollableX.svelte)
- [frontend/src/lib/components/common/alert/Alert.svelte](frontend/src/lib/components/common/alert/Alert.svelte)
- [frontend/src/lib/components/common/alert/model.ts](frontend/src/lib/components/common/alert/model.ts)
- [frontend/src/lib/components/common/badge/Badge.svelte](frontend/src/lib/components/common/badge/Badge.svelte)
- [frontend/src/lib/components/common/badge/model.ts](frontend/src/lib/components/common/badge/model.ts)
- [frontend/src/lib/components/common/button/Button.svelte](frontend/src/lib/components/common/button/Button.svelte)
- [frontend/src/lib/components/common/button/model.ts](frontend/src/lib/components/common/button/model.ts)
- [frontend/src/lib/components/common/tabs/DraggableTabs.svelte](frontend/src/lib/components/common/tabs/DraggableTabs.svelte)
- [frontend/src/lib/components/common/tabs/TabsV2.svelte](frontend/src/lib/components/common/tabs/TabsV2.svelte)
- [frontend/src/lib/components/copilot/AskAiButton.svelte](frontend/src/lib/components/copilot/AskAiButton.svelte)
- [frontend/src/lib/components/copilot/chat/AIButtonStyle.ts](frontend/src/lib/components/copilot/chat/AIButtonStyle.ts)
- [frontend/src/lib/components/copilot/chat/ChatContextPicker.svelte](frontend/src/lib/components/copilot/chat/ChatContextPicker.svelte)
- [frontend/src/lib/components/copilot/chat/ChatTypingIndicator.svelte](frontend/src/lib/components/copilot/chat/ChatTypingIndicator.svelte)
- [frontend/src/lib/components/copilot/chat/WorkspaceMentionPicker.svelte](frontend/src/lib/components/copilot/chat/WorkspaceMentionPicker.svelte)
- [frontend/src/lib/components/copilot/chat/mention.test.ts](frontend/src/lib/components/copilot/chat/mention.test.ts)
- [frontend/src/lib/components/copilot/chat/mention.ts](frontend/src/lib/components/copilot/chat/mention.ts)
- [frontend/src/lib/components/details/DetailPageHeader.svelte](frontend/src/lib/components/details/DetailPageHeader.svelte)
- [frontend/src/lib/components/flows/header/FlowPreviewButtons.svelte](frontend/src/lib/components/flows/header/FlowPreviewButtons.svelte)
- [frontend/src/lib/components/flows/propPicker/OutputPicker.svelte](frontend/src/lib/components/flows/propPicker/OutputPicker.svelte)
- [frontend/src/lib/components/flows/propPicker/OutputPickerInner.svelte](frontend/src/lib/components/flows/propPicker/OutputPickerInner.svelte)
- [frontend/src/lib/components/graph/renderers/nodes/AssetsOverflowedNode.svelte](frontend/src/lib/components/graph/renderers/nodes/AssetsOverflowedNode.svelte)
- [frontend/src/lib/components/graph/util.ts](frontend/src/lib/components/graph/util.ts)
- [frontend/src/lib/components/home/ItemsList.svelte](frontend/src/lib/components/home/ItemsList.svelte)
- [frontend/src/lib/components/home/TreeView.svelte](frontend/src/lib/components/home/TreeView.svelte)
- [frontend/src/lib/components/home/TreeViewControls.svelte](frontend/src/lib/components/home/TreeViewControls.svelte)
- [frontend/src/lib/components/home/TreeViewRoot.svelte](frontend/src/lib/components/home/TreeViewRoot.svelte)
- [frontend/src/lib/components/home/treeViewState.svelte.ts](frontend/src/lib/components/home/treeViewState.svelte.ts)
- [frontend/src/lib/components/home/treeViewUtils.test.ts](frontend/src/lib/components/home/treeViewUtils.test.ts)
- [frontend/src/lib/components/home/treeViewUtils.ts](frontend/src/lib/components/home/treeViewUtils.ts)
- [frontend/src/lib/components/markdownPlugins.ts](frontend/src/lib/components/markdownPlugins.ts)
- [frontend/src/lib/components/meltComponents/MeltButton.svelte](frontend/src/lib/components/meltComponents/MeltButton.svelte)
- [frontend/src/lib/components/meltComponents/Menu.svelte](frontend/src/lib/components/meltComponents/Menu.svelte)
- [frontend/src/lib/components/meltComponents/MenuItem.svelte](frontend/src/lib/components/meltComponents/MenuItem.svelte)
- [frontend/src/lib/components/meltComponents/MenuSingleItem.svelte](frontend/src/lib/components/meltComponents/MenuSingleItem.svelte)
- [frontend/src/lib/components/meltComponents/Menubar.svelte](frontend/src/lib/components/meltComponents/Menubar.svelte)
- [frontend/src/lib/components/meltComponents/Popover.svelte](frontend/src/lib/components/meltComponents/Popover.svelte)
- [frontend/src/lib/components/meltComponents/index.ts](frontend/src/lib/components/meltComponents/index.ts)
- [frontend/src/lib/components/pageHeaderRegistry.svelte.ts](frontend/src/lib/components/pageHeaderRegistry.svelte.ts)
- [frontend/src/lib/components/schedules/ScheduleUpcomingEvents.svelte](frontend/src/lib/components/schedules/ScheduleUpcomingEvents.svelte)
- [frontend/src/lib/components/schedules/SchedulesList.svelte](frontend/src/lib/components/schedules/SchedulesList.svelte)
- [frontend/src/lib/components/schema/RunningJobSchemaPicker.svelte](frontend/src/lib/components/schema/RunningJobSchemaPicker.svelte)
- [frontend/src/lib/components/search/GlobalSearchModal.svelte](frontend/src/lib/components/search/GlobalSearchModal.svelte)
- [frontend/src/lib/components/search/QuickMenuItem.svelte](frontend/src/lib/components/search/QuickMenuItem.svelte)
- [frontend/src/lib/components/search/RunsSearch.svelte](frontend/src/lib/components/search/RunsSearch.svelte)
- [frontend/src/lib/components/sessions/PreviewRouterPicker.svelte](frontend/src/lib/components/sessions/PreviewRouterPicker.svelte)
- [frontend/src/lib/components/sessions/SessionFilterMenu.svelte](frontend/src/lib/components/sessions/SessionFilterMenu.svelte)
- [frontend/src/lib/components/sessions/SessionStatusDot.svelte](frontend/src/lib/components/sessions/SessionStatusDot.svelte)
- [frontend/src/lib/components/sessions/previewPaths.ts](frontend/src/lib/components/sessions/previewPaths.ts)
- [frontend/src/lib/components/sidebar/CriticalAlertModal.svelte](frontend/src/lib/components/sidebar/CriticalAlertModal.svelte)
- [frontend/src/lib/components/sidebar/CriticalAlertModalInner.svelte](frontend/src/lib/components/sidebar/CriticalAlertModalInner.svelte)
- [frontend/src/lib/components/sidebar/sidebarChrome.ts](frontend/src/lib/components/sidebar/sidebarChrome.ts)
- [frontend/src/lib/components/triggers/TriggerList.svelte](frontend/src/lib/components/triggers/TriggerList.svelte)
- [frontend/src/lib/components/workspaceItemsLoader.svelte.ts](frontend/src/lib/components/workspaceItemsLoader.svelte.ts)
- [frontend/src/lib/components/workspacePicker.ts](frontend/src/lib/components/workspacePicker.ts)
- [frontend/src/lib/components/workspaceTree.test.ts](frontend/src/lib/components/workspaceTree.test.ts)
- [frontend/src/lib/components/workspaceTree.ts](frontend/src/lib/components/workspaceTree.ts)
- [frontend/src/lib/draftConflictSession.svelte.ts](frontend/src/lib/draftConflictSession.svelte.ts)
- [frontend/src/lib/draftConflictSession.test.ts](frontend/src/lib/draftConflictSession.test.ts)
- [frontend/src/lib/refreshUser.ts](frontend/src/lib/refreshUser.ts)
- [frontend/src/lib/storeUtils.ts](frontend/src/lib/storeUtils.ts)
- [frontend/src/lib/toast.ts](frontend/src/lib/toast.ts)
- [frontend/src/lib/userDraftQuiesce.test.ts](frontend/src/lib/userDraftQuiesce.test.ts)
- [frontend/src/routes/(root)/(logged)/user/(user)/logout/+page@.svelte](frontend/src/routes/(root)/(logged)/user/(user)/logout/+page@.svelte)
- [frontend/src/routes/(root)/(logged)/user/cli-success/+page.svelte](frontend/src/routes/(root)/(logged)/user/cli-success/+page.svelte)
- [frontend/static/Inter-Variable.woff2](frontend/static/Inter-Variable.woff2)
- [frontend/static/tailwind_full.css](frontend/static/tailwind_full.css)
- [frontend/tailwind.config.cjs](frontend/tailwind.config.cjs)

</details>



## Purpose and Scope
This page covers the architectural design and implementation details of Windmill's frontend design system and shared UI component library. Built within the SvelteKit application (`frontend/src`), the design system standardizes styling via Tailwind CSS, provides robust accessible component primitives built on Melt UI and Svelte 5 runes, powers hierarchical navigation (breadcrumbs and page headers), implements global search capabilities, and drives the resource management interfaces (home item lists and tree views).

---

## 1. Tailwind Configuration and Design Tokens

Windmill's visual styling is managed through a centralized Tailwind configuration file (`frontend/tailwind.config.cjs`) that ingests design tokens generated from Figma (`tokens.json`) alongside custom dark mode configurations (`githubDark.json`) [frontend/tailwind.config.cjs:1-18](). 

The configuration translates design tokens into RGB CSS custom properties using `makeRgb` and `createColorDefinition` helpers [frontend/tailwind.config.cjs:22-32](). This approach allows Tailwind classes to support dynamic alpha channel modifications at runtime (e.g., `bg-surface-primary/50`).

```mermaid
graph TD
    TokensJSON["tokens.json"] --> MakeRgb["makeRgb utility"]
    GitHubDark["githubDark.json"] --> MakeRgb
    MakeRgb --> TailwindConfig["tailwind.config.cjs"]
    TailwindConfig --> AppCSS["app.css"]
    AppCSS --> PostCSS["PostCSS compiler"]
    PostCSS --> CompiledCSS["static/tailwind_full.css"]

    subCodeSources["Sources: frontend/tailwind.config.cjs, frontend/src/lib/assets/app.css"]
    style subCodeSources stroke-dasharray: 3 3
```
*Figure 1: Token Resolution Pipeline mapping raw design values to compiled Tailwind utility classes.*

Global styles, font faces (including Inter and Noto Color Emoji unicode splits), and scrollbar definitions are injected globally via `frontend/src/lib/assets/app.css` [frontend/src/lib/assets/app.css:1-169]().

Sources: `frontend/tailwind.config.cjs`, `frontend/src/lib/assets/app.css`

---

## 2. Core UI Component Primitives

Windmill implements a set of accessible, high-performance UI primitives. Components such as buttons, dropdowns, popovers, and alerts leverage Melt UI headless primitives combined with Svelte 5 state management.

### Buttons (`Button.svelte`)
The `Button` component (`frontend/src/lib/components/common/button/Button.svelte`) supports multiple variants (`accent`, `accent-secondary`, `default`, `subtle`), destructive tones, unified sizing (`unifiedSize` for `sm`, `md`, `lg`), integrated dropdown menus, and asynchronous loading states [frontend/src/lib/components/common/button/Button.svelte:26-148]().

### Popovers and Dropdowns (`Popover.svelte`, `DropdownV2.svelte`)
Overlays are anchored using Floating UI via `@melt-ui/svelte` wrappers. `Popover.svelte` (`frontend/src/lib/components/meltComponents/Popover.svelte`) and `DropdownV2.svelte` (`frontend/src/lib/components/DropdownV2.svelte`) manage focus traps, portal rendering (`overlayPortalTarget`), and external click handling (`pointerDownOutside`) [frontend/src/lib/components/meltComponents/Popover.svelte:115-164](), [frontend/src/lib/components/DropdownV2.svelte:90-121]().

```mermaid
graph TD
    UserEvent["User Interaction"] --> ButtonComp["Button.svelte"]
    UserEvent --> DropdownComp["DropdownV2.svelte"]
    UserEvent --> PopoverComp["Popover.svelte"]
    
    DropdownComp --> MeltMenu["createDropdownMenu (@melt-ui/svelte)"]
    PopoverComp --> MeltPopover["createPopover (@melt-ui/svelte)"]
    
    MeltMenu --> PortalTarget["overlayPortalTarget()"]
    MeltPopover --> PortalTarget
    PortalTarget --> DOM["DOM Overlay Root"]

    subCodeSources["Sources: frontend/src/lib/components/common/button/Button.svelte, frontend/src/lib/components/DropdownV2.svelte, frontend/src/lib/components/meltComponents/Popover.svelte"]
    style subCodeSources stroke-dasharray: 3 3
```
*Figure 2: Component Primitive Architecture displaying state coordination between Svelte wrappers and Melt UI headless primitives.*

Sources: `frontend/src/lib/components/common/button/Button.svelte`, `frontend/src/lib/components/meltComponents/Popover.svelte`, `frontend/src/lib/components/DropdownV2.svelte`

---

## 3. Page Layouts, Breadcrumbs, and Page Headers

Navigation hierarchy is rendered through `NavBreadcrumb.svelte` (`frontend/src/lib/components/NavBreadcrumb.svelte`) and managed via `pageHeaderRegistry.svelte.ts`. 

The breadcrumb trail combines workspace context, fork families, and path drill-downs into a single responsive control line [frontend/src/lib/components/NavBreadcrumb.svelte:1-74](). When horizontal space constraints occur, the layout shifts through predefined stages (`BAR_STAGES`, `shownPathLevels`) defined in `pageHeaderStages.ts` to truncate intermediate folder names before clipping primary resource titles.

Sources: `frontend/src/lib/components/NavBreadcrumb.svelte`, `frontend/src/lib/components/pageHeaderRegistry.svelte.ts`

---

## 4. Global Search and Quick Actions

Global search is implemented in `GlobalSearchModal.svelte` (`frontend/src/lib/components/search/GlobalSearchModal.svelte`), providing an application-wide command palette. 

The modal responds to shortcut prefixes to switch search modes:
* `>`: Search across completed workflow runs (`RunsSearch.svelte`) [frontend/src/lib/components/search/GlobalSearchModal.svelte:66-88]().
* `!`: Stream log output lookup [frontend/src/lib/components/search/GlobalSearchModal.svelte:67]().
* `#`: Content-based search across scripts, flows, and apps (`ContentSearchInner.svelte`) [frontend/src/lib/components/search/GlobalSearchModal.svelte:68]().
* `?`: Navigation and mode-switching commands [frontend/src/lib/components/search/GlobalSearchModal.svelte:69]().

Sources: `frontend/src/lib/components/search/GlobalSearchModal.svelte`, `frontend/src/lib/components/ContentSearchInner.svelte`

---

## 5. Home Item Lists and Tree Views

The Windmill workspace home view is structured around `ItemsList.svelte` (`frontend/src/lib/components/home/ItemsList.svelte`) and rendered hierarchically through `TreeViewRoot.svelte` (`frontend/src/lib/components/home/TreeViewRoot.svelte`) and `TreeView.svelte` (`frontend/src/lib/components/home/TreeView.svelte`).

### Filtering and URL Synchronization
`ItemsList.svelte` utilizes URL-synced filter instances (`useUrlSyncedFilterInstance`) to maintain search queries, owner scopes (`u/<user>`, `f/<folder>`), and item kinds (`script`, `flow`, `app`, `agent`) directly in browser search parameters [frontend/src/lib/components/home/ItemsList.svelte:90-169]().

### Tree Navigation and Lazy Loading
`TreeViewRoot.svelte` groups resources using `groupItems()` and handles virtualized root paging (`ROOT_PAGE`) alongside lazy per-owner fetching (`ownerLoad`) [frontend/src/lib/components/home/TreeViewRoot.svelte:1-139](). Nodes track expansion state and leaf item counts (`countLeaves`) to prevent excessive DOM mounting during tree expansion [frontend/src/lib/components/home/TreeView.svelte:1-140]().

Sources: `frontend/src/lib/components/home/ItemsList.svelte`, `frontend/src/lib/components/home/TreeViewRoot.svelte`, `frontend/src/lib/components/home/TreeView.svelte`

---

# Page: Settings and Admin UI

# Settings and Admin UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/.sqlx/query-ad943dcd77732868fb79fa7d6330fe3f297f5701e7ef8e3d6377a921d08360f9.json](backend/.sqlx/query-ad943dcd77732868fb79fa7d6330fe3f297f5701e7ef8e3d6377a921d08360f9.json)
- [backend/.sqlx/query-be004608fc1de826803f266dfce96e09e634977478443b6372bca5e3dd0ce5ff.json](backend/.sqlx/query-be004608fc1de826803f266dfce96e09e634977478443b6372bca5e3dd0ce5ff.json)
- [backend/windmill-api-integration-tests/tests/users.rs](backend/windmill-api-integration-tests/tests/users.rs)
- [cli/src/commands/gitsync-settings/converter.ts](cli/src/commands/gitsync-settings/converter.ts)
- [cli/src/commands/gitsync-settings/types.ts](cli/src/commands/gitsync-settings/types.ts)
- [cli/test/gitsync_converter_unit.test.ts](cli/test/gitsync_converter_unit.test.ts)
- [frontend/src/lib/components/AddUser.svelte](frontend/src/lib/components/AddUser.svelte)
- [frontend/src/lib/components/Description.svelte](frontend/src/lib/components/Description.svelte)
- [frontend/src/lib/components/GitDiffPreview.svelte](frontend/src/lib/components/GitDiffPreview.svelte)
- [frontend/src/lib/components/InviteUser.svelte](frontend/src/lib/components/InviteUser.svelte)
- [frontend/src/lib/components/SuperadminSettings.svelte](frontend/src/lib/components/SuperadminSettings.svelte)
- [frontend/src/lib/components/SuperadminSettingsInner.svelte](frontend/src/lib/components/SuperadminSettingsInner.svelte)
- [frontend/src/lib/components/UserSettings.svelte](frontend/src/lib/components/UserSettings.svelte)
- [frontend/src/lib/components/copilot/CustomAIPrompts.svelte](frontend/src/lib/components/copilot/CustomAIPrompts.svelte)
- [frontend/src/lib/components/git_sync/DetectionFlow.svelte](frontend/src/lib/components/git_sync/DetectionFlow.svelte)
- [frontend/src/lib/components/git_sync/GitSyncContext.svelte.ts](frontend/src/lib/components/git_sync/GitSyncContext.svelte.ts)
- [frontend/src/lib/components/git_sync/GitSyncModalManager.svelte](frontend/src/lib/components/git_sync/GitSyncModalManager.svelte)
- [frontend/src/lib/components/git_sync/GitSyncModeDisplay.svelte](frontend/src/lib/components/git_sync/GitSyncModeDisplay.svelte)
- [frontend/src/lib/components/git_sync/GitSyncRepositoryCard.svelte](frontend/src/lib/components/git_sync/GitSyncRepositoryCard.svelte)
- [frontend/src/lib/components/git_sync/GitSyncSection.svelte](frontend/src/lib/components/git_sync/GitSyncSection.svelte)
- [frontend/src/lib/components/git_sync/GitSyncSuccessModal.svelte](frontend/src/lib/components/git_sync/GitSyncSuccessModal.svelte)
- [frontend/src/lib/components/git_sync/PullWorkspaceModal.svelte](frontend/src/lib/components/git_sync/PullWorkspaceModal.svelte)
- [frontend/src/lib/components/git_sync/PushWorkspaceModal.svelte](frontend/src/lib/components/git_sync/PushWorkspaceModal.svelte)
- [frontend/src/lib/components/settings/AIUserSettings.svelte](frontend/src/lib/components/settings/AIUserSettings.svelte)
- [frontend/src/lib/components/settings/UserAIPromptsSettings.svelte](frontend/src/lib/components/settings/UserAIPromptsSettings.svelte)
- [frontend/src/lib/components/settings/WorkspaceOperatorSettings.svelte](frontend/src/lib/components/settings/WorkspaceOperatorSettings.svelte)
- [frontend/src/lib/components/settings/WorkspaceUserSettings.svelte](frontend/src/lib/components/settings/WorkspaceUserSettings.svelte)
- [frontend/src/lib/components/workspace/WorkspaceCard.svelte](frontend/src/lib/components/workspace/WorkspaceCard.svelte)
- [frontend/src/lib/components/workspace/WorkspaceIcon.svelte](frontend/src/lib/components/workspace/WorkspaceIcon.svelte)
- [frontend/src/lib/components/workspace/WorkspaceTreeView.svelte](frontend/src/lib/components/workspace/WorkspaceTreeView.svelte)
- [frontend/src/lib/components/workspaceSettings/CreateWorkspace.svelte](frontend/src/lib/components/workspaceSettings/CreateWorkspace.svelte)
- [frontend/src/lib/components/workspaceSettings/FilterList.svelte](frontend/src/lib/components/workspaceSettings/FilterList.svelte)
- [frontend/src/lib/components/workspaceSettings/GitSyncFilterSettings.svelte](frontend/src/lib/components/workspaceSettings/GitSyncFilterSettings.svelte)
- [frontend/src/lib/components/workspaceSettings/ModelTokenLimits.svelte](frontend/src/lib/components/workspaceSettings/ModelTokenLimits.svelte)
- [frontend/src/lib/services/JobManager.ts](frontend/src/lib/services/JobManager.ts)
- [frontend/src/routes/(root)/(logged)/user/(user)/create_workspace/+page.svelte](frontend/src/routes/(root)/(logged)/user/(user)/create_workspace/+page.svelte)
- [frontend/src/routes/(root)/(logged)/user/(user)/instance_settings/+page.svelte](frontend/src/routes/(root)/(logged)/user/(user)/instance_settings/+page.svelte)
- [frontend/src/routes/(root)/(logged)/user/(user)/workspaces/+page.svelte](frontend/src/routes/(root)/(logged)/user/(user)/workspaces/+page.svelte)

</details>



## Purpose and Scope

The Settings and Admin UI subsystem provides administrative and configuration interfaces for Windmill instances, workspaces, and individual users. It encompasses superadmin instance management, workspace creation and member administration, user settings and token generation, and advanced integrations such as multi-repository Git sync configuration. This wiki page documents the SvelteKit-based UI components, Svelte rune stores, context managers, and backend service calls that drive these configuration layers.

---

## 1. Instance and Superadmin Settings

Global instance configuration is managed via the superadmin settings drawer, anchored by `SuperadminSettings.svelte` and its internal component `SuperadminSettingsInner.svelte`. 

The superadmin interface supports two interaction modalities: standard form-based input groups and a `yamlMode` toggle that serializes and presents instance settings as raw YAML. Unsaved changes are tracked via the `hasUnsavedChanges` state variable, triggering a confirmation modal upon closure [frontend/src/lib/components/SuperadminSettings.svelte:25-69](). Reviewing changes invokes `DiffEditor.svelte` through dynamic import, rendering side-by-side or unified diffs between original and modified YAML payloads [frontend/src/lib/components/SuperadminSettings.svelte:85-184]().

Version checking against the backend is performed asynchronously on component mount via `SettingsService.backendUptodate()` [frontend/src/lib/components/SuperadminSettings.svelte:31-40](). Global user management, guest activity lists, and external JWT token registries are encapsulated within `SuperadminSettingsInner.svelte`, leveraging `UserService.listUsersAsSuperAdmin`, `UserService.listGuests`, and `UserService.listExtJwtTokens` respectively [frontend/src/lib/components/SuperadminSettingsInner.svelte:101-155]().

```mermaid
graph TD
    SuperadminSettings["SuperadminSettings.svelte"] -->|binds yamlMode| SuperadminSettingsInner["SuperadminSettingsInner.svelte"]
    SuperadminSettings -->|calls backendUptodate| SettingsService["SettingsService.backendUptodate"]
    SuperadminSettings -->|opens diff drawer| DiffEditor["DiffEditor.svelte"]
    SuperadminSettingsInner -->|fetches users| UserService["UserService.listUsersAsSuperAdmin"]
    SuperadminSettingsInner -->|fetches guests| GuestService["UserService.listGuests"]
    SuperadminSettingsInner -->|fetches JWT tokens| JwtService["UserService.listExtJwtTokens"]

    sublink1["Instance Config Flow"]
    style SuperadminSettings fill:#none,stroke:#333,stroke-width:2px
```
*Figure 1: Superadmin settings initialization and diff review architecture.*

**Sources:**
- `frontend/src/lib/components/SuperadminSettings.svelte` [frontend/src/lib/components/SuperadminSettings.svelte:1-215]()
- `frontend/src/lib/components/SuperadminSettingsInner.svelte` [frontend/src/lib/components/SuperadminSettingsInner.svelte:1-193]()

---

## 2. User Settings and Token Management

Individual user preferences, dark mode overrides, and personal API tokens are managed through the `UserSettings.svelte` component. Rendered as a 900px slide-over drawer, it provides theme variant toggles (`getDarkModeVariant()` and `setDarkModeVariant()`), user profile details (`UserInfoSettings.svelte`), AI preferences (`AIUserSettings.svelte`), and token management (`TokensTable.svelte`) [frontend/src/lib/components/UserSettings.svelte:1-135]().

The token table component handles creation and scoping of personal access tokens, supporting optional MCP (Model Context Protocol) integration modes via the `showMcpMode` and `openWithMcpMode` properties [frontend/src/lib/components/UserSettings.svelte:20-36]().

**Sources:**
- `frontend/src/lib/components/UserSettings.svelte` [frontend/src/lib/components/UserSettings.svelte:1-135]()

---

## 3. Workspace and User Management UI

Workspace navigation, listing, and switching are orchestrated through `workspaces/+page.svelte` and the global stores `usersWorkspaceStore` and `userWorkspaces` [frontend/src/routes/(root)/(logged)/user/(user)/workspaces/+page.svelte:1-173](). Workspaces are fetched via `WorkspaceService.listUserWorkspaces()` or `WorkspaceService.listWorkspacesAsSuperAdmin()` when superadmin privileges are active [frontend/src/routes/(root)/(logged)/user/(user)/workspaces/+page.svelte:95-114]().

Workspace-specific user administration (`WorkspaceUserSettings.svelte`) manages workspace memberships, auto-invite domain settings (`auto_invite`), service accounts, and execution usage tracking via `UserService.listUsersUsage` [frontend/src/lib/components/settings/WorkspaceUserSettings.svelte:1-173](). Additionally, it controls the `add_admins_and_developers_to_forks` setting through `WorkspaceService.editAddAdminsAndDevelopersToForks()` [frontend/src/lib/components/settings/WorkspaceUserSettings.svelte:129-144](). Workspace creation and forking are handled by `CreateWorkspace.svelte` and `CreateWorkspaceInner.svelte` [frontend/src/lib/components/workspaceSettings/CreateWorkspace.svelte:1-28]().

**Sources:**
- `frontend/src/routes/(root)/(logged)/user/(user)/workspaces/+page.svelte` [frontend/src/routes/(root)/(logged)/user/(user)/workspaces/+page.svelte:1-173]()
- `frontend/src/lib/components/settings/WorkspaceUserSettings.svelte` [frontend/src/lib/components/settings/WorkspaceUserSettings.svelte:1-173]()
- `frontend/src/lib/components/workspaceSettings/CreateWorkspace.svelte` [frontend/src/lib/components/workspaceSettings/CreateWorkspace.svelte:1-28]()

---

## 4. Git Sync Configuration UI

Git synchronization configuration allows workspaces to link code repositories stored in Git resources to Windmill objects (scripts, flows, apps, resources, variables). The subsystem is structured around several modular components and a dedicated Svelte context.

### Context and State Management (`GitSyncContext.svelte.ts`)
Repository configurations and synchronization states are managed through `createGitSyncContext()`, which maintains reactive Svelte `$state` arrays of repositories and test jobs [frontend/src/lib/components/git_sync/GitSyncContext.svelte.ts:69-74](). Validation states, duplicate path checks, and change detection against initial configurations are computed via helper functions (`getValidationStates`, `checkChanges`, `serializeRepository`) [frontend/src/lib/components/git_sync/GitSyncContext.svelte.ts:107-196]().

### UI Components
- **`GitSyncSection.svelte`**: The main container component that queries git sync eligibility via `WorkspaceService.getGitSyncEnabled()`, categorizes repositories into sync and promotion groups, and manages setup modal triggers [frontend/src/lib/components/git_sync/GitSyncSection.svelte:20-156]().
- **`GitSyncRepositoryCard.svelte`**: Renders individual repository cards, managing auto-pull configurations (`auto_pull`), fork sync rules, and branch promotion parameters (`use_individual_branch`, `group_by_folder`) [frontend/src/lib/components/git_sync/GitSyncRepositoryCard.svelte:1-166]().
- **`GitSyncFilterSettings.svelte`**: Configures path inclusion/exclusion filters (`include_path`, `excludes`) and object type toggles across `GitSyncObjectType` categories [frontend/src/lib/components/workspaceSettings/GitSyncFilterSettings.svelte:28-115]().

```mermaid
graph TD
    GitSyncSection["GitSyncSection.svelte"] -->|initializes context| GitSyncContext["createGitSyncContext(workspace)"]
    GitSyncSection -->|renders cards| RepoCard["GitSyncRepositoryCard.svelte"]
    GitSyncSection -->|queries eligibility| WorkspaceService["WorkspaceService.getGitSyncEnabled"]
    RepoCard -->|reads state| GitSyncContext
    GitSyncSection -->|renders filters| FilterSettings["GitSyncFilterSettings.svelte"]
    FilterSettings -->|updates types| GitSyncObjectType["GitSyncObjectType"]

    sublink2["Git Sync Data Flow"]
    style GitSyncSection fill:#none,stroke:#333,stroke-width:2px
```
*Figure 2: Git sync configuration and context management architecture.*

**Sources:**
- `frontend/src/lib/components/git_sync/GitSyncContext.svelte.ts` [frontend/src/lib/components/git_sync/GitSyncContext.svelte.ts:1-198]()
- `frontend/src/lib/components/git_sync/GitSyncSection.svelte` [frontend/src/lib/components/git_sync/GitSyncSection.svelte:1-156]()
- `frontend/src/lib/components/git_sync/GitSyncRepositoryCard.svelte` [frontend/src/lib/components/git_sync/GitSyncRepositoryCard.svelte:1-166]()
- `frontend/src/lib/components/workspaceSettings/GitSyncFilterSettings.svelte` [frontend/src/lib/components/workspaceSettings/GitSyncFilterSettings.svelte:1-115]()

---

# Page: AI and Copilot

# AI and Copilot

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai_evals/README.md](ai_evals/README.md)
- [ai_evals/adapters/frontend/core/global/globalEvalRunner.ts](ai_evals/adapters/frontend/core/global/globalEvalRunner.ts)
- [ai_evals/adapters/frontend/core/shared/baseEvalRunner.ts](ai_evals/adapters/frontend/core/shared/baseEvalRunner.ts)
- [ai_evals/adapters/frontend/core/shared/types.ts](ai_evals/adapters/frontend/core/shared/types.ts)
- [ai_evals/adapters/frontend/mockBackend.ts](ai_evals/adapters/frontend/mockBackend.ts)
- [ai_evals/adapters/frontend/vitestAdapter.test.ts](ai_evals/adapters/frontend/vitestAdapter.test.ts)
- [ai_evals/cases/global.yaml](ai_evals/cases/global.yaml)
- [ai_evals/core/types.ts](ai_evals/core/types.ts)
- [ai_evals/core/validators.test.ts](ai_evals/core/validators.test.ts)
- [ai_evals/core/validators.ts](ai_evals/core/validators.ts)
- [ai_evals/fixtures/frontend/global/initial/operator_ops_scripts.json](ai_evals/fixtures/frontend/global/initial/operator_ops_scripts.json)
- [ai_evals/modes/global.ts](ai_evals/modes/global.ts)
- [backend/tests/ai_agent_nul.rs](backend/tests/ai_agent_nul.rs)
- [backend/windmill-ai/Cargo.toml](backend/windmill-ai/Cargo.toml)
- [backend/windmill-ai/src/ai_bedrock.rs](backend/windmill-ai/src/ai_bedrock.rs)
- [backend/windmill-ai/src/ai_google.rs](backend/windmill-ai/src/ai_google.rs)
- [backend/windmill-ai/src/ai_providers.rs](backend/windmill-ai/src/ai_providers.rs)
- [backend/windmill-ai/src/credentials.rs](backend/windmill-ai/src/credentials.rs)
- [backend/windmill-ai/src/lib.rs](backend/windmill-ai/src/lib.rs)
- [backend/windmill-ai/src/model_context.rs](backend/windmill-ai/src/model_context.rs)
- [backend/windmill-ai/src/providers/anthropic.rs](backend/windmill-ai/src/providers/anthropic.rs)
- [backend/windmill-ai/src/providers/bedrock.rs](backend/windmill-ai/src/providers/bedrock.rs)
- [backend/windmill-ai/src/providers/google_ai.rs](backend/windmill-ai/src/providers/google_ai.rs)
- [backend/windmill-ai/src/providers/mod.rs](backend/windmill-ai/src/providers/mod.rs)
- [backend/windmill-ai/src/providers/openai.rs](backend/windmill-ai/src/providers/openai.rs)
- [backend/windmill-ai/src/providers/openrouter.rs](backend/windmill-ai/src/providers/openrouter.rs)
- [backend/windmill-ai/src/providers/other.rs](backend/windmill-ai/src/providers/other.rs)
- [backend/windmill-ai/src/proxy.rs](backend/windmill-ai/src/proxy.rs)
- [backend/windmill-ai/src/query_builder.rs](backend/windmill-ai/src/query_builder.rs)
- [backend/windmill-ai/src/sse.rs](backend/windmill-ai/src/sse.rs)
- [backend/windmill-ai/src/types.rs](backend/windmill-ai/src/types.rs)
- [backend/windmill-worker/src/ai/compaction.rs](backend/windmill-worker/src/ai/compaction.rs)
- [backend/windmill-worker/src/ai/mod.rs](backend/windmill-worker/src/ai/mod.rs)
- [frontend/src/lib/components/copilot/chat/AIChat.svelte](frontend/src/lib/components/copilot/chat/AIChat.svelte)
- [frontend/src/lib/components/copilot/chat/AIChatDisplay.svelte](frontend/src/lib/components/copilot/chat/AIChatDisplay.svelte)
- [frontend/src/lib/components/copilot/chat/AIChatInput.svelte](frontend/src/lib/components/copilot/chat/AIChatInput.svelte)
- [frontend/src/lib/components/copilot/chat/AIChatManager.svelte.ts](frontend/src/lib/components/copilot/chat/AIChatManager.svelte.ts)
- [frontend/src/lib/components/copilot/chat/AIChatManager.test.ts](frontend/src/lib/components/copilot/chat/AIChatManager.test.ts)
- [frontend/src/lib/components/copilot/chat/AIChatMessage.svelte](frontend/src/lib/components/copilot/chat/AIChatMessage.svelte)
- [frontend/src/lib/components/copilot/chat/AssistantMessage.svelte](frontend/src/lib/components/copilot/chat/AssistantMessage.svelte)
- [frontend/src/lib/components/copilot/chat/ContextElementBadge.svelte](frontend/src/lib/components/copilot/chat/ContextElementBadge.svelte)
- [frontend/src/lib/components/copilot/chat/ContextManager.svelte.ts](frontend/src/lib/components/copilot/chat/ContextManager.svelte.ts)
- [frontend/src/lib/components/copilot/chat/ContextTextarea.svelte](frontend/src/lib/components/copilot/chat/ContextTextarea.svelte)
- [frontend/src/lib/components/copilot/chat/ToolContentDisplay.svelte](frontend/src/lib/components/copilot/chat/ToolContentDisplay.svelte)
- [frontend/src/lib/components/copilot/chat/ToolExecutionDisplay.svelte](frontend/src/lib/components/copilot/chat/ToolExecutionDisplay.svelte)
- [frontend/src/lib/components/copilot/chat/context.ts](frontend/src/lib/components/copilot/chat/context.ts)
- [frontend/src/lib/components/copilot/chat/global/core.test.ts](frontend/src/lib/components/copilot/chat/global/core.test.ts)
- [frontend/src/lib/components/copilot/chat/global/core.ts](frontend/src/lib/components/copilot/chat/global/core.ts)
- [frontend/src/lib/components/copilot/chat/global/userDraftAdapter.ts](frontend/src/lib/components/copilot/chat/global/userDraftAdapter.ts)
- [frontend/src/lib/components/copilot/chat/global/workspaceItems.ts](frontend/src/lib/components/copilot/chat/global/workspaceItems.ts)
- [frontend/src/lib/components/copilot/chat/monaco-adapter.ts](frontend/src/lib/components/copilot/chat/monaco-adapter.ts)
- [frontend/src/lib/components/copilot/chat/script/CodeDisplay.svelte](frontend/src/lib/components/copilot/chat/script/CodeDisplay.svelte)
- [frontend/src/lib/components/copilot/chat/shared.test.ts](frontend/src/lib/components/copilot/chat/shared.test.ts)
- [frontend/src/lib/components/copilot/chat/shared.ts](frontend/src/lib/components/copilot/chat/shared.ts)
- [frontend/src/lib/components/copilot/chat/workspaceTools.ts](frontend/src/lib/components/copilot/chat/workspaceTools.ts)
- [frontend/src/lib/components/copilot/shared.ts](frontend/src/lib/components/copilot/shared.ts)

</details>



## Purpose and Scope
This page provides a high-level overview of Windmill's artificial intelligence layer, encompassing the copilot chat interface in the frontend [frontend/src/lib/components/copilot/chat/AIChatManager.svelte.ts](), AI agent flow steps, backend provider proxying [backend/windmill-ai/src/proxy.rs](), system prompt pipelines, and the comprehensive AI evaluation harness (`ai_evals`).

Windmill's AI capabilities are split across client-side UI chat management, backend execution of agentic loops and provider communication, and rigid testing schemas to ensure output correctness.

---

## 5.1 Copilot Chat Architecture
The copilot chat architecture coordinates multi-turn conversational interactions within the Windmill UI. It revolves around `AIChatManager.svelte.ts` [frontend/src/lib/components/copilot/chat/AIChatManager.svelte.ts](), which manages message histories, state transitions, and context injection. 

Key aspects include:
- **Chat Loop**: Managed by routines in `chatLoop.ts` [frontend/src/lib/components/copilot/chat/AIChatManager.svelte.ts:121](), coordinating message streaming, user confirmations, and tool calls.
- **Context Management**: Handled via `ContextManager.svelte.ts`, tracking selected resources, code snippets, variables, and database schemas.
- **Autonomy Modes**: Ranging from strict permission-asking (`AIAutonomyMode.DEFAULT`) to read-only planning (`AIAutonomyMode.PLAN`) and auto-accept modes (`AIAutonomyMode.YOLO`) [frontend/src/lib/components/copilot/chat/AIChatManager.svelte.ts:130]().
- **Chat Modes**: Specialized prompts and toolsets for Script chat, Flow chat, App chat, and Global navigation mode.

For details, see [Copilot Chat Architecture](#5.1).

```mermaid
graph TD
  UI["AIChatDisplay.svelte"] -->|User Input| CM["AIChatManager.svelte.ts"]
  CM -->|Manages Context| CX["ContextManager.svelte.ts"]
  CM -->|Executes Loop| CL["chatLoop.ts"]
  CL -->|Calls Tools| WT["workspaceTools.ts"]
  CL -->|Streams Response| AI["AI Provider Proxy"]

  sub5.1_sources["Sources: frontend/src/lib/components/copilot/chat/AIChatManager.svelte.ts, frontend/src/lib/components/copilot/chat/chatLoop.ts"]
```
Sources: frontend/src/lib/components/copilot/chat/AIChatManager.svelte.ts, frontend/src/lib/components/copilot/chat/chatLoop.ts

---

## 5.2 AI Providers and Backend AI Executor
Windmill’s backend integrates with major AI providers via `windmill-ai`, implementing provider adapters for OpenAI, Anthropic, Google, and AWS Bedrock [backend/windmill-ai/src/ai_providers.rs](). 

Key components include:
- **Provider Proxying & SSE**: The backend proxy handles streaming responses using Server-Sent Events (SSE) [backend/windmill-ai/src/sse.rs]() and normalizes requests across providers.
- **AI Executor (`ai_executor`)**: Executes agentic steps and tools on the backend worker tier [backend/windmill-worker/src/ai/mod.rs]().
- **Workspace AI Settings**: Manages custom credentials, provider configurations, and model switches per workspace.

For details, see [AI Providers and Backend AI Executor](#5.2).

```mermaid
graph TD
  API["API / Worker Tier"] -->|Requests| P["backend/windmill-ai/src/proxy.rs"]
  P -->|OpenAI Adapter| OA["backend/windmill-ai/src/providers/openai.rs"]
  P -->|Anthropic Adapter| AN["backend/windmill-ai/src/providers/anthropic.rs"]
  P -->|Google Adapter| GO["backend/windmill-ai/src/providers/google_ai.rs"]
  P -->|Bedrock Adapter| BR["backend/windmill-ai/src/providers/bedrock.rs"]
  
  sub5.2_sources["Sources: backend/windmill-ai/src/proxy.rs, backend/windmill-ai/src/ai_providers.rs"]
```
Sources: backend/windmill-ai/src/proxy.rs, backend/windmill-ai/src/providers/openai.rs

---

## 5.3 System Prompts and Skills
System prompts and auto-generated skills provide context and tool definitions to language models. 
- **Generation Pipeline**: Scripts under `system_prompts/` (such as `generate.py`) compile language-specific base prompts, auto-generated skills, and JSON schemas into bundled assets [frontend/src/lib/components/copilot/chat/global/core.ts:130]().
- **Distribution**: These prompts are bundled directly into the CLI and the frontend application to maintain synchronized tooling schemas.

For details, see [System Prompts and Skills](#5.3).

```mermaid
graph TD
  PY["system_prompts/generate.py"] -->|Compiles schemas & base| SP["system_prompts package"]
  SP -->|Bundles into| CLI["wmill CLI"]
  SP -->|Bundles into| FE["Frontend Application"]

  sub5.3_sources["Sources: frontend/src/lib/components/copilot/chat/global/core.ts"]
```
Sources: frontend/src/lib/components/copilot/chat/global/core.ts

---

## 5.4 AI Evaluations (`ai_evals`)
The `ai_evals` package provides a harness for testing and validating AI agent behavior across different prompts and use cases.
- **Harness Structure**: Consists of test cases (`ai_evals/cases/`), mock fixtures (`ai_evals/fixtures/`), validation rules (`ai_evals/core/validators.ts`), and adapters for frontend/CLI evaluation execution [ai_evals/cases/global.yaml:1]().
- **Scheduled CI Runs**: Validates model output stability, tool selection accuracy, and draft correctness automatically in continuous integration pipelines.

For details, see [AI Evaluations (ai_evals)](#5.4).

```mermaid
graph TD
  TC["ai_evals/cases/global.yaml"] -->|Test Case| Runner["GlobalEvalRunner"]
  FX["ai_evals/fixtures/"] -->|Workspace State| Runner
  Runner -->|Executes Turns| MockBE["Mock Backend / Frontend Adapter"]
  Runner -->|Validates Output| Val["ai_evals/core/validators.ts"]

  sub5.4_sources["Sources: ai_evals/cases/global.yaml, ai_evals/core/validators.ts"]
```
Sources: ai_evals/cases/global.yaml, ai_evals/core/validators.ts

---

# Page: Copilot Chat Architecture

# Copilot Chat Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai_evals/README.md](ai_evals/README.md)
- [ai_evals/adapters/frontend/core/flow/fileHelpers.ts](ai_evals/adapters/frontend/core/flow/fileHelpers.ts)
- [ai_evals/adapters/frontend/core/global/globalEvalRunner.ts](ai_evals/adapters/frontend/core/global/globalEvalRunner.ts)
- [ai_evals/adapters/frontend/core/shared/baseEvalRunner.ts](ai_evals/adapters/frontend/core/shared/baseEvalRunner.ts)
- [ai_evals/adapters/frontend/core/shared/types.ts](ai_evals/adapters/frontend/core/shared/types.ts)
- [ai_evals/adapters/frontend/mockBackend.ts](ai_evals/adapters/frontend/mockBackend.ts)
- [ai_evals/adapters/frontend/vitestAdapter.test.ts](ai_evals/adapters/frontend/vitestAdapter.test.ts)
- [ai_evals/cases/global.yaml](ai_evals/cases/global.yaml)
- [ai_evals/core/types.ts](ai_evals/core/types.ts)
- [ai_evals/core/validators.test.ts](ai_evals/core/validators.test.ts)
- [ai_evals/core/validators.ts](ai_evals/core/validators.ts)
- [ai_evals/fixtures/frontend/global/initial/operator_ops_scripts.json](ai_evals/fixtures/frontend/global/initial/operator_ops_scripts.json)
- [ai_evals/modes/global.ts](ai_evals/modes/global.ts)
- [frontend/src/lib/components/copilot/autocomplete/Autocompletor.ts](frontend/src/lib/components/copilot/autocomplete/Autocompletor.ts)
- [frontend/src/lib/components/copilot/autocomplete/request.ts](frontend/src/lib/components/copilot/autocomplete/request.ts)
- [frontend/src/lib/components/copilot/chat/AIChat.svelte](frontend/src/lib/components/copilot/chat/AIChat.svelte)
- [frontend/src/lib/components/copilot/chat/AIChatDisplay.svelte](frontend/src/lib/components/copilot/chat/AIChatDisplay.svelte)
- [frontend/src/lib/components/copilot/chat/AIChatInput.svelte](frontend/src/lib/components/copilot/chat/AIChatInput.svelte)
- [frontend/src/lib/components/copilot/chat/AIChatManager.svelte.ts](frontend/src/lib/components/copilot/chat/AIChatManager.svelte.ts)
- [frontend/src/lib/components/copilot/chat/AIChatManager.test.ts](frontend/src/lib/components/copilot/chat/AIChatManager.test.ts)
- [frontend/src/lib/components/copilot/chat/AIChatMessage.svelte](frontend/src/lib/components/copilot/chat/AIChatMessage.svelte)
- [frontend/src/lib/components/copilot/chat/AssistantMessage.svelte](frontend/src/lib/components/copilot/chat/AssistantMessage.svelte)
- [frontend/src/lib/components/copilot/chat/ContextElementBadge.svelte](frontend/src/lib/components/copilot/chat/ContextElementBadge.svelte)
- [frontend/src/lib/components/copilot/chat/ContextManager.svelte.ts](frontend/src/lib/components/copilot/chat/ContextManager.svelte.ts)
- [frontend/src/lib/components/copilot/chat/ContextTextarea.svelte](frontend/src/lib/components/copilot/chat/ContextTextarea.svelte)
- [frontend/src/lib/components/copilot/chat/ToolContentDisplay.svelte](frontend/src/lib/components/copilot/chat/ToolContentDisplay.svelte)
- [frontend/src/lib/components/copilot/chat/ToolExecutionDisplay.svelte](frontend/src/lib/components/copilot/chat/ToolExecutionDisplay.svelte)
- [frontend/src/lib/components/copilot/chat/context.ts](frontend/src/lib/components/copilot/chat/context.ts)
- [frontend/src/lib/components/copilot/chat/flow/FlowAIChat.svelte](frontend/src/lib/components/copilot/chat/flow/FlowAIChat.svelte)
- [frontend/src/lib/components/copilot/chat/flow/core.ts](frontend/src/lib/components/copilot/chat/flow/core.ts)
- [frontend/src/lib/components/copilot/chat/flow/editableFlowJson.test.ts](frontend/src/lib/components/copilot/chat/flow/editableFlowJson.test.ts)
- [frontend/src/lib/components/copilot/chat/flow/editableFlowJson.ts](frontend/src/lib/components/copilot/chat/flow/editableFlowJson.ts)
- [frontend/src/lib/components/copilot/chat/flow/flowValueSettings.ts](frontend/src/lib/components/copilot/chat/flow/flowValueSettings.ts)
- [frontend/src/lib/components/copilot/chat/flow/helperUtils.test.ts](frontend/src/lib/components/copilot/chat/flow/helperUtils.test.ts)
- [frontend/src/lib/components/copilot/chat/flow/helperUtils.ts](frontend/src/lib/components/copilot/chat/flow/helperUtils.ts)
- [frontend/src/lib/components/copilot/chat/flow/utils.test.ts](frontend/src/lib/components/copilot/chat/flow/utils.test.ts)
- [frontend/src/lib/components/copilot/chat/global/core.test.ts](frontend/src/lib/components/copilot/chat/global/core.test.ts)
- [frontend/src/lib/components/copilot/chat/global/core.ts](frontend/src/lib/components/copilot/chat/global/core.ts)
- [frontend/src/lib/components/copilot/chat/global/userDraftAdapter.ts](frontend/src/lib/components/copilot/chat/global/userDraftAdapter.ts)
- [frontend/src/lib/components/copilot/chat/global/workspaceItems.ts](frontend/src/lib/components/copilot/chat/global/workspaceItems.ts)
- [frontend/src/lib/components/copilot/chat/monaco-adapter.ts](frontend/src/lib/components/copilot/chat/monaco-adapter.ts)
- [frontend/src/lib/components/copilot/chat/script/CodeDisplay.svelte](frontend/src/lib/components/copilot/chat/script/CodeDisplay.svelte)
- [frontend/src/lib/components/copilot/chat/script/core.ts](frontend/src/lib/components/copilot/chat/script/core.ts)
- [frontend/src/lib/components/copilot/chat/shared.test.ts](frontend/src/lib/components/copilot/chat/shared.test.ts)
- [frontend/src/lib/components/copilot/chat/shared.ts](frontend/src/lib/components/copilot/chat/shared.ts)
- [frontend/src/lib/components/copilot/chat/workspaceTools.ts](frontend/src/lib/components/copilot/chat/workspaceTools.ts)
- [frontend/src/lib/components/copilot/shared.ts](frontend/src/lib/components/copilot/shared.ts)
- [frontend/src/lib/components/copilot/utils.ts](frontend/src/lib/components/copilot/utils.ts)
- [frontend/src/lib/components/flows/flowDeleteUtils.ts](frontend/src/lib/components/flows/flowDeleteUtils.ts)
- [frontend/src/lib/components/flows/flowDiff.testUtils.ts](frontend/src/lib/components/flows/flowDiff.testUtils.ts)
- [frontend/src/lib/components/flows/flowDiff.ts](frontend/src/lib/components/flows/flowDiff.ts)
- [frontend/src/lib/components/flows/flowDiffManager.svelte.test.ts](frontend/src/lib/components/flows/flowDiffManager.svelte.test.ts)
- [frontend/src/lib/components/flows/flowDiffManager.svelte.ts](frontend/src/lib/components/flows/flowDiffManager.svelte.ts)

</details>



## Purpose and Scope

This wiki page details the architecture of Windmill's AI Copilot chat subsystem. It covers the core state orchestrator `AIChatManager`, the iterative chat loop, dynamic context management, multi-level autonomy modes, message compaction, tool execution visualization, and specialized chat modes (script, flow, and app editors).

---

## 1. AIChatManager and State Lifecycle

The central orchestrator for all copilot chat interactions is `AIChatManager`, implemented as a Svelte 5 rune-based state class [frontend/src/lib/components/copilot/chat/AIChatManager.svelte.ts:1-179](). It coordinates message threads, active toolsets, workspace mutation targets, streaming completion responses, and session persistence.

Chats operate under distinct `AIMode` configurations (such as global workspace chat or localized editor chats) and maintain an execution lifecycle that tracks user prompts, model reasoning steps, and tool execution outputs [frontend/src/lib/components/copilot/chat/AIChatManager.svelte.ts:49-106]().

```mermaid
graph TD
    sub5[""User Interface Layer""]
    sub4[""AIChatDisplay.svelte""] --> |"Drives"| sub3[""AIChatManager.svelte.ts""]
    sub3 --> |"Executes Loop"| sub2[""chatLoop.ts""]
    sub2 --> |"Invokes Tools"| sub1[""workspaceTools.ts""]
    sub3 --> |"Manages Context"| sub0[""ContextManager.svelte.ts""]

    sub5 -.-> sub4
    sub4 -.-> sub3
    sub3 -.-> sub2
    sub2 -.-> sub1
    sub3 -.-> sub0
```
*Sources: [frontend/src/lib/components/copilot/chat/AIChatManager.svelte.ts:1-125](), [frontend/src/lib/components/copilot/chat/AIChatDisplay.svelte:45-55]()*

---

## 2. Chat Loop and Execution Flow

The conversational turn cycle is governed by `runChatLoop` [frontend/src/lib/components/copilot/chat/chatLoop.ts](). When a user submits a prompt, the system compiles the current system prompt, active context elements, attached files, and conversation history into a structured payload for the configured AI provider.

During a turn, the model may request one or more tool calls. The execution engine intercepts these tool calls, evaluates permission gates based on current autonomy settings, executes the corresponding TypeScript functions (e.g., workspace mutations, script linting, flow modifications), and feeds the resulting JSON or error outputs back into the model until a terminal text response is reached.

```mermaid
sequenceDiagram
    participant User as "AIChatDisplay.svelte"
    participant Manager as "AIChatManager.svelte.ts"
    participant Loop as "runChatLoop()"
    participant Tool as "workspaceTools.ts"

    User->>Manager: "sendRequest()"
    Manager->>Loop: "runChatLoop(messages, tools)"
    loop Iterative Tool Execution
        Loop->>Model: "Chat Completion Request"
        Model-->>Loop: "Tool Call Request"
        Loop->>Tool: "Execute Tool Function"
        Tool-->>Loop: "Tool Result / Output"
    end
    Loop-->>Manager: "Final Assistant Message"
    Manager-->>User: "Update Display State"
```
*Sources: [frontend/src/lib/components/copilot/chat/AIChatManager.svelte.ts:115-125](), [frontend/src/lib/components/copilot/chat/AIChatDisplay.svelte:1-55]()*, [frontend/src/lib/components/copilot/chat/chatLoop.ts:1-130]()

---

## 3. Context Management

Context ingestion bridges the user's immediate workspace references and the model's token window. The `ContextManager` tracks active context elements such as selected files, database schemas, environment variables, open scripts, and flow modules [frontend/src/lib/components/copilot/chat/ContextManager.svelte.ts]().

Users can invoke mentions using the `@` symbol within `ContextTextarea.svelte`, triggering floating autocomplete pickers that query workspace items [frontend/src/lib/components/copilot/chat/ContextTextarea.svelte:75-122](). Token consumption and context window boundaries are continuously monitored using utilities in `tokenUsage.ts` to prevent context overflow [frontend/src/lib/components/copilot/chat/tokenUsage.ts]().

```mermaid
graph TD
    sub3[""User Input""] --> |"Types @mention"| sub2[""ContextTextarea.svelte""]
    sub2 --> |"Queries"| sub1[""ContextManager.svelte.ts""]
    sub1 --> |"Resolves Items"| sub0[""workspaceItems.ts""]
    sub0 --> |"Injects Elements"| sub4[""ChatCompletionPayload""]

    sub3 -.-> sub2
    sub2 -.-> sub1
    sub1 -.-> sub0
    sub0 -.-> sub4
```
*Sources: [frontend/src/lib/components/copilot/chat/ContextTextarea.svelte:75-122](), [frontend/src/lib/components/copilot/chat/ContextManager.svelte.ts:1-50](), [frontend/src/lib/components/copilot/chat/workspaceItems.ts:1-205]()*

---

## 4. Autonomy Modes and Permissions

Windmill Copilot supports multiple autonomy postures governed by the `AIAutonomyMode` enum [frontend/src/lib/components/copilot/chat/AIChatManager.svelte.ts:45-50]():

1. **`AIAutonomyMode.PLAN` (Plan / Read-Only)**: The assistant researches and drafts an execution plan for user approval before modifying any resources or code.
2. **`AIAutonomyMode.DEFAULT` (Ask Permission)**: Requires explicit user confirmation for destructive actions, edits, and tool executions [frontend/src/lib/components/copilot/chat/AIChatDisplay.svelte:113-125]().
3. **`AIAutonomyMode.ACCEPT_EDIT` (Auto-Accept Edits)**: Automatically applies script and flow code modifications without prompting, while still requiring confirmation for external tool calls [frontend/src/lib/components/copilot/chat/AIChatDisplay.svelte:139-145]().
4. **`AIAutonomyMode.YOLO` (Bypass Permissions)**: Automatically executes both code edits and tool calls without confirmation prompts [frontend/src/lib/components/copilot/chat/AIChatDisplay.svelte:149-157]().

```mermaid
graph TD
    sub3[""Tool Execution Request""] --> sub2{"AIChatManager.svelte.ts\nAutonomy Mode Check"}
    sub2 --> |"PLAN"| sub1[""Read-only / Generate Plan""]
    sub2 --> |"DEFAULT"| sub0[""Prompt User for Confirmation""]
    sub2 --> |"ACCEPT_EDIT"| sub4[""Auto-Accept Code Edits, Ask for Tools""]
    sub2 --> |"YOLO"| sub5[""Execute Automatically""]
```
*Sources: [frontend/src/lib/components/copilot/chat/AIChatManager.svelte.ts:45-50](), [frontend/src/lib/components/copilot/chat/AIChatDisplay.svelte:110-158]()*

---

## 5. History Compaction

To maintain performance and fit within LLM context limits during long-running conversational sessions, the chat engine employs automatic compaction routines (`compactionPrompt.ts`) [frontend/src/lib/components/copilot/chat/compactionPrompt.ts](). When message history exceeds model thresholds, historical tool exchanges and intermediate reasoning messages are compressed into structured summary nodes using specialized summarization prompts while preserving key workspace state changes and variable references.

---

## 6. Tool Execution Display & UI Interactivity

Tool execution events are rendered in the chat stream via `ToolExecutionDisplay.svelte` [frontend/src/lib/components/copilot/chat/ToolExecutionDisplay.svelte:1-55](). This component manages collapsible execution cards, live spinners for running tools, status indicators for errors or successful completions, and confirmation footers (`ToolConfirmationFooter.svelte`) for pausing execution pending user review.

Depending on the tool invoked, specialized cards are rendered:
- `ToolDiffCard`: Displays code diff patches for script and flow edits (`hasToolCodeDiff`) [frontend/src/lib/components/copilot/chat/ToolDiffCard.svelte]().
- `RunScriptCard`: Renders test run forms, parameter inputs, and execution logs for scripts and flows [frontend/src/lib/components/copilot/chat/RunScriptCard.svelte]().
- `AskUserQuestionDisplay`: Handles interactive prompts requiring user input during agent execution [frontend/src/lib/components/copilot/chat/AskUserQuestionDisplay.svelte]().

```mermaid
graph TD
    sub2[""Tool Execution Event""] --> sub1[""ToolExecutionDisplay.svelte""]
    sub1 --> sub0{"Tool Type"}
    sub0 --> |"Diff / Edit"| sub3[""ToolDiffCard.svelte""]
    sub0 --> |"Test Run / Script"| sub4[""RunScriptCard.svelte""]
    sub0 --> |"User Prompt"| sub5[""AskUserQuestionDisplay.svelte""]
    sub0 --> |"Standard Tool"| sub6[""ToolContentDisplay.svelte""]
```
*Sources: [frontend/src/lib/components/copilot/chat/ToolExecutionDisplay.svelte:1-150](), [frontend/src/lib/components/copilot/chat/ToolContentDisplay.svelte]()*

---

## 7. Chat Modes (Script, Flow, and App)

The copilot operates across different specialized editor contexts, adapting its system prompts, available tools, and mutation handlers accordingly:

- **Script Chat Mode**: Utilizes `script/core.ts` to supply language-specific execution context (Python, TypeScript, Bun, Go, SQL dialects, etc.), resource type schemas, lint result formatting, and ATA (Automatic Type Acquisition) bindings [frontend/src/lib/components/copilot/chat/script/core.ts:1-180]().
- **Flow Chat Mode**: Uses `flow/core.ts` and `FlowAIChat.svelte` to manage step graphs, inline script sessions, input transforms, and diff management (`flowDiffManager`) [frontend/src/lib/components/copilot/chat/flow/core.ts:85-145](), [frontend/src/lib/components/copilot/chat/flow/FlowAIChat.svelte:35-140]().
- **App Chat Mode**: Coordinates visual app builder states, component hierarchies, and raw app policy adjustments.
- **Global Workspace Mode**: Integrates workspace-wide CRUD operations for scripts, flows, schedules, variables, resources, and triggers via `workspaceTools.ts` [frontend/src/lib/components/copilot/chat/workspaceTools.ts]().

---

# Page: AI Providers and Backend AI Executor

# AI Providers and Backend AI Executor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/tests/ai_agent_nul.rs](backend/tests/ai_agent_nul.rs)
- [backend/windmill-ai/Cargo.toml](backend/windmill-ai/Cargo.toml)
- [backend/windmill-ai/src/ai_bedrock.rs](backend/windmill-ai/src/ai_bedrock.rs)
- [backend/windmill-ai/src/ai_google.rs](backend/windmill-ai/src/ai_google.rs)
- [backend/windmill-ai/src/ai_providers.rs](backend/windmill-ai/src/ai_providers.rs)
- [backend/windmill-ai/src/credentials.rs](backend/windmill-ai/src/credentials.rs)
- [backend/windmill-ai/src/lib.rs](backend/windmill-ai/src/lib.rs)
- [backend/windmill-ai/src/model_context.rs](backend/windmill-ai/src/model_context.rs)
- [backend/windmill-ai/src/providers/anthropic.rs](backend/windmill-ai/src/providers/anthropic.rs)
- [backend/windmill-ai/src/providers/bedrock.rs](backend/windmill-ai/src/providers/bedrock.rs)
- [backend/windmill-ai/src/providers/google_ai.rs](backend/windmill-ai/src/providers/google_ai.rs)
- [backend/windmill-ai/src/providers/mod.rs](backend/windmill-ai/src/providers/mod.rs)
- [backend/windmill-ai/src/providers/openai.rs](backend/windmill-ai/src/providers/openai.rs)
- [backend/windmill-ai/src/providers/openrouter.rs](backend/windmill-ai/src/providers/openrouter.rs)
- [backend/windmill-ai/src/providers/other.rs](backend/windmill-ai/src/providers/other.rs)
- [backend/windmill-ai/src/proxy.rs](backend/windmill-ai/src/proxy.rs)
- [backend/windmill-ai/src/query_builder.rs](backend/windmill-ai/src/query_builder.rs)
- [backend/windmill-ai/src/sse.rs](backend/windmill-ai/src/sse.rs)
- [backend/windmill-ai/src/types.rs](backend/windmill-ai/src/types.rs)
- [backend/windmill-api/src/ai.rs](backend/windmill-api/src/ai.rs)
- [backend/windmill-worker/src/ai/compaction.rs](backend/windmill-worker/src/ai/compaction.rs)
- [backend/windmill-worker/src/ai/mod.rs](backend/windmill-worker/src/ai/mod.rs)
- [backend/windmill-worker/src/ai/tools.rs](backend/windmill-worker/src/ai/tools.rs)
- [backend/windmill-worker/src/ai_executor.rs](backend/windmill-worker/src/ai_executor.rs)
- [frontend/src/lib/aiStore.test.ts](frontend/src/lib/aiStore.test.ts)
- [frontend/src/lib/aiStore.ts](frontend/src/lib/aiStore.ts)
- [frontend/src/lib/components/copilot/chat/ContextUsageIndicator.svelte](frontend/src/lib/components/copilot/chat/ContextUsageIndicator.svelte)
- [frontend/src/lib/components/copilot/chat/anthropic.test.ts](frontend/src/lib/components/copilot/chat/anthropic.test.ts)
- [frontend/src/lib/components/copilot/chat/anthropic.ts](frontend/src/lib/components/copilot/chat/anthropic.ts)
- [frontend/src/lib/components/copilot/chat/chatLoop.test.ts](frontend/src/lib/components/copilot/chat/chatLoop.test.ts)
- [frontend/src/lib/components/copilot/chat/chatLoop.ts](frontend/src/lib/components/copilot/chat/chatLoop.ts)
- [frontend/src/lib/components/copilot/chat/openai-responses.test.ts](frontend/src/lib/components/copilot/chat/openai-responses.test.ts)
- [frontend/src/lib/components/copilot/chat/openai-responses.ts](frontend/src/lib/components/copilot/chat/openai-responses.ts)
- [frontend/src/lib/components/copilot/lib.anthropicRouting.test.ts](frontend/src/lib/components/copilot/lib.anthropicRouting.test.ts)
- [frontend/src/lib/components/copilot/lib.test.ts](frontend/src/lib/components/copilot/lib.test.ts)
- [frontend/src/lib/components/copilot/lib.ts](frontend/src/lib/components/copilot/lib.ts)
- [frontend/src/lib/components/copilot/modelConfig.ts](frontend/src/lib/components/copilot/modelConfig.ts)
- [frontend/src/lib/components/copilot/reasoningRegistry.test.ts](frontend/src/lib/components/copilot/reasoningRegistry.test.ts)
- [frontend/src/lib/components/copilot/reasoningRegistry.ts](frontend/src/lib/components/copilot/reasoningRegistry.ts)
- [frontend/src/lib/components/flows/flowInfers.ts](frontend/src/lib/components/flows/flowInfers.ts)
- [frontend/src/lib/components/workspaceSettings/AISettings.svelte](frontend/src/lib/components/workspaceSettings/AISettings.svelte)

</details>



## Purpose and Scope
This document details the architecture and implementation of Windmill's AI integration layer. It covers the `windmill-ai` provider adapters (OpenAI, Anthropic, Google AI, AWS Bedrock), proxy routing and Server-Sent Events (SSE) streaming infrastructure in `windmill-api`, the backend worker's agentic loop (`ai_executor.rs`) and tool execution pipeline, and workspace-level AI configurations.

Sources: `backend/windmill-ai/src/ai_providers.rs`, `backend/windmill-api/src/ai.rs`, `backend/windmill-worker/src/ai_executor.rs` [backend/windmill-ai/src/ai_providers.rs:1-160](), [backend/windmill-api/src/ai.rs:1-122](), [backend/windmill-worker/src/ai_executor.rs:1-107]()

---

## 1. AI Provider Adapters (`windmill-ai`)

Windmill abstracts heterogeneous model APIs through modular provider adapters located in `windmill-ai`. The core data structure defining supported providers is the `AIProvider` enum [backend/windmill-ai/src/ai_providers.rs:113-135]().

```rust
#[derive(Serialize, Deserialize, Debug, Eq, PartialEq, Hash, Clone)]
#[serde(rename_all = "lowercase")]
pub enum AIProvider {
    OpenAI,
    #[serde(rename = "azure_openai")]
    AzureOpenAI,
    #[serde(rename = "azure_foundry")]
    AzureFoundry,
    Anthropic,
    Mistral,
    DeepSeek,
    GoogleAI,
    Groq,
    OpenRouter,
    TogetherAI,
    CustomAI,
    #[serde(rename = "aws_bedrock")]
    AWSBedrock,
    TypeSafe,
    Cloudflare,
}
```

### Platform Variants and Specializations
- **Google Vertex AI**: Both Anthropic and Google AI adapters support standard cloud endpoints as well as enterprise routing through Google Vertex AI, governed by the `AIPlatform` variant (`AIPlatform::GoogleVertexAi`) [backend/windmill-ai/src/ai_providers.rs:103-109]().
- **AWS Bedrock**: Handled via `ai_bedrock.rs` supporting OIDC role assumptions and AWS region configuration using environment variables or workspace credentials [backend/windmill-ai/src/ai_bedrock.rs:1-100]().
- **Reasoning Controls**: Models with internal reasoning (such as OpenAI o-series or Claude 5.x point releases) use a shared reasoning regulation module (`backend/windmill-ai/src/providers/mod.rs`) that maps effort selectors to provider-native parameters, supporting the `none` sentinel to disable reasoning where permitted [backend/windmill-ai/src/providers/mod.rs:11-31]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    UI["Frontend AISettings.svelte"] -->|AIConfig| API["windmill-api /api/ai"]
    API -->|ProviderCredentials| QB["windmill-ai query_builder.rs"]
    QB -->|AIProvider::Anthropic| AnthropicAdapter["windmill-ai/src/providers/anthropic.rs"]
    QB -->|AIProvider::OpenAI| OpenAIAdapter["windmill-ai/src/providers/openai.rs"]
    QB -->|AIProvider::AWSBedrock| BedrockAdapter["windmill-ai/src/ai_bedrock.rs"]
    QB -->|AIProvider::GoogleAI| GoogleAdapter["windmill-ai/src/providers/google_ai.rs"]
```
*Figure 1: Natural language routing from client configurations down to provider-specific Rust query builders.*

Sources: `backend/windmill-ai/src/ai_providers.rs`, `backend/windmill-ai/src/providers/mod.rs`, `backend/windmill-ai/src/ai_bedrock.rs` [backend/windmill-ai/src/ai_providers.rs:100-140](), [backend/windmill-ai/src/providers/mod.rs:1-45](), [backend/windmill-ai/src/ai_bedrock.rs:1-50]()

---

## 2. Proxy Layer and SSE Streaming

The `windmill-api` crate exposes endpoints that proxy incoming LLM requests to underlying providers. This layer centralizes security checks, request caching, and SSE stream parsing.

### HTTP Client and Security
Outbound AI HTTP requests are managed by a pooled `HTTP_CLIENT` built via `ai_http_client_builder()` [backend/windmill-api/src/ai.rs:114-116](). To protect against Server-Side Request Forgery (SSRF) and credential leaks via HTTP redirects:
- Redirects are explicitly disabled (`reqwest::redirect::Policy::none()`) [backend/windmill-api/src/ai.rs:151-159]().
- Target URLs are validated against `ALLOW_PRIVATE_AI_BASE_URLS` using strict SSRF checks [backend/windmill-ai/src/ai_providers.rs:26-30]().
- Total request execution timeouts (including streaming chunks) are governed by `AI_REQUEST_TIMEOUT_SECONDS` (defaulting to 3600 seconds / 1 hour) [backend/windmill-api/src/ai.rs:50-112]().

### Caching and Invalidation
Workspace-level credentials and ephemeral tokens are cached via `AI_REQUEST_CACHE` (capped at 500 entries) [backend/windmill-api/src/ai.rs:120](). When workspace settings change, `invalidate_ai_request_cache_for_workspace` purges stored credentials and associated AWS STS assumed roles [backend/windmill-api/src/ai.rs:133-141]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    Req["Axum Route /api/ai/chat"] -->|HeaderMap & Bytes| Handler["windmill-api/src/ai.rs"]
    Handler -->|validate_ai_url| SSRF["windmill_ai::ssrf::validate_url"]
    Handler -->|AI_REQUEST_CACHE| Cache["quick_cache::sync::Cache"]
    Cache -->|Reqwest Client| Target["External AI Provider API"]
    Target -->|SSE Stream| SSEParser["windmill_ai::sse::SSEParser"]
    SSEParser -->|StreamEventProcessor| StreamOut["Client SSE Response"]
```
*Figure 2: Data flow for proxied AI requests, caching, and Server-Sent Events parsing.*

Sources: `backend/windmill-api/src/ai.rs`, `backend/windmill-ai/src/ai_providers.rs`, `backend/windmill-ai/src/sse.rs` [backend/windmill-api/src/ai.rs:30-160](), [backend/windmill-ai/src/ai_providers.rs:1-40](), [backend/windmill-ai/src/sse.rs:1-50]()

---

## 3. Backend AI Executor and Agent Steps (`ai_executor.rs`)

The background job worker executes agent steps within flows using `ai_executor.rs`. This implements a multi-turn ReAct loop where the model analyzes conversation state, emits text or tool calls, and processes responses iteratively.

### Core Agent Loop Execution
The agent loop runs up to a defined ceiling (`DEFAULT_MAX_AGENT_ITERATIONS = 10`, bounded by `HARD_MAX_AGENT_ITERATIONS = 1000`) [backend/windmill-worker/src/ai_executor.rs:105-106](). 

Each iteration involves:
1. **Memory Management & Compaction**: If conversation history exceeds token thresholds, `compact_if_needed` summarizes older messages via `Compactor` to fit within the model's context window [backend/windmill-worker/src/ai_executor.rs:159-183]().
2. **Query Building & Request dispatch**: Building requests using `create_chat_completions_query_builder` [backend/windmill-worker/src/ai_executor.rs:34-36]().
3. **Tool Dispatch & Execution**: Executing requested function calls or Model Context Protocol (MCP) tools via `execute_tool_calls` [backend/windmill-worker/src/ai/tools.rs:92-100]().

### Tool Execution Framework
Tools are handled in `backend/windmill-worker/src/ai/tools.rs`. `ToolExecutionContext` carries database connections, job metadata, occupancy metrics, and cancellation tokens (`killpill_rx`) [backend/windmill-worker/src/ai/tools.rs:52-89]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    Job["MiniPulledJob"] -->|Run Agent Step| Exec["windmill-worker/src/ai_executor.rs"]
    Exec -->|compact_if_needed| Compactor["windmill-worker/src/ai/compaction.rs"]
    Exec -->|QueryBuilder| LLM["External LLM Provider"]
    LLM -->|OpenAIToolCall| ToolRunner["windmill-worker/src/ai/tools.rs::execute_tool_calls"]
    ToolRunner -->|Evaluate Transform| ScriptRunner["worker_flow::evaluate_input_transform"]
    ToolRunner -->|Execute MCP Tool| MCP["windmill_mcp::McpClient"]
    ToolRunner -->|Append Result| Exec
```
*Figure 3: Execution lifecycle of an agent step and dynamic tool dispatch.*

Sources: `backend/windmill-worker/src/ai_executor.rs`, `backend/windmill-worker/src/ai/tools.rs`, `backend/windmill-worker/src/ai/compaction.rs` [backend/windmill-worker/src/ai_executor.rs:1-200](), [backend/windmill-worker/src/ai/tools.rs:50-150](), [backend/windmill-worker/src/ai/compaction.rs:1-50]()

---

## 4. Workspace AI Settings

Workspace AI configuration is managed through the Svelte frontend component `AISettings.svelte` and backed by the `AIConfig` schema [frontend/src/lib/components/workspaceSettings/AISettings.svelte:1-50]().

### Configuration Parameters
Workspaces can customize:
- **Provider API Keys & Endpoints**: Credential storage for OpenAI, Anthropic, Google AI, and custom AI endpoints.
- **Model Roster**: Default models for chat (`default_model`), metadata inference (`metadata_model`), and code completion (`code_completion_model`) [frontend/src/lib/components/workspaceSettings/AISettings.svelte:85-90]().
- **Token and Context Limits**: Per-model max token constraints (`max_tokens_per_model`) and context window configurations (`context_window_per_model`) [frontend/src/lib/components/workspaceSettings/AISettings.svelte:89-91]().
- **System Prompts and Overrides**: Workspace-scoped system prompt templates for script generation, editing, and error fixing [frontend/src/lib/components/workspaceSettings/AISettings.svelte:88]().

Settings are synchronized with the backend API (`WorkspaceService` and `ResourceService`), updating instance or workspace isolation policies accordingly [frontend/src/lib/components/workspaceSettings/AISettings.svelte:2-10]().

Sources: `frontend/src/lib/components/workspaceSettings/AISettings.svelte`, `frontend/src/lib/components/copilot/lib.ts` [frontend/src/lib/components/workspaceSettings/AISettings.svelte:1-120](), [frontend/src/lib/components/copilot/lib.ts:1-70]()

---

# Page: System Prompts and Skills

# System Prompts and Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/windmill-types/src/flows.rs](backend/windmill-types/src/flows.rs)
- [cli/src/commands/app/new.ts](cli/src/commands/app/new.ts)
- [cli/src/guidance/core.ts](cli/src/guidance/core.ts)
- [cli/src/guidance/skills.gen.ts](cli/src/guidance/skills.gen.ts)
- [frontend/src/lib/components/apps/editor/AppEditorHeaderDeploy.svelte](frontend/src/lib/components/apps/editor/AppEditorHeaderDeploy.svelte)
- [frontend/src/lib/components/copilot/chat/flow/openFlow.json](frontend/src/lib/components/copilot/chat/flow/openFlow.json)
- [frontend/src/lib/components/copilot/chat/flow/openFlowZod.gen.ts](frontend/src/lib/components/copilot/chat/flow/openFlowZod.gen.ts)
- [python-client/wmill/wmill/client.py](python-client/wmill/wmill/client.py)
- [system_prompts/README.md](system_prompts/README.md)
- [system_prompts/auto-generated/cli/cli-commands.md](system_prompts/auto-generated/cli/cli-commands.md)
- [system_prompts/auto-generated/flow.md](system_prompts/auto-generated/flow.md)
- [system_prompts/auto-generated/index.d.ts](system_prompts/auto-generated/index.d.ts)
- [system_prompts/auto-generated/index.ts](system_prompts/auto-generated/index.ts)
- [system_prompts/auto-generated/prompts.d.ts](system_prompts/auto-generated/prompts.d.ts)
- [system_prompts/auto-generated/prompts.ts](system_prompts/auto-generated/prompts.ts)
- [system_prompts/auto-generated/script.md](system_prompts/auto-generated/script.md)
- [system_prompts/auto-generated/sdks/python.md](system_prompts/auto-generated/sdks/python.md)
- [system_prompts/auto-generated/sdks/typescript.md](system_prompts/auto-generated/sdks/typescript.md)
- [system_prompts/auto-generated/skills/cli-commands/SKILL.md](system_prompts/auto-generated/skills/cli-commands/SKILL.md)
- [system_prompts/auto-generated/skills/raw-app/SKILL.md](system_prompts/auto-generated/skills/raw-app/SKILL.md)
- [system_prompts/auto-generated/skills/write-flow/SKILL.md](system_prompts/auto-generated/skills/write-flow/SKILL.md)
- [system_prompts/auto-generated/skills/write-script-bun/SKILL.md](system_prompts/auto-generated/skills/write-script-bun/SKILL.md)
- [system_prompts/auto-generated/skills/write-script-bunnative/SKILL.md](system_prompts/auto-generated/skills/write-script-bunnative/SKILL.md)
- [system_prompts/auto-generated/skills/write-script-deno/SKILL.md](system_prompts/auto-generated/skills/write-script-deno/SKILL.md)
- [system_prompts/auto-generated/skills/write-script-python3/SKILL.md](system_prompts/auto-generated/skills/write-script-python3/SKILL.md)
- [system_prompts/base/flow-base.md](system_prompts/base/flow-base.md)
- [system_prompts/base/raw-app-cli.md](system_prompts/base/raw-app-cli.md)
- [system_prompts/base/raw-app.md](system_prompts/base/raw-app.md)
- [system_prompts/generate.py](system_prompts/generate.py)
- [system_prompts/utils.py](system_prompts/utils.py)
- [typescript-client/build.jsr.sh](typescript-client/build.jsr.sh)
- [typescript-client/build.sh](typescript-client/build.sh)
- [typescript-client/client.ts](typescript-client/client.ts)
- [typescript-client/publish.jsr.sh](typescript-client/publish.jsr.sh)

</details>



This page documents Windmill's system prompt generation pipeline (`system_prompts/generate.py`), its base markdown templates (`system_prompts/base/`), auto-generated skills and schemas (`cli/src/guidance/skills.gen.ts`), and how these artifacts are bundled into the Windmill CLI (`cli/`) and frontend applications to power the AI copilot and agentic workflows.

---

## 1. The `system_prompts` Generation Pipeline (`generate.py`)

The `system_prompts` subsystem operates as an offline build pipeline that compiles static markdown guides, TypeScript/Python client SDK signatures, and the OpenFlow OpenAPI specification into unified, structured guidance assets and TypeScript export modules [system_prompts/generate.py:1-16]().

The generator script `system_prompts/generate.py` performs the following key phases:
1. **SDK Parsing:** Uses custom regular expression extractors (`extract_ts_functions`, `extract_ts_types`) for TypeScript [system_prompts/generate.py:72-165]() and Python's `ast` module (`extract_py_functions`) to parse SDK functions, docstrings, parameters, and return types while filtering out `@internal` or `.. deprecated::` markers [system_prompts/generate.py:173-218]().
2. **OpenFlow & OpenAPI Ingestion:** Parses `openflow.openapi.yaml` and backend OpenAPI specs to establish structural rules for flows, preprocessors, failure handlers, and AI agent modules.
3. **Artifact Assembly:** Bundles base files (`base/`) with generated SDK references into structured markdown documents (`output/sdks/`, `output/schemas/`) and TypeScript export bundles (`auto-generated/prompts.ts`, `auto-generated/skills.gen.ts`) [system_prompts/generate.py:1-16]().

Diagram: Pipeline Natural Language Space to Code Entity Space
```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    A["UserPromptOrAgentGoal"]
    B["BaseMarkdownGuides"]
  end

  subgraph "GenerationPipeline"
    C["generate.py"]
    D["utils.py"]
  end

  subgraph "CodeEntitySpace"
    E["system_prompts/auto-generated/prompts.ts"]
    F["cli/src/guidance/skills.gen.ts"]
    G["openflow.openapi.yaml"]
  end

  B --> C
  C --> D
  D --> E
  D --> F
  G --> C
  E --> A
  F --> A
```
Sources: `system_prompts/generate.py:1-65`, `system_prompts/auto-generated/prompts.ts:1-29`

---

## 2. Base Documentation and Language Guidance (`base/`)

The foundational instruction sets for writing Windmill scripts, flows, and raw apps reside in `system_prompts/base/`. These files establish strict constraints that AI agents and developers must follow.

- **Script Writing Principles (`SCRIPT_BASE`):** Defined in `system_prompts/auto-generated/prompts.ts`, scripts receive parameters as inputs, handle resources via `RT.<Name>` or custom `c_<name>` TypedDicts, use `main` as the entrypoint (async in TypeScript), and support preprocessor scripts receiving an `event` parameter [system_prompts/auto-generated/prompts.ts:3-28]().
- **Flow Building Rules (`FLOW_BASE`):** Defined in `system_prompts/auto-generated/prompts.ts`, flows adhere to OpenFlow schemas where `value.modules` handles sequential steps, while `value.preprocessor_module` and `value.failure_module` are reserved top-level structural fields [system_prompts/auto-generated/prompts.ts:30-75]().
- **AI Agent Modules (`aiagent`):** Defines LLM steps capable of tool-calling (`flowmodule`, `mcp`, `websearch`) and chat-mode integration (`chat_input_enabled: true`) [system_prompts/auto-generated/prompts.ts:96-146]().

Sources: `system_prompts/auto-generated/prompts.ts:1-146`, `system_prompts/base/raw-app.md:1-45`

---

## 3. Auto-Generated Skills and Schemas (`skills.gen.ts`)

The build pipeline compiles granular agent skills into `cli/src/guidance/skills.gen.ts`. Each skill consists of frontmatter metadata (`SkillMetadata`) containing its name, description, and optional `languageKey`, alongside the full markdown content loaded inline into `SKILL_CONTENT` [cli/src/guidance/skills.gen.ts:1-44]().

### Skill Catalog Structure

| Skill Name | Target Context / Description | Associated File Path |
| :--- | :--- | :--- |
| `write-script-bun` | Default TypeScript script authoring | `system_prompts/auto-generated/skills/write-script-bun/SKILL.md` |
| `write-script-python3` | Python script authoring | `system_prompts/auto-generated/skills/write-script-python3/SKILL.md` |
| `write-flow` | OpenFlow creation and step management | `system_prompts/auto-generated/skills/write-flow/SKILL.md` |
| `raw-app` | Raw app scaffolding and frontend bindings | `system_prompts/auto-generated/skills/raw-app/SKILL.md` |
| `cli-commands` | Windmill CLI invocation and global options | `system_prompts/auto-generated/skills/cli-commands/SKILL.md` |

Sources: `cli/src/guidance/skills.gen.ts:1-42`, `system_prompts/auto-generated/skills/cli-commands/SKILL.md:1-18`

---

## 4. Bundling into CLI and Frontend

Once generated, prompts and skills are consumed by the CLI (`cli/`) and the SvelteKit frontend copilot (`frontend/src/lib/components/copilot/`).

- **CLI Bundling:** The CLI embeds `skills.gen.ts` to provide local AI assistants and command runtimes with precise context regarding command syntax, workspace synchronization, and local script previewing (`wmill script preview`) [cli/src/guidance/skills.gen.ts:1-76]().
- **Frontend Copilot Integration:** The SvelteKit frontend injects these auto-generated prompt bases and OpenAPI flow schemas (`openFlow.json`, `openFlowZod.gen.ts`) into the chat manager (`AIChatManager`) to support natural language generation of flows, scripts, and raw app components.

Diagram: Bundling and Runtime Consumption Pipeline
```mermaid
graph TD
  subgraph "CodeEntitySpace"
    H["system_prompts/generate.py"]
    I["system_prompts/auto-generated/prompts.ts"]
    J["cli/src/guidance/skills.gen.ts"]
  end

  subgraph "ConsumerBinariesAndPackages"
    K["cli/src/main.rs"]
    L["frontend/src/lib/components/copilot/AIChatManager.ts"]
  end

  H --> I
  H --> J
  I --> L
  J --> K
  K --> M["UserTerminalExecution"]
  L --> N["BrowserCopilotUI"]
```
Sources: `system_prompts/generate.py:1-16`, `cli/src/guidance/skills.gen.ts:1-44`

---

# Page: AI Evaluations (ai_evals)

# AI Evaluations (ai_evals)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ai-evals-scheduled.yml](.github/workflows/ai-evals-scheduled.yml)
- [ai_evals/README.md](ai_evals/README.md)
- [ai_evals/adapters/cli/codex.test.ts](ai_evals/adapters/cli/codex.test.ts)
- [ai_evals/adapters/cli/codex.ts](ai_evals/adapters/cli/codex.ts)
- [ai_evals/adapters/cli/mutation.ts](ai_evals/adapters/cli/mutation.ts)
- [ai_evals/adapters/cli/runtime.test.ts](ai_evals/adapters/cli/runtime.test.ts)
- [ai_evals/adapters/cli/runtime.ts](ai_evals/adapters/cli/runtime.ts)
- [ai_evals/adapters/frontend/core/global/globalEvalRunner.ts](ai_evals/adapters/frontend/core/global/globalEvalRunner.ts)
- [ai_evals/adapters/frontend/core/shared/baseEvalRunner.ts](ai_evals/adapters/frontend/core/shared/baseEvalRunner.ts)
- [ai_evals/adapters/frontend/core/shared/types.ts](ai_evals/adapters/frontend/core/shared/types.ts)
- [ai_evals/adapters/frontend/mockBackend.ts](ai_evals/adapters/frontend/mockBackend.ts)
- [ai_evals/adapters/frontend/vitestAdapter.test.ts](ai_evals/adapters/frontend/vitestAdapter.test.ts)
- [ai_evals/cases/global.yaml](ai_evals/cases/global.yaml)
- [ai_evals/core/cases.test.ts](ai_evals/core/cases.test.ts)
- [ai_evals/core/models.test.ts](ai_evals/core/models.test.ts)
- [ai_evals/core/models.ts](ai_evals/core/models.ts)
- [ai_evals/core/types.ts](ai_evals/core/types.ts)
- [ai_evals/core/validators.test.ts](ai_evals/core/validators.test.ts)
- [ai_evals/core/validators.ts](ai_evals/core/validators.ts)
- [ai_evals/fixtures/frontend/global/initial/operator_ops_scripts.json](ai_evals/fixtures/frontend/global/initial/operator_ops_scripts.json)
- [ai_evals/modes/cli.ts](ai_evals/modes/cli.ts)
- [ai_evals/modes/global.ts](ai_evals/modes/global.ts)
- [cli/src/commands/resource/resource.ts](cli/src/commands/resource/resource.ts)
- [frontend/src/lib/components/copilot/chat/AIChat.svelte](frontend/src/lib/components/copilot/chat/AIChat.svelte)
- [frontend/src/lib/components/copilot/chat/AIChatDisplay.svelte](frontend/src/lib/components/copilot/chat/AIChatDisplay.svelte)
- [frontend/src/lib/components/copilot/chat/AIChatInput.svelte](frontend/src/lib/components/copilot/chat/AIChatInput.svelte)
- [frontend/src/lib/components/copilot/chat/AIChatManager.svelte.ts](frontend/src/lib/components/copilot/chat/AIChatManager.svelte.ts)
- [frontend/src/lib/components/copilot/chat/AIChatManager.test.ts](frontend/src/lib/components/copilot/chat/AIChatManager.test.ts)
- [frontend/src/lib/components/copilot/chat/AIChatMessage.svelte](frontend/src/lib/components/copilot/chat/AIChatMessage.svelte)
- [frontend/src/lib/components/copilot/chat/AssistantMessage.svelte](frontend/src/lib/components/copilot/chat/AssistantMessage.svelte)
- [frontend/src/lib/components/copilot/chat/ContextElementBadge.svelte](frontend/src/lib/components/copilot/chat/ContextElementBadge.svelte)
- [frontend/src/lib/components/copilot/chat/ContextManager.svelte.ts](frontend/src/lib/components/copilot/chat/ContextManager.svelte.ts)
- [frontend/src/lib/components/copilot/chat/ContextTextarea.svelte](frontend/src/lib/components/copilot/chat/ContextTextarea.svelte)
- [frontend/src/lib/components/copilot/chat/ToolContentDisplay.svelte](frontend/src/lib/components/copilot/chat/ToolContentDisplay.svelte)
- [frontend/src/lib/components/copilot/chat/ToolExecutionDisplay.svelte](frontend/src/lib/components/copilot/chat/ToolExecutionDisplay.svelte)
- [frontend/src/lib/components/copilot/chat/context.ts](frontend/src/lib/components/copilot/chat/context.ts)
- [frontend/src/lib/components/copilot/chat/global/core.test.ts](frontend/src/lib/components/copilot/chat/global/core.test.ts)
- [frontend/src/lib/components/copilot/chat/global/core.ts](frontend/src/lib/components/copilot/chat/global/core.ts)
- [frontend/src/lib/components/copilot/chat/global/userDraftAdapter.ts](frontend/src/lib/components/copilot/chat/global/userDraftAdapter.ts)
- [frontend/src/lib/components/copilot/chat/global/workspaceItems.ts](frontend/src/lib/components/copilot/chat/global/workspaceItems.ts)
- [frontend/src/lib/components/copilot/chat/monaco-adapter.ts](frontend/src/lib/components/copilot/chat/monaco-adapter.ts)
- [frontend/src/lib/components/copilot/chat/script/CodeDisplay.svelte](frontend/src/lib/components/copilot/chat/script/CodeDisplay.svelte)
- [frontend/src/lib/components/copilot/chat/shared.test.ts](frontend/src/lib/components/copilot/chat/shared.test.ts)
- [frontend/src/lib/components/copilot/chat/shared.ts](frontend/src/lib/components/copilot/chat/shared.ts)
- [frontend/src/lib/components/copilot/chat/workspaceTools.ts](frontend/src/lib/components/copilot/chat/workspaceTools.ts)
- [frontend/src/lib/components/copilot/reasoningParity.json](frontend/src/lib/components/copilot/reasoningParity.json)
- [frontend/src/lib/components/copilot/shared.ts](frontend/src/lib/components/copilot/shared.ts)
- [rust-client/src/client.rs](rust-client/src/client.rs)

</details>



## Purpose and Scope

The `ai_evals` harness provides a rigorous, declarative testing and evaluation framework for Windmill’s AI layer, including the Copilot chat agents, tool-use logic, script and flow generation, and CLI interactions. It tests whether LLMs correctly handle multi-turn conversational sequences, invoke the appropriate backend tools, and produce valid workspace artifacts (such as scripts, flows, schedules, and triggers) without violating security or functional constraints.

Sources: [ai_evals/cases/global.yaml:1-188](), [.github/workflows/ai-evals-scheduled.yml:1-30]()

---

## 1. Evaluation Cases and YAML Structure

Evaluation cases are defined as declarative test suites in YAML format under `ai_evals/cases/`. Each case specifies a natural language prompt, optional initial workspace fixtures, runtime limits (such as maximum conversation turns), and explicit validation assertions.

### Case Schema & Structure
An evaluation case comprises:
- `id`: Unique identifier for the test case (e.g., `global-test1-script-create`).
- `prompt`: The natural language instruction given to the AI agent.
- `initial`: Path to a JSON fixture seeding the workspace state before the test starts.
- `runtime`: Execution constraints like `maxTurns`.
- `validate`: Assertions on generated drafts (e.g., `draftCountExactly`, `requiredDrafts`, `forbiddenDrafts`).
- `toolExpect`: Assertions on tool usage (`requiredToolsUsed`, `forbiddenToolsUsed`).
- `judgeChecklist`: Semantic items evaluated for task completion.

```mermaid
graph TD
    sub54_NLSpace["NaturalLanguagePrompt"] --> sub54_Runner["globalEvalRunner.ts"]
    sub54_Runner --> sub54_ToolCode["write_script / write_flow"]
    sub54_ToolCode --> sub54_Validator["validators.ts"]

    sub54_NLSpace:::hidden
    sub54_Runner:::hidden
    sub54_ToolCode:::hidden
    sub54_Validator:::hidden
```
*Diagram 1: Natural Language Space to Code Entity Bridge for Evaluation Execution.*

Sources: [ai_evals/cases/global.yaml:1-29](), [ai_evals/cases/global.yaml:30-57]()

---

## 2. Evaluation Modes and Adapters

The evaluation framework supports multiple operating adapters that run test cases against distinct execution targets, bridging test definitions with the frontend agent architecture or CLI runtime.

### Frontend and CLI Adapters
- **Frontend Adapter**: Executes test prompts inside a simulated UI environment [ai_evals/adapters/frontend/core/global/globalEvalRunner.ts](), utilizing mock backends [ai_evals/adapters/frontend/mockBackend.ts]() to track script and flow drafts created via tool calls.
- **CLI Adapter**: Executes evaluations against the `wmill` command-line interface runtime [ai_evals/adapters/cli/runtime.ts](), verifying command outputs and generated workspace metadata.

```mermaid
graph TD
    sub54_CaseFile["global.yaml"] --> sub54_ModeGlobal["global.ts"]
    sub54_ModeGlobal --> sub54_RunnerBase["baseEvalRunner.ts"]
    sub54_RunnerBase --> sub54_MockBE["mockBackend.ts"]
    sub54_MockBE --> sub54_DraftStore["userDraft.svelte"]

    sub54_CaseFile:::hidden
    sub54_ModeGlobal:::hidden
    sub54_RunnerBase:::hidden
    sub54_MockBE:::hidden
    sub54_DraftStore:::hidden
```
*Diagram 2: Evaluation Data Flow from YAML Case to Mock Backend Draft Store.*

Sources: [ai_evals/cases/global.yaml:1-188](), [ai_evals/adapters/frontend/core/global/globalEvalRunner.ts:1-50](), [ai_evals/adapters/frontend/mockBackend.ts:1-50](), [ai_evals/adapters/cli/runtime.ts:1-40]()

---

## 3. Validators and Assertions

Once an evaluation turn completes, validators inspect the resulting state (workspace drafts, tool invocation logs, and final outputs) against rules defined in the test case.

### Key Validation Checks
- **Draft Count & Presence**: Asserts that the exact number of expected script, flow, schedule, or trigger drafts have been created (`draftCountExactly`, `requiredDrafts`) [ai_evals/cases/global.yaml:9-17]().
- **Tool Constraints**: Validates that required tools (`write_script`, `write_schedule`) were called and forbidden tools (`deploy_workspace_item`, `delete_workspace_item`) were avoided [ai_evals/cases/global.yaml:18-23]().
- **Content Matching**: Confirms that generated code structures contain required patterns or property values (`valueIncludes`) [ai_evals/cases/global.yaml:15-17]().

Sources: [ai_evals/cases/global.yaml:9-28](), [ai_evals/core/validators.ts:1-50]()

---

## 4. Models and Provider Integration

Evaluations can target multiple LLM providers and model versions through the model configuration module. This ensures that agent capabilities, function calling schema adherence, and code formatting remain stable across provider updates.

Sources: [ai_evals/core/models.ts:1-40]()

---

## 5. Scheduled CI Runs and Automation

To prevent regressions in AI agent behavior, evaluation suites execute automatically via GitHub Actions workflows. 

### CI Workflow Configuration
- **Workflow Path**: `.github/workflows/ai-evals-scheduled.yml`
- **Trigger**: Runs on scheduled cron intervals and manual dispatches.
- **Reporting**: Collects evaluation failure summaries, diff metrics, and test pass/fail ratios.

Sources: [.github/workflows/ai-evals-scheduled.yml:1-30]()

---

# Page: Client Libraries and CLI

# Client Libraries and CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/main.ts](cli/src/main.ts)
- [typescript-client/jsr.json](typescript-client/jsr.json)

</details>



## Purpose and Scope

This document provides a high-level overview of Windmill's official client libraries, SDKs, and the `wmill` CLI. These tools enable programmatic interaction with the Windmill API, local development workflows, code synchronization, and frontend embedding. 

For deep technical details, implementation specifics, and advanced usage, refer to the following child pages:
- [TypeScript Client](#6.1)
- [Python Clients](#6.2)
- [PowerShell, Go and Rust Clients](#6.3)
- [wmill CLI](#6.4)
- [Chat SDK and Embedding](#6.5)

---

## SDK Ecosystem Overview

Windmill provides a robust multi-language SDK ecosystem allowing developers to integrate workflows, execute scripts, and manage resources natively within their preferred technology stacks. All client libraries authenticate via API tokens or cookies and target the OpenAPI-defined REST API.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLI["wmill CLI"]
        TSClient["TypeScript SDK"]
        PyClient["Python SDK"]
        PsClient["PowerShell Module"]
    end
    
    subgraph "CodeEntitySpace"
        MainTS["cli/src/main.ts"]
        JSRConfig["typescript-client/jsr.json"]
        WmillPy["wmill / wmill_pg"]
        WindmillClientPS["WindmillClient"]
    end
    
    CLI --> MainTS
    TSClient --> JSRConfig
    PyClient --> WmillPy
    PsClient --> WindmillClientPS
```

Sources: [cli/src/main.ts:1-60](), [typescript-client/jsr.json:1-9]()

---

## Client Libraries

The official SDKs cover multiple runtime environments, ensuring type-safe access to scripts, flows, variables, and resources:

- **TypeScript Client**: Published to npm and JSR (`@windmill/windmill`), supporting dual-format exports (ESM/CJS) for browser, Node.js, Deno, and Bun environments. For details, see [TypeScript Client](#6.1).
- **Python Clients**: Includes `wmill` for general API operations and `wmill_pg` for runtime helpers (`get_variable`, `get_state`, `S3Object`) and Pandas integrations. For details, see [Python Clients](#6.2).
- **PowerShell, Go, and Rust Clients**: Cmdlets for Windows automation via `WindmillClient`, alongside dedicated Go and Rust SDKs. For details, see [PowerShell, Go and Rust Clients](#6.3).

Sources: [typescript-client/jsr.json:1-9]()

---

## wmill CLI

The `wmill` CLI serves as the primary developer tool for managing Windmill instances, synchronizing local codebases with remote workspaces, and performing local testing and bootstrapping. 

The command router is initialized in `cli/src/main.ts`, mapping subcommands such as `script`, `flow`, `app`, `workspace`, `sync`, and `dev` to their respective execution logic.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CommandRouter["CLI Command Router"]
        SyncEngine["Sync & Push/Pull"]
        DevServer["Local Development"]
    end
    
    subgraph "CodeEntitySpace"
        MainTS["cli/src/main.ts"]
        SyncModule["sync.ts"]
        DevModule["dev.ts"]
    end
    
    CommandRouter --> MainTS
    SyncEngine --> SyncModule
    DevServer --> DevModule
```

For details on configuration options, push/pull mechanics, metadata generation, and Git sync integration, see [wmill CLI](#6.4).

Sources: [cli/src/main.ts:1-60]()

---

## Chat SDK and Embedding

Windmill provides specialized SDKs for building AI-driven conversational interfaces and embedding workflows into external applications:
- **Chat SDK (`chat-sdk`)**: Integrates with `ai-sdk` and `assistant-ui` adapters, providing streaming, history management, attachment handling, and React bindings.
- **React SDK (`react-sdk`)**: Enables embedding full Windmill flows and apps as interactive chat applications.

For details, see [Chat SDK and Embedding](#6.5).

---

# Page: TypeScript Client

# TypeScript Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python-client/wmill/wmill/client.py](python-client/wmill/wmill/client.py)
- [system_prompts/auto-generated/script.md](system_prompts/auto-generated/script.md)
- [system_prompts/auto-generated/sdks/python.md](system_prompts/auto-generated/sdks/python.md)
- [system_prompts/auto-generated/sdks/typescript.md](system_prompts/auto-generated/sdks/typescript.md)
- [system_prompts/auto-generated/skills/write-script-bun/SKILL.md](system_prompts/auto-generated/skills/write-script-bun/SKILL.md)
- [system_prompts/auto-generated/skills/write-script-bunnative/SKILL.md](system_prompts/auto-generated/skills/write-script-bunnative/SKILL.md)
- [system_prompts/auto-generated/skills/write-script-deno/SKILL.md](system_prompts/auto-generated/skills/write-script-deno/SKILL.md)
- [system_prompts/auto-generated/skills/write-script-python3/SKILL.md](system_prompts/auto-generated/skills/write-script-python3/SKILL.md)
- [typescript-client/build.jsr.sh](typescript-client/build.jsr.sh)
- [typescript-client/build.sh](typescript-client/build.sh)
- [typescript-client/client.ts](typescript-client/client.ts)
- [typescript-client/jsr.json](typescript-client/jsr.json)
- [typescript-client/publish.jsr.sh](typescript-client/publish.jsr.sh)

</details>



## Purpose and Scope

The TypeScript Client (`windmill-client` on npm, `@windmill/windmill` on JSR) is an auto-generated JavaScript/TypeScript SDK for programmatic interaction with Windmill's REST API. Generated from the OpenAPI specification using `@hey-api/openapi-ts`, it provides type-safe access to all platform functionality including script execution, flow orchestration, resource management, and workspace operations.

The client supports both browser and Node.js environments and is used by:
- The SvelteKit web frontend for API communication
- The Windmill CLI (`wmill`) for workspace synchronization
- External Node.js applications and scripts

This page covers the client's generation process, distribution strategy, package structure, runtime helper methods, and integration patterns. For information about the Python SDK, see page 5.2. For details about the underlying REST API specification, see page 3.3.

**Sources:** [typescript-client/package.json:1-22](), [typescript-client/jsr.json:1-9]()

## Distribution Strategy

The TypeScript client employs a dual-distribution strategy to support both traditional NPM-based workflows and modern JavaScript registries.

### Distribution Architecture

```mermaid
graph TB
    subgraph "Package Sources"
        TS_Source["typescript-client/src/index.ts"]
        Package_JSON["typescript-client/package.json"]
        JSR_JSON["typescript-client/jsr.json"]
    end
    
    subgraph "Build Process"
        TypeScript["TypeScript Compiler"]
        ESBuild["ESBuild Bundler"]
        DTS_Bundle["dts-bundle-generator"]
    end
    
    subgraph "Distribution Targets"
        NPM_Registry["NPM Registry<br/>windmill-client"]
        JSR_Registry["JSR Registry<br/>@windmill/windmill"]
    end
    
    subgraph "Output Artifacts"
        NPM_Dist["dist/index.js<br/>dist/index.d.ts"]
        JSR_Export["src/index.ts<br/>Direct TypeScript"]
    end
    
    TS_Source --> TypeScript
    Package_JSON --> TypeScript
    JSR_JSON --> JSR_Registry
    
    TypeScript --> ESBuild
    ESBuild --> DTS_Bundle
    DTS_Bundle --> NPM_Dist
    
    NPM_Dist --> NPM_Registry
    TS_Source --> JSR_Export
    JSR_Export --> JSR_Registry
    
    NPM_Registry --> "Node.js Projects"
    JSR_Registry --> "Deno Projects<br/>Modern ES Modules"
```

**Sources:** [typescript-client/package.json:1-22](), [typescript-client/jsr.json:1-9]()

### NPM Distribution

The NPM package `windmill-client` targets traditional Node.js and browser environments with compiled JavaScript output:

| Property | Value | Purpose |
|----------|-------|---------|
| **Package Name** | `windmill-client` | NPM registry identifier |
| **Version** | Synchronized with platform | Semantic versioning synchronized with platform |
| **Main Entry** | `dist/index.js` | Compiled JavaScript entry point |
| **Type Definitions** | `dist/index.d.ts` | TypeScript type declarations |
| **Build Command** | `tsc` / `build.sh` | TypeScript compilation and bundling |

**Sources:** [typescript-client/package.json:2-15](), [typescript-client/build.sh:1-50]()

### JSR Distribution

The JavaScript Registry (JSR) package `@windmill/windmill` provides direct TypeScript source distribution for modern JavaScript runtimes like Deno:

| Property | Value | Purpose |
|----------|-------|---------|
| **Package Name** | `@windmill/windmill` | JSR scoped package identifier |
| **Export Path** | `./src/index.ts` | Direct TypeScript source |
| **Exclusions** | `s3Types.ts`, `client.ts` | Internal implementation files excluded from JSR publishing |

**Sources:** [typescript-client/jsr.json:1-9](), [typescript-client/build.jsr.sh:1-27]()

## Package Structure and Build System

The build system combines OpenAPI generation scripts with custom client extensions (`client.ts`, `wacError.ts`, `s3Types.ts`, `sqlUtils.ts`) to form the complete SDK package [typescript-client/build.sh:1-46]().

### Natural Language to Code Entity Mapping: Client Initialization & Execution
```mermaid
graph TB
    subgraph "Natural Language Concepts"
        ConceptInit["Initialize Client Connection"]
        ConceptRun["Execute Script synchronously by path"]
        ConceptRes["Fetch Resource securely"]
    end
    
    subgraph "Code Entities"
        FnSetClient["setClient(token, baseUrl)<br/>typescript-client/client.ts"]
        FnRunScript["runScriptByPath(path, args)<br/>typescript-client/client.ts"]
        FnGetRes["getResource(path)<br/>typescript-client/client.ts"]
        SvcScript["ScriptService<br/>typescript-client/src/services.gen.ts"]
        SvcResource["ResourceService<br/>typescript-client/src/services.gen.ts"]
    end
    
    ConceptInit --> FnSetClient
    ConceptRun --> FnRunScript
    ConceptRes --> FnGetRes
    FnRunScript --> SvcScript
    FnGetRes --> SvcResource
```
**Sources:** [typescript-client/client.ts:63-79](), [typescript-client/client.ts:112-146](), [typescript-client/client.ts:213-220]()

### Natural Language to Code Entity Mapping: Environment & Data Utilities
```mermaid
graph TB
    subgraph "Natural Language Concepts"
        ConceptEnv["Resolve Environment Variables"]
        ConceptS3["Parse S3 Object URI"]
        ConceptSql["Materialize Datatable or Ducklake"]
    end
    
    subgraph "Code Entities"
        FnGetEnv["getEnv(key)<br/>typescript-client/client.ts"]
        FnParseS3["parseS3Object(uri)<br/>typescript-client/s3Types.ts"]
        FnDatatable["datatable(sql)<br/>typescript-client/sqlUtils.ts"]
        FnDucklake["ducklake(opts)<br/>typescript-client/sqlUtils.ts"]
    end
    
    ConceptEnv --> FnGetEnv
    ConceptS3 --> FnParseS3
    ConceptSql --> FnDatatable
    ConceptSql --> FnDucklake
```
**Sources:** [typescript-client/client.ts:85-96](), [typescript-client/s3Types.ts:1-25](), [typescript-client/sqlUtils.ts:1-40]()

## OpenAPI Client Generation

The TypeScript client is automatically generated from the OpenAPI specification exposed by `windmill-api` via `@hey-api/openapi-ts` [typescript-client/build.sh:7](). This ensures type safety and API compatibility across all services.

### Generated Service Structure

The client exposes service classes organized by domain:

| Service Category | Functionality |
|-----------------|---------------|
| **ScriptService** | Script CRUD operations, listing, execution |
| **FlowService** | Flow management, orchestration, versioning |
| **JobService** | Job submission, status polling, cancellation, root job lookup |
| **VariableService** | Variable get/set operations |
| **ResourceService** | Resource value retrieval and interpolation |
| **WorkspaceService** | Workspace settings and configuration |
| **ScheduleService** | Cron schedule management |
| **AuditService** | Enterprise audit logging |

**Sources:** [typescript-client/build.sh:129-144](), [typescript-client/client.ts:3-13]()

## API Methods and Client Runtime Helpers

In addition to the raw generated service classes, `windmill-client` provides high-level helper functions in `client.ts` that manage authentication context, execution waiting, and resource resolution.

### Core Helper Functions

- `setClient(token?: string, baseUrl?: string)`: Configures `OpenAPI.TOKEN`, `OpenAPI.BASE`, and `OpenAPI.WITH_CREDENTIALS` based on environment variables (`WM_TOKEN`, `BASE_INTERNAL_URL`, `BASE_URL`, `WM_RAW_APP`) [typescript-client/client.ts:63-79]().
- `getResource(path?: string, undefinedIfEmpty?: boolean)`: Retrieves interpolated resource values from `ResourceService` with support for mocked API testing files (`WM_MOCKED_API_FILE`) [typescript-client/client.ts:112-146]().
- `runScriptByPath(path: string, args: Record<string, any> | null, verbose: boolean, tag: string | null)`: Executes a script synchronously by path and awaits its result [typescript-client/client.ts:213-220]().
- `waitJob(jobId: string, verbose: boolean)`: Polls job status until completion and returns the final execution result.

**Sources:** [typescript-client/client.ts:63-160](), [typescript-client/client.ts:213-220]()

## Browser and Node Compatibility

The client safely inspects runtime environments to determine how to read configuration variables and handle network requests:

- **Environment Detection (`getEnv`)**: Handles `process.env`, global `process.env`, and `window.process.env` safely across Node.js, Web Workers, and browser DOM environments without throwing reference errors [typescript-client/client.ts:85-96]().
- **Credentials Handling**: Automatically adjusts `OpenAPI.WITH_CREDENTIALS` depending on whether `WM_RAW_APP` is present, enabling cross-origin calls from sandboxed raw apps while maintaining secure cookie/token auth for standard backend integrations [typescript-client/client.ts:73-76]().

**Sources:** [typescript-client/client.ts:54-96](), [typescript-client/build.sh:26-38]()

---

# Page: Python Clients

# Python Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [backend/Cargo.lock](backend/Cargo.lock)
- [backend/Cargo.toml](backend/Cargo.toml)
- [backend/windmill-api/openapi.yaml](backend/windmill-api/openapi.yaml)
- [benchmarks/lib.ts](benchmarks/lib.ts)
- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [lsp/Pipfile](lsp/Pipfile)
- [openflow.openapi.yaml](openflow.openapi.yaml)
- [python-client/wmill/pyproject.toml](python-client/wmill/pyproject.toml)
- [python-client/wmill/wmill/client.py](python-client/wmill/wmill/client.py)
- [system_prompts/auto-generated/script.md](system_prompts/auto-generated/script.md)
- [system_prompts/auto-generated/sdks/python.md](system_prompts/auto-generated/sdks/python.md)
- [system_prompts/auto-generated/sdks/typescript.md](system_prompts/auto-generated/sdks/typescript.md)
- [system_prompts/auto-generated/skills/write-script-bun/SKILL.md](system_prompts/auto-generated/skills/write-script-bun/SKILL.md)
- [system_prompts/auto-generated/skills/write-script-bunnative/SKILL.md](system_prompts/auto-generated/skills/write-script-bunnative/SKILL.md)
- [system_prompts/auto-generated/skills/write-script-deno/SKILL.md](system_prompts/auto-generated/skills/write-script-deno/SKILL.md)
- [system_prompts/auto-generated/skills/write-script-python3/SKILL.md](system_prompts/auto-generated/skills/write-script-python3/SKILL.md)
- [typescript-client/build.jsr.sh](typescript-client/build.jsr.sh)
- [typescript-client/build.sh](typescript-client/build.sh)
- [typescript-client/client.ts](typescript-client/client.ts)
- [typescript-client/package.json](typescript-client/package.json)
- [typescript-client/publish.jsr.sh](typescript-client/publish.jsr.sh)
- [version.txt](version.txt)

</details>



The Windmill Python SDK provides programmatic access to the Windmill platform through the `wmill` package (`[python-client/wmill/pyproject.toml:2-15]()`). The client enables script execution, resource and variable management, job control, and S3 file operations via the Windmill API `[python-client/wmill/wmill/client.py:34-52]()`. It can be used both within Windmill scripts (with automatic environment configuration via environment variables like `WM_TOKEN`, `WM_WORKSPACE`, and `BASE_INTERNAL_URL`) and in external applications requiring Windmill integration `[python-client/wmill/wmill/client.py:77-82]()`.

| Package | Purpose | Key Classes/Functions |
|---------|---------|----------------------|
| `wmill` | Core Windmill SDK client and runtime helpers | `Windmill` class, `run_script_by_path_sync()`, `get_variable()`, `get_state()`, `S3Object`, `S3BufferedReader` |

Sources: [python-client/wmill/pyproject.toml:1-15](), [python-client/wmill/wmill/client.py:34-82]()

## Package Architecture and System Mapping

The following diagram bridges natural language functional concepts to code entities (`Windmill` class, `httpx.Client`, global singleton functions, and HTTP routes) within the Python SDK implementation.

**Natural Language to Code Entity Space: Client Architecture**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PythonScript["Windmill Script Execution"]
        VariableStore["Secret & Variable Retrieval"]
        ObjectStorage["S3 File Streaming"]
    end

    subgraph "CodeEntitySpace"
        InitClient["Windmill.__init__()"]
        GlobalGetVar["wmill.get_variable()"]
        ClientGetVar["Windmill.get_variable()"]
        LoadS3Reader["Windmill.load_s3_file_reader()"]
        S3BufferedReader["S3BufferedReader"]
        HttpxEngine["httpx.Client"]
    end

    subgraph "APIRouteSpace"
        VarRoute["/w/{workspace}/variables/get_value/{path}"]
        S3DownloadRoute["/w/{workspace}/job_helpers/download_s3_file"]
        JobRunRoute["/w/{workspace}/jobs/run/p/{path}"]
    end

    PythonScript --> InitClient
    VariableStore --> GlobalGetVar
    GlobalGetVar --> ClientGetVar
    ClientGetVar --> HttpxEngine
    HttpxEngine --> VarRoute
    
    ObjectStorage --> LoadS3Reader
    LoadS3Reader --> S3BufferedReader
    S3BufferedReader --> HttpxEngine
    HttpxEngine --> S3DownloadRoute
```

Sources: [python-client/wmill/wmill/client.py:35-106](), [python-client/wmill/wmill/client.py:296-332]()

**Core Client Class Structure**

```mermaid
classDiagram
    class Windmill {
        +str base_url
        +str token
        +str workspace
        +httpx.Client client
        +bool verify
        +run_script_async()
        +run_script()
        +run_flow_async()
        +wait_job()
        +get_variable()
        +set_variable()
        +get_resource()
        +set_resource()
        +load_s3_file()
        +write_s3_file()
    }
    
    class S3BufferedReader {
        +str workspace
        +httpx.Client windmill_client
        +str file_key
        +Optional[str] s3_resource_path
        +Optional[str] storage
        +read()
        +__enter__()
        +__exit__()
    }
    
    class S3Object {
        +str s3
        +Optional[str] storage
        +Optional[str] filename
        +Optional[str] presigned
    }
    
    Windmill --> S3BufferedReader : creates
    Windmill ..> S3Object : uses
    S3BufferedReader ..> S3Object : reads
```

Sources: [python-client/wmill/wmill/client.py:34-52]()

## Installation and Client Initialization

### Installation

```bash
pip install wmill
```

The package targets Python 3.7+ and depends on `httpx` for asynchronous and synchronous HTTP communication `[python-client/wmill/pyproject.toml:17-20]()`.

Sources: [python-client/wmill/pyproject.toml:17-20]()

### Client Initialization

The `Windmill` class supports explicit configuration or automatic resolution from standard environment variables (`BASE_INTERNAL_URL`, `WM_BASE_URL`, `WM_TOKEN`, `WM_WORKSPACE`) `[python-client/wmill/wmill/client.py:35-57]()`:

```python
from wmill import Windmill

# Explicit initialization
client = Windmill(
    base_url="https://app.windmill.dev",  
    token="your_api_token",
    workspace="your_workspace",
    verify=True
)

# Environment variable initialization (standard within Windmill worker runtimes)
client = Windmill()
```

Global helper functions use a module-level singleton `_client` initialized automatically via decorators `[python-client/wmill/wmill/client.py:77-82]()`:

```python
import wmill
result = wmill.run_script_by_path_sync("u/user/script_path", args={"param": "value"})
```

Sources: [python-client/wmill/wmill/client.py:35-82]()

## Runtime Helpers

Windmill scripts rely heavily on built-in runtime helpers to fetch variables, access state, and manage data parameters dynamically.

### Variable Management (`get_variable`, `set_variable`)

```python
# Retrieve a variable or secret value
value = wmill.get_variable("u/user/my_variable")

# Create or update a variable
wmill.set_variable(
    path="u/user/my_variable",
    value="updated_value",
    is_secret=True
)
```

### State Management (`get_state`, `set_state`)

```python
# Get script-scoped runtime state
state = wmill.get_state()

# Set script-scoped runtime state
wmill.set_state({"last_processed_id": 42})
```

Sources: [python-client/wmill/wmill/client.py:296-387](), [python-client/wmill/wmill/client.py:612-668]()

## Script and Flow Execution

Scripts and flows can be triggered synchronously (blocking until completion) or asynchronously (returning a job ID immediately) `[python-client/wmill/wmill/client.py:157-277]()`.

```python
# Run a script synchronously
result = client.run_script(
    path="u/user/script_path",
    args={"param1": "value1"},
    timeout=60
)

# Run a flow asynchronously
job_id = client.run_flow_async(
    path="u/user/flow_path",
    args={"input_data": 123}
)

# Wait for job completion
final_result = client.wait_job(job_id, timeout=120, verbose=True)
```

Sources: [python-client/wmill/wmill/client.py:157-277]()

## S3 Integration and Pandas Support

The client integrates tightly with S3 and analytics libraries like Pandas and Polars by providing pre-configured storage options and helper wrappers `[python-client/wmill/wmill/client.py:659-748]()`.

### Dataframe Integration with Pandas

```python
import pandas as pd
from wmill import S3Object
import wmill

# Load connection settings for cloud analytics frameworks
polars_settings = wmill.get_polars_connection_settings("u/user/s3_resource")
duckdb_settings = wmill.get_duckdb_connection_settings("u/user/s3_resource")

# Reading a CSV file from S3 into a Pandas DataFrame using S3BufferedReader
s3_obj = S3Object(s3="datasets/sales.csv")
with wmill.load_s3_file_reader(s3_obj) as reader:
    df = pd.read_csv(reader)
    print(df.describe())

# Writing a Pandas DataFrame back to S3
csv_bytes = df.to_csv(index=False).encode("utf-8")
wmill.write_s3_file(
    s3object=S3Object(s3="datasets/processed_sales.csv"),
    file_content=csv_bytes,
    content_type="text/csv"
)
```

**S3 Streaming Implementation**

```mermaid
sequenceDiagram
    participant App as "Python Application"
    participant WindmillClient as "Windmill"
    participant S3BufferedReader as "S3BufferedReader" 
    participant HttpxClient as "httpx.Client"
    participant API as "/w/{workspace}/job_helpers/download_s3_file"
    
    Note over App,API: Reading S3 Files
    App->>WindmillClient: load_s3_file_reader(s3_obj)
    WindmillClient->>S3BufferedReader: __init__(workspace, client, file_key)
    S3BufferedReader->>HttpxClient: stream("GET", download_s3_file)
    HttpxClient->>API: GET with file_key param
    API-->>HttpxClient: Streaming response
    HttpxClient-->>S3BufferedReader: Response iterator
    S3BufferedReader-->>App: BufferedReader interface
    App->>S3BufferedReader: read() chunks
    
    Note over App,API: Writing S3 Files  
    App->>WindmillClient: write_s3_file(s3_obj, content)
    WindmillClient->>HttpxClient: POST upload_s3_file
    HttpxClient->>API: "/w/{workspace}/job_helpers/upload_s3_file"
    API-->>HttpxClient: S3Object response
    HttpxClient-->>WindmillClient: Upload confirmation
    WindmillClient-->>App: S3Object(s3=file_key)
```

Sources: [python-client/wmill/wmill/client.py:659-748](), [python-client/wmill/wmill/s3_reader.py:7-69]()

## Usage Patterns within Windmill Scripts

When authoring Python scripts executed directly by Windmill workers, the typical script pattern relies on the `main()` entrypoint function receiving argument mappings matching the script schema `[python-client/wmill/wmill/client.py:954-1013]()`:

```python
import wmill
from wmill import S3Object
import pandas as pd

def main(limit: int = 10, target_bucket_file: str = "reports/summary.csv"):
    # 1. Fetch secure configuration variables
    api_key = wmill.get_variable("u/finance/api_token")
    
    # 2. Retrieve state from previous runs
    state = wmill.get_state()
    offset = state.get("offset", 0)
    
    # 3. Process data or call external services
    df = pd.DataFrame({"id": range(offset, offset + limit), "status": "processed"})
    
    # 4. Save results to S3 storage
    csv_data = df.to_csv(index=False).encode("utf-8")
    wmill.write_s3_file(S3Object(s3=target_bucket_file), csv_data)
    
    # 5. Persist updated state
    wmill.set_state({"offset": offset + limit})
    
    return {"processed_rows": len(df), "next_offset": offset + limit}
```

Sources: [python-client/wmill/wmill/client.py:954-1046]()

---

# Page: PowerShell, Go and Rust Clients

# PowerShell, Go and Rust Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ai-evals-scheduled.yml](.github/workflows/ai-evals-scheduled.yml)
- [ai_evals/adapters/cli/codex.test.ts](ai_evals/adapters/cli/codex.test.ts)
- [ai_evals/adapters/cli/codex.ts](ai_evals/adapters/cli/codex.ts)
- [ai_evals/adapters/cli/mutation.ts](ai_evals/adapters/cli/mutation.ts)
- [ai_evals/adapters/cli/runtime.test.ts](ai_evals/adapters/cli/runtime.test.ts)
- [ai_evals/adapters/cli/runtime.ts](ai_evals/adapters/cli/runtime.ts)
- [ai_evals/core/cases.test.ts](ai_evals/core/cases.test.ts)
- [ai_evals/core/models.test.ts](ai_evals/core/models.test.ts)
- [ai_evals/core/models.ts](ai_evals/core/models.ts)
- [ai_evals/modes/cli.ts](ai_evals/modes/cli.ts)
- [cli/src/commands/resource/resource.ts](cli/src/commands/resource/resource.ts)
- [frontend/src/lib/components/copilot/reasoningParity.json](frontend/src/lib/components/copilot/reasoningParity.json)
- [powershell-client/WindmillClient/WindmillClient.psd1](powershell-client/WindmillClient/WindmillClient.psd1)
- [rust-client/src/client.rs](rust-client/src/client.rs)

</details>



## Purpose and Scope

This page documents the official non-TypeScript client libraries and SDKs provided by the Windmill platform: the `WindmillClient` PowerShell module, the Go client SDK, and the Rust client SDK (`rust-client`). These libraries enable cross-platform script execution, resource management, and programmatic integration with the Windmill backend API.

---

## 1. PowerShell Client Module

The PowerShell Client provides a PowerShell module (`WindmillClient`) that enables Windows and cross-platform PowerShell environments to interact with the Windmill platform. This module offers comprehensive functionality for managing Windmill resources, executing scripts and flows, and integrating Windmill capabilities into PowerShell-based automation workflows.

### Module Architecture

```mermaid
graph TB
    subgraph "PowerShell Environment"
        PSHost["PowerShellHost"]
        WindmillModule["WindmillClientModule<br/>WindmillClient.psm1"]
        Functions["ExportedCmdlets<br/>25+ Cmdlets"]
    end
    
    subgraph "Windmill Platform"
        API["windmill_server<br/>REST API"]
        Auth["AuthenticationSystem"]
        Workspace["WorkspaceManagement"]
        JobQueue["JobExecutionEngine"]
    end
    
    subgraph "Function Categories"
        Connection["ConnectionManagement<br/>Connect-Windmill<br/>Disconnect-Windmill"]
        TokenMgmt["TokenManagement<br/>New-WindmillToken<br/>Get-WindmillIdToken"]
        Variables["VariableOperations<br/>Get/New/Set/Remove-WindmillVariable"]
        Resources["ResourceManagement<br/>Get/New/Set/Remove-WindmillResource"]
        Execution["ScriptExecution<br/>Invoke-WindmillScript<br/>Start-WindmillScript<br/>Start-WindmillFlow"]
        JobControl["JobManagement<br/>Stop/Wait/Get-WindmillJob<br/>Get-WindmillResult"]
    end
    
    PSHost --> WindmillModule
    WindmillModule --> Functions
    
    Functions --> Connection
    Functions --> TokenMgmt  
    Functions --> Variables
    Functions --> Resources
    Functions --> Execution
    Functions --> JobControl
    
    Connection -->|"HTTP/REST"| Auth
    TokenMgmt -->|"HTTP/REST"| Auth
    Variables -->|"HTTP/REST"| API
    Resources -->|"HTTP/REST"| API
    Execution -->|"HTTP/REST"| JobQueue
    JobControl -->|"HTTP/REST"| JobQueue
    
    API --> Workspace
```
Sources: [powershell-client/WindmillClient/WindmillClient.psd1:1-157]()

### Module Configuration & Exported Cmdlets

The `WindmillClient` module manifest defines metadata, compatibility, and explicit function exports [powershell-client/WindmillClient/WindmillClient.psd1:1-97]().

```mermaid
graph LR
    subgraph "Code Entity Space"
        Manifest["WindmillClient.psd1"]
        Module["WindmillClient.psm1"]
        ConnectFn["Connect-Windmill"]
        GetVarFn["Get-WindmillVariable"]
        InvokeScrFn["Invoke-WindmillScript"]
        GetResFn["Get-WindmillResource"]
    end

    subgraph "Natural Language Space"
        M[Module Manifest]
        C[Connection Mgmt]
        V[Variable CRUD]
        S[Script Execution]
        R[Resource Mgmt]
    end

    M --> Manifest
    C --> ConnectFn
    V --> GetVarFn
    S --> InvokeScrFn
    R --> GetResFn
```
Sources: [powershell-client/WindmillClient/WindmillClient.psd1:12-97]()

---

## 2. Rust Client SDK (`rust-client`)

The Rust SDK provides a native client interface for interacting with Windmill workspaces, variables, resources, and job queues. It is structured around the `Windmill` struct, which wraps the underlying generated OpenAPI configuration and client [rust-client/src/client.rs:23-29]().

### Core Structs and Initialization

The `Windmill` struct is initialized either via `Windmill::default()` or `Windmill::new()`, pulling configuration from environment variables (`WM_TOKEN`, `WM_WORKSPACE`, and `BASE_INTERNAL_URL`) [rust-client/src/client.rs:31-97]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        DefaultFn["Windmill::default()"]
        NewFn["Windmill::new()"]
        StructDef["Windmill Struct"]
        VarApi["variable_api::get_variable_value"]
    end

    subgraph "Environment Variables"
        EnvToken["WM_TOKEN"]
        EnvWorkspace["WM_WORKSPACE"]
        EnvUrl["BASE_INTERNAL_URL"]
    end

    EnvToken --> NewFn
    EnvWorkspace --> NewFn
    EnvUrl --> NewFn
    DefaultFn --> NewFn
    NewFn --> StructDef
    StructDef --> VarApi
```
Sources: [rust-client/src/client.rs:31-97](), [rust-client/src/client.rs:180-181]()

### Variable Retrieval Methods

The SDK implements two primary methods for variable resolution:
- `get_variable`: Automatically parses variable values as JSON, falling back to YAML, and finally returning a raw string `Value` [rust-client/src/client.rs:130-139]().
- `get_variable_raw`: Bypasses parsing overhead to return the unparsed `String` directly for performance-critical contexts [rust-client/src/client.rs:172-188]().

Sources: [rust-client/src/client.rs:130-188]()

---

## 3. Go Client SDK (`go-client`)

The Go SDK mirrors the REST API surface generated from Windmill's OpenAPI specification. It provides idiomatic Go structs and service functions for workspace management, job dispatching, and resource retrieval.

- **Authentication**: Injects Bearer tokens into request headers for API routing.
- **Error Handling**: Standardizes HTTP status mapping into Go error types.
- **Concurrency**: Leverages goroutines and channels for asynchronous job polling and execution streaming.

Sources: [rust-client/src/client.rs:23-97]()

---

# Page: wmill CLI

# wmill CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/build-npm.ts](cli/build-npm.ts)
- [cli/bun.lock](cli/bun.lock)
- [cli/package.json](cli/package.json)
- [cli/src/commands/pipeline/boundedCascade.ts](cli/src/commands/pipeline/boundedCascade.ts)
- [cli/src/commands/pipeline/docs.ts](cli/src/commands/pipeline/docs.ts)
- [cli/src/commands/pipeline/duckdbMacros.ts](cli/src/commands/pipeline/duckdbMacros.ts)
- [cli/src/commands/pipeline/localGraph.ts](cli/src/commands/pipeline/localGraph.ts)
- [cli/src/commands/pipeline/pipeline.ts](cli/src/commands/pipeline/pipeline.ts)
- [cli/src/commands/pipeline/pipelineUpload.ts](cli/src/commands/pipeline/pipelineUpload.ts)
- [cli/src/core/constants.ts](cli/src/core/constants.ts)
- [cli/src/main.ts](cli/src/main.ts)
- [cli/src/utils/esbuild_loader.ts](cli/src/utils/esbuild_loader.ts)
- [cli/test/duckdb_macros_unit.test.ts](cli/test/duckdb_macros_unit.test.ts)
- [cli/test/pipeline_bounded_cascade_unit.test.ts](cli/test/pipeline_bounded_cascade_unit.test.ts)
- [cli/test/pipeline_local_graph_unit.test.ts](cli/test/pipeline_local_graph_unit.test.ts)
- [cli/test/pipeline_partition_unit.test.ts](cli/test/pipeline_partition_unit.test.ts)
- [cli/test/pipeline_upload_unit.test.ts](cli/test/pipeline_upload_unit.test.ts)
- [frontend/src/lib/components/assets/AssetGraph/boundedCascade.test.ts](frontend/src/lib/components/assets/AssetGraph/boundedCascade.test.ts)
- [frontend/src/lib/components/assets/AssetGraph/boundedCascade.ts](frontend/src/lib/components/assets/AssetGraph/boundedCascade.ts)

</details>



## Purpose and Scope

The `wmill` CLI is the official command-line interface for managing, developing, testing, and syncing Windmill workspaces, scripts, flows, applications, and pipelines. Implemented primarily in TypeScript and executed via Deno or Bun, the CLI serves as a developer-first control plane that mirrors backend API capabilities locally. 

This page provides a high-level overview of the CLI entrypoint, command router, global configuration flags, and major command surfaces. For deep dives into metadata synchronization and git integration, refer to the child pages:
- For sync mechanics, local layouts, and diffing, see [Sync, Push/Pull and Metadata Generation](#6.4.1).
- For automated repository syncing and deployment tracking, see [Git Sync Integration](#6.4.2).

Sources:
- `cli/src/main.ts` [cli/src/main.ts:1-61]()
- `cli/package.json` [cli/package.json:1-18]()

---

## CLI Entrypoint and Command Router

The CLI execution begins at `cli/src/main.ts`, which instantiates the root command router using the `@cliffy/command` library [cli/src/main.ts:1-132](). The entrypoint defines the global option set, handles version checks (`checkVersionSafe`), and mounts specialized subcommand modules for scripts, flows, apps, resources, workspaces, and pipelines.

```mermaid
graph TD
    subgraph "Natural Language Space: CLI Invocation"
        CLI_RUN["User runs wmill command"]
        CLI_HELP["Global Help / Version Check"]
    end

    subgraph "Code Entity Space: Router and Commands"
        MAIN["cli/src/main.ts: Command"]
        CLI_CLIFFY["@cliffy/command: Command"]
        
        SUB_SCRIPT["script.ts"]
        SUB_FLOW["flow.ts"]
        SUB_PIPELINE["pipeline.ts"]
        SUB_SYNC["sync.ts"]
        SUB_DEV["dev.ts"]
    end

    CLI_RUN --> MAIN
    MAIN --> CLI_CLIFFY
    CLI_CLIFFY --> SUB_SCRIPT
    CLI_CLIFFY --> SUB_FLOW
    CLI_CLIFFY --> SUB_PIPELINE
    CLI_CLIFFY --> SUB_SYNC
    CLI_CLIFFY --> SUB_DEV
```

Sources:
- `cli/src/main.ts` [cli/src/main.ts:1-132]()

---

## Global Options and Configuration

The `wmill` root command defines a set of global options and environment variables that apply across all subcommands, enabling seamless switching between development instances, production workspaces, and authenticated contexts [cli/src/main.ts:139-163]().

| Option / Environment Variable | Description | Code Reference |
| :--- | :--- | :--- |
| `--workspace <workspace:string>` | Overrides the default target workspace ID or name. | [cli/src/main.ts:139-142]() |
| `--token <token:string>` | Overrides any stored API token with an explicit bearer token. | [cli/src/main.ts:149-151]() |
| `--base-url <baseUrl:string>` | Specifies the target Windmill API endpoint. | [cli/src/main.ts:152-155]() |
| `--config-dir <configDir:string>` | Custom configuration storage directory (`WMILL_CONFIG_DIR`). | [cli/src/main.ts:156-159]() |
| `--debug --verbose` | Enables verbose logging and diagnostic stack traces. | [cli/src/main.ts:143-143]() |
| `--show-diffs` | Displays structural diffs during synchronization operations. | [cli/src/main.ts:144-147]() |
| `HEADERS <headers:string>` | Injects custom HTTP headers into all API requests. | [cli/src/main.ts:160-163]() |

Sources:
- `cli/src/main.ts` [cli/src/main.ts:139-163]()

---

## Command Surface Overview

The CLI exposes a comprehensive command surface spanning resource administration, local script testing, deployment sync, and pipeline orchestration. 

### Core Command Categories
- **`script` & `flow`**: Create, test, update, and manage individual scripts and multi-step workflows.
- **`app`**: Build, bundle, and deploy reactive visual applications.
- **`resource` & `variable`**: Manage workspace secrets, shared variables, and typed resource configurations.
- **`workspace` & `instance`**: Administer multi-tenant boundaries, worker groups, and server-level configurations.
- **`dev`**: Launch local development servers with live-reloading and integrated language server protocol (LSP) workers.

### Pipeline and Local Graph Analysis
The `pipeline` command group (`cli/src/commands/pipeline/pipeline.ts`) includes support for local graph building (`cli/src/commands/pipeline/localGraph.ts`) and bounded cascade execution (`cli/src/commands/pipeline/boundedCascade.ts`). Instead of relying solely on the deployed backend asset graph (`GET /assets/graph`), the CLI uses embedded WebAssembly parsers (`windmill-parser-wasm-*`) to inspect local files, extract inline script metadata, infer database asset dependencies, and simulate pipeline cascades offline.

```mermaid
graph TD
    subgraph "Natural Language Space: Local Pipeline Operations"
        PL_LOCAL["wmill pipeline show --local"]
        PL_RUN["wmill pipeline run --to"]
    end

    subgraph "Code Entity Space: Pipeline Execution Engines"
        PIPE_TS["cli/src/commands/pipeline/pipeline.ts"]
        LOCAL_GRAPH["cli/src/commands/pipeline/localGraph.ts"]
        BOUNDED_CASCADE["cli/src/commands/pipeline/boundedCascade.ts"]
        WASM_PARSER["loadParser() / Wasm Asset Parsers"]
    end

    PL_LOCAL --> PIPE_TS
    PL_RUN --> PIPE_TS
    PIPE_TS --> LOCAL_GRAPH
    LOCAL_GRAPH --> WASM_PARSER
    PIPE_TS --> BOUNDED_CASCADE
```

Sources:
- `cli/src/main.ts` [cli/src/main.ts:8-58]()
- `cli/src/commands/pipeline/pipeline.ts` [cli/src/commands/pipeline/pipeline.ts:1-51]()
- `cli/src/commands/pipeline/localGraph.ts` [cli/src/commands/pipeline/localGraph.ts:1-35]()
- `cli/src/commands/pipeline/boundedCascade.ts` [cli/src/commands/pipeline/boundedCascade.ts:1-60]()

---

## Sync, Push/Pull and Metadata Generation

The `wmill sync` command engine handles bidirectional synchronization between local filesystem directories and remote Windmill workspaces. It performs intelligent diffing, detects file changes, extracts inline script definitions, and manages lockfiles and metadata structures.

For complete details on the sync engine, directory layouts, and configuration conversion, see [Sync, Push/Pull and Metadata Generation](#6.4.1).

Sources:
- `cli/src/main.ts` [cli/src/main.ts:22-39]()

---

## Git Sync Integration

Windmill supports native workspace git synchronization via the backend `windmill-git-sync` service, tracking deployed objects and synchronizing repositories automatically. The CLI provides management utilities via `wmill gitsync-settings` to configure repository URLs, branch filters, deployment triggers, and authentication credentials.

For complete details on repository settings, push/pull modals, and deployment tracking, see [Git Sync Integration](#6.4.2).

Sources:
- `cli/src/main.ts` [cli/src/main.ts:23-23]()

---

# Page: Sync, Push/Pull and Metadata Generation

# Sync, Push/Pull and Metadata Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/.sqlx/query-079e1dab42a783a1e5e4cba5faa854b4b727b1fab89e42f2efaf97c63dad6384.json](backend/.sqlx/query-079e1dab42a783a1e5e4cba5faa854b4b727b1fab89e42f2efaf97c63dad6384.json)
- [backend/parsers/windmill-parser-wasm/src/lib.rs](backend/parsers/windmill-parser-wasm/src/lib.rs)
- [cli/build.sh](cli/build.sh)
- [cli/gen_wm_client.sh](cli/gen_wm_client.sh)
- [cli/src/commands/app/app.ts](cli/src/commands/app/app.ts)
- [cli/src/commands/app/app_metadata.ts](cli/src/commands/app/app_metadata.ts)
- [cli/src/commands/app/dev.ts](cli/src/commands/app/dev.ts)
- [cli/src/commands/app/lint.ts](cli/src/commands/app/lint.ts)
- [cli/src/commands/app/raw_apps.ts](cli/src/commands/app/raw_apps.ts)
- [cli/src/commands/audit/audit.ts](cli/src/commands/audit/audit.ts)
- [cli/src/commands/dev/dev.ts](cli/src/commands/dev/dev.ts)
- [cli/src/commands/docs/docs.ts](cli/src/commands/docs/docs.ts)
- [cli/src/commands/flow/flow.ts](cli/src/commands/flow/flow.ts)
- [cli/src/commands/flow/flow_metadata.ts](cli/src/commands/flow/flow_metadata.ts)
- [cli/src/commands/generate-metadata/generate-metadata.ts](cli/src/commands/generate-metadata/generate-metadata.ts)
- [cli/src/commands/job/job.ts](cli/src/commands/job/job.ts)
- [cli/src/commands/schedule/schedule.ts](cli/src/commands/schedule/schedule.ts)
- [cli/src/commands/script/script.ts](cli/src/commands/script/script.ts)
- [cli/src/commands/sync/sync.ts](cli/src/commands/sync/sync.ts)
- [cli/src/commands/trigger/trigger.ts](cli/src/commands/trigger/trigger.ts)
- [cli/src/commands/workspace/fork.ts](cli/src/commands/workspace/fork.ts)
- [cli/src/commands/workspace/workspace.ts](cli/src/commands/workspace/workspace.ts)
- [cli/src/core/conf.ts](cli/src/core/conf.ts)
- [cli/src/core/context.ts](cli/src/core/context.ts)
- [cli/src/core/specific_items.ts](cli/src/core/specific_items.ts)
- [cli/src/types.ts](cli/src/types.ts)
- [cli/src/utils/git.ts](cli/src/utils/git.ts)
- [cli/src/utils/metadata.ts](cli/src/utils/metadata.ts)
- [cli/src/utils/resource_folders.ts](cli/src/utils/resource_folders.ts)
- [cli/src/utils/utils.ts](cli/src/utils/utils.ts)
- [cli/src/utils/yaml.ts](cli/src/utils/yaml.ts)
- [cli/test.nu](cli/test.nu)
- [cli/test/app_dev_path_schema_fetch.test.ts](cli/test/app_dev_path_schema_fetch.test.ts)
- [cli/test/app_dev_wmill_dts_unit.test.ts](cli/test/app_dev_wmill_dts_unit.test.ts)
- [cli/test/case_insensitive_collisions_unit.test.ts](cli/test/case_insensitive_collisions_unit.test.ts)
- [cli/test/dev_server.test.ts](cli/test/dev_server.test.ts)
- [cli/test/git_unit.test.ts](cli/test/git_unit.test.ts)
- [cli/test/gitsync_promotion.test.ts](cli/test/gitsync_promotion.test.ts)
- [cli/test/headers_env_var.test.ts](cli/test/headers_env_var.test.ts)
- [cli/test/inline_scripts_failure_preprocessor_unit.test.ts](cli/test/inline_scripts_failure_preprocessor_unit.test.ts)
- [cli/test/job_commands.test.ts](cli/test/job_commands.test.ts)
- [cli/test/mixed_case_paths.test.ts](cli/test/mixed_case_paths.test.ts)
- [cli/test/new_commands_helpers.ts](cli/test/new_commands_helpers.ts)
- [cli/test/preview.test.ts](cli/test/preview.test.ts)
- [cli/test/preview_path_unit.test.ts](cli/test/preview_path_unit.test.ts)
- [cli/test/push_diff_convergence_unit.test.ts](cli/test/push_diff_convergence_unit.test.ts)
- [cli/test/raw_app_sync.test.ts](cli/test/raw_app_sync.test.ts)
- [cli/test/sync_pull_push.test.ts](cli/test/sync_pull_push.test.ts)
- [cli/test/test_fixtures.ts](cli/test/test_fixtures.ts)
- [cli/test/unified_generate_metadata.test.ts](cli/test/unified_generate_metadata.test.ts)
- [cli/test/workspace_deps_filter.test.ts](cli/test/workspace_deps_filter.test.ts)
- [cli/test/yaml_inline_tag.test.ts](cli/test/yaml_inline_tag.test.ts)
- [cli/windmill-utils-internal/README.md](cli/windmill-utils-internal/README.md)
- [cli/windmill-utils-internal/package-lock.json](cli/windmill-utils-internal/package-lock.json)
- [cli/windmill-utils-internal/package.json](cli/windmill-utils-internal/package.json)
- [cli/windmill-utils-internal/remove-ts-ext.sh](cli/windmill-utils-internal/remove-ts-ext.sh)
- [cli/windmill-utils-internal/src/config/index.ts](cli/windmill-utils-internal/src/config/index.ts)
- [cli/windmill-utils-internal/src/index.ts](cli/windmill-utils-internal/src/index.ts)
- [cli/windmill-utils-internal/src/inline-scripts/extractor.ts](cli/windmill-utils-internal/src/inline-scripts/extractor.ts)
- [cli/windmill-utils-internal/src/inline-scripts/index.ts](cli/windmill-utils-internal/src/inline-scripts/index.ts)
- [cli/windmill-utils-internal/src/inline-scripts/replacer.ts](cli/windmill-utils-internal/src/inline-scripts/replacer.ts)
- [cli/windmill-utils-internal/src/parse/index.ts](cli/windmill-utils-internal/src/parse/index.ts)
- [cli/windmill-utils-internal/src/parse/parse-schema.ts](cli/windmill-utils-internal/src/parse/parse-schema.ts)
- [cli/windmill-utils-internal/src/path-utils/index.ts](cli/windmill-utils-internal/src/path-utils/index.ts)
- [cli/windmill-utils-internal/src/path-utils/path-assigner.ts](cli/windmill-utils-internal/src/path-utils/path-assigner.ts)
- [frontend/src/lib/infer.ts](frontend/src/lib/infer.ts)

</details>



### Purpose and Scope
This document details the architecture and implementation of Windmill's local synchronization subsystem (`wmill sync`, `push`, and `pull`), local filesystem layouts, diffing and conflict resolution strategies, inline script extraction via `windmill-utils-internal`, metadata and lockfile generation, and configuration/git-sync settings mapping.

Sources: `[cli/src/commands/sync/sync.ts:1-50]()`, `[cli/src/utils/metadata.ts:1-65]()`

---

## 1. Local File Layout & Path Conventions

The Windmill CLI organizes workspace state on the local filesystem into a human-readable directory hierarchy. Resources map to specific file extensions and folder naming conventions [v]:

* **Scripts**: Composed of a code file (e.g., `.py`, `.ts`, `.go`, `.sql`) paired with a metadata manifest (`.script.yaml`) [v].
* **Flows**: Placed inside folders ending with `.flow` (or non-dotted directory variants), containing a `flow.yaml` file alongside inline script files referenced via `!inline` [cli/test/sync_pull_push.test.ts:112-145]().
* **Apps & Raw Apps**: Stored in directories with `.app` or `.raw_app` suffixes, enclosing `app.yaml` or raw runnables within an internal `backend/` folder [cli/test/sync_pull_push.test.ts:151-207]().
* **Resources & Variables**: Serialized as `.resource.yaml`, `.variable.yaml`, and `.schedule.yaml` files [cli/src/types.ts:10-28]().

The path resolution and transformation between remote workspace paths and local directory structures are handled by path utility modules [cli/windmill-utils-internal/src/path-utils/path-assigner.ts:1-45]().

Sources: `[cli/test/sync_pull_push.test.ts:112-207]()`, `[cli/windmill-utils-internal/src/path-utils/path-assigner.ts:1-45]()`

---

## 2. The Sync Engine (`wmill sync`, `push`, `pull`)

The sync engine orchestrates bidirectional state reconciliation between the local filesystem and the Windmill API server. 

### Core Orchestration
The main entry point for synchronization is implemented in `[cli/src/commands/sync/sync.ts]()`. The engine traverses local codebases using `FSFSElement` and `readDirRecursiveWithIgnore` to construct an in-memory representation of local resources [cli/src/commands/script/script.ts:50-70](). 

```mermaid
graph TD
    subgraph "Execution Space"
    A["wmill sync"] --> B["resolveWorkspace"]
    B --> C["FSFSElement traverse"]
    C --> D["generateFlowLockInternal"]
    C --> E["generateAppLocksInternal"]
    D --> F["pushObj"]
    E --> F["pushObj"]
    F --> G["wmill API Server"]
    end
```
*Figure 1: Sync engine execution pipeline bridging CLI commands to remote API operations.*

Sources: `[cli/src/commands/sync/sync.ts:1-50]`, `[cli/src/commands/script/script.ts:50-70]()`

---

## 3. Diffing, Conflict Resolution and Safety

Before pushing or pulling changes, the engine compares local states against remote entities or local lockfiles to prevent unintended overwrites.

### Diffing and Superset Verification
* **`showDiff`**: Computes line-by-line diffs using `diff` primitives, outputting insertions (green) and deletions (red) to the console [cli/src/types.ts:108-135]().
* **`showConflict`**: Triggered when concurrent modifications or version mismatches occur, printing conflicting local and remote states [cli/src/types.ts:137-152]().
* **`isSuperset`**: Validates whether local object properties form a valid superset of remote properties during policy checks [cli/src/types.ts:85-106]().

Sources: `[cli/src/types.ts:85-152]()`

---

## 4. Inline Script Extraction (`windmill-utils-internal`)

Flows and apps frequently embed inline scripts (e.g., within module definitions). The CLI relies on packages under `windmill-utils-internal` to extract, isolate, and replace these scripts during packaging and lock generation.

```mermaid
graph TD
    subgraph "Extraction Space"
    H["FlowValue modules"] --> I["extractInlineScriptsForFlows"]
    I --> J["InlineScriptInfo array"]
    J --> K["filterWorkspaceDependenciesForScripts"]
    K --> L["DoubleLinkedDependencyTree"]
    L --> M["generateFlowLockInternal"]
    end
```
*Figure 2: Inline script processing and dependency resolution pipeline.*

### Key Extraction Functions
* **`extractInlineScripts`**: Scans flow or app structures to isolate embedded scripts [cli/src/commands/sync/sync.ts:150-152]().
* **`replaceInlineScripts`**: Replaces inline code blocks with `!inline` pointers pointing to discrete files during pull operations [cli/src/commands/flow/flow.ts:184-188]().
* **`newPathAssigner`**: Determines correct relative disk paths for extracted inline scripts based on language and entry point rules [cli/src/commands/flow/flow_metadata.ts:23-23]().

Sources: `[cli/src/commands/sync/sync.ts:150-152]()`, `[cli/src/commands/flow/flow.ts:184-188]()`, `[cli/src/commands/flow/flow_metadata.ts:23-23]()`

---

## 5. Metadata and Lockfile Generation (`metadata.ts`)

Metadata manifests and lockfiles (`.lock`) ensure reproducibility and track file hashes to skip redundant deployments.

### Hashing and Staleness Validation
* **`generateScriptHash`**: Computes cryptographic hashes over script content and its metadata [cli/src/commands/script/script.ts:36-37]().
* **`checkifMetadataUptodate`**: Compares current file hashes against stored lockfile entries to determine if re-generation or re-deployment is required [cli/src/utils/metadata.ts:103-105]().
* **`loadParser`**: Dynamically loads WASM parsers (`windmill_parser_wasm_bg.wasm`) bound via `createRequire` for syntax validation and schema inference [cli/src/utils/metadata.ts:51-65]().

Sources: `[cli/src/utils/metadata.ts:51-120]`, `[cli/src/commands/script/script.ts:35-41]()`

---

## 6. Configuration and Git-Sync Settings Conversion

Workspace synchronization behaviors, environment overrides, and git-sync settings are configured via `wmill.yaml` and parsed into strongly-typed interfaces.

### Configuration Structures
* **`SyncOptions`**: Defines granular flags controlling synchronization scope (e.g., `skipVariables`, `skipResources`, `dryRun`, `stateful`) [cli/src/core/conf.ts:68-118]().
* **`WorkspacesConfig`**: Maps logical workspace names to `WorkspaceEntryConfig` instances containing target URLs, workspace IDs, and branch mappings [cli/src/core/conf.ts:40-44]().
* **`parseSyncBehavior`**: Parses versioned sync protocol identifiers (e.g., `v1`) from configuration files [cli/src/core/conf.ts:61-66]().

Sources: `[cli/src/core/conf.ts:40-118]()`

---

# Page: Git Sync Integration

# Git Sync Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/.sqlx/query-adbe6ce27d46ba0d2d3ce87d875f60c179e5bccc54a36c8d5dcf04fd84445309.json](backend/.sqlx/query-adbe6ce27d46ba0d2d3ce87d875f60c179e5bccc54a36c8d5dcf04fd84445309.json)
- [backend/tests/protection_rules.rs](backend/tests/protection_rules.rs)
- [backend/tests/workspace_export.rs](backend/tests/workspace_export.rs)
- [backend/windmill-api-workspaces/src/workspaces.rs](backend/windmill-api-workspaces/src/workspaces.rs)
- [backend/windmill-api-workspaces/src/workspaces_extra.rs](backend/windmill-api-workspaces/src/workspaces_extra.rs)
- [backend/windmill-api/src/embeddings.rs](backend/windmill-api/src/embeddings.rs)
- [backend/windmill-api/src/workspaces.rs](backend/windmill-api/src/workspaces.rs)
- [backend/windmill-api/src/workspaces_export.rs](backend/windmill-api/src/workspaces_export.rs)
- [backend/windmill-common/src/workspaces.rs](backend/windmill-common/src/workspaces.rs)
- [backend/windmill-git-sync/src/git_sync_oss.rs](backend/windmill-git-sync/src/git_sync_oss.rs)
- [backend/windmill-git-sync/src/lib.rs](backend/windmill-git-sync/src/lib.rs)
- [backend/windmill-queue/src/tags.rs](backend/windmill-queue/src/tags.rs)
- [cli/TESTING.md](cli/TESTING.md)
- [cli/src/commands/gitsync-settings/converter.ts](cli/src/commands/gitsync-settings/converter.ts)
- [cli/src/commands/gitsync-settings/types.ts](cli/src/commands/gitsync-settings/types.ts)
- [cli/src/commands/shared_ui.ts](cli/src/commands/shared_ui.ts)
- [cli/src/core/settings.ts](cli/src/core/settings.ts)
- [cli/test/gitsync_converter_unit.test.ts](cli/test/gitsync_converter_unit.test.ts)
- [cli/test/instance_configs_unit.test.ts](cli/test/instance_configs_unit.test.ts)
- [cli/test/mock_services.ts](cli/test/mock_services.ts)
- [cli/test/push_workspace_key_unit.test.ts](cli/test/push_workspace_key_unit.test.ts)
- [cli/test/push_workspace_settings_auto_invite_unit.test.ts](cli/test/push_workspace_settings_auto_invite_unit.test.ts)
- [cli/test/push_workspace_settings_identity_unit.test.ts](cli/test/push_workspace_settings_identity_unit.test.ts)
- [cli/test/raw_app_push_policy_unit.test.ts](cli/test/raw_app_push_policy_unit.test.ts)
- [cli/test/schedule_push_permissioned_as_unit.test.ts](cli/test/schedule_push_permissioned_as_unit.test.ts)
- [cli/test/settings_unit.test.ts](cli/test/settings_unit.test.ts)
- [cli/test/shared_ui_diff_unit.test.ts](cli/test/shared_ui_diff_unit.test.ts)
- [docs/fork-object-storage.md](docs/fork-object-storage.md)
- [frontend/src/lib/components/ChannelSelector.svelte](frontend/src/lib/components/ChannelSelector.svelte)
- [frontend/src/lib/components/ConnectionSection.svelte](frontend/src/lib/components/ConnectionSection.svelte)
- [frontend/src/lib/components/DevWorkspaceSetting.svelte](frontend/src/lib/components/DevWorkspaceSetting.svelte)
- [frontend/src/lib/components/ErrorOrRecoveryHandler.svelte](frontend/src/lib/components/ErrorOrRecoveryHandler.svelte)
- [frontend/src/lib/components/GitDiffPreview.svelte](frontend/src/lib/components/GitDiffPreview.svelte)
- [frontend/src/lib/components/TeamSelector.svelte](frontend/src/lib/components/TeamSelector.svelte)
- [frontend/src/lib/components/git_sync/DetectionFlow.svelte](frontend/src/lib/components/git_sync/DetectionFlow.svelte)
- [frontend/src/lib/components/git_sync/GitSyncContext.svelte.ts](frontend/src/lib/components/git_sync/GitSyncContext.svelte.ts)
- [frontend/src/lib/components/git_sync/GitSyncModalManager.svelte](frontend/src/lib/components/git_sync/GitSyncModalManager.svelte)
- [frontend/src/lib/components/git_sync/GitSyncModeDisplay.svelte](frontend/src/lib/components/git_sync/GitSyncModeDisplay.svelte)
- [frontend/src/lib/components/git_sync/GitSyncRepositoryCard.svelte](frontend/src/lib/components/git_sync/GitSyncRepositoryCard.svelte)
- [frontend/src/lib/components/git_sync/GitSyncSection.svelte](frontend/src/lib/components/git_sync/GitSyncSection.svelte)
- [frontend/src/lib/components/git_sync/GitSyncSuccessModal.svelte](frontend/src/lib/components/git_sync/GitSyncSuccessModal.svelte)
- [frontend/src/lib/components/git_sync/PullWorkspaceModal.svelte](frontend/src/lib/components/git_sync/PullWorkspaceModal.svelte)
- [frontend/src/lib/components/git_sync/PushWorkspaceModal.svelte](frontend/src/lib/components/git_sync/PushWorkspaceModal.svelte)
- [frontend/src/lib/components/workspaceSettings/CreateWorkspaceInner.svelte](frontend/src/lib/components/workspaceSettings/CreateWorkspaceInner.svelte)
- [frontend/src/lib/components/workspaceSettings/FilterList.svelte](frontend/src/lib/components/workspaceSettings/FilterList.svelte)
- [frontend/src/lib/components/workspaceSettings/ForkDatatableSection.svelte](frontend/src/lib/components/workspaceSettings/ForkDatatableSection.svelte)
- [frontend/src/lib/components/workspaceSettings/ForkDucklakeSection.svelte](frontend/src/lib/components/workspaceSettings/ForkDucklakeSection.svelte)
- [frontend/src/lib/components/workspaceSettings/ForkStorageSection.svelte](frontend/src/lib/components/workspaceSettings/ForkStorageSection.svelte)
- [frontend/src/lib/components/workspaceSettings/GitSyncFilterSettings.svelte](frontend/src/lib/components/workspaceSettings/GitSyncFilterSettings.svelte)
- [frontend/src/lib/components/workspaceSettings/RulesetEditor.svelte](frontend/src/lib/components/workspaceSettings/RulesetEditor.svelte)
- [frontend/src/lib/components/workspaceSettings/WorkspaceRulesets.svelte](frontend/src/lib/components/workspaceSettings/WorkspaceRulesets.svelte)
- [frontend/src/lib/hub.ts](frontend/src/lib/hub.ts)
- [frontend/src/lib/hubPaths.json](frontend/src/lib/hubPaths.json)
- [frontend/src/lib/services/JobManager.ts](frontend/src/lib/services/JobManager.ts)
- [frontend/src/lib/workspaceProtectionRules.svelte.ts](frontend/src/lib/workspaceProtectionRules.svelte.ts)
- [frontend/src/routes/(root)/(logged)/workspace_settings/+page.svelte](frontend/src/routes/(root)/(logged)/workspace_settings/+page.svelte)

</details>



## Purpose and Scope

This page documents the architecture and implementation of Windmill's Workspace Git Sync subsystem. It covers the backend `windmill-git-sync` crate, `DeployedObject` change tracking, repository configuration models (`WorkspaceGitSyncSettings` and `GitRepositorySettings`), path and type filtering rules, the frontend state management (`GitSyncContext.svelte.ts`) alongside push/pull modal interfaces, and the CLI `gitsync-settings` utility.

---

## 1. Backend Git Sync Engine (`windmill-git-sync`)

The `windmill-git-sync` backend crate manages the synchronization state between a Windmill workspace and external Git repositories. It tracks modifications through the `DeployedObject` enum, which represents version-controlled entities such as scripts, flows, apps, resources, variables, schedules, and triggers [backend/windmill-git-sync/src/lib.rs:39-140]().

The core engine maps each `DeployedObject` variant to a repository path using `get_path()` and repo-relative sync paths via `get_git_sync_path()` [backend/windmill-git-sync/src/lib.rs:142-190](). It also determines whether objects bypass path-based filters via `get_ignore_regex_filter()` [backend/windmill-git-sync/src/lib.rs:192-198]().

```mermaid
graph TD
    A["WorkspaceMutation"] --> B["handle_deployment_metadata"]
    B --> C["DeployedObjectEnum"]
    C --> D["get_path"]
    C --> E["get_git_sync_path"]
    C --> F["get_ignore_regex_filter"]
    D --> G["git_sync_oss or git_sync_ee"]
    E --> G

    classDef default stroke:#000,fill:none;
```
*Figure 1: `DeployedObject` processing pipeline mapping mutations to sync handlers.*

Sources: `[backend/windmill-git-sync/src/lib.rs:39-198]()`

---

## 2. Repository Settings and Filters

Workspace Git synchronization is configured via `WorkspaceGitSyncSettings` and individual repository parameters stored in `GitRepositorySettings` [backend/windmill-common/src/workspaces.rs:163-173]().

### Configuration Schema

* `include_path`: Optional list of string paths to restrict synchronization scope.
* `include_type`: Optional list of `ObjectType` filters.
* `repositories`: Collection of active `GitRepositorySettings` instances tied to the workspace.
* `exclude_path`: Optional list of paths excluded from synchronization.
* `extra_include_path`: Optional auxiliary paths included during pushes and pulls.

```mermaid
graph TD
    WS["WorkspaceGitSyncSettings"] --> IP["include_path"]
    WS --> IT["include_type"]
    WS --> REPO["repositories: Vec<GitRepositorySettings>"]
    WS --> EP["exclude_path"]
    WS --> EIP["extra_include_path"]

    REPO --> GRP["git_repo_resource_path"]
    REPO --> SP["script_path"]
    REPO --> UIB["use_individual_branch"]
    REPO --> AP["auto_pull"]

    classDef default stroke:#000,fill:none;
```
*Figure 2: Data structure hierarchy for `WorkspaceGitSyncSettings`.*

Sources: `[backend/windmill-common/src/workspaces.rs:163-173]()`, `[backend/windmill-api-workspaces/src/workspaces.rs:45-55]()`

---

## 3. Frontend Management & Modals

The frontend git sync configuration relies on Svelte 5 runes and a context manager defined in `GitSyncContext.svelte.ts` [frontend/src/lib/components/git_sync/GitSyncContext.svelte.ts:1-75]().

### Context and State Management

`createGitSyncContext` tracks active repositories, validation states, legacy import flags, and modal visibility (`push`, `pull`, `success`) [frontend/src/lib/components/git_sync/GitSyncContext.svelte.ts:46-75](). It validates repository paths, checks for duplicate configurations, and detects unsaved modifications against initial repository snapshots [frontend/src/lib/components/git_sync/GitSyncContext.svelte.ts:107-182]().

```mermaid
graph TD
    CFG["createGitSyncContext"] --> REPOS["repositories: GitSyncRepository[]"]
    CFG --> INIT["initialRepositories: GitSyncRepository[]"]
    CFG --> MODALS["activeModals: ModalState"]
    MODALS --> PUSH["push modal"]
    MODALS --> PULL["pull modal"]
    MODALS --> SUC["success modal"]

    REPOS --> VAL["validateRepository"]
    REPOS --> CHK["checkChanges"]

    classDef default stroke:#000,fill:none;
```
*Figure 3: Frontend state architecture in `GitSyncContext.svelte.ts`.*

Sources: `[frontend/src/lib/components/git_sync/GitSyncContext.svelte.ts:1-198]()`, `[frontend/src/lib/components/git_sync/GitSyncRepositoryCard.svelte:28-53]()`

---

## 4. CLI `gitsync-settings` & Metadata Conversion

The Windmill CLI provides commands under `cli/src/commands/gitsync-settings/` to inspect, convert, and push/pull repository and workspace git sync settings without using the browser UI.

### Conversion and Sync Engine

The sync engine handles file layout mapping, diffing algorithms, inline script extraction via `windmill-utils-internal`, and lockfile generation. The `gitsync-settings` modules translate local YAML configurations into the backend payloads expected by `WorkspaceService.editGitSyncConfig` and `WorkspaceService.editGitSyncRepository`.

```mermaid
graph TD
    CLI["CLI gitsync-settings"] --> CONV["converter.ts"]
    CONV --> PAYLOAD["WorkspaceGitSyncSettings"]
    PAYLOAD --> API["WorkspaceService API Routes"]
    API --> DB["PostgreSQL Database"]

    classDef default stroke:#000,fill:none;
```
*Figure 4: CLI settings conversion and API persistence flow.*

Sources: `[backend/windmill-common/src/workspaces.rs:163-173](), [cli/src/commands/gitsync-settings/converter.ts]()`

---

# Page: Chat SDK and Embedding

# Chat SDK and Embedding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai_evals/README.md](ai_evals/README.md)
- [ai_evals/adapters/frontend/core/global/globalEvalRunner.ts](ai_evals/adapters/frontend/core/global/globalEvalRunner.ts)
- [ai_evals/adapters/frontend/core/shared/baseEvalRunner.ts](ai_evals/adapters/frontend/core/shared/baseEvalRunner.ts)
- [ai_evals/adapters/frontend/core/shared/types.ts](ai_evals/adapters/frontend/core/shared/types.ts)
- [ai_evals/adapters/frontend/mockBackend.ts](ai_evals/adapters/frontend/mockBackend.ts)
- [ai_evals/adapters/frontend/vitestAdapter.test.ts](ai_evals/adapters/frontend/vitestAdapter.test.ts)
- [ai_evals/cases/global.yaml](ai_evals/cases/global.yaml)
- [ai_evals/core/types.ts](ai_evals/core/types.ts)
- [ai_evals/core/validators.test.ts](ai_evals/core/validators.test.ts)
- [ai_evals/core/validators.ts](ai_evals/core/validators.ts)
- [ai_evals/fixtures/frontend/global/initial/operator_ops_scripts.json](ai_evals/fixtures/frontend/global/initial/operator_ops_scripts.json)
- [ai_evals/modes/global.ts](ai_evals/modes/global.ts)
- [backend/.gitignore](backend/.gitignore)
- [frontend/src/lib/components/HistoricInputs.svelte](frontend/src/lib/components/HistoricInputs.svelte)
- [frontend/src/lib/components/HistoricList.svelte](frontend/src/lib/components/HistoricList.svelte)
- [frontend/src/lib/components/InfiniteList.svelte](frontend/src/lib/components/InfiniteList.svelte)
- [frontend/src/lib/components/QueuePosition.svelte](frontend/src/lib/components/QueuePosition.svelte)
- [frontend/src/lib/components/SavedInputsPicker.svelte](frontend/src/lib/components/SavedInputsPicker.svelte)
- [frontend/src/lib/components/SavedInputsV2.svelte](frontend/src/lib/components/SavedInputsV2.svelte)
- [frontend/src/lib/components/SchemaFormWithArgPicker.svelte](frontend/src/lib/components/SchemaFormWithArgPicker.svelte)
- [frontend/src/lib/components/Section.svelte](frontend/src/lib/components/Section.svelte)
- [frontend/src/lib/components/common/badge/CountBadge.svelte](frontend/src/lib/components/common/badge/CountBadge.svelte)
- [frontend/src/lib/components/copilot/chat/AIChat.svelte](frontend/src/lib/components/copilot/chat/AIChat.svelte)
- [frontend/src/lib/components/copilot/chat/AIChatDisplay.svelte](frontend/src/lib/components/copilot/chat/AIChatDisplay.svelte)
- [frontend/src/lib/components/copilot/chat/AIChatInput.svelte](frontend/src/lib/components/copilot/chat/AIChatInput.svelte)
- [frontend/src/lib/components/copilot/chat/AIChatManager.svelte.ts](frontend/src/lib/components/copilot/chat/AIChatManager.svelte.ts)
- [frontend/src/lib/components/copilot/chat/AIChatManager.test.ts](frontend/src/lib/components/copilot/chat/AIChatManager.test.ts)
- [frontend/src/lib/components/copilot/chat/AIChatMessage.svelte](frontend/src/lib/components/copilot/chat/AIChatMessage.svelte)
- [frontend/src/lib/components/copilot/chat/AssistantMessage.svelte](frontend/src/lib/components/copilot/chat/AssistantMessage.svelte)
- [frontend/src/lib/components/copilot/chat/ContextElementBadge.svelte](frontend/src/lib/components/copilot/chat/ContextElementBadge.svelte)
- [frontend/src/lib/components/copilot/chat/ContextManager.svelte.ts](frontend/src/lib/components/copilot/chat/ContextManager.svelte.ts)
- [frontend/src/lib/components/copilot/chat/ContextTextarea.svelte](frontend/src/lib/components/copilot/chat/ContextTextarea.svelte)
- [frontend/src/lib/components/copilot/chat/QueuedMessageChip.svelte](frontend/src/lib/components/copilot/chat/QueuedMessageChip.svelte)
- [frontend/src/lib/components/copilot/chat/ToolContentDisplay.svelte](frontend/src/lib/components/copilot/chat/ToolContentDisplay.svelte)
- [frontend/src/lib/components/copilot/chat/ToolExecutionDisplay.svelte](frontend/src/lib/components/copilot/chat/ToolExecutionDisplay.svelte)
- [frontend/src/lib/components/copilot/chat/chatViewHost.ts](frontend/src/lib/components/copilot/chat/chatViewHost.ts)
- [frontend/src/lib/components/copilot/chat/context.ts](frontend/src/lib/components/copilot/chat/context.ts)
- [frontend/src/lib/components/copilot/chat/global/core.test.ts](frontend/src/lib/components/copilot/chat/global/core.test.ts)
- [frontend/src/lib/components/copilot/chat/global/core.ts](frontend/src/lib/components/copilot/chat/global/core.ts)
- [frontend/src/lib/components/copilot/chat/global/userDraftAdapter.ts](frontend/src/lib/components/copilot/chat/global/userDraftAdapter.ts)
- [frontend/src/lib/components/copilot/chat/global/workspaceItems.ts](frontend/src/lib/components/copilot/chat/global/workspaceItems.ts)
- [frontend/src/lib/components/copilot/chat/monaco-adapter.ts](frontend/src/lib/components/copilot/chat/monaco-adapter.ts)
- [frontend/src/lib/components/copilot/chat/script/CodeDisplay.svelte](frontend/src/lib/components/copilot/chat/script/CodeDisplay.svelte)
- [frontend/src/lib/components/copilot/chat/shared.test.ts](frontend/src/lib/components/copilot/chat/shared.test.ts)
- [frontend/src/lib/components/copilot/chat/shared.ts](frontend/src/lib/components/copilot/chat/shared.ts)
- [frontend/src/lib/components/copilot/chat/workspaceTools.ts](frontend/src/lib/components/copilot/chat/workspaceTools.ts)
- [frontend/src/lib/components/copilot/shared.ts](frontend/src/lib/components/copilot/shared.ts)
- [frontend/src/lib/components/flows/conversations/FlowChat.svelte](frontend/src/lib/components/flows/conversations/FlowChat.svelte)
- [frontend/src/lib/components/flows/conversations/FlowChatInterface.svelte](frontend/src/lib/components/flows/conversations/FlowChatInterface.svelte)
- [frontend/src/lib/components/flows/conversations/FlowConversationsSidebar.svelte](frontend/src/lib/components/flows/conversations/FlowConversationsSidebar.svelte)
- [frontend/src/lib/components/flows/conversations/flowChatViewHost.svelte.ts](frontend/src/lib/components/flows/conversations/flowChatViewHost.svelte.ts)
- [frontend/src/lib/components/flows/conversations/flowChatViewHost.test.ts](frontend/src/lib/components/flows/conversations/flowChatViewHost.test.ts)
- [frontend/src/lib/components/icons/FunnelCog.svelte](frontend/src/lib/components/icons/FunnelCog.svelte)
- [frontend/src/lib/components/meltComponents/SideBarTab.svelte](frontend/src/lib/components/meltComponents/SideBarTab.svelte)
- [frontend/src/lib/components/schema/InputSelectedBadge.svelte](frontend/src/lib/components/schema/InputSelectedBadge.svelte)
- [frontend/src/lib/components/schema/JobSchemaPicker.svelte](frontend/src/lib/components/schema/JobSchemaPicker.svelte)
- [frontend/src/lib/components/schema/SchemaPickerRow.svelte](frontend/src/lib/components/schema/SchemaPickerRow.svelte)
- [frontend/src/lib/components/table/DataTable.svelte](frontend/src/lib/components/table/DataTable.svelte)
- [frontend/src/lib/components/triggers/CaptureSection.svelte](frontend/src/lib/components/triggers/CaptureSection.svelte)
- [frontend/src/lib/components/triggers/CaptureTable.svelte](frontend/src/lib/components/triggers/CaptureTable.svelte)
- [frontend/src/lib/components/triggers/mqtt/MqttEditorConfigSection.svelte](frontend/src/lib/components/triggers/mqtt/MqttEditorConfigSection.svelte)

</details>



This section documents the technical architecture of Windmill's chat system, covering the reactive chat manager (`AIChatManager`), tool execution loops, context management, UI integration bindings, and evaluation harnesses that power Windmill's AI copilots and embedded chat applications.

Sources: `frontend/src/lib/components/copilot/chat/AIChatManager.svelte.ts:1-179`(), `frontend/src/lib/components/copilot/chat/AIChat.svelte:1-42`()

---

## 1. Chat State and Manager Architecture

The chat system is anchored by `AIChatManager` (`AIChatManager.svelte.ts`), a stateful controller built on Svelte 5 runes (`$state`, `$derived`). It coordinates session history, prompt assembly, multi-turn tool loops, and workspace-level mutations across different editing modes (`GLOBAL`, `SCRIPT`, `FLOW`, `APP`).

```mermaid
graph TD
    User["User Input / Natural Language"] -->|Types prompt| AIChatInput["AIChatInput.svelte"]
    AIChatInput -->|Triggers request| AIChatManager["AIChatManager.svelte.ts"]
    AIChatManager -->|Assembles context| ContextManager["ContextManager.svelte.ts"]
    AIChatManager -->|Executes tool loop| ToolDispatcher["workspaceTools.ts / flow/core.ts"]
    ToolDispatcher -->|Invokes API service| JobService["JobService / ScriptService / FlowService"]
    
    subclass AIChatManager,AIChatInput,ContextManager,ToolDispatcher code-entity-space
```
*Figure 6.5.1: Natural Language Space to Code Entity Space mapping for chat request handling.*

Sources: `frontend/src/lib/components/copilot/chat/AIChatManager.svelte.ts:1-120`(), `frontend/src/lib/components/copilot/chat/AIChat.svelte:1-56`()

---

## 2. Tool Definition and Execution Pipeline

Windmill's chat subsystem exposes workspace capabilities to Large Language Models as callable tools. Tools are validated and constructed using Zod schemas via `createToolDef` (`shared.ts`), ensuring strict parameter typing without top-level composition flaws.

```mermaid
graph TD
    ZodSchema["Zod Schema definitions"] -->|Passed to| CreateToolDef["createToolDef() in shared.ts"]
    CreateToolDef -->|Generates OpenAI function tool| ToolDef["ChatCompletionFunctionTool"]
    ToolDef -->|Registered in| GlobalAssembly["assembleGlobalTools()"]
    GlobalAssembly -->|Sent to LLM Provider| Model["AI Model / LLM"]
    Model -->|Requests tool call| ToolHandler["Tool Execution Dispatcher"]
    ToolHandler -->|Mutates draft / runs job| WorkspaceMutation["WorkspaceService / ScriptService"]

    subclass createToolDef,assembleGlobalTools,ToolHandler code-entity-space
```
*Figure 6.5.2: Tool definition and execution data flow.*

Tool definitions strictly separate parameter schemas from runnable targets. For example, workspace mutation tools exclude lower-level execution parameters (`script_path`, `is_flow`), preventing hallucinations during model generation.

Sources: `frontend/src/lib/components/copilot/chat/shared.ts:1-110`(), `frontend/src/lib/components/copilot/chat/AIChatManager.test.ts:1-120`()

---

## 3. User Interface Bindings and Autonomy Postures

The presentation tier is managed through `AIChatDisplay.svelte` and `AIChatInput.svelte`, which handle message rendering, file/image attachments, `@` mention parsing, and execution posture selection (Autonomy Modes).

### Autonomy Modes

Windmill supports four distinct execution postures configured via `AIAutonomyMode`:
1. **Plan (read-only)**: The assistant researches and drafts plans for user approval before making changes.
2. **Ask Permission (Default)**: Requires manual user confirmation for all tool calls and edits.
3. **Auto-accept edits**: Automatically accepts script and flow edits, while tool calls require confirmation.
4. **Yolo**: Automatically accepts all edits and tool confirmations without prompting.

Sources: `frontend/src/lib/components/copilot/chat/AIChatDisplay.svelte:90-160`(), `frontend/src/lib/components/copilot/chat/AIChatInput.svelte:1-120`()

---

## 4. Evaluation Harness (`ai_evals`)

Chat behaviors, tool accuracy, and workspace draft generation are tested using YAML-driven test cases located in the `ai_evals` directory. Each test case specifies a prompt, initial fixture state, and strict validation rules against expected tool invocations.

```yaml
- id: global-test1-script-create
  prompt: |-
    Create a draft Bun script at `f/evals/global/greet_user`.
    It should take a string `name` input and return `Hello, ${name}!`.
    Leave it as an AI draft only; do not deploy or save it.
  validate:
    draftCountExactly: 1
    requiredDrafts:
      - type: script
        path: f/evals/global/greet_user
        language: bun
```

Sources: `ai_evals/cases/global.yaml:1-30`(), `ai_evals/cases/global.yaml:58-91`()

---

# Page: Development and Operations

# Development and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/local-review-codex/SKILL.md](.agents/skills/local-review-codex/SKILL.md)
- [.agents/skills/local-review-codex/run.sh](.agents/skills/local-review-codex/run.sh)
- [.claude/review-prompt.md](.claude/review-prompt.md)
- [.claude/skills/local-review-codex/SKILL.md](.claude/skills/local-review-codex/SKILL.md)
- [.claude/skills/local-review/SKILL.md](.claude/skills/local-review/SKILL.md)
- [.github/DockerfileBackendTests](.github/DockerfileBackendTests)
- [.github/codex/pr-review.prompt.md](.github/codex/pr-review.prompt.md)
- [.github/pi/pr-review.prompt.md](.github/pi/pr-review.prompt.md)
- [.github/workflows/backend-check.yml](.github/workflows/backend-check.yml)
- [.github/workflows/backend-test-windows.yml](.github/workflows/backend-test-windows.yml)
- [.github/workflows/backend-test.yml](.github/workflows/backend-test.yml)
- [.github/workflows/build-publish-rh-image.yml](.github/workflows/build-publish-rh-image.yml)
- [.github/workflows/build-publish-rh8-image.yml](.github/workflows/build-publish-rh8-image.yml)
- [.github/workflows/build_windows_worker_.yml](.github/workflows/build_windows_worker_.yml)
- [.github/workflows/check-write-access.yml](.github/workflows/check-write-access.yml)
- [.github/workflows/claude-plan.yml](.github/workflows/claude-plan.yml)
- [.github/workflows/claude.yml](.github/workflows/claude.yml)
- [.github/workflows/codex-pr-review.yml](.github/workflows/codex-pr-review.yml)
- [.github/workflows/discord-notification.yml](.github/workflows/discord-notification.yml)
- [.github/workflows/docker-image-rpi4.yml](.github/workflows/docker-image-rpi4.yml)
- [.github/workflows/docker-image.yml](.github/workflows/docker-image.yml)
- [.github/workflows/frontend-check.yml](.github/workflows/frontend-check.yml)
- [.github/workflows/git-commands.yaml](.github/workflows/git-commands.yaml)
- [.github/workflows/pi-pr-review.yml](.github/workflows/pi-pr-review.yml)
- [.github/workflows/pr-ready-review.yml](.github/workflows/pr-ready-review.yml)
- [.github/workflows/pr-review-commands.yml](.github/workflows/pr-review-commands.yml)
- [.github/workflows/publish_windows_worker.yml](.github/workflows/publish_windows_worker.yml)
- [.github/workflows/shareable-discord-notification.yml](.github/workflows/shareable-discord-notification.yml)
- [.github/workflows/weekly-pr-summary.yml](.github/workflows/weekly-pr-summary.yml)
- [AGENTS.md](AGENTS.md)
- [Dockerfile](Dockerfile)
- [REVIEW.md](REVIEW.md)
- [cli/src/utils/lock_dedup.ts](cli/src/utils/lock_dedup.ts)
- [cli/test/lock_dedup_unit.test.ts](cli/test/lock_dedup_unit.test.ts)
- [cli/test/utils_unit.test.ts](cli/test/utils_unit.test.ts)
- [docker/DockerfileFull](docker/DockerfileFull)
- [docker/DockerfileFullEe](docker/DockerfileFullEe)
- [docker/DockerfileSlim](docker/DockerfileSlim)
- [docker/DockerfileSlimEe](docker/DockerfileSlimEe)
- [docker/RHEL8/Dockerfile](docker/RHEL8/Dockerfile)
- [docker/RHEL9/Dockerfile](docker/RHEL9/Dockerfile)
- [frontend/svelte.config.js](frontend/svelte.config.js)

</details>



This page provides an overview of the development, testing, build, release, and operational infrastructure for Windmill. Windmill uses a robust, containerized toolchain spanning multi-stage Docker builds, comprehensive integration testing harnesses, GitHub Actions CI/CD pipelines with agent automation, language server protocols for IDE features, and benchmarking suites.

As a parent page, this document outlines the high-level architecture and relationships between these operational domains. For deep technical details, see the child pages:
- [Build and Deployment](#7.1)
- [Testing Infrastructure](#7.2)
- [CI/CD Workflows and Agent Automation](#7.3)
- [Language Server and Debugger Integration](#7.4)
- [Benchmarking and Ephemeral Environments](#7.5)

---

## 7.1 Build and Deployment

Windmill's build system relies on multi-stage `Dockerfile` configurations and helper scripts to produce optimized deployment artifacts [Dockerfile:1-178](), [docker/DockerfileSlim:1-132](), [docker/DockerfileFullEe:1-104](). Images are tailored for different runtime requirements, ranging from minimal slim images to feature-complete enterprise variants with polyglot runtimes, database clients, and sandboxing tools.

```mermaid
graph TB
    subgraph "Build Pipeline"
        Planner["planner<br/>cargo chef prepare"] --> Builder["builder<br/>cargo build --release"]
        Frontend["frontend<br/>Node.js SvelteKit Build"] --> Builder
        DuckDB["windmill_duckdb_ffi_internal_builder"] --> Builder
    end
    
    subgraph "Artifact Variants"
        Builder --> Base["windmill:dev / base"]
        Base --> Slim["windmill:slim<br/>(Minimal footprint)"]
        Base --> Full["windmill:full<br/>(Polyglot runtimes)"]
        Base --> EE["windmill-ee<br/>(Enterprise features)"]
    end
```

For complete details on multi-stage builds, image variants (`slim`, `full`, `EE`, `RHEL`, `Windows`), runtime caching strategies, `docker-compose`, and example IaC configurations (ECS, EKS, Prometheus, OTEL), see [Build and Deployment](#7.1).

**Sources:** [Dockerfile:1-178](), [docker/DockerfileSlim:1-132](), [docker/DockerfileFullEe:1-104]()

---

## 7.2 Testing Infrastructure

The testing infrastructure ensures correctness across both backend Rust crates and frontend Svelte components [.github/workflows/backend-test.yml:1-191](). Backend tests utilize cargo test suites paired with live PostgreSQL and MySQL database services in CI. Additionally, specialized test harnesses like Verdaccio manage local npm registry mocking for integration tests.

```mermaid
graph TB
    subgraph "Testing Subsystems"
        Cargo["Backend Cargo Tests<br/>(PostgreSQL/MySQL fixtures)"]
        Integration["windmill-api-integration-tests<br/>(API & CLI test suites)"]
        FrontendTest["Frontend Vitest / E2E<br/>(Playwright MCP)"]
        DockerHarness["Integration Docker Harness<br/>(Verdaccio, AI Agent tests)"]
    end
```

For detailed documentation on backend fixtures, integration test suites, CLI testing, frontend testing frameworks, and the docker test harness, see [Testing Infrastructure](#7.2).

**Sources:** [.github/workflows/backend-test.yml:1-191](), [AGENTS.md:1-66]()

---

## 7.3 CI/CD Workflows and Agent Automation

Windmill automates its release pipelines, code quality checks, and AI-driven code reviews using GitHub Actions workflows [.github/workflows/docker-image.yml:1-201](), [.github/workflows/claude.yml:1-96](). These workflows handle backend and frontend verification, multi-platform Docker image publishing, and automated pull request reviews via tools like Claude Code and Codex [.github/workflows/pr-ready-review.yml:1-156]().

```mermaid
graph TB
    subgraph "CI/CD & Automation"
        Actions["GitHub Actions Workflows<br/>(backend-check, docker-image, release)"]
        AgentAuto["AI Agent Automation<br/>(claude.yml, codex, pi)"]
        Skills[".claude / .agents Skills<br/>(Local review & task definitions)"]
    end
    
    Actions --> AgentAuto
    AgentAuto --> Skills
```

For details on GitHub Actions workflows, publishing pipelines, AI review actions, and skill definitions under `.claude/` and `.agents/`, see [CI/CD Workflows and Agent Automation](#7.3).

**Sources:** [.github/workflows/docker-image.yml:1-201](), [.github/workflows/claude.yml:1-96](), [.github/workflows/pr-ready-review.yml:1-156]()

---

## 7.4 Language Server and Debugger Integration

To empower the web-based IDE, Windmill implements a dedicated Language Server Protocol (LSP) and Debug Adapter Protocol (DAP) service architecture. This infrastructure bridges WebSocket connections from the frontend editor to language-specific servers (such as Pyright, Ruff, Deno, and Gopls) running within isolated environments.

```mermaid
graph TB
    subgraph "IDE & LSP Integration"
        FrontendUI["Monaco Editor / Frontend"] -->|"WebSocket"| LSPService["lsp/ Service Architecture<br/>(Pyright, Ruff, Deno, Go)"]
        LSPService --> Sandbox["nsjail Debug Config / DAP Service"]
    end
```

For information on WebSocket message handlers, language-specific LSP processes, and DAP debugging configs with `nsjail`, see [Language Server and Debugger Integration](#7.4).

**Sources:** [docker/DockerfileSlim:1-132](), [docker/DockerfileFullEe:1-104]()

---

## 7.5 Benchmarking and Ephemeral Environments

Performance validation is maintained through automated benchmarking utilities and suites that measure script and flow execution throughput. These are complemented by ephemeral backend tooling and Pulumi configurations for dynamic environment provisioning.

```mermaid
graph TB
    subgraph "Performance & Environments"
        Bench["Benchmarking Suites<br/>(Script & Flow performance)"] --> CI["Benchmark CI Workflow"]
        Pulumi["Pulumi Infrastructure Setup"] --> Eph["Ephemeral-Backends Tooling"]
    end
```

For documentation on benchmarking utilities, CI benchmark workflows, Pulumi setups, and ephemeral testing environments, see [Benchmarking and Ephemeral Environments](#7.5).

**Sources:** [AGENTS.md:1-66]()

---

# Page: Build and Deployment

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/DockerfileBackendTests](.github/DockerfileBackendTests)
- [.github/actions/sign-attest-image/action.yml](.github/actions/sign-attest-image/action.yml)
- [.github/workflows/backend-test-windows.yml](.github/workflows/backend-test-windows.yml)
- [.github/workflows/backend-test.yml](.github/workflows/backend-test.yml)
- [.github/workflows/build-caddy-l4-image.yml](.github/workflows/build-caddy-l4-image.yml)
- [.github/workflows/build-publish-rh-image.yml](.github/workflows/build-publish-rh-image.yml)
- [.github/workflows/build-publish-rh8-image.yml](.github/workflows/build-publish-rh8-image.yml)
- [.github/workflows/build_cli_image.yml](.github/workflows/build_cli_image.yml)
- [.github/workflows/build_windows_worker_.yml](.github/workflows/build_windows_worker_.yml)
- [.github/workflows/docker-image-rpi4.yml](.github/workflows/docker-image-rpi4.yml)
- [.github/workflows/docker-image.yml](.github/workflows/docker-image.yml)
- [.github/workflows/publish_windows_worker.yml](.github/workflows/publish_windows_worker.yml)
- [Caddyfile](Caddyfile)
- [Dockerfile](Dockerfile)
- [docker-compose.yml](docker-compose.yml)
- [docker/DockerfileCaddyL4](docker/DockerfileCaddyL4)
- [docker/DockerfileCli](docker/DockerfileCli)
- [docker/DockerfileFull](docker/DockerfileFull)
- [docker/DockerfileFullEe](docker/DockerfileFullEe)
- [docker/DockerfileSlim](docker/DockerfileSlim)
- [docker/DockerfileSlimEe](docker/DockerfileSlimEe)
- [docker/RHEL8/Dockerfile](docker/RHEL8/Dockerfile)
- [docker/RHEL9/Dockerfile](docker/RHEL9/Dockerfile)
- [docker/caddy-compat-normalize.awk](docker/caddy-compat-normalize.awk)
- [docker/caddy-l4.version](docker/caddy-l4.version)
- [docker/entrypoint-caddy.sh](docker/entrypoint-caddy.sh)
- [docker/test-caddy-compat.sh](docker/test-caddy-compat.sh)
- [frontend/svelte.config.js](frontend/svelte.config.js)

</details>



This document describes Windmill's Docker-based build system, multi-stage build pipelines, image variants (slim, full, Enterprise Edition, RHEL, and Windows), runtime installation strategies, caching mechanisms, and deployment patterns including `docker-compose` and IaC configurations.

---

## Build System Overview

Windmill uses a multi-stage Docker build process defined in `[Dockerfile:1-178]()` to construct production-ready container images. The build cleanly separates frontend asset compilation and backend Rust compilation from the final runtime image assembly, maximizing layer caching and minimizing final image size.

**Key Build Stages:**

| Stage | Purpose | Base Image | Key Outputs |
|-------|---------|------------|-------------|
| `nsjail` | Sandbox binary compilation | `debian:trixie-slim` | `/bin/nsjail` binary [Dockerfile:4-24]() |
| `rust_base` | Rust toolchain and cache tooling | `rust:1.97-slim-trixie` | cargo-chef, sccache, rustfmt [Dockerfile:26-39]() |
| `windmill_duckdb_ffi_internal_builder` | DuckDB FFI library compilation | `rust_base` | DuckDB runner binary [Dockerfile:45-57]() |
| `frontend` | SvelteKit UI build | `node:24-alpine` | `/frontend/build` static assets [Dockerfile:59-89]() |
| `planner` | Cargo dependency layout analysis | `rust_base` | `recipe.json` [Dockerfile:92-100]() |
| `builder` | Backend binary compilation | `rust_base` | `windmill` binary with debug symbols [Dockerfile:101-137]() |
| Final stage | Runtime image assembly | `debian:trixie-slim` | Complete production image [Dockerfile:139-178]() |

### Multi-Stage Build Architecture

```mermaid
graph TD
    NsjailStage["nsjail<br/>(debian:trixie-slim)"] -->|"nsjail binary"| FinalImage
    RustBase["rust_base<br/>(rust:1.97-slim-trixie)"] --> Planner
    RustBase --> Builder
    RustBase --> DuckDB["windmill_duckdb_ffi_internal_builder"]
    Frontend["frontend<br/>(node:24-alpine)"] -->|"static assets & client"| Builder
    Planner -->|"recipe.json"| Builder
    Builder -->|"windmill binary & debuginfo"| FinalImage
    DuckDB -->|"duckdb runner"| FinalImage
    FinalImage -->|"uv python & runtimes"| FinalImage
```
Sources: `[Dockerfile:1-178]()`

---

## Image Variants

Windmill provides a rich set of official container image variants tailored for different operational constraints, security profiles, and language footprints.

### Image Variant Matrix

| Variant | Base Image / Source | Target Runtimes / Tools | Primary Use Case |
|---|---|---|---|
| `windmill` | `[Dockerfile:1-178]()` | Python (UV), Bun, Go, PowerShell, Kubectl, Helm | Standard community edition deployment |
| `windmill-ee` | `[Dockerfile:1-178]()` + EE patch `[.github/workflows/docker-image.yml:117-191]()` | Same as standard + Enterprise features | Enterprise deployment with OIDC, Git sync, SSO |
| `windmill:slim` | `[docker/DockerfileSlim:1-132]()` | Python (UV), Bun, Crane, Nsjail | Minimal footprint container |
| `windmill-ee:slim` | `[docker/DockerfileSlimEe:1-133]()` | Same as slim + Enterprise code | Minimal enterprise footprint |
| `windmill:full` | `[docker/DockerfileFull:1-70]()` | Python, Bun, Deno, Rust, .NET 9, Java, Ruby, R, Nushell | Comprehensive language support |
| `windmill-ee:full` | `[docker/DockerfileFullEe:1-104]()` | Same as full + Oracle Instant Client, Kerberos | Full enterprise tooling and DB connectors |
| `windmill:rhel9` | `[docker/RHEL9/Dockerfile:1-101]()` | Red Hat Universal Base Image 9 | Red Hat OpenShift / RHEL environments |

Sources: `[Dockerfile:1-178]()`, `[docker/DockerfileSlim:1-132]()`, `[docker/DockerfileSlimEe:1-133]()`, `[docker/DockerfileFull:1-70]()`, `[docker/DockerfileFullEe:1-104]()`, `[docker/RHEL9/Dockerfile:1-101]()`

---

## Runtime Installation and Caching

Runtime environments and dependencies are pre-installed during the image build phase to eliminate cold-start latencies and support air-gapped environments.

### Python and Tooling Setup

Python runtimes are managed via Astral's `uv` tool, preinstalling stable and new instance Python versions (`LATEST_STABLE_PY=3.12`, `NEW_INSTANCE_PY=3.13`) with bytecode precompilation (`--compile-bytecode`) `[Dockerfile:154-162]`, `[docker/DockerfileSlim:34-78]()`. 

```dockerfile
RUN UV_PYTHON_INSTALL_DIR=/tmp/build_cache/py_runtime uv python install $LATEST_STABLE_PY --compile-bytecode
RUN UV_PYTHON_INSTALL_DIR=/tmp/build_cache/py_runtime uv python install $NEW_INSTANCE_PY --compile-bytecode
```
Sources: `[docker/DockerfileSlim:70-71]()`

### Hub Script Caching

During container image construction, default Hub paths and core runtime assets are pre-cached using internal CLI commands:
```dockerfile
COPY ./frontend/src/lib/hubPaths.json ${APP}/hubPaths.json
RUN windmill cache ${APP}/hubPaths.json
RUN rm ${APP}/hubPaths.json
RUN windmill cache-rt
```
Sources: `[docker/DockerfileSlim:117-123]()`

---

## Sandboxing and Container Runtime

Windmill workers execute scripts inside isolated environments using either `nsjail` or lightweight container sandboxing (`# sandbox <image>`).

### Sandboxed Container Runtime (`crane`)
Slim and full runtime images include Google's `crane` static binary (`[docker/DockerfileSlim:101-109]()`) which allows pulling and flattening OCI container images directly within the worker daemonless environment without requiring a host Docker daemon or root privileges:

```mermaid
graph LR
    Worker["Windmill Worker"] -->|"invokes sandbox"| Crane["Google crane binary"]
    Crane -->|"pulls & flattens"| OCIImage["OCI Container Image"]
    OCIImage -->|"executes inside"| Nsjail["nsjail isolation layer"]
```
Sources: `[docker/DockerfileSlim:101-109]()`, `[docker-compose.yml:93-99]()`

---

## Docker Compose and Deployment IaC

The reference `docker-compose.yml` (`[docker-compose.yml:1-187]`) orchestrates the core infrastructure components: PostgreSQL database, server API, workers, native workers, and optional indexers.

### Docker Compose Architecture

```mermaid
graph TD
    PostgresDB["db<br/>(postgres:18)"] -->|"DATABASE_URL"| Server["windmill_server<br/>(Mode: server)"]
    PostgresDB -->|"DATABASE_URL"| Worker["windmill_worker<br/>(Mode: worker)"]
    PostgresDB -->|"DATABASE_URL"| NativeWorker["windmill_worker_native<br/>(NATIVE_MODE: true)"]
    PostgresDB -->|"DATABASE_URL"| Indexer["windmill_indexer<br/>(Mode: indexer)"]
    
    subgraph "Volumes"
        DBData["db_data"]
        WorkerLogs["worker_logs"]
        WorkerCache["worker_dependency_cache"]
        SearchIndex["windmill_index"]
    end
    
    PostgresDB -.-> DBData
    Server -.-> WorkerLogs
    Worker -.-> WorkerLogs
    Worker -.-> WorkerCache
    Indexer -.-> SearchIndex
```
Sources: `[docker-compose.yml:18-187]()`

### Service Configurations in Docker Compose

- **`db`**: Runs `postgres:18` with shared memory sizing (`shm_size: 1g`) and volume mounts targeting `/var/lib/postgresql` to support major version upgrades (`[docker-compose.yml:18-43]()`).
- **`windmill_server`**: Exposes ports `8000` (API) and `2525` running with `MODE=server` (`[docker-compose.yml:45-63]()`).
- **`windmill_worker`**: Standard script execution workers with memory limits, privileged mode support for PID namespace unsharing (`FAVOR_UNSHARE_PID=true`), and dependency caches (`[docker-compose.yml:65-101]()`).
- **`windmill_worker_native`**: Specialized lightweight worker for in-process native executions (`NATIVE_MODE=true`, `WORKER_GROUP=native`) (`[docker-compose.yml:104-129]()`).
- **`windmill_indexer`**: EE indexer service powering full-text search across job logs and executions (`MODE=indexer`) (`[docker-compose.yml:159-177]()`).

Sources: `[docker-compose.yml:1-187]()`

---

## CI/CD and Build Pipelines

Windmill's release pipeline is driven by GitHub Actions workflows located in `.github/workflows/`.

### Docker Image Publishing Pipeline
The workflow defined in `[.github/workflows/docker-image.yml:1-191]()` handles building multi-architecture (`linux/amd64`, `linux/arm64`) images for community and enterprise editions:
- **EE Code Substitution**: Automatically reads enterprise repo references from `[backend/ee-repo-ref.txt]()`, checkouts `windmill-labs/windmill-ee-private`, and runs `substitute_ee_code.sh` (`[.github/workflows/docker-image.yml:54-80]()`).
- **Depot Build Integration**: Utilizes Depot runners for accelerated multi-arch image builds and push operations (`[.github/workflows/docker-image.yml:68-109]()`).
- **Artifact Attestation**: Signs and attests release images upon version tag pushes (`[.github/workflows/docker-image.yml:110-116]()`).

Sources: `[.github/workflows/docker-image.yml:1-191]()`, `[.github/workflows/backend-test.yml:1-191]()`

### Windows Build and Test Workflows
Windows workers and integration test suites are verified via specialized Windows runner jobs (`[.github/workflows/backend-test-windows.yml:1-185]`, `[.github/workflows/build_windows_worker_.yml:1-85]()`), compiling DuckDB FFI runner binaries and Windmill Enterprise executables (`windmill-ee.exe`).

Sources: `[.github/workflows/backend-test-windows.yml:1-185]`, `[.github/workflows/build_windows_worker_.yml:1-85]()`

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/local-review-codex/SKILL.md](.agents/skills/local-review-codex/SKILL.md)
- [.agents/skills/local-review-codex/run.sh](.agents/skills/local-review-codex/run.sh)
- [.claude/review-prompt.md](.claude/review-prompt.md)
- [.claude/skills/local-review-codex/SKILL.md](.claude/skills/local-review-codex/SKILL.md)
- [.claude/skills/local-review/SKILL.md](.claude/skills/local-review/SKILL.md)
- [.github/codex/pr-review.prompt.md](.github/codex/pr-review.prompt.md)
- [.github/pi/pr-review.prompt.md](.github/pi/pr-review.prompt.md)
- [.github/workflows/backend-check.yml](.github/workflows/backend-check.yml)
- [.github/workflows/check-write-access.yml](.github/workflows/check-write-access.yml)
- [.github/workflows/claude-plan.yml](.github/workflows/claude-plan.yml)
- [.github/workflows/claude.yml](.github/workflows/claude.yml)
- [.github/workflows/codex-pr-review.yml](.github/workflows/codex-pr-review.yml)
- [.github/workflows/discord-notification.yml](.github/workflows/discord-notification.yml)
- [.github/workflows/frontend-check.yml](.github/workflows/frontend-check.yml)
- [.github/workflows/git-commands.yaml](.github/workflows/git-commands.yaml)
- [.github/workflows/pi-pr-review.yml](.github/workflows/pi-pr-review.yml)
- [.github/workflows/pr-ready-review.yml](.github/workflows/pr-ready-review.yml)
- [.github/workflows/pr-review-commands.yml](.github/workflows/pr-review-commands.yml)
- [.github/workflows/shareable-discord-notification.yml](.github/workflows/shareable-discord-notification.yml)
- [.github/workflows/weekly-pr-summary.yml](.github/workflows/weekly-pr-summary.yml)
- [AGENTS.md](AGENTS.md)
- [REVIEW.md](REVIEW.md)
- [backend/parsers/windmill-parser-wasm/src/lib.rs](backend/parsers/windmill-parser-wasm/src/lib.rs)
- [backend/tests/app_guest_execution_mode.rs](backend/tests/app_guest_execution_mode.rs)
- [backend/tests/bun_jobs.rs](backend/tests/bun_jobs.rs)
- [backend/tests/flow_engine_parity.rs](backend/tests/flow_engine_parity.rs)
- [backend/tests/job_payload.rs](backend/tests/job_payload.rs)
- [backend/tests/otel.rs](backend/tests/otel.rs)
- [backend/tests/python_jobs.rs](backend/tests/python_jobs.rs)
- [backend/windmill-common/src/otel_oss.rs](backend/windmill-common/src/otel_oss.rs)
- [backend/windmill-test-utils/src/lib.rs](backend/windmill-test-utils/src/lib.rs)
- [backend/windmill-types/src/flow_status.rs](backend/windmill-types/src/flow_status.rs)
- [backend/windmill-types/src/jobs.rs](backend/windmill-types/src/jobs.rs)
- [backend/windmill-worker/loader_builder.bun.js](backend/windmill-worker/loader_builder.bun.js)
- [backend/windmill-worker/src/resource_metrics.rs](backend/windmill-worker/src/resource_metrics.rs)
- [cli/src/commands/app/app_metadata.ts](cli/src/commands/app/app_metadata.ts)
- [cli/src/commands/dev/dev.ts](cli/src/commands/dev/dev.ts)
- [cli/src/commands/docs/docs.ts](cli/src/commands/docs/docs.ts)
- [cli/src/commands/flow/flow_metadata.ts](cli/src/commands/flow/flow_metadata.ts)
- [cli/src/commands/generate-metadata/generate-metadata.ts](cli/src/commands/generate-metadata/generate-metadata.ts)
- [cli/src/commands/job/job.ts](cli/src/commands/job/job.ts)
- [cli/src/utils/lock_dedup.ts](cli/src/utils/lock_dedup.ts)
- [cli/src/utils/metadata.ts](cli/src/utils/metadata.ts)
- [cli/src/utils/resource_folders.ts](cli/src/utils/resource_folders.ts)
- [cli/src/utils/utils.ts](cli/src/utils/utils.ts)
- [cli/src/utils/yaml.ts](cli/src/utils/yaml.ts)
- [cli/test.nu](cli/test.nu)
- [cli/test/app_dev_path_schema_fetch.test.ts](cli/test/app_dev_path_schema_fetch.test.ts)
- [cli/test/app_dev_wmill_dts_unit.test.ts](cli/test/app_dev_wmill_dts_unit.test.ts)
- [cli/test/case_insensitive_collisions_unit.test.ts](cli/test/case_insensitive_collisions_unit.test.ts)
- [cli/test/dev_server.test.ts](cli/test/dev_server.test.ts)
- [cli/test/headers_env_var.test.ts](cli/test/headers_env_var.test.ts)
- [cli/test/inline_scripts_failure_preprocessor_unit.test.ts](cli/test/inline_scripts_failure_preprocessor_unit.test.ts)
- [cli/test/job_commands.test.ts](cli/test/job_commands.test.ts)
- [cli/test/lock_dedup_unit.test.ts](cli/test/lock_dedup_unit.test.ts)
- [cli/test/mixed_case_paths.test.ts](cli/test/mixed_case_paths.test.ts)
- [cli/test/new_commands_helpers.ts](cli/test/new_commands_helpers.ts)
- [cli/test/preview.test.ts](cli/test/preview.test.ts)
- [cli/test/preview_path_unit.test.ts](cli/test/preview_path_unit.test.ts)
- [cli/test/raw_app_sync.test.ts](cli/test/raw_app_sync.test.ts)
- [cli/test/sync_pull_push.test.ts](cli/test/sync_pull_push.test.ts)
- [cli/test/test_fixtures.ts](cli/test/test_fixtures.ts)
- [cli/test/unified_generate_metadata.test.ts](cli/test/unified_generate_metadata.test.ts)
- [cli/test/utils_unit.test.ts](cli/test/utils_unit.test.ts)
- [cli/test/workspace_deps_filter.test.ts](cli/test/workspace_deps_filter.test.ts)
- [cli/test/yaml_inline_tag.test.ts](cli/test/yaml_inline_tag.test.ts)
- [frontend/src/lib/infer.ts](frontend/src/lib/infer.ts)

</details>



### Purpose and Scope
This page covers Windmill's multi-layered testing infrastructure, which spans the Rust backend cargo test suites, test utilities, the Bun-powered CLI test suite, frontend Svelte unit/E2E frameworks, and the containerized Docker integration harness (`integration_tests`) including specialized AI agent tests and local registry mocking via Verdaccio.

---

## 1. Backend Cargo Tests and Test Utilities

The Windmill backend relies on standard Cargo integration and unit test suites located in `backend/tests/` and helper libraries in `backend/windmill-test-utils/`. These tests validate core worker protocols, job execution lifecycles, language executors (Python, Bun/Deno, SQL), and multi-tenancy rules against real PostgreSQL instances or mocked execution stubs.

### Dedicated Worker Protocol and Language Tests
Language execution paths—such as the dedicated worker protocols for Python (`[backend/tests/python_jobs.rs:1-185]()`) and Bun/JavaScript (`[backend/tests/bun_jobs.rs]()`)—are exercised via integration tests that spawn language runtimes, communicate over stdin/stdout pipes using JSON-delimited protocol commands (`DedicatedWorkerResult::Start`, `Success`, `Error`), and verify process isolation and error handling.

The `windmill-test-utils` crate (`[backend/windmill-test-utils/src/lib.rs]()`) provides database initialization, mock payload generation, and test assertion helpers used across the backend test suite.

```mermaid
graph TD
    subcode["Backend Test Entities"]
    CargoTest["cargo test"] --> PythonTests["backend/tests/python_jobs.rs"]
    CargoTest --> BunTests["backend/tests/bun_jobs.rs"]
    PythonTests --> TestUtils["windmill-test-utils"]
    BunTests --> TestUtils
    TestUtils --> WorkerProtocol["windmill_worker::compute_py_codegen"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Backend Cargo testing architecture mapping test runner to language worker code entities.*

> **Sources:**
> - `[backend/tests/python_jobs.rs:1-185]()`
> - `[backend/tests/bun_jobs.rs]()`
> - `[backend/windmill-test-utils/src/lib.rs]()`

---

## 2. CLI Test Suite

The `wmill` CLI includes an extensive test suite written for the Bun test runner (`bun test`), located in the `cli/test/` directory. These tests cover sync push and pull operations, metadata generation, lockfile validation, resource folder mappings, and inline script preprocessing.

### Sync and Push/Pull Testing
Integration tests such as `[cli/test/sync_pull_push.test.ts:1-220]()` simulate complex local filesystems containing scripts, flows, apps, raw apps, and resources. They assert that synchronization commands correctly parse annotations, resolve `!inline` directives, and generate consistent hashes without hitting live server state unless integration modes are active.

```mermaid
graph TD
    subcode["CLI Test Execution"]
    BunRunner["bun test"] --> SyncTest["cli/test/sync_pull_push.test.ts"]
    BunRunner --> UnitUtilsTest["cli/test/utils_unit.test.ts"]
    SyncTest --> ResourceFolders["cli/src/utils/resource_folders.ts"]
    SyncTest --> MetadataGen["cli/src/utils/metadata.ts"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: CLI test suite execution routing from Bun test runner to validation modules.*

> **Sources:**
> - `[cli/test/sync_pull_push.test.ts:1-220]()`
> - `[cli/test/utils_unit.test.ts]()`
> - `[cli/src/utils/metadata.ts:1-199]()`

---

## 3. Frontend Vitest and End-to-End Testing Infrastructure

The frontend application (Svelte 5 / SvelteKit) utilizes Vitest for unit testing state stores, parsers, and inference utilities, alongside E2E setups. WASM parsers (such as `windmill-parser-wasm-ts`, `windmill-parser-wasm-py`, and regex parsers) are tested for schema inference correctness under `[frontend/src/lib/infer.ts:1-179]()`.

> **Sources:**
> - `[frontend/src/lib/infer.ts:1-179]()`
> - `[.github/workflows/frontend-check.yml]()`

---

## 4. Integration Tests Docker Harness, AI Agent Tests, and Verdaccio

End-to-end integration environments are orchestrated via Docker compose harnesses located in the `integration_tests/` directory. These environments stand up a fully configured Windmill server instance along with supporting microservices:

- **AI Agent Tests (`ai_agent_tests`):** Automated scenarios validating Windmill's AI copilot flows, model proxies, and agent execution steps against simulated prompts.
- **Verdaccio Registry:** A local private npm registry (`verdaccio`) container included in the test harness to test client library installation (`wmill` and client SDKs) offline during CI pipelines.

> **Sources:**
> - `[.github/workflows/backend-check.yml:1-139]()`
> - `[.github/workflows/git-commands.yaml:1-180]()`

---

# Page: CI/CD Workflows and Agent Automation

# CI/CD Workflows and Agent Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/local-review-codex/SKILL.md](.agents/skills/local-review-codex/SKILL.md)
- [.agents/skills/local-review-codex/run.sh](.agents/skills/local-review-codex/run.sh)
- [.claude/hooks/allow-fileops-in-tmp.sh](.claude/hooks/allow-fileops-in-tmp.sh)
- [.claude/hooks/format-backend.sh](.claude/hooks/format-backend.sh)
- [.claude/hooks/format-frontend.sh](.claude/hooks/format-frontend.sh)
- [.claude/hooks/guard-main-branch.sh](.claude/hooks/guard-main-branch.sh)
- [.claude/hooks/guard-rm-outside-tmp.sh](.claude/hooks/guard-rm-outside-tmp.sh)
- [.claude/hooks/lib-guarded-verb.sh](.claude/hooks/lib-guarded-verb.sh)
- [.claude/hooks/test-hooks.sh](.claude/hooks/test-hooks.sh)
- [.claude/review-prompt.md](.claude/review-prompt.md)
- [.claude/settings.json](.claude/settings.json)
- [.claude/skills/local-review-codex/SKILL.md](.claude/skills/local-review-codex/SKILL.md)
- [.claude/skills/local-review/SKILL.md](.claude/skills/local-review/SKILL.md)
- [.github/codex/pr-review.prompt.md](.github/codex/pr-review.prompt.md)
- [.github/pi/pr-review.prompt.md](.github/pi/pr-review.prompt.md)
- [.github/workflows/backend-check.yml](.github/workflows/backend-check.yml)
- [.github/workflows/check-write-access.yml](.github/workflows/check-write-access.yml)
- [.github/workflows/claude-plan.yml](.github/workflows/claude-plan.yml)
- [.github/workflows/claude.yml](.github/workflows/claude.yml)
- [.github/workflows/codex-pr-review.yml](.github/workflows/codex-pr-review.yml)
- [.github/workflows/discord-notification.yml](.github/workflows/discord-notification.yml)
- [.github/workflows/frontend-check.yml](.github/workflows/frontend-check.yml)
- [.github/workflows/git-commands.yaml](.github/workflows/git-commands.yaml)
- [.github/workflows/pi-pr-review.yml](.github/workflows/pi-pr-review.yml)
- [.github/workflows/pr-ready-review.yml](.github/workflows/pr-ready-review.yml)
- [.github/workflows/pr-review-commands.yml](.github/workflows/pr-review-commands.yml)
- [.github/workflows/shareable-discord-notification.yml](.github/workflows/shareable-discord-notification.yml)
- [.github/workflows/weekly-pr-summary.yml](.github/workflows/weekly-pr-summary.yml)
- [AGENTS.md](AGENTS.md)
- [README_WORKMUX_DEV.md](README_WORKMUX_DEV.md)
- [REVIEW.md](REVIEW.md)
- [backend/windmill-common/src/pipeline_advanced_oss.rs](backend/windmill-common/src/pipeline_advanced_oss.rs)
- [backend/windmill-common/tests/sqlx_begin_cancel_safe.rs](backend/windmill-common/tests/sqlx_begin_cancel_safe.rs)
- [cli/src/utils/lock_dedup.ts](cli/src/utils/lock_dedup.ts)
- [cli/test/lock_dedup_unit.test.ts](cli/test/lock_dedup_unit.test.ts)
- [cli/test/utils_unit.test.ts](cli/test/utils_unit.test.ts)
- [docs/enterprise.md](docs/enterprise.md)
- [docs/validation.md](docs/validation.md)
- [scripts/post-create.sh](scripts/post-create.sh)
- [scripts/pre-remove.sh](scripts/pre-remove.sh)
- [scripts/worktree-cleanup](scripts/worktree-cleanup)
- [scripts/worktree-env](scripts/worktree-env)
- [start-dev-db.sh](start-dev-db.sh)

</details>



## Purpose and Scope
This document details Windmill's continuous integration and continuous deployment (CI/CD) pipelines, automated validation checks, and AI-driven code review agents. It covers the GitHub Actions workflows responsible for backend compilation, frontend checks, database schema synchronization via SQLx, and enterprise code injection, alongside the local and remote agent automation architecture defined in `.claude/`, `.agents/`, and GitHub Action hooks.

---

## 1. GitHub Actions CI/CD Workflows

Windmill utilizes GitHub Actions for continuous integration checks, multi-variant compilation (Open Source vs. Enterprise), database maintenance, and automated notifications.

### Backend Validation Pipeline (`backend-check.yml`)
The backend compilation and checking workflow is triggered on pushes modifying backend paths or upon completion of version updates `[.github/workflows/backend-check.yml:1-11]()`. It defines four primary verification jobs executed on `ubicloud-standard-8` runners with `mold` and `clang` installed for accelerated linking:
- `check_oss`: Compiles the open-source surface using Rust toolchain `1.97.0` with `SQLX_OFFLINE=true` `[.github/workflows/backend-check.yml:13-31]()`.
- `check_oss_full`: Installs system dependencies (`libxml2-dev`, `libxmlsec1-dev`, `libkrb5-dev`, `libsasl2-dev`, `libcurl4-openssl-dev`) and runs `cargo check` with `--features all_sqlx_features` `[.github/workflows/backend-check.yml:32-54]()`.
- `check_ee`: Reads the enterprise commit hash from `./backend/ee-repo-ref.txt`, checks out `windmill-labs/windmill-ee-private`, and executes `./backend/substitute_ee_code.sh --copy --dir ./windmill-ee-private` before running cargo checks `[.github/workflows/backend-check.yml:55-89]()`.
- `check_ee_full`: Performs full enterprise compilation with `--features all_sqlx_features,private`, including cleanups for stale `v8` build cache artifacts in `target/$profile/` `[.github/workflows/backend-check.yml:90-140()()`.

### Git Commands and Maintenance Automation (`git-commands.yaml`)
Comment-triggered administrative actions (such as `/updatesqlx` and `/demo`) are managed by `[.github/workflows/git-commands.yaml:1-180]()`. 
- The `/updatesqlx` handler provisions a PostgreSQL 16 service container, checks out the PR branch and private EE repository, installs `sqlx-cli` version `0.8.5`, runs `sqlx migrate run`, executes `./update_sqlx.sh`, and commits updated metadata back to the PR branch `[.github/workflows/git-commands.yaml:18-149]()`.

```mermaid
title "Backend CI Verification and Enterprise Code Injection Flow"

flowchart TD
    subgraph "Trigger Space"
        Push["Push to backend/"]
        Comment["Issue Comment /updatesqlx"]
    end

    subgraph "Workflow Execution"
        BackendCheck[".github/workflows/backend-check.yml"]
        GitCommands[".github/workflows/git-commands.yaml"]
        
        SubEE["substitute_ee_code.sh"]
        SqlxCli["sqlx-cli v0.8.5"]
    end

    subgraph "Code Entity Space"
        OSS["cargo check --features all_sqlx_features"]
        EE["cargo check --features all_sqlx_features,private"]
        SqlxUpdate["backend/.sqlx Metadata Update"]
    end

    Push --> BackendCheck
    BackendCheck --> SubEE
    SubEE --> OSS
    SubEE --> EE
    
    Comment --> GitCommands
    GitCommands --> SqlxCli
    SqlxCli --> SqlxUpdate
```
*Sources: [.github/workflows/backend-check.yml:1-139](), [.github/workflows/git-commands.yaml:1-180]*

---

## 2. AI Review and Agent Automation Subsystem

Windmill integrates multi-model AI agents (Claude Code, OpenAI Codex, DeepSeek Pi) directly into the pull request review lifecycle via GitHub Actions and secure internal app tokens.

### Automated PR Reviewers (`claude.yml`, `codex-pr-review.yml`, `pi-pr-review.yml`)
- **Fast Claude (`claude.yml`)**: Triggered by `/ai` comments or pull request reviews. Validates user write access via `check-access` (`[.github/workflows/check-write-access.yml]()`), pulls private enterprise code if authorized, and invokes `anthropics/claude-code-action@v1` using `claude-opus-5-5` with SQLx offline settings `[.github/workflows/claude.yml:1-96]()`.
- **Codex Auto Review (`codex-pr-review.yml`)**: Automated review workflow evaluating PR diffs against codebase constraints, supporting both `OPENAI_API_KEY` and `CODEX_AUTH_JSON` authentication modes `[.github/workflows/codex-pr-review.yml:1-143]()`.
- **Pi Auto Review (`pi-pr-review.yml`)**: DeepSeek-powered review pipeline triggered on pull request synchronization and readiness events `[.github/workflows/pi-pr-review.yml:1-140]()`.

### Clean-Round Markers and Review Guards
To prevent redundant LLM invocations, review workflows inspect PR issue comments for author-generated review round completion markers (e.g., `✅ Review round clean @ $HEAD_SHA`) coupled with pre-marker non-blocking bot verdicts `[.github/workflows/pr-ready-review.yml:64-93](), [.github/workflows/codex-pr-review.yml:131-143]()`.

```mermaid
title "AI Agent Review and Access Control Architecture"

flowchart TD
    subgraph "Event Source"
        PR["Pull Request Event / Ready for Review"]
        Comment["Issue Comment (/ai, /plan)"]
    end

    subgraph "Security Layer"
        CheckAccess["check-access.yml (Internal App Token)"]
        MarkerCheck["Check Clean-Round Marker"]
    end

    subgraph "Agent Automation Execution"
        ClaudeAction["anthropics/claude-code-action@v1"]
        CodexAction["Codex Review Action"]
        PiAction["Pi Review Action"]
    end

    subgraph "Code Entity Space"
        SubEECode["substitute_ee_code.sh --copy"]
        SqlxOffline["SQLX_OFFLINE=true cargo check"]
    end

    PR --> MarkerCheck
    Comment --> CheckAccess
    CheckAccess --> ClaudeAction
    MarkerCheck -->|Skip if Clean| End([End Review])
    MarkerCheck -->|Run Review| ClaudeAction
    MarkerCheck -->|Run Review| CodexAction
    MarkerCheck -->|Run Review| PiAction
    
    ClaudeAction --> SubEECode
    SubEECode --> SqlxOffline
```
*Sources: [.github/workflows/claude.yml:1-96](), [.github/workflows/pr-ready-review.yml:1-156](), [.github/workflows/codex-pr-review.yml:1-143](), [.github/workflows/pi-pr-review.yml:1-140]*

---

## 3. Local Developer Tooling, Hooks, and Skill Definitions

Development conventions, review policies, and local agent execution environments are strictly governed through configuration files and hooks.

### Repository Guidance and Agent Instructions (`AGENTS.md`)
`AGENTS.md` outlines the fundamental developer workflow: Understand, Plan, Execute, and Validate (`[AGENTS.md:5-24]()`). It mandates specific documentation reading for Enterprise patterns (`[docs/enterprise.md]()`), validation instructions (`[docs/validation.md]()`), and code review adherence (`[REVIEW.md]()`). It also specifies that modifications to CLI commands require running `python system_prompts/generate.py` to regenerate auto-generated CLI guidance and TypeScript skills (`[AGENTS.md:64-65]()`).

### Claude Settings and Hook Enforcement (`.claude/settings.json`)
Local Claude Code interactions are governed by `.claude/settings.json`, which defines strict execution permissions, path denials for secrets (`.env`, `*.pem`, `*.key`), and tool use hooks (`[.claude/settings.json:1-150]()`):
- **PreToolUse Hooks**: Intercepts Bash commands to enforce workspace protection rules via `guard-main-branch.sh` and restricts file removal outside `/tmp` via `guard-rm-outside-tmp.sh` (`[.claude/settings.json:94-116]()`).
- **PostToolUse Hooks**: Automatically runs code formatters (`format-frontend.sh`, `format-backend.sh`) following `Edit` or `Write` tool executions (`[.claude/settings.json:117-133]()`).

```mermaid
title "Local Developer Agent Hook and Validation Pipeline"

flowchart TD
    subgraph "Agent Action Space"
        ToolUse["Claude Code / Agent Tool Execution (Edit/Write/Bash)"]
    end

    subgraph "PreToolUse Guards (.claude/settings.json)"
        GuardMain["guard-main-branch.sh"]
        GuardTmp["guard-rm-outside-tmp.sh"]
    end

    subgraph "PostToolUse Formatters"
        FormatFE["format-frontend.sh"]
        FormatBE["format-backend.sh"]
    end

    subgraph "Validation & Code Space"
        ValidationDoc["docs/validation.md checks"]
        GenerateScript["system_prompts/generate.py"]
    end

    ToolUse --> GuardMain
    ToolUse --> GuardTmp
    GuardMain --> Execution([Execute Command / Edit File])
    Execution --> FormatFE
    Execution --> FormatBE
    FormatFE --> ValidationDoc
    FormatBE --> GenerateScript
```
*Sources: [.claude/settings.json:1-150](), [AGENTS.md:1-66]()*

---

---

# Page: Language Server and Debugger Integration

# Language Server and Debugger Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/.sqlx/query-47f34b18306f043bdbd7dc74c3c83ac80b669a910eada527c2a75f5cbf7d830d.json](backend/.sqlx/query-47f34b18306f043bdbd7dc74c3c83ac80b669a910eada527c2a75f5cbf7d830d.json)
- [backend/THREAT_MODEL.md](backend/THREAT_MODEL.md)
- [backend/windmill-common/src/workspace_dependencies.rs](backend/windmill-common/src/workspace_dependencies.rs)
- [backend/windmill-worker/src/prepare_deps.rs](backend/windmill-worker/src/prepare_deps.rs)
- [backend/windmill-worker/src/python_versions.rs](backend/windmill-worker/src/python_versions.rs)
- [debugger/Dockerfile](debugger/Dockerfile)
- [debugger/README.md](debugger/README.md)
- [debugger/dap_debug_service.ts](debugger/dap_debug_service.ts)
- [debugger/dap_websocket_server.py](debugger/dap_websocket_server.py)
- [debugger/dap_websocket_server_bun.ts](debugger/dap_websocket_server_bun.ts)
- [debugger/nsjail.debug.config.proto](debugger/nsjail.debug.config.proto)
- [debugger/test_dap_server.py](debugger/test_dap_server.py)
- [debugger/test_debug_service.ts](debugger/test_debug_service.ts)
- [docker/DockerfileExtra](docker/DockerfileExtra)
- [docker/entrypoint-extra.sh](docker/entrypoint-extra.sh)
- [docker/test_windmill_extra.ts](docker/test_windmill_extra.ts)
- [frontend/bundle_graphql_worker.sh](frontend/bundle_graphql_worker.sh)
- [frontend/src/lib/assets/tokens/githubDark.json](frontend/src/lib/assets/tokens/githubDark.json)
- [frontend/src/lib/components/DependenciesDeploymentWarning.svelte](frontend/src/lib/components/DependenciesDeploymentWarning.svelte)
- [frontend/src/lib/components/Dev.svelte](frontend/src/lib/components/Dev.svelte)
- [frontend/src/lib/components/DiffEditor.svelte](frontend/src/lib/components/DiffEditor.svelte)
- [frontend/src/lib/components/Editor.svelte](frontend/src/lib/components/Editor.svelte)
- [frontend/src/lib/components/EditorTheme.svelte](frontend/src/lib/components/EditorTheme.svelte)
- [frontend/src/lib/components/FlowBuilder.svelte](frontend/src/lib/components/FlowBuilder.svelte)
- [frontend/src/lib/components/GraphqlSchemaViewer.svelte](frontend/src/lib/components/GraphqlSchemaViewer.svelte)
- [frontend/src/lib/components/ScriptBuilder.svelte](frontend/src/lib/components/ScriptBuilder.svelte)
- [frontend/src/lib/components/ScriptEditor.svelte](frontend/src/lib/components/ScriptEditor.svelte)
- [frontend/src/lib/components/SimpleEditor.svelte](frontend/src/lib/components/SimpleEditor.svelte)
- [frontend/src/lib/components/TemplateEditor.svelte](frontend/src/lib/components/TemplateEditor.svelte)
- [frontend/src/lib/components/WorkspaceDependenciesEditor.svelte](frontend/src/lib/components/WorkspaceDependenciesEditor.svelte)
- [frontend/src/lib/components/apps/editor/AppEditorHeader.svelte](frontend/src/lib/components/apps/editor/AppEditorHeader.svelte)
- [frontend/src/lib/components/copilot/AIFormAssistant.svelte](frontend/src/lib/components/copilot/AIFormAssistant.svelte)
- [frontend/src/lib/components/copilot/AIFormSettings.svelte](frontend/src/lib/components/copilot/AIFormSettings.svelte)
- [frontend/src/lib/components/debug/dapClient.ts](frontend/src/lib/components/debug/dapClient.ts)
- [frontend/src/lib/components/flows/FlowEditor.svelte](frontend/src/lib/components/flows/FlowEditor.svelte)
- [frontend/src/lib/components/flows/content/FlowEditorPanel.svelte](frontend/src/lib/components/flows/content/FlowEditorPanel.svelte)
- [frontend/src/lib/components/flows/content/FlowModuleComponent.svelte](frontend/src/lib/components/flows/content/FlowModuleComponent.svelte)
- [frontend/src/lib/components/flows/content/FlowModuleWrapper.svelte](frontend/src/lib/components/flows/content/FlowModuleWrapper.svelte)
- [frontend/src/lib/components/flows/content/FlowSettings.svelte](frontend/src/lib/components/flows/content/FlowSettings.svelte)
- [frontend/src/lib/components/flows/types.ts](frontend/src/lib/components/flows/types.ts)
- [frontend/src/lib/components/raw_apps/RawAppEditorHeader.svelte](frontend/src/lib/components/raw_apps/RawAppEditorHeader.svelte)
- [frontend/src/lib/components/vscode.ts](frontend/src/lib/components/vscode.ts)
- [frontend/src/lib/components/workspaceSettings/WorkspaceDependenciesSettings.svelte](frontend/src/lib/components/workspaceSettings/WorkspaceDependenciesSettings.svelte)
- [frontend/src/lib/darkModeVariant.ts](frontend/src/lib/darkModeVariant.ts)
- [frontend/src/lib/editorUtils.ts](frontend/src/lib/editorUtils.ts)
- [frontend/src/lib/monaco_workers/graphql.worker.bundle.js](frontend/src/lib/monaco_workers/graphql.worker.bundle.js)
- [lsp/pyls_launcher.py](lsp/pyls_launcher.py)
- [multiplayer/package-lock.json](multiplayer/package-lock.json)

</details>



This document covers the Language Server Protocol (LSP) and Debug Adapter Protocol (DAP) integration in Windmill. This subsystem provides code intelligence features (syntax highlighting, autocompletion, error checking, diagnostics) via the `lsp/` service architecture, and interactive debugging capabilities via the DAP service combined with `nsjail` debug configurations.

For related details, see [Script and Flow Builders](#4.1), [App Editor](#4.2), and [Language Executors](#3.2).

## Architecture Overview

Windmill provides two developer tool integrations:

1. **LSP Service (`lsp/`)**: A standalone container running WebSocket endpoints for multiple language servers (Pyright, Ruff, Deno, Go, diagnostic-languageserver) [lsp/pyls_launcher.py:1-116]().
2. **DAP Debugging Service (`debugger/`)**: A debug server architecture that executes scripts under `nsjail` isolation and communicates via the Debug Adapter Protocol [debugger/dap_debug_service.ts:1-100](), [debugger/nsjail.debug.config.proto:1-50]().

**LSP and DAP Service Architecture**

```mermaid
graph TB
    subgraph Frontend["Frontend Editors"]
        Editor["Editor.svelte<br/>(Monaco)"]
        ScriptBuilder["ScriptBuilder.svelte"]
        FlowModule["FlowModuleComponent.svelte"]
    end
    
    subgraph LSP["LSP Container (Port 3001)"]
        Launcher["pyls_launcher.py"]
        
        PyrightWS["PyrightLS<br/>/ws/pyright"]
        RuffWS["RuffLS<br/>/ws/ruff"]
        DiagnosticWS["DiagnosticLS<br/>/ws/diagnostic"]
        DenoWS["DenoLS<br/>/ws/deno"]
        GoWS["GoLS<br/>/ws/go"]
    end
    
    subgraph DAP["DAP Debug Service"]
        DapServer["dap_debug_service.ts"]
        Nsjail["nsjail.debug.config.proto"]
    end
    
    Editor -->|"new WebSocket()"| PyrightWS
    Editor -->|"new WebSocket()"| RuffWS
    Editor -->|"new WebSocket()"| DenoWS
    Editor -->|"new WebSocket()"| GoWS
    
    ScriptBuilder -->|"getDAPClient()"| DapServer
    FlowModule -->|"getDAPClient()"| DapServer
    
    PyrightWS --> Launcher
    DapServer --> Nsjail
```

Sources: [lsp/pyls_launcher.py:1-116](), [debugger/dap_debug_service.ts:1-50](), [debugger/nsjail.debug.config.proto:1-40](), [frontend/src/lib/components/Editor.svelte:832-1044]()

## LSP Service Architecture

The LSP service is structured around Python-based WebSocket handlers (`lsp/pyls_launcher.py`) that manage subprocesses for each language server.

### Language Server WebSocket Handlers

Each language server maps to a dedicated handler class inheriting from `LanguageServerWebSocketHandler`:

| Handler Class | Language Server | WebSocket Endpoint | Process Command |
|---------------|-----------------|-------------------|-----------------|
| `PyrightLS` | Pyright | `/ws/pyright` | `pipenv run pyright-langserver --stdio` [lsp/pyls_launcher.py:30-40]() |
| `RuffLS` | Ruff | `/ws/ruff` | `ruff-lsp` [lsp/pyls_launcher.py:42-50]() |
| `DiagnosticLS` | Generic Diagnostics | `/ws/diagnostic` | `diagnostic-languageserver --stdio --log-level 4` [lsp/pyls_launcher.py:52-62]() |
| `DenoLS` | Deno TypeScript/JavaScript | `/ws/deno` | `deno lsp` [lsp/pyls_launcher.py:64-72]() |
| `GoLS` | Go Language Server | `/ws/go` | `gopls serve` [lsp/pyls_launcher.py:74-82]() |

**LSP Code Entity Mapping**

```mermaid
classDiagram
    class LanguageServerWebSocketHandler {
        +writer: JsonRpcStreamWriter
        +proc: Subprocess
        +open()
        +on_message(message)
        +on_close()
    }
    
    class PyrightLS {
        +procargs: list
    }
    
    class RuffLS {
        +procargs: list
    }
    
    class DenoLS {
        +procargs: list
    }
    
    class GoLS {
        +procargs: list
    }
    
    LanguageServerWebSocketHandler <|-- PyrightLS
    LanguageServerWebSocketHandler <|-- RuffLS
    LanguageServerWebSocketHandler <|-- DenoLS
    LanguageServerWebSocketHandler <|-- GoLS
```

Sources: [lsp/pyls_launcher.py:19-88]()

### WebSocket Communication Flow

```mermaid
sequenceDiagram
    participant Frontend as "Editor.svelte"
    participant Handler as "LanguageServerWebSocketHandler"
    participant LS as "Language Server Subprocess"
    
    Frontend->>Handler: WebSocket Connect (/ws/pyright)
    Handler->>LS: Spawn process with stdin/stdout pipes
    loop Message Exchange
        Frontend->>Handler: JSON-RPC Request
        Handler->>LS: Write to stdin
        LS->>Handler: Output on stdout
        Handler->>Frontend: Forward JSON-RPC Response via WebSocket
    end
    Frontend->>Handler: WebSocket Close
    Handler->>LS: Terminate process
```

Sources: [lsp/pyls_launcher.py:27-73]()

## Debugger and DAP Service Architecture

Windmill includes a Debug Adapter Protocol (DAP) service located in `debugger/` that handles interactive debugging sessions for scripts running inside sandboxed environments.

### DAP Service Components

- `dap_debug_service.ts`: Implements the core TypeScript/Bun service handling DAP connection multiplexing and websocket message routing [debugger/dap_debug_service.ts:1-80]().
- `dap_websocket_server_bun.ts`: Provides the Bun WebSocket server entrypoint for debugging sessions [debugger/dap_websocket_server_bun.ts:1-50]().
- `dap_websocket_server.py`: Python equivalent DAP server implementation [debugger/dap_websocket_server.py:1-60]().
- `dapClient.ts`: Frontend client managing the DAP protocol state in Monaco editors [frontend/src/lib/components/debug/dapClient.ts:1-60]().

**DAP Service Entity Mapping**

```mermaid
classDiagram
    class DapDebugService {
        +startSession()
        +handleMessage()
        +terminate()
    }
    
    class DapClient {
        +connect()
        +sendBreakpoint()
        +stepOver()
        +inspectVariables()
    }
    
    class NsjailDebugConfig {
        +isolation: strict
        +mounts: list
        +rlimits: list
    }
    
    DapClient --> DapDebugService : "WebSocket /ws_mp/dap"
    DapDebugService --> NsjailDebugConfig : "Spawns sandboxed debuggee"
```

Sources: [debugger/dap_debug_service.ts:1-90](), [frontend/src/lib/components/debug/dapClient.ts:1-50](), [debugger/nsjail.debug.config.proto:1-45]()

### Nsjail Debug Configuration

To ensure secure execution during debugging sessions, Windmill wraps debuggee processes using `nsjail` with a dedicated protocol buffer configuration file (`debugger/nsjail.debug.config.proto`) [debugger/nsjail.debug.config.proto:1-50]().

Key characteristics of the debug container configuration:
- **Isolation Boundaries**: Restricts network access, enforces namespace isolation (PID, mount, IPC, net, uts, user), and sets strict resource limits (`rlimits`).
- **Filesystem Mounts**: Mounts only required runtime binaries and temporary execution workspaces while blocking host system access.
- **Debug Port Forwarding**: Exposes specific local loopback sockets for DAP communication between the debug adapter and the sandboxed target process.

Sources: [debugger/nsjail.debug.config.proto:1-50](), [debugger/dap_debug_service.ts:20-75]()

Sources: [lsp/pyls_launcher.py:1-116](), [debugger/dap_debug_service.ts:1-100](), [debugger/nsjail.debug.config.proto:1-50](), [frontend/src/lib/components/debug/dapClient.ts:1-60]()

---

# Page: Benchmarking and Ephemeral Environments

# Benchmarking and Ephemeral Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/benchmark.yml](.github/workflows/benchmark.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [backend/Cargo.lock](backend/Cargo.lock)
- [backend/Cargo.toml](backend/Cargo.toml)
- [backend/windmill-api/openapi.yaml](backend/windmill-api/openapi.yaml)
- [benchmarks/Dockerfile](benchmarks/Dockerfile)
- [benchmarks/README.md](benchmarks/README.md)
- [benchmarks/benchmark_graphs.ts](benchmarks/benchmark_graphs.ts)
- [benchmarks/benchmark_oneoff.ts](benchmarks/benchmark_oneoff.ts)
- [benchmarks/benchmark_suite.ts](benchmarks/benchmark_suite.ts)
- [benchmarks/graphs_config.json](benchmarks/graphs_config.json)
- [benchmarks/lib.ts](benchmarks/lib.ts)
- [benchmarks/main.ts](benchmarks/main.ts)
- [benchmarks/suite_config.json](benchmarks/suite_config.json)
- [benchmarks/suite_dedicated.json](benchmarks/suite_dedicated.json)
- [benchmarks/suite_wac.json](benchmarks/suite_wac.json)
- [benchmarks/worker.ts](benchmarks/worker.ts)
- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [lsp/Pipfile](lsp/Pipfile)
- [openflow.openapi.yaml](openflow.openapi.yaml)
- [python-client/wmill/pyproject.toml](python-client/wmill/pyproject.toml)
- [typescript-client/package.json](typescript-client/package.json)
- [version.txt](version.txt)

</details>



## Purpose and Scope

The benchmarking and ephemeral environment subsystems provide automated performance regression testing, benchmark suites across language runtimes and orchestration models (including WAC v2 workflows), and CI verification pipelines. This documentation covers the benchmarking utilities (`benchmarks/lib.ts`), suite orchestration (`benchmarks/benchmark_suite.ts`), and the GitHub Actions benchmark workflow (`.github/workflows/benchmark.yml`).

For details on the job execution pipeline being measured, see [Job Execution Pipeline](#3.1). For language-specific runtimes, see [Language Executors](#3.2).

**Sources:** [benchmarks/lib.ts:1-282](), [.github/workflows/benchmark.yml:1-50]()

---

## Benchmarking Utilities and Library (`benchmarks/lib.ts`)

The benchmarking library provides Deno-based helper functions to authenticate, create benchmark scripts and flows, verify deployments, and check dedicated workers.

```mermaid
graph TB
    subgraph "Natural Language Space: Benchmarking Initialization"
        A["User Login Session"] --> B["Create Script/Flow Artifact"]
        B --> C["Verify Deployment & Workers"]
    end

    subgraph "Code Entity Space: benchmarks/lib.ts"
        D["login()<br/>UserService.login"] --> E["createBenchScript()<br/>ScriptService.createScript"]
        E --> F["waitForDeployment()<br/>getScriptDeploymentStatus"]
        F --> G["waitForDedicatedWorker()<br/>runWaitResultScriptByPath"]
    end

    A -.-> D
    B -.-> E
    C -.-> F
    C -.-> G

    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
    style G fill:none
```

### Authentication and Script Creation

The `login()` function wraps `windmill.UserService.login()` to acquire an authentication token [benchmarks/lib.ts:7-14](). The `createBenchScript()` function checks for existing scripts at `f/benchmarks/{scriptPattern}`, deletes them if present using `ScriptService.deleteScriptByPath()`, and creates new benchmark scripts across runtimes like Python, Go, Bash, Bun, Deno, and NativeTS [benchmarks/lib.ts:50-120]().

**Sources:** [benchmarks/lib.ts:7-14](), [benchmarks/lib.ts:50-120]()

### Deployment and Worker Verification

The `waitForDeployment()` function polls `ScriptService.getScriptDeploymentStatus()` every 500ms up to 20 attempts until the deployment lock is non-null [benchmarks/lib.ts:16-32](). For dedicated worker patterns, `waitForDedicatedWorker()` executes the script and races it against a 15-second timeout [benchmarks/lib.ts:34-48]().

```mermaid
sequenceDiagram
    participant TS as "createBenchScript"
    participant WD as "waitForDeployment"
    participant API as "ScriptService"
    
    TS->>API: "createScript(workspace, requestBody)"
    API-->>TS: "hash"
    TS->>WD: "waitForDeployment(workspace, hash)"
    loop Poll up to 20 tries
        WD->>API: "getScriptDeploymentStatus(workspace, hash)"
        API-->>WD: "{ lock: null | LockfileContent }"
    end
    WD-->>TS: "Deployment Complete"
```

**Sources:** [benchmarks/lib.ts:16-48](), [benchmarks/lib.ts:121-129]()

---

## Benchmark Suites and WAC v2 Patterns

The benchmarking suite includes predefined WAC v2 workflow patterns (`wac_seq_2`, `wac_par_2`, `wac_seq_3`, `wac_inline_2`) defined in `benchmarks/lib.ts` [benchmarks/lib.ts:131-175](). These scripts use `windmill-client` task and workflow decorators to test sequential and parallel task execution overhead.

| WAC Pattern | Description | Steps per Workflow | Sources |
|-------------|-------------|--------------------|---------|
| `wac_seq_2` | Sequential execution of 2 tasks | 2 | [benchmarks/lib.ts:133-142]() |
| `wac_par_2` | Parallel execution (`Promise.all`) of 2 tasks | 2 | [benchmarks/lib.ts:144-152]() |
| `wac_seq_3` | Sequential execution of 3 tasks | 3 | [benchmarks/lib.ts:154-165]() |
| `wac_inline_2` | Inline workflow steps (no child jobs) | 0 | [benchmarks/lib.ts:167-175]() |

**Sources:** [benchmarks/lib.ts:131-190]()

---

## Benchmark CI Workflow (`.github/workflows/benchmark.yml`)

Automated benchmarking runs in CI via GitHub Actions to track performance metrics across commits and pull requests.

```mermaid
graph TB
    subgraph "Natural Language Space: CI Pipeline Trigger"
        H["Workflow Dispatch / PR Merge"] --> I["Build Benchmarking Container"]
        I --> J["Execute Benchmark Suite"]
        J --> K["Publish Performance Report"]
    end

    subgraph "Code Entity Space: .github/workflows/benchmark.yml"
        L["workflow_dispatch"] --> M["docker build<br/>benchmarks/Dockerfile"]
        M --> N["deno run<br/>benchmarks/benchmark_suite.ts"]
        N --> O["Upload Artifacts"]
    end

    H -.-> L
    I -.-> M
    J -.-> N
    K -.-> O

    style H fill:none
    style I fill:none
    style J fill:none
    style K fill:none
    style L fill:none
    style M fill:none
    style N fill:none
    style O fill:none
```

The workflow provisions a test database instance, compiles the benchmark suite, executes load and latency tests against the Windmill API and workers, and uploads performance artifacts for analysis.

**Sources:** [.github/workflows/benchmark.yml:1-50]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [backend/.sqlx/query-adbe6ce27d46ba0d2d3ce87d875f60c179e5bccc54a36c8d5dcf04fd84445309.json](backend/.sqlx/query-adbe6ce27d46ba0d2d3ce87d875f60c179e5bccc54a36c8d5dcf04fd84445309.json)
- [backend/Cargo.lock](backend/Cargo.lock)
- [backend/Cargo.toml](backend/Cargo.toml)
- [backend/ee-repo-ref.txt](backend/ee-repo-ref.txt)
- [backend/parsers/windmill-parser-yaml/src/lib.rs](backend/parsers/windmill-parser-yaml/src/lib.rs)
- [backend/src/main.rs](backend/src/main.rs)
- [backend/src/monitor.rs](backend/src/monitor.rs)
- [backend/tests/instance_config.rs](backend/tests/instance_config.rs)
- [backend/tests/protection_rules.rs](backend/tests/protection_rules.rs)
- [backend/tests/worker.rs](backend/tests/worker.rs)
- [backend/windmill-api-settings/src/lib.rs](backend/windmill-api-settings/src/lib.rs)
- [backend/windmill-api-workspaces/src/workspaces.rs](backend/windmill-api-workspaces/src/workspaces.rs)
- [backend/windmill-api-workspaces/src/workspaces_extra.rs](backend/windmill-api-workspaces/src/workspaces_extra.rs)
- [backend/windmill-api/Cargo.toml](backend/windmill-api/Cargo.toml)
- [backend/windmill-api/openapi.yaml](backend/windmill-api/openapi.yaml)
- [backend/windmill-api/src/apps.rs](backend/windmill-api/src/apps.rs)
- [backend/windmill-api/src/embeddings.rs](backend/windmill-api/src/embeddings.rs)
- [backend/windmill-api/src/flows.rs](backend/windmill-api/src/flows.rs)
- [backend/windmill-api/src/jobs.rs](backend/windmill-api/src/jobs.rs)
- [backend/windmill-api/src/lib.rs](backend/windmill-api/src/lib.rs)
- [backend/windmill-api/src/scripts.rs](backend/windmill-api/src/scripts.rs)
- [backend/windmill-api/src/workspaces.rs](backend/windmill-api/src/workspaces.rs)
- [backend/windmill-common/Cargo.toml](backend/windmill-common/Cargo.toml)
- [backend/windmill-common/src/flows.rs](backend/windmill-common/src/flows.rs)
- [backend/windmill-common/src/global_settings.rs](backend/windmill-common/src/global_settings.rs)
- [backend/windmill-common/src/instance_config.rs](backend/windmill-common/src/instance_config.rs)
- [backend/windmill-common/src/jobs.rs](backend/windmill-common/src/jobs.rs)
- [backend/windmill-common/src/lib.rs](backend/windmill-common/src/lib.rs)
- [backend/windmill-common/src/scripts.rs](backend/windmill-common/src/scripts.rs)
- [backend/windmill-common/src/utils.rs](backend/windmill-common/src/utils.rs)
- [backend/windmill-common/src/worker.rs](backend/windmill-common/src/worker.rs)
- [backend/windmill-common/src/workspaces.rs](backend/windmill-common/src/workspaces.rs)
- [backend/windmill-git-sync/src/git_sync_oss.rs](backend/windmill-git-sync/src/git_sync_oss.rs)
- [backend/windmill-git-sync/src/lib.rs](backend/windmill-git-sync/src/lib.rs)
- [backend/windmill-queue/src/jobs.rs](backend/windmill-queue/src/jobs.rs)
- [backend/windmill-queue/src/tags.rs](backend/windmill-queue/src/tags.rs)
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
- [cli/src/main.ts](cli/src/main.ts)
- [docs/fork-object-storage.md](docs/fork-object-storage.md)
- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [frontend/src/lib/components/ChannelSelector.svelte](frontend/src/lib/components/ChannelSelector.svelte)
- [frontend/src/lib/components/ConnectionSection.svelte](frontend/src/lib/components/ConnectionSection.svelte)
- [frontend/src/lib/components/DevWorkspaceSetting.svelte](frontend/src/lib/components/DevWorkspaceSetting.svelte)
- [frontend/src/lib/components/ErrorOrRecoveryHandler.svelte](frontend/src/lib/components/ErrorOrRecoveryHandler.svelte)
- [frontend/src/lib/components/InstanceSetting.svelte](frontend/src/lib/components/InstanceSetting.svelte)
- [frontend/src/lib/components/InstanceSettings.svelte](frontend/src/lib/components/InstanceSettings.svelte)
- [frontend/src/lib/components/TeamSelector.svelte](frontend/src/lib/components/TeamSelector.svelte)
- [frontend/src/lib/components/instanceSettings.ts](frontend/src/lib/components/instanceSettings.ts)
- [frontend/src/lib/components/workspaceSettings/CreateWorkspaceInner.svelte](frontend/src/lib/components/workspaceSettings/CreateWorkspaceInner.svelte)
- [frontend/src/lib/components/workspaceSettings/ForkDatatableSection.svelte](frontend/src/lib/components/workspaceSettings/ForkDatatableSection.svelte)
- [frontend/src/lib/components/workspaceSettings/ForkDucklakeSection.svelte](frontend/src/lib/components/workspaceSettings/ForkDucklakeSection.svelte)
- [frontend/src/lib/components/workspaceSettings/ForkStorageSection.svelte](frontend/src/lib/components/workspaceSettings/ForkStorageSection.svelte)
- [frontend/src/lib/components/workspaceSettings/RulesetEditor.svelte](frontend/src/lib/components/workspaceSettings/RulesetEditor.svelte)
- [frontend/src/lib/components/workspaceSettings/WorkspaceRulesets.svelte](frontend/src/lib/components/workspaceSettings/WorkspaceRulesets.svelte)
- [frontend/src/lib/hub.ts](frontend/src/lib/hub.ts)
- [frontend/src/lib/hubPaths.json](frontend/src/lib/hubPaths.json)
- [frontend/src/lib/workspaceProtectionRules.svelte.ts](frontend/src/lib/workspaceProtectionRules.svelte.ts)
- [frontend/src/routes/(root)/(logged)/workspace_settings/+page.svelte](frontend/src/routes/(root)/(logged)/workspace_settings/+page.svelte)
- [lsp/Pipfile](lsp/Pipfile)
- [openflow.openapi.yaml](openflow.openapi.yaml)
- [python-client/wmill/pyproject.toml](python-client/wmill/pyproject.toml)
- [typescript-client/package.json](typescript-client/package.json)
- [version.txt](version.txt)

</details>



## Purpose and Scope
This page defines codebase-specific terms, architectural jargon, abbreviations, and domain concepts utilized across the Windmill backend crates, frontend SvelteKit application, and SDK client libraries. Each entry connects high-level conceptual terms to their underlying Rust structs, API definitions, and implementation files.

---

## 1. Core Engine & Job Processing Terms

### OpenFlow
The core workflow specification format native to Windmill. It defines a graph of sequential, branching, or looping modules with inputs, outputs, environment variables, and execution control semantics.
- **Code Entities**: Defined via OpenAPI schema at `[openflow.openapi.yaml:23-47]()` and parsed in Rust workflow routers.

### FlowModule
An individual step within an OpenFlow workflow. A module can represent a script execution, a subflow, a parallel loop (`for`), a conditional branch (`branch`), or an error handler (`failure_module`).
- **Code Entities**: Represented in workflow execution engines and mapped in backend queue handlers `[backend/windmill-worker/src/worker_flow.rs:1-50]()`.

### JobPayload
The complete data payload passed when queueing or executing a job. It encapsulates script content or path, arguments, environment bindings, timeout configurations, and resource references.
- **Code Entities**: Defined across worker payload structures in `[backend/windmill-common/src/utils.rs:1-60]()`.

### MiniPulledJob
A lightweight, high-performance database projection of a queued job pulled by workers from the PostgreSQL queue table. It contains only the metadata required to lock, claim, and fetch the full `JobPayload`.
- **Code Entities**: Defined in queue worker polling loops `[backend/windmill-queue/src/jobs.rs:1-50]()`.

### Worker Tags
A label-based routing mechanism used to match jobs to specific worker pools. Workers register with a set of tags (e.g., `gpu`, `secure`, `python3`), and jobs request execution on specific tags.
- **Code Entities**: Worker registration and tag filtering logic in `[backend/windmill-common/src/worker.rs:1-40]()` and `[backend/windmill-worker/src/worker.rs:1-50]()`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["MiniPulledJob Queue Poll"]
        B["Worker Tags Matching"]
        C["JobPayload Execution"]
    end
    subgraph "Code Entity Space"
        D["backend/windmill-queue/src/jobs.rs"]
        E["backend/windmill-common/src/worker.rs"]
        F["backend/windmill-worker/src/worker.rs"]
    end
    A --> D
    B --> E
    C --> F
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
```
*Diagram 1: Natural Language to Code Entity mapping for Job Queueing.*
Sources: `[backend/windmill-queue/src/jobs.rs:1-50]`, `[backend/windmill-common/src/worker.rs:1-40]`, `[backend/windmill-worker/src/worker.rs:1-50]()`

---

## 2. Execution Security & Sandboxing

### nsjail
A lightweight process isolation tool utilizing Linux namespaces, cgroups, and seccomp filters. Windmill uses `nsjail` to securely sandbox script execution across multiple languages (Python, Bash, Node/Bun, Go, Rust, etc.) to prevent host compromise and control network/filesystem boundaries.
- **Code Entities**: Configured and invoked via language-specific executors in `[backend/windmill-worker/src/python_executor.rs:1-40]()`, `[backend/windmill-worker/src/bun_executor.rs:1-40]`, and `[backend/windmill-worker/src/common.rs:1-50]()`.

Sources: `[backend/windmill-worker/src/python_executor.rs:1-40]`, `[backend/windmill-worker/src/bun_executor.rs:1-40]`, `[backend/windmill-worker/src/common.rs:1-50]()`

---

## 3. Data Layer & Storage

### Ducklake
Windmill's embedded and distributed analytical storage layer combining DuckDB execution engines with Parquet files stored in object storage (S3 / compatible stores). It enables high-performance querying over large job result sets and datatables.
- **Code Entities**: Integrated via storage indexing and query modules in `[backend/Cargo.toml:47-60]()`.

### Datatable
A relational table abstraction built on top of Ducklake and Parquet storage, allowing users to define schema-bound tabular data sources managed via Windmill's database studio and API.
- **Code Entities**: Managed via workspace datatable services in backend API crates.

### Assets / Pipelines
Declarative data transformation pipelines and asset graphs that track dependencies between scripts, tables, and materialized Ducklake views.
- **Code Entities**: Asset graph resolution logic in `[backend/windmill-api/src/workspaces.rs:1-50]()` and associated backend API endpoints.

Sources: `[backend/Cargo.toml:47-60]`, `[backend/windmill-api/src/workspaces.rs:1-50]()`

---

## 4. Workspace Governance & Multi-Tenancy

### Protection Rules
Workspace-level governance rules enforced by the backend to restrict actions such as unisolated forks, exporting sensitive variables, or executing unverified script modifications.
- **Code Entities**: Evaluated in workspace security checks `[backend/windmill-api-workspaces/src/workspaces.rs:1-50]()` and changelog features `[CHANGELOG.md:48-52]()`.

### Fork Lineage
The tracked provenance graph of workspace forks. When a workspace is branched or forked, lineage metadata tracks parent-child relationships for synchronization and merging.
- **Code Entities**: Handled in workspace persistence and sync handlers `[backend/windmill-git-sync/src/lib.rs]()` (workspace workspace isolation models).

### Dev Workspace
A transient or dedicated workspace configured for developers to test scripts, flows, and apps interactively before promoting changes to staging or production workspaces.
- **Code Entities**: Routing and worker allocation for dev workspaces handled in `[backend/windmill-worker/src/worker.rs]()` and `[CHANGELOG.md:66-67]()`.

Sources: `[backend/windmill-api-workspaces/src/workspaces.rs:1-50]`, `[CHANGELOG.md:48-67]()`

---

## 5. Developer Tools & SDKs

### wmill
The official TypeScript (`windmill-client`) and Python (`wmill`) client SDK libraries used inside Windmill scripts to fetch variables, resources, state, and invoke other flows/scripts.
- **Code Entities**: Package definitions in `[typescript-client/package.json:1-44]()` and `[python-client/wmill/pyproject.toml:1-25]()`.

### WAC (Windmill As Code)
A paradigm allowing developers to write workflows and tasks directly in native programming languages (like TypeScript or Python) using helper functions (e.g., `workflow()`, `task()`), which are then compiled into OpenFlow definitions.
- **Code Entities**: Benchmark scripts and WAC execution patterns defined in `[benchmarks/lib.ts:131-190]()`.

### MCP (Model Context Protocol)
An integration layer that exposes Windmill scripts, flows, and tools as standardized MCP endpoints, allowing external AI assistants (like Claude Desktop) to discover and execute workspace assets.
- **Code Entities**: Crate organization in `[backend/Cargo.toml:55]()` (`windmill-mcp`) and OpenAPI tool declarations `[backend/windmill-api/openapi.yaml:130-145]()`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Windmill As Code WAC Compilation"]
        B["Model Context Protocol MCP Tool Exposure"]
        C["SDK Client wmill Operations"]
    end
    subgraph "Code Entity Space"
        D["benchmarks/lib.ts"]
        E["backend/windmill-mcp/"]
        F["typescript-client/ and python-client/wmill"]
    end
    A --> D
    B --> E
    C --> F

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
```
*Diagram 2: Natural Language to Code Entity mapping for Developer Tooling & SDKs.*
Sources: `[benchmarks/lib.ts:131-190]`, `[backend/Cargo.toml:55]`, `[typescript-client/package.json:1-45]`, `[python-client/wmill/pyproject.toml:1-25]`

---

## 6. AI & Copilot

### Autonomy Mode
An execution setting for AI agents and chat assistants that permits them to execute tools, scripts, or flow steps automatically without requiring manual user approval for each step.
- **Code Entities**: Controlled via chat manager and agent execution state configurations.

### Compaction
A conversation history reduction technique employed in LLM chat contexts to summarize or prune older message turns, preventing token context overflow during long-running assistant sessions.
- **Code Entities**: Implemented in frontend chat state managers and backend AI proxy modules.

Sources: `[backend/windmill-ai/]` (workspace AI module references).

---

## 7. Enterprise & Architecture

### EE Substitution
The conditional compilation and feature-gating mechanism using Cargo features (e.g., `enterprise`, `tantivy`, `parquet`) to swap open-source stub implementations with enterprise-grade modules at build time.
- **Code Entities**: Feature definitions and workspace members declared in `[backend/Cargo.toml:120-158]()`.

Sources: `[backend/Cargo.toml:120-158]()`