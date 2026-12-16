<!-- source: DeepWiki mcp.deepwiki.com · repo tensorzero/tensorzero · page 2 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [README.md](README.md)
- [crates/Cargo.lock](crates/Cargo.lock)
- [crates/Cargo.toml](crates/Cargo.toml)
- [crates/durable-tools/src/tensorzero_client/client_ext.rs](crates/durable-tools/src/tensorzero_client/client_ext.rs)
- [crates/evaluations/src/lib.rs](crates/evaluations/src/lib.rs)
- [crates/evaluations/src/types.rs](crates/evaluations/src/types.rs)
- [crates/evaluations/tests/e2e/tests.rs](crates/evaluations/tests/e2e/tests.rs)
- [crates/gateway/Cargo.toml](crates/gateway/Cargo.toml)
- [crates/gateway/src/main.rs](crates/gateway/src/main.rs)
- [crates/provider-proxy/Cargo.toml](crates/provider-proxy/Cargo.toml)
- [crates/tensorzero-client/src/lib.rs](crates/tensorzero-client/src/lib.rs)
- [crates/tensorzero-core/Cargo.toml](crates/tensorzero-core/Cargo.toml)
- [crates/tensorzero-core/src/client/mod.rs](crates/tensorzero-core/src/client/mod.rs)
- [crates/tensorzero-core/src/db/clickhouse/deployment_queries.rs](crates/tensorzero-core/src/db/clickhouse/deployment_queries.rs)
- [crates/tensorzero-core/src/db/postgres/deployment_queries.rs](crates/tensorzero-core/src/db/postgres/deployment_queries.rs)
- [crates/tensorzero-core/src/howdy.rs](crates/tensorzero-core/src/howdy.rs)
- [crates/tensorzero-core/src/rate_limiting/rate_limiting_manager.rs](crates/tensorzero-core/src/rate_limiting/rate_limiting_manager.rs)
- [crates/tensorzero-core/src/utils/gateway.rs](crates/tensorzero-core/src/utils/gateway.rs)
- [crates/tensorzero-core/tests/e2e/feedback.rs](crates/tensorzero-core/tests/e2e/feedback.rs)
- [crates/tensorzero-core/tests/e2e/howdy.rs](crates/tensorzero-core/tests/e2e/howdy.rs)
- [crates/tensorzero-core/tests/mock-provider-api/Cargo.toml](crates/tensorzero-core/tests/mock-provider-api/Cargo.toml)
- [crates/tensorzero-mcp/Cargo.toml](crates/tensorzero-mcp/Cargo.toml)
- [crates/tensorzero-node/Cargo.toml](crates/tensorzero-node/Cargo.toml)
- [crates/tensorzero-optimizers/src/gepa/evaluate.rs](crates/tensorzero-optimizers/src/gepa/evaluate.rs)
- [crates/tensorzero-optimizers/tests/common/mod.rs](crates/tensorzero-optimizers/tests/common/mod.rs)
- [crates/tensorzero-otel/Cargo.toml](crates/tensorzero-otel/Cargo.toml)
- [crates/tensorzero-otel/src/lib.rs](crates/tensorzero-otel/src/lib.rs)
- [crates/ts-executor-pool/Cargo.toml](crates/ts-executor-pool/Cargo.toml)
- [docs/comparison/kong.mdx](docs/comparison/kong.mdx)
- [docs/deployment/tensorzero-autopilot.mdx](docs/deployment/tensorzero-autopilot.mdx)
- [docs/deployment/upgrade-tensorzero.mdx](docs/deployment/upgrade-tensorzero.mdx)
- [docs/docs.json](docs/docs.json)
- [examples/production-deployment-k8s-helm/Chart.yaml](examples/production-deployment-k8s-helm/Chart.yaml)
- [examples/production-deployment-k8s-helm/tests/__snapshot__/snapshots_test.yaml.snap](examples/production-deployment-k8s-helm/tests/__snapshot__/snapshots_test.yaml.snap)
- [examples/readme/openai_sdk.py](examples/readme/openai_sdk.py)
- [for-agents/plugins/tensorzero/.claude-plugin/plugin.json](for-agents/plugins/tensorzero/.claude-plugin/plugin.json)
- [for-agents/plugins/tensorzero/skills/deploy/SKILL.md](for-agents/plugins/tensorzero/skills/deploy/SKILL.md)
- [ui/app/routes/autopilot/AutopilotSessionsTable.stories.tsx](ui/app/routes/autopilot/AutopilotSessionsTable.stories.tsx)
- [ui/package.json](ui/package.json)

</details>



