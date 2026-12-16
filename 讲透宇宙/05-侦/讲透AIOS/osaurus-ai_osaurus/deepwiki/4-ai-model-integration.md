<!-- source: DeepWiki mcp.deepwiki.com · repo osaurus-ai/osaurus · page 4 AI Model Integration · fetched 2026-11-16 -->

# AI Model Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Packages/OsaurusCore/Models/API/OpenAIAPI.swift](Packages/OsaurusCore/Models/API/OpenAIAPI.swift)
- [Packages/OsaurusCore/Networking/HTTPHandler.swift](Packages/OsaurusCore/Networking/HTTPHandler.swift)
- [Packages/OsaurusCore/Services/Chat/ChatEngine.swift](Packages/OsaurusCore/Services/Chat/ChatEngine.swift)
- [Packages/OsaurusCore/Services/Inference/ModelService.swift](Packages/OsaurusCore/Services/Inference/ModelService.swift)
- [Packages/OsaurusCore/Tests/Chat/ChatEngineTests.swift](Packages/OsaurusCore/Tests/Chat/ChatEngineTests.swift)

</details>



This page provides a high-level overview of how chat requests are routed to local MLX models or remote provider APIs, the `ModelService` and `ToolCapableService` protocol hierarchy, and the shared data structures that coordinate inference.

Osaurus functions as a dual-path AI runtime on macOS, enabling fully on-device execution via Apple Silicon acceleration with MLX models alongside cloud-managed remote provider APIs.

