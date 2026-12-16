<!-- source: DeepWiki mcp.deepwiki.com · repo sigoden/aichat · page 13 Dependencies and Technology Stack · fetched 2026-11-19 -->

# Dependencies and Technology Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)

</details>



This page documents the major dependencies used in AIChat and their roles in the system architecture. AIChat is built with Rust and leverages a carefully selected stack of libraries to provide its functionality.

---

## Core Technology Stack

AIChat's architecture is built on several foundational technology choices that enable its capabilities:

| Layer | Technology | Version | Purpose |
|-------|-----------|---------|---------|
| Language | Rust | 2021 edition | Memory-safe systems programming |
| Async Runtime | `tokio` | 1.46.1 | Multi-threaded async execution |
| HTTP Client | `reqwest` | 0.12.22 | API communication with LLM providers |
| HTTP Server | `hyper` | 1.6.0 | Server mode HTTP endpoints |
| CLI Framework | `clap` | 4.5.40 | Command-line argument parsing |
| REPL | `reedline` | 0.40.0 | Interactive terminal interface |
| Terminal Control | `crossterm` | 0.28.1 | Cross-platform terminal manipulation |
| Serialization | `serde` | 1.0.219 | Configuration and data serialization |

**Sources:** [Cargo.toml:13-99]()

---

## Dependency Architecture Overview

The following diagram illustrates how major dependencies fit into AIChat's layered architecture:

```mermaid
graph TB
    subgraph "User Interface Layer"
        clap["clap 4.5.40<br/>CLI argument parsing"]
        reedline["reedline 0.40.0<br/>REPL interface"]
        crossterm["crossterm 0.28.1<br/>Terminal control"]
        syntect["syntect 5.2.0<br/>Syntax highlighting"]
    end
    
    subgraph "Application Logic Layer"
        serde["serde ecosystem<br/>serde, serde_json, serde_yaml"]
        anyhow["anyhow 1.0.98<br/>Error handling"]
        parking_lot["parking_lot 0.12.4<br/>GlobalConfig RwLock"]
        bitflags["bitflags 2.9.1<br/>StateFlags"]
    end
    
    subgraph "HTTP Communication Layer"
        reqwest["reqwest 0.12.22<br/>HTTP client"]
        hyper["hyper 1.6.0<br/>HTTP server"]
        hyper_util["hyper-util 0.1.14<br/>Server utilities"]
        reqwest_sse["reqwest-eventsource 0.6.0<br/>SSE streaming"]
        rustls["rustls 0.23.28<br/>TLS encryption"]
    end
    
    subgraph "Async Runtime Layer"
        tokio["tokio 1.46.1<br/>rt, time, macros, signal"]
        tokio_stream["tokio-stream 0.1.17<br/>UnboundedChannel"]
        async_trait["async-trait 0.1.88<br/>Client trait"]
        futures_util["futures-util 0.3.31<br/>Stream utilities"]
    end
    
    subgraph "RAG System Layer"
        hnsw["hnsw_rs 0.3.2<br/>Vector search (HNSW index)"]
        bm25["bm25 2.3.0<br/>Keyword search"]
        rayon["rayon 1.10.0<br/>Parallel processing"]
        bincode["bincode 2.0.1<br/>Binary serialization"]
    end
    
    subgraph "Document Processing Layer"
        scraper["scraper 0.23.1<br/>HTML parsing"]
        html_to_markdown["html_to_markdown 0.1.0<br/>HTML conversion"]
        regex["fancy-regex 0.14.0<br/>Pattern matching"]
        unicode_segmentation["unicode-segmentation 1.12.0<br/>Text splitting"]
    end
    
    clap --> serde
    reedline --> crossterm
    reedline --> serde
    
    reqwest --> rustls
    reqwest --> tokio
    hyper --> tokio
    reqwest_sse --> reqwest
    
    hnsw --> rayon
    hnsw --> bincode
    bm25 --> rayon
    
    scraper --> regex
    
    parking_lot --> tokio
    async_trait --> tokio
    tokio_stream --> tokio
```

**Sources:** [Cargo.toml:13-70](), [Cargo.lock:42-107]()

---

## Async Runtime: Tokio

Tokio is the foundational async runtime that powers all asynchronous operations in AIChat.

### Tokio Configuration

```toml
tokio = { 
    version = "1.46.1", 
    features = [
        "rt",              # Runtime
        "time",            # Timers and delays
        "macros",          # #[tokio::main] and #[tokio::test]
        "signal",          # Ctrl+C handling
        "rt-multi-thread"  # Multi-threaded scheduler
    ] 
}
```

### Tokio Usage in AIChat

```mermaid
graph TB
    main["src/main.rs<br/>tokio::main entry point"]
    
    subgraph "Async HTTP Operations"
        reqwest_client["reqwest::Client<br/>Uses tokio runtime"]
        stream_handler["SseHandler<br/>Async SSE event processing"]
        client_trait["Client::chat_completions<br/>async fn"]
    end
    
    subgraph "Server Mode"
        hyper_server["hyper::Server<br/>Tokio-based HTTP server"]
        graceful_shutdown["tokio-graceful 0.2.2<br/>Graceful shutdown"]
        signal_handler["tokio::signal<br/>Ctrl+C handling"]
    end
    
    subgraph "Concurrent Operations"
        tokio_spawn["tokio::spawn<br/>Background tasks"]
        tokio_channel["tokio_stream::UnboundedChannel<br/>SSE event streaming"]
        tokio_timeout["tokio::time::timeout<br/>Request timeouts"]
    end
    
    main --> reqwest_client
    main --> hyper_server
    
    reqwest_client --> client_trait
    client_trait --> stream_handler
    stream_handler --> tokio_channel
    
    hyper_server --> graceful_shutdown
    hyper_server --> signal_handler
    
    tokio_spawn --> tokio_timeout
```

**Key Tokio Integrations:**

| Component | Tokio Feature | Usage |
|-----------|--------------|-------|
| `reqwest::Client` | Async I/O | All LLM provider API calls |
| `hyper::Server` | Multi-threaded runtime | Server mode HTTP endpoints |
| `UnboundedChannel` | `tokio-stream` | SSE event streaming for real-time responses |
| Signal handling | `tokio::signal` | Graceful Ctrl+C shutdown |
| Timeouts | `tokio::time::timeout` | Request timeout enforcement |

**Sources:** [Cargo.toml:25](), [src/main.rs:1-50]()

---

## HTTP Stack: Reqwest and Hyper

AIChat uses a dual HTTP stack: `reqwest` for client operations and `hyper` for server operations.

### Reqwest Client Configuration

```toml
reqwest = { 
    version = "0.12.22",
    features = [
        "json",                        # JSON request/response bodies
        "multipart",                   # File uploads
        "socks",                       # SOCKS proxy support
        "rustls-tls",                  # TLS encryption
        "rustls-tls-native-roots"      # System certificate store
    ],
    default-features = false
}
```

### HTTP Client Architecture

