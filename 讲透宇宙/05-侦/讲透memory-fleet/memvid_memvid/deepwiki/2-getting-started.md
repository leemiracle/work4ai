<!-- source: DeepWiki mcp.deepwiki.com · repo memvid/memvid · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Cargo.lock](Cargo.lock)
- [README.md](README.md)
- [install/README.md](install/README.md)
- [install/install.ps1](install/install.ps1)
- [install/install.sh](install/install.sh)

</details>



This guide covers the essential steps to begin using Memvid in your projects. You will learn about the available installation options, understand the basic workflow, and be directed to the appropriate setup path based on your needs.

For detailed installation instructions across all platforms and package managers, see [Installation](#2.1). For a hands-on tutorial with working examples, see [Quick Start Tutorial](#2.2).

---

## Overview

Memvid provides multiple interfaces to the same underlying single-file memory system. All interfaces interact with the `.mv2` file format, which stores your data, embeddings, indexes, and metadata in a portable container.

Before installing, you should understand:

- **Language Choice**: Memvid offers native Rust APIs, Node.js SDK, Python SDK, and a CLI
- **Feature Selection**: The Rust core supports optional features like `lex` (full-text search), `vec` (vector search), `pdf_extract`, `clip`, and `whisper`
- **Distribution Method**: Available via package managers (npm, PyPI, cargo) or Docker container

Sources: [README.md:1-127]()

---

## Installation Paths

Memvid can be installed through multiple distribution channels depending on your use case. The following diagram shows how each installation method maps to specific package managers and the underlying core system.

**Installation Options and Distribution Flow**

```mermaid
graph TB
    User["User/Developer"]
    
    subgraph CLI["CLI Installation"]
        NPMInstall["npm install -g memvid-cli"]
        DockerPull["docker pull memvid/cli"]
    end
    
    subgraph SDKs["SDK Installation"]
        NodeInstall["npm install @memvid/sdk"]
        PythonInstall["pip install memvid-sdk"]
        RustAdd["cargo add memvid-core"]
    end
    
    subgraph Packages["Distribution Packages"]
        NPMCLIPkg["memvid-cli package"]
        NPMSDKPkg["@memvid/sdk package"]
        PyPIPkg["memvid-sdk package"]
        CratesPkg["memvid-core crate"]
        DockerImg["memvid/cli image"]
    end
    
    subgraph Core["Memvid Core System"]
        RustCore["memvid-core"]
        MV2Format[".mv2 file format"]
    end
    
    User --> NPMInstall
    User --> DockerPull
    User --> NodeInstall
    User --> PythonInstall
    User --> RustAdd
    
    NPMInstall --> NPMCLIPkg
    DockerPull --> DockerImg
    NodeInstall --> NPMSDKPkg
    PythonInstall --> PyPIPkg
    RustAdd --> CratesPkg
    
    NPMCLIPkg --> RustCore
    DockerImg --> NPMCLIPkg
    NPMSDKPkg --> RustCore
    PyPIPkg --> RustCore
    CratesPkg --> RustCore
    
    RustCore --> MV2Format
```

Sources: [README.md:102-112]()

---

## Choose Your Interface

Select the interface that matches your development environment and requirements:

| Interface | Install Command | Best For | Package Registry |
|-----------|----------------|----------|------------------|
| **CLI** | `npm install -g memvid-cli` | Command-line operations, shell scripts, quick testing | npm |
| **Docker** | `docker pull memvid/cli` | Containerized environments, CI/CD pipelines, reproducible builds | Docker Hub |
| **Node.js SDK** | `npm install @memvid/sdk` | JavaScript/TypeScript applications, web services | npm |
| **Python SDK** | `pip install memvid-sdk` | Python applications, data science workflows | PyPI |
| **Rust API** | `cargo add memvid-core` | Systems programming, maximum performance, custom features | Crates.io |

Sources: [README.md:102-112]()

---

## System Requirements

### Rust Installation (Required for Building from Source)

If you plan to build Memvid from source or use the Rust API directly, you need:

- **Rust 1.85.0 or later** - Install from [rustup.rs](https://rustup.rs)
- **Cargo** (included with Rust installation)

The Rust toolchain is automatically managed when using pre-built packages through npm, PyPI, or Docker.

### Runtime Dependencies

- **Node.js 22+** (for CLI and Node.js SDK)
- **Python 3.8+** (for Python SDK)
- **Docker** (for containerized CLI)

Sources: [README.md:115-120]()

---

## Basic Workflow Overview

Once installed, the typical workflow for using Memvid involves three primary operations, regardless of which interface you choose:

**Core Operations Workflow**

```mermaid
graph LR
    subgraph Operations["Core Operations"]
        Create["Memvid::create()"]
        Put["put_bytes_with_options()"]
        Search["search()"]
        Commit["commit()"]
    end
    
    subgraph FileOps["File System"]
        MV2File[".mv2 file"]
    end
    
    subgraph Components["Internal Components"]
        WAL["Write-Ahead Log"]
        Frames["Smart Frames"]
        LexIndex["Lex Index (BM25)"]
        VecIndex["Vec Index (HNSW)"]
        TimeIndex["Time Index"]
    end
    
    Create --> MV2File
    MV2File --> Put
    Put --> WAL
    WAL --> Commit
    Commit --> Frames
    Frames --> LexIndex
    Frames --> VecIndex
    Frames --> TimeIndex
    LexIndex --> Search
    VecIndex --> Search
    TimeIndex --> Search
    Search --> Frames
```

### Operation Details

| Operation | Purpose | Code Entry Point | When to Use |
|-----------|---------|------------------|-------------|
| **Create** | Initialize a new `.mv2` file | `Memvid::create()` | First time setup, new memory capsule |
| **Put** | Add content with metadata | `put_bytes_with_options()` | Ingesting documents, adding memories |
| **Commit** | Finalize writes to disk | `commit()` | After batch of puts, before crash recovery needed |
| **Search** | Query memory content | `search()` with `SearchRequest` | Retrieving information, RAG queries |

Sources: [README.md:150-182]()

---

## Feature Flags

The Rust core supports modular features that can be enabled at compile time. Understanding these features helps you choose the right installation configuration.

**Feature System Architecture**

```mermaid
graph TB
    subgraph Base["memvid-core base"]
        CoreAPI["Memvid struct"]
        PutAPI["put_bytes_with_options()"]
        SearchAPI["search()"]
        CommitAPI["commit()"]
    end
    
    subgraph SearchFeatures["Search Capabilities"]
        LexFeature["--features lex"]
        VecFeature["--features vec"]
    end
    
    subgraph ContentFeatures["Content Processing"]
        PDFFeature["--features pdf_extract"]
        CLIPFeature["--features clip"]
        WhisperFeature["--features whisper"]
    end
    
    subgraph AdvancedFeatures["Advanced Features"]
        TemporalFeature["--features temporal_track"]
        ParallelFeature["--features parallel_segments"]
        EncryptionFeature["--features encryption"]
    end
    
    subgraph Implementations["Implementation Libraries"]
        Tantivy["Tantivy (BM25)"]
        HNSW["HNSW + ONNX"]
        PDFLib["Pure Rust PDF"]
        CLIPModel["CLIP model"]
        WhisperModel["Whisper model"]
    end
    
    CoreAPI --> LexFeature
    CoreAPI --> VecFeature
    CoreAPI --> PDFFeature
    CoreAPI --> CLIPFeature
    CoreAPI --> WhisperFeature
    CoreAPI --> TemporalFeature
    CoreAPI --> ParallelFeature
    CoreAPI --> EncryptionFeature
    
    LexFeature --> Tantivy
    VecFeature --> HNSW
    PDFFeature --> PDFLib
    CLIPFeature --> CLIPModel
    WhisperFeature --> WhisperModel
```

### Available Features

| Feature Flag | Functionality | Dependencies | Typical Use Case |
|--------------|---------------|--------------|------------------|
| `lex` | Full-text search with BM25 ranking | Tantivy | Text-based retrieval, keyword search |
| `vec` | Vector similarity search | HNSW + ONNX | Semantic search, RAG systems |
| `pdf_extract` | Pure Rust PDF text extraction | Pure Rust PDF parser | Document ingestion |
| `clip` | Visual embeddings | CLIP model | Image search, multimodal retrieval |
| `whisper` | Audio transcription | Whisper model | Voice notes, audio content |
| `temporal_track` | Natural language date parsing | Date/time utilities | Timeline queries ("last Tuesday") |
| `parallel_segments` | Multi-threaded ingestion | Thread pool | Batch processing, large datasets |
| `encryption` | Password-based encryption | Crypto libraries | Secure memory capsules (`.mv2e`) |

### Enabling Features

When using the Rust API directly, specify features in `Cargo.toml`:

```toml
[dependencies]
memvid-core = { version = "2.0", features = ["lex", "vec", "temporal_track"] }
```

Pre-built CLI and SDK packages include default feature sets optimized for common use cases.

Sources: [README.md:128-146]()

---

## Quick Reference: Code Entry Points

The following table maps common tasks to their code entry points across different interfaces:

| Task | Rust API | CLI Command | Key Types/Structs |
|------|----------|-------------|-------------------|
| Create memory | `Memvid::create("file.mv2")` | `memvid create` | `Memvid` struct |
| Add content | `put_bytes_with_options(data, opts)` | `memvid put` | `PutOptions` |
| Configure metadata | `PutOptions::builder()` | CLI flags | `PutOptions::builder()` |
| Search memory | `search(SearchRequest {...})` | `memvid find` | `SearchRequest` |
| Finalize writes | `commit()` | `memvid commit` | N/A |
| View statistics | `stats()` | `memvid stats` | Statistics methods |

Sources: [README.md:150-182]()

---

## File Format Output

All operations result in the creation or modification of a single `.mv2` file. The file is self-contained and portable:

```
knowledge.mv2          # Standard memory file
secure_memory.mv2e     # Encrypted variant (with encryption feature)
```

The `.mv2` file structure includes:

- **Header (4KB)**: Magic bytes, version, capacity metadata
- **Embedded WAL**: Write-ahead log for crash recovery
- **Data Segments**: Compressed Smart Frames containing content
- **Lex Index**: Tantivy-based full-text search index
- **Vec Index**: HNSW vector similarity index
- **Time Index**: Chronological ordering
- **TOC Footer**: Table of contents with segment offsets

For detailed file format specification, see [The .mv2 File Format](#3.2).

Sources: [README.md:283-307](), [.gitignore:1-11]()

---

## Next Steps

Now that you understand the available installation options and basic workflow:

1.  **Install Memvid**: Follow detailed instructions in [Installation](#2.1) for your chosen interface
2.  **Work through tutorial**: Complete the [Quick Start Tutorial](#2.2) with practical examples
3.  **Understand core concepts**: Read [Core Concepts](#3) to learn about Smart Frames and the memory model
4.  **Explore API reference**: See [API Reference](#4) for comprehensive documentation of all interfaces
5.  **Review architecture**: Study [Architecture](#5) for deeper understanding of internal systems

For questions or community support, visit the [GitHub Discussions](https://github.com/memvid/memvid/discussions) or join the [Discord server](https://discord.gg/2mynS7fcK7).

Sources: [README.md:1-323]()

---