- For deep technical details on MLX model loading, residency policy, mixing, and batching, see [Local Inference with MLX](#4.1).
- For remote provider API integration, streaming, tool call handling, and OAuth flows, see [Remote Providers](#4.2).
- For model discovery, downloading models from HuggingFace, capability detection, and diagnostics, see [Model Management](#4.3).
- For the Osaurus Router managed cloud inference pathway with billing and session orchestration, see [Osaurus Router](#4.4).
- For fallback core models, embeddings, and image generation bridges, see [Core Model, Embeddings, and Image Generation](#4.5).

---

## Protocol Hierarchy and Service Architecture

All inference backends implement the `ModelService` protocol, which defines the core interface for model availability, model routing, one-shot generation, and streaming deltas. Backends capable of supporting tool calls (OpenAI-style function calls) implement the extended `ToolCapableService` protocol.

### ModelService Protocol Hierarchy and Dispatch

```mermaid
classDiagram
    class "ModelService" {
        <<protocol>>
        +String id
        +Bool isAvailable()
        +Bool handles(String? requestedModel)
        +AsyncThrowingStream streamDeltas(...)
    }
    class "ToolCapableService" {
        <<protocol>>
        +AsyncThrowingStream streamWithTools(...)
    }
    class "FoundationModelService" {
        +Bool handles(String? requestedModel)
    }
    class "MLXService" {
        +[String] getAvailableModels()
    }
    class "RemoteProviderService" {
        +RemoteProvider provider
        +Bool handles(String? requestedModel)
    }
    "ModelService" <|-- "ToolCapableService"
    "ModelService" <|.. "FoundationModelService"
    "ToolCapableService" <|.. "MLXService"
    "ToolCapableService" <|.. "RemoteProviderService"
```

| Protocol / Class          | Role                                                                                                   |
|--------------------------|--------------------------------------------------------------------------------------------------------|
| `ModelService`           | Base contract for all inference backends, defining capability checks and streaming generation methods [Packages/OsaurusCore/Services/Inference/ModelService.swift:1-130](). |
| `ToolCapableService`     | Extension adding native support for multi-turn tool invocations with structured arguments.              |
| `FoundationModelService` | Apple Framework wrapper handling `"default"` or empty model selections, providing fallback inference.  |
| `MLXService`             | Local Apple Silicon MLX service wrapping the `ModelRuntime` actor for accelerated inference [Packages/OsaurusCore/Services/Inference/MLXService.swift:18-21](). |
| `RemoteProviderService`  | Proxy to remote APIs (OpenAI, Anthropic, Gemini, Osaurus Router) handling streaming and tool call routing [Packages/OsaurusCore/Services/Provider/RemoteProviderService.swift:145-154](). |

Sources: [Packages/OsaurusCore/Services/Inference/ModelService.swift:1-130](), [Packages/OsaurusCore/Services/Inference/MLXService.swift:18-21]()

---

## `ChatEngine` and Request Routing

`ChatEngine` is a Swift actor that orchestrates model routing, parameter assembly, and streaming generation across the installed local and connected remote services [Packages/OsaurusCore/Services/Chat/ChatEngine.swift:10-57]().

When a chat completion request arrives, `ChatEngine` invokes `prepareDispatch` to resolve the appropriate `ModelRoute` based on the requested model ID, availability, and capabilities of local or remote services. It also assembles generation parameters and asynchronously fetches connected remote provider services [Packages/OsaurusCore/Services/Chat/ChatEngine.swift:130-144]().

### ChatEngine Request Routing and Dispatch Pipeline

```mermaid
flowchart TD
    REQ["ChatCompletionRequest"] --> CE["ChatEngine.prepareDispatch()"]
    CE --> ROUTE{"ModelRoute Resolution"}
    
    ROUTE --> |"Local MLX"| MLX["MLXService"]
    ROUTE --> |"Remote API"| RPS["RemoteProviderService"]
    ROUTE --> |"Fallback"| FMS["FoundationModelService"]
    ROUTE --> |"Unresolved"| ERR["throw EngineError.modelNotFound"]

    MLX --> EXEC["streamChat() / completeChat()"]
    RPS --> EXEC
    FMS --> EXEC
    
    EXEC --> TRACE["TTFTTrace.mark()"]
    EXEC --> MAP["GenerationEventMapper.map()"]
```

`ChatEngine` also classifies routing failures with the `EngineError` type, which allows the HTTP layer (`HTTPHandler`) to send precise HTTP status codes such as `404 Not Found` for missing models or `503 Service Unavailable` for disconnected remotes rather than generic 500 errors [Packages/OsaurusCore/Services/Chat/ChatEngine.swift:59-113](), [Packages/OsaurusCore/Networking/HTTPHandler.swift:197-207]().

Sources: [Packages/OsaurusCore/Services/Chat/ChatEngine.swift:10-57](), [Packages/OsaurusCore/Services/Chat/ChatEngine.swift:130-144](), [Packages/OsaurusCore/Services/Chat/ChatEngine.swift:59-113](), [Packages/OsaurusCore/Networking/HTTPHandler.swift:197-207]()

---

## Shared Data Structures and Parameters

- **`GenerationParameters`**: This struct unifies all sampling configuration (temperature, top_p, max tokens, repetition penalties, deterministic random seeds, JSON output mode), session context IDs, idempotency keys, and `loadIntent` flags. These parameters flow from the front-end or API down through `ChatEngine` to whichever model backend is selected [Packages/OsaurusCore/Services/Inference/ModelService.swift:10-130]().

- **`ModelRuntimeEvent`**: A unified event enumeration that streams tokens, reasoning annotations, prefill progress, tool invocation requests, and completion signals. Both local MLX and remote provider adapters map their backend-specific events into this protocol for a unified consumption pipeline.

Sources: [Packages/OsaurusCore/Services/Inference/ModelService.swift:10-130](), [Packages/OsaurusCore/Services/ModelRuntime/Events.swift:10-56]()

---

## Bridging Natural Language Request Flow to Code Entities

This diagram connects the user-facing natural language chat input to the internal code entities handling inference routing and execution, highlighting where local vs remote backend selections occur.

### Natural Language to Code Entity Flow

```mermaid
flowchart LR
    NL_INPUT["User Natural Language Request"] --> HTTP_API["HTTP API Handler\n`HTTPHandler` (Packages/OsaurusCore/Networking/HTTPHandler.swift)"]
    HTTP_API --> CE["ChatEngine (actor)\n`ChatEngine` (Packages/OsaurusCore/Services/Chat/ChatEngine.swift)"]
    CE --> ROUTE["ModelRoute Resolution"]
    
    ROUTE -->|Local ModelID| MLX["Local MLX Model\n`MLXService` -> `ModelRuntime`"]
    ROUTE -->|Remote ModelID| RP["Remote API Provider\n`RemoteProviderService`"]
    ROUTE -->|Fallback| FOUNDATION["Foundation Model\n`FoundationModelService`"]
```

- `HTTPHandler` receives requests and dispatches them to `ChatEngine`.
- `ChatEngine` queries installed local models (`MLXService`), fetches connected remote providers (`RemoteProviderService`), and decides where to route.
- Routed requests are then streamed or completed through the appropriate model service.

Sources: [Packages/OsaurusCore/Networking/HTTPHandler.swift:1-209](), [Packages/OsaurusCore/Services/Chat/ChatEngine.swift:10-57](), [Packages/OsaurusCore/Services/Inference/ModelService.swift:1-130]()

---

## Child Page Overview

For in-depth documentation on each subsystem related to AI model integration, refer to the following child pages:

- **Local Inference with MLX ([Local Inference with MLX](#4.1))**  
  Covers the `ModelRuntime` actor, model loading policies, cold-load admission gates, continuous batching with `MLXBatchAdapter` and `BatchEngine`, native Metal Tokenizer Protocol (MTP), tokenizer loading, and streaming generation event mapping.

- **Remote Providers ([Remote Providers](#4.2))**  
  Details the `RemoteProviderManager`, `RemoteProviderService`, API integrations for OpenAI, Gemini, Anthropic, Fireworks; SSE streaming; tool call handling; OAuth flows; provider presets and diagnostics.

- **Model Management ([Model Management](#4.3))**  
  Documents `ModelManager`, `MLXModel`, model downloads and deletions via HuggingFaceService, `ModelOptions` and profiles, `ModelPickerView`, media and reasoning capability detection, compatibility diagnostics, and the `ExternalModelLocator`.

- **Osaurus Router ([Osaurus Router](#4.4))**  
  Explains the managed cloud inference path routing, Osaurus ID session management, billing credit system, `RouterAccountUsageCenter`, `RouterBillingLedger`, idempotency, and the `CreditsView` UI.

- **Core Model, Embeddings, and Image Generation ([Core Model, Embeddings, and Image Generation](#4.5))**  
  Covers fallback core models via `CoreModelService`, embedding pathways in `EmbeddingService` and `MetalSafeEmbedder`, embedding model selection policies, and the image generation bridge (`ImageGenerationService`, `ImageModelDownloadService`, `ImageGenerationView`).

---

This parent page establishes the foundation of how Osaurus integrates AI models, both local and remote, under a unified abstraction layer for the rest of the app and APIs.

Sources:  
[Packages/OsaurusCore/Services/Inference/ModelService.swift:1-130](),  
[Packages/OsaurusCore/Services/Chat/ChatEngine.swift:1-136](),  
[Packages/OsaurusCore/Networking/HTTPHandler.swift:1-209](),  
[Packages/OsaurusCore/Models/API/OpenAIAPI.swift:10-162]()

---