```mermaid
graph TB
    client_trait["Client trait<br/>src/client/common.rs:38"]
    build_client["Client::build_client<br/>Creates ReqwestClient"]
    
    subgraph "Reqwest Features Used"
        reqwest_client["reqwest::Client<br/>Connection pooling"]
        json_body["JSON serialization<br/>serde_json integration"]
        tls_layer["rustls<br/>TLS encryption"]
        proxy_support["SOCKS proxy<br/>Proxy configuration"]
        timeout["Request timeout<br/>tokio::time integration"]
    end
    
    subgraph "Provider Integrations"
        openai["OpenAIClient"]
        claude["ClaudeClient"]
        gemini["GeminiClient"]
        compatible["OpenAICompatibleClient<br/>17+ providers"]
    end
    
    client_trait --> build_client
    build_client --> reqwest_client
    
    reqwest_client --> json_body
    reqwest_client --> tls_layer
    reqwest_client --> proxy_support
    reqwest_client --> timeout
    
    openai --> client_trait
    claude --> client_trait
    gemini --> client_trait
    compatible --> client_trait
```

### Hyper Server Configuration

```toml
hyper = { version = "1.6.0", features = ["full"] }
hyper-util = { version = "0.1.14", features = ["server-auto", "client-legacy"] }
```

### Server Mode Architecture

```mermaid
graph TB
    serve_rs["src/serve.rs<br/>Server entry point"]
    
    subgraph "HTTP Server Stack"
        hyper_server["hyper::Server<br/>HTTP/1.1 and HTTP/2"]
        tower["tower 0.5.2<br/>Middleware layer"]
        tower_http["tower-http 0.6.6<br/>CORS, compression"]
        http_body["http-body-util 0.1.3<br/>Body utilities"]
    end
    
    subgraph "API Endpoints"
        chat_endpoint["/v1/chat/completions<br/>OpenAI-compatible chat"]
        embed_endpoint["/v1/embeddings<br/>Embedding generation"]
        rerank_endpoint["/v1/rerank<br/>Document reranking"]
        playground["/playground<br/>Web UI"]
    end
    
    serve_rs --> hyper_server
    hyper_server --> tower
    tower --> tower_http
    
    tower_http --> chat_endpoint
    tower_http --> embed_endpoint
    tower_http --> rerank_endpoint
    tower_http --> playground
```

**Sources:** [Cargo.toml:72-75](), [Cargo.toml:45-48](), [src/client/common.rs:38-51](), [src/serve.rs:1-100]()

---

## REPL Stack: Reedline and Crossterm

The interactive REPL mode uses `reedline` for advanced line editing and `crossterm` for terminal control.

### REPL Dependencies

```toml
reedline = "0.40.0"           # Advanced REPL with history
crossterm = "0.28.1"           # Terminal manipulation
nu-ansi-term = "0.50.1"        # ANSI color support
inquire = "0.7.5"              # Interactive prompts
```

### REPL Architecture

```mermaid
graph TB
    repl_mod["src/repl/mod.rs<br/>Repl struct"]
    
    subgraph "Reedline Features"
        reedline_core["reedline::Reedline<br/>Line editor"]
        history["FileBackedHistory<br/>Command history"]
        completion["CustomCompleter<br/>Tab completion"]
        keybindings["Emacs/Vi keybindings<br/>Configurable"]
        multiline["Multiline editing<br/>Prompt continuation"]
    end
    
    subgraph "Crossterm Features"
        terminal_raw["RawMode<br/>Direct terminal control"]
        cursor_control["Cursor positioning<br/>show/hide cursor"]
        color_output["Styled output<br/>nu-ansi-term integration"]
        terminal_size["Terminal dimensions<br/>Dynamic sizing"]
    end
    
    subgraph "User Interaction"
        inquire_lib["inquire library<br/>Select/Confirm prompts"]
        fuzzy_search["fuzzy-matcher 0.3.7<br/>Fuzzy model selection"]
    end
    
    repl_mod --> reedline_core
    reedline_core --> history
    reedline_core --> completion
    reedline_core --> keybindings
    reedline_core --> multiline
    
    repl_mod --> terminal_raw
    terminal_raw --> cursor_control
    terminal_raw --> color_output
    terminal_raw --> terminal_size
    
    repl_mod --> inquire_lib
    inquire_lib --> fuzzy_search
```

**Key Features:**

| Library | Feature | Implementation |
|---------|---------|----------------|
| `reedline` | Command history | Persistent file-backed history |
| `reedline` | Tab completion | Custom completer for commands/models |
| `reedline` | Multiline input | Prompt continuation for code blocks |
| `crossterm` | Raw terminal mode | Direct character input handling |
| `crossterm` | Cursor control | Positioning for markdown rendering |
| `inquire` | Interactive selection | Model selection, confirmation prompts |

**Sources:** [Cargo.toml:21,28,34,19](), [src/repl/mod.rs:1-100]()

---

## Serialization Stack: Serde Ecosystem

AIChat heavily relies on the Serde ecosystem for configuration, API communication, and data persistence.

### Serde Dependencies

```toml
serde = { version = "1.0.219", features = ["derive"] }
serde_json = { version = "1.0.140", features = ["preserve_order"] }
serde_yaml = "0.9.34"
indexmap = { version = "2.10.0", features = ["serde"] }
```

### Serialization Architecture

```mermaid
graph TB
    subgraph "Configuration Files"
        config_yaml["config.yaml<br/>serde_yaml deserialization"]
        models_yaml["models.yaml<br/>Provider definitions"]
        roles_dir["roles/*.yaml<br/>Role definitions"]
        agents_dir["agents/*.yaml<br/>Agent definitions"]
    end
    
    subgraph "Serde Derive Macros"
        config_struct["Config struct<br/>#[derive(Deserialize)]"]
        model_data["ModelData struct<br/>#[derive(Serialize, Deserialize)]"]
        session_data["Session struct<br/>Persistence"]
    end
    
    subgraph "API Communication"
        json_requests["Request bodies<br/>serde_json::to_value"]
        json_responses["Response parsing<br/>serde_json::from_str"]
        indexmap_headers["IndexMap<String, String><br/>Preserve header order"]
    end
    
    subgraph "Data Persistence"
        session_bincode["Session binary format<br/>bincode 2.0.1"]
        rag_bincode["RAG index serialization<br/>HNSW + BM25 indices"]
    end
    
    config_yaml --> config_struct
    models_yaml --> model_data
    roles_dir --> config_struct
    agents_dir --> config_struct
    
    config_struct --> json_requests
    json_responses --> model_data
    json_requests --> indexmap_headers
    
    session_data --> session_bincode
    rag_bincode --> session_bincode
```

**Serde Usage Patterns:**

| Data Type | Format | Purpose | Implementation |
|-----------|--------|---------|----------------|
| `Config` | YAML | User configuration | `serde_yaml::from_str` |
| `ModelData` | YAML | Model definitions | `serde_yaml::from_str` |
| HTTP requests | JSON | API communication | `serde_json::to_value` |
| HTTP responses | JSON | API responses | `serde_json::from_str` |
| `Session` | Bincode | Binary persistence | `bincode::serialize` |
| RAG indices | Bincode | Index serialization | `bincode::serialize` |

