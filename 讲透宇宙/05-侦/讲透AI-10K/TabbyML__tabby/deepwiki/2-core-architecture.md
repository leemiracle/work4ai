<!-- source: DeepWiki mcp.deepwiki.com · repo TabbyML/tabby · page 2 Core Architecture · fetched 2026-11-19 -->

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

