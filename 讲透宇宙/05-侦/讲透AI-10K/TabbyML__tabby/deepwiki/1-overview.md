<!-- source: DeepWiki mcp.deepwiki.com · repo TabbyML/tabby · page 1 Overview · fetched 2026-11-19 -->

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