**Sources:** [Cargo.toml:22-24,30,50](), [src/config/mod.rs:1-100]()

---

## RAG Stack: Vector and Keyword Search

The RAG system uses specialized libraries for hybrid search combining vector similarity and keyword matching.

### RAG Dependencies

```toml
hnsw_rs = "0.3.2"              # Vector similarity search
bm25 = { version = "2.3.0", features = ["parallelism"] }
rayon = "1.10.0"               # Parallel processing
bincode = { version = "2.0.1", features = ["serde", "std"] }
unicode-segmentation = "1.12.0" # Text chunking
```

### RAG System Architecture

```mermaid
graph TB
    rag_mod["src/rag/mod.rs<br/>Rag struct"]
    
    subgraph "Vector Search: HNSW"
        hnsw_index["hnsw_rs::Hnsw<br/>Hierarchical NSW graph"]
        embeddings["Vec<Vec<f32>><br/>Embedding vectors"]
        cosine_sim["Cosine similarity<br/>Vector distance metric"]
        hnsw_search["HNSW search<br/>Approximate nearest neighbor"]
    end
    
    subgraph "Keyword Search: BM25"
        bm25_index["bm25::BM25<br/>Inverted index"]
        tokenization["Text tokenization<br/>unicode-segmentation"]
        stemming["rust-stemmers 1.2.0<br/>Word stemming"]
        bm25_search["BM25 ranking<br/>TF-IDF scoring"]
    end
    
    subgraph "Parallel Processing"
        rayon_par["rayon::par_iter<br/>Parallel iteration"]
        embedding_gen["Parallel embedding<br/>Batch processing"]
        search_parallel["Parallel search<br/>Multiple queries"]
    end
    
    subgraph "Hybrid Search"
        rrf["Reciprocal Rank Fusion<br/>Combine vector + keyword"]
        rerank["Optional reranking<br/>Client::rerank"]
        top_k["Top-K results<br/>Final result set"]
    end
    
    rag_mod --> hnsw_index
    rag_mod --> bm25_index
    
    hnsw_index --> embeddings
    embeddings --> cosine_sim
    cosine_sim --> hnsw_search
    
    bm25_index --> tokenization
    tokenization --> stemming
    stemming --> bm25_search
    
    rayon_par --> embedding_gen
    rayon_par --> search_parallel
    
    hnsw_search --> rrf
    bm25_search --> rrf
    rrf --> rerank
    rerank --> top_k
```

**HNSW (Hierarchical Navigable Small World):**
- Library: `hnsw_rs 0.3.2`
- Purpose: Fast approximate nearest neighbor search in high-dimensional vector spaces
- Features: Multi-level graph structure, sub-linear search complexity
- Used for: Semantic similarity search using embedding vectors

**BM25 (Best Matching 25):**
- Library: `bm25 2.3.0` with parallelism
- Purpose: Probabilistic information retrieval ranking function
- Features: TF-IDF based scoring with document length normalization
- Used for: Keyword-based document ranking

**Sources:** [Cargo.toml:58-60,66](), [src/rag/mod.rs:1-300]()

---

## Rendering Stack: Syntax Highlighting

AIChat provides rich markdown rendering with syntax-highlighted code blocks.

### Rendering Dependencies

```toml
syntect = { 
    version = "5.2.0",
    default-features = false,
    features = ["parsing", "regex-onig", "plist-load"]
}
nu-ansi-term = "0.50.1"
ansi_colours = "1.2.3"
textwrap = "0.16.2"
unicode-width = "0.2.1"
```

### Rendering Architecture

```mermaid
graph TB
    render_stream["src/render/stream.rs<br/>render_stream function"]
    
    subgraph "Syntect Stack"
        syntect_core["syntect::highlighting<br/>Syntax definitions"]
        theme_set["ThemeSet<br/>Color themes"]
        syntax_set["SyntaxSet<br/>Language grammars"]
        highlighter["Highlighter<br/>Token coloring"]
    end
    
    subgraph "Terminal Output"
        markdown_render["MarkdownRender<br/>Block formatting"]
        code_blocks["Code block detection<br/>Language identification"]
        ansi_colors["nu-ansi-term<br/>ANSI escape codes"]
        ansi_to_rgb["ansi_colours<br/>ANSI to RGB conversion"]
    end
    
    subgraph "Text Processing"
        textwrap_lib["textwrap<br/>Line wrapping"]
        unicode_width_lib["unicode-width<br/>Character width calculation"]
        terminal_size["crossterm::terminal::size<br/>Terminal dimensions"]
    end
    
    render_stream --> markdown_render
    markdown_render --> code_blocks
    code_blocks --> syntect_core
    
    syntect_core --> theme_set
    syntect_core --> syntax_set
    syntect_core --> highlighter
    
    highlighter --> ansi_colors
    ansi_colors --> ansi_to_rgb
    
    markdown_render --> textwrap_lib
    textwrap_lib --> unicode_width_lib
    textwrap_lib --> terminal_size
```

**Syntax Highlighting Features:**

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| Language detection | `syntect::SyntaxSet` | Identify code language from fence markers |
| Syntax parsing | `regex-onig` feature | Parse code into tokens |
| Theme support | `ThemeSet::load_defaults()` | Color schemes for different languages |
| ANSI output | `nu-ansi-term` | Terminal-compatible colored output |
| RGB conversion | `ansi_colours` | Map ANSI colors to RGB for terminals |

**Sources:** [Cargo.toml:77-80,34,37,36,43](), [src/render/stream.rs:1-200]()

---

## Concurrency and Synchronization

AIChat uses specialized concurrency primitives for managing shared state and thread-safe operations.

### Concurrency Dependencies

```toml
parking_lot = "0.12.4"         # Faster RwLock and Mutex
tokio = { features = ["rt-multi-thread"] }
tokio-stream = { version = "0.1.17", features = ["sync"] }
async-trait = "0.1.88"
futures-util = "0.3.31"
```

### Concurrency Architecture

```mermaid
graph TB
    global_config["GlobalConfig<br/>Arc<RwLock<Config>>"]
    
    subgraph "parking_lot Primitives"
        rwlock["parking_lot::RwLock<br/>Multiple readers, single writer"]
        mutex["parking_lot::Mutex<br/>Mutual exclusion"]
        once["parking_lot::Once<br/>One-time initialization"]
    end
    
    subgraph "Tokio Primitives"
        unbounded["tokio_stream::UnboundedChannel<br/>SSE event streaming"]
        mpsc["tokio::sync::mpsc<br/>Multi-producer channel"]
        oneshot["tokio::sync::oneshot<br/>Single-value channel"]
    end
    
    subgraph "Async Trait Support"
        async_trait_macro["#[async_trait]<br/>Client trait methods"]
        pin_box["Pin<Box<dyn Future>><br/>Heap-allocated futures"]
    end
    
    subgraph "Shared State Management"
        config_read["RwLock::read<br/>Concurrent config reads"]
        config_write["RwLock::write<br/>Exclusive config updates"]
        state_flags["StateFlags bitflags<br/>Atomic state tracking"]
    end
    
    global_config --> rwlock
    rwlock --> config_read
    rwlock --> config_write
    
    unbounded --> async_trait_macro
    mpsc --> async_trait_macro
    
    async_trait_macro --> pin_box
    
    config_read --> state_flags
    config_write --> state_flags
```

