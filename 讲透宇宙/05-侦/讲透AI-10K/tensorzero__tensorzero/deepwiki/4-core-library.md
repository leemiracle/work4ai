<!-- source: DeepWiki mcp.deepwiki.com · repo tensorzero/tensorzero · page 4 Core Library · fetched 2026-11-19 -->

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

