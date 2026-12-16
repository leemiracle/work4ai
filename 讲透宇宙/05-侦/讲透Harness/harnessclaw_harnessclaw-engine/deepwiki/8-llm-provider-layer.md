<!-- source: DeepWiki mcp.deepwiki.com · repo harnessclaw/harnessclaw-engine · page 8 LLM Provider Layer · fetched 2026-11-13 -->

# LLM Provider Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/command/command.go](internal/command/command.go)
- [internal/command/registry.go](internal/command/registry.go)
- [internal/engine/llm_retry.go](internal/engine/llm_retry.go)
- [internal/engine/llm_retry_test.go](internal/engine/llm_retry_test.go)
- [internal/engine/prompt/sections/currentdate.go](internal/engine/prompt/sections/currentdate.go)
- [internal/event/bus.go](internal/event/bus.go)
- [internal/provider/bifrost/adapter.go](internal/provider/bifrost/adapter.go)
- [internal/provider/mock/mock.go](internal/provider/mock/mock.go)
- [internal/provider/mock/mock_test.go](internal/provider/mock/mock_test.go)
- [internal/provider/mock/stream.go](internal/provider/mock/stream.go)

</details>



The **LLM Provider Layer** is the abstraction responsible for communicating with Large Language Models. It decouples the core `QueryEngine` from specific provider SDKs (like Anthropic or OpenAI) through a unified interface. This layer handles the complexities of streaming responses, tool call reconstruction from SSE chunks, and robust error recovery via retries and model fallbacks.

## Provider Abstraction

The system interacts with models through the `provider.Provider` interface. This allows the engine to be agnostic of the underlying backend, whether it is a direct API call, a proxy, or a mock for testing.

### Component Relationship
The following diagram illustrates how the `QueryEngine` utilizes the `Provider` layer to fulfill requests, and how the `Bifrost` adapter manages the actual network communication.

**LLM Interaction Flow**
```mermaid
graph TD
    subgraph "internal/engine"
        QE["QueryEngine"]
        RLC["retryLLMCall (llm_retry.go)"]
        DSC["doSingleLLMCall (llm_retry.go)"]
    end

    subgraph "internal/provider"
        P["Provider Interface (provider.go)"]
        BA["Adapter (bifrost/adapter.go)"]
        MP["MockProvider (mock/mock.go)"]
    end

    subgraph "External"
        BSDK["Bifrost SDK (github.com/maximhq/bifrost/core)"]
    end

    QE -->|calls| RLC
    RLC -->|invokes| DSC
    DSC -->|calls| P
    P -.->|implemented by| BA
    P -.->|implemented by| MP
    BA -->|wraps| BSDK
```
**Sources:** [internal/provider/bifrost/adapter.go:142-153](), [internal/engine/llm_retry.go:79-85](), [internal/engine/llm_retry.go:186-196](), [internal/provider/mock/mock.go:29-34]()

## Bifrost Adapter
The primary implementation of the provider layer is the `Bifrost` adapter. It leverages the Bifrost SDK to provide a multi-backend gateway with built-in features:
*   **Multi-Provider Routing:** Supports Anthropic, OpenAI, Bedrock, and Vertex [internal/provider/bifrost/adapter.go:4-8]().
*   **Connection Management:** Handles pooling, concurrency limits via `maxConcurrency`, and request queuing via `bufferSize` [internal/provider/bifrost/adapter.go:48-52]().
*   **Resilience:** Implements automatic model fallback in the `Chat` method. If the primary model fails, the adapter can automatically switch to a `fallbackModel` and update the `usingFallback` state [internal/provider/bifrost/adapter.go:215-230]().
*   **Extended Timeouts:** Configured with a 300s `StreamIdleTimeoutInSeconds` to accommodate "heavy thinking" or complex tool orchestration turns, and a 600s `DefaultRequestTimeoutInSeconds` to prevent TCP read deadlines from firing during long generations [internal/provider/bifrost/adapter.go:105-117]().

For a deep dive into streaming and tool call accumulation, see [Bifrost Adapter](#8.1).

## Retry and Error Recovery
The engine does not fail immediately on transient network errors. The `retryLLMCall` function wraps the provider's `Chat` method to provide exponential backoff and retry logic [internal/engine/llm_retry.go:79-154]().

### Retry Logic Overview
| Feature | Implementation |
| :--- | :--- |
| **Max Retries** | 3 attempts [internal/engine/llm_retry.go:16]() |
| **Backoff** | Exponential (1s initial, 8s max) [internal/engine/llm_retry.go:17-18]() |
| **Retryable Errors** | i/o timeout, connection reset, EOF, 500/502/503/529, "overloaded" [internal/engine/llm_retry.go:43-70]() |
| **Non-Retryable** | 401/403 Auth, 413 Prompt Too Long [internal/engine/llm_retry.go:42]() |

### LLM Call Instrumentation
The `llmCallResult` struct captures timing metrics to diagnose performance issues, distinguishing between gateway latency (`firstByteAt`), streaming duration (`lastChunkAt`), and tail latency after the final chunk (`endAt`) [internal/engine/llm_retry.go:22-38]().

For details on error classification and the mock testing provider, see [Retry and Error Recovery](#8.2).

## Event Bus Integration
The provider layer communicates significant lifecycle events to the rest of the system via the internal `event.Bus`. This allows decoupled modules (like the UI or metrics collectors) to react to LLM-specific occurrences [internal/event/bus.go:1-7]().

**Provider Event Topics:**
*   `TopicAPIError`: Published when a provider call fails definitively [internal/event/bus.go:37]().
*   `TopicAPIRetry`: Published when a transient error triggers a retry attempt [internal/event/bus.go:38]().
*   `TopicProviderSwitched`: Published when a provider change occurs [internal/event/bus.go:39]().
*   `TopicProviderFallback`: Published when the `Bifrost` adapter switches to a fallback model [internal/event/bus.go:40]().

**Sources:** [internal/event/bus.go:36-41]()

## Mock Provider for Testing
For unit and integration testing, the `mock` package provides a `MockProvider` that returns scripted `Response` objects [internal/provider/mock/mock.go:29-34](). It allows developers to simulate:
*   **Standard Output:** Simple text responses via `TextResponse` [internal/provider/mock/stream.go:63-66]().
*   **Complex Interactions:** Sequences of tool calls via `ToolResponse` [internal/provider/mock/stream.go:69-74]().
*   **Fault Injection:** Simulated API errors via `ErrorResponse` to test engine resilience [internal/provider/mock/stream.go:77-79]().
*   **Verification:** Recording all `ChatRequest` calls for assertions via `Calls()` [internal/provider/mock/mock.go:86-92]().

**Sources:** [internal/provider/mock/mock.go:13-25](), [internal/provider/mock/stream.go:8-61]()

***

### Child Pages
*   [Bifrost Adapter](#8.1) — Deep dive into provider initialization, streaming, and tool call accumulation.
*   [Retry and Error Recovery](#8.2) — Detailed logic for exponential backoff and transient error handling.

---

