<!-- source: DeepWiki mcp.deepwiki.com · repo invoke-ai/InvokeAI · page 3 Backend Architecture · fetched 2026-11-19 -->

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/Users Guide/04.Image Generation/Advanced Topics/tiny-autoencoder-previews.mdx](docs/src/content/docs/Users Guide/04.Image Generation/Advanced Topics/tiny-autoencoder-previews.mdx)
- [docs/src/generated/settings.json](docs/src/generated/settings.json)
- [invokeai/app/services/config/config_default.py](invokeai/app/services/config/config_default.py)
- [invokeai/app/services/session_queue/session_queue_common.py](invokeai/app/services/session_queue/session_queue_common.py)
- [invokeai/app/services/shared/execution_engine/child.py](invokeai/app/services/shared/execution_engine/child.py)
- [invokeai/app/services/shared/execution_engine/primitives.py](invokeai/app/services/shared/execution_engine/primitives.py)
- [invokeai/app/services/shared/execution_engine/runtime.py](invokeai/app/services/shared/execution_engine/runtime.py)
- [invokeai/app/services/shared/execution_engine/scheduler.py](invokeai/app/services/shared/execution_engine/scheduler.py)
- [invokeai/app/services/shared/execution_state_migration.py](invokeai/app/services/shared/execution_state_migration.py)
- [invokeai/app/util/tiny_autoencoder_previews.py](invokeai/app/util/tiny_autoencoder_previews.py)
- [invokeai/backend/model_manager/configs/tiny_autoencoder.py](invokeai/backend/model_manager/configs/tiny_autoencoder.py)
- [invokeai/backend/model_manager/load/model_loaders/tiny_autoencoder.py](invokeai/backend/model_manager/load/model_loaders/tiny_autoencoder.py)
- [invokeai/backend/tiny_autoencoder/preview.py](invokeai/backend/tiny_autoencoder/preview.py)
- [tests/app/services/model_manager/test_model_record_changes.py](tests/app/services/model_manager/test_model_record_changes.py)
- [tests/app/services/session_queue/test_session_queue_dequeue.py](tests/app/services/session_queue/test_session_queue_dequeue.py)
- [tests/app/services/session_queue/test_session_queue_reads.py](tests/app/services/session_queue/test_session_queue_reads.py)
- [tests/app/services/shared/test_execution_engine_child.py](tests/app/services/shared/test_execution_engine_child.py)
- [tests/app/services/shared/test_execution_engine_primitives.py](tests/app/services/shared/test_execution_engine_primitives.py)
- [tests/app/services/shared/test_execution_engine_scheduler.py](tests/app/services/shared/test_execution_engine_scheduler.py)
- [tests/app/util/test_tiny_autoencoder_previews.py](tests/app/util/test_tiny_autoencoder_previews.py)

</details>



This page provides a high-level overview of InvokeAI's Python backend architecture. The backend serves as the core processing engine, built around a FastAPI application, a centralized service container, configuration management via `InvokeAIAppConfig` [invokeai/app/services/config/config_default.py:76-115](), a deterministic graph execution runtime, and modular REST API routers.

