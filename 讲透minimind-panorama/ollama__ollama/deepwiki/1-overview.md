<!-- source: DeepWiki mcp.deepwiki.com · repo ollama/ollama · page 1 Overview · fetched 2026-11-26 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/latest.yaml](.github/workflows/latest.yaml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [api/client.go](api/client.go)
- [api/client_test.go](api/client_test.go)
- [api/types.go](api/types.go)
- [cmd/cmd.go](cmd/cmd.go)
- [cmd/cmd_test.go](cmd/cmd_test.go)
- [cmd/interactive.go](cmd/interactive.go)
- [cmd/interactive_test.go](cmd/interactive_test.go)
- [docs/README.md](docs/README.md)
- [docs/api.md](docs/api.md)
- [docs/cloud.mdx](docs/cloud.mdx)
- [docs/cloud/api.mdx](docs/cloud/api.mdx)
- [docs/cloud/faq.mdx](docs/cloud/faq.mdx)
- [docs/cloud/model-lifecycle.mdx](docs/cloud/model-lifecycle.mdx)
- [docs/cloud/models.mdx](docs/cloud/models.mdx)
- [docs/development.md](docs/development.md)
- [docs/faq.mdx](docs/faq.mdx)
- [llama/server/CMakePresets.json](llama/server/CMakePresets.json)
- [scripts/build_docker.sh](scripts/build_docker.sh)
- [scripts/push_docker.sh](scripts/push_docker.sh)
- [scripts/tag_latest.sh](scripts/tag_latest.sh)
- [server/images.go](server/images.go)
- [server/images_test.go](server/images_test.go)
- [server/routes.go](server/routes.go)
- [server/routes_test.go](server/routes_test.go)

</details>



## Purpose and Scope

This page provides a high-level overview of Ollama's architecture, core components, and how they interact. It introduces the system from user-facing interfaces down to model execution, storage, and hardware abstraction.

Since this is a parent page, high-level summaries are provided below. For detailed information, see the respective child pages:
- **Key Concepts**: Core concepts like models, manifests, blobs, runners, schedulers, KV cache, cloud models, and content-addressable storage. For details, see [Key Concepts](#1.1).
- **System Requirements**: Platform requirements, supported operating systems, GPU requirements, and hardware recommendations. For details, see [System Requirements](#1.2).
- **Command Line Interface**: Comprehensive guide to `ollama` CLI commands and interactive mode features. For details, see [Command Line Interface](#1.3).

Sources: [README.md:1-50](), [server/routes.go:1-117]()

## What is Ollama?

Ollama is a local LLM runtime designed to run large language models on consumer hardware with minimal setup. It serves as both a model manager and an inference server [README.md:7-10](), [server/routes.go:110-116]().

**Core Capabilities**:
- **Model Management**: Pull models from the library, create custom models using `Modelfile` syntax, and manage local storage [README.md:82-86](), [cmd/cmd.go:148-166]().
- **Inference Execution**: Support for text generation (`/api/generate`), chat (`/api/chat`), and embeddings (`/api/embed`) [server/routes.go:110-116](), [api/types.go:62-185](), [docs/api.md:7-18]().
- **Hardware Acceleration**: Automatic detection and utilization of NVIDIA (CUDA), AMD (ROCm), Apple Silicon (Metal), and Vulkan backends [docs/development.md:19-56]().
- **API Compatibility**: Native REST API alongside compatibility layers for OpenAI and Anthropic message formats [docs/api.md:1-18](), [server/routes.go:34-54](), [README.md:58-68]().
- **Cloud Integration**: Support for remote inference via cloud models (using the `:cloud` suffix) and web search integration [server/routes.go:59-67](), [server/images.go:1-38]().

**Architecture Pattern**: Ollama follows a client-server model. The `ollama serve` command starts a background process (the server) that manages model lifecycles and hardware resources. The `ollama` CLI and other applications act as clients communicating over HTTP [api/client.go:36-41](), [server/routes.go:110-116]().

Sources: [README.md:7-40](), [server/routes.go:30-55](), [docs/api.md:1-20](), [docs/development.md:1-56](), [api/client.go:36-41]()

## Core System Components

### System Architecture Diagram
The following diagram bridges the high-level functional areas with specific code entities.

Title: "Ollama System Architecture and Code Entity Mapping"

```mermaid
graph TB
    subgraph ClientInterfaces["Client Interfaces"]
        CLI["cmd/cmd.go"]
        APIClient["api/client.go"]
        TUI["cmd/tui"]
    end
    
    subgraph APILayer["API Layer"]
        Routes["server/routes.go"]
        CloudProxy["internal/cloud"]
    end
    
    subgraph CoreServices["Core Services"]
        Scheduler["server.Scheduler"]
        ModelMgmt["server.Model"]
        Registry["manifest.Manifest"]
    end
    
    subgraph ExecutionLayer["Execution Layer"]
        LlamaServer["llm.LlamaServer"]
        Backends["llama.cpp / MLX"]
    end
    
    subgraph StorageLayer["Storage Layer"]
        Blobs["Content-Addressed Blobs"]
    end
    
    subgraph HardwareLayer["Hardware Layer"]
        Discovery["discover.GetGPUInfo"]
    end
    
    CLI --> Routes
    APIClient --> Routes
    Routes --> CloudProxy
    Routes --> Scheduler
    Routes --> ModelMgmt
    Scheduler --> LlamaServer
    LlamaServer --> Backends
    ModelMgmt --> Registry
    Registry --> Blobs
    Scheduler --> Discovery
```

Sources: [server/routes.go:30-116](), [cmd/cmd.go:1-60](), [server/images.go:66-100](), [api/client.go:36-41]()

**Core Components by Layer**:

| Layer | Component | File Location | Role |
|-------|-----------|---------------|------|
| **CLI** | Command Handlers | [cmd/cmd.go:1-60]() | Processes user commands like `run`, `create`, `pull`. |
| **API** | `Server` | [server/routes.go:110-116]() | Gin-based HTTP server handling `/api/*` and compatibility routes. |
| **Orchestration** | `Scheduler` | [server/routes.go:112]() | Manages the lifecycle of runners, including loading/unloading and VRAM allocation. |
| **Model Logic** | `Model` Struct | [server/images.go:66-100]() | Aggregates manifests, configuration, and layer paths (GGUF, adapters). |
| **Execution** | `LlamaServer` | [server/routes.go:43-55]() | Interface for interacting with the underlying inference backends. |
| **Discovery** | `GetGPUInfo` | [discover/discover.go:1-50]() | Logic for discovering GPU memory and compute capabilities. |

Sources: [server/routes.go:30-116](), [cmd/cmd.go:1-60](), [server/images.go:66-100](), [api/client.go:36-41]()

## High-Level Architecture

### Request Flow
When a user sends a prompt, the request traverses multiple layers to reach the hardware-accelerated runner.

Title: "Request Processing and Runner Scheduling Sequence"

```mermaid
sequenceDiagram
    participant User
    participant CLI as "cmd/cmd.go"
    participant Routes as "server/routes.go"
    participant Sched as "server/routes.go"
    participant Runner as "llm.LlamaServer"
    
    User->>CLI: "ollama run"
    CLI->>Routes: "POST /api/generate"
    Routes->>Routes: "GetModel()"
    Routes->>Sched: "scheduleRunner()"
    Sched->>Sched: "Check loaded runners"
    alt Model not loaded
        Sched->>Sched: "s.sched.getRunner()"
    end
    Sched-->>Routes: "runnerRef"
    Routes->>Runner: "Completion()"
    loop Streaming
        Runner-->>Routes: "Token"
        Routes-->>CLI: "JSON Chunk"
        CLI-->>User: "Display Text"
    end
```

**Key Interactions**:
- **Model Resolution**: The server resolves a name to a manifest and associated blobs via configuration lookups [server/routes.go:69-78]().
- **Runner Allocation**: `scheduleRunner` ensures a model is loaded and ready for inference, handling potential evictions of idle models [server/routes.go:110-116]().
- **Streaming**: Responses are typically streamed as newline-delimited JSON (ndjson) to provide real-time feedback [docs/api.md:30-33](), [api/client.go:170-210]().

Sources: [server/routes.go:69-116](), [api/client.go:170-210](), [docs/api.md:30-41]()

### Model Storage and Naming
Ollama uses a content-addressable storage (CAS) system. Models are defined by a **Manifest** which lists the digests of individual **Blobs** (layers) [server/images.go:66-100]().

- **Naming Convention**: `model:tag` (e.g., `gemma4:latest`). Tags default to `latest` [docs/api.md:22-25]().
- **Layer Types**: A model consists of multiple layers including base weights (GGUF or Safetensors), prompt templates, system messages, and configuration [server/images.go:66-100]().
- **Cloud Models**: Names suffixed with `:cloud` bypass local storage and are routed through a cloud proxy [server/routes.go:59-67](), [server/images.go:1-38]().

Sources: [server/images.go:66-100](), [docs/api.md:22-25](), [server/routes.go:59-67]()

## API Surface

The Ollama server exposes a REST API on port `11434` by default.

- **Native API**: `/api/generate`, `/api/chat`, `/api/embed`, `/api/pull`, `/api/push`, `/api/create`, `/api/tags` [docs/api.md:5-19]().
- **Compatibility Layers**:
  - **OpenAI**: Supports `/v1/chat/completions` and `/v1/embeddings` [server/routes.go:34-55]().
  - **Anthropic**: Supports the Messages API for compatibility with coding assistants [README.md:58-68]().
- **Streaming**: Most generation endpoints support streaming by default, which can be disabled via `stream: false` [api/types.go:86-88](), [docs/api.md:30-33]().

Sources: [docs/api.md:5-19](), [api/types.go:62-185](), [server/routes.go:34-55]()

## Scheduler and Memory Management

The `Scheduler` is responsible for resource management and orchestration [server/routes.go:110-116]().

- **Runner Lifecycle**: It tracks active instances, managing loading states and `keep_alive` durations [server/routes.go:110-116]().
- **Concurrency**: It handles concurrent requests and can manage multiple loaded models if VRAM capacity permits [api/types.go:114-121]().
- **Eviction**: When memory is full, the scheduler unloads least recently used models that have no active requests. Orphaned blobs are eligible for pruning after a grace period [server/images.go:40-43]().

Sources: [server/routes.go:110-116](), [api/types.go:114-121](), [server/images.go:40-43]()

## Summary of Key Features

| Feature | Description |
|---------|-------------|
| **Multi-Platform** | Native support for macOS, Windows, and Linux [README.md:11-35](). |
| **Tool Calling** | Models can interact with external tools via `/api/chat` [api/types.go:156-158](), [server/images.go:45-53](). |
| **Thinking Support** | Integration for reasoning models with specialized thinking output [api/types.go:107-112](), [server/images.go:45-53](). |
| **Multimodal** | Support for vision models that process images alongside text [api/types.go:99-102](), [server/images.go:45-53](). |
| **Image Generation** | Experimental support for diffusion-based image generation models [docs/api.md:1-19](), [server/images.go:53](). |

Sources: [README.md:11-35](), [api/types.go:59-185](), [server/images.go:40-53]()

---