This document describes the overall system architecture of TensorZero, including its component organization, deployment modes, and data flow patterns. For detailed information about specific components, see [Core Components](#2.2). For workspace structure and build organization, see [Workspace Structure](#2.1). For the data learning flywheel, see [Data Flow and Learning Flywheel](#2.3).

## System Overview

TensorZero is a distributed LLMOps platform implemented primarily in Rust, with a monorepo structure containing the Gateway service, core library, client SDKs, and supporting infrastructure. The system provides inference orchestration, observability, experimentation, and optimization capabilities for large language model applications.

### High-Level Architecture

```mermaid
graph TB
    subgraph ClientLayer["Client Layer"]
        RustClient["Rust Client<br/>tensorzero-client"]
        PythonClient["Python Client<br/>tensorzero-python"]
        NodeClient["Node.js Client<br/>tensorzero-node"]
        UIApp["React UI Application<br/>ui/"]
    end
    
    subgraph GatewayService["Gateway Service"]
        Gateway["Gateway Binary<br/>crates/gateway/src/main.rs"]
        ConfigMgr["ConfigManager<br/>tensorzero.toml"]
        Router["Axum Router<br/>crates/gateway/src/router.rs"]
    end
    
    subgraph CoreEngine["Core Engine (tensorzero-core)"]
        InferenceEngine["Inference System<br/>Variants & Models"]
        ProviderLayer["InferenceProvider Trait<br/>15+ Providers"]
        CacheLayer["CacheManager<br/>Valkey/ClickHouse"]
        RateLimiter["RateLimitingManager<br/>Postgres/Valkey"]
    end
    
    subgraph EvalOpt["Evaluation & Optimization"]
        EvalSystem["EvaluationSystem<br/>crates/evaluations/src/lib.rs"]
        Optimizers["Optimizers<br/>DICL, SFT, RFT, GEPA"]
        ExperimentationEngine["ExperimentationEngine<br/>A/B Testing"]
    end
    
    subgraph AutopilotSys["Autopilot System"]
        AutopilotClient["AutopilotClient<br/>autopilot-client"]
        AutopilotWorker["AutopilotWorker<br/>autopilot-worker"]
        AutopilotTools["AutopilotTools<br/>autopilot-tools"]
    end
    
    subgraph DataLayer["Data Layer"]
        ClickHouse["ClickHouse<br/>Analytics & Observability"]
        Postgres["Postgres<br/>Transactional & Auth"]
        Valkey["Valkey/Redis<br/>Cache & Tokens"]
        ObjectStore["Object Storage<br/>S3/GCP/Azure"]
    end
    
    subgraph ExternalServices["External Services"]
        LLMProviders["LLM Providers<br/>OpenAI, Anthropic, Bedrock, etc."]
    end
    
    RustClient -->|"HTTP or Embedded"| Gateway
    PythonClient -->|"HTTP via PyO3"| Gateway
    NodeClient -->|"HTTP via NAPI-RS"| Gateway
    UIApp -->|"HTTP API"| Gateway
    
    Gateway --> ConfigMgr
    Gateway --> Router
    Router --> InferenceEngine
    
    InferenceEngine --> ExperimentationEngine
    InferenceEngine --> ProviderLayer
    InferenceEngine --> CacheLayer
    InferenceEngine --> RateLimiter
    
    ProviderLayer -->|"API Calls"| LLMProviders
    
    Gateway --> ClickHouse
    Gateway --> Postgres
    Gateway --> Valkey
    InferenceEngine --> ObjectStore
    
    EvalSystem -->|"Embedded Mode"| InferenceEngine
    EvalSystem -->|"HTTP Mode"| Gateway
    EvalSystem --> Optimizers
    EvalSystem --> ClickHouse
    
    Gateway --> AutopilotClient
    AutopilotClient --> AutopilotWorker
    AutopilotWorker --> AutopilotTools
    AutopilotTools --> InferenceEngine
    AutopilotTools --> ClickHouse
    AutopilotTools --> Postgres
```

**Sources:** [crates/Cargo.toml:1-38](), [crates/gateway/src/main.rs:1-450](), [crates/tensorzero-core/Cargo.toml:1-151](), [crates/tensorzero-core/src/client/mod.rs:52-58]()

### Deployment Modes

TensorZero supports two primary deployment modes with different operational characteristics:

| Mode | Description | Implementation | Entry Point | Use Case |
|------|-------------|----------------|-------------|----------|
| **HTTP Mode** | Gateway runs as standalone service | `gateway` binary | `crates/gateway/src/main.rs` | Production deployments, shared infrastructure |
| **Embedded Mode** | Core library embedded in application | `tensorzero-core` library | `ClientMode::EmbeddedGateway` | Testing, local development, batch jobs |

#### HTTP Mode
The HTTP mode runs the gateway as an independent service:
- **Binary**: `crates/gateway/src/main.rs` compiled to a standalone executable.
- **Server**: Axum HTTP server initialized in `crates/gateway/src/main.rs` [crates/gateway/src/main.rs:1-17]().
- **Lifecycle**: Managed via Docker/Kubernetes with graceful shutdown handled by `tokio::signal` [crates/gateway/src/main.rs:17-17]().
- **Observability**: Prometheus metrics and OTLP trace export configured at startup [crates/tensorzero-otel/src/lib.rs:17-18]().

#### Embedded Mode
The embedded mode provides an in-process interface:
- **Library**: `tensorzero-core` linked directly into the application.
- **Initialization**: `ClientMode::EmbeddedGateway` variant allows direct execution without HTTP [crates/tensorzero-core/src/client/mod.rs:54-57]().
- **No HTTP Overhead**: Direct function calls within the same process.
- **Shared Resources**: Direct access to databases and object storage configured via the same `tensorzero.toml`.

**Sources:** [crates/tensorzero-core/src/client/mod.rs:52-72](), [crates/gateway/src/main.rs:1-125]()

## Component Architecture

### Workspace Structure

The TensorZero codebase is organized as a Cargo workspace with 37+ crates to maintain modularity and clear dependency boundaries.

| Category | Key Crates |
|----------|------------|
| **Core Service** | `gateway`, `tensorzero-core` |
| **Types & Data** | `tensorzero-types`, `tensorzero-inference-types`, `tensorzero-stored-config` |
| **Client SDKs** | `tensorzero-client` (Rust), `tensorzero-python` (PyO3), `tensorzero-node` (NAPI) |
| **Autopilot** | `autopilot-worker`, `autopilot-tools`, `autopilot-client`, `durable-tools` |
| **Optimization** | `tensorzero-optimizers`, `evaluations` |

**Sources:** [crates/Cargo.toml:1-38](), [crates/tensorzero-core/Cargo.toml:94-102]()

### Core Library Architecture

The `tensorzero-core` crate is the heart of the system, containing the logic for inference, configuration, and database interactions.

```mermaid
graph LR
    subgraph ConfigSystem["Configuration"]
        Config["Config struct"]
        Unwritten["UnwrittenConfig"]
        Snapshot["ConfigSnapshot"]
    end
    
    subgraph InferencePipeline["Inference Pipeline"]
        InfParams["InferenceParams"]
        Variant["Variant Trait"]
        ModelInf["ModelInference"]
    end
    
    subgraph ProviderLayer["Provider Layer"]
        InfProvider["InferenceProvider Trait"]
        OpenAI["OpenAIProvider"]
        Anthropic["AnthropicProvider"]
    end
    
    subgraph DBIntegration["Database Integration"]
        CH["ClickHouseConnection"]
        PG["PostgresConnection"]
        VK["ValkeyConnection"]
    end
    
    Unwritten --> Config
    Config --> InfParams
    InfParams --> Variant
    Variant --> ModelInf
    ModelInf --> InfProvider
    InfProvider --> OpenAI
    InfProvider --> Anthropic
    
    InferencePipeline --> CH
    InferencePipeline --> PG
```

**Sources:** [crates/tensorzero-core/src/client/mod.rs:4-10](), [crates/tensorzero-core/src/client/mod.rs:39-41](), [crates/tensorzero-core/src/client/mod.rs:17-21]()

### Autopilot System

The Autopilot system provides durable, autonomous execution of LLM-powered workflows.

- **`durable-tools`**: Provides the base traits `TaskTool` and `SimpleTool` for fault-tolerant execution [crates/Cargo.toml:8-8]().
- **`autopilot-worker`**: The background worker that executes sessions and manages state [crates/gateway/src/main.rs:21-21]().
- **`autopilot-tools`**: A collection of 50+ tools allowing agents to interact with the TensorZero platform (inference, datasets, evals) [crates/Cargo.toml:4-4]().

**Sources:** [crates/gateway/src/main.rs:21-21](), [crates/Cargo.toml:3-9]()

## Data Storage Architecture

TensorZero uses a multi-database strategy to balance transactional integrity, sub-millisecond caching, and high-volume analytics.

| Database | Crate Integration | Role |
|----------|-------------------|------|
| **ClickHouse** | `tensorzero-core` | Primary observability store for inferences, feedback, and metrics. [crates/tensorzero-core/src/client/mod.rs:19-19]() |
| **PostgreSQL** | `tensorzero-auth`, `gateway` | Transactional data: API keys, configuration storage, and durable task state. [crates/gateway/src/main.rs:27-31]() |
| **Valkey (Redis)** | `tensorzero-core` | Inference caching and rate-limit token management. [crates/tensorzero-core/src/client/mod.rs:21-21]() |
| **Object Storage** | `object_store` | Storage for large blobs (images, audio) and batch inference files. [crates/tensorzero-core/Cargo.toml:71-71]() |

**Sources:** [crates/gateway/src/main.rs:25-32](), [crates/tensorzero-core/src/client/mod.rs:19-21](), [crates/tensorzero-core/Cargo.toml:148-149]()

## User Interface

The UI is a React application built with React Router, providing a dashboard for observability, dataset management, and evaluation monitoring.

- **Framework**: React Router 7 [ui/package.json:61-61]().
- **Data Fetching**: TanStack Query [ui/package.json:39-39]().
- **Direct Integration**: Uses `@tensorzero/tensorzero-node` for shared logic and type definitions [ui/package.json:41-41]().
- **Visualization**: Recharts for performance and usage metrics [ui/package.json:62-62]().

**Sources:** [ui/package.json:1-70]()

For more details on specific subsystems, please visit the child pages:
- [Workspace Structure](#2.1)
- [Core Components](#2.2)
- [Data Flow and Learning Flywheel](#2.3)

---

