# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/comparison/dspy.mdx](docs/comparison/dspy.mdx)
- [docs/comparison/kong.mdx](docs/comparison/kong.mdx)
- [docs/comparison/langchain.mdx](docs/comparison/langchain.mdx)
- [docs/comparison/langfuse.mdx](docs/comparison/langfuse.mdx)
- [docs/comparison/litellm.mdx](docs/comparison/litellm.mdx)
- [docs/comparison/openpipe.mdx](docs/comparison/openpipe.mdx)
- [docs/comparison/openrouter.mdx](docs/comparison/openrouter.mdx)
- [docs/comparison/portkey.mdx](docs/comparison/portkey.mdx)
- [docs/deployment/tensorzero-autopilot.mdx](docs/deployment/tensorzero-autopilot.mdx)
- [docs/deployment/upgrade-tensorzero.mdx](docs/deployment/upgrade-tensorzero.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/gateway/call-any-llm.mdx](docs/gateway/call-any-llm.mdx)
- [docs/gateway/configure-models-and-providers.mdx](docs/gateway/configure-models-and-providers.mdx)
- [docs/gateway/generate-structured-outputs.mdx](docs/gateway/generate-structured-outputs.mdx)
- [docs/gateway/guides/metrics-feedback.mdx](docs/gateway/guides/metrics-feedback.mdx)
- [docs/gateway/index.mdx](docs/gateway/index.mdx)
- [docs/optimization/index.mdx](docs/optimization/index.mdx)
- [docs/quickstart.mdx](docs/quickstart.mdx)
- [examples/docs/guides/gateway/call-any-llm/README.md](examples/docs/guides/gateway/call-any-llm/README.md)
- [examples/docs/guides/gateway/call-any-llm/openai_sdk.py](examples/docs/guides/gateway/call-any-llm/openai_sdk.py)
- [examples/docs/guides/gateway/call-any-llm/openai_sdk.ts](examples/docs/guides/gateway/call-any-llm/openai_sdk.ts)
- [examples/docs/guides/gateway/call-any-llm/package.json](examples/docs/guides/gateway/call-any-llm/package.json)
- [examples/docs/guides/gateway/call-any-llm/pyproject.toml](examples/docs/guides/gateway/call-any-llm/pyproject.toml)
- [examples/docs/guides/gateway/call-any-llm/uv.lock](examples/docs/guides/gateway/call-any-llm/uv.lock)
- [examples/docs/guides/gateway/call-the-openai-responses-api/pyproject.toml](examples/docs/guides/gateway/call-the-openai-responses-api/pyproject.toml)
- [examples/docs/guides/gateway/call-the-openai-responses-api/uv.lock](examples/docs/guides/gateway/call-the-openai-responses-api/uv.lock)
- [examples/docs/guides/gateway/generate-structured-outputs/pyproject.toml](examples/docs/guides/gateway/generate-structured-outputs/pyproject.toml)
- [examples/docs/guides/gateway/generate-structured-outputs/uv.lock](examples/docs/guides/gateway/generate-structured-outputs/uv.lock)
- [examples/readme/openai_sdk.py](examples/readme/openai_sdk.py)

</details>



TensorZero is an open-source platform for building and operating production LLM applications. It unifies an LLM gateway, observability database, experimentation framework, evaluation system, and model optimization pipeline into a single integrated stack. The system enables teams to deploy LLM applications, collect observability data, run A/B tests, evaluate performance, and continuously improve models through fine-tuning and other optimization techniques [README.md:3-13]().

This overview provides a high-level introduction to the TensorZero architecture, its major components, and how data flows through the system.

## System Architecture

TensorZero is organized as a Rust workspace with multiple crates that handle different aspects of the platform. The workspace is defined in [crates/Cargo.toml:1-38]() and includes over 30 member crates, ranging from the core inference engine to language-specific bindings.

### Component Relationship Diagram

The following diagram maps the high-level system components to their respective code entities and data stores.

```mermaid
graph TB
    subgraph "Client Layer"
        RustClient["Rust Client<br/>crates/tensorzero-client"]
        PythonClient["Python Client<br/>crates/tensorzero-python<br/>(PyO3)"]
        NodeClient["Node.js Client<br/>crates/tensorzero-node<br/>(NAPI-RS)"]
        UI["React UI<br/>ui/"]
    end
    
    subgraph "Gateway Layer"
        Gateway["Gateway Service<br/>crates/gateway/src/main.rs<br/>Axum HTTP Server"]
    end
    
    subgraph "Core Engine"
        TensorZeroCore["tensorzero-core<br/>crates/tensorzero-core"]
        Providers["Provider Layer<br/>crates/tensorzero-types-providers"]
        Evaluations["evaluations crate<br/>crates/evaluations"]
    end
    
    subgraph "Autopilot System"
        AutopilotWorker["autopilot-worker<br/>crates/autopilot-worker"]
        AutopilotTools["autopilot-tools<br/>crates/autopilot-tools"]
    end
    
    subgraph "Data Layer"
        ClickHouse["ClickHouse<br/>Observability Data"]
        Postgres["PostgreSQL<br/>Auth & Rate Limits"]
        Valkey["Valkey/Redis<br/>Cache & Rate Limits"]
    end
    
    subgraph "External Services"
        LLMProviders["LLM Providers<br/>OpenAI, Anthropic,<br/>Bedrock, Vertex, etc."]
    end
    
    RustClient --> Gateway
    PythonClient --> Gateway
    NodeClient --> Gateway
    UI --> Gateway
    
    Gateway --> TensorZeroCore
    
    TensorZeroCore --> Providers
    TensorZeroCore --> ClickHouse
    TensorZeroCore --> Postgres
    TensorZeroCore --> Valkey
    
    Providers --> LLMProviders
    
    Evaluations --> TensorZeroCore
    
    AutopilotWorker --> AutopilotTools
    AutopilotTools --> TensorZeroCore
    Gateway --> AutopilotWorker
```

**Sources:** [crates/Cargo.toml:1-38](), [crates/tensorzero-core/Cargo.toml:1-151](), [ui/package.json:1-41]()

## Core Capabilities

TensorZero provides four primary pillars for LLM application development:

### 1. LLM Gateway
The gateway provides a unified API to access over 15 LLM providers [README.md:62-73](). It is built in Rust to ensure high performance, with <1ms p99 latency overhead [README.md:69-69]().
- **Unified Interface:** Supports chat completions, tool use, structured outputs (JSON), and embeddings [README.md:66-67]().
- **Reliability:** Built-in support for retries, fallbacks, and load balancing [README.md:70-70]().
- **Batch Inference:** Asynchronous processing for cheaper, high-volume workloads [docs/gateway/api-reference/batch-inference.mdx:7-9]().

### 2. Observability and Data Management
Every inference and feedback event is stored in a structured format [README.md:10-10]().
- **ClickHouse Integration:** Primary storage for high-volume inference logs and analytics [docs/gateway/configuration-reference.mdx:10-10]().
- **Feedback System:** Collects human or programmatic feedback (boolean, float, etc.) to link outcomes to specific inferences [README.md:12-12]().

### 3. Evaluation and Experimentation
TensorZero enables systematic testing and comparison of different model strategies.
- **Inference Evaluations:** Benchmarking inferences using LLM judges, regex, or tool-use heuristics [README.md:11-11]().
- **A/B Testing:** Traffic can be split between variants using static weights or adaptive strategies that optimize for specific metrics [README.md:13-13]().

### 4. Optimization (The Learning Flywheel)
The system facilitates a "flywheel" effect where observability data is used to improve future performance.
- **Fine-tuning:** Support for Supervised Fine-Tuning (SFT) and Reinforcement Fine-Tuning (RFT) [docs/docs.json:90-90]().
- **DICL:** Dynamic In-Context Learning for embedding-based example retrieval [docs/docs.json:88-88]().
- **GEPA:** Genetic Evolutionary Pareto Algorithm for prompt optimization [docs/docs.json:89-89]().

## Configuration-Driven Design

The behavior of the system is defined in a `tensorzero.toml` configuration file [docs/gateway/configuration-reference.mdx:6-10](). This allows for hot-reloading and modification of LLM logic without changing application code.

```mermaid
graph LR
    subgraph "tensorzero.toml Sections"
        G[gateway]
        M[models]
        F[functions]
        V[variants]
        T[tools]
        C[clickhouse]
        P[postgres]
    end
    
    subgraph "Code Entities"
        CL["Config Loader<br/>tensorzero-core"]
        IE["Inference Engine<br/>tensorzero-core"]
        PR["Provider Routing<br/>tensorzero-types-providers"]
    end
    
    G & M & F & V & T & C & P --> CL
    CL --> IE
    IE --> PR
```

**Sources:** [docs/gateway/configuration-reference.mdx:6-12](), [crates/tensorzero-core/Cargo.toml:94-101]()

## Data Storage Strategy

TensorZero employs a multi-database strategy to balance transactional integrity, low-latency caching, and analytical depth.

| Storage | Code Entity / Context | Purpose |
| :--- | :--- | :--- |
| **PostgreSQL** | `TENSORZERO_POSTGRES_URL` | Transactional data: API keys, authentication, and rate limit state [docs/gateway/configuration-reference.mdx:50-52](). |
| **Valkey/Redis** | `TENSORZERO_VALKEY_URL` | High-performance caching and distributed rate limiting [docs/gateway/configuration-reference.mdx:92-100](). |
| **ClickHouse** | `clickhouse` table in TOML | Columnar storage for observability, inferences, and analytical queries [docs/gateway/configuration-reference.mdx:10-10](). |
| **Object Storage** | `object_storage` table in TOML | Persistence for large files, datasets, and optimization artifacts [docs/gateway/configuration-reference.mdx:10-10](). |

**Sources:** [docs/gateway/configuration-reference.mdx:10-10, 50-52, 92-100]()

## Request Lifecycle

When a client makes a request to the `/inference` endpoint, the system follows this general flow:

1. **Authentication:** The `gateway` validates the request using `tensorzero-auth` against Postgres [docs/gateway/configuration-reference.mdx:47-52]().
2. **Variant Sampling:** Based on the `function_name`, the engine samples a `variant` (e.g., a specific prompt template or model) [docs/gateway/api-reference/inference.mdx:11-12]().
3. **Caching:** If enabled, the system checks Valkey for a cached response [docs/gateway/api-reference/inference.mdx:141-149]().
4. **Provider Routing:** The request is normalized and sent to the LLM provider via the abstraction layer in `tensorzero-types-providers` [docs/gateway/api-reference/inference.mdx:11-12]().
5. **Observability:** The request, response, and metadata (latency, cost) are asynchronously written to ClickHouse [docs/gateway/api-reference/inference.mdx:13-13]().

**Sources:** [docs/gateway/api-reference/inference.mdx:9-13](), [docs/gateway/configuration-reference.mdx:16-52]()

---

# Page: Architecture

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

# Page: Workspace Structure

# Workspace Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [clients/openai-node/package.json](clients/openai-node/package.json)
- [clients/openai-node/pnpm-lock.yaml](clients/openai-node/pnpm-lock.yaml)
- [clients/openai-node/pnpm-workspace.yaml](clients/openai-node/pnpm-workspace.yaml)
- [crates/Cargo.lock](crates/Cargo.lock)
- [crates/Cargo.toml](crates/Cargo.toml)
- [crates/gateway/Cargo.toml](crates/gateway/Cargo.toml)
- [crates/provider-proxy/Cargo.toml](crates/provider-proxy/Cargo.toml)
- [crates/tensorzero-core/Cargo.toml](crates/tensorzero-core/Cargo.toml)
- [crates/tensorzero-core/tests/mock-provider-api/Cargo.toml](crates/tensorzero-core/tests/mock-provider-api/Cargo.toml)
- [crates/tensorzero-mcp/Cargo.toml](crates/tensorzero-mcp/Cargo.toml)
- [crates/tensorzero-node/Cargo.toml](crates/tensorzero-node/Cargo.toml)
- [crates/tensorzero-otel/Cargo.toml](crates/tensorzero-otel/Cargo.toml)
- [crates/tensorzero-otel/src/lib.rs](crates/tensorzero-otel/src/lib.rs)
- [crates/ts-executor-pool/Cargo.toml](crates/ts-executor-pool/Cargo.toml)
- [docs/README.md](docs/README.md)
- [docs/package.json](docs/package.json)
- [docs/pnpm-lock.yaml](docs/pnpm-lock.yaml)
- [docs/pnpm-workspace.yaml](docs/pnpm-workspace.yaml)
- [examples/docs/guides/gateway/call-the-openai-responses-api/package.json](examples/docs/guides/gateway/call-the-openai-responses-api/package.json)
- [examples/pnpm-lock.yaml](examples/pnpm-lock.yaml)
- [examples/pnpm-workspace.yaml](examples/pnpm-workspace.yaml)
- [examples/production-deployment-k8s-helm/Chart.yaml](examples/production-deployment-k8s-helm/Chart.yaml)
- [examples/production-deployment-k8s-helm/tests/__snapshot__/snapshots_test.yaml.snap](examples/production-deployment-k8s-helm/tests/__snapshot__/snapshots_test.yaml.snap)
- [for-agents/plugins/tensorzero/.claude-plugin/plugin.json](for-agents/plugins/tensorzero/.claude-plugin/plugin.json)
- [for-agents/plugins/tensorzero/skills/deploy/SKILL.md](for-agents/plugins/tensorzero/skills/deploy/SKILL.md)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [ui/app/routes/autopilot/AutopilotSessionsTable.stories.tsx](ui/app/routes/autopilot/AutopilotSessionsTable.stories.tsx)
- [ui/package.json](ui/package.json)

</details>



This page documents the TensorZero monorepo organization as a Cargo workspace, including the purpose and dependencies of each crate. For information about the high-level architecture and component interactions, see [Architecture](#2). For specific build and deployment configurations, see [Deployment and Operations](#12).

## Cargo Workspace Organization

TensorZero is organized as a Cargo workspace, enabling shared dependency management, unified builds, and consistent tooling across all Rust crates. The workspace root is defined in `crates/Cargo.toml`.

### Code Entity to System Mapping

The following diagram maps the major system components to their corresponding crates and directories within the workspace.

**Diagram: System Components to Code Entities**
```mermaid
graph TB
    subgraph "Public API & SDKs"
        Gateway["gateway crate<br/>(crates/gateway)"]
        RustSDK["tensorzero crate<br/>(crates/tensorzero-client)"]
        PythonSDK["tensorzero-python crate<br/>(crates/tensorzero-python)"]
        NodeSDK["tensorzero-node crate<br/>(crates/tensorzero-node)"]
    end
    
    subgraph "Core Logic"
        CoreLib["tensorzero-core crate<br/>(crates/tensorzero-core)"]
        Optimizers["tensorzero-optimizers crate<br/>(crates/tensorzero-optimizers)"]
        EvalCLI["evaluations crate<br/>(crates/evaluations)"]
    end
    
    subgraph "Autopilot Agent System"
        AutoWorker["autopilot-worker crate<br/>(crates/autopilot-worker)"]
        AutoTools["autopilot-tools crate<br/>(crates/autopilot-tools)"]
        AutoClient["autopilot-client crate<br/>(crates/autopilot-client)"]
    end

    subgraph "Shared Foundations"
        Types["tensorzero-types crate<br/>(crates/tensorzero-types)"]
        Auth["tensorzero-auth crate<br/>(crates/tensorzero-auth)"]
        InfTypes["tensorzero-inference-types crate<br/>(crates/tensorzero-inference-types)"]
    end

    Gateway --> CoreLib
    RustSDK --> CoreLib
    NodeSDK --> CoreLib
    AutoWorker --> AutoTools
    AutoTools --> CoreLib
    CoreLib --> Types
    CoreLib --> InfTypes
    CoreLib --> Auth
```
Sources: [crates/Cargo.toml:1-38](), [crates/tensorzero-core/Cargo.toml:94-101](), [crates/gateway/Cargo.toml:8-20]()

## Workspace Members by Category

The workspace contains 37 member crates organized into several logical categories:

### Core Library and Tooling

| Crate | Path | Purpose |
|-------|------|---------|
| `tensorzero-core` | `crates/tensorzero-core/` | Core inference engine, provider integrations, and observability logic |
| `tensorzero-optimizers` | `crates/tensorzero-optimizers/` | Optimization algorithms (DICL, SFT, RFT, GEPA) |
| `evaluations` | `crates/evaluations/` | CLI for running evaluations and benchmarks |

The `tensorzero-core` crate is the heart of the system. It handles request routing, variant selection, and provider normalization [crates/tensorzero-core/Cargo.toml:1-7](). It is used by the `gateway` and the `tensorzero-client` for both HTTP and embedded modes [crates/tensorzero-core/Cargo.toml:157-157]().

Sources: [crates/Cargo.toml:10,19,27](), [crates/tensorzero-core/Cargo.toml:1-7]()

### Gateway and Proxy Services

| Crate | Path | Purpose |
|-------|------|---------|
| `gateway` | `crates/gateway/` | Axum-based HTTP server providing the public API |
| `provider-proxy` | `crates/provider-proxy/` | Proxy service for handling provider-specific communication |

The `gateway` serves as the primary entry point for HTTP traffic, orchestrating calls to `tensorzero-core` and managing application state [crates/gateway/Cargo.toml:1-10]().

Sources: [crates/Cargo.toml:11,14](), [crates/gateway/Cargo.toml:1-10]()

### Client Libraries and Bindings

| Crate | Path | Purpose |
|-------|------|---------|
| `tensorzero-client` | `crates/tensorzero-client/` | Native Rust client (aliased as `tensorzero`) |
| `tensorzero-python` | `crates/tensorzero-python/` | Python bindings using PyO3 |
| `tensorzero-node` | `crates/tensorzero-node/` | Node.js bindings using NAPI-RS |

The client libraries provide ergonomic access to the gateway. The Python and Node.js clients wrap the Rust core logic to ensure consistent behavior across languages [crates/Cargo.toml:26,29]().

Sources: [crates/Cargo.toml:17,26,29](), [crates/tensorzero-node/Cargo.toml:1-10]()

### Autopilot System

| Crate | Path | Purpose |
|-------|------|---------|
| `autopilot-worker` | `crates/autopilot-worker/` | Durable execution engine for autonomous agents |
| `autopilot-tools` | `crates/autopilot-tools/` | Registry of 50+ tools available to agents |
| `autopilot-client` | `crates/autopilot-client/` | Client for interacting with Autopilot services |

Autopilot leverages the `durable` crate for fault-tolerant workflow execution [crates/Cargo.toml:125-125]().

Sources: [crates/Cargo.toml:3-5](), [crates/autopilot-tools/Cargo.toml:1-10]()

### Internal Utilities and Shared Types

| Crate | Path | Purpose |
|-------|------|---------|
| `tensorzero-types` | `crates/tensorzero-types/` | Foundational data structures |
| `tensorzero-inference-types` | `crates/tensorzero-inference-types/` | Types specific to inference requests/responses |
| `tensorzero-auth` | `crates/tensorzero-auth/` | API key and rate limit logic |
| `tensorzero-error` | `crates/tensorzero-error/` | Unified error handling across the workspace |
| `ts-executor-pool` | `crates/ts-executor-pool/` | V8-based pool for executing TypeScript judges |

The `ts-executor-pool` crate integrates `deno_core` and `v8` to run sandboxed code for evaluation [crates/ts-executor-pool/Cargo.toml:26-30]().

Sources: [crates/Cargo.toml:16,31,33,35,37](), [crates/ts-executor-pool/Cargo.toml:1-30]()

## Dependency Management

TensorZero uses workspace-level dependency management in `crates/Cargo.toml` to ensure version consistency.

### Shared Dependencies

Key libraries used across the monorepo include:
- **Async Runtime:** `tokio` (v1.52.3) [crates/Cargo.toml:64-64]()
- **Web Framework:** `axum` (v0.8) [crates/Cargo.toml:68-68]()
- **Serialization:** `serde` (v1.0.204) and `serde_json` (v1.0.143) [crates/Cargo.toml:50-54]()
- **Database:** `sqlx` (v0.9.0) with Postgres support [crates/Cargo.toml:125-134]()
- **Observability:** `tracing` (v0.1.43) and `opentelemetry` (v0.32.0) [crates/Cargo.toml:66,102]()

Sources: [crates/Cargo.toml:47-145]()

### Internal Dependency Flow

The following diagram illustrates how core functionality is shared across the workspace.

**Diagram: Internal Crate Dependencies**
```mermaid
graph LR
    subgraph "Applications"
        Gateway["gateway"]
        EvalCLI["evaluations"]
    end

    subgraph "Core & Optimizers"
        Core["tensorzero-core"]
        Optimizers["tensorzero-optimizers"]
    end

    subgraph "Common Utilities"
        Auth["tensorzero-auth"]
        Types["tensorzero-types"]
        InfTypes["tensorzero-inference-types"]
        Error["tensorzero-error"]
    end

    Gateway --> Core
    Gateway --> Auth
    EvalCLI --> Core
    Optimizers --> Core
    Core --> Types
    Core --> InfTypes
    Core --> Error
    Auth --> Types
```
Sources: [crates/tensorzero-core/Cargo.toml:94-101](), [crates/gateway/Cargo.toml:8-35](), [crates/ts-executor-pool/Cargo.toml:9-18]()

## Workspace Configuration

### Package Metadata
All crates inherit versioning and licensing from the workspace root:
- **Version:** `2026.6.0` [crates/Cargo.toml:44-44]()
- **Rust Version:** `1.94.0` [crates/Cargo.toml:45-45]()
- **License:** `Apache-2.0` [crates/Cargo.toml:46-46]()

### Linting Policy
The workspace enforces strict quality gates:
- **Unsafe Code:** Forbidden globally [crates/Cargo.toml:167-167]().
- **Deny Lints:** `panic`, `unwrap_used`, `expect_used`, `todo`, and `dbg_macro` are explicitly denied to ensure production stability [crates/Cargo.toml:170-207]().

Sources: [crates/Cargo.toml:43-48,166-207]()

## Non-Rust Components

The repository includes a TypeScript-based UI and various client tests that exist outside the Cargo workspace.

### UI Application
The `ui/` directory contains a React application built with `react-router` [ui/package.json:1-10](). It utilizes the `tensorzero-node` bindings to interact with the core logic [ui/package.json:41-41]().

**Key UI Dependencies:**
- **Database:** `@clickhouse/client` for analytics [ui/package.json:66-67]().
- **Editor:** `CodeMirror` for prompt and JSON editing [ui/package.json:26-32]().
- **State Management:** `@tanstack/react-query` [ui/package.json:107-109]().

Sources: [ui/package.json:1-70](), [ui/package.json:26-32,66-67,107-109]()

### OpenAI Compatibility Tests
Located in `clients/openai-node/`, these tests ensure that TensorZero remains a drop-in replacement for OpenAI by using the official `openai` Node.js SDK against the TensorZero gateway [clients/openai-node/package.json:1-21]().

Sources: [clients/openai-node/package.json:1-21]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/durable-tools/src/tensorzero_client/client_ext.rs](crates/durable-tools/src/tensorzero_client/client_ext.rs)
- [crates/evaluations/src/lib.rs](crates/evaluations/src/lib.rs)
- [crates/evaluations/src/types.rs](crates/evaluations/src/types.rs)
- [crates/evaluations/tests/e2e/tests.rs](crates/evaluations/tests/e2e/tests.rs)
- [crates/gateway/src/main.rs](crates/gateway/src/main.rs)
- [crates/reqwest-sse-stream/src/lib.rs](crates/reqwest-sse-stream/src/lib.rs)
- [crates/tensorzero-client/src/lib.rs](crates/tensorzero-client/src/lib.rs)
- [crates/tensorzero-core/src/client/mod.rs](crates/tensorzero-core/src/client/mod.rs)
- [crates/tensorzero-core/src/config/gateway.rs](crates/tensorzero-core/src/config/gateway.rs)
- [crates/tensorzero-core/src/config/snapshot/gateway_config.rs](crates/tensorzero-core/src/config/snapshot/gateway_config.rs)
- [crates/tensorzero-core/src/db/clickhouse/deployment_queries.rs](crates/tensorzero-core/src/db/clickhouse/deployment_queries.rs)
- [crates/tensorzero-core/src/db/postgres/batch_inference.rs](crates/tensorzero-core/src/db/postgres/batch_inference.rs)
- [crates/tensorzero-core/src/db/postgres/deployment_queries.rs](crates/tensorzero-core/src/db/postgres/deployment_queries.rs)
- [crates/tensorzero-core/src/howdy.rs](crates/tensorzero-core/src/howdy.rs)
- [crates/tensorzero-core/src/inference/mod.rs](crates/tensorzero-core/src/inference/mod.rs)
- [crates/tensorzero-core/src/inference/types/batch.rs](crates/tensorzero-core/src/inference/types/batch.rs)
- [crates/tensorzero-core/src/providers/helpers.rs](crates/tensorzero-core/src/providers/helpers.rs)
- [crates/tensorzero-core/src/rate_limiting/rate_limiting_manager.rs](crates/tensorzero-core/src/rate_limiting/rate_limiting_manager.rs)
- [crates/tensorzero-core/src/utils/gateway.rs](crates/tensorzero-core/src/utils/gateway.rs)
- [crates/tensorzero-core/src/utils/mock.rs](crates/tensorzero-core/src/utils/mock.rs)
- [crates/tensorzero-core/src/utils/mod.rs](crates/tensorzero-core/src/utils/mod.rs)
- [crates/tensorzero-core/tests/e2e/feedback.rs](crates/tensorzero-core/tests/e2e/feedback.rs)
- [crates/tensorzero-core/tests/e2e/howdy.rs](crates/tensorzero-core/tests/e2e/howdy.rs)
- [crates/tensorzero-core/tests/e2e/streaming_errors.rs](crates/tensorzero-core/tests/e2e/streaming_errors.rs)
- [crates/tensorzero-error/Cargo.toml](crates/tensorzero-error/Cargo.toml)
- [crates/tensorzero-error/src/lib.rs](crates/tensorzero-error/src/lib.rs)
- [crates/tensorzero-http/Cargo.toml](crates/tensorzero-http/Cargo.toml)
- [crates/tensorzero-http/src/api_type.rs](crates/tensorzero-http/src/api_type.rs)
- [crates/tensorzero-http/src/error.rs](crates/tensorzero-http/src/error.rs)
- [crates/tensorzero-http/src/lib.rs](crates/tensorzero-http/src/lib.rs)
- [crates/tensorzero-inference-types/Cargo.toml](crates/tensorzero-inference-types/Cargo.toml)
- [crates/tensorzero-inference-types/src/lib.rs](crates/tensorzero-inference-types/src/lib.rs)
- [crates/tensorzero-inference-types/src/provider_trait.rs](crates/tensorzero-inference-types/src/provider_trait.rs)
- [crates/tensorzero-inference-types/src/serde_helpers.rs](crates/tensorzero-inference-types/src/serde_helpers.rs)
- [crates/tensorzero-inference-types/src/utils.rs](crates/tensorzero-inference-types/src/utils.rs)
- [crates/tensorzero-optimizers/src/gepa/evaluate.rs](crates/tensorzero-optimizers/src/gepa/evaluate.rs)
- [crates/tensorzero-optimizers/tests/common/mod.rs](crates/tensorzero-optimizers/tests/common/mod.rs)
- [crates/tensorzero-otel/src/exporter_wrapper.rs](crates/tensorzero-otel/src/exporter_wrapper.rs)
- [crates/tensorzero-stored-config/src/stored_gateway_config.rs](crates/tensorzero-stored-config/src/stored_gateway_config.rs)
- [crates/tensorzero-types/Cargo.toml](crates/tensorzero-types/Cargo.toml)
- [crates/tensorzero-types/src/usage.rs](crates/tensorzero-types/src/usage.rs)

</details>



This page describes the major architectural components of TensorZero and their relationships. It covers the gateway service, the `tensorzero-core` library, client libraries (Rust, Python, Node.js), and the Autopilot system. For information about the Cargo workspace organization, see [Workspace Structure](#2.1). For details on how data flows through the system, see [Data Flow and Learning Flywheel](#2.3).

## Component Overview

TensorZero is organized as a Rust workspace with multiple crates that serve distinct architectural roles. The system can be deployed in two modes: as a standalone HTTP gateway service, or embedded directly within an application using the `ClientMode::EmbeddedGateway`.

```mermaid
graph TB
    subgraph "Gateway Service (gateway/)"
        Gateway["gateway/src/main.rs<br/>GatewayHandle<br/>AppStateData"]
    end
    
    subgraph "Core Library (tensorzero-core/)"
        Config["config::Config<br/>Configuration Management"]
        Inference["endpoints::inference<br/>InferenceProvider trait"]
        Providers["providers/*<br/>15+ Provider Implementations"]
        Variants["variant::*<br/>ChatCompletion, BestOfN, etc"]
        Models["model::ModelConfig<br/>ModelTable"]
        Functions["function::FunctionConfig"]
        DB["db::*<br/>ClickHouse, Postgres, Valkey"]
    end
    
    subgraph "Client Libraries"
        RustClient["crates/tensorzero-core/src/client/mod.rs<br/>ClientBuilder<br/>EmbeddedGateway<br/>HTTPGateway"]
        PythonClient["clients/python/<br/>PyO3 Bindings<br/>TensorZeroGateway"]
        NodeClient["internal/tensorzero-node/<br/>NAPI-RS Bindings<br/>ConfigApplier"]
    end
    
    subgraph "Autopilot System"
        AutopilotClient["internal/autopilot-client/<br/>AutopilotClient"]
        AutopilotWorker["internal/autopilot-worker/<br/>AutopilotWorker"]
        AutopilotTools["crates/durable-tools/<br/>50+ Tool Implementations"]
    end
    
    Gateway --> Config
    Gateway --> Inference
    Gateway --> DB
    Gateway --> AutopilotClient
    
    Inference --> Providers
    Inference --> Variants
    Inference --> Models
    
    Variants --> Functions
    Functions --> Models
    
    RustClient --> Gateway
    RustClient --> Config
    PythonClient --> RustClient
    NodeClient --> RustClient
    
    AutopilotClient --> AutopilotWorker
    AutopilotWorker --> AutopilotTools
    AutopilotTools --> RustClient
    AutopilotTools --> DB
```

Sources: [crates/gateway/src/main.rs:1-40](), [crates/tensorzero-core/src/client/mod.rs:52-58](), [crates/durable-tools/src/lib.rs:1-10]()

## Gateway Service

The gateway service is the main entry point for HTTP API requests. It is implemented as a standalone binary in the `gateway/` crate and runs an Axum HTTP server.

### Gateway Initialization

The gateway initializes through the following sequence, starting with the `load_startup_config` function which can load configuration from either a `tensorzero.toml` file or a Postgres database.

```mermaid
sequenceDiagram
    participant main.rs
    participant load_startup_config
    participant Databases
    participant GatewayHandle
    participant Router
    
    main.rs->>load_startup_config: load_startup_config(args)
    load_startup_config-->>main.rs: StartupConfig (UnwrittenConfig)
    main.rs->>Databases: setup_clickhouse, setup_postgres, setup_valkey
    main.rs->>GatewayHandle: GatewayHandle::new()
    GatewayHandle->>GatewayHandle: Create AppStateData
    GatewayHandle->>Router: build_axum_router()
    Router-->>GatewayHandle: Axum Router
    main.rs->>Router: axum::serve(listener, router)
```

**Key Types:**
- `GatewayHandle`: [crates/tensorzero-core/src/utils/gateway.rs:82-86]() - Manages the gateway lifecycle.
- `SwappableAppStateData`: [crates/tensorzero-core/src/utils/gateway.rs:133-133]() - Shared application state cloned across handlers.
- `load_startup_config`: [crates/gateway/src/main.rs:73-125]() - Handles initial configuration discovery.

**`SwappableAppStateData` Fields:**
- `config`: Loaded configuration (`Arc<Config>`).
- `http_client`: `TensorzeroHttpClient` for provider requests.
- `clickhouse_connection_info`: ClickHouse connection pool.
- `postgres_connection_info`: Postgres connection pool.
- `valkey_connection_info`: Valkey/Redis connection for rate limiting.
- `cache_manager`: `CacheManager` for inference caching.
- `rate_limiting_manager`: `Arc<RateLimitingManager>` for token management.

Sources: [crates/gateway/src/main.rs:73-176](), [crates/tensorzero-core/src/utils/gateway.rs:133-133](), [crates/tensorzero-core/src/utils/gateway.rs:82-86]()

### Gateway Router and Endpoints

The gateway exposes multiple HTTP endpoints through an Axum router, including standard TensorZero endpoints and an OpenAI compatibility layer.

**Core Endpoints:**
- `/inference`: [crates/tensorzero-core/src/client/mod.rs:39-41]() - Handled by `InferenceParams` struct processing.
- `/start_batch_inference`: [crates/tensorzero-core/src/inference/types/batch.rs:10-10]() - Handled by `start_batch_inference_handler`.
- `/poll_batch_inference/:id`: [crates/tensorzero-core/src/inference/types/batch.rs:10-10]() - Returns `ProviderBatchInferenceOutput`.

Sources: [crates/tensorzero-core/src/client/mod.rs:39-41](), [crates/tensorzero-core/src/inference/types/batch.rs:10-10]()

## tensorzero-core Library

The `tensorzero-core` crate contains the heart of the system logic.

### Inference System

The inference system handles the request lifecycle from validation to provider routing.

**Key Types:**
- `InferenceParams`: [crates/tensorzero-core/src/client/mod.rs:39-41]() - Inference-time overrides.
- `InferenceResponse`: [crates/tensorzero-core/src/client/mod.rs:39-41]() - Unified response format.
- `ProviderBatchInferenceOutput`: [crates/tensorzero-core/src/inference/types/batch.rs:10-10]() - Output for batch operations.

**Data Flow:**
1. A request arrives via `InferenceParams` [crates/tensorzero-core/src/client/mod.rs:39-41]().
2. The system resolves the `Input` [crates/tensorzero-core/src/client/mod.rs:46-47]().
3. If streaming is requested, it returns an `InferenceStream` [crates/tensorzero-core/src/client/mod.rs:39-41]().
4. Results are stored in the database via `DelegatingDatabaseConnection` [crates/tensorzero-core/src/utils/gateway.rs:41-41]().

Sources: [crates/tensorzero-core/src/client/mod.rs:39-47](), [crates/tensorzero-core/src/inference/types/batch.rs:10-10](), [crates/tensorzero-core/src/utils/gateway.rs:41-41]()

## Client Libraries

### Rust Client

The Rust client provides the primary interface for interacting with TensorZero.

**Client Modes:**
- `ClientMode::HTTPGateway`: [crates/tensorzero-core/src/client/mod.rs:53-53]() - Communicates with a remote gateway service.
- `ClientMode::EmbeddedGateway`: [crates/tensorzero-core/src/client/mod.rs:54-57]() - Runs the gateway logic in-process.

**Key Methods:**
- `send_request`: [crates/tensorzero-core/src/client/mod.rs:185-190]() - Sends a generic request to the gateway.
- `check_http_response`: [crates/tensorzero-core/src/client/mod.rs:89-131]() - Validates server responses and handles timeouts.

Sources: [crates/tensorzero-core/src/client/mod.rs:52-190]()

## Autopilot System

The Autopilot system provides durable workflow execution and a comprehensive tool system.

### Durable Execution Engine

Autopilot uses the `durable-tools` framework to execute tasks that can survive process restarts.

**Key Components:**
- `ToolContext`: [crates/durable-tools/src/tensorzero_client/client_ext.rs:10-10]() - Provides the environment for tool execution, including access to the `TensorZeroClient` and database.
- `ToolAppState`: [crates/durable-tools/src/tensorzero_client/client_ext.rs:10-10]() - Shared state across durable tasks.
- `step()`: [crates/durable-tools/src/tensorzero_client/client_ext.rs:10-10]() - Executes a checkpointed step with "exactly-once" semantics.

Sources: [crates/durable-tools/src/tensorzero_client/client_ext.rs:10-10]()

### RLM (Recursive Language Model) Loop

The Autopilot system utilizes an RLM loop for complex reasoning and code generation.

```mermaid
graph LR
    subgraph "RLM Execution"
        Loop["RlmLoopParams"]
        Runtime["JsRuntimeHandle"]
        Ops["Deno Ops<br/>op_llm_query"]
        Inference["run_inference"]
    end
    
    Loop --> Runtime
    Runtime --> Ops
    Ops --> Inference
    Inference --> Loop
```

- `RlmLoopParams`: [crates/evaluations/src/types.rs:10-10]() - Arguments for the RLM reasoning loop.
- `llm_query_with_timeout`: [crates/evaluations/src/evaluators/mod.rs:10-10]() - Handles recursive LLM queries within the sandbox.
- `run_inference`: [crates/evaluations/src/evaluators/mod.rs:10-10]() - Performs non-checkpointed inference for the RLM strategy.

Sources: [crates/evaluations/src/types.rs:10-10](), [crates/evaluations/src/evaluators/mod.rs:10-10]()

## Data Management and Observability

TensorZero tracks usage and costs across all operations.

- `Usage`: [crates/tensorzero-types/src/usage.rs:10-10]() - Tracks token usage (prompt, completion, total).
- `Latency`: [crates/tensorzero-inference-types/src/lib.rs:54-63]() - Captures TTFT (Time To First Token) and total response time.
- `DelegatingDatabaseConnection`: [crates/tensorzero-core/src/utils/gateway.rs:41-41]() - Interface for storing inference data in ClickHouse or Postgres.

Sources: [crates/tensorzero-types/src/usage.rs:10-10](), [crates/tensorzero-inference-types/src/lib.rs:54-63](), [crates/tensorzero-core/src/utils/gateway.rs:41-41]()

---

# Page: Data Flow and Learning Flywheel

# Data Flow and Learning Flywheel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [crates/tensorzero-core/src/cache.rs](crates/tensorzero-core/src/cache.rs)
- [crates/tensorzero-core/src/embeddings.rs](crates/tensorzero-core/src/embeddings.rs)
- [crates/tensorzero-core/src/endpoints/batch_inference.rs](crates/tensorzero-core/src/endpoints/batch_inference.rs)
- [crates/tensorzero-core/src/endpoints/feedback/mod.rs](crates/tensorzero-core/src/endpoints/feedback/mod.rs)
- [crates/tensorzero-core/src/endpoints/inference.rs](crates/tensorzero-core/src/endpoints/inference.rs)
- [crates/tensorzero-core/src/error/mod.rs](crates/tensorzero-core/src/error/mod.rs)
- [crates/tensorzero-core/src/inference/types/mod.rs](crates/tensorzero-core/src/inference/types/mod.rs)
- [crates/tensorzero-core/src/model.rs](crates/tensorzero-core/src/model.rs)
- [crates/tensorzero-core/src/observability/genai_conventions.rs](crates/tensorzero-core/src/observability/genai_conventions.rs)
- [crates/tensorzero-core/src/observability/internal_metrics.rs](crates/tensorzero-core/src/observability/internal_metrics.rs)
- [crates/tensorzero-core/src/observability/mod.rs](crates/tensorzero-core/src/observability/mod.rs)
- [crates/tensorzero-core/src/observability/openinference_conventions.rs](crates/tensorzero-core/src/observability/openinference_conventions.rs)
- [crates/tensorzero-core/src/providers/dummy.rs](crates/tensorzero-core/src/providers/dummy.rs)
- [crates/tensorzero-core/src/variant/best_of_n_sampling.rs](crates/tensorzero-core/src/variant/best_of_n_sampling.rs)
- [crates/tensorzero-core/src/variant/chat_completion/mod.rs](crates/tensorzero-core/src/variant/chat_completion/mod.rs)
- [crates/tensorzero-core/src/variant/dicl.rs](crates/tensorzero-core/src/variant/dicl.rs)
- [crates/tensorzero-core/src/variant/mixture_of_n.rs](crates/tensorzero-core/src/variant/mixture_of_n.rs)
- [crates/tensorzero-core/src/variant/mod.rs](crates/tensorzero-core/src/variant/mod.rs)
- [crates/tensorzero-core/tests/e2e/db/batch_inference_endpoint_internals.rs](crates/tensorzero-core/tests/e2e/db/batch_inference_endpoint_internals.rs)
- [crates/tensorzero-core/tests/e2e/db/cache_queries.rs](crates/tensorzero-core/tests/e2e/db/cache_queries.rs)
- [crates/tensorzero-core/tests/e2e/db/model_inference_queries.rs](crates/tensorzero-core/tests/e2e/db/model_inference_queries.rs)
- [crates/tensorzero-core/tests/e2e/db/model_provider_statistics_queries.rs](crates/tensorzero-core/tests/e2e/db/model_provider_statistics_queries.rs)
- [crates/tensorzero-core/tests/e2e/db/postgres/pooled_inference_writes.rs](crates/tensorzero-core/tests/e2e/db/postgres/pooled_inference_writes.rs)
- [crates/tensorzero-core/tests/e2e/otel.rs](crates/tensorzero-core/tests/e2e/otel.rs)
- [docs/comparison/kong.mdx](docs/comparison/kong.mdx)
- [docs/deployment/tensorzero-autopilot.mdx](docs/deployment/tensorzero-autopilot.mdx)
- [docs/deployment/upgrade-tensorzero.mdx](docs/deployment/upgrade-tensorzero.mdx)
- [docs/docs.json](docs/docs.json)
- [examples/readme/openai_sdk.py](examples/readme/openai_sdk.py)

</details>



This page explains how data flows through TensorZero from inference requests through observability, evaluation, optimization, and back to improved models. This creates a continuous learning flywheel where production data automatically improves AI system performance.

For details on the configuration system that drives these behaviors, see [Configuration System](#4.1). For specifics on the evaluation framework, see [Evaluation Framework](#10.1). For optimization algorithms, see [Fine-tuning (SFT and RFT)](#10.4), [GEPA (Genetic Evolutionary Pareto Algorithm)](#10.5), and [DICL (Dynamic In-Context Learning)](#10.6).

## The Learning Flywheel Concept

TensorZero implements a continuous improvement loop where each inference request contributes to system improvement:

1.  **Inference**: User requests generate responses through configured variants.
2.  **Observability**: All requests, responses, and interactions are logged to ClickHouse or Postgres [README.md:10]().
3.  **Feedback**: Explicit feedback (metrics, demonstrations) and implicit signals (evaluations) are captured [README.md:11]().
4.  **Evaluation**: Variants are tested against datasets using automated evaluators [README.md:12]().
5.  **Optimization**: New variants are created through fine-tuning, prompt evolution, or DICL [README.md:13]().
6.  **Experimentation**: Improved variants are deployed and tested via A/B testing or adaptive sampling [README.md:14]().
7.  **Loop**: Better variants generate better data, which enables further improvements.

### Learning Flywheel Entity Mapping

This diagram bridges the conceptual learning flywheel with the specific code entities and storage locations.

```mermaid
graph TB
    subgraph "1. Inference Request"
        Client["Client Request"]
        InferenceHandler["inference_handler<br/>(crates/tensorzero-core/src/endpoints/inference.rs)"]
        VariantSelection["Variant Selection<br/>(ExperimentationConfig)"]
    end
    
    subgraph "2. Observability Data Collection"
        InferenceTable["ChatInference /<br/>JsonInference<br/>(ClickHouse)"]
        ModelInferenceTable["ModelInference<br/>(ClickHouse)"]
        BatchWriters["Batch Writers<br/>(crates/tensorzero-core/src/db/clickhouse/batching.rs)"]
    end
    
    subgraph "3. Feedback Collection"
        FeedbackHandler["feedback_handler<br/>(crates/tensorzero-core/src/endpoints/feedback/mod.rs)"]
        FeedbackTables["BooleanMetricFeedback<br/>FloatMetricFeedback<br/>DemonstrationFeedback"]
    end
    
    subgraph "4. Dataset Management"
        DatasetTable["Datapoint table<br/>(ClickHouse/Postgres)"]
        DatasetAPI["Dataset API<br/>(crates/tensorzero-core/src/endpoints/datasets/mod.rs)"]
    end
    
    subgraph "5. Evaluation Pipeline"
        EvalCLI["evaluations CLI<br/>(crates/tensorzero-core/src/evaluations/mod.rs)"]
        Evaluators["Evaluators<br/>(exact_match, llm_judge, etc)"]
        EvalResults["InferenceEvaluationRun<br/>EvaluationResult tables"]
    end
    
    subgraph "6. Optimization System"
        RenderSamples["render_samples<br/>(optimization workflow)"]
        OptimizationJobs["Optimization Jobs<br/>(DICL, SFT, RFT, GEPA)"]
        NewVariants["New Variant Configs"]
    end
    
    subgraph "7. Experimentation"
        ExpConfig["ExperimentationConfig"]
        AdaptiveSampling["Adaptive Sampling<br/>(track-and-stop bandit)"]
        VariantWeights["Variant Weights"]
    end
    
    Client --> InferenceHandler
    InferenceHandler --> VariantSelection
    VariantSelection --> InferenceHandler
    InferenceHandler --> BatchWriters
    BatchWriters --> InferenceTable
    BatchWriters --> ModelInferenceTable
    
    Client --> FeedbackHandler
    FeedbackHandler --> BatchWriters
    BatchWriters --> FeedbackTables
    
    InferenceTable --> DatasetAPI
    FeedbackHandler --> DatasetAPI
    DatasetAPI --> DatasetTable
    
    DatasetTable --> EvalCLI
    EvalCLI --> Evaluators
    Evaluators --> EvalResults
    EvalResults --> FeedbackTables
    
    InferenceTable --> RenderSamples
    FeedbackTables --> RenderSamples
    DatasetTable --> RenderSamples
    RenderSamples --> OptimizationJobs
    OptimizationJobs --> NewVariants
    
    NewVariants --> ExpConfig
    FeedbackTables --> AdaptiveSampling
    EvalResults --> AdaptiveSampling
    AdaptiveSampling --> VariantWeights
    VariantWeights --> ExpConfig
    ExpConfig --> VariantSelection
```

**Sources:** [README.md:9-14](), [crates/tensorzero-core/src/endpoints/inference.rs:127-133](), [crates/tensorzero-core/src/endpoints/feedback/mod.rs:100-106]()

## Inference Data Collection (Hot Path)

Every inference request generates observability data that flows through a multi-stage pipeline before being written to storage.

### Request Processing

The gateway validates the request, samples a variant, handles templating, and routes to the provider [crates/tensorzero-core/src/endpoints/inference.rs:127-133](). The `inference_handler` function orchestrates this process [crates/tensorzero-core/src/endpoints/inference.rs:127-133]().

```mermaid
sequenceDiagram
    participant Client
    participant InferenceHandler as inference_handler
    participant Variant as Variant::infer
    participant Model as ModelConfig::infer
    participant Provider as InferenceProvider
    participant DBDelegate as DelegatingDatabaseConnection
    participant BatchWriter as BatchSender
    
    Client->>InferenceHandler: POST /inference
    InferenceHandler->>InferenceHandler: Generate inference_id<br/>Generate episode_id
    InferenceHandler->>InferenceHandler: Sample variant via<br/>ExperimentationConfig
    InferenceHandler->>Variant: infer(input, models, config)
    Variant->>Model: infer(ModelInferenceRequest)
    Model->>Provider: API call to model provider
    Provider-->>Model: ProviderInferenceResponse
    Model-->>Variant: ModelInferenceResponse
    Variant-->>InferenceHandler: InferenceResult
    
    Note over InferenceHandler: Construct database inserts
    InferenceHandler->>DBDelegate: insert_inference(ChatInferenceDatabaseInsert)
    DBDelegate->>BatchWriter: Send to batch writer
    InferenceHandler->>DBDelegate: insert_model_inferences(ModelInferenceDatabaseInsert)
    DBDelegate->>BatchWriter: Send to batch writer
    
    InferenceHandler-->>Client: InferenceResponse<br/>{inference_id, content, usage}
    
    Note over BatchWriter: Async batch write<br/>to ClickHouse/Postgres
```

**Sources:** [crates/tensorzero-core/src/endpoints/inference.rs:127-133](), [crates/tensorzero-core/src/variant/mod.rs:134-150](), [crates/tensorzero-core/src/model.rs:116-126]()

### Observability Data Structures

Three primary tables capture inference data:

| Table | Purpose | Key Fields |
| :--- | :--- | :--- |
| `ChatInference` / `JsonInference` | Top-level inference results | `id`, `function_name`, `variant_name`, `episode_id`, `input`, `output`, `processing_time_ms`, `tags` |
| `ModelInference` | Individual model provider calls | `id`, `inference_id`, `model_name`, `input_messages`, `output`, `usage`, `latency` |
| `ToolCall` | Tool invocations within inferences | `id`, `inference_id`, `name`, `arguments`, `result` |

The separation enables cost tracking via token usage in `ModelInference` [crates/tensorzero-core/src/model.rs:105-114]() and multi-model analysis for complex variants like `MixtureOfN` [crates/tensorzero-core/src/variant/mixture_of_n.rs]().

**Sources:** [crates/tensorzero-core/src/model.rs:105-114](), [crates/tensorzero-core/src/variant/mixture_of_n.rs](), [crates/tensorzero-core/src/inference/types/mod.rs:29-36]()

### Batch Writing and Caching

To handle high-volume inference workloads, TensorZero uses asynchronous batch writers. Additionally, the system supports high-performance caching via Valkey or ClickHouse [crates/tensorzero-core/src/cache.rs]().

```mermaid
graph LR
    subgraph "Inference Handlers (Multiple Threads)"
        Handler1["inference_handler thread 1"]
        Handler2["inference_handler thread 2"]
    end
    
    subgraph "Cache Layer (Hot Path)"
        Valkey["Valkey/Redis<br/>(TENSORZERO_VALKEY_URL)"]
    end
    
    subgraph "Batch Writer (Background Task)"
        Channel["mpsc::UnboundedChannel"]
        BatchBuffer["Batch Buffer"]
        Flusher["Periodic Flusher"]
    end
    
    subgraph "Persistence"
        CH["ClickHouse<br/>(Primary Data Store)"]
    end
    
    Handler1 <--> Valkey
    Handler1 -->|"send()"| Channel
    Handler2 -->|"send()"| Channel
    
    Channel --> BatchBuffer
    BatchBuffer -->|"flush_interval_ms"| CH
    Flusher -->|"INSERT batch"| CH
```

**Sources:** [crates/tensorzero-core/src/cache.rs](), [crates/tensorzero-core/src/endpoints/inference.rs:30-31](), [crates/tensorzero-core/src/db/clickhouse/batching.rs]()

## Feedback Collection

Feedback provides the signal for evaluation and optimization. Metrics must be defined in the `[metrics]` section of the configuration.

### Feedback API Flow

Feedback is submitted via the `/feedback` endpoint and linked to inferences or episodes [crates/tensorzero-core/src/endpoints/feedback/mod.rs:100-106](). The `feedback_handler` function processes these requests [crates/tensorzero-core/src/endpoints/feedback/mod.rs:100-106]().

```mermaid
sequenceDiagram
    participant Client
    participant FeedbackHandler as feedback_handler
    participant MetricConfig as Config::metrics
    participant DBDelegate as DelegatingDatabaseConnection
    participant FeedbackTable as Feedback Tables
    
    Client->>FeedbackHandler: POST /feedback<br/>{inference_id, metric_name, value}
    FeedbackHandler->>MetricConfig: Validate metric exists
    MetricConfig-->>FeedbackHandler: MetricConfig
    
    FeedbackHandler->>FeedbackHandler: Construct FeedbackRow
    FeedbackHandler->>DBDelegate: insert_feedback(feedback_row)
    DBDelegate->>FeedbackTable: INSERT INTO [type]MetricFeedback
    
    FeedbackHandler-->>Client: FeedbackResponse<br/>{feedback_id}
```

**Sources:** [crates/tensorzero-core/src/endpoints/feedback/mod.rs:100-106]()

## Dataset Management

Datasets bridge production data and evaluation by storing curated input-output pairs.

### Dataset Structure

Datasets use soft deletion via `stale_at` timestamps to enable reproducible evaluations. The `Datapoint` table stores these entries.

```mermaid
graph TB
    subgraph "Datapoint Sources"
        Manual["Manual Creation<br/>(UI / CLI)"]
        FromInference["From Inference<br/>(POST /datasets/create_datapoint)"]
    end
    
    subgraph "Storage"
        DatapointTable["Datapoint table<br/>(stale_at for versioning)"]
    end
    
    Manual --> DatapointTable
    FromInference --> DatapointTable
```

**Sources:** [crates/tensorzero-core/src/db/datasets.rs]()

## Optimization and Experimentation

Optimization creates improved variants using feedback data, while experimentation controls their rollout.

### Optimization Workflows

TensorZero supports several optimization strategies:
- **DICL (Dynamic In-Context Learning)**: Uses embeddings to retrieve relevant historical examples [crates/tensorzero-core/src/variant/dicl.rs]().
- **GEPA (Genetic Evolutionary Pareto Algorithm)**: Evolves prompt templates.
- **Fine-tuning (SFT/RFT)**: Supervised or Reinforcement fine-tuning.

### Experimentation and A/B Testing

Variants are sampled based on the `experimentation` configuration of a function.

- **Static**: Fixed weights (e.g., 80/20 split).
- **Adaptive**: Uses a bandit algorithm to shift traffic toward variants with better feedback metrics.
- **Namespaces**: Scopes experiments to specific user segments.

**Sources:** [crates/tensorzero-core/src/variant/dicl.rs](), [crates/tensorzero-core/src/experimentation.rs]()

---

# Page: Gateway Service

# Gateway Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/durable-tools/src/tensorzero_client/client_ext.rs](crates/durable-tools/src/tensorzero_client/client_ext.rs)
- [crates/evaluations/src/lib.rs](crates/evaluations/src/lib.rs)
- [crates/evaluations/src/types.rs](crates/evaluations/src/types.rs)
- [crates/evaluations/tests/e2e/tests.rs](crates/evaluations/tests/e2e/tests.rs)
- [crates/gateway/src/main.rs](crates/gateway/src/main.rs)
- [crates/gateway/src/router.rs](crates/gateway/src/router.rs)
- [crates/gateway/tests/auth.rs](crates/gateway/tests/auth.rs)
- [crates/tensorzero-auth/Cargo.toml](crates/tensorzero-auth/Cargo.toml)
- [crates/tensorzero-auth/src/middleware.rs](crates/tensorzero-auth/src/middleware.rs)
- [crates/tensorzero-client/Cargo.toml](crates/tensorzero-client/Cargo.toml)
- [crates/tensorzero-client/src/lib.rs](crates/tensorzero-client/src/lib.rs)
- [crates/tensorzero-core/src/client/mod.rs](crates/tensorzero-core/src/client/mod.rs)
- [crates/tensorzero-core/src/db/clickhouse/deployment_queries.rs](crates/tensorzero-core/src/db/clickhouse/deployment_queries.rs)
- [crates/tensorzero-core/src/db/postgres/deployment_queries.rs](crates/tensorzero-core/src/db/postgres/deployment_queries.rs)
- [crates/tensorzero-core/src/howdy.rs](crates/tensorzero-core/src/howdy.rs)
- [crates/tensorzero-core/src/rate_limiting/rate_limiting_manager.rs](crates/tensorzero-core/src/rate_limiting/rate_limiting_manager.rs)
- [crates/tensorzero-core/src/relay.rs](crates/tensorzero-core/src/relay.rs)
- [crates/tensorzero-core/src/utils/gateway.rs](crates/tensorzero-core/src/utils/gateway.rs)
- [crates/tensorzero-core/tests/e2e/feedback.rs](crates/tensorzero-core/tests/e2e/feedback.rs)
- [crates/tensorzero-core/tests/e2e/howdy.rs](crates/tensorzero-core/tests/e2e/howdy.rs)
- [crates/tensorzero-core/tests/e2e/mcp/list_tools.rs](crates/tensorzero-core/tests/e2e/mcp/list_tools.rs)
- [crates/tensorzero-core/tests/e2e/mcp/mod.rs](crates/tensorzero-core/tests/e2e/mcp/mod.rs)
- [crates/tensorzero-mcp/src/handler.rs](crates/tensorzero-mcp/src/handler.rs)
- [crates/tensorzero-mcp/src/lib.rs](crates/tensorzero-mcp/src/lib.rs)
- [crates/tensorzero-optimizers/Cargo.toml](crates/tensorzero-optimizers/Cargo.toml)
- [crates/tensorzero-optimizers/src/gepa/evaluate.rs](crates/tensorzero-optimizers/src/gepa/evaluate.rs)
- [crates/tensorzero-optimizers/tests/common/mod.rs](crates/tensorzero-optimizers/tests/common/mod.rs)

</details>



## Purpose and Scope

The Gateway Service is the main orchestration layer of TensorZero, responsible for accepting inference requests, routing them through the core engine, and managing the lifecycle of system components. This document covers the gateway's initialization, state management, and operational modes. For information about specific API endpoints and request routing, see [Request Routing and API Endpoints](#3.2). For authentication and rate limiting mechanisms, see [Authentication and Rate Limiting](#3.3).

## Architecture Overview

The Gateway Service operates as either a standalone HTTP server or an embedded in-process gateway. Both modes share the same core infrastructure but differ in how they accept requests.

**Gateway Service Architecture**

```mermaid
graph TB
    subgraph "Entry Points"
        MainBinary["main() in gateway/src/main.rs"]
        EmbeddedClient["ClientBuilder::build() in embedded mode"]
    end
    
    subgraph "Gateway Handle"
        GatewayHandle["GatewayHandle"]
        AppStateData["SwappableAppStateData"]
        DropLogic["Drop Handler with cleanup"]
    end
    
    subgraph "HTTP Server (Standalone Mode Only)"
        AxumServer["axum::serve with TcpListener"]
        AxumRouter["Router from router::build_axum_router()"]
    end
    
    subgraph "Core State"
        Config["Arc<Config>"]
        ClickHouseConn["ClickHouseConnectionInfo"]
        PostgresConn["PostgresConnectionInfo"]
        ValkeyConn["ValkeyConnectionInfo"]
        HttpClient["TensorzeroHttpClient"]
        CacheManager["CacheManager"]
        RateLimitManager["RateLimitingManager"]
        ShutdownToken["CancellationToken"]
    end
    
    MainBinary -->|creates| GatewayHandle
    EmbeddedClient -->|creates| GatewayHandle
    GatewayHandle -->|contains| AppStateData
    GatewayHandle -->|contains| DropLogic
    
    MainBinary -->|spawns| AxumServer
    AxumServer -->|uses| AxumRouter
    AxumRouter -->|accesses| AppStateData
    
    AppStateData -->|owns| Config
    AppStateData -->|owns| ClickHouseConn
    AppStateData -->|owns| PostgresConn
    AppStateData -->|owns| ValkeyConn
    AppStateData -->|owns| HttpClient
    AppStateData -->|owns| CacheManager
    AppStateData -->|owns| RateLimitManager
    AppStateData -->|owns| ShutdownToken
```

Sources: [crates/gateway/src/main.rs:1-125](), [crates/tensorzero-core/src/utils/gateway.rs:1-200](), [crates/tensorzero-core/src/client/mod.rs:52-72]()

## Initialization Sequence

The gateway initialization follows a multi-stage process that sets up observability, loads configuration (either from disk or database), establishes database connections, and initializes the application state.

**Gateway Startup Flow**

```mermaid
sequenceDiagram
    participant Main as main()
    participant Args as GatewayArgs
    participant Observability as observability::setup
    participant ConfigLoader as load_startup_config
    participant GH as GatewayHandle::new
    participant DB as Database Setup
    participant State as SwappableAppStateData
    participant Server as axum::serve
    
    Main->>Args: parse CLI args
    Main->>Observability: setup_observability(log_format)
    Note over Observability: Initialize tracing and metrics
    
    alt config_file provided
        Main->>ConfigLoader: load_config_from_path_glob
        ConfigLoader-->>Main: StartupConfig (glob)
    else ENABLE_CONFIG_IN_DATABASE flag
        Main->>ConfigLoader: load_startup_config_from_database
        ConfigLoader-->>Main: StartupConfig (postgres)
    end
    
    Main->>Observability: setup_metrics(config)
    
    Main->>GH: GatewayHandle::new(config, tools, whitelist)
    GH->>DB: setup_clickhouse(config, url)
    DB-->>GH: ClickHouseConnectionInfo
    GH->>DB: setup_postgres(config, url)
    DB-->>GH: PostgresConnectionInfo
    GH->>DB: setup_valkey(url)
    DB-->>GH: ValkeyConnectionInfo
    GH->>State: new_with_database_and_http_client()
    State-->>GH: SwappableAppStateData
    GH-->>Main: GatewayHandle
    
    Main->>Server: axum::serve(listener, router)
    Server->>Server: with_graceful_shutdown(token)
```

Sources: [crates/gateway/src/main.rs:73-125](), [crates/gateway/src/main.rs:150-176](), [crates/tensorzero-core/src/utils/gateway.rs:227-492]()

### Startup Stages

#### 1. CLI Argument Parsing
The gateway accepts several command-line arguments defined in `GatewayArgs`:
- `--config-file <path>`: Path to configuration.
- `--default-config`: Use empty default configuration.
- `--bind-address <addr>`: Socket address (default: `0.0.0.0:3000`).
- `--log-format <format>`: JSON or Pretty logs.

Sources: [crates/gateway/src/main.rs:43-44]()

#### 2. Configuration Loading
TensorZero can load its configuration from two primary sources:
- **Local Filesystem**: Loaded via `load_config_from_path_glob` [crates/gateway/src/main.rs:178-180]().
- **Postgres Database**: If the `ENABLE_CONFIG_IN_DATABASE` feature flag is set, it uses `load_startup_config_from_database` [crates/gateway/src/main.rs:150-152](). This requires at least 15 simultaneous connections to parallelize snapshot loading [crates/gateway/src/main.rs:161-163]().

#### 3. Database Connections
The gateway establishes connections to three critical backends:
- **ClickHouse**: Primary store for observability and analytics [crates/tensorzero-core/src/utils/gateway.rs:606-610]().
- **Postgres**: Transactional data, authentication, and rate limiting [crates/tensorzero-core/src/utils/gateway.rs:645-650]().
- **Valkey/Redis**: High-performance caching and distributed rate limiting [crates/tensorzero-core/src/utils/gateway.rs:750-755]().

Sources: [crates/tensorzero-core/src/utils/gateway.rs:606-775]()

## AppStateData Structure

`SwappableAppStateData` is the core state container cloned into each Axum request handler. It contains all shared resources needed for request processing. The `ArcSwap` mechanism allows for atomic hot-swapping of configuration without restarting the service.

**SwappableAppStateData Fields**

| Field | Type | Purpose |
|-------|------|---------|
| `config` | `Arc<Config>` | Active configuration (functions, variants, models) |
| `http_client` | `TensorzeroHttpClient` | Shared client for provider API calls |
| `clickhouse_connection_info` | `ClickHouseConnectionInfo` | ClickHouse connection with batch writer |
| `postgres_connection_info` | `PostgresConnectionInfo` | Postgres connection pool |
| `cache_manager` | `CacheManager` | Manages inference response caching |
| `rate_limiting_manager` | `Arc<RateLimitingManager>` | Manages token buckets for rate limiting |
| `shutdown_token` | `CancellationToken` | Signals shutdown to background tasks |

Sources: [crates/tensorzero-core/src/utils/gateway.rs:163-199]()

## Operational Modes

The gateway can operate in two distinct modes:

### HTTP Gateway Mode
The gateway runs as a standalone Axum server. It builds a router via `router::build_axum_router()` [crates/gateway/src/router.rs:39-44]() and serves it using `axum::serve`. It handles standard HTTP endpoints like `/inference`, `/feedback`, and OpenAI-compatible routes.

Sources: [crates/tensorzero-core/src/client/mod.rs:53-53](), [crates/gateway/src/router.rs:39-44]()

### Embedded Gateway Mode
The gateway logic is used as a library (crate) within another Rust application. Requests are processed via direct function calls to the core engine rather than over the network. This mode is used by the TensorZero Rust client when configured with an embedded gateway.

Sources: [crates/tensorzero-core/src/client/mod.rs:54-58]()

## Lifecycle Management

### Graceful Shutdown
The gateway implements a coordinated shutdown sequence to ensure no data loss:
1. **Signal Received**: `SIGTERM` or `SIGINT` is caught [crates/gateway/src/main.rs:17-17]().
2. **Server Stop**: Axum stops accepting new requests but waits for in-flight ones to finish.
3. **Batch Flush**: The `GatewayHandle` drop logic ensures ClickHouse and Postgres batch writers flush all pending observability data to disk [crates/tensorzero-core/src/utils/gateway.rs:74-160]().
4. **Task Completion**: `deferred_tasks` (TaskTracker) waits for background observability tasks to complete.

Sources: [crates/tensorzero-core/src/utils/gateway.rs:74-160]()

## Child Pages
For more specific details, see the following sub-pages:
- [Gateway Application](#3.1) — Detailed startup sequence, state management, and mode differences.
- [Request Routing and API Endpoints](#3.2) — Axum router structure and specific endpoint behavior.
- [Authentication and Rate Limiting](#3.3) — Implementation of security and traffic control.
- [MCP Server](#3.4) — Details on the Model Context Protocol server embedded within the gateway.

---

# Page: Gateway Application

# Gateway Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/durable-tools/src/tensorzero_client/client_ext.rs](crates/durable-tools/src/tensorzero_client/client_ext.rs)
- [crates/evaluations/src/lib.rs](crates/evaluations/src/lib.rs)
- [crates/evaluations/src/types.rs](crates/evaluations/src/types.rs)
- [crates/evaluations/tests/e2e/tests.rs](crates/evaluations/tests/e2e/tests.rs)
- [crates/gateway/src/cli.rs](crates/gateway/src/cli.rs)
- [crates/gateway/src/main.rs](crates/gateway/src/main.rs)
- [crates/tensorzero-client/src/lib.rs](crates/tensorzero-client/src/lib.rs)
- [crates/tensorzero-core/src/client/mod.rs](crates/tensorzero-core/src/client/mod.rs)
- [crates/tensorzero-core/src/config/mod.rs](crates/tensorzero-core/src/config/mod.rs)
- [crates/tensorzero-core/src/config/path.rs](crates/tensorzero-core/src/config/path.rs)
- [crates/tensorzero-core/src/config/span_map.rs](crates/tensorzero-core/src/config/span_map.rs)
- [crates/tensorzero-core/src/config/tests.rs](crates/tensorzero-core/src/config/tests.rs)
- [crates/tensorzero-core/src/config/unwritten.rs](crates/tensorzero-core/src/config/unwritten.rs)
- [crates/tensorzero-core/src/db/clickhouse/deployment_queries.rs](crates/tensorzero-core/src/db/clickhouse/deployment_queries.rs)
- [crates/tensorzero-core/src/db/postgres/deployment_queries.rs](crates/tensorzero-core/src/db/postgres/deployment_queries.rs)
- [crates/tensorzero-core/src/db/postgres/file_writes.rs](crates/tensorzero-core/src/db/postgres/file_writes.rs)
- [crates/tensorzero-core/src/db/postgres/function_config_writes.rs](crates/tensorzero-core/src/db/postgres/function_config_writes.rs)
- [crates/tensorzero-core/src/db/postgres/stored_config_writes.rs](crates/tensorzero-core/src/db/postgres/stored_config_writes.rs)
- [crates/tensorzero-core/src/howdy.rs](crates/tensorzero-core/src/howdy.rs)
- [crates/tensorzero-core/src/rate_limiting/rate_limiting_manager.rs](crates/tensorzero-core/src/rate_limiting/rate_limiting_manager.rs)
- [crates/tensorzero-core/src/utils/gateway.rs](crates/tensorzero-core/src/utils/gateway.rs)
- [crates/tensorzero-core/tests/e2e/db/config_queries.rs](crates/tensorzero-core/tests/e2e/db/config_queries.rs)
- [crates/tensorzero-core/tests/e2e/feedback.rs](crates/tensorzero-core/tests/e2e/feedback.rs)
- [crates/tensorzero-core/tests/e2e/howdy.rs](crates/tensorzero-core/tests/e2e/howdy.rs)
- [crates/tensorzero-node/lib/bindings/ResolvedTomlPathDirectory.ts](crates/tensorzero-node/lib/bindings/ResolvedTomlPathDirectory.ts)
- [crates/tensorzero-optimizers/src/gepa/evaluate.rs](crates/tensorzero-optimizers/src/gepa/evaluate.rs)
- [crates/tensorzero-optimizers/tests/common/mod.rs](crates/tensorzero-optimizers/tests/common/mod.rs)

</details>



## Purpose and Scope

This document describes the TensorZero gateway application, which serves as the main entry point and orchestration layer for the system. It covers the `main.rs` entry point, the application startup sequence, the `AppStateData` structure that holds runtime state, and lifecycle management including graceful shutdown. For information about HTTP routing and API endpoints, see [Request Routing and API Endpoints](#3.2). For authentication and rate limiting implementation, see [Authentication and Rate Limiting](#3.3).

---

## Gateway Deployment Modes

The TensorZero gateway can operate in two distinct modes: **HTTP Gateway Mode** and **Embedded Gateway Mode**.

### HTTP Gateway Mode

**HTTP Gateway Mode** runs as a standalone HTTP server using Axum, listening on a socket address (default `0.0.0.0:3000`). This is the standard deployment mode for production systems where clients make HTTP requests to the gateway.

The gateway binary is launched via `gateway/src/main.rs` and accepts configuration through:
- Command-line arguments (parsed via `GatewayArgs`) [[crates/gateway/src/main.rs:43]]()
- Environment variables (`TENSORZERO_CLICKHOUSE_URL`, `TENSORZERO_POSTGRES_URL`, etc.) [[crates/gateway/src/main.rs:55]]()
- Configuration file specified with `--config-file` or `--default-config` [[crates/gateway/src/main.rs:73-125]]()

**Startup sequence in HTTP mode:**

```mermaid
sequenceDiagram
    participant Main as "main() / run()"
    participant Args as "GatewayArgs"
    participant Config as "Config / UnwrittenConfig"
    participant Handle as "GatewayHandle"
    participant Router as "Axum Router"
    participant Server as "Axum Server"

    Main->>Args: "GatewayArgs::parse()"
    Main->>Main: "observability::setup_observability()"
    Main->>Config: "load_startup_config()"
    Main->>Handle: "GatewayHandle::new()"
    Handle->>Handle: "setup_clickhouse()"
    Handle->>Handle: "setup_postgres()"
    Handle->>Handle: "setup_valkey()"
    Main->>Router: "build_axum_router()"
    Main->>Server: "axum::serve()"
    Note over Server: "Runs until signal::ctrl_c() or SIGTERM"
```
Sources: [crates/gateway/src/main.rs:119-524]()

### Embedded Gateway Mode

**Embedded Gateway Mode** runs the gateway logic in-process without launching an HTTP server. This mode is used by:
- Python and Node.js clients (via native bindings)
- Batch processing jobs and optimizers
- CLI tools and evaluation system

In embedded mode, the same `GatewayHandle` is constructed but no Axum server is started. Instead, inference and feedback functions are called directly through `ClientBuilder::build()` creating a `Client` with `ClientMode::EmbeddedGateway`. [[crates/tensorzero-core/src/client/mod.rs:52-58]]()

**Embedded mode architecture:**

```mermaid
graph TB
    subgraph "ClientApplicationProcess [Client Application Process]"
        ClientCode["Client Code (Python, Rust, etc)"]
        ClientAPI["Client API: inference(), feedback()"]
        EmbeddedGateway["EmbeddedGateway (GatewayHandle)"]
        CoreLogic["Core Engine (Inference, Providers, Cache)"]
    end
    
    subgraph "ExternalServices [External Services]"
        LLMProviders["LLM Providers"]
        ClickHouse["ClickHouse DB"]
        Postgres["Postgres DB"]
    end
    
    ClientCode -->|Direct function calls| ClientAPI
    ClientAPI -->|No HTTP overhead| EmbeddedGateway
    EmbeddedGateway -->|In-process| CoreLogic
    CoreLogic -->|HTTP| LLMProviders
    CoreLogic -->|HTTP/TCP| ClickHouse
    CoreLogic -->|TCP| Postgres
```
Sources: [crates/tensorzero-core/src/client/mod.rs:54-74](), [crates/tensorzero-core/src/client/mod.rs:323-325](), [crates/tensorzero-core/src/client/mod.rs:549-663]()

**Key difference:** In embedded mode, there is no HTTP round-trip between client and gateway. All processing happens in the same process, eliminating network latency and serialization overhead. This makes embedded mode ideal for high-throughput batch jobs.

Sources: [crates/tensorzero-core/src/client/mod.rs:52-58]()

---

## Application Startup Sequence

The gateway application starts in the `main()` function at [[crates/gateway/src/main.rs:119-125]](), which delegates to the async `run()` function.

### Startup Flow Diagram

```mermaid
graph TB
    Start["main()"] --> ParseArgs["Parse GatewayArgs (cli::GatewayArgs)"]
    ParseArgs --> SetupObs["Setup observability: observability::setup_observability()"]
    SetupObs --> EarlyExit{"Early exit commands?"}
    
    EarlyExit -->|create-api-key| CreateKey["handle_create_api_key()"]
    EarlyExit -->|disable-api-key| DisableKey["handle_disable_api_key()"]
    EarlyExit -->|run-clickhouse-migrations| CHMigrate["manual_run_clickhouse_migrations()"]
    EarlyExit -->|run-postgres-migrations| PGMigrate["manual_run_postgres_migrations()"]
    EarlyExit -->|validate-and-exit| Validate["Validate config only"]
    
    EarlyExit -->|None| LoadConfig["Load Config: load_startup_config()"]
    LoadConfig --> SetupMetrics["Setup metrics: observability::setup_metrics()"]
    SetupMetrics --> SetupOTLP{"OTLP traces enabled?"}
    SetupOTLP -->|Yes| EnableOTLP["Enable OpenTelemetry"]
    SetupOTLP -->|No| SkipOTLP["Skip OTLP"]
    
    EnableOTLP --> InitHandle["GatewayHandle::new()"]
    SkipOTLP --> InitHandle
    InitHandle --> SpawnAutopilot["spawn_autopilot_worker_if_configured()"]
    SpawnAutopilot --> BuildRouter["build_axum_router()"]
    BuildRouter --> BindSocket["Bind to SocketAddr"]
    BindSocket --> StartServer["axum::serve() with graceful_shutdown()"]
    StartServer --> Running["Gateway Running"]
    
    CreateKey --> Exit["ExitCode"]
    DisableKey --> Exit
    CHMigrate --> Exit
    PGMigrate --> Exit
    Validate --> Exit
```
Sources: [crates/gateway/src/main.rs:127-524]()

### Configuration Loading

Configuration is loaded using one of three approaches:

1.  **Default config** (`--default-config` flag): Creates an empty configuration with only built-in default functions available. [[crates/gateway/src/main.rs:88-100]]()
2.  **Config file** (`--config-file <path>` flag): Loads configuration from `tensorzero.toml` file(s). The path can be a glob pattern (e.g., `config/*.toml`), resolved via `ConfigFileGlob::new_from_path()`. [[crates/gateway/src/main.rs:79-86]]()
3.  **Database Config**: If the `ENABLE_CONFIG_IN_DATABASE` feature flag is set and `TENSORZERO_POSTGRES_URL` is present, the gateway can boot from configuration stored in Postgres. [[crates/gateway/src/main.rs:111-121]]()

The configuration is validated during loading. If validation fails, the error is printed and the gateway exits with `ExitCode::FAILURE`.

Sources: [crates/gateway/src/main.rs:182-219](), [crates/gateway/src/main.rs:111-121]()

### Database Initialization

The gateway initializes connections to three optional databases:

| Database | Environment Variable | Purpose | When Enabled |
|----------|---------------------|---------|--------------|
| **ClickHouse** | `TENSORZERO_CLICKHOUSE_URL` | Observability data (inferences, feedback, metrics) | When URL is set or `gateway.observability.enabled = true` |
| **Postgres** | `TENSORZERO_POSTGRES_URL` | Authentication, rate limiting, configuration | When URL is set |
| **Valkey** | `TENSORZERO_VALKEY_URL` | Cache for rate limiting tokens and inference responses | When URL is set |

Database connections are initialized inside `GatewayHandle::new()`, which calls utility functions in `tensorzero_core::utils::gateway`:
- `setup_clickhouse()` [[crates/tensorzero-core/src/utils/gateway.rs:606]]()
- `setup_postgres()` [[crates/tensorzero-core/src/utils/gateway.rs:700]]()
- `setup_valkey()` [[crates/tensorzero-core/src/utils/gateway.rs:767]]()

Sources: [crates/tensorzero-core/src/utils/gateway.rs:227-247]()

---

## AppStateData Structure

The `AppStateData` struct holds all runtime state for the gateway. It is the single source of truth for configuration, database connections, caches, and runtime managers. It is wrapped in `SwappableAppStateData` (using `ArcSwap`) to allow atomic configuration hot-swaps. [[crates/tensorzero-core/src/utils/gateway.rs:133-142]]()

### AppStateData Fields

```mermaid
classDiagram
    class AppStateData {
        +Arc~Config~ config
        +TensorzeroHttpClient http_client
        +ClickHouseConnectionInfo clickhouse_connection_info
        +PostgresConnectionInfo postgres_connection_info
        +ValkeyConnectionInfo valkey_connection_info
        +ValkeyConnectionInfo valkey_cache_connection_info
        +CacheManager cache_manager
        +TaskTracker deferred_tasks
        +Option~Cache~ auth_cache
        +Option~Arc~AutopilotClient~~ autopilot_client
        +Arc~RateLimitingManager~ rate_limiting_manager
        +CancellationToken shutdown_token
        +PrimaryDatastore primary_datastore
    }
    
    class Config {
        +GatewayConfig gateway
        +HashMap functions
        +HashMap models
        +HashMap embedding_models
        +HashMap metrics
        +HashMap tools
        +HashMap evaluations
        +TemplateConfig templates
        +Option~ObjectStoreInfo~ object_store_info
        +ProviderTypesConfig provider_types
        +HashMap optimizers
        +PostgresConfig postgres
        +RateLimitingConfig rate_limiting
        +AutopilotConfig autopilot
        +SnapshotHash hash
        +Vec~ConfigLoadingError~ loading_errors
    }
    
    class ClickHouseConnectionInfo {
        +ClickHouseClient client
        +Option~BatchSender~ batcher
    }
    
    class RateLimitingManager {
        +HashMap token_pools
        +RateLimitBackend backend
    }
    
    AppStateData --> Config
    AppStateData --> ClickHouseConnectionInfo
    AppStateData --> RateLimitingManager
```
Sources: [crates/tensorzero-core/src/utils/gateway.rs:163-198](), [crates/tensorzero-core/src/config/mod.rs:148-170]()

**Key fields:**

-   **`config`**: The parsed `tensorzero.toml` configuration. [[crates/tensorzero-core/src/utils/gateway.rs:164]]()
-   **`clickhouse_connection_info`**: Connection to ClickHouse for observability. Includes a batch writer for high-throughput inserts. [[crates/tensorzero-core/src/utils/gateway.rs:171]]()
-   **`postgres_connection_info`**: Connection pool to Postgres. Used for authentication and rate limiting. [[crates/tensorzero-core/src/utils/gateway.rs:173]]()
-   **`deferred_tasks`**: A `TaskTracker` that holds references to background tasks. On shutdown, the gateway waits for these tasks to complete. [[crates/tensorzero-core/src/utils/gateway.rs:178]]()
-   **`rate_limiting_manager`**: Manages token pools for rate limiting, stored inside `LiveState` for atomic swaps. [[crates/tensorzero-core/src/utils/gateway.rs:152]]()

Sources: [crates/tensorzero-core/src/utils/gateway.rs:163-198]()

---

## GatewayHandle and Lifecycle Management

The `GatewayHandle` struct wraps `AppStateData` and manages the gateway's lifecycle. It is designed to be the single owner of the application state; dropping the handle triggers the graceful shutdown sequence. [[crates/tensorzero-core/src/utils/gateway.rs:82-86]]()

### Graceful Shutdown Sequence

When the gateway receives a shutdown signal or the `GatewayHandle` is dropped, it performs the following steps:

1.  **Cancel Token**: `shutdown_token.cancel()` is called to signal background tasks to stop. [[crates/tensorzero-core/src/utils/gateway.rs:92]]()
2.  **Stop Accepting**: Axum stops accepting new HTTP requests. [[crates/gateway/src/main.rs:480-486]]()
3.  **Wait for In-flight**: The server waits for existing requests to finish. [[crates/gateway/src/main.rs:610-624]]()
4.  **Flush Batch Writers**: The `Drop` implementation for `GatewayHandle` waits for ClickHouse and Postgres batch writers to finish writing. It uses `tokio::task::block_in_place` to wait on the `TaskTracker`. [[crates/tensorzero-core/src/utils/gateway.rs:114-120]]()
5.  **Clean up Resources**: All database connection pools and caches are dropped. [[crates/tensorzero-core/src/utils/gateway.rs:105]]()

Sources: [crates/gateway/src/main.rs:471-524](), [crates/tensorzero-core/src/utils/gateway.rs:88-131]()

### DropWrapper for Embedded Mode

In embedded mode (e.g., Python bindings via PyO3), the `GatewayHandle` might be dropped when the Python GIL is held or when no Tokio runtime is active. The `drop_wrapper` field allows providing a custom function to handle these environment-specific requirements before executing the standard shutdown logic. [[crates/tensorzero-core/src/utils/gateway.rs:65]](), [[crates/tensorzero-core/src/utils/gateway.rs:125-130]]()

Sources: [crates/tensorzero-core/src/utils/gateway.rs:65](), [crates/tensorzero-core/src/utils/gateway.rs:125-130]()

---

## Global Allocator

The gateway uses `MiMalloc` as its global allocator for high-performance memory management, which is particularly effective for the high-concurrency async workloads handled by the gateway. [[crates/gateway/src/main.rs:45-46]]()

Sources: [crates/gateway/src/main.rs:45-46]()

---

# Page: Request Routing and API Endpoints

# Request Routing and API Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/gateway/src/router.rs](crates/gateway/src/router.rs)
- [crates/gateway/tests/auth.rs](crates/gateway/tests/auth.rs)
- [crates/tensorzero-auth/Cargo.toml](crates/tensorzero-auth/Cargo.toml)
- [crates/tensorzero-auth/src/middleware.rs](crates/tensorzero-auth/src/middleware.rs)
- [crates/tensorzero-client/Cargo.toml](crates/tensorzero-client/Cargo.toml)
- [crates/tensorzero-core/src/endpoints/batch_inference.rs](crates/tensorzero-core/src/endpoints/batch_inference.rs)
- [crates/tensorzero-core/src/endpoints/feedback/mod.rs](crates/tensorzero-core/src/endpoints/feedback/mod.rs)
- [crates/tensorzero-core/src/endpoints/inference.rs](crates/tensorzero-core/src/endpoints/inference.rs)
- [crates/tensorzero-core/src/error/mod.rs](crates/tensorzero-core/src/error/mod.rs)
- [crates/tensorzero-core/src/inference/types/mod.rs](crates/tensorzero-core/src/inference/types/mod.rs)
- [crates/tensorzero-core/src/observability/internal_metrics.rs](crates/tensorzero-core/src/observability/internal_metrics.rs)
- [crates/tensorzero-core/src/relay.rs](crates/tensorzero-core/src/relay.rs)
- [crates/tensorzero-core/tests/e2e/db/batch_inference_endpoint_internals.rs](crates/tensorzero-core/tests/e2e/db/batch_inference_endpoint_internals.rs)
- [crates/tensorzero-core/tests/e2e/db/model_inference_queries.rs](crates/tensorzero-core/tests/e2e/db/model_inference_queries.rs)
- [crates/tensorzero-core/tests/e2e/db/model_provider_statistics_queries.rs](crates/tensorzero-core/tests/e2e/db/model_provider_statistics_queries.rs)
- [crates/tensorzero-core/tests/e2e/db/postgres/pooled_inference_writes.rs](crates/tensorzero-core/tests/e2e/db/postgres/pooled_inference_writes.rs)
- [crates/tensorzero-core/tests/e2e/mcp/list_tools.rs](crates/tensorzero-core/tests/e2e/mcp/list_tools.rs)
- [crates/tensorzero-core/tests/e2e/mcp/mod.rs](crates/tensorzero-core/tests/e2e/mcp/mod.rs)
- [crates/tensorzero-mcp/src/handler.rs](crates/tensorzero-mcp/src/handler.rs)
- [crates/tensorzero-mcp/src/lib.rs](crates/tensorzero-mcp/src/lib.rs)
- [crates/tensorzero-optimizers/Cargo.toml](crates/tensorzero-optimizers/Cargo.toml)
- [docs/deployment/valkey-redis.mdx](docs/deployment/valkey-redis.mdx)
- [docs/experimentation/scope-experiments-with-namespaces.mdx](docs/experimentation/scope-experiments-with-namespaces.mdx)
- [docs/gateway/api-reference/batch-inference.mdx](docs/gateway/api-reference/batch-inference.mdx)
- [docs/gateway/api-reference/inference-openai-compatible.mdx](docs/gateway/api-reference/inference-openai-compatible.mdx)
- [docs/gateway/api-reference/inference.mdx](docs/gateway/api-reference/inference.mdx)
- [docs/gateway/configuration-reference.mdx](docs/gateway/configuration-reference.mdx)
- [docs/gateway/data-model.mdx](docs/gateway/data-model.mdx)
- [docs/gateway/guides/inference-caching.mdx](docs/gateway/guides/inference-caching.mdx)
- [docs/gateway/guides/tool-use.mdx](docs/gateway/guides/tool-use.mdx)

</details>



This document describes the HTTP request routing system in the TensorZero Gateway, including the available API endpoints, request flow, and routing architecture. The Gateway is built on the Axum web framework and provides multiple endpoint categories for inference, feedback, batch processing, OpenAI compatibility, and internal operations.

For information about the Gateway application lifecycle and startup sequence, see [Gateway Application](#3.1). For authentication and rate limiting details, see [Authentication and Rate Limiting](#3.3).

## Router Architecture

The TensorZero Gateway uses [Axum](https://github.com/tokio-rs/axum) as its HTTP framework, providing a type-safe routing system with middleware support. The router is constructed during Gateway startup and binds to the configured address (default `[::]:3000`).

Title: Gateway Router Construction and Middleware
```mermaid
graph TB
    subgraph "Gateway Startup"
        Main["main.rs::main"]
        BuildRouter["router::build_axum_router"]
        Listener["TcpListener::bind"]
    end
    
    subgraph "Router Components"
        Router["Axum Router"]
        Middleware["Middleware Layers"]
        Routes["Route Handlers"]
        State["SwappableAppStateData"]
    end
    
    subgraph "Middleware Stack"
        Compression["RequestDecompressionLayer<br/>(gzip, br, zstd)"]
        Logging["request_logging_middleware"]
        Auth["tensorzero_auth_middleware<br/>(optional)"]
        Cancellation["possibly_prevent_request_cancellation"]
    end
    
    Main --> BuildRouter
    BuildRouter --> Router
    Main --> Listener
    
    Router --> Middleware
    Router --> Routes
    Router --> State
    
    Middleware --> Compression
    Middleware --> Logging
    Middleware --> Auth
    Middleware --> Cancellation
```

The router is built in `build_axum_router()` [crates/gateway/src/router.rs:39-104](), which takes a `base_path` parameter to support custom API path prefixes [docs/gateway/configuration-reference.mdx:63-70](). It also nests the MCP (Model Context Protocol) router to serve observability data via tools [crates/gateway/src/router.rs:55-65]().

Sources: [crates/gateway/src/router.rs:39-104](), [docs/gateway/configuration-reference.mdx:70-83](), [crates/tensorzero-mcp/src/lib.rs:25-53]()

## Core API Endpoints

The Gateway exposes several categories of endpoints, each serving a different purpose in the TensorZero system.

### Endpoint Categories

| Category | Base Path | Purpose | Authentication |
|----------|-----------|---------|----------------|
| Inference | `/inference` | Single inference requests (chat, json, etc.) | Optional (API key) |
| Batch | `/batch_inference` | Async batch operations (submit/poll) | Optional (API key) |
| Feedback | `/feedback` | Submit feedback for inferences | Optional (API key) |
| OpenAI Compatible | `/openai/v1/*` | OpenAI SDK compatibility layer | Optional (API key) |
| MCP | `/mcp` | Model Context Protocol server | Optional (API key) |
| Status/Health | `/status`, `/health` | Health check endpoints | No authentication |

Title: API Route Mapping to Handlers
```mermaid
graph LR
    Client["Client<br/>(SDK or HTTP)"]
    
    subgraph "Gateway Routes"
        InferenceEP["/inference"]
        BatchStartEP["/batch_inference (POST)"]
        BatchPollEP["/batch_inference/:id (GET)"]
        FeedbackEP["/feedback"]
        OpenAIEP["/openai/v1/*"]
        MCPEP["/mcp"]
        StatusEP["/status"]
    end
    
    subgraph "Code Entities"
        InferenceHandler["inference_handler"]
        BatchStartHandler["start_batch_inference_handler"]
        BatchPollHandler["poll_batch_inference_handler"]
        FeedbackHandler["feedback_handler"]
        OpenAIHandlers["OpenAI compatibility handlers"]
        MCPServer["TensorZeroMcpServer"]
        StatusHandler["status_handler"]
    end
    
    Client --> InferenceEP
    Client --> BatchStartEP
    Client --> BatchPollEP
    Client --> FeedbackEP
    Client --> OpenAIEP
    Client --> MCPEP
    Client --> StatusEP
    
    InferenceEP --> InferenceHandler
    BatchStartEP --> BatchStartHandler
    BatchPollEP --> BatchPollHandler
    FeedbackEP --> FeedbackHandler
    OpenAIEP --> OpenAIHandlers
    MCPEP --> MCPServer
    StatusEP --> StatusHandler
```

Sources: [crates/gateway/src/router.rs:46-65](), [crates/tensorzero-core/src/endpoints/inference.rs:84-150](), [crates/tensorzero-core/src/endpoints/batch_inference.rs:127-133]()

### Inference Endpoint

**Path:** `POST /inference`

The primary endpoint for single inference requests. It validates the request, samples a variant from the configured function, handles templating, and routes to the model provider [docs/gateway/api-reference/inference.mdx:7-14]().

**Handler:** `inference_handler` [crates/tensorzero-core/src/endpoints/inference.rs:233]() in `crates/tensorzero-core/src/endpoints/inference.rs`

**Key Parameters (`Params` struct):**
- `function_name` or `model_name`: Exactly one must be provided [crates/tensorzero-core/src/endpoints/inference.rs:89-91]().
- `input`: The messages or variables for the inference [crates/tensorzero-core/src/endpoints/inference.rs:101]().
- `stream`: Boolean to enable Server-Sent Events (SSE) [crates/tensorzero-core/src/endpoints/inference.rs:103]().
- `cache_options`: Controls `write_only`, `read_only`, `on`, or `off` modes [crates/tensorzero-core/src/endpoints/inference.rs:138]().
- `credentials`: Map for `dynamic::` credential resolution [crates/tensorzero-core/src/endpoints/inference.rs:140]().
- `dryrun`: If true, request is executed but not stored in ClickHouse/Postgres [crates/tensorzero-core/src/endpoints/inference.rs:112]().

Sources: [crates/tensorzero-core/src/endpoints/inference.rs:84-150](), [docs/gateway/api-reference/inference.mdx:7-20]()

### Batch Inference Endpoints

**Start Batch:** `POST /batch_inference`

Initiates a batch inference request. Unlike the synchronous endpoint, batch inference does not support fallbacks, retries, or streaming [docs/gateway/api-reference/batch-inference.mdx:7-17]().

**Handler:** `start_batch_inference_handler` [crates/tensorzero-core/src/endpoints/batch_inference.rs:127-133]() in `crates/tensorzero-core/src/endpoints/batch_inference.rs`

**Poll Batch:** `GET /batch_inference/{batch_id}`

Retrieves the status and results of a batch. Results are rehydrated from `ChatInference`, `JsonInference`, and `ModelInference` tables once processed [docs/gateway/api-reference/batch-inference.mdx:21-27]().

Sources: [crates/tensorzero-core/src/endpoints/batch_inference.rs:67-108](), [docs/gateway/api-reference/batch-inference.mdx:7-27]()

### Feedback Endpoint

**Path:** `POST /feedback`

This endpoint allows clients to submit feedback on previous inference requests. Feedback is crucial for evaluating and optimizing LLM performance.

**Handler:** `feedback_handler` [crates/tensorzero-core/src/endpoints/feedback/mod.rs:100]() in `crates/tensorzero-core/src/endpoints/feedback/mod.rs`.

**Key Parameters (`FeedbackParams` struct):**
- `inference_id`: The UUID of the inference to provide feedback for.
- `feedback_type`: The type of feedback (e.g., `boolean`, `float`, `comment`, `demonstration`).
- `value`: The feedback value, depending on `feedback_type`.
- `tags`: Optional key-value pairs to categorize feedback.

Sources: [crates/tensorzero-core/src/endpoints/feedback/mod.rs:100](), [crates/tensorzero-core/src/endpoints/feedback/mod.rs:27-44]()

## Request Flow and Cancellation Prevention

TensorZero implements a specialized middleware to prevent request cancellation for non-safe methods (POST).

Title: Request Processing Flow with Task Spawning
```mermaid
sequenceDiagram
    participant Client
    participant Axum as Axum Router
    participant Cancellation as possibly_prevent_request_cancellation
    participant Handler as Route Handler
    participant DB as ClickHouse/Postgres
    
    Client->>Axum: POST /inference
    Axum->>Cancellation: Wrap Request
    Cancellation->>Cancellation: Spawn tokio task
    Note over Cancellation: Prevents dropping future if client disconnects
    
    Cancellation->>Handler: Run Handler Logic
    Handler->>Handler: Resolve Variant & Template
    Handler->>DB: Write Observability Data
    Handler-->>Cancellation: Return Response/Stream
    Cancellation-->>Axum: Forward Response
    Axum-->>Client: HTTP Response
```

**Cancellation Prevention:** For POST requests, the gateway spawns the handler on a new tokio task. This ensures that even if a client disconnects during a long-running inference, the side effects (database writes, cost tracking, rate limit updates) are completed [crates/gateway/src/router.rs:128-156]().

Sources: [crates/gateway/src/router.rs:128-156](), [crates/tensorzero-core/src/endpoints/inference.rs:172-231]()

## OpenAI Compatibility Layer

The Gateway provides OpenAI-compatible endpoints at `/openai/v1/chat/completions`. This allows drop-in integration for existing OpenAI SDK users [docs/gateway/api-reference/inference-openai-compatible.mdx:7-10]().

**Key Features:**
- **Parameter Translation:** Maps OpenAI fields to TensorZero parameters [docs/gateway/api-reference/inference-openai-compatible.mdx:21-24]().
- **Extended Parameters:** Uses `tensorzero::` prefixed fields in `extra_body` for TensorZero-specific features like `episode_id`, `cache_options`, and `dryrun` [docs/gateway/api-reference/inference-openai-compatible.mdx:26-27](), [docs/gateway/api-reference/inference-openai-compatible.mdx:51-54](), [docs/gateway/api-reference/inference-openai-compatible.mdx:130-132]().
- **Credential Handling:** Does not support dynamic credentials via the standard OpenAI header; they must be passed in the request body using `tensorzero::credentials` [docs/gateway/api-reference/inference-openai-compatible.mdx:28-34](), [docs/gateway/api-reference/inference-openai-compatible.mdx:55-64]().

Sources: [docs/gateway/api-reference/inference-openai-compatible.mdx:7-25](), [docs/gateway/api-reference/inference-openai-compatible.mdx:140-168]()

## Model Context Protocol (MCP) Endpoint

**Path:** `/mcp`

TensorZero serves an MCP server that exposes its internal tools (e.g., querying observability data, managing datasets) to AI agents [crates/gateway/src/router.rs:55-65]().

**Implementation:**
- Built using the `rmcp` crate [crates/tensorzero-mcp/src/lib.rs:3-4]().
- Uses `McpToolVisitor` to register autopilot tools as MCP tool routes [crates/tensorzero-mcp/src/handler.rs:79-105]().
- Served via `StreamableHttpService` nested on the main router [crates/tensorzero-mcp/src/lib.rs:41-51]().

Sources: [crates/tensorzero-mcp/src/lib.rs:25-53](), [crates/tensorzero-mcp/src/handler.rs:79-105]()

## Inference Caching

The gateway supports caching at the model request level to reduce latency and cost [docs/gateway/guides/inference-caching.mdx:4-7]().

| Feature | Description |
|---------|-------------|
| **Backend** | Valkey (if `TENSORZERO_VALKEY_URL` is set) or ClickHouse [docs/gateway/guides/inference-caching.mdx:50-52](). |
| **Modes** | `on`, `off`, `read_only`, `write_only` [docs/gateway/guides/inference-caching.mdx:13-16](). |
| **TTL** | Default 24 hours for Valkey, configurable via `gateway.cache.valkey.ttl_s` [docs/gateway/configuration-reference.mdx:92-108](). |
| **Scope** | Applies to individual model requests, not the high-level function call [docs/gateway/guides/inference-caching.mdx:69-74](). |

Sources: [docs/gateway/guides/inference-caching.mdx:11-21](), [docs/gateway/guides/inference-caching.mdx:49-61](), [docs/gateway/configuration-reference.mdx:92-108]()

## Middleware and Observability

The Gateway applies several middleware layers to all requests:

1.  **RequestDecompressionLayer:** Transparently handles `gzip`, `br`, and `zstd` encoded requests [crates/gateway/src/router.rs:95-97]().
2.  **Request Logging Middleware:** Tracks in-flight requests and logs detailed HTTP metrics [crates/gateway/src/router.rs:102-105]().
3.  **Authentication Middleware:** If enabled, checks API keys against Postgres/Valkey cache for all routes except `/status`, `/health`, and `/internal/autopilot/status` [crates/gateway/src/router.rs:67-84](), [crates/gateway/src/router.rs:114]().
4.  **Version Header:** Injects the `x-tensorzero-version` header into all responses [crates/gateway/src/router.rs:92]().

Sources: [crates/gateway/src/router.rs:87-102](), [crates/gateway/src/router.rs:106-110](), [docs/gateway/configuration-reference.mdx:42-59]()

---

# Page: Authentication and Rate Limiting

# Authentication and Rate Limiting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/.sqlx/query-08602f962ef3ce7d7431b534270af450af613337689502037ffcfe2f618cc780.json](crates/.sqlx/query-08602f962ef3ce7d7431b534270af450af613337689502037ffcfe2f618cc780.json)
- [crates/.sqlx/query-6bf2d7c492addddbce83cd19413ad174535e7cea49b3a7ac5123c339c3aed7c0.json](crates/.sqlx/query-6bf2d7c492addddbce83cd19413ad174535e7cea49b3a7ac5123c339c3aed7c0.json)
- [crates/tensorzero-auth/src/key.rs](crates/tensorzero-auth/src/key.rs)
- [crates/tensorzero-auth/src/postgres/mod.rs](crates/tensorzero-auth/src/postgres/mod.rs)
- [crates/tensorzero-auth/tests/e2e/db/postgres.rs](crates/tensorzero-auth/tests/e2e/db/postgres.rs)
- [crates/tensorzero-node/lib/index.ts](crates/tensorzero-node/lib/index.ts)
- [crates/tensorzero-node/src/postgres.rs](crates/tensorzero-node/src/postgres.rs)
- [docs/operations/centralize-auth-rate-limits-and-more.mdx](docs/operations/centralize-auth-rate-limits-and-more.mdx)
- [docs/operations/enforce-custom-rate-limits.mdx](docs/operations/enforce-custom-rate-limits.mdx)
- [docs/operations/export-opentelemetry-traces.mdx](docs/operations/export-opentelemetry-traces.mdx)
- [docs/operations/set-up-auth-for-tensorzero.mdx](docs/operations/set-up-auth-for-tensorzero.mdx)
- [examples/docs/guides/operations/centralize-auth-rate-limits-and-more/auth/inference.sh](examples/docs/guides/operations/centralize-auth-rate-limits-and-more/auth/inference.sh)
- [examples/docs/guides/operations/centralize-auth-rate-limits-and-more/dynamic-credentials/inference.sh](examples/docs/guides/operations/centralize-auth-rate-limits-and-more/dynamic-credentials/inference.sh)
- [examples/docs/guides/operations/centralize-auth-rate-limits-and-more/simple/inference.sh](examples/docs/guides/operations/centralize-auth-rate-limits-and-more/simple/inference.sh)
- [examples/docs/guides/operations/organize-your-configuration/README.md](examples/docs/guides/operations/organize-your-configuration/README.md)
- [examples/docs/guides/operations/track-usage-and-cost/openai_sdk.py](examples/docs/guides/operations/track-usage-and-cost/openai_sdk.py)
- [examples/guides/opentelemetry-otlp/README.md](examples/guides/opentelemetry-otlp/README.md)
- [examples/guides/opentelemetry-otlp/config/tensorzero.toml](examples/guides/opentelemetry-otlp/config/tensorzero.toml)
- [examples/guides/opentelemetry-otlp/docker-compose.yml](examples/guides/opentelemetry-otlp/docker-compose.yml)
- [examples/guides/opentelemetry-otlp/jaeger-config.yaml](examples/guides/opentelemetry-otlp/jaeger-config.yaml)
- [ui/app/routes/api-keys/route.tsx](ui/app/routes/api-keys/route.tsx)

</details>



## Purpose and Scope

This document describes TensorZero's authentication and rate limiting systems. Authentication controls access to the gateway API using API keys stored in Postgres, with optional caching for performance. Rate limiting manages request quotas (inferences, tokens, or cost) using a token pre-borrowing mechanism backed by Valkey and/or Postgres.

---

## Authentication Architecture

TensorZero implements API key-based authentication using Postgres as the source of truth, with an optional in-memory cache (Moka) to reduce database load on the hot path.

### Authentication Flow

```mermaid
sequenceDiagram
    participant Client
    participant Gateway
    participant AuthCache as "Auth Cache<br/>(Moka)"
    participant Postgres
    
    Client->>Gateway: Request with API key header
    Gateway->>AuthCache: Check cache for key
    
    alt Cache hit
        AuthCache-->>Gateway: AuthResult (valid/invalid)
    else Cache miss
        Gateway->>Postgres: Query API key
        Postgres-->>Gateway: Key details + validity
        Gateway->>AuthCache: Store result (TTL)
    end
    
    alt Valid key
        Gateway->>Gateway: Process request
        Gateway-->>Client: Response
    else Invalid key
        Gateway-->>Client: 401 Unauthorized
    end
```

**Sources**: [crates/tensorzero-auth/src/postgres/mod.rs:1-50](), [crates/tensorzero-auth/src/key.rs:1-30]()

### Key Components

| Component | Type | Purpose | Location |
|-----------|------|---------|----------|
| `auth_cache` | `Option<Cache<String, AuthResult>>` | In-memory cache for API key lookups | [crates/tensorzero-core/src/rate_limiting/mod.rs:14]() |
| `tensorzero_auth::postgres` | Module | Postgres-backed authentication primitives | [crates/tensorzero-auth/src/postgres/mod.rs:1]() |
| `TensorZeroApiKey` | Struct | Representation of the `sk-t0-` key format | [crates/tensorzero-auth/src/key.rs:10]() |

**Sources**: [crates/tensorzero-auth/src/key.rs:10-25](), [crates/tensorzero-auth/src/postgres/mod.rs:11-12]()

---

## API Key Management

TensorZero provides several interfaces for managing API keys, including a CLI, a React-based UI, and programmatic methods via the Node.js/Rust crates.

### Key Format
TensorZero API keys follow the format: `sk-t0-xxxxxxxxxxxx-yyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyy`.
The `xxxxxxxxxxxx` portion is a 12-character **Public ID** used for identification and rate limit scoping. The remaining portion is the secret.

**Sources**: [docs/operations/enforce-custom-rate-limits.mdx:176-180]()

### Management Interfaces

1.  **CLI**: Keys can be created using the `--create-api-key` flag and disabled using `--disable-api-key`.
    For example, `docker compose run --rm gateway --create-api-key` creates a new key [docs/operations/set-up-auth-for-tensorzero.mdx:150]().
2.  **UI**: The `/api-keys` route provides a dashboard for generating and revoking keys [ui/app/routes/api-keys/route.tsx:47](). The `loader` function fetches existing keys [ui/app/routes/api-keys/route.tsx:133-155]() and the `action` function handles key generation and deletion [ui/app/routes/api-keys/route.tsx:157-250]().
3.  **Postgres**: The `create_key` [crates/tensorzero-auth/src/postgres/mod.rs:50](), `check_key` [crates/tensorzero-auth/src/postgres/mod.rs:141](), `disable_key` [crates/tensorzero-auth/src/postgres/mod.rs:171](), and `list_key_info` [crates/tensorzero-auth/src/postgres/mod.rs:200]() functions in `tensorzero-auth` handle the database transactions.
4.  **Node.js Client**: The `PostgresClient` in `tensorzero-node` exposes methods like `createApiKey` [crates/tensorzero-node/lib/index.ts:34](), `listApiKeys` [crates/tensorzero-node/lib/index.ts:44](), `disableApiKey` [crates/tensorzero-node/lib/index.ts:54](), and `updateApiKeyDescription` [crates/tensorzero-node/lib/index.ts:64]() for programmatic management.

**Sources**: [ui/app/routes/api-keys/route.tsx:159-229](), [docs/operations/set-up-auth-for-tensorzero.mdx:141-167](), [crates/tensorzero-auth/src/postgres/mod.rs:50-70](), [crates/tensorzero-auth/src/postgres/mod.rs:141-167](), [crates/tensorzero-auth/src/postgres/mod.rs:171-185](), [crates/tensorzero-auth/src/postgres/mod.rs:200-210](), [crates/tensorzero-node/lib/index.ts:34-76]()

### API Key Validation Result

The `ApiKeyValidationResult` enum [crates/tensorzero-auth/src/postgres/mod.rs:95]() provides a structured way to communicate the outcome of an API key validation, distinguishing between success, invalid format, missing key, disabled key, and expired key. This is particularly useful for serialization across language boundaries, such as to TypeScript in the Node.js client [crates/tensorzero-node/lib/index.ts:72-75]().

```mermaid
graph TD
    subgraph "ApiKeyValidationResult"
        Success[Success { key_info: KeyInfo }]
        InvalidFormat[InvalidFormat]
        Missing[Missing]
        Disabled[Disabled]
        Expired[Expired]
    end
```

**Sources**: [crates/tensorzero-auth/src/postgres/mod.rs:95-109](), [crates/tensorzero-node/lib/index.ts:72-75]()

---

## Rate Limiting Architecture

TensorZero implements a sophisticated rate limiting system that tracks **model inferences**, **tokens**, and **cost**. It uses a pre-borrowing mechanism where tickets are "borrowed" based on an estimate and "returned" once actual usage is known.

### Data Flow and Logic

```mermaid
graph TD
    Request["Incoming Request"] --> Scope["ScopeInfo: Tags + API Key ID"]
    Scope --> Consume["consume_tickets()"]
    Consume --> Estimate["Estimate Usage (Tokens/Cost)"]
    Estimate --> DB["Database: Postgres or Valkey"]
    DB --> Receipt["ConsumeTicketsReceipt"]
    Receipt --> Process["Perform Inference"]
    Process --> Actual["Observe Actual Usage"]
    Actual --> Return["return_tickets(actual)"]
    Return --> Finalize["Adjust Budget in DB"]
```

**Sources**: [crates/tensorzero-core/src/rate_limiting/mod.rs:48-64]()

### Scoping and Priority
Rate limits are highly granular and can be scoped by:
-   **Tags**: Specific values, `tensorzero::each` (per user), or `tensorzero::total`.
    Example: `scope = [ { tag_key = "user_id", tag_value = "intern" } ]` [docs/operations/enforce-custom-rate-limits.mdx:90-93]().
-   **API Keys**: Specific Public IDs or `tensorzero::each`.
    Example: `scope = [ { api_key_public_id = "tensorzero::each" } ]` [docs/operations/enforce-custom-rate-limits.mdx:158-161]().

Rules use a **Priority** system. The gateway evaluates rules from highest to lowest priority. If a request matches multiple rules at the same priority, all are enforced.

**Sources**: [docs/operations/enforce-custom-rate-limits.mdx:80-110](), [docs/operations/enforce-custom-rate-limits.mdx:195-200]()

### Resource Tracking

| Resource | Logic | Source |
| :--- | :--- | :--- |
| **Model Inferences** | Simple counter per window. | [docs/operations/enforce-custom-rate-limits.mdx:48]() |
| **Tokens** | Uses `max_tokens` for estimation; adjusts with actual provider usage. | [docs/operations/enforce-custom-rate-limits.mdx:49]() |
| **Cost** | Estimates using `default_cost` (default $1.00); adjusts with provider-reported cost. | [docs/operations/enforce-custom-rate-limits.mdx:63-72]() |

**Sources**: [crates/tensorzero-core/src/rate_limiting/mod.rs:85-87](), [crates/tensorzero-core/src/config/rate_limiting.rs:45-47]()

---

## Implementation Details

### Rate Limiting Backend
The system supports `Valkey` (preferred for performance) and `Postgres` (fallback/durable).

```mermaid
graph LR
    subgraph "RateLimitingBackend (Enum)"
        Auto["Auto (Valkey if available, else Postgres)"]
        PG["Postgres"]
        VK["Valkey"]
    end
    
    StoredRL["StoredRateLimitingBackend"] -->|Mapping| Auto
```

**Sources**: [crates/tensorzero-core/src/rate_limiting/mod.rs:67-76](), [crates/tensorzero-stored-config/src/stored_rate_limiting_config.rs:21-25]()

### Key Functions and Structs

-   **`RateLimitingManager`**: The primary orchestrator for ticket consumption and returns. [crates/tensorzero-core/src/rate_limiting/mod.rs:25]()
-   **`cost_to_nano_cost`**: Converts dollar floats to `u64` nano-dollars to avoid floating point issues in database counters. [crates/tensorzero-core/src/rate_limiting/mod.rs:29-38]()
-   **`RateLimitingConfigRule`**: Represents a rule with its limits, scope, and priority. [crates/tensorzero-core/src/config/rate_limiting.rs:79-84]()

### Configuration (TOML)
The `tensorzero.toml` uses a shorthand format for rules (e.g., `tokens_per_minute = 1000`) which is deserialized into the internal `RateLimit` structures.

```toml
[[rate_limiting.rules]]
priority = 1
scope = [ { tag_key = "user_id", tag_value = "tensorzero::each" } ]
tokens_per_hour = 500000
cost_per_day = 10.0
```

**Sources**: [crates/tensorzero-core/src/config/rate_limiting.rs:15-32](), [docs/operations/enforce-custom-rate-limits.mdx:37-43]()

---

## OpenTelemetry Tracing

TensorZero integrates authentication and rate limiting data into its OTLP traces.

-   **Spans**: Traces are generated for each HTTP request handled by the gateway (excluding auxiliary endpoints). For inference requests, these traces additionally contain spans that represent the processing of functions, variants, models, and model providers. [docs/operations/export-opentelemetry-traces.mdx:80-82]()
-   **Attributes**: Custom headers prefixed with `tensorzero-otlp-traces-extra-header-` are attached to OTLP export requests. These can be defined statically in `tensorzero.toml` or dynamically per request via client SDKs or HTTP headers. [docs/operations/export-opentelemetry-traces.mdx:96-101](), [docs/operations/export-opentelemetry-traces.mdx:117-138](), [docs/operations/export-opentelemetry-traces.mdx:147-175](), [docs/operations/export-opentelemetry-traces.mdx:183-200]()
-   **Authentication context**: The API key's Public ID is often included in observability tags to allow filtering by user/key in external systems like Jaeger or Datadog. [crates/gateway/tests/auth.rs:101-102]()

**Sources**: [docs/operations/export-opentelemetry-traces.mdx:7-10](), [docs/operations/export-opentelemetry-traces.mdx:96-101](), [docs/operations/export-opentelemetry-traces.mdx:117-138](), [docs/operations/export-opentelemetry-traces.mdx:147-175](), [docs/operations/export-opentelemetry-traces.mdx:183-200](), [docs/operations/export-opentelemetry-traces.mdx:80-82]()

---

# Page: MCP Server

# MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/autopilot-tools/src/tools/prod/feedback.rs](crates/autopilot-tools/src/tools/prod/feedback.rs)
- [crates/autopilot-tools/src/tools/prod/get_datapoints.rs](crates/autopilot-tools/src/tools/prod/get_datapoints.rs)
- [crates/autopilot-tools/src/tools/prod/get_feedback_by_target_id.rs](crates/autopilot-tools/src/tools/prod/get_feedback_by_target_id.rs)
- [crates/autopilot-tools/src/tools/prod/get_feedback_by_variant.rs](crates/autopilot-tools/src/tools/prod/get_feedback_by_variant.rs)
- [crates/autopilot-tools/src/tools/prod/get_variant_statistics.rs](crates/autopilot-tools/src/tools/prod/get_variant_statistics.rs)
- [crates/autopilot-tools/src/tools/prod/inference.rs](crates/autopilot-tools/src/tools/prod/inference.rs)
- [crates/autopilot-tools/src/tools/prod/list_episodes.rs](crates/autopilot-tools/src/tools/prod/list_episodes.rs)
- [crates/autopilot-tools/src/tools/prod/run_evaluation.rs](crates/autopilot-tools/src/tools/prod/run_evaluation.rs)
- [crates/autopilot-tools/src/tools/prod/upload_dataset.rs](crates/autopilot-tools/src/tools/prod/upload_dataset.rs)
- [crates/autopilot-tools/src/tools/prod/write_config.rs](crates/autopilot-tools/src/tools/prod/write_config.rs)
- [crates/gateway/src/router.rs](crates/gateway/src/router.rs)
- [crates/gateway/tests/auth.rs](crates/gateway/tests/auth.rs)
- [crates/tensorzero-auth/Cargo.toml](crates/tensorzero-auth/Cargo.toml)
- [crates/tensorzero-auth/src/middleware.rs](crates/tensorzero-auth/src/middleware.rs)
- [crates/tensorzero-client/Cargo.toml](crates/tensorzero-client/Cargo.toml)
- [crates/tensorzero-core/src/relay.rs](crates/tensorzero-core/src/relay.rs)
- [crates/tensorzero-core/tests/e2e/mcp/list_tools.rs](crates/tensorzero-core/tests/e2e/mcp/list_tools.rs)
- [crates/tensorzero-core/tests/e2e/mcp/mod.rs](crates/tensorzero-core/tests/e2e/mcp/mod.rs)
- [crates/tensorzero-mcp/src/handler.rs](crates/tensorzero-mcp/src/handler.rs)
- [crates/tensorzero-mcp/src/lib.rs](crates/tensorzero-mcp/src/lib.rs)
- [crates/tensorzero-node/lib/bindings/FeedbackToolParams.ts](crates/tensorzero-node/lib/bindings/FeedbackToolParams.ts)
- [crates/tensorzero-node/lib/bindings/GetVariantStatisticsToolParams.ts](crates/tensorzero-node/lib/bindings/GetVariantStatisticsToolParams.ts)
- [crates/tensorzero-node/lib/bindings/RunEvaluationToolParams.ts](crates/tensorzero-node/lib/bindings/RunEvaluationToolParams.ts)
- [crates/tensorzero-optimizers/Cargo.toml](crates/tensorzero-optimizers/Cargo.toml)

</details>



The Model Context Protocol (MCP) server is an integral part of the TensorZero gateway, exposing TensorZero's powerful tools and observability data via a streamable-HTTP protocol. This allows external MCP clients, such as IDE extensions or custom applications, to interact with the TensorZero platform, query real-time observability data, and invoke autopilot tools programmatically.

## Purpose and Scope

The MCP server provides a standardized, language-agnostic interface for interacting with the TensorZero gateway. It leverages the `rmcp` (Rust Model Context Protocol) library to implement a streamable-HTTP server that can handle tool calls and provide server capabilities. This page details how the MCP server is integrated into the gateway, its architecture, how it exposes Autopilot tools, and the data flow for tool invocation.

## Integration into the Gateway

The MCP server is built into the main TensorZero gateway service. When the gateway starts, it constructs an Axum router that includes the MCP service. This means the MCP endpoint (`/mcp` by default) is served on the same port as the main HTTP API, simplifying deployment and access.

The `build_axum_router` function in the gateway's router module is responsible for setting up the MCP service. It calls `tensorzero_mcp::build_mcp_router` to create the MCP-specific router and then nests it under the `/mcp` path. [crates/gateway/src/router.rs:39-66]()

```rust
// crates/gateway/src/router.rs
pub async fn build_axum_router(
    base_path: &str,
    otel_tracer: Option<Arc<TracerWrapper>>,
    app_state: SwappableAppStateData,
    metrics_handle: PrometheusHandle,
    shutdown_token: CancellationToken,
) -> Result<(Router, InFlightRequestsData), Error> {
    let api_routes = build_api_routes(otel_tracer, metrics_handle);
    // The path was just `/` (or multiple slashes)
    let mut router = if base_path.is_empty() {
        Router::new().merge(api_routes)
    } else {
        Router::new().nest(base_path, api_routes)
    };

    // Serve the MCP endpoint on the same port, respecting `base_path`.
    let mcp_router = tensorzero_mcp::build_mcp_router(Arc::new(app_state.clone()), shutdown_token)
        .await
        .map_err(|e| Error::new(ErrorDetails::InternalError { message: e }))?;
    let mcp_path = if base_path.is_empty() {
        "/mcp".to_string()
    } else {
        format!("{base_path}/mcp")
    };
    router = router
        .nest_service(&mcp_path, mcp_router)
        .fallback(endpoints::fallback::handle_404);
    // ...
}
```
Sources:
- [crates/gateway/src/router.rs:39-66]()

### MCP Router Construction

The `build_mcp_router` function in the `tensorzero-mcp` crate is responsible for initializing the `StreamableHttpService` from the `rmcp` library. This service uses a `TensorZeroMcpServer` instance as its `ServerHandler`.
The `StreamableHttpServerConfig` is configured, including a cancellation token for graceful shutdown and an optional host check disablement for e2e tests or custom proxy setups. [crates/tensorzero-mcp/src/lib.rs:25-53]()

```rust
// crates/tensorzero-mcp/src/lib.rs
pub async fn build_mcp_router(
    app_state: Arc<SwappableAppStateData>,
    shutdown_token: CancellationToken,
) -> Result<axum::Router, String> {
    let tool_router = handler::build_tool_router(&app_state).await?;

    let mut config =
        StreamableHttpServerConfig::default().with_cancellation_token(shutdown_token.child_token());
    // During e2e tests, we use the magic docker-compose service hostnames.
    // The env var lets users (e.g. those running behind custom proxies) opt out of the check.
    if cfg!(feature = "e2e_tests")
        || std::env::var("TENSORZERO_DISABLE_MCP_HOST_CHECK").unwrap_or_default() == "1"
    {
        config = config.disable_allowed_hosts();
    }

    let service = StreamableHttpService::new(
        move || {
            Ok(TensorZeroMcpServer::new(
                app_state.clone(),
                tool_router.clone(),
            ))
        },
        LocalSessionManager::default().into(),
        config,
    );

    Ok(axum::Router::new().fallback_service(service))
}
```
Sources:
- [crates/tensorzero-mcp/src/lib.rs:25-53]()

## Exposing Autopilot Tools via MCP

The core functionality of the MCP server is to expose TensorZero's Autopilot tools. This is achieved by registering `SimpleTool` implementations from the `autopilot-tools` crate as MCP tool routes.

### `TensorZeroMcpServer`

The `TensorZeroMcpServer` struct implements the `rmcp::ServerHandler` trait. This trait requires the `get_info` method, which provides server capabilities and information. The `#[tool_handler(router = self.tool_router)]` macro from `rmcp` automatically generates the necessary methods to handle tool calls based on the `tool_router` field. [crates/tensorzero-mcp/src/handler.rs:38-70]()

```rust
// crates/tensorzero-mcp/src/handler.rs
#[derive(Clone)]
#[expect(
    clippy::disallowed_types,
    reason = "MCP server holds SwappableAppStateData to load the latest config for each request"
)]
pub(crate) struct TensorZeroMcpServer {
    #[expect(dead_code, reason = "retained for future tool implementations")]
    app_state: Arc<SwappableAppStateData>,
    tool_router: ToolRouter<Self>,
}

impl TensorZeroMcpServer {
    // ...
}

#[tool_handler(router = self.tool_router)]
impl ServerHandler for TensorZeroMcpServer {
    fn get_info(&self) -> ServerInfo {
        ServerInfo::new(ServerCapabilities::builder().enable_tools().build())
            .with_server_info(Implementation::new("TensorZero", env!("CARGO_PKG_VERSION")))
            .with_instructions(
                "TensorZero MCP Server - query observability data from TensorZero".to_string(),
            )
    }
}
```
Sources:
- [crates/tensorzero-mcp/src/handler.rs:38-70]()

### `McpToolVisitor`

The `McpToolVisitor` is a key component that bridges Autopilot tools to the MCP server. It implements the `ToolVisitor` trait, which allows it to iterate over all registered Autopilot tools.
For each `SimpleTool`, it extracts the tool's metadata (name, description, and parameter schema) using the `ToolMetadata` trait. This information is then used to construct an `rmcp::model::Tool` definition.
The `McpToolVisitor` then creates a `ToolRoute` for each `SimpleTool`, which defines how the MCP server should handle calls to that tool. When a tool is called via MCP, the `ToolRoute`'s handler executes the `T::execute` method of the corresponding `SimpleTool`, using an embedded `TensorZeroClient` and `SimpleToolContext`. [crates/tensorzero-mcp/src/handler.rs:73-190]()

`TaskTool`s, which require durable execution context, are currently skipped by the `McpToolVisitor`. [crates/tensorzero-mcp/src/handler.rs:132-136]()

```rust
// crates/tensorzero-mcp/src/handler.rs
struct McpToolVisitor {
    router: ToolRouter<TensorZeroMcpServer>,
    client: Arc<dyn TensorZeroClient>,
    heartbeater: Arc<dyn Heartbeater>,
    registry: Arc<ToolRegistry>,
    config_snapshot_hash: String,
}

impl McpToolVisitor {
    // ...
}

#[async_trait]
impl ToolVisitor for McpToolVisitor {
    type Error = String;

    async fn visit_task_tool<T>(&mut self, _tool: T) -> Result<(), String>
    where
        T: TaskTool<SideInfo = AutopilotSideInfo, ExtraState = ()>,
    {
        // TaskTools are skipped for now — they require durable execution context.
        Ok(())
    }

    async fn visit_simple_tool<T>(&mut self) -> Result<(), String>
    where
        T: SimpleTool<SideInfo = AutopilotSideInfo> + Default,
    {
        let tool_attr = tool_attr_from_metadata(&T::default())?;
        let client = self.client.clone();
        let heartbeater = self.heartbeater.clone();
        let registry = self.registry.clone();
        let config_snapshot_hash = self.config_snapshot_hash.clone();
        let route = ToolRoute::new_dyn(
            tool_attr,
            move |ctx: ToolCallContext<'_, TensorZeroMcpServer>| {
                let client = client.clone();
                let heartbeater = heartbeater.clone();
                let registry = registry.clone();
                let config_snapshot_hash = config_snapshot_hash.clone();
                Box::pin(async move {
                    let arguments = ctx.arguments.unwrap_or_default();

                    let params: <T as ToolMetadata>::LlmParams =
                        serde_json::from_value(serde_json::Value::Object(arguments)).map_err(
                            |e| McpError::invalid_params(format!("Invalid parameters: {e}"), None),
                        )?;

                    let simple_ctx =
                        SimpleToolContext::new_without_pool(&client, &heartbeater, &registry);

                    let idempotency_key = Uuid::now_v7().to_string();
                    let result = T::execute(
                        params,
                        dummy_side_info(config_snapshot_hash),
                        simple_ctx,
                        &idempotency_key,
                    )
                    .await;

                    match result {
                        Ok(output) => {
                            let json = serde_json::to_string(&output).map_err(|e| {
                                McpError::internal_error(
                                    format!("Failed to serialize response: {e}"),
                                    None,
                                )
                            })?;
                            Ok(CallToolResult::success(vec![Content::text(json)]))
                        }
                        Err(e) => Ok(CallToolResult::error(vec![Content::text(e.to_string())])),
                    }
                })
            },
        );
        self.router...
    }
}
```
Sources:
- [crates/tensorzero-mcp/src/handler.rs:73-190]()

### Example Autopilot Tools Exposed

Many Autopilot tools are exposed via MCP, allowing clients to perform various operations:

*   **`inference`**: Calls the TensorZero inference endpoint. [crates/autopilot-tools/src/tools/prod/inference.rs:46-53]()
*   **`run_evaluation`**: Runs evaluations on datasets. [crates/autopilot-tools/src/tools/prod/run_evaluation.rs:77-82]()
*   **`feedback`**: Submits feedback for inferences. [crates/autopilot-tools/src/tools/prod/feedback.rs]()
*   **`list_inferences`**: Queries inference data. [crates/tensorzero-core/tests/e2e/mcp/list_tools.rs:15]()
*   **`get_inferences`**: Retrieves specific inference details. [crates/tensorzero-core/tests/e2e/mcp/list_tools.rs:15]()
*   **`list_datapoints`**: Lists datapoints in datasets. [crates/tensorzero-core/tests/e2e/mcp/list_datapoints.rs]()
*   **`get_datapoints`**: Retrieves specific datapoints. [crates/autopilot-tools/src/tools/prod/get_datapoints.rs]()
*   **`create_datapoints`**: Creates new datapoints. [crates/tensorzero-core/tests/e2e/mcp/create_datapoints.rs]()
*   **`update_datapoints`**: Updates existing datapoints. [crates/tensorzero-core/tests/e2e/mcp/update_datapoints.rs]()
*   **`delete_datapoints`**: Deletes datapoints. [crates/tensorzero-core/tests/e2e/mcp/delete_datapoints.rs]()
*   **`upload_dataset`**: Uploads a dataset. [crates/autopilot-tools/src/tools/prod/upload_dataset.rs]()
*   **`list_datasets`**: Lists available datasets. [crates/tensorzero-core/tests/e2e/mcp/list_datasets.rs]()
*   **`get_feedback_by_target_id`**: Retrieves feedback by target ID. [crates/autopilot-tools/src/tools/prod/get_feedback_by_target_id.rs]()
*   **`get_feedback_by_variant`**: Retrieves feedback by variant. [crates/autopilot-tools/src/tools/prod/get_feedback_by_variant.rs]()
*   **`get_latest_feedback_by_metric`**: Retrieves latest feedback for a metric. [crates/tensorzero-core/tests/e2e/mcp/get_latest_feedback_by_metric.rs]()
*   **`list_episodes`**: Lists Autopilot episodes. [crates/autopilot-tools/src/tools/prod/list_episodes.rs]()
*   **`get_variant_statistics`**: Retrieves statistics for a variant. [crates/autopilot-tools/src/tools/prod/get_variant_statistics.rs]()
*   **`write_config`**: Writes configuration changes. [crates/autopilot-tools/src/tools/prod/write_config.rs]()

This extensive list demonstrates the breadth of functionality exposed through the MCP server, enabling comprehensive interaction with the TensorZero platform.

### Diagram: MCP Server Tool Registration

```mermaid
graph TD
    subgraph "TensorZero Gateway"
        A[Axum Router] --> B{/mcp Endpoint}
        B --> C[StreamableHttpService]
        C --> D[TensorZeroMcpServer]
    end

    subgraph "Autopilot Tools Crate"
        E[SimpleTool Implementations]
        F[ToolMetadata Trait]
        G[ToolRegistry]
    end

    subgraph "MCP Server Initialization"
        H[build_mcp_router] --> I[McpToolVisitor::new]
        I --> J[Iterate Autopilot Tools]
        J -- "Implements ToolMetadata" --> F
        J -- "Extracts Name, Description, Schema" --> K[rmcp::model::Tool]
        K --> L[ToolRoute::new_dyn]
        L --> M[ToolRouter]
        M --> D
    end

    subgraph "Tool Invocation via MCP"
        N[External MCP Client] --> B
        B -- "CallToolRequest" --> D
        D -- "Dispatches to ToolRoute" --> L
        L -- "Executes T::execute" --> E
        E -- "Uses EmbeddedClient" --> O[TensorZero Core Services]
        O -- "Returns ToolResult" --> L
        L -- "Returns CallToolResult" --> D
        D -- "Returns CallToolResponse" --> N
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
    style E fill:#ccf,stroke:#333,stroke-width:2px
    style F fill:#ccf,stroke:#333,stroke-width:2px
    style G fill:#ccf,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
    style J fill:#f9f,stroke:#333,stroke-width:2px
    style K fill:#ccf,stroke:#333,stroke-width:2px
    style L fill:#ccf,stroke:#333,stroke-width:2px
    style M fill:#ccf,stroke:#333,stroke-width:2px
    style N fill:#afa,stroke:#333,stroke-width:2px
    style O fill:#ffc,stroke:#333,stroke-width:2px
```
Title: MCP Server Tool Registration and Invocation Flow
Sources:
- [crates/gateway/src/router.rs:39-66]()
- [crates/tensorzero-mcp/src/lib.rs:25-53]()
- [crates/tensorzero-mcp/src/handler.rs:38-70]()
- [crates/tensorzero-mcp/src/handler.rs:73-190]()

## Data Flow and Tool Invocation

When an external MCP client makes a request to the `/mcp` endpoint, the `StreamableHttpService` receives it. The request is then routed to the `TensorZeroMcpServer` instance. If the request is a tool call, the `rmcp` framework dispatches it to the appropriate `ToolRoute` based on the tool name.

The `ToolRoute`'s handler, which was created by the `McpToolVisitor`, performs the following steps:
1.  **Deserialize Parameters**: It deserializes the incoming arguments into the `LlmParams` type defined by the `SimpleTool`. [crates/tensorzero-mcp/src/handler.rs:157-161]()
2.  **Create Context**: It creates a `SimpleToolContext` using an `EmbeddedClient`. This client allows the tool to interact with the TensorZero core services directly, bypassing the HTTP layer. [crates/tensorzero-mcp/src/handler.rs:163-164]()
3.  **Execute Tool**: It calls the `execute` method of the `SimpleTool` implementation, passing the deserialized parameters, a dummy `AutopilotSideInfo`, and the `SimpleToolContext`. [crates/tensorzero-mcp/src/handler.rs:166-172]()
4.  **Serialize Result**: The `ToolResult` returned by the `SimpleTool` is then serialized into JSON and wrapped in an `rmcp::model::CallToolResult` to be sent back to the client. [crates/tensorzero-mcp/src/handler.rs:176-186]()

This process ensures that external MCP clients can seamlessly invoke the same Autopilot tools that are used internally by the TensorZero system.

### Diagram: MCP Tool Call Data Flow

```mermaid
sequenceDiagram
    actor Client
    participant MCP_Client as "External MCP Client"
    participant Gateway as "TensorZero Gateway"
    participant MCP_Server as "MCP Server (TensorZeroMcpServer)"
    participant Tool_Router as "ToolRouter"
    participant McpToolVisitor as "McpToolVisitor (during init)"
    participant Simple_Tool as "Autopilot SimpleTool (e.g., InferenceTool)"
    participant Embedded_Client as "EmbeddedClient"
    participant Core_Services as "TensorZero Core Services"

    MCP_Client->>Gateway: HTTP POST /mcp (CallToolRequest)
    Gateway->>MCP_Server: Dispatches request to StreamableHttpService
    MCP_Server->>Tool_Router: Routes CallToolRequest by tool name
    Tool_Router->>Simple_Tool: Invokes ToolRoute handler (T::execute)
    Simple_Tool->>Simple_Tool: Deserialize LlmParams from arguments
    Simple_Tool->>Embedded_Client: Create SimpleToolContext
    Embedded_Client->>Core_Services: Call TensorZero core functionality (e.g., inference, data query)
    Core_Services-->>Embedded_Client: Return result
    Embedded_Client-->>Simple_Tool: Return result
    Simple_Tool->>Simple_Tool: Serialize ToolResult to JSON
    Simple_Tool-->>Tool_Router: Return CallToolResult
    Tool_Router-->>MCP_Server: Return CallToolResult
    MCP_Server-->>Gateway: Return CallToolResponse
    Gateway-->>MCP_Client: HTTP 200 OK (CallToolResponse)
```
Title: MCP Tool Call Data Flow
Sources:
- [crates/tensorzero-mcp/src/handler.rs:157-186]()

## Configuration and Features

The MCP server's behavior can be influenced by configuration. For instance, during e2e tests or when running behind a custom proxy, the `TENSORZERO_DISABLE_MCP_HOST_CHECK` environment variable can be set to disable host checks. [crates/tensorzero-mcp/src/lib.rs:34-37]()

The `tensorzero-mcp` crate itself does not define any specific features beyond what is inherited from its dependencies. However, the `tensorzero-client` crate, which might be used by external MCP clients, has features like `e2e_tests` that forward to `tensorzero-core` to enable specific test-related functionalities. [crates/tensorzero-client/Cargo.toml:49-51]()

Sources:
- [crates/tensorzero-mcp/src/lib.rs:34-37]()
- [crates/tensorzero-client/Cargo.toml:49-51]()

---

# Page: Core Library

# Core Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/gateway/src/cli.rs](crates/gateway/src/cli.rs)
- [crates/tensorzero-core/src/config/mod.rs](crates/tensorzero-core/src/config/mod.rs)
- [crates/tensorzero-core/src/config/path.rs](crates/tensorzero-core/src/config/path.rs)
- [crates/tensorzero-core/src/config/span_map.rs](crates/tensorzero-core/src/config/span_map.rs)
- [crates/tensorzero-core/src/config/tests.rs](crates/tensorzero-core/src/config/tests.rs)
- [crates/tensorzero-core/src/config/unwritten.rs](crates/tensorzero-core/src/config/unwritten.rs)
- [crates/tensorzero-core/src/db/postgres/file_writes.rs](crates/tensorzero-core/src/db/postgres/file_writes.rs)
- [crates/tensorzero-core/src/db/postgres/function_config_writes.rs](crates/tensorzero-core/src/db/postgres/function_config_writes.rs)
- [crates/tensorzero-core/src/db/postgres/stored_config_writes.rs](crates/tensorzero-core/src/db/postgres/stored_config_writes.rs)
- [crates/tensorzero-core/src/endpoints/batch_inference.rs](crates/tensorzero-core/src/endpoints/batch_inference.rs)
- [crates/tensorzero-core/src/endpoints/feedback/mod.rs](crates/tensorzero-core/src/endpoints/feedback/mod.rs)
- [crates/tensorzero-core/src/endpoints/inference.rs](crates/tensorzero-core/src/endpoints/inference.rs)
- [crates/tensorzero-core/src/error/mod.rs](crates/tensorzero-core/src/error/mod.rs)
- [crates/tensorzero-core/src/inference/types/mod.rs](crates/tensorzero-core/src/inference/types/mod.rs)
- [crates/tensorzero-core/src/observability/internal_metrics.rs](crates/tensorzero-core/src/observability/internal_metrics.rs)
- [crates/tensorzero-core/tests/e2e/db/batch_inference_endpoint_internals.rs](crates/tensorzero-core/tests/e2e/db/batch_inference_endpoint_internals.rs)
- [crates/tensorzero-core/tests/e2e/db/config_queries.rs](crates/tensorzero-core/tests/e2e/db/config_queries.rs)
- [crates/tensorzero-core/tests/e2e/db/model_inference_queries.rs](crates/tensorzero-core/tests/e2e/db/model_inference_queries.rs)
- [crates/tensorzero-core/tests/e2e/db/model_provider_statistics_queries.rs](crates/tensorzero-core/tests/e2e/db/model_provider_statistics_queries.rs)
- [crates/tensorzero-core/tests/e2e/db/postgres/pooled_inference_writes.rs](crates/tensorzero-core/tests/e2e/db/postgres/pooled_inference_writes.rs)
- [crates/tensorzero-node/lib/bindings/ResolvedTomlPathDirectory.ts](crates/tensorzero-node/lib/bindings/ResolvedTomlPathDirectory.ts)

</details>



The **tensorzero-core** library is the foundational Rust crate containing TensorZero's business logic, inference engine, and configuration management. It provides the core functionality for LLM inference, provider abstraction, variant management, and observability that powers both the gateway service and embedded client modes.

For information about the HTTP API layer that wraps this core, see [Gateway Service](#3). For client library bindings, see [Client Libraries](#6). For autonomous agent capabilities, see [Autopilot System](#7).

## Purpose and Scope

The core library (`tensorzero-core/`) implements:

- **Configuration Management**: Loading and validating configuration from `tensorzero.toml` or Postgres, including functions, variants, models, and evaluations [crates/tensorzero-core/src/config/mod.rs:149-170]().
- **Inference Engine**: Processing inference requests through variants, model providers, and caching layers [crates/tensorzero-core/src/endpoints/inference.rs:113-119]().
- **Model Provider Abstraction**: Unified interface for 15+ LLM providers [crates/tensorzero-core/src/model.rs:95-102]().
- **Variant System**: Supporting multiple inference strategies like `ChatCompletion`, `BestOfN`, `MixtureOfN`, and `DICL` [crates/tensorzero-core/src/variant/mod.rs:91-98]().
- **Type System**: Strongly-typed data structures for requests, responses, and storage [crates/tensorzero-inference-types/src/lib.rs:1-48]().
- **Data Management**: Integration with ClickHouse for observability and Postgres for configuration storage [crates/tensorzero-core/src/db/postgres/mod.rs:1-36]().

**Sources**: [crates/tensorzero-core/src/config/mod.rs:1-170](), [crates/tensorzero-core/src/model.rs:1-125](), [crates/tensorzero-inference-types/src/lib.rs:1-48](), [crates/tensorzero-core/src/endpoints/inference.rs:113-119]()

## Architecture Overview

### Core Logic to Code Entity Mapping

```mermaid
graph TB
    Config["Config<br/>(config/mod.rs)"]
    InferenceEndpoint["inference_handler<br/>(endpoints/inference.rs)"]
    BatchInferenceEndpoint["start_batch_inference_handler<br/>(endpoints/batch_inference.rs)"]
    FeedbackEndpoint["feedback_handler<br/>(endpoints/feedback/mod.rs)"]
    Variants["VariantConfig<br/>(variant/mod.rs)"]
    Models["ModelConfig<br/>(model.rs)"]
    Providers["InferenceProvider trait<br/>(inference/mod.rs)"]
    Types["Inference Types<br/>(inference/types/mod.rs)"]
    Embeddings["EmbeddingModelTable<br/>(embeddings.rs)"]
    Evaluations["EvaluationConfig<br/>(evaluations/mod.rs)"]
    Postgres["PostgresConnectionInfo<br/>(db/postgres/mod.rs)"]
    ClickHouse["ClickHouseConnectionInfo<br/>(db/clickhouse/mod.rs)"]
    ObjectStore["ObjectStoreInfo<br/>(config/mod.rs)"]
    RateLimiting["RateLimitingManager<br/>(rate_limiting/mod.rs)"]
    Experimentation["ExperimentationConfig<br/>(experimentation/mod.rs)"]

    Config -->|"loads"| Variants
    Config -->|"loads"| Models
    Config -->|"loads"| Embeddings
    Config -->|"loads"| Evaluations
    Config -->|"loads"| Experimentation
    Config -->|"uses"| Postgres
    Config -->|"uses"| ClickHouse
    Config -->|"uses"| ObjectStore
    Config -->|"uses"| RateLimiting

    InferenceEndpoint -->|"uses"| Config
    InferenceEndpoint -->|"processes"| Types.Input
    InferenceEndpoint -->|"selects"| Variants
    InferenceEndpoint -->|"routes to"| Models
    InferenceEndpoint -->|"interacts with"| RateLimiting
    InferenceEndpoint -->|"stores data in"| Postgres
    InferenceEndpoint -->|"stores data in"| ClickHouse
    InferenceEndpoint -->|"uses"| ObjectStore

    BatchInferenceEndpoint -->|"uses"| Config
    BatchInferenceEndpoint -->|"processes"| Types.Input
    BatchInferenceEndpoint -->|"selects"| Variants
    BatchInferenceEndpoint -->|"routes to"| Models
    BatchInferenceEndpoint -->|"interacts with"| RateLimiting
    BatchInferenceEndpoint -->|"stores data in"| Postgres
    BatchInferenceEndpoint -->|"stores data in"| ClickHouse
    BatchInferenceEndpoint -->|"uses"| ObjectStore

    FeedbackEndpoint -->|"uses"| Config
    FeedbackEndpoint -->|"stores data in"| Postgres
    FeedbackEndpoint -->|"stores data in"| ClickHouse

    Variants -->|"uses"| Models
    Models -->|"integrates with"| Providers
    Embeddings -->|"integrates with"| Providers

    Types -->|used by| InferenceEndpoint
    Types -->|used by| BatchInferenceEndpoint
    Types -->|used by| Variants
    Types -->|used by| Models
    Types -->|used by| Embeddings
```
**Diagram: Core Library Module Dependencies and Interactions**

**Sources**: [crates/tensorzero-core/src/config/mod.rs:149-170](), [crates/tensorzero-core/src/variant/mod.rs:91-98](), [crates/tensorzero-core/src/model.rs:117-125](), [crates/tensorzero-inference-types/src/lib.rs:1-19](), [crates/tensorzero-core/src/endpoints/inference.rs:127-146](), [crates/tensorzero-core/src/endpoints/batch_inference.rs:136-146](), [crates/tensorzero-core/src/endpoints/feedback/mod.rs:132-135]()

## Configuration System

The configuration system supports both file-based (`tensorzero.toml`) and database-backed (Postgres) modes. It is responsible for loading, validating, and providing access to all system configurations. For detailed documentation, see [Configuration System](#4.1).

### Config Structure
The `Config` struct is the root configuration object, holding references to all other configuration components like `GatewayConfig`, `ModelTable`, `FunctionConfig`, and `ExperimentationConfig` [crates/tensorzero-core/src/config/mod.rs:149-170](). In database mode, it uses `UninitializedConfig` to rehydrate stored fragments into live runtime objects, ensuring consistency and validation [crates/tensorzero-core/src/config/unwritten.rs:1-10]().

### Stored Configuration
TensorZero uses a specialized crate `tensorzero-stored-config` to handle versioned database schemas for configuration items [crates/tensorzero-stored-config/src/lib.rs:1-21](). This allows for "config-in-db" where the UI or Autopilot can modify system behavior at runtime, with changes persisted and hot-reloaded [crates/tensorzero-core/src/db/postgres/stored_config_writes.rs:1-40](). The `write_stored_config_in_tx` function handles the transactional writing of the entire configuration to Postgres [crates/tensorzero-core/src/db/postgres/stored_config_writes.rs:64-67]().

**Sources**: [crates/tensorzero-core/src/config/mod.rs:149-170](), [crates/tensorzero-core/src/config/unwritten.rs:1-10](), [crates/tensorzero-stored-config/src/lib.rs:1-21](), [crates/tensorzero-core/src/db/postgres/stored_config_writes.rs:1-40](), [crates/tensorzero-core/src/db/postgres/stored_config_writes.rs:64-67]()

## Inference System

The inference system manages the lifecycle of a request from client input to model response, handling both streaming and non-streaming scenarios. For details, see [Inference System](#4.2).

### Type Transformations
Inference requests undergo several type transformations to normalize inputs, resolve external resources, apply templates, and prepare for provider-specific calls. The `Input` type from the client is first converted to `LazyResolvedInput` (where file URLs are futures), then to `ResolvedInput` (where files are fetched), and finally to `RequestMessage` for templating and provider interaction [crates/tensorzero-core/src/inference/types/mod.rs:39-47]().

| Type | Role |
|------|------|
| `Params` | Raw parameters from the API/Client [crates/tensorzero-core/src/endpoints/inference.rs:86-140]() |
| `Input` | Client-provided input messages [crates/tensorzero-core/src/inference/types/mod.rs:77]() |
| `LazyResolvedInput` | Input with pending network/storage fetches [crates/tensorzero-core/src/inference/types/mod.rs:121]() |
| `ResolvedInput` | Input with all external resources resolved [crates/tensorzero-core/src/inference/types/mod.rs:121]() |
| `RequestMessage` | Templated input ready for provider [crates/tensorzero-core/src/inference/types/mod.rs:141]() |
| `ModelInferenceRequest` | Unified request sent to a specific provider [crates/tensorzero-core/src/inference/types/mod.rs:135]() |
| `ProviderInferenceResponse` | Raw response normalized from a provider [crates/tensorzero-core/src/inference/types/mod.rs:139]() |

**Sources**: [crates/tensorzero-core/src/endpoints/inference.rs:86-140](), [crates/tensorzero-core/src/inference/types/mod.rs:39-47](), [crates/tensorzero-core/src/inference/types/mod.rs:77](), [crates/tensorzero-core/src/inference/types/mod.rs:121](), [crates/tensorzero-core/src/inference/types/mod.rs:135](), [crates/tensorzero-core/src/inference/types/mod.rs:139](), [crates/tensorzero-core/src/inference/types/mod.rs:141]()

## Variants and Strategies

Variants define how a function should execute inference, enabling different strategies for interacting with LLMs. For details, see [Variants and Strategies](#4.3).

- **ChatCompletion**: Direct single-model inference, typically used for standard chat interactions [crates/tensorzero-core/src/variant/mod.rs:92]().
- **BestOfN**: Generates multiple candidate responses concurrently and uses an LLM-based judge to select the best one [crates/tensorzero-core/src/variant/mod.rs:93]().
- **MixtureOfN**: Generates multiple candidate responses and uses an LLM-based fuser to synthesize a single, improved response [crates/tensorzero-core/src/variant/mod.rs:95]().
- **DICL**: Dynamic In-Context Learning, which augments prompts with relevant historical examples retrieved using embedding models [crates/tensorzero-core/src/variant/mod.rs:94]().
- **ChainOfThought**: A variant that structures the LLM's thought process to improve reasoning [crates/tensorzero-core/src/variant/mod.rs:96]().

**Sources**: [crates/tensorzero-core/src/variant/mod.rs:91-98](), [crates/tensorzero-core/src/variant/best_of_n_sampling.rs:1-50](), [crates/tensorzero-core/src/variant/mixture_of_n.rs:1-50]()

## Model Configuration and Management

Models are abstracted away from specific providers, allowing for flexible routing, fallbacks, timeout configurations, and cost tracking. For details, see [Model Configuration and Management](#4.4).

### Provider Routing
A `ModelConfig` defines an ordered `routing` array of provider names [crates/tensorzero-core/src/model.rs:118](). This array specifies the preferred order of providers to use for a given model. If the primary provider fails (e.g., due to a timeout or rate limit), the core library automatically attempts the next provider in the list, ensuring resilience [crates/tensorzero-core/src/model/mod.rs:149-165]().

### Cost Tracking
TensorZero tracks costs per model inference using `CostConfig` [crates/tensorzero-core/src/cost.rs:35-37](). This configuration allows for defining unified cost metrics (e.g., price per 1M tokens) across different providers, enabling consistent cost analysis and optimization.

**Sources**: [crates/tensorzero-core/src/model.rs:117-125](), [crates/tensorzero-core/src/model/mod.rs:149-165](), [crates/tensorzero-core/src/cost.rs:1-40]()

## Experimentation and A/B Testing

TensorZero provides native support for A/B testing and adaptive experimentation to continuously improve model performance and user experience. For details, see [Experimentation and A/B Testing](#4.5).

### Experimentation Flow

```mermaid
graph LR
    subgraph "FunctionConfig"
        VariantA["Variant A (Weight: 0.8)"]
        VariantB["Variant B (Weight: 0.2)"]
    end
    
    Request["Inference Request"] --> Sampler["ExperimentationConfig<br/>(experimentation/mod.rs)"]
    Sampler -->|"Static Sampling"| VariantA
    Sampler -->|"Episode Consistency"| VariantB
    
    VariantA --> ClickHouse["ClickHouse<br/>(db/clickhouse/mod.rs)"]
    VariantB --> ClickHouse
    ClickHouse --> Optimizer["Autopilot / Optimizer"]
    Optimizer -->|"Update Weights"| Sampler
```
**Diagram: Experimentation Loop**

- **Static Experimentation**: Variants are assigned fixed weights, and traffic is split according to these predefined proportions [crates/tensorzero-stored-config/src/stored_function_config.rs:60]().
- **Adaptive Experimentation**: Variant weights are updated automatically based on observed performance metrics (e.g., feedback, evaluation scores) using algorithms like Thompson Sampling [crates/tensorzero-stored-config/src/stored_function_config.rs:59-60]().
- **Namespace-based Experiments**: Allows running multiple experiments concurrently by segmenting traffic based on namespaces [crates/tensorzero-core/src/experimentation/mod.rs:1-4]().
- **Episode Consistency**: Ensures that the same variant is used for all inferences within a single logical "episode" (e.g., a user session or a multi-turn conversation), preventing jarring changes in model behavior [crates/tensorzero-core/src/db/postgres/experimentation.rs:1-20]().

**Sources**: [crates/tensorzero-core/src/config/mod.rs:1-4](), [crates/tensorzero-stored-config/src/stored_function_config.rs:58-63](), [crates/tensorzero-core/src/db/postgres/experimentation.rs:1-23](), [crates/tensorzero-core/src/experimentation/mod.rs:1-4]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/gateway/src/cli.rs](crates/gateway/src/cli.rs)
- [crates/tensorzero-core/src/config/mod.rs](crates/tensorzero-core/src/config/mod.rs)
- [crates/tensorzero-core/src/config/path.rs](crates/tensorzero-core/src/config/path.rs)
- [crates/tensorzero-core/src/config/snapshot/canonical_hash.rs](crates/tensorzero-core/src/config/snapshot/canonical_hash.rs)
- [crates/tensorzero-core/src/config/snapshot/fixtures/chat_function_unversioned.toml](crates/tensorzero-core/src/config/snapshot/fixtures/chat_function_unversioned.toml)
- [crates/tensorzero-core/src/config/snapshot/fixtures/empty.toml](crates/tensorzero-core/src/config/snapshot/fixtures/empty.toml)
- [crates/tensorzero-core/src/config/snapshot/fixtures/kitchen_sink.toml](crates/tensorzero-core/src/config/snapshot/fixtures/kitchen_sink.toml)
- [crates/tensorzero-core/src/config/snapshot/fixtures/models_multi_provider.toml](crates/tensorzero-core/src/config/snapshot/fixtures/models_multi_provider.toml)
- [crates/tensorzero-core/src/config/snapshot/fixtures/multi_variant_types.toml](crates/tensorzero-core/src/config/snapshot/fixtures/multi_variant_types.toml)
- [crates/tensorzero-core/src/config/snapshot/fixtures/tools_and_metrics.toml](crates/tensorzero-core/src/config/snapshot/fixtures/tools_and_metrics.toml)
- [crates/tensorzero-core/src/config/snapshot/fixtures_tests.rs](crates/tensorzero-core/src/config/snapshot/fixtures_tests.rs)
- [crates/tensorzero-core/src/config/snapshot/mod.rs](crates/tensorzero-core/src/config/snapshot/mod.rs)
- [crates/tensorzero-core/src/config/span_map.rs](crates/tensorzero-core/src/config/span_map.rs)
- [crates/tensorzero-core/src/config/tests.rs](crates/tensorzero-core/src/config/tests.rs)
- [crates/tensorzero-core/src/config/unwritten.rs](crates/tensorzero-core/src/config/unwritten.rs)
- [crates/tensorzero-core/src/db/clickhouse/workflow_evaluation_queries.rs](crates/tensorzero-core/src/db/clickhouse/workflow_evaluation_queries.rs)
- [crates/tensorzero-core/src/db/postgres/file_writes.rs](crates/tensorzero-core/src/db/postgres/file_writes.rs)
- [crates/tensorzero-core/src/db/postgres/function_config_writes.rs](crates/tensorzero-core/src/db/postgres/function_config_writes.rs)
- [crates/tensorzero-core/src/db/postgres/stored_config_writes.rs](crates/tensorzero-core/src/db/postgres/stored_config_writes.rs)
- [crates/tensorzero-core/tests/e2e/db/config_queries.rs](crates/tensorzero-core/tests/e2e/db/config_queries.rs)
- [crates/tensorzero-node/lib/bindings/ResolvedTomlPathDirectory.ts](crates/tensorzero-node/lib/bindings/ResolvedTomlPathDirectory.ts)
- [crates/tensorzero-types/src/snapshot.rs](crates/tensorzero-types/src/snapshot.rs)
- [docs/deployment/valkey-redis.mdx](docs/deployment/valkey-redis.mdx)
- [docs/experimentation/scope-experiments-with-namespaces.mdx](docs/experimentation/scope-experiments-with-namespaces.mdx)
- [docs/gateway/api-reference/batch-inference.mdx](docs/gateway/api-reference/batch-inference.mdx)
- [docs/gateway/api-reference/inference-openai-compatible.mdx](docs/gateway/api-reference/inference-openai-compatible.mdx)
- [docs/gateway/api-reference/inference.mdx](docs/gateway/api-reference/inference.mdx)
- [docs/gateway/configuration-reference.mdx](docs/gateway/configuration-reference.mdx)
- [docs/gateway/data-model.mdx](docs/gateway/data-model.mdx)
- [docs/gateway/guides/inference-caching.mdx](docs/gateway/guides/inference-caching.mdx)
- [docs/gateway/guides/tool-use.mdx](docs/gateway/guides/tool-use.mdx)

</details>



## Purpose and Scope

The Configuration System manages the loading, validation, and runtime management of all TensorZero configuration. The primary interface is the `tensorzero.toml` file [docs/gateway/configuration-reference.mdx:6-10](), but the system also supports a "config-in-database" mode where configuration is stored and managed via PostgreSQL [crates/tensorzero-core/src/db/postgres/stored_config_writes.rs:18-34]().

The system handles parsing configuration files (with glob pattern support), validating relationships between components (e.g., ensuring variants reference existing models), initializing runtime structures, and maintaining configuration snapshots for reproducibility.

## The Config Struct

The `Config` struct [crates/tensorzero-core/src/config/mod.rs:149-170]() is the central runtime configuration object that holds all initialized configuration data:

| Field | Type | Purpose |
|-------|------|---------|
| `gateway` | `GatewayConfig` | HTTP server, observability, and export settings |
| `models` | `Arc<ModelTable>` | Model configurations and routing |
| `embedding_models` | `Arc<EmbeddingModelTable>` | Embedding model configurations |
| `functions` | `HashMap<String, Arc<FunctionConfig>>` | Function definitions and variants |
| `metrics` | `HashMap<String, MetricConfig>` | Metric definitions for evaluation |
| `tools` | `HashMap<String, Arc<StaticToolConfig>>` | Tool definitions for function calling |
| `evaluations` | `HashMap<String, Arc<EvaluationConfig>>` | Evaluation configurations |
| `templates` | `Arc<TemplateConfig<'static>>` | Loaded template engine with all templates |
| `object_store_info` | `Option<ObjectStoreInfo>` | Object storage configuration (S3/R2/filesystem) |
| `provider_types` | `ProviderTypesConfig` | Provider type default settings |
| `optimizers` | `HashMap<String, OptimizerInfo>` | Optimizer configurations (GEPA, fine-tuning) |
| `postgres` | `PostgresConfig` | PostgreSQL connection settings |
| `rate_limiting` | `RateLimitingConfig` | Rate limiting configuration |
| `http_client` | `TensorzeroHttpClient` | HTTP client for provider requests |
| `autopilot` | `AutopilotConfig` | Autopilot system settings and tool whitelists |
| `hash` | `SnapshotHash` | Unique hash identifying this configuration |

**Sources:** [crates/tensorzero-core/src/config/mod.rs:149-170]()

## Configuration Loading Pipeline

### High-Level Flow

```mermaid
graph TD
    subgraph "Source Selection"
        TOML["tensorzero.toml / Glob"]
        DB["Postgres (tensorzero schema)"]
    end

    subgraph "Parsing & Rehydration"
        SpanMap["SpanMap (for TOML)"]
        Rehydrate["Rehydrate (for DB)"]
    end

    subgraph "Initialization"
        Uninit["UninitializedConfig"]
        Validate["load_from_uninitialized / Validation"]
        Runtime["Config (Initialized)"]
    end

    TOML --> SpanMap
    DB --> Rehydrate
    SpanMap --> Uninit
    Rehydrate --> Uninit
    Uninit --> Validate
    Validate --> Runtime
```

The configuration loading process follows these stages:

1.  **Source Selection**: Configuration can be loaded from local TOML files or rehydrated from a PostgreSQL database [crates/tensorzero-core/src/config/rehydrate.rs:1-8]().
2.  **Parsing/Rehydration**: TOML files are parsed using a `SpanMap` to track source file byte ranges for error reporting [crates/tensorzero-core/src/config/span_map.rs:15-25](). Database configurations are "rehydrated" from `Stored*` types into `Uninitialized*` types [crates/tensorzero-core/src/config/rehydrate.rs:1-8]().
3.  **Deserialization**: Both paths converge on `UninitializedConfig`, which represents the raw configuration before component initialization [crates/tensorzero-core/src/config/mod.rs:1015-1035]().
4.  **Loading and Validation**: The system initializes components (e.g., compiling templates, setting up model tables) and performs cross-validation [crates/tensorzero-core/src/config/mod.rs:1037-1153]().

**Sources:** [crates/tensorzero-core/src/config/mod.rs:1015-1153](), [crates/tensorzero-core/src/config/rehydrate.rs:1-8](), [crates/tensorzero-core/src/config/span_map.rs:15-25]()

### Config-in-Database (Read Path)

TensorZero allows configuration to be stored in PostgreSQL tables under the `tensorzero` schema. The `rehydrate` module converts these stored entities back into uninitialized types.

```mermaid
graph LR
    StoredFunc["StoredFunctionConfig"]
    StoredVar["StoredVariantVersionConfig"]
    StoredFile["StoredFile (Templates)"]
    
    FileMap["FileMap (Uuid -> StoredFile)"]
    
    RehydrateFunc["rehydrate_function"]
    RehydrateVar["rehydrate_variant"]
    
    StoredFile --> FileMap
    StoredFunc --> RehydrateFunc
    StoredVar --> RehydrateVar
    FileMap --> RehydrateFunc
    FileMap --> RehydrateVar
    
    RehydrateFunc --> UninitFunc["UninitializedFunctionConfig"]
    RehydrateVar --> UninitVar["UninitializedVariantInfo"]
```

The `rehydrate_variant` function [crates/tensorzero-core/src/config/rehydrate.rs:177-210]() resolves `StoredFileRef`s into `ResolvedTomlPathData` using a preloaded `FileMap` [crates/tensorzero-core/src/config/rehydrate.rs:57-75](). This allows templates and schemas stored in the database to be treated as if they were local files during the initialization process.

**Sources:** [crates/tensorzero-core/src/config/rehydrate.rs:57-210]()

## Config File Organization and Globbing

### SpanMap and Error Reporting

The `SpanMap` [crates/tensorzero-core/src/config/span_map.rs:15-57]() is a critical component for providing high-quality error messages when configuration is spread across multiple files.

1.  **Padding**: When multiple files are merged, they are padded with whitespace so that their byte ranges are disjoint [crates/tensorzero-core/src/config/span_map.rs:98-101]().
2.  **Mapping**: The `SpanMap` maintains a `range_to_file` map [crates/tensorzero-core/src/config/span_map.rs:21-23]().
3.  **Lookup**: When a validation error occurs at a specific byte offset in the merged TOML, `SpanMap` identifies the source file and the local line number [crates/tensorzero-core/src/config/span_map.rs:133-153]().

**Sources:** [crates/tensorzero-core/src/config/span_map.rs:15-153]()

## Initialization and Validation Pipeline

The transformation from `UninitializedConfig` to `Config` involves several validation layers:

| Validation Layer | Function | Checks |
| :--- | :--- | :--- |
| **Model Table** | `ModelTable::load` | Provider credentials, routing validity, and default settings [crates/tensorzero-core/src/config/mod.rs:1056-1065](). |
| **Templates** | `TemplateConfig::initialize` | MiniJinja template syntax and relative path resolution [crates/tensorzero-core/src/config/mod.rs:1078-1085](). |
| **Variants** | `Variant::validate` | Model existence, template compatibility, and parameter bounds [crates/tensorzero-core/src/config/mod.rs:1108-1115](). |
| **Evaluations** | `EvaluationConfig::load` | Evaluator existence and metric name collisions [crates/tensorzero-core/src/config/mod.rs:1125-1135](). |

**Sources:** [crates/tensorzero-core/src/config/mod.rs:1037-1153]()

## Configuration Snapshots

Configuration snapshots [crates/tensorzero-core/src/config/snapshot/mod.rs]() enable reproducibility by capturing the exact state of inference logic (functions, variants, models) at a point in time.

-   **Snapshot Hash**: A unique hash of the configuration is calculated and stored with every inference [crates/tensorzero-core/src/config/mod.rs:166]().
-   **Runtime Overlay**: When loading a historical snapshot, runtime-specific infrastructure settings (e.g., `bind_address`, `postgres_url`) are overlaid from the current environment, while inference logic is preserved from the snapshot [crates/tensorzero-core/src/config/mod.rs:737-799]().

**Sources:** [crates/tensorzero-core/src/config/mod.rs:166-799](), [crates/tensorzero-core/src/config/snapshot/mod.rs]()

## Specialized Configuration Subsystems

### Object Store Configuration

The `ObjectStoreInfo` [crates/tensorzero-core/src/config/mod.rs:197-210]() manages storage for multimodal files (images, PDFs) used in inferences.

-   **Types**: Supports `Filesystem` (local) and `S3Compatible` (AWS S3, Cloudflare R2, etc.) [crates/tensorzero-core/src/config/mod.rs:202-208]().
-   **Validation**: During startup, the system attempts to write a validation file (`.tensorzero-validate`) to ensure the credentials and permissions are correct [crates/tensorzero-core/src/config/mod.rs:324-342]().

**Sources:** [crates/tensorzero-core/src/config/mod.rs:197-342]()

### Timeout Configuration

Timeouts can be configured globally, per model, or per variant [crates/tensorzero-core/src/config/mod.rs:125-135]().

-   **Non-Streaming**: Controls the `total_ms` for a complete response [crates/tensorzero-core/src/config/mod.rs:138-142]().
-   **Streaming**: Controls `ttft_ms` (Time To First Token) and `total_ms` [crates/tensorzero-core/src/config/mod.rs:145-150]().
-   **Constraint**: All specific timeouts must be less than or equal to the `global_outbound_http_timeout_ms` [crates/tensorzero-core/src/config/mod.rs:175-185]().

**Sources:** [crates/tensorzero-core/src/config/mod.rs:125-185]()

### Rate Limiting Configuration

TensorZero's rate limiting system is configured via the `[rate_limiting]` section in `tensorzero.toml` [docs/gateway/configuration-reference.mdx:10](). It supports both Postgres and Valkey (Redis-compatible) as backends [docs/deployment/valkey-redis.mdx:12-17]().

```mermaid
graph TD
    Config["Config"] --> RateLimitingConfig["RateLimitingConfig"]
    RateLimitingConfig --> PostgresBackend["Postgres (default)"]
    RateLimitingConfig --> ValkeyBackend["Valkey (TENSORZERO_VALKEY_URL)"]

    subgraph "Rate Limiting Configuration"
        RLConfig["[rate_limiting]"]
        RLConfig -- "Global limits" --> GlobalLimits["rate_limiting.global"]
        RLConfig -- "Per-API key limits" --> ApiKeyLimits["rate_limiting.api_keys"]
        RLConfig -- "Per-endpoint limits" --> EndpointLimits["rate_limiting.endpoints"]
    end

    GlobalLimits --> "max_requests_per_minute"
    ApiKeyLimits --> "max_requests_per_minute"
    EndpointLimits --> "max_requests_per_minute"

    ValkeyBackend -- "TTL: 48h+" --> RateLimitKeys["Rate Limit Keys"]
    ValkeyBackend -- "TTL: <48h" --> CacheEntries["Cache Entries"]
```

Key aspects:
-   **Backend Selection**: If `TENSORZERO_VALKEY_URL` is set, Valkey is used; otherwise, Postgres is the default [docs/deployment/valkey-redis.mdx:88-91]().
-   **Eviction Policy**: When using a single Valkey instance for both rate limiting and caching, the `volatile-ttl` eviction policy is recommended. Rate limiting keys have a minimum TTL of 48 hours, ensuring they are evicted last under memory pressure compared to cache entries (default 24 hours) [docs/deployment/valkey-redis.mdx:93-105]().
-   **Dedicated Instances**: For stronger guarantees, separate Valkey instances can be used for rate limiting and caching, allowing different eviction policies (e.g., `noeviction` for rate limiting, `volatile-lru` for caching) [docs/deployment/valkey-redis.mdx:108-129]().

**Sources:** [docs/gateway/configuration-reference.mdx:10](), [docs/deployment/valkey-redis.mdx:12-129]()

### Tool Configuration

Tools, also known as function calling, are defined in the `[tools]` section of `tensorzero.toml` [docs/gateway/configuration-reference.mdx:10](). They allow LLMs to interact with external systems.

```mermaid
graph TD
    Config["Config"] --> ToolsMap["tools: HashMap<String, Arc<StaticToolConfig>>"]
    ToolsMap --> ToolConfig["StaticToolConfig"]

    subgraph "Tool Definition"
        ToolConfig -- "name" --> ToolName["String"]
        ToolConfig -- "description" --> ToolDescription["String"]
        ToolConfig -- "parameters" --> JSONSchemaPath["Path to JSON Schema file"]
        ToolConfig -- "strict (optional)" --> StrictValidation["Boolean"]
    end

    JSONSchemaPath --> JSONSchemaFile["tools/get_temperature.json"]
    JSONSchemaFile -- "Defines tool arguments" --> ToolParameters["JSON Schema"]

    FunctionConfig["FunctionConfig (type: chat)"] -- "tools = [\"tool_name\"]" --> ToolConfig
    InferenceRequest["POST /inference"] -- "additional_tools" --> DynamicTool["Dynamic Tool Definition"]
    InferenceRequest -- "allowed_tools" --> AllowedToolNames["List of Tool Names"]
```

Key aspects:
-   **Definition**: Tools are defined with a `name`, `description`, and a `parameters` field pointing to a JSON Schema file [docs/gateway/guides/tool-use.mdx:43-47](). An optional `strict` boolean can enforce strict schema validation [docs/gateway/guides/tool-use.mdx:47]().
-   **Attachment**: Tools are attached to `chat` type functions in the `[functions]` section [docs/gateway/guides/tool-use.mdx:49-52]().
-   **Dynamic Tools**: Tools can also be defined dynamically at inference time via the `additional_tools` field in the `/inference` request body [docs/gateway/api-reference/inference.mdx:23-24](). This allows for runtime tool creation.
-   **Allowed Tools**: The `allowed_tools` field in an inference request can restrict which configured or dynamic tools the model is permitted to call [docs/gateway/api-reference/inference.mdx:127-132]().

**Sources:** [docs/gateway/configuration-reference.mdx:10](), [docs/gateway/guides/tool-use.mdx:43-52](), [docs/gateway/api-reference/inference.mdx:23-141](), [docs/gateway/api-reference/batch-inference.mdx:38-54]()

---

# Page: Inference System

# Inference System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tensorzero-core/src/cache.rs](crates/tensorzero-core/src/cache.rs)
- [crates/tensorzero-core/src/db/postgres/batch_inference.rs](crates/tensorzero-core/src/db/postgres/batch_inference.rs)
- [crates/tensorzero-core/src/embeddings.rs](crates/tensorzero-core/src/embeddings.rs)
- [crates/tensorzero-core/src/endpoints/batch_inference.rs](crates/tensorzero-core/src/endpoints/batch_inference.rs)
- [crates/tensorzero-core/src/endpoints/feedback/mod.rs](crates/tensorzero-core/src/endpoints/feedback/mod.rs)
- [crates/tensorzero-core/src/endpoints/inference.rs](crates/tensorzero-core/src/endpoints/inference.rs)
- [crates/tensorzero-core/src/error/mod.rs](crates/tensorzero-core/src/error/mod.rs)
- [crates/tensorzero-core/src/inference/mod.rs](crates/tensorzero-core/src/inference/mod.rs)
- [crates/tensorzero-core/src/inference/types/batch.rs](crates/tensorzero-core/src/inference/types/batch.rs)
- [crates/tensorzero-core/src/inference/types/mod.rs](crates/tensorzero-core/src/inference/types/mod.rs)
- [crates/tensorzero-core/src/model.rs](crates/tensorzero-core/src/model.rs)
- [crates/tensorzero-core/src/observability/genai_conventions.rs](crates/tensorzero-core/src/observability/genai_conventions.rs)
- [crates/tensorzero-core/src/observability/internal_metrics.rs](crates/tensorzero-core/src/observability/internal_metrics.rs)
- [crates/tensorzero-core/src/observability/mod.rs](crates/tensorzero-core/src/observability/mod.rs)
- [crates/tensorzero-core/src/observability/openinference_conventions.rs](crates/tensorzero-core/src/observability/openinference_conventions.rs)
- [crates/tensorzero-core/src/providers/dummy.rs](crates/tensorzero-core/src/providers/dummy.rs)
- [crates/tensorzero-core/src/utils/mock.rs](crates/tensorzero-core/src/utils/mock.rs)
- [crates/tensorzero-core/src/utils/mod.rs](crates/tensorzero-core/src/utils/mod.rs)
- [crates/tensorzero-core/src/variant/best_of_n_sampling.rs](crates/tensorzero-core/src/variant/best_of_n_sampling.rs)
- [crates/tensorzero-core/src/variant/chat_completion/mod.rs](crates/tensorzero-core/src/variant/chat_completion/mod.rs)
- [crates/tensorzero-core/src/variant/dicl.rs](crates/tensorzero-core/src/variant/dicl.rs)
- [crates/tensorzero-core/src/variant/mixture_of_n.rs](crates/tensorzero-core/src/variant/mixture_of_n.rs)
- [crates/tensorzero-core/src/variant/mod.rs](crates/tensorzero-core/src/variant/mod.rs)
- [crates/tensorzero-core/tests/e2e/db/batch_inference_endpoint_internals.rs](crates/tensorzero-core/tests/e2e/db/batch_inference_endpoint_internals.rs)
- [crates/tensorzero-core/tests/e2e/db/cache_queries.rs](crates/tensorzero-core/tests/e2e/db/cache_queries.rs)
- [crates/tensorzero-core/tests/e2e/db/model_inference_queries.rs](crates/tensorzero-core/tests/e2e/db/model_inference_queries.rs)
- [crates/tensorzero-core/tests/e2e/db/model_provider_statistics_queries.rs](crates/tensorzero-core/tests/e2e/db/model_provider_statistics_queries.rs)
- [crates/tensorzero-core/tests/e2e/db/postgres/pooled_inference_writes.rs](crates/tensorzero-core/tests/e2e/db/postgres/pooled_inference_writes.rs)
- [crates/tensorzero-core/tests/e2e/otel.rs](crates/tensorzero-core/tests/e2e/otel.rs)
- [crates/tensorzero-inference-types/Cargo.toml](crates/tensorzero-inference-types/Cargo.toml)
- [crates/tensorzero-inference-types/src/lib.rs](crates/tensorzero-inference-types/src/lib.rs)
- [crates/tensorzero-inference-types/src/provider_trait.rs](crates/tensorzero-inference-types/src/provider_trait.rs)
- [crates/tensorzero-inference-types/src/serde_helpers.rs](crates/tensorzero-inference-types/src/serde_helpers.rs)
- [crates/tensorzero-inference-types/src/utils.rs](crates/tensorzero-inference-types/src/utils.rs)

</details>



## Purpose

The Inference System is the core request processing engine in `tensorzero-core`. It transforms client requests through a multi-stage pipeline: input normalization → function resolution → variant selection → model routing → provider execution → response handling. This system handles the complete inference lifecycle including input transformation, variant sampling with A/B testing, model provider failover, caching, streaming response processing, and observability data collection.

## Architecture Overview

### Complete Request Flow

The inference system processes requests through a pipeline of transformations from HTTP input to provider API calls. The main entry point for the standard inference API is `inference_handler` which calls the core `inference` logic.

**Complete Inference Pipeline Diagram**
```mermaid
graph TB
    HTTPRequest["HTTP POST /inference<br/>Params struct"]
    
    InferenceHandler["inference_handler()<br/>crates/tensorzero-core/src/endpoints/inference.rs:206"]
    InferenceFunc["inference()<br/>crates/tensorzero-core/src/endpoints/inference.rs:320"]
    
    FindFunction["find_function()<br/>Returns Arc&lt;FunctionConfig&gt;"]
    
    ValidateInput["function.validate_inference_params()<br/>Check input structure"]
    
    InputTransform["Input::into_lazy_resolved_input()<br/>Create LazyResolvedInput"]
    
    PrepareVariants["prepare_candidate_variants()<br/>Build BTreeMap&lt;String, Arc&lt;VariantInfo&gt;&gt;"]
    
    CheckSampling["needs_sampling?<br/>(pinned or dynamic variant)"]
    
    SampleVariant["experimentation.sample()<br/>Episode-consistent selection"]
    
    InferVariant["infer_variant()<br/>crates/tensorzero-core/src/endpoints/inference.rs:896"]
    
    VariantInfer["variant.infer() or infer_stream()<br/>Returns InferenceResult"]
    
    ModelInfer["ModelConfig::infer() or infer_stream()<br/>crates/tensorzero-core/src/model.rs:496 or 636"]
    
    ProviderIteration["For provider in model.routing[]"]
    
    CacheLookup["cache_lookup()<br/>Check ModelInferenceCache table"]
    
    ProviderCall["provider.infer()<br/>HTTP call to LLM API"]
    
    WriteDB["Write to ClickHouse:<br/>- ChatInference/JsonInference<br/>- ModelInference<br/>- InferenceTags"]
    
    Response["InferenceResponse or<br/>Sse&lt;InferenceResultStream&gt;"]
    
    HTTPRequest --> InferenceHandler
    InferenceHandler --> InferenceFunc
    InferenceFunc --> FindFunction
    FindFunction --> ValidateInput
    ValidateInput --> InputTransform
    InputTransform --> PrepareVariants
    PrepareVariants --> CheckSampling
    
    CheckSampling -->|"needs_sampling=true"| SampleVariant
    CheckSampling -->|"needs_sampling=false"| InferVariant
    SampleVariant --> InferVariant
    
    InferVariant --> VariantInfer
    VariantInfer --> ModelInfer
    ModelInfer --> ProviderIteration
    ProviderIteration --> CacheLookup
    
    CacheLookup -->|"Cache Hit"| Response
    CacheLookup -->|"Cache Miss"| ProviderCall
    ProviderCall --> WriteDB
    WriteDB --> Response
```

**Sources:** [crates/tensorzero-core/src/endpoints/inference.rs:206-679](), [crates/tensorzero-core/src/endpoints/inference.rs:896-1158]()

### Core Components

| Component | File Location | Responsibility |
|-----------|---------------|----------------|
| `inference()` | [crates/tensorzero-core/src/endpoints/inference.rs:320-679]() | Top-level orchestration: function resolution, variant sampling, result handling |
| `infer_variant()` | [crates/tensorzero-core/src/endpoints/inference.rs:896-1158]() | Per-variant execution: input resolution, variant invocation, database writes |
| `InferenceConfig` | [crates/tensorzero-core/src/variant/mod.rs:134-150]() | Request-scoped configuration: templates, tools, IDs, extra_body/headers |
| `InferenceClients` | [crates/tensorzero-core/src/endpoints/inference.rs:38-46]() | Shared client resources: HTTP client, cache, database connections, rate limiting |
| `VariantInfo` | [crates/tensorzero-core/src/variant/mod.rs:65-72]() | Variant wrapper: inner variant implementation + top-level timeouts |

**Sources:** [crates/tensorzero-core/src/endpoints/inference.rs:38-46](), [crates/tensorzero-core/src/endpoints/inference.rs:320-679](), [crates/tensorzero-core/src/variant/mod.rs:65-72]()

## Input Processing Pipeline

### Input Type Transformations

TensorZero transforms input through several types to handle network fetching and templating. This ensures that resources like remote image URLs are fetched exactly once and normalized before being passed to model providers.

**Natural Language to Code Entity Mapping: Input Flow**
```mermaid
graph LR
    Input["Input<br/>(tensorzero_types::Input)"]
    
    LazyResolvedInput["LazyResolvedInput<br/>(files as futures)"]
    
    ResolvedInput["ResolvedInput<br/>(files fetched)"]
    
    RequestMessage["RequestMessage<br/>(templates applied)"]
    
    StoredInput["StoredInput<br/>(for ClickHouse)"]
    
    Input -->|"into_lazy_resolved_input()"| LazyResolvedInput
    LazyResolvedInput -->|"resolve()"| ResolvedInput
    ResolvedInput -->|"apply_chat_template()"| RequestMessage
    LazyResolvedInput -->|"into_stored_input()"| StoredInput
```

**Sources:** [crates/tensorzero-core/src/inference/types/mod.rs:1-47](), [crates/tensorzero-core/src/inference/types/resolved_input.rs:1-100]()

### Input Type Lifecycle

| Type | Location | Purpose | Key Characteristics |
|------|----------|---------|---------------------|
| `Input` | [crates/tensorzero-core/src/inference/types/mod.rs:77-77]() | HTTP request deserialization | Raw client input, no validation yet |
| `LazyResolvedInput` | [crates/tensorzero-core/src/inference/types/resolved_input.rs:43-47]() | Files as lazy futures | Network fetching deferred until needed |
| `ResolvedInput` | [crates/tensorzero-core/src/inference/types/resolved_input.rs:214-218]() | Files fully fetched | Ready for templating, all data in memory |
| `RequestMessage` | [crates/tensorzero-inference-types/src/lib.rs:141-141]() | Templates applied | Variant-specific, ready for model provider |
| `StoredInput` | [crates/tensorzero-core/src/inference/types/stored_input.rs:16-20]() | Files as object store paths | Persisted to ClickHouse ChatInference/JsonInference |

**Sources:** [crates/tensorzero-core/src/inference/types/mod.rs:1-142](), [crates/tensorzero-core/src/inference/types/resolved_input.rs:1-100]()

## Function and Variant Resolution

### Function Lookup

The `find_function()` helper resolves which function to execute based on the `Params` provided in the HTTP request. Exactly one of `function_name` or `model_name` must be provided.

**Sources:** [crates/tensorzero-core/src/endpoints/inference.rs:1160-1205](), [crates/tensorzero-core/src/endpoints/inference.rs:89-93]()

### Variant Selection and Sampling

The `prepare_candidate_variants()` function determines which variants are eligible for execution. If a `variant_name` is pinned in the request, only that variant is considered. Otherwise, the system uses the experimentation engine to sample a variant.

**Sources:** [crates/tensorzero-core/src/endpoints/inference.rs:1207-1352](), [crates/tensorzero-core/src/endpoints/inference.rs:573-679]()

## Model Provider Routing

### Provider Iteration and Failover

TensorZero supports multiple providers for a single model. If the primary provider fails (e.g., due to a timeout or rate limit), the system automatically attempts the next provider in the `routing` array defined in the configuration.

**Model Provider Execution Diagram**
```mermaid
graph TB
    ModelInfer["ModelConfig::infer()"]
    
    IterateProviders["for provider_name in routing"]
    
    GetProvider["ModelTable::get_provider()"]
    
    BuildRequest["ModelInferenceRequestBuilder"]
    
    CacheLookup["CacheManager::get_model_inference()"]
    
    ProviderCall["InferenceProvider::infer()"]
    
    CheckResult["Result?"]
    
    Success["Return Response"]
    
    Failure["Try Next Provider"]
    
    ModelInfer --> IterateProviders
    IterateProviders --> GetProvider
    GetProvider --> BuildRequest
    BuildRequest --> CacheLookup
    
    CacheLookup -->|"Hit"| Success
    CacheLookup -->|"Miss"| ProviderCall
    
    ProviderCall --> CheckResult
    CheckResult -->|"Ok"| Success
    CheckResult -->|"Err"| Failure
    Failure --> IterateProviders
```

**Sources:** [crates/tensorzero-inference-types/src/provider_trait.rs:15-15](), [crates/tensorzero-core/src/model.rs:496-634]()

## Caching and Response Handling

### Caching Strategy

Caching is implemented at the model provider level using the `CacheManager`. It supports both non-streaming and streaming responses. Cache keys are generated based on the normalized `ModelInferenceRequest`.

**Sources:** [crates/tensorzero-core/src/cache.rs:26-30](), [crates/tensorzero-core/src/endpoints/inference.rs:27-27]()

### Streaming vs Non-Streaming

TensorZero handles both streaming (Server-Sent Events) and non-streaming responses. 

1.  **Non-Streaming**: The system waits for the full response from the provider, processes it, and returns a single JSON object.
2.  **Streaming**: The system returns an `Sse` response. It peeks at the first chunk to ensure the connection is successful, then pipes the provider's stream to the client while simultaneously collecting chunks in the background to log the full response to ClickHouse.

**Sources:** [crates/tensorzero-core/src/endpoints/inference.rs:3-4](), [crates/tensorzero-core/src/endpoints/inference.rs:103-103](), [crates/tensorzero-core/src/inference/types/streams.rs:126-129]()

### Batch Inference

The Batch Inference system ([crates/tensorzero-core/src/endpoints/batch_inference.rs]()) allows for processing large volumes of requests asynchronously. 

1.  **Start**: The client calls `/start_batch_inference` with a list of inputs.
2.  **Execution**: TensorZero initiates a batch job with the selected provider (e.g., OpenAI Batch API).
3.  **Polling**: The client polls `/poll_batch_inference/{batch_id}` to check status and retrieve results once completed.

**Sources:** [crates/tensorzero-core/src/endpoints/batch_inference.rs:127-133](), [crates/tensorzero-core/src/endpoints/batch_inference.rs:149-162]()

---

# Page: Variants and Strategies

# Variants and Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tensorzero-core/src/cache.rs](crates/tensorzero-core/src/cache.rs)
- [crates/tensorzero-core/src/config/provider_types.rs](crates/tensorzero-core/src/config/provider_types.rs)
- [crates/tensorzero-core/src/embeddings.rs](crates/tensorzero-core/src/embeddings.rs)
- [crates/tensorzero-core/src/experimentation/mod.rs](crates/tensorzero-core/src/experimentation/mod.rs)
- [crates/tensorzero-core/src/experimentation/track_and_stop/mod.rs](crates/tensorzero-core/src/experimentation/track_and_stop/mod.rs)
- [crates/tensorzero-core/src/inference/types/extra_body.rs](crates/tensorzero-core/src/inference/types/extra_body.rs)
- [crates/tensorzero-core/src/inference/types/extra_headers.rs](crates/tensorzero-core/src/inference/types/extra_headers.rs)
- [crates/tensorzero-core/src/model.rs](crates/tensorzero-core/src/model.rs)
- [crates/tensorzero-core/src/observability/genai_conventions.rs](crates/tensorzero-core/src/observability/genai_conventions.rs)
- [crates/tensorzero-core/src/observability/mod.rs](crates/tensorzero-core/src/observability/mod.rs)
- [crates/tensorzero-core/src/observability/openinference_conventions.rs](crates/tensorzero-core/src/observability/openinference_conventions.rs)
- [crates/tensorzero-core/src/providers/dummy.rs](crates/tensorzero-core/src/providers/dummy.rs)
- [crates/tensorzero-core/src/utils/retries.rs](crates/tensorzero-core/src/utils/retries.rs)
- [crates/tensorzero-core/src/variant/best_of_n_sampling.rs](crates/tensorzero-core/src/variant/best_of_n_sampling.rs)
- [crates/tensorzero-core/src/variant/chat_completion/mod.rs](crates/tensorzero-core/src/variant/chat_completion/mod.rs)
- [crates/tensorzero-core/src/variant/dicl.rs](crates/tensorzero-core/src/variant/dicl.rs)
- [crates/tensorzero-core/src/variant/mixture_of_n.rs](crates/tensorzero-core/src/variant/mixture_of_n.rs)
- [crates/tensorzero-core/src/variant/mod.rs](crates/tensorzero-core/src/variant/mod.rs)
- [crates/tensorzero-core/tests/e2e/db/cache_queries.rs](crates/tensorzero-core/tests/e2e/db/cache_queries.rs)
- [crates/tensorzero-core/tests/e2e/db/postgres/stored_configs/mod.rs](crates/tensorzero-core/tests/e2e/db/postgres/stored_configs/mod.rs)
- [crates/tensorzero-core/tests/e2e/otel.rs](crates/tensorzero-core/tests/e2e/otel.rs)
- [crates/tensorzero-stored-config/AGENTS.md](crates/tensorzero-stored-config/AGENTS.md)
- [crates/tensorzero-stored-config/Cargo.toml](crates/tensorzero-stored-config/Cargo.toml)

</details>



This page describes the variant system in TensorZero, which enables different inference strategies for functions. Variants define how to transform input into output using LLMs, including basic chat completion, multi-candidate selection, in-context learning, and composite strategies.

For information about model configuration and provider routing, see [Model Configuration and Management](#4.4). For details on how variants are selected at runtime through experimentation, see [Experimentation and A/B Testing](#4.5).

## Overview

Variants are the core abstraction for defining inference strategies in TensorZero. Each function can have multiple variants, allowing A/B testing and experimentation. All variants are encapsulated within the `VariantConfig` enum and managed by `VariantInfo`.

A variant consists of:
- **Type**: The inference strategy (ChatCompletion, BestOfNSampling, MixtureOfN, DICL, ChainOfThought)
- **Configuration**: Parameters specific to the variant type (model, templates, temperature, etc.)
- **Templates**: MiniJinja templates for formatting messages
- **Metadata**: Weight for experimentation, timeouts, and namespace scoping.

**Sources**: [crates/tensorzero-core/src/variant/mod.rs:61-98]()

## Variant Type Hierarchy

```mermaid
graph TB
    VariantInfo["VariantInfo (Top-level wrapper)"]
    VariantConfig["VariantConfig (Enum of variant types)"]
    
    VariantInfo -->|contains| VariantConfig
    VariantInfo -->|contains| TimeoutsConfig["TimeoutsConfig"]
    
    VariantConfig -->|ChatCompletion| ChatCompletionConfig["ChatCompletionConfig"]
    VariantConfig -->|BestOfNSampling| BestOfNSamplingConfig["BestOfNSamplingConfig"]
    VariantConfig -->|MixtureOfN| MixtureOfNConfig["MixtureOfNConfig"]
    VariantConfig -->|Dicl| DiclConfig["DiclConfig"]
    VariantConfig -->|ChainOfThought| ChainOfThoughtConfig["ChainOfThoughtConfig (DEPRECATED)"]
    
    subgraph ExecutionLogic ["Execution Logic (variant/mod.rs)"]
        ChatCompletionConfig -.->|infer| InferLogic["infer() / infer_stream()"]
        BestOfNSamplingConfig -.->|infer| InferLogic
        MixtureOfNConfig -.->|infer| InferLogic
        DiclConfig -.->|infer| InferLogic
    end
```

**Sources**: [crates/tensorzero-core/src/variant/mod.rs:65-98](), [crates/tensorzero-core/src/variant/mod.rs:102-129]()

## ChatCompletion Variant

The `ChatCompletionConfig` is the simplest and most common variant type. It sends a single request to a model provider and returns the response.

### Configuration Structure

| Field | Type | Description |
|-------|------|-------------|
| `model` | `Arc<str>` | Model name to use (references models table) |
| `temperature` | `Option<f32>` | Sampling temperature (0.0-2.0) |
| `top_p` | `Option<f32>` | Nucleus sampling parameter |
| `max_tokens` | `Option<u32>` | Maximum tokens to generate |
| `presence_penalty` | `Option<f32>` | Penalize new tokens based on presence |
| `frequency_penalty` | `Option<f32>` | Penalize repeated tokens |
| `seed` | `Option<u32>` | Random seed for deterministic sampling |
| `stop_sequences` | `Option<Vec<String>>` | Sequences that stop generation |
| `json_mode` | `Option<JsonMode>` | JSON output mode (for JSON functions) |
| `retries` | `RetryConfig` | Retry configuration for transient failures |

**Sources**: [crates/tensorzero-core/src/variant/chat_completion/mod.rs:64-88]()

### JSON Mode and Implicit Tools

For JSON functions, TensorZero supports multiple JSON modes via the `JsonMode` enum. If a provider does not natively support structured outputs, TensorZero can use an implicit tool call to enforce the schema.

| Mode | Description |
|------|-------------|
| `Off` | No JSON formatting. |
| `On` | Loose JSON formatting (provider's `json_object` mode). |
| `Strict` | Strict JSON schema (provider's structured output). |
| `ImplicitTool` | Wraps schema in a tool call to force JSON output. |

**Sources**: [crates/tensorzero-core/src/variant/mod.rs:130-130](), [crates/tensorzero-core/src/tool.rs:50-50]()

## BestOfNSampling Variant

`BestOfNSamplingConfig` generates N candidate responses from different variants and uses an evaluator (judge) to select the best one.

### Execution Flow

```mermaid
sequenceDiagram
    participant Client
    participant BestOfN as BestOfNSamplingConfig
    participant Candidate1 as Variant 1
    participant Candidate2 as Variant 2
    participant Judge as Evaluator (ChatCompletion)
    
    Client->>BestOfN: infer()
    
    par Infer Candidates Concurrently
        BestOfN->>Candidate1: infer()
        BestOfN->>Candidate2: infer()
    end
    
    Candidate1-->>BestOfN: Result 1
    Candidate2-->>BestOfN: Result 2
    
    BestOfN->>BestOfN: Construct judge input with candidates
    BestOfN->>Judge: infer()
    Note over Judge: Judge returns JSON with 'answer_choice'
    Judge-->>BestOfN: {"thinking": "...", "answer_choice": 1}
    
    BestOfN->>BestOfN: Extract selected candidate
    BestOfN-->>Client: Result 1
```

**Sources**: [crates/tensorzero-core/src/variant/best_of_n_sampling.rs:46-84](), [crates/tensorzero-core/src/variant/mod.rs:93-93]()

## MixtureOfN Variant

`MixtureOfNConfig` is similar to BestOfNSampling but uses a **fuser** instead of a judge. The fuser synthesizes a new response by combining information from all candidates, rather than selecting one.

**Key Differences from BestOfN**:
- **Output**: Newly generated content synthesized from candidates, rather than selecting one existing candidate.
- **Fuser**: A `ChatCompletionConfig` that takes all candidate outputs as input and produces the final response.

**Sources**: [crates/tensorzero-core/src/variant/mixture_of_n.rs:50-88](), [crates/tensorzero-core/src/variant/mod.rs:95-95]()

## DICL Variant (Dynamic In-Context Learning)

`DiclConfig` implements retrieval-augmented generation by finding similar historical examples (datapoints) and including them in the prompt.

### Retrieval Strategy
1. **Embed**: The input is serialized and sent to an `EmbeddingModel`.
2. **Retrieve**: The system queries ClickHouse (using `get_dicl_examples`) for the `k` nearest neighbors based on cosine distance.
3. **Augment**: Retrieved examples are formatted as few-shot messages and prepended to the prompt.

```mermaid
graph LR
    Input["Input"] --> Embed["Embedding Model"]
    Embed --> Query["ClickHouse (get_dicl_examples)"]
    Query --> Examples["Top K Examples"]
    Examples --> Augment["Augmented Prompt"]
    Augment --> Gen["Generation Model"]
    Gen --> Output["Inference Result"]
```

**Sources**: [crates/tensorzero-core/src/variant/dicl.rs:52-81](), [crates/tensorzero-core/src/embeddings.rs:54-105]()

## Tool Use Strategy

TensorZero provides first-class support for tool use (function calling). Tools can be defined statically in `tensorzero.toml` or dynamically at inference time.

- **Static Tools**: Defined in the `[tools]` section and attached to functions.
- **Dynamic Tools**: Provided in the `additional_tools` field of the `/inference` request.
- **Allowed Tools**: The `allowed_tools` field can restrict which tools the model is permitted to call for a specific request.

**Sources**: [crates/tensorzero-core/src/observability/genai_conventions.rs:129-143]()

## Inference Caching Strategy

The gateway supports caching at the model request level to reduce latency and cost.

- **Modes**: `on`, `off`, `write_only`, `read_only`.
- **Backend**: Valkey (if `TENSORZERO_VALKEY_URL` is set) or ClickHouse.
- **TTL**: Configurable via `gateway.cache.valkey.ttl_s` (default 24h).
- **Cache Key**: Generated based on the model, prompt, and parameters. Variants like `BestOfN` use an `extra_cache_key` to ensure candidate requests are cached correctly.

**Sources**: [crates/tensorzero-core/src/cache.rs:26-30](), [crates/tensorzero-core/src/variant/mod.rs:148-149]()

## Batch Inference Strategy

The `/batch_inference` endpoint allows for asynchronous processing, which is often cheaper.
- **Limitations**: Only `chat_completion` variants are supported. Fallbacks, retries, and streaming are disabled for batches.
- **Data Flow**: The gateway validates requests, samples a variant, and routes to the provider's batch API. Results are polled and eventually stored in the `ChatInference` and `ModelInference` tables.

**Sources**: [crates/tensorzero-core/src/model.rs:59-62]()

---

# Page: Model Configuration and Management

# Model Configuration and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/deployment/valkey-redis.mdx](docs/deployment/valkey-redis.mdx)
- [docs/experimentation/scope-experiments-with-namespaces.mdx](docs/experimentation/scope-experiments-with-namespaces.mdx)
- [docs/gateway/api-reference/batch-inference.mdx](docs/gateway/api-reference/batch-inference.mdx)
- [docs/gateway/api-reference/inference-openai-compatible.mdx](docs/gateway/api-reference/inference-openai-compatible.mdx)
- [docs/gateway/api-reference/inference.mdx](docs/gateway/api-reference/inference.mdx)
- [docs/gateway/configuration-reference.mdx](docs/gateway/configuration-reference.mdx)
- [docs/gateway/data-model.mdx](docs/gateway/data-model.mdx)
- [docs/gateway/guides/inference-caching.mdx](docs/gateway/guides/inference-caching.mdx)
- [docs/gateway/guides/tool-use.mdx](docs/gateway/guides/tool-use.mdx)
- [docs/integrations/model-providers/deepseek.mdx](docs/integrations/model-providers/deepseek.mdx)
- [docs/integrations/model-providers/fireworks.mdx](docs/integrations/model-providers/fireworks.mdx)
- [docs/integrations/model-providers/gcp-vertex-ai-anthropic.mdx](docs/integrations/model-providers/gcp-vertex-ai-anthropic.mdx)
- [docs/integrations/model-providers/gcp-vertex-ai-gemini.mdx](docs/integrations/model-providers/gcp-vertex-ai-gemini.mdx)
- [docs/integrations/model-providers/google-ai-studio-gemini.mdx](docs/integrations/model-providers/google-ai-studio-gemini.mdx)
- [docs/integrations/model-providers/index.mdx](docs/integrations/model-providers/index.mdx)
- [docs/integrations/model-providers/openai-compatible.mdx](docs/integrations/model-providers/openai-compatible.mdx)
- [docs/integrations/model-providers/vllm.mdx](docs/integrations/model-providers/vllm.mdx)
- [docs/operations/manage-credentials.mdx](docs/operations/manage-credentials.mdx)

</details>



This page documents the model configuration system in TensorZero, including `ModelConfig` and `EmbeddingModelConfig` structures, provider routing and fallback logic, timeout configuration, cost tracking, and credential management.

For information about how models are used during inference execution, see [Inference System (4.2)](). For details on specific provider implementations, see [Provider Integrations (5)]().

## Overview

TensorZero's model configuration system manages inference models and embedding models through two primary structures: `ModelConfig` for chat/JSON inference and `EmbeddingModelConfig` for embeddings. Both support:

- **Provider routing**: Ordered list of providers to try for each request.
- **Automatic fallback**: Continues to the next provider in the `routing` array if one fails.
- **Timeout configuration**: Multi-level timeouts (model-level, provider-level, and global).
- **Cost tracking**: Configuration for tracking token and request costs.
- **Cache integration**: Automatic cache lookups before making provider requests.
- **Relay mode support**: Optional bypass for relay gateway scenarios.

**Sources**: [crates/tensorzero-core/src/model.rs:117-125](), [crates/tensorzero-core/src/embeddings.rs:159-163]()

## Model Configuration Data Structures

### Inference Model Configuration

```mermaid
classDiagram
    class ModelConfig {
        +Vec~Arc~str~~ routing
        +HashMap~Arc~str~, ModelProvider~ providers
        +TimeoutsConfig timeouts
        +bool skip_relay
        +Option~Namespace~ namespace
    }
    
    class UninitializedModelConfig {
        +Vec~Arc~str~~ routing
        +HashMap~Arc~str~, UninitializedModelProvider~ providers
        +TimeoutsConfig timeouts
        +Option~bool~ skip_relay
        +Option~Namespace~ namespace
        +load() Result~ModelConfig~
    }
    
    class ModelProvider {
        +Arc~str~ name
        +ProviderConfig config
        +Option~ExtraHeadersConfig~ extra_headers
        +Option~ExtraBodyConfig~ extra_body
        +TimeoutsConfig timeouts
        +bool discard_unknown_chunks
    }
    
    class TimeoutsConfig {
        +StreamingTimeouts streaming
        +NonStreamingTimeouts non_streaming
    }
    
    UninitializedModelConfig --> ModelConfig : "load()"
    ModelConfig --> ModelProvider : "contains"
    ModelProvider --> TimeoutsConfig : "has"
```
**Model Configuration Structure**
Sources: [crates/tensorzero-core/src/model.rs:117-125](), [crates/tensorzero-core/src/model.rs:130-139](), [crates/tensorzero-core/src/model.rs:857-867]()

The `ModelConfig` struct manages inference models with provider routing, fallback, and timeouts. The loading process converts `UninitializedModelConfig` (deserialized from TOML or loaded from Postgres) into `ModelConfig` with validated provider configurations.

**Sources**: [crates/tensorzero-core/src/model.rs:117-125](), [crates/tensorzero-core/src/model.rs:130-139](), [crates/tensorzero-core/src/model.rs:857-867]()

### Embedding Model Configuration

The `EmbeddingModelConfig` follows a similar pattern but with a simpler timeout structure (single `timeout_ms` instead of streaming/non-streaming splits).

**Sources**: [crates/tensorzero-core/src/embeddings.rs:130-138](), [crates/tensorzero-core/src/embeddings.rs:159-163]()

## Provider Routing and Fallback Logic

### Inference Model Provider Routing

The system iterates through the `routing` array. If a provider returns an error (including timeouts), the system moves to the next provider in the list.

```mermaid
sequenceDiagram
    participant Client
    participant ModelConfig
    participant Provider1
    participant Provider2
    participant Cache as ClickHouse/Valkey
    
    Client->>ModelConfig: infer(request)
    
    loop For each provider in routing
        ModelConfig->>Cache: cache_lookup()
        alt Cache hit
            Cache-->>ModelConfig: Cached response
            ModelConfig-->>Client: Return cached
        else Cache miss
            ModelConfig->>Provider1: infer()
            alt Provider1 succeeds
                Provider1-->>ModelConfig: Response
                ModelConfig->>Cache: start_cache_write()
                ModelConfig-->>Client: Return response
            else Provider1 fails
                Provider1-->>ModelConfig: Error (log & continue)
                ModelConfig->>Provider2: infer()
                Note over ModelConfig, Provider2: Continue until success or end of routing
            end
        end
    end
    alt All providers exhausted
        ModelConfig-->>Client: Error (ModelProvidersExhausted)
    end
```
**Model Provider Routing and Fallback**
Sources: [crates/tensorzero-core/src/model.rs:448-568](), [crates/tensorzero-core/src/model.rs:571-668]()

## Timeout Configuration

TensorZero supports three levels of timeouts:

1.  **Global Timeout**: `gateway.global_outbound_http_timeout_ms` sets a hard limit on any outbound request.
2.  **Model-level Timeout**: Configured in `ModelConfig.timeouts`, applying to the total time for all provider attempts.
3.  **Provider-level Timeout**: Configured in `ModelProvider.timeouts`, applying to a single attempt.

Timeouts are split into `streaming` (TTFT and total) and `non_streaming` (total) configurations.

**Sources**: [crates/tensorzero-core/src/model.rs:120](), [crates/tensorzero-core/src/model.rs:864](), [crates/tensorzero-core/src/model.rs:870-880]()

## Cost Tracking

TensorZero tracks costs per model and provider. Costs are defined in `CostConfig` and can be specified as:
- `input_cost_per_token`: Cost per input token.
- `output_cost_per_token`: Cost per output token.
- `cost_per_request`: Flat cost per request.

The system uses `compute_cost` to calculate the total cost of an inference based on the reported `Usage` (tokens) and the configured cost entries.

**Sources**: [crates/tensorzero-core/src/model.rs:35-37](), [crates/tensorzero-core/src/model.rs:104-113](), [crates/tensorzero-core/src/cost.rs:35-37]()

## Credential Management

Credentials can be sourced from multiple locations, managed by `CredentialLocationWithFallback`:

- **Environment Variables**: `env::VAR_NAME`
- **Hardcoded**: Plaintext string (not recommended for production)
- **GCP/AWS SDKs**: Automatic resolution from service accounts or IAM roles.
- **Dynamic**: `dynamic::ARGUMENT_NAME` allows credentials to be provided at inference time via the `credentials` field in the request body. This is supported by the `/inference` endpoint [docs/gateway/api-reference/inference.mdx:177-208]() and the `/openai/v1/chat/completions` endpoint via `tensorzero::credentials` [docs/gateway/api-reference/inference-openai-compatible.mdx:55-87]().

During the `load()` process, TensorZero resolves these locations into active credentials. In **Relay Mode**, credential validation is skipped unless `skip_relay` is set, as the gateway forwards requests to another TensorZero instance that handles the final provider authentication.

**Sources**: [crates/tensorzero-core/src/model.rs:63-65](), [crates/tensorzero-core/src/model.rs:162-164](), [crates/tensorzero-core/src/providers/gcp_vertex_anthropic.rs:93-109](), [docs/gateway/api-reference/inference.mdx:177-208](), [docs/gateway/api-reference/inference-openai-compatible.mdx:55-87]()

## Configuration Loading and Rehydration

TensorZero can load configuration from a static TOML file or from a Postgres database (**Config-in-DB**).

### Rehydration from Database
When loading from Postgres, the system "rehydrates" stored JSONB configurations into the `Uninitialized*` types used by the runtime.

```mermaid
flowchart TD
    DB[(Postgres)] --> Query["load_config_from_db()"]
    Query --> Stored["StoredModelConfig (JSONB)"]
    Stored --> Rehydrate["rehydrate_model()"]
    Rehydrate --> Uninit["UninitializedModelConfig"]
    Uninit --> Load["ModelConfig::load()"]
    Load --> Runtime["ModelConfig (Arc)"]
```
**Configuration Rehydration Process**
Sources: [crates/tensorzero-core/src/config/rehydrate.rs:11-19](), [crates/tensorzero-core/src/config/rehydrate.rs:59-75](), [crates/tensorzero-core/src/db/postgres/stored_config_queries.rs:103-106]()

The `rehydrate` module handles resolving `StoredFileRef`s (template pointers) into `ResolvedTomlPathData` using a `FileMap` pre-loaded from the `stored_files` table.

**Sources**: [crates/tensorzero-core/src/config/rehydrate.rs:11-19](), [crates/tensorzero-core/src/config/rehydrate.rs:59-75](), [crates/tensorzero-core/src/db/postgres/stored_config_queries.rs:103-106]()

## Content Block Filtering

Before sending a request to a provider, TensorZero filters content blocks to ensure compatibility. This is handled by `filter_content_blocks`.

- **Unknown Blocks**: Scoped to specific models/providers using `model_name` or `provider_name`. Blocks not matching the current target are stripped.
- **Thought Blocks**: Scoped using `provider_type`. For example, a "thought" (reasoning) block for Anthropic will be removed if the fallback provider is OpenAI.

**Sources**: [crates/tensorzero-core/src/model.rs:225-247](), [crates/tensorzero-core/src/model.rs:287-318]()

---

# Page: Experimentation and A/B Testing

# Experimentation and A/B Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tensorzero-core/src/config/provider_types.rs](crates/tensorzero-core/src/config/provider_types.rs)
- [crates/tensorzero-core/src/experimentation/mod.rs](crates/tensorzero-core/src/experimentation/mod.rs)
- [crates/tensorzero-core/src/experimentation/track_and_stop/mod.rs](crates/tensorzero-core/src/experimentation/track_and_stop/mod.rs)
- [crates/tensorzero-core/src/inference/types/extra_body.rs](crates/tensorzero-core/src/inference/types/extra_body.rs)
- [crates/tensorzero-core/src/inference/types/extra_headers.rs](crates/tensorzero-core/src/inference/types/extra_headers.rs)
- [crates/tensorzero-core/src/utils/retries.rs](crates/tensorzero-core/src/utils/retries.rs)
- [crates/tensorzero-core/tests/e2e/db/postgres/stored_configs/mod.rs](crates/tensorzero-core/tests/e2e/db/postgres/stored_configs/mod.rs)
- [crates/tensorzero-stored-config/AGENTS.md](crates/tensorzero-stored-config/AGENTS.md)
- [crates/tensorzero-stored-config/Cargo.toml](crates/tensorzero-stored-config/Cargo.toml)
- [docs/experimentation/run-adaptive-ab-tests.mdx](docs/experimentation/run-adaptive-ab-tests.mdx)
- [docs/experimentation/run-static-ab-tests.mdx](docs/experimentation/run-static-ab-tests.mdx)
- [docs/gateway/guides/retries-fallbacks.mdx](docs/gateway/guides/retries-fallbacks.mdx)
- [examples/docs/guides/experimentation/run-adaptive-ab-tests/main.py](examples/docs/guides/experimentation/run-adaptive-ab-tests/main.py)
- [examples/docs/guides/experimentation/run-adaptive-ab-tests/uv.lock](examples/docs/guides/experimentation/run-adaptive-ab-tests/uv.lock)
- [examples/docs/guides/operations/set-up-auth-for-tensorzero/uv.lock](examples/docs/guides/operations/set-up-auth-for-tensorzero/uv.lock)

</details>



This page explains TensorZero's experimentation system for A/B testing LLM variants. The system supports static weight-based sampling, adaptive bandit algorithms, and namespace-based experiments with episode-consistent sampling.

For information about evaluating model performance, see [Evaluation Framework](#10.1). For information about optimization techniques, see [Workflow Evaluations](#10.2).

## Overview

TensorZero's experimentation system enables controlled testing of different LLM variants (prompts, models, or strategies) in production. Each function can define an experimentation configuration that controls how variants are sampled for incoming inference requests [docs/experimentation/run-adaptive-ab-tests.mdx:45-76]().

The system provides three types of experimentation:

1. **Static Experimentation**: Fixed probability weights for each variant [docs/experimentation/run-static-ab-tests.mdx:15-32]()
2. **Adaptive Experimentation**: Automatic weight adjustment using track-and-stop bandit algorithms [docs/experimentation/run-adaptive-ab-tests.mdx:167-171]()
3. **Namespace Experimentation**: Per-customer or per-tenant variant assignments [docs/experimentation/run-adaptive-ab-tests.mdx:176-179]()

All sampling is **episode-consistent**: once a variant is selected for an episode, all subsequent inferences in that episode use the same variant [docs/experimentation/run-static-ab-tests.mdx:34-36](). This ensures consistent user experiences in multi-turn conversations.

**Key Design Principles**

```mermaid
graph TB
    InferenceRequest["InferenceRequest<br/>{episode_id, namespace}"]
    EpisodeCheck["Episode Consistency Check<br/>Hash episode_id"]
    NamespaceCheck["Namespace Routing<br/>Check namespace config"]
    Sampling["Variant Sampling<br/>Static or Adaptive"]
    VariantExecution["Execute Selected Variant"]
    
    InferenceRequest --> EpisodeCheck
    EpisodeCheck --> NamespaceCheck
    NamespaceCheck --> Sampling
    Sampling --> VariantExecution
    
    EpisodeCheck -.->|"Same episode_id<br/>→ same variant"| Sampling
    NamespaceCheck -.->|"Namespace match<br/>→ dedicated variants"| Sampling
```

**Title**: Experimentation Flow Overview

Sources: [docs/experimentation/run-static-ab-tests.mdx:34-36](), [docs/experimentation/run-adaptive-ab-tests.mdx:91-112]()

## Configuration Structure

Experimentation is configured in the `[functions.function_name.experimentation]` section of `tensorzero.toml`. The configuration determines which variants are candidates for sampling and how they are selected [docs/experimentation/run-adaptive-ab-tests.mdx:45-76]().

### Static Experimentation

Static experimentation uses fixed probability weights for each variant. Weights can be specified as a map of variant names to numerical weights [docs/experimentation/run-static-ab-tests.mdx:69-84]().

```toml
[functions.my_function.experimentation]
type = "static"
candidate_variants = {"variant_a" = 0.7, "variant_b" = 0.3}
```

**Characteristics**:
- Weights are automatically normalized if they don't sum to 1.0 [docs/experimentation/run-static-ab-tests.mdx:88-93]().
- Variants not listed in `candidate_variants` are excluded from normal sampling but can be used as fallbacks [docs/experimentation/run-static-ab-tests.mdx:95-119]().
- If `candidate_variants` is a list instead of a map, the gateway samples between them with equal probability (uniform sampling) [docs/experimentation/run-static-ab-tests.mdx:17-32]().

### Adaptive Experimentation

Adaptive experimentation automatically adjusts variant weights based on feedback metrics using a track-and-stop algorithm for best-arm identification [docs/experimentation/run-adaptive-ab-tests.mdx:167-171]().

```toml
[functions.extract_entities.experimentation]
type = "adaptive"
candidate_variants = ["gpt-5-mini-good-prompt", "gpt-5-mini-bad-prompt"]
metric = "exact_match"
update_period_s = 60
```

**Key Configuration Fields**:
| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `type` | `"adaptive"` | Yes | Enables adaptive experimentation |
| `metric` | string | Yes | Name of metric to optimize (must be defined in `[metrics]`) [docs/experimentation/run-adaptive-ab-tests.mdx:68-76]() |
| `candidate_variants` | list | Yes | The set of variants to experiment with |
| `update_period_s` | integer | No | How often (in seconds) to update the variant weights [docs/experimentation/run-adaptive-ab-tests.mdx:69]() |

**Algorithm**: The adaptive experiment uses customizable parameters like `epsilon` and `delta` to trade off the speed of the experiment with statistical confidence [docs/experimentation/run-adaptive-ab-tests.mdx:172-174](). The core logic for this is implemented in the `track_and_stop` module [crates/tensorzero-core/src/experimentation/track_and_stop/mod.rs:1-42](). The `TrackAndStopState` enum [crates/tensorzero-core/src/experimentation/track_and_stop/mod.rs:157-177]() represents the current state of the experiment (e.g., `Stopped`, `NurseryOnly`, `BanditsOnly`). The `compute_track_and_stop_state` function [crates/tensorzero-core/src/experimentation/track_and_stop/mod.rs:134-152]() reconstructs the state from configuration and feedback data.

Sources: [docs/experimentation/run-adaptive-ab-tests.mdx:41-76](), [docs/experimentation/run-static-ab-tests.mdx:64-84](), [crates/tensorzero-core/src/experimentation/track_and_stop/mod.rs:1-42](), [crates/tensorzero-core/src/experimentation/track_and_stop/mod.rs:134-152](), [crates/tensorzero-core/src/experimentation/track_and_stop/mod.rs:157-177]()

## Episode-Consistent Sampling

Episode-consistent sampling ensures that all inferences within the same episode use the same variant. This is critical for maintaining conversation coherence in multi-turn interactions [docs/experimentation/run-static-ab-tests.mdx:34-36]().

### Sampling Mechanism

```mermaid
graph LR
    EpisodeID["episode_id<br/>(UUID)"]
    Hash["Hash Function<br/>episode_id → u64"]
    WeightedSelection["Weighted Random Selection<br/>Using hash as seed"]
    SelectedVariant["Selected Variant"]
    
    Weights["Variant Weights<br/>{A: 0.9, B: 0.1}"]
    Weights --> WeightedSelection
    
    EpisodeID --> Hash
    Hash --> WeightedSelection
    WeightedSelection --> SelectedVariant
```

**Title**: Episode-Consistent Variant Selection

**Implementation Details**:
- **Deterministic Results**: For a given set of weights, the same `episode_id` always yields the same variant [docs/experimentation/run-static-ab-tests.mdx:34-36]().
- **Episode Lifecycle**: If a client does not provide an `episode_id`, the gateway generates a new one and returns it in the response [examples/docs/guides/experimentation/run-adaptive-ab-tests/main.py:38]().
- **Consistency across retries**: Even if a variant fails and a fallback is triggered, the initial sampling attempt for that episode remains deterministic [docs/experimentation/run-static-ab-tests.mdx:121-123]().

Sources: [docs/experimentation/run-static-ab-tests.mdx:34-36](), [examples/docs/guides/experimentation/run-adaptive-ab-tests/main.py:38]()

## Namespace-Based Experiments

Namespaces allow developers to scope experiments to specific subsets of users or customers [docs/experimentation/run-adaptive-ab-tests.mdx:176-179](). The `ExperimentationConfigWithNamespaces` struct [crates/tensorzero-core/src/experimentation/mod.rs:103-110]() holds the base configuration and a map of namespace-specific configurations. The `get_for_namespace` method [crates/tensorzero-core/src/experimentation/mod.rs:116-121]() retrieves the appropriate configuration.

### Namespace Resolution Flow

```mermaid
graph TB
    Request["Inference Request<br/>{namespace: 'customer_a'}"]
    LookupConfig["Lookup Namespace Config<br/>ExperimentationConfigWithNamespaces::get_for_namespace"]
    
    FoundConfig{{"Namespace<br/>Config Found?"}}
    NamespaceVariants["Use Namespace Variants<br/>(Specific Weights/Candidates)"]
    DefaultVariants["Use Default Variants<br/>(Global weights)"]
    
    Sampling["Sample from Candidate Variants"]
    
    Request --> LookupConfig
    LookupConfig --> FoundConfig
    FoundConfig -->|Yes| NamespaceVariants
    FoundConfig -->|No| DefaultVariants
    NamespaceVariants --> Sampling
    DefaultVariants --> Sampling
```

**Title**: Namespace Resolution and Variant Selection

**Key Implementation Points**:
- **Granular Control**: Different customers can be part of different experiments or have different default variants [docs/experimentation/run-adaptive-ab-tests.mdx:176-179]().
- **Priority**: Namespace-specific configurations override the global function experimentation settings.

Sources: [docs/experimentation/run-adaptive-ab-tests.mdx:176-179](), [docs/experimentation/run-static-ab-tests.mdx:125-129](), [crates/tensorzero-core/src/experimentation/mod.rs:103-110](), [crates/tensorzero-core/src/experimentation/mod.rs:116-121]()

## Variant Sampling and Fallback

When multiple candidate variants exist, the system samples one and attempts inference. If the selected variant fails, it attempts to fallback to other candidates or explicitly defined `fallback_variants` [docs/experimentation/run-static-ab-tests.mdx:121-123]().

```mermaid
sequenceDiagram
    participant Client
    participant Gateway as "TensorZero Gateway"
    participant Sampler as "Variant Sampler"
    participant Provider1 as "Model Provider A"
    participant Provider2 as "Model Provider B"
    
    Client->>Gateway: POST /inference {episode_id}
    Gateway->>Sampler: Sample variant (weights)
    Sampler-->>Gateway: variant_a
    
    Gateway->>Provider1: Execute inference
    Provider1-->>Gateway: Error (e.g. 429)
    Note over Gateway: Attempt fallback
    
    Gateway->>Sampler: Resample (remaining candidates)
    Sampler-->>Gateway: variant_b
    Gateway->>Provider2: Execute inference
    Provider2-->>Gateway: Success
    
    Gateway-->>Client: Response
```

**Title**: Variant Sampling with Fallback

**Fallback Behavior**:
1. **Resampling**: If a variant fails, the gateway first attempts to resample from the remaining `candidate_variants` [docs/experimentation/run-adaptive-ab-tests.mdx:158-159]().
2. **Fallback Chain**: Once candidates are exhausted, it attempts variants in the `fallback_variants` list in the order they are specified [docs/experimentation/run-static-ab-tests.mdx:121-123]().
3. **Episode Exclusion**: Note that episodes containing inferences that use different variants for the same function (due to fallbacks) are typically excluded from adaptive A/B testing calculations to maintain statistical integrity [docs/experimentation/run-adaptive-ab-tests.mdx:161-162]().
4. **Combined Strategies**: The system combines model provider routing, variant retries, and variant fallbacks in a specific order [docs/gateway/guides/retries-fallbacks.mdx:129-150]().

Sources: [docs/experimentation/run-adaptive-ab-tests.mdx:153-163](), [docs/experimentation/run-static-ab-tests.mdx:95-123](), [docs/gateway/guides/retries-fallbacks.mdx:129-150]()

## Adaptive Experimentation Feedback Loop

The adaptive system relies on a continuous loop of inference, feedback, and weight updates [docs/experimentation/run-adaptive-ab-tests.mdx:129-148]().

```mermaid
graph TB
    Inference["Inferences Generated<br/>(variants A, B)"]
    Feedback["Feedback Submitted<br/>via /feedback endpoint"]
    MetricStore["ClickHouse/Postgres<br/>Metric Storage"]
    
    WeightUpdate["Weight Update Process<br/>(Every update_period_s)"]
    NewWeights["Updated Weights<br/>(Favoring high performance)"]
    
    Inference --> Feedback
    Feedback --> MetricStore
    MetricStore --> WeightUpdate
    WeightUpdate --> NewWeights
    NewWeights --> Inference
```

**Title**: Adaptive Experimentation Feedback Loop

**Workflow**:
1. **Inference**: Gateway samples a variant and serves the request [docs/experimentation/run-adaptive-ab-tests.mdx:90-111]().
2. **Feedback**: The application sends feedback (e.g., "exact_match = true") for that inference ID using the `t0.feedback` method [examples/docs/guides/experimentation/run-adaptive-ab-tests/main.py:48-52]().
3. **Storage**: Feedback is stored in ClickHouse or Postgres [crates/tensorzero-stored-config/Cargo.toml:11]().
4. **Optimization**: The gateway periodically recalculates weights based on the performance of the `metric` across all `candidate_variants` [docs/experimentation/run-adaptive-ab-tests.mdx:129-148]().

Sources: [docs/experimentation/run-adaptive-ab-tests.mdx:115-148](), [examples/docs/guides/experimentation/run-adaptive-ab-tests/main.py:48-52](), [crates/tensorzero-stored-config/Cargo.toml:11]()

---

# Page: Provider Integrations

# Provider Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/autopilot-tools/tests/common/mod.rs](crates/autopilot-tools/tests/common/mod.rs)
- [crates/tensorzero-core/src/endpoints/openai_compatible/types/streaming.rs](crates/tensorzero-core/src/endpoints/openai_compatible/types/streaming.rs)
- [crates/tensorzero-core/src/endpoints/openai_compatible/types/usage.rs](crates/tensorzero-core/src/endpoints/openai_compatible/types/usage.rs)
- [crates/tensorzero-core/src/function/function_config.rs](crates/tensorzero-core/src/function/function_config.rs)
- [crates/tensorzero-core/src/providers/anthropic.rs](crates/tensorzero-core/src/providers/anthropic.rs)
- [crates/tensorzero-core/src/providers/aws_bedrock.rs](crates/tensorzero-core/src/providers/aws_bedrock.rs)
- [crates/tensorzero-core/src/providers/azure.rs](crates/tensorzero-core/src/providers/azure.rs)
- [crates/tensorzero-core/src/providers/deepseek.rs](crates/tensorzero-core/src/providers/deepseek.rs)
- [crates/tensorzero-core/src/providers/fireworks/mod.rs](crates/tensorzero-core/src/providers/fireworks/mod.rs)
- [crates/tensorzero-core/src/providers/gcp_vertex_anthropic.rs](crates/tensorzero-core/src/providers/gcp_vertex_anthropic.rs)
- [crates/tensorzero-core/src/providers/gcp_vertex_gemini/mod.rs](crates/tensorzero-core/src/providers/gcp_vertex_gemini/mod.rs)
- [crates/tensorzero-core/src/providers/google_ai_studio_gemini.rs](crates/tensorzero-core/src/providers/google_ai_studio_gemini.rs)
- [crates/tensorzero-core/src/providers/groq.rs](crates/tensorzero-core/src/providers/groq.rs)
- [crates/tensorzero-core/src/providers/hyperbolic.rs](crates/tensorzero-core/src/providers/hyperbolic.rs)
- [crates/tensorzero-core/src/providers/mistral.rs](crates/tensorzero-core/src/providers/mistral.rs)
- [crates/tensorzero-core/src/providers/openai/mod.rs](crates/tensorzero-core/src/providers/openai/mod.rs)
- [crates/tensorzero-core/src/providers/openrouter.rs](crates/tensorzero-core/src/providers/openrouter.rs)
- [crates/tensorzero-core/src/providers/sglang.rs](crates/tensorzero-core/src/providers/sglang.rs)
- [crates/tensorzero-core/src/providers/tgi.rs](crates/tensorzero-core/src/providers/tgi.rs)
- [crates/tensorzero-core/src/providers/together.rs](crates/tensorzero-core/src/providers/together.rs)
- [crates/tensorzero-core/src/providers/vllm.rs](crates/tensorzero-core/src/providers/vllm.rs)
- [crates/tensorzero-core/src/providers/xai.rs](crates/tensorzero-core/src/providers/xai.rs)

</details>



This document describes TensorZero's provider integration layer, which abstracts interactions with AI model providers (OpenAI, Anthropic, GCP Vertex AI, etc.) behind a unified interface. Provider integrations handle authentication, request/response transformation, streaming, error handling, and provider-specific features like tool use and thinking blocks.

For information about model configuration and routing logic, see [Model Configuration and Management](#4.4). For details on the inference pipeline that uses these providers, see [Inference System](#4.2).

## Provider Architecture Overview

The provider integration layer serves as an adapter between TensorZero's unified inference API and the diverse protocols of different AI model providers.

### Provider Type Hierarchy

```mermaid
graph TB
    subgraph "TensorZero Core"
        InferenceProvider["InferenceProvider Trait<br/>crates/tensorzero-core/src/inference/mod.rs"]
        EmbeddingProvider["EmbeddingProvider Trait<br/>crates/tensorzero-core/src/embeddings.rs"]
    end
    
    subgraph "Chat Providers"
        Anthropic["AnthropicProvider<br/>crates/tensorzero-core/src/providers/anthropic.rs"]
        OpenAI["OpenAIProvider<br/>crates/tensorzero-core/src/providers/openai/mod.rs"]
        Azure["AzureProvider<br/>crates/tensorzero-core/src/providers/azure.rs"]
        GCPVertexGemini["GCPVertexGeminiProvider<br/>crates/tensorzero-core/src/providers/gcp_vertex_gemini/mod.rs"]
        GCPVertexAnthropic["GCPVertexAnthropicProvider<br/>crates/tensorzero-core/src/providers/gcp_vertex_anthropic.rs"]
        GoogleAI["GoogleAIStudioGeminiProvider<br/>crates/tensorzero-core/src/providers/google_ai_studio_gemini.rs"]
        Fireworks["FireworksProvider<br/>crates/tensorzero-core/src/providers/fireworks/mod.rs"]
        Groq["GroqProvider<br/>crates/tensorzero-core/src/providers/groq.rs"]
        Mistral["MistralProvider<br/>crates/tensorzero-core/src/providers/mistral.rs"]
        Together["TogetherProvider<br/>crates/tensorzero-core/src/providers/together.rs"]
        DeepSeek["DeepSeekProvider<br/>crates/tensorzero-core/src/providers/deepseek.rs"]
        Hyperbolic["HyperbolicProvider<br/>crates/tensorzero-core/src/providers/hyperbolic.rs"]
        OpenRouter["OpenRouterProvider<br/>crates/tensorzero-core/src/providers/openrouter.rs"]
        SGLang["SGLangProvider<br/>crates/tensorzero-core/src/providers/sglang.rs"]
        TGI["TGIProvider<br/>crates/tensorzero-core/src/providers/tgi.rs"]
        VLLM["VLLMProvider<br/>crates/tensorzero-core/src/providers/vllm.rs"]
        XAI["XAIProvider<br/>crates/tensorzero-core/src/providers/xai.rs"]
        AWSBedrock["AWSBedrockProvider<br/>crates/tensorzero-core/src/providers/aws_bedrock.rs"]
    end
    
    subgraph "Embedding Providers"
        OpenAIEmbed["OpenAIProvider<br/>crates/tensorzero-core/src/providers/openai/mod.rs"]
        GCPEmbed["GCPVertexGeminiProvider<br/>crates/tensorzero-core/src/providers/gcp_vertex_gemini/mod.rs"]
        AzureEmbed["AzureProvider<br/>crates/tensorzero-core/src/providers/azure.rs"]
    end
    
    InferenceProvider --> Anthropic
    InferenceProvider --> OpenAI
    InferenceProvider --> Azure
    InferenceProvider --> GCPVertexGemini
    InferenceProvider --> GCPVertexAnthropic
    InferenceProvider --> GoogleAI
    InferenceProvider --> Fireworks
    InferenceProvider --> Groq
    InferenceProvider --> Mistral
    InferenceProvider --> Together
    InferenceProvider --> DeepSeek
    InferenceProvider --> Hyperbolic
    InferenceProvider --> OpenRouter
    InferenceProvider --> SGLang
    InferenceProvider --> TGI
    InferenceProvider --> VLLM
    InferenceProvider --> XAI
    InferenceProvider --> AWSBedrock
    
    EmbeddingProvider --> OpenAIEmbed
    EmbeddingProvider --> GCPEmbed
    EmbeddingProvider --> AzureEmbed
```

**Sources:** [crates/tensorzero-core/src/inference/mod.rs:34-39](), [crates/tensorzero-core/src/embeddings.rs:25-28](), [crates/tensorzero-core/src/providers/openai/mod.rs:131-141](), [crates/tensorzero-core/src/providers/gcp_vertex_gemini/mod.rs:92-103](), [crates/tensorzero-core/src/providers/gcp_vertex_anthropic.rs:62-70](), [crates/tensorzero-core/src/providers/fireworks/mod.rs:79-83](), [crates/tensorzero-core/src/providers/xai.rs:63-67](), [crates/tensorzero-core/src/providers/azure.rs:56-61](), [crates/tensorzero-core/src/providers/mistral.rs:75-82](), [crates/tensorzero-core/src/providers/together.rs:73-77](), [crates/tensorzero-core/src/providers/deepseek.rs:130-134](), [crates/tensorzero-core/src/providers/hyperbolic.rs:52-56](), [crates/tensorzero-core/src/providers/vllm.rs:45-50](), [crates/tensorzero-core/src/providers/tgi.rs:67-71]()

### Provider Trait Definitions

The `InferenceProvider` trait defines the core interface that all chat providers must implement:

| Method | Purpose | Signature |
|--------|---------|-----------|
| `infer` | Non-streaming inference | `async fn infer(&self, request: ProviderInferenceRequest, ...) -> Result<ProviderInferenceResponse>` |
| `infer_stream` | Streaming inference | `async fn infer_stream(&self, request: ProviderInferenceRequest, ...) -> Result<(Stream, String)>` |
| `start_batch_inference` | Start batch inference job | `async fn start_batch_inference(&self, requests: &[BatchRequestRow], ...) -> Result<StartBatchProviderInferenceResponse>` |
| `poll_batch_inference` | Poll batch job status | `async fn poll_batch_inference(&self, batch_request: &BatchRequestRow, ...) -> Result<PollBatchInferenceResponse>` |

**Sources:** [crates/tensorzero-core/src/inference/mod.rs:34-39](), [crates/tensorzero-core/src/providers/openai/mod.rs:34-39](), [crates/tensorzero-core/src/providers/xai.rs:147-159]()

## Credential Management

Provider integrations support multiple credential strategies to handle different deployment scenarios.

### Credential Types

```mermaid
graph TD
    Credential["Credential Enum<br/>crates/tensorzero-core/src/model.rs"]
    
    Static["Static(SecretString)<br/>Hardcoded in config"]
    Dynamic["Dynamic(String)<br/>Runtime lookup key"]
    Env["Env(String)<br/>Environment variable"]
    Missing["Missing<br/>Placeholder for optional"]
    Fallback["WithFallback<br/>Primary + Fallback"]
    
    Credential --> Static
    Credential --> Dynamic
    Credential --> Env
    Credential --> Missing
    Credential --> Fallback
    
    Fallback --> Static
    Fallback --> Dynamic
```

**Sources:** [crates/tensorzero-core/src/model.rs:55-55](), [crates/tensorzero-core/src/providers/xai.rs:83-91](), [crates/tensorzero-core/src/providers/fireworks/mod.rs:99-107]()

### Credential Resolution Flow

The credential resolution process varies by provider but follows a common pattern of converting the generic `Credential` into a provider-specific credential type.

**Example: xAI credential resolution**
```rust
// From crates/tensorzero-core/src/providers/xai.rs:113-145
impl XAICredentials {
    pub fn get_api_key<'a>(
        &'a self,
        dynamic_api_keys: &'a InferenceCredentials,
    ) -> Result<&'a SecretString, DelayedError> {
        match self {
            XAICredentials::Static(api_key) => Ok(api_key),
            XAICredentials::Dynamic(key_name) => dynamic_api_keys.get(key_name).ok_or_else(|| {
                DelayedError::new(ErrorDetails::ApiKeyMissing {
                    provider_name: PROVIDER_NAME.to_string(),
                    message: format!("Dynamic api key `{key_name}` is missing"),
                })
            }),
            XAICredentials::WithFallback { default, fallback } => {
                match default.get_api_key(dynamic_api_keys) {
                    Ok(key) => Ok(key),
                    Err(e) => {
                        e.log_at_level("Using fallback credential...", tracing::Level::WARN);
                        fallback.get_api_key(dynamic_api_keys)
                    }
                }
            }
            XAICredentials::None => Err(DelayedError::new(ErrorDetails::ApiKeyMissing { ... })),
        }
    }
}
```

**Sources:** [crates/tensorzero-core/src/providers/xai.rs:113-145](), [crates/tensorzero-core/src/providers/fireworks/mod.rs:130-164]()

### GCP SDK Credentials

GCP providers support automatic credential discovery using Google Cloud SDK through `GCPVertexCredentials`:

```mermaid
sequenceDiagram
    participant Provider as GCPVertexAnthropicProvider
    participant SDK as google_cloud_auth
    participant GCP as Google Cloud
    
    Provider->>SDK: make_gcp_sdk_credentials()
    SDK->>GCP: Discover credentials (ADC/Service Account)
    GCP-->>SDK: Credentials
    SDK-->>Provider: GCPVertexCredentials::Sdk(creds)
    
    Provider->>SDK: creds.headers()
    SDK->>GCP: Exchange for access token
    GCP-->>SDK: Authorization Headers
    Provider->>Provider: Attach to request
```

**Sources:** [crates/tensorzero-core/src/providers/gcp_vertex_anthropic.rs:93-109](), [crates/tensorzero-core/src/providers/gcp_vertex_gemini/mod.rs:180-182]()

## Request/Response Transformation

Each provider has its own API format. Provider integrations transform TensorZero's unified `ModelInferenceRequest` into provider-specific formats.

### Request Transformation Pipeline

```mermaid
graph LR
    ModelInferenceRequest["ModelInferenceRequest<br/>crates/tensorzero-core/src/inference/types/mod.rs"]
    
    subgraph "Provider-Specific Format"
        OpenAIReq["OpenAIResponsesRequest<br/>crates/tensorzero-core/src/providers/openai/responses.rs"]
        XAIReq["XAIRequest<br/>crates/tensorzero-core/src/providers/xai.rs"]
        FireworksReq["FireworksRequest<br/>crates/tensorzero-core/src/providers/fireworks/mod.rs"]
        GeminiBatchReq["GCPVertexGeminiBatchRequest<br/>crates/tensorzero-core/src/providers/gcp_vertex_gemini/mod.rs"]
        MistralReq["MistralRequest<br/>crates/tensorzero-core/src/providers/mistral.rs"]
        TogetherReq["TogetherRequest<br/>crates/tensorzero-core/src/providers/together.rs"]
        DeepSeekReq["DeepSeekRequest<br/>crates/tensorzero-core/src/providers/deepseek.rs"]
        HyperbolicReq["HyperbolicRequest<br/>crates/tensorzero-core/src/providers/hyperbolic.rs"]
        TGIReq["TGIRequest<br/>crates/tensorzero-core/src/providers/tgi.rs"]
        VLLMReq["VLLMRequest<br/>crates/tensorzero-core/src/providers/vllm.rs"]
    end
    
    ProviderInferenceResponse["ProviderInferenceResponse<br/>crates/tensorzero-core/src/inference/types/mod.rs"]
    
    ModelInferenceRequest --> OpenAIReq
    ModelInferenceRequest --> XAIReq
    ModelInferenceRequest --> FireworksReq
    ModelInferenceRequest --> MistralReq
    ModelInferenceRequest --> TogetherReq
    ModelInferenceRequest --> DeepSeekReq
    ModelInferenceRequest --> HyperbolicReq
    ModelInferenceRequest --> TGIReq
    ModelInferenceRequest --> VLLMReq
    
    OpenAIReq --> ProviderInferenceResponse
    XAIReq --> ProviderInferenceResponse
    FireworksReq --> ProviderInferenceResponse
    MistralReq --> ProviderInferenceResponse
    TogetherReq --> ProviderInferenceResponse
    DeepSeekReq --> ProviderInferenceResponse
    HyperbolicReq --> ProviderInferenceResponse
    TGIReq --> ProviderInferenceResponse
    VLLMReq --> ProviderInferenceResponse
```

**Sources:** [crates/tensorzero-core/src/providers/xai.rs:160-168](), [crates/tensorzero-core/src/providers/fireworks/mod.rs:184-186](), [crates/tensorzero-core/src/providers/openai/mod.rs:62-66](), [crates/tensorzero-core/src/providers/mistral.rs:183-193](), [crates/tensorzero-core/src/providers/together.rs:173-183](), [crates/tensorzero-core/src/providers/deepseek.rs:162-172](), [crates/tensorzero-core/src/providers/hyperbolic.rs:152-161](), [crates/tensorzero-core/src/providers/tgi.rs:156-174](), [crates/tensorzero-core/src/providers/vllm.rs:150-158]()

### Message Content Transformation

Providers have different formats for representing message content. For example, OpenAI-compatible providers often share logic for mapping TensorZero's `RequestMessage` to provider-specific roles and content blocks.

**Sources:** [crates/tensorzero-core/src/providers/openai/mod.rs:40-54](), [crates/tensorzero-core/src/providers/xai.rs:26-32]()

## Streaming Support

All providers support streaming inference via Server-Sent Events (SSE).

### Streaming Architecture

```mermaid
sequenceDiagram
    participant Gateway as InferenceSystem
    participant Provider as OpenAIProvider
    participant EventSource as TensorZeroEventSource
    participant ProviderAPI as Provider API
    
    Gateway->>Provider: infer_stream(request)
    Provider->>ProviderAPI: POST (stream=true)
    ProviderAPI-->>Provider: SSE Stream
    Provider->>EventSource: wrap(stream)
    Provider-->>Gateway: PeekableProviderInferenceResponseStream
    
    loop For each chunk
        Gateway->>Provider: stream.next()
        EventSource->>ProviderAPI: Read SSE Event
        ProviderAPI-->>EventSource: data: {...}
        EventSource-->>Provider: Event::Message
        Provider->>Provider: Map to ProviderInferenceResponseChunk
        Provider-->>Gateway: Chunk
    end
```

**Sources:** [crates/tensorzero-core/src/providers/openai/mod.rs:41-54](), [crates/tensorzero-core/src/providers/xai.rs:191-210](), [crates/tensorzero-core/src/providers/fireworks/mod.rs:218-240]()

### First Chunk Peeking

Providers use `peek_first_chunk` to validate the stream before returning it to the inference pipeline. This ensures that any immediate errors (like 401 Unauthorized) are caught before the stream is handed off.

**Sources:** [crates/tensorzero-core/src/inference/mod.rs:50-51](), [crates/tensorzero-core/src/providers/openai/mod.rs:49-54]()

## Provider-Specific Features

### Tool Use (Function Calling)

Providers support tool use with varying capabilities. OpenAI-compatible providers typically use `FunctionToolDef` and `ProviderToolCallConfig`.

**Sources:** [crates/tensorzero-core/src/providers/openai/mod.rs:67-70](), [crates/tensorzero-core/src/providers/gcp_vertex_gemini/mod.rs:64-68]()

### Thinking Blocks (Reasoning)

TensorZero supports "Thinking" or "Reasoning" blocks for models like Claude 3.7 or OpenAI o1/o3.

**Native Support:**
- **Anthropic/Gemini**: Support `thinking` parameters like `reasoning_effort` and `thinking_budget_tokens`.
- **OpenAI**: Uses `reasoning_effort` which maps to `thinkingConfig.thinkingLevel`.

**Tag-Based Parsing:**
For providers that don't have native reasoning blocks but return them inside tags (like `<think>`), TensorZero uses `process_think_blocks` to extract them.

**Sources:** [crates/tensorzero-core/src/providers/fireworks/mod.rs:53-60](), [crates/tensorzero-core/src/providers/gcp_vertex_gemini/mod.rs:78-82](), [crates/tensorzero-core/src/providers/openai/mod.rs:49-54]()

### Multimodal Input

TensorZero normalizes multimodal inputs (images, audio, files) across providers. For example, OpenAI-compatible providers map MIME types to specific block types like `image_url`, `input_audio`, or `file`.

**Sources:** [crates/tensorzero-core/src/providers/openai/mod.rs:114-127](), [crates/tensorzero-core/src/providers/gcp_vertex_gemini/mod.rs:47-53]()

## Batch Inference

Several providers support batch inference for processing large datasets asynchronously.

### Supported Batch Providers
- **GCP Vertex Gemini**: Uses Google Cloud Storage (GCS) for input and output files via `BatchConfig`.
- **OpenAI**: Uses the OpenAI Batches API.

**Sources:** [crates/tensorzero-core/src/providers/gcp_vertex_gemini/mod.rs:107-140](), [crates/tensorzero-core/src/providers/openai/mod.rs:37-39]()

## Extra Headers and Extra Body

The provider layer allows passthrough of arbitrary parameters to the underlying provider API via `extra_body` and `extra_headers`. This is useful for provider-specific features not yet natively supported by TensorZero (e.g., specific sampling parameters or experimental features).

**Sources:** [crates/tensorzero-core/src/inference/mod.rs:43-43](), [crates/tensorzero-core/src/providers/openai/mod.rs:43-43]()

## Provider Configuration Examples

### OpenAI

```toml
[models.gpt-4o]
routing = ["openai"]

[models.gpt-4o.providers.openai]
type = "openai"
model_name = "gpt-4o"
api_key_location = { location = "env", name = "OPENAI_API_KEY" }
```

### GCP Vertex AI (Gemini)

```toml
[models.gemini]
routing = ["gcp_vertex_gemini"]

[models.gemini.providers.gcp_vertex_gemini]
type = "gcp_vertex_gemini"
model_id = "gemini-2.0-flash"
location = "us-central1"
project_id = "my-gcp-project"
```

**Sources:** [crates/tensorzero-core/src/model.rs:117-125]()

---

# Page: Provider Abstraction Layer

# Provider Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/reqwest-sse-stream/src/lib.rs](crates/reqwest-sse-stream/src/lib.rs)
- [crates/tensorzero-core/src/config/gateway.rs](crates/tensorzero-core/src/config/gateway.rs)
- [crates/tensorzero-core/src/config/snapshot/gateway_config.rs](crates/tensorzero-core/src/config/snapshot/gateway_config.rs)
- [crates/tensorzero-core/src/endpoints/datasets/v1/conversion_utils.rs](crates/tensorzero-core/src/endpoints/datasets/v1/conversion_utils.rs)
- [crates/tensorzero-core/src/providers/azure.rs](crates/tensorzero-core/src/providers/azure.rs)
- [crates/tensorzero-core/src/providers/deepseek.rs](crates/tensorzero-core/src/providers/deepseek.rs)
- [crates/tensorzero-core/src/providers/fireworks/mod.rs](crates/tensorzero-core/src/providers/fireworks/mod.rs)
- [crates/tensorzero-core/src/providers/helpers.rs](crates/tensorzero-core/src/providers/helpers.rs)
- [crates/tensorzero-core/src/providers/hyperbolic.rs](crates/tensorzero-core/src/providers/hyperbolic.rs)
- [crates/tensorzero-core/src/providers/mistral.rs](crates/tensorzero-core/src/providers/mistral.rs)
- [crates/tensorzero-core/src/providers/openai/mod.rs](crates/tensorzero-core/src/providers/openai/mod.rs)
- [crates/tensorzero-core/src/providers/sglang.rs](crates/tensorzero-core/src/providers/sglang.rs)
- [crates/tensorzero-core/src/providers/tgi.rs](crates/tensorzero-core/src/providers/tgi.rs)
- [crates/tensorzero-core/src/providers/together.rs](crates/tensorzero-core/src/providers/together.rs)
- [crates/tensorzero-core/src/providers/vllm.rs](crates/tensorzero-core/src/providers/vllm.rs)
- [crates/tensorzero-core/src/providers/xai.rs](crates/tensorzero-core/src/providers/xai.rs)
- [crates/tensorzero-core/tests/e2e/streaming_errors.rs](crates/tensorzero-core/tests/e2e/streaming_errors.rs)
- [crates/tensorzero-error/Cargo.toml](crates/tensorzero-error/Cargo.toml)
- [crates/tensorzero-error/src/lib.rs](crates/tensorzero-error/src/lib.rs)
- [crates/tensorzero-http/Cargo.toml](crates/tensorzero-http/Cargo.toml)
- [crates/tensorzero-http/src/api_type.rs](crates/tensorzero-http/src/api_type.rs)
- [crates/tensorzero-http/src/error.rs](crates/tensorzero-http/src/error.rs)
- [crates/tensorzero-http/src/lib.rs](crates/tensorzero-http/src/lib.rs)
- [crates/tensorzero-node/lib/bindings/InferenceResponse.ts](crates/tensorzero-node/lib/bindings/InferenceResponse.ts)
- [crates/tensorzero-otel/src/exporter_wrapper.rs](crates/tensorzero-otel/src/exporter_wrapper.rs)
- [crates/tensorzero-stored-config/src/stored_gateway_config.rs](crates/tensorzero-stored-config/src/stored_gateway_config.rs)
- [crates/tensorzero-types-providers/Cargo.toml](crates/tensorzero-types-providers/Cargo.toml)
- [crates/tensorzero-types-providers/src/conversions.rs](crates/tensorzero-types-providers/src/conversions.rs)
- [crates/tensorzero-types-providers/src/lib.rs](crates/tensorzero-types-providers/src/lib.rs)
- [crates/tensorzero-types-providers/src/openai.rs](crates/tensorzero-types-providers/src/openai.rs)
- [crates/tensorzero-types/Cargo.toml](crates/tensorzero-types/Cargo.toml)
- [crates/tensorzero-types/src/usage.rs](crates/tensorzero-types/src/usage.rs)

</details>



## Purpose and Scope

The Provider Abstraction Layer is the core system that enables TensorZero to work with 15+ different LLM providers through a unified interface. This layer handles request normalization (converting TensorZero's internal format into provider-specific API requests), response normalization (converting provider responses back into TensorZero's unified format), credential management, error handling, and streaming support.

By isolating these types in the `tensorzero-types-providers` crate, the system ensures parallel compilation and tight incremental boundaries between provider implementations and the core library [crates/tensorzero-types-providers/src/lib.rs:1-18]().

## Architecture Overview

```mermaid
graph TB
    subgraph "Request Path"
        InferenceRequest["ModelInferenceRequest<br/>Unified Format"]
        ProviderRequest["ProviderInferenceRequest<br/>+ provider metadata"]
        InferenceProvider["InferenceProvider trait"]
    end
    
    subgraph "Provider Implementations"
        Anthropic["AnthropicProvider"]
        OpenAI["OpenAIProvider"]
        GCPVertex["GCPVertexGeminiProvider"]
        AWS["AWSBedrockProvider"]
        Mistral["MistralProvider"]
        Others["15+ other providers"]
    end
    
    subgraph "Provider-Specific Translation"
        AnthropicReq["AnthropicRequestBody"]
        OpenAIReq["OpenAIRequest"]
        MistralReq["MistralRequest"]
        ProviderAPIs["Provider APIs<br/>HTTP/SSE"]
    end
    
    subgraph "Response Path"
        ProviderResponses["Provider-specific responses"]
        NormalizedResponse["ProviderInferenceResponse<br/>Unified Format"]
    end
    
    InferenceRequest --> ProviderRequest
    ProviderRequest --> InferenceProvider
    
    InferenceProvider -.implements.-> Anthropic
    InferenceProvider -.implements.-> OpenAI
    InferenceProvider -.implements.-> GCPVertex
    InferenceProvider -.implements.-> AWS
    InferenceProvider -.implements.-> Mistral
    InferenceProvider -.implements.-> Others
    
    Anthropic --> AnthropicReq
    OpenAI --> OpenAIReq
    Mistral --> MistralReq
    
    AnthropicReq --> ProviderAPIs
    OpenAIReq --> ProviderAPIs
    MistralReq --> ProviderAPIs
    
    ProviderAPIs --> ProviderResponses
    ProviderResponses --> NormalizedResponse
```

**Sources:** [crates/tensorzero-core/src/inference/mod.rs](), [crates/tensorzero-core/src/providers/openai/mod.rs:131-152](), [crates/tensorzero-core/src/providers/mistral.rs:74-100]()

## The InferenceProvider Trait

The `InferenceProvider` trait defines the contract that all provider implementations must fulfill. It is defined in `tensorzero-core/src/inference/mod.rs` and provides core methods for inference and batch operations.

```mermaid
classDiagram
    class InferenceProvider {
        <<trait>>
        +infer() ProviderInferenceResponse
        +infer_stream() PeekableProviderInferenceResponseStream
        +start_batch_inference() StartBatchProviderInferenceResponse
        +poll_batch_inference() PollBatchInferenceResponse
    }
    
    class ProviderInferenceRequest {
        +request: ModelInferenceRequest
        +provider_name: str
        +model_name: str
        +model_inference_id: Uuid
    }
    
    class ProviderInferenceResponse {
        +output: Vec~ContentBlockOutput~
        +usage: Usage
        +latency: Latency
        +raw_request: String
        +raw_response: String
    }
    
    InferenceProvider ..> ProviderInferenceRequest : accepts
    InferenceProvider ..> ProviderInferenceResponse : returns
```

### Core Methods

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `infer()` | Non-streaming inference request | `Result<ProviderInferenceResponse, Error>` |
| `infer_stream()` | Streaming inference with SSE | `Result<(PeekableProviderInferenceResponseStream, String), Error>` |
| `start_batch_inference()` | Initiate batch inference job | `Result<StartBatchProviderInferenceResponse, Error>` |
| `poll_batch_inference()` | Check batch inference status | `Result<PollBatchInferenceResponse, Error>` |

All methods accept:
- `ProviderInferenceRequest` - contains the unified request and metadata [crates/tensorzero-core/src/inference/types/mod.rs:100-105]()
- `TensorzeroHttpClient` - HTTP client for making requests [crates/tensorzero-http/src/lib.rs:150-150]()
- `InferenceCredentials` - dynamic credentials map [crates/tensorzero-core/src/endpoints/inference.rs:30-30]()
- `ModelProviderRequestInfo` - provider configuration metadata [crates/tensorzero-core/src/model/mod.rs:56-56]()

**Sources:** [crates/tensorzero-core/src/inference/mod.rs](), [crates/tensorzero-core/src/providers/openai/mod.rs:403-696](), [crates/tensorzero-core/src/providers/mistral.rs:170-182]()

## Request Normalization Flow

```mermaid
sequenceDiagram
    participant Gateway
    participant Provider as "Provider (e.g. OpenAIProvider)"
    participant Translator as "Request Translator"
    participant HTTP as "HTTP Client"
    participant API as "Provider API"
    
    Gateway->>Provider: infer(ProviderInferenceRequest)
    Note over Provider: Extract unified request
    Provider->>Translator: Build provider-specific request
    Note over Translator: OpenAIRequest::new()
    Translator->>Translator: Convert messages (tensorzero_to_openai_messages)
    Translator->>Translator: Convert tools (prepare_chat_completion_tools)
    Translator->>Translator: Apply inference params
    Translator-->>Provider: Provider-specific JSON
    Provider->>Provider: Resolve credentials (get_api_key)
    Provider->>HTTP: POST with auth headers
    HTTP->>API: HTTP request
    API-->>HTTP: HTTP response
    HTTP-->>Provider: Raw response
    Provider->>Provider: Parse and normalize (OpenAIResponse)
    Provider-->>Gateway: ProviderInferenceResponse
```

### Request Translation Components

Each provider implements its own request translation logic. Key components include:

**Message Translation:**
- Converts `RequestMessage` (TensorZero format) to provider-specific message formats.
- Many providers (Mistral, Together, Fireworks, vLLM, TGI) use the `tensorzero_to_openai_messages` helper to map roles and content blocks to the OpenAI-compatible format [crates/tensorzero-types-providers/src/conversions.rs:100-100]().

**Tool Translation:**
- Converts `ProviderToolCallConfig` to provider-specific tool formats using `prepare_chat_completion_tools` [crates/tensorzero-core/src/providers/chat_completions.rs:46-46]().
- Maps `ToolChoice` enum to provider-specific tool choice representations.

**Inference Parameters:**
- Maps `ChatCompletionInferenceParamsV2` to provider-specific fields.
- Handles provider-specific parameters and issues warnings when parameters are not supported (e.g., `warn_inference_parameter_not_supported`) [crates/tensorzero-core/src/providers/openai/mod.rs:41-42]().

**Sources:** [crates/tensorzero-core/src/providers/openai/mod.rs:403-556](), [crates/tensorzero-core/src/providers/mistral.rs:183-193](), [crates/tensorzero-core/src/providers/together.rs:173-183]()

## Response Normalization

All provider-specific responses are normalized into the unified `ProviderInferenceResponse` structure:

### Content Block Types

The normalized response supports several content block types defined in `tensorzero-core/src/inference/types/mod.rs`:

| Type | Description |
|------|-------------|
| `Text` | Plain text output [crates/tensorzero-core/src/inference/types/mod.rs:41-41]() |
| `ToolCall` | Function/tool invocation [crates/tensorzero-core/src/inference/types/mod.rs:41-41]() |
| `Thought` | Reasoning/thinking content (e.g., for DeepSeek, OpenAI o1) [crates/tensorzero-core/src/inference/types/mod.rs:41-41]() |
| `Unknown` | Provider-specific unknown blocks preserved for debugging [crates/tensorzero-core/src/inference/types/mod.rs:41-41]() |

### Usage Normalization

Token usage is normalized across providers with varying reporting formats. The `Usage` struct tracks input, output, and cache tokens [crates/tensorzero-types/src/usage.rs:26-39]().

- **DeepSeek:** Normalizes `prompt_cache_hit_tokens` and `prompt_cache_miss_tokens` [crates/tensorzero-types-providers/src/conversions.rs:71-80]().
- **xAI:** Combines reasoning tokens into output tokens and maps `cached_tokens` to `provider_cache_read_input_tokens` [crates/tensorzero-types-providers/src/conversions.rs:49-69]().
- **Mistral:** Maps `MistralUsage` to the unified `Usage` struct [crates/tensorzero-core/src/providers/mistral.rs:14-18]().

**Sources:** [crates/tensorzero-types-providers/src/conversions.rs:1-80](), [crates/tensorzero-core/src/inference/types/mod.rs:44-44]()

## Credential Management

TensorZero supports flexible credential management with four patterns, implemented consistently across all providers via a provider-specific credentials enum.

```mermaid
graph TD
    subgraph "Credential Types"
        Static["Static<br/>SecretString from env/config"]
        Dynamic["Dynamic<br/>String key name"]
        None["None<br/>No auth required"]
        WithFallback["WithFallback<br/>default + fallback"]
    end
    
    subgraph "Resolution"
        DynamicMap["InferenceCredentials<br/>HashMap~String, SecretString~"]
        GetKey["get_api_key()<br/>Returns &SecretString"]
    end
    
    Static --> GetKey
    Dynamic --> DynamicMap
    DynamicMap --> GetKey
    None --> GetKey
    WithFallback --> GetKey
```

### Credential Resolution Logic

Each provider (e.g., `OpenAIProvider`, `MistralProvider`, `XAIProvider`) defines a `get_api_key` method that resolves credentials at request time:

1. **Static:** Uses the secret string provided in the configuration.
2. **Dynamic:** Looks up a key name in the `InferenceCredentials` map provided in the HTTP request [crates/tensorzero-core/src/providers/xai.rs:113-145]().
3. **WithFallback:** Attempts to resolve the `default` credential; if it fails (e.g., missing dynamic key), it logs a warning and attempts the `fallback` [crates/tensorzero-core/src/providers/mistral.rs:149-161]().

**Sources:** [crates/tensorzero-core/src/providers/xai.rs:82-145](), [crates/tensorzero-core/src/providers/mistral.rs:102-168](), [crates/tensorzero-core/src/providers/openai/mod.rs:204-267]()

## Streaming Support

Streaming inference uses Server-Sent Events (SSE) to return incremental responses. The `infer_stream` method returns a `PeekableProviderInferenceResponseStream` [crates/tensorzero-core/src/inference/types/mod.rs:50-50]().

### Chunk Processing

Providers use specialized logic to parse stream events:
- **OpenAI:** Uses `stream_openai_responses` to handle chat completion chunks [crates/tensorzero-core/src/providers/openai/mod.rs:8-8]().
- **Mistral:** Processes `MistralChatChunk` events including `MistralThinkingSubChunk` for reasoning [crates/tensorzero-core/src/providers/mistral.rs:14-18]().
- **Fireworks/Together:** Use `process_think_blocks` and `ThinkingState` to extract reasoning content from standard text streams [crates/tensorzero-core/src/providers/fireworks/mod.rs:53-53](), [crates/tensorzero-core/src/providers/together.rs:44-46]().

**Sources:** [crates/tensorzero-core/src/providers/openai/mod.rs:558-696](), [crates/tensorzero-core/src/providers/mistral.rs:31-42](), [crates/tensorzero-core/src/providers/fireworks/mod.rs:11-12]()

## Batch Inference Support

TensorZero provides a unified interface for asynchronous batch processing for providers that support it (OpenAI, GCP Vertex).

### Batch Lifecycle Methods

| Trait Method | Implementation Example |
|--------------|------------------------|
| `start_batch_inference` | `OpenAIProvider` uploads JSONL files and initiates the job [crates/tensorzero-core/src/providers/openai/mod.rs:698-800](). |
| `poll_batch_inference` | Checks `BatchStatus` (Validating, InProgress, Completed, etc.) [crates/tensorzero-core/src/providers/openai/mod.rs:802-860](). |

### Batch Data Flow

Batch requests are stored in Postgres via `BatchInferenceQueries` before being sent to the provider [crates/tensorzero-core/src/endpoints/datasets/v1/conversion_utils.rs:10-10]() (indirectly, via `BatchInferenceQueries` trait). Results are later retrieved and mapped back to the original inference IDs [crates/tensorzero-core/src/endpoints/datasets/v1/conversion_utils.rs:10-10]() (indirectly, via `BatchInferenceQueries` trait).

**Sources:** [crates/tensorzero-core/src/endpoints/datasets/v1/conversion_utils.rs:10-10](), [crates/tensorzero-core/src/providers/openai/mod.rs:698-860](), [crates/tensorzero-core/src/inference/types/batch.rs]()

## MIME Type and File Handling

The abstraction layer includes utilities for handling multimodal inputs (images, audio, PDFs) across different provider requirements.

- **Extension Resolution:** `mime_type_to_ext` maps MIME types to file extensions for object storage and provider APIs [crates/tensorzero-core/src/inference/types/file.rs:100-136]().
- **Audio Formats:** `mime_type_to_audio_format` ensures audio files match OpenAI-compatible strings [crates/tensorzero-core/src/inference/types/file.rs:139-153]().
- **Lazy Resolution:** The `LazyFileExt` trait allows for asynchronous resolution of file content from URLs or object storage pointers before sending to a provider [crates/tensorzero-core/src/inference/types/resolved_input.rs:157-175]().

**Sources:** [crates/tensorzero-core/src/inference/types/file.rs:94-175](), [crates/tensorzero-core/src/providers/openai/mod.rs:44-45]()

---

# Page: Supported Providers

# Supported Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/autopilot-tools/tests/common/mod.rs](crates/autopilot-tools/tests/common/mod.rs)
- [crates/tensorzero-core/src/endpoints/openai_compatible/types/streaming.rs](crates/tensorzero-core/src/endpoints/openai_compatible/types/streaming.rs)
- [crates/tensorzero-core/src/endpoints/openai_compatible/types/usage.rs](crates/tensorzero-core/src/endpoints/openai_compatible/types/usage.rs)
- [crates/tensorzero-core/src/function/function_config.rs](crates/tensorzero-core/src/function/function_config.rs)
- [crates/tensorzero-core/src/providers/anthropic.rs](crates/tensorzero-core/src/providers/anthropic.rs)
- [crates/tensorzero-core/src/providers/aws_bedrock.rs](crates/tensorzero-core/src/providers/aws_bedrock.rs)
- [crates/tensorzero-core/src/providers/gcp_vertex_anthropic.rs](crates/tensorzero-core/src/providers/gcp_vertex_anthropic.rs)
- [crates/tensorzero-core/src/providers/gcp_vertex_gemini/mod.rs](crates/tensorzero-core/src/providers/gcp_vertex_gemini/mod.rs)
- [crates/tensorzero-core/src/providers/google_ai_studio_gemini.rs](crates/tensorzero-core/src/providers/google_ai_studio_gemini.rs)
- [crates/tensorzero-core/src/providers/groq.rs](crates/tensorzero-core/src/providers/groq.rs)
- [crates/tensorzero-core/src/providers/openrouter.rs](crates/tensorzero-core/src/providers/openrouter.rs)
- [docs/gateway/call-the-openai-responses-api.mdx](docs/gateway/call-the-openai-responses-api.mdx)
- [docs/gateway/generate-embeddings.mdx](docs/gateway/generate-embeddings.mdx)
- [docs/integrations/model-providers/anthropic.mdx](docs/integrations/model-providers/anthropic.mdx)
- [docs/integrations/model-providers/aws-bedrock.mdx](docs/integrations/model-providers/aws-bedrock.mdx)
- [docs/integrations/model-providers/aws-sagemaker.mdx](docs/integrations/model-providers/aws-sagemaker.mdx)
- [docs/integrations/model-providers/azure.mdx](docs/integrations/model-providers/azure.mdx)
- [docs/integrations/model-providers/deepseek.mdx](docs/integrations/model-providers/deepseek.mdx)
- [docs/integrations/model-providers/fireworks.mdx](docs/integrations/model-providers/fireworks.mdx)
- [docs/integrations/model-providers/gcp-vertex-ai-anthropic.mdx](docs/integrations/model-providers/gcp-vertex-ai-anthropic.mdx)
- [docs/integrations/model-providers/gcp-vertex-ai-gemini.mdx](docs/integrations/model-providers/gcp-vertex-ai-gemini.mdx)
- [docs/integrations/model-providers/google-ai-studio-gemini.mdx](docs/integrations/model-providers/google-ai-studio-gemini.mdx)
- [docs/integrations/model-providers/index.mdx](docs/integrations/model-providers/index.mdx)
- [docs/integrations/model-providers/openai-compatible.mdx](docs/integrations/model-providers/openai-compatible.mdx)
- [docs/integrations/model-providers/openai.mdx](docs/integrations/model-providers/openai.mdx)
- [docs/integrations/model-providers/vllm.mdx](docs/integrations/model-providers/vllm.mdx)
- [docs/operations/manage-credentials.mdx](docs/operations/manage-credentials.mdx)
- [examples/docs/guides/gateway/call-the-openai-responses-api/config/tensorzero.toml](examples/docs/guides/gateway/call-the-openai-responses-api/config/tensorzero.toml)
- [examples/docs/guides/gateway/call-the-openai-responses-api/docker-compose.yml](examples/docs/guides/gateway/call-the-openai-responses-api/docker-compose.yml)

</details>



This page documents all LLM providers supported by TensorZero, their configuration options, and feature support matrices. For information about the provider abstraction layer and how requests are normalized, see [Provider Abstraction Layer](#5.1). For details on streaming and batch inference capabilities, see [Streaming and Batch Inference](#5.3).

## Overview

TensorZero supports 15+ LLM providers through a unified `InferenceProvider` trait. Each provider implementation translates between TensorZero's normalized request format and provider-specific APIs, handles credential management, and maps responses back to a common format.

## Provider Categories

```mermaid
graph TB
    subgraph "First-Party Cloud Providers"
        OpenAI["OpenAI<br/>type: openai"]
        Anthropic["Anthropic<br/>type: anthropic"]
        GoogleAI["Google AI Studio<br/>type: google_ai_studio_gemini"]
        DeepSeek["DeepSeek<br/>type: deepseek"]
        XAI["xAI<br/>type: xai"]
    end
    
    subgraph "Cloud Platform Providers"
        GCPVertex["GCP Vertex Gemini<br/>type: gcp_vertex_gemini"]
        GCPAnthropic["GCP Vertex Anthropic<br/>type: gcp_vertex_anthropic"]
        AWSBedrock["AWS Bedrock<br/>type: aws_bedrock"]
        AWSSagemaker["AWS Sagemaker<br/>type: aws_sagemaker"]
        Azure["Azure OpenAI<br/>type: azure"]
    end
    
    subgraph "Model Aggregators"
        Fireworks["Fireworks<br/>type: fireworks"]
        Together["Together AI<br/>type: together"]
        Groq["Groq<br/>type: groq"]
        OpenRouter["OpenRouter<br/>type: openrouter"]
        Mistral["Mistral<br/>type: mistral"]
        Hyperbolic["Hyperbolic<br/>type: hyperbolic"]
    end
    
    subgraph "Self-Hosted Inference"
        vLLM["vLLM<br/>type: vllm"]
        TGI["Text Generation Inference<br/>type: tgi"]
        SGLang["SGLang<br/>type: sglang"]
    end
```

**Sources:** [docs/integrations/model-providers/index.mdx:8-31](), [docs/operations/manage-credentials.mdx:18-40]()

## Feature Support Matrix

| Provider | Chat Functions | JSON Functions | Streaming | Tool Use | Multimodal | Embeddings | Batch |
|----------|:--------------:|:--------------:|:---------:|:--------:|:----------:|:----------:|:-----:|
| Anthropic | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ | ❌ |
| AWS Bedrock | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ | ❌ |
| AWS SageMaker | ✅ | ✅ | ✅ | ✅ | ❌ | ❌ | ❌ |
| Azure | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ | ❌ |
| DeepSeek | ✅ | ✅ | ⚠️ | ✅ | ❌ | ❌ | ❌ |
| Fireworks AI | ✅ | ✅ | ✅ | ✅ | ❌ | ❌ | ❌ |
| GCP Vertex Anthropic | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ | ❌ |
| GCP Vertex Gemini | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ |
| Google AI Studio Gemini | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ | ❌ |
| Groq | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ | ❌ |
| Hyperbolic | ✅ | ⚠️ | ✅ | ❌ | ❌ | ❌ | ❌ |
| Mistral | ✅ | ✅ | ✅ | ✅ | ❌ | ❌ | ❌ |
| OpenAI | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| OpenRouter | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ |
| SGLang | ✅ | ✅ | ✅ | ✅ | ❌ | ❌ | ❌ |
| TGI | ✅ | ✅ | ⚠️ | ❌ | ❌ | ❌ | ❌ |
| Together AI | ✅ | ✅ | ✅ | ✅ | ❌ | ❌ | ❌ |
| vLLM | ✅ | ✅ | ✅ | ✅ | ❌ | ❌ | ❌ |
| xAI | ✅ | ✅ | ✅ | ✅ | ❌ | ❌ | ❌ |

**Sources:** [docs/integrations/model-providers/index.mdx:10-31]()

## Credential Management

TensorZero provides a flexible system for managing API keys, ranging from static environment variables to dynamic per-request credentials.

```mermaid
graph TB
    subgraph "Credential Resolution Logic"
        C["CredentialLocation Enum"] --> S["Static: env::VAR_NAME"]
        C --> D["Dynamic: dynamic::KEY_NAME"]
        C --> P["Path: path::/file/path"]
        C --> F["Fallback: {default, fallback}"]
    end

    subgraph "Code Entity Mapping"
        S --> E["env_var() call"]
        D --> R["InferenceRequest::credentials map"]
        F --> L["Credential::resolve()"]
    end
```

**Default Environment Variables:**
- Anthropic: `ANTHROPIC_API_KEY` [docs/operations/manage-credentials.mdx:20]()
- Azure: `AZURE_API_KEY` [docs/operations/manage-credentials.mdx:23]()
- OpenAI: `OPENAI_API_KEY` [docs/operations/manage-credentials.mdx:32]()
- GCP Vertex: `GCP_VERTEX_CREDENTIALS_PATH` [docs/operations/manage-credentials.mdx:26]()
- Google AI Studio: `GOOGLE_API_KEY` [docs/operations/manage-credentials.mdx:28]()

**Sources:** [docs/operations/manage-credentials.mdx:18-40](), [docs/integrations/model-providers/gcp-vertex-ai-gemini.mdx:57-70]()

## Provider-Specific Documentation

### OpenAI

**Provider Type:** `openai`

**Configuration Options:**
```toml
[models.gpt-5-mini-responses-web-search]
routing = ["openai"]

[models.gpt-5-mini-responses-web-search.providers.openai]
type = "openai"
model_name = "gpt-5-mini"
api_type = "responses" # or "chat_completions"
include_encrypted_reasoning = true # for "responses"
provider_tools = [{type = "web_search"}] # for "responses"
extra_body = [
    { pointer = "/reasoning", value = { effort = "low", summary = "auto" } }
]
```

**Key Features:**
- Supports the new **Responses API** via `api_type = "responses"`, enabling built-in tools like `web_search` and encrypted reasoning summaries [docs/gateway/call-the-openai-responses-api.mdx:53-67]().
- Unified embedding generation [docs/gateway/generate-embeddings.mdx:99-104]().

**Sources:** [docs/gateway/call-the-openai-responses-api.mdx:53-67](), [examples/docs/guides/gateway/call-the-openai-responses-api/config/tensorzero.toml:1-13]()

### Anthropic

**Provider Type:** `anthropic`

**Key Features:**
- **Prompt Caching:** Enable via `extra_body` with JSON Pointers like `/system/0/cache_control` [docs/integrations/model-providers/anthropic.mdx:140-156]().
- **Extended Thinking:** Supports `reasoning_effort` (adaptive) and `thinking_budget_tokens` (manual) [docs/integrations/model-providers/anthropic.mdx:201-233]().

**Sources:** [docs/integrations/model-providers/anthropic.mdx:129-233]()

### GCP Vertex AI (Gemini & Anthropic)

**Provider Types:** `gcp_vertex_gemini`, `gcp_vertex_anthropic`

**Key Features:**
- **Batch Inference:** Supported by Gemini using Google Cloud Storage buckets for input/output [docs/integrations/model-providers/gcp-vertex-ai-gemini.mdx:115-130]().
- **Credentials:** Supports `sdk` auto-discovery, file paths, or dynamic credentials [docs/integrations/model-providers/gcp-vertex-ai-gemini.mdx:62-68]().

**Sources:** [docs/integrations/model-providers/gcp-vertex-ai-gemini.mdx:31-70](), [docs/integrations/model-providers/gcp-vertex-ai-anthropic.mdx]()

### AWS Bedrock & SageMaker

**Provider Types:** `aws_bedrock`, `aws_sagemaker`

**Key Features:**
- **Bedrock Prompt Caching:** Enabled via `extra_body` using the Bedrock Converse API specification (e.g., `/system/-/cachePoint`) [docs/integrations/model-providers/aws-bedrock.mdx:128-158]().
- **SageMaker Wrapper:** Allows wrapping other providers (like `openai` or `tgi`) deployed on SageMaker endpoints [docs/integrations/model-providers/aws-sagemaker.mdx:37-60]().

**Sources:** [docs/integrations/model-providers/aws-bedrock.mdx:128-217](), [docs/integrations/model-providers/aws-sagemaker.mdx:37-60]()

### Azure

**Provider Type:** `azure`

**Key Features:**
- Supports both **Azure OpenAI Service** and **Azure AI Foundry** [docs/integrations/model-providers/azure.mdx:7-9]().
- **Responses API Workaround:** The `azure` provider type does not support the Responses API directly; users must use the `openai` provider type with a custom `api_base` pointing to the Azure deployment [docs/integrations/model-providers/azure.mdx:120-142]().

**Sources:** [docs/integrations/model-providers/azure.mdx:35-50](), [docs/integrations/model-providers/azure.mdx:120-142]()

## Shorthand Model Specification

TensorZero supports shorthand model specifications that automatically configure the provider with default settings:

```toml
# Shorthand format: PROVIDER::MODEL_NAME
[functions.my_function.variants.haiku]
type = "chat_completion"
model = "anthropic::claude-3-5-haiku-latest"
```

**Supported Shorthands:**
- `anthropic::` [docs/integrations/model-providers/anthropic.mdx:11-13]()
- `google_ai_studio_gemini::` [docs/integrations/model-providers/google-ai-studio-gemini.mdx:9-11]()
- `gcp_vertex_gemini::` [docs/integrations/model-providers/gcp-vertex-ai-gemini.mdx:51-55]()

## Thinking Parameters Mapping

Providers with reasoning/thinking capabilities map TensorZero parameters to their internal APIs:

| TensorZero Parameter | Gemini (Vertex/AI Studio) | Anthropic |
|----------------------|---------------------------|-----------|
| `reasoning_effort` | `thinkingConfig.thinkingLevel` | `reasoning_effort` |
| `thinking_budget_tokens` | `thinkingConfig.thinkingBudget` | `thinking.budget_tokens` |

**Sources:** [docs/integrations/model-providers/gcp-vertex-ai-gemini.mdx:132-138](), [docs/integrations/model-providers/google-ai-studio-gemini.mdx:146-152](), [docs/integrations/model-providers/anthropic.mdx:201-233]()

---

# Page: Streaming and Batch Inference

# Streaming and Batch Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tensorzero-core/src/db/postgres/batch_inference.rs](crates/tensorzero-core/src/db/postgres/batch_inference.rs)
- [crates/tensorzero-core/src/endpoints/batch_inference.rs](crates/tensorzero-core/src/endpoints/batch_inference.rs)
- [crates/tensorzero-core/src/endpoints/feedback/mod.rs](crates/tensorzero-core/src/endpoints/feedback/mod.rs)
- [crates/tensorzero-core/src/endpoints/inference.rs](crates/tensorzero-core/src/endpoints/inference.rs)
- [crates/tensorzero-core/src/error/mod.rs](crates/tensorzero-core/src/error/mod.rs)
- [crates/tensorzero-core/src/inference/mod.rs](crates/tensorzero-core/src/inference/mod.rs)
- [crates/tensorzero-core/src/inference/types/batch.rs](crates/tensorzero-core/src/inference/types/batch.rs)
- [crates/tensorzero-core/src/inference/types/mod.rs](crates/tensorzero-core/src/inference/types/mod.rs)
- [crates/tensorzero-core/src/observability/internal_metrics.rs](crates/tensorzero-core/src/observability/internal_metrics.rs)
- [crates/tensorzero-core/src/utils/mock.rs](crates/tensorzero-core/src/utils/mock.rs)
- [crates/tensorzero-core/src/utils/mod.rs](crates/tensorzero-core/src/utils/mod.rs)
- [crates/tensorzero-core/tests/e2e/db/batch_inference_endpoint_internals.rs](crates/tensorzero-core/tests/e2e/db/batch_inference_endpoint_internals.rs)
- [crates/tensorzero-core/tests/e2e/db/model_inference_queries.rs](crates/tensorzero-core/tests/e2e/db/model_inference_queries.rs)
- [crates/tensorzero-core/tests/e2e/db/model_provider_statistics_queries.rs](crates/tensorzero-core/tests/e2e/db/model_provider_statistics_queries.rs)
- [crates/tensorzero-core/tests/e2e/db/postgres/pooled_inference_writes.rs](crates/tensorzero-core/tests/e2e/db/postgres/pooled_inference_writes.rs)
- [crates/tensorzero-inference-types/Cargo.toml](crates/tensorzero-inference-types/Cargo.toml)
- [crates/tensorzero-inference-types/src/lib.rs](crates/tensorzero-inference-types/src/lib.rs)
- [crates/tensorzero-inference-types/src/provider_trait.rs](crates/tensorzero-inference-types/src/provider_trait.rs)
- [crates/tensorzero-inference-types/src/serde_helpers.rs](crates/tensorzero-inference-types/src/serde_helpers.rs)
- [crates/tensorzero-inference-types/src/utils.rs](crates/tensorzero-inference-types/src/utils.rs)

</details>



This document explains how TensorZero handles streaming and batch inference requests. Streaming inference allows clients to receive model outputs incrementally as they are generated, while batch inference enables processing large volumes of requests asynchronously through provider-specific batch APIs.

For information about non-streaming (standard) inference, see [Provider Abstraction Layer](#5.1). For details about caching mechanisms, see [Caching and Relay Mode](#5.4).

## Overview

TensorZero supports two special inference modes beyond standard request-response:

**Streaming Inference**: Returns model outputs as a stream of chunks, enabling real-time display of results as they are generated. This is the primary mode for interactive applications.

**Batch Inference**: Submits large volumes of inference requests to provider batch APIs for asynchronous processing. This is cost-effective for non-interactive workloads but not all providers support it.

Both modes are implemented through the `InferenceProvider` trait, with provider-specific implementations handling the underlying API differences.

## Streaming Inference

### Request Flow

The streaming inference flow begins when a client requests `stream: true` and proceeds through model selection, provider routing, and stream initialization before returning chunks to the client.

```mermaid
sequenceDiagram
    participant Client
    participant ModelConfig as "ModelConfig::infer_stream"
    participant Provider as "InferenceProvider::infer_stream"
    participant WrapStream as "wrap_provider_stream"
    participant PeekFirst as "peek_first_chunk"
    participant Cache as "ClickHouse/Valkey Cache"
    participant ProviderAPI as "Provider API"

    Client->>ModelConfig: infer_stream(request)
    
    alt Cache Enabled
        ModelConfig->>Cache: cache_lookup_streaming
        alt Cache Hit
            Cache-->>ModelConfig: StreamResponse::from_cache
            ModelConfig-->>Client: Cached stream
        end
    end
    
    ModelConfig->>Provider: infer_stream(request)
    Provider->>ProviderAPI: HTTP POST (streaming)
    ProviderAPI-->>Provider: EventSource stream
    
    Provider->>WrapStream: wrap_provider_stream
    Note over WrapStream: Add cache writes<br/>Add OTEL attributes<br/>Add rate limiting
    
    WrapStream->>PeekFirst: peek_first_chunk
    Note over PeekFirst: Validate first chunk<br/>Handle errors early
    
    PeekFirst-->>ModelConfig: StreamResponse
    ModelConfig-->>Client: Stream of chunks
    
    loop For each chunk
        Client->>Client: Process chunk
        Note over WrapStream: Write to cache<br/>(if enabled)
    end
```

**Sources**: [crates/tensorzero-core/src/endpoints/inference.rs:85-150](), [crates/tensorzero-core/src/endpoints/inference.rs:52-59]()

### Stream Response Structure

Streaming responses are wrapped in a `StreamResponse` struct that contains the stream itself plus metadata needed for tracking and caching.

```mermaid
classDiagram
    class StreamResponse {
        +Instrumented~PeekableProviderInferenceResponseStream~ stream
        +String raw_request
        +Arc~str~ model_provider_name
        +bool cached
        +Uuid model_inference_id
        +from_cache(cache_lookup, provider_name, id) StreamResponse
    }
    
    class PeekableProviderInferenceResponseStream {
        <<type alias>>
        Peekable~ProviderInferenceResponseStreamInner~
    }
    
    class ProviderInferenceResponseStreamInner {
        <<type alias>>
        Pin~Box~Stream~Result~ProviderInferenceResponseChunk~~~~
    }
    
    class ProviderInferenceResponseChunk {
        +Vec~ContentBlockChunk~ content
        +Option~Usage~ usage
        +Option~Vec~RawUsageEntry~~ raw_usage
        +String raw_response
        +Duration provider_latency
        +Option~FinishReason~ finish_reason
    }
    
    class ContentBlockChunk {
        <<enum>>
        Text(TextChunk)
        ToolCall(ToolCallChunk)
        Thought(ThoughtChunk)
        Unknown(UnknownChunk)
    }
    
    StreamResponse --> PeekableProviderInferenceResponseStream
    PeekableProviderInferenceResponseStream --> ProviderInferenceResponseStreamInner
    ProviderInferenceResponseStreamInner --> ProviderInferenceResponseChunk
    ProviderInferenceResponseChunk --> ContentBlockChunk
```

**Sources**: [crates/tensorzero-core/src/inference/types/mod.rs:52-59](), [crates/tensorzero-inference-types/src/lib.rs:182-186]()

### Chunk Types and Processing

Each chunk in the stream contains one or more content blocks. The system processes different chunk types based on the provider's response format.

| Chunk Type | Description | Key Fields |
|------------|-------------|------------|
| `TextChunk` | Incremental text output | `text: String`, `id: String` |
| `ToolCallChunk` | Incremental tool call data | `name: Option<String>`, `arguments: Option<String>`, `id: String` |
| `ThoughtChunk` | Reasoning/thinking output | `text: Option<String>`, `signature: Option<String>` |
| `UnknownChunk` | Provider-specific data | `model_name: Option<String>`, `data: Value` |

The last chunk in a stream typically contains final `usage` statistics and a `finish_reason`.

**Sources**: [crates/tensorzero-inference-types/src/lib.rs:41-44](), [crates/tensorzero-core/src/inference/types/mod.rs:52-59]()

### Provider Stream Implementation

Providers implement streaming by converting their API's event stream format into TensorZero's unified chunk format through Server-Sent Events (SSE).

#### SSE Event Processing

TensorZero uses an event source wrapper to consume SSE streams from providers. Each provider implements a streaming function that processes these events:

```mermaid
flowchart TB
    subgraph "stream_provider function"
        EventSource["EventSource<br/>while let Some(ev) = event_source.next().await"]
        ToolState["tool_state: HashMap<br/>Tracks tool calls across chunks"]
    end
    
    subgraph "Event Type Handling"
        EventMatch["match ev"]
        ErrorCase["Err(e) → convert_stream_error"]
        OkCase["Ok(event) → match event"]
        EventOpen["Event::Open → continue"]
        EventMessage["Event::Message → process"]
    end
    
    subgraph "Message Processing"
        ParseJSON["serde_json::from_str"]
        CheckStop["StreamMessage::Stop?"]
        ConvertChunk["provider_to_tensorzero_stream_message"]
        YieldChunk["yield Ok(chunk)"]
    end
    
    EventSource --> EventMatch
    EventMatch --> ErrorCase
    EventMatch --> OkCase
    OkCase --> EventOpen
    OkCase --> EventMessage
    EventMessage --> ParseJSON
    ParseJSON --> CheckStop
    CheckStop -->|No| ConvertChunk
    CheckStop -->|Yes| Break["break"]
    ConvertChunk --> ToolState
    ToolState --> YieldChunk
    YieldChunk --> EventSource
```

**Sources**: [crates/tensorzero-core/src/endpoints/inference.rs:1-7](), [crates/tensorzero-inference-types/src/provider_trait.rs]()

## Batch Inference

### Overview and Lifecycle

Batch inference allows submitting multiple requests to a provider's batch API for asynchronous processing. These inferences are often substantially cheaper than synchronous APIs.

The typical workflow involves using the `POST /batch_inference` endpoint to submit a batch, and then polling the `GET /batch_inference/{batch_id}` endpoint to check status.

**Sources**: [crates/tensorzero-core/src/endpoints/batch_inference.rs:114-133]()

### Constraints and Limitations

Batch inference in TensorZero has specific constraints compared to standard inference:
- No fallbacks or retries for batched functions.
- Only variants of type `chat_completion` are supported.
- Caching and `dryrun` are not supported for reads (writes only).
- Streaming is not supported.
- A single variant is sampled for the entire batch.

**Sources**: [crates/tensorzero-core/src/endpoints/batch_inference.rs:151-161]()

### API Implementation

The batch system is handled via the `start_batch_inference_handler` function, which processes `StartBatchInferenceParams` and returns a `PrepareBatchInferenceOutput`. The `PollBatchInferenceResponse` is used for checking the status of an ongoing batch.

```mermaid
classDiagram
    class StartBatchInferenceParams {
        +String function_name
        +Option~BatchEpisodeIdInput~ episode_ids
        +Vec~Input~ inputs
        +BatchInferenceParams params
        +Option~String~ variant_name
        +Option~BatchTags~ tags
        +BatchDynamicToolParams dynamic_tool_params
    }
    
    class BatchStatus {
        <<enum>>
        Pending
        InProgress
        Completed
        Failed
        Cancelled
    }
    
    class PollBatchInferenceResponse {
        +BatchStatus status
        +Option~Vec~ProviderBatchInferenceResponse~~ outputs
    }
    
    StartBatchInferenceParams ..> BatchStatus : starts
    BatchStatus ..> PollBatchInferenceResponse : reported in
```

**Sources**: [crates/tensorzero-core/src/endpoints/batch_inference.rs:71-108](), [crates/tensorzero-core/src/inference/types/batch.rs:40-45]()

### Data Flow for Batch Processing

When a batch is submitted, TensorZero validates all requests, samples a variant, handles templating, and routes to the provider. Results are stored in standard inference tables (`ChatInference`, `JsonInference`, `ModelInference`) upon completion.

```mermaid
sequenceDiagram
    participant Client
    participant Gateway as "Gateway (Axum)"
    participant DB as "Postgres/ClickHouse"
    participant Provider as "Model Provider API"

    Client->>Gateway: POST /batch_inference (start_batch_inference_handler)
    Gateway->>DB: write_batch_request_row
    Gateway->>Provider: Submit Batch Job (e.g., OpenAI batch API)
    Provider-->>Gateway: Provider Batch ID
    Gateway-->>Client: TensorZero Batch ID (PrepareBatchInferenceOutput)
    
    loop Polling
        Client->>Gateway: GET /batch_inference/{id} (poll_batch_inference_handler)
        Gateway->>DB: get_batch_request
        alt Batch Status is PENDING or IN_PROGRESS
            Gateway->>Provider: Poll Status (provider_batch_inference_status)
            Provider-->>Gateway: Status (Pending/Completed)
            alt Completed
                Gateway->>DB: write_completed_batch_inference
                Gateway-->>Client: PollBatchInferenceResponse with results
            else Pending
                Gateway-->>Client: PollBatchInferenceResponse (Status: Pending)
            end
        else Batch Status is COMPLETED or FAILED
            Gateway->>DB: get_completed_batch_inference_response
            Gateway-->>Client: PollBatchInferenceResponse with results/errors
        end
    end
```

**Sources**: [crates/tensorzero-core/src/endpoints/batch_inference.rs:114-133](), [crates/tensorzero-core/tests/e2e/db/batch_inference_endpoint_internals.rs:101-128]()

### Database Integration

Batch requests and their statuses are tracked using specialized queries. The `BatchInferenceQueries` trait defines the interface for interacting with batch data in the database. Implementations for Postgres are found in `crates/tensorzero-core/src/db/postgres/batch_inference.rs`.

| Function | Purpose |
|----------|---------|
| `write_batch_request` | Records the initial batch request metadata and data. |
| `get_batch_request` | Retrieves the status and metadata of a batch request. |
| `write_batch_model_inferences` | Stores individual model inference details within a batch. |
| `get_batch_model_inferences` | Retrieves model inferences associated with a batch. |
| `get_completed_chat_batch_inferences` | Fetches completed chat inference results for a batch. |
| `get_completed_json_batch_inferences` | Fetches completed JSON inference results for a batch. |

**Sources**: [crates/tensorzero-core/src/db/postgres/batch_inference.rs:30-206](), [crates/tensorzero-core/src/db/batch_inference.rs]()

## Caching in Streaming and Batch

### Streaming Caching
If caching is enabled (`on` or `write_only`), TensorZero accumulates chunks as they arrive and writes the complete response to the cache (Valkey or ClickHouse) once the stream finishes.

**Sources**: [crates/tensorzero-core/src/cache.rs]()

### Batch Caching
For batch inference, the gateway only **writes** to the cache but does not **serve** cached responses. This ensures that future synchronous requests can benefit from batch-processed results without introducing the complexity of cache lookups during asynchronous batch submission.

**Sources**: [crates/tensorzero-core/src/cache.rs](), [crates/tensorzero-core/src/endpoints/batch_inference.rs:141-142]()

## Observability and Metrics

TensorZero tracks performance for both modes:
- **TTFT (Time to First Token)**: Measured for streaming requests to track responsiveness. This is captured in the `Latency::Streaming` enum variant [crates/tensorzero-inference-types/src/lib.rs:55-58]().
- **Usage Metrics**: Token counts are aggregated across streaming chunks or batch results. The `Usage` struct [crates/tensorzero-inference-types/src/lib.rs:44]() and `RawUsageEntry` [crates/tensorzero-inference-types/src/lib.rs:44]() are used for this.
- **Latency Quantiles**: Tracked in `ModelInferenceQueries` for both streaming and non-streaming modes, as seen in `test_model_latency_quantiles_cumulative_basic` [crates/tensorzero-core/tests/e2e/db/model_provider_statistics_queries.rs:171-214]().

**Sources**: [crates/tensorzero-inference-types/src/lib.rs:52-63](), [crates/tensorzero-core/tests/e2e/db/model_provider_statistics_queries.rs:171-214]()

---

# Page: Caching and Relay Mode

# Caching and Relay Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tensorzero-core/src/cache.rs](crates/tensorzero-core/src/cache.rs)
- [crates/tensorzero-core/src/embeddings.rs](crates/tensorzero-core/src/embeddings.rs)
- [crates/tensorzero-core/src/model.rs](crates/tensorzero-core/src/model.rs)
- [crates/tensorzero-core/src/observability/genai_conventions.rs](crates/tensorzero-core/src/observability/genai_conventions.rs)
- [crates/tensorzero-core/src/observability/mod.rs](crates/tensorzero-core/src/observability/mod.rs)
- [crates/tensorzero-core/src/observability/openinference_conventions.rs](crates/tensorzero-core/src/observability/openinference_conventions.rs)
- [crates/tensorzero-core/src/providers/dummy.rs](crates/tensorzero-core/src/providers/dummy.rs)
- [crates/tensorzero-core/src/variant/best_of_n_sampling.rs](crates/tensorzero-core/src/variant/best_of_n_sampling.rs)
- [crates/tensorzero-core/src/variant/chat_completion/mod.rs](crates/tensorzero-core/src/variant/chat_completion/mod.rs)
- [crates/tensorzero-core/src/variant/dicl.rs](crates/tensorzero-core/src/variant/dicl.rs)
- [crates/tensorzero-core/src/variant/mixture_of_n.rs](crates/tensorzero-core/src/variant/mixture_of_n.rs)
- [crates/tensorzero-core/src/variant/mod.rs](crates/tensorzero-core/src/variant/mod.rs)
- [crates/tensorzero-core/tests/e2e/db/cache_queries.rs](crates/tensorzero-core/tests/e2e/db/cache_queries.rs)
- [crates/tensorzero-core/tests/e2e/otel.rs](crates/tensorzero-core/tests/e2e/otel.rs)
- [docs/deployment/clickhouse.mdx](docs/deployment/clickhouse.mdx)
- [docs/deployment/postgres.mdx](docs/deployment/postgres.mdx)
- [docs/gateway/create-a-prompt-template.mdx](docs/gateway/create-a-prompt-template.mdx)
- [docs/observability/query-historical-inferences.mdx](docs/observability/query-historical-inferences.mdx)
- [docs/operations/organize-your-configuration.mdx](docs/operations/organize-your-configuration.mdx)
- [examples/docs/guides/gateway/create-a-prompt-template/README.md](examples/docs/guides/gateway/create-a-prompt-template/README.md)
- [examples/docs/guides/gateway/create-a-prompt-template/pyproject.toml](examples/docs/guides/gateway/create-a-prompt-template/pyproject.toml)
- [examples/docs/guides/gateway/create-a-prompt-template/uv.lock](examples/docs/guides/gateway/create-a-prompt-template/uv.lock)
- [examples/docs/guides/observability/query-historical-inferences/docker-compose.yml](examples/docs/guides/observability/query-historical-inferences/docker-compose.yml)
- [examples/docs/guides/operations/centralize-auth-rate-limits-and-more/auth/README.md](examples/docs/guides/operations/centralize-auth-rate-limits-and-more/auth/README.md)
- [examples/docs/guides/operations/enforce-custom-rate-limits/postgres/docker-compose.yml](examples/docs/guides/operations/enforce-custom-rate-limits/postgres/docker-compose.yml)
- [examples/docs/guides/operations/enforce-custom-rate-limits/postgres/uv.lock](examples/docs/guides/operations/enforce-custom-rate-limits/postgres/uv.lock)
- [examples/docs/guides/operations/enforce-custom-rate-limits/valkey-redis/docker-compose.yml](examples/docs/guides/operations/enforce-custom-rate-limits/valkey-redis/docker-compose.yml)
- [examples/docs/guides/operations/enforce-custom-rate-limits/valkey-redis/uv.lock](examples/docs/guides/operations/enforce-custom-rate-limits/valkey-redis/uv.lock)

</details>



## Purpose and Scope

This document describes two key TensorZero features that optimize performance and enable hierarchical deployments:

1.  **Inference Caching**: A multi-tier caching system that stores and retrieves model inference results using Valkey and ClickHouse to reduce latency and costs.
2.  **Relay Mode**: A configuration that forwards inference requests to downstream TensorZero gateways, enabling edge deployments and distributed architectures.

---

## Inference Caching Architecture

TensorZero implements a two-tier caching system for model inference responses. It uses Valkey (or Redis) for low-latency lookups and ClickHouse for durable storage.

### Cache System Overview

The following diagram illustrates the data flow when an inference request interacts with the caching system.

**Inference Cache Flow**
```mermaid
graph TB
    InferenceRequest["Inference Request"]
    CacheManager["cache::CacheManager"]
    ValkeyCache["Valkey/Redis Cache<br/>(Fast, TTL-based)"]
    ClickHouseCache["ClickHouse Cache<br/>(Durable)"]
    ProviderCall["InferenceProvider::inference"]
    
    InferenceRequest --> CacheManager
    CacheManager -->|"1. cache_lookup [crates/tensorzero-core/src/cache.rs:27-28]()"| ValkeyCache
    ValkeyCache -->|"Cache Hit"| CacheResponse["Return Cached Response"]
    ValkeyCache -->|"Cache Miss"| ClickHouseCache
    ClickHouseCache -->|"2. cache_lookup_streaming [crates/tensorzero-core/src/cache.rs:29-30]()"| ClickHouseCache
    ClickHouseCache -->|"Cache Hit"| CacheResponse
    ClickHouseCache -->|"Cache Miss"| ProviderCall
    ProviderCall -->|"New Response"| WriteCache["start_cache_write [crates/tensorzero-core/src/cache.rs:28-29]()"]
    WriteCache --> ValkeyCache
    WriteCache --> ClickHouseCache
```
Sources: [crates/tensorzero-core/src/cache.rs:1-100](), [crates/tensorzero-core/src/model.rs:26-30]()

### Cache Components and Initialization

The cache system is managed by the `CacheManager` (defined in `crates/tensorzero-core/src/cache.rs` [crates/tensorzero-core/src/cache.rs:1-100]()), which coordinates between backends:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `Valkey` | High-performance, in-memory cache for recent inferences. | `TENSORZERO_VALKEY_URL` env var. [examples/docs/guides/operations/enforce-custom-rate-limits/valkey-redis/docker-compose.yml:1-100]() |
| `ClickHouse` | Durable storage for long-term caching and observability. | Enabled if ClickHouse is the primary data store. [docs/deployment/clickhouse.mdx:1-17]() |
| `ttl_s` | Time-to-live for Valkey entries (default 24h). | `gateway.cache.valkey.ttl_s` in `tensorzero.toml`. [examples/docs/guides/operations/enforce-custom-rate-limits/valkey-redis/docker-compose.yml:1-100]() |

If `TENSORZERO_VALKEY_URL` is set, the gateway defaults to using Valkey for caching. Otherwise, it uses ClickHouse [examples/docs/guides/operations/enforce-custom-rate-limits/valkey-redis/docker-compose.yml:1-100]().

### Cache Key Generation

Cache keys uniquely identify inference requests. The `CacheKey` (defined in `crates/tensorzero-core/src/cache.rs` [crates/tensorzero-core/src/cache.rs:1-100]()) is generated based on the `ModelInferenceRequest` [crates/tensorzero-core/src/model.rs:26-30]().

**Cache Key Logic**
```mermaid
graph LR
    ModelRequest["ModelInferenceRequest"]
    CacheKeyGen["Cache Key Generation"]
    ShortKey["Short Cache Key<br/>(Hash for indexing)"]
    LongKey["Full Cache Key<br/>(Complete validation)"]
    
    ModelRequest --> CacheKeyGen
    CacheKeyGen --> ShortKey
    CacheKeyGen --> LongKey
    
    ShortKey -.->|"Used for"| IndexLookup["ClickHouse Index Lookup"]
    LongKey -.->|"Used for"| Validation["Exact Match Validation"]
```
Sources: [crates/tensorzero-core/src/cache.rs:1-50](), [crates/tensorzero-core/tests/e2e/db/cache_queries.rs:1-100]()

The cache key includes:
*   Model name and provider.
*   Inference parameters (temperature, max\_tokens).
*   Input messages and content blocks.
*   Tool definitions and allowed tools.
*   `extra_cache_key`: An optional field used by strategies like `best_of_n` [crates/tensorzero-core/src/variant/best_of_n_sampling.rs:1-100]() or `mixture_of_n` [crates/tensorzero-core/src/variant/mixture_of_n.rs:1-100]() to force different sub-variants to have distinct keys [crates/tensorzero-core/src/variant/mod.rs:144-149]().

### Streaming vs Non-Streaming Cache

TensorZero supports caching for both response modes:

1.  **Non-Streaming**: Uses `NonStreamingCacheData` [crates/tensorzero-core/src/cache.rs:27-28](). The entire response is cached once received.
2.  **Streaming**: Uses `StreamingCacheData` [crates/tensorzero-core/src/cache.rs:29-30](). TensorZero captures chunks as they flow from the provider to the client using `start_cache_write_streaming` [crates/tensorzero-core/src/model.rs:28-29]().

Sources: [crates/tensorzero-core/src/model.rs:26-30](), [crates/tensorzero-core/src/cache.rs:27-30]()

### Cache Configuration and Modes

Cache behavior is controlled via `cache_options` in the inference request:

*   `on`: Both read from and write to cache.
*   `off`: Disable caching completely.
*   `write_only` (default): Only write to cache but don't serve cached responses.
*   `read_only`: Only read from cache but don't write new entries.

Requests can also specify `max_age_s` to disregard cached entries older than a certain threshold.

Sources: [crates/tensorzero-core/src/cache.rs:1-100]()

---

## Relay Mode Architecture

Relay mode allows a TensorZero Gateway to act as a proxy, forwarding requests to another TensorZero instance (the "downstream" or "parent" gateway).

### Relay System Overview

When `relay_mode` is enabled, the gateway's behavior changes significantly:
*   It skips local credential validation for providers [crates/tensorzero-core/src/model.rs:162-164]().
*   It forwards requests to the `gateway_url` defined in the `[gateway.relay]` section.

**Relay Request Flow**
```mermaid
sequenceDiagram
    participant Client
    participant EdgeGateway as "Edge Gateway (Relay)"
    participant RelayModule as "relay::TensorzeroRelay"
    participant Downstream as "Downstream Gateway"
    
    Client->>EdgeGateway: "POST /inference"
    EdgeGateway->>RelayModule: "Forward Request"
    RelayModule->>Downstream: "HTTP Call (Client SDK)"
    Downstream->>Downstream: "Process Inference"
    Downstream-->>RelayModule: "Response"
    RelayModule-->>EdgeGateway: "Translated Response"
    EdgeGateway-->>Client: "Final Response"
```
Sources: [crates/tensorzero-core/src/variant/mod.rs:47-47](), [crates/tensorzero-core/src/model.rs:114-125]()

### Implementation Details

*   **`TensorzeroRelay`**: The core entity responsible for communication with the downstream gateway [crates/tensorzero-core/src/variant/mod.rs:47-47]().
*   **Credential Handling**: In relay mode, the gateway can skip validating provider credentials locally because the downstream gateway will handle the actual provider authentication [crates/tensorzero-core/src/model.rs:162-165]().
*   **Configuration**: Managed via the `UninitializedModelConfig::load` method, which takes a `relay_mode` boolean to adjust loading logic [crates/tensorzero-core/src/model.rs:141-149]().

### Relay Mode and Caching

Relay mode and caching can be combined. An edge gateway can be configured to cache responses it receives from the downstream gateway, reducing the number of cross-network hops for identical requests.

Sources: [crates/tensorzero-core/src/model.rs:114-125]()

---

# Page: Client Libraries

# Client Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/durable-tools-spawn/src/client.rs](crates/durable-tools-spawn/src/client.rs)
- [crates/durable-tools-spawn/src/error.rs](crates/durable-tools-spawn/src/error.rs)
- [crates/durable-tools-spawn/src/lib.rs](crates/durable-tools-spawn/src/lib.rs)
- [crates/durable-tools-spawn/src/types.rs](crates/durable-tools-spawn/src/types.rs)
- [crates/gateway/src/routes/action.rs](crates/gateway/src/routes/action.rs)
- [crates/gateway/src/routes/external.rs](crates/gateway/src/routes/external.rs)
- [crates/gateway/src/routes/internal.rs](crates/gateway/src/routes/internal.rs)
- [crates/gateway/src/routes/mod.rs](crates/gateway/src/routes/mod.rs)
- [crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/migration_0050.rs](crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/migration_0050.rs)
- [crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/migration_0052.rs](crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/migration_0052.rs)
- [crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/migration_0053.rs](crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/migration_0053.rs)
- [crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/mod.rs](crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/mod.rs)
- [crates/tensorzero-core/src/db/clickhouse/migration_manager/mod.rs](crates/tensorzero-core/src/db/clickhouse/migration_manager/mod.rs)
- [crates/tensorzero-core/src/db/clickhouse/mock_clickhouse_connection_info.rs](crates/tensorzero-core/src/db/clickhouse/mock_clickhouse_connection_info.rs)
- [crates/tensorzero-core/src/db/clickhouse/model_inferences.rs](crates/tensorzero-core/src/db/clickhouse/model_inferences.rs)
- [crates/tensorzero-core/src/db/delegating_connection.rs](crates/tensorzero-core/src/db/delegating_connection.rs)
- [crates/tensorzero-core/src/db/mod.rs](crates/tensorzero-core/src/db/mod.rs)
- [crates/tensorzero-core/src/db/model_inferences.rs](crates/tensorzero-core/src/db/model_inferences.rs)
- [crates/tensorzero-core/src/db/postgres/migrations/20260312120000_model_provider_statistics_count_with_cost.sql](crates/tensorzero-core/src/db/postgres/migrations/20260312120000_model_provider_statistics_count_with_cost.sql)
- [crates/tensorzero-core/src/db/postgres/migrations/20260313000000_cache_token_columns.sql](crates/tensorzero-core/src/db/postgres/migrations/20260313000000_cache_token_columns.sql)
- [crates/tensorzero-core/src/db/postgres/migrations/20260327000000_variant_statistics.sql](crates/tensorzero-core/src/db/postgres/migrations/20260327000000_variant_statistics.sql)
- [crates/tensorzero-core/src/db/postgres/migrations/20260406000000_model_inference_denormalize.sql](crates/tensorzero-core/src/db/postgres/migrations/20260406000000_model_inference_denormalize.sql)
- [crates/tensorzero-core/src/db/postgres/model_inferences.rs](crates/tensorzero-core/src/db/postgres/model_inferences.rs)
- [crates/tensorzero-core/src/db/test_helpers.rs](crates/tensorzero-core/src/db/test_helpers.rs)
- [crates/tensorzero-core/src/db/valkey/tests.rs](crates/tensorzero-core/src/db/valkey/tests.rs)
- [crates/tensorzero-core/src/endpoints/datasets/internal/get_datapoint_count.rs](crates/tensorzero-core/src/endpoints/datasets/internal/get_datapoint_count.rs)
- [crates/tensorzero-core/src/endpoints/internal/models/mod.rs](crates/tensorzero-core/src/endpoints/internal/models/mod.rs)
- [crates/tensorzero-core/src/endpoints/internal/models/types.rs](crates/tensorzero-core/src/endpoints/internal/models/types.rs)
- [crates/tensorzero-core/src/optimization/gepa.rs](crates/tensorzero-core/src/optimization/gepa.rs)
- [crates/tensorzero-core/tests/e2e/clickhouse.rs](crates/tensorzero-core/tests/e2e/clickhouse.rs)
- [crates/tensorzero-node/lib/bindings/GetVariantUsageResponse.ts](crates/tensorzero-node/lib/bindings/GetVariantUsageResponse.ts)
- [crates/tensorzero-node/lib/bindings/VariantUsageTimePoint.ts](crates/tensorzero-node/lib/bindings/VariantUsageTimePoint.ts)
- [crates/tensorzero-node/lib/bindings/index.ts](crates/tensorzero-node/lib/bindings/index.ts)
- [crates/tensorzero-optimizers/src/endpoints.rs](crates/tensorzero-optimizers/src/endpoints.rs)
- [crates/tensorzero-optimizers/src/gepa/durable/types.rs](crates/tensorzero-optimizers/src/gepa/durable/types.rs)
- [crates/tensorzero-python/src/lib.rs](crates/tensorzero-python/src/lib.rs)
- [crates/tensorzero-python/tensorzero/__init__.py](crates/tensorzero-python/tensorzero/__init__.py)
- [crates/tensorzero-python/tensorzero/tensorzero.pyi](crates/tensorzero-python/tensorzero/tensorzero.pyi)
- [crates/tensorzero-python/tests/otlp_traces_extra_headers/test_traceparent_tensorzero_sdk.py](crates/tensorzero-python/tests/otlp_traces_extra_headers/test_traceparent_tensorzero_sdk.py)
- [crates/tensorzero-python/tests/test_evaluation.py](crates/tensorzero-python/tests/test_evaluation.py)

</details>



Client libraries provide ergonomic, type-safe interfaces for interacting with TensorZero from multiple programming languages. The libraries support both remote HTTP gateway connections and embedded in-process execution, enabling flexible deployment patterns from web applications to high-throughput batch processing.

For details on specific language implementations, see [Rust Client](#6.1), [Python Client](#6.2), [Node.js Client](#6.3), or [OpenAI Compatibility Layer](#6.4).

---

## Supported Languages and Capabilities

TensorZero provides native client libraries in multiple languages, all built on a common Rust foundation:

| Language | Package Location | Bindings Technology | HTTP Mode | Embedded Mode | Async Support |
|----------|-----------------|---------------------|-----------|---------------|---------------|
| Rust     | `crates/tensorzero-client/` | Native              | ✓         | ✓             | ✓             |
| Python   | `crates/tensorzero-python/` | PyO3               | ✓         | ✓             | ✓             |
| Node.js  | `crates/tensorzero-node/` | NAPI-RS   | ✓         | ❌            | ✓             |
| TypeScript (UI) | `ui/app/utils/tensorzero/` | HTTP-only | ✓ | ❌            | ✓             |
| OpenAI Compatible | Gateway `/openai/v1/*` | HTTP-only | ✓ | ❌         | N/A           |

**Sources:** [crates/tensorzero-python/src/lib.rs:1-15](), [crates/tensorzero-node/lib/bindings/index.ts:1-100]()

---

## Multi-Language Client Architecture

```mermaid
graph TB
    subgraph "Rust Core (tensorzero-client)"
        Client["Client struct<br/>(crates/tensorzero-rust/src/lib.rs)"]
        ClientBuilder["ClientBuilder"]
        ClientMode["ClientBuilderMode enum"]
        HTTPGateway["HTTPGateway mode"]
        EmbeddedGateway["EmbeddedGateway mode"]
        ClientExt["ClientExt trait"]
    end
    
    subgraph "Python Bindings (PyO3)"
        BaseTensorZeroGateway["BaseTensorZeroGateway<br/>(crates/tensorzero-python/src/lib.rs)"]
        TensorZeroGateway["TensorZeroGateway (sync)"]
        AsyncTensorZeroGateway["AsyncTensorZeroGateway (async)"]
    end
    
    subgraph "Node.js Bindings (NAPI-RS)"
        NativeConfigApplier["ConfigApplier<br/>(crates/tensorzero-node)"]
        NativePostgresClient["PostgresClient"]
        TypeDefinitions["TypeScript Definitions<br/>(crates/tensorzero-node/lib/bindings/index.ts)"]
    end
    
    subgraph "UI Client (TypeScript)"
        UI_Client["TensorZeroClient<br/>(ui/app/utils/tensorzero)"]
    end
    
    Client --> ClientBuilder
    ClientBuilder --> ClientMode
    ClientMode --> HTTPGateway
    ClientMode --> EmbeddedGateway
    Client --> ClientExt
    
    BaseTensorZeroGateway -->|wraps| Client
    TensorZeroGateway --> BaseTensorZeroGateway
    AsyncTensorZeroGateway --> BaseTensorZeroGateway
    
    NativeConfigApplier -->|binds| Client
    NativePostgresClient -->|binds| Client
    TypeDefinitions -->|exports| NativeConfigApplier
    
    style Client fill:#ffffff
    style BaseTensorZeroGateway fill:#ffffff
    style UI_Client fill:#ffffff
```

**Multi-Language Client Stack**

The Rust `Client` struct serves as the foundation for all language bindings. Python uses PyO3 to create native extensions that call Rust code directly, while Node.js uses NAPI-RS for similar native bindings. The UI client is pure TypeScript and communicates via HTTP only.

**Sources:** [crates/tensorzero-python/src/lib.rs:10-30](), [crates/tensorzero-python/src/lib.rs:101-107](), [crates/tensorzero-node/lib/bindings/index.ts:1-150]()

---

## Operational Modes

TensorZero clients support two distinct operational modes, selected at client construction time:

### HTTP Gateway Mode

Connects to a remote TensorZero gateway service via HTTP. All inference and data operations are sent as HTTP requests.

**Use Cases:**
- Web applications and user-facing services.
- Distributed systems with separate gateway deployment.
- Scenarios requiring centralized observability and rate limiting.

**Key Implementation:**
- Uses `reqwest` for HTTP communication in Rust.
- Base URL configuration and optional API key authentication.

### Embedded Gateway Mode

Runs the gateway in-process within the same application. No network calls are made for inference operations.

**Use Cases:**
- High-throughput batch processing jobs.
- Optimizer training workflows (e.g., GEPA, SFT).
- CLI tools and evaluation scripts.

**Key Implementation:**
- Direct function calls to `tensorzero_core` components.
- Requires ClickHouse connection configuration via `TENSORZERO_CLICKHOUSE_URL`.
- Optionally supports Postgres for transactional data.

**Sources:** [crates/tensorzero-python/src/lib.rs:148-154](), [crates/tensorzero-python/tensorzero/tensorzero.pyi:450-491](), [crates/tensorzero-core/src/db/delegating_connection.rs:77-85]()

---

## Client Mode Architecture

```mermaid
graph LR
    subgraph "Initialization"
        BuildHTTP["ClientBuilder::new_http(url)"]
        BuildEmbedded["ClientBuilder::new_embedded(config, clickhouse)"]
    end
    
    subgraph "Client Core"
        Client["Client struct"]
        HTTPMode["HTTPGateway Strategy"]
        EmbeddedMode["EmbeddedGateway Strategy"]
    end
    
    subgraph "Execution"
        HTTPRequest["HTTP POST to Gateway"]
        DirectCall["In-process Core Call"]
    end
    
    subgraph "Backend"
        RemoteGateway["Remote Gateway Process"]
        AppStateData["AppStateData (Core State)"]
    end
    
    BuildHTTP --> HTTPMode
    BuildEmbedded --> EmbeddedMode
    
    HTTPMode --> Client
    EmbeddedMode --> Client
    
    Client -->|Mode=HTTP| HTTPRequest
    Client -->|Mode=Embedded| DirectCall
    
    HTTPRequest --> RemoteGateway
    DirectCall --> AppStateData
    RemoteGateway --> AppStateData
```

**Client Mode Selection and Execution**

The `ClientBuilder` constructs either an `HTTPGateway` or `EmbeddedGateway` based on initialization parameters. HTTP mode makes network requests to a remote gateway, while embedded mode calls gateway functions directly within the same process via `AppStateData`.

**Sources:** [crates/tensorzero-python/src/lib.rs:383-388](), [crates/gateway/src/routes/internal.rs:1-20]()

---

## Core Client Capabilities

All TensorZero clients provide access to the following operations regardless of language or mode:

### Inference Operations

- **`inference()`** - Execute a function/model inference (chat or JSON).
- **`inference()` with `stream=True`** - Stream inference responses chunk-by-chunk.
- **Batch inference** - Process multiple inputs concurrently.

**Key Types:** `InferenceParams`, `InferenceResponse`, `InferenceStream`.

### Feedback Operations  

- **`feedback()`** - Submit metric feedback (boolean, float, comment, demonstration) for an inference or episode.

**Key Types:** `FeedbackParams`, `FeedbackResponse`.

### Dataset Operations

- **`create_datapoints()`** - Create dataset datapoints manually or from inferences.
- **`list_datapoints()`** - Query datapoints with filtering and pagination.
- **`update_datapoints()`** - Update datapoint outputs or metadata.
- **`delete_datapoints()`** - Mark datapoints as stale.

**Key Types:** `CreateDatapointRequest`, `StoredInference` [crates/tensorzero-python/tensorzero/tensorzero.pyi:54]().

### Optimization Operations

- **`experimental_launch_optimization()`** - Start optimization jobs such as SFT, RFT, DICL, or GEPA.
- **`experimental_poll_optimization()`** - Check optimization job status.

**Key Types:** `OptimizationJobHandle` [crates/tensorzero-python/tensorzero/tensorzero.pyi:181](), `GEPAConfig` [crates/tensorzero-core/src/optimization/gepa.rs:41-110](), `DICLOptimizationConfig` [crates/tensorzero-python/tensorzero/tensorzero.pyi:215]().

**Sources:** [crates/tensorzero-python/tensorzero/tensorzero.pyi:449-748](), [crates/tensorzero-node/lib/bindings/index.ts:1-150](), [crates/tensorzero-core/src/optimization/gepa.rs:41-110]()

---

## Building Clients

### Rust Client

```rust
// HTTP Mode
let client = ClientBuilder::new_http("http://localhost:3000")
    .build()?;

// Embedded Mode
let client = ClientBuilder::new_embedded("tensorzero.toml", clickhouse_url)
    .build().await?;
```

### Python Client (Async)

```python
# HTTP Mode
async with await AsyncTensorZeroGateway.build_http(
    gateway_url="http://localhost:3000"
) as client:
    result = await client.inference(function_name="my_func", input={"text": "hello"})

# Embedded Mode  
async with await AsyncTensorZeroGateway.build_embedded(
    config_file="tensorzero.toml",
    clickhouse_url="http://localhost:8123/default"
) as client:
    result = await client.inference(...)
```

**Sources:** [crates/tensorzero-python/src/lib.rs:101-107](), [crates/tensorzero-python/tensorzero/tensorzero.pyi:450-491]()

---

## HTTP vs Embedded Mode Comparison

| Aspect | HTTP Mode | Embedded Mode |
|--------|-----------|---------------|
| Network Overhead | Yes (HTTP + JSON) | No (direct function calls) |
| Gateway Deployment | Separate service (Axum) | In-process (Core library) |
| Use Case | Web apps, distributed systems | Batch jobs, CLI tools, Training |
| Authentication | API keys supported | No auth (trusted environment) |
| Observability | Centralized gateway | Per-process ClickHouse/Postgres |

**Sources:** [crates/tensorzero-core/src/db/delegating_connection.rs:77-110](), [crates/gateway/src/routes/internal.rs:81-91]()

---

## Type System and Bindings

### Rust Foundation
The `tensorzero-client` crate defines the canonical type system, including `InferenceParams` and `FeedbackParams`.

### Python PyO3 Bindings
Python bindings use PyO3 to expose Rust types. It handles GIL management by releasing the GIL during blocking Rust operations to ensure high concurrency in async Python environments.
**Key Files:** [crates/tensorzero-python/src/lib.rs]()

### Node.js NAPI-RS Bindings
Node.js bindings provide TypeScript definitions and native logic for the TensorZero UI and internal tools.
**Key Files:** [crates/tensorzero-node/lib/bindings/index.ts]()

**Sources:** [crates/tensorzero-python/src/lib.rs:19-57](), [crates/tensorzero-node/lib/bindings/index.ts:1-100]()

---

# Page: Rust Client

# Rust Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/durable-tools/src/tensorzero_client/client_ext.rs](crates/durable-tools/src/tensorzero_client/client_ext.rs)
- [crates/evaluations/src/lib.rs](crates/evaluations/src/lib.rs)
- [crates/evaluations/src/types.rs](crates/evaluations/src/types.rs)
- [crates/evaluations/tests/e2e/tests.rs](crates/evaluations/tests/e2e/tests.rs)
- [crates/gateway/src/main.rs](crates/gateway/src/main.rs)
- [crates/tensorzero-client/src/lib.rs](crates/tensorzero-client/src/lib.rs)
- [crates/tensorzero-core/src/client/mod.rs](crates/tensorzero-core/src/client/mod.rs)
- [crates/tensorzero-core/src/db/clickhouse/deployment_queries.rs](crates/tensorzero-core/src/db/clickhouse/deployment_queries.rs)
- [crates/tensorzero-core/src/db/postgres/deployment_queries.rs](crates/tensorzero-core/src/db/postgres/deployment_queries.rs)
- [crates/tensorzero-core/src/howdy.rs](crates/tensorzero-core/src/howdy.rs)
- [crates/tensorzero-core/src/rate_limiting/rate_limiting_manager.rs](crates/tensorzero-core/src/rate_limiting/rate_limiting_manager.rs)
- [crates/tensorzero-core/src/utils/gateway.rs](crates/tensorzero-core/src/utils/gateway.rs)
- [crates/tensorzero-core/tests/e2e/feedback.rs](crates/tensorzero-core/tests/e2e/feedback.rs)
- [crates/tensorzero-core/tests/e2e/howdy.rs](crates/tensorzero-core/tests/e2e/howdy.rs)
- [crates/tensorzero-optimizers/src/gepa/evaluate.rs](crates/tensorzero-optimizers/src/gepa/evaluate.rs)
- [crates/tensorzero-optimizers/tests/common/mod.rs](crates/tensorzero-optimizers/tests/common/mod.rs)

</details>



## Purpose and Scope

The Rust client provides programmatic access to TensorZero functionality through a native Rust API. It supports two operational modes: connecting to a remote HTTP gateway or embedding the gateway logic directly in-process. This page documents the client's architecture, API methods, and type system.

**Sources:** [crates/tensorzero-core/src/client/mod.rs:52-58](), [crates/tensorzero-core/src/client/mod.rs:74-86]()

---

## Client Architecture

The Rust client is organized around a dual-mode architecture that allows applications to either connect to a remote gateway or embed gateway functionality directly:

```mermaid
graph TB
    subgraph "Application Code"
        App["Application"]
    end
    
    subgraph "Rust Client Library"
        Client["Client"]
        ClientBuilder["ClientBuilder"]
        ClientMode["ClientMode Enum"]
    end
    
    subgraph "Client Modes"
        HTTPGateway["HTTPGateway<br/>Remote Connection"]
        EmbeddedGateway["EmbeddedGateway<br/>In-Process Gateway"]
    end
    
    subgraph "Gateway Components"
        CoreLogic["tensorzero-core<br/>Inference & Config"]
        ProviderLayer["Provider Abstraction Layer"]
        DataLayer["ClickHouse & PostgreSQL"]
    end
    
    subgraph "External Services"
        RemoteGateway["HTTP Gateway Server"]
        LLMProviders["LLM Providers<br/>OpenAI, Anthropic, etc."]
    end
    
    App --> Client
    ClientBuilder --> Client
    Client --> ClientMode
    
    ClientMode --> HTTPGateway
    ClientMode --> EmbeddedGateway
    
    HTTPGateway --> RemoteGateway
    RemoteGateway --> LLMProviders
    
    EmbeddedGateway --> CoreLogic
    CoreLogic --> ProviderLayer
    CoreLogic --> DataLayer
    ProviderLayer --> LLMProviders
```

**Key Components:**

| Component | Location | Purpose |
|-----------|----------|---------|
| `Client` | [crates/tensorzero-core/src/client/mod.rs:211-214]() | Main client struct exposing inference and feedback methods |
| `ClientMode` | [crates/tensorzero-core/src/client/mod.rs:52-58]() | Enum defining whether the client is remote (HTTP) or local (Embedded) |
| `HTTPGateway` | [crates/tensorzero-core/src/client/mod.rs:80-86]() | Implementation for remote HTTP connections |
| `EmbeddedGateway` | [crates/tensorzero-core/src/client/mod.rs:341-352]() | Implementation for running gateway logic in-process |

**Sources:** [crates/tensorzero-core/src/client/mod.rs:52-58](), [crates/tensorzero-core/src/client/mod.rs:211-214]()

---

## Client Modes

### HTTP Gateway Mode

HTTP Gateway mode connects to a running TensorZero gateway server via HTTP. This is the typical deployment pattern for production applications where the gateway runs as a separate service.

**Configuration Structure:**
The `HTTPGateway` struct manages the connection using a `TensorzeroHttpClient` and a base URL.

**Characteristics:**
- Lightweight client with minimal local overhead.
- Remote gateway handles all provider credentials and configuration.
- Supports per-request timeout overrides [crates/tensorzero-core/src/client/mod.rs:155-157]().
- Includes logic for handling SSE streams without standard HTTP timeouts [crates/tensorzero-core/src/client/mod.rs:140-148]().

**Sources:** [crates/tensorzero-core/src/client/mod.rs:80-86](), [crates/tensorzero-core/src/client/mod.rs:185-190]()

### Embedded Gateway Mode

Embedded Gateway mode runs the complete gateway logic within the application process. This mode is used for testing, local development, and by the Python/Node.js bindings.

**Parameters Managed by `EmbeddedGateway`:**

| Parameter | Purpose |
|-----------|---------|
| `Config` | The loaded `tensorzero.toml` configuration [crates/tensorzero-core/src/client/mod.rs:342]() |
| `GatewayHandle` | Handle to the background gateway tasks [crates/tensorzero-core/src/client/mod.rs:343]() |
| `PrimaryDatastore` | Connection to ClickHouse/Postgres for observability [crates/tensorzero-core/src/client/mod.rs:344]() |

**Characteristics:**
- Full gateway functionality in-process.
- Requires direct database connections (ClickHouse, Valkey, and Postgres).
- Higher memory footprint but zero network latency to the gateway logic.

**Sources:** [crates/tensorzero-core/src/client/mod.rs:341-352](), [crates/tensorzero-core/src/client/mod.rs:54-57]()

---

## Core API Methods

The `Client` provides programmatic access to the primary TensorZero endpoints.

### Inference

The `inference()` method executes model inference requests. It accepts `ClientInferenceParams` which allows specifying inputs, function names, and variant overrides.

**Inference Flow:**
1. Input resolution: Converts client-side input types to internal gateway types [crates/tensorzero-core/src/client/mod.rs:50]().
2. Mode Dispatch: Requests are either sent via HTTP [crates/tensorzero-core/src/client/mod.rs:248]() or handled by the embedded core [crates/tensorzero-core/src/client/mod.rs:253]().

**Key Types:**

| Type | Purpose | Source |
|------|---------|--------|
| `Input` | Input messages and system prompt | [crates/tensorzero-core/src/client/mod.rs:47]() |
| `InferenceResponse` | Chat or JSON response with content and metadata | [crates/tensorzero-core/src/client/mod.rs:39]() |
| `InferenceStream` | Async stream of response chunks | [crates/tensorzero-core/src/client/mod.rs:40]() |

**Sources:** [crates/tensorzero-core/src/client/mod.rs:242-263](), [crates/tensorzero-core/src/client/client_inference_params.rs:12-32]()

### Feedback

The `feedback()` method submits feedback for specific inferences or episodes.

**Method Signature:**
```rust
pub async fn feedback(&self, params: FeedbackParams) -> Result<FeedbackResponse, TensorZeroError>
```

**Sources:** [crates/tensorzero-core/src/client/mod.rs:308-329](), [crates/tensorzero-core/src/client/mod.rs:37-38]()

---

## Type System and Data Flow

The Rust client bridges high-level user types to the internal wire format.

### Natural Language to Code Entity Space

The following diagram shows how a user's natural language request is transformed into code entities within the Rust client.

```mermaid
graph TD
    UserRequest["'Summarize this text'"]
    
    subgraph "Natural Language Space"
        UserRequest
    end
    
    subgraph "Code Entity Space (tensorzero-core/src/client)"
        InputMessage["InputMessage (Role::User)"]
        Input["Input { messages, system }"]
        ClientParams["ClientInferenceParams"]
    end
    
    subgraph "Processing Logic (tensorzero-core)"
        ResolvedInput["resolved_input_to_client_input()"]
        InferenceRequest["InferenceRequest"]
    end
    
    UserRequest --> InputMessage
    InputMessage["InputMessage"] --> Input["Input"]
    Input --> ClientParams["ClientInferenceParams"]
    ClientParams --> ResolvedInput["resolved_input_to_client_input()"]
    ResolvedInput --> InferenceRequest["InferenceRequest"]
```

**Sources:** [crates/tensorzero-core/src/client/mod.rs:34](), [crates/tensorzero-core/src/client/mod.rs:47](), [crates/tensorzero-core/src/client/client_inference_params.rs:12-32]()

### Database Integration (Embedded Mode)

When running in embedded mode, the client directly initializes database connections.

```mermaid
graph LR
    subgraph "Embedded Gateway Initialization"
        SetupCH["setup_clickhouse()"]
        SetupPG["setup_postgres()"]
        SetupVK["setup_valkey()"]
    end
    
    subgraph "Data Storage"
        CH["ClickHouseConnectionInfo"]
        PG["PostgresConnectionInfo"]
        VK["ValkeyConnectionInfo"]
    end
    
    SetupCH --> CH
    SetupPG --> PG
    SetupVK --> VK
    
    CH --> PrimaryDatastore["PrimaryDatastore"]
    PG --> PrimaryDatastore
```

**Sources:** [crates/tensorzero-core/src/client/mod.rs:23](), [crates/tensorzero-core/src/client/mod.rs:19-21]()

---

## Error Handling

The client uses `TensorZeroError` to wrap various failure modes.

| Error Variant | Cause |
|---------------|-------|
| `Http` | Non-2xx response from remote gateway [crates/tensorzero-core/src/client/mod.rs:115]() |
| `RequestTimeout` | HTTP request exceeded timeout [crates/tensorzero-core/src/client/mod.rs:95]() |
| `Internal` | Error within the embedded core logic [crates/tensorzero-core/src/client/mod.rs:406]() |
| `Config` | Failure to load or validate `tensorzero.toml` [crates/tensorzero-core/src/client/mod.rs:400]() |

**Sources:** [crates/tensorzero-core/src/client/mod.rs:395-420]()

---

# Page: Python Client

# Python Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/durable-tools-spawn/src/client.rs](crates/durable-tools-spawn/src/client.rs)
- [crates/durable-tools-spawn/src/error.rs](crates/durable-tools-spawn/src/error.rs)
- [crates/durable-tools-spawn/src/lib.rs](crates/durable-tools-spawn/src/lib.rs)
- [crates/durable-tools-spawn/src/types.rs](crates/durable-tools-spawn/src/types.rs)
- [crates/gateway/src/routes/action.rs](crates/gateway/src/routes/action.rs)
- [crates/gateway/src/routes/external.rs](crates/gateway/src/routes/external.rs)
- [crates/gateway/src/routes/mod.rs](crates/gateway/src/routes/mod.rs)
- [crates/tensorzero-core/src/db/valkey/tests.rs](crates/tensorzero-core/src/db/valkey/tests.rs)
- [crates/tensorzero-core/src/endpoints/datasets/internal/get_datapoint_count.rs](crates/tensorzero-core/src/endpoints/datasets/internal/get_datapoint_count.rs)
- [crates/tensorzero-core/src/optimization/gepa.rs](crates/tensorzero-core/src/optimization/gepa.rs)
- [crates/tensorzero-optimizers/src/endpoints.rs](crates/tensorzero-optimizers/src/endpoints.rs)
- [crates/tensorzero-optimizers/src/gepa/durable/types.rs](crates/tensorzero-optimizers/src/gepa/durable/types.rs)
- [crates/tensorzero-python/src/lib.rs](crates/tensorzero-python/src/lib.rs)
- [crates/tensorzero-python/tensorzero/__init__.py](crates/tensorzero-python/tensorzero/__init__.py)
- [crates/tensorzero-python/tensorzero/tensorzero.pyi](crates/tensorzero-python/tensorzero/tensorzero.pyi)
- [crates/tensorzero-python/tests/otlp_traces_extra_headers/test_traceparent_tensorzero_sdk.py](crates/tensorzero-python/tests/otlp_traces_extra_headers/test_traceparent_tensorzero_sdk.py)
- [crates/tensorzero-python/tests/test_evaluation.py](crates/tensorzero-python/tests/test_evaluation.py)

</details>



## Purpose and Scope

The **TensorZero Python Client** provides synchronous and asynchronous interfaces for interacting with the TensorZero gateway. It enables inference requests, feedback collection, optimization workflows, and observability directly from Python applications. The client is implemented as a PyO3-based native extension that wraps the `tensorzero-rust` client library, ensuring high performance and consistent behavior across languages.

**Sources:** [crates/tensorzero-python/src/lib.rs:1-14](), [crates/tensorzero-python/tensorzero/__init__.py:1-25]()

## Installation and Build System

The client is built using **Maturin** and **PyO3**. It is distributed as a wheel containing the compiled Rust extension and Python type stubs.

| Component | Role |
|-----------|------|
| `maturin` | Build backend that compiles Rust code into a Python extension module |
| `PyO3` | Provides the bindings between Rust types and Python objects |
| `uv` | Used for dependency management and environment isolation during development |

**Sources:** [](), []()

## Client Architecture

### Dual-Mode Execution

The Python client supports two modes of operation, mirroring the underlying Rust client:

1.  **HTTP Mode**: Communicates with a remote TensorZero gateway via HTTP.
2.  **Embedded Mode**: Runs the TensorZero gateway logic in-process within the Python application.

```mermaid
graph TD
    subgraph "Python Application"
        A["TensorZeroGateway (Sync)"]
        B["AsyncTensorZeroGateway (Async)"]
    end

    subgraph "Rust Extension (PyO3)"
        C["BaseTensorZeroGateway"]
        D["Rust Client (tensorzero-rust::Client)"]
    end

    subgraph "Backend Modes"
        E["HTTP Mode"]
        F["Embedded Mode"]
    end

    A --> C
    B --> C
    C --> D
    D --> E
    D --> F

    E --> G["Remote Gateway (HTTP)"]
    F --> H["In-process GatewayHandle"]
    H --> I["ClickHouse / Postgres"]
```

**Sources:** [crates/tensorzero-python/src/lib.rs:113-115](), [crates/tensorzero-python/src/lib.rs:593-634]()

### Building the Client

The client provides static methods for construction in both sync and async variants.

```python
from tensorzero import TensorZeroGateway, AsyncTensorZeroGateway

# Synchronous HTTP Client
client = TensorZeroGateway.build_http(gateway_url="http://localhost:3000")

# Asynchronous Embedded Client
async_client = await AsyncTensorZeroGateway.build_embedded(
    config_file="tensorzero.toml",
    clickhouse_url="http://localhost:8123"
)
```

**Sources:** [crates/tensorzero-python/src/lib.rs:657-703](), [crates/tensorzero-python/src/lib.rs:1251-1297]()

## Core API and Type Mapping

### Python-Rust Type Conversion

TensorZero uses a JSON-bridge for complex type conversion between Python and Rust. This ensures that features like Tool Calls, Multimodal inputs (Images/Files), and Reasoning traces (Thoughts) are handled consistently.

```mermaid
sequenceDiagram
    participant P as Python Code
    participant B as PyO3 Binding
    participant H as python_helpers.rs
    participant R as Rust Core (tensorzero-core)

    P->>B: inference(input_dict)
    B->>H: deserialize_from_pyobj(input_dict)
    Note over H: Uses JSON intermediate
    H->>R: Rust Input Struct
    R->>H: Rust InferenceResponse
    H->>B: serialize_to_dict(response)
    B->>P: Python Dataclass
```

**Sources:** [crates/tensorzero-python/src/python_helpers.rs:27-86](), [crates/tensorzero-python/src/lib.rs:310-369]()

### Inference API

The `inference` method is the primary entry point for model interaction.

```python
result = client.inference(
    function_name="my_chat_function",
    input={
        "messages": [{"role": "user", "content": "Hello!"}]
    },
    params={"temperature": 0.7}
)
```

**Key Response Fields:**
- `inference_id`: Unique UUID for the request.
- `content`: List of content blocks (Text, ToolCall, Thought).
- `usage`: Token usage statistics (input, output, cache).

**Sources:** [crates/tensorzero-python/tensorzero/tensorzero.pyi:43-74](), [crates/tensorzero-python/src/python_helpers.rs:166-251]()

### Streaming Inference

Streaming is supported via Python iterators (sync) or async iterators (async).

```python
stream = client.inference(
    function_name="my_chat_function",
    input={"messages": [...]},
    stream=True
)

for chunk in stream:
    print(chunk.content[0].text, end="")
```

**Sources:** [crates/tensorzero-python/src/python_helpers.rs:88-164](), [crates/tensorzero-python/src/lib.rs:408-466]()

## GIL Management

A critical feature of the Python client is its management of the **Global Interpreter Lock (GIL)**. Since LLM inference can be high-latency, the client releases the GIL while waiting for Rust-side networking or processing to complete.

1.  **Sync Client**: Uses `py.allow_threads()` within `tokio_block_on_without_gil` to ensure other Python threads can run during blocking I/O.
2.  **Async Client**: Leverages `pyo3_async_runtimes` to integrate the Rust Tokio runtime with the Python `asyncio` loop.

**Sources:** [crates/tensorzero-python/src/gil_helpers.rs:1-37](), [crates/tensorzero-python/src/lib.rs:388-406]()

## Advanced Features

### Optimization and Rendering

The client provides experimental APIs for data preparation and optimization job management.

-   **`experimental_render_samples`**: Converts stored inferences into training samples.
-   **`experimental_launch_optimization`**: Starts a fine-tuning or prompt optimization job (e.g., SFT, GEPA, DICL).
-   **`experimental_poll_optimization`**: Checks the status of a running job.

```mermaid
graph TD
    subgraph "Python Client"
        A[".experimental_launch_optimization()"]
        B[".experimental_poll_optimization()"]
        C[".experimental_render_samples()"]
    end

    subgraph "Rust Client (tensorzero-rust)"
        D[LaunchOptimizationParams]
        E[OptimizationJobHandle]
        F[OptimizationJobInfo]
        G[RenderedSample]
    end

    subgraph "TensorZero Gateway"
        H[POST /experimental_optimization_workflow]
        I[GET /experimental_optimization/{job_handle}]
        J[POST /v1/datasets/{dataset_name}/datapoints]
    end

    A -- "Launches job" --> D
    D -- "HTTP Request" --> H
    H -- "Returns job handle" --> E
    E -- "Returned to Python" --> A

    B -- "Polls job status" --> E
    E -- "HTTP Request" --> I
    I -- "Returns job info" --> F
    F -- "Returned to Python" --> B

    C -- "Renders data" --> G
    G -- "Can be used for dataset creation" --> J
```

**Sources:** [crates/tensorzero-python/src/lib.rs:504-522](), [crates/tensorzero-python/src/lib.rs:524-542](), [crates/tensorzero-python/tests/test_rendering.py:1-158](), [crates/tensorzero-optimizers/src/endpoints.rs:170-180](), [crates/tensorzero-optimizers/src/endpoints.rs:187-191](), [crates/gateway/src/routes/external.rs:127-134]()

### Evaluation Job Handling

The Python client provides `EvaluationJobHandler` (sync) and `AsyncEvaluationJobHandler` (async) classes to manage the lifecycle and results of evaluation runs. These handlers allow iteration over individual evaluation results and provide summary statistics.

```mermaid
graph TD
    subgraph "Python Client"
        A[".experimental_run_evaluation()"]
        B[EvaluationJobHandler]
        C[AsyncEvaluationJobHandler]
    end

    subgraph "Rust Client (tensorzero-rust)"
        D[RunEvaluationHttpParams]
        E[run_evaluation_core_streaming()]
    end

    subgraph "TensorZero Gateway"
        F[POST /workflow_evaluation_run]
    end

    A -- "Initiates evaluation" --> D
    D -- "Calls Rust core" --> E
    E -- "HTTP Request" --> F
    F -- "Streams results" --> E
    E -- "Wraps results" --> B
    E -- "Wraps results" --> C

    B -- "Iterates results" --> "Evaluation Result (dict)"
    C -- "Async iterates results" --> "Evaluation Result (dict)"
    B -- "Calculates summary" --> "EvaluatorStatsDict"
    C -- "Calculates summary" --> "EvaluatorStatsDict"
```

**Sources:** [crates/tensorzero-python/src/lib.rs:118-119](), [crates/tensorzero-python/src/lib.rs:1209-1249](), [crates/tensorzero-python/src/lib.rs:1300-1340](), [crates/tensorzero-python/tensorzero/tensorzero.pyi:70-112](), [crates/tensorzero-python/tensorzero/tensorzero.pyi:114-157](), [crates/tensorzero-python/tests/test_evaluation.py:20-110](), [crates/tensorzero-python/tests/test_evaluation.py:126-216]()

### OpenAI Compatibility Layer

The Python client includes a patching utility that allows existing OpenAI SDK code to use TensorZero as a backend.

```python
import openai
from tensorzero import patch_openai_client

client = openai.OpenAI()
patch_openai_client(client, gateway_url="http://localhost:3000")

# This request now goes through TensorZero
response = client.chat.completions.create(
    model="gpt-4",
    messages=[{"role": "user", "content": "Hello"}]
)
```

**Sources:** [crates/tensorzero-python/tensorzero/__init__.py:372-394](), [crates/tensorzero-python/tensorzero/__init__.py:396-431]()

## Internal Implementation Details

### PyO3 Module Structure

The `tensorzero` module is defined in `lib.rs`. It exports:
-   `BaseTensorZeroGateway`: The core Rust-backed class.
-   Subclasses `TensorZeroGateway` and `AsyncTensorZeroGateway` (defined in Python) which inherit from it.

**Sources:** [crates/tensorzero-python/src/lib.rs:86-145](), [crates/tensorzero-python/tensorzero/__init__.py:118-124]()

### Data Flow for Feedback

Feedback is routed through the same client infrastructure to ensure observability data is correctly associated with inferences.

```python
client.feedback(
    metric_name="user_satisfaction",
    value=0.9,
    inference_id=my_inference_id
)
```

**Sources:** [crates/tensorzero-python/src/lib.rs:371-386](), [crates/tensorzero-python/src/python_helpers.rs:191-213]()

---

# Page: Node.js Client

# Node.js Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/.sqlx/query-08602f962ef3ce7d7431b534270af450af613337689502037ffcfe2f618cc780.json](crates/.sqlx/query-08602f962ef3ce7d7431b534270af450af613337689502037ffcfe2f618cc780.json)
- [crates/.sqlx/query-6bf2d7c492addddbce83cd19413ad174535e7cea49b3a7ac5123c339c3aed7c0.json](crates/.sqlx/query-6bf2d7c492addddbce83cd19413ad174535e7cea49b3a7ac5123c339c3aed7c0.json)
- [crates/gateway/src/routes/internal.rs](crates/gateway/src/routes/internal.rs)
- [crates/tensorzero-auth/src/key.rs](crates/tensorzero-auth/src/key.rs)
- [crates/tensorzero-auth/src/postgres/mod.rs](crates/tensorzero-auth/src/postgres/mod.rs)
- [crates/tensorzero-auth/tests/e2e/db/postgres.rs](crates/tensorzero-auth/tests/e2e/db/postgres.rs)
- [crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/migration_0050.rs](crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/migration_0050.rs)
- [crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/migration_0052.rs](crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/migration_0052.rs)
- [crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/migration_0053.rs](crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/migration_0053.rs)
- [crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/mod.rs](crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/mod.rs)
- [crates/tensorzero-core/src/db/clickhouse/migration_manager/mod.rs](crates/tensorzero-core/src/db/clickhouse/migration_manager/mod.rs)
- [crates/tensorzero-core/src/db/clickhouse/mock_clickhouse_connection_info.rs](crates/tensorzero-core/src/db/clickhouse/mock_clickhouse_connection_info.rs)
- [crates/tensorzero-core/src/db/clickhouse/model_inferences.rs](crates/tensorzero-core/src/db/clickhouse/model_inferences.rs)
- [crates/tensorzero-core/src/db/delegating_connection.rs](crates/tensorzero-core/src/db/delegating_connection.rs)
- [crates/tensorzero-core/src/db/mod.rs](crates/tensorzero-core/src/db/mod.rs)
- [crates/tensorzero-core/src/db/model_inferences.rs](crates/tensorzero-core/src/db/model_inferences.rs)
- [crates/tensorzero-core/src/db/postgres/migrations/20260312120000_model_provider_statistics_count_with_cost.sql](crates/tensorzero-core/src/db/postgres/migrations/20260312120000_model_provider_statistics_count_with_cost.sql)
- [crates/tensorzero-core/src/db/postgres/migrations/20260313000000_cache_token_columns.sql](crates/tensorzero-core/src/db/postgres/migrations/20260313000000_cache_token_columns.sql)
- [crates/tensorzero-core/src/db/postgres/migrations/20260327000000_variant_statistics.sql](crates/tensorzero-core/src/db/postgres/migrations/20260327000000_variant_statistics.sql)
- [crates/tensorzero-core/src/db/postgres/migrations/20260406000000_model_inference_denormalize.sql](crates/tensorzero-core/src/db/postgres/migrations/20260406000000_model_inference_denormalize.sql)
- [crates/tensorzero-core/src/db/postgres/model_inferences.rs](crates/tensorzero-core/src/db/postgres/model_inferences.rs)
- [crates/tensorzero-core/src/db/test_helpers.rs](crates/tensorzero-core/src/db/test_helpers.rs)
- [crates/tensorzero-core/src/endpoints/internal/models/mod.rs](crates/tensorzero-core/src/endpoints/internal/models/mod.rs)
- [crates/tensorzero-core/src/endpoints/internal/models/types.rs](crates/tensorzero-core/src/endpoints/internal/models/types.rs)
- [crates/tensorzero-core/tests/e2e/clickhouse.rs](crates/tensorzero-core/tests/e2e/clickhouse.rs)
- [crates/tensorzero-node/lib/bindings/GetVariantUsageResponse.ts](crates/tensorzero-node/lib/bindings/GetVariantUsageResponse.ts)
- [crates/tensorzero-node/lib/bindings/VariantUsageTimePoint.ts](crates/tensorzero-node/lib/bindings/VariantUsageTimePoint.ts)
- [crates/tensorzero-node/lib/bindings/index.ts](crates/tensorzero-node/lib/bindings/index.ts)
- [crates/tensorzero-node/lib/index.ts](crates/tensorzero-node/lib/index.ts)
- [crates/tensorzero-node/src/postgres.rs](crates/tensorzero-node/src/postgres.rs)
- [ui/app/routes/api-keys/route.tsx](ui/app/routes/api-keys/route.tsx)

</details>



## Purpose and Scope

The Node.js client provides TypeScript/JavaScript bindings to TensorZero through two mechanisms: native NAPI-RS bindings for embedded functionality and an HTTP client for gateway communication. This page documents the NAPI-RS binding architecture, auto-generated TypeScript type definitions, native utility classes (`PostgresClient` and `ConfigApplier`), and the HTTP-based `TensorZeroClient` used by the UI.

For inference and feedback operations in other languages, see [Rust Client](#6.1) and [Python Client](#6.2). For OpenAI-compatible endpoints, see [OpenAI Compatibility Layer](#6.4).

## Architecture Overview

The Node.js client is built in two layers: native Rust bindings compiled via NAPI-RS for performance-critical operations, and a pure TypeScript HTTP client for gateway API calls.

```mermaid
graph TB
    subgraph "Node.js Application Layer"
        UIApp["React UI Application"]
        ServerUtils["Server-side Utilities<br/>tensorzero.server.ts"]
    end
    
    subgraph "TypeScript Client Layer"
        TensorZeroClient["TensorZeroClient<br/>HTTP API Wrapper<br/>tensorzero.ts"]
        PostgresClientWrapper["PostgresClient<br/>TypeScript Wrapper<br/>index.ts"]
        ConfigApplierWrapper["ConfigApplier<br/>TypeScript Wrapper<br/>index.ts"]
    end
    
    subgraph "NAPI-RS Native Bindings"
        NativePostgres["NativePostgresClient<br/>index.cjs"]
        NativeConfigApplier["NativeConfigApplier<br/>index.cjs"]
    end
    
    subgraph "Rust Implementation"
        PostgresRust["postgres.rs<br/>API Key Management"]
        ConfigApplierRust["config_applier.rs<br/>Config Editing"]
        TensorZeroCore["tensorzero-core<br/>Rust Library"]
    end
    
    subgraph "External Services"
        Gateway["TensorZero Gateway<br/>HTTP API"]
        PostgresDB["PostgreSQL Database"]
    end
    
    UIApp --> TensorZeroClient
    UIApp --> PostgresClientWrapper
    UIApp --> ConfigApplierWrapper
    ServerUtils --> TensorZeroClient
    
    TensorZeroClient -->|HTTP Requests| Gateway
    
    PostgresClientWrapper --> NativePostgres
    ConfigApplierWrapper --> NativeConfigApplier
    
    NativePostgres --> PostgresRust
    NativeConfigApplier --> ConfigApplierRust
    
    PostgresRust --> TensorZeroCore
    ConfigApplierRust --> TensorZeroCore
    
    PostgresRust -->|Direct Connection| PostgresDB
```

**Sources:** [crates/tensorzero-node/lib/index.ts:1-78](), [ui/app/utils/tensorzero/tensorzero.ts:1-156](), [crates/tensorzero-node/src/lib.rs:1-9]()

### Dual-Mode Design

The Node.js client supports two operational modes:

| Mode | Implementation | Use Case | Performance Characteristics |
|------|---------------|----------|----------------------------|
| **Native/Embedded** | NAPI-RS bindings to Rust | Management operations (API keys, config edits) | Low latency, direct DB access |
| **HTTP** | TypeScript fetch wrapper | Inference, feedback, observability queries | Network latency, scalable |

Native mode is used exclusively for administrative operations that require direct database access or complex configuration manipulation. HTTP mode handles all user-facing inference and data query operations.

**Sources:** [crates/tensorzero-node/lib/index.ts:1-78](), [ui/app/utils/tensorzero/tensorzero.ts:1-156]()

## Type System and Bindings

### Auto-Generated Type Definitions

The client exports over 490 TypeScript type definitions auto-generated from Rust structures using `ts-rs`. These types provide compile-time type safety for all TensorZero API interactions.

```mermaid
graph LR
    RustStructs["Rust Structs<br/>#[derive(ts_rs::TS)]<br/>tensorzero-core"]
    TSBindings["TypeScript Bindings<br/>bindings/index.ts<br/>~490 types"]
    ClientCode["Client Code<br/>Type-safe API calls"]
    
    RustStructs -->|ts-rs codegen| TSBindings
    TSBindings -->|import| ClientCode
```

Key type categories exported include:

| Category | Examples | Line Range |
|----------|----------|------------|
| Provider Types | `OpenAIProvider`, `AnthropicProvider`, `AzureProvider` | [crates/tensorzero-node/lib/bindings/index.ts:7-31]() |
| Inference Types | `ChatCompletionInferenceParams`, `JsonInferenceResponse` | [crates/tensorzero-node/lib/bindings/index.ts:45-49]() |
| Datapoint Types | `Datapoint`, `DatapointFilter`, `DatapointOrderBy` | [crates/tensorzero-node/lib/bindings/index.ts:83-88]() |
| Feedback Types | `FeedbackRow`, `BooleanMetricFeedbackRow`, `DemonstrationFeedbackRow` | [crates/tensorzero-node/lib/bindings/index.ts:158-167]() |
| Evaluation Types | `EvaluationConfig`, `EvaluatorConfig`, `EvaluationRunEvent` | [crates/tensorzero-node/lib/bindings/index.ts:114-125]() |
| Configuration Types | `ModelConfig`, `VariantConfig`, `ExperimentationConfig` | [crates/tensorzero-node/lib/bindings/index.ts:273-283]() |

**Sources:** [crates/tensorzero-node/lib/bindings/index.ts:1-493]()

### Type Import Pattern

All types are re-exported from the main entry point for convenient importing:

```typescript
// From crates/tensorzero-node/lib/index.ts
export type * from "./bindings";
```

This allows consumers to import any type with a single import statement:

```typescript
import type { 
  InferenceResponse, 
  FeedbackRow, 
  Datapoint 
} from "@tensorzero/tensorzero-node";
```

**Sources:** [crates/tensorzero-node/lib/index.ts:9]()

## Native Utilities

### PostgresClient

The `PostgresClient` provides API key management functionality through direct PostgreSQL access. It wraps the native NAPI-RS binding with TypeScript-friendly interfaces.

```mermaid
graph TB
    subgraph "API Key Management Operations"
        Create["createApiKey()<br/>Generate new API key"]
        List["listApiKeys()<br/>Paginated key listing"]
        Disable["disableApiKey()<br/>Revoke key access"]
        Update["updateApiKeyDescription()<br/>Modify key metadata"]
        Validate["validateApiKey()<br/>Check key validity"]
    end
    
    subgraph "TypeScript Wrapper"
        PostgresClientTS["PostgresClient<br/>index.ts:23-57"]
    end
    
    subgraph "Native Implementation"
        PostgresClientNative["NativePostgresClient<br/>postgres.rs"]
        PGPool["PostgreSQL Connection Pool"]
    end
    
    Create --> PostgresClientTS
    List --> PostgresClientTS
    Disable --> PostgresClientTS
    Update --> PostgresClientTS
    Validate --> PostgresClientTS
    
    PostgresClientTS --> PostgresClientNative
    PostgresClientNative --> PGPool
```

**Sources:** [crates/tensorzero-node/lib/index.ts:23-57]()

#### Initialization

The client is constructed from a PostgreSQL URL asynchronously:

```typescript
// From crates/tensorzero-node/src/postgres.rs:18-31
#[napi(factory)]
pub async fn from_postgres_url(postgres_url: String) -> Result<Self, napi::Error> {
    // Create a minimal config just for postgres connection pool size
    // The default pool size is 10 which should be reasonable
    let config = Config::new_empty()
        .await
        .map_err(|e| napi::Error::from_reason(format!("Failed to setup Postgres: {e}")))?
        .dangerous_into_config_without_writing();

    let connection_info = setup_postgres(&config, Some(&postgres_url))
        .await
        .map_err(|e| napi::Error::from_reason(format!("Failed to setup Postgres: {e}")))?;

    Ok(Self { connection_info })
}
```

This creates a connection pool managed by the native Rust implementation.

**Sources:** [crates/tensorzero-node/src/postgres.rs:18-31]()

#### API Key Operations

| Method | Parameters | Return Type | Description |
|--------|-----------|-------------|-------------|
| `createApiKey` | `description?: string \| null`, `expires_at?: string \| null` | `Promise<string>` | Generates new API key, returns key string |
| `listApiKeys` | `limit?: number, offset?: number` | `Promise<KeyInfo[]>` | Retrieves paginated list of keys |
| `disableApiKey` | `publicId: string` | `Promise<string>` | Revokes access for specified key |
| `updateApiKeyDescription` | `publicId: string, description?: string \| null` | `Promise<KeyInfo>` | Updates key metadata |
| `validateApiKey` | `key: string` | `Promise<ApiKeyValidationResult>` | Validates an API key against the database. |

The `listApiKeys` method deserializes JSON results from the native layer:

```typescript
// From crates/tensorzero-node/src/postgres.rs:66-82
#[napi]
pub async fn list_api_keys(
    &self,
    limit: Option<u32>,
    offset: Option<u32>,
) -> Result<String, napi::Error> {
    let pool = self
        .connection_info
        .get_pool()
        .ok_or_else(|| napi::Error::from_reason("Postgres connection not available"))?;

    let keys = tensorzero_auth::postgres::list_key_info(None, None, limit, offset, pool)
        .await
        .map_err(|e| napi::Error::from_reason(format!("Failed to list API keys: {e}")))?;

    serde_json::to_string(&keys).map_err(|e| {
        napi::Error::from_reason(format!("Failed to serialize API keys list: {e}"))
    })
}
```

The `validateApiKey` method uses `tensorzero_auth::postgres::check_key` to verify the API key's validity, returning an `ApiKeyValidationResult` enum.

```typescript
// From crates/tensorzero-node/src/postgres.rs:109-127
#[napi]
pub async fn validate_api_key(&self, key: String) -> Result<String, napi::Error> {
    let pool = self
        .connection_info
        .get_pool()
        .ok_or_else(|| napi::Error::from_reason("Postgres connection not available"))?;

    let result = match TensorZeroApiKey::parse(&key) {
        Ok(parsed_key) => tensorzero_auth::postgres::check_key(&parsed_key, pool)
            .await
            .map_err(|e| napi::Error::from_reason(format!("Failed to validate API key: {e}")))?
            .into(),
        Err(_) => ApiKeyValidationResult::InvalidFormat,
    };

    serde_json::to_string(&result).map_err(|e| {
        napi::Error::from_reason(format!("Failed to serialize validation result: {e}"))
    })
}
```

**Sources:** [crates/tensorzero-node/src/postgres.rs:34-154](), [crates/tensorzero-auth/src/postgres/mod.rs:141-166]()

### ConfigApplier

The `ConfigApplier` provides programmatic configuration editing through a glob-based file system interface. It enables safe modifications to `tensorzero.toml` configuration files.

```mermaid
graph TB
    subgraph "Configuration Editing Workflow"
        Glob["Glob Pattern<br/>e.g., 'config/**/*.toml'"]
        Load["Load Config Files"]
        Edit["Apply EditPayload"]
        Write["Write Modified Files"]
    end
    
    subgraph "TypeScript Interface"
        ConfigApplierTS["ConfigApplier<br/>index.ts:63-77"]
        EditPayload["EditPayload Type<br/>Config modification spec"]
    end
    
    subgraph "Native Implementation"
        ConfigApplierNative["NativeConfigApplier<br/>config_applier.rs"]
        FileSystem["File System Operations"]
    end
    
    Glob --> Load
    Load --> Edit
    Edit --> Write
    
    Edit --> ConfigApplierTS
    EditPayload --> ConfigApplierTS
    
    ConfigApplierTS --> ConfigApplierNative
    ConfigApplierNative --> FileSystem
```

**Sources:** [crates/tensorzero-node/lib/index.ts:63-77]()

#### Initialization

The applier is constructed with a glob pattern specifying configuration files:

```typescript
// From crates/tensorzero-node/lib/index.ts:70-72
static async new(globPattern: string): Promise<ConfigApplier> {
  return new ConfigApplier(await NativeConfigApplier.new(globPattern));
}
```

Common patterns include `"config/**/*.toml"` or `"tensorzero.toml"`.

**Sources:** [crates/tensorzero-node/lib/index.ts:70-72]()

#### Edit Application

The `applyEdit` method accepts an `EditPayload` and returns modified file paths:

```typescript
// From crates/tensorzero-node/lib/index.ts:74-76
async applyEdit(edit: EditPayload): Promise<string[]> {
  return this.nativeConfigApplier.applyEdit(JSON.stringify(edit));
}
```

The edit payload is serialized to JSON for the native layer, which performs atomic file modifications and returns the list of affected files.

**Sources:** [crates/tensorzero-node/lib/index.ts:74-76]()

## HTTP Client (TensorZeroClient)

The `TensorZeroClient` provides a comprehensive HTTP wrapper for all gateway API endpoints. It extends `BaseTensorZeroClient` with typed methods for inference, feedback, datasets, evaluations, and observability.

### Client Architecture

```mermaid
graph TB
    subgraph "HTTP Client Structure"
        TensorZeroClient["TensorZeroClient<br/>tensorzero.ts"]
        BaseTensorZeroClient["BaseTensorZeroClient<br/>base-client.ts<br/>HTTP primitives"]
    end
    
    subgraph "API Endpoint Categories"
        InferenceOps["Inference Operations<br/>inference()<br/>listInferences()<br/>getInferences()"]
        FeedbackOps["Feedback Operations<br/>feedback()<br/>getFeedbackByTargetId()"]
        DatasetOps["Dataset Operations<br/>listDatasets()<br/>getDatapoint()<br/>createDatapoints()"]
        EvalOps["Evaluation Operations<br/>listEvaluationRuns()<br/>getEvaluationResults()"]
        ObsOps["Observability Operations<br/>getModelUsageTimeseries()<br/>getModelLatencyQuantiles()<br/>getVariantUsageTimeseries()"]
    end
    
    subgraph "Gateway Endpoints"
        PublicAPI["Public API<br/>/inference<br/>/feedback<br/>/v1/*"]
        InternalAPI["Internal API<br/>/internal/*"]
    end
    
    TensorZeroClient --> BaseTensorZeroClient
    
    InferenceOps --> TensorZeroClient
    FeedbackOps --> TensorZeroClient
    DatasetOps --> TensorZeroClient
    EvalOps --> TensorZeroClient
    ObsOps --> TensorZeroClient
    
    TensorZeroClient --> PublicAPI
    TensorZeroClient --> InternalAPI
```

**Sources:** [ui/app/utils/tensorzero/tensorzero.ts:1-1500]()

### Core Operations

#### Inference

The inference method sends requests to the `/inference` endpoint:

```typescript
// From ui/app/utils/tensorzero/tensorzero.ts:141-156
async inference(request: ClientInferenceParams): Promise<InferenceResponse> {
  if (request.stream) {
    throw new Error("Streaming inference is not supported from the UI");
  }
  const response = await this.fetch("/inference", {
    method: "POST",
    body: JSON.stringify(request),
  });
  if (!response.ok) {
    const message = await this.getErrorText(response);
    this.handleHttpError({ message, response });
  }
  const body = (await response.json()) as InferenceResponse;
  return body;
}
```

Note that streaming is not yet supported in the UI client.

**Sources:** [ui/app/utils/tensorzero/tensorzero.ts:141-156]()

#### Feedback

Feedback submission supports both episode-level and inference-level targeting:

```typescript
// From ui/app/utils/tensorzero/tensorzero.ts:163-173
async feedback(request: FeedbackRequest): Promise<FeedbackResponse> {
  const response = await this.fetch("/feedback", {
    method: "POST",
    body: JSON.stringify(request),
  });
  if (!response.ok) {
    const message = await this.getErrorText(response);
    this.handleHttpError({ message, response });
  }
  return (await response.json()) as FeedbackResponse;
}
```

The `FeedbackRequest` schema is validated using Zod:

```typescript
// From ui/app/utils/tensorzero/tensorzero.ts:100-109
export const FeedbackRequestSchema = z.object({
  dryrun: z.boolean().optional(),
  episode_id: z.string().nullable(),
  inference_id: z.string().nullable(),
  metric_name: z.string(),
  tags: z.record(z.string()).optional(),
  value: ZodJsonValueSchema,
  internal: z.boolean().optional(),
});
```

**Sources:** [ui/app/utils/tensorzero/tensorzero.ts:100-173]()

### Dataset Operations

The client provides comprehensive dataset management methods:

| Method | Endpoint | Purpose |
|--------|----------|---------|
| `listDatasets` | `GET /internal/datasets` | List all datasets with optional filtering |
| `listDatapoints` | `POST /v1/datasets/{name}/list_datapoints` | Paginated datapoint listing |
| `getDatapoint` | `POST /v1/datasets/get_datapoints` | Retrieve specific datapoint by ID |
| `createDatapoints` | `POST /v1/datasets/{name}/datapoints` | Create new datapoints manually |
| `updateDatapoint` | `PATCH /v1/datasets/{name}/datapoints` | Update existing datapoint (creates new version) |
| `deleteDatapoints` | `DELETE /v1/datasets/{name}/datapoints` | Mark datapoints as stale |
| `cloneDatapoints` | `POST /internal/datasets/{name}/datapoints/clone` | Clone datapoints to target dataset |

**Sources:** [ui/app/utils/tensorzero/tensorzero.ts:299-321](), [crates/gateway/src/routes/internal.rs:110-124]()

### Observability Operations

The client provides methods to query observability data, such as model usage and latency.

| Method | Endpoint | Purpose |
|--------|----------|---------|
| `getModelUsageTimeseries` | `GET /internal/models/usage_timeseries` | Retrieves timeseries data for model usage. |
| `getModelLatencyQuantiles` | `GET /internal/models/latency_quantiles` | Retrieves latency quantiles for models. |
| `getVariantUsageTimeseries` | `GET /internal/functions/{function_name}/variant_usage` | Retrieves timeseries data for variant usage within a function. |

These methods interact with internal API endpoints to fetch aggregated data from the underlying database (ClickHouse or Postgres). For example, `getVariantUsageTimeseries` calls the `/internal/functions/{function_name}/variant_usage` endpoint [crates/gateway/src/routes/internal.rs:77-79](), which is backed by the `get_variant_usage_timeseries` implementation in the database layer [crates/tensorzero-core/src/db/postgres/model_inferences.rs:201-208](), [crates/tensorzero-core/src/db/clickhouse/model_inferences.rs:269-276]().

**Sources:** [ui/app/utils/tensorzero/tensorzero.ts:400-430](), [crates/gateway/src/routes/internal.rs:77-79](), [crates/tensorzero-core/src/db/postgres/model_inferences.rs:201-208](), [crates/tensorzero-core/src/db/clickhouse/model_inferences.rs:269-276]()

## Integration with React UI

The Node.js client serves as the primary data access layer for the TensorZero React UI. Server-side utilities wrap the client for specific UI workflows.

### Server-Side Utilities

The `tensorzero.server.ts` module provides higher-level functions for common UI operations, such as adding human feedback or judge demonstrations.

```mermaid
graph TB
    subgraph "UI Components"
        FeedbackForm["Feedback Form"]
        EvaluationUI["Evaluation Views"]
        DatasetEditor["Dataset Editor"]
    end
    
    subgraph "Server Utilities"
        AddHumanFeedback["addHumanFeedback()<br/>Parse form, submit feedback"]
        AddEvalFeedback["addEvaluationHumanFeedback()<br/>Submit with judge demo"]
        AddJudgeDemo["addJudgeDemonstration()<br/>Create judge feedback"]
    end
    
    subgraph "Client Layer"
        TensorZeroClientInstance["TensorZeroClient<br/>getTensorZeroClient()"]
    end
    
    FeedbackForm --> AddHumanFeedback
    EvaluationUI --> AddEvalFeedback
    
    AddHumanFeedback --> TensorZeroClientInstance
    AddEvalFeedback --> AddHumanFeedback
    AddEvalFeedback --> AddJudgeDemo
    AddJudgeDemo --> TensorZeroClientInstance
    
    DatasetEditor --> TensorZeroClientInstance
```

**Sources:** [ui/app/utils/tensorzero.server.ts:1-157]()

#### Human Feedback Workflow

The `addHumanFeedback` function handles feedback submission from UI forms, parsing values based on the metric type (boolean, float, comment, or demonstration).

**Sources:** [ui/app/utils/tensorzero.server.ts:16-90]()

## Build and Distribution

### NAPI-RS Compilation

The native bindings are compiled using `napi-rs`, which generates platform-specific native modules. The build process:

1. Compiles Rust code to native shared libraries (`.node` files)
2. Generates TypeScript type definitions from Rust structures
3. Packages native modules for distribution

The compiled artifacts are loaded as CommonJS modules:

```typescript
// From crates/tensorzero-node/lib/index.ts:11-17
const require = createRequire(import.meta.url);

const {
  ConfigApplier: NativeConfigApplier,
  PostgresClient: NativePostgresClient,
} = require("../index.cjs") as typeof import("../index");
```

**Sources:** [crates/tensorzero-node/lib/index.ts:11-17](), [crates/tensorzero-node/src/lib.rs:1-9]()

### Type Generation

TypeScript types are auto-generated during the build process from Rust code using `ts-rs` derive macros. This ensures type definitions always match the Rust implementation.

**Sources:** [crates/tensorzero-node/lib/bindings/index.ts:1-493](), [package.json:5-12]()

---

# Page: OpenAI Compatibility Layer

# OpenAI Compatibility Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/openai-go/README.md](clients/openai-go/README.md)
- [clients/openai-go/go.mod](clients/openai-go/go.mod)
- [clients/openai-go/go.sum](clients/openai-go/go.sum)
- [clients/openai-go/tests/openai_compatibility_test.go](clients/openai-go/tests/openai_compatibility_test.go)
- [clients/openai-node/README.md](clients/openai-node/README.md)
- [clients/openai-node/eslint.config.js](clients/openai-node/eslint.config.js)
- [clients/openai-node/tests/openai-compatibility.test.ts](clients/openai-node/tests/openai-compatibility.test.ts)
- [clients/openai-node/tsconfig.json](clients/openai-node/tsconfig.json)
- [clients/openai-node/vitest.config.ts](clients/openai-node/vitest.config.ts)
- [docs/gateway/call-the-openai-responses-api.mdx](docs/gateway/call-the-openai-responses-api.mdx)
- [docs/gateway/generate-embeddings.mdx](docs/gateway/generate-embeddings.mdx)
- [docs/integrations/model-providers/anthropic.mdx](docs/integrations/model-providers/anthropic.mdx)
- [docs/integrations/model-providers/aws-bedrock.mdx](docs/integrations/model-providers/aws-bedrock.mdx)
- [docs/integrations/model-providers/aws-sagemaker.mdx](docs/integrations/model-providers/aws-sagemaker.mdx)
- [docs/integrations/model-providers/azure.mdx](docs/integrations/model-providers/azure.mdx)
- [docs/integrations/model-providers/openai.mdx](docs/integrations/model-providers/openai.mdx)
- [examples/docs/guides/gateway/call-the-openai-responses-api/config/tensorzero.toml](examples/docs/guides/gateway/call-the-openai-responses-api/config/tensorzero.toml)
- [examples/docs/guides/gateway/call-the-openai-responses-api/docker-compose.yml](examples/docs/guides/gateway/call-the-openai-responses-api/docker-compose.yml)

</details>



## Purpose and Scope

The OpenAI Compatibility Layer provides OpenAI-compatible HTTP endpoints that allow any OpenAI SDK to be used with TensorZero. This enables drop-in replacement of OpenAI API calls with TensorZero-managed inference while maintaining the familiar OpenAI client interface.

This document covers the OpenAI compatibility translation layer, custom TensorZero extensions to the OpenAI API format, and how to use OpenAI clients with TensorZero. For information about the native TensorZero clients, see Python Client ([#6.2]()), Node.js Client ([#6.3]()), and Rust Client ([#6.1]()). For general gateway architecture, see Gateway Service ([#3]()).

## Overview

TensorZero exposes an OpenAI-compatible endpoint at `/openai/v1` that accepts requests following the OpenAI Chat Completions and Embeddings API formats. The compatibility layer translates OpenAI SDK requests into TensorZero's internal inference system while supporting TensorZero-specific features through custom properties.

This approach allows users to:
- Use any OpenAI SDK (Python, Node.js, Go, etc.) without modification.
- Access TensorZero features like functions, variants, episodes, and caching.
- Migrate from OpenAI to TensorZero with minimal code changes.
- Leverage TensorZero's observability and optimization while using familiar client libraries.
- Support specialized APIs like the OpenAI Responses API for reasoning models.

**Sources:** [clients/openai-node/tests/openai-compatibility.test.ts:1-8](), [clients/openai-go/tests/openai_compatibility_test.go:1-9](), [docs/gateway/call-the-openai-responses-api.mdx:7-12]()

## Endpoint Configuration

### HTTP Endpoints

The OpenAI compatibility layer is accessed via standard OpenAI paths on the gateway:

| Endpoint | Purpose |
|----------|---------|
| `POST /openai/v1/chat/completions` | Chat completions and TensorZero function execution |
| `POST /openai/v1/embeddings` | Vector embedding generation |

### Client Setup

#### Python with OpenAI SDK
```python
from openai import OpenAI
client = OpenAI(
    api_key="not-used", 
    base_url="http://localhost:3000/openai/v1"
)

response = client.chat.completions.create(
    model="tensorzero::function_name::basic_test",
    messages=[{"role": "user", "content": "Hello"}]
)
```
**Sources:** [docs/gateway/call-the-openai-responses-api.mdx:98-101]()

#### Node.js with OpenAI SDK
```typescript
import OpenAI from "openai";

const client = new OpenAI({
  baseURL: "http://localhost:3000/openai/v1",
  apiKey: "not-used",
});

const response = await client.chat.completions.create({
  model: "tensorzero::function_name::basic_test",
  messages: [{ role: "user", content: "Hello" }],
});
```
**Sources:** [clients/openai-node/tests/openai-compatibility.test.ts:26-31]()

#### Go with OpenAI SDK
```go
import (
	"context"
	"github.com/openai/openai-go/v3"
	"github.com/openai/openai-go/v3/option"
)

var client openai.Client
var ctx context.Context

func init() {
	ctx = context.Background()
	client = openai.NewClient(
		option.WithBaseURL("http://localhost:3000/openai/v1"),
		option.WithAPIKey("donotuse"),
	)
}

// Example usage
// resp, err := client.Chat.Completions.New(ctx, openai.ChatCompletionNewParams{
//     Model: "tensorzero::function_name::basic_test",
//     Messages: []openai.ChatCompletionMessageParamUnion{
//         openai.UserMessage("Hello"),
//     },
// })
```
**Sources:** [clients/openai-go/tests/openai_compatibility_test.go:51-59]()

## Model Name Format

### TensorZero Model Name Syntax

The `model` field in OpenAI SDK requests uses a special format to specify TensorZero functions or specific model providers:

```mermaid
graph LR
    Format["Model Name Format"]
    Function["tensorzero::function_name::<name>"]
    Model["tensorzero::model_name::<provider>::<model>"]
    Embedding["tensorzero::embedding_model_name::<name>"]
    Responses["tensorzero::model_name::openai::responses::<model>"]
    
    Format --> Function
    Format --> Model
    Format --> Embedding
    Format --> Responses
    
    FuncExample["Example: tensorzero::function_name::basic_test"]
    ModelExample["Example: tensorzero::model_name::anthropic::claude-3-5-sonnet"]
    EmbedExample["Example: tensorzero::embedding_model_name::openai::text-embedding-3-small"]
    RespExample["Example: tensorzero::model_name::openai::responses::gpt-5"]

    Function --> FuncExample
    Model --> ModelExample
    Embedding --> EmbedExample
    Responses --> RespExample
```

### Format Patterns

| Pattern | Purpose | Example |
|---------|---------|---------|
| `tensorzero::function_name::<name>` | Invoke a TensorZero function | `tensorzero::function_name::weather_helper` |
| `tensorzero::model_name::<provider>::<model>` | Direct model invocation | `tensorzero::model_name::anthropic::claude-3-5-sonnet` |
| `tensorzero::embedding_model_name::<name>` | Invoke a configured embedding model | `tensorzero::embedding_model_name::nomic-embed-text` |
| `tensorzero::model_name::openai::responses::<model>` | Use OpenAI Responses API (reasoning/tools) | `tensorzero::model_name::openai::responses::gpt-5` |

**Sources:** [docs/integrations/model-providers/anthropic.mdx:24-36](), [docs/gateway/generate-embeddings.mdx:98-103](), [docs/integrations/model-providers/openai.mdx:40-66]()

## Custom TensorZero Properties

TensorZero extends the OpenAI API format with custom properties prefixed with `tensorzero::`. These are passed at the request level using the `extra_body` (Python/Node) or `SetExtraFields` (Go) mechanism.

### Request-Level Properties

| Property | Type | Purpose |
|----------|------|---------|
| `tensorzero::episode_id` | UUID string | Links inference to an episode for conversation threading |
| `tensorzero::variant_name` | string | Explicitly selects a function variant (bypasses A/B testing) |
| `tensorzero::tags` | object | Adds custom metadata tags to the inference |
| `tensorzero::cache_options` | object | Controls response caching behavior (max_age_s, enabled) |
| `tensorzero::extra_body` | array | JSON pointers to inject provider-specific fields (e.g. Anthropic prompt caching) |
| `tensorzero::params` | object | Overrides for specific inference parameters like `reasoning_effort` |

**Sources:** [clients/openai-go/tests/openai_compatibility_test.go:81-86](), [docs/integrations/model-providers/anthropic.mdx:131-157](), [clients/openai-node/tests/openai-compatibility.test.ts:91-101]()

### Message-Level Properties

Template arguments are passed within message content blocks using `tensorzero::arguments` or `tensorzero::template`:

```go
// Go Example using tensorzero::template
data := map[string]interface{}{
    "content": []map[string]interface{}{
        {
            "type":      "tensorzero::template",
            "name":      "system",
            "arguments": map[string]interface{}{
                "assistant_name": assistant_name,
            },
        },
    },
    "role": "system",
}
```
**Sources:** [clients/openai-go/tests/openai_compatibility_test.go:61-78]()

## Request Translation Flow

The Gateway acts as a translation layer between the OpenAI wire format and the `tensorzero_core` inference logic.

```mermaid
graph TD
    subgraph "External Client Space"
        OpenAISDK["OpenAI SDK (Node/Python/Go)"]
    end

    subgraph "Gateway Service (tensorzero/gateway)"
        OpenAIEndpoint["/openai/v1/chat/completions"]
        OpenAIHandler["openai_chat_completions_handler()"]
        RequestTranslator["OpenAI Request to TensorZero Request"]
    end

    subgraph "Core Library (tensorzero-core)"
        InferenceSystem["tensorzero_core::endpoints::inference::inference()"]
        ProviderAbstraction["InferenceProvider Trait"]
    end

    OpenAISDK -- "HTTP POST Request" --> OpenAIEndpoint
    OpenAIEndpoint --> OpenAIHandler
    OpenAIHandler --> RequestTranslator
    RequestTranslator -- "Translates to tensorzero_core::endpoints::inference::Params" --> InferenceSystem
    InferenceSystem --> ProviderAbstraction
```

**Sources:** [clients/openai-node/tests/openai-compatibility.test.ts:26-31](), [docs/gateway/call-the-openai-responses-api.mdx:97-101](), [clients/openai-go/tests/openai_compatibility_test.go:51-59]()

## Specialized APIs: OpenAI Responses API

TensorZero supports the OpenAI Responses API, which is used for newer models (e.g., GPT-5) and specific features like built-in web search or encrypted reasoning.

### Configuration
To use the Responses API, the model provider must be configured with `api_type = "responses"`:

```toml
[models.gpt-5-mini-responses-web-search.providers.openai]
type = "openai"
model_name = "gpt-5-mini"
api_type = "responses"
provider_tools = [{type = "web_search"}]
```
**Sources:** [docs/gateway/call-the-openai-responses-api.mdx:53-67](), [examples/docs/guides/gateway/call-the-openai-responses-api/config/tensorzero.toml:4-13]()

### Usage with Azure
The `azure` model provider does not natively support the Responses API. To use it with Azure, you must use the `openai` provider type with a custom `api_base` pointing to your Azure deployment.

**Sources:** [docs/integrations/model-providers/azure.mdx:120-141]()

## Response Format Extensions

TensorZero injects metadata into the standard OpenAI response objects so that observability data is available to the client without requiring a separate API call.

### Extended Response Object
```mermaid
classDiagram
    class OpenAIResponse {
        +String id
        +String object
        +int created
        +String model
        +List choices
        +Usage usage
        +String episode_id  <-- TensorZero Extension
    }
```

- **`id`**: Mapped to the TensorZero `inference_id`.
- **`model`**: Includes the full path including the selected variant (e.g., `tensorzero::function_name::basic_test::variant_name::test`).
- **`episode_id`**: The UUID of the conversation episode.

**Sources:** [clients/openai-node/tests/openai-compatibility.test.ts:60-61](), [clients/openai-node/tests/openai-compatibility.test.ts:231-233](), [clients/openai-go/tests/openai_compatibility_test.go:171-178]()

## Streaming and Caching

### Streaming
Streaming is supported via Server-Sent Events (SSE). Each chunk contains the `episode_id` and the `inference_id` (as the `id` field). Usage information is typically provided in the final chunk if `stream_options: { include_usage: true }` is set.

**Sources:** [clients/openai-node/tests/openai-compatibility.test.ts:182-212]()

### Caching
Caching for the OpenAI Compatibility Layer follows the same logic as the native API. When a cache hit occurs, the `usage` field in the response will show 0 tokens for prompt and completion, indicating the request was served from the cache.

**Sources:** [docs/gateway/generate-embeddings.mdx:241-252]()

---

# Page: Autopilot System

# Autopilot System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/autopilot-client/src/client.rs](crates/autopilot-client/src/client.rs)
- [crates/autopilot-client/src/types/mod.rs](crates/autopilot-client/src/types/mod.rs)
- [crates/autopilot-tools/src/lib.rs](crates/autopilot-tools/src/lib.rs)
- [crates/autopilot-tools/src/visitor.rs](crates/autopilot-tools/src/visitor.rs)
- [crates/autopilot-tools/tests/launch_optimization_workflow_tool.rs](crates/autopilot-tools/tests/launch_optimization_workflow_tool.rs)
- [crates/autopilot-worker/src/worker.rs](crates/autopilot-worker/src/worker.rs)
- [crates/durable-tools/README.md](crates/durable-tools/README.md)
- [crates/durable-tools/src/executor.rs](crates/durable-tools/src/executor.rs)
- [crates/tensorzero-core/src/endpoints/internal/autopilot.rs](crates/tensorzero-core/src/endpoints/internal/autopilot.rs)
- [crates/tensorzero-node/lib/bindings/AutopilotStatus.ts](crates/tensorzero-node/lib/bindings/AutopilotStatus.ts)
- [crates/tensorzero-node/lib/bindings/SessionStatusDetail.ts](crates/tensorzero-node/lib/bindings/SessionStatusDetail.ts)
- [crates/tensorzero-node/lib/bindings/ToolCallAuthorizationStatus.ts](crates/tensorzero-node/lib/bindings/ToolCallAuthorizationStatus.ts)
- [crates/tensorzero-node/lib/bindings/ToolCallDecisionSource.ts](crates/tensorzero-node/lib/bindings/ToolCallDecisionSource.ts)

</details>



The Autopilot System is TensorZero's durable workflow execution engine designed for autonomous LLM-driven operations. It provides fault-tolerant task execution with checkpointing, recovery, and a rich set of built-in tools for inference, data management, optimization, and evaluation.

This document covers the autopilot architecture, tool system, durable execution model, and API. For information about the gateway that hosts the autopilot worker, see [Gateway Service](#3). For client SDK usage, see [Client Libraries](#6).

## Architecture Overview

The Autopilot System consists of components that work together to provide durable, autonomous workflow execution, bridging the gap between high-level agent logic and low-level platform operations.

```mermaid
graph TB
    subgraph "Client Layer"
        APClient["autopilot-client<br/>Sessions & Events API"]
    end

    subgraph "Tool Framework"
        DurableTools["durable-tools<br/>Tool Traits & Context"]
        DurableSpawn["durable-tools-spawn<br/>Task Spawning"]
        APTools["autopilot-tools<br/>50+ Built-in Tools"]
    end

    subgraph "Worker Runtime"
        APWorker["autopilot-worker<br/>Tool Execution"]
        Wrapper["ClientToolWrapper<br/>Result Publishing"]
        ToolExecutor["ToolExecutor<br/>Registration & Dispatch"]
    end

    subgraph "Durable Execution"
        DurableQueue["PostgreSQL-backed Queue"]
        Checkpoint["Checkpointing<br/>State Persistence"]
        Recovery["Fault Recovery<br/>Resume from Checkpoint"]
    end

    subgraph "Data Layer"
        Postgres[(PostgreSQL<br/>Task Queue & State)]
        ClickHouse[(ClickHouse<br/>Event History)]
    end

    subgraph "Integration"
        Gateway["Gateway App State<br/>Config & Clients"]
        TZClient["TensorZero Client<br/>Inference & Data Ops"]
    end

    APClient --> APWorker
    APTools --> DurableTools
    DurableTools --> DurableSpawn

    APWorker --> Wrapper
    APWorker --> ToolExecutor
    Wrapper --> APTools
    ToolExecutor --> DurableQueue

    DurableQueue --> Postgres
    DurableQueue --> Checkpoint
    Checkpoint --> Recovery

    ToolExecutor --> TZClient
    TZClient --> Gateway
    APClient --> ClickHouse
```

**Sources**: [crates/autopilot-client/src/client.rs:1-36](), [crates/autopilot-tools/src/lib.rs:1-45](), [crates/autopilot-worker/src/worker.rs:1-50]()

### Component Roles

| Component | Purpose | Key Types |
|-----------|---------|-----------|
| **autopilot-client** | HTTP client for sessions/events API | `AutopilotClient`, `GatewayEvent`, `AutopilotStatus` |
| **autopilot-tools** | Built-in tool definitions | `InferenceTool`, `FeedbackTool`, `ToolVisitor` |
| **autopilot-worker** | Tool execution with result publishing | `ClientTaskToolWrapper`, `ClientSimpleToolWrapper` |
| **durable-tools** | Tool framework and executor | `ToolMetadata`, `ToolExecutor`, `ToolContext` |

**Sources**: [crates/autopilot-client/src/client.rs:55-69](), [crates/autopilot-client/src/types/mod.rs:109-114](), [crates/autopilot-tools/src/lib.rs:46-72]()

## Durable Execution Engine

The durable execution engine provides fault-tolerant task execution with checkpointing and recovery. It ensures that long-running agent workflows can survive worker crashes or network interruptions.

For details, see [Durable Execution Engine](#7.1).

### Key Execution Traits
- **SimpleTool**: Synchronous, idempotent operations (e.g., fetching a config).
- **TaskTool**: Durable, long-running workflows that can be checkpointed and resumed.
- **ToolContext**: Provides tools with access to the database, TensorZero client, and the ability to spawn sub-tasks.

**Sources**: [crates/autopilot-tools/src/lib.rs:113-169](), [crates/durable-tools/src/executor.rs:12-15]()

## Tool System and Registry

The Autopilot includes 50+ built-in tools that allow an LLM agent to manage the entire TensorZero platform, from running evaluations to launching fine-tuning jobs.

For details, see [Tool System and Registry](#7.2).

### Built-in Tool Catalog (Selection)
- **Inference & Feedback**: `InferenceTool`, `FeedbackTool`, `GetFeedbackByVariantTool`.
- **Data Ops**: `CreateDatapointsTool`, `ListDatasetsTool`, `UploadDatasetTool`.
- **Optimization**: `LaunchOptimizationWorkflowTool`, `RunEvaluationTool`, `GepaTool`.
- **Platform**: `GetConfigTool`, `WriteConfigTool`, `ListInferencesTool`.

**Sources**: [crates/autopilot-tools/src/lib.rs:14-28](), [crates/autopilot-tools/src/lib.rs:78-104]()

## Sessions and Events API

The Autopilot API provides a conversation-based interface using sessions and events. This allows users or other agents to interact with the Autopilot, monitor its progress, and authorize sensitive tool calls.

For details, see [Sessions and Events API](#7.3).

### Session Status Lifecycle
The system tracks the state of an agent's progress through `AutopilotStatus`:

```mermaid
stateDiagram-v2
    [*] --> "Idle" : Session Created
    "Idle" --> "ServerSideProcessing" : User Message Received
    "ServerSideProcessing" --> "WaitingForToolCallAuthorization" : Sensitive Tool Triggered
    "WaitingForToolCallAuthorization" --> "ServerSideProcessing" : Approved
    "ServerSideProcessing" --> "WaitingForToolExecution" : Running Durable Task
    "WaitingForToolExecution" --> "ServerSideProcessing" : Task Finished
    "ServerSideProcessing" --> "Idle" : Final Response Sent
    "ServerSideProcessing" --> "Failed" : Error Occurred
```

**Sources**: [crates/autopilot-client/src/types/mod.rs:130-143](), [crates/tensorzero-node/lib/bindings/AutopilotStatus.ts:6-15]()

### Event Streaming and Authorization
- **SSE Stream**: The UI consumes events via Server-Sent Events (SSE) for real-time updates.
- **Manual Authorization**: Certain tools (e.g., `delete_datapoints`) are not whitelisted and require manual approval via the `Approve` button in the UI. The `ToolCallDecisionSource` enum indicates how a tool call was authorized [crates/tensorzero-node/lib/bindings/ToolCallDecisionSource.ts:3-7]().
- **Yolo Mode**: A toggle that allows automatic approval of all tool calls for faster iteration.

**Sources**: [crates/tensorzero-core/src/endpoints/internal/autopilot.rs:12-15](), [crates/autopilot-client/src/types/mod.rs:200-203](), [crates/tensorzero-node/lib/bindings/ToolCallDecisionSource.ts:3-7]()

## UI Integration

The TensorZero UI provides a specialized interface for interacting with Autopilot sessions, featuring an event stream that visualizes tool calls, results, and LLM thoughts.

```mermaid
graph TD
    subgraph "React UI Entities"
        SessionRoute["/autopilot/sessions/$session_id"]
        EventStream["EventStream.tsx"]
        ChatInput["ChatInput.tsx"]
        ToolCard["PendingToolCallCard.tsx"]
    end

    subgraph "Autopilot API (Rust)"
        ListEvents["GET /autopilot/sessions/{session_id}/events"]
        StreamEvents["GET /autopilot/sessions/{session_id}/events/stream"]
        CreateEvent["POST /autopilot/sessions/{session_id}/events"]
        Authorize["POST /autopilot/sessions/{session_id}/tool_calls/approve_all"]
    end

    SessionRoute --> ListEvents
    SessionRoute --> EventStream
    EventStream --> ToolCard
    ChatInput --> CreateEvent
    ToolCard --> Authorize
    SessionRoute --> StreamEvents
```

**Sources**: [crates/tensorzero-core/src/endpoints/internal/autopilot.rs:159-198](), [crates/autopilot-client/src/client.rs:269-274](), [crates/autopilot-client/src/client.rs:300-305]()

### Interaction Components
- **EventStream**: Renders the history of the session, including `ToolResult` and `UserMessage` blocks.
- **ChatInput**: Handles user message submission with idempotency support via `previous_user_message_event_id`.
- **PendingToolCallCard**: Displays tools awaiting authorization, showing arguments and providing `Approve`/`Reject` buttons.

**Sources**: [crates/autopilot-client/src/types/mod.rs:38-48](), [crates/autopilot-client/src/types/mod.rs:191-203](), [crates/tensorzero-core/src/endpoints/internal/autopilot.rs:46-54]()

---

# Page: Durable Execution Engine

# Durable Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/autopilot-tools/src/tools/prod/gepa.rs](crates/autopilot-tools/src/tools/prod/gepa.rs)
- [crates/autopilot-tools/tests/config_tools.rs](crates/autopilot-tools/tests/config_tools.rs)
- [crates/autopilot-tools/tests/datapoint_tools.rs](crates/autopilot-tools/tests/datapoint_tools.rs)
- [crates/autopilot-tools/tests/episode_tools.rs](crates/autopilot-tools/tests/episode_tools.rs)
- [crates/autopilot-tools/tests/feedback_tools.rs](crates/autopilot-tools/tests/feedback_tools.rs)
- [crates/autopilot-tools/tests/inference_tool.rs](crates/autopilot-tools/tests/inference_tool.rs)
- [crates/autopilot-tools/tests/run_evaluation_tool.rs](crates/autopilot-tools/tests/run_evaluation_tool.rs)
- [crates/autopilot-worker/src/wrapper.rs](crates/autopilot-worker/src/wrapper.rs)
- [crates/durable-tools/Cargo.toml](crates/durable-tools/Cargo.toml)
- [crates/durable-tools/src/error.rs](crates/durable-tools/src/error.rs)
- [crates/durable-tools/src/lib.rs](crates/durable-tools/src/lib.rs)
- [crates/durable-tools/src/run_evaluation.rs](crates/durable-tools/src/run_evaluation.rs)
- [crates/durable-tools/src/tensorzero_client/mod.rs](crates/durable-tools/src/tensorzero_client/mod.rs)
- [crates/durable-tools/src/tests.rs](crates/durable-tools/src/tests.rs)
- [crates/durable-tools/tests/integration.rs](crates/durable-tools/tests/integration.rs)
- [crates/tensorzero-core/tests/e2e/endpoints/internal/action.rs](crates/tensorzero-core/tests/e2e/endpoints/internal/action.rs)
- [crates/tensorzero-node/lib/bindings/RunEvaluationParams.ts](crates/tensorzero-node/lib/bindings/RunEvaluationParams.ts)
- [crates/tensorzero-node/lib/bindings/ToolFailure.ts](crates/tensorzero-node/lib/bindings/ToolFailure.ts)
- [crates/tensorzero-optimizers/src/gepa/sequential/mod.rs](crates/tensorzero-optimizers/src/gepa/sequential/mod.rs)
- [crates/tensorzero-types/src/tool_error.rs](crates/tensorzero-types/src/tool_error.rs)
- [crates/tensorzero-types/src/tool_failure.rs](crates/tensorzero-types/src/tool_failure.rs)
- [crates/tensorzero-types/src/tool_handle.rs](crates/tensorzero-types/src/tool_handle.rs)

</details>



The Durable Execution Engine provides reliable, fault-tolerant execution for long-running workflows in TensorZero's Autopilot system. It enables tools to execute for hours or days while surviving crashes, network failures, and gateway restarts through checkpointing and automatic retry. The engine uses PostgreSQL as a persistent task queue and provides two execution models: `TaskTool` for complex workflows that can spawn subtasks and checkpoint progress, and `SimpleTool` for stateless operations.

## Architecture Overview

Title: **Durable Execution Engine Layers**

```mermaid
graph TB
    subgraph "Gateway Process"
        GatewayMain["gateway/src/main.rs<br/>spawn_autopilot_worker()"]
        AutopilotWorkerHandle["AutopilotWorkerHandle"]
    end
    
    subgraph "Autopilot Worker Layer"
        AutopilotWorkerConfig["AutopilotWorkerConfig"]
        ToolExecutor["ToolExecutor"]
        ClientTaskToolWrapper["ClientTaskToolWrapper<T>"]
        ClientSimpleToolWrapper["ClientSimpleToolWrapper<T>"]
    end
    
    subgraph "Durable Tools Framework"
        TaskToolTrait["TaskTool trait"]
        SimpleToolTrait["SimpleTool trait"]
        ToolContext["ToolContext<br/>step(), call_tool(), spawn_tool()"]
        SimpleToolContext["SimpleToolContext<br/>pool(), inference()"]
        ToolRegistry["ToolRegistry"]
    end
    
    subgraph "Durable Core"
        DurableClient["DurableClient<br/>Durable<ToolAppState>"]
        TaskContext["TaskContext"]
        PostgresQueue["PostgreSQL Task Queue"]
    end
    
    subgraph "TensorZero Client"
        EmbeddedClient["EmbeddedClient"]
        TensorZeroClientTrait["TensorZeroClient trait"]
    end
    
    GatewayMain --> AutopilotWorkerHandle
    AutopilotWorkerHandle --> AutopilotWorkerConfig
    AutopilotWorkerConfig --> ToolExecutor
    ToolExecutor --> ClientTaskToolWrapper
    ToolExecutor --> ClientSimpleToolWrapper
    ToolExecutor --> ToolRegistry
    
    ClientTaskToolWrapper --> TaskToolTrait
    ClientSimpleToolWrapper --> SimpleToolTrait
    
    TaskToolTrait --> ToolContext
    SimpleToolTrait --> SimpleToolContext
    
    ToolContext --> DurableClient
    SimpleToolContext --> DurableClient
    DurableClient --> TaskContext
    TaskContext --> PostgresQueue
    
    ToolContext --> TensorZeroClientTrait
    SimpleToolContext --> TensorZeroClientTrait
    TensorZeroClientTrait --> EmbeddedClient
```

**Sources:** [crates/gateway/src/main.rs:21-22](), [crates/durable-tools/src/context.rs:23-38](), [crates/durable-tools/src/lib.rs:1-10]()

## Tool Execution Models

The durable execution engine provides two execution models for tools, each with different capabilities and guarantees:

### TaskTool: Full Durable Workflows

`TaskTool` is the trait for complex, long-running workflows that need checkpointing and the ability to spawn subtasks. Tools implementing `TaskTool` receive a `ToolContext` which provides access to durable primitives.

```rust
#[async_trait]
pub trait TaskTool: ToolMetadata {
    type ExtraState: Clone + Send + Sync + 'static = ();
    
    async fn execute(
        &self,
        llm_params: Self::LlmParams,
        side_info: Self::SideInfo,
        ctx: &mut ToolContext,
    ) -> ToolResult<Self::Output>;
}
```

An example of a `TaskTool` is the `GepaTool` which implements the GEPA algorithm with checkpointed sub-steps for each major operation (setup, initial evaluation, per-iteration eval/mutate/update). Each of these operations is wrapped in a `ctx.step()` call for fine-grained checkpointing. [crates/autopilot-tools/src/tools/prod/gepa.rs:1-10]()

```rust
// From a TaskTool implementation
async fn execute(&self, params: Params, _: (), ctx: &mut ToolContext) -> ToolResult<Output> {
    // Checkpointed operation
    let data = ctx.step("fetch_data", params.clone(), |p, state| async {
        // Implementation
    }).await?;
    
    Ok(data)
}
```

**Sources:** [crates/durable-tools/src/task_tool.rs:1-10](), [crates/durable-tools/src/context.rs:194-209](), [crates/durable-tools/src/tests.rs:127-139]()

### SimpleTool: Lightweight Operations

`SimpleTool` is the trait for stateless operations that execute within a single checkpointed step of a parent `TaskTool`. Tools implementing `SimpleTool` receive a `SimpleToolContext` which provides database access and TensorZero operations but cannot checkpoint internally.

```rust
#[async_trait]
pub trait SimpleTool: ToolMetadata {
    async fn execute(
        llm_params: Self::LlmParams,
        side_info: Self::SideInfo,
        ctx: SimpleToolContext<'_>,
        idempotency_key: &str,
    ) -> ToolResult<Self::Output>;
}
```

An example of a `SimpleTool` is `RunEvaluationTool`, which executes an evaluation and publishes the result. [crates/autopilot-tools/tests/run_evaluation_tool.rs:103-104]()

**Sources:** [crates/durable-tools/src/simple_tool.rs:1-10](), [crates/durable-tools/src/tests.rs:75-86]()

### Comparison Table

| Feature | TaskTool | SimpleTool |
|---------|----------|------------|
| Checkpointing | Yes, via `ctx.step()` | No (runs in parent's step) |
| Call other tools | Yes, via `ctx.call_tool()` | No |
| Spawn subtasks | Yes, via `ctx.spawn_tool()` | No |
| Database access | Yes, via `ctx.pool()` | Yes, via `ctx.pool()` |
| TensorZero operations | Yes, via `ctx.client()` | Yes, via `ctx.inference()` |
| Execution overhead | Higher (multiple DB writes) | Lower (single DB write) |

**Sources:** [crates/durable-tools/src/context.rs:194-215](), [crates/durable-tools/src/context.rs:152-154]()

## Core Components

### PostgreSQL Task Queue

The durable execution engine uses PostgreSQL as its backing store for task state. The gateway checks for correct PostgreSQL configuration (including extensions like `pg_cron` and `pgvector`) during startup if Autopilot is enabled. The `durable` crate's `MIGRATOR` is used to manage the database schema for durable tasks. [crates/autopilot-tools/tests/run_evaluation_tool.rs:8](), [crates/durable-tools/tests/integration.rs:13]()

**Sources:** [crates/gateway/src/main.rs:27-31](), [crates/gateway/src/main.rs:111-121]()

### Durable Crate

The engine builds upon the `durable` crate, which provides the core state machine for task execution. `ToolAppState` is the primary state container passed to all tools via durable's state parameter. [crates/durable-tools/src/context.rs:23-38]()

**Sources:** [crates/durable-tools/src/context.rs:23-38](), [crates/durable-tools/Cargo.toml:16]()

### EmbeddedClient

The `EmbeddedClient` allows tasks running in the Autopilot Worker to invoke TensorZero operations (inference, feedback, etc.) without making HTTP requests, reducing latency and overhead. This client implements the `TensorZeroClient` trait. [crates/durable-tools/src/tensorzero_client/mod.rs:118-126]()

Title: **Embedded Client Data Flow**

```mermaid
graph LR
    Task["Durable Task"] --> ToolImpl["Tool Implementation"]
    ToolImpl --> EmbeddedClient["EmbeddedClient<br/>durable-tools"]
    EmbeddedClient --> AppState["AppStateData<br/>Config, DB connections"]
    EmbeddedClient --> InferenceLogic["tensorzero-core<br/>Inference logic"]
```

**Sources:** [crates/durable-tools/src/tensorzero_client/mod.rs:42](), [crates/durable-tools/src/tensorzero_client/mod.rs:1-10]()

### Checkpointing with ToolContext

The `ToolContext` provides checkpointing through the `step()` method. If the worker crashes, the task resumes from the last completed step. The `ToolContext::step` method takes a step name, parameters, and an asynchronous closure to execute. [crates/durable-tools/src/context.rs:194-209]()

Title: **Checkpointed Step Execution**

```mermaid
sequenceDiagram
    participant Tool as "TaskTool::execute()"
    participant Context as "ToolContext"
    participant Durable as "Durable<ToolAppState>"
    participant DB as "PostgreSQL"
    
    Tool->>Context: step("step_name", params, closure)
    Context->>Durable: Check if step already completed
    Durable->>DB: SELECT result WHERE step_name = ?
    
    alt Step already completed
        DB-->>Durable: Cached result
        Durable-->>Context: Return cached result
        Context-->>Tool: Result (no re-execution)
    else Step not yet completed
        Durable-->>Context: Execute closure
        Context->>Context: closure(params, state)
        Context-->>Durable: Result
        Durable->>DB: INSERT step result
        DB-->>Durable: Committed
        Durable-->>Context: Result
        Context-->>Tool: Result
    end
```

**Sources:** [crates/durable-tools/src/context.rs:194-209](), [crates/durable-tools/src/error.rs:15-27]()

## Fault Tolerance and Error Handling

The engine distinguishes between different types of errors to determine retry behavior. `ToolError` wraps `NonControlToolError` and `TaskError` from the durable framework. [crates/durable-tools/src/error.rs:4-6]()

### Retryability Invariants

Transient failures (like timeouts or network errors in a `step`) are retryable, while validation or serialization errors are not. The system maintains an invariant that retryability is preserved through the round-trip between `TaskError` and `ToolError`. The `round_trip` function in `durable-tools/src/error.rs` tests this critical invariant. [crates/durable-tools/src/error.rs:15-27]()

**Sources:** [crates/durable-tools/src/error.rs:15-48](), [crates/tensorzero-types/src/tool_failure.rs:1-10]()

### Timeout Management

Each tool has a configurable timeout defined in its `ToolMetadata` implementation. For example, `EchoSimpleTool` has a timeout of 10 seconds, while `EchoTaskTool` has a timeout of 60 seconds. [crates/durable-tools/src/tests.rs:53-54](), [crates/durable-tools/src/tests.rs:106-107]() The `GepaTool` has a significantly longer timeout of 24 hours (86400 seconds) due to its nature as a long-running optimization task. [crates/autopilot-tools/src/tools/prod/gepa.rs:81]()

**Sources:** [crates/durable-tools/src/tests.rs:53-54](), [crates/autopilot-tools/src/tools/prod/gepa.rs:81]()

## Initialization

The Autopilot worker is initialized in the gateway's main loop. It requires a PostgreSQL connection and an Autopilot worker configuration. The `ToolExecutorBuilder` is used to construct the `ToolExecutor`, which registers all available tools. [crates/durable-tools/src/lib.rs:195]()

**Sources:** [crates/gateway/src/main.rs:21](), [crates/gateway/src/main.rs:150-176]()

---

# Page: Tool System and Registry

# Tool System and Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/autopilot-tools/src/lib.rs](crates/autopilot-tools/src/lib.rs)
- [crates/autopilot-tools/src/tools/prod/feedback.rs](crates/autopilot-tools/src/tools/prod/feedback.rs)
- [crates/autopilot-tools/src/tools/prod/get_datapoints.rs](crates/autopilot-tools/src/tools/prod/get_datapoints.rs)
- [crates/autopilot-tools/src/tools/prod/get_feedback_by_target_id.rs](crates/autopilot-tools/src/tools/prod/get_feedback_by_target_id.rs)
- [crates/autopilot-tools/src/tools/prod/get_feedback_by_variant.rs](crates/autopilot-tools/src/tools/prod/get_feedback_by_variant.rs)
- [crates/autopilot-tools/src/tools/prod/get_variant_statistics.rs](crates/autopilot-tools/src/tools/prod/get_variant_statistics.rs)
- [crates/autopilot-tools/src/tools/prod/inference.rs](crates/autopilot-tools/src/tools/prod/inference.rs)
- [crates/autopilot-tools/src/tools/prod/list_episodes.rs](crates/autopilot-tools/src/tools/prod/list_episodes.rs)
- [crates/autopilot-tools/src/tools/prod/run_evaluation.rs](crates/autopilot-tools/src/tools/prod/run_evaluation.rs)
- [crates/autopilot-tools/src/tools/prod/upload_dataset.rs](crates/autopilot-tools/src/tools/prod/upload_dataset.rs)
- [crates/autopilot-tools/src/tools/prod/write_config.rs](crates/autopilot-tools/src/tools/prod/write_config.rs)
- [crates/autopilot-tools/src/visitor.rs](crates/autopilot-tools/src/visitor.rs)
- [crates/autopilot-tools/tests/launch_optimization_workflow_tool.rs](crates/autopilot-tools/tests/launch_optimization_workflow_tool.rs)
- [crates/autopilot-worker/src/worker.rs](crates/autopilot-worker/src/worker.rs)
- [crates/durable-tools/README.md](crates/durable-tools/README.md)
- [crates/durable-tools/src/context.rs](crates/durable-tools/src/context.rs)
- [crates/durable-tools/src/executor.rs](crates/durable-tools/src/executor.rs)
- [crates/tensorzero-node/lib/bindings/FeedbackToolParams.ts](crates/tensorzero-node/lib/bindings/FeedbackToolParams.ts)
- [crates/tensorzero-node/lib/bindings/GetVariantStatisticsToolParams.ts](crates/tensorzero-node/lib/bindings/GetVariantStatisticsToolParams.ts)
- [crates/tensorzero-node/lib/bindings/RunEvaluationToolParams.ts](crates/tensorzero-node/lib/bindings/RunEvaluationToolParams.ts)
- [crates/tensorzero-types/src/lib.rs](crates/tensorzero-types/src/lib.rs)
- [crates/ts-executor-pool/src/error.rs](crates/ts-executor-pool/src/error.rs)
- [crates/ts-executor-pool/src/inference.rs](crates/ts-executor-pool/src/inference.rs)
- [crates/ts-executor-pool/src/lib.rs](crates/ts-executor-pool/src/lib.rs)
- [crates/ts-executor-pool/src/llm_query.rs](crates/ts-executor-pool/src/llm_query.rs)
- [crates/ts-executor-pool/src/runtime/mod.rs](crates/ts-executor-pool/src/runtime/mod.rs)
- [crates/ts-executor-pool/src/runtime/ops.rs](crates/ts-executor-pool/src/runtime/ops.rs)
- [crates/ts-executor-pool/src/tensorzero_client.rs](crates/ts-executor-pool/src/tensorzero_client.rs)
- [crates/ts-executor-pool/src/tool_result.rs](crates/ts-executor-pool/src/tool_result.rs)

</details>



This document covers the tool system architecture in TensorZero's Autopilot, including tool trait definitions, registry management, execution orchestration, and the 50+ built-in production tools. The tool system provides abstractions for defining durable, checkpointed operations that can be called by LLMs or composed together programmatically.

For information about the durable execution engine that powers tool execution, see [Durable Execution Engine](#7.1). For details on the Autopilot API and sessions, see [Sessions and Events API](#7.3).

## Overview

The tool system consists of three major layers:

1.  **Tool Definition Layer** - Trait-based system for defining tools with metadata and execution logic via `TaskTool` and `SimpleTool` traits.
2.  **Tool Registry & Orchestration** - Dynamic registration using a visitor pattern, validation, and execution management via `ToolRegistry` and `ToolExecutor`.
3.  **TensorZero Client Abstraction** - Unified `TensorZeroClient` interface for tools to access TensorZero operations (inference, feedback, datasets, evaluation, optimization).

The system supports two tool types: **TaskTools** for complex, durable operations with checkpointing, and **SimpleTools** for lightweight, stateless operations. All tools are defined via traits and dynamically registered in a type-erased registry.

Sources: [crates/durable-tools/src/lib.rs:1-20](), [crates/autopilot-tools/src/lib.rs:1-44]()

## Tool Trait Hierarchy

```mermaid
graph TB
    subgraph "Core Traits"
        ToolMetadata["ToolMetadata<br/>name, description, params schema"]
        TaskTool["TaskTool<br/>execute(ctx: &mut ToolContext)"]
        SimpleTool["SimpleTool<br/>execute(ctx: SimpleToolContext)"]
    end
    
    subgraph "Type Parameters"
        LlmParams["LlmParams<br/>(JsonSchema, visible to LLM)"]
        SideInfo["SideInfo<br/>(hidden from LLM)"]
        Output["Output<br/>(serializable result)"]
    end
    
    subgraph "Execution Contexts"
        ToolContext["ToolContext<br/>- step() checkpointing<br/>- call_tool() composition<br/>- client() access<br/>- database pool"]
        SimpleToolContext["SimpleToolContext<br/>- client() access<br/>- database pool<br/>- idempotency_key"]
    end
    
    subgraph "Type Erasure"
        ErasedTool["ErasedTool trait<br/>- name(), description()<br/>- parameters_schema()<br/>- validate_params()"]
        ErasedSimpleTool["ErasedSimpleTool trait<br/>- execute_erased(json)"]
    end
    
    TaskTool --> ToolMetadata
    SimpleTool --> ToolMetadata
    ToolMetadata --> LlmParams
    ToolMetadata --> SideInfo
    ToolMetadata --> Output
    
    TaskTool --> ToolContext
    SimpleTool --> SimpleToolContext
    
    SimpleTool -.implements.-> ErasedSimpleTool
    ErasedSimpleTool --> ErasedTool
```

**Tool Trait Hierarchy: Core traits, type parameters, and type erasure for dynamic tool management**

The trait hierarchy separates tool metadata from execution logic. All tools implement `ToolMetadata` which defines three associated types:

*   **LlmParams**: Parameters generated by the LLM (must implement `JsonSchema` for schema generation).
*   **SideInfo**: Internal context passed at spawn time, hidden from the LLM (e.g., `AutopilotSideInfo`).
*   **Output**: The serializable result type returned by the tool.

Tools then implement either `TaskTool` or `SimpleTool` for execution. The registry uses type-erased trait objects (`ErasedTool`, `ErasedSimpleTool`) to store tools with heterogeneous types in a unified collection.

Sources: [crates/autopilot-tools/src/tools/prod/run_evaluation.rs:85-104](), [crates/autopilot-tools/src/tools/prod/inference.rs:53-72](), [crates/autopilot-worker/src/wrapper.rs:61-91]()

### ToolMetadata Trait

The `ToolMetadata` trait provides the foundation for all tools. It includes methods for returning the tool's name, description, and JSON schema for parameters.

Sources: [crates/autopilot-tools/src/tools/prod/run_evaluation.rs:102-120](), [crates/autopilot-tools/src/tools/prod/inference.rs:70-162]()

### TaskTool Trait

`TaskTool` provides full durable execution capabilities. The `execute` method takes a mutable `ToolContext`, which allows for checkpointing operations via `ctx.step`.

Sources: [crates/autopilot-worker/src/wrapper.rs:94-139](), [crates/autopilot-tools/src/tools/prod/upload_dataset.rs:174-200]()

### SimpleTool Trait

`SimpleTool` provides a lightweight execution model. It uses `SimpleToolContext`, which lacks the checkpointing capabilities of `ToolContext` but provides access to the database and `TensorZeroClient`.

Sources: [crates/autopilot-tools/src/tools/prod/run_evaluation.rs:194-233](), [crates/autopilot-tools/src/tools/prod/inference.rs:174-213]()

## Tool Registry and Visitor Pattern

The TensorZero Autopilot system uses a **Visitor Pattern** to register and collect tools. This ensures a single source of truth for all tools across different execution environments (local vs. remote).

```mermaid
graph TB
    subgraph "Registry Logic"
        ForEach["for_each_tool(visitor)"]
        ToolVisitor["ToolVisitor Trait<br/>visit_task_tool&lt;T&gt;<br/>visit_simple_tool&lt;T&gt;"]
    end

    subgraph "Implementations"
        Collector["ToolNameCollector<br/>collects HashSet&lt;String&gt;"]
        LocalVisitor["LocalToolVisitor<br/>registers with ToolExecutorBuilder"]
    end

    subgraph "Tool Entities"
        Inference["InferenceTool"]
        Feedback["FeedbackTool"]
        Eval["RunEvaluationTool"]
        Opt["LaunchOptimizationWorkflowTool"]
        Config["WriteConfigTool"]
    end

    ForEach --> ToolVisitor
    ToolVisitor -.-> Collector
    ToolVisitor -.-> LocalVisitor
    ForEach -.visits.-> Inference
    ForEach -.visits.-> Feedback
    ForEach -.visits.-> Eval
    ForEach -.visits.-> Opt
    ForEach -.visits.-> Config
```

**Natural Language to Code Entity Mapping: Registry System**

| Natural Language Concept | Code Entity | File Reference |
| :--- | :--- | :--- |
| Single source of truth | `for_each_tool` | [crates/autopilot-tools/src/lib.rs:170]() |
| Registration Interface | `ToolVisitor` | [crates/autopilot-tools/src/visitor.rs:11]() |
| Tool Discovery | `collect_tool_names` | [crates/autopilot-tools/src/lib.rs:68]() |
| Production Tool List | `default_whitelisted_tool_names` | [crates/autopilot-tools/src/lib.rs:78]() |

The `for_each_tool` function [crates/autopilot-tools/src/lib.rs:170-210]() is the central point for enumerating all available tools. It accepts any type implementing the `ToolVisitor` trait [crates/autopilot-tools/src/visitor.rs:34-61]().

Two primary implementations of `ToolVisitor` are:
*   `ToolNameCollector` [crates/autopilot-tools/src/visitor.rs:67-117](): Used to gather the names of all tools, for example, to determine which tools are available for LLM agents.
*   `LocalToolVisitor` [crates/autopilot-worker/src/worker.rs:151-186](): Used by the `AutopilotWorker` to register actual tool instances with the `ToolExecutorBuilder` for local execution.

Sources: [crates/autopilot-tools/src/lib.rs:57-104](), [crates/autopilot-tools/src/lib.rs:170-210](), [crates/autopilot-tools/src/visitor.rs:11-117](), [crates/autopilot-worker/src/worker.rs:151-186]()

## Built-in Production Tools

TensorZero includes 50+ built-in tools. Key categories include:

### Inference and Evaluation
*   **InferenceTool**: Calls TensorZero inference endpoint, optionally with a historical config snapshot. [crates/autopilot-tools/src/tools/prod/inference.rs:51]()
*   **RunEvaluationTool**: Runs evaluations on datasets and returns statistics (mean, stderr, count). [crates/autopilot-tools/src/tools/prod/run_evaluation.rs:83]()
*   **GetVariantStatisticsTool**: Aggregates usage, cost, and latency quantiles by variant. [crates/autopilot-tools/src/tools/prod/get_variant_statistics.rs:37]()

### Data and Dataset Management
*   **CreateDatapointsTool**: Creates new datapoints. [crates/autopilot-tools/src/lib.rs:16]()
*   **UploadDatasetTool**: Streams a dataset to S3 as Parquet using multipart upload. [crates/autopilot-tools/src/tools/prod/upload_dataset.rs:74]()
*   **CreateDatapointsFromInferencesTool**: Curates datasets from production inference logs. [crates/autopilot-tools/src/lib.rs:17]()

### Optimization and Configuration
*   **LaunchOptimizationWorkflowTool**: Launches durable optimization jobs like fine-tuning or GEPA. [crates/autopilot-tools/src/lib.rs:23]()
*   **WriteConfigTool**: Writes configuration snapshots to storage. [crates/autopilot-tools/src/tools/prod/write_config.rs:41]()
*   **GEPATool**: Executes the Genetic Evolutionary Pareto Algorithm for prompt optimization. [crates/autopilot-tools/src/lib.rs:98]()

Sources: [crates/autopilot-tools/src/lib.rs:12-44](), [crates/autopilot-tools/src/tools/prod/run_evaluation.rs:23-67]()

## Tool Wrapping and Result Publishing

Autopilot uses wrappers to add durability and observability to standard tools.

```mermaid
graph LR
    subgraph "Execution Wrapper"
        Wrapper["ClientTaskToolWrapper&lt;T&gt;"]
        Inner["Inner Tool T"]
    end

    subgraph "Durable Steps"
        ExecStep["step: 'execute'"]
        PubStep["step: 'publish_result'"]
    end

    subgraph "API Gateway"
        T0Client["TensorZeroClient"]
        EventAPI["create_autopilot_event"]
    end

    Wrapper --> Inner
    Inner --> ExecStep
    ExecStep --> PubStep
    PubStep --> T0Client
    T0Client --> EventAPI
```

**Natural Language to Code Entity Mapping: Tool Wrapping**

| Natural Language Concept | Code Entity | File Reference |
| :--- | :--- | :--- |
| Task Tool Wrapper | `ClientTaskToolWrapper` | [crates/autopilot-worker/src/wrapper.rs:43]() |
| Simple Tool Wrapper | `ClientSimpleToolWrapper` | [crates/autopilot-worker/src/wrapper.rs:207]() |
| Result Publishing | `publish_result` | [crates/autopilot-worker/src/wrapper.rs:151]() |
| Side Information | `AutopilotSideInfo` | [crates/autopilot-worker/src/wrapper.rs:16]() |

The `ClientTaskToolWrapper` intercepts the tool's execution and ensures that the outcome (Success or Failure) is published back to the Autopilot API via a checkpointed step. This ensures that even if a tool completes its work but the worker crashes before reporting back, the result is reliably delivered upon restart.

Sources: [crates/autopilot-worker/src/wrapper.rs:105-139](), [crates/autopilot-worker/src/wrapper.rs:151-194]()

## BIP39 UUID Substitution System

The TensorZero tool system incorporates a BIP39-based UUID substitution mechanism to make UUIDs more LLM-friendly. LLMs often struggle with long, alphanumeric UUIDs, which can lead to errors in tool calls. By substituting these UUIDs with short, memorable BIP39 mnemonics, the system improves the reliability of LLM interactions.

This substitution happens automatically during the `llm_query` process within the Deno runtime.

```mermaid
graph TD
    LLMInput["LLM Input (Prompt)"] --> Preprocess["preprocess_message()"]
    Preprocess --> UuidSubstituter["UuidSubstituter<br/>(Maps UUIDs to BIP39 words)"]
    UuidSubstituter --> SubstitutedInput["Substituted Input (BIP39 words)"]
    SubstitutedInput --> InferenceCall["TensorZeroClient::inference()"]
    InferenceCall --> LLMOutput["LLM Output (Response)"]
    LLMOutput --> Postprocess["postprocess_response()"]
    Postprocess --> OriginalUuids["Response with Original UUIDs"]
```

**UUID Substitution Data Flow**

1.  **Preprocessing**: Before sending a prompt to the LLM, the `preprocess_message` function [crates/ts-executor-pool/src/inference.rs:39]() identifies any UUIDs in the input messages. These UUIDs are then replaced with short, human-readable BIP39 mnemonic words. A `UuidSubstituter` [crates/ts-executor-pool/src/inference.rs:35]() maintains the mapping between original UUIDs and their substituted forms.
2.  **Inference**: The LLM receives the prompt with BIP39-substituted identifiers, which are easier for it to process and reproduce accurately in tool calls.
3.  **Postprocessing**: After the LLM generates a response, the `postprocess_response` function [crates/ts-executor-pool/src/inference.rs:53]() uses the `UuidSubstituter` to revert the BIP39 words back to their original UUIDs. This ensures that the system receives valid UUIDs for subsequent operations.

This system is crucial for the `llm_query` operation [crates/ts-executor-pool/src/llm_query.rs:35-44](), which is used by the Deno runtime to invoke LLM inference from JavaScript. The `run_inference_inner` function [crates/ts-executor-pool/src/inference.rs:30-61]() orchestrates this substitution process.

Sources: [crates/ts-executor-pool/src/inference.rs:10-61](), [crates/ts-executor-pool/src/llm_query.rs:35-44](), [crates/tensorzero-types/src/lib.rs:117-122]()

## Evaluation and Optimization Integration

Tools like `RunEvaluationTool` and `LaunchOptimizationWorkflowTool` bridge the gap between the Autopilot agent and the core TensorZero learning flywheel.

### RunEvaluationTool Implementation
The `RunEvaluationTool` accepts parameters like `concurrency`, `precision_targets` for adaptive stopping, and `inference_cache` settings. It communicates with the gateway's internal action endpoint.

Sources: [crates/autopilot-tools/src/tools/prod/run_evaluation.rs:23-67](), [crates/autopilot-tools/tests/run_evaluation_tool.rs:78-92]()

### Optimization Workflows
Optimization tools like `GEPA` (Genetic Evolutionary Pareto Algorithm) handle complex multi-step processes:
1.  Validating examples.
2.  Creating temporary evaluation datasets.
3.  Evaluating baseline variants.
4.  Iteratively mutating and filtering variants based on a Pareto frontier.

Sources: [crates/tensorzero-optimizers/src/gepa/sequential/mod.rs:60-155](), [crates/tensorzero-optimizers/src/gepa/sequential/mod.rs:160-172]()

---

# Page: Sessions and Events API

# Sessions and Events API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/autopilot-client/src/client.rs](crates/autopilot-client/src/client.rs)
- [crates/autopilot-client/src/types/mod.rs](crates/autopilot-client/src/types/mod.rs)
- [crates/tensorzero-core/src/endpoints/internal/autopilot.rs](crates/tensorzero-core/src/endpoints/internal/autopilot.rs)
- [crates/tensorzero-node/lib/bindings/AutopilotStatus.ts](crates/tensorzero-node/lib/bindings/AutopilotStatus.ts)
- [crates/tensorzero-node/lib/bindings/SessionStatusDetail.ts](crates/tensorzero-node/lib/bindings/SessionStatusDetail.ts)
- [crates/tensorzero-node/lib/bindings/ToolCallAuthorizationStatus.ts](crates/tensorzero-node/lib/bindings/ToolCallAuthorizationStatus.ts)
- [crates/tensorzero-node/lib/bindings/ToolCallDecisionSource.ts](crates/tensorzero-node/lib/bindings/ToolCallDecisionSource.ts)
- [ui/app/components/autopilot/ChatInput.tsx](ui/app/components/autopilot/ChatInput.tsx)
- [ui/app/components/autopilot/EventStream.tsx](ui/app/components/autopilot/EventStream.tsx)
- [ui/app/components/autopilot/PendingToolCallCard.tsx](ui/app/components/autopilot/PendingToolCallCard.tsx)
- [ui/app/components/feedback/HumanFeedbackButton.tsx](ui/app/components/feedback/HumanFeedbackButton.tsx)
- [ui/app/components/ui/AnimatedEllipsis.tsx](ui/app/components/ui/AnimatedEllipsis.tsx)
- [ui/app/components/ui/DotSeparator.tsx](ui/app/components/ui/DotSeparator.tsx)
- [ui/app/components/ui/FadeGradient.tsx](ui/app/components/ui/FadeGradient.tsx)
- [ui/app/components/ui/button.tsx](ui/app/components/ui/button.tsx)
- [ui/app/context/feature-flags.tsx](ui/app/context/feature-flags.tsx)
- [ui/app/hooks/use-manual-authorization.ts](ui/app/hooks/use-manual-authorization.ts)
- [ui/app/hooks/useAutopilotEventStream.ts](ui/app/hooks/useAutopilotEventStream.ts)
- [ui/app/hooks/useElementHeight.ts](ui/app/hooks/useElementHeight.ts)
- [ui/app/routes/autopilot/sessions/$session_id/route.tsx](ui/app/routes/autopilot/sessions/$session_id/route.tsx)
- [ui/app/utils/autopilot/authorize.ts](ui/app/utils/autopilot/authorize.ts)
- [ui/app/utils/autopilot/types.ts](ui/app/utils/autopilot/types.ts)
- [ui/app/utils/feature_flags.server.ts](ui/app/utils/feature_flags.server.ts)
- [ui/e2e_tests/autopilot/autopilot.spec.ts](ui/e2e_tests/autopilot/autopilot.spec.ts)

</details>



The Sessions and Events API provides the interface for interacting with TensorZero's Autopilot system. It manages conversational sessions, event creation, and real-time event streaming via Server-Sent Events (SSE). This system enables human-in-the-loop interactions, tool call authorization, and multi-step agent orchestration.

---

## Core Concepts

The API is organized around three primary entities defined in `autopilot-client::types`:

- **`Session`**: Represents a durable conversation or execution context. It tracks metadata like `deployment_id`, `tensorzero_version`, and the `status` of the Autopilot agent [crates/autopilot-client/src/types/mod.rs:76-91]().
- **`Event`**: An immutable occurrence within a session. Each event has a unique UUID v7 and a payload describing its nature (e.g., a message, a tool call, or a status update) [crates/autopilot-client/src/types/mod.rs:107-114]().
- **`AutopilotStatus`**: Represents the current state of the session from a UX perspective (e.g., `idle`, `waiting_for_tool_call_authorization`, `server_side_processing`) [crates/autopilot-client/src/types/mod.rs:130-143]().

### System Architecture

The following diagram shows how the Gateway proxies Autopilot requests and how the UI consumes the resulting event stream.

```mermaid
graph TB
    subgraph "UI (React)"
        Route["ui/app/routes/autopilot/sessions/$session_id/route.tsx"]
        StreamHook["ui/app/hooks/useAutopilotEventStream.ts"]
        ChatInput["ui/app/components/autopilot/ChatInput.tsx"]
        EventStream["ui/app/components/autopilot/EventStream.tsx"]
    end
    
    subgraph "Gateway (Rust)"
        Router["crates/tensorzero-core/src/endpoints/internal/autopilot.rs"]
        Core["create_event() / list_events()"]
        DB["ResolveUuidQueries"]
    end
    
    subgraph "Autopilot Server"
        AP["Autopilot API"]
    end

    ChatInput -- "POST /api/autopilot/sessions/:id/events/message" --> Router
    Router -- "Proxies" --> AP
    StreamHook -- "GET /api/autopilot/sessions/:id/events/stream (SSE)" --> Router
    Router -- "Proxies" --> AP
    Route -- "list_events()" --> Router
    Router -- "resolve_uuids()" --> DB
    EventStream -- "Renders" --> StreamHook
```
Sources: [crates/tensorzero-core/src/endpoints/internal/autopilot.rs:1-30](), [ui/app/routes/autopilot/sessions/$session_id/route.tsx:93-165](), [ui/app/components/autopilot/EventStream.tsx:83-97]()

---

## Event Types and Payloads

Events are the primary data unit in Autopilot. The `GatewayEventPayload` enum defines the possible types of events visible to clients [crates/autopilot-client/src/types/mod.rs:218-232]().

### Event Payload Structure

```mermaid
classDiagram
    class GatewayEvent {
        +Uuid id
        +Uuid session_id
        +DateTime created_at
        +GatewayEventPayload payload
    }
    class GatewayEventPayload {
        <<enumeration>>
        Message
        ToolCall
        ToolCallAuthorization
        ToolResult
        UserQuestions
        UserQuestionsAnswers
        StatusUpdate
        Visualization
    }
    GatewayEvent *-- GatewayEventPayload
```
Sources: [crates/autopilot-client/src/types/mod.rs:107-114](), [crates/autopilot-client/src/types/mod.rs:218-232]()

### Key Payload Details

- **Message**: Contains `role` and `content`. Autopilot restricts content to `Text` blocks only [crates/autopilot-client/src/types/mod.rs:32-48]().
- **ToolCall**: Contains the tool `name`, `arguments`, and `side_info`. For example, a `write_config` tool call is used to modify the platform configuration [ui/app/components/autopilot/EventStream.tsx:169-189]().
- **ToolCallAuthorization**: Captures whether a tool call was `approved` or `rejected`. It includes the `source` (e.g., `ui`, `automatic`, or `whitelist`) [crates/autopilot-client/src/types/mod.rs:192-203]().
- **UserQuestions**: Allows the agent to pause and ask the user for information using `multiple_choice` or `free_response` formats [crates/autopilot-client/src/types/mod.rs:300-309]().
- **Visualization**: Specialized events for rendering rich UI components, such as `top_k_evaluation` results or variant performance charts [ui/app/components/autopilot/EventStream.tsx:198-210](), [crates/autopilot-client/src/types/mod.rs:330-333]().

---

## Gateway Implementation

The Gateway acts as a smart proxy for the Autopilot server. It performs several critical functions before forwarding requests:

1.  **UUID Resolution**: When a user sends a message containing UUIDs (e.g., "Tell me about inference `...`"), the Gateway extracts these UUIDs using `UUID_REGEX` [crates/tensorzero-core/src/endpoints/internal/autopilot.rs:36-40]().
2.  **Database Lookup**: It queries the database via `ResolveUuidQueries` to determine what these UUIDs represent (e.g., an inference, a feedback item, or a dataset) [crates/tensorzero-core/src/endpoints/internal/autopilot.rs:119-138]().
3.  **Metadata Enrichment**: It attaches this resolution data to the `resolved_uuids` field in the message metadata, allowing the Autopilot agent to understand the context of the user's request [crates/autopilot-client/src/types/mod.rs:50-58]().

### Create Event Handler
The `create_event` function in the Gateway handles both new session creation and adding events to existing ones. It supports idempotency via the `previous_user_message_event_id` field [crates/tensorzero-core/src/endpoints/internal/autopilot.rs:48-54]().

Sources: [crates/tensorzero-core/src/endpoints/internal/autopilot.rs:92-158](), [crates/tensorzero-core/src/endpoints/internal/autopilot.rs:193-210]()

---

## UI Session Management

The TensorZero UI provides a real-time chat interface for interacting with Autopilot sessions.

### Session Lifecycle in UI
1.  **Initialization**: The `loader` in `sessions/$session_id/route.tsx` fetches the initial set of events and the current session status [ui/app/routes/autopilot/sessions/$session_id/route.tsx:93-165]().
2.  **Streaming**: The `useAutopilotEventStream` hook opens an SSE connection to receive live updates [ui/app/routes/autopilot/sessions/$session_id/route.tsx:38]().
3.  **Optimistic UI**: When a user sends a message via `ChatInput`, the UI immediately adds an "optimistic" message to the stream while the API request is in flight [ui/app/components/autopilot/EventStream.tsx:72-77]().
4.  **Idempotency**: The `ChatInput` component tracks the `previousUserMessageEventIdRef` to ensure that retried messages don't create duplicate events in the session [ui/app/components/autopilot/ChatInput.tsx:59]().

### Human-in-the-Loop Components
- **PendingToolCallCard**: Renders tool calls that require manual authorization. Users can "Approve" or "Reject" the action [ui/app/components/autopilot/PendingToolCallCard.tsx:27-78]().
- **PendingQuestionCard**: Renders `user_questions` events, providing form inputs for the user to answer the agent's queries [ui/app/routes/autopilot/sessions/$session_id/route.tsx:26]().
- **Interruption**: Users can stop a running session via the `Stop session` button in the `ChatInput`, which sends an interrupt signal to the backend [ui/app/components/autopilot/ChatInput.tsx:209-223]().

### Session Status Indicators
The UI maps `AutopilotStatus` variants to human-readable labels and visual states:
- `idle` → "Ready"
- `waiting_for_tool_call_authorization` → "Action Required"
- `server_side_processing` → "Thinking..." (with animated ellipsis)

Sources: [ui/app/routes/autopilot/sessions/$session_id/route.tsx:201-215](), [ui/app/components/autopilot/ChatInput.tsx:159-178](), [ui/app/components/autopilot/EventStream.tsx:13-15](), [ui/e2e_tests/autopilot/autopilot.spec.ts:4-60]()

---

## Autopilot Client (Rust)

The `AutopilotClient` in `crates/autopilot-client` is the low-level implementation used by the Gateway to communicate with the Autopilot server.

### Client Configuration
The client is built using `AutopilotClientBuilder` and requires:
- `api_key`: For authentication [crates/autopilot-client/src/client.rs:105-109]().
- `available_tools`: A set of tool names that the agent is allowed to call [crates/autopilot-client/src/client.rs:161-164]().
- `tool_whitelist`: A set of tools that are automatically approved without manual intervention [crates/autopilot-client/src/client.rs:167-170]().

### Key Methods
- `list_events`: Retrieves a paginated list of events for a session [crates/autopilot-client/src/client.rs:359-380]().
- `create_event`: Sends a new event to the server [crates/autopilot-client/src/client.rs:406-439]().
- `stream_events`: Returns a `futures::Stream` of `GatewayStreamUpdate` objects [crates/autopilot-client/src/client.rs:455-523]().

Sources: [crates/autopilot-client/src/client.rs:55-69](), [crates/autopilot-client/src/client.rs:193-210]()

---

# Page: Config Applier

# Config Applier

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/gateway/src/routes/internal.rs](crates/gateway/src/routes/internal.rs)
- [crates/tensorzero-core/src/config/rehydrate.rs](crates/tensorzero-core/src/config/rehydrate.rs)
- [crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/migration_0050.rs](crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/migration_0050.rs)
- [crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/migration_0052.rs](crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/migration_0052.rs)
- [crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/migration_0053.rs](crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/migration_0053.rs)
- [crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/mod.rs](crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/mod.rs)
- [crates/tensorzero-core/src/db/clickhouse/migration_manager/mod.rs](crates/tensorzero-core/src/db/clickhouse/migration_manager/mod.rs)
- [crates/tensorzero-core/src/db/clickhouse/mock_clickhouse_connection_info.rs](crates/tensorzero-core/src/db/clickhouse/mock_clickhouse_connection_info.rs)
- [crates/tensorzero-core/src/db/clickhouse/model_inferences.rs](crates/tensorzero-core/src/db/clickhouse/model_inferences.rs)
- [crates/tensorzero-core/src/db/delegating_connection.rs](crates/tensorzero-core/src/db/delegating_connection.rs)
- [crates/tensorzero-core/src/db/mod.rs](crates/tensorzero-core/src/db/mod.rs)
- [crates/tensorzero-core/src/db/model_inferences.rs](crates/tensorzero-core/src/db/model_inferences.rs)
- [crates/tensorzero-core/src/db/postgres/migrations/20260312120000_model_provider_statistics_count_with_cost.sql](crates/tensorzero-core/src/db/postgres/migrations/20260312120000_model_provider_statistics_count_with_cost.sql)
- [crates/tensorzero-core/src/db/postgres/migrations/20260313000000_cache_token_columns.sql](crates/tensorzero-core/src/db/postgres/migrations/20260313000000_cache_token_columns.sql)
- [crates/tensorzero-core/src/db/postgres/migrations/20260327000000_variant_statistics.sql](crates/tensorzero-core/src/db/postgres/migrations/20260327000000_variant_statistics.sql)
- [crates/tensorzero-core/src/db/postgres/migrations/20260406000000_model_inference_denormalize.sql](crates/tensorzero-core/src/db/postgres/migrations/20260406000000_model_inference_denormalize.sql)
- [crates/tensorzero-core/src/db/postgres/mod.rs](crates/tensorzero-core/src/db/postgres/mod.rs)
- [crates/tensorzero-core/src/db/postgres/model_inferences.rs](crates/tensorzero-core/src/db/postgres/model_inferences.rs)
- [crates/tensorzero-core/src/db/postgres/stored_config_queries.rs](crates/tensorzero-core/src/db/postgres/stored_config_queries.rs)
- [crates/tensorzero-core/src/db/test_helpers.rs](crates/tensorzero-core/src/db/test_helpers.rs)
- [crates/tensorzero-core/src/endpoints/internal/models/mod.rs](crates/tensorzero-core/src/endpoints/internal/models/mod.rs)
- [crates/tensorzero-core/src/endpoints/internal/models/types.rs](crates/tensorzero-core/src/endpoints/internal/models/types.rs)
- [crates/tensorzero-core/src/evaluations/mod.rs](crates/tensorzero-core/src/evaluations/mod.rs)
- [crates/tensorzero-core/tests/e2e/clickhouse.rs](crates/tensorzero-core/tests/e2e/clickhouse.rs)
- [crates/tensorzero-core/tests/e2e/db/postgres/stored_configs/load_config.rs](crates/tensorzero-core/tests/e2e/db/postgres/stored_configs/load_config.rs)
- [crates/tensorzero-core/tests/e2e/db/postgres/stored_configs/write_config.rs](crates/tensorzero-core/tests/e2e/db/postgres/stored_configs/write_config.rs)
- [crates/tensorzero-core/tests/e2e/db/postgres/stored_configs/write_function_config.rs](crates/tensorzero-core/tests/e2e/db/postgres/stored_configs/write_function_config.rs)
- [crates/tensorzero-node/lib/bindings/GetVariantUsageResponse.ts](crates/tensorzero-node/lib/bindings/GetVariantUsageResponse.ts)
- [crates/tensorzero-node/lib/bindings/VariantUsageTimePoint.ts](crates/tensorzero-node/lib/bindings/VariantUsageTimePoint.ts)
- [crates/tensorzero-node/lib/bindings/index.ts](crates/tensorzero-node/lib/bindings/index.ts)
- [crates/tensorzero-stored-config/src/lib.rs](crates/tensorzero-stored-config/src/lib.rs)
- [crates/tensorzero-stored-config/src/stored_evaluation_config.rs](crates/tensorzero-stored-config/src/stored_evaluation_config.rs)
- [crates/tensorzero-stored-config/src/stored_function_config.rs](crates/tensorzero-stored-config/src/stored_function_config.rs)
- [crates/tensorzero-stored-config/src/stored_tool_config.rs](crates/tensorzero-stored-config/src/stored_tool_config.rs)
- [crates/tensorzero-stored-config/src/stored_variant_config.rs](crates/tensorzero-stored-config/src/stored_variant_config.rs)

</details>



The **Config Applier** crate in TensorZero is responsible for targeted, fine-grained edits to the primary configuration file of the gateway, `tensorzero.toml`, while preserving the original formatting and comments. This crate enables atomic upsert operations on critical configuration sections such as variants, experimentation configs, evaluations, and evaluators.

---

## Purpose and Scope

TensorZero uses a TOML-based configuration file (`tensorzero.toml`) which governs the behavior of the inference gateway, model variants, experiments, evaluations, and autonomous agent configurations. As configurations evolve during runtime or via UI-driven changes, it is crucial to apply precise modifications without fully rewriting the config file, maintaining comments, structure, and manual tweaks intact.

The Config Applier crate addresses this need by:

- Parsing the existing `tensorzero.toml` preserving formatting.
- Applying edits atomically on specific sections (e.g., variants, experimentation, evaluations).
- Supporting upsert semantics: add or update existing entries.
- Providing focused entry points for distinct configuration domains (variants, evaluations, experimentations, evaluators).

This ensures the config file remains readable, manually editable, and consistent even when auto-generated or modified programmatically.

---

## Key Concepts and Implementation

### EditTarget Enum

The core abstraction for what part of the config is targeted for modification during an apply operation is represented by the `EditTarget` enum:

```rust
enum EditTarget {
    Variant,
    ExperimentationConfig,
    Evaluation,
    Evaluator,
}
```

This enum allows callers to specify which section of the config will be edited, and dispatch logic applies the changes accordingly.

### Main Entry Function: `apply_config_edit`

The principal public function accepts:

- The **current TOML config** as a string.
- The **target** section to edit (`EditTarget`).
- The **target entry identifier** (e.g., variant name, evaluation key).
- The **new desired configuration data** serialized in a compatible form.
- Any **additional parameters** dictating the type of insertion or update semantics.

It returns a new serialized TOML string with updates applied, preserving overall formatting around unedited parts.

### Persistent Formatting and Structural Preservation

The implementation does NOT simply deserialize and reserialize the whole config using TOML libraries, which would discard formatting and comments. Instead, it:

- Parses TOML into an editable syntax tree with comment tokens preserved.
- Locates or creates the specific table or array items based on the target (e.g., table `[variants.chat]`).
- Updates values atomically at the tree node level.
- Serializes the syntax tree back to a string preserving original line endings, comments, and formatting.

This approach leverages libraries or custom parsing layers that support "lossless" TOML editing.

---

## Data Flow

```mermaid
flowchart TD
    A["Input TOML string (existing tensorzero.toml)"]
    B["Load TOML syntax tree preserving formatting"]
    C["Determine EditTarget (e.g. Variant, Evaluation)"]
    D["Locate target table/array in syntax tree"]
    E["Apply upsert edit: add/update target key/value nodes"]
    F["Serialize updated syntax tree to TOML string"]
    G["Return updated TOML string preserving formatting"]

    A --> B --> C --> D --> E --> F --> G
```

- The system begins with the existing config string.
- It parses into a syntax tree that retains comments and formatting.
- Based on the `EditTarget`, the appropriate table or array node is found or created.
- The targeted edit is applied atomically.
- The config is serialized back with no formatting loss.
- The updated string can then be saved back to disk or persisted in a DB.

---

## Key Functions and Classes

| Name                    | Role/Responsibility                                              | Location                      |
|-------------------------|-----------------------------------------------------------------|-------------------------------|
| `apply_config_edit`     | Applies an atomic edit to a specific config domain using upsert semantics, maintaining formatting. | `crates/tensorzero-node/lib/bindings/index.ts` and underlying Rust impl |
| `EditTarget` Enum       | Enum defining target config sections for edits: Variant, Experimentation, Evaluation, Evaluator. | `crates/tensorzero-node/lib/bindings/index.ts` |
| Config Syntax Tree      | Internal representation of parsed TOML, preserving comments and layout. | Underlying Rust crate files (not fully shown) |
| Upsert Handlers         | Domain-specific logic for safely adding or updating variant definitions, experimentation configs, evaluation configs, and evaluators. | Underlying Rust crate files |

---

## Supported Targets and Edits

### Variants

- Add or update a variant configuration.
- Allows for precise changes like updating model weights, templates, sampling parameters.
- Supports nested structures specific to variant strategies (ChatCompletion, BestOfN, DICL, ChainOfThought, etc.).

### Experimentation Configs

- Insert or update experimentation namespaces and sampling strategies.
- Domains include static and adaptive experiment configurations.
- Maintains consistency to avoid conflicts across namespaces.

### Evaluations and Evaluators

- Supports adding/updating evaluation configurations (e.g., static evaluations for functions).
- Supports adjustments to individual evaluator setups including exact_match, llm_judge, regex, tool_use, and typescript_judge evaluators.
- Ensures evaluation definitions in the config are correctly tracked and versioned.

---

## Integration with Autopilot and UI

The Config Applier is used by various subsystems:

- The **Autopilot autonomous agent system** calls into Config Applier to mutate live configuration during workflows.
- The **config editor UI (/config route)** employs this crate to save user edits with minimal reformatting or loss.
- The **Node.js client library** exposes APIs wrapping Config Applier for programmatic config adjustments.

---

## Bridging Natural Language Concepts to Code Entities

### Diagram 1: Target Domain to Code Enum and Functions

```mermaid
graph LR
    NL_Variant["Variant Config"]
    NL_Experimentation["Experimentation Config"]
    NL_Evaluation["Evaluation Config"]
    NL_Evaluator["Evaluator Config"]

    EditTarget["Rust Enum `EditTarget`"]
    ApplyEdit["Function `apply_config_edit`"]

    NL_Variant --> |"Target = Variant"| EditTarget
    NL_Experimentation --> |"Target = ExperimentationConfig"| EditTarget
    NL_Evaluation --> |"Target = Evaluation"| EditTarget
    NL_Evaluator --> |"Target = Evaluator"| EditTarget

    EditTarget --> ApplyEdit
```

### Diagram 2: Config Applier Data Flow with External Usage

```mermaid
graph TD
    User["User / Autopilot / UI"]
    ConfigApplier["Config Applier Crate"]
    TomlSyntaxTree["TOML Syntax Tree (parsed with formatting)"]

    File[/"tensorzero.toml file"/]

    User --> |"Request Upsert Edit"| ConfigApplier
    ConfigApplier --> |"Parse and Load"| TomlSyntaxTree
    TomlSyntaxTree --> |"Apply Targeted Edits"| ConfigApplier
    ConfigApplier --> |"Serialize Updated Config"| File
```

---

## Summary

The **Config Applier crate** is a vital utility ensuring that TensorZero's TOML configuration is modified programmatically but safely, preserving all human-friendly aspects like formatting and comments. It allows safe and idempotent insertion or updates for critical config components such as model variants, experimentation setups, and evaluation schemes, enabling various internal systems and UIs to interact with the config effectively.

---

## Sources

- `crates/tensorzero-node/lib/bindings/index.ts` (lines 1-170)  
- Context and functionality inferred from configuration related tests and stored config (e.g. `crates/tensorzero-core/src/db/postgres/stored_config_queries.rs`, `crates/tensorzero-core/tests/e2e/db/postgres/stored_configs/write_config.rs`)  
- System usage patterns from Autopilot and UI references in the overall architecture table

---

# Page: Data Management

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/gateway/src/routes/internal.rs](crates/gateway/src/routes/internal.rs)
- [crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/migration_0050.rs](crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/migration_0050.rs)
- [crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/migration_0052.rs](crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/migration_0052.rs)
- [crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/migration_0053.rs](crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/migration_0053.rs)
- [crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/mod.rs](crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/mod.rs)
- [crates/tensorzero-core/src/db/clickhouse/migration_manager/mod.rs](crates/tensorzero-core/src/db/clickhouse/migration_manager/mod.rs)
- [crates/tensorzero-core/src/db/clickhouse/mock_clickhouse_connection_info.rs](crates/tensorzero-core/src/db/clickhouse/mock_clickhouse_connection_info.rs)
- [crates/tensorzero-core/src/db/clickhouse/model_inferences.rs](crates/tensorzero-core/src/db/clickhouse/model_inferences.rs)
- [crates/tensorzero-core/src/db/delegating_connection.rs](crates/tensorzero-core/src/db/delegating_connection.rs)
- [crates/tensorzero-core/src/db/mod.rs](crates/tensorzero-core/src/db/mod.rs)
- [crates/tensorzero-core/src/db/model_inferences.rs](crates/tensorzero-core/src/db/model_inferences.rs)
- [crates/tensorzero-core/src/db/postgres/migrations/20260312120000_model_provider_statistics_count_with_cost.sql](crates/tensorzero-core/src/db/postgres/migrations/20260312120000_model_provider_statistics_count_with_cost.sql)
- [crates/tensorzero-core/src/db/postgres/migrations/20260313000000_cache_token_columns.sql](crates/tensorzero-core/src/db/postgres/migrations/20260313000000_cache_token_columns.sql)
- [crates/tensorzero-core/src/db/postgres/migrations/20260327000000_variant_statistics.sql](crates/tensorzero-core/src/db/postgres/migrations/20260327000000_variant_statistics.sql)
- [crates/tensorzero-core/src/db/postgres/migrations/20260406000000_model_inference_denormalize.sql](crates/tensorzero-core/src/db/postgres/migrations/20260406000000_model_inference_denormalize.sql)
- [crates/tensorzero-core/src/db/postgres/model_inferences.rs](crates/tensorzero-core/src/db/postgres/model_inferences.rs)
- [crates/tensorzero-core/src/db/test_helpers.rs](crates/tensorzero-core/src/db/test_helpers.rs)
- [crates/tensorzero-core/src/endpoints/internal/models/mod.rs](crates/tensorzero-core/src/endpoints/internal/models/mod.rs)
- [crates/tensorzero-core/src/endpoints/internal/models/types.rs](crates/tensorzero-core/src/endpoints/internal/models/types.rs)
- [crates/tensorzero-core/tests/e2e/clickhouse.rs](crates/tensorzero-core/tests/e2e/clickhouse.rs)
- [crates/tensorzero-node/lib/bindings/GetVariantUsageResponse.ts](crates/tensorzero-node/lib/bindings/GetVariantUsageResponse.ts)
- [crates/tensorzero-node/lib/bindings/VariantUsageTimePoint.ts](crates/tensorzero-node/lib/bindings/VariantUsageTimePoint.ts)
- [crates/tensorzero-node/lib/bindings/index.ts](crates/tensorzero-node/lib/bindings/index.ts)
- [docs/deployment/clickhouse.mdx](docs/deployment/clickhouse.mdx)
- [docs/deployment/postgres.mdx](docs/deployment/postgres.mdx)
- [docs/gateway/create-a-prompt-template.mdx](docs/gateway/create-a-prompt-template.mdx)
- [docs/observability/query-historical-inferences.mdx](docs/observability/query-historical-inferences.mdx)
- [docs/operations/organize-your-configuration.mdx](docs/operations/organize-your-configuration.mdx)
- [examples/docs/guides/gateway/create-a-prompt-template/README.md](examples/docs/guides/gateway/create-a-prompt-template/README.md)
- [examples/docs/guides/gateway/create-a-prompt-template/pyproject.toml](examples/docs/guides/gateway/create-a-prompt-template/pyproject.toml)
- [examples/docs/guides/gateway/create-a-prompt-template/uv.lock](examples/docs/guides/gateway/create-a-prompt-template/uv.lock)
- [examples/docs/guides/observability/query-historical-inferences/docker-compose.yml](examples/docs/guides/observability/query-historical-inferences/docker-compose.yml)
- [examples/docs/guides/operations/centralize-auth-rate-limits-and-more/auth/README.md](examples/docs/guides/operations/centralize-auth-rate-limits-and-more/auth/README.md)
- [examples/docs/guides/operations/enforce-custom-rate-limits/postgres/docker-compose.yml](examples/docs/guides/operations/enforce-custom-rate-limits/postgres/docker-compose.yml)
- [examples/docs/guides/operations/enforce-custom-rate-limits/postgres/uv.lock](examples/docs/guides/operations/enforce-custom-rate-limits/postgres/uv.lock)
- [examples/docs/guides/operations/enforce-custom-rate-limits/valkey-redis/docker-compose.yml](examples/docs/guides/operations/enforce-custom-rate-limits/valkey-redis/docker-compose.yml)
- [examples/docs/guides/operations/enforce-custom-rate-limits/valkey-redis/uv.lock](examples/docs/guides/operations/enforce-custom-rate-limits/valkey-redis/uv.lock)

</details>





## Purpose and Scope

This document describes TensorZero's multi-database architecture and data management strategy. TensorZero uses a polyglot persistence approach with three primary storage systems: ClickHouse for high-volume analytics and observability data, Postgres for transactional data requiring ACID guarantees, and object storage (S3/GCS/Minio) for large binary blobs.

For information about specific data types, see:
- ClickHouse integration and batched writers: [ClickHouse Integration](#8.1)
- Dataset and datapoint operations: [Dataset Management](#8.2)
- Feedback collection and queries: [Feedback System](#8.3)

**Sources:** [crates/tensorzero-core/src/db/delegating_connection.rs:1-85](), [crates/gateway/src/routes/internal.rs:1-177]()

## Database Architecture Overview

TensorZero's data architecture separates hot operational paths from cold analytical paths, enabling both low-latency inference and deep analytical capabilities.

```mermaid
graph TB
    subgraph "Application Layer"
        Gateway["Gateway Service<br/>(Axum HTTP)"]
        Clients["Client Libraries<br/>(Rust/Python/Node.js)"]
    end
    
    subgraph "Delegation Layer"
        DelegatingDB["DelegatingDatabaseConnection"]
        PrimaryDatastore["PrimaryDatastore enum<br/>(ClickHouse | Postgres | Disabled)"]
        
        DelegatingDB --> PrimaryDatastore
    end
    
    subgraph "ClickHouse - Analytics Storage"
        CHConn["ClickHouseConnectionInfo"]
        CHClient["ClickHouseClientType"]
        
        CHInferenceTables["Inference Tables:<br/>ChatInference<br/>JsonInference"]
        CHFeedbackTables["Feedback Tables:<br/>BooleanMetricFeedback<br/>FloatMetricFeedback<br/>CommentFeedback<br/>DemonstrationFeedback"]
        CHModelInference["ModelInference<br/>(raw provider data)"]
        CHMigrations["MigrationRecord<br/>(migration tracking)"]
        CHBatching["BatchWriterHandle"]
        
        CHConn --> CHClient
        CHClient --> CHInferenceTables
        CHClient --> CHFeedbackTables
        CHClient --> CHModelInference
        CHClient --> CHMigrations
        CHConn --> CHBatching
    end
    
    subgraph "Postgres - Transactional Storage"
        PGConn["PostgresConnectionInfo"]
        PGPool["PgPool (sqlx)"]
        
        PGAuth["tensorzero_auth schema:<br/>api_keys table"]
        PGRateLimit["tensorzero schema:<br/>rate_limit_tokens"]
        PGConfig["tensorzero schema:<br/>config_snapshots"]
        PGMigrations["_sqlx_migrations"]
        PGBatching["PostgresBatchSender"]
        
        PGConn --> PGPool
        PGPool --> PGAuth
        PGPool --> PGRateLimit
        PGPool --> PGConfig
        PGPool --> PGMigrations
        PGConn --> PGBatching
    end
    
    subgraph "Object Storage"
        ObjectStore["ObjectStoragePointer"]
        S3["S3 / GCS / Minio / Filesystem"]
        LargeFiles["Large Files:<br/>Images, Documents,<br/>Audio, Video"]
        
        ObjectStore --> S3
        S3 --> LargeFiles
    end
    
    Gateway --> DelegatingDB
    Clients --> DelegatingDB
    
    DelegatingDB --> CHConn
    DelegatingDB --> PGConn
    
    Gateway --> ObjectStore
```

**Diagram: TensorZero Database Architecture with Storage Tables**

This architecture enables:
- **High-throughput writes** to ClickHouse for observability data using `BatchWriterHandle` [crates/tensorzero-core/src/db/delegating_connection.rs:19]().
- **ACID guarantees** for authentication and rate limiting using Postgres [docs/deployment/postgres.mdx:6-10]().
- **Efficient blob storage** for large files using object storage or the local filesystem.

**Sources:** [crates/tensorzero-core/src/db/delegating_connection.rs:77-111](), [docs/deployment/postgres.mdx:6-10]()

## Primary Datastore Selection

The `DelegatingDatabaseConnection` routes all data operations to a configured primary datastore, determined by the `PrimaryDatastore` enum.

```mermaid
graph TB
    subgraph "Configuration"
        ObsConfig["ObservabilityConfig"]
        Backend["backend field:<br/>Auto | ClickHouse | Postgres"]
        Enabled["enabled field:<br/>Some(true) | Some(false) | None"]
    end
    
    subgraph "Resolution Logic"
        Resolve["PrimaryDatastore::resolve()"]
        
        Auto["Auto mode:<br/>Use ClickHouse if available,<br/>else Postgres,<br/>else Disabled"]
        Explicit["Explicit mode:<br/>Use specified backend"]
    end
    
    subgraph "Primary Datastore"
        Primary["PrimaryDatastore enum"]
        CH["ClickHouse"]
        PG["Postgres"]
        Disabled["Disabled"]
    end
    
    ObsConfig --> Backend
    ObsConfig --> Enabled
    
    Backend --> Resolve
    Enabled --> Resolve
    
    Resolve --> Auto
    Resolve --> Explicit
    
    Auto --> Primary
    Explicit --> Primary
    
    Primary --> CH
    Primary --> PG
    Primary --> Disabled
```

**Diagram: Primary Datastore Resolution Flow**

The resolution logic is implemented in `PrimaryDatastore::resolve()` [crates/tensorzero-core/src/db/delegating_connection.rs:94-152](). Key behaviors:

| `observability.enabled` | `observability.backend` | Behavior |
|------------------------|------------------------|----------|
| `Some(true)` | `Auto` | **Required**: Use first available (ClickHouse → Postgres), error if neither [crates/tensorzero-core/src/db/delegating_connection.rs:100-108](). |
| `Some(true)` | `ClickHouse` | **Required**: Use ClickHouse, error if unavailable [crates/tensorzero-core/src/db/delegating_connection.rs:126-134](). |
| `Some(true)` | `Postgres` | **Required**: Use Postgres, error if unavailable [crates/tensorzero-core/src/db/delegating_connection.rs:115-125](). |
| `None` | `Auto` | **Opportunistic**: Use first available, fall back to `Disabled` [crates/tensorzero-core/src/db/delegating_connection.rs:142-149](). |
| `Some(false)` | Any | **Disabled**: No observability writes [crates/tensorzero-core/src/db/delegating_connection.rs:150-152](). |

**Sources:** [crates/tensorzero-core/src/db/delegating_connection.rs:77-152]()

## Data Storage by Type

Different data types are stored in different systems based on access patterns and consistency requirements.

### ClickHouse Tables

When ClickHouse is the primary datastore, these tables store observability data:

```
ChatInference              -- Chat function inference records
JsonInference              -- JSON function inference records
ModelInference             -- Raw provider requests/responses
BooleanMetricFeedback      -- Boolean metric values
FloatMetricFeedback        -- Float metric values
CommentFeedback            -- Text comment feedback
DemonstrationFeedback      -- Demonstration examples
ChatInferenceDatapoint     -- Chat dataset datapoints
JsonInferenceDatapoint     -- JSON dataset datapoints
```

Tables are managed via the `MigrationManager` [crates/tensorzero-core/src/db/clickhouse/migration_manager/mod.rs:1-100]() and sequential migrations (e.g., `Migration0000`, `Migration0002`) [crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/mod.rs:48-95]().

### Postgres Tables

When Postgres is the primary datastore, equivalent tables exist in Postgres schemas. Additionally, Postgres is used for:
- **API Keys**: Stored in `tensorzero_auth.api_keys` [docs/deployment/postgres.mdx:10]().
- **Rate Limiting**: Managed via `pg_cron` and `tensorzero.rate_limit_tokens` [docs/deployment/postgres.mdx:33-41]().
- **Durable Execution**: State for Autopilot workflows [crates/tensorzero-node/lib/bindings/index.ts:26-29]().

**Sources:** [crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/mod.rs:48-95](), [docs/deployment/postgres.mdx:33-41]()

## Write Patterns

TensorZero uses different write patterns optimized for each data type.

### Synchronous Writes
Operations requiring immediate consistency, such as API key management or configuration updates, use synchronous writes to Postgres [docs/deployment/postgres.mdx:6-10]().

### Batched Writes
High-volume observability data (inferences, feedback) uses batched writes to minimize database overhead.
- **ClickHouse**: Rows are accumulated and flushed periodically or when reaching a size threshold [crates/tensorzero-core/src/db/delegating_connection.rs:19]().
- **Postgres**: Uses `PostgresBatchSender` for multi-row inserts [crates/tensorzero-core/src/db/postgres/model_inferences.rs:95-98]().

### Object Storage
Large binary files are stored in object storage (S3-compatible, Filesystem, etc.) and referenced by a `StoragePath` in the database.

**Sources:** [crates/tensorzero-core/src/db/postgres/model_inferences.rs:90-106](), [docs/deployment/postgres.mdx:6-10]()

## Query Traits and Delegation

TensorZero defines query traits for each data domain, implemented by both ClickHouse and Postgres.

```mermaid
graph TB
    subgraph "Query Traits"
        InferenceQ["InferenceQueries"]
        FeedbackQ["FeedbackQueries"]
        DatasetQ["DatasetQueries"]
        ModelInfQ["ModelInferenceQueries"]
        EvalQ["EvaluationQueries"]
    end
    
    subgraph "Implementations"
        CHImpl["ClickHouseConnectionInfo"]
        PGImpl["PostgresConnectionInfo"]
        DelegImpl["DelegatingDatabaseConnection"]
    end
    
    InferenceQ -.implemented by.-> CHImpl
    InferenceQ -.implemented by.-> PGImpl
    InferenceQ -.implemented by.-> DelegImpl
    
    DelegImpl -- delegates to --> CHImpl
    DelegImpl -- delegates to --> PGImpl
```

**Diagram: Query Trait Architecture**

- **InferenceQueries**: Handles listing and counting inferences [crates/tensorzero-core/src/db/delegating_connection.rs:41-46]().
- **FeedbackQueries**: Manages metric collection and performance analysis [crates/tensorzero-core/src/db/delegating_connection.rs:34-40]().
- **DatasetQueries**: Manages datapoints and dataset metadata [crates/tensorzero-core/src/db/delegating_connection.rs:24-27]().
- **ModelInferenceQueries**: Retrieves raw model interaction data [crates/tensorzero-core/src/db/postgres/model_inferences.rs:77-88]().

**Sources:** [crates/tensorzero-core/src/db/delegating_connection.rs:21-65](), [crates/tensorzero-core/src/db/postgres/model_inferences.rs:77-200]()

## Pagination and Filtering

The system implements cursor-based pagination for large datasets, particularly for inferences.
- **Cursors**: Uses UUIDv7 (inference IDs) for `before` and `after` navigation.
- **Filtering**: Supports filtering by `function_name`, `variant_name`, `episode_id`, and experimental search queries.
- **Logic**: Implements a `limit + 1` pattern to detect additional pages.

**Sources:** [docs/observability/query-historical-inferences.mdx:1-10]()

---

# Page: ClickHouse Integration

# ClickHouse Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildkite/pipeline.yml](.buildkite/pipeline.yml)
- [ci/buildkite/test-clickhouse-cloud.sh](ci/buildkite/test-clickhouse-cloud.sh)
- [ci/delete-clickhouse-dbs.sh](ci/delete-clickhouse-dbs.sh)
- [crates/gateway/src/routes/internal.rs](crates/gateway/src/routes/internal.rs)
- [crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/migration_0050.rs](crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/migration_0050.rs)
- [crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/migration_0052.rs](crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/migration_0052.rs)
- [crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/migration_0053.rs](crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/migration_0053.rs)
- [crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/mod.rs](crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/mod.rs)
- [crates/tensorzero-core/src/db/clickhouse/migration_manager/mod.rs](crates/tensorzero-core/src/db/clickhouse/migration_manager/mod.rs)
- [crates/tensorzero-core/src/db/clickhouse/mock_clickhouse_connection_info.rs](crates/tensorzero-core/src/db/clickhouse/mock_clickhouse_connection_info.rs)
- [crates/tensorzero-core/src/db/clickhouse/model_inferences.rs](crates/tensorzero-core/src/db/clickhouse/model_inferences.rs)
- [crates/tensorzero-core/src/db/delegating_connection.rs](crates/tensorzero-core/src/db/delegating_connection.rs)
- [crates/tensorzero-core/src/db/mod.rs](crates/tensorzero-core/src/db/mod.rs)
- [crates/tensorzero-core/src/db/model_inferences.rs](crates/tensorzero-core/src/db/model_inferences.rs)
- [crates/tensorzero-core/src/db/postgres/migrations/20260312120000_model_provider_statistics_count_with_cost.sql](crates/tensorzero-core/src/db/postgres/migrations/20260312120000_model_provider_statistics_count_with_cost.sql)
- [crates/tensorzero-core/src/db/postgres/migrations/20260313000000_cache_token_columns.sql](crates/tensorzero-core/src/db/postgres/migrations/20260313000000_cache_token_columns.sql)
- [crates/tensorzero-core/src/db/postgres/migrations/20260327000000_variant_statistics.sql](crates/tensorzero-core/src/db/postgres/migrations/20260327000000_variant_statistics.sql)
- [crates/tensorzero-core/src/db/postgres/migrations/20260406000000_model_inference_denormalize.sql](crates/tensorzero-core/src/db/postgres/migrations/20260406000000_model_inference_denormalize.sql)
- [crates/tensorzero-core/src/db/postgres/model_inferences.rs](crates/tensorzero-core/src/db/postgres/model_inferences.rs)
- [crates/tensorzero-core/src/db/test_helpers.rs](crates/tensorzero-core/src/db/test_helpers.rs)
- [crates/tensorzero-core/src/endpoints/internal/models/mod.rs](crates/tensorzero-core/src/endpoints/internal/models/mod.rs)
- [crates/tensorzero-core/src/endpoints/internal/models/types.rs](crates/tensorzero-core/src/endpoints/internal/models/types.rs)
- [crates/tensorzero-core/tests/e2e/clickhouse.rs](crates/tensorzero-core/tests/e2e/clickhouse.rs)
- [crates/tensorzero-node/lib/bindings/GetVariantUsageResponse.ts](crates/tensorzero-node/lib/bindings/GetVariantUsageResponse.ts)
- [crates/tensorzero-node/lib/bindings/VariantUsageTimePoint.ts](crates/tensorzero-node/lib/bindings/VariantUsageTimePoint.ts)
- [crates/tensorzero-node/lib/bindings/index.ts](crates/tensorzero-node/lib/bindings/index.ts)
- [ui/fixtures/check-fixtures.sh](ui/fixtures/check-fixtures.sh)
- [ui/fixtures/docker-compose.e2e.ci.yml](ui/fixtures/docker-compose.e2e.ci.yml)
- [ui/fixtures/docker-compose.e2e.yml](ui/fixtures/docker-compose.e2e.yml)
- [ui/fixtures/docker-compose.ui.yml](ui/fixtures/docker-compose.ui.yml)
- [ui/fixtures/docker-compose.unit.yml](ui/fixtures/docker-compose.unit.yml)
- [ui/fixtures/docker-compose.yml](ui/fixtures/docker-compose.yml)
- [ui/fixtures/load_fixtures.sh](ui/fixtures/load_fixtures.sh)

</details>



## Purpose and Scope

This document describes TensorZero's integration with ClickHouse, an OLAP database used as the primary data warehouse for observability data. ClickHouse stores all inference requests, model-level interactions, feedback submissions, and evaluation results, enabling real-time analytics and historical queries.

For information about the evaluation system that consumes ClickHouse data, see [Evaluation Framework](#10.1). For details about feedback submission and retrieval, see [Feedback System](#8.3). For dataset management which also uses ClickHouse for querying, see [Dataset Management](#8.2).

## Overview

ClickHouse serves as TensorZero's observability backend, storing structured telemetry data with the following characteristics:

- **Asynchronous writes**: Inference and feedback data are written asynchronously to avoid blocking request paths.
- **Batch insertion**: Multiple rows are buffered and inserted together to improve throughput.
- **Eventually consistent**: Data may take a few seconds to become queryable after insertion.
- **Column-oriented storage**: Optimized for analytical queries aggregating large datasets.
- **Separate from operational data**: PostgreSQL handles operational concerns (API keys, rate limits) while ClickHouse focuses on observability.

**ClickHouse Connection Architecture**

```mermaid
graph TB
    subgraph "Gateway_Application"
        DelegatingDatabaseConnection["DelegatingDatabaseConnection"]
        ClickHouseConnectionInfo["ClickHouseConnectionInfo"]
        PostgresConnectionInfo["PostgresConnectionInfo"]
    end
    
    subgraph "ClickHouse_Client_Layer"
        ClickHouseClientTrait["ClickHouseClient trait"]
        ProductionClickHouseClient["ProductionClickHouseClient"]
        DisabledClickHouseClient["DisabledClickHouseClient"]
    end
    
    subgraph "Writer_Components"
        BatchSender["BatchSender"]
        WriterTask["Background Writer Task"]
        Buffer["Channel Buffer"]
    end
    
    subgraph "Query_Traits"
        EvaluationQueries["EvaluationQueries trait"]
        FeedbackQueries["FeedbackQueries trait"]
        InferenceQueries["InferenceQueries trait"]
        DatasetQueries["DatasetQueries trait"]
        DICLQueries["DICLQueries trait"]
    end
    
    subgraph "ClickHouse_Server"
        CHDatabase["ClickHouse database"]
        CHCluster["ClickHouse Cluster (optional)"]
    end
    
    DelegatingDatabaseConnection --> ClickHouseConnectionInfo
    DelegatingDatabaseConnection --> PostgresConnectionInfo
    ClickHouseConnectionInfo --> ClickHouseClientTrait
    ClickHouseClientTrait --> ProductionClickHouseClient
    ClickHouseClientTrait --> DisabledClickHouseClient
    
    ProductionClickHouseClient --> BatchSender
    ProductionClickHouseClient --> CHDatabase
    BatchSender --> WriterTask
    WriterTask --> Buffer
    Buffer --> CHDatabase
    
    ClickHouseConnectionInfo --> EvaluationQueries
    ClickHouseConnectionInfo --> FeedbackQueries
    ClickHouseConnectionInfo --> InferenceQueries
    ClickHouseConnectionInfo --> DatasetQueries
    ClickHouseConnectionInfo --> DICLQueries
    
    CHDatabase --> CHCluster
```

Sources: [crates/tensorzero-core/src/db/delegating_connection.rs:77-111](), [crates/tensorzero-core/src/db/clickhouse/mod.rs:55-295]()

## Schema and Tables

ClickHouse stores observability data across multiple specialized tables, each designed for specific query patterns. The schema is versioned and managed through migrations.

### Core Inference Tables

**Inference Data Flow**

```mermaid
graph LR
    subgraph "Request Processing"
        InferenceRequest["Inference Request"]
        InferenceResponse["Inference Response"]
    end
    
    subgraph "Data Classification"
        ChatInference["ChatInference table"]
        JsonInference["JsonInference table"]
        ModelInference["ModelInference table"]
        TagInference["TagInference table"]
    end
    
    subgraph "Metadata Tables"
        ToolCall["ToolCall table"]
        DynamicInContextLearning["DynamicInContextLearning table"]
    end
    
    InferenceRequest --> InferenceResponse
    InferenceResponse --> ChatInference
    InferenceResponse --> JsonInference
    InferenceResponse --> ModelInference
    InferenceResponse --> TagInference
    InferenceResponse --> ToolCall
    InferenceResponse --> DynamicInContextLearning
```

**Primary Tables**:

| Table Name | Purpose | Key Fields | Primary Ordering |
|------------|---------|------------|------------------|
| `ChatInference` | Chat completion requests/responses | `id`, `function_name`, `variant_name`, `episode_id`, `input`, `output`, `processing_time_ms`, `tags` | `(function_name, variant_name, episode_id)` |
| `JsonInference` | JSON mode inference data | `id`, `function_name`, `variant_name`, `episode_id`, `input`, `output`, `output_schema`, `processing_time_ms`, `tags` | `(function_name, variant_name, episode_id)` |
| `ModelInference` | Individual model provider requests | `id`, `inference_id`, `model_name`, `model_provider_name`, `raw_request`, `raw_response`, `input_tokens`, `output_tokens`, `cost`, `cached` | `inference_id` |
| `TagInference` | Key-value tags on inferences | `inference_id`, `function_name`, `key`, `value` | `(inference_id, key)` |

Sources: [ui/fixtures/load_fixtures.sh:45-57](), [ui/fixtures/check-fixtures.sh:18-31]()

### Feedback Tables

**Feedback Table Structure**

| Table Name | Purpose | Key Fields | Ordering |
|------------|---------|------------|----------|
| `BooleanMetricFeedback` | Binary feedback (pass/fail) | `id`, `target_id`, `metric_name`, `value` (Bool), `tags` | `(metric_name, target_id)` |
| `FloatMetricFeedback` | Continuous metric values | `id`, `target_id`, `metric_name`, `value` (Float32), `tags` | `(metric_name, target_id)` |
| `CommentFeedback` | Textual feedback | `id`, `target_id`, `target_type`, `value` (String) | `target_id` |
| `DemonstrationFeedback` | Training examples | `id`, `inference_id`, `value` (JSON) | `inference_id` |

Sources: [ui/fixtures/load_fixtures.sh:47-51](), [ui/fixtures/check-fixtures.sh:20-25](), [crates/tensorzero-core/src/db/delegating_connection.rs:34-40]()

### Evaluation and Dataset Tables

| Table Name | Purpose | Key Fields | Notes |
|------------|---------|------------|-------|
| `InferenceEvaluationRuns` | Evaluation run metadata | `run_id_uint`, `evaluation_name`, `function_name`, `dataset_name`, `metrics`, `source` | Stores aggregated evaluation run information |
| `Datapoint` | Test/training datapoints | `id`, `dataset_name`, `function_name`, `data`, `tags`, `stale_at` | Versioned with soft deletion via `stale_at` |
| `DynamicEvaluationRun` | Autonomous agent eval metadata | `id`, `task_name`, `created_at` | Used for durable Autopilot workflows |

Sources: [ui/fixtures/load_fixtures.sh:55-76](), [crates/tensorzero-core/src/db/delegating_connection.rs:24-33]()

## Batch Writer System

TensorZero uses a background batch writer to efficiently insert observability data into ClickHouse without blocking inference requests.

### Configuration

The batch writer is configured through `BatchWritesConfig` in `tensorzero.toml`:

```toml
[gateway.observability.batch_writes]
enabled = true                    # Enable/disable batch writing
flush_interval_ms = 1000         # Maximum time to buffer rows (ms)
max_rows = 100                   # Maximum rows to buffer before flushing
```

Sources: [crates/tensorzero-core/src/db/delegating_connection.rs:19-21](), [ui/fixtures/docker-compose.yml:39-42]()

### Implementation Details

**Write Flow**:

1. **Application calls `write_batched(rows, table)`** on `ClickHouseConnectionInfo`.
2. **Rows are serialized to JSON** and sent to `BatchSender` via a tokio channel.
3. **Background task buffers writes** in a `HashMap<TableName, Vec<String>>`.
4. **Flush occurs when** thresholds are met (time or count).
5. **Batch INSERT** is executed: `INSERT INTO {table} FORMAT JSONEachRow`.

Sources: [crates/tensorzero-core/src/db/clickhouse/mod.rs:166-207](), [ui/fixtures/load_fixtures.sh:45-57]()

## Query Layer

TensorZero defines trait-based query interfaces for type-safe database access. These traits are implemented for `ClickHouseConnectionInfo`.

### Inference Queries and Pagination

The UI and API use cursor-based pagination for listing inferences.

**Pagination Logic**:
- `limit`: Number of items to return.
- `before`: UUIDv7 string to get inferences older than this ID.
- `after`: UUIDv7 string to get inferences newer than this ID.

```mermaid
graph LR
    subgraph "UI_Query_Space"
        ListInferences["listInferencesWithPagination"]
        GetClient["getTensorZeroClient"]
    end
    
    subgraph "Core_Entity_Space"
        InferenceQueries["InferenceQueries trait"]
        ClickHouseConnection["ClickHouseConnectionInfo"]
        ProductionClient["ProductionClickHouseClient"]
    end
    
    ListInferences --> GetClient
    GetClient --> InferenceQueries
    InferenceQueries --> ClickHouseConnection
    ClickHouseConnection --> ProductionClient
```

Sources: [ui/app/utils/clickhouse/inference.server.ts:24-86](), [ui/app/utils/clickhouse/inference.test.ts:33-112]()

## Migration System

ClickHouse schema changes are managed through a versioned migration system implemented in Rust. Each migration is a struct implementing the `Migration` trait.

### Migration Management

The `MigrationManager` ensures the database schema is up-to-date on startup.

| Component | Role |
|-----------|------|
| `TensorZeroMigration` | ClickHouse table tracking applied migration versions |
| `Migration` trait | Interface for `can_apply`, `should_apply`, and `apply` |
| `migration_0052.rs` | Example migration file adding specific schema changes |

Sources: [crates/tensorzero-core/src/db/clickhouse/migration_manager/mod.rs](), [crates/tensorzero-core/src/db/clickhouse/migration_manager/migrations/migration_0052.rs]()

## Deployment and Infrastructure

ClickHouse can be deployed as a local Docker container or a Cloud instance.

**Environment Variables**:
- `TENSORZERO_CLICKHOUSE_URL`: The full connection URL including credentials and database name.
- `CLICKHOUSE_HOST`, `CLICKHOUSE_USER`, `CLICKHOUSE_PASSWORD`: Individual components used by fixture scripts.

**Docker Configuration**:
```yaml
clickhouse:
  image: clickhouse:lts
  environment:
    CLICKHOUSE_DEFAULT_ACCESS_MANAGEMENT: 1
    CLICKHOUSE_PASSWORD: chpassword
    CLICKHOUSE_USER: chuser
  ports:
    - "8123:8123"
```

Sources: [ui/fixtures/docker-compose.yml:5-23](), [ci/buildkite/test-clickhouse-cloud.sh:22-36]()

## Testing and Fixtures

TensorZero includes a robust system for loading and verifying ClickHouse data fixtures for development and CI.

### Fixture Loading
The `load_fixtures.sh` script truncates existing tables and inserts JSONL/Parquet data into ClickHouse.

```bash
clickhouse-client --query "INSERT INTO ChatInference FORMAT JSONEachRow" < ./small-fixtures/chat_inference_examples.jsonl
```

Sources: [ui/fixtures/load_fixtures.sh:18-57]()

### Verification
The `check-fixtures.sh` script compares row counts in ClickHouse tables against source files to ensure data integrity. It also checks for duplicate IDs in feedback tables.

```mermaid
graph TD
    A[Start check-fixtures.sh] --> B{Get DB Counts};
    B --> C{Get File Counts};
    C --> D{Compare Counts};
    D -- Mismatch --> E[Report Mismatch and Exit 1];
    D -- Match --> F{Check for Duplicate IDs in Feedback Tables};
    F -- Duplicates Found --> G[Report Duplicates and Exit 1];
    F -- No Duplicates --> H[Report Success and Exit 0];
```

Sources: [ui/fixtures/check-fixtures.sh:37-85](), [ui/fixtures/check-fixtures.sh:93-129]()

---

# Page: Dataset Management

# Dataset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui/app/components/ui/table.tsx](ui/app/components/ui/table.tsx)
- [ui/app/routes/api/function/$function_name/feedback_counts.route.ts](ui/app/routes/api/function/$function_name/feedback_counts.route.ts)
- [ui/app/routes/datasets/$dataset_name/DatasetRowTable.tsx](ui/app/routes/datasets/$dataset_name/DatasetRowTable.tsx)
- [ui/app/routes/datasets/$dataset_name/route.tsx](ui/app/routes/datasets/$dataset_name/route.tsx)
- [ui/app/routes/datasets/DatasetTable.tsx](ui/app/routes/datasets/DatasetTable.tsx)
- [ui/app/routes/datasets/route.tsx](ui/app/routes/datasets/route.tsx)
- [ui/app/routes/evaluations/EvaluationRunsTable.tsx](ui/app/routes/evaluations/EvaluationRunsTable.tsx)
- [ui/app/routes/observability/episodes/$episode_id/EpisodeInferenceTable.tsx](ui/app/routes/observability/episodes/$episode_id/EpisodeInferenceTable.tsx)
- [ui/app/routes/observability/episodes/EpisodesTable.tsx](ui/app/routes/observability/episodes/EpisodesTable.tsx)
- [ui/app/routes/observability/functions/$function_name/FunctionInferenceTable.tsx](ui/app/routes/observability/functions/$function_name/FunctionInferenceTable.tsx)
- [ui/app/routes/observability/functions/$function_name/FunctionVariantTable.tsx](ui/app/routes/observability/functions/$function_name/FunctionVariantTable.tsx)
- [ui/app/routes/observability/functions/$function_name/variants/VariantInferenceTable.tsx](ui/app/routes/observability/functions/$function_name/variants/VariantInferenceTable.tsx)
- [ui/app/routes/observability/functions/FunctionsTable.tsx](ui/app/routes/observability/functions/FunctionsTable.tsx)
- [ui/app/routes/observability/functions/route.tsx](ui/app/routes/observability/functions/route.tsx)
- [ui/app/routes/observability/inferences/InferencesTable.tsx](ui/app/routes/observability/inferences/InferencesTable.tsx)
- [ui/app/utils/clickhouse/common.ts](ui/app/utils/clickhouse/common.ts)
- [ui/app/utils/clickhouse/feedback.test.ts](ui/app/utils/clickhouse/feedback.test.ts)
- [ui/app/utils/clickhouse/feedback.ts](ui/app/utils/clickhouse/feedback.ts)
- [ui/app/utils/clickhouse/inference.server.ts](ui/app/utils/clickhouse/inference.server.ts)
- [ui/app/utils/clickhouse/inference.test.ts](ui/app/utils/clickhouse/inference.test.ts)
- [ui/app/utils/clickhouse/inference.ts](ui/app/utils/clickhouse/inference.ts)
- [ui/app/utils/resolve.server.test.ts](ui/app/utils/resolve.server.test.ts)
- [ui/app/utils/resolve.server.ts](ui/app/utils/resolve.server.ts)
- [ui/app/utils/tensorzero/tensorzero.ts](ui/app/utils/tensorzero/tensorzero.ts)
- [ui/e2e_tests/observability.functions.spec.ts](ui/e2e_tests/observability.functions.spec.ts)

</details>



Dataset management provides CRUD operations for datasets and datapoints in TensorZero. Datasets are named collections of datapoints used for evaluation runs and optimization workflows. Each datapoint represents a function input/output pair with associated metadata, supporting both chat and JSON inference types.

For information about using datasets in evaluation workflows, see [Evaluation Framework](#10.1). For storage implementation details, see [ClickHouse Integration](#8.1).

## Core Concepts

### Datasets and Datapoints

A **dataset** is a named collection of datapoints identified by `dataset_name`. Datasets are not explicitly created—they come into existence when the first datapoint with that dataset name is inserted.

A **datapoint** is a single data item belonging to a specific function. Datapoints have different structures depending on the function type:

- **Chat Datapoints**: Contain `input` (StoredInput), `output` (Vec<ContentBlockChatOutput>), and `tool_params` (ToolCallConfigDatabaseInsert)
- **JSON Datapoints**: Contain `input` (StoredInput), `output` (JsonInferenceOutput), and `output_schema` (JSON schema)

Both types support:
- `id`: UUIDv7 identifier
- `name`: Optional human-readable name
- `episode_id`: Optional episode grouping
- `tags`: Key-value metadata
- `source_inference_id`: Optional reference to originating inference
- `is_custom`: Flag indicating manual creation vs. generated from inference

Sources: [crates/tensorzero-core/src/db/datasets.rs:20-151](), [crates/tensorzero-core/src/endpoints/datasets/v1/types.rs:34-107]()

### Versioning and Soft Deletion

Datapoints use immutable versioning with soft deletion. When a datapoint is updated or deleted:

1. The original row receives a non-null `staled_at` timestamp.
2. For updates, a new row is inserted with a new `id` and the updated fields.
3. Queries exclude staled datapoints by default using `WHERE staled_at IS NULL`.

This approach preserves historical data for audit trails while allowing evaluation runs to reference specific datapoint versions.

Sources: [crates/tensorzero-core/src/db/clickhouse/dataset_queries.rs:311-375](), [crates/tensorzero-core/src/endpoints/datasets/v1/update_datapoints.rs:216-252]()

## Data Model

### Code to Database Mapping

```mermaid
classDiagram
    class DatapointInsert {
        <<enumeration>>
        Chat
        Json
    }
    class ChatInferenceDatapoint {
        <<ClickHouse Table>>
        UUID id
        String dataset_name
        String input
        String output
        DateTime staled_at
    }
    class JsonInferenceDatapoint {
        <<ClickHouse Table>>
        UUID id
        String dataset_name
        String input
        String output
        String output_schema
        DateTime staled_at
    }
    DatapointInsert ..> ChatInferenceDatapoint : "Serialized via insert_datapoints()"
    DatapointInsert ..> JsonInferenceDatapoint : "Serialized via insert_datapoints()"
```

**ClickHouse Table Structure**

Datapoints are stored in two ClickHouse tables using the `ReplacingMergeTree` engine:

- `ChatInferenceDatapoint`: Stores chat function datapoints.
- `JsonInferenceDatapoint`: Stores JSON function datapoints.

Both tables are indexed by `(dataset_name, function_name, id, updated_at)` and use `updated_at` as the version column for merges. The `FINAL` modifier is used in queries to retrieve only the latest version of each datapoint.

Sources: [crates/tensorzero-core/src/db/datasets.rs:40-151](), [crates/tensorzero-core/src/db/clickhouse/dataset_queries.rs:148-166]()

## API Endpoints

### Request Handling Flow

```mermaid
graph TB
    subgraph "Gateway Endpoints"
        ListV1["POST /v1/datasets/{dataset_name}/list_datapoints"]
        FromInferencesV1["POST /v1/datasets/{dataset_name}/from_inferences"]
        UpdateV1["PATCH /v1/datasets/{dataset_name}/datapoints"]
    end
    
    subgraph "Handlers"
        list_datapoints_handler["list_datapoints_handler"]
        create_from_inferences_handler["create_from_inferences_handler"]
        update_datapoints_handler["update_datapoints_handler"]
    end
    
    subgraph "Core Logic (DatasetQueries Trait)"
        get_datapoints["get_datapoints()"]
        insert_datapoints["insert_datapoints()"]
        stale_datapoint["stale_datapoint()"]
    end
    
    ListV1 --> list_datapoints_handler
    FromInferencesV1 --> create_from_inferences_handler
    UpdateV1 --> update_datapoints_handler
    
    list_datapoints_handler --> get_datapoints
    create_from_inferences_handler --> insert_datapoints
    update_datapoints_handler --> get_datapoints
    update_datapoints_handler --> stale_datapoint
    update_datapoints_handler --> insert_datapoints
```

**Public V1 API Endpoints**

The primary API surface uses versioned endpoints under `/v1/datasets/`:

- `POST /v1/datasets/{dataset_name}/datapoints`: Create one or more datapoints.
- `PATCH /v1/datasets/{dataset_name}/datapoints`: Update datapoints (creates new versions).
- `PATCH /v1/datasets/{dataset_name}/datapoints/metadata`: Update metadata without versioning.
- `DELETE /v1/datasets/{dataset_name}/datapoints`: Delete multiple datapoints by ID.
- `DELETE /v1/datasets/{dataset_name}`: Delete entire dataset.
- `POST /v1/datasets/{dataset_name}/list_datapoints`: List with filtering and pagination.
- `POST /v1/datasets/get_datapoints`: Get specific datapoints by ID (cross-dataset).
- `POST /v1/datasets/{dataset_name}/from_inferences`: Create datapoints from inference results.

**Internal API Endpoints**

Internal routes used by the UI and autopilot system:

- `POST /internal/datasets/{dataset_name}/datapoints/clone`: Clone datapoints to another dataset.
- `GET /internal/datasets/{dataset_name}/datapoints/count`: Count datapoints in dataset.
- `GET /internal/datasets`: List all datasets with metadata.

Sources: [crates/tensorzero-core/src/endpoints/datasets/v1/mod.rs:1-11](), [ui/app/utils/tensorzero/tensorzero.ts:142-212]()

## DatasetQueries Trait

The `DatasetQueries` trait defines the interface for all dataset operations, implemented by `ClickHouseConnectionInfo`.

| Function | Purpose |
| :--- | :--- |
| `insert_datapoints` | Batch insert of `DatapointInsert` variants into ClickHouse. |
| `get_datapoints` | Retrieves datapoints based on filters, pagination, and dataset name. |
| `delete_datapoints` | Soft deletes datapoints by setting `staled_at`. |
| `get_dataset_metadata` | Aggregates dataset names and counts for listing. |
| `stale_datapoint` | Marks a specific datapoint version as stale. |

Sources: [crates/tensorzero-core/src/db/datasets.rs:311-375](), [crates/tensorzero-core/src/db/clickhouse/dataset_queries.rs:1-800]()

## Creating Datapoints from Inferences

The `create_from_inferences_handler` allows creating datapoints directly from observability data.

1. **Selection**: Inferences are selected by explicit IDs or by a query filter (tags, metrics, etc.).
2. **Output Mapping**: The `output_source` parameter defines what becomes the datapoint's ground truth:
   - `Inference`: The original model response.
   - `Demonstration`: The latest demonstration feedback provided for that inference.
   - `None`: Creates an input-only datapoint.
3. **Insertion**: The resulting data is wrapped in `DatapointInsert` and written to ClickHouse.

Sources: [crates/tensorzero-core/src/endpoints/datasets/v1/create_from_inferences.rs:24-130](), [crates/tensorzero-core/src/endpoints/datasets/v1/types.rs:195-251]()

## UI Integration

The React UI provides views for managing these entities:

- **Dataset List**: Displays all datasets and their datapoint counts using `listDatasets` [ui/app/routes/datasets/route.tsx:13-23]().
- **Dataset Detail**: Shows a table of datapoints with filtering by function name or search query [ui/app/routes/datasets/$dataset_name/route.tsx:58-71]().
- **Datapoint Detail**: Allows editing input/output and metadata. Changes trigger the `updateDatapoint` action, which handles the versioning logic [ui/app/routes/datasets/$dataset_name/datapoint/$id/route.tsx:162-172]().
- **Inference to Datapoint**: From any inference view, users can "Add to Dataset", which calls the `/from-inference` API [ui/app/routes/observability/inferences/$inference_id/route.tsx:52-64]().

Sources: [ui/app/routes/datasets/route.tsx:1-56](), [ui/app/routes/datasets/$dataset_name/route.tsx:1-211](), [ui/app/routes/datasets/$dataset_name/datapoint/$id/route.tsx:1-200]()

---

# Page: Feedback System

# Feedback System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui/app/components/feedback/FeedbackTable.tsx](ui/app/components/feedback/FeedbackTable.tsx)
- [ui/app/components/feedback/TagsBadges.test.tsx](ui/app/components/feedback/TagsBadges.test.tsx)
- [ui/app/components/feedback/TagsBadges.tsx](ui/app/components/feedback/TagsBadges.tsx)
- [ui/app/components/function/variant/VariantLink.tsx](ui/app/components/function/variant/VariantLink.tsx)
- [ui/app/components/ui/LegacyStructuredPromptBadge.tsx](ui/app/components/ui/LegacyStructuredPromptBadge.tsx)
- [ui/app/components/ui/TableItems.tsx](ui/app/components/ui/TableItems.tsx)
- [ui/app/routes/api/function/$function_name/feedback_counts.route.ts](ui/app/routes/api/function/$function_name/feedback_counts.route.ts)
- [ui/app/utils/clickhouse/common.ts](ui/app/utils/clickhouse/common.ts)
- [ui/app/utils/clickhouse/feedback.test.ts](ui/app/utils/clickhouse/feedback.test.ts)
- [ui/app/utils/clickhouse/feedback.ts](ui/app/utils/clickhouse/feedback.ts)
- [ui/app/utils/clickhouse/inference.server.ts](ui/app/utils/clickhouse/inference.server.ts)
- [ui/app/utils/clickhouse/inference.test.ts](ui/app/utils/clickhouse/inference.test.ts)
- [ui/app/utils/clickhouse/inference.ts](ui/app/utils/clickhouse/inference.ts)
- [ui/app/utils/resolve.server.test.ts](ui/app/utils/resolve.server.test.ts)
- [ui/app/utils/resolve.server.ts](ui/app/utils/resolve.server.ts)
- [ui/app/utils/tensorzero/tensorzero.ts](ui/app/utils/tensorzero/tensorzero.ts)

</details>



## Purpose and Scope

The Feedback System enables TensorZero to collect, store, and query human and automated evaluations of inference results. This system provides the observability foundation for experimentation, evaluation ([10.1]()), and optimization ([10.2]()). Feedback is attached to either individual inferences or entire episodes using metrics defined in the configuration file.

The system is designed to handle multiple feedback types, including binary judgments, numeric scores, free-form text, and high-fidelity demonstrations.

## Overview

The feedback system operates through a simple workflow:

1.  **Define metrics** in `tensorzero.toml` specifying the type and optimization direction `[crates/tensorzero-core/src/config/metric.rs:1-50]()`.
2.  **Submit feedback** via the `/feedback` endpoint, associating values with inferences or episodes `[crates/tensorzero-core/src/endpoints/feedback.rs:15-100]()`.
3.  **Query feedback** through database traits for analysis and visualization `[crates/tensorzero-core/src/db/feedback.rs:20-40]()`.
4.  **Leverage feedback** in adaptive experimentation and evaluation pipelines.

Feedback is stored in ClickHouse tables specialized by metric type (boolean, float, comment, demonstration), enabling efficient querying and aggregation across large volumes of data.

## Feedback Request Flow

The following diagram illustrates the flow from an API request to the persistence layer, highlighting key code entities.

```mermaid
sequenceDiagram
    participant Client
    participant API as "endpoints::feedback::feedback"
    participant DB as "DelegatingDatabaseConnection"
    participant Batch as "PostgresBatchSender / ClickHouse"

    Client->>API: POST /feedback (Params)
    Note over API: crates/tensorzero-core/src/endpoints/feedback.rs
    API->>API: Validate metric_name in Config
    API->>API: Validate value type matches MetricConfigType

    alt Validation Success
        API->>DB: insert_feedback(FeedbackRow)
        Note over DB: crates/tensorzero-core/src/db/delegating_connection.rs
        DB->>Batch: write(row)
        Batch-->>API: Success
        API-->>Client: 200 OK {feedback_id}
    else Validation Failure
        API-->>Client: 400 Bad Request
    end
```

**Sources:** `[crates/tensorzero-core/src/endpoints/feedback.rs:15-100]()`, `[crates/tensorzero-core/src/db/delegating_connection.rs:20-50]()`, `[crates/tensorzero-core/src/db/feedback.rs:20-40]()`

## Metric Types

TensorZero supports four metric types, each represented by a variant in the `MetricConfigType` enum and stored in specialized database structures.

| Metric Type | Value Type | Use Case | Core Row Type |
| :--- | :--- | :--- | :--- |
| `boolean` | `bool` | Binary classifications (correct/incorrect) | `BooleanMetricFeedbackRow` |
| `float` | `f64` | Numeric scores (quality ratings) | `FloatMetricFeedbackRow` |
| `comment` | `String` | Human annotations and explanations | `CommentFeedbackRow` |
| `demonstration` | `JSON` | Corrected outputs for fine-tuning | `DemonstrationFeedbackRow` |

### Metric Configuration
Metrics are defined in `tensorzero.toml`. The `MetricConfig` struct governs how these are parsed and validated.

*   **Level**: Can be `inference` or `episode` `[crates/tensorzero-core/src/config/metric.rs:88-93]()`.
*   **Optimize**: Direction for improvement (`max` or `min`) `[crates/tensorzero-core/src/config/metric.rs:78-83]()`.

**Sources:** `[crates/tensorzero-core/src/config/metric.rs:55-100]()`, `[crates/tensorzero-core/src/db/feedback.rs:20-30]()`

## Submitting Feedback

### POST /feedback Endpoint
The gateway handles feedback through the `feedback` function in `crates/tensorzero-core/src/endpoints/feedback.rs`. It accepts a `Params` struct containing:

*   `metric_name`: Must match a key in the configuration `[crates/tensorzero-core/src/endpoints/feedback.rs:15-25]()`.
*   `value`: A `serde_json::Value` that is cast to the appropriate type.
*   `inference_id` / `episode_id`: Target identifiers (at least one must be present) `[crates/tensorzero-core/src/endpoints/feedback.rs:20-35]()`.
*   `tags`: A `HashMap<String, String>` for metadata `[crates/tensorzero-core/src/endpoints/feedback.rs:36-40]()`.

The UI client uses the `TensorZeroClient.feedback` method to send feedback requests `[ui/app/utils/tensorzero/tensorzero.ts:168-178]()`. The `FeedbackRequestSchema` defines the expected payload for these requests `[ui/app/utils/tensorzero/tensorzero.ts:105-114]()`.

### Tagging System
The tagging system allows for arbitrary metadata. In the UI, these are rendered using the `TagsBadges` component `[ui/app/components/feedback/TagsBadges.tsx:1-20]()`. Tags are stored as a JSON column in ClickHouse for flexible filtering.

**Sources:** `[crates/tensorzero-core/src/endpoints/feedback.rs:15-100]()`, `[ui/app/components/feedback/TagsBadges.tsx:1-20]()`, `[ui/app/utils/tensorzero/tensorzero.ts:105-114]()`, `[ui/app/utils/tensorzero/tensorzero.ts:168-178]()`

## Querying and Visualization

### Database Traits
The `FeedbackQueries` trait defines the interface for retrieving feedback from the datastore.

*   `query_feedback_by_target_id`: Retrieves all feedback associated with a specific UUID `[crates/tensorzero-core/src/db/feedback.rs:117-125]()`.
*   `query_boolean_feedback` / `query_float_feedback`: Specialized helpers for tests and evaluations `[crates/evaluations/tests/e2e/tests.rs:115-154]()`.

The `TensorZeroClient` provides a `getFeedbackByTargetId` method for querying feedback from the UI `[ui/app/utils/tensorzero/tensorzero.ts:187-209]()`. This method supports pagination parameters like `before`, `after`, and `limit`.

### UI Feedback Table
The TensorZero UI uses the `FeedbackTable` component to display collected data `[ui/app/components/feedback/FeedbackTable.tsx:39-168]()`. It includes logic to identify "overwritten" feedback—where multiple values exist for the same metric on one target, the UI highlights the most recent record `[ui/app/components/feedback/FeedbackTable.tsx:53-85]()`. The `pollForFeedbackItem` utility is used to asynchronously check for newly submitted feedback in the UI `[ui/app/utils/clickhouse/feedback.ts:14-44]()`.

```mermaid
graph TD
    subgraph "UI Component Space"
        FT["FeedbackTable.tsx"]
        FV["FeedbackValue.tsx"]
        HB["HumanFeedbackForm.tsx"]
        TZClient["TensorZeroClient"]
    end

    subgraph "Code Entity Space (tensorzero-core)"
        FQ["trait FeedbackQueries"]
        FR["enum FeedbackRow"]
        DB["DelegatingDatabaseConnection"]
    end

    FT -- "renders" --> FR
    HB -- "submits via" --> TZClient
    TZClient -- "calls POST /feedback" --> FQ
    TZClient -- "calls GET /internal/feedback/{targetId}" --> FQ
    FQ -- "implemented by" --> DB
    DB -- "returns" --> FR
```

**Sources:** `[ui/app/components/feedback/FeedbackTable.tsx:39-168]()`, `[crates/tensorzero-core/src/db/feedback.rs:20-40]()`, `[ui/app/components/feedback/HumanFeedbackForm.tsx:34-191]()`, `[ui/app/utils/tensorzero/tensorzero.ts:187-209]()`, `[ui/app/utils/clickhouse/feedback.ts:14-44]()`

## Integration with Evaluation

The feedback system is the backbone of the Evaluation framework. When an evaluator (like `llm_judge` or `typescript_judge`) runs, it generates feedback programmatically.

1.  **Evaluator Execution**: An evaluator processes an inference result.
2.  **Feedback Generation**: The result is converted into a `FeedbackRow`.
3.  **Persistence**: The gateway or evaluation runner calls `insert_feedback`.
4.  **Analysis**: Pass/fail rates are calculated by querying these feedback records.

**Sources:** `[crates/evaluations/tests/e2e/tests.rs:115-154]()`, `[crates/tensorzero-core/src/evaluations/mod.rs:1-100]()`

## Data Model (Persistence)

Feedback is stored in specialized tables to optimize for analytical queries.

| Table | Primary Purpose |
| :--- | :--- |
| `BooleanMetricFeedback` | Binary metrics (e.g., "is_correct") |
| `FloatMetricFeedback` | Scalar metrics (e.g., "sentiment_score") |
| `CommentFeedback` | Textual notes and human reviews |
| `DemonstrationFeedback` | Gold-standard outputs for RFT/SFT |

Each record includes a `snapshot_hash`, which links the feedback to the specific version of the `tensorzero.toml` configuration that was active when the feedback was processed `[crates/tensorzero-core/tests/e2e/feedback.rs:140-155]()`.

**Sources:** `[crates/tensorzero-core/src/db/feedback.rs:20-50]()`, `[crates/tensorzero-core/tests/e2e/feedback.rs:140-155]()`

---

# Page: Observability and Monitoring

# Observability and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tensorzero-core/src/cache.rs](crates/tensorzero-core/src/cache.rs)
- [crates/tensorzero-core/src/embeddings.rs](crates/tensorzero-core/src/embeddings.rs)
- [crates/tensorzero-core/src/model.rs](crates/tensorzero-core/src/model.rs)
- [crates/tensorzero-core/src/observability/genai_conventions.rs](crates/tensorzero-core/src/observability/genai_conventions.rs)
- [crates/tensorzero-core/src/observability/mod.rs](crates/tensorzero-core/src/observability/mod.rs)
- [crates/tensorzero-core/src/observability/openinference_conventions.rs](crates/tensorzero-core/src/observability/openinference_conventions.rs)
- [crates/tensorzero-core/src/providers/dummy.rs](crates/tensorzero-core/src/providers/dummy.rs)
- [crates/tensorzero-core/src/variant/best_of_n_sampling.rs](crates/tensorzero-core/src/variant/best_of_n_sampling.rs)
- [crates/tensorzero-core/src/variant/chat_completion/mod.rs](crates/tensorzero-core/src/variant/chat_completion/mod.rs)
- [crates/tensorzero-core/src/variant/dicl.rs](crates/tensorzero-core/src/variant/dicl.rs)
- [crates/tensorzero-core/src/variant/mixture_of_n.rs](crates/tensorzero-core/src/variant/mixture_of_n.rs)
- [crates/tensorzero-core/src/variant/mod.rs](crates/tensorzero-core/src/variant/mod.rs)
- [crates/tensorzero-core/tests/e2e/db/cache_queries.rs](crates/tensorzero-core/tests/e2e/db/cache_queries.rs)
- [crates/tensorzero-core/tests/e2e/otel.rs](crates/tensorzero-core/tests/e2e/otel.rs)
- [docs/operations/centralize-auth-rate-limits-and-more.mdx](docs/operations/centralize-auth-rate-limits-and-more.mdx)
- [docs/operations/enforce-custom-rate-limits.mdx](docs/operations/enforce-custom-rate-limits.mdx)
- [docs/operations/export-opentelemetry-traces.mdx](docs/operations/export-opentelemetry-traces.mdx)
- [docs/operations/set-up-auth-for-tensorzero.mdx](docs/operations/set-up-auth-for-tensorzero.mdx)
- [examples/docs/guides/operations/centralize-auth-rate-limits-and-more/auth/inference.sh](examples/docs/guides/operations/centralize-auth-rate-limits-and-more/auth/inference.sh)
- [examples/docs/guides/operations/centralize-auth-rate-limits-and-more/dynamic-credentials/inference.sh](examples/docs/guides/operations/centralize-auth-rate-limits-and-more/dynamic-credentials/inference.sh)
- [examples/docs/guides/operations/centralize-auth-rate-limits-and-more/simple/inference.sh](examples/docs/guides/operations/centralize-auth-rate-limits-and-more/simple/inference.sh)
- [examples/docs/guides/operations/organize-your-configuration/README.md](examples/docs/guides/operations/organize-your-configuration/README.md)
- [examples/docs/guides/operations/track-usage-and-cost/openai_sdk.py](examples/docs/guides/operations/track-usage-and-cost/openai_sdk.py)
- [examples/guides/opentelemetry-otlp/README.md](examples/guides/opentelemetry-otlp/README.md)
- [examples/guides/opentelemetry-otlp/config/tensorzero.toml](examples/guides/opentelemetry-otlp/config/tensorzero.toml)
- [examples/guides/opentelemetry-otlp/docker-compose.yml](examples/guides/opentelemetry-otlp/docker-compose.yml)
- [examples/guides/opentelemetry-otlp/jaeger-config.yaml](examples/guides/opentelemetry-otlp/jaeger-config.yaml)

</details>



## Purpose and Scope

This document describes TensorZero's observability and monitoring infrastructure, which provides visibility into system behavior, performance, and usage. The system includes distributed tracing via OpenTelemetry, Prometheus metrics, structured logging, data persistence with batch writes, and pseudonymous usage analytics.

For details on the distributed tracing implementation, see [Distributed Tracing](#9.1). For details on metric types and configuration, see [Metrics and Prometheus](#9.2). For details on logging and overhead tracking, see [Request Logging and Overhead Tracking](#9.3).

## Observability Architecture Overview

```mermaid
graph TB
    subgraph "Request Processing"
        GatewayRequest["Gateway Request<br/>/inference, /feedback"]
        InFlightTracker["InFlightRequestsData<br/>Per-route counters"]
        OtelSpan["OpenTelemetry Span<br/>Trace context"]
    end
    
    subgraph "Logging Layer"
        StructuredLogs["Structured Logs<br/>tracing framework"]
        LogFormat["Log Format<br/>JSON or Text"]
        DebugMode["Debug Mode<br/>gateway.debug config"]
    end
    
    subgraph "Metrics Collection"
        PrometheusMetrics["Prometheus Metrics<br/>/metrics endpoint"]
        MetricsConfig["gateway.metrics config<br/>MetricsConfig struct"]
        UsageTracking["Usage Tracking<br/>Tokens, costs, counts"]
    end
    
    subgraph "Distributed Tracing"
        OtlpExporter["OTLP Exporter<br/>gRPC via Tonic"]
        TraceConfig["OtlpTracesConfig<br/>Endpoint & headers"]
        SpanLifecycle["Span Lifecycle<br/>Creation → Export → Shutdown"]
    end
    
    subgraph "Data Persistence"
        BatchWriter["Batch Writer<br/>ClickHouse/Postgres"]
        AsyncWrites["Async Writes<br/>gateway.observability.async_writes"]
        BatchConfig["BatchWritesConfig<br/>flush_interval_ms, max_rows"]
        SnapshotHash["Snapshot Hash<br/>Config versioning"]
    end
    
    subgraph "Usage Analytics"
        HowdyService["Howdy Service<br/>howdy_loop in howdy.rs"]
        DeploymentID["Deployment ID<br/>64-char hex hash"]
        UsageReport["HowdyReportBody<br/>Every 6 hours"]
    end
    
    GatewayRequest --> InFlightTracker
    GatewayRequest --> OtelSpan
    GatewayRequest --> StructuredLogs
    
    OtelSpan --> OtlpExporter
    TraceConfig --> OtlpExporter
    OtlpExporter --> SpanLifecycle
    
    StructuredLogs --> LogFormat
    DebugMode --> StructuredLogs
    
    GatewayRequest --> PrometheusMetrics
    MetricsConfig --> PrometheusMetrics
    UsageTracking --> PrometheusMetrics
    
    GatewayRequest --> BatchWriter
    BatchConfig --> BatchWriter
    AsyncWrites --> BatchWriter
    BatchWriter --> SnapshotHash
    
    UsageTracking --> HowdyService
    DeploymentID --> HowdyService
    HowdyService --> UsageReport
```

**Sources:** [crates/tensorzero-core/src/observability/mod.rs:8-15](), [crates/tensorzero-core/src/howdy.rs:74-128](), [crates/tensorzero-core/src/config/gateway.rs:59-63]()

## Configuration-Driven Observability

TensorZero's observability features are configured through the `tensorzero.toml` file under the `[gateway]` section. The system supports multiple backends and can be enabled/disabled without code changes.

### Observability Configuration Structure

| Configuration Section | Purpose | Key Options |
|----------------------|---------|-------------|
| `gateway.observability.enabled` | Enable/disable observability data collection | `true`, `false`, or unset (auto-detect) |
| `gateway.observability.backend` | Primary datastore for observability | `"clickhouse"`, `"postgres"`, or unset (auto-detect) |
| `gateway.observability.batch_writes` | Batch write configuration | `enabled`, `flush_interval_ms`, `max_rows` |
| `gateway.observability.async_writes` | Asynchronous write behavior | `true` or `false` |
| `gateway.export.otlp.traces` | OpenTelemetry trace export | `enabled`, `extra_headers` |
| `gateway.metrics` | Prometheus metrics endpoint | `tensorzero_inference_latency_overhead_seconds_buckets` |
| `gateway.debug` | Debug logging mode | `true` or `false` |
| `gateway.disable_pseudonymous_usage_analytics` | Howdy analytics | `true` or `false` |

**Sources:** [crates/tensorzero-core/src/config/gateway.rs:163-183](), [crates/tensorzero-core/src/config/gateway.rs:59-63](), [crates/tensorzero-core/src/howdy.rs:64-69]()

## Distributed Tracing with OpenTelemetry

TensorZero integrates OpenTelemetry Protocol (OTLP) for distributed tracing, enabling end-to-end request visibility across the inference pipeline.

### OTLP Initialization Flow

The `setup_observability` function registers a global `tracing` subscriber. If OTLP is enabled in the configuration, an OpenTelemetry layer is attached to export spans to an external collector.

**Key Implementation Details:**
- **Endpoint Support:** TensorZero currently only supports gRPC endpoints for OTLP trace export via `tonic` [docs/operations/export-opentelemetry-traces.mdx:49-52]().
- **Delayed Configuration:** Because `tracing` must be set up before config parsing to capture startup logs, TensorZero uses an `ObservabilityHandle` to apply OTLP settings after the config is loaded [crates/tensorzero-core/src/observability/mod.rs:11-14]().
- **Custom Headers:** Users can attach custom HTTP headers to OTLP export requests using the `extra_headers` configuration or per-request via `tensorzero-otlp-traces-extra-header-` [crates/tensorzero-core/src/observability/mod.rs:17-22]().

For details, see [Distributed Tracing](#9.1).

**Sources:** [crates/tensorzero-core/src/observability/mod.rs:8-16](), [docs/operations/export-opentelemetry-traces.mdx:94-108]()

## Metrics and Prometheus

TensorZero exposes Prometheus-compatible metrics via a dedicated HTTP endpoint. This includes counters for requests, inferences, and token usage, as well as histograms for overhead tracking.

### Metrics and Internal Tracking

```mermaid
graph TD
    subgraph "Internal Metrics [internal_metrics.rs]"
        T0_INF_TOTAL["TENSORZERO_INFERENCES_TOTAL"]
        T0_IN_TOKENS["TENSORZERO_INPUT_TOKENS_TOTAL"]
        T0_OUT_TOKENS["TENSORZERO_OUTPUT_TOKENS_TOTAL"]
    end
    
    subgraph "Prometheus Export"
        PROM_REQ["tensorzero_requests_total"]
        PROM_LAT["tensorzero_inference_latency_overhead_seconds"]
    end
    
    Inference["/inference endpoint"] -->|Increment| T0_INF_TOTAL
    Inference -->|Record| PROM_REQ
    Inference -->|Measure| PROM_LAT
```

**Sources:** [crates/tensorzero-core/src/endpoints/embeddings.rs:104-118](), [crates/tensorzero-core/src/config/gateway.rs:52-63](), [crates/tensorzero-core/tests/e2e/prometheus.rs:14-20]()

### Overhead Tracking

TensorZero measures its own internal processing time (overhead) separately from model latency. This is exposed via the `tensorzero_inference_latency_overhead_seconds` histogram, which has configurable buckets [crates/tensorzero-core/src/config/gateway.rs:52-63]().

For details, see [Metrics and Prometheus](#9.2).

## Request Logging and Data Persistence

TensorZero uses the `tracing` framework for structured logging and persists observability data to ClickHouse or Postgres with configurable batch writing.

### Batch Write Architecture

The system uses `BatchSender` to buffer inference and feedback records. Flushing is triggered by a `flush_interval_ms` timer, a `max_rows` threshold, or during gateway shutdown [crates/tensorzero-core/src/config/gateway.rs:16-23]().

### Snapshot Hash Tracking

To ensure that inference results can be correlated with the exact configuration active at the time, TensorZero computes a deterministic `SnapshotHash` for every config version. This hash is stored in the `ConfigSnapshot` table along with the raw TOML and templates [crates/tensorzero-core/src/config/snapshot/config_snapshot.rs:14-22]().

For details, see [Request Logging and Overhead Tracking](#9.3).

**Sources:** [crates/tensorzero-core/src/config/snapshot/config_snapshot.rs:59-78](), [crates/tensorzero-core/tests/e2e/db/config_queries.rs:41-75]()

## Pseudonymous Usage Analytics (Howdy)

TensorZero includes an opt-out pseudonymous usage analytics system called "Howdy" that reports aggregate usage statistics to the TensorZero team every 6 hours [crates/tensorzero-core/src/howdy.rs:1-10]().

- **Deployment ID:** A 64-character hex hash identifying the deployment. It is synchronized between ClickHouse and Postgres to ensure consistency [crates/tensorzero-core/src/howdy.rs:156-180]().
- **Data Collected:** Opaque counts of inferences and feedbacks, gateway version, and token totals [crates/tensorzero-core/src/howdy.rs:11-21]().
- **Opt-out:** Can be disabled via `TENSORZERO_DISABLE_PSEUDONYMOUS_USAGE_ANALYTICS=1` [crates/tensorzero-core/src/howdy.rs:64-69]().

**Sources:** [crates/tensorzero-core/src/howdy.rs:57-72](), [crates/tensorzero-core/src/howdy.rs:184-198]()

---

# Page: Distributed Tracing

# Distributed Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tensorzero-core/src/cache.rs](crates/tensorzero-core/src/cache.rs)
- [crates/tensorzero-core/src/embeddings.rs](crates/tensorzero-core/src/embeddings.rs)
- [crates/tensorzero-core/src/model.rs](crates/tensorzero-core/src/model.rs)
- [crates/tensorzero-core/src/observability/genai_conventions.rs](crates/tensorzero-core/src/observability/genai_conventions.rs)
- [crates/tensorzero-core/src/observability/mod.rs](crates/tensorzero-core/src/observability/mod.rs)
- [crates/tensorzero-core/src/observability/openinference_conventions.rs](crates/tensorzero-core/src/observability/openinference_conventions.rs)
- [crates/tensorzero-core/src/providers/dummy.rs](crates/tensorzero-core/src/providers/dummy.rs)
- [crates/tensorzero-core/src/variant/best_of_n_sampling.rs](crates/tensorzero-core/src/variant/best_of_n_sampling.rs)
- [crates/tensorzero-core/src/variant/chat_completion/mod.rs](crates/tensorzero-core/src/variant/chat_completion/mod.rs)
- [crates/tensorzero-core/src/variant/dicl.rs](crates/tensorzero-core/src/variant/dicl.rs)
- [crates/tensorzero-core/src/variant/mixture_of_n.rs](crates/tensorzero-core/src/variant/mixture_of_n.rs)
- [crates/tensorzero-core/src/variant/mod.rs](crates/tensorzero-core/src/variant/mod.rs)
- [crates/tensorzero-core/tests/e2e/db/cache_queries.rs](crates/tensorzero-core/tests/e2e/db/cache_queries.rs)
- [crates/tensorzero-core/tests/e2e/otel.rs](crates/tensorzero-core/tests/e2e/otel.rs)
- [docs/operations/centralize-auth-rate-limits-and-more.mdx](docs/operations/centralize-auth-rate-limits-and-more.mdx)
- [docs/operations/enforce-custom-rate-limits.mdx](docs/operations/enforce-custom-rate-limits.mdx)
- [docs/operations/export-opentelemetry-traces.mdx](docs/operations/export-opentelemetry-traces.mdx)
- [docs/operations/set-up-auth-for-tensorzero.mdx](docs/operations/set-up-auth-for-tensorzero.mdx)
- [examples/docs/guides/operations/centralize-auth-rate-limits-and-more/auth/inference.sh](examples/docs/guides/operations/centralize-auth-rate-limits-and-more/auth/inference.sh)
- [examples/docs/guides/operations/centralize-auth-rate-limits-and-more/dynamic-credentials/inference.sh](examples/docs/guides/operations/centralize-auth-rate-limits-and-more/dynamic-credentials/inference.sh)
- [examples/docs/guides/operations/centralize-auth-rate-limits-and-more/simple/inference.sh](examples/docs/guides/operations/centralize-auth-rate-limits-and-more/simple/inference.sh)
- [examples/docs/guides/operations/organize-your-configuration/README.md](examples/docs/guides/operations/organize-your-configuration/README.md)
- [examples/docs/guides/operations/track-usage-and-cost/openai_sdk.py](examples/docs/guides/operations/track-usage-and-cost/openai_sdk.py)
- [examples/guides/opentelemetry-otlp/README.md](examples/guides/opentelemetry-otlp/README.md)
- [examples/guides/opentelemetry-otlp/config/tensorzero.toml](examples/guides/opentelemetry-otlp/config/tensorzero.toml)
- [examples/guides/opentelemetry-otlp/docker-compose.yml](examples/guides/opentelemetry-otlp/docker-compose.yml)
- [examples/guides/opentelemetry-otlp/jaeger-config.yaml](examples/guides/opentelemetry-otlp/jaeger-config.yaml)

</details>



## Overview

TensorZero's distributed tracing system provides detailed observability into inference requests using OpenTelemetry (OTLP). The system captures the full execution path of each inference through a hierarchical span structure, from the initial HTTP request through function dispatch, variant execution, model inference, and provider communication. This allows operators to analyze request latency, debug issues, and understand system behavior in production.

For metrics-based monitoring (Prometheus), see [Metrics and Prometheus](#9.2). For request logging, see [Request Logging and Overhead Tracking](#9.3).

Sources: [docs/operations/export-opentelemetry-traces.mdx:7-14]()

## Configuration

### Enabling OTLP Traces

OTLP tracing is configured in `tensorzero.toml` under the `gateway` section. It requires enabling the feature and setting an external endpoint.

```toml
[gateway]
export.otlp.traces.enabled = true

# Optional: static headers for all OTLP export requests
[gateway.export.otlp.traces.extra_headers]
space_id = "my-workspace-123"
"X-Environment" = "production"
```

The following environment variable must be set in the gateway container:

- `OTEL_EXPORTER_OTLP_TRACES_ENDPOINT`: The OTLP endpoint URL (e.g., `http://jaeger:4317`). TensorZero only supports gRPC endpoints for OTLP trace export; HTTP endpoints are not supported.

Sources: [docs/operations/export-opentelemetry-traces.mdx:35-52](), [examples/guides/opentelemetry-otlp/config/tensorzero.toml:5-7]()

### Dynamic Configuration

Users can attach custom HTTP headers and OpenTelemetry attributes dynamically on a per-request basis by prefixing headers in the incoming request:

*   **Headers:** Prefix with `tensorzero-otlp-traces-extra-header-` (e.g., `tensorzero-otlp-traces-extra-header-user-id: user-123`).
*   **Attributes:** Prefix with `tensorzero-otlp-traces-extra-attribute-` (e.g., `tensorzero-otlp-traces-extra-attribute-is-test: true`).

Sources: [docs/operations/export-opentelemetry-traces.mdx:110-120](), [docs/operations/export-opentelemetry-traces.mdx:208-212]()

## Span Hierarchy

TensorZero creates a hierarchical span structure for each inference request, allowing detailed analysis of where time is spent during processing.

### Span Structure

```mermaid
graph TB
    HTTP["HTTP Request Span<br/>(axum/tower-http)"] --> Function["function_inference<br/>(inference.rs)"]
    Function --> Variant["variant_inference<br/>(variant execution)"]
    Variant --> Model["model_inference<br/>(model.rs)"]
    Model --> Provider["Provider-specific span<br/>e.g., 'embeddings' or 'infer'"]
    Provider --> HTTPClient["TensorzeroHttpClient span<br/>(external request)"]
    
    style Function fill:none
    style Variant fill:none
    style Model fill:none
    style Provider fill:none
```

Sources: [docs/operations/export-opentelemetry-traces.mdx:80-82]()

### Key Instrumented Functions

| Span Name | Code Entity | Key Attributes |
|-----------|-------------|----------------|
| `inference` | `inference_handler` | `function_name`, `episode_id` |
| `embeddings` | `embeddings` | `model`, `num_inputs` |
| `feedback` | `feedback` | `inference_id`, `episode_id`, `metric_name` |

Sources: [crates/tensorzero-core/src/embeddings.rs:20-26](), [crates/tensorzero-core/src/model.rs:20-22](), [crates/tensorzero-core/src/variant/mod.rs:12-12]()

## Data Flow and Context Propagation

Tracing context is propagated through the `InferenceClients` and `EmbeddingsParams` structures to ensure that downstream provider calls are linked to the original request.

### Implementation Logic

1.  **Initialization:** The gateway initializes the OTLP exporter based on `Config`.
2.  **Request Entry:** Axum handlers (e.g., `feedback_handler`) enter an instrumented scope.
3.  **Attribute Recording:** The system records metadata such as `episode_id` or custom tags into the current span using `tracing::Span::current().record()`.
4.  **Propagation:** For downstream calls (like model providers), the `otlp_config` is passed within the `InferenceClients` struct.

```mermaid
sequenceDiagram
    participant API as Gateway API
    participant Core as tensorzero-core
    participant OTLP as OTLP Backend
    
    API->>Core: feedback(params, api_key_ext)
    Note over Core: Enter #[instrument(name="feedback")]
    Core->>Core: span.record("inference_id", ...)
    Core->>Core: span.set_attribute("tags.key", value)
    Core->>OTLP: Export Span (on completion)
```

Sources: [crates/tensorzero-core/src/observability/mod.rs:17-37]()

## Observability vs. Tracing

It is important to distinguish between **Distributed Tracing (OTLP)** and **Core Observability**:

*   **OTLP Traces:** Intended for external monitoring (Jaeger, Datadog). They provide a view of the gateway's activity in the context of the wider infrastructure.
*   **Core Observability:** TensorZero collects richer data (stored in ClickHouse/Postgres) required for internal features like optimization, feedback loops, and the learning flywheel. Disabling pseudonymous usage analytics (`TENSORZERO_DISABLE_PSEUDONYMOUS_USAGE_ANALYTICS`) does not disable OTLP tracing, and vice-versa.

Sources: [docs/operations/export-opentelemetry-traces.mdx:12-14]()

## Usage and Cost Tracking in Traces

When OTLP export is enabled, spans for inference and embeddings include usage attributes once the provider responds.

*   **Non-streaming:** Usage is recorded immediately upon receiving the response from the provider.
*   **Streaming:** For streaming inferences, the final chunk typically contains the usage information, which is then associated with the parent `model_inference` span.
*   **Embeddings:** The `embeddings` function records the number of inputs and model name before dispatching to the provider.

Sources: [crates/tensorzero-core/src/embeddings.rs:104-118](), [crates/tensorzero-core/src/model.rs:105-113]()

## Troubleshooting and Examples

A complete runnable example of exporting traces to Jaeger using Docker Compose is available in the repository.

1.  **Jaeger UI:** Typically accessible at `http://localhost:16686`.
2.  **OTLP Port:** The default gRPC port for OTLP is `4317`.
3.  **Feedback Correlation:** To see feedback linked to an inference in a trace, ensure the `episode_id` or `inference_id` is correctly passed to the `/feedback` endpoint.

Sources: [examples/guides/opentelemetry-otlp/README.md:1-53](), [docs/operations/export-opentelemetry-traces.mdx:28-30]()

---

# Page: Metrics and Prometheus

# Metrics and Prometheus

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/gateway/tests/logging.rs](crates/gateway/tests/logging.rs)
- [crates/gateway/tests/prometheus.rs](crates/gateway/tests/prometheus.rs)
- [crates/tensorzero-core/src/endpoints/embeddings.rs](crates/tensorzero-core/src/endpoints/embeddings.rs)
- [crates/tensorzero-core/src/observability/request_logging.rs](crates/tensorzero-core/src/observability/request_logging.rs)
- [crates/tensorzero-core/tests/e2e/aggregated_response/mod.rs](crates/tensorzero-core/tests/e2e/aggregated_response/mod.rs)
- [crates/tensorzero-core/tests/e2e/image_url.rs](crates/tensorzero-core/tests/e2e/image_url.rs)
- [crates/tensorzero-core/tests/e2e/prometheus.rs](crates/tensorzero-core/tests/e2e/prometheus.rs)
- [crates/tensorzero-core/tests/e2e/providers/anthropic.rs](crates/tensorzero-core/tests/e2e/providers/anthropic.rs)
- [crates/tensorzero-core/tests/e2e/providers/commonv2/cache_input_tokens.rs](crates/tensorzero-core/tests/e2e/providers/commonv2/cache_input_tokens.rs)
- [crates/tensorzero-overhead/Cargo.toml](crates/tensorzero-overhead/Cargo.toml)
- [crates/tensorzero-overhead/src/connection_drop_guard.rs](crates/tensorzero-overhead/src/connection_drop_guard.rs)
- [crates/tensorzero-overhead/src/disjoint_intervals.rs](crates/tensorzero-overhead/src/disjoint_intervals.rs)
- [crates/tensorzero-overhead/src/lib.rs](crates/tensorzero-overhead/src/lib.rs)

</details>



## Purpose and Scope

This document describes the Prometheus metrics system in TensorZero. It covers how metrics are initialized, configured, and exposed for collection by Prometheus or compatible monitoring systems. The metrics system provides operational visibility into gateway performance, including request rates, latency distributions, error rates, and resource utilization.

Metrics are exposed via a standard Prometheus endpoint and can be scraped by any Prometheus-compatible monitoring system.

## Metrics Architecture

The metrics system is initialized early in the gateway lifecycle and integrated into the HTTP router. TensorZero uses the `metrics` and `metrics-exporter-prometheus` crates to manage counters, histograms, and gauges.

### Metrics Initialization Flow

The following diagram shows the initialization flow within the gateway:

```mermaid
sequenceDiagram
    participant Main as "gateway/src/main.rs"
    participant Observability as "crates/tensorzero-core/src/observability/mod.rs"
    participant MetricsHandle as "PrometheusHandle"
    participant Router as "crates/gateway/src/router.rs"

    Main->>Observability: setup_observability()
    Note over Main: Load tensorzero.toml
    Main->>Observability: setup_metrics(&config.gateway.metrics)
    Observability->>MetricsHandle: PrometheusBuilder::new().install_recorder()
    Observability-->>Main: Return MetricsHandle
    
    Main->>Router: build_axum_router(..., metrics_handle)
    Router->>Router: route("/metrics", get(|| async { handle.render() }))
```

**Sources:** [crates/tensorzero-core/src/observability/mod.rs:15-16](), [crates/tensorzero-core/src/observability/mod.rs:63-64](), [crates/gateway/src/main.rs:221-222](), [crates/gateway/src/main.rs:343-348]()

## Configuration

Metrics are configured via the `gateway.metrics` section in `tensorzero.toml`. This is represented in code by the `MetricsConfig` struct.

### MetricsConfig Structure

The primary configuration option is the histogram buckets for overhead latency tracking.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `tensorzero_inference_latency_overhead_seconds_buckets` | `Option<Vec<f64>>` | `[0.001, 0.01, 0.1]` | Defines the buckets for the overhead latency histogram. |

The `validate` function ensures that buckets are finite, non-negative, and in strictly ascending order [crates/tensorzero-core/src/config/gateway.rs:73-109]().

**Sources:** [crates/tensorzero-core/src/config/gateway.rs:59-63](), [crates/tensorzero-core/src/config/gateway.rs:67-71]()

## Key Metrics and Code Entities

TensorZero tracks several internal metrics across the `inference`, `embeddings`, and `feedback` pathways.

### Natural Language to Code Entity Mapping

The following diagram bridges the conceptual metrics to their specific implementation constants and locations.

```mermaid
graph TD
    subgraph "Metric Concepts"
        InfCount["Inference Total Count"]
        FeedCount["Feedback Total Count"]
        TokenUsage["Token Throughput"]
        ReqTotal["HTTP Request Counter"]
        OverheadLatency["Overhead Latency"]
    end

    subgraph "Code Entities (crates/tensorzero-core/src/observability/internal_metrics.rs)"
        T_INF_T["TENSORZERO_INFERENCES_TOTAL"]
        T_FEED_T["TENSORZERO_FEEDBACKS_TOTAL"]
        T_IN_TOK["TENSORZERO_INPUT_TOKENS_TOTAL"]
        T_OUT_TOK["TENSORZERO_OUTPUT_TOKENS_TOTAL"]
    end

    subgraph "Code Entities (crates/tensorzero-overhead/src/lib.rs)"
        OverheadTimingLayer["OverheadTimingLayer"]
        OverheadSpanExt["OverheadSpanExt::set_inference_latency_and_record"]
        TENSORZERO_TRACK_OVERHEAD_ATTRIBUTE_NAME["TENSORZERO_TRACK_OVERHEAD_ATTRIBUTE_NAME"]
        TENSORZERO_EXTERNAL_SPAN_ATTRIBUTE_NAME["TENSORZERO_EXTERNAL_SPAN_ATTRIBUTE_NAME"]
    end

    subgraph "Call Sites"
        EmbedCall["crates/tensorzero-core/src/endpoints/embeddings.rs"]
        FeedCall["crates/tensorzero-core/src/endpoints/feedback/mod.rs"]
        InfCall["crates/tensorzero-core/src/inference/"]
        ReqLogMid["crates/tensorzero-core/src/observability/request_logging.rs"]
        ConnDropGuard["crates/tensorzero-overhead/src/connection_drop_guard.rs"]
    end

    InfCount --> T_INF_T
    FeedCount --> T_FEED_T
    TokenUsage --> T_IN_TOK
    TokenUsage --> T_OUT_TOK
    OverheadLatency --> OverheadTimingLayer
    OverheadLatency --> OverheadSpanExt

    T_INF_T -. updated in .-> EmbedCall
    T_FEED_T -. updated in .-> FeedCall
    T_IN_TOK -. updated in .-> InfCall
    OverheadTimingLayer -. used by .-> ReqLogMid
    OverheadSpanExt -. called by .-> ConnDropGuard
    TENSORZERO_TRACK_OVERHEAD_ATTRIBUTE_NAME -. set in .-> ReqLogMid
    TENSORZERO_EXTERNAL_SPAN_ATTRIBUTE_NAME -. set in .-> InfCall
```

**Sources:** [crates/tensorzero-core/src/observability/internal_metrics.rs:1-15](), [crates/tensorzero-core/src/endpoints/embeddings.rs:105-117](), [crates/tensorzero-core/src/endpoints/feedback/mod.rs:32](), [crates/tensorzero-overhead/src/lib.rs:98-100](), [crates/tensorzero-overhead/src/lib.rs:130-132](), [crates/tensorzero-overhead/src/lib.rs:18-19](), [crates/tensorzero-overhead/src/lib.rs:10-12](), [crates/tensorzero-core/src/observability/request_logging.rs:136-142](), [crates/tensorzero-overhead/src/connection_drop_guard.rs:86-92]()

### Primary Prometheus Metrics

| Metric Name | Type | Labels | Description |
|-------------|------|--------|-------------|
| `tensorzero_requests_total` | Counter | `endpoint`, `function_name`, `model_name`, `metric_name` | Total number of requests received by the gateway. |
| `tensorzero_inferences_total` | Counter | `endpoint`, `model_name` | Total number of inferences performed (increments by batch size for embeddings). |
| `tensorzero_input_tokens_total` | Counter | N/A | Total number of input tokens processed across all providers. |
| `tensorzero_output_tokens_total` | Counter | N/A | Total number of output tokens generated across all providers. |
| `tensorzero_inference_latency_overhead_seconds` | Histogram | `kind` | Time spent in TensorZero logic (excluding provider latency). The `kind` label is derived from the `tensorzero.overhead.track` span attribute [crates/tensorzero-overhead/src/lib.rs:77-86](). |

**Sources:** [crates/tensorzero-core/tests/e2e/prometheus.rs:14-20](), [crates/tensorzero-core/src/endpoints/embeddings.rs:105-117](), [crates/tensorzero-core/src/config/gateway.rs:60-61](), [crates/tensorzero-overhead/src/lib.rs:77-86]()

### Overhead Metric Calculation

The `tensorzero_inference_latency_overhead_seconds` metric tracks the time TensorZero adds to a request, excluding time spent in "external" operations like outgoing model HTTP requests. This is achieved using `tracing` span attributes [crates/tensorzero-overhead/src/lib.rs:8-16]().

1.  **Tracking Span**: A top-level span (e.g., for an HTTP request) is marked with `tensorzero.overhead.track = true` [crates/tensorzero-overhead/src/lib.rs:9-10](). For HTTP requests, this is done in `request_logging_middleware` [crates/tensorzero-core/src/observability/request_logging.rs:136-142]().
2.  **External Spans**: Descendant spans representing external calls (e.g., to an LLM provider) are marked with `tensorzero.overhead.external_span = true` [crates/tensorzero-overhead/src/lib.rs:13-14]().
3.  **Latency Recording**: The `OverheadSpanExt::set_latency_and_record` method is called on the tracking span to finalize the measurement [crates/tensorzero-overhead/src/lib.rs:130-132](). This method takes the total duration of the user-facing part of the request.
4.  **Calculation**: The `OverheadTimingLayer` [crates/tensorzero-overhead/src/lib.rs:98-100]() subtracts the duration of all `external_span`s from the total latency. Overlapping external spans are handled correctly by tracking disjoint time intervals [crates/tensorzero-overhead/src/lib.rs:54-72](), using the `DisjointIntervals` utility [crates/tensorzero-overhead/src/disjoint_intervals.rs:7-10]().

The `ConnectionDropGuard` [crates/tensorzero-overhead/src/connection_drop_guard.rs:37-38]() is responsible for calling `set_inference_latency_and_record` when the response body has finished sending or the connection is dropped [crates/tensorzero-overhead/src/connection_drop_guard.rs:86-92]().

**Sources:** [crates/tensorzero-overhead/src/lib.rs:8-16](), [crates/tensorzero-overhead/src/lib.rs:9-10](), [crates/tensorzero-core/src/observability/request_logging.rs:136-142](), [crates/tensorzero-overhead/src/lib.rs:13-14](), [crates/tensorzero-overhead/src/lib.rs:130-132](), [crates/tensorzero-overhead/src/lib.rs:98-100](), [crates/tensorzero-overhead/src/lib.rs:54-72](), [crates/tensorzero-overhead/src/disjoint_intervals.rs:7-10](), [crates/tensorzero-overhead/src/connection_drop_guard.rs:37-38](), [crates/tensorzero-overhead/src/connection_drop_guard.rs:86-92]()

## In-Flight Request Tracking

The gateway tracks in-flight requests to provide visibility during graceful shutdown. The `InFlightRequestsData` structure maintains counts of active requests by route [crates/tensorzero-core/src/observability/request_logging.rs:85-87]().

During shutdown, the gateway logs the number of in-flight requests every 5 seconds until all requests complete or the timeout is reached [crates/gateway/src/main.rs:526-558]().

```rust
let counts = in_flight_requests_data
    .current_counts_by_route()
    .collect::<Vec<_>>();

let total = counts.iter().map(|(_, count)| *count).sum::<u32>();
tracing::info!(
    "Server shutdown in progress: {} in-flight requests remaining",
    total
);
```

**Sources:** [crates/gateway/src/main.rs:343-348](), [crates/gateway/src/main.rs:526-558](), [crates/tensorzero-core/src/observability/request_logging.rs:85-87]()

## Usage Analytics (Howdy)

Separate from Prometheus metrics, TensorZero includes a "Howdy" service for periodic, pseudonymous usage reporting.

### Howdy Data Flow

```mermaid
graph LR
    subgraph "TensorZero Gateway"
        DB["DelegatingDatabaseConnection"]
        InternalMetrics["Internal Atomic Counters"]
        HowdyLoop["howdy_loop (6h interval)"]
    end

    subgraph "External"
        HowdyService["https://howdy.tensorzero.com"]
    end

    InternalMetrics --> HowdyLoop
    DB -->|get_deployment_id| HowdyLoop
    HowdyLoop -->|POST JSON| HowdyService
```

The report includes an opaque `deployment_id`, `inference_count`, `feedback_count`, and `gateway_version` [crates/tensorzero-core/src/howdy.rs:8-18](). This can be disabled by setting `TENSORZERO_DISABLE_PSEUDONYMOUS_USAGE_ANALYTICS=1` [crates/tensorzero-core/src/howdy.rs:64-69]().

**Sources:** [crates/tensorzero-core/src/howdy.rs:1-21](), [crates/tensorzero-core/src/howdy.rs:57-71](), [crates/tensorzero-core/src/howdy.rs:103-104]()

## Testing Metrics

Metrics are verified using end-to-end tests that perform operations and then scrape the `/metrics` endpoint to check for expected increments.

-   **Non-streaming inference:** Increments `tensorzero_requests_total` with `endpoint="inference"` [crates/tensorzero-core/tests/e2e/prometheus.rs:13-62]().
-   **Dry-run mode:** Ensures that metrics are **not** incremented when `dryrun: true` is passed in the request [crates/tensorzero-core/tests/e2e/prometheus.rs:65-101]().
-   **Embeddings:** Increments both request total and inference total (by the number of input strings) [crates/tensorzero-core/src/endpoints/embeddings.rs:105-117]().

**Sources:** [crates/tensorzero-core/tests/e2e/prometheus.rs:1-200](), [crates/tensorzero-core/src/endpoints/embeddings.rs:103-118]()

---

# Page: Request Logging and Overhead Tracking

# Request Logging and Overhead Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/gateway/tests/logging.rs](crates/gateway/tests/logging.rs)
- [crates/tensorzero-core/src/observability/request_logging.rs](crates/tensorzero-core/src/observability/request_logging.rs)
- [crates/tensorzero-overhead/Cargo.toml](crates/tensorzero-overhead/Cargo.toml)
- [crates/tensorzero-overhead/src/connection_drop_guard.rs](crates/tensorzero-overhead/src/connection_drop_guard.rs)
- [crates/tensorzero-overhead/src/disjoint_intervals.rs](crates/tensorzero-overhead/src/disjoint_intervals.rs)
- [crates/tensorzero-overhead/src/lib.rs](crates/tensorzero-overhead/src/lib.rs)

</details>



## Purpose and Scope

This document describes how TensorZero tracks request metrics, measures its own processing overhead, and logs observability data. It covers in-flight request monitoring, latency measurement, token usage tracking, raw request/response logging, and configurable write strategies that minimize performance impact.

For information about distributed tracing with OpenTelemetry, see [9.1 Distributed Tracing](). For information about Prometheus metrics exposure, see [9.2 Metrics and Prometheus]().

## In-Flight Request Tracking

TensorZero maintains real-time counts of active requests to enable graceful shutdown and provide visibility into server state during operation.

### Request Lifecycle Monitoring

The `InFlightRequestsData` type tracks requests currently being processed, organized by route. During shutdown, the gateway monitors these counts to ensure all in-flight requests complete before the server exits.

**Diagram: Request Tracking During Shutdown**

```mermaid
sequenceDiagram
    participant Client as "HTTP Client"
    participant Router as "Axum Router"
    participant IFR as "InFlightRequestsData"
    participant Handler as "Request Handler"
    participant Monitor as "monitor_server_shutdown"
    
    Client->>Router: "POST /inference"
    Router->>IFR: "increment_count('/inference')"
    Router->>Handler: "handle_inference()"
    
    Note over Monitor: "SIGTERM Received"
    Monitor->>IFR: "current_counts_by_route()"
    IFR-->>Monitor: "Map{'/inference': 1}"
    Monitor->>Monitor: "Log: 1 in-flight requests for /inference"
    
    Handler->>Router: "Response"
    Router->>IFR: "decrement_count('/inference')"
    Router-->>Client: "HTTP 200 OK"
    
    loop "Every 5 seconds"
        Monitor->>IFR: "current_counts_by_route()"
        IFR-->>Monitor: "Updated counts"
    end
    
    Note over Monitor: "All counts zero → Shutdown complete"
```

Sources: [crates/tensorzero-core/src/observability/request_logging.rs:85-104]()

### Shutdown Sequence

When a shutdown signal is received (SIGTERM, SIGINT, or SIGHUP), the gateway executes a structured sequence to preserve data integrity.

1.  **Signal Reception**: The gateway listens for termination signals to initiate the shutdown.
2.  **Graceful Shutdown**: Axum stops accepting new connections while existing ones finish.
3.  **Active Request Completion**: The system waits for `InFlightRequestsData` counts to reach zero.
4.  **Periodic Monitoring**: Every 5 seconds, the system logs the remaining requests by route.
5.  **Database Flush**: After requests complete, `BatchWritesConfig` triggers a final flush of all pending observability data.
6.  **Clean Exit**: The process terminates once all resources, including database connections and task trackers, are released.

Sources: [crates/tensorzero-core/src/observability/request_logging.rs:85-104]()

## Response Time and Latency Tracking

TensorZero distinguishes between gateway overhead and external provider time to provide clear performance insights.

### Latency Measurement Architecture

The system tracks latency differently depending on whether the response is a single completion or a stream of chunks.

```mermaid
graph TB
    Start["Request Received"]
    StartTimer["Instant::now()"]
    ProcessRequest["Gateway Processing<br/>(Auth, Routing, Templating)"]
    ProviderCall["Provider API Call"]
    ProcessResponse["Process Response"]
    EndTimer["Total Latency Calculation"]
    
    Start --> StartTimer
    StartTimer --> ProcessRequest
    ProcessRequest --> ProviderCall
    ProviderCall --> ProcessResponse
    ProcessResponse --> EndTimer
    
    subgraph "Metric Collection"
        TTFT["ttft_ms (Streaming Only)"]
        ProcessingTime["processing_time_ms (Total)"]
        Overhead["tensorzero_inference_latency_overhead_seconds"]
    end
    
    EndTimer --> ProcessingTime
    ProviderCall -.-> TTFT
    ProcessRequest -.-> Overhead
```

Sources: [crates/tensorzero-overhead/src/lib.rs:1-73]()

### Overhead Tracking Implementation

The `tensorzero-overhead` crate provides the core logic for measuring TensorZero's processing overhead. This is defined as the total request duration minus the time spent in "external" operations, primarily outgoing HTTP requests to LLM providers.

Overhead tracking is controlled by specific tracing span attributes:
*   `tensorzero.overhead.track`: Enables overhead tracking for a span. This is typically applied to the top-level HTTP request span.
*   `tensorzero.overhead.external_span`: Marks a span as an "external" operation whose duration should be subtracted from the total. This is used for outgoing HTTP requests to model providers.
*   `OverheadSpanExt.set_latency_and_record`: A method called on the tracking span to finalize the latency measurement and record the overhead metric. This is called when the response body has finished sending to the client.

**Diagram: Overhead Tracking Span Hierarchy**

```mermaid
graph TD
    A["HTTP Request Span (tensorzero.overhead.track=true)"]
    B["Function Call"]
    C["Model Inference"]
    D["Model Provider Inference"]
    E["Outgoing HTTP Request (tensorzero.overhead.external_span=true)"]
    F["Send Response"]
    G["Update Rate Limiting"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#ccf,stroke:#333,stroke-width:2px
```
The `request_logging_middleware` in `tensorzero-core` is responsible for creating the top-level `request_latency_tracking` span with `tensorzero.overhead.track` set to `true` for `/inference` POST requests [crates/tensorzero-core/src/observability/request_logging.rs:136-142]().

The `ConnectionDropGuard` is used to call `set_inference_latency_and_record` on the `latency_span` when the response body has finished sending or the connection is dropped [crates/tensorzero-overhead/src/connection_drop_guard.rs:86-92](). This ensures that background tasks (like rate limit updates) that occur after the response is sent are not counted towards the overhead.

**Handling Overlapping External Spans:**
The `DisjointIntervals` utility [crates/tensorzero-overhead/src/disjoint_intervals.rs:6-10]() is used to correctly calculate the total duration of external spans, even when they overlap (e.g., in `best_of_n` or `mixture_of_n` inference strategies where multiple model calls might run in parallel). It merges overlapping intervals to ensure that time is only subtracted once.

Sources: [crates/tensorzero-overhead/src/lib.rs:1-73](), [crates/tensorzero-overhead/src/connection_drop_guard.rs:78-122](), [crates/tensorzero-overhead/src/disjoint_intervals.rs:6-10](), [crates/tensorzero-core/src/observability/request_logging.rs:136-142]()

### Overhead Metrics Configuration

Users can configure histogram buckets for measuring TensorZero's internal overhead via the `gateway.metrics` section in `tensorzero.toml`.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `tensorzero_inference_latency_overhead_seconds_buckets` | `Vec<f64>` | `[0.001, 0.01, 0.1]` | Histogram buckets for tracking gateway internal processing time. |

Sources: [crates/tensorzero-overhead/src/lib.rs:98-109]()

## Token Usage and Cost Tracking

Every inference request captures token consumption to enable cost analysis and optimization.

| Field | Storage Table | Description |
|-------|---------------|-------------|
| `input_tokens` | `ModelInference` | Tokens sent to the provider (prompt + history). |
| `output_tokens` | `ModelInference` | Tokens generated by the model. |
| `cost` | `ModelInference` | Computed USD cost based on provider-specific pricing. |
| `ttft_ms` | `ChatInference` | Time to First Token (for streaming requests). |

Sources: [crates/tensorzero-overhead/src/lib.rs:1-73]()

## Raw Request and Response Logging

To assist with debugging and audit requirements, TensorZero can log the raw payloads exchanged with model providers.

### Raw Data Storage
- **`extra_body`**: Stores additional parameters passed through to the provider that are not part of the standard TensorZero schema.
- **Debug Mode**: When `gateway.debug = true` is set in `tensorzero.toml`, the gateway provides more verbose logging and includes more detailed information in error responses.

Sources: [crates/gateway/tests/logging.rs:27-45]()

### Connection Drop Guard for Streaming Responses

For streaming responses, it's crucial to detect if a client disconnects prematurely. The `GuardBodyWrapper` [crates/tensorzero-core/src/observability/request_logging.rs:43-81]() wraps the `axum::Body` and uses a `ConnectionDropGuard` [crates/tensorzero-overhead/src/connection_drop_guard.rs:27-36]() to monitor the stream's completion.

If the client closes the connection before the entire response body is sent, the `ConnectionDropGuard`'s `drop` implementation will log a warning message, indicating that the client closed the connection early [crates/tensorzero-overhead/src/connection_drop_guard.rs:104-108](). This is particularly useful for debugging issues with streaming inference where clients might time out or disconnect.

**Diagram: `GuardBodyWrapper` and `ConnectionDropGuard` Interaction**

```mermaid
sequenceDiagram
    participant AxumMiddleware as "request_logging_middleware"
    participant Handler as "Inference Handler"
    participant AxumBody as "axum::body::Body"
    participant GuardBody as "GuardBodyWrapper"
    participant DropGuard as "ConnectionDropGuard"
    participant Client as "HTTP Client"

    AxumMiddleware->>Handler: "Request"
    Handler->>AxumBody: "Produce Response Body"
    AxumMiddleware->>GuardBody: "Wrap AxumBody with GuardBodyWrapper"
    GuardBody->>DropGuard: "Initialize ConnectionDropGuard"
    AxumMiddleware-->>Client: "Start Streaming Response"

    loop "Streaming Chunks"
        Client->>GuardBody: "Poll for Frame"
        GuardBody->>AxumBody: "Poll inner Body"
        AxumBody-->>GuardBody: "Return Frame"
        GuardBody-->>Client: "Send Frame"
    end

    alt "Client disconnects early"
        Client--xGuardBody: "Connection Closed"
        GuardBody->>DropGuard: "Drop GuardBodyWrapper"
        DropGuard->>DropGuard: "Check finished_with_latency (is None)"
        DropGuard->>DropGuard: "Log WARN: 'Client closed connection...'"
    else "Stream completes normally"
        AxumBody-->>GuardBody: "Return Poll::Ready(None) or is_end_stream()=true"
        GuardBody->>DropGuard: "mark_finished()"
        GuardBody->>DropGuard: "Drop GuardBodyWrapper"
        DropGuard->>DropGuard: "Check finished_with_latency (is Some)"
        DropGuard->>DropGuard: "Record overhead metric"
        DropGuard->>DropGuard: "Log DEBUG: 'finished processing request'"
    end
```

Sources: [crates/tensorzero-core/src/observability/request_logging.rs:43-81](), [crates/tensorzero-overhead/src/connection_drop_guard.rs:27-36](), [crates/tensorzero-overhead/src/connection_drop_guard.rs:104-108](), [crates/gateway/tests/logging.rs:60-188]()

## Observability Data Writing Strategies

TensorZero supports different writing strategies to balance performance and data durability.

### Writing Strategy Comparison

| Strategy | Description | Configuration |
|----------|-------------|---------------|
| **Synchronous** | Writes to the database before returning the response to the client. | `async_writes = false` |
| **Asynchronous** | Returns the response immediately and spawns a background task to write to the database. | `async_writes = true` |
| **Batched** | Buffers multiple records in memory and writes them in a single batch to ClickHouse or Postgres. | `[gateway.batch_writes]` |

### Batch Write Configuration
The `BatchWritesConfig` allows tuning the buffering behavior:
- `enabled`: Whether to use batching (default: `true`).
- `flush_interval_ms`: How often to flush the buffer (default: `1000ms`).
- `max_rows`: How many rows to buffer before forcing a flush (default: `1000`).

Sources: [crates/tensorzero-overhead/src/lib.rs:1-73]()

## Inference Caching and Performance

Caching reduces external provider latency and costs by serving identical requests from a local store.

### Cache Overhead Tracking
When a cache hit occurs:
- `processing_time_ms` reflects only the gateway's internal lookup time.
- Token usage fields are set to zero.
- The `inference_params` will indicate the cache status.

Sources: [crates/tensorzero-overhead/src/lib.rs:1-73]()

### Cache Backend Selection
The gateway automatically selects the most performant backend based on the configured primary datastore:
- **ClickHouse primary**: Uses ClickHouse for caching.
- **Postgres primary**: Uses **Valkey** if available (via `TENSORZERO_VALKEY_URL`), otherwise falls back to ClickHouse.

Sources: [crates/tensorzero-overhead/src/lib.rs:1-73]()

## Configuration Snapshot Tracking

To ensure data provenance, every inference and feedback record is tagged with a `snapshot_hash`.

### Data Provenance Flow

```mermaid
graph LR
    TOML["tensorzero.toml"] --> Snapshot["ConfigSnapshot"]
    Snapshot --> Hash["SnapshotHash (SHA-256)"]
    
    Request["Inference Request"] --> Handler["Gateway Handler"]
    Hash --> Handler
    
    Handler --> DB_Row["ClickHouse Row"]
    DB_Row --> SH_Col["snapshot_hash Column"]
```

The `snapshot_hash` allows developers to:
1.  Reconstruct the exact configuration (prompts, variants, models) used for any historical request.
2.  Compare performance across different configuration versions.
3.  Verify that experiments were conducted with the intended parameters.

Sources: [crates/tensorzero-overhead/src/lib.rs:1-73]()

---

# Page: Evaluation and Optimization

# Evaluation and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/evaluations/Cargo.toml](crates/evaluations/Cargo.toml)
- [crates/evaluations/src/sse_events.rs](crates/evaluations/src/sse_events.rs)
- [crates/evaluations/src/stats.rs](crates/evaluations/src/stats.rs)
- [crates/gateway/src/routes/evaluations.rs](crates/gateway/src/routes/evaluations.rs)
- [crates/tensorzero-node/lib/bindings/EvaluationRunCompleteEvent.ts](crates/tensorzero-node/lib/bindings/EvaluationRunCompleteEvent.ts)
- [crates/tensorzero-node/lib/bindings/EvaluationRunSuccessEvent.ts](crates/tensorzero-node/lib/bindings/EvaluationRunSuccessEvent.ts)
- [crates/tensorzero-node/lib/bindings/EvaluationRunUsageSummary.ts](crates/tensorzero-node/lib/bindings/EvaluationRunUsageSummary.ts)
- [crates/tensorzero-optimizers/src/gepa/analyze.rs](crates/tensorzero-optimizers/src/gepa/analyze.rs)
- [crates/tensorzero-optimizers/tests/e2e/gepa/analyze.rs](crates/tensorzero-optimizers/tests/e2e/gepa/analyze.rs)
- [docs/evaluations/inference-evaluations/cli-reference.mdx](docs/evaluations/inference-evaluations/cli-reference.mdx)
- [docs/evaluations/inference-evaluations/configuration-reference.mdx](docs/evaluations/inference-evaluations/configuration-reference.mdx)
- [docs/evaluations/inference-evaluations/tutorial.mdx](docs/evaluations/inference-evaluations/tutorial.mdx)
- [docs/faq.mdx](docs/faq.mdx)
- [docs/gateway/benchmarks.mdx](docs/gateway/benchmarks.mdx)
- [docs/gateway/guides/batch-inference.mdx](docs/gateway/guides/batch-inference.mdx)
- [docs/index.mdx](docs/index.mdx)
- [examples/evaluations/tutorial/README.md](examples/evaluations/tutorial/README.md)
- [examples/evaluations/tutorial/config/functions/write_haiku/evaluators/compare_haikus/system_instructions.txt](examples/evaluations/tutorial/config/functions/write_haiku/evaluators/compare_haikus/system_instructions.txt)
- [examples/evaluations/tutorial/config/functions/write_haiku/evaluators/metaphor_count/system_instructions.txt](examples/evaluations/tutorial/config/functions/write_haiku/evaluators/metaphor_count/system_instructions.txt)
- [examples/evaluations/tutorial/config/functions/write_haiku/evaluators/valid_haiku/system_instructions.txt](examples/evaluations/tutorial/config/functions/write_haiku/evaluators/valid_haiku/system_instructions.txt)
- [examples/evaluations/tutorial/config/tensorzero.toml](examples/evaluations/tutorial/config/tensorzero.toml)

</details>



This document provides an overview of TensorZero's evaluation and optimization subsystems. These systems work together to enable continuous model improvement through a data-driven feedback loop.

**Scope**: This page introduces the high-level architecture and workflows for both evaluation and optimization. For detailed information on specific topics, see:
- [Evaluation Framework](#10.1) — Document the evaluation CLI, evaluator types (exact_match, llm_judge, regex, tool_use, typescript_judge), adaptive stopping, and pass/fail cutoffs
- [Workflow Evaluations](#10.2) — Document the workflow evaluation system for end-to-end agent/pipeline evaluation, including projects, runs, episodes, task names, run statistics, and the UI views for browsing workflow evaluation results
- [Optimization System Overview](#10.3) — Explain the optimization pipeline, render_samples for data preparation, launching optimization jobs, and polling for results
- [Fine-tuning (SFT and RFT)](#10.4) — Document supervised fine-tuning and reinforcement fine-tuning configurations, supported providers, self-hosted recipes (axolotl, torchtune, unsloth), and optimization configs
- [GEPA (Genetic Evolutionary Pareto Algorithm)](#10.5) — Explain GEPA for genetic prompt evolution, how it works, configuration options, and use cases
- [DICL (Dynamic In-Context Learning)](#10.6) — Document DICL variant configuration, embedding-based example retrieval, and how it augments prompts with relevant historical examples

For observability and data management that feeds these systems, see [Data Management](#8) and [Feedback System](#8.3).

## The Learning Flywheel

TensorZero implements a continuous improvement cycle where evaluation metrics drive optimization, which produces better variants, leading to improved inference performance.

```mermaid
graph TB
    subgraph "Production Traffic"
        Inference["Inference Requests"]
        Response["Inference Responses"]
        Feedback["User Feedback<br/>(explicit metrics)"]
    end
    
    subgraph "Evaluation System"
        Dataset["Datasets<br/>(Datapoints)"]
        EvalRun["Evaluation Run"]
        Evaluators["Evaluators<br/>(ExactMatch, LLMJudge, Regex, etc.)"]
        Metrics["Evaluation Metrics<br/>(BooleanMetricFeedback,<br/>FloatMetricFeedback)"]
    end
    
    subgraph "Optimization System"
        OptJob["Optimization Job"]
        OptTypes["Optimization Types<br/>(SFT, RFT, GEPA, DICL)"]
        NewVariant["New Variant"]
    end
    
    subgraph "Deployment"
        Config["Configuration Update"]
        ABTest["A/B Testing"]
    end
    
    Inference --> Response
    Response --> Feedback
    Response --> Dataset
    Feedback --> Dataset
    
    Dataset --> EvalRun
    EvalRun --> Evaluators
    Evaluators --> Metrics
    
    Metrics --> OptJob
    Dataset --> OptJob
    OptJob --> OptTypes
    OptTypes --> NewVariant
    
    NewVariant --> Config
    Config --> ABTest
    ABTest --> Inference
```

Sources: [crates/evaluations/src/sse_events.rs:1-19](), [crates/evaluations/src/stats.rs:1-19]()

The flywheel operates in four phases:

1.  **Production Data Collection**: Inferences and user feedback are stored in ClickHouse as potential training data.
2.  **Evaluation**: Datasets are evaluated using automated evaluators to generate metrics.
3.  **Optimization**: Metrics and datasets are used to fine-tune models, optimize prompts, or improve inference strategies.
4.  **Deployment**: New variants are deployed and A/B tested against existing variants.

## Evaluation System Architecture

The evaluation system measures model performance by running inferences on test datasets and computing metrics using various evaluator types defined in the configuration.

### High-Level Components

```mermaid
graph TD
    subgraph "Entry Points"
        CLI["`evaluations` binary<br/>`crates/evaluations/src/main.rs`"]
        GatewayAPI["`/evaluations/run`<br/>`crates/gateway/src/routes/evaluations.rs`"]
    end
    
    subgraph "Core Evaluation Engine"
        RunEvaluationWithAppState["`run_evaluation_with_app_state`<br/>`crates/evaluations/src/lib.rs`"]
        EvaluateInference["`evaluate_inference`<br/>`crates/evaluations/src/evaluators/mod.rs`"]
        StoppingManager["`StoppingManager`<br/>`crates/evaluations/src/stopping.rs`"]
    end
    
    subgraph "Evaluator Types"
        ExactMatch["`ExactMatch`<br/>`ExactMatchConfig`"]
        LLMJudge["`LLMJudge`<br/>`LLMJudgeConfig`"]
        Regex["`Regex`<br/>`RegexConfig`"]
        ToolUse["`ToolUse`<br/>`ToolUseConfig`"]
        TSJudge["`TypescriptJudge`<br/>`TypescriptJudgeConfig`"]
    end
    
    subgraph "Data & Persistence"
        DBQueries["`DelegatingDatabaseQueries`<br/>Postgres / ClickHouse"]
        ClickHouse["ClickHouse<br/>Boolean/Float Feedback"]
    end
    
    CLI --> RunEvaluationWithAppState
    GatewayAPI --> RunEvaluationWithAppState
    
    RunEvaluationWithAppState --> DBQueries
    RunEvaluationWithAppState --> EvaluateInference
    RunEvaluationWithAppState --> StoppingManager
    
    EvaluateInference --> ExactMatch
    EvaluateInference --> LLMJudge
    EvaluateInference --> Regex
    EvaluateInference --> ToolUse
    EvaluateInference --> TSJudge
    
    ExactMatch --> ClickHouse
    LLMJudge --> ClickHouse
    Regex --> ClickHouse
    ToolUse --> ClickHouse
    TSJudge --> ClickHouse
```

Sources: [crates/evaluations/src/lib.rs:21-23](), [crates/evaluations/src/evaluators/mod.rs:1-10](), [crates/evaluations/src/stopping.rs:1-20](), [crates/gateway/src/routes/evaluations.rs:1-13](), [crates/tensorzero-core/src/evaluations/mod.rs:78-86]()

### Evaluator Types

TensorZero supports multiple evaluator types to validate model outputs. These are configured within the `tensorzero.toml` file under `[functions.function_name.evaluators.evaluator_name]` sections.

| Type | Output | Description |
| :--- | :--- | :--- |
| `exact_match` | Boolean | Evaluates whether the generated output exactly matches the reference output. |
| `llm_judge` | Boolean/Float | Uses a TensorZero function as a judge to evaluate outputs. |
| `regex` | Boolean | Checks whether the generated text output matches (or doesn't match) a regex pattern. |
| `tool_use` | Boolean | Checks whether the inference's tool calls match the expected behavior. |
| `typescript_judge` | Boolean/Float | Runs custom TypeScript code to evaluate outputs. |

For details, see [Evaluation Framework](#10.1).

Sources: [docs/evaluations/inference-evaluations/configuration-reference.mdx:43-53](), [crates/tensorzero-core/src/evaluations/mod.rs:78-86](), [examples/evaluations/tutorial/config/tensorzero.toml:23-66]()

### Adaptive Stopping

Evaluations can stop evaluators early when sufficient precision is achieved, reducing compute costs while maintaining statistical confidence. The `StoppingManager` tracks per-evaluator statistics and cancels evaluators when their 95% confidence interval half-width meets the precision target set via CLI or API. This is configured using the `--adaptive-stopping-precision` flag in the CLI.

For details, see [Evaluation Framework](#10.1).

Sources: [crates/evaluations/src/stopping.rs:1-20](), [docs/evaluations/inference-evaluations/cli-reference.mdx:82-93]()

## Optimization System Architecture

The optimization system improves model performance using datasets and evaluation metrics to train models, optimize prompts, or enhance inference strategies.

### Optimization Workflow

Optimization jobs are typically launched via the client and managed as asynchronous tasks. The process involves preparing data, launching the job, and then polling for results.

```mermaid
graph TD
    Client["TensorZero Client<br/>(Rust, Python, Node.js)"]
    Gateway["TensorZero Gateway<br/>`/optimization/launch`"]
    OptimizerService["Optimizer Service<br/>(Internal)"]
    
    subgraph "Data Preparation"
        RenderSamples["`render_samples`<br/>`crates/tensorzero-optimizers/src/lib.rs`"]
        Dataset["Dataset<br/>(Datapoints)"]
        Inferences["Inferences<br/>(from ClickHouse)"]
    end
    
    subgraph "Optimization Job Execution"
        LaunchOptimization["`launch_optimization`<br/>`crates/tensorzero-client/src/lib.rs`"]
        PollOptimization["`poll_optimization`<br/>`crates/tensorzero-client/src/lib.rs`"]
        OptimizerOutput["`OptimizerOutput`<br/>(e.g., `ModelConfig`)"]
    end
    
    Client -- "Launch Job Request" --> Gateway
    Gateway -- "Forward Request" --> OptimizerService
    
    OptimizerService -- "Prepares Data" --> RenderSamples
    RenderSamples -- "Uses" --> Dataset
    RenderSamples -- "Uses" --> Inferences
    
    OptimizerService -- "Executes Optimization" --> OptimizationTypes
    OptimizationTypes["Optimization Types<br/>(SFT, RFT, GEPA, DICL)"]
    
    OptimizerService -- "Returns Result" --> OptimizerOutput
    OptimizerOutput -- "Polled by" --> Client
```

For details, see [Optimization System Overview](#10.3).

Sources: [crates/tensorzero-client/src/lib.rs:25-27](), [crates/tensorzero-client/src/lib.rs:127-130](), [crates/tensorzero-optimizers/tests/e2e/gepa/analyze.rs:1-32]()

### Optimization Categories

TensorZero supports various optimization techniques to enhance LLM performance:

| Category | Description | Key Components |
| :--- | :--- | :--- |
| **Fine-tuning (SFT and RFT)** | Supervised Fine-Tuning (SFT) and Reinforcement Fine-Tuning (RFT) to update model weights. Supports providers like OpenAI, Fireworks, and self-hosted recipes (Axolotl, TorchTune, Unsloth). | `FineTuneConfig`, `OptimizationConfig` |
| **GEPA (Genetic Evolutionary Pareto Algorithm)** | A genetic algorithm for evolving and optimizing prompts based on evaluation metrics. It analyzes inference outputs to identify errors and improvements. | `GEPAConfig`, `analyze_inferences` |
| **DICL (Dynamic In-Context Learning)** | Augments prompts with relevant historical examples retrieved using embedding-based similarity, improving model performance without fine-tuning. | `DiclVariantConfig`, `EmbeddingModel` |

For details, see [Fine-tuning (SFT and RFT)](#10.4), [GEPA (Genetic Evolutionary Pareto Algorithm)](#10.5), and [DICL (Dynamic In-Context Learning)](#10.6).

Sources: [crates/tensorzero-optimizers/src/gepa/analyze.rs:1-6](), [crates/tensorzero-optimizers/src/gepa/analyze.rs:148-182]()

## Configuration and Persistence

Evaluation and optimization configurations are stored in the database (Postgres) to ensure they are self-contained and reproducible.

-   **Stored Configs**: Configurations are versioned and stored in tables like `gateway_configs`, `evaluation_configs`, and `optimizer_configs`.
-   **File References**: Prompts and system instructions are stored as `StoredFileRef` to ensure the config remains functional even if local files are deleted.

Sources: [docs/evaluations/inference-evaluations/configuration-reference.mdx:1-10](), [crates/tensorzero-core/src/evaluations/mod.rs:1-10]()

For details on specific subsystems, see the following pages:
-   [Evaluation Framework](#10.1)
-   [Workflow Evaluations](#10.2)
-   [Optimization System Overview](#10.3)
-   [Fine-tuning (SFT and RFT)](#10.4)
-   [GEPA (Genetic Evolutionary Pareto Algorithm)](#10.5)
-   [DICL (Dynamic In-Context Learning)](#10.6)

---

# Page: Evaluation Framework

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/autopilot-tools/src/tools/prod/mod.rs](crates/autopilot-tools/src/tools/prod/mod.rs)
- [crates/evaluations/src/evaluators/mod.rs](crates/evaluations/src/evaluators/mod.rs)
- [crates/evaluations/src/evaluators/typescript_judge.rs](crates/evaluations/src/evaluators/typescript_judge.rs)
- [crates/evaluations/tests/e2e/test_typescript_judge_evaluator.rs](crates/evaluations/tests/e2e/test_typescript_judge_evaluator.rs)
- [crates/tensorzero-core/fixtures/config/evaluations/typescript_judge/always_true.ts](crates/tensorzero-core/fixtures/config/evaluations/typescript_judge/always_true.ts)
- [crates/tensorzero-core/fixtures/config/evaluations/typescript_judge/oom.ts](crates/tensorzero-core/fixtures/config/evaluations/typescript_judge/oom.ts)
- [crates/tensorzero-core/fixtures/config/evaluations/typescript_judge/output_length.ts](crates/tensorzero-core/fixtures/config/evaluations/typescript_judge/output_length.ts)
- [crates/tensorzero-core/fixtures/config/evaluations/typescript_judge/reference_output_length.ts](crates/tensorzero-core/fixtures/config/evaluations/typescript_judge/reference_output_length.ts)
- [crates/tensorzero-core/fixtures/config/evaluations/typescript_judge/throws.ts](crates/tensorzero-core/fixtures/config/evaluations/typescript_judge/throws.ts)
- [crates/tensorzero-core/tests/e2e/config/tensorzero.functions.ts_judge_eval.toml](crates/tensorzero-core/tests/e2e/config/tensorzero.functions.ts_judge_eval.toml)
- [crates/tensorzero-ts-types/build.rs](crates/tensorzero-ts-types/build.rs)
- [docs/evaluations/inference-evaluations/cli-reference.mdx](docs/evaluations/inference-evaluations/cli-reference.mdx)
- [docs/evaluations/inference-evaluations/configuration-reference.mdx](docs/evaluations/inference-evaluations/configuration-reference.mdx)
- [docs/evaluations/inference-evaluations/tutorial.mdx](docs/evaluations/inference-evaluations/tutorial.mdx)
- [docs/faq.mdx](docs/faq.mdx)
- [docs/gateway/benchmarks.mdx](docs/gateway/benchmarks.mdx)
- [docs/gateway/guides/batch-inference.mdx](docs/gateway/guides/batch-inference.mdx)
- [docs/index.mdx](docs/index.mdx)
- [examples/evaluations/tutorial/README.md](examples/evaluations/tutorial/README.md)
- [examples/evaluations/tutorial/config/functions/write_haiku/evaluators/compare_haikus/system_instructions.txt](examples/evaluations/tutorial/config/functions/write_haiku/evaluators/compare_haikus/system_instructions.txt)
- [examples/evaluations/tutorial/config/functions/write_haiku/evaluators/metaphor_count/system_instructions.txt](examples/evaluations/tutorial/config/functions/write_haiku/evaluators/metaphor_count/system_instructions.txt)
- [examples/evaluations/tutorial/config/functions/write_haiku/evaluators/valid_haiku/system_instructions.txt](examples/evaluations/tutorial/config/functions/write_haiku/evaluators/valid_haiku/system_instructions.txt)
- [examples/evaluations/tutorial/config/tensorzero.toml](examples/evaluations/tutorial/config/tensorzero.toml)
- [ui/app/components/dataset/DatasetCombobox.tsx](ui/app/components/dataset/DatasetCombobox.tsx)
- [ui/app/components/ui/combobox/ComboboxContent.tsx](ui/app/components/ui/combobox/ComboboxContent.tsx)
- [ui/app/components/utils/NumberInputWithButtons.tsx](ui/app/components/utils/NumberInputWithButtons.tsx)
- [ui/app/hooks/use-dataset-counts.ts](ui/app/hooks/use-dataset-counts.ts)
- [ui/app/routes/evaluations/AdaptiveStoppingPrecision.tsx](ui/app/routes/evaluations/AdaptiveStoppingPrecision.tsx)
- [ui/app/routes/evaluations/AdvancedParametersAccordion.tsx](ui/app/routes/evaluations/AdvancedParametersAccordion.tsx)
- [ui/app/routes/evaluations/LaunchEvaluationModal.tsx](ui/app/routes/evaluations/LaunchEvaluationModal.tsx)
- [ui/app/routes/evaluations/route.tsx](ui/app/routes/evaluations/route.tsx)
- [ui/app/routes/observability/functions/$function_name/ExperimentationSection.tsx](ui/app/routes/observability/functions/$function_name/ExperimentationSection.tsx)
- [ui/app/routes/observability/functions/$function_name/experimentation-data.server.ts](ui/app/routes/observability/functions/$function_name/experimentation-data.server.ts)
- [ui/app/routes/optimization/supervised-fine-tuning/AdvancedParametersAccordion.tsx](ui/app/routes/optimization/supervised-fine-tuning/AdvancedParametersAccordion.tsx)
- [ui/app/utils/evaluations.server.ts](ui/app/utils/evaluations.server.ts)
- [ui/e2e_tests/evaluations.deleted-dataset.spec.ts](ui/e2e_tests/evaluations.deleted-dataset.spec.ts)
- [ui/e2e_tests/evaluations.spec.ts](ui/e2e_tests/evaluations.spec.ts)

</details>





## Overview

The evaluation framework in TensorZero provides a systematic assessment of inference quality through automated evaluators and human feedback integration. Evaluations execute evaluators against inferences (either from datasets or live function calls) and store results as feedback metrics in ClickHouse for analysis and optimization.

The system supports:
- **Inference Evaluations**: Batch evaluation of stored datapoints from datasets using the CLI or UI.
- **Evaluator Types**: `exact_match`, `llm_judge`, `regex`, `tool_use`, and `typescript_judge`.
- **Adaptive Stopping**: Early termination when confidence intervals meet precision targets, saving cost and time.
- **Streaming Results**: Progressive result delivery via Server-Sent Events (SSE) or async channels.
- **Pass/Fail Cutoffs**: Automated status codes for CI/CD integration based on performance thresholds.

Sources: [crates/evaluations/src/lib.rs:140-192](), [docs/evaluations/inference-evaluations/cli-reference.mdx:83-93]()

## Architecture

### System Components and Data Flow

The evaluation framework bridges the gap between stored datasets and the inference gateway. It can run as a standalone CLI tool or as a service within the TensorZero gateway.

**Diagram: Evaluation System Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space (Config)"
        TOML["tensorzero.toml"]
        Func["Function Config"]
        EvalCfg["Evaluator Config"]
    end

    subgraph "Code Entity Space (tensorzero-core)"
        Core["tensorzero-core"]
        Config["Config Struct"]
        DB["DelegatingDatabaseQueries"]
    end

    subgraph "Evaluation Execution (evaluations crate)"
        Runner["run_evaluation_core_streaming"]
        StopMgr["StoppingManager"]
        Tasks["tokio::JoinSet"]
    end

    TOML --> Config
    Config --> Runner
    Runner --> StopMgr
    Runner --> Tasks
    Tasks --> Evaluators["Evaluator Types"]
    
    Evaluators --> EM["exact_match"]
    Evaluators --> LJ["llm_judge"]
    Evaluators --> TS["typescript_judge"]
    
    Tasks --> DB
    DB --> CH[("ClickHouse (Feedback)")]
    DB --> PG[("Postgres (Datasets)")]

    style Runner fill:#f9f9f9
    style StopMgr fill:#f9f9f9
```

**Key Code Entities:**
- **`run_evaluation_core_streaming`**: The central orchestrator that manages the lifecycle of an evaluation run [crates/evaluations/src/lib.rs:278-300]().
- **`StoppingManager`**: Tracks per-evaluator statistics and manages `CancellationToken` instances for adaptive stopping [crates/evaluations/src/stopping.rs:10-40]().
- **`Clients`**: A struct holding the `inference_executor`, database connections, and the `typescript_judge` executor [crates/evaluations/src/lib.rs:91-100]().

Sources: [crates/evaluations/src/lib.rs:91-100](), [crates/evaluations/src/lib.rs:278-300](), [crates/evaluations/src/stopping.rs:10-40]()

## Evaluator Types

### 1. Exact Match
Evaluates whether the generated output exactly matches a reference output provided in the datapoint.
- **Metric type:** Boolean.
- **Implementation:** Performs string comparison after normalizing whitespace.
- **Requirement:** Requires a `reference_output` in the dataset [docs/evaluations/inference-evaluations/configuration-reference.mdx:54-68]().

### 2. LLM Judge
Uses a TensorZero function (and a specified model) to evaluate the output of another function.
- **Metric type:** Configurable (`float` or `boolean`).
- **Optimization:** Configurable (`max` or `min`).
- **Input Formats:** `serialized` (string) or `messages` (conversation history) [docs/evaluations/inference-evaluations/configuration-reference.mdx:70-102]().
- **Reference Output:** Can optionally include the reference output in the judge's prompt [docs/evaluations/inference-evaluations/configuration-reference.mdx:121-135]().

### 3. Regex
Checks whether the generated text matches (or specifically does not match) a defined regex pattern.
- **Metric type:** Boolean.
- **Use Case:** Validating format (e.g., "must contain a valid email").

### 4. Tool Use
Validates whether the inference's tool calls match the expected behavior defined in the datapoint.
- **Metric type:** Boolean.
- **Use Case:** Verifying that an agent called the correct tool with specific arguments [docs/evaluations/inference-evaluations/configuration-reference.mdx:52-53]().

### 5. TypeScript Judge
Runs custom JavaScript/TypeScript code in a secure V8 sandbox to evaluate outputs.
- **Implementation:** Uses `ts-executor-pool` to manage SES/V8 isolates [crates/evaluations/src/evaluators/typescript_judge.rs:15-30]().
- **Safety:** Enforces a tight memory limit (default 10 MiB) and execution timeout (30s) to prevent runaway code [crates/evaluations/src/evaluators/typescript_judge.rs:33-43]().
- **Types:** Automatically bundles TypeScript definitions for `Input` and `ContentBlockChatOutput` so judge code is type-safe [crates/evaluations/src/evaluators/typescript_judge.rs:123-137]().

Sources: [docs/evaluations/inference-evaluations/configuration-reference.mdx:43-153](), [crates/evaluations/src/evaluators/typescript_judge.rs:1-85](), [crates/evaluations/src/evaluators/typescript_judge.rs:123-137]()

## Evaluation Execution

### CLI and Configuration
The evaluation CLI allows users to trigger runs against specific datasets and variants.

**Configuration Example:**
```toml
[functions.write_haiku.evaluators.valid_haiku]
type = "llm_judge"
output_type = "boolean"
optimize = "max"

[functions.write_haiku.evaluators.valid_haiku.variants.gpt_4o_mini_judge]
type = "chat_completion"
model = "openai::gpt-4o-mini"
system_instructions = "functions/write_haiku/evaluators/valid_haiku/system_instructions.txt"
active = true
```
Sources: [examples/evaluations/tutorial/config/tensorzero.toml:26-36]()

### Execution Logic
1. **Setup**: Loads the configuration and initializes the `InferenceExecutor` (either the local gateway or a remote URL) [crates/evaluations/src/lib.rs:146-160]().
2. **Datapoint Retrieval**: Fetches datapoints from Postgres or ClickHouse based on `--dataset-name` or `--datapoint-ids` [crates/evaluations/src/lib.rs:313-335]().
3. **Concurrency**: Uses a `tokio::sync::Semaphore` to control the number of simultaneous inference requests [crates/evaluations/src/lib.rs:353-358]().
4. **Result Collection**: Results are streamed via an `mpsc` channel. Each successful evaluation triggers a feedback entry in the database [crates/evaluations/src/lib.rs:67-69](), [crates/evaluations/src/evaluators/mod.rs:135-151]().

Sources: [crates/evaluations/src/lib.rs:140-360](), [crates/evaluations/src/evaluators/mod.rs:135-151]()

## Adaptive Stopping

Adaptive stopping reduces costs by terminating an evaluator once its result has reached statistical significance.

- **Mechanism**: The `StoppingManager` tracks the running mean and standard error for each evaluator [crates/evaluations/src/stopping.rs:10-30]().
- **Precision Target**: Enabled via `--adaptive-stopping-precision`. An evaluator stops when its 95% confidence interval half-width is within the target precision [docs/evaluations/inference-evaluations/cli-reference.mdx:83-93]().
- **Cancellation**: When an evaluator converges, its `CancellationToken` is triggered. Subsequent datapoint tasks check this token and skip the evaluator [crates/evaluations/src/evaluators/mod.rs:82-88]().

Sources: [crates/evaluations/src/stopping.rs:10-100](), [docs/evaluations/inference-evaluations/cli-reference.mdx:83-93](), [crates/evaluations/src/evaluators/mod.rs:82-88]()

## Pass/Fail Cutoffs

Evaluations can be used as automated tests in CI/CD pipelines using cutoffs.

- **Configuration**: Set via the `--cutoffs` CLI flag or in the `tensorzero.toml` [docs/evaluations/inference-evaluations/cli-reference.mdx:110-125]().
- **Behavior**:
    - For `optimize = "max"`: Fails if `mean < cutoff`.
    - For `optimize = "min"`: Fails if `mean > cutoff`.
- **Exit Code**: The evaluation binary returns a non-zero status code if any evaluator fails its cutoff [crates/evaluations/src/lib.rs:160-165]().

Sources: [docs/evaluations/inference-evaluations/cli-reference.mdx:110-125](), [crates/evaluations/src/lib.rs:160-165]()

## Streaming API (Gateway)

The TensorZero Gateway exposes an SSE endpoint at `/run_evaluation` that mirrors the CLI functionality for integration with the UI or custom dashboards.

**Request Schema:**
- `source`: Identifies the evaluation (Named, Evaluators, or Legacy) [crates/gateway/src/routes/evaluations.rs:35-54]().
- `concurrency`: Number of concurrent requests (default 5) [crates/gateway/src/routes/evaluations.rs:76-77]().
- `inference_cache`: Controls whether to use the cache (default "on") [crates/gateway/src/routes/evaluations.rs:79-80]().

**Event Types:**
- `EvaluationRunStartEvent`: Metadata about the run [crates/gateway/src/routes/evaluations.rs:153-160]().
- `EvaluationRunSuccessEvent`: Results for a single datapoint, including evaluator scores [crates/gateway/src/routes/evaluations.rs:112-119]().
- `EvaluationRunCompleteEvent`: Final summary and usage statistics [crates/gateway/src/routes/evaluations.rs:16-19]().

Sources: [crates/gateway/src/routes/evaluations.rs:35-120](), [crates/gateway/src/routes/evaluations.rs:153-185]()

---

# Page: Workflow Evaluations

# Workflow Evaluations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/evaluations/Cargo.toml](crates/evaluations/Cargo.toml)
- [crates/evaluations/src/sse_events.rs](crates/evaluations/src/sse_events.rs)
- [crates/evaluations/src/stats.rs](crates/evaluations/src/stats.rs)
- [crates/gateway/src/routes/evaluations.rs](crates/gateway/src/routes/evaluations.rs)
- [crates/tensorzero-node/lib/bindings/EvaluationRunCompleteEvent.ts](crates/tensorzero-node/lib/bindings/EvaluationRunCompleteEvent.ts)
- [crates/tensorzero-node/lib/bindings/EvaluationRunSuccessEvent.ts](crates/tensorzero-node/lib/bindings/EvaluationRunSuccessEvent.ts)
- [crates/tensorzero-node/lib/bindings/EvaluationRunUsageSummary.ts](crates/tensorzero-node/lib/bindings/EvaluationRunUsageSummary.ts)
- [crates/tensorzero-optimizers/src/gepa/analyze.rs](crates/tensorzero-optimizers/src/gepa/analyze.rs)
- [crates/tensorzero-optimizers/tests/e2e/gepa/analyze.rs](crates/tensorzero-optimizers/tests/e2e/gepa/analyze.rs)
- [ui/app/components/evaluations/EvalRunSelector.tsx](ui/app/components/evaluations/EvalRunSelector.tsx)
- [ui/app/components/evaluations/EvaluationRunBadge.tsx](ui/app/components/evaluations/EvaluationRunBadge.tsx)
- [ui/app/utils/clickhouse/evaluations.server.ts](ui/app/utils/clickhouse/evaluations.server.ts)
- [ui/app/utils/clickhouse/evaluations.test.ts](ui/app/utils/clickhouse/evaluations.test.ts)
- [ui/app/utils/clickhouse/evaluations.ts](ui/app/utils/clickhouse/evaluations.ts)

</details>



This page details the workflow evaluation system in TensorZero, designed for end-to-end evaluation of agent-based systems and LLM pipelines. It covers the concepts of projects, runs, episodes, and task names, how run statistics are collected, and how these results are presented in the UI.

## Overview

The workflow evaluation system provides a structured way to assess the performance of LLM-powered applications. It allows users to define evaluation runs, track metrics across different variants, and analyze results to identify areas for improvement. This system is crucial for the "evaluate" and "optimize" stages of the TensorZero learning flywheel.

Key components include:
*   **Projects**: Logical groupings of related evaluations.
*   **Runs**: Individual executions of an evaluation, often comparing different model variants or configurations.
*   **Episodes**: A single end-to-end interaction or task within a run, representing a complete workflow execution.
*   **Task Names**: Identifiers for specific steps or sub-tasks within an episode.
*   **Run Statistics**: Aggregated metrics and usage data collected during an evaluation run.
*   **UI Views**: Interactive dashboards for browsing, comparing, and analyzing evaluation results.

## Evaluation Runs and Events

An evaluation run is initiated via the gateway service, which then streams events back to the client. These events provide real-time updates on the progress and results of the evaluation.

### Initiating an Evaluation Run

Evaluations are triggered by an HTTP POST request to the `/evaluations/run` endpoint [crates/gateway/src/routes/evaluations.rs:290-290](). The request body, `RunEvaluationRequest` [crates/gateway/src/routes/evaluations.rs:59-87](), specifies the evaluation configuration, dataset, variant to use, concurrency, and other parameters.

The `EvaluationIdentifier` enum [crates/gateway/src/routes/evaluations.rs:37-54]() allows specifying the evaluation either through an explicit `EvaluationConfig`, by referencing named evaluators, or by referencing a named evaluation defined in the gateway configuration.

```rust
#[derive(ts_rs::TS, Debug, Clone, Deserialize)]
#[ts(export, optional_fields)]
pub struct RunEvaluationRequest {
    /// How the evaluation is configured: either explicit config or named evaluators.
    #[serde(flatten)]
    pub source: EvaluationIdentifier,
    /// Name of the dataset to evaluate (optional, either this or datapoint_ids must be provided)
    #[serde(default)]
    pub dataset_name: Option<String>,
    /// Specific datapoint IDs to evaluate (optional)
    #[serde(default)]
    pub datapoint_ids: Option<Vec<Uuid>>,
    /// Variant to use: either a variant name or a dynamic variant configuration
    #[serde(default)]
    pub variant_name: Option<String>,
    /// Dynamic variant configuration (alternative to variant_name)
    #[serde(default)]
    pub internal_dynamic_variant_config: Option<UninitializedVariantInfo>,
    /// Number of concurrent requests
    #[serde(default = "default_concurrency")]
    pub concurrency: u32,
    /// Cache mode for inference requests
    #[serde(default = "default_inference_cache")]
    pub inference_cache: String,
    /// Maximum number of datapoints to evaluate
    #[serde(default)]
    pub max_datapoints: Option<u32>,
    /// Per-evaluator precision targets for adaptive stopping
    #[serde(default)]
    pub precision_targets: Option<HashMap<String, f32>>,
}
```
Sources:
* [crates/gateway/src/routes/evaluations.rs:37-54]()
* [crates/gateway/src/routes/evaluations.rs:59-87]()
* [crates/gateway/src/routes/evaluations.rs:290-290]()

### Evaluation Stream Events

The gateway streams Server-Sent Events (SSE) back to the client, defined by the `EvaluationRunEvent` enum [crates/evaluations/src/sse_events.rs:19-26]().

```rust
#[derive(ts_rs::TS, Debug, Clone, Serialize, TensorZeroDeserialize)]
#[ts(export)]
#[serde(tag = "type")]
#[serde(rename_all = "snake_case")]
pub enum EvaluationRunEvent {
    Start(EvaluationRunStartEvent),
    Success(EvaluationRunSuccessEvent),
    Error(EvaluationRunErrorEvent),
    FatalError(EvaluationRunFatalErrorEvent),
    Complete(EvaluationRunCompleteEvent),
}
```

The types of events are:
*   `EvaluationRunStartEvent`: Sent at the beginning of an evaluation run, containing metadata like `evaluation_run_id`, `num_datapoints`, `evaluation_name`, `dataset_name`, `variant_name`, and the `evaluation_config` [crates/evaluations/src/sse_events.rs:28-45]().
*   `EvaluationRunSuccessEvent`: Sent for each successfully evaluated datapoint, including the `datapoint` itself, the `response` from the inference, the `evaluations` (scores), `evaluator_errors`, and `processing_time_ms` [crates/evaluations/src/sse_events.rs:47-57]().
*   `EvaluationRunErrorEvent`: Sent when an error occurs during the evaluation of a specific datapoint [crates/evaluations/src/sse_events.rs:59-65]().
*   `EvaluationRunFatalErrorEvent`: Indicates a critical error that terminates the entire evaluation run [crates/evaluations/src/sse_events.rs:67-73]().
*   `EvaluationRunCompleteEvent`: Sent when the evaluation run finishes, providing a `EvaluationRunUsageSummary` [crates/evaluations/src/sse_events.rs:75-79]() with aggregated statistics.

The `EvaluationRunUsageSummary` [crates/evaluations/src/sse_events.rs:82-103]() tracks `success_count`, `error_count`, `total_input_tokens`, `total_output_tokens`, `total_cost`, and `total_processing_time_ms`.

Sources:
* [crates/evaluations/src/sse_events.rs:19-26]()
* [crates/evaluations/src/sse_events.rs:28-45]()
* [crates/evaluations/src/sse_events.rs:47-57]()
* [crates/evaluations/src/sse_events.rs:59-65]()
* [crates/evaluations/src/sse_events.rs:67-73]()
* [crates/evaluations/src/sse_events.rs:75-79]()
* [crates/evaluations/src/sse_events.rs:82-103]()

### Diagram: Evaluation Run Data Flow

```mermaid
graph TD
    A[Client UI/CLI] --> B{HTTP POST /evaluations/run};
    B --> C[Gateway Service];
    C --> D[Evaluations Crate];
    D -- "Streams EvaluationUpdate" --> E[mpsc::Receiver];
    E -- "Converts to SSE Event" --> F[Gateway Service];
    F -- "Streams SSE Events" --> G[Client UI/CLI];

    subgraph Gateway Service
        B
        F
    end

    subgraph Evaluations Crate
        D
        E
    end

    subgraph Client
        A
        G
    end

    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#ccf,stroke:#333,stroke-width:2px
    style E fill:#cfc,stroke:#333,stroke-width:2px
    style F fill:#bbf,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
```
Sources:
* [crates/gateway/src/routes/evaluations.rs:290-290]()
* [crates/evaluations/src/sse_events.rs:19-26]()

## Evaluation Statistics

The `evaluations` crate [crates/evaluations/Cargo.toml:1-3]() is responsible for computing statistics from evaluation results. The `EvaluationStats` struct [crates/evaluations/src/stats.rs:15-20]() collects `EvaluationInfo` (successful evaluations) and `EvaluationError` (failed evaluations).

The `compute_stats` method [crates/evaluations/src/stats.rs:88-154]() calculates mean and standard error for each evaluator. It iterates through `evaluation_infos`, extracts numeric or boolean results, and uses `PerEvaluatorStats` to accumulate data. Bernoulli evaluators (e.g., pass/fail) are handled specifically.

```rust
pub fn compute_stats(
    &self,
    evaluators: &HashMap<String, EvaluatorConfig>,
) -> HashMap<String, EvaluatorStats> {
    info!("Computing evaluation statistics");
    let mut per_evaluator_stats: HashMap<String, PerEvaluatorStats> = evaluators
        .iter()
        .map(|(key, config)| (key.clone(), PerEvaluatorStats::new(config.is_bernoulli())))
        .collect();
    debug!(evaluators = ?evaluators.keys().collect::<Vec<_>>(), "Initialized data collectors for evaluators");

    // Collect evaluation inference data using PerEvaluatorStats
    debug!("Processing evaluation results into statistics");
    for evaluation_info in &self.evaluation_infos {
        for (evaluation_name, evaluation_result) in &evaluation_info.evaluations {
            match evaluation_result {
                Some(Value::Number(n)) => {
                    if let Some(stats) = per_evaluator_stats.get_mut(evaluation_name) {
                        if let Some(num) = n.as_f64() {
                            stats.push(num as f32);
                        }
                    } else {
                        tracing::error!(
                            evaluator_name = %evaluation_name,
                            "Received evaluation result for unknown evaluator"
                        );
                    }
                }
                Some(Value::Bool(b)) => {
                    if let Some(stats) = per_evaluator_stats.get_mut(evaluation_name) {
                        stats.push(if *b { 1.0 } else { 0.0 });
                    } else {
                        tracing::error!(
                            evaluator_name = %evaluation_name,
                            "Received evaluation result for unknown evaluator"
                        );
                    }
                }
                _ => {}
            }
        }
    }

    // Convert PerEvaluatorStats to EvaluatorStats
    debug!("Computing final statistics");
    let stats: HashMap<String, EvaluatorStats> = per_evaluator_stats
        .into_iter()
        .map(|(evaluator_name, per_eval_stats)| {
            let eval_stats = per_eval_stats.to_evaluator_stats();
            debug!(
                evaluator_name = %evaluator_name,
                count = eval_stats.count,
                mean = eval_stats.mean,
                stderr = eval_stats.stderr,
                "Computed statistics for evaluator"
            );
            (evaluator_name, eval_stats)
        })
        .collect();
    info!(
        computed_stats = stats.len(),
        "Statistics computation completed"
    );
    stats
}
```
Sources:
* [crates/evaluations/Cargo.toml:1-3]()
* [crates/evaluations/src/stats.rs:15-20]()
* [crates/evaluations/src/stats.rs:88-154]()

## UI Views for Workflow Evaluation Results

The TensorZero UI provides comprehensive views for browsing and comparing workflow evaluation results. These views are built using React and interact with the backend API to fetch and display data.

### Fetching Evaluation Results

The UI uses `getEvaluationResults` [ui/app/utils/clickhouse/evaluations.server.ts:28-48]() and `getEvaluationsForDatapoint` [ui/app/utils/clickhouse/evaluations.server.ts:50-75]() functions to retrieve evaluation data from the TensorZero gateway. These functions query evaluation results based on `evaluation_run_ids`, `datapoint_id`, and pagination parameters.

```typescript
export async function getEvaluationResults(
  evaluation_run_ids: string[],
  limit: number = 100,
  offset: number = 0,
): Promise<EvaluationResultRow[]> {
  const tensorZeroClient = getTensorZeroClient();

  const response = await tensorZeroClient.getEvaluationResults(
    evaluation_run_ids,
    { limit, offset },
  );

  // Filter out results without metrics (from LEFT JOIN with feedback table)
  const resultsWithMetrics = response.results.filter(
    (row) => row.metric_name != null,
  );

  return Promise.all(
    resultsWithMetrics.map((row) => loadFileDataForEvaluationResult(row)),
  );
}
```

The `pollForEvaluations` [ui/app/utils/clickhouse/evaluations.server.ts:86-126]() and `pollForEvaluationResults` [ui/app/utils/clickhouse/evaluations.server.ts:141-173]() functions are used to handle eventual consistency, polling for results until a specific feedback item is found or max retries are reached.

Sources:
* [ui/app/utils/clickhouse/evaluations.server.ts:28-48]()
* [ui/app/utils/clickhouse/evaluations.server.ts:50-75]()
* [ui/app/utils/clickhouse/evaluations.server.ts:86-126]()
* [ui/app/utils/clickhouse/evaluations.server.ts:141-173]()

### Consolidating Evaluation Results

Raw evaluation results from the API can contain multiple rows for a single datapoint if multiple metrics are collected. The `consolidateEvaluationResults` function [ui/app/utils/clickhouse/evaluations.ts:29-67]() groups these results by `(datapoint_id, evaluation_run_id, variant_name)` and collects all associated metrics into a `ConsolidatedEvaluationResult` [ui/app/utils/clickhouse/evaluations.ts:17-22]().

```typescript
export function consolidateEvaluationResults(
  evaluationResults: EvaluationResultRow[],
  metricsConfig: Record<string, RunMetricMetadata>,
): ConsolidatedEvaluationResult[] {
  const resultMap = new Map<string, ConsolidatedEvaluationResult>();

  for (const result of evaluationResults) {
    // This shouldn't happen in practice, but given the frontend type seemed incorrect, we add this
    // guard to be safe.
    if (!result.metric_name || !result.metric_value) {
      continue;
    }

    const evaluator_name =
      metricsConfig[result.metric_name]?.evaluator_name ?? result.metric_name;

    const metric: ConsolidatedMetric = {
      metric_name: result.metric_name,
      metric_value: result.metric_value,
      evaluator_name,
      evaluator_inference_id: result.evaluator_inference_id ?? undefined,
      is_human_feedback: result.is_human_feedback,
    };

    const key = `${result.datapoint_id}:${result.evaluation_run_id}:${result.variant_name}`;
    const existing = resultMap.get(key);
    if (existing) {
      existing.metrics.push(metric);
    } else {
      const { metric_name, metric_value, ...baseResult } = result;
      resultMap.set(key, {
        ...baseResult,
        metrics: [metric],
      });
    }
  }

  return Array.from(resultMap.values());
}
```

The `mergeRunMetrics` function [ui/app/utils/clickhouse/evaluations.ts:81-117]() merges metrics metadata from multiple evaluation runs, creating a union of all metrics and a configuration map for easy lookup.

Sources:
* [ui/app/utils/clickhouse/evaluations.ts:17-22]()
* [ui/app/utils/clickhouse/evaluations.ts:29-67]()
* [ui/app/utils/clickhouse/evaluations.ts:81-117]()

### Evaluation Run Selector

The `EvalRunSelector` component [ui/app/components/evaluations/EvalRunSelector.tsx:34-34]() allows users to select and compare multiple evaluation runs. It uses a `Popover` and `Command` component for searching and selecting runs.

```typescript
export function EvalRunSelector({
  functionName,
  selectedRunIdInfos,
  allowedRunInfos,
}: EvalRunSelectorProps) {
  // ... component logic ...
}
```

It fetches available runs using a `useFetcher` hook [ui/app/components/evaluations/EvalRunSelector.tsx:55-59]() to the `/api/evaluations/search_runs` endpoint. Selected runs are managed by updating URL search parameters [ui/app/components/evaluations/EvalRunSelector.tsx:77-81]().

Each selected run is displayed using an `EvaluationRunBadge` [ui/app/components/evaluations/EvaluationRunBadge.tsx:26-85](), which shows the variant name, a truncated run ID, and a color-coded indicator. The `getLastUuidSegment` helper [ui/app/components/evaluations/EvaluationRunBadge.tsx:22-24]() extracts the last 6 digits of the UUID for brevity.

Sources:
* [ui/app/components/evaluations/EvalRunSelector.tsx:34-34]()
* [ui/app/components/evaluations/EvalRunSelector.tsx:55-59]()
* [ui/app/components/evaluations/EvalRunSelector.tsx:77-81]()
* [ui/app/components/evaluations/EvaluationRunBadge.tsx:22-24]()
* [ui/app/components/evaluations/EvaluationRunBadge.tsx:26-85]()

### Diagram: UI Data Flow for Evaluation Results

```mermaid
graph TD
    A[UI Component: EvalRunSelector] --> B{useFetcher: /api/evaluations/search_runs};
    B --> C[Gateway Service];
    C -- "SearchEvaluationRunResult[]" --> B;
    A -- "Updates URL Search Params" --> D[URL];
    D --> E[UI Component: Evaluation Results Table];
    E --> F{getEvaluationResults};
    F --> G[TensorZeroClient];
    G -- "EvaluationResultRow[]" --> F;
    F -- "ConsolidateEvaluationResults" --> E;
    E -- "Displays ConsolidatedEvaluationResult[]" --> H[User View];

    subgraph UI Frontend
        A
        D
        E
        F
        H
    end

    subgraph Backend
        C
        G
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#cfc,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#cfc,stroke:#333,stroke-width:2px
    style G fill:#bbf,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
```
Sources:
* [ui/app/components/evaluations/EvalRunSelector.tsx:34-34]()
* [ui/app/utils/clickhouse/evaluations.server.ts:28-48]()
* [ui/app/utils/clickhouse/evaluations.ts:29-67]()

## GEPA Integration

The Genetic Evolutionary Pareto Algorithm (GEPA) optimization system [crates/tensorzero-optimizers/src/gepa/analyze.rs:1-3]() also leverages the evaluation framework. Specifically, the `analyze_inferences` function [crates/tensorzero-optimizers/tests/e2e/gepa/analyze.rs:29-29]() takes `EvaluationInfo` as input to analyze inference outputs and identify errors or improvements. This allows GEPA to use evaluation scores to guide its evolutionary search for better prompts.

Sources:
* [crates/tensorzero-optimizers/src/gepa/analyze.rs:1-3]()
* [crates/tensorzero-optimizers/tests/e2e/gepa/analyze.rs:29-29]()

---

# Page: Optimization System Overview

# Optimization System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/autopilot-tools/src/tools/prod/gepa.rs](crates/autopilot-tools/src/tools/prod/gepa.rs)
- [crates/autopilot-tools/tests/config_tools.rs](crates/autopilot-tools/tests/config_tools.rs)
- [crates/autopilot-tools/tests/datapoint_tools.rs](crates/autopilot-tools/tests/datapoint_tools.rs)
- [crates/autopilot-tools/tests/episode_tools.rs](crates/autopilot-tools/tests/episode_tools.rs)
- [crates/autopilot-tools/tests/feedback_tools.rs](crates/autopilot-tools/tests/feedback_tools.rs)
- [crates/autopilot-tools/tests/inference_tool.rs](crates/autopilot-tools/tests/inference_tool.rs)
- [crates/autopilot-tools/tests/run_evaluation_tool.rs](crates/autopilot-tools/tests/run_evaluation_tool.rs)
- [crates/autopilot-worker/src/wrapper.rs](crates/autopilot-worker/src/wrapper.rs)
- [crates/durable-tools-spawn/src/client.rs](crates/durable-tools-spawn/src/client.rs)
- [crates/durable-tools-spawn/src/error.rs](crates/durable-tools-spawn/src/error.rs)
- [crates/durable-tools-spawn/src/lib.rs](crates/durable-tools-spawn/src/lib.rs)
- [crates/durable-tools-spawn/src/types.rs](crates/durable-tools-spawn/src/types.rs)
- [crates/durable-tools/Cargo.toml](crates/durable-tools/Cargo.toml)
- [crates/durable-tools/src/run_evaluation.rs](crates/durable-tools/src/run_evaluation.rs)
- [crates/durable-tools/src/tensorzero_client/mod.rs](crates/durable-tools/src/tensorzero_client/mod.rs)
- [crates/durable-tools/tests/integration.rs](crates/durable-tools/tests/integration.rs)
- [crates/gateway/src/routes/action.rs](crates/gateway/src/routes/action.rs)
- [crates/gateway/src/routes/external.rs](crates/gateway/src/routes/external.rs)
- [crates/gateway/src/routes/mod.rs](crates/gateway/src/routes/mod.rs)
- [crates/tensorzero-core/src/db/valkey/tests.rs](crates/tensorzero-core/src/db/valkey/tests.rs)
- [crates/tensorzero-core/src/endpoints/datasets/internal/get_datapoint_count.rs](crates/tensorzero-core/src/endpoints/datasets/internal/get_datapoint_count.rs)
- [crates/tensorzero-core/src/optimization/gepa.rs](crates/tensorzero-core/src/optimization/gepa.rs)
- [crates/tensorzero-core/tests/e2e/endpoints/internal/action.rs](crates/tensorzero-core/tests/e2e/endpoints/internal/action.rs)
- [crates/tensorzero-node/lib/bindings/RunEvaluationParams.ts](crates/tensorzero-node/lib/bindings/RunEvaluationParams.ts)
- [crates/tensorzero-node/lib/bindings/ToolFailure.ts](crates/tensorzero-node/lib/bindings/ToolFailure.ts)
- [crates/tensorzero-optimizers/src/endpoints.rs](crates/tensorzero-optimizers/src/endpoints.rs)
- [crates/tensorzero-optimizers/src/gepa/durable/types.rs](crates/tensorzero-optimizers/src/gepa/durable/types.rs)
- [crates/tensorzero-optimizers/src/gepa/sequential/mod.rs](crates/tensorzero-optimizers/src/gepa/sequential/mod.rs)
- [crates/tensorzero-python/src/lib.rs](crates/tensorzero-python/src/lib.rs)
- [crates/tensorzero-python/tensorzero/__init__.py](crates/tensorzero-python/tensorzero/__init__.py)
- [crates/tensorzero-python/tensorzero/tensorzero.pyi](crates/tensorzero-python/tensorzero/tensorzero.pyi)
- [crates/tensorzero-python/tests/otlp_traces_extra_headers/test_traceparent_tensorzero_sdk.py](crates/tensorzero-python/tests/otlp_traces_extra_headers/test_traceparent_tensorzero_sdk.py)
- [crates/tensorzero-python/tests/test_evaluation.py](crates/tensorzero-python/tests/test_evaluation.py)
- [crates/tensorzero-types/src/tool_failure.rs](crates/tensorzero-types/src/tool_failure.rs)

</details>



## Purpose and Scope

This page documents TensorZero's optimization system, which enables automatic improvement of model performance through techniques like fine-tuning and in-context learning. The optimization pipeline transforms production data and evaluation results into training datasets, launches optimization jobs, and integrates the results back into the system as improved variants.

This page covers:
- The three-step optimization pipeline (render, launch, poll)
- Data preparation with `render_samples`
- Optimization job management
- Integration with the variant system

For specific optimization techniques, see:
- Fine-tuning (SFT and RFT): [10.4]()
- Genetic prompt evolution (GEPA): [10.5]()
- Dynamic in-context learning (DICL): [10.6]()

For the evaluation framework that generates training data: [10.1]()

---

## The Optimization Pipeline

The optimization system follows a three-phase pipeline that converts production inferences and curated datasets into improved models or variants.

### Pipeline Architecture

```mermaid
graph LR
    subgraph "Phase 1: Data Preparation"
        Inferences[("Production Inferences<br/>(ClickHouse)")]
        Datapoints[("Curated Datapoints<br/>(Datasets)")]
        Feedback[("User Feedback<br/>(Metrics)")]
        
        Inferences --> RenderSamples["render_samples()<br/>tensorzero_core::endpoints::stored_inferences::render_samples"]
        Datapoints --> RenderSamples
        Feedback --> RenderSamples
        
        RenderSamples --> RenderedSamples["Vec&lt;RenderedSample&gt;<br/>Normalized training data"]
    end
    
    subgraph "Phase 2: Job Execution"
        RenderedSamples --> LaunchOpt["launch_optimization_workflow()<br/>tensorzero_optimizers::endpoints::launch_optimization_workflow"]
        OptConfig["OptimizationConfig<br/>(DICL, SFT, RFT, GEPA)"] --> LaunchOpt
        LaunchOpt --> JobHandle["OptimizationJobHandle<br/>Tracking identifier"]
    end
    
    subgraph "Phase 3: Status Tracking"
        JobHandle --> PollOpt["get_optimization_job_info()<br/>tensorzero_optimizers::endpoints::get_optimization_job_info"]
        PollOpt --> JobInfo["OptimizationJobInfo<br/>Status + Output"]
        JobInfo --> Status{Status?}
        Status -->|Pending| PollOpt
        Status -->|Completed| Output["Optimization Output<br/>(Model ID, Config, etc.)"]
        Status -->|Failed| Error["Error Message"]
    end
    
    subgraph "Phase 4: Integration"
        Output --> UpdateVariants["Update Configuration<br/>(Manual or Automated)"]
        UpdateVariants --> NewVariants["New/Updated Variants<br/>Available for inference"]
    end
```

**Pipeline Phases**

| Phase | Entry Point | Output | Description |
|-------|------------|--------|-------------|
| **Data Preparation** | `render_samples` | `Vec<RenderedSample>` | Converts inferences and datapoints into normalized training format. [crates/tensorzero-optimizers/src/endpoints.rs:24]() |
| **Job Execution** | `launch_optimization_workflow` | `OptimizationJobHandle` | Initiates optimization job with provider-specific configuration. [crates/tensorzero-optimizers/src/endpoints.rs:170-178]() |
| **Status Tracking** | `get_optimization_job_info` | `OptimizationJobInfo` | Monitors job progress and retrieves results. [crates/tensorzero-optimizers/src/endpoints.rs:30-31]() |
| **Integration** | Manual/API | Updated config | Applies optimized model or variant to production via `write_stored_config`. [crates/tensorzero-core/src/db/postgres/stored_config_writes.rs:41-43]() |

Sources: [crates/tensorzero-optimizers/src/endpoints.rs:24](), [crates/tensorzero-optimizers/src/endpoints.rs:170-178](), [crates/tensorzero-core/src/db/postgres/stored_config_writes.rs:41-43]()

---

## Phase 1: Data Preparation with render_samples

The `render_samples` function transforms raw inference data or datapoints into a standardized `RenderedSample` format suitable for training. This process resolves templates, handles tool configurations, and normalizes input/output representations.

### RenderedSample Structure

```mermaid
classDiagram
    class RenderedSample {
        +String function_name
        +ModelInput input
        +ResolvedInput stored_input
        +Option~ChatInferenceOutput~ output
        +Option~Union~ stored_output
        +Optional~UUID~ episode_id
        +Optional~UUID~ inference_id
        +Optional~ToolCallConfigDatabaseInsert~ tool_params
        +Optional~Dict~ output_schema
        +List~ChatInferenceOutput~ dispreferred_outputs
        +Dict~String,String~ tags
    }
    
    class ModelInput {
        +Optional~str~ system
        +List~RequestMessage~ messages
    }
    
    class ResolvedInput {
        +Optional~str~ system
        +List~ResolvedInputMessage~ messages
    }
    
    RenderedSample --> ModelInput : "provider-ready input"
    RenderedSample --> ResolvedInput : "original stored input"
```

**Key Fields**

| Field | Type | Purpose |
|-------|------|---------|
| `function_name` | `String` | Identifies which function this sample belongs to. [crates/tensorzero-python/tensorzero/tensorzero.pyi:160]() |
| `input` | `ModelInput` | Provider-ready input with resolved templates. [crates/tensorzero-python/tensorzero/tensorzero.pyi:161]() |
| `stored_input` | `ResolvedInput` | Original input from inference/datapoint. [crates/tensorzero-python/tensorzero/tensorzero.pyi:162]() |
| `output` | `Option<ChatInferenceOutput>` | Preferred output for chat functions. [crates/tensorzero-python/tensorzero/tensorzero.pyi:163]() |
| `dispreferred_outputs` | `Vec<ChatInferenceOutput>` | Negative examples for preference learning (RFT). [crates/tensorzero-python/tensorzero/tensorzero.pyi:169]() |
| `tool_params` | `Option<ToolCallConfigDatabaseInsert>` | Tool calling configuration. [crates/tensorzero-python/tensorzero/tensorzero.pyi:167]() |

Sources: [crates/tensorzero-python/tensorzero/tensorzero.pyi:159-179](), [crates/tensorzero-core/src/stored_inference.rs:1-50]()

### Creating RenderedSamples

The `render_samples` function takes stored samples (either `StoredInference` or `Datapoint`), a variants mapping, and optional concurrency limit.

**render_samples Function Signature**

```rust
pub async fn render_samples<T: StoredSample + Send>(
    stored_samples: Vec<T>,
    variants: HashMap<String, String>,  // variant_name -> model_name
    concurrency: Option<usize>,
) -> Result<Vec<RenderedSample>, Error>
```

The `variants` parameter maps variant names to model names. This allows targeting specific model versions for fine-tuning even if the production data used a generic model name. [crates/tensorzero-core/src/endpoints/stored_inferences.rs:16-20]()

Sources: [crates/tensorzero-core/src/endpoints/stored_inferences.rs:16-20](), [crates/tensorzero-optimizers/src/endpoints.rs:24]()

---

## Phase 2: Launching Optimization Jobs

Optimization jobs are initiated through `launch_optimization_workflow` (HTTP endpoint) or client methods like `client.optimization.launch_workflow` (Python).

### Optimization Configuration Types

Optimization configurations are defined in `tensorzero-core` and exposed via the client libraries.

```mermaid
graph TB
    OptConfig["UninitializedOptimizerInfo"]
    
    OptConfig --> DICL["UninitializedDiclOptimizationConfig"]
    OptConfig --> SFT_OpenAI["UninitializedOpenAISFTConfig"]
    OptConfig --> RFT_OpenAI["UninitializedOpenAIRFTConfig"]
    OptConfig --> FireworksSFT["UninitializedFireworksSFTConfig"]
    OptConfig --> GCPVertexGeminiSFT["UninitializedGCPVertexGeminiSFTConfig"]
    OptConfig --> TogetherSFT["UninitializedTogetherSFTConfig"]
    OptConfig --> GEPA["UninitializedGEPAConfig"]
    
    GEPA --> GEPAFields["function_name<br/>evaluator_names<br/>analysis_model<br/>mutation_model<br/>batch_size"]
```

**Configuration Overview**

| Type | Purpose | File Pointer |
|------|---------|--------------|
| `UninitializedDiclOptimizationConfig` | Embedding-based example retrieval. | [crates/tensorzero-python/src/lib.rs:47]() |
| `UninitializedOpenAISFTConfig` | OpenAI supervised fine-tuning. | [crates/tensorzero-python/src/lib.rs:48]() |
| `UninitializedOpenAIRFTConfig` | OpenAI reinforcement fine-tuning. | [crates/tensorzero-python/src/lib.rs:49]() |
| `UninitializedFireworksSFTConfig` | Fireworks supervised fine-tuning. | [crates/tensorzero-python/src/lib.rs:47]() |
| `UninitializedGCPVertexGeminiSFTConfig` | GCP Vertex Gemini supervised fine-tuning. | [crates/tensorzero-python/src/lib.rs:48]() |
| `UninitializedTogetherSFTConfig` | Together supervised fine-tuning. | [crates/tensorzero-python/src/lib.rs:50]() |
| `UninitializedGEPAConfig` | Genetic prompt optimization. | [crates/tensorzero-core/src/optimization/gepa.rs:116]() |

Sources: [crates/tensorzero-core/src/optimization/gepa.rs:111-160](), [crates/tensorzero-python/src/lib.rs:47-50](), [crates/tensorzero-python/src/lib.rs:120-126]()

### OptimizationJobHandle

The `OptimizationJobHandle` tracks the optimization job. It is a tagged union identifying the optimization type and its unique ID. [crates/tensorzero-python/tensorzero/tensorzero.pyi:181-188]()

```rust
pub enum OptimizationJobHandle {
    Dicl(Uuid),
    OpenAISFT(Uuid),
    OpenAIRFT(Uuid),
    FireworksSFT(Uuid),
    GCPVertexGeminiSFT(Uuid),
    TogetherSFT(Uuid),
    GEPA(Uuid),
}
```

Sources: [crates/tensorzero-python/tensorzero/tensorzero.pyi:181-188](), [crates/tensorzero-python/src/lib.rs:139]()

---

## Phase 3: Polling and Status Tracking

The `get_optimization_job_info` function (exposed via client methods like `client.optimization.get_job_info`) retrieves the current status and output of an optimization job.

### OptimizationJobInfo Structure

The `OptimizationJobInfo` contains the status and results of a job.

| Field | Type | Description |
|-------|------|-------------|
| `status` | `OptimizationJobStatus` | `Pending`, `Completed`, or `Failed`. [crates/tensorzero-python/tensorzero/tensorzero.pyi:191-194]() |
| `message` | `String` | Progress info or error details. [crates/tensorzero-python/tensorzero/tensorzero.pyi:206]() |
| `output` | `Option<Any>` | The result of the optimization (e.g., model ID). [crates/tensorzero-python/tensorzero/tensorzero.pyi:210]() |
| `estimated_finish` | `Option<i64>` | Unix timestamp for expected completion. [crates/tensorzero-python/tensorzero/tensorzero.pyi:212]() |

Sources: [crates/tensorzero-python/tensorzero/tensorzero.pyi:191-213](), [crates/tensorzero-python/src/lib.rs:140]()

---

## Integration with the Variant System

Optimization results must be integrated back into the TensorZero configuration. This is typically done by writing a new `StoredConfig` or `StoredFunctionConfig` to Postgres.

### Configuration Write Flow

```mermaid
graph TD
    subgraph "Data Space"
        Result["Optimization Output<br/>(Model ID / Variant TOML)"]
    end
    
    subgraph "Code Space"
        WriteStored["PostgresConnectionInfo::write_stored_config<br/>crates/tensorzero-core/src/db/postgres/stored_config_writes.rs"]
        WriteFunc["PostgresConnectionInfo::write_function_config<br/>crates/tensorzero-core/src/db/postgres/function_config_writes.rs"]
        Tx["write_stored_config_in_tx<br/>(Transaction Management)"]
    end
    
    Result --> WriteStored
    Result --> WriteFunc
    WriteStored --> Tx
    WriteFunc --> Tx
    Tx --> DB[("Postgres<br/>(stored_configs table)")]
```

**Key Integration Functions**

- `write_stored_config`: Writes a complete configuration snapshot. [crates/tensorzero-core/src/db/postgres/stored_config_writes.rs:41-43]()
- `write_function_config`: Updates a specific function with a new variant. [crates/tensorzero-core/src/db/postgres/function_config_writes.rs:103-106]()
- `write_stored_config_in_tx`: Handles the actual SQL transactions and advisory locks. [crates/tensorzero-core/src/db/postgres/stored_config_writes.rs:64-67]()

Sources: [crates/tensorzero-core/src/db/postgres/stored_config_writes.rs:41-67](), [crates/tensorzero-core/src/db/postgres/function_config_writes.rs:103-106]()

---

## GEPA: Genetic Prompt Optimization

GEPA (Genetic Evolutionary Pareto Algorithm) is a multi-objective optimization algorithm that evolves prompt templates.

**GEPA Configuration (`GEPAConfig`)**

| Field | Description |
|-------|-------------|
| `function_name` | The function to optimize. [crates/tensorzero-core/src/optimization/gepa.rs:43]() |
| `evaluator_names` | Evaluators used to score variants. [crates/tensorzero-core/src/optimization/gepa.rs:54]() |
| `analysis_model` | Model used to analyze failures. [crates/tensorzero-core/src/optimization/gepa.rs:77]() |
| `mutation_model` | Model used to mutate prompt templates. [crates/tensorzero-core/src/optimization/gepa.rs:80]() |
| `batch_size` | Samples analyzed per iteration (default: 5). [crates/tensorzero-core/src/optimization/gepa.rs:14-16]() |

Sources: [crates/tensorzero-core/src/optimization/gepa.rs:14-110]()

---

# Page: Fine-tuning (SFT and RFT)

# Fine-tuning (SFT and RFT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui/app/components/function/FunctionFormField.tsx](ui/app/components/function/FunctionFormField.tsx)
- [ui/app/components/function/FunctionSelector.tsx](ui/app/components/function/FunctionSelector.tsx)
- [ui/app/components/function/variant/MetricSelector.tsx](ui/app/components/function/variant/MetricSelector.tsx)
- [ui/app/components/metric/CurationMetricSelector.tsx](ui/app/components/metric/CurationMetricSelector.tsx)
- [ui/app/components/model/ModelBadge.tsx](ui/app/components/model/ModelBadge.tsx)
- [ui/app/components/querybuilder/AddButton.tsx](ui/app/components/querybuilder/AddButton.tsx)
- [ui/app/components/querybuilder/FilterRows.tsx](ui/app/components/querybuilder/FilterRows.tsx)
- [ui/app/components/querybuilder/FunctionFormField.tsx](ui/app/components/querybuilder/FunctionFormField.tsx)
- [ui/app/components/querybuilder/InferenceFilterBuilder.tsx](ui/app/components/querybuilder/InferenceFilterBuilder.tsx)
- [ui/app/components/querybuilder/InferenceQueryBuilder.tsx](ui/app/components/querybuilder/InferenceQueryBuilder.tsx)
- [ui/app/components/querybuilder/MetricNameWithTooltip.tsx](ui/app/components/querybuilder/MetricNameWithTooltip.tsx)
- [ui/app/components/querybuilder/inference-filter-schema.ts](ui/app/components/querybuilder/inference-filter-schema.ts)
- [ui/app/routes/datasets/builder/DatasetBuilderForm.tsx](ui/app/routes/datasets/builder/DatasetBuilderForm.tsx)
- [ui/app/routes/datasets/builder/OutputSourceSelector.tsx](ui/app/routes/datasets/builder/OutputSourceSelector.tsx)
- [ui/app/routes/optimization/supervised-fine-tuning/FineTuningStatus.stories.tsx](ui/app/routes/optimization/supervised-fine-tuning/FineTuningStatus.stories.tsx)
- [ui/app/routes/optimization/supervised-fine-tuning/FineTuningStatus.tsx](ui/app/routes/optimization/supervised-fine-tuning/FineTuningStatus.tsx)
- [ui/app/routes/optimization/supervised-fine-tuning/RawDataAccordion.tsx](ui/app/routes/optimization/supervised-fine-tuning/RawDataAccordion.tsx)
- [ui/app/routes/optimization/supervised-fine-tuning/SFTForm.tsx](ui/app/routes/optimization/supervised-fine-tuning/SFTForm.tsx)
- [ui/app/routes/optimization/supervised-fine-tuning/VariantSelector.tsx](ui/app/routes/optimization/supervised-fine-tuning/VariantSelector.tsx)
- [ui/app/routes/optimization/supervised-fine-tuning/model_options.ts](ui/app/routes/optimization/supervised-fine-tuning/model_options.ts)
- [ui/app/routes/optimization/supervised-fine-tuning/route.tsx](ui/app/routes/optimization/supervised-fine-tuning/route.tsx)
- [ui/app/routes/optimization/supervised-fine-tuning/types.ts](ui/app/routes/optimization/supervised-fine-tuning/types.ts)
- [ui/app/utils/config/models.test.ts](ui/app/utils/config/models.test.ts)
- [ui/app/utils/config/models.ts](ui/app/utils/config/models.ts)
- [ui/app/utils/providers.ts](ui/app/utils/providers.ts)
- [ui/e2e_tests/observability.inferences.filter.spec.ts](ui/e2e_tests/observability.inferences.filter.spec.ts)
- [ui/e2e_tests/optimization.supervised-fine-tuning.spec.ts](ui/e2e_tests/optimization.supervised-fine-tuning.spec.ts)
- [ui/playwright.config.ts](ui/playwright.config.ts)

</details>



## Purpose and Scope

This page documents TensorZero's fine-tuning capabilities, which allow you to optimize model behavior by training on collected inference data. TensorZero supports two fine-tuning approaches:

- **Supervised Fine-Tuning (SFT)**: Train models using input-output pairs.
- **Reinforcement Fine-Tuning (RFT)**: Train models using reward signals from automated graders.

TensorZero manages the entire lifecycle: from curating data in the UI and rendering samples using stored templates, to launching jobs on supported providers or self-hosted infrastructure.

Sources: [ui/app/routes/optimization/supervised-fine-tuning/route.tsx:1-100](), [ui/app/routes/optimization/supervised-fine-tuning/SFTForm.tsx:24-150]()

---

## System Architecture

Fine-tuning in TensorZero bridges the gap between stored observability data (ClickHouse) and model training APIs.

```mermaid
graph TB
    subgraph "UI / Client Layer"
        SFTForm["SFTForm (React)"]
        LaunchSFT["launch_sft_job (client.ts)"]
        PollSFT["poll_sft_job (client.ts)"]
    end
    
    subgraph "Data & Curation"
        CH["ClickHouse (Inferences)"]
        CountFetcher["useCountFetcher"]
        MetricSelector["CurationMetricSelector"]
    end
    
    subgraph "Optimization Service"
        LaunchOptimization["launch_optimization"]
        RenderSamples["render_samples"]
        JobStore["jobStore (In-Memory)"]
    end
    
    subgraph "Providers & Recipes"
        OpenAI["OpenAI SFT/RFT API"]
        Fireworks["Fireworks AI API"]
        Together["Together AI API"]
        GCPVertexGemini["GCP Vertex AI Gemini API"]
        SelfHosted["Self-hosted Recipes<br/>(Axolotl, Torchtune, Unsloth)"]
    end
    
    SFTForm --> CountFetcher
    CountFetcher --> CH
    SFTForm --> LaunchSFT
    LaunchSFT --> LaunchOptimization
    LaunchOptimization --> RenderSamples
    RenderSamples --> CH
    
    LaunchOptimization --> OpenAI
    LaunchOptimization --> Fireworks
    LaunchOptimization --> Together
    LaunchOptimization --> GCPVertexGemini
    LaunchOptimization --> SelfHosted
    
    PollSFT --> JobStore
    JobStore --> PollSFT
```

**Figure 1: Fine-tuning Data Flow and System Entities**

The UI provides a structured interface to select a function, a curation metric (or demonstrations), and a target model. The backend then renders the selected inferences into provider-specific formats using the original prompt templates.

Sources: [ui/app/routes/optimization/supervised-fine-tuning/SFTForm.tsx:57-127](), [ui/app/routes/optimization/supervised-fine-tuning/route.tsx:32-100]()

---

## Supervised Fine-Tuning (SFT)

### Supported Providers

TensorZero supports SFT on several major providers via their respective APIs. The UI allows selecting these models and configuring advanced parameters.

| Provider | Supported Models (Examples) | Configuration Type |
|----------|-----------------------------|--------------------|
| **OpenAI** | `gpt-4.1-2025-04-14`, `gpt-4o-2024-08-06` | `openai` |
| **Fireworks** | `llama-3.3-70b-instruct`, `llama-3.2-3b-instruct` | `fireworks` |
| **GCP Vertex AI Gemini** | `gemini-2.5-flash-lite`, `gemini-2.5-pro` | `gcp_vertex_gemini` |
| **Together** | `gpt-oss-20b`, `DeepSeek-R1-0528` | `together` |

Sources: [ui/app/routes/optimization/supervised-fine-tuning/model_options.ts:11-77](), [ui/e2e_tests/optimization.supervised-fine-tuning.spec.ts:19-53]()

### Configuration and Form Handling

The `SFTForm` component manages the parameters required to launch a job. It uses `react-hook-form` and validates inputs against the `SFTFormValuesSchema`.

**Key Form Fields:**
- **Function**: The TensorZero function to optimize [ui/app/routes/optimization/supervised-fine-tuning/SFTForm.tsx:175-180]().
- **Metric**: The feedback metric used to filter "good" inferences for the training set. Options include specific feedback metrics or `demonstration` [ui/app/components/metric/CurationMetricSelector.tsx:85-90]().
- **Variant**: The specific prompt variant used to render the training data [ui/app/routes/optimization/supervised-fine-tuning/SFTForm.tsx:206-210]().
- **Model**: The base model to be fine-tuned [ui/app/routes/optimization/supervised-fine-tuning/SFTForm.tsx:217-217]().
- **Advanced Parameters**: Includes `validationSplitPercent`, `maxSamples`, and `threshold` [ui/app/routes/optimization/supervised-fine-tuning/SFTForm.tsx:37-44]().

Sources: [ui/app/routes/optimization/supervised-fine-tuning/SFTForm.tsx:36-52](), [ui/app/routes/optimization/supervised-fine-tuning/types.ts:1-20]()

---

## Self-Hosted Fine-tuning Recipes

For users who prefer to run fine-tuning on their own infrastructure (e.g., local GPUs or private clusters), TensorZero provides "recipes" using popular open-source libraries. These recipes include pre-configured environments and scripts to ingest TensorZero data.

### Supported Frameworks
- **Axolotl**: A popular wrapper for various fine-tuning techniques (QLoRA, etc.).
- **Torchtune**: PyTorch-native library for LLM fine-tuning.
- **Unsloth**: Optimized for 2x faster training and 70% less memory usage.

These recipes typically use `uv` for dependency management and expect data in the format exported by TensorZero's rendering service.

Sources: [recipes/supervised_fine_tuning/axolotl/uv.lock:1-50](), [recipes/supervised_fine_tuning/torchtune/uv.lock:1-40](), [recipes/supervised_fine_tuning/unsloth/uv.lock:1-30]()

---

## Reinforcement Fine-Tuning (RFT)

Reinforcement Fine-Tuning (RFT) allows optimizing models based on a reward signal (feedback) rather than just static input-output pairs. In the TensorZero UI, this is often handled by selecting a metric that represents the desired behavior (e.g., `exact_match` or a specific float feedback) and using it to curate the training set.

### Grader Integration
RFT relies on "graders" to provide the reward signal. These can be:
- **Deterministic Graders**: e.g., `exact_match`.
- **LLM Judges**: Using another model to score the performance of the model being trained.

The `CurationMetricSelector` component allows users to choose these metrics, which then dictates which inferences are selected as "positive" examples for the optimization job.

Sources: [ui/app/components/metric/CurationMetricSelector.tsx:53-75](), [ui/app/routes/optimization/supervised-fine-tuning/SFTForm.tsx:188-198]()

---

## Job Lifecycle and Status Tracking

Once a fine-tuning job is launched via the `action` in `route.tsx`, it is assigned a `jobId` and stored in the `jobStore`.

```mermaid
sequenceDiagram
    participant User
    participant UI as SFT Route (React)
    participant Action as Action (route.tsx)
    participant Store as jobStore
    participant API as Provider API

    User->>UI: Submit SFT Form
    UI->>Action: POST /optimization/supervised-fine-tuning
    Action->>API: Launch Job (launch_sft_job)
    API-->>Action: OptimizationJobHandle
    Action->>Store: Save JobInfo (formData + handle)
    Action-->>UI: Redirect to /optimization/supervised-fine-tuning/:jobId
    
    loop Polling
        UI->>Store: Poll for status (poll_sft_job)
        Store-->>UI: OptimizationJobInfo (Pending/Completed/Failed)
        UI->>User: Update Progress Indicator
    end
```

**Figure 2: Fine-tuning Job Lifecycle and State Management**

### Status Components
- **`FineTuningStatus`**: Renders the current state of the job, including a progress bar, training tokens, and estimated finish time [ui/app/routes/optimization/supervised-fine-tuning/FineTuningStatus.tsx:1-100]().
- **`RawDataAccordion`**: Displays the JSON configuration sent to the optimizer [ui/app/routes/optimization/supervised-fine-tuning/RawDataAccordion.tsx:1-20]().
- **`ModelBadge`**: Shows the provider and model being tuned [ui/app/components/model/ModelBadge.tsx:1-20]().

Sources: [ui/app/routes/optimization/supervised-fine-tuning/route.tsx:32-100](), [ui/app/routes/optimization/supervised-fine-tuning/FineTuningStatus.tsx:1-50](), [ui/app/routes/optimization/supervised-fine-tuning/FineTuningStatus.stories.tsx:36-150]()

---

## Optimization Configs and Outputs

When a job completes, the provider returns a new model identifier. TensorZero provides a utility `dump_optimizer_output` to format this result into a snippet that can be directly pasted into a `tensorzero.toml` file.

```toml
[models.my-fine-tuned-model]
routing = [ "ft:gpt-4o-mini:my-org:custom-suffix:abc123" ]

[models.my-fine-tuned-model.providers.my-fine-tuned-model]
type = "openai"
model_name = "ft:gpt-4o-mini:my-org:custom-suffix:abc123"
```

The UI displays this generated configuration in the `FineTuningStatus` component once the job status transitions to `completed`. The `dump_optimizer_output` function [ui/app/utils/config/models.ts:4-62]() processes the `OptimizerOutput` [ui/app/utils/config/models.ts:2]() to generate this TOML snippet, handling various provider-specific details and cleaning up unnecessary fields like `timeouts` and empty `content_type_overrides`.

Sources: [ui/app/routes/optimization/supervised-fine-tuning/route.tsx:130-137](), [ui/app/utils/config/models.ts:1-50](), [ui/app/routes/optimization/supervised-fine-tuning/FineTuningStatus.stories.tsx:81-130]()

---

# Page: GEPA (Genetic Evolutionary Pareto Algorithm)

# GEPA (Genetic Evolutionary Pareto Algorithm)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/durable-tools-spawn/src/client.rs](crates/durable-tools-spawn/src/client.rs)
- [crates/durable-tools-spawn/src/error.rs](crates/durable-tools-spawn/src/error.rs)
- [crates/durable-tools-spawn/src/lib.rs](crates/durable-tools-spawn/src/lib.rs)
- [crates/durable-tools-spawn/src/types.rs](crates/durable-tools-spawn/src/types.rs)
- [crates/gateway/src/routes/action.rs](crates/gateway/src/routes/action.rs)
- [crates/gateway/src/routes/external.rs](crates/gateway/src/routes/external.rs)
- [crates/gateway/src/routes/mod.rs](crates/gateway/src/routes/mod.rs)
- [crates/tensorzero-core/src/db/valkey/tests.rs](crates/tensorzero-core/src/db/valkey/tests.rs)
- [crates/tensorzero-core/src/endpoints/datasets/internal/get_datapoint_count.rs](crates/tensorzero-core/src/endpoints/datasets/internal/get_datapoint_count.rs)
- [crates/tensorzero-core/src/optimization/gepa.rs](crates/tensorzero-core/src/optimization/gepa.rs)
- [crates/tensorzero-optimizers/src/endpoints.rs](crates/tensorzero-optimizers/src/endpoints.rs)
- [crates/tensorzero-optimizers/src/gepa/durable/types.rs](crates/tensorzero-optimizers/src/gepa/durable/types.rs)
- [crates/tensorzero-python/src/lib.rs](crates/tensorzero-python/src/lib.rs)
- [crates/tensorzero-python/tensorzero/__init__.py](crates/tensorzero-python/tensorzero/__init__.py)
- [crates/tensorzero-python/tensorzero/tensorzero.pyi](crates/tensorzero-python/tensorzero/tensorzero.pyi)
- [crates/tensorzero-python/tests/otlp_traces_extra_headers/test_traceparent_tensorzero_sdk.py](crates/tensorzero-python/tests/otlp_traces_extra_headers/test_traceparent_tensorzero_sdk.py)
- [crates/tensorzero-python/tests/test_evaluation.py](crates/tensorzero-python/tests/test_evaluation.py)
- [docs/optimization/gepa.mdx](docs/optimization/gepa.mdx)
- [examples/docs/guides/optimization/gepa/README.md](examples/docs/guides/optimization/gepa/README.md)
- [examples/docs/guides/optimization/gepa/config/functions/extract_entities/evaluators/judge_improvement/system_instructions.txt](examples/docs/guides/optimization/gepa/config/functions/extract_entities/evaluators/judge_improvement/system_instructions.txt)
- [examples/docs/guides/optimization/gepa/config/functions/extract_entities/initial_prompt/system_template.minijinja](examples/docs/guides/optimization/gepa/config/functions/extract_entities/initial_prompt/system_template.minijinja)
- [examples/docs/guides/optimization/gepa/config/functions/extract_entities/output_schema.json](examples/docs/guides/optimization/gepa/config/functions/extract_entities/output_schema.json)
- [examples/docs/guides/optimization/gepa/config/tensorzero.toml](examples/docs/guides/optimization/gepa/config/tensorzero.toml)
- [examples/docs/guides/optimization/gepa/docker-compose.yml](examples/docs/guides/optimization/gepa/docker-compose.yml)
- [examples/docs/guides/optimization/gepa/main.py](examples/docs/guides/optimization/gepa/main.py)
- [examples/docs/guides/optimization/gepa/ner.py](examples/docs/guides/optimization/gepa/ner.py)
- [examples/docs/guides/optimization/gepa/pyproject.toml](examples/docs/guides/optimization/gepa/pyproject.toml)
- [examples/docs/guides/optimization/gepa/uv.lock](examples/docs/guides/optimization/gepa/uv.lock)

</details>



GEPA is a prompt optimization method that uses genetic algorithms with multi-objective Pareto filtering to iteratively improve prompt templates. Unlike fine-tuning methods (see [Fine-tuning (SFT and RFT)](./10.4.md)), GEPA operates by evolving prompts through analyze-mutate-evaluate cycles, maintaining a Pareto frontier of non-dominated variants across multiple evaluation metrics.

This page covers the GEPA implementation, configuration, and algorithm details. For general optimization concepts, see [Optimization System Overview](./10.3.md). For embedding-based optimization, see [DICL (Dynamic In-Context Learning)](./10.6.md).

## Purpose and Scope

GEPA is a synchronous optimizer that:
- Evaluates baseline prompt variants on a validation dataset.
- Analyzes inference outputs to identify improvement opportunities.
- Generates mutated variants with improved prompts.
- Maintains a Pareto frontier of optimal variants across multiple metrics.
- Iterates this process for a fixed number of generations.

The implementation is primarily located in `crates/tensorzero-optimizers/src/gepa/` and `crates/tensorzero-core/src/optimization/gepa.rs`.

## Algorithm Overview

The algorithm operates in three main stages: initialization, the iteration loop, and finalization.

### Logic Flow

```mermaid
flowchart TD
    Start["Start GEPA Optimization"]
    Validate["validate_gepa_config()<br/>validate_examples()"]
    InitEval["Evaluate Initial Variants<br/>on Validation Dataset"]
    InitPareto["Initialize Pareto Frontier<br/>Seed with Initial Variants"]

    IterStart["Iteration Loop<br/>(max_iterations)"]
    Sample["sample_by_frequency()<br/>Sample Parent"]
    Minibatch["Create Minibatch Dataset<br/>(batch_size samples)"]
    EvalParent["evaluate_variant()<br/>on Minibatch"]
    Analyze["analyze_inferences()<br/>tensorzero::gepa::analyze"]
    Mutate["mutate_variant()<br/>tensorzero::gepa::mutate"]
    EvalChild["evaluate_variant()<br/>on Minibatch"]

    CheckImprove{"is_improvement()?<br/>Child Pareto-dominates<br/>Parent on Minibatch?"}
    EvalVal["evaluate_variant()<br/>on Validation Dataset"]
    UpdateFrontier["ParetoFrontier::update()<br/>3-Step Algorithm"]

    IterEnd{"More Iterations?"}
    Cleanup["Cleanup Temporary Datasets"]
    Return["Return Pareto Frontier<br/>Variants"]

    Start --> Validate
    Validate --> InitEval
    InitEval --> InitPareto
    InitPareto --> IterStart
    IterStart --> Sample
    Sample --> Minibatch
    Minibatch --> EvalParent
    EvalParent --> Analyze
    Analyze --> Mutate
    Mutate --> EvalChild
    EvalChild --> CheckImprove

    CheckImprove -->|Yes| EvalVal
    CheckImprove -->|No| IterEnd
    EvalVal --> UpdateFrontier
    UpdateFrontier --> IterEnd

    IterEnd -->|Yes| IterStart
    IterEnd -->|No| Cleanup
    Cleanup --> Return
```

**Sources:** [crates/tensorzero-optimizers/src/gepa/sequential/mod.rs:40-169](), [crates/tensorzero-optimizers/src/gepa/pareto.rs:865-900]()

## Core Components and Code Entity Space

The GEPA system bridges high-level optimization goals with specific code entities in the `tensorzero-optimizers` and `tensorzero-core` crates.

### Component Architecture

```mermaid
graph TB
    subgraph "tensorzero-optimizers (Crate)"
        ModEntry["gepa/sequential/mod.rs<br/>Optimizer::launch()"]

        subgraph "Validation"
            Validate["gepa/validate.rs<br/>validate_gepa_config()"]
            GetVariants["gepa/validate.rs<br/>get_uninitialized_variant_configs()"]
        end

        subgraph "Analysis Phase"
            Analyze["gepa/analyze.rs<br/>analyze_inferences()"]
            AnalyzeFunc["Built-in Function<br/>tensorzero::gepa::analyze"]
        end

        subgraph "Mutation Phase"
            Mutate["gepa/mutate.rs<br/>mutate_variant()"]
            MutateFunc["Built-in Function<br/>tensorzero::gepa::mutate"]
        end

        subgraph "Pareto Filtering"
            Frontier["gepa/pareto.rs<br/>ParetoFrontier"]
            Update["ParetoFrontier::update()"]
            Sample["ParetoFrontier::sample_by_frequency()"]
        end
    end

    subgraph "tensorzero-core (Crate)"
        Config["optimization/gepa.rs<br/>GEPAConfig / UninitializedGEPAConfig"]
        PyClasses["optimization/gepa.rs<br/>GepaProgress / GepaEvaluatorStats"]
    end

    ModEntry --> Validate
    ModEntry --> GetVariants
    ModEntry --> Analyze
    ModEntry --> Mutate
    ModEntry --> Frontier
    Config -.-> ModEntry
```

**Sources:** [crates/tensorzero-optimizers/src/gepa/sequential/mod.rs:40-60](), [crates/tensorzero-core/src/optimization/gepa.rs:41-160](), [crates/tensorzero-optimizers/src/gepa/analyze.rs:32-40]()

### Component Responsibilities

| Component | File | Primary Responsibility |
|-----------|------|------------------------|
| **GEPAConfig** | `crates/tensorzero-core/src/optimization/gepa.rs` | Defines parameters like `analysis_model`, `mutation_model`, and `batch_size`. |
| **Launch** | `crates/tensorzero-optimizers/src/gepa/sequential/mod.rs` | Orchestrates the entire GEPA optimization flow and manages the iteration loop. |
| **Analyze** | `crates/tensorzero-optimizers/src/gepa/analyze.rs` | Calls the `analyze` model to diagnose quality issues in inference outputs. |
| **Mutate** | `crates/tensorzero-optimizers/src/gepa/mutate.rs` | Calls the `mutate` model to generate improved template variants based on analyses. |
| **Evaluate** | `crates/tensorzero-optimizers/src/gepa/evaluate.rs` | Handles dataset creation and evaluation runs using `run_evaluation_core_streaming`. |
| **Pareto** | `crates/tensorzero-optimizers/src/gepa/pareto.rs` | Implements the `ParetoFrontier` struct and multi-objective dominance filtering. |

**Sources:** [crates/tensorzero-core/src/optimization/gepa.rs:41-110](), [crates/tensorzero-optimizers/src/gepa/sequential/mod.rs:1-30](), [crates/tensorzero-optimizers/src/gepa/pareto.rs:1-50]()

## Analysis and Mutation Phases

### Analyze Phase
The analyze phase uses an LLM (the `analysis_model`) to identify errors or improvement opportunities in the parent variant's outputs. It constructs an input for the built-in `tensorzero::gepa::analyze` function.

**Sources:** [crates/tensorzero-optimizers/src/gepa/analyze.rs:32-50](), [crates/tensorzero-core/src/optimization/gepa.rs:77-78]()

### Mutate Phase
The mutate phase generates improved prompt templates by synthesizing analyses from the parent variant's performance on a minibatch. It ensures the mutated templates match the structure of the parent variant (e.g., same template names).

**Sources:** [crates/tensorzero-optimizers/src/gepa/mutate.rs:36-50](), [crates/tensorzero-core/src/optimization/gepa.rs:79-80]()

## Pareto Frontier Implementation

The `ParetoFrontier` maintains a set of non-dominated variants across multiple evaluators and multiple datapoints.

### Three-Step Algorithm
1. **Instance-wise Pareto Sets**: For each datapoint, identify variants that are non-dominated on that specific instance.
2. **Union of Candidates**: Take the union of all instance-wise optimal variants.
3. **Global Dominance Filtering**: Apply a global filter where a variant $A$ is removed if there exists a variant $B$ that is at least as good as $A$ on all objectives (datapoint-evaluator pairs) and strictly better on at least one.

**Sources:** [crates/tensorzero-optimizers/src/gepa/pareto.rs:160-250](), [crates/tensorzero-optimizers/src/gepa/pareto.rs:640-700]()

### Frequency-Based Sampling
The frontier tracks "frequency"—the number of datapoints for which a variant is Pareto-optimal. `sample_by_frequency()` uses weighted random choice proportional to these frequencies to select parents for the next iteration.

**Sources:** [crates/tensorzero-optimizers/src/gepa/pareto.rs:270-322](), [crates/tensorzero-optimizers/src/gepa/pareto.rs:751-770]()

## Configuration Options

GEPA is configured via the `GEPAConfig` struct (or `UninitializedGEPAConfig` in TOML).

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `function_name` | `String` | Target function to optimize. | Required |
| `evaluator_names` | `Vec<String>` | Names of evaluators used to score candidate variants. | Required |
| `analysis_model` | `String` | Model used for analysis (e.g., `openai::gpt-4o`). | Required |
| `mutation_model` | `String` | Model used for mutation. | Required |
| `batch_size` | `usize` | Number of training samples per iteration. | `5` [crates/tensorzero-core/src/optimization/gepa.rs:14-16]() |
| `max_iterations` | `u32` | Maximum number of training iterations. | `1` [crates/tensorzero-core/src/optimization/gepa.rs:18-20]() |
| `max_concurrency` | `u32` | Max concurrent inference calls. | `10` [crates/tensorzero-core/src/optimization/gepa.rs:22-24]() |
| `include_inference_for_mutation` | `bool` | Whether to include inference I/O in Analysis for mutation. | `true` [crates/tensorzero-core/src/optimization/gepa.rs:29-31]() |
| `evaluation_name` | `Option<String>` | *Deprecated*. Name of the evaluation used to score candidate variants. Prefer `evaluator_names`. | `None` [crates/tensorzero-core/src/optimization/gepa.rs:46-49]() |
| `initial_variants` | `Option<Vec<String>>` | Optional list of variant names to initialize GEPA with. If `None`, all variants for the function are used. | `None` [crates/tensorzero-core/src/optimization/gepa.rs:56-59]() |
| `variant_prefix` | `Option<String>` | Prefix for the name of the new optimized variants. | `None` [crates/tensorzero-core/src/optimization/gepa.rs:62-65]() |
| `seed` | `Option<u32>` | Optional random seed for reproducibility. | `None` [crates/tensorzero-core/src/optimization/gepa.rs:84-87]() |
| `timeout` | `u64` | Client timeout in seconds for TensorZero gateway operations. | `300` [crates/tensorzero-core/src/optimization/gepa.rs:26-28]() |
| `retries` | `RetryConfig` | Retry configuration for inference calls during GEPA optimization. | Default `RetryConfig` [crates/tensorzero-core/src/optimization/gepa.rs:103-104]() |
| `max_tokens` | `Option<u32>` | Maximum number of tokens to generate for analysis and mutation model calls. | `None` [crates/tensorzero-core/src/optimization/gepa.rs:107-110]() |

**Sources:** [crates/tensorzero-core/src/optimization/gepa.rs:41-160](), [crates/tensorzero-core/src/optimization/gepa.rs:14-32]()

## Python and Client Integration

The GEPA optimization can be launched and polled via the TensorZero clients. The `UninitializedGEPAConfig` class is exposed in the Python client for configuration [crates/tensorzero-python/src/lib.rs:125]().

```python
# Example Python usage
result = await client.optimization.gepa.launch(
    function_name="extract_entities",
    dataset_name="ner_dataset",
    evaluators=["judge_improvement"],
    analysis_model="openai::gpt-4o",
    mutation_model="openai::gpt-4o",
    max_iterations=10
)

# Polling for progress
status = await client.optimization.gepa.get(task_id=result.task_id)
print(f"Current iteration: {status['progress']['current_iteration']}")
```

**Sources:** [examples/docs/guides/optimization/gepa/main.py:71-109](), [crates/tensorzero-python/src/lib.rs:130-132]()

### Data Flow for API Operations

```mermaid
sequenceDiagram
    participant User as Python Client
    participant Gateway as TensorZero Gateway
    participant Opt as GEPA Optimizer
    participant DB as ClickHouse/Postgres

    User->>Gateway: POST /v1/optimization/gepa (launch)
    Gateway->>DB: Fetch Datapoints (Dataset)
    Gateway->>Opt: launch(GEPAConfig)
    Opt-->>Gateway: Task ID (Uuid)
    Gateway-->>User: GepaLaunchResponse

    loop Polling
        User->>Gateway: GET /v1/optimization/gepa/{task_id}
        Gateway->>Opt: get_status(task_id)
        Opt-->>Gateway: GepaProgress / Statistics
        Gateway-->>User: GepaGetResponse
    end
```

**Sources:** [crates/tensorzero-optimizers/src/endpoints.rs:170-192](), [crates/tensorzero-python/src/lib.rs:130-132](), [examples/docs/guides/optimization/gepa/main.py:88-109]()

## Use Cases and Limitations

### Use Cases
- **Automated Prompt Engineering**: Iteratively refining complex system instructions without manual trial-and-error.
- **Multi-Objective Optimization**: Improving prompts when there are trade-offs (e.g., conciseness vs. accuracy).
- **Few-Shot Selection**: When `include_inference_for_mutation` is enabled, GEPA can identify successful examples to include in future prompt templates.

### Limitations
- **Inference Cost**: Requires many evaluation runs (batch_size × iterations × variants).
- **Latency**: Optimization is a long-running process, though it can be polled asynchronously.
- **Context Length**: Large batch sizes or long few-shot examples can exceed the context window of the analysis/mutation models.

**Sources:** [docs/optimization/gepa.mdx:12-24](), [crates/tensorzero-core/src/optimization/gepa.rs:90-99]()

---

# Page: DICL (Dynamic In-Context Learning)

# DICL (Dynamic In-Context Learning)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tensorzero-core/src/cache.rs](crates/tensorzero-core/src/cache.rs)
- [crates/tensorzero-core/src/embeddings.rs](crates/tensorzero-core/src/embeddings.rs)
- [crates/tensorzero-core/src/model.rs](crates/tensorzero-core/src/model.rs)
- [crates/tensorzero-core/src/observability/genai_conventions.rs](crates/tensorzero-core/src/observability/genai_conventions.rs)
- [crates/tensorzero-core/src/observability/mod.rs](crates/tensorzero-core/src/observability/mod.rs)
- [crates/tensorzero-core/src/observability/openinference_conventions.rs](crates/tensorzero-core/src/observability/openinference_conventions.rs)
- [crates/tensorzero-core/src/providers/dummy.rs](crates/tensorzero-core/src/providers/dummy.rs)
- [crates/tensorzero-core/src/variant/best_of_n_sampling.rs](crates/tensorzero-core/src/variant/best_of_n_sampling.rs)
- [crates/tensorzero-core/src/variant/chat_completion/mod.rs](crates/tensorzero-core/src/variant/chat_completion/mod.rs)
- [crates/tensorzero-core/src/variant/dicl.rs](crates/tensorzero-core/src/variant/dicl.rs)
- [crates/tensorzero-core/src/variant/mixture_of_n.rs](crates/tensorzero-core/src/variant/mixture_of_n.rs)
- [crates/tensorzero-core/src/variant/mod.rs](crates/tensorzero-core/src/variant/mod.rs)
- [crates/tensorzero-core/tests/e2e/db/cache_queries.rs](crates/tensorzero-core/tests/e2e/db/cache_queries.rs)
- [crates/tensorzero-core/tests/e2e/otel.rs](crates/tensorzero-core/tests/e2e/otel.rs)

</details>



Dynamic In-Context Learning (DICL) is an inference-time optimization that improves LLM performance by incorporating relevant historical examples into your prompt. Instead of static few-shot examples, DICL selects the most relevant examples at inference time based on the semantic similarity of the current input to historical data stored in the TensorZero observability database.

## Overview

DICL implements retrieval-augmented generation (RAG) for few-shot learning. When an inference request arrives, the DICL variant:

1.  **Embeds** the current input using a configured `embedding_model` [crates/tensorzero-core/src/variant/dicl.rs:551-606]().
2.  **Retrieves** similar historical inferences from ClickHouse using cosine similarity [crates/tensorzero-core/src/variant/dicl.rs:405-549]().
3.  **Augments** the prompt by prepending the `k` most similar examples to the current message history [crates/tensorzero-core/src/variant/dicl.rs:644-696]().
4.  **Generates** a response using the specified LLM with the enhanced prompt [crates/tensorzero-core/src/variant/dicl.rs:248-346]().

### When to use DICL
DICL is highly data-efficient, working best with dozens to thousands of curated examples. It is a "low complexity" optimization compared to fine-tuning but carries higher inference costs due to increased input tokens.

## Configuration

DICL variants are defined within a function's `variants` section in `tensorzero.toml`.

```toml
[functions.extract_entities.variants.dicl_variant]
type = "experimental_dynamic_in_context_learning"
embedding_model = "openai::text-embedding-3-small"
k = 10
model = "openai::gpt-4o-mini"
system_instructions = "functions/extract_entities/dicl_prompt.minijinja"
max_distance = 0.5
```

### Parameters

| Parameter | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `type` | String | Yes | Must be `experimental_dynamic_in_context_learning` [crates/tensorzero-core/src/variant/dicl.rs:183]() |
| `embedding_model` | String | Yes | Name of the embedding model to use for retrieval [crates/tensorzero-core/src/variant/dicl.rs:60]() |
| `k` | Integer | Yes | Number of similar examples to retrieve [crates/tensorzero-core/src/variant/dicl.rs:61]() |
| `model` | String | Yes | The LLM that generates the final output [crates/tensorzero-core/src/variant/dicl.rs:62]() |
| `system_instructions` | Path | No | Path to the system prompt template [crates/tensorzero-core/src/variant/dicl.rs:63]() |
| `max_distance` | Float | No | Cosine distance threshold for retrieval [crates/tensorzero-core/src/variant/dicl.rs:79]() |

Sources: [crates/tensorzero-core/src/variant/dicl.rs:58-80]()

## Execution Flow

### Code Entity Interaction

The following diagram bridges the natural language concepts of DICL to the specific code entities in the `tensorzero-core` crate.

```mermaid
graph TD
    subgraph "Inference Request"
        Input["LazyResolvedInput"]
    end

    subgraph "tensorzero-core::variant::dicl"
        DiclInfer["DiclConfig::infer()"]
        PrepEmbed["prepare_embedding_request()"]
        RetEx["retrieve_examples_with_input_embedding()"]
        AugInput["create_augmented_input()"]
    end

    subgraph "External Systems"
        EmbedModel["EmbeddingModelTable"]
        ClickHouse["ClickHouse (ChatInference Table)"]
        LLM["InferenceProvider (LLM)"]
    end

    Input --> DiclInfer
    DiclInfer --> PrepEmbed
    PrepEmbed --> EmbedModel
    EmbedModel --> RetEx
    RetEx --> ClickHouse
    ClickHouse --> AugInput
    AugInput --> LLM
```
Sources: [crates/tensorzero-core/src/variant/dicl.rs:248-346](), [crates/tensorzero-core/src/variant/dicl.rs:405-549](), [crates/tensorzero-core/src/variant/dicl.rs:551-606](), [crates/tensorzero-core/src/variant/dicl.rs:644-696]()

### Data Transformation Pipeline

This diagram shows how data is transformed from a raw user input into an augmented few-shot prompt.

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserQuery["'Extract entities from: TensorZero is an LLM gateway'"]
    end

    subgraph "Code Entity Space"
        Vector["Vec&lt;f32&gt; (Embedding)"]
        DBQuery["SQL: SELECT input_messages FROM ChatInference ..."]
        Examples["Vec&lt;ResolvedInputMessage&gt;"]
        FinalPrompt["ModelInferenceRequest"]
    end

    UserQuery -- "prepare_embedding_request()" --> Vector
    Vector -- "retrieve_examples_with_input_embedding()" --> DBQuery
    DBQuery -- "ClickHouse Results" --> Examples
    Examples -- "create_augmented_input()" --> FinalPrompt
```
Sources: [crates/tensorzero-core/src/variant/dicl.rs:405-549](), [crates/tensorzero-core/src/variant/dicl.rs:551-606](), [crates/tensorzero-core/src/variant/dicl.rs:644-696]()

## Implementation Details

### Embedding Retrieval
The system serializes the entire `LazyResolvedInput` (including all previous messages in the session) to a JSON string before sending it to the embedding model [crates/tensorzero-core/src/variant/dicl.rs:551-606](). This ensures that the retrieval is context-aware.

### Similarity Search
The similarity search is performed using `cosineDistance` in ClickHouse [crates/tensorzero-core/src/variant/dicl.rs:405-549](). 
- It queries the `ChatInference` or `JsonInference` table depending on the function type [crates/tensorzero-core/src/variant/dicl.rs:417-435]().
- If `max_distance` is set, examples exceeding this threshold are discarded [crates/tensorzero-core/src/variant/dicl.rs:498-500]().
- The system retrieves `k * 2` candidates initially to account for filtering, then returns the top `k` [crates/tensorzero-core/src/variant/dicl.rs:444-448]().

### Prompt Augmentation
Retrieved examples are "flattened" and prepended to the current conversation history [crates/tensorzero-core/src/variant/dicl.rs:644-696]().
- The system prompt remains at the top.
- Example pairs (User/Assistant) follow.
- The current user query is placed last.

### Limitations
- **Batch Inference**: DICL does not support batch inference because each request requires a unique database lookup and embedding step [crates/tensorzero-core/src/variant/dicl.rs:134-143]().
- **Latency**: DICL adds two sequential steps before the final LLM call (Embedding + DB Retrieval), which increases overall latency.

Sources: [crates/tensorzero-core/src/variant/dicl.rs:134-143](), [crates/tensorzero-core/src/variant/dicl.rs:405-549](), [crates/tensorzero-core/src/variant/dicl.rs:644-696]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui/app/components/feedback/FeedbackValue.tsx](ui/app/components/feedback/FeedbackValue.tsx)
- [ui/app/components/feedback/FeedbackValueItem.tsx](ui/app/components/feedback/FeedbackValueItem.tsx)
- [ui/app/components/icons/Icons.tsx](ui/app/components/icons/Icons.tsx)
- [ui/app/components/layout/ActionBar.tsx](ui/app/components/layout/ActionBar.tsx)
- [ui/app/components/layout/BasicInfoLayout.tsx](ui/app/components/layout/BasicInfoLayout.tsx)
- [ui/app/components/layout/ContentLayout.tsx](ui/app/components/layout/ContentLayout.tsx)
- [ui/app/components/layout/TensorZeroStatusIndicator.tsx](ui/app/components/layout/TensorZeroStatusIndicator.tsx)
- [ui/app/components/layout/app.sidebar.tsx](ui/app/components/layout/app.sidebar.tsx)
- [ui/app/components/ui/breadcrumb.tsx](ui/app/components/ui/breadcrumb.tsx)
- [ui/app/components/ui/checkbox.tsx](ui/app/components/ui/checkbox.tsx)
- [ui/app/components/ui/error/ErrorAppShell.tsx](ui/app/components/ui/error/ErrorAppShell.tsx)
- [ui/app/components/ui/error/ErrorContent.tsx](ui/app/components/ui/error/ErrorContent.tsx)
- [ui/app/components/ui/error/ErrorContentPrimitives.tsx](ui/app/components/ui/error/ErrorContentPrimitives.tsx)
- [ui/app/components/ui/error/ErrorDialog.stories.tsx](ui/app/components/ui/error/ErrorDialog.stories.tsx)
- [ui/app/components/ui/sidebar.tsx](ui/app/components/ui/sidebar.tsx)
- [ui/app/components/ui/tooltip.tsx](ui/app/components/ui/tooltip.tsx)
- [ui/app/providers/app-providers.tsx](ui/app/providers/app-providers.tsx)
- [ui/app/root.tsx](ui/app/root.tsx)
- [ui/app/routes.ts](ui/app/routes.ts)
- [ui/app/routes/api/curated_inferences/count.route.ts](ui/app/routes/api/curated_inferences/count.route.ts)
- [ui/app/routes/api/tensorzero/status.ts](ui/app/routes/api/tensorzero/status.ts)
- [ui/app/routes/autopilot/layout.tsx](ui/app/routes/autopilot/layout.tsx)
- [ui/app/routes/index.tsx](ui/app/routes/index.tsx)
- [ui/app/routes/observability/inferences/$inference_id/BasicInfo.tsx](ui/app/routes/observability/inferences/$inference_id/BasicInfo.tsx)
- [ui/app/tailwind.css](ui/app/tailwind.css)
- [ui/app/utils/api-key-override.server.test.ts](ui/app/utils/api-key-override.server.test.ts)
- [ui/app/utils/api-key-override.server.ts](ui/app/utils/api-key-override.server.ts)
- [ui/app/utils/get-tensorzero-client.server.ts](ui/app/utils/get-tensorzero-client.server.ts)
- [ui/app/utils/icon.tsx](ui/app/utils/icon.tsx)
- [ui/app/utils/tensorzero/errors.test.ts](ui/app/utils/tensorzero/errors.test.ts)
- [ui/app/utils/tensorzero/errors.ts](ui/app/utils/tensorzero/errors.ts)
- [ui/e2e_tests/error-boundaries.spec.ts](ui/e2e_tests/error-boundaries.spec.ts)

</details>



The TensorZero User Interface is a React-based web application that provides visualization, monitoring, and management capabilities for the TensorZero Gateway. It enables users to explore inference results, manage evaluations, curate datasets, and monitor model performance through an interactive dashboard.

For information about the Gateway API endpoints that power the UI, see [Gateway Service](#3). For details on the underlying data storage, see [Data Management](#8).

## Purpose and Scope

The UI serves as the primary visual interface for:
- **Observability**: Viewing and analyzing inference requests, model usage, and latency metrics.
- **Evaluation Management**: Running evaluations, viewing results, and providing human feedback.
- **Dataset Curation**: Creating, editing, and managing training datasets.
- **Configuration & Autopilot**: Live editing of `tensorzero.toml` and interacting with the Autopilot autonomous agent.

This document covers the UI application architecture, routing structure, key components, and integration with the Gateway's internal API endpoints.

## Architecture Overview

The UI is a React application (using React Router 7) that communicates with the TensorZero Gateway. It leverages `tensorzero-node` bindings for certain server-side operations and uses a custom `TensorZeroClient` for API interactions.

### Code-to-System Mapping: Client Layer

```mermaid
graph TB
    subgraph "Browser / Frontend"
        UI_Comp["React Components<br/>(ui/app/components/*)"]
        Routes["Route Handlers<br/>(ui/app/routes/*)"]
    end

    subgraph "Data Access Layer"
        TZ_Client["getTensorZeroClient()<br/>[ui/app/utils/tensorzero.server.ts]"]
        Node_Bindings["tensorzero-node<br/>[crates/tensorzero-node]"]
    end

    subgraph "External Services"
        Gateway["TensorZero Gateway API<br/>(:4000)"]
        ClickHouse["ClickHouse DB<br/>(Observability)"]
    end

    UI_Comp --> Routes
    Routes --> TZ_Client
    TZ_Client --> Gateway
    Routes --> Node_Bindings
    Node_Bindings --> ClickHouse
```

**Sources**: [ui/app/utils/tensorzero.server.ts:1-10](), [ui/app/root.tsx:17-40](), [ui/app/routes/index.tsx:129-145]()

## Technology Stack

- **Framework**: React 19 with React Router 7. [ui/package.json:1-30]()
- **Styling**: Tailwind CSS 4 for utility-first styling and theme configuration. [ui/app/tailwind.css:1-188]()
- **State & Data**: Zod for schema validation, React Query for data fetching. [ui/app/utils/tensorzero/errors.ts:3-45](), [ui/app/providers/app-providers.tsx:35-40]()
- **Build System**: Multi-stage Docker build process. [ui/Dockerfile:1-111]()
- **Icons**: Custom SVG wrappers and Lucide React. [ui/app/components/icons/Icons.tsx:1-85]()

## Application Structure and Routing

The UI follows a file-based routing convention managed by `ui/app/routes.ts`.

### Code-to-System Mapping: Route Architecture

```mermaid
graph TD
    Root["index.tsx<br/>(Dashboard)"]
    
    subgraph "Observability"
        Inferences["observability/inferences/$inference_id<br/>[ui/app/routes/observability/inferences/$inference_id/route.tsx]"]
        Functions["observability/functions/$function_name<br/>[ui/app/routes/observability/functions/$function_name/route.tsx]"]
        Episodes["observability/episodes/$episode_id<br/>[ui/app/routes/observability/episodes/$episode_id/route.tsx]"]
    end

    subgraph "Resources"
        Datasets["datasets/$dataset_name<br/>[ui/app/routes/datasets/$dataset_name/route.tsx]"]
        Config["config<br/>[ui/app/routes/config/route.tsx]"]
        Autopilot["autopilot/sessions/$session_id<br/>[ui/app/routes/autopilot/sessions/$session_id/route.tsx]"]
    end

    Root --> Inferences
    Root --> Functions
    Root --> Datasets
    Root --> Config
    Root --> Autopilot
```

**Sources**: [ui/app/routes.ts:8-205](), [ui/app/components/layout/app.sidebar.tsx:51-122]()

### Key Child Pages

- **[UI Application Structure](#11.1)**: Documents the React Router architecture, the `tensorzero-node` bindings, and the Docker multi-stage build process.
- **[Dashboard and Navigation](#11.2)**: Describes the navigation layout, environment variable configuration, and the primary `AppSidebar`.
- **[Observability Views](#11.3)**: Focuses on inference details, model usage, and feedback visualization.
- **[Evaluation and Dataset Views](#11.4)**: Documents the interfaces for managing datasets, creating datapoints, and launching evaluation runs.
- **[Config Editor and Autopilot UI](#11.5)**: Details the in-browser TOML editor and the Autopilot agent interaction interface.

## Error Handling and Infrastructure Monitoring

The UI includes robust error boundaries and infrastructure monitoring to detect issues with the Gateway or ClickHouse.

- **InfraErrorType**: Categorizes failures like `GATEWAY_UNAVAILABLE` or `CLICKHOUSE_UNAVAILABLE`. [ui/app/utils/tensorzero/errors.ts:15-21]()
- **TensorZeroStatusIndicator**: A sidebar component that monitors Gateway connectivity and version parity between the UI and server. [ui/app/components/layout/TensorZeroStatusIndicator.tsx:12-41]()
- **ErrorDialog**: A global modal that displays infrastructure errors while allowing limited UI interaction. [ui/app/root.tsx:200-209]()

**Sources**: [ui/app/utils/tensorzero/errors.ts:109-170](), [ui/app/components/layout/TensorZeroStatusIndicator.tsx:28-41]()

## Key Layout Components

- **AppSidebar**: The primary navigation component, providing access to Observability, Evaluations, Optimization, and Resources. [ui/app/components/layout/app.sidebar.tsx:124-210]()
- **ContentLayout**: Manages the main viewport, including dynamic page titles based on breadcrumbs. [ui/app/components/layout/ContentLayout.tsx:3-19]()
- **BasicInfo**: A standardized component for displaying metadata for inferences, episodes, and functions. [ui/app/routes/observability/inferences/$inference_id/BasicInfo.tsx:69-181]()

**Sources**: [ui/app/components/layout/app.sidebar.tsx:51-122](), [ui/app/components/layout/ContentLayout.tsx:3-9]()

---

# Page: UI Application Structure

# UI Application Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/deployment/tensorzero-gateway.mdx](docs/deployment/tensorzero-gateway.mdx)
- [docs/deployment/tensorzero-ui.mdx](docs/deployment/tensorzero-ui.mdx)
- [examples/integrations/openai-codex/README.md](examples/integrations/openai-codex/README.md)
- [ui/.env.example](ui/.env.example)
- [ui/Dockerfile](ui/Dockerfile)
- [ui/README.md](ui/README.md)
- [ui/app/components/feedback/FeedbackValue.tsx](ui/app/components/feedback/FeedbackValue.tsx)
- [ui/app/components/feedback/FeedbackValueItem.tsx](ui/app/components/feedback/FeedbackValueItem.tsx)
- [ui/app/components/icons/Icons.tsx](ui/app/components/icons/Icons.tsx)
- [ui/app/components/layout/ContentLayout.tsx](ui/app/components/layout/ContentLayout.tsx)
- [ui/app/components/layout/app.sidebar.tsx](ui/app/components/layout/app.sidebar.tsx)
- [ui/app/components/ui/breadcrumb.tsx](ui/app/components/ui/breadcrumb.tsx)
- [ui/app/components/ui/checkbox.tsx](ui/app/components/ui/checkbox.tsx)
- [ui/app/components/ui/sidebar.tsx](ui/app/components/ui/sidebar.tsx)
- [ui/app/components/ui/tooltip.tsx](ui/app/components/ui/tooltip.tsx)
- [ui/app/routes.ts](ui/app/routes.ts)
- [ui/app/routes/index.tsx](ui/app/routes/index.tsx)
- [ui/app/routes/observability/inferences/$inference_id/BasicInfo.tsx](ui/app/routes/observability/inferences/$inference_id/BasicInfo.tsx)
- [ui/app/tailwind.css](ui/app/tailwind.css)
- [ui/app/utils/icon.tsx](ui/app/utils/icon.tsx)
- [ui/entrypoint.sh](ui/entrypoint.sh)
- [ui/fixtures/.env.example](ui/fixtures/.env.example)
- [ui/fixtures/Dockerfile.unit](ui/fixtures/Dockerfile.unit)

</details>



This document covers the React-based web application that provides TensorZero's user interface for observability, optimization, and system management. The UI serves as the primary dashboard for monitoring inferences, managing datasets, collecting feedback, and running evaluations.

## Technology Stack and Dependencies

The TensorZero UI is a modern React application built with TypeScript and React Router 7 for full-stack capabilities. The application uses React 19 as its foundation and leverages several key technologies for development and runtime.

### Core Framework Dependencies

| Technology | Version | Purpose |
|------------|---------|---------|
| React | 19.2.4 | UI framework |
| React Router | 7.13.1 | Full-stack routing and SSR |
| TypeScript | 5.9.3 | Type safety |
| TailwindCSS | 4.2.1 | Styling framework [ui/app/tailwind.css:1-188]() |
| Vite | 7.3.2 | Build tool and dev server |

### UI Component Libraries

The application uses multiple component libraries for accessible, composable UI primitives:

**Ariakit** (`@ariakit/react`)
- Accessible headless components with full keyboard navigation.
- Used for dropdowns, comboboxes, and complex interactive patterns.

**Radix UI**
- Additional accessible UI primitives like Switch and DropdownMenu.
- Integrated with TailwindCSS for styling [ui/app/tailwind.css:169-187]().

**Supporting Libraries**
- `lucide-react` - Icon library used throughout the sidebar and navigation [ui/app/components/layout/app.sidebar.tsx:16-118]().
- `class-variance-authority` - Component variant management.
- `recharts` - Data visualization and charting.
- `codemirror` - Code editor for JSON, Markdown, and Jinja2 templates.

Sources: [ui/app/tailwind.css:1-188](), [ui/app/components/layout/app.sidebar.tsx:1-122]()

## Docker Build Process

The UI is built using a sophisticated multi-stage Dockerfile that handles both the React application and the underlying Rust-based Node.js bindings (`tensorzero-node`).

### Multi-Stage Build Pipeline

```mermaid
graph TD
    subgraph "Stage: base"
        Base["node:24.13.0-trixie-slim<br/>pnpm install"]
    end

    subgraph "Stage: tensorzero-node-build-env"
        RustEnv["rust:1.94.0<br/>Node.js 24 installed"]
        BuildBindings["pnpm run build<br/>(NAPI-RS bindings)"]
    end

    subgraph "Stage: build-env"
        CopyDeps["Copy node_modules"]
        CopyBindings["Copy .node files from Rust stage"]
        ViteBuild["pnpm run build<br/>(Vite + React Router)"]
    end

    subgraph "Stage: ui (Final)"
        FinalBase["node:24.13.0-trixie-slim"]
        CopyAssets["Copy /app/ui/build"]
        CopyRuntimeBindings["Copy index.cjs + .node"]
        Entrypoint["entrypoint.sh"]
    end

    Base --> RustEnv
    RustEnv --> BuildBindings
    Base --> build-env
    BuildBindings --> build-env
    build-env --> FinalBase
    FinalBase --> CopyAssets
    FinalBase --> CopyRuntimeBindings
```

The final image exposes port 4000 [ui/Dockerfile:104]() and uses an entrypoint script that launches the application via `react-router-serve` [ui/entrypoint.sh:29](). The build process utilizes `pnpm` with frozen lockfiles to ensure reproducible builds [ui/Dockerfile:20-32]().

Sources: [ui/Dockerfile:1-113](), [ui/entrypoint.sh:1-30]()

## React Router Architecture

The UI uses React Router 7's full-stack capabilities, combining server-side rendering (SSR) with client-side navigation. The architecture follows a file-system based routing pattern defined in `ui/app/routes.ts`.

### Route Entity Mapping

```mermaid
graph TB
    subgraph "Natural Language Space"
        Dashboard["Dashboard Overview"]
        Observability["Observability Suite"]
        Eval["Evaluations Framework"]
        Config["Configuration Editor"]
    end

    subgraph "Code Entity Space"
        IndexRoute["routes/index.tsx<br/>Loader: httpClient.listFunctionsWithInferenceCount()"]
        InferenceRoute["routes/observability/inferences/route.tsx"]
        EpisodeRoute["routes/observability/episodes/route.tsx"]
        WorkflowEval["routes/workflow-evaluations/route.tsx"]
        ConfigRoute["routes/config/route.tsx"]
        AppSidebar["AppSidebar.tsx<br/>Navigation definitions"]
    end

    Dashboard -.-> IndexRoute
    Observability -.-> InferenceRoute
    Observability -.-> EpisodeRoute
    Eval -.-> WorkflowEval
    Config -.-> ConfigRoute
    AppSidebar --> IndexRoute
    AppSidebar --> InferenceRoute
```

### Route Structure
Routes are categorized into functional areas [ui/app/routes.ts:1-205]():
- **Observability**: Inferences, Episodes, Functions, and Models [ui/app/routes.ts:158-189]().
- **Evaluations**: Inference and Workflow evaluations [ui/app/routes.ts:128-142]().
- **Optimization**: Supervised Fine-Tuning [ui/app/routes.ts:192-195]().
- **Resources**: Playground, Datasets, and API Keys [ui/app/routes.ts:109-125](), [ui/app/routes.ts:155](), [ui/app/routes.ts:198]().
- **Autopilot**: Durable workflow execution and session management [ui/app/routes.ts:145-152]().

Sources: [ui/app/routes.ts:1-206](), [ui/app/routes/index.tsx:208-223](), [ui/app/components/layout/app.sidebar.tsx:51-122]()

## Integration with tensorzero-node

The UI application integrates with the TensorZero core logic through `@tensorzero/tensorzero-node`, which provides NAPI-RS bindings to the Rust implementation.

### Data Fetching and SSR
The `loader` functions in the UI's server-side code call into the `tensorzero-node` client (obtained via `getTensorZeroClient()`) to fetch observability data and configuration [ui/app/routes/index.tsx:130]().

| Page / Route | Key Binding Call | Purpose |
|--------------|-------------------|---------|
| Overview | `httpClient.listFunctionsWithInferenceCount()` | Aggregate inference metrics [ui/app/routes/index.tsx:132]() |
| Overview | `httpClient.queryEpisodeTableBounds()` | Episode metadata [ui/app/routes/index.tsx:133]() |
| Overview | `httpClient.countDistinctModelsUsed()` | Model usage stats [ui/app/routes/index.tsx:142]() |
| Inferences | `getTotalInferenceUsage(modelInferences)` | Calculate token usage and cost [ui/app/routes/observability/inferences/$inference_id/BasicInfo.tsx:75]() |

### Basic Information Display
The UI utilizes components like `BasicInfo` to render metadata fetched from ClickHouse and Postgres. For example, the `BasicInfo` component displays function names, variant names, episode IDs, and token usage (input, output, and cost) [ui/app/routes/observability/inferences/$inference_id/BasicInfo.tsx:88-179]().

Sources: [ui/app/routes/index.tsx:129-206](), [ui/app/routes/observability/inferences/$inference_id/BasicInfo.tsx:69-181]()

## Development and Build Scripts

The application uses `pnpm` workspaces to manage dependencies across the UI and the Node.js bindings.

| Script | Command | Purpose |
|--------|---------|---------|
| `ui:dev` | `pnpm --filter=tensorzero-ui dev` | Runs the UI in development mode. |
| `ui:test` | `pnpm --filter=tensorzero-ui test` | Runs unit tests via Vitest. |
| `build-bindings` | `pnpm --filter=@tensorzero/tensorzero-node build` | Builds the NAPI-RS bindings [ui/Dockerfile:49](). |
| `format` | `pnpm --filter=tensorzero-ui run format` | Formats UI code using `oxfmt` [.pre-commit-config.yaml:57](). |
| `typecheck` | `pnpm --filter=tensorzero-ui run typecheck` | Validates TypeScript types [.pre-commit-config.yaml:140](). |

Sources: [ui/Dockerfile:49-69](), [.pre-commit-config.yaml:55-167](), [CONTRIBUTING.md:192-205]()

---

# Page: Dashboard and Navigation

# Dashboard and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui/app/components/feedback/FeedbackValue.tsx](ui/app/components/feedback/FeedbackValue.tsx)
- [ui/app/components/feedback/FeedbackValueItem.tsx](ui/app/components/feedback/FeedbackValueItem.tsx)
- [ui/app/components/icons/Icons.tsx](ui/app/components/icons/Icons.tsx)
- [ui/app/components/layout/ActionBar.tsx](ui/app/components/layout/ActionBar.tsx)
- [ui/app/components/layout/BasicInfoLayout.tsx](ui/app/components/layout/BasicInfoLayout.tsx)
- [ui/app/components/layout/ContentLayout.tsx](ui/app/components/layout/ContentLayout.tsx)
- [ui/app/components/layout/TensorZeroStatusIndicator.tsx](ui/app/components/layout/TensorZeroStatusIndicator.tsx)
- [ui/app/components/layout/app.sidebar.tsx](ui/app/components/layout/app.sidebar.tsx)
- [ui/app/components/ui/breadcrumb.tsx](ui/app/components/ui/breadcrumb.tsx)
- [ui/app/components/ui/checkbox.tsx](ui/app/components/ui/checkbox.tsx)
- [ui/app/components/ui/error/ErrorAppShell.tsx](ui/app/components/ui/error/ErrorAppShell.tsx)
- [ui/app/components/ui/error/ErrorContent.tsx](ui/app/components/ui/error/ErrorContent.tsx)
- [ui/app/components/ui/error/ErrorContentPrimitives.tsx](ui/app/components/ui/error/ErrorContentPrimitives.tsx)
- [ui/app/components/ui/error/ErrorDialog.stories.tsx](ui/app/components/ui/error/ErrorDialog.stories.tsx)
- [ui/app/components/ui/sidebar.tsx](ui/app/components/ui/sidebar.tsx)
- [ui/app/components/ui/tooltip.tsx](ui/app/components/ui/tooltip.tsx)
- [ui/app/providers/app-providers.tsx](ui/app/providers/app-providers.tsx)
- [ui/app/root.tsx](ui/app/root.tsx)
- [ui/app/routes.ts](ui/app/routes.ts)
- [ui/app/routes/api/curated_inferences/count.route.ts](ui/app/routes/api/curated_inferences/count.route.ts)
- [ui/app/routes/api/tensorzero/status.ts](ui/app/routes/api/tensorzero/status.ts)
- [ui/app/routes/autopilot/layout.tsx](ui/app/routes/autopilot/layout.tsx)
- [ui/app/routes/index.tsx](ui/app/routes/index.tsx)
- [ui/app/routes/observability/inferences/$inference_id/BasicInfo.tsx](ui/app/routes/observability/inferences/$inference_id/BasicInfo.tsx)
- [ui/app/tailwind.css](ui/app/tailwind.css)
- [ui/app/utils/api-key-override.server.test.ts](ui/app/utils/api-key-override.server.test.ts)
- [ui/app/utils/api-key-override.server.ts](ui/app/utils/api-key-override.server.ts)
- [ui/app/utils/env.server.ts](ui/app/utils/env.server.ts)
- [ui/app/utils/get-autopilot-client.server.ts](ui/app/utils/get-autopilot-client.server.ts)
- [ui/app/utils/get-tensorzero-client.server.ts](ui/app/utils/get-tensorzero-client.server.ts)
- [ui/app/utils/icon.tsx](ui/app/utils/icon.tsx)
- [ui/app/utils/supervised_fine_tuning/client.ts](ui/app/utils/supervised_fine_tuning/client.ts)
- [ui/app/utils/tensorzero/autopilot-client.ts](ui/app/utils/tensorzero/autopilot-client.ts)
- [ui/app/utils/tensorzero/errors.test.ts](ui/app/utils/tensorzero/errors.test.ts)
- [ui/app/utils/tensorzero/errors.ts](ui/app/utils/tensorzero/errors.ts)
- [ui/e2e_tests/error-boundaries.spec.ts](ui/e2e_tests/error-boundaries.spec.ts)

</details>



## Purpose and Scope

This document covers the TensorZero UI's client-side API wrappers (`TensorZeroClient` and `AutopilotClient`), the internal HTTP endpoints they communicate with, and how navigation is organized around different functional areas. The UI is a React application built with React Router v7 that communicates with the Gateway's internal HTTP API and manages environment configuration for deployment.

## TensorZeroClient Class

The `TensorZeroClient` class in [ui/app/utils/tensorzero/tensorzero.ts:142-142]() (extending `BaseTensorZeroClient`) serves as the primary interface between the UI and the Gateway. It provides type-safe methods for inference, feedback, dataset management, and observability.

### TensorZeroClient Method Categories

```mermaid
graph TB
    TensorZeroClient["TensorZeroClient<br/>(ui/app/utils/tensorzero/tensorzero.ts)"]
    
    subgraph "Inference & Feedback"
        inference["inference()"]
        feedback["feedback()"]
        getFeedbackByTargetId["getFeedbackByTargetId()"]
        getDemonstrationFeedback["getDemonstrationFeedback()"]
    end
    
    subgraph "Dataset Management"
        listDatasets["listDatasets()"]
        getDatapoints["getDatapoints()"]
        createDatapoints["createDatapoints()"]
        updateDatapoints["updateDatapoints()"]
        deleteDatapoints["deleteDatapoints()"]
        cloneDatapoints["cloneDatapoints()"]
    end
    
    subgraph "Observability & Analytics"
        getInferences["getInferences()"]
        countInferences["countInferences()"]
        getModelUsage["getModelUsage()"]
        getModelLatency["getModelLatency()"]
        getVariantUsage["getVariantUsage()"]
        getVariantPerformances["getVariantPerformances()"]
    end
    
    subgraph "Optimization & Evaluation"
        launchOptimization["experimentalLaunchOptimizationWorkflow()"]
        pollOptimization["experimentalPollOptimization()"]
        runEvaluation["runEvaluation()"]
        getEvaluationResults["getEvaluationResults()"]
    end
    
    TensorZeroClient --> inference
    TensorZeroClient --> feedback
    TensorZeroClient --> listDatasets
    TensorZeroClient --> getInferences
    TensorZeroClient --> launchOptimization
```

**Sources:** [ui/app/utils/tensorzero/tensorzero.ts:142-1593]()

### AutopilotClient

The UI also utilizes an `AutopilotClient` in [ui/app/utils/tensorzero/autopilot-client.ts:24-24]() for managing autonomous agent sessions. This client handles session listing, event streaming via Server-Sent Events (SSE), and tool call authorizations.

| Method | Endpoint | Description |
|--------|----------|-------------|
| `listAutopilotSessions` | `/internal/autopilot/v1/sessions` | Retrieves a paginated list of agent sessions. |
| `streamAutopilotEvents` | `/internal/autopilot/v1/sessions/:id/events/stream` | Opens an SSE connection for real-time event updates. |
| `approveAllToolCalls` | `/internal/autopilot/v1/sessions/:id/actions/approve_all` | Atomically approves pending tool calls. |

**Sources:** [ui/app/utils/tensorzero/autopilot-client.ts:42-198]()

## Environment Variable Configuration

The UI application behavior is controlled via environment variables managed in [ui/app/utils/env.server.ts](). These are accessed on the server-side to configure the client and gateway interactions.

| Variable | Purpose | Code Reference |
|----------|---------|----------------|
| `TENSORZERO_GATEWAY_URL` | The base URL for the TensorZero Gateway service. | [ui/app/utils/env.server.ts:41-41]() |
| `TENSORZERO_API_KEY` | API key used for authenticating UI requests to the gateway. | [ui/app/utils/env.server.ts:89-89]() |
| `TENSORZERO_UI_READ_ONLY` | If set to "1", disables destructive actions (write operations) in the UI. | [ui/app/utils/env.server.ts:87-87]() |
| `TENSORZERO_POSTGRES_URL` | Optional URL for Postgres if used for specific transactional UI data. | [ui/app/utils/env.server.ts:86-86]() |
| `TENSORZERO_HEADER_*` | Prefixed variables used to inject custom headers into Autopilot requests. | [ui/app/utils/env.server.ts:73-83]() |

**Sources:** [ui/app/utils/env.server.ts:16-97]()

## Navigation Structure

The UI uses a sidebar-based navigation system defined in [ui/app/components/layout/app.sidebar.tsx](). It organizes functionality into four main logical sections.

### Sidebar Organization

```mermaid
graph TD
    Sidebar["AppSidebar<br/>(ui/app/components/layout/app.sidebar.tsx)"]
    
    subgraph "Observability"
        Inferences["Inferences (/observability/inferences)"]
        Episodes["Episodes (/observability/episodes)"]
        Functions["Functions (/observability/functions)"]
        Models["Models (/observability/models)"]
    end
    
    subgraph "Evaluations"
        InfEval["Inference Evaluations (/evaluations)"]
        WorkEval["Workflow Evaluations (/workflow-evaluations)"]
    end
    
    subgraph "Optimization"
        SFT["Supervised Fine-Tuning (/optimization/supervised-fine-tuning)"]
    end
    
    subgraph "Resources"
        Playground["Playground (/playground)"]
        Datasets["Datasets (/datasets)"]
        APIKeys["API Keys (/api-keys)"]
    end
    
    Sidebar --> Observability
    Sidebar --> Evaluations
    Sidebar --> Optimization
    Sidebar --> Resources
```

**Sources:** [ui/app/components/layout/app.sidebar.tsx:51-122]()

### Route Hierarchy

The main application routes are defined in [ui/app/routes.ts](). The UI uses nested layouts to maintain context while navigating deep into specific entities like inferences or datapoints.

- **Index (`/`)**: High-level overview dashboard showing summary statistics for inferences, functions, and datasets [ui/app/routes/index.tsx:129-206]().
- **Functions Detail (`/observability/functions/:function_name`)**: Displays throughput, variant usage, metrics, and schema for a specific function [ui/app/routes.ts:162-171]().
- **Inference Detail (`/observability/inferences/:inference_id`)**: Deep dive into a single inference, showing input/output, model parameters, and associated feedback [ui/app/routes/observability/inferences/$inference_id/route.tsx:66-114]().
- **Episode Detail (`/observability/episodes/:episode_id`)**: Groups multiple inferences together that share a common `episode_id` [ui/app/routes.ts:180-186]().

**Sources:** [ui/app/routes.ts:1-205]()

## Infrastructure Error Handling

The UI implements a robust error handling system in [ui/app/utils/tensorzero/errors.ts]() to manage gateway connectivity and authentication issues.

- **InfraErrorType**: Categorizes errors like `GatewayUnavailable`, `GatewayAuthFailed`, and `ClickHouseUnavailable` [ui/app/utils/tensorzero/errors.ts:15-21]().
- **Graceful Degradation**: The root loader in [ui/app/root.tsx:92-159]() catches infrastructure errors and returns a fallback state with an `infraError` object, allowing the UI to render a dismissible `ErrorDialog` [ui/app/root.tsx:200-209]().

**Sources:** [ui/app/utils/tensorzero/errors.ts:15-192](), [ui/app/root.tsx:92-209]()

## Integration with TensorZero Services

The UI serves as a management layer for several backend systems, bridging user actions to specific code entities.

### Optimization Workflow Launch

When a user launches a Supervised Fine-Tuning (SFT) job from the UI, the data flow involves the `launch_sft_job` utility.

```mermaid
graph LR
    UI_Form["SFT Form<br/>(Optimization View)"]
    Launch_Fn["launch_sft_job()<br/>(ui/app/utils/supervised_fine_tuning/client.ts)"]
    TZ_Client["TensorZeroClient"]
    Gateway_API["/internal/optimization/launch"]
    
    UI_Form -->|SFTFormValues| Launch_Fn
    Launch_Fn -->|UninitializedOptimizerInfo| TZ_Client
    TZ_Client -->|experimentalLaunchOptimizationWorkflow| Gateway_API
```

**Sources:** [ui/app/utils/supervised_fine_tuning/client.ts:23-107]()

### Data Entity Resolution

The UI frequently needs to resolve UUIDs to their respective types (e.g., determining if a UUID refers to an inference or a feedback record) to provide the correct navigation link. This is handled by the `resolveUuid` method in `TensorZeroClient` which calls the `/internal/resolve_uuid/:uuid` endpoint.

**Sources:** [ui/app/utils/tensorzero/tensorzero.ts:1146-1153](), [ui/app/routes.ts:45-48]()

---

# Page: Observability Views

# Observability Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui/app/components/experimentation/PieChart.tsx](ui/app/components/experimentation/PieChart.tsx)
- [ui/app/components/function/variant/FeedbackCountsTimeseries.tsx](ui/app/components/function/variant/FeedbackCountsTimeseries.tsx)
- [ui/app/components/function/variant/FeedbackMeansTimeseries.tsx](ui/app/components/function/variant/FeedbackMeansTimeseries.tsx)
- [ui/app/components/function/variant/FeedbackSamplesTimeseries.tsx](ui/app/components/function/variant/FeedbackSamplesTimeseries.tsx)
- [ui/app/components/function/variant/VariantPerformance.tsx](ui/app/components/function/variant/VariantPerformance.tsx)
- [ui/app/components/function/variant/VariantThroughput.tsx](ui/app/components/function/variant/VariantThroughput.tsx)
- [ui/app/components/inference/VariantResponseModal.tsx](ui/app/components/inference/VariantResponseModal.tsx)
- [ui/app/components/model/ModelLatency.tsx](ui/app/components/model/ModelLatency.tsx)
- [ui/app/components/model/ModelUsage.tsx](ui/app/components/model/ModelUsage.tsx)
- [ui/app/components/ui/chart.tsx](ui/app/components/ui/chart.tsx)
- [ui/app/components/ui/tabs.tsx](ui/app/components/ui/tabs.tsx)
- [ui/app/routes/api/function/$function_name/feedback_counts.route.ts](ui/app/routes/api/function/$function_name/feedback_counts.route.ts)
- [ui/app/routes/api/inference/$inference_id/route.ts](ui/app/routes/api/inference/$inference_id/route.ts)
- [ui/app/routes/api/tensorzero/inference.ts](ui/app/routes/api/tensorzero/inference.ts)
- [ui/app/routes/api/tensorzero/inference.utils.tsx](ui/app/routes/api/tensorzero/inference.utils.tsx)
- [ui/app/routes/datasets/$dataset_name/datapoint/$id/route.tsx](ui/app/routes/datasets/$dataset_name/datapoint/$id/route.tsx)
- [ui/app/routes/observability/episodes/$episode_id/route.tsx](ui/app/routes/observability/episodes/$episode_id/route.tsx)
- [ui/app/routes/observability/functions/$function_name/FunctionExperimentation.tsx](ui/app/routes/observability/functions/$function_name/FunctionExperimentation.tsx)
- [ui/app/routes/observability/functions/$function_name/route.tsx](ui/app/routes/observability/functions/$function_name/route.tsx)
- [ui/app/routes/observability/functions/$function_name/variants/route.tsx](ui/app/routes/observability/functions/$function_name/variants/route.tsx)
- [ui/app/routes/observability/inferences/$inference_id/route.tsx](ui/app/routes/observability/inferences/$inference_id/route.tsx)
- [ui/app/routes/observability/models/route.tsx](ui/app/routes/observability/models/route.tsx)
- [ui/app/routes/playground/DatapointPlaygroundOutput.tsx](ui/app/routes/playground/DatapointPlaygroundOutput.tsx)
- [ui/app/routes/playground/route.tsx](ui/app/routes/playground/route.tsx)
- [ui/app/routes/playground/utils.ts](ui/app/routes/playground/utils.ts)
- [ui/app/utils/chart.ts](ui/app/utils/chart.ts)
- [ui/app/utils/clickhouse/common.ts](ui/app/utils/clickhouse/common.ts)
- [ui/app/utils/clickhouse/feedback.test.ts](ui/app/utils/clickhouse/feedback.test.ts)
- [ui/app/utils/clickhouse/feedback.ts](ui/app/utils/clickhouse/feedback.ts)
- [ui/app/utils/clickhouse/inference.server.ts](ui/app/utils/clickhouse/inference.server.ts)
- [ui/app/utils/clickhouse/inference.test.ts](ui/app/utils/clickhouse/inference.test.ts)
- [ui/app/utils/clickhouse/inference.ts](ui/app/utils/clickhouse/inference.ts)
- [ui/app/utils/resolve.server.test.ts](ui/app/utils/resolve.server.test.ts)
- [ui/app/utils/resolve.server.ts](ui/app/utils/resolve.server.ts)
- [ui/app/utils/tensorzero/tensorzero.ts](ui/app/utils/tensorzero/tensorzero.ts)
- [ui/e2e_tests/playground.spec.ts](ui/e2e_tests/playground.spec.ts)

</details>



This document describes the observability views provided by the TensorZero UI for monitoring inference activity, model performance, and feedback. These views consume data from ClickHouse through internal API endpoints and present it in interactive visualizations.

For information about the overall UI architecture and navigation, see [UI Application Structure](). For evaluation-specific features like running evaluations and managing datasets, see [Evaluation and Dataset Views]().

## Overview

The observability views provide visibility into:
- **Inference Activity**: Listing and detailed views of individual inferences with inputs, outputs, and metadata.
- **Model Performance**: Usage timeseries and latency distributions across models.
- **Function Metrics**: Throughput by variant, feedback statistics, and sampling probabilities.
- **Feedback Analysis**: Tracking metrics and qualitative feedback associated with inferences or episodes.

All observability data flows from ClickHouse through the Gateway's internal API endpoints to the React UI components via the `TensorZeroClient`.

**Sources:** [ui/app/utils/clickhouse/inference.ts:80-123](), [ui/app/utils/clickhouse/inference.server.ts:1-86](), [ui/app/utils/tensorzero/tensorzero.ts:139-210]()

## Data Flow Architecture

```mermaid
graph TB
    subgraph "React UI Layer"
        InferencePage["Inference Detail View<br/>(route.tsx)"]
        EpisodePage["Episode View<br/>(route.tsx)"]
        ModelCharts["Model Charts<br/>(ModelUsage.tsx, ModelLatency.tsx)"]
    end
    
    subgraph "Client Layer"
        TensorZeroClient["TensorZeroClient<br/>(tensorzero.ts)"]
        ServerLoader["Route Loaders<br/>(inference-data.server.ts)"]
    end
    
    subgraph "Gateway Internal Endpoints"
        InferenceEP["/internal/inferences<br/>/v1/inferences"]
        ModelEP["/internal/models/usage<br/>/internal/models/latency"]
        FunctionEP["/internal/functions/inference_counts<br/>/internal/functions/metrics"]
        FeedbackEP["/internal/feedback/:target_id"]
    end
    
    subgraph "ClickHouse Storage"
        ChatInference["ChatInference Table"]
        JsonInference["JsonInference Table"]
        ModelInference["ModelInference Table"]
        Feedback["Feedback Tables"]
    end
    
    InferencePage --> ServerLoader
    EpisodePage --> ServerLoader
    ServerLoader --> TensorZeroClient
    ModelCharts --> TensorZeroClient
    
    TensorZeroClient --> InferenceEP
    TensorZeroClient --> ModelEP
    TensorZeroClient --> FunctionEP
    TensorZeroClient --> FeedbackEP
    
    InferenceEP --> ChatInference
    InferenceEP --> JsonInference
    ModelEP --> ModelInference
    FunctionEP --> ChatInference
    FeedbackEP --> Feedback
```

**Data Flow for Observability Views**

The UI components fetch data during the SSR phase using React Router `loader` functions. These loaders use `getTensorZeroClient()` to communicate with the Gateway. The Gateway's internal endpoints query ClickHouse tables and return JSON responses that are parsed using Zod schemas like `inferenceRowSchema` [ui/app/utils/clickhouse/inference.ts:114-123]() before being displayed.

**Sources:** [ui/app/utils/tensorzero.server.ts:33-35](), [ui/app/routes/observability/inferences/$inference_id/route.tsx:66-114](), [ui/app/utils/clickhouse/inference.server.ts:50-63]()

## Inference Views

### Listing and Pagination

The UI uses cursor-based pagination for listing inferences, leveraging UUIDv7 properties for efficient sorting and filtering. The `listInferencesWithPagination` function implements a `limit + 1` pattern to detect if additional pages exist.

- **Cursor-based Pagination**: Uses `before` (older) and `after` (newer) UUIDv7 strings to navigate the result set [ui/app/utils/clickhouse/inference.server.ts:24-43]().
- **Filters**: Supports filtering by `function_name`, `variant_name`, and `episode_id` [ui/app/utils/clickhouse/inference.server.ts:58-60]().
- **Testing**: The pagination logic is verified in `inference.test.ts` to ensure descending order and correct boundary handling [ui/app/utils/clickhouse/inference.test.ts:33-112]().

**Sources:** [ui/app/utils/clickhouse/inference.server.ts:11-86](), [ui/app/utils/clickhouse/inference.test.ts:136-165]()

### Inference Detail and Parsing

Inferences are stored as raw strings in ClickHouse and parsed into structured formats for display using `parseInferenceOutput` [ui/app/utils/clickhouse/inference.ts:178-186]().

| Component | Schema / Logic | Description |
|-----------|----------------|-------------|
| **Chat Inferences** | `parsedChatInferenceRowSchema` | Parses `input` as `inputSchema` and `output` as `contentBlockChatOutputSchema[]` [ui/app/utils/clickhouse/inference.ts:125-139](). |
| **JSON Inferences** | `parsedJsonInferenceRowSchema` | Parses `output` against `jsonInferenceOutputSchema` and includes `output_schema` [ui/app/utils/clickhouse/inference.ts:145-159](). |
| **Tool Params** | `toolCallConfigDatabaseInsertSchema` | Displays available tools, tool choice, and parallel call settings [ui/app/utils/clickhouse/inference.ts:46-50](). |
| **Input Section** | `InputElement` | Renders chat messages, system prompts, and tool results [ui/app/routes/datasets/$dataset_name/datapoint/$id/route.tsx:107-110](). |

**Sources:** [ui/app/utils/clickhouse/inference.ts:1-174](), [ui/app/utils/clickhouse/common.ts:228-245]()

## Model Observability

### Usage and Latency Charts

The UI provides visualization components for monitoring LLM provider performance across the fleet.

- **Model Usage**: Displays timeseries of inference counts grouped by model name and time window (minute, hour, day, week) [ui/app/components/model/ModelUsage.tsx]().
- **Model Latency**: Visualizes latency quantiles (p50, p90, p95, p99) to identify performance regressions or provider slowdowns [ui/app/components/model/ModelLatency.tsx]().
- **Data Retrieval**: Loaders fetch this data via `getTensorZeroClient().getModelUsage()` and `getModelLatency()` [ui/app/utils/tensorzero/tensorzero.ts:57-58]().

**Sources:** [ui/app/routes/observability/models/route.tsx](), [ui/app/utils/tensorzero/tensorzero.ts:56-57]()

## Function and Variant Performance

The `FunctionDetailPage` [ui/app/routes/observability/functions/$function_name/route.tsx]() serves as the central hub for function-specific observability.

- **Throughput**: The `ThroughputSection` displays requests per second/minute for each variant using `fetchThroughputSectionData` [ui/app/routes/observability/functions/$function_name/route.tsx:28-29]().
- **Variant Usage**: Visualizes how requests are distributed across variants over time [ui/app/routes/observability/functions/$function_name/route.tsx:30-31]().
- **Experimentation**: Shows sampling probabilities and cumulative feedback for active experiments [ui/app/routes/observability/functions/$function_name/route.tsx:169-176]().
- **Metrics**: The `MetricsSection` allows selecting specific feedback metrics to view performance trends [ui/app/routes/observability/functions/$function_name/route.tsx:188]().

**Sources:** [ui/app/routes/observability/functions/$function_name/route.tsx:103-136](), [ui/app/routes/observability/functions/$function_name/variants/route.tsx:76-94]()

## Feedback and Episode Views

### Episode Observability

The `EpisodePage` [ui/app/routes/observability/episodes/$episode_id/route.tsx]() provides a trace-like view of all inferences within a single conversation or session.

- **Inference Timeline**: Lists all inferences in the episode with pagination [ui/app/routes/observability/episodes/$episode_id/route.tsx:117-127]().
- **Feedback Aggregation**: Displays all feedback associated with the entire episode or specific inferences within it [ui/app/routes/observability/episodes/$episode_id/route.tsx:135-159]().

### Feedback Polling and Consistency

Because ClickHouse is eventually consistent, the UI implements polling when new feedback is submitted via the `/feedback` endpoint.

```typescript
// ui/app/utils/clickhouse/feedback.ts:14-20
export async function pollForFeedbackItem(
  targetId: string,
  feedbackId: string,
  limit: number,
  maxRetries: number = 10,
  retryDelay: number = 200,
): Promise<FeedbackRow[]>
```

This ensures that after a user submits feedback, the UI "waits" for ClickHouse materialized views to catch up before refreshing the display [ui/app/routes/observability/episodes/$episode_id/route.tsx:135-145]().

**Sources:** [ui/app/utils/clickhouse/feedback.ts:14-44](), [ui/app/routes/observability/episodes/$episode_id/route.tsx:86-170]()

---

# Page: Evaluation and Dataset Views

# Evaluation and Dataset Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui/app/components/dataset/DatasetCombobox.tsx](ui/app/components/dataset/DatasetCombobox.tsx)
- [ui/app/components/evaluations/EvalRunSelector.tsx](ui/app/components/evaluations/EvalRunSelector.tsx)
- [ui/app/components/evaluations/EvaluationRunBadge.tsx](ui/app/components/evaluations/EvaluationRunBadge.tsx)
- [ui/app/components/ui/combobox/ComboboxContent.tsx](ui/app/components/ui/combobox/ComboboxContent.tsx)
- [ui/app/components/ui/table.tsx](ui/app/components/ui/table.tsx)
- [ui/app/components/utils/NumberInputWithButtons.tsx](ui/app/components/utils/NumberInputWithButtons.tsx)
- [ui/app/hooks/use-dataset-counts.ts](ui/app/hooks/use-dataset-counts.ts)
- [ui/app/routes/datasets/$dataset_name/DatasetRowTable.tsx](ui/app/routes/datasets/$dataset_name/DatasetRowTable.tsx)
- [ui/app/routes/datasets/$dataset_name/route.tsx](ui/app/routes/datasets/$dataset_name/route.tsx)
- [ui/app/routes/datasets/DatasetTable.tsx](ui/app/routes/datasets/DatasetTable.tsx)
- [ui/app/routes/datasets/route.tsx](ui/app/routes/datasets/route.tsx)
- [ui/app/routes/evaluations/AdaptiveStoppingPrecision.tsx](ui/app/routes/evaluations/AdaptiveStoppingPrecision.tsx)
- [ui/app/routes/evaluations/AdvancedParametersAccordion.tsx](ui/app/routes/evaluations/AdvancedParametersAccordion.tsx)
- [ui/app/routes/evaluations/EvaluationRunsTable.tsx](ui/app/routes/evaluations/EvaluationRunsTable.tsx)
- [ui/app/routes/evaluations/LaunchEvaluationModal.tsx](ui/app/routes/evaluations/LaunchEvaluationModal.tsx)
- [ui/app/routes/evaluations/route.tsx](ui/app/routes/evaluations/route.tsx)
- [ui/app/routes/observability/episodes/$episode_id/EpisodeInferenceTable.tsx](ui/app/routes/observability/episodes/$episode_id/EpisodeInferenceTable.tsx)
- [ui/app/routes/observability/episodes/EpisodesTable.tsx](ui/app/routes/observability/episodes/EpisodesTable.tsx)
- [ui/app/routes/observability/functions/$function_name/ExperimentationSection.tsx](ui/app/routes/observability/functions/$function_name/ExperimentationSection.tsx)
- [ui/app/routes/observability/functions/$function_name/FunctionInferenceTable.tsx](ui/app/routes/observability/functions/$function_name/FunctionInferenceTable.tsx)
- [ui/app/routes/observability/functions/$function_name/FunctionVariantTable.tsx](ui/app/routes/observability/functions/$function_name/FunctionVariantTable.tsx)
- [ui/app/routes/observability/functions/$function_name/experimentation-data.server.ts](ui/app/routes/observability/functions/$function_name/experimentation-data.server.ts)
- [ui/app/routes/observability/functions/$function_name/variants/VariantInferenceTable.tsx](ui/app/routes/observability/functions/$function_name/variants/VariantInferenceTable.tsx)
- [ui/app/routes/observability/functions/FunctionsTable.tsx](ui/app/routes/observability/functions/FunctionsTable.tsx)
- [ui/app/routes/observability/functions/route.tsx](ui/app/routes/observability/functions/route.tsx)
- [ui/app/routes/observability/inferences/InferencesTable.tsx](ui/app/routes/observability/inferences/InferencesTable.tsx)
- [ui/app/routes/optimization/supervised-fine-tuning/AdvancedParametersAccordion.tsx](ui/app/routes/optimization/supervised-fine-tuning/AdvancedParametersAccordion.tsx)
- [ui/app/utils/clickhouse/evaluations.server.ts](ui/app/utils/clickhouse/evaluations.server.ts)
- [ui/app/utils/clickhouse/evaluations.test.ts](ui/app/utils/clickhouse/evaluations.test.ts)
- [ui/app/utils/clickhouse/evaluations.ts](ui/app/utils/clickhouse/evaluations.ts)
- [ui/app/utils/evaluations.server.ts](ui/app/utils/evaluations.server.ts)
- [ui/e2e_tests/evaluations.deleted-dataset.spec.ts](ui/e2e_tests/evaluations.deleted-dataset.spec.ts)
- [ui/e2e_tests/evaluations.spec.ts](ui/e2e_tests/evaluations.spec.ts)
- [ui/e2e_tests/observability.functions.spec.ts](ui/e2e_tests/observability.functions.spec.ts)

</details>



## Purpose and Scope

This document describes the TensorZero UI components for viewing and managing evaluation results and datasets. These views enable users to inspect evaluation runs, compare variant performance across datapoints, provide human feedback, and manage training datasets.

For information about the evaluation framework and how evaluations are executed, see [Evaluation Framework](#10.1). For dataset management operations and CRUD APIs, see [Data Management](#8).

## Overview

The evaluation and dataset views provide interactive interfaces for:

- Viewing evaluation results across multiple runs and variants.
- Comparing outputs side-by-side for different variants.
- Providing human feedback on evaluation results.
- Managing datasets and datapoints, including search and filtering.
- Launching new evaluation runs using predefined evaluations or custom evaluator sets.

These views handle TensorZero's eventually consistent data model by polling for newly created feedback and evaluation results until ClickHouse's materialized views are updated.

```mermaid
graph TB
    subgraph "Route Structure"
        EvalRoute["evaluations/route.tsx"]
        EvalRunRoute["evaluations/runs.tsx"]
        DatasetRoute["datasets/route.tsx"]
        DatasetDetail["datasets/$dataset_name/route.tsx"]
    end
    
    subgraph "Data Layer"
        TZClient["TensorZeroClient<br/>tensorzero.server.ts"]
        EvalServer["evaluations.server.ts"]
        CH_Eval["clickhouse/evaluations.server.ts"]
    end
    
    subgraph "Components"
        LaunchModal["LaunchEvaluationModal.tsx"]
        DatasetTable["DatasetTable.tsx"]
        DatasetRowTable["DatasetRowTable.tsx"]
    end
    
    EvalRoute --> LaunchModal
    DatasetRoute --> DatasetTable
    DatasetDetail --> DatasetRowTable
    
    TZClient --> CH_Eval
    CH_Eval --> EvalServer
    
    style EvalRoute fill:#e1f5ff
    style DatasetRoute fill:#e1f5ff
    style DatasetDetail fill:#e1f5ff
    style CH_Eval fill:#e1ffe1
```

**Sources:** [ui/app/routes/evaluations/route.tsx](), [ui/app/routes/datasets/route.tsx](), [ui/app/routes/datasets/$dataset_name/route.tsx](), [ui/app/utils/clickhouse/evaluations.server.ts]()

## Evaluation Run Management

### Launching Evaluations

The `LaunchEvaluationModal` component provides the interface for starting new evaluation runs. It supports two launch modes:

1.  **Evaluators Mode**: Users select a function and a subset of evaluators defined for that function [ui/app/routes/evaluations/LaunchEvaluationModal.tsx:62-63]().
2.  **Evaluations (Legacy) Mode**: Users select a named evaluation defined in the `tensorzero.toml` configuration [ui/app/routes/evaluations/LaunchEvaluationModal.tsx:63-64]().

The form collects parameters such as:
- **Dataset**: The source of datapoints [ui/app/routes/evaluations/LaunchEvaluationModal.tsx:74-76]().
- **Variant**: The model variant to evaluate [ui/app/routes/evaluations/LaunchEvaluationModal.tsx:77-79]().
- **Concurrency**: Maximum simultaneous inference requests [ui/app/routes/evaluations/LaunchEvaluationModal.tsx:80-82]().
- **Inference Cache**: Settings for using or bypassing the inference cache (`on`, `off`, `read_only`, `write_only`) [ui/app/routes/evaluations/LaunchEvaluationModal.tsx:83-85]().
- **Precision Targets**: Targets for adaptive stopping [ui/app/routes/evaluations/LaunchEvaluationModal.tsx:89-91]().

**Sources:** [ui/app/routes/evaluations/LaunchEvaluationModal.tsx:50-125](), [ui/app/utils/evaluations.server.ts:181-204]()

### Evaluation Run Lifecycle

When an evaluation is launched, the `runEvaluation` function in `evaluations.server.ts` initiates the process. It uses an `AbortController` to manage the lifecycle and allows for cancellation [ui/app/utils/evaluations.server.ts:205-207]().

```mermaid
graph LR
    subgraph "UI Action"
        Submit["Action Submission<br/>evaluations/route.tsx"]
        RunEval["runEvaluation()<br/>evaluations.server.ts"]
    end

    subgraph "Execution"
        StartEvent["'start' Event<br/>Get Run ID"]
        RunningMap["runningEvaluations Map<br/>Store AbortController"]
        SSE_Stream["SSE Stream<br/>Listen for Events"]
    end

    subgraph "Termination"
        Cancel["cancelEvaluation()<br/>abort()"]
        Finish["'done' Event<br/>Clean up"]
    end

    Submit --> RunEval
    RunEval --> StartEvent
    StartEvent --> RunningMap
    RunEval --> SSE_Stream
    SSE_Stream --> Finish
    RunningMap -.-> Cancel
```

**Sources:** [ui/app/utils/evaluations.server.ts:46-47](), [ui/app/utils/evaluations.server.ts:86-97](), [ui/app/utils/evaluations.server.ts:181-204]()

## Dataset Management Views

### Dataset List View

The `DatasetListPage` [ui/app/routes/datasets/route.tsx:40]() displays a summary of all datasets. It uses `listDatasets` from the `TensorZeroClient` to fetch metadata [ui/app/routes/datasets/route.tsx:14-16]().

- **DatasetTable**: A TanStack Table implementation that supports sorting by name, count, and update time [ui/app/routes/datasets/DatasetTable.tsx:182-197]().
- **Deletion**: Datasets can be deleted via a `post` action which calls `client.deleteDataset` [ui/app/routes/datasets/route.tsx:34]().

### Dataset Detail View

The `DatasetDetailPage` [ui/app/routes/datasets/$dataset_name/route.tsx:140]() provides a deep dive into a specific dataset's datapoints.

- **Datapoint Filtering**: Supports filtering by `function_name`, text search, and advanced JSON filters via `DatapointFilterBuilder` [ui/app/routes/datasets/$dataset_name/DatasetRowTable.tsx:217-225]().
- **Pagination**: Implements server-side pagination using `limit` and `offset` parameters [ui/app/routes/datasets/$dataset_name/route.tsx:25-26]().
- **Datapoint Deletion**: Allows deleting individual datapoints within a dataset [ui/app/routes/datasets/$dataset_name/route.tsx:101-121]().

**Sources:** [ui/app/routes/datasets/$dataset_name/route.tsx:22-84](), [ui/app/routes/datasets/$dataset_name/DatasetRowTable.tsx:49-146]()

## Data Consolidation and Polling

### ClickHouse Integration

Evaluation results are stored in ClickHouse as a flat list of metric values per inference. The `consolidateEvaluationResults` function groups these into a structured format for display, where each row represents a unique combination of `datapoint_id`, `evaluation_run_id`, and `variant_name` [ui/app/utils/clickhouse/evaluations.ts:29-32]().

Because evaluation results are written to ClickHouse and processed via materialized views, there is a delay before they are visible. The UI implements polling via `pollForEvaluationResults` and `pollForEvaluations` to ensure newly generated data is available before rendering [ui/app/utils/clickhouse/evaluations.server.ts:86-126](), [ui/app/utils/clickhouse/evaluations.server.ts:141-173]().

```mermaid
graph TB
    subgraph "ClickHouse Integration"
        CH_Server["clickhouse/evaluations.server.ts"]
        GetResults["getEvaluationResults()"]
        PollResults["pollForEvaluationResults()"]
    end

    subgraph "Data Transformation"
        LoadFiles["loadFileDataForEvaluationResult()"]
        ResolveFiles["loadFileDataForInput()"]
    end

    subgraph "Database"
        CH_DB["ClickHouse<br/>EvaluationResultRow"]
    end

    CH_Server --> PollResults
    PollResults --> GetResults
    GetResults --> CH_DB
    GetResults --> LoadFiles
    LoadFiles --> ResolveFiles
```

**Sources:** [ui/app/utils/clickhouse/evaluations.server.ts:7-18](), [ui/app/utils/clickhouse/evaluations.ts:29-67]()

## Testing

Evaluation and Dataset logic is verified through:
- **Unit Tests**: Validating result parsing, consolidation, and handling of "ragged" results (where some metrics are missing for certain datapoints) [ui/app/utils/clickhouse/evaluations.test.ts:75-124]().
- **E2E Tests**: Simulating the full flow of launching a named evaluation [ui/e2e_tests/evaluations.spec.ts:11-51](), launching a custom evaluator set [ui/e2e_tests/evaluations.spec.ts:53-106](), and verifying behavior when a dataset is deleted mid-run [ui/e2e_tests/evaluations.deleted-dataset.spec.ts]().

**Sources:** [ui/app/utils/clickhouse/evaluations.test.ts](), [ui/e2e_tests/evaluations.spec.ts]()

---

# Page: Config Editor and Autopilot UI

# Config Editor and Autopilot UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tensorzero-core/src/endpoints/ui/get_config.rs](crates/tensorzero-core/src/endpoints/ui/get_config.rs)
- [crates/tensorzero-node/lib/bindings/ApiKeyValidationResult.ts](crates/tensorzero-node/lib/bindings/ApiKeyValidationResult.ts)
- [crates/tensorzero-node/lib/bindings/UiConfig.ts](crates/tensorzero-node/lib/bindings/UiConfig.ts)
- [ui/app/components/autopilot/ChatInput.tsx](ui/app/components/autopilot/ChatInput.tsx)
- [ui/app/components/autopilot/EventStream.stories.tsx](ui/app/components/autopilot/EventStream.stories.tsx)
- [ui/app/components/autopilot/EventStream.tsx](ui/app/components/autopilot/EventStream.tsx)
- [ui/app/components/autopilot/EventVisualization.tsx](ui/app/components/autopilot/EventVisualization.tsx)
- [ui/app/components/autopilot/FeedbackByVariantChart.test.ts](ui/app/components/autopilot/FeedbackByVariantChart.test.ts)
- [ui/app/components/autopilot/FeedbackByVariantChart.tsx](ui/app/components/autopilot/FeedbackByVariantChart.tsx)
- [ui/app/components/autopilot/PendingToolCallCard.tsx](ui/app/components/autopilot/PendingToolCallCard.tsx)
- [ui/app/components/autopilot/TopKEvaluationViz.tsx](ui/app/components/autopilot/TopKEvaluationViz.tsx)
- [ui/app/components/feedback/FeedbackTable.stories.tsx](ui/app/components/feedback/FeedbackTable.stories.tsx)
- [ui/app/components/feedback/HumanFeedbackButton.tsx](ui/app/components/feedback/HumanFeedbackButton.tsx)
- [ui/app/components/function/ToolDetails.stories.tsx](ui/app/components/function/ToolDetails.stories.tsx)
- [ui/app/components/function/variant/VariantPerformance.test.ts](ui/app/components/function/variant/VariantPerformance.test.ts)
- [ui/app/components/function/variant/VariantPerformanceChart.tsx](ui/app/components/function/variant/VariantPerformanceChart.tsx)
- [ui/app/components/querybuilder/InferenceFilterBuilder.stories.tsx](ui/app/components/querybuilder/InferenceFilterBuilder.stories.tsx)
- [ui/app/components/ui/AnimatedEllipsis.tsx](ui/app/components/ui/AnimatedEllipsis.tsx)
- [ui/app/components/ui/DotSeparator.tsx](ui/app/components/ui/DotSeparator.tsx)
- [ui/app/components/ui/FadeGradient.tsx](ui/app/components/ui/FadeGradient.tsx)
- [ui/app/components/ui/button.tsx](ui/app/components/ui/button.tsx)
- [ui/app/components/ui/error/LayoutErrorBoundary.tsx](ui/app/components/ui/error/LayoutErrorBoundary.tsx)
- [ui/app/context/config.tsx](ui/app/context/config.tsx)
- [ui/app/context/feature-flags.tsx](ui/app/context/feature-flags.tsx)
- [ui/app/hooks/use-manual-authorization.ts](ui/app/hooks/use-manual-authorization.ts)
- [ui/app/hooks/useAutopilotEventStream.ts](ui/app/hooks/useAutopilotEventStream.ts)
- [ui/app/hooks/useElementHeight.ts](ui/app/hooks/useElementHeight.ts)
- [ui/app/routes/autopilot/sessions/$session_id/route.tsx](ui/app/routes/autopilot/sessions/$session_id/route.tsx)
- [ui/app/utils/autopilot/authorize.ts](ui/app/utils/autopilot/authorize.ts)
- [ui/app/utils/autopilot/types.ts](ui/app/utils/autopilot/types.ts)
- [ui/app/utils/config/index.server.test.ts](ui/app/utils/config/index.server.test.ts)
- [ui/app/utils/config/index.server.ts](ui/app/utils/config/index.server.ts)
- [ui/app/utils/feature_flags.server.ts](ui/app/utils/feature_flags.server.ts)
- [ui/e2e_tests/autopilot/autopilot.spec.ts](ui/e2e_tests/autopilot/autopilot.spec.ts)
- [ui/e2e_tests/autopilot/helpers/session.ts](ui/e2e_tests/autopilot/helpers/session.ts)
- [ui/e2e_tests/autopilot/topk-visualization.spec.ts](ui/e2e_tests/autopilot/topk-visualization.spec.ts)

</details>



The TensorZero UI provides an integrated environment for both static platform configuration and dynamic agentic workflows. This includes a live TOML configuration editor for `tensorzero.toml` and a specialized Autopilot session interface for interacting with the platform's autonomous agents.

## Config Editor and Management

The configuration system is designed to provide a real-time view of the gateway's state while allowing for live updates when the UI is connected to a local configuration file.

### Configuration Loading and Polling
The UI server maintains a `configCache` [ui/app/utils/config/index.server.ts:44-44]() that is populated by calling `getUiConfig` on the TensorZero client [ui/app/utils/config/index.server.ts:28-31](). To ensure the UI stays in sync with the gateway (e.g., after a hot-reload or an Autopilot edit), the server initiates a background polling loop [ui/app/utils/config/index.server.ts:91-107]().

**Configuration Data Flow**
1. **Polling:** Every 5 seconds, `checkConfigHash` calls the gateway's `/status` endpoint [ui/app/utils/config/index.server.ts:60-80]().
2. **Invalidation:** If the `config_hash` returned by the gateway differs from the cached version, the cache is cleared [ui/app/utils/config/index.server.ts:70-74]().
3. **Re-hydration:** The next request for configuration triggers a fresh fetch via `loadAndDecorateConfig` [ui/app/utils/config/index.server.ts:124-129]().

### Historical Snapshots
The UI supports viewing historical configurations through `?snapshot_hash` URL parameters. The `getConfigFromRequest` function [ui/app/utils/config/index.server.ts:204-206]() resolves these hashes to specific historical states, allowing users to view the exact configuration that was active during a specific inference or evaluation.

### Implementation Sources
Sources: [ui/app/utils/config/index.server.ts](), [ui/app/context/config.tsx](), [crates/tensorzero-core/src/endpoints/ui/get_config.rs]()

## Autopilot Session UI

The Autopilot UI is a sophisticated chat-based interface located at `/autopilot/sessions/$session_id`. It handles real-time event streaming, tool call authorization, and complex data visualizations.

### Event Streaming and Lifecycle
Autopilot sessions use Server-Sent Events (SSE) via the `useAutopilotEventStream` hook [ui/app/routes/autopilot/sessions/$session_id/route.tsx:38-38]() to receive updates.

**Session Event Flow**
"Natural Language Space" (User Input) → "Code Entity Space" (Gateway & UI)

| Component | Role | Code Entity |
| :--- | :--- | :--- |
| **Chat Input** | Captures user text and submits to API | `ChatInput` [ui/app/components/autopilot/ChatInput.tsx:43-43]() |
| **Event Stream** | Renders messages, tool calls, and status | `EventStream` [ui/app/components/autopilot/EventStream.tsx:83-83]() |
| **Authorization** | Handles manual approval/rejection of tools | `PendingToolCallCard` [ui/app/components/autopilot/PendingToolCallCard.tsx:27-27]() |
| **Status Banner** | Displays session state (e.g., "Ready", "Running") | `AutopilotStatusBanner` [ui/app/components/autopilot/AutopilotStatusBanner.tsx]() |

### Tool Call Authorization
When an Autopilot agent attempts to call a tool that is not whitelisted for auto-approval, the UI interrupts the flow to request manual authorization.

- **Pending Cards:** Tools requiring approval are filtered into a "pending" queue [ui/app/routes/autopilot/sessions/$session_id/route.tsx:138-143]().
- **Authorization Actions:** Users can `Approve`, `Reject`, or `Approve All` via the `PendingToolCallCard` [ui/app/components/autopilot/PendingToolCallCard.tsx:140-163]().
- **Optimistic UI:** The `OptimisticMessage` type [ui/app/components/autopilot/EventStream.tsx:72-77]() allows the UI to show user messages immediately after the API confirms receipt but before the SSE event arrives.

### Data Visualization Components
Autopilot can emit `visualization` events to render complex data directly in the chat stream.

- **Event Detection:** `detectEventVisualization` identifies the type of visualization from the payload [ui/app/components/autopilot/EventStream.tsx:50-50]().
- **Top-K Evaluation:** Visualizes evaluation results using the `TopKEvaluationViz` component [ui/app/components/autopilot/TopKEvaluationViz.tsx]().
- **Performance Charts:** Displays metrics like feedback-by-variant using `FeedbackByVariantChart` [ui/app/components/autopilot/FeedbackByVariantChart.tsx]().

**Visualization System Architecture**
```mermaid
graph TD
    A["GatewayEvent (type: visualization)"] --> B["EventStream Component"]
    B --> C["detectEventVisualization()"]
    C --> D{"Visualization Type"}
    D -- "top_k_evaluation" --> E["TopKEvaluationViz"]
    D -- "feedback_by_variant" --> F["FeedbackByVariantChart"]
    D -- "Generic" --> G["ReadOnlyCodeBlock (JSON)"]
    
    subgraph "UI Logic"
        C
        D
    end
```
Sources: [ui/app/components/autopilot/EventStream.tsx](), [ui/app/routes/autopilot/sessions/$session_id/route.tsx](), [ui/app/components/autopilot/PendingToolCallCard.tsx](), [ui/app/components/autopilot/ChatInput.tsx]()

## Config Applier Integration

A critical feature of the Autopilot UI is the ability to apply configuration changes generated by the agent back to the `tensorzero.toml` file.

- **Detection:** The UI identifies config-writing events using `isConfigWriteEvent` [ui/app/components/autopilot/EventStream.tsx:174-189]().
- **Application:** The `ApplyConfigChangeButton` [ui/app/components/autopilot/EventStream.tsx:48-48]() triggers the `config-applier` logic to merge the agent's proposed changes into the local TOML file.
- **Environment Check:** This feature is conditionally enabled based on whether the `TENSORZERO_UI_CONFIG_FILE` environment variable is set [ui/app/routes/autopilot/sessions/$session_id/route.tsx:100-100]().

**Config Update Sequence**
```mermaid
sequenceDiagram
    participant U as User
    participant UI as Autopilot UI
    participant G as Gateway
    participant CA as Config Applier (Crate)

    U->>UI: Approve "write_config" tool call
    UI->>G: POST /api/autopilot/sessions/.../authorize (Approved)
    G->>CA: Apply TOML edits
    CA-->>G: Success
    G-->>UI: SSE: tool_result (Success)
    UI->>UI: Refresh Config Cache (via Polling)
```
Sources: [ui/app/components/autopilot/EventStream.tsx](), [ui/app/routes/autopilot/sessions/$session_id/route.tsx](), [ui/app/utils/config/index.server.ts]()

---

# Page: Deployment and Operations

# Deployment and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildkite/pipeline.yml](.buildkite/pipeline.yml)
- [ci/buildkite/test-clickhouse-cloud.sh](ci/buildkite/test-clickhouse-cloud.sh)
- [ci/check-version-consistency.sh](ci/check-version-consistency.sh)
- [ci/delete-clickhouse-dbs.sh](ci/delete-clickhouse-dbs.sh)
- [examples/production-deployment-k8s-helm/.gitignore](examples/production-deployment-k8s-helm/.gitignore)
- [examples/production-deployment-k8s-helm/.helmignore](examples/production-deployment-k8s-helm/.helmignore)
- [examples/production-deployment-k8s-helm/PUBLISHING.md](examples/production-deployment-k8s-helm/PUBLISHING.md)
- [examples/production-deployment-k8s-helm/README.md](examples/production-deployment-k8s-helm/README.md)
- [examples/production-deployment-k8s-helm/clickhouse-values.yaml](examples/production-deployment-k8s-helm/clickhouse-values.yaml)
- [examples/production-deployment-k8s-helm/templates/_helpers.tpl](examples/production-deployment-k8s-helm/templates/_helpers.tpl)
- [examples/production-deployment-k8s-helm/templates/gateway-ingress.yaml](examples/production-deployment-k8s-helm/templates/gateway-ingress.yaml)
- [examples/production-deployment-k8s-helm/templates/gateway-service.yaml](examples/production-deployment-k8s-helm/templates/gateway-service.yaml)
- [examples/production-deployment-k8s-helm/templates/gateway-servicemonitor.yaml](examples/production-deployment-k8s-helm/templates/gateway-servicemonitor.yaml)
- [examples/production-deployment-k8s-helm/templates/gateway.yaml](examples/production-deployment-k8s-helm/templates/gateway.yaml)
- [examples/production-deployment-k8s-helm/templates/ui.yaml](examples/production-deployment-k8s-helm/templates/ui.yaml)
- [examples/production-deployment-k8s-helm/values.schema.json](examples/production-deployment-k8s-helm/values.schema.json)
- [examples/production-deployment-k8s-helm/values.yaml](examples/production-deployment-k8s-helm/values.yaml)
- [ui/fixtures/check-fixtures.sh](ui/fixtures/check-fixtures.sh)
- [ui/fixtures/docker-compose.e2e.ci.yml](ui/fixtures/docker-compose.e2e.ci.yml)
- [ui/fixtures/docker-compose.e2e.yml](ui/fixtures/docker-compose.e2e.yml)
- [ui/fixtures/docker-compose.ui.yml](ui/fixtures/docker-compose.ui.yml)
- [ui/fixtures/docker-compose.unit.yml](ui/fixtures/docker-compose.unit.yml)
- [ui/fixtures/docker-compose.yml](ui/fixtures/docker-compose.yml)
- [ui/fixtures/load_fixtures.sh](ui/fixtures/load_fixtures.sh)

</details>



This page provides an overview of deploying and operating TensorZero in production and development environments. It covers the multi-container architecture, deployment patterns using Docker and Kubernetes, database setup and migrations, and configuration management strategies.

For details about the gateway service itself, see [Gateway Service](#3). For configuration file structure and validation, see [Configuration Management](#12.3). For the client libraries that connect to a deployed gateway, see [Client Libraries](#6).

## Overview

TensorZero uses a multi-container architecture that separates concerns across several services:

- **Gateway**: The main HTTP API server that handles inference requests and observability.
- **UI**: A React-based dashboard for visualizing observability data and managing datasets [ui/fixtures/docker-compose.ui.yml:2-17]().
- **ClickHouse**: Analytics and observability database for high-throughput inference logging [ui/fixtures/docker-compose.yml:5-23]().
- **PostgreSQL**: Transactional data (auth, rate limits, optimization state) [ui/fixtures/docker-compose.yml:40-40]().
- **Valkey/Redis**: Caching layer for inference responses and rate limits.

All services are orchestrated via Docker Compose for development and Kubernetes (via Helm) for production deployments.

## Architecture Components

### Multi-Container Service Architecture

```mermaid
graph TB
    subgraph "Client Layer"
        Client["Client Applications<br/>(Rust, Python, Node.js, OpenAI SDK)"]
    end
    
    subgraph "Gateway Container"
        GatewayBinary["gateway binary<br/>(Axum HTTP Server)"]
        ConfigLoader["Configuration Loader<br/>tensorzero.toml"]
    end

    subgraph "UI Container"
        UIApp["React UI<br/>(React Router)"]
        NodeBindings["tensorzero-node<br/>(NAPI-RS Bindings)"]
    end
    
    subgraph "Data Layer Containers"
        ClickHouse["clickhouse:lts<br/>(Analytics DB)"]
        Postgres["Postgres + Extensions<br/>(pg_cron, pgvector, pg_trgm)"]
    end
    
    Client -->|HTTP/HTTPS| GatewayBinary
    UIApp -->|Internal API| NodeBindings
    NodeBindings -->|Query| ClickHouse
    NodeBindings -->|Query| Postgres
    
    GatewayBinary -->|Reads| ConfigLoader
    GatewayBinary -->|Insert/Query| ClickHouse
    GatewayBinary -->|Insert/Query| Postgres
```

**Sources**: [ui/fixtures/docker-compose.yml:24-69](), [ui/fixtures/docker-compose.ui.yml:2-17](), [examples/production-deployment-k8s-helm/templates/ui.yaml:1-75]()

### Database Migration Strategy

TensorZero requires explicit migration steps for its databases. The gateway binary is used to manage these migrations during deployment.

**Migration commands** are run via the `gateway` binary with specific flags:
- `--run-clickhouse-migrations`: Applies ClickHouse schema migrations and exits.
- `--run-postgres-migrations`: Applies PostgreSQL schema migrations and exits [ci/buildkite/test-clickhouse-cloud.sh:126-126]().

In automated environments like CI or Kubernetes, migrations are often run as an `initContainer` or a prerequisite job before the main gateway service starts [ui/fixtures/docker-compose.yml:53-54]().

## Deployment Patterns

### Docker Deployment

TensorZero provides official images for the Gateway (`tensorzero/gateway`) and the UI (`tensorzero/ui`).

- **Docker Compose**: Recommended for local development and testing. It allows linking the gateway and UI with shared environment files [ui/fixtures/docker-compose.yml:1-69]().
- **Healthchecks**: The gateway image includes a healthcheck using `wget` against `http://localhost:3000/health` [ui/fixtures/docker-compose.yml:56-68](). ClickHouse uses a similar check against its HTTP port [ui/fixtures/docker-compose.yml:18-22]().
- **Fixtures**: For testing environments, a `fixtures` service can be used to load sample data into ClickHouse using the `load_fixtures.sh` script [ui/fixtures/load_fixtures.sh:1-130]().

For details, see [Docker Deployment](#12.1).

### Kubernetes Deployment (Helm)

A reference Helm chart is provided for production-grade deployments on Kubernetes [examples/production-deployment-k8s-helm/README.md:1-5]().

- **Resources**: The gateway defaults to 2000m CPU and 4096Mi Memory [examples/production-deployment-k8s-helm/values.yaml:46-52]().
- **Ingress**: The chart supports ingress controllers for both the gateway and UI [examples/production-deployment-k8s-helm/values.yaml:66-80]().
- **Secrets**: Credentials (e.g., `OPENAI_API_KEY`) and database URLs are managed via a Kubernetes Secret named `tensorzero-secret` [examples/production-deployment-k8s-helm/README.md:40-48]().
- **Monitoring**: Supports ServiceMonitor for Prometheus scraping [examples/production-deployment-k8s-helm/values.yaml:6-15]().

For details, see [Kubernetes Deployment](#12.2).

### Configuration Management

The system behavior is primarily driven by a `tensorzero.toml` file.

- **Loading**: The gateway path to the config file is specified via the `--config-file` argument [ui/fixtures/docker-compose.yml:55-55]().
- **Environment Variables**: Sensitive credentials and database URLs are passed via environment variables like `TENSORZERO_POSTGRES_URL` and `TENSORZERO_CLICKHOUSE_URL` [ui/fixtures/docker-compose.yml:39-40]().
- **ConfigMaps**: In Kubernetes, the `tensorzero.toml` can be managed as a ConfigMap [examples/production-deployment-k8s-helm/values.yaml:156-169]().

For details, see [Configuration Management](#12.3).

## Operational Considerations

### Database Requirements

- **ClickHouse**: Used for high-volume observability data. In CI environments, ClickHouse Cloud instances can be dynamically provisioned and cleaned up [ci/buildkite/test-clickhouse-cloud.sh:1-67]().
- **Postgres**: Required for transactional integrity. Migrations must be run before the gateway starts to ensure the schema is up to date [ci/buildkite/test-clickhouse-cloud.sh:126-126]().

### Data Integrity
The system includes verification scripts to ensure that data in the observability layer (ClickHouse) matches expected counts, which is useful for validating successful deployments or migrations [ui/fixtures/check-fixtures.sh:1-130]().

**Sources**: [ui/fixtures/docker-compose.yml:1-107](), [examples/production-deployment-k8s-helm/values.yaml:1-169](), [ci/buildkite/test-clickhouse-cloud.sh:1-135]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildkite/pipeline.yml](.buildkite/pipeline.yml)
- [ci/buildkite/test-clickhouse-cloud.sh](ci/buildkite/test-clickhouse-cloud.sh)
- [ci/check-docker-compose.sh](ci/check-docker-compose.sh)
- [ci/delete-clickhouse-dbs.sh](ci/delete-clickhouse-dbs.sh)
- [ci/docker/postgres/Dockerfile](ci/docker/postgres/Dockerfile)
- [ci/docker/postgres/README.md](ci/docker/postgres/README.md)
- [ci/docker/postgres/build-and-push.sh](ci/docker/postgres/build-and-push.sh)
- [ci/internal-network.yml](ci/internal-network.yml)
- [crates/tensorzero-core/src/db/postgres/postgres_setup.rs](crates/tensorzero-core/src/db/postgres/postgres_setup.rs)
- [crates/tensorzero-core/tests/e2e/config/cache-clickhouse.gateway.toml](crates/tensorzero-core/tests/e2e/config/cache-clickhouse.gateway.toml)
- [crates/tensorzero-core/tests/e2e/config/cache-valkey.gateway.toml](crates/tensorzero-core/tests/e2e/config/cache-valkey.gateway.toml)
- [crates/tensorzero-core/tests/e2e/db/postgres/postgres_setup_tests.rs](crates/tensorzero-core/tests/e2e/db/postgres/postgres_setup_tests.rs)
- [crates/tensorzero-core/tests/e2e/docker-compose-common.yml](crates/tensorzero-core/tests/e2e/docker-compose-common.yml)
- [crates/tensorzero-core/tests/e2e/docker-compose.replicated.yml](crates/tensorzero-core/tests/e2e/docker-compose.replicated.yml)
- [ui/fixtures/check-fixtures.sh](ui/fixtures/check-fixtures.sh)
- [ui/fixtures/docker-compose-common.yml](ui/fixtures/docker-compose-common.yml)
- [ui/fixtures/docker-compose.e2e.ci.yml](ui/fixtures/docker-compose.e2e.ci.yml)
- [ui/fixtures/docker-compose.e2e.yml](ui/fixtures/docker-compose.e2e.yml)
- [ui/fixtures/docker-compose.ui.yml](ui/fixtures/docker-compose.ui.yml)
- [ui/fixtures/docker-compose.unit.yml](ui/fixtures/docker-compose.unit.yml)
- [ui/fixtures/docker-compose.yml](ui/fixtures/docker-compose.yml)
- [ui/fixtures/load_fixtures.sh](ui/fixtures/load_fixtures.sh)

</details>



This document explains how TensorZero is packaged and deployed using Docker containers. It covers the Docker image build process, container architecture, service dependencies, and Docker Compose configurations for local development, testing, and production environments.

## Overview

TensorZero's gateway service is designed to run in containerized environments as a stateless, horizontally scalable binary. The deployment architecture typically consists of several core services:

- **Gateway Container**: The main TensorZero gateway binary (Rust) handling inference requests on port 3000. It manages model routing, experimentation, and observability data buffering [ui/fixtures/docker-compose.yml:24-69]().
- **ClickHouse Container**: Primary storage for observability data, analytics, and the learning flywheel. It stores inference logs and feedback [ui/fixtures/docker-compose.yml:5-23]().
- **PostgreSQL Container**: Storage for transactional data, rate limiting, and batch job tracking [ui/fixtures/docker-compose-common.yml:2-15]().
- **UI Container**: React-based dashboard for visualizing observability data and managing evaluations on port 4000 [ui/fixtures/docker-compose.ui.yml:2-16]().
- **Fixtures Container**: A utility container used in development and testing to seed databases with synthetic or historical data [ui/fixtures/docker-compose.yml:70-102]().

Sources: [ui/fixtures/docker-compose.yml:4-102](), [ui/fixtures/docker-compose-common.yml:2-15](), [ui/fixtures/docker-compose.ui.yml:2-16]()

## Container Architecture

The following diagram illustrates the multi-container architecture and how the components interact within a Docker network.

**TensorZero Multi-Container Architecture**

```mermaid
graph TB
    subgraph "Docker Network"
        Gateway["gateway [gateway binary]<br/>Port 3000"]
        UI["ui [React Router / Node.js]<br/>Port 4000"]
        Migrations["gateway-postgres-migrations<br/>[Ephemeral]"]
        MockAPI["mock-provider-api<br/>[Testing Only]"]
        
        subgraph "Data Layer"
            ClickHouse["clickhouse [ClickHouse DB]<br/>Port 8123 (HTTP)"]
            Postgres["postgres [PostgreSQL DB]<br/>Port 5432"]
        end
        
        Fixtures["fixtures [Utility]<br/>Seeds Data"]
    end
    
    subgraph "External Systems"
        Client["Client Applications"]
        LLMProviders["LLM Providers<br/>(OpenAI, Anthropic, etc.)"]
    end
    
    Client --> Gateway
    Client --> UI
    
    UI --> Gateway
    UI --> ClickHouse
    
    Gateway --> ClickHouse
    Gateway --> Postgres
    Gateway --> LLMProviders
    Gateway -.-> MockAPI
    
    Migrations --> Postgres
    
    Fixtures --> ClickHouse
    Fixtures --> Postgres
    Fixtures --> Gateway
```

Sources: [ui/fixtures/docker-compose.yml:4-102](), [ui/fixtures/docker-compose-common.yml:17-50](), [ui/fixtures/docker-compose.e2e.yml:4-107]()

## Docker Compose Configurations

TensorZero provides several Docker Compose files tailored for different environments, including E2E testing and UI development.

### Service Dependencies and Healthchecks

TensorZero services use Docker healthchecks to ensure proper startup sequencing. The gateway requires databases to be healthy and migrations to be completed before it starts.

| Service | Healthcheck Mechanism | Startup Dependency |
| :--- | :--- | :--- |
| `clickhouse` | `wget --spider http://chuser:chpassword@clickhouse:8123/ping` | None |
| `postgres` | `pg_isready -U postgres -d tensorzero_ui_fixtures` | None |
| `gateway-postgres-migrations` | `gateway --run-postgres-migrations` + marker file | `postgres` (healthy) |
| `gateway` | `wget --spider http://localhost:3000/health` | `clickhouse` (healthy), `gateway-postgres-migrations` (healthy) |
| `fixtures` | `test -f /load_complete.marker` | `gateway` (healthy), `postgres` (healthy) |
| `ui` | `wget --spider http://localhost:4000` | `fixtures` (completed), `gateway` (healthy) |

Sources: [ui/fixtures/docker-compose.yml:18-22](), [ui/fixtures/docker-compose.yml:56-68](), [ui/fixtures/docker-compose-common.yml:11-15](), [ui/fixtures/docker-compose-common.yml:34-39](), [ui/fixtures/docker-compose.e2e.ci.yml:132-136]()

### Development and E2E Testing

The `ui/fixtures/docker-compose.e2e.yml` and `ui/fixtures/docker-compose.e2e.ci.yml` files are used for automated testing. These configurations often include a `mock-provider-api` to simulate LLM provider responses without incurring costs or hitting rate limits [ui/fixtures/docker-compose-common.yml:41-50]().

The `fixtures` service executes [ui/fixtures/load_fixtures.sh:1-125]() which:
1. Truncates existing ClickHouse tables [ui/fixtures/load_fixtures.sh:18-36]().
2. Downloads fixture data (JSONL and Parquet) from R2 [ui/fixtures/load_fixtures.sh:38-43]().
3. Inserts data into tables like `JsonInference`, `ChatInference`, and `Feedback` [ui/fixtures/load_fixtures.sh:45-56]().
4. Backfills `InferenceEvaluationRuns` from inference tags [ui/fixtures/load_fixtures.sh:61-125]().

Sources: [ui/fixtures/docker-compose.e2e.yml:74-107](), [ui/fixtures/load_fixtures.sh:1-125](), [ui/fixtures/docker-compose-common.yml:41-50]()

## Image Build Process

### Gateway Image

The gateway is built as a highly optimized Rust binary. It uses a multi-stage Dockerfile at `crates/gateway/Dockerfile`. In development, it can be built with specific profiles (e.g., `dev`) to include E2E testing features [ui/fixtures/docker-compose.yml:26-33]().

### UI Image (Multi-stage Build)

The UI uses a sophisticated multi-stage Dockerfile to manage dependencies and build Rust-based Node.js bindings (`tensorzero-node`).

**UI Build Pipeline**

```mermaid
graph TD
    subgraph "Build Stages"
        Base["base [node:slim]"]
        NodeBuild["tensorzero-node-build-env [rust:latest]"]
        DevDeps["development-dependencies-env"]
        ProdDeps["production-dependencies-env"]
        BuildEnv["build-env [React Build]"]
        FinalUI["ui [Final Runtime]"]
    end

    Base --> DevDeps
    Base --> ProdDeps
    Base --> BuildEnv
    
    NodeBuild --> BuildEnv
    BuildEnv --> FinalUI
    ProdDeps --> FinalUI
```

1.  **`tensorzero-node-build-env`**: Compiles the Rust `tensorzero-node` crate into a `.node` binary using `pnpm run build`.
2.  **`build-env`**: Compiles the React Router frontend.
3.  **`ui` (Final)**: A minimal runtime image that copies the built UI and the Rust native bindings.

Sources: [ui/fixtures/docker-compose.ui.yml:3-6](), [ui/fixtures/docker-compose.e2e.ci.yml:109-112]()

## Deployment Environment Variables

TensorZero components are configured primarily through environment variables passed to the Docker containers.

| Variable | Description |
| :--- | :--- |
| `TENSORZERO_CLICKHOUSE_URL` | URL for ClickHouse (e.g., `http://chuser:chpassword@clickhouse:8123/tensorzero_ui_fixtures`) |
| `TENSORZERO_POSTGRES_URL` | Connection string for PostgreSQL |
| `GCP_VERTEX_CREDENTIALS_PATH` | Path to the Google Cloud service account JSON inside the container |
| `TENSORZERO_GATEWAY_CONFIG` | Path to the `tensorzero.toml` config file (default: `/app/config/tensorzero.toml`) |
| `TENSORZERO_GATEWAY_URL` | The URL where the gateway is reachable by the UI or other services |

Sources: [ui/fixtures/docker-compose.yml:36-45](), [ui/fixtures/docker-compose.e2e.yml:39-45](), [ui/fixtures/docker-compose.ui.yml:7-9]()

## Operations and Maintenance

### Database Migrations

Migrations are not automatically applied by the gateway at runtime to prevent race conditions in multi-node deployments. They are typically handled by a dedicated ephemeral container `gateway-postgres-migrations` [ui/fixtures/docker-compose-common.yml:17-40]().

```bash
# Manual migration command used in CI/CD
docker compose -f docker-compose.yml run --rm gateway --run-postgres-migrations
```

Sources: [ui/fixtures/docker-compose-common.yml:31-31](), [ci/check-docker-compose.sh:28-31]()

### Data Verification

The `fixtures` system includes a verification script `check-fixtures.sh` that compares row counts in ClickHouse against source files to ensure deployment integrity. It checks tables like `JsonInference`, `ChatInference`, and various feedback tables [ui/fixtures/check-fixtures.sh:18-32]().

Sources: [ui/fixtures/check-fixtures.sh:1-130]()

### Cloud Integration (ClickHouse Cloud)

For production or remote testing, TensorZero can connect to ClickHouse Cloud. The deployment process involves resolving the Cloud instance URL via the ClickHouse API and injecting credentials into the `TENSORZERO_CLICKHOUSE_URL` [ci/buildkite/test-clickhouse-cloud.sh:18-36]().

Sources: [ci/buildkite/test-clickhouse-cloud.sh:1-60]()

---

# Page: Kubernetes Deployment

# Kubernetes Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildkite/hooks/post-checkout](.buildkite/hooks/post-checkout)
- [ci/check-helm-schema-sync.sh](ci/check-helm-schema-sync.sh)
- [ci/check-version-consistency.sh](ci/check-version-consistency.sh)
- [ci/download-provider-proxy-cache.sh](ci/download-provider-proxy-cache.sh)
- [ci/upload-provider-proxy-cache.sh](ci/upload-provider-proxy-cache.sh)
- [examples/production-deployment-k8s-helm/.gitignore](examples/production-deployment-k8s-helm/.gitignore)
- [examples/production-deployment-k8s-helm/.helmignore](examples/production-deployment-k8s-helm/.helmignore)
- [examples/production-deployment-k8s-helm/PUBLISHING.md](examples/production-deployment-k8s-helm/PUBLISHING.md)
- [examples/production-deployment-k8s-helm/README.md](examples/production-deployment-k8s-helm/README.md)
- [examples/production-deployment-k8s-helm/clickhouse-values.yaml](examples/production-deployment-k8s-helm/clickhouse-values.yaml)
- [examples/production-deployment-k8s-helm/templates/_helpers.tpl](examples/production-deployment-k8s-helm/templates/_helpers.tpl)
- [examples/production-deployment-k8s-helm/templates/configmap.yaml](examples/production-deployment-k8s-helm/templates/configmap.yaml)
- [examples/production-deployment-k8s-helm/templates/gateway-ingress.yaml](examples/production-deployment-k8s-helm/templates/gateway-ingress.yaml)
- [examples/production-deployment-k8s-helm/templates/gateway-service.yaml](examples/production-deployment-k8s-helm/templates/gateway-service.yaml)
- [examples/production-deployment-k8s-helm/templates/gateway-servicemonitor.yaml](examples/production-deployment-k8s-helm/templates/gateway-servicemonitor.yaml)
- [examples/production-deployment-k8s-helm/templates/gateway.yaml](examples/production-deployment-k8s-helm/templates/gateway.yaml)
- [examples/production-deployment-k8s-helm/templates/pvc.yaml](examples/production-deployment-k8s-helm/templates/pvc.yaml)
- [examples/production-deployment-k8s-helm/templates/ui-ingress.yaml](examples/production-deployment-k8s-helm/templates/ui-ingress.yaml)
- [examples/production-deployment-k8s-helm/templates/ui-service.yaml](examples/production-deployment-k8s-helm/templates/ui-service.yaml)
- [examples/production-deployment-k8s-helm/templates/ui.yaml](examples/production-deployment-k8s-helm/templates/ui.yaml)
- [examples/production-deployment-k8s-helm/values.schema.json](examples/production-deployment-k8s-helm/values.schema.json)
- [examples/production-deployment-k8s-helm/values.yaml](examples/production-deployment-k8s-helm/values.yaml)

</details>



## Purpose and Scope

This page documents deploying TensorZero to Kubernetes using the provided Helm chart. It covers the Kubernetes resource architecture, service dependencies, storage configuration, and operational considerations for running TensorZero in a production environment.

The deployment focuses on the gateway service and the optional UI, utilizing ClickHouse for observability and Postgres for state management.

**Sources:** [examples/production-deployment-k8s-helm/values.yaml:1-4](), [examples/production-deployment-k8s-helm/templates/gateway.yaml:1-10]()

## Helm Chart Overview

TensorZero provides a production-ready Helm chart located at `examples/production-deployment-k8s-helm/`. This chart is used in CI/CD pipelines and is published to ArtifactHub.

### Chart Structure and Metadata

| Property | Value | Source |
|----------|-------|--------|
| Name | `tensorzero` | [examples/production-deployment-k8s-helm/templates/_helpers.tpl:5-7]() |
| Image Repositories | `tensorzero/gateway`, `tensorzero/ui` | [examples/production-deployment-k8s-helm/values.yaml:27-91]() |
| Default Port | `3000` (Gateway), `4000` (UI) | [examples/production-deployment-k8s-helm/values.yaml:33-98]() |
| Prerequisites | Kubernetes 1.19+, Helm 3.2.0+ | [examples/production-deployment-k8s-helm/README.md:9-10]() |

The chart version is synchronized with the application version (`appVersion`) during the release process to ensure consistency between the binary and the deployment manifests.

**Sources:** [examples/production-deployment-k8s-helm/README.md:1-15](), [ci/check-version-consistency.sh:12-13]()

### Included Resources

The Helm chart manages the following Kubernetes resource types:

- **Deployments**: Gateway service and UI application. [examples/production-deployment-k8s-helm/templates/gateway.yaml:1-5](), [examples/production-deployment-k8s-helm/templates/ui.yaml:1-5]()
- **Services**: ClusterIP services for internal communication. [examples/production-deployment-k8s-helm/values.yaml:31-96]()
- **ConfigMaps**: Stores the `tensorzero.toml` configuration file. [examples/production-deployment-k8s-helm/values.yaml:156-158]()
- **Secrets**: External secret reference for database URLs and API keys. [examples/production-deployment-k8s-helm/values.yaml:35-43]()
- **Ingress**: Optional HTTP/HTTPS routing for both Gateway and UI. [examples/production-deployment-k8s-helm/templates/ui-ingress.yaml:1-7](), [examples/production-deployment-k8s-helm/values.yaml:66-80]()
- **PersistentVolumeClaim**: Optional storage for filesystem-based persistence. [examples/production-deployment-k8s-helm/templates/pvc.yaml:1-5]()

**Sources:** [examples/production-deployment-k8s-helm/values.yaml:1-170]()

## Kubernetes Resource Architecture

```mermaid
graph TB
    subgraph "Ingress Layer"
        IngressG["Ingress: Gateway<br/>tensorzero-gateway.local"]
        IngressUI["Ingress: UI<br/>tensorzero-ui.local"]
    end
    
    subgraph "Application Layer"
        GatewayDeploy["Deployment: gateway<br/>Image: tensorzero/gateway"]
        UIDeploy["Deployment: ui<br/>Image: tensorzero/ui"]
    end
    
    subgraph "Data Layer (External Dependencies)"
        ClickHouse["ClickHouse Cluster<br/>(e.g. via Altinity Operator)"]
    end
    
    subgraph "Configuration"
        ConfigMap["ConfigMap: tensorzero-config<br/>tensorzero.toml"]
        Secrets["Secret: tensorzero-secret<br/>TENSORZERO_CLICKHOUSE_URL<br/>OPENAI_API_KEY"]
    end
    
    subgraph "Services"
        GatewaySvc["Service: gateway<br/>Port 3000"]
        UISvc["Service: ui<br/>Port 4000"]
    end
    
    IngressG --> GatewaySvc
    IngressUI --> UISvc
    
    GatewaySvc --> GatewayDeploy
    UISvc --> UIDeploy
    
    GatewayDeploy --> ClickHouse
    UIDeploy --> GatewaySvc
    
    ConfigMap -.-> GatewayDeploy
    Secrets -.-> GatewayDeploy
    Secrets -.-> UIDeploy
```

**Kubernetes Resource Structure**

This diagram illustrates the relationship between the Helm-managed components and external dependencies like ClickHouse. The Gateway Deployment handles inference traffic and writes to ClickHouse, while the UI Deployment communicates with the Gateway to visualize observability data.

**Sources:** [examples/production-deployment-k8s-helm/values.yaml:18-105](), [examples/production-deployment-k8s-helm/README.md:43-49]()

## Gateway Deployment Configuration

The gateway is the primary component, responsible for request routing, model provider integration, and observability.

### Pod Specification and Environment

The gateway pod is configured to run the `gateway` command with a specific configuration file.

| Configuration | Value | Source |
|---------------|-------|--------|
| Command | `["gateway"]` | [examples/production-deployment-k8s-helm/values.yaml:20]() |
| Args | `--config-file=/app/config/tensorzero.toml` | [examples/production-deployment-k8s-helm/values.yaml:21-22]() |
| Config Mount | `/app/config/tensorzero.toml` | [examples/production-deployment-k8s-helm/templates/gateway.yaml:55-57]() |
| Port | `3000` | [examples/production-deployment-k8s-helm/values.yaml:33]() |

### Security Context

The gateway runs with a specific `fsGroup` to allow writing to persistent storage (such as filesystem object storage) while maintaining a non-root security posture.

```yaml
securityContext:
  fsGroup: 2000
```

**Sources:** [examples/production-deployment-k8s-helm/values.yaml:54-56](), [examples/production-deployment-k8s-helm/templates/gateway.yaml:25-28]()

## Database and External Dependencies

TensorZero requires ClickHouse for its observability features. In a Kubernetes context, the Helm chart expects these to be provided externally or via a separate operator.

### ClickHouse Integration

The gateway connects to ClickHouse using the `TENSORZERO_CLICKHOUSE_URL` environment variable, which is typically injected from a Kubernetes Secret named `tensorzero-secret`.

```mermaid
sequenceDiagram
    participant G as Gateway Pod
    participant S as Secret: tensorzero-secret
    participant CH as ClickHouse Service
    
    G->>S: Read TENSORZERO_CLICKHOUSE_URL
    G->>CH: Connect & Write Observability Data
    Note over G,CH: Native/HTTP Protocol (8123)
```

**Database Connection Flow**

The gateway performs migrations on startup to ensure the ClickHouse schema is up to date. In the Helm chart, the connection string points to the internal service URL of the ClickHouse cluster.

**Sources:** [examples/production-deployment-k8s-helm/values.yaml:35-41](), [examples/production-deployment-k8s-helm/README.md:43-50]()

## UI Deployment Configuration

The UI is an optional component that provides a dashboard for monitoring and managing TensorZero. It can be toggled via the `ui.deploy` value.

### UI to Gateway Communication

The UI requires the `TENSORZERO_GATEWAY_URL` to be set so it can proxy requests to the gateway API for fetching inference logs and metrics.

| Variable | Description | Source |
|----------|-------------|--------|
| `TENSORZERO_GATEWAY_URL` | Internal service URL of the gateway | [examples/production-deployment-k8s-helm/values.yaml:103-104]() |
| `replicaCount` | Number of UI instances | [examples/production-deployment-k8s-helm/values.yaml:85]() |

**Sources:** [examples/production-deployment-k8s-helm/templates/ui.yaml:1-5](), [examples/production-deployment-k8s-helm/values.yaml:83-105]()

## Monitoring and Metrics

The Helm chart includes support for metrics scraping via the Prometheus Operator.

### Metrics Configuration

When `monitoring.metrics.enabled` is set to `true`, the chart can be extended to create a `ServiceMonitor` for the gateway.

| Setting | Default | Description |
|---------|---------|-------------|
| `enabled` | `false` | Enable ServiceMonitor creation |
| `interval` | `30s` | Scrape frequency |
| `labels` | `{}` | Additional labels for Prometheus discovery |

**Sources:** [examples/production-deployment-k8s-helm/values.yaml:6-15](), [examples/production-deployment-k8s-helm/templates/_helpers.tpl:60-64]()

## Persistence Configuration

While the gateway is largely stateless, persistence can be enabled for local file-based object storage.

### Persistent Volume Claims

The chart supports creating a `PersistentVolumeClaim` (PVC) that is mounted to `/app/storage`. This is enabled by setting `persistence.enabled: true`.

```yaml
persistence:
  enabled: false
  size: 10Gi
  accessModes:
    - ReadWriteOnce
  mountPath: /app/storage
```

**Sources:** [examples/production-deployment-k8s-helm/values.yaml:143-150](), [examples/production-deployment-k8s-helm/templates/pvc.yaml:1-24]()

## Deployment Best Practices

### Resource Management

Production deployments should specify CPU and memory limits to prevent pod eviction and ensure predictable performance. The default values are tuned for a standard production load.

| Component | CPU Limit | Memory Limit | Source |
|-----------|-----------|--------------|--------|
| Gateway | `2000m` | `4096Mi` | [examples/production-deployment-k8s-helm/values.yaml:47-49]() |
| UI | `1000m` | `1024Mi` | [examples/production-deployment-k8s-helm/values.yaml:107-109]() |

### Configuration Management

The `tensorzero.toml` configuration is managed via a `ConfigMap`. To trigger a rolling update of the pods when the configuration changes, the deployment templates include a checksum annotation:

```yaml
annotations:
  checksum/config: {{ toYaml .Values.configMap | sha256sum }}
```

**Sources:** [examples/production-deployment-k8s-helm/templates/gateway.yaml:16-17](), [examples/production-deployment-k8s-helm/templates/ui.yaml:17-18]()

---

# Page: Configuration Management

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/gateway/src/cli.rs](crates/gateway/src/cli.rs)
- [crates/tensorzero-core/src/config/mod.rs](crates/tensorzero-core/src/config/mod.rs)
- [crates/tensorzero-core/src/config/path.rs](crates/tensorzero-core/src/config/path.rs)
- [crates/tensorzero-core/src/config/span_map.rs](crates/tensorzero-core/src/config/span_map.rs)
- [crates/tensorzero-core/src/config/tests.rs](crates/tensorzero-core/src/config/tests.rs)
- [crates/tensorzero-core/src/config/unwritten.rs](crates/tensorzero-core/src/config/unwritten.rs)
- [crates/tensorzero-core/src/db/postgres/file_writes.rs](crates/tensorzero-core/src/db/postgres/file_writes.rs)
- [crates/tensorzero-core/src/db/postgres/function_config_writes.rs](crates/tensorzero-core/src/db/postgres/function_config_writes.rs)
- [crates/tensorzero-core/src/db/postgres/stored_config_writes.rs](crates/tensorzero-core/src/db/postgres/stored_config_writes.rs)
- [crates/tensorzero-core/tests/e2e/db/config_queries.rs](crates/tensorzero-core/tests/e2e/db/config_queries.rs)
- [crates/tensorzero-node/lib/bindings/ResolvedTomlPathDirectory.ts](crates/tensorzero-node/lib/bindings/ResolvedTomlPathDirectory.ts)
- [docs/deployment/clickhouse.mdx](docs/deployment/clickhouse.mdx)
- [docs/deployment/postgres.mdx](docs/deployment/postgres.mdx)
- [docs/gateway/create-a-prompt-template.mdx](docs/gateway/create-a-prompt-template.mdx)
- [docs/observability/query-historical-inferences.mdx](docs/observability/query-historical-inferences.mdx)
- [docs/operations/centralize-auth-rate-limits-and-more.mdx](docs/operations/centralize-auth-rate-limits-and-more.mdx)
- [docs/operations/enforce-custom-rate-limits.mdx](docs/operations/enforce-custom-rate-limits.mdx)
- [docs/operations/export-opentelemetry-traces.mdx](docs/operations/export-opentelemetry-traces.mdx)
- [docs/operations/organize-your-configuration.mdx](docs/operations/organize-your-configuration.mdx)
- [docs/operations/set-up-auth-for-tensorzero.mdx](docs/operations/set-up-auth-for-tensorzero.mdx)
- [examples/docs/guides/gateway/create-a-prompt-template/README.md](examples/docs/guides/gateway/create-a-prompt-template/README.md)
- [examples/docs/guides/gateway/create-a-prompt-template/pyproject.toml](examples/docs/guides/gateway/create-a-prompt-template/pyproject.toml)
- [examples/docs/guides/gateway/create-a-prompt-template/uv.lock](examples/docs/guides/gateway/create-a-prompt-template/uv.lock)
- [examples/docs/guides/observability/query-historical-inferences/docker-compose.yml](examples/docs/guides/observability/query-historical-inferences/docker-compose.yml)
- [examples/docs/guides/operations/centralize-auth-rate-limits-and-more/auth/README.md](examples/docs/guides/operations/centralize-auth-rate-limits-and-more/auth/README.md)
- [examples/docs/guides/operations/centralize-auth-rate-limits-and-more/auth/inference.sh](examples/docs/guides/operations/centralize-auth-rate-limits-and-more/auth/inference.sh)
- [examples/docs/guides/operations/centralize-auth-rate-limits-and-more/dynamic-credentials/inference.sh](examples/docs/guides/operations/centralize-auth-rate-limits-and-more/dynamic-credentials/inference.sh)
- [examples/docs/guides/operations/centralize-auth-rate-limits-and-more/simple/inference.sh](examples/docs/guides/operations/centralize-auth-rate-limits-and-more/simple/inference.sh)
- [examples/docs/guides/operations/enforce-custom-rate-limits/postgres/docker-compose.yml](examples/docs/guides/operations/enforce-custom-rate-limits/postgres/docker-compose.yml)
- [examples/docs/guides/operations/enforce-custom-rate-limits/postgres/uv.lock](examples/docs/guides/operations/enforce-custom-rate-limits/postgres/uv.lock)
- [examples/docs/guides/operations/enforce-custom-rate-limits/valkey-redis/docker-compose.yml](examples/docs/guides/operations/enforce-custom-rate-limits/valkey-redis/docker-compose.yml)
- [examples/docs/guides/operations/enforce-custom-rate-limits/valkey-redis/uv.lock](examples/docs/guides/operations/enforce-custom-rate-limits/valkey-redis/uv.lock)
- [examples/docs/guides/operations/organize-your-configuration/README.md](examples/docs/guides/operations/organize-your-configuration/README.md)
- [examples/docs/guides/operations/track-usage-and-cost/openai_sdk.py](examples/docs/guides/operations/track-usage-and-cost/openai_sdk.py)
- [examples/guides/opentelemetry-otlp/README.md](examples/guides/opentelemetry-otlp/README.md)
- [examples/guides/opentelemetry-otlp/config/tensorzero.toml](examples/guides/opentelemetry-otlp/config/tensorzero.toml)
- [examples/guides/opentelemetry-otlp/docker-compose.yml](examples/guides/opentelemetry-otlp/docker-compose.yml)
- [examples/guides/opentelemetry-otlp/jaeger-config.yaml](examples/guides/opentelemetry-otlp/jaeger-config.yaml)

</details>



## Purpose and Scope

This document describes how TensorZero manages configuration through the `tensorzero.toml` file and related systems. Configuration is the single source of truth for system behavior, defining models, functions, variants, metrics, tools, evaluations, and gateway settings. This page covers configuration loading, validation, hot-reloading, multi-file support, and snapshot management.

For details on specific configuration sections, see [Gateway Configuration Reference](docs/gateway/configuration-reference.mdx). For experimentation configuration, see page 4.5. For evaluation configuration, see page 10.1.

## Configuration File Structure

TensorZero uses TOML as its configuration format. The configuration file consists of several major sections, each controlling a different aspect of the system.

### Configuration Sections

| Section | Purpose | Required |
|---------|---------|----------|
| `[gateway]` | Gateway behavior, auth, observability, timeouts | No |
| `[clickhouse]` | ClickHouse database settings | No |
| `[postgres]` | PostgreSQL database settings | No |
| `[models.*]` | Model definitions and provider routing | Yes (if using functions) |
| `[model_providers.*]` | Default credentials for provider types | No |
| `[embedding_models.*]` | Embedding model configurations | No |
| `[functions.*]` | Function definitions (chat or JSON) | Yes |
| `[variants.*]` | Variant implementations for functions | Yes |
| `[tools.*]` | Static tool configurations | No |
| `[metrics.*]` | Feedback metric definitions | No |
| `[evaluations.*]` | Evaluation test suite definitions | No |
| `[rate_limiting.*]` | Rate limiting policies | No |
| `[object_storage]` | Object storage configuration | No |
| `[autopilot]` | Autopilot system settings | No |

**Title: Configuration Section Hierarchy**

```mermaid
graph TB
    Config["Config<br/>(tensorzero.toml)"]
    
    Config --> Gateway["[gateway]<br/>GatewayConfig"]
    Config --> CH["[clickhouse]<br/>ClickHouseConfig"]
    Config --> PG["[postgres]<br/>PostgresConfig"]
    Config --> Models["[models.*]<br/>ModelTable"]
    Config --> EmbedModels["[embedding_models.*]<br/>EmbeddingModelTable"]
    Config --> Functions["[functions.*]<br/>HashMap<String, FunctionConfig>"]
    Config --> Metrics["[metrics.*]<br/>HashMap<String, MetricConfig>"]
    Config --> Tools["[tools.*]<br/>HashMap<String, StaticToolConfig>"]
    Config --> Evals["[evaluations.*]<br/>HashMap<String, EvaluationConfig>"]
    Config --> RateLimit["[rate_limiting.*]<br/>RateLimitingConfig"]
    Config --> ObjectStore["[object_storage]<br/>ObjectStoreInfo"]
    Config --> Autopilot["[autopilot]<br/>AutopilotConfig"]
    
    Models --> Routing["routing: Vec<Arc<str>>"]
    Models --> Providers["providers: HashMap<Arc<str>, ModelProvider>"]
    
    Functions --> FnVariants["variants: BTreeMap<String, VariantInfo>"]
    Functions --> FnTools["tools: Vec<String>"]
    
    Gateway --> Auth["auth.enabled"]
    Gateway --> Observability["observability.*"]
    Gateway --> Relay["relay.*"]
    Gateway --> Metrics2["metrics.*"]
    Gateway --> Export["export.otlp.*"]
```

Sources: [crates/tensorzero-core/src/config/mod.rs:149-170](), [crates/tensorzero-core/src/config/mod.rs:99-106]()

## Configuration Loading Process

Configuration loading transforms the raw TOML file(s) into validated runtime structures. The process involves multiple stages: parsing, path resolution, deserialization, validation, and initialization.

### Uninitialized to Initialized Transformation

Configuration loading uses a two-phase approach. First, TOML is deserialized into "uninitialized" types (e.g., `UninitializedConfig`, `UninitializedModelConfig`, `UninitializedVariantConfig`). These types store raw configuration values without validation or cross-references resolved.

Second, each uninitialized type is transformed into its initialized counterpart through an async `load()` method. This phase:

- Validates credentials and resolves credential locations.
- Compiles templates and JSON schemas using `MiniJinja`.
- Resolves cross-references between config sections.
- Validates timeouts against global limits.
- Initializes provider connections.

**Title: Two-Phase Configuration Loading**

```mermaid
graph LR
    subgraph "Phase 1: Deserialization"
        TOML["TOML DeTable"]
        Uninit["UninitializedConfig"]
        
        TOML --> Uninit
        
        UninitModel["UninitializedModelConfig"]
        UninitFunction["UninitializedFunctionConfig"]
        UninitVariant["UninitializedVariantInfo"]
        
        Uninit --> UninitModel
        Uninit --> UninitFunction
        Uninit --> UninitVariant
    end
    
    subgraph "Phase 2: Initialization"
        InitModel["ModelConfig"]
        InitFunction["FunctionConfig"]
        InitVariant["VariantInfo"]
        
        UninitModel -->|"load() async"| InitModel
        UninitFunction -->|"load() async"| InitFunction
        UninitVariant -->|"load() async"| InitVariant
        
        InitModel --> ValidateCreds["Validate credentials<br/>Resolve API keys"]
        InitFunction --> CompileTemplates["Compile templates<br/>Parse JSON schemas"]
        InitVariant --> ValidateRefs["Validate model refs<br/>Check timeouts"]
    end
    
    subgraph "Phase 3: Final Config"
        FinalConfig["Config"]
        
        InitModel --> FinalConfig
        InitFunction --> FinalConfig
        InitVariant --> FinalConfig
        
        FinalConfig --> Hash["Compute snapshot hash"]
    end
```

Sources: [crates/tensorzero-core/src/config/mod.rs:149-170](), [crates/tensorzero-core/src/config/mod.rs:65-75](), [crates/tensorzero-core/src/config/mod.rs:45-64]()

### Template Path Resolution

Templates referenced in the configuration can use relative paths. During the path remapping phase, relative paths are resolved to absolute paths based on the location of the TOML file containing the reference.

The system uses `ResolvedTomlPathData` and `ResolvedTomlPathDirectory` types to store both the absolute path and the original file contents (for templates). This allows templates to be included in configuration snapshots without external file dependencies.

```mermaid
graph TB
    ConfigFile["config/tensorzero.toml"]
    Template1["config/templates/user.minijinja"]
    Template2["config/templates/system.minijinja"]
    
    ConfigFile --> Parse["Parse TOML<br/>Extract template paths"]
    Parse --> Relative["user_template = 'templates/user.minijinja'<br/>system_template = 'templates/system.minijinja'"]
    
    Relative --> Resolve["resolve_toml_relative_paths<br/>Uses SpanMap to find base path"]
    
    Resolve --> Absolute1["ResolvedTomlPathData<br/>path: /abs/path/config/templates/user.minijinja<br/>contents: file contents"]
    Resolve --> Absolute2["ResolvedTomlPathData<br/>path: /abs/path/config/templates/system.minijinja<br/>contents: file contents"]
    
    Template1 -.->|"Read contents"| Absolute1
    Template2 -.->|"Read contents"| Absolute2
    
    Absolute1 --> ChatConfig["ChatCompletionConfig<br/>user_template: PathWithContents"]
    Absolute2 --> ChatConfig
```

Sources: [crates/tensorzero-core/src/config/path.rs:26-42](), [crates/tensorzero-core/src/config/path.rs:43-94](), [crates/tensorzero-core/src/config/mod.rs:46-48]()

## Config-in-Database (Database Mode)

In addition to file-based configuration, TensorZero supports storing and loading configuration directly from a PostgreSQL database. This is essential for the UI and Autopilot systems to manage configuration programmatically.

### Rehydration

The "rehydration" process converts stored configuration types (from the `tensorzero-stored-config` crate) back into the `Uninitialized*` types that the core `load()` pipeline consumes. This allows the system to treat database-sourced configuration exactly like file-sourced configuration once it has been fetched.

Key rehydration functions include:
- `rehydrate_function`: Converts `StoredFunctionConfig` to `UninitializedFunctionConfig`.
- `rehydrate_variant`: Converts `StoredVariantVersionConfig` to `UninitializedVariantInfo`.
- `rehydrate_tool`: Converts `StoredToolConfig` to `UninitializedToolConfig`.

**Title: Code Entity Space: Rehydration Logic**

```mermaid
graph LR
    Stored["tensorzero_stored_config<br/>Stored* Types"]
    Rehydrate["tensorzero_core::config::rehydrate<br/>Rehydration Functions"]
    Uninit["tensorzero_core::config<br/>Uninitialized* Types"]

    Stored -->|"rehydrate_function()"| Rehydrate
    Stored -->|"rehydrate_variant()"| Rehydrate
    Stored -->|"rehydrate_tool()"| Rehydrate
    
    Rehydrate -->|"returns"| Uninit
```

Sources: [crates/tensorzero-core/src/config/rehydrate.rs:17-19](), [crates/tensorzero-core/src/config/rehydrate.rs:177-186]()

### Persistence and Writes

The system uses specialized modules in `tensorzero_core::db::postgres` to manage configuration persistence. The `write_stored_config` function handles the bulk insertion of a full configuration into the database.

Before writing, the system validates the configuration using `Config::load_from_uninitialized` [crates/tensorzero-core/src/db/postgres/stored_config_writes.rs:77-77](). It also acquires a global `config_editor` advisory lock to serialize concurrent writes [crates/tensorzero-core/src/db/postgres/stored_config_writes.rs:87-87]().

Sources: [crates/tensorzero-core/src/db/postgres/stored_config_writes.rs:41-62](), [crates/tensorzero-core/src/db/postgres/stored_config_writes.rs:64-130]()

## Configuration Snapshots

Configuration snapshots provide a durable record of the exact configuration used during inference. Snapshots are stored in ClickHouse and referenced by all inference records via a `SnapshotHash`.

### Snapshot Loading

Snapshots can be loaded to reproduce the exact runtime configuration used for a past inference. The system uses a `SnapshotHash` (SHA-256) to identify unique configuration states.

**Title: Snapshot Round-Trip**

```mermaid
graph LR
    subgraph "Save Path"
        Config1["Config"]
        Config1 --> ToStored["Convert to StoredConfig"]
        ToStored --> Serialize["Serialize to TOML"]
        Serialize --> DB1["Store in ClickHouse"]
    end
    
    subgraph "Load Path"
        DB2["Load from ClickHouse"]
        DB2 --> Deserialize["Deserialize TOML to StoredConfig"]
        Deserialize --> Migrate["Apply field migrations"]
        Migrate --> ToUninit["Convert to UninitializedConfig"]
        ToUninit --> LoadAsync["Run async load()"]
        LoadAsync --> Config2["Config (restored)"]
    end
    
    DB1 -.->|"Same hash"| DB2
```

Sources: [crates/tensorzero-core/src/config/snapshot.rs:1-50](), [crates/tensorzero-core/src/config/mod.rs:166-166]()

## Hot-Reloading

TensorZero supports hot-reloading configuration without restarting the gateway. This enables zero-downtime updates to prompts, model routing, and experimentation weights.

All inference requests hold an `Arc<Config>` reference [crates/tensorzero-core/src/config/mod.rs:149-170](). Even during reload, in-flight requests continue using the old configuration until completion. New requests use the new configuration.

## Validation and Error Handling

Configuration validation occurs at multiple stages. If an error occurs during loading from the database, the system captures it in a `ConfigLoadingError` rather than panicking, allowing the UI to display the error to operators.

### ConfigLoadingError Structure

The `ConfigLoadingError` struct preserves context for debugging:
- `kind`: Type of item (e.g., "function", "model").
- `name`: Name of the broken item.
- `error`: Human-readable description of the failure.
- `raw_toml`: A best-effort TOML fragment of the raw stored config for copy/paste debugging.

Sources: [crates/tensorzero-core/src/config/mod.rs:128-142]()

## Credential Management

TensorZero supports various credential resolution strategies, allowing API keys to be sourced from environment variables, dynamic request headers, or cloud provider metadata services (SDK mode).

**Title: Credential Resolution Flow**

```mermaid
graph TB
    ProviderConfig["Model Provider Config<br/>api_key_location"]
    
    ProviderConfig --> Parse["Parse credential location"]
    
    Parse --> Env["Env<br/>(VAR_NAME)"]
    Parse --> Dynamic["Dynamic<br/>(key_name)"]
    Parse --> SDK["Sdk"]
    
    Env --> EnvResolve["Resolve at startup"]
    Dynamic --> DynamicResolve["Resolve at request time"]
    SDK --> SDKResolve["Resolve at request time"]
```

Sources: [crates/tensorzero-core/src/model.rs:63-65](), [crates/tensorzero-core/src/model_table.rs:65-65]()

## Multi-File Support and Globbing

TensorZero allows splitting configuration into multiple TOML files. Users can specify a glob pattern (e.g., `--config-file "config/**/*.toml"`) to load all matching files [docs/operations/organize-your-configuration.mdx:24-24]().

The `merge_tomls` function handles the recursive merging of these files [crates/tensorzero-core/src/config/path.rs:127-167](). It ensures that duplicate keys across different files (except for tables which are merged) result in a configuration error. The `SpanMap` is used during this process to track which file each key originated from, ensuring accurate error messages [crates/tensorzero-core/src/config/path.rs:147-154]().

Sources: [crates/tensorzero-core/src/config/path.rs:127-190](), [docs/operations/organize-your-configuration.mdx:16-37]()

## Rate Limiting Configuration

Rate limits are defined in the `[[rate_limiting.rules]]` section. Each rule consists of:
- **Resources**: `model_inferences`, `tokens`, or `cost` over a time window (e.g., `model_inferences_per_day`) [docs/operations/enforce-custom-rate-limits.mdx:33-55]().
- **Scope**: Targeted limits based on `tags` or `api_key_public_id` [docs/operations/enforce-custom-rate-limits.mdx:74-110]().
- **Priority**: Higher priority numbers override lower ones [docs/operations/enforce-custom-rate-limits.mdx:195-198]().

Sources: [crates/tensorzero-core/src/config/mod.rs:6-6](), [docs/operations/enforce-custom-rate-limits.mdx:8-13]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-fixtures-container.yml](.github/workflows/build-fixtures-container.yml)
- [.github/workflows/build-gateway-container.yml](.github/workflows/build-gateway-container.yml)
- [.github/workflows/build-gateway-e2e-container.yml](.github/workflows/build-gateway-e2e-container.yml)
- [.github/workflows/build-live-tests-container.yml](.github/workflows/build-live-tests-container.yml)
- [.github/workflows/build-mock-provider-api-container.yml](.github/workflows/build-mock-provider-api-container.yml)
- [.github/workflows/build-provider-proxy-container.yml](.github/workflows/build-provider-proxy-container.yml)
- [.github/workflows/build-ui-container.yml](.github/workflows/build-ui-container.yml)
- [.github/workflows/general.yml](.github/workflows/general.yml)
- [.github/workflows/ui-tests-e2e.yml](.github/workflows/ui-tests-e2e.yml)
- [.github/workflows/ui-tests.yml](.github/workflows/ui-tests.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [examples/integrations/openai-codex/README.md](examples/integrations/openai-codex/README.md)
- [ui/Dockerfile](ui/Dockerfile)
- [ui/entrypoint.sh](ui/entrypoint.sh)
- [ui/fixtures/Dockerfile.unit](ui/fixtures/Dockerfile.unit)

</details>



This guide provides an overview of TensorZero's development infrastructure, testing strategy, and contribution workflows. It is intended for contributors who want to understand how to build, test, and submit changes to the TensorZero codebase.

For detailed documentation on:
- Testing infrastructure and test profiles → see [Testing Infrastructure](#13.1)
- CI/CD pipelines and automation → see [CI/CD Pipeline](#13.2)
- Setting up your development environment → see [Contributing Guide](#13.3)

## Development Workflow Overview

TensorZero uses a comprehensive development workflow that integrates local testing, automated CI/CD, and multi-environment validation. The workflow is designed to catch issues early and ensure code quality before merging.

```mermaid
flowchart TB
    Dev["Developer<br/>Local Machine"]
    PreCommit["pre-commit hooks<br/>.pre-commit-config.yaml"]
    LocalTests["Local Testing<br/>cargo test-unit<br/>cargo test-e2e"]
    Push["Push to GitHub"]
    GHA["GitHub Actions<br/>.github/workflows/general.yml"]
    MergeQueue["Merge Queue<br/>Additional Validation"]
    
    Dev -->|"git commit"| PreCommit
    PreCommit -->|"All hooks pass"| Push
    PreCommit -->|"Failures"| Dev
    Dev -->|"Manual testing"| LocalTests
    LocalTests -->|"Failures"| Dev
    Push --> GHA
    GHA -->|"Merge queue"| MergeQueue
    
    subgraph "Pre-commit Validation"
        PreCommit
    end
    
    subgraph "CI/CD Pipeline"
        GHA
        MergeQueue
    end
```

**Sources:** [.pre-commit-config.yaml:1-31](), [.github/workflows/general.yml:1-50]()

## Testing Architecture

TensorZero employs a multi-layered testing strategy with different test profiles for different scenarios. Tests are organized using `cargo-nextest` with custom profiles and aliases defined for various environments.

### Test Hierarchy

```mermaid
graph TB
    AllTests["All Tests"]
    
    UnitTests["Unit Tests<br/>cargo test-unit"]
    E2ETests["E2E Tests<br/>cargo test-e2e"]
    ClickHouseTests["ClickHouse Tests<br/>detect-changes filter"]
    UITests["UI Tests<br/>pnpm ui:test"]
    
    AllTests --> UnitTests
    AllTests --> E2ETests
    AllTests --> ClickHouseTests
    AllTests --> UITests
    
    UnitTests -->|"No network"| LibTests["Library Tests"]
    E2ETests -->|"Requires"| DB["Postgres or ClickHouse"]
    ClickHouseTests -->|"Matrix"| CHVersions["Multiple ClickHouse<br/>versions: lts, latest"]
    
    subgraph "Test Execution"
        UnitTests
        E2ETests
        UITests
    end
```

**Sources:** [CONTRIBUTING.md:103-192](), [.github/workflows/general.yml:48-74](), [.github/workflows/ui-tests.yml:31-33]()

### Test Commands and Aliases

The codebase defines several standard commands for running different test suites:

| Command | Purpose |
|-------|---------|
| `cargo test-unit` | Library and binary unit tests, no network required [CONTRIBUTING.md:105-109]() |
| `cargo test-e2e` | End-to-end tests requiring a running gateway and database [CONTRIBUTING.md:127-130]() |
| `cargo run-e2e` | Launch the gateway in testing mode for E2E validation [CONTRIBUTING.md:121-125]() |
| `pnpm ui:test` | Runs the UI test suite against a live gateway and Postgres [`.github/workflows/ui-tests.yml:132-136`]() |
| `uv run pytest` | Runs Python client tests [CONTRIBUTING.md:173-175]() |

**Sources:** [CONTRIBUTING.md:105-175](), [.github/workflows/ui-tests.yml:132-136]()

## Test Environment Setup

TensorZero uses Docker Compose to orchestrate test dependencies, including databases and mock providers.

### E2E Test Environment

```mermaid
graph TB
    TestRunner["Test Runner<br/>cargo / pnpm / pytest"]
    Gateway["Gateway Container<br/>tensorzero/gateway-dev"]
    ClickHouse["ClickHouse<br/>clickhouse:lts or latest"]
    MockProvider["Mock Provider API<br/>tensorzero/mock-provider-api"]
    Fixtures["Fixtures Container<br/>tensorzero/fixtures"]
    UI["UI Container<br/>tensorzero/ui-dev"]
    
    TestRunner -->|"HTTP requests"| Gateway
    Gateway --> ClickHouse
    Gateway -->|"Mock mode"| MockProvider
    
    Fixtures -->|"Load test data"| ClickHouse
    UI -->|"Observability"| ClickHouse
    
    subgraph "Test Dependencies"
        Gateway
        ClickHouse
        MockProvider
        Fixtures
        UI
    end
```

**Sources:** [.github/workflows/ui-tests-e2e.yml:62-87](), [.github/workflows/ui-tests.yml:110-131]()

### Fixture Loading Process

Test fixtures are managed via a dedicated `fixtures` container. The process involves:

1. Starting core dependencies (ClickHouse, Mock Provider) [.github/workflows/ui-tests.yml:129-130]().
2. Running the `fixtures` container to apply SQL and data migrations.
3. Using environment variables like `TENSORZERO_DOWNLOAD_FIXTURES_WITHOUT_CREDENTIALS` to handle public vs private data access [.github/workflows/ui-tests-e2e.yml:182-182]().
4. Setting up a local mock provider to simulate LLM responses without external network calls [.github/workflows/ui-tests-e2e.yml:119-121]().

**Sources:** [.github/workflows/ui-tests-e2e.yml:164-183](), [.github/workflows/ui-tests.yml:110-131]()

## CI/CD Pipeline Architecture

TensorZero uses GitHub Actions for comprehensive validation. Workflows are modularized using `workflow_call`.

### GitHub Actions Workflow

The primary checks are defined in [.github/workflows/general.yml](). Key jobs include:

| Job Name | Purpose |
|----------|---------|
| `check-version-consistency` | Validates version parity across Cargo.toml and Dockerfiles [.github/workflows/general.yml:75-94]() |
| `check-if-edited-then-edit` | Validates markers requiring coordinated multi-file edits [.github/workflows/general.yml:98-124]() |
| `check-docker-compose-commit` | Validates all docker-compose files with freshly built images [.github/workflows/general.yml:128-175]() |
| `ui-tests` | Matrix of UI tests across ClickHouse versions [.github/workflows/ui-tests.yml:25-33]() |
| `build-gateway-container` | Builds the development gateway image [.github/workflows/build-gateway-container.yml:12-50]() |
| `build-ui-container` | Builds the development UI image [.github/workflows/build-ui-container.yml:12-50]() |

**Sources:** [.github/workflows/general.yml:1-175](), [.github/workflows/ui-tests.yml:1-33]()

## Container Build Process

TensorZero uses multi-stage Docker builds to optimize for development and production.

### UI Container Build Stages

The UI Dockerfile [ui/Dockerfile:1-113]() implements a sophisticated build pipeline:

1. **base**: Sets up Node.js 24 and `pnpm` [ui/Dockerfile:6-9]().
2. **dependencies-env**: Separates `development` and `production` dependency installation [ui/Dockerfile:12-33]().
3. **tensorzero-node-build-env**: A Rust-based stage that compiles the NAPI-RS bindings for Node.js [ui/Dockerfile:36-50]().
4. **build-env**: Combines the Node source with the compiled Rust bindings to run the UI build [ui/Dockerfile:53-70]().
5. **ui (final)**: The runtime image containing only production assets and the built application [ui/Dockerfile:73-113]().

**Sources:** [ui/Dockerfile:1-113]()

## Pre-commit Hooks

The project enforces strict quality standards via `pre-commit` [.pre-commit-config.yaml:1-193]().

Key hooks include:
- **Rust**: `cargo-fmt`, `cargo-clippy`, and `cargo-deny` for security/license checks [.pre-commit-config.yaml:34-53]().
- **UI/Node**: `oxfmt` for formatting and `eslint`/`tsc` for linting and type checking across `ui`, `openai-node`, and `tensorzero-node` [.pre-commit-config.yaml:55-166]().
- **Python**: `ruff` for linting/formatting and `nb-clean` for cleaning Jupyter notebooks [.pre-commit-config.yaml:168-181]().
- **Helm**: `helm-schema` to validate Kubernetes values [.pre-commit-config.yaml:182-192]().

**Sources:** [.pre-commit-config.yaml:1-193]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildkite/pipeline.yml](.buildkite/pipeline.yml)
- [.github/workflows/cancel-on-status-failure.yml](.github/workflows/cancel-on-status-failure.yml)
- [.github/workflows/cancel-stale-merge-queue.yml](.github/workflows/cancel-stale-merge-queue.yml)
- [.github/workflows/db-only-boot-e2e.yml](.github/workflows/db-only-boot-e2e.yml)
- [.github/workflows/dispatch-autopilot-e2e.yml](.github/workflows/dispatch-autopilot-e2e.yml)
- [.github/workflows/dummy.yml](.github/workflows/dummy.yml)
- [.github/workflows/security.yml](.github/workflows/security.yml)
- [.github/workflows/slash-command-autopilot-e2e.yml](.github/workflows/slash-command-autopilot-e2e.yml)
- [.github/workflows/slash-command-check-fork.yml](.github/workflows/slash-command-check-fork.yml)
- [.github/workflows/slash-command-dispatch.yml](.github/workflows/slash-command-dispatch.yml)
- [ci/README.md](ci/README.md)
- [ci/buildkite/test-clickhouse-cloud.sh](ci/buildkite/test-clickhouse-cloud.sh)
- [ci/check-all-general-jobs-passed.sh](ci/check-all-general-jobs-passed.sh)
- [ci/delete-clickhouse-dbs.sh](ci/delete-clickhouse-dbs.sh)
- [crates/.config/nextest.toml](crates/.config/nextest.toml)
- [crates/tensorzero-core/tests/e2e/best_of_n.rs](crates/tensorzero-core/tests/e2e/best_of_n.rs)
- [crates/tensorzero-core/tests/e2e/config-in-db/tensorzero.functions.basic_test.toml](crates/tensorzero-core/tests/e2e/config-in-db/tensorzero.functions.basic_test.toml)
- [crates/tensorzero-core/tests/e2e/config-in-db/tensorzero.functions.toml](crates/tensorzero-core/tests/e2e/config-in-db/tensorzero.functions.toml)
- [crates/tensorzero-core/tests/e2e/config/tensorzero.functions.basic_test.toml](crates/tensorzero-core/tests/e2e/config/tensorzero.functions.basic_test.toml)
- [crates/tensorzero-core/tests/e2e/config/tensorzero.functions.dynamic_json.toml](crates/tensorzero-core/tests/e2e/config/tensorzero.functions.dynamic_json.toml)
- [crates/tensorzero-core/tests/e2e/config/tensorzero.functions.json_math.toml](crates/tensorzero-core/tests/e2e/config/tensorzero.functions.json_math.toml)
- [crates/tensorzero-core/tests/e2e/config/tensorzero.functions.json_success.toml](crates/tensorzero-core/tests/e2e/config/tensorzero.functions.json_success.toml)
- [crates/tensorzero-core/tests/e2e/config/tensorzero.functions.toml](crates/tensorzero-core/tests/e2e/config/tensorzero.functions.toml)
- [crates/tensorzero-core/tests/e2e/config/tensorzero.functions.weather_helper.toml](crates/tensorzero-core/tests/e2e/config/tensorzero.functions.weather_helper.toml)
- [crates/tensorzero-core/tests/e2e/config/tensorzero.models.toml](crates/tensorzero-core/tests/e2e/config/tensorzero.models.toml)
- [crates/tensorzero-core/tests/e2e/db_only_boot/mod.rs](crates/tensorzero-core/tests/e2e/db_only_boot/mod.rs)
- [crates/tensorzero-core/tests/e2e/docker-compose.db-only-boot.yml](crates/tensorzero-core/tests/e2e/docker-compose.db-only-boot.yml)
- [crates/tensorzero-core/tests/e2e/providers/common.rs](crates/tensorzero-core/tests/e2e/providers/common.rs)
- [crates/tensorzero-core/tests/e2e/providers/fireworks.rs](crates/tensorzero-core/tests/e2e/providers/fireworks.rs)
- [crates/tensorzero-core/tests/e2e/providers/mistral.rs](crates/tensorzero-core/tests/e2e/providers/mistral.rs)
- [crates/tensorzero-core/tests/e2e/providers/openrouter.rs](crates/tensorzero-core/tests/e2e/providers/openrouter.rs)
- [crates/tensorzero-core/tests/e2e/providers/together.rs](crates/tensorzero-core/tests/e2e/providers/together.rs)
- [crates/tensorzero-core/tests/e2e/providers/xai.rs](crates/tensorzero-core/tests/e2e/providers/xai.rs)
- [crates/tensorzero-core/tests/e2e/tests.rs](crates/tensorzero-core/tests/e2e/tests.rs)
- [ui/fixtures/check-fixtures.sh](ui/fixtures/check-fixtures.sh)
- [ui/fixtures/docker-compose.e2e.ci.yml](ui/fixtures/docker-compose.e2e.ci.yml)
- [ui/fixtures/docker-compose.e2e.yml](ui/fixtures/docker-compose.e2e.yml)
- [ui/fixtures/docker-compose.ui.yml](ui/fixtures/docker-compose.ui.yml)
- [ui/fixtures/docker-compose.unit.yml](ui/fixtures/docker-compose.unit.yml)
- [ui/fixtures/docker-compose.yml](ui/fixtures/docker-compose.yml)
- [ui/fixtures/load_fixtures.sh](ui/fixtures/load_fixtures.sh)

</details>



## Purpose and Scope

This document describes TensorZero's comprehensive testing infrastructure, including test framework configuration, end-to-end (E2E) test environments, provider testing patterns, fixture management, and CI/CD integration. The testing infrastructure ensures reliability across 15+ LLM providers, multiple database backends (ClickHouse, PostgreSQL), and various deployment configurations.

For information about the evaluation system for testing model variants, see [Evaluation Framework](#10.1). For details on optimization testing, see [Workflow Evaluations](#10.2).

## Test Framework Architecture

TensorZero uses `cargo-nextest` as its test runner, providing advanced features like test retries, timeout configuration, and parallelism control. The framework supports multiple test categories organized through nextest profiles defined in [crates/.config/nextest.toml:1-230]().

### Test Organization

```mermaid
graph TB
    subgraph "Test Categories"
        Unit["Unit Tests<br/>kind(lib)"]
        E2E["E2E Tests<br/>binary(e2e)"]
        Endpoints["Endpoint Tests<br/>test(endpoints::)"]
        Providers["Provider Tests<br/>test(providers::*)"]
        Batch["Batch Tests<br/>test(batch)"]
        ClickHouse["ClickHouse Tests<br/>test(clickhouse::)"]
        Evaluations["Evaluation Tests<br/>package(evaluations)"]
        Optimization["Optimization Tests<br/>binary(optimization-live)"]
        OptimizationMock["Mock Optimization<br/>binary(optimization-mock)"]
        ConfigEditing["Config Editing<br/>test(config_editing::)"]
    end
    
    subgraph "Nextest Profiles"
        DefaultProfile["default<br/>Excludes AWS/export tests"]
        E2EProfile["e2e<br/>Main E2E suite"]
        ClickHouseProfile["clickhouse<br/>ClickHouse matrix"]
        EndpointsProfile["endpoints<br/>Endpoint-only tests"]
        EvaluationsProfile["evaluations<br/>Evaluation suite"]
        LiveBatchProfile["live-batch<br/>Real batch tests"]
        MockBatchProfile["mock-batch<br/>Mock batch tests"]
        OptProfile["optimization<br/>Full optimization"]
        OptMockProfile["optimization-mock<br/>Mock optimization"]
        ConfigEditProfile["config-editing<br/>Mutates state, serial"]
    end
    
    Unit --> DefaultProfile
    E2E --> E2EProfile
    Endpoints --> EndpointsProfile
    ClickHouse --> ClickHouseProfile
    Evaluations --> EvaluationsProfile
    Batch --> LiveBatchProfile
    Batch --> MockBatchProfile
    Optimization --> OptProfile
    OptimizationMock --> OptMockProfile
    Providers --> E2EProfile
    ConfigEditing --> ConfigEditProfile
    
    subgraph "Retry Configuration"
        DefaultRetry["Default: 2 retries<br/>5s delay, jitter"]
        E2ERetry["E2E: 4 retries<br/>Exponential backoff"]
        ProviderRetry["Provider-specific<br/>Groq: 8 retries<br/>Azure: 8 retries"]
    end
    
    DefaultProfile --> DefaultRetry
    E2EProfile --> E2ERetry
    Providers --> ProviderRetry
    
    subgraph "Timeout Configuration"
        DefaultTimeout["Default: 10s slow"]
        E2ETimeout["E2E: 30s slow"]
        EvalTimeout["Evaluations: 30s slow"]
        OptTimeout["Optimization: 21600s"]
    end
    
    DefaultProfile --> DefaultTimeout
    E2EProfile --> E2ETimeout
    EvaluationsProfile --> EvalTimeout
    OptProfile --> OptTimeout
```

**Sources:** [crates/.config/nextest.toml:1-230]()

### Nextest Profile Configuration

The nextest configuration defines test execution behavior through profiles and overrides. Each profile specifies default filters, retry policies, and timeout settings.

| Profile | Default Filter | Use Case |
|---------|---------------|----------|
| `default` | Excludes AWS credential tests, binding exports, schema exports | Local development |
| `e2e` | Main suite excluding batch, ClickHouse-specific, optimization, evaluations | CI/CD main test job |
| `clickhouse` | `test(test_dummy_only) \| test(clickhouse::) \| (test(db::) & !test(postgres) & !test(valkey))` | ClickHouse version matrix |
| `config-editing`| `binary(e2e) and test(config_editing::)` | Tests that mutate gateway-wide config state (runs with `test-threads = 1`) |
| `db-only-boot` | `binary(e2e) and test(db_only_boot::)` | Boot from empty Postgres with `ENABLE_CONFIG_IN_DATABASE=true` |
| `evaluations` | `package(evaluations)` | Evaluation framework tests |
| `live-batch` | `test(batch) and not test(mock) and not test(postgres)` | Real batch inference tests |
| `cache` | `binary(e2e) and (test(cache::) \| test(valkey))` | Cache and Valkey-related tests |

**Sources:** [crates/.config/nextest.toml:3-108]()

## Provider Testing Framework

TensorZero implements a comprehensive provider testing framework in `crates/tensorzero-core/tests/e2e/providers/common.rs` that enforces a common set of tests across all 15+ LLM providers.

### Provider Test Generation

The framework uses the `generate_provider_tests!` macro to create consistent test cases across different backends.

```mermaid
graph TB
    subgraph "Test Definition Space"
        ProviderFunc["get_providers() in provider files<br/>(e.g. together.rs)"]
        TestProviders["E2ETestProviders struct"]
    end
    
    subgraph "Capability Groups"
        SimpleInference["simple_inference"]
        ToolUse["tool_use_inference"]
        JsonMode["json_mode_inference"]
        Reasoning["reasoning_inference"]
        DynamicCreds["inference_params_dynamic_credentials"]
    end
    
    subgraph "Code Implementation Space"
        GenerateMacro["generate_provider_tests! macro"]
        CommonHelpers["common.rs helper functions"]
        ProviderTrait["InferenceProvider trait impls"]
    end
    
    ProviderFunc --> TestProviders
    TestProviders --> SimpleInference
    TestProviders --> ToolUse
    TestProviders --> JsonMode
    
    SimpleInference --> GenerateMacro
    ToolUse --> GenerateMacro
    
    GenerateMacro --> CommonHelpers
    CommonHelpers --> ProviderTrait
```

**Sources:** [crates/tensorzero-core/tests/e2e/providers/common.rs:100-158](), [crates/tensorzero-core/tests/e2e/providers/together.rs:7-10]()

### E2ETestProviders Structure

The `E2ETestProviders` struct organizes test cases by capability, allowing providers to opt-in or opt-out of specific features by returning empty vectors for unsupported capabilities.

```rust
pub struct E2ETestProviders {
    pub simple_inference: Vec<E2ETestProvider>,
    pub reasoning_inference: Vec<E2ETestProvider>,
    pub inference_params_dynamic_credentials: Vec<E2ETestProvider>,
    pub tool_use_inference: Vec<E2ETestProvider>,
    pub json_mode_inference: Vec<E2ETestProvider>,
    pub image_inference: Vec<E2ETestProvider>,
    pub pdf_inference: Vec<E2ETestProvider>,
    pub embeddings: Vec<EmbeddingTestProvider>,
    // ... other capability vectors
}
```

**Sources:** [crates/tensorzero-core/tests/e2e/providers/common.rs:107-130]()

## Docker Test Environments

TensorZero provides multiple Docker Compose configurations for different testing scenarios, located in `ui/fixtures/` and `crates/tensorzero-core/tests/e2e/`.

### Service Orchestration

| Compose File | Purpose | Key Services |
|--------------|---------|--------------|
| `ui/fixtures/docker-compose.yml` | UI development with loaded data | `clickhouse`, `gateway`, `fixtures`, `postgres` |
| `ui/fixtures/docker-compose.e2e.yml` | E2E testing environment | `clickhouse`, `gateway`, `fixtures` (loads data) |
| `crates/tensorzero-core/tests/e2e/docker-compose.db-only-boot.yml` | Database-only config boot testing | `postgres`, `gateway` (no config file) |

**Sources:** [ui/fixtures/docker-compose.yml:4-101](), [ui/fixtures/docker-compose.e2e.yml:4-107](), [crates/tensorzero-core/tests/e2e/docker-compose.db-only-boot.yml:1-30]()

## Fixture Management

Fixture data is used to populate ClickHouse with realistic observability data for UI and analytics testing.

### Fixture Loading Data Flow

```mermaid
graph LR
    subgraph "Storage"
        R2["Cloudflare R2<br/>JSONL/Parquet"]
    end
    
    subgraph "Scripts"
        Download["download-small-fixtures.py"]
        Load["load_fixtures.sh"]
        Check["check-fixtures.sh"]
    end
    
    subgraph "Code Entities"
        CHClient["clickhouse-client"]
        TblJson["JsonInference Table"]
        TblChat["ChatInference Table"]
        TblEval["InferenceEvaluationRuns"]
    end
    
    R2 --> Download
    Download --> Load
    Load --> CHClient
    CHClient --> TblJson
    CHClient --> TblChat
    Load --"Backfill SQL"--> TblEval
    TblJson --> Check
    TblChat --> Check
```

**Sources:** [ui/fixtures/load_fixtures.sh:1-60](), [ui/fixtures/check-fixtures.sh:1-130]()

### Loading Process Implementation

1. **Truncation**: `load_fixtures.sh` dynamically queries all tables (excluding system and migration tables) and executes `TRUNCATE TABLE`.
2. **Download**: Uses `s5cmd` or Python scripts to fetch fixtures from R2.
3. **Insertion**: Uses `clickhouse-client` with `JSONEachRow` format for small fixtures and `Parquet` format for large ones.
4. **Backfill**: Executes a complex `INSERT INTO InferenceEvaluationRuns` query that mirrors production migrations to ensure consistency in the evaluation UI.

**Sources:** [ui/fixtures/load_fixtures.sh:18-100](), [ui/fixtures/load_fixtures.sh:61-100]()

## CI/CD Pipeline Infrastructure

The CI/CD pipeline, primarily defined in `.github/workflows/` and Buildkite scripts, manages environment setup and test execution.

### ClickHouse Cloud Testing

The `ci/buildkite/test-clickhouse-cloud.sh` script enables testing against real ClickHouse Cloud instances:

1. **Dynamic Discovery**: Queries ClickHouse Cloud API to find available service endpoints.
2. **Isolation**: Generates a unique database name with `openssl rand -hex 4` for every test run.
3. **Wake-up**: Sends a background `SELECT 1` request to wake up idle instances (which can take 4-5 minutes).
4. **Cleanup**: Uses a `trap cleanup_database EXIT` to ensure the ephemeral database is dropped even if tests fail.

**Sources:** [ci/buildkite/test-clickhouse-cloud.sh:3-67]()

### Job Pass Verification

The `ci/check-all-general-jobs-passed.sh` script is used to verify that all mandatory jobs in a workflow have succeeded before allowing a merge. It dynamically queries the GitHub API to find all jobs in the current run, excluding those in `ALLOWED_FAIL` (like `cargo-deny`) or `ALLOWED_SKIP` (under certain conditions).

**Sources:** [ci/check-all-general-jobs-passed.sh:13-144]()

### Test Timeout and Retries

Nextest is configured to handle the inherent flakiness and rate limits of LLM providers.

| Scenario | Configuration | Source |
|----------|---------------|--------|
| Provider Rate Limits | `test-groups` with `max-threads = 1` or `2` | [.config/nextest.toml:132-139]() |
| Provider Flakiness | `retries = 8` for Groq, Azure, SGLang | [.config/nextest.toml:171-205]() |
| Optimization Tests | `slow-timeout = 21600s` (6 hours) | [.config/nextest.toml:123-124]() |
| OTel Exports | `retries = 0` to detect lost spans | [.config/nextest.toml:141-147]() |

**Sources:** [crates/.config/nextest.toml:96-225]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/batch-completion-cron.yml](.github/workflows/batch-completion-cron.yml)
- [.github/workflows/build-fixtures-container.yml](.github/workflows/build-fixtures-container.yml)
- [.github/workflows/build-gateway-container.yml](.github/workflows/build-gateway-container.yml)
- [.github/workflows/build-gateway-e2e-container.yml](.github/workflows/build-gateway-e2e-container.yml)
- [.github/workflows/build-live-tests-container.yml](.github/workflows/build-live-tests-container.yml)
- [.github/workflows/build-mock-provider-api-container.yml](.github/workflows/build-mock-provider-api-container.yml)
- [.github/workflows/build-provider-proxy-container.yml](.github/workflows/build-provider-proxy-container.yml)
- [.github/workflows/build-ui-container.yml](.github/workflows/build-ui-container.yml)
- [.github/workflows/caching-hack.yml](.github/workflows/caching-hack.yml)
- [.github/workflows/clickhouse-tests.yml](.github/workflows/clickhouse-tests.yml)
- [.github/workflows/client-tests.yml](.github/workflows/client-tests.yml)
- [.github/workflows/daily-tests.yml](.github/workflows/daily-tests.yml)
- [.github/workflows/docker-hub-publish.yml](.github/workflows/docker-hub-publish.yml)
- [.github/workflows/general.yml](.github/workflows/general.yml)
- [.github/workflows/helm-publish.yml](.github/workflows/helm-publish.yml)
- [.github/workflows/k3d.yml](.github/workflows/k3d.yml)
- [.github/workflows/live-batch-tests.yml](.github/workflows/live-batch-tests.yml)
- [.github/workflows/live-tests.yml](.github/workflows/live-tests.yml)
- [.github/workflows/mocked-batch-test.yml](.github/workflows/mocked-batch-test.yml)
- [.github/workflows/optimization-test-cron.yml](.github/workflows/optimization-test-cron.yml)
- [.github/workflows/pypi-publish.yml](.github/workflows/pypi-publish.yml)
- [.github/workflows/python-client-build.yml](.github/workflows/python-client-build.yml)
- [.github/workflows/ui-tests-e2e.yml](.github/workflows/ui-tests-e2e.yml)
- [.github/workflows/ui-tests.yml](.github/workflows/ui-tests.yml)
- [.github/workflows/upgrade-tensorzero-deps.yml](.github/workflows/upgrade-tensorzero-deps.yml)

</details>



## Purpose and Scope

This document describes TensorZero's Continuous Integration and Continuous Deployment (CI/CD) infrastructure. It covers the GitHub Actions workflows, Buildkite integration, test execution strategy, Docker container building, pre-commit validation, and artifact caching mechanisms that ensure code quality and enable rapid iteration.

For information about the testing infrastructure itself (test profiles, fixtures, E2E framework), see [Testing Infrastructure](#13.1). For deployment strategies in production environments, see [Deployment and Operations](#12).

## Overview

TensorZero uses GitHub Actions as its primary CI/CD platform. The pipeline executes on every pull request, merge group, and workflow dispatch event, running a comprehensive suite of checks including linting, type checking, unit tests, end-to-end tests, and Docker Compose validation.

The CI system is designed around several key principles:

- **Early failure detection**: Fast jobs run first (linting, version checks) before expensive operations (E2E tests).
- **Parallelization**: Independent test suites run concurrently to minimize wall-clock time.
- **Caching**: Rust compilation artifacts, Docker layers, and provider API responses are cached aggressively.
- **Matrix testing**: Critical components are tested against multiple configurations (database backends, ClickHouse versions).

**Sources**: [.github/workflows/general.yml:1-13](), [.github/workflows/general.yml:24-75]()

## GitHub Actions Workflow Structure

### Main Workflow: `general.yml`

The `general.yml` workflow is the primary CI orchestrator. It defines 20+ jobs organized into validation, building, and testing phases. It uses a `detect-changes` job with `dorny/paths-filter` to skip irrelevant tests based on which files were modified.

```mermaid
graph TB
    subgraph "Phase 1: Fast Validation"
        check-version["check-version-consistency<br/>(./ci/check-version-consistency.sh)"]
        check-if-edited["check-if-edited-then-edit<br/>(ci/check_coordinated_edits.py)"]
        validate["validate<br/>(pre-commit hooks)"]
        lint-rust["lint-rust<br/>(cargo clippy)"]
    end
    
    subgraph "Phase 2: Build Artifacts"
        check-python-client["python-client-build<br/>(PyO3 wheel build)"]
        build-gateway["build-gateway-container"]
        build-ui["build-ui-container"]
    end
    
    subgraph "Phase 3: Integration Tests"
        check-docker-commit["check-docker-compose-commit<br/>(./ci/check-all-docker-compose.sh)"]
        clickhouse-tests["clickhouse-tests<br/>(Matrix: LTS/Latest)"]
        ui-tests["ui-tests<br/>(pnpm ui:test)"]
        ui-e2e["ui-tests-e2e<br/>(Playwright)"]
    end
    
    build-gateway --> check-docker-commit
    build-ui --> check-docker-commit
    build-gateway --> ui-tests
    build-ui --> ui-e2e
```

**Diagram: GitHub Actions Job Dependency Graph**

The workflow uses concurrency control to cancel in-progress runs when new commits are pushed to a PR:

```yaml
concurrency:
  group: ${{ github.workflow }}-${{ github.event.pull_request.number || github.ref }}
  cancel-in-progress: true
```

**Sources**: [.github/workflows/general.yml:11-13](), [.github/workflows/general.yml:24-129]()

### UI Testing Workflows

Two separate workflows handle UI testing:

- **`ui-tests.yml`**: Runs component tests using `pnpm ui:test` with a local ClickHouse and gateway instance. It builds the `tensorzero-node` bindings specifically for the test environment.
- **`ui-tests-e2e.yml`**: Playwright-based end-to-end tests with multiple scenarios, including "no network" modes using `ci/internal-network.yml` to ensure the UI doesn't leak data or depend on external connectivity for core functions.

**Sources**: [.github/workflows/ui-tests.yml:25-135](), [.github/workflows/ui-tests.yml:93-95](), [.github/workflows/ui-tests-e2e.yml:40-86]()

## Container Building and Caching

### Multi-Stage Docker Builds

TensorZero uses multi-stage Dockerfiles to optimize build times and image sizes. The UI Dockerfile builds the `tensorzero-node` Rust bindings before building the frontend.

```mermaid
graph TB
    subgraph "UI_Dockerfile_Flow [ui/Dockerfile]"
        base["base_node [node:24.13.0-trixie-slim]"]
        rust_env["rust_env [rust:1.83-slim-trixie]"]
        tz_node["tensorzero_node_build [pnpm build:debug]"]
        ui_build["ui_build [pnpm run build]"]
        final["final_image [node:24.13.0-trixie-slim]"]

        base --> rust_env
        rust_env --> tz_node
        tz_node --> ui_build
        ui_build --> final
    end
```

**Diagram: UI Multi-Stage Docker Build Flow**

The `DEBUG_BUILD` build argument controls whether the NAPI bindings are built in debug or release mode. The gateway build uses a similar approach, leveraging the `PROFILE` build argument to switch between `dev` and `performance` optimizations.

**Sources**: [.github/workflows/build-ui-container.yml:47-49](), [.github/workflows/ui-tests.yml:92-94](), [.github/workflows/docker-hub-publish.yml:112-114]()

### Caching Strategy

Due to GitHub Actions limitations with `merge_group` caches, TensorZero employs a "Caching Hack" workflow (`caching-hack.yml`) that re-runs certain builds on the `main` branch to ensure caches are accessible to all PRs.

```yaml
# .github/workflows/caching-hack.yml
on:
  push:
    branches: ["main"]
```

This workflow populates:
- `rust-cache` via `Swatinem/rust-cache` for the gateway and core library.
- Python build caches for the PyO3 client.
- Shared keys like `build-gateway-cache` and `optimization-test-cache`.

**Sources**: [.github/workflows/caching-hack.yml:1-13](), [.github/workflows/caching-hack.yml:61-66](), [.github/workflows/optimization-test-cron.yml:69-72]()

## Release and Publishing

### Docker Hub Publishing

When a release is tagged, the `docker-hub-publish.yml` workflow builds and pushes images for `gateway`, `ui`, and `evaluations`. It supports multi-platform builds (`linux/amd64` and `linux/arm64`) using Namespace-powered Buildx.

```mermaid
graph LR
    subgraph "Publishing_Pipeline"
        trigger["Release_Tag_or_Dispatch"]
        build_amd64["Build_linux_amd64"]
        build_arm64["Build_linux_arm64"]
        merge["Merge_Manifests [docker buildx imagetools create]"]
        push["Push_to_Docker_Hub"]

        trigger --> build_amd64
        trigger --> build_arm64
        build_amd64 --> merge
        build_arm64 --> merge
        merge --> push
    end
```

**Diagram: Multi-platform Docker Publishing**

**Sources**: [.github/workflows/docker-hub-publish.yml:30-52](), [.github/workflows/docker-hub-publish.yml:131-180]()

### Python (PyPI) Publishing

The `pypi-publish.yml` workflow orchestrates the building of native wheels across Linux (glibc and musl), Windows, and macOS using `maturin`.

- **Build Phase**: Uses `python-client-build.yml` as a reusable workflow.
- **Verification**: Runs `ci/check-local-wheel.sh` and `ci/check-musl-wheel.sh` to ensure the binary is portable.
- **Release Phase**: Uploads to TestPyPI and then PyPI using `ci/upload-python-client.sh`.

**Sources**: [.github/workflows/pypi-publish.yml:20-62](), [.github/workflows/python-client-build.yml:71-153]()

## Specialized Test Suites

### Scheduled Optimization Tests

The `optimization-test-cron.yml` workflow runs daily and weekly tests for fine-tuning (SFT/RFT). These tests are expensive and require real provider API keys (OpenAI, Fireworks, Together).

- **Daily**: Runs standard optimization tests using `cargo test-optimization`.
- **Weekly**: Runs slow RFT tests (`test_slow_optimization_openai_rft`).
- **Slack Integration**: Posts failures to a dedicated Slack channel using `slackapi/slack-github-action`.

**Sources**: [.github/workflows/optimization-test-cron.yml:8-13](), [.github/workflows/optimization-test-cron.yml:82-114]()

### Batch Completion Tests

The `batch-completion-cron.yml` workflow validates long-running batch inference jobs against providers like OpenAI and Google Vertex AI. It ensures that TensorZero can correctly poll and retrieve batch results over several hours.

**Sources**: [.github/workflows/batch-completion-cron.yml:1-15](), [.github/workflows/batch-completion-cron.yml:123-189]()

## Validation Scripts

The pipeline relies on several shell and Python scripts in the `ci/` directory for specialized checks:

| Script | Purpose |
|--------|---------|
| `ci/check-version-consistency.sh` | Ensures `Cargo.toml` and other version files match. |
| `ci/check-rust-version-consistency.sh` | Ensures Dockerfiles use the correct Rust toolchain version. |
| `ci/check_coordinated_edits.py` | Uses markers in code to ensure related files are edited together. |
| `ci/check-all-docker-compose.sh` | Iterates through all examples to ensure `docker compose up` works. |
| `ci/docker-pull-with-retry.sh` | Handles transient Docker Hub failures during image retrieval. |
| `ci/free-disk-space.sh` | Cleans up CI runner disk space for large builds. |

**Sources**: [.github/workflows/general.yml:89-94](), [.github/workflows/general.yml:117-119](), [.github/workflows/general.yml:173](), [.github/workflows/ui-tests.yml:44]()

## Environment and Secrets Management

The CI pipeline uses several categories of environment variables:

- **Global Config**: `CARGO_INCREMENTAL: 0`, `SQLX_OFFLINE: 1`.
- **Database URLs**: `TENSORZERO_CLICKHOUSE_URL` points to local containers for E2E testing.
- **Provider Keys**: Secrets like `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, and `GCP_JWT_KEY` are injected only into jobs that require live provider access.
- **Storage**: `R2_ACCESS_KEY_ID` and `R2_SECRET_ACCESS_KEY` for artifact and cache management.

**Sources**: [.github/workflows/general.yml:15-21](), [.github/workflows/ui-tests-e2e.yml:7-33](), [.github/workflows/clickhouse-tests.yml:52-54]()

---

# Page: Contributing Guide

# Contributing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/zizmor.yml](.github/zizmor.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [examples/autopilot/benchmarks/config-applier-cli/Cargo.lock](examples/autopilot/benchmarks/config-applier-cli/Cargo.lock)
- [examples/integrations/cursor/feedback/Cargo.lock](examples/integrations/cursor/feedback/Cargo.lock)
- [examples/integrations/cursor/feedback/Cargo.toml](examples/integrations/cursor/feedback/Cargo.toml)
- [examples/integrations/cursor/feedback/README.md](examples/integrations/cursor/feedback/README.md)
- [examples/integrations/cursor/feedback/post-commit.example](examples/integrations/cursor/feedback/post-commit.example)
- [examples/integrations/openai-codex/README.md](examples/integrations/openai-codex/README.md)
- [ui/Dockerfile](ui/Dockerfile)
- [ui/entrypoint.sh](ui/entrypoint.sh)
- [ui/fixtures/Dockerfile.unit](ui/fixtures/Dockerfile.unit)

</details>



**Purpose**: This document provides technical guidance for contributors to the TensorZero project, covering development environment setup, testing infrastructure, build processes, CI/CD pipelines, and contribution workflows. For general contribution policies and community guidelines, see the high-level [CONTRIBUTING.md]().

**Sources**: [CONTRIBUTING.md:1-252]()

---

## Development Environment Setup

### Required Tools

The TensorZero development environment requires the following tools:

| Tool | Minimum Version | Purpose |
|------|----------------|---------|
| Rust | 1.94.0 | Core language (specified in [ui/Dockerfile:36]()) |
| Node.js | 24.13.0 | UI and Node.js bindings ([ui/Dockerfile:6]()) |
| pnpm | 10.15.0 | JavaScript package management ([CONTRIBUTING.md:98]()) |
| Python | 3.10+ | Python client and optimization recipes ([CONTRIBUTING.md:96]()) |
| uv | Latest | Python environment management ([CONTRIBUTING.md:95]()) |
| Docker | Latest | Container-based testing and deployment ([CONTRIBUTING.md:94]()) |
| cargo-nextest | Latest | Enhanced Rust test runner ([CONTRIBUTING.md:91]()) |
| cargo-deny | Latest | Dependency license checking ([CONTRIBUTING.md:90]()) |
| pre-commit | Latest | Git hook framework ([CONTRIBUTING.md:92]()) |

**macOS-specific requirement**: If you see Rust build errors about missing dynamic libraries for Python, set up a Python virtual environment at `tensorzero/.venv` in the repository root ([CONTRIBUTING.md:100-101]()).

**Sources**: [CONTRIBUTING.md:88-101](), [ui/Dockerfile:6-36]()

### Workspace Structure

```mermaid
graph TB
    subgraph "Cargo Workspace"
        TensorZeroCore["tensorzero-core<br/>(Core Library)"]
        Gateway["gateway<br/>(HTTP Server)"]
        RustClient["clients/rust<br/>(Rust Client)"]
        PythonClient["clients/python<br/>(PyO3 Bindings)"]
        Evaluations["evaluations<br/>(Evaluation Framework)"]
    end
    
    subgraph "pnpm Workspace"
        TensorZeroNode["crates/tensorzero-node<br/>(NAPI-RS Bindings)"]
        UI["ui<br/>(React Router App)"]
        OpenAINode["clients/openai-node<br/>(OpenAI-compatible)"]
    end
    
    subgraph "Python Workspace"
        PyClient["clients/python<br/>(Python Package)"]
    end
    
    Gateway --> TensorZeroCore
    RustClient --> TensorZeroCore
    Evaluations --> TensorZeroCore
    
    PythonClient -. "PyO3" .-> RustClient
    TensorZeroNode -. "NAPI-RS" .-> TensorZeroCore
    UI --> TensorZeroNode
```

The repository is organized as a Cargo workspace with member crates in `crates/`. Key workspace-level configurations:

- **Rust Workspace**: The core logic resides in `crates/tensorzero-core` and is consumed by the gateway and clients [examples/integrations/cursor/feedback/Cargo.toml:23-24]().
- **Node.js Workspace**: Managed by `pnpm` with packages defined in `pnpm-workspace.yaml` including `ui/`, `crates/tensorzero-node/`, and `clients/openai-node/` [ui/Dockerfile:16-18]().
- **Python**: Managed by `uv` with the primary package in `clients/python/` [CONTRIBUTING.md:163-168]().

**Sources**: [ui/Dockerfile:16-18](), [CONTRIBUTING.md:163-168](), [examples/integrations/cursor/feedback/Cargo.toml:23-24]()

---

## Build Processes

### Rust and Node.js Build Targets

| Command | Purpose |
|---------|---------|
| `cargo test-unit` | Run Rust unit tests using `nextest` ([CONTRIBUTING.md:108]()) |
| `pnpm install` | Install all workspace dependencies ([ui/Dockerfile:20]()) |
| `pnpm build-bindings` | Build Rust to Node.js bindings via NAPI-RS ([ui/fixtures/Dockerfile.unit:18]()) |
| `pnpm --filter=tensorzero-ui run build` | Build the React-based UI ([ui/Dockerfile:69]()) |

When updating Rust code that interacts with the UI, you must rebuild the NAPI bindings in `crates/tensorzero-node` to update the `index.cjs` and `.node` files used by the UI [ui/Dockerfile:61-63]().

**Sources**: [CONTRIBUTING.md:108](), [ui/Dockerfile:20-69](), [ui/fixtures/Dockerfile.unit:18]()

### Multi-Stage Docker Builds

The UI uses a complex multi-stage build to handle the compilation of Rust native modules for Node.js.

```mermaid
graph TB
    subgraph "UI Build Lifecycle"
        UIBase["base<br/>node:24.13.0-slim"]
        UIDevDeps["development-dependencies-env<br/>pnpm install"]
        UINodeBuild["tensorzero-node-build-env<br/>rust:1.94.0 + Node.js"]
        UIBuild["build-env<br/>pnpm run build"]
        UIRuntime["ui<br/>Final Image"]
    end
    
    UIBase --> UIDevDeps
    UIDevDeps --> UIBuild
    UINodeBuild --> UIBuild
    UIBuild --> UIRuntime
```

- **base**: Standardizes on Node 24.13.0 [ui/Dockerfile:6]().
- **tensorzero-node-build-env**: Uses `rust:1.94.0` to compile the `tensorzero-node` crate [ui/Dockerfile:36-47](). It produces the `index.cjs` and platform-specific `.node` binary [ui/Dockerfile:62-63]().
- **build-env**: Combines the Rust artifacts with the React source to run the Vite/React-Router build [ui/Dockerfile:53-69]().
- **ui (runtime)**: The final lean image that executes `./entrypoint.sh` to start the server [ui/Dockerfile:111]().

**Sources**: [ui/Dockerfile:1-113](), [ui/entrypoint.sh:1-30]()

---

## Testing Infrastructure

### Test Categories

| Test Type | Command | Description |
|-----------|---------|-------------|
| Rust Unit | `cargo test-unit` | Logic tests for core and gateway ([CONTRIBUTING.md:108]()) |
| Rust E2E | `cargo test-e2e` | Full integration tests ([CONTRIBUTING.md:129]()) |
| Python | `uv run pytest` | Tests for the Python client ([CONTRIBUTING.md:174]()) |
| UI Unit | `pnpm ui:test --run` | Vitest/Testing Library tests for the UI ([ui/fixtures/Dockerfile.unit:48]()) |

### E2E Test Environment

E2E tests require a running ClickHouse (or Postgres) instance and a gateway in testing mode.

1. **Start Infrastructure**: `docker compose -f crates/tensorzero-core/tests/e2e/docker-compose.yml up --wait` [CONTRIBUTING.md:116]().
2. **Start Gateway**: `cargo run-e2e` [CONTRIBUTING.md:124]().
3. **Run Tests**: `cargo test-e2e` [CONTRIBUTING.md:129]().

To test the Postgres observability backend, set `TENSORZERO_INTERNAL_TEST_OBSERVABILITY_BACKEND=postgres` [CONTRIBUTING.md:156]().

**Sources**: [CONTRIBUTING.md:108-174](), [ui/fixtures/Dockerfile.unit:48]()

---

## Code Quality and Validation

### Pre-commit Hooks

The project uses `pre-commit` to ensure all contributions meet quality standards. Key hooks include:

- **Rust**: `cargo deny` for license/security, `cargo fmt` for formatting, and `cargo clippy` for linting [.pre-commit-config.yaml:34-53]().
- **Node.js**: `oxfmt` and `eslint` for the UI, `openai-node` client, and `tensorzero-node` bindings [.pre-commit-config.yaml:55-137]().
- **TypeScript**: Type checking via `tsc` for all Node packages [.pre-commit-config.yaml:138-167]().
- **Python**: `ruff` for formatting and linting [.pre-commit-config.yaml:175-181]().
- **Helm**: Schema validation for Kubernetes charts [.pre-commit-config.yaml:182-192]().

### Dependency Management

Dependabot is configured to monitor and update dependencies across multiple ecosystems:
- **npm**: Weekly updates for root and workspace packages [.github/dependabot.yml:3-10]().
- **Cargo**: Weekly updates for crates, with grouping for `opentelemetry` and general `rust-dependencies` [.github/dependabot.yml:30-47]().
- **Docker & uv**: Weekly updates for container images and Python dependencies [.github/dependabot.yml:12-28]().

**Sources**: [.pre-commit-config.yaml:1-193](), [.github/dependabot.yml:1-47]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [crates/durable-tools/src/context.rs](crates/durable-tools/src/context.rs)
- [crates/durable-tools/src/error.rs](crates/durable-tools/src/error.rs)
- [crates/durable-tools/src/lib.rs](crates/durable-tools/src/lib.rs)
- [crates/durable-tools/src/tests.rs](crates/durable-tools/src/tests.rs)
- [crates/reqwest-sse-stream/src/lib.rs](crates/reqwest-sse-stream/src/lib.rs)
- [crates/tensorzero-core/src/config/gateway.rs](crates/tensorzero-core/src/config/gateway.rs)
- [crates/tensorzero-core/src/config/snapshot/gateway_config.rs](crates/tensorzero-core/src/config/snapshot/gateway_config.rs)
- [crates/tensorzero-core/src/providers/helpers.rs](crates/tensorzero-core/src/providers/helpers.rs)
- [crates/tensorzero-core/tests/e2e/streaming_errors.rs](crates/tensorzero-core/tests/e2e/streaming_errors.rs)
- [crates/tensorzero-error/Cargo.toml](crates/tensorzero-error/Cargo.toml)
- [crates/tensorzero-error/src/lib.rs](crates/tensorzero-error/src/lib.rs)
- [crates/tensorzero-http/Cargo.toml](crates/tensorzero-http/Cargo.toml)
- [crates/tensorzero-http/src/api_type.rs](crates/tensorzero-http/src/api_type.rs)
- [crates/tensorzero-http/src/error.rs](crates/tensorzero-http/src/error.rs)
- [crates/tensorzero-http/src/lib.rs](crates/tensorzero-http/src/lib.rs)
- [crates/tensorzero-otel/src/exporter_wrapper.rs](crates/tensorzero-otel/src/exporter_wrapper.rs)
- [crates/tensorzero-stored-config/src/stored_gateway_config.rs](crates/tensorzero-stored-config/src/stored_gateway_config.rs)
- [crates/tensorzero-types/Cargo.toml](crates/tensorzero-types/Cargo.toml)
- [crates/tensorzero-types/src/lib.rs](crates/tensorzero-types/src/lib.rs)
- [crates/tensorzero-types/src/tool_error.rs](crates/tensorzero-types/src/tool_error.rs)
- [crates/tensorzero-types/src/tool_handle.rs](crates/tensorzero-types/src/tool_handle.rs)
- [crates/tensorzero-types/src/usage.rs](crates/tensorzero-types/src/usage.rs)
- [crates/ts-executor-pool/src/error.rs](crates/ts-executor-pool/src/error.rs)
- [crates/ts-executor-pool/src/inference.rs](crates/ts-executor-pool/src/inference.rs)
- [crates/ts-executor-pool/src/lib.rs](crates/ts-executor-pool/src/lib.rs)
- [crates/ts-executor-pool/src/llm_query.rs](crates/ts-executor-pool/src/llm_query.rs)
- [crates/ts-executor-pool/src/runtime/mod.rs](crates/ts-executor-pool/src/runtime/mod.rs)
- [crates/ts-executor-pool/src/runtime/ops.rs](crates/ts-executor-pool/src/runtime/ops.rs)
- [crates/ts-executor-pool/src/tensorzero_client.rs](crates/ts-executor-pool/src/tensorzero_client.rs)
- [crates/ts-executor-pool/src/tool_result.rs](crates/ts-executor-pool/src/tool_result.rs)
- [docs/comparison/kong.mdx](docs/comparison/kong.mdx)
- [docs/deployment/tensorzero-autopilot.mdx](docs/deployment/tensorzero-autopilot.mdx)
- [docs/deployment/upgrade-tensorzero.mdx](docs/deployment/upgrade-tensorzero.mdx)
- [docs/deployment/valkey-redis.mdx](docs/deployment/valkey-redis.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/experimentation/scope-experiments-with-namespaces.mdx](docs/experimentation/scope-experiments-with-namespaces.mdx)
- [docs/gateway/api-reference/batch-inference.mdx](docs/gateway/api-reference/batch-inference.mdx)
- [docs/gateway/api-reference/inference-openai-compatible.mdx](docs/gateway/api-reference/inference-openai-compatible.mdx)
- [docs/gateway/api-reference/inference.mdx](docs/gateway/api-reference/inference.mdx)
- [docs/gateway/configuration-reference.mdx](docs/gateway/configuration-reference.mdx)
- [docs/gateway/data-model.mdx](docs/gateway/data-model.mdx)
- [docs/gateway/guides/inference-caching.mdx](docs/gateway/guides/inference-caching.mdx)
- [docs/gateway/guides/tool-use.mdx](docs/gateway/guides/tool-use.mdx)
- [examples/readme/openai_sdk.py](examples/readme/openai_sdk.py)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the TensorZero platform. It serves as a technical reference for engineers to map conceptual terminology to specific code entities and implementation details.

## Core Concepts

### Inference and Functions
*   **Inference**: The process of calling an LLM to generate a response. In TensorZero, this is abstracted via the `/inference` endpoint [docs/gateway/api-reference/inference.mdx:7-13]().
*   **Function**: A logical task or "intent" defined in the configuration (e.g., `summarize`, `generate_code`). It acts as a stable interface for the application while allowing the underlying models and prompts to change [docs/gateway/configuration-reference.mdx:7-9]().
*   **Variant**: A specific implementation of a Function. A function can have multiple variants (e.g., different prompts or models) used for A/B testing or fallbacks [docs/gateway/configuration-reference.mdx:7-10]().
*   **Episode**: A logical grouping of related inferences, typically representing a single user session or a multi-step conversation. Episodes enable stateful tracking across multiple calls [docs/gateway/api-reference/inference.mdx:129-136]().

### Infrastructure
*   **Gateway**: The high-performance Rust service built using Axum that orchestrates requests, handles retries/fallbacks, and logs data to observability backends [README.md:9-13]().
*   **Autopilot**: An automated AI engineer system that analyzes LLM observability data, optimizes prompts, and runs A/B tests [README.md:51-60](). It utilizes a durable execution engine for reliable workflows [docs/deployment/tensorzero-autopilot.mdx:6-8]().
*   **RLM (Recursive Language Model) Sandbox**: A sandboxed JavaScript execution environment (built on Deno) used for executing code generated by LLMs or running complex tools [crates/ts-executor-pool/src/runtime/mod.rs:1-7]().

## Technical Terminology

### Request & Response
| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Content Block** | A structured part of a message. Supported types include `text`, `tool_call`, and `tool_result`. | `docs/gateway/api-reference/batch-inference.mdx:152-171` |
| **Tool Call** | A structured request from an LLM to execute a specific function (tool) with arguments. | `docs/gateway/api-reference/batch-inference.mdx:161-166` |
| **Dynamic Credentials** | API keys provided at request-time (via the `credentials` field) rather than being resolved from environment variables. | `docs/gateway/api-reference/inference.mdx:177-185` |
| **Dry Run** | An inference execution where the downstream provider is called, but the resulting data is not stored in the observability database. | `docs/gateway/api-reference/inference.mdx:210-216` |
| **Thought Block** | A specialized content block for model internal reasoning. Not all providers support input thought blocks. | `crates/tensorzero-error/src/lib.rs:116-120` |

### Optimization & Evaluation
*   **GEPA (Genetic Evolutionary Pareto Algorithm)**: An optimization strategy for evolving prompts based on performance metrics [docs/docs.json:86-86]().
*   **DICL (Dynamic In-Context Learning)**: A variant type that dynamically retrieves and injects relevant examples from historical data into the prompt [docs/docs.json:85-85]().
*   **LLM Judge**: An evaluation method where a model (e.g., GPT-4) scores the output of another model based on specific criteria [README.md:11-12]().

## System Mapping: Natural Language to Code

The following diagrams bridge domain concepts to their specific implementations in the codebase.

### Inference Execution Flow
This diagram shows how a high-level "Inference Request" maps to internal Rust structures and the error handling system.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Run inference on function X'"]
    end

    subgraph "Code Entity Space (tensorzero-core & types)"
        B["POST /inference"] --> C["tensorzero_types::InputMessage"]
        C --> D["tensorzero_core::InferenceProvider"]
        D --> E["tensorzero_error::Error"]
        E --> F["axum::response::Response"]
    end

    A -.-> B
    
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
```
**Sources:** [docs/gateway/api-reference/inference.mdx:7-13](), [crates/tensorzero-types/src/lib.rs:1-10](), [crates/tensorzero-error/src/lib.rs:159-168]()

### RLM Sandbox Lifecycle
This diagram maps the execution of LLM-generated code to the sandboxed runtime components.

```mermaid
graph LR
    subgraph "Logic Space"
        JS_Code["LLM Generated JavaScript"]
    end

    subgraph "Code Entity Space (ts-executor-pool)"
        Runtime["JsRuntime"]
        Ops["op_llm_query / op_set_final"]
        State["RlmRuntimeState"]
        Answer["FinalAnswer"]
    end

    JS_Code -- "Executes in" --> Runtime
    Runtime -- "Calls" --> Ops
    Ops -- "Reads/Writes" --> State
    Ops -- "Sets" --> Answer

    style Runtime fill:none
    style Ops fill:none
    style State fill:none
    style Answer fill:none
```
**Sources:** [crates/ts-executor-pool/src/runtime/mod.rs:1-7](), [crates/ts-executor-pool/src/runtime/mod.rs:122-140](), [crates/ts-executor-pool/src/runtime/mod.rs:169-174]()

## Common Abbreviations

*   **OTLP**: OpenTelemetry Protocol. Used for exporting traces and metrics to external observability systems [docs/gateway/configuration-reference.mdx:127-132]().
*   **SSE**: Server-Sent Events. Used for streaming inference responses from the gateway to clients [docs/gateway/api-reference/batch-inference.mdx:16-17]().
*   **TTL**: Time-to-Live. Used for cache expiration in Valkey (for inference caching) or Postgres (for auth caching) [docs/gateway/configuration-reference.mdx:26-33](), [docs/gateway/configuration-reference.mdx:92-98]().
*   **SFT/RFT**: Supervised Fine-Tuning / Reinforcement Fine-Tuning. Optimization methods for model performance [README.md:53-57]().

## Data Model Entities

| Entity | Description | Database / Storage |
| :--- | :--- | :--- |
| **ChatInference** | Records of chat-based LLM interactions, including messages and variants used. | ClickHouse [docs/gateway/api-reference/batch-inference.mdx:25-27]() |
| **ModelInference** | Raw provider-level request/response data, including latency and token usage. | ClickHouse [docs/gateway/api-reference/batch-inference.mdx:25-27]() |
| **JsonInference** | Records for inferences using structured JSON outputs. | ClickHouse [docs/gateway/api-reference/batch-inference.mdx:25-27]() |
| **Feedback** | User or system-provided evaluations (boolean, float, etc.) of specific inferences. | ClickHouse / Postgres [README.md:10-12]() |
| **Dataset** | A collection of datapoints used for benchmarking or fine-tuning. | ClickHouse [README.md:126-128]() |

**Sources:** [docs/gateway/api-reference/batch-inference.mdx:25-27](), [README.md:10-12](), [docs/gateway/configuration-reference.mdx:10-11]()