For detailed technical coverage of sub-systems, refer to the child pages:
- **Configuration & Core Services**: See [Configuration & Core Services](#3.1)
- **Invocation & Graph Execution Engine**: See [Invocation & Graph Execution Engine](#3.2)
- **REST API, Auth & Multi-User Isolation**: See [REST API, Auth & Multi-User Isolation](#3.3)

---

## FastAPI Application & Service Container

The backend initializes via a FastAPI application defined in `invokeai/app/api_app.py` [invokeai/app/api_app.py:1-165](). It handles application startup and shutdown lifecycles, configures middleware (CORS, GZip, request redirection), and mounts static assets and API routers. 

All backend capabilities and storage layers are bound through the `InvocationServices` container, assembled at startup by `ApiDependencies.initialize()` [invokeai/app/api/dependencies.py:81-188](). Service coordination and execution orchestration are managed by the `Invoker` class [invokeai/app/services/invoker.py:7-38]().

### Diagram: Backend Service Container & Bootstrap
Title: Backend Service Container & Bootstrap

```mermaid
graph TD
    subgraph "Natural Language Space"
        BOOT["User Launch Request"] --> CONFIG["Load Global Settings"]
    end

    subgraph "Code Entity Space"
        CONFIG --> APP_CFG["InvokeAIAppConfig<br/>(invokeai/app/services/config/config_default.py)"]
        APP_CFG --> APP_INIT["ApiDependencies.initialize()<br/>(invokeai/app/api/dependencies.py)"]
        APP_INIT --> SERVICES["InvocationServices<br/>(invokeai/app/services/invocation_services.py)"]
        SERVICES --> INVOKER["Invoker<br/>(invokeai/app/services/invoker.py)"]
    end
```
Sources: [invokeai/app/api_app.py:1-165](), [invokeai/app/api/dependencies.py:81-188](), [invokeai/app/services/invoker.py:7-38](), [invokeai/app/services/config/config_default.py:76-115]()

---

## Configuration & Core Services (Child Link)

Configuration parameters are defined through `InvokeAIAppConfig` [invokeai/app/services/config/config_default.py:76-115]() and documented in generated settings metadata [docs/src/generated/settings.json:1-1259](). Core services manage session processing, disk and database storage for images and boards, download queues, and auxiliary utilities such as Tiny AutoEncoder (TAE) preview decoders [invokeai/app/util/tiny_autoencoder_previews.py:82-120]().

For detailed configuration schemas, device selection policies, and core service implementations, see [Configuration & Core Services](#3.1).

Sources: [invokeai/app/services/config/config_default.py:76-115](), [docs/src/generated/settings.json:1-1259](), [invokeai/app/util/tiny_autoencoder_previews.py:82-120]()

---

## Invocation & Graph Execution Engine (Child Link)

The graph execution engine compiles visual workflows and generation requests into structured execution DAGs managed by `ExecutionPlan` and `ExecutionScheduler` [invokeai/app/services/shared/execution_engine/scheduler.py:67-117](). It supports conditional branching (`IfInvocation`), loops, child sessions, queue scheduling, and execution state serialization/migration via utilities like `dump_execution_state()` [invokeai/app/services/shared/execution_state_migration.py:143-145]().

For detailed mechanics of graph compilation, schedulers, execution states, and node definitions, see [Invocation & Graph Execution Engine](#3.2).

### Diagram: Graph Execution Runtime & Scheduler
Title: Graph Execution Runtime & Scheduler

```mermaid
graph TD
    subgraph "Natural Language Space"
        REQ["Generation Request"] --> BUILD["Graph Construction"]
    end

    subgraph "Code Entity Space"
        BUILD --> PLAN["ExecutionPlan<br/>(invokeai/app/services/shared/execution_engine/scheduler.py)"]
        PLAN --> SCHED["ExecutionScheduler<br/>(invokeai/app/services/shared/execution_engine/scheduler.py)"]
        SCHED --> STATE["GraphExecutionState<br/>(invokeai/app/services/shared/graph.py)"]
        STATE --> MIGRATE["dump_execution_state()<br/>(invokeai/app/services/shared/execution_state_migration.py)"]
    end
```
Sources: [invokeai/app/services/shared/execution_engine/scheduler.py:67-117](), [invokeai/app/services/shared/execution_state_migration.py:143-145]()

---

## REST API, Auth & Multi-User Isolation (Child Link)

FastAPI route handlers are registered under the `/api/` prefix [invokeai/app/api_app.py:123-133](), providing endpoints for images, boards, galleries, videos, image maps, and model management. The API layer incorporates trusted route guards, token/password authentication mechanisms, rate limiting, and per-user workspace isolation.

For comprehensive details on API endpoints, route authentication, and multi-tenancy rules, see [REST API, Auth & Multi-User Isolation](#3.3).

Sources: [invokeai/app/api_app.py:123-133](), [invokeai/app/api/dependencies.py:155-184]()

---

