<!-- source: DeepWiki mcp.deepwiki.com · repo windmill-labs/windmill · page 3 Backend Services · fetched 2026-11-13 -->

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