**parking_lot vs std::sync:**

| Feature | `parking_lot::RwLock` | `std::sync::RwLock` |
|---------|----------------------|-------------------|
| Performance | Faster (no poison) | Slower (poison checking) |
| Size | Smaller | Larger |
| Fairness | Writer-preferring | Reader-preferring |
| Usage in AIChat | `GlobalConfig` wrapper | Not used |

**Key Concurrency Patterns:**

1. **GlobalConfig:** `Arc<RwLock<Config>>` allows multiple threads to read configuration concurrently while allowing exclusive updates
2. **SSE Streaming:** `UnboundedChannel` streams LLM responses from producer (HTTP handler) to consumer (renderer)
3. **Async Traits:** `#[async_trait]` macro enables async methods in the `Client` trait

**Sources:** [Cargo.toml:31,25-27,35,18](), [src/config/mod.rs:1-50]()

---

## Cryptographic and Security Dependencies

Security-sensitive operations use specialized cryptographic libraries.

### Security Dependencies

```toml
rustls = "0.23.28"             # Modern TLS implementation
rustls-native-certs = "0.8.1"  # System certificate store
sha2 = "0.10.9"                # SHA-256 hashing
hmac = "0.12.1"                # HMAC authentication
base64 = "0.22.1"              # Base64 encoding
```

### Security Architecture

```mermaid
graph TB
    subgraph "TLS Layer"
        rustls_core["rustls 0.23.28<br/>Modern TLS 1.2/1.3"]
        native_certs["rustls-native-certs<br/>System CA certificates"]
        webpki["rustls-webpki 0.103.3<br/>Certificate validation"]
        ring["ring 0.17.14<br/>Cryptographic primitives"]
    end
    
    subgraph "Authentication"
        hmac_lib["hmac 0.12.1<br/>HMAC-SHA256"]
        sha2_lib["sha2 0.10.9<br/>SHA-256 hashing"]
        aws_signing["AWS Signature V4<br/>Bedrock authentication"]
    end
    
    subgraph "Encoding"
        base64_lib["base64 0.22.1<br/>Image encoding"]
        urlencoding["urlencoding 2.1.3<br/>URL encoding"]
    end
    
    subgraph "Provider Integration"
        reqwest_tls["reqwest with rustls<br/>HTTPS connections"]
        bedrock_auth["BedrockClient<br/>HMAC authentication"]
        vertexai_auth["VertexAIClient<br/>OAuth2 tokens"]
    end
    
    rustls_core --> native_certs
    rustls_core --> webpki
    webpki --> ring
    
    hmac_lib --> sha2_lib
    sha2_lib --> aws_signing
    
    reqwest_tls --> rustls_core
    bedrock_auth --> hmac_lib
    
    base64_lib --> reqwest_tls
```

**Security Features:**

| Component | Library | Purpose | Usage |
|-----------|---------|---------|-------|
| HTTPS | `rustls` | TLS encryption | All LLM provider API calls |
| Certificate validation | `rustls-native-certs` | System trust store | Certificate verification |
| AWS signing | `hmac` + `sha2` | Bedrock authentication | AWS Signature V4 |
| Image encoding | `base64` | Vision model input | Base64-encoded images |
| URL safety | `urlencoding` | Path encoding | File paths in URLs |

**Sources:** [Cargo.toml:72-75,42,51,33,53](), [src/client/bedrock.rs:1-100]()

---

## Utility and Helper Dependencies

Various specialized libraries provide utility functionality.

### Utility Dependencies Table

| Category | Library | Version | Purpose |
|----------|---------|---------|---------|
| **Error Handling** | `anyhow` | 1.0.98 | Flexible error types with context |
| **Logging** | `log` | 0.4.27 | Logging facade |
| | `simplelog` | 0.12.2 | Simple logging implementation |
| **Text Processing** | `fancy-regex` | 0.14.0 | Advanced regex with lookahead |
| | `unicode-segmentation` | 1.12.0 | Grapheme and word boundaries |
| | `shell-words` | 1.1.0 | Shell command parsing |
| **File System** | `dirs` | 6.0.0 | Standard directories (config, data) |
| | `path-absolutize` | 3.1.1 | Path canonicalization |
| | `walkdir` | 2.5.0 | Recursive directory traversal |
| **Time** | `chrono` | 0.4.41 | Date and time handling |
| | `time` | 0.3.41 | Time formatting macros |
| **System** | `which` | 8.0.0 | Executable path lookup |
| | `os_info` | 3.12.0 | OS detection and info |
| | `sys-locale` | 0.3.2 | System locale detection |
| **Clipboard** | `arboard` | 3.6.0 | Cross-platform clipboard |
| **Terminal** | `is-terminal` | 0.4.16 | TTY detection |
| | `terminal-colorsaurus` | 0.4.8 | Terminal color capabilities |

### Error Handling Pattern

```mermaid
graph LR
    result["Result<T>"]
    anyhow_error["anyhow::Error"]
    context["context method"]
    bail["bail! macro"]
    
    result -->|"?"| anyhow_error
    anyhow_error --> context
    anyhow_error --> bail
```

**Error Handling Example:**

```rust
use anyhow::{Context, Result, bail};

fn load_config() -> Result<Config> {
    let path = config_path()
        .context("Failed to determine config path")?;
    
    let contents = std::fs::read_to_string(&path)
        .context("Failed to read config file")?;
    
    if contents.is_empty() {
        bail!("Config file is empty");
    }
    
    serde_yaml::from_str(&contents)
        .context("Failed to parse YAML")
}
```

**Sources:** [Cargo.toml:14-70](), [src/config/mod.rs:1-50]()

---

## Build Configuration and Optimization

AIChat uses specific build settings for release optimization.

### Release Profile

```toml
[profile.release]
lto = true          # Link-time optimization
strip = true        # Strip debug symbols
opt-level = "z"     # Optimize for binary size
```

### Platform-Specific Dependencies

```toml
[target.'cfg(target_os = "macos")'.dependencies]
crossterm = { version = "0.28.1", features = ["use-dev-tty"] }

[target.'cfg(target_os = "linux")'.dependencies]
arboard = { version = "3.6.0", features = ["wayland-data-control"] }

[target.'cfg(not(any(target_os = "linux", ...)))'.dependencies]
arboard = { version = "3.6.0", default-features = false }
```

**Platform Optimizations:**

| Platform | Optimization | Reason |
|----------|-------------|--------|
| macOS | `use-dev-tty` feature | Better terminal control |
| Linux | `wayland-data-control` | Wayland clipboard support |
| Windows | Default features | Standard Windows APIs |

**Sources:** [Cargo.toml:95-99,82-89]()

---

## Dependency Update Strategy

AIChat follows semantic versioning and maintains compatibility with stable dependency versions:

