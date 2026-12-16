<!-- source: DeepWiki mcp.deepwiki.com · repo ollama/ollama · page 2 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/client.go](api/client.go)
- [api/client_test.go](api/client_test.go)
- [api/types.go](api/types.go)
- [cmd/cmd.go](cmd/cmd.go)
- [cmd/cmd_test.go](cmd/cmd_test.go)
- [cmd/interactive.go](cmd/interactive.go)
- [cmd/interactive_test.go](cmd/interactive_test.go)
- [docs/api.md](docs/api.md)
- [envconfig/config.go](envconfig/config.go)
- [envconfig/config_test.go](envconfig/config_test.go)
- [llm/server.go](llm/server.go)
- [server/images.go](server/images.go)
- [server/model.go](server/model.go)
- [server/routes.go](server/routes.go)
- [server/routes_generate_test.go](server/routes_generate_test.go)
- [server/routes_test.go](server/routes_test.go)
- [server/sched.go](server/sched.go)
- [server/sched_test.go](server/sched_test.go)

</details>



This page provides a high-level overview of Ollama's system architecture, covering the layered design from HTTP API endpoints through request scheduling, model execution backends, storage layers, and cloud proxy capabilities.

For deep technical details, see the child pages:
- [HTTP Server and API Layer](#2.1) — Detail the Gin-based HTTP server, route handlers, middleware stack, cloud proxy passthrough, and how requests flow through the API layer.
- [Request Scheduling and Runner Management](#2.2) — Explain the `server.Scheduler`'s role in managing model loading, runner lifecycle, reference counting, session duration, VRAM placement, OOM retry, and concurrent request handling.
- [Model Execution Pipeline](#2.3) — Describe the complete inference pipeline from prompt construction and token input through batching, forward passes, sampling, and response streaming.
- [Storage and Blob Transfer](#2.4) — Explain the content-addressable storage system, manifest structure, blob organization, the `transfer/` package, and download/upload mechanisms with authentication.

## System Overview

Ollama is organized as a layered Go application where each layer interacts via well-defined interfaces and Go channels.

Title: High-Level Architecture Component Flow
```mermaid
graph TB
    subgraph "ClientLayer"
        CLI["cmd.go"]
        HTTPAPI["api.Client"]
    end
    
    subgraph "APILayer"
        Routes["server.Server"]
        Middleware["middleware.go"]
    end
    
    subgraph "OrchestrationLayer"
        Scheduler["server.Scheduler"]
        RunnerRef["server.runnerRef"]
    end
    
    subgraph "ExecutionLayer"
        LlamaServer["llm.LlamaServer"]
        OServer["llm.NewLlamaServerRunner"]
        LServer["llm.NewLlamaServer"]
    end
    
    subgraph "StorageLayer"
        ModelEntity["server.Model"]
        Blobs["envconfig.Models"]
    end
    
    CLI --> Routes
    HTTPAPI --> Routes
    Routes --> Scheduler
    Scheduler --> RunnerRef
    RunnerRef --> LlamaServer
    LlamaServer --> OServer
    LlamaServer --> LServer
    Scheduler --> ModelEntity
    ModelEntity --> Blobs
```

Sources: [server/routes.go:110-116](), [server/sched.go:62-83](), [llm/server.go:58-77](), [server/images.go:66-100]()

### Layer Responsibilities

| Layer | Primary Components | Responsibilities |
|-------|-------------------|------------------|
| **Client** | `cmd/cmd.go`, `api/client.go` | CLI commands, API client requests, TUI management, and streaming response handling [api/client.go:170-248](). |
| **API** | `server/routes.go`, `middleware/` | Route handling via Gin, request validation, cloud proxying, and authentication challenges [server/routes.go:1-54](). |
| **Orchestration** | `server/sched.go` | Model scheduling, runner lifecycle, concurrency control, and GPU/VRAM allocation [server/sched.go:62-83](). |
| **Execution** | `llm/server.go`, `runner/` | Subprocess management, model loading, tokenizer integration, and inference execution [llm/server.go:104-118](). |
| **Storage** | `server/images.go`, `manifest/` | Content-addressable blob storage, manifest parsing, and model capability detection [server/images.go:101-130](). |

Sources: [server/routes.go:34-54](), [server/sched.go:62-83](), [llm/server.go:104-118](), [api/client.go:170-248](), [server/images.go:101-130]()

## HTTP Server and API Layer

The HTTP server is constructed using the Gin web framework inside `server/routes.go`. It registers native Ollama endpoints (`/api/generate`, `/api/chat`, `/api/embeddings`) as well as compatibility layers, handling CORS, error formatting, and cloud model proxying passthrough via `internal/cloud` [server/routes.go:34-54]().

For implementation details, request validation flow, and middleware stacks, see [HTTP Server and API Layer](#2.1).

Sources: [server/routes.go:34-54](), [server/routes.go:110-116]()

## Request Scheduling and Runner Management

The `Scheduler` struct defined in `server/sched.go` manages the queue of inference requests and coordinates runner instantiation. It tracks loaded models via `runnerRef` instances, manages reference counting, enforces concurrency limits, and handles automatic keep-alive expiration timers [server/sched.go:62-83]().

For details on scheduling algorithms, OOM recovery, and session duration management, see [Request Scheduling and Runner Management](#2.2).

Sources: [server/sched.go:62-83](), [server/sched.go:131-146]()

## Model Execution Pipeline

The execution engine abstracts inference runtimes behind the `llm.LlamaServer` interface (`llm/server.go`), dispatching calls to either external `llama-server` binaries for GGUF models or platform-specific runner bindings [llm/server.go:58-77]().

Title: Execution Subsystem Dispatch Pipeline
```mermaid
graph LR
    subgraph "LLMPackage"
        LS["llm.LlamaServer"]
        NLR["llm.NewLlamaServerRunner"]
        NLS["llm.NewLlamaServer"]
    end

    subgraph "Backends"
        LC["llama-server"]
        MLX["mlxrunner"]
        IMG["imagegen"]
    end

    LS --> NLR
    LS --> NLS
    NLS --> LC
    NLR --> MLX
    NLR --> IMG
```

Sources: [llm/server.go:58-77](), [llm/server.go:104-118](), [server/sched.go:27-27]()

For details on tokenization, batching, forward passes, streaming responses, and sampling, see [Model Execution Pipeline](#2.3).

Sources: [llm/server.go:58-77](), [llm/server.go:104-118]()

## Storage and Blob Transfer

Ollama uses a content-addressable storage (CAS) model residing under the path configured by `envconfig.Models()` (`~/.ollama/models`) [envconfig/config.go:111-124](). Model layers, configurations, and adapters are stored as content-hashed blobs, referenced by JSON manifests [server/images.go:27]().

For details on manifest schemas, blob verification, WWW-Authenticate challenge-response transfer flows, and quantization types, see [Storage and Blob Transfer](#2.4).

Sources: [envconfig/config.go:111-124](), [server/images.go:27](), [server/images.go:66-100]()

---

