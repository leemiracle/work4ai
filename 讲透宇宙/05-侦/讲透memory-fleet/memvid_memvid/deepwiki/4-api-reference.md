<!-- source: DeepWiki mcp.deepwiki.com · repo memvid/memvid · page 4 API Reference · fetched 2026-11-19 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Cargo.lock](Cargo.lock)
- [README.md](README.md)
- [src/memvid/search/api.rs](src/memvid/search/api.rs)
- [src/types/search.rs](src/types/search.rs)

</details>



## Purpose and Scope

This page provides a comprehensive reference for all interfaces available to interact with Memvid across different programming languages and environments. It covers the four primary interfaces: the Command Line Interface (CLI), Rust API, Node.js SDK, and Python SDK.

For detailed documentation of each interface, see:
- [Command Line Interface](#4.1) - Complete CLI command reference
- [Rust API](#4.2) - Native Rust library API
- [Node.js SDK](#4.3) - TypeScript/JavaScript bindings
- [Python SDK](#4.4) - Python bindings

For conceptual information about Memvid's design, see [Core Concepts](#3). For architectural details about how these interfaces work internally, see [Architecture](#5).

---

## Available Interfaces Overview

Memvid provides four distinct interfaces, all of which interact with the same `.mv2` file format and share the same underlying `memvid-core` Rust implementation:

| Interface | Package Name | Distribution | Primary Use Case |
|-----------|--------------|--------------|------------------|
| **Rust API** | `memvid-core` | [crates.io](https://crates.io/crates/memvid-core) | Direct integration, maximum performance, feature control |
| **CLI** | `memvid-cli` | [npm](https://www.npmjs.com/package/memvid-cli) | Shell scripting, ad-hoc operations, CI/CD |
| **Node.js SDK** | `@memvid/sdk` | [npm](https://www.npmjs.com/package/@memvid/sdk) | JavaScript/TypeScript applications, web services |
| **Python SDK** | `memvid-sdk` | [PyPI](https://pypi.org/project/memvid-sdk/) | Python applications, data science, ML pipelines |

All interfaces support the same core operations and feature set, with language-specific idioms and conventions.

Sources: [README.md:118-128]()

---

## Interface Architecture

The following diagram shows how the four interfaces relate to the core Rust implementation and the `.mv2` file format:

```mermaid
graph TB
    subgraph "Application Layer"
        CLI["memvid-cli<br/>(Node.js CLI wrapper)"]
        NodeApp["Node.js Application<br/>@memvid/sdk"]
        PythonApp["Python Application<br/>memvid-sdk"]
        RustApp["Rust Application<br/>memvid-core"]
    end
    
    subgraph "Binding Layer"
        NodeBindings["Node.js Native Bindings<br/>(napi-rs)"]
        PythonBindings["Python Native Bindings<br/>(PyO3)"]
    end
    
    subgraph "Core Layer"
        MemvidCore["memvid-core<br/>Rust Implementation"]
        MemvidStruct["Memvid struct"]
        PutOptions["PutOptions"]
        SearchRequest["SearchRequest"]
    end
    
    subgraph "Storage Layer"
        MV2["knowledge.mv2<br/>Single-file storage"]
    end
    
    CLI --> NodeBindings
    NodeApp --> NodeBindings
    PythonApp --> PythonBindings
    RustApp --> MemvidCore
    
    NodeBindings --> MemvidCore
    PythonBindings --> MemvidCore
    
    MemvidCore --> MemvidStruct
    MemvidCore --> PutOptions
    MemvidCore --> SearchRequest
    
    MemvidStruct --> MV2
    
    style MemvidCore fill:#f9f9f9
    style MV2 fill:#f9f9f9
```

Sources: [README.md:118-128]()

---

## Core Operations

All Memvid interfaces support the same fundamental operations. The table below maps conceptual operations to their representations across different interfaces:

| Operation | Rust API | CLI Command | Description |
|-----------|----------|-------------|-------------|
| **Create Memory** | `Memvid::create(path)` | `memvid create <file>` | Initialize a new `.mv2` file |
| **Open Memory** | `Memvid::open(path)` | Implicit in commands | Open an existing `.mv2` file |
| **Add Content** | `put_bytes_with_options(data, opts)` | `memvid put <file> [options]` | Append content to memory |
| **Search** | `search(SearchRequest)` | `memvid find <query>` | Full-text or vector search |
| **Query with LLM** | `search(...)` + external LLM | `memvid ask <query>` | RAG-style question answering |
| **Commit** | `commit()` | Automatic after commands | Persist changes to disk |
| **Get Stats** | `stats()` | `memvid stats <file>` | Retrieve memory statistics |
| **Timeline** | `timeline()` | N/A | Access memory evolution over time |

### Common Operation Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant API as "Memvid API"
    participant WAL as "Write-Ahead Log"
    participant MV2 as ".mv2 File"
    
    App->>API: "create() or open()"
    API->>MV2: "Read header + indexes"
    MV2-->>API: "Memory state"
    
    App->>API: "put_bytes_with_options()"
    API->>WAL: "Write frame to WAL"
    WAL-->>API: "WAL offset"
    
    App->>API: "commit()"
    API->>MV2: "Flush WAL to segments"
    API->>MV2: "Update indexes"
    MV2-->>API: "Commit success"
    
    App->>API: "search(SearchRequest)"
    API->>MV2: "Query indexes"
    MV2-->>API: "Search results"
    API-->>App: "SearchResponse"
```

Sources: [src/memvid/search/api.rs:18-19](), [src/types/search.rs:40-75]()

---

## Core Data Structures

### PutOptions

`PutOptions` configures how content is added to memory. Available across all interfaces. For details, see [Rust API](#4.2).

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `title` | `String` | Human-readable title | `"Meeting Notes"` |
| `uri` | `String` | Unique resource identifier | `"mv2://meetings/2024-01-15"` |
| `tags` | `Map<String, String>` | Key-value metadata | `{"project": "alpha"}` |
| `timestamp` | `Option<i64>` | Unix timestamp override | `1705334400` |
| `embedding` | `Option<Vec<f32>>` | Pre-computed vector embedding | `[0.1, 0.2, ...]` |

### SearchRequest

`SearchRequest` defines search parameters. This struct is central to performing searches across all interfaces. For details, see [Rust API](#4.2).

| Field | Type | Description | Default |
|-------|------|-------------|---------|
| `query` | `String` | Search query text | Required |
| `top_k` | `usize` | Maximum results to return | `10` |
| `snippet_chars` | `usize` | Number of characters to capture around matches. | `200` |
| `uri` | `Option<String>` | Restrict search to a specific URI. | `None` |
| `scope` | `Option<String>` | Restrict search to a named scope/collection. | `None` |
| `cursor` | `Option<String>` | Pagination cursor. | `None` |
| `temporal` | `Option<TemporalFilter>` | Temporal filter for date-based queries (requires `temporal_track` feature). | `None` |
| `as_of_frame` | `Option<FrameId>` | Replay: Filter to frames with id <= `as_of_frame` (time-travel view). | `None` |
| `as_of_ts` | `Option<i64>` | Replay: Filter to frames with timestamp <= `as_of_ts` (time-travel view). | `None` |
| `no_sketch` | `bool` | Disable sketch pre-filtering for this query. | `false` |
| `acl_context` | `Option<AclContext>` | Optional caller identity context used for ACL filtering. | `None` |
| `acl_enforcement_mode` | `AclEnforcementMode` | ACL evaluation mode (`audit` or `enforce`). | `AclEnforcementMode::Audit` |

Sources: [src/types/search.rs:40-75]()

### SearchResponse

`SearchResponse` contains search results. For details, see [Rust API](#4.2).

| Field | Type | Description |
|-------|------|-------------|
| `query` | `String` | Query echoed back for clients. |
| `elapsed_ms` | `u128` | Milliseconds spent satisfying the request. |
| `total_hits` | `usize` | Total hits found (without pagination applied). |
| `params` | `SearchParams` | Parameters used for this request, including cursors. |
| `hits` | `Vec<SearchHit>` | Ranked hits. |
| `context` | `String` | Concatenated snippets or context paragraphs. |
| `next_cursor` | `Option<String>` | Cursor for fetching the next page, if any. |
| `engine` | `SearchEngineKind` | Engine responsible for the search. |

Sources: [src/types/search.rs:174-192]()

### SearchHit

Each `SearchHit` represents a matching document. For details, see [Rust API](#4.2).

| Field | Type | Description |
|-------|------|-------------|
| `rank` | `usize` | Rank of the hit in the search results. |
| `frame_id` | `FrameId` | Unique identifier of the Smart Frame. |
| `uri` | `String` | URI of the document. |
| `title` | `Option<String>` | Title of the document. |
| `range` | `(usize, usize)` | Byte range of the hit within the document text. |
| `text` | `String` | Content snippet of the hit. |
| `matches` | `usize` | Number of matches found within the snippet. |
| `chunk_range` | `Option<(usize, usize)>` | Byte range of the chunk containing the hit. |
| `chunk_text` | `Option<String>` | Full text of the chunk containing the hit. |
| `score` | `Option<f32>` | Relevance score of the hit. |
| `metadata` | `Option<SearchHitMetadata>` | Optional per-hit metadata. |

Sources: [src/types/search.rs:78-96]()

---

## Feature-Gated Capabilities

Memvid uses Rust feature flags to enable optional capabilities. These features are compiled into the `memvid-core` library and exposed through the various SDKs and CLI.

| Feature Flag | Capability | API Methods | CLI Commands | Cargo Dependency Impact |
|--------------|------------|-------------|--------------|------------------------|
| `lex` | Full-text search (BM25) | `Memvid::enable_lex()`, `Memvid::search_lex()`, `Memvid::find()` | `memvid find` | Adds Tantivy (~10MB) |
| `vec` | Vector similarity search | `Memvid::enable_vec()`, `Memvid::set_vec_model()`, `Memvid::search_vec()` | `memvid find --mode vec` | Adds HNSW + ONNX (~50MB) |
| `pdf_extract` | PDF text extraction | `put_pdf()` | `memvid put --pdf` | Adds PDF parser (~5MB) |
| `clip` | Image embeddings | `Memvid::enable_clip()`, `Memvid::search_clip()` | `memvid put --image`, `memvid find --mode clip` | Adds CLIP model (~100MB) |
| `whisper` | Audio transcription | `put_audio()` | `memvid put --audio` | Adds Whisper model (~500MB) |
| `temporal_track` | Natural date parsing | `SearchRequest.temporal` | `memvid find --date "last week"` | Adds chrono-english (~1MB) |
| `parallel_segments` | Multi-threaded ingestion | Automatic parallelization | Automatic | Adds rayon (~1MB) |
| `encryption` | Encrypted `.mv2e` files | `create_encrypted()`, `open_encrypted()` | `memvid create --encrypt` | Adds encryption (~2MB) |

### Feature Combinations

Default features (enabled without configuration):
```toml
features = ["lex", "pdf_extract"]
```

Recommended for RAG applications:
```toml
features = ["lex", "vec", "temporal_track"]
```

Recommended for multi-modal applications:
```toml
features = ["lex", "vec", "pdf_extract", "clip", "whisper"]
```

Minimal build (no search):
```toml
default-features = false
```

Sources: [README.md:147-170](), [src/memvid/search/api.rs:19-179]()

---

## Interface Comparison

### Operation Mapping Across Interfaces

```mermaid
graph LR
    subgraph "Rust API"
        R1["Memvid::create()"]
        R2["put_bytes_with_options()"]
        R3["search(SearchRequest)"]
        R4["commit()"]
        R5["enable_lex()"]
        R6["enable_vec()"]
        R7["enable_clip()"]
    end
    
    subgraph "CLI Commands"
        C1["memvid create"]
        C2["memvid put"]
        C3["memvid find"]
        C4["Auto-commit"]
        C5["memvid enable lex"]
        C6["memvid enable vec"]
        C7["memvid enable clip"]
    end
    
    subgraph "Node.js SDK"
        N1["Memvid.create()"]
        N2["putBytes()"]
        N3["search()"]
        N4["commit()"]
        N5["enableLex()"]
        N6["enableVec()"]
        N7["enableClip()"]
    end
    
    subgraph "Python SDK"
        P1["Memvid.create()"]
        P2["put_bytes()"]
        P3["search()"]
        P4["commit()"]
        P5["enable_lex()"]
        P6["enable_vec()"]
        P7["enable_clip()"]
    end
    
    R1 -.equivalent.-> C1
    R1 -.equivalent.-> N1
    R1 -.equivalent.-> P1
    
    R2 -.equivalent.-> C2
    R2 -.equivalent.-> N2
    R2 -.equivalent.-> P2
    
    R3 -.equivalent.-> C3
    R3 -.equivalent.-> N3
    R3 -.equivalent.-> P3
    
    R4 -.equivalent.-> C4
    R4 -.equivalent.-> N4
    R4 -.equivalent.-> P4

    R5 -.enables.-> C5
    R5 -.enables.-> N5
    R5 -.enables.-> P5

    R6 -.enables.-> C6
    R6 -.enables.-> N6
    R6 -.enables.-> P6

    R7 -.enables.-> C7
    R7 -.enables.-> N7
    R7 -.enables.-> P7
```

Sources: [src/memvid/search/api.rs:19-179]()

---

## Common Patterns

### Pattern 1: Create, Put, Search

This is the most common usage pattern across all interfaces:

**Conceptual Flow:**
1. Create or open a memory file
2. Add content with metadata
3. Commit changes
4. Search the memory

**Rust Example:**
```rust
let mut mem = Memvid::create("knowledge.mv2")?;
mem.put_bytes_with_options(b"content", opts)?;
mem.commit()?;
let results = mem.search(SearchRequest { /* ... */ })?;
```

See [Rust API](#4.2) for complete Rust examples, [Command Line Interface](#4.1) for CLI usage, [Node.js SDK](#4.3) for JavaScript examples, and [Python SDK](#4.4) for Python examples.

### Pattern 2: Batch Ingestion with Commit

For optimal performance, batch multiple `put` operations before calling `commit()`:

```rust
for document in documents {
    mem.put_bytes_with_options(&document.content, opts)?;
}
mem.commit()?;  // Single commit for all documents
```

### Pattern 3: Tagged Content Organization

Use tags to organize and filter content:

```rust
let opts = PutOptions::builder()
    .tag("project", "alpha")
    .tag("department", "engineering")
    .build();
mem.put_bytes_with_options(content, opts)?;

// Later, search with tag filters
let req = SearchRequest {
    tag_filters: [("project", "alpha")].into_iter().collect(),
    ..Default::default()
};
```

### Pattern 4: Temporal Queries

With the `temporal_track` feature, search by time ranges:

```rust
let req = SearchRequest {
    temporal: Some(TemporalFilter { /* ... */ }),
    ..Default::default()
};
```

Sources: [src/types/search.rs:57-59]()

---

## Error Handling

All Memvid interfaces use a `Result` type pattern:

| Interface | Error Type | Example |
|-----------|------------|---------|
| **Rust** | `memvid_core::Result<T>` | `Result<SearchResponse, Error>` |
| **Node.js** | JavaScript `Error` exceptions | `try/catch` blocks |
| **Python** | Python exceptions | `try/except` blocks |
| **CLI** | Exit codes | `0` = success, non-zero = error |

Common error conditions:
- File not found
- Permission denied
- Invalid `.mv2` format
- Corrupted data
- Feature not enabled
- Out of disk space

---

## Interface Selection Guide

### Use the Rust API when:
- Building performance-critical applications
- Need fine-grained control over features and memory usage
- Directly integrating into Rust codebases
- Requiring zero-overhead abstractions

### Use the CLI when:
- Performing ad-hoc operations
- Scripting and automation
- CI/CD pipelines
- Quick prototyping and testing
- Docker-based deployments

### Use the Node.js SDK when:
- Building web services or APIs
- Working in TypeScript/JavaScript ecosystems
- Integrating with Node.js frameworks (Express, Fastify, etc.)
- Developing serverless functions

### Use the Python SDK when:
- Data science and ML workflows
- Jupyter notebooks
- Integration with Python AI frameworks
- Batch processing pipelines

---

## Version Compatibility

All interfaces are versioned independently but maintain compatibility with the `.mv2` file format:

| Component | Current Version | File Format Compatibility |
|-----------|----------------|---------------------------|
| `memvid-core` | 2.0+ | `.mv2` format v2 |
| `memvid-cli` | 2.0+ | `.mv2` format v2 |
| `@memvid/sdk` | 2.0+ | `.mv2` format v2 |
| `memvid-sdk` | 2.0+ | `.mv2` format v2 |

Files created by any interface can be read by any other interface, provided they use compatible feature sets.

Sources: [README.md:123-126]()

---

## Next Steps

For detailed documentation of each interface:
- [Command Line Interface](#4.1) - CLI commands and options
- [Rust API](#4.2) - Rust structs, methods, and examples
- [Node.js SDK](#4.3) - JavaScript/TypeScript API reference
- [Python SDK](#4.4) - Python API reference

For understanding the underlying architecture:
- [Architecture](#5) - Internal implementation details
- [Internal File Structure](#5.1) - `.mv2` file layout
- [Feature System](#3.3) - Feature flags and capabilities

Sources: [README.md:1-323]()

---

