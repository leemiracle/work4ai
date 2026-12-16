<!-- source: DeepWiki mcp.deepwiki.com · repo windmill-labs/windmill · page 2 System Architecture · fetched 2026-11-13 -->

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

