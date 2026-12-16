<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRouterTeam/benchmark-harness · page 5 Providers and Model Integration · fetched 2026-11-13 -->

# Providers and Model Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [src/benchmarks/benchmark-config.ts](src/benchmarks/benchmark-config.ts)

</details>



The OpenRouter Benchmark Harness interacts with LLM endpoints through a modular provider layer. This layer abstracts the complexities of request construction, authentication, streaming, and error handling, allowing benchmarks to remain agnostic of the underlying transport protocol.

The harness primarily supports two modes of interaction: standard **Chat Completions** (via OpenRouter) and the **Responses API** (a specialized OpenAI-compatible endpoint for agentic workflows).

## Model Abstractions

The harness uses [Effect](https://effect.website/) to manage model dependencies. Every benchmark requires a model service that satisfies the `Model` interface or the `ResponsesModelService` interface, depending on the benchmark type.

### Chat Completions vs. Responses API

| Feature | Chat Completions (`openrouter-model.ts`) | Responses API (`responses-model.ts`) |
| :--- | :--- | :--- |
| **Primary Use** | Standard MCQ, Knowledge, and Reasoning | Agentic loops, Tool-use, SWE benchmarks |
| **State Management** | Stateless (client sends full history) | Stateful (server tracks turns) |
| **Configuration** | `GenerateConfig` | `ResponsesGenerateConfig` |
| **Service Tag** | `Model` | `ResponsesModelService` |
| **Key Function** | `generate` [src/harness/model.ts:25-27]() | `generate` [src/providers/responses-model.ts:50-52]() |

Sources: [src/harness/model.ts:20-30](), [src/providers/responses-model.ts:45-60]()

## Architecture Overview

The following diagram illustrates how the benchmark runner connects to external endpoints through the provider layers.

### Provider Layer Connectivity
```mermaid
graph TD
    subgraph "Natural Language Space"
        "User Prompt"
        "Model Output"
    end

    subgraph "Code Entity Space"
        subgraph "Harness Core"
            [Solver] --> |"calls"| [Model_Interface]
            [Model_Interface]:::interface
        end

        subgraph "Providers"
            [Model_Interface] -.-> |"implemented by"| [OpenRouterModel]
            [Model_Interface] -.-> |"implemented by"| [ResponsesModel]
            
            [OpenRouterModel] --> |"POST /api/v1/chat/completions"| OR_API["OpenRouter API"]
            [ResponsesModel] --> |"POST /responses"| RESP_API["Responses API"]
        end
    end

    classDef interface stroke-dasharray: 5 5;
```
Sources: [src/harness/model.ts:20-30](), [src/providers/openrouter-model.ts:135-140](), [src/providers/responses-model.ts:135-140]()

## OpenRouter Chat Completions Model

The OpenRouter provider is the default implementation for most benchmarks. It handles the construction of the OpenRouter-specific payload, including features like provider sorting, cost tiers, and reasoning effort.

- **Request Construction**: Transforms `GenerateConfig` into the OpenRouter payload, including `max_tokens`, `temperature`, and `reasoning_effort`.
- **Headers**: Automatically includes `BENCH_HARNESS_APP_REFERRER` and `BENCH_HARNESS_APP_TITLE` to identify the harness to OpenRouter.
- **Streaming**: Supports Server-Sent Events (SSE) for real-time output processing.

For details, see [OpenRouter Chat Completions Model](#5.1).

Sources: [src/providers/openrouter-model.ts:135-250](), [src/harness/constants.ts:1-15]()

## Responses API Model

The Responses API provider is designed for agentic benchmarks (such as **Deep-SWE** or **Harbor**) that require multi-turn interactions and specialized tool-calling behavior. It follows an OpenAI-compatible schema but is optimized for stateful sessions.

- **Auto-Router**: Supports the `auto-router` plugin for dynamic model selection.
- **Turn Management**: Uses `ResponsesTurn` to manage conversation history and tool outputs.
- **SSE Consumption**: Implements a robust stream consumer for the `/responses` endpoint.

For details, see [Responses API Model](#5.2).

Sources: [src/providers/responses-model.ts:15-80](), [src/benchmarks/benchmark-config.ts:203-214]()

## Infrastructure and Reliability

To ensure benchmark stability, the harness implements several cross-cutting concerns for model requests:

### Request Tracking and Retries
The harness tracks every request using unique generation IDs and extracts provider-specific request identifiers from response headers (e.g., `x-openrouter-id`). It employs a sophisticated retry logic to handle rate limits and transient network failures.

- **Retry Schedules**: Configurable exponential backoff and jitter for `429` (Rate Limit) and `5xx` errors.
- **Generation IDs**: Managed via `src/runtime/generation-ids.ts` to ensure traceability across logs and result files.

### Reliability Data Flow
```mermaid
graph LR
    subgraph "src/runtime"
        [retry.ts] --> |"governs"| [run.ts]
        [generation-ids.ts] --> |"tags"| [Model_Request]
    end

    subgraph "src/providers"
        [request-identifiers.ts] --> |"extracts"| ID_Headers["HTTP Headers"]
    end

    [Model_Request] --> ID_Headers
```

For details, see [Request Identifiers and Retry Logic](#5.3).

Sources: [src/runtime/retry.ts:1-30](), [src/runtime/generation-ids.ts:1-20](), [src/providers/request-identifiers.ts:1-15]()

## Related Pages
- [OpenRouter Chat Completions Model](#5.1)
- [Responses API Model](#5.2)
- [Request Identifiers and Retry Logic](#5.3)

---

