<!-- source: DeepWiki mcp.deepwiki.com · repo sigpanic/goink · page 4 LLM Integration Layer · fetched 2026-11-12 -->

# LLM Integration Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/chat_api.go
- app/chat_test.go
- app/style_test.go
- docs/feat/v1.2.0/chat-interruption-error-feedback.md
- docs/feat/v1.3.0/multi-provider-adapter.md
- frontend/src/components/settings/BuiltinProviderPane.tsx
- frontend/src/components/settings/CustomProviderPane.tsx
- frontend/src/components/settings/ModelConfigTab.tsx
- frontend/src/components/settings/TestResultWithHint.tsx
- internal/git/repo_test.go
- internal/import/epub.go
- internal/llm/config.go
- internal/llm/hooks_moonshot.go
- internal/llm/hooks_qwen.go
- internal/llm/providers.go
- internal/llm/stream.go
- internal/llm/stream_test.go
- internal/llm/test_connection.go
- internal/llm/test_connection_test.go
- internal/llm/types.go

</details>



The LLM Integration Layer is the transport and configuration foundation of Goink, responsible for abstracting multiple AI providers into a unified, OpenAI-compatible interface. It manages the lifecycle of LLM requests, from provider-specific request transformation to SSE (Server-Sent Events) stream parsing and token usage tracking.

## Architecture Overview

The system centers around the `llm.Client`, which acts as a multi-provider transport layer. Instead of a single hardcoded endpoint, the client maintains a map of `llm.Provider` configurations and selects the appropriate backend at runtime based on the requested model's provider name [internal/llm/stream.go:21-28]().

### Request & Response Flow

The following diagram illustrates how a generic agent request is transformed and routed through the transport layer:

**LLM Transport Pipeline**
```mermaid
graph LR
    subgraph "Natural Language Space (Agent)"
        A["Agent.Run()"] -- "messages[] / tools[]" --> B["llm.Client.ChatStream"]
    end

    subgraph "Code Entity Space (Transport)"
        B -- "Select Provider" --> C["llm.Provider"]
        C -- "BuildRequest Hook" --> D["Payload Normalization"]
        D -- "http.Client (No Timeout)" --> E["LLM API (OpenAI/DeepSeek/etc)"]
        E -- "SSE Stream" --> F["llm.parseSSE"]
        F -- "StreamEvent" --> G["Agent Event Queue"]
    end
    
    style E stroke-dasharray: 5 5
```
Sources: [internal/llm/stream.go:71-93](), [internal/llm/stream.go:183-187](), [internal/llm/types.go:16-27]()

## Multi-Provider Management

Goink supports both **Built-in Providers** (e.g., DeepSeek, Doubao, Qwen) and **Custom Providers** defined by the user. 

*   **Configuration Merging**: The system uses `llm.Merge` to combine hardcoded templates with encrypted user settings [internal/llm/config.go:38-72]().
*   **Provider Hooks**: To handle non-standard API behaviors (like specific headers for MiMo or request body structures for Qwen), the `Provider` struct exposes hook functions: `BuildRequest`, `BuildHeaders`, and `ParseError` [internal/llm/types.go:24-27]().
*   **Encryption**: API keys are stored in an encrypted JSON format via `UserLLMConfig` to ensure local security [internal/llm/config.go:7-11]().

For a deep dive into how providers are discovered and managed, see [Provider Configuration & Model Management](#4.1).

Sources: [internal/llm/config.go:94-149](), [internal/llm/providers.go:4-32](), [internal/llm/types.go:16-27]()

## Streaming & Protocol Handling

The transport layer standardizes all incoming streams into a unified `StreamEvent` format. This allows the agent to process content, thinking process, and tool calls regardless of the provider's native format.

### SSE Parsing Strategy
The `parseSSE` function handles the complexities of stream interruptions and partial data [internal/llm/stream.go:183](). It specifically supports:
*   **Thinking/Reasoning**: Capturing `reasoning_content` (e.g., from DeepSeek) as `EventThinking` [internal/llm/types.go:84]().
*   **Tool Call Accumulation**: Incrementally building tool arguments from chunks until a complete JSON object can be parsed [internal/llm/types.go:104-112]().
*   **Usage Tracking**: Extracting token counts from the final usage chunk to update the session's token budget [internal/llm/types.go:89]().

### Connection Reliability
To prevent long-running reasoning models from being cut off, the `http.Client` is configured with a `Timeout: 0`, relying instead on `ResponseHeaderTimeout` for initial connection health and `context.Context` for lifecycle control [internal/llm/stream.go:44-56]().

**Entity Mapping: Protocol to Code**
```mermaid
classDiagram
    class StreamEvent {
        +StreamEventType Type
        +string Data
        +ToolCallDelta Delta
        +map Usage
        +error Error
    }
    class ToolCallDelta {
        +string ToolName
        +string ToolID
        +string ArgumentsText
        +json.RawMessage ArgumentsJSON
    }
    class APIError {
        +int StatusCode
        +string Message
        +bool Retryable
        +time.Duration RetryAfter
    }
    StreamEvent --> ToolCallDelta
    StreamEvent --> APIError : Error
```
Sources: [internal/llm/types.go:96-112](), [internal/llm/types.go:41-47]()

For detailed information on SSE chunk parsing and provider-specific quirks, see [Streaming Protocol & Token Counting](#4.2).

## Connectivity & Testing

Goink implements a robust `TestConnection` utility to ensure providers are correctly configured before use. This utility performs "multi-layer fallback" detection, automatically trying common path suffixes (like `/v1/chat/completions`) if the user provides a bare domain [internal/llm/test_connection.go:32-42]().

*   **Validation**: A test is considered successful only if it returns a 200 status (or 429 Rate Limit) and a valid SSE header with at least one data chunk [internal/llm/test_connection.go:181-185]().
*   **Auto-Correction**: If a fallback URL works, the system suggests or automatically updates the configuration to the verified endpoint [internal/llm/test_connection.go:100-111]().

Sources: [internal/llm/test_connection.go:95-112](), [internal/llm/test_connection_test.go:169-200](), [app/chat_api.go:175-182]()

---

