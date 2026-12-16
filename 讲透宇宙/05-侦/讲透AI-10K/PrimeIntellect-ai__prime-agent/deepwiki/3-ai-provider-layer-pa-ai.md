<!-- source: DeepWiki mcp.deepwiki.com · repo PrimeIntellect-ai/prime-agent · page 3 AI Provider Layer (pa-ai) · fetched 2026-11-19 -->

# AI Provider Layer (pa-ai)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pa-ai/src/providers/google.rs](crates/pa-ai/src/providers/google.rs)
- [crates/pa-ai/src/providers/google_shared.rs](crates/pa-ai/src/providers/google_shared.rs)
- [crates/pa-ai/src/providers/google_vertex.rs](crates/pa-ai/src/providers/google_vertex.rs)
- [crates/pa-ai/src/providers/mod.rs](crates/pa-ai/src/providers/mod.rs)
- [crates/pa-ai/src/providers/openai_completions/params.rs](crates/pa-ai/src/providers/openai_completions/params.rs)
- [crates/pa-ai/src/providers/openai_responses.rs](crates/pa-ai/src/providers/openai_responses.rs)
- [crates/pa-ai/src/providers/opencode_headers.rs](crates/pa-ai/src/providers/opencode_headers.rs)
- [crates/pa-ai/tests/opencode_session.rs](crates/pa-ai/tests/opencode_session.rs)
- [crates/pa-core/src/session_engine/compact_session/tests/split_turn.rs](crates/pa-core/src/session_engine/compact_session/tests/split_turn.rs)

</details>



The `pa-ai` crate serves as the unified LLM abstraction layer for Prime Agent [crates/pa-ai/src/lib.rs](). It provides a standardized interface for interacting with various AI providers, handling the complexities of varying API protocols, message formats, and streaming implementations. By translating provider-specific responses into a consistent internal protocol, it allows the higher-level agentic layers to remain model-agnostic.

Sources: [crates/pa-ai/src/lib.rs]()

## Core Responsibilities

