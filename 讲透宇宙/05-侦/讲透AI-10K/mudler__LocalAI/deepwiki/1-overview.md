<!-- source: DeepWiki mcp.deepwiki.com · repo mudler/LocalAI · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.env](.env)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [docker-compose.yaml](docker-compose.yaml)
- [docs/content/_index.md](docs/content/_index.md)
- [docs/content/addons/tables-reference.md](docs/content/addons/tables-reference.md)
- [docs/content/contributing/style-guide.md](docs/content/contributing/style-guide.md)
- [docs/content/features/_index.en.md](docs/content/features/_index.en.md)
- [docs/content/features/chat-apps/_index.md](docs/content/features/chat-apps/_index.md)
- [docs/content/start/overview.md](docs/content/start/overview.md)
- [docs/content/start/quickstart.md](docs/content/start/quickstart.md)
- [docs/data/version.json](docs/data/version.json)
- [docs/layouts/partials/devbuild-note.html](docs/layouts/partials/devbuild-note.html)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [pkg/model/initializers.go](pkg/model/initializers.go)
- [pkg/model/loader.go](pkg/model/loader.go)
- [pkg/model/loader_test.go](pkg/model/loader_test.go)
- [pkg/model/model.go](pkg/model/model.go)
- [pkg/model/process.go](pkg/model/process.go)
- [pkg/model/process_exit_test.go](pkg/model/process_exit_test.go)
- [website/content/_index.md](website/content/_index.md)
- [website/content/blog/localai-5-0.md](website/content/blog/localai-5-0.md)
- [website/hugo.toml](website/hugo.toml)
- [website/layouts/index.html](website/layouts/index.html)
- [website/layouts/partials/download-app.html](website/layouts/partials/download-app.html)
- [website/layouts/partials/download-buttons.html](website/layouts/partials/download-buttons.html)
- [website/layouts/partials/os-sprite.html](website/layouts/partials/os-sprite.html)
- [website/static/css/localai.css](website/static/css/localai.css)
- [website/static/js/main.js](website/static/js/main.js)

</details>



## Purpose and Scope

LocalAI is a local AI inference platform for running open models on personal computers, servers, containers, or Kubernetes. It provides an OpenAI-compatible API, supports Anthropic-format APIs, and serves multiple model capabilities—including chat, images, speech, video, embeddings, and reranking—through a range of backends. The README also describes Studio-style chats and saved agents, files and documents, and add-ons as parts of the platform. [README.md:19-24]()

This parent page introduces the platform’s main layers and how they relate. For a map of the repository, see [Repository Layout](#1.1). For configuration sources and runtime settings, see [Runtime Settings and Configuration](#1.2). [README.md:19-24]()

Sources: [README.md:19-24]()

---

## High-Level Architecture & Code Entities

At a high level, a client or the web UI sends requests to LocalAI’s API. The platform resolves model and backend configuration, then loads or routes inference through a backend. Studio and add-ons provide adjacent application capabilities: chats and agents extend the user-facing experience, while add-ons extend the platform with installable functionality. The available source excerpts show `ModelLoader` managing model loading and backend routing; the README describes the API, Studio features, and add-on layer. [README.md:19-24]()[pkg/model/loader.go:59-63]()[pkg/model/loader.go:86-101]()

**Diagram: From user-facing capabilities to model-loading entities**

```mermaid
graph LR
    subgraph "Natural Language Space"
        Client["API clients and web UI"]
        Chats["Chats and saved agents"]
        Addons["Installable add-ons"]
        Models["Models for chat, images, speech, and more"]
    end

    subgraph "Code Entity Space"
        ModelLoader["ModelLoader<br/>pkg/model/loader.go"]
        ModelRouter["ModelRouter<br/>pkg/model/loader.go"]
        GRPCModel["grpcModel<br/>pkg/model/initializers.go"]
        SpawnGRPCModel["spawnGRPCModel<br/>pkg/model/initializers.go"]
    end

    Client -->|"requests inference"| ModelLoader
    Chats -->|"use models and tools"| Client
    Addons -->|"extend platform"| Client
    Models -->|"loaded or routed by"| ModelLoader
    ModelLoader -->|"may delegate"| ModelRouter
    ModelLoader -->|"backend load callback"| GRPCModel
    GRPCModel -->|"starts or attaches backend"| SpawnGRPCModel
```

Sources: [README.md:19-24]()[pkg/model/loader.go:59-63]()[pkg/model/loader.go:86-101]()[pkg/model/initializers.go:73-75]()[pkg/model/initializers.go:131-137]()

**Diagram: Inference request and backend lifecycle**

```mermaid
sequenceDiagram
    participant Client as "API client"
    participant Loader as "ModelLoader"
    participant Router as "ModelRouter"
    participant Backend as "gRPC backend"

    Client->>Loader: "Request model inference"
    alt "Distributed routing is configured"
        Loader->>Router: "Route model load"
        Router-->>Loader: "Return model client or error"
    else "Local backend load"
        Loader->>Backend: "grpcModel / spawnGRPCModel"
        Backend-->>Loader: "Health check and model load"
    end
    Loader-->>Client: "Model response"
```

Sources: [pkg/model/loader.go:59-63]()[pkg/model/initializers.go:73-100]()[pkg/model/initializers.go:131-137]()

LocalAI supports CPU execution and multiple hardware families; the README names NVIDIA, AMD, Intel, Apple Silicon, Vulkan, and NVIDIA Jetson. Backends are modular: the README notes that backend images are pulled when a model needs them, and the model loader can delegate model loading to a configured router or start/attach to a backend runtime. [README.md:23-24]()[README.md:80]()[pkg/model/initializers.go:79-100]()[pkg/model/initializers.go:131-186]()

Sources: [README.md:23-24]()[README.md:80]()[pkg/model/initializers.go:79-100]()[pkg/model/initializers.go:131-186]()

---

## Sub-System Overviews and Child Pages

### 1.1. Repository Layout

LocalAI’s repository separates the application and service code, backend implementations, shared packages, add-ons, documentation, build assets, and tests. This page stays at the system level; for the directory-by-directory map, see [Repository Layout](#1.1). [README.md:19-24]()

Sources: [README.md:19-24]()

### 1.2. Runtime Settings and Configuration

LocalAI can be configured through environment variables, including settings for the bind address, model path, galleries, logging, external gRPC backends, parallel requests, and watchdog behavior. The provided `.env` file documents examples; configuration precedence, CLI flags, persistent `runtime_settings.json` behavior, live updates, deprecations, and branding are covered in [Runtime Settings and Configuration](#1.2). [.env:1-24]()[.env:44-47]()[.env:69-96]()

Sources: [.env:1-24]()[.env:44-47]()[.env:69-96]()

---

## Summary

LocalAI combines a model-serving API, pluggable inference backends, Studio chats and agents, and an add-on layer. Its `ModelLoader` is a central model lifecycle component: it can route loads through a `ModelRouter` or use gRPC backend processes and addresses. Follow the child pages for repository structure and runtime configuration details. [README.md:19-24]()[pkg/model/loader.go:59-63]()[pkg/model/initializers.go:73-100]()

Sources: [README.md:19-24]()[pkg/model/loader.go:59-63]()[pkg/model/initializers.go:73-100]()

---

