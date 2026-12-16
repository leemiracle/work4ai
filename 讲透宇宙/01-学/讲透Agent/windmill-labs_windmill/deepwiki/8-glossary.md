<!-- source: DeepWiki mcp.deepwiki.com · repo windmill-labs/windmill · page 8 Glossary · fetched 2026-11-13 -->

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