The layer is designed to bridge the gap between "Natural Language Space" (the model's raw output) and "Code Entity Space" (structured Rust types and tool execution).

### Unified Interface
The primary entry points for the package are `stream` and `complete`. These functions resolve a model's registered API and delegate to the appropriate provider implementation. The `pa-ai` crate focuses on the core streaming logic and provider-specific implementations, while `pa-agent` provides the higher-level streaming and completion abstractions [crates/pa-agent/src/stream.rs]().

- **`stream`**: Provides a unified streaming interface for LLM completions [crates/pa-ai/src/lib.rs]().
- **`complete`**: Provides a unified non-streaming interface for LLM completions [crates/pa-ai/src/lib.rs]().

### Model Registry and Discovery
The package maintains an extensive registry of models, largely auto-generated from upstream sources like OpenRouter, Prime Inference, and provider-specific ETL pipelines.

- **`MODELS`**: A generated constant containing metadata for hundreds of models, including context windows, costs, and capability flags [crates/pa-ai/src/models_generated.rs]().
- **`get_model`**: The primary function to retrieve a typed `Model` object by provider and ID [crates/pa-ai/src/models.rs]().
- **`calculate_cost`**: Standardized token cost calculation based on model metadata [crates/pa-ai/src/models.rs]().

Sources: [crates/pa-ai/src/lib.rs](), [crates/pa-ai/src/models_generated.rs](), [crates/pa-ai/src/models.rs](), [crates/pa-agent/src/stream.rs]()

## Architecture Overview

The following diagrams illustrate how `pa-ai` maps high-level requests to specific code entities within the provider implementations and handles message transformation.

### Diagram: Request to Implementation Mapping
```mermaid
graph TD
    UserRequest["UserRequest(pa-agent)"] -- "calls stream()" --> PaAiStream["pa_ai::stream()"]
    PaAiStream -- "looks up" --> ModelRegistry["pa_ai::models::get_model()"]
    ModelRegistry -- "identifies" --> ModelEntity["pa_ai::types::Model"]
    
    subgraph "Provider Implementation Space (pa-ai)"
        ModelEntity -- "api: openai-completions" --> OpenAIComp["stream_openai_completions()"]
        ModelEntity -- "api: anthropic-messages" --> Anthropic["stream_anthropic()"]
        ModelEntity -- "api: bedrock-converse" --> Bedrock["stream_bedrock_converse()"]
        ModelEntity -- "api: google-generative-ai" --> Google["stream_google()"]
        ModelEntity -- "api: openai-responses" --> OpenAIResp["stream_openai_responses()"]
    end

    OpenAIComp -- "uses" --> EventStream["AssistantMessageEventStream"]
    Anthropic -- "uses" --> EventStream
    Bedrock -- "uses" --> EventStream
    Google -- "uses" --> EventStream
    OpenAIResp -- "uses" --> EventStream
```
Sources: [crates/pa-ai/src/lib.rs](), [crates/pa-ai/src/models.rs](), [crates/pa-ai/src/providers/openai_completions/params.rs](), [crates/pa-ai/src/providers/openai_responses.rs](), [crates/pa-ai/src/providers/google.rs](), [crates/pa-ai/src/providers/google_vertex.rs]()

### Diagram: Message Transformation Data Flow
This diagram shows how the system bridges the gap between raw provider payloads in Natural Language Space and the internal `AssistantMessage` structure in Code Entity Space.

```mermaid
graph LR
    subgraph "Natural Language Space"
        RawChunk["Provider SSE/JSON Chunk"]
    end

    subgraph "Code Entity Space"
        SseDecoder["SseDecoder(utils_inner::sse)"]
        StreamingState["StreamingState(provider::stream)"]
        JsonAccumulator["StreamingJsonAccumulator(utils_inner::json_parse)"]
        EventWriter["AssistantMessageEventWriter(event_stream)"]
    end

    RawChunk -- "decodes" --> SseDecoder
    SseDecoder -- "processes" --> StreamingState
    StreamingState -- "accumulates JSON" --> JsonAccumulator
    StreamingState -- "writes events" --> EventWriter
    EventWriter -- "emits" --> AssistantMessage["AssistantMessage(pa_agent::types)"]
```
Sources: [crates/pa-ai/src/providers/google.rs](), [crates/pa-ai/src/providers/google_vertex.rs](), [crates/pa-ai/src/providers/openai_responses.rs]()

## Sub-Subsystems

The `pa-ai` crate is divided into several specialized areas covered in detail by child pages:

- **[Streaming Protocol and Providers](#3.1)** — Covers SSE/stream handling for OpenAI completions, Anthropic, Bedrock; HTTP utilities, stream failure handling, provider retry and auto-retry, usage/cost accounting.
- **[Model Registry and Resolution](#3.2)** — pa-models bundled catalog, models_generated.rs, model resolver and scoped models, context windows, startup catalog refresh.
- **[Authentication and Login Flows](#3.3)** — Subscription and API-key login, Anthropic/Codex OAuth, auth storage and token refresh, MCP OAuth login, provider auth UI.

Sources: [crates/pa-ai/src/types.rs]()

## Streaming Protocol and Providers

The `pa-ai` crate handles the intricate details of streaming responses from various LLM providers, including Server-Sent Events (SSE) decoding, managing partial message states, and robust error handling. For details, see [Streaming Protocol and Providers](#3.1).

Sources: [crates/pa-ai/src/providers/google.rs](), [crates/pa-ai/src/providers/openai_responses.rs]()

## Model Registry and Resolution

The `pa-ai` crate includes a comprehensive model catalog, primarily defined in `models_generated.rs` [crates/pa-ai/src/models_generated.rs](). This module provides detailed metadata for a wide range of LLMs, including their IDs, names, API types, providers, cost structures, context windows, and maximum token limits. For details, see [Model Registry and Resolution](#3.2).

Sources: [crates/pa-ai/src/models_generated.rs](), [crates/pa-ai/src/models.rs]()

## Authentication and Login Flows

The `pa-ai` crate interacts with authentication mechanisms to secure access to AI providers. It relies on environment configuration utilities and credential storage helpers to retrieve API keys and manage OAuth tokens. For details, see [Authentication and Login Flows](#3.3).

Sources: [crates/pa-ai/src/providers/google_vertex.rs]()

---
**Sources:**
- [crates/pa-ai/src/lib.rs]()
- [crates/pa-ai/src/models.rs]()
- [crates/pa-ai/src/models_generated.rs]()
- [crates/pa-ai/src/providers/google.rs]()
- [crates/pa-ai/src/providers/google_vertex.rs]()
- [crates/pa-ai/src/providers/openai_completions/params.rs]()
- [crates/pa-ai/src/providers/openai_responses.rs]()
- [crates/pa-ai/src/types.rs]()
- [crates/pa-agent/src/stream.rs]()

---

