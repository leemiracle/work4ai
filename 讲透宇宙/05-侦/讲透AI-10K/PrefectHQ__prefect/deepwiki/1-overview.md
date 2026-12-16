<!-- source: DeepWiki mcp.deepwiki.com · repo PrefectHQ/prefect · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/write-docs/SKILL.md](.claude/skills/write-docs/SKILL.md)
- [.claude/skills/write-docs/template-concept.mdx](.claude/skills/write-docs/template-concept.mdx)
- [.claude/skills/write-docs/template-howto.mdx](.claude/skills/write-docs/template-howto.mdx)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README.md](README.md)
- [client/INFO.md](client/INFO.md)
- [client/README.md](client/README.md)
- [client/build_client.sh](client/build_client.sh)
- [client/client_deploy.py](client/client_deploy.py)
- [client/client_flow.py](client/client_flow.py)
- [client/pyproject.toml](client/pyproject.toml)
- [docs/.mintignore](docs/.mintignore)
- [docs/AGENTS.md](docs/AGENTS.md)
- [docs/styles.css](docs/styles.css)
- [docs/v3/concepts/automations.mdx](docs/v3/concepts/automations.mdx)
- [docs/v3/concepts/slas.mdx](docs/v3/concepts/slas.mdx)
- [docs/v3/concepts/workers.mdx](docs/v3/concepts/workers.mdx)
- [docs/v3/get-started/index.mdx](docs/v3/get-started/index.mdx)
- [docs/v3/how-to-guides/ai/flow-run-log-summaries.mdx](docs/v3/how-to-guides/ai/flow-run-log-summaries.mdx)
- [docs/v3/how-to-guides/ai/index.mdx](docs/v3/how-to-guides/ai/index.mdx)
- [docs/v3/how-to-guides/ai/use-prefect-mcp-server.mdx](docs/v3/how-to-guides/ai/use-prefect-mcp-server.mdx)
- [docs/v3/how-to-guides/deployment_infra/managed-aws-federated-identity.mdx](docs/v3/how-to-guides/deployment_infra/managed-aws-federated-identity.mdx)
- [docs/v3/how-to-guides/deployment_infra/managed.mdx](docs/v3/how-to-guides/deployment_infra/managed.mdx)
- [docs/v3/how-to-guides/deployment_infra/serverless.mdx](docs/v3/how-to-guides/deployment_infra/serverless.mdx)
- [docs/v3/how-to-guides/index.mdx](docs/v3/how-to-guides/index.mdx)
- [docs/v3/resources/recipes.mdx](docs/v3/resources/recipes.mdx)
- [pyproject.toml](pyproject.toml)
- [scripts/all_links_should_be_ok.py](scripts/all_links_should_be_ok.py)
- [scripts/wait-for-server.py](scripts/wait-for-server.py)
- [src/prefect/__init__.py](src/prefect/__init__.py)
- [src/prefect/_experimental/bundles/__init__.py](src/prefect/_experimental/bundles/__init__.py)
- [src/prefect/_experimental/bundles/execute.py](src/prefect/_experimental/bundles/execute.py)
- [src/prefect/bundles/_file_collector.py](src/prefect/bundles/_file_collector.py)
- [src/prefect/deployments/__init__.py](src/prefect/deployments/__init__.py)
- [src/prefect/deployments/flow_runs.py](src/prefect/deployments/flow_runs.py)
- [src/prefect/flow_runs.py](src/prefect/flow_runs.py)
- [src/prefect/main.py](src/prefect/main.py)
- [src/prefect/server/api/_ui_static.py](src/prefect/server/api/_ui_static.py)
- [src/prefect/server/api/server.py](src/prefect/server/api/server.py)
- [src/prefect/telemetry/run_telemetry.py](src/prefect/telemetry/run_telemetry.py)
- [src/prefect/utilities/filesystem/__init__.py](src/prefect/utilities/filesystem/__init__.py)
- [tests/_experimental/bundles/test_bundles.py](tests/_experimental/bundles/test_bundles.py)
- [tests/_experimental/bundles/test_execute.py](tests/_experimental/bundles/test_execute.py)
- [tests/deployment/test_flow_runs.py](tests/deployment/test_flow_runs.py)
- [tests/experimental/test_bundles.py](tests/experimental/test_bundles.py)
- [tests/server/api/test_server.py](tests/server/api/test_server.py)
- [tests/telemetry/test_run_telemetry.py](tests/telemetry/test_run_telemetry.py)
- [tests/test_flow_runs.py](tests/test_flow_runs.py)
- [tests/test_infrastructure_bound_flow.py](tests/test_infrastructure_bound_flow.py)
- [tests/typesafety/test_automations.yml](tests/typesafety/test_automations.yml)
- [tests/typesafety/test_flows.yml](tests/typesafety/test_flows.yml)
- [tests/typesafety/test_tasks.yml](tests/typesafety/test_tasks.yml)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This document provides a high-level architectural overview of Prefect, a workflow orchestration framework for building data pipelines in Python. This page introduces the major components of the system and explains how they interact to enable workflow definition, execution, deployment, and monitoring.

For detailed information about specific subsystems, see:
- Architecture details: [Architecture Overview](#1.1)
- User Interface: [User Interface](#2)
- Core execution mechanics: [Core Execution Engine](#3)
- Deployment patterns: [Deployments and Orchestration](#4)
- API and client interactions: [Client and API](#5)
- Server implementation: [Server and Database](#6)
- Configuration mechanisms: [Configuration System](#7)

## What is Prefect?

Prefect is a workflow orchestration framework designed to elevate standard Python scripts into resilient production workflows [README.md:48-56](). It provides the tools to build dynamic data pipelines that react to external events and recover from unexpected failures.

The system is built around several core concepts:
- **Flows and Tasks**: Python decorators (`@flow` and `@task`) that provide orchestration logic to user functions [src/prefect/__init__.py:185-196]().
- **States**: A robust state machine that tracks the progress of runs (e.g., `SCHEDULED`, `RUNNING`, `COMPLETED`, `FAILED`) [src/prefect/client/schemas/objects.py:19-21]().
- **Deployments**: Server-side representations of flows that enable remote configuration, scheduling, and execution [README.md:106-115]().

Sources: [README.md:48-61](), [src/prefect/__init__.py:177-199](), [src/prefect/flow_runs.py:17-21]()

## System Architecture Overview

Prefect's architecture separates the user's execution environment from the orchestration logic, allowing for flexible deployment models.

**High-Level System Components**

```mermaid
graph TB
    subgraph "User Environment (Client Space)"
        SDK["Prefect SDK<br/>'@flow', '@task' decorators"]
        Engine["Execution Engine<br/>'engine.py' / 'flow_engine.py'"]
        Client["PrefectClient<br/>'src/prefect/client/'"]
        Worker["Worker / Runner<br/>Polls for work"]
    end
    
    subgraph "Orchestration Layer (Server Space)"
        API["FastAPI Server<br/>'src/prefect/server/api/server.py'"]
        Services["Background Services<br/>Scheduler, LateRuns"]
        DB[("Database<br/>SQLAlchemy / PostgreSQL / SQLite")]
    end
    
    subgraph "Observability Layer"
        UIv1["Vue.js Dashboard<br/>'src/prefect/server/ui/'"]
        UIv2["React UI v2<br/>'ui-v2/'"]
        CLI["Prefect CLI<br/>'src/prefect/cli/'"]
    end

    SDK --> Engine
    Engine --> Client
    Client -->|"REST API"| API
    Worker --> Client
    API --> DB
    Services --> API
    UIv1 --> API
    UIv2 --> API
    CLI --> Client
```

**Code-to-System Mapping**

| System Name | Primary Code Entities | Location |
|:---|:---|:---|
| **API Server** | `FastAPI` application | [src/prefect/server/api/server.py:37-133]() |
| **Client SDK** | `get_client`, `flow`, `task` | [src/prefect/__init__.py:177-199]() |
| **API Client** | `PrefectClient`, `SyncPrefectClient` | [src/prefect/client/orchestration.py]() |
| **UI v2 OpenAPI Sync** | `service-sync-ui-v2-openapi` pre-commit hook | [.pre-commit-config.yaml:90-109]() |
| **CLI Entry** | `prefect.cli:app` | [pyproject.toml:134-134]() |

Sources: [src/prefect/server/api/server.py:102-133](), [src/prefect/__init__.py:153-174](), [pyproject.toml:133-134](), [.pre-commit-config.yaml:90-109]()

## Core Components

### Workflow Definition
Users interact with Prefect primarily through the `@flow` and `@task` decorators. These transform Python functions into objects capable of tracking state, handling retries, and reporting metadata to the server.

- **Flows**: The primary unit of orchestration. A flow can contain multiple tasks and other subflows [README.md:89-93]().
- **Tasks**: Discrete units of work within a flow that can be retried and cached independently [README.md:82-87]().

### The Prefect Client
The `PrefectClient` is the primary interface for interacting with the Prefect API. A lightweight version, `prefect-client`, is available for ephemeral execution environments [README.md:134-138](). It handles communication with either a self-hosted Prefect server or Prefect Cloud.

Sources: [client/pyproject.toml:6-10](), [README.md:134-138](), [src/prefect/flow_runs.py:56-63]()

### Orchestration and State
The server maintains the "source of truth" for all workflow activity. It enforces orchestration policies through a set of rules that govern state transitions.

**State Machine Logic**
```mermaid
stateDiagram-v2
    [*] --> PENDING
    PENDING --> RUNNING
    RUNNING --> COMPLETED
    RUNNING --> FAILED
    RUNNING --> PAUSED
    PAUSED --> RUNNING
    RUNNING --> CANCELLED
    FAILED --> [*]
    COMPLETED --> [*]
    CANCELLED --> [*]

    note right of RUNNING
        StateType constants in
        'src/prefect/client/schemas/objects.py'
    end note
```

Sources: [src/prefect/client/schemas/objects.py:18-21](), [src/prefect/flow_runs.py:138-155]()

### Deployments and Execution
Deployments allow flows to be triggered via the API, scheduled, or started in response to events.
- **serve()**: A method to create a long-running process that polls for scheduled runs [README.md:109-115]().
- **Workers/Runners**: Components that manage the lifecycle of flow runs and infrastructure provisioning [docs/v3/concepts/workers.mdx]().

Sources: [README.md:106-118](), [src/prefect/flow_runs.py:57-97]()

## Repository Structure

The repository is organized to separate the core engine, the server implementation, and the user interfaces:

| Directory | Content Description |
|:---|:---|
| `src/prefect/` | Core Python SDK and execution engine [src/prefect/__init__.py:58-60](). |
| `src/prefect/server/` | FastAPI server and background services [src/prefect/server/api/server.py:1-3](). |
| `client/` | Lightweight `prefect-client` package [client/pyproject.toml:6-10](). |
| `ui-v2/` | Next-generation React-based user interface [src/prefect/__init__.py:71-74](). |
| `docs/` | Documentation source files [docs/v3/get-started/index.mdx:1-6](). |

Sources: [src/prefect/__init__.py:57-75](), [pyproject.toml:1-87](), [.pre-commit-config.yaml:84-108]()

For a deeper dive into how these components connect, see the [Architecture Overview](#1.1).

---

