<!-- source: DeepWiki mcp.deepwiki.com · repo mudler/LocalAI · page 6 Backend Development · fetched 2026-11-19 -->

# Backend Development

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
- [.golangci.yml](.golangci.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [backend/backend.proto](backend/backend.proto)
- [backend/go/sam3-cpp/CMakeLists.txt](backend/go/sam3-cpp/CMakeLists.txt)
- [backend/go/sam3-cpp/cpp/gosam3.cpp](backend/go/sam3-cpp/cpp/gosam3.cpp)
- [backend/go/sam3-cpp/cpp/gosam3.h](backend/go/sam3-cpp/cpp/gosam3.h)
- [core/backend/options.go](core/backend/options.go)
- [core/cli/mcp_server.go](core/cli/mcp_server.go)
- [core/config/backend_capabilities.go](core/config/backend_capabilities.go)
- [core/config/backend_capabilities_test.go](core/config/backend_capabilities_test.go)
- [core/config/gguf_media_marker_test.go](core/config/gguf_media_marker_test.go)
- [core/config/meta/registry.go](core/config/meta/registry.go)
- [core/config/model_config.go](core/config/model_config.go)
- [core/config/model_config_loader.go](core/config/model_config_loader.go)
- [core/config/model_config_loader_test.go](core/config/model_config_loader_test.go)
- [core/config/model_config_revision_stability_test.go](core/config/model_config_revision_stability_test.go)
- [core/config/model_config_test.go](core/config/model_config_test.go)
- [core/config/model_test.go](core/config/model_test.go)
- [core/http/endpoints/mcp/executor.go](core/http/endpoints/mcp/executor.go)
- [core/http/endpoints/mcp/localai_assistant.go](core/http/endpoints/mcp/localai_assistant.go)
- [core/http/middleware/request_config_revision_test.go](core/http/middleware/request_config_revision_test.go)
- [core/schema/gallery-model.schema.json](core/schema/gallery-model.schema.json)
- [core/services/localaitools/server.go](core/services/localaitools/server.go)
- [core/services/localaitools/user.go](core/services/localaitools/user.go)
- [core/services/studio/assistant.go](core/services/studio/assistant.go)
- [core/services/studio/clientfiles.go](core/services/studio/clientfiles.go)
- [core/services/studio/localaigroups_test.go](core/services/studio/localaigroups_test.go)
- [docs/content/reference/_index.md](docs/content/reference/_index.md)
- [pkg/grpc/backend.go](pkg/grpc/backend.go)
- [pkg/grpc/base/base.go](pkg/grpc/base/base.go)
- [pkg/grpc/client.go](pkg/grpc/client.go)
- [pkg/grpc/embed.go](pkg/grpc/embed.go)
- [pkg/grpc/interface.go](pkg/grpc/interface.go)
- [pkg/grpc/server.go](pkg/grpc/server.go)

</details>



## Purpose and Scope

This page introduces the backend boundary in LocalAI: model configuration identifies a backend and its capabilities, while the backend protocol defines the operations the core can invoke. It is a parent page; implementation, build, and backend-family details are covered by the child pages below. [core/config/model_config.go:82-123](), [core/config/backend_capabilities.go:44-97](), [backend/backend.proto:10-23]()

Sources: [core/config/model_config.go:82-123](), [core/config/backend_capabilities.go:44-97](), [backend/backend.proto:10-23]()

## Overview

A model configuration selects a backend with its `backend` field and can declare supported use cases and input/output modalities. The capability registry maps use-case names to gRPC methods; for example, `chat` maps to `Predict`, while `embeddings` maps to `Embedding`. [core/config/model_config.go:110-123](), [core/config/backend_capabilities.go:10-42](), [core/config/backend_capabilities.go:80-129]()

LocalAI exposes backend operations through the `Backend` service in `backend.proto`. Its RPC surface covers model loading, inference, and specialized tasks; the Go `Backend` client interface separates per-call inference methods from control and lifecycle methods. [backend/backend.proto:10-23](), [pkg/grpc/backend.go:44-70](), [pkg/grpc/backend.go:103-117]()

For implementation and packaging details, see the child pages: [gRPC Backend Protocol](#6.1), [llama.cpp Backend Implementation](#6.2), [Python Backend Framework](#6.3), [Backend Build and Packaging](#6.4), [Adding New Backends](#6.5), [Audio and Speech Backends](#6.6), [Image, Video and Vision Backends](#6.7), [LLM Serving Backends (vLLM, MLX, Transformers)](#6.8), and [Store and Utility Backends](#6.9). The repository’s contributor index also points to backend-specific guides and an adding-backends checklist. [AGENTS.md:16-36]()

Sources: [core/config/model_config.go:110-123](), [core/config/backend_capabilities.go:10-42](), [core/config/backend_capabilities.go:80-129](), [backend/backend.proto:10-23](), [pkg/grpc/backend.go:44-70](), [pkg/grpc/backend.go:103-117](), [AGENTS.md:16-36]()

## Backend Architecture

### Protocol and Client Boundary

The `Backend` gRPC service declares operations such as `Health`, `LoadModel`, `Predict`, and `PredictStream`, alongside RPCs for audio, vision, storage, and other tasks. The Go client is constructed for an address and exposes these operations through the `Backend` interface. [backend/backend.proto:10-23](), [backend/backend.proto:45-105](), [pkg/grpc/backend.go:16-42](), [pkg/grpc/backend.go:61-70]()

Title: Backend Protocol and Go Client Boundary

```mermaid
graph LR
    Request["Inference or control request"] --> Client["pkg/grpc.Client"]
    Client --> RPC["backend.Backend RPC"]
    RPC --> Service["pkg/grpc.server"]
    Service --> Model["AIModel implementation"]
    Config["config.ModelConfig.backend"] --> Selection["Backend selection"]
    Capabilities["UsecaseInfoMap"] --> Method["GRPCMethod"]
    Method --> RPC
```

Sources: [backend/backend.proto:10-23](), [backend/backend.proto:45-105](), [pkg/grpc/backend.go:16-42](), [pkg/grpc/backend.go:61-70](), [pkg/grpc/server.go:23-42](), [core/config/model_config.go:110-123](), [core/config/backend_capabilities.go:80-97]()

The server implementation wraps an `AIModel`. On `LoadModel`, it records the loaded model identity after a successful load; requests that carry a model identity can be checked against it before dispatch. This boundary lets backend implementations focus on supported model operations while the server handles common RPC concerns. [pkg/grpc/server.go:33-42](), [pkg/grpc/server.go:44-80](), [pkg/grpc/server.go:150-169]()

Sources: [pkg/grpc/server.go:33-42](), [pkg/grpc/server.go:44-80](), [pkg/grpc/server.go:150-169]()

### Capability Mapping

Use-case names in configuration connect the model’s declared capabilities to protocol methods. Some use cases are modifiers rather than standalone RPCs: `vision`, for example, is marked as a modifier that depends on `chat` and uses `Predict`. [core/config/backend_capabilities.go:80-120]()

| Configuration concept | Code entity | Role |
|---|---|---|
| Backend selection | `ModelConfig.Backend` | Names the backend selected for a model configuration. [core/config/model_config.go:110-123]() |
| Declared use case | `known_usecases` / `UsecaseInfoMap` | Associates a supported use case with capability metadata. [core/config/model_config.go:115-123](), [core/config/backend_capabilities.go:80-97]() |
| Protocol operation | `GRPCMethod` | Identifies the backend RPC associated with a use case. [core/config/backend_capabilities.go:44-78]() |
| Runtime call surface | `Backend` | Groups inference and control interfaces for clients and wrappers. [pkg/grpc/backend.go:44-70](), [pkg/grpc/backend.go:103-117]() |

Sources: [core/config/model_config.go:110-123](), [core/config/backend_capabilities.go:44-97](), [pkg/grpc/backend.go:44-70](), [pkg/grpc/backend.go:103-117]()

## Backend Lifecycle and Identity

The Go client’s `LoadModel` method invokes the corresponding gRPC method, and the server calls the implementation’s `Load` method. A successful server-side load records the model identity; identity-bearing requests can then be rejected if they refer to a different model. [pkg/grpc/client.go:152-167](), [pkg/grpc/server.go:150-169](), [pkg/grpc/server.go:51-80]()

Title: Model Loading and Request Identity

```mermaid
sequenceDiagram
    participant Core as "LocalAI core"
    participant Client as "pkg/grpc.Client"
    participant Server as "pkg/grpc.server"
    participant Impl as "AIModel implementation"
    Core->>Client: "LoadModel(ModelOptions)"
    Client->>Server: "Backend.LoadModel"
    Server->>Impl: "Load(ModelOptions)"
    Impl-->>Server: "load result"
    Server->>Server: "set loadedIdentity"
    Core->>Client: "Predict(PredictOptions)"
    Client->>Server: "Backend.Predict"
    Server->>Server: "checkModelIdentity"
    Server->>Impl: "Predict(options)"
    Impl-->>Server: "prediction result"
    Server-->>Client: "Reply"
```

Sources: [pkg/grpc/client.go:152-167](), [pkg/grpc/server.go:150-187](), [pkg/grpc/server.go:44-80]()

The Go client can attach bearer-token credentials when configured with a token. Its client construction also supports a watchdog and a parallel-request setting; those concerns are part of the client boundary rather than backend-specific inference logic. [pkg/grpc/client.go:18-38](), [pkg/grpc/client.go:70-84](), [pkg/grpc/backend.go:23-42]()

Sources: [pkg/grpc/client.go:18-38](), [pkg/grpc/client.go:70-84](), [pkg/grpc/backend.go:23-42]()

## Implementation and Packaging Areas

Backend implementations vary by task, runtime, and hardware target. The protocol includes operations for text inference, embeddings, audio, image and video generation, detection, stores, and more; the capability registry connects supported use cases to their primary RPC methods. [backend/backend.proto:10-23](), [backend/backend.proto:45-105](), [core/config/backend_capabilities.go:80-97]()

Use the child pages for the specific backend family or development workflow:

| Topic | Details |
|---|---|
| [gRPC Backend Protocol](#6.1) | Protocol messages and RPC behavior, including model identity and authentication concerns. |
| [llama.cpp Backend Implementation](#6.2) | The llama.cpp backend and its build and hardware variants. |
| [Python Backend Framework](#6.3) | Python backend environment and dependency management. |
| [Backend Build and Packaging](#6.4) | Backend images, packaging, signing, and distribution. |
| [Adding New Backends](#6.5) | Integration workflow, registry, build changes, and contributor checklist. |
| [Audio and Speech Backends](#6.6) | Speech and audio backend families. |
| [Image, Video and Vision Backends](#6.7) | Image, video, and vision backend families. |
| [LLM Serving Backends (vLLM, MLX, Transformers)](#6.8) | LLM-serving runtimes and platform-specific installation. |
| [Store and Utility Backends](#6.9) | Store, proxy, and utility backend families. |

The repository’s contributor guide identifies `.agents/adding-backends.md` as the detailed checklist for adding Python, Go, or C++ backends. [AGENTS.md:20-32]()

Sources: [backend/backend.proto:10-23](), [backend/backend.proto:45-105](), [core/config/backend_capabilities.go:80-97](), [AGENTS.md:20-32]()

## Summary

Backend development connects three concerns: model configuration and capability declarations, the shared gRPC protocol, and a runtime implementation exposed through the Go backend client/server boundary. The child pages provide the detailed protocol, backend-family, development, and packaging guidance. [core/config/model_config.go:110-123](), [core/config/backend_capabilities.go:80-97](), [backend/backend.proto:10-23](), [pkg/grpc/backend.go:44-70](), [pkg/grpc/server.go:33-42]()

Sources: [core/config/model_config.go:110-123](), [core/config/backend_capabilities.go:80-97](), [backend/backend.proto:10-23](), [pkg/grpc/backend.go:44-70](), [pkg/grpc/server.go:33-42]()

---

