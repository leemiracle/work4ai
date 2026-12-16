<!-- source: DeepWiki mcp.deepwiki.com · repo tensorzero/tensorzero · page 1 Overview · fetched 2026-11-19 -->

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