1. **Major dependencies** (tokio, reqwest, serde): Updated cautiously with thorough testing
2. **Provider-specific libs** (aws-smithy-eventstream): Updated to support new provider features
3. **Utility libraries**: Updated regularly for bug fixes and improvements
4. **Security patches**: Applied immediately for all dependencies

**Dependency Audit:**
```bash
# Check for security vulnerabilities
cargo audit

# Update dependencies within semantic version constraints
cargo update

# Check outdated dependencies
cargo outdated
```

**Sources:** [Cargo.toml:1-99]()

---

## Client System Architecture

The client system is the foundation for integrating LLM providers. All providers implement a common `Client` trait that defines standard operations.

### Client Trait Overview

The `Client` trait defines the interface all provider implementations must follow:

```mermaid
graph TB
    ClientTrait["pub trait Client<br/>src/client/common.rs:38"]
    
    subgraph "Core API Methods"
        ChatComp["chat_completions<br/>Input -> ChatCompletionsOutput"]
        ChatStream["chat_completions_streaming<br/>Input, SseHandler"]
        Embeddings["embeddings<br/>EmbeddingsData -> Vec&lt;Vec&lt;f32&gt;&gt;"]
        Rerank["rerank<br/>RerankData -> RerankOutput"]
    end
    
    subgraph "Internal Implementations"
        ChatInner["chat_completions_inner<br/>ReqwestClient, ChatCompletionsData"]
        StreamInner["chat_completions_streaming_inner<br/>ReqwestClient, SseHandler, ChatCompletionsData"]
        EmbedInner["embeddings_inner<br/>ReqwestClient, EmbeddingsData"]
        RerankInner["rerank_inner<br/>ReqwestClient, RerankData"]
    end
    
    subgraph "Request Building"
        BuildClient["build_client -> ReqwestClient<br/>line 51"]
        PatchReq["patch_request_data<br/>line 160"]
        ReqBuilder["request_builder -> RequestBuilder<br/>line 151"]
    end
    
    subgraph "Metadata Accessors"
        GlobalCfg["global_config -> GlobalConfig"]
        ExtraCfg["extra_config -> ExtraConfig"]
        PatchCfg["patch_config -> RequestPatch"]
        Name["name -> &str"]
        Model["model -> &Model"]
        ModelMut["model_mut -> &mut Model"]
    end
    
    ClientTrait --> ChatComp
    ClientTrait --> ChatStream
    ClientTrait --> Embeddings
    ClientTrait --> Rerank
    
    ChatComp --> ChatInner
    ChatStream --> StreamInner
    Embeddings --> EmbedInner
    Rerank --> RerankInner
    
    ClientTrait --> BuildClient
    ClientTrait --> PatchReq
    ClientTrait --> ReqBuilder
    
    ClientTrait --> GlobalCfg
    ClientTrait --> ExtraCfg
    ClientTrait --> PatchCfg
    ClientTrait --> Name
    ClientTrait --> Model
    ClientTrait --> ModelMut
```

**Sources:** [src/client/common.rs:38-192]()

### Client Registration System

AIChat uses a macro-based registration system (`register_client!`) to register providers at compile time. The macro generates:

- `ClientConfig` enum with variants for each provider
- `create_client_config()` function to interactively create configurations
- `list_client_types()` function to enumerate available providers

```mermaid
graph TD
    RegMacro["register_client! macro<br/>src/client/macros.rs"]
    
    subgraph "Client Implementations"
        OpenAI["src/client/openai.rs<br/>OpenAIClient"]
        OpenAICompat["src/client/openai_compatible.rs<br/>OpenAICompatibleClient"]
        Gemini["src/client/gemini.rs<br/>GeminiClient"]
        Claude["src/client/claude.rs<br/>ClaudeClient"]
        Cohere["src/client/cohere.rs<br/>CohereClient"]
        Azure["src/client/azure_openai.rs<br/>AzureOpenAIClient"]
        Vertex["src/client/vertexai.rs<br/>VertexAIClient"]
        Bedrock["src/client/bedrock.rs<br/>BedrockClient"]
    end
    
    subgraph "Generated Types"
        ConfigEnum["ClientConfig enum<br/>OpenAIConfig variant<br/>GeminiConfig variant<br/>..."]
        CreateFn["create_client_config<br/>async fn"]
        ListProviders["list_client_types<br/>fn -> Vec&lt;&str&gt;"]
    end
    
    RegMacro --> OpenAI
    RegMacro --> OpenAICompat
    RegMacro --> Gemini
    RegMacro --> Claude
    RegMacro --> Cohere
    RegMacro --> Azure
    RegMacro --> Vertex
    RegMacro --> Bedrock
    
    OpenAI --> ConfigEnum
    OpenAICompat --> ConfigEnum
    Gemini --> ConfigEnum
    Claude --> ConfigEnum
    Cohere --> ConfigEnum
    Azure --> ConfigEnum
    Vertex --> ConfigEnum
    Bedrock --> ConfigEnum
    
    ConfigEnum --> CreateFn
    ConfigEnum --> ListProviders
```

Registration syntax in practice:

```rust
// src/client/mod.rs
register_client!(
    (openai, "openai", OpenAIConfig, OpenAIClient),
    (gemini, "gemini", GeminiConfig, GeminiClient),
    (claude, "claude", ClaudeConfig, ClaudeClient),
    // ... more providers
);
```

Each tuple contains:
1. **Module name** - Rust module identifier (e.g., `openai`)
2. **String identifier** - User-facing name (e.g., `"openai"`)
3. **Config struct** - Configuration type (e.g., `OpenAIConfig`)
4. **Client struct** - Implementation type (e.g., `OpenAIClient`)

**Sources:** [src/client/common.rs:1-677]()

---

## Adding a New LLM Provider

There are two approaches to adding a new provider:

### Approach 1: OpenAI-Compatible Provider

If the provider uses an OpenAI-compatible API, simply add it to the `OPENAI_COMPATIBLE_PROVIDERS` list:

```mermaid
graph TD
    AddProvider["Add to OPENAI_COMPATIBLE_PROVIDERS"]
    DefineEntry["Define tuple:<br/>(name, api_base_url)"]
    UpdateModels["Add models to models.yaml<br/>under provider name"]
    Test["Test with aichat --list-models"]
    
    AddProvider --> DefineEntry
    DefineEntry --> UpdateModels
    UpdateModels --> Test
```

Example entry in [src/client/mod.rs:36-62]():

```rust
pub const OPENAI_COMPATIBLE_PROVIDERS: [(&str, &str); 18] = [
    ("groq", "https://api.groq.com/openai/v1"),
    ("deepseek", "https://api.deepseek.com"),
    // Add your provider here
];
```

This approach requires no Rust code - just add the provider name and API base URL, then define models in `models.yaml`.

**Sources:** [src/client/mod.rs:36-62]()

### Approach 2: Native Provider Implementation

For providers with unique APIs (non-OpenAI-compatible), implement a native client:

