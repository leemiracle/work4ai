<!-- source: DeepWiki mcp.deepwiki.com · repo mudler/LocalAI · page 15 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/adding-backends.md](.agents/adding-backends.md)
- [.agents/ai-coding-assistants.md](.agents/ai-coding-assistants.md)
- [.agents/api-endpoints-and-auth.md](.agents/api-endpoints-and-auth.md)
- [.agents/building-and-testing.md](.agents/building-and-testing.md)
- [.agents/coding-style.md](.agents/coding-style.md)
- [.agents/localai-assistant-mcp.md](.agents/localai-assistant-mcp.md)
- [.air.toml](.air.toml)
- [.dockerignore](.dockerignore)
- [.env](.env)
- [.gitignore](.gitignore)
- [.golangci.yml](.golangci.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [backend/go/sam3-cpp/CMakeLists.txt](backend/go/sam3-cpp/CMakeLists.txt)
- [backend/go/sam3-cpp/cpp/gosam3.cpp](backend/go/sam3-cpp/cpp/gosam3.cpp)
- [backend/go/sam3-cpp/cpp/gosam3.h](backend/go/sam3-cpp/cpp/gosam3.h)
- [core/cli/mcp_server.go](core/cli/mcp_server.go)
- [core/http/endpoints/mcp/executor.go](core/http/endpoints/mcp/executor.go)
- [core/http/endpoints/mcp/localai_assistant.go](core/http/endpoints/mcp/localai_assistant.go)
- [core/schema/gallery-model.schema.json](core/schema/gallery-model.schema.json)
- [core/services/localaitools/server.go](core/services/localaitools/server.go)
- [core/services/localaitools/user.go](core/services/localaitools/user.go)
- [core/services/studio/assistant.go](core/services/studio/assistant.go)
- [core/services/studio/clientfiles.go](core/services/studio/clientfiles.go)
- [core/services/studio/localaigroups_test.go](core/services/studio/localaigroups_test.go)
- [docker-compose.yaml](docker-compose.yaml)
- [docs/content/reference/_index.md](docs/content/reference/_index.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [pkg/model/initializers.go](pkg/model/initializers.go)
- [pkg/model/loader.go](pkg/model/loader.go)
- [pkg/model/loader_test.go](pkg/model/loader_test.go)
- [pkg/model/model.go](pkg/model/model.go)
- [pkg/model/process.go](pkg/model/process.go)
- [pkg/model/process_exit_test.go](pkg/model/process_exit_test.go)

</details>



This page provides definitions of codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the LocalAI project (including LocalAI Studio, agent loops, add-on gateways, connectors, tool groups, and runtime subsystems), complete with code pointers and architectural mappings.

## Core Concepts

### ModelLoader
The central management component responsible for the lifecycle of AI models. It handles loading models into memory, tracking their status, and delegating to specific backends.
*   **Implementation**: Defined as a struct in `pkg/model/loader.go` [pkg/model/loader.go:86-120]().
*   **Key Function**: `grpcModel` in `pkg/model/initializers.go` handles the gRPC client lifecycle and initiates the model loading sequence [pkg/model/initializers.go:75-129]().
*   **LRU Support**: Uses the `WatchDog` (`wd`) to register model sizes for eviction when resources are constrained [pkg/model/initializers.go:192-193]().
Sources: [pkg/model/loader.go:86-120](), [pkg/model/initializers.go:75-129](), [pkg/model/initializers.go:192-193]()

### Backend
An external process or library that performs the actual inference. LocalAI supports a vast array of backends (e.g., `llama-cpp`, `vllm`, `transformers`, `diffusers`).
*   **Internal Backends**: Built-in logic or C++ binaries managed by LocalAI.
*   **External Backends**: User-defined or gallery-installed backends that communicate via gRPC.
*   **Aliases**: Generic names are mapped to specific implementations in `pkg/model/initializers.go` [pkg/model/initializers.go:26-39]().
Sources: [pkg/model/initializers.go:21-47]()

### gRPC Model Process
The mechanism by which LocalAI starts and communicates with backends. Every inference request is translated into a gRPC call to a backend-specific server.
*   **Flow**: `ModelLoader` spawns a process -> waits for health check -> calls `LoadModel` via gRPC.
*   **Implementation**: `spawnGRPCModel` starts the backend process (or attaches to a remote address) and issues the `LoadModel` RPC [pkg/model/initializers.go:137-198]().
Sources: [pkg/model/initializers.go:137-198]()

### WatchDog (WD)
A resource management component that monitors system state and manages the **LRU (Least Recently Used)** eviction of models to prevent Out-Of-Memory (OOM) errors.
*   **Implementation**: Integrated into `ModelLoader` to track model usage and memory pressure [pkg/model/loader.go:92-92]().
Sources: [pkg/model/loader.go:92-92]()

---

## Studio, Agents, and Add-on Domain Concepts

### Studio & Chats Subsystem
The server-side conversation and agent management engine located in `core/services/studio`. Unlike OpenAI-compatible stateless endpoints (`/v1/chat/completions`), Studio manages persistent chat sessions, conversational turns, event ring buffers, streaming state via Server-Sent Events (SSE), and background task loops.
Sources: [core/services/studio/localaigroups.go:1-50]()

### Add-on Platform & Manifests
An extension framework defined under `pkg/addons/contract` and orchestrated by `core/services/addons`. Add-ons supply manifests detailing feature levels, tool definitions, display configurations, permissions, skills, credentials, and connector contracts.
Sources: [pkg/addons/contract/manifest.go:1-50]()

### Tool Groups
Built-in and external collections of tools offered to chat turns. As implemented in `core/services/studio/localaigroups.go`, LocalAI defines primary tool groups:
*   **`localai_client`**: Exposes client inference capabilities (image generation, audio transcription, embeddings, reranking) based on user permissions and model availability [core/services/studio/localaigroups.go:1-40]().
*   **`localai_admin`**: Exposes server management utilities (installing/removing models and backends, editing configuration) restricted to administrators [core/services/studio/localaigroups.go:1-40]().
Sources: [core/services/studio/localaigroups.go:1-50]()

### Connectors and Bindings
Messaging integrations (e.g., Telegram, Slack, Discord) that bridge external chat platforms to saved LocalAI agents. Managed via `core/services/studio connectors`, bindings configure security scopes, grants, credentials, and owner routing.
Sources: [README.md:19-21]()

### Grants and Egress Ceilings
Security and capability restrictions applied to conversational agents and unattended runs. Grants control whether background tasks or connectors are permitted to consume compute tokens or communicate with external endpoints.
Sources: [README.md:19-21]()

### Loops, Goals, and Waits
Advanced agentic execution structures managed in the Studio loop service. Loops enable autonomous multi-turn task execution driven by defined goals, utilizing wait/promise guards and sub-agent spawning.
Sources: [README.md:19-21]()

### Change Proposals and Voice Profiles
*   **Change Proposal**: A transactional review flow where an add-on or tool proposes modifications that require explicit user receipt, review, and confirmation before application [core/http/react-ui/public/locales/en/chats.json:1-50]().
*   **Voice Profile**: User-specific voice characteristics and audio samples stored in the voiceprofile repository and referenced via `localai://voice-profiles` URIs in text-to-speech and realtime audio APIs.
Sources: [core/http/react-ui/public/locales/en/chats.json:1-50]()

---

## Code Entity Mapping

### Natural Language Space to Code Entity Space: Inference Flow
The following diagram bridges the high-level concept of "Running a Chat Completion" to the specific code entities involved in the Go core and backends.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["'User sends /v1/chat/completions'"]
    end

    subgraph "Code Entity Space (core & pkg/model)"
        Route["'RegisterOpenAIEndpoints'"]
        ChatCompletionHandler["'ChatCompletionEndpoint'"]
        ModelLoaderLoadModel["'ModelLoader.LoadModel' in pkg/model/loader.go"]
        SpawnGRPCModel["'spawnGRPCModel' in pkg/model/initializers.go"]
    end

    subgraph "External Process Space"
        BackendGRPCServer["'grpc-server' process"]
        LoadModelRPC["'LoadModel' RPC"]
        PredictRPC["'Predict' RPC"]
    end

    UserRequest --> Route
    Route --> ChatCompletionHandler
    ChatCompletionHandler --> ModelLoaderLoadModel
    ModelLoaderLoadModel --> SpawnGRPCModel
    SpawnGRPCModel -- "gRPC: LoadModel()" --> BackendGRPCServer
    BackendGRPCServer -- "Model Loaded" --> SpawnGRPCModel
    ChatCompletionHandler -- "gRPC: Predict()" --> BackendGRPCServer
    BackendGRPCServer -- "Prediction Result" --> ChatCompletionHandler
```
Sources: [pkg/model/loader.go:86-120](), [pkg/model/initializers.go:137-198]()

### Natural Language Space to Code Entity Space: Studio Chat Turn & Tool Execution
This diagram maps the user-facing Studio chat action to the corresponding service and tool group registration logic.

```mermaid
graph TD
    subgraph "Natural Language Space"
        ChatTurnRequest["'User sends message in Studio chat'"]
    end

    subgraph "Code Entity Space (core/services/studio)"
        StudioService["'Service' in core/services/studio"]
        RegisterGroups["'registerLocalAIGroups' in core/services/studio/localaigroups.go"]
    end

    ChatTurnRequest --> StudioService
    StudioService --> RegisterGroups
```
Sources: [core/services/studio/localaigroups.go:1-50]()

---

## Domain Specific Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **AIO Images** | "All-in-One" Docker images containing multiple backends and pre-configured models. | [README.md:42-46]() |
| **Backend Alias** | A mapping of a generic name (e.g., `llama`) to a specific implementation (`llama-cpp`). | [pkg/model/initializers.go:26-39]() |
| **CloudProxyBackend** | A proxy backend that forwards requests to external AI providers, potentially with PII redaction. | [pkg/model/initializers.go:69-69]() |
| **LocalAIProxyBackend** | A proxy backend for forwarding requests to another LocalAI instance. | [pkg/model/initializers.go:70-70]() |
| **Model Router** | A callback used in distributed mode to delegate model loading to a remote node. | [pkg/model/loader.go:59-63]() |
| **Distributed Mode** | Running LocalAI where inference is sharded or routed across multiple peer nodes. | [pkg/model/initializers.go:79-88]() |
| **ModelLoadCooldownError** | An error indicating a model load was skipped due to a recent failure and an active cooldown period. | [pkg/model/loader.go:150-151]() |
| **Strata** | A storage and utility backend providing high-level database persistence or caching layers. | [pkg/model/initializers.go:63-64]() |
| **Host Grant** | Permission mapping granting add-ons or connectors access to specific host resources and execution domains. | [pkg/addons/contract/manifest.go:1-50]() |

Sources: [pkg/model/initializers.go:26-70](), [pkg/model/loader.go:59-63](), [pkg/model/loader.go:150-151](), [pkg/addons/contract/manifest.go:1-50]()

---

## Technical Abbreviations

*   **GGUF**: The primary file format for `llama.cpp` models, optimized for CPU/GPU inference.
*   **ROCm**: Radeon Open Compute, AMD's GPU acceleration platform.
*   **MCP**: Model Context Protocol, used for connecting AI models to external tools and data sources [go.mod:45-45]().
*   **PII**: Personally Identifiable Information, often subject to redaction or routing policies.
*   **SSE**: Server-Sent Events, utilized for streaming chat completions and event log persistence in Studio.

Sources: [go.mod:45-45]()