<!-- source: DeepWiki mcp.deepwiki.com · repo tensorzero/tensorzero · page 14 Glossary · fetched 2026-11-19 -->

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