```mermaid
graph TB
    Step1["1. Create module<br/>src/client/provider_name.rs"]
    Step2["2. Define Config struct<br/>ProviderNameConfig"]
    Step3["3. Define Client struct<br/>ProviderNameClient"]
    Step4["4. Implement Client trait"]
    Step5["5. Add to register_client! macro"]
    Step6["6. Add models to models.yaml"]
    
    subgraph "Implement Client Trait Methods"
        ImplChat["chat_completions_inner"]
        ImplStream["chat_completions_streaming_inner"]
        ImplEmbed["embeddings_inner (optional)"]
        ImplRerank["rerank_inner (optional)"]
    end
    
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> ImplChat
    Step4 --> ImplStream
    Step4 --> ImplEmbed
    Step4 --> ImplRerank
    ImplChat --> Step5
    ImplStream --> Step5
    ImplEmbed --> Step5
    ImplRerank --> Step5
    Step5 --> Step6
```

**Sources:** [src/client/common.rs:38-192](), [src/client/mod.rs:15-34]()

### Implementation Template

Here's the structure for a new native provider:

**1. Configuration Struct**

```rust
#[derive(Debug, Clone, Deserialize, Default)]
pub struct MyProviderConfig {
    pub name: Option<String>,
    pub api_key: Option<String>,
    pub api_base: Option<String>,
    pub models: Vec<ModelData>,
    #[serde(default)]
    pub extra: ExtraConfig,
    #[serde(default)]
    pub patch: RequestPatch,
}
```

**2. Client Struct**

```rust
#[derive(Debug, Clone)]
pub struct MyProviderClient {
    global_config: GlobalConfig,
    config: MyProviderConfig,
    model: Model,
}
```

**3. Implement Client Trait**

The core methods to implement:

```rust
#[async_trait::async_trait]
impl Client for MyProviderClient {
    fn global_config(&self) -> &GlobalConfig {
        &self.global_config
    }

    fn extra_config(&self) -> Option<&ExtraConfig> {
        Some(&self.config.extra)
    }

    fn patch_config(&self) -> Option<&RequestPatch> {
        Some(&self.config.patch)
    }

    fn name(&self) -> &str {
        self.config.name.as_deref().unwrap_or(Self::NAME)
    }

    fn model(&self) -> &Model {
        &self.model
    }

    fn model_mut(&mut self) -> &mut Model {
        &mut self.model
    }

    async fn chat_completions_inner(
        &self,
        client: &ReqwestClient,
        data: ChatCompletionsData,
    ) -> Result<ChatCompletionsOutput> {
        // Build request
        let request_data = build_request_data(self, &data)?;
        let builder = self.request_builder(client, request_data);
        
        // Send request and parse response
        chat_completions(builder, &self.model).await
    }

    async fn chat_completions_streaming_inner(
        &self,
        client: &ReqwestClient,
        handler: &mut SseHandler,
        data: ChatCompletionsData,
    ) -> Result<()> {
        // Build request
        let request_data = build_request_data(self, &data)?;
        let builder = self.request_builder(client, request_data);
        
        // Stream response
        chat_completions_streaming(builder, handler, &self.model).await
    }
}
```

**4. Helper Functions**

Implement provider-specific request/response handling:

```rust
fn build_request_data(
    client: &MyProviderClient,
    data: &ChatCompletionsData,
) -> Result<RequestData> {
    let api_key = client.config.api_key.clone()
        .or_else(|| std::env::var("MY_PROVIDER_API_KEY").ok())
        .ok_or_else(|| anyhow!("Missing API key"))?;
    
    let url = format!("{}/chat/completions", 
        client.config.api_base.as_deref().unwrap_or("https://api.myprovider.com"));
    
    let body = json!({
        "model": client.model.name(),
        "messages": data.messages,
        "temperature": data.temperature,
        "stream": data.stream,
    });
    
    let mut request_data = RequestData::new(url, body);
    request_data.bearer_auth(api_key);
    
    Ok(request_data)
}
```

**5. Register the Client**

Add to [src/client/mod.rs:15-34]():

```rust
register_client!(
    // ... existing clients
    (myprovider, "myprovider", MyProviderConfig, MyProviderClient),
);
```

**Sources:** [src/client/common.rs:38-192](), [src/client/mod.rs:15-34]()

---

## Request Pipeline and Patching System

AIChat provides a sophisticated request patching system that allows modifying API requests at runtime without changing code.

### Request Flow

The request pipeline transforms high-level `Input` into provider-specific HTTP requests through multiple stages:

```mermaid
graph TD
    Input["Input<br/>src/config/input.rs"]
    PrepareData["Input::prepare_completion_data<br/>returns ChatCompletionsData"]
    BuildReq["Provider-specific<br/>build_request_data fn"]
    CreateReqData["RequestData::new<br/>url, headers, body"]
    
    subgraph "Patching Layers"
        ModelPatch["1. Model.patch<br/>from models.yaml"]
        ConfigPatch["2. RequestPatch<br/>from config.yaml"]
        EnvPatch["3. Env var patch<br/>AICHAT_PATCH_*"]
    end
    
    ApplyPatch["Client::patch_request_data<br/>line 160"]
    ApplyMethod["RequestData::apply_patch<br/>line 261"]
    IntoBuilder["RequestData::into_builder<br/>creates reqwest::RequestBuilder"]
    SendReq["HTTP POST request"]
    
    Input --> PrepareData
    PrepareData --> BuildReq
    BuildReq --> CreateReqData
    CreateReqData --> ApplyPatch
    
    ApplyPatch --> ModelPatch
    ModelPatch --> ConfigPatch
    ConfigPatch --> EnvPatch
    EnvPatch --> ApplyMethod
    
    ApplyMethod --> IntoBuilder
    IntoBuilder --> SendReq
```

**Sources:** [src/client/common.rs:151-192](), [src/client/common.rs:215-278]()

### RequestData Structure

The `RequestData` struct ([src/client/common.rs:215-278]()) encapsulates all HTTP request components:

```rust
pub struct RequestData {
    pub url: String,                          // API endpoint
    pub headers: IndexMap<String, String>,    // HTTP headers
    pub body: Value,                          // JSON request body
}
```

**Key Methods:**

| Method | Purpose | Line |
|--------|---------|------|
| `RequestData::new(url, body)` | Create new request with URL and JSON body | 222 |
| `bearer_auth(token)` | Add `Authorization: Bearer {token}` header | 233 |
| `header(key, value)` | Add custom HTTP header | 241 |
| `apply_patch(patch)` | Apply JSON merge patch to modify request | 261 |
| `into_builder(client)` | Convert to `reqwest::RequestBuilder` | 249 |

The `apply_patch` method supports three patch operations:
- **URL override**: `{"url": "https://..."}`
- **Body merge**: `{"body": {...}}` - uses JSON merge patch
- **Header modification**: `{"headers": {"X-Custom": "value"}}` or `{"headers": {"Remove": null}}`

**Sources:** [src/client/common.rs:215-278]()

### Patching Mechanism

The patching system uses JSON merge patches and supports three levels:

**Level 1: Model-specific patches** (in `models.yaml`):

```yaml
- provider: myprovider
  models:
  - name: my-model
    patch:
      body:
        extra_param: value
```

