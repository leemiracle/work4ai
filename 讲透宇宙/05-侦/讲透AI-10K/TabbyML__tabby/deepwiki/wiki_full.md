# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README-ja.md](README-ja.md)
- [README-zh.md](README-zh.md)
- [README.md](README.md)
- [crates/http-api-bindings/Cargo.toml](crates/http-api-bindings/Cargo.toml)
- [crates/tabby-common/Cargo.toml](crates/tabby-common/Cargo.toml)
- [crates/tabby-download/Cargo.toml](crates/tabby-download/Cargo.toml)
- [crates/tabby-inference/Cargo.toml](crates/tabby-inference/Cargo.toml)
- [crates/tabby/Cargo.toml](crates/tabby/Cargo.toml)

</details>



This document introduces Tabby, a self-hosted AI coding assistant that provides an open-source alternative to GitHub Copilot. It covers Tabby's core purpose, key features, high-level architecture, and deployment models. For detailed information about specific subsystems, refer to the following pages:

- For workspace organization and dependencies, see [Rust Workspace and Dependencies](#2.1)
- For server implementation details, see [Server Architecture](#3)
- For enterprise features including authentication and GraphQL, see [Enterprise Edition](#4)
- For client integrations, see [Client Extensions](#6)
- For deployment strategies, see [Development and Deployment](#7)

## What is Tabby

Tabby is a self-hosted AI coding assistant written in Rust that enables organizations to run their own code completion and chat infrastructure. Unlike cloud-based solutions, Tabby runs entirely on-premises, requiring no external database management systems or cloud services.

**Core Value Propositions:**

| Feature | Description |
|---------|-------------|
| **Self-Contained** | No dependency on external DBMS or cloud services; uses embedded SQLite and file-based storage |
| **OpenAPI Interface** | Standard HTTP/GraphQL APIs for easy integration with existing infrastructure and IDEs |
| **GPU Flexibility** | Supports consumer-grade GPUs (CUDA, ROCm, Vulkan) and CPU-only deployment |
| **Retrieval Augmented Generation** | Contextual code completion using repository-level semantic search |
| **Multi-Tenant Enterprise** | Optional enterprise features with authentication, team management, and answer engine |

Sources: [README.md:18-21](), [Cargo.toml:1-24]()

## Key Features

### Code Completion

Tabby provides context-aware code completion through a Retrieval Augmented Generation (RAG) pipeline. The completion service combines semantic search over indexed repositories with keyword-based BM25 search, merging results using Reciprocal Rank Fusion before generating suggestions via local or remote language models.

### Chat and Answer Engine

The enterprise edition includes an Answer Engine that provides context-aware responses by searching across code repositories, documentation, GitHub/GitLab issues, pull requests, and custom pages. Chat interactions are managed through threads with persistent message history stored in SQLite.

### Multi-Model Support

Tabby abstracts model inference through a common interface that supports:
- **Local inference** via `llama.cpp` integration (GGUF models)
- **Remote APIs** including OpenAI, Azure OpenAI, and Ollama
- Separate models for completion, chat, and embedding tasks

### IDE Integration

All major IDEs connect through a shared `tabby-agent` Language Server Protocol (LSP) implementation:
- VSCode extension
- IntelliJ IDEA plugin
- Vim/Neovim plugin

Sources: [README.md:18-22](), [crates/tabby/Cargo.toml:1-83]()

## System Architecture

### Workspace Structure

```mermaid
graph TB
    subgraph "Core Workspace"
        tabby["tabby<br/>(main binary)"]
        tabby_common["tabby-common<br/>(config, paths, types)"]
        tabby_inference["tabby-inference<br/>(model abstractions)"]
        tabby_download["tabby-download<br/>(model registry)"]
        tabby_index["tabby-index<br/>(tantivy indexing)"]
        tabby_crawler["tabby-crawler<br/>(web scraping)"]
        tabby_git["tabby-git<br/>(git operations)"]
    end
    
    subgraph "Inference Bindings"
        llama_cpp["llama-cpp-server<br/>(C++ bridge)"]
        http_api["http-api-bindings<br/>(OpenAI/Azure/Ollama)"]
        ollama["ollama-api-bindings"]
    end
    
    subgraph "Enterprise Edition (ee feature)"
        webserver["ee/tabby-webserver<br/>(GraphQL + REST)"]
        db["ee/tabby-db<br/>(SQLite ORM)"]
        schema["ee/tabby-schema<br/>(service traits)"]
        db_macros["ee/tabby-db-macros"]
    end
    
    subgraph "Utilities"
        aim["aim-downloader"]
        hash_ids["hash-ids"]
        index_cli["tabby-index-cli"]
    end
    
    tabby --> tabby_common
    tabby --> tabby_inference
    tabby --> tabby_download
    tabby -.->|"optional ee"| webserver
    
    tabby_inference --> llama_cpp
    tabby_inference --> http_api
    http_api --> ollama
    
    webserver --> db
    webserver --> schema
    webserver --> tabby_inference
    
    db --> db_macros
    
    tabby_download --> aim
```

**Key Crate Responsibilities:**

| Crate | Purpose |
|-------|---------|
| `tabby` | Main binary orchestrating all services; CLI entry point |
| `tabby-common` | Shared configuration, path resolution, API types |
| `tabby-inference` | Abstract traits for completion, chat, and embedding models |
| `tabby-download` | Model registry and download management |
| `tabby-index` | Tantivy-based code and document indexing |
| `llama-cpp-server` | Rust bindings to llama.cpp C++ library via subprocess |
| `http-api-bindings` | HTTP clients for OpenAI-compatible APIs |
| `tabby-webserver` | Enterprise GraphQL/REST server (optional `ee` feature) |
| `tabby-db` | SQLite database access via sqlx |
| `tabby-schema` | Service locator pattern and trait definitions |

Sources: [Cargo.toml:1-105](), [crates/tabby/Cargo.toml:9-11]()

### Runtime Service Architecture

```mermaid
graph TB
    subgraph "Client Layer"
        vscode["VSCode Extension"]
        intellij["IntelliJ Plugin"]
        vim["Vim Plugin"]
        webui["Web UI<br/>(Next.js)"]
    end
    
    subgraph "Integration Layer"
        agent["tabby-agent<br/>(LSP Server)<br/>Node.js/TypeScript"]
    end
    
    subgraph "HTTP Server (Axum)"
        routes["Router<br/>axum::Router"]
        completion_route["/v1/completions"]
        chat_route["/v1/chat/completions"]
        event_route["/v1/events"]
        health_route["/v1/health"]
    end
    
    subgraph "GraphQL Server (ee feature)"
        graphql_route["/graphql"]
        graphql_schema["juniper::RootNode"]
        server_context["ServerContext"]
    end
    
    subgraph "Core Services"
        completion_svc["CompletionService"]
        chat_svc["ChatService"]
        code_search["CodeSearch<br/>(Tantivy)"]
        embedding_svc["EmbeddingService"]
    end
    
    subgraph "Enterprise Services (ee)"
        auth_svc["AuthenticationService"]
        thread_svc["ThreadService"]
        answer_svc["AnswerService"]
        repository_svc["RepositoryService"]
    end
    
    subgraph "Inference Layer"
        engine_registry["EngineRegistry<br/>Arc<dyn TextGeneration>"]
        llama_supervisor["LlamaCppSupervisor"]
        http_engine["HttpEngine"]
    end
    
    subgraph "Storage Layer"
        sqlite["SQLite<br/>~/.tabby/ee/db.sqlite"]
        tantivy_idx["Tantivy Index<br/>~/.tabby/index"]
        model_store["Model Store<br/>~/.tabby/models"]
    end
    
    vscode --> agent
    intellij --> agent
    vim --> agent
    
    agent --> completion_route
    agent --> chat_route
    agent --> event_route
    
    webui --> graphql_route
    webui --> health_route
    
    completion_route --> completion_svc
    chat_route --> chat_svc
    
    graphql_route --> graphql_schema
    graphql_schema --> server_context
    server_context --> auth_svc
    server_context --> thread_svc
    server_context --> answer_svc
    
    completion_svc --> code_search
    completion_svc --> embedding_svc
    completion_svc --> engine_registry
    
    chat_svc --> engine_registry
    embedding_svc --> engine_registry
    
    answer_svc --> code_search
    answer_svc --> embedding_svc
    
    engine_registry --> llama_supervisor
    engine_registry --> http_engine
    
    code_search --> tantivy_idx
    thread_svc --> sqlite
    auth_svc --> sqlite
    repository_svc --> sqlite
    
    llama_supervisor --> model_store
```

Sources: [crates/tabby/Cargo.toml:22-65](), [ee/tabby-webserver path references from Cargo.toml:20]()

### Request Flow: Code Completion

The following diagram illustrates how a code completion request flows through the system, showing actual service names and data flow:

```mermaid
sequenceDiagram
    participant IDE as "IDE<br/>(VSCode/IntelliJ/Vim)"
    participant Agent as "tabby-agent<br/>(LSP)"
    participant Router as "axum::Router"
    participant CompletionSvc as "CompletionService"
    participant CodeSearch as "CodeSearch"
    participant Tantivy as "TantivyCodeIndexer"
    participant Embedding as "EmbeddingService"
    participant Engine as "EngineRegistry"
    
    IDE->>Agent: Completion trigger
    Agent->>Agent: Extract context<br/>(prefix, suffix, declarations)
    Agent->>Router: POST /v1/completions<br/>CompletionRequest
    Router->>CompletionSvc: generate()
    
    CompletionSvc->>CodeSearch: search_in_language()
    
    par Semantic Search
        CodeSearch->>Embedding: embed(query)
        Embedding->>Engine: generate()
        Engine-->>Embedding: Vec<f32>
        CodeSearch->>Tantivy: vector_search()
        Tantivy-->>CodeSearch: semantic_hits
    and BM25 Search
        CodeSearch->>Tantivy: bm25_search()
        Tantivy-->>CodeSearch: keyword_hits
    end
    
    CodeSearch->>CodeSearch: merge_by_rrf()
    CodeSearch-->>CompletionSvc: Vec<CodeSearchHit>
    
    CompletionSvc->>CompletionSvc: build_prompt()<br/>(snippets + context)
    CompletionSvc->>Engine: generate(prompt)
    Engine-->>CompletionSvc: Stream<String>
    
    CompletionSvc-->>Router: CompletionResponse
    Router-->>Agent: JSON response
    Agent-->>IDE: Display completion
```

Sources: Based on architectural diagrams provided in prompt

### Data Storage Locations

Tabby uses a hierarchical file-based storage structure under `~/.tabby/`:

```mermaid
graph LR
    root["~/.tabby/"]
    
    root --> models["models/<br/>(GGUF files)"]
    root --> index["index/<br/>(Tantivy)"]
    root --> repositories["repositories/<br/>(git clones)"]
    root --> ee_dir["ee/<br/>(enterprise)"]
    
    models --> model_meta["<model-name>/<br/>model.gguf<br/>tabby.json"]
    
    index --> code_idx["code/<br/>(code segments)"]
    index --> doc_idx["doc/<br/>(documents)"]
    
    ee_dir --> db_sqlite["db.sqlite<br/>(users, threads)"]
    ee_dir --> ee_index["index/<br/>(web pages)"]
    
    repositories --> git_repos["<org>/<repo>/<br/>(.git)"]
```

| Path | Content |
|------|---------|
| `~/.tabby/models/` | Downloaded GGUF model files organized by model name |
| `~/.tabby/index/` | Tantivy index directories for code and documents |
| `~/.tabby/repositories/` | Cloned git repositories for indexing |
| `~/.tabby/ee/db.sqlite` | SQLite database for users, threads, messages, tokens |
| `~/.tabby/ee/index/` | Additional indexes for web-scraped content |

Sources: [tabby-common crate path references from Cargo.toml:22]()

## Deployment Models

### Standalone Server

The primary deployment is a single `tabby` binary that runs all services:

```bash
tabby serve \
  --model StarCoder-1B \
  --chat-model Qwen2-1.5B-Instruct \
  --device cuda
```

This starts:
- HTTP API server on port 8080 (configurable via `--port`)
- `llama-cpp-server` subprocess for local inference
- Tantivy indexing (if `--no-webserver` not specified)
- Enterprise GraphQL server (if compiled with `ee` feature)

Sources: [README.md:87-92]()

### Docker Deployment

The official Docker images include all dependencies:

```
docker run -it \
  --gpus all -p 8080:8080 -v $HOME/.tabby:/data \
  tabbyml/tabby \
  serve --model StarCoder-1B --device cuda
```

**Image Variants:**

| Tag Pattern | CUDA Version | Purpose |
|-------------|--------------|---------|
| `latest`, `v*` | 12.4.1 | Current stable with CUDA 12 |
| `v*-cuda11` | 11.7.1 | Legacy CUDA 11 compatibility |
| `nightly`, `YYYYMMDD` | 12.4.1 | Daily builds from main branch |

Sources: [.github/workflows/docker.yml:1-164](), [README.md:87-92]()

### Build Features

The `tabby` crate supports conditional compilation features:

| Feature | Description |
|---------|-------------|
| `default` | Includes `ee` and `llama-cpp-server/binary` |
| `ee` | Enables enterprise features via `tabby-webserver` dependency |
| `cuda` | CUDA acceleration for llama.cpp |
| `rocm` | AMD ROCm acceleration |
| `vulkan` | Vulkan GPU acceleration |
| `static-ssl` | Vendor OpenSSL for static linking |
| `prod` | Production build with optimized web assets |

Sources: [crates/tabby/Cargo.toml:9-19]()

## Technology Stack

### Core Technologies

**Backend:**
- **Language:** Rust (edition 2021, toolchain 1.82.0)
- **Web Framework:** Axum 0.8 (HTTP routing, middleware)
- **Async Runtime:** Tokio (multi-threaded async I/O)
- **Search Engine:** Tantivy (full-text and vector search)
- **Database:** SQLite via sqlx (enterprise features)
- **GraphQL:** Juniper (enterprise API schema)

**Inference:**
- **Local:** llama.cpp (C++ library via Rust bindings)
- **Remote:** OpenAI-compatible HTTP APIs
- **Model Format:** GGUF (quantized transformer models)

**Frontend:**
- **Framework:** Next.js (React)
- **UI Components:** Shared `tabby-chat-panel` library
- **API Client:** urql (GraphQL client)

**Build & CI:**
- **Build System:** Cargo (Rust) + npm (TypeScript/Node.js)
- **CI Platform:** GitHub Actions
- **Container Registry:** Docker Hub + GitHub Container Registry

Sources: [Cargo.toml:32-94](), [crates/tabby/Cargo.toml:22-65](), [.github/workflows/docker.yml:20-23]()

### Key Dependencies

```
cargo tree --depth 1 (simplified)
```

| Dependency | Version | Purpose |
|------------|---------|---------|
| `axum` | 0.8 | HTTP server and routing |
| `tokio` | 1.28 | Async runtime |
| `tantivy` | git rev | Search indexing |
| `serde` / `serde_json` | 1.0 | Serialization |
| `async-trait` | 0.1.72 | Trait async methods |
| `anyhow` | 1.0.71 | Error handling |
| `reqwest` | 0.12 | HTTP client |
| `clap` | 4.3.0 | CLI argument parsing |
| `tracing` | 0.1 | Structured logging |
| `chrono` | 0.4 | Date/time handling |
| `sqlx` | git rev | SQL database access |
| `utoipa` | 5.3 | OpenAPI documentation |
| `juniper` | 0.16 | GraphQL schema |

Sources: [Cargo.toml:32-94]()

## Component Relationships

### Service Dependencies

The following diagram shows how core services depend on each other:

```mermaid
graph TB
    subgraph "HTTP Layer"
        completion_handler["completion::handler()"]
        chat_handler["chat::handler()"]
        event_handler["events::handler()"]
    end
    
    subgraph "Service Layer"
        completion_service["CompletionService"]
        chat_service["ChatService"]
        code_search["CodeSearch"]
        embedding_service["EmbeddingService"]
    end
    
    subgraph "Engine Layer"
        text_generation["dyn TextGeneration"]
        embedding_engine["dyn Embedding"]
    end
    
    subgraph "Implementation Layer"
        llama_text["LlamaCppEngine"]
        llama_embed["LlamaCppEmbedding"]
        http_text["HttpEngine"]
        http_embed["HttpEmbedding"]
    end
    
    completion_handler --> completion_service
    chat_handler --> chat_service
    
    completion_service --> code_search
    completion_service --> text_generation
    
    chat_service --> text_generation
    
    code_search --> embedding_service
    embedding_service --> embedding_engine
    
    text_generation -.->|implements| llama_text
    text_generation -.->|implements| http_text
    
    embedding_engine -.->|implements| llama_embed
    embedding_engine -.->|implements| http_embed
```

Sources: [crates/tabby-inference/Cargo.toml:10-23](), [crates/http-api-bindings/Cargo.toml:8-25]()

## Getting Started

To run Tabby locally for development or testing:

**Prerequisites:**
```bash
# Install Rust toolchain
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh

# Clone repository with submodules
git clone --recurse-submodules https://github.com/TabbyML/tabby
cd tabby

# Install system dependencies (Ubuntu/Debian)
apt install protobuf-compiler libopenblas-dev

# Build the project
cargo build --release
```

**Run the server:**
```bash
# Download a model (first time only)
./target/release/tabby download --model StarCoder-1B

# Start server
./target/release/tabby serve --model StarCoder-1B
```

The server will start on `http://localhost:8080` with the following key endpoints:

| Endpoint | Purpose |
|----------|---------|
| `POST /v1/completions` | Code completion requests |
| `POST /v1/chat/completions` | Chat completion requests |
| `POST /v1/events` | Telemetry events (view, select, dismiss) |
| `GET /v1/health` | Health check |
| `POST /graphql` | GraphQL API (enterprise edition) |
| `GET /swagger-ui/` | OpenAPI documentation |

For IDE integration, install one of the client extensions:
- **VSCode:** Search "Tabby" in Extensions marketplace
- **IntelliJ:** Search "Tabby" in Plugins
- **Vim:** Follow instructions at [Client Extensions](#6)

Sources: [README.md:99-131](), [crates/tabby/Cargo.toml:1-83]()

## Additional Resources

For more detailed information about specific subsystems:

- **Configuration:** See [Configuration System](#2.2) for `~/.tabby/config.toml` structure
- **Model Management:** See [Model Management and Download](#2.3) for registry and download process
- **API Documentation:** See [Server Implementation and HTTP APIs](#3.1) for OpenAPI spec details
- **Code Completion:** See [Code Completion Service](#3.2) for RAG pipeline internals
- **Authentication:** See [Authentication and Authorization](#4.1) for JWT/OAuth/LDAP details
- **Database Schema:** See [Database Schema and Operations](#4.4) for SQLite table structures
- **Build Pipeline:** See [Build and Release Pipeline](#7.1) for CI/CD workflows

Sources: Table of contents provided in prompt

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/http-api-bindings/Cargo.toml](crates/http-api-bindings/Cargo.toml)
- [crates/tabby-common/Cargo.toml](crates/tabby-common/Cargo.toml)
- [crates/tabby-download/Cargo.toml](crates/tabby-download/Cargo.toml)
- [crates/tabby-inference/Cargo.toml](crates/tabby-inference/Cargo.toml)
- [crates/tabby/Cargo.toml](crates/tabby/Cargo.toml)

</details>



## Purpose and Scope

This document explains the foundational Rust-based architecture of Tabby, including the Cargo workspace structure, core library crates, dependency management, and build system organization. It covers the open-source components that form the base of the system, including the main server binary, model inference abstractions, and shared utilities.

For server-specific implementation details including HTTP APIs and service layer, see [Server Architecture](#3). For enterprise-specific features including GraphQL and authentication, see [Enterprise Edition](#4). For model registry and download implementation, see [Model Management and Download](#2.3). For configuration file structure and path resolution, see [Configuration System](#2.2).

---

## Rust Workspace Organization

Tabby uses a Cargo workspace to organize its multiple crates into a single repository with shared dependencies and build configuration. The workspace follows a modular architecture where functionality is separated into focused crates.

### Workspace Structure

The workspace is defined at the repository root with all crates organized under either `crates/` (open-source) or `ee/` (enterprise edition) directories:

```mermaid
graph TB
    subgraph "Root Workspace"
        WorkspaceToml["Cargo.toml<br/>(workspace root)"]
    end
    
    subgraph "crates/ (Open Source)"
        Tabby["tabby<br/>(main binary)"]
        TabbyCommon["tabby-common<br/>(shared utilities)"]
        TabbyInference["tabby-inference<br/>(model abstraction)"]
        TabbyDownload["tabby-download<br/>(model registry)"]
        TabbyGit["tabby-git"]
        TabbyIndex["tabby-index"]
        TabbyCrawler["tabby-crawler"]
        HttpApiBindings["http-api-bindings"]
        LlamaCppServer["llama-cpp-server"]
        OllamaApiBindings["ollama-api-bindings"]
        AimDownloader["aim-downloader"]
        HashIds["hash-ids"]
    end
    
    subgraph "ee/ (Enterprise Edition)"
        TabbyWebserver["tabby-webserver<br/>(GraphQL + services)"]
        TabbyDB["tabby-db<br/>(SQLite ORM)"]
        TabbyDBMacros["tabby-db-macros"]
        TabbySchema["tabby-schema<br/>(service traits)"]
    end
    
    WorkspaceToml --> Tabby
    WorkspaceToml --> TabbyCommon
    WorkspaceToml --> TabbyInference
    WorkspaceToml --> TabbyDownload
    WorkspaceToml --> TabbyGit
    WorkspaceToml --> TabbyIndex
    WorkspaceToml --> TabbyCrawler
    WorkspaceToml --> HttpApiBindings
    WorkspaceToml --> LlamaCppServer
    WorkspaceToml --> TabbyWebserver
    WorkspaceToml --> TabbyDB
    WorkspaceToml --> TabbySchema
```

**Sources:** [Cargo.toml:1-24]()

The workspace configuration uses resolver version "1" and defines workspace-wide package metadata including version (`0.30.0-dev.0`), edition (2021), authors, and homepage. This ensures consistency across all member crates.

**Sources:** [Cargo.toml:1-30]()

### Workspace Dependencies

Shared dependencies are declared at the workspace level to ensure version consistency and reduce duplication. Key dependencies include:

| Category | Dependencies | Purpose |
|----------|--------------|---------|
| **Async Runtime** | `tokio`, `tokio-util`, `tokio-retry`, `async-trait`, `async-stream`, `futures` | Asynchronous execution and utilities |
| **Web Framework** | `axum`, `axum-extra`, `hyper`, `tower`, `tower-http` | HTTP server and middleware |
| **Serialization** | `serde`, `serde_json`, `serdeconv` | Data serialization/deserialization |
| **Search Engine** | `tantivy` | Full-text code search (pinned to git revision) |
| **OpenAPI** | `utoipa` | API documentation generation |
| **Error Handling** | `anyhow`, `thiserror` | Error management |
| **HTTP Client** | `reqwest`, `reqwest-eventsource` | External API communication |
| **Utilities** | `lazy_static`, `regex`, `chrono`, `uuid`, `strum` | Common utilities |
| **Testing** | `serial_test`, `assert_matches`, `insta`, `temp_testdir` | Test infrastructure |

**Sources:** [Cargo.toml:32-93]()

The workspace uses a forked version of `sqlx` to address date/time encoding issues, and pins `tantivy` to a specific git revision for stability.

**Sources:** [Cargo.toml:45](), [Cargo.toml:92]()

---

## Core Crates Architecture

The following diagram shows the dependency relationships between core crates, with concrete module names used in the codebase:

```mermaid
graph LR
    subgraph "Binary Crate"
        tabby["tabby<br/>(src/main.rs)"]
    end
    
    subgraph "Shared Libraries"
        tabby_common["tabby-common<br/>(Config, paths, types)"]
        tabby_inference["tabby-inference<br/>(Embedding, CompletionStream)"]
        tabby_download["tabby-download<br/>(download_model_impl)"]
    end
    
    subgraph "HTTP API Integrations"
        http_api_bindings["http-api-bindings<br/>(OpenAI, Azure, Gemini)"]
        ollama_api_bindings["ollama-api-bindings<br/>(Ollama client)"]
    end
    
    subgraph "Native Inference"
        llama_cpp_server["llama-cpp-server<br/>(LlamaService)"]
    end
    
    subgraph "Download Infrastructure"
        aim_downloader["aim-downloader<br/>(HTTP download + SHA256)"]
    end
    
    subgraph "Enterprise (Optional)"
        tabby_webserver["tabby-webserver<br/>(GraphQL API)"]
        tabby_schema["tabby-schema<br/>(ServiceLocator)"]
        tabby_db["tabby-db<br/>(DbConn)"]
    end
    
    tabby --> tabby_common
    tabby --> tabby_inference
    tabby --> tabby_download
    tabby --> http_api_bindings
    tabby --> llama_cpp_server
    tabby -.->|"optional ee"| tabby_webserver
    
    tabby_inference --> tabby_common
    
    tabby_download --> tabby_common
    tabby_download --> aim_downloader
    
    http_api_bindings --> tabby_inference
    http_api_bindings --> tabby_common
    http_api_bindings --> ollama_api_bindings
    
    tabby_webserver --> tabby_schema
    tabby_webserver --> tabby_db
    tabby_webserver --> tabby_inference
    tabby_webserver --> tabby_common
```

**Sources:** [Cargo.toml:3-24](), [crates/tabby/Cargo.toml:22-55]()

### tabby (Main Binary)

The `tabby` crate is the main binary that orchestrates all services and provides the command-line interface. It contains the HTTP server implementation, completion and chat endpoints, and service initialization logic.

**Key responsibilities:**
- CLI argument parsing and command routing
- HTTP server initialization with Axum
- OpenAPI specification generation via `utoipa`
- Service composition and dependency injection
- Optional enterprise feature integration

The binary is defined as the default run target and includes multiple subcommands for different operations (serve, download, scheduler, etc.).

**Sources:** [crates/tabby/Cargo.toml:1-8](), [crates/tabby/Cargo.toml:21-59]()

### tabby-common (Shared Utilities)

The `tabby-common` crate provides shared types, configuration structures, and utility functions used across the entire codebase. It serves as the foundation for cross-crate communication.

**Key components:**
- Configuration file parsing (`Config` struct)
- Path resolution utilities (model directories, data directories)
- Common API types and DTOs
- Repository configuration structures
- Trait definitions for core abstractions

This crate has minimal dependencies to avoid circular dependency issues and ensure it can be safely imported by all other crates.

**Sources:** [crates/tabby-common/Cargo.toml:1-31]()

### tabby-inference (Model Abstraction Layer)

The `tabby-inference` crate defines abstract interfaces for AI model operations, decoupling the high-level completion/embedding logic from specific inference backends.

**Key traits:**
- `Embedding` - Semantic embedding generation
- `CompletionStream` - Streaming text completion
- Request/response types for model operations

This abstraction allows Tabby to support multiple backends (llama.cpp, OpenAI-compatible APIs, Ollama) through a uniform interface.

**Sources:** [crates/tabby-inference/Cargo.toml:1-23]()

### tabby-download (Model Registry)

The `tabby-download` crate handles downloading model files from remote registries (HuggingFace, ModelScope) with integrity verification.

**Key features:**
- Model registry metadata fetching
- Multi-source download with failover
- SHA256 checksum verification
- Multi-part model handling
- Retry logic with exponential backoff

It depends on `aim-downloader` for the low-level HTTP download implementation and `tabby-common` for configuration and path utilities.

**Sources:** [crates/tabby-download/Cargo.toml:1-15]()

### http-api-bindings (External API Clients)

The `http-api-bindings` crate implements the `tabby-inference` traits for external HTTP APIs, enabling Tabby to use remote model providers.

**Supported providers:**
- OpenAI API (GPT models)
- Azure OpenAI Service
- Google Gemini API
- Ollama (via `ollama-api-bindings`)

Each implementation handles provider-specific request formats, authentication, and error handling while exposing the standard `Embedding` and `CompletionStream` interfaces.

**Sources:** [crates/http-api-bindings/Cargo.toml:1-28]()

### llama-cpp-server (Native Inference)

The `llama-cpp-server` crate provides Rust bindings to the llama.cpp C++ inference engine via a subprocess server model. It implements the `tabby-inference` traits for local model execution.

**Architecture:**
- Launches llama.cpp as a separate process (`LlamaService`)
- Communicates via HTTP API
- Supports GPU acceleration (CUDA, ROCm, Vulkan) via feature flags
- Manages model loading and memory

This crate bridges Rust and C++ codebases, enabling Tabby to run models locally without external dependencies.

**Sources:** [crates/tabby/Cargo.toml:52]()

---

## Enterprise Edition Integration

The enterprise edition functionality is conditionally compiled via the `ee` feature flag, which enables the `tabby-webserver` dependency. This architectural pattern allows Tabby to maintain a single codebase for both open-source and commercial offerings.

```mermaid
graph TB
    subgraph "Feature Flag System"
        DefaultFeatures["default = [ee, llama-cpp-server/binary]"]
        EEFeature["ee feature"]
        ProdFeature["prod feature"]
    end
    
    subgraph "Open Source Crates"
        TabbyBinary["tabby binary<br/>(src/main.rs)"]
        CoreCrates["Core crates<br/>(common, inference, download)"]
    end
    
    subgraph "Enterprise Crates (Optional)"
        TabbyWebserverDep["dep:tabby-webserver"]
        TabbyWebserver["tabby-webserver"]
        TabbySchema["tabby-schema"]
        TabbyDB["tabby-db"]
    end
    
    subgraph "Compilation"
        OpenSourceBuild["Open Source Build<br/>(--no-default-features)"]
        EnterpriseBuild["Enterprise Build<br/>(default)"]
    end
    
    DefaultFeatures --> EEFeature
    EEFeature --> TabbyWebserverDep
    TabbyWebserverDep --> TabbyWebserver
    ProdFeature --> TabbyWebserver
    
    TabbyBinary --> CoreCrates
    TabbyBinary -.->|"#[cfg(feature = ee)]"| TabbyWebserverDep
    
    TabbyWebserver --> TabbySchema
    TabbyWebserver --> TabbyDB
    
    OpenSourceBuild -.-> TabbyBinary
    EnterpriseBuild -.-> TabbyBinary
    EnterpriseBuild -.-> TabbyWebserver
```

**Sources:** [crates/tabby/Cargo.toml:9-19](), [crates/tabby/Cargo.toml:55]()

### Feature Flag Configuration

The main binary defines several feature flags:

| Feature | Dependencies | Purpose |
|---------|--------------|---------|
| `default` | `ee`, `llama-cpp-server/binary` | Standard build with enterprise features and native inference |
| `ee` | `dep:tabby-webserver` | Enables enterprise edition (GraphQL, auth, database) |
| `prod` | `ee`, `tabby-webserver/prod` | Production build with optimizations |
| `cuda` | `llama-cpp-server/cuda` | NVIDIA GPU acceleration |
| `rocm` | `llama-cpp-server/rocm` | AMD GPU acceleration |
| `vulkan` | `llama-cpp-server/vulkan` | Vulkan GPU acceleration |
| `static-ssl` | `openssl/vendored` | Statically link OpenSSL (for cross-compilation) |

**Sources:** [crates/tabby/Cargo.toml:9-19]()

### Conditional Compilation

Enterprise features are integrated using Rust's conditional compilation:

```rust
#[cfg(feature = "ee")]
use tabby_webserver;

// In service initialization:
#[cfg(feature = "ee")]
let webserver = tabby_webserver::public::create_service(...);
```

This allows the same binary to be built with or without enterprise features by simply changing cargo build flags:

- Open source: `cargo build --no-default-features`
- Enterprise: `cargo build` (default features enabled)

**Sources:** [crates/tabby/Cargo.toml:9-11](), [crates/tabby/Cargo.toml:55]()

---

## Build Features and Hardware Acceleration

Tabby supports multiple GPU acceleration backends through feature flags that propagate to the `llama-cpp-server` crate. These features determine which llama.cpp backend is compiled and linked.

```mermaid
graph TB
    subgraph "Feature Selection"
        CPU["Default (CPU)"]
        CUDAFeature["cuda feature"]
        ROCMFeature["rocm feature"]
        VulkanFeature["vulkan feature"]
    end
    
    subgraph "llama-cpp-server Build"
        LlamaCppBinary["llama-cpp-server/binary"]
        LlamaCppCUDA["llama-cpp-server/cuda"]
        LlamaCppROCM["llama-cpp-server/rocm"]
        LlamaCppVulkan["llama-cpp-server/vulkan"]
    end
    
    subgraph "C++ Backend Selection"
        LlamaCppCPU["llama.cpp<br/>(CPU-only)"]
        LlamaCppNVIDIA["llama.cpp<br/>(CUDA 11.7/12.4)"]
        LlamaCppAMD["llama.cpp<br/>(ROCm)"]
        LlamaCppCrossPlatform["llama.cpp<br/>(Vulkan)"]
    end
    
    CPU --> LlamaCppBinary
    CUDAFeature --> LlamaCppCUDA
    ROCMFeature --> LlamaCppROCM
    VulkanFeature --> LlamaCppVulkan
    
    LlamaCppBinary --> LlamaCppCPU
    LlamaCppCUDA --> LlamaCppNVIDIA
    LlamaCppROCM --> LlamaCppAMD
    LlamaCppVulkan --> LlamaCppCrossPlatform
```

**Sources:** [crates/tabby/Cargo.toml:12-14]()

### GPU Acceleration Matrix

| Feature | Target Hardware | CUDA Version | Build Requirements |
|---------|----------------|--------------|-------------------|
| *(none)* | CPU | N/A | C++ compiler |
| `cuda` | NVIDIA GPUs | 11.7 or 12.4 | CUDA Toolkit, nvcc |
| `rocm` | AMD GPUs | Latest ROCm | ROCm SDK, hipcc |
| `vulkan` | Cross-platform | N/A | Vulkan SDK, glslc |

The GPU features are mutually exclusive - only one can be enabled at build time. The build system passes these features to the llama.cpp C++ build via CMake configuration.

**Sources:** [crates/tabby/Cargo.toml:12-14]()

### Static Linking

The `static-ssl` feature enables vendored OpenSSL compilation for environments where OpenSSL is not available or when cross-compiling for different architectures:

```toml
static-ssl = ['openssl/vendored']
```

This is particularly useful for:
- Docker containers with minimal base images
- Cross-compilation to different Linux distributions
- Windows builds without OpenSSL pre-installed

**Sources:** [crates/tabby/Cargo.toml:18](), [crates/tabby/Cargo.toml:66-68]()

---

## Dependency Architecture Patterns

The Tabby codebase follows several dependency architecture patterns to maintain modularity and testability.

### Layered Dependency Graph

```mermaid
graph TB
    subgraph "Layer 3: Binary"
        MainBinary["tabby<br/>(orchestration)"]
    end
    
    subgraph "Layer 2: Services"
        InferenceImpls["http-api-bindings<br/>llama-cpp-server"]
        DownloadService["tabby-download"]
        WebserverService["tabby-webserver<br/>(optional)"]
    end
    
    subgraph "Layer 1: Abstractions"
        InferenceTraits["tabby-inference<br/>(traits)"]
        SchemaTraits["tabby-schema<br/>(traits)"]
    end
    
    subgraph "Layer 0: Foundation"
        CommonTypes["tabby-common<br/>(types, config, paths)"]
        Utilities["aim-downloader<br/>hash-ids<br/>ollama-api-bindings"]
    end
    
    MainBinary --> InferenceImpls
    MainBinary --> DownloadService
    MainBinary -.->|"optional"| WebserverService
    
    InferenceImpls --> InferenceTraits
    DownloadService --> CommonTypes
    WebserverService --> SchemaTraits
    WebserverService --> InferenceTraits
    
    InferenceTraits --> CommonTypes
    SchemaTraits --> CommonTypes
    
    InferenceImpls --> Utilities
    DownloadService --> Utilities
```

**Sources:** [Cargo.toml:3-24]()

### Trait-Based Abstraction

Core functionality uses trait-based abstraction to enable multiple implementations and testability:

1. **Model Inference**: `tabby-inference` defines traits (`Embedding`, `CompletionStream`) implemented by both `http-api-bindings` and `llama-cpp-server`

2. **Service Location**: `tabby-schema` defines service traits implemented by `tabby-webserver` for enterprise features

3. **Configuration**: `tabby-common` provides abstract configuration interfaces used throughout the codebase

This pattern allows:
- Easy addition of new inference backends
- Mocking for unit tests
- Clear separation of interface and implementation

**Sources:** [crates/tabby-inference/Cargo.toml:10-23]()

### Shared Workspace Dependencies

Common dependencies are defined once at the workspace level and referenced in individual crates using `.workspace = true`:

```toml
# In workspace Cargo.toml
[workspace.dependencies]
tokio = "1.28"
serde = { version = "1.0", features = ["derive"] }

# In crate Cargo.toml
[dependencies]
tokio.workspace = true
serde.workspace = true
```

This ensures version consistency and simplifies dependency management across the 20+ crates in the workspace.

**Sources:** [Cargo.toml:32-93](), [crates/tabby/Cargo.toml:22-64]()

---

## Build System and Tooling

### Build Script Integration

The main binary includes a build script that generates version information from git metadata:

```toml
[build-dependencies]
vergen = { version = "8.0.0", features = ["build", "git", "gitcl"] }
```

This provides build-time constants for:
- Git commit hash
- Git commit timestamp
- Build timestamp
- Build profile (debug/release)

**Sources:** [crates/tabby/Cargo.toml:70-71]()

### Development Dependencies

Test infrastructure is defined at both workspace and crate levels:

| Purpose | Dependencies |
|---------|--------------|
| **Snapshot Testing** | `insta` with yaml support |
| **JSON Assertions** | `assert-json-diff` |
| **Test Serialization** | `serde-jsonlines` |
| **Event Source Testing** | `reqwest-eventsource` |
| **Test Isolation** | `serial_test` with file locks |

**Sources:** [crates/tabby/Cargo.toml:73-79](), [Cargo.toml:62]()

### Cargo Machete Configuration

The crates use `cargo-machete` metadata to specify dependencies that appear unused but are actually required:

```toml
[package.metadata.cargo-machete]
ignored = ["openssl"]  # Required for static-ssl feature
```

This prevents false positives from unused dependency detection tools when dependencies are only used in specific build configurations.

**Sources:** [crates/tabby/Cargo.toml:81-82]()

---

## Binary Initialization Flow

The following diagram shows how the main binary initializes and composes services at runtime:

```mermaid
sequenceDiagram
    participant main as src/main.rs
    participant config as tabby_common::Config
    participant download as tabby_download
    participant inference as Inference Backend
    participant server as Axum HTTP Server
    participant webserver as tabby_webserver (optional)
    
    main->>config: Load config from ~/.tabby/config.toml
    config-->>main: Config struct
    
    main->>download: Check model files exist
    alt Models missing
        download->>download: Download from registry
        download-->>main: Models ready
    end
    
    main->>inference: Initialize inference backend
    alt Local inference
        inference->>inference: Start llama-cpp-server subprocess
    else Remote inference
        inference->>inference: Configure HTTP client
    end
    inference-->>main: CompletionStream + Embedding traits
    
    alt Enterprise edition enabled
        main->>webserver: create_service(inference)
        webserver-->>main: GraphQL router
    end
    
    main->>server: Build Axum router with routes
    server->>server: /v1/completions<br/>/v1/chat/completions<br/>/v1/events
    
    alt Enterprise routes
        server->>server: /graphql<br/>/auth endpoints
    end
    
    server->>server: Start listening on port
    server-->>main: Server running
```

**Sources:** [crates/tabby/Cargo.toml:1-83]()

The initialization follows this sequence:

1. **Configuration Loading**: Parse `Config.toml` and command-line arguments
2. **Model Verification**: Check for local model files, download if missing
3. **Inference Backend Selection**: Initialize either llama.cpp or HTTP API client based on configuration
4. **Service Composition**: Create service instances with dependency injection
5. **Route Registration**: Build Axum HTTP router with OpenAPI documentation
6. **Enterprise Integration**: Conditionally add GraphQL and authentication routes if `ee` feature enabled
7. **Server Startup**: Bind to configured address and start accepting requests

This modular initialization allows different deployment configurations (open-source vs enterprise, local vs remote inference) to share the same binary with different feature flags and runtime configuration.

---

# Page: Rust Workspace and Dependencies

# Rust Workspace and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/http-api-bindings/Cargo.toml](crates/http-api-bindings/Cargo.toml)
- [crates/tabby-common/Cargo.toml](crates/tabby-common/Cargo.toml)
- [crates/tabby-download/Cargo.toml](crates/tabby-download/Cargo.toml)
- [crates/tabby-inference/Cargo.toml](crates/tabby-inference/Cargo.toml)
- [crates/tabby/Cargo.toml](crates/tabby/Cargo.toml)

</details>



## Purpose and Scope

This document describes the Cargo workspace structure, crate organization, and dependency management in the Tabby project. It covers the workspace member hierarchy, shared dependencies defined at the workspace level, and the key external libraries used throughout the codebase. For information about configuration files and runtime paths, see [Configuration System](#2.2). For details on specific service implementations, see [Server Architecture](#3).

## Workspace Structure

Tabby uses Cargo's workspace feature to manage multiple related packages as a single unit. The workspace is defined in the root [Cargo.toml:1-24]() and uses resolver version "1".

### Workspace Members Hierarchy

```mermaid
graph TB
    subgraph "Main Binary"
        tabby["tabby<br/>(Main Binary)"]
    end
    
    subgraph "Core Library Crates"
        tabby-common["tabby-common<br/>(Shared Config & Utils)"]
        tabby-download["tabby-download<br/>(Model Downloads)"]
        tabby-inference["tabby-inference<br/>(Inference Abstractions)"]
        tabby-index["tabby-index<br/>(Code Indexing)"]
        tabby-crawler["tabby-crawler<br/>(Web Crawling)"]
        tabby-git["tabby-git<br/>(Git Operations)"]
    end
    
    subgraph "Enterprise Edition Crates"
        tabby-webserver["tabby-webserver<br/>(GraphQL & REST API)"]
        tabby-db["tabby-db<br/>(SQLite ORM)"]
        tabby-db-macros["tabby-db-macros<br/>(Proc Macros)"]
        tabby-schema["tabby-schema<br/>(Service Traits)"]
    end
    
    subgraph "Inference Bindings"
        llama-cpp-server["llama-cpp-server<br/>(Local Inference)"]
        http-api-bindings["http-api-bindings<br/>(External APIs)"]
        ollama-api-bindings["ollama-api-bindings<br/>(Ollama Support)"]
    end
    
    subgraph "Utility Crates"
        aim-downloader["aim-downloader<br/>(File Downloads)"]
        hash-ids["hash-ids<br/>(ID Hashing)"]
        tabby-index-cli["tabby-index-cli<br/>(CLI for Indexing)"]
        sqlx-migrate-validate["sqlx-migrate-validate<br/>(Migration Validator)"]
    end
    
    tabby --> tabby-common
    tabby --> tabby-download
    tabby --> tabby-inference
    tabby -.->|"optional ee feature"| tabby-webserver
    
    tabby-download --> aim-downloader
    tabby-inference --> llama-cpp-server
    tabby-inference --> http-api-bindings
    
    tabby-webserver --> tabby-db
    tabby-webserver --> tabby-schema
    tabby-webserver --> tabby-inference
    
    http-api-bindings --> ollama-api-bindings
    tabby-db --> tabby-db-macros
```

**Sources:** [Cargo.toml:1-24]()

The workspace contains 18 member crates organized into five categories:

1. **Main Binary** (`tabby`) - The primary executable that orchestrates all services
2. **Core Library Crates** - Fundamental functionality used across the project
3. **Enterprise Edition Crates** - Authentication, database, and GraphQL services (under `ee/` directory)
4. **Inference Bindings** - Adapters for local and remote AI model inference
5. **Utility Crates** - Specialized tools and helpers

## Workspace Configuration

The workspace defines common metadata and dependencies shared across all member crates.

### Workspace Package Metadata

[Cargo.toml:26-30]() defines common package attributes:

| Field | Value |
|-------|-------|
| `version` | `0.30.0-dev.0` |
| `edition` | `2021` |
| `authors` | `TabbyML Team` |
| `homepage` | `https://github.com/TabbyML/tabby` |

**Sources:** [Cargo.toml:26-30]()

### Workspace Dependencies

The workspace declares 80+ shared dependencies with pinned versions. Key categories include:

#### Async Runtime and Concurrency

```mermaid
graph LR
    tokio["tokio<br/>v1.28"]
    tokio-util["tokio-util<br/>v0.7.10"]
    tokio-retry["tokio-retry<br/>v0.3.0"]
    tokio-cron["tokio-cron-scheduler<br/>v0.9.4"]
    futures["futures<br/>v0.3.30"]
    async-stream["async-stream<br/>v0.3.5"]
    async-trait["async-trait<br/>v0.1.72"]
    
    tokio --> tokio-util
    tokio --> tokio-retry
    tokio --> tokio-cron
```

**Sources:** [Cargo.toml:38-50]()

| Dependency | Version | Purpose |
|------------|---------|---------|
| `tokio` | 1.28 | Async runtime for all async operations |
| `tokio-util` | 0.7.10 | Utilities including codec, time, and io |
| `tokio-retry` | 0.3.0 | Retry logic for async operations |
| `tokio-cron-scheduler` | 0.9.4 | Background job scheduling |
| `futures` | 0.3.30 | Future combinators and stream utilities |
| `async-stream` | 0.3.5 | Macro for creating streams |
| `async-trait` | 0.1.72 | Async functions in traits |

#### Web Framework and HTTP

```mermaid
graph TB
    axum["axum<br/>v0.8"]
    axum-extra["axum-extra<br/>v0.10"]
    hyper["hyper<br/>v1.1"]
    tower["tower<br/>v0.5"]
    tower-http["tower-http<br/>v0.5"]
    utoipa["utoipa<br/>v5.3"]
    reqwest["reqwest<br/>v0.12"]
    
    axum --> hyper
    axum --> tower
    axum-extra --> axum
    tower-http --> tower
```

**Sources:** [Cargo.toml:47-70]()

| Dependency | Version | Key Features |
|------------|---------|--------------|
| `axum` | 0.8 | Web framework built on hyper and tower |
| `axum-extra` | 0.10 | Additional extractors and utilities |
| `hyper` | 1.1 | Low-level HTTP implementation |
| `tower` | 0.5 | Modular networking components |
| `tower-http` | 0.5 | HTTP middleware (CORS, timeout) |
| `utoipa` | 5.3 | OpenAPI documentation generation |
| `reqwest` | 0.12 | HTTP client for external API calls |

#### Serialization and Data

```mermaid
graph LR
    serde["serde<br/>v1.0"]
    serde_json["serde_json<br/>v1"]
    serdeconv["serdeconv<br/>v0.4.1"]
    derive_builder["derive_builder<br/>v0.20"]
    chrono["chrono<br/>v0.4"]
    uuid["uuid<br/>v1.3.3"]
    
    serde --> serde_json
    serde --> serdeconv
```

**Sources:** [Cargo.toml:35-37, 48, 60, 95-101]()

| Dependency | Version | Purpose |
|------------|---------|---------|
| `serde` | 1.0 | Serialization/deserialization framework with derive support |
| `serde_json` | 1 | JSON support for serde |
| `serdeconv` | 0.4.1 | Conversion between serde formats |
| `derive_builder` | 0.20 | Builder pattern code generation |
| `chrono` | 0.4 | Date and time handling |
| `uuid` | 1.3.3 | UUID generation with v4 and fast-rng features |

#### Observability and Logging

[Cargo.toml:41-42, 80-89]() defines tracing and OpenTelemetry dependencies:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `tracing` | 0.1 | Structured logging and diagnostics |
| `tracing-subscriber` | 0.3 | Collecting and outputting traces |
| `tracing-opentelemetry` | 0.28.0 | OpenTelemetry integration |
| `opentelemetry` | 0.27.0 | Observability API (trace, metrics) |
| `opentelemetry_sdk` | 0.27.0 | SDK implementation with rt-tokio |
| `opentelemetry-otlp` | 0.27.0 | OTLP protocol support |

#### Search and Indexing

[Cargo.toml:45]() declares the Tantivy search engine:

```
tantivy = { git = "https://github.com/quickwit-oss/tantivy", rev = "4143d31" }
```

Tantivy is pinned to a specific Git revision rather than using a crates.io version, providing a custom fork with specific optimizations.

**Sources:** [Cargo.toml:45]()

#### Database

[Cargo.toml:92]() uses a forked version of SQLx:

```
sqlx = { git = "https://github.com/wsxiaoys/sqlx", rev = "77eb94d" }
```

This fork addresses datetime encoding issues (see comments [Cargo.toml:90-91]()).

**Sources:** [Cargo.toml:90-92]()

#### AI Model Integration

```mermaid
graph LR
    async-openai-alt["async-openai-alt<br/>v0.26.2"]
    reqwest-eventsource["reqwest-eventsource<br/>v0.6"]
    
    async-openai-alt --> reqwest
    async-openai-alt --> reqwest-eventsource
```

**Sources:** [Cargo.toml:76, 61]()

| Dependency | Version | Purpose |
|------------|---------|---------|
| `async-openai-alt` | 0.26.2 | OpenAI API client with streaming support |
| `reqwest-eventsource` | 0.6 | Server-Sent Events for streaming completions |

#### Additional Utilities

| Dependency | Version | Purpose |
|------------|---------|---------|
| `anyhow` | 1.0.71 | Flexible error handling |
| `thiserror` | 1.0.49 | Custom error type derivation |
| `strum` | 0.24 | Enum utilities with derive support |
| `regex` | 1.10.0 | Regular expressions |
| `lazy_static` | 1.4.0 | Lazy static initialization |
| `cached` | 0.49.3 | Function memoization |
| `juniper` | 0.16 | GraphQL server implementation |
| `validator` | 0.18.1 | Struct validation with derive macros |
| `ldap3` | 0.11.0 | LDAP authentication support |

**Sources:** [Cargo.toml:32-94]()

## Main Binary Crate: `tabby`

The `tabby` crate [crates/tabby/Cargo.toml]() is the primary executable that orchestrates all services.

### Feature Flags

```mermaid
graph TB
    default["default"]
    ee["ee"]
    prod["prod"]
    cuda["cuda"]
    rocm["rocm"]
    vulkan["vulkan"]
    static-ssl["static-ssl"]
    
    default --> ee
    default --> llama-binary["llama-cpp-server/binary"]
    
    ee --> tabby-webserver["dep:tabby-webserver"]
    prod --> ee
    prod --> webserver-prod["tabby-webserver/prod"]
    
    cuda --> llama-cuda["llama-cpp-server/cuda"]
    rocm --> llama-rocm["llama-cpp-server/rocm"]
    vulkan --> llama-vulkan["llama-cpp-server/vulkan"]
    
    static-ssl --> openssl-vendored["openssl/vendored"]
```

**Sources:** [crates/tabby/Cargo.toml:9-19]()

| Feature | Dependencies | Purpose |
|---------|--------------|---------|
| `default` | `ee`, `llama-cpp-server/binary` | Standard build with enterprise and llama.cpp |
| `ee` | `tabby-webserver` | Enable enterprise edition features |
| `prod` | `ee`, `tabby-webserver/prod` | Production build with optimizations |
| `cuda` | `llama-cpp-server/cuda` | NVIDIA GPU acceleration |
| `rocm` | `llama-cpp-server/rocm` | AMD GPU acceleration |
| `vulkan` | `llama-cpp-server/vulkan` | Vulkan GPU support |
| `static-ssl` | `openssl/vendored` | Statically link OpenSSL |

### Direct Dependencies

The `tabby` binary depends on 40+ crates [crates/tabby/Cargo.toml:21-65]():

**Internal Dependencies:**
- `tabby-common` - Shared configuration and paths
- `tabby-download` - Model download functionality
- `tabby-inference` - Inference abstractions
- `http-api-bindings` - External API clients
- `llama-cpp-server` - Local inference server
- `tabby-webserver` (optional with `ee` feature) - GraphQL and REST API

**Key External Dependencies:**
- `axum`, `hyper`, `tower-http` - Web server stack
- `utoipa`, `utoipa-swagger-ui` - OpenAPI documentation
- `clap` - Command-line argument parsing
- `sysinfo`, `nvml-wrapper` - System and GPU monitoring
- `axum-prometheus` - Metrics collection
- `color-eyre` - Enhanced error reporting
- `spinners` - CLI progress indicators

**Sources:** [crates/tabby/Cargo.toml:21-65]()

### Build Dependencies

[crates/tabby/Cargo.toml:70-71]() uses `vergen` for build-time information:

```toml
[build-dependencies]
vergen = { version = "8.0.0", features = ["build", "git", "gitcl"] }
```

This generates build metadata including Git commit hash and build timestamp.

**Sources:** [crates/tabby/Cargo.toml:70-71]()

## Core Library Crates

### `tabby-common`

Provides shared configuration types, path utilities, and common data structures.

**Dependencies** [crates/tabby-common/Cargo.toml:8-30]():
- `home` - User home directory detection
- `serde`, `serdeconv`, `serde_json` - Serialization
- `reqwest` - HTTP client with JSON support
- `tantivy` - Search engine types
- `utoipa` - OpenAPI schema generation
- `derive_builder` - Builder pattern
- `validator` - Input validation
- `parse-git-url` - Git URL parsing
- `axum`, `axum-extra` - Web framework types

**Test Feature:** `testutils` for test utilities [crates/tabby-common/Cargo.toml:36-37]().

**Sources:** [crates/tabby-common/Cargo.toml]()

### `tabby-download`

Handles model file downloads with retry logic.

```mermaid
graph LR
    tabby-download["tabby-download"]
    aim-downloader["aim-downloader"]
    tabby-common["tabby-common"]
    tokio-retry["tokio-retry"]
    
    tabby-download --> aim-downloader
    tabby-download --> tabby-common
    tabby-download --> tokio-retry
```

**Dependencies** [crates/tabby-download/Cargo.toml:6-12]():
- `aim-downloader` - File download implementation
- `tabby-common` - Shared types
- `anyhow` - Error handling
- `tracing` - Logging
- `tokio-retry` - Retry strategies

**Sources:** [crates/tabby-download/Cargo.toml]()

### `tabby-inference`

Defines abstract interfaces for AI model inference, with concrete implementations in binding crates.

```mermaid
graph TB
    tabby-inference["tabby-inference<br/>(Abstract Interfaces)"]
    
    subgraph "Implementations"
        llama-cpp["llama-cpp-server"]
        http-api["http-api-bindings"]
        ollama["ollama-api-bindings"]
    end
    
    llama-cpp -.->|implements| tabby-inference
    http-api -.->|implements| tabby-inference
    ollama -.->|via http-api| tabby-inference
```

**Dependencies** [crates/tabby-inference/Cargo.toml:10-22]():
- `async-trait` - Trait definitions for async methods
- `dashmap` - Concurrent hashmap for caching
- `derive_builder` - Builder pattern for configs
- `trie-rs` - Prefix tree for token filtering
- `async-openai-alt` - OpenAI types
- `secrecy` - Secure string handling
- `tabby-common` - Shared types

**Sources:** [crates/tabby-inference/Cargo.toml]()

### `http-api-bindings`

Implements inference interfaces for external HTTP APIs (OpenAI, Azure, Ollama).

**Dependencies** [crates/http-api-bindings/Cargo.toml:8-24]():
- `tabby-inference` - Interface definitions
- `ollama-api-bindings` - Ollama-specific protocol
- `async-openai-alt` - OpenAI client
- `reqwest`, `reqwest-eventsource` - HTTP and SSE
- `tokio-retry` - Retry logic
- `leaky-bucket` - Rate limiting

**Sources:** [crates/http-api-bindings/Cargo.toml]()

## Enterprise Edition Crates

All enterprise crates are located in the `ee/` directory and are conditionally compiled with the `ee` feature flag.

### Crate Relationships

```mermaid
graph TB
    tabby-webserver["ee/tabby-webserver<br/>(Main EE Server)"]
    tabby-schema["ee/tabby-schema<br/>(Service Traits)"]
    tabby-db["ee/tabby-db<br/>(SQLite ORM)"]
    tabby-db-macros["ee/tabby-db-macros<br/>(Procedural Macros)"]
    
    tabby-webserver --> tabby-schema
    tabby-webserver --> tabby-db
    tabby-db --> tabby-db-macros
    
    tabby-schema -.->|"defines interfaces"| Services["Authentication<br/>Thread Management<br/>Answer Engine<br/>Repository Access"]
    tabby-db -.->|"provides storage"| Tables["users<br/>threads<br/>messages<br/>repositories"]
```

**Sources:** [Cargo.toml:20-24]()

### `tabby-webserver`

The main enterprise edition server implementing GraphQL API, authentication, and thread management. See [Enterprise Web Server](#4.6) for detailed architecture.

### `tabby-db`

SQLite-based database layer with SQLx integration. See [Database Schema and Operations](#4.4) for schema details.

### `tabby-db-macros`

Procedural macros for database operations, likely providing derive macros for database entity mapping.

### `tabby-schema`

Defines service trait interfaces using a service locator pattern. See [GraphQL API and Services](#4.2) for the service architecture.

**Sources:** [Cargo.toml:20-24]()

## Dependency Management Patterns

### Git Dependencies

The workspace uses Git dependencies for libraries requiring specific patches or features:

```toml
tantivy = { git = "https://github.com/quickwit-oss/tantivy", rev = "4143d31" }
sqlx = { git = "https://github.com/wsxiaoys/sqlx", rev = "77eb94d" }
```

Both are pinned to specific commits for reproducible builds.

**Sources:** [Cargo.toml:45, 92]()

### Path Dependencies

Internal crates use path dependencies for local development:

```toml
tabby-common = { path = "../tabby-common" }
tabby-inference = { path = "../tabby-inference" }
hash-ids = { path = "./crates/hash-ids" }
```

**Sources:** [crates/tabby/Cargo.toml:22-24](), [Cargo.toml:63]()

### Optional Dependencies

The `ee` feature uses optional dependencies to conditionally include enterprise code:

```toml
[dependencies]
tabby-webserver = { path = "../../ee/tabby-webserver", optional = true }

[features]
ee = ["dep:tabby-webserver"]
```

**Sources:** [crates/tabby/Cargo.toml:11, 55]()

### Cargo Machete Ignored Dependencies

Some crates declare dependencies that appear unused to static analysis but are required at runtime or by macros:

```toml
[package.metadata.cargo-machete]
ignored = ["openssl"]  # Required for static-ssl feature
```

```toml
ignored = [
    # required in utoipa ToSchema.
    "serde_json"
]
```

**Sources:** [crates/tabby/Cargo.toml:81-82](), [crates/tabby-common/Cargo.toml:39-43]()

### Workspace Inheritance

Member crates inherit common dependencies from the workspace:

```toml
# In workspace Cargo.toml
[workspace.dependencies]
anyhow = "1.0.71"

# In member Cargo.toml
[dependencies]
anyhow.workspace = true
```

This ensures version consistency across the entire workspace.

**Sources:** [Cargo.toml:32-94](), [crates/tabby/Cargo.toml:47]()

## Key Dependency Summary

The following table summarizes the most critical dependencies and their roles in the system:

| Dependency | Category | Primary Use Cases |
|------------|----------|-------------------|
| `tokio` | Runtime | Async I/O, task spawning, timers |
| `axum` | Web | HTTP server, routing, middleware |
| `serde` | Serialization | JSON/config serialization, API contracts |
| `tantivy` | Search | Full-text search, code indexing |
| `sqlx` | Database | SQLite operations, migrations |
| `utoipa` | Documentation | OpenAPI spec generation |
| `async-openai-alt` | AI | OpenAI API client, streaming completions |
| `tracing` | Observability | Structured logging, distributed tracing |
| `clap` | CLI | Command-line parsing |
| `reqwest` | HTTP Client | External API calls, downloads |
| `juniper` | GraphQL | GraphQL server (Enterprise Edition) |
| `validator` | Validation | Input validation, constraints |

**Sources:** [Cargo.toml:32-94](), [crates/tabby/Cargo.toml:21-65]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/llama-cpp-server/Cargo.toml](crates/llama-cpp-server/Cargo.toml)
- [crates/llama-cpp-server/src/lib.rs](crates/llama-cpp-server/src/lib.rs)
- [crates/llama-cpp-server/src/supervisor.rs](crates/llama-cpp-server/src/supervisor.rs)
- [crates/tabby-common/src/config.rs](crates/tabby-common/src/config.rs)
- [crates/tabby-common/src/lib.rs](crates/tabby-common/src/lib.rs)
- [crates/tabby-common/src/path.rs](crates/tabby-common/src/path.rs)
- [crates/tabby/src/main.rs](crates/tabby/src/main.rs)
- [crates/tabby/src/services/embedding.rs](crates/tabby/src/services/embedding.rs)
- [crates/tabby/src/services/model/mod.rs](crates/tabby/src/services/model/mod.rs)

</details>



## Purpose and Scope

The Configuration System manages all runtime settings for Tabby through a TOML-based configuration file. It handles model selection (local and remote), repository indexing settings, server parameters, and RAG (Retrieval Augmented Generation) tuning. This page documents the configuration file structure, loading process, validation logic, and path resolution mechanisms.

For model download and registry systems, see [Model Management and Download](#2.3). For how models are used during inference, see [AI Model Integration and Inference](#3.4).

---

## Configuration File Location and Loading

### File Path Resolution

The configuration system uses `~/.tabby/config.toml` as the primary configuration file. The path can be overridden via the `TABBY_ROOT` environment variable.

```mermaid
graph TB
    EnvVar["TABBY_ROOT env var"]
    HomeDir["~/.tabby (default)"]
    TabbyRoot["tabby_root()"]
    ConfigFile["config.toml"]
    
    EnvVar -->|"if set"| TabbyRoot
    HomeDir -->|"fallback"| TabbyRoot
    TabbyRoot --> ConfigFile
    
    ConfigFile -->|"serdeconv::from_toml_file()"| ConfigStruct["Config struct"]
```
**Diagram: Configuration File Path Resolution**

**Sources:** [crates/tabby-common/src/path.rs:1-57](), [crates/tabby-common/src/config.rs:42-89]()

### Configuration Loading Process

The `Config::load()` method implements a multi-stage loading process with validation and fallback logic:

```mermaid
sequenceDiagram
    participant Main as main()
    participant ConfigLoad as Config::load()
    participant PathCheck as File System
    participant Parser as TOML Parser
    participant Validator as Validators
    
    Main->>ConfigLoad: Load configuration
    ConfigLoad->>PathCheck: Check config_file() exists
    
    alt File exists
        ConfigLoad->>Parser: serdeconv::from_toml_file()
        Parser-->>ConfigLoad: Config struct
        ConfigLoad->>Validator: validate_dirs()
        
        alt Validation fails
            Validator-->>ConfigLoad: Error
            ConfigLoad->>ConfigLoad: Print warning
            ConfigLoad->>ConfigLoad: Use Default::default()
        else Validation succeeds
            ConfigLoad->>Validator: validate_config()
            alt Config invalid
                Validator-->>ConfigLoad: Error
                ConfigLoad->>ConfigLoad: Print error
                ConfigLoad->>Main: process::exit(1)
            else Config valid
                ConfigLoad-->>Main: Config
            end
        end
    else File not found
        ConfigLoad->>ConfigLoad: Use Default::default()
        ConfigLoad-->>Main: Config
    end
```
**Diagram: Configuration Loading and Validation Flow**

**Sources:** [crates/tabby-common/src/config.rs:42-89](), [crates/tabby/src/main.rs:54-74]()

The loading process includes two validation stages:
1. **Directory validation** (`validate_dirs()`): Checks for duplicate repository directories, prints warnings, and falls back to defaults
2. **Config validation** (`validate_config()`): Validates model configurations, exits the process on failure

---

## Configuration Structure

### Top-Level Configuration Schema

The `Config` struct defines the complete configuration hierarchy:

| Field | Type | Description |
|-------|------|-------------|
| `repositories` | `Vec<RepositoryConfig>` | Git repositories to index |
| `server` | `ServerConfig` | HTTP server settings |
| `model` | `ModelConfigGroup` | Model configurations (completion, chat, embedding) |
| `completion` | `CompletionConfig` | Completion service parameters |
| `embedding` | `EmbeddingConfig` | Embedding service parameters |
| `answer` | `AnswerConfig` | Answer engine (RAG) parameters |
| `additional_languages` | `Vec<Language>` | Custom language definitions |

**Sources:** [crates/tabby-common/src/config.rs:17-39]()

```mermaid
graph TB
    Config["Config"]
    
    Config --> Repos["repositories: Vec<RepositoryConfig>"]
    Config --> Server["server: ServerConfig"]
    Config --> Models["model: ModelConfigGroup"]
    Config --> Completion["completion: CompletionConfig"]
    Config --> Embed["embedding: EmbeddingConfig"]
    Config --> Answer["answer: AnswerConfig"]
    Config --> Languages["additional_languages: Vec<Language>"]
    
    Models --> CompModel["completion: Option<ModelConfig>"]
    Models --> ChatModel["chat: Option<ModelConfig>"]
    Models --> EmbedModel["embedding: ModelConfig"]
    
    CompModel --> LocalOrHttp1["Local or Http"]
    ChatModel --> LocalOrHttp2["Local or Http"]
    EmbedModel --> LocalOrHttp3["Local or Http"]
    
    Repos --> GitUrl["git_url: String"]
    
    Server --> Timeout["completion_timeout: u64"]
    
    Completion --> MaxInput["max_input_length: usize"]
    Completion --> MaxDecode["max_decoding_tokens: usize"]
    Completion --> CodeSearch["code_search_params: CodeSearchParams"]
    
    Answer --> AnswerCodeSearch["code_search_params: CodeSearchParams"]
    Answer --> Penalty["presence_penalty: f32"]
    Answer --> SystemPrompt["system_prompt: String"]
```
**Diagram: Configuration Structure Hierarchy**

**Sources:** [crates/tabby-common/src/config.rs:17-469]()

---

## Model Configuration

### Model Configuration Types

Tabby supports two model backend types via the `ModelConfig` enum:

```mermaid
graph LR
    ModelConfig["ModelConfig enum"]
    
    ModelConfig --> Local["Local(LocalModelConfig)"]
    ModelConfig --> Http["Http(HttpModelConfig)"]
    
    Local --> ModelId["model_id: String"]
    Local --> Parallel["parallelism: u8 (default: 4)"]
    Local --> GPU["num_gpu_layers: u16 (default: 9999)"]
    Local --> FastAttn["enable_fast_attention: Option<bool>"]
    Local --> CtxSize["context_size: usize (default: 4096)"]
    Local --> StopWords1["additional_stop_words: Option<Vec<String>>"]
    
    Http --> Kind["kind: String"]
    Http --> Endpoint["api_endpoint: Option<String>"]
    Http --> ApiKey["api_key: Option<String>"]
    Http --> RateLimit["rate_limit: RateLimit"]
    Http --> ModelName["model_name: Option<String>"]
    Http --> PromptTpl["prompt_template: Option<String>"]
    Http --> ChatTpl["chat_template: Option<String>"]
    Http --> SupportedModels["supported_models: Option<Vec<String>>"]
    Http --> StopWords2["additional_stop_words: Option<Vec<String>>"]
```
**Diagram: Model Configuration Types and Fields**

**Sources:** [crates/tabby-common/src/config.rs:263-345](), [crates/tabby-common/src/config.rs:288-325]()

### Model Configuration Group

The `ModelConfigGroup` organizes three types of models:

| Field | Type | Default | Purpose |
|-------|------|---------|---------|
| `completion` | `Option<ModelConfig>` | `None` | Code completion model |
| `chat` | `Option<ModelConfig>` | `None` | Chat/conversation model |
| `embedding` | `ModelConfig` | Nomic-Embed-Text (local) | Semantic search embeddings |

**Sources:** [crates/tabby-common/src/config.rs:245-261]()

### Local Model Configuration

For `LocalModelConfig`, the system resolves the model path and passes parameters to `llama-server`:

```mermaid
sequenceDiagram
    participant Config as LocalModelConfig
    participant Resolver as resolve_model_path()
    participant Server as LlamaCppSupervisor
    participant Binary as llama-server binary
    
    Config->>Resolver: model_id
    
    alt Path exists locally
        Resolver->>Resolver: Check path.join("ggml")
        Resolver->>Resolver: get_model_entry_path()
        Resolver-->>Config: Local file path
    else Model from registry
        Resolver->>Resolver: parse_model_id()
        Resolver->>Resolver: ModelRegistry::new()
        Resolver->>Resolver: get_model_entry_path()
        Resolver-->>Config: Registry path
    end
    
    Config->>Server: Create supervisor with params
    Note over Server: num_gpu_layers, parallelism,<br/>enable_fast_attention, context_size
    
    Server->>Binary: Spawn with args
    Note over Binary: -m model_path<br/>-ngl num_gpu_layers<br/>-np parallelism<br/>--ctx-size context_size<br/>-fa (if enabled)
```
**Diagram: Local Model Configuration Resolution and Initialization**

**Sources:** [crates/llama-cpp-server/src/lib.rs:282-301](), [crates/llama-cpp-server/src/supervisor.rs:24-91]()

### HTTP Model Configuration

The `HttpModelConfig` supports various HTTP-based model backends:

| `kind` Value | Backend Type | Required Fields |
|--------------|--------------|-----------------|
| `llama.cpp/completion` | llama.cpp completion API | `api_endpoint`, `prompt_template` |
| `llama.cpp/embedding` | llama.cpp embedding API | `api_endpoint` |
| `openai/chat` | OpenAI chat completions API | `api_endpoint`, `api_key` (optional) |

The `supported_models` field enables validation when `model_name` is specified:

**Sources:** [crates/tabby-common/src/config.rs:115-130]()

---

## Repository Configuration

### Repository URL Handling

The `RepositoryConfig` struct manages Git repository configurations with URL canonicalization:

```mermaid
graph TB
    GitUrl["git_url: String"]
    
    GitUrl --> Canonicalize["RepositoryConfig::canonicalize_url()"]
    
    Canonicalize --> StripGit["Strip .git suffix"]
    StripGit --> ParseUrl["Parse as URL"]
    ParseUrl --> StripAuth["Remove username/password"]
    StripAuth --> Canonical["Canonical URL"]
    
    Canonical --> DirName["resolve_dir_name()"]
    DirName --> Sanitize["sanitize_name()"]
    Sanitize --> SafeName["Safe directory name"]
    
    Canonical --> CheckLocal["resolve_is_local_dir()"]
    
    CheckLocal -->|"starts with file://"| LocalPath["Parse file:// URL"]
    CheckLocal -->|"remote"| RemotePath["repositories_dir().join(SafeName)"]
    
    LocalPath --> FinalDir["Final directory path"]
    RemotePath --> FinalDir
```
**Diagram: Repository Configuration URL Processing**

**Sources:** [crates/tabby-common/src/config.rs:156-206]()

### Directory Name Sanitization

The `sanitize_name()` function converts URLs into filesystem-safe directory names:
- Preserves: `a-z`, `A-Z`, `0-9`, `_`, `.`, `-`
- Replaces all other characters with `_`
- Deduplicates consecutive underscores

Example: `https://github.com/TabbyML/tabby.git` → `https_github.com_TabbyML_tabby`

**Sources:** [crates/tabby-common/src/config.rs:208-218]()

### Local vs Remote Repositories

The system distinguishes between local and remote repositories:
- **Local**: URL starts with `file://`, resolved to filesystem path
- **Remote**: Cloned to `~/.tabby/repositories/{sanitized_name}`

**Sources:** [crates/tabby-common/src/config.rs:185-196](), [crates/tabby-common/src/config.rs:203-205]()

---

## Service Configuration Parameters

### Server Configuration

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `completion_timeout` | `u64` | 30 | Timeout in seconds for `/v1/completion` API |

**Sources:** [crates/tabby-common/src/config.rs:220-232]()

### Completion Configuration

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `max_input_length` | `usize` | 1536 | Maximum input tokens for completion (1024 + 512) |
| `max_decoding_tokens` | `usize` | 64 | Maximum tokens to generate |
| `code_search_params` | `CodeSearchParams` | Default | RAG search parameters (min scores, num results) |

**Sources:** [crates/tabby-common/src/config.rs:373-405]()

### Embedding Configuration

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `max_input_length` | `usize` | 5120 | Maximum characters for embedding (aligned with llama.cpp ubatch-size of 4096 tokens at 100:75 token-to-word ratio) |

**Sources:** [crates/tabby-common/src/config.rs:407-418]()

### Answer Configuration

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `code_search_params` | `CodeSearchParams` | Custom defaults | RAG search parameters for answer engine |
| `presence_penalty` | `f32` | 0.5 | Penalize token repetition |
| `system_prompt` | `String` | Default prompt | System message for chat context |

Default code search parameters for answers:
- `min_embedding_score`: 0.5
- `min_bm25_score`: -1.0 (disabled)
- `min_rrf_score`: -1.0 (disabled)
- `num_to_return`: 10
- `num_to_score`: 100

**Sources:** [crates/tabby-common/src/config.rs:433-469]()

---

## Path Resolution System

### Path Hierarchy

The configuration system uses a hierarchical path structure under the Tabby root directory:

```mermaid
graph TB
    Root["TABBY_ROOT<br/>(env var or ~/.tabby)"]
    
    Root --> Config["config.toml"]
    Root --> Repos["repositories/"]
    Root --> Models["models/"]
    Root --> Index["index/"]
    Root --> Events["events/"]
    Root --> UsageId["usage_anonymous_id"]
    
    Repos --> RepoDir1["repository_dir_1/"]
    Repos --> RepoDir2["repository_dir_2/"]
    
    Models --> Model1["model_1/"]
    Models --> Model2["model_2/"]
    
    Model1 --> GGML["ggml/"]
    GGML --> ModelFile["00001-of-00002.gguf"]
    Model1 --> TabbyJson["tabby.json"]
```
**Diagram: Tabby Directory Structure and Path Resolution**

**Sources:** [crates/tabby-common/src/path.rs:1-57]()

### Path Resolution Functions

| Function | Returns | Environment Override |
|----------|---------|---------------------|
| `tabby_root()` | Base directory | `TABBY_ROOT` |
| `config_file()` | `{root}/config.toml` | - |
| `repositories_dir()` | `{root}/repositories` | - |
| `models_dir()` | `{root}/models` | `TABBY_MODEL_CACHE_ROOT` |
| `index_dir()` | `{root}/index` | - |
| `events_dir()` | `{root}/events` | - |

**Sources:** [crates/tabby-common/src/path.rs:23-55]()

---

## Configuration Validation

### Validation Process

The configuration system implements two-stage validation:

```mermaid
graph TB
    LoadConfig["Config::load()"]
    
    LoadConfig --> ValidateDirs["validate_dirs()"]
    
    ValidateDirs --> CheckDups["Check for duplicate directories"]
    CheckDups -->|"Duplicates found"| WarnAndDefault["Print warning<br/>Use default config"]
    CheckDups -->|"No duplicates"| ValidateConfig["validate_config()"]
    
    ValidateConfig --> ValidateCompletion["validate_model_config(completion)"]
    ValidateConfig --> ValidateChat["validate_model_config(chat)"]
    
    ValidateCompletion --> CheckSupported1["Check model_name in supported_models"]
    ValidateChat --> CheckSupported2["Check model_name in supported_models"]
    
    CheckSupported1 -->|"Invalid"| ExitProcess["Print error<br/>process::exit(1)"]
    CheckSupported2 -->|"Invalid"| ExitProcess
    
    CheckSupported1 -->|"Valid"| Success["Return Config"]
    CheckSupported2 -->|"Valid"| Success
    
    WarnAndDefault --> Success
```
**Diagram: Configuration Validation Logic Flow**

**Sources:** [crates/tabby-common/src/config.rs:54-130]()

### Duplicate Directory Detection

The `validate_dirs()` method ensures no two repositories resolve to the same directory:

1. Iterates through all `repositories`
2. Calls `repo.dir().display().to_string()` for each
3. Inserts into `HashSet<String>`
4. Returns error if insertion fails (duplicate detected)

**Sources:** [crates/tabby-common/src/config.rs:97-106]()

### Model Configuration Validation

The `validate_model_config()` method validates HTTP model configurations:

1. Checks if `model_name` is specified
2. If `supported_models` list exists, verifies `model_name` is in the list
3. Returns error if `model_name` is not supported

This prevents runtime errors when connecting to external model APIs.

**Sources:** [crates/tabby-common/src/config.rs:115-130]()

---

## Configuration ID System

### Repository Configuration IDs

The system uses a hash-based ID scheme to reference configuration items:

```mermaid
graph LR
    Index["Array index (usize)"]
    
    Index --> Encode["HashIds::encode()"]
    Encode --> HashId["Encoded hash (min length 6)"]
    HashId --> Prefix["Add 'config:' prefix"]
    Prefix --> ConfigId["config:ABC123"]
    
    ConfigId --> Decode["Strip prefix"]
    Decode --> HashDecode["HashIds::decode()"]
    HashDecode --> OriginalIndex["Original index (usize)"]
```
**Diagram: Configuration ID Encoding/Decoding System**

The `hash_ids` crate provides deterministic, reversible ID generation:
- Salt: `"tabby-config-id-serializer"`
- Minimum length: 6 characters
- Format: `config:{encoded_hash}`

**Functions:**
- `config_index_to_id(index: usize) -> String`: Converts array index to ID
- `config_id_to_index(id: &str) -> Result<usize>`: Decodes ID back to index

**Sources:** [crates/tabby-common/src/config.rs:133-154]()

---

## Configuration Usage Example

Here's how the configuration flows from file to runtime:

```mermaid
sequenceDiagram
    participant Main as main()
    participant Config as Config::load()
    participant Models as load_code_generation_and_chat()
    participant LlamaCpp as llama_cpp_server
    participant HTTP as http_api_bindings
    
    Main->>Config: Load from config.toml
    Config-->>Main: Config struct
    
    Main->>Models: Pass model configs
    
    alt Local completion model
        Models->>LlamaCpp: create_completion(LocalModelConfig)
        Note over LlamaCpp: Uses model_id, parallelism,<br/>num_gpu_layers, context_size
        LlamaCpp-->>Models: CompletionStream + PromptInfo
    else HTTP completion model
        Models->>HTTP: create(HttpModelConfig)
        Note over HTTP: Uses kind, api_endpoint,<br/>api_key, model_name
        HTTP-->>Models: CompletionStream
    end
    
    alt Local chat model
        Models->>LlamaCpp: create_chat_completion(LocalModelConfig)
        LlamaCpp-->>Models: ChatCompletionStream
    else HTTP chat model
        Models->>HTTP: create_chat(HttpModelConfig)
        HTTP-->>Models: ChatCompletionStream
    end
    
    Models-->>Main: Code generation services
```
**Diagram: Configuration Flow from Load to Service Creation**

**Sources:** [crates/tabby/src/main.rs:60-74](), [crates/tabby/src/services/model/mod.rs:13-81](), [crates/llama-cpp-server/src/lib.rs:177-261]()

---

# Page: Model Management and Download

# Model Management and Download

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changes/v0.21.1.md](.changes/v0.21.1.md)
- [.changes/v0.21.2.md](.changes/v0.21.2.md)
- [CHANGELOG.md](CHANGELOG.md)
- [crates/tabby-common/src/registry.rs](crates/tabby-common/src/registry.rs)
- [crates/tabby-download/src/lib.rs](crates/tabby-download/src/lib.rs)
- [crates/tabby/src/download.rs](crates/tabby/src/download.rs)

</details>



## Purpose and Scope

This document describes Tabby's model management and download system, which handles the retrieval, verification, and storage of machine learning models used for code completion, chat, and embeddings. The system supports downloading models from multiple sources with integrity verification, manages multi-part models, and maintains a local cache with metadata.

For information about how models are loaded and used for inference, see [AI Model Integration and Inference](#3.4). For configuration of model parameters, see [Configuration System](#2.2).

---

## Model Registry Architecture

The model registry provides a centralized catalog of available models with their metadata, download URLs, and capabilities. The registry follows a two-tier architecture with remote-first lookup and local fallback.

### Registry Structure

```mermaid
graph TB
    subgraph "Remote Registry Source"
        GitHub["GitHub Repository<br/>registry-tabby/models.json"]
    end
    
    subgraph "ModelRegistry struct"
        Registry["ModelRegistry<br/>name: String<br/>models: Vec&lt;ModelInfo&gt;"]
        LoadRemote["load_remote_registry()"]
        LoadLocal["load_local_registry()"]
    end
    
    subgraph "Model Metadata"
        ModelInfo["ModelInfo<br/>name, urls, sha256<br/>prompt_template<br/>chat_template<br/>partition_urls"]
        PartitionModelUrl["PartitionModelUrl<br/>urls: Vec&lt;String&gt;<br/>sha256: String"]
    end
    
    subgraph "Local Cache"
        ModelsJson["~/.tabby/models/<br/>{registry}/models.json"]
    end
    
    Registry -->|"fetches"| LoadRemote
    Registry -->|"fallback"| LoadLocal
    LoadRemote -->|"downloads from"| GitHub
    LoadRemote -->|"saves to"| ModelsJson
    LoadLocal -->|"reads from"| ModelsJson
    Registry -->|"contains"| ModelInfo
    ModelInfo -->|"may contain"| PartitionModelUrl
    
    style Registry fill:#f9f9f9
    style ModelInfo fill:#f9f9f9
```

**Sources:** [crates/tabby-common/src/registry.rs:78-106](), [crates/tabby-common/src/registry.rs:38-72]()

### ModelInfo Structure

The `ModelInfo` struct defines metadata for each model in the registry:

| Field | Type | Description |
|-------|------|-------------|
| `name` | `String` | Model identifier (e.g., "StarCoder-1B") |
| `prompt_template` | `Option<String>` | Template for completion models |
| `chat_template` | `Option<String>` | Template for chat models |
| `urls` | `Option<Vec<String>>` | Primary download URLs |
| `sha256` | `Option<String>` | Checksum for single-file models |
| `partition_urls` | `Option<Vec<PartitionModelUrl>>` | URLs for multi-part models |

**Sources:** [crates/tabby-common/src/registry.rs:9-30]()

### Model Kinds and Validation

Models are categorized by capability and validated before download:

```mermaid
graph LR
    ModelKind["ModelKind enum"]
    Embedding["Embedding<br/>No template required"]
    Completion["Completion<br/>Requires prompt_template"]
    Chat["Chat<br/>Requires chat_template"]
    
    ValidateFunc["validate_model_kind()<br/>ModelKind × ModelInfo → Result"]
    
    ModelKind --> Embedding
    ModelKind --> Completion
    ModelKind --> Chat
    
    Completion -->|"validates"| ValidateFunc
    Chat -->|"validates"| ValidateFunc
    Embedding -->|"validates"| ValidateFunc
    
    style ModelKind fill:#f9f9f9
    style ValidateFunc fill:#f9f9f9
```

The `validate_model_kind()` function ensures completion models have a `prompt_template` and chat models have a `chat_template`. Embedding models require no templates.

**Sources:** [crates/tabby-download/src/lib.rs:190-240]()

---

## Download Sources and URL Resolution

Tabby supports multiple download sources with automatic failover and configurable mirrors to ensure availability across different regions.

### Download Source Priority

```mermaid
graph TB
    subgraph "Configuration"
        DownloadHost["TABBY_DOWNLOAD_HOST<br/>default: huggingface.co"]
        MirrorHost["TABBY_HUGGINGFACE_HOST_OVERRIDE<br/>optional mirror"]
    end
    
    subgraph "URL Sources"
        HF["HuggingFace<br/>huggingface.co<br/>Primary"]
        MS["ModelScope<br/>modelscope.co<br/>China Mirror"]
        Custom["Custom Mirror<br/>via override"]
    end
    
    subgraph "Resolution Logic"
        FilterFunc["filter_download_address()<br/>ModelInfo → Vec&lt;(Option&lt;String&gt;, String)&gt;"]
        GetHost["get_download_host()"]
        GetMirror["get_huggingface_mirror_host()"]
    end
    
    FilterFunc -->|"uses"| GetHost
    FilterFunc -->|"uses"| GetMirror
    GetHost -->|"reads"| DownloadHost
    GetMirror -->|"reads"| MirrorHost
    
    FilterFunc -->|"selects from"| HF
    FilterFunc -->|"selects from"| MS
    FilterFunc -->|"applies override to"| Custom
    
    style FilterFunc fill:#f9f9f9
```

**Sources:** [crates/tabby-download/src/lib.rs:13-62]()

### Environment Variables

| Variable | Default | Purpose |
|----------|---------|---------|
| `TABBY_DOWNLOAD_HOST` | `huggingface.co` | Primary download source selection |
| `TABBY_HUGGINGFACE_HOST_OVERRIDE` | None | Replace `huggingface.co` in URLs with custom mirror |

The `filter_download_address()` function processes model URLs in this order:
1. If `ModelInfo.urls` exists and contains `TABBY_DOWNLOAD_HOST`, use it
2. Otherwise, search `partition_urls` for matching host
3. Apply `TABBY_HUGGINGFACE_HOST_OVERRIDE` to replace domain if set
4. Return list of `(url, sha256)` tuples for each partition

**Sources:** [crates/tabby-download/src/lib.rs:21-62]()

---

## Download Process

The download system implements robust error handling with integrity verification and retry logic.

### Download Pipeline

```mermaid
sequenceDiagram
    participant CLI as "download_model()"
    participant Impl as "download_model_impl()"
    participant Check as "Integrity Check"
    participant Retry as "Retry Logic"
    participant HTTP as "HTTPSHandler::get()"
    participant Hash as "HashChecker::check()"
    
    CLI->>Impl: "model_id, prefer_local"
    Impl->>Check: "Check local files exist"
    
    alt "Files exist"
        Check->>Hash: "Verify SHA256"
        alt "Checksum valid"
            Hash-->>CLI: "Return Ok"
        else "Checksum invalid"
            Hash->>Impl: "Re-download needed"
        end
    end
    
    Impl->>Impl: "remove_dir_all(model_dir)"
    Impl->>Impl: "create_dir_all(store_dir)"
    
    loop "For each partition"
        Impl->>Retry: "ExponentialBackoff strategy"
        Retry->>HTTP: "url, filename, sha256"
        HTTP->>HTTP: "Download to .tmp file"
        HTTP->>Hash: "Validate SHA256"
        HTTP->>HTTP: "Rename .tmp → final"
        HTTP-->>Impl: "Partition complete"
    end
    
    Impl->>Impl: "save_model_info()"
    Impl-->>CLI: "Download complete"
```

**Sources:** [crates/tabby-download/src/lib.rs:70-188]()

### Integrity Verification and Retry

The download process includes multiple safety mechanisms:

**SHA256 Verification:**
- Pre-download check: Validates existing local files [crates/tabby-download/src/lib.rs:99-113]()
- Post-download validation: Performed by `HTTPSHandler::get()` [crates/tabby-download/src/lib.rs:174]()
- Per-partition checksums for multi-part models

**Retry Strategy:**
```rust
// Exponential backoff with jitter, 2 retries
let strategy = ExponentialBackoff::from_millis(100).map(jitter).take(2);
```

Each partition download is wrapped in retry logic to handle transient network failures.

**Sources:** [crates/tabby-download/src/lib.rs:147-159](), [crates/tabby-download/src/lib.rs:164-188]()

### Multi-Part Model Handling

Large models are split into partitions with a standardized naming convention:

```mermaid
graph TB
    subgraph "Partition Naming Convention"
        PartMacro["partitioned_file_name! macro"]
        Format["Format: model-{index:05}-of-{total:05}.gguf"]
    end
    
    subgraph "Example: 3-Part Model"
        Part1["model-00001-of-00003.gguf<br/>Entrypoint"]
        Part2["model-00002-of-00003.gguf"]
        Part3["model-00003-of-00003.gguf"]
    end
    
    subgraph "Registry Data"
        PartitionUrls["partition_urls: Vec&lt;PartitionModelUrl&gt;<br/>Index 0 = Entrypoint<br/>Each has urls + sha256"]
    end
    
    PartMacro -->|"generates"| Format
    Format -->|"creates"| Part1
    Format -->|"creates"| Part2
    Format -->|"creates"| Part3
    
    PartitionUrls -->|"defines download for"| Part1
    PartitionUrls -->|"defines download for"| Part2
    PartitionUrls -->|"defines download for"| Part3
    
    style PartMacro fill:#f9f9f9
    style PartitionUrls fill:#f9f9f9
```

The `partitioned_file_name!` macro generates filenames with zero-padded indices. The first partition (index 0) serves as the entrypoint that llama.cpp loads.

**Sources:** [crates/tabby-download/src/lib.rs:64-68](), [crates/tabby-download/src/lib.rs:141-159](), [crates/tabby-common/src/registry.rs:32-36]()

---

## Local Storage Structure

Models are stored in a hierarchical directory structure under the Tabby data directory with specific naming conventions.

### Directory Hierarchy

```mermaid
graph TB
    subgraph "Storage Root"
        Root["~/.tabby/models/"]
    end
    
    subgraph "Registry Level"
        TabbyML["TabbyML/<br/>models.json"]
        Custom["CustomRegistry/<br/>models.json"]
    end
    
    subgraph "Model Directory - get_model_dir()"
        ModelDir["StarCoder-1B/<br/>tabby.json"]
    end
    
    subgraph "Store Directory - get_model_store_dir()"
        StoreDir["StarCoder-1B/ggml/"]
        Partition1["model-00001-of-00003.gguf"]
        Partition2["model-00002-of-00003.gguf"]
        Partition3["model-00003-of-00003.gguf"]
    end
    
    Root --> TabbyML
    Root --> Custom
    TabbyML --> ModelDir
    ModelDir --> StoreDir
    StoreDir --> Partition1
    StoreDir --> Partition2
    StoreDir --> Partition3
    
    style Root fill:#f9f9f9
    style StoreDir fill:#f9f9f9
```

**Path Resolution Functions:**

| Function | Path Pattern | Example |
|----------|--------------|---------|
| `models_dir()` | `~/.tabby/models/` | Base directory |
| `get_model_dir(name)` | `{root}/{registry}/{name}/` | `~/.tabby/models/TabbyML/StarCoder-1B/` |
| `get_model_store_dir(name)` | `{root}/{registry}/{name}/ggml/` | `~/.tabby/models/TabbyML/StarCoder-1B/ggml/` |
| `get_model_entry_path(name)` | First file matching `model-00001-of-*` | `~/.tabby/models/TabbyML/StarCoder-1B/ggml/model-00001-of-00003.gguf` |

**Sources:** [crates/tabby-common/src/registry.rs:108-133]()

### Model Metadata Files

Each model directory contains a `tabby.json` file with cached metadata:

```
~/.tabby/models/TabbyML/StarCoder-1B/
├── tabby.json           # Cached ModelInfo
└── ggml/
    └── model-00001-of-00001.gguf
```

The `save_model_info()` function writes the `ModelInfo` struct to `tabby.json` after successful download.

**Sources:** [crates/tabby-common/src/registry.rs:165-170]()

### Legacy Model Migration

The system automatically migrates models from the legacy path structure:

```mermaid
graph LR
    subgraph "Legacy Path"
        OldPath["model_dir/ggml/model.gguf<br/>LEGACY_GGML_MODEL_PATH"]
    end
    
    subgraph "Migration Function"
        Migrate["migrate_legacy_model_path()"]
        Check["Check if old path exists"]
        Rename["Rename to new path"]
    end
    
    subgraph "New Path"
        NewPath["model_dir/ggml/<br/>model-00001-of-00001.gguf"]
    end
    
    OldPath -->|"detected by"| Check
    Check -->|"triggers"| Migrate
    Migrate -->|"executes"| Rename
    Rename -->|"creates"| NewPath
    
    style Migrate fill:#f9f9f9
```

The constant `LEGACY_GGML_MODEL_PATH` defines the old path pattern `ggml/model.gguf`. During download initialization, `migrate_legacy_model_path()` checks for this path and renames it to the new partition format.

**Sources:** [crates/tabby-common/src/registry.rs:84-88](), [crates/tabby-common/src/registry.rs:135-163]()

---

## CLI Interface

The `tabby download` command provides the user-facing interface for model downloads.

### Command Structure

```mermaid
graph TB
    subgraph "CLI Entry Point"
        Main["main(DownloadArgs)"]
        Args["DownloadArgs<br/>--model: String<br/>--prefer-local-file: bool"]
    end
    
    subgraph "Core Function"
        Download["download_model()<br/>model_id, prefer_local, kind"]
        ParseId["parse_model_id()<br/>model_id → (registry, name)"]
        Registry["ModelRegistry::new(registry)"]
        Validate["validate_model_kind()"]
        Impl["download_model_impl()"]
    end
    
    Main -->|"receives"| Args
    Main -->|"calls"| Download
    Download -->|"parses"| ParseId
    Download -->|"creates"| Registry
    Download -->|"optional"| Validate
    Download -->|"delegates to"| Impl
    
    style Download fill:#f9f9f9
    style ParseId fill:#f9f9f9
```

**Sources:** [crates/tabby/src/download.rs:5-19](), [crates/tabby-download/src/lib.rs:196-214]()

### Model ID Parsing

The `parse_model_id()` function supports two formats:

| Input Format | Registry | Model Name | Example |
|--------------|----------|------------|---------|
| Single component | `"TabbyML"` (default) | Component | `"StarCoder-1B"` → `("TabbyML", "StarCoder-1B")` |
| Two components | First component | Second component | `"CustomOrg/MyModel"` → `("CustomOrg", "MyModel")` |

This allows omitting the `TabbyML/` prefix for official models while supporting custom registries.

**Sources:** [crates/tabby-common/src/registry.rs:183-192]()

### Usage Examples

```bash
# Download official model (TabbyML registry implied)
tabby download --model StarCoder-1B

# Download with local file preference (skip remote check)
tabby download --model StarCoder-1B --prefer-local-file

# Download from custom registry
tabby download --model CustomOrg/CustomModel

# Use China mirror
TABBY_DOWNLOAD_HOST=modelscope.co tabby download --model StarCoder-1B

# Use custom HuggingFace mirror
TABBY_HUGGINGFACE_HOST_OVERRIDE=hf-mirror.com tabby download --model StarCoder-1B
```

**Sources:** [crates/tabby/src/download.rs:5-19](), [crates/tabby-download/src/lib.rs:13-19]()

---

## Integration with Inference Layer

After download, models are loaded by the inference layer:

1. **Model Resolution:** The server configuration specifies model IDs (e.g., `--model StarCoder-1B`)
2. **Path Lookup:** `get_model_entry_path()` finds the first partition file
3. **Loading:** llama.cpp or HTTP bindings load the model from the resolved path

For details on model loading and inference, see [AI Model Integration and Inference](#3.4).

**Sources:** [crates/tabby-common/src/registry.rs:120-133]()

---

# Page: Server Architecture

# Server Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [crates/http-api-bindings/src/lib.rs](crates/http-api-bindings/src/lib.rs)
- [crates/tabby-inference/src/decoding.rs](crates/tabby-inference/src/decoding.rs)
- [crates/tabby-inference/src/lib.rs](crates/tabby-inference/src/lib.rs)

</details>



The Tabby server is the core HTTP service that orchestrates AI-powered code completion and chat functionality. Built on the Axum web framework in Rust, it serves as the central interface between IDE clients, web applications, and underlying AI inference engines. The server architecture consists of distinct layers: HTTP routing, service orchestration, AI inference abstraction, and data access.

This page provides an architectural overview of the server components and their interactions. For detailed endpoint specifications, see [Server Implementation and HTTP APIs](3.1). For completion pipeline details, see [Code Completion Service](3.2). For chat functionality, see [Chat Completion Service](3.3). For AI model integration, see [AI Model Integration and Inference](3.4). For enterprise-specific features, see [Enterprise Edition](4).

## System Architecture

The server follows a layered architecture with clear separation between HTTP handling, business logic, AI inference abstraction, and data access. The entry point `serve::main()` in [crates/tabby/src/serve.rs]() coordinates initialization, model loading, and HTTP server setup.

### Layered Architecture

```mermaid
graph TB
    subgraph "HTTP Layer"
        ServeMain["serve::main()"]
        ApiRouter["api_router()"]
        AxumRouter["axum::Router"]
        RouteCompletions["routes::completions"]
        RouteChat["routes::chat_completions"]
        RouteEvents["routes::events"]
    end
    
    subgraph "Service Layer"
        CompletionService["CompletionService"]
        ChatState["ChatState"]
        CodeSearchService["CodeSearchService"]
        EventLogger["EventLogger"]
        HealthState["HealthState"]
    end
    
    subgraph "AI Abstraction Layer"
        CodeGeneration["CodeGeneration trait"]
        ChatCompletionStream["ChatCompletionStream trait"]
        Embedding["Embedding trait"]
    end
    
    subgraph "Inference Implementations"
        LlamaCppEngine["llama_cpp_bindings"]
        HttpEngine["http_api_bindings"]
    end
    
    subgraph "Data Layer"
        IndexReaderProvider["IndexReaderProvider"]
        TantivyReader["tantivy::IndexReader"]
        Config["Config"]
    end
    
    ServeMain --> ApiRouter
    ApiRouter --> AxumRouter
    AxumRouter --> RouteCompletions
    AxumRouter --> RouteChat
    AxumRouter --> RouteEvents
    
    RouteCompletions --> CompletionService
    RouteChat --> ChatState
    RouteEvents --> EventLogger
    
    CompletionService --> CodeGeneration
    CompletionService --> CodeSearchService
    ChatState --> ChatCompletionStream
    CodeSearchService --> Embedding
    CodeSearchService --> IndexReaderProvider
    
    CodeGeneration --> LlamaCppEngine
    CodeGeneration --> HttpEngine
    ChatCompletionStream --> LlamaCppEngine
    ChatCompletionStream --> HttpEngine
    Embedding --> LlamaCppEngine
    Embedding --> HttpEngine
    
    IndexReaderProvider --> TantivyReader
```

**Core architectural layers:**

- **HTTP Layer**: Axum-based routing in `api_router()` dispatches requests to specialized route handlers (`routes::completions`, `routes::chat_completions`, `routes::events`)
- **Service Layer**: Business logic encapsulated in service types (`CompletionService`, `ChatState`, `CodeSearchService`) that coordinate multiple concerns
- **AI Abstraction Layer**: Trait-based interfaces (`CodeGeneration`, `ChatCompletionStream`, `Embedding`) defined in `tabby-inference` crate
- **Inference Implementations**: Concrete implementations in `llama-cpp-bindings` (local inference) and `http-api-bindings` (OpenAI/Azure/Ollama)
- **Data Layer**: Search indexing via `tantivy::IndexReader` and configuration via `Config` structs

Sources: [crates/tabby/src/serve.rs:117-218](), [crates/tabby-inference/src/lib.rs:1-70](), [crates/http-api-bindings/src/lib.rs:1-25]()

## HTTP API Structure

The server exposes OpenAPI-documented REST endpoints organized by version. The `api_router()` function in `serve.rs` configures Axum routes with dependency injection via state management. See [Server Implementation and HTTP APIs](3.1) for detailed endpoint specifications.

### API Endpoint Categories

| Endpoint | Method | Purpose | Handler Location |
|----------|--------|---------|------------------|
| `/v1/completions` | POST | Code completion requests | `routes::completions` |
| `/v1/chat/completions` | POST | Chat streaming responses | `routes::chat_completions` |
| `/v1/events` | POST | Telemetry event logging | `routes::events` |
| `/v1/health` | GET/POST | Health status checks | `routes::health` |
| `/v1beta/models` | GET | Model metadata | `routes::models` |
| `/v1beta/server_setting` | GET | Server settings | `routes::server_setting` |

### Client Communication Patterns

```mermaid
graph TB
    subgraph "IDE Clients"
        VSCode["vscode-tabby"]
        IntelliJ["IntelliJ Plugin"]
        Vim["Vim Plugin"]
    end
    
    subgraph "Agent Layer"
        TabbyAgent["tabby-agent<br/>(LSP Server)"]
    end
    
    subgraph "Web Clients"
        WebUI["Web UI<br/>(Next.js)"]
    end
    
    subgraph "Server Endpoints"
        V1Completions["/v1/completions"]
        V1Chat["/v1/chat/completions"]
        V1Events["/v1/events"]
        V1Health["/v1/health"]
    end
    
    subgraph "Route Handlers"
        HandlerCompletions["routes::completions::completions()"]
        HandlerChat["routes::chat::chat_completions()"]
        HandlerEvents["routes::events::log_event()"]
        HandlerHealth["routes::health::health()"]
    end
    
    VSCode --> TabbyAgent
    IntelliJ --> TabbyAgent
    Vim --> TabbyAgent
    
    TabbyAgent --> V1Completions
    TabbyAgent --> V1Events
    WebUI --> V1Chat
    WebUI --> V1Events
    
    V1Completions --> HandlerCompletions
    V1Chat --> HandlerChat
    V1Events --> HandlerEvents
    V1Health --> HandlerHealth
```

**Communication patterns:**

- **IDE Extensions**: Communicate through `tabby-agent` LSP server, which forwards completion and event requests to the server
- **Web Clients**: Direct HTTP calls to chat and event endpoints
- **Route Handlers**: Axum handlers extract state dependencies and delegate to service layer

Sources: [crates/tabby/src/serve.rs:254-336](), [crates/tabby/src/routes/chat.rs:19-36]()

## Service Organization

The server orchestrates specialized services through dependency injection. Each service encapsulates a domain of functionality with well-defined interfaces. Services are instantiated in `serve::main()` and injected into Axum handlers via `State` extractors.

### Service Dependency Graph

```mermaid
graph TB
    subgraph "Primary Services"
        CompletionService["CompletionService"]
        ChatState["ChatState"]
        CodeSearchService["CodeSearchService"]
    end
    
    subgraph "Helper Services"
        PromptBuilder["completion_prompt::PromptBuilder"]
        NextEditPromptBuilder["next_edit_prompt::NextEditPromptBuilder"]
        EventLogger["EventLogger"]
        HealthState["HealthState"]
    end
    
    subgraph "Data Access"
        IndexReaderProvider["IndexReaderProvider"]
        TantivyReader["tantivy::IndexReader"]
    end
    
    subgraph "AI Traits"
        CodeGeneration["CodeGeneration trait"]
        ChatCompletionStream["ChatCompletionStream trait"]
        Embedding["Embedding trait"]
    end
    
    CompletionService --> PromptBuilder
    CompletionService --> NextEditPromptBuilder
    CompletionService --> CodeGeneration
    CompletionService --> CodeSearchService
    CompletionService --> EventLogger
    
    ChatState --> ChatCompletionStream
    ChatState --> EventLogger
    
    CodeSearchService --> Embedding
    CodeSearchService --> IndexReaderProvider
    
    PromptBuilder --> CodeSearchService
    IndexReaderProvider --> TantivyReader
```

**Service responsibilities:**

| Service | Purpose | Key Methods |
|---------|---------|-------------|
| `CompletionService` | Code completion with RAG pipeline | `generate()`, `generate_next_edit()` |
| `ChatState` | Chat conversation management | `chat_completion()` |
| `CodeSearchService` | Semantic and keyword code search | `search_in_language()`, `search()` |
| `PromptBuilder` | Snippet collection and prompt assembly | `collect()`, `build()` |
| `EventLogger` | Telemetry event persistence | `log()`, `write()` |
| `IndexReaderProvider` | Tantivy index access | `reader()` |

### Service Initialization Flow

```mermaid
graph LR
    ServeMain["serve::main()"] --> LoadModel["load_model()"]
    ServeMain --> CreateEmbedding["embedding::create()"]
    ServeMain --> CreateIndexProvider["IndexReaderProvider::default()"]
    
    CreateEmbedding --> CreateCodeSearch["create_code_search()"]
    CreateIndexProvider --> CreateCodeSearch
    
    CreateCodeSearch --> CreateCompletion["create_completion_service_and_chat()"]
    LoadModel --> CreateCompletion
    
    CreateCompletion --> CompletionService["CompletionService::new()"]
    CreateCompletion --> ChatState["ChatState"]
    
    CreateCompletion --> BuildRouter["api_router()"]
    BuildRouter --> AxumRouter["axum::Router::new()"]
```

**Initialization sequence:**

1. **Model Loading**: `load_model()` downloads models if needed and creates inference engines
2. **Embedding Creation**: `embedding::create()` instantiates embedding service from model config
3. **Code Search Setup**: `create_code_search()` combines embedding service with Tantivy index
4. **Service Assembly**: `create_completion_service_and_chat()` wires up completion and chat services
5. **Router Configuration**: `api_router()` configures Axum routes with service dependencies

Sources: [crates/tabby/src/serve.rs:132-170](), [crates/tabby/src/services/completion.rs:538-565](), [crates/tabby/src/services/code.rs:275-294]()

## Request Processing Flow

Requests flow through HTTP routing, service orchestration, and AI inference layers. The completion and chat endpoints follow distinct processing pipelines optimized for their respective use cases. See [Code Completion Service](3.2) for RAG pipeline details and [Chat Completion Service](3.3) for conversation handling.

### Completion Request Flow

```mermaid
sequenceDiagram
    participant Client as "IDE Client"
    participant Route as "routes::completions"
    participant Service as "CompletionService"
    participant Builder as "PromptBuilder"
    participant Search as "CodeSearchService"
    participant Engine as "CodeGeneration"
    
    Client->>Route: POST /v1/completions
    Route->>Service: generate(request)
    
    Service->>Builder: collect(language, segments)
    Builder->>Search: search_in_language(query)
    Search-->>Builder: snippets
    Builder-->>Service: collected snippets
    
    Service->>Builder: build(segments, snippets)
    Builder-->>Service: final_prompt
    
    Service->>Engine: generate(prompt, options)
    Engine-->>Service: generated_text
    Service-->>Route: CompletionResponse
    Route-->>Client: JSON response
```

### Chat Request Flow

```mermaid
sequenceDiagram
    participant Client as "Web UI"
    participant Route as "routes::chat_completions"
    participant State as "ChatState"
    participant Stream as "ChatCompletionStream"
    
    Client->>Route: POST /v1/chat/completions
    Route->>State: chat_completion(request)
    State->>Stream: chat_stream(messages, options)
    
    loop Streaming Response
        Stream-->>State: token chunk
        State-->>Route: SSE event
        Route-->>Client: stream chunk
    end
    
    Stream-->>State: [DONE]
    State-->>Route: completion
    Route-->>Client: stream close
```

**Processing characteristics:**

- **Completion Pipeline**: Synchronous RAG with snippet collection, prompt building, and single inference call
- **Chat Pipeline**: Streaming responses with Server-Sent Events (SSE) for real-time token delivery
- **Error Handling**: Errors propagate through Axum's error handling with appropriate HTTP status codes
- **State Management**: Services injected via `State<Arc<T>>` extractors, shared across concurrent requests

Sources: [crates/tabby/src/services/completion.rs:358-439](), [crates/tabby/src/routes/chat.rs:43-86]()

## Server Initialization

The `serve::main()` function orchestrates server startup through configuration merging, model loading, service initialization, and HTTP server launch. See [Configuration System](2.2) for details on configuration structure and [Model Management and Download](2.3) for model loading mechanics.

### Startup Sequence

```mermaid
graph TD
    Start["serve::main(config, args)"] --> MergeArgs["merge_args(config, args)"]
    MergeArgs --> LoadModels["load_model(config)"]
    LoadModels --> CreateEmbedding["embedding::create()"]
    
    CreateEmbedding --> CheckEE{"#[cfg(feature='ee')]"}
    CheckEE -->|Yes| InitWebserver["tabby_webserver::Webserver::new()"]
    CheckEE -->|No| CreateLogger["create_event_logger()"]
    
    InitWebserver --> WSLogger["ws.logger()"]
    CreateLogger --> CreateIndexProvider["IndexReaderProvider::default()"]
    WSLogger --> CreateIndexProvider
    
    CreateIndexProvider --> CreateDocSearch["structured_doc::create()"]
    CreateDocSearch --> CreateCodeSearch["create_code_search()"]
    CreateCodeSearch --> CreateCompletion["create_completion_service_and_chat()"]
    
    CreateCompletion --> BuildRouter["api_router()"]
    BuildRouter --> SwaggerUI["SwaggerUi::new()"]
    
    SwaggerUI --> CheckAttach{"Enterprise?"}
    CheckAttach -->|Yes| AttachEE["ws.attach(api, ui)"]
    CheckAttach -->|No| StartHeartbeat["start_heartbeat()"]
    AttachEE --> StartHeartbeat
    
    StartHeartbeat --> RunApp["run_app(api, ui, host, port)"]
```

### Configuration Parameters

The `ServeArgs` struct defines CLI parameters that override `Config` file settings:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | `Option<String>` | None | Completion model ID |
| `chat_model` | `Option<String>` | None | Chat model ID |
| `host` | `IpAddr` | 0.0.0.0 | Bind address |
| `port` | `u16` | 8080 | HTTP port |
| `device` | `Device` | CPU | Inference device (CPU/CUDA/ROCm/Metal) |
| `chat_device` | `Option<Device>` | None | Chat-specific device |
| `parallelism` | `u8` | 1 | Concurrent inference requests |
| `no_webserver` | `bool` | false | Disable enterprise features |

**Configuration precedence:**

1. CLI arguments (highest priority)
2. `~/.tabby/config.toml` file
3. Default values (lowest priority)

The `merge_args()` function applies CLI overrides using `to_local_config()` to convert string model IDs into structured `LocalModelConfig` objects.

Sources: [crates/tabby/src/serve.rs:83-115](), [crates/tabby/src/serve.rs:117-218]()

## Enterprise Integration

When enterprise features are enabled, the API Server integrates with the enterprise webserver through the attachment mechanism:

```mermaid
graph LR
    subgraph "Community Features"
        CommunityAPI["API Router"]
        CommunityUI["Swagger UI"]
    end
    
    subgraph "Enterprise Layer"
        EnterpriseWS["tabby_webserver::Webserver"]
        GraphQLAPI["GraphQL API"]
        DatabaseLayer["SQLite Database"]
        AuthSystem["Authentication"]
    end
    
    subgraph "Attached Services"
        CodeSearchSvc["CodeSearch"]
        ChatSvc["ChatCompletionStream"]
        DocSearch["DocumentSearch"]
    end
    
    CommunityAPI --> EnterpriseWS
    CommunityUI --> EnterpriseWS
    EnterpriseWS --> GraphQLAPI
    EnterpriseWS --> DatabaseLayer
    EnterpriseWS --> AuthSystem
    
    EnterpriseWS --> CodeSearchSvc
    EnterpriseWS --> ChatSvc
    EnterpriseWS --> DocSearch
```

Sources: [crates/tabby/src/serve.rs:127-141](), [crates/tabby/src/serve.rs:194-210]()

---

# Page: Server Implementation and HTTP APIs

# Server Implementation and HTTP APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [crates/http-api-bindings/src/lib.rs](crates/http-api-bindings/src/lib.rs)
- [crates/tabby-inference/src/decoding.rs](crates/tabby-inference/src/decoding.rs)
- [crates/tabby-inference/src/lib.rs](crates/tabby-inference/src/lib.rs)

</details>



This document explains the core server implementation in Tabby, covering the startup process, service orchestration, HTTP routing architecture, and API endpoint specifications. The implementation is centered around the `tabby serve` command which initializes all services and starts the HTTP server with REST and streaming endpoints.

For specific API endpoint behavior and integration patterns, see [Code Completion and Chat APIs](3.2). For AI model integration details, see [AI Model Integration and Inference](3.3). For enterprise-specific backend features, see [Enterprise Backend](4).

## Server Startup and Command Line Interface

The Tabby server implementation is centered around the `serve` command defined by the `ServeArgs` struct. The main entry point is the `main` function which orchestrates service initialization and server startup.

### Command Line Arguments

The server accepts several configuration parameters through `ServeArgs`:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | `Option<String>` | None | Model ID for `/v1/completions` endpoint |
| `chat_model` | `Option<String>` | None | Model ID for `/v1/chat/completions` endpoint |
| `host` | `IpAddr` | `0.0.0.0` | Server host address |
| `port` | `u16` | `8080` | Server port |
| `device` | `Device` | `Device::Cpu` | Device for model inference |
| `chat_device` | `Option<Device>` | None | Separate device for chat model |
| `parallelism` | `u8` | `1` | Model serving parallelism |
| `no_webserver` | `bool` | `false` | Disable enterprise webserver (EE only) |

### Server Startup Flow

```mermaid
graph TD
    main["main(config, args)"] --> merge_args["merge_args(config, args)"]
    merge_args --> load_model["load_model(config)"]
    load_model --> try_run_spinner["try_run_spinner()"]
    try_run_spinner --> embedding_create["embedding::create(config.model.embedding)"]
    embedding_create --> webserver_check{"args.no_webserver?"}
    webserver_check -->|false| webserver_new["tabby_webserver::Webserver::new()"]
    webserver_check -->|true| skip_webserver["ws = None"]
    webserver_new --> create_event_logger["create_event_logger()"]
    skip_webserver --> create_event_logger
    create_event_logger --> index_reader_provider["IndexReaderProvider::default()"]
    index_reader_provider --> structured_doc_create["services::structured_doc::create()"]
    structured_doc_create --> create_code_search["create_code_search()"]
    create_code_search --> create_completion_service["create_completion_service_and_chat()"]
    create_completion_service --> chat_state["ChatState { chat_completion, logger }"]
    chat_state --> api_router["api_router()"]
    api_router --> ws_attach{"ws.attach()?"}
    ws_attach -->|some| attach_services["Attach enterprise services"]
    ws_attach -->|none| skip_attach["Use standard router"]
    attach_services --> start_heartbeat["start_heartbeat()"]
    skip_attach --> start_heartbeat
    start_heartbeat --> run_app["run_app(api, ui, host, port)"]
```

The initialization sequence follows these key steps:

1. **Configuration Merging**: `merge_args()` combines CLI arguments with config file settings
2. **Model Loading**: `load_model()` downloads required models if missing  
3. **Service Initialization**: Core services created in dependency order
4. **Router Assembly**: `api_router()` builds HTTP routes based on available services
5. **Enterprise Integration**: Enterprise features attached if webserver enabled
6. **Server Launch**: `run_app()` starts the HTTP server

Sources: [crates/tabby/src/serve.rs:83-115](), [crates/tabby/src/serve.rs:117-218]()

## Service Architecture and Dependencies

The server orchestrates multiple services that provide code completion, chat, and search functionality through a layered architecture.

### Service Dependency Graph

```mermaid
graph TB
    config_model_embedding["config.model.embedding"] --> embedding_create["embedding::create()"]
    embedding_create --> embedding["Arc<dyn Embedding>"]
    
    embedding --> IndexReaderProvider["IndexReaderProvider::default()"]
    IndexReaderProvider --> index_reader_provider["Arc<IndexReaderProvider>"]
    
    embedding --> structured_doc_create["services::structured_doc::create()"]
    index_reader_provider --> structured_doc_create
    structured_doc_create --> docsearch["Arc<StructuredDocService>"]
    
    embedding --> create_code_search["create_code_search()"]
    index_reader_provider --> create_code_search
    create_code_search --> code["Arc<dyn CodeSearch>"]
    
    config_completion["config.completion"] --> create_completion_service_and_chat["create_completion_service_and_chat()"]
    code --> create_completion_service_and_chat
    logger["Arc<dyn EventLogger>"] --> create_completion_service_and_chat
    model_completion["model.completion"] --> create_completion_service_and_chat
    model_chat["model.chat"] --> create_completion_service_and_chat
    
    create_completion_service_and_chat --> completion["Option<CompletionService>"]
    create_completion_service_and_chat --> completion_stream["Option<Arc<dyn CompletionStream>>"]
    create_completion_service_and_chat --> chat["Option<Arc<dyn ChatCompletionStream>>"]
    
    chat --> chat_state_creation["ChatState { chat_completion, logger }"]
    logger --> chat_state_creation
    chat_state_creation --> chat_state["Option<Arc<ChatState>>"]
    
    completion --> api_router["api_router()"]
    chat_state --> api_router
    health_state["Arc<HealthState>"] --> api_router
```

### Core Service Implementations

The server creates these key services in initialization order:

#### Embedding Service
- **Purpose**: Provides vector embeddings for semantic search
- **Implementation**: `embedding::create(&config.model.embedding)`
- **Type**: `Arc<dyn Embedding>`

#### Index Reader Provider  
- **Purpose**: Manages access to Tantivy search indices
- **Implementation**: `IndexReaderProvider::default()`
- **Type**: `Arc<IndexReaderProvider>`

#### Code Search Service
- **Purpose**: Implements hybrid BM25 + embedding search for code
- **Implementation**: `create_code_search(embedding, index_reader_provider)`
- **Type**: `Arc<dyn CodeSearch>` 
- **Algorithm**: Combines BM25 and embedding search with reciprocal rank fusion

#### Completion Service
- **Purpose**: Handles code completion with retrieval-augmented generation
- **Implementation**: `CompletionService::new()` via `create_completion_service_and_chat()`
- **Features**: RAG, prompt templating, snippet collection
- **Type**: `Option<CompletionService>`

#### Chat State
- **Purpose**: Wraps chat completion service with event logging
- **Implementation**: `ChatState { chat_completion, logger }`
- **Type**: `Option<Arc<ChatState>>`

#### Health State
- **Purpose**: Tracks service availability and device configuration
- **Implementation**: `HealthState::new(&config.model, &device, chat_device, webserver)`
- **Type**: `Arc<HealthState>`

Sources: [crates/tabby/src/serve.rs:132-176](), [crates/tabby/src/services/completion.rs:283-313](), [crates/tabby/src/services/code.rs:275-294]()

## HTTP Router Configuration 

The HTTP API uses Axum routers assembled conditionally based on service availability. The `api_router` function builds separate routers for different endpoint groups.

### Router Assembly Architecture

```mermaid
graph TB
    api_router["api_router(args, config, logger, code, completion_state, chat_state, webserver)"] --> routers_vec["Vec<Router>"]
    
    routers_vec --> core_router["Core Router"]
    routers_vec --> completion_router["Completion Router"]  
    routers_vec --> chat_router["Chat Router"]
    routers_vec --> setting_router["Setting Router"]
    
    core_router --> v1_events["POST /v1/events → routes::log_event"]
    core_router --> v1_health_get["GET /v1/health → routes::health"]
    core_router --> v1_health_post["POST /v1/health → routes::health"]
    core_router --> v1beta_models["GET /v1beta/models → routes::models"]
    
    completion_state_check{"completion_state.is_some()?"} --> completion_router
    completion_state_check -->|false| completion_not_impl["StatusCode::NOT_IMPLEMENTED"]
    completion_router --> v1_completions["POST /v1/completions → routes::completions"]
    completion_router --> timeout_layer["TimeoutLayer::new(completion_timeout)"]
    completion_router --> allowed_code_repo["Extension(AllowedCodeRepository)"]
    
    chat_state_check{"chat_state.is_some()?"} --> chat_router
    chat_state_check -->|false| chat_not_impl["StatusCode::NOT_IMPLEMENTED"]  
    chat_router --> v1_chat_completions["POST /v1/chat/completions → routes::chat_completions"]
    chat_router --> v1beta_chat_completions["POST /v1beta/chat/completions → routes::chat_completions"]
    
    ee_check{"#[cfg(feature = 'ee')] && args.no_webserver"} --> setting_router
    not_ee{"#[cfg(not(feature = 'ee'))]"} --> setting_router
    setting_router --> v1beta_server_setting["GET /v1beta/server_setting → routes::setting"]
    
    merge_routers["Router::merge() assembly"] --> final_router["Final Axum Router"]
```

### Route Definitions and State Management

The router configuration follows these patterns:

#### Core Routes (Always Available)
```rust
Router::new()
    .route("/v1/events", routing::post(routes::log_event).with_state(logger))
    .route("/v1/health", routing::post(routes::health).with_state(health_state))
    .route("/v1/health", routing::get(routes::health).with_state(health_state))
    .route("/v1beta/models", routing::get(routes::models))
    .with_state(Arc::new(config.into()))
```

#### Conditional Completion Routes
- **When `completion_state.is_some()`**: Creates completion router with timeout and repository filtering
- **When `completion_state.is_none()`**: Returns `StatusCode::NOT_IMPLEMENTED`
- **Middleware**: `TimeoutLayer` with `config.server.completion_timeout` and `AllowedCodeRepository` extension

#### Conditional Chat Routes  
- **When `chat_state.is_some()`**: Creates both `/v1/chat/completions` and `/v1beta/chat/completions` 
- **When `chat_state.is_none()`**: Returns `StatusCode::NOT_IMPLEMENTED` for both endpoints
- **Backward Compatibility**: `/v1beta` prefix maintained for legacy clients

#### Enterprise Setting Routes
- **Enterprise Build**: Only included when `args.no_webserver` is true
- **OSS Build**: Always included
- **Endpoint**: `GET /v1beta/server_setting` via `routes::setting`

### State Binding and Middleware

Each route group binds to specific state types:

| Route Group | State Type | Middleware |
|-------------|------------|------------|
| Events | `Arc<dyn EventLogger>` | None |
| Health | `Arc<HealthState>` | None |
| Models | `Arc<LocalConfig>` | None |
| Completions | `Arc<CompletionService>` | `TimeoutLayer`, `AllowedCodeRepository` |
| Chat | `Arc<ChatState>` | None |
| Settings | `Arc<LocalConfig>` | None |

## HTTP API Endpoints and Request/Response Formats

The Tabby server exposes several HTTP API endpoints with specific request/response schemas defined through the service layer.

### Core API Endpoints

```mermaid
graph LR
    client["HTTP Client"] --> v1_events["POST /v1/events"]
    client --> v1_health["GET|POST /v1/health"] 
    client --> v1beta_models["GET /v1beta/models"]
    client --> v1_completions["POST /v1/completions"]
    client --> v1_chat["POST /v1/chat/completions"]
    client --> v1beta_chat["POST /v1beta/chat/completions"]
    client --> v1beta_setting["GET /v1beta/server_setting"]
    
    v1_events --> log_event_handler["routes::log_event"]
    v1_health --> health_handler["routes::health"]
    v1beta_models --> models_handler["routes::models"]
    v1_completions --> completions_handler["routes::completions"]
    v1_chat --> chat_completions_handler["routes::chat_completions"]
    v1beta_chat --> chat_completions_handler
    v1beta_setting --> setting_handler["routes::setting"]
    
    log_event_handler --> EventLogger["Arc<dyn EventLogger>"]
    health_handler --> HealthState["Arc<HealthState>"]
    models_handler --> LocalConfig["Arc<LocalConfig>"]
    completions_handler --> CompletionService["Arc<CompletionService>"]
    chat_completions_handler --> ChatState["Arc<ChatState>"]
    setting_handler --> LocalConfig
```

### Code Completion API Schema

The `/v1/completions` endpoint uses `CompletionRequest` and `CompletionResponse` structures:

#### CompletionRequest Structure

| Field | Type | Description |
|-------|------|-------------|
| `language` | `Option<String>` | Language identifier (e.g., "python", "rust") |
| `segments` | `Option<Segments>` | Code context segments |
| `user` | `Option<String>` | User identifier for logging |
| `debug_options` | `Option<DebugOptions>` | Debug configuration |
| `temperature` | `Option<f32>` | Sampling temperature |
| `seed` | `Option<u64>` | Random seed |
| `mode` | `String` | Completion mode ("standard" or "next_edit_suggestion") |

#### Segments Structure

| Field | Type | Description |
|-------|------|-------------|
| `prefix` | `String` | Code before cursor |
| `suffix` | `Option<String>` | Code after cursor |
| `filepath` | `Option<String>` | Relative file path |
| `git_url` | `Option<String>` | Git repository URL |
| `declarations` | `Option<Vec<Declaration>>` | LSP-provided declarations |
| `relevant_snippets_from_changed_files` | `Option<Vec<Snippet>>` | Snippets from edited files |
| `relevant_snippets_from_recently_opened_files` | `Option<Vec<Snippet>>` | Snippets from opened files |
| `clipboard` | `Option<String>` | Clipboard content |
| `edit_history` | `Option<EditHistory>` | Edit history for next-edit mode |

#### CompletionResponse Structure

| Field | Type | Description |
|-------|------|-------------|
| `id` | `String` | Unique completion ID |
| `choices` | `Vec<Choice>` | Generated completion choices |
| `debug_data` | `Option<DebugData>` | Debug information |
| `mode` | `String` | Completion mode used |

### Chat Completion API Schema

The `/v1/chat/completions` endpoint accepts OpenAI-compatible `CreateChatCompletionRequest` and streams responses as Server-Sent Events.

#### Chat Request Flow

```mermaid
sequenceDiagram
    participant Client as "HTTP Client"
    participant Handler as "routes::chat_completions"
    participant ChatState as "Arc<ChatState>"
    participant ChatService as "Arc<dyn ChatCompletionStream>"
    participant EventLogger as "Arc<dyn EventLogger>"
    
    Client->>Handler: "POST /v1/chat/completions"
    Handler->>Handler: "Extract MaybeUser from headers"
    Handler->>ChatService: "chat_stream(request)"
    ChatService-->>Handler: "BoxStream<ChatCompletionStreamResponse>"
    
    loop "For each stream event"
        Handler->>Client: "Server-Sent Event"
    end
    
    Handler->>EventLogger: "log(user, Event::ChatCompletion {})"
    Handler-->>Client: "Streaming Complete"
```

### Health and Status Endpoints

#### Health State Structure

The `/v1/health` endpoint returns `HealthState` information:

| Field | Type | Description |
|-------|------|-------------|
| `model` | Model configuration | Current model settings |
| `device` | Device configuration | Inference device settings |
| `chat_device` | Optional device | Chat model device if separate |
| `webserver` | `Option<bool>` | Enterprise webserver status |

#### Models Endpoint

The `/v1beta/models` endpoint provides model registry information configured in the server.

Sources: [crates/tabby/src/services/completion.rs:33-272](), [crates/tabby/src/routes/chat.rs:38-86](), [crates/tabby/src/serve.rs:234-342]()

## OpenAPI Documentation and Swagger UI

The server provides automatic API documentation using `utoipa` with Swagger UI integration.

### API Documentation Structure

The `ApiDoc` struct defines the OpenAPI specification:

```rust
#[derive(OpenApi)]
#[openapi(
    info(title="Tabby Server", description="...", license(...)),
    servers((url = "/", description = "Server")),
    paths(
        routes::log_event,
        routes::completions,
        routes::chat_completions_utoipa, 
        routes::health,
        routes::setting,
    ),
    components(schemas(...)),
    modifiers(&SecurityAddon),
)]
struct ApiDoc;
```

### Schema Components

The API documentation includes these schema definitions:

| Schema | Purpose |
|--------|---------|
| `api::event::LogEventRequest` | Event logging request structure |
| `completion::CompletionRequest` | Code completion request |
| `completion::CompletionResponse` | Code completion response |
| `completion::Segments` | Code segments for completion context |
| `completion::Declaration` | LSP-provided code declarations |
| `completion::Choice` | Completion choice with text |
| `completion::Snippet` | Code snippet with score |
| `completion::DebugOptions` | Debugging configuration |
| `completion::DebugData` | Debug information in response |
| `completion::EditHistory` | Edit history for next-edit mode |
| `health::HealthState` | Server health status |
| `health::Version` | Server version information |
| `api::server_setting::ServerSetting` | Server configuration |

### Security and Swagger Integration

The server configures Bearer token authentication via `SecurityAddon`:

```rust
impl Modify for SecurityAddon {
    fn modify(&self, openapi: &mut utoipa::openapi::OpenApi) {
        components.add_security_scheme(
            "token",
            SecurityScheme::Http(HttpBuilder::new()
                .scheme(HttpAuthScheme::Bearer)
                .bearer_format("token")
                .build())
        )
    }
}
```

### Documentation Merging and UI

The documentation system supports enterprise integration:

1. **Base Documentation**: `ApiDoc::openapi()` provides core API specs
2. **Enterprise Merge**: `doc.merge(EEApiDoc::openapi())` when enterprise features enabled  
3. **Swagger UI**: Served at `/swagger-ui` with JSON spec at `/api-docs/openapi.json`
4. **Fallback Redirect**: Root path redirects to `/swagger-ui`

## Code Search Integration and RAG Implementation

The server integrates code search capabilities through `CodeSearchService` to enable retrieval-augmented generation (RAG) for completions.

### Code Search Architecture

```mermaid
graph TB
    CompletionRequest["CompletionRequest"] --> PromptBuilder["completion_prompt::PromptBuilder"]
    PromptBuilder --> collect_method["collect(language, segments, allowed_code_repository)"]
    
    collect_method --> extract_from_segments["extract_snippets_from_segments()"]
    collect_method --> code_search_check{"code search available?"}
    
    extract_from_segments --> declarations["segments.declarations"]
    extract_from_segments --> changed_files["segments.relevant_snippets_from_changed_files"]
    extract_from_segments --> opened_files["segments.relevant_snippets_from_recently_opened_files"]
    
    code_search_check -->|true| git_url_check{"segments.git_url present?"}
    git_url_check -->|true| allowed_repo_check["allowed_code_repository.closest_match()"]
    allowed_repo_check -->|found| collect_snippets["collect_snippets()"]
    
    collect_snippets --> CodeSearchQuery["CodeSearchQuery::new()"]
    CodeSearchQuery --> CodeSearchService["CodeSearchService.search_in_language()"]
    CodeSearchService --> embedding_search["Embedding-based search"]
    CodeSearchService --> bm25_search["BM25-based search"]
    
    embedding_search --> rrf_merge["Reciprocal Rank Fusion"]
    bm25_search --> rrf_merge
    rrf_merge --> CodeSearchResponse["CodeSearchResponse { hits }"]
    
    CodeSearchResponse --> build_prompt["build_prefix() with snippets"]
    build_prompt --> final_prompt["Enhanced completion prompt"]
```

### RAG Snippet Collection Process

The `PromptBuilder::collect` method implements a priority-based snippet collection strategy:

#### Snippet Priority Order
1. **LSP Declarations** (`segments.declarations`) - Highest priority, score 1.0
2. **Changed File Snippets** (`segments.relevant_snippets_from_changed_files`) - High priority, score 1.0  
3. **Recently Opened Files** (`segments.relevant_snippets_from_recently_opened_files`) - Medium priority, score 1.0
4. **Code Search Results** - Variable priority based on RRF score from search

#### Character Budget Management
- **Total Budget**: 768 characters for snippets in prompt
- **Code Search Threshold**: 256 characters minimum reserved for search results
- **Dynamic Allocation**: Remaining budget after segment snippets goes to search results

### Hybrid Search Implementation

The `CodeSearchService` implements hybrid search combining embedding and BM25 approaches:

#### Search Query Construction
```mermaid
graph LR
    content["query.content"] --> embedding["embedding.embed()"]
    content --> tokenize["tokenize_code()"]
    
    embedding --> embedding_tokens_query["index::embedding_tokens_query()"]
    tokenize --> body_query["code::body_query()"]
    
    embedding_tokens_query --> code_search_query1["code::code_search_query()"]
    body_query --> code_search_query2["code::code_search_query()"]
    
    code_search_query1 --> embedding_results["Embedding search results"]
    code_search_query2 --> bm25_results["BM25 search results"]
    
    embedding_results --> rrf_scoring["compute_rank_score()"]
    bm25_results --> rrf_scoring
    rrf_scoring --> merged_response["CodeSearchResponse"]
```

#### Reciprocal Rank Fusion (RRF) Scoring
- **Formula**: `1.0 / (RANK_CONSTANT + rank + 1)` where `RANK_CONSTANT = 60.0`
- **Combination**: RRF scores from embedding and BM25 searches are summed
- **Filtering**: Results filtered by minimum thresholds for embedding, BM25, and RRF scores
- **Deduplication**: Maximum 2 hits retained per file to avoid over-representation

Sources: [crates/tabby/src/services/completion/completion_prompt.rs:13-264](), [crates/tabby/src/services/code.rs:25-309](), [crates/tabby-common/src/api/code.rs:59-116]()

## OpenAPI Documentation and Swagger UI

The server provides automatic API documentation using `utoipa` with Swagger UI integration.

### API Documentation Structure

The `ApiDoc` struct defines the OpenAPI specification:

```rust
#[derive(OpenApi)]
#[openapi(
    info(title="Tabby Server", description="...", license(...)),
    servers((url = "/", description = "Server")),
    paths(
        routes::log_event,
        routes::completions,
        routes::chat_completions_utoipa, 
        routes::health,
        routes::setting,
    ),
    components(schemas(...)),
    modifiers(&SecurityAddon),
)]
struct ApiDoc;
```

### Schema Components

The API documentation includes these schema definitions:

| Schema | Purpose |
|--------|---------|
| `api::event::LogEventRequest` | Event logging request structure |
| `completion::CompletionRequest` | Code completion request |
| `completion::CompletionResponse` | Code completion response |
| `completion::Segments` | Code segments for completion context |
| `completion::Declaration` | LSP-provided code declarations |
| `completion::Choice` | Completion choice with text |
| `completion::Snippet` | Code snippet with score |
| `completion::DebugOptions` | Debugging configuration |
| `completion::DebugData` | Debug information in response |
| `completion::EditHistory` | Edit history for next-edit mode |
| `health::HealthState` | Server health status |
| `health::Version` | Server version information |
| `api::server_setting::ServerSetting` | Server configuration |

### Security and Swagger Integration

The server configures Bearer token authentication via `SecurityAddon`:

```rust
impl Modify for SecurityAddon {
    fn modify(&self, openapi: &mut utoipa::openapi::OpenApi) {
        components.add_security_scheme(
            "token",
            SecurityScheme::Http(HttpBuilder::new()
                .scheme(HttpAuthScheme::Bearer)
                .bearer_format("token")
                .build())
        )
    }
}
```

### Documentation Merging and UI

The documentation system supports enterprise integration:

1. **Base Documentation**: `ApiDoc::openapi()` provides core API specs
2. **Enterprise Merge**: `doc.merge(EEApiDoc::openapi())` when enterprise features enabled  
3. **Swagger UI**: Served at `/swagger-ui` with JSON spec at `/api-docs/openapi.json`
4. **Fallback Redirect**: Root path redirects to `/swagger-ui`

Sources: [crates/tabby/src/serve.rs:40-81](), [crates/tabby/src/serve.rs:187-192](), [crates/tabby/src/serve.rs:362-378]()

## Enterprise Integration

When the `ee` feature is enabled, the server conditionally integrates enterprise functionality through the `tabby_webserver` crate.

### Enterprise Webserver Integration Flow

```mermaid
graph TB
    serve_args["ServeArgs { no_webserver }"] --> webserver_check{"#[cfg(feature = \"ee\")] && !args.no_webserver"}
    
    webserver_check -->|true| create_webserver["tabby_webserver::public::Webserver::new(create_event_logger(), embedding)"]
    webserver_check -->|false| ws_none["ws = None"]
    
    create_webserver --> webserver_instance["ws: Option<Webserver>"]
    webserver_instance --> logger_replacement["logger = ws.logger()"]
    
    logger_replacement --> attach_check{"ws.is_some()?"}
    ws_none --> logger_standard["logger = Arc::new(create_event_logger())"]
    logger_standard --> attach_check
    
    attach_check -->|some| ws_attach["ws.attach(config, api, ui, code, chat, completion_stream, docsearch, serper_factory)"]
    attach_check -->|none| skip_attach["Use standard routers"]
    
    ws_attach --> new_api["Enhanced API Router"]
    ws_attach --> new_ui["Enhanced UI Router"]
    ws_attach --> graphql_integration["GraphQL API Integration"]
    ws_attach --> database_features["Database & Auth Features"]
    
    skip_attach --> standard_api["Standard API Router"]
    skip_attach --> standard_ui["Standard UI Router"]
```

### Enterprise Service Enhancement

The `ws.attach()` method enhances the server with enterprise features:

#### Parameters Passed to `attach()`
- `&config`: Server configuration
- `api`: Base API router
- `ui`: Base UI router  
- `code`: Code search service
- `chat`: Chat completion service
- `completion_stream`: Completion streaming service
- `docsearch`: Document search service
- `serper_factory`: Search result provider factory

#### Enterprise Enhancements
- **Enhanced Event Logger**: `ws.logger()` replaces basic event logging
- **GraphQL API**: Advanced query capabilities for enterprise features
- **Database Integration**: User management, repository tracking, thread persistence
- **Authentication**: JWT tokens, LDAP, OAuth integration
- **Repository Management**: Git integration, access control, background indexing
- **Advanced UI**: React-based web interface with chat, search, and admin features

### Conditional Feature Flags

Enterprise integration uses several conditional compilation patterns:

```rust
#[cfg(feature = "ee")]
{
    webserver = Some(!args.no_webserver)
}

#[cfg(feature = "ee")]
let ws = if !args.no_webserver {
    Some(tabby_webserver::public::Webserver::new(...).await)
} else {
    None
};

#[cfg(feature = "ee")]
if let Some(ws) = &ws {
    logger = ws.logger();
}
```

This allows the same codebase to compile as either OSS or enterprise builds.

Sources: [crates/tabby/src/serve.rs:127-141](), [crates/tabby/src/serve.rs:194-210]()

## Configuration Management and Model Loading

### Configuration Argument Merging

The `merge_args` function implements CLI argument precedence over configuration files:

#### Model Configuration Override
```rust
fn merge_args(config: &Config, args: &ServeArgs) -> Config {
    let mut config = (*config).clone();
    
    if let Some(model) = &args.model {
        if config.model.completion.is_some() {
            warn!("Overriding completion model from config.toml...");
        }
        config.model.completion = Some(to_local_config(model, args.parallelism, &args.device));
    }
    
    if let Some(chat_model) = &args.chat_model {
        if config.model.chat.is_some() {
            warn!("Overriding chat model from config.toml...");
        }
        config.model.chat = Some(to_local_config(
            chat_model, 
            args.parallelism,
            args.chat_device.as_ref().unwrap_or(&args.device)
        ));
    }
}
```

#### Configuration Precedence
1. **CLI Arguments**: `--model`, `--chat-model`, `--device`, `--parallelism` take highest precedence
2. **Config File**: Values from `config.toml` used when CLI args not provided
3. **Warning System**: Users warned when CLI args override config file settings

### Model Download and Validation

The `load_model` function ensures all required models are available before server startup:

#### Model Download Logic
```rust
async fn load_model(config: &Config) {
    if let Some(ModelConfig::Local(ref model)) = config.model.completion {
        download_model_if_needed(&model.model_id, ModelKind::Completion).await;
    }

    if let Some(ModelConfig::Local(ref model)) = config.model.chat {
        download_model_if_needed(&model.model_id, ModelKind::Chat).await;
    }

    if let ModelConfig::Local(ref model) = config.model.embedding {
        download_model_if_needed(&model.model_id, ModelKind::Embedding).await;
    }
}
```

#### Model Types and Requirements
- **Completion Model**: Optional, enables `/v1/completions` endpoint when configured
- **Chat Model**: Optional, enables `/v1/chat/completions` endpoints when configured  
- **Embedding Model**: Required, used for semantic search and RAG functionality
- **Download Strategy**: Only `ModelConfig::Local` models trigger download; HTTP models skip this step

### Device Configuration

The server supports flexible device configuration:

| Device Setting | Usage |
|----------------|--------|
| `args.device` | Default device for completion model |
| `args.chat_device` | Optional separate device for chat model |
| `Device::Cpu` | CPU-based inference |
| `Device::Cuda` | CUDA GPU acceleration |

The chat device defaults to the main device if not specified separately.

Sources: [crates/tabby/src/serve.rs:220-232](), [crates/tabby/src/serve.rs:380-401]()

## Health Monitoring and Heartbeat

The server includes built-in health monitoring through:

- **HealthState**: Tracks service availability and configuration [crates/tabby/src/serve.rs:245-252]()
- **Heartbeat**: Periodic health reporting every 3000 seconds [crates/tabby/src/serve.rs:345-360]()
- **Usage Analytics**: Anonymous usage statistics via `usage::capture`

The health system provides visibility into server status and enables monitoring of the completion and chat services.

Sources: [crates/tabby/src/serve.rs:245-252](), [crates/tabby/src/serve.rs:345-360]()

---

# Page: Code Completion Service

# Code Completion Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [crates/http-api-bindings/src/lib.rs](crates/http-api-bindings/src/lib.rs)
- [crates/tabby-inference/src/decoding.rs](crates/tabby-inference/src/decoding.rs)
- [crates/tabby-inference/src/lib.rs](crates/tabby-inference/src/lib.rs)

</details>



## Purpose and Scope

This document explains the Code Completion Service in Tabby, which implements a Retrieval Augmented Generation (RAG) pipeline to provide context-aware code completions. The service receives code context from IDE clients, searches for relevant code snippets across indexed repositories, constructs prompts with retrieved context, and generates completions using language models.

For information about the HTTP server and API endpoints, see [Server Implementation and HTTP APIs](#3.1). For details on the underlying model inference layer, see [AI Model Integration and Inference](#3.4). For chat-based completions, see [Chat Completion Service](#3.3).

## Architecture Overview

The Code Completion Service orchestrates multiple subsystems to deliver intelligent code suggestions. The core workflow follows a RAG pattern: when a user types code, the system retrieves relevant code snippets from the codebase, augments the user's context with these snippets, and generates completions using a language model.

```mermaid
graph TB
    subgraph "Client Layer"
        IDE["IDE Extension"]
        Agent["tabby-agent"]
    end
    
    subgraph "API Layer"
        CompletionAPI["/v1/completions<br/>POST endpoint"]
        EventsAPI["/v1/events<br/>POST endpoint"]
    end
    
    subgraph "Completion Service"
        ContextExtractor["Context Extraction"]
        CodeSearchOrch["Code Search<br/>Orchestrator"]
        PromptBuilder["Prompt Builder"]
        CompletionGen["Completion Generator"]
    end
    
    subgraph "Search Layer"
        SemanticSearch["Semantic Search<br/>via Embeddings"]
        KeywordSearch["BM25 Keyword Search"]
        RRFMerger["Reciprocal Rank Fusion<br/>Result Merger"]
    end
    
    subgraph "Storage and Inference"
        TantivyIndex["Tantivy Index"]
        EmbeddingModel["Embedding Model"]
        CompletionModel["Completion Model"]
    end
    
    IDE --> Agent
    Agent --> CompletionAPI
    
    CompletionAPI --> ContextExtractor
    ContextExtractor --> CodeSearchOrch
    
    CodeSearchOrch --> SemanticSearch
    CodeSearchOrch --> KeywordSearch
    
    SemanticSearch --> EmbeddingModel
    SemanticSearch --> TantivyIndex
    KeywordSearch --> TantivyIndex
    
    SemanticSearch --> RRFMerger
    KeywordSearch --> RRFMerger
    
    RRFMerger --> PromptBuilder
    ContextExtractor --> PromptBuilder
    
    PromptBuilder --> CompletionGen
    CompletionGen --> CompletionModel
    
    CompletionGen --> EventsAPI
    CompletionGen --> CompletionAPI
    
    CompletionAPI --> Agent
```

**Diagram: Code Completion Service Architecture**

The service processes completion requests through a multi-stage pipeline, combining retrieval and generation to produce contextually relevant code suggestions.

Sources: Overview diagrams (Diagram 4)

## Request and Response Flow

### Completion Request

The completion endpoint accepts POST requests at `/v1/completions`. The request structure includes:

| Field | Type | Description |
|-------|------|-------------|
| `language` | string | Programming language identifier |
| `segments` | object | Code context with prefix/suffix |
| `segments.prefix` | string | Code before the cursor |
| `segments.suffix` | string | Code after the cursor (optional) |
| `debug_options` | object | Optional debugging flags |

### Completion Response

The response returns a completion object with:

| Field | Type | Description |
|-------|------|-------------|
| `id` | string | Unique completion identifier |
| `choices` | array | Array of completion choices |
| `choices[].index` | integer | Choice index |
| `choices[].text` | string | Generated completion text |

```mermaid
sequenceDiagram
    participant Client as "IDE Client"
    participant API as "/v1/completions"
    participant Service as "Completion Service"
    participant Search as "Code Search"
    participant Model as "Inference Model"
    participant Events as "/v1/events"
    
    Client->>API: POST {language, segments: {prefix, suffix}}
    API->>Service: generate(request)
    
    Service->>Search: search_in_language(query)
    
    par Dual Search
        Search->>Search: semantic_search(embedding)
    and
        Search->>Search: bm25_search(keywords)
    end
    
    Search->>Search: merge_with_rrf(results)
    Search-->>Service: ranked_snippets[]
    
    Service->>Service: build_prompt(snippets, prefix, suffix)
    Service->>Model: generate(prompt, options)
    Model-->>Service: completion_text
    
    Service->>Events: POST {type: "view", completion_id}
    Service-->>API: {id, choices: [{text}]}
    API-->>Client: completion_response
    
    Note over Client: User accepts completion
    Client->>Events: POST {type: "select", completion_id}
```

**Diagram: Completion Request Flow**

The sequence shows the end-to-end flow from client request through RAG pipeline to model generation and event tracking.

Sources: Overview diagrams (Diagram 4), [crates/tabby-inference/src/lib.rs:1-70]()

## RAG Pipeline Components

### Context Extraction

The service extracts code context from the completion request, including:

- **Prefix**: Code before the cursor position
- **Suffix**: Code after the cursor (for fill-in-the-middle models)
- **Language**: Programming language for language-specific processing
- **Declarations**: Symbol declarations visible in the current scope (provided by agent)

### Code Search Integration

The code search system performs dual retrieval:

1. **Semantic Search**: Embeds the query using the embedding model and searches Tantivy's vector index for semantically similar code
2. **BM25 Search**: Performs traditional keyword-based search using Tantivy's BM25 scoring

Both search results are merged using **Reciprocal Rank Fusion (RRF)**, which combines rankings without requiring score normalization:

```
RRF_score(document) = Σ(1 / (k + rank_in_search_i))
```

where `k` is a constant (typically 60) and the sum is over all search methods that returned the document.

### Snippet Collection

Retrieved code snippets are filtered and ranked by:

- **Relevance score**: Combined semantic and keyword relevance
- **Language match**: Preferring snippets in the same programming language
- **Length constraints**: Ensuring snippets fit within context window limits
- **Deduplication**: Removing duplicate or highly similar results

Sources: Overview diagrams (Diagram 4), [crates/tabby-inference/src/lib.rs:1-11]()

## Prompt Construction

### Prompt Building Strategy

The service constructs prompts by combining retrieved snippets with user context:

```mermaid
graph LR
    subgraph "Prompt Components"
        SystemPrompt["System Instructions"]
        Snippets["Retrieved Snippets<br/>(as comments)"]
        UserPrefix["User Code Prefix"]
        CursorMarker["<CURSOR>"]
        UserSuffix["User Code Suffix"]
    end
    
    subgraph "Built Prompt"
        FinalPrompt["Final Prompt String"]
    end
    
    SystemPrompt --> FinalPrompt
    Snippets --> FinalPrompt
    UserPrefix --> FinalPrompt
    CursorMarker --> FinalPrompt
    UserSuffix --> FinalPrompt
    
    FinalPrompt --> ModelInput["Model Input"]
```

**Diagram: Prompt Construction Pipeline**

### Snippet Formatting

Retrieved code snippets are formatted as comments in the target language:

- Python: `# Retrieved snippet from file.py:`
- JavaScript/TypeScript: `// Retrieved snippet from file.ts:`
- Java/C++: `// Retrieved snippet from File.java:`
- Ruby: `# Retrieved snippet from file.rb:`

This approach allows the model to "see" relevant examples without confusing them with the user's actual code.

### Context Window Management

The prompt builder implements context window limits:

1. **Maximum Prompt Length**: Defined by model configuration (typically 2048-4096 tokens)
2. **Priority Order**: User code prefix/suffix > most relevant snippets > less relevant snippets
3. **Truncation Strategy**: Remove least relevant snippets first, using `clip_prompt` for UTF-8 safe truncation

The `clip_prompt` function ensures prompts are truncated at valid UTF-8 character boundaries:

```rust
// From tabby-inference/src/lib.rs
pub fn clip_prompt(prompt: &str, max_length: usize) -> &str {
    if prompt.len() <= max_length {
        return prompt;
    }
    
    let mut start = prompt.len() - max_length;
    while !prompt.is_char_boundary(start) {
        start += 1;
    }
    
    &prompt[start..]
}
```

This handles multi-byte UTF-8 characters (e.g., emojis, CJK characters) correctly.

Sources: [crates/tabby-inference/src/lib.rs:20-37](), [crates/http-api-bindings/src/lib.rs:7]()

## Inference and Code Generation

### Model Integration

The completion service abstracts over multiple inference backends through the `tabby-inference` layer:

```mermaid
graph TB
    CompletionService["Completion Service"]
    
    subgraph "Inference Abstraction"
        CodeGeneration["CodeGeneration trait"]
        CompletionOptions["CompletionOptions"]
        CompletionStream["CompletionStream"]
    end
    
    subgraph "Backend Implementations"
        LlamaCpp["llama.cpp<br/>Local Inference"]
        OpenAI["OpenAI API"]
        Azure["Azure OpenAI"]
        Ollama["Ollama"]
    end
    
    CompletionService --> CodeGeneration
    CodeGeneration --> CompletionOptions
    CodeGeneration --> CompletionStream
    
    CodeGeneration -.->|impl| LlamaCpp
    CodeGeneration -.->|impl| OpenAI
    CodeGeneration -.->|impl| Azure
    CodeGeneration -.->|impl| Ollama
```

**Diagram: Inference Backend Abstraction**

### Generation Parameters

The `CompletionOptions` structure controls generation behavior:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `max_decoding_length` | usize | model-specific | Maximum tokens to generate |
| `max_input_length` | usize | model-specific | Maximum input context length |
| `sampling_temperature` | f32 | 0.0 | Temperature for sampling (0.0 = greedy) |
| `language` | Option<Language> | None | Programming language for stop conditions |
| `seed` | u64 | timestamp | Random seed for reproducibility |

### HTTP API Bindings

For remote model backends, the `http-api-bindings` crate provides adapters for external APIs. The `build_completion_prompt` function formats prompts according to each provider's requirements:

```rust
// From http-api-bindings/src/lib.rs
pub use completion::{build_completion_prompt, create};
```

The `create` function returns a `CompletionStream` that yields tokens as they are generated, enabling streaming responses to clients.

Sources: [crates/tabby-inference/src/lib.rs:1-11](), [crates/http-api-bindings/src/lib.rs:1-25]()

## Stop Conditions and Decoding

### Language-Specific Stop Words

The completion service implements sophisticated stop condition detection through the `StopConditionFactory` and `StopCondition` types. Each programming language defines stop words that signal the end of a completion:

```mermaid
graph LR
    subgraph "Stop Condition System"
        Factory["StopConditionFactory"]
        LanguageDef["Language Definition"]
        ModelConfig["Model Config<br/>Stop Words"]
        TrieCache["Trie Cache<br/>(per language)"]
    end
    
    subgraph "Decoding Process"
        Generator["Token Generator"]
        StopCond["StopCondition"]
        StopCheck["should_stop()<br/>returns (bool, usize)"]
    end
    
    LanguageDef --> Factory
    ModelConfig --> Factory
    Factory --> TrieCache
    Factory --> StopCond
    
    Generator --> StopCond
    StopCond --> StopCheck
    StopCheck -.->|true| TruncateOutput["Truncate Output"]
    StopCheck -.->|false| Generator
```

**Diagram: Stop Condition Detection System**

### Trie-Based Matching

The `StopConditionFactory` uses a trie data structure for efficient stop word matching:

1. **Trie Construction**: Stop words are reversed and inserted into a trie (e.g., `"\n\n"` becomes `"\n\n"` reversed)
2. **Cache Management**: Tries are cached per language using `DashMap` for thread-safe access
3. **Prefix Matching**: Generated text is reversed and checked against the trie for common prefix matches

The trie approach enables O(m) matching where m is the length of the generated text, much faster than checking multiple stop conditions individually.

### Stop Condition Lifecycle

```rust
// From tabby-inference/src/decoding.rs
impl StopConditionFactory {
    pub fn with_stop_words(stop_words: Vec<String>) -> Self {
        Self {
            stop_trie_cache: DashMap::new(),
            stop_words_from_model_config: stop_words,
        }
    }
    
    pub fn create(&self, text: &str, language: Option<&'static Language>) -> StopCondition {
        if let Some(language) = language {
            StopCondition::new(self.get_trie(language), text)
        } else {
            StopCondition::new(None, text)
        }
    }
}
```

The factory creates per-request `StopCondition` instances that maintain state during generation:

```rust
// From tabby-inference/src/decoding.rs
impl<'a> StopCondition<'a> {
    pub fn should_stop(&mut self, new_text: &str) -> (bool, usize) {
        self.num_decoded += 1;
        if !new_text.is_empty() {
            self.reversed_text = reverse(new_text) + &self.reversed_text;
            
            if let Some(re) = &self.stop_trie {
                let matches = re.common_prefix_search(&self.reversed_text);
                let matched_length = matches.into_iter().map(|x| x.len()).max();
                if let Some(matched_length) = matched_length {
                    return (true, matched_length);
                }
            }
        }
        (false, 0)
    }
}
```

The return value `(bool, usize)` indicates whether to stop and how many characters to remove from the end of the generated text.

### Example Stop Words

Common stop words by language:

| Language | Stop Words |
|----------|-----------|
| Python | `"\n\n"`, `"\n\n  "`, `"\nclass "`, `"\ndef "` |
| JavaScript | `"\n\n"`, `"\nfunction "`, `"\nexport "` |
| C++/Java | `"\n\n"`, `"\nvoid "`, `"\npublic "`, `"\nprivate "` |
| All | Model-specific tokens like `"<|endoftext|>"`, `"<|file_sep|>"` |

Sources: [crates/tabby-inference/src/decoding.rs:1-155]()

## Event Tracking and Telemetry

### Completion Lifecycle Events

The service tracks completion events through the `/v1/events` endpoint:

| Event Type | Trigger | Purpose |
|------------|---------|---------|
| `view` | Completion shown to user | Track presentation rate |
| `select` | User accepts completion | Measure acceptance rate |
| `dismiss` | User explicitly dismisses | Track rejection patterns |

### Event Flow

```mermaid
sequenceDiagram
    participant Service as "Completion Service"
    participant Model as "Inference Model"
    participant Events as "/v1/events"
    participant Client as "IDE Client"
    
    Service->>Model: generate()
    Model-->>Service: completion_text
    
    Service->>Events: POST {type: "view", completion_id, ...}
    Note over Events: Log view event
    
    Service-->>Client: completion_response
    Note over Client: Show inline completion
    
    alt User accepts
        Client->>Events: POST {type: "select", completion_id}
        Note over Events: Log select event
    else User dismisses
        Client->>Events: POST {type: "dismiss", completion_id}
        Note over Events: Log dismiss event
    end
```

**Diagram: Completion Event Tracking**

### Telemetry Metadata

Each event includes metadata for analysis:

- `completion_id`: Unique identifier linking view/select/dismiss events
- `language`: Programming language
- `timestamp`: Event occurrence time
- `elapsed_ms`: Generation time (view events only)
- `context_stats`: Retrieved snippet counts and relevance scores

This telemetry enables monitoring of:

- **Acceptance Rate**: `select_count / view_count`
- **Average Generation Time**: Mean of `elapsed_ms` values
- **Language Distribution**: Completion frequency by language
- **RAG Effectiveness**: Correlation between snippet relevance and acceptance

Sources: Overview diagrams (Diagram 4), [crates/http-api-bindings/src/lib.rs:1-25]()

## Performance Considerations

### Caching Strategies

The completion service implements multiple caching layers:

1. **Stop Trie Cache**: Language-specific stop word tries cached in `DashMap` for O(1) retrieval
2. **Model Loading**: Models remain loaded in memory after initialization (managed by inference layer)
3. **Index Warmup**: Tantivy indices are memory-mapped for fast access

### Latency Budget

Typical completion latencies:

| Component | Target Latency | Notes |
|-----------|----------------|-------|
| Context extraction | < 10ms | Local operation in agent |
| Code search | 50-150ms | Depends on index size |
| Embedding generation | 20-100ms | Model-dependent |
| Completion generation | 100-500ms | Model and length-dependent |
| **Total P95** | **< 1s** | End-to-end user experience |

### Throughput Optimization

The service supports concurrent completion requests through:

- **Async Runtime**: Tokio async runtime for I/O parallelism
- **Thread-Safe State**: `DashMap` and other concurrent data structures
- **Model Batching**: Some inference backends support batched generation
- **Streaming Responses**: Tokens streamed as generated, reducing perceived latency

Sources: [crates/tabby-inference/src/decoding.rs:1-155](), [crates/http-api-bindings/src/lib.rs:10-22]()

---

# Page: Chat Completion Service

# Chat Completion Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [crates/http-api-bindings/src/lib.rs](crates/http-api-bindings/src/lib.rs)
- [crates/tabby-inference/src/decoding.rs](crates/tabby-inference/src/decoding.rs)
- [crates/tabby-inference/src/lib.rs](crates/tabby-inference/src/lib.rs)

</details>



## Purpose and Scope

The Chat Completion Service provides conversational AI capabilities in Tabby through a streaming chat interface. This service handles interactive question-answer exchanges, processing user messages and generating AI responses using language models. Unlike the Code Completion Service (see [3.2](#3.2)) which implements Retrieval Augmented Generation (RAG) for code snippets, the Chat Completion Service focuses on conversational interaction patterns compatible with the OpenAI Chat Completions API.

For enterprise features including thread management, context-aware answer generation with code/document retrieval, and persistent conversation storage, see Thread and Answer Services [4.3](#4.3). For details on the underlying model inference layer, see AI Model Integration and Inference [3.4](#3.4).

---

## Architecture Overview

The Chat Completion Service operates as a core component in Tabby's server architecture, positioned between the HTTP API layer and the inference engine. It provides a lightweight abstraction for conversational AI that can be used by both the basic chat API and enterprise features.

```mermaid
graph TB
    subgraph "Client Layer"
        WebUI["Web UI<br/>Next.js"]
        ChatPanel["tabby-chat-panel<br/>React Component"]
        IDEExtensions["IDE Extensions<br/>via tabby-agent"]
    end
    
    subgraph "API Layer"
        HTTPServer["Axum HTTP Server<br/>crates/tabby/src/serve/"]
        ChatRoute["/v1/chat/completions<br/>POST endpoint"]
    end
    
    subgraph "Chat Service Layer"
        ChatService["Chat Service<br/>Implementation"]
        ChatStream["ChatCompletionStream<br/>tabby-inference"]
    end
    
    subgraph "Inference Abstraction"
        InferenceInterface["Inference Interface<br/>crates/tabby-inference"]
        LlamaBackend["llama.cpp Backend<br/>Local Inference"]
        HTTPBackend["HTTP API Backend<br/>OpenAI/Azure/Ollama"]
    end
    
    subgraph "Enterprise Extensions"
        ThreadSvc["Thread Service<br/>Conversation Storage"]
        AnswerEngine["Answer Engine<br/>RAG Context"]
    end
    
    WebUI --> ChatRoute
    ChatPanel --> ChatRoute
    IDEExtensions --> ChatRoute
    
    ChatRoute --> ChatService
    ChatService --> ChatStream
    
    ChatStream --> InferenceInterface
    InferenceInterface --> LlamaBackend
    InferenceInterface --> HTTPBackend
    
    ThreadSvc -.->|"uses"| ChatStream
    AnswerEngine -.->|"extends"| ChatService
    
    HTTPServer --> ChatRoute
```

**Sources:** [crates/tabby-inference/src/lib.rs:1-11](), [crates/http-api-bindings/src/lib.rs:1-8]()

---

## Chat Completion Stream Interface

The `ChatCompletionStream` trait defines the core abstraction for chat-based inference in Tabby. This interface is exported from the `tabby-inference` crate and serves as the contract between the service layer and inference implementations.

### Interface Definition

| Component | Location | Purpose |
|-----------|----------|---------|
| `ChatCompletionStream` | `tabby-inference::chat` | Async stream trait for chat message generation |
| `ExtendedOpenAIConfig` | `tabby-inference::chat` | Configuration extension for chat models |
| `create_chat` | `http-api-bindings::chat` | Factory function for HTTP-based chat clients |

The interface supports streaming responses, allowing incremental token delivery to clients for real-time user experience. This is essential for conversational AI where users expect immediate feedback as the model generates responses.

```mermaid
graph LR
    subgraph "Trait Definition"
        ChatCompletionStream["ChatCompletionStream<br/>async trait"]
    end
    
    subgraph "Implementations"
        LlamaCppChat["LlamaCppEngine<br/>crates/llama-cpp-bindings"]
        OpenAIChat["OpenAI Client<br/>http-api-bindings/chat"]
        AzureChat["Azure Client<br/>http-api-bindings/chat"]
        OllamaChat["Ollama Client<br/>http-api-bindings/chat"]
    end
    
    ChatCompletionStream --> LlamaCppChat
    ChatCompletionStream --> OpenAIChat
    ChatCompletionStream --> AzureChat
    ChatCompletionStream --> OllamaChat
```

**Sources:** [crates/tabby-inference/src/lib.rs:1-11](), [crates/http-api-bindings/src/lib.rs:1-8]()

---

## HTTP API Bindings

The `http-api-bindings` crate provides implementations of `ChatCompletionStream` that connect to external AI services. This enables Tabby to use cloud-based models from OpenAI, Azure OpenAI, and Ollama as drop-in replacements for local inference.

### Request Client Configuration

The HTTP bindings use `reqwest` for asynchronous HTTP communication with special handling for localhost connections:

```mermaid
graph TB
    CreateClient["create_reqwest_client()"]
    CheckEndpoint{"Is localhost?<br/>127.0.0.1 or localhost"}
    NoProxy["builder.no_proxy()<br/>Direct connection"]
    WithProxy["Use system proxy<br/>settings"]
    BuildClient["reqwest::Client"]
    
    CreateClient --> CheckEndpoint
    CheckEndpoint -->|"Yes"| NoProxy
    CheckEndpoint -->|"No"| WithProxy
    NoProxy --> BuildClient
    WithProxy --> BuildClient
```

The localhost detection prevents proxy interference when connecting to local Ollama instances or other self-hosted services. This is implemented in [crates/http-api-bindings/src/lib.rs:10-22]().

### Azure API Integration

For Azure OpenAI services, the bindings use a specific API version constant to ensure compatibility:

| Constant | Value | Purpose |
|----------|-------|---------|
| `AZURE_API_VERSION` | `"2024-02-01"` | Azure OpenAI API version for chat completions |

This version is appended as a query parameter to Azure endpoints: [crates/http-api-bindings/src/lib.rs:24]().

**Sources:** [crates/http-api-bindings/src/lib.rs:1-25]()

---

## Message Processing and Token Generation

The Chat Completion Service processes messages through a streaming pipeline that mirrors the OpenAI Chat Completions API structure. This compatibility allows Tabby to serve as a drop-in replacement for OpenAI-compatible clients.

### Message Flow

```mermaid
sequenceDiagram
    participant Client
    participant HTTPServer as "Axum Server<br/>/v1/chat/completions"
    participant Service as "Chat Service"
    participant Stream as "ChatCompletionStream"
    participant Model as "Inference Backend"
    
    Client->>HTTPServer: POST /v1/chat/completions<br/>{messages, model, stream: true}
    HTTPServer->>Service: process_chat_request()
    Service->>Stream: generate(messages, options)
    
    loop Token Generation
        Stream->>Model: Inference step
        Model-->>Stream: Generated token
        Stream-->>Service: Token chunk
        Service-->>HTTPServer: SSE event
        HTTPServer-->>Client: data: {...chunk...}
    end
    
    Stream-->>Service: Stream complete
    Service-->>HTTPServer: [DONE]
    HTTPServer-->>Client: data: [DONE]
```

**Sources:** Based on architecture patterns from [crates/tabby-inference/src/lib.rs:8]() and [crates/http-api-bindings/src/lib.rs:6]()

---

## Inference Configuration

The `ExtendedOpenAIConfig` type provides additional configuration options beyond standard OpenAI parameters. This allows Tabby-specific features while maintaining API compatibility.

### Configuration Parameters

| Parameter Type | Description | Source |
|---------------|-------------|---------|
| Standard OpenAI | `model`, `messages`, `temperature`, `max_tokens`, `stream` | OpenAI Chat API spec |
| Extended Config | Additional Tabby-specific parameters | `ExtendedOpenAIConfig` |
| Seed Generation | Default random seed from system time | `default_seed()` function |

The seed generation uses system time for reproducibility while maintaining randomness across requests:

```mermaid
graph LR
    SystemTime["SystemTime::now()"]
    UnixEpoch["duration_since(UNIX_EPOCH)"]
    Millis["as_millis() as u64"]
    DefaultSeed["default_seed()"]
    
    SystemTime --> UnixEpoch
    UnixEpoch --> Millis
    Millis --> DefaultSeed
```

Implementation: [crates/tabby-inference/src/lib.rs:13-18]()

**Sources:** [crates/tabby-inference/src/lib.rs:1-18]()

---

## Stop Condition Handling

While primarily used in code completion, the `StopConditionFactory` and stop word mechanisms are available for chat completions when specific termination patterns are needed.

### Stop Word Management

```mermaid
graph TB
    Factory["StopConditionFactory"]
    ConfigStopWords["stop_words_from_model_config<br/>Vec&lt;String&gt;"]
    CacheMap["stop_trie_cache<br/>DashMap&lt;String, Trie&lt;u8&gt;&gt;"]
    
    CreateMethod["create(text, language)"]
    GetTrie["get_trie(language)"]
    BuildTrie["create_stop_trie()<br/>TrieBuilder"]
    
    Condition["StopCondition<br/>reversed_text matching"]
    
    Factory --> ConfigStopWords
    Factory --> CacheMap
    Factory --> CreateMethod
    
    CreateMethod --> GetTrie
    GetTrie --> CacheMap
    GetTrie -->|"cache miss"| BuildTrie
    BuildTrie --> CacheMap
    
    CreateMethod --> Condition
```

The stop condition system uses reversed trie matching for efficient prefix detection. Stop words are stored reversed (`reverse()` function at [crates/tabby-inference/src/decoding.rs:10-15]()) and matched against reversed generated text for O(n) termination detection.

### Stop Condition Algorithm

1. **Initialization**: Create reversed trie from stop words ([crates/tabby-inference/src/decoding.rs:65-71]())
2. **Accumulation**: Maintain reversed text buffer as tokens generate ([crates/tabby-inference/src/decoding.rs:88-91]())
3. **Matching**: Check common prefix in reversed space ([crates/tabby-inference/src/decoding.rs:93-98]())
4. **Termination**: Return match length for cleanup ([crates/tabby-inference/src/decoding.rs:96-98]())

**Sources:** [crates/tabby-inference/src/decoding.rs:1-104]()

---

## Prompt Clipping and Context Management

The `clip_prompt` utility ensures that prompts fit within model context windows while maintaining UTF-8 validity. This is critical for chat completions where conversation history can exceed model limits.

### UTF-8 Safe Truncation

```mermaid
graph TB
    Input["prompt: &str<br/>max_length: usize"]
    LengthCheck{"prompt.len()<br/>&lt;= max_length?"}
    ReturnFull["Return full prompt"]
    
    CalcStart["start = len - max_length"]
    BoundaryCheck{"is_char_boundary(start)?"}
    IncrementStart["start += 1"]
    SlicePrompt["&prompt[start..]"]
    
    Input --> LengthCheck
    LengthCheck -->|"Yes"| ReturnFull
    LengthCheck -->|"No"| CalcStart
    CalcStart --> BoundaryCheck
    BoundaryCheck -->|"No"| IncrementStart
    IncrementStart --> BoundaryCheck
    BoundaryCheck -->|"Yes"| SlicePrompt
```

The algorithm handles multi-byte Unicode characters correctly:
- **Latin-1 Supplement**: 2 bytes (e.g., é)
- **CJK characters**: 3 bytes (e.g., 世)
- **Emoji**: 4 bytes (e.g., 😀)

Implementation at [crates/tabby-inference/src/lib.rs:26-37]() with comprehensive test coverage at [crates/tabby-inference/src/lib.rs:44-68]().

**Sources:** [crates/tabby-inference/src/lib.rs:20-69]()

---

## Integration Points

The Chat Completion Service integrates with multiple Tabby subsystems:

### Service Integration Table

| Integration Point | Purpose | Details |
|------------------|---------|---------|
| **HTTP API** | REST endpoint exposure | `/v1/chat/completions` route in Axum server |
| **Inference Layer** | Model execution | Through `ChatCompletionStream` trait |
| **Thread Service** | Enterprise conversations | Stores messages in SQLite (see [4.3](#4.3)) |
| **Answer Engine** | RAG-enhanced responses | Adds code/doc context (see [4.3](#4.3)) |
| **GraphQL API** | Web UI integration | Exposes chat through schema (see [4.2](#4.2)) |

### Deployment Architecture

```mermaid
graph TB
    subgraph "Configuration"
        ConfigFile["Config.toml<br/>chat-model setting"]
        ModelRegistry["Model Registry<br/>Chat templates"]
    end
    
    subgraph "Runtime"
        ServerStart["Server Initialization"]
        LoadConfig["Load chat-model config"]
        InitBackend{"Backend type?"}
        
        LocalSetup["Initialize llama.cpp<br/>Load GGUF model"]
        HTTPSetup["Initialize HTTP client<br/>Set API endpoint"]
        
        ServiceReady["Chat Service Ready<br/>Accept requests"]
    end
    
    ConfigFile --> LoadConfig
    ModelRegistry --> LoadConfig
    
    ServerStart --> LoadConfig
    LoadConfig --> InitBackend
    
    InitBackend -->|"Local"| LocalSetup
    InitBackend -->|"HTTP"| HTTPSetup
    
    LocalSetup --> ServiceReady
    HTTPSetup --> ServiceReady
```

**Sources:** Based on patterns described in system architecture overview and [crates/tabby-inference/src/lib.rs:8]()

---

## Differences from Code Completion Service

The Chat Completion Service differs significantly from the Code Completion Service in scope and implementation:

### Comparison Matrix

| Aspect | Chat Completion | Code Completion (see [3.2](#3.2)) |
|--------|----------------|-----------------------------------|
| **Input Format** | Conversational messages | Code prefix/suffix/declarations |
| **Context Retrieval** | None (basic) or RAG (enterprise) | Always RAG with code search |
| **Search Integration** | Optional (Answer Engine only) | Required (Tantivy + embeddings) |
| **Response Format** | Streaming chat messages | Single code snippet |
| **Stop Conditions** | Model-specific (optional) | Language-specific keywords |
| **Telemetry** | Thread/message metrics | View/select/dismiss events |
| **State Management** | Stateless (basic) or persistent (enterprise) | Ephemeral per-request |

### Shared Infrastructure

Both services share these common components:
- **Inference abstractions**: Both implement stream-based generation
- **HTTP bindings**: Both support external model providers
- **Stop word handling**: Both use `StopConditionFactory`
- **Prompt clipping**: Both use `clip_prompt` for context limits

**Sources:** Comparison derived from [crates/tabby-inference/src/lib.rs]() and system architecture diagrams

---

## Enterprise Extensions

The basic Chat Completion Service provides streaming conversational AI, but enterprise features significantly enhance capabilities. For full documentation of these features, see [4.3](#4.3).

### Enterprise Feature Overview

| Feature | Implementation | Reference |
|---------|---------------|-----------|
| **Thread Management** | Persistent conversation storage in SQLite | [4.3](#4.3), [4.4](#4.4) |
| **Answer Engine** | RAG context from code and documents | [4.3](#4.3) |
| **GraphQL Subscriptions** | Real-time streaming to web UI | [4.2](#4.2) |
| **User Context** | Authentication and repository access control | [4.1](#4.1) |
| **Attachment Support** | Code snippets, docs, and file lists in messages | [4.3](#4.3), [4.4](#4.4) |

The enterprise Answer Engine transforms the basic chat service into a context-aware coding assistant by retrieving relevant code snippets and documentation before generating responses.

**Sources:** Based on system architecture overview (Diagram 1 and Diagram 5)

---

# Page: AI Model Integration and Inference

# AI Model Integration and Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [crates/http-api-bindings/src/lib.rs](crates/http-api-bindings/src/lib.rs)
- [crates/llama-cpp-server/Cargo.toml](crates/llama-cpp-server/Cargo.toml)
- [crates/llama-cpp-server/src/lib.rs](crates/llama-cpp-server/src/lib.rs)
- [crates/llama-cpp-server/src/supervisor.rs](crates/llama-cpp-server/src/supervisor.rs)
- [crates/tabby-common/src/config.rs](crates/tabby-common/src/config.rs)
- [crates/tabby-common/src/lib.rs](crates/tabby-common/src/lib.rs)
- [crates/tabby-common/src/path.rs](crates/tabby-common/src/path.rs)
- [crates/tabby-inference/src/decoding.rs](crates/tabby-inference/src/decoding.rs)
- [crates/tabby-inference/src/lib.rs](crates/tabby-inference/src/lib.rs)
- [crates/tabby/src/main.rs](crates/tabby/src/main.rs)
- [crates/tabby/src/services/embedding.rs](crates/tabby/src/services/embedding.rs)
- [crates/tabby/src/services/model/mod.rs](crates/tabby/src/services/model/mod.rs)

</details>



This document describes the inference layer that powers AI model execution in Tabby. It covers the abstraction layer that allows Tabby to work with both local models (via llama.cpp) and remote models (via HTTP APIs), the model configuration system, and the process management for local inference servers.

For information about how these models are downloaded and managed, see [Model Management and Download](#2.3). For information about how completion and chat services use these inference engines, see [Code Completion Service](#3.2) and [Chat Completion Service](#3.3).

## Model Configuration System

Tabby supports two types of model configurations defined in [crates/tabby-common/src/config.rs:263-286]():

| Configuration Type | Purpose | Backend |
|-------------------|---------|---------|
| `LocalModelConfig` | Models run locally via llama.cpp | Local GGUF files |
| `HttpModelConfig` | Models accessed via HTTP APIs | OpenAI, Azure, Ollama, etc. |

### LocalModelConfig

[crates/tabby-common/src/config.rs:328-345]() defines local model configuration:

- `model_id`: Model identifier (resolved to path or registry name)
- `parallelism`: Number of parallel requests (default: 4)
- `num_gpu_layers`: Layers offloaded to GPU (default: 9999, meaning all layers)
- `enable_fast_attention`: Flash attention optimization flag
- `context_size`: Maximum context window (default: 4096)
- `additional_stop_words`: Custom stop sequences

### HttpModelConfig

[crates/tabby-common/src/config.rs:289-325]() defines HTTP model configuration:

- `kind`: API type (`openai-chat`, `llama.cpp/completion`, `llama.cpp/embedding`)
- `api_endpoint`: Target server URL
- `api_key`: Authentication token
- `rate_limit`: Requests per minute limit (default: 1200)
- `model_name`: Model identifier for API calls
- `prompt_template` / `chat_template`: Formatting templates
- `supported_models`: List of allowed model names

**Sources:** [crates/tabby-common/src/config.rs:263-370]()

## Inference Abstraction Layer

Tabby defines three core traits in [crates/tabby-inference/src/lib.rs:1-11]() that abstract inference operations:

```mermaid
graph TB
    subgraph "Abstract Traits"
        CompletionStream["CompletionStream<br/>generate(prompt, options)"]
        ChatCompletionStream["ChatCompletionStream<br/>chat(request)<br/>chat_stream(request)"]
        Embedding["Embedding<br/>embed(prompt)"]
    end
    
    subgraph "Local Implementations"
        CompletionServer["CompletionServer"]
        ChatCompletionServer["ChatCompletionServer"]
        EmbeddingServer["EmbeddingServer"]
    end
    
    subgraph "HTTP Implementations"
        HttpCompletion["http_api_bindings::create()"]
        HttpChat["http_api_bindings::create_chat()"]
        HttpEmbedding["http_api_bindings::create_embedding()"]
    end
    
    CompletionStream -.implements.-> CompletionServer
    CompletionStream -.implements.-> HttpCompletion
    
    ChatCompletionStream -.implements.-> ChatCompletionServer
    ChatCompletionStream -.implements.-> HttpChat
    
    Embedding -.implements.-> EmbeddingServer
    Embedding -.implements.-> HttpEmbedding
```

**Diagram: Inference trait hierarchy and implementations**

These traits allow services to work with models agnostically, whether they run locally or remotely.

**Sources:** [crates/tabby-inference/src/lib.rs:1-19](), [crates/tabby-inference/src/completion.rs](), [crates/tabby-inference/src/chat.rs](), [crates/tabby-inference/src/embedding.rs]()

## Local Inference with llama.cpp

Local inference uses llama.cpp (integrated as a Git submodule at [.gitmodules:1-3]()) managed by the `LlamaCppSupervisor` process supervisor.

### LlamaCppSupervisor Process Management

```mermaid
graph TB
    NewSupervisor["LlamaCppSupervisor::new()"]
    FindBinary["find_binary_name()"]
    GetPort["get_available_port()<br/>ports 30888-40000"]
    SpawnProcess["tokio::spawn async loop"]
    
    BuildCommand["Build Command<br/>llama-server<br/>-m model_path<br/>--port port<br/>-np parallelism<br/>--ctx-size context_size"]
    
    AddGpuLayers["Add -ngl if num_gpu_layers > 0"]
    AddEmbedding["Add --embedding if embedding=true"]
    AddFastAttention["Add -fa if enable_fast_attention"]
    AddChatTemplate["Add --chat-template if provided"]
    
    StartProcess["spawn() process"]
    MonitorStderr["Monitor stderr via BufReader"]
    WaitExit["Wait for process exit"]
    
    AnalyzeError["analyze_error_message()<br/>Check for CUDA errors<br/>Check for AVX2 requirements"]
    RetryLoop["Retry with 1s delay<br/>Exit after 5 retries<br/>within 60s"]
    
    HealthCheck["start() health check loop<br/>GET /health endpoint"]
    
    NewSupervisor --> FindBinary
    FindBinary --> GetPort
    GetPort --> SpawnProcess
    
    SpawnProcess --> BuildCommand
    BuildCommand --> AddGpuLayers
    AddGpuLayers --> AddEmbedding
    AddEmbedding --> AddFastAttention
    AddFastAttention --> AddChatTemplate
    AddChatTemplate --> StartProcess
    
    StartProcess --> MonitorStderr
    MonitorStderr --> WaitExit
    WaitExit --> AnalyzeError
    AnalyzeError --> RetryLoop
    RetryLoop --> BuildCommand
    
    NewSupervisor --> HealthCheck
```

**Diagram: LlamaCppSupervisor initialization and retry logic**

[crates/llama-cpp-server/src/supervisor.rs:18-171]() implements process management with automatic restart on failure:

1. **Binary Discovery**: Searches for `llama-server` binary in the same directory as the Tabby executable or in `PATH` [crates/llama-cpp-server/src/supervisor.rs:224-245]()
2. **Port Allocation**: Finds available port in range 30888-40000 [crates/llama-cpp-server/src/supervisor.rs:247-251]()
3. **Command Building**: Constructs llama-server command with model path, parallelism, GPU layers, and optional flags [crates/llama-cpp-server/src/supervisor.rs:45-91]()
4. **Process Monitoring**: Captures stderr and analyzes error messages [crates/llama-cpp-server/src/supervisor.rs:108-119]()
5. **Error Analysis**: Detects CUDA memory issues and CPU instruction set compatibility [crates/llama-cpp-server/src/supervisor.rs:200-222]()
6. **Retry Logic**: Automatically restarts on failure with exponential backoff, exits after 5 failures within 60 seconds [crates/llama-cpp-server/src/supervisor.rs:154-166]()
7. **Health Checking**: Polls `/health` endpoint until server is ready [crates/llama-cpp-server/src/supervisor.rs:177-197]()

**Sources:** [crates/llama-cpp-server/src/supervisor.rs:1-262]()

### Server Wrappers

Three server wrappers in [crates/llama-cpp-server/src/lib.rs]() encapsulate `LlamaCppSupervisor` instances and delegate to HTTP API bindings:

```mermaid
graph LR
    subgraph "EmbeddingServer"
        EmbSupervisor["LlamaCppSupervisor<br/>--embedding flag"]
        EmbHttp["http_api_bindings::create_embedding()<br/>llama.cpp/embedding"]
    end
    
    subgraph "CompletionServer"
        CompSupervisor["LlamaCppSupervisor<br/>completion mode"]
        CompHttp["http_api_bindings::create()<br/>llama.cpp/completion"]
    end
    
    subgraph "ChatCompletionServer"
        ChatSupervisor["LlamaCppSupervisor<br/>--chat-template flag"]
        ChatHttp["http_api_bindings::create_chat()<br/>openai/chat"]
    end
    
    EmbSupervisor --> EmbHttp
    CompSupervisor --> CompHttp
    ChatSupervisor --> ChatHttp
```

**Diagram: Server wrapper architecture delegating to HTTP bindings**

#### EmbeddingServer

[crates/llama-cpp-server/src/lib.rs:21-66]() creates an embedding server:
- Starts `LlamaCppSupervisor` with `--embedding` flag
- Creates `HttpModelConfig` pointing to `llama.cpp/embedding` endpoint
- Delegates `embed()` calls to HTTP bindings

#### CompletionServer

[crates/llama-cpp-server/src/lib.rs:68-113]() creates a completion server:
- Starts `LlamaCppSupervisor` in completion mode
- Creates `HttpModelConfig` pointing to `llama.cpp/completion` endpoint
- Delegates `generate()` calls to HTTP bindings

#### ChatCompletionServer

[crates/llama-cpp-server/src/lib.rs:115-175]() creates a chat server:
- Starts `LlamaCppSupervisor` with `--chat-template` argument
- Creates `HttpModelConfig` pointing to `openai/chat` endpoint
- Delegates `chat()` and `chat_stream()` calls to HTTP bindings

**Sources:** [crates/llama-cpp-server/src/lib.rs:21-175]()

### Optimized Model Sharing

[crates/llama-cpp-server/src/lib.rs:216-261]() implements `create_completion_and_chat()` to share a single llama-server process when completion and chat models are identical:

```mermaid
graph TB
    CheckModels["Check if completion_model == chat_model"]
    SharedServer["Create single LlamaCppSupervisor<br/>with chat template"]
    CreateChatServer["ChatCompletionServer::new_with_supervisor()"]
    CreateCompletionServer["CompletionServer::new_with_supervisor()"]
    SeparateServers["Create two separate supervisors"]
    
    CheckModels -->|same| SharedServer
    SharedServer --> CreateChatServer
    SharedServer --> CreateCompletionServer
    
    CheckModels -->|different| SeparateServers
```

**Diagram: Model sharing logic for efficiency**

This optimization reduces memory usage by ~50% when the same model handles both completion and chat tasks.

**Sources:** [crates/llama-cpp-server/src/lib.rs:216-261]()

## HTTP API Bindings

[crates/http-api-bindings/src/lib.rs:1-25]() provides adapters for remote inference APIs:

### Supported API Types

| API Kind | Purpose | Endpoint Pattern |
|----------|---------|------------------|
| `llama.cpp/completion` | Completion API | `/completion` |
| `llama.cpp/embedding` | Embedding API | `/embedding` |
| `openai/chat` | OpenAI-compatible chat | `/v1/chat/completions` |

The library creates a `reqwest::Client` with proxy configuration disabled for localhost endpoints [crates/http-api-bindings/src/lib.rs:10-22]().

### Rate Limiting

Each HTTP binding implements rate limiting to prevent API quota exhaustion. The default rate limit is 1200 requests per minute [crates/tabby-common/src/config.rs:360-371]().

**Sources:** [crates/http-api-bindings/src/lib.rs:1-25](), [crates/http-api-bindings/src/rate_limit.rs]()

## Model Loading and Resolution

[crates/tabby/src/services/model/mod.rs]() provides high-level functions for loading models:

### Loading Functions

```mermaid
graph TB
    LoadEmbedding["load_embedding(config)<br/>→ Arc&lt;dyn Embedding&gt;"]
    LoadCodeGenChat["load_code_generation_and_chat()<br/>completion_model, chat_model"]
    
    LoadCompletionChat["load_completion_and_chat()"]
    
    CheckLocal["Check if both models<br/>are LocalModelConfig"]
    CreateShared["llama_cpp_server::create_completion_and_chat()"]
    CreateSeparate["Create completion and chat separately"]
    
    WrapCodeGen["Wrap CompletionStream<br/>in CodeGeneration"]
    
    LoadEmbedding --> CreateEmbedding["llama_cpp_server::create_embedding()"]
    
    LoadCodeGenChat --> LoadCompletionChat
    LoadCompletionChat --> CheckLocal
    
    CheckLocal -->|both local| CreateShared
    CheckLocal -->|not both local| CreateSeparate
    
    CreateSeparate -->|completion| LoadCompHttp["http_api_bindings::create()"]
    CreateSeparate -->|completion| LoadCompLocal["llama_cpp_server::create_completion()"]
    CreateSeparate -->|chat| LoadChatHttp["http_api_bindings::create_chat()"]
    CreateSeparate -->|chat| LoadChatLocal["llama_cpp_server::create_chat_completion()"]
    
    LoadCompletionChat --> WrapCodeGen
```

**Diagram: Model loading flow with configuration-based dispatch**

### Model Path Resolution

[crates/llama-cpp-server/src/lib.rs:282-318]() resolves model identifiers to file paths:

1. **Local Path Check**: If `model_id` is an existing directory, looks for `ggml` subdirectory
2. **Partitioned Model Discovery**: Searches for files starting with `GGML_MODEL_PARTITIONED_PREFIX` (e.g., `model-00001-of-XXXXX.gguf`) [crates/llama-cpp-server/src/lib.rs:305-318]()
3. **Registry Lookup**: If not a local path, parses `model_id` as `registry/name` and queries `ModelRegistry` [crates/llama-cpp-server/src/lib.rs:294-299]()

### Prompt Template Resolution

[crates/llama-cpp-server/src/lib.rs:333-346]() resolves prompt and chat templates:

1. **Local Metadata**: Reads `tabby.json` from model directory
2. **Registry Metadata**: Queries `ModelRegistry` for model info containing templates

The `PromptInfo` struct [crates/llama-cpp-server/src/lib.rs:320-331]() contains optional `prompt_template` and `chat_template` strings used for formatting prompts.

**Sources:** [crates/tabby/src/services/model/mod.rs:1-90](), [crates/llama-cpp-server/src/lib.rs:282-346]()

## Device Support and GPU Acceleration

### Device Types

[crates/tabby/src/main.rs:35-51]() defines supported device types:

| Device | Platform | Acceleration |
|--------|----------|--------------|
| `cpu` | All | None |
| `cuda` | Linux, Windows | NVIDIA GPUs |
| `rocm` | Linux | AMD GPUs |
| `metal` | macOS | Apple Silicon |
| `vulkan` | All | Vulkan-compatible GPUs |

### GPU Layer Configuration

[crates/tabby/src/main.rs:93-107]() determines GPU layer offloading:

```rust
// Simplified logic from to_local_config()
let num_gpu_layers = if device != Device::Cpu {
    std::env::var("LLAMA_CPP_N_GPU_LAYERS")
        .map(|s| s.parse::<u16>().ok())
        .ok()
        .flatten()
        .unwrap_or(9999)  // Default: offload all layers
} else {
    0  // CPU-only: no offloading
};
```

Setting `num_gpu_layers` to 9999 offloads all compatible layers to GPU. The actual number of layers offloaded depends on available GPU memory.

### Environment Variables

Additional llama.cpp tuning via environment variables:

| Variable | Purpose | Used In |
|----------|---------|---------|
| `LLAMA_CPP_N_GPU_LAYERS` | Override GPU layer count | [crates/tabby/src/main.rs:95-99]() |
| `LLAMA_CPP_FAST_ATTENTION` | Enable flash attention | [crates/tabby/src/main.rs:104]() |
| `LLAMA_CPP_N_THREADS` | CPU thread count | [crates/llama-cpp-server/src/supervisor.rs:69-71]() |
| `LLAMA_CPP_EMBEDDING_N_UBATCH_SIZE` | Embedding batch size | [crates/llama-cpp-server/src/supervisor.rs:81]() |

**Sources:** [crates/tabby/src/main.rs:35-107](), [crates/llama-cpp-server/src/supervisor.rs:69-91]()

## Stop Word Handling

[crates/tabby-inference/src/decoding.rs]() implements language-specific stop word detection using a trie-based approach:

### StopConditionFactory

[crates/tabby-inference/src/decoding.rs:5-63]() caches stop word tries per language:

- Combines language-specific stop words with model-configured stop words
- Uses reversed string matching for efficient prefix detection
- Caches compiled tries in `DashMap` for concurrent access

### StopCondition

[crates/tabby-inference/src/decoding.rs:73-103]() tracks generation state and checks for stop sequences:

```mermaid
graph LR
    InitState["reversed_text = reverse(initial_text)"]
    NewToken["new_text arrives"]
    UpdateState["reversed_text = reverse(new_text) + reversed_text"]
    TrieSearch["trie.common_prefix_search(reversed_text)"]
    CheckMatch["matched_length > 0?"]
    StopGen["Return (true, matched_length)"]
    Continue["Return (false, 0)"]
    
    InitState --> NewToken
    NewToken --> UpdateState
    UpdateState --> TrieSearch
    TrieSearch --> CheckMatch
    CheckMatch -->|yes| StopGen
    CheckMatch -->|no| Continue
```

**Diagram: Stop word detection flow using reversed trie matching**

This allows efficient detection of stop sequences like `\n\n`, `<|file_sep|>`, or custom tokens without regex overhead.

**Sources:** [crates/tabby-inference/src/decoding.rs:1-155]()

## Integration Points

The inference layer integrates with other Tabby components:

1. **Completion Service** ([#3.2](#3.2)): Uses `CompletionStream` for code generation
2. **Chat Service** ([#3.3](#3.3)): Uses `ChatCompletionStream` for conversation
3. **Code Search** ([#3.2](#3.2)): Uses `Embedding` for semantic search
4. **Model Management** ([#2.3](#2.3)): Downloads models before loading
5. **Configuration System** ([#2.2](#2.2)): Loads model configs from `Config.toml`

**Sources:** [crates/tabby/src/services/model/mod.rs:1-90]()

---

# Page: Enterprise Edition

# Enterprise Edition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ee/tabby-db/migrations/0042_add-file-list-attachment.down.sql](ee/tabby-db/migrations/0042_add-file-list-attachment.down.sql)
- [ee/tabby-db/migrations/0042_add-file-list-attachment.up.sql](ee/tabby-db/migrations/0042_add-file-list-attachment.up.sql)
- [ee/tabby-db/schema.sqlite](ee/tabby-db/schema.sqlite)
- [ee/tabby-db/schema/schema.sql](ee/tabby-db/schema/schema.sql)
- [ee/tabby-db/schema/schema.svg](ee/tabby-db/schema/schema.svg)
- [ee/tabby-db/src/lib.rs](ee/tabby-db/src/lib.rs)
- [ee/tabby-db/src/threads.rs](ee/tabby-db/src/threads.rs)
- [ee/tabby-schema/graphql/schema.graphql](ee/tabby-schema/graphql/schema.graphql)
- [ee/tabby-schema/src/dao.rs](ee/tabby-schema/src/dao.rs)
- [ee/tabby-schema/src/schema/mod.rs](ee/tabby-schema/src/schema/mod.rs)
- [ee/tabby-schema/src/schema/thread.rs](ee/tabby-schema/src/schema/thread.rs)
- [ee/tabby-schema/src/schema/thread/inputs.rs](ee/tabby-schema/src/schema/thread/inputs.rs)
- [ee/tabby-schema/src/schema/thread/types.rs](ee/tabby-schema/src/schema/thread/types.rs)
- [ee/tabby-webserver/src/service/answer.rs](ee/tabby-webserver/src/service/answer.rs)
- [ee/tabby-webserver/src/service/answer/testutils/mod.rs](ee/tabby-webserver/src/service/answer/testutils/mod.rs)
- [ee/tabby-webserver/src/service/mod.rs](ee/tabby-webserver/src/service/mod.rs)
- [ee/tabby-webserver/src/service/snapshots/tabby_webserver__service__answer__tests__convert_messages_to_chat_completion_request.snap](ee/tabby-webserver/src/service/snapshots/tabby_webserver__service__answer__tests__convert_messages_to_chat_completion_request.snap)
- [ee/tabby-webserver/src/service/thread.rs](ee/tabby-webserver/src/service/thread.rs)
- [ee/tabby-webserver/src/webserver.rs](ee/tabby-webserver/src/webserver.rs)

</details>



This document provides an overview of Tabby's Enterprise Edition features, which extend the core open-source functionality with authentication, GraphQL APIs, thread management, and advanced AI services. The enterprise edition is implemented in the `ee/` workspace and integrates with the core Tabby server through a service locator pattern.

For detailed information about specific enterprise components, see: Authentication and Authorization (4.1), GraphQL API and Services (4.2), Thread and Answer Services (4.3), Database Schema and Operations (4.4), Background Jobs and Indexing (4.5), and Enterprise Web Server (4.6). For core backend services, see Server Architecture (3).

## Architecture Overview

The enterprise edition operates through a `ServerContext` struct that aggregates all services and exposes them through a `ServiceLocator` trait. This architecture enables dependency injection and service composition across the enterprise features.

### ServerContext and Service Locator Pattern

The `ServerContext` struct in [ee/tabby-webserver/src/service/mod.rs:80-107]() holds references to all enterprise services:

```mermaid
graph TB
    subgraph "ServerContext Fields"
        db_conn["db_conn: DbConn"]
        auth["auth: Arc&lt;dyn AuthenticationService&gt;"]
        chat["chat: Option&lt;Arc&lt;dyn ChatCompletionStream&gt;&gt;"]
        completion["completion: Option&lt;Arc&lt;dyn CompletionStream&gt;&gt;"]
        thread["thread: Arc&lt;dyn ThreadService&gt;"]
        page["page: Option&lt;Arc&lt;dyn PageService&gt;&gt;"]
        answer["answer: Option&lt;Arc&lt;AnswerService&gt;&gt;"]
        context["context: Arc&lt;dyn ContextService&gt;"]
        license["license: Arc&lt;dyn LicenseService&gt;"]
        setting["setting: Arc&lt;dyn SettingService&gt;"]
        user_group["user_group: Arc&lt;dyn UserGroupService&gt;"]
        access_policy["access_policy: Arc&lt;dyn AccessPolicyService&gt;"]
    end
    
    subgraph "ServiceLocator Trait"
        auth_method["auth() -> Arc&lt;dyn AuthenticationService&gt;"]
        chat_method["chat() -> Option&lt;Arc&lt;dyn ChatCompletionStream&gt;&gt;"]
        thread_method["thread() -> Arc&lt;dyn ThreadService&gt;"]
        context_method["context() -> Arc&lt;dyn ContextService&gt;"]
    end
    
    subgraph "Context Creation"
        juniper_context["Context struct<br/>claims: Option&lt;JWTPayload&gt;<br/>locator: Arc&lt;dyn ServiceLocator&gt;"]
    end
    
    db_conn --> ServerContext
    auth --> ServerContext
    thread --> ServerContext
    answer --> ServerContext
    
    ServerContext -->|implements| ServiceLocator
    ServiceLocator -->|used in| juniper_context
```

Sources: [ee/tabby-webserver/src/service/mod.rs:80-107](), [ee/tabby-schema/src/schema/mod.rs:102-126](), [ee/tabby-schema/src/schema/mod.rs:128-134]()

### Enterprise Service Architecture

```mermaid
graph TB
    subgraph "GraphQL Layer"
        Query["Query struct<br/>GraphQL queries"]
        Mutation["Mutation struct<br/>GraphQL mutations"]
        Subscription["Subscription struct<br/>GraphQL subscriptions"]
    end
    
    subgraph "Service Layer"
        AuthenticationService["AuthenticationService<br/>JWT, OAuth, LDAP"]
        ThreadService["ThreadService<br/>conversation management"]
        AnswerService["AnswerService<br/>RAG pipeline"]
        ContextService["ContextService<br/>source access control"]
        RepositoryService["RepositoryService<br/>Git repository management"]
        IntegrationService["IntegrationService<br/>GitHub/GitLab sync"]
    end
    
    subgraph "Data Access Layer"
        DbConn["DbConn<br/>SQLite connection pool"]
        UserDAO["users table"]
        ThreadDAO["threads table"]
        MessageDAO["thread_messages table"]
        RepositoryDAO["repositories table"]
    end
    
    Query --> AuthenticationService
    Query --> ThreadService
    Query --> ContextService
    Mutation --> AuthenticationService
    Mutation --> ThreadService
    Subscription --> AnswerService
    
    AuthenticationService --> DbConn
    ThreadService --> DbConn
    AnswerService --> ContextService
    AnswerService --> ThreadService
    
    DbConn --> UserDAO
    DbConn --> ThreadDAO
    DbConn --> MessageDAO
    DbConn --> RepositoryDAO
    
    ThreadService --> AnswerService
    RepositoryService --> IntegrationService
```

Sources: [ee/tabby-schema/src/schema/mod.rs:320-1296](), [ee/tabby-webserver/src/service/mod.rs:1-553]()

### Authentication and Authorization Flow

Enterprise edition uses JWT tokens with multiple authentication providers and enforces access policies:

```mermaid
graph TB
    subgraph "Authentication Methods"
        password["Password Login<br/>Argon2 hashing"]
        oauth["OAuth Providers<br/>OAUTH_GITHUB, OAUTH_GOOGLE, OAUTH_GITLAB"]
        ldap["LDAP Integration<br/>LdapCredential"]
    end
    
    subgraph "Token Management"
        access_token["JWT Access Token<br/>verify_access_token()"]
        refresh_token["Refresh Token<br/>stored in refresh_tokens table"]
        auth_token["Auth Token<br/>stored in users.auth_token"]
    end
    
    subgraph "Authorization"
        authorize_request["authorize_request(uri, headers)<br/>returns (bool, Option&lt;ID&gt;)"]
        check_admin["check_admin(ctx)<br/>validates user.is_admin"]
        check_user["check_user(ctx)<br/>validates JWT claims"]
        access_policy["AccessPolicy<br/>per-user permissions"]
    end
    
    password --> access_token
    oauth --> access_token
    ldap --> access_token
    
    access_token --> authorize_request
    refresh_token --> access_token
    auth_token --> authorize_request
    
    authorize_request --> check_user
    check_user --> check_admin
    check_admin --> access_policy
```

Sources: [ee/tabby-webserver/src/service/mod.rs:199-232](), [ee/tabby-schema/src/schema/mod.rs:215-262](), [ee/tabby-schema/graphql/schema.graphql:7-18]()

## GraphQL API Schema

The enterprise edition exposes a GraphQL API defined in [ee/tabby-schema/graphql/schema.graphql:1-1403](). The API is organized into queries, mutations, and subscriptions:

### GraphQL Entry Points

| Operation Type | Key Operations | Purpose |
|----------------|----------------|---------|
| `Query` | `me`, `users`, `threads`, `contextInfo` | Read operations for user data and system state |
| `Mutation` | `register`, `tokenAuth`, `createThreadAndRun`, `updateThreadMessage` | Create/update operations for users, threads, settings |
| `Subscription` | `createThreadAndRun`, `createThreadRun` | Real-time streaming for chat responses |

### GraphQL Types and Enums

The schema defines comprehensive types for enterprise features:

```mermaid
graph TB
    subgraph "Core Types"
        UserSecured["UserSecured<br/>id, email, name, isAdmin, authToken"]
        Thread["Thread<br/>id, userId, isEphemeral, createdAt"]
        Message["Message<br/>id, threadId, role, content, attachment"]
    end
    
    subgraph "Enum Types"
        AuthProviderKind["AuthProviderKind<br/>OAUTH_GITHUB, OAUTH_GOOGLE, OAUTH_GITLAB, LDAP"]
        Role["Role<br/>USER, ASSISTANT"]
        LicenseType["LicenseType<br/>COMMUNITY, TEAM, ENTERPRISE"]
    end
    
    subgraph "Input Types"
        CreateThreadAndRunInput["CreateThreadAndRunInput<br/>thread, options"]
        ThreadRunOptionsInput["ThreadRunOptionsInput<br/>modelName, docQuery, codeQuery"]
        MessageAttachmentInput["MessageAttachmentInput<br/>code attachments"]
    end
    
    subgraph "Union Types"
        ThreadRunItem["ThreadRunItem<br/>ThreadCreated | ThreadUserMessageCreated | ThreadAssistantMessageContentDelta"]
        MessageAttachmentDoc["MessageAttachmentDoc<br/>Web | Issue | Pull | Commit | Page | Ingested"]
    end
    
    CreateThreadAndRunInput --> Thread
    Thread --> Message
    Message --> MessageAttachmentDoc
    ThreadRunOptionsInput --> ThreadRunItem
```

Sources: [ee/tabby-schema/graphql/schema.graphql:1-100](), [ee/tabby-schema/graphql/schema.graphql:830-1403]()

## Thread and Answer Services

The enterprise edition provides advanced chat capabilities through the `ThreadService` and `AnswerService` implementations.

### Thread Service Implementation

The `ThreadServiceImpl` in [ee/tabby-webserver/src/service/thread.rs:22-115]() manages conversation state:

| Method | Signature | Purpose |
|--------|-----------|---------|
| `create()` | `async fn create(&self, user_id: &ID, input: &CreateThreadInput) -> Result<ID>` | Creates new ephemeral thread |
| `create_run()` | `async fn create_run(&self, user: &UserSecured, thread_id: &ID, options: &ThreadRunOptionsInput, ...) -> Result<ThreadRunStream>` | Starts answer generation |
| `append_user_message()` | `async fn append_user_message(&self, id: &ID, message: &CreateMessageInput) -> Result<()>` | Adds user message to thread |
| `get_thread_messages()` | `async fn get_thread_messages(&self, thread_id: &ID) -> Result<Vec<Message>>` | Retrieves conversation history |

### Answer Service RAG Pipeline

The `AnswerService` in [ee/tabby-webserver/src/service/answer.rs:39-327]() implements a Retrieval Augmented Generation pipeline:

```mermaid
graph TB
    subgraph "Answer Service Pipeline"
        input["answer(user, messages, options, user_attachment_input)"]
        
        subgraph "1. Code Context Collection"
            decide_need["pipeline_decide_need_codebase_context()<br/>determines if code context needed"]
            collect_files["collect_file_list()<br/>lists repository files"]
            collect_code["collect_relevant_code()<br/>searches code snippets"]
        end
        
        subgraph "2. Document Context Collection"
            collect_docs["collect_relevant_docs()<br/>searches documentation"]
            filter_sources["filter by source_ids<br/>access control"]
        end
        
        subgraph "3. Question Generation"
            generate_questions["generate_relevant_questions()<br/>pipeline_related_questions()"]
        end
        
        subgraph "4. LLM Request"
            build_prompt["convert_messages_to_chat_completion_request()<br/>formats chat history"]
            stream_response["chat.chat_stream(request)<br/>streams completion"]
        end
    end
    
    input --> decide_need
    decide_need -->|snippet=true| collect_code
    decide_need -->|fileList=true| collect_files
    input --> collect_docs
    collect_docs --> filter_sources
    input --> generate_questions
    collect_code --> build_prompt
    collect_docs --> build_prompt
    build_prompt --> stream_response
```

Sources: [ee/tabby-webserver/src/service/answer.rs:67-327]()

### Message Attachment Structure

Threads store rich attachments in the `MessageAttachment` struct with code and document context:

```mermaid
graph TB
    subgraph "MessageAttachment Structure"
        attachment["MessageAttachment"]
        
        subgraph "Code Attachments"
            client_code["client_code: Vec&lt;MessageAttachmentClientCode&gt;<br/>from IDE"]
            server_code["code: Vec&lt;MessageAttachmentCode&gt;<br/>from server search"]
            code_file_list["code_file_list: Option&lt;MessageAttachmentCodeFileList&gt;<br/>repository file listing"]
        end
        
        subgraph "Document Attachments"
            doc_web["MessageAttachmentWebDoc<br/>web search results"]
            doc_issue["MessageAttachmentIssueDoc<br/>GitHub/GitLab issues"]
            doc_pull["MessageAttachmentPullDoc<br/>pull requests"]
            doc_commit["MessageAttachmentCommitDoc<br/>commit messages"]
            doc_page["MessageAttachmentPageDoc<br/>documentation pages"]
        end
    end
    
    attachment --> client_code
    attachment --> server_code
    attachment --> code_file_list
    attachment --> doc_web
    attachment --> doc_issue
    attachment --> doc_pull
```

Sources: [ee/tabby-schema/src/schema/thread/types.rs:59-220](), [ee/tabby-db/src/attachment.rs:1-60]()

## Database Schema

The enterprise edition uses SQLite with the `DbConn` connection pool defined in [ee/tabby-db/src/lib.rs:75-79](). The schema includes tables for users, threads, repositories, and settings.

### Core Database Tables

| Table Name | Primary Key | Key Columns | Purpose |
|------------|-------------|-------------|---------|
| `users` | `id` | `email`, `password_encrypted`, `is_admin`, `auth_token`, `active` | User accounts and authentication |
| `threads` | `id` | `user_id`, `is_ephemeral`, `relevant_questions` | Conversation threads |
| `thread_messages` | `id` | `thread_id`, `role`, `content`, `attachment`, `code_source_id` | Messages in threads |
| `repositories` | `id` | `name`, `git_url` | Git repository configuration |
| `integrations` | `id` | `kind`, `display_name`, `access_token`, `synced` | GitHub/GitLab integrations |
| `oauth_credential` | `id` | `provider`, `client_id`, `client_secret` | OAuth provider credentials |
| `ldap_credential` | `id` | `host`, `port`, `bind_dn`, `user_filter` | LDAP server configuration |
| `user_groups` | `id` | `name` | User groups for access control |
| `user_group_memberships` | `id` | `user_group_id`, `user_id`, `is_group_admin` | Group membership relations |

Sources: [ee/tabby-db/schema/schema.sql:1-300]()

### Thread and Message Storage

The thread storage schema supports rich message attachments stored as JSON:

```mermaid
graph TB
    subgraph "threads table"
        thread_id["id: INTEGER PRIMARY KEY"]
        thread_user["user_id: INTEGER"]
        thread_ephemeral["is_ephemeral: BOOLEAN"]
        thread_questions["relevant_questions: JSON"]
    end
    
    subgraph "thread_messages table"
        msg_id["id: INTEGER PRIMARY KEY"]
        msg_thread["thread_id: INTEGER<br/>FOREIGN KEY -> threads.id"]
        msg_role["role: TEXT<br/>'user' or 'assistant'"]
        msg_content["content: TEXT"]
        msg_attachment["attachment: BLOB<br/>JSON(Attachment)"]
        msg_code_source["code_source_id: TEXT<br/>nullable"]
    end
    
    subgraph "Attachment JSON Structure"
        att_code["code: Vec&lt;AttachmentCode&gt;"]
        att_client["client_code: Vec&lt;AttachmentClientCode&gt;"]
        att_doc["doc: Vec&lt;AttachmentDoc&gt;"]
        att_filelist["code_file_list: AttachmentCodeFileList"]
    end
    
    thread_id --> msg_thread
    msg_attachment --> att_code
    msg_attachment --> att_client
    msg_attachment --> att_doc
    msg_attachment --> att_filelist
```

Sources: [ee/tabby-db/src/threads.rs:13-41](), [ee/tabby-db/migrations/0042_add-file-list-attachment.up.sql:1-7]()

### Database Operations and DAO Pattern

The `DbConn` struct provides async methods for database operations:

```rust
// Key DbConn methods from ee/tabby-db/src/lib.rs and ee/tabby-db/src/threads.rs
impl DbConn {
    // Thread operations
    pub async fn create_thread(&self, user_id: i64, is_ephemeral: bool) -> Result<i64>
    pub async fn list_threads(&self, ids: Option<&[i64]>, user_id: Option<i64>, ...) -> Result<Vec<ThreadDAO>>
    
    // Message operations
    pub async fn create_thread_message(&self, thread_id: i64, role: &str, content: &str, ...) -> Result<i64>
    pub async fn list_thread_messages(&self, thread_id: i64, ...) -> Result<Vec<ThreadMessageDAO>>
    pub async fn append_thread_message_content(&self, message_id: i64, content: &str) -> Result<()>
    
    // User operations
    pub async fn create_user(&self, email: String, password_encrypted: Option<String>, ...) -> Result<i64>
    pub async fn get_user(&self, id: i64) -> Result<Option<UserDAO>>
    pub async fn verify_auth_token(&self, token: &str, requires_owner: bool) -> Result<i64>
}
```

Sources: [ee/tabby-db/src/threads.rs:44-201](), [ee/tabby-db/src/lib.rs:119-268]()

## Enterprise Features

The enterprise backend enables several advanced capabilities not available in the core open-source version:

- **Multi-user Authentication**: JWT, OAuth, LDAP integration with session management
- **Team Management**: User roles, permissions, and organizational structure
- **Repository Integration**: Automated syncing with GitHub, GitLab, and other Git providers  
- **Background Job System**: Scheduled tasks for indexing, cleanup, and data synchronization
- **Web-based Administration**: GraphQL API powering a React-based management interface
- **Rate Limiting**: Per-user API quotas and resource management
- **Enterprise Compliance**: Audit logging, user management, and security controls

The enterprise backend is designed to run alongside the core Tabby server, proxying standard API requests while adding enterprise-specific functionality through additional endpoints and background services.

Sources: [ee/tabby-webserver/Cargo.toml:8-65](), [ee/tabby-webserver/src/lib.rs:18-31]()

---

# Page: Authentication and Authorization

# Authentication and Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ee/tabby-db/src/repositories.rs](ee/tabby-db/src/repositories.rs)
- [ee/tabby-db/src/users.rs](ee/tabby-db/src/users.rs)
- [ee/tabby-webserver/Cargo.toml](ee/tabby-webserver/Cargo.toml)
- [ee/tabby-webserver/src/lib.rs](ee/tabby-webserver/src/lib.rs)
- [ee/tabby-webserver/src/service/auth.rs](ee/tabby-webserver/src/service/auth.rs)

</details>



## Purpose and Scope

The Authentication and Authorization system provides comprehensive user authentication, JWT/OAuth/LDAP integration, and user management for Tabby's enterprise features. The core implementation is centered around the `AuthenticationServiceImpl` struct which implements the `AuthenticationService` trait, coordinating authentication methods, user lifecycle management, and authorization policies.

For information about the GraphQL API that exposes these features, see [GraphQL API and Database Operations](4.2). For details about background job processing related to user management, see [Background Jobs and Indexing](4.4).

## AuthenticationService Implementation

The authentication system is built around the `AuthenticationService` trait implemented by `AuthenticationServiceImpl`. This service coordinates multiple authentication methods, user management operations, and authorization policies.

### Core Service Structure

The `AuthenticationServiceImpl` struct contains the following dependencies:

| Field | Type | Purpose |
|-------|------|---------|
| `db` | `DbConn` | Database operations |
| `mail` | `Arc<dyn EmailService>` | Email notifications |
| `license` | `Arc<dyn LicenseService>` | License validation |
| `setting` | `Arc<dyn SettingService>` | Configuration access |
| `impersonate_user` | `Option<ImpersonateUserCredential>` | Debug/dev impersonation |

### Authentication Service Architecture

**Diagram: AuthenticationServiceImpl Method Organization**

```mermaid
graph TB
    subgraph "Core Implementation"
        AuthImpl["AuthenticationServiceImpl<br/>(ee/tabby-webserver/src/service/auth.rs:48-54)"]
        CreateFn["create()<br/>Factory function"]
    end
    
    subgraph "Authentication Methods"
        TokenAuth["token_auth()<br/>Password login"]
        TokenAuthLdap["token_auth_ldap()<br/>LDAP login"]
        OAuthMethod["oauth()<br/>OAuth login"]
        VerifyJWT["verify_access_token()<br/>JWT validation"]
        VerifyToken["verify_auth_token()<br/>UUID token validation"]
    end
    
    subgraph "User Lifecycle"
        Register["register()<br/>User creation"]
        GetUser["get_user()<br/>Fetch by ID"]
        GetByEmail["get_user_by_email()<br/>Fetch by email"]
        UpdatePass["update_user_password()<br/>Password change"]
        UpdateRole["update_user_role()<br/>Admin flag toggle"]
        UpdateActive["update_user_active()<br/>Enable/disable user"]
    end
    
    subgraph "Session Management"
        RefreshTokenFn["refresh_token()<br/>Token renewal"]
        LogoutAll["logout_all_sessions()<br/>Invalidate all tokens"]
        ResetAuthToken["reset_user_auth_token()<br/>Regenerate UUID token"]
    end
    
    subgraph "External Dependencies"
        DbConn["DbConn<br/>(tabby-db)"]
        EmailService["EmailService"]
        LicenseService["LicenseService"]
        SettingService["SettingService"]
        LdapClient["LdapClient<br/>(ldap module)"]
        OAuthClient["OAuthClient<br/>(oauth module)"]
    end
    
    CreateFn --> AuthImpl
    AuthImpl --> TokenAuth
    AuthImpl --> TokenAuthLdap
    AuthImpl --> OAuthMethod
    AuthImpl --> VerifyJWT
    AuthImpl --> VerifyToken
    AuthImpl --> Register
    AuthImpl --> GetUser
    AuthImpl --> GetByEmail
    AuthImpl --> UpdatePass
    AuthImpl --> UpdateRole
    AuthImpl --> UpdateActive
    AuthImpl --> RefreshTokenFn
    AuthImpl --> LogoutAll
    AuthImpl --> ResetAuthToken
    
    AuthImpl --> DbConn
    AuthImpl --> EmailService
    AuthImpl --> LicenseService
    AuthImpl --> SettingService
    TokenAuthLdap --> LdapClient
    OAuthMethod --> OAuthClient
```

Sources: [ee/tabby-webserver/src/service/auth.rs:48-91](), [ee/tabby-webserver/src/service/auth.rs:93-729]()

### JWT and Token Authentication Flow

**Diagram: Password Authentication and Token Refresh Sequence**

```mermaid
sequenceDiagram
    participant Client
    participant AuthImpl["AuthenticationServiceImpl"]
    participant JWT["jwt module<br/>generate_jwt()/validate_jwt()"]
    participant DbConn["DbConn"]
    participant PasswordUtils["password_verify()<br/>(auth.rs:866-873)"]
    
    Note over Client,DbConn: Password Authentication Flow (token_auth)
    Client->>AuthImpl: token_auth(email, password)
    AuthImpl->>DbConn: get_user_by_email(email)
    DbConn-->>AuthImpl: Option<UserDAO>
    AuthImpl->>PasswordUtils: password_verify(password, user.password_encrypted)
    PasswordUtils-->>AuthImpl: bool
    alt Password Invalid or User Inactive
        AuthImpl-->>Client: Error
    else Password Valid
        AuthImpl->>DbConn: create_refresh_token(user.id)
        DbConn-->>AuthImpl: refresh_token String
        AuthImpl->>JWT: generate_jwt(user.id.as_id())
        JWT-->>AuthImpl: access_token String
        AuthImpl-->>Client: TokenAuthResponse{access_token, refresh_token}
    end
    
    Note over Client,DbConn: Token Refresh Flow (refresh_token)
    Client->>AuthImpl: refresh_token(token)
    AuthImpl->>DbConn: get_refresh_token(token)
    DbConn-->>AuthImpl: Option<RefreshTokenDAO>
    alt Token Expired or Invalid
        AuthImpl-->>Client: Error
    else Token Valid
        AuthImpl->>DbConn: get_user(refresh_token.user_id)
        DbConn-->>AuthImpl: Option<UserDAO>
        AuthImpl->>DbConn: renew_refresh_token(id, token)
        DbConn-->>AuthImpl: new_refresh_token String
        AuthImpl->>JWT: generate_jwt(user.id.as_id())
        JWT-->>AuthImpl: new_access_token String
        AuthImpl-->>Client: RefreshTokenResponse{access_token, refresh_token, expires_at}
    end
```

Sources: [ee/tabby-webserver/src/service/auth.rs:313-347](), [ee/tabby-webserver/src/service/auth.rs:388-416](), [ee/tabby-webserver/src/service/auth.rs:866-873](), [ee/tabby-webserver/src/jwt.rs]()

## User Management Operations

### User Registration Implementation

The `register()` method at [ee/tabby-webserver/src/service/auth.rs:95-151]() supports multiple registration mechanisms depending on system configuration and license requirements.

**Diagram: User Registration Flow**

```mermaid
flowchart TD
    RegStart["register(email, password,<br/>invitation_code, name)"]
    IsDemoMode{"is_demo_mode() &&<br/>is_admin_initialized()"}
    AdminInit["is_admin_initialized()"]
    CheckInvite["check_invitation()<br/>(auth.rs:831-856)"]
    EmailExists{"db.get_user_by_email(email)<br/>returns Some?"}
    PasswordHash["password_hash(password)<br/>(auth.rs:858-864)"]
    CreateUser["db.create_user() or<br/>db.create_user_with_invitation()<br/>(users.rs:50-77)"]
    CreateRefresh["db.create_refresh_token(id)<br/>(refresh_tokens.rs)"]
    GenJWT["generate_jwt(id.as_id())<br/>(jwt.rs)"]
    SendSignup["mail.send_signup(email)"]
    RegResponse["RegisterResponse::new<br/>(access_token, refresh_token)"]
    ErrorDemo["Error: Registering new users<br/>disabled in demo mode"]
    ErrorEmail["Error: Email already registered"]
    
    RegStart --> IsDemoMode
    IsDemoMode -->|Yes| ErrorDemo
    IsDemoMode -->|No| AdminInit
    AdminInit --> CheckInvite
    CheckInvite --> EmailExists
    EmailExists -->|Yes| ErrorEmail
    EmailExists -->|No| PasswordHash
    PasswordHash --> CreateUser
    CreateUser --> CreateRefresh
    CreateRefresh --> GenJWT
    GenJWT --> SendSignup
    SendSignup --> RegResponse
```

### User Data Models

The system uses two primary user representations:

**UserDAO (Database Layer)**
```rust
pub struct UserDAO {
    pub id: i64,
    pub email: String,
    pub name: Option<String>,
    pub password_encrypted: Option<String>,  // None for SSO users
    pub is_admin: bool,
    pub auth_token: String,
    pub active: bool,
    pub created_at: DateTime<Utc>,
    pub updated_at: DateTime<Utc>,
}
```

**UserSecured (Schema Layer)**
```rust
pub struct UserSecured {
    pub policy: AccessPolicy,
    pub id: ID,
    pub email: String,
    pub name: String,
    pub is_owner: bool,
    pub is_admin: bool,
    pub is_sso_user: bool,  // computed from password_encrypted.is_none()
    // ... other fields
}
```

Sources: [ee/tabby-webserver/src/service/auth.rs:95-151](), [ee/tabby-webserver/src/service/auth.rs:831-856](), [ee/tabby-db/src/users.rs:11-28](), [ee/tabby-webserver/src/service/mod.rs:495-517]()

## OAuth and LDAP Integration

### OAuth Provider Implementation

The system supports OAuth through the `OAuthProvider` enum with three providers defined in the schema.

**Diagram: OAuth Authentication Flow and Credential Management**

```mermaid
graph TB
    subgraph "OAuth Flow Implementation"
        OAuthMethod["oauth(code, provider)<br/>(auth.rs:561-582)"]
        NewClient["oauth::new_oauth_client()<br/>(oauth module)"]
        OAuthLogin["oauth_login()<br/>(auth.rs:753-775)"]
    end
    
    subgraph "OAuthClient Trait Methods"
        ExchangeToken["exchange_code_for_token(code)"]
        FetchEmail["fetch_user_email(access_token)"]
        FetchName["fetch_user_full_name(access_token)"]
    end
    
    subgraph "User Creation Helper"
        GetOrCreate["get_or_create_sso_user()<br/>(auth.rs:777-829)"]
        CreateRefreshToken["db.create_refresh_token(user_id)"]
        GenerateJWT["generate_jwt(user_id.as_id())"]
        ReturnOAuthResponse["OAuthResponse<br/>{access_token, refresh_token}"]
    end
    
    subgraph "OAuthProvider Enum"
        GitHub["OAuthProvider::Github"]
        Google["OAuthProvider::Google"] 
        GitLab["OAuthProvider::Gitlab"]
    end
    
    subgraph "Credential Management API"
        ReadCred["read_oauth_credential(provider)<br/>(auth.rs:584-596)"]
        UpdateCred["update_oauth_credential(input)<br/>(auth.rs:608-617)"]
        DeleteCred["delete_oauth_credential(provider)<br/>(auth.rs:619-624)"]
        CallbackURL["oauth_callback_url(provider)<br/>(auth.rs:598-606)"]
    end
    
    GitHub --> OAuthMethod
    Google --> OAuthMethod
    GitLab --> OAuthMethod
    
    OAuthMethod --> NewClient
    NewClient --> OAuthLogin
    OAuthLogin --> ExchangeToken
    ExchangeToken --> FetchEmail
    FetchEmail --> FetchName
    FetchName --> GetOrCreate
    GetOrCreate --> CreateRefreshToken
    CreateRefreshToken --> GenerateJWT
    GenerateJWT --> ReturnOAuthResponse
    
    ReadCred --> CallbackURL
    UpdateCred --> OAuthMethod
    DeleteCred --> OAuthMethod
```

### LDAP Authentication Implementation

LDAP integration is handled through `token_auth_ldap()` method at [ee/tabby-webserver/src/service/auth.rs:350-386]() with configurable parameters.

**Diagram: LDAP Authentication Flow**

```mermaid
graph TB
    subgraph "LDAP Authentication Entry Point"
        LdapAuth["token_auth_ldap(user_id, password)<br/>(auth.rs:350-386)"]
        ReadCredential["db.read_ldap_credential()<br/>Returns LdapCredentialDAO"]
        NewLdapClient["ldap::new_ldap_client()<br/>(ldap module)"]
        LdapLogin["ldap_login()<br/>(auth.rs:731-751)"]
    end
    
    subgraph "LdapClient Trait Operations"
        ValidateUser["client.validate(user_id, password)<br/>Binds to LDAP and searches"]
        GetUser["Returns LdapUser<br/>{email, name}"]
        GetOrCreateUser["get_or_create_sso_user()<br/>(auth.rs:777-829)"]
        CreateTokens["create_refresh_token()<br/>generate_jwt()"]
    end
    
    subgraph "LDAP Configuration Fields"
        Host["host: String, port: i64"]
        Encryption["encryption: String<br/>(none/starttls/ldaps)"]
        BindCredentials["bind_dn: String<br/>bind_password: String"]
        SearchParams["base_dn: String<br/>user_filter: String"]
        Attributes["email_attribute: String<br/>name_attribute: Option<String>"]
    end
    
    LdapAuth --> ReadCredential
    ReadCredential --> NewLdapClient
    NewLdapClient --> LdapLogin
    LdapLogin --> ValidateUser
    ValidateUser --> GetUser
    GetUser --> GetOrCreateUser
    GetOrCreateUser --> CreateTokens
    
    NewLdapClient -.uses.-> Host
    NewLdapClient -.uses.-> Encryption
    NewLdapClient -.uses.-> BindCredentials
    NewLdapClient -.uses.-> SearchParams
    NewLdapClient -.uses.-> Attributes
```

**LDAP Configuration Parameters:**

| Field | Type | Purpose |
|-------|------|---------|
| `host` | `String` | LDAP server hostname |
| `port` | `i32` | LDAP server port |
| `encryption` | `LdapEncryptionKind` | None, StartTls, or Ldaps |
| `bind_dn` | `String` | Service account DN |
| `bind_password` | `String` | Service account password |
| `base_dn` | `String` | Search base DN |
| `user_filter` | `String` | User search filter (e.g., `(uid=%s)`) |
| `email_attribute` | `String` | Email attribute name |
| `name_attribute` | `Option<String>` | Display name attribute |

Sources: [ee/tabby-webserver/src/service/auth.rs:561-582](), [ee/tabby-webserver/src/service/auth.rs:753-775](), [ee/tabby-webserver/src/service/auth.rs:350-386](), [ee/tabby-webserver/src/service/auth.rs:731-751]()

## Authorization and Access Control

### AccessPolicy Implementation

The `AccessPolicy` struct at [ee/tabby-schema/src/policy.rs:22-47]() provides fine-grained authorization checks. It's created through the `UserSecuredExt` trait implementation and attached to each `UserSecured` instance:

```rust
// Created in UserSecuredExt::new() (service/mod.rs:507)
policy: AccessPolicy::new(db, &id, val.is_admin)
```

**Diagram: AccessPolicy Structure and Methods**

```mermaid
graph TB
    subgraph "AccessPolicy Construction"
        Policy["AccessPolicy::new(db, user_id, is_admin)<br/>(policy.rs:22-47)"]
        DbField["db: DbConn<br/>Database connection"]
        UserIdField["user_id: ID<br/>Current user ID"]  
        IsAdminField["is_admin: bool<br/>Admin flag"]
    end
    
    subgraph "Thread Authorization Methods"
        CheckReadThread["check_read_thread(thread_id)<br/>Verify thread ownership"]
        CheckDeleteThread["check_delete_thread(thread_id)<br/>Verify can delete"]
        CheckUpdateThread["check_update_thread_persistence(thread_id)<br/>Verify can update"]
    end
    
    subgraph "Source Access Methods"
        CheckReadSource["check_read_source(source_id)<br/>Verify source access"]
        CanAccessSourceId["can_access_source_id(source_id)<br/>Check user group membership"]
        AllowedCodeRepo["allowed_code_repository()<br/>List accessible repos"]
    end
    
    subgraph "User Group Authorization"
        CheckUpsertMembership["check_upsert_user_group_membership(input)<br/>Verify can add members"]
        CheckDeleteMembership["check_delete_user_group_membership()<br/>Verify can remove members"]
    end
    
    subgraph "Other Authorization Methods"
        CheckReadAnalytic["check_read_analytic(user_ids)<br/>Verify analytics access"]
        CheckUpdatePage["check_update_page(page_id)<br/>Verify page edit access"]
        RewriteTag["rewrite_tag(content)<br/>Filter based on access"]
    end
    
    Policy --> DbField
    Policy --> UserIdField
    Policy --> IsAdminField
    
    Policy --> CheckReadThread
    Policy --> CheckDeleteThread
    Policy --> CheckUpdateThread
    Policy --> CheckReadSource
    Policy --> CanAccessSourceId
    Policy --> AllowedCodeRepo
    Policy --> CheckReadAnalytic
    Policy --> CheckUpdatePage
    Policy --> CheckUpsertMembership
    Policy --> CheckDeleteMembership
    Policy --> RewriteTag
```

### User Groups and Source Access Control

User groups control access to specific source repositories through database tables. The system uses a many-to-many relationship model.

**Diagram: User Group Database Schema**

```mermaid
erDiagram
    user_groups {
        int id PK
        string name
        datetime created_at
        datetime updated_at
    }
    
    user_group_memberships {
        int id PK
        int user_id FK
        int user_group_id FK
        bool is_group_admin
        datetime created_at
        datetime updated_at
    }
    
    users {
        int id PK
        string email
        string name
        bool is_admin
        bool active
    }
    
    source_id_read_access_policies {
        string source_id PK
        int user_group_id FK
    }
    
    user_groups ||--o{ user_group_memberships : "contains"
    users ||--o{ user_group_memberships : "member_of"
    user_groups ||--o{ source_id_read_access_policies : "grants_access_to"
```

**Key User Group Operations:**

| Method | File Location | Purpose |
|--------|---------------|---------|
| `create_user_group(input)` | user_groups.rs | Creates new user group |
| `upsert_user_group_membership(input)` | user_groups.rs | Adds/updates group membership |
| `delete_user_group_membership(user_group_id, user_id)` | user_groups.rs | Removes membership |
| `grant_source_id_read_access(source_id, user_group_id)` | user_groups.rs | Grants repository access |
| `revoke_source_id_read_access(source_id, user_group_id)` | user_groups.rs | Revokes repository access |
| `list_source_id_read_access_policies(user_group_id)` | user_groups.rs | Lists all source access policies |

Sources: [ee/tabby-db/src/user_groups.rs](), [ee/tabby-schema/src/policy.rs:22-47]()

## Security Features

### Password Security

Passwords are hashed using Argon2id with the following implementation:

- Salt generation using `OsRng`
- Default Argon2 parameters (m=19456, t=2, p=1)
- Verification through constant-time comparison

Password validation enforces complexity requirements:
- 8-20 characters length
- At least one lowercase letter
- At least one uppercase letter  
- At least one numeric character
- At least one special character

Sources: [ee/tabby-webserver/src/service/auth.rs:858-873](), [ee/tabby-schema/src/schema/auth.rs:544-577]()

### Session Management

The system maintains three types of tokens for different authentication scenarios:

1. **Access Tokens (JWT)**: Short-lived JWT tokens for Web API authentication
2. **Refresh Tokens**: Long-lived database-backed tokens for token renewal
3. **Auth Tokens**: Persistent UUID-based tokens for IDE/plugin authentication

**Diagram: Token Types and Operations**

```mermaid
graph TB
    subgraph "Token Types and Storage"
        AccessToken["JWT Access Token<br/>(in-memory, expires quickly)"]
        RefreshToken["Database Refresh Token<br/>(refresh_tokens table)"] 
        AuthToken["UUID Auth Token<br/>(users.auth_token column)"]
    end
    
    subgraph "Token Operations"
        Generate["generate_jwt()<br/>(jwt.rs)"]
        Validate["validate_jwt()<br/>(jwt.rs)"]
        Refresh["refresh_token()<br/>(auth.rs:388-416)"]
        Reset["reset_user_auth_token()<br/>(users.rs:184-195)"]
        Verify["verify_auth_token()<br/>(users.rs:167-182)"]
        CreateRefresh["create_refresh_token()<br/>(refresh_tokens.rs)"]
    end
    
    subgraph "Use Cases"
        WebAPI["Web API/GraphQL Access<br/>Authorization: Bearer {jwt}"]
        TokenRenewal["Session Extension<br/>Using refresh_token"]
        IDEAccess["IDE/Plugin Access<br/>Authorization: Bearer {auth_token}"]
    end
    
    AccessToken --> Generate
    AccessToken --> Validate
    RefreshToken --> Refresh
    RefreshToken --> CreateRefresh
    AuthToken --> Reset
    AuthToken --> Verify
    
    AccessToken -.used by.-> WebAPI
    RefreshToken -.used by.-> TokenRenewal
    AuthToken -.used by.-> IDEAccess
```

Sources: [ee/tabby-webserver/src/service/auth.rs:388-416](), [ee/tabby-webserver/src/service/auth.rs:418-421](), [ee/tabby-db/src/users.rs:167-182](), [ee/tabby-db/src/users.rs:184-195](), [ee/tabby-db/src/users.rs:292-295]()

## Integration Points

### Database Dependencies

The authentication system heavily relies on database operations through `DbConn`:

| Operation Category | Key Methods | File Location |
|-------------------|-------------|---------------|
| User CRUD | `create_user()`, `get_user()`, `get_user_by_email()`, `update_user_password()` | users.rs:50-290 |
| User Status | `update_user_active()`, `update_user_role()`, `count_active_users()` | users.rs:197-282 |
| Token Management | `create_refresh_token()`, `get_refresh_token()`, `verify_auth_token()` | refresh_tokens.rs, users.rs:167-182 |
| Invitation System | `create_invitation()`, `get_invitation_by_code()`, `delete_invitation()` | invitations.rs |
| OAuth/LDAP | `read_oauth_credential()`, `update_oauth_credential()`, `read_ldap_credential()` | oauth_credentials.rs, ldap_credentials.rs |
| Group Management | `create_user_group()`, `upsert_user_group_membership()`, `list_user_groups()` | user_groups.rs |
| Password Reset | `create_password_reset()`, `verify_password_reset()` | password_resets.rs |

Sources: [ee/tabby-db/src/users.rs:49-290](), [ee/tabby-db/src/]()

### External Service Dependencies

The authentication service coordinates with several external services:

- **EmailService**: User signup notifications, password reset emails, invitations
- **LicenseService**: Seat limit enforcement for user creation and admin assignment
- **SettingService**: Security settings, network configuration, domain restrictions
- **LDAP/OAuth Clients**: External authentication provider integration

Sources: [ee/tabby-webserver/src/service/auth.rs:48-54]()

---

# Page: GraphQL API and Services

# GraphQL API and Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ee/tabby-db/migrations/0042_add-file-list-attachment.down.sql](ee/tabby-db/migrations/0042_add-file-list-attachment.down.sql)
- [ee/tabby-db/migrations/0042_add-file-list-attachment.up.sql](ee/tabby-db/migrations/0042_add-file-list-attachment.up.sql)
- [ee/tabby-db/schema.sqlite](ee/tabby-db/schema.sqlite)
- [ee/tabby-db/schema/schema.sql](ee/tabby-db/schema/schema.sql)
- [ee/tabby-db/schema/schema.svg](ee/tabby-db/schema/schema.svg)
- [ee/tabby-db/src/lib.rs](ee/tabby-db/src/lib.rs)
- [ee/tabby-db/src/threads.rs](ee/tabby-db/src/threads.rs)
- [ee/tabby-schema/graphql/schema.graphql](ee/tabby-schema/graphql/schema.graphql)
- [ee/tabby-schema/src/dao.rs](ee/tabby-schema/src/dao.rs)
- [ee/tabby-schema/src/schema/mod.rs](ee/tabby-schema/src/schema/mod.rs)
- [ee/tabby-schema/src/schema/thread.rs](ee/tabby-schema/src/schema/thread.rs)
- [ee/tabby-schema/src/schema/thread/inputs.rs](ee/tabby-schema/src/schema/thread/inputs.rs)
- [ee/tabby-schema/src/schema/thread/types.rs](ee/tabby-schema/src/schema/thread/types.rs)
- [ee/tabby-webserver/src/service/answer.rs](ee/tabby-webserver/src/service/answer.rs)
- [ee/tabby-webserver/src/service/answer/testutils/mod.rs](ee/tabby-webserver/src/service/answer/testutils/mod.rs)
- [ee/tabby-webserver/src/service/mod.rs](ee/tabby-webserver/src/service/mod.rs)
- [ee/tabby-webserver/src/service/snapshots/tabby_webserver__service__answer__tests__convert_messages_to_chat_completion_request.snap](ee/tabby-webserver/src/service/snapshots/tabby_webserver__service__answer__tests__convert_messages_to_chat_completion_request.snap)
- [ee/tabby-webserver/src/service/thread.rs](ee/tabby-webserver/src/service/thread.rs)
- [ee/tabby-webserver/src/webserver.rs](ee/tabby-webserver/src/webserver.rs)

</details>



This document details Tabby's enterprise GraphQL API architecture and service layer implementation. The GraphQL API is built using Juniper and serves as the primary interface for the web dashboard, providing enterprise features like user management, repository integration, and real-time chat streaming. The service layer uses a locator pattern for dependency injection, with `ServerContext` managing service lifecycle and the `Context` struct providing authentication and authorization.

## GraphQL Schema Overview

The GraphQL schema is defined in `schema.graphql` and implemented using Juniper with Rust types in `ee/tabby-schema/src/schema/mod.rs`. The schema provides the complete API surface for Tabby's enterprise features.

### Schema Structure and Root Types

#### Schema Root Types Definition

The schema defines three root operation types implemented as structs:

```rust
// Query is the entry point for all read operations
pub struct Query;

// Mutation handles all state-changing operations  
pub struct Mutation;

// Subscription provides real-time streaming for chat and page generation
pub struct Subscription;
```

The schema defines the following key type categories:

| Category | Examples | Purpose |
|----------|----------|---------|
| Enums | `AuthMethod`, `IntegrationKind`, `RepositoryKind`, `Role`, `EventKind`, `LicenseStatus` | Constrained values for type safety |
| Input Types | `CreateThreadInput`, `ThreadRunOptionsInput`, `CodeQueryInput`, `UpdateMessageInput` | Validated input for mutations |
| Object Types | `UserSecured`, `Thread`, `Message`, `Integration`, `Repository`, `JobRun` | Core domain entities |
| Union Types | `ThreadRunItem`, `MessageAttachmentDoc`, `AttachmentDoc` | Polymorphic return types |
| Interfaces | `User`, `ContextSource`, `ContextSourceId` | Shared contracts |

The schema uses custom scalars like `DateTime` (RFC 3339 compliant) for temporal values.

Sources: [ee/tabby-schema/graphql/schema.graphql:1-5](), [ee/tabby-schema/graphql/schema.graphql:7-127](), [ee/tabby-schema/graphql/schema.graphql:352-390](), [ee/tabby-schema/src/schema/mod.rs:319-320]()

### Schema Type Organization

#### Core Schema Types and Relationships

```mermaid
graph TB
    subgraph "Authentication & Users"
        User["User interface"]
        UserSecured["UserSecured type"]
        Invitation["Invitation type"]
        OAuthCredential["OAuthCredential type"]
        LdapCredential["LdapCredential type"]
    end
    
    subgraph "Repository Management"
        Repository["Repository type"]
        GitRepository["GitRepository type"]
        ProvidedRepository["ProvidedRepository type"]
        Integration["Integration type"]
        ContextSource["ContextSource interface"]
    end
    
    subgraph "Chat & Threads"
        Thread["Thread type"]
        Message["Message type"]
        ThreadRunItem["ThreadRunItem union"]
        MessageAttachment["MessageAttachment type"]
        MessageAttachmentDoc["MessageAttachmentDoc union"]
    end
    
    subgraph "Analytics & Jobs"
        JobRun["JobRun type"]
        CompletionStats["CompletionStats type"]
        ChatCompletionStats["ChatCompletionStats type"]
        UserEvent["UserEvent type"]
    end
    
    subgraph "Documents & Pages"
        Page["Page type"]
        PageSection["PageSection type"]
        PageRunItem["PageRunItem union"]
        CustomWebDocument["CustomWebDocument type"]
    end
    
    User --> UserSecured
    Repository --> ContextSource
    GitRepository --> ContextSource
    ProvidedRepository --> Integration
    Thread --> Message
    Message --> MessageAttachment
    MessageAttachment --> MessageAttachmentDoc
    Page --> PageSection
```

The schema uses interfaces like `User` and `ContextSource` to enable polymorphic queries. Union types like `ThreadRunItem` and `MessageAttachmentDoc` allow streaming different event types in subscriptions.

Sources: [ee/tabby-schema/graphql/schema.graphql:365-374](), [ee/tabby-schema/graphql/schema.graphql:352-363](), [ee/tabby-schema/graphql/schema.graphql:1387-1403]()
</old_str>

<old_str>
## Database Operations Architecture

The database layer uses SQLite with sqlx for type-safe operations. The `DbConn` struct provides connection pooling, caching, and migration management. Database operations follow a DAO pattern with automatic conversion to GraphQL schema types.

### Database Connection and Caching

#### DbConn Implementation Pattern

```mermaid
graph TB
    subgraph "DbConn Structure (lib.rs)"
        DbConn["DbConn struct"]
        SqlitePool["pool: Pool&lt;Sqlite&gt;"]
        DbCacheArc["cache: Arc&lt;DbCache&gt;"]
    end
    
    subgraph "DbCache Components"
        ActiveUserCache["active_user_count: Cache&lt;usize&gt;"]
        ActiveAdminCache["active_admin_count: Cache&lt;usize&gt;"]
        DailyStatsCache["daily_stats_in_past_year:<br/>TimedSizedCache"]
    end
    
    subgraph "Connection Configuration"
        WALMode["journal_mode: SqliteJournalMode::Wal"]
        ConnectionPool["max_connections: 64<br/>min_connections: 2<br/>acquire_timeout: 6s"]
        Backup["backup_db() before migrations"]
    end
    
    subgraph "DAO Operations"
        Users["users.rs - UserDAO operations"]
        Threads["threads.rs - ThreadDAO operations"]
        Integration["integrations.rs - IntegrationDAO"]
        JobRuns["job_runs.rs - JobRunDAO"]
    end
    
    DbConn --> SqlitePool
    DbConn --> DbCacheArc
    DbCacheArc --> ActiveUserCache
    DbCacheArc --> ActiveAdminCache
    DbCacheArc --> DailyStatsCache
    
    SqlitePool --> WALMode
    SqlitePool --> ConnectionPool
    DbConn --> Backup
    
    DbConn --> Users
    DbConn --> Threads
    DbConn --> Integration
    DbConn --> JobRuns
```

The `DbConn` uses WAL mode for better concurrency and implements `TimedSizedCache` with 20 entries and 3600-second lifespan for analytics queries. Connection pooling prevents database locks under high load.

Sources: [ee/tabby-db/src/lib.rs:75-79](), [ee/tabby-db/src/lib.rs:165-184](), [ee/tabby-db/src/lib.rs:68-73]()

### Database Schema and Operations

#### Core Tables and DAO Pattern

```mermaid
erDiagram
    users {
        integer id PK
        varchar email UK
        varchar auth_token UK
        boolean is_admin
        boolean active
        varchar password_encrypted
        blob avatar
        varchar name
        timestamp created_at
        timestamp updated_at
    }
    
    threads {
        integer id PK
        integer user_id FK
        boolean is_ephemeral
        json relevant_questions
        timestamp created_at
        timestamp updated_at
    }
    
    thread_messages {
        integer id PK
        integer thread_id FK
        varchar role
        text content
        varchar code_source_id
        json attachment
        timestamp created_at
        timestamp updated_at
    }
    
    integrations {
        integer id PK
        text kind
        text display_name
        text access_token
        text api_base
        boolean synced
        text error
        timestamp created_at
        timestamp updated_at
    }
    
    provided_repositories {
        integer id PK
        integer integration_id FK
        text vendor_id
        text name
        text git_url
        boolean active
        timestamp created_at
        timestamp updated_at
    }
    
    oauth_credential {
        integer id PK
        text provider UK
        varchar client_id
        varchar client_secret
        timestamp created_at
        timestamp updated_at
    }
    
    users ||--o{ threads : "user_id"
    threads ||--o{ thread_messages : "thread_id"
    integrations ||--o{ provided_repositories : "integration_id"
```

Database operations use sqlx macros like `query!`, `query_as!`, and `query_scalar!` for type safety. Complex JSON fields store structured data like message attachments and thread questions. The `make_pagination_query_with_condition()` function handles GraphQL pagination patterns.

Sources: [ee/tabby-db/schema/schema.sql:17-30](), [ee/tabby-db/src/lib.rs:81-117](), [ee/tabby-db/src/threads.rs:13-41]()
</old_str>
<new_str>
### GraphQL Operations

The schema defines comprehensive operations across three root types:

#### Query Operations

The `Query` type provides over 40 read operations organized by functional area:

| Category | Operations | Return Type | Authorization |
|----------|-----------|-------------|---------------|
| User & Auth | `me`, `users`, `invitations`, `authProviders` | `UserSecured`, `UserConnection`, `InvitationConnection` | User or Admin |
| Repository | `gitRepositories`, `repositoryList`, `repositorySearch`, `repositoryGrep` | `RepositoryConnection`, `Repository[]` | Policy-based |
| Integration | `integrations`, `integratedRepositories` | `IntegrationConnection`, `ProvidedRepositoryConnection` | Admin |
| Threads & Chat | `threads`, `myThreads`, `threadMessages` | `ThreadConnection`, `MessageConnection` | User ownership |
| Analytics | `dailyStats`, `chatDailyStats`, `userEvents`, `diskUsageStats` | `CompletionStats[]`, `UserEvent[]` | Admin/Self |
| Context | `contextInfo`, `ingestionStatus` | `ContextInfo`, `IngestionStats[]` | User |

#### Mutation Operations

The `Mutation` type provides over 60 state-changing operations:

| Category | Operations | Purpose |
|----------|-----------|---------|
| User Management | `register`, `createInvitation`, `updateUserRole`, `updateUserActive` | User lifecycle |
| Authentication | `tokenAuth`, `tokenAuthLdap`, `refreshToken`, `passwordChange`, `passwordReset` | Session management |
| Repository | `createGitRepository`, `updateGitRepository`, `deleteGitRepository` | Git repo CRUD |
| Integration | `createIntegration`, `updateIntegration`, `deleteIntegration` | External system integration |
| Thread | `deleteThread`, `setThreadPersisted`, `updateThreadMessage`, `deleteThreadMessagePair` | Chat management |
| Job | `triggerJobRun` | Background job execution |
| Settings | `updateEmailSetting`, `updateSecuritySetting`, `updateNetworkSetting` | Configuration |

#### Subscription Operations

The `Subscription` type provides real-time streaming operations:

```graphql
type Subscription {
  createThreadAndRun(input: CreateThreadAndRunInput!): ThreadRunItem!
  createThreadRun(input: CreateThreadRunInput!): ThreadRunItem!
  createPageRun(input: CreatePageRunInput!): PageRunItem!
  createThreadToPageRun(input: CreateThreadToPageRunInput!): PageRunItem!
  createPageSectionRun(input: CreatePageSectionRunInput!): SectionRunItem!
}
```

These subscriptions return union types (`ThreadRunItem`, `PageRunItem`, `SectionRunItem`) that allow streaming different event types as the operation progresses.

Sources: [ee/tabby-schema/graphql/schema.graphql:1093-1160](), [ee/tabby-schema/graphql/schema.graphql:830-897](), [ee/tabby-schema/graphql/schema.graphql:1236-1248]()

## Context and Authentication

The GraphQL API uses a `Context` struct that provides authentication state and access to services. Every resolver receives this context to validate permissions and access business logic.

### Context Implementation

#### Context Structure and Usage

```mermaid
graph TB
    subgraph "Context struct"
        ContextStruct["Context {<br/>claims: Option&lt;JWTPayload&gt;<br/>locator: Arc&lt;dyn ServiceLocator&gt;<br/>}"]
    end
    
    subgraph "JWTPayload"
        JWTFields["JWTPayload {<br/>sub: String (user_id)<br/>exp: i64<br/>is_generated_from_auth_token: bool<br/>}"]
    end
    
    subgraph "ServiceLocator trait"
        ServiceMethods["auth() -&gt; Arc&lt;dyn AuthenticationService&gt;<br/>worker() -&gt; Arc&lt;dyn WorkerService&gt;<br/>thread() -&gt; Arc&lt;dyn ThreadService&gt;<br/>repository() -&gt; Arc&lt;dyn RepositoryService&gt;<br/>integration() -&gt; Arc&lt;dyn IntegrationService&gt;<br/>...20+ service accessors"]
    end
    
    subgraph "Authentication Helpers"
        CheckClaims["check_claims(ctx)<br/>-&gt; Result&lt;&amp;JWTPayload&gt;"]
        CheckUser["check_user(ctx)<br/>-&gt; Result&lt;UserSecured&gt;"]
        CheckAdmin["check_admin(ctx)<br/>-&gt; Result&lt;()&gt;"]
        CheckAuthToken["check_user_allow_auth_token(ctx)<br/>-&gt; Result&lt;UserSecured&gt;"]
    end
    
    ContextStruct --> JWTFields
    ContextStruct --> ServiceMethods
    CheckClaims --> JWTFields
    CheckUser --> CheckClaims
    CheckAdmin --> CheckUser
    CheckAuthToken --> CheckClaims
```

The `Context` implements `juniper::Context` marker trait, allowing Juniper to pass it to all resolver functions. The authentication helpers validate JWT claims and enforce role-based access control.

Sources: [ee/tabby-schema/src/schema/mod.rs:128-134](), [ee/tabby-schema/src/schema/mod.rs:215-250]()

### Authentication Flow

#### JWT and Auth Token Validation

```mermaid
sequenceDiagram
    participant Client
    participant Resolver as "GraphQL Resolver"
    participant CheckUser as "check_user(ctx)"
    participant AuthService as "AuthenticationService"
    participant DbConn
    
    Client->>Resolver: "GraphQL request with Authorization header"
    
    alt JWT Token (Web UI)
        Resolver->>CheckUser: "Validate user"
        CheckUser->>AuthService: "verify_access_token(token)"
        AuthService->>AuthService: "JWT validation"
        AuthService-->>CheckUser: "JWTPayload"
        CheckUser->>AuthService: "get_user(user_id)"
        AuthService->>DbConn: "get_user(id)"
        DbConn-->>AuthService: "UserDAO"
        AuthService-->>CheckUser: "UserSecured with policy"
        CheckUser-->>Resolver: "UserSecured"
    else Auth Token (API/IDE)
        Resolver->>CheckUser: "Validate user"
        CheckUser->>AuthService: "verify_auth_token(token)"
        AuthService->>DbConn: "verify_auth_token(token, requires_owner)"
        DbConn-->>AuthService: "user_id"
        AuthService->>DbConn: "get_user(id)"
        DbConn-->>AuthService: "UserDAO"
        AuthService-->>CheckUser: "UserSecured with policy"
        CheckUser-->>Resolver: "UserSecured"
    end
    
    Resolver->>Resolver: "Execute resolver logic"
    Resolver->>Client: "GraphQL response"
```

The `check_user()` function rejects auth tokens for security-sensitive operations, while `check_user_allow_auth_token()` permits them for read-only API access. The `UserSecured` type includes an `AccessPolicy` for repository access control.

Sources: [ee/tabby-schema/src/schema/mod.rs:215-250](), [ee/tabby-webserver/src/service/mod.rs:199-232]()

## Service Locator Pattern

The GraphQL resolvers access business logic through the `ServiceLocator` trait, which provides dependency injection for all enterprise services. The `ServerContext` struct implements service lifecycle management and dependency wiring.

### ServerContext Architecture

#### Service Initialization and Dependencies

```mermaid
graph TB
    subgraph "ServerContext struct"
        ServerContextFields["ServerContext {<br/>db_conn: DbConn<br/>mail: Arc&lt;dyn EmailService&gt;<br/>embedding: Arc&lt;dyn EmbeddingService&gt;<br/>chat: Option&lt;Arc&lt;dyn ChatCompletionStream&gt;&gt;<br/>completion: Option&lt;Arc&lt;dyn CompletionStream&gt;&gt;<br/>auth: Arc&lt;dyn AuthenticationService&gt;<br/>notification: Arc&lt;dyn NotificationService&gt;<br/>license: Arc&lt;dyn LicenseService&gt;<br/>repository: Arc&lt;dyn RepositoryService&gt;<br/>integration: Arc&lt;dyn IntegrationService&gt;<br/>user_event: Arc&lt;dyn UserEventService&gt;<br/>ingestion: Arc&lt;dyn IngestionService&gt;<br/>job: Arc&lt;dyn JobService&gt;<br/>web_documents: Arc&lt;dyn WebDocumentService&gt;<br/>thread: Arc&lt;dyn ThreadService&gt;<br/>page: Option&lt;Arc&lt;dyn PageService&gt;&gt;<br/>context: Arc&lt;dyn ContextService&gt;<br/>user_group: Arc&lt;dyn UserGroupService&gt;<br/>access_policy: Arc&lt;dyn AccessPolicyService&gt;<br/>logger: Arc&lt;dyn EventLogger&gt;<br/>code: Arc&lt;dyn CodeSearch&gt;<br/>setting: Arc&lt;dyn SettingService&gt;<br/>user_rate_limiter: UserRateLimiter<br/>}"]
    end
    
    subgraph "Wrapping Layers"
        ArcServerContext["ArcServerContext(Arc&lt;ServerContext&gt;)"]
        ServiceLocatorImpl["impl ServiceLocator for ArcServerContext"]
    end
    
    subgraph "Service Creation Functions"
        NewAuthService["new_auth_service(db, mail, license, setting)"]
        ThreadCreate["thread::create(db, answer, auth, context)"]
        PageCreate["page::create(config, db, auth, chat, ...)"]
        BackgroundJobStart["background_job::start(...)"]
    end
    
    ServerContextFields --> ArcServerContext
    ArcServerContext --> ServiceLocatorImpl
    NewAuthService --> ServerContextFields
    ThreadCreate --> ServerContextFields
    PageCreate --> ServerContextFields
    BackgroundJobStart --> ServerContextFields
```

The `ServerContext::new()` async function orchestrates service initialization with proper dependency ordering. For example, `ThreadService` depends on `AnswerService`, which depends on `AuthenticationService` and `RetrievalService`.

Sources: [ee/tabby-webserver/src/service/mod.rs:80-107](), [ee/tabby-webserver/src/service/mod.rs:109-197]()

### ServiceLocator Trait

#### Service Access Methods

The `ServiceLocator` trait defines 25 accessor methods for retrieving service instances:

```rust
pub trait ServiceLocator: Send + Sync {
    fn auth(&self) -> Arc<dyn AuthenticationService>;
    fn worker(&self) -> Arc<dyn WorkerService>;
    fn code(&self) -> Arc<dyn CodeSearch>;
    fn chat(&self) -> Option<Arc<dyn ChatCompletionStream>>;
    fn completion(&self) -> Option<Arc<dyn CompletionStream>>;
    fn embedding(&self) -> Arc<dyn EmbeddingService>;
    fn logger(&self) -> Arc<dyn EventLogger>;
    fn ingestion(&self) -> Arc<dyn IngestionService>;
    fn job(&self) -> Arc<dyn JobService>;
    fn repository(&self) -> Arc<dyn RepositoryService>;
    fn integration(&self) -> Arc<dyn IntegrationService>;
    fn email(&self) -> Arc<dyn EmailService>;
    fn setting(&self) -> Arc<dyn SettingService>;
    fn license(&self) -> Arc<dyn LicenseService>;
    fn analytic(&self) -> Arc<dyn AnalyticService>;
    fn user_event(&self) -> Arc<dyn UserEventService>;
    fn web_documents(&self) -> Arc<dyn WebDocumentService>;
    fn thread(&self) -> Arc<dyn ThreadService>;
    fn page(&self) -> Option<Arc<dyn PageService>>;
    fn context(&self) -> Arc<dyn ContextService>;
    fn user_group(&self) -> Arc<dyn UserGroupService>;
    fn access_policy(&self) -> Arc<dyn AccessPolicyService>;
    fn notification(&self) -> Arc<dyn NotificationService>;
}
```

The implementation in `ArcServerContext` simply clones the `Arc` references from `ServerContext`, providing efficient shared access across all resolvers.

Sources: [ee/tabby-schema/src/schema/mod.rs:102-126](), [ee/tabby-webserver/src/service/mod.rs:313-405]()

### Service Creation Flow

#### Webserver Service Initialization

```mermaid
sequenceDiagram
    participant Webserver as "Webserver::attach()"
    participant CreateServiceLocator as "create_service_locator()"
    participant ServerContextNew as "ServerContext::new()"
    participant ServiceFactories as "Service Factory Functions"
    
    Webserver->>Webserver: "Create job service"
    Webserver->>Webserver: "Create integration service"
    Webserver->>Webserver: "Create repository service"
    Webserver->>Webserver: "Create web_documents service"
    Webserver->>Webserver: "Create ingestion service"
    Webserver->>Webserver: "Create context service"
    Webserver->>Webserver: "Create mail service"
    Webserver->>Webserver: "Create license service"
    Webserver->>Webserver: "Create setting service"
    Webserver->>Webserver: "Create auth service"
    Webserver->>Webserver: "Create retrieval service"
    Webserver->>Webserver: "Create answer service (if chat enabled)"
    Webserver->>Webserver: "Create embedding service"
    
    Webserver->>CreateServiceLocator: "Call with all services"
    CreateServiceLocator->>ServerContextNew: "Initialize ServerContext"
    
    ServerContextNew->>ServerContextNew: "Create user_event service"
    ServerContextNew->>ServerContextNew: "Create thread service"
    ServerContextNew->>ServerContextNew: "Create page service (if chat enabled)"
    ServerContextNew->>ServerContextNew: "Create user_group service"
    ServerContextNew->>ServerContextNew: "Create access_policy service"
    ServerContextNew->>ServerContextNew: "Create notification service"
    
    ServerContextNew->>ServiceFactories: "background_job::start(...)"
    ServiceFactories-->>ServerContextNew: "Background jobs running"
    
    ServerContextNew-->>CreateServiceLocator: "ServerContext"
    CreateServiceLocator-->>Webserver: "Arc&lt;dyn ServiceLocator&gt;"
```

The initialization process follows a specific order to satisfy dependencies. Core services like database, authentication, and licensing are created first, followed by domain services that depend on them.

Sources: [ee/tabby-webserver/src/webserver.rs:59-155](), [ee/tabby-webserver/src/service/mod.rs:407-450]()

## Core Service Implementations

The service layer implements domain logic through trait-based abstractions. Key services include `ThreadService` for chat management, `AnswerService` for AI response generation, and `RepositoryService` for code repository integration.

### ThreadService Implementation

#### Thread Management and Message Handling

The `ThreadServiceImpl` manages thread lifecycle and message persistence:

```rust
struct ThreadServiceImpl {
    db: DbConn,
    auth: Option<Arc<dyn AuthenticationService>>,
    answer: Option<Arc<AnswerService>>,
    context: Arc<dyn ContextService>,
}
```

Key operations:

| Method | Purpose | Database Operations |
|--------|---------|-------------------|
| `create(user_id, CreateThreadInput)` | Create new thread with initial message | `create_thread()`, `create_thread_message()` |
| `append_user_message(thread_id, CreateMessageInput)` | Add user message to thread | `create_thread_message(role='user')` |
| `create_run(user, thread_id, options)` | Start AI response generation | `get_thread_messages()`, `create_thread_message(role='assistant')`, streaming updates |
| `set_persisted(thread_id)` | Convert ephemeral to persisted | `update_thread_ephemeral(false)` |
| `update_thread_message(UpdateMessageInput)` | Edit message content | `update_thread_message_content()` |

The `create_run()` method orchestrates the AI response flow by delegating to `AnswerService` and streaming database updates as content is generated.

Sources: [ee/tabby-webserver/src/service/thread.rs:22-27](), [ee/tabby-webserver/src/service/thread.rs:118-268]()

### AnswerService Implementation

#### AI Response Generation with RAG

The `AnswerService` implements retrieval-augmented generation for chat responses:

```rust
pub struct AnswerService {
    logger: Arc<dyn EventLogger>,
    config: AnswerConfig,
    auth: Arc<dyn AuthenticationService>,
    chat: Arc<dyn ChatCompletionStream>,
    retrieval: Arc<RetrievalService>,
    context: Arc<dyn ContextService>,
}
```

#### Answer Generation Pipeline

```mermaid
sequenceDiagram
    participant ThreadService
    participant AnswerService
    participant RetrievalService
    participant ContextService
    participant ChatCompletionStream
    
    ThreadService->>AnswerService: "answer(user, messages, options)"
    
    AnswerService->>ContextService: "read(policy)"
    ContextService-->>AnswerService: "ContextInfo"
    
    alt Code Query Provided
        AnswerService->>RetrievalService: "find_repository(context, policy, code_query)"
        RetrievalService-->>AnswerService: "Repository"
        AnswerService->>RetrievalService: "collect_file_list(policy, repository, 300)"
        AnswerService->>RetrievalService: "collect_relevant_code(repository, query, params)"
        RetrievalService-->>AnswerService: "CodeSearchHit[]"
        AnswerService->>ThreadService: "ThreadAssistantMessageAttachmentsCodeFileList"
        AnswerService->>ThreadService: "ThreadAssistantMessageAttachmentsCode"
    end
    
    alt Doc Query Provided
        AnswerService->>RetrievalService: "collect_relevant_docs(context, doc_query)"
        RetrievalService-->>AnswerService: "DocSearchHit[]"
        AnswerService->>ThreadService: "ThreadAssistantMessageAttachmentsDoc"
    end
    
    opt Generate Relevant Questions
        AnswerService->>AnswerService: "generate_relevant_questions(attachment, content)"
        AnswerService->>ThreadService: "ThreadRelevantQuestions"
    end
    
    AnswerService->>ChatCompletionStream: "chat_stream(request)"
    
    loop Stream Response Chunks
        ChatCompletionStream-->>AnswerService: "ChatCompletionChunk"
        AnswerService->>ThreadService: "ThreadAssistantMessageContentDelta"
    end
    
    AnswerService->>ThreadService: "ThreadAssistantMessageCompleted"
```

The `answer()` method returns `BoxStream<'static, Result<ThreadRunItem>>` allowing incremental response streaming. The service collects context from code and documents before requesting LLM completion.

Sources: [ee/tabby-webserver/src/service/answer.rs:39-46](), [ee/tabby-webserver/src/service/answer.rs:67-265]()

## Thread and Message Streaming Architecture

The thread system implements real-time chat streaming through GraphQL subscriptions. The `ThreadServiceImpl` manages thread lifecycle while `AnswerService` handles AI response generation with code and document retrieval.

### Thread Streaming Implementation

#### ThreadService and Database Operations

```mermaid
sequenceDiagram
    participant GraphQL as "GraphQL Subscription<br/>(createThreadAndRun)"
    participant ThreadServiceImpl as "ThreadServiceImpl<br/>(thread.rs)"
    participant AnswerService as "AnswerService<br/>(answer.rs)"
    participant DbConn as "DbConn<br/>(threads.rs)"
    participant RetrievalService as "RetrievalService<br/>(retrieval.rs)"
    
    GraphQL->>ThreadServiceImpl: "create_run(user, thread_id, options)"
    ThreadServiceImpl->>DbConn: "get_thread_messages(thread_id)"
    ThreadServiceImpl->>DbConn: "create_thread_message(assistant, empty)"
    
    ThreadServiceImpl->>AnswerService: "answer(user, messages, options)"
    
    alt Code Query Provided
        AnswerService->>RetrievalService: "collect_relevant_code(repository, query)"
        RetrievalService-->>AnswerService: "CodeSearchHit[]"
        AnswerService->>ThreadServiceImpl: "ThreadAssistantMessageAttachmentsCode"
        ThreadServiceImpl->>DbConn: "update_thread_message_code_attachments(id, codes)"
    end
    
    alt Doc Query Provided
        AnswerService->>RetrievalService: "collect_relevant_docs(context, query)"
        RetrievalService-->>AnswerService: "DocSearchHit[]"
        AnswerService->>ThreadServiceImpl: "ThreadAssistantMessageAttachmentsDoc"
        ThreadServiceImpl->>DbConn: "update_thread_message_doc_attachments(id, docs)"
    end
    
    loop Streaming Response
        AnswerService->>ThreadServiceImpl: "ThreadAssistantMessageContentDelta"
        ThreadServiceImpl->>DbConn: "append_thread_message_content(id, delta)"
        ThreadServiceImpl->>GraphQL: "ThreadRunItem::ContentDelta"
    end
    
    AnswerService->>ThreadServiceImpl: "ThreadAssistantMessageCompleted"
    ThreadServiceImpl->>DbConn: "update_thread_message_attachment(id, full_attachment)"
    ThreadServiceImpl->>GraphQL: "ThreadRunItem::Completed"
```

The `ThreadRunItem` enum defines streaming events: `ThreadCreated`, `ThreadUserMessageCreated`, `ThreadAssistantMessageCreated`, `ThreadAssistantMessageContentDelta`, `ThreadAssistantMessageAttachmentsCode`, `ThreadAssistantMessageAttachmentsDoc`, `ThreadAssistantMessageCompleted`, and `ThreadRelevantQuestions`.

Sources: [ee/tabby-webserver/src/service/thread.rs:156-222](), [ee/tabby-webserver/src/service/answer.rs:67-265](), [ee/tabby-schema/src/schema/thread/types.rs:285-340]()

### Database Thread Operations

#### Thread and Message Database Pattern

```mermaid
graph TB
    subgraph "ThreadServiceImpl Methods (thread.rs)"
        CreateThread["create(user_id, CreateThreadInput)"]
        AppendMessage["append_user_message(thread_id, CreateMessageInput)"]
        CreateRun["create_run(user, thread_id, options)"]
        GetThreadMessages["get_thread_messages(thread_id)"]
        ToVecMessages["to_vec_messages(ThreadMessageDAO[])"]
    end
    
    subgraph "DbConn Thread Operations (threads.rs)"
        CreateThreadDB["create_thread(user_id, is_ephemeral)"]
        CreateMessageDB["create_thread_message(thread_id, role, content)"]
        UpdateContent["append_thread_message_content(id, content)"]
        UpdateCodeAttachments["update_thread_message_code_attachments()"]
        UpdateDocAttachments["update_thread_message_doc_attachments()"]
        UpdateRelevantQuestions["update_thread_relevant_questions()"]
    end
    
    subgraph "JSON Attachment Processing"
        AttachmentDeserialization["Json&lt;Attachment&gt; → MessageAttachment"]
        AuthorResolution["get_user(author_id) for docs"]
        TypeConversion["AttachmentDoc → MessageAttachmentDoc"]
    end
    
    CreateThread --> CreateThreadDB
    AppendMessage --> CreateMessageDB
    CreateRun --> GetThreadMessages
    GetThreadMessages --> ToVecMessages
    
    CreateRun --> UpdateContent
    CreateRun --> UpdateCodeAttachments
    CreateRun --> UpdateDocAttachments
    CreateRun --> UpdateRelevantQuestions
    
    ToVecMessages --> AttachmentDeserialization
    AttachmentDeserialization --> AuthorResolution
    AuthorResolution --> TypeConversion
```

The thread database operations handle JSON attachment fields and streaming updates. The `ThreadMessageDAO.attachment` field stores complex nested data, and the `to_message_attachment_docs()` method resolves user authors for issues, pulls, and commits.

Sources: [ee/tabby-webserver/src/service/thread.rs:29-114](), [ee/tabby-db/src/threads.rs:44-170](), [ee/tabby-webserver/src/service/thread.rs:84-114]()

## Thread and Message Management

The thread system represents the core chat functionality with support for code and document attachments:

### Thread Data Flow

#### Thread Creation and Message Streaming

```mermaid
sequenceDiagram
    participant Client
    participant GraphQLResolver as "GraphQL Subscription"
    participant ThreadServiceImpl as "ThreadServiceImpl"
    participant AnswerService
    participant DbConn
    participant RetrievalService
    
    Client->>GraphQLResolver: createThreadAndRun subscription
    GraphQLResolver->>ThreadServiceImpl: create_run()
    ThreadServiceImpl->>DbConn: create_thread()
    ThreadServiceImpl->>DbConn: create_thread_message() [User]
    ThreadServiceImpl->>DbConn: create_thread_message() [Assistant]
    
    ThreadServiceImpl->>AnswerService: answer()
    AnswerService->>RetrievalService: collect_relevant_code()
    AnswerService->>RetrievalService: collect_relevant_docs()
    
    loop Streaming Response
        AnswerService->>ThreadServiceImpl: ThreadRunItem variants
        
        alt ThreadAssistantMessageContentDelta
            ThreadServiceImpl->>DbConn: append_thread_message_content()
        else ThreadAssistantMessageAttachmentsCode
            ThreadServiceImpl->>DbConn: update_thread_message_code_attachments()
        else ThreadAssistantMessageAttachmentsDoc
            ThreadServiceImpl->>DbConn: update_thread_message_doc_attachments()
        else ThreadRelevantQuestions
            ThreadServiceImpl->>DbConn: update_thread_relevant_questions()
        end
        
        ThreadServiceImpl->>GraphQLResolver: ThreadRunItem
        GraphQLResolver->>Client: Subscription data
    end
    
    AnswerService->>ThreadServiceImpl: ThreadAssistantMessageCompleted
    ThreadServiceImpl->>GraphQLResolver: Completion
    GraphQLResolver->>Client: End stream
```

The `ThreadRunItem` union type supports multiple streaming events: `ThreadCreated`, `ThreadUserMessageCreated`, `ThreadAssistantMessageCreated`, `ThreadAssistantMessageContentDelta`, `ThreadAssistantMessageAttachmentsCode`, `ThreadAssistantMessageAttachmentsDoc`, and `ThreadAssistantMessageCompleted`.

Sources: [ee/tabby-webserver/src/service/thread.rs:156-268](), [ee/tabby-webserver/src/service/answer.rs:67-265](), [ee/tabby-schema/graphql/schema.graphql:1380-1386]()

## Integration with Background Services

The GraphQL API integrates with background job processing and repository management:

### Service Integration Architecture

```mermaid
graph TB
    subgraph "GraphQL API"
        Resolvers["GraphQL Resolvers"]
        ServiceLocator["ServiceLocator"]
    end
    
    subgraph "Background Services"
        JobService["JobService"]
        IntegrationService["IntegrationService"]
        RepositoryService["RepositoryService"]
        IngestionService["IngestionService"]
    end
    
    subgraph "External Systems"
        GitHubAPI["GitHub API"]
        GitLabAPI["GitLab API"]
        GitRepos["Git Repositories"]
    end
    
    Resolvers --> ServiceLocator
    ServiceLocator --> JobService
    ServiceLocator --> IntegrationService
    ServiceLocator --> RepositoryService
    ServiceLocator --> IngestionService
    
    IntegrationService --> GitHubAPI
    IntegrationService --> GitLabAPI
    RepositoryService --> GitRepos
    JobService --> IntegrationService
    JobService --> IngestionService
```

The system maintains integration status and syncs repository data through background jobs triggered via GraphQL mutations.

Sources: [ee/tabby-webserver/src/service/mod.rs:80-107](), [ee/tabby-webserver/src/webserver.rs:78-92]()

---

# Page: Thread and Answer Services

# Thread and Answer Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ee/tabby-db/migrations/0042_add-file-list-attachment.down.sql](ee/tabby-db/migrations/0042_add-file-list-attachment.down.sql)
- [ee/tabby-db/migrations/0042_add-file-list-attachment.up.sql](ee/tabby-db/migrations/0042_add-file-list-attachment.up.sql)
- [ee/tabby-db/schema.sqlite](ee/tabby-db/schema.sqlite)
- [ee/tabby-db/schema/schema.sql](ee/tabby-db/schema/schema.sql)
- [ee/tabby-db/schema/schema.svg](ee/tabby-db/schema/schema.svg)
- [ee/tabby-db/src/lib.rs](ee/tabby-db/src/lib.rs)
- [ee/tabby-db/src/threads.rs](ee/tabby-db/src/threads.rs)
- [ee/tabby-schema/graphql/schema.graphql](ee/tabby-schema/graphql/schema.graphql)
- [ee/tabby-schema/src/dao.rs](ee/tabby-schema/src/dao.rs)
- [ee/tabby-schema/src/schema/mod.rs](ee/tabby-schema/src/schema/mod.rs)
- [ee/tabby-schema/src/schema/thread.rs](ee/tabby-schema/src/schema/thread.rs)
- [ee/tabby-schema/src/schema/thread/inputs.rs](ee/tabby-schema/src/schema/thread/inputs.rs)
- [ee/tabby-schema/src/schema/thread/types.rs](ee/tabby-schema/src/schema/thread/types.rs)
- [ee/tabby-webserver/src/service/answer.rs](ee/tabby-webserver/src/service/answer.rs)
- [ee/tabby-webserver/src/service/answer/testutils/mod.rs](ee/tabby-webserver/src/service/answer/testutils/mod.rs)
- [ee/tabby-webserver/src/service/mod.rs](ee/tabby-webserver/src/service/mod.rs)
- [ee/tabby-webserver/src/service/snapshots/tabby_webserver__service__answer__tests__convert_messages_to_chat_completion_request.snap](ee/tabby-webserver/src/service/snapshots/tabby_webserver__service__answer__tests__convert_messages_to_chat_completion_request.snap)
- [ee/tabby-webserver/src/service/thread.rs](ee/tabby-webserver/src/service/thread.rs)
- [ee/tabby-webserver/src/webserver.rs](ee/tabby-webserver/src/webserver.rs)

</details>



This page documents the **Thread Service** and **Answer Service**, two closely coupled enterprise features that manage AI-powered chat conversations. The Thread Service handles thread and message persistence, while the Answer Service implements Retrieval Augmented Generation (RAG) to produce context-aware responses by searching code and documents.

For information about the GraphQL API layer that exposes these services, see [GraphQL API and Services](#4.2). For details on authentication and user management, see [Authentication and Authorization](#4.1). For database operations beyond threads, see [Database Schema and Operations](#4.4).

---

## System Overview

The Thread and Answer Services work together to provide conversational AI capabilities:

- **ThreadService**: Manages chat threads and messages, including creation, retrieval, updates, and message history
- **AnswerService**: Generates AI responses using RAG by collecting relevant code snippets and documentation before invoking the LLM

```mermaid
graph TB
    subgraph "Client Layer"
        GraphQL["GraphQL API<br/>createThreadAndRun<br/>createThreadRun"]
    end
    
    subgraph "Service Layer"
        ThreadSvc["ThreadServiceImpl"]
        AnswerSvc["AnswerService"]
        RetrievalSvc["RetrievalService"]
    end
    
    subgraph "Data Collection"
        CodeSearch["CodeSearch<br/>Tantivy Index"]
        DocSearch["DocSearch<br/>Document Index"]
        Serper["Serper API<br/>Web Search"]
    end
    
    subgraph "Inference"
        Chat["ChatCompletionStream<br/>llama.cpp / HTTP"]
    end
    
    subgraph "Storage"
        ThreadsTable[("threads table")]
        MessagesTable[("thread_messages table")]
    end
    
    GraphQL --> ThreadSvc
    ThreadSvc --> AnswerSvc
    ThreadSvc --> ThreadsTable
    ThreadSvc --> MessagesTable
    
    AnswerSvc --> RetrievalSvc
    AnswerSvc --> Chat
    
    RetrievalSvc --> CodeSearch
    RetrievalSvc --> DocSearch
    RetrievalSvc --> Serper
```

**Title**: Thread and Answer Service Architecture

Sources: [ee/tabby-webserver/src/service/thread.rs:1-350](), [ee/tabby-webserver/src/service/answer.rs:1-327](), [ee/tabby-webserver/src/service/mod.rs:131-136]()

---

## ThreadService Interface and Implementation

### Service Trait

The `ThreadService` trait defines the contract for thread management:

```mermaid
classDiagram
    class ThreadService {
        <<interface>>
        +create(user_id, input) ID
        +get(id) Option~Thread~
        +delete(id)
        +set_persisted(id)
        +list(ids, is_ephemeral, pagination) Vec~Thread~
        +list_owned(user_id, pagination) Vec~Thread~
        +create_run(user, id, options, attachment) ThreadRunStream
        +append_user_message(id, message)
        +update_thread_message(message)
        +list_thread_messages(thread_id, pagination) Vec~Message~
        +delete_thread_message_pair(thread_id, user_msg_id, assistant_msg_id)
    }
    
    class ThreadServiceImpl {
        -db: DbConn
        -auth: Arc~AuthenticationService~
        -answer: Arc~AnswerService~
        -context: Arc~ContextService~
        +get_thread_messages(thread_id) Vec~Message~
        +to_vec_messages(dao_messages) Vec~Message~
        +to_message_attachment_docs(thread_docs) Vec~MessageAttachmentDoc~
    }
    
    ThreadService <|.. ThreadServiceImpl
```

**Title**: ThreadService Class Structure

The `ThreadServiceImpl` struct at [ee/tabby-webserver/src/service/thread.rs:22-27]() implements this interface, holding references to:
- `db`: Database connection for persistence
- `auth`: Optional authentication service for user lookups
- `answer`: Optional answer service for generating responses
- `context`: Context service for repository access control

Sources: [ee/tabby-schema/src/schema/thread.rs:16-73](), [ee/tabby-webserver/src/service/thread.rs:22-27]()

### Thread Creation and Management

Threads are created through `create()` which inserts into the database and adds an initial user message:

```mermaid
sequenceDiagram
    participant Client
    participant ThreadSvc as ThreadServiceImpl
    participant DB as DbConn
    
    Client->>ThreadSvc: create(user_id, input)
    ThreadSvc->>DB: create_thread(user_id, is_ephemeral=true)
    DB-->>ThreadSvc: thread_id
    ThreadSvc->>DB: create_thread_message(thread_id, "user", content)
    DB-->>ThreadSvc: message_id
    ThreadSvc-->>Client: thread_id
```

**Title**: Thread Creation Flow

All new threads are created as ephemeral (`is_ephemeral=true`) at [ee/tabby-webserver/src/service/thread.rs:122-123](). They become persisted when `set_persisted()` is called, typically after the first successful response [ee/tabby-webserver/src/service/thread.rs:138-142]().

Sources: [ee/tabby-webserver/src/service/thread.rs:119-128](), [ee/tabby-db/src/threads.rs:44-54]()

### Message Storage and Attachment Handling

Messages are stored with rich attachments including code snippets, documents, and file lists. The `to_vec_messages()` method at [ee/tabby-webserver/src/service/thread.rs:38-82]() converts database records to schema types:

| DAO Field | Schema Type | Description |
|-----------|-------------|-------------|
| `role` | `Role` enum | User or Assistant |
| `content` | `String` | Message text content |
| `attachment` | `Json<Attachment>` | Code, docs, file lists |
| `code_source_id` | `Option<String>` | Repository context identifier |

The attachment structure supports multiple content types as shown at [ee/tabby-db/src/attachment.rs]():

```mermaid
graph LR
    Attachment --> Code["Vec<AttachmentCode>"]
    Attachment --> ClientCode["Vec<AttachmentClientCode>"]
    Attachment --> Doc["Vec<AttachmentDoc>"]
    Attachment --> FileList["Option<AttachmentCodeFileList>"]
    
    Doc --> WebDoc
    Doc --> IssueDoc
    Doc --> PullDoc
    Doc --> CommitDoc
    Doc --> PageDoc
    Doc --> IngestedDoc
```

**Title**: Message Attachment Structure

Sources: [ee/tabby-webserver/src/service/thread.rs:46-67](), [ee/tabby-db/src/attachment.rs:1-50](), [ee/tabby-schema/src/schema/thread/types.rs:59-74]()

---

## AnswerService and RAG Pipeline

### Service Architecture

The `AnswerService` orchestrates the RAG pipeline to generate context-aware responses:

```mermaid
graph TB
    AnswerSvc["AnswerService"]
    
    subgraph "Dependencies"
        Logger["EventLogger"]
        Config["AnswerConfig"]
        Auth["AuthenticationService"]
        Chat["ChatCompletionStream"]
        Retrieval["RetrievalService"]
        Context["ContextService"]
    end
    
    AnswerSvc --> Logger
    AnswerSvc --> Config
    AnswerSvc --> Auth
    AnswerSvc --> Chat
    AnswerSvc --> Retrieval
    AnswerSvc --> Context
```

**Title**: AnswerService Dependencies

The service is initialized at [ee/tabby-webserver/src/service/answer.rs:48-65]() with:
- `logger`: For telemetry events
- `config`: System prompt and model parameters
- `auth`: User lookups for document authors
- `chat`: LLM inference backend
- `retrieval`: Code and document search
- `context`: Repository access control

Sources: [ee/tabby-webserver/src/service/answer.rs:39-65](), [ee/tabby-webserver/src/webserver.rs:120-129]()

### RAG Pipeline Flow

The core `answer()` method at [ee/tabby-webserver/src/service/answer.rs:67-265]() implements a multi-stage pipeline:

```mermaid
sequenceDiagram
    participant User
    participant AnswerSvc as AnswerService
    participant Retrieval as RetrievalService
    participant Chat as ChatCompletionStream
    
    User->>AnswerSvc: answer(user, messages, options)
    
    Note over AnswerSvc: Stage 1: Code Context
    alt code_query provided
        AnswerSvc->>AnswerSvc: pipeline_decide_need_codebase_context()
        AnswerSvc-->>User: ThreadAssistantMessageReadingCode
        
        alt need file list
            AnswerSvc->>Retrieval: collect_file_list()
            Retrieval-->>AnswerSvc: file_list
            AnswerSvc-->>User: ThreadAssistantMessageAttachmentsCodeFileList
        end
        
        alt need snippets
            AnswerSvc->>Retrieval: collect_relevant_code()
            Retrieval-->>AnswerSvc: code hits
            AnswerSvc-->>User: ThreadAssistantMessageAttachmentsCode
        end
    end
    
    Note over AnswerSvc: Stage 2: Doc Context
    alt doc_query provided
        AnswerSvc-->>User: ThreadAssistantMessageReadingDoc
        AnswerSvc->>Retrieval: collect_relevant_docs()
        Retrieval-->>AnswerSvc: doc hits
        AnswerSvc-->>User: ThreadAssistantMessageAttachmentsDoc
    end
    
    Note over AnswerSvc: Stage 3: Related Questions
    alt generate_relevant_questions
        AnswerSvc->>AnswerSvc: generate_relevant_questions()
        AnswerSvc-->>User: ThreadRelevantQuestions
    end
    
    Note over AnswerSvc: Stage 4: LLM Generation
    AnswerSvc->>AnswerSvc: build chat completion request
    AnswerSvc->>Chat: chat_stream(request)
    loop stream chunks
        Chat-->>AnswerSvc: chunk
        AnswerSvc-->>User: ThreadAssistantMessageContentDelta
    end
    AnswerSvc-->>User: ThreadAssistantMessageCompleted
```

**Title**: Answer Generation Pipeline

Each stage emits events through the `ThreadRunStream` to enable real-time UI updates.

Sources: [ee/tabby-webserver/src/service/answer.rs:67-265](), [ee/tabby-webserver/src/service/answer.rs:86-260]()

### Context Collection

**Code Context Collection** at [ee/tabby-webserver/src/service/answer.rs:93-133]():

1. Determines if codebase context is needed using `pipeline_decide_need_codebase_context()` 
2. Optionally collects file list (max 300 files) if `need_codebase_context.file_list` is true
3. Collects code snippets using `RetrievalService.collect_relevant_code()` with:
   - Dual search (BM25 + embedding)
   - RRF score merging
   - Configurable parameters from `config.code_search_params`

**Document Context Collection** at [ee/tabby-webserver/src/service/answer.rs:136-173]():

1. Filters `source_ids` by user access permissions
2. Calls `RetrievalService.collect_relevant_docs()` 
3. Looks up document authors via `AuthenticationService`
4. Converts to `MessageAttachmentDoc` types

Sources: [ee/tabby-webserver/src/service/answer.rs:93-173]()

### Prompt Building

The system builds chat completion requests by:

1. Converting historical messages with `convert_messages_to_chat_completion_request()` at [ee/tabby-webserver/src/service/utils.rs:1-100]()
2. Adding the current user message with `convert_user_message_to_chat_completion_request()` 
3. Including system prompt from `config.system_prompt`
4. Formatting code snippets as markdown code blocks with citations
5. Formatting documents with citation markers

Example prompt structure from test snapshots at [ee/tabby-webserver/src/service/snapshots/tabby_webserver__service__answer__tests__convert_messages_to_chat_completion_request.snap:6-9]():

```
You are given a user question, and please write clean, concise and accurate answer...
Here is the list of files in the workspace available for reference:
client.py
server.py

Here are the set of contexts:
[[citation:1]]
```
This is an example
```
[[citation:2]]
```python title="server.py"
print('Hello, server!')
```
```

Sources: [ee/tabby-webserver/src/service/answer.rs:194-214](), [ee/tabby-webserver/src/service/utils.rs]()

---

## Database Schema

### Thread Storage

The `threads` table at [ee/tabby-db/schema/schema.sql:259-267]():

| Column | Type | Description |
|--------|------|-------------|
| `id` | INTEGER PK | Thread identifier |
| `user_id` | INTEGER FK | Owner user ID |
| `is_ephemeral` | BOOLEAN | Whether thread is temporary |
| `relevant_questions` | JSON | AI-generated follow-up questions |
| `created_at` | TIMESTAMP | Creation time |
| `updated_at` | TIMESTAMP | Last modification time |

The `thread_messages` table at [ee/tabby-db/schema/schema.sql:268-279]():

| Column | Type | Description |
|--------|------|-------------|
| `id` | INTEGER PK | Message identifier |
| `thread_id` | INTEGER FK | Parent thread ID |
| `role` | TEXT | "user" or "assistant" |
| `content` | TEXT | Message text content |
| `attachment` | JSON | Code/doc attachments |
| `code_source_id` | TEXT | Repository source identifier |
| `created_at` | TIMESTAMP | Creation time |
| `updated_at` | TIMESTAMP | Last modification time |

```mermaid
erDiagram
    users ||--o{ threads : "owns"
    threads ||--o{ thread_messages : "contains"
    
    users {
        INTEGER id PK
        VARCHAR email
        BOOLEAN is_admin
        BOOLEAN active
    }
    
    threads {
        INTEGER id PK
        INTEGER user_id FK
        BOOLEAN is_ephemeral
        JSON relevant_questions
        TIMESTAMP created_at
        TIMESTAMP updated_at
    }
    
    thread_messages {
        INTEGER id PK
        INTEGER thread_id FK
        TEXT role
        TEXT content
        JSON attachment
        TEXT code_source_id
        TIMESTAMP created_at
        TIMESTAMP updated_at
    }
```

**Title**: Thread Database Schema

Sources: [ee/tabby-db/schema/schema.sql:259-279](), [ee/tabby-db/src/threads.rs:14-41]()

### Attachment Storage

Attachments are stored as JSON blobs in the `attachment` column, added in migration [ee/tabby-db/migrations/0042_add-file-list-attachment.up.sql:1-7]():

```sql
ALTER TABLE thread_messages
  ADD attachment BLOB NOT NULL DEFAULT '{}';
```

The migration consolidates three legacy columns (`code_attachments`, `client_code_attachments`, `doc_attachments`) into a unified structure.

The `Attachment` struct at [ee/tabby-db/src/attachment.rs:10-24]() defines:

```rust
pub struct Attachment {
    pub code: Option<Vec<AttachmentCode>>,
    pub client_code: Option<Vec<AttachmentClientCode>>,
    pub doc: Option<Vec<AttachmentDoc>>,
    pub code_file_list: Option<AttachmentCodeFileList>,
}
```

Sources: [ee/tabby-db/migrations/0042_add-file-list-attachment.up.sql](), [ee/tabby-db/src/attachment.rs:10-24]()

---

## Message Creation and Update Operations

### Database Layer Operations

The `DbConn` provides low-level operations at [ee/tabby-db/src/threads.rs]():

**Create operations:**
- `create_thread(user_id, is_ephemeral)` at line 44: Inserts new thread
- `create_thread_message(thread_id, role, content, ...)` at line 181: Inserts message with optional attachments

**Update operations:**
- `update_thread_ephemeral(id, is_ephemeral)` at line 149: Converts ephemeral to persisted
- `update_thread_message_content(thread_id, message_id, content)` at line 239: Updates message text
- `append_thread_message_content(message_id, content)` at line 250: Appends to existing content (for streaming)
- `update_thread_message_code_source_id(message_id, source_id)` at line 266: Sets repository context

**Attachment updates:**
- `update_thread_message_code_attachment()` at line 277
- `update_thread_message_client_code_attachment()` at line 296
- `update_thread_message_doc_attachment()` at line 315
- `update_thread_message_code_file_list_attachment()` at line 334

These allow incremental attachment building during response generation.

Sources: [ee/tabby-db/src/threads.rs:44-370]()

### Service Layer Operations

The `ThreadServiceImpl` wraps database operations with business logic:

**Message creation** at [ee/tabby-webserver/src/service/thread.rs:246-260]():

```rust
async fn append_user_message(&self, id: &ID, message: &CreateMessageInput) {
    let client_code = message.attachments.as_ref().map(|x| &x.code[..]);
    self.db.create_thread_message(
        id.as_rowid()?,
        Role::User.as_enum_str(),
        &message.content,
        client_code,
        None, // code attachment
        None, // doc attachment
        false // not code source complete
    ).await?;
}
```

**Message updates** at [ee/tabby-webserver/src/service/thread.rs:145-154]() enforce thread ownership and message pairing rules.

Sources: [ee/tabby-webserver/src/service/thread.rs:145-260]()

---

## Streaming Response Flow

### GraphQL Subscription

The thread run is exposed via GraphQL subscription at [ee/tabby-schema/graphql/schema.graphql:1237-1238]():

```graphql
type Subscription {
  createThreadAndRun(input: CreateThreadAndRunInput!): ThreadRunItem!
  createThreadRun(input: CreateThreadRunInput!): ThreadRunItem!
}
```

The `ThreadRunItem` union type defines all possible stream events:

```mermaid
graph TD
    ThreadRunItem --> ThreadCreated
    ThreadRunItem --> ThreadRelevantQuestions
    ThreadRunItem --> ThreadUserMessageCreated
    ThreadRunItem --> ThreadAssistantMessageCreated
    ThreadRunItem --> ThreadAssistantMessageReadingCode
    ThreadRunItem --> ThreadAssistantMessageAttachmentsCodeFileList
    ThreadRunItem --> ThreadAssistantMessageAttachmentsCode
    ThreadRunItem --> ThreadAssistantMessageReadingDoc
    ThreadRunItem --> ThreadAssistantMessageAttachmentsDoc
    ThreadRunItem --> ThreadAssistantMessageContentDelta
    ThreadRunItem --> ThreadAssistantMessageCompleted
```

**Title**: ThreadRunItem Union Types

Sources: [ee/tabby-schema/graphql/schema.graphql:1397-1402](), [ee/tabby-schema/src/schema/thread/types.rs:240-340]()

### Stream Processing

The `create_run()` method at [ee/tabby-webserver/src/service/thread.rs:156-252]() orchestrates the streaming flow:

```mermaid
sequenceDiagram
    participant Client
    participant ThreadSvc as ThreadServiceImpl
    participant AnswerSvc as AnswerService
    participant DB as DbConn
    
    Client->>ThreadSvc: create_run(user, thread_id, options)
    ThreadSvc->>DB: get messages for thread
    DB-->>ThreadSvc: message history
    
    ThreadSvc->>DB: create_thread_message(assistant, "")
    DB-->>ThreadSvc: assistant_message_id
    
    ThreadSvc->>AnswerSvc: answer(user, messages, options)
    AnswerSvc-->>ThreadSvc: stream
    
    ThreadSvc-->>Client: ThreadCreated
    ThreadSvc-->>Client: ThreadUserMessageCreated
    ThreadSvc-->>Client: ThreadAssistantMessageCreated
    
    loop for each stream item
        AnswerSvc-->>ThreadSvc: ThreadRunItem
        
        alt ContentDelta
            ThreadSvc->>DB: append_thread_message_content()
        else AttachmentsCode
            ThreadSvc->>DB: update_thread_message_code_attachment()
        else AttachmentsDoc
            ThreadSvc->>DB: update_thread_message_doc_attachment()
        else AttachmentsCodeFileList
            ThreadSvc->>DB: update_thread_message_code_file_list_attachment()
        end
        
        ThreadSvc-->>Client: forward item
    end
    
    ThreadSvc-->>Client: stream complete
```

**Title**: Streaming Response Flow with Database Updates

The thread service intercepts specific stream events to update the database incrementally at [ee/tabby-webserver/src/service/thread.rs:222-240](). This enables:

1. Real-time UI updates as content streams
2. Resumable state if connection drops
3. Message history persistence for context

Sources: [ee/tabby-webserver/src/service/thread.rs:156-252](), [ee/tabby-webserver/src/service/thread.rs:211-250]()

---

## Integration with Other Services

### Service Initialization

The services are initialized in `ServerContext::new()` at [ee/tabby-webserver/src/service/mod.rs:109-197]():

```rust
let thread = Arc::new(thread::create(
    db_conn.clone(),
    answer.clone(),         // Optional: requires chat enabled
    Some(auth.clone()),     // For user lookups
    context.clone(),        // For access control
));
```

The thread service is registered in the service locator at [ee/tabby-webserver/src/service/mod.rs:386-388]():

```rust
fn thread(&self) -> Arc<dyn ThreadService> {
    self.0.thread.clone()
}
```

Sources: [ee/tabby-webserver/src/service/mod.rs:131-136](), [ee/tabby-webserver/src/service/mod.rs:386-388]()

### GraphQL Resolvers

The GraphQL layer at [ee/tabby-schema/src/schema/mod.rs]() exposes thread operations:

**Queries:**
- `threads(ids, isEphemeral, pagination)` at line 1142: List threads with filters
- `myThreads(pagination)` at line 1143: List user's own threads  
- `threadMessages(threadId, pagination)` at line 1149: Get message history

**Mutations:**
- `deleteThread(id)` at line 875: Delete thread and messages
- `setThreadPersisted(threadId)` at line 877: Convert ephemeral to persisted
- `updateThreadMessage(input)` at line 878: Edit message content
- `deleteThreadMessagePair(threadId, userMessageId, assistantMessageId)` at line 874: Remove Q&A pair

**Subscriptions:**
- `createThreadAndRun(input)` at line 1237: Create thread and start run
- `createThreadRun(input)` at line 1238: Add message and start run

Sources: [ee/tabby-schema/graphql/schema.graphql:873-878](), [ee/tabby-schema/graphql/schema.graphql:1142-1149](), [ee/tabby-schema/graphql/schema.graphql:1237-1238]()

### Access Control

Thread operations enforce ownership and access policies:

1. **Thread ownership**: Only the creating user can access ephemeral threads
2. **Repository access**: Code queries filtered by `user.policy` via `ContextService`
3. **Document access**: Source IDs validated against user permissions at [ee/tabby-webserver/src/service/answer.rs:137-142]()

The `code_source_id` field on messages tracks which repository context was used, enabling audit trails and permission checks.

Sources: [ee/tabby-webserver/src/service/thread.rs:195-202](), [ee/tabby-webserver/src/service/answer.rs:137-149]()

---

## Key Files Reference

| Path | Purpose |
|------|---------|
| [ee/tabby-schema/src/schema/thread.rs]() | `ThreadService` trait definition |
| [ee/tabby-webserver/src/service/thread.rs]() | `ThreadServiceImpl` implementation |
| [ee/tabby-webserver/src/service/answer.rs]() | `AnswerService` RAG pipeline |
| [ee/tabby-db/src/threads.rs]() | Database operations for threads |
| [ee/tabby-db/src/attachment.rs]() | Attachment data structures |
| [ee/tabby-schema/src/schema/thread/types.rs]() | GraphQL type definitions |
| [ee/tabby-schema/src/schema/thread/inputs.rs]() | GraphQL input types |
| [ee/tabby-schema/graphql/schema.graphql:1142-1149]() | Thread queries |
| [ee/tabby-schema/graphql/schema.graphql:1237-1238]() | Thread subscriptions |
| [ee/tabby-db/schema/schema.sql:259-279]() | Database schema |
| [ee/tabby-db/migrations/0042_add-file-list-attachment.up.sql]() | Attachment migration |

---

# Page: Database Schema and Operations

# Database Schema and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ee/tabby-db/migrations/0042_add-file-list-attachment.down.sql](ee/tabby-db/migrations/0042_add-file-list-attachment.down.sql)
- [ee/tabby-db/migrations/0042_add-file-list-attachment.up.sql](ee/tabby-db/migrations/0042_add-file-list-attachment.up.sql)
- [ee/tabby-db/schema.sqlite](ee/tabby-db/schema.sqlite)
- [ee/tabby-db/schema/schema.sql](ee/tabby-db/schema/schema.sql)
- [ee/tabby-db/schema/schema.svg](ee/tabby-db/schema/schema.svg)
- [ee/tabby-db/src/lib.rs](ee/tabby-db/src/lib.rs)
- [ee/tabby-db/src/threads.rs](ee/tabby-db/src/threads.rs)
- [ee/tabby-schema/graphql/schema.graphql](ee/tabby-schema/graphql/schema.graphql)
- [ee/tabby-schema/src/dao.rs](ee/tabby-schema/src/dao.rs)
- [ee/tabby-schema/src/schema/mod.rs](ee/tabby-schema/src/schema/mod.rs)
- [ee/tabby-schema/src/schema/thread.rs](ee/tabby-schema/src/schema/thread.rs)
- [ee/tabby-schema/src/schema/thread/inputs.rs](ee/tabby-schema/src/schema/thread/inputs.rs)
- [ee/tabby-schema/src/schema/thread/types.rs](ee/tabby-schema/src/schema/thread/types.rs)
- [ee/tabby-webserver/src/service/answer.rs](ee/tabby-webserver/src/service/answer.rs)
- [ee/tabby-webserver/src/service/answer/testutils/mod.rs](ee/tabby-webserver/src/service/answer/testutils/mod.rs)
- [ee/tabby-webserver/src/service/mod.rs](ee/tabby-webserver/src/service/mod.rs)
- [ee/tabby-webserver/src/service/snapshots/tabby_webserver__service__answer__tests__convert_messages_to_chat_completion_request.snap](ee/tabby-webserver/src/service/snapshots/tabby_webserver__service__answer__tests__convert_messages_to_chat_completion_request.snap)
- [ee/tabby-webserver/src/service/thread.rs](ee/tabby-webserver/src/service/thread.rs)
- [ee/tabby-webserver/src/webserver.rs](ee/tabby-webserver/src/webserver.rs)

</details>



## Purpose and Scope

This document describes the SQLite database schema used in Tabby's enterprise edition and the operations performed through the `DbConn` interface. It covers:
- Core database tables and their relationships
- Thread and message storage with JSON attachment handling
- User management and authentication infrastructure
- Repository, integration, and job tracking
- Database access patterns and the DAO layer
- Migration system and performance considerations

For information about GraphQL API schema and resolvers, see [GraphQL API and Services](#4.2). For authentication service implementation details, see [Authentication and Authorization](#4.1). For background job scheduling, see [Background Jobs and Indexing](#4.5).

## Database Connection and Initialization

### DbConn Structure

The `DbConn` struct is the primary interface for all database operations, wrapping a SQLite connection pool and caching layer.

**DbConn Architecture**

```mermaid
graph TB
    DbConn["DbConn"]
    SqlitePool["SqlitePool<br/>max: 64 connections<br/>min: 2 connections"]
    DbCache["DbCache"]
    
    DbConn --> SqlitePool
    DbConn --> DbCache
    
    Cache1["active_user_count:<br/>Cache&lt;usize&gt;"]
    Cache2["active_admin_count:<br/>Cache&lt;usize&gt;"]
    Cache3["daily_stats_in_past_year:<br/>TimedSizedCache"]
    
    DbCache --> Cache1
    DbCache --> Cache2
    DbCache --> Cache3
    
    WAL["WAL Mode<br/>journal_mode"]
    SqlitePool --> WAL
```

Sources: [ee/tabby-db/src/lib.rs:76-79](), [ee/tabby-db/src/lib.rs:68-73]()

### Initialization Flow

The database initialization process ensures proper setup, migration, and backup.

```mermaid
sequenceDiagram
    participant App
    participant DbConn
    participant SqlitePool
    participant Backup
    participant Migrations
    
    App->>DbConn: new(db_file)
    DbConn->>DbConn: create_dir_all(parent)
    DbConn->>SqlitePool: SqlitePoolOptions::new()<br/>WAL mode, 64 connections
    SqlitePool-->>DbConn: pool
    
    DbConn->>Backup: backup_db()
    Note over Backup: Creates db.backup-YYYYMMDD.sqlite<br/>if migrations needed
    
    DbConn->>Migrations: sqlx::migrate!().run()
    Note over Migrations: Apply pending migrations
    Migrations-->>DbConn: success
    
    DbConn->>DbConn: manual_users_active_migration()
    Note over DbConn: Legacy migration for<br/>users.active column
    
    DbConn-->>App: DbConn instance
```

Sources: [ee/tabby-db/src/lib.rs:165-249]()

The connection pool is configured with:
- **WAL (Write-Ahead Logging)** mode to reduce `SQLITE_BUSY` errors
- **64 max connections** for concurrent GraphQL queries
- **6 second acquire timeout** to prevent indefinite blocking
- **300 second idle timeout** to release unused connections
- **3600 second max lifetime** for periodic connection refresh

Sources: [ee/tabby-db/src/lib.rs:168-182]()

## Core Database Schema

### Schema Overview

The database consists of 20+ tables organized into functional domains. The complete schema is defined in SQL and visualized through ERD.

**High-Level Table Relationships**

```mermaid
erDiagram
    users ||--o{ threads : "owns"
    users ||--o{ thread_messages : "creates"
    users ||--o{ user_completions : "tracks"
    users ||--o{ user_events : "logs"
    users ||--o{ refresh_tokens : "has"
    users ||--o{ pages : "authors"
    
    threads ||--o{ thread_messages : "contains"
    
    pages ||--o{ page_sections : "contains"
    
    integrations ||--o{ provided_repositories : "provides"
    
    repositories }|--|| job_runs : "indexed_by"
    web_documents }|--|| job_runs : "crawled_by"
    integrations }|--|| job_runs : "synced_by"
    
    user_groups ||--o{ user_group_memberships : "has"
    users ||--o{ user_group_memberships : "member_of"
    user_groups ||--o{ user_group_source_id_read_access_policies : "grants"
```

Sources: [ee/tabby-db/schema/schema.sql](), [ee/tabby-db/schema/schema.svg]()

### Primary Tables

#### users Table

Stores user accounts with authentication credentials and metadata.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | INTEGER | PRIMARY KEY | User ID |
| `email` | VARCHAR(150) | UNIQUE, NOCASE | User email address |
| `password_encrypted` | VARCHAR(128) | NULL for SSO | Argon2 password hash |
| `is_admin` | BOOLEAN | DEFAULT 0 | Admin role flag |
| `auth_token` | VARCHAR(128) | UNIQUE | API authentication token |
| `active` | BOOLEAN | DEFAULT 1 | Account status |
| `avatar` | BLOB | NULL | User avatar image |
| `name` | VARCHAR(255) | NULL | Display name |
| `created_at` | TIMESTAMP | DEFAULT now | Account creation |
| `updated_at` | TIMESTAMP | DEFAULT now | Last update |

Sources: [ee/tabby-db/schema/schema.sql:17-30]()

#### threads Table

Stores chat conversation threads between users and the AI assistant.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | INTEGER | PRIMARY KEY | Thread ID |
| `user_id` | INTEGER | FK → users | Owner user ID |
| `is_ephemeral` | BOOLEAN | DEFAULT 1 | Temporary thread flag |
| `relevant_questions` | TEXT | JSON | Cached suggested questions |
| `created_at` | TIMESTAMP | DEFAULT now | Thread creation |
| `updated_at` | TIMESTAMP | DEFAULT now | Last message time |

Sources: [ee/tabby-db/schema/schema.sql:186-194]()

#### thread_messages Table

Stores individual messages within threads with rich JSON attachments.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | INTEGER | PRIMARY KEY | Message ID |
| `thread_id` | INTEGER | FK → threads | Parent thread |
| `role` | TEXT | 'User' or 'Assistant' | Message author role |
| `content` | TEXT | NOT NULL | Message text content |
| `code_source_id` | TEXT | NULL | Repository source identifier |
| `attachment` | BLOB | JSON, DEFAULT '{}' | Structured attachments |
| `created_at` | TIMESTAMP | DEFAULT now | Message creation |
| `updated_at` | TIMESTAMP | DEFAULT now | Last edit |

Sources: [ee/tabby-db/schema/schema.sql:196-207]()

## Thread and Message Storage

### Message Attachment Structure

Thread messages use a JSON-based attachment system stored in the `attachment` BLOB column. The structure supports multiple attachment types for rich context.

**Attachment Type Hierarchy**

```mermaid
graph TB
    Attachment["Attachment<br/>(JSON BLOB)"]
    
    Code["code:<br/>Vec&lt;AttachmentCode&gt;<br/>Server-side code snippets"]
    ClientCode["client_code:<br/>Vec&lt;AttachmentClientCode&gt;<br/>Client-provided code"]
    Doc["doc:<br/>Vec&lt;AttachmentDoc&gt;<br/>Document attachments"]
    FileList["code_file_list:<br/>AttachmentCodeFileList<br/>Repository file listing"]
    
    Attachment --> Code
    Attachment --> ClientCode
    Attachment --> Doc
    Attachment --> FileList
    
    AttachmentDoc["AttachmentDoc<br/>(enum)"]
    Web["Web:<br/>AttachmentWebDoc"]
    Issue["Issue:<br/>AttachmentIssueDoc"]
    Pull["Pull:<br/>AttachmentPullDoc"]
    Commit["Commit:<br/>AttachmentCommitDoc"]
    Page["Page:<br/>AttachmentPageDoc"]
    Ingested["Ingested:<br/>AttachmentIngestedDoc"]
    
    Doc --> AttachmentDoc
    AttachmentDoc --> Web
    AttachmentDoc --> Issue
    AttachmentDoc --> Pull
    AttachmentDoc --> Commit
    AttachmentDoc --> Page
    AttachmentDoc --> Ingested
```

Sources: [ee/tabby-db/src/attachment.rs](), [ee/tabby-schema/src/schema/thread/types.rs:59-74]()

### AttachmentCode Details

Code attachments capture complete context for code snippets including source location.

**AttachmentCode Fields**

```mermaid
classDiagram
    class AttachmentCode {
        +String git_url
        +Option~String~ commit
        +String filepath
        +String language
        +String content
        +Option~usize~ start_line
    }
    
    class AttachmentClientCode {
        +Option~String~ filepath
        +Option~usize~ start_line
        +String content
    }
    
    class AttachmentCodeFileList {
        +Vec~String~ file_list
        +bool truncated
    }
    
    class AttachmentDoc {
        <<enumeration>>
        Web
        Issue
        Pull
        Commit
        Page
        Ingested
    }
```

Sources: [ee/tabby-db/src/attachment.rs:17-65](), [ee/tabby-schema/src/schema/thread/types.rs:99-109]()

### Thread Database Operations

The `DbConn` provides comprehensive thread management through methods in the `threads.rs` module.

**Thread Creation and Message Flow**

```mermaid
sequenceDiagram
    participant Service as ThreadService
    participant DbConn
    participant SQLite as "SQLite DB"
    
    Service->>DbConn: create_thread(user_id, is_ephemeral)
    DbConn->>SQLite: INSERT INTO threads
    SQLite-->>DbConn: thread_id
    
    Service->>DbConn: create_thread_message(thread_id, role, content, ...)
    DbConn->>SQLite: INSERT INTO thread_messages<br/>attachment = '{}'
    SQLite-->>DbConn: message_id
    
    Service->>DbConn: update_thread_message_code_attachment(message_id, codes)
    DbConn->>SQLite: UPDATE thread_messages<br/>SET attachment = JSON_SET(attachment, '$.code', ?)
    
    Service->>DbConn: update_thread_message_doc_attachment(message_id, docs)
    DbConn->>SQLite: UPDATE thread_messages<br/>SET attachment = JSON_SET(attachment, '$.doc', ?)
    
    Service->>DbConn: append_thread_message_content(message_id, delta)
    DbConn->>SQLite: UPDATE thread_messages<br/>SET content = content || ?
```

Sources: [ee/tabby-db/src/threads.rs:44-343](), [ee/tabby-webserver/src/service/thread.rs:119-128]()

**Key Thread Operations**

| Method | Parameters | Purpose |
|--------|------------|---------|
| `create_thread` | `user_id, is_ephemeral` | Create new thread |
| `create_thread_message` | `thread_id, role, content, ...` | Add message to thread |
| `list_thread_messages` | `thread_id, limit, skip_id, backwards` | Query messages with pagination |
| `append_thread_message_content` | `message_id, delta` | Stream message content incrementally |
| `update_thread_message_code_attachment` | `message_id, codes` | Update code attachments JSON |
| `update_thread_message_doc_attachment` | `message_id, docs` | Update doc attachments JSON |
| `update_thread_message_code_file_list_attachment` | `message_id, file_list, truncated` | Update file list attachment |
| `update_thread_ephemeral` | `thread_id, is_ephemeral` | Convert ephemeral to persistent |
| `delete_thread` | `thread_id` | Delete thread and messages |

Sources: [ee/tabby-db/src/threads.rs:44-343]()

### Attachment Migration History

The attachment system evolved from separate columns to a unified JSON structure in migration `0042_add-file-list-attachment`.

**Migration SQL**

```sql
-- Add new unified attachment column
ALTER TABLE thread_messages
  ADD attachment BLOB NOT NULL DEFAULT '{}';

-- Migrate existing data to unified structure
UPDATE thread_messages 
  SET attachment = JSON_SET(attachment, '$.code', JSON(code_attachments)) 
  WHERE code_attachments IS NOT NULL;

UPDATE thread_messages 
  SET attachment = JSON_SET(attachment, '$.client_code', JSON(client_code_attachments)) 
  WHERE client_code_attachments IS NOT NULL;

UPDATE thread_messages 
  SET attachment = JSON_SET(attachment, '$.doc', JSON(doc_attachments)) 
  WHERE doc_attachments IS NOT NULL;
```

Sources: [ee/tabby-db/migrations/0042_add-file-list-attachment.up.sql:1-7]()

## DAO Layer and Type Conversions

### DAO to Schema Type Conversion

The DAO (Data Access Object) layer converts between database row types and GraphQL schema types. The conversion logic is centralized in the `dao.rs` module.

**Conversion Flow**

```mermaid
graph LR
    ThreadDAO["ThreadDAO<br/>(sqlx::FromRow)"]
    ThreadMessageDAO["ThreadMessageDAO<br/>(sqlx::FromRow)"]
    AttachmentDB["Json&lt;Attachment&gt;<br/>(sqlx decoded)"]
    
    Thread["thread::Thread<br/>(GraphQL type)"]
    Message["thread::Message<br/>(GraphQL type)"]
    MessageAttachment["MessageAttachment<br/>(GraphQL type)"]
    
    ThreadDAO -->|"into()"| Thread
    ThreadMessageDAO -->|"to_vec_messages()"| Message
    AttachmentDB -->|"from_thread_message_attachment_document()"| MessageAttachment
```

Sources: [ee/tabby-schema/src/dao.rs:239-415]()

### ThreadDAO to Thread Conversion

```mermaid
classDiagram
    class ThreadDAO {
        +i64 id
        +i64 user_id
        +bool is_ephemeral
        +Option~Json~ relevant_questions
        +DateTime~Utc~ created_at
        +DateTime~Utc~ updated_at
    }
    
    class Thread {
        +ID id
        +ID user_id
        +bool is_ephemeral
        +DateTime~Utc~ created_at
        +DateTime~Utc~ updated_at
    }
    
    ThreadDAO --|> Thread : "From trait"
```

The conversion uses the `AsID` trait to transform database row IDs (i64) into GraphQL IDs:

```rust
impl From<ThreadDAO> for thread::Thread {
    fn from(value: ThreadDAO) -> Self {
        Self {
            id: value.id.as_id(),
            user_id: value.user_id.as_id(),
            is_ephemeral: value.is_ephemeral,
            created_at: value.created_at,
            updated_at: value.updated_at,
        }
    }
}
```

Sources: [ee/tabby-schema/src/dao.rs:405-415](), [ee/tabby-db/src/threads.rs:13-21]()

### ThreadMessageDAO Processing

Thread messages require complex processing to handle attachments and resolve user references.

**Message Conversion Pipeline**

```mermaid
sequenceDiagram
    participant Service as ThreadServiceImpl
    participant DbConn
    participant DAO as to_vec_messages()
    participant Auth as AuthenticationService
    
    Service->>DbConn: list_thread_messages(thread_id)
    DbConn-->>Service: Vec&lt;ThreadMessageDAO&gt;
    
    Service->>DAO: to_vec_messages(messages)
    
    loop For each ThreadMessageDAO
        DAO->>DAO: Extract Json&lt;Attachment&gt;
        DAO->>DAO: Convert code: Vec&lt;AttachmentCode&gt;
        DAO->>DAO: Convert client_code: Vec&lt;AttachmentClientCode&gt;
        
        alt Has doc attachments
            loop For each AttachmentDoc
                alt Doc has author_user_id
                    DAO->>Auth: get_user(author_id)
                    Auth-->>DAO: UserValue
                end
                DAO->>DAO: from_thread_message_attachment_document(doc, author)
            end
        end
        
        DAO->>DAO: Build thread::Message with MessageAttachment
    end
    
    DAO-->>Service: Vec&lt;thread::Message&gt;
```

Sources: [ee/tabby-webserver/src/service/thread.rs:37-114]()

## User and Authentication Tables

### User Authentication Schema

User authentication data spans multiple tables for security, flexibility, and SSO support.

**Authentication Table Relationships**

```mermaid
erDiagram
    users {
        INTEGER id PK
        VARCHAR email UK
        VARCHAR password_encrypted NULL
        BOOLEAN is_admin
        VARCHAR auth_token UK
        BOOLEAN active
        BLOB avatar
        VARCHAR name
        TIMESTAMP created_at
        TIMESTAMP updated_at
    }
    
    refresh_tokens {
        INTEGER id PK
        INTEGER user_id FK
        VARCHAR token UK
        TIMESTAMP expires_at
        TIMESTAMP created_at
    }
    
    password_reset {
        INTEGER id PK
        INTEGER user_id FK
        VARCHAR code
        TIMESTAMP created_at
    }
    
    invitations {
        INTEGER id PK
        VARCHAR email UK
        VARCHAR code UK
        TIMESTAMP created_at
    }
    
    oauth_credential {
        INTEGER id PK
        TEXT provider UK
        VARCHAR client_id
        VARCHAR client_secret
        TIMESTAMP created_at
        TIMESTAMP updated_at
    }
    
    ldap_credential {
        INTEGER id PK
        VARCHAR host
        INTEGER port
        VARCHAR bind_dn
        VARCHAR bind_password
        VARCHAR base_dn
        VARCHAR user_filter
        TEXT encryption
        BOOLEAN skip_tls_verify
        VARCHAR email_attribute
        VARCHAR name_attribute
        TIMESTAMP created_at
        TIMESTAMP updated_at
    }
    
    users ||--o{ refresh_tokens : "has"
    users ||--o| password_reset : "requests"
```

Sources: [ee/tabby-db/schema/schema.sql:17-30](), [ee/tabby-db/schema/schema.sql:82-90](), [ee/tabby-db/schema/schema.sql:123-138]()

**Token Types and Purposes**

| Token Field | Table | Lifetime | Purpose |
|-------------|-------|----------|---------|
| `users.auth_token` | `users` | Permanent | Long-lived API token for programmatic access |
| `refresh_tokens.token` | `refresh_tokens` | Configurable | JWT refresh tokens for web sessions |
| `invitations.code` | `invitations` | Until used | One-time invitation codes for registration |
| `password_reset.code` | `password_reset` | Time-limited | Password reset verification codes |

Sources: [ee/tabby-db/schema/schema.sql:17-30](), [ee/tabby-db/schema/schema.sql:123-131]()

### User Group Access Control

User groups provide fine-grained access control to repositories and data sources through a policy-based system.

**User Group Architecture**

```mermaid
graph TB
    UserGroups["user_groups<br/>id, name"]
    Memberships["user_group_memberships<br/>user_group_id, user_id, is_group_admin"]
    Policies["user_group_source_id_read_access_policies<br/>user_group_id, source_id"]
    
    Users["users"]
    Sources["Sources<br/>(repositories, web_documents)"]
    
    UserGroups -->|"1:N"| Memberships
    Memberships -->|"N:1"| Users
    UserGroups -->|"1:N"| Policies
    Policies -->|"grants read access to"| Sources
```

**user_group_memberships**

| Column | Type | Description |
|--------|------|-------------|
| `user_group_id` | INTEGER FK | Group identifier |
| `user_id` | INTEGER FK | Member user ID |
| `is_group_admin` | BOOLEAN | Group management privilege |
| `created_at` | TIMESTAMP | Membership start time |
| `updated_at` | TIMESTAMP | Last modification |

**user_group_source_id_read_access_policies**

| Column | Type | Description |
|--------|------|-------------|
| `user_group_id` | INTEGER FK | Group identifier |
| `source_id` | TEXT | Repository or document source ID |
| `created_at` | TIMESTAMP | Policy creation time |
| `updated_at` | TIMESTAMP | Last modification |

Sources: [ee/tabby-db/schema/schema.sql:217-232]()

## Repository and Integration Tables

### Repository Management Schema

Three tables work together to manage code repositories: direct git repositories, third-party integrations, and repositories provided by integrations.

**Repository Table Relationships**

```mermaid
erDiagram
    repositories {
        INTEGER id PK
        VARCHAR name UK
        VARCHAR git_url UK
    }
    
    integrations {
        INTEGER id PK
        TEXT kind
        VARCHAR display_name
        VARCHAR access_token
        VARCHAR api_base
        BOOLEAN synced
        TEXT error
        TIMESTAMP created_at
        TIMESTAMP updated_at
    }
    
    provided_repositories {
        INTEGER id PK
        INTEGER integration_id FK
        VARCHAR vendor_id
        VARCHAR display_name
        VARCHAR git_url
        BOOLEAN active
        TIMESTAMP created_at
        TIMESTAMP updated_at
    }
    
    integrations ||--o{ provided_repositories : "provides"
```

Sources: [ee/tabby-db/schema/schema.sql:52-59](), [ee/tabby-db/schema/schema.sql:139-161]()

**Integration Kinds**

The `integrations.kind` field stores enum values:

| Kind | Description |
|------|-------------|
| `github` | GitHub.com cloud integration |
| `gitlab` | GitLab.com cloud integration |
| `github_self_hosted` | Self-hosted GitHub Enterprise |
| `gitlab_self_hosted` | Self-hosted GitLab instance |

Sources: [ee/tabby-schema/graphql/schema.graphql:45-50](), [ee/tabby-schema/src/dao.rs:169-178]()

### Job Runs and Indexing

Background jobs track repository indexing, integration synchronization, and document crawling. Each job run stores its command, output, and status.

**Job Run Relationships**

```mermaid
erDiagram
    job_runs {
        INTEGER id PK
        VARCHAR job
        TIMESTAMP start_ts
        TIMESTAMP started_at
        TIMESTAMP end_ts
        INTEGER exit_code
        TEXT stdout
        TEXT stderr
        TEXT command
        TIMESTAMP created_at
        TIMESTAMP updated_at
    }
    
    repositories }|..|| job_runs : "indexed_by"
    web_documents }|..|| job_runs : "crawled_by"
    integrations }|..|| job_runs : "synced_by"
```

**Job Types and Commands**

| Job Name | Command Format | Purpose |
|----------|----------------|---------|
| `scheduler_git` | `<repository_id>` or `<git_url>` | Index git repository contents |
| `scheduler_github_gitlab` | `<integration_id>` | Sync GitHub/GitLab integrations |
| `web_crawler` | `<web_document_id>` | Crawl and index web pages |

Sources: [ee/tabby-db/schema/schema.sql:39-52](), [ee/tabby-schema/src/schema/mod.rs:566-572]()

## Web Documents and Ingestion

### Web Document Storage

Web documents are stored for RAG (Retrieval Augmented Generation) to provide context in chat responses.

**Web Document Schema**

```mermaid
erDiagram
    web_documents {
        INTEGER id PK
        TEXT kind
        VARCHAR name
        VARCHAR url UK
        TIMESTAMP created_at
        TIMESTAMP updated_at
    }
    
    ingested_documents {
        INTEGER id PK
        TEXT source_id UK
        TEXT title
        TEXT body
        TEXT link
        TIMESTAMP indexed_at
    }
    
    ingestion_status_log {
        INTEGER id PK
        INTEGER document_id FK
        TEXT status
        TEXT error
        TIMESTAMP created_at
        TIMESTAMP updated_at
    }
    
    ingested_documents ||--o{ ingestion_status_log : "tracks"
```

**web_documents.kind Values**

| Kind | Description |
|------|-------------|
| `preset` | Built-in documentation sources (e.g., official language docs) |
| `custom` | User-configured web pages |

Sources: [ee/tabby-db/schema/schema.sql:163-191]()

## Analytics and Events

### User Event Tracking

User actions are logged to `user_events` for analytics, auditing, and usage tracking.

**Event Schema**

```mermaid
erDiagram
    user_events {
        INTEGER id PK
        INTEGER user_id FK
        TEXT kind
        BLOB payload
        TIMESTAMP created_at
    }
    
    user_completions {
        INTEGER id PK
        INTEGER user_id FK
        VARCHAR completion_id
        VARCHAR language
        INTEGER views
        INTEGER selects
        INTEGER dismisses
        TIMESTAMP created_at
        TIMESTAMP updated_at
    }
    
    user_chats {
        INTEGER id PK
        INTEGER user_id FK
        TIMESTAMP created_at
    }
    
    users ||--o{ user_events : "logs"
    users ||--o{ user_completions : "generates"
    users ||--o{ user_chats : "has"
```

**EventKind Values**

| Kind | Payload | Purpose |
|------|---------|---------|
| `COMPLETION` | Completion details JSON | Track code completion API requests |
| `CHAT_COMPLETION` | Chat details JSON | Track chat message generation |
| `VIEW` | Completion ID | User viewed a code suggestion |
| `SELECT` | Completion ID | User accepted a code suggestion |
| `DISMISS` | Completion ID | User rejected a code suggestion |

Sources: [ee/tabby-db/schema/schema.sql:115-122](), [ee/tabby-schema/graphql/schema.graphql:37-43]()

### Completion Statistics Aggregation

The `user_completions` table aggregates completion events for analytics dashboards.

**Aggregation Flow**

```mermaid
graph TB
    Event1["user_events<br/>kind: VIEW<br/>completion_id: abc123"]
    Event2["user_events<br/>kind: SELECT<br/>completion_id: abc123"]
    Event3["user_events<br/>kind: DISMISS<br/>completion_id: abc123"]
    
    Aggregation["user_completions<br/>completion_id: abc123<br/>views: 1<br/>selects: 1<br/>dismisses: 1"]
    
    Event1 --> Aggregation
    Event2 --> Aggregation
    Event3 --> Aggregation
    
    DailyStats["Daily Statistics<br/>Grouped by language<br/>Cached for performance"]
    
    Aggregation --> DailyStats
```

**Tracked Metrics**

- **views**: Number of times completion was displayed to user
- **selects**: Number of times completion was accepted
- **dismisses**: Number of times completion was rejected

Sources: [ee/tabby-db/schema/schema.sql:91-112]()

## Database Operations Patterns

### Pagination Implementation

All list queries support cursor-based pagination through the `make_pagination_query_with_condition()` helper.

**Pagination Query Construction**

```mermaid
graph TB
    Request["Query Parameters<br/>limit, skip_id, backwards"]
    
    Forward["Forward Pagination<br/>WHERE id > skip_id<br/>ORDER BY id ASC<br/>LIMIT n"]
    
    Backward["Backward Pagination<br/>SELECT * FROM (<br/>  SELECT * WHERE id < skip_id<br/>  ORDER BY id DESC<br/>  LIMIT n<br/>) ORDER BY id ASC"]
    
    Request -->|"backwards=false"| Forward
    Request -->|"backwards=true"| Backward
```

**Implementation Logic**

1. **Forward pagination**: Simple WHERE clause with skip_id > threshold
2. **Backward pagination**: Nested query reverses order, outer query re-reverses for consistent ordering

Sources: [ee/tabby-db/src/lib.rs:81-117](), [ee/tabby-webserver/src/service/mod.rs:452-476]()

### Query Macro System

The `query_paged_as!` macro from `tabby-db-macros` generates type-safe pagination queries.

**Macro Usage Example**

```rust
let threads = query_paged_as!(
    ThreadDAO,                    // Result type
    "threads",                    // Table name
    [
        "id",
        "user_id",
        "is_ephemeral",
        "relevant_questions" as "relevant_questions: Json<Vec<String>>",
        "created_at" as "created_at: DateTime<Utc>",
        "updated_at" as "updated_at: DateTime<Utc>"
    ],
    limit,                        // Optional<usize>
    skip_id,                      // Optional<i32>
    backwards,                    // bool
    condition                     // Optional<String>
)
.fetch_all(&self.pool)
.await?;
```

Sources: [ee/tabby-db/src/threads.rs:86-102]()

### Caching Strategy

The `DbCache` provides in-memory caching to reduce database load for frequently accessed data.

**Cache Flow**

```mermaid
graph TB
    Query["Database Query"]
    
    CheckCache["Check DbCache<br/>cache.get()"]
    
    CacheHit["Cache Hit<br/>Return value"]
    CacheMiss["Cache Miss<br/>Execute query"]
    
    UpdateCache["Update Cache<br/>cache.set(value)"]
    
    Query --> CheckCache
    CheckCache -->|"Some(value)"| CacheHit
    CheckCache -->|"None"| CacheMiss
    CacheMiss --> UpdateCache
    UpdateCache --> CacheHit
```

**Cached Data**

| Cache Field | TTL | Purpose |
|-------------|-----|---------|
| `active_user_count` | Default | Quick user count queries for dashboard |
| `active_admin_count` | Default | Admin count for license validation |
| `daily_stats_in_past_year` | 3600s | Analytics dashboard data with 1-hour TTL |

Sources: [ee/tabby-db/src/lib.rs:68-73](), [ee/tabby-db/src/cache.rs]()

## DateTime Handling

### SQLite DateTime Format

Tabby uses a custom datetime format to ensure compatibility with SQLite's `DATETIME('now')` function.

**DateTime Conversion Flow**

```mermaid
graph LR
    ChronoUTC["chrono::DateTime&lt;Utc&gt;"]
    SQLiteFormat["SQLite String<br/>'YYYY-MM-DD HH:MM:SS'<br/>(%F %X format)"]
    SQLiteNow["DATETIME('now')"]
    
    ChronoUTC -->|"as_sqlite_datetime()"| SQLiteFormat
    SQLiteFormat -->|"sqlx decode"| ChronoUTC
    SQLiteNow -->|"compatible with"| SQLiteFormat
```

**AsSqliteDateTimeString Trait**

The trait is implemented at [ee/tabby-db/src/lib.rs:303-311]():

```rust
trait AsSqliteDateTimeString {
    fn as_sqlite_datetime(&self) -> String;
}

impl AsSqliteDateTimeString for DateTime<Utc> {
    fn as_sqlite_datetime(&self) -> String {
        self.format("%F %X").to_string()
    }
}
```

This ensures that:
- Rust `DateTime<Utc>` values can be inserted correctly
- SQLite default values `DATETIME('now')` are compatible
- No timezone confusion between UTC and local time

Sources: [ee/tabby-db/src/lib.rs:303-311](), [ee/tabby-db/src/lib.rs:157-163]()

## Migration System

### sqlx Migrations

Database schema evolution is managed through sqlx migrations stored in `ee/tabby-db/migrations/`.

**Migration Tracking**

```mermaid
graph TB
    MigrationsTable["_sqlx_migrations<br/>version | description | checksum | success"]
    
    M001["0001: registration-token-table"]
    M002["0002: users-table"]
    M023["0023: add-thread-message-table"]
    M042["0042: add-file-list-attachment"]
    M043["0043: ldap-credential"]
    
    MigrationsTable --> M001
    MigrationsTable --> M002
    MigrationsTable --> M023
    MigrationsTable --> M042
    MigrationsTable --> M043
    
    Applied["Applied Migrations<br/>(checksum verified)"]
    Pending["Pending Migrations<br/>(to be applied on startup)"]
    
    M001 --> Applied
    M002 --> Applied
    M023 --> Applied
    M042 --> Applied
    M043 --> Pending
```

**Migration Lifecycle**

1. **Pre-migration validation**: Check if migrations are needed using `sqlx_migrate_validate`
2. **Backup creation**: Database backed up to `db.backup-YYYYMMDD.sqlite` if migrations pending
3. **Migration execution**: `sqlx::migrate!()` runs all pending `.up.sql` files
4. **Manual migrations**: Complex migrations implemented in Rust code (e.g., `manual_users_active_migration`)
5. **Version tracking**: Each migration's checksum stored in `_sqlx_migrations` table

Sources: [ee/tabby-db/src/lib.rs:184-267]()

### Backup Strategy

Before applying any migration, the database file is copied with a date-stamped filename.

**Backup Naming Convention**

```
db.sqlite                    # Active database
db.backup-20250124.sqlite   # Backup before 2025-01-24 migration
```

The backup is created at [ee/tabby-db/src/lib.rs:192-223]() using:
- Check if migrations are needed with `sqlx_migrate_validate`
- Skip backup if database is already up-to-date
- Copy database file with date-stamped name
- Only create one backup per day (overwrites if multiple runs)

Sources: [ee/tabby-db/src/lib.rs:189-223]()

## Service Integration

### ServerContext Database Usage

The `ServerContext` integrates `DbConn` with all enterprise services, each receiving a cloned connection (sharing the underlying pool).

**Service Database Dependencies**

```mermaid
graph TB
    ServerContext["ServerContext"]
    
    DbConn["DbConn<br/>(shared pool)"]
    
    Auth["AuthenticationService<br/>(users, tokens)"]
    Thread["ThreadService<br/>(threads, messages)"]
    Page["PageService<br/>(pages, sections)"]
    Job["JobService<br/>(job_runs)"]
    Integration["IntegrationService<br/>(integrations)"]
    Repository["RepositoryService<br/>(repositories)"]
    UserEvent["UserEventService<br/>(user_events)"]
    WebDocuments["WebDocumentService<br/>(web_documents)"]
    UserGroup["UserGroupService<br/>(user_groups)"]
    AccessPolicy["AccessPolicyService<br/>(access policies)"]
    Notification["NotificationService<br/>(notifications)"]
    
    ServerContext --> DbConn
    
    Auth --> DbConn
    Thread --> DbConn
    Page --> DbConn
    Job --> DbConn
    Integration --> DbConn
    Repository --> DbConn
    UserEvent --> DbConn
    WebDocuments --> DbConn
    UserGroup --> DbConn
    AccessPolicy --> DbConn
    Notification --> DbConn
```

Each service clones `DbConn` at initialization, sharing the underlying `SqlitePool` for efficient connection reuse.

Sources: [ee/tabby-webserver/src/service/mod.rs:80-197]()

### Transaction Support

While most operations use individual queries, the connection pool supports transactions through `sqlx::Transaction` for multi-step atomic operations.

**Transaction Flow**

```mermaid
sequenceDiagram
    participant Service
    participant DbConn
    participant Transaction
    participant SQLite
    
    Service->>DbConn: pool.begin()
    DbConn->>Transaction: new Transaction
    
    Service->>Transaction: execute query 1
    Transaction->>SQLite: execute
    
    Service->>Transaction: execute query 2
    Transaction->>SQLite: execute
    
    alt All operations succeed
        Service->>Transaction: commit()
        Transaction->>SQLite: COMMIT
    else Error occurs
        Service->>Transaction: rollback()
        Transaction->>SQLite: ROLLBACK
    end
```

Sources: [ee/tabby-db/src/lib.rs:76-79]()

## Performance Considerations

### Connection Pool Tuning

The SQLite connection pool is configured for high concurrent access patterns.

**Pool Configuration**

| Setting | Value | Rationale |
|---------|-------|-----------|
| `max_connections` | 64 | Support many concurrent GraphQL queries |
| `min_connections` | 2 | Keep connections warm for fast response |
| `acquire_timeout` | 6 seconds | Prevent indefinite blocking on busy system |
| `idle_timeout` | 300 seconds | Release idle connections after 5 minutes |
| `max_lifetime` | 3600 seconds | Periodic refresh every hour |
| `journal_mode` | WAL | Enable concurrent reads during writes |

Sources: [ee/tabby-db/src/lib.rs:168-182]()

### Index Strategy

Strategic indexes optimize common query patterns identified through profiling.

**Key Indexes**

```sql
-- Completion event lookup
CREATE INDEX user_completions_completion_id_idx 
  ON user_completions(completion_id);

-- Job run queries by type and date
CREATE INDEX idx_job_created_at 
  ON job_runs(job, created_at);

-- Analytics queries by user, date, language
CREATE INDEX idx_user_completion_user_id_created_at_language 
  ON user_completions(user_id, created_at, language);

-- User event queries
CREATE INDEX idx_user_events_user_id 
  ON user_events(user_id);

CREATE INDEX idx_user_events_created_at 
  ON user_events(created_at);
```

These indexes support:
- Fast completion event deduplication and aggregation
- Job run status queries filtered by job type and time range
- User analytics dashboards with language breakdown
- Event log queries by user or time period

Sources: [ee/tabby-db/schema/schema.sql:103-122]()

### WAL Mode Benefits

Write-Ahead Logging (WAL) mode provides significant concurrency improvements over default rollback journal mode.

**WAL Benefits**

1. **Concurrent reads during writes**: Readers don't block writers, writers don't block readers
2. **Reduced SQLITE_BUSY errors**: Better handling of multi-threaded access
3. **Faster writes**: Sequential log writes vs. random page updates
4. **Atomic commits**: Simplified crash recovery

**Trade-offs**

- Requires more disk space (WAL file + database file)
- Checkpoint operations needed to merge WAL back to database
- Multiple processes require shared-memory support

Sources: [ee/tabby-db/src/lib.rs:169-173]()

---

This document provides comprehensive coverage of the database schema and operations in Tabby. For GraphQL API implementation built on this database layer, see [GraphQL API and Services](#4.2). For authentication business logic, see [Authentication and Authorization](#4.1). For background job scheduling that uses job_runs table, see [Background Jobs and Indexing](#4.5).

---

# Page: Background Jobs and Indexing

# Background Jobs and Indexing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/llama-cpp-server/Cargo.toml](crates/llama-cpp-server/Cargo.toml)
- [crates/llama-cpp-server/src/lib.rs](crates/llama-cpp-server/src/lib.rs)
- [crates/llama-cpp-server/src/supervisor.rs](crates/llama-cpp-server/src/supervisor.rs)
- [crates/tabby-common/src/config.rs](crates/tabby-common/src/config.rs)
- [crates/tabby-common/src/lib.rs](crates/tabby-common/src/lib.rs)
- [crates/tabby-common/src/path.rs](crates/tabby-common/src/path.rs)
- [crates/tabby/src/main.rs](crates/tabby/src/main.rs)
- [crates/tabby/src/services/embedding.rs](crates/tabby/src/services/embedding.rs)
- [crates/tabby/src/services/model/mod.rs](crates/tabby/src/services/model/mod.rs)
- [ee/tabby-db/migrations/0042_add-file-list-attachment.down.sql](ee/tabby-db/migrations/0042_add-file-list-attachment.down.sql)
- [ee/tabby-db/migrations/0042_add-file-list-attachment.up.sql](ee/tabby-db/migrations/0042_add-file-list-attachment.up.sql)
- [ee/tabby-db/schema.sqlite](ee/tabby-db/schema.sqlite)
- [ee/tabby-db/schema/schema.sql](ee/tabby-db/schema/schema.sql)
- [ee/tabby-db/schema/schema.svg](ee/tabby-db/schema/schema.svg)
- [ee/tabby-db/src/lib.rs](ee/tabby-db/src/lib.rs)
- [ee/tabby-db/src/threads.rs](ee/tabby-db/src/threads.rs)
- [ee/tabby-schema/graphql/schema.graphql](ee/tabby-schema/graphql/schema.graphql)
- [ee/tabby-schema/src/dao.rs](ee/tabby-schema/src/dao.rs)
- [ee/tabby-schema/src/schema/mod.rs](ee/tabby-schema/src/schema/mod.rs)
- [ee/tabby-schema/src/schema/thread.rs](ee/tabby-schema/src/schema/thread.rs)
- [ee/tabby-schema/src/schema/thread/inputs.rs](ee/tabby-schema/src/schema/thread/inputs.rs)
- [ee/tabby-schema/src/schema/thread/types.rs](ee/tabby-schema/src/schema/thread/types.rs)
- [ee/tabby-webserver/src/service/answer.rs](ee/tabby-webserver/src/service/answer.rs)
- [ee/tabby-webserver/src/service/answer/testutils/mod.rs](ee/tabby-webserver/src/service/answer/testutils/mod.rs)
- [ee/tabby-webserver/src/service/mod.rs](ee/tabby-webserver/src/service/mod.rs)
- [ee/tabby-webserver/src/service/snapshots/tabby_webserver__service__answer__tests__convert_messages_to_chat_completion_request.snap](ee/tabby-webserver/src/service/snapshots/tabby_webserver__service__answer__tests__convert_messages_to_chat_completion_request.snap)
- [ee/tabby-webserver/src/service/thread.rs](ee/tabby-webserver/src/service/thread.rs)
- [ee/tabby-webserver/src/webserver.rs](ee/tabby-webserver/src/webserver.rs)

</details>



## Purpose and Scope

This document describes the background job system in Tabby's enterprise edition, which handles periodic tasks such as repository indexing, document ingestion, and web crawling. These jobs build and maintain the Tantivy search indices that power code search and retrieval-augmented generation (RAG) features.

For information about how the indexed data is used in code completion, see [Code Completion Service](#3.2). For details on how the Answer Engine retrieves from these indices, see [Thread and Answer Services](#4.3).

---

## System Overview

The background job system consists of three main components: the **Job Service** (which tracks job execution), the **Background Job Scheduler** (which periodically triggers jobs), and various **job implementations** that perform indexing and ingestion tasks. All jobs update shared Tantivy indices stored on disk.

```mermaid
graph TB
    subgraph "Job Management"
        JobService["JobService<br/>(job.rs)"]
        JobRunsTable[("job_runs table<br/>SQLite")]
        BackgroundJobStart["background_job::start()<br/>(background_job.rs)"]
    end
    
    subgraph "Job Types"
        SchedulerGit["scheduler_git<br/>Git Repository Indexing"]
        SchedulerGH["scheduler_github_gitlab<br/>Third-Party Repo Sync"]
        WebCrawler["web_crawler<br/>Document Ingestion"]
    end
    
    subgraph "Services Used by Jobs"
        RepoService["RepositoryService"]
        IntegrationService["IntegrationService"]
        IngestionService["IngestionService"]
        EmbeddingService["Embedding Service"]
    end
    
    subgraph "Index Storage"
        TantivyIndex[("Tantivy Index<br/>~/.tabby/index")]
        IngestionStatus[("ingestion_status<br/>SQLite table")]
    end
    
    BackgroundJobStart --> JobService
    BackgroundJobStart --> SchedulerGit
    BackgroundJobStart --> SchedulerGH
    BackgroundJobStart --> WebCrawler
    
    JobService --> JobRunsTable
    
    SchedulerGit --> RepoService
    SchedulerGit --> TantivyIndex
    
    SchedulerGH --> IntegrationService
    SchedulerGH --> RepoService
    SchedulerGH --> TantivyIndex
    
    WebCrawler --> IngestionService
    WebCrawler --> EmbeddingService
    WebCrawler --> TantivyIndex
    WebCrawler --> IngestionStatus
```

**Diagram: Background Job Architecture**

Sources: [ee/tabby-webserver/src/service/mod.rs:156-170](), [ee/tabby-schema/graphql/schema.graphql:654-670]()

---

## Job Service

The `JobService` trait defines the interface for managing job execution. It provides methods to create, list, and query job runs, as well as compute statistics about job execution.

### Database Schema

Job execution is tracked in the `job_runs` table:

| Column | Type | Description |
|--------|------|-------------|
| `id` | INTEGER | Primary key |
| `job` | VARCHAR(255) | Job type identifier |
| `command` | TEXT | Command parameter for the job |
| `started_at` | TIMESTAMP | When job execution began |
| `finished_at` | TIMESTAMP | When job execution completed |
| `exit_code` | INTEGER | Exit status (0 for success) |
| `stdout` | TEXT | Standard output capture |
| `created_at` | TIMESTAMP | Record creation time |
| `updated_at` | TIMESTAMP | Record update time |

Sources: [ee/tabby-db/schema/schema.sql:39-52](), [ee/tabby-db/src/job_runs.rs]()

### JobRun Type

The `JobRun` type represents a single execution of a background job:

```mermaid
classDiagram
    class JobRun {
        +ID id
        +String job
        +DateTime created_at
        +DateTime updated_at
        +DateTime started_at
        +DateTime finished_at
        +Int exit_code
        +String stdout
    }
    
    class JobRunDAO {
        +i64 id
        +String name
        +DateTime created_at
        +DateTime updated_at
        +DateTime started_at
        +DateTime finished_at
        +Option~i64~ exit_code
        +String stdout
    }
    
    JobRunDAO --> JobRun : converts to
```

**Diagram: JobRun Data Model**

Sources: [ee/tabby-schema/graphql/schema.graphql:661-670](), [ee/tabby-db/src/job_runs.rs](), [ee/tabby-schema/src/dao.rs:48-61]()

### Job Statistics

The system tracks job execution statistics through the `JobStats` type:

| Field | Type | Description |
|-------|------|-------------|
| `success` | Int | Count of successful completions |
| `failed` | Int | Count of failed executions |
| `pending` | Int | Count of jobs not yet completed |

Sources: [ee/tabby-schema/graphql/schema.graphql:682-686]()

---

## Background Job Initialization

Background jobs are initialized during server startup through the `background_job::start()` function, which launches asynchronous tasks for each job type.

```mermaid
sequenceDiagram
    participant Webserver
    participant ServiceLocator as create_service_locator
    participant BGStart as background_job::start()
    participant JobService
    participant RepoService
    participant Integration
    participant Ingestion
    
    Webserver->>ServiceLocator: Initialize services
    ServiceLocator->>BGStart: start(db, job, repos, integration, ingestion, ...)
    
    BGStart->>JobService: Initialize job tracking
    BGStart->>RepoService: Pass git & third_party repos
    BGStart->>Integration: Pass integration service
    BGStart->>Ingestion: Pass ingestion service
    
    BGStart-->>BGStart: Spawn periodic scheduler tasks
    BGStart-->>BGStart: Spawn web crawler task
    BGStart-->>Webserver: Background jobs running
```

**Diagram: Background Job Initialization Sequence**

The initialization passes multiple services to the background job system:

- `DbConn` - Database connection for job tracking
- `JobService` - Job execution management
- `GitRepositoryService` - Git repository operations
- `ThirdPartyRepositoryService` - GitHub/GitLab repository operations
- `IntegrationService` - Third-party integration management
- `IngestionService` - Document ingestion tracking
- `RepositoryService` - Unified repository interface
- `PageService` - Page generation (optional)
- `ContextService` - Context source management
- `LicenseService` - License validation
- `NotificationService` - User notifications
- `Embedding` - Embedding generation

Sources: [ee/tabby-webserver/src/service/mod.rs:156-170](), [ee/tabby-webserver/src/service/background_job.rs]()

---

## Job Types

The system defines three primary job types, each with a specific command format for triggering.

### Scheduler Jobs

The scheduler jobs handle repository indexing:

| Job Type | Command Format | Purpose |
|----------|----------------|---------|
| `scheduler_git` | N/A | Index Git repositories from config |
| `scheduler_github_gitlab` | `scheduler:${integration_id}` | Sync and index integrated repositories |

### Web Crawler Job

| Job Type | Command Format | Purpose |
|----------|----------------|---------|
| `web_crawler` | `web_crawler:${source_id}` | Crawl and ingest web documents |

Sources: [ee/tabby-schema/src/schema/mod.rs:566-572]()

### Triggering Jobs Manually

Jobs can be triggered manually through the GraphQL API:

```graphql
mutation {
  triggerJobRun(command: "scheduler_git")
}
```

The `command` field uniquely identifies which job to execute and with what parameters.

Sources: [ee/tabby-schema/graphql/schema.graphql:871-872]()

---

## Repository Indexing

Repository indexing is the process of analyzing source code in Git repositories and building a searchable index. This enables code search and provides context for code completion and chat features.

### Indexing Pipeline

```mermaid
graph LR
    subgraph "Repository Sources"
        ConfigRepos["Config File<br/>repositories"]
        GitRepos["Git Repositories<br/>(DbConn)"]
        ProvidedRepos["Provided Repos<br/>(GitHub/GitLab)"]
    end
    
    subgraph "Scheduler Jobs"
        SchedulerGit["scheduler_git"]
        SchedulerThirdParty["scheduler_github_gitlab"]
    end
    
    subgraph "Indexing Process"
        GitSync["Git Sync<br/>(clone/pull)"]
        CodeAnalysis["Code Analysis<br/>(parse files)"]
        TantivyWriter["Tantivy Writer<br/>(build index)"]
    end
    
    subgraph "Storage"
        RepoDir["~/.tabby/repositories/"]
        IndexDir["~/.tabby/index/"]
    end
    
    ConfigRepos --> SchedulerGit
    GitRepos --> SchedulerGit
    ProvidedRepos --> SchedulerThirdParty
    
    SchedulerGit --> GitSync
    SchedulerThirdParty --> GitSync
    
    GitSync --> RepoDir
    GitSync --> CodeAnalysis
    CodeAnalysis --> TantivyWriter
    TantivyWriter --> IndexDir
```

**Diagram: Repository Indexing Pipeline**

### Source Repository Types

Repositories come from multiple sources:

1. **Config File Repositories** - Defined in `~/.tabby/config.toml`
2. **Database Git Repositories** - Manually added through GraphQL API
3. **Provided Repositories** - Synchronized from GitHub/GitLab integrations

Each repository is assigned a unique `source_id` which identifies it in the index.

Sources: [crates/tabby-common/src/config.rs:17-39](), [ee/tabby-schema/graphql/schema.graphql:21-29]()

### Repository Configuration

Repositories in the config file use this structure:

```toml
[[repositories]]
git_url = "https://github.com/TabbyML/tabby.git"
```

The system normalizes repository URLs by:
- Stripping credentials from URLs
- Removing `.git` suffix
- Canonicalizing the URL format

Sources: [crates/tabby-common/src/config.rs:156-206]()

### Repository Directory Structure

Local repository clones are stored under `~/.tabby/repositories/` with sanitized directory names:

```
~/.tabby/repositories/
├── https_github.com_TabbyML_tabby/
├── https_github.com_user_project/
└── file___home_user_local_repo/
```

Sources: [crates/tabby-common/src/config.rs:185-218](), [crates/tabby-common/src/path.rs:36-38]()

---

## Document Ingestion

Document ingestion processes web pages, GitHub issues, pull requests, and other documents into searchable form. This data is used by the Answer Engine to provide context when responding to user questions.

### Ingestion Status Tracking

The `ingestion_status` table tracks the state of each ingested document:

| Column | Type | Description |
|--------|------|-------------|
| `source_id` | VARCHAR(255) | Source identifier |
| `num_pending` | INTEGER | Documents awaiting ingestion |
| `num_failed` | INTEGER | Documents that failed ingestion |
| `num_total` | INTEGER | Total documents for this source |

```mermaid
graph TB
    subgraph "Document Sources"
        WebDocs["Web Documents<br/>(CustomWebDocument)"]
        PresetDocs["Preset Documents<br/>(PresetWebDocument)"]
        IntegrationDocs["Integration Docs<br/>(Issues, PRs)"]
    end
    
    subgraph "Ingestion Service"
        IngestionSvc["IngestionService"]
        StatusTracker["Status Tracker<br/>(ingestion_status)"]
        DocProcessor["Document Processor"]
    end
    
    subgraph "Processing"
        Crawler["Web Crawler"]
        EmbeddingGen["Embedding Generation"]
        TantivyIndexer["Tantivy Indexer"]
    end
    
    subgraph "Storage"
        IngestedTable[("ingested_documents<br/>table")]
        TantivyDocIndex[("Tantivy Doc Index")]
    end
    
    WebDocs --> IngestionSvc
    PresetDocs --> IngestionSvc
    IntegrationDocs --> IngestionSvc
    
    IngestionSvc --> StatusTracker
    IngestionSvc --> DocProcessor
    
    DocProcessor --> Crawler
    Crawler --> EmbeddingGen
    EmbeddingGen --> TantivyIndexer
    
    TantivyIndexer --> TantivyDocIndex
    StatusTracker --> IngestedTable
```

**Diagram: Document Ingestion Flow**

Sources: [ee/tabby-db/schema/schema.sql:153-158](), [ee/tabby-schema/graphql/schema.graphql:608-613]()

### Ingested Document States

Documents can be in one of three states:

| Status | Enum Value | Description |
|--------|------------|-------------|
| Pending | `PENDING` | Awaiting processing |
| Completed | `COMPLETED` | Successfully ingested |
| Failed | `FAILED` | Ingestion failed |

Sources: [ee/tabby-schema/src/schema/ingestion.rs](), [ee/tabby-db/src/ingestion.rs]()

### Web Document Types

The system supports two types of web documents:

1. **Custom Web Documents** - User-defined URLs to crawl
2. **Preset Web Documents** - Pre-configured documentation sources

Both types are tracked with a `JobInfo` field containing:
- `last_job_run` - Most recent ingestion job
- `command` - Command to trigger re-ingestion

Sources: [ee/tabby-schema/graphql/schema.graphql:520-530](), [ee/tabby-schema/graphql/schema.graphql:1056-1067]()

---

## Tantivy Index Management

Tantivy is the full-text search engine used to index both code and documents. Indices are stored in `~/.tabby/index/`.

### Index Structure

```mermaid
graph TB
    subgraph "Index Directory Structure"
        IndexRoot["~/.tabby/index/"]
        
        CodeIndex["Code Index<br/>(source code)"]
        DocIndex["Doc Index<br/>(documents)"]
        
        CodeSegments["Segments<br/>(code chunks)"]
        DocSegments["Segments<br/>(doc chunks)"]
        
        IndexRoot --> CodeIndex
        IndexRoot --> DocIndex
        CodeIndex --> CodeSegments
        DocIndex --> DocSegments
    end
    
    subgraph "Indexed Fields - Code"
        CodeFields["• git_url<br/>• filepath<br/>• language<br/>• content<br/>• start_line<br/>• source_id"]
    end
    
    subgraph "Indexed Fields - Documents"
        DocFields["• title<br/>• link<br/>• body<br/>• source_id<br/>• embedding"]
    end
    
    CodeSegments -.-> CodeFields
    DocSegments -.-> DocFields
```

**Diagram: Tantivy Index Structure**

### Code Document Schema

Each code snippet in the Tantivy index contains:

```
CodeSearchDocument {
    git_url: String,
    commit: Option<String>,
    filepath: String,
    language: String,
    body: String,
    start_line: Option<usize>,
    source_id: String
}
```

Sources: [tabby-common/src/api/code.rs]()

### Document Schema

Each ingested document in the Tantivy index contains:

```
DocSearchDocument {
    title: String,
    link: String,
    body: String,
    source_id: String
}
```

Additional fields for specific document types (Issue, Pull, Commit, Page, Ingested) extend this base schema.

Sources: [tabby-common/src/api/structured_doc.rs]()

---

## Job Execution and Monitoring

### Job Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Created: triggerJobRun mutation
    Created --> Pending: Job queued in database
    Pending --> Running: Background task picks up job
    Running --> Completed: exit_code = 0
    Running --> Failed: exit_code != 0
    Completed --> [*]
    Failed --> [*]
    
    note right of Running
        stdout/stderr captured
        started_at timestamp set
    end note
    
    note right of Completed
        finished_at timestamp set
        job_runs table updated
    end note
```

**Diagram: Job Execution Lifecycle**

### Querying Job Status

The GraphQL API provides multiple ways to monitor jobs:

**List Recent Job Runs:**
```graphql
query {
  jobRuns(first: 10, jobs: ["scheduler_git"]) {
    edges {
      node {
        id
        job
        startedAt
        finishedAt
        exitCode
        stdout
      }
    }
  }
}
```

**Get Job Statistics:**
```graphql
query {
  jobRunStats(jobs: ["scheduler_git", "web_crawler"]) {
    success
    failed
    pending
  }
}
```

**Check Ingestion Status:**
```graphql
query {
  ingestionStatus(sources: ["source-1", "source-2"]) {
    source
    pending
    failed
    total
  }
}
```

Sources: [ee/tabby-schema/graphql/schema.graphql:1099-1109](), [ee/tabby-schema/graphql/schema.graphql:1141]()

### Job Information in Context Sources

Each context source (repository or document) includes a `JobInfo` field showing its indexing status:

```graphql
type JobInfo {
  lastJobRun: JobRun
  command: String!
}
```

This allows the UI to display when a repository was last indexed and provides the command to re-trigger indexing.

Sources: [ee/tabby-schema/graphql/schema.graphql:654-659]()

---

## Integration with Repository Service

The Repository Service provides job commands for different repository types:

```mermaid
graph LR
    subgraph "Repository Types"
        GitRepo["GitRepository"]
        ProvidedRepo["ProvidedRepository"]
    end
    
    subgraph "Job Commands"
        GitCmd["scheduler_git"]
        ProviderCmd["scheduler:{integration_id}"]
    end
    
    subgraph "Repository Service"
        RepoSvc["RepositoryService"]
        GitRepoSvc["git()"]
        ThirdPartySvc["third_party()"]
    end
    
    GitRepo --> RepoSvc
    ProvidedRepo --> RepoSvc
    
    RepoSvc --> GitRepoSvc
    RepoSvc --> ThirdPartySvc
    
    GitRepoSvc -.generates.-> GitCmd
    ThirdPartySvc -.generates.-> ProviderCmd
```

**Diagram: Repository Service Job Integration**

Each repository type has its own service interface that generates appropriate job commands:

- `GitRepositoryService` - manages config-file and manually-added repositories
- `ThirdPartyRepositoryService` - manages GitHub/GitLab integrated repositories

Sources: [ee/tabby-webserver/src/service/repository/mod.rs]()

---

## Configuration and Scheduling

### Job Frequency

Background jobs run on periodic intervals (implementation-specific):

- Repository indexing jobs run periodically to detect changes
- Web crawler jobs run when documents are added or modified
- Manual job triggers execute immediately

### Resource Management

The background job system coordinates with other services to manage resources:

- **Embedding Service** - used during document ingestion for generating embeddings
- **Database Connection Pool** - shared across all jobs for tracking state
- **File System** - manages concurrent access to Tantivy indices
- **License Service** - validates license before executing enterprise features

Sources: [ee/tabby-webserver/src/service/mod.rs:156-170]()

---

## Error Handling and Recovery

### Failed Jobs

When a job fails:

1. The `exit_code` is set to a non-zero value
2. Error output is captured in the `stdout` field
3. The job remains in the `job_runs` table for debugging
4. Statistics are updated to reflect the failure

### Stale Job Detection

On server startup, the system finalizes stale job runs that may have been interrupted:

```rust
db.finalize_stale_job_runs().await
```

This ensures that jobs left in a "running" state due to server crashes are properly marked as failed.

Sources: [ee/tabby-webserver/src/webserver.rs:41-43]()

### Retry Behavior

Job retry behavior depends on the job type:
- Periodic jobs will automatically retry on the next scheduled execution
- Manual jobs must be re-triggered through the GraphQL API
- Failed ingestion documents remain in "failed" state until re-processed

---

## Summary

The background job system provides the foundation for Tabby's search and retrieval capabilities by:

1. **Tracking Execution** - Recording job runs, timestamps, and outcomes in SQLite
2. **Indexing Repositories** - Building Tantivy indices from Git, GitHub, and GitLab sources
3. **Ingesting Documents** - Processing web pages and integration documents into searchable form
4. **Managing State** - Tracking pending, completed, and failed operations
5. **Providing Observability** - Exposing job status through GraphQL queries

This infrastructure enables the code completion and chat features to leverage up-to-date indices of the user's codebase and documentation.

---

# Page: Enterprise Web Server

# Enterprise Web Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ee/tabby-db/migrations/0042_add-file-list-attachment.down.sql](ee/tabby-db/migrations/0042_add-file-list-attachment.down.sql)
- [ee/tabby-db/migrations/0042_add-file-list-attachment.up.sql](ee/tabby-db/migrations/0042_add-file-list-attachment.up.sql)
- [ee/tabby-db/schema.sqlite](ee/tabby-db/schema.sqlite)
- [ee/tabby-db/schema/schema.sql](ee/tabby-db/schema/schema.sql)
- [ee/tabby-db/schema/schema.svg](ee/tabby-db/schema/schema.svg)
- [ee/tabby-db/src/lib.rs](ee/tabby-db/src/lib.rs)
- [ee/tabby-db/src/threads.rs](ee/tabby-db/src/threads.rs)
- [ee/tabby-schema/graphql/schema.graphql](ee/tabby-schema/graphql/schema.graphql)
- [ee/tabby-schema/src/dao.rs](ee/tabby-schema/src/dao.rs)
- [ee/tabby-schema/src/schema/mod.rs](ee/tabby-schema/src/schema/mod.rs)
- [ee/tabby-schema/src/schema/thread.rs](ee/tabby-schema/src/schema/thread.rs)
- [ee/tabby-schema/src/schema/thread/inputs.rs](ee/tabby-schema/src/schema/thread/inputs.rs)
- [ee/tabby-schema/src/schema/thread/types.rs](ee/tabby-schema/src/schema/thread/types.rs)
- [ee/tabby-webserver/src/service/answer.rs](ee/tabby-webserver/src/service/answer.rs)
- [ee/tabby-webserver/src/service/answer/testutils/mod.rs](ee/tabby-webserver/src/service/answer/testutils/mod.rs)
- [ee/tabby-webserver/src/service/mod.rs](ee/tabby-webserver/src/service/mod.rs)
- [ee/tabby-webserver/src/service/snapshots/tabby_webserver__service__answer__tests__convert_messages_to_chat_completion_request.snap](ee/tabby-webserver/src/service/snapshots/tabby_webserver__service__answer__tests__convert_messages_to_chat_completion_request.snap)
- [ee/tabby-webserver/src/service/thread.rs](ee/tabby-webserver/src/service/thread.rs)
- [ee/tabby-webserver/src/webserver.rs](ee/tabby-webserver/src/webserver.rs)

</details>



## Purpose and Scope

The Enterprise Web Server is the primary backend service that implements Tabby's enterprise features, implemented in the `tabby-webserver` crate. It provides a comprehensive web application platform that serves both the React frontend and GraphQL APIs, while integrating with the core Tabby server for AI completion services.

The webserver implements enterprise-specific functionality including user authentication, team management, repository administration, and advanced features like RAG-enhanced chat. It acts as the middleware layer between the web UI and various backend services including the core completion APIs, database layer, and external integrations.

This document covers the webserver implementation, module organization, and integration patterns. For specific enterprise subsystems, see [Authentication and Authorization](#4.1), [GraphQL API and Database Operations](#4.2), [Repository Management and Context Services](#4.3), and [Background Jobs and Indexing](#4.4).

## Architecture Overview

The Enterprise Webserver is implemented in the `tabby-webserver` crate as a Rust-based web application using the Axum framework, providing HTTP/GraphQL endpoints and WebSocket subscriptions for enterprise functionality. The architecture centers around the `ServerContext` struct which holds all service implementations and implements the `ServiceLocator` trait from `tabby-schema`.

### ServerContext and Service Locator Architecture

```mermaid
graph TB
    subgraph "ServerContext_struct[ServerContext (ee/tabby-webserver/src/service/mod.rs)]"
        db_conn["db_conn: DbConn"]
        mail["mail: Arc<dyn EmailService>"]
        embedding["embedding: Arc<dyn EmbeddingService>"]
        chat["chat: Option<Arc<dyn ChatCompletionStream>>"]
        completion["completion: Option<Arc<dyn CompletionStream>>"]
        auth["auth: Arc<dyn AuthenticationService>"]
        notification["notification: Arc<dyn NotificationService>"]
        license["license: Arc<dyn LicenseService>"]
        repository["repository: Arc<dyn RepositoryService>"]
        integration["integration: Arc<dyn IntegrationService>"]
        user_event["user_event: Arc<dyn UserEventService>"]
        ingestion["ingestion: Arc<dyn IngestionService>"]
        job["job: Arc<dyn JobService>"]
        web_documents["web_documents: Arc<dyn WebDocumentService>"]
        thread["thread: Arc<dyn ThreadService>"]
        page["page: Option<Arc<dyn PageService>>"]
        context["context: Arc<dyn ContextService>"]
        user_group["user_group: Arc<dyn UserGroupService>"]
        access_policy["access_policy: Arc<dyn AccessPolicyService>"]
        logger["logger: Arc<dyn EventLogger>"]
        code["code: Arc<dyn CodeSearch>"]
        setting["setting: Arc<dyn SettingService>"]
        user_rate_limiter["user_rate_limiter: UserRateLimiter"]
    end
    
    subgraph "ArcServerContext_wrapper[ArcServerContext (ServiceLocator impl)]"
        arc_wrapper["ArcServerContext(Arc<ServerContext>)"]
        service_locator_trait["impl ServiceLocator"]
    end
    
    subgraph "ServiceLocator_methods[ServiceLocator trait methods]"
        auth_method["auth() -> Arc<dyn AuthenticationService>"]
        chat_method["chat() -> Option<Arc<dyn ChatCompletionStream>>"]
        worker_method["worker() -> Arc<dyn WorkerService>"]
        code_method["code() -> Arc<dyn CodeSearch>"]
        completion_method["completion() -> Option<Arc<dyn CompletionStream>>"]
        logger_method["logger() -> Arc<dyn EventLogger>"]
        repository_method["repository() -> Arc<dyn RepositoryService>"]
        thread_method["thread() -> Arc<dyn ThreadService>"]
        page_method["page() -> Option<Arc<dyn PageService>>"]
    end
    
    ServerContext_struct --> arc_wrapper
    arc_wrapper --> service_locator_trait
    service_locator_trait --> ServiceLocator_methods
```

The `ServerContext` struct [ee/tabby-webserver/src/service/mod.rs:80-107]() contains all enterprise service implementations. It is wrapped in `ArcServerContext` [ee/tabby-webserver/src/service/mod.rs:305-311]() which implements the `ServiceLocator` trait [ee/tabby-webserver/src/service/mod.rs:313-405](), providing access to services throughout the GraphQL schema and HTTP handlers.

Sources: [ee/tabby-webserver/src/service/mod.rs:80-107](), [ee/tabby-webserver/src/service/mod.rs:305-405](), [ee/tabby-schema/src/schema/mod.rs:102-126]()

## Server Implementation and Initialization

The `Webserver` struct [ee/tabby-webserver/src/webserver.rs:27-32]() orchestrates server initialization and route attachment. It holds the database connection, event logger, and embedding service, then constructs all enterprise services during the `attach()` method.

### Webserver Initialization Flow

```mermaid
graph TB
    subgraph "Webserver_struct[Webserver (ee/tabby-webserver/src/webserver.rs)]"
        db["db: DbConn"]
        logger["logger: Arc<dyn EventLogger>"]
        embedding["embedding: Arc<dyn Embedding>"]
    end
    
    subgraph "Webserver_new[Webserver::new() initialization]"
        db_file_create["db_file() path resolution"]
        DbConn_new["DbConn::new(db_file)"]
        finalize_stale["db.finalize_stale_job_runs()"]
        create_event_logger["create_event_logger(db)"]
        ComposedLogger_new["ComposedLogger::new(logger1, logger2)"]
    end
    
    subgraph "attach_method[attach() method (service creation)]"
        job_create["job::create(db)"]
        integration_create["integration::create(db, job)"]
        repository_create["repository::create(db, integration, job)"]
        web_documents_create["web_documents::create(db, job)"]
        ingestion_create["ingestion::create(db)"]
        context_create["context::create(repository, ingestion, web_documents)"]
        mail_create["new_email_service(db)"]
        license_create["new_license_service(db)"]
        setting_create["new_setting_service(db)"]
        auth_create["new_auth_service(db, mail, license, setting)"]
        retrieval_create["retrieval::create(code, docsearch, serper, repository, setting)"]
        answer_create["answer::create(logger, config, auth, chat, retrieval, context)"]
        embedding_create["embedding::create(config, embedding)"]
        create_service_locator["create_service_locator(all services...)"]
    end
    
    subgraph "route_creation[routes::create()]"
        api_router["api: Router (from core)"]
        ui_router["ui: Router (from core)"]
        routes_create_fn["routes::create(ctx, api, ui, answer)"]
        graphql_router["GraphQL routes"]
        static_files["Static file serving"]
    end
    
    Webserver_struct --> Webserver_new
    Webserver_new --> attach_method
    attach_method --> create_service_locator
    create_service_locator --> route_creation
```

The `attach()` method [ee/tabby-webserver/src/webserver.rs:59-156]() follows a specific initialization order:
1. Create job and integration services
2. Create repository service (depends on integration and job)
3. Create web documents and ingestion services
4. Create context service (aggregates repository, ingestion, web_documents)
5. Create authentication, license, and setting services
6. Create retrieval and answer services (depend on context)
7. Call `create_service_locator()` to build the final `ArcServerContext`
8. Pass to `routes::create()` for route attachment

Sources: [ee/tabby-webserver/src/webserver.rs:27-157](), [ee/tabby-webserver/src/service/mod.rs:407-450]()

## Service Initialization and Dependencies

The `create_service_locator()` function [ee/tabby-webserver/src/service/mod.rs:407-450]() is the central factory that constructs the `ServerContext` with all enterprise services. It calls `ServerContext::new()` [ee/tabby-webserver/src/service/mod.rs:110-197]() which performs additional service initialization and starts background jobs.

### ServerContext::new() Service Construction

```mermaid
graph TB
    subgraph "input_services[Input Services (provided to new())]"
        logger_in["logger: Arc<dyn EventLogger>"]
        auth_in["auth: Arc<dyn AuthenticationService>"]
        chat_in["chat: Option<Arc<dyn ChatCompletionStream>>"]
        completion_in["completion: Option<Arc<dyn CompletionStream>>"]
        code_in["code: Arc<dyn CodeSearch>"]
        repository_in["repository: Arc<dyn RepositoryService>"]
        integration_in["integration: Arc<dyn IntegrationService>"]
        ingestion_in["ingestion: Arc<dyn IngestionService>"]
        job_in["job: Arc<dyn JobService>"]
        answer_in["answer: Option<Arc<AnswerService>>"]
        retrieval_in["retrieval: Arc<RetrievalService>"]
        context_in["context: Arc<dyn ContextService>"]
        web_documents_in["web_documents: Arc<dyn WebDocumentService>"]
        mail_in["mail: Arc<dyn EmailService>"]
        license_in["license: Arc<dyn LicenseService>"]
        setting_in["setting: Arc<dyn SettingService>"]
        db_conn_in["db_conn: DbConn"]
        embedding_in["embedding: Arc<dyn EmbeddingService>"]
    end
    
    subgraph "created_services[Services Created in new()]"
        user_event_create["user_event::create(db_conn)"]
        thread_create["thread::create(db_conn, answer, auth, context)"]
        page_create["page::create(PageConfig, db_conn, auth, chat, thread, context, retrieval, answer)"]
        user_group_create["user_group::create(db_conn)"]
        access_policy_create["access_policy::create(db_conn, context)"]
        notification_create["notification::create(db_conn)"]
    end
    
    subgraph "background_jobs_start[background_job::start()]"
        job_scheduler["Job scheduler initialization"]
        repository_sync["Repository sync jobs"]
        integration_sync["Integration sync jobs"]
        ingestion_jobs["Ingestion jobs"]
        page_maintenance["Page maintenance jobs"]
        license_check["License validation jobs"]
    end
    
    subgraph "ServerContext_output[ServerContext (returned)]"
        all_services["All services stored in struct fields"]
        user_rate_limiter["UserRateLimiter::default()"]
    end
    
    input_services --> created_services
    created_services --> background_jobs_start
    background_jobs_start --> ServerContext_output
```

Key services created inside `ServerContext::new()`:
- `user_event`: Database-backed event logging [ee/tabby-webserver/src/service/mod.rs:130]()
- `thread`: Thread management with optional AnswerService [ee/tabby-webserver/src/service/mod.rs:131-136]()
- `page`: Page service (only if chat and answer services available) [ee/tabby-webserver/src/service/mod.rs:137-150]()
- `user_group`: User group management [ee/tabby-webserver/src/service/mod.rs:152]()
- `access_policy`: Access control policies [ee/tabby-webserver/src/service/mod.rs:153]()
- `notification`: User notifications [ee/tabby-webserver/src/service/mod.rs:154]()

Background jobs are started via `background_job::start()` [ee/tabby-webserver/src/service/mod.rs:156-170]() which initializes periodic tasks for repository indexing, integration syncing, ingestion processing, page maintenance, and license validation.

Sources: [ee/tabby-webserver/src/service/mod.rs:110-197](), [ee/tabby-webserver/src/service/mod.rs:407-450]()

## Request Authorization and Middleware

The `ServerContext` implements the `WorkerService` trait [ee/tabby-webserver/src/service/mod.rs:235-303]() which provides request authorization through the `dispatch_request()` method. This method acts as middleware for all HTTP requests to enterprise endpoints.

### Authorization Middleware Flow

```mermaid
graph TB
    subgraph "dispatch_request[dispatch_request() method]"
        authorize_request["authorize_request(uri, headers)"]
        check_path["Check if path starts with /v1/ or /v1beta/"]
        extract_token["Extract Authorization header token"]
        verify_jwt["auth.verify_access_token(token)"]
        check_license["license.ensure_valid_license()"]
        verify_auth_token["db_conn.verify_auth_token(token, requires_owner)"]
    end
    
    subgraph "authorization_result[Authorization Result]"
        auth_true_user_some["(true, Some(user_id))"]
        auth_false_none["(false, None)"]
    end
    
    subgraph "rate_limiting[Rate Limiting (if authenticated)]"
        user_rate_limiter_check["user_rate_limiter.is_allowed(uri, user_id)"]
        rate_limit_exceeded["Return 429 TOO_MANY_REQUESTS"]
        rate_limit_ok["Continue processing"]
    end
    
    subgraph "user_context_injection[User Context Injection]"
        set_user_header["Set USER_HEADER_FIELD_NAME header"]
        get_user["auth.get_user(user_id)"]
        read_context["context.read(Some(&user.policy))"]
        set_extension["request.extensions_mut().insert(context_info.allowed_code_repository())"]
    end
    
    subgraph "next_handler[Next Handler]"
        next_run["next.run(request)"]
    end
    
    dispatch_request --> authorize_request
    authorize_request --> check_path
    check_path --> extract_token
    extract_token --> verify_jwt
    verify_jwt --> check_license
    check_license --> verify_auth_token
    
    verify_jwt --> authorization_result
    verify_auth_token --> authorization_result
    
    auth_true_user_some --> rate_limiting
    auth_false_none --> return_unauthorized["Return 401 UNAUTHORIZED"]
    
    user_rate_limiter_check --> rate_limit_exceeded
    user_rate_limiter_check --> rate_limit_ok
    
    rate_limit_ok --> user_context_injection
    user_context_injection --> next_handler
```

The `authorize_request()` method [ee/tabby-webserver/src/service/mod.rs:200-232]() implements a two-tier authorization strategy:

1. **JWT Token Authentication** [ee/tabby-webserver/src/service/mod.rs:220-222](): Web browser requests with valid JWT tokens are allowed regardless of license status
2. **Auth Token Authentication** [ee/tabby-webserver/src/service/mod.rs:228-231](): API requests must use auth tokens, and if license is invalid or in demo mode, only owner access is permitted

Sources: [ee/tabby-webserver/src/service/mod.rs:235-303](), [ee/tabby-webserver/src/service/mod.rs:200-232]()

## GraphQL Schema Integration

The enterprise webserver exposes a comprehensive GraphQL API defined in [ee/tabby-schema/graphql/schema.graphql](). The schema is implemented using Juniper and organized into three root types: `Query`, `Mutation`, and `Subscription`.

### GraphQL Schema Organization

```mermaid
graph TB
    subgraph "schema_definition[schema.graphql]"
        Query_type["Query (read operations)"]
        Mutation_type["Mutation (write operations)"]
        Subscription_type["Subscription (real-time streams)"]
    end
    
    subgraph "Query_operations[Key Query Operations]"
        me["me: UserSecured"]
        users["users(...): Connection<UserValue>"]
        git_repositories["gitRepositories(...): Connection<GitRepository>"]
        repository_search["repositorySearch(...)"]
        repository_grep["repositoryGrep(...)"]
        context_info["contextInfo: ContextInfo"]
        threads["threads(...): Connection<Thread>"]
        thread_messages["threadMessages(...)"]
        integrations["integrations(...)"]
    end
    
    subgraph "Mutation_operations[Key Mutation Operations]"
        register["register(...)"]
        tokenAuth["tokenAuth(...)"]
        refreshToken["refreshToken(...)"]
        createGitRepository["createGitRepository(...)"]
        createIntegration["createIntegration(...)"]
        triggerJobRun["triggerJobRun(command: String)"]
        setThreadPersisted["setThreadPersisted(threadId: ID)"]
        updateThreadMessage["updateThreadMessage(...)"]
    end
    
    subgraph "Subscription_operations[Key Subscription Operations]"
        createThreadAndRun["createThreadAndRun(...): ThreadRunItem"]
        createThreadRun["createThreadRun(...): ThreadRunItem"]
        createPageRun["createPageRun(...): PageRunItem"]
        createPageSectionRun["createPageSectionRun(...): SectionRunItem"]
    end
    
    schema_definition --> Query_operations
    schema_definition --> Mutation_operations
    schema_definition --> Subscription_operations
```

The GraphQL schema provides:
- **Queries**: Read-only operations for fetching users, repositories, threads, integrations, and context information
- **Mutations**: Write operations for authentication, repository management, job triggering, and thread updates
- **Subscriptions**: Real-time streaming for thread runs (chat), page generation, and section generation

All GraphQL operations access services through the `Context` struct [ee/tabby-schema/src/schema/mod.rs:128-134]() which contains the `claims` (JWT payload) and `locator` (Arc<dyn ServiceLocator>) providing access to all enterprise services.

Sources: [ee/tabby-schema/graphql/schema.graphql:1-1403](), [ee/tabby-schema/src/schema/mod.rs:128-134](), [ee/tabby-schema/src/schema/mod.rs:319-1398]()

## Thread Service and Answer Engine Integration

The `ThreadService` [ee/tabby-webserver/src/service/thread.rs:22-27]() manages conversation threads with users, storing messages in the database and coordinating with the `AnswerService` to generate AI responses. The service is created with dependencies on the database, answer service, authentication, and context services.

### Thread Service Implementation

```mermaid
graph TB
    subgraph "ThreadServiceImpl_struct[ThreadServiceImpl]"
        db["db: DbConn"]
        auth["auth: Option<Arc<dyn AuthenticationService>>"]
        answer["answer: Option<Arc<AnswerService>>"]
        context["context: Arc<dyn ContextService>"]
    end
    
    subgraph "thread_operations[Thread Operations]"
        create_thread["create(user_id, input) -> ID"]
        get_thread["get(id) -> Option<Thread>"]
        set_persisted["set_persisted(id)"]
        list_threads["list(...) -> Vec<Thread>"]
        append_user_message["append_user_message(id, message)"]
        update_thread_message["update_thread_message(input)"]
    end
    
    subgraph "create_run_flow[create_run() - Generate AI Response]"
        validate_thread["Get thread messages, validate last is user message"]
        create_assistant_msg["Create empty assistant message in DB"]
        call_answer_service["answer.answer(user, messages, options, attachment_input)"]
        stream_response["Stream ThreadRunItem events"]
        update_db_on_delta["Update DB with content deltas"]
        update_db_attachments["Update DB with code/doc attachments"]
        finalize_message["Finalize message in DB"]
    end
    
    subgraph "ThreadRunItem_events[ThreadRunItem Stream Events]"
        ThreadCreated["ThreadCreated"]
        ThreadUserMessageCreated["ThreadUserMessageCreated"]
        ThreadAssistantMessageCreated["ThreadAssistantMessageCreated"]
        ThreadAssistantMessageReadingCode["ThreadAssistantMessageReadingCode"]
        ThreadAssistantMessageAttachmentsCode["ThreadAssistantMessageAttachmentsCode"]
        ThreadAssistantMessageReadingDoc["ThreadAssistantMessageReadingDoc"]
        ThreadAssistantMessageAttachmentsDoc["ThreadAssistantMessageAttachmentsDoc"]
        ThreadAssistantMessageContentDelta["ThreadAssistantMessageContentDelta"]
        ThreadAssistantMessageCompleted["ThreadAssistantMessageCompleted"]
        ThreadRelevantQuestions["ThreadRelevantQuestions"]
    end
    
    ThreadServiceImpl_struct --> thread_operations
    thread_operations --> create_run_flow
    create_run_flow --> stream_response
    stream_response --> ThreadRunItem_events
```

The `create_run()` method [ee/tabby-webserver/src/service/thread.rs:155-257]() implements the core chat flow:

1. Validates thread has messages and last message is from user [ee/tabby-webserver/src/service/thread.rs:169-178]()
2. Creates empty assistant message in database [ee/tabby-webserver/src/service/thread.rs:181-192]()
3. Calls `answer.answer()` to get streaming response [ee/tabby-webserver/src/service/thread.rs:204-206]()
4. Wraps response stream to update database on each delta [ee/tabby-webserver/src/service/thread.rs:211-257]()
5. Persists code attachments, doc attachments, and content deltas to database

The stream yields `ThreadRunItem` events [ee/tabby-schema/src/schema/thread/types.rs:242-385]() consumed by the GraphQL subscription to provide real-time updates to the frontend.

Sources: [ee/tabby-webserver/src/service/thread.rs:22-257](), [ee/tabby-schema/src/schema/thread/types.rs:242-385](), [ee/tabby-webserver/src/service/answer.rs:67-265]()

## Database Integration and Thread Storage

The enterprise webserver uses `DbConn` [ee/tabby-db/src/lib.rs:75-79]() for all database operations. Thread and message data is stored in the `threads` and `thread_messages` tables with JSONB attachment storage.

### Thread Message Storage Schema

```mermaid
graph TB
    subgraph "threads_table[threads table]"
        thread_id["id: INTEGER PRIMARY KEY"]
        thread_user_id["user_id: INTEGER (FK to users)"]
        thread_is_ephemeral["is_ephemeral: BOOLEAN"]
        thread_relevant_questions["relevant_questions: JSON"]
        thread_created_at["created_at: TIMESTAMP"]
        thread_updated_at["updated_at: TIMESTAMP"]
    end
    
    subgraph "thread_messages_table[thread_messages table]"
        msg_id["id: INTEGER PRIMARY KEY"]
        msg_thread_id["thread_id: INTEGER (FK to threads)"]
        msg_role["role: TEXT (User/Assistant)"]
        msg_content["content: TEXT"]
        msg_code_source_id["code_source_id: TEXT"]
        msg_attachment["attachment: BLOB (JSON)"]
        msg_created_at["created_at: TIMESTAMP"]
        msg_updated_at["updated_at: TIMESTAMP"]
    end
    
    subgraph "Attachment_JSON_structure[Attachment JSON Structure]"
        code_array["code: Array<AttachmentCode>"]
        client_code_array["client_code: Array<AttachmentClientCode>"]
        doc_array["doc: Array<AttachmentDoc>"]
        code_file_list["code_file_list: AttachmentCodeFileList"]
    end
    
    subgraph "DbConn_operations[DbConn Thread Operations]"
        create_thread["create_thread(user_id, is_ephemeral)"]
        list_threads["list_threads(ids, user_id, is_ephemeral, ...)"]
        create_thread_message["create_thread_message(thread_id, role, content, ...)"]
        list_thread_messages["list_thread_messages(thread_id, ...)"]
        append_thread_message_content["append_thread_message_content(id, delta)"]
        update_thread_message_code_attachment["update_thread_message_code_attachment(...)"]
        update_thread_message_doc_attachment["update_thread_message_doc_attachment(...)"]
        update_thread_ephemeral["update_thread_ephemeral(id, is_ephemeral)"]
    end
    
    threads_table --> thread_messages_table
    thread_messages_table --> Attachment_JSON_structure
    DbConn_operations --> threads_table
    DbConn_operations --> thread_messages_table
```

The `attachment` column [ee/tabby-db/migrations/0042_add-file-list-attachment.up.sql:1-7]() stores a JSON object with:
- `code`: Code snippets retrieved from the codebase (git_url, filepath, content, etc.)
- `client_code`: Code snippets provided by the client (e.g., from IDE)
- `doc`: Documents retrieved (web pages, issues, PRs, commits, ingested docs)
- `code_file_list`: List of files in the repository (for file tree context)

The `ThreadMessageDAO` struct [ee/tabby-db/src/threads.rs:23-41]() deserializes this JSON into strongly-typed Rust structures via `sqlx::types::Json<Attachment>`.

Sources: [ee/tabby-db/src/threads.rs:23-41](), [ee/tabby-db/src/threads.rs:43-273](), [ee/tabby-db/migrations/0042_add-file-list-attachment.up.sql:1-7](), [ee/tabby-db/src/attachment.rs:1-73]()

## Database Integration Patterns

The Enterprise Webserver integrates with the database layer through well-defined repository patterns, particularly for managing Git repositories and enterprise resources.

### Repository Data Access Layer

```mermaid
graph TB
    subgraph "Database Layer (tabby-db)"
        DbConn["DbConn (Connection Pool)"]
        RepositoryDAO["RepositoryDAO (Data Object)"]
        SQLXQueries["SQLx Query Macros"]
    end
    
    subgraph "Repository Operations"
        ListRepositories["list_repositories_with_filter()"]
        CreateRepository["create_repository()"]
        UpdateRepository["update_repository()"]
        DeleteRepository["delete_repository()"]
        GetRepository["get_repository()"]
    end
    
    subgraph "Query Features"
        PaginatedQueries["query_paged_as! Macro"]
        UniqueConstraints["Unique Error Handling"]
        TransactionSupport["SQLite Transactions"]
    end
    
    DbConn --> RepositoryDAO
    DbConn --> SQLXQueries
    
    RepositoryDAO --> ListRepositories
    RepositoryDAO --> CreateRepository
    RepositoryDAO --> UpdateRepository
    RepositoryDAO --> DeleteRepository
    RepositoryDAO --> GetRepository
    
    SQLXQueries --> PaginatedQueries
    SQLXQueries --> UniqueConstraints
    SQLXQueries --> TransactionSupport
```

The `RepositoryDAO` struct provides a clean abstraction over database records with fields for `id`, `name`, and `git_url`, supporting both forward and backward pagination through the `query_paged_as!` macro system.

Sources: [ee/tabby-db/src/repositories.rs:7-80]()

---

# Page: Web UI

# Web UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ee/tabby-ui/app/(dashboard)/components/sidebar.tsx](ee/tabby-ui/app/(dashboard)/components/sidebar.tsx)
- [ee/tabby-ui/app/(dashboard)/layout.tsx](ee/tabby-ui/app/(dashboard)/layout.tsx)
- [ee/tabby-ui/components/header.tsx](ee/tabby-ui/components/header.tsx)
- [ee/tabby-ui/components/ui/icons.tsx](ee/tabby-ui/components/ui/icons.tsx)
- [ee/tabby-ui/lib/tabby/gql.ts](ee/tabby-ui/lib/tabby/gql.ts)
- [ee/tabby-ui/lib/tabby/query.ts](ee/tabby-ui/lib/tabby/query.ts)
- [ee/tabby-ui/package.json](ee/tabby-ui/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



The Web UI is the Next.js-based frontend web application for Tabby's Enterprise Edition, located in [ee/tabby-ui](), providing administrative and user interfaces. This page provides an overview of the frontend architecture, component organization, and integration patterns.

For detailed information about specific UI features, see [Search and Chat Interface](#5.1), [Chat Panel Component](#5.2), and [Frontend Architecture and Build System](#5.3).

## Overview

The Web UI is implemented as a Next.js 13 application located in [ee/tabby-ui]() using the App Router architecture. It is built with React 18, TypeScript, and communicates with the backend exclusively via GraphQL. The application provides interfaces for user management, system administration, repository configuration, chat functionality, and integration management.
</thinking>

**Technology Stack**

| Category | Technology | Purpose |
|----------|-----------|----------|
| Framework | Next.js 13.5.3 | Server-side rendering and routing |
| UI Library | React 18.2.0 | Component-based UI |
| Language | TypeScript 5.8.2 | Type-safe development |
| GraphQL Client | urql 4.0.6 | Data fetching and caching |
| Component Library | Radix UI | Accessible primitives |
| Styling | Tailwind CSS 3.3.3 | Utility-first CSS |
| Forms | react-hook-form 7.48.2 | Form state management |
| Validation | zod 3.22.4 | Schema validation |

Sources: [ee/tabby-ui/package.json:22-141]()

**High-Level Architecture Diagram**

```mermaid
graph TB
    subgraph "ee/tabby-ui"
        subgraph "app/(dashboard)"
            DashboardLayout["layout.tsx<br/>DashboardLayout component"]
            ProfileRoute["/profile"]
            SettingsRoute["/settings/*"]
            SystemRoute["/system"]
            JobsRoute["/jobs"]
        end
        
        subgraph "components"
            Header["header.tsx<br/>Header component"]
            Sidebar["sidebar.tsx<br/>AppSidebar component"]
            IconsLib["ui/icons.tsx<br/>IconNextChat, IconGitHub, etc."]
        end
        
        subgraph "lib/tabby"
            GqlClient["gql.ts<br/>urql Client configuration"]
            QueryLib["query.ts<br/>GraphQL operations"]
            TokenMgmt["token-management.ts<br/>JWT handling"]
        end
    end
    
    subgraph "Backend"
        GraphQLEndpoint["/graphql<br/>GraphQL API"]
        AuthEndpoint["JWT token refresh"]
    end
    
    DashboardLayout --> Header
    DashboardLayout --> Sidebar
    Header --> IconsLib
    Sidebar --> IconsLib
    
    GqlClient --> QueryLib
    GqlClient --> TokenMgmt
    GqlClient --> GraphQLEndpoint
    TokenMgmt --> AuthEndpoint
    
    ProfileRoute --> GqlClient
    SettingsRoute --> GqlClient
    SystemRoute --> GqlClient
    JobsRoute --> GqlClient
```

Sources: [ee/tabby-ui/app/(dashboard)/layout.tsx:1-26](), [ee/tabby-ui/components/header.tsx:1-67](), [ee/tabby-ui/app/(dashboard)/components/sidebar.tsx:1-298](), [ee/tabby-ui/lib/tabby/gql.ts:1-100](), [ee/tabby-ui/lib/tabby/query.ts:1-50]()

## Application Architecture

### Directory Structure

The application follows Next.js 13+ App Router conventions with a route group-based organization:

```
ee/tabby-ui/
├── app/
│   ├── (dashboard)/           # Route group for authenticated pages
│   │   ├── layout.tsx         # Dashboard layout with LicenseBanner
│   │   ├── components/        # Dashboard-specific components
│   │   │   ├── dashboard-layout.tsx
│   │   │   └── sidebar.tsx    # Main navigation AppSidebar
│   │   ├── profile/           # User profile page
│   │   ├── settings/          # Settings pages (general, team, subscription)
│   │   ├── system/            # System information
│   │   ├── jobs/              # Background job monitoring
│   │   ├── reports/           # Analytics reports
│   │   └── activities/        # User activities
│   └── layout.tsx             # Root layout
├── components/                 # Shared components
│   ├── ui/                    # UI primitives (buttons, dialogs, etc.)
│   │   ├── icons.tsx          # Icon component library
│   │   └── sidebar.tsx        # Sidebar primitives
│   ├── header.tsx             # Top navigation header
│   ├── user-panel.tsx         # User menu dropdown
│   └── theme-toggle.tsx       # Dark mode toggle
└── lib/
    ├── tabby/
    │   ├── gql.ts             # GraphQL client setup
    │   ├── query.ts           # GraphQL query definitions
    │   └── token-management.ts # JWT token handling
    └── hooks/                 # React hooks
```

**Dashboard Layout Component**

The [app/(dashboard)/layout.tsx:14-25]() component wraps all dashboard pages with a `LicenseBanner` and the `Layout` component, which includes the sidebar and header structure.

Sources: [ee/tabby-ui/app/(dashboard)/layout.tsx:1-26]()

### Navigation System

The main navigation is implemented in [app/(dashboard)/components/sidebar.tsx:139-297]() as the `AppSidebar` component. It uses a collapsible sidebar pattern with nested menu items.

**Sidebar Menu Configuration**

The menu structure is defined in [sidebar.tsx:70-137]() as a `menus` array of type `Menu[]`:

| Menu Category | Icon | Items | Access Control |
|---------------|------|-------|----------------|
| Profile | `IconUser` | `/profile` | All Users (`allowUser: true`) |
| Information | `IconBookOpenText` | System, Jobs, Reports, Activities | Admin Only |
| Settings | `IconGear` | General, Users & Groups, Subscription | Mixed (`allowUser: true` on Settings, on team sub-item) |
| Integrations | `IconLightingBolt` | Context Providers, SSO, Mail Delivery | Admin Only |

**Role-Based Access Control**

The sidebar component:
1. Fetches current user data with `useMe()` hook at [sidebar.tsx:141]()
2. Checks `isAdmin` flag at [sidebar.tsx:142]()
3. Filters menu items based on `isAdmin || menu.allowUser` at [sidebar.tsx:187]()
4. Hides admin-only menu items from regular users

**Collapsible Behavior**

Menu items with sub-items use Radix UI's `Collapsible` component at [sidebar.tsx:190-265]() with:
- `defaultOpen` state for expanded menus
- `CollapsibleTrigger` for toggling
- `IconChevronRight` that rotates 90° when expanded at [sidebar.tsx:203]()
- `HoverCard` tooltip for collapsed state at [sidebar.tsx:197-242]()

Sources: [ee/tabby-ui/app/(dashboard)/components/sidebar.tsx:70-137](), [ee/tabby-ui/app/(dashboard)/components/sidebar.tsx:139-297]()

## GraphQL Data Layer

### Client Configuration

The GraphQL client is configured in [lib/tabby/gql.ts:122-565]() using `urql` with a custom exchange pipeline.

**Client Initialization**

```mermaid
graph LR
    Client["new Client()<br/>lib/tabby/gql.ts:122"]
    
    subgraph "Exchange Pipeline (order matters)"
        CacheEx["cacheExchange<br/>lines 126-531"]
        AuthEx["authExchange<br/>lines 540-562"]
        ErrorEx["errorExchange<br/>error handling"]
        FetchEx["fetchExchange<br/>HTTP requests"]
        SubEx["subscriptionExchange<br/>WebSocket via graphql-ws"]
    end
    
    Client --> CacheEx
    CacheEx --> AuthEx
    AuthEx --> ErrorEx
    ErrorEx --> FetchEx
    ErrorEx --> SubEx
```

**Cache Exchange Configuration**

The `cacheExchange` at [gql.ts:126-531]() defines:

1. **Custom Cache Keys** [gql.ts:127-151]() - Entities that don't use default ID-based caching:
   - `CompletionStats: () => null` - Always fetch fresh
   - `ServerInfo: () => null` - Always fetch fresh
   - `RepositorySearch: () => null` - Query-specific results
   - `BrandingSetting: () => 'BrandingSetting'` - Singleton entity

2. **Relay Pagination Resolvers** [gql.ts:154-161]() - For cursor-based paginated queries:
   - `invitations: relayPagination()`
   - `gitRepositories: relayPagination()`
   - `webCrawlerUrls: relayPagination()`
   - `integrations: relayPagination()`
   - `threads: relayPagination()`
   - `myThreads: relayPagination()`

3. **Mutation Updates** [gql.ts:163-530]() - Manual cache updates after mutations:
   - `deleteInvitation` - Removes invitation from paginated list
   - `deleteGitRepository` - Removes repository from list
   - `upsertUserGroupMembership` - Updates group members in cache
   - `deleteThread` - Removes thread from feeds
   - And many more...

**Authentication Exchange**

The `authExchange` at [gql.ts:540-562]() handles JWT token management:
- Automatically refreshes expired tokens
- Adds `Authorization` header to requests
- Uses `tokenManager` from [lib/tabby/token-management.ts]()
- Implements token refresh with `refreshTokenMutation` from [lib/tabby/auth.ts:34]()

Sources: [ee/tabby-ui/lib/tabby/gql.ts:122-565]()

### GraphQL Query Library

All GraphQL operations are defined in [lib/tabby/query.ts:1-712]() using the `graphql` tagged template function from [@graphql-codegen]().

**Query Categories**

| Category | Query/Mutation | Lines | Purpose |
|----------|---------------|-------|---------|
| **Invitations** | `listInvitations` | 3-28 | Paginated user invitations |
| **Repositories** | `listRepositories` | 30-70 | Git repositories with job info |
| | `repositoryListQuery` | 252-265 | Simple repository list |
| | `repositorySearch` | 267-280 | Search within repository |
| | `repositorySourceListQuery` | 551-563 | Repositories with source info |
| **Jobs** | `listJobRuns` | 72-109 | Background job execution history |
| | `queryJobRunStats` | 111-119 | Job statistics (success/failed/pending) |
| | `listJobs` | 121-125 | Available job types |
| **Users** | `listSecuredUsers` | 127-163 | User list with security info |
| | `userGroupsQuery` | 295-315 | User groups with members |
| **Integrations** | `listIntegrations` | 165-200 | External integrations (GitHub, etc.) |
| | `listIntegratedRepositories` | 202-250 | Repos from integrations |
| **Threads** | `listThreads` | 329-364 | All chat threads |
| | `listMyThreads` | 366-392 | Current user's threads |
| | `listThreadMessages` | 394-497 | Messages in a thread |
| | `setThreadPersistedMutation` | 499-503 | Mark thread as saved |
| | `deleteThreadMutation` | 505-509 | Delete thread |
| **Authentication** | `ldapCredentialQuery` | 522-538 | LDAP configuration |
| | `oauthCredential` | 540-549 | OAuth provider config |
| **Content** | `listPages` | 565-600 | Documentation pages |
| | `listPageSections` | 602-702 | Page sections with attachments |
| | `brandingSettingQuery` | 704-711 | Logo and branding |
| **Context** | `contextInfoQuery` | 282-293 | Available context sources |
| | `listSourceIdAccessPolicies` | 317-327 | Access control policies |
| **Notifications** | `notificationsQuery` | 511-520 | User notifications |

**Type Safety**

All queries are fully typed using [@graphql-codegen/client-preset](), generating TypeScript types in [lib/gql/generates/graphql.ts](). The `graphql()` function returns `TypedDocumentNode` types that provide end-to-end type safety from query definition to response handling.

Sources: [ee/tabby-ui/lib/tabby/query.ts:1-712]()

## Component System

### UI Component Library

The application uses Radix UI primitives for accessible, unstyled components, styled with Tailwind CSS.

**Radix UI Components** (from [package.json:30-49, 493-552]())

| Component | Package | Usage |
|-----------|---------|-------|
| Accordion | `@radix-ui/react-accordion@1.1.2` | Collapsible sections |
| Alert Dialog | `@radix-ui/react-alert-dialog@1.0.4` | Confirmation dialogs |
| Avatar | `@radix-ui/react-avatar@1.0.4` | User profile images |
| Checkbox | `@radix-ui/react-checkbox@1.0.4` | Form checkboxes |
| Dialog | `@radix-ui/react-dialog@1.0.5` | Modal dialogs |
| Dropdown Menu | `@radix-ui/react-dropdown-menu@2.0.6` | Context menus |
| Hover Card | `@radix-ui/react-hover-card@1.0.7` | Tooltips on hover |
| Popover | `@radix-ui/react-popover@1.0.7` | Floating content |
| Select | `@radix-ui/react-select@1.2.2` | Dropdown selections |
| Switch | `@radix-ui/react-switch@1.0.3` | Toggle switches |
| Tabs | `@radix-ui/react-tabs@1.0.4` | Tab navigation |
| Tooltip | `@radix-ui/react-tooltip@1.0.7` | Hover tooltips |

**Additional UI Libraries**

| Library | Version | Purpose |
|---------|---------|---------|
| `cmdk` | 1.0.0 | Command palette (Cmd+K) |
| `lucide-react` | 0.365.0 | Icon library |
| `sonner` | 1.3.1 | Toast notifications |
| `react-day-picker` | 8.10.0 | Date picker |
| `recharts` | 2.12.4 | Charts and graphs |
| `framer-motion` | 11.11.7 | Animations |

Sources: [ee/tabby-ui/package.json:22-141]()

### Icon System

The application defines custom icon components in [components/ui/icons.tsx:1-1000]() and also imports from `lucide-react`.

**Custom SVG Icons** (sample)

| Icon Component | Lines | Purpose |
|---------------|-------|---------|
| `IconNextChat` | 61-143 | Chat bubble with gradient |
| `IconOpenAI` | 145-159 | OpenAI logo |
| `IconGitHub` | 178-192 | GitHub logo |
| `IconVercel` | 161-176 | Vercel triangle logo |
| `IconSlack` | 567-624 | Slack logo |
| `IconSpinner` | 335-347 | Loading spinner with animation |
| `IconArrowDown` | 213-225 | Down arrow |
| `IconArrowRight` | 227-239 | Right arrow |
| `IconUser` | 298-315 | User profile icon |
| `IconTrash` | 363-375 | Delete icon |
| `IconCopy` | 427-439 | Copy to clipboard |
| `IconCheck` | 441-457 | Checkmark |
| `IconFile` | 772-789 | File icon |
| `IconDirectorySolid` | 791-805 | Folder icon (filled) |
| `IconSymbolFunction` | 645-661 | Function symbol |
| `IconLogout` | 663-683 | Logout icon |

**Lucide Icons** (re-exported with standardized size)

The following icons are imported from `lucide-react` and wrapped for consistent styling:

- `IconPlus` - Plus sign at [icons.tsx:317-319]()
- `IconMoon` - Moon for dark mode at [icons.tsx:419-421]()
- `IconSun` - Sun for light mode at [icons.tsx:423-425]()
- `IconShare` - Share icon using `Share2` at [icons.tsx:512-517]()

All custom icons apply the `cn('h-4 w-4', className)` pattern for consistent sizing at 16x16px base.

Sources: [ee/tabby-ui/components/ui/icons.tsx:1-1000]()

## State Management and Data Flow

### Form Management

Forms use `react-hook-form@7.48.2` with `zod@3.22.4` validation, integrated with GraphQL mutations via the `useMutation` hook.

**Custom Mutation Hook**

The `useMutation` wrapper at [lib/tabby/gql.ts:62-98]() extends `urql`'s mutation with:
- Form error handling via `makeFormErrorHandler` at [gql.ts:100-120]()
- `onCompleted` and `onError` callbacks
- Support for `extraParams` to pass additional data to cache updates

**Form Error Handling**

The `makeFormErrorHandler` function at [gql.ts:100-120]():
1. Extracts `validation-errors` from GraphQL error extensions
2. Maps errors to form fields using `path` property
3. Sets field-level errors with `form.setError(error.path as any, error)`
4. Falls back to root-level errors for non-validation issues

### Cache Management

**Optimistic Updates**

The cache configuration at [gql.ts:532-539]() defines optimistic responses:
- `upsertUserGroupMembership() { return true }` - Assume success
- `deleteUserGroupMembership() { return true }` - Assume success

**Manual Cache Updates**

Example: After `deleteInvitation` mutation at [gql.ts:165-187]():
```typescript
cache
  .inspectFields('Query')
  .filter(field => field.fieldName === 'invitations')
  .forEach(field => {
    cache.updateQuery(
      { query: listInvitations, variables: field.arguments },
      data => {
        if (data?.invitations?.edges) {
          data.invitations.edges = data.invitations.edges.filter(
            e => e.node.id !== args.id
          )
        }
        return data
      }
    )
  })
```

This pattern:
1. Inspects all cached queries of type `invitations`
2. Filters out the deleted invitation from each cached result
3. Avoids refetching from server

Sources: [ee/tabby-ui/lib/tabby/gql.ts:62-120](), [ee/tabby-ui/lib/tabby/gql.ts:163-530]()

## Integration Points

### Backend Communication

The Web UI communicates exclusively through GraphQL over HTTP, with WebSocket support for real-time features like chat streaming and notifications.

### Authentication Integration

JWT-based authentication with automatic token refresh, supporting multiple authentication providers (OAuth, LDAP, local accounts) configured through the backend.

### Enterprise Features

The Web UI provides interfaces for all enterprise-specific functionality including user management, team organization, repository access control, integration management, and system monitoring.

Sources: [ee/tabby-ui/lib/tabby/gql.ts:34-51](), [ee/tabby-ui/lib/tabby/query.ts:522-549]()

---

# Page: Search and Chat Interface

# Search and Chat Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ee/tabby-ui/app/search/components/assistant-message-section.tsx](ee/tabby-ui/app/search/components/assistant-message-section.tsx)
- [ee/tabby-ui/app/search/components/reading-code-step.tsx](ee/tabby-ui/app/search/components/reading-code-step.tsx)
- [ee/tabby-ui/app/search/components/reading-doc-step.tsx](ee/tabby-ui/app/search/components/reading-doc-step.tsx)
- [ee/tabby-ui/app/search/components/search.tsx](ee/tabby-ui/app/search/components/search.tsx)
- [ee/tabby-ui/app/search/components/types.ts](ee/tabby-ui/app/search/components/types.ts)
- [ee/tabby-ui/components/chat/chat-panel.tsx](ee/tabby-ui/components/chat/chat-panel.tsx)
- [ee/tabby-ui/components/chat/chat.tsx](ee/tabby-ui/components/chat/chat.tsx)
- [ee/tabby-ui/components/chat/code-references.tsx](ee/tabby-ui/components/chat/code-references.tsx)
- [ee/tabby-ui/components/chat/question-answer.tsx](ee/tabby-ui/components/chat/question-answer.tsx)
- [ee/tabby-ui/components/chat/reading-doc-stepper.tsx](ee/tabby-ui/components/chat/reading-doc-stepper.tsx)
- [ee/tabby-ui/components/chat/reading-repo-stepper.tsx](ee/tabby-ui/components/chat/reading-repo-stepper.tsx)
- [ee/tabby-ui/components/message-markdown/doc-detail-view.tsx](ee/tabby-ui/components/message-markdown/doc-detail-view.tsx)
- [ee/tabby-ui/components/message-markdown/index.tsx](ee/tabby-ui/components/message-markdown/index.tsx)
- [ee/tabby-ui/lib/hooks/use-thread-run.ts](ee/tabby-ui/lib/hooks/use-thread-run.ts)
- [ee/tabby-ui/lib/types/chat.ts](ee/tabby-ui/lib/types/chat.ts)
- [ee/tabby-ui/lib/utils/attachment.ts](ee/tabby-ui/lib/utils/attachment.ts)
- [ee/tabby-ui/lib/utils/index.ts](ee/tabby-ui/lib/utils/index.ts)

</details>



## Purpose and Scope

This document describes the web-based search and chat interface in the Tabby UI. It covers the React components that render question-answer conversations, handle streaming responses from the AI, display contextual information (code snippets and documents), and manage user interactions with threads.

For information about the chat panel library used in IDE extensions, see [Chat Panel Component](#5.2). For the overall frontend architecture and build system, see [Frontend Architecture and Build System](#5.3).

## Architecture Overview

The search and chat interface consists of two primary implementations:

1. **Search Page** (`/search`) - Full-page conversation interface with thread persistence and URL routing
2. **Chat Component** - Embeddable chat widget used in IDE extensions and web contexts

Both implementations share common components for message rendering, context display, and streaming response handling.

### Component Hierarchy

```mermaid
graph TD
    SearchPage["Search Component<br/>(search.tsx)"]
    ChatComponent["Chat Component<br/>(chat.tsx)"]
    
    SearchPage --> Header["Header"]
    SearchPage --> MessagesSkeleton["MessagesSkeleton"]
    SearchPage --> UserMessageSection["UserMessageSection"]
    SearchPage --> AssistantMessageSection["AssistantMessageSection"]
    SearchPage --> TextAreaSearch["TextAreaSearch"]
    SearchPage --> DevPanel["DevPanel"]
    
    ChatComponent --> EmptyScreen["EmptyScreen"]
    ChatComponent --> QuestionAnswerList["QuestionAnswerList"]
    ChatComponent --> ChatPanel["ChatPanel"]
    ChatComponent --> ChatScrollAnchor["ChatScrollAnchor"]
    
    QuestionAnswerList --> QuestionAnswerItem["QuestionAnswerItem"]
    QuestionAnswerItem --> UserMessageCard["UserMessageCard"]
    QuestionAnswerItem --> AssistantMessageCard["AssistantMessageCard"]
    
    AssistantMessageCard --> MessageMarkdown["MessageMarkdown"]
    AssistantMessageCard --> CodeReferences["CodeReferences"]
    AssistantMessageCard --> ReadingRepoStepper["ReadingRepoStepper"]
    AssistantMessageCard --> ReadingDocStepper["ReadingDocStepper"]
    
    AssistantMessageSection --> MessageMarkdownAlt["MessageMarkdown"]
    AssistantMessageSection --> ReadingCodeStepper["ReadingCodeStepper"]
    AssistantMessageSection --> ReadingDocStepperAlt["ReadingDocStepper"]
    
    ChatPanel --> PromptForm["PromptForm"]
    ChatPanel --> RepoSelect["RepoSelect"]
    
    MessageMarkdown --> CodeElement["CodeElement"]
    MessageMarkdown --> CitationTag["CitationTag"]
    MessageMarkdown --> SourceTag["SourceTag"]
    MessageMarkdown --> FileTag["FileTag"]
    MessageMarkdown --> SymbolTag["SymbolTag"]
```

**Title:** Component Hierarchy for Search and Chat Interfaces

**Sources:** [ee/tabby-ui/app/search/components/search.tsx:1-1154](), [ee/tabby-ui/components/chat/chat.tsx:1-975](), [ee/tabby-ui/components/chat/question-answer.tsx:1-672](), [ee/tabby-ui/components/message-markdown/index.tsx:1-779](), [ee/tabby-ui/components/chat/chat-panel.tsx:1-401]()

## Search Page Implementation

The `Search` component ([search.tsx:108-1012]()) provides the main conversation interface accessible at `/search` and `/search/{slug}-{threadId}`.

### State Management

```mermaid
graph LR
    subgraph "URL State"
        ThreadIdFromURL["threadIdFromURL<br/>from pathname"]
    end
    
    subgraph "Component State"
        Messages["messages: ConversationMessage[]"]
        ThreadId["threadId: string"]
        IsReady["isReady: boolean"]
        CurrentUserMsgId["currentUserMessageId"]
        CurrentAsstMsgId["currentAssistantMessageId"]
    end
    
    subgraph "Store State"
        PendingUserMsg["pendingUserMessage<br/>(useChatStore)"]
        SelectedModel["selectedModel"]
        SelectedRepo["selectedRepoId"]
    end
    
    subgraph "Server State"
        ThreadData["threadData<br/>(listThreads query)"]
        ThreadMessages["threadMessages<br/>(listThreadMessages query)"]
        ContextInfo["contextInfo<br/>(contextInfoQuery)"]
    end
    
    ThreadIdFromURL -.->|initialize| ThreadId
    PendingUserMsg -.->|on mount| Messages
    ThreadMessages -.->|paginated fetch| Messages
    ThreadData -.->|validate ownership| IsReady
    
    ThreadId -->|used in| ThreadMessages
    Messages -->|pair into| QaPairs["qaPairs"]
    QaPairs -->|render| UserMessageSection
    QaPairs -->|render| AssistantMessageSection
```

**Title:** State Management in Search Component

**Sources:** [ee/tabby-ui/app/search/components/search.tsx:108-260](), [ee/tabby-ui/lib/stores/chat-store.ts]()

### Message Lifecycle

The search page manages message pairs (user question + assistant answer) through a streaming pipeline:

| Phase | State | Actions |
|-------|-------|---------|
| Initialization | `isReady: false` | Load thread messages with pagination (PAGE_SIZE: 30) |
| User Input | `isReady: true` | Create temporary message IDs with `TEMP_MSG_ID_PREFIX` |
| Streaming | `isLoading: true` | Update `currentAssistantMessageId` message content incrementally |
| Completion | `isLoading: false` | Replace temporary IDs with server IDs, persist thread |
| Error | `error: ExtendedCombinedError` | Display error in assistant message |

**Sources:** [ee/tabby-ui/app/search/components/search.tsx:103-106](), [ee/tabby-ui/app/search/components/search.tsx:573-621](), [ee/tabby-ui/app/search/components/search.tsx:413-520]()

## Chat Component Implementation

The `Chat` component ([chat.tsx:74-936]()) provides an embeddable chat interface used in IDE extensions and the tabby-chat-panel library.

### Session State Persistence

The chat component supports session state restoration across webview reloading:

```typescript
interface SessionState {
  threadId?: string
  qaPairs?: QuestionAnswerPair[]
  input?: Content  // TipTap editor content
  relevantContext?: Context[]
  selectedRepoId?: string
}
```

This state is saved and restored through the `storeSessionState` and `fetchSessionState` callbacks ([chat.tsx:98-99](), [chat.tsx:766-818]()).

**Sources:** [ee/tabby-ui/lib/types/chat.ts:224-234](), [ee/tabby-ui/components/chat/chat.tsx:191-196](), [ee/tabby-ui/components/chat/chat.tsx:765-818]()

### Message Format Conversion

The chat component converts between message formats:

```mermaid
graph LR
    subgraph "Input Format"
        UserMsgInput["UserMessageWithOptionalId<br/>{content, selectContext,<br/>relevantContext}"]
    end
    
    subgraph "Internal Format"
        UserMsg["UserMessage<br/>{id, content,<br/>selectContext,<br/>activeContext,<br/>relevantContext}"]
        AssistantMsg["AssistantMessage<br/>{id, content,<br/>attachment,<br/>codeSourceId}"]
    end
    
    subgraph "GraphQL Format"
        CreateMsgInput["CreateMessageInput<br/>{content,<br/>attachments.code}"]
        ThreadRunOptions["ThreadRunOptionsInput<br/>{codeQuery, docQuery,<br/>modelName}"]
    end
    
    UserMsgInput -->|handleSendUserChat| UserMsg
    UserMsg -->|generateRequestPayload| CreateMsgInput
    UserMsg -->|generateRequestPayload| ThreadRunOptions
    
    CreateMsgInput -->|sendUserMessage| AnswerStream["AnswerStream"]
    ThreadRunOptions -->|sendUserMessage| AnswerStream
    
    AnswerStream -.->|streaming updates| AssistantMsg
```

**Title:** Message Format Conversion Pipeline

**Sources:** [ee/tabby-ui/components/chat/chat.tsx:543-601](), [ee/tabby-ui/components/chat/chat.tsx:602-675](), [ee/tabby-ui/lib/types/chat.ts:76-117]()

## Message Display Components

### Question Answer Rendering

The `QuestionAnswerList` component ([question-answer.tsx:62-85]()) renders message pairs with the following structure:

```mermaid
graph TD
    QaPairs["qaPairs: QuestionAnswerPair[]"]
    
    QaPairs --> QaItem1["QuestionAnswerItem #1"]
    QaPairs --> QaItem2["QuestionAnswerItem #2"]
    QaPairs --> QaItemN["QuestionAnswerItem #N"]
    
    QaItem1 --> UserCard1["UserMessageCard<br/>{message.user}"]
    QaItem1 --> Separator1["Separator"]
    QaItem1 --> AssistantCard1["AssistantMessageCard<br/>{message.assistant}"]
    
    UserCard1 --> MyAvatar["MyAvatar"]
    UserCard1 --> MessageMd1["MessageMarkdown<br/>with processed content"]
    UserCard1 --> SelectCtxDisplay["SelectContext display<br/>IconFile/IconTerminalSquare"]
    
    AssistantCard1 --> IconTabby["IconTabby"]
    AssistantCard1 --> ReadingStepper["ReadingRepoStepper /<br/>ReadingDocStepper"]
    AssistantCard1 --> MessageMd2["MessageMarkdown<br/>with citations"]
    AssistantCard1 --> Actions["Copy/Regenerate/Delete"]
```

**Title:** Question-Answer Pair Rendering Structure

**Sources:** [ee/tabby-ui/components/chat/question-answer.tsx:62-122](), [ee/tabby-ui/components/chat/question-answer.tsx:124-237](), [ee/tabby-ui/components/chat/question-answer.tsx:283-581]()

### User Message Card

The `UserMessageCard` component displays user questions with:

- User avatar from `useMe` hook ([question-answer.tsx:126]())
- Message content processed by `convertContextBlockToPlaceholder` ([question-answer.tsx:162-164]())
- Select context display for file or terminal selections ([question-answer.tsx:203-232]())
- Edit and delete actions (owner only) ([question-answer.tsx:239-266]())

**Sources:** [ee/tabby-ui/components/chat/question-answer.tsx:124-237]()

### Assistant Message Card

The `AssistantMessageCard` component ([question-answer.tsx:283-581]()) displays AI responses with:

**Context Sections:**
- Client code contexts from user-provided selections ([question-answer.tsx:305-329]())
- Server code contexts from RAG retrieval ([question-answer.tsx:331-348]())
- Document attachments (web docs, pages, issues, PRs, commits) ([question-answer.tsx:409-428]())

**Reading Steppers:**
- `ReadingRepoStepper` - Shows code search progress ([question-answer.tsx:517-531]())
- `ReadingDocStepper` - Shows document search progress ([question-answer.tsx:543-553]())

**Markdown Rendering:**
- `MessageMarkdown` with citation support ([question-answer.tsx:559-574]())
- Code citations clickable to open files ([question-answer.tsx:480-489]())
- Document citations with hover preview ([question-answer.tsx:649-694]())

**Sources:** [ee/tabby-ui/components/chat/question-answer.tsx:283-581](), [ee/tabby-ui/components/chat/question-answer.tsx:649-778]()

## Context Collection and Display

### Reading Steppers

Reading steppers provide visual feedback during the AI's context collection phase. They display intermediate steps using an accordion interface.

```mermaid
graph TD
    subgraph "Code Reading Steps"
        ReadCodeStepper["ReadingCodeStepper"]
        FileListStep["File List Step<br/>isReadingFileList"]
        SnippetStep["Code Snippets Step<br/>isReadingCode"]
        DocsStep["Codebase Docs Step<br/>isReadingDocs"]
    end
    
    subgraph "Document Reading Steps"
        ReadDocStepper["ReadingDocStepper"]
        PagesStep["Pages Step<br/>readingDoc.sourceIds includes 'page'"]
        WebDocsStep["Web Docs Step<br/>readingDoc.sourceIds"]
    end
    
    subgraph "Data Types"
        CodeFileList["codeFileList<br/>MessageAttachmentCodeFileList"]
        ServerCode["serverCodeContexts<br/>RelevantCodeContext[]"]
        ClientCode["clientCodeContexts<br/>RelevantCodeContext[]"]
        AttachmentDocs["docs<br/>AttachmentDocItem[]"]
        WebDocs["webDocs"]
        Pages["pages"]
    end
    
    FileListStep -->|displays| CodeFileList
    SnippetStep -->|displays| ServerCode
    SnippetStep -->|displays| ClientCode
    DocsStep -->|displays| AttachmentDocs
    
    PagesStep -->|displays| Pages
    WebDocsStep -->|displays| WebDocs
    
    ReadCodeStepper -.->|loading states| FileListStep
    ReadCodeStepper -.->|loading states| SnippetStep
    ReadCodeStepper -.->|loading states| DocsStep
    
    ReadDocStepper -.->|loading states| PagesStep
    ReadDocStepper -.->|loading states| WebDocsStep
```

**Title:** Reading Stepper Architecture and Data Flow

**Sources:** [ee/tabby-ui/app/search/components/reading-code-step.tsx:71-94](), [ee/tabby-ui/app/search/components/reading-doc-step.tsx:42-76](), [ee/tabby-ui/components/chat/reading-repo-stepper.tsx:59-76]()

### Context Item Display

Each context item (code or document) is rendered with:

**Code Context:**
- File icon and filepath ([reading-code-step.tsx:397-410]())
- Line range display using `CodeRangeLabel` ([reading-code-step.tsx:411-413]())
- Scores display (RRF, BM25, embedding) in developer mode ([reading-code-step.tsx:428-447]())
- Click handler to open in code browser ([assistant-message-section.tsx:256-263]())

**Document Context:**
- Favicon or source icon ([doc-detail-view.tsx:84-105]())
- Title with click to open ([doc-detail-view.tsx:107-118]())
- Author and status badges for issues/PRs ([doc-detail-view.tsx:119-127]())
- Content preview (normalized markdown) ([doc-detail-view.tsx:128-130]())

**Sources:** [ee/tabby-ui/app/search/components/reading-code-step.tsx:377-476](), [ee/tabby-ui/components/message-markdown/doc-detail-view.tsx:32-137]()

## Streaming Response Handling

### Thread Run Hook

The `useThreadRun` hook ([use-thread-run.ts:332-569]()) manages streaming responses through GraphQL subscriptions.

**Subscription Types:**
- `CreateThreadAndRunSubscription` - Creates new thread and runs ([use-thread-run.ts:28-141]())
- `CreateThreadRunSubscription` - Adds to existing thread ([use-thread-run.ts:143-256]())

**Answer Stream Updates:**

```typescript
interface AnswerStream {
  threadId?: string
  userMessageId?: string
  assistantMessageId?: string
  content: string
  attachmentsCode?: ThreadAssistantMessageAttachmentCodeHits
  attachmentsDoc?: ThreadAssistantMessageAttachmentDocHits
  attachmentsFileList?: { codeFileList, truncated }
  relevantQuestions?: string[]
  isReadingCode: boolean
  isReadingFileList: boolean
  isReadingDocs: boolean
  completed: boolean
}
```

**Sources:** [ee/tabby-ui/lib/hooks/use-thread-run.ts:271-291](), [ee/tabby-ui/lib/hooks/use-thread-run.ts:332-409]()

### Event Processing

The `combineAnswerStream` function ([use-thread-run.ts:345-408]()) processes incoming GraphQL subscription events:

| Event Type | Update Action |
|------------|---------------|
| `ThreadCreated` | Set `threadId` |
| `ThreadUserMessageCreated` | Set `userMessageId` |
| `ThreadAssistantMessageCreated` | Set `assistantMessageId` |
| `ThreadAssistantMessageReadingCode` | Set `isReadingCode: true`, store `readingCode` |
| `ThreadAssistantMessageReadingDoc` | Set `isReadingDocs: true`, store `readingDoc` |
| `ThreadAssistantMessageAttachmentsCodeFileList` | Set `isReadingFileList: false`, store file list |
| `ThreadAssistantMessageAttachmentsCode` | Set `isReadingCode: false`, store code hits |
| `ThreadAssistantMessageAttachmentsDoc` | Set `isReadingDocs: false`, store doc hits |
| `ThreadAssistantMessageContentDelta` | Append `delta` to `content` |
| `ThreadAssistantMessageCompleted` | Set `completed: true`, store debug data |
| `ThreadRelevantQuestions` | Store relevant questions |

**Sources:** [ee/tabby-ui/lib/hooks/use-thread-run.ts:345-408]()

### Streaming Integration

Both Search and Chat components integrate streaming responses:

**Search Component:**
```typescript
const { sendUserMessage, isLoading, error, answer, stop, regenerate } = 
  useThreadRun({ threadId })

useEffect(() => {
  // Update messages from answer stream
  currentAssistantMessage.content = answer.content
  currentAssistantMessage.attachment = {
    code: answer.attachmentsCode?.map(...),
    doc: answer.attachmentsDoc?.map(...)
  }
  currentAssistantMessage.isReadingCode = answer.isReadingCode
  // ...
}, [isLoading, answer])
```

**Sources:** [ee/tabby-ui/app/search/components/search.tsx:283-293](), [ee/tabby-ui/app/search/components/search.tsx:413-520]()

**Chat Component:**
```typescript
const { sendUserMessage, isLoading, error, answer } = 
  useThreadRun({ threadId })

useEffect(() => {
  const nextAssistantMessage = {
    ...lastQaPairs.assistant,
    content: answer.content,
    attachment: { code: answer.attachmentsCode?.map(...) }
  }
  setQaPairs([...prev.slice(0, -1), { user, assistant: nextAssistantMessage }])
}, [answer, isLoading])
```

**Sources:** [ee/tabby-ui/components/chat/chat.tsx:393-489]()

## Markdown Rendering

### Message Markdown Component

The `MessageMarkdown` component ([message-markdown/index.tsx:109-399]()) renders AI responses with enhanced markdown features.

**Processing Pipeline:**

```mermaid
graph LR
    subgraph "Input"
        RawMarkdown["Raw markdown string"]
        Attachments["attachmentCode<br/>attachmentDocs<br/>attachmentClientCode"]
    end
    
    subgraph "Pre-processing"
        FormatHTML["formatCustomHTMLBlockTags"]
        EncodeMention["encodeMentionPlaceHolder"]
    end
    
    subgraph "Markdown Parsing"
        ReactMarkdown["MemoizedReactMarkdown"]
        RemarkGfm["remarkGfm plugin"]
        RehypeRaw["rehypeRaw plugin"]
        RehypeSanitize["rehypeSanitize plugin"]
    end
    
    subgraph "Custom Components"
        ParagraphComp["p component<br/>processMessagePlaceholder"]
        CodeComp["code component<br/>CodeElement"]
        ThinkBlock["think component<br/>ThinkBlock"]
    end
    
    subgraph "Placeholder Processing"
        CitationRegex["MARKDOWN_CITATION_REGEX<br/>[[1]]"]
        SourceRegex["MARKDOWN_SOURCE_REGEX<br/>[[source:id]]"]
        FileRegex["MARKDOWN_FILE_REGEX<br/>[[file:...]]"]
        SymbolRegex["MARKDOWN_SYMBOL_REGEX<br/>[[symbol:...]]"]
    end
    
    RawMarkdown --> FormatHTML
    FormatHTML --> EncodeMention
    EncodeMention --> ReactMarkdown
    
    ReactMarkdown --> RemarkGfm
    ReactMarkdown --> RehypeRaw
    ReactMarkdown --> RehypeSanitize
    
    ReactMarkdown --> ParagraphComp
    ReactMarkdown --> CodeComp
    ReactMarkdown --> ThinkBlock
    
    ParagraphComp --> CitationRegex
    ParagraphComp --> SourceRegex
    ParagraphComp --> FileRegex
    ParagraphComp --> SymbolRegex
    
    CitationRegex -.->|resolves to| CitationTag
    SourceRegex -.->|resolves to| SourceTag
    FileRegex -.->|resolves to| FileTag
    SymbolRegex -.->|resolves to| SymbolTag
    
    Attachments -.->|indexed by| CitationTag
```

**Title:** Markdown Rendering and Placeholder Processing Pipeline

**Sources:** [ee/tabby-ui/components/message-markdown/index.tsx:109-399](), [ee/tabby-ui/components/message-markdown/index.tsx:152-257]()

### Citation System

Citations link markdown text to code and document attachments:

**Citation Syntax:**
- `[[1]]`, `[[2]]`, etc. - Reference attachments by 1-based index

**Citation Resolution:**
```typescript
const messageAttachments = [
  ...attachmentDocs.map(item => ({ type: 'doc', data: item })),
  ...attachmentClientCode.map(item => ({ type: 'code', data: item })),
  ...attachmentCode.map(item => ({ type: 'code', data: item }))
]

const citationSource = messageAttachments[citationIndex - 1]
```

**Citation Display:**
- Code citations: Hoverable badge with filepath and line range ([message-markdown/index.tsx:697-778]())
- Doc citations: Hoverable badge with document preview ([message-markdown/index.tsx:649-694]())

**Sources:** [ee/tabby-ui/components/message-markdown/index.tsx:131-150](), [ee/tabby-ui/components/message-markdown/index.tsx:182-198](), [ee/tabby-ui/components/message-markdown/index.tsx:460-484]()

### Special Markdown Tags

The system supports custom inline tags for referencing code entities:

| Tag Pattern | Purpose | Component |
|-------------|---------|-----------|
| `[[source:{id}]]` | Reference repository or doc source | `SourceTag` ([message-markdown/index.tsx:487-518]()) |
| `[[file:{encoded}]]` | Reference file path | `FileTag` ([message-markdown/index.tsx:520-570]()) |
| `[[symbol:{encoded}]]` | Reference code symbol with location | `SymbolTag` ([message-markdown/index.tsx:572-616]()) |
| `[[command:{name}]]` | Display context command | `ContextCommandTag` ([message-markdown/index.tsx:618-647]()) |

**Sources:** [ee/tabby-ui/lib/constants/regex.ts](), [ee/tabby-ui/components/message-markdown/index.tsx:201-236]()

## User Interactions

### Chat Panel

The `ChatPanel` component ([chat-panel.tsx:65-370]()) provides the input interface:

**Features:**
- Repository selector ([chat-panel.tsx:257-264]())
- Active selection badge (current file context) ([chat-panel.tsx:265-300]())
- Relevant context badges (attached files/terminal) ([chat-panel.tsx:302-356]())
- Prompt form with TipTap editor ([chat-panel.tsx:358-363]())
- Action buttons (Stop, Regenerate, Share, Clear) ([chat-panel.tsx:181-250]())

**Context Badge Display:**
```typescript
// Active selection - current file/terminal being edited
{activeSelection && (
  <Badge>
    <IconFileText />
    <ContextLabel context={activeSelection} />
    <Button onClick={() => updateEnableActiveSelection(!enabled)}>
      {enableActiveSelection ? <IconEye /> : <IconEyeOff />}
    </Button>
  </Badge>
)}

// Relevant context - user-attached files
{relevantContext.map((item, idx) => (
  <Badge onClick={() => openInEditor(item)}>
    <ContextLabel context={item} />
    <Button onClick={() => removeRelevantContext(idx)}>
      <IconRemove />
    </Button>
  </Badge>
))}
```

**Sources:** [ee/tabby-ui/components/chat/chat-panel.tsx:265-356](), [ee/tabby-ui/components/chat/chat-panel.tsx:372-400]()

### Message Actions

**User Message Actions:**
- Edit: Loads message into input, deletes message pair ([chat.tsx:302-346]())
- Delete: Removes message pair from thread ([chat.tsx:243-256]())

**Assistant Message Actions:**
- Regenerate: Deletes and resends with same input ([chat.tsx:258-300](), [search.tsx:624-704]())
- Delete: Removes entire message pair ([search.tsx:718-757]())
- Copy: Copies content with citation links ([question-answer.tsx:583-606]())
- Edit: Inline editing for search page ([assistant-message-section.tsx:476-564]())

**Sources:** [ee/tabby-ui/components/chat/chat.tsx:243-346](), [ee/tabby-ui/app/search/components/search.tsx:624-757](), [ee/tabby-ui/components/chat/question-answer.tsx:608-634]()

### Thread Sharing

Both implementations support thread sharing:

**Search Page:**
```typescript
const updateThreadURL = (threadId: string) => {
  const slug = slugify(title)
  const slugWithThreadId = compact([slug, threadId]).join('-')
  return location.origin + `/search/${slugWithThreadId}`
}

const onClickShare = async () => {
  await setThreadPersisted({ threadId })
  copyToClipboard(updateThreadURL(threadId))
}
```

**Chat Panel:**
```typescript
const slugWithThreadId = useMemo(() => {
  const title = getTitleFromMessages([], qaPairs[0]?.user.content)
  const slug = slugify(title)
  return compact([slug, threadId]).join('-')
}, [qaPairs, threadId])

const handleShareThread = async () => {
  await setThreadPersisted({ threadId })
  copyToClipboard(`${window.location.origin}/search/${slugWithThreadId}`)
}
```

**Sources:** [ee/tabby-ui/app/search/components/search.tsx:267-281](), [ee/tabby-ui/app/search/components/search.tsx:1098-1137](), [ee/tabby-ui/components/chat/chat-panel.tsx:91-134]()

## Type Definitions

### Core Message Types

```typescript
interface FileContext {
  kind: 'file'
  filepath: string      // URI, git path, or relative path
  baseDir?: string      // Local workspace URI
  range?: { start: number; end: number }
  content: string
  gitUrl?: string       // Git repository URL
  commit?: string       // Commit SHA
}

interface TerminalContext {
  kind: 'terminal'
  name: string
  processId: number | undefined
  selection: string
}

type Context = FileContext | TerminalContext
```

```typescript
interface UserMessage {
  id: string
  content: string
  selectContext?: Context        // Selected code for "explain this"
  relevantContext?: Context[]    // Attached context files
  activeContext?: Context        // Active editor selection
}

interface AssistantMessage {
  id: string
  content: string
  error?: string
  attachment?: {
    clientCode?: Array<MessageAttachmentClientCode>
    code: Array<AttachmentCodeItem>
    doc: Array<AttachmentDocItem>
    codeFileList?: MessageAttachmentCodeFileList
  }
  readingCode?: ThreadAssistantMessageReadingCode
  readingDoc?: ThreadAssistantMessageReadingDoc
  isReadingCode?: boolean
  isReadingFileList?: boolean
  isReadingDocs?: boolean
  codeSourceId?: string
}

interface QuestionAnswerPair {
  user: UserMessage
  assistant?: AssistantMessage
}
```

**Sources:** [ee/tabby-ui/lib/types/chat.ts:18-117](), [ee/tabby-ui/app/search/components/types.ts:12-36]()

### Attachment Types

```typescript
type AttachmentCodeItem = {
  content: string
  filepath: string
  gitUrl: string
  startLine?: number
  language: string
  isClient?: boolean  // Client-provided vs. RAG-retrieved
  extra?: {
    scores?: { rrf: number; bm25: number; embedding: number }
  }
}

type AttachmentDocItem = 
  | MessageAttachmentWebDoc      // { title, link, content }
  | MessageAttachmentIssueDoc    // { title, link, body, closed }
  | MessageAttachmentPullDoc     // { title, link, body, merged }
  | MessageAttachmentCommitDoc   // { sha, message, author }
  | MessageAttachmentPageDoc     // { title, link, content }
  | MessageAttachmentIngestedDoc // { id, title, body }
```

**Sources:** [ee/tabby-ui/lib/types/chat.ts:199-217]()

---

# Page: Chat Panel Component

# Chat Panel Component

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/tabby-chat-panel/package.json](clients/tabby-chat-panel/package.json)
- [clients/tabby-chat-panel/src/index.ts](clients/tabby-chat-panel/src/index.ts)
- [clients/tabby-chat-panel/src/react.ts](clients/tabby-chat-panel/src/react.ts)
- [clients/vscode/src/chat/chatPanel.ts](clients/vscode/src/chat/chatPanel.ts)
- [clients/vscode/src/git/GitProvider.ts](clients/vscode/src/git/GitProvider.ts)
- [clients/vscode/src/lsp/GitProviderFeature.ts](clients/vscode/src/lsp/GitProviderFeature.ts)
- [ee/tabby-ui/app/chat/page.tsx](ee/tabby-ui/app/chat/page.tsx)
- [ee/tabby-ui/app/files/components/chat-side-bar.tsx](ee/tabby-ui/app/files/components/chat-side-bar.tsx)

</details>



## Purpose and Scope

The Chat Panel Component is a reusable React-based UI library (`tabby-chat-panel`) that provides chat functionality across multiple contexts. It enables AI-assisted conversations with code awareness and can be embedded in both web applications and IDE extensions through an iframe-based architecture. The component handles initialization, message passing, and integration with the Tabby server's GraphQL API.

For information about the underlying chat service and thread management on the server side, see [Thread and Answer Services](#4.3). For details about IDE-specific integrations, see [Tabby Agent (Language Server)](#6.1) and [VS Code Extension](#6.2).

## Architecture Overview

The `tabby-chat-panel` library follows a client-server pattern where the chat UI runs inside an iframe and communicates with the host application through the `tabby-threads` message-passing library. This architecture enables the same chat interface to be reused across different environments (web, VSCode, IntelliJ, etc.) without modification.

```mermaid
graph TB
    subgraph "Host Application Context"
        WebApp["Web App<br/>(Next.js)"]
        VSCodeExt["VSCode Extension<br/>(TypeScript)"]
        IntelliJPlugin["IntelliJ Plugin<br/>(Kotlin)"]
        
        ClientAPI["ClientApi Interface<br/>(tabby-threads)"]
    end
    
    subgraph "Iframe Context"
        ChatPage["chat/page.tsx<br/>(Server Side)"]
        ServerAPI["ServerApi Interface<br/>(tabby-threads)"]
        ChatComponent["Chat Component<br/>(UI)"]
    end
    
    subgraph "Communication Layer"
        TabbyThreads["tabby-threads<br/>PostMessage Bridge"]
    end
    
    subgraph "Backend Services"
        GraphQLAPI["GraphQL API<br/>(Thread Management)"]
        HTTPRoutes["HTTP REST API<br/>(Completions)"]
    end
    
    WebApp --> ClientAPI
    VSCodeExt --> ClientAPI
    IntelliJPlugin --> ClientAPI
    
    ClientAPI <-->|"postMessage"| TabbyThreads
    TabbyThreads <-->|"postMessage"| ServerAPI
    
    ServerAPI --> ChatPage
    ChatPage --> ChatComponent
    
    ChatComponent --> GraphQLAPI
    ChatComponent --> HTTPRoutes
    
    ClientAPI -.->|"openInEditor<br/>readWorkspaceGitRepositories<br/>getActiveEditorSelection"| VSCodeExt
    ClientAPI -.->|"refresh<br/>openExternal"| WebApp
```

**Chat Panel Architecture with Iframe Communication**

Sources: [clients/tabby-chat-panel/src/react.ts:1-36](), [ee/tabby-ui/app/chat/page.tsx:1-476](), [ee/tabby-ui/app/files/components/chat-side-bar.tsx:1-271]()

## Package Structure

The `tabby-chat-panel` package is organized as a TypeScript library with React bindings, published as an npm package with dual module format support (ESM and CommonJS).

| Export Path | Purpose | Entry Point |
|-------------|---------|-------------|
| `tabby-chat-panel` | Core types and utilities | `dist/index.mjs` / `dist/index.cjs` |
| `tabby-chat-panel/react` | React hooks (`useClient`, `useServer`) | `dist/react.mjs` / `dist/react.cjs` |

The package exports several key modules from [clients/tabby-chat-panel/src/index.ts:1-8]():
- `TABBY_CHAT_PANEL_API_VERSION` - Semantic version for API compatibility checking
- Type definitions from `./types` - TypeScript interfaces for API contracts
- Thread utilities from `./thread` - Client/server creation functions
- Server API from `./server` - Server-side interface definitions
- Client API from `./client` - Client-side interface definitions

**Dependencies:**
- `react` (18.2.0) - UI framework
- `semver` (^7.6.0) - Version compatibility checking
- `tabby-threads` (workspace) - PostMessage communication abstraction

Sources: [clients/tabby-chat-panel/package.json:1-80](), [clients/tabby-chat-panel/src/index.ts:1-8]()

## Client-Server API Contracts

The communication between host and iframe follows a bidirectional API pattern with versioned interfaces. The server (iframe) exposes capabilities for the host to invoke, while the client (host) provides environment-specific functionality.

```mermaid
sequenceDiagram
    participant Host as Host Application
    participant Client as ClientApi
    participant Threads as tabby-threads
    participant Server as ServerApi
    participant ChatUI as Chat UI

    Host->>Client: useClient(iframeRef, api)
    ChatUI->>Server: useServer(api)
    
    Client->>Threads: createThreadFromIframe
    Server->>Threads: createThreadFromInsideIframe
    
    Note over Threads: Establish PostMessage Channel
    
    Host->>Client: init({fetcherOptions})
    Client->>Threads: postMessage
    Threads->>Server: forward message
    Server->>ChatUI: initialize with auth token
    
    Host->>Client: executeCommand(command)
    Client->>Threads: postMessage
    Threads->>Server: forward command
    Server->>ChatUI: execute chat command
    
    ChatUI->>Server: openInEditor(location)
    Server->>Threads: postMessage
    Threads->>Client: forward request
    Client->>Host: open file in editor
```

**Initialization and Command Flow**

### ServerApi Interface

The server (chat panel running in iframe) exposes these methods that the host can invoke:

| Method | Parameters | Purpose |
|--------|-----------|---------|
| `init` | `InitRequest` | Initialize chat panel with authentication options |
| `getVersion` | - | Returns API version for compatibility checking |
| `executeCommand` | `ChatCommand` | Execute chat commands (explain, fix, generate docs, etc.) |
| `showError` | `ErrorMessage` | Display error message in chat UI |
| `cleanError` | - | Clear displayed error message |
| `addRelevantContext` | `EditorContext` | Add code context to current conversation |
| `updateTheme` | `style: string, themeClass: string` | Sync theme with host application |
| `updateActiveSelection` | `EditorContext | null` | Update currently selected code context |
| `navigate` | `ChatView` | Navigate to different views (history, new-chat) |

### ClientApi Interface

The client (host application) exposes these methods that the server can invoke:

| Method | Parameters | Return Type | Purpose |
|--------|-----------|-------------|---------|
| `refresh` | - | `Promise<void>` | Reload the chat panel |
| `onLoaded` | `{apiVersion: string}` | - | Notification when iframe loaded |
| `openInEditor` | `FileLocation` | `Promise<boolean>` | Open file at location in editor |
| `openExternal` | `url: string` | `Promise<void>` | Open URL in external browser |
| `readWorkspaceGitRepositories` | - | `Promise<GitRepository[]>` | Get list of git repositories |
| `getActiveEditorSelection` | - | `Promise<EditorContext | null>` | Get currently selected code |
| `getActiveTerminalSelection` | - | `Promise<string | null>` | Get terminal selection (optional) |
| `onCopy` | `content: string` | - | Handle copy to clipboard |
| `onApplyInEditor` | `content: string` | - | Apply code changes in editor |
| `onApplyInEditorV2` | `edit: ApplyEdit` | - | Apply structured edits (newer API) |
| `lookupSymbol` | `symbol: string` | `Promise<Location[]>` | Find symbol locations |
| `listFileInWorkspace` | - | `Promise<string[]>` | List workspace files |
| `readFileContent` | `path: string` | `Promise<string>` | Read file content |
| `listSymbols` | `path: string` | `Promise<Symbol[]>` | List symbols in file |
| `runShell` | `command: string` | `Promise<ShellResult>` | Execute shell command |
| `getChanges` | - | `Promise<Changes>` | Get git diff information |
| `fetchSessionState` | - | `Promise<Record<string, any>>` | Retrieve persisted state |
| `storeSessionState` | `state: Record<string, any>` | - | Persist state |
| `onKeyboardEvent` | `type: string, event: KeyboardEventInit` | - | Forward keyboard events |

Sources: [ee/tabby-ui/app/chat/page.tsx:129-177](), [ee/tabby-ui/app/files/components/chat-side-bar.tsx:79-102]()

## React Hook API

The library provides two React hooks that abstract the iframe communication setup: `useClient` for the host side and `useServer` for the iframe side.

### useClient Hook

Used by host applications to establish communication with the chat panel iframe. [clients/tabby-chat-panel/src/react.ts:7-20]()

```typescript
function useClient(
  iframeRef: RefObject<HTMLIFrameElement>, 
  api: ClientApi
): ServerApiList | null
```

**Implementation Details:**
1. Creates a thread using `createThreadFromIframe` with the iframe element and exposed API
2. Returns a `ServerApiList` object containing versioned API methods (e.g., `client['0.8.0'].init()`)
3. Automatically establishes the PostMessage channel when the iframe ref becomes available

### useServer Hook

Used by the chat panel (inside iframe) to establish communication with the host. [clients/tabby-chat-panel/src/react.ts:22-36]()

```typescript
function useServer(api: ServerApi): ClientApi | null
```

**Implementation Details:**
1. Detects if running inside an iframe (`window.self !== window.top`)
2. Creates a thread using `createThreadFromInsideIframe` with the exposed server API
3. Returns the `ClientApi` object for invoking host methods

Sources: [clients/tabby-chat-panel/src/react.ts:1-36]()

## Integration in Web UI Context

The web application integrates the chat panel in two primary contexts: standalone chat page and file browser sidebar.

### Standalone Chat Page

The main chat page at `/chat` implements the server side of the communication pattern. [ee/tabby-ui/app/chat/page.tsx:50-473]()

```mermaid
graph LR
    subgraph "ChatPage Component State"
        FetcherOptions["fetcherOptions<br/>(auth token)"]
        ThreadId["threadId<br/>(current conversation)"]
        PendingCommand["pendingCommand<br/>(queued actions)"]
        ErrorMessage["errorMessage<br/>(display state)"]
        ChatRef["chatRef<br/>(Chat component ref)"]
    end
    
    subgraph "useServer Hook"
        ServerImpl["Server Implementation<br/>{init, executeCommand, navigate, etc}"]
    end
    
    subgraph "Communication Handlers"
        InitHandler["init()<br/>Save fetcherOptions"]
        ExecuteHandler["executeCommand()<br/>Forward to chatRef"]
        ThemeHandler["updateTheme()<br/>Apply CSS variables"]
        SelectionHandler["updateActiveSelection()<br/>Update context"]
    end
    
    subgraph "UI Components"
        Chat["Chat Component<br/>(thread display)"]
        HistoryView["HistoryView<br/>(thread history)"]
        StaticContent["StaticContent<br/>(loading/error)"]
    end
    
    ServerImpl --> InitHandler
    ServerImpl --> ExecuteHandler
    ServerImpl --> ThemeHandler
    ServerImpl --> SelectionHandler
    
    InitHandler --> FetcherOptions
    ExecuteHandler --> ChatRef
    ThemeHandler -.->|"Apply HSL colors"| Document
    SelectionHandler --> ChatRef
    
    FetcherOptions --> Chat
    ThreadId --> Chat
    ErrorMessage --> StaticContent
    ChatRef --> Chat
```

**ChatPage Component Architecture**

**Key Initialization Flow:**
1. Component detects client type from query parameter (`?client=vscode`)
2. `useServer` hook establishes iframe communication [ee/tabby-ui/app/chat/page.tsx:129-177]()
3. Host calls `init()` with `fetcherOptions` containing authentication token [ee/tabby-ui/app/chat/page.tsx:130-141]()
4. `fetcherOptions` saved to session storage (for IDE contexts) [ee/tabby-ui/app/chat/page.tsx:134-136]()
5. Server calls `onLoaded()` to notify host of readiness [ee/tabby-ui/app/chat/page.tsx:254-259]()
6. Pending commands executed after chat component mounts [ee/tabby-ui/app/chat/page.tsx:282-300]()

**Theme Synchronization:**
The `updateTheme` handler converts CSS color values to HSL format for consistent theming across light/dark modes [ee/tabby-ui/app/chat/page.tsx:155-174]():
- Parses style string into key-value pairs
- Converts `#hex` and `rgb()` colors to HSL
- Applies to `document.documentElement.style.cssText`
- Adds client-specific CSS class (`client-vscode`, `client-intellij`, etc.)

**Keyboard Event Forwarding:**
VSCode webview has limitations with keyboard shortcuts in nested iframes. The component implements a workaround [ee/tabby-ui/app/chat/page.tsx:213-232]():
- Listens for keyboard events (`keydown`, `keyup`, `keypress`)
- For macOS VSCode, intercepts Cmd+C/V/X/A and executes via `document.execCommand()`
- Forwards other events to host via `server.onKeyboardEvent()`

Sources: [ee/tabby-ui/app/chat/page.tsx:50-473]()

### File Browser Sidebar Integration

The chat panel is also embedded in the file browser as a sidebar. [ee/tabby-ui/app/files/components/chat-side-bar.tsx:31-234]()

```mermaid
graph TB
    subgraph "ChatSideBar Component"
        Visibility["chatSideBarVisible<br/>(SourceCodeBrowserContext)"]
        ActiveRepo["activeRepo<br/>(current repository)"]
        IframeRef["iframeRef<br/>(iframe element)"]
    end
    
    subgraph "Client Implementation"
        ClientAPI["useClient Hook"]
        OpenEditor["openInEditor()<br/>Navigate to file location"]
        ReadRepos["readWorkspaceGitRepositories()<br/>Return activeRepo"]
        GetSelection["getActiveEditorSelection()<br/>Get code selection from editor"]
    end
    
    subgraph "Event Emitter Bridge"
        QuickAction["quick_action_command<br/>(explain, fix, etc.)"]
        SelectionChange["selection_change<br/>(editor selection updates)"]
    end
    
    subgraph "Code Editor Integration"
        TextEditorView["textEditorViewRef<br/>(CodeMirror instance)"]
        ActiveEntry["activeEntryInfo<br/>(current file)"]
        GetActiveSelection["getActiveSelection()<br/>Extract selection details"]
    end
    
    Visibility --> IframeRef
    IframeRef --> ClientAPI
    
    ClientAPI --> OpenEditor
    ClientAPI --> ReadRepos
    ClientAPI --> GetSelection
    
    QuickAction -.->|"Forward to iframe"| ClientAPI
    SelectionChange -.->|"updateActiveSelection"| ClientAPI
    
    GetSelection --> TextEditorView
    GetSelection --> ActiveEntry
    TextEditorView --> GetActiveSelection
```

**File Browser Integration Architecture**

**Key Features:**

1. **Lazy Initialization**: Component only renders when `chatSideBarVisible` becomes true [ee/tabby-ui/app/files/components/chat-side-bar.tsx:40-44]()

2. **Quick Actions**: External UI elements can trigger chat commands via event emitter [ee/tabby-ui/app/files/components/chat-side-bar.tsx:46-59]()

3. **Code Browser Integration**: `openInEditor` navigates to file locations within the web-based code browser [ee/tabby-ui/app/files/components/chat-side-bar.tsx:130-160]():
   - Matches git URL to local repository mapping
   - Resolves default branch ref
   - Generates entry path with line hash
   - Handles markdown files in plain mode

4. **Selection Context**: Extracts code selection from CodeMirror editor [ee/tabby-ui/app/files/components/chat-side-bar.tsx:168-195]():
   - Reads from `textEditorViewRef.current`
   - Builds `EditorFileContext` with git filepath
   - Includes line range and content

5. **Repository Context**: Returns the active repository as workspace context [ee/tabby-ui/app/files/components/chat-side-bar.tsx:162-166]()

Sources: [ee/tabby-ui/app/files/components/chat-side-bar.tsx:1-271]()

## Integration in IDE Context

IDE extensions integrate the chat panel through webviews, using the same iframe-based architecture but with IDE-specific client implementations.

### VSCode Extension Integration

The VSCode extension creates a chat panel webview that embeds the chat UI. [clients/vscode/src/chat/chatPanel.ts:6-17]()

```mermaid
sequenceDiagram
    participant Extension as VSCode Extension
    participant WebviewPanel as window.createWebviewPanel
    participant ChatWebview as ChatWebview Class
    participant LSPClient as Tabby Agent (LSP)
    participant GitProvider as GitProvider
    
    Extension->>WebviewPanel: createWebviewPanel("tabby.chat.panel")
    Note over WebviewPanel: retainContextWhenHidden: true
    
    Extension->>ChatWebview: new ChatWebview(context, client, gitProvider)
    ChatWebview->>WebviewPanel: init(panel.webview)
    
    Note over ChatWebview: Load HTML with iframe to /chat
    Note over ChatWebview: Implement ClientApi methods
    
    ChatWebview->>GitProvider: readWorkspaceGitRepositories()
    GitProvider-->>ChatWebview: Repository[]
    
    ChatWebview->>LSPClient: Forward completion requests
    LSPClient-->>ChatWebview: Completion responses
    
    WebviewPanel->>ChatWebview: onDidDispose()
    ChatWebview->>ChatWebview: dispose()
```

**VSCode Chat Panel Initialization Flow**

**VSCode-Specific Client Capabilities:**

1. **Git Integration**: The `GitProvider` class provides repository information [clients/vscode/src/git/GitProvider.ts:6-102]():
   - Accesses VSCode's built-in Git extension API [clients/vscode/src/git/GitProvider.ts:11-32]()
   - Lists repositories in workspace [clients/vscode/src/git/GitProvider.ts:42-44]()
   - Retrieves remote URLs (origin, upstream) [clients/vscode/src/git/GitProvider.ts:78-88]()
   - Generates git diff for staged/unstaged changes [clients/vscode/src/git/GitProvider.ts:58-76]()

2. **LSP Feature Registration**: Git capabilities exposed through LSP protocol [clients/vscode/src/lsp/GitProviderFeature.ts:12-79]():
   - `GitRepositoryRequest` - Returns repository root, remote URL, and remotes list [clients/vscode/src/lsp/GitProviderFeature.ts:41-58]()
   - `GitDiffRequest` - Returns diff string for cached/uncached changes [clients/vscode/src/lsp/GitProviderFeature.ts:61-72]()

3. **File Navigation**: `openInEditor` opens files at specific line/column positions using VSCode's editor API

4. **Symbol Lookup**: `lookupSymbol` uses VSCode's workspace symbol provider for go-to-definition functionality

Sources: [clients/vscode/src/chat/chatPanel.ts:1-17](), [clients/vscode/src/git/GitProvider.ts:1-102](), [clients/vscode/src/lsp/GitProviderFeature.ts:1-79]()

## State Management and Persistence

The chat panel supports optional session state persistence, allowing conversations and UI state to survive panel reloads.

### Session State API

If the host implements both `fetchSessionState` and `storeSessionState`, the chat component uses them for persistence [ee/tabby-ui/app/chat/page.tsx:426-427]():

```typescript
// Check if persistence is supported
const supportsStoreAndFetchSessionState = 
  server?.storeSessionState && server?.fetchSessionState

// Pass to Chat component
<Chat
  fetchSessionState={
    supportsStoreAndFetchSessionState ? fetchSessionState : undefined
  }
  storeSessionState={
    supportsStoreAndFetchSessionState ? storeSessionState : undefined
  }
/>
```

**Web Context Implementation:**
In web contexts, session state is passed through but ultimately handled by the `Chat` component itself [ee/tabby-ui/app/chat/page.tsx:318-324]():
- `fetchSessionState()` calls `server?.fetchSessionState?.()`
- `storeSessionState(state)` calls `server?.storeSessionState?.(state)`

**IDE Context Implementation:**
IDE extensions typically store state in their own extension storage (e.g., VSCode's `context.globalState` or `context.workspaceState`), enabling state to persist across:
- Panel close/reopen
- IDE restart
- Window reload

### Pending State Queue

Before the chat component fully loads, the page maintains a queue of pending actions [ee/tabby-ui/app/chat/page.tsx:58-64]():
- `pendingCommand` - Chat command to execute after load
- `pendingRelevantContexts` - Code contexts to add after load
- `pendingActiveSelection` - Active selection to set after load

This queue is flushed in `onChatLoaded()` callback [ee/tabby-ui/app/chat/page.tsx:282-300]().

Sources: [ee/tabby-ui/app/chat/page.tsx:58-64](), [ee/tabby-ui/app/chat/page.tsx:276-330](), [ee/tabby-ui/app/chat/page.tsx:426-470]()

## Error Handling and Recovery

The chat panel implements several error handling strategies to maintain a robust user experience.

### Error Display

Errors are displayed through a static content view that replaces the chat UI [ee/tabby-ui/app/chat/page.tsx:381-404]():

| Property | Purpose |
|----------|---------|
| `errorMessage.title` | Error heading (optional) |
| `errorMessage.content` | Markdown-formatted error message |

The `showError()` server method allows the host to display custom error messages [ee/tabby-ui/app/chat/page.tsx:148-149]().

### Error Boundary

The entire chat interface is wrapped in a React Error Boundary [ee/tabby-ui/app/chat/page.tsx:430-471]():
- Catches unhandled errors in component tree
- Displays fallback UI with error message
- Provides "Refresh" button to reload

### Refresh Mechanism

The `refresh()` client method triggers a panel reload [ee/tabby-ui/app/chat/page.tsx:326-330]():
- Sets loading state
- Calls `server?.refresh()`
- In web context: `window.location.reload()` [ee/tabby-ui/app/files/components/chat-side-bar.tsx:80-87]()
- In IDE context: recreates webview

### Static Loading States

Before the server is initialized, the component shows a loading spinner [ee/tabby-ui/app/chat/page.tsx:406-424]():
- Displays Tabby logo and welcome message
- Shows spinner while waiting for `fetcherOptions`
- Prevents interaction until `isServerLoaded && fetcherOptions` are both set

Sources: [ee/tabby-ui/app/chat/page.tsx:326-330](), [ee/tabby-ui/app/chat/page.tsx:359-424](), [ee/tabby-ui/app/files/components/chat-side-bar.tsx:80-87]()

## Version Compatibility

The chat panel API uses semantic versioning for compatibility checking between host and iframe.

**Version Constant:**
```typescript
export const TABBY_CHAT_PANEL_API_VERSION: string = version // from package.json
```
[clients/tabby-chat-panel/src/index.ts:3]()

**Compatibility Check Flow:**
1. Host establishes communication
2. Calls `getVersion()` on server [ee/tabby-ui/app/chat/page.tsx:142-144]()
3. Server returns `TABBY_CHAT_PANEL_API_VERSION`
4. Host checks compatibility using `semver` library
5. If incompatible, displays error or forces reload

**Versioned API Access:**
The client receives a versioned API object, e.g., `client['0.8.0'].executeCommand()` [ee/tabby-ui/app/files/components/chat-side-bar.tsx:106](), [ee/tabby-ui/app/files/components/chat-side-bar.tsx:205]()

This pattern allows for backward-compatible API evolution where new versions can add methods while maintaining support for older hosts.

Sources: [clients/tabby-chat-panel/src/index.ts:3](), [clients/tabby-chat-panel/package.json:4](), [ee/tabby-ui/app/chat/page.tsx:142-144](), [ee/tabby-ui/app/files/components/chat-side-bar.tsx:106-220]()

---

# Page: Frontend Architecture and Build System

# Frontend Architecture and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ee/tabby-ui/app/(dashboard)/components/sidebar.tsx](ee/tabby-ui/app/(dashboard)/components/sidebar.tsx)
- [ee/tabby-ui/app/(dashboard)/layout.tsx](ee/tabby-ui/app/(dashboard)/layout.tsx)
- [ee/tabby-ui/app/search/components/assistant-message-section.tsx](ee/tabby-ui/app/search/components/assistant-message-section.tsx)
- [ee/tabby-ui/app/search/components/reading-code-step.tsx](ee/tabby-ui/app/search/components/reading-code-step.tsx)
- [ee/tabby-ui/app/search/components/reading-doc-step.tsx](ee/tabby-ui/app/search/components/reading-doc-step.tsx)
- [ee/tabby-ui/app/search/components/search.tsx](ee/tabby-ui/app/search/components/search.tsx)
- [ee/tabby-ui/app/search/components/types.ts](ee/tabby-ui/app/search/components/types.ts)
- [ee/tabby-ui/components/chat/chat-panel.tsx](ee/tabby-ui/components/chat/chat-panel.tsx)
- [ee/tabby-ui/components/chat/chat.tsx](ee/tabby-ui/components/chat/chat.tsx)
- [ee/tabby-ui/components/chat/code-references.tsx](ee/tabby-ui/components/chat/code-references.tsx)
- [ee/tabby-ui/components/chat/question-answer.tsx](ee/tabby-ui/components/chat/question-answer.tsx)
- [ee/tabby-ui/components/chat/reading-doc-stepper.tsx](ee/tabby-ui/components/chat/reading-doc-stepper.tsx)
- [ee/tabby-ui/components/chat/reading-repo-stepper.tsx](ee/tabby-ui/components/chat/reading-repo-stepper.tsx)
- [ee/tabby-ui/components/header.tsx](ee/tabby-ui/components/header.tsx)
- [ee/tabby-ui/components/message-markdown/doc-detail-view.tsx](ee/tabby-ui/components/message-markdown/doc-detail-view.tsx)
- [ee/tabby-ui/components/message-markdown/index.tsx](ee/tabby-ui/components/message-markdown/index.tsx)
- [ee/tabby-ui/components/ui/icons.tsx](ee/tabby-ui/components/ui/icons.tsx)
- [ee/tabby-ui/lib/hooks/use-thread-run.ts](ee/tabby-ui/lib/hooks/use-thread-run.ts)
- [ee/tabby-ui/lib/tabby/gql.ts](ee/tabby-ui/lib/tabby/gql.ts)
- [ee/tabby-ui/lib/tabby/query.ts](ee/tabby-ui/lib/tabby/query.ts)
- [ee/tabby-ui/lib/types/chat.ts](ee/tabby-ui/lib/types/chat.ts)
- [ee/tabby-ui/lib/utils/attachment.ts](ee/tabby-ui/lib/utils/attachment.ts)
- [ee/tabby-ui/lib/utils/index.ts](ee/tabby-ui/lib/utils/index.ts)
- [ee/tabby-ui/package.json](ee/tabby-ui/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



## Purpose and Scope

This document describes the frontend architecture of Tabby's web UI located in `ee/tabby-ui/`. It covers the Next.js-based build system, GraphQL client configuration, state management patterns, component organization, and development workflows. For information about specific UI features like the search interface, see [Search and Chat Interface](#5.1). For the reusable chat panel component, see [Chat Panel Component](#5.2).

---

## Build System Overview

The frontend uses **Next.js 13.5.3** with the App Router architecture and TypeScript 5.6.3 for type safety. The build system is configured through `package.json` scripts and Next.js configuration files.

### Package Manager and Workspace

The project uses **pnpm** with workspace support, allowing the frontend to depend on sibling packages like `tabby-chat-panel` and `tabby-openapi` through workspace references:

```json
"tabby-chat-panel": "workspace:*",
"tabby-openapi": "workspace:0.12.0-dev"
```

### Build Scripts

| Script | Purpose | Command |
|--------|---------|---------|
| `dev` | Development mode with hot reload | `run-p dev:*` |
| `dev:next` | Next.js dev server | `next dev` |
| `dev:codegen` | Watch mode for GraphQL codegen | `pnpm codegen` |
| `build` | Production build | `next build` |
| `prebuild` | Generate GraphQL types before build | `pnpm codegen` |
| `codegen` | Generate GraphQL client types | `graphql-codegen --config codegen.ts` |

**Sources:** [ee/tabby-ui/package.json:5-20]()

---

## Next.js Configuration and Architecture

### Application Structure

The frontend follows Next.js 13+ App Router conventions with a clear separation between dashboard pages and public-facing features:

```
ee/tabby-ui/
├── app/                          # App Router pages
│   ├── (dashboard)/             # Dashboard layout group
│   │   ├── layout.tsx           # Dashboard shell with sidebar
│   │   ├── profile/             # User profile pages
│   │   ├── settings/            # Settings pages
│   │   └── system/              # System info pages
│   └── search/                  # Search/chat interface
│       └── components/          # Search-specific components
├── components/                   # Shared React components
│   ├── ui/                      # Base UI components (buttons, dialogs, etc.)
│   ├── chat/                    # Chat-related components
│   └── message-markdown/        # Markdown rendering components
├── lib/                         # Utility libraries
│   ├── gql/                     # Generated GraphQL types
│   ├── hooks/                   # Custom React hooks
│   ├── stores/                  # Zustand stores
│   ├── tabby/                   # Tabby API client
│   └── types/                   # TypeScript type definitions
└── public/                      # Static assets
```

**Dashboard Layout Pattern**

The dashboard uses a route group `(dashboard)` to share a common layout with sidebar navigation:

**Diagram: Next.js Routing Structure**

```mermaid
graph TB
    Root["app/"]
    Dashboard["(dashboard)/"]
    DashboardLayout["layout.tsx<br/>Dashboard Shell"]
    Profile["profile/"]
    Settings["settings/"]
    System["system/"]
    Search["search/"]
    SearchComponents["components/"]
    
    Root --> Dashboard
    Root --> Search
    Dashboard --> DashboardLayout
    DashboardLayout --> Profile
    DashboardLayout --> Settings
    DashboardLayout --> System
    Search --> SearchComponents
    
    style DashboardLayout fill:#f9f9f9
    style Root fill:#f9f9f9
```

**Sources:** [ee/tabby-ui/app/(dashboard)/layout.tsx:1-25]()

---

## GraphQL Client Setup

The frontend uses **urql** as its GraphQL client with a sophisticated configuration supporting authentication, caching, and subscriptions.

### Client Configuration

**Diagram: urql Client Architecture**

```mermaid
graph TB
    Client["urql Client<br/>lib/tabby/gql.ts"]
    CacheEx["cacheExchange<br/>graphcache"]
    AuthEx["authExchange<br/>JWT Management"]
    ErrorEx["errorExchange<br/>Error Handling"]
    FetchEx["fetchExchange<br/>HTTP Transport"]
    SubEx["subscriptionExchange<br/>WebSocket"]
    
    Server["GraphQL Server<br/>/graphql"]
    WSServer["WebSocket Server<br/>/graphql"]
    
    Client --> CacheEx
    CacheEx --> AuthEx
    AuthEx --> ErrorEx
    ErrorEx --> FetchEx
    ErrorEx --> SubEx
    FetchEx --> Server
    SubEx --> WSServer
    
    TokenMgr["tokenManager<br/>lib/tabby/token-management.ts"]
    RefreshMut["refreshTokenMutation"]
    
    AuthEx --> TokenMgr
    TokenMgr --> RefreshMut
    
    style Client fill:#f9f9f9
    style TokenMgr fill:#f9f9f9
```

The client is configured with five exchanges in a specific order:

1. **cacheExchange**: Implements normalized caching with Relay-style pagination
2. **authExchange**: Manages JWT tokens with automatic refresh
3. **errorExchange**: Handles GraphQL and network errors
4. **fetchExchange**: Executes HTTP requests for queries/mutations
5. **subscriptionExchange**: Manages WebSocket connections for subscriptions

**Sources:** [ee/tabby-ui/lib/tabby/gql.ts:122-350]()

### Cache Configuration

The cache is configured with custom keys and resolvers for optimal performance:

```typescript
cacheExchange({
  keys: {
    CompletionStats: () => null,    // Singleton entities
    ServerInfo: () => null,
    ContextInfo: () => null,
    BrandingSetting: () => 'BrandingSetting'
  },
  resolvers: {
    Query: {
      invitations: relayPagination(),
      gitRepositories: relayPagination(),
      threads: relayPagination(),
      myThreads: relayPagination()
    }
  }
})
```

The cache implements **Relay pagination** for list queries and defines custom update functions for mutations to keep the cache consistent.

**Sources:** [ee/tabby-ui/lib/tabby/gql.ts:126-162]()

### Authentication Flow

**Diagram: JWT Authentication Flow**

```mermaid
sequenceDiagram
    participant App as "React App"
    participant AuthEx as "authExchange"
    participant TokenMgr as "tokenManager"
    participant API as "GraphQL API"
    
    App->>AuthEx: GraphQL Request
    AuthEx->>TokenMgr: getAuthToken()
    
    alt Token Valid
        TokenMgr-->>AuthEx: access_token
        AuthEx->>API: Request with Authorization header
        API-->>App: Response
    else Token Expired
        TokenMgr->>API: refreshTokenMutation
        API-->>TokenMgr: New tokens
        TokenMgr->>TokenMgr: Store tokens in localStorage
        TokenMgr-->>AuthEx: new access_token
        AuthEx->>API: Retry request
        API-->>App: Response
    end
```

The authentication exchange checks token expiration using `jwtDecode` and automatically refreshes tokens when needed:

**Sources:** [ee/tabby-ui/lib/tabby/gql.ts:351-398](), [ee/tabby-ui/lib/tabby/token-management.ts:1-100]()

### GraphQL Code Generation

The project uses `@graphql-codegen/cli` to generate TypeScript types from GraphQL operations:

```typescript
// Generated types in lib/gql/generates/graphql.ts
export type CreateMessageInput = {
  content: Scalars['String']['input'];
  attachments?: InputMaybe<MessageAttachmentInput>;
};

export type ThreadRunOptionsInput = {
  docQuery?: InputMaybe<DocQueryInput>;
  codeQuery?: InputMaybe<CodeQueryInput>;
  generateRelevantQuestions?: InputMaybe<Scalars['Boolean']['input']>;
  modelName?: InputMaybe<Scalars['String']['input']>;
  debugOptions?: InputMaybe<DebugOptionsInput>;
};
```

GraphQL operations are defined using the `graphql` tagged template function:

```typescript
const listThreadMessages = graphql(/* GraphQL */ `
  query ListThreadMessages($threadId: ID!, $first: Int) {
    threadMessages(threadId: $threadId, first: $first) {
      edges {
        node {
          id
          content
          role
          attachment { ... }
        }
      }
    }
  }
`)
```

**Sources:** [ee/tabby-ui/lib/tabby/query.ts:394-450]()

---

## State Management

The frontend uses a hybrid approach combining **Zustand** for global state, **React Context** for scoped state, and **urql cache** for server state.

### Global State with Zustand

**Chat Store** (`lib/stores/chat-store.ts`)

```typescript
interface ChatStore {
  pendingUserMessage?: {
    content: string
    context?: ThreadRunContexts
  }
  selectedModel?: string
  selectedRepoSourceId?: string
  enableActiveSelection: boolean
}
```

Key functions:
- `updatePendingUserMessage()`: Stores message to be sent on navigation
- `updateSelectedModel()`: Persists model selection
- `updateSelectedRepoSourceId()`: Tracks repository selection
- `updateEnableActiveSelection()`: Toggles active selection feature

**Sources:** [ee/tabby-ui/lib/stores/chat-store.ts:1-50]()

### Context-Based State

**Diagram: Context Hierarchy**

```mermaid
graph TB
    SearchContext["SearchContext<br/>app/search/components/search-context.tsx"]
    ChatContext["ChatContext<br/>components/chat/chat-context.tsx"]
    MessageContext["MessageMarkdownContext<br/>components/message-markdown/markdown-context.tsx"]
    
    SearchComp["Search Component<br/>search.tsx"]
    ChatPanel["ChatPanel"]
    QuestionAnswer["QuestionAnswerList"]
    MessageMarkdown["MessageMarkdown"]
    CodeElement["CodeElement"]
    
    SearchComp -->|provides| SearchContext
    SearchContext --> ChatPanel
    SearchContext --> QuestionAnswer
    
    ChatPanel -->|provides| ChatContext
    ChatContext --> QuestionAnswer
    ChatContext --> MessageMarkdown
    
    MessageMarkdown -->|provides| MessageContext
    MessageContext --> CodeElement
    
    style SearchContext fill:#f9f9f9
    style ChatContext fill:#f9f9f9
    style MessageContext fill:#f9f9f9
```

**SearchContext** provides search-specific state:
- `isLoading`: Loading state for thread runs
- `onRegenerateResponse`: Regenerate last assistant message
- `onSubmitSearch`: Submit new search query
- `contextInfo`: Available sources and repositories
- `repositories`: List of indexed repositories

**ChatContext** provides chat functionality:
- `qaPairs`: Question-answer conversation history
- `isLoading`: Message generation state
- `relevantContext`: User-added context snippets
- `activeSelection`: Currently selected code in editor
- `openInEditor`: Function to open files in IDE

**MessageMarkdownContext** provides markdown rendering utilities:
- Symbol lookup for code references
- File opening capabilities
- Code application to editor

**Sources:** [ee/tabby-ui/app/search/components/search.tsx:805-820](), [ee/tabby-ui/components/chat/chat.tsx:856-886]()

---

## Component Architecture

### Component Hierarchy

**Diagram: Search Page Component Tree**

```mermaid
graph TB
    Search["Search<br/>search.tsx"]
    Header["Header"]
    ScrollArea["ScrollArea"]
    QAPairs["QA Pairs Loop"]
    UserMsg["UserMessageSection"]
    AssistantMsg["AssistantMessageSection"]
    TextAreaSearch["TextAreaSearch"]
    DevPanel["DevPanel"]
    
    Search --> Header
    Search --> ScrollArea
    Search --> TextAreaSearch
    Search --> DevPanel
    
    ScrollArea --> QAPairs
    QAPairs --> UserMsg
    QAPairs --> AssistantMsg
    
    ReadingCode["ReadingCodeStepper"]
    ReadingDoc["ReadingDocStepper"]
    MessageMD["MessageMarkdown"]
    CodeRefs["CodeReferences"]
    
    AssistantMsg --> ReadingCode
    AssistantMsg --> ReadingDoc
    AssistantMsg --> MessageMD
    ReadingCode --> CodeRefs
    
    CitationTag["CitationTag"]
    SourceTag["SourceTag"]
    FileTag["FileTag"]
    SymbolTag["SymbolTag"]
    
    MessageMD --> CitationTag
    MessageMD --> SourceTag
    MessageMD --> FileTag
    MessageMD --> SymbolTag
    
    style Search fill:#f9f9f9
    style MessageMD fill:#f9f9f9
```

**Sources:** [ee/tabby-ui/app/search/components/search.tsx:804-1012]()

### Key Component Patterns

#### 1. **Message Rendering Pipeline**

The `MessageMarkdown` component processes markdown with custom placeholder syntax:

| Placeholder | Pattern | Purpose |
|-------------|---------|---------|
| Citation | `[[citation:1]]` | Link to code/doc reference |
| Source | `[[source:repo-id]]` | Repository mention |
| File | `[[file:encoded-path]]` | File reference |
| Symbol | `[[symbol:encoded-symbol]]` | Symbol reference |
| Command | `[[command:git-diff]]` | Context command |

The component uses regex matching to replace placeholders with React components:

```typescript
const processMessagePlaceholder = (text: string) => {
  const allMatches: Match[] = []
  
  findMatches(MARKDOWN_CITATION_REGEX, CitationTag, getCitationProps)
  findMatches(MARKDOWN_SOURCE_REGEX, SourceTag, getSourceProps)
  findMatches(MARKDOWN_FILE_REGEX, FileTag, getFileProps)
  findMatches(MARKDOWN_SYMBOL_REGEX, SymbolTag, getSymbolProps)
  
  allMatches.sort((a, b) => a.match.index - b.match.index)
  // Render components at match positions...
}
```

**Sources:** [ee/tabby-ui/components/message-markdown/index.tsx:152-257]()

#### 2. **Progressive Loading with Steppers**

Assistant messages display reading progress through stepper components:

- **ReadingCodeStepper**: Shows file/snippet collection progress
- **ReadingDocStepper**: Shows document retrieval progress

Both components use the **Accordion** UI pattern to display collections of items:

**Sources:** [ee/tabby-ui/app/search/components/reading-code-step.tsx:71-200](), [ee/tabby-ui/app/search/components/reading-doc-step.tsx:1-250]()

#### 3. **Form Handling Pattern**

Forms use `react-hook-form` with `zod` validation and custom error handling:

```typescript
const form = useForm<FormSchema>({
  resolver: zodResolver(formSchema)
})

const mutation = useMutation(updateThreadMessageMutation, {
  form,  // Automatically handles validation errors
  onCompleted: (data) => { /* success */ },
  onError: (err) => { /* handle error */ }
})
```

The `makeFormErrorHandler` utility maps GraphQL validation errors to form fields:

**Sources:** [ee/tabby-ui/lib/tabby/gql.ts:100-120]()

---

## Custom Hooks

The frontend provides specialized hooks for common operations:

### Data Fetching Hooks

| Hook | Purpose | Return Type |
|------|---------|-------------|
| `useMe()` | Current user info | `[{ data: MeQuery }]` |
| `useHealth()` | Server health status | `{ data: HealthInfo }` |
| `useSelectedModel()` | Selected chat model | `{ selectedModel, models }` |
| `useSelectedRepository()` | Selected repo | `{ selectedRepoId, repos }` |

### Thread Management Hook

**useThreadRun** handles streaming responses from thread runs:

```typescript
const {
  sendUserMessage,      // Start new message
  isLoading,           // Streaming state
  error,               // Error state
  answer,              // Streaming answer
  stop,                // Stop generation
  regenerate,          // Regenerate response
  deleteThreadMessagePair  // Delete message pair
} = useThreadRun({ threadId })
```

The hook subscribes to GraphQL subscriptions and accumulates streaming data:

**Diagram: useThreadRun Data Flow**

```mermaid
sequenceDiagram
    participant Comp as "Component"
    participant Hook as "useThreadRun"
    participant Sub as "GraphQL Subscription"
    participant Server as "Server"
    
    Comp->>Hook: sendUserMessage(content)
    Hook->>Sub: createThreadAndRun
    Sub->>Server: Subscribe
    
    loop Streaming
        Server-->>Sub: ThreadCreated
        Sub-->>Hook: Update answer.threadId
        Server-->>Sub: UserMessageCreated
        Sub-->>Hook: Update answer.userMessageId
        Server-->>Sub: AssistantMessageCreated
        Sub-->>Hook: Update answer.assistantMessageId
        Server-->>Sub: AttachmentsCode
        Sub-->>Hook: Update answer.attachmentsCode
        Server-->>Sub: ContentDelta
        Sub-->>Hook: Append to answer.content
    end
    
    Server-->>Sub: Completed
    Sub-->>Hook: Set isLoading = false
    Hook-->>Comp: Final answer
```

**Sources:** [ee/tabby-ui/lib/hooks/use-thread-run.ts:1-400]()

---

## Styling System

### Tailwind CSS Configuration

The project uses **Tailwind CSS 3.3.1** with custom configuration:

```javascript
// tailwind.config.js
module.exports = {
  content: [
    './app/**/*.{ts,tsx}',
    './components/**/*.{ts,tsx}',
    './lib/**/*.{ts,tsx}'
  ],
  theme: {
    extend: {
      colors: {
        // CSS variables for theme support
        background: 'hsl(var(--background))',
        foreground: 'hsl(var(--foreground))',
        primary: 'hsl(var(--primary))',
        // ...
      }
    }
  },
  plugins: [
    require('@tailwindcss/typography'),
    require('tailwindcss-animate')
  ]
}
```

### Component Styling Pattern

Components follow a consistent styling approach using:

1. **Base styles** from Radix UI primitives
2. **Tailwind utility classes** for layout and spacing
3. **Class variance authority (CVA)** for variants
4. **CSS modules** for complex animations

Example button variants using CVA:

```typescript
const buttonVariants = cva(
  "inline-flex items-center justify-center rounded-md font-medium",
  {
    variants: {
      variant: {
        default: "bg-primary text-primary-foreground hover:bg-primary/90",
        outline: "border border-input hover:bg-accent",
        ghost: "hover:bg-accent hover:text-accent-foreground"
      },
      size: {
        default: "h-10 px-4 py-2",
        sm: "h-9 rounded-md px-3",
        lg: "h-11 rounded-md px-8"
      }
    }
  }
)
```

**Sources:** [ee/tabby-ui/components/ui/button.tsx:1-50]()

### Theme Support

The application supports light and dark themes using `next-themes`:

```typescript
// Theme toggle implementation
import { useTheme } from 'next-themes'

function ThemeToggle() {
  const { theme, setTheme } = useTheme()
  
  return (
    <Button onClick={() => setTheme(theme === 'dark' ? 'light' : 'dark')}>
      {theme === 'dark' ? <IconSun /> : <IconMoon />}
    </Button>
  )
}
```

Theme colors are defined as CSS custom properties that change based on the active theme.

**Sources:** [ee/tabby-ui/components/theme-toggle.tsx:1-50]()

---

## Development Workflow

### Local Development

Start the development server with hot reload:

```bash
pnpm dev
```

This runs two processes in parallel:
- `next dev`: Next.js development server on port 3000
- `pnpm codegen`: GraphQL code generation in watch mode

### Type Checking

Run TypeScript type checking without emitting files:

```bash
pnpm type-check
```

### Linting and Formatting

The project uses ESLint and Prettier:

```bash
pnpm lint          # Check for issues
pnpm lint:fix      # Auto-fix issues
pnpm format:check  # Check formatting
pnpm format:write  # Apply formatting
```

### Production Build

Build optimized production assets:

```bash
pnpm build
```

This process:
1. Runs `prebuild` to generate GraphQL types
2. Compiles TypeScript to JavaScript
3. Optimizes React components
4. Generates static pages where possible
5. Creates server-side rendering bundles

**Sources:** [ee/tabby-ui/package.json:5-20]()

---

## Key Dependencies

### Core Framework Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `next` | ^13.4.7 | React framework and build system |
| `react` | ^18.2.0 | UI library |
| `typescript` | ^5.6.3 | Type system |

### GraphQL and API

| Package | Version | Purpose |
|---------|---------|---------|
| `urql` | ^4.0.6 | GraphQL client |
| `@urql/exchange-graphcache` | ^6.4.0 | Normalized cache |
| `@urql/exchange-auth` | ^2.1.6 | Authentication |
| `graphql-ws` | ^5.16.0 | WebSocket subscriptions |
| `graphql` | ^16.8.1 | GraphQL implementation |

### State and Form Management

| Package | Version | Purpose |
|---------|---------|---------|
| `zustand` | ^4.4.6 | Global state management |
| `react-hook-form` | ^7.48.2 | Form handling |
| `zod` | ^3.22.4 | Schema validation |

### UI Components

| Package | Version | Purpose |
|---------|---------|---------|
| `@radix-ui/react-*` | ^1.0+ | Headless UI primitives |
| `tailwindcss` | ^3.3.1 | Utility-first CSS |
| `framer-motion` | ^11.11.7 | Animations |
| `lucide-react` | ^0.365.0 | Icon library |

### Code Display

| Package | Version | Purpose |
|---------|---------|---------|
| `@codemirror/*` | ^6.x | Code editor components |
| `@uiw/codemirror-extensions-langs` | ^4.21.21 | Language support |
| `react-syntax-highlighter` | ^15.5.0 | Syntax highlighting |

### Markdown

| Package | Version | Purpose |
|---------|---------|---------|
| `react-markdown` | ^8.0.7 | Markdown rendering |
| `remark-gfm` | ^3.0.1 | GitHub Flavored Markdown |
| `rehype-raw` | 6.1.1 | Raw HTML support |
| `rehype-sanitize` | ^6.0.0 | HTML sanitization |

**Sources:** [ee/tabby-ui/package.json:22-141]()

---

## Build Output Structure

After running `pnpm build`, Next.js generates:

```
.next/
├── server/                    # Server-side bundles
│   ├── app/                  # App Router pages
│   └── chunks/               # Shared code chunks
├── static/                   # Static assets
│   ├── chunks/              # Client JavaScript bundles
│   ├── css/                 # Compiled CSS files
│   └── media/               # Optimized images
└── cache/                    # Build cache for incremental builds
```

The build process automatically:
- Code-splits by route
- Optimizes images using Next.js Image Optimization
- Generates static pages where possible
- Creates server bundles for dynamic pages
- Minifies JavaScript and CSS
- Generates source maps for debugging

**Sources:** Next.js build output documentation

---

# Page: Client Extensions

# Client Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/intellij/package.json](clients/intellij/package.json)
- [clients/tabby-agent/CHANGELOG.md](clients/tabby-agent/CHANGELOG.md)
- [clients/tabby-agent/package.json](clients/tabby-agent/package.json)
- [clients/vscode/CHANGELOG.md](clients/vscode/CHANGELOG.md)
- [clients/vscode/package.json](clients/vscode/package.json)

</details>



This document describes the IDE integration layer of Tabby, which enables code completion, chat, and other AI-assisted coding features across multiple development environments. Client extensions include plugins for VSCode, IntelliJ, and Vim, all built on top of a shared Language Server Protocol (LSP) implementation called `tabby-agent`.

For details on the web-based user interfaces, see [Web UI](#5). For information about the chat panel React component used in both web and IDE contexts, see [Chat Panel Component](#5.2). For the server-side APIs that clients communicate with, see [Server Implementation and HTTP APIs](#3.1) and [GraphQL API and Services](#4.2).

## Architecture Overview

Tabby's client architecture follows a **hub-and-spoke pattern** where all IDE extensions communicate through a shared `tabby-agent` that acts as a Language Server Protocol server. This design provides three key benefits:

1. **Unified Integration Layer**: Protocol implementation, configuration management, and server communication logic are centralized in `tabby-agent`
2. **Language Server Protocol**: Extensions leverage the standardized LSP for code completion, chat, and other features
3. **Shared UI Components**: The `tabby-chat-panel` React component provides consistent chat experience across IDE and web contexts

```mermaid
graph TB
    subgraph IDEs["IDE Clients"]
        VSCode["VSCode Extension<br/>(TypeScript)"]
        IntelliJ["IntelliJ Plugin<br/>(Kotlin)"]
        Vim["Vim Plugin<br/>(VimScript)"]
    end
    
    subgraph Agent["Tabby Agent (Node.js)"]
        LSPServer["Language Server<br/>vscode-languageserver"]
        CompletionProvider["Completion Provider"]
        ChatProvider["Chat Provider"]
        ConfigManager["Configuration Manager<br/>~/.tabby-client/agent"]
        HTTPClient["HTTP Client<br/>openapi-fetch"]
    end
    
    subgraph UIComponents["Shared UI Components"]
        ChatPanel["tabby-chat-panel<br/>React Component"]
        Threads["tabby-threads<br/>iframe communication"]
    end
    
    subgraph ServerAPIs["Tabby Server APIs"]
        CompletionAPI["/v1/completions"]
        ChatAPI["/v1/chat/completions"]
        EventsAPI["/v1/events"]
        GraphQLAPI["GraphQL API<br/>queries & mutations"]
    end
    
    VSCode --> LSPServer
    IntelliJ --> LSPServer
    Vim --> LSPServer
    
    VSCode -.embeds.-> ChatPanel
    
    LSPServer --> CompletionProvider
    LSPServer --> ChatProvider
    LSPServer --> ConfigManager
    
    CompletionProvider --> HTTPClient
    ChatProvider --> HTTPClient
    
    HTTPClient --> CompletionAPI
    HTTPClient --> ChatAPI
    HTTPClient --> EventsAPI
    
    ChatPanel --> Threads
    ChatPanel --> GraphQLAPI
```

Sources: [clients/vscode/package.json:1-597](), [clients/tabby-agent/package.json:1-101](), [clients/intellij/package.json:1-8]()

## Extension Ecosystem

The following table summarizes each client extension:

| Extension | Language | Package Manager | LSP Client | Chat UI |
|-----------|----------|----------------|------------|---------|
| **VSCode** | TypeScript | npm/pnpm | `vscode-languageclient` | `tabby-chat-panel` (webview) |
| **IntelliJ** | Kotlin | Gradle | Custom LSP client | `tabby-chat-panel` (JCEF browser) |
| **Vim** | VimScript | Vim package | Native LSP support | External browser |

### VSCode Extension

The VSCode extension is the most feature-complete client, located in [clients/vscode/]().

**Key Features**:
- Inline code completion with automatic and manual trigger modes
- Chat panel in activity bar sidebar and editor tabs
- Inline editing with preview (Ctrl/Cmd+I)
- Code actions (explain, fix, generate docs/tests)
- Git integration (commit messages, branch names)
- Terminal context support
- Multiple keybinding profiles

**Main Entry Point**: [clients/vscode/dist/node/extension.js]() (compiled from TypeScript sources)

**Package Configuration**: [clients/vscode/package.json:1-597]()

The extension activates on startup ([clients/vscode/package.json:30-32]()) and registers 20+ commands ([clients/vscode/package.json:36-183]()):

```mermaid
graph LR
    subgraph Commands["VSCode Commands"]
        InlineCompletion["tabby.inlineCompletion.trigger<br/>tabby.toggleInlineCompletionTriggerMode"]
        ChatCommands["tabby.chat.explainCodeBlock<br/>tabby.chat.fixCodeBlock<br/>tabby.chat.addRelevantContext"]
        EditCommands["tabby.chat.edit.start<br/>tabby.chat.edit.accept<br/>tabby.chat.edit.discard"]
        GitCommands["tabby.chat.generateCommitMessage<br/>tabby.chat.generateBranchName"]
        ServerCommands["tabby.connectToServer<br/>tabby.updateToken"]
    end
    
    subgraph Features["Feature Implementations"]
        CompletionProvider["InlineCompletionProvider"]
        ChatView["ChatView Webview"]
        EditController["EditController"]
        GitIntegration["Git Integration"]
        StatusBar["Status Bar Item"]
    end
    
    InlineCompletion --> CompletionProvider
    ChatCommands --> ChatView
    EditCommands --> EditController
    GitCommands --> GitIntegration
    ServerCommands --> StatusBar
```

Sources: [clients/vscode/package.json:36-183](), [clients/vscode/CHANGELOG.md:1-440]()

### IntelliJ Plugin

The IntelliJ plugin is implemented in Kotlin and communicates with `tabby-agent` via LSP.

**Dependencies**: [clients/intellij/package.json:4-7]()
- `tabby-agent`: LSP server
- `tabby-chat-panel`: Chat UI component

**Integration Architecture**:
- Custom LSP client implementation in Kotlin
- JCEF (Java Chromium Embedded Framework) for rendering `tabby-chat-panel`
- Platform-specific completion provider integration

Sources: [clients/intellij/package.json:1-8]()

### Vim Plugin

The Vim plugin uses VimScript and integrates with Vim's built-in LSP support (available in Vim 8.2+ and Neovim).

**Communication**: Direct LSP protocol over stdin/stdout to `tabby-agent` process

Sources: Referenced in overview diagrams

## Tabby Agent - Language Server Implementation

The `tabby-agent` is a Node.js application that implements the Language Server Protocol to provide a unified integration layer for all IDE extensions.

**Package**: [clients/tabby-agent/package.json:1-101]()
- **Entry Point**: [clients/tabby-agent/dist/node/index.js]()
- **Protocol Exports**: [clients/tabby-agent/dist/protocol.js]()
- **Minimum Node Version**: 18+

### LSP Protocol Methods

The agent extends standard LSP with Tabby-specific methods:

```mermaid
graph TB
    subgraph StandardLSP["Standard LSP Methods"]
        Initialize["initialize()<br/>Initialize server capabilities"]
        DidOpen["textDocument/didOpen<br/>Track opened documents"]
        DidChange["textDocument/didChange<br/>Track content changes"]
        Completion["textDocument/completion<br/>Trigger completions"]
    end
    
    subgraph TabbyMethods["Tabby Extension Methods"]
        TabbyStatus["tabby/status<br/>Get agent status"]
        TabbyConfig["tabby/config<br/>Update configuration"]
        InlineEdit["tabby/chat/edit<br/>Start inline editing"]
        GitContext["tabby/git/repository<br/>Get git repo info"]
        GenerateCommit["tabby/chat/generateCommitMessage"]
    end
    
    subgraph Implementation["Agent Implementation"]
        StatusProvider["Status Provider<br/>Connection state"]
        ConfigLoader["Config Loader<br/>~/.tabby-client/agent/config.toml"]
        CompletionEngine["Completion Engine<br/>RAG context collection"]
        ChatEngine["Chat Engine<br/>Stream responses"]
        GitProvider["Git Provider<br/>System git command"]
    end
    
    TabbyStatus --> StatusProvider
    TabbyConfig --> ConfigLoader
    Completion --> CompletionEngine
    InlineEdit --> ChatEngine
    GitContext --> GitProvider
    GenerateCommit --> ChatEngine
```

Sources: [clients/tabby-agent/CHANGELOG.md:1-100]()

### Configuration Management

The agent loads configuration from `~/.tabby-client/agent/config.toml`:

**Configuration Structure**:
- `server.endpoint`: Tabby server URL
- `server.token`: Authentication token
- `completion.prompt`: Prompt engineering options
- `postprocess`: Post-processing filters
- `logs`: Logging configuration

**Config File Location**: Referenced in [clients/vscode/CHANGELOG.md:404-405]() as `$HOME/.tabby-client/agent/config.toml`

Sources: [clients/vscode/CHANGELOG.md:404-407]()

### Completion Context Collection

The agent collects multiple types of context to enhance completion quality:

| Context Type | Description | Added in Version |
|--------------|-------------|------------------|
| **File Path** | Current file path and language | 1.5.0 |
| **Git Repository** | Repository URL and remote info | 1.5.0 |
| **Declaration Snippets** | Function/class declarations | 1.5.0 |
| **Recently Edited** | Code from recent edits | 1.5.0 |
| **Visible Ranges** | Code from visible editors | 1.8.0 |

Sources: [clients/tabby-agent/CHANGELOG.md:47-54]()

## Communication Protocols

Client extensions communicate with the Tabby server through three API channels:

```mermaid
graph LR
    subgraph Agent["tabby-agent"]
        HTTPClient["HTTP Client<br/>openapi-fetch"]
    end
    
    subgraph RESTAPIs["REST APIs"]
        Completions["/v1/completions<br/>Code generation"]
        Chat["/v1/chat/completions<br/>Chat responses"]
        Events["/v1/events<br/>Telemetry"]
    end
    
    subgraph ChatPanel["tabby-chat-panel"]
        GraphQLClient["GraphQL Client<br/>urql"]
    end
    
    subgraph GraphQLSchema["GraphQL API"]
        Threads["threads<br/>Query chat history"]
        CreateRun["createThreadRun<br/>Start chat conversation"]
        Mutations["mutations<br/>User management"]
    end
    
    HTTPClient --> Completions
    HTTPClient --> Chat
    HTTPClient --> Events
    
    GraphQLClient --> Threads
    GraphQLClient --> CreateRun
    GraphQLClient --> Mutations
```

### REST API Usage

**Completion Requests**: [/v1/completions]()
- Sent by agent when user types code
- Includes file context, git info, and code snippets
- Returns completion choices with IDs for tracking

**Chat Requests**: [/v1/chat/completions]()
- Streaming responses for inline edit and commit message generation
- Uses Server-Sent Events (SSE) for real-time updates

**Event Tracking**: [/v1/events]()
- Logs completion views, accepts, and dismissals
- Anonymous usage tracking (can be disabled)

Sources: [clients/vscode/CHANGELOG.md:401-405](), [clients/tabby-agent/CHANGELOG.md:1-100]()

### HTTP Proxy Support

The agent supports HTTP proxy configuration through:
- Environment variables: `http_proxy`, `https_proxy`, `all_proxy`, `no_proxy`
- Config file: `server.requestHeaders` and proxy settings
- VSCode settings: Optional proxy configuration

Sources: [clients/tabby-agent/CHANGELOG.md:9](), [clients/vscode/CHANGELOG.md:201]()

## Chat Panel Integration

The `tabby-chat-panel` is a React component that provides chat UI in both VSCode and IntelliJ:

**Package**: [clients/vscode/package.json:589]() and [clients/intellij/package.json:6]()

### VSCode Webview Integration

The VSCode extension embeds the chat panel using the webview API:

**View Container**: [clients/vscode/package.json:514-522]()
- Activity bar icon: [clients/vscode/package.json:519]()
- View ID: `tabby.chatView`

**Commands**: [clients/vscode/package.json:155-167]()
- `tabby.chat.navigate.newChat`: Start new conversation
- `tabby.chat.navigate.history`: View chat history
- `tabby.chat.createPanel`: Open chat in editor tab

### Communication with tabby-threads

The chat panel uses `tabby-threads` for iframe communication between the webview and extension:

```mermaid
sequenceDiagram
    participant Extension as "VSCode Extension"
    participant Webview as "Chat Webview<br/>(tabby-chat-panel)"
    participant Threads as "tabby-threads<br/>Message Bridge"
    participant GraphQL as "GraphQL API"
    
    Extension->>Webview: Initialize with server config
    Webview->>Threads: Setup message channel
    Extension->>Threads: Send context (file, selection)
    Threads->>Webview: Forward context
    Webview->>GraphQL: createThreadRun mutation
    GraphQL-->>Webview: Stream response
    Webview->>Threads: Navigate to file
    Threads->>Extension: Handle navigation
    Extension->>Extension: Open file in editor
```

Sources: [clients/vscode/package.json:590]()

## Feature Capabilities

### Inline Code Completion

**Trigger Modes**: [clients/vscode/package.json:408-421]()
- **Automatic**: Triggered after typing stops
- **Manual**: Triggered by `Alt + \` keybinding

**Acceptance Keybindings**: [clients/vscode/package.json:392-400]()
- **vscode-style**: `Tab` for full completion, `Ctrl/Cmd + Right` for next word
- **tabby-style**: `Tab` for next line, `Ctrl + Tab` for full completion

**Post-processing**:
- Scope limiting by indentation
- Auto-closing character handling
- Syntax-based filtering

Sources: [clients/vscode/package.json:440-473](), [clients/vscode/CHANGELOG.md:285-296]()

### Chat Features

**Context Addition**: [clients/vscode/package.json:83-90]()
- Add selection: `tabby.chat.addRelevantContext`
- Add file: `tabby.chat.addFileContext`
- `@` mention for files and symbols

**Code Actions**: [clients/vscode/package.json:93-116]()
- Explain code block
- Fix code block
- Code review
- Generate documentation
- Generate tests

**Inline Editing**: [clients/vscode/package.json:130-148]()
- Start: `Ctrl/Cmd + I`
- Accept: `Ctrl/Cmd + Enter`
- Discard: `Escape`

Sources: [clients/vscode/package.json:83-148](), [clients/vscode/CHANGELOG.md:1-31]()

### Git Integration

**Commands**: [clients/vscode/package.json:118-128]()

| Command | Description | Location |
|---------|-------------|----------|
| `tabby.chat.generateCommitMessage` | Generate commit message from diff | SCM title bar |
| `tabby.chat.generateBranchName` | Suggest branch names | Command palette |

**Git Context Provider**: Uses system git command to collect repository information for context

Sources: [clients/vscode/package.json:118-128](), [clients/tabby-agent/CHANGELOG.md:10]()

### Terminal Context

**Terminal Commands**: [clients/vscode/package.json:174-182]()
- `tabby.terminal.explainSelection`: Explain selected terminal output
- `tabby.terminal.addSelectionToChat`: Add terminal output to chat

Sources: [clients/vscode/package.json:174-182](), [clients/vscode/CHANGELOG.md:1-31]()

## Extension Configuration

### VSCode Settings

**Endpoint Configuration**: [clients/vscode/package.json:385-390]()
- Property: `tabby.endpoint`
- Default: `http://localhost:8080`
- Pattern validation: HTTP/HTTPS URLs only

**Telemetry**: [clients/vscode/package.json:401-405]()
- Property: `tabby.config.telemetry`
- Default: `false` (disabled by default)

**Advanced Settings**: [clients/vscode/package.json:406-436]()
- `inlineCompletion.triggerMode`: `automatic` or `manual`
- `inlineCompletion.disabledLanguages`: Array of language IDs
- `chatEdit.history`: Maximum history entries (default: 20)

Sources: [clients/vscode/package.json:381-438]()

## Status Tracking

The agent maintains connection status and displays it in the IDE:

**Status States**:
- `connected`: Successfully connected to server
- `disconnected`: No connection to server
- `unauthorized`: Invalid or missing token
- `connectionFailed`: Connection error
- `fetchingServerInfo`: Loading server configuration

**VSCode Status Bar**: [clients/vscode/package.json:78-81]()
- Click to open command palette
- Shows warning icons for issues
- Loading indicator during requests

Sources: [clients/vscode/CHANGELOG.md:37-38](), [clients/vscode/CHANGELOG.md:86-88]()

## Version History

### Recent Major Changes

**VSCode Extension 1.26.0**:
- Git repository context with `@changes`
- Code review feature
- Shell script execution from chat
- Language-specific completion disable

**Tabby Agent 1.8.0**:
- HTTP proxy support
- Git context provider
- `tabby/status` and `tabby/config` methods
- Sync visible editor ranges

**Tabby Agent 1.7.0** (Breaking):
- Removed standalone `TabbyAgent` interface
- Language server mode only
- Inline chat editing protocol

Sources: [clients/vscode/CHANGELOG.md:1-31](), [clients/tabby-agent/CHANGELOG.md:1-21]()

---

# Page: Tabby Agent (Language Server)

# Tabby Agent (Language Server)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/intellij/package.json](clients/intellij/package.json)
- [clients/tabby-agent/CHANGELOG.md](clients/tabby-agent/CHANGELOG.md)
- [clients/tabby-agent/package.json](clients/tabby-agent/package.json)
- [clients/vscode/CHANGELOG.md](clients/vscode/CHANGELOG.md)
- [clients/vscode/package.json](clients/vscode/package.json)

</details>



## Purpose and Scope

The **tabby-agent** is a Language Server Protocol (LSP) implementation that serves as the unified integration layer between IDE extensions and the Tabby server. It runs as a standalone Node.js process and provides a standardized interface for code completion, chat features, and other AI coding assistance capabilities across multiple IDE platforms including VSCode, IntelliJ, and Vim.

For documentation on specific IDE extension implementations that connect to the agent, see [VS Code Extension](#6.2) and [IntelliJ and Vim Plugins](#6.3). For details about the web-based chat UI component, see [Chat Panel Component](#5.2).

**Sources:** [clients/tabby-agent/package.json:1-101](), [clients/tabby-agent/CHANGELOG.md:1-100]()

---

## Architecture Overview

The tabby-agent operates as an intermediary process between IDE clients and the Tabby server, implementing the Language Server Protocol for standardized communication with editor extensions.

### Agent in System Context

```mermaid
graph TB
    subgraph "IDE Clients"
        VSCode["VSCode Extension<br/>(TypeScript)"]
        IntelliJ["IntelliJ Plugin<br/>(Kotlin)"]
        Vim["Vim Plugin<br/>(VimScript)"]
    end
    
    subgraph "tabby-agent Process"
        LSPServer["LSP Server<br/>vscode-languageserver"]
        AgentCore["Agent Core Logic"]
        ConfigMgr["Configuration Manager<br/>~/.tabby-client/agent/config.toml"]
        HTTPClient["HTTP Client<br/>openapi-fetch + undici"]
        EventCollector["Event Collector<br/>Telemetry"]
    end
    
    subgraph "Tabby Server"
        CompletionAPI["/v1/completions"]
        ChatAPI["/v1/chat/completions"]
        EventsAPI["/v1/events"]
        HealthAPI["/v1/health"]
    end
    
    VSCode -->|"LSP Messages<br/>stdio/IPC"| LSPServer
    IntelliJ -->|"LSP Messages<br/>stdio/IPC"| LSPServer
    Vim -->|"LSP Messages<br/>stdio/IPC"| LSPServer
    
    LSPServer --> AgentCore
    AgentCore --> ConfigMgr
    AgentCore --> HTTPClient
    AgentCore --> EventCollector
    
    HTTPClient --> CompletionAPI
    HTTPClient --> ChatAPI
    HTTPClient --> EventsAPI
    HTTPClient --> HealthAPI
    
    EventCollector --> EventsAPI
```

**Sources:** [clients/tabby-agent/package.json:1-101](), [clients/vscode/package.json:554-596]()

---

## Package Structure and Entry Points

The tabby-agent is distributed as an npm package with multiple entry points to support different use cases:

| Entry Point | Path | Purpose |
|-------------|------|---------|
| Binary Executable | `./dist/node/index.js` | Command-line LSP server launcher |
| Protocol API | `./dist/protocol.js` | TypeScript types and protocol definitions |
| Node Runtime | Requires Node.js ≥ 18 | Execution environment |

### Key Dependencies

The agent relies on several critical libraries:

```mermaid
graph LR
    Agent["tabby-agent"]
    
    Agent --> LSP["vscode-languageserver<br/>LSP Implementation"]
    Agent --> LSPProtocol["vscode-languageserver-protocol<br/>Protocol Types"]
    Agent --> OpenAPI["openapi-fetch<br/>Type-safe HTTP Client"]
    Agent --> Undici["undici<br/>HTTP/2 Client"]
    Agent --> TreeSitter["web-tree-sitter<br/>Syntax Parsing"]
    Agent --> Pino["pino<br/>Logging"]
    Agent --> JWT["jwt-decode<br/>Token Validation"]
    Agent --> TOML["toml<br/>Config Parsing"]
```

**Sources:** [clients/tabby-agent/package.json:36-100]()

---

## Language Server Protocol Implementation

### Standard LSP Methods

The tabby-agent implements core LSP methods for code intelligence features:

| LSP Method | Purpose | Implementation |
|------------|---------|----------------|
| `initialize` | Client handshake and capability negotiation | Returns server capabilities including inline completion support |
| `textDocument/didOpen` | Track opened documents | Maintains document state for context collection |
| `textDocument/didChange` | Track document edits | Updates internal document cache |
| `textDocument/didClose` | Clean up document state | Removes document from tracking |
| `textDocument/inlineCompletion` | Request code completions | Queries Tabby server and post-processes results |

### Custom Protocol Extensions

The agent extends the LSP with Tabby-specific methods prefixed with `tabby/`:

```mermaid
graph TB
    subgraph "Custom Methods"
        Status["tabby/status<br/>Get agent status and issues"]
        Config["tabby/config<br/>Get/update configuration"]
        StatusDidChange["tabby/status/didChange<br/>Notify status changes"]
        StatusShowMessage["tabby/status/showMessage<br/>Display user notifications"]
        Chat["tabby/chat/edit/*<br/>Inline editing commands"]
        ReadFile["tabby/workspaceFileSystem/readFile<br/>Read file contents"]
        GitRepo["tabby/git/repository<br/>Get git context"]
        DataStore["tabby/dataStore/*<br/>Persistent storage"]
        LanguageSupport["tabby/languageSupport/*<br/>Language-specific features"]
    end
    
    Status --> StatusDidChange
    Config --> Status
    Chat --> ReadFile
    Chat --> GitRepo
```

**Sources:** [clients/tabby-agent/CHANGELOG.md:8-12](), [clients/vscode/package.json:554-596]()

---

## Configuration Management

### Configuration File Location

The agent stores configuration in a TOML file at `~/.tabby-client/agent/config.toml`. This location was changed from `~/.tabby/agent` to avoid conflicts with Tabby server data.

### Configuration Structure

```mermaid
graph TB
    ConfigFile["config.toml"]
    
    ConfigFile --> Server["[server]<br/>endpoint, token, auth"]
    ConfigFile --> Completion["[completion]<br/>timeout, prompt settings"]
    ConfigFile --> Postprocess["[postprocess]<br/>limit scope, replace range"]
    ConfigFile --> Logs["[logs]<br/>level, output path"]
    ConfigFile --> Telemetry["[anonymousUsageTracking]<br/>disable flag"]
    ConfigFile --> Proxy["[proxy]<br/>HTTP proxy settings"]
    
    Server --> Headers["[server.requestHeaders]<br/>Custom HTTP headers"]
    Completion --> Prompt["[completion.prompt]<br/>Experimental features"]
    Postprocess --> Scope["[postprocess.limitScope]<br/>Indentation, syntax"]
    Postprocess --> Range["[postprocess.calculateReplaceRange]<br/>Syntax parsing"]
```

**Configuration Priority:**

1. IDE-specific settings (e.g., VSCode settings) - highest priority
2. Agent config file (`config.toml`)
3. Environment variables
4. Server-provided configuration
5. Default values - lowest priority

**Sources:** [clients/vscode/CHANGELOG.md:400-408](), [clients/tabby-agent/CHANGELOG.md:8-10]()

---

## Client Integration Patterns

### VSCode Extension Integration

The VSCode extension uses `vscode-languageclient` to spawn and communicate with the agent:

```mermaid
sequenceDiagram
    participant Extension as "VSCode Extension"
    participant LSPClient as "LanguageClient"
    participant Agent as "tabby-agent Process"
    participant TabbyServer as "Tabby Server"
    
    Extension->>LSPClient: Create LanguageClient<br/>with agent binary path
    LSPClient->>Agent: Spawn process (stdio)
    Agent->>Agent: Load config.toml
    LSPClient->>Agent: initialize(capabilities)
    Agent-->>LSPClient: ServerCapabilities
    
    Extension->>Extension: User types code
    Extension->>LSPClient: Request inline completion
    LSPClient->>Agent: textDocument/inlineCompletion
    Agent->>TabbyServer: POST /v1/completions
    TabbyServer-->>Agent: CompletionResponse
    Agent->>Agent: Post-process results
    Agent-->>LSPClient: InlineCompletionList
    LSPClient-->>Extension: Display completion
    
    Extension->>Extension: User accepts completion
    Extension->>LSPClient: Notify acceptance
    LSPClient->>Agent: Custom notification
    Agent->>TabbyServer: POST /v1/events (select)
```

**Sources:** [clients/vscode/package.json:554-596]()

### Cross-Platform Support

Different IDEs connect to the agent using their respective LSP client libraries:

| IDE | Language | LSP Client | Communication |
|-----|----------|------------|---------------|
| VSCode | TypeScript | `vscode-languageclient` | stdio or IPC |
| IntelliJ | Kotlin | Built-in LSP support | stdio |
| Vim | VimScript | vim-lsp or coc.nvim | stdio |

**Sources:** [clients/vscode/package.json:595](), [clients/intellij/package.json:1-9]()

---

## Core Features and Request Flows

### Code Completion Pipeline

The agent orchestrates the code completion request with context collection and post-processing:

```mermaid
sequenceDiagram
    participant Editor
    participant Agent
    participant ContextCollector as "Context Collector"
    participant ServerAPI as "Tabby Server API"
    participant PostProcessor as "Post Processor"
    
    Editor->>Agent: textDocument/inlineCompletion<br/>(position, context)
    
    Agent->>ContextCollector: Collect context
    ContextCollector->>ContextCollector: Extract prefix/suffix
    ContextCollector->>ContextCollector: Find declarations
    ContextCollector->>ContextCollector: Recent edit snippets
    ContextCollector->>ContextCollector: Git repository info
    ContextCollector-->>Agent: CompletionContext
    
    Agent->>ServerAPI: POST /v1/completions<br/>{language, segments}
    ServerAPI-->>Agent: CompletionResponse
    
    Agent->>PostProcessor: Process completion
    PostProcessor->>PostProcessor: Limit scope by indentation
    PostProcessor->>PostProcessor: Calculate replace range
    PostProcessor->>PostProcessor: Filter by suffix similarity
    PostProcessor->>PostProcessor: Check repetitive patterns
    PostProcessor-->>Agent: Filtered completions
    
    Agent->>Agent: Cache result
    Agent-->>Editor: InlineCompletionList
    
    Agent->>ServerAPI: POST /v1/events<br/>{type: "view"}
```

**Key Context Collection Features:**

- **Declaration snippets**: Extracts relevant function/class declarations using tree-sitter
- **Recent edits**: Tracks recently modified code ranges across open editors
- **Git context**: Repository URL, remote references for RAG
- **Visible ranges**: Syncs all visible editor ranges for broader context

**Sources:** [clients/tabby-agent/CHANGELOG.md:8-13](), [clients/tabby-agent/CHANGELOG.md:47-53]()

### Chat Edit Flow

The agent supports inline chat editing commands for code modifications:

```mermaid
sequenceDiagram
    participant User
    participant Agent
    participant ChatAPI as "Chat API"
    participant FileSystem
    
    User->>Agent: tabby/chat/edit/start<br/>(command, selection)
    Agent->>Agent: Record edit session
    
    loop Streaming Response
        Agent->>ChatAPI: POST /v1/chat/completions<br/>(streaming)
        ChatAPI-->>Agent: Stream chunk
        Agent->>Agent: Parse and apply diff
        Agent->>User: Notify: tabby/chat/edit/didUpdate
    end
    
    User->>Agent: tabby/chat/edit/accept
    Agent->>FileSystem: Apply edits permanently
    Agent-->>User: Edit complete
    
    alt User discards
        User->>Agent: tabby/chat/edit/discard
        Agent->>Agent: Rollback changes
    end
```

**Sources:** [clients/tabby-agent/CHANGELOG.md:27-28]()

---

## Connection and Health Management

### Server Connection Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Disconnected
    
    Disconnected --> Connecting: initialize
    Connecting --> Ready: health check success
    Connecting --> Unauthorized: 401 response
    Connecting --> Disconnected: connection error
    
    Ready --> Fetching: completion request
    Fetching --> Ready: response received
    Fetching --> Disconnected: network error
    
    Ready --> Unauthorized: token expired
    Unauthorized --> Ready: token updated
    
    Unauthorized --> [*]: shutdown
    Ready --> [*]: shutdown
    Disconnected --> [*]: shutdown
```

### Status Monitoring

The agent tracks and reports multiple status dimensions:

| Status Type | Values | Triggers |
|-------------|--------|----------|
| Connection | `notInitialized`, `connecting`, `unauthorized`, `disconnected`, `ready` | Health checks, API responses |
| Completion Status | `noStatus`, `fetching`, `completionResponseSlow` | Request timing |
| Issues | `slowCompletionResponseTime`, `highCompletionTimeoutRate`, `connectionFailed` | Tracked statistics |

**Status Notification Flow:**

```mermaid
graph LR
    StatusChange["Status Change Event"]
    
    StatusChange --> Notification["tabby/status/didChange"]
    Notification --> StatusBar["Update IDE Status Bar"]
    
    StatusChange --> Message["tabby/status/showMessage"]
    Message --> UserNotification["Display User Message"]
    
    StatusChange --> Logger["Log to Output Channel"]
```

**Sources:** [clients/tabby-agent/CHANGELOG.md:8-12]()

---

## Advanced Features

### Post-Processing Pipeline

The agent applies multiple post-processing steps to improve completion quality:

**Indentation-Based Scope Limiting:**
- Restricts completions to the current line or block based on indentation
- Prevents generating code beyond the intended scope
- Configurable via `postprocess.limitScope.indentation.*` settings

**Syntax-Based Processing:**
- Uses tree-sitter for language-aware parsing
- Calculates accurate replace ranges to avoid duplicate brackets/quotes
- Limits completion scope based on AST structure
- Configurable via `postprocess.limitScope.experimentalSyntax` setting

**Content Filtering:**
- Removes completions too similar to suffix text (Levenshtein distance)
- Detects and filters repetitive character patterns
- Enforces minimum text length thresholds

**Sources:** [clients/vscode/CHANGELOG.md:285-296](), [clients/vscode/CHANGELOG.md:346-354]()

### Caching Strategy

The agent implements intelligent caching to improve responsiveness:

- **Completion caching**: Stores full completion results with prefix key
- **Partial acceptance**: Reuses cached completions when user accepts part of a suggestion
- **Invalidation**: Cache cleared on document changes that affect prefix context

### Telemetry and Event Tracking

The agent collects anonymous usage data when not disabled:

**Event Types:**
- `view`: Completion displayed to user
- `select`: Completion accepted
- `dismiss`: Completion rejected or timed out

**Telemetry Configuration:**
- Default: Enabled with anonymous usage tracking
- Override: Can be disabled via config file or server configuration
- Privacy: No code content or identifying information transmitted

**Sources:** [clients/vscode/CHANGELOG.md:401-405](), [clients/tabby-agent/CHANGELOG.md:8-10]()

---

## HTTP Proxy Support

The agent supports HTTP proxy configuration for network environments requiring proxies:

**Configuration Sources (in priority order):**
1. Config file `[proxy]` section
2. Environment variables: `HTTP_PROXY`, `HTTPS_PROXY`, `ALL_PROXY`, `NO_PROXY`
3. VSCode proxy settings (if enabled)

**Supported Proxy Types:**
- HTTP proxies
- HTTPS proxies via `http-proxy-agent`
- SOCKS4/5 proxies via `socks-proxy-agent`

**Sources:** [clients/tabby-agent/CHANGELOG.md:9](), [clients/vscode/CHANGELOG.md:200-202]()

---

## Security and Certificate Management

### TLS Certificate Loading

The agent loads CA certificates from multiple sources:

```mermaid
graph TB
    CertLoader["Certificate Loader"]
    
    CertLoader --> NodeBundle["Node.js Bundled CAs"]
    CertLoader --> SystemCerts["System-wide CAs"]
    CertLoader --> Platform["Platform-specific"]
    
    Platform --> MacCA["mac-ca<br/>(macOS Keychain)"]
    Platform --> WinCA["win-ca<br/>(Windows Certificate Store)"]
    Platform --> LinuxCA["System CA bundle<br/>(/etc/ssl/certs)"]
    
    CertLoader --> HTTPSAgent["HTTPS Agent<br/>with merged CAs"]
```

### Token Management

The agent handles authentication tokens with fallback priority:

1. **IDE-provided token**: Set in extension settings (highest priority)
2. **Config file token**: Set in `[server]` section
3. **Authorization header**: Custom `server.requestHeaders.Authorization`

Tokens are validated using JWT decoding and checked for expiration before requests.

**Sources:** [clients/vscode/CHANGELOG.md:274-277](), [clients/tabby-agent/CHANGELOG.md:61-64]()

---

## Logging and Debugging

### Log Levels

The agent supports configurable logging levels:

| Level | Output | Use Case |
|-------|--------|----------|
| `silent` | None | Production, minimal overhead |
| `error` | Errors only | Troubleshooting failures |
| `info` | Info + errors | Normal operation monitoring |
| `debug` | Debug + info + errors | Development and diagnostics |
| `verbose` | All messages | Detailed debugging |

### Log Output

Logs can be directed to multiple targets:
- Standard output (default for LSP communication)
- Log files via `file-stream-rotator`
- IDE output channels (VSCode Output panel)

**Sources:** [clients/tabby-agent/CHANGELOG.md:42-43](), [clients/vscode/CHANGELOG.md:276]()

---

## Version History and Breaking Changes

### Major Milestones

**Version 1.7.0** - Language Server Only
- Removed support for direct agent instantiation
- LSP is now the only supported interface
- Added inline chat editing support

**Version 1.6.0** - Multiple Choices
- Added support for multiple completion choices
- Introduced commit message generation

**Version 1.5.0** - Enhanced Context
- Added declaration snippet collection
- Added recently edited code snippets
- Git repository context support

**Version 1.4.0** - Configuration Sync
- System-wide CA certificate loading
- Server-side configuration retrieval
- Centralized logging system

**Sources:** [clients/tabby-agent/CHANGELOG.md:19-100]()

---

# Page: VS Code Extension

# VS Code Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/intellij/package.json](clients/intellij/package.json)
- [clients/tabby-agent/CHANGELOG.md](clients/tabby-agent/CHANGELOG.md)
- [clients/tabby-agent/package.json](clients/tabby-agent/package.json)
- [clients/tabby-agent/src/codeLens.ts](clients/tabby-agent/src/codeLens.ts)
- [clients/tabby-agent/src/utils/diff.ts](clients/tabby-agent/src/utils/diff.ts)
- [clients/vscode/CHANGELOG.md](clients/vscode/CHANGELOG.md)
- [clients/vscode/assets/chat-panel.css](clients/vscode/assets/chat-panel.css)
- [clients/vscode/package.json](clients/vscode/package.json)
- [clients/vscode/src/CodeActions.ts](clients/vscode/src/CodeActions.ts)
- [clients/vscode/src/Config.ts](clients/vscode/src/Config.ts)
- [clients/vscode/src/ContextVariables.ts](clients/vscode/src/ContextVariables.ts)
- [clients/vscode/src/InlineCompletionProvider.ts](clients/vscode/src/InlineCompletionProvider.ts)
- [clients/vscode/src/StatusBarItem.ts](clients/vscode/src/StatusBarItem.ts)
- [clients/vscode/src/chat/sidePanel.ts](clients/vscode/src/chat/sidePanel.ts)
- [clients/vscode/src/code-action/QuickFix.ts](clients/vscode/src/code-action/QuickFix.ts)
- [clients/vscode/src/commands/commandPalette.ts](clients/vscode/src/commands/commandPalette.ts)
- [clients/vscode/src/commands/connectToServer.ts](clients/vscode/src/commands/connectToServer.ts)
- [clients/vscode/src/commands/index.ts](clients/vscode/src/commands/index.ts)
- [clients/vscode/src/env.ts](clients/vscode/src/env.ts)
- [clients/vscode/src/extension.ts](clients/vscode/src/extension.ts)
- [clients/vscode/src/keybindings.ts](clients/vscode/src/keybindings.ts)
- [clients/vscode/src/lsp/ChatFeature.ts](clients/vscode/src/lsp/ChatFeature.ts)
- [clients/vscode/src/lsp/CodeLensMiddleware.ts](clients/vscode/src/lsp/CodeLensMiddleware.ts)
- [clients/vscode/src/lsp/FileTrackFeature.ts](clients/vscode/src/lsp/FileTrackFeature.ts)
- [clients/vscode/src/lsp/InitializationFeature.ts](clients/vscode/src/lsp/InitializationFeature.ts)
- [clients/vscode/tsconfig.build.json](clients/vscode/tsconfig.build.json)

</details>



## Purpose and Scope

This document describes the VSCode extension implementation (`vscode-tabby`) that provides the Tabby AI coding assistant experience within Visual Studio Code. The extension acts as a client to the `tabby-agent` LSP server (documented in [6.1](#6.1)) and implements VSCode-specific UI components including inline completion, chat panel, status bar, and command palette.

For information about the shared tabby-agent LSP server that this extension uses, see [Tabby Agent (Language Server)](#6.1). For the chat panel React component, see [Chat Panel Component](#5.2).

---

## Architecture Overview

The VSCode extension follows a modular architecture where the core logic is delegated to `tabby-agent` (running as an LSP server), while VSCode-specific UI concerns are handled by extension components.

**Extension Architecture Diagram**

```mermaid
graph TB
    subgraph "VSCode Extension Process"
        ExtensionTS["extension.ts<br/>activate()"]
        Client["Client<br/>(LSP wrapper)"]
        Config["Config"]
        ContextVariables["ContextVariables"]
        
        subgraph "UI Components"
            InlineCompletionProvider["InlineCompletionProvider"]
            ChatSidePanelProvider["ChatSidePanelProvider"]
            ChatWebview["ChatWebview"]
            StatusBarItem["StatusBarItem"]
            CommandPalette["CommandPalette"]
        end
        
        subgraph "Commands"
            Commands["Commands<br/>55+ registered commands"]
        end
        
        subgraph "LSP Features"
            ChatFeature["ChatFeature"]
            StatusFeature["StatusFeature"]
            AgentConfigFeature["AgentConfigFeature"]
            FileTrackerFeature["FileTrackerFeature"]
            CodeLensMiddleware["CodeLensMiddleware"]
        end
        
        subgraph "Additional Components"
            GitProvider["GitProvider"]
            CodeActions["CodeActions"]
            KeyBindingManager["KeyBindingManager"]
        end
    end
    
    subgraph "tabby-agent (LSP Server)"
        TabbyAgent["tabby-agent<br/>Language Server"]
    end
    
    subgraph "VSCode API"
        InlineCompletionAPI["Inline Completion API"]
        WebviewAPI["Webview API"]
        CommandAPI["Command API"]
        StatusBarAPI["Status Bar API"]
    end
    
    ExtensionTS --> Client
    ExtensionTS --> Config
    ExtensionTS --> ContextVariables
    ExtensionTS --> InlineCompletionProvider
    ExtensionTS --> ChatSidePanelProvider
    ExtensionTS --> StatusBarItem
    ExtensionTS --> Commands
    ExtensionTS --> GitProvider
    ExtensionTS --> CodeActions
    ExtensionTS --> KeyBindingManager
    
    Client --> ChatFeature
    Client --> StatusFeature
    Client --> AgentConfigFeature
    Client --> FileTrackerFeature
    Client --> CodeLensMiddleware
    
    Client --> TabbyAgent
    
    InlineCompletionProvider --> InlineCompletionAPI
    ChatSidePanelProvider --> ChatWebview
    ChatWebview --> WebviewAPI
    Commands --> CommandAPI
    StatusBarItem --> StatusBarAPI
```

**Sources:** [clients/vscode/src/extension.ts:1-114]()

---

## Extension Activation

The extension activates on startup via the `onStartupFinished` activation event defined in [clients/vscode/package.json:30-31](). The `activate()` function in `extension.ts` orchestrates initialization.

**Activation Sequence Diagram**

```mermaid
sequenceDiagram
    participant VSCode
    participant extension.ts
    participant Client
    participant Config
    participant InlineCompletionProvider
    participant ChatSidePanelProvider
    participant StatusBarItem
    participant Commands
    participant GitProvider
    participant TabbyAgent as tabby-agent LSP
    
    VSCode->>extension.ts: activate(context)
    
    extension.ts->>Client: createClient(context, logger)
    extension.ts->>Config: new Config(context)
    extension.ts->>InlineCompletionProvider: new InlineCompletionProvider(client, config)
    extension.ts->>GitProvider: new GitProvider()
    
    extension.ts->>Client: registerConfigManager(config)
    extension.ts->>Client: registerInlineCompletionProvider(provider)
    extension.ts->>Client: registerGitProvider(gitProvider)
    
    extension.ts->>ChatSidePanelProvider: new ChatSidePanelProvider(...)
    extension.ts->>VSCode: registerWebviewViewProvider("tabby.chatView", ...)
    
    extension.ts->>StatusBarItem: new StatusBarItem(client, config)
    extension.ts->>StatusBarItem: registerInContext(context)
    
    extension.ts->>Commands: new Commands(...)
    extension.ts->>Commands: register()
    
    extension.ts->>KeyBindingManager: getInstance().init()
    
    extension.ts->>CodeActions: new CodeActions(client, contextVariables)
    
    par Async Initialization
        extension.ts->>GitProvider: init()
        and
        extension.ts->>Client: start()
        Client->>TabbyAgent: Launch and connect via LSP
        TabbyAgent-->>Client: Ready
    end
```

**Key Initialization Steps:**

1. **Create Core Objects** ([clients/vscode/src/extension.ts:21-25]()): Instantiate `Client`, `Config`, `ContextVariables`, `InlineCompletionProvider`, and `GitProvider`

2. **Register Providers** ([clients/vscode/src/extension.ts:27-29]()): Register config manager, inline completion provider, and git provider with the LSP client

3. **Register Chat Panel** ([clients/vscode/src/extension.ts:33-38]()): Create `ChatSidePanelProvider` and register as webview view provider for `tabby.chatView`

4. **Register Status Bar** ([clients/vscode/src/extension.ts:41-42]()): Create and register `StatusBarItem`

5. **Register Commands** ([clients/vscode/src/extension.ts:45-54]()): Create `Commands` and register all command handlers

6. **Initialize Keybindings** ([clients/vscode/src/extension.ts:57]()): Initialize `KeyBindingManager` singleton

7. **Register Code Actions** ([clients/vscode/src/extension.ts:62]()): Create `CodeActions` to provide quick fixes

8. **Async Start** ([clients/vscode/src/extension.ts:67-81]()): Asynchronously initialize git provider and start LSP client

**Sources:** [clients/vscode/src/extension.ts:18-107](), [clients/vscode/package.json:30-32]()

---

## LSP Client Integration

The extension uses the `vscode-languageclient` package to communicate with `tabby-agent` as an LSP server. The `Client` class wraps the `LanguageClient` and adds custom features.

**LSP Client Structure**

```mermaid
graph TB
    subgraph "Client Class"
        ClientInstance["Client instance"]
        LanguageClient["LanguageClient<br/>(vscode-languageclient)"]
        
        subgraph "Custom Features"
            StatusFeature["StatusFeature<br/>Agent status tracking"]
            ChatFeature["ChatFeature<br/>Chat/edit commands"]
            AgentConfigFeature["AgentConfigFeature<br/>Server config sync"]
            TelemetryFeature["TelemetryFeature<br/>Event posting"]
            FileTrackerFeature["FileTrackerFeature<br/>Active editor tracking"]
        end
        
        subgraph "Middlewares"
            CodeLensMiddleware["CodeLensMiddleware<br/>Edit preview decorations"]
        end
        
        subgraph "Managed Components"
            ConfigManager["Config<br/>(from extension)"]
            InlineCompletionProvider["InlineCompletionProvider<br/>(from extension)"]
            GitProvider["GitProvider<br/>(from extension)"]
        end
    end
    
    ClientInstance --> LanguageClient
    ClientInstance --> StatusFeature
    ClientInstance --> ChatFeature
    ClientInstance --> AgentConfigFeature
    ClientInstance --> TelemetryFeature
    ClientInstance --> FileTrackerFeature
    ClientInstance --> CodeLensMiddleware
    
    ClientInstance -.->|manages| ConfigManager
    ClientInstance -.->|manages| InlineCompletionProvider
    ClientInstance -.->|manages| GitProvider
    
    LanguageClient -->|LSP Protocol| TabbyAgent["tabby-agent<br/>LSP Server"]
```

**Client Creation and Configuration:**

The client is created by `createClient()` which configures the language server executable and middleware:

- **Server Executable** ([clients/vscode/src/lsp/client.ts]()): Launches `tabby-agent` binary from node_modules with appropriate arguments for node or browser environment

- **Initialization Options** ([clients/vscode/src/lsp/InitializationFeature.ts:18-36]()): Passes client info, config, and capabilities through `InitializationFeature.fillInitializeParams()`

- **Code Lens Middleware** ([clients/vscode/src/lsp/CodeLensMiddleware.ts:81-101]()): Intercepts code lens requests to add decorations for inline edit previews

**Custom LSP Features:**

| Feature Class | Purpose | Key Methods |
|--------------|---------|-------------|
| `StatusFeature` | Tracks agent status (ready, disconnected, unauthorized, etc.) | `fetchAgentStatusInfo()`, `editIgnoredIssues()` |
| `ChatFeature` | Provides chat/edit commands | `generateCommitMessage()`, `provideEdit()`, `resolveEdit()` |
| `AgentConfigFeature` | Syncs server-side configuration | Listens to `tabby/agent/didUpdateServerInfo` |
| `TelemetryFeature` | Posts completion events to server | `postEvent()` |
| `FileTrackerFeature` | Tracks active editor for context | `addingChangeEditor()` |

**Sources:** [clients/vscode/src/lsp/client.ts](), [clients/vscode/src/lsp/InitializationFeature.ts:1-70](), [clients/vscode/src/lsp/ChatFeature.ts:1-135](), [clients/vscode/src/lsp/FileTrackFeature.ts:1-60](), [clients/vscode/src/lsp/CodeLensMiddleware.ts:1-194]()

---

## Inline Completion Provider

The `InlineCompletionProvider` implements VSCode's `InlineCompletionItemProvider` interface to display code completions from the tabby-agent LSP server.

**Inline Completion Flow**

```mermaid
sequenceDiagram
    participant VSCode
    participant InlineCompletionProvider
    participant Client
    participant TabbyAgent
    participant StatusBarItem
    
    VSCode->>InlineCompletionProvider: provideInlineCompletionItems(document, position, context)
    
    alt Trigger mode is manual and trigger is automatic
        InlineCompletionProvider-->>VSCode: return null
    end
    
    alt Current language is disabled
        InlineCompletionProvider-->>VSCode: return null
    end
    
    InlineCompletionProvider->>InlineCompletionProvider: handleEvent("dismiss")<br/>for previous completion
    
    InlineCompletionProvider->>Client: sendRequest(InlineCompletionRequest, params)
    InlineCompletionProvider->>InlineCompletionProvider: this.ongoing = request
    InlineCompletionProvider->>StatusBarItem: emit("didChangeLoading", true)
    
    Client->>TabbyAgent: InlineCompletionRequest
    TabbyAgent-->>Client: InlineCompletionList
    
    InlineCompletionProvider->>InlineCompletionProvider: this.ongoing = null
    InlineCompletionProvider->>StatusBarItem: emit("didChangeLoading", false)
    
    InlineCompletionProvider->>InlineCompletionProvider: handleEvent("show", result)
    InlineCompletionProvider->>InlineCompletionProvider: Create displayedCompletion record
    
    InlineCompletionProvider-->>VSCode: InlineCompletionItem[]<br/>with accept callback
    
    VSCode->>VSCode: User accepts completion
    VSCode->>InlineCompletionProvider: callback() from command arguments
    InlineCompletionProvider->>InlineCompletionProvider: handleEvent("accept", result, index)
    InlineCompletionProvider->>Client: postEvent({type: "select", eventId, ...})
```

**Key Implementation Details:**

1. **Trigger Mode Handling** ([clients/vscode/src/InlineCompletionProvider.ts:61-64]()): Respects automatic vs manual trigger mode from config

2. **Language Filtering** ([clients/vscode/src/InlineCompletionProvider.ts:67-71]()): Skips disabled languages based on config

3. **Selection Check** ([clients/vscode/src/InlineCompletionProvider.ts:74-81]()): Automatically skips when text is selected

4. **Loading State** ([clients/vscode/src/InlineCompletionProvider.ts:44-46](), [102-106]()): Tracks ongoing request and emits `didChangeLoading` events for status bar

5. **Event Tracking** ([clients/vscode/src/InlineCompletionProvider.ts:152-214]()): Records `show`, `accept`, `dismiss`, `accept_word`, `accept_line` events with timing

6. **Callback Registration** ([clients/vscode/src/InlineCompletionProvider.ts:128-137]()): Each completion item has a command callback for acceptance tracking

**Event Types and Telemetry:**

| Event | Trigger | Telemetry Type |
|-------|---------|----------------|
| `show` | Completion displayed | `view` |
| `accept` | Full completion accepted | `select` |
| `dismiss` | Completion hidden without acceptance | `dismiss` |
| `accept_word` | Partial acceptance (next word) | `select` with `selectKind: "line"` |
| `accept_line` | Partial acceptance (next line) | `select` with `selectKind: "line"` |

**Sources:** [clients/vscode/src/InlineCompletionProvider.ts:1-239](), [clients/vscode/src/commands/index.ts:192-222]()

---

## Chat Integration

The chat integration consists of two main components: `ChatSidePanelProvider` (VSCode side panel) and `ChatWebview` (webview wrapper).

**Chat Component Structure**

```mermaid
graph TB
    subgraph "VSCode Extension"
        ChatSidePanelProvider["ChatSidePanelProvider<br/>WebviewViewProvider"]
        ChatWebview["ChatWebview<br/>Webview Manager"]
        Commands["Commands<br/>Chat-related commands"]
        ContextVariables["ContextVariables<br/>chatSidePanelStatus<br/>terminalContextEnabled"]
    end
    
    subgraph "Webview Content"
        StaticHTML["Static HTML<br/>assets/chat-panel.html"]
        Iframe["iframe element"]
        TabbyChatPanel["tabby-chat-panel<br/>React component"]
    end
    
    subgraph "Communication"
        MessageChannel["PostMessage API"]
        TabbyThreads["tabby-threads<br/>Message protocol"]
    end
    
    ChatSidePanelProvider --> ChatWebview
    ChatWebview --> StaticHTML
    StaticHTML --> Iframe
    Iframe --> TabbyChatPanel
    
    ChatWebview <-.->|postMessage| MessageChannel
    MessageChannel <-.->|tabby-threads| TabbyChatPanel
    
    Commands -.->|executeCommand<br/>navigate<br/>addRelevantContext| ChatWebview
    ChatWebview -.->|didChangedStatus| ContextVariables
```

**ChatSidePanelProvider** ([clients/vscode/src/chat/sidePanel.ts:7-36]())

Implements `WebviewViewProvider` interface:
- Resolves webview view when side panel is opened
- Delegates to `ChatWebview` for actual webview management
- Updates `ContextVariables` for visibility and status

**ChatWebview** ([clients/vscode/src/chat/webview.ts]())

Manages webview lifecycle and communication:

1. **Initialization** (`init(webview)`): Sets up webview with HTML content from [clients/vscode/assets/chat-panel.html]()

2. **Static Content Display**: Shows loading/error states using static HTML before iframe loads

3. **Message Protocol**: Uses `tabby-threads` for bidirectional communication with React chat panel

4. **Command Methods**:
   - `executeCommand(command)`: Send commands like "explain", "fix", "generate-docs"
   - `addRelevantContext(context)`: Add file/code context to chat
   - `navigate(target)`: Navigate to "new-chat" or "history"
   - `isFocused()`: Check if webview has focus

**Chat-Related Commands** ([clients/vscode/src/commands/index.ts:229-296]())

| Command | Description | Implementation |
|---------|-------------|----------------|
| `tabby.chat.explainCodeBlock` | Explain selected code | Focus chat + execute "explain" |
| `tabby.chat.fixCodeBlock` | Fix selected code | Focus chat + execute "fix" |
| `tabby.chat.generateCodeBlockDoc` | Generate documentation | Focus chat + execute "generate-docs" |
| `tabby.chat.generateCodeBlockTest` | Generate tests | Focus chat + execute "generate-tests" |
| `tabby.chat.codeReviewCodeBlock` | Review code | Focus chat + execute "code-review" |
| `tabby.chat.addRelevantContext` | Add selection to chat | Focus chat + addRelevantContext() |
| `tabby.chat.addFileContext` | Add file to chat | Focus chat + addRelevantContext() |
| `tabby.chat.createPanel` | Open chat in editor tab | Create webview panel |
| `tabby.chat.navigate.newChat` | Start new chat | navigate("new-chat") |
| `tabby.chat.navigate.history` | View chat history | navigate("history") |
| `tabby.chat.toggleFocus` | Toggle focus between editor and chat | Check focus + focus/unfocus |

**Context Collection** ([clients/vscode/src/chat/context.ts]())

The extension collects context for chat from:
- Selected code range (with git blame info if available)
- Entire file content
- Git repository information

**Terminal Context** ([clients/vscode/src/terminal.ts]())

Commands for terminal integration:
- `tabby.terminal.explainSelection`: Explain terminal command
- `tabby.terminal.addSelectionToChat`: Add terminal output to chat

**Sources:** [clients/vscode/src/chat/sidePanel.ts:1-37](), [clients/vscode/src/chat/webview.ts](), [clients/vscode/src/commands/index.ts:229-514](), [clients/vscode/assets/chat-panel.html](), [clients/vscode/assets/chat-panel.css:1-74]()

---

## Inline Edit Feature

The inline edit feature allows users to edit code using AI suggestions with a diff-style preview. The preview uses conflict markers (`<<<<<<< tabby-...` and `>>>>>>> tabby-...`) and is rendered with decorations via code lens.

**Inline Edit Flow**

```mermaid
sequenceDiagram
    participant User
    participant VSCode
    participant Commands
    participant InlineEditController
    participant Client
    participant TabbyAgent
    participant CodeLensProvider
    
    User->>VSCode: Ctrl+I (or context menu)
    VSCode->>Commands: tabby.chat.edit.start
    
    Commands->>InlineEditController: new InlineEditController(..., editor, range)
    Commands->>InlineEditController: start(userCommand, token)
    
    InlineEditController->>InlineEditController: showQuickInput()<br/>Prompt for edit command
    User-->>InlineEditController: Enter command
    
    InlineEditController->>ContextVariables: chatEditInProgress = true
    
    InlineEditController->>Client: chat.provideEdit(params, token)
    Client->>TabbyAgent: ChatEditRequest
    
    loop Streaming response
        TabbyAgent-->>Client: Partial edit token
        Client-->>InlineEditController: editToken
        InlineEditController->>InlineEditController: applyEditToDocument()<br/>Update preview markers
        InlineEditController->>VSCode: Document changed
        VSCode->>CodeLensProvider: Request code lenses
        CodeLensProvider-->>VSCode: Code lenses with decorations
    end
    
    InlineEditController->>ContextVariables: chatEditInProgress = false<br/>chatEditResolving = true
    
    User->>VSCode: Ctrl+Enter or Escape
    VSCode->>Commands: tabby.chat.edit.accept or .discard
    Commands->>Client: chat.resolveEdit({action: "accept"})
    Client->>TabbyAgent: ChatEditResolveRequest
    TabbyAgent->>TabbyAgent: Apply/discard changes
    TabbyAgent-->>Client: true
    Client->>InlineEditController: Clean up markers
    InlineEditController->>ContextVariables: chatEditResolving = false
```

**Preview Marker Format** ([clients/tabby-agent/src/codeLens.ts:68-98]())

The edit preview uses conflict-style markers with metadata:

```
<<<<<<< tabby-abc123
[markers]
modified lines
>>>>>>> tabby-abc123 [markers]
```

Marker characters indicate line states:
- `#` = Comments
- `.` = Waiting (not yet generated)
- `|` = In progress (being generated)
- `=` = Unchanged
- `+` = Inserted
- `-` = Deleted

**Code Lens Decorations** ([clients/vscode/src/lsp/CodeLensMiddleware.ts:20-79]())

The `CodeLensMiddleware` applies decorations for each line type:

| Line Type | Decoration | VSCode Theme Color |
|-----------|------------|-------------------|
| `header` | Header line with Accept/Discard | `merge.incomingHeaderBackground` |
| `footer` | Footer marker | `merge.incomingHeaderBackground` |
| `comments` | AI reasoning comments | `editorInlayHint.foreground` |
| `waiting` | Pending generation | `editor.inactiveSelectionBackground` |
| `inProgress` | Currently generating | `diffEditor.insertedLineBackground` |
| `unchanged` | No change | (no decoration) |
| `inserted` | Added lines | `diffEditor.insertedLineBackground` |
| `deleted` | Removed lines | `diffEditor.removedLineBackground` |

**Character-Level Diffs** ([clients/tabby-agent/src/utils/diff.ts:1-95]())

For inserted and deleted lines, character-level diffs are computed using the `codiff` library to highlight exact changes within lines.

**Edit Commands** ([clients/vscode/src/commands/index.ts:298-371]())

| Command | Keybinding | Action |
|---------|-----------|--------|
| `tabby.chat.edit.start` | Ctrl+I / Cmd+I | Start inline editing |
| `tabby.chat.edit.stop` | Escape (when in progress) | Cancel ongoing edit |
| `tabby.chat.edit.accept` | Ctrl+Enter / Cmd+Enter | Accept changes |
| `tabby.chat.edit.discard` | Escape (when resolving) | Discard changes |

**Sources:** [clients/vscode/src/inline-edit/index.ts](), [clients/vscode/src/commands/index.ts:298-371](), [clients/vscode/src/lsp/CodeLensMiddleware.ts:1-194](), [clients/tabby-agent/src/codeLens.ts:1-291](), [clients/tabby-agent/src/utils/diff.ts:1-95]()

---

## Command System

The extension registers 55+ commands through the `Commands` class. Commands are organized into categories and many are conditionally enabled based on context variables.

**Command Registration** ([clients/vscode/package.json:36-183]())

Commands are defined in `package.json` with:
- `command`: Unique identifier (prefixed with `tabby.`)
- `title`: Display name
- `category`: "Tabby"
- `enablement`: Optional when-clause for conditional enabling

**Commands Class Structure**

```mermaid
graph TB
    subgraph "Commands Class"
        CommandsInstance["Commands instance"]
        CommandHandlers["commands: Record<string, Function>"]
        
        subgraph "Command Categories"
            ServerCommands["Server Connection<br/>connectToServer<br/>updateToken<br/>reconnectToServer"]
            CompletionCommands["Code Completion<br/>inlineCompletion.trigger<br/>inlineCompletion.accept<br/>toggleInlineCompletionTriggerMode"]
            ChatCommands["Chat<br/>chat.explainCodeBlock<br/>chat.addRelevantContext<br/>chat.edit.start"]
            GitCommands["Git Integration<br/>chat.generateCommitMessage<br/>chat.generateBranchName"]
            SettingsCommands["Settings<br/>openSettings<br/>openTabbyAgentSettings<br/>toggleLanguageInlineCompletion"]
            UtilityCommands["Utilities<br/>openOnlineHelp<br/>gettingStarted<br/>commandPalette.trigger"]
        end
    end
    
    CommandsInstance --> CommandHandlers
    CommandHandlers --> ServerCommands
    CommandHandlers --> CompletionCommands
    CommandHandlers --> ChatCommands
    CommandHandlers --> GitCommands
    CommandHandlers --> SettingsCommands
    CommandHandlers --> UtilityCommands
```

**Command Registration Flow** ([clients/vscode/src/commands/index.ts:47-53]())

```typescript
register() {
  const registrations = Object.entries(this.commands).map(([key, handler]) => {
    const commandName = `tabby.${key}`;
    return commands.registerCommand(commandName, handler, this);
  });
  this.context.subscriptions.push(...registrations);
}
```

**Key Command Implementations:**

**Server Connection** ([clients/vscode/src/commands/index.ts:70-98]())
- `connectToServer`: Shows `ConnectToServerWidget` to select/add server
- `updateToken`: Updates authentication token for current server
- `reconnectToServer`: Forces reconnection check

**Inline Completion** ([clients/vscode/src/commands/index.ts:192-222]())
- `inlineCompletion.trigger`: Triggers manual completion (Alt+\\)
- `inlineCompletion.accept`: Accepts completion with auto-import quick fix
- `inlineCompletion.acceptNextWord`: Accepts next word (Ctrl+Right)
- `inlineCompletion.acceptNextLine`: Accepts next line (Tab in tabby-style)
- `inlineCompletion.dismiss`: Dismisses visible completion (Escape)

**Git Integration** ([clients/vscode/src/commands/index.ts:372-500]())
- `chat.generateCommitMessage`: Generates commit message from git diff, with progress notification
- `chat.generateBranchName`: Shows quick pick with AI-suggested branch names, creates branch on selection

**Command Palette** ([clients/vscode/src/commands/commandPalette.ts:12-245]())

The `CommandPalette` class provides a unified UI for accessing Tabby features:

```typescript
show() {
  const quickPick = window.createQuickPick();
  quickPick.title = "Tabby Command Palette";
  quickPick.items = this.buildMenuItems();
  // ... sections for status, chat, completion, settings, help
}
```

Sections include:
1. **Status**: Current connection status with action button
2. **Chat**: Link to chat panel (if available)
3. **Code Completion**: Toggle auto/manual mode, toggle per-language
4. **Settings**: Connect to server, update token, open settings/logs
5. **Help & Support**: Online documentation links

**Sources:** [clients/vscode/src/commands/index.ts:1-548](), [clients/vscode/src/commands/commandPalette.ts:1-246](), [clients/vscode/src/commands/connectToServer.ts:1-247](), [clients/vscode/package.json:36-323]()

---

## Status Bar and Context Variables

The extension uses a status bar item to display current state and context variables for conditional command enablement.

**Status Bar Item**

```mermaid
graph TB
    subgraph "Status Bar Item"
        StatusBarItem["StatusBarItem instance"]
        
        subgraph "Status States"
            Initializing["$(loading~spin) Tabby<br/>Initializing..."]
            Connecting["$(loading~spin) Tabby<br/>Connecting..."]
            Ready["$(check) Tabby<br/>Ready"]
            Manual["$(chevron-right) Tabby<br/>Manual trigger"]
            Disabled["$(x) Tabby<br/>Disabled for language"]
            Disconnected["$(debug-disconnect) Tabby<br/>Disconnected"]
            Unauthorized["$(key) Tabby<br/>Unauthorized"]
            Warning["$(warning) Tabby<br/>Slow Response / Rate Limited"]
        end
    end
    
    StatusBarItem --> Initializing
    StatusBarItem --> Connecting
    StatusBarItem --> Ready
    StatusBarItem --> Manual
    StatusBarItem --> Disabled
    StatusBarItem --> Disconnected
    StatusBarItem --> Unauthorized
    StatusBarItem --> Warning
```

**StatusBarItem Implementation** ([clients/vscode/src/StatusBarItem.ts:1-184]())

The status bar updates based on:
1. **Language Client State**: `Stopped`, `Starting`, `Running`
2. **Agent Status**: `connecting`, `unauthorized`, `disconnected`, `ready`, `readyForAutoTrigger`, `readyForManualTrigger`, `fetching`, `completionResponseSlow`, `rateLimitExceeded`
3. **Trigger Mode**: Automatic vs Manual from config
4. **Language Filter**: Whether current language is disabled
5. **VSCode Settings**: Whether inline suggestions are enabled

**Context Variables** ([clients/vscode/src/ContextVariables.ts:1-125]())

The `ContextVariables` class manages VSCode context keys for command enablement:

| Context Variable | Type | Usage |
|-----------------|------|-------|
| `tabby.status` | string | Agent connection status |
| `tabby.chatSidePanelStatus` | string | Chat panel ready state ("loading", "ready", "error") |
| `tabby.chatEnabled` | boolean | Whether chat features are available |
| `tabby.chatEditInProgress` | boolean | Whether inline edit is generating |
| `tabby.chatEditResolving` | boolean | Whether edit preview needs resolution |
| `tabby.inlineCompletionTriggerMode` | string | "automatic" or "manual" |
| `tabby.chatSidePanelVisible` | boolean | Whether chat side panel is visible |
| `tabby.terminalContextEnabled` | boolean | Whether terminal context features are enabled |

**Context-Dependent Command Enablement Examples:**

From [clients/vscode/package.json:232-284]():

```json
{
  "command": "tabby.inlineCompletion.trigger",
  "when": "tabby.inlineCompletionTriggerMode === 'manual' && !editorHasSelection && !inlineSuggestionsVisible"
}
```

```json
{
  "command": "tabby.chat.edit.stop",
  "when": "tabby.chatEditInProgress && editorTextFocus && !editorReadonly"
}
```

```json
{
  "command": "tabby.chat.navigate.newChat",
  "enablement": "tabby.chatSidePanelStatus === 'ready'"
}
```

**Status Update Flow:**

1. LSP client state changes → `StatusBarItem.update()`
2. Agent status changes → `StatusFeature` emits "didChange" → `ContextVariables` and `StatusBarItem` update
3. Config changes → `Config` emits "updated" → `StatusBarItem.update()`
4. Active editor changes → `StatusBarItem.update()` (for language-specific display)

**Sources:** [clients/vscode/src/StatusBarItem.ts:1-184](), [clients/vscode/src/ContextVariables.ts:1-125](), [clients/vscode/package.json:232-322]()

---

## Configuration Management

The `Config` class manages VSCode settings and persistent state using workspace configuration and global state (memento).

**Configuration Architecture**

```mermaid
graph TB
    subgraph "Config Class"
        ConfigInstance["Config instance"]
        
        subgraph "Workspace Configuration"
            TabbyEndpoint["tabby.endpoint<br/>Server URL"]
            TabbyKeybindings["tabby.keybindings<br/>vscode-style / tabby-style"]
            TabbyTelemetry["tabby.config.telemetry<br/>Disable tracking"]
            TabbyAdvanced["tabby.settings.advanced<br/>Object with nested settings"]
        end
        
        subgraph "Advanced Settings"
            TriggerMode["inlineCompletion.triggerMode<br/>automatic / manual"]
            DisabledLanguages["inlineCompletion.disabledLanguages<br/>string[]"]
            ChatEditHistory["chatEdit.history<br/>number"]
            UseVSCodeProxy["useVSCodeProxy<br/>boolean"]
        end
        
        subgraph "Global State (Memento)"
            ServerRecords["server.serverRecords<br/>Map<endpoint, {token, updatedAt}>"]
            EditRecentlyCommand["edit.recentlyCommand<br/>string[]"]
        end
    end
    
    subgraph "VSCode Settings"
        EditorInlineSuggest["editor.inlineSuggest.enabled"]
        HttpProxy["http.proxy<br/>https.proxy<br/>http.proxyAuthorization"]
    end
    
    ConfigInstance --> TabbyEndpoint
    ConfigInstance --> TabbyKeybindings
    ConfigInstance --> TabbyTelemetry
    ConfigInstance --> TabbyAdvanced
    
    TabbyAdvanced --> TriggerMode
    TabbyAdvanced --> DisabledLanguages
    TabbyAdvanced --> ChatEditHistory
    TabbyAdvanced --> UseVSCodeProxy
    
    ConfigInstance --> ServerRecords
    ConfigInstance --> EditRecentlyCommand
    
    ConfigInstance -.->|reads| EditorInlineSuggest
    ConfigInstance -.->|reads if useVSCodeProxy| HttpProxy
```

**Configuration Properties** ([clients/vscode/package.json:381-438]())

Main settings:

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `tabby.endpoint` | string | `http://localhost:8080` | Tabby server URL |
| `tabby.keybindings` | enum | `vscode-style` | Keybinding profile (vscode-style / tabby-style) |
| `tabby.config.telemetry` | boolean | `false` | Disable anonymous usage tracking |

Advanced settings (nested in `tabby.settings.advanced`):

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `inlineCompletion.triggerMode` | enum | `automatic` | Automatic or manual completion trigger |
| `inlineCompletion.disabledLanguages` | array | `[]` | Language IDs to disable completion |
| `chatEdit.history` | number | `20` | Max recently used inline edit commands |
| `useVSCodeProxy` | boolean | `true` | Use VSCode proxy settings |

**Server Records** ([clients/vscode/src/Config.ts:55-67]())

Server records are stored in global state (memento) as a map of endpoint → token:

```typescript
get serverRecords(): ServerRecords {
  const records = this.memento.get("server.serverRecords", {});
  return new Map(Object.entries(records));
}

async updateServerRecords(value: ServerRecords) {
  const obj: Record<string, ServerRecordValue> = {};
  value.forEach((v, k) => { obj[k] = v; });
  await this.memento.update("server.serverRecords", obj);
  this.emit("updated");
}
```

This allows the extension to remember tokens for multiple servers.

**Client-Provided Config** ([clients/vscode/src/Config.ts:163-186]())

The `buildClientProvidedConfig()` method constructs configuration passed to tabby-agent during initialization:

```typescript
buildClientProvidedConfig(): ClientProvidedConfig {
  return {
    proxy: {
      url: this.useVSCodeProxy ? this.proxyUrl : "",
      authorization: this.useVSCodeProxy ? this.proxyAuthorization : "",
    },
    server: {
      endpoint: this.serverEndpoint,
      token: this.serverEndpoint ? this.serverRecords.get(this.serverEndpoint)?.token : undefined,
    },
    inlineCompletion: {
      triggerMode: this.inlineCompletionTriggerMode == "automatic" ? "auto" : "manual",
    },
    keybindings: this.keybindings == "tabby-style" ? "tabby-style" : "default",
    anonymousUsageTracking: {
      disable: this.anonymousUsageTrackingDisabled,
    },
  };
}
```

**Configuration Change Handling** ([clients/vscode/src/Config.ts:21-34]())

The Config class listens for workspace configuration changes and emits "updated" events:

```typescript
workspace.onDidChangeConfiguration(async (event) => {
  if (
    event.affectsConfiguration("tabby") ||
    event.affectsConfiguration("editor.inlineSuggest") ||
    event.affectsConfiguration("http.proxy") ||
    event.affectsConfiguration("https.proxy") ||
    event.affectsConfiguration("http.proxyAuthorization")
  ) {
    this.emit("updated");
  }
});
```

Components like `StatusBarItem`, `ContextVariables`, and `InlineCompletionProvider` listen to these events to update their state.

**Sources:** [clients/vscode/src/Config.ts:1-188](), [clients/vscode/package.json:381-438]()

---

## Code Actions

The extension provides code actions (quick fixes) for AI-assisted fixes and inline editing.

**Code Action Providers**

```mermaid
graph TB
    subgraph "CodeActions Class"
        CodeActionsInstance["CodeActions instance"]
        Providers["codeActionProviders: CodeActionProvider[]"]
    end
    
    subgraph "Provider Implementations"
        QuickFixProvider["QuickFixCodeActionProvider<br/>Fix using Tabby"]
        InlineEditProvider["InlineEditCodeActionProvider<br/>Edit with Tabby"]
    end
    
    subgraph "Trigger Conditions"
        DiagnosticErrors["LSP Diagnostics<br/>(errors/warnings)"]
        EditorSelection["Editor Selection"]
    end
    
    CodeActionsInstance --> Providers
    Providers --> QuickFixProvider
    Providers --> InlineEditProvider
    
    DiagnosticErrors --> QuickFixProvider
    EditorSelection --> InlineEditProvider
```

**QuickFixCodeActionProvider** ([clients/vscode/src/code-action/QuickFix.ts:1-82]())

Provides two actions when LSP diagnostics (errors/warnings) are present:

1. **"Fix using Tabby"** (`CodeActionKind.QuickFix`)
   - Command: `tabby.chat.edit.start`
   - Arguments: `[undefined, mergedRange, quickFixCmd]`
   - Prompt includes error messages: `"Here is some error information that occurred in the selection: Error 0: ... Please provide the correct command to fix the error."`

2. **"Explain using Tabby"** (`CodeActionKind.QuickFix`)
   - Command: `tabby.chat.explainCodeBlock`
   - Arguments: `[explainErrorCmd]`
   - Prompt includes error messages for explanation

**InlineEditCodeActionProvider** ([clients/vscode/src/code-action/InlineEdit.ts]())

Provides action when code is selected:

- **"Edit with Tabby"** (`CodeActionKind.RefactorInline`)
  - Command: `tabby.chat.edit.start`
  - Arguments: `[undefined, selection, undefined]`
  - Opens inline edit input for selected code

**Auto-Import Quick Fix** ([clients/vscode/src/commands/index.ts:195-209]())

After accepting an inline completion, the extension automatically applies import-related quick fixes:

```typescript
"inlineCompletion.accept": async () => {
  const uri = editor.document.uri;
  const range = this.inlineCompletionProvider.calcEditedRangeAfterAccept();
  
  await commands.executeCommand("editor.action.inlineSuggest.commit");
  
  if (range) {
    applyQuickFixes(uri, range);  // Auto-apply import fixes
  }
}
```

The `applyQuickFixes()` function searches for quick fixes with "import" in the title and automatically applies the first one.

**Sources:** [clients/vscode/src/CodeActions.ts:1-20](), [clients/vscode/src/code-action/QuickFix.ts:1-82](), [clients/vscode/src/code-action/InlineEdit.ts](), [clients/vscode/src/commands/index.ts:195-209]()

---

## Keybindings Management

The extension provides two keybinding profiles and manages custom keybindings through the `KeyBindingManager` singleton.

**Keybinding Profiles** ([clients/vscode/package.json:440-513]())

**VSCode-Style (Default):**

| Action | Windows/Linux | macOS |
|--------|--------------|-------|
| Accept completion | Tab | Tab |
| Accept next word | Ctrl+Right | Cmd+Right |
| Manual trigger | Alt+\\ | Alt+\\ |

**Tabby-Style (Experimental):**

| Action | Windows/Linux | macOS |
|--------|--------------|-------|
| Accept completion | Ctrl+Tab | Ctrl+Tab |
| Accept next line | Tab | Tab |
| Accept next word | Ctrl+Right | Cmd+Right |
| Manual trigger | Alt+\\ | Alt+\\ |

**Other Important Keybindings:**

| Action | Windows/Linux | macOS |
|--------|--------------|-------|
| Start inline edit | Ctrl+I | Cmd+I |
| Stop inline edit | Escape | Escape |
| Accept edit | Ctrl+Enter | Cmd+Enter |
| Discard edit | Escape | Escape |
| Toggle chat focus | Ctrl+L | Cmd+L |
| Add to chat | Ctrl+L (with selection) | Cmd+L (with selection) |

**KeyBindingManager Class** ([clients/vscode/src/keybindings.ts:18-125]())

The singleton manager reads keybindings from:
- Desktop: `~/.config/Code/User/keybindings.json` (Linux) or `~/Library/Application Support/Code/User/keybindings.json` (macOS)
- Browser: `.vscode/keybindings.json` in workspace

**Initialization:**

```typescript
public async init(): Promise<void> {
  this.keybindings = await this.readKeyBindings();
}
```

**Keybinding Resolution:**

1. Check if command is explicitly disabled (`-commandName`)
2. Check for user custom binding
3. Fall back to package.json default binding

**Usage in Code Lens:**

The `CodeLensMiddleware` uses keybinding information to display shortcuts in inline edit headers ([clients/vscode/src/lsp/CodeLensMiddleware.ts:155-175]()):

```typescript
const binding = KeyBindingManager.getInstance().getKeybinding(commandId);
const formattedShortcut = binding ? formatShortcut(binding) : "";
const shortcutText = isBrowser ? "" : formattedShortcut ? ` (${formattedShortcut})` : "";
codeLens.command.title += shortcutText;
```

This displays "Accept (Cmd+Enter)" instead of just "Accept".

**Shortcut Formatting** ([clients/vscode/src/keybindings.ts:144-189]())

The `formatShortcut()` function converts keybinding strings to platform-appropriate display:

- macOS: `⌃` (Ctrl), `⇧` (Shift), `⌥` (Alt/Option), `⌘` (Cmd)
- Windows/Linux: `Ctrl`, `Shift`, `Alt`, `Windows`/`Super`

**Sources:** [clients/vscode/src/keybindings.ts:1-189](), [clients/vscode/package.json:440-513](), [clients/vscode/src/lsp/CodeLensMiddleware.ts:155-175]()

---

## Menu Contributions

The extension adds menu items to various VSCode contexts for quick access to Tabby features.

**Menu Structure** ([clients/vscode/package.json:184-323]())

```mermaid
graph TB
    subgraph "Menu Contributions"
        EditorContext["Editor Context Menu"]
        SCMTitle["SCM View Title"]
        ChatViewTitle["Chat View Title"]
        CommandPalette["Command Palette"]
        TerminalContext["Terminal Context Menu"]
    end
    
    subgraph "Tabby Submenu"
        EditStart["Start Inline Editing"]
        Explain["Explain This"]
        CodeReview["Code Review"]
        AddSelection["Add Selection to Chat"]
        AddFile["Add File to Chat"]
    end
    
    subgraph "SCM Menu"
        GenerateCommit["Generate Commit Message<br/>$(sparkle)"]
    end
    
    subgraph "Chat View Menu"
        NewChat["New Chat<br/>$(add)"]
        History["Chat History<br/>$(history)"]
        OpenInEditor["Open Chat in Editor"]
    end
    
    subgraph "Terminal Menu"
        ExplainTerminal["Explain"]
        AddTerminalToChat["Add Selection to Chat"]
    end
    
    EditorContext --> TabbySubmenu[Tabby Submenu]
    TabbySubmenu --> EditStart
    TabbySubmenu --> Explain
    TabbySubmenu --> CodeReview
    TabbySubmenu --> AddSelection
    TabbySubmenu --> AddFile
    
    SCMTitle --> GenerateCommit
    
    ChatViewTitle --> NewChat
    ChatViewTitle --> History
    ChatViewTitle --> OpenInEditor
    
    TerminalContext --> ExplainTerminal
    TerminalContext --> AddTerminalToChat
```

**Editor Context Menu** ([clients/vscode/package.json:286-291]())

All Tabby actions are grouped in a submenu to avoid cluttering the context menu:

```json
{
  "submenu": "tabby.submenu",
  "group": "2_tabby"
}
```

The submenu includes:
- Start Inline Editing (when `tabby.chatEnabled`)
- Explain This (when `editorHasSelection && tabby.chatEnabled`)
- Code Review (when `editorHasSelection && tabby.chatEnabled`)
- Add Selection to Chat (when `editorHasSelection && tabby.chatEnabled`)
- Add File to Chat (when `tabby.chatEnabled`)

**SCM (Source Control) Title** ([clients/vscode/package.json:292-298]())

Adds "Generate Commit Message" button with sparkle icon in navigation group:

```json
{
  "command": "tabby.chat.generateCommitMessage",
  "when": "tabby.chatEnabled",
  "group": "navigation@-1"
}
```

The `@-1` ensures it appears at the beginning of the navigation group.

**Chat View Title** ([clients/vscode/package.json:299-315]())

Adds three buttons to chat view:
1. **New Chat** (`$(add)` icon) - group `navigation@0`
2. **Chat History** (`$(history)` icon) - group `navigation@1`
3. **Open Chat in Editor** - group `0_new`

These are enabled when `view == tabby.chatView` and status is ready.

**Command Palette Visibility** ([clients/vscode/package.json:232-284]())

Commands can be hidden from command palette using when-clauses:

```json
{
  "command": "tabby.chat.edit.stop",
  "when": "false"  // Hidden from command palette
}
```

```json
{
  "command": "tabby.inlineCompletion.trigger",
  "when": "tabby.inlineCompletionTriggerMode === 'manual' && !editorHasSelection && !inlineSuggestionsVisible"
}
```

**Terminal Context Menu** ([clients/vscode/package.json:316-322]())

Adds Tabby submenu to terminal context menu when `tabby.terminalContextEnabled`:
- Explain (selected terminal text)
- Add Selection to Chat

**Sources:** [clients/vscode/package.json:184-323]()

---

## Walkthrough and Getting Started

The extension provides an interactive walkthrough to help users get started with Tabby.

**Walkthrough Definition** ([clients/vscode/package.json:324-380]())

The walkthrough is defined in package.json with 6 steps:

```mermaid
graph LR
    Step1["1. Setup Server<br/>Install and configure<br/>Tabby server"]
    Step2["2. Connect to Server<br/>Enter endpoint and token"]
    Step3["3. Code Completion<br/>Experience inline<br/>completions"]
    Step4["4. Chat<br/>Ask coding questions"]
    Step5["5. Commands<br/>Explore Tabby commands"]
    Step6["6. Keybindings<br/>Customize shortcuts"]
    
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step5
    Step5 --> Step6
```

**Walkthrough Steps:**

| Step | Title | Description | Media |
|------|-------|-------------|-------|
| 1 | Setup Tabby Server | Follow the guide to prepare your Tabby server | `assets/walkthroughs/setupServer.md` |
| 2 | Connect to Server | Connect the Tabby extension to your server | `assets/walkthroughs/connectToServer.md` |
| 3 | Code Completion | Write code more efficiently | `assets/walkthroughs/codeCompletion.md` |
| 4 | Chat | Ask any coding questions | `assets/walkthroughs/chat.md` |
| 5 | Commands | Explore all Tabby Commands | `assets/walkthroughs/commands.md` |
| 6 | Keyboard Shortcuts | Customize keyboard shortcuts | `assets/walkthroughs/keybindings.md` |

Each step includes:
- Markdown content with instructions
- Command links (e.g., `[Connect to Server](command:tabby.connectToServer)`)
- View focus links (e.g., `[Start Chat](command:tabby.chatView.focus)`)

**Opening the Walkthrough:**

Users can access the walkthrough via:
1. Command palette: `Tabby: Quick Start`
2. First-time installation (VSCode auto-shows walkthroughs)
3. Extensions view → Tabby → "Getting Started"

**Command to Open:**

```typescript
"gettingStarted": () => {
  commands.executeCommand("workbench.action.openWalkthrough", "TabbyML.vscode-tabby#gettingStarted");
}
```

**Sources:** [clients/vscode/package.json:324-380](), [clients/vscode/src/commands/index.ts:167-169]()

---

## Extension Packaging and Distribution

**Package Configuration** ([clients/vscode/package.json:1-33]())

| Property | Value |
|----------|-------|
| Name | `vscode-tabby` |
| Publisher | `TabbyML` |
| Display Name | `Tabby` |
| Version | `1.27.0-dev` |
| Min VSCode | `^1.82.0` |
| Main Entry (Node) | `./dist/node/extension.js` |
| Browser Entry | `./dist/browser/extension.js` |
| Icon | `assets/logo.png` |

**Build Scripts** ([clients/vscode/package.json:534-552]())

```json
{
  "build": "tsc -p ./tsconfig.build.json --noEmit && tsup --minify",
  "watch": "tsup --watch",
  "dev:vscode": "pnpm run watch --platform node --env.LAUNCH_ON_SUCCESS 1",
  "dev:browser": "pnpm run watch --platform browser --env.LAUNCH_ON_SUCCESS 1",
  "vscode:package": "vsce package --no-dependencies",
  "vscode:publish": "vsce publish --no-dependencies",
  "ovsx:publish": "ovsx publish --no-dependencies --pat $OVSX_PAT"
}
```

**Activation Events** ([clients/vscode/package.json:30-32]())

The extension activates on `onStartupFinished` to minimize impact on VSCode startup performance:

```json
{
  "activationEvents": ["onStartupFinished"]
}
```

**Dependencies:**

Key runtime dependencies:
- `tabby-agent`: workspace:* (LSP server)
- `tabby-chat-panel`: workspace:* (Chat UI component)
- `tabby-threads`: workspace:* (Chat message protocol)
- `vscode-languageclient`: ^9.0.1 (LSP client library)

**Views and View Containers** ([clients/vscode/package.json:514-532]())

Registers activity bar view container:

```json
{
  "viewsContainers": {
    "activitybar": [{
      "id": "tabbyChatView",
      "title": "Tabby",
      "icon": "assets/chat.svg"
    }]
  },
  "views": {
    "tabbyChatView": [{
      "type": "webview",
      "id": "tabby.chatView",
      "name": "Tabby",
      "visibility": "visible"
    }]
  }
}
```

This creates the Tabby icon in the activity bar with the chat webview.

**Sources:** [clients/vscode/package.json:1-597]()

---

# Page: IntelliJ and Vim Plugins

# IntelliJ and Vim Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/intellij/package.json](clients/intellij/package.json)
- [clients/tabby-agent/CHANGELOG.md](clients/tabby-agent/CHANGELOG.md)
- [clients/tabby-agent/package.json](clients/tabby-agent/package.json)
- [clients/vscode/CHANGELOG.md](clients/vscode/CHANGELOG.md)
- [clients/vscode/package.json](clients/vscode/package.json)

</details>



## Purpose and Scope

This document describes the IntelliJ and Vim plugins for Tabby, which provide AI-powered code completion and chat features in IntelliJ-based IDEs (IntelliJ IDEA, PyCharm, WebStorm, etc.) and Vim/Neovim editors. Both plugins follow a shared architecture pattern by delegating core functionality to the `tabby-agent` Language Server Protocol (LSP) implementation. For details about the shared agent layer, see [Tabby Agent (Language Server)](#6.1). For the VSCode extension architecture, see [VS Code Extension](#6.2).

**Sources:** [Diagram 1](), [Diagram 3](), [clients/intellij/package.json:1-8]()

## Architecture Overview

Both the IntelliJ and Vim plugins utilize a **hub-and-spoke architecture** where `tabby-agent` serves as the central integration point. This design provides several advantages:

- **Unified Feature Set**: All IDE extensions share the same core completion, chat, and context collection logic
- **Consistent Protocol**: LSP standardization enables rapid development of new IDE integrations
- **Simplified Maintenance**: Bug fixes and feature enhancements in `tabby-agent` automatically benefit all clients
- **Reduced Code Duplication**: IDE-specific code focuses only on UI rendering and editor integration

```mermaid
graph TB
    subgraph "IDE Plugins"
        IntelliJ["IntelliJ Plugin<br/>(Kotlin/Java)"]
        Vim["Vim Plugin<br/>(VimScript/Lua)"]
        VSCode["VSCode Extension<br/>(TypeScript)"]
    end
    
    subgraph "Shared Agent Layer"
        Agent["tabby-agent<br/>LSP Server<br/>Node.js Process"]
        LSP["LSP Protocol<br/>textDocument/completion<br/>tabby/chat/*<br/>tabby/status"]
    end
    
    subgraph "Server Communication"
        RestAPI["HTTP REST API<br/>/v1/completions<br/>/v1/chat/completions"]
        GraphQLAPI["GraphQL API<br/>Chat Features"]
        EventsAPI["Events API<br/>/v1/events"]
    end
    
    IntelliJ --> Agent
    Vim --> Agent
    VSCode --> Agent
    
    Agent --> LSP
    Agent --> RestAPI
    Agent --> GraphQLAPI
    Agent --> EventsAPI
```

**Sources:** [Diagram 1](), [Diagram 3](), [clients/tabby-agent/package.json:1-24]()

## IntelliJ Plugin Structure

The IntelliJ plugin is built as a standard IntelliJ Platform plugin, typically implemented in Kotlin or Java. It provides IDE-specific integrations while delegating AI functionality to `tabby-agent`.

### Dependencies and Build System

The IntelliJ plugin declares its dependencies in [clients/intellij/package.json:1-8]():

| Dependency | Purpose |
|------------|---------|
| `tabby-agent` | Core LSP server for completions and chat |
| `tabby-chat-panel` | React-based chat UI component |

### Integration Architecture

```mermaid
sequenceDiagram
    participant IDE as IntelliJ IDE
    participant Plugin as IntelliJ Plugin
    participant Agent as tabby-agent Process
    participant Server as Tabby Server
    
    IDE->>Plugin: Start Plugin
    Plugin->>Agent: Spawn Node.js Process<br/>Start LSP Server
    Agent->>Server: Connect to Endpoint
    Server-->>Agent: Server Configuration
    Agent-->>Plugin: LSP Initialize Response
    
    IDE->>Plugin: User Types Code
    Plugin->>Agent: textDocument/didChange
    Plugin->>Agent: textDocument/completion
    Agent->>Server: POST /v1/completions
    Server-->>Agent: Completion Response
    Agent-->>Plugin: LSP Completion Items
    Plugin->>IDE: Display Inline Suggestion
    
    IDE->>Plugin: User Opens Chat
    Plugin->>Agent: tabby/chat/generate
    Agent->>Server: GraphQL Mutation
    Server-->>Agent: Streaming Response
    Agent-->>Plugin: Partial Results
    Plugin->>IDE: Update Chat UI
```

**Sources:** [Diagram 3](), [clients/intellij/package.json:1-8](), [clients/tabby-agent/package.json:1-24]()

### Chat Panel Integration

The IntelliJ plugin embeds the `tabby-chat-panel` React component, which provides the same chat interface used in the VSCode extension and web UI. This is typically rendered in a JCEFPanel (Java Chromium Embedded Framework) or similar browser component within the IDE.

**Chat Panel Communication Flow:**

```mermaid
graph LR
    ChatPanel["tabby-chat-panel<br/>React Component"]
    IFrame["iframe Context<br/>tabby-threads"]
    PluginHost["IntelliJ Plugin<br/>JCEF Browser"]
    Agent["tabby-agent<br/>LSP Server"]
    
    ChatPanel --> IFrame
    IFrame --> PluginHost
    PluginHost --> Agent
    
    Agent --> PluginHost
    PluginHost --> IFrame
    IFrame --> ChatPanel
```

**Sources:** [Diagram 3](), [clients/intellij/package.json:4-6]()

### Feature Support

The IntelliJ plugin supports the following features through `tabby-agent`:

| Feature | LSP Method | Description |
|---------|-----------|-------------|
| **Code Completion** | `textDocument/completion` | Inline code suggestions with RAG-based context |
| **Chat** | `tabby/chat/generate` | Conversational AI with code context |
| **Context Collection** | `tabby/textDocument/didChange` | Sync editor content for completions |
| **Status Monitoring** | `tabby/status` | Server connectivity and health |
| **Configuration** | `tabby/config` | Load server-side settings |

**Sources:** [clients/tabby-agent/CHANGELOG.md:11-12](), [clients/tabby-agent/package.json:14]()

## Vim Plugin Structure

The Vim plugin provides Tabby integration for Vim and Neovim editors. It is typically implemented in VimScript or Lua (for Neovim) and follows the same agent-based architecture.

### Plugin Architecture

```mermaid
graph TB
    subgraph "Vim Editor"
        VimUI["Vim UI<br/>Insert Mode Completion"]
        VimBuffer["Buffer Management<br/>TextChanged Events"]
        VimCommands["Ex Commands<br/>:TabbyChat, :TabbyConnect"]
    end
    
    subgraph "Plugin Layer"
        LSPClient["LSP Client<br/>(vim-lsp or nvim-lspconfig)"]
        JobControl["Job Control<br/>Spawn tabby-agent"]
    end
    
    subgraph "Agent Process"
        Agent["tabby-agent<br/>stdin/stdout<br/>JSON-RPC 2.0"]
    end
    
    VimUI --> LSPClient
    VimBuffer --> LSPClient
    VimCommands --> LSPClient
    
    LSPClient --> JobControl
    JobControl --> Agent
    
    Agent --> JobControl
    JobControl --> LSPClient
    
    LSPClient --> VimUI
```

**Sources:** [Diagram 1](), [Diagram 3]()

### LSP Client Integration

Vim plugins typically integrate with `tabby-agent` using one of these LSP client frameworks:

**For Vim:**
- **vim-lsp**: A popular LSP client implementation for Vim
- Configuration involves registering `tabby-agent` as a language server

**For Neovim:**
- **nvim-lspconfig**: Built-in LSP client configuration
- Native Lua API for LSP communication

### Process Management

The Vim plugin spawns `tabby-agent` as a child process and communicates via JSON-RPC 2.0 over stdin/stdout:

```mermaid
sequenceDiagram
    participant Vim as Vim Editor
    participant Plugin as Vim Plugin
    participant Process as tabby-agent Process
    
    Vim->>Plugin: Plugin Load
    Plugin->>Process: Start Process<br/>node tabby-agent --stdio
    Process->>Plugin: {"jsonrpc":"2.0","method":"initialize"}
    Plugin->>Process: Initialize Request
    Process-->>Plugin: Initialize Response
    
    Vim->>Plugin: User Types
    Plugin->>Process: textDocument/didChange
    Plugin->>Process: textDocument/completion
    Process-->>Plugin: Completion Response
    Plugin->>Vim: Show Completion Popup
```

**Sources:** [clients/tabby-agent/package.json:22-24](), [clients/tabby-agent/CHANGELOG.md:23]()

### Feature Support

The Vim plugin provides a subset of features compared to IntelliJ and VSCode, focusing on core completion and chat:

| Feature | Status | Implementation |
|---------|--------|----------------|
| **Inline Completion** | ✓ Supported | Insert mode completion popup |
| **Manual Trigger** | ✓ Supported | Keybinding (e.g., `<C-\>`) |
| **Chat** | ✓ Supported | Floating window or buffer |
| **Status Bar** | ✓ Supported | Custom status line integration |
| **Code Lens** | ⚠ Limited | Depends on LSP client capabilities |
| **Inline Editing** | ⚠ Limited | Requires extended UI support |

**Sources:** [Diagram 3](), [clients/tabby-agent/CHANGELOG.md:1-100]()

## Tabby Agent Integration Details

### LSP Protocol Extension

`tabby-agent` extends the standard LSP protocol with Tabby-specific methods:

| Method | Direction | Purpose |
|--------|-----------|---------|
| `tabby/status` | Server → Client | Report connection status and issues |
| `tabby/config` | Client → Server | Query configuration settings |
| `tabby/chat/generate` | Client → Server | Start chat conversation |
| `tabby/chat/generateCommitMessage` | Client → Server | Generate git commit message |
| `tabby/editorOptions` | Client → Server | Sync editor preferences |

**Sources:** [clients/tabby-agent/CHANGELOG.md:11-12]()

### Agent Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Disconnected
    Disconnected --> Connecting: Plugin Spawns Process
    Connecting --> Initializing: Process Started
    Initializing --> Ready: LSP Initialize Complete
    Ready --> Disconnected: Connection Lost
    Ready --> Ready: Handle Requests
    Disconnected --> [*]: Plugin Shutdown
```

**Sources:** [clients/tabby-agent/CHANGELOG.md:1-100]()

### Configuration Management

Both plugins load configuration from:

1. **Agent Config File**: `~/.tabby-client/agent/config.toml`
2. **Server Config**: Downloaded from Tabby server on connection
3. **IDE Settings**: Plugin-specific preferences

Configuration precedence (highest to lowest):
- IDE-specific settings (IntelliJ plugin settings, Vim plugin variables)
- Agent config file
- Server-provided configuration
- Default values

**Sources:** [clients/tabby-agent/CHANGELOG.md:64-65](), [clients/vscode/package.json:391]()

## Context Collection and Completion Flow

Both plugins leverage `tabby-agent`'s context collection system to enhance completion quality:

```mermaid
graph TB
    subgraph "Editor State"
        Buffer["Current Buffer<br/>Prefix/Suffix"]
        Visible["Visible Editors<br/>Recently Viewed"]
        Git["Git Repository<br/>Metadata"]
        Symbols["Declarations<br/>Functions/Classes"]
    end
    
    subgraph "Agent Context Providers"
        FileContext["File Context Provider"]
        GitContext["Git Context Provider"]
        RecentContext["Recent Edits Provider"]
        DeclarationContext["Declaration Provider"]
    end
    
    subgraph "Completion Request"
        Prompt["Prompt Builder<br/>Combine Context"]
        Server["POST /v1/completions<br/>with segments"]
    end
    
    Buffer --> FileContext
    Visible --> RecentContext
    Git --> GitContext
    Symbols --> DeclarationContext
    
    FileContext --> Prompt
    GitContext --> Prompt
    RecentContext --> Prompt
    DeclarationContext --> Prompt
    
    Prompt --> Server
```

**Sources:** [clients/tabby-agent/CHANGELOG.md:48-53](), [clients/vscode/CHANGELOG.md:258-262]()

### Context Synchronization

The agent requires periodic synchronization of editor state:

**For IntelliJ:**
- Document change events trigger `textDocument/didChange`
- Visible editor ranges sync via custom protocol method
- Symbol information extracted from IDE's PSI (Program Structure Interface)

**For Vim:**
- Buffer modification triggers `BufModifiedSet` autocommand
- Visible windows tracked via `WinEnter`/`WinLeave` events
- Symbol information from LSP semantic tokens or ctags

**Sources:** [clients/tabby-agent/CHANGELOG.md:12]()

## Feature Comparison Matrix

| Feature | IntelliJ | Vim | VSCode (Reference) |
|---------|----------|-----|-------------------|
| **Inline Completion** | ✓ | ✓ | ✓ |
| **Manual/Auto Trigger** | ✓ | ✓ | ✓ |
| **Chat Panel** | ✓ | ⚠ Basic | ✓ |
| **Chat History** | ✓ | ✗ | ✓ |
| **Code Lens Actions** | ⚠ Limited | ✗ | ✓ |
| **Inline Editing** | ⚠ Experimental | ✗ | ✓ |
| **Status Bar** | ✓ | ✓ | ✓ |
| **Telemetry Opt-out** | ✓ | ✓ | ✓ |
| **Server Config Sync** | ✓ | ✓ | ✓ |
| **Multi-choice Completion** | ✓ | ✗ | ✓ |
| **Commit Message Gen** | ✓ | ✗ | ✓ |
| **Context Providers** | Git, File, Symbols | Git, File | Git, File, Symbols, Recent |

**Sources:** [clients/tabby-agent/CHANGELOG.md:1-100](), [clients/vscode/CHANGELOG.md:1-440](), [clients/vscode/package.json:36-183]()

## Installation and Configuration

### IntelliJ Plugin Installation

1. Install from JetBrains Marketplace or manual `.jar` file
2. Plugin automatically downloads/bundles `tabby-agent` Node.js binary
3. Configure server endpoint in **Settings → Tools → Tabby**
4. Optional: Set authentication token for enterprise servers

### Vim Plugin Installation

**Using vim-plug:**
```vim
Plug 'TabbyML/vim-tabby'
```

**Using packer.nvim:**
```lua
use 'TabbyML/vim-tabby'
```

**Configuration:**
- Set server endpoint in plugin configuration
- Map keybindings for manual trigger
- Configure agent path if not in system PATH

**Sources:** [clients/tabby-agent/package.json:22-24]()

## Troubleshooting

### Common Issues

**Agent Process Not Starting:**
- Verify Node.js ≥18 is installed and in PATH
- Check plugin logs for process spawn errors
- Ensure `tabby-agent` binary has execute permissions

**Completions Not Appearing:**
- Verify connection to Tabby server (check status method)
- Review agent logs at `~/.tabby-client/agent/logs/`
- Check if language is in disabled list

**Chat Panel Not Loading:**
- IntelliJ: Verify JCEF is enabled in IDE
- Vim: Ensure floating window support (Neovim ≥0.4)
- Check GraphQL API connectivity

**Sources:** [clients/tabby-agent/CHANGELOG.md:64-65](), [clients/vscode/CHANGELOG.md:404-406]()

## Development and Extension

### Adding Support for New IDEs

To create a plugin for a new IDE using `tabby-agent`:

1. **Implement LSP Client**: Use IDE's built-in LSP support or integrate an LSP client library
2. **Spawn Agent Process**: Start `tabby-agent --stdio` as a child process
3. **Handle LSP Protocol**: Implement required LSP methods (`initialize`, `textDocument/completion`)
4. **Extend Custom Methods**: Implement Tabby-specific methods (`tabby/status`, `tabby/chat/*`)
5. **Build UI Components**: Create IDE-native UI for status, chat, and settings

**Minimal Implementation:**
- Process management (spawn, restart, shutdown)
- LSP initialization and completion requests
- Status display and error handling
- Configuration management

**Sources:** [clients/tabby-agent/package.json:1-24](), [clients/tabby-agent/CHANGELOG.md:99-100]()

### Agent Protocol Documentation

The `tabby-agent` package exports TypeScript types for all protocol methods:

```typescript
// Available from: tabby-agent/dist/protocol.d.ts
import { TabbyAgent } from 'tabby-agent';
```

**Key Types:**
- `CompletionRequest`: Parameters for code completion
- `CompletionResponse`: Completion results with choices
- `StatusInfo`: Server connection and health information
- `ServerConfig`: Configuration loaded from server

**Sources:** [clients/tabby-agent/package.json:25-26]()

---

# Page: Development and Deployment

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/autofix-rust.yml](.github/workflows/autofix-rust.yml)
- [.github/workflows/bloat.yml](.github/workflows/bloat.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/test-rust.yml](.github/workflows/test-rust.yml)
- [ci/package-from-upstream.sh](ci/package-from-upstream.sh)
- [ci/prepare_build_environment.sh](ci/prepare_build_environment.sh)

</details>



This document provides an overview of Tabby's development workflows, CI/CD pipelines, and deployment options. It covers local development setup, the continuous integration testing and build processes, and high-level deployment strategies.

For detailed information about the binary build and release process across multiple platforms, see [Build and Release Pipeline](#7.1). For Docker-specific deployment configurations and container builds, see [Docker Deployment](#7.2). For documentation website management, see [Documentation Website](#7.3).

## Development Workflow

Tabby uses a Rust workspace structure with support for multiple build configurations targeting CPU, CUDA, ROCm, and Vulkan backends. Development requires the Rust toolchain (version 1.82.0), system dependencies, and optional GPU toolkits for accelerated builds.

### Local Development Setup

**Development Environment Setup**

```mermaid
graph TB
    subgraph "Repository Setup"
        Clone["git clone --recurse-submodules<br/>github.com/TabbyML/tabby"]
        Submodules["llama.cpp submodule<br/>crates/llama-cpp-server/llama.cpp"]
    end
    
    subgraph "System Dependencies"
        PrepareScript["ci/prepare_build_environment.sh"]
        Linux["apt-get install protobuf-compiler<br/>libopenblas-dev sqlite3 graphviz<br/>libcurl4-openssl-dev"]
        MacOS["brew install protobuf"]
        Mailpit["mailpit for email testing"]
    end
    
    subgraph "Rust Environment"
        RustToolchain["rustup toolchain install 1.82.0"]
        Components["clippy, rustfmt components"]
        Sccache["sccache for build caching"]
    end
    
    subgraph "Build and Test"
        CargoBuild["cargo build --release<br/>--package tabby"]
        CargoTest["cargo test --bin tabby --lib"]
        CargoDoc["cargo test --doc"]
    end
    
    Clone --> Submodules
    Submodules --> PrepareScript
    PrepareScript --> Linux
    PrepareScript --> MacOS
    PrepareScript --> Mailpit
    
    Linux --> RustToolchain
    MacOS --> RustToolchain
    RustToolchain --> Components
    Components --> Sccache
    
    Sccache --> CargoBuild
    CargoBuild --> CargoTest
    CargoTest --> CargoDoc
```

**Sources:** [ci/prepare_build_environment.sh:1-46](), [.github/workflows/test-rust.yml:30-76](), [.github/workflows/release.yml:24]()

The `ci/prepare_build_environment.sh` script handles platform-specific dependency installation. On Linux with `apt-get`, it installs protobuf-compiler, libopenblas-dev, sqlite3, graphviz, and libcurl4-openssl-dev. On macOS, it uses Homebrew to install protobuf. Both platforms install mailpit for email testing during development.

### Build Configurations and Features

**Tabby Build Matrix**

```mermaid
graph LR
    subgraph "Cargo Workspace"
        TabbyPackage["tabby package<br/>crates/tabby"]
        LlamaCppServer["llama-cpp-server package<br/>crates/llama-cpp-server"]
    end
    
    subgraph "Build Features"
        DefaultFeatures["default features<br/>includes ee edition"]
        NoDef["--no-default-features"]
        ProdFeature["prod feature<br/>production optimizations"]
        StaticSSL["static-ssl feature<br/>static OpenSSL linking"]
        CudaFeature["cuda feature<br/>NVIDIA acceleration"]
        RocmFeature["rocm feature<br/>AMD acceleration"]
        VulkanFeature["vulkan feature<br/>cross-platform GPU"]
        BinaryFeature["binary feature<br/>llama-server standalone"]
    end
    
    subgraph "Build Outputs"
        TabbyBin["target/release/tabby"]
        LlamaServerBin["target/release/llama-server"]
    end
    
    TabbyPackage --> NoDef
    TabbyPackage --> DefaultFeatures
    NoDef --> ProdFeature
    NoDef --> StaticSSL
    DefaultFeatures --> ProdFeature
    
    LlamaCppServer --> BinaryFeature
    BinaryFeature --> CudaFeature
    BinaryFeature --> RocmFeature
    BinaryFeature --> VulkanFeature
    
    TabbyPackage --> TabbyBin
    LlamaCppServer --> LlamaServerBin
```

**Sources:** [.github/workflows/release.yml:138-148](), [.github/workflows/release.yml:40-50]()

| Build Configuration | Features | Purpose |
|---------------------|----------|---------|
| Community Edition | `--no-default-features --features prod` | Tabby without enterprise features |
| Enterprise Edition | `--features prod` | Full Tabby with GraphQL, auth, thread management |
| Static Linux | `--no-default-features --features static-ssl,prod` | Linux binary with static OpenSSL |
| llama-server CPU | `--features binary` | Standalone inference server |
| llama-server CUDA | `--features binary,cuda` | CUDA-accelerated inference |

**Sources:** [.github/workflows/release.yml:138-148](), [.github/workflows/release.yml:40-50]()

## CI/CD Pipeline Overview

Tabby's CI/CD pipeline uses GitHub Actions with five main workflows: testing (`test-rust.yml`), code quality (`autofix-rust.yml`), binary size monitoring (`bloat.yml`), release builds (`release.yml`), and Docker images (`docker.yml`). The workflows run on pull requests, main branch commits, and version tag pushes.

### GitHub Actions Workflows

**CI/CD Workflow Architecture**

```mermaid
graph TB
    subgraph "Trigger Events"
        PR["Pull Request to main"]
        MainPush["Push to main"]
        TagPush["Push tag v* or nightly"]
        Schedule["Scheduled cron"]
    end
    
    subgraph "Quality Gates"
        TestRust["test-rust.yml<br/>cargo test --bin tabby --lib<br/>cargo test --doc"]
        Autofix["autofix-rust.yml<br/>cargo fmt<br/>cargo clippy<br/>cargo machete"]
        Bloat["bloat.yml<br/>cargo-bloat-action<br/>binary size analysis"]
    end
    
    subgraph "Build and Release"
        ReleaseYml["release.yml<br/>release-llama-server-binary<br/>release-binary<br/>package-from-upstream"]
        DockerYml["docker.yml<br/>docker-build job<br/>CUDA and ROCm variants"]
    end
    
    subgraph "Build Caching"
        Sccache["sccache-action<br/>SCCACHE_GHA_ENABLED=true"]
        CargoCache["actions/cache<br/>~/.cargo/registry<br/>~/.cargo/git"]
    end
    
    subgraph "Artifacts"
        Binaries["Release binaries<br/>tabby_*<br/>llama-server_*"]
        Packages["Distribution packages<br/>.zip, .tar.gz"]
        DockerImages["Docker images<br/>tabbyml/tabby"]
    end
    
    PR --> TestRust
    PR --> Autofix
    PR --> Bloat
    
    MainPush --> Bloat
    
    TagPush --> ReleaseYml
    TagPush --> DockerYml
    Schedule --> DockerYml
    
    TestRust --> Sccache
    Autofix --> Sccache
    ReleaseYml --> Sccache
    
    Sccache --> CargoCache
    
    ReleaseYml --> Binaries
    Binaries --> Packages
    DockerYml --> DockerImages
```

**Sources:** [.github/workflows/test-rust.yml:1-124](), [.github/workflows/autofix-rust.yml:1-70](), [.github/workflows/bloat.yml:1-65](), [.github/workflows/release.yml:1-336]()

### Test and Quality Workflows

**test-rust.yml Workflow**

The test workflow runs on pull requests affecting Rust code paths. It executes three test suites:

1. **Doc tests**: `cargo test --doc` validates code examples in documentation
2. **Community build tests**: `cargo test --bin tabby --no-default-features` ensures the non-enterprise build compiles
3. **Full unit tests**: `cargo test --bin tabby --lib` runs all unit tests

The workflow also generates code coverage using `cargo-llvm-cov` and uploads to Codecov.

**Sources:** [.github/workflows/test-rust.yml:68-76](), [.github/workflows/test-rust.yml:113-116]()

**autofix-rust.yml Workflow**

The autofix workflow automatically formats and lints code on pull requests using the nightly Rust toolchain:

1. `make fix`: Runs `cargo fmt` and applies formatting fixes
2. `make update-graphql-schema`: Updates GraphQL schema definitions
3. `cargo clippy`: Runs linter checks
4. `cargo machete`: Detects unused dependencies

Changes are automatically committed back to the pull request via `autofix-ci/action`.

**Sources:** [.github/workflows/autofix-rust.yml:38-41](), [.github/workflows/autofix-rust.yml:65-69]()

**bloat.yml Workflow**

The bloat workflow monitors binary size growth using `cargo-bloat-action`. It analyzes the compiled `tabby` binary and comments on pull requests with size comparison data, helping prevent unintentional binary bloat.

**Sources:** [.github/workflows/bloat.yml:61-65]()

### Release Build Pipeline

**Multi-Platform Build Matrix**

```mermaid
graph TB
    subgraph "Release Workflow Jobs"
        LlamaJob["release-llama-server-binary<br/>Builds llama-server"]
        TabbyJob["release-binary<br/>Builds tabby"]
        PackageJob["package-from-upstream<br/>Creates distribution bundles"]
        PreReleaseJob["pre-release<br/>Publishes to GitHub"]
    end
    
    subgraph "Build Matrix - llama-server"
        MacLlama["aarch64-apple-darwin<br/>--features binary"]
        LinuxLlama["x86_64-manylinux_2_28<br/>--features binary"]
        CudaLlama["x86_64-manylinux_2_28-cuda123<br/>--features binary,cuda"]
    end
    
    subgraph "Build Matrix - tabby"
        MacTabby["aarch64-apple-darwin<br/>--no-default-features --features prod"]
        LinuxTabby["x86_64-manylinux_2_28<br/>--no-default-features --features static-ssl,prod"]
        WindowsTabby["x86_64-windows-msvc<br/>--no-default-features --features prod"]
    end
    
    subgraph "Package from Upstream"
        WindowsCPU["win-cpu-x64"]
        WindowsCUDA["win-cuda-12.4-x64"]
        WindowsVulkan["win-vulkan-x64"]
        LinuxVulkan["ubuntu-vulkan-x64"]
    end
    
    LlamaJob --> MacLlama
    LlamaJob --> LinuxLlama
    LlamaJob --> CudaLlama
    
    TabbyJob --> MacTabby
    TabbyJob --> LinuxTabby
    TabbyJob --> WindowsTabby
    
    PackageJob --> WindowsCPU
    PackageJob --> WindowsCUDA
    PackageJob --> WindowsVulkan
    PackageJob --> LinuxVulkan
    
    MacLlama --> PreReleaseJob
    LinuxLlama --> PreReleaseJob
    CudaLlama --> PreReleaseJob
    MacTabby --> PreReleaseJob
    LinuxTabby --> PreReleaseJob
    WindowsTabby --> PreReleaseJob
    
    WindowsCPU --> PreReleaseJob
    WindowsCUDA --> PreReleaseJob
    WindowsVulkan --> PreReleaseJob
    LinuxVulkan --> PreReleaseJob
```

**Sources:** [.github/workflows/release.yml:27-124](), [.github/workflows/release.yml:125-214](), [.github/workflows/release.yml:215-254]()

The release workflow consists of three parallel jobs that build binaries, followed by packaging and publishing:

1. **release-llama-server-binary**: Compiles `llama-server` for three platforms using build containers
   - macOS ARM64: Native build on `macos-latest`
   - Linux x64 CPU: Built in `quay.io/pypa/manylinux_2_28_x86_64` container
   - Linux x64 CUDA 12.3: Built in CUDA-enabled manylinux container

2. **release-binary**: Compiles `tabby` for three platforms
   - macOS ARM64: Production build without default features
   - Linux x64: Static SSL build for maximum compatibility
   - Windows x64: MSVC toolchain build

3. **package-from-upstream**: Downloads official llama.cpp releases for Vulkan variants
   - Uses `ci/package-from-upstream.sh` to fetch binaries from ggml-org/llama.cpp releases
   - Combines with built `tabby` binary to create complete packages

**Sources:** [.github/workflows/release.yml:32-50](), [.github/workflows/release.yml:134-148](), [ci/package-from-upstream.sh:1-54]()

### Build Environment and Caching

All CI jobs use build acceleration techniques:

| Caching Mechanism | Purpose | Configuration |
|-------------------|---------|---------------|
| `sccache` | Compiler output caching | `SCCACHE_GHA_ENABLED=true`, `RUSTC_WRAPPER=sccache` |
| Cargo registry cache | Dependency caching | `~/.cargo/registry`, `~/.cargo/git` with hash-based keys |
| Docker layer cache | Container build caching | BuildKit cache mounts in Dockerfiles |

**Sources:** [.github/workflows/release.yml:52-56](), [.github/workflows/release.yml:82-95]()

The `CARGO_INCREMENTAL=0` environment variable disables incremental compilation to ensure reproducible builds and optimize for CI caching strategies.

**Sources:** [.github/workflows/release.yml:55]()

## Deployment Options

Tabby can be deployed using pre-built binaries, Docker containers, or source builds. The official distribution provides binaries for macOS ARM64, Linux x64 (CPU/CUDA/Vulkan), and Windows x64 (CPU/CUDA/Vulkan). Docker images are available with CUDA and ROCm GPU acceleration.

### Binary Distribution Structure

**Release Artifact Bundling**

```mermaid
graph TB
    subgraph "Build Artifacts"
        TabbyBinaries["tabby_* artifacts<br/>from release-binary job"]
        LlamaBinaries["llama-server_* artifacts<br/>from release-llama-server-binary job"]
        UpstreamPackages["Upstream llama.cpp packages<br/>from package-from-upstream job"]
    end
    
    subgraph "Bundle Creation Logic"
        MatchPlatforms["Match platform suffixes:<br/>llamav contains tabbyv"]
        CreateRelease["release_dir = tabby_$llamav<br/>Copy both binaries"]
        Archive["Windows: .zip<br/>macOS/Linux: .tar.gz"]
    end
    
    subgraph "Distribution Packages"
        MacPackage["tabby_aarch64-apple-darwin.tar.gz<br/>tabby + llama-server"]
        LinuxCPU["tabby_x86_64-manylinux_2_28.tar.gz<br/>tabby + llama-server"]
        LinuxCUDA["tabby_x86_64-manylinux_2_28-cuda123.tar.gz<br/>tabby + llama-server"]
        WindowsCPU["tabby_x86_64-windows-msvc-cpu.zip<br/>tabby.exe + llama-server.exe + DLLs"]
        WindowsCUDA["tabby_x86_64-windows-msvc-cuda124.zip<br/>tabby.exe + llama-server.exe + CUDA DLLs"]
        WindowsVulkan["tabby_x86_64-windows-msvc-vulkan.zip<br/>tabby.exe + llama-server.exe + Vulkan DLLs"]
        LinuxVulkan["tabby_x86_64-manylinux_2_28-vulkan.tar.gz<br/>tabby + llama-server + .so files"]
    end
    
    TabbyBinaries --> MatchPlatforms
    LlamaBinaries --> MatchPlatforms
    UpstreamPackages --> MatchPlatforms
    
    MatchPlatforms --> CreateRelease
    CreateRelease --> Archive
    
    Archive --> MacPackage
    Archive --> LinuxCPU
    Archive --> LinuxCUDA
    Archive --> WindowsCPU
    Archive --> WindowsCUDA
    Archive --> WindowsVulkan
    Archive --> LinuxVulkan
```

**Sources:** [.github/workflows/release.yml:268-322](), [ci/package-from-upstream.sh:17-53]()

The pre-release job combines `tabby` and `llama-server` binaries by matching platform suffixes. For example, `llama-server_x86_64-manylinux_2_28-cuda123` is bundled with `tabby_x86_64-manylinux_2_28` to create `tabby_x86_64-manylinux_2_28-cuda123.tar.gz`. Windows packages use `.zip` format, while macOS and Linux use `.tar.gz`. Executables are made executable with `chmod +x` before archiving.

**Sources:** [.github/workflows/release.yml:295-320]()

The `package-from-upstream` job uses `ci/package-from-upstream.sh` to download official llama.cpp release binaries for Vulkan variants. The script:

1. Fetches the latest llama.cpp release tag from the submodule
2. Downloads the appropriate platform package (e.g., `llama-b4315-bin-win-vulkan-x64.zip`)
3. Extracts and combines with the built `tabby` binary
4. Creates the final distribution package

**Sources:** [ci/package-from-upstream.sh:10-53]()

### Docker Container Deployment

Docker deployment is covered in detail in [Docker Deployment](#7.2). The workflow builds multi-stage images with GPU acceleration:

- **CUDA images**: Built from `docker/Dockerfile.cuda` with NVIDIA CUDA 12.4.1 runtime
- **ROCm images**: Built from `docker/Dockerfile.rocm` with AMD ROCm 5.7.1 runtime
- Published to both `ghcr.io/tabbyml/tabby` and `docker.io/tabbyml/tabby`

**Quick Start Docker Command:**

```bash
docker run -it \
  --gpus all -p 8080:8080 -v $HOME/.tabby:/data \
  tabbyml/tabby \
  serve --model StarCoder-1B --device cuda
```

This command starts Tabby with GPU acceleration, exposes port 8080 for the web UI and API, and mounts `$HOME/.tabby` as the data directory (`TABBY_ROOT=/data` inside the container).

See [Docker Deployment](#7.2) for detailed container configuration, multi-stage build architecture, and orchestration examples.

## Deployment Configuration

Tabby supports multiple deployment scenarios from local development to production container orchestration. The deployment configuration focuses on GPU acceleration, data persistence, and scalability.

### Container Runtime Environment

```mermaid
graph LR
    subgraph "Container Environment"
        TabbyBinary["tabby binary<br/>/opt/tabby/bin/tabby"]
        LlamaServer["llama-server<br/>/opt/tabby/bin/llama-server"]
        DataMount["Data Volume<br/>/data -> TABBY_ROOT"]
    end
    
    subgraph "GPU Acceleration"
        CudaLibs["CUDA Libraries<br/>LD_LIBRARY_PATH"]
        NvidiaMl["libnvidia-ml.so<br/>GPU stats"]
        RocmLibs["ROCm Libraries<br/>rocblas, hipblas"]
    end
    
    subgraph "External Tools"
        GitClient["Git client<br/>repository cloning"]
        Katana["katana 1.1.2<br/>web crawler"]
        SshClient["SSH client<br/>private repos"]
    end
    
    subgraph "Network Ports"
        WebUI["Port 8080<br/>Web interface"]
        API["Port 8080<br/>REST API"]
    end
    
    TabbyBinary --> DataMount
    LlamaServer --> CudaLibs
    LlamaServer --> RocmLibs
    
    TabbyBinary --> GitClient
    TabbyBinary --> Katana
    GitClient --> SshClient
    
    TabbyBinary --> WebUI
    TabbyBinary --> API
```

**Sources:** [docker/Dockerfile.cuda:63-91](), [docker/Dockerfile.rocm:48-78]()

### Quick Start Deployment

The standard Docker deployment command provides GPU acceleration, data persistence, and both completion and chat model serving:

```bash
docker run -it \
  --gpus all -p 8080:8080 -v $HOME/.tabby:/data \
  tabbyml/tabby \
  serve --model StarCoder-1B --device cuda --chat-model Qwen2-1.5B-Instruct
```

**Sources:** [README.md:87-92]()

This deployment configuration demonstrates the key deployment parameters:
- `--gpus all`: GPU access for CUDA/ROCm acceleration
- `-p 8080:8080`: Web UI and API port mapping  
- `-v $HOME/.tabby:/data`: Persistent data storage
- `serve`: Tabby server command
- `--model StarCoder-1B`: Code completion model
- `--device cuda`: GPU device selection
- `--chat-model Qwen2-1.5B-Instruct`: Chat functionality model

**Sources:** [README.md:87-92]()

---

# Page: Build and Release Pipeline

# Build and Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/autofix-rust.yml](.github/workflows/autofix-rust.yml)
- [.github/workflows/bloat.yml](.github/workflows/bloat.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/test-rust.yml](.github/workflows/test-rust.yml)
- [ci/package-from-upstream.sh](ci/package-from-upstream.sh)
- [ci/prepare_build_environment.sh](ci/prepare_build_environment.sh)

</details>



This document describes the build and release pipeline system for Tabby, which handles cross-platform compilation, packaging, and distribution of Tabby binaries. The pipeline builds both the main `tabby` server binary and the `llama-server` inference engine for multiple platforms and configurations, then packages them into distribution bundles.

For information about Docker deployment configurations, see [Docker Deployment](#7.3). For details about the development documentation website, see [Documentation Website](#7.2).

## Pipeline Overview

The build and release pipeline consists of multiple GitHub Actions workflows that handle different aspects of the build process:

```mermaid
flowchart TB
    subgraph "Trigger Events"
        TagPush["Tag Push<br/>(v*, nightly)"]
        PRCreate["Pull Request<br/>(main branch)"]
        MainPush["Push to main"]
    end
    
    subgraph "Quality Gates"
        TestRust["test-rust.yml<br/>Unit Tests & Coverage"]
        AutoFix["autofix-rust.yml<br/>Code Formatting"]
        Bloat["bloat.yml<br/>Binary Size Analysis"]
    end
    
    subgraph "Build Workflows"
        Release["release.yml<br/>Main Release Pipeline"]
        LlamaBuild["release-llama-server-binary<br/>Build llama-server"]
        TabbyBuild["release-binary<br/>Build tabby binary"]
        Package["package-from-upstream<br/>Package with llama.cpp"]
    end
    
    subgraph "Artifacts"
        Binaries["Platform Binaries<br/>tabby_*, llama-server_*"]
        Bundles["Distribution Bundles<br/>.zip, .tar.gz"]
        PreRelease["GitHub Pre-release<br/>Assets"]
    end
    
    TagPush --> Release
    PRCreate --> TestRust
    PRCreate --> AutoFix
    MainPush --> Bloat
    
    Release --> LlamaBuild
    Release --> TabbyBuild
    Release --> Package
    
    LlamaBuild --> Binaries
    TabbyBuild --> Binaries
    Package --> Bundles
    
    Binaries --> PreRelease
    Bundles --> PreRelease
```

Sources: [.github/workflows/release.yml:1-336](), [.github/workflows/test-rust.yml:1-124](), [.github/workflows/autofix-rust.yml:1-70](), [.github/workflows/bloat.yml:1-65]()

## Build Matrix and Targets

The pipeline builds binaries for multiple platform and configuration combinations:

| Binary | Platform | Target | Container | Features |
|--------|----------|--------|-----------|----------|
| `tabby` | macOS | `aarch64-apple-darwin` | - | `prod` |
| `tabby` | Linux | `x86_64-unknown-linux-gnu` | `manylinux_2_28_x86_64` | `static-ssl,prod` |
| `tabby` | Windows | `x86_64-pc-windows-msvc` | - | `prod` |
| `llama-server` | macOS | `aarch64-apple-darwin` | - | `binary` |
| `llama-server` | Linux | `x86_64-unknown-linux-gnu` | `manylinux_2_28_x86_64` | `binary` |
| `llama-server` | Linux + CUDA | `x86_64-unknown-linux-gnu` | `manylinux_2_28_x86_64_cuda_12.3` | `binary,cuda` |

```mermaid
graph TB
    subgraph "Build Jobs"
        ReleaseJob["release-binary Job"]
        LlamaJob["release-llama-server-binary Job"]
    end
    
    subgraph "Tabby Binary Variants"
        TabbymacOS["tabby_aarch64-apple-darwin"]
        TabbyLinux["tabby_x86_64-manylinux_2_28"]  
        TabbyWindows["tabby_x86_64-windows-msvc.exe"]
    end
    
    subgraph "Llama Server Variants"
        LlamaMacOS["llama-server_aarch64-apple-darwin"]
        LlamaLinux["llama-server_x86_64-manylinux_2_28"]
        LlamaCUDA["llama-server_x86_64-manylinux_2_28-cuda123"]
    end
    
    ReleaseJob --> TabbymacOS
    ReleaseJob --> TabbyLinux
    ReleaseJob --> TabbyWindows
    
    LlamaJob --> LlamaMacOS
    LlamaJob --> LlamaLinux
    LlamaJob --> LlamaCUDA
```

Sources: [.github/workflows/release.yml:125-149](), [.github/workflows/release.yml:27-51]()

## Build Environment Setup

Each build job requires specific environment preparation handled by platform-specific scripts:

```mermaid
sequenceDiagram
    participant CI as "GitHub Actions Runner"
    participant Env as "prepare_build_environment.sh"
    participant Rust as "Rust Toolchain"
    participant Cache as "sccache & Cargo Cache"
    participant Build as "cargo build"
    
    CI->>Env: "Execute environment setup"
    
    alt macOS
        Env->>Env: "brew install protobuf"
        Env->>Env: "install mailpit"
    else Linux (apt-get)
        Env->>Env: "apt-get install protobuf-compiler<br/>libopenblas-dev sqlite3"
    else Linux (manylinux)
        Env->>Env: "yum install openblas-devel"
        Env->>Env: "install_protobuf_centos"
        Env->>Env: "upgrade curl for vulkan-sdk"
    end
    
    CI->>Rust: "Install Rust 1.82.0"
    CI->>Cache: "Setup sccache & cargo cache"
    CI->>Build: "cargo build --release"
```

Sources: [ci/prepare_build_environment.sh:1-46](), [.github/workflows/release.yml:64-81](), [.github/workflows/release.yml:194-201]()

## Release Packaging Process

The pipeline creates distribution bundles by combining `tabby` and `llama-server` binaries for compatible platforms:

```mermaid
flowchart LR
    subgraph "Artifact Collection"
        TabbyArt["tabby_* artifacts"]
        LlamaArt["llama-server_* artifacts"]
        UpstreamPkg["package-from-upstream<br/>Vulkan/CUDA variants"]
    end
    
    subgraph "Bundle Creation Logic"
        Match["Platform Matching<br/>llamav == tabbyv"]
        Bundle["Bundle Assembly<br/>release_dir creation"]
        Archive["Archive Creation<br/>.zip (Windows)<br/>.tar.gz (Unix)"]
    end
    
    subgraph "Distribution Formats"
        WindowsBundles["tabby_*-windows-*.zip"]
        UnixBundles["tabby_*-darwin-*.tar.gz<br/>tabby_*-linux-*.tar.gz"]
        SpecialBundles["tabby_*-cuda*.zip<br/>tabby_*-vulkan*.tar.gz"]
    end
    
    TabbyArt --> Match
    LlamaArt --> Match
    UpstreamPkg --> Bundle
    
    Match --> Bundle
    Bundle --> Archive
    
    Archive --> WindowsBundles
    Archive --> UnixBundles
    Archive --> SpecialBundles
```

The bundle creation script at [.github/workflows/release.yml:268-323]() implements platform-specific logic:

```bash
# Platform detection and archiving
if [[ "$extname" == ".exe" ]]; then
  zip -r $release_name.zip $release_name
else  
  chmod +x $release_name/llama-server${extname} $release_name/tabby${extname}
  tar zcvf $release_name.tar.gz $release_name
fi
```

Sources: [.github/workflows/release.yml:215-254](), [.github/workflows/release.yml:268-323](), [ci/package-from-upstream.sh:1-54]()

## Upstream Integration Workflow

The `package-from-upstream` job creates additional variants by downloading pre-built `llama.cpp` binaries with specialized acceleration support:

```mermaid
graph TB
    subgraph "Upstream Sources"
        LlamaCppRepo["ggml-org/llama.cpp<br/>GitHub Releases"]
    end
    
    subgraph "Package Script Logic"
        VersionDetect["LLAMA_CPP_VERSION detection<br/>git describe --tags"]
        PlatformMatrix["Platform Matrix<br/>win-cpu-x64, win-cuda-12.4-x64<br/>win-vulkan-x64, ubuntu-vulkan-x64"]
        Download["curl llama.cpp release"]
        Combine["Combine with tabby binary"]
    end
    
    subgraph "Special Variants"
        CPUWin["tabby_x86_64-windows-msvc-cpu"]
        CUDAWin["tabby_x86_64-windows-msvc-cuda124"]
        VulkanWin["tabby_x86_64-windows-msvc-vulkan"]
        VulkanLinux["tabby_x86_64-manylinux_2_28-vulkan"]
    end
    
    LlamaCppRepo --> VersionDetect
    VersionDetect --> PlatformMatrix
    PlatformMatrix --> Download
    Download --> Combine
    
    Combine --> CPUWin
    Combine --> CUDAWin  
    Combine --> VulkanWin
    Combine --> VulkanLinux
```

Sources: [ci/package-from-upstream.sh:9-18](), [.github/workflows/release.yml:232-246]()

## Caching and Optimization

The pipeline implements multi-level caching to optimize build times:

| Cache Type | Scope | Key Pattern | Purpose |
|------------|-------|-------------|---------|
| `sccache` | Compilation | GitHub Actions | Rust compilation cache |
| Cargo Registry | Dependencies | `cargo-${{ runner.os }}-${{ hashFiles('**/Cargo.lock') }}` | Downloaded crates |
| Cargo Git | Git dependencies | Same as registry | Git-based dependencies |

```mermaid
graph LR
    subgraph "Cache Layers"
        SccCache["sccache<br/>RUSTC_WRAPPER"]
        CargoCache["actions/cache@v4<br/>~/.cargo/registry<br/>~/.cargo/git"]
    end
    
    subgraph "Build Process"
        Compile["cargo build"]
        Dependencies["Dependency Resolution"]
        CodeGen["Code Generation"]
    end
    
    CargoCache --> Dependencies
    SccCache --> Compile
    Dependencies --> CodeGen
    Compile --> CodeGen
```

Sources: [.github/workflows/release.yml:82-95](), [.github/workflows/release.yml:52-56]()

## Quality Assurance Workflows

### Testing Pipeline

The `test-rust.yml` workflow runs comprehensive test suites:

```mermaid
flowchart TB
    subgraph "Test Jobs"
        DocTests["cargo test --doc"]
        CommunityTests["cargo test --bin tabby<br/>--no-default-features"]
        UnitTests["cargo test --bin tabby --lib"]
        Coverage["cargo llvm-cov<br/>codecov upload"]
    end
    
    subgraph "Triggers"
        PR["Pull Request to main"]
        PathChanges["Rust code changes<br/>Cargo.toml, crates/**, ee/**"]
    end
    
    PR --> DocTests
    PR --> CommunityTests  
    PR --> UnitTests
    PathChanges --> Coverage
```

Sources: [.github/workflows/test-rust.yml:68-76](), [.github/workflows/test-rust.yml:113-117]()

### Code Quality Automation

The `autofix-rust.yml` workflow automatically applies code formatting and fixes:

- Runs `rustfmt` for code formatting
- Executes `cargo clippy` for linting
- Uses `cargo-machete` to detect unused dependencies
- Updates GraphQL schema automatically via `make update-graphql-schema`

Sources: [.github/workflows/autofix-rust.yml:65-67]()

## Release Distribution

The final `pre-release` job publishes artifacts to GitHub Releases:

```mermaid
sequenceDiagram
    participant Pipeline as "Release Pipeline"
    participant Artifacts as "Build Artifacts"
    participant GitHub as "GitHub Releases"
    participant Users as "End Users"
    
    Pipeline->>Artifacts: "Download all artifacts"
    Pipeline->>Pipeline: "Create distribution bundles"
    
    alt Tag Push Event
        Pipeline->>GitHub: "ncipollo/release-action@v1<br/>prerelease: true<br/>allowUpdates: true"
        GitHub->>GitHub: "Upload tabby_*.zip, tabby_*.tar.gz"
    end
    
    Users->>GitHub: "Download platform-specific bundle"
    Users->>Users: "Extract tabby + llama-server binaries"
```

The release configuration ensures:
- Pre-release status for all automated releases
- Artifact cleanup (`removeArtifacts: true`) 
- Support for release updates (`allowUpdates: true`)

Sources: [.github/workflows/release.yml:327-335]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/autofix-rust.yml](.github/workflows/autofix-rust.yml)
- [.github/workflows/bloat.yml](.github/workflows/bloat.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/test-rust.yml](.github/workflows/test-rust.yml)
- [README-ja.md](README-ja.md)
- [README-zh.md](README-zh.md)
- [README.md](README.md)
- [ci/package-from-upstream.sh](ci/package-from-upstream.sh)
- [ci/prepare_build_environment.sh](ci/prepare_build_environment.sh)

</details>



This page documents Docker-based deployment of Tabby, including GPU support configurations, container orchestration, and production deployment patterns.

## Docker Overview

Tabby provides official Docker images optimized for production deployment with GPU acceleration support. The containerized approach simplifies deployment and ensures consistent runtime environments across different platforms.

### Docker Architecture

```mermaid
flowchart TD
    subgraph "Docker Images"
        BaseImage["nvidia/cuda:12.4.1-devel-ubuntu22.04"]
        RuntimeImage["nvidia/cuda:12.4.1-runtime-ubuntu22.04"]
        TabbyImage["tabbyml/tabby:latest"]
    end
    
    subgraph "Build Components"
        RustBuild["cargo build --features cuda,prod"]
        TabbyBinary["/opt/tabby/bin/tabby"]
        LlamaServer["/opt/tabby/bin/llama-server"]
    end
    
    subgraph "Runtime Environment"
        EntryPoint["ENTRYPOINT ['/opt/tabby/bin/tabby']"]
        DataMount["VOLUME /data"]
        TabbyRoot["ENV TABBY_ROOT=/data"]
    end
    
    BaseImage --> RustBuild
    RustBuild --> TabbyBinary
    RustBuild --> LlamaServer
    RuntimeImage --> TabbyImage
    TabbyBinary --> TabbyImage
    LlamaServer --> TabbyImage
    TabbyImage --> EntryPoint
    TabbyImage --> DataMount
    TabbyImage --> TabbyRoot
```

Sources: [docker/Dockerfile.cuda:1-91](), [.github/workflows/docker.yml:109-123]()

## Basic Docker Usage

### Quick Start Command

The simplest way to deploy Tabby with Docker:

```bash
docker run -it \
  --gpus all -p 8080:8080 -v $HOME/.tabby:/data \
  tabbyml/tabby \
  serve --model StarCoder-1B --device cuda --chat-model Qwen2-1.5B-Instruct
```

### Container Configuration

| Parameter | Purpose | Example |
|-----------|---------|---------|
| `--gpus all` | Enable GPU access for CUDA inference | Required for NVIDIA GPU support |
| `-p 8080:8080` | Map container port to host port | API accessible at `http://localhost:8080` |
| `-v $HOME/.tabby:/data` | Mount persistent storage | Models and config stored in `~/.tabby` |
| `serve` | Tabby command to start server | Entry point defined in `ENTRYPOINT` |

The container uses `TABBY_ROOT=/data` environment variable to store all persistent data in the mounted volume.

Sources: [README.md:87-92](), [docker/Dockerfile.cuda:88-90]()

### Available Docker Images

Official images are published to multiple registries:

```bash
# Docker Hub (primary)
docker pull tabbyml/tabby:latest
docker pull tabbyml/tabby:v0.30.0

# GitHub Container Registry  
docker pull ghcr.io/tabbyml/tabby:latest
docker pull ghcr.io/tabbyml/tabby:v0.30.0

# CUDA version variants
docker pull tabbyml/tabby:v0.30.0-cuda11
```

Sources: [.github/workflows/docker.yml:96-105]()

## GPU Support

### CUDA Support

Tabby Docker images are built with NVIDIA CUDA support for GPU acceleration:

#### CUDA Image Build Process

```mermaid
flowchart TD
    subgraph "docker/Dockerfile.cuda"
        CudaDevContainer["nvidia/cuda:12.4.1-devel-ubuntu22.04"]
        CudaRuntimeContainer["nvidia/cuda:11.7.1-runtime-ubuntu22.04"]
        BuildStage["FROM build AS runtime"]
    end
    
    subgraph "Build Dependencies"
        RustToolchain["RUST_TOOLCHAIN=1.82.0"] 
        SystemDeps["protobuf-compiler<br/>libssl-dev<br/>cmake"]
        CudaLibs["LD_LIBRARY_PATH=/usr/local/cuda/compat/"]
    end
    
    subgraph "Build Process"
        CargoFeatures["cargo build --features cuda,prod"]
        BinaryOutput["target/release/tabby<br/>target/release/llama-server"]
        OptTabbyBin["/opt/tabby/bin/"]
    end
    
    CudaDevContainer --> SystemDeps
    SystemDeps --> RustToolchain
    RustToolchain --> CargoFeatures
    CargoFeatures --> BinaryOutput
    BinaryOutput --> OptTabbyBin
    CudaRuntimeContainer --> BuildStage
```

Sources: [docker/Dockerfile.cuda:1-91]()

#### CUDA Runtime Requirements

The CUDA runtime container includes:
- NVIDIA CUDA runtime libraries 
- `libnvidia-ml.so` symlink for GPU statistics
- Git and SSH client for repository access
- Katana web crawler for documentation indexing

```bash
# GPU statistics support (AMD64 only)
RUN ln -s /usr/lib/x86_64-linux-gnu/libnvidia-ml.so.1 \
    /usr/lib/x86_64-linux-gnu/libnvidia-ml.so
```

Sources: [docker/Dockerfile.cuda:80-83]()

### ROCm Support  

For AMD GPU support, Tabby provides ROCm-based images:

#### ROCm Image Configuration

```mermaid
flowchart TD
    subgraph "docker/Dockerfile.rocm"
        RocmDevContainer["rocm/dev-ubuntu-22.04:5.7.1-complete"]
        RocmRuntimeContainer["rocm/dev-ubuntu-22.04:5.7.1"]
    end
    
    subgraph "ROCm Features"
        CargoRocm["cargo build --features rocm,prod"]
        RocmLibs["rocblas<br/>hipblas<br/>libgomp1"]
    end
    
    subgraph "Build Output"
        TabbyRocm["/opt/tabby/bin/tabby"]
        LlamaRocm["/opt/tabby/bin/llama-server"]
    end
    
    RocmDevContainer --> CargoRocm
    CargoRocm --> TabbyRocm
    CargoRocm --> LlamaRocm
    RocmRuntimeContainer --> RocmLibs
```

Sources: [docker/Dockerfile.rocm:1-78]()

### GPU Device Configuration

Configure GPU access in Docker deployment:

```bash
# NVIDIA GPU support
docker run --gpus all tabbyml/tabby serve --device cuda

# Specific GPU selection
docker run --gpus device=0 tabbyml/tabby serve --device cuda

# CPU-only deployment  
docker run tabbyml/tabby serve --device cpu
```

## Docker Build System

### Automated Build Pipeline

Docker images are built automatically using GitHub Actions:

#### Build Workflow Triggers

```mermaid
flowchart TD
    subgraph "Trigger Events"
        TagPush["git push tags/v*"]
        Schedule["cron: 0 20 */1 * *"]  
        ManualDispatch["workflow_dispatch"]
    end
    
    subgraph "Build Matrix"
        DeviceType["matrix: device-type: [cuda]"]
        ImageSuffix["image-suffix: ''"]
    end
    
    subgraph "Build Environment"
        BuildJet["buildjet-2vcpu-ubuntu-2204"]
        RustToolchain["RUST_TOOLCHAIN=1.82.0"]
        CudaVersion["CUDA_VERSION=12.4.1"]
    end
    
    subgraph "Registry Targets"
        GHCR["ghcr.io/tabbyml/tabby"]
        DockerHub["tabbyml/tabby"]
    end
    
    TagPush --> DeviceType
    Schedule --> DeviceType  
    ManualDispatch --> DeviceType
    DeviceType --> BuildJet
    BuildJet --> RustToolchain
    BuildJet --> CudaVersion
    RustToolchain --> GHCR
    RustToolchain --> DockerHub
```

Sources: [.github/workflows/docker.yml:1-40]()

### Image Variants and Tagging

| Build Type | Image Tags Generated | CUDA Version |
|------------|---------------------|--------------|
| **Release** | `v0.30.0`, `latest` | 12.4.1 |
| **Legacy CUDA** | `v0.30.0-cuda11` | 11.7.1 |
| **Nightly** | `nightly`, `YYYYMMDD` | 12.4.1 |
| **Branch** | `branch-sha` | 12.4.1 |

#### Multi-Version CUDA Support

For release tags, both CUDA 12 and CUDA 11 variants are built:

```bash
# Default CUDA 12.4.1 build
CUDA_VERSION=12.4.1 docker build -f docker/Dockerfile.cuda

# Legacy CUDA 11.7.1 build  
CUDA_VERSION=11.7.1 docker build -f docker/Dockerfile.cuda
```

Sources: [.github/workflows/docker.yml:124-156]()

### Build Context Optimization  

The `.dockerignore` file excludes development artifacts from Docker builds:

```
.idea
ci  
clients
.github
python
**/target
**/node_modules
website
```

This reduces build context size and ensures production images only contain necessary files.

Sources: [.dockerignore:1-9]()

### Build Cache Strategy

The build uses Docker layer caching for faster builds:

```yaml
- uses: int128/docker-build-cache-config-action@v1
  with:
    image: ghcr.io/${{ env.IMAGE_NAME }}/cache
```

Cargo dependencies are cached using mount cache:

```dockerfile  
RUN --mount=type=cache,target=/usr/local/cargo/registry \
    --mount=type=cache,target=/root/workspace/target \
    cargo build --features cuda,prod --release
```

Sources: [.github/workflows/docker.yml:87-91](), [docker/Dockerfile.cuda:40-44]()

## Advanced Docker Configuration

### Custom Docker Compose Setup

For production deployments, use Docker Compose to manage multiple services:

```yaml
version: '3.8'
services:
  tabby:
    image: tabbyml/tabby:latest
    container_name: tabby-server
    restart: unless-stopped
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: all
              capabilities: [gpu]
    ports:
      - "8080:8080"
    volumes:
      - ./tabby-data:/data
    environment:
      - TABBY_ROOT=/data
    command: >
      serve 
      --model StarCoder-7B
      --chat-model Qwen2-7B-Instruct  
      --device cuda
      --host 0.0.0.0
```

### Environment Variables

Configure Tabby behavior using environment variables:

| Variable | Purpose | Default | Example |
|----------|---------|---------|---------|
| `TABBY_ROOT` | Data directory path | `/data` | `/opt/tabby/data` |
| `RUST_LOG` | Logging level | `info` | `debug,tabby=trace` |
| `CUDA_VISIBLE_DEVICES` | GPU selection | `all` | `0,1` |

### Volume Mounting Strategies

#### Persistent Storage Layout

```mermaid
flowchart TD
    subgraph "Host System"
        HomeTabby["$HOME/.tabby/"]
        CustomPath["/opt/tabby-data/"]
        DockerVolume["docker volume tabby-data"]
    end
    
    subgraph "Container /data"
        ModelsDir["/data/models/"]
        ConfigFile["/data/config.toml"]
        RepositoriesDir["/data/repositories/"]
        LogsDir["/data/logs/"]
    end
    
    HomeTabby --> ModelsDir
    CustomPath --> ConfigFile  
    DockerVolume --> RepositoriesDir
    DockerVolume --> LogsDir
```

#### Volume Mount Examples

```bash
# Bind mount to user home
-v $HOME/.tabby:/data

# Bind mount to custom path
-v /opt/tabby-data:/data

# Named Docker volume  
-v tabby-data:/data

# Read-only config mount
-v $(pwd)/config.toml:/data/config.toml:ro
```

### Network Configuration

Configure container networking for different deployment scenarios:

```bash
# Host networking (best performance)
docker run --network host tabbyml/tabby

# Custom bridge network
docker network create tabby-net
docker run --network tabby-net -p 8080:8080 tabbyml/tabby

# Behind reverse proxy
docker run -p 127.0.0.1:8080:8080 tabbyml/tabby
```

Sources: [docker/Dockerfile.cuda:88-90]()

## Production Deployment Patterns

### Multi-Container Architecture

For enterprise deployments, orchestrate multiple Tabby services:

#### Enterprise Stack Deployment

```mermaid
flowchart TD
    subgraph "Load Balancer"
        Nginx["nginx:alpine<br/>SSL termination"]
        TraefikProxy["traefik:latest<br/>Auto HTTPS"]
    end
    
    subgraph "Tabby Services"  
        TabbyCore["tabbyml/tabby<br/>serve --device cuda"]
        TabbyWeb["tabbyml/tabby<br/>webserver"]
        TabbyScheduler["tabbyml/tabby<br/>scheduler"] 
    end
    
    subgraph "Storage Layer"
        TabbyData["tabby-data volume<br/>/data mount"]
        PostgresDB["postgres:15<br/>enterprise database"]
    end
    
    subgraph "External Services"
        GitHubSync["GitHub API integration"]
        GitLabSync["GitLab API integration"]
        LDAPAuth["LDAP authentication"]
    end
    
    Nginx --> TabbyCore
    TraefikProxy --> TabbyWeb
    TabbyWeb --> TabbyCore
    TabbyCore --> TabbyData
    TabbyWeb --> PostgresDB
    TabbyScheduler --> GitHubSync
    TabbyScheduler --> GitLabSync
    TabbyWeb --> LDAPAuth
```

### High Availability Configuration

Deploy Tabby with redundancy and load balancing:

```yaml
version: '3.8'
services:
  tabby-primary:
    image: tabbyml/tabby:latest
    deploy:
      replicas: 2
      resources:
        reservations:
          devices:
            - driver: nvidia
              device_ids: ['0']
              capabilities: [gpu]
    command: serve --model StarCoder-7B --device cuda
    
  tabby-secondary:  
    image: tabbyml/tabby:latest
    deploy:
      replicas: 1
      resources:
        reservations:
          devices:
            - driver: nvidia  
              device_ids: ['1']
              capabilities: [gpu]
    command: serve --model CodeLlama-7B --device cuda
    
  load-balancer:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
    depends_on:
      - tabby-primary
      - tabby-secondary
```

### Resource Management

Configure Docker resource limits for production:

```bash
docker run \
  --gpus all \
  --memory=16g \
  --memory-swap=32g \
  --cpus=8 \
  --restart=unless-stopped \
  --ulimit nofile=65536:65536 \
  tabbyml/tabby serve --model StarCoder-7B
```

Sources: [README.md:18-21]()

## Security and Monitoring

### Container Security Best Practices

Secure your Tabby Docker deployment:

```bash
# Run as non-root user
docker run \
  --user 1000:1000 \
  --read-only \
  --tmpfs /tmp \
  tabbyml/tabby

# Network isolation
docker run \
  --network none \
  --add-host tabby.internal:127.0.0.1 \
  tabbyml/tabby

# Resource limits
docker run \
  --memory=8g \
  --cpus=4 \
  --pids-limit=1000 \
  tabbyml/tabby
```

### Health Monitoring

Monitor container health and performance:

```yaml
# Docker Compose health checks
services:
  tabby:
    image: tabbyml/tabby:latest
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8080/v1/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s
    restart: unless-stopped
```

### Logging Configuration

Configure structured logging for production:

```bash
docker run \
  -e RUST_LOG=info,tabby=debug \
  --log-driver=json-file \
  --log-opt max-size=100m \
  --log-opt max-file=5 \
  tabbyml/tabby
```

### Container Registry Security

Verify image authenticity:

```bash
# Pull from official registry
docker pull tabbyml/tabby@sha256:...

# Verify image signatures (if available)
docker trust inspect tabbyml/tabby:latest
```

Sources: [docker/Dockerfile.cuda:51-61]()

## Container Runtime Configuration

### Tabby Command Options

Configure Tabby behavior through command-line arguments in Docker:

| Parameter | Description | Docker Example |
|-----------|-------------|----------------|
| `--model` | Code completion model | `tabbyml/tabby serve --model StarCoder-7B` |
| `--chat-model` | Chat model | `tabbyml/tabby serve --chat-model Qwen2-7B-Instruct` |
| `--device` | Compute device | `tabbyml/tabby serve --device cuda` |
| `--host` | Bind address | `tabbyml/tabby serve --host 0.0.0.0` |
| `--port` | Server port | `tabbyml/tabby serve --port 8080` |
| `--parallelism` | Inference parallelism | `tabbyml/tabby serve --parallelism 2` |

### Data Directory Structure

The container uses `/data` (`TABBY_ROOT=/data`) for all persistent storage:

```
/data/                    # Container mount point
├── models/              # Downloaded model files  
├── repositories/        # Indexed repository data
├── config.toml         # Configuration file
├── logs/               # Application logs
└── db/                 # SQLite databases
```

This maps to the host volume mount (e.g., `$HOME/.tabby:/data`).

Sources: [docker/Dockerfile.cuda:88-90]()

### Container Initialization

The Docker entrypoint is configured to run the `tabby` binary directly:

```dockerfile
ENTRYPOINT ["/opt/tabby/bin/tabby"]
```

This allows passing commands directly to Docker run:

```bash
# Equivalent commands
docker run tabbyml/tabby serve --model StarCoder-1B
docker run tabbyml/tabby scheduler --full-update
docker run tabbyml/tabby webserver --port 3000
```

Sources: [docker/Dockerfile.cuda:90]()

## Performance Optimization

### GPU Resource Allocation

Optimize Docker GPU usage for different hardware configurations:

#### Multi-GPU Configuration

```bash
# Use specific GPUs
docker run --gpus device=0,1 tabbyml/tabby \
  serve --model StarCoder-7B --device cuda

# GPU affinity for different models  
docker run --gpus device=0 --name tabby-completion \
  tabbyml/tabby serve --model StarCoder-7B --device cuda --port 8080

docker run --gpus device=1 --name tabby-chat \
  tabbyml/tabby serve --chat-model Qwen2-7B-Instruct --device cuda --port 8081
```

#### Memory Management

Configure GPU memory limits and sharing:

```bash
# Limit GPU memory usage
docker run \
  --gpus all \
  --shm-size=2g \
  -e CUDA_VISIBLE_DEVICES=0 \
  tabbyml/tabby serve --model StarCoder-7B
```

### Container Resource Limits

Set appropriate resource constraints:

| Resource | Recommended Limit | Purpose |
|----------|------------------|---------|
| **Memory** | 8-32GB | Model loading + inference |
| **CPU** | 4-8 cores | Request processing |
| **Disk I/O** | SSD preferred | Model loading speed |
| **Network** | 1GB/s+ | Model download |

```bash
docker run \
  --memory=16g \
  --memory-swap=32g \
  --cpus=4 \
  --blkio-weight=500 \
  tabbyml/tabby
```

### Model Loading Optimization  

Pre-download models to reduce startup time:

```bash
# Pre-populate model cache
docker run -v tabby-models:/data \
  tabbyml/tabby download --model StarCoder-7B

# Use pre-populated volume
docker run -v tabby-models:/data \
  tabbyml/tabby serve --model StarCoder-7B
```

Sources: [docker/Dockerfile.cuda:80-83]()

## Client Integration with Docker

### API Endpoint Access

Docker containers expose Tabby's HTTP API endpoints for client integration:

#### Container Port Mapping

```mermaid
flowchart TD
    subgraph "Docker Host"
        HostPort8080["localhost:8080"]
        ContainerPort8080["container:8080"]
        DockerBridge["docker0 bridge"]
    end
    
    subgraph "Tabby Container"
        TabbyProcess["/opt/tabby/bin/tabby serve"]
        HTTPServer["axum HTTP server"]
        APIEndpoints["/v1/completions<br/>/v1/chat/completions<br/>/v1/health"]
    end
    
    subgraph "Client Applications"
        VSCodeExt["VS Code Extension"]
        IntelliJPlugin["IntelliJ Plugin"]
        CurlClient["curl/HTTP clients"]
    end
    
    HostPort8080 --> DockerBridge
    DockerBridge --> ContainerPort8080
    ContainerPort8080 --> TabbyProcess
    TabbyProcess --> HTTPServer
    HTTPServer --> APIEndpoints
    
    VSCodeExt --> HostPort8080
    IntelliJPlugin --> HostPort8080
    CurlClient --> HostPort8080
```

### Network Configuration for Clients

Configure Docker networking for different client access patterns:

#### Host Network Access

```bash
# Direct host networking (best performance)
docker run --network host tabbyml/tabby serve --host 0.0.0.0
# Clients connect to: http://localhost:8080
```

#### Bridge Network with Port Mapping

```bash  
# Standard bridge network
docker run -p 8080:8080 tabbyml/tabby serve --host 0.0.0.0
# Clients connect to: http://localhost:8080
```

#### Custom Bridge Network

```bash
# Create custom network
docker network create tabby-net

# Run container in custom network
docker run --network tabby-net -p 8080:8080 tabbyml/tabby

# Other containers can access via container name
# Clients connect to: http://tabby-container:8080
```

### Client Configuration Examples

Configure IDE extensions to connect to Dockerized Tabby:

| Client | Configuration File | Docker Endpoint |
|--------|-------------------|-----------------|
| **VS Code** | `settings.json` | `"tabby.api.endpoint": "http://localhost:8080"` |
| **IntelliJ** | Plugin settings | `http://localhost:8080` |
| **curl** | Command line | `curl http://localhost:8080/v1/health` |

Sources: [docker/Dockerfile.cuda:88-90]()

## Troubleshooting

Common issues with Tabby deployments and their solutions:

| Issue | Potential Solution |
|-------|-------------------|
| Docker GPU access denied | Ensure NVIDIA Container Toolkit is installed and `--gpus all` flag is used |
| Model download failure | Check network connectivity; use a VPN if GitHub or HuggingFace is blocked |
| Out of memory errors | Use a smaller model or increase GPU memory |
| Slow inference | Check GPU utilization, consider a more powerful GPU |
| Connection refused | Verify port mappings and firewall settings |

Sources: [README.md:77-86](), [experimental/eval/tabby.py:73-76]()

## Deployment Comparison

| Aspect | Docker | SkyPilot | Bare Metal | Llamafile |
|--------|--------|----------|------------|-----------|
| **Ease of Setup** | Simple | Moderate | Complex | Very Simple |
| **GPU Support** | CUDA, Metal | Cloud GPUs | CUDA, Metal | CUDA, Metal |
| **Scaling** | Manual | Automatic | Manual | Manual |
| **Cost** | Low | Variable (cloud) | Fixed (hardware) | Low |
| **Customization** | Limited | Moderate | Full | Limited |
| **Suitable for** | Most users | Teams, enterprises | Advanced users | Quick testing |

Sources: [README.md:42](), [README.md:77-86](), [README.md:92-120]()

---

# Page: Documentation Website

# Documentation Website

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/docs/administration/index-custom-document/index-custom-document.mdx](website/docs/administration/index-custom-document/index-custom-document.mdx)
- [website/docs/administration/index-custom-document/ingestion-status.png](website/docs/administration/index-custom-document/ingestion-status.png)
- [website/docs/administration/index-custom-document/registration-token.png](website/docs/administration/index-custom-document/registration-token.png)
- [website/docs/models/index.mdx](website/docs/models/index.mdx)
- [website/docs/models/index.mdx.tmpl](website/docs/models/index.mdx.tmpl)
- [website/docusaurus.config.js](website/docusaurus.config.js)
- [website/package.json](website/package.json)
- [website/src/components/Monaco/index.js](website/src/components/Monaco/index.js)
- [website/src/css/custom.css](website/src/css/custom.css)
- [website/src/pages/index.js](website/src/pages/index.js)
- [website/src/pages/playground.js](website/src/pages/playground.js)
- [website/static/img/demo.gif](website/static/img/demo.gif)
- [website/static/img/logo.png](website/static/img/logo.png)
- [website/static/openapi.json](website/static/openapi.json)
- [website/yarn.lock](website/yarn.lock)

</details>



## Purpose and Scope

The Documentation Website provides comprehensive user-facing documentation for Tabby, including installation guides, API references, interactive playground experiences, and model registry information. Built with Docusaurus, it serves as the primary entry point for users to learn about and interact with Tabby's features. This document covers the website architecture, build system, and key interactive components.

For information about the core API server that this website documents, see [API Server](#3). For details about client extensions that integrate with the documented APIs, see [Client Extensions](#6).

## Website Architecture

The documentation website is built using Docusaurus 3.2.1 with the `docusaurus-preset-openapi` preset, enabling automatic API documentation generation from OpenAPI specifications.

```mermaid
graph TB
    subgraph "Documentation Website Architecture"
        subgraph "Core Framework"
            DocusaurusCore["@docusaurus/core<br/>Main Framework"]
            PresetOpenAPI["docusaurus-preset-openapi<br/>API Documentation"]
        end
        
        subgraph "Content Sources"
            DocsPages["docs/**/*.mdx<br/>Documentation Pages"]
            BlogPages["blog/**/*.md<br/>Blog Posts"]
            StaticAssets["static/**<br/>Images, OpenAPI spec"]
            APISpec["static/openapi.json<br/>API Specification"]
        end
        
        subgraph "Interactive Components"
            MonacoEditor["Monaco Editor<br/>Code Playground"]
            PlaygroundPage["playground.js<br/>Interactive Demo"]
            HomePage["index.js<br/>Landing Page"]
        end
        
        subgraph "Build System"
            WebpackConfig["webpack.config<br/>via Docusaurus"]
            TailwindCSS["TailwindCSS<br/>Styling"]
            PostCSS["PostCSS<br/>CSS Processing"]
        end
    end
    
    DocusaurusCore --> PresetOpenAPI
    PresetOpenAPI --> APISpec
    DocsPages --> DocusaurusCore
    BlogPages --> DocusaurusCore
    StaticAssets --> DocusaurusCore
    MonacoEditor --> PlaygroundPage
    PlaygroundPage --> DocusaurusCore
    HomePage --> DocusaurusCore
    TailwindCSS --> PostCSS
    PostCSS --> DocusaurusCore
```

Sources: [website/docusaurus.config.js:1-275](), [website/package.json:1-55]()

## Configuration and Build System

The website configuration is centralized in `docusaurus.config.js`, which defines site metadata, navigation structure, and plugin configurations.

| Configuration Area | Details |
|-------------------|---------|
| **Site Identity** | Title: "Tabby", URL: https://tabby.tabbyml.com |
| **Navigation** | Docs, Blog, API sections with GitHub link |
| **Presets** | `docusaurus-preset-openapi` for API documentation |
| **Styling** | TailwindCSS integration via PostCSS plugin |
| **Analytics** | PostHog integration for usage tracking |

The build process includes a prebuild step that dynamically generates the models documentation:

```bash
# From package.json scripts
"prebuild": "cat docs/models/index.mdx.tmpl > docs/models/index.mdx && curl https://raw.githubusercontent.com/TabbyML/registry-tabby/main/README.md | tail -n +2 >> docs/models/index.mdx"
```

Sources: [website/docusaurus.config.js:7-23](), [website/package.json:8-8](), [website/docs/models/index.mdx.tmpl:1-7]()

## API Documentation System

The website automatically generates interactive API documentation from the OpenAPI specification stored in `static/openapi.json`.

```mermaid
graph LR
    subgraph "API Documentation Pipeline"
        OpenAPISpec["static/openapi.json<br/>OpenAPI 3.0.3 Spec"]
        PresetConfig["docusaurus-preset-openapi<br/>Configuration"]
        APIRoutes["/api/**<br/>Generated API Pages"]
        InteractiveUI["Interactive API UI<br/>Try-it functionality"]
    end
    
    subgraph "API Endpoints Documented"
        CompletionAPI["/v1/completions<br/>POST endpoint"]
        ChatAPI["/v1/chat/completions<br/>POST endpoint"]
        EventsAPI["/v1/events<br/>POST endpoint"]
        HealthAPI["/v1/health<br/>GET endpoint"]
    end
    
    OpenAPISpec --> PresetConfig
    PresetConfig --> APIRoutes
    APIRoutes --> InteractiveUI
    
    OpenAPISpec --> CompletionAPI
    OpenAPISpec --> ChatAPI
    OpenAPISpec --> EventsAPI
    OpenAPISpec --> HealthAPI
```

The OpenAPI specification includes comprehensive schema definitions for request/response types including `CompletionRequest`, `CompletionResponse`, `HealthState`, and authentication via bearer tokens.

Sources: [website/docusaurus.config.js:60-63](), [website/static/openapi.json:1-566]()

## Interactive Playground

The documentation website features an interactive code playground that allows users to test Tabby's completion API in real-time using Monaco Editor.

### Playground Architecture

```mermaid
graph TB
    subgraph "Playground Components"
        PlaygroundPage["playground.js<br/>React Component"]
        MonacoComponent["Monaco/index.js<br/>Editor Wrapper"]
        CompletionProvider["CompletionProvider<br/>Class"]
    end
    
    subgraph "Monaco Editor Features"
        InlineCompletions["registerInlineCompletionsProvider<br/>Auto-completion"]
        ThemeConfig["defineTheme('tabby-light')<br/>Custom Theming"]
        CommandHandler["registerCommand('acceptTabbyCompletion')<br/>Completion Actions"]
    end
    
    subgraph "API Integration"
        CompletionAPI["POST /v1/completions<br/>Tabby API"]
        EventsAPI["POST /v1/events<br/>Analytics"]
        PlaygroundServer["playground.app.tabbyml.com<br/>Demo Server"]
    end
    
    PlaygroundPage --> MonacoComponent
    MonacoComponent --> CompletionProvider
    CompletionProvider --> InlineCompletions
    MonacoComponent --> ThemeConfig
    MonacoComponent --> CommandHandler
    
    CompletionProvider --> CompletionAPI
    CompletionProvider --> EventsAPI
    CompletionAPI --> PlaygroundServer
    EventsAPI --> PlaygroundServer
```

The `CompletionProvider` class implements the Monaco inline completions interface, handling:
- Context extraction from cursor position with configurable window sizes
- Debounced completion requests with 500ms delay
- Request cancellation for rapid typing scenarios
- Event logging for analytics (view, select, dismiss actions)

Sources: [website/src/pages/playground.js:1-35](), [website/src/components/Monaco/index.js:1-206]()

### Playground Implementation Details

The Monaco editor integration includes several sophisticated features:

| Feature | Implementation |
|---------|---------------|
| **Context Window** | 120 lines before and after cursor position |
| **Debouncing** | 500ms delay to prevent excessive API calls |
| **Request Management** | Automatic cancellation of pending requests |
| **Event Tracking** | View, select, and dismiss events logged to `/v1/events` |

The default playground code demonstrates expense parsing functionality in Python, providing a realistic use case for code completion.

Sources: [website/src/components/Monaco/index.js:107-126](), [website/src/pages/playground.js:23-34]()

## Content Management and Structure

The website organizes content across multiple content types with automatic navigation generation.

### Content Organization

```mermaid
graph TB
    subgraph "Content Types"
        DocsContent["docs/**/*.mdx<br/>Documentation"]
        BlogContent["blog/**/*.md<br/>Blog Posts"]
        StaticContent["static/**<br/>Assets"]
    end
    
    subgraph "Navigation Structure"
        Sidebar["sidebars.js<br/>Docs Navigation"]
        Navbar["docusaurus.config.js<br/>Top Navigation"]
        Footer["Footer Configuration<br/>Links and Copyright"]
    end
    
    subgraph "Dynamic Content"
        ModelsRegistry["docs/models/index.mdx<br/>Generated from Registry"]
        GitHubRegistry["registry-tabby/README.md<br/>External Source"]
    end
    
    DocsContent --> Sidebar
    Sidebar --> Navbar
    BlogContent --> Navbar
    StaticContent --> DocsContent
    
    GitHubRegistry --> ModelsRegistry
    ModelsRegistry --> DocsContent
```

The models registry documentation is dynamically generated during build by fetching the latest model information from the external `registry-tabby` repository.

Sources: [website/docusaurus.config.js:86-107](), [website/docs/models/index.mdx:1-65]()

## Styling and Theming

The website uses a custom design system built on TailwindCSS with Docusaurus theming overrides.

### Theme Configuration

The custom CSS defines a warm color palette optimized for technical documentation:

| CSS Variable | Value | Purpose |
|-------------|--------|---------|
| `--ifm-color-primary` | `#3b373c` | Primary brand color |
| `--ifm-background-color` | `#FFF8EC` | Page background |
| `--ifm-background-surface-color` | `#E9E1D4` | Card backgrounds |
| `--ifm-code-background` | `#FFFEFD` | Code block styling |

The theme includes custom styling for API documentation badges, distinguishing GET and POST endpoints with color-coded indicators.

Sources: [website/src/css/custom.css:1-95](), [website/docusaurus.config.js:165-175]()

## Analytics and Monitoring

The website integrates PostHog analytics to track user engagement and feature usage across the documentation and playground experiences.

```mermaid
graph LR
    subgraph "Analytics Integration"
        PostHogPlugin["posthog-docusaurus<br/>Plugin"]
        APIKey["phc_aBzNGHzlOy2C8n1BBDtH7d4qQsIw9d8T0unVlnKfdxB<br/>PostHog API Key"]
        PlaygroundEvents["Playground Interactions<br/>view, select, dismiss"]
    end
    
    subgraph "Tracked Events"
        PageViews["Page Navigation<br/>Automatic Tracking"]
        CompletionUsage["Code Completion Usage<br/>Manual Events"]
        APITryouts["API Documentation<br/>Try-it interactions"]
    end
    
    PostHogPlugin --> APIKey
    PlaygroundEvents --> CompletionUsage
    PageViews --> PostHogPlugin
    CompletionUsage --> PostHogPlugin
    APITryouts --> PostHogPlugin
```

Analytics tracking is disabled in development mode and includes privacy-focused configuration for production usage.

Sources: [website/docusaurus.config.js:177-183](), [website/src/components/Monaco/index.js:183-189]()