**Level 2: Configuration patches** (in `config.yaml`):

```yaml
clients:
- type: myprovider
  patch:
    chat_completions:
      ".*":  # regex pattern matching model names
        body:
          custom_field: value
```

**Level 3: Environment variable patches**:

```bash
export AICHAT_PATCH_MYPROVIDER_CHAT_COMPLETIONS='{"body": {"field": "value"}}'
```

The `patch_request_data` method in [src/client/common.rs:160-191]() applies patches in priority order.

**Sources:** [src/client/common.rs:160-191](), [src/client/common.rs:261-277]()

---

## Creating Custom Functions

Custom functions extend agent capabilities by allowing them to execute external tools and scripts. Functions are declared in JSON files and executed as external processes.

### Function Declaration Format

Functions are defined in `~/.config/aichat/functions.json` or agent-specific JSON files:

```json
{
  "declarations": [
    {
      "name": "execute_command",
      "description": "Execute a shell command and return output",
      "parameters": {
        "type": "object",
        "properties": {
          "command": {
            "type": "string",
            "description": "The shell command to execute"
          }
        },
        "required": ["command"]
      },
      "agent": false
    }
  ]
}
```

The declaration follows OpenAI's function calling schema with an additional `agent` field:
- `agent: false` - Standalone function (executable name matches `name` field)
- `agent: true` - Agent-specific function (executable is agent name, receives function name as argument)

**Sources:** See [Function Calling and Tool Execution](#8.3) for detailed function execution details.

### Function Implementation Types

Function execution differs based on the `agent` field in the declaration:

```mermaid
graph TB
    LLMCall["LLM generates ToolCall<br/>name + JSON args"]
    EvalTool["eval_tool_calls<br/>src/function.rs"]
    CheckAgent{"agent field<br/>in declaration?"}
    
    subgraph "Standalone Functions"
        StandaloneExec["run_llm_function<br/>executable: function_name"]
        StandaloneEnv["Environment:<br/>LLM_OUTPUT=/tmp/file<br/>STDIN: JSON args"]
        StandaloneSearch["Search paths:<br/>1. ~/.config/aichat/functions/<br/>2. PATH"]
    end
    
    subgraph "Agent Functions"
        AgentExec["run_llm_function<br/>executable: agent_name<br/>arg1: function_name"]
        AgentEnv["Environment:<br/>LLM_OUTPUT=/tmp/file<br/>LLM_AGENT_VAR_*=value<br/>STDIN: JSON args"]
        AgentSearch["Search paths:<br/>1. ~/.config/aichat/functions/<br/>2. PATH"]
    end
    
    LLMCall --> EvalTool
    EvalTool --> CheckAgent
    CheckAgent -->|"agent: false"| StandaloneExec
    CheckAgent -->|"agent: true"| AgentExec
    
    StandaloneExec --> StandaloneEnv
    StandaloneExec --> StandaloneSearch
    AgentExec --> AgentEnv
    AgentExec --> AgentSearch
```

**Sources:** See [Function Calling and Tool Execution](#8.3) for the `run_llm_function` implementation.

### Function Implementation Script

A function implementation is an executable (script or binary) in your `PATH` or `~/.config/aichat/functions/` directory.

**Standalone function** (`execute_command`):

```bash
#!/usr/bin/env bash
# File: ~/.config/aichat/functions/execute_command

# Read JSON arguments from stdin
read -r json_args

# Parse command argument
command=$(echo "$json_args" | jq -r '.command')

# Execute and capture output
output=$(eval "$command" 2>&1)

# Write result to LLM_OUTPUT file
echo "$output" > "$LLM_OUTPUT"
```

**Agent-specific function** (`myagent execute_task`):

```bash
#!/usr/bin/env bash
# File: ~/.config/aichat/functions/myagent

# Agent variables available as environment variables
echo "Agent workspace: $LLM_AGENT_VAR_WORKSPACE"

# Read function name and args
function_name="$1"
shift
read -r json_args

case "$function_name" in
  execute_task)
    task=$(echo "$json_args" | jq -r '.task')
    # ... implementation ...
    echo "Result" > "$LLM_OUTPUT"
    ;;
  *)
    echo "Unknown function: $function_name" >&2
    exit 1
    ;;
esac
```

The function receives:
- **STDIN**: JSON object with function arguments
- **Environment**:
  - `LLM_OUTPUT`: Path to temporary file where function writes output
  - `LLM_AGENT_VAR_*`: Agent variables (for agent functions)
- **Arguments**: Function name (for agent functions)

**Sources:** See [Function Calling and Tool Execution](#10.1) for execution details.

---

## Custom Document Loaders for RAG

The RAG system supports extending document loading capabilities through the `DocumentLoader` trait. This allows adding support for new file formats and data sources.

### Document Loader Architecture

```mermaid
graph TB
    RagLoad["Rag::sync<br/>src/rag/mod.rs"]
    CreateLoader["create_loader<br/>src/rag/loader.rs"]
    
    subgraph "Built-in Loaders"
        FileLoader["FileSystemLoader<br/>local files"]
        URLLoader["UrlLoader<br/>HTTP/HTTPS"]
        GitLoader["GitLoader<br/>git:// protocol"]
        GlobLoader["GlobLoader<br/>glob:// patterns"]
    end
    
    subgraph "Loader Trait"
        LoaderTrait["pub trait DocumentLoader"]
        FetchMethod["fetch<br/>source -> Vec&lt;Document&gt;"]
        IsMatchMethod["is_match<br/>check if source supported"]
    end
    
    RagLoad --> CreateLoader
    CreateLoader --> FileLoader
    CreateLoader --> URLLoader
    CreateLoader --> GitLoader
    CreateLoader --> GlobLoader
    
    FileLoader -.implements.-> LoaderTrait
    URLLoader -.implements.-> LoaderTrait
    GitLoader -.implements.-> LoaderTrait
    GlobLoader -.implements.-> LoaderTrait
    
    LoaderTrait --> FetchMethod
    LoaderTrait --> IsMatchMethod
```

### Implementing a Custom Loader

To add support for a new source type (e.g., database, cloud storage):

**Step 1: Create Loader Struct**

```rust
// src/rag/loader.rs or your custom module
pub struct DatabaseLoader {
    connection_string: String,
}

impl DatabaseLoader {
    pub fn new(connection_string: String) -> Self {
        Self { connection_string }
    }
}
```

**Step 2: Implement DocumentLoader Trait**

```rust
use async_trait::async_trait;

#[async_trait]
impl DocumentLoader for DatabaseLoader {
    fn is_match(&self, source: &str) -> bool {
        // Check if source uses your protocol
        source.starts_with("db://") || source.starts_with("database://")
    }
    
    async fn fetch(&self, source: &str) -> Result<Vec<Document>> {
        // Parse connection string and query
        let query = extract_query_from_source(source)?;
        
        // Connect to database
        let client = connect_to_db(&self.connection_string).await?;
        
        // Fetch documents
        let rows = client.query(&query).await?;
        
        // Convert to Document structs
        let documents = rows.into_iter().map(|row| {
            Document {
                path: format!("db://{}", row.id),
                content: row.content,
                metadata: HashMap::new(),
            }
        }).collect();
        
        Ok(documents)
    }
}
```

**Step 3: Register Loader**

Add to the `create_loader` function in `src/rag/loader.rs`:

```rust
pub fn create_loader(source: &str) -> Box<dyn DocumentLoader> {
    if source.starts_with("db://") {
        Box::new(DatabaseLoader::new(
            std::env::var("DATABASE_URL").unwrap()
        ))
    } else if source.starts_with("http://") || source.starts_with("https://") {
        Box::new(UrlLoader)
    } else if source.starts_with("git://") {
        Box::new(GitLoader)
    } // ... other loaders
    else {
        Box::new(FileSystemLoader)
    }
}
```

### Document Structure

The `Document` type returned by loaders:

```rust
pub struct Document {
    pub path: String,          // Unique identifier
    pub content: String,       // Text content to index
    pub metadata: HashMap<String, String>,  // Optional metadata
}
```

Documents are processed through:
1. **Text splitting** - `Splitter` breaks into chunks
2. **Embedding** - LLM embedding model vectorizes chunks
3. **Indexing** - Dual indexing (HNSW vector index + BM25 keyword index)

### Supported Sources by Default

| Source Type | Protocol | Loader | Example |
|-------------|----------|--------|---------|
| Local files | File paths | `FileSystemLoader` | `/path/to/file.txt` |
| HTTP/HTTPS | `http://`, `https://` | `UrlLoader` | `https://example.com/doc.html` |
| Git repositories | `git://` | `GitLoader` | `git://github.com/user/repo` |
| Glob patterns | `glob://` | `GlobLoader` | `glob://**/*.md` |

**Sources:** See [RAG System](#9) for complete RAG architecture.

---

## Development Workflow

### Building the Project

```bash
# Clone repository
git clone https://github.com/sigoden/aichat.git
cd aichat

# Build in development mode
cargo build

# Build optimized release
cargo build --release

# Run without installing
cargo run -- --help
```

**Sources:** [Cargo.toml:1-99]()

### Key Dependencies

The project uses these major dependencies ([Cargo.toml:13-70]()):

| Crate | Version | Purpose |
|-------|---------|---------|
| `clap` | 4.4.8 | CLI argument parsing with derive macros |
| `reqwest` | 0.12.0 | Async HTTP client for API calls |
| `reqwest-eventsource` | 0.6.0 | Server-Sent Events (SSE) streaming |
| `reedline` | 0.40.0 | Advanced REPL with history and completion |
| `tokio` | 1.34.0 | Async runtime with multi-threading |
| `serde`/`serde_json`/`serde_yaml` | Latest | Serialization/deserialization |
| `syntect` | 5.0.0 | Syntax highlighting for code blocks |
| `hnsw_rs` | 0.3.0 | HNSW vector similarity search (RAG) |
| `bm25` | 2.0.1 | BM25 keyword search (RAG) |
| `hyper`/`hyper-util` | 1.0 | HTTP server foundation |
| `async-trait` | 0.1.74 | Async trait method support |

**Sources:** [Cargo.toml:13-76]()

### Adding Dependencies

When adding new functionality:

1. Add crate to `Cargo.toml`:
   ```toml
   [dependencies]
   my-crate = "1.0"
   ```

2. Use feature flags for optional dependencies:
   ```toml
   [dependencies]
   optional-crate = { version = "1.0", optional = true }
   
   [features]
   my-feature = ["optional-crate"]
   ```

### Testing

```bash
# Run all tests
cargo test

# Run specific test
cargo test test_name

# Run with logging
RUST_LOG=debug cargo test test_name -- --nocapture
```

### Debugging

Enable debug logging to trace execution:

```bash
# Set log level for entire crate
export RUST_LOG=aichat=debug

# Module-specific logging
export RUST_LOG=aichat::client=debug,aichat::rag=debug

# Trace level for verbose output
export RUST_LOG=aichat::function=trace

# Run with logging
cargo run -- [args]
```

The codebase uses the `log` crate with `debug!()` and `trace!()` macros. Key instrumented areas:

**Client Requests:**
- Request data logged at [src/client/common.rs:251]() before sending
- Response parsing and error handling

**Configuration:**
- Config file loading and validation
- State transitions (Role/Session/Agent/RAG switching)

**Function Execution:**
- Tool call evaluation and results
- External process execution

**RAG Operations:**
- Document loading and splitting
- Embedding generation
- Index queries and results

Use `RUST_BACKTRACE=1` for stack traces on errors:

```bash
RUST_BACKTRACE=1 cargo run -- [args]
```

**Sources:** [Cargo.toml:39-40](), [src/client/common.rs:251]()

---

## Contributing Guidelines

### Code Organization

Follow these patterns when adding new code:

1. **Client implementations** go in `src/client/provider_name.rs`
2. **Configuration types** are defined in provider modules
3. **Shared utilities** go in `src/utils/`
4. **Model definitions** go in `models.yaml`, not code

### Error Handling

The codebase uses `anyhow::Result` for error handling:

```rust
use anyhow::{bail, Context, Result};

fn my_function() -> Result<T> {
    let value = operation()
        .context("Failed to perform operation")?;
    
    if !value.is_valid() {
        bail!("Invalid value");
    }
    
    Ok(value)
}
```

Use `.context()` to add context to errors and `bail!()` for immediate error returns.

**Sources:** [src/client/common.rs:10]()

### Async/Await Patterns

All LLM client methods are async. Use the `async-trait` crate for trait implementations:

```rust
#[async_trait::async_trait]
impl Client for MyClient {
    async fn chat_completions_inner(
        &self,
        client: &ReqwestClient,
        data: ChatCompletionsData,
    ) -> Result<ChatCompletionsOutput> {
        // Implementation
    }
}
```

**Sources:** [src/client/common.rs:37]()

### Model Catalog Updates

When adding models to `models.yaml`, include:

```yaml
- provider: provider-name
  models:
  - name: model-name
    max_input_tokens: 128000
    max_output_tokens: 4096
    supports_vision: false  # or true
    input_price: 0.0
    output_price: 0.0
```

For vision models, set `supports_vision: true`. For embedding models, set `type: "embedding"`.

---

## Common Extension Patterns

### Adding a Configuration Option

1. Add field to relevant config struct with `#[serde(default)]`
2. Update config schema documentation
3. Add handling in the code that uses the config
4. Update `config-example.yaml` with the new option

### Adding a REPL Command

1. Add command definition in `src/repl/mod.rs`
2. Implement handler function
3. Add to command dispatcher
4. Update help text

### Adding Model Capabilities

If adding a new capability (e.g., audio support):

1. Add capability flag to `Model` struct
2. Update `models.yaml` schema
3. Add handling in input preparation
4. Update client implementations to support it

**Sources:** See [Model Selection and Management](#5.3) for model capabilities.

---

This guide covers the essential patterns for extending AIChat. For specific implementation details, refer to existing provider implementations in `src/client/` as examples.