# Page: Home

# Home

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [Cargo.lock](Cargo.lock)
- [README.md](README.md)
- [docs/i18n/README.nl.md](docs/i18n/README.nl.md)

</details>



## Purpose and Scope

This documentation covers **Memvid**, a portable AI memory system that packages data, embeddings, search indexes, and metadata into a single `.mv2` file. Memvid provides persistent, long-term memory for AI agents without requiring databases or external infrastructure.

This page provides an architectural overview of Memvid's core concepts, single-file design, and multi-modal capabilities. For detailed API documentation, see [API Reference](#4). For architectural deep-dives, see [Architecture](#5). For installation and setup, see [Getting Started](#2).

---

## What is Memvid?

Memvid is a **model-agnostic, infrastructure-free memory layer** for AI systems. Instead of managing complex RAG pipelines or server-based vector databases, Memvid enables fast retrieval directly from a portable file.
[README.md:58-65]()

**Key Design Principles:**

| Principle | Description |
|-----------|-------------|
| **Single-File Architecture** | All data, indexes, and metadata in one `.mv2` file |
| **Append-Only Immutability** | Smart Frames are never modified, only added |
| **Multi-Modal** | Text, vectors, images, and audio in unified storage |
| **Crash Safety** | Embedded Write-Ahead Log (WAL) ensures durability |
| **Portability** | No external dependencies; carry memory anywhere |

**Sources:** [README.md:58-65]()

---

## Core Architecture

The following diagram maps Memvid's conceptual layers to actual code entities:

```mermaid
graph TB
    subgraph "Application Layer"
        CLI["CLI Tool<br/><code>memvid-cli</code>"]
        NodeSDK["Node.js SDK<br/><code>@memvid/sdk</code>"]
        PythonSDK["Python SDK<br/><code>memvid-sdk</code>"]
        RustAPI["Rust API<br/><code>memvid_core::Memvid</code>"]
    end
    
    subgraph "Core API - memvid_core"
        MemvidStruct["<code>Memvid</code> struct<br/>Lifecycle Manager"]
        PutOpts["<code>PutOptions</code><br/>Ingestion Config"]
        SearchReq["<code>SearchRequest</code><br/>Query Interface"]
        SearchResp["<code>SearchResponse</code><br/>Result Set"]
    end
    
    subgraph "Storage Engine"
        FileHandle["<code>.mv2</code> File<br/>Single-File Storage"]
        WALModule["<code>WAL</code> Module<br/>Crash Recovery"]
        TOCModule["<code>TOC</code> Module<br/>Table of Contents"]
        FrameStorage["<code>Frame</code> Storage<br/>Immutable Data Units"]
    end
    
    subgraph "Indexing & Search"
        TantivyEngine["<code>TantivyEngine</code><br/>Lexical Search (BM25)"]
        HNSWIndex["<code>HNSWIndex</code><br/>Vector Similarity"]
        TimeIndex["<code>TimeIndex</code><br/>Chronological Order"]
        ClipIndex["<code>ClipIndex</code><br/>Visual Search"]
    end
    
    subgraph "Intelligence Layer"
        LocalTextEmbed["<code>LocalTextEmbedder</code><br/>ONNX Text Models"]
        OpenAIEmbed["<code>OpenAIEmbedder</code><br/>Cloud Embeddings"]
        ClipEmbed["<code>ClipEmbedder</code><br/>Visual Embeddings"]
        WhisperTrans["<code>WhisperTranscriber</code><br/>Audio to Text"]
    end
    
    CLI --> MemvidStruct
    NodeSDK --> MemvidStruct
    PythonSDK --> MemvidStruct
    RustAPI --> MemvidStruct
    
    MemvidStruct --> PutOpts
    MemvidStruct --> SearchReq
    SearchReq --> SearchResp
    
    MemvidStruct --> FileHandle
    FileHandle --> WALModule
    FileHandle --> TOCModule
    FileHandle --> FrameStorage
    
    MemvidStruct --> TantivyEngine
    MemvidStruct --> HNSWIndex
    MemvidStruct --> TimeIndex
    MemvidStruct --> ClipIndex
    
    PutOpts --> LocalTextEmbed
    PutOpts --> OpenAIEmbed
    PutOpts --> ClipEmbed
    PutOpts --> WhisperTrans
```

**Architectural Layers:**

- **Application Layer:** CLI and SDK bindings provide language-specific interfaces to the core `Memvid` struct [README.md:120-130]()
- **Core API:** The `Memvid` struct manages lifecycle operations (create, open, put, search, commit) [CLAUDE.md:79-87]()
- **Storage Engine:** Single `.mv2` file contains WAL for crash safety, TOC for metadata, and Frame storage for data [CLAUDE.md:34-49]()
- **Indexing & Search:** Multiple specialized indexes (`TantivyEngine` for text, `HNSWIndex` for vectors, `ClipIndex` for images) [CLAUDE.md:25-27]()
- **Intelligence Layer:** Embedding systems (`LocalTextEmbedder`, `OpenAIEmbedder`, `ClipEmbedder`) and `WhisperTranscriber` for multi-modal processing [CLAUDE.md:28]()

**Sources:** [README.md:120-130](), [README.md:169-201](), [CLAUDE.md:25-28](), [CLAUDE.md:34-49](), [CLAUDE.md:79-87]()

---

## Smart Frames: Immutable Memory Units

Memvid organizes memory as an **append-only sequence of Smart Frames**, inspired by video encoding but designed for AI memory persistence.
[README.md:67-82]()

### Smart Frame Concept

A **Smart Frame** is an immutable unit that stores:

| Component | Description |
|-----------|-------------|
| **Content** | Raw data (text, embeddings, metadata) |
| **Timestamp** | When the frame was created |
| **Checksum** | Data integrity verification |
| **Metadata** | Title, URI, tags, tenant/role ACL |

**Properties:**

- **Immutable:** Once committed, frames are never modified
- **Append-Only:** New frames are added without altering existing ones
- **Timestamped:** Every frame has a monotonic timestamp for time-travel queries
- **Compressed:** Frame groups use Zstd compression (similar to I-frames/P-frames in video)

### Code Mapping: Frame Lifecycle

```mermaid
graph LR
    subgraph "Ingestion Flow"
        Input["Raw Data<br/>(bytes, PDF, image)"]
        PutBytes["<code>Memvid::put_bytes</code>"]
        PutOpts["<code>PutOptions::builder</code>"]
        WALAppend["<code>WAL::append</code>"]
        Pending["Pending State<br/>(uncommitted)"]
    end
    
    subgraph "Commit Process"
        CommitCall["<code>Memvid::commit</code>"]
        Materialize["Materialize WAL"]
        BuildFrame["Build <code>Frame</code>"]
        UpdateTOC["Update <code>TOC</code>"]
        Fsync["<code>fsync()</code> to disk"]
    end
    
    subgraph "Committed State"
        ImmutableFrame["Immutable <code>Frame</code><br/>in .mv2 file"]
        IndexedData["Indexed in<br/>Lex/Vec/Time/Clip"]
    end
    
    Input --> PutBytes
    PutBytes --> PutOpts
    PutOpts --> WALAppend
    WALAppend --> Pending
    
    Pending --> CommitCall
    CommitCall --> Materialize
    Materialize --> BuildFrame
    BuildFrame --> UpdateTOC
    UpdateTOC --> Fsync
    Fsync --> ImmutableFrame
    ImmutableFrame --> IndexedData
```

**Frame Lifecycle:**

1.  **Ingestion:** `Memvid::put_bytes()` or `put_bytes_with_options()` accepts raw data with optional `PutOptions` [CLAUDE.md:84-85]()
2.  **WAL Append:** Data is written to the embedded WAL for crash safety [CLAUDE.md:117]()
3.  **Pending State:** Uncommitted frames remain in WAL (recoverable on crash)
4.  **Commit:** `Memvid::commit()` materializes WAL entries into immutable Frames [CLAUDE.md:86]()
5.  **Indexing:** Frames are indexed by `TantivyEngine`, `HNSWIndex`, `TimeIndex`, etc. [CLAUDE.md:25-27]()
6.  **Persistence:** TOC is updated and `fsync()` ensures durability

**Benefits:**

-   **Time-Travel Debugging:** Query past memory states by timestamp [README.md:91-93]()
-   **Crash Safety:** WAL ensures no data loss on crash [README.md:76-77](), [CLAUDE.md:117]()
-   **Efficient Compression:** Frame groups compress well (10-50x reduction) [README.md:78-79]()
-   **Parallel Reads:** Immutable frames allow lock-free concurrent access

**Sources:** [README.md:67-82](), [README.md:91-93](), [CLAUDE.md:25-27](), [CLAUDE.md:84-86](), [CLAUDE.md:117]()

---

## Single-File .mv2 Architecture

Everything lives in a **single `.mv2` file** with no external dependencies:
[README.md:58-59]()

```mermaid
graph TD
    Header["Header (512 bytes)<br/>Magic bytes, version, offsets, checksums"]
    WALRegion["Embedded WAL (1-64MB)<br/>Write-Ahead Log for crash recovery"]
    DataRegion["Data Region<br/>Compressed Frame payloads (Zstd)"]
    LexIndex["Lex Index Segments<br/>Tantivy full-text search files"]
    VecIndex["Vec Index Segments<br/>HNSW vector graphs"]
    ClipIndex["Clip Index Segments<br/>Visual embedding indexes"]
    TimeIndex["Time Index Segments<br/>Chronological ordering"]
    TOCFooter["TOC/Footer<br/>Frame descriptors, index manifests<br/>(ends with MV2FOOT! magic)"]

    Header --> WALRegion
    WALRegion --> DataRegion
    DataRegion --> LexIndex
    LexIndex --> VecIndex
    VecIndex --> ClipIndex
    ClipIndex --> TimeIndex
    TimeIndex --> TOCFooter
```

### File Structure Components

| Component | Size | Purpose | Code Entity |
|-----------|------|---------|-------------|
| **Header** | 512 bytes | Magic `MV2\0`, version, pointers to WAL/TOC, checksums | `src/io/header.rs` |
| **WAL Region** | 1-64MB dynamic | Embedded Write-Ahead Log for uncommitted data | `src/io/wal.rs` |
| **Data Region** | Variable | Compressed Frame payloads using Zstd | `src/memvid/mod.rs` |
| **Lex Segments** | Variable | Tantivy index files for BM25 full-text search | `src/lex.rs` |
| **Vec Segments** | Variable | HNSW graphs for vector similarity | `src/vec.rs` |
| **Clip Segments** | Variable | CLIP visual embedding indexes | `src/clip.rs` |
| **Time Segments** | Variable | Chronological frame ordering | `src/io/time_index.rs` |
| **TOC/Footer** | Variable | Frame descriptors, index manifests, segment catalog | `src/memvid/mod.rs` (internal TOC management) |

**Key Design Features:**

-   **No Sidecar Files:** Never generates `.wal`, `.lock`, `.shm`, or temporary files [CLAUDE.md:115]()
-   **Self-Contained:** All metadata, indexes, and data in one portable file [README.md:58-59]()
-   **Backward Scannable:** Footer magic bytes `MV2FOOT!` enable recovery from corrupted headers
-   **Crash-Safe:** Embedded WAL ensures atomic commits [CLAUDE.md:117]()

### Code Mapping: File Operations

```mermaid
graph TB
    subgraph "File Lifecycle"
        Create["<code>Memvid::create(path)</code><br/>New .mv2 file"]
        Open["<code>Memvid::open(path)</code><br/>Exclusive access"]
        OpenRO["<code>Memvid::open_read_only(path)</code><br/>Shared access"]
    end
    
    subgraph "Header Operations"
        ReadHeader["Read Header<br/>(512 bytes)"]
        ValidateMagic["Validate <code>MV2\0</code> magic"]
        LoadOffsets["Load <code>footer_offset</code><br/><code>wal_offset</code>"]
    end
    
    subgraph "Recovery Path"
        CorruptHeader["Corrupt Header?"]
        ScanFooter["Scan for <code>MV2FOOT!</code><br/>backward from EOF"]
        DoctorRepair["<code>Doctor::run()</code><br/>6-phase repair"]
    end
    
    subgraph "Normal Path"
        LoadTOC["Load TOC from<br/><code>footer_offset</code>"]
        LoadWAL["Load WAL from<br/><code>wal_offset</code>"]
        ReplayWAL["Replay uncommitted<br/>WAL entries"]
        Ready["Ready for operations"]
    end
    
    Create --> ReadHeader
    Open --> ReadHeader
    OpenRO --> ReadHeader
    
    ReadHeader --> ValidateMagic
    ValidateMagic --> LoadOffsets
    LoadOffsets --> CorruptHeader
    
    CorruptHeader -->|Yes| ScanFooter
    ScanFooter --> DoctorRepair
    DoctorRepair --> LoadTOC
    
    CorruptHeader -->|No| LoadTOC
    LoadTOC --> LoadWAL
    LoadWAL --> ReplayWAL
    ReplayWAL --> Ready
```

**File Operations:**

-   **Create:** `Memvid::create()` initializes a new `.mv2` file with empty header, WAL, and TOC [CLAUDE.md:80]()
-   **Open:** `Memvid::open()` acquires exclusive file lock, loads header, validates checksums, replays WAL [CLAUDE.md:81]()
-   **Open Read-Only:** `Memvid::open_read_only()` allows shared access without exclusive lock
-   **Recovery:** `Doctor::run()` repairs corrupted files using backward footer scan and 6-phase process

**Sources:** [README.md:469-493](), [CLAUDE.md:80-81](), [CLAUDE.md:115](), [CLAUDE.md:117](), [CLAUDE.md:10-30]()

---

## Multi-Modal Capabilities

Memvid supports **text, vector, visual, and audio** modalities in a unified architecture:

### Supported Modalities

| Modality | Feature Flag | Indexing | Embeddings | Code Entities |
|----------|--------------|----------|------------|---------------|
| **Text** | `lex` | `TantivyEngine` (BM25) | N/A | `src/memvid/search/mod.rs` (`SearchRequest::query`) |
| **Vector** | `vec` | `HNSWIndex` | `LocalTextEmbedder`, `OpenAIEmbedder` | `src/vec.rs`, `src/memvid/mod.rs` (`TextEmbedConfig`, `EmbeddingProvider` trait) |
| **Visual** | `clip` | `ClipIndex` | `ClipEmbedder` (MobileCLIP, SigLIP) | `src/clip.rs` (`ClipConfig`) |
| **Audio** | `whisper` | Converted to text | `WhisperTranscriber` | `src/whisper.rs` (`WhisperConfig`) |

### Text Search (Lexical)

-   **Engine:** `TantivyEngine` provides BM25-ranked full-text search [README.md:147]()
-   **Index:** Tantivy segments stored in `.mv2` file [CLAUDE.md:42]()
-   **Query:** `SearchRequest::query` field [CLAUDE.md:89]()
-   **Ranking:** BM25 score + recency boost + semantic re-ranking

### Vector Search (Semantic)

-   **Engine:** `HNSWIndex` (Hierarchical Navigable Small World graphs) [README.md:149]()
-   **Embeddings:**
    -   **Local:** `LocalTextEmbedder` with ONNX models (BGE-small 384d, BGE-base 768d, Nomic 768d, GTE-large 1024d)
    -   **Cloud:** `OpenAIEmbedder` with API (text-embedding-3-small 1536d, text-embedding-3-large 3072d)
-   **Similarity:** Cosine similarity in HNSW index
-   **Config:** `TextEmbedConfig::default()` for local, `OpenAIConfig::default()` for cloud

### Visual Search (CLIP)

-   **Engine:** `ClipIndex` for image embeddings [README.md:151]()
-   **Models:** MobileCLIP-S2 (512d, INT8/FP16), SigLIP Base (768d)
-   **Capabilities:**
    -   Text-to-Image: Query images using natural language
    -   Image-to-Image: Find similar images
-   **Processing:** `ClipEmbedder` extracts embeddings from images/PDFs
-   **Config:** `ClipConfig` for model selection

### Audio Transcription (Whisper)

-   **Engine:** `WhisperTranscriber` converts audio to text [README.md:152]()
-   **Models:**
    -   `whisper-small-en` (244MB, FP32, highest accuracy)
    -   `whisper-tiny-en` (75MB, balanced)
    -   `whisper-tiny-en-q8k` (19MB, quantized, fastest)
-   **Flow:** Audio → `WhisperTranscriber::transcribe_file()` → Text → `LocalTextEmbedder` → Vector index
-   **Config:** `WhisperConfig::default()` or `WhisperConfig::with_quantization()`

### Multi-Modal Pipeline Example

```mermaid
graph LR
    subgraph "Input Sources"
        PDF["PDF File"]
        Image["Image File"]
        Audio["Audio File"]
        Text["Raw Text"]
    end
    
    subgraph "Content Extraction"
        PDFExtract["PDF Reader<br/><code>pdf_extract</code> feature"]
        ImgExtract["Image Reader<br/><code>clip</code> feature"]
        WhisperExtract["<code>WhisperTranscriber</code><br/><code>whisper</code> feature"]
    end
    
    subgraph "Embedding Generation"
        TextEmbed["<code>LocalTextEmbedder</code><br/>or <code>OpenAIEmbedder</code>"]
        ClipEmbed["<code>ClipEmbedder</code><br/>Visual embeddings"]
    end
    
    subgraph "Index Storage"
        LexIdx["<code>TantivyEngine</code><br/>Lexical index"]
        VecIdx["<code>HNSWIndex</code><br/>Vector index"]
        ClipIdx["<code>ClipIndex</code><br/>Visual index"]
    end
    
    PDF --> PDFExtract
    Image --> ImgExtract
    Audio --> WhisperExtract
    Text --> TextEmbed
    
    PDFExtract --> TextEmbed
    PDFExtract --> LexIdx
    
    WhisperExtract --> TextEmbed
    
    ImgExtract --> ClipEmbed
    
    TextEmbed --> VecIdx
    ClipEmbed --> ClipIdx
    
    LexIdx --> MV2["<code>.mv2</code> File"]
    VecIdx --> MV2
    ClipIdx --> MV2
```

**Sources:** [README.md:146-166](), [README.md:338-412](), [README.md:427-466](), [CLAUDE.md:25-28](), [CLAUDE.md:42](), [CLAUDE.md:89]()

---

## Feature Flags

Memvid uses **Cargo feature flags** to enable optional capabilities:
[README.md:144-145]()

| Feature | Description | Key Code Entities |
|---------|-------------|-------------------|
| `lex` | Full-text search with BM25 ranking | `src/lex.rs` (`TantivyEngine`) |
| `vec` | Vector similarity search (HNSW + local ONNX embeddings) | `src/vec.rs` (`HNSWIndex`), `src/memvid/mod.rs` (`LocalTextEmbedder`) |
| `clip` | CLIP visual embeddings for image search | `src/clip.rs` (`ClipIndex`, `ClipEmbedder`) |
| `whisper` | Audio transcription with Whisper | `src/whisper.rs` (`WhisperTranscriber`) |
| `api_embed` | Cloud API embeddings (OpenAI) | `src/memvid/mod.rs` (`OpenAIEmbedder`) |
| `temporal_track` | Natural language date parsing ("last Tuesday") | Date parser |
| `parallel_segments` | Multi-threaded ingestion | Parallel builder |
| `encryption` | Password-based encryption (`.mv2e` capsules) | Encryption module |
| `symspell_cleanup` | PDF text repair (fixes "emp lo yee" → "employee") | SymSpell module |
| `pdf_extract` | Pure Rust PDF text extraction | PDF reader |

**Enabling Features:**

```toml
[dependencies]
memvid-core = { version = "2.0", features = ["lex", "vec", "temporal_track"] }
```

**Sources:** [README.md:146-166](), [CLAUDE.md:97-105]()

---

## Getting Started

### Installation

**Rust:**
```toml
[dependencies]
memvid-core = "2.0"
```
[README.md:139-142]()

**CLI:**
```bash
npm install -g memvid-cli
```
[README.md:124]()

**Node.js:**
```bash
npm install @memvid/sdk
```
[README.md:125]()

**Python:**
```bash
pip install memvid-sdk
```
[README.md:126]()

**Sources:** [README.md:124-126](), [README.md:139-142]()

### Basic Usage Example

The following example demonstrates core operations using the Rust API:

```rust
use memvid_core::{Memvid, PutOptions, SearchRequest};

fn main() -> memvid_core::Result<()> {
    // Create a new .mv2 memory file
    let mut mem = Memvid::create("knowledge.mv2")?;

    // Add documents with metadata
    let opts = PutOptions::builder()
        .title("Meeting Notes")
        .uri("mv2://meetings/2024-01-15")
        .tag("project", "alpha")
        .build();
    
    mem.put_bytes_with_options(b"Q4 planning discussion...", opts)?;
    mem.commit()?;

    // Search
    let response = mem.search(SearchRequest {
        query: "planning".into(),
        top_k: 10,
        snippet_chars: 200,
        ..Default::default()
    })?;

    for hit in response.hits {
        println!("{}: {}", hit.title.unwrap_or_default(), hit.text);
    }

    Ok(())
}
```
[README.md:169-201]()

**Core API Methods:**

-   `Memvid::create(path)` - Create new `.mv2` file [CLAUDE.md:80]()
-   `Memvid::open(path)` - Open existing file (exclusive) [CLAUDE.md:81]()
-   `Memvid::open_read_only(path)` - Open for read-only access (shared)
-   `put_bytes_with_options(data, opts)` - Add data with metadata [CLAUDE.md:85]()
-   `commit()` - Persist pending frames to disk [CLAUDE.md:86]()
-   `search(request)` - Query with lexical/vector/hybrid search [CLAUDE.md:89]()

**Sources:** [README.md:169-201](), [CLAUDE.md:80-81](), [CLAUDE.md:85-86](), [CLAUDE.md:89]()

---

## Use Cases

Memvid's **portable, offline-first, multi-modal** design enables diverse applications:
[README.md:103-118]()

| Use Case | Key Features Used |
|----------|-------------------|
| **Long-Running AI Agents** | Append-only frames, time-travel debugging, crash safety |
| **Enterprise Knowledge Bases** | Full-text search, vector search, ACL/multi-tenancy |
| **Offline-First AI Systems** | Single-file portability, no external dependencies |
| **Codebase Understanding** | Multi-modal (code + docs), semantic search |
| **Customer Support Agents** | RAG with Ask system, hybrid search, recency boost |
| **Workflow Automation** | Persistent memory across sessions, time index |
| **Medical/Legal/Financial Agents** | Encryption (`.mv2e`), ACL, audit trails (immutable frames) |
| **Personal Knowledge Assistants** | Multi-modal (text, images, audio), portable file |

**Sources:** [README.md:103-118]()

---

## Architecture Deep-Dives

For detailed technical documentation on specific subsystems:

-   **File Format Internals:** [Internal File Structure](#5.1)
-   **Search Index Details:** [Search Indexes](#5.2)
-   **Crash Recovery:** [Write-Ahead Log and Crash Safety](#5.3)
-   **Document Processing:** [Multi-modal Content Processing](#5.4)
-   **RAG System:** [RAG and Ask System](#5.5)
-   **Encryption:** [Encryption and Security](#5.6)
-   **File Repair:** [Doctor and Repair System](#5.7)
-   **Embedding Systems:** [Embedding Systems](#5.8)
-   **High-Throughput Ingestion:** [Parallel Ingestion and Builder](#5.9)

---

## Community and Support

-   **Website:** https://www.memvid.com [README.md:20]()
-   **Documentation:** https://docs.memvid.com [README.md:24]()
-   **GitHub:** https://github.com/memvid/memvid
-   **Discussions:** https://github.com/memvid/memvid/discussions [README.md:26]()
-   **Discord:** https://discord.gg/2mynS7fcK7 [README.md:41]()
-   **Email:** contact@memvid.com

**License:** Apache 2.0 - See [License and Legal](#9) [README.md:34]()

**Sources:** [README.md:20](), [README.md:24](), [README.md:26](), [README.md:34](), [README.md:41]()

---

# Page: Getting Started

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-release.yml](.github/workflows/docker-release.yml)
- [.gitignore](.gitignore)
- [Cargo.lock](Cargo.lock)
- [README.md](README.md)
- [docker/cli/.dockerignore](docker/cli/.dockerignore)
- [docker/cli/Dockerfile](docker/cli/Dockerfile)
- [install/README.md](install/README.md)
- [install/install.ps1](install/install.ps1)
- [install/install.sh](install/install.sh)

</details>



This page provides comprehensive installation instructions for Memvid across all supported platforms and language bindings. It covers the CLI tool, SDKs for Node.js, Python, and Rust, as well as Docker deployment options.

For information about building from source or contributing to development, see [Development Environment Setup](). For Docker-specific usage patterns beyond basic installation, see [Using the Docker CLI Image]().

---

## Overview

Memvid is distributed through multiple package managers to support different development environments. Each installation method provides access to the core Memvid functionality with varying levels of integration and feature availability.

```mermaid
graph TB
    subgraph "Installation Methods"
        CLI["CLI Tool<br/>(memvid-cli)"]
        NodeSDK["Node.js SDK<br/>(@memvid/sdk)"]
        PythonSDK["Python SDK<br/>(memvid-sdk)"]
        RustCrate["Rust Crate<br/>(memvid-core)"]
        DockerImage["Docker Image<br/>(memvid/cli)"]
    end
    
    subgraph "Package Managers"
        NPM["npm/yarn/pnpm"]
        PyPI["pip/poetry"]
        Cargo["cargo"]
        DockerHub["Docker Hub"]
    end
    
    subgraph "Core Implementation"
        MemvidCore["memvid-core<br/>Rust Implementation"]
    end
    
    CLI --> NPM
    NodeSDK --> NPM
    PythonSDK --> PyPI
    RustCrate --> Cargo
    DockerImage --> DockerHub
    
    NPM --> MemvidCore
    PyPI --> MemvidCore
    Cargo --> MemvidCore
    DockerHub --> MemvidCore
    
    MemvidCore --> MV2File[".mv2 File Format"]
```
Sources: [README.md:120-130]()

---

## System Requirements

### Operating Systems

Memvid supports the following platforms:

| Platform | Architecture | Status |
|----------|-------------|--------|
| Linux | x86_64, aarch64 | Fully supported |
| macOS | x86_64 (Intel), aarch64 (Apple Silicon) | Fully supported |
| Windows | x86_64 | Fully supported |

### Runtime Dependencies

| Component | Minimum Version | Purpose |
|-----------|----------------|---------|
| **Rust** | 1.85.0+ | Building from source or using Rust crate |
| **Node.js** | 18.0+ (24.x recommended) | CLI and Node.js SDK runtime |
| **Python** | 3.8+ | Python SDK |
| **Docker** | 20.10+ | Container deployment |

Sources: [README.md:136-137](), [docker/cli/Dockerfile:11-18]()

---

## Official Install Scripts

Memvid provides official install scripts for macOS, Linux, and Windows to simplify the installation process by automatically checking for and installing required dependencies.

### macOS / Linux

The `install.sh` script detects your operating system and package manager, then installs `git`, `node` (LTS), `npm`, and `memvid-cli`. It also checks for Xcode Command Line Tools on macOS and system dependencies on Linux.

```mermaid
graph TD
    Start("Start Installation") --> DetectOS{"Detect OS & Package Manager"};
    
    DetectOS -- "macOS" --> CheckHomebrew{"Check Homebrew"};
    CheckHomebrew -- "Not Installed" --> ErrorHomebrew[("Error: Install Homebrew")];
    CheckHomebrew -- "Installed" --> CheckXcode{"Check Xcode CLI Tools"};
    
    DetectOS -- "Linux" --> CheckSudo{"Check sudo/su"};
    CheckSudo -- "Not Available" --> ErrorSudo[("Error: sudo/su required")];
    CheckSudo -- "Available" --> InstallSystemDeps{"Install System Dependencies"};
    
    CheckXcode -- "Not Installed" --> PromptXcode{"Prompt to Install Xcode CLI Tools"};
    PromptXcode -- "User Accepts" --> InstallXcode["Install Xcode CLI Tools"];
    InstallXcode --> ExitXcode[("Exit: Rerun after Xcode install")];
    PromptXcode -- "User Declines" --> ErrorXcode[("Error: Xcode CLI Tools required")];
    CheckXcode -- "Installed" --> InstallGitNodeMemvid;
    
    InstallSystemDeps --> InstallGitNodeMemvid;
    
    InstallGitNodeMemvid{"Install git, node, npm, memvid-cli"};
    InstallGitNodeMemvid --> VerifyInstall{"Verify Installation"};
    VerifyInstall --> Success[("Installation Complete!")];
    
    ErrorHomebrew --> End;
    ErrorSudo --> End;
    ErrorXcode --> End;
    
    subgraph "Helper Functions"
        command_exists[("command_exists")]
        print_success[("print_success")]
        print_error[("print_error")]
        print_info[("print_info")]
        print_warning[("print_warning")]
    end
    
    DetectOS -- "Uses" --> command_exists;
    CheckHomebrew -- "Uses" --> command_exists;
    CheckXcode -- "Uses" --> print_error;
    InstallSystemDeps -- "Uses" --> command_exists;
    InstallGitNodeMemvid -- "Uses" --> print_info;
    VerifyInstall -- "Uses" --> print_success;
```
Sources: [install/install.sh:1-335]()

**Prerequisites:**
*   **macOS**: Homebrew must be installed. The script will check and exit if it's missing, providing instructions. Xcode Command Line Tools will be prompted for installation if not found.
*   **Linux**: `sudo` access (except for Alpine Linux, which may use `su`). One of the supported package managers (`apt`, `dnf`, `pacman`, or `apk`).

**Quick install (recommended):**
```bash
curl -fsSL https://raw.githubusercontent.com/memvid/memvid/main/install/install.sh | bash
```

**Download and run locally:**
```bash
curl -fsSL https://raw.githubusercontent.com/memvid/memvid/main/install/install.sh -o install.sh
chmod +x install.sh
./install.sh
```

**Non-interactive mode (for CI/CD):**
The installer can run without user interaction when piped via `curl | bash`. It will proceed automatically if no terminal is detected.
Sources: [install/README.md:26-64](), [install/README.md:48-64]()

### Windows

The `install.ps1` PowerShell script uses `winget` to install `git`, `node` (LTS), `npm`, and `memvid-cli`.

```mermaid
graph TD
    Start("Start Installation") --> CheckWinget{"Check winget"};
    CheckWinget -- "Not Found" --> ErrorWinget[("Error: winget required")];
    CheckWinget -- "Found" --> InstallMissing{"Install Missing Tools"};
    
    InstallMissing --> CheckGit{"Test-Git"};
    InstallMissing --> CheckNode{"Test-Node"};
    InstallMissing --> CheckMemvid{"Test-Memvid"};
    
    CheckGit -- "Not Found" --> InstallGit["Install-Git"];
    CheckNode -- "Not Found" --> InstallNode["Install-Node"];
    CheckMemvid -- "Not Found" --> InstallMemvid["Install-Memvid"];
    
    InstallGit --> ConfirmInstall;
    InstallNode --> ConfirmInstall;
    InstallMemvid --> ConfirmInstall;
    
    ConfirmInstall{"Confirm Installation"};
    ConfirmInstall -- "User Accepts" --> PerformInstall;
    ConfirmInstall -- "User Declines" --> CancelInstall[("Installation Cancelled")];
    
    PerformInstall --> VerifyInstall{"Verify-Installation"};
    VerifyInstall --> Success[("Installation Complete!")];
    
    ErrorWinget --> End;
    CancelInstall --> End;
    
    subgraph "Helper Functions"
        WriteSuccess[("Write-Success")]
        WriteError[("Write-Error")]
        WriteInfo[("Write-Info")]
        WriteWarning[("Write-Warning")]
        TestCommand[("Test-Command")]
    end
    
    CheckWinget -- "Uses" --> TestCommand;
    InstallMissing -- "Uses" --> TestCommand;
    VerifyInstall -- "Uses" --> TestCommand;
```
Sources: [install/install.ps1:1-229]()

**Prerequisites:**
*   **Windows**: `winget` (Windows Package Manager) must be installed. It comes with Windows 11, or can be installed from [https://aka.ms/getwinget](https://aka.ms/getwinget).

**Open PowerShell and run:**
```powershell
irm https://raw.githubusercontent.com/memvid/memvid/main/install/install.ps1 | iex
```

**Or download and run:**
```powershell
.\install.ps1
```
Sources: [install/README.md:33-35](), [install/README.md:66-71]()

---

## CLI Installation

The Memvid CLI (`memvid-cli`) is distributed as an npm package and provides command-line access to all Memvid operations.

### Using npm

```bash
npm install -g memvid-cli
```

### Using yarn

```bash
yarn global add memvid-cli
```

### Using pnpm

```bash
pnpm add -g memvid-cli
```

### Verification

```bash
memvid --version
memvid --help
```

The CLI will be available as the `memvid` command globally.
Sources: [README.md:126]()

---

## SDK Installation

### Node.js SDK

The Node.js SDK (`@memvid/sdk`) provides programmatic access from JavaScript and TypeScript applications.

**Installation:**

```bash
npm install @memvid/sdk
```

**Usage example:**

```javascript
const { Memvid } = require('@memvid/sdk');

const mem = await Memvid.create('knowledge.mv2');
await mem.putBytes('Hello world');
await mem.commit();
```
Sources: [README.md:127]()

### Python SDK

The Python SDK (`memvid-sdk`) provides Python bindings to the core Rust implementation.

**Installation:**

```bash
pip install memvid-sdk
```

**Using poetry:**

```bash
poetry add memvid-sdk
```

**Usage example:**

```python
from memvid import Memvid

mem = Memvid.create('knowledge.mv2')
mem.put_bytes(b'Hello world')
mem.commit()
```
Sources: [README.md:128]()

### Rust Crate

For Rust applications, add `memvid-core` to your `Cargo.toml`:

**Installation:**

```toml
[dependencies]
memvid-core = "2.0"
```

**Usage example:**

```rust
use memvid_core::Memvid;

fn main() -> memvid_core::Result<()> {
    let mut mem = Memvid::create("knowledge.mv2")?;
    mem.put_bytes(b"Hello world")?;
    mem.commit()?;
    Ok(())
}
```
Sources: [README.md:129](), [README.md:141-144]()

---

## Docker Installation

Memvid provides an official Docker image for containerized deployments. The image is based on Ubuntu 24.04 and includes Node.js 24.x and the memvid-cli package.

```mermaid
graph LR
    subgraph "Docker Image: memvid/cli"
        BaseImage["ubuntu:24.04"]
        SystemDeps["ca-certificates<br/>curl<br/>libssl3"]
        NodeJS["nodejs 24.x"]
        MemvidCLI["memvid-cli@latest"]
        NonRootUser["User: memvid"]
        Workdir["/data"]
    end
    
    BaseImage --> SystemDeps
    SystemDeps --> NodeJS
    NodeJS --> MemvidCLI
    MemvidCLI --> NonRootUser
    NonRootUser --> Workdir
    
    Entrypoint["ENTRYPOINT: memvid"]
```
Sources: [docker/cli/Dockerfile:1-33]()

### Pull the Image

```bash
docker pull memvid/cli:latest
```

### Run Basic Commands

```bash
# Display help
docker run --rm memvid/cli --help

# Create a memory file (mount local directory)
docker run --rm -v $(pwd):/data memvid/cli create knowledge.mv2
```

### Volume Mounting

The Docker image uses `/data` as the working directory. Mount your local directory to persist `.mv2` files:

```bash
docker run --rm -v /path/to/data:/data memvid/cli <command>
```

### Tagged Versions

The image supports multiple tags:

| Tag | Description |
|-----|-------------|
| `latest` | Most recent stable release |
| `v2.x.x` | Specific version (e.g., `v2.0.131`) |

Sources: [docker/cli/Dockerfile:28-33](), [.github/workflows/docker-release.yml:46-48]()

---

## Feature Flags

Memvid uses Cargo feature flags to enable optional functionality. This modular approach allows you to compile only the features you need, reducing binary size and build time.

```mermaid
graph TB
    subgraph "Core Features"
        Core["memvid-core<br/>(base)"]
    end
    
    subgraph "Search Features"
        Lex["lex<br/>Tantivy BM25"]
        Vec["vec<br/>HNSW + ONNX"]
    end
    
    subgraph "Content Features"
        PDFExtract["pdf_extract<br/>Pure Rust PDF"]
        Clip["clip<br/>Visual Embeddings"]
        Whisper["whisper<br/>Audio Transcription"]
        SymSpell["symspell_cleanup<br/>PDF Text Repair"]
    end
    
    subgraph "Advanced Features"
        APIEmbed["api_embed<br/>OpenAI Embeddings"]
        Temporal["temporal_track<br/>Date Parsing"]
        Parallel["parallel_segments<br/>Multi-threading"]
        Encryption["encryption<br/>.mv2e Capsules"]
    end
    
    Core --> Lex
    Core --> Vec
    Core --> PDFExtract
    Core --> Clip
    Core --> Whisper
    Core --> SymSpell
    Core --> APIEmbed
    Core --> Temporal
    Core --> Parallel
    Core --> Encryption
    
    Vec -.->|requires| TextModels["Text Embedding<br/>Models"]
    Clip -.->|requires| VisualModels["CLIP/SigLIP<br/>Models"]
    Whisper -.->|requires| WhisperModels["Whisper<br/>Models"]
```
Sources: [README.md:146-159]()

### Available Features

| Feature | Dependencies | Description |
|---------|-------------|-------------|
| `lex` | tantivy | Full-text search with BM25 ranking |
| `pdf_extract` | lopdf, pdfium | Pure Rust PDF text extraction |
| `vec` | hnsw, ort (ONNX) | Vector similarity search with local text embeddings |
| `clip` | ort (ONNX) | CLIP visual embeddings for image search |
| `whisper` | whisper-rs | Audio transcription with Whisper models |
| `api_embed` | reqwest | Cloud API embeddings (OpenAI) |
| `temporal_track` | chrono-english | Natural language date parsing |
| `parallel_segments` | rayon | Multi-threaded ingestion |
| `encryption` | aes-gcm, argon2 | Password-based encryption (.mv2e) |
| `symspell_cleanup` | symspell | PDF text repair for OCR artifacts |

### Enabling Features

**In Cargo.toml:**

```toml
[dependencies]
memvid-core = { version = "2.0", features = ["lex", "vec", "temporal_track"] }
```

**Build command:**

```bash
cargo build --release --features "lex,vec,temporal_track"
```

**Common feature combinations:**

```toml
# Full-text search only
memvid-core = { version = "2.0", features = ["lex"] }

# Semantic search (vector + text embeddings)
memvid-core = { version = "2.0", features = ["vec"] }

# Complete RAG system
memvid-core = { version = "2.0", features = ["lex", "vec", "pdf_extract", "symspell_cleanup"] }

# Multi-modal (text + visual + audio)
memvid-core = { version = "2.0", features = ["lex", "vec", "clip", "whisper"] }
```
Sources: [README.md:161-166]()

---

## Text Embedding Models

The `vec` feature enables local text embedding generation using ONNX models. These models must be manually downloaded before use.

### Model Download Process

```mermaid
graph TB
    User["User"]
    HuggingFace["Hugging Face<br/>Model Hub"]
    CacheDir["~/.cache/memvid/<br/>text-models/"]
    
    User -->|"curl -L"| HuggingFace
    HuggingFace -->|"model.onnx"| CacheDir
    HuggingFace -->|"tokenizer.json"| CacheDir
    
    CacheDir -->|"loaded by"| LocalTextEmbedder["LocalTextEmbedder"]
    
    LocalTextEmbedder --> Config["TextEmbedConfig"]
    Config -->|"default()"| BGESmall["bge-small-en-v1.5"]
    Config -->|"bge_base()"| BGEBase["bge-base-en-v1.5"]
    Config -->|"nomic()"| Nomic["nomic-embed-text-v1.5"]
    Config -->|"gte_large()"| GTELarge["gte-large"]
```
Sources: [README.md:338-412]()

### BGE-small (Recommended Default)

The default model provides 384-dimensional embeddings with excellent speed and quality.

```bash
mkdir -p ~/.cache/memvid/text-models

# Download ONNX model (~120MB)
curl -L 'https://huggingface.co/BAAI/bge-small-en-v1.5/resolve/main/onnx/model.onnx' \
  -o ~/.cache/memvid/text-models/bge-small-en-v1.5.onnx

# Download tokenizer
curl -L 'https://huggingface.co/BAAI/bge-small-en-v1.5/resolve/main/tokenizer.json' \
  -o ~/.cache/memvid/text-models/bge-small-en-v1.5_tokenizer.json
```

### Available Models

| Model | Dimensions | Size | Best For |
|-------|-----------|------|----------|
| `bge-small-en-v1.5` | 384 | ~120MB | Default, fast, efficient |
| `bge-base-en-v1.5` | 768 | ~420MB | Better quality |
| `nomic-embed-text-v1.5` | 768 | ~530MB | Versatile tasks |
| `gte-large` | 1024 | ~1.3GB | Highest quality |

### BGE-base

```bash
curl -L 'https://huggingface.co/BAAI/bge-base-en-v1.5/resolve/main/onnx/model.onnx' \
  -o ~/.cache/memvid/text-models/bge-base-en-v1.5.onnx
curl -L 'https://huggingface.co/BAAI/bge-base-en-v1.5/resolve/main/tokenizer.json' \
  -o ~/.cache/memvid/text-models/bge-base-en-v1.5_tokenizer.json
```

### Nomic

```bash
curl -L 'https://huggingface.co/nomic-ai/nomic-embed-text-v1.5/resolve/main/onnx/model.onnx' \
  -o ~/.cache/memvid/text-models/nomic-embed-text-v1.5.onnx
curl -L 'https://huggingface.co/nomic-ai/nomic-embed-text-v1.5/resolve/main/tokenizer.json' \
  -o ~/.cache/memvid/text-models/nomic-embed-text-v1.5_tokenizer.json
```

### GTE-large

```bash
curl -L 'https://huggingface.co/thenlper/gte-large/resolve/main/onnx/model.onnx' \
  -o ~/.cache/memvid/text-models/gte-large.onnx
curl -L 'https://huggingface.co/thenlper/gte-large/resolve/main/tokenizer.json' \
  -o ~/.cache/memvid/text-models/gte-large_tokenizer.json
```
Sources: [README.md:343-391]()

---

## OpenAI API Embeddings

The `api_embed` feature enables cloud-based embedding generation using OpenAI's API as an alternative to local models.

### Setup

Set your OpenAI API key as an environment variable:

```bash
export OPENAI_API_KEY="sk-..."
```

### Available Models

| Model | Dimensions | Best For |
|-------|-----------|----------|
| `text-embedding-3-small` | 1536 | Default, fastest, cheapest |
| `text-embedding-3-large` | 3072 | Highest quality |
| `text-embedding-ada-002` | 1536 | Legacy model |

### Usage Pattern

The `api_embed` feature integrates with the same embedding interface as local models:

- `OpenAIConfig::default()` - Uses `text-embedding-3-small` (1536 dims)
- `OpenAIConfig::large()` - Uses `text-embedding-3-large` (3072 dims)
- `OpenAIEmbedder::new(config)` - Creates embedder instance
Sources: [README.md:427-466]()

---

## Whisper Audio Models

The `whisper` feature enables audio transcription. Models are automatically downloaded on first use.

### Available Models

| Model | Size | Speed | Accuracy | Use Case |
|-------|------|-------|----------|----------|
| `whisper-small-en` | 244 MB | Slowest | Best | Default, highest accuracy |
| `whisper-tiny-en` | 75 MB | Fast | Good | Balanced |
| `whisper-tiny-en-q8k` | 19 MB | Fastest | Fair | Quick testing, resource-constrained |

### Model Selection

**Default (FP32 small):**

```bash
cargo run --example test_whisper --features whisper -- audio.mp3
```

**Quantized tiny:**

```bash
MEMVID_WHISPER_MODEL=whisper-tiny-en-q8k cargo run --example test_whisper --features whisper -- audio.mp3
```

### Programmatic Configuration

Models are configured via `WhisperConfig`:

- `WhisperConfig::default()` - FP32 small model (244 MB)
- `WhisperConfig::with_quantization()` - Quantized tiny (19 MB)
- `WhisperConfig::with_model("model-name")` - Specific model
Sources: [README.md:300-335]()

---

## Installation Verification

After installing Memvid, verify the installation with the following checks:

### CLI Verification

```bash
# Check version
memvid --version

# Create test memory
memvid create test.mv2

# Verify file created
ls -lh test.mv2

# Clean up
rm test.mv2
```

### Rust Verification

Create a test project:

```bash
cargo new memvid_test
cd memvid_test
```

Add to `Cargo.toml`:

```toml
[dependencies]
memvid-core = "2.0"
```

Test in `src/main.rs`:

```rust
use memvid_core::Memvid;

fn main() -> memvid_core::Result<()> {
    let mut mem = Memvid::create("test.mv2")?;
    mem.put_bytes(b"Installation verified")?;
    mem.commit()?;
    println!("Memvid installation successful!");
    Ok(())
}
```

Run:

```bash
cargo run
```

### Docker Verification

```bash
# Pull image
docker pull memvid/cli:latest

# Verify version
docker run --rm memvid/cli --version

# Create test memory
docker run --rm -v $(pwd):/data memvid/cli create test.mv2

# Check file
ls -lh test.mv2
```
Sources: [README.md:169-201](), [README.md:205-260]()

---

## Platform-Specific Notes

### macOS

On macOS, you may need to grant terminal permissions for file access:

```bash
# If you encounter permission errors
xattr -d com.apple.quarantine /path/to/memvid
```

### Windows

On Windows, paths should use backslashes or raw strings:

```rust
let mem = Memvid::create(r"C:\data\knowledge.mv2")?;
```

### Linux

Ensure you have the required system libraries:

```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install -y ca-certificates libssl3

# Fedora/RHEL
sudo dnf install -y ca-certificates openssl-libs
```
Sources: [docker/cli/Dockerfile:12-15]()

---

## Next Steps

After installation, proceed to:

- [Quick Start Tutorial]() - Learn basic Memvid operations
- [Feature System]() - Understand feature flags and capabilities
- [Rust API]() - Explore the Rust API reference
- [Docker Usage]() - Learn advanced Docker deployment patterns
Sources: [README.md:1-517]()

---

# Page: Quick Start Tutorial

# Quick Start Tutorial

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Cargo.lock](Cargo.lock)
- [README.md](README.md)
- [examples/basic_usage.rs](examples/basic_usage.rs)
- [examples/pdf_ingestion.rs](examples/pdf_ingestion.rs)
- [examples/test_whisper.rs](examples/test_whisper.rs)
- [src/memvid/acl.rs](src/memvid/acl.rs)
- [src/memvid/builder.rs](src/memvid/builder.rs)
- [src/memvid/lifecycle.rs](src/memvid/lifecycle.rs)

</details>



This page provides a hands-on tutorial for getting started with Memvid. You'll learn how to create your first memory file, add documents, perform searches, and use basic retrieval features. This tutorial focuses on practical usage patterns and assumes you have already completed installation (see [Installation](#2.1) for setup instructions).

For detailed API documentation, see the language-specific reference pages: [Rust API](#4.2), [Node.js SDK](#4.3), [Python SDK](#4.4), or [Command Line Interface](#4.1). For architectural details about the file format and internal systems, see [Core Concepts](#3).

---

## Tutorial Overview

This tutorial covers the essential operations in a typical Memvid workflow:

| Step | Operation | Description |
|------|-----------|-------------|
| 1 | **Create** | Initialize a new `.mv2` memory file |
| 2 | **Put** | Add documents with optional metadata |
| 3 | **Commit** | Persist changes to disk |
| 4 | **Search** | Query documents using lexical or semantic search |
| 5 | **Timeline** | Browse documents chronologically |
| 6 | **Reopen** | Close and reopen the memory file |

---

## Basic Workflow Diagram

```mermaid
graph TD
    Start["Start Tutorial"] --> Create["Memvid::create(path)"]
    Create --> Enable["Enable Features<br/>(lex, vec, etc.)"]
    Enable --> Put["put_bytes() or<br/>put_bytes_with_options()"]
    Put --> MoreDocs{Add More<br/>Documents?}
    MoreDocs -->|Yes| Put
    MoreDocs -->|No| Commit["commit()"]
    Commit --> Search["search(SearchRequest)"]
    Search --> Timeline["timeline(TimelineQuery)"]
    Timeline --> Close["Drop/Close Memory"]
    Close --> Reopen["Memvid::open(path)"]
    Reopen --> Query["Query Again"]
    Query --> End["Tutorial Complete"]
```

**Sources:** [examples/basic_usage.rs:1-179](), [README.md:169-201]()

---

## Step 1: Create a New Memory File

The first step is creating a new `.mv2` file. This initializes an empty memory with a header, embedded WAL, and empty TOC.

### Rust Example

```rust
use memvid_core::{Memvid, Result};
use tempfile::tempdir;
use std::path::PathBuf;

fn main() -> Result<()> {
    // Create a temporary directory for our example
    let dir = tempdir().expect("failed to create temp dir");
    let path: PathBuf = dir.path().join("knowledge.mv2");

    // Create a new memory file
    let mut mem = Memvid::create(&path)?;
    println!("Memory created successfully at {:?}", path);
    Ok(())
}
```

### What Happens Internally

```mermaid
graph TD
    API["Memvid::create(path)"] --> Validate["ensure_single_file()"]
    Validate --> OpenFile["OpenOptions::new()<br/>.create().truncate()"]
    OpenFile --> Lock["FileLock::open_and_lock()"]
    Lock --> InitHeader["Initialize Header<br/>magic: MAGIC<br/>version: SPEC_VERSION"]
    InitHeader --> InitWAL["EmbeddedWal::open()<br/>WAL at offset WAL_OFFSET"]
    InitWAL --> InitTOC["Create empty TOC<br/>empty frames[]"]
    InitTOC --> WriteHeader["HeaderCodec::write()"]
    WriteHeader --> Sync["file.set_len(header.footer_offset)<br/>file.sync_all()"]
    Sync --> Return["Return Memvid instance"]
```

The `Memvid::create()` function performs these operations:
1. Validates no sidecar files exist (enforces single-file architecture) [src/memvid/lifecycle.rs:139]()
2. Acquires an exclusive file lock [src/memvid/lifecycle.rs:147]()
3. Writes the header at offset 0 (512 bytes) [src/memvid/lifecycle.rs:149-158](), [src/memvid/lifecycle.rs:167]()
4. Initializes the embedded WAL at offset 512 [src/memvid/lifecycle.rs:169]()
5. Creates an empty TOC structure [src/memvid/lifecycle.rs:160]()
6. Optionally enables lex index by default (if `lex` feature is enabled) [src/memvid/lifecycle.rs:162-165]()

**Sources:** [src/memvid/lifecycle.rs:135-267](), [README.md:171-176](), [examples/basic_usage.rs:12-22]()

---

## Step 2: Enable Search Features

Before adding documents, enable the search features you need. Memvid supports multiple search modalities controlled by feature flags.

### Enable Lexical Search (BM25)

```rust
// Enable full-text search with Tantivy
// This is often enabled by default if the 'lex' feature is compiled in.
// mem.enable_lex()?;
```

### Enable Vector Search (HNSW)

```rust
// Enable semantic vector search
// mem.enable_vec()?;
```

### Enable CLIP Visual Search

```rust
// Enable image embeddings (requires 'clip' feature)
// #[cfg(feature = "clip")]
// mem.enable_clip()?;
```

### Feature Enablement Diagram

```mermaid
graph TD
    Enable["enable_lex() / enable_vec()"] --> CheckEnabled{Already<br/>Enabled?}
    CheckEnabled -->|Yes| Return["Return Ok()"]
    CheckEnabled -->|No| SetFlag["Set flag:<br/>self.lex_enabled = true"]
    SetFlag --> InitIndex["Initialize Index:<br/>LexIndex::new() or<br/>VecIndex::new()"]
    InitIndex --> CreateManifest["Create Manifest Entry<br/>in toc.indexes"]
    CreateManifest --> MarkDirty["self.dirty = true"]
    MarkDirty --> ReturnOk["Return Ok()"]
```

**Sources:** [src/memvid/lifecycle.rs:162-260](), [README.md:146-159]()

---

## Step 3: Add Documents

Add documents using `put_bytes()` or `put_bytes_with_options()`. Each document becomes a **Smart Frame** with immutable content and metadata.

### Simple Put

```rust
// Add a document with just bytes
let frame_id = mem.put_bytes(b"Hello, Memvid! This is a simple text document.")?;
println!("Added frame {}", frame_id);
```

### Put with Metadata

```rust
use memvid_core::PutOptions;

// Add a document with rich metadata
let options = PutOptions::builder()
    .title("Meeting Notes")
    .uri("mv2://meetings/2024-01-15")
    .tag("project", "alpha")
    .tag("priority", "high")
    .build();

let frame_id = mem.put_bytes_with_options(
    b"Q4 planning discussion with stakeholders...",
    options
)?;
println!("Added frame {} (with metadata)", frame_id);
```

### Put Options

| Option | Type | Description |
|--------|------|-------------|
| `title` | `String` | Human-readable title |
| `uri` | `String` | Unique resource identifier (e.g., `mv2://docs/file.md`) |
| `tag(key, value)` | `(String, String)` | Key-value tags for filtering |
| `search_text` | `String` | Override text used for search indexing |
| `auto_tag` | `bool` | Extract tags automatically from content |
| `extract_dates` | `bool` | Extract dates for temporal search |

### Document Ingestion Pipeline

```mermaid
graph TD
    Input["put_bytes_with_options()"] --> ValidateWritable["ensure_writable()"]
    ValidateWritable --> ProcessDoc["DocumentProcessor::process()"]
    ProcessDoc --> ReaderRegistry["ReaderRegistry::find_reader()"]
    ReaderRegistry --> Extract["Reader::extract()<br/>(PDF, XLSX, DOCX)"]
    Extract --> Chunk["StructuralChunker::chunk()"]
    Chunk --> WALAppend["WalRecord::FrameInsert<br/>append to EmbeddedWal"]
    WALAppend --> IncrementSeq["pending_frame_inserts++"]
    IncrementSeq --> ReturnFrameId["Return frame_id"]
```

The `put_bytes_with_options()` flow:
1. Ensures the memory is writable (upgrades lock if needed)
2. Routes the document through the `ReaderRegistry` to detect format
3. Extracts text, tables, images using format-specific readers
4. Performs smart chunking (preserving tables and structure)
5. Appends a `WalRecord::FrameInsert` to the embedded WAL
6. Increments `pending_frame_inserts` counter
7. Returns the predicted `frame_id`

**Sources:** [examples/basic_usage.rs:27-65](), [README.md:178-185](), [src/memvid/lifecycle.rs:602-630]()

---

## Step 4: Commit Changes

Changes are buffered in the embedded WAL until you call `commit()`. This ensures crash safety and atomic writes.

```rust
// Persist all pending changes
mem.commit()?;
println!("Committed all changes\n");
```

### Commit Process Diagram

```mermaid
graph TD
    Commit["commit()"] --> FlushTantivy["flush_tantivy()"]
    FlushTantivy --> ReplayWAL["Replay WAL Entries"]
    ReplayWAL --> MaterializeFrames["Materialize Frames<br/>to toc.frames[]"]
    MaterializeFrames --> RebuildIndexes["Rebuild Indexes"]
    RebuildIndexes --> BuildLex["Build Lex Segments<br/>(Tantivy)"]
    RebuildIndexes --> BuildVec["Build Vec Segments<br/>(HNSW)"]
    RebuildIndexes --> BuildTime["Build Time Segments"]
    BuildLex --> WriteTOC["rewrite_toc_footer()"]
    BuildVec --> WriteTOC
    BuildTime --> WriteTOC
    WriteTOC --> UpdateHeader["Update Header<br/>toc_checksum"]
    UpdateHeader --> Fsync["file.sync_all()"]
    Fsync --> ZeroWAL["Zero WAL Region"]
    ZeroWAL --> MarkClean["self.dirty = false"]
    MarkClean --> Done["Commit Complete"]
```

The commit operation:
1. Flushes the Tantivy lexical index (if enabled)
2. Replays pending WAL entries
3. Materializes frames into `toc.frames`
4. Rebuilds search indexes (lex, vec, time)
5. Writes the new TOC/footer with segment manifests
6. Updates the header checksum
7. Calls `fsync()` to ensure durability
8. Zeros out the WAL region for next batch

**Sources:** [examples/basic_usage.rs:68-69](), [src/memvid/lifecycle.rs:441-453]()

---

## Step 5: Search Documents

Query documents using the `search()` method with a `SearchRequest`. Memvid automatically selects the best available search engine (Tantivy, HNSW, or hybrid).

### Basic Search

```rust
use memvid_core::SearchRequest;

let request = SearchRequest {
    query: "memvid".into(),
    top_k: 10,
    snippet_chars: 200,
    ..Default::default()
};

let response = mem.search(request)?;
println!("Found {} hits in {}ms", response.total_hits, response.elapsed_ms);

for hit in response.hits {
    println!("Frame {}: {}", hit.frame_id, hit.title.unwrap_or_default());
    println!("  Snippet: {}", hit.text);
}
```

### Search with Filters

```rust
let request = SearchRequest {
    query: "documentation".into(),
    top_k: 10,
    snippet_chars: 100,
    scope: Some("mv2://docs/".to_string()), // Filter by URI prefix
    ..Default::default()
};

let response = mem.search(request)?;
println!("Found {} hits for 'documentation' in scope 'mv2://docs/'", response.total_hits);
```

### Search Request Parameters

| Field | Type | Description |
|-------|------|-------------|
| `query` | `String` | Search query text |
| `top_k` | `usize` | Maximum number of results |
| `snippet_chars` | `usize` | Snippet length for each hit |
| `uri` | `Option<String>` | Filter by exact URI |
| `scope` | `Option<String>` | Filter by URI prefix |
| `cursor` | `Option<String>` | Pagination cursor |
| `temporal` | `Option<TemporalFilter>` | Filter by date range (requires `temporal_track` feature) |
| `acl_context` | `Option<AclContext>` | Access control context |
| `acl_enforcement_mode` | `AclEnforcementMode` | How ACLs are applied (Audit/Enforce) |

### Search Engine Selection

```mermaid
graph TD
    SearchReq["search(SearchRequest)"] --> CheckEngines{Available<br/>Engines?}
    CheckEngines -->|Tantivy + Vec| Hybrid["Hybrid Search<br/>RRF Fusion"]
    CheckEngines -->|Tantivy Only| LexSearch["LexIndex::search()"]
    CheckEngines -->|Vec Only| VecSearch["VecIndex::search()"]
    CheckEngines -->|Neither| Sketch["SketchTrack::search()<br/>Fallback SimHash"]
    
    Hybrid --> TantivyQuery["TantivyEngine::search()"]
    Hybrid --> VecQuery["VecIndex::search()"]
    TantivyQuery --> RRF["Reciprocal Rank Fusion<br/>k=60"]
    VecQuery --> RRF
    
    LexSearch --> ApplyFilters["Apply Filters<br/>(scope, temporal, ACL)"]
    VecSearch --> ApplyFilters
    RRF --> ApplyFilters
    Sketch --> ApplyFilters
    
    ApplyFilters --> GenerateSnippets["Generate Snippets<br/>with context windows"]
    GenerateSnippets --> RecencyBoost["Apply Recency Boost<br/>exponential decay"]
    RecencyBoost --> ReturnResponse["Return SearchResponse"]
```

**Sources:** [examples/basic_usage.rs:84-137](), [src/memvid/lifecycle.rs:674-725](), [src/memvid/acl.rs:97-137]()

---

## Step 6: Browse Timeline

The timeline provides chronological access to all documents, ordered by insertion timestamp.

```rust
use memvid_core::TimelineQuery;

// Get all documents in chronological order
let timeline = mem.timeline(TimelineQuery::default())?;
println!("Timeline (chronological view):");
for entry in timeline {
    println!("[{}] {} - {}", 
        entry.frame_id,
        entry.uri.as_deref().unwrap_or("(no uri)"),
        entry.preview.chars().take(40).collect::<String>()
    );
}
println!();
```

### Timeline with Filters

```rust
use std::num::NonZeroU64;

// Get most recent 5 documents in reverse order
let query = TimelineQuery {
    limit: NonZeroU64::new(5),
    reverse: true,
    ..Default::default()
};

let recent = mem.timeline(query)?;
println!("Most recent 5 documents:");
for entry in recent {
    println!("[{}] {} - {}", 
        entry.frame_id,
        entry.uri.as_deref().unwrap_or("(no uri)"),
        entry.preview.chars().take(40).collect::<String>()
    );
}
println!();
```

### Timeline Query Parameters

| Field | Type | Description |
|-------|------|-------------|
| `limit` | `Option<NonZeroU64>` | Maximum number of entries |
| `since` | `Option<u64>` | Filter by start timestamp (Unix epoch) |
| `until` | `Option<u64>` | Filter by end timestamp |
| `reverse` | `bool` | Reverse chronological order (newest first) |
| `temporal` | `Option<TemporalFilter>` | Date-based filtering (requires `temporal_track`) |

**Sources:** [examples/basic_usage.rs:139-153](), [src/memvid/lifecycle.rs:632-671]()

---

## Step 7: Reopen and Query

Close the memory and reopen it to verify persistence. The `.mv2` file contains all data and indexes in a single self-contained file.

```rust
// Close the memory
drop(mem);

// Reopen in read-write mode
let reopened = Memvid::open(&path)?; // Use the path from Step 1

// Verify data persisted
let stats = reopened.stats()?;
println!("Reopened successfully!");
println!("Frame count after reopen: {}", stats.frame_count);
println!();

// Query again
let request = SearchRequest {
    query: "planning".into(),
    top_k: 10,
    snippet_chars: 200,
    ..Default::default()
};
let response = reopened.search(request)?;
println!("Query 'planning' after reopen: Found {} hits", response.total_hits);
```

### Open Modes

```mermaid
graph TD
    OpenFile["Open .mv2 File"] --> ChooseMode{Open Mode}
    
    ChooseMode -->|Exclusive Write| Exclusive["Memvid::open(path)"]
    ChooseMode -->|Shared Read| ReadOnly["Memvid::open_read_only(path)"]
    
    Exclusive --> AcquireLock["FileLock::open_and_lock()<br/>LockMode::Exclusive"]
    ReadOnly --> AcquireShared["FileLock::acquire_with_mode()<br/>LockMode::Shared"]
    
    AcquireLock --> LoadHeader["HeaderCodec::read()"]
    AcquireShared --> LoadSnapshot["load_tail_snapshot()"]
    
    LoadHeader --> RecoverTOC{TOC Valid?}
    RecoverTOC -->|Yes| LoadIndexes["Load Indexes"]
    RecoverTOC -->|No| RecoverFooter["recover_toc()<br/>find_last_valid_footer()"]
    RecoverFooter --> LoadIndexes
    
    LoadSnapshot --> LoadIndexes
    
    LoadIndexes --> LoadLex["Load LexIndex<br/>(if manifest exists)"]
    LoadIndexes --> LoadVec["Load VecIndex<br/>(if manifest exists)"]
    LoadIndexes --> LoadTime["Load Time Index"]
    
    LoadLex --> InitTantivy["init_tantivy()"]
    LoadVec --> RecoverWAL["recover_wal()"]
    LoadTime --> RecoverWAL
    InitTantivy --> RecoverWAL
    
    RecoverWAL --> ReturnInstance["Return Memvid Instance"]
```

| Method | Lock Mode | Recovery | Use Case |
|--------|-----------|----------|----------|
| `Memvid::open(path)` | Exclusive | Yes | Read-write operations, modifications |
| `Memvid::open_read_only(path)` | Shared | No | Concurrent read-only access |
| `Memvid::try_open(path)` | Exclusive | Yes | Non-blocking open for repair tools |

**Sources:** [examples/basic_usage.rs:155-165](), [src/memvid/lifecycle.rs:308-445](), [src/memvid/lifecycle.rs:448-569]()

---

## Multi-Language Usage Examples

### Node.js SDK

```javascript
const { Memvid } = require('@memvid/sdk');

async function main() {
    // Create memory
    const mem = await Memvid.create('knowledge.mv2');
    
    // Add document
    await mem.putBytes(Buffer.from('Hello, Memvid!'));
    await mem.commit();
    
    // Search
    const response = await mem.search({
        query: 'memvid',
        topK: 10,
        snippetChars: 200
    });
    
    console.log(`Found ${response.totalHits} hits`);
}
```

### Python SDK

```python
from memvid import Memvid, PutOptions, SearchRequest

# Create memory
mem = Memvid.create('knowledge.mv2')

# Add document with metadata
options = PutOptions.builder() \
    .title('Meeting Notes') \
    .uri('mv2://meetings/2024-01-15') \
    .build()
mem.put_bytes_with_options(b'Q4 planning...', options)
mem.commit()

# Search
request = SearchRequest(query='planning', top_k=10)
response = mem.search(request)

for hit in response.hits:
    print(f'{hit.title}: {hit.text}')
```

### CLI

```bash
# Create memory
memvid create knowledge.mv2

# Add document
echo "Hello, Memvid!" | memvid put knowledge.mv2 \
    --title "First Document" \
    --uri "mv2://docs/hello.txt"

# Search
memvid find knowledge.mv2 "memvid" --limit 10

# Timeline
memvid timeline knowledge.mv2 --limit 5 --reverse
```

**Sources:** [README.md:120-130]()

---

## Working with Different Document Formats

Memvid automatically detects and extracts content from multiple document formats using the `ReaderRegistry`.

### Supported Formats

| Format | Reader | Features |
|--------|--------|----------|
| PDF | `PdfReader` | Text extraction, page-by-page chunking |
| XLSX | `XlsxReader` | Table detection, header-aware chunking |
| DOCX | `DocxReader` | Paragraph extraction, formatting preservation |
| PPTX | `PptxReader` | Slide-by-slide extraction |
| XLS | `XlsReader` | Legacy Excel support |
| Text | `PassthroughReader` | Plain text, markdown, HTML |

### Document Processing Flow

```mermaid
graph LR
    Input["Document Bytes"] --> DetectFormat["ReaderRegistry::find_reader()<br/>MIME type + magic bytes"]
    DetectFormat --> PdfPath["PdfReader"]
    DetectFormat --> XlsxPath["XlsxReader"]
    DetectFormat --> DocxPath["DocxReader"]
    DetectFormat --> FallbackPath["PassthroughReader"]
    
    PdfPath --> ExtractText["Extract Text<br/>pdfium/lopdf"]
    XlsxPath --> DetectTables["detect_tables()<br/>SheetGrid analysis"]
    DocxPath --> ExtractParagraphs["Extract Paragraphs"]
    FallbackPath --> RawText["Raw Text"]
    
    ExtractText --> SymSpell["SymSpell Cleanup<br/>(if enabled)"]
    DetectTables --> ChunkWorkbook["chunk_workbook()<br/>Header-value pairs"]
    ExtractParagraphs --> StructuralChunk["StructuralChunker"]
    RawText --> StructuralChunk
    
    SymSpell --> StructuralChunk
    ChunkWorkbook --> StructuralChunk
    
    StructuralChunk --> ExtractedDoc["ExtractedDocument"]
```

### Example: PDF Ingestion

```rust
use std::fs;
use memvid_core::{Memvid, PutOptions, Result};
use tempfile::tempdir;
use std::path::PathBuf;

fn main() -> Result<()> {
    let dir = tempdir().expect("failed to create temp dir");
    let mv2_path: PathBuf = dir.path().join("paper.mv2");
    let mut mem = Memvid::create(&mv2_path)?;

    // Assuming "examples/1706.03762v7.pdf" exists in your project root
    let pdf_path = PathBuf::from("examples/1706.03762v7.pdf"); 
    let pdf_bytes = fs::read(&pdf_path)?;

    // Add with metadata
    let options = PutOptions::builder()
        .title("Research Paper: Attention Is All You Need")
        .uri("mv2://papers/attention.pdf")
        .tag("category", "research")
        .build();

    let frame_id = mem.put_bytes_with_options(&pdf_bytes, options)?;
    mem.commit()?;
    println!("Ingested PDF as frame {}", frame_id);
    Ok(())
}
```
**Sources:** [examples/pdf_ingestion.rs:1-150]()

### Example: Excel Table Extraction

```rust
// XLSX files automatically get table-aware chunking
// This example assumes you have an 'data.xlsx' file to read.
// let xlsx_bytes = fs::read("data.xlsx")?;

// let options = PutOptions::builder()
//     .title("Sales Report Q4")
//     .uri("mv2://reports/q4-sales.xlsx")
//     .build();

// mem.put_bytes_with_options(&xlsx_bytes, options)?;
// mem.commit()?;

// Tables are preserved in chunk structure
// Headers are paired with values for semantic search
```

**Sources:** [src/reader/mod.rs:1-221](), [src/reader/xlsx.rs:1-229]()

---

## Next Steps

Now that you've completed the basic tutorial, explore these advanced topics:

- **[Smart Frames and Memory Model](#3.1)** - Learn about immutable frames, append-only architecture, and time-travel debugging
- **[Feature System](#3.3)** - Enable vector search, CLIP visual embeddings, Whisper transcription, and more
- **[Search Indexes](#5.2)** - Deep dive into lexical (Tantivy), vector (HNSW), and hybrid search
- **[RAG and Ask System](#5.5)** - Use retrieval-augmented generation for question answering
- **[Multi-modal Content Processing](#5.4)** - Work with images, audio, and structured documents

For API details, see your language-specific reference:
- **[Rust API](#4.2)** - Full API documentation with type signatures
- **[Node.js SDK](#4.3)** - JavaScript/TypeScript bindings
- **[Python SDK](#4.4)** - Python API with examples
- **[Command Line Interface](#4.1)** - Command-line interface reference

**Sources:** [README.md:1-517](), [examples/basic_usage.rs:1-179]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [src/constants.rs](src/constants.rs)
- [src/enrich/rules.rs](src/enrich/rules.rs)
- [src/io/header.rs](src/io/header.rs)
- [src/toc.rs](src/toc.rs)
- [src/types/mod.rs](src/types/mod.rs)

</details>



This page introduces the fundamental concepts and design philosophy behind Memvid's architecture. It explains how Smart Frames, the Living Memory Engine, and Capsule Context work together to create a portable, append-only AI memory system.

For detailed implementation of the `.mv2` file format, see [The .mv2 File Format](#3.2). For specifics on Smart Frames' internal structure, see [Smart Frames and Memory Model](#3.1). For information on enabling different capabilities through feature flags, see [Feature System](#3.3).

## Design Philosophy

Memvid is designed as a **single-file memory system** that eliminates the need for databases, servers, or multiple sidecar files. The core philosophy draws inspiration from video encoding to organize memory as an **append-only sequence of immutable Smart Frames**.

This design enables:
- **Portability**: Memory capsules can be copied, shared, and versioned like any file
- **Crash Safety**: Immutable frames with write-ahead logging prevent corruption
- **Time-Travel**: Query any historical state without rebuilding indexes
- **Infrastructure-Free**: No databases, servers, or complex deployment requirements
- **Model-Agnostic**: Works with any embedding model or LLM

The system packages data, embeddings, search structures, and metadata into a single `.mv2` file that behaves like a rewindable memory timeline.

**Sources:** [README.md:58-63]()

## Smart Frames: The Atomic Unit

A **Smart Frame** is the fundamental unit of memory in Memvid. Like frames in video encoding, each Smart Frame is an immutable, self-contained unit that stores:

- Content (text, embeddings, or binary data)
- Timestamp for chronological ordering
- Checksum for integrity verification
- Basic metadata (title, URI, tags)

Frames are never modified after creation. All updates append new frames, creating a complete history of how knowledge evolves over time.

```mermaid
graph TB
    subgraph "Smart Frame Creation API"
        App["Application"]
        PutCall["Memvid::put_bytes_with_options()"]
        Builder["PutOptions::builder()"]
        
        App --> Builder
        Builder --> Title[".title()"]
        Builder --> URI[".uri()"]
        Builder --> Tags[".tag()"]
        Builder --> Build[".build()"]
        
        Build --> PutOpts["PutOptions"]
        App --> PutCall
        PutOpts --> PutCall
    end
    
    subgraph "Frame Internal Structure"
        PutCall --> FrameDesc["FrameDescriptor"]
        
        FrameDesc --> FrameID["frame_id: u64"]
        FrameDesc --> Status["status: FrameStatus"]
        FrameDesc --> Payload["payload_offset: u64"]
        FrameDesc --> Checksum["checksum: u64"]
        FrameDesc --> Timestamp["created_at: i64"]
        FrameDesc --> Meta["metadata: Metadata"]
        
        Meta --> MetaTitle["title: Option<String>"]
        Meta --> MetaURI["uri: Option<String>"]
        Meta --> MetaTags["tags: HashMap<String,String>"]
    end
    
    subgraph "Storage in .mv2"
        FrameDesc --> TOC["Toc<br/>frames: Vec<Frame>"]
        Payload --> DataRegion["Data Region<br/>Compressed payload"]
    end
    
    Status --> Committed["FrameStatus::Committed"]
    Committed --> Immutable["Immutable - Never Modified"]
```

**Diagram: Smart Frame Creation and Storage**

The `PutOptions::builder()` API configures frame metadata, which becomes part of the `Frame` struct (aliased from `FrameDescriptor` in `src/types/mod.rs`) stored in the `Toc` footer. Frames transition to `FrameStatus::Committed` after the `commit()` call, becoming immutable.

**Sources:** [README.md:65-80](), [src/types/mod.rs:41](), [src/toc.rs:24-57]()

### Frame Characteristics

| Property | Description |
|----------|-------------|
| **Immutability** | Frames never change after commit |
| **Timestamped** | Chronologically ordered by creation time |
| **Verified** | Checksums ensure data integrity |
| **Grouped** | Frames cluster for efficient compression |
| **Parallel** | Independent frames can be read concurrently |

**Sources:** [README.md:74-79]()

## Living Memory Engine

The **Living Memory Engine** is Memvid's core concept for continuous memory evolution. Unlike static databases, Memvid treats memory as a living system that:

- **Appends continuously** across sessions without overwriting history
- **Branches** to explore alternate memory states (via temporal anchors)
- **Evolves** as new information is added over time
- **Maintains context** across application restarts

The engine operates through the `Memvid` struct in [memvid-core/src/lib.rs](), which provides the primary API for memory operations:

```mermaid
graph TB
    subgraph "Memvid Struct API"
        MemvidStruct["Memvid"]
        
        CreateAPI["Memvid::create(path)"]
        OpenAPI["Memvid::open(path)"]
        OpenRO["Memvid::open_read_only(path)"]
        
        CreateAPI --> MemvidStruct
        OpenAPI --> MemvidStruct
        OpenRO --> MemvidStruct
    end
    
    subgraph "Mutation Operations"
        MemvidStruct --> PutBytes["put_bytes_with_options(data, PutOptions)"]
        MemvidStruct --> PutParallel["put_parallel(batch)"]
        PutBytes --> WALAppend["WAL::append()"]
        PutParallel --> WALAppend
        
        WALAppend --> CommitCall["commit()"]
        CommitCall --> Materialize["materialize_wal_to_toc()"]
        Materialize --> RebuildIdx["rebuild_indexes()"]
        RebuildIdx --> Fsync["fsync()"]
    end
    
    subgraph "Query Operations"
        MemvidStruct --> SearchAPI["search(SearchRequest)"]
        MemvidStruct --> TimelineAPI["timeline(TimelineQuery)"]
        MemvidStruct --> GetFrame["get_frame(frame_id)"]
        
        SearchAPI --> LexEngine["LexEngine / VecEngine"]
        TimelineAPI --> TimeIndex["TimeIndex"]
        GetFrame --> TOCLookup["Toc.frames"]
    end
    
    subgraph "Internal State"
        MemvidStruct --> FileHandle["File (exclusive lock)"]
        MemvidStruct --> TOCCache["Toc (in-memory)"]
        MemvidStruct --> WALState["WAL region"]
        MemvidStruct --> IndexCache["IndexManifests"]
    end
```

**Diagram: Memvid Struct API and State Management**

The `Memvid` struct manages file access, WAL state, and in-memory `Toc` cache. All mutations flow through the WAL before being committed to immutable frames.

**Sources:** [README.md:85-101]()

### Memory Lifecycle

The Living Memory Engine follows this lifecycle:

| Phase | Code API | Internal Operation | Result |
|-------|----------|-------------------|--------|
| **Initialize** | `Memvid::create(path)` or `Memvid::open(path)` | Load header, parse TOC, acquire file lock | `Memvid` instance ready |
| **Append** | `put_bytes_with_options(data, opts)` | Serialize frame to WAL region | WAL contains pending frame |
| **Stage** | Multiple `put_*()` calls | Accumulate frames in WAL (1-64MB) | Pending batch |
| **Commit** | `commit()` | `materialize_wal_to_toc()`, rebuild indexes, fsync | Immutable frames in TOC |
| **Query** | `search(SearchRequest)` or `timeline()` | Query Lex/Vec/Time indexes | `SearchResponse` or `Vec<Frame>` |
| **Persist** | Automatic on `commit()` | All state serialized to `.mv2` file | Single-file persistence |

```mermaid
graph LR
    Create["Memvid::create()"]
    Put1["put_bytes_with_options()"]
    Put2["put_bytes_with_options()"]
    PutN["put_bytes_with_options()"]
    Commit["commit()"]
    Search["search()"]
    
    Create --> Put1
    Put1 --> WAL1["WAL entry 1"]
    Put2 --> WAL2["WAL entry 2"]
    PutN --> WALN["WAL entry N"]
    
    WAL1 --> Commit
    WAL2 --> Commit
    WALN --> Commit
    
    Commit --> Frame1["Frame 1 (Committed)"]
    Commit --> Frame2["Frame 2 (Committed)"]
    Commit --> FrameN["Frame N (Committed)"]
    
    Frame1 --> SearchIdx["Lex/Vec/Time Indexes"]
    Frame2 --> SearchIdx
    FrameN --> SearchIdx
    
    SearchIdx --> Search
    Search --> Results["SearchResponse"]
```

**Diagram: Lifecycle from Put to Search**

Multiple `put_bytes_with_options()` calls accumulate in the WAL. The `commit()` operation materializes them into immutable frames and rebuilds indexes for subsequent `search()` queries.

**Sources:** [README.md:85-101]()

## Capsule Context

A **Capsule Context** is Memvid's term for a self-contained `.mv2` memory file. Each capsule:

- Contains all data, indexes, and metadata in a single file
- Can be shared, versioned, and backed up like any file
- Optionally supports rules and expiry policies
- May be encrypted as `.mv2e` for sensitive data

```mermaid
graph TB
    subgraph ".mv2 File Layout"
        Header["Header<br/>4096 bytes<br/>MAGIC: MV2\\0<br/>footer_offset<br/>toc_checksum"]
        
        WALRegion["WAL Region<br/>WAL_OFFSET<br/>WAL_SIZE_TINY to WAL_SIZE_XLARGE<br/>Uncommitted frames"]
        
        DataRegion["Data Region<br/>Frame payloads<br/>Zstd compressed"]
        
        IndexRegion["Index Region"]
        LexSegs["Lex Segments<br/>Tantivy files"]
        VecSegs["Vec Segments<br/>HNSW graphs"]
        TimeSegs["Time Segments<br/>Chronological"]
        
        IndexRegion --> LexSegs
        IndexRegion --> VecSegs
        IndexRegion --> TimeSegs
        
        Footer["Toc Footer<br/>frames: Vec<Frame><br/>indexes: IndexManifests<br/>segment_catalog: SegmentCatalog"]
        
        Magic["MV2FOOT! magic<br/>Last 8 bytes"]
    end
    
    Header -.->|footer_offset| Footer
    Header -.->|wal_offset| WALRegion
    
    Footer --> Magic
    
    SingleFile[".mv2 File<br/>No .wal, .lock, .shm sidecars"]
    Portable["Portable<br/>cp/scp/rsync"]
    Encrypted[".mv2e Variant<br/>AES-GCM encryption"]
    
    Magic --> SingleFile
    SingleFile --> Portable
    SingleFile --> Encrypted
```

**Diagram: .mv2 Capsule File Structure**

The `.mv2` format stores header pointers to WAL and footer regions. The `Toc` contains `Frame` entries and `IndexManifests` structures. The `MV2FOOT!` magic bytes enable backward scanning for recovery.

**Sources:** [src/constants.rs:3-4](), [src/constants.rs:3-4](), [src/constants.rs:23-33](), [src/io/header.rs:134-142](), [src/types/mod.rs:48-51](), [src/toc.rs:24-57]()

### Capsule Properties

| Property | Description | Benefit |
|----------|-------------|---------|
| **Single File** | Everything in one `.mv2` | Easy to backup, share, version |
| **Portable** | No environment dependencies | Works offline, no servers needed |
| **Self-Contained** | Includes data + indexes | No rebuilding on transfer |
| **Encrypted Option** | `.mv2e` variant | Password-based protection |
| **No Sidecars** | No `.wal`, `.lock`, `.shm` | Clean filesystem, atomic moves |

**Sources:** [README.md:58-63](), [.gitignore:1-11]()

## Append-Only Architecture

Memvid implements a strict **append-only architecture** where data is never modified in place. This design choice provides several guarantees:

- **Crash Safety**: Partial writes cannot corrupt existing data
- **Historical Queries**: Any past state remains accessible
- **Concurrent Reads**: Multiple readers never block each other
- **Simplified Reasoning**: No complex locking or consistency issues
- **Time-Travel Debugging**: Rewind to any previous memory state

```mermaid
graph TD
    Write["Application Write"]
    
    subgraph "Append-Only Write Path"
        PutCall["put_bytes_with_options()"]
        WALWrite["WAL Append"]
        WALSync["fsync() to disk"]
        CommitCall["commit()"]
        FrameCreate["Create Immutable Frame"]
        IndexUpdate["Update Indexes"]
        WALClear["Clear WAL"]
    end
    
    Write --> PutCall
    PutCall --> WALWrite
    WALWrite --> WALSync
    WALSync --> CommitCall
    CommitCall --> FrameCreate
    FrameCreate --> IndexUpdate
    IndexUpdate --> WALClear
    
    FrameCreate --> NeverModify["Never Modify<br/>Existing Frames"]
    FrameCreate --> AlwaysAppend["Always Append<br/>New Frames"]
    
    Timeline1["Frame 1"]
    Timeline2["Frame 2"]
    Timeline3["Frame 3"]
    TimelineN["Frame N"]
    
    AlwaysAppend --> Timeline1
    Timeline1 --> Timeline2
    Timeline2 --> Timeline3
    Timeline3 --> TimelineN
```

**Diagram: Append-Only Write Flow**

All writes go through the WAL before being committed as immutable frames. Existing frames are never modified, ensuring crash safety and enabling time-travel queries.

**Sources:** [README.md:74-75]()

### Append-Only Benefits

**Crash Recovery**: The embedded WAL ensures that uncommitted writes can be recovered or discarded after a crash. Committed frames are guaranteed to be durable and immutable.

**Time-Travel Debugging**: Query any historical state by specifying a timestamp or frame ID. The complete history remains accessible without rebuilding indexes.

**Simplified Concurrency**: Readers never block each other or writers, since frames are immutable once committed. No complex locking protocols needed.

**Sources:** [README.md:74-75](), [README.md:91-92]()

## Feature System Overview

Memvid uses Rust's **feature flags** to enable a modular capability system. The core provides frame-based storage, while optional features add specialized functionality:

| Feature Flag | Capability | Key Code Entities | Dependencies |
|---------|-----------|-------------------|--------------|
| `lex` | Full-text search with BM25 ranking | `LexIndexManifest`, `TantivySegmentDescriptor` | `tantivy` |
| `vec` | Vector similarity search | `VecIndexManifest`, `VecSegmentDescriptor` | `ort`, `hnsw` |
| `pdf_extract` | Pure Rust PDF text extraction | `pdf-extract` crate | `pdf-extract` |
| `clip` | Visual embeddings for images | `clip` feature in `Cargo.toml` | `vec`, `image`, `ndarray`, `rayon`, `tokenizers` |
| `whisper` | Audio transcription | `whisper` feature in `Cargo.toml` | `symphonia`, `rubato`, `tokenizers`, `candle-core`, `candle-nn`, `candle-transformers`, `hf-hub`, `byteorder` |
| `api_embed` | Cloud API embeddings | `api_embed` feature in `Cargo.toml` | `reqwest` |
| `temporal_track` | Natural language date parsing | `TemporalTrackManifest`, `TemporalAnchor`, `TemporalMention` | `interim` (for `temporal_enrich`) |
| `parallel_segments` | Multi-threaded ingestion | `parallel_segments` feature in `Cargo.toml` | `num_cpus`, `crossbeam-channel` |
| `encryption` | Password-based `.mv2e` files | `encryption` feature in `Cargo.toml` | `argon2`, `aes-gcm`, `rand`, `zeroize` |
| `symspell_cleanup` | PDF text repair | `symspell_cleanup` feature in `Cargo.toml` | `symspell` |

```mermaid
graph TB
    subgraph "Feature Flag Configuration"
        CargoToml["Cargo.toml"]
        Features["[features] section"]
        
        CargoToml --> Features
        
        Features --> LexFlag["lex = ['dep:tantivy']"]
        Features --> VecFlag["vec = ['dep:ort', 'dep:hnsw', 'dep:ndarray', 'dep:tokenizers', 'dep:space', 'dep:rand', 'dep:rand_pcg']"]
        Features --> PdfFlag["pdf_extract = ['dep:pdf-extract']"]
        Features --> ClipFlag["clip = ['vec', 'dep:image', 'dep:ndarray', 'dep:rayon', 'dep:tokenizers']"]
        Features --> WhisperFlag["whisper = ['dep:symphonia', 'dep:rubato', 'dep:tokenizers', 'dep:candle-core', 'dep:candle-nn', 'dep:candle-transformers', 'dep:hf-hub', 'dep:byteorder']"]
    end
    
    subgraph "Conditional Compilation"
        LexFlag --> LexCode["#[cfg(feature = 'lex')]<br/>LexEngine impl"]
        VecFlag --> VecCode["#[cfg(feature = 'vec')]<br/>VecEngine impl"]
        ClipFlag --> ClipCode["#[cfg(feature = 'clip')]<br/>ClipEmbedder impl"]
    end
    
    subgraph "Runtime Availability"
        LexCode --> MemvidSearch["Memvid::search()<br/>uses LexEngine"]
        VecCode --> MemvidSearch
        ClipCode --> VecSearch["Memvid::vec_search()<br/>uses ClipEmbedder"]
    end
```

**Diagram: Feature Flag System Architecture**

Feature flags control conditional compilation via `#[cfg(feature = "...")]` attributes. Code paths are only compiled if the corresponding feature is enabled in `Cargo.toml`.

**Sources:** [README.md:146-160](), [Cargo.toml:103-133]()

### Feature Combinations

```mermaid
graph TB
    MinCore["memvid-core<br/>(Base)"]
    
    subgraph "Search Features"
        Lex["lex feature<br/>Tantivy BM25"]
        Vec["vec feature<br/>HNSW + ONNX"]
    end
    
    subgraph "Content Features"
        PDF["pdf_extract feature<br/>PDF Text"]
        CLIP["clip feature<br/>Visual Embeddings"]
        Whisper["whisper feature<br/>Audio Transcription"]
    end
    
    subgraph "Advanced Features"
        Temporal["temporal_track feature<br/>Date Parsing"]
        Parallel["parallel_segments feature<br/>Multi-threading"]
        Encrypt["encryption feature<br/>AES-GCM"]
    end
    
    MinCore --> Lex
    MinCore --> Vec
    MinCore --> PDF
    MinCore --> CLIP
    MinCore --> Whisper
    MinCore --> Temporal
    MinCore --> Parallel
    MinCore --> Encrypt
    
    Default["Default Build<br/>lex + pdf_extract + simd"]
    AllFeatures["Full Build<br/>All Features"]
    Custom["Custom Build<br/>Selected Features"]
    
    Lex -.-> Default
    PDF -.-> Default
    
    Lex -.-> AllFeatures
    Vec -.-> AllFeatures
    CLIP -.-> AllFeatures
```

**Diagram: Feature Flag Architecture**

The base `memvid-core` provides frame storage, with optional features compiled based on Cargo feature flags. Default builds include `lex`, `pdf_extract`, and `simd`.

**Sources:** [README.md:146-160](), [Cargo.toml:100-101]()

### Enabling Features

Features are enabled in `Cargo.toml`:

```toml
[dependencies]
memvid-core = { version = "2.0", features = ["lex", "vec", "temporal_track"] }
```

Or via command line:

```bash
cargo build --release --features "lex,vec,clip"
```

Default features include `lex`, `pdf_extract`, and `simd`. To disable defaults:

```toml
[dependencies]
memvid-core = { version = "2.0", default-features = false, features = ["vec"] }
```

For complete feature flag documentation and usage examples, see [Feature System](#3.3).

**Sources:** [README.md:139-147](), [Cargo.toml:100-101]()

## How Concepts Work Together

The core concepts integrate to form a cohesive memory system:

```mermaid
graph TB
    subgraph "Application Layer"
        App["Application Code"]
        
        CreateCall["Memvid::create()"]
        PutCall["put_bytes_with_options(data, PutOptions)"]
        CommitCall["commit()"]
        SearchCall["search(SearchRequest)"]
        
        App --> CreateCall
        App --> PutCall
        App --> CommitCall
        App --> SearchCall
    end
    
    subgraph "Living Memory Engine"
        MemvidStruct["Memvid struct"]
        
        CreateCall --> MemvidStruct
        
        MemvidStruct --> WALAppend["WAL::append()"]
        PutCall --> WALAppend
        
        MemvidStruct --> MaterializeWAL["materialize_wal_to_toc()"]
        CommitCall --> MaterializeWAL
        
        MaterializeWAL --> FrameDesc["Frame (Committed)"]
        FrameDesc --> RebuildIdx["rebuild_indexes()"]
    end
    
    subgraph "Smart Frames + Append-Only"
        FrameDesc --> TOCEntry["Toc.frames: Vec<Frame>"]
        TOCEntry --> Immutable["Immutable - Never Modified"]
        
        FrameDesc --> PayloadOffset["payload_offset pointer"]
        PayloadOffset --> DataRegion["Data Region (compressed)"]
    end
    
    subgraph "Feature-Enabled Indexes"
        RebuildIdx --> LexBuild["#[cfg(feature='lex')]<br/>build_lex_segments()"]
        RebuildIdx --> VecBuild["#[cfg(feature='vec')]<br/>build_vec_segments()"]
        RebuildIdx --> TimeBuild["build_time_segments()"]
        
        LexBuild --> LexSegs["LexIndexManifest"]
        VecBuild --> VecSegs["VecIndexManifest"]
        TimeBuild --> TimeSegs["TimeIndexManifest"]
    end
    
    subgraph "Capsule Context .mv2"
        TOCEntry --> Footer["Toc Footer"]
        LexSegs --> Footer
        VecSegs --> Footer
        TimeSegs --> Footer
        DataRegion --> Footer
        
        Footer --> SingleFile[".mv2 File<br/>Portable"]
    end
    
    SearchCall --> LexSegs
    SearchCall --> VecSegs
    SearchCall --> TimeSegs
    SearchCall --> Results["SearchResponse"]
```

**Diagram: Integrated Concept Flow with Code Entities**

Applications use the `Memvid` API to append frames through `WAL::append()`, commit via `materialize_wal_to_toc()`, and query through feature-enabled indexes. All state persists in the single `.mv2` file.

**Sources:** [README.md:58-101](), [src/types/mod.rs:41](), [src/types/mod.rs:48-51](), [src/toc.rs:24-57]()

### Conceptual Integration Points

1.  **Smart Frames + Living Engine**: The `Memvid` struct continuously appends `Frame` entries via `put_bytes_with_options()`, evolving memory over time without modifying existing frames.
2.  **Append-Only + Capsule**: The `.mv2` file layout supports append-only writes through WAL staging and `Toc` footer updates, maintaining a single-file format with no sidecars.
3.  **Features + Search**: Feature flags (`#[cfg(feature = "lex")]`, `#[cfg(feature = "vec")]`) enable different `SearchEngine` implementations (Tantivy BM25, HNSW vector similarity, temporal) without bloating the core binary.
4.  **WAL + Crash Safety**: The embedded `WAL region` (1-64MB) ensures uncommitted `put_*()` operations can be recovered or discarded via `Doctor::recover()` after crashes.
5.  **Immutability + Time-Travel**: Since `FrameStatus::Committed` frames never change, any historical state can be queried via `timeline(TimelineQuery)` without index reconstruction.
6.  **Code to Concept Mapping**:
    *   `Memvid::create()` / `Memvid::open()` → **Living Memory Engine** initialization
    *   `PutOptions::builder()` → **Smart Frame** metadata configuration
    *   `commit()` → **Append-Only** transition from WAL to immutable frames
    *   `.mv2` file → **Capsule Context** single-file portability
    *   `Cargo.toml [features]` → **Feature System** modular capabilities

**Sources:** [README.md:58-101](), [src/types/mod.rs:41](), [src/types/mod.rs:48-51](), [src/toc.rs:24-57]()

## Key Takeaways

| Concept | What It Is | Why It Matters |
|---------|-----------|----------------|
| **Smart Frames** | Immutable memory units with metadata | Atomic, verifiable, append-only foundation |
| **Living Memory Engine** | Continuous memory evolution system | Persistent memory across sessions |
| **Capsule Context** | Self-contained `.mv2` file | Portable, shareable, no dependencies |
| **Append-Only** | Never modify existing data | Crash safety, time-travel, simplicity |
| **Feature System** | Modular capability flags | Lightweight or full-featured builds |

These concepts work together to create a memory system that is portable (capsule context), safe (append-only), continuous (living engine), modular (features), and atomic (smart frames).

For implementation details of these concepts, see:
- [Smart Frames and Memory Model](#3.1) for frame internals
- [The .mv2 File Format](#3.2) for capsule structure
- [Feature System](#3.3) for capability configuration
- [Internal File Structure](#5.1) for storage architecture
- [Write-Ahead Log and Crash Safety](#5.3) for WAL implementation

**Sources:** [README.md:58-160]()

---

# Page: Smart Frames and Memory Model

# Smart Frames and Memory Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Cargo.lock](Cargo.lock)
- [README.md](README.md)
- [src/memvid/search/mod.rs](src/memvid/search/mod.rs)
- [src/memvid/ticket.rs](src/memvid/ticket.rs)
- [src/memvid/timeline.rs](src/memvid/timeline.rs)
- [src/tests_lex_flag.rs](src/tests_lex_flag.rs)
- [src/types/frame.rs](src/types/frame.rs)

</details>



## Purpose and Scope

This document explains **Smart Frames** as the fundamental immutable memory unit in Memvid and describes the **append-only memory model** that enables time-travel debugging and timeline inspection. Smart Frames are inspired by video encoding concepts but applied to AI memory storage.

For information about the physical file layout of frames, see [The .mv2 File Format](#3.2). For details on how frames are indexed for search, see [Search Indexes](#5.2). For crash recovery mechanisms, see [Write-Ahead Log and Crash Safety](#5.3).

---

## What are Smart Frames?

A **Smart Frame** is an **immutable, timestamped unit of content storage**. Each frame represents a discrete piece of knowledge added to the memory system. Like video frames in an encoded stream, Smart Frames are designed to be:

- **Immutable** once committed
- **Efficiently compressed** using Zstd
- **Indexed** for fast retrieval across multiple search modalities
- **Read in parallel** without requiring locks

### Frame Composition

Each Smart Frame contains:

| Component | Description |
|-----------|-------------|
| **Content Payload** | Compressed bytes of the actual document content |
| **Timestamp** | Unix timestamp (milliseconds) when the frame was created |
| **Checksum** | Blake3 hash (32 bytes) for integrity verification |
| **Metadata** | Title, URI, tags, and custom key-value fields |
| **Frame ID** | Dense zero-indexed integer serving as array position |
| **Status** | Lifecycle state (Active, Deleted, Corrected, etc.) |

**Sources:** [README.md:67-83](), [src/types/frame.rs:169-230]()

---

## Frame Structure in the .mv2 File

```mermaid
graph TB
    subgraph MemvidStruct["Memvid Struct (lifecycle.rs)"]
        Memvid["Memvid"]
        Toc["toc: Toc"]
        PendingInserts["pending_frame_inserts: u64"]
        CachedEnd["cached_payload_end: u64"]
        
        Memvid --> Toc
        Memvid --> PendingInserts
        Memvid --> CachedEnd
    end
    
    subgraph TocStructure["TOC Structure"]
        TocFrames["toc.frames: Vec&lt;Frame&gt;"]
        Frame["Frame"]
        
        TocFrames --> Frame
        
        Frame --> FrameID["id: FrameId"]
        Frame --> Status["status: FrameStatus"]
        Frame --> Timestamp["timestamp: i64"]
        Frame --> PayloadOffset["payload_offset: u64"]
        Frame --> PayloadLength["payload_length: u64"]
        Frame --> Checksum["checksum: [u8; 32]"]
        Frame --> ExtraMetadata["extra_metadata: BTreeMap"]
    end
    
    subgraph FileLayout["File Layout (.mv2)"]
        DataRegion["Data Region<br/>(WAL_OFFSET + WAL_SIZE)"]
        Payload1["Frame Payload<br/>Compressed (Zstd)"]
        Payload2["Frame Payload<br/>Compressed (Zstd)"]
        PayloadN["..."]
        
        DataRegion --> Payload1
        DataRegion --> Payload2
        DataRegion --> PayloadN
    end
    
    Toc --> TocFrames
    Frame -.->|"payload_offset<br/>payload_length"| Payload1
    
    style Memvid fill:#f9f9f9,stroke:#333,stroke-width:2px
    style TocFrames fill:#e8f4f8,stroke:#333,stroke-width:2px
    style Frame fill:#fff4e6,stroke:#333,stroke-width:2px
```

**Smart Frame Duality:**
1. **Frame Descriptor** (type `Frame`) lives in the TOC (footer) - contains metadata and pointers [src/types/frame.rs:167-230]()
2. **Frame Payload** lives in the Data Region - contains compressed content bytes

**Sources:** [src/types/frame.rs:167-230]()

---

## Frame Lifecycle and State Transitions

### 1. Creation and Pending State

When content is added via `put_bytes` or `put_bytes_with_options`, frames enter a **pending state**:

```mermaid
graph LR
    subgraph Application["Application Code"]
        PutBytes["mem.put_bytes()"]
        PutOptions["mem.put_bytes_with_options()"]
    end
    
    subgraph WAL["Write-Ahead Log"]
        WalAppend["wal.append()"]
        PendingEntry["Pending WAL Entry"]
    end
    
    subgraph MemvidState["Memvid State"]
        PendingCount["pending_frame_inserts++"]
        NextID["next_frame_id()"]
    end
    
    PutBytes --> WalAppend
    PutOptions --> WalAppend
    WalAppend --> PendingEntry
    WalAppend --> PendingCount
    
    NextID -.->|"predicts"| FutureID["toc.frames.len() +<br/>pending_frame_inserts"]
    
    style PendingEntry fill:#fff4e6,stroke:#333,stroke-width:2px
    style PendingCount fill:#e8f4f8,stroke:#333,stroke-width:2px
```

The `pending_frame_inserts` counter tracks how many frames are waiting in the WAL. The `next_frame_id()` method predicts the frame ID that will be assigned after commit:

```
next_frame_id = toc.frames.len() + pending_frame_inserts
```

**Sources:** [src/memvid/lifecycle.rs:290-298](), [src/memvid/lifecycle.rs:56-59]()

### 2. Commitment and Materialization

On `commit()`, pending WAL entries **materialize** into the TOC:

```mermaid
graph TB
    CommitCall["mem.commit()"]
    
    subgraph CommitProcess["Commit Process"]
        WalReplay["WAL Replay"]
        Materialize["Materialize Entries<br/>to toc.frames"]
        WritePayload["Write Payloads<br/>to Data Region"]
        AssignIDs["Assign Frame IDs<br/>(sequential)"]
        UpdateIndexes["Rebuild Indexes<br/>(lex, vec, time)"]
        RewriteTOC["Rewrite TOC<br/>+ Footer"]
        Fsync["fsync to Disk"]
    end
    
    CommitCall --> WalReplay
    WalReplay --> Materialize
    Materialize --> WritePayload
    WritePayload --> AssignIDs
    AssignIDs --> UpdateIndexes
    UpdateIndexes --> RewriteTOC
    RewriteTOC --> Fsync
    
    Fsync --> ImmutableFrames["Frames Now Immutable"]
    
    style CommitCall fill:#f9f9f9,stroke:#333,stroke-width:3px
    style ImmutableFrames fill:#e8f4f8,stroke:#333,stroke-width:2px
```

After commit:
- Frame IDs are permanently assigned (0, 1, 2, ...)
- Payloads are written to their final byte offsets
- Indexes are rebuilt to include the new frames
- Frames become **immutable** - they cannot be modified

**Sources:** [README.md:76-82]()

### 3. Frame Status Values

Frames track their lifecycle state via the `FrameStatus` enum:

| Status | Description |
|--------|-------------|
| **Active** | Normal frame, fully searchable |
| **Deleted** | Logically deleted, excluded from search results |
| **Corrected** | Superseded by a correction frame (see corrections feature) |

The frame **remains in the file** even when marked Deleted. This preserves complete history for time-travel queries and audit trails.

**Sources:** [src/types/common.rs:100-104]()

---

## Append-Only Architecture

The memory model enforces **strict append-only semantics**:

### Core Principles

```mermaid
graph TD
    subgraph Operations["Allowed Operations"]
        AddFrame["Add New Frame<br/>(append to toc.frames)"]
        MarkDeleted["Mark Frame Deleted<br/>(change status)"]
        AddCorrection["Add Correction Frame<br/>(new frame references old)"]
    end
    
    subgraph ForbiddenOps["Forbidden Operations"]
        ModifyPayload["Modify Payload Bytes<br/>❌ Not Allowed"]
        DeletePhysical["Delete Frame Physically<br/>❌ Not Allowed"]
        ModifyMetadata["Modify Existing Metadata<br/>❌ Not Allowed"]
    end
    
    subgraph Benefits["Architecture Benefits"]
        CrashSafety["Crash Safety<br/>Committed frames never corrupt"]
        ConcurrentReads["Concurrent Reads<br/>No locks needed"]
        AuditTrail["Complete Audit Trail<br/>Every change recorded"]
        TimeTravel["Time-Travel Queries<br/>Access past states"]
    end
    
    AddFrame --> Benefits
    MarkDeleted --> Benefits
    AddCorrection --> Benefits
    
    style AddFrame fill:#e8f4f8,stroke:#333,stroke-width:2px
    style ModifyPayload fill:#ffe6e6,stroke:#333,stroke-width:2px
    style Benefits fill:#f0f8f0,stroke:#333,stroke-width:2px
```

### Mutation Semantics

- **Additions**: New frames are appended, never inserted
- **Deletions**: Logical only - frame marked as Deleted, payload remains
- **Updates**: A new frame is created that references the original
- **Corrections**: Special case where new frame supersedes old via `FrameStatus::Corrected`

**Sources:** [README.md:76-82]()

---

## Frame Identifiers and Dense Indexing

### Frame ID Properties

Frame IDs are **dense, zero-indexed integers** that serve as direct array indices into `toc.frames`:

```rust
// From lifecycle.rs
pub fn next_frame_id(&self) -> u64 {
    (self.toc.frames.len() as u64)
        .saturating_add(self.pending_frame_inserts)
}

pub fn frame_count(&self) -> usize {
    self.toc.frames.len()
}
```

### O(1) Frame Lookup

```mermaid
graph LR
    FrameID["frame_id: 42"]
    TocFrames["toc.frames"]
    ArrayAccess["toc.frames[42]"]
    FrameDescriptor["Frame"]
    PayloadRegion["Payload in<br/>Data Region"]
    
    FrameID --> ArrayAccess
    TocFrames --> ArrayAccess
    ArrayAccess --> FrameDescriptor
    FrameDescriptor -.->|"payload_offset<br/>payload_length"| PayloadRegion
    
    style ArrayAccess fill:#e8f4f8,stroke:#333,stroke-width:2px
    style FrameDescriptor fill:#fff4e6,stroke:#333,stroke-width:2px
```

Frame IDs are **never reused**. Even if a frame is deleted, its ID remains permanently occupied. This ensures:
- Stable references across commits
- O(1) lookup performance
- Unambiguous frame identity for debugging

**Sources:** [src/memvid/lifecycle.rs:290-306]()

---

## Time-Travel Debugging

Time-travel queries enable inspection of memory at any point in its history. The system supports two query modes:

### 1. As-of-Frame Query

Query the memory state **as it existed after a specific frame** was added:

```mermaid
graph LR
    subgraph Timeline["Frame Timeline"]
        F0["Frame 0"]
        F1["Frame 1"]
        F2["Frame 2"]
        F42["Frame 42"]
        F43["Frame 43"]
        Fdots["..."]
        F100["Frame 100"]
        
        F0 --> F1
        F1 --> F2
        F2 --> F42
        F42 --> F43
        F43 --> Fdots
        Fdots --> F100
    end
    
    subgraph Query["SearchRequest"]
        QueryParams["query: 'topic'<br/>as_of_frame: Some(42)"]
    end
    
    subgraph VisibleFrames["Visible Frames"]
        V0["Frame 0"]
        V1["Frame 1"]
        Vdots["..."]
        V42["Frame 42"]
    end
    
    QueryParams -.->|"filters to"| VisibleFrames
    
    F43 -.->|"invisible"| Hidden["Frames 43-100<br/>Excluded from search"]
    
    style QueryParams fill:#e8f4f8,stroke:#333,stroke-width:2px
    style VisibleFrames fill:#f0f8f0,stroke:#333,stroke-width:2px
    style Hidden fill:#ffe6e6,stroke:#333,stroke-width:1px,stroke-dasharray: 5 5
```

**Code Usage:**
```rust
let response = mem.search(SearchRequest {
    query: "debugging techniques".into(),
    as_of_frame: Some(42),  // Only see frames 0-42
    top_k: 10,
    ..Default::default()
})?;
```

The search engine filters the candidate set to only include frames with `frame_id <= 42` [src/memvid/search/mod.rs:156-174]().

**Sources:** [src/memvid/search/mod.rs:156-174](), [src/tests_lex_flag.rs:67-70]()

### 2. As-of-Timestamp Query

Query memory **as it existed at a specific wall-clock time**:

```rust
let response = mem.search(SearchRequest {
    query: "system behavior".into(),
    as_of_ts: Some(1704067200000),  // Unix timestamp in ms
    top_k: 10,
    ..Default::default()
})?;
```

The system filters out any frame with `timestamp > as_of_ts`, effectively "rewinding" the memory to that point in time [src/memvid/search/mod.rs:156-174]().

**Sources:** [src/memvid/search/mod.rs:156-174](), [src/tests_lex_flag.rs:67-70]()

---

## Timeline Inspection API

The `timeline()` method provides **chronological access** to all frames for auditing and visualization:

```mermaid
graph TB
    TimelineCall["mem.timeline()"]
    
    subgraph TimelineQuery["TimelineQuery"]
        Limit["limit: Option<NonZeroU64>"]
        Since["since: Option<i64>"]
        Until["until: Option<i64>"]
        Reverse["reverse: bool"]
        TemporalFilter["temporal: Option<TemporalFilter>"]
    end
    
    subgraph Processing["Processing (timeline.rs::build_timeline)"]
        LoadTimeIndex["Load TimeIndexEntry<br/>from toc.time_index"]
        FilterTemporal["Apply TemporalFilter<br/>(if feature enabled)"]
        FilterTimeRange["Apply Since/Until"]
        SortOrder["Apply Reverse"]
        LimitResults["Apply Limit"]
        ExtractPreview["Extract Text Preview"]
        BuildTimelineEntry["Build TimelineEntry"]
    end
    
    subgraph Result["TimelineEntry"]
        EntryFields["frame_id: FrameId<br/>timestamp: i64<br/>preview: String<br/>uri: Option<String><br/>child_frames: Vec<FrameId><br/>temporal: Option<SearchHitTemporal>"]
    end
    
    TimelineCall --> TimelineQuery
    TimelineQuery --> LoadTimeIndex
    LoadTimeIndex --> FilterTemporal
    FilterTemporal --> FilterTimeRange
    FilterTimeRange --> SortOrder
    SortOrder --> LimitResults
    LimitResults --> ExtractPreview
    ExtractPreview --> BuildTimelineEntry
    BuildTimelineEntry --> Result
    
    style TimelineCall fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Result fill:#e8f4f8,stroke:#333,stroke-width:2px
```

**Example Usage:**

```rust
use std::num::NonZeroU64;
use memvid_core::types::TimelineQuery;

let timeline = mem.timeline(TimelineQuery::builder()
    .limit(NonZeroU64::new(100).unwrap())
    .since(1672531200000) // Jan 1, 2023
    .reverse(true) // Newest first
    .build()
)?;

for entry in timeline {
    println!("Frame {}: {} at {}", 
        entry.frame_id, 
        entry.uri.unwrap_or_default(),
        entry.timestamp);
    println!("  Preview: {}", entry.preview);
}
```

The `build_timeline` function [src/memvid/timeline.rs:21-144]() handles the filtering, sorting, and preview generation. It can also incorporate temporal filters if the `temporal_track` feature is enabled [src/memvid/timeline.rs:29-46]().

### Timeline Use Cases

| Use Case | Description |
|----------|-------------|
| **Memory Evolution** | Visualize how knowledge accumulated over time |
| **Debugging Frame Order** | Verify frames were added in expected sequence |
| **Audit Trail** | Review what was added when, including deleted frames |
| **Memory Visualization** | Build UI timelines showing memory growth |
| **Regression Analysis** | Identify when specific information entered the system |

**Sources:** [src/memvid/timeline.rs:21-144](), [src/types/frame.rs:23-31]()

---

## Parallel Frame Access and Concurrency

### Immutability Enables Concurrency

Because frames are **immutable after commit**, multiple readers can access different frames **without coordination**:

```mermaid
graph TB
    subgraph MV2File[".mv2 File"]
        Footer["TOC/Footer<br/>(frame descriptors)"]
        Data["Data Region<br/>(frame payloads)"]
    end
    
    subgraph Reader1["Reader 1<br/>(Process A)"]
        Mmap1["mmap (shared)"]
        ReadFrame1["Read Frame 10"]
    end
    
    subgraph Reader2["Reader 2<br/>(Process B)"]
        Mmap2["mmap (shared)"]
        ReadFrame2["Read Frame 42"]
    end
    
    subgraph Reader3["Reader 3<br/>(Process C)"]
        Mmap3["mmap (shared)"]
        ReadFrame3["Read Frame 99"]
    end
    
    Footer --> Mmap1
    Footer --> Mmap2
    Footer --> Mmap3
    
    Data --> ReadFrame1
    Data --> ReadFrame2
    Data --> ReadFrame3
    
    NoLocks["No Locks Needed<br/>Immutable Data"]
    
    ReadFrame1 -.-> NoLocks
    ReadFrame2 -.-> NoLocks
    ReadFrame3 -.-> NoLocks
    
    style NoLocks fill:#f0f8f0,stroke:#333,stroke-width:2px
    style MV2File fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Read-Only Mode

The `open_read_only()` method allows **multiple processes** to read the same .mv2 file simultaneously. This is crucial for scenarios where multiple AI agents or services need to access the same memory concurrently.

```rust
// Process A
let mem_ro = Memvid::open_read_only("knowledge.mv2")?;

// Process B (concurrent)
let mem_ro2 = Memvid::open_read_only("knowledge.mv2")?;
```

Both processes acquire **shared file locks** (`LockMode::Shared`), enabling parallel reads without blocking each other.

**Sources:** [src/memvid/lifecycle.rs:456-473](), [src/memvid/lifecycle.rs:496-569]()

---

## Memory Model Summary

### Architecture Characteristics

| Property | Implementation | Benefit |
|----------|----------------|---------|
| **Append-Only** | Frames never modified after commit | Crash safety, audit trail |
| **Immutable** | Each frame sealed with checksum | Data integrity, parallel reads |
| **Timestamped** | Every frame has Unix timestamp (ms) | Time-travel queries, chronological ordering |
| **Dense Indexed** | Frame IDs are array indices (0, 1, 2...) | O(1) lookup, stable references |
| **Status Tracked** | Logical deletion preserves history | Complete audit trail |
| **Concurrent** | Shared reads via immutability | High read throughput |

### Key Design Invariants

```mermaid
graph TD
    subgraph Invariants["Design Invariants"]
        I1["Frame IDs are sequential<br/>and never reused"]
        I2["Committed frames<br/>never change"]
        I3["Timestamps are<br/>monotonically increasing"]
        I4["Frame payloads<br/>have checksums"]
        I5["TOC is authoritative<br/>source of truth"]
    end
    
    subgraph Guarantees["System Guarantees"]
        G1["Crash Recovery<br/>via WAL + immutability"]
        G2["Time-Travel<br/>via frame filtering"]
        G3["Concurrent Reads<br/>via shared locks"]
        G4["Data Integrity<br/>via checksums"]
        G5["Audit Trail<br/>complete history"]
    end
    
    I1 --> G2
    I1 --> G5
    I2 --> G1
    I2 --> G3
    I3 --> G2
    I4 --> G4
    I5 --> G1
    
    style Invariants fill:#e8f4f8,stroke:#333,stroke-width:2px
    style Guarantees fill:#f0f8f0,stroke:#333,stroke-width:2px
```

**Sources:** [README.md:74-82](), [src/types/frame.rs:167-230]()

---

## Code Entity Reference

### Core Types and Methods

| Entity | Location | Purpose |
|--------|----------|---------|
| `Memvid` | `src/memvid/lifecycle.rs` | Main handle for .mv2 memory files |
| `toc.frames` | `src/memvid/lifecycle.rs` | `Vec<Frame>` of frame descriptors (TOC) |
| `pending_frame_inserts` | `src/memvid/lifecycle.rs` | Counter for uncommitted frames |
| `next_frame_id()` | `src/memvid/lifecycle.rs` | Predicts next frame ID before commit |
| `frame_count()` | `src/memvid/lifecycle.rs` | Returns total number of frames |
| `commit()` | `src/memvid/lifecycle.rs` | Materializes WAL entries to immutable frames |
| `timeline()` | `src/memvid/timeline.rs` | Chronological frame iteration |
| `FrameStatus` | [src/types/common.rs:100-104]() | Enum for frame lifecycle states |
| `SearchRequest` | `src/types/search.rs` | Query parameters including time-travel fields |
| `TimelineQuery` | [src/types/frame.rs:23-31]() | Query parameters for `timeline()` method |
| `TimelineEntry` | [src/types/frame.rs:148-164]() | Result type for `timeline()` method |

**Sources:** [src/memvid/lifecycle.rs:1-1194](), [src/memvid/timeline.rs:1-211](), [src/types/frame.rs:1-504](), [src/types/common.rs:1-104](), [src/memvid/search/mod.rs:1-529]()

---

# Page: The .mv2 File Format

# The .mv2 File Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/constants.rs](src/constants.rs)
- [src/enrich/rules.rs](src/enrich/rules.rs)
- [src/error.rs](src/error.rs)
- [src/footer.rs](src/footer.rs)
- [src/graph_search.rs](src/graph_search.rs)
- [src/io/header.rs](src/io/header.rs)
- [src/io/wal.rs](src/io/wal.rs)
- [src/memvid/segments.rs](src/memvid/segments.rs)
- [src/replay/engine.rs](src/replay/engine.rs)
- [src/toc.rs](src/toc.rs)
- [src/types/mod.rs](src/types/mod.rs)
- [src/types/options.rs](src/types/options.rs)

</details>



## Purpose and Scope

This page explains the `.mv2` file format—Memvid's single-file storage container that packages all memory data, indexes, and metadata into a portable, self-contained unit. It covers the format's design philosophy, high-level structure, benefits, and variants.

For details about Smart Frames (the atomic units stored within `.mv2` files), see [Smart Frames and Memory Model](#3.1). For the complete technical specification of internal file layout and binary structure, see [Internal File Structure](#5.1).

---

## What is the .mv2 Format?

The `.mv2` file format is a self-contained binary format that stores:

- **Smart Frames**: Immutable units of content with timestamps and metadata
- **Search Indexes**: Full-text (Tantivy BM25) and vector (HNSW) indexes
- **Write-Ahead Log (WAL)**: Embedded crash recovery mechanism
- **Time Index**: Chronological ordering for temporal queries
- **Table of Contents**: Footer with offsets for random access to all sections

Every Memvid memory is a single `.mv2` file—no external dependencies, no database server, no sidecar files.

Sources: [README.md:38-43](), [README.md:285-303]()

---

## Design Philosophy: Single-File Architecture

The `.mv2` format follows a strict single-file design principle that eliminates all external dependencies and auxiliary files.

| Principle | Implementation | Benefit |
|-----------|----------------|---------|
| **No Sidecars** | All data embedded in one file | Portable across filesystems |
| **No Lock Files** | File-level OS locks via `FileLock` | Clean state after crashes |
| **No Temp Files** | Atomic writes with `AtomicWriteFile` | Safe concurrent commits |
| **No Database** | Self-contained indexes in data region | Zero infrastructure |
| **No Journal** | Embedded WAL at fixed offset | Deterministic recovery |

This contrasts with typical database approaches that generate multiple auxiliary files (`.wal`, `.lock`, `.shm`, `.journal`, etc.). A `.mv2` file can be copied, moved, backed up, or version-controlled as a single atomic unit.

Sources: [README.md:305](), [src/memvid/mutation.rs:123-159]()

### Comparison: Traditional vs .mv2 Storage

```mermaid
graph LR
    subgraph Traditional["Traditional Database"]
        MainDB["main.db"]
        WALFile["-wal file"]
        SHMFile["-shm file"]
        LockFile[".lock file"]
        JournalFile[".journal file"]
    end
    
    subgraph MV2Structure["Memvid .mv2"]
        SingleFile["memory.mv2<br/>Everything embedded:<br/>Data + WAL + Indexes + TOC"]
    end
    
    Traditional --> CopyIssue["Fragile: Must copy<br/>all files atomically<br/>Risk of corruption"]
    MV2Structure --> CopySimple["Simple: Copy<br/>one file<br/>Always consistent"]
```

The single-file design is enforced by `ensure_single_file()` which rejects paths referencing auxiliary database files or lock files.

Sources: [README.md:305](), [src/memvid/lifecycle.rs:138-147]()

---

## High-Level File Structure

The `.mv2` file is organized into sequential sections, each serving a specific purpose. The format is append-only with atomic commit semantics.

### File Layout Diagram

```mermaid
graph TB
    subgraph FileStructure["memory.mv2 File Structure"]
        Header["Header<br/>4096 bytes<br/>Magic: MV2\\x00<br/>footer_offset<br/>wal_offset, wal_size<br/>toc_checksum"]
        WAL["Embedded WAL Region<br/>WAL_OFFSET to wal_offset + wal_size<br/>Transaction Log<br/>Crash Recovery"]
        DataRegion["Data Region<br/>Frame Payloads<br/>Zstd Compressed"]
        IndexRegion["Index Region<br/>Lex Segments<br/>Vec Segments<br/>Time Segments<br/>Temporal Segments"]
        Footer["Footer/TOC<br/>Frame Descriptors<br/>Index Manifests<br/>Segment Catalog<br/>Magic: MV2FOOT!"]
    end
    
    Header --> WAL
    WAL --> DataRegion
    DataRegion --> IndexRegion
    IndexRegion --> Footer
    
    Header -.->|"footer_offset points to"| Footer
    Header -.->|"toc_checksum verifies"| Footer
```

Sources: [README.md:285-303](), [src/memvid/lifecycle.rs:149-158]()

### Header Structure (4096 bytes)

The header occupies the first 4096 bytes of the file and contains critical metadata for accessing all other regions.

| Field | Type | Bytes | Purpose |
|-------|------|-------|---------|
| `magic` | `[u8; 4]` | 4 | File format identifier: `MV2\0` [src/constants.rs:2]() |
| `version` | `u16` | 2 | Specification version (e.g., `SPEC_VERSION`) [src/constants.rs:18]() |
| `spec_major`, `spec_minor` | `u8` | 2 | Major and minor specification versions [src/constants.rs:14-15]() |
| `footer_offset` | `u64` | 8 | Byte offset to TOC footer [src/io/header.rs:137]() |
| `wal_offset` | `u64` | 8 | Byte offset to WAL region (typically `HEADER_SIZE`) [src/constants.rs:22]() |
| `wal_size` | `u64` | 8 | Size of WAL region in bytes [src/io/header.rs:139]() |
| `wal_checkpoint_pos` | `u64` | 8 | Last committed WAL position [src/io/header.rs:140]() |
| `wal_sequence` | `u64` | 8 | WAL sequence number [src/io/header.rs:141]() |
| `toc_checksum` | `[u8; 32]` | 32 | Blake3 checksum of TOC footer [src/io/header.rs:142]() |
| *Reserved* | `[u8; 4008]` | 4008 | Padding for future use |

The header is written using `HeaderCodec::write()` [src/io/header.rs:31-35]() and enables random access to the footer without scanning the entire file.

Sources: [src/memvid/lifecycle.rs:149-158](), [src/constants.rs:17-18](), [src/io/header.rs:134-143]()

### Section Overview

| Section | Size | Purpose | Feature-Gated | Code Reference |
|---------|------|---------|---------------|----------------|
| **Header** | 4096 bytes | Format ID, offsets, checksums | No | `Header` struct [src/types/mod.rs:46]() |
| **WAL** | 64KB to 64MB | Write-ahead log for crash safety | No | `EmbeddedWal` [src/io/wal.rs:28]() |
| **Data Segments** | Variable | Compressed frame payloads (Zstd) | No | `Frame` payloads [src/types/frame.rs:10]() |
| **Lex Segments** | Variable | Tantivy BM25 full-text index files | `lex` | `LexSegmentDescriptor` [src/types/mod.rs:47]() |
| **Vec Segments** | Variable | HNSW vector index data | `vec` | `VecSegmentDescriptor` [src/types/mod.rs:51]() |
| **Time Segments** | Variable | Chronological frame ordering | No | `TimeIndexManifest` [src/types/mod.rs:50]() |
| **Temporal Segments** | Variable | Natural language time anchors | `temporal_track` | `TemporalTrackManifest` [src/types/mod.rs:44]() |
| **TOC Footer** | Variable | Segment catalog and frame descriptors | No | `Toc` struct [src/types/mod.rs:51]() |

The presence of optional index sections depends on which features are enabled when creating the memory file. See page [3.3]() for feature system details.

Sources: [README.md:285-303](), [src/types/mod.rs:43-51]()

---

## Write-Ahead Log (WAL) Region

The embedded WAL provides crash safety and enables atomic commits. Unlike external WAL files, it is embedded at a fixed offset within the `.mv2` file, starting at `WAL_OFFSET` (4096 bytes) [src/constants.rs:22]().

### WAL Structure and Growth

```mermaid
graph TB
    subgraph WALLifecycle["WAL Region Lifecycle"]
        Init["Initial: WAL_SIZE_TINY (64KB)<br/>EmbeddedWal::open()"]
        Append["append_entry()<br/>Records mutations"]
        Full["WAL Full or<br/>Entry Too Large"]
        Grow["grow_wal_region()<br/>Double size"]
        Shift["shift_data_for_wal_growth()<br/>Move payload data"]
        Commit["record_checkpoint()<br/>Materialize to frames"]
        Clear["Clear WAL<br/>Reset sequence"]
    end
    
    Init --> Append
    Append --> Full
    Full --> Grow
    Grow --> Shift
    Shift --> Append
    Append --> Commit
    Commit --> Clear
    Clear --> Append
```

Sources: [src/memvid/mutation.rs:570-625](), [src/io/wal.rs:51-90]()

### WAL Configuration

| Constant | Value | Purpose |
|----------|-------|---------|
| `WAL_OFFSET` | 4096 bytes | WAL region starts after the header [src/constants.rs:22]() |
| `WAL_SIZE_TINY` | 64 KB | Minimal WAL size for empty/small memories [src/constants.rs:24]() |
| `WAL_SIZE_SMALL` | 1 MB | WAL size for memories under 100MB [src/constants.rs:25]() |
| `WAL_SIZE_MEDIUM` | 4 MB | WAL size for memories under 1GB [src/constants.rs:27]() |
| `WAL_SIZE_LARGE` | 16 MB | WAL size for memories under 10GB [src/constants.rs:29]() |
| `WAL_SIZE_XLARGE` | 64 MB | WAL size for larger memories [src/constants.rs:31]() |
| `WAL_CHECKPOINT_THRESHOLD` | 0.75 | Trigger checkpoint when WAL occupancy exceeds 75% [src/constants.rs:34]() |
| `WAL_CHECKPOINT_PERIOD` | 1,000 | Trigger checkpoint every 1,000 appends [src/constants.rs:36]() |

When a WAL entry exceeds available space or the threshold is met, `grow_wal_region()` (internal to `Memvid`) doubles the WAL size and shifts all subsequent data regions. This operation is expensive but rare during normal usage.

Sources: [src/constants.rs:22-36](), [src/memvid/mutation.rs:590-625]()

### WAL Entry Format

Each WAL entry recorded by `EmbeddedWal::append_entry()` [src/io/wal.rs:102-155]() contains:

| Field | Size | Purpose |
|-------|------|---------|
| Sequence number | 8 bytes | Monotonic counter (`sequence`) [src/io/wal.rs:149]() |
| Payload length | 4 bytes | Size of serialized data (`payload_len`) [src/io/wal.rs:104]() |
| Reserved | 4 bytes | Reserved for future use [src/io/wal.rs:11]() |
| Checksum | 32 bytes | Blake3 hash of payload [src/io/wal.rs:11]() |
| Payload | Variable | Serialized `WalRecord` [src/io/wal.rs:24]() |

The WAL is replayed on open if uncommitted entries exist, ensuring no data loss after crashes.

Sources: [src/io/wal.rs:11](), [src/io/wal.rs:24](), [src/io/wal.rs:102-155]()

---

## Data Region: Frame Payloads

The data region stores compressed frame payloads—the actual content of Smart Frames. Each frame's payload is stored at a specific byte offset recorded in the frame descriptor.

### Frame Payload Storage

```mermaid
graph LR
    subgraph FrameWrite["Frame Write Flow"]
        Content["Frame Content<br/>Text/Binary"]
        Compress["Zstd Compression<br/>Level 3 default"]
        Payload["Compressed Payload"]
        Offset["Write at data_end<br/>Update frame.payload_offset"]
        Descriptor["Frame Descriptor<br/>in TOC"]
    end
    
    Content --> Compress
    Compress --> Payload
    Payload --> Offset
    Offset --> Descriptor
```

Sources: [src/memvid/mutation.rs:1000-1050]()

### Compression Settings

Frame payloads are compressed using Zstd with configurable levels:

| Mode | Level | Use Case |
|------|-------|----------|
| **Fast** | 1 | High-throughput ingestion |
| **Default** | 3 | Balanced performance |
| **High** | 10+ | Maximum compression |

Batch mode operations can use lower compression levels (controlled by `PutManyOpts.compression_level`) to maximize throughput during bulk imports.

Sources: [src/memvid/mutation.rs:762-774]()

### Payload Region End Tracking

The system tracks `cached_payload_end` to know where the next frame payload can be written. This is updated incrementally on each frame insert to avoid O(n) scans through all frames.

Sources: [src/memvid/mutation.rs:498-568](), [src/memvid/lifecycle.rs:61-63]()

---

## Index Region: Search Structures

The index region contains segment-based indexes for different search modalities. Each index type stores its data in dedicated segments referenced by the segment catalog in the TOC.

### Index Types and Code Mappings

```mermaid
graph TB
    subgraph IndexTypes["Index Storage Architecture"]
        LexSegs["Lex Segments<br/>LexSegmentDescriptor<br/>Tantivy files embedded"]
        VecSegs["Vec Segments<br/>VecSegmentDescriptor<br/>HNSW graph data"]
        TimeSegs["Time Segments<br/>TimeSegmentDescriptor<br/>Chronological ordering"]
        TempSegs["Temporal Segments<br/>TemporalSegmentDescriptor<br/>Natural language anchors"]
        SketchSegs["Sketch Segments<br/>SketchTrackManifest<br/>Simhash sketches"]
    end
    
    subgraph Catalog["Segment Catalog in TOC"]
        LexList["lex_segments: Vec<LexSegmentDescriptor>"]
        VecList["vec_segments: Vec<VecSegmentDescriptor>"]
        TimeList["time_segments: Vec<TimeSegmentDescriptor>"]
        TempList["temporal_segments: Vec<TemporalSegmentDescriptor>"]
        SketchList["sketch_track: Option<SketchTrackManifest>"]
    end
    
    LexSegs --> LexList
    VecSegs --> VecList
    TimeSegs --> TimeList
    TempSegs --> TempList
    SketchSegs --> SketchList
```

Sources: [src/types/mod.rs:47-51](), [src/types/mod.rs:22](), [src/types/mod.rs:23]()

### Segment Descriptor Structure

Each segment descriptor in the catalog stores common fields defined in `SegmentCommon` [src/types/mod.rs:48]():

```rust
pub struct SegmentCommon {
    pub bytes_offset: u64,      // Byte offset in file
    pub bytes_length: u64,      // Size of segment data
    pub checksum: [u8; 32],     // Blake3 checksum
    pub frame_id_start: u64,    // First frame ID in segment
    pub frame_id_end: u64,      // Last frame ID in segment
}
```

This allows random access to any segment without scanning the file, and integrity verification via checksums.

Sources: [src/types/mod.rs:48]()

### Index Manifests

In addition to segment descriptors, the TOC contains top-level index manifests:

| Manifest Type | Code Reference | Purpose |
|---------------|----------------|---------|
| `LexIndexManifest` | `toc.indexes.lex` | Lex search metadata [src/types/mod.rs:47]() |
| `VecIndexManifest` | `toc.indexes.vec` | Vector dimension, model info [src/types/mod.rs:51]() |
| `ClipIndexManifest` | `toc.indexes.clip` | Visual embedding metadata [src/types/mod.rs:46]() |
| `TimeIndexManifest` | `toc.time_index` | Time-based ordering [src/types/mod.rs:50]() |
| `TemporalTrackManifest` | `toc.temporal_track` | Temporal anchor points [src/types/mod.rs:44]() |
| `SketchTrackManifest` | `toc.sketch_track` | Simhash sketches for fast candidate generation [src/types/mod.rs:49]() |
| `MemoriesTrackManifest` | `toc.memories_track` | Structured memory cards (facts, preferences) [src/types/mod.rs:47]() |
| `LogicMeshManifest` | `toc.logic_mesh` | Entity-relationship graph [src/types/mod.rs:47]() |
| `ReplayManifest` | `toc.replay_manifest` | Recorded session for time-travel debugging [src/types/mod.rs:48]() |

These manifests provide global metadata about each index type, while segment descriptors reference the actual index data.

Sources: [src/types/mod.rs:43-51]()

---

## Table of Contents (TOC) Footer

The TOC footer is written at the end of the file and contains all metadata needed to access frames and indexes. It ends with the magic bytes `MV2FOOT!` to enable backward scanning during recovery.

### TOC Structure

```mermaid
graph TB
    subgraph TOCLayout["TOC Footer Layout"]
        FrameDesc["Frame Descriptors<br/>Vec<Frame><br/>Status, offsets, metadata"]
        SegCatalog["Segment Catalog<br/>lex_segments<br/>vec_segments<br/>time_segments<br/>temporal_segments<br/>tantivy_segments"]
        IndexMan["Index Manifests<br/>lex, vec, clip<br/>time_index, temporal_track<br/>sketch_track, memories_track, logic_mesh, replay_manifest"]
        EnrichmentQueue["EnrichmentQueueManifest<br/>Pending enrichment tasks"]
        TicketRef["TicketRef<br/>Reference to last applied ticket"]
        MemoryBinding["MemoryBinding<br/>Memory ID and name"]
        MerkleRoot["merkle_root<br/>Hash of all frames"]
        Checksum["toc_checksum<br/>Blake3 hash of serialized TOC"]
        Magic["MV2FOOT! Magic Bytes<br/>Last 8 bytes of file"]
    end
    
    FrameDesc --> SegCatalog
    SegCatalog --> IndexMan
    IndexMan --> EnrichmentQueue
    EnrichmentQueue --> TicketRef
    TicketRef --> MemoryBinding
    MemoryBinding --> MerkleRoot
    MerkleRoot --> Checksum
    Checksum --> Magic
```

The `Toc` struct [src/types/mod.rs:51]() is the primary representation of this footer. It includes fields like `segments`, `frames`, `indexes`, `time_index`, `temporal_track`, `memories_track`, `logic_mesh`, `sketch_track`, `segment_catalog`, `ticket_ref`, `memory_binding`, `replay_manifest`, `enrichment_queue`, `merkle_root`, and `toc_checksum` [src/toc.rs:6-10]().

Sources: [src/types/mod.rs:51](), [src/toc.rs:6-10](), [src/footer.rs:7]()

### Frame Descriptors

The TOC contains a `Vec<Frame>` where each frame descriptor stores:

| Field | Type | Purpose |
|-------|------|---------|
| `id` | `u64` | Frame ID (dense index) [src/types/common.rs:36]() |
| `status` | `FrameStatus` | Active, Deleted, etc. [src/types/common.rs:37]() |
| `timestamp` | `u64` | Unix timestamp microseconds [src/types/frame.rs:10]() |
| `payload_offset` | `u64` | Byte offset to payload [src/types/frame.rs:10]() |
| `payload_length` | `u64` | Compressed payload size [src/types/frame.rs:10]() |
| `checksum` | `[u8; 32]` | Payload checksum [src/types/frame.rs:10]() |
| `uri` | `Option<String>` | Frame URI [src/types/frame.rs:10]() |
| `title` | `Option<String>` | Frame title [src/types/frame.rs:10]() |
| `tags` | `BTreeMap<String, String>` | Key-value tags [src/types/frame.rs:10]() |
| `search_text` | `Option<String>` | Pre-extracted text for search [src/types/frame.rs:10]() |
| `role` | `FrameRole` | Document, DocumentChunk, Image, etc. [src/types/common.rs:38]() |
| `parent_id` | `Option<FrameId>` | Parent frame for hierarchical content [src/types/frame.rs:10]() |

Frame IDs are dense indices into this vector, enabling O(1) frame lookup.

Sources: [src/types/frame.rs:10](), [src/types/common.rs:36-38]()

### TOC Checksum and Verification

The `toc_checksum` field in the header stores a Blake3 hash of the serialized TOC. This enables:

1. **Corruption Detection**: On open, `toc.verify_checksum()` detects any tampering [src/memvid/lifecycle.rs:322-337]()
2. **Recovery**: If checksum fails, `recover_toc()` scans backward from `footer_offset` [src/footer.rs:50-100]()
3. **Atomic Commits**: New TOC is only visible after header update with matching checksum

Sources: [src/footer.rs:50-100](), [src/memvid/lifecycle.rs:322-337]()

### Footer Magic and Backward Scanning

The TOC ends with the magic bytes `MV2FOOT!` (8 bytes) [src/footer.rs:7](). During recovery, if the header's `footer_offset` is corrupt, `find_last_valid_footer()` scans backward from the file end searching for this magic to locate the TOC [src/footer.rs:74-117]().

Sources: [src/footer.rs:7](), [src/footer.rs:74-117]()

---

## File Operations and Access Patterns

The `.mv2` format supports several access patterns through its structure:

### File Operation Flow

```mermaid
graph TB
    subgraph CreateFlow["Memvid::create()"]
        CreateFile["OpenOptions::create()"]
        InitHeader["Initialize Header<br/>magic, version, offsets"]
        InitWAL["EmbeddedWal::open()<br/>Initialize WAL"]
        EmptyTOC["Write empty TOC<br/>Toc::default()"]
        Fsync1["fsync to disk"]
    end
    
    subgraph OpenFlow["Memvid::open()"]
        ReadHeader["HeaderCodec::read()"]
        ReadTOC["read_toc()<br/>from footer_offset"]
        VerifyChecksum["toc.verify_checksum()"]
        RecoverTOC["recover_toc()<br/>if checksum fails"]
        LoadIndexes["Load indexes<br/>from manifests"]
        ReplayWAL["wal.pending_records()<br/>Replay uncommitted WAL"]
    end
    
    subgraph MutationFlow["put_bytes_with_options()"]
        Extract["extract_via_registry()<br/>Parse document"]
        Chunk["plan_document_chunks()<br/>Smart chunking"]
        WALAppend["wal.append_entry()<br/>Record in WAL"]
        PendingState["Pending state<br/>Not committed"]
    end
    
    subgraph CommitFlow["commit()"]
        ReplayWALCommit["wal.pending_records()<br/>Read uncommitted entries"]
        ApplyRecords["apply_records()<br/>Materialize frames"]
        BuildSegments["build_lex_segment_from_frames()<br/>build_vec_segment_from_embeddings()<br/>Build new index segments"]
        WriteTOC["rewrite_toc_footer()<br/>Update TOC"]
        UpdateHeader["persist_header()<br/>Update checksum"]
        Fsync2["fsync to disk"]
    end
    
    subgraph SearchFlow["search()"]
        ParseQuery["QueryPlanner::plan()<br/>Extract terms, graph patterns"]
        QueryIndex["Tantivy/HNSW search<br/>Index lookup"]
        LoadFrames["Load frame payloads<br/>from data region"]
        Snippets["Generate snippets<br/>Context windows"]
    end
    
    CreateFile --> InitHeader
    InitHeader --> InitWAL
    InitWAL --> EmptyTOC
    EmptyTOC --> Fsync1
    
    ReadHeader --> ReadTOC
    ReadTOC --> VerifyChecksum
    VerifyChecksum --> RecoverTOC
    VerifyChecksum --> LoadIndexes
    LoadIndexes --> ReplayWAL
    
    Extract --> Chunk
    Chunk --> WALAppend
    WALAppend --> PendingState
    
    ReplayWALCommit --> ApplyRecords
    ApplyRecords --> BuildSegments
    BuildSegments --> WriteTOC
    WriteTOC --> UpdateHeader
    UpdateHeader --> Fsync2
    
    ParseQuery --> QueryIndex
    QueryIndex --> LoadFrames
    LoadFrames --> Snippets
```

Sources: [src/memvid/lifecycle.rs:134-267](), [src/memvid/mutation.rs:739-755](), [src/memvid/mutation.rs:850-897](), [src/io/wal.rs:178-205](), [src/memvid/segments.rs:97-164](), [src/memvid/segments.rs:166-221](), [src/graph_search.rs:94-109]()

### Operation Details

- **`Memvid::create(path)`**: Initializes a new `.mv2` file with header and empty TOC at `footer_offset` [src/memvid/lifecycle.rs:134-160]().
- **`Memvid::open(path)`**: Opens existing file, reads header, loads TOC from `footer_offset`, verifies checksum, and replays any pending WAL records [src/memvid/lifecycle.rs:200-267]().
- **`put_bytes_with_options()`**: Extracts document via `ReaderRegistry`, chunks content, appends to WAL without modifying committed data [src/memvid/mutation.rs:739-755]().
- **`commit()`**: Replays WAL via `apply_records()`, builds new index segments (`build_lex_segment_from_frames()` [src/memvid/segments.rs:97-164](), `build_vec_segment_from_embeddings()` [src/memvid/segments.rs:166-221]()), writes new TOC, updates header checksum [src/memvid/mutation.rs:850-897]().
- **`search()`**: Queries Tantivy or HNSW indexes, retrieves frame payloads from data region, generates snippets. The `QueryPlanner` [src/graph_search.rs:17]() analyzes queries for relational patterns before execution [src/graph_search.rs:94-109]().

Sources: [README.md:152-182](), [src/memvid/lifecycle.rs:134-267](), [src/memvid/mutation.rs:739-897](), [src/graph_search.rs:17](), [src/graph_search.rs:94-109]()

---

## File Format Variants

### Standard .mv2 Files

Standard `.mv2` files store all data in plaintext (compressed but not encrypted). They are suitable for:

- Development and testing
- Non-sensitive data
- Scenarios where encryption is handled externally
- Maximum performance (no encryption overhead)

### Encrypted .mv2e Files

The `.mv2e` variant uses password-based encryption to protect all content:

```mermaid
graph LR
    subgraph Creation["File Creation"]
        Password["User Password"]
        KDF["Key Derivation<br/>Function"]
        EncKey["Encryption Key"]
    end
    
    subgraph Storage["Encrypted Storage"]
        PlainFrames["Smart Frames<br/>(plaintext)"]
        EncFrames["Encrypted Frames<br/>(.mv2e)"]
    end
    
    subgraph Access["File Access"]
        EncKey2["Stored Key"]
        Decrypt["Decryption"]
        Frames["Smart Frames"]
    end
    
    Password --> KDF
    KDF --> EncKey
    
    PlainFrames --> EncFrames
    EncKey --> EncFrames
    
    EncFrames --> Decrypt
    EncKey2 --> Decrypt
    Decrypt --> Frames
```

To enable encryption support, build with the `encryption` feature:

```toml
memvid-core = { version = "2.0", features = ["encryption"] }
```

Encrypted files have the `.mv2e` extension but use the same internal structure as `.mv2` files—only the frame data is encrypted.

Sources: [README.md:138-139]()

---

## Benefits of Single-File Design

### Portability

A `.mv2` file can be:
- Copied to any filesystem (local, network, cloud)
- Committed to version control systems (e.g., Git LFS)
- Attached to emails or messages
- Backed up as a single artifact

### Crash Safety

The embedded WAL ensures:
- Atomic commits—either all changes or none
- Automatic recovery on next open
- No partial writes visible to readers
- No orphaned files after crashes

See [Write-Ahead Log and Crash Safety](#5.3) for implementation details.

### Zero Infrastructure

No external dependencies required:
- No database server installation
- No network configuration
- No schema migrations
- No connection pooling

### Deterministic Behavior

The file format guarantees:
- Predictable disk usage based on content size
- Reproducible queries from same data
- Version-specific file format for compatibility
- No hidden state in external files

Sources: [README.md:38-62](), [README.md:305]()

---

## File Lifecycle and States

A `.mv2` file transitions through several states:

```mermaid
stateDiagram-v2
    [*] --> Created: Memvid::create()
    Created --> Open: Memvid::open()
    Open --> Dirty: put_bytes_with_options()
    Dirty --> Dirty: more puts
    Dirty --> Committed: commit()
    Committed --> Open: reopen
    Open --> Closed: drop
    Closed --> [*]
    
    Dirty --> Recovered: crash
    Recovered --> Open: next open()
```

| State | Description | WAL State | Readable |
|-------|-------------|-----------|----------|
| **Created** | New empty file | Empty | Yes |
| **Open** | File loaded, no pending changes | Empty | Yes |
| **Dirty** | Uncommitted data in WAL | Contains entries | Yes (committed data) |
| **Committed** | WAL flushed to Data Segments | Empty | Yes |
| **Recovered** | Post-crash, WAL replayed | Empty after recovery | Yes |
| **Closed** | File handle released | N/A | No |

Sources: [README.md:55-60]()

---

## Magic Numbers and Version Detection

The `.mv2` format uses magic numbers for file format identification and validation.

### Magic Byte Sequences

| Location | Magic | Hex | Purpose |
|----------|-------|-----|---------|
| **Header** | `MV2\0` | `0x4D 0x56 0x32 0x00` | File format identification [src/constants.rs:2]() |
| **Footer** | `MV2FOOT!` | 8 bytes | Backward scanning anchor [src/footer.rs:7]() |

The footer magic `MV2FOOT!` appears as the last 8 bytes of every valid `.mv2` file, enabling recovery when the header's `footer_offset` is corrupted.

Sources: [src/constants.rs:1-5](), [src/footer.rs:7](), [src/footer.rs:74-117]()

### Version Compatibility

The header stores the specification version (`SPEC_VERSION` [src/constants.rs:18]()). On open, the version is checked:

```rust
if header.version != EXPECTED_VERSION { // EXPECTED_VERSION is SPEC_VERSION
    return Err(MemvidError::InvalidHeader {
        reason: "unsupported version".into(),
    });
}
```

Future versions may support migration or conversion between format versions.

Sources: [src/constants.rs:1-5](), [src/io/header.rs:104-109](), [src/constants.rs:18]()

### Encrypted File Detection

Encrypted `.mv2e` files use a different magic number (`MV2E`) in the header. The open path detects this early and provides an actionable error message:

```rust
let mut magic = [0u8; 4];
if file.read_exact(&mut magic).is_ok() && magic == *b"MV2E" {
    return Err(MemvidError::EncryptedFile {
        path: path_ref.to_path_buf(),
        hint: format!("Run: memvid unlock {}", path_ref.display()),
    });
}
```

Sources: [src/memvid/lifecycle.rs:311-319](), [src/error.rs:75-78]()

---

## Storage Efficiency

The `.mv2` format optimizes storage through several techniques:

| Technique | Implementation | Benefit |
|-----------|----------------|---------|
| **Frame Compression** | Smart Frames compressed in groups | Reduced file size |
| **Index Deduplication** | Tantivy's built-in compression | Efficient full-text index |
| **HNSW Quantization** | Vector index compression (`VectorCompression::Pq96`) [src/types/mod.rs:51]() | Compact vector storage |
| **Metadata Sharing** | Common fields stored once | No redundant metadata |
| **Append-Only** | No fragmentation or gaps | Predictable growth |

The result is a compact file that grows linearly with content while maintaining fast retrieval performance.

Sources: [README.md:50-52](), [README.md:60](), [src/types/mod.rs:51]()

---

## Summary

The `.mv2` file format is the foundation of Memvid's portable memory architecture:

- **Single File**: Everything in one atomic unit—no sidecars
- **Self-Contained**: Embeds data, indexes, and recovery log
- **Crash-Safe**: WAL ensures atomic commits and recovery
- **Portable**: Copy anywhere, works everywhere
- **Encrypted Variant**: `.mv2e` files protect sensitive content
- **Feature-Gated**: Optional indexes based on enabled features

This design enables Memvid to function as a zero-infrastructure memory layer that AI agents can carry with them across environments.

For the complete binary specification and byte-level layout, see MV2_SPEC.md in the repository root.

Sources: [README.md:38-62](), [README.md:285-307]()

---

# Page: Feature System

# Feature System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [Makefile](Makefile)
- [README.md](README.md)
- [src/symspell_cleanup.rs](src/symspell_cleanup.rs)

</details>



## Purpose and Scope

This document explains Memvid's modular feature flag system, which allows developers to selectively enable capabilities at compile time. Features control optional dependencies and functionality, ranging from search indexes to content extraction pipelines.

For implementation details of individual search systems, see [Search Indexes](#5.2). For build commands and compilation options, see [Build System and Makefile](#7.2). For the underlying storage architecture that all features share, see [Smart Frames and Memory Model](#3.1).

---

## Overview

Memvid uses Rust's conditional compilation system (`#[cfg(feature = "...")]`) to provide a minimal core with optional capabilities. This design enables:

- **Minimal builds**: Include only needed functionality to reduce binary size and dependencies
- **Selective dependencies**: Heavy dependencies like ONNX runtime or Whisper models are opt-in
- **Flexible deployment**: Different deployment targets can enable different feature combinations
- **Zero-cost abstractions**: Disabled features have no runtime overhead

The base `memvid-core` crate without any features provides frame-based storage, write-ahead logging, and commit semantics defined in [src/lib.rs](), [src/frame.rs](), and [src/wal.rs](). All search, extraction, and advanced capabilities are feature-gated.

Feature definitions are declared in [Cargo.toml:99-135](), where each feature maps to specific dependencies. The default feature set is defined at [Cargo.toml:100]() as `["lex", "pdf_extract", "simd"]`.

**Sources:** [Cargo.toml:99-135](), [README.md:146-160]()

---

## Feature Categories

### Search Features

| Feature | Dependencies | Cargo.toml Line | Purpose |
|---------|--------------|-----------------|---------|
| `lex` | `tantivy` | [Cargo.toml:103]() | Full-text search with BM25 ranking using Tantivy inverted index |
| `vec` | `ort`, `hnsw`, `ndarray`, `tokenizers`, `space`, `rand`, `rand_pcg` | [Cargo.toml:109]() | Vector similarity search using HNSW graphs with local ONNX embedding models |
| `clip` | `vec` (inherited), `image`, `rayon` | [Cargo.toml:110]() | Visual embeddings for image search using CLIP/SigLIP models |

The `lex` feature enables [src/lex/]() module for keyword-based search. The `vec` feature enables [src/vec.rs]() and [src/text_embed/]() for semantic similarity search. The `clip` feature depends on `vec` and adds visual embedding capabilities in [src/clip/]().

### Content Extraction Features

| Feature | Dependencies | Cargo.toml Line | Purpose |
|---------|--------------|-----------------|---------|
| `pdf_extract` | `pdf-extract` | [Cargo.toml:106]() | Pure Rust PDF text extraction without external dependencies |
| `pdf_oxide` | `pdf_oxide` | [Cargo.toml:108]() | High-accuracy PDF extraction with perfect word spacing (experimental) |
| `whisper` | `candle-core`, `candle-nn`, `candle-transformers`, `symphonia`, `rubato`, `tokenizers`, `hf-hub` | [Cargo.toml:119]() | Audio transcription using Whisper models with Candle ML framework |

These features enable multi-modal content processing. PDF extraction features are mutually exclusive alternatives. `whisper` requires model downloads and supports GPU acceleration through `metal`, `cuda`, and `accelerate` sub-features defined at [Cargo.toml:121-123]().

### Intelligence and Processing Features

| Feature | Dependencies | Cargo.toml Line | Purpose |
|---------|--------------|-----------------|---------|
| `symspell_cleanup` | `symspell` | [Cargo.toml:129]() | PDF text repair to fix broken word spacing ("emp lo yee" → "employee") |
| `api_embed` | `reqwest` | [Cargo.toml:131]() | Cloud-based embedding providers (OpenAI API support) |
| `simd` | `wide` | [Cargo.toml:133]() | SIMD acceleration for vector distance calculations |
| `logic_mesh` | `ort`, `ndarray`, `tokenizers` | [Cargo.toml:117]() | Entity-relationship graph with NER extraction using DistilBERT-NER |

### System Features

| Feature | Dependencies | Cargo.toml Line | Purpose |
|---------|--------------|-----------------|---------|
| `temporal_track` | None | [Cargo.toml:113]() | Natural language date parsing ("last Tuesday", "2 weeks ago") |
| `temporal_enrich` | `interim` | [Cargo.toml:114]() | Temporal enrichment for frame metadata |
| `parallel_segments` | `num_cpus`, `crossbeam-channel` | [Cargo.toml:115]() | Multi-threaded frame ingestion for high-throughput workloads |
| `encryption` | `argon2`, `aes-gcm`, `rand`, `zeroize` | [Cargo.toml:127]() | Password-based encryption for `.mv2e` encrypted capsules |
| `replay` | None | [Cargo.toml:125]() | Time-travel replay for agent sessions |

**Sources:** [Cargo.toml:99-135](), [README.md:146-160]()

---

## Feature Architecture

**Feature-to-Module Mapping Diagram**

This diagram shows how Cargo features map to code modules, structs, and external dependencies:

```mermaid
graph TB
    subgraph Core["Core (Always Compiled)"]
        Memvid["Memvid struct<br/>src/lib.rs"]
        SmartFrame["SmartFrame<br/>src/frame.rs"]
        WAL["WAL<br/>src/wal.rs"]
        TOC["TOC<br/>src/toc.rs"]
        Storage["MV2Storage<br/>src/storage.rs"]
    end
    
    subgraph LexFeature["feature = 'lex'"]
        LexModule["src/lex/mod.rs"]
        LexIndex["LexIndex<br/>src/lex/index.rs"]
        LexSegment["LexSegment<br/>src/lex/segment.rs"]
        TantivyDep["tantivy::Index"]
        
        LexModule --> LexIndex
        LexModule --> LexSegment
        LexIndex --> TantivyDep
    end
    
    subgraph VecFeature["feature = 'vec'"]
        VecModule["src/vec.rs"]
        VecIndex["VecIndex enum<br/>src/vec.rs:128-136"]
        VecBuilder["VecIndexBuilder<br/>src/vec.rs:37-116"]
        HnswIndex["HnswVecIndex<br/>src/vec.rs:242"]
        TextEmbed["LocalTextEmbedder<br/>src/text_embed/"]
        
        OrtDep["ort::Session<br/>ONNX Runtime"]
        HnswDep["hnsw::Hnsw"]
        
        VecModule --> VecIndex
        VecModule --> VecBuilder
        VecIndex --> HnswIndex
        VecBuilder --> HnswDep
        TextEmbed --> OrtDep
    end
    
    subgraph ClipFeature["feature = 'clip'"]
        ClipModule["src/clip/mod.rs"]
        ClipEmbedder["ClipEmbedder<br/>src/clip/embedder.rs"]
        ImageProcessor["src/clip/image.rs"]
        
        ClipEmbedder --> OrtDep
    end
    
    subgraph WhisperFeature["feature = 'whisper'"]
        WhisperModule["src/whisper/mod.rs"]
        WhisperTranscriber["WhisperTranscriber<br/>src/whisper/transcriber.rs"]
        AudioDecoder["src/whisper/audio.rs"]
        
        CandleDep["candle_transformers"]
        
        WhisperTranscriber --> CandleDep
    end
    
    subgraph ExtractFeatures["Extraction Features"]
        PDFExtract["src/extractors/pdf.rs"]
        PDFCleanup["#[cfg(feature=symspell_cleanup)]<br/>src/symspell_cleanup.rs"]
        
        PDFExtractLib["pdf-extract crate"]
        SymSpellLib["symspell crate"]
        
        PDFExtract --> PDFExtractLib
        PDFCleanup --> SymSpellLib
    end
    
    subgraph SystemFeatures["System Features"]
        ParallelBuilder["src/parallel.rs<br/>#[cfg(feature=parallel_segments)]"]
        Encryption["src/encryption.rs<br/>#[cfg(feature=encryption)]"]
        
        RayonDep["rayon::ThreadPool"]
        CryptoDep["aes-gcm, argon2"]
        
        ParallelBuilder --> RayonDep
        Encryption --> CryptoDep
    end
    
    Memvid --> SmartFrame
    Memvid --> WAL
    Memvid --> TOC
    Memvid --> Storage
    
    Memvid -.->|"#[cfg(feature=lex)]"| LexModule
    Memvid -.->|"#[cfg(feature=vec)]"| VecModule
    Memvid -.->|"#[cfg(feature=clip)]"| ClipModule
    Memvid -.->|"#[cfg(feature=whisper)]"| WhisperModule
    Memvid -.->|"#[cfg(feature=pdf_extract)]"| PDFExtract
    Memvid -.->|"#[cfg(feature=parallel_segments)]"| ParallelBuilder
    Memvid -.->|"#[cfg(feature=encryption)]"| Encryption
```

This diagram illustrates the conditional compilation boundaries. The `Memvid` struct's methods are conditionally compiled based on enabled features. For example:

- `Memvid::search()` requires either `lex` or `vec` feature
- `Memvid::enable_lex()` is only available when `lex` is enabled
- `Memvid::put_parallel()` requires `parallel_segments` feature
- `VecIndex` enum at [src/vec.rs:128-136]() has different variants based on compilation features

**Sources:** [Cargo.toml:99-135](), [src/vec.rs:1-300]()

---

## Enabling Features

### In Cargo.toml

Enable specific features in your project's `Cargo.toml`:

```toml
[dependencies]
memvid-core = { version = "2.0", features = ["lex", "vec", "temporal_track"] }
```

This syntax enables three features: `lex`, `vec`, and `temporal_track`. The resulting binary will include full-text search, vector search, and natural language date parsing.

**Sources:** [README.md:143-146]()

### Using Cargo Command Line

Build with specific features using `cargo build`:

```bash
cargo build --release --features "lex,vec,temporal_track"
```

Build with all features:

```bash
cargo build --release --all-features
```

Build with no features (minimal core only):

```bash
cargo build --release --no-default-features
```

**Sources:** [Makefile:59](), [Makefile:46](), [Makefile:47]()

### Default Features

Memvid defines three default features in [Cargo.toml:100]():

```toml
default = ["lex", "pdf_extract", "simd"]
```

This means building `memvid-core` without explicit features enables:
- `lex`: Full-text search with Tantivy
- `pdf_extract`: Pure Rust PDF text extraction
- `simd`: SIMD-accelerated vector distance calculations

These provide a balanced feature set for development: text search, PDF support, and performance optimizations, while keeping binary size reasonable (~20-30MB) and avoiding heavy ONNX dependencies.

To build with no features (minimal core):
```bash
cargo build --no-default-features
```

To build with all features:
```bash
cargo build --all-features
```

**Sources:** [Cargo.toml:100](), [README.md:162-166]()

---

## Feature Interaction Matrix

The following table shows common feature combinations and their use cases:

| Feature Combination | Binary Size | Dependencies | Use Case |
|-------------------|-------------|--------------|----------|
| (none) | ~5MB | Core only | Minimal append-only storage, no search |
| `lex` | ~15MB | tantivy | Text-only keyword search |
| `lex,pdf_extract` (default) | ~20MB | tantivy, pdf-extract | PDF document search |
| `vec` | ~50MB | ort, hnsw | Semantic search with embeddings |
| `lex,vec` | ~55MB | tantivy, ort, hnsw | Hybrid search (keyword + semantic) |
| `lex,vec,clip` | ~150MB | tantivy, ort, hnsw, image | Multi-modal search (text + images) |
| `lex,vec,whisper` | ~200MB | tantivy, ort, candle | Multi-modal search (text + audio) |
| `lex,vec,api_embed` | ~55MB | tantivy, ort, reqwest | Semantic search with cloud embeddings |
| `all-features` | ~250MB | All dependencies | Full-featured deployment |

Binary sizes are approximate for release builds on x86_64 Linux. ONNX-based features (`vec`, `clip`) and Candle-based features (`whisper`) significantly increase binary size due to ML runtime dependencies. The `api_embed` feature adds minimal overhead as it uses external API calls rather than local models.

**Feature Compatibility Notes:**

- `clip` requires `vec` (inherits ONNX dependency)
- `whisper` and `vec` both use ONNX but for different models
- `symspell_cleanup` requires downloading dictionary files via `make download-models` [Makefile:30-34]()
- GPU acceleration features (`metal`, `cuda`, `accelerate`) are mutually exclusive
- `pdf_extract` and `pdf_oxide` are alternative PDF extractors (both can be enabled but pdf_extract is preferred)

**Sources:** [Cargo.toml:99-135](), [README.md:146-160](), [Makefile:30-34]()

---

## Feature Dependencies and Conflicts

```mermaid
graph LR
    subgraph Independent["Independent Features"]
        lex["lex"]
        pdf_extract["pdf_extract"]
        temporal_track["temporal_track"]
        parallel_segments["parallel_segments"]
        encryption["encryption"]
        symspell_cleanup["symspell_cleanup"]
        api_embed["api_embed"]
        simd["simd"]
    end
    
    subgraph ONNXBased["ONNX Runtime Required"]
        vec["vec"]
        clip["clip"]
        logic_mesh["logic_mesh"]
        
        ORT["ort crate<br/>(ONNX Runtime)"]
        
        vec --> ORT
        clip --> ORT
        logic_mesh --> ORT
    end
    
    subgraph CandleBased["Candle ML Framework Required"]
        whisper["whisper"]
        
        CandleCore["candle-core crate"]
        CandleNN["candle-nn crate"]
        CandleTransformers["candle-transformers crate"]
        
        whisper --> CandleCore
        whisper --> CandleNN
        whisper --> CandleTransformers
    end
    
    subgraph SearchAPIs["Search API Methods"]
        SearchReq["SearchRequest struct"]
        SearchResp["SearchResponse struct"]
        SearchMethod["Memvid::search()"]
        
        SearchReq --> SearchMethod
        SearchMethod --> SearchResp
    end
    
    lex -.enables.-> SearchMethod
    vec -.enables.-> SearchMethod
    
    pdf_extract -.used by.-> lex
    clip -.requires.-> vec
    whisper -.produces text for.-> lex
    symspell_cleanup -.enhances.-> pdf_extract
    api_embed -.alternative to.-> vec
```

**Compatibility notes:**

- All features are compatible with each other.
- ONNX-based features (`vec`, `clip`, `logic_mesh`) share the same ONNX Runtime dependency.
- `pdf_extract` can work with or without `lex`, but extracted text is only searchable if `lex` is enabled.
- `clip` produces embeddings that require `vec` to be searchable.
- `whisper` produces transcriptions that work with `lex` or `vec`.
- `symspell_cleanup` enhances the quality of text extracted by `pdf_extract` by correcting word spacing.
- `api_embed` provides an alternative to local embedding models enabled by `vec` for generating embeddings.

**Sources:** [Cargo.toml:99-135]()

---

## Conditional API Surface

The `Memvid` struct's public API changes based on enabled features:

### Always Available (No Features Required)

- `Memvid::create(path)` - Create new memory file
- `Memvid::open(path)` - Open existing memory file
- `put_bytes(data)` - Store raw bytes
- `put_bytes_with_options(data, opts)` - Store with metadata
- `commit()` - Persist frames to storage
- `timeline()` - List frames chronologically

### Feature-Gated Methods

| Method | Required Feature | Description |
|--------|-----------------|-------------|
| `search(request)` | `lex` or `vec` | Perform search queries |
| `search_lex(request)` | `lex` | Full-text search only |
| `search_vec(request)` | `vec` | Vector search only |
| `ingest_pdf(path)` | `pdf_extract` | Extract and store PDF text |
| `embed_image(path)` | `clip` | Generate visual embeddings |
| `transcribe_audio(path)` | `whisper` | Transcribe audio to text |
| `encrypt_capsule(password)` | `encryption` | Create encrypted `.mv2e` file |

For complete API documentation, see [Rust API](#4.2).

**Sources:** [README.md:152-182]()

---

## Build Configuration

The following diagram shows the build process with feature selection:

```mermaid
graph TB
    subgraph Dev["Developer Environment"]
        CargoToml["Cargo.toml<br/>feature declarations"]
        Makefile["Makefile<br/>FEATURES variable"]
    end
    
    subgraph BuildCmd["Build Commands"]
        MakeBuild["make build<br/>--features lex,pdf_extract"]
        MakeBuildAll["make build-all-features<br/>--all-features"]
        CargoCustom["cargo build<br/>--features custom,combo"]
    end
    
    subgraph Compilation["Conditional Compilation"]
        CfgLex["#cfg(feature=lex)<br/>Compile lex module"]
        CfgVec["#cfg(feature=vec)<br/>Compile vec module"]
        CfgNone["No features<br/>Core only"]
    end
    
    subgraph Output["Build Artifacts"]
        Binary["target/release/memvid-core"]
        Size["Binary size varies<br/>15MB - 250MB"]
    end
    
    CargoToml --> MakeBuild
    CargoToml --> MakeBuildAll
    CargoToml --> CargoCustom
    Makefile --> MakeBuild
    
    MakeBuild --> CfgLex
    MakeBuild -.may enable.-> CfgVec
    MakeBuildAll --> CfgLex
    MakeBuildAll --> CfgVec
    CargoCustom --> CfgNone
    
    CfgLex --> Binary
    CfgVec --> Binary
    CfgNone --> Binary
    
    Binary --> Size
```

**Sources:** [Makefile:9](), [Makefile:34-44]()

---

## Testing with Features

Tests may require specific features to be enabled. Integration tests use conditional compilation to run feature-specific test cases.

### Running Tests

```bash
# Run tests with default features (lex, pdf_extract, simd)
cargo test

# Run tests with all features
cargo test --all-features

# Run specific test requiring features
cargo test --test search --features "lex,vec"

# Run test without default features
cargo test --no-default-features
```

### Conditional Test Compilation

Integration tests in `tests/` use `#[cfg(feature = "...")]` to conditionally compile test cases. For example, [tests/single_file.rs:227-253]() demonstrates this pattern:

```rust
#[test]
#[cfg(feature = "lex")]
fn enable_lex_maintains_single_file() {
    let dir = TempDir::new().unwrap();
    let path = dir.path().join("test.mv2");

    {
        let mut mem = Memvid::create(&path).unwrap();
        mem.enable_lex().unwrap();  // Only available with lex feature
        
        let opts = PutOptions {
            uri: Some("mv2://test".to_string()),
            search_text: Some("Searchable content".to_string()),
            ..Default::default()
        };
        mem.put_bytes_with_options(b"Content", opts).unwrap();
        mem.commit().unwrap();
    }

    let file_count = count_files(dir.path());
    assert_eq!(file_count, 1, "Lex index should be embedded, found: {:?}", 
               list_files(dir.path()));
}
```

This test only compiles and runs when the `lex` feature is enabled. Without the feature, the `enable_lex()` method doesn't exist on the `Memvid` struct, causing a compilation error if not guarded.

### Platform-Specific Test Skipping

Some tests are conditionally skipped on specific platforms due to feature interaction with OS-level behavior. For example, [tests/single_file.rs:397-429]() shows tests skipped on Windows due to file locking behavior with Tantivy:

```rust
#[test]
#[cfg(not(target_os = "windows"))]
fn large_file_maintains_single_file() {
    // Test skipped on Windows due to Tantivy file locking
}
```

**Sources:** [tests/single_file.rs:227-253](), [tests/single_file.rs:397-429](), [Cargo.toml:99-135]()

---

## Feature Selection Strategy

Choose features based on deployment requirements:

**Minimal Deployment** (No features):
- Use case: Embedded systems, append-only storage
- Trade-offs: No search capability, smallest binary

**Text-Only Deployment** (`lex`, `pdf_extract`):
- Use case: Document management, knowledge bases
- Trade-offs: No semantic search, ~20MB binary

**Semantic Search** (`lex`, `vec`):
- Use case: AI agents, semantic retrieval
- Trade-offs: ONNX Runtime dependency, ~55MB binary

**Multi-Modal** (`lex`, `vec`, `clip`, `whisper`):
- Use case: Full-featured AI memory systems
- Trade-offs: Large binary (~200MB+), heavy dependencies

**Production with Encryption** (all features + `encryption`):
- Use case: Secure enterprise deployments
- Trade-offs: Maximum binary size, all dependencies

The default Makefile configuration (`lex,pdf_extract`) provides a practical balance for most development and testing scenarios.

**Sources:** [README.md:128-146](), [Makefile:9]()

---

# Page: API Reference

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

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-release.yml](.github/workflows/docker-release.yml)
- [.gitignore](.gitignore)
- [Cargo.lock](Cargo.lock)
- [README.md](README.md)
- [docker/README.md](docker/README.md)
- [docker/cli/.dockerignore](docker/cli/.dockerignore)
- [docker/cli/Dockerfile](docker/cli/Dockerfile)
- [docker/cli/README.md](docker/cli/README.md)
- [docker/cli/TESTING.md](docker/cli/TESTING.md)

</details>



## Purpose and Scope

The Command Line Interface (CLI) provides terminal-based access to all core Memvid operations, including memory file creation, content ingestion, search, and RAG-based question answering. This document covers the `memvid` command-line tool, its installation, commands, options, and usage patterns.

For programmatic access within applications, see the [Node.js SDK](#4.3), [Python SDK](#4.4), or [Rust API](#4.2). For Docker-specific deployment details, see [Using the Docker CLI Image](#6.1).

**Sources:** [README.md:102-111](), [docker/cli/README.md:1-10]()

---

## Overview

The Memvid CLI is distributed as the `memvid-cli` npm package and provides a command-line wrapper around the Rust `memvid-core` library. The CLI can be installed directly via npm or run through a pre-built Docker image without requiring local Node.js installation.

```mermaid
graph TB
    subgraph "CLI Distribution"
        NPM["npm package<br/>memvid-cli"]
        Docker["Docker image<br/>memvid/cli"]
    end
    
    subgraph "CLI Layer"
        Command["memvid command<br/>Node.js wrapper"]
        Parser["Argument parser<br/>Command routing"]
    end
    
    subgraph "Core Layer"
        Core["memvid-core<br/>Rust implementation"]
        MV2["*.mv2 files<br/>Memory storage"]
    end
    
    NPM --> Command
    Docker --> Command
    Command --> Parser
    Parser --> Core
    Core --> MV2
    
    Parser -.create.-> Core
    Parser -.put.-> Core
    Parser -.find.-> Core
    Parser -.ask.-> Core
    Parser -.stats.-> Core
```
**Diagram: Memvid CLI Architecture**
Sources: [README.md:106-111](), [docker/cli/README.md:1-10]()

---

## Installation

### Direct Installation (npm)

Install globally via npm to use the `memvid` command system-wide:

```bash
npm install -g memvid-cli
```

After installation, verify with:

```bash
memvid --version
memvid --help
```

### Docker Image

Pull the pre-built Docker image:

```bash
docker pull memvid/cli
```

The Docker image includes the CLI and all dependencies, requiring no local Node.js installation. See [Usage Patterns](#usage-patterns) for Docker-specific invocation syntax.

**Sources:** [README.md:108](), [docker/cli/README.md:7-9]()

---

## Command Reference

All CLI commands follow the pattern:

```
memvid <command> <memory-file> [options]
```

The following diagram maps CLI commands to their underlying operations:

```mermaid
graph LR
    subgraph "CLI Commands"
        Create["memvid create"]
        Put["memvid put"]
        Find["memvid find"]
        Ask["memvid ask"]
        Stats["memvid stats"]
        Help["memvid --help"]
        Version["memvid --version"]
    end
    
    subgraph "Core Operations"
        OpCreate["Memvid::create()"]
        OpPut["put_bytes_with_options()"]
        OpSearch["search()"]
        OpRAG["search() + LLM"]
        OpStats["metadata queries"]
    end
    
    Create --> OpCreate
    Put --> OpPut
    Find --> OpSearch
    Ask --> OpRAG
    Stats --> OpStats
```
**Diagram: CLI Commands to Core Operations Mapping**
Sources: [docker/cli/README.md:21-46]()

### create

Creates a new memory file.

**Syntax:**

```bash
memvid create <memory-file>
```

**Example:**

```bash
memvid create knowledge.mv2
```

Creates an empty `.mv2` file initialized with the Memvid file format structure (header, WAL, TOC).

**Sources:** [docker/cli/README.md:31](), [docker/cli/TESTING.md:33-35]()

### put

Ingests content into a memory file. Supports individual files, directories, and various content types.

**Syntax:**

```bash
memvid put <memory-file> --input <path> [options]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--input <path>` | File or directory to ingest |
| `--title <string>` | Set title metadata |
| `--uri <string>` | Set URI metadata |
| `--tag <key> <value>` | Add key-value tag |

**Examples:**

```bash
# Ingest a single file
memvid put memory.mv2 --input document.pdf

# Ingest a directory
memvid put memory.mv2 --input docs/

# Add with metadata
memvid put memory.mv2 --input report.pdf --title "Q4 Report" --tag project alpha
```

Content is automatically extracted based on file type (PDF, DOCX, images, audio) if the corresponding features are enabled in the underlying build.

**Sources:** [docker/cli/README.md:34](), [docker/cli/TESTING.md:38-40]()

### find

Performs search queries against a memory file.

**Syntax:**

```bash
memvid find <memory-file> --query <text> [options]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--query <text>` | Search query text |
| `--top-k <number>` | Number of results (default: 10) |
| `--snippet-chars <number>` | Snippet length (default: 200) |

**Example:**

```bash
# Basic search
memvid find knowledge.mv2 --query "machine learning"

# Limit results
memvid find knowledge.mv2 --query "AI" --top-k 5
```

The search combines lexical (BM25) and semantic (vector) retrieval if both `lex` and `vec` features are enabled.

**Sources:** [docker/cli/README.md:37](), [docker/cli/TESTING.md:43-45]()

### ask

Performs RAG-based question answering using retrieved context and an LLM.

**Syntax:**

```bash
memvid ask <memory-file> <question> [options]
```

**Options:**

| Option | Description |
|--------|-------------|
| `-m, --model <provider>` | LLM provider (e.g., `openai`) |
| `--top-k <number>` | Context retrieval count |

**Example:**

```bash
memvid ask memory.mv2 "What are the key findings?" -m openai
```

Requires appropriate API keys via environment variables (see [Environment Variables](#environment-variables)).

**Sources:** [docker/cli/README.md:39-42](), [docker/cli/TESTING.md:56-59]()

### stats

Displays statistics about a memory file.

**Syntax:**

```bash
memvid stats <memory-file>
```

**Example:**

```bash
memvid stats knowledge.mv2
```

Outputs information such as frame count, total size, index statistics, and metadata.

**Sources:** [docker/cli/README.md:45](), [docker/cli/TESTING.md:48-50]()

### Global Options

These options work with any command:

| Option | Description |
|--------|-------------|
| `--help` | Display help information |
| `--version` | Display version number |

**Sources:** [docker/cli/README.md:24-28]()

---

## Environment Variables

The CLI reads the following environment variables for authentication and configuration:

### MEMVID_API_KEY

API key for Memvid cloud features (if applicable).

```bash
export MEMVID_API_KEY="mv2_..."
```

### OPENAI_API_KEY

OpenAI API key for the `ask` command when using `-m openai`.

```bash
export OPENAI_API_KEY="sk-..."
```

### Docker Environment Variable Passing

When using Docker, environment variables are passed with the `-e` flag:

```bash
docker run --rm -v $(pwd):/data \
  -e MEMVID_API_KEY="mv2_..." \
  -e OPENAI_API_KEY="sk-..." \
  memvid/cli ask memory.mv2 "question"
```

**Sources:** [docker/cli/README.md:48-56](), [docker/cli/README.md:83-85]()

---

## Usage Patterns

The CLI supports three primary usage patterns depending on deployment preference:

```mermaid
graph TB
    subgraph "Pattern 1: Direct Installation"
        Dir1["npm install -g memvid-cli"]
        Dir2["memvid create memory.mv2"]
        Dir3["Files in current directory"]
        
        Dir1 --> Dir2
        Dir2 --> Dir3
    end
    
    subgraph "Pattern 2: Docker with Volume Mount"
        Dock1["docker pull memvid/cli"]
        Dock2["docker run -v pwd:/data memvid/cli"]
        Dock3["Files mounted from host"]
        
        Dock1 --> Dock2
        Dock2 --> Dock3
    end
    
    subgraph "Pattern 3: Shell Alias"
        Alias1["alias memvid=docker run..."]
        Alias2["memvid create memory.mv2"]
        Alias3["Transparent Docker usage"]
        
        Alias1 --> Alias2
        Alias2 --> Alias3
    end
```
**Diagram: Memvid CLI Usage Patterns**
Sources: [docker/cli/README.md:21-72]()

### Pattern 1: Direct Installation

After installing via npm, use the `memvid` command directly:

```bash
# Installation
npm install -g memvid-cli

# Usage
memvid create memory.mv2
memvid put memory.mv2 --input docs/
memvid find memory.mv2 --query "search term"
```

Memory files are created in the current working directory.

**Sources:** [README.md:108]()

### Pattern 2: Docker with Volume Mounting

Run commands through Docker, mounting the current directory to `/data`:

```bash
# Pull image
docker pull memvid/cli

# Create memory (files persist in host directory)
docker run --rm -v $(pwd):/data memvid/cli create my-memory.mv2

# Add documents
docker run --rm -v $(pwd):/data memvid/cli put my-memory.mv2 --input doc.pdf

# Search
docker run --rm -v $(pwd):/data memvid/cli find my-memory.mv2 --query "text"

# With environment variables
docker run --rm -v $(pwd):/data \
  -e OPENAI_API_KEY="sk-..." \
  memvid/cli ask my-memory.mv2 "question" -m openai
```

The `--rm` flag removes the container after execution. The `-v $(pwd):/data` mount makes the host's current directory available at `/data` in the container (the container's working directory).

**Sources:** [docker/cli/README.md:12-19](), [docker/cli/README.md:23-46]()

### Pattern 3: Shell Alias (Recommended for Docker)

Create a shell alias to use Docker transparently:

**Bash/Zsh:**

Add to `~/.bashrc` or `~/.zshrc`:

```bash
alias memvid='docker run --rm -v $(pwd):/data -e MEMVID_API_KEY -e OPENAI_API_KEY memvid/cli'
```

The `-e` flags without values pass through environment variables from the host.

**Usage after alias:**

```bash
memvid create my-memory.mv2
memvid put my-memory.mv2 --input docs/
memvid find my-memory.mv2 --query "hello"
```

The alias pattern provides the portability benefits of Docker with the convenience of direct CLI usage.

**Sources:** [docker/cli/README.md:58-72]()

### Pattern 4: Docker Compose

For service integration, define Memvid in a `docker-compose.yml`:

```yaml
version: '3.8'
services:
  memvid:
    image: memvid/cli:latest
    volumes:
      - ./data:/data
    environment:
      - MEMVID_API_KEY=${MEMVID_API_KEY}
      - OPENAI_API_KEY=${OPENAI_API_KEY}
    entrypoint: ["memvid"]
    command: ["stats", "my-memory.mv2"]
```

**Sources:** [docker/cli/README.md:74-88]()

---

## Working Directory and File Paths

The following diagram illustrates how file paths are resolved in different usage patterns:

```mermaid
graph TB
    subgraph "Direct Installation"
        DirCWD["Host CWD<br/>/home/user/project"]
        DirMV2["memory.mv2<br/>Relative path resolution"]
        
        DirCWD --> DirMV2
    end
    
    subgraph "Docker Container"
        DockerMount["-v pwd:/data<br/>Volume mount"]
        DockerWD["Container WD<br/>/data"]
        DockerMV2["memory.mv2<br/>Resolved in /data"]
        HostMV2["Host file<br/>/home/user/project/memory.mv2"]
        
        DockerMount --> DockerWD
        DockerWD --> DockerMV2
        DockerMV2 -.mapped to.-> HostMV2
    end
```
**Diagram: File Path Resolution in CLI Usage**
When using Docker:
- The container's working directory is `/data` (configured via `WORKDIR` in the Dockerfile [docker/cli/Dockerfile:29]())
- The `-v $(pwd):/data` mount maps the host's current directory to `/data`
- File paths in commands are relative to `/data` (e.g., `memory.mv2` resolves to `/data/memory.mv2`)
- Files persist on the host filesystem after container removal

**Sources:** [docker/cli/README.md:12-19](), [docker/cli/Dockerfile:29]()

---

## Command Flow Architecture

The following diagram shows the execution flow from CLI invocation to core operations:

```mermaid
graph TB
    Input["User Command<br/>memvid put memory.mv2 --input doc.pdf"]
    
    subgraph "CLI Layer (Node.js)"
        ArgParse["Argument Parser<br/>Parse command and options"]
        Dispatch["Command Dispatcher<br/>Route to handler"]
        Handler["put Handler<br/>Process --input path"]
    end
    
    subgraph "Core Bindings"
        FFI["Node.js FFI<br/>Native module bridge"]
        CoreAPI["memvid-core API<br/>put_bytes_with_options()"]
    end
    
    subgraph "Core Operations"
        Extract["Content Extraction<br/>PDF/DOCX/Image/Audio"]
        Embed["Embedding Generation<br/>If vec feature enabled"]
        Index["Index Updates<br/>Lex + Vec + Time"]
        Write["WAL Write<br/>Frame creation"]
        Commit["Commit Operation<br/>Persist to .mv2"]
    end
    
    Input --> ArgParse
    ArgParse --> Dispatch
    Dispatch --> Handler
    Handler --> FFI
    FFI --> CoreAPI
    CoreAPI --> Extract
    Extract --> Embed
    Embed --> Index
    Index --> Write
    Write --> Commit
```
**Diagram: CLI Command Execution Flow**
Sources: [README.md:150-182](), [docker/cli/README.md:33-34]()

---

## Examples

### Basic Memory Creation and Search

```bash
# Create memory file
memvid create docs.mv2

# Add content
memvid put docs.mv2 --input paper.pdf --title "Research Paper"
memvid put docs.mv2 --input notes.txt --title "Meeting Notes"

# Search
memvid find docs.mv2 --query "research methodology" --top-k 5

# View statistics
memvid stats docs.mv2
```

**Sources:** [docker/cli/TESTING.md:25-51]()

### Batch Ingestion

```bash
# Create memory
memvid create knowledge.mv2

# Ingest entire directory
memvid put knowledge.mv2 --input ./documents/

# Search across all documents
memvid find knowledge.mv2 --query "quarterly results"
```

**Sources:** [docker/cli/README.md:34]()

### RAG Question Answering

```bash
# Set API key
export OPENAI_API_KEY="sk-..."

# Ask questions
memvid ask knowledge.mv2 "What are the key findings from Q4?" -m openai
memvid ask knowledge.mv2 "Summarize the methodology section" -m openai
```

**Sources:** [docker/cli/README.md:39-42]()

### Docker with Environment Variables

```bash
# Create and populate memory
docker run --rm -v $(pwd):/data memvid/cli create research.mv2
docker run --rm -v $(pwd):/data memvid/cli put research.mv2 --input paper.pdf

# Ask with API key
docker run --rm -v $(pwd):/data \
  -e OPENAI_API_KEY="sk-..." \
  memvid/cli ask research.mv2 "What is the main contribution?" -m openai
```

**Sources:** [docker/cli/README.md:50-56]()

### Multi-Step Workflow

```bash
# Create memory
memvid create codebase.mv2

# Add documentation files with metadata
memvid put codebase.mv2 --input README.md --tag type docs
memvid put codebase.mv2 --input API.md --tag type api --tag category reference

# Search with natural language
memvid find codebase.mv2 --query "authentication and authorization"

# Get statistics
memvid stats codebase.mv2
```

**Sources:** [docker/cli/README.md:31-45]()

---

## Relationship to Other Interfaces

The CLI provides command-line access to the same underlying `memvid-core` library used by other interfaces:

| Interface | Use Case | Installation |
|-----------|----------|--------------|
| **CLI (this page)** | Terminal usage, scripts, Docker | `npm install -g memvid-cli` |
| **Rust API** ([Rust API](#4.2)) | Native Rust applications | `cargo add memvid-core` |
| **Node.js SDK** ([Node.js SDK](#4.3)) | JavaScript/TypeScript apps | `npm install @memvid/sdk` |
| **Python SDK** ([Python SDK](#4.4)) | Python applications | `pip install memvid-sdk` |

All interfaces operate on the same `.mv2` file format ([The .mv2 File Format](#3.2)) and provide access to the same core features ([Feature System](#3.3)).

**Sources:** [README.md:102-111]()

---

# Page: Rust API

# Rust API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/memvid/frame.rs](src/memvid/frame.rs)
- [src/memvid/mutation.rs](src/memvid/mutation.rs)
- [src/memvid/search/api.rs](src/memvid/search/api.rs)
- [src/search/tantivy/engine.rs](src/search/tantivy/engine.rs)
- [src/types/search.rs](src/types/search.rs)
- [tests/mutation.rs](tests/mutation.rs)

</details>



This page documents the core Rust API exposed by `memvid-core`. It covers the primary types (`Memvid`, `PutOptions`, `SearchRequest`), lifecycle management, ingestion methods, search operations, and feature-specific APIs. For internal file format details, see [The .mv2 File Format](). For high-level architectural concepts, see [Core Concepts]().

---

## API Overview

The Rust API is centered around the `Memvid` struct, which provides exclusive or shared access to a single `.mv2` file. All operations flow through this handle, which maintains file locks, in-memory indexes, and the write-ahead log state.

### Main Entry Points

| API Surface | Purpose |
|------------|---------|
| `Memvid::create()` | Create a new `.mv2` file with empty indexes |
| `Memvid::open()` | Open existing file with exclusive lock (read-write) |
| `Memvid::open_read_only()` | Open with shared lock (read-only, concurrent) |
| `put_bytes()` / `put_bytes_with_options()` | Ingest raw bytes or documents with metadata |
| `commit()` | Flush WAL and rebuild indexes |
| `search()` | Unified search (lexical, vector, hybrid, temporal) |
| `timeline()` | Chronological traversal of frames |
| `stats()` | Memory statistics (frame count, index status) |

**Diagram: Core API Structure**

```mermaid
graph TB
    subgraph "Public API Surface"
        Create["Memvid::create(path)"]
        Open["Memvid::open(path)"]
        OpenRO["Memvid::open_read_only(path)"]
        
        Create --> MemvidHandle["Memvid Handle"]
        Open --> MemvidHandle
        OpenRO --> MemvidHandle
        
        MemvidHandle --> PutBytes["put_bytes(bytes)"]
        MemvidHandle --> PutOptions["put_bytes_with_options(bytes, opts)"]
        MemvidHandle --> PutEmbed["put_with_embedding(bytes, vec)"]
        MemvidHandle --> Commit["commit()"]
        MemvidHandle --> Search["search(SearchRequest)"]
        MemvidHandle --> Timeline["timeline(TimelineQuery)"]
        MemvidHandle --> Stats["stats()"]
        
        PutOptions --> PutOptionsBuilder["PutOptions::builder()"]
        PutOptionsBuilder --> BuilderMethods[".title() .uri() .tag() .build()"]
        
        Search --> SearchResponse["SearchResponse"]
        Timeline --> TimelineEntries["Vec<TimelineEntry>"]
        Stats --> StatsStruct["Stats"]
    end
    
    subgraph "Feature-Gated APIs"
        EnableLex["enable_lex()"]
        EnableVec["enable_vec()"]
        EnableClip["enable_clip()"]
        SearchLex["search_lex(query, limit)"]
        SearchVec["search_vec(query, limit)"]
        SearchClip["search_clip(query, limit)"]
        
        MemvidHandle --> EnableLex
        MemvidHandle --> EnableVec
        MemvidHandle --> EnableClip
        MemvidHandle --> SearchLex
        MemvidHandle --> SearchVec
        MemvidHandle --> SearchClip
    end
    
    subgraph "Advanced APIs"
        BeginBatch["begin_batch(PutManyOpts)"]
        EndBatch["end_batch()"]
        PutParallel["put_parallel_inputs(inputs, BuildOpts)"]
        CommitSkipIndexes["commit_skip_indexes()"]
        FinalizeIndexes["finalize_indexes()"]
        
        MemvidHandle --> BeginBatch
        MemvidHandle --> EndBatch
        MemvidHandle --> PutParallel
        MemvidHandle --> CommitSkipIndexes
        MemvidHandle --> FinalizeIndexes
    end
```

**Sources:** [src/memvid/lifecycle.rs:44-105](), [src/lib.rs:174-179]()

---

## Lifecycle and File Operations

### Creating and Opening Memories

The `Memvid` struct is the primary handle for interacting with `.mv2` files. It enforces single-writer semantics via OS-level file locks.

**Creation:**

```rust
pub fn create<P: AsRef<Path>>(path: P) -> Result<Self>
```

Creates a new `.mv2` file with initialized header, embedded WAL, and empty TOC. The file is locked exclusively for the lifetime of the handle. Default features (`lex`, `vec`, `clip`) are enabled if their respective feature flags are compiled in.

**Opening:**

```rust
pub fn open<P: AsRef<Path>>(path: P) -> Result<Self>
pub fn open_read_only<P: AsRef<Path>>(path: P) -> Result<Self>
```

- `open()`: Acquires exclusive lock, performs WAL recovery if needed, loads indexes
- `open_read_only()`: Acquires shared lock (allows concurrent readers), no mutations permitted

**Diagram: Lifecycle State Machine**

```mermaid
stateDiagram-v2
    [*] --> FileNotExists
    FileNotExists --> Created: "Memvid::create()"
    Created --> Writable: "exclusive lock acquired"
    
    FileExists --> Opening: "Memvid::open()"
    Opening --> HeaderRead: "HeaderCodec::read()"
    HeaderRead --> TOCRead: "read_toc()"
    TOCRead --> WALRecovery: "EmbeddedWal::open()"
    WALRecovery --> IndexLoad: "load_lex_index_from_manifest()"
    IndexLoad --> Writable
    
    FileExists --> OpeningRO: "Memvid::open_read_only()"
    OpeningRO --> HeaderRead
    TOCRead --> ReadOnly: "shared lock acquired"
    
    Writable --> Mutating: "put_bytes() / put_bytes_with_options()"
    Mutating --> WALAppend: "wal.append_entry()"
    WALAppend --> Dirty: "dirty = true"
    Dirty --> Committing: "commit()"
    Committing --> Rebuilding: "rebuild_indexes()"
    Rebuilding --> TOCWrite: "rewrite_toc_footer()"
    TOCWrite --> Writable
    
    Writable --> Closed: "Drop"
    ReadOnly --> Closed: "Drop"
    Closed --> [*]
```

**Sources:** [src/memvid/lifecycle.rs:137-267](), [src/memvid/lifecycle.rs:308-454]()

### The Memvid Struct

The `Memvid` struct maintains all state required for operating on a `.mv2` file:

**Core Fields:**

| Field | Type | Purpose |
|-------|------|---------|
| `file` | `File` | OS file handle for the `.mv2` file |
| `path` | `PathBuf` | Absolute path to the memory file |
| `lock` | `FileLock` | OS-level exclusive or shared lock |
| `read_only` | `bool` | Whether opened in read-only mode |
| `header` | `Header` | Parsed header (magic, version, offsets) |
| `toc` | `Toc` | Table of contents (frames, manifests, catalog) |
| `wal` | `EmbeddedWal` | Write-ahead log for crash safety |
| `data_end` | `u64` | End offset of data region (for appending) |
| `generation` | `u64` | Commit counter (incremented on each commit) |
| `dirty` | `bool` | Whether uncommitted changes exist |

**Index State:**

| Field | Type | Purpose |
|-------|------|---------|
| `lex_enabled` | `bool` | Whether lexical search is enabled |
| `lex_index` | `Option<LexIndex>` | In-memory inverted index (embedded lex segments) |
| `tantivy` | `Option<TantivyEngine>` | Tantivy full-text search engine |
| `vec_enabled` | `bool` | Whether vector search is enabled |
| `vec_index` | `Option<VecIndex>` | In-memory HNSW index for semantic search |
| `vec_model` | `Option<String>` | Bound embedding model name (for consistency) |
| `clip_enabled` | `bool` | Whether CLIP visual search is enabled |
| `clip_index` | `Option<ClipIndex>` | CLIP visual embeddings index |

**Advanced State:**

| Field | Type | Purpose |
|-------|------|---------|
| `temporal_track` | `Option<TemporalTrack>` | Time-based mentions and anchors (temporal_track feature) |
| `memories_track` | `MemoriesTrack` | Structured memory cards (Logic-Mesh integration) |
| `logic_mesh` | `LogicMesh` | Entity-relationship graph for hybrid search |
| `sketch_track` | `SketchTrack` | Fast candidate generation via SimHash sketches |
| `batch_opts` | `Option<PutManyOpts>` | Active batch mode configuration |

**Sources:** [src/memvid/lifecycle.rs:44-105](), [src/memvid/lifecycle.rs:181-223]()

---

## Feature Flags

Memvid uses Cargo feature flags to control which capabilities are compiled into the binary. This allows lightweight builds that exclude unused dependencies (e.g., ONNX, Tantivy).

**Available Features:**

| Feature | Default | Dependencies | Capability |
|---------|---------|--------------|------------|
| `lex` | ✓ | `tantivy` | Full-text search with BM25 ranking |
| `vec` | ✓ | `onnxruntime`, `tokenizers` | Local text embeddings (BGE, Nomic, GTE) |
| `clip` | ✓ | `onnxruntime`, `image` | Visual embeddings for image search |
| `whisper` | ✗ | `onnxruntime` | Audio transcription |
| `pdf_extract` | ✓ | `lopdf` | Pure Rust PDF text extraction |
| `temporal_track` | ✓ | `time`, `regex` | Natural language date parsing |
| `parallel_segments` | ✓ | `rayon`, `num_cpus` | Multi-threaded ingestion |
| `encryption` | ✗ | `aes-gcm`, `argon2` | Password-based `.mv2e` capsules |
| `symspell_cleanup` | ✓ | `symspell` | PDF OCR artifact repair |
| `api_embed` | ✗ | `reqwest` | OpenAI cloud embeddings |

**Example Usage:**

```toml
[dependencies]
memvid-core = { version = "2.0", features = ["lex", "vec", "temporal_track"] }
```

**Sources:** [Cargo.toml (implied)]()

---

## Ingestion API

### Basic Ingestion

**`put_bytes()`** — Ingest raw bytes with auto-generated metadata:

```rust
pub fn put_bytes(&mut self, bytes: &[u8]) -> Result<u64>
```

Returns the WAL sequence number. The frame ID is deterministic: `frame_id = toc.frames.len() + pending_frame_inserts`.

**`put_bytes_with_options()`** — Ingest with explicit metadata:

```rust
pub fn put_bytes_with_options(&mut self, bytes: &[u8], options: PutOptions) -> Result<u64>
```

The `PutOptions` struct allows specifying title, URI, tags, labels, search text overrides, and more.

**Diagram: Ingestion Pipeline with Code Entities**

```mermaid
graph LR
    Input["bytes: &[u8]<br/>options: PutOptions"]
    Input --> Extract["extract_via_registry()"]
    
    Extract --> ReaderRegistry["ReaderRegistry::find_reader()"]
    ReaderRegistry --> PDFReader["PdfReader::extract()"]
    ReaderRegistry --> XLSXReader["XlsxReader::extract()"]
    ReaderRegistry --> Fallback["PassthroughReader"]
    
    PDFReader --> ExtractedDoc["ExtractedDocument"]
    XLSXReader --> ExtractedDoc
    Fallback --> ExtractedDoc
    
    ExtractedDoc --> Chunker["plan_document_chunks()"]
    Chunker --> Chunks["Vec<(text, TextChunkRange)>"]
    
    Chunks --> WALEntry["bincode::encode(WalRecord)"]
    WALEntry --> WAL["EmbeddedWal::append_entry()"]
    WAL --> Pending["pending_frame_inserts += chunks.len()"]
    
    Pending --> Commit["commit()"]
    Commit --> ApplyRecords["apply_records()"]
    ApplyRecords --> MaterializeFrames["toc.frames.push(Frame)"]
    MaterializeFrames --> RebuildIndexes["rebuild_indexes()"]
    RebuildIndexes --> WriteTOC["rewrite_toc_footer()"]
```

**Sources:** [src/memvid/mutation.rs:324-368](), [src/memvid/mutation.rs:1156-1380]()

### PutOptions and Builder

`PutOptions` is constructed via a builder pattern:

```rust
let opts = PutOptions::builder()
    .title("Meeting Notes")
    .uri("mv2://meetings/2024-01-15")
    .tag("project", "alpha")
    .tag("priority", "high")
    .label("reviewed")
    .search_text("custom searchable text override")
    .build();
```

**Key Builder Methods:**

| Method | Signature | Purpose |
|--------|-----------|---------|
| `title()` | `.title(impl Into<String>)` | Human-readable title (used in search results) |
| `uri()` | `.uri(impl Into<String>)` | Unique identifier (e.g., `mv2://docs/readme.md`) |
| `tag()` | `.tag(k: impl Into<String>, v: impl Into<String>)` | Key-value metadata (filterable in search) |
| `label()` | `.label(impl Into<String>)` | String label (set membership) |
| `search_text()` | `.search_text(impl Into<String>)` | Override extracted text for search indexing |
| `track()` | `.track(impl Into<String>)` | Logical grouping (e.g., conversation ID) |

**Sources:** [src/types/frame.rs (PutOptions impl)](), [tests/mutation.rs:55-64]()

### Batch Operations

For high-throughput ingestion, batch mode skips per-entry fsync and defers index rebuilds:

**`begin_batch()`** — Enter batch mode:

```rust
pub fn begin_batch(&mut self, opts: PutManyOpts) -> Result<()>

let opts = PutManyOpts {
    skip_sync: true,                // Skip fsync on each append
    disable_auto_checkpoint: true,  // Accumulate all entries
    compression_level: 1,           // Lower compression for speed
    wal_pre_size_bytes: 64 * 1024 * 1024, // Pre-grow WAL to avoid mid-batch resizing
};
mem.begin_batch(opts)?;
```

**`end_batch()`** — Exit batch mode and flush:

```rust
pub fn end_batch(&mut self) -> Result<()>
```

Performs a single `fsync` for all accumulated writes, then restores normal operation.

**`commit_skip_indexes()`** — Commit without rebuilding indexes:

```rust
pub fn commit_skip_indexes(&mut self) -> Result<()>
```

Materializes frames from WAL into TOC but skips Tantivy, vector, and time index rebuilds. Use after batch ingestion, followed by:

**`finalize_indexes()`** — Rebuild all indexes in one pass:

```rust
pub fn finalize_indexes(&mut self) -> Result<()>
```

**Example Usage:**

```rust
let opts = PutManyOpts::default();
mem.begin_batch(opts)?;

for doc in documents {
    mem.put_bytes(doc.bytes())?;
}

mem.end_batch()?;
mem.commit_skip_indexes()?;  // Fast commit, no index rebuild
mem.finalize_indexes()?;     // Single O(n) index rebuild
```

**Sources:** [src/memvid/mutation.rs:757-831](), [src/memvid/mutation.rs:841-906](), [src/memvid/mutation.rs:913-921]()

### Embeddings and Vector Ingestion

**`put_with_embedding()`** — Ingest with pre-computed embedding:

```rust
pub fn put_with_embedding(&mut self, bytes: &[u8], embedding: Vec<f32>) -> Result<u64>
pub fn put_with_embedding_and_options(&mut self, bytes: &[u8], embedding: Vec<f32>, options: PutOptions) -> Result<u64>
```

The embedding is associated with the parent frame. To enable semantic search over chunks:

**`put_with_chunk_embeddings()`** — Embeddings for each chunk:

```rust
pub fn put_with_chunk_embeddings(
    &mut self,
    bytes: &[u8],
    parent_embedding: Option<Vec<f32>>,
    chunk_embeddings: Vec<Vec<f32>>,
    options: PutOptions,
) -> Result<u64>
```

Each chunk gets its own embedding, enabling fine-grained semantic search. The vector index maps `frame_id` to embedding, where child chunks use sequential frame IDs.

**Sources:** [src/memvid/mutation.rs:1463-1598]()

---

## Search API

### Unified Search

The `search()` method provides a unified interface for lexical, vector, hybrid, and temporal search:

```rust
pub fn search(&mut self, request: SearchRequest) -> Result<SearchResponse>
```

**SearchRequest Structure:**

| Field | Type | Purpose |
|-------|------|---------|
| `query` | `String` | Query string (text terms and field filters) |
| `top_k` | `usize` | Maximum number of results |
| `snippet_chars` | `usize` | Snippet length for result previews |
| `uri` | `Option<String>` | Filter by specific URI |
| `scope` | `Option<String>` | Filter by URI prefix (e.g., `mv2://docs/`) |
| `cursor` | `Option<String>` | Pagination cursor |
| `temporal` | `Option<TemporalFilter>` | Time-based filtering (temporal_track feature) |
| `as_of_frame` | `Option<FrameId>` | Time-travel to specific frame ID |
| `as_of_ts` | `Option<i64>` | Time-travel to specific timestamp |
| `no_sketch` | `bool` | Skip sketch pre-filtering |
| `acl_context` | `Option<AclContext>` | Access control context |
| `acl_enforcement_mode` | `AclEnforcementMode` | Audit or Enforce ACL rules |

**SearchResponse Structure:**

| Field | Type | Purpose |
|-------|------|---------|
| `query` | `String` | Echoed query string |
| `elapsed_ms` | `u128` | Search duration |
| `total_hits` | `usize` | Number of results |
| `hits` | `Vec<SearchHit>` | Ranked search results |
| `context` | `String` | Aggregated context for RAG |
| `next_cursor` | `Option<String>` | Pagination cursor |
| `engine` | `SearchEngineKind` | Which engine was used (Tantivy, Hybrid, etc.) |

**SearchHit Structure:**

| Field | Type | Purpose |
|-------|------|---------|
| `rank` | `usize` | Result position (1-indexed) |
| `frame_id` | `FrameId` | Frame identifier |
| `uri` | `String` | Frame URI |
| `title` | `Option<String>` | Frame title |
| `text` | `String` | Snippet text |
| `range` | `(usize, usize)` | Byte offsets in original content |
| `chunk_range` | `Option<(usize, usize)>` | Chunk-specific byte range |
| `score` | `Option<f32>` | Relevance score (BM25 or cosine similarity) |
| `matches` | `usize` | Number of matching terms |
| `metadata` | `Option<SearchHitMetadata>` | Tags, labels, timestamps, entities |

**Diagram: Search Request Flow**

```mermaid
graph TB
    Request["SearchRequest"]
    Request --> Parse["parse_query()"]
    Parse --> ParsedQuery["ParsedQuery:<br/>text_tokens, field_terms, date_range"]
    
    ParsedQuery --> PreFilter["Pre-filtering"]
    PreFilter --> DateFilter["frame_ids_in_date_range()"]
    PreFilter --> TemporalFilter["frame_ids_for_temporal_filter()"]
    PreFilter --> SketchFilter["find_sketch_candidates()"]
    
    DateFilter --> CandidateSet["HashSet<FrameId>"]
    TemporalFilter --> CandidateSet
    SketchFilter --> CandidateSet
    
    CandidateSet --> EngineSelect{Engine Selection}
    
    EngineSelect --> Tantivy["try_tantivy_search()<br/>TantivyEngine::search()"]
    EngineSelect --> LexFallback["search_with_lex_fallback()<br/>LexIndex::search()"]
    EngineSelect --> FiltersOnly["search_with_filters_only()"]
    
    Tantivy --> RawHits["Vec<(FrameId, BM25Score)>"]
    LexFallback --> RawHits
    FiltersOnly --> RawHits
    
    RawHits --> Snippets["generate_snippets()"]
    Snippets --> RecencyBoost["apply_recency_boost()"]
    RecencyBoost --> ACL["apply_acl_to_search_hits()"]
    ACL --> EnrichEntities["enrich_hits_with_entities()<br/>Logic-Mesh"]
    EnrichEntities --> Response["SearchResponse"]
```

**Sources:** [src/memvid/search/mod.rs:46-294](), [src/types/search.rs:40-75](), [src/types/search.rs:174-192](), [src/types/search.rs:78-95]()

### Engine-Specific Search

For direct access to specific search engines:

**Lexical Search:**

```rust
pub fn search_lex(&mut self, query: &str, limit: usize) -> Result<Vec<LexSearchHit>>
pub fn find(&mut self, query: &str, limit: usize) -> Result<Vec<LexSearchHit>>  // Alias
```

Uses embedded lex segments (pure Rust BM25) or falls back to Tantivy if available.

**Vector Search:**

```rust
pub fn search_vec(&mut self, query: &[f32], limit: usize) -> Result<Vec<VecSearchHit>>
```

Requires pre-computed query embedding. Searches HNSW index for cosine similarity.

**CLIP Visual Search:**

```rust
pub fn search_clip(&mut self, query: &[f32], limit: usize) -> Result<Vec<ClipSearchHit>>
```

Searches visual embeddings index with CLIP query embedding.

**Sources:** [src/memvid/search/api.rs:61-67](), [src/memvid/search/api.rs:70-73](), [src/memvid/search/api.rs:129-163](), [src/memvid/search/api.rs:233-257]()

### Hybrid Search with Pre-Computed Embeddings

**`vec_search_with_embedding()`** — Pure vector search with query embedding:

```rust
pub fn vec_search_with_embedding(
    &mut self,
    query: &str,
    query_embedding: &[f32],
    top_k: usize,
    snippet_chars: usize,
    scope: Option<&str>,
) -> Result<SearchResponse>
```

Performs vector-only search (like Chroma/Pinecone) but returns full `SearchResponse` with snippets and metadata.

**`vec_search_with_embedding_acl()`** — With ACL filtering:

```rust
pub fn vec_search_with_embedding_acl(
    &mut self,
    query: &str,
    query_embedding: &[f32],
    top_k: usize,
    snippet_chars: usize,
    scope: Option<&str>,
    acl_context: Option<&AclContext>,
    acl_enforcement_mode: AclEnforcementMode,
) -> Result<SearchResponse>
```

**Sources:** [src/memvid/search/api.rs:271-470]()

### Adaptive Retrieval

Adaptive search dynamically determines result set size based on relevancy score distribution:

```rust
pub fn search_adaptive(
    &mut self,
    query: &str,
    query_embedding: &[f32],
    config: AdaptiveConfig,
    snippet_chars: usize,
    scope: Option<&str>,
) -> Result<AdaptiveResult<SearchHit>>
```

**AdaptiveConfig:**

| Field | Default | Purpose |
|-------|---------|---------|
| `enabled` | `true` | Enable adaptive cutoff |
| `max_results` | `100` | Over-retrieve this many candidates |
| `cutoff_strategy` | `RelativeThreshold` | Which strategy to use |
| `relative_threshold` | `0.6` | Score must be ≥ 60% of top score |
| `absolute_threshold` | `0.5` | Score must be ≥ 0.5 |
| `gradient_threshold` | `0.15` | Drop gradient ≥ 15% triggers cutoff |

**Cutoff Strategies:**

- **RelativeThreshold**: Keep results with `score >= top_score * relative_threshold`
- **AbsoluteThreshold**: Keep results with `score >= absolute_threshold`
- **GradientDrop**: Stop when `(prev_score - cur_score) / prev_score >= gradient_threshold`

**AdaptiveResult:**

```rust
pub struct AdaptiveResult<T> {
    pub results: Vec<T>,
    pub stats: AdaptiveStats,
}

pub struct AdaptiveStats {
    pub total_considered: usize,  // Candidates examined
    pub returned: usize,          // Results after cutoff
    pub cutoff_index: usize,      // Where cutoff happened
    pub cutoff_score: Option<f32>,
    pub top_score: Option<f32>,
    pub cutoff_ratio: Option<f32>,
    pub triggered_by: String,     // Which strategy triggered
}
```

**Sources:** [src/memvid/search/api.rs:492-617](), [src/types/adaptive.rs]()

---

## Timeline and Frame Access

### Timeline Queries

The `timeline()` method provides chronological traversal of frames:

```rust
pub fn timeline(&mut self, query: TimelineQuery) -> Result<Vec<TimelineEntry>>
```

**TimelineQuery:**

| Field | Type | Purpose |
|-------|------|---------|
| `limit` | `Option<NonZeroU64>` | Maximum entries to return |
| `since` | `Option<u64>` | Start timestamp (UNIX seconds) |
| `until` | `Option<u64>` | End timestamp (UNIX seconds) |
| `reverse` | `bool` | Reverse chronological order (newest first) |
| `temporal` | `Option<TemporalFilter>` | Filter by temporal mentions (temporal_track feature) |

**TimelineEntry:**

| Field | Type | Purpose |
|-------|------|---------|
| `frame_id` | `FrameId` | Frame identifier |
| `timestamp` | `u64` | Frame creation timestamp |
| `uri` | `Option<String>` | Frame URI |
| `preview` | `String` | Truncated text preview (120 chars) |

**Example:**

```rust
use std::num::NonZeroU64;

// Get last 10 frames in reverse chronological order
let query = TimelineQuery {
    limit: NonZeroU64::new(10),
    reverse: true,
    ..Default::default()
};
let entries = mem.timeline(query)?;
```

**Sources:** [src/memvid/timeline.rs](), [src/types/timeline.rs]()

### Direct Frame Access

**`frame_by_id()`** — Load frame metadata by ID:

```rust
pub fn frame_by_id(&self, frame_id: FrameId) -> Result<Frame>
```

Returns a reference to the frame descriptor in `toc.frames`. Does not load payload bytes.

**`frame_by_uri()`** — Load frame metadata by URI:

```rust
pub fn frame_by_uri(&self, uri: &str) -> Result<Frame>
```

Returns the most recent active frame associated with the given URI.

**`find_frame_by_hash()`** — Find an active frame by its content BLAKE3 hash:

```rust
pub fn find_frame_by_hash(&self, hash: &[u8; 32]) -> Option<&Frame>
```

Used for deduplication.

**`blob_reader()`** — Get a streaming reader for frame content:

```rust
pub fn blob_reader(&mut self, frame_id: FrameId) -> Result<BlobReader>
```

Returns a `BlobReader` which implements `std::io::Read` and `std::io::Seek` for efficient access to the raw frame bytes.

**Sources:** [src/memvid/frame.rs:164-172](), [src/memvid/frame.rs:174-199](), [src/memvid/frame.rs:208-213](), [src/memvid/frame.rs:216-219]()

---

## Index Management

### Enabling Indexes

Indexes must be explicitly enabled (or are auto-enabled at creation if compiled with the feature):

**`enable_lex()`** — Enable full-text search:

```rust
pub fn enable_lex(&mut self) -> Result<()>
```

- Creates empty `LexIndexManifest` if not present
- Initializes `TantivyEngine` (lex feature)
- Sets `toc.segment_catalog.lex_enabled = true`

**`enable_vec()`** — Enable vector search:

```rust
pub fn enable_vec(&mut self) -> Result<()>
```

- Creates empty `VecIndexManifest` if not present
- Sets `vec_enabled = true`

**`enable_clip()`** — Enable CLIP visual search:

```rust
pub fn enable_clip(&mut self) -> Result<()>
```

- Creates empty `ClipIndexManifest` if not present (512-dim, MobileCLIP-S2)
- Sets `clip_enabled = true`

**Sources:** [src/memvid/search/api.rs:19-61](), [src/memvid/search/api.rs:77-105](), [src/memvid/search/api.rs:172-194]()

### Model Binding

To prevent accidental model mixing (e.g., querying a BGE-small index with OpenAI embeddings):

**`set_vec_model()`** — Bind index to specific model:

```rust
pub fn set_vec_model(&mut self, model: &str) -> Result<()>
```

Once bound, future attempts to use a different model name return `MemvidError::ModelMismatch`. The binding is persisted in `VecIndexManifest.model`.

**Example:**

```rust
mem.enable_vec()?;
mem.set_vec_model("bge-small-en-v1.5")?;  // Bind to BGE-small

// Later, attempting to use a different model will fail:
// mem.set_vec_model("openai-3-small")?;  // ERROR: ModelMismatch
```

**Sources:** [src/memvid/search/api.rs:112-129]()

### Vector Compression

**`set_vector_compression()`** — Configure vector compression mode:

```rust
pub fn set_vector_compression(&mut self, compression: VectorCompression)
```

```rust
pub enum VectorCompression {
    None,
    ProductQuantization { num_subvectors: usize, bits_per_subvector: usize },
}
```

Must be called before ingesting embeddings. Product Quantization (PQ) reduces index size by ~16x at the cost of slight recall degradation.

**Sources:** [src/memvid/lifecycle.rs:278-288](), [src/types/index.rs (VectorCompression)]()

---

## Statistics and Inspection

### Memory Statistics

**`stats()`** — Get memory statistics:

```rust
pub fn stats(&self) -> Result<Stats>
```

```rust
pub struct Stats {
    pub frame_count: usize,
    pub has_lex_index: bool,
    pub has_vec_index: bool,
    pub has_clip_index: bool,
    pub has_time_index: bool,
    pub has_temporal_track: bool,
    pub has_memories_track: bool,
    pub has_logic_mesh: bool,
    pub has_sketch_track: bool,
    pub generation: u64,
    pub wal_pending_bytes: u64,
    pub wal_sequence: u64,
}
```

**Sources:** [src/memvid/stats.rs](), [src/types/stats.rs]()

### Verification and Repair

**`verify()`** — Verify file integrity (static method):

```rust
pub fn verify(path: impl AsRef<Path>, deep: bool) -> Result<VerificationReport>
```

```rust
pub struct VerificationReport {
    pub overall_status: VerificationStatus,
    pub checks: Vec<VerificationCheck>,
    pub generation: Option<u64>,
    pub frame_count: Option<usize>,
}

pub enum VerificationStatus {
    Clean,
    WarningsOnly,
    Errors,
}
```

**`doctor()`** — Diagnose and repair corruption (static method):

```rust
pub fn doctor(path: impl AsRef<Path>, options: DoctorOptions) -> Result<DoctorReport>
```

```rust
pub struct DoctorOptions {
    pub dry_run: bool,
    pub aggressive_healing: bool,
    pub skip_verification: bool,
}
```

The doctor performs 6-phase recovery: header healing, WAL replay, vacuum, index rebuild, finalization, and verification.

**Sources:** [src/memvid/verify.rs](), [src/memvid/doctor.rs]()

---

## Advanced Features

### Parallel Ingestion

The `parallel_segments` feature enables high-throughput ingestion via worker pools:

**`put_parallel()`** — Ingest files in parallel:

```rust
pub fn put_parallel<P>(&mut self, sources: &[P], opts: BuildOpts) -> Result<()>
where P: AsRef<Path>
```

**`put_parallel_inputs()`** — Ingest with pre-loaded payloads:

```rust
pub fn put_parallel_inputs(
    &mut self,
    inputs: &[ParallelInput],
    opts: BuildOpts,
) -> Result<Vec<u64>>
```

```rust
pub struct ParallelInput {
    pub payload: ParallelPayload,
    pub options: PutOptions,
    pub embedding: Option<Vec<f32>>,
    pub chunk_embeddings: Option<Vec<Vec<f32>>>,
}

pub enum ParallelPayload {
    Path(PathBuf),
    Bytes(Vec<u8>),
}
```

**BuildOpts:**

| Field | Default | Purpose |
|-------|---------|---------|
| `segment_tokens` | `2048` | Tokens per segment |
| `segment_pages` | `4` | Pages per segment (for PDFs) |
| `threads` | `num_cpus - 1` | Worker thread count |
| `zstd_level` | `3` | Compression level (1-9) |
| `memory_cap_bytes` | `4 GiB` | Memory limit for workers |
| `queue_depth` | `64` | Pending work items |
| `vec_compression` | `None` | Vector compression mode |

The parallel builder decouples WAL enqueuing from index building, using a worker pool to construct segment artifacts in parallel. Segments are then appended to the file and registered in the TOC.

**Sources:** [src/memvid/builder.rs:108-183](), [src/types/frame.rs (ParallelInput)]()

### Encryption

The `encryption` feature enables password-based `.mv2e` capsules:

**`encrypt_to()`** — Encrypt a memory file:

```rust
pub fn encrypt_to(
    source: impl AsRef<Path>,
    destination: impl AsRef<Path>,
    password: &str,
) -> Result<()>
```

**`decrypt_to()`** — Decrypt a `.mv2e` capsule:

```rust
pub fn decrypt_to(
    source: impl AsRef<Path>,
    destination: impl AsRef<Path>,
    password: &str,
) -> Result<()>
```

Uses AES-256-GCM with Argon2id key derivation. The encrypted file has a separate header format and cannot be opened directly with `Memvid::open()`.

**Sources:** [src/encryption/mod.rs]()

### Replay and Time-Travel

The `replay` feature enables session recording for debugging agent behavior:

**`start_session()`** — Begin recording a replay session:

```rust
pub fn start_session(&mut self, session_id: String, config: ReplayConfig) -> Result<()>
```

**`checkpoint()`** — Record a state snapshot:

```rust
pub fn checkpoint(&mut self, label: String, state: serde_json::Value) -> Result<()>
```

**`end_session()`** — Finalize and persist session:

```rust
pub fn end_session(&mut self) -> Result<ReplaySession>
```

Replay sessions capture all search actions, model responses, and state transitions. They can be replayed later for debugging or A/B testing.

**Sources:** [src/memvid/replay.rs](), [src/replay/mod.rs]()

---

## Error Handling

All Memvid operations return `Result<T, MemvidError>`:

```rust
pub type Result<T> = std::result::Result<T, MemvidError>;

pub enum MemvidError {
    Io(std::io::Error),
    LockFailed { path: PathBuf, reason: String },
    InvalidHeader { reason: String },
    InvalidToc { reason: String },
    CheckpointFailed { reason: String },
    LexNotEnabled,
    VecNotEnabled,
    ClipNotEnabled,
    VecDimensionMismatch { expected: u32, actual: usize },
    ModelMismatch { expected: String, actual: String },
    InvalidQuery { reason: String },
    InvalidFrame { frame_id: u64, reason: &'static str },
    EncryptedFile { path: PathBuf, hint: String },
    ExtractionFailed { reason: Cow<'static, str> },
    // ... and more
}
```

**Sources:** [src/error.rs]()

---

## Usage Examples

### Basic Create-Put-Search-Timeline

```rust
use memvid_core::{Memvid, PutOptions, SearchRequest};

fn main() -> memvid_core::Result<()> {
    let mut mem = Memvid::create("knowledge.mv2")?;
    
    let opts = PutOptions::builder()
        .title("Meeting Notes")
        .uri("mv2://meetings/2024-01-15")
        .tag("project", "alpha")
        .build();
    mem.put_bytes_with_options(b"Q4 planning discussion...", opts)?;
    mem.commit()?;
    
    let response = mem.search(SearchRequest {
        query: "planning".into(),
        top_k: 10,
        ..Default::default()
    })?;
    
    for hit in response.hits {
        println!("{}: {}", hit.title.unwrap_or_default(), hit.text);
    }
    
    Ok(())
}
```

**Sources:** [tests/mutation.rs:24-38]()

### Batch Ingestion with Index Finalization

```rust
use memvid_core::{Memvid, PutManyOpts};

fn main() -> memvid_core::Result<()> {
    let mut mem = Memvid::create("corpus.mv2")?;
    mem.enable_lex()?;
    mem.enable_vec()?;
    
    let opts = PutManyOpts {
        skip_sync: true,
        disable_auto_checkpoint: true,
        compression_level: 1,
        wal_pre_size_bytes: 64 * 1024 * 1024,
    };
    mem.begin_batch(opts)?;
    
    for doc in load_documents()? {
        mem.put_bytes(doc.content())?;
    }
    
    mem.end_batch()?;
    mem.commit_skip_indexes()?;  // Fast commit without rebuilding
    mem.finalize_indexes()?;      // Single-pass index rebuild
    
    Ok(())
}
```

**Sources:** [src/memvid/mutation.rs:757-831]()

### Vector Search with Embeddings

```rust
use memvid_core::{Memvid, text_embed::{LocalTextEmbedder, TextEmbedConfig}};

fn main() -> memvid_core::Result<()> {
    let mut mem = Memvid::create("vectors.mv2")?;
    mem.enable_vec()?;
    mem.set_vec_model("bge-small-en-v1.5")?;
    
    let config = TextEmbedConfig::default();
    let embedder = LocalTextEmbedder::new(config)?;
    
    // Ingest with embeddings
    for doc in documents {
        let embedding = embedder.embed_text(&doc.text)?;
        mem.put_with_embedding(doc.bytes(), embedding)?;
    }
    mem.commit()?;
    
    // Search with query embedding
    let query_embedding = embedder.embed_text("search query")?;
    let hits = mem.search_vec(&query_embedding, 10)?;
    
    Ok(())
}
```

**Sources:** [src/text_embed/mod.rs]()

---

## API Reference Summary

**Lifecycle:**
- `Memvid::create()`, `Memvid::open()`, `Memvid::open_read_only()`
- `enable_lex()`, `enable_vec()`, `enable_clip()`
- `set_vec_model()`, `set_vector_compression()`

**Ingestion:**
- `put_bytes()`, `put_bytes_with_options()`
- `put_with_embedding()`, `put_with_chunk_embeddings()`
- `begin_batch()`, `end_batch()`, `commit()`, `commit_skip_indexes()`, `finalize_indexes()`
- `put_parallel()`, `put_parallel_inputs()`

**Search:**
- `search()` (unified), `search_lex()`, `search_vec()`, `search_clip()`
- `vec_search_with_embedding()`, `search_adaptive()`

**Query:**
- `timeline()`, `frame_by_id()`, `frame_by_uri()`, `find_frame_by_hash()`, `blob_reader()`

**Inspection:**
- `stats()`, `verify()`, `doctor()`

**Advanced:**
- `start_session()`, `checkpoint()`, `end_session()` (replay)
- `encrypt_to()`, `decrypt_to()` (encryption)

**Sources:** [src/lib.rs:174-326](), [src/memvid/lifecycle.rs](), [src/memvid/mutation.rs](), [src/memvid/search/]()

---

# Page: Node.js SDK

# Node.js SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Cargo.lock](Cargo.lock)
- [README.md](README.md)
- [docs/i18n/README.nl.md](docs/i18n/README.nl.md)

</details>



## Purpose and Scope

This document covers the `@memvid/sdk` Node.js package, which provides a JavaScript/TypeScript interface for interacting with Memvid memory files. The SDK wraps the Rust core implementation and exposes an async API suitable for Node.js applications.

For command-line usage, see [Command Line Interface](#4.1). For the underlying Rust implementation details, see [Rust API](#4.2). For Python applications, see [Python SDK](#4.4). For installation instructions across all platforms, see [Installation](#2.1).

**Sources:** [README.md:102-111]()

---

## Package Overview

The Node.js SDK is distributed as `@memvid/sdk` on npm and provides native bindings to the Rust `memvid-core` library. This architecture enables high-performance memory operations while maintaining a familiar JavaScript/TypeScript interface.

### Package Architecture

```mermaid
graph TB
    subgraph "Node.js Application Layer"
        App["Application Code<br/>(TypeScript/JavaScript)"]
        TS["TypeScript Definitions<br/>@memvid/sdk types"]
    end
    
    subgraph "@memvid/sdk Package"
        API["JavaScript API Wrapper<br/>Memvid class"]
        Types["Type Definitions<br/>PutOptions, SearchRequest, etc."]
        Native["Native Binding Layer<br/>Node-API/N-API"]
    end
    
    subgraph "Rust Core (Native)"
        Core["memvid-core<br/>Rust Implementation"]
        Features["Feature Flags<br/>lex, vec, pdf_extract"]
        MV2["File I/O<br/>.mv2 format"]
    end
    
    App --> API
    App --> Types
    TS --> Types
    API --> Native
    Types --> Native
    Native --> Core
    Core --> Features
    Core --> MV2
```

**Architecture Notes:**
- The SDK maintains the same conceptual API as the Rust core
- Native bindings handle serialization between JavaScript and Rust types
- All file operations are performed by the Rust core for consistency
- TypeScript definitions provide compile-time type safety

**Sources:** [README.md:102-111]()

---

## Installation

Install the SDK via npm:

```bash
npm install @memvid/sdk
```

Or with yarn:

```bash
yarn add @memvid/sdk
```

For TypeScript projects, type definitions are included in the package.

**Requirements:**
- Node.js 16.0.0 or higher
- Supported platforms: Linux (x64, arm64), macOS (x64, arm64), Windows (x64)

**Sources:** [README.md:125]()

---

## Core Classes and Interfaces

### Memvid Class

The `Memvid` class is the primary interface for interacting with memory files. It mirrors the Rust API structure.

```mermaid
graph LR
    subgraph "Memvid Class Methods"
        Create["Memvid.create(path)<br/>Static factory"]
        Open["Memvid.open(path)<br/>Static factory"]
        Put["memvid.putBytes(data, opts)<br/>Add content"]
        Search["memvid.search(request)<br/>Query memory"]
        Commit["memvid.commit()<br/>Persist changes"]
        Stats["memvid.stats()<br/>Get metrics"]
        Close["memvid.close()<br/>Release resources"]
    end
    
    subgraph "Data Flow"
        File[".mv2 File"]
        WAL["Write-Ahead Log"]
        Indexes["Search Indexes"]
    end
    
    Create --> File
    Open --> File
    Put --> WAL
    Commit --> File
    Commit --> Indexes
    Search --> Indexes
    Stats --> File
```

**Sources:** [README.md:125-127]()

---

## Data Types and Options

### PutOptions Interface

The `PutOptions` interface configures how content is stored in memory:

| Property | Type | Description |
|----------|------|-------------|
| `title` | `string?` | Human-readable title for the content |
| `uri` | `string?` | Unique resource identifier (e.g., `mv2://docs/readme`) |
| `tags` | `Record<string, string>?` | Key-value metadata tags |
| `timestamp` | `Date?` | Custom timestamp (defaults to current time) |
| `source` | `string?` | Origin identifier for the content |
| `compress` | `boolean?` | Enable frame compression (default: true) |

### SearchRequest Interface

The `SearchRequest` interface defines query parameters:

| Property | Type | Description |
|----------|------|-------------|
| `query` | `string` | Search query text |
| `topK` | `number?` | Maximum results to return (default: 10) |
| `snippetChars` | `number?` | Snippet length in characters (default: 200) |
| `filters` | `Record<string, string>?` | Tag-based filters |
| `beforeTimestamp` | `Date?` | Temporal filter (results before this time) |
| `afterTimestamp` | `Date?` | Temporal filter (results after this time) |

### SearchResponse Interface

The `SearchResponse` interface contains query results:

| Property | Type | Description |
|----------|------|-------------|
| `hits` | `SearchHit[]` | Array of matching results |
| `totalHits` | `number` | Total number of matches found |
| `executionTimeMs` | `number` | Query execution time in milliseconds |

### SearchHit Interface

Individual search results:

| Property | Type | Description |
|----------|------|-------------|
| `text` | `string` | Content snippet |
| `title` | `string?` | Document title if available |
| `uri` | `string?` | Resource URI if available |
| `score` | `number` | Relevance score (BM25 or cosine similarity) |
| `timestamp` | `Date` | When the content was added |
| `tags` | `Record<string, string>` | Associated metadata tags |

**Sources:** [README.md:125-127]()

---

## Basic Usage Patterns

### Creating and Opening Memory Files

```typescript
import { Memvid } from '@memvid/sdk';

// Create a new memory file
const memory = await Memvid.create('./knowledge.mv2');

// Open an existing memory file
const existing = await Memvid.open('./knowledge.mv2');

// Always close when done
await memory.close();
```

### Adding Content

```typescript
import { Memvid, PutOptions } from '@memvid/sdk';

const memory = await Memvid.create('./notes.mv2');

// Add content with metadata
const opts: PutOptions = {
  title: 'Meeting Notes',
  uri: 'mv2://meetings/2024-01-15',
  tags: {
    project: 'alpha',
    department: 'engineering'
  },
  timestamp: new Date('2024-01-15T10:00:00Z')
};

await memory.putBytes(
  Buffer.from('Q4 planning discussion...'),
  opts
);

// Commit to persist changes
await memory.commit();

await memory.close();
```

### Searching Memory

```typescript
import { Memvid, SearchRequest } from '@memvid/sdk';

const memory = await Memvid.open('./notes.mv2');

const request: SearchRequest = {
  query: 'planning discussion',
  topK: 10,
  snippetChars: 200,
  filters: {
    project: 'alpha'
  }
};

const response = await memory.search(request);

for (const hit of response.hits) {
  console.log(`[${hit.score.toFixed(2)}] ${hit.title || 'Untitled'}`);
  console.log(`  ${hit.text}`);
  console.log(`  Tags: ${JSON.stringify(hit.tags)}`);
  console.log();
}

console.log(`Found ${response.totalHits} results in ${response.executionTimeMs}ms`);

await memory.close();
```

**Sources:** [README.md:125-127]()

---

## Method Flow Diagram

```mermaid
sequenceDiagram
    participant App as "Application"
    participant SDK as "@memvid/sdk"
    participant Native as "Native Binding"
    participant Core as "memvid-core (Rust)"
    participant File as ".mv2 File"

    App->>SDK: Memvid.create(path)
    SDK->>Native: create_memory(path)
    Native->>Core: Memvid::create(path)
    Core->>File: Initialize .mv2 structure
    Core-->>Native: Memvid instance
    Native-->>SDK: Handle
    SDK-->>App: Memvid object

    App->>SDK: memvid.putBytes(data, opts)
    SDK->>Native: put_bytes(handle, data, opts)
    Native->>Core: put_bytes_with_options()
    Core->>File: Write to WAL
    Core-->>Native: Frame ID
    Native-->>SDK: Success
    SDK-->>App: Promise<void>

    App->>SDK: memvid.commit()
    SDK->>Native: commit(handle)
    Native->>Core: commit()
    Core->>File: Flush WAL to segments
    Core->>File: Update indexes
    Core-->>Native: Success
    Native-->>SDK: Success
    SDK-->>App: Promise<void>

    App->>SDK: memvid.search(request)
    SDK->>Native: search(handle, request)
    Native->>Core: search(SearchRequest)
    Core->>File: Query indexes
    Core-->>Native: SearchResponse
    Native-->>SDK: Response data
    SDK-->>App: Promise<SearchResponse>

    App->>SDK: memvid.close()
    SDK->>Native: close(handle)
    Native->>Core: Drop Memvid
    Core->>File: Release file handle
    Native-->>SDK: Success
    SDK-->>App: Promise<void>
```

**Sources:** [README.md:125-127]()

---

## Error Handling

The SDK uses async/await patterns with Promise-based error handling. Errors thrown by the Rust core are converted to JavaScript `Error` objects with descriptive messages.

### Common Error Scenarios

| Error Type | Cause | Example |
|------------|-------|---------|
| `FileNotFoundError` | Opening non-existent file | File path does not exist |
| `CorruptedFileError` | Invalid .mv2 format | Magic number mismatch |
| `PermissionError` | Insufficient file permissions | Cannot write to directory |
| `FeatureNotEnabledError` | Using disabled feature | Vec search without `vec` feature |
| `InvalidOptionsError` | Malformed options | Invalid URI format |

### Error Handling Pattern

```typescript
import { Memvid } from '@memvid/sdk';

async function safeMemoryOperation() {
  let memory: Memvid | null = null;
  
  try {
    memory = await Memvid.open('./data.mv2');
    
    await memory.putBytes(
      Buffer.from('content'),
      { title: 'Document' }
    );
    
    await memory.commit();
    
  } catch (error) {
    if (error instanceof Error) {
      console.error(`Memory operation failed: ${error.message}`);
      // Handle specific error types
      if (error.message.includes('not found')) {
        // File doesn't exist, create it
        memory = await Memvid.create('./data.mv2');
      }
    }
  } finally {
    // Always close to release resources
    if (memory) {
      await memory.close();
    }
  }
}
```

**Sources:** [README.md:125-127]()

---

## TypeScript Support

The SDK includes full TypeScript definitions for type-safe development.

### Type Inference Example

```typescript
import { Memvid, SearchResponse, SearchHit } from '@memvid/sdk';

async function typedSearch(path: string, query: string): Promise<SearchHit[]> {
  const memory = await Memvid.open(path);
  
  // TypeScript infers response type
  const response = await memory.search({
    query,
    topK: 5,
    snippetChars: 150
  });
  
  // response is typed as SearchResponse
  const hits: SearchHit[] = response.hits;
  
  await memory.close();
  
  return hits;
}
```

### Builder Pattern for Options

```typescript
// Type-safe option building
const putOptions = {
  title: 'Report',
  uri: 'mv2://reports/q4',
  tags: {
    year: '2024',
    quarter: 'Q4',
    department: 'sales'
  },
  timestamp: new Date(),
  compress: true
} satisfies PutOptions;
```

**Sources:** [README.md:125-127]()

---

## Advanced Usage

### Batch Operations

```typescript
async function batchIngest(memory: Memvid, documents: Array<{text: string, metadata: any}>) {
  for (const doc of documents) {
    await memory.putBytes(
      Buffer.from(doc.text),
      {
        title: doc.metadata.title,
        uri: doc.metadata.uri,
        tags: doc.metadata.tags
      }
    );
  }
  
  // Single commit for all documents
  await memory.commit();
}
```

### Temporal Queries

```typescript
async function recentMemories(memory: Memvid, days: number) {
  const cutoff = new Date();
  cutoff.setDate(cutoff.getDate() - days);
  
  return await memory.search({
    query: '*',
    afterTimestamp: cutoff,
    topK: 50
  });
}
```

### Tag-Based Filtering

```typescript
async function searchByProject(memory: Memvid, projectName: string, query: string) {
  return await memory.search({
    query,
    filters: {
      project: projectName
    },
    topK: 20
  });
}
```

**Sources:** [README.md:125-127]()

---

## Integration Patterns

### Express.js API Server

```typescript
import express from 'express';
import { Memvid } from '@memvid/sdk';

const app = express();
const memory = await Memvid.open('./server-memory.mv2');

app.post('/api/memory', async (req, res) => {
  try {
    await memory.putBytes(
      Buffer.from(req.body.content),
      {
        title: req.body.title,
        tags: req.body.tags
      }
    );
    await memory.commit();
    res.json({ success: true });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

app.get('/api/search', async (req, res) => {
  try {
    const response = await memory.search({
      query: req.query.q as string,
      topK: 10
    });
    res.json(response);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

// Cleanup on shutdown
process.on('SIGTERM', async () => {
  await memory.close();
  process.exit(0);
});
```

### LangChain Integration

```typescript
import { Memvid } from '@memvid/sdk';
import { ChatOpenAI } from 'langchain/chat_models/openai';

class MemvidRetriever {
  constructor(private memory: Memvid) {}
  
  async retrieve(query: string): Promise<string[]> {
    const response = await this.memory.search({
      query,
      topK: 5,
      snippetChars: 300
    });
    
    return response.hits.map(hit => hit.text);
  }
}

async function ragWithMemvid(userQuery: string) {
  const memory = await Memvid.open('./knowledge.mv2');
  const retriever = new MemvidRetriever(memory);
  const model = new ChatOpenAI();
  
  // Retrieve relevant context
  const context = await retriever.retrieve(userQuery);
  
  // Generate response with context
  const prompt = `Context:\n${context.join('\n\n')}\n\nQuestion: ${userQuery}`;
  const response = await model.call(prompt);
  
  await memory.close();
  return response;
}
```

**Sources:** [README.md:86-99]()

---

## Memory Statistics

### Stats Interface

```typescript
interface MemvidStats {
  totalFrames: number;
  totalBytes: number;
  commitCount: number;
  indexSizeBytes: number;
  lastCommitTimestamp?: Date;
  fileVersion: string;
}
```

### Usage Example

```typescript
async function printStats(memory: Memvid) {
  const stats = await memory.stats();
  
  console.log('Memory Statistics:');
  console.log(`  Frames: ${stats.totalFrames}`);
  console.log(`  Size: ${(stats.totalBytes / 1024 / 1024).toFixed(2)} MB`);
  console.log(`  Commits: ${stats.commitCount}`);
  console.log(`  Index Size: ${(stats.indexSizeBytes / 1024).toFixed(2)} KB`);
  console.log(`  Version: ${stats.fileVersion}`);
  
  if (stats.lastCommitTimestamp) {
    console.log(`  Last Commit: ${stats.lastCommitTimestamp.toISOString()}`);
  }
}
```

**Sources:** [README.md:125-127]()

---

## Performance Considerations

### Resource Management

- Always call `close()` to release file handles and native memory
- Use try-finally blocks to ensure cleanup
- Consider connection pooling for high-concurrency scenarios

### Batching Writes

- Group multiple `putBytes()` calls before calling `commit()`
- Each commit incurs disk I/O overhead
- Batch sizes of 10-1000 frames provide good throughput

### Query Optimization

- Use `filters` to narrow search scope before full-text ranking
- Adjust `topK` based on actual needs (smaller = faster)
- Reduce `snippetChars` when full content isn't required

### Memory Usage

- Each `Memvid` instance maintains in-memory buffers
- WAL size grows until `commit()` is called
- Search indexes are memory-mapped for efficiency

**Sources:** [README.md:54-62]()

---

## Feature Availability

The Node.js SDK's capabilities depend on which features were enabled when the native module was compiled:

| Feature | Capability | Default |
|---------|------------|---------|
| `lex` | Full-text search with BM25 ranking | ✓ Enabled |
| `vec` | Vector similarity search | ✗ Disabled |
| `pdf_extract` | Pure Rust PDF text extraction | ✓ Enabled |
| `clip` | CLIP visual embeddings for image search | ✗ Disabled |
| `whisper` | Audio transcription with Whisper | ✗ Disabled |
| `api_embed` | Cloud API embeddings (OpenAI) | ✗ Disabled |
| `temporal_track` | Natural language date parsing ("last Tuesday") | ✗ Disabled |
| `parallel_segments` | Multi-threaded ingestion | ✗ Disabled |
| `encryption` | Password-based encryption | ✗ Disabled |

Check feature availability:

```typescript
const features = await memory.availableFeatures();
console.log('Enabled features:', features);
```

**Sources:** [README.md:144-155]()

---

## Related Resources

- **CLI Tool**: For command-line usage, see [Command Line Interface](#4.1)
- **Rust Core**: For implementation details, see [Rust API](#4.2)
- **Python Alternative**: For Python applications, see [Python SDK](#4.4)
- **Installation**: For setup instructions, see [Installation](#2.1)
- **Quick Start**: For getting started guide, see [Quick Start Tutorial](#2.2)
- **File Format**: For .mv2 specification, see [The .mv2 File Format](#3.2)

**Sources:** [README.md:1-323]()

---

# Page: Python SDK

# Python SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Cargo.lock](Cargo.lock)
- [README.md](README.md)
- [docs/i18n/README.nl.md](docs/i18n/README.nl.md)

</details>



## Purpose and Scope

This page documents the **memvid-sdk** Python package, which provides a Python interface to the Memvid core library. The Python SDK enables Python applications to create, manage, and query `.mv2` memory capsules without managing external databases or infrastructure.

For CLI usage, see [Command Line Interface](#4.1). For direct Rust API usage, see [Rust API](#4.2). For Node.js integration, see [Node.js SDK](#4.3). For core concepts about the `.mv2` format and Smart Frames, see [The .mv2 File Format](#3.2) and [Smart Frames and Memory Model](#3.1).

Sources: [README.md:1-323]()

---

## Overview

The Python SDK wraps the Rust `memvid-core` library, providing Pythonic access to all core functionality:

- Creating and opening `.mv2` memory capsules
- Storing content with metadata, tags, and timestamps
- Full-text search using BM25 ranking
- Vector similarity search with HNSW indexing
- Multi-modal content extraction (PDF, images via CLIP, audio via Whisper)
- Timeline queries and memory state inspection
- Crash-safe commits with write-ahead logging

The SDK is distributed via PyPI and can be installed using `pip`.

Sources: [README.md:102-112]()

---

## Architecture

### Python SDK System Diagram

```mermaid
graph TB
    subgraph "Python Application Space"
        App["Python Application"]
        MemvidClass["Memvid class<br/>(Python wrapper)"]
        PutOpts["PutOptions class<br/>(metadata builder)"]
        SearchReq["SearchRequest class<br/>(query configuration)"]
    end
    
    subgraph "FFI Boundary"
        PyO3["PyO3 Bindings<br/>(Rust-Python bridge)"]
    end
    
    subgraph "Rust Core (memvid-core)"
        MemvidRust["Memvid struct"]
        Lex["Lex Index<br/>(Tantivy BM25)"]
        Vec["Vec Index<br/>(HNSW)"]
        WAL["Write-Ahead Log"]
        Frames["Smart Frames"]
    end
    
    subgraph "Storage"
        MV2File[".mv2 file<br/>(single-file storage)"]
    end
    
    App --> MemvidClass
    App --> PutOpts
    App --> SearchReq
    
    MemvidClass --> PyO3
    PutOpts --> PyO3
    SearchReq --> PyO3
    
    PyO3 --> MemvidRust
    
    MemvidRust --> Lex
    MemvidRust --> Vec
    MemvidRust --> WAL
    MemvidRust --> Frames
    
    Frames --> MV2File
    Lex --> MV2File
    Vec --> MV2File
    WAL --> MV2File
```

The Python SDK uses PyO3 (or similar FFI mechanism) to bridge Python calls to the Rust core implementation. All memory operations (create, put, search, commit) are handled by the underlying Rust `Memvid` struct, with the Python wrapper providing idiomatic Python interfaces and type conversions.

Sources: [README.md:37-62](), [README.md:152-182]()

---

## Installation

### Requirements

| Requirement | Version | Notes |
|-------------|---------|-------|
| Python | 3.8+ | Recommended: 3.9 or later |
| pip | Latest | For package installation |
| Operating System | Linux, macOS, Windows | Pre-built wheels available |

### Installing from PyPI

```bash
pip install memvid-sdk
```

The package includes pre-compiled binary wheels for common platforms (Linux x86_64, macOS Intel/ARM, Windows x64), eliminating the need for a Rust compiler during installation.

### Installing from Source

For development or platforms without pre-built wheels:

```bash
git clone https://github.com/memvid/memvid.git
cd memvid/python-sdk
pip install maturin
maturin develop
```

Sources: [README.md:110-110]()

---

## Core API Reference

### Data Flow Diagram

```mermaid
graph LR
    subgraph "Ingestion Flow"
        Content["Content Bytes"]
        Options["PutOptions<br/>(title, uri, tags, embedding)"]
        Put["memvid.put_bytes_with_options()"]
        Commit["memvid.commit()"]
    end
    
    subgraph "Query Flow"
        Query["Search Query"]
        Request["SearchRequest<br/>(query, top_k, filters)"]
        Search["memvid.search()"]
        Response["SearchResponse<br/>(hits, scores, snippets)"]
    end
    
    subgraph ".mv2 Storage"
        WALLayer["WAL (uncommitted)"]
        FrameLayer["Committed Frames"]
        IndexLayer["Lex + Vec + Time Indexes"]
    end
    
    Content --> Put
    Options --> Put
    Put --> WALLayer
    WALLayer --> Commit
    Commit --> FrameLayer
    FrameLayer --> IndexLayer
    
    Query --> Search
    Request --> Search
    IndexLayer --> Search
    Search --> Response
```

Sources: [README.md:152-182]()

---

### Memvid Class

The main interface for all memory operations.

#### Constructor Methods

| Method | Description | Returns |
|--------|-------------|---------|
| `Memvid.create(path)` | Create new `.mv2` file at path | `Memvid` instance |
| `Memvid.open(path)` | Open existing `.mv2` file | `Memvid` instance |
| `Memvid.open_or_create(path)` | Open if exists, otherwise create | `Memvid` instance |

#### Core Operations

| Method | Parameters | Returns | Description |
|--------|------------|---------|-------------|
| `put_bytes(content)` | `bytes` | `str` (frame ID) | Store raw bytes with auto-generated metadata |
| `put_bytes_with_options(content, options)` | `bytes`, `PutOptions` | `str` (frame ID) | Store bytes with custom metadata |
| `put_text(text, options)` | `str`, `PutOptions` | `str` (frame ID) | Store text with UTF-8 encoding |
| `commit()` | None | `None` | Flush WAL to permanent storage |
| `search(request)` | `SearchRequest` | `SearchResponse` | Execute full-text or vector search |

#### State Inspection

| Method | Returns | Description |
|--------|---------|-------------|
| `stats()` | `Dict` | Frame count, size, index stats |
| `timeline()` | `List[Frame]` | Chronological frame history |
| `get_frame(frame_id)` | `Frame` | Retrieve frame by ID |

Sources: [README.md:152-182]()

---

### PutOptions Class

Builder for metadata when storing content.

#### Common Options

| Field | Type | Description |
|-------|------|-------------|
| `title` | `str` | Human-readable title |
| `uri` | `str` | Unique identifier (e.g., `mv2://docs/report`) |
| `tags` | `Dict[str, str]` | Key-value metadata tags |
| `timestamp` | `int` | Unix timestamp (auto-generated if omitted) |
| `embedding` | `List[float]` | Pre-computed vector (for `vec` feature) |
| `mime_type` | `str` | Content type (e.g., `application/pdf`) |

#### Example Usage Pattern

The `PutOptions` class provides a builder pattern for constructing metadata:

```python
options = PutOptions() \
    .with_title("Meeting Notes") \
    .with_uri("mv2://meetings/2024-01-15") \
    .with_tag("project", "alpha") \
    .with_tag("status", "completed")
```

Sources: [README.md:159-165]()

---

### SearchRequest Class

Configuration for search queries.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `query` | `str` | Required | Search text or natural language query |
| `top_k` | `int` | `10` | Maximum results to return |
| `snippet_chars` | `int` | `200` | Characters per result snippet |
| `score_threshold` | `float` | `0.0` | Minimum relevance score |
| `tag_filters` | `Dict[str, str]` | `{}` | Filter by metadata tags |
| `time_range` | `Tuple[int, int]` | `None` | Filter by timestamp range |
| `mode` | `str` | `"hybrid"` | Search mode: `"lex"`, `"vec"`, or `"hybrid"` |

Sources: [README.md:169-174]()

---

### SearchResponse Class

Results returned by `search()`.

| Field | Type | Description |
|-------|-------------|-------------|
| `hits` | `List[Hit]` | Matching frames with snippets |
| `total` | `int` | Total matches found |
| `query_time_ms` | `float` | Search execution time |

#### Hit Structure

| Field | Type | Description |
|-------|-------------|-------------|
| `frame_id` | `str` | Unique frame identifier |
| `score` | `float` | Relevance score (0.0-1.0) |
| `text` | `str` | Content snippet |
| `title` | `Optional[str]` | Frame title |
| `uri` | `Optional[str]` | Frame URI |
| `tags` | `Dict[str, str]` | Frame metadata tags |
| `timestamp` | `int` | Creation timestamp |

Sources: [README.md:175-178]()

---

## Feature-Specific APIs

### Feature Availability Matrix

| Feature | Cargo Flag | Python Support | Description |
|---------|-----------|----------------|-------------|
| `lex` | `lex` | ✓ Built-in | BM25 full-text search via Tantivy |
| `vec` | `vec` | ✓ Built-in | HNSW vector similarity search |
| `pdf_extract` | `pdf_extract` | ✓ Built-in | Pure Rust PDF text extraction |
| `clip` | `clip` | ✓ Optional | CLIP visual embeddings |
| `whisper` | `whisper` | ✓ Optional | Whisper audio transcription |
| `temporal_track` | `temporal_track` | ✓ Optional | Natural language date parsing |
| `encryption` | `encryption` | ✓ Optional | Password-based `.mv2e` encryption |

The Python SDK binary wheels are typically compiled with default features (`lex`, `vec`, `pdf_extract`). Optional features may require building from source with specific feature flags enabled.

Sources: [README.md:128-147]()

---

### PDF Extraction

When the `pdf_extract` feature is enabled, the SDK automatically extracts text from PDF content:

```python
with open("document.pdf", "rb") as f:
    pdf_bytes = f.read()

options = PutOptions().with_mime_type("application/pdf")
frame_id = memvid.put_bytes_with_options(pdf_bytes, options)
memvid.commit()
```

The extraction happens transparently within the Rust core, with extracted text indexed for search.

Sources: [README.md:257-263]()

---

### Vector Search

When the `vec` feature is enabled, you can store and search by embedding vectors:

#### Storing with Pre-computed Embedding

```python
embedding = [0.1, 0.2, ..., 0.768]  # 768-dimensional vector
options = PutOptions().with_embedding(embedding)
memvid.put_bytes_with_options(content, options)
```

#### Searching by Vector Similarity

```python
request = SearchRequest(
    query="",  # Empty for pure vector search
    mode="vec",
    embedding=[0.1, 0.2, ..., 0.768],
    top_k=5
)
response = memvid.search(request)
```

Sources: [README.md:128-147]()

---

### CLIP Visual Search

When the `clip` feature is enabled, the SDK can generate embeddings for images:

```python
with open("photo.jpg", "rb") as f:
    image_bytes = f.read()

options = PutOptions().with_mime_type("image/jpeg")
memvid.put_bytes_with_options(image_bytes, options)

# Search by text description
request = SearchRequest(
    query="sunset over mountains",
    mode="vec",
    top_k=3
)
```

CLIP embeddings are computed automatically for image content and stored in the vector index.

Sources: [README.md:265-271]()

---

### Whisper Transcription

When the `whisper` feature is enabled, audio files are automatically transcribed:

```python
with open("recording.mp3", "rb") as f:
    audio_bytes = f.read()

options = PutOptions().with_mime_type("audio/mpeg")
frame_id = memvid.put_bytes_with_options(audio_bytes, options)
memvid.commit()

# Search transcribed content
request = SearchRequest(query="budget discussion")
response = memvid.search(request)
```

Sources: [README.md:273-279]()

---

## Integration Patterns

### Basic Workflow Pattern

```mermaid
sequenceDiagram
    participant App as "Python Application"
    participant SDK as "Memvid SDK"
    participant Core as "memvid-core (Rust)"
    participant File as ".mv2 File"
    
    App->>SDK: Memvid.create("memory.mv2")
    SDK->>Core: create new Memvid instance
    Core->>File: initialize file structure
    File-->>Core: file handle
    Core-->>SDK: Memvid object
    SDK-->>App: Memvid instance
    
    loop Ingestion
        App->>SDK: put_bytes_with_options(content, opts)
        SDK->>Core: put operation
        Core->>File: write to WAL
        File-->>Core: success
        Core-->>SDK: frame_id
        SDK-->>App: frame_id
    end
    
    App->>SDK: commit()
    SDK->>Core: flush WAL
    Core->>File: commit frames + rebuild indexes
    File-->>Core: success
    Core-->>SDK: success
    SDK-->>App: None
    
    App->>SDK: search(request)
    SDK->>Core: execute query
    Core->>File: read indexes + frames
    File-->>Core: matching data
    Core-->>SDK: search response
    SDK-->>App: SearchResponse
```

Sources: [README.md:152-182]()

---

### Error Handling

The Python SDK raises exceptions for error conditions:

| Exception | Trigger | Recovery |
|-----------|---------|----------|
| `FileNotFoundError` | Opening non-existent file | Use `create()` or `open_or_create()` |
| `PermissionError` | Insufficient file permissions | Check file/directory permissions |
| `MemvidError` | Core operation failure | Inspect error message for details |
| `ValueError` | Invalid parameters | Validate input before calling SDK |
| `IOError` | Disk full or I/O failure | Free disk space, check filesystem |

Example error handling pattern:

```python
try:
    mem = Memvid.open("memory.mv2")
except FileNotFoundError:
    mem = Memvid.create("memory.mv2")
except MemvidError as e:
    print(f"Memvid error: {e}")
    raise
```

Sources: [README.md:152-182]()

---

### Context Manager Support

The SDK supports Python context managers for automatic cleanup:

```python
with Memvid.create("temp.mv2") as mem:
    mem.put_text("temporary data", PutOptions())
    mem.commit()
# File is automatically closed on exit
```

This ensures proper resource cleanup even if exceptions occur.

---

### Thread Safety

The Python SDK's thread safety depends on the underlying Rust core implementation:

- **Reads**: Multiple threads can safely read from the same `Memvid` instance
- **Writes**: Write operations (`put_*`, `commit`) should be serialized
- **Recommended**: Use a single writer thread with a queue, or use separate `Memvid` instances per thread

Sources: [README.md:284-306]()

---

## Configuration

### Environment Variables

| Variable | Purpose | Default |
|----------|---------|---------|
| `MEMVID_API_KEY` | API key for cloud features | None |
| `OPENAI_API_KEY` | OpenAI API for embeddings | None |
| `MEMVID_LOG_LEVEL` | Logging verbosity | `info` |

Set environment variables before importing the SDK:

```python
import os
os.environ["MEMVID_LOG_LEVEL"] = "debug"

from memvid import Memvid
```

---

### Capacity and Performance Tuning

The `.mv2` file format has configurable capacity limits defined at creation:

| Parameter | Default | Range | Description |
|-----------|---------|-------|-------------|
| Initial capacity | 1GB | 1MB-64GB | Pre-allocated file size |
| Growth factor | 2x | 1.5x-4x | Capacity doubling on overflow |
| WAL size | 16MB | 1MB-64MB | Write-ahead log size |

These are set at file creation time through the Rust core and cannot be changed after creation.

Sources: [README.md:284-306]()

---

## Performance Characteristics

### Operation Latency

| Operation | Typical Latency | Notes |
|-----------|-----------------|-------|
| `put_bytes` | 50-200μs | Writes to WAL only |
| `commit` | 5-50ms | Depends on WAL size |
| `search` (lex) | <5ms | BM25 index scan |
| `search` (vec) | <10ms | HNSW traversal |
| `search` (hybrid) | <15ms | Combined lex + vec |

Performance varies with file size, query complexity, and system I/O characteristics.

Sources: [README.md:77-78]()

---

### Memory Usage

The Python SDK keeps minimal memory overhead:

- **Open file**: ~10-50MB base memory
- **Per search**: Transient allocations, garbage collected
- **Large puts**: Streaming supported for files >100MB
- **Indexes**: Loaded lazily, paged from disk

Sources: [README.md:284-306]()

---

## Example Integration: RAG Pipeline

```mermaid
graph TB
    subgraph "Data Ingestion"
        Docs["Documents<br/>(PDF, Text, Images)"]
        Preprocess["Preprocessing<br/>(chunking, metadata)"]
        Embed["Embedding Generation<br/>(OpenAI, local model)"]
        Store["memvid.put_bytes_with_options()"]
    end
    
    subgraph "Query Processing"
        UserQ["User Query"]
        Retrieve["memvid.search()<br/>(hybrid mode)"]
        Rank["Reranking<br/>(optional)"]
        Context["Context Assembly"]
    end
    
    subgraph "Generation"
        LLM["LLM API<br/>(OpenAI, Anthropic)"]
        Response["Generated Response"]
    end
    
    subgraph "Storage"
        MV2[".mv2 file"]
    end
    
    Docs --> Preprocess
    Preprocess --> Embed
    Embed --> Store
    Store --> MV2
    
    UserQ --> Retrieve
    Retrieve --> MV2
    MV2 --> Retrieve
    Retrieve --> Rank
    Rank --> Context
    Context --> LLM
    LLM --> Response
```

The Python SDK integrates naturally into RAG (Retrieval-Augmented Generation) pipelines, replacing vector databases with a single `.mv2` file while maintaining fast retrieval performance.

Sources: [README.md:86-99]()

---

## Comparison with Other SDK Languages

| Feature | Python SDK | Node.js SDK | Rust API | CLI |
|---------|-----------|-------------|----------|-----|
| Language | Python 3.8+ | JavaScript/TS | Rust | Shell |
| Distribution | PyPI | npm | Crates.io | npm |
| Performance | Good (FFI overhead) | Good (FFI overhead) | Native | CLI overhead |
| Type hints | Yes (stubs) | TypeScript defs | Native | N/A |
| Async support | Yes (async/await) | Yes (Promise) | Yes (tokio) | Sync only |
| Best for | ML pipelines, data science | Web services, Node apps | Core development | Scripts, Docker |

Sources: [README.md:102-112]()

---

## Troubleshooting

### Common Issues

**Import Error: "No module named 'memvid'"**
- Solution: Install SDK with `pip install memvid-sdk`

**Runtime Error: "Unsupported platform"**
- Solution: Build from source using `maturin develop`

**Search Returns No Results**
- Check: Did you call `commit()` after putting content?
- Check: Are feature flags enabled (lex for text search, vec for vector search)?

**File Already Exists**
- Use `Memvid.open()` instead of `create()`
- Or use `Memvid.open_or_create()` for both cases

**Large File Performance Issues**
- Use streaming puts for files >100MB
- Call `commit()` periodically (every 1000-10000 frames)
- Consider splitting large capsules into multiple `.mv2` files

**Sources:** [README.md:152-182]()

---

## Related Documentation

- For CLI usage patterns, see [Command Line Interface](#4.1)
- For core Rust implementation details, see [Rust API](#4.2)
- For Node.js integration, see [Node.js SDK](#4.3)
- For `.mv2` file format internals, see [Internal File Structure](#5.1)
- For search index architecture, see [Search Indexes](#5.2)
- For Docker deployment, see [Using the Docker CLI Image](#6.1)

Sources: [README.md:1-323]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [src/memvid/mod.rs](src/memvid/mod.rs)

</details>



## Purpose and Scope

This page provides a technical overview of Memvid's internal architecture, focusing on the high-level design decisions, core components, and how they interact to create a single-file AI memory system. It covers:

- The layered architecture from Rust core to multi-language SDKs
- Key abstractions like `Memvid`, `SmartFrame`, and storage subsystems
- The feature-gated modular design
- Data flow through the write-ahead log and commit pipeline
- How the single `.mv2` file format eliminates database dependencies

For detailed information about specific subsystems, see:
- Internal file structure and segment layout: [Internal File Structure](#5.1)
- Search index implementations (Tantivy, HNSW): [Search Indexes](#5.2)
- Write-ahead log mechanics and crash recovery: [Write-Ahead Log and Crash Safety](#5.3)
- PDF, image, and audio processing pipelines: [Multi-modal Content Processing](#5.4)
- Retrieval-Augmented Generation (RAG) and the Ask system: [RAG and Ask System](#5.5)
- Encryption and security mechanisms: [Encryption and Security](#5.6)
- File corruption detection and repair: [Doctor and Repair System](#5.7)
- Text and visual embedding architectures: [Embedding Systems](#5.8)
- High-throughput parallel ingestion: [Parallel Ingestion and Builder](#5.9)
- Document readers and extraction: [Document Readers and Extraction](#5.10)

---

## High-Level System Architecture

Memvid is structured as a multi-layered system with a Rust core (`memvid-core`) that provides foundational storage, indexing, and multi-modal processing capabilities, wrapped by language-specific SDKs for accessibility.

### System Layers

```mermaid
graph TB
    subgraph "Client Interfaces"
        CLI["memvid-cli<br/>CLI Tool"]
        NodeSDK["@memvid/sdk<br/>Node.js SDK"]
        PythonSDK["memvid-sdk<br/>Python SDK"]
        RustSDK["memvid-core<br/>Rust crate"]
    end
    
    subgraph "Core Engine - memvid-core"
        Memvid["Memvid struct<br/>src/memvid/lifecycle.rs"]
        
        subgraph "Storage Layer"
            MV2Format[".mv2 file format<br/>Single-file architecture"]
            EmbeddedWal["EmbeddedWal<br/>src/io/wal.rs<br/>Crash safety"]
            Toc["Toc (Table of Contents)<br/>src/types/toc.rs<br/>Metadata & indexes"]
        end
        
        subgraph "Ingestion Pipeline"
            ReaderRegistry["ReaderRegistry<br/>src/io/reader.rs<br/>PDF, XLSX, DOCX"]
            Chunker["Chunking system<br/>src/memvid/chunks.rs"]
            ParallelBuilder["Parallel builder<br/>src/memvid/builder.rs"]
        end
        
        subgraph "Search & Retrieval"
            LexIndex["LexIndex<br/>src/lex.rs<br/>Tantivy BM25"]
            VecIndex["VecIndex<br/>src/vec.rs<br/>HNSW"]
            ClipIndex["ClipIndex<br/>src/clip.rs<br/>Visual search"]
            AskSystem["Ask system<br/>src/memvid/ask.rs<br/>RAG synthesis"]
        end
        
        subgraph "Intelligence Layer"
            LocalTextEmbedder["LocalTextEmbedder<br/>src/text_embed/local.rs<br/>BGE/Nomic/GTE"]
            ClipEmbedder["CLIP embedder<br/>src/clip/embedder.rs<br/>MobileCLIP/SigLIP"]
            SymSpell["SymSpell cleanup<br/>src/text_cleanup/symspell.rs"]
        end
    end
    
    subgraph "Advanced Features"
        Doctor["Doctor repair<br/>src/memvid/doctor.rs"]
        ACL["ACL system<br/>src/memvid/acl.rs"]
        TemporalTrack["TemporalTrack<br/>src/memvid/timeline.rs"]
    end
    
    CLI --> Memvid
    NodeSDK --> Memvid
    PythonSDK --> Memvid
    RustSDK --> Memvid
    
    Memvid --> MV2Format
    Memvid --> EmbeddedWal
    Memvid --> Toc
    
    Memvid --> ReaderRegistry
    ReaderRegistry --> Chunker
    Chunker --> ParallelBuilder
    
    Memvid --> LexIndex
    Memvid --> VecIndex
    Memvid --> ClipIndex
    Memvid --> AskSystem
    
    AskSystem --> LexIndex
    AskSystem --> VecIndex
    
    Chunker --> SymSpell
    VecIndex --> LocalTextEmbedder
    ClipIndex --> ClipEmbedder
    
    Memvid --> Doctor
    Memvid --> ACL
    Memvid --> TemporalTrack
```

**Sources:** [src/memvid/lifecycle.rs:1-884](), [CLAUDE.md:8-30](), [src/memvid/mod.rs:1-39]()

The architecture consists of four primary layers:

1.  **Client Interfaces**: Language-specific wrappers (CLI, Node.js, Python, Rust) that expose Memvid functionality across different ecosystems.
2.  **Core Engine**: The `Memvid` struct in [src/memvid/lifecycle.rs:48-105]() serves as the main API facade, coordinating storage, ingestion, search, and intelligence layers.
3.  **Storage Layer**: The `.mv2` file format with an embedded `EmbeddedWal` for crash safety and a `Toc` (Table of Contents) for metadata and index manifests.
4.  **Feature Modules**: Ingestion pipeline (readers, chunkers, parallel builder), search indexes (lex, vec, clip), intelligence layer (text embeddings, visual embeddings, text cleanup), and advanced features (doctor repair, ACL, temporal tracking).

---

## Core Principles

Memvid's architecture is built around several key design principles:

| Principle | Implementation | Benefit |
|---|---|---|
| **Single-file storage** | Everything in `.mv2` format | No database servers, fully portable |
| **Append-only writes** | Immutable `SmartFrame` units | Crash safety, time-travel debugging |
| **Feature-gated modularity** | Cargo feature flags | Minimal builds, optional capabilities |
| **Embedded indexes** | Tantivy and HNSW in-file | No external search servers |
| **WAL-based commits** | Write-ahead log pattern | Atomicity and durability |
| **Zero sidecar files** | No `.wal`, `.lock`, `.shm` | Clean filesystem, easy distribution |

**Sources:** [CLAUDE.md:33-50]()

---

## The Memvid Struct and API Surface

The `Memvid` struct in [src/memvid/lifecycle.rs:48-105]() serves as the primary API facade, exposing all operations for creating, modifying, and querying memory files.

### Memvid Struct Fields

The `Memvid` struct contains the following key fields:

| Field | Type | Purpose |
|---|---|---|
| `file` | `File` | OS file handle for the `.mv2` file |
| `path` | `PathBuf` | Path to the memory file |
| `lock` | `FileLock` | Exclusive or shared file lock |
| `read_only` | `bool` | Whether opened in read-only mode |
| `header` | `Header` | File header with magic bytes, offsets, checksums |
| `toc` | `Toc` | Table of contents with frame descriptors and index manifests |
| `wal` | `EmbeddedWal` | Write-ahead log for crash safety |
| `pending_frame_inserts` | `u64` | Uncommitted frame count for stable ID prediction |
| `data_end` | `u64` | Current end of data region |
| `lex_index` | `Option<LexIndex>` | Lexical search index (feature: `lex`) |
| `vec_index` | `Option<VecIndex>` | Vector search index (feature: `vec`) |
| `clip_index` | `Option<ClipIndex>` | Visual search index (feature: `clip`) |
| `tantivy` | `Option<TantivyEngine>` | Tantivy materialized index (feature: `lex`) |
| `temporal_track` | `Option<TemporalTrack>` | Temporal anchors (feature: `temporal_track`) |
| `memories_track` | `MemoriesTrack` | Structured memory cards |
| `logic_mesh` | `LogicMesh` | Entity-relationship graph |
| `sketch_track` | `SketchTrack` | Fast candidate generation |

**Sources:** [src/memvid/lifecycle.rs:48-105]()

### Core API Methods

```mermaid
graph TB
    subgraph "Lifecycle Methods"
        Create["Memvid::create(path)<br/>src/memvid/lifecycle.rs:137-267<br/>Creates new .mv2 file"]
        Open["Memvid::open(path)<br/>src/memvid/lifecycle.rs:448-454<br/>Opens with exclusive lock"]
        OpenRO["Memvid::open_read_only(path)<br/>src/memvid/lifecycle.rs:456-472<br/>Shared access"]
    end
    
    subgraph "Mutation Methods"
        PutBytes["put_bytes_with_options()<br/>src/memvid/mutation.rs<br/>Adds content"]
        PutParallel["put_parallel_inputs()<br/>src/memvid/builder.rs:129-160<br/>Batch ingestion"]
        Commit["commit()<br/>src/memvid/mutation.rs<br/>Persists WAL to TOC"]
        CommitParallel["commit_parallel()<br/>src/memvid/builder.rs:162-165<br/>Build segments"]
    end
    
    subgraph "Query Methods"
        Search["search(SearchRequest)<br/>src/memvid/search.rs<br/>Multi-modal retrieval"]
        VecSearch["vec_search_with_embedding()<br/>src/memvid/search.rs<br/>Semantic search"]
        ClipSearch["clip_search()<br/>src/memvid/search.rs<br/>Visual search"]
        Ask["ask(AskRequest)<br/>src/memvid/ask.rs<br/>RAG synthesis"]
        Timeline["timeline(TimelineQuery)<br/>src/memvid/timeline.rs<br/>Chronological view"]
    end
    
    subgraph "Maintenance Methods"
        Verify["Memvid::verify(path)<br/>src/memvid/doctor.rs<br/>Integrity check"]
        Repair["Doctor::run()<br/>src/memvid/doctor.rs<br/>6-phase recovery"]
        Prune["prune(PruneOptions)<br/>src/memvid/mutation.rs<br/>Remove deleted frames"]
    end
    
    Create --> PutBytes
    Open --> PutBytes
    OpenRO --> Search
    
    PutBytes --> Commit
    PutParallel --> CommitParallel
    
    Commit --> Search
    CommitParallel --> Search
```

**Sources:** [src/memvid/lifecycle.rs:137-267](), [src/memvid/lifecycle.rs:448-454](), [src/memvid/lifecycle.rs:456-472](), [src/memvid/builder.rs:129-165](), [CLAUDE.md:78-94]()

### Key Data Types

| Type | Location | Purpose | Key Fields |
|---|---|---|---|
| `Memvid` | [src/memvid/lifecycle.rs:48-105]() | Main API struct | `file`, `toc`, `wal`, indexes |
| `Header` | [src/io/header.rs]() | File header | `magic`, `version`, `footer_offset`, `wal_offset`, `toc_checksum` |
| `Toc` | [src/types/toc.rs]() | Table of contents | `frames`, `indexes`, `segment_catalog` |
| `PutOptions` | [src/types/put_options.rs]() | Ingestion config | `title`, `uri`, `tags`, `timestamp`, `embedding` |
| `SearchRequest` | [src/types/search.rs]() | Query parameters | `query`, `top_k`, `snippet_chars`, `scope`, `temporal` |
| `SearchResponse` | [src/types/search.rs]() | Query results | `hits`, `total_hits`, `elapsed_ms` |
| `SearchHit` | [src/types/search.rs]() | Individual result | `frame_id`, `text`, `title`, `score`, `rank` |
| `FrameDescriptor` | [src/types/frame.rs]() | Frame metadata | `frame_id`, `status`, `payload_offset`, `payload_length`, `checksum` |

**Sources:** [src/memvid/lifecycle.rs:48-105](), [src/types/]()

---

## File Structure and Storage Model

Memvid stores all data, indexes, and metadata in a single `.mv2` file with a well-defined layout. The file structure is defined across several modules in [src/constants.rs](), [src/io/header.rs](), and [src/footer/](). For a detailed breakdown, see [Internal File Structure](#5.1).

### File Layout with Code References

```mermaid
graph TB
    subgraph ".mv2 File Structure"
        Header["Header - 512 bytes<br/>src/constants.rs: MAGIC='MV2\0'<br/>SPEC_VERSION<br/>src/io/header.rs: HeaderCodec"]
        
        WALRegion["Embedded WAL Region<br/>src/constants.rs: WAL_OFFSET=4096<br/>WAL_SIZE_TINY=1MB to 64MB<br/>src/io/wal.rs: EmbeddedWal"]
        
        DataRegion["Data Region<br/>Frame payloads<br/>Compressed with Zstd<br/>src/types/frame.rs: FrameDescriptor"]
        
        IndexRegion["Index Region"]
        
        LexSegs["Lex Segments<br/>src/lex.rs<br/>Tantivy files"]
        VecSegs["Vec Segments<br/>src/vec.rs<br/>HNSW graphs"]
        TimeSegs["Time Segments<br/>src/memvid/timeline.rs"]
        TempSegs["Temporal Segments<br/>src/memvid/timeline.rs"]
        
        Footer["Footer/TOC<br/>src/footer/mod.rs: CommitFooter<br/>src/types/toc.rs: Toc<br/>MV2FOOT! magic"]
        
        Frames["Frame Descriptors<br/>frame_id, status, metadata"]
        Manifests["Index Manifests<br/>lex, vec, clip"]
        Catalog["Segment Catalog<br/>offsets & checksums"]
        Magic["MV2FOOT! (8 bytes)<br/>src/footer/mod.rs: FOOTER_MAGIC"]
    end
    
    Header --> WALRegion
    WALRegion --> DataRegion
    DataRegion --> IndexRegion
    IndexRegion --> LexSegs
    IndexRegion --> VecSegs
    IndexRegion --> TimeSegs
    IndexRegion --> TempSegs
    IndexRegion --> Footer
    Footer --> Frames
    Footer --> Manifests
    Footer --> Catalog
    Footer --> Magic
```

**Sources:** [src/constants.rs:1-50](), [src/io/header.rs:1-100](), [src/io/wal.rs:1-300](), [src/footer/mod.rs:1-200](), [src/types/toc.rs:1-100](), [CLAUDE.md:33-50]()

### Header Structure

The header is defined in [src/io/header.rs]() as a 512-byte fixed structure:

| Field | Type | Offset | Purpose |
|---|---|---|---|
| `magic` | `[u8; 4]` | 0 | Magic bytes `MV2\0` from [src/constants.rs:MAGIC]() |
| `version` | `u32` | 4 | Spec version from [src/constants.rs:SPEC_VERSION]() |
| `footer_offset` | `u64` | 8 | Byte offset to TOC footer |
| `wal_offset` | `u64` | 16 | Byte offset to WAL (typically 4096) |
| `wal_size` | `u64` | 24 | Size of WAL region (1-64MB) |
| `wal_checkpoint_pos` | `u64` | 32 | Last committed WAL position |
| `wal_sequence` | `u64` | 40 | WAL sequence number |
| `toc_checksum` | `[u8; 32]` | 48 | BLAKE3 checksum of TOC |

**Sources:** [src/io/header.rs:1-100](), [src/constants.rs:1-50]()

### Embedded WAL Region

The write-ahead log (WAL) is embedded in the file at offset 4096 ([src/constants.rs:WAL_OFFSET]()) and managed by the `EmbeddedWal` struct in [src/io/wal.rs:1-300](). The WAL size is configurable from 1MB ([src/constants.rs:WAL_SIZE_TINY]()) to 64MB ([src/constants.rs:WAL_SIZE_LARGE]()).

The WAL provides crash safety by recording uncommitted operations. On recovery, the WAL is replayed in [src/memvid/lifecycle.rs:recover_wal()](). For more details, see [Write-Ahead Log and Crash Safety](#5.3).

**Sources:** [src/io/wal.rs:1-300](), [src/constants.rs:WAL_OFFSET](), [src/constants.rs:WAL_SIZE_TINY]()

### Footer and TOC

The footer is located at the end of the file and contains:

1.  **TOC (Table of Contents)**: Serialized `Toc` struct from [src/types/toc.rs]()
2.  **CommitFooter**: Fixed 64-byte structure with checksums and magic bytes
3.  **MV2FOOT! Magic**: Last 8 bytes for backward scanning in recovery

The footer can be located by either:
- Reading `header.footer_offset` from the header
- Scanning backwards from EOF for the `MV2FOOT!` magic bytes

This dual-lookup strategy enables aggressive recovery when the header is corrupted.

**Sources:** [src/footer/mod.rs:1-200](), [src/types/toc.rs:1-100]()

### Frame Storage

Frames are stored as compressed payloads in the data region. Each frame has a corresponding `FrameDescriptor` in the TOC with:

| Field | Purpose |
|---|---|
| `frame_id` | Dense frame index (0, 1, 2, ...) |
| `status` | `Active`, `Deleted`, or `Tombstone` |
| `payload_offset` | Byte offset to payload |
| `payload_length` | Compressed payload size |
| `checksum` | BLAKE3 checksum |
| `timestamp_ms` | Creation timestamp |
| `extra_metadata` | Key-value pairs (title, URI, tags, etc.) |

**Sources:** [src/types/frame.rs:1-200]()

### Index Segments

Indexes are stored as segments with descriptors in the `SegmentCatalog` within the TOC. For more information, see [Search Indexes](#5.2).

| Index Type | Segment Descriptor | Location |
|---|---|---|
| **Lexical** | `LexSegmentDescriptor` | [src/lex.rs]() |
| **Vector** | `VecSegmentDescriptor` | [src/vec.rs]() |
| **Time** | `TimeSegmentDescriptor` | [src/memvid/timeline.rs]() |
| **Temporal** | `TemporalSegmentDescriptor` | [src/memvid/timeline.rs]() |

Each descriptor contains:
- `segment_id`: Unique segment identifier
- `bytes_offset`: Start offset in file
- `bytes_length`: Segment size
- `checksum`: BLAKE3 checksum
- Type-specific metadata (e.g., `vector_count`, `dimension` for vec segments)

**Sources:** [src/lex.rs](), [src/vec.rs](), [src/memvid/timeline.rs]()

This single-file design eliminates the need for sidecar files (`.wal`, `.lock`, `.shm`) common in traditional databases.

---

## Feature-Gated Architecture

Memvid uses Cargo feature flags to create a modular architecture where capabilities can be selectively enabled at compile time.

### Feature Modules and Dependencies

```mermaid
graph TB
    subgraph "Core (No Features)"
        BaseCore["memvid_core base<br/>SmartFrame storage<br/>Append-only writes<br/>WAL + commit"]
    end
    
    subgraph "Search Features"
        Lex["lex feature<br/>tantivy dependency<br/>BM25 ranking"]
        Vec["vec feature<br/>hnsw crate<br/>ort (ONNX Runtime)"]
    end
    
    subgraph "Content Extraction"
        PDF["pdf_extract feature<br/>Pure Rust parser"]
        CLIP["clip feature<br/>Visual embeddings<br/>ONNX models"]
        Whisper["whisper feature<br/>Audio transcription<br/>whisper-rs"]
    end
    
    subgraph "Advanced Features"
        Temporal["temporal_track feature<br/>Natural date parsing"]
        Parallel["parallel_segments feature<br/>Multi-threaded ingestion"]
        Encryption["encryption feature<br/>Password-based AES<br/>.mv2e format"]
    end
    
    BaseCore --> Lex
    BaseCore --> Vec
    BaseCore --> PDF
    BaseCore --> CLIP
    BaseCore --> Whisper
    BaseCore --> Temporal
    BaseCore --> Parallel
    BaseCore --> Encryption
```

**Sources:** [CLAUDE.md:97-105]()

### Feature Flag Table

| Feature Flag | Dependencies | Functionality | Binary Size Impact |
|---|---|---|---|
| `lex` | `tantivy` | BM25 full-text search | ~2MB |
| `vec` | `hnsw`, `ort` | Vector similarity with ONNX embeddings | ~15MB |
| `pdf_extract` | Pure Rust parser | Extract text from PDFs | ~500KB |
| `clip` | ONNX models | Visual embeddings for images | ~100MB |
| `whisper` | `whisper-rs` | Audio transcription | ~50MB |
| `temporal_track` | Date parsing libs | Natural language date queries | ~200KB |
| `parallel_segments` | `rayon` | Multi-threaded frame processing | ~100KB |
| `encryption` | `aes-gcm`, `argon2` | Password-protected `.mv2e` files | ~300KB |

**Sources:** [CLAUDE.md:97-105]()

This modular design allows developers to build minimal binaries with only required features. For example, a simple full-text search application might only enable `lex` and `pdf_extract`, resulting in a much smaller binary than a full-featured build with all capabilities.

---

## Data Flow and Lifecycle

Understanding how data flows through Memvid from ingestion to retrieval is essential to understanding its architecture.

### Lifecycle: Create and Open

```mermaid
graph TB
    subgraph "Create Path"
        Create["Memvid::create(path)<br/>src/memvid/lifecycle.rs:137"]
        InitFile["Initialize file<br/>Set length to footer_offset"]
        WriteHeader["HeaderCodec::write()<br/>src/io/header.rs"]
        InitWAL["EmbeddedWal::open()<br/>src/io/wal.rs"]
        EmptyTOC["empty_toc()<br/>Empty frame list<br/>Empty indexes"]
        Persist1["fsync() to disk"]
    end
    
    subgraph "Open Path"
        Open["Memvid::open(path)<br/>src/memvid/lifecycle.rs:448"]
        AcquireLock["FileLock::open_and_lock()<br/>src/io/lock.rs<br/>Exclusive access"]
        ReadHeader["HeaderCodec::read()<br/>Read header from file"]
        ReadTOC["read_toc()<br/>src/memvid/lifecycle.rs:886<br/>Parse TOC from footer"]
        Recovery{"Corruption?"}
        RecoverTOC["recover_toc()<br/>src/memvid/lifecycle.rs<br/>Backward scan for MV2FOOT!"]
        LoadIndexes["Load indexes from manifests<br/>LexIndex, VecIndex, ClipIndex"]
        RecoverWAL["recover_wal()<br/>Replay uncommitted entries"]
    end
    
    Create --> InitFile
    InitFile --> WriteHeader
    WriteHeader --> InitWAL
    InitWAL --> EmptyTOC
    EmptyTOC --> Persist1
    
    Open --> AcquireLock
    AcquireLock --> ReadHeader
    ReadHeader --> ReadTOC
    ReadTOC --> Recovery
    Recovery -->|Yes| RecoverTOC
    Recovery -->|No| LoadIndexes
    RecoverTOC --> LoadIndexes
    LoadIndexes --> RecoverWAL
```

**Sources:** [src/memvid/lifecycle.rs:137-267](), [src/memvid/lifecycle.rs:448-454](), [src/memvid/lifecycle.rs:886-950](), [src/io/header.rs](), [src/io/wal.rs]()

### Write Path: Ingestion to Commit

```mermaid
graph TB
    subgraph "Document Processing"
        Input["put_bytes_with_options(bytes, opts)<br/>src/memvid/mutation.rs"]
        
        Registry["ReaderRegistry::read()<br/>src/io/reader.rs<br/>Route by MIME type"]
        
        Readers["Document Readers"]
        PDFReader["PDFReader<br/>src/io/pdf.rs<br/>Pure Rust extraction"]
        XLSXReader["XLSXReader<br/>src/io/xlsx.rs<br/>Table detection"]
        DOCXReader["DOCXReader<br/>src/io/docx.rs"]
        
        Extract["Content Extraction"]
        TextExtract["Text extraction"]
        TableExtract["Table structuring"]
        ImageExtract["Image extraction"]
        
        Cleanup["SymSpell cleanup<br/>src/text_cleanup/symspell.rs<br/>Fix PDF artifacts"]
        
        Chunker["Smart chunker<br/>src/memvid/chunks.rs<br/>Table-aware segmentation"]
    end
    
    subgraph "Enrichment"
        TextEmbed["Text embedder<br/>src/text_embed/local.rs<br/>LocalTextEmbedder<br/>BGE/Nomic/GTE"]
        ClipEmbed["CLIP embedder<br/>src/clip/embedder.rs<br/>MobileCLIP/SigLIP"]
        Embeddings["Text & visual vectors"]
    end
    
    subgraph "WAL Buffering"
        AppendWAL["EmbeddedWal::append_frame()<br/>src/io/wal.rs<br/>Write to WAL region"]
        PendingState["pending_frame_inserts += 1<br/>Not yet in TOC"]
    end
    
    subgraph "Commit Process"
        CommitCall["commit()<br/>src/memvid/mutation.rs"]
        MaterializeWAL["Materialize WAL to TOC<br/>Add FrameDescriptors"]
        BuildIndexes["Build index segments"]
        LexBuild["build_lex_segment()<br/>src/lex.rs"]
        VecBuild["build_vec_segment()<br/>src/vec.rs"]
        TimeBuild["build_time_segment()<br/>src/memvid/timeline.rs"]
        RewriteTOC["rewrite_toc_footer()<br/>src/footer/mod.rs"]
        UpdateHeader["Update header.toc_checksum<br/>persist_header()"]
        Fsync["file.sync_all()<br/>Atomic commit"]
    end
    
    Input --> Registry
    Registry --> Readers
    Readers --> PDFReader
    Readers --> XLSXReader
    Readers --> DOCXReader
    PDFReader --> Extract
    XLSXReader --> Extract
    DOCXReader --> Extract
    Extract --> TextExtract
    Extract --> TableExtract
    Extract --> ImageExtract
    TextExtract --> Cleanup
    Cleanup --> Chunker
    TableExtract --> Chunker
    Chunker --> TextEmbed
    ImageExtract --> ClipEmbed
    TextEmbed --> Embeddings
    ClipEmbed --> Embeddings
    Embeddings --> AppendWAL
    AppendWAL --> PendingState
    PendingState --> CommitCall
    CommitCall --> MaterializeWAL
    MaterializeWAL --> BuildIndexes
    BuildIndexes --> LexBuild
    BuildIndexes --> VecBuild
    BuildIndexes --> TimeBuild
    LexBuild --> RewriteTOC
    VecBuild --> RewriteTOC
    TimeBuild --> RewriteTOC
    RewriteTOC --> UpdateHeader
    UpdateHeader --> Fsync
```

**Sources:** [src/memvid/mutation.rs](), [src/io/reader.rs](), [src/io/pdf.rs](), [src/io/xlsx.rs](), [src/text_cleanup/symspell.rs](), [src/memvid/chunks.rs](), [src/text_embed/local.rs](), [src/clip/embedder.rs](), [src/io/wal.rs](), [src/lex.rs](), [src/vec.rs](), [src/memvid/timeline.rs](), [src/footer/mod.rs]()

### Read Path: Query to Results

```mermaid
graph TB
    subgraph "Query Entry"
        SearchReq["search(SearchRequest)<br/>src/memvid/search.rs"]
        ParseQuery["Parse query<br/>Extract tokens, filters"]
    end
    
    subgraph "Routing"
        Router{"Routing logic"}
        LexPath["Lexical path"]
        VecPath["Vector path"]
        HybridPath["Hybrid path"]
    end
    
    subgraph "Index Queries"
        TantivyEngine["TantivyEngine<br/>src/search/tantivy_engine.rs<br/>BM25 ranking"]
        LexFallback["Lex fallback<br/>src/lex.rs<br/>Embedded segments"]
        
        QueryEmbed["Generate query embedding<br/>src/text_embed/local.rs<br/>Same model as index"]
        VecSearch["VecIndex::search()<br/>src/vec.rs<br/>HNSW k-NN<br/>Cosine similarity"]
    end
    
    subgraph "Filtering & Ranking"
        PreFilter["Pre-filter<br/>Date range, scope, ACL"]
        Evaluate["Query evaluation<br/>Ensure all terms match"]
        Snippets["Generate snippets<br/>Context windows"]
        RecencyBoost["Recency boosting<br/>Exponential decay"]
    end
    
    subgraph "Fusion"
        Fuse{"Hybrid?"}
        RRF["Reciprocal Rank Fusion<br/>k=60"]
        SemanticRerank["Semantic re-ranking<br/>Query embedding similarity"]
        PromoteExtremes["Promote corrections<br/>Temporal anchors"]
        ACLFilter["ACL enforcement<br/>src/memvid/acl.rs<br/>Tenant/role filtering"]
    end
    
    subgraph "Response"
        SearchResp["SearchResponse<br/>Ranked hits<br/>Total count<br/>Elapsed time"]
    end
    
    SearchReq --> ParseQuery
    ParseQuery --> Router
    Router --> LexPath
    Router --> VecPath
    Router --> HybridPath
    
    LexPath --> TantivyEngine
    LexPath --> LexFallback
    
    VecPath --> QueryEmbed
    QueryEmbed --> VecSearch
    
    HybridPath --> TantivyEngine
    HybridPath --> VecSearch
    
    TantivyEngine --> PreFilter
    LexFallback --> PreFilter
    VecSearch --> PreFilter
    
    PreFilter --> Evaluate
    Evaluate --> Snippets
    Snippets --> RecencyBoost
    RecencyBoost --> Fuse
    
    Fuse --> RRF
    Fuse --> SemanticRerank
    RRF --> SemanticRerank
    SemanticRerank --> PromoteExtremes
    PromoteExtremes --> ACLFilter
    ACLFilter --> SearchResp
```

**Sources:** [src/memvid/search.rs](), [src/search/tantivy_engine.rs](), [src/lex.rs](), [src/vec.rs](), [src/text_embed/local.rs](), [src/memvid/acl.rs]()

The write path demonstrates the complete ingestion pipeline: documents are routed to readers, extracted into text/tables/images, cleaned up with SymSpell, chunked intelligently, enriched with embeddings, buffered in the WAL, and finally committed with index segment builds. The read path shows how queries are routed to different indexes, results are filtered and ranked, and hybrid search uses Reciprocal Rank Fusion to combine lexical and semantic results.

---

## Multi-Language Interface Layer

While the core is written in Rust, Memvid provides native interfaces for multiple languages through different binding strategies.

### Interface Implementations

| Language | Implementation Strategy | Key Files/Modules |
|---|---|---|
| **Rust** | Direct API access | `memvid_core` crate, public structs and methods |
| **Node.js** | NAPI native bindings | `@memvid/sdk` npm package, N-API wrapper |
| **Python** | PyO3 bindings | `memvid-sdk` PyPI package, PyO3 wrapper |
| **CLI** | Node.js wrapper | `memvid-cli` npm package, calls Node.js SDK |

### Binding Architecture

```mermaid
graph TB
    subgraph "Language Bindings"
        RustApp["Rust Application<br/>use memvid_core::Memvid"]
        
        NodeApp["Node.js Application<br/>import Memvid from '@memvid/sdk'"]
        
        PythonApp["Python Application<br/>from memvid_sdk import Memvid"]
        
        CLIUser["CLI User<br/>$ memvid create memory.mv2"]
    end
    
    subgraph "Binding Layers"
        NAPIBridge["NAPI Bridge<br/>JavaScript ↔ Rust<br/>Async bindings"]
        
        PyO3Bridge["PyO3 Bridge<br/>Python ↔ Rust<br/>GIL management"]
        
        CLIWrapper["CLI Wrapper<br/>Command parser<br/>Node.js SDK calls"]
    end
    
    subgraph "Rust Core"
        CoreAPI["memvid_core::Memvid<br/>Unified Rust API"]
    end
    
    RustApp --> CoreAPI
    NodeApp --> NAPIBridge
    PythonApp --> PyO3Bridge
    CLIUser --> CLIWrapper
    
    NAPIBridge --> CoreAPI
    PyO3Bridge --> CoreAPI
    CLIWrapper --> NAPIBridge
```

All language bindings ultimately call into the same Rust core, ensuring consistent behavior across platforms. The bindings handle:

- Type conversions (e.g., JavaScript objects to Rust structs)
- Memory management (reference counting, garbage collection)
- Error translation (Rust `Result` to language-specific exceptions)
- Async/await patterns (for non-blocking I/O)

---

## Advanced Features

Memvid includes several advanced subsystems that enhance reliability, security, and functionality.

### Doctor and Repair System

The doctor system in [src/memvid/doctor.rs]() implements a 6-phase recovery process to repair corrupted `.mv2` files. For more details, see [Doctor and Repair System](#5.7).

| Phase | Purpose | Operations |
|---|---|---|
| **Phase 1** | Header healing | Fix `footer_offset`, heal `toc_checksum` |
| **Phase 2** | WAL replay | Replay pending WAL entries |
| **Phase 3** | Vacuum | Compact, remove deleted frames |
| **Phase 4** | Index rebuild | Rebuild lex/vec/time indexes |
| **Phase 5** | Finalize | Recompute TOC, update header |
| **Phase 6** | Verify | Deep verification of all structures |

When the header is corrupted, the doctor can perform **aggressive header repair** by scanning backwards from EOF for the `MV2FOOT!` magic bytes to locate the footer.

**Sources:** [src/memvid/doctor.rs](), [src/footer/mod.rs]()

### ACL System

The ACL (Access Control List) system in [src/memvid/acl.rs:1-340]() provides tenant-based and role-based access control. For more details, see [Encryption and Security](#5.6).

```mermaid
graph TB
    subgraph "ACL Metadata"
        TenantID["acl_tenant_id<br/>Tenant isolation"]
        Visibility["acl_visibility<br/>public / restricted"]
        Roles["acl_read_roles<br/>JSON array of roles"]
        Groups["acl_read_groups<br/>JSON array of groups"]
        Principals["acl_read_principals<br/>JSON array of user IDs"]
    end
    
    subgraph "ACL Context"
        QueryContext["AclContext<br/>tenant_id<br/>subject_id<br/>roles<br/>group_ids"]
    end
    
    subgraph "Enforcement"
        AuditMode["Audit mode<br/>Log but don't filter"]
        EnforceMode["Enforce mode<br/>Filter unauthorized results"]
    end
    
    subgraph "Evaluation"
        CrossTenant["Cross-tenant check<br/>Deny if tenant mismatch"]
        PublicCheck["Public visibility?<br/>Allow if public"]
        MatchCheck["Match roles/groups/principals?<br/>Allow if any match"]
    end
    
    TenantID --> CrossTenant
    Visibility --> PublicCheck
    Roles --> MatchCheck
    Groups --> MatchCheck
    Principals --> MatchCheck
    
    QueryContext --> CrossTenant
    QueryContext --> MatchCheck
    
    CrossTenant --> EnforceMode
    PublicCheck --> EnforceMode
    MatchCheck --> EnforceMode
```

**Sources:** [src/memvid/acl.rs:1-340]()

The ACL system evaluates each `SearchHit` against the provided `AclContext`. In **audit mode**, all results are returned but violations are logged. In **enforce mode**, unauthorized results are filtered out before returning to the user.

### Parallel Builder

The parallel builder in [src/memvid/builder.rs:1-481]() enables high-throughput ingestion using a worker pool. For more details, see [Parallel Ingestion and Builder](#5.9).

```mermaid
graph TB
    subgraph "Builder Configuration"
        BuildOpts["BuildOpts<br/>segment_tokens<br/>segment_pages<br/>threads<br/>queue_depth<br/>zstd_level"]
    end
    
    subgraph "Input Queue"
        Inputs["ParallelInput[]<br/>payload<br/>options<br/>embedding<br/>chunk_embeddings"]
        Enqueue["Enqueue to WAL<br/>put_parallel_inputs()"]
    end
    
    subgraph "Worker Pool"
        Workers["Worker threads<br/>Build segments in parallel"]
        BuildLex["Build lex segment<br/>src/lex.rs"]
        BuildVec["Build vec segment<br/>src/vec.rs"]
        BuildTime["Build time segment<br/>src/memvid/timeline.rs"]
    end
    
    subgraph "Commit"
        Artifacts["Segment artifacts<br/>bytes + descriptors"]
        AppendSegs["append_parallel_segments()<br/>src/memvid/builder.rs:184"]
        UpdateCatalog["Update SegmentCatalog<br/>in TOC"]
        Flush["Flush manifest WAL<br/>src/manifest_wal/"]
    end
    
    BuildOpts --> Inputs
    Inputs --> Enqueue
    Enqueue --> Workers
    Workers --> BuildLex
    Workers --> BuildVec
    Workers --> BuildTime
    BuildLex --> Artifacts
    BuildVec --> Artifacts
    BuildTime --> Artifacts
    Artifacts --> AppendSegs
    AppendSegs --> UpdateCatalog
    UpdateCatalog --> Flush
```

**Sources:** [src/memvid/builder.rs:1-481](), [src/lex.rs](), [src/vec.rs](), [src/memvid/timeline.rs]()

The parallel builder decouples WAL enqueuing from index building. Inputs are first enqueued to the WAL, then a worker pool builds index segments in parallel, and finally the segments are appended to the file with atomic catalog updates.

### Embedding Systems

Memvid supports both local and cloud-based embedding generation. For more details, see [Embedding Systems](#5.8).

#### Local Text Embeddings

The `LocalTextEmbedder` in [src/text_embed/local.rs]() uses ONNX Runtime to run embedding models locally:

| Model | Dimensions | Size | Use Case |
|---|---|---|---|
| `bge-small-en-v1.5` | 384 | ~120MB | Default, fast |
| `bge-base-en-v1.5` | 768 | ~420MB | Better quality |
| `nomic-embed-text-v1.5` | 768 | ~530MB | Versatile |
| `gte-large` | 1024 | ~1.3GB | Highest quality |

Models include LRU caching and auto-unload after 5 minutes of inactivity to manage memory.

**Sources:** [src/text_embed/local.rs]()

#### Visual Embeddings

The CLIP embedder in [src/clip/embedder.rs]() provides visual search capabilities:

| Model | Dimensions | Quantization | Use Case |
|---|---|---|---|
| `mobileclip-s2` | 512 | INT8/FP16 | Fast, efficient |
| `siglip-base` | 768 | FP32 | Higher quality |

CLIP enables **text-to-image**, **image-to-image**, and **cross-modal search**.

**Sources:** [src/clip/embedder.rs](), [src/clip.rs]()

### Temporal Track

The temporal track in [src/memvid/timeline.rs]() enables natural language date parsing and temporal anchoring:

- Parse queries like "last Tuesday", "this week", "Q4 2023"
- Attach temporal anchors to frames for time-travel queries
- Query memory state at specific points in time

**Sources:** [src/memvid/timeline.rs]()

---

## Architectural Trade-offs

The design choices made in Memvid's architecture involve explicit trade-offs:

| Design Choice | Benefits | Trade-offs |
|---|---|---|
| **Single-file storage** | Portability, no database setup, easy backup | Limited concurrent write access (exclusive lock required) |
| **Append-only frames** | Crash safety, time-travel, simple recovery | Requires periodic pruning for disk space |
| **Embedded indexes** | No external services, local-first | File size grows with content and indexes |
| **Feature flags** | Minimal builds, modular dependencies | Increased build matrix complexity, testing overhead |
| **Rust core** | Memory safety, performance, zero-cost abstractions | Steeper learning curve for contributors |
| **WAL-based commits** | Atomic transactions, durability | Write amplification (data written to WAL then to payload region) |
| **ONNX embeddings** | Local inference, no API costs | Model download required, slower than cloud APIs |
| **Segment-based indexes** | Incremental updates, parallel builds | Merge overhead, potential fragmentation |

**Sources:** [src/memvid/lifecycle.rs:1-884](), [src/io/wal.rs](), [src/text_embed/local.rs]()

---

## Summary

Memvid's architecture achieves its goal of being a portable, single-file AI memory system through:

1.  A **Rust core** (`memvid_core`) providing the storage engine and feature modules
2.  A **single `.mv2` file format** containing data, indexes, and metadata with no sidecar files
3.  **Feature-gated modularity** allowing lightweight or full-featured builds
4.  **Write-ahead log pattern** ensuring crash safety and atomic commits
5.  **Multiple language bindings** making the system accessible across ecosystems
6.  **Embedded indexes** (Tantivy, HNSW) eliminating external search services

This architecture enables AI agents to carry persistent, long-term memory in a single file that can be versioned, shared, and distributed without database dependencies.

For deeper technical details on specific subsystems, refer to the child pages: [Internal File Structure](#5.1), [Search Indexes](#5.2), [Write-Ahead Log and Crash Safety](#5.3), [Multi-modal Content Processing](#5.4), [RAG and Ask System](#5.5), [Encryption and Security](#5.6), [Doctor and Repair System](#5.7), [Embedding Systems](#5.8), [Parallel Ingestion and Builder](#5.9), and [Document Readers and Extraction](#5.10).

---

# Page: Internal File Structure

# Internal File Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/constants.rs](src/constants.rs)
- [src/enrich/rules.rs](src/enrich/rules.rs)
- [src/error.rs](src/error.rs)
- [src/footer.rs](src/footer.rs)
- [src/graph_search.rs](src/graph_search.rs)
- [src/io/header.rs](src/io/header.rs)
- [src/io/wal.rs](src/io/wal.rs)
- [src/memvid/segments.rs](src/memvid/segments.rs)
- [src/replay/engine.rs](src/replay/engine.rs)
- [src/toc.rs](src/toc.rs)
- [src/types/mod.rs](src/types/mod.rs)
- [src/types/options.rs](src/types/options.rs)

</details>



## Purpose and Scope

This document provides a detailed technical specification of the `.mv2` file format's internal structure. It covers the byte-level layout, section boundaries, header format, segment organization, and footer structure that comprise a Memvid memory capsule.

For information about the user-facing benefits and conceptual model of `.mv2` files, see [The .mv2 File Format](). For details on how the embedded indexes work, see [Search Indexes](). For crash recovery mechanisms, see [Write-Ahead Log and Crash Safety](). For the conceptual model of Smart Frames, see [Smart Frames and Memory Model]().

---

## File Structure Overview

A `.mv2` file is a single, self-contained binary file organized into distinct sections that are written sequentially and referenced through a table of contents (TOC) footer. The file uses an append-only architecture where new data is always written at the end, and the TOC is updated atomically to make new sections visible.

**High-Level Layout Diagram**

```mermaid
graph TB
    subgraph File["`.mv2` File Structure"]
        Header["Header Section<br/>Fixed 4KB<br/>Offset: 0"]
        WAL["Write-Ahead Log<br/>Variable 1-64MB<br/>Offset: 4096"]
        Data["Data Segments<br/>Variable Size<br/>Smart Frames"]
        LexIdx["Lex Index Section<br/>Optional, Feature-Gated<br/>Tantivy Store"]
        VecIdx["Vec Index Section<br/>Optional, Feature-Gated<br/>HNSW Graph"]
        TimeIdx["Time Index Section<br/>Variable Size<br/>Chronological B-Tree"]
        TOC["TOC Footer<br/>Variable Size<br/>Offset Directory"]
    end

    Header --> WAL
    WAL --> Data
    Data --> LexIdx
    LexIdx --> VecIdx
    VecIdx --> TimeIdx
    TimeIdx --> TOC

    TOC -.references.-> Header
    TOC -.references.-> WAL
    TOC -.references.-> Data
    TOC -.references.-> LexIdx
    TOC -.references.-> VecIdx
    TOC -.references.-> TimeIdx
```
Sources: [src/constants.rs:2-3](), [src/constants.rs:23]()

---

## Section-by-Section Layout

The following table summarizes each section's purpose, size characteristics, and mutability:

| Section | Offset | Size | Mutable | Purpose |
|---------|--------|------|---------|---------|
| **Header** | 0 | 4,096 bytes (fixed) | No (after creation) | File identification, version, capacity limits |
| **WAL** | 4,096 | 1-64 MB (configurable) | Yes (circular buffer) | Uncommitted writes for crash recovery |
| **Data Segments** | After WAL | Variable, grows with content | No (append-only) | Smart Frames with compressed content |
| **Lex Index** | After Data | Variable (if enabled) | No (rebuilt on commit) | Tantivy BM25 full-text index |
| **Vec Index** | After Lex | Variable (if enabled) | No (rebuilt on commit) | HNSW vector similarity graph |
| **Time Index** | After Vec | Variable | No (append-only) | Chronological frame ordering |
| **TOC Footer** | End of file | Variable (~4KB typical) | Yes (rewritten on commit) | Offsets to all sections |

Sources: [src/constants.rs:4](), [src/constants.rs:23](), [src/constants.rs:25-33]()

---

## Header Section (Bytes 0-4095)

The header is a fixed 4KB section at the beginning of every `.mv2` file. It contains the magic bytes for file identification, format version, capacity settings, and initial configuration flags. The `HeaderCodec` struct handles encoding and decoding of the header [src/io/header.rs:27-30]().

**Header Structure Diagram**

```mermaid
graph LR
    subgraph Header["Header (4KB Fixed)"]
        Magic["`magic`<br/>4 bytes<br/>'MV2\\x00'"]
        Version["`version`<br/>2 bytes<br/>Major.Minor"]
        SpecBytes["`SPEC_MAJOR`, `SPEC_MINOR`<br/>2 bytes<br/>Specification Version"]
        FooterOffset["`footer_offset`<br/>8 bytes<br/>Offset to last TOC"]
        WalOffset["`wal_offset`<br/>8 bytes<br/>Offset to WAL region"]
        WalSize["`wal_size`<br/>8 bytes<br/>Size of WAL region"]
        WalCheckpointPos["`wal_checkpoint_pos`<br/>8 bytes<br/>WAL checkpoint position"]
        WalSequence["`wal_sequence`<br/>8 bytes<br/>Last committed WAL sequence"]
        TocChecksum["`toc_checksum`<br/>32 bytes<br/>Checksum of last TOC"]
        Reserved["Reserved Space<br/>~4KB remaining<br/>Future extensions"]
    end

    Magic --> Version
    Version --> SpecBytes
    SpecBytes --> FooterOffset
    FooterOffset --> WalOffset
    WalOffset --> WalSize
    WalSize --> WalCheckpointPos
    WalCheckpointPos --> WalSequence
    WalSequence --> TocChecksum
    TocChecksum --> Reserved
```
Sources: [src/io/header.rs:9-10](), [src/io/header.rs:12-20](), [src/io/header.rs:54-90](), [src/io/header.rs:97-133]()

### Header Fields

| Field | Offset | Size | Description |
|-------|--------|------|-------------|
| `magic` | 0 | 4 bytes | File signature: `MV2\x00` [src/constants.rs:2]() |
| `version` | 4 | 2 bytes | Combined two-byte specification version (e.g., `0x0201` for 2.1) [src/constants.rs:18]() |
| `SPEC_MAJOR` | 6 | 1 byte | Specification major version (currently 2) [src/constants.rs:14]() |
| `SPEC_MINOR` | 7 | 1 byte | Specification minor version (currently 1) [src/constants.rs:16]() |
| `footer_offset` | 8 | 8 bytes | Absolute byte offset to the start of the last valid TOC footer [src/types/manifest.rs:100]() |
| `wal_offset` | 16 | 8 bytes | Absolute byte offset to the start of the WAL region (always `HEADER_SIZE`) [src/constants.rs:23]() |
| `wal_size` | 24 | 8 bytes | Size of the WAL region in bytes [src/types/manifest.rs:102]() |
| `wal_checkpoint_pos` | 32 | 8 bytes | The write head position of the WAL at the last checkpoint [src/types/manifest.rs:103]() |
| `wal_sequence` | 40 | 8 bytes | The sequence number of the last committed WAL entry [src/types/manifest.rs:104]() |
| `toc_checksum` | 48 | 32 bytes | BLAKE3 checksum of the last committed `Toc` [src/types/manifest.rs:105]() |
| `reserved` | 80 | 4016 bytes | Padding for future header extensions. Legacy lock metadata was previously stored here [src/io/header.rs:21-24](). |

The header is immutable after file creation except for rare migration scenarios. All runtime state changes occur in the WAL, data segments, and TOC. The `HeaderCodec::read` function handles clearing legacy lock metadata for forward compatibility [src/io/header.rs:38-49]().

Sources: [src/constants.rs:2-18](), [src/io/header.rs:12-24](), [src/io/header.rs:54-90](), [src/io/header.rs:97-133](), [src/types/manifest.rs:98-105]()

---

## Write-Ahead Log Section

The WAL is an embedded circular buffer immediately following the header, starting at `WAL_OFFSET` (4096 bytes) [src/constants.rs:23](). It stores uncommitted write operations to ensure crash safety. When a `commit()` is called, the WAL entries are flushed to data segments, indexes are updated, and the TOC is rewritten. The `EmbeddedWal` struct manages this region [src/io/wal.rs:28]().

**WAL Circular Buffer Diagram**

```mermaid
graph TB
    subgraph WAL["WAL Section (1-64 MB)"]
        Start["WAL Start<br/>Offset: 4096"]
        Entry1["WAL Record 1<br/>`WalRecord`"]
        Entry2["WAL Record 2<br/>`WalRecord`"]
        Entry3["WAL Record 3<br/>`WalRecord`"]
        EntryN["WAL Record N<br/>`WalRecord`"]
        WrapMarker["Wrap Marker<br/>`write_head` wraps around"]
        End["WAL End<br/>`region_offset` + `region_size`"]
    end

    Start --> Entry1
    Entry1 --> Entry2
    Entry2 --> Entry3
    Entry3 --> EntryN
    EntryN --> WrapMarker
    WrapMarker -.wraps to.-> Start

    CommitOp["`Memvid::commit()`"] -.flushes.-> Entry1
    CommitOp -.flushes.-> Entry2
    CommitOp -.flushes.-> Entry3
```
Sources: [src/io/wal.rs:28](), [src/io/wal.rs:102-155]()

### WAL Entry Format

Each WAL entry is a `WalRecord` [src/io/wal.rs:22]() and consists of a header and a payload. The header is `ENTRY_HEADER_SIZE` (48 bytes) [src/io/wal.rs:11]().

| Field | Size | Description |
|-------|------|-------------|
| `sequence` | 8 bytes | Monotonically increasing sequence number for the entry [src/io/wal.rs:10](). |
| `len` | 4 bytes | Length of the payload in bytes [src/io/wal.rs:10](). |
| `reserved` | 4 bytes | Reserved for future use [src/io/wal.rs:10](). |
| `checksum` | 32 bytes | BLAKE3 checksum of the payload [src/io/wal.rs:10](). |
| `payload` | Variable | Serialized operation data (e.g., `PutRequest` [src/types/options.rs:290](), `DeleteRequest`) [src/io/wal.rs:23](). |

The WAL wraps around when `write_head + entry_size` exceeds `region_size` [src/io/wal.rs:124-136](). On startup, `EmbeddedWal::scan_records` [src/io/wal.rs:62]() is used to recover records. `EmbeddedWal::should_checkpoint` determines when a checkpoint is needed based on occupancy and appends [src/io/wal.rs:157-165]().

Sources: [src/io/wal.rs:10-11](), [src/io/wal.rs:22-23](), [src/io/wal.rs:62](), [src/io/wal.rs:102-155](), [src/io/wal.rs:157-165](), [src/types/options.rs:290]()

---

## Data Segments Section

The data segments section stores committed Smart Frames in compressed blocks. Frames are immutable once written, supporting the append-only architecture. This section grows as new frames are added and never shrinks (unless explicitly compacted). `SegmentMeta` [src/types/manifest.rs:50]() describes each segment.

**Data Segment Structure**

```mermaid
graph TB
    subgraph DataSection["Data Segments Section"]
        Seg1["Segment Block 1<br/>`SegmentMeta`<br/>LZ4/ZSTD Compressed"]
        Seg2["Segment Block 2<br/>`SegmentMeta`<br/>LZ4/ZSTD Compressed"]
        Seg3["Segment Block 3<br/>`SegmentMeta`<br/>LZ4/ZSTD Compressed"]
        SegN["Segment Block N<br/>`SegmentMeta`<br/>Auto-selected codec"]
    end

    Seg1 --> Seg2
    Seg2 --> Seg3
    Seg3 --> SegN

    subgraph SegmentBlock["Segment Block Detail (`SegmentMeta`)"]
        SegmentKind["`kind`<br/>4 bytes<br/>e.g., `SegmentKind::Data`"]
        SegmentId["`id`<br/>8 bytes<br/>Unique ID"]
        Offset["`offset`<br/>8 bytes<br/>File offset"]
        Length["`length`<br/>8 bytes<br/>Compressed size"]
        UncompressedLength["`uncompressed_length`<br/>8 bytes<br/>Original size"]
        Compression["`compression`<br/>1 byte<br/>`SegmentCompression`"]
        Checksum["`checksum`<br/>32 bytes<br/>BLAKE3 of uncompressed data"]
        FrameCount["`frame_count`<br/>8 bytes<br/>Frames in segment"]
        MinFrameId["`min_frame_id`<br/>8 bytes<br/>Smallest FrameId"]
        MaxFrameId["`max_frame_id`<br/>8 bytes<br/>Largest FrameId"]
        MinTimestamp["`min_timestamp`<br/>8 bytes<br/>Earliest timestamp"]
        MaxTimestamp["`max_timestamp`<br/>8 bytes<br/>Latest timestamp"]
        Data["Compressed Frame Data<br/>Variable"]
    end

    SegmentKind --> SegmentId
    SegmentId --> Offset
    Offset --> Length
    Length --> UncompressedLength
    UncompressedLength --> Compression
    Compression --> Checksum
    Checksum --> FrameCount
    FrameCount --> MinFrameId
    MinFrameId --> MaxFrameId
    MaxFrameId --> MinTimestamp
    MinTimestamp --> MaxTimestamp
    MaxTimestamp --> Data
```
Sources: [src/types/manifest.rs:50](), [src/types/manifest.rs:52-65]()

### Segment Block Format

Each segment block is described by a `SegmentMeta` struct [src/types/manifest.rs:50](). The `SegmentMeta` contains metadata about the segment, including its kind, offset, length, compression, and checksum. The actual compressed frame data follows this metadata.

| Field | Type | Description |
|-------|------|-------------|
| `kind` | `SegmentKind` | Type of segment (e.g., `Data`, `Lexical`, `Vector`, `Time`) [src/types/manifest.rs:52](). |
| `id` | `u64` | Unique identifier for the segment [src/types/manifest.rs:53](). |
| `offset` | `u64` | Absolute byte offset of the segment within the file [src/types/manifest.rs:54](). |
| `length` | `u64` | Compressed size of the segment's data in bytes [src/types/manifest.rs:55](). |
| `uncompressed_length` | `u64` | Original uncompressed size of the segment's data in bytes [src/types/manifest.rs:56](). |
| `compression` | `SegmentCompression` | Compression algorithm used (e.g., `None`, `Lz4`, `Zstd`) [src/types/manifest.rs:57](). |
| `checksum` | `[u8; 32]` | BLAKE3 checksum of the *uncompressed* segment data [src/types/manifest.rs:58](). |
| `frame_count` | `u64` | Number of frames contained within this segment [src/types/manifest.rs:59](). |
| `min_frame_id` | `FrameId` | Smallest `FrameId` in this segment [src/types/manifest.rs:60](). |
| `max_frame_id` | `FrameId` | Largest `FrameId` in this segment [src/types/manifest.rs:61](). |
| `min_timestamp` | `u64` | Earliest timestamp of a frame in this segment [src/types/manifest.rs:62](). |
| `max_timestamp` | `u64` | Latest timestamp of a frame in this segment [src/types/manifest.rs:63](). |
| `stats` | `SegmentStats` | Statistics about the segment, such as average frame size [src/types/manifest.rs:64](). |
| `span` | `SegmentSpan` | The byte range of the segment within the file [src/types/manifest.rs:65](). |

### Smart Frame Format

Within each segment, individual Smart Frames are serialized using MessagePack and then compressed together. Each frame is represented by the `Frame` struct [src/types/frame.rs:10]().

| Field | Type | Description |
|-------|------|-------------|
| `id` | `FrameId` | Unique monotonic frame identifier [src/types/frame.rs:11](). |
| `timestamp` | `u64` | Creation time (milliseconds since epoch) [src/types/frame.rs:12](). |
| `track` | `Option<String>` | Optional track name for grouping frames [src/types/frame.rs:13](). |
| `kind` | `Option<String>` | Optional kind/type of the frame [src/types/frame.rs:14](). |
| `uri` | `Option<String>` | Optional URI reference for the frame [src/types/frame.rs:15](). |
| `title` | `Option<String>` | Optional title metadata [src/types/frame.rs:16](). |
| `content_checksum` | `[u8; 32]` | BLAKE3 checksum of the raw content bytes [src/types/frame.rs:17](). |
| `content_offset` | `u64` | Offset of the raw content within the segment (if `no_raw` is false) [src/types/frame.rs:18](). |
| `content_length` | `u64` | Length of the raw content in bytes [src/types/frame.rs:19](). |
| `search_text` | `Option<String>` | Extracted text for search, if different from raw content [src/types/frame.rs:20](). |
| `metadata` | `Option<DocMetadata>` | Structured document metadata [src/types/frame.rs:21](). |
| `tags` | `Vec<String>` | List of tags associated with the frame [src/types/frame.rs:22](). |
| `labels` | `Vec<String>` | List of labels associated with the frame [src/types/frame.rs:23](). |
| `extra_metadata` | `BTreeMap<String, String>` | Additional key-value metadata [src/types/frame.rs:24](). |
| `embedding_identity` | `Option<EmbeddingIdentity>` | Details about the embedding model used [src/types/frame.rs:25](). |
| `parent_id` | `Option<FrameId>` | ID of a parent frame (e.g., for document chunks) [src/types/frame.rs:26](). |
| `role` | `FrameRole` | Role of the frame (e.g., `Document`, `DocumentChunk`, `Image`) [src/types/frame.rs:27](). |
| `status` | `FrameStatus` | Current status of the frame (e.g., `Active`, `Deleted`) [src/types/frame.rs:28](). |
| `no_raw` | `bool` | If true, raw content is not stored, only checksum and search text [src/types/frame.rs:29](). |
| `source_path` | `Option<String>` | Original source file path if `no_raw` is true [src/types/frame.rs:30](). |
| `stats` | `Stats` | Runtime statistics for the frame [src/types/frame.rs:31](). |

Sources: [src/types/frame.rs:10-31](), [src/types/manifest.rs:50-65]()

---

## Index Sections

The index sections are optional and feature-gated. They are stored after the data segments and provide accelerated search capabilities. Each index is independently rebuildable from the data segments. The `IndexManifests` struct [src/types/manifest.rs:29]() in the TOC holds references to these indexes.

**Index Organization Diagram**

```mermaid
graph LR
    subgraph IndexSections["Index Sections"]
        LexIndex["Lex Index<br/>Feature: lex<br/>`LexIndexManifest`"]
        VecIndex["Vec Index<br/>Feature: vec<br/>`VecIndexManifest`"]
        TimeIndex["Time Index<br/>Always Present<br/>`TimeIndexManifest`"]
        TemporalTrack["Temporal Track<br/>Feature: temporal_track<br/>`TemporalTrackManifest`"]
        SketchTrack["Sketch Track<br/>Feature: sketch_track<br/>`SketchTrackManifest`"]
        MemoriesTrack["Memories Track<br/>`MemoriesTrackManifest`"]
        LogicMesh["Logic Mesh<br/>`LogicMeshManifest`"]
    end

    DataSegs["Data Segments"] --> LexIndex
    DataSegs --> VecIndex
    DataSegs --> TimeIndex
    DataSegs --> TemporalTrack
    DataSegs --> SketchTrack
    DataSegs --> MemoriesTrack
    DataSegs --> LogicMesh

    LexIndex -.builds from.-> SmartFrames["Smart Frames<br/>Text content"]
    VecIndex -.builds from.-> Embeddings["Embeddings<br/>Vector content"]
    TimeIndex -.builds from.-> Timestamps["Timestamps<br/>Chronological order"]
    TemporalTrack -.builds from.-> TemporalMentions["Temporal Mentions<br/>Dates, times, events"]
    SketchTrack -.builds from.-> TextContent["Text Content<br/>Simhash sketches"]
    MemoriesTrack -.builds from.-> MemoryCards["Memory Cards<br/>Structured facts"]
    LogicMesh -.builds from.-> MemoryCards["Memory Cards<br/>Entity-relationship graph"]
```
Sources: [src/types/manifest.rs:29](), [src/types/manifest.rs:30-36](), [src/types/manifest.rs:48-49]()

### Lex Index Section (Optional)

When the `lex` feature is enabled, this section contains a Tantivy-based inverted index for full-text BM25 search. It is described by `LexIndexManifest` [src/types/manifest.rs:30](). The actual index data is stored in `LexSegmentDescriptor`s [src/types/manifest.rs:40]().

| Field | Type | Description |
|-------|------|-------------|
| `segments` | `Vec<LexSegmentDescriptor>` | List of lexical segments [src/types/manifest.rs:31](). |
| `doc_count` | `u64` | Total number of documents indexed [src/types/manifest.rs:32](). |
| `checksum` | `[u8; 32]` | BLAKE3 checksum of the entire lexical index [src/types/manifest.rs:33](). |

The `LexSegmentDescriptor` contains the `SegmentCommon` fields (offset, length, checksum) and `doc_count` [src/types/manifest.rs:40-44]().

Sources: [src/types/manifest.rs:30-33](), [src/types/manifest.rs:40-44]()

### Vec Index Section (Optional)

When the `vec` feature is enabled, this section contains an HNSW (Hierarchical Navigable Small World) graph for vector similarity search. It is described by `VecIndexManifest` [src/types/manifest.rs:34](). The actual index data is stored in `VecSegmentDescriptor`s [src/types/manifest.rs:45]().

| Field | Type | Description |
|-------|------|-------------|
| `segments` | `Vec<VecSegmentDescriptor>` | List of vector segments [src/types/manifest.rs:35](). |
| `vector_count` | `u64` | Total number of vectors indexed [src/types/manifest.rs:36](). |
| `dimension` | `u32` | Dimensionality of the vectors (e.g., 768) [src/types/manifest.rs:37](). |
| `checksum` | `[u8; 32]` | BLAKE3 checksum of the entire vector index [src/types/manifest.rs:38](). |
| `compression` | `VectorCompression` | Compression method used for vectors (e.g., `None`, `Pq96`) [src/types/manifest.rs:39](). |

The `VecSegmentDescriptor` contains `SegmentCommon` fields, `vector_count`, `dimension`, and `compression` [src/types/manifest.rs:45-49]().

Sources: [src/types/manifest.rs:34-39](), [src/types/manifest.rs:45-49]()

### Time Index Section

The time index is always present and provides chronological ordering of frames. It's implemented as a B-Tree mapping timestamps to frame IDs. It is described by `TimeIndexManifest` [src/types/manifest.rs:48](). The actual index data is stored in `TimeSegmentDescriptor`s [src/types/manifest.rs:70]().

| Field | Type | Description |
|-------|------|-------------|
| `segments` | `Vec<TimeSegmentDescriptor>` | List of time index segments [src/types/manifest.rs:49](). |
| `entry_count` | `u64` | Total number of entries (timestamp, frame_id pairs) [src/types/manifest.rs:50](). |
| `checksum` | `[u8; 32]` | BLAKE3 checksum of the entire time index [src/types/manifest.rs:51](). |

The `TimeSegmentDescriptor` contains `SegmentCommon` fields and `entry_count` [src/types/manifest.rs:70-74]().

Sources: [src/types/manifest.rs:48-51](), [src/types/manifest.rs:70-74]()

### Temporal Track Section (Optional)

When the `temporal_track` feature is enabled, this section stores temporal mentions and anchors extracted from frames. It is described by `TemporalTrackManifest` [src/types/manifest.rs:75]().

| Field | Type | Description |
|-------|------|-------------|
| `segments` | `Vec<TemporalSegmentDescriptor>` | List of temporal track segments [src/types/manifest.rs:76](). |
| `entry_count` | `u64` | Total number of temporal entries [src/types/manifest.rs:77](). |
| `anchor_count` | `u64` | Total number of temporal anchors [src/types/manifest.rs:78](). |
| `checksum` | `[u8; 32]` | BLAKE3 checksum of the entire temporal track [src/types/manifest.rs:79](). |
| `flags` | `u32` | Flags indicating presence of anchors/mentions [src/types/manifest.rs:80](). |

The `TemporalSegmentDescriptor` contains `SegmentCommon` fields, `entry_count`, `anchor_count`, and `flags` [src/types/manifest.rs:81-86]().

Sources: [src/types/manifest.rs:75-80](), [src/types/manifest.rs:81-86]()

### Sketch Track Section (Optional)

When the `sketch_track` feature is enabled, this section stores simhash sketches for fast candidate generation. It is described by `SketchTrackManifest` [src/types/manifest.rs:87]().

| Field | Type | Description |
|-------|------|-------------|
| `segments` | `Vec<SegmentCommon>` | List of sketch track segments [src/types/manifest.rs:88](). |
| `entry_count` | `u64` | Total number of sketch entries [src/types/manifest.rs:89](). |
| `checksum` | `[u8; 32]` | BLAKE3 checksum of the entire sketch track [src/types/manifest.rs:90](). |

Sources: [src/types/manifest.rs:87-90]()

### Memories Track Section

This section stores `MemoryCard`s, which are structured facts extracted from frames. It is described by `MemoriesTrackManifest` [src/types/manifest.rs:91]().

| Field | Type | Description |
|-------|------|-------------|
| `segments` | `Vec<SegmentCommon>` | List of memories track segments [src/types/manifest.rs:92](). |
| `entry_count` | `u64` | Total number of memory cards [src/types/manifest.rs:93](). |
| `checksum` | `[u8; 32]` | BLAKE3 checksum of the entire memories track [src/types/manifest.rs:94](). |

Sources: [src/types/manifest.rs:91-94]()

### Logic Mesh Section

This section stores the Logic-Mesh, an entity-relationship graph derived from `MemoryCard`s. It is described by `LogicMeshManifest` [src/types/manifest.rs:95]().

| Field | Type | Description |
|-------|------|-------------|
| `segments` | `Vec<SegmentCommon>` | List of logic mesh segments [src/types/manifest.rs:96](). |
| `node_count` | `u64` | Total number of nodes in the graph [src/types/manifest.rs:97](). |
| `edge_count` | `u64` | Total number of edges in the graph [src/types/manifest.rs:98](). |
| `checksum` | `[u8; 32]` | BLAKE3 checksum of the entire logic mesh [src/types/manifest.rs:99](). |

Sources: [src/types/manifest.rs:95-99]()

---

## TOC Footer Section

The Table of Contents (TOC) footer is the last section of the file and serves as the directory for all other sections. It is rewritten atomically on every `commit()` operation, making new data and indexes visible. The `Toc` struct [src/types/manifest.rs:10]() represents the full table of contents.

**TOC Footer Structure Diagram**

```mermaid
graph TB
    subgraph TOC["TOC Footer (End of File)"]
        TocVersion["`toc_version`<br/>8 bytes<br/>Version of TOC format"]
        Segments["`segments`<br/>Variable<br/>List of `SegmentMeta`"]
        Frames["`frames`<br/>Variable<br/>List of `Frame` metadata"]
        Indexes["`indexes`<br/>Variable<br/>`IndexManifests`"]
        TimeIndex["`time_index`<br/>Optional<br/>`TimeIndexManifest`"]
        TemporalTrack["`temporal_track`<br/>Optional<br/>`TemporalTrackManifest`"]
        MemoriesTrack["`memories_track`<br/>Optional<br/>`MemoriesTrackManifest`"]
        LogicMesh["`logic_mesh`<br/>Optional<br/>`LogicMeshManifest`"]
        SketchTrack["`sketch_track`<br/>Optional<br/>`SketchTrackManifest`"]
        SegmentCatalog["`segment_catalog`<br/>Variable<br/>`SegmentCatalog`"]
        TicketRef["`ticket_ref`<br/>Variable<br/>`TicketRef`"]
        MemoryBinding["`memory_binding`<br/>Optional<br/>`MemoryBinding`"]
        ReplayManifest["`replay_manifest`<br/>Optional<br/>`ReplayManifest`"]
        EnrichmentQueue["`enrichment_queue`<br/>Variable<br/>`EnrichmentQueueManifest`"]
        MerkleRoot["`merkle_root`<br/>32 bytes<br/>BLAKE3 Merkle root"]
        TocChecksum["`toc_checksum`<br/>32 bytes<br/>BLAKE3 checksum of TOC"]
        FooterMagic["`FOOTER_MAGIC`<br/>8 bytes<br/>'MV2FOOT!'"]
    end

    TocVersion --> Segments
    Segments --> Frames
    Frames --> Indexes
    Indexes --> TimeIndex
    TimeIndex --> TemporalTrack
    TemporalTrack --> MemoriesTrack
    MemoriesTrack --> LogicMesh
    LogicMesh --> SketchTrack
    SketchTrack --> SegmentCatalog
    SegmentCatalog --> TicketRef
    TicketRef --> MemoryBinding
    MemoryBinding --> ReplayManifest
    ReplayManifest --> EnrichmentQueue
    EnrichmentQueue --> MerkleRoot
    MerkleRoot --> TocChecksum
    TocChecksum --> FooterMagic
```
Sources: [src/toc.rs:9](), [src/types/manifest.rs:10-27](), [src/footer.rs:7]()

### TOC Structure

The `Toc` struct [src/types/manifest.rs:10]() is the central metadata structure. It is serialized using `bincode` [src/toc.rs:1](). The `Toc::decode` and `Toc::decode_lenient` methods handle deserialization, including support for legacy formats [src/toc.rs:113-172]().

| Field | Type | Description |
|-------|------|-------------|
| `toc_version` | `u64` | Version of the TOC format [src/types/manifest.rs:11](). |
| `segments` | `Vec<SegmentMeta>` | List of all data segments [src/types/manifest.rs:12](). |
| `frames` | `Vec<Frame>` | List of all `Frame` metadata [src/types/manifest.rs:13](). |
| `indexes` | `IndexManifests` | Manifests for lexical, vector, and CLIP indexes [src/types/manifest.rs:14](). |
| `time_index` | `Option<TimeIndexManifest>` | Manifest for the time index [src/types/manifest.rs:15](). |
| `temporal_track` | `Option<TemporalTrackManifest>` | Manifest for the temporal track [src/types/manifest.rs:16](). |
| `memories_track` | `Option<MemoriesTrackManifest>` | Manifest for the memories track [src/types/manifest.rs:17](). |
| `logic_mesh` | `Option<LogicMeshManifest>` | Manifest for the logic mesh [src/types/manifest.rs:18](). |
| `sketch_track` | `Option<SketchTrackManifest>` | Manifest for the sketch track [src/types/manifest.rs:19](). |
| `segment_catalog` | `SegmentCatalog` | Catalog of all segments by ID [src/types/manifest.rs:20](). |
| `ticket_ref` | `TicketRef` | Reference to the last applied `Ticket` [src/types/manifest.rs:21](). |
| `memory_binding` | `Option<MemoryBinding>` | Information about memory binding [src/types/manifest.rs:22](). |
| `replay_manifest` | `Option<ReplayManifest>` | Manifest for replay sessions [src/types/manifest.rs:23](). |
| `enrichment_queue` | `EnrichmentQueueManifest` | Queue of pending enrichment tasks [src/types/manifest.rs:24](). |
| `merkle_root` | `[u8; 32]` | BLAKE3 Merkle root of all committed data [src/types/manifest.rs:25](). |
| `toc_checksum` | `[u8; 32]` | BLAKE3 checksum of the serialized `Toc` itself [src/types/manifest.rs:26](). |

After the serialized `Toc` bytes, a `CommitFooter` [src/footer.rs:13]() is appended. This footer contains the length of the TOC, its BLAKE3 hash, and a generation number, ending with the `FOOTER_MAGIC` bytes `MV2FOOT!` [src/footer.rs:7](). The `CommitFooter::encode` and `CommitFooter::decode` methods handle its serialization [src/footer.rs:22-55]().

Sources: [src/footer.rs:7](), [src/footer.rs:13](), [src/footer.rs:22-55](), [src/toc.rs:1](), [src/toc.rs:9](), [src/toc.rs:113-172](), [src/types/manifest.rs:10-27]()

### Atomic TOC Update

When a `commit()` is called, the update sequence is:

1. Flush WAL entries to new data segment blocks.
2. Rebuild indexes (Lex, Vec, Time, etc.) from updated data segments.
3. Write new sections to the end of the file.
4. Calculate checksums for all modified sections.
5. Serialize the new `Toc` struct and its `CommitFooter`.
6. Write the new TOC footer with updated offsets to the end of the file.
7. `fsync()` to ensure TOC is durably written.
8. Truncate old sections (optional, during compaction).

The TOC is always written atomically. If a crash occurs mid-write, the `find_last_valid_footer` function [src/footer.rs:76]() can locate the previous valid TOC, and the partially written data is ignored on next open.

Sources: [src/footer.rs:76]()

---

## File Growth and Offset Calculation

As the `.mv2` file grows, new sections are always appended. The TOC footer moves to the end of the file on each commit. This diagram shows how offsets are calculated:

**File Growth Over Time**

```mermaid
graph LR
    subgraph T0["Time T0: Initial File"]
        H0["Header<br/>0-4KB"]
        W0["WAL<br/>4KB-1MB"]
        D0["Data Seg 1<br/>1MB-2MB"]
        T0TOC["TOC<br/>2MB-2MB+FOOTER_SIZE"]
    end

    subgraph T1["Time T1: After First Commit"]
        H1["Header<br/>0-4KB"]
        W1["WAL<br/>4KB-1MB"]
        D1["Data Seg 1<br/>1MB-2MB"]
        D1a["Data Seg 2<br/>2MB-3MB"]
        L1["Lex Index<br/>3MB-3.5MB"]
        T1TOC["TOC<br/>3.5MB-3.5MB+FOOTER_SIZE"]
    end

    subgraph T2["Time T2: After More Writes"]
        H2["Header<br/>0-4KB"]
        W2["WAL<br/>4KB-1MB"]
        D2["Data Seg 1<br/>1MB-2MB"]
        D2a["Data Seg 2<br/>2MB-3MB"]
        D2b["Data Seg 3<br/>3.5MB-4.5MB"]
        L2["Lex Index<br/>4.5MB-5MB"]
        V2["Vec Index<br/>5MB-6MB"]
        Ti2["Time Index<br/>6MB-6.1MB"]
        T2TOC["TOC<br/>6.1MB-6.1MB+FOOTER_SIZE"]
    end
```
Sources: [src/footer.rs:10]()

### Offset Calculation Logic

To read a specific section, the reader:

1. Seeks to end of file.
2. Reads bytes from the end of the file to locate the `FOOTER_MAGIC` [src/footer.rs:7](). `find_last_valid_footer` [src/footer.rs:76]() performs this scan.
3. Parses the `CommitFooter` [src/footer.rs:13]() and then the `Toc` [src/types/manifest.rs:10]() using `Toc::decode` [src/toc.rs:113]().
4. Uses the `offset` and `length` fields within the `SegmentMeta` [src/types/manifest.rs:54-55]() or other manifest structs to seek directly to the desired section.
5. Reads section data and validates checksums using `checksum` fields [src/types/manifest.rs:58]().

This design allows the file format to evolve without breaking older readers. Unknown section types are simply skipped.

Sources: [src/footer.rs:7](), [src/footer.rs:13](), [src/footer.rs:76](), [src/toc.rs:113](), [src/types/manifest.rs:10](), [src/types/manifest.rs:54-55](), [src/types/manifest.rs:58]()

---

## File Format Version Evolution

The header's `version` field [src/types/manifest.rs:10]() and `SPEC_MAJOR`/`SPEC_MINOR` bytes [src/constants.rs:14-16]() allow backward-compatible evolution.

| Version | Changes |
|---------|---------|
| **2.0** | Initial version with core features. |
| **2.0.105** | Added `memories_track` and `logic_mesh` to `Toc`. `LegacyTocV1` [src/toc.rs:24]() is used for compatibility. |
| **2.0.116** | Added `replay_manifest` to `Toc`. `LegacyTocV2` [src/toc.rs:39]() is used for compatibility. |
| **Current** | Supports all described sections, including `sketch_track` and `enrichment_queue`. |

Readers check the major version. If it exceeds the supported version, the file is rejected. Minor version differences are handled gracefully by ignoring unknown section types in the TOC. The `Toc::decode` function handles these legacy formats [src/toc.rs:113-172]().

Sources: [src/constants.rs:14-16](), [src/toc.rs:24](), [src/toc.rs:39](), [src/toc.rs:113-172](), [src/types/manifest.rs:10]()

---

## Encryption Variant (.mv2e)

When encryption is enabled, files use the `.mv2e` extension. The header contains additional fields for encryption metadata. All sections after the header (WAL, Data, Indexes) are encrypted. The TOC footer is also encrypted but includes a plaintext `FOOTER_MAGIC` marker [src/footer.rs:7]() to locate it.

Sources: [src/footer.rs:7]()

---

## Summary

The `.mv2` file format is a carefully designed single-file structure that balances simplicity, performance, and crash safety. Key design principles:

- **Fixed header** for fast identification and version checking.
- **Embedded WAL** for crash recovery without external files, managed by `EmbeddedWal` [src/io/wal.rs:28]().
- **Append-only data segments** for immutability and time-travel, described by `SegmentMeta` [src/types/manifest.rs:50]().
- **Feature-gated indexes** for flexible capability selection, referenced by `IndexManifests` [src/types/manifest.rs:29]().
- **Atomic TOC updates** for consistency guarantees, handled by `Toc` [src/types/manifest.rs:10]() and `CommitFooter` [src/footer.rs:13]().
- **No sidecar files** for true portability.

This structure enables Memvid to provide database-like guarantees while remaining a single portable file that can be versioned, backed up, and shared like any document.

Sources: [src/footer.rs:13](), [src/io/wal.rs:28](), [src/types/manifest.rs:10](), [src/types/manifest.rs:29](), [src/types/manifest.rs:50]()

---

# Page: Search Indexes

# Search Indexes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benches/vec_search_benchmark.rs](benches/vec_search_benchmark.rs)
- [src/io/manifest_wal.rs](src/io/manifest_wal.rs)
- [src/io/time_index.rs](src/io/time_index.rs)
- [src/memvid/search/fallback.rs](src/memvid/search/fallback.rs)
- [src/memvid/search/mod.rs](src/memvid/search/mod.rs)
- [src/memvid/search/tantivy.rs](src/memvid/search/tantivy.rs)
- [src/memvid/ticket.rs](src/memvid/ticket.rs)
- [src/search/tantivy/util.rs](src/search/tantivy/util.rs)
- [src/tests_lex_flag.rs](src/tests_lex_flag.rs)
- [src/types/frame.rs](src/types/frame.rs)
- [src/types/memories_track.rs](src/types/memories_track.rs)
- [src/types/sketch_track.rs](src/types/sketch_track.rs)
- [src/vec.rs](src/vec.rs)
- [tests/single_file.rs](tests/single_file.rs)

</details>



This page documents the architecture of Memvid's search indexes, which provide multiple retrieval modalities: lexical (BM25), vector similarity (HNSW), visual (CLIP), and temporal. For information about the search API and query processing, see [RAG and Ask System](). For details on embedding generation, see [Embedding Systems]().

---

## Overview

Memvid maintains four distinct index types, each optimized for a specific retrieval pattern. All indexes are stored as **segments** within the single `.mv2` file and are lazily loaded on first use.

| Index Type | Engine | Dimensions | Use Case | Feature Flag |
|------------|--------|------------|----------|--------------|
| **Lex** | Tantivy BM25 | N/A | Keyword search, boolean queries | `lex` (default) |
| **Vec** | HNSW / Brute-force | 384-3072 | Semantic similarity search | `vec` |
| **CLIP** | HNSW (visual) | 512 | Text-to-image / image-to-image search | `clip` |
| **Time** | B-Tree sorted | N/A | Chronological ordering, date filters | Always enabled |

**Sources:** [README.md:146-159](), [Cargo.toml:99-134]()

---

## Index Storage Model

All indexes use a **segment-based storage** architecture where index data is stored in the `.mv2` file's **index region** with byte offsets tracked in the **TOC (Table of Contents)**.

### Segment-Based Architecture

```mermaid
graph TB
    subgraph ".mv2 File Structure"
        Header["Header (512 bytes)"]
        WAL["Embedded WAL"]
        DataRegion["Data Region<br/>(Frame Payloads)"]
        IndexRegion["Index Region"]
        TOC["TOC/Footer"]
    end
    
    subgraph "Index Region Layout"
        LexSegs["Lex Segments<br/>Tantivy files"]
        VecSegs["Vec Segments<br/>HNSW graphs"]
        ClipSegs["CLIP Segments<br/>Visual vectors"]
        TimeSegs["Time Segments<br/>Sorted entries"]
    end
    
    subgraph "TOC Manifests"
        LexManifest["LexIndexManifest<br/>bytes_offset<br/>bytes_length<br/>doc_count"]
        VecManifest["VecIndexManifest<br/>bytes_offset<br/>dimension<br/>vector_count"]
        ClipManifest["ClipIndexManifest<br/>bytes_offset<br/>dimension: 512"]
        TimeManifest["TimeIndexManifest<br/>bytes_offset<br/>entry_count"]
    end
    
    IndexRegion --> LexSegs
    IndexRegion --> VecSegs
    IndexRegion --> ClipSegs
    IndexRegion --> TimeSegs
    
    TOC --> LexManifest
    TOC --> VecManifest
    TOC --> ClipManifest
    TOC --> TimeManifest
    
    LexManifest -.points to.-> LexSegs
    VecManifest -.points to.-> VecSegs
    ClipManifest -.points to.-> ClipSegs
    TimeManifest -.points to.-> TimeSegs
```

**Sources:** [src/memvid/mutation.rs:498-564](), [src/types/toc.rs]()

---

## Lexical (Lex) Index

The Lex index provides **BM25-ranked full-text search** using Tantivy as the primary engine, with an embedded segment format as fallback for environments where Tantivy is unavailable.

### Dual-Engine Architecture

```mermaid
graph LR
    subgraph "Search Request"
        Query["query: 'artificial intelligence'"]
    end
    
    subgraph "Lex Routing"
        TantivyAvail{Tantivy<br/>Available?}
        Query --> TantivyAvail
    end
    
    subgraph "Tantivy Path"
        TantivyEngine["TantivyEngine<br/>tantivy::Index"]
        TantivySearch["BM25 Ranking<br/>Snippet Generation"]
        TantivyEngine --> TantivySearch
    end
    
    subgraph "Embedded Path"
        EmbeddedLex["EmbeddedLexSegment<br/>BTreeMap<String, PostingList>"]
        BruteMatch["Brute-force Matching<br/>TF-IDF Scoring"]
        EmbeddedLex --> BruteMatch
    end
    
    TantivyAvail -->|Yes| TantivyEngine
    TantivyAvail -->|No| EmbeddedLex
    
    TantivySearch --> Results["SearchResponse"]
    BruteMatch --> Results
```

**Sources:** [src/memvid/search/tantivy.rs:22-377](), [src/memvid/search/fallback.rs:17-265]()

### Tantivy Engine

The primary Lex engine uses **Tantivy** with a custom tokenizer and schema optimized for Memvid's frame-based content model.

**Key Components:**
- `TantivyEngine`: Wrapper around `tantivy::Index` with temp directory management [src/search/tantivy/engine.rs:15-29]()
- **Schema**: 7 fields - `content`, `tags`, `labels`, `track`, `timestamp`, `uri`, `frame_id` [src/search/tantivy/schema.rs]()
- **Custom Tokenizer**: `memvid_default` with stemming and lowercase normalization [src/search/tantivy/schema.rs:22-48]()

**Lifecycle:**

1. **Initialization**: `init_tantivy()` creates temp directory and index [src/memvid/search/mod.rs:55]()
2. **Indexing**: Frames added via `add_frame()` during commit [src/search/tantivy/engine.rs:161-188]()
3. **Snapshot**: `capture_snapshot()` serializes segments to bytes [src/search/tantivy/engine.rs:213-266]()
4. **Persistence**: Segments written to `.mv2` file's index region [src/memvid/mutation.rs:1255-1287]()
5. **Restoration**: `restore_from_snapshot()` recreates Tantivy index from bytes [src/search/tantivy/engine.rs:268-330]()

**Storage Format:**

```
TantivySnapshot:
  doc_count: u64
  checksum: [u8; 32]
  segments: Vec<TantivySegmentBlob>
    - path: String (e.g., "_0.fast", "_0.store")
    - bytes: Vec<u8>
    - checksum: [u8; 32]
```

**Sources:** [src/search/tantivy/engine.rs:40-51](), [src/search/tantivy/schema.rs:6-20]()

### Embedded Lex Segments

The fallback path uses `EmbeddedLexSegment`, a pure-Rust inverted index stored directly in the `.mv2` file without requiring Tantivy.

**Data Structure:**

```rust
EmbeddedLexSegment {
    postings: BTreeMap<String, PostingList>,
    documents: Vec<LexDocument>,
    generation: u64,
}

PostingList {
    term: String,
    documents: Vec<(FrameId, Vec<usize>)>, // (frame_id, positions)
}
```

**Search Algorithm:**
1. Tokenize query → lowercase terms
2. Lookup each term in `postings` map
3. Intersect posting lists (for AND queries)
4. Score by term frequency
5. Generate snippets from position data

**Sources:** [src/lex.rs:40-100]()

---

## Vector (Vec) Index

The Vec index provides **cosine similarity search** over text embeddings, automatically switching between **HNSW** (for large indexes) and **brute-force** (for small indexes).

### Adaptive Index Strategy

```mermaid
graph TB
    subgraph "VecIndexBuilder"
        Docs["documents: Vec<VecDocument><br/>frame_id + embedding"]
        Count{vector_count<br/>>= HNSW_THRESHOLD (1000)?}
        Docs --> Count
    end
    
    subgraph "HNSW Path"
        BuildHNSW["HnswVecIndex::build()<br/>M=12, ef_construction=200"]
        HNSWSearch["HNSW Search<br/>Log(n) complexity"]
        BuildHNSW --> HNSWSearch
    end
    
    subgraph "Brute-Force Path"
        BruteStore["Uncompressed<br/>Vec<VecDocument>"]
        BruteSearch["Brute-force Search<br/>O(n) complexity"]
        BruteStore --> BruteSearch
    end
    
    Count -->|Yes| BuildHNSW
    Count -->|No| BruteStore
    
    HNSWSearch --> Artifact["VecIndexArtifact<br/>bytes + checksum"]
    BruteSearch --> Artifact
```

**Sources:** [src/vec.rs:22-115](), [benches/vec_search_benchmark.rs:16-145]()

### HNSW Configuration

When the vector count exceeds `HNSW_THRESHOLD` (1000), the builder constructs an **HNSW graph** for logarithmic search complexity. [src/vec.rs:59-61]()

**Parameters:**
- `M = 12`: Maximum connections per layer [src/vec.rs:247]()
- `ef_construction = 200`: Build-time exploration factor [src/vec.rs:248]()
- **Distance metric**: Cosine similarity (converted to L2 via normalization) [src/vec.rs:232-290]()

**Fixed-Point Scaling:**
HNSW requires unsigned integer distances, so f32 cosine distances are scaled by `HNSW_DISTANCE_SCALE` (100,000.0) for 1e-5 precision [src/vec.rs:24-28]().

```rust
// Distance conversion
let scaled = (cosine_distance * HNSW_DISTANCE_SCALE) as u32;
```

**Sources:** [src/vec.rs:232-290]()

### Vector Compression (Product Quantization)

For large vector indexes (>100 vectors), Memvid supports **Product Quantization (PQ)** to reduce storage size by ~96% with minimal accuracy loss.

**Compression Options:**

| Mode | Codebooks | Bits/Vector | Compression Ratio | Use Case |
|------|-----------|-------------|-------------------|----------|
| `None` | 0 | 32 × dim | 1× (baseline) | Small indexes (<1000 vectors) |
| `Pq96` | 96 codebooks | 768 bits | ~50× for 384-dim | Large indexes (>10k vectors) |

**How It Works:**
1. Split each dimension into 96 subspaces (4 dims each for 384-dim vectors)
2. K-means cluster each subspace into 256 centroids
3. Store centroid indices (1 byte) instead of original floats (4 bytes)
4. At search time, compute distances using pre-computed centroid distances

**Sources:** [src/vec_pq.rs:1-500]()

### Vector Search Flow

```mermaid
graph LR
    subgraph "Search Request"
        QueryEmbed["query_embedding: &[f32]"]
    end
    
    subgraph "Index Type Check"
        IndexType{Index Type}
        QueryEmbed --> IndexType
    end
    
    subgraph "HNSW Path"
        HNSWGraph["HNSW Graph<br/>searcher.search(query, limit)"]
        HNSWResults["Top-K Results<br/>O(log n) time"]
        HNSWGraph --> HNSWResults
    end
    
    subgraph "Brute-Force Path"
        ComputeDist["Compute Distances<br/>for all vectors"]
        SortResults["Sort by Distance"]
        ComputeDist --> SortResults
    end
    
    subgraph "PQ Path"
        PQDistances["Asymmetric Distance<br/>using codebooks"]
        PQTopK["Top-K via Heap"]
        PQDistances --> PQTopK
    end
    
    IndexType -->|Hnsw| HNSWGraph
    IndexType -->|Uncompressed| ComputeDist
    IndexType -->|Compressed| PQDistances
    
    HNSWResults --> Output["Vec<VecSearchHit>"]
    SortResults --> Output
    PQTopK --> Output
```

**Sources:** [src/vec.rs:232-346]()

---

## CLIP Index

The CLIP index enables **text-to-image** and **image-to-image** semantic search using visual embeddings. Unlike text Vec embeddings (which vary by model), CLIP embeddings are **fixed at 512 dimensions** (MobileCLIP-S2).

### CLIP Architecture

```mermaid
graph TB
    subgraph "Image Ingestion"
        ImageFile["Image File<br/>(PDF page, standalone image)"]
        ClipModel["ClipModel<br/>(MobileCLIP-S2)"]
        VisualEmbed["Visual Embedding<br/>[f32; 512]"]
        ImageFile --> ClipModel
        ClipModel --> VisualEmbed
    end
    
    subgraph "CLIP Index"
        ClipIdx["ClipIndex<br/>documents: Vec<ClipDocument>"]
        ClipDoc["ClipDocument<br/>frame_id: u64<br/>page: Option<u32><br/>embedding: Vec<f32>"]
        VisualEmbed --> ClipDoc
        ClipDoc --> ClipIdx
    end
    
    subgraph "Search Modes"
        TextQuery["Text Query<br/>'red sports car'"]
        ImageQuery["Image Query<br/>(another image)"]
        
        TextEmbed["ClipModel.encode_text()<br/>[f32; 512]"]
        ImageEmbed["ClipModel.encode_image()<br/>[f32; 512]"]
        
        TextQuery --> TextEmbed
        ImageQuery --> ImageEmbed
    end
    
    TextEmbed --> Search["ClipIndex.search()"]
    ImageEmbed --> Search
    ClipIdx --> Search
    
    Search --> Results["Vec<ClipSearchHit><br/>frame_id + page + score"]
```

**Sources:** [src/clip.rs:1-300](), [src/memvid/search/api.rs:172-259]()

### CLIP Storage Format

`ClipDocument` stores the frame ID, optional page number (for multi-page documents like PDFs), and the 512-dimensional embedding.
```rust
pub struct ClipDocument {
    pub frame_id: u64,
    pub page: Option<u32>,      // For PDF page images
    pub embedding: Vec<f32>,    // Always 512-dim
}
```

`ClipIndex` stores all visual embeddings in a flat `Vec<ClipDocument>`. Search performs brute-force cosine similarity, which is efficient for typical image counts. Page numbers enable precise targeting of multi-page PDFs.

`ClipIndexManifest` tracks metadata about the CLIP index.
```rust
pub struct ClipIndexManifest {
    pub bytes_offset: u64,
    pub bytes_length: u64,
    pub vector_count: u64,
    pub dimension: u32,         // Always 512
    pub checksum: [u8; 32],
    pub model_name: String,     // "mobileclip-s2"
}
```

**Sources:** [src/clip.rs:13-50]()

---

## Time Index

The Time index provides **chronological ordering** and **date range filtering** for all frames. It's always enabled and rebuilt on every commit.

### Time Index Structure

```mermaid
graph LR
    subgraph "Time Index"
        Entries["Vec<TimeIndexEntry><br/>sorted by timestamp"]
    end
    
    subgraph "TimeIndexEntry"
        FrameId["frame_id: u64"]
        Timestamp["timestamp: i64<br/>(Unix epoch)"]
    end
    
    Entries --> FrameId
    Entries --> Timestamp
    
    subgraph "Date Range Query"
        RangeQuery["(start: i64, end: i64)"]
        BinarySearch["Binary Search<br/>O(log n)"]
        RangeQuery --> BinarySearch
        Entries --> BinarySearch
        BinarySearch --> MatchingIds["Vec<FrameId>"]
    end
```

**Data Structure:**
`TimeIndexEntry` stores the `frame_id` and `timestamp`. Entries are sorted by `(timestamp, frame_id)` before writing to ensure deterministic ordering and efficient range queries. [src/io/time_index.rs:33]()
```rust
pub struct TimeIndexEntry {
    pub timestamp: i64,
    pub frame_id: u64,
}

pub struct TimeIndexManifest {
    pub bytes_offset: u64,
    pub bytes_length: u64,
    pub entry_count: u64,
    pub checksum: [u8; 32],
}
```

**Usage:**
- Powers date range filters in search queries [src/memvid/search/mod.rs:86-112]()
- Enables `timeline()` API for chronological frame retrieval [src/memvid/timeline.rs]()
- Used by Temporal Track for anchor-relative queries [src/types/frame.rs:29-31]()

**Sources:** [src/io/time_index.rs:10-25](), [src/types/time_index.rs:1-50]()

---

## Index Lifecycle

### Enabling Indexes

Indexes must be explicitly enabled before use. Enabling creates an **empty manifest** in the TOC so the flag persists across sessions.

```mermaid
graph TB
    subgraph "Enable Lex"
        EnableLex["enable_lex()"]
        LexFlag["memvid.lex_enabled = true"]
        LexManifest["memvid.toc.indexes.lex = Some(empty)"]
        InitTantivy["memvid.init_tantivy()"]
        
        EnableLex --> LexFlag
        LexFlag --> LexManifest
        LexFlag --> InitTantivy
    end
    
    subgraph "Enable Vec"
        EnableVec["enable_vec()"]
        VecFlag["memvid.vec_enabled = true"]
        VecManifest["memvid.toc.indexes.vec = Some(empty)"]
        
        EnableVec --> VecFlag
        VecFlag --> VecManifest
    end
    
    subgraph "Enable CLIP"
        EnableClip["enable_clip()"]
        ClipFlag["memvid.clip_enabled = true"]
        ClipManifest["memvid.toc.indexes.clip = Some(empty)"]
        
        EnableClip --> ClipFlag
        ClipFlag --> ClipManifest
    end
    
    LexManifest --> Commit["memvid.commit()"]
    VecManifest --> Commit
    ClipManifest --> Commit
    
    Commit --> Persist["Persist TOC to .mv2"]
```

**Empty Manifest Properties:**
- `bytes_offset = data_end` (no data yet)
- `bytes_length = 0`
- `checksum = SHA256("")` (hash of empty data)
- Ensures flag persists even before first indexing

**Sources:** [src/memvid/search/api.rs:19-105]()

### Building Indexes

Indexes are built during `commit()` after frame mutations have been applied.

**Build Sequence:**
1. **Collect Frames**: Gather all active frames from TOC
2. **Build Lex**: 
   - Add frames to Tantivy engine [src/search/tantivy/engine.rs:161-188]()
   - Capture snapshot to bytes [src/search/tantivy/engine.rs:213-266]()
3. **Build Vec**:
   - Collect embeddings from frames
   - Use `VecIndexBuilder` to construct HNSW/brute-force [src/vec.rs:37-115]()
4. **Build Time**:
   - Create sorted `TimeIndexEntry` array [src/io/time_index.rs:28-33]()
5. **Write Segments**:
   - Append index bytes to file [src/memvid/mutation.rs:1200-1300]()
   - Update TOC manifests with offsets [src/memvid/mutation.rs:1330-1380]()

**Sources:** [src/memvid/mutation.rs:1140-1400]()

### Loading Indexes (Lazy)

Indexes are **lazily loaded** on first search to minimize memory usage for read-only operations.

```mermaid
graph LR
    subgraph "Search Request"
        SearchCall["memvid.search()"]
    end
    
    subgraph "Lazy Load Check"
        IndexLoaded{Index<br/>Loaded?}
        SearchCall --> IndexLoaded
    end
    
    subgraph "Load Path"
        ReadManifest["Read Manifest<br/>from TOC"]
        ReadBytes["Read Bytes<br/>from .mv2 file"]
        Decode["Decode Index<br/>(bincode)"]
        
        ReadManifest --> ReadBytes
        ReadBytes --> Decode
    end
    
    subgraph "Search Path"
        DoSearch["Execute Search"]
    end
    
    IndexLoaded -->|No| ReadManifest
    IndexLoaded -->|Yes| DoSearch
    Decode --> DoSearch
```

**Implementation:**
- `ensure_lex_index()` [src/memvid/lifecycle.rs:600-650]()
- `ensure_vec_index()` [src/memvid/lifecycle.rs:700-750]()
- `ensure_clip_index()` [src/memvid/search/api.rs:262-267]()

**Sources:** [src/memvid/lifecycle.rs:600-800]()

---

## Segment Catalog

The `SegmentCatalog` in the TOC tracks all index segments with their byte offsets and checksums, enabling parallel index loading and incremental updates. [src/types/toc.rs:100-105]()

### SegmentCatalog Structure

```mermaid
graph TB
    subgraph "SegmentCatalog"
        LexSegs["lex_segments: Vec<LexSegmentDescriptor>"]
        VecSegs["vec_segments: Vec<VecSegmentDescriptor>"]
        TimeSegs["time_segments: Vec<TimeSegmentDescriptor>"]
        TantivySegs["tantivy_segments: Vec<TantivySegmentDescriptor>"]
        ClipSegs["clip_segments: Vec<ClipSegmentDescriptor>"]
    end
    
    subgraph "Segment Descriptor"
        Common["SegmentCommon<br/>bytes_offset: u64<br/>bytes_length: u64<br/>checksum: [u8; 32]"]
        Kind["SegmentKind<br/>(Lex | Vec | Time | etc.)"]
        Stats["SegmentStats<br/>doc_count, build_time"]
    end
    
    LexSegs --> Common
    VecSegs --> Common
    TimeSegs --> Common
    TantivySegs --> Common
    ClipSegs --> Common
    
    Common --> Kind
    Common --> Stats
```

**Segment Descriptor Example:**
```rust
pub struct VecSegmentDescriptor {
    pub common: SegmentCommon,
    pub dimension: u32,
    pub vector_count: u64,
    pub compression_mode: VectorCompression,
}

pub struct SegmentCommon {
    pub bytes_offset: u64,
    pub bytes_length: u64,
    pub checksum: [u8; 32],
    pub generation: u64,
}
```

**Benefits:**
- **Parallel Loading**: Segments can be loaded concurrently [src/memvid/builder.rs]()
- **Incremental Updates**: Only changed segments need rebuilding
- **Integrity Checking**: Checksums detect corruption
- **Offset Tracking**: Fast random access without scanning

**Sources:** [src/types/segment.rs:1-150]()

---

## Index Persistence Format

All indexes are serialized using **bincode** with fixed-int encoding and little-endian byte order for deterministic serialization. [src/vec.rs:13-17]()

**Serialization Config:**
```rust
fn vec_config() -> impl bincode::config::Config {
    bincode::config::standard()
        .with_fixed_int_encoding()
        .with_little_endian()
}
```

**Decode Limits:**
```rust
const VEC_DECODE_LIMIT: usize = crate::MAX_INDEX_BYTES as usize; // Safety limit
```

**On-Disk Layout:**
```
[Index Region in .mv2]
  ├─ Lex Segments (Tantivy blobs)
  ├─ Vec Segments (HNSW graphs)
  ├─ CLIP Segments (Visual vectors)
  └─ Time Segments (Sorted entries)

[TOC/Footer]
  ├─ LexIndexManifest → points to Lex bytes
  ├─ VecIndexManifest → points to Vec bytes
  ├─ ClipIndexManifest → points to CLIP bytes
  └─ TimeIndexManifest → points to Time bytes
```

**Sources:** [src/vec.rs:13-20](), [src/memvid/mutation.rs:498-564]()

---

## Performance Characteristics

| Index Type | Build Time | Search Time | Memory Usage | Disk Usage |
|------------|-----------|-------------|--------------|------------|
| **Lex (Tantivy)** | O(n log n) | O(log n) | ~50MB RAM | ~2-5× text size |
| **Lex (Embedded)** | O(n) | O(n) | ~3× text size | ~3× text size |
| **Vec (HNSW)** | O(n log n) | O(log n) | ~4 bytes/dim/vector | ~4 bytes/dim/vector |
| **Vec (Brute)** | O(n) | O(n) | ~4 bytes/dim/vector | ~4 bytes/dim/vector |
| **Vec (PQ)** | O(n) | O(n) | ~1 byte/dim/vector | ~1 byte/dim/vector |
| **CLIP** | O(n) | O(n) | 2KB/image | 2KB/image |
| **Time** | O(n log n) | O(log n) | 16 bytes/frame | 16 bytes/frame |

**Notes:**
- HNSW threshold of 1000 vectors balances build cost vs. search performance [src/vec.rs:23]()
- Tantivy uses ~50MB writer buffer [src/search/tantivy/engine.rs:115]()
- PQ compression achieves ~96% size reduction with <1% accuracy loss

**Sources:** [benches/vec_search_benchmark.rs:1-145](), [src/vec.rs:22-28]()

---

# Page: Write-Ahead Log and Crash Safety

# Write-Ahead Log and Crash Safety

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [examples/text_embed_cache_bench.rs](examples/text_embed_cache_bench.rs)
- [examples/text_embedding.rs](examples/text_embedding.rs)
- [src/graph_search.rs](src/graph_search.rs)
- [src/io/wal.rs](src/io/wal.rs)
- [src/memvid/frame.rs](src/memvid/frame.rs)
- [src/memvid/mutation.rs](src/memvid/mutation.rs)
- [src/replay/engine.rs](src/replay/engine.rs)
- [src/search/tantivy/engine.rs](src/search/tantivy/engine.rs)
- [src/types/embedding.rs](src/types/embedding.rs)
- [src/types/options.rs](src/types/options.rs)
- [tests/crash_recovery.rs](tests/crash_recovery.rs)
- [tests/doctor_recovery.rs](tests/doctor_recovery.rs)
- [tests/mutation.rs](tests/mutation.rs)

</details>



This document describes the embedded Write-Ahead Log (WAL) implementation in Memvid and the crash recovery mechanisms that ensure data durability. The WAL enables atomic commits, crash safety, and efficient batch ingestion without requiring external transaction logs or sidecar files.

For information about the overall file structure where the WAL resides, see [Internal File Structure](#5.1). For details on the commit process that materializes WAL entries into indexes, see [Search Indexes](#5.2). For recovery after corruption, see [Doctor and Repair System](#5.7).

---

## Overview and Design Goals

The embedded WAL in Memvid serves three primary purposes:

1. **Crash Safety** - Uncommitted writes survive process crashes and are automatically replayed on next open
2. **Atomic Commits** - All mutations within a transaction either fully succeed or fully fail
3. **Batch Performance** - High-throughput ingestion can defer fsync until batch completion

Unlike traditional database WALs that use separate files, Memvid's WAL is embedded directly within the `.mv2` file between the header and the data region. This eliminates sidecar files and ensures the memory remains a true single-file artifact.

Sources: [src/memvid/mutation.rs:1-9]()

---

## WAL Architecture

### File Layout

The WAL region occupies a fixed position in the `.mv2` file, starting at offset `WAL_OFFSET` (512 bytes, immediately after the 512-byte header). The region size is dynamic and tracked in the header's `wal_size` field.

```mermaid
graph TB
    subgraph ".mv2 File Structure"
        H["Header (512 bytes)<br/>wal_offset: 512<br/>wal_size: dynamic<br/>wal_checkpoint_pos: u64<br/>wal_sequence: u64"]
        WAL["Embedded WAL Region<br/>(1MB - 64MB dynamic)"]
        Data["Payload Data Region<br/>(compressed frames)"]
        Indexes["Index Region<br/>(Lex, Vec, Time)"]
        TOC["TOC/Footer"]
        
        H --> WAL
        WAL --> Data
        Data --> Indexes
        Indexes --> TOC
    end
    
    subgraph "WAL Internal Structure"
        Entry1["WalRecord Entry 1<br/>48-byte header + payload"]
        Entry2["WalRecord Entry 2<br/>48-byte header + payload"]
        EntryN["WalRecord Entry N<br/>48-byte header + payload"]
        Free["Free Space"]
        
        Entry1 --> Entry2
        Entry2 --> EntryN
        EntryN --> Free
    end
    
    WAL -.contains.-> Entry1
```

**Diagram: Embedded WAL Position in .mv2 File**

Sources: [src/memvid/mutation.rs:76]()

### Header Fields

The file header tracks WAL state across four critical fields:

| Field | Type | Purpose |
|-------|------|---------|
| `wal_offset` | `u64` | Byte offset where WAL region begins (always 512) |
| `wal_size` | `u64` | Total size of WAL region in bytes (grows as needed) |
| `wal_checkpoint_pos` | `u64` | Offset within WAL where committed entries end |
| `wal_sequence` | `u64` | Monotonically increasing sequence number for entries |

When `wal_checkpoint_pos` < total written bytes in the WAL, there are pending uncommitted records that will be replayed on next open.

Sources: [src/types/mod.rs:100-103]()

---

## WAL Entry Structure

Each WAL entry consists of a fixed 48-byte header followed by a variable-length payload:

```mermaid
graph LR
    subgraph "WalRecord Structure"
        Header["Header (48 bytes)<br/>- sequence: u64<br/>- payload_len: u32<br/>- checksum: [u8; 32]"]
        Payload["Payload (variable)<br/>Serialized frame data<br/>+ metadata"]
    end
    
    Header --> Payload
```

**Diagram: WalRecord Binary Layout**

The 48-byte header size is defined as `WAL_ENTRY_HEADER_SIZE` constant and is used throughout the codebase for offset calculations.

Sources: [src/memvid/mutation.rs:76](), [src/io/wal.rs:11]()

---

## Write Path: Appending to WAL

### Normal Ingestion Flow

The write path follows a consistent pattern across all mutation operations:

```mermaid
graph TB
    Start["Memvid::put_bytes()<br/>Memvid::put_bytes_with_options()"]
    Extract["ReaderRegistry::read_document()<br/>Document extraction"]
    Chunk["plan_document_chunks()<br/>plan_text_chunks()<br/>Smart chunking"]
    Serialize["bincode::encode_to_vec()<br/>Serialize frame data<br/>+ metadata to bytes"]
    Append["Memvid::append_wal_entry(payload)"]
    
    Grow{"WAL<br/>full?"}
    GrowWal["Memvid::grow_wal_region()<br/>Double WAL size"]
    WriteEntry["EmbeddedWal::append_entry()<br/>Write to WAL region"]
    UpdateSeq["Increment wal_sequence<br/>pending_frame_inserts++"]
    
    Start --> Extract
    Extract --> Chunk
    Chunk --> Serialize
    Serialize --> Append
    Append --> Grow
    Grow -->|Yes| GrowWal
    Grow -->|No| WriteEntry
    GrowWal --> WriteEntry
    WriteEntry --> UpdateSeq
```

**Diagram: Write Path from put_bytes to WAL Entry**

Sources: [src/memvid/mutation.rs:319-410](), [src/memvid/mutation.rs:570-588]()

### Handling WAL Full Condition

When the WAL region cannot accommodate a new entry, the system automatically grows the region by doubling its size:

```mermaid
graph TB
    AppendEntry["Memvid::append_wal_entry(payload)"]
    TryAppend["EmbeddedWal::append_entry(payload)"]
    Check{"Error:<br/>WAL full?"}
    
    CalcRequired["required = ENTRY_HEADER_SIZE<br/>+ payload.len()"]
    CalcNewSize["new_size = wal_size * 2<br/>while new_size <= required"]
    
    Shift["Memvid::shift_data_for_wal_growth(delta)<br/>Move data region forward"]
    UpdateOffsets["Memvid::adjust_offsets_after_wal_growth(delta)<br/>Update all frame/segment pointers"]
    PersistHeader["HeaderCodec::encode_to_file()<br/>fsync header to disk"]
    Retry["Retry append_entry()"]
    
    AppendEntry --> TryAppend
    TryAppend --> Check
    Check -->|No| Success["Return sequence"]
    Check -->|Yes| CalcRequired
    CalcRequired --> CalcNewSize
    CalcNewSize --> Shift
    Shift --> UpdateOffsets
    UpdateOffsets --> PersistHeader
    PersistHeader --> Retry
    Retry --> TryAppend
```

**Diagram: WAL Growth and Data Region Shifting**

The shift operation moves all payload data, index segments, and the TOC forward by `delta` bytes to make room for the expanded WAL. This is done in 8MB chunks to minimize memory usage.

Sources: [src/memvid/mutation.rs:590-625](), [src/memvid/mutation.rs:627-660]()

---

## Commit Process

### Standard Commit Flow

The `commit()` method materializes pending WAL entries into the persistent file structure:

```mermaid
graph TB
    CommitCall["Memvid::commit()"]
    GetRecords["EmbeddedWal::pending_records()<br/>Fetch uncommitted entries"]
    EmptyCheck{"Records<br/>empty?"}
    
    Staging["CommitStaging::prepare(path)<br/>Create atomic staging file"]
    CopyFile["CommitStaging::copy_from()<br/>Copy current .mv2 to staging<br/>with AtomicWriteFile"]
    SwitchFile["Replace self.file with staging"]
    
    ApplyRecords["Memvid::apply_records()<br/>Materialize to TOC"]
    RebuildIndexes["Memvid::rebuild_indexes()<br/>Lex, Vec, Time indexes"]
    RewriteTOC["Memvid::rewrite_toc_footer()<br/>Persist TOC + checksum"]
    UpdateHeader["Update header fields:<br/>- toc_checksum<br/>- wal_checkpoint_pos"]
    
    AtomicCommit["CommitStaging::commit()<br/>Atomically replace file"]
    Reopen["Reopen file handles<br/>Reset WAL state"]
    
    CommitCall --> GetRecords
    GetRecords --> EmptyCheck
    EmptyCheck -->|Yes| Return["Return (no-op)"]
    EmptyCheck -->|No| Staging
    Staging --> CopyFile
    CopyFile --> SwitchFile
    SwitchFile --> ApplyRecords
    ApplyRecords --> RebuildIndexes
    RebuildIndexes --> RewriteTOC
    RewriteTOC --> UpdateHeader
    UpdateHeader --> AtomicCommit
    AtomicCommit --> Reopen
```

**Diagram: Standard Commit Path with Staging Lock**

The staging lock ensures that if the process crashes during commit, the original file remains intact and uncommitted WAL entries are preserved for replay.

Sources: [src/memvid/mutation.rs:415-496](), [src/memvid/mutation.rs:739-755](), [src/memvid/mutation.rs:923-997]()

### CommitStaging and Atomic Commits

The `CommitStaging` wrapper uses `AtomicWriteFile` to ensure commits are atomic:

```mermaid
graph LR
    Original[".mv2 file<br/>(original)"]
    Staging[".mv2.tmp<br/>(staging copy)"]
    
    Copy["Copy original<br/>to staging"]
    Mutations["Apply mutations<br/>to staging"]
    AtomicRename["atomic rename<br/>.mv2.tmp → .mv2"]
    
    Original --> Copy
    Copy --> Staging
    Staging --> Mutations
    Mutations --> AtomicRename
    AtomicRename --> Original
```

**Diagram: Atomic Commit via Staging File**

If the process crashes before `staging.commit()`, the original `.mv2` file remains unchanged and the staging file is discarded. The WAL entries remain pending and will be replayed on next open.

Sources: [src/memvid/mutation.rs:123-159]()

---

## Recovery Mechanisms

### Automatic WAL Replay on Open

When opening a `.mv2` file, the system automatically detects and replays pending WAL entries:

```mermaid
graph TB
    OpenFile["Memvid::open(path)"]
    ReadHeader["HeaderCodec::read(file)<br/>Parse header fields"]
    ReadTOC["Memvid::read_toc()<br/>Load TOC from footer"]
    OpenWAL["EmbeddedWal::open(file, header)"]
    
    CheckPending["EmbeddedWal::pending_records()?"]
    HasPending{"Pending<br/>records?"}
    
    ApplyRecords["Memvid::apply_records()<br/>Materialize frames to TOC"]
    RebuildIndexes["Memvid::rebuild_indexes()<br/>Reconstruct search indexes"]
    UpdateTOC["Memvid::rewrite_toc_footer()<br/>Persist updated TOC"]
    UpdateHeader["Update header:<br/>- wal_checkpoint_pos<br/>- toc_checksum"]
    Fsync["file.sync_all()<br/>Flush to disk"]
    
    OpenFile --> ReadHeader
    ReadHeader --> ReadTOC
    ReadTOC --> OpenWAL
    OpenWAL --> CheckPending
    CheckPending --> HasPending
    HasPending -->|No| Ready["Memory ready"]
    HasPending -->|Yes| ApplyRecords
    ApplyRecords --> RebuildIndexes
    RebuildIndexes --> UpdateTOC
    UpdateTOC --> UpdateHeader
    UpdateHeader --> Fsync
    Fsync --> Ready
```

**Diagram: WAL Replay During File Open**

Sources: [src/memvid/lifecycle.rs:308-445]()

### Detecting Pending Entries

The WAL determines if replay is needed by comparing the checkpoint position with the actual written data:

```
if header.wal_checkpoint_pos < actual_wal_end_pos {
    // There are uncommitted records - replay needed
    let pending = wal.pending_records()?;
    apply_records(pending)?;
}
```

Sources: [src/memvid/lifecycle.rs:427]()

### WAL Corruption Recovery

The doctor system can recover from WAL corruption by rebuilding a clean WAL:

```mermaid
graph TB
    Corruption["WAL corruption detected<br/>(invalid magic, checksum fail)"]
    
    OpenFile["Open file with exclusive lock"]
    ReadHeader["Read current header"]
    
    ZeroWAL["Zero out entire WAL region<br/>Write 0x00 bytes"]
    ResetState["Reset WAL state in header:<br/>- wal_checkpoint_pos = 0<br/>- wal_sequence = 0"]
    
    WriteHeader["Write repaired header"]
    Fsync["fsync(file)"]
    
    TryOpen["Attempt normal open<br/>Memvid::try_open(path)"]
    Success["Recovery successful<br/>WAL is clean"]
    
    Corruption --> OpenFile
    OpenFile --> ReadHeader
    ReadHeader --> ZeroWAL
    ZeroWAL --> ResetState
    ResetState --> WriteHeader
    WriteHeader --> Fsync
    Fsync --> TryOpen
    TryOpen --> Success
```

**Diagram: WAL Corruption Recovery in Doctor System**

This recovery path sacrifices uncommitted data to restore the file to a consistent state. The TOC remains intact, so all previously committed data is preserved.

Sources: [tests/crash_recovery.rs:33-48](), [tests/crash_recovery.rs:8-62]()

---

## Performance Optimizations

### Batch Mode

Batch mode optimizes high-throughput ingestion by deferring fsync and pre-sizing the WAL:

```mermaid
graph TB
    BeginBatch["Memvid::begin_batch(opts)<br/>PutManyOpts"]
    
    PreSize["Memvid::ensure_wal_capacity(opts.wal_pre_size_bytes)<br/>Pre-grow WAL to target size"]
    SetSkipSync["EmbeddedWal::set_skip_sync(true)<br/>Disable per-entry fsync"]
    StoreBatchOpts["self.batch_opts = Some(opts)"]
    
    Ingest1["Memvid::put_bytes() - document 1"]
    Ingest2["Memvid::put_bytes() - document 2"]
    IngestN["Memvid::put_bytes() - document N"]
    
    EndBatch["Memvid::end_batch()"]
    Flush["EmbeddedWal::flush()<br/>Single fsync for all entries"]
    RestoreSync["EmbeddedWal::set_skip_sync(false)"]
    ClearOpts["self.batch_opts = None"]
    
    BeginBatch --> PreSize
    PreSize --> SetSkipSync
    SetSkipSync --> StoreBatchOpts
    StoreBatchOpts --> Ingest1
    Ingest1 --> Ingest2
    Ingest2 --> IngestN
    IngestN --> EndBatch
    EndBatch --> Flush
    Flush --> RestoreSync
    RestoreSync --> ClearOpts
```

**Diagram: Batch Mode Flow for High-Throughput Ingestion**

**Benefits:**
- **Reduced fsync calls** - One fsync per batch instead of per document
- **No mid-batch WAL growth** - Pre-sizing eliminates expensive data region shifts
- **Lower write amplification** - Amortized cost across many documents

Sources: [src/memvid/mutation.rs:757-831]()

### WAL Pre-Sizing Strategy

The `ensure_wal_capacity()` method pre-grows the WAL in a single operation to avoid repeated growth during batch ingestion:

```mermaid
graph TB
    PreSize["Memvid::ensure_wal_capacity(min_bytes)"]
    
    Check{"min_bytes ><br/>wal_size?"}
    CalcTarget["target = min_bytes.next_power_of_two()<br/>Round up to power of 2"]
    CalcDelta["delta = target - wal_size"]
    
    ShiftOnce["Memvid::shift_data_for_wal_growth(delta)<br/>Single shift operation"]
    UpdateAll["Update all offsets:<br/>- header.wal_size<br/>- header.footer_offset<br/>- frame offsets<br/>- segment offsets"]
    
    PersistChanges["Persist header + TOC<br/>fsync to disk"]
    
    PreSize --> Check
    Check -->|No| Return["Return (no-op)"]
    Check -->|Yes| CalcTarget
    CalcTarget --> CalcDelta
    CalcDelta --> ShiftOnce
    ShiftOnce --> UpdateAll
    UpdateAll --> PersistChanges
```

**Diagram: WAL Pre-Sizing to Avoid Mid-Batch Growth**

On a freshly-created file, the shift is essentially free since there's no data to move. For existing files, doing one large shift upfront is far cheaper than many small shifts during ingestion.

Sources: [src/memvid/mutation.rs:784-819]()

### Skip-Index Commit for Bulk Loading

During bulk ingestion, the `commit_skip_indexes()` method persists frame payloads without rebuilding search indexes:

```mermaid
graph LR
    SkipCommit["Memvid::commit_skip_indexes()"]
    GetRecords["EmbeddedWal::pending_records()"]
    ApplyRecords["Memvid::apply_records()<br/>Update TOC.frames"]
    
    ClearIndexes["Clear index manifests:<br/>- time_index = None<br/>- lex.bytes_length = 0<br/>- vec.bytes_length = 0"]
    
    WriteTOC["Memvid::rewrite_toc_footer()<br/>Persist without indexes"]
    Checkpoint["EmbeddedWal::record_checkpoint()<br/>Update header"]
    
    SkipCommit --> GetRecords
    GetRecords --> ApplyRecords
    ApplyRecords --> ClearIndexes
    ClearIndexes --> WriteTOC
    WriteTOC --> Checkpoint
```

**Diagram: Skip-Index Commit Path**

After all documents are loaded, a single call to `finalize_indexes()` rebuilds all indexes in one O(n) pass. This is far more efficient than rebuilding indexes after each batch.

Sources: [src/memvid/mutation.rs:841-906](), [src/memvid/mutation.rs:913-921]()

---

## WAL Size Dynamics

### Growth Thresholds

The WAL region starts small and grows on demand:

| Constant | Value | Usage |
|----------|-------|-------|
| `WAL_SIZE_MEDIUM` | 8 MB | Initial size for new files |
| `WAL_SIZE_LARGE` | 64 MB | Maximum for large batches |

Growth happens automatically when `append_wal_entry()` fails due to insufficient space. The region doubles each time until it can accommodate the required entry size.

Sources: [src/memvid/mutation.rs:42]()

### Checkpoint and Space Reclamation

The WAL region is circular in logical terms, but the checkpoint mechanism allows space reclamation:

```
After commit:
- header.wal_checkpoint_pos is updated to mark committed entries
- Logical space before checkpoint becomes available for reuse
- Physical space is reclaimed when WAL is reinitialized on next open
```

The WAL does not shrink automatically. If a file requires a large WAL for a bulk import, that space remains allocated even after commit. This is by design—the overhead is minimal (a few MB) and avoids repeated growth/shrink cycles.

Sources: [src/io/wal.rs:167-176]()

---

## Integration with File Structure

### Offset Tracking and Pointer Updates

When the WAL region grows, all byte offsets in the file shift forward. The system maintains consistency by updating all affected pointers:

```mermaid
graph TB
    GrowWAL["Memvid::grow_wal_region(delta)"]
    
    ShiftData["Memvid::shift_data_for_wal_growth(delta)<br/>Move payload data forward"]
    
    UpdateFrames["For each frame in TOC:<br/>frame.payload_offset += delta"]
    UpdateSegments["For each segment in catalog:<br/>segment.bytes_offset += delta"]
    UpdateIndexes["For each index manifest:<br/>manifest.bytes_offset += delta"]
    UpdateFooter["header.footer_offset += delta"]
    
    Persist["Persist header + TOC<br/>with updated offsets"]
    
    GrowWAL --> ShiftData
    ShiftData --> UpdateFrames
    UpdateFrames --> UpdateSegments
    UpdateSegments --> UpdateIndexes
    UpdateIndexes --> UpdateFooter
    UpdateFooter --> Persist
```

**Diagram: Pointer Fixup After WAL Growth**

The `adjust_offsets_after_wal_growth()` method ensures all pointers remain valid after the shift operation.

Sources: [src/memvid/mutation.rs:662-738]()

### WAL Lifecycle Within Memvid Instance

The `EmbeddedWal` struct is owned by the `Memvid` instance and tied to the file handle:

```rust
pub struct Memvid {
    pub(crate) file: File,
    pub(crate) header: Header,
    pub(crate) toc: Toc,
    pub(crate) wal: EmbeddedWal,  // Owned WAL instance
    // ...
}
```

The WAL is initialized during `Memvid::create()` and `Memvid::open()`, and must be reopened after any operation that modifies the WAL region (growth, corruption recovery).

Sources: [src/memvid/lifecycle.rs:48-105]()

---

## Testing and Validation

### Crash Recovery Test Coverage

The test suite validates WAL recovery across several scenarios:

| Test | Scenario | Validation |
|------|----------|------------|
| `doctor_recovers_from_corrupted_commit_footer_single_commit` | Commit footer corrupted | Doctor repairs footer, file reopens successfully |
| `doctor_rebuilds_tantivy_index` | Lexical index corrupted | Doctor rebuilds index, search works |
| `put_multiple_creates_frames` | Process killed mid-commit | Pending WAL entries replayed on next open |

Sources: [tests/crash_recovery.rs:8-62](), [tests/doctor_recovery.rs:24-53](), [tests/mutation.rs:87-109]()

### Invariants Enforced

The WAL implementation maintains several critical invariants:

1. **Single File** - No sidecar `.wal` or `.wal-journal` files are created
2. **Monotonic Sequence** - `wal_sequence` never decreases
3. **Checkpoint Consistency** - `wal_checkpoint_pos` never exceeds actual WAL end
4. **Atomic Commits** - Either all records commit or none do (via staging lock)
5. **Offset Consistency** - All byte offsets remain valid after WAL growth

These invariants are validated during file open, commit, and by the doctor system's verification phase.

Sources: [src/memvid/mutation.rs:123-159]()

---

## Summary

The embedded WAL in Memvid provides crash safety without requiring external transaction logs. Key design choices include:

- **Embedded within .mv2 file** - No sidecar files
- **Dynamic growth** - Starts at 8MB, grows to 64MB as needed
- **Automatic replay** - Pending entries replayed transparently on open
- **Batch optimizations** - Pre-sizing and deferred fsync for high throughput
- **Atomic commits** - Staging lock ensures all-or-nothing semantics
- **Doctor recovery** - Can rebuild clean WAL from corrupted region

This architecture enables Memvid to function as a reliable, single-file memory layer for AI systems while maintaining performance competitive with traditional database systems.

Sources: [src/memvid/mutation.rs:1-997](), [src/memvid/lifecycle.rs:1-105]()

---

# Page: Multi-modal Content Processing

# Multi-modal Content Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/pdf_ingestion.rs](examples/pdf_ingestion.rs)
- [examples/test_whisper.rs](examples/test_whisper.rs)
- [src/lib.rs](src/lib.rs)
- [src/reader/docx.rs](src/reader/docx.rs)
- [src/reader/mod.rs](src/reader/mod.rs)
- [src/reader/pdf.rs](src/reader/pdf.rs)
- [src/reader/pptx.rs](src/reader/pptx.rs)
- [src/reader/xlsx.rs](src/reader/xlsx.rs)
- [src/reader/xlsx_chunker.rs](src/reader/xlsx_chunker.rs)
- [src/reader/xlsx_ooxml.rs](src/reader/xlsx_ooxml.rs)
- [src/reader/xlsx_table_detect.rs](src/reader/xlsx_table_detect.rs)
- [src/whisper.rs](src/whisper.rs)
- [tests/xlsx_structured.rs](tests/xlsx_structured.rs)

</details>



## Purpose and Scope

This document describes Memvid's multi-modal content processing pipeline, which extracts and transforms documents (PDF, XLSX, DOCX, images, and audio) into searchable text, structured chunks, and embeddings. The pipeline handles heterogeneous input formats through a unified extraction layer, preserving document structure while enabling semantic search.

For embedding system architecture (text and visual models), see [Embedding Systems](#5.8). For document reader implementations, see [Document Readers and Extraction](#5.10). For RAG-specific retrieval logic, see [RAG and Ask System](#5.5).

---

## Architecture Overview

The multi-modal processing pipeline consists of three stages: **routing → extraction → enrichment**. Document bytes enter through `ReaderRegistry`, which dispatches to format-specific readers. Each reader produces an `ExtractedDocument` containing text, tables, images, and metadata. The enrichment phase applies chunking, embeddings, and cleanup to prepare content for indexing.

### End-to-End Processing Flow

```mermaid
graph TB
    subgraph "Input"
        Bytes["Document Bytes"]
        Hint["ReaderHint<br/>(MIME, format)"]
    end
    
    subgraph "Routing Layer"
        Registry["ReaderRegistry"]
        PDFReader["PdfReader"]
        XLSXReader["XlsxReader"]
        DOCXReader["DocxReader"]
        PPTXReader["PptxReader"]
        PassthroughReader["PassthroughReader<br/>(extractous fallback)"]
    end
    
    subgraph "Extraction Phase"
        ExtractPDF["PDF: Pure Rust<br/>lopdf/pdfium"]
        ExtractXLSX["XLSX: calamine<br/>+ table detection"]
        ExtractDOCX["DOCX: ZIP + XML"]
        ExtractImage["Image: EXIF metadata"]
        ExtractAudio["Audio: Whisper STT"]
    end
    
    subgraph "Cleanup & Transform"
        SymSpell["SymSpell Cleanup<br/>(PDF artifacts)"]
        TableDetect["detect_tables()<br/>TableDefinition"]
        XLSXChunk["chunk_workbook()<br/>Row-aligned"]
        StructChunk["StructuralChunker<br/>(table-aware)"]
    end
    
    subgraph "Enrichment Phase"
        TextEmbed["LocalTextEmbedder<br/>(BGE/Nomic/GTE)"]
        ClipEmbed["ClipModel<br/>(MobileCLIP/SigLIP)"]
        WhisperSTT["WhisperTranscriber<br/>(small/tiny/q8k)"]
    end
    
    subgraph "Output"
        ExtDoc["ExtractedDocument"]
        Chunks["ChunkingResult"]
        Embeddings["Vec<f32>"]
    end
    
    Bytes --> Registry
    Hint --> Registry
    
    Registry --> PDFReader
    Registry --> XLSXReader
    Registry --> DOCXReader
    Registry --> PPTXReader
    Registry --> PassthroughReader
    
    PDFReader --> ExtractPDF
    XLSXReader --> ExtractXLSX
    DOCXReader --> ExtractDOCX
    PassthroughReader --> ExtractImage
    PassthroughReader --> ExtractAudio
    
    ExtractPDF --> SymSpell
    ExtractXLSX --> TableDetect
    TableDetect --> XLSXChunk
    
    SymSpell --> StructChunk
    XLSXChunk --> StructChunk
    ExtractDOCX --> StructChunk
    
    StructChunk --> ExtDoc
    StructChunk --> Chunks
    
    ExtDoc --> TextEmbed
    ExtractImage --> ClipEmbed
    ExtractAudio --> WhisperSTT
    
    TextEmbed --> Embeddings
    ClipEmbed --> Embeddings
    WhisperSTT --> ExtDoc
```

**Sources:** [src/reader/mod.rs:1-221](), [src/lib.rs:77-103](), [src/extract.rs:1-50](), [src/structure.rs:1-50]()

---

## Document Reader System

The `ReaderRegistry` implements a format-based dispatch system. Each `DocumentReader` implementation checks `ReaderHint` (MIME type, format enum, magic bytes) to determine compatibility. Readers are probed in registration order, with `PassthroughReader` serving as a universal fallback using the `extractous` library.

### ReaderRegistry Architecture

```mermaid
graph LR
    subgraph "Registry API"
        Find["find_reader()<br/>→ &dyn DocumentReader"]
        Register["register<R: DocumentReader>()"]
    end
    
    subgraph "Registered Readers"
        R1["PdfReader"]
        R2["XlsxReader"]
        R3["DocxReader"]
        R4["XlsReader"]
        R5["PptxReader"]
        R6["PassthroughReader"]
    end
    
    subgraph "DocumentReader Trait"
        Name["name() → &'static str"]
        Supports["supports(hint) → bool"]
        Extract["extract(bytes, hint)<br/>→ Result<ReaderOutput>"]
    end
    
    Find --> R1
    Find --> R2
    Find --> R3
    Find --> R4
    Find --> R5
    Find --> R6
    
    R1 -.implements.-> Name
    R1 -.implements.-> Supports
    R1 -.implements.-> Extract
```

**Key Types:**

| Type | Purpose | File |
|------|---------|------|
| `ReaderRegistry` | Format dispatcher | [src/reader/mod.rs:177-220]() |
| `ReaderHint<'a>` | MIME, format, magic bytes | [src/reader/mod.rs:60-90]() |
| `ReaderOutput` | Extracted doc + diagnostics | [src/reader/mod.rs:93-115]() |
| `DocumentReader` trait | Pluggable extraction interface | [src/reader/mod.rs:164-174]() |
| `ExtractedDocument` | Unified output container | [src/lib.rs:160]() |

**Sources:** [src/reader/mod.rs:1-221](), [src/lib.rs:160]()

---

## Text Extraction Pipeline

### PDF Processing

PDF extraction uses pure Rust (`pdfium` when enabled) to parse document structure, extract text spans, and decode images. The `SymSpell` feature applies dictionary-based cleanup to fix OCR artifacts like broken word spacing ("emp lo yee" → "employee").

```mermaid
graph TB
    subgraph "PdfReader::extract()"
        LoadPDF["pdfium::load_pdf_from_byte_slice()"]
        ExtractText["page.text().all()"]
        ExtractMeta["parse Info dictionary"]
    end
    
    subgraph "SymSpell Cleanup"
        Detect["detect broken spacing<br/>(freq < threshold)"]
        Lookup["lookup corrections<br/>frequency_dictionary"]
        Apply["apply fixes"]
    end
    
    subgraph "Output"
        Text["text: String"]
        Images["images: Vec<ImageInfo>"]
        Meta["DocMetadata"]
    end
    
    LoadPDF --> ExtractText
    LoadPDF --> ExtractMeta
    
    ExtractText --> Detect
    Detect --> Lookup
    Lookup --> Apply
    Apply --> Text
    
    ExtractMeta --> Meta
```

**SymSpell Configuration:**

| Dictionary | Size | Purpose |
|------------|------|---------|
| `frequency_dictionary_en_82_765.txt` | 82,765 words | Unigram frequency lookup |
| `frequency_bigramdictionary_en_243_342.txt` | 243,342 bigrams | Contextual correction |

**Sources:** [src/reader/pdf.rs:59-117](), [src/lib.rs:137](), [examples/pdf_ingestion.rs:1-151]()

### DOCX and PPTX Processing

DOCX and PPTX readers unzip the Office Open XML archive, parse `word/document.xml` or `ppt/slides/*.xml`, and extract text runs while preserving paragraph boundaries. Tables are flattened into tab-separated text. The `DocxReader` [src/reader/docx.rs:15-38]() uses `quick_xml` to extract text from `word/document.xml`. If this extraction yields empty text or fails, it falls back to `PassthroughReader` [src/reader/docx.rs:58-87]().

**Sources:** [src/reader/docx.rs:1-125](), [src/reader/pptx.rs:1-150]()

---

## Table Extraction (XLSX)

XLSX processing implements a three-phase pipeline: **parse → detect → chunk**. The parser uses `calamine` to load cell values, then custom OOXML parsers extract metadata (merged cells, number formats). Table detection applies heuristics to identify header rows and column types. Finally, row-aligned chunking produces semantic units with context prefixes.

### XLSX Processing Pipeline

```mermaid
graph TB
    subgraph "Phase 1: Parse"
        Calamine["calamine::Xlsx::new()"]
        BuildGrid["XlsxReader::build_grids()<br/>(rows of CellValue)"]
        ParseOOXML["parse_ooxml_metadata()<br/>(styles.xml, sheet.xml)"]
    end
    
    subgraph "Phase 2: Detect"
        DetectTables["detect_tables()<br/>→ Vec<DetectedTable>"]
        FindBoundaries["find_table_boundaries()<br/>(2+ empty rows)"]
        DetectHeader["detect_header()<br/>(all-text row + typed data)"]
        InferTypes["infer_column_types()<br/>→ Vec<ColumnType>"]
    end
    
    subgraph "Phase 3: Chunk"
        ChunkWorkbook["chunk_workbook()<br/>(max_chars: 1200)"]
        FormatRows["format_row_with_headers()<br/>(Header: Value | Header: Value)"]
        BinPack["bin-pack rows<br/>(never split row)"]
    end
    
    subgraph "Output"
        FlatText["text: String<br/>(backward compat)"]
        Tables["tables: Vec<DetectedTable>"]
        Chunks["chunks: ChunkingResult"]
        OOXMLMeta["metadata: OoxmlMetadata"]
    end
    
    Calamine --> BuildGrid
    Calamine --> ParseOOXML
    
    BuildGrid --> DetectTables
    ParseOOXML --> DetectTables
    
    DetectTables --> FindBoundaries
    DetectTables --> DetectHeader
    DetectTables --> InferTypes
    
    FindBoundaries --> ChunkWorkbook
    DetectHeader --> ChunkWorkbook
    InferTypes --> ChunkWorkbook
    
    ChunkWorkbook --> FormatRows
    FormatRows --> BinPack
    
    BinPack --> Chunks
    DetectTables --> Tables
    BuildGrid --> FlatText
    ParseOOXML --> OOXMLMeta
```

**Sources:** [src/reader/xlsx.rs:34-133](), [src/reader/xlsx_table_detect.rs:160-244](), [src/reader/xlsx_chunker.rs:130-193]()

### Table Detection Heuristics

The `detect_tables()` function [src/reader/xlsx_table_detect.rs:168]() implements cascading heuristics with confidence scoring:

| Priority | Heuristic | Confidence | Description |
|----------|-----------|------------|-------------|
| 1 | OOXML table definitions | 1.0 | Use `xl/tables/tableN.xml` metadata |
| 2 | All-text row + typed data | 0.7 | Header row followed by numeric/date cells |
| 3 | Type consistency | +0.15 bonus | >50% columns have consistent types |
| 4 | First non-empty row | 0.4 | Fallback when no strong signals |

**Sources:** [src/reader/xlsx_table_detect.rs:168-244](), [tests/xlsx_structured.rs:60-84]()

### OOXML Metadata Extraction

```mermaid
graph LR
    subgraph "ZIP Archive Entries"
        Styles["xl/styles.xml"]
        Sheet["xl/worksheets/sheet1.xml"]
        Tables["xl/tables/table1.xml"]
    end
    
    subgraph "parse_ooxml_metadata()"
        ParseStyles["parse numFmts + cellXfs<br/>→ HashMap<u32, NumFmtKind>"]
        ParseSheet["parse mergeCells<br/>→ Vec<MergedRegion>"]
        ParseTables["parse table refs<br/>→ Vec<TableDefinition>"]
    end
    
    subgraph "Output: OoxmlMetadata"
        NumFmts["num_fmts: HashMap"]
        CellXfs["cell_xfs: Vec<u32>"]
        Merged["merged_regions: HashMap"]
        TableDefs["table_defs: Vec"]
    end
    
    Styles --> ParseStyles
    Sheet --> ParseSheet
    Tables --> ParseTables
    
    ParseStyles --> NumFmts
    ParseStyles --> CellXfs
    ParseSheet --> Merged
    ParseTables --> TableDefs
```

**Number Format Classification:**

Built-in IDs 0-163 map to types (dates: 14-22, currency: 37-44). Custom formats are classified by pattern analysis using `classify_format_code()` [src/reader/xlsx_ooxml.rs:111-159]():

- Date: contains `y`, `d`, `m` (without time markers)
- DateTime: contains both date and time markers (`h`, `s`, `am/pm`)
- Currency: contains `$`, `€`, `£`, or currency codes
- Percentage: contains `%`

**Sources:** [src/reader/xlsx_ooxml.rs:85-292](), [tests/xlsx_structured.rs:197-209]()

### Row-Aligned Chunking

Chunks never split a row mid-line. Each chunk includes:

1. Context prefix: `[Sheet: SheetName] [Table: TableName]` [src/reader/xlsx_chunker.rs:111-113]()
2. Header line: `Header1 | Header2 | Header3` [src/reader/xlsx_chunker.rs:116-126]()
3. Data rows: `Header1: Value1 | Header2: Value2` [src/reader/xlsx_chunker.rs:75-108]()

Empty cells are skipped for compactness. Number formats guide rendering (dates as ISO8601, currency with `$` symbol).

**Sources:** [src/reader/xlsx_chunker.rs:75-193](), [tests/xlsx_structured.rs:118-139](), [tests/xlsx_structured.rs:143-171]()

---

## Visual Content Processing (CLIP)

CLIP embeddings enable semantic image search. The system filters junk images (icons, dividers) based on dimensions, aspect ratio, and color variance before generating 512-dimensional (MobileCLIP) or 768-dimensional (SigLIP) embeddings.

### CLIP Processing Flow

```mermaid
graph TB
    subgraph "Image Input"
        PDF["PDF pages<br/>(pdfium/lopdf)"]
        Direct["Direct images<br/>(JPEG, PNG)"]
    end
    
    subgraph "Junk Filtering"
        CheckDims["width/height >= 64px"]
        CheckAspect["aspect ratio <= 10:1"]
        CheckVariance["color variance >= 0.01"]
    end
    
    subgraph "ClipModel (ONNX)"
        Preprocess["resize to 256x256<br/>normalize [-1, 1]"]
        VisionEncoder["vision_model.onnx<br/>(ViT backbone)"]
        L2Norm["L2 normalize<br/>(unit vector)"]
    end
    
    subgraph "Index Storage"
        ClipDoc["ClipDocument {<br/>  frame_id,<br/>  embedding: Vec<f32>,<br/>  page: Option<u32><br/>}"]
        ClipIndex["ClipIndex<br/>(in-memory)"]
        Artifact["ClipIndexArtifact<br/>(bincode serialized)"]
    end
    
    PDF --> CheckDims
    Direct --> CheckDims
    
    CheckDims --> CheckAspect
    CheckAspect --> CheckVariance
    
    CheckVariance --> Preprocess
    Preprocess --> VisionEncoder
    VisionEncoder --> L2Norm
    
    L2Norm --> ClipDoc
    ClipDoc --> ClipIndex
    ClipIndex --> Artifact
```

**Available Models:**

| Model | Dimensions | Size | Precision | Status |
|-------|-----------|------|-----------|--------|
| `mobileclip-s2` | 512 | 199 MB | FP16 | Default |
| `mobileclip-s2-int8` | 512 | 101 MB | INT8 | Requires INT8 ops |
| `siglip-base` | 768 | 211 MB | Quantized | Higher quality |

**Junk Image Filters:**

| Filter | Threshold | Rationale |
|--------|-----------|-----------|
| `MIN_IMAGE_DIM` | 64 pixels | Skip icons, bullets |
| `MAX_ASPECT_RATIO` | 10:1 | Skip dividers, lines |
| `MIN_COLOR_VARIANCE` | 0.01 | Skip solid backgrounds |

**Sources:** [src/clip.rs:92-427](), [src/clip.rs:1020-1100]()

### CLIP Inference Lifecycle

Models lazy-load on first inference and auto-unload after 5 minutes of inactivity (`MODEL_UNLOAD_TIMEOUT`). Stderr is suppressed on macOS to hide harmless "Context leak detected" warnings from Apple's tracing infrastructure.

**Sources:** [src/clip.rs:39-88](), [src/clip.rs:660-730]()

---

## Audio Processing (Whisper)

The Whisper feature transcribes audio files (MP3, WAV, FLAC) to text using ONNX-exported models. Audio is decoded to 16kHz mono PCM, then processed in 30-second windows by the encoder-decoder transformer.

### Whisper Pipeline

```mermaid
graph LR
    subgraph "Audio Input"
        File["audio.mp3/.wav/.flac"]
    end
    
    subgraph "decode_audio_file()"
        Symphonia["symphonia decoder"]
        Resample["resample to 16kHz"]
        Mono["convert to mono"]
    end
    
    subgraph "WhisperTranscriber"
        Normalize["normalize [-1, 1]"]
        MelSpec["compute mel spectrogram<br/>(80 bins)"]
        Encoder["encoder.onnx<br/>(audio → latents)"]
        Decoder["decoder.onnx<br/>(latents → tokens)"]
    end
    
    subgraph "Output"
        Text["TranscriptionResult {<br/>  text: String,<br/>  segments: Vec<Segment><br/>}"]
    end
    
    File --> Symphonia
    Symphonia --> Resample
    Resample --> Mono
    
    Mono --> Normalize
    Normalize --> MelSpec
    MelSpec --> Encoder
    Encoder --> Decoder
    
    Decoder --> Text
```

**Model Options:**

The `WHISPER_MODELS` static array [src/whisper.rs:63-113]() defines available models. `get_whisper_model_info()` [src/whisper.rs:116-127]() retrieves model details by name, defaulting to `whisper-small-en`.

| Model | Size | Precision | Speed | Use Case |
|-------|------|-----------|-------|----------|
| `whisper-small-en` | 244 MB | FP32 | Slowest | Best accuracy (default) |
| `whisper-tiny-en` | 75 MB | FP32 | Fast | Balanced |
| `whisper-tiny-en-q8k` | 19 MB | INT8 | Fastest | Resource-constrained |

**Configuration Example:**

```rust
use memvid_core::{WhisperConfig, WhisperTranscriber};

// Default FP32 small model
let config = WhisperConfig::default(); // [src/whisper.rs:153-172]()

// Quantized tiny model (faster, smaller)
let config = WhisperConfig::with_quantization(); // [src/whisper.rs:180-186]()

let transcriber = WhisperTranscriber::new(&config)?;
let result = transcriber.transcribe_file("audio.mp3")?;
println!("{}", result.text);
```

**Sources:** [src/whisper.rs:1-213](), [examples/test_whisper.rs:1-81]()

---

## Chunking and Structure Preservation

The `StructuralChunker` preserves document structure (tables, code blocks, markdown headings) during chunking. It differs from naive character-based splitting by respecting semantic boundaries.

### StructuralChunker Architecture

```mermaid
graph TB
    subgraph "Input"
        StructDoc["StructuredDocument {<br/>  sections: Vec<Section>,<br/>  tables: Vec<Table>,<br/>  metadata: HashMap<br/>}"]
    end
    
    subgraph "detect_structure()"
        ScanLines["scan lines"]
        DetectTables["detect markdown tables<br/>(| col1 | col2 |)"]
        DetectCode["detect code blocks<br/>(```lang ... ```)"]
        DetectHeadings["detect headings<br/>(# Title)"]
    end
    
    subgraph "chunk_structured()"
        ChunkOpts["ChunkingOptions {<br/>  max_chars: usize,<br/>  overlap: usize,<br/>  strategy: TableChunkingStrategy<br/>}"]
        BinPack["bin-pack sections<br/>(respect boundaries)"]
    end
    
    subgraph "Table Handling Strategies"
        Preserve["TableChunkingStrategy::Preserve<br/>(never split)"]
        RowAligned["TableChunkingStrategy::RowAligned<br/>(split between rows)"]
        Flatten["TableChunkingStrategy::Flatten<br/>(convert to text)"]
    end
    
    subgraph "Output"
        Result["ChunkingResult {<br/>  chunks: Vec<StructuredChunk>,<br/>  warnings: Vec<String><br/>}"]
    end
    
    StructDoc --> ScanLines
    
    ScanLines --> DetectTables
    ScanLines --> DetectCode
    ScanLines --> DetectHeadings
    
    DetectTables --> ChunkOpts
    DetectCode --> ChunkOpts
    DetectHeadings --> ChunkOpts
    
    ChunkOpts --> BinPack
    
    ChunkOpts --> Preserve
    ChunkOpts --> RowAligned
    ChunkOpts --> Flatten
    
    BinPack --> Result
```

**Chunking Options:**

| Field | Default | Purpose |
|-------|---------|---------|
| `max_chars` | 1000 | Maximum chunk size |
| `overlap` | 200 | Characters to overlap between chunks |
| `table_strategy` | `Preserve` | How to handle tables (never split, row-aligned, flatten) |

**Sources:** [src/structure.rs:1-200]()

---

## Output Format

All readers produce `ExtractedDocument`, a unified container for multi-modal content:

```rust
pub struct ExtractedDocument {
    pub text: Option<String>,
    pub images: Vec<ImageInfo>,
    pub tables: Vec<DetectedTable>,
    pub metadata: Option<DocMetadata>,
    pub chunks: Option<ChunkingResult>,
    pub mime_type: Option<String>,
    pub language: Option<String>,
}
```

**Key Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `text` | `Option<String>` | Extracted plain text |
| `images` | `Vec<ImageInfo>` | Image metadata (dimensions, caption, EXIF) |
| `tables` | `Vec<DetectedTable>` | Structured tables with headers + types |
| `metadata` | `Option<DocMetadata>` | Author, title, creation date, GPS |
| `chunks` | `Option<ChunkingResult>` | Semantic chunks with context |

**DocMetadata Structure:**

```rust
pub struct DocMetadata {
    pub author: Option<String>,
    pub title: Option<String>,
    pub subject: Option<String>,
    pub keywords: Vec<String>,
    pub created: Option<String>,
    pub modified: Option<String>,
    pub page_count: Option<u32>,
    pub width: Option<u32>,
    pub height: Option<u32>,
    pub mime: Option<String>,
    pub exif: Option<DocExifMetadata>,
    pub gps: Option<DocGpsMetadata>,
    pub audio: Option<DocAudioMetadata>,
}
```

**Sources:** [src/lib.rs:160](), [src/types/mod.rs:500-650]()

---

## Integration with Memvid Ingestion

The `DocumentProcessor` wraps the multi-modal pipeline, providing a high-level API for ingestion:

```rust
pub struct DocumentProcessor {
    registry: ReaderRegistry,
    config: ProcessorConfig,
}

impl DocumentProcessor {
    pub fn process(&self, bytes: &[u8], hint: ReaderHint<'_>) 
        -> Result<ExtractedDocument> {
        // 1. Route to appropriate reader
        let reader = self.registry.find_reader(&hint)
            .ok_or(MemvidError::UnsupportedFormat)?;
        
        // 2. Extract content
        let output = reader.extract(bytes, &hint)?;
        
        // 3. Apply post-processing (SymSpell, chunking)
        let processed = self.post_process(output.document)?;
        
        Ok(processed)
    }
}
```

The `Memvid::put_bytes_with_options()` method [examples/pdf_ingestion.rs:64-73]() uses this processor. Text embeddings are generated by `LocalTextEmbedder` (for `vec` feature) or skipped if embeddings are pre-computed. CLIP embeddings run in parallel for PDFs with images.

**Sources:** [src/extract.rs:180-350](), [src/lib.rs:175](), [examples/pdf_ingestion.rs:64-73]()

---

# Page: RAG and Ask System

# RAG and Ask System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/memvid/ask.rs](src/memvid/ask.rs)
- [src/memvid/search/fallback.rs](src/memvid/search/fallback.rs)
- [src/memvid/search/helpers.rs](src/memvid/search/helpers.rs)
- [src/memvid/search/tantivy.rs](src/memvid/search/tantivy.rs)
- [src/types/ask.rs](src/types/ask.rs)

</details>



The Ask system provides retrieval-augmented generation (RAG) capabilities by combining multi-modal search with answer synthesis. It accepts natural language questions, retrieves relevant context using hybrid search strategies, and optionally synthesizes answers with citations.

For information about the underlying search indexes (Tantivy, HNSW), see [Search Indexes](#5.2). For multi-modal content processing and embedding generation, see [Multi-modal Content Processing](#5.4) and [Embedding Systems](#5.8).

---

## System Architecture

The Ask system is implemented in [src/memvid/ask.rs]() and orchestrates multiple retrieval strategies to answer natural language questions. It supports three modes: lexical-only (`AskMode::Lex`), semantic-only (`AskMode::Sem`), and hybrid (`AskMode::Hybrid`).

**Ask System Components**

```mermaid
graph TB
    subgraph "Entry Point"
        AskReq["AskRequest"]
        AskResp["AskResponse"]
    end
    
    subgraph "Query Processing"
        Sanitize["sanitize_question_for_lexical()"]
        Detect["Question Analysis<br/>is_aggregation_question()<br/>is_recency_question()<br/>is_analytical_question()"]
        BuildQuery["Query Builder<br/>build_disjunctive_query()<br/>build_recency_query()<br/>build_analytical_query()"]
    end
    
    subgraph "Retrieval Strategies"
        LexSearch["Lexical Search<br/>Memvid::search()"]
        VecSearch["Vector Search<br/>vector_hits()"]
        HybridSearch["Hybrid Retrieval<br/>RRF Fusion"]
        TimelineFallback["Timeline Fallback<br/>build_timeline_fallback_response()"]
    end
    
    subgraph "Re-ranking"
        SemanticRerank["Semantic Re-ranking<br/>apply_semantic_ranking()"]
        TemporalPromotion["Temporal Promotion<br/>promote_temporal_extremes()"]
        CorrectionBoost["Correction Boost<br/>promote_corrections()"]
    end
    
    subgraph "Synthesis"
        BuildCitations["build_citations()"]
        SynthesizeAnswer["synthesize_answer()"]
        BuildFragments["Build AskContextFragment"]
    end
    
    AskReq --> Sanitize
    Sanitize --> Detect
    Detect --> BuildQuery
    BuildQuery --> LexSearch
    BuildQuery --> VecSearch
    LexSearch --> HybridSearch
    VecSearch --> HybridSearch
    HybridSearch --> SemanticRerank
    SemanticRerank --> TemporalPromotion
    TemporalPromotion --> CorrectionBoost
    CorrectionBoost --> BuildCitations
    BuildCitations --> SynthesizeAnswer
    SynthesizeAnswer --> BuildFragments
    BuildFragments --> AskResp
    
    LexSearch -.-> TimelineFallback
    TimelineFallback -.-> HybridSearch
```

Sources: [src/memvid/ask.rs:22-437](), [src/types/ask.rs:1-172]()

---

## Request Processing Flow

The Ask system processes questions through multiple stages, starting with query sanitization and question type detection.

**Ask Request Processing**

```mermaid
graph LR
    subgraph "Input"
        Question["AskRequest.question"]
        TopK["AskRequest.top_k"]
        Mode["AskRequest.mode"]
    end
    
    subgraph "Query Sanitization"
        SanitizeFn["sanitize_question_for_lexical()"]
        RemoveStop["Remove question words<br/>what/when/who/etc"]
        ExtractTokens["Extract query tokens<br/>split_whitespace()"]
    end
    
    subgraph "Question Analysis"
        IsAggregation["is_aggregation_question()<br/>'across sessions'<br/>'all meetings'"]
        IsRecency["is_recency_question()<br/>'latest'<br/>'most recent'"]
        IsAnalytical["is_analytical_question()<br/>'changed'<br/>'compared to'"]
        IsUpdate["is_update_question()<br/>'updated'<br/>'revised'"]
    end
    
    subgraph "Dynamic Top-K"
        EffectiveTopK["effective_top_k<br/>analytical: top_k * 5<br/>aggregation: top_k * 3<br/>recency: top_k * 2"]
    end
    
    Question --> SanitizeFn
    SanitizeFn --> RemoveStop
    RemoveStop --> ExtractTokens
    
    Question --> IsAggregation
    Question --> IsRecency
    Question --> IsAnalytical
    Question --> IsUpdate
    
    IsAggregation --> EffectiveTopK
    IsRecency --> EffectiveTopK
    IsAnalytical --> EffectiveTopK
    TopK --> EffectiveTopK
```

Sources: [src/memvid/ask.rs:32-81](), [src/memvid/ask.rs:568-680]()

---

## Multi-Modal Retrieval

The Ask system supports three retrieval modes, each using different search strategies.

### Lexical Retrieval

Lexical search uses Tantivy for BM25-based full-text search with query evaluation and recency boosting.

| Feature | Implementation |
|---------|----------------|
| Primary Engine | Tantivy BM25 |
| Fallback Engine | `search_with_lex_fallback()` |
| Query Evaluation | `ParsedQuery::evaluate()` ensures all terms match |
| Recency Boosting | Exponential decay with 1-day half-life |
| Snippet Generation | `compute_snippet_slices()` with context windows |

Sources: [src/memvid/search/tantivy.rs:22-377](), [src/memvid/search/fallback.rs:17-204]()

### Vector Retrieval

Vector search uses HNSW for semantic similarity matching with cosine distance.

```mermaid
graph TB
    subgraph "Vector Search Path"
        QueryEmbed["Query Embedding<br/>VecEmbedder::embed_query()"]
        VecIndex["vec_index<br/>VecIndex/QuantizedVecIndex"]
        HNSWSearch["HNSW Search<br/>k-NN with cosine similarity"]
        VecHits["vector_hits()"]
    end
    
    subgraph "Embedding Cache"
        EmbedCache["LRU Embedding Cache<br/>Reuse query embedding<br/>for vector + semantic rerank"]
    end
    
    QueryEmbed --> EmbedCache
    EmbedCache --> VecIndex
    VecIndex --> HNSWSearch
    HNSWSearch --> VecHits
```

Sources: [src/memvid/ask.rs:264-276](), [src/memvid/ask.rs:682-761]()

### Hybrid Retrieval

Hybrid mode combines lexical and vector search using Reciprocal Rank Fusion (RRF).

**RRF Fusion Process**

```mermaid
graph TB
    subgraph "Candidate Lists"
        LexHits["Lexical Hits<br/>Tantivy BM25"]
        VecHits["Vector Hits<br/>HNSW k-NN"]
        OrHits["OR-Expanded Hits<br/>Disjunctive query"]
        CorrectionHits["Correction Hits<br/>uri:mv2://correction/*"]
    end
    
    subgraph "RRF Fusion"
        FuseRRF["fuse_hits_rrf()<br/>k=60"]
        RRFScore["score = Σ 1/(k + rank_i)<br/>across all lists"]
        Deduplicate["Deduplicate by frame_id"]
    end
    
    subgraph "Output"
        FusedHits["Fused Hit List<br/>Combined scores"]
    end
    
    LexHits --> FuseRRF
    VecHits --> FuseRRF
    OrHits --> FuseRRF
    CorrectionHits --> FuseRRF
    FuseRRF --> RRFScore
    RRFScore --> Deduplicate
    Deduplicate --> FusedHits
```

Sources: [src/memvid/ask.rs:211-306](), [src/memvid/ask.rs:763-842]()

---

## Fallback Strategies

The Ask system implements multiple fallback strategies to ensure useful results even when primary search fails.

### Fallback Hierarchy

```mermaid
graph TD
    Start["Initial Search Query"]
    
    HasHits{{"hits.is_empty()?<br/>Primary search"}}
    
    OrQuery["OR-Expanded Query<br/>build_disjunctive_query()"]
    OrHits{{"hits.is_empty()?<br/>Disjunctive search"}}
    
    LexFallback["Lexical Fallback<br/>lexical_fallback_query()"]
    LexHits{{"hits.is_empty()?<br/>Fallback search"}}
    
    ExpandedQuery["Expanded Queries<br/>build_expanded_queries()<br/>singular/plural variants"]
    ExpandedHits{{"hits.is_empty()?<br/>Expanded search"}}
    
    TimelineFallback["Timeline Fallback<br/>build_timeline_fallback_response()<br/>Sample from timeline"]
    
    Results["Return Results"]
    
    Start --> HasHits
    HasHits -->|"Yes"| Results
    HasHits -->|"No"| OrQuery
    OrQuery --> OrHits
    OrHits -->|"Yes"| Results
    OrHits -->|"No"| LexFallback
    LexFallback --> LexHits
    LexHits -->|"Yes"| Results
    LexHits -->|"No"| ExpandedQuery
    ExpandedQuery --> ExpandedHits
    ExpandedHits -->|"Yes"| Results
    ExpandedHits -->|"No"| TimelineFallback
    TimelineFallback --> Results
```

Sources: [src/memvid/ask.rs:129-209]()

### Timeline Fallback

When search returns no hits, the timeline fallback provides context by sampling recent frames.

**Timeline Fallback Strategy**

| Step | Implementation |
|------|----------------|
| Trigger | `retrieval.hits.is_empty()` after all fallbacks |
| Query | `TimelineQueryBuilder::default().limit(top_k)` |
| Expansion | Include child frames (document chunks) for comprehensive coverage |
| Full Text | Return complete frame content (not truncated snippets) |
| Use Case | Analytical questions requiring full-text context across time periods |

Sources: [src/memvid/ask.rs:554-646](), [src/memvid/ask.rs:218-237]()

---

## Semantic Re-ranking

After retrieval, the Ask system optionally re-ranks results using semantic similarity between the query and retrieved documents.

**Semantic Re-ranking Process**

```mermaid
graph TB
    subgraph "Input"
        QueryEmbed["Query Embedding<br/>query_embedding_hint"]
        RetrievalHits["Retrieved Hits"]
    end
    
    subgraph "Frame Embedding Lookup"
        FrameEmbed["frame_embedding(hit.frame_id)"]
        VecIndexLookup["vec_index.embedding_for()"]
    end
    
    subgraph "Similarity Computation"
        CosineSim["cosine_similarity()<br/>query_emb · frame_emb"]
        SemanticScores["HashMap<frame_id, score>"]
    end
    
    subgraph "Reordering"
        ReorderFn["reorder_hits_with_semantic_scores()"]
        ModeDep["Mode-dependent weighting<br/>Lex: preserve BM25<br/>Sem: pure semantic<br/>Hybrid: balanced"]
    end
    
    QueryEmbed --> CosineSim
    RetrievalHits --> FrameEmbed
    FrameEmbed --> VecIndexLookup
    VecIndexLookup --> CosineSim
    CosineSim --> SemanticScores
    SemanticScores --> ReorderFn
    ReorderFn --> ModeDep
```

Sources: [src/memvid/ask.rs:476-549](), [src/memvid/ask.rs:844-892]()

---

## Recency and Temporal Handling

The Ask system prioritizes recent information and handles temporal queries through multiple mechanisms.

### Recency Boosting

Recency boosting re-ranks search results to prioritize newer documents.

**Recency Boost Formula**

```
combined_score = bm25_score * 0.4 + (bm25_score * recency_boost * 0.6)

where:
  recency_boost = exp(-decay_factor * age_seconds)
  decay_factor = 0.00000802  (1-day half-life)
  age_seconds = max_ts - timestamp  (relative to newest document)
```

Sources: [src/memvid/search/tantivy.rs:195-232]()

### Temporal Promotion

For update/recency questions, the system promotes temporal extremes (newest or oldest documents).

```mermaid
graph TB
    subgraph "Temporal Promotion"
        UpdateQ{{"is_update_question() ?<br/>'updated', 'revised'"}}
        RecencyQ{{"is_recency_question() ?<br/>'latest', 'most recent'"}}
        
        SortByTime["Sort hits by<br/>effective_temporal_timestamp()"]
        
        PromoteNewest["Promote newest<br/>to top of results"]
        PromoteOldest["Promote oldest<br/>for comparison"]
    end
    
    UpdateQ -->|"Yes"| SortByTime
    RecencyQ -->|"Yes"| SortByTime
    SortByTime --> PromoteNewest
    SortByTime --> PromoteOldest
```

Sources: [src/memvid/ask.rs:326-332](), [src/memvid/ask.rs:358-365](), [src/memvid/ask.rs:895-953]()

### Correction Boost

User corrections (frames with `uri:mv2://correction/*`) are promoted to override conflicting information.

Sources: [src/memvid/ask.rs:280-297](), [src/memvid/ask.rs:367-369](), [src/memvid/ask.rs:955-1008]()

---

## Aggregation and Diversification

For aggregation questions (e.g., "across all meetings"), the system diversifies results to ensure unique sessions.

**Diversification Strategy**

```mermaid
graph LR
    subgraph "Input"
        AggregationQ["Aggregation Question<br/>'across sessions'<br/>'all meetings'"]
        Hits["Retrieved Hits<br/>May have duplicates from same session"]
    end
    
    subgraph "Diversification"
        GroupByURI["Group by URI prefix"]
        SelectBest["Select best hit per URI<br/>highest score"]
        LimitTopK["Limit to top_k unique sessions"]
    end
    
    subgraph "Output"
        DiverseHits["Diverse Hit List<br/>One hit per session"]
    end
    
    AggregationQ --> Hits
    Hits --> GroupByURI
    GroupByURI --> SelectBest
    SelectBest --> LimitTopK
    LimitTopK --> DiverseHits
```

Sources: [src/memvid/ask.rs:335-343](), [src/memvid/ask.rs:1010-1069]()

---

## Answer Synthesis

After retrieval and re-ranking, the Ask system builds citations and optionally synthesizes an answer.

### Citation Generation

Citations provide traceable references back to source documents.

**Citation Structure**

| Field | Type | Description |
|-------|------|-------------|
| `index` | `usize` | Position in context fragments (1-indexed) |
| `frame_id` | `FrameId` | Frame containing the cited content |
| `uri` | `String` | Document URI for reference |
| `chunk_range` | `Option<(usize, usize)>` | Byte range within document |
| `score` | `Option<f32>` | Relevance score (semantic or BM25) |

Sources: [src/memvid/ask.rs:382-390](), [src/types/ask.rs:96-106]()

### Context Fragments

Context fragments provide full or summarized text for answer synthesis.

**Context Fragment Types**

```mermaid
graph TB
    subgraph "Fragment Construction"
        Hit["SearchHit"]
        
        FullText["Full Text Fragment<br/>AskContextFragmentKind::Full<br/>chunk_text (complete)"]
        
        SummaryText["Summary Fragment<br/>AskContextFragmentKind::Summary<br/>Truncated/compressed"]
    end
    
    subgraph "Metadata"
        Score["score: f32"]
        Matches["matches: usize"]
        ChunkRange["chunk_range: (usize, usize)"]
        Temporal["temporal: SearchHitTemporal<br/>anchors + mentions"]
    end
    
    Hit --> FullText
    Hit --> SummaryText
    FullText --> Score
    SummaryText --> Score
    Score --> Matches
    Matches --> ChunkRange
    ChunkRange --> Temporal
```

Sources: [src/memvid/ask.rs:404-424](), [src/types/ask.rs:108-141]()

### Answer Synthesis

The `synthesize_answer()` function provides a simple concatenation-based synthesis.

**Synthesis Process**

1. Extract snippets from top-ranked context fragments
2. Concatenate with newline separators
3. Optionally prefix with citation markers
4. Return synthesized text (or `None` if `context_only=true`)

Sources: [src/memvid/ask.rs:1071-1089]()

---

## Response Structure

The `AskResponse` encapsulates retrieval results, citations, and synthesis metadata.

**AskResponse Components**

| Field | Type | Description |
|-------|------|-------------|
| `question` | `String` | Original question (echoed back) |
| `mode` | `AskMode` | Retrieval mode used (`Lex`, `Sem`, `Hybrid`) |
| `retriever` | `AskRetriever` | Actual retriever used (may differ from mode if fallback) |
| `context_only` | `bool` | Whether synthesis was skipped |
| `retrieval` | `SearchResponse` | Full search results with hits and context |
| `answer` | `Option<String>` | Synthesized answer (if `context_only=false`) |
| `citations` | `Vec<AskCitation>` | Citation references |
| `context_fragments` | `Vec<AskContextFragment>` | Full/summary text fragments for synthesis |
| `stats` | `AskStats` | Timing breakdown (retrieval, synthesis, latency) |

Sources: [src/types/ask.rs:143-157]()

### Statistics Tracking

The Ask system tracks timing at multiple stages.

**Timing Breakdown**

```mermaid
graph LR
    subgraph "Timing Stages"
        TotalStart["total_start<br/>Instant::now()"]
        
        Retrieval["Retrieval Phase<br/>Search + Fallbacks + Fusion"]
        RetrievalMs["retrieval_ms<br/>From search response"]
        
        SynthStart["synth_start<br/>Instant::now()"]
        Synthesis["Synthesis Phase<br/>Citations + Answer"]
        SynthesisMs["synthesis_ms<br/>synth_start.elapsed()"]
        
        TotalLatency["latency_ms<br/>total_start.elapsed()"]
    end
    
    TotalStart --> Retrieval
    Retrieval --> RetrievalMs
    RetrievalMs --> SynthStart
    SynthStart --> Synthesis
    Synthesis --> SynthesisMs
    SynthesisMs --> TotalLatency
```

Sources: [src/memvid/ask.rs:31](), [src/memvid/ask.rs:382-402](), [src/types/ask.rs:86-94]()

---

## Question Analysis Heuristics

The Ask system detects question types using pattern matching to adapt retrieval strategies.

### Detection Functions

| Function | Patterns | Strategy Impact |
|----------|----------|-----------------|
| `is_aggregation_question()` | "across sessions", "all meetings", "total number" | Increase top_k × 3, diversify by URI |
| `is_recency_question()` | "latest", "most recent", "current", "now" | Increase top_k × 2, OR query, recency boost |
| `is_analytical_question()` | "changed", "compared to", "reverted", "different" | Increase top_k × 5, use timeline directly |
| `is_update_question()` | "updated", "revised", "changed to" | Promote temporal extremes (newest) |

Sources: [src/memvid/ask.rs:568-660]()

---

## ACL Enforcement

The Ask system respects Access Control Lists (ACLs) by filtering results based on caller context.

**ACL Filtering in Ask**

```mermaid
graph TB
    subgraph "ACL Context"
        AclReq["AskRequest.acl_context<br/>tenant_id, user_id, roles"]
        AclMode["AskRequest.acl_enforcement_mode<br/>Audit | Enforce"]
    end
    
    subgraph "Filtering"
        ApplyACL["apply_acl_to_search_hits()"]
        CheckFrame["Check frame ACL rules"]
        FilterHits["Remove unauthorized hits<br/>if mode=Enforce"]
        AuditLog["Log access<br/>if mode=Audit"]
    end
    
    subgraph "Output"
        FilteredHits["Filtered Hits"]
        UpdateCount["Update total_hits<br/>if mode=Enforce"]
    end
    
    AclReq --> ApplyACL
    AclMode --> ApplyACL
    ApplyACL --> CheckFrame
    CheckFrame --> FilterHits
    CheckFrame --> AuditLog
    FilterHits --> FilteredHits
    AuditLog --> FilteredHits
    FilteredHits --> UpdateCount
```

Sources: [src/memvid/ask.rs:371-378](), [src/types/ask.rs:74-83]()

---

# Page: Encryption and Security

# Encryption and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/encryption/capsule.rs](src/encryption/capsule.rs)
- [src/encryption/capsule_stream.rs](src/encryption/capsule_stream.rs)
- [src/encryption/error.rs](src/encryption/error.rs)
- [src/encryption/mod.rs](src/encryption/mod.rs)
- [src/types/acl.rs](src/types/acl.rs)
- [src/types/verification.rs](src/types/verification.rs)
- [tests/encryption_capsule.rs](tests/encryption_capsule.rs)
- [tests/fixtures/legacy_test.mv2e](tests/fixtures/legacy_test.mv2e)

</details>



## Purpose and Scope

This document covers the security features in Memvid, including password-based encryption for `.mv2e` capsules and the Access Control List (ACL) system for tenant and role-based access control. For information about file integrity verification and crash recovery, see [Doctor and Repair System](#5.7). For information about the core file format structure, see [Internal File Structure](#5.1).

---

## Password-Based Encryption (.mv2e Capsules)

Memvid provides optional password-based encryption through the `encryption` feature flag. This allows `.mv2` files to be encrypted into `.mv2e` capsules for at-rest protection.

### Encryption Architecture

The encryption system uses industry-standard cryptographic primitives with streaming support for large files:

| Component | Algorithm | Configuration |
|-----------|-----------|---------------|
| Key Derivation | Argon2id | Memory-hard KDF with salt |
| Cipher | AES-256-GCM | Authenticated encryption |
| Chunk Size | 1 MB | Streaming encryption |
| Nonce Generation | OS RNG | Per-chunk nonce derivation |
| Key Management | Zeroization | Memory cleared after use |

The encryption module is feature-gated to avoid pulling crypto dependencies into builds that don't require encryption.

**Sources:** [src/encryption/mod.rs:1-18](), [src/encryption/capsule_stream.rs:1-14](), [README.md:158-159]()

### .mv2e File Format

Encrypted capsules use a custom format that supports streaming encryption and decryption without loading the entire file into memory:

```mermaid
graph TD
    subgraph "Encrypted Capsule (.mv2e)"
        Header["Mv2eHeader (fixed size)"]
        Header --> Magic["magic: MV2E (4 bytes)"]
        Header --> Version["version: u16"]
        Header --> KDF["kdf_algorithm: Argon2id"]
        Header --> Cipher["cipher_algorithm: Aes256Gcm"]
        Header --> Salt["salt: 32 bytes"]
        Header --> Nonce["nonce: 12 bytes (base)"]
        Header --> OrigSize["original_size: u64"]
        Header --> Reserved["reserved[0] = 0x01<br/>(streaming format flag)"]
        
        Body["Encrypted Body"]
        Body --> Chunk1["len0 (u32)"]
        Chunk1 --> Data1["chunk0 (ciphertext)"]
        Data1 --> Chunk2["len1 (u32)"]
        Chunk2 --> Data2["chunk1 (ciphertext)"]
        Data2 --> ChunkN["... (more chunks)"]
    end
    
    subgraph "Decrypted File (.mv2)"
        Plain["MV2\0 magic header"]
        Plain --> MV2Data["Standard .mv2 file structure"]
    end
    
    Header -.->|"derive_key(password, salt)"| Key["32-byte encryption key"]
    Key -.->|"zeroized after use"| Cleared["Memory cleared"]
    Body -.->|"decrypt with key + nonce"| Plain
```

**Diagram: .mv2e Capsule Format and Decryption Flow**

The `reserved[0]` byte is set to `0x01` to indicate the streaming framed format. Older one-shot encryption (now deprecated) used `reserved[0] = 0x00`.

**Sources:** [src/encryption/types.rs](), [src/encryption/capsule_stream.rs:16-18](), [src/encryption/capsule_stream.rs:36-45]()

### Lock and Unlock Operations

#### Locking (Encryption)

The `lock_file_stream` function encrypts an `.mv2` file into a `.mv2e` capsule:

```mermaid
graph LR
    Input[".mv2 file"]
    Input --> Validate["validate_mv2_file<br/>(check MV2\0 magic)"]
    Validate --> Salt["generate salt (32 bytes)<br/>generate base_nonce (12 bytes)"]
    Salt --> DeriveKey["derive_key<br/>(Argon2id)"]
    DeriveKey --> WriteHeader["write Mv2eHeader"]
    WriteHeader --> StreamLoop["streaming loop"]
    
    subgraph "Per-Chunk Processing"
        StreamLoop --> ReadChunk["read up to 1MB"]
        ReadChunk --> CalcNonce["calculate chunk nonce<br/>(base_nonce + chunk_index)"]
        CalcNonce --> Encrypt["encrypt with AES-256-GCM"]
        Encrypt --> WriteLen["write chunk length (u32)"]
        WriteLen --> WriteCipher["write ciphertext"]
        WriteCipher --> NextChunk{more data?}
        NextChunk -->|yes| ReadChunk
        NextChunk -->|no| Zeroize["zeroize key"]
    end
    
    Zeroize --> Output[".mv2e capsule"]
```

**Diagram: Lock (Encryption) Flow**

The nonce for each chunk is derived by appending the chunk index to the base nonce: `nonce[NONCE_SIZE - 8..].copy_from_slice(&chunk_index.to_be_bytes())` [src/encryption/capsule_stream.rs:68-68](). This ensures each chunk has a unique nonce while allowing streaming decryption.

**Sources:** [src/encryption/capsule_stream.rs:19-85](), [src/encryption/capsule.rs:14-20]()

#### Unlocking (Decryption)

The `unlock_file` function decrypts a `.mv2e` capsule back to `.mv2`:

```mermaid
graph LR
    Input[".mv2e capsule"]
    Input --> ReadHeader["read Mv2eHeader"]
    ReadHeader --> CheckFormat{header.reserved[0]<br/>== 0x01?}
    CheckFormat -->|yes| StreamDecrypt["unlock_file_stream"]
    CheckFormat -->|no| OneshotDecrypt["unlock_file_oneshot<br/>(legacy)"]
    
    subgraph "Streaming Decryption"
        StreamDecrypt --> DeriveKey["derive_key from<br/>header.salt"]
        DeriveKey --> Loop["decryption loop"]
        Loop --> ReadLen["read chunk_len (u32)"]
        ReadLen --> ReadCipher["read ciphertext"]
        ReadCipher --> CalcNonce["calculate nonce<br/>(header.nonce + chunk_index)"]
        CalcNonce --> Decrypt["decrypt with AES-256-GCM"]
        Decrypt --> WritePlain["write plaintext"]
        WritePlain --> More{more chunks?}
        More -->|yes| Loop
        More -->|no| ZeroizeKey["zeroize key"]
    end
    
    ZeroizeKey --> Validate["validate_mv2_bytes<br/>(check MV2\0 magic)"]
    Validate --> Output[".mv2 file"]
```

**Diagram: Unlock (Decryption) Flow**

Decryption failures (wrong password or corrupted data) result in an `EncryptionError::Decryption` error [src/encryption/error.rs:34-35](). The final plaintext is validated to ensure it has the correct `MV2\0` magic header [src/encryption/capsule.rs:122-127]().

**Sources:** [src/encryption/capsule.rs:22-97](), [src/encryption/capsule_stream.rs:87-138]()

### Cryptographic Details

#### Key Derivation (Argon2id)

The `derive_key` function uses Argon2id, a memory-hard key derivation function resistant to GPU and ASIC attacks:

```rust
// Pseudocode - actual implementation in src/encryption/crypto.rs
fn derive_key(password: &[u8], salt: &[32]u8) -> Result<[u8; 32]> {
    argon2::Argon2::new(
        argon2::Algorithm::Argon2id,
        argon2::Version::V0x13,
        argon2::Params::new(
            memory_cost_kb: 65536,  // 64 MB
            time_cost: 3,           // 3 iterations
            parallelism: 1,
        )
    ).hash_password_into(password, salt, &mut key)
}
```

**Sources:** [src/encryption/crypto.rs]()

#### Authenticated Encryption (AES-256-GCM)

Each chunk is encrypted with AES-256-GCM, which provides both confidentiality and authenticity:

- **Confidentiality:** Data is encrypted with AES-256 in Galois/Counter Mode
- **Authenticity:** Built-in authentication tag prevents tampering
- **Nonce uniqueness:** Per-chunk nonces derived from base nonce + index
- **Tag size:** 128-bit authentication tag appended to ciphertext

If the authentication tag doesn't match during decryption, the operation fails immediately, preventing use of corrupted or tampered data.

**Sources:** [src/encryption/crypto.rs]()

#### Key Zeroization

All encryption keys are cleared from memory after use using the `zeroize` crate, which prevents keys from lingering in memory or being swapped to disk:

**Sources:** [src/encryption/capsule_stream.rs:83-84](), [src/encryption/capsule_stream.rs:136](), [src/encryption/capsule.rs:76]()

### Encrypted File Detection

The lifecycle manager detects encrypted files early to provide actionable error messages:

**Sources:** [src/memvid/lifecycle.rs:308-319]()

When a user tries to open a `.mv2e` file with `Memvid::open`, they receive an `MemvidError::EncryptedFile` with a hint to run `memvid unlock <path>` instead of a confusing "invalid header" error.

---

## Access Control Lists (ACL)

The ACL system provides tenant-based isolation and role-based access control for multi-tenant deployments. ACL enforcement happens at search time, filtering results based on the requesting user's context.

### ACL Architecture

```mermaid
graph TB
    subgraph "Frame Storage"
        Frame["Frame with extra_metadata"]
        Frame --> TenantID["acl_tenant_id: tenant-a"]
        Frame --> Visibility["acl_visibility: restricted"]
        Frame --> ReadRoles["acl_read_roles: [admin, analyst]"]
        Frame --> ReadGroups["acl_read_groups: [eng, ops]"]
        Frame --> ReadPrincipals["acl_read_principals: [user-123]"]
    end
    
    subgraph "Search Request"
        Query["SearchRequest"]
        Query --> QueryText["query: search term"]
        Query --> ACLContext["acl_context"]
        ACLContext --> CtxTenant["tenant_id: tenant-a"]
        ACLContext --> CtxSubject["subject_id: user-456"]
        ACLContext --> CtxRoles["roles: [viewer]"]
        ACLContext --> CtxGroups["group_ids: [ops]"]
        Query --> EnforcementMode["acl_enforcement_mode"]
    end
    
    subgraph "ACL Evaluation"
        Eval["evaluate_acl_metadata"]
        Eval --> CheckTenant{tenant match?}
        CheckTenant -->|no| DenyCrossTenant["deny_cross_tenant"]
        CheckTenant -->|yes| CheckVisibility{visibility?}
        CheckVisibility -->|public| Allow["allow"]
        CheckVisibility -->|restricted| CheckAccess{principal OR<br/>role OR<br/>group match?}
        CheckAccess -->|yes| Allow
        CheckAccess -->|no| DenyRestricted["deny_restricted"]
    end
    
    subgraph "Enforcement"
        EnforcementMode --> Audit["Audit:<br/>log decisions,<br/>return all hits"]
        EnforcementMode --> Enforce["Enforce:<br/>filter denied hits,<br/>re-rank results"]
    end
    
    Query --> Eval
    Frame --> Eval
    Eval --> EnforcementMode
```

**Diagram: ACL Evaluation and Enforcement Flow**

**Sources:** [src/memvid/acl.rs:96-136](), [src/memvid/acl.rs:179-215]()

### ACL Metadata Schema

Frames can include ACL metadata in the `extra_metadata` field using these reserved keys:

| Metadata Key | Type | Description |
|--------------|------|-------------|
| `acl_tenant_id` | String | Tenant identifier (required for ACL) |
| `acl_visibility` | String | `"public"` or `"restricted"` |
| `acl_read_roles` | JSON Array | Roles that can read this frame |
| `acl_read_groups` | JSON Array | Groups that can read this frame |
| `acl_read_principals` | JSON Array | User IDs that can read this frame |

Example metadata for a restricted frame:

```json
{
  "acl_tenant_id": "tenant-a",
  "acl_visibility": "restricted",
  "acl_read_roles": "[\"admin\",\"analyst\"]",
  "acl_read_groups": "[\"eng\"]",
  "acl_read_principals": "[\"user-123\"]"
}
```

**Sources:** [src/types/acl.rs](), [src/memvid/acl.rs:217-240]()

### ACL Context

The `AclContext` structure represents the requesting user's identity and permissions:

```rust
// Pseudocode - actual definition in src/types/acl.rs
struct AclContext {
    tenant_id: Option<String>,      // Tenant the user belongs to
    subject_id: Option<String>,     // User ID / principal
    roles: Vec<String>,             // User's roles
    group_ids: Vec<String>,         // User's groups
}
```

Contexts are normalized before evaluation: strings are trimmed, lowercased, and deduplicated.

**Sources:** [src/types/acl.rs:34-47](), [src/memvid/acl.rs:154-177]()

### Enforcement Modes

The ACL system supports two enforcement modes:

#### Audit Mode

In audit mode, all search hits are returned, but ACL decisions are logged in the `AclFilterStats`:

```rust
struct AclFilterStats {
    allowed: usize,
    denied: usize,
    cross_tenant_denied: usize,
    missing_metadata: usize,
}
```

This mode is useful for testing ACL rules and auditing access patterns without affecting query results.

**Sources:** [src/memvid/acl.rs:10-32]()

#### Enforce Mode

In enforce mode, denied hits are removed from the results and remaining hits are re-ranked:

- **Validation:** `acl_context` must be provided, and `tenant_id` is required
- **Filtering:** Denied hits are removed from the response
- **Re-ranking:** Remaining hits are re-numbered (`rank = index + 1`)

If `acl_context` is missing or invalid in enforce mode, the search returns an `InvalidQuery` error.

**Sources:** [src/memvid/acl.rs:139-151]()

### ACL Decision Rules

The ACL evaluation logic follows these rules in order:

1. **No Context:** If no ACL context is provided, all frames are allowed (backward compatibility)
2. **Missing Metadata:** If a frame lacks required ACL metadata (`acl_tenant_id` or `acl_visibility`), it is denied
3. **Cross-Tenant:** If the frame's `tenant_id` doesn't match the context's `tenant_id`, it is denied
4. **Public Visibility:** If `acl_visibility == "public"`, the frame is allowed (same-tenant only)
5. **Restricted Visibility:** If `acl_visibility == "restricted"`, check for:
   - Principal match: context's `subject_id` in frame's `acl_read_principals`
   - Role match: any context role in frame's `acl_read_roles`
   - Group match: any context group in frame's `acl_read_groups`
   - If any match succeeds, allow; otherwise deny

```mermaid
flowchart TD
    Start["evaluate_acl_metadata"]
    Start --> HasContext{acl_context<br/>provided?}
    HasContext -->|no| AllowNoContext["allow (backward compat)"]
    HasContext -->|yes| ParseMeta["parse frame metadata"]
    ParseMeta --> ValidMeta{valid metadata?}
    ValidMeta -->|no| DenyMissing["deny_missing_metadata"]
    ValidMeta -->|yes| TenantMatch{tenant_id<br/>match?}
    TenantMatch -->|no| DenyCrossTenant["deny_cross_tenant"]
    TenantMatch -->|yes| VisibilityCheck{visibility?}
    VisibilityCheck -->|public| AllowPublic["allow"]
    VisibilityCheck -->|restricted| PrincipalCheck{subject_id in<br/>acl_read_principals?}
    PrincipalCheck -->|yes| AllowPrincipal["allow"]
    PrincipalCheck -->|no| RoleCheck{any role in<br/>acl_read_roles?}
    RoleCheck -->|yes| AllowRole["allow"]
    RoleCheck -->|no| GroupCheck{any group_id in<br/>acl_read_groups?}
    GroupCheck -->|yes| AllowGroup["allow"]
    GroupCheck -->|no| DenyRestricted["deny_restricted"]
```

**Diagram: ACL Decision Tree**

**Sources:** [src/memvid/acl.rs:179-215]()

### Search Integration

ACL filtering is integrated into the search flow via the `apply_acl_to_search_hits` method:

**Sources:** [src/memvid/acl.rs:96-136]()

This method is called after search results are retrieved but before they are returned to the caller. In enforce mode, the filtered results are returned; in audit mode, all results are returned with stats.

---

## Security Design Principles

### Feature Flag Isolation

The encryption module is gated behind the `encryption` feature flag to avoid imposing crypto dependencies on users who don't need at-rest encryption. This reduces binary size and attack surface.

**Sources:** [src/encryption/mod.rs:1-5]()

### Cross-Tenant Protection

The ACL system enforces strict tenant isolation at the search layer:

- **Tenant ID matching:** Frames from other tenants are always denied, regardless of permissions
- **Cross-tenant denial tracking:** The `cross_tenant_denied` counter in `AclFilterStats` helps audit cross-tenant access attempts
- **No cross-tenant public frames:** Even `public` frames require tenant ID match

This prevents information leakage between tenants in multi-tenant deployments.

**Sources:** [src/memvid/acl.rs:192-194]()

### Audit vs Enforce

The dual-mode ACL system allows gradual rollout of access controls:

1. **Development/Testing:** Use audit mode to validate ACL rules without breaking queries
2. **Staging:** Monitor `AclFilterStats` to ensure rules work as expected
3. **Production:** Switch to enforce mode for actual access control

This approach reduces the risk of misconfigured ACL rules blocking legitimate users.

**Sources:** [src/memvid/acl.rs:103-106]()

### Secure Defaults

- **Restricted by default:** Frames without `acl_visibility` are treated as having missing metadata and denied in enforce mode
- **Empty lists:** Missing `acl_read_roles`, `acl_read_groups`, or `acl_read_principals` default to empty sets (no access granted by that criterion)
- **Case-insensitive matching:** All ACL strings are normalized to lowercase to prevent case-sensitivity bypass attacks

**Sources:** [src/memvid/acl.rs:242-256](), [src/memvid/acl.rs:258-276]()

---

# Page: Doctor and Repair System

# Doctor and Repair System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [examples/text_embed_cache_bench.rs](examples/text_embed_cache_bench.rs)
- [examples/text_embedding.rs](examples/text_embedding.rs)
- [src/analysis/auto_tag.rs](src/analysis/auto_tag.rs)
- [src/analysis/ner.rs](src/analysis/ner.rs)
- [src/memvid/doctor.rs](src/memvid/doctor.rs)
- [src/memvid/helpers.rs](src/memvid/helpers.rs)
- [src/replay/mod.rs](src/replay/mod.rs)
- [src/search/tantivy/query.rs](src/search/tantivy/query.rs)
- [src/table/pdf_extractor.rs](src/table/pdf_extractor.rs)
- [src/types/embedding.rs](src/types/embedding.rs)
- [tests/crash_recovery.rs](tests/crash_recovery.rs)
- [tests/doctor_recovery.rs](tests/doctor_recovery.rs)

</details>



The Doctor and Repair System provides automated detection and recovery for corrupted .mv2 files. It implements a multi-phase recovery process that can repair header corruption, recover lost TOC data, replay uncommitted WAL entries, and rebuild search indexes from frame payloads.

For information about the WAL crash safety mechanism that prevents corruption during normal operation, see [Write-Ahead Log and Crash Safety](#5.3). For information about the file format structure that doctor validates, see [Internal File Structure](#5.1).

---

## Architecture Overview

The doctor system operates in two distinct phases: **planning** and **execution**. Planning analyzes the file to detect corruption and generate a recovery plan, while execution applies repairs in a carefully ordered sequence.

```mermaid
graph TB
    Entry["Memvid::doctor(path, options)"]
    Entry --> DoctorRun["doctor_run()"]
    
    subgraph Planning["Planning Phase"]
        DoctorRun --> Plan["doctor_plan()"]
        Plan --> Planner["DoctorPlanner"]
        Planner --> Probe["probe()"]
        
        Probe --> ProbeHeader["Read Header"]
        Probe --> ProbeTOC["Read/Recover TOC"]
        Probe --> ProbeWAL["Check WAL State"]
        Probe --> ProbeIndexes["Validate Indexes"]
        
        ProbeHeader --> PlanProbe["PlanProbe State"]
        ProbeTOC --> PlanProbe
        ProbeWAL --> PlanProbe
        ProbeIndexes --> PlanProbe
        
        PlanProbe --> GeneratePlan["compute()"]
        GeneratePlan --> DoctorPlan["DoctorPlan"]
    end
    
    subgraph Execution["Execution Phase"]
        DoctorRun --> Apply["doctor_apply()"]
        Apply --> DryRun{dry_run?}
        DryRun -->|Yes| PlanOnly["Return DoctorStatus::PlanOnly"]
        DryRun -->|No| Executor["DoctorExecutor"]
        
        Executor --> Phase1["Phase 1: HeaderHealing"]
        Phase1 --> Phase2["Phase 2: WalReplay"]
        Phase2 --> Phase3["Phase 3: Vacuum"]
        Phase3 --> Phase4["Phase 4: IndexRebuild"]
        Phase4 --> Phase5["Phase 5: Finalize"]
        Phase5 --> Phase6["Phase 6: Verify"]
        
        Phase6 --> Report["DoctorReport"]
    end
    
    DoctorPlan --> Apply
    PlanOnly --> FinalReport["DoctorReport"]
    Report --> FinalReport
```
Sources: [src/memvid/doctor.rs:76-87](), [src/memvid/doctor.rs:140-168](), [src/memvid/doctor.rs:170-360]()

---

## Core Components

| Component | Type | Purpose |
|-----------|------|---------|
| `DoctorPlanner` | Struct | Analyzes file state and generates recovery plan |
| `DoctorExecutor` | Struct | Executes recovery actions from plan |
| `PlanProbe` | Struct | Holds file analysis results (header, TOC, WAL, indexes) |
| `IndexProbe` | Struct | Tracks index rebuild requirements |
| `DoctorPlan` | Type | Describes all repair phases and actions |
| `DoctorReport` | Type | Contains execution results and verification status |

Sources: [src/memvid/doctor.rs:52-74](), [src/memvid/doctor.rs:170-178]()

---

## Recovery Phases

The doctor executes repairs in a fixed order to ensure data consistency. Phases are only included in the plan if needed based on detected corruption.

```mermaid
graph LR
    subgraph Phase1["Phase 1: HeaderHealing"]
        HealPointer["HealHeaderPointer<br/>Fix footer_offset"]
        HealChecksum["HealTocChecksum<br/>Update toc_checksum"]
    end
    
    subgraph Phase2["Phase 2: WalReplay"]
        ReplayWal["ReplayWal<br/>Commit pending records"]
    end
    
    subgraph Phase3["Phase 3: Vacuum"]
        VacuumCompaction["VacuumCompaction<br/>Remove deleted frames"]
    end
    
    subgraph Phase4["Phase 4: IndexRebuild"]
        RebuildTime["RebuildTimeIndex"]
        RebuildLex["RebuildLexIndex"]
        RebuildVec["RebuildVecIndex"]
    end
    
    subgraph Phase5["Phase 5: Finalize"]
        RecomputeToc["RecomputeToc<br/>Persist manifests"]
        UpdateHeader["UpdateHeader<br/>Update pointers"]
    end
    
    subgraph Phase6["Phase 6: Verify"]
        DeepVerify["DeepVerify<br/>Validate repair"]
    end
    
    Phase1 --> Phase2
    Phase2 --> Phase3
    Phase3 --> Phase4
    Phase4 --> Phase5
    Phase5 --> Phase6
```

### Phase Execution Order

| Phase | Kind | When Included | Critical Actions |
|-------|------|---------------|------------------|
| 1 | `HeaderHealing` | Header pointer or checksum mismatch | Fix `footer_offset`, update `toc_checksum` |
| 2 | `WalReplay` | Pending WAL records detected | Commit uncommitted changes |
| 3 | `Vacuum` | `options.vacuum == true` | Compact deleted frames before index rebuild |
| 4 | `IndexRebuild` | Index missing or rebuild requested | Rebuild time/lex/vec indexes from frames |
| 5 | `Finalize` | Any changes made | Rewrite TOC footer, update header |
| 6 | `Verify` | Always | Deep verification of repaired file |

**Note**: Vacuum runs **before** index rebuild to prevent orphaning segments. This ordering was fixed in [src/memvid/doctor.rs:296-316]() to ensure index rebuild writes fresh indexes after frames are compacted.

Sources: [src/memvid/doctor.rs:196-349](), [src/types/doctor.rs]() (DoctorPhaseKind)

---

## Corruption Detection

The planning phase probes the file to detect various corruption types. Each finding is classified by severity (Error, Warning, Info).

### Finding Codes

| Code | Severity | Meaning | Recovery Strategy |
|------|----------|---------|-------------------|
| `HeaderDecodeFailure` | Error | Cannot parse header bytes | Fatal - file unrecoverable without aggressive scan |
| `HeaderFooterOffsetMismatch` | Warning | `header.footer_offset` != actual TOC position | Scan for `MV2FOOT!` magic and fix pointer |
| `HeaderTocChecksumMismatch` | Warning | `header.toc_checksum` != `toc.toc_checksum` | Recompute and update checksum |
| `TocDecodeFailure` | Error | Cannot parse TOC at `footer_offset` | Use `recover_toc()` to scan for valid footer |
| `TocChecksumMismatch` | Error | TOC checksum verification failed | Attempt recovery, may need rebuild |
| `WalHasPendingRecords` | Warning | Uncommitted WAL entries exist | Replay via `commit_from_records()` |
| `TimeIndexMissing` | Info | No time index manifest | Rebuild from frame timestamps |
| `LexIndexMissing` | Info | No lex index manifest | Rebuild from frame search text |
| `VecIndexMissing` | Info | No vec index manifest | Rebuild from frame embeddings |

Sources: [src/memvid/doctor.rs:362-475](), [src/types/doctor.rs]() (DoctorFindingCode)

---

## Aggressive Recovery Strategies

### Header Pointer Repair

When `header.footer_offset` is corrupted (pointing outside file bounds or to invalid data), doctor performs a backward scan to locate the TOC footer.

```mermaid
graph TB
    Start["Corrupted footer_offset"]
    Start --> LoadFile["Load file into memory"]
    LoadFile --> ScanBackward["scan_for_footer()"]
    
    ScanBackward --> SearchMagic["Search backwards for<br/>MV2FOOT! magic bytes"]
    SearchMagic --> FoundMagic{Found?}
    
    FoundMagic -->|Yes| LoadFooter["Load FooterSlice"]
    FoundMagic -->|No| Failed["Recovery Failed"]
    
    LoadFooter --> ValidateChecksum["Validate TOC checksum"]
    ValidateChecksum --> ChecksumOK{Valid?}
    
    ChecksumOK -->|Yes| DecodeTOC["Decode TOC"]
    ChecksumOK -->|No| SearchNext["Continue searching backwards"]
    SearchNext --> SearchMagic
    
    DecodeTOC --> UpdateHeader["Update header.footer_offset"]
    UpdateHeader --> Success["Recovery Successful"]
```

The scanner reads the file in reverse, looking for the `MV2FOOT!` magic bytes that terminate every valid TOC footer. Once found, it validates the checksum before accepting the TOC as valid.

Sources: [src/memvid/doctor.rs:700-752](), [src/footer.rs]() (find_last_valid_footer)

### WAL Corruption Recovery

If the WAL region contains corrupted data that cannot be parsed, doctor rebuilds a clean WAL by zeroing the region.

```mermaid
graph TB
    Detect["WAL parse failure during probe()"]
    Detect --> TryRecover["try_recover_from_wal_corruption()"]
    
    TryRecover --> OpenFile["Open file with exclusive lock"]
    OpenFile --> ReadHeader["Read header"]
    ReadHeader --> ZeroWAL["Zero entire WAL region<br/>(wal_offset to wal_offset+wal_size)"]
    
    ZeroWAL --> ResetState["Reset header:<br/>wal_checkpoint_pos = 0<br/>wal_sequence = 0"]
    ResetState --> WriteHeader["Persist header"]
    WriteHeader --> Sync["fsync to disk"]
    Sync --> TryOpen["Attempt Memvid::try_open()"]
    
    TryOpen --> OpenOK{Success?}
    OpenOK -->|Yes| Recovered["WAL rebuilt, file usable"]
    OpenOK -->|No| Failed["Recovery failed"]
```

This strategy discards any uncommitted changes but allows the file to be opened. Since properly committed data is stored in the TOC region (not WAL), committed frames remain intact.

Sources: [src/memvid/doctor.rs:89-138](), [tests/doctor_recovery.rs:418-465]()

---

## Index Rebuilding

The doctor can rebuild search indexes from frame payloads when indexes are missing, corrupted, or explicitly requested via `DoctorOptions`.

### Time Index Rebuild

```mermaid
graph LR
    Start["rebuild_time_index()"]
    Start --> CollectFrames["Iterate active frames"]
    CollectFrames --> ExtractTimestamps["Extract frame.timestamp"]
    ExtractTimestamps --> BuildEntries["Build TimeIndexEntry list"]
    BuildEntries --> SerializeIndex["Serialize to bytes"]
    SerializeIndex --> WriteRegion["Write to file at data_end"]
    WriteRegion --> UpdateManifest["Update toc.time_index"]
    UpdateManifest --> IncrementDataEnd["data_end += bytes_written"]
```
Sources: [src/memvid/doctor.rs:877-936]()

### Lexical Index Rebuild (Tantivy)

```mermaid
graph LR
    Start["rebuild_lex_index()"]
    Start --> InitTantivy["Initialize TantivyEngine"]
    InitTantivy --> IterateFrames["Iterate active frames"]
    IterateFrames --> ExtractText["Extract search_text from<br/>frame payload"]
    ExtractText --> IndexDoc["tantivy.index_frame()"]
    IndexDoc --> MoreFrames{More?}
    MoreFrames -->|Yes| IterateFrames
    MoreFrames -->|No| Commit["tantivy.commit_index()"]
    Commit --> Persist["Persist segments to file"]
    Persist --> UpdateManifest["Update toc.segment_catalog.tantivy_segments"]
```

The rebuild skips frames without text content and handles extraction failures gracefully. The Tantivy index is materialized to disk in the standard segment format.

Sources: [src/memvid/doctor.rs:938-1062]()

### Vector Index Rebuild

```mermaid
graph LR
    Start["rebuild_vec_index()"]
    Start --> CollectEmbeddings["Iterate active frames"]
    CollectEmbeddings --> ExtractVectors["Extract vec_embedding from<br/>frame extra_metadata"]
    CollectEmbeddings --> FrameSearchText["Memvid::frame_search_text()"]
    ExtractVectors --> ParseJSON["Parse JSON array"]
    ParseJSON --> ValidateDim["Validate dimension consistency"]
    ValidateDim --> AddToIndex["VecIndex::add()"]
    AddToIndex --> MoreFrames{More?}
    MoreFrames -->|Yes| CollectEmbeddings
    MoreFrames -->|No| SerializeIndex["Serialize VecIndex"]
    SerializeIndex --> WriteRegion["Write to file"]
    WriteRegion --> UpdateManifest["Update toc.indexes.vec"]
```

Vector rebuild requires all embeddings to have the same dimension. If dimension mismatches are detected, the rebuild fails. The `Memvid::frame_search_text()` method is used to retrieve the text content for a frame, which might be used in conjunction with embedding generation if the vector index is being rebuilt from scratch and embeddings need to be re-generated.

Sources: [src/memvid/doctor.rs:1064-1159](), [src/memvid/helpers.rs:157-165]()

---

## API Reference

### Main Entry Point

```rust
impl Memvid {
    pub fn doctor(path: &Path, options: DoctorOptions) -> Result<DoctorReport>
}
```
Sources: [src/memvid/lifecycle.rs]() (Memvid struct)

### DoctorOptions

| Field | Type | Default | Purpose |
|-------|------|---------|---------|
| `rebuild_time_index` | `bool` | `false` | Force time index rebuild |
| `rebuild_lex_index` | `bool` | `false` | Force lex index rebuild |
| `rebuild_vec_index` | `bool` | `false` | Force vec index rebuild |
| `vacuum` | `bool` | `false` | Compact deleted frames before rebuild |
| `dry_run` | `bool` | `false` | Generate plan without executing |
| `quiet` | `bool` | `false` | Suppress debug output |

Sources: [src/types/doctor.rs]() (DoctorOptions)

### DoctorReport

```rust
pub struct DoctorReport {
    pub plan: DoctorPlan,
    pub status: DoctorStatus,
    pub phases: Vec<DoctorPhaseReport>,
    pub findings: Vec<DoctorFinding>,
    pub metrics: DoctorMetrics,
    pub verification: Option<VerificationReport>,
}
```

#### DoctorStatus Enum

| Variant | Meaning |
|---------|---------|
| `Clean` | No corruption detected, no repairs needed |
| `Healed` | Corruption detected and successfully repaired |
| `Failed` | Corruption detected but repair failed |
| `PlanOnly` | Dry run - plan generated but not executed |

Sources: [src/types/doctor.rs]() (DoctorReport, DoctorStatus)

---

## Recovery Scenarios

### Scenario 1: WAL Corruption Recovery

**Test**: `doctor_recovers_corrupted_wal`

```mermaid
sequenceDiagram
    participant Test
    participant Doctor
    participant File
    
    Test->>File: Create valid .mv2
    Test->>File: Corrupt WAL region (0xFF bytes)
    Test->>Doctor: doctor(path, options)
    
    Doctor->>File: Attempt open
    File-->>Doctor: WAL parse error
    Doctor->>Doctor: try_recover_from_wal_corruption()
    Doctor->>File: Zero WAL region
    Doctor->>File: Reset header.wal_checkpoint_pos = 0
    Doctor->>File: fsync
    Doctor->>File: Attempt Memvid::try_open()
    File-->>Doctor: Success
    
    Doctor-->>Test: DoctorStatus::Healed
```
Sources: [tests/doctor_recovery.rs:418-465]()

### Scenario 2: Header Pointer Corruption

**Test**: `doctor_repairs_header_pointer`

```mermaid
sequenceDiagram
    participant Test
    participant Doctor
    participant File
    
    Test->>File: Create valid .mv2
    Test->>File: Corrupt header.footer_offset = u64::MAX
    Test->>Doctor: doctor(path, options)
    
    Doctor->>File: Read header
    Doctor->>File: Attempt read TOC at footer_offset
    File-->>Doctor: Out of bounds error
    
    Doctor->>Doctor: scan_for_footer()
    Doctor->>File: Load entire file into memory
    Doctor->>File: Search backwards for MV2FOOT!
    File-->>Doctor: Found at offset X
    
    Doctor->>Doctor: Validate TOC checksum
    Doctor->>File: Update header.footer_offset = X
    Doctor->>File: Persist header
    
    Doctor-->>Test: DoctorStatus::Healed
```
Sources: [tests/doctor_recovery.rs:473-505]()

### Scenario 3: TOC Recovery via Magic Scan

**Test**: `doctor_recovers_corrupted_toc`

```mermaid
sequenceDiagram
    participant Test
    participant Doctor
    participant File
    
    Test->>File: Create valid .mv2
    Test->>File: Corrupt footer magic (last 8 bytes)
    Test->>Doctor: doctor(path, options)
    
    Doctor->>File: Read header
    Doctor->>File: Attempt read TOC at footer_offset
    File-->>Doctor: Magic mismatch error
    
    Doctor->>Doctor: recover_toc(hint=footer_offset)
    Doctor->>File: Scan for valid MV2FOOT! near hint
    File-->>Doctor: Found valid footer
    
    Doctor->>Doctor: Parse TOC
    Doctor->>File: Update header if needed
    
    Doctor-->>Test: DoctorStatus::Healed
```
Sources: [tests/doctor_recovery.rs:513-543]()

### Scenario 4: Index Rebuild from Frames

**Test**: `doctor_rebuilds_tantivy_index`

```mermaid
sequenceDiagram
    participant Test
    participant Doctor
    participant TantivyEngine
    participant File
    
    Test->>File: Create .mv2 with 100 docs
    Test->>Doctor: doctor(path, rebuild_lex_index=true)
    
    Doctor->>Doctor: probe() - detect valid TOC
    Doctor->>Doctor: compute() - plan IndexRebuild phase
    Doctor->>Doctor: execute()
    
    Doctor->>TantivyEngine: Initialize engine
    
    loop For each active frame
        Doctor->>File: Load frame payload
        Doctor->>Doctor: Extract search_text
        Doctor->>TantivyEngine: index_frame(frame_id, text)
    end
    
    Doctor->>TantivyEngine: commit_index()
    TantivyEngine->>File: Write segments to data_end
    
    Doctor->>File: Update toc.segment_catalog.tantivy_segments
    Doctor->>File: Rewrite TOC footer
    Doctor->>File: Update header
    
    Doctor-->>Test: DoctorStatus::Healed
    
    Test->>File: Open and search
    File-->>Test: Results found
```
Sources: [tests/doctor_recovery.rs:24-143]()

---

## Integration with Lifecycle

The doctor system integrates with normal file opening through the `lifecycle` module. When TOC recovery is needed during open, it's performed automatically.

```mermaid
graph TB
    OpenFile["Memvid::open(path)"]
    OpenFile --> ReadHeader["HeaderCodec::read()"]
    ReadHeader --> ReadTOC["read_toc(&file, &header)"]
    
    ReadTOC --> TOCValid{Valid?}
    TOCValid -->|Yes| Continue["Normal open flow"]
    
    TOCValid -->|No| LogRecovery["Log: attempting recovery"]
    LogRecovery --> RecoverTOC["recover_toc(&file, footer_offset)"]
    
    RecoverTOC --> RecoverOK{Success?}
    RecoverOK -->|Yes| UpdateHeader["Update header.footer_offset<br/>header.toc_checksum"]
    RecoverOK -->|No| Error["Return Err(MemvidError)"]
    
    UpdateHeader --> PersistHeader["crate::persist_header()"]
    PersistHeader --> Continue
    
    Continue --> LoadIndexes["Load indexes"]
    LoadIndexes --> ReturnMemvid["Return Memvid"]
```

This automatic recovery is limited to TOC restoration. For more complex repairs (WAL corruption, index rebuilding), explicit `Memvid::doctor()` calls are required.

Sources: [src/memvid/lifecycle.rs:322-336](), [src/memvid/lifecycle.rs:14]() (recover_toc import)

---

## Verification System

After repairs are applied, the verification phase performs deep integrity checks:

| Check | Purpose |
|-------|---------|
| Header validity | Magic bytes, version, offset bounds |
| TOC checksum | Blake3 hash matches TOC contents |
| Frame payload bounds | All payloads within file |
| Index integrity | Manifests point to valid regions |
| Segment catalog | No overlapping segments |

Sources: [src/memvid/doctor.rs:1161-1340]()

---

## Limitations and Edge Cases

### Unrecoverable Corruption

Some corruption scenarios cannot be automatically repaired:

1.  **Complete TOC destruction**: If the TOC region is overwritten and no valid footer magic exists in the file, recovery fails. Test case: `doctor_handles_missing_footer` [tests/doctor_recovery.rs:552-579]()

2.  **Frame payload corruption**: Doctor does not attempt to repair corrupted frame payloads. If a payload is unreadable, the frame is skipped during index rebuild.

3.  **Dimension mismatches**: Vector index rebuild fails if embeddings have inconsistent dimensions across frames. This is checked by `Memvid::effective_vec_index_dimension()` [src/memvid/helpers.rs:35-76]().

### Windows File Locking

Tests include `windows_file_handle_delay()` [tests/doctor_recovery.rs:12-22]() to prevent file handle conflicts during cleanup. Windows file locking requires extra time for Tantivy to release handles before `TempDir` cleanup.

Sources: [tests/doctor_recovery.rs:12-22]()

---

## Command Line Usage

The doctor system is accessible via the memvid CLI:

```bash
# Analyze file and show repair plan (dry run)
memvid doctor --dry-run memory.mv2

# Repair file with index rebuilds
memvid doctor --rebuild-lex --rebuild-time memory.mv2

# Compact deleted frames before rebuild
memvid doctor --vacuum --rebuild-lex memory.mv2
```
Sources: CLI usage is implied from DoctorOptions API design

---

# Page: Embedding Systems

# Embedding Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [data/frequency_bigramdictionary_en_243_342.txt](data/frequency_bigramdictionary_en_243_342.txt)
- [data/frequency_dictionary_en_82_765.txt](data/frequency_dictionary_en_82_765.txt)
- [examples/openai_embedding.rs](examples/openai_embedding.rs)
- [examples/simd_benchmark.rs](examples/simd_benchmark.rs)
- [examples/text_embed_cache_bench.rs](examples/text_embed_cache_bench.rs)
- [examples/text_embedding.rs](examples/text_embedding.rs)
- [src/api_embed.rs](src/api_embed.rs)
- [src/clip.rs](src/clip.rs)
- [src/simd.rs](src/simd.rs)
- [src/text_embed.rs](src/text_embed.rs)
- [src/types/embedding.rs](src/types/embedding.rs)
- [src/vec_pq.rs](src/vec_pq.rs)
- [tests/crash_recovery.rs](tests/crash_recovery.rs)
- [tests/doctor_recovery.rs](tests/doctor_recovery.rs)

</details>



## Purpose and Scope

This document describes Memvid's embedding generation systems, which convert text and images into high-dimensional vectors for semantic search. It covers the local text embedding implementation (`LocalTextEmbedder`), CLIP visual embeddings, caching strategies, and memory management.

For information about how embeddings are stored and searched, see [Search Indexes](#5.2). For the API-based embedding providers (OpenAI), see the `api_embed` feature documentation.

## Architecture Overview

```mermaid
graph TB
    subgraph "Text Embedding Pipeline"
        TextInput["Text Input"]
        TextClean["SymSpell Cleanup<br/>(PDF artifacts)"]
        LocalText["LocalTextEmbedder"]
        TextModels["ONNX Models<br/>BGE/Nomic/GTE"]
        TextCache["LRU Cache"]
        
        TextInput --> TextClean
        TextClean --> LocalText
        LocalText --> TextModels
        LocalText --> TextCache
    end
    
    subgraph "Visual Embedding Pipeline"
        ImageInput["Image/PDF Input"]
        ImageFilter["filter_junk_images<br/>MIN_IMAGE_DIM=64"]
        ClipModel["ClipModel"]
        VisionModels["ONNX Vision Models<br/>MobileCLIP/SigLIP"]
        
        ImageInput --> ImageFilter
        ImageFilter --> ClipModel
        ClipModel --> VisionModels
    end
    
    subgraph "Lazy Loading & Memory"
        SessionMutex["Mutex<Option<Session>>"]
        TokenizerMutex["Mutex<Option<Tokenizer>>"]
        LastUsed["last_used: Mutex<Instant>"]
        Unload["maybe_unload()<br/>MODEL_UNLOAD_TIMEOUT=5min"]
        
        SessionMutex --> Unload
        TokenizerMutex --> Unload
        LastUsed --> Unload
    end
    
    subgraph "Storage"
        VecIndex["VecIndex<br/>(Vec/HNSW)"]
        ClipIndex["ClipIndex<br/>(L2 distance)"]
    end
    
    LocalText --> VecIndex
    ClipModel --> ClipIndex
    
    TextModels -.-> SessionMutex
    VisionModels -.-> SessionMutex
```

**Sources:** [src/text_embed.rs:1-932](), [src/clip.rs:1-1200]()

## Text Embedding System

### LocalTextEmbedder Architecture

The `LocalTextEmbedder` struct provides local text embedding generation using ONNX Runtime. It implements lazy loading to minimize memory usage and includes an LRU cache to avoid redundant inference.

| Component | Type | Purpose |
|-----------|------|---------|
| `config` | `TextEmbedConfig` | Model configuration (name, paths, offline mode) |
| `model_info` | `&'static TextEmbedModelInfo` | Metadata (dimensions, URLs) |
| `session` | `Mutex<Option<Session>>` | Lazy-loaded ONNX session |
| `tokenizer` | `Mutex<Option<Tokenizer>>` | Lazy-loaded tokenizer |
| `last_used` | `Mutex<Instant>` | Timestamp for auto-unload |
| `cache` | `Mutex<Option<EmbeddingCache>>` | Optional LRU cache |

```mermaid
graph TB
    Client["Client Code"]
    Embedder["LocalTextEmbedder"]
    LoadSession["load_session()"]
    LoadTokenizer["load_tokenizer()"]
    EncodeText["encode_text(text)"]
    Cache["EmbeddingCache"]
    OnnxSession["ort::Session"]
    Tokenizer["tokenizers::tokenizer::Tokenizer"]
    
    Client -->|"embed_text()"| Embedder
    Embedder -->|"check cache"| Cache
    Cache -->|"miss"| EncodeText
    EncodeText -->|"ensure loaded"| LoadSession
    EncodeText -->|"ensure loaded"| LoadTokenizer
    LoadSession -->|"lazy init"| OnnxSession
    LoadTokenizer -->|"lazy init"| Tokenizer
    EncodeText -->|"tokenize"| Tokenizer
    EncodeText -->|"run inference"| OnnxSession
    EncodeText -->|"store result"| Cache
```

**Sources:** [src/text_embed.rs:419-452](), [src/text_embed.rs:506-550](), [src/text_embed.rs:607-802]()

### Model Registry

Text embedding models are registered in `TEXT_EMBED_MODELS` with verified HuggingFace URLs:

| Model Name | Dimensions | Size | Use Case |
|------------|-----------|------|----------|
| `bge-small-en-v1.5` | 384 | ~120MB | Default, fast, good quality |
| `bge-base-en-v1.5` | 768 | ~420MB | Better quality, still fast |
| `nomic-embed-text-v1.5` | 768 | ~530MB | Versatile, various tasks |
| `gte-large` | 1024 | ~1.3GB | Highest quality |

Each `TextEmbedModelInfo` contains:
- `name`: Model identifier
- `model_url`: HuggingFace ONNX model URL
- `tokenizer_url`: HuggingFace tokenizer JSON URL
- `dims`: Embedding dimensions
- `max_tokens`: Maximum sequence length (typically 512)
- `is_default`: Whether this is the default model

**Sources:** [src/text_embed.rs:154-227]()

### ONNX Runtime Integration

Memvid uses the `ort` crate for ONNX Runtime inference. On macOS, stderr is suppressed during model loading to hide harmless "Context leak detected" warnings from Apple's tracing infrastructure.

```mermaid
graph LR
    Init["ensure_ort_init()"]
    Global["ORT_INIT: Lazy<()>"]
    Suppress["StderrSuppressor"]
    Builder["Session::builder()"]
    Session["ort::session::Session"]
    
    Init --> Global
    Global --> Suppress
    Suppress --> Builder
    Builder -->|"with_optimization_level(Level3)"| Session
    Builder -->|"with_intra_threads(4)"| Session
    Builder -->|"commit_from_file()"| Session
```

The session creation process:
1. **Global initialization**: `ensure_ort_init()` forces early ONNX Runtime init with stderr suppressed [src/text_embed.rs:129-132]()
2. **Session builder configuration**:
   - `GraphOptimizationLevel::Level3` for maximum optimization [src/text_embed.rs:520]()
   - `with_intra_threads(4)` for parallelism [src/text_embed.rs:521]()
3. **Model loading**: `commit_from_file()` loads the ONNX model from disk [src/text_embed.rs:522]()

**Sources:** [src/text_embed.rs:109-132](), [src/text_embed.rs:506-550](), [src/text_embed.rs:48-107]()

### Lazy Loading and Session Management

Models are not loaded until first use. This minimizes memory footprint and startup time.

```mermaid
sequenceDiagram
    participant Client
    participant Embedder as LocalTextEmbedder
    participant Session as Mutex<Option<Session>>
    participant Tokenizer as Mutex<Option<Tokenizer>>
    participant LastUsed as Mutex<Instant>
    
    Client->>Embedder: embed_text("hello")
    Embedder->>Session: lock()
    alt session is None
        Embedder->>Embedder: load_session()
        Embedder->>Session: store(Session)
    end
    Embedder->>Tokenizer: lock()
    alt tokenizer is None
        Embedder->>Embedder: load_tokenizer()
        Embedder->>Tokenizer: store(Tokenizer)
    end
    Embedder->>LastUsed: update to Instant::now()
    Embedder->>Client: Vec<f32>
    
    Note over Embedder,LastUsed: After 5 minutes idle...
    Client->>Embedder: maybe_unload()
    Embedder->>LastUsed: check elapsed time
    alt elapsed > MODEL_UNLOAD_TIMEOUT
        Embedder->>Session: set to None
        Embedder->>Tokenizer: set to None
    end
```

The `MODEL_UNLOAD_TIMEOUT` is set to 5 minutes [src/text_embed.rs:144](). Auto-unloading is checked via `maybe_unload()` [src/text_embed.rs:843-864]().

**Sources:** [src/text_embed.rs:419-452](), [src/text_embed.rs:843-877]()

### Embedding Cache

The `EmbeddingCache` struct implements an LRU cache to avoid redundant inference for repeated text:

| Field | Type | Purpose |
|-------|------|---------|
| `cache` | `HashMap<u64, Vec<f32>>` | Maps text hash to embedding |
| `lru_queue` | `VecDeque<u64>` | Tracks access order (front = most recent) |
| `capacity` | `usize` | Maximum number of cached embeddings |
| `hits` | `usize` | Cache hit counter |
| `misses` | `usize` | Cache miss counter |

```mermaid
graph TB
    Text["Input Text"]
    Hash["cache_key(text)<br/>DefaultHasher"]
    Get["cache.get(key)"]
    Hit["Cache Hit<br/>hits++"]
    Miss["Cache Miss<br/>misses++"]
    Generate["encode_text()<br/>ONNX inference"]
    Insert["cache.insert(key, embedding)"]
    Evict["Evict LRU<br/>if at capacity"]
    Return["Return Vec<f32>"]
    
    Text --> Hash
    Hash --> Get
    Get -->|found| Hit
    Get -->|not found| Miss
    Hit --> Return
    Miss --> Generate
    Generate --> Insert
    Insert -->|at capacity| Evict
    Insert --> Return
```

Cache statistics are exposed via `cache_stats()` which returns `CacheStats` with hit rate calculation [src/text_embed.rs:816-822]().

**Sources:** [src/text_embed.rs:308-408](), [src/text_embed.rs:600-620](), [examples/text_embed_cache_bench.rs:1-140]()

## Visual Embedding System

### CLIP Architecture

The `ClipModel` struct provides visual embedding generation for images and PDF pages. It uses separate vision and text encoders.

| Component | Type | Purpose |
|-----------|------|---------|
| `config` | `ClipConfig` | Model name, models directory, offline mode |
| `model_info` | `&'static ClipModelInfo` | Model metadata (dims, URLs) |
| `vision_session` | `Mutex<Option<Session>>` | Lazy-loaded vision encoder |
| `text_session` | `Mutex<Option<Session>>` | Lazy-loaded text encoder |
| `tokenizer` | `Mutex<Option<Tokenizer>>` | Lazy-loaded CLIP tokenizer |
| `last_used` | `Mutex<Instant>` | Timestamp for auto-unload |

```mermaid
graph TB
    subgraph "CLIP Model"
        Vision["vision_session<br/>ONNX Vision Encoder"]
        Text["text_session<br/>ONNX Text Encoder"]
        Tok["tokenizer<br/>BPE Tokenizer"]
    end
    
    subgraph "Input Processing"
        Image["DynamicImage"]
        Resize["resize(input_resolution)<br/>FilterType::Triangle"]
        Normalize["normalize_image()<br/>mean=[0.48145466, ...]"]
        Array["ndarray::Array4<f32>"]
    end
    
    subgraph "Output"
        VisionEmbed["Vision Embedding<br/>512d or 768d"]
        TextEmbed["Text Embedding<br/>512d or 768d"]
        L2Norm["l2_normalize()"]
    end
    
    Image --> Resize
    Resize --> Normalize
    Normalize --> Array
    Array --> Vision
    Vision --> VisionEmbed
    VisionEmbed --> L2Norm
    
    Text --> TextEmbed
    TextEmbed --> L2Norm
```

**Sources:** [src/clip.rs:586-878](), [src/clip.rs:943-1088]()

### Model Registry

CLIP models are registered in `CLIP_MODELS`:

| Model Name | Dims | Vision Size | Text Size | Input Resolution |
|-----------|------|-------------|-----------|------------------|
| `mobileclip-s2` | 512 | 71.7 MB | 127 MB | 256x256 |
| `mobileclip-s2-int8` | 512 | 36.7 MB | 64.1 MB | 256x256 |
| `siglip-base` | 768 | 99.5 MB | 111 MB | 224x224 |

The default model is `mobileclip-s2` (fp16) which provides the best compatibility across platforms. INT8 models require platform-specific ONNX operators that may not be available everywhere.

**Sources:** [src/clip.rs:136-221]()

### Image Filtering

Before embedding, images are filtered to remove junk (icons, dividers, solid backgrounds) using `filter_junk_images()`:

| Filter | Threshold | Purpose |
|--------|-----------|---------|
| Minimum dimension | `MIN_IMAGE_DIM = 64` | Skip tiny icons/bullets |
| Aspect ratio | `MAX_ASPECT_RATIO = 10.0` | Skip dividers/lines |
| Color variance | `MIN_COLOR_VARIANCE = 0.01` | Skip solid backgrounds |

```mermaid
graph TD
    Images["Vec<Image>"]
    Filter["filter_junk_images()"]
    CheckDim["width >= 64<br/>height >= 64"]
    CheckAspect["aspect in<br/>1/10 to 10"]
    CheckVariance["color_variance<br/>>= 0.01"]
    Keep["Keep Image"]
    Discard["Discard"]
    
    Images --> Filter
    Filter --> CheckDim
    CheckDim -->|pass| CheckAspect
    CheckDim -->|fail| Discard
    CheckAspect -->|pass| CheckVariance
    CheckAspect -->|fail| Discard
    CheckVariance -->|pass| Keep
    CheckVariance -->|fail| Discard
```

**Sources:** [src/clip.rs:91-121](), [src/clip.rs:462-503]()

## Memory Management

### Lazy Loading Pattern

Both `LocalTextEmbedder` and `ClipModel` use the same lazy loading pattern:

1. **Initial state**: `Mutex<Option<T>>` fields are `None`
2. **First use**: `load_session()` / `load_tokenizer()` check if already loaded
3. **Load on demand**: If `None`, load from disk and store in `Mutex`
4. **Update timestamp**: Set `last_used` to `Instant::now()`
5. **Reuse**: Subsequent calls reuse the loaded models

```mermaid
stateDiagram-v2
    [*] --> Unloaded: new()
    Unloaded --> Loading: first embed_text()
    Loading --> Loaded: models ready
    Loaded --> Loaded: subsequent calls
    Loaded --> Unloaded: maybe_unload()<br/>after 5min idle
    Unloaded --> [*]: drop()
```

**Sources:** [src/text_embed.rs:419-452](), [src/clip.rs:614-632]()

### Auto-Unload Mechanism

The `maybe_unload()` method checks if the model has been idle for longer than `MODEL_UNLOAD_TIMEOUT` (5 minutes):

```rust
// Simplified from src/text_embed.rs:843-864
pub fn maybe_unload(&self) -> Result<()> {
    let last_used = self.last_used.lock()?;
    
    if last_used.elapsed() > MODEL_UNLOAD_TIMEOUT {
        // Unload session
        if let Ok(mut guard) = self.session.lock() {
            *guard = None;
        }
        
        // Unload tokenizer
        if let Ok(mut guard) = self.tokenizer.lock() {
            *guard = None;
        }
    }
    
    Ok(())
}
```

This mechanism is crucial for memory-efficient operation when multiple embedding models might be configured but not all are actively used.

**Sources:** [src/text_embed.rs:843-877](), [src/clip.rs:1130-1162]()

## EmbeddingProvider Trait

The `EmbeddingProvider` trait defines a unified interface for all embedding sources:

```rust
// From src/types/embedding.rs:140-174
pub trait EmbeddingProvider: Send + Sync {
    fn kind(&self) -> &str;              // "local", "openai", etc.
    fn model(&self) -> &str;             // Model identifier
    fn dimension(&self) -> usize;        // Embedding dimension
    fn embed_text(&self, text: &str) -> Result<Vec<f32>>;
    fn embed_batch(&self, texts: &[&str]) -> Result<Vec<Vec<f32>>>;
    fn is_ready(&self) -> bool;
    fn init(&mut self) -> Result<()>;
}
```

Both `LocalTextEmbedder` [src/text_embed.rs:883-913]() and cloud providers (via `api_embed` feature) implement this trait, enabling polymorphic usage.

```mermaid
graph TB
    Trait["EmbeddingProvider trait"]
    Local["LocalTextEmbedder"]
    OpenAI["OpenAIEmbedder"]
    
    Trait -->|implements| Local
    Trait -->|implements| OpenAI
    
    Local --> ONNX["ONNX Runtime<br/>Local Models"]
    OpenAI --> API["OpenAI API<br/>text-embedding-3"]
    
    ONNX --> VecIndex["VecIndex"]
    API --> VecIndex
```

**Sources:** [src/types/embedding.rs:112-174](), [src/text_embed.rs:883-913]()

## Integration with Search

Embeddings are stored in segment-based indexes for efficient search:

```mermaid
graph TB
    subgraph "Embedding Generation"
        Text["Text Content"]
        Embedder["LocalTextEmbedder"]
        Vec["Vec<f32>"]
    end
    
    subgraph "Index Building"
        Builder["VecIndexBuilder"]
        Doc["VecDocument{<br/>frame_id,<br/>embedding<br/>}"]
        Artifact["VecIndexArtifact"]
    end
    
    subgraph "Storage Format"
        Uncompressed["Vec<VecDocument>"]
        HNSW["HnswVecIndex"]
        Threshold["threshold:<br/>HNSW_THRESHOLD=1000"]
    end
    
    subgraph "Search"
        Query["Query Embedding"]
        Search["VecIndex::search()"]
        L2["l2_distance()<br/>SIMD optimized"]
        Hits["Vec<VecSearchHit>"]
    end
    
    Text --> Embedder
    Embedder --> Vec
    Vec --> Builder
    Builder --> Doc
    Doc --> Artifact
    
    Artifact -->|"< 1000 vectors"| Uncompressed
    Artifact -->|">= 1000 vectors"| HNSW
    Threshold -.-> Uncompressed
    Threshold -.-> HNSW
    
    Query --> Search
    Search --> L2
    L2 --> Hits
```

The `HNSW_THRESHOLD` of 1000 vectors determines when to use the hierarchical navigable small world graph for approximate nearest neighbor search versus brute-force L2 distance [src/vec.rs:23]().

**Sources:** [src/vec.rs:1-327](), [src/text_embed.rs:1-932]()

## Configuration and Setup

### Text Models

Models must be manually downloaded before use. The default models directory is `~/.cache/memvid/text-models/`:

```bash
# Download BGE-small (default)
mkdir -p ~/.cache/memvid/text-models
curl -L 'https://huggingface.co/BAAI/bge-small-en-v1.5/resolve/main/onnx/model.onnx' \
  -o ~/.cache/memvid/text-models/bge-small-en-v1.5.onnx
curl -L 'https://huggingface.co/BAAI/bge-small-en-v1.5/resolve/main/tokenizer.json' \
  -o ~/.cache/memvid/text-models/bge-small-en-v1.5_tokenizer.json
```

Configuration is controlled via `TextEmbedConfig`:

| Field | Default | Purpose |
|-------|---------|---------|
| `model_name` | `"bge-small-en-v1.5"` | Which model to use |
| `models_dir` | `~/.cache/memvid/text-models` | Model storage location |
| `offline` | `true` | Don't attempt downloads |
| `enable_cache` | `true` | Enable LRU cache |
| `cache_capacity` | `1000` | Max cached embeddings |

**Sources:** [src/text_embed.rs:232-303]()

### CLIP Models

CLIP models follow the same pattern, stored in `~/.memvid/models/` by default. The `ClipConfig` struct controls configuration:

```rust
// From src/clip.rs:509-540
pub struct ClipConfig {
    pub model_name: String,       // "mobileclip-s2", "siglip-base", etc.
    pub models_dir: PathBuf,      // ~/.memvid/models
    pub offline: bool,            // Default: true
}
```

**Sources:** [src/clip.rs:509-540](), [src/clip.rs:645-723]()

---

# Page: Parallel Ingestion and Builder

# Parallel Ingestion and Builder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/basic_usage.rs](examples/basic_usage.rs)
- [src/error.rs](src/error.rs)
- [src/memvid/acl.rs](src/memvid/acl.rs)
- [src/memvid/builder.rs](src/memvid/builder.rs)
- [src/memvid/frame.rs](src/memvid/frame.rs)
- [src/memvid/lifecycle.rs](src/memvid/lifecycle.rs)
- [src/memvid/mutation.rs](src/memvid/mutation.rs)
- [src/memvid/segments.rs](src/memvid/segments.rs)
- [src/search/tantivy/engine.rs](src/search/tantivy/engine.rs)
- [tests/mutation.rs](tests/mutation.rs)

</details>



## Purpose and Scope

This document describes Memvid's high-throughput parallel ingestion system, which enables efficient bulk document processing through worker pools, segment-based index building, and optimized batch commit strategies. The parallel builder is guarded by the `parallel_segments` feature flag and provides an alternative to the standard sequential ingestion pipeline.

For information about the underlying storage format and segments, see [Internal File Structure](#5.1). For WAL crash safety mechanisms, see [Write-Ahead Log and Crash Safety](#5.3). For document extraction and chunking, see [Document Readers and Extraction](#5.10).

---

## Architecture Overview

### High-Level Parallel Ingestion Flow

```mermaid
graph TB
    Input["Input Documents<br/>(paths or bytes)"]
    
    subgraph "Batch Setup"
        BeginBatch["begin_batch()"]
        WALPresize["ensure_wal_capacity()"]
        ConfigOpts["BuildOpts<br/>sanitize()"]
    end
    
    subgraph "Ingestion Phase"
        PutParallel["put_parallel_inputs()"]
        Extract["extract_via_registry()"]
        Chunk["plan_document_chunks()"]
        WALAppend["append_wal_entry()"]
    end
    
    subgraph "Parallel Builder"
        CommitParallel["commit_parallel()"]
        WorkerPool["SegmentWorkerPool"]
        BuildLex["Build Lex Segments"]
        BuildVec["Build Vec Segments"]
        BuildTime["Build Time Segments"]
    end
    
    subgraph "Finalization"
        AppendSegs["append_parallel_segments()"]
        ManifestWAL["ManifestWal::flush()"]
        RewriteTOC["rewrite_toc_footer()"]
        FSync["file.sync_all()"]
    end
    
    Input --> BeginBatch
    BeginBatch --> WALPresize
    WALPresize --> ConfigOpts
    ConfigOpts --> PutParallel
    
    PutParallel --> Extract
    Extract --> Chunk
    Chunk --> WALAppend
    
    WALAppend --> CommitParallel
    CommitParallel --> WorkerPool
    WorkerPool --> BuildLex
    WorkerPool --> BuildVec
    WorkerPool --> BuildTime
    
    BuildLex --> AppendSegs
    BuildVec --> AppendSegs
    BuildTime --> AppendSegs
    AppendSegs --> ManifestWAL
    ManifestWAL --> RewriteTOC
    RewriteTOC --> FSync
```

Sources: [src/memvid/builder.rs:107-165](), [src/memvid/mutation.rs:757-831]()

The parallel ingestion system separates document processing into three phases:

1.  **Batch Setup**: Pre-allocates WAL capacity and configures worker pool settings
2.  **Ingestion Phase**: Processes documents and appends entries to WAL with minimal overhead
3.  **Parallel Builder**: Builds index segments concurrently using a worker pool, then appends segments to the file

---

## Batch Mode Operations

### Batch Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Normal: Memvid::create/open
    
    Normal --> BatchMode: begin_batch(opts)
    
    state BatchMode {
        [*] --> WALPresize: ensure_wal_capacity()
        WALPresize --> SkipSync: set_skip_sync(true)
        SkipSync --> Ingesting
        
        Ingesting --> Ingesting: put_bytes/put_parallel
        
        note right of Ingesting
            - WAL fsync skipped
            - Auto-checkpoint suppressed
            - Lower compression
        end note
    }
    
    BatchMode --> Flushing: end_batch()
    Flushing --> Normal: restore normal mode
    
    Normal --> [*]
```

Sources: [src/memvid/mutation.rs:757-831]()

### Batch Mode Configuration

The `PutManyOpts` structure controls batch mode behavior:

| Field | Type | Default | Purpose |
|-------|------|---------|---------|
| `skip_sync` | `bool` | `true` | Disables per-entry fsync during batch |
| `disable_auto_checkpoint` | `bool` | `true` | Prevents WAL checkpoint until batch end |
| `compression_level` | `i32` | `1` | Lower compression for speed |
| `wal_pre_size_bytes` | `u64` | varies | Pre-grows WAL to avoid mid-batch shifts |

**Key optimization**: Pre-growing the WAL is critical for performance. Each WAL growth operation shifts **all payload data** in the file (O(file_size)). Calling `ensure_wal_capacity()` once before the batch eliminates repeated shifts.

Sources: [src/memvid/mutation.rs:757-831]()

### Batch Mode API

```mermaid
sequenceDiagram
    participant Client
    participant Memvid
    participant WAL as EmbeddedWal
    participant File
    
    Client->>Memvid: begin_batch(opts)
    Memvid->>Memvid: ensure_wal_capacity(opts.wal_pre_size_bytes)
    Memvid->>File: shift_data_for_wal_growth(delta)
    Memvid->>WAL: set_skip_sync(true)
    
    loop For each document
        Client->>Memvid: put_bytes(data)
        Memvid->>WAL: append_entry(payload)
        Note over WAL: No fsync
    end
    
    Client->>Memvid: end_batch()
    Memvid->>WAL: flush()
    WAL->>File: fsync
    Memvid->>WAL: set_skip_sync(false)
```

Sources: [src/memvid/mutation.rs:757-831]()

**Usage pattern**:

```rust
// Setup batch mode
let opts = PutManyOpts {
    skip_sync: true,
    disable_auto_checkpoint: true,
    compression_level: 1,
    wal_pre_size_bytes: 64 * 1024 * 1024, // 64 MB
};

mem.begin_batch(opts)?;

// Ingest documents (fast, no per-entry fsync)
for doc in documents {
    mem.put_bytes(doc)?;
}

// Single fsync for entire batch
mem.end_batch()?;
```

Sources: [src/memvid/mutation.rs:757-831]()

---

## Parallel Builder Pipeline

### BuildOpts Configuration

```mermaid
graph LR
    subgraph "BuildOpts Structure"
        SegTokens["segment_tokens<br/>default: 2048"]
        SegPages["segment_pages<br/>default: 4"]
        Threads["threads<br/>default: num_cpus-1"]
        ZstdLevel["zstd_level<br/>default: 3"]
        MemoryCap["memory_cap_bytes<br/>default: 4 GiB"]
        QueueDepth["queue_depth<br/>default: 64"]
        VecComp["vec_compression<br/>default: None"]
    end
    
    SegTokens --> Planner["SegmentPlanner"]
    SegPages --> Planner
    Threads --> Pool["SegmentWorkerPool"]
    ZstdLevel --> Builder["SegmentBuilder"]
    MemoryCap --> Pool
    QueueDepth --> Pool
    VecComp --> Builder
```

Sources: [src/memvid/builder.rs:23-78]()

**Configuration reference**:

```rust
pub struct BuildOpts {
    pub segment_tokens: usize,      // Tokens per segment (default: 2048)
    pub segment_pages: usize,       // Pages per segment (default: 4)
    pub threads: usize,             // Worker threads (default: num_cpus - 1)
    pub zstd_level: i32,            // Compression level 1-9 (default: 3)
    pub memory_cap_bytes: u64,      // Memory limit (default: 4 GiB)
    pub queue_depth: usize,         // Work queue depth (default: 64)
    pub vec_compression: crate::types::VectorCompression, // Vector compression mode
}
```

Sources: [src/memvid/builder.rs:32-56]()

### ParallelInput Structure

The `ParallelInput` struct packages document data and metadata for parallel processing:

```mermaid
classDiagram
    class ParallelInput {
        +ParallelPayload payload
        +PutOptions options
        +Option~Vec~f32~~ embedding
        +Option~Vec~Vec~f32~~~ chunk_embeddings
    }
    
    class ParallelPayload {
        <<enumeration>>
        Path(PathBuf)
        Bytes(Vec~u8~)
    }
    
    class PutOptions {
        +Option~String~ title
        +Option~String~ uri
        +BTreeMap tags
        +Option~String~ search_text
    }
    
    ParallelInput --> ParallelPayload
    ParallelInput --> PutOptions
    
    note for ParallelInput "Caller-specified payload<br/>+ metadata for parallel builder"
    note for ParallelPayload "Source bytes:<br/>- Path: read from disk<br/>- Bytes: in-memory"
```

Sources: [src/memvid/builder.rs:86-104]()

**Embedding strategies**:

| Field | Purpose | Semantic Search Behavior |
|-------|---------|-------------------------|
| `embedding` | Parent document embedding | Only parent frame searchable |
| `chunk_embeddings` | Per-chunk embeddings | All child chunks searchable via vector search |

When `chunk_embeddings` is provided, the builder uses `put_with_chunk_embeddings()` to enable semantic search on all chunks, not just the parent frame.

Sources: [src/memvid/builder.rs:166-182]()

---

## Worker Pool and Segment Building

### Segment Building Architecture

```mermaid
graph TB
    subgraph "put_parallel_inputs()"
        Inputs["ParallelInput[]"]
        IngestLoop["for input in inputs"]
        WALSeq["ingest_parallel_bytes()"]
    end
    
    subgraph "commit_parallel()"
        Planner["SegmentPlanner::plan()"]
        ChunkPlan["SegmentChunkPlan"]
        WorkerPool["SegmentWorkerPool::new(opts.threads)"]
    end
    
    subgraph "Worker Threads"
        Worker1["Worker 1"]
        Worker2["Worker 2"]
        WorkerN["Worker N"]
        
        Worker1 --> BuildLex1["build_lex_segment()"]
        Worker1 --> BuildVec1["build_vec_segment()"]
        Worker1 --> BuildTime1["build_time_segment()"]
        
        Worker2 --> BuildLex2["build_lex_segment()"]
        Worker2 --> BuildVec2["build_vec_segment()"]
        Worker2 --> BuildTime2["build_time_segment()"]
        
        WorkerN --> BuildLexN["build_lex_segment()"]
        WorkerN --> BuildVecN["build_vec_segment()"]
        WorkerN --> BuildTimeN["build_time_segment()"]
    end
    
    subgraph "Segment Artifacts"
        LexArtifact["LexSegmentArtifact<br/>(bytes, metadata)"]
        VecArtifact["VecSegmentArtifact<br/>(vectors, dimension)"]
        TimeArtifact["TimeSegmentArtifact<br/>(entries, sorted)"]
    end
    
    Inputs --> IngestLoop
    IngestLoop --> WALSeq
    WALSeq --> Planner
    Planner --> ChunkPlan
    ChunkPlan --> WorkerPool
    
    WorkerPool --> Worker1
    WorkerPool --> Worker2
    WorkerPool --> WorkerN
    
    BuildLex1 --> LexArtifact
    BuildVec1 --> VecArtifact
    BuildTime1 --> TimeArtifact
    
    BuildLex2 --> LexArtifact
    BuildVec2 --> VecArtifact
    BuildTime2 --> TimeArtifact
    
    BuildLexN --> LexArtifact
    BuildVecN --> VecArtifact
    BuildTimeN --> TimeArtifact
```

Sources: [src/memvid/builder.rs:107-165]()

### Segment Append Flow

```mermaid
sequenceDiagram
    participant Pool as SegmentWorkerPool
    participant Memvid
    participant Catalog as SegmentCatalog
    participant ManifestWAL
    participant File as .mv2 File
    
    Pool->>Memvid: append_parallel_segments(results)
    
    loop For each SegmentResult
        alt Has Lex Segment
            Memvid->>Memvid: append_parallel_lex_segment()
            Memvid->>File: append_lex_segment(artifact, segment_id)
            Memvid->>Catalog: lex_segments.push(descriptor)
            Memvid->>ManifestWAL: record_index_segment(Lexical, common, stats)
        end
        
        alt Has Vec Segment
            Memvid->>Memvid: append_parallel_vec_segment()
            Memvid->>File: append_vec_segment(artifact, segment_id)
            Memvid->>Catalog: vec_segments.push(descriptor)
            Memvid->>ManifestWAL: record_index_segment(Vector, common, stats)
        end
        
        alt Has Time Segment
            Memvid->>Memvid: append_parallel_time_segment()
            Memvid->>File: append_time_segment(artifact, segment_id)
            Memvid->>Catalog: time_segments.push(descriptor)
            Memvid->>ManifestWAL: record_index_segment(Time, common, stats)
        end
    end
    
    Memvid->>ManifestWAL: flush()
    Memvid->>Memvid: dirty = true
```

Sources: [src/memvid/builder.rs:184-318]()

**Segment descriptor components**:

Each segment descriptor contains:
- `segment_id`: Unique identifier assigned from `toc.segment_catalog.next_segment_id`
- `bytes_offset`: File offset where segment data starts
- `bytes_length`: Segment data length
- `SegmentSpan`: Optional metadata (frame_range, timestamp_range, etc.)
- `SegmentStats`: Statistics for monitoring and optimization

Sources: [src/memvid/builder.rs:213-318]()

---

## Commit Strategies

### Incremental vs. Full Commit

```mermaid
graph TB
    subgraph "Standard Commit Flow"
        StandardPut["put_bytes()"]
        StandardWAL["append_wal_entry()"]
        StandardCommit["commit()"]
        ApplyRecords["apply_records()"]
        RebuildIdx["rebuild_indexes()"]
        RewriteTOC1["rewrite_toc_footer()"]
        FSync1["file.sync_all()"]
        
        StandardPut --> StandardWAL
        StandardWAL --> StandardCommit
        StandardCommit --> ApplyRecords
        ApplyRecords --> RebuildIdx
        RebuildIdx --> RewriteTOC1
        RewriteTOC1 --> FSync1
    end
    
    subgraph "Skip Indexes Flow (Bulk Ingestion)"
        SkipPut["put_bytes() (many)"]
        SkipWAL["append_wal_entry() (many)"]
        SkipCommit["commit_skip_indexes()"]
        SkipApply["apply_records()"]
        ClearIdx["Clear stale index manifests"]
        RewriteTOC2["rewrite_toc_footer()"]
        FSync2["file.sync_all()"]
        Finalize["finalize_indexes()"]
        RebuildAll["rebuild_indexes()"]
        
        SkipPut --> SkipWAL
        SkipWAL --> SkipCommit
        SkipCommit --> SkipApply
        SkipApply --> ClearIdx
        ClearIdx --> RewriteTOC2
        RewriteTOC2 --> FSync2
        FSync2 -.->|After all batches| Finalize
        Finalize --> RebuildAll
    end
```

Sources: [src/memvid/mutation.rs:841-921]()

### Commit Strategy Comparison

| Strategy | Use Case | Index Rebuilding | Performance |
|----------|----------|-----------------|-------------|
| `commit()` | Standard ingestion | Per-commit (incremental) | Good for small batches |
| `commit_skip_indexes()` | Bulk ingestion | Skipped | Fast (no index overhead) |
| `commit_parallel()` | Parallel ingestion | Parallel worker pool | Best for large batches |
| `finalize_indexes()` | After bulk batches | Single O(n) rebuild | Must follow skip_indexes |

**Bulk ingestion pattern**:

```rust
// Phase 1: Batch ingest without index rebuilding
mem.begin_batch(batch_opts)?;
for batch in batches {
    for doc in batch {
        mem.put_bytes(doc)?;
    }
    mem.commit_skip_indexes()?; // Fast, no index rebuild
}
mem.end_batch()?;

// Phase 2: Single index rebuild for all data
mem.finalize_indexes()?; // One O(n) pass over all frames
```

Sources: [src/memvid/mutation.rs:841-921]()

### commit_skip_indexes() Behavior

```mermaid
sequenceDiagram
    participant Client
    participant Memvid
    participant WAL
    participant TOC
    participant File
    
    Client->>Memvid: commit_skip_indexes()
    Memvid->>Memvid: generation++
    
    Note over Memvid: Backup & remove Tantivy engine<br/>to avoid per-frame indexing
    
    Memvid->>Memvid: apply_records(records)
    Note over Memvid: Materialize WAL entries<br/>into toc.frames
    
    Memvid->>Memvid: header.footer_offset = data_end
    
    Note over Memvid: Clear stale index manifests
    Memvid->>TOC: time_index = None
    Memvid->>TOC: indexes.lex_segments.clear()
    Memvid->>TOC: indexes.vec (zero out bytes_offset/bytes_length)
    Memvid->>TOC: segment_catalog.clear()
    
    Memvid->>TOC: rewrite_toc_footer()
    Memvid->>WAL: record_checkpoint()
    Memvid->>File: persist_header()
    Memvid->>File: sync_all()
    
    Note over Memvid: Restore Tantivy engine<br/>(unchanged, no dirty frames)
```

Sources: [src/memvid/mutation.rs:850-906]()

**Critical behavior**: `commit_skip_indexes()` clears index manifests to prevent the next `open()` from loading stale index data. The vec manifest is preserved (for dimension tracking) but its data pointers are zeroed.

---

## WAL Management and Growth

### WAL Growth Strategy

```mermaid
graph TB
    AppendEntry["append_wal_entry(payload)"]
    CheckSpace{"WAL has space?"}
    
    AppendEntry --> CheckSpace
    
    CheckSpace -->|Yes| WriteEntry["wal.append_entry()"]
    CheckSpace -->|No| CalcSize["required_size =<br/>WAL_ENTRY_HEADER_SIZE + payload.len()"]
    
    CalcSize --> GrowWAL["grow_wal_region(required_size)"]
    
    subgraph "grow_wal_region()"
        CalcNewSize["new_size = current_size<br/>while new_size <= required"]
        Double["new_size *= 2"]
        CalcDelta["delta = new_size - current_size"]
        
        ShiftData["shift_data_for_wal_growth(delta)"]
        UpdateHeader["header.wal_size = new_size<br/>header.footer_offset += delta"]
        AdjustOffsets["adjust_offsets_after_wal_growth(delta)"]
        RewriteTOC["rewrite_toc_footer()"]
        PersistHeader["persist_header()"]
        Fsync["file.sync_all()"]
        ReopenWAL["wal = EmbeddedWal::open()"]
        
        CalcNewSize --> Double
        Double --> CalcDelta
        CalcDelta --> ShiftData
        ShiftData --> UpdateHeader
        UpdateHeader --> AdjustOffsets
        AdjustOffsets --> RewriteTOC
        RewriteTOC --> PersistHeader
        PersistHeader --> Fsync
        Fsync --> ReopenWAL
    end
    
    GrowWAL --> WriteEntry
    WriteEntry --> ReturnSeq["return sequence"]
```

Sources: [src/memvid/mutation.rs:570-625]()

### shift_data_for_wal_growth() Details

The most expensive operation in WAL growth is shifting existing data:

```mermaid
sequenceDiagram
    participant Caller
    participant Memvid
    participant File
    
    Caller->>Memvid: shift_data_for_wal_growth(delta)
    
    Note over Memvid: Extend file: len += delta
    Memvid->>File: set_len(original_len + delta)
    
    Note over Memvid: Shift in chunks (backwards)<br/>to avoid overwriting
    
    loop remaining = original_len - data_start
        Memvid->>File: seek(src = data_start + remaining - chunk)
        Memvid->>File: read_exact(buffer[..chunk])
        Memvid->>File: seek(dst = src + delta)
        Memvid->>File: write_all(buffer[..chunk])
        Note over Memvid: remaining -= chunk
    end
    
    Note over Memvid: Zero new WAL space
    loop remaining = delta
        Memvid->>File: write_all(zeros[..write])
        Note over Memvid: remaining -= write
    end
```

Sources: [src/memvid/mutation.rs:627-659]()

**Performance implication**: Shifting is O(file_size) and involves many I/O operations. This is why `ensure_wal_capacity()` is critical—it performs one large shift upfront instead of repeated small shifts during ingestion.

### Pre-sizing the WAL

```mermaid
graph LR
    BeginBatch["begin_batch(opts)"]
    CheckPresize{"opts.wal_pre_size_bytes > 0?"}
    EnsureCapacity["ensure_wal_capacity(min_bytes)"]
    CalcTarget["target = min_bytes.next_power_of_two()"]
    CalcDelta["delta = target - current_wal_size"]
    
    BeginBatch --> CheckPresize
    CheckPresize -->|Yes| EnsureCapacity
    CheckPresize -->|No| SetSkipSync["wal.set_skip_sync(true)"]
    
    EnsureCapacity --> CalcTarget
    CalcTarget --> CalcDelta
    CalcDelta --> ShiftOnce["shift_data_for_wal_growth(delta)"]
    ShiftOnce --> UpdateAll["Update header, TOC, offsets"]
    UpdateAll --> SetSkipSync
```

Sources: [src/memvid/mutation.rs:784-819]()

**Example**: If batch mode needs 64 MB of WAL space:
1.  Calculate target: `target = 64 MB.next_power_of_two() = 64 MB`
2.  Calculate delta: `delta = 64 MB - current_wal_size`
3.  Shift data once: O(file_size) operation
4.  All subsequent `append_wal_entry()` calls skip growth checks

---

## Integration with Manifest WAL

### ManifestWal Role

The `ManifestWal` is a separate WAL specifically for tracking index segments during parallel builds. It ensures segment metadata persists even if the main commit fails.

```mermaid
graph TB
    subgraph "Parallel Segment Building"
        Builder["SegmentWorkerPool"]
        Results["SegmentResult[]"]
        Builder --> Results
    end
    
    subgraph "append_parallel_segments()"
        Append["for result in results"]
        
        AppendLex["append_parallel_lex_segment()"]
        AppendVec["append_parallel_vec_segment()"]
        AppendTime["append_parallel_time_segment()"]
        
        RecordLex["record_index_segment(Lexical)"]
        RecordVec["record_index_segment(Vector)"]
        RecordTime["record_index_segment(Time)"]
    end
    
    subgraph "ManifestWal Tracking"
        ManifestWAL["manifest_wal"]
        Flush["flush()"]
        ManifestFile[".mv2.manifest_wal"]
    end
    
    Results --> Append
    Append --> AppendLex
    Append --> AppendVec
    Append --> AppendTime
    
    AppendLex --> RecordLex
    AppendVec --> RecordVec
    AppendTime --> RecordTime
    
    RecordLex --> ManifestWAL
    RecordVec --> ManifestWAL
    RecordTime --> ManifestWAL
    
    ManifestWAL --> Flush
    Flush --> ManifestFile
```

Sources: [src/memvid/builder.rs:184-211]()

### Recovery on Open

```mermaid
sequenceDiagram
    participant Client
    participant Memvid
    participant ManifestWAL
    participant Catalog as SegmentCatalog
    
    Client->>Memvid: open(path)
    Memvid->>ManifestWAL: ManifestWal::open(manifest_path)
    Memvid->>ManifestWAL: replay()
    ManifestWAL-->>Memvid: Vec<IndexSegmentRef>
    
    Memvid->>Memvid: load_manifest_segments(entries)
    
    loop For each entry
        alt Not duplicate
            Memvid->>Catalog: index_segments.push(entry)
        end
    end
    
    Note over Memvid: Segments restored from manifest
```

Sources: [src/memvid/lifecycle.rs:617-633]()

---

## Performance Characteristics

### Throughput Comparison

| Ingestion Mode | Throughput | Latency | Use Case |
|----------------|-----------|---------|----------|
| Sequential (`put_bytes` + `commit`) | ~10-100 docs/sec | Low | Real-time ingestion |
| Batch mode (`begin_batch` + `end_batch`) | ~100-1K docs/sec | Medium | Periodic bulk loads |
| Parallel builder (`put_parallel`) | ~1K-10K docs/sec | Higher | Large-scale indexing |

**Factors affecting parallel builder performance**:

1.  **Worker threads**: Default is `num_cpus - 1`, optimal for CPU-bound tasks
2.  **Segment size**: Larger segments reduce overhead but increase latency
3.  **WAL pre-sizing**: Critical for avoiding O(file_size) shifts during ingestion
4.  **Compression level**: Lower levels (1-3) trade compression ratio for speed
5.  **Memory cap**: Prevents OOM by limiting concurrent segment builds

Sources: [src/memvid/builder.rs:23-78]()

### Memory Usage

The parallel builder respects `memory_cap_bytes` (default 4 GiB) to prevent out-of-memory conditions:

```
Total memory ≈ 
    (worker_threads × segment_size × 2)  // Input + output buffers
    + queue_depth × avg_frame_size        // Work queue
    + index_overhead                      // Tantivy, HNSW structures
```

**Recommendation**: For large-scale ingestion, set `memory_cap_bytes` to 50-70% of available RAM.

---

## Error Handling

### Parallel Builder Failure Modes

```mermaid
graph TB
    Start["put_parallel_inputs()"]
    Ingest["Ingest to WAL"]
    Commit["commit_parallel()"]
    Build["Worker pool builds segments"]
    
    Start --> Ingest
    Ingest --> Commit
    Commit --> Build
    
    Build -->|Success| Append["append_parallel_segments()"]
    Build -->|Worker Error| Cleanup1["Worker thread panics<br/>pool.join() returns Err"]
    Build -->|OOM| Cleanup2["Memory cap exceeded<br/>builder backs off"]
    
    Append -->|Success| Finalize["rewrite_toc_footer()"]
    Append -->|I/O Error| Cleanup3["Segment append fails<br/>partial segments orphaned"]
    
    Cleanup1 --> Recovery["Recovery:<br/>WAL preserved,<br/>retry on next commit"]
    Cleanup2 --> Recovery
    Cleanup3 --> Recovery
    
    Finalize -->|Success| Done["Done"]
    Finalize -->|Error| Recovery
```

**Key invariants**:
1.  WAL entries persist even if parallel builder fails
2.  Partial segments in the file are not referenced by TOC (orphaned)
3.  `doctor` system can detect and repair orphaned segments
4.  Next `commit()` or `commit_parallel()` retries indexing from WAL

Sources: [src/memvid/builder.rs:184-211]()

---

## Example Usage

### Full Parallel Ingestion Workflow

```rust
use memvid_core::{Memvid, BuildOpts, ParallelInput, ParallelPayload, PutOptions, CommitOptions, CommitMode};
use std::path::PathBuf;
use num_cpus;

// Assume `compute_embedding` is a function that takes a PathBuf and returns a Result<Vec<f32>>
// For this example, we'll mock it.
fn compute_embedding(_path: &PathBuf) -> Result<Vec<f32>, memvid_core::MemvidError> {
    Ok(vec![0.1, 0.2, 0.3]) // Mock embedding
}

fn main() -> Result<(), memvid_core::MemvidError> {
    let path = PathBuf::from("bulk.mv2");
    let mut mem = Memvid::create(&path)?;
    mem.enable_lex()?;
    mem.enable_vec()?;

    // Configure batch mode
    let batch_opts = CommitOptions {
        mode: CommitMode::Incremental, // Use incremental mode for batching
        background: false,
    };

    // This is a simplified representation. In a real scenario, `begin_batch`
    // would be called, and `commit_parallel` would handle the final commit.
    // The `PutManyOpts` structure is used internally by `begin_batch` and `end_batch`.
    // For `put_parallel_inputs`, the `BuildOpts` directly controls the parallel build.

    // Prepare parallel inputs with embeddings
    let document_paths = vec![
        PathBuf::from("doc1.txt"),
        PathBuf::from("doc2.txt"),
        PathBuf::from("doc3.txt"),
    ];

    let mut inputs = Vec::new();
    for path in &document_paths {
        inputs.push(ParallelInput {
            payload: ParallelPayload::Path(path.clone()),
            options: PutOptions::builder()
                .title(path.file_name().unwrap().to_string_lossy().to_string())
                .uri(format!("file://{}", path.display()))
                .build(),
            embedding: Some(compute_embedding(path)?),
            chunk_embeddings: None, // Compute per-chunk if needed
        });
    }

    // Configure parallel builder
    let mut build_opts = BuildOpts {
        segment_tokens: 4096,      // Larger segments for better compression
        segment_pages: 8,
        threads: num_cpus::get().saturating_sub(1).max(1),
        zstd_level: 3,
        memory_cap_bytes: 8 * 1024 * 1024 * 1024, // 8 GiB
        queue_depth: 128,
        vec_compression: memvid_core::types::VectorCompression::None,
    };

    // Ingest and commit with parallel builder
    mem.put_parallel_inputs(&inputs, build_opts)?;

    // The `put_parallel_inputs` function internally calls `commit_parallel`,
    // which handles the final commit and index building.
    // No explicit `mem.end_batch()` is needed after `put_parallel_inputs`
    // as it manages its own commit.

    println!("Parallel ingestion completed successfully.");
    Ok(())
}
```

Sources: [src/memvid/builder.rs:107-182](), [examples/basic_usage.rs:1-180](), [src/memvid/mutation.rs:203-222]()

---

# Page: Document Readers and Extraction

# Document Readers and Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [src/lib.rs](src/lib.rs)
- [src/reader/docx.rs](src/reader/docx.rs)
- [src/reader/mod.rs](src/reader/mod.rs)
- [src/reader/passthrough.rs](src/reader/passthrough.rs)
- [src/reader/pdf.rs](src/reader/pdf.rs)
- [src/reader/pptx.rs](src/reader/pptx.rs)
- [src/reader/xls.rs](src/reader/xls.rs)
- [src/reader/xlsx.rs](src/reader/xlsx.rs)
- [src/reader/xlsx_chunker.rs](src/reader/xlsx_chunker.rs)
- [src/reader/xlsx_ooxml.rs](src/reader/xlsx_ooxml.rs)
- [src/reader/xlsx_table_detect.rs](src/reader/xlsx_table_detect.rs)
- [src/symspell_cleanup.rs](src/symspell_cleanup.rs)
- [tests/xlsx_structured.rs](tests/xlsx_structured.rs)

</details>



## Purpose and Scope

This document describes Memvid's document reader architecture and extraction pipeline, which transforms various file formats (PDF, XLSX, DOCX, PPTX, etc.) into structured text and metadata suitable for indexing and search. The reader system handles format detection, content extraction, table structure preservation, and text cleanup.

For information about how extracted content is chunked and embedded during ingestion, see [Multi-modal Content Processing](#5.4). For details on the parallel builder that consumes reader output, see [Parallel Ingestion and Builder](#5.9).

---

## Architecture Overview

The reader system is built around a registry-based routing architecture that dispatches documents to specialized readers based on format hints.

### Core Components

```mermaid
graph TB
    subgraph "Reader Architecture"
        RR[ReaderRegistry]
        DRT["DocumentReader trait"]
        
        RR -->|"dispatches to"| DRT
        
        subgraph "Reader Implementations"
            PDF[PdfReader]
            XLSX[XlsxReader]
            DOCX[DocxReader]
            XLS[XlsReader]
            PPTX[PptxReader]
            PT[PassthroughReader]
        end
        
        DRT -.->|"implemented by"| PDF
        DRT -.->|"implemented by"| XLSX
        DRT -.->|"implemented by"| DOCX
        DRT -.->|"implemented by"| XLS
        DRT -.->|"implemented by"| PPTX
        DRT -.->|"implemented by"| PT
    end
    
    subgraph "Input/Output"
        Input["bytes + ReaderHint"]
        Output["ReaderOutput"]
        
        Input -->|"routed by"| RR
        PDF -->|"produces"| Output
        XLSX -->|"produces"| Output
        DOCX -->|"produces"| Output
    end
    
    subgraph "ReaderHint fields"
        Mime["mime: Option<str>"]
        Format["format: Option<DocumentFormat>"]
        URI["uri: Option<str>"]
        Magic["magic_bytes: Option<bytes>"]
    end
    
    Input -.->|"contains"| Mime
    Input -.->|"contains"| Format
    
    subgraph "ReaderOutput contents"
        Doc["ExtractedDocument"]
        Diag["ReaderDiagnostics"]
        RName["reader_name: String"]
        
        Output -->|"contains"| Doc
        Output -->|"contains"| Diag
        Output -->|"contains"| RName
    end
```

**Sources:** [src/reader/mod.rs:1-221]()

### DocumentReader Trait

The `DocumentReader` trait defines the interface all readers must implement:

| Method | Purpose |
|--------|---------|
| `name()` | Returns human-readable reader identifier (e.g., "xlsx", "pdf") |
| `supports(hint)` | Returns true if reader can handle the provided format hint |
| `extract(bytes, hint)` | Performs extraction, returns `ReaderOutput` |

**Sources:** [src/reader/mod.rs:164-174]()

### ReaderRegistry

The `ReaderRegistry` maintains a collection of readers and routes documents to the appropriate handler:

```rust
// Default registry initialization
let mut registry = ReaderRegistry::new();
registry.register(PdfReader);
registry.register(DocxReader);
registry.register(XlsxReader);
registry.register(XlsReader);
registry.register(PptxReader);
registry.register(PassthroughReader);  // Fallback
```

The registry iterates through registered readers in order, calling `supports()` on each until a match is found. `PassthroughReader` (using extractous) acts as a catch-all fallback.

**Sources:** [src/reader/mod.rs:176-220]()

---

## Format Detection and Hints

Before extraction, the system provides `ReaderHint` to help readers determine if they can handle a document:

| Hint Field | Usage Example |
|------------|---------------|
| `mime` | `"application/pdf"`, `"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"` |
| `format` | `DocumentFormat::Pdf`, `DocumentFormat::Xlsx` |
| `uri` | File path or URI (can extract extension) |
| `magic_bytes` | First few bytes for magic number detection |

### DocumentFormat Enum

```mermaid
graph LR
    DF[DocumentFormat enum]
    
    DF --> Pdf
    DF --> Docx
    DF --> Xlsx
    DF --> Xls
    DF --> Pptx
    DF --> PlainText
    DF --> Markdown
    DF --> Html
    DF --> Jsonl
    DF --> Unknown
```

**Sources:** [src/reader/mod.rs:27-57]()

---

## Reader Implementations

### PdfReader

Extracts text from PDF documents. When the `pdfium` feature is enabled, it uses the `pdfium-render` library for robust extraction. Otherwise, it falls back to the shared `DocumentProcessor` (which typically uses `lopdf`).

**Key Capabilities:**
- Text extraction via PDF content streams.
- Metadata extraction (title, author, creation date).
- Optional SymSpell cleanup for broken word spacing (feature flag: `symspell_cleanup`).
- `pdfium` feature provides more accurate text extraction and page count.

**Sources:** [src/reader/pdf.rs:1-175]()

### DocxReader and PptxReader

Extract text from Office Open XML formats by parsing the internal XML structure.
`DocxReader` specifically targets `word/document.xml` to extract paragraph text.
`PptxReader` extracts text from presentation slides.

**Sources:** [src/reader/docx.rs:1-125](), [src/reader/pptx.rs]()

### XlsReader

Handles legacy Excel files (`.xls`) using the calamine library.

**Sources:** [src/reader/xls.rs]()

### PassthroughReader

Fallback reader using the `DocumentProcessor` (which wraps libraries like `extractous`) for formats not handled by specialized readers or when specialized readers encounter errors. All specialized readers fall back to `PassthroughReader` on extraction failure and mark `diagnostics.fallback = true`.

**Sources:** [src/reader/passthrough.rs:1-47]()

---

## XLSX Structured Extraction Pipeline

The XLSX reader implements a sophisticated multi-stage pipeline for preserving table structure and semantic relationships during extraction.

### Pipeline Overview

```mermaid
graph TB
    subgraph "Stage 1: Grid Building"
        Bytes["XLSX bytes"]
        Calamine["calamine library"]
        Grids["Vec<SheetGrid>"]
        
        Bytes --> Calamine
        Calamine -->|"parse sheets"| Grids
    end
    
    subgraph "Stage 2: OOXML Metadata"
        ZipParse["parse XLSX zip"]
        StylesXML["xl/styles.xml"]
        SheetXML["xl/worksheets/sheetN.xml"]
        WorkbookXML["xl/workbook.xml"]
        
        Bytes --> ZipParse
        ZipParse --> StylesXML
        ZipParse --> SheetXML
        ZipParse --> WorkbookXML
        
        StylesXML -->|"numFmts + cellXfs"| OoxmlMeta["OoxmlMetadata"]
        SheetXML -->|"merged regions"| OoxmlMeta
        WorkbookXML -->|"sheet names"| OoxmlMeta
    end
    
    subgraph "Stage 3: Table Detection"
        Grids --> TableDetect["detect_tables()"]
        OoxmlMeta --> TableDetect
        
        TableDetect -->|"cascading heuristics"| Tables["Vec<DetectedTable>"]
        
        OOXML["OOXML table defs<br/>confidence=1.0"]
        AllText["All-text header row<br/>confidence=0.7"]
        TypeBoost["Type consistency<br/>+0.15"]
        Fallback["First non-empty row<br/>confidence=0.4"]
        
        TableDetect -.-> OOXML
        TableDetect -.-> AllText
        TableDetect -.-> TypeBoost
        TableDetect -.-> Fallback
    end
    
    subgraph "Stage 4: Chunking"
        Tables --> Chunker["chunk_workbook()"]
        Grids --> Chunker
        OoxmlMeta --> Chunker
        Options["XlsxChunkingOptions"] --> Chunker
        
        Chunker -->|"row-aligned bins"| Chunks["ChunkingResult"]
    end
    
    subgraph "Stage 5: Output"
        Tables --> FlatText["generate_flat_text()"]
        Chunks --> Output["XlsxStructuredResult"]
        FlatText --> Output
        OoxmlMeta --> Output
    end
```

**Sources:** [src/reader/xlsx.rs:85-133]()

### Stage 1: Grid Building with Calamine

The `XlsxReader::build_grids()` method uses the calamine library to parse raw XLSX bytes into in-memory grid representations:

```mermaid
graph LR
    subgraph "SheetGrid structure"
        SG["SheetGrid"]
        
        SG --> SheetName["sheet_name: String"]
        SG --> Rows["rows: Vec<Vec<CellValue>>"]
        SG --> NumFmts["num_fmt_kinds: Vec<Vec<NumFmtKind>>"]
        SG --> NumRows["num_rows: u32"]
        SG --> NumCols["num_cols: u32"]
    end
    
    subgraph "CellValue enum"
        CV[CellValue]
        
        CV --> Empty
        CV --> Text["Text(String)"]
        CV --> Number["Number(f64)"]
        CV --> Integer["Integer(i64)"]
        CV --> Boolean["Boolean(bool)"]
        CV --> DateTime["DateTime(String)"]
        CV --> Error["Error(String)"]
    end
    
    Rows -->|"contains"| CV
```

**Sources:** [src/reader/xlsx.rs:35-82](), [src/reader/xlsx_table_detect.rs:54-94]()

### Stage 2: OOXML Metadata Extraction

The `parse_ooxml_metadata()` function extracts metadata that calamine cannot provide:

| Metadata Type | Source XML | Purpose |
|---------------|------------|---------|
| Number formats | `xl/styles.xml` | Classify cells as dates, currency, percentages |
| Cell XF mappings | `xl/styles.xml` | Map cell style indices to number format IDs |
| Merged regions | `xl/worksheets/sheetN.xml` | Identify cells spanning multiple rows/columns |
| Table definitions | OOXML table elements | Pre-defined table boundaries and headers |

#### Number Format Classification

```mermaid
graph TB
    subgraph "Format Classification"
        BuiltIn["Built-in format IDs<br/>0-163"]
        Custom["Custom format codes<br/>164+"]
        
        BuiltIn -->|"classify_builtin_fmt()"| Kind1[NumFmtKind]
        Custom -->|"classify_format_code()"| Kind2[NumFmtKind]
        
        Kind1 --> General
        Kind1 --> Date
        Kind1 --> Currency
        Kind1 --> Percentage
        
        Kind2 --> DateTime
        Kind2 --> Time
    end
    
    subgraph "Format Code Parsing"
        Code["format code string"]
        Code -->|"contains 'y', 'd', 'm'"| IsDate["Date/DateTime"]
        Code -->|"contains 'h', 's', 'am/pm'"| IsTime["Time"]
        Code -->|"contains '%'"| IsPct["Percentage"]
        Code -->|"contains '$', '€'"| IsCurr["Currency"]
    end
```

**Example format codes:**
- `"dd/mm/yyyy"` → `NumFmtKind::Date`
- `"#,##0.00"` → `NumFmtKind::Number`
- `"$#,##0.00"` → `NumFmtKind::Currency`
- `"0.00%"` → `NumFmtKind::Percentage`

**Sources:** [src/reader/xlsx_ooxml.rs:223-261](), [src/reader/xlsx_ooxml.rs:85-183]()

### Stage 3: Table Detection

The `detect_tables()` function implements cascading heuristics to identify table boundaries, headers, and column types:

#### Detection Cascading Strategy

| Priority | Method | Confidence | Condition |
|----------|--------|------------|-----------|
| 1 | OOXML table definitions | 1.0 | Pre-defined table elements exist |
| 2 | All-text header row | 0.7 | Row with all text followed by typed data |
| 3 | Type consistency boost | +0.15 | >50% of columns have consistent types |
| 4 | First non-empty row | 0.4 | Fallback when no patterns match |

```mermaid
graph TB
    Grid["SheetGrid"]
    OOXML["OOXML tables"]
    Merged["Merged regions"]
    
    Grid --> Detect["detect_tables()"]
    OOXML --> Detect
    Merged --> Detect
    
    Detect --> Phase1{OOXML tables<br/>for this sheet?}
    Phase1 -->|Yes| UseOOXML["Use OOXML definitions<br/>confidence=1.0"]
    Phase1 -->|No| FindBounds["find_table_boundaries()"]
    
    FindBounds -->|"2+ empty rows"| RowGroups["Row groups"]
    FindBounds -->|"2+ empty cols"| ColRanges["Column ranges"]
    
    RowGroups --> Bounds["Table ranges"]
    ColRanges --> Bounds
    
    Bounds --> DetectHeader["detect_header()"]
    
    DetectHeader --> Heur1{All-text row +<br/>typed data below?}
    Heur1 -->|Yes| Header1["Use as header<br/>confidence=0.7"]
    Heur1 -->|No| Heur2{First non-empty<br/>row?}
    Heur2 -->|Yes| Header2["Use as header<br/>confidence=0.4"]
    Heur2 -->|No| NoHeader["No header<br/>confidence=0.3"]
    
    Header1 --> InferTypes["infer_column_types()"]
    Header2 --> InferTypes
    NoHeader --> InferTypes
    
    InferTypes --> Sample["Sample up to 100 rows"]
    Sample --> CountTypes["Count type occurrences<br/>per column"]
    CountTypes --> Majority["Majority type wins"]
    Majority --> CheckMixed{">30% different?"}
    CheckMixed -->|Yes| Mixed["ColumnType::Mixed"]
    CheckMixed -->|No| Typed["Specific ColumnType"]
    
    Typed --> Boost{">50% columns<br/>have clear types?"}
    Boost -->|Yes| AddBoost["confidence += 0.15"]
    Boost -->|No| Final["Final table"]
    AddBoost --> Final
    Mixed --> Final
    
    UseOOXML --> Final
```

**Sources:** [src/reader/xlsx_table_detect.rs:160-244](), [src/reader/xlsx_table_detect.rs:360-412](), [src/reader/xlsx_table_detect.rs:414-495]()

#### DetectedTable Structure

| Field | Type | Description |
|-------|------|-------------|
| `name` | `String` | Table name (from OOXML or auto-generated) |
| `sheet_name` | `String` | Parent sheet identifier |
| `headers` | `Vec<String>` | Column headers (may be empty) |
| `column_types` | `Vec<ColumnType>` | Inferred types per column |
| `first_data_row` | `u32` | Row index after header (0-based) |
| `last_data_row` | `u32` | Inclusive last row (0-based) |
| `first_col` | `u32` | Leftmost column (0-based) |
| `last_col` | `u32` | Rightmost column (0-based) |
| `header_row` | `Option<u32>` | Header row index if detected |
| `confidence` | `f64` | Detection confidence (0.0-1.0) |

**Sources:** [src/reader/xlsx_table_detect.rs:29-52]()

### Stage 4: Row-Aligned Semantic Chunking

The `chunk_workbook()` function produces structure-aware chunks that never split rows and preserve header context:

#### Chunking Strategy

```mermaid
graph TB
    subgraph "Chunk Structure"
        Prefix["Context Prefix<br/>[Sheet: X] [Table: Y]"]
        Headers["Header Line<br/>Col1 | Col2 | Col3"]
        Rows["Data Rows<br/>Header: Val | Header: Val"]
        
        Prefix --> Headers
        Headers --> Rows
    end
    
    subgraph "Bin Packing Algorithm"
        AllRows["All data rows<br/>formatted"]
        FixedPrefix["Fixed prefix<br/>per chunk"]
        
        AllRows --> Loop["For each row"]
        FixedPrefix --> PrefixLen["prefix_len"]
        
        Loop --> Check{current_len + row_len<br/>> max_chars?}
        Check -->|Yes| Emit["Emit current chunk"]
        Check -->|No| Add["Add row to chunk"]
        
        Emit --> NewChunk["Start new chunk<br/>with prefix"]
        Add --> Loop
        NewChunk --> Loop
    end
    
    subgraph "Row Formatting"
        Row["Table row"]
        Grid["SheetGrid"]
        Meta["OoxmlMetadata"]
        
        Row --> FormatRow["format_row_with_headers()"]
        Grid --> FormatRow
        Meta --> FormatRow
        
        FormatRow --> GetCell["Get cell value"]
        GetCell --> GetFmt["Get NumFmtKind"]
        GetFmt --> Format["format_cell_value()"]
        
        Format --> ApplyFmt{Format type?}
        ApplyFmt -->|Date| ExcelSerial["excel_serial_to_iso()"]
        ApplyFmt -->|Currency| AddSymbol["format_currency()"]
        ApplyFmt -->|Percentage| AddPct["format_percentage()"]
        ApplyFmt -->|Number| CleanFloat["Remove .0 if integer"]
        
        ExcelSerial --> Pair["Header: Value"]
        AddSymbol --> Pair
        AddPct --> Pair
        CleanFloat --> Pair
        
        Pair --> Skip{Value empty?}
        Skip -->|Yes| Next["Skip cell"]
        Skip -->|No| Collect["Collect pair"]
        
        Collect --> Join["Join with ' | '"]
    end
```

**Example chunk output:**
```
[Sheet: Revenue] [Table: Monthly Sales]
Month | Product | Units | Revenue
Month: January | Product: Widget A | Units: 1500 | Revenue: $45000.00
Month: January | Product: Widget B | Units: 2300 | Revenue: $34500.00
Month: February | Product: Widget A | Units: 1800 | Revenue: $54000.00
```

**Sources:** [src/reader/xlsx_chunker.rs:129-221](), [src/reader/xlsx_chunker.rs:39-72](), [src/reader/xlsx_chunker.rs:74-108]()

#### XlsxChunkingOptions

| Option | Default | Purpose |
|--------|---------|---------|
| `max_chars` | 1200 | Target chunk size in characters |
| `max_chunks` | 500 | Maximum chunks per workbook |

**Sources:** [src/reader/xlsx_chunker.rs:17-37]()

### Stage 5: Output Generation

The pipeline produces `XlsxStructuredResult` containing:

| Field | Type | Description |
|-------|------|-------------|
| `text` | `String` | Backward-compatible flat text representation |
| `tables` | `Vec<DetectedTable>` | All detected tables with metadata |
| `chunks` | `ChunkingResult` | Structure-aware semantic chunks |
| `metadata` | `OoxmlMetadata` | OOXML metadata (formats, merged regions) |
| `diagnostics` | `XlsxStructuredDiagnostics` | Extraction warnings |

**Flat text generation** mirrors chunk formatting but without size constraints, producing a single concatenated output suitable for backward compatibility.

**Sources:** [src/reader/xlsx.rs:13-32](), [src/reader/xlsx_chunker.rs:267-320]()

---

## PDF Text Cleanup with SymSpell

When the `symspell_cleanup` feature is enabled (e.g., via `make download-models` and `FEATURES=lex,pdf_extract,symspell_cleanup`), the PDF reader applies SymSpell-based text cleanup to fix broken word spacing common in PDF extraction.

### Problem Patterns

| Pattern | Example | Corrected |
|---------|---------|-----------|
| Split words | `"emp lo yee"` | `"employee"` |
| Joined words | `"olderdo cuments"` | `"older documents"` |
| Mixed fragments | `"resp on liabilities"` | `"responsibilities"` |

### Cleanup Pipeline

```mermaid
graph TB
    subgraph "Hybrid Approach"
        PDFText["PDF extracted text"]
        
        PDFText --> PreJoin["prejoin_fragments()"]
        PreJoin --> SymSpell["SymSpell lookup_compound()"]
        SymSpell --> Cleaned["Cleaned text"]
    end
    
    subgraph "prejoin_fragments() Logic"
        Tokens["Split whitespace"]
        
        Tokens --> GreedyMerge["Greedy merge algorithm"]
        GreedyMerge --> Try["Try merging 2-6 tokens"]
        Try --> Lookup["SymSpell lookup"]
        Lookup --> Valid{Valid word?}
        Valid -->|Yes| UseMerged["Use longest valid merge"]
        Valid -->|No| Fragment{Is fragment?}
        
        Fragment -->|Yes| OldMerge["Join consecutive fragments"]
        Fragment -->|No| Keep["Keep token unchanged"]
        
        OldMerge --> Verify["Verify merged word"]
        Verify --> Result["Merged tokens"]
        
        UseMerged --> Result
        Keep --> Result
    end
    
    subgraph "Fragment Detection"
        Token["Token"]
        
        Token --> IsAlpha{Purely alphabetic?}
        IsAlpha -->|No| NotFragment["Not a fragment"]
        IsAlpha -->|Yes| CheckLen{Length?}
        
        CheckLen -->|1 char| CheckChar{Is 'I' or 'a'?}
        CheckChar -->|Yes| NotFragment
        CheckChar -->|No| IsFragment["Is fragment"]
        
        CheckLen -->|2-3 chars| CheckCommon{Common word?}
        CheckCommon -->|Yes| NotFragment
        CheckCommon -->|No| IsFragment
        
        CheckLen -->|4 chars| CheckDict{In dictionary?}
        CheckDict -->|Yes| NotFragment
        CheckDict -->|No| IsFragment
        
        CheckLen -->|5+ chars| NotFragment
    end
    
    subgraph "Protected Tokens"
        Text["Line text"]
        Text --> SplitTokens["Split whitespace"]
        SplitTokens --> Group["Group by protected status"]
        
        Group --> SafeChunks["Safe chunks<br/>text-only"]
        Group --> ProtectedChunks["Protected chunks<br/>contains digits"]
        
        SafeChunks -->|"process"| SymSpellProc["SymSpell processing"]
        ProtectedChunks -->|"skip"| Preserve["Preserve unchanged"]
        
        SymSpellProc --> Reassemble["Reassemble line"]
        Preserve --> Reassemble
    end
```

**Sources:** [src/symspell_cleanup.rs:108-219](), [src/symspell_cleanup.rs:77-106](), [src/symspell_cleanup.rs:233-277]()

### SymSpell Dictionary Initialization

The cleanup uses two embedded dictionaries:

| Dictionary | Size | Purpose |
|------------|------|---------|
| Frequency dictionary | 82,765 words | Unigram word frequencies |
| Bigram dictionary | 243,342 pairs | Word pair frequencies for context |

Both dictionaries are embedded at compile time and loaded once into a global static:

```rust
static SYMSPELL: OnceLock<SymSpell<AsciiStringStrategy>> = OnceLock::new();

const FREQUENCY_DICT: &str = include_str!("../data/frequency_dictionary_en_82_765.txt");
const BIGRAM_DICT: &str = include_str!("../data/frequency_bigramdictionary_en_243_342.txt");
```

**Sources:** [src/symspell_cleanup.rs:12-60]()

---

## ReaderDiagnostics and Error Handling

The `ReaderDiagnostics` structure tracks extraction issues and fallback behavior:

| Field | Type | Purpose |
|-------|------|-------------|
| `warnings` | `Vec<String>` | Non-fatal extraction warnings |
| `fallback` | `bool` | True if fallback reader was used |
| `extra_metadata` | `Value` | Reader-specific metadata (JSON) |
| `duration_ms` | `Option<u64>` | Extraction duration |
| `pages_processed` | `Option<u32>` | Page count (for multi-page formats) |

### Fallback Behavior

All specialized readers follow this pattern:

```rust
match specialized_extraction(bytes) {
    Ok(result) => {
        // Return specialized output
        Ok(ReaderOutput::new(result, "reader_name"))
    }
    Err(err) => {
        // Fall back to PassthroughReader
        let mut fallback = PassthroughReader.extract(bytes, hint)?;
        fallback.reader_name = self.name().to_string();
        fallback.diagnostics.mark_fallback();
        fallback.diagnostics.record_warning(format!("Error: {err}"));
        Ok(fallback)
    }
}
```

This ensures document processing always succeeds when possible, with diagnostics indicating extraction quality.

**Sources:** [src/reader/mod.rs:117-162](), [src/reader/xlsx.rs:192-227]()

---

## Integration with Ingestion Pipeline

Reader output flows into the document processing pipeline:

```mermaid
graph LR
    subgraph "Extraction"
        Bytes["Document bytes"]
        Registry["ReaderRegistry"]
        Reader["DocumentReader"]
        
        Bytes --> Registry
        Registry -->|"route to"| Reader
        Reader --> Output["ReaderOutput"]
    end
    
    subgraph "ReaderOutput"
        Output --> Doc["ExtractedDocument"]
        Output --> Diag["ReaderDiagnostics"]
    end
    
    subgraph "Downstream Processing"
        Doc --> DP["DocumentProcessor"]
        DP --> Chunker["StructuralChunker"]
        Chunker --> Embedder["Embedding generation"]
        Embedder --> Builder["Parallel builder"]
        Builder --> MV2[".mv2 file"]
    end
    
    Diag -.->|"observability"| Logs["Logging/metrics"]
```

The `ExtractedDocument` contains:
- `text`: Extracted text content
- `mime_type`: Detected MIME type
- `metadata`: Document metadata (title, author, dates, etc.)
- `images`: Extracted images (for visual search)
- `tables`: Detected table structures (XLSX only)

**Sources:** [src/extract.rs](), [src/reader/mod.rs:92-115]()

---

## Testing and Validation

The XLSX pipeline includes comprehensive integration tests using real-world documents:

### Test Categories

| Test Suite | File | Purpose |
|------------|------|---------|
| Extraction speed | `tests/xlsx_structured.rs:38-57` | <5s extraction for 1.7MB workbook |
| Table detection | `tests/xlsx_structured.rs:60-84` | Multi-table, multi-sheet detection |
| Header context | `tests/xlsx_structured.rs:87-116` | Chunk prefixing with sheet/table info |
| Row boundaries | `tests/xlsx_structured.rs:119-140` | No mid-row splits |
| Chunk sizing | `tests/xlsx_structured.rs:143-171` | Near-target chunk sizes |
| OOXML metadata | `tests/xlsx_structured.rs:177-210` | Merged cells, number formats |
| Search accuracy | `tests/xlsx_structured.rs:301-387` | End-to-end ingestion + search |

**Test fixture:** `/Users/olow/Desktop/memvid-org/arden.xlsx` - 1.7MB real estate pro forma with 19 sheets, merged cells, currency/date formats.

**Sources:** [tests/xlsx_structured.rs:1-530]()

---

# Page: Docker Usage

# Docker Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-release.yml](.github/workflows/docker-release.yml)
- [docker/README.md](docker/README.md)
- [docker/cli/.dockerignore](docker/cli/.dockerignore)
- [docker/cli/Dockerfile](docker/cli/Dockerfile)
- [docker/cli/README.md](docker/cli/README.md)
- [docker/cli/TESTING.md](docker/cli/TESTING.md)
- [docker/core/Dockerfile.test](docker/core/Dockerfile.test)
- [docker/core/README.md](docker/core/README.md)
- [docker/core/docker-compose.yml](docker/core/docker-compose.yml)

</details>



This document provides a comprehensive guide to using Memvid through Docker containers. It covers basic usage patterns, core concepts, and the overall Docker ecosystem for Memvid. Docker provides a portable, containerized way to run the Memvid CLI without installing Node.js or managing platform-specific dependencies.

For detailed information about specific Docker topics, see:
- Using the Docker CLI image with practical examples → [Using the Docker CLI Image](#6.1)
- Technical details of the image architecture → [Docker Image Architecture](#6.2)
- Building and testing Docker images locally → [Building and Testing Docker Images](#6.3)

For general CLI command reference, see [Command Line Interface](#4.1). For installation methods beyond Docker, see [Installation](#2.1).

---

## Available Docker Images

Memvid provides a single Docker image for the CLI tool:

| Image | Registry | Purpose | Base OS | Multi-Arch |
|-------|----------|---------|---------|------------|
| `memvid/cli` | Docker Hub | Command-line interface for all Memvid operations | Ubuntu 24.04 | amd64, arm64 |

The image includes the complete `memvid-cli` npm package, Node.js 24 runtime, and all required system dependencies.

**Sources:** [docker/README.md:1-62](), [docker/cli/Dockerfile:1-34]()

---

## Why Use Docker

Docker containerization provides several advantages for Memvid usage:

1. **No Local Installation**: Run Memvid without installing Node.js, npm, or managing package versions
2. **Consistent Environment**: Guaranteed to work identically across Linux, macOS, and Windows
3. **Isolated Execution**: Memvid runs in its own container, isolated from host system
4. **Version Pinning**: Use specific Memvid versions by specifying image tags
5. **Multi-Architecture**: Single image works on both x86_64 and ARM64 (Apple Silicon, Raspberry Pi)
6. **Integration Ready**: Easy to integrate into Docker Compose stacks and CI/CD pipelines

**Sources:** [docker/README.md:46-54]()

---

## Core Docker Concepts for Memvid

### Volume Mounting

Memvid stores data in `.mv2` files that must persist beyond container lifetime. The Docker image uses `/data` as its working directory [docker/cli/Dockerfile:29]().

```bash
# Mount current directory to /data inside container
docker run --rm -v $(pwd):/data memvid/cli create my-memory.mv2
```

This allows:
- `.mv2` files created inside the container to persist on the host
- Host files to be accessible to the container for ingestion
- Memory files to be reused across multiple container invocations

### Environment Variables

API keys and configuration are passed via environment variables:

```bash
# Pass API keys to container
docker run --rm \
  -v $(pwd):/data \
  -e MEMVID_API_KEY="mv2_..." \
  -e OPENAI_API_KEY="sk-..." \
  memvid/cli ask my-memory.mv2 "question"
```

Common environment variables:
- `MEMVID_API_KEY`: For cloud features and managed services
- `OPENAI_API_KEY`: For OpenAI-based question answering
- `ANTHROPIC_API_KEY`: For Claude-based question answering

### Non-Root User Execution

The container runs as user `memvid` (non-root) for security [docker/cli/Dockerfile:25-26](). Ensure mounted directories have appropriate permissions:

```bash
# Ensure host directory is readable/writable
chmod 755 $(pwd)
```

**Sources:** [docker/cli/Dockerfile:24-33](), [docker/cli/README.md:49-56](), [docker/README.md:52-54]()

---

## Docker Runtime Architecture

The following diagram shows how the Docker container interacts with the host system during execution:

**Diagram: Docker Container Runtime Environment**

```mermaid
graph TB
    subgraph Host["Host System"]
        HostDir["./data directory<br/>Contains .mv2 files"]
        EnvFile[".env file<br/>MEMVID_API_KEY<br/>OPENAI_API_KEY"]
        HostDocs["./documents/*.pdf<br/>Input files"]
    end
    
    subgraph Container["memvid/cli container"]
        Entrypoint["ENTRYPOINT: memvid<br/>[docker/cli/Dockerfile:32]"]
        WorkDir["WORKDIR: /data<br/>[docker/cli/Dockerfile:29]"]
        User["USER: memvid (non-root)<br/>[docker/cli/Dockerfile:26]"]
        CliCmd["memvid CLI commands:<br/>create, put, find, ask, stats"]
        
        Entrypoint --> CliCmd
        WorkDir -.working directory.-> CliCmd
        User -.runs as.-> CliCmd
    end
    
    subgraph Mounts["Volume Mounts"]
        VolumeMount["-v $(pwd):/data"]
        VolumeMount --> HostDir
        VolumeMount --> WorkDir
    end
    
    subgraph EnvVars["Environment Variables"]
        EnvPass["-e MEMVID_API_KEY<br/>-e OPENAI_API_KEY"]
        EnvPass -.reads from.-> EnvFile
        EnvPass --> CliCmd
    end
    
    HostDir --> VolumeMount
    HostDocs -.accessible via.-> WorkDir
    
    CliCmd --> MV2["my-memory.mv2<br/>Created/accessed in /data"]
    MV2 -.persists to.-> HostDir
```

**Sources:** [docker/cli/Dockerfile:24-33](), [docker/cli/README.md:30-46]()

---

## Usage Patterns

Memvid's Docker image supports three primary usage patterns: direct invocation, shell aliases, and Docker Compose integration.

### Direct Invocation

Explicit `docker run` commands for each operation:

```bash
# Create memory
docker run --rm -v $(pwd):/data memvid/cli create my-memory.mv2

# Add document
docker run --rm -v $(pwd):/data memvid/cli put my-memory.mv2 --input doc.pdf

# Search
docker run --rm -v $(pwd):/data memvid/cli find my-memory.mv2 --query "search term"

# Stats
docker run --rm -v $(pwd):/data memvid/cli stats my-memory.mv2
```

Best for: One-off commands, CI/CD pipelines, scripts

### Shell Alias (Recommended for Interactive Use)

Create a shell alias to simplify repeated usage [docker/cli/README.md:58-72]():

```bash
# Add to ~/.bashrc or ~/.zshrc
alias memvid='docker run --rm -v $(pwd):/data -e MEMVID_API_KEY -e OPENAI_API_KEY memvid/cli'
```

Then use like a native command:

```bash
memvid create my-memory.mv2
memvid put my-memory.mv2 --input docs/
memvid find my-memory.mv2 --query "hello"
memvid ask my-memory.mv2 "What is this about?" -m openai
```

The `-e` flags pass through environment variables from the host shell.

### Docker Compose Integration

For service-based deployments [docker/cli/README.md:74-88]():

```yaml
# docker-compose.yml
version: '3.8'
services:
  memvid:
    image: memvid/cli:latest
    volumes:
      - ./data:/data
    environment:
      - MEMVID_API_KEY=${MEMVID_API_KEY}
      - OPENAI_API_KEY=${OPENAI_API_KEY}
    entrypoint: ["memvid"]
    command: ["stats", "my-memory.mv2"]
```

Run with: `docker-compose up`

Best for: Scheduled operations, service integration, multi-container applications

**Sources:** [docker/cli/README.md:22-88](), [docker/README.md:11-25]()

---

## Command Flow Diagram

The following diagram illustrates how different Docker usage patterns translate to actual CLI command execution:

**Diagram: Docker Usage Patterns to CLI Command Flow**

```mermaid
graph LR
    subgraph Patterns["Usage Patterns"]
        Direct["Direct Invocation:<br/>docker run --rm -v $(pwd):/data<br/>memvid/cli create my.mv2"]
        Alias["Shell Alias:<br/>alias memvid='docker run...'<br/>memvid create my.mv2"]
        Compose["Docker Compose:<br/>services.memvid.command:<br/>['create', 'my.mv2']"]
    end
    
    subgraph Runtime["Container Runtime"]
        DockerEngine["Docker Engine"]
        ImagePull["Image: memvid/cli:latest<br/>Registry: Docker Hub"]
    end
    
    subgraph Execution["Inside Container"]
        Entrypoint["ENTRYPOINT: memvid<br/>[docker/cli/Dockerfile:32]"]
        NodeRuntime["Node.js 24 Runtime<br/>[docker/cli/Dockerfile:16]"]
        CliPackage["memvid-cli@latest<br/>[docker/cli/Dockerfile:21]"]
        
        Entrypoint --> NodeRuntime
        NodeRuntime --> CliPackage
    end
    
    subgraph Commands["CLI Commands"]
        Create["memvid create"]
        Put["memvid put"]
        Find["memvid find"]
        Ask["memvid ask"]
        Stats["memvid stats"]
    end
    
    Direct --> DockerEngine
    Alias --> DockerEngine
    Compose --> DockerEngine
    
    DockerEngine --> ImagePull
    ImagePull --> Entrypoint
    
    CliPackage --> Create
    CliPackage --> Put
    CliPackage --> Find
    CliPackage --> Ask
    CliPackage --> Stats
    
    Create -.writes.-> MV2File[".mv2 file in /data"]
    Put -.writes.-> MV2File
    Find -.reads.-> MV2File
    Ask -.reads.-> MV2File
    Stats -.reads.-> MV2File
```

**Sources:** [docker/cli/Dockerfile:20-33](), [docker/cli/README.md:22-88]()

---

## Image Architecture Overview

The `memvid/cli` Docker image has a layered architecture optimized for size and security:

| Layer | Component | Purpose | Reference |
|-------|-----------|---------|-----------|
| Base OS | Ubuntu 24.04 | Minimal Linux environment | [docker/cli/Dockerfile:2]() |
| System Deps | ca-certificates, curl, libssl3 | TLS support, network utilities | [docker/cli/Dockerfile:12-15]() |
| Runtime | Node.js 24 | JavaScript runtime for CLI | [docker/cli/Dockerfile:16]() |
| Application | memvid-cli@latest | Memvid CLI npm package | [docker/cli/Dockerfile:21]() |
| Security | memvid user (non-root) | Restricted permissions | [docker/cli/Dockerfile:25-26]() |
| Configuration | WORKDIR /data, ENTRYPOINT memvid | Operational defaults | [docker/cli/Dockerfile:29-32]() |

For detailed technical information about the image build process and architecture, see [Docker Image Architecture](#6.2).

**Sources:** [docker/cli/Dockerfile:1-34]()

---

## Multi-Architecture Support

The Docker image supports multiple CPU architectures [docker/README.md:46-50]():

| Architecture | Platform | Use Cases |
|--------------|----------|-----------|
| linux/amd64 | x86_64 | Most cloud servers, Intel/AMD desktops |
| linux/arm64 | ARM64 | Apple Silicon Macs, AWS Graviton, Raspberry Pi |

Docker automatically pulls the correct architecture variant for your platform. Multi-arch builds are performed via GitHub Actions using Docker Buildx [.github/workflows/docker-release.yml]().

**Sources:** [docker/README.md:46-50]()

---

## Quick Reference

### Basic Commands

```bash
# Help
docker run --rm memvid/cli

# Version
docker run --rm memvid/cli --version

# Create memory
docker run --rm -v $(pwd):/data memvid/cli create memory.mv2

# Add content
docker run --rm -v $(pwd):/data memvid/cli put memory.mv2 --input file.pdf

# Search
docker run --rm -v $(pwd):/data memvid/cli find memory.mv2 --query "text"

# Ask with LLM
docker run --rm -v $(pwd):/data -e OPENAI_API_KEY memvid/cli ask memory.mv2 "question" -m openai

# View statistics
docker run --rm -v $(pwd):/data memvid/cli stats memory.mv2
```

### Image Tags

| Tag | Description | Stability |
|-----|-------------|-----------|
| `latest` | Most recent release | Production |
| `2.0.131` | Specific version (from [docker/cli/Dockerfile:9]()) | Production |
| `2.0.x` | Version-specific tags | Production |

Pull specific versions: `docker pull memvid/cli:2.0.131`

**Sources:** [docker/cli/README.md:22-46](), [docker/cli/Dockerfile:9]()

---

## Building and Testing

For developers who need to build the Docker image locally or run tests, see [Building and Testing Docker Images](#6.3). The standard workflow is:

```bash
# Build locally
cd docker/cli
docker build -t memvid/cli:test .

# Run tests
./test.sh
```

Automated builds and releases are handled by GitHub Actions. See [Docker Release Pipeline](#8.2) for details on the CI/CD pipeline.

**Sources:** [docker/cli/TESTING.md:1-109](), [docker/README.md:29-40]()

---

## Common Configuration Scenarios

### With Environment Files

Use `.env` files for sensitive configuration:

```bash
# .env file
MEMVID_API_KEY=mv2_abc123
OPENAI_API_KEY=sk-xyz789

# Pass entire env file
docker run --rm -v $(pwd):/data --env-file .env memvid/cli ask memory.mv2 "question"
```

### Multiple Volume Mounts

Mount separate directories for input and output:

```bash
docker run --rm \
  -v $(pwd)/data:/data \
  -v $(pwd)/documents:/docs:ro \
  memvid/cli put /data/memory.mv2 --input /docs/file.pdf
```

### Custom Working Directory

Override default `/data` working directory:

```bash
docker run --rm -v $(pwd):/workspace -w /workspace memvid/cli create memory.mv2
```

**Sources:** [docker/cli/README.md:49-56]()

---

## Next Steps

- **Practical Usage**: See [Using the Docker CLI Image](#6.1) for detailed examples and usage patterns
- **Technical Details**: See [Docker Image Architecture](#6.2) for image architecture and build process
- **Development**: See [Building and Testing Docker Images](#6.3) for building and testing locally
- **CLI Reference**: See [Command Line Interface](#4.1) for complete command documentation
- **Installation Alternatives**: See [Installation](#2.1) for non-Docker installation methods

**Sources:** All referenced files in this document

---

# Page: Using the Docker CLI Image

# Using the Docker CLI Image

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-release.yml](.github/workflows/docker-release.yml)
- [docker/README.md](docker/README.md)
- [docker/cli/.dockerignore](docker/cli/.dockerignore)
- [docker/cli/Dockerfile](docker/cli/Dockerfile)
- [docker/cli/README.md](docker/cli/README.md)
- [docker/cli/TESTING.md](docker/cli/TESTING.md)

</details>



This document provides a practical guide for running the Memvid CLI through the `memvid/cli` Docker image. It covers pulling the image from Docker Hub, volume mounting patterns, environment variable configuration, and common usage workflows. For technical details about the image's internal structure and build process, see [Docker Image Architecture](#6.2). For information about building and testing images locally, see [Building and Testing Docker Images](#6.3). For comprehensive CLI command reference, see [Command Line Interface](#4.1).

## Prerequisites

The following must be installed on your system:

- Docker Engine 20.10+ or Docker Desktop
- Bash-compatible shell (for examples using `$(pwd)`)

The `memvid/cli` image supports two architectures:
- `linux/amd64`
- `linux/arm64`

Docker automatically selects the appropriate architecture for your system.

Sources: [docker/README.md:67-71]()

## Image Repository

The official Docker image is published to Docker Hub:

| Registry | Image Name | Tags |
|----------|-----------|------|
| Docker Hub | `memvid/cli` | `latest`, version-specific (e.g., `2.0.131`) |

Sources: [docker/README.md:63-66]()

## Pulling the Image

```bash
docker pull memvid/cli
```

This pulls the `latest` tag by default. To pull a specific version:

```bash
docker pull memvid/cli:2.0.131
```

Verify the image is available:

```bash
docker images | grep memvid
```

Sources: [docker/cli/README.md:8-9](), [docker/README.md:34]()

## Volume Mounting Architecture

The Docker image requires volume mounting to persist `.mv2` memory files on the host filesystem. The container's working directory is `/data`.

### Volume Mounting Flow

```mermaid
graph LR
    HostDir["Host Directory<br/>(e.g., /home/user/memories)"]
    DockerRun["docker run -v"]
    ContainerData["Container /data<br/>(WORKDIR)"]
    MemvidCLI["memvid CLI binary"]
    MV2File[".mv2 file"]
    
    HostDir -->|"$(pwd):/data"| DockerRun
    DockerRun --> ContainerData
    ContainerData --> MemvidCLI
    MemvidCLI -->|"reads/writes"| MV2File
    MV2File -->|"persisted to"| HostDir
```

Sources: [docker/cli/README.md:12](), [docker/cli/TESTING.md:33-35]()

### Basic Volume Mount Pattern

The standard pattern mounts the current directory to `/data`:

```bash
docker run --rm -v $(pwd):/data memvid/cli <command> <file.mv2>
```

Components:
- `--rm`: Remove container after execution
- `-v $(pwd):/data`: Mount current directory to `/data`
- `memvid/cli`: Image name
- `<command>`: CLI command (e.g., `create`, `put`, `find`)
- `<file.mv2>`: Memory file path relative to `/data`

Sources: [docker/cli/README.md:12](), [docker/README.md:37]()

## Basic Command Patterns

### Displaying Help

```bash
docker run --rm memvid/cli
```

or

```bash
docker run --rm memvid/cli --help
```

Sources: [docker/cli/README.md:24-25](), [docker/cli/TESTING.md:15-16]()

### Displaying Version

```bash
docker run --rm memvid/cli --version
```

Sources: [docker/cli/README.md:27-28](), [docker/cli/TESTING.md:18-19]()

### Creating a Memory File

```bash
docker run --rm -v $(pwd):/data memvid/cli create my-memory.mv2
```

This creates `my-memory.mv2` in the host's current directory.

Sources: [docker/cli/README.md:11-12](), [docker/cli/README.md:30-31]()

### Adding Content

```bash
docker run --rm -v $(pwd):/data memvid/cli put my-memory.mv2 --input document.pdf
```

The `document.pdf` file must exist in the current directory (mounted to `/data`).

Sources: [docker/cli/README.md:15](), [docker/cli/README.md:33-34]()

### Searching

```bash
docker run --rm -v $(pwd):/data memvid/cli find my-memory.mv2 --query "search term"
```

Sources: [docker/cli/README.md:18](), [docker/cli/README.md:36-37]()

### Viewing Statistics

```bash
docker run --rm -v $(pwd):/data memvid/cli stats my-memory.mv2
```

Sources: [docker/cli/README.md:44-45](), [docker/cli/TESTING.md:47-50]()

## Environment Variables

### Environment Variable Flow

```mermaid
graph TB
    HostEnv["Host Environment Variables"]
    DockerE["docker run -e"]
    ContainerEnv["Container Environment"]
    MemvidCLI["memvid CLI process"]
    APICall["External API calls"]
    
    HostEnv -->|"OPENAI_API_KEY"| DockerE
    HostEnv -->|"MEMVID_API_KEY"| DockerE
    DockerE --> ContainerEnv
    ContainerEnv --> MemvidCLI
    MemvidCLI -->|"authenticated requests"| APICall
```

Sources: [docker/cli/README.md:39-42](), [docker/cli/README.md:48-56]()

### Supported Environment Variables

| Variable | Purpose | Required For |
|----------|---------|--------------|
| `MEMVID_API_KEY` | Memvid cloud features authentication | Cloud-based operations |
| `OPENAI_API_KEY` | OpenAI API access | `ask` command with `-m openai` |

Sources: [docker/cli/README.md:51-55]()

### Passing Environment Variables

#### Explicit Pass

```bash
docker run --rm -v $(pwd):/data \
  -e OPENAI_API_KEY="sk-..." \
  memvid/cli ask my-memory.mv2 "What is this about?" -m openai
```

Sources: [docker/cli/README.md:40-42]()

#### Implicit Pass (from Host)

```bash
docker run --rm -v $(pwd):/data \
  -e MEMVID_API_KEY \
  -e OPENAI_API_KEY \
  memvid/cli ask my-memory.mv2 "your question"
```

Using `-e VAR_NAME` without a value passes the variable's value from the host environment.

Sources: [docker/cli/README.md:52-55]()

## Shell Alias Setup

### Alias Configuration

Add to `~/.bashrc` or `~/.zshrc`:

```bash
alias memvid='docker run --rm -v $(pwd):/data -e MEMVID_API_KEY -e OPENAI_API_KEY memvid/cli'
```

After sourcing the file (`source ~/.bashrc`), use the CLI as if locally installed:

```bash
memvid create my-memory.mv2
memvid put my-memory.mv2 --input docs/
memvid find my-memory.mv2 --query "hello"
```

Sources: [docker/cli/README.md:58-72]()

### Alias Command Mapping

```mermaid
graph LR
    UserCmd["memvid create<br/>my-memory.mv2"]
    AliasExpand["docker run --rm<br/>-v $(pwd):/data<br/>-e MEMVID_API_KEY<br/>-e OPENAI_API_KEY<br/>memvid/cli"]
    ContainerExec["memvid CLI in container<br/>creates my-memory.mv2"]
    
    UserCmd -->|"shell alias expands"| AliasExpand
    AliasExpand -->|"executes"| ContainerExec
```

Sources: [docker/cli/README.md:62-64]()

## Docker Compose Integration

### Compose File Example

Create `docker-compose.yml`:

```yaml
version: '3.8'
services:
  memvid:
    image: memvid/cli:latest
    volumes:
      - ./data:/data
    environment:
      - MEMVID_API_KEY=${MEMVID_API_KEY}
      - OPENAI_API_KEY=${OPENAI_API_KEY}
    entrypoint: ["memvid"]
    command: ["stats", "my-memory.mv2"]
```

Sources: [docker/cli/README.md:74-88]()

### Running with Compose

```bash
# Run the defined command
docker-compose up memvid

# Override command
docker-compose run memvid create new-memory.mv2

# Interactive shell
docker-compose run memvid find my-memory.mv2 --query "test"
```

The volume mount `./data:/data` persists files in the `data/` directory relative to the `docker-compose.yml` file.

Sources: [docker/cli/README.md:74-88]()

## Common Workflows

### Workflow 1: Creating and Populating a Memory

```bash
# Create memory
docker run --rm -v $(pwd):/data memvid/cli create knowledge-base.mv2

# Add multiple documents
docker run --rm -v $(pwd):/data memvid/cli put knowledge-base.mv2 --input document1.pdf
docker run --rm -v $(pwd):/data memvid/cli put knowledge-base.mv2 --input document2.txt
docker run --rm -v $(pwd):/data memvid/cli put knowledge-base.mv2 --input document3.docx

# Verify ingestion
docker run --rm -v $(pwd):/data memvid/cli stats knowledge-base.mv2
```

Sources: [docker/cli/TESTING.md:26-50]()

### Workflow 2: Search and Query

```bash
# Lexical search
docker run --rm -v $(pwd):/data memvid/cli find knowledge-base.mv2 --query "machine learning"

# RAG-based question answering
docker run --rm -v $(pwd):/data \
  -e OPENAI_API_KEY \
  memvid/cli ask knowledge-base.mv2 "Explain machine learning" -m openai
```

Sources: [docker/cli/README.md:36-42]()

### Workflow 3: Testing with Temporary Directory

```bash
# Create test environment
mkdir -p /tmp/memvid-test
cd /tmp/memvid-test

# Create test document
echo "This is a test document about AI and machine learning." > test.txt

# Create memory
docker run --rm -v $(pwd):/data memvid/cli create test-memory.mv2

# Add document
docker run --rm -v $(pwd):/data memvid/cli put test-memory.mv2 --input test.txt

# Search
docker run --rm -v $(pwd):/data memvid/cli find test-memory.mv2 --query "AI"

# Cleanup
cd -
rm -rf /tmp/memvid-test
```

Sources: [docker/cli/TESTING.md:22-51]()

## Docker Run Command Structure

### Complete Command Anatomy

```mermaid
graph LR
    DockerCmd["docker run"]
    Flags["--rm<br/>-v $(pwd):/data<br/>-e MEMVID_API_KEY<br/>-e OPENAI_API_KEY"]
    Image["memvid/cli"]
    CLICmd["create | put | find | ask | stats"]
    Args["my-memory.mv2<br/>--input file<br/>--query text"]
    
    DockerCmd --> Flags
    Flags --> Image
    Image --> CLICmd
    CLICmd --> Args
```

Sources: [docker/cli/README.md:11-45]()

### Flag Reference

| Flag | Purpose | Example |
|------|---------|---------|
| `--rm` | Remove container after exit | Standard for stateless operations |
| `-v <host>:<container>` | Mount volume | `-v $(pwd):/data` |
| `-e <VAR>=<value>` | Set environment variable | `-e OPENAI_API_KEY="sk-..."` |
| `-e <VAR>` | Pass environment variable from host | `-e MEMVID_API_KEY` |
| `--platform` | Specify architecture | `--platform linux/amd64` |

Sources: [docker/cli/README.md:12](), [docker/cli/TESTING.md:79-84]()

## Troubleshooting

### Permission Errors on Volume Mount

**Symptom**: Cannot write to `/data` in container

**Solution**: Ensure host directory has appropriate permissions. The container runs as the `memvid` user (non-root).

```bash
chmod 755 /path/to/your/directory
```

Sources: [docker/README.md:72-74](), [docker/cli/TESTING.md:98-102]()

### Memory File Not Found

**Symptom**: Error indicating `.mv2` file doesn't exist

**Solution**: Verify the file exists in the mounted directory:

```bash
ls -la $(pwd)/*.mv2
```

Remember that paths inside the container are relative to `/data`.

Sources: [docker/cli/TESTING.md:24-35]()

### Image Not Available Locally

**Symptom**: `Unable to find image 'memvid/cli:test' locally`

**Solution**: Pull the image explicitly:

```bash
docker pull memvid/cli
```

Or build locally if testing:

```bash
docker build -t memvid/cli:test docker/cli
```

Sources: [docker/cli/TESTING.md:91-96]()

### CLI Binary Not Found in Container

**Symptom**: `memvid: command not found`

**Solution**: Verify the npm package is installed:

```bash
docker run --rm memvid/cli which memvid
```

This should output the path to the `memvid` binary. If not, the image build may have failed.

Sources: [docker/cli/TESTING.md:104-108]()

### Platform-Specific Issues

**Symptom**: Performance issues or compatibility errors on ARM architecture

**Solution**: Explicitly specify platform:

```bash
docker run --rm --platform linux/arm64 -v $(pwd):/data memvid/cli create test.mv2
```

Or for AMD64:

```bash
docker run --rm --platform linux/amd64 -v $(pwd):/data memvid/cli create test.mv2
```

Sources: [docker/cli/TESTING.md:72-88]()

## Security Considerations

The `memvid/cli` image runs as a non-root user (`memvid`) for improved security. When mounting host directories, ensure:

1. The host directory has permissions that allow the container's user to read/write
2. Sensitive API keys are passed via environment variables, not embedded in scripts
3. The `--rm` flag is used to avoid leaving stopped containers with environment variables

Sources: [docker/README.md:72-74]()

## Related Documentation

- [Docker Image Architecture](#6.2): Technical details of image construction
- [Building and Testing Docker Images](#6.3): Developer guide for local builds
- [Command Line Interface](#4.1): Complete CLI command reference
- [Quick Start Tutorial](#2.2): End-to-end usage examples

Sources: [docker/README.md:77-82]()

---

# Page: Docker Image Architecture

# Docker Image Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/docker-release.yml](.github/workflows/docker-release.yml)
- [docker/cli/.dockerignore](docker/cli/.dockerignore)
- [docker/cli/Dockerfile](docker/cli/Dockerfile)
- [docker/core/DOCKER.md](docker/core/DOCKER.md)
- [docker/core/Dockerfile](docker/core/Dockerfile)

</details>



This page provides technical documentation of the Memvid CLI Docker image architecture, including base OS selection, runtime environment, security configuration, and multi-architecture support. For practical usage instructions, see [Using the Docker CLI Image](). For build and test procedures, see [Building and Testing Docker Images]().

## Base Image Selection

The Memvid CLI Docker image uses `ubuntu:24.04` as its base operating system [docker/cli/Dockerfile:2](). This choice provides:

| Aspect | Rationale |
|--------|-----------|
| **LTS Support** | Ubuntu 24.04 is a Long-Term Support release with extended maintenance |
| **Package Availability** | Comprehensive apt repositories for system dependencies |
| **Node.js Compatibility** | Official NodeSource repositories provide Node.js 24 packages |
| **Size vs Functionality** | Balances image size with complete system utilities |
| **SSL/TLS Support** | Native `libssl3` for secure connections [docker/cli/Dockerfile:15]() |

The image uses minimal system dependencies installed via `apt-get` with the `--no-install-recommends` flag to reduce image size [docker/cli/Dockerfile:12]().

**Sources:** [docker/cli/Dockerfile:2-18]()

## Image Layer Architecture

```mermaid
graph TB
    Base["ubuntu:24.04<br/>Base Image"]
    SysDeps["System Dependencies<br/>ca-certificates, curl, libssl3"]
    NodeSetup["Node.js Setup<br/>NodeSource repository"]
    NodeInstall["Node.js 24 Runtime<br/>npm package manager"]
    CLI["memvid-cli@latest<br/>Global npm package"]
    User["Non-root User<br/>memvid user created"]
    WorkDir["Working Directory<br/>/data mount point"]
    Entry["Entry Point<br/>ENTRYPOINT + CMD"]
    
    Base --> SysDeps
    SysDeps --> NodeSetup
    NodeSetup --> NodeInstall
    NodeInstall --> CLI
    CLI --> User
    User --> WorkDir
    WorkDir --> Entry
    
    SysDeps -.cleanup.-> CacheClean["apt cache cleanup<br/>/var/lib/apt/lists/*"]
    CLI -.cleanup.-> NpmClean["npm cache clean --force"]
```

**Layer Breakdown:**

1. **Base Layer**: Ubuntu 24.04 foundation
2. **System Dependencies**: SSL certificates and curl for secure package downloads
3. **Node.js Repository**: NodeSource setup script adds Node.js 24 repository
4. **Node.js Runtime**: Full Node.js 24 installation including npm
5. **CLI Application**: Global installation of `memvid-cli` package
6. **User Configuration**: Non-root user creation with home directory
7. **Filesystem Setup**: Working directory configuration
8. **Execution Setup**: Container entry point configuration

**Sources:** [docker/cli/Dockerfile:1-33]()

## Runtime Environment Configuration

### Node.js Installation

The image installs Node.js 24 via the official NodeSource repository:

```mermaid
graph LR
    Download["curl -fsSL<br/>NodeSource setup script"]
    Setup["setup_24.x script<br/>Configure apt repository"]
    Install["apt-get install nodejs<br/>Node.js 24 + npm"]
    
    Download --> Setup
    Setup --> Install
```

This approach [docker/cli/Dockerfile:16-17]():
- Ensures Node.js 24 specifically (not system default)
- Provides npm package manager
- Maintains consistent runtime across architectures
- Enables native module compilation if needed

### System Dependencies

Required system packages [docker/cli/Dockerfile:12-15]():

| Package | Purpose |
|---------|---------|
| `ca-certificates` | SSL/TLS certificate validation for HTTPS connections |
| `curl` | Download NodeSource repository setup script |
| `libssl3` | OpenSSL 3 library for cryptographic operations |

The image performs cache cleanup after installation [docker/cli/Dockerfile:18]() to reduce final image size by removing apt package lists.

**Sources:** [docker/cli/Dockerfile:11-22]()

## Package Installation Strategy

### CLI Installation

The `memvid-cli` package is installed globally via npm [docker/cli/Dockerfile:21]():

```bash
npm install -g memvid-cli@latest
```

This strategy:
- Places the `memvid` binary in the global PATH at `/usr/local/bin/memvid`
- Uses `@latest` to track the current stable release
- Enables easy command execution without path qualifiers
- Follows the same installation pattern as local development

The npm cache is cleaned immediately after installation [docker/cli/Dockerfile:22]() to minimize image size:

```bash
npm cache clean --force
```

### Version Pinning

The Dockerfile includes a version label [docker/cli/Dockerfile:9]() that tracks the intended CLI version, though the actual installation uses `@latest`. This label serves documentation and troubleshooting purposes.

**Sources:** [docker/cli/Dockerfile:20-22](), [docker/cli/Dockerfile:9]()

## Security Configuration

### Non-Root User Execution

The image implements security best practices by running as a non-root user [docker/cli/Dockerfile:24-26]():

```dockerfile
RUN useradd -m memvid
USER memvid
```

**Security Benefits:**

| Aspect | Benefit |
|--------|---------|
| **Privilege Limitation** | Process cannot perform root-level system operations |
| **Container Isolation** | Limits potential damage from container breakout vulnerabilities |
| **File Permissions** | Created files inherit non-root ownership |
| **Kubernetes Compatibility** | Meets pod security standards for restricted workloads |

### User Configuration

The `memvid` user is created with:
- Home directory (`-m` flag creates `/home/memvid`)
- No password (container execution only)
- Default shell and minimal permissions

All subsequent Dockerfile instructions and container runtime operations execute as this user.

**Sources:** [docker/cli/Dockerfile:24-26]()

## Filesystem Layout

```mermaid
graph TB
    subgraph "Container Filesystem"
        Root["/"]
        Usr["/usr/local/bin/memvid<br/>CLI executable"]
        Home["/home/memvid<br/>User home directory"]
        Data["/data<br/>WORKDIR - memory files"]
        Node["/usr/bin/node<br/>Node.js runtime"]
    end
    
    subgraph "Volume Mount (Runtime)"
        HostDir["Host Directory<br/>$(pwd)"]
    end
    
    Root --> Usr
    Root --> Home
    Root --> Data
    Root --> Node
    
    HostDir -.docker run -v.-> Data
    
    Data -.stores.-> MV2["*.mv2 files<br/>Memory storage"]
    Data -.stores.-> MV2E["*.mv2e files<br/>Encrypted memories"]
    Data -.reads.-> Input["Input documents<br/>PDF, DOCX, etc"]
```

### Working Directory

The container uses `/data` as its working directory [docker/cli/Dockerfile:29]():

```dockerfile
WORKDIR /data
```

**Design Rationale:**

- **Predictable Location**: All file operations default to `/data`
- **Volume Mount Target**: Natural destination for `-v $(pwd):/data` mounts
- **Relative Path Support**: Commands can use relative paths like `./my-memory.mv2`
- **Clean Separation**: Isolates user data from system files

### File Path Resolution

When users run commands like:
```bash
docker run --rm -v $(pwd):/data memvid/cli create my-memory.mv2
```

The path resolution works as:
1. Container `WORKDIR` is `/data`
2. Host current directory mounts to `/data`
3. CLI resolves `my-memory.mv2` relative to `/data`
4. File appears in host current directory after creation

**Sources:** [docker/cli/Dockerfile:28-29]()

## Container Entry Point Configuration

### Entry Point and Command

The image configures container execution with [docker/cli/Dockerfile:31-33]():

```dockerfile
ENTRYPOINT ["memvid"]
CMD ["--help"]
```

**Execution Model:**

```mermaid
graph LR
    User["User Command<br/>docker run memvid/cli [args]"]
    
    subgraph "Container Execution"
        EP["ENTRYPOINT<br/>memvid"]
        Args["User Args<br/>[args]"]
        Cmd["Default CMD<br/>--help"]
        
        EP --> Combine["Combined:<br/>memvid [args]"]
        Args -.override.-> Cmd
    end
    
    User --> Args
    Combine --> Process["Process Execution"]
```

**Behavior:**

| Docker Run Command | Actual Execution |
|--------------------|------------------|
| `docker run memvid/cli` | `memvid --help` |
| `docker run memvid/cli --version` | `memvid --version` |
| `docker run memvid/cli create test.mv2` | `memvid create test.mv2` |
| `docker run memvid/cli find db.mv2 -q "query"` | `memvid find db.mv2 -q "query"` |

The `ENTRYPOINT` ensures all container executions run the `memvid` CLI, while `CMD` provides a helpful default that displays usage information when no arguments are provided.

**Sources:** [docker/cli/Dockerfile:31-33]()

## Multi-Architecture Support

### Supported Platforms

The Docker image is built for multiple architectures via GitHub Actions CI/CD [github/workflows/docker-release.yml:45-46]():

| Architecture | Platform String | Use Case |
|--------------|----------------|----------|
| **AMD64** | `linux/amd64` | x86-64 servers, cloud instances, desktop development |
| **ARM64** | `linux/arm64` | Apple Silicon (M1/M2/M3), AWS Graviton, ARM servers |

### Build Process

Multi-architecture builds use Docker Buildx, configured in the `docker-release.yml` workflow [github/workflows/docker-release.yml:27-28]():

```mermaid
graph TB
    Source["Source Code<br/>docker/cli/Dockerfile"]
    
    subgraph "Docker Buildx"
        Builder["buildx builder<br/>Multi-platform support"]
        AMD["Build linux/amd64<br/>x86-64 instructions"]
        ARM["Build linux/arm64<br/>ARM instructions"]
    end
    
    subgraph "Docker Hub"
        Manifest["Manifest List<br/>memvid/cli:latest"]
        ImageAMD["Image: amd64 layer"]
        ImageARM["Image: arm64 layer"]
    end
    
    Source --> Builder
    Builder --> AMD
    Builder --> ARM
    
    AMD --> ImageAMD
    ARM --> ImageARM
    
    ImageAMD --> Manifest
    ImageARM --> Manifest
```

When users pull the image, Docker automatically selects the appropriate architecture variant based on the host system.

### Architecture-Specific Considerations

Both architectures:
- Use the same Dockerfile without modification
- Install Node.js 24 via NodeSource (provides arch-specific binaries)
- Run identical npm packages (Node.js handles platform differences)
- Support the same feature set without limitations

**Sources:** [github/workflows/docker-release.yml:27-28](), [github/workflows/docker-release.yml:45-46]()

## Build Context Optimization

### .dockerignore Configuration

The build context excludes unnecessary files via `.dockerignore` [docker/cli/.dockerignore:1-8]():

```
node_modules
npm-debug.log
.git
.gitignore
*.md
.env
.DS_Store
```

**Optimization Benefits:**

| Pattern | Purpose | Size Impact |
|---------|---------|-------------|
| `node_modules/` | Exclude local dependencies (uses npm install) | High |
| `npm-debug.log` | Exclude debug artifacts | Low |
| `.git/` | Exclude version control history | High |
| `.gitignore` | Exclude Git configuration | Negligible |
| `*.md` | Exclude documentation files | Low |
| `.env` | Exclude environment variables (security) | Negligible |
| `.DS_Store` | Exclude macOS metadata | Negligible |

### Build Context Flow

```mermaid
graph LR
    Host["Host Files<br/>docker/cli/"]
    
    subgraph "Build Context Filter"
        Include["Included:<br/>Dockerfile<br/>.dockerignore"]
        Exclude["Excluded:<br/>node_modules/<br/>.git/<br/>*.md"]
    end
    
    Docker["Docker Daemon<br/>Build Process"]
    
    Host --> Include
    Host -.filtered.-> Exclude
    Include --> Docker
```

Only the Dockerfile and .dockerignore are needed in the build context since:
- No source files are copied into the image
- All dependencies come from apt and npm registries
- The image builds in a clean environment

**Sources:** [docker/cli/.dockerignore:1-8]()

## Image Metadata

### OCI Labels

The image includes Open Container Initiative (OCI) standard labels [docker/cli/Dockerfile:4-9]():

| Label | Value | Purpose |
|-------|-------|---------|
| `org.opencontainers.image.title` | "Memvid CLI" | Human-readable name |
| `org.opencontainers.image.description` | "AI memory CLI with semantic search" | Brief description |
| `org.opencontainers.image.url` | "https://memvid.com" | Project website |
| `org.opencontainers.image.source` | "https://github.com/memvid/memvid" | Source repository |
| `org.opencontainers.image.vendor` | "Memvid" | Organization name |
| `org.opencontainers.image.version` | "2.0.131" | Version identifier |

These labels:
- Enable discovery in container registries
- Provide metadata for container management tools
- Document image provenance and purpose
- Support automated vulnerability scanning

Users can inspect labels with:
```bash
docker inspect memvid/cli | jq '.[0].Config.Labels'
```

**Sources:** [docker/cli/Dockerfile:4-9]()

## Image Size Optimization

### Layer Optimization Techniques

```mermaid
graph TB
    Tech1["Single RUN for apt-get<br/>Combine update + install + cleanup"]
    Tech2["--no-install-recommends<br/>Minimal package installation"]
    Tech3["rm -rf /var/lib/apt/lists/*<br/>Remove package lists"]
    Tech4["npm cache clean --force<br/>Remove npm cache"]
    Tech5[".dockerignore patterns<br/>Minimize build context"]
    
    Tech1 --> Layers["Fewer Layers<br/>Smaller Image"]
    Tech2 --> Layers
    Tech3 --> Layers
    Tech4 --> Layers
    Tech5 --> Layers
    
    Layers --> Final["Final Image<br/>Optimized Size"]
```

The Dockerfile employs several size optimization strategies:

1. **Combined RUN Commands**: [docker/cli/Dockerfile:12-18]() combines apt operations in a single layer with immediate cleanup
2. **Minimal Dependencies**: Uses `--no-install-recommends` to exclude suggested packages
3. **Cache Cleanup**: Removes apt lists and npm cache in the same layers that create them
4. **Build Context Filtering**: .dockerignore prevents large files from entering the build

These optimizations reduce the final image size while maintaining full CLI functionality.

**Sources:** [docker/cli/Dockerfile:12-22](), [docker/cli/.dockerignore:1-8]()

---

# Page: Building and Testing Docker Images

# Building and Testing Docker Images

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-release.yml](.github/workflows/docker-release.yml)
- [docker/cli/.dockerignore](docker/cli/.dockerignore)
- [docker/cli/Dockerfile](docker/cli/Dockerfile)
- [docker/cli/test.sh](docker/cli/test.sh)
- [docker/core/Dockerfile.test](docker/core/Dockerfile.test)
- [docker/core/README.md](docker/core/README.md)
- [docker/core/docker-compose.yml](docker/core/docker-compose.yml)

</details>



## Purpose and Scope

This page provides instructions for locally building and testing the Memvid CLI Docker image. It covers the build process, the test script validation suite, and manual testing procedures. It also details the CI/CD integration for Docker releases.

For information about using the pre-built Docker image from Docker Hub, see [Using the Docker CLI Image](#6.1). For details about the image's internal architecture and design, see [Docker Image Architecture](#6.2).

**Sources:** [docker/cli/Dockerfile:1-34](), [docker/cli/test.sh:1-45](), [.github/workflows/docker-release.yml:1-51]()

---

## Overview of Build and Test Workflow

The Docker image build and test process consists of three main phases: building the image from the Dockerfile, running automated tests via the test script, and optional manual validation. For official releases, a GitHub Actions workflow automates the build and push to Docker Hub.

```mermaid
graph TD
    subgraph "Local Development Workflow"
        A["Dockerfile<br/>(docker/cli/Dockerfile)"]
        B["dockerignore<br/>(docker/cli/.dockerignore)"]
        C["Local 'docker build' command"]
        D["Built Image<br/>(memvid/cli:test)"]
        E["test.sh script<br/>(docker/cli/test.sh)"]
        F["Automated Tests<br/>(help, version, create)"]
        G["Manual Validation<br/>(Interactive 'docker run')"]
    end

    subgraph "CI/CD Release Workflow"
        H["Push Tag 'v*'<br/>or workflow_dispatch"]
        I["GitHub Actions Workflow<br/>(.github/workflows/docker-release.yml)"]
        J["Setup QEMU & Buildx"]
        K["Login to Docker Hub"]
        L["Extract Version Tag"]
        M["Build and Push<br/>(Multi-platform: amd64, arm64)"]
        N["Docker Hub<br/>(memvid/cli:latest, memvid/cli:vX.Y.Z)"]
    end

    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G

    H --> I
    I --> J
    J --> K
    K --> L
    L --> M
    M --> N
```

**Sources:** [docker/cli/Dockerfile:1-34](), [docker/cli/test.sh:1-45](), [docker/cli/.dockerignore:1-8](), [.github/workflows/docker-release.yml:1-51]()

---

## Building the Docker Image

### Basic Build Command

To build the Docker image locally, execute the following command from the repository root:

```bash
docker build -t memvid/cli:test docker/cli/
```

This command uses the Dockerfile located at [docker/cli/Dockerfile:1-34]() and tags the resulting image as `memvid/cli:test`.

**Sources:** [docker/cli/test.sh:9-10]()

### Build Context and File Exclusions

The build context is the `docker/cli/` directory. The `.dockerignore` file excludes unnecessary files from the build context to optimize build speed and reduce image size:

| Excluded Pattern | Purpose |
|-----------------|---------|
| `node_modules` | Prevents local npm packages from being copied |
| `npm-debug.log` | Excludes npm debugging logs |
| `.git` | Excludes git repository metadata |
| `.gitignore` | Excludes git configuration |
| `*.md` | Excludes documentation files |
| `.env` | Excludes environment variable files |
| `.DS_Store` | Excludes macOS system files |

**Sources:** [docker/cli/.dockerignore:1-8]()

### Build Process Stages

The Dockerfile executes the following stages during the build:

```mermaid
graph TD
    subgraph "Stage 1: Base Image"
        A["FROM ubuntu:24.04"]
        B["Add OCI labels<br/>(lines 4-9)"]
    end

    subgraph "Stage 2: System Dependencies & Node.js"
        C["apt-get update"]
        D["Install ca-certificates,<br/>curl, libssl3"]
        E["Install Node.js 24<br/>(via nodesource)"]
        F["Clean apt cache"]
    end

    subgraph "Stage 3: CLI Installation"
        G["npm install -g<br/>memvid-cli@latest"]
        H["npm cache clean"]
    end

    subgraph "Stage 4: Security & Configuration"
        I["Create memvid user<br/>(useradd)"]
        J["Switch to memvid USER"]
        K["Set WORKDIR /data"]
        L["Configure ENTRYPOINT<br/>and CMD"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
```

**Sources:** [docker/cli/Dockerfile:2-33]()

---

## Automated Testing with test.sh

### Test Script Execution

The test script [docker/cli/test.sh:1-45]() automates the validation of the Docker image. To run it:

```bash
cd docker/cli
chmod +x test.sh
./test.sh
```

### Test Suite Components

The test script performs four distinct validation checks:

| Test | Command Executed | Expected Outcome | Line Reference |
|------|------------------|------------------|----------------|
| **Build Test** | `docker build -t memvid/cli:test` | Successful image build | [docker/cli/test.sh:9-10]() |
| **Help Test** | `docker run --rm memvid/cli:test --help` | Help text displayed | [docker/cli/test.sh:16-17]() |
| **Version Test** | `docker run --rm memvid/cli:test --version` | Version information or graceful failure | [docker/cli/test.sh:20-21]() |
| **Create Test** | `docker run --rm -v $TEST_DIR:/data memvid/cli:test create test-memory.mv2` | Memory file creation attempt | [docker/cli/test.sh:31-33]() |

**Sources:** [docker/cli/test.sh:1-45]()

### Test Script Flow

```mermaid
graph TD
    A["'test.sh' execution starts"]
    B["Build image<br/>(IMAGE_NAME='memvid/cli:test')"]
    C["Test 1: Run help command<br/>('docker run --rm --help')"]
    D["Test 2: Run version command<br/>('docker run --rm --version')"]
    E["Test 3: Create temp directory<br/>('mktemp -d')"]
    F["Create 'test.txt' document"]
    G["Run create command<br/>with volume mount<br/>('-v $TEST_DIR:/data')"]
    H["Cleanup temp directory<br/>('rm -rf $TEST_DIR')"]
    I["Display manual test instructions"]
    J["Exit with success"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J

    style B fill:#f9f9f9
    style G fill:#f9f9f9
```

**Sources:** [docker/cli/test.sh:9-44]()

### Volume Mount Testing

The create test validates that volume mounting works correctly by:

1. Creating a temporary directory at [docker/cli/test.sh:25]()
2. Creating a test document with sample content at [docker/cli/test.sh:29]()
3. Mounting the directory as `/data` inside the container at [docker/cli/test.sh:31-33]()
4. Attempting to create a memory file `test-memory.mv2`
5. Cleaning up the temporary directory at [docker/cli/test.sh:36-37]()

This ensures that the container can read from and write to mounted volumes, which is essential for persisting `.mv2` memory files.

**Sources:** [docker/cli/test.sh:24-37]()

---

## Manual Testing and Validation

### Interactive Testing Commands

After building the image, you can perform manual testing using the following commands:

```bash
# Test help output
docker run --rm memvid/cli:test --help

# Test with current directory mounted
docker run --rm -v $(pwd):/data memvid/cli:test create my-memory.mv2

# Test with environment variables
docker run --rm \
  -v $(pwd):/data \
  -e OPENAI_API_KEY=your-key \
  memvid/cli:test put my-memory.mv2 document.pdf
```

These commands are suggested by the test script output at [docker/cli/test.sh:42-44]().

**Sources:** [docker/cli/test.sh:42-44]()

### Validation Checklist

When manually validating the Docker image, verify the following:

| Aspect | Validation Method | Expected Result |
|--------|-------------------|-----------------|
| **Basic Commands** | Run `--help` | Displays CLI help text |
| **User Context** | Check `docker run --rm memvid/cli:test whoami` | Returns `memvid` (non-root) |
| **Working Directory** | Check `docker run --rm memvid/cli:test pwd` | Returns `/data` |
| **Volume Mounting** | Mount local directory and create file | File appears in mounted directory |
| **Node.js Runtime** | Check `docker run --rm memvid/cli:test node --version` | Returns Node.js 24.x version |
| **CLI Availability** | Check `docker run --rm memvid/cli:test which memvid` | Returns `/usr/local/bin/memvid` or similar |

**Sources:** [docker/cli/Dockerfile:24-33]()

---

## Build Optimization Considerations

### Layer Caching Strategy

The Dockerfile is structured to maximize Docker's layer caching:

1. **Base image and labels** ([docker/cli/Dockerfile:2-9]()) - Rarely changes
2. **System dependencies** ([docker/cli/Dockerfile:12-18]()) - Stable, changes infrequently
3. **CLI installation** ([docker/cli/Dockerfile:21-22]()) - Changes with CLI updates
4. **User and configuration** ([docker/cli/Dockerfile:25-33]()) - Rarely changes

This ordering ensures that CLI updates only invalidate layers from step 3 onward, preserving cached layers for system dependencies.

**Sources:** [docker/cli/Dockerfile:2-33]()

### Multi-Architecture Builds

While the basic build command creates images for the host architecture, the CI/CD system supports multi-architecture builds. For local multi-architecture builds, use:

```bash
docker buildx build \
  --platform linux/amd64,linux/arm64 \
  -t memvid/cli:test \
  docker/cli/
```

For information about the automated multi-architecture release process, see [Docker Release Pipeline](#8.2).

**Sources:** [docker/cli/Dockerfile:1-34]()

---

## CI/CD Integration for Docker Releases

The Memvid Docker images are automatically built and published to Docker Hub via a GitHub Actions workflow defined in [.github/workflows/docker-release.yml:1-51]().

### Trigger Conditions

The workflow is triggered on two conditions:
1. A `push` event to a Git tag matching the pattern `v*` (e.g., `v2.0.131`) [github/workflows/docker-release.yml:4-6]().
2. Manually via `workflow_dispatch` [github/workflows/docker-release.yml:7-8]().

### Workflow Steps

The `build-and-push` job [github/workflows/docker-release.yml:14-51]() performs the following steps:

```mermaid
graph TD
    A["'build-and-push' Job Start"]
    B["Checkout Code<br/>(actions/checkout@v6)"]
    C["Set up QEMU<br/>(docker/setup-qemu-action)"]
    D["Set up Docker Buildx<br/>(docker/setup-buildx-action)"]
    E["Login to Docker Hub<br/>(docker/login-action)"]
    F["Extract Version from Git Tag<br/>(e.g., 'v2.0.131' -> '2.0.131')"]
    G["Build and Push Docker Image<br/>(docker/build-push-action)"]
    H["Multi-platform Build<br/>(linux/amd64, linux/arm64)"]
    I["Push to Docker Hub"]
    J["Tag Images:<br/>'memvid/cli:latest'<br/>'memvid/cli:2.0.131'"]
    K["Cache Build Layers<br/>(type=gha)"]
    L["'build-and-push' Job End"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    G --> I
    G --> J
    G --> K
    K --> L
```

**Sources:** [.github/workflows/docker-release.yml:14-51]()

### Key Actions and Features

- **`actions/checkout@v6`**: Checks out the repository code [github/workflows/docker-release.yml:21-22]().
- **`docker/setup-qemu-action`**: Sets up QEMU for multi-architecture emulation, enabling builds for `arm64` on `amd64` runners [github/workflows/docker-release.yml:24-25]().
- **`docker/setup-buildx-action`**: Initializes Docker Buildx, which is required for multi-platform builds and advanced caching [github/workflows/docker-release.yml:27-28]().
- **`docker/login-action`**: Authenticates with Docker Hub using secrets `DOCKERHUB_USERNAME` and `DOCKERHUB_TOKEN` [github/workflows/docker-release.yml:30-34]().
- **Version Extraction**: The workflow extracts the version number from the Git tag (e.g., `v2.0.131` becomes `2.0.131`) to use as an image tag [github/workflows/docker-release.yml:36-38]().
- **`docker/build-push-action`**: This action handles the core logic of building and pushing the Docker image [github/workflows/docker-release.yml:40-50]().
    - `context: ./docker/cli`: Specifies the build context as the `docker/cli` directory [github/workflows/docker-release.yml:43]().
    - `platforms: linux/amd64,linux/arm64`: Builds images for both AMD64 and ARM64 architectures [github/workflows/docker-release.yml:44]().
    - `push: true`: Ensures the built images are pushed to Docker Hub [github/workflows/docker-release.yml:45]().
    - `tags`: Applies `latest` and the extracted version tag (e.g., `memvid/cli:latest`, `memvid/cli:2.0.131`) to the images [github/workflows/docker-release.yml:46-48]().
    - `cache-from` and `cache-to`: Utilizes GitHub Actions cache for Docker layers, speeding up subsequent builds [github/workflows/docker-release.yml:49-50]().

**Sources:** [.github/workflows/docker-release.yml:1-51]()

---

## Troubleshooting Build Issues

### Common Build Failures

| Issue | Symptom | Solution |
|-------|---------|----------|
| **Network timeout** | Failed to fetch Node.js setup script | Check internet connectivity; retry build |
| **npm install failure** | Cannot install `memvid-cli@latest` | Verify package exists on npm registry |
| **Permission errors** | Cannot create user or set permissions | Ensure Docker daemon has proper privileges |
| **Cache issues** | Unexpected behavior in built image | Use `docker build --no-cache` flag |

### Cleaning Build Artifacts

To remove test images and free disk space:

```bash
# Remove test image
docker rmi memvid/cli:test

# Remove dangling images
docker image prune

# Remove build cache
docker builder prune
```

**Sources:** [docker/cli/test.sh:6]()

---

## Integration with Development Workflow

The Docker build and test process integrates with the broader development workflow:

```mermaid
graph TD
    A["Local Development<br/>(e.g., 'make docker-build')"]
    B["'test.sh' Script"]
    C["Manual Testing"]
    D["CI/CD Pipeline<br/>(GitHub Actions)"]
    E["Docker Hub Release"]

    A --> B
    B --> C
    A --> D
    D --> E

    style A fill:#f9f9f9
    style D fill:#f9f9f9
```

Developers can use `make docker-build` from the Makefile to trigger the Docker build. For information about the Makefile targets, see [Build System and Makefile](#7.2). For information about the automated CI/CD Docker release process, see [Docker Release Pipeline](#8.2).

**Sources:** [docker/cli/Dockerfile:1-34](), [docker/cli/test.sh:1-45](), [.github/workflows/docker-release.yml:1-51]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [Cargo.toml](Cargo.toml)
- [Makefile](Makefile)
- [src/symspell_cleanup.rs](src/symspell_cleanup.rs)

</details>



This document provides comprehensive information for developers who want to contribute to, extend, or understand the internals of the Memvid codebase. It covers repository structure, build system, feature flags, development workflow, and testing infrastructure.

For specific setup instructions, see [Development Environment Setup](#7.1). For detailed build commands, see [Build System and Makefile](#7.2). For testing strategies, see [Testing Strategy](#7.3). For contribution guidelines, see [Contributing Guidelines](#7.4).

---

## Repository Structure

The Memvid repository follows a standard Rust workspace layout with additional tooling for Docker, CI/CD, and documentation.

```mermaid
graph TB
    subgraph "Root Directory"
        Cargo["Cargo.toml<br/>Package manifest"]
        Makefile["Makefile<br/>Build automation"]
        Lock["Cargo.lock<br/>Dependency lock"]
        Ignore[".gitignore<br/>Git exclusions"]
    end
    
    subgraph "Source Code - src/"
        LibRS["lib.rs<br/>Entry point"]
        Memvid["memvid.rs<br/>Memvid struct"]
        Vec["vec.rs<br/>Vector search"]
        Lex["lex.rs<br/>Lexical search"]
        Doctor["doctor.rs<br/>Repair system"]
        TOC["toc.rs<br/>Table of contents"]
        WAL["wal.rs<br/>Write-ahead log"]
        Types["types/<br/>Core types"]
    end
    
    subgraph "Tests - tests/"
        SingleFile["single_file.rs<br/>File integrity"]
        CrashRec["crash_recovery.rs<br/>WAL recovery"]
        DoctorRec["doctor_recovery.rs<br/>Repair tests"]
        Lifecycle["lifecycle.rs<br/>Lifecycle tests"]
        Search["search.rs<br/>Search tests"]
    end
    
    subgraph "Examples - examples/"
        TextEmbed["text_embedding.rs<br/>Embedding demo"]
        PDFIngest["pdf_ingestion.rs<br/>PDF example"]
        ClipVisual["clip_visual_search.rs<br/>Visual search"]
        Whisper["test_whisper.rs<br/>Audio transcription"]
    end
    
    subgraph "Benchmarks - benches/"
        VecBench["vec_search_benchmark.rs<br/>HNSW vs brute force"]
        SearchPrec["search_precision_benchmark.rs<br/>Search accuracy"]
    end
    
    subgraph "Infrastructure"
        CI[".github/workflows/ci.yml<br/>GitHub Actions"]
        Docker["docker/cli/<br/>Docker image"]
        Data["data/<br/>SymSpell dictionaries"]
    end
    
    Cargo --> LibRS
    Cargo --> Tests
    Cargo --> Examples
    Cargo --> Benchmarks
    Makefile --> Cargo
```

**Sources:** [Cargo.toml:1-165](), [Makefile:1-237]()

### Key Directories

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `src/` | Core library implementation | `lib.rs`, `memvid.rs`, `vec.rs`, `lex.rs`, `toc.rs`, `wal.rs` |
| `tests/` | Integration tests | `single_file.rs`, `crash_recovery.rs`, `doctor_recovery.rs` |
| `examples/` | Usage examples and demos | `text_embedding.rs`, `pdf_ingestion.rs`, `clip_visual_search.rs` |
| `benches/` | Performance benchmarks | `vec_search_benchmark.rs`, `search_precision_benchmark.rs` |
| `.github/workflows/` | CI/CD automation | `ci.yml`, `docker.yml` |
| `docker/cli/` | Docker build configuration | `Dockerfile`, `test.sh` |
| `data/` | Embedded data files | SymSpell frequency dictionaries |

**Sources:** [Cargo.toml:1-165]()

---

## Feature System and Code Mapping

Memvid uses Cargo feature flags to enable optional functionality. This diagram maps feature flags to their corresponding code modules and dependencies.

```mermaid
graph LR
    subgraph "Feature Flags - Cargo.toml"
        Default["default<br/>[lex, pdf_extract, simd]"]
        Lex["lex<br/>Lexical search"]
        Vec["vec<br/>Vector embeddings"]
        Clip["clip<br/>Visual embeddings"]
        Whisper["whisper<br/>Audio transcription"]
        Encrypt["encryption<br/>Password capsules"]
        Parallel["parallel_segments<br/>High-throughput"]
        SymSpell["symspell_cleanup<br/>PDF text repair"]
        ApiEmbed["api_embed<br/>Cloud APIs"]
    end
    
    subgraph "Core Modules - src/"
        LexMod["lex.rs<br/>TantivyLexIndex"]
        VecMod["vec.rs<br/>VecIndex, HnswVecIndex"]
        ClipMod["clip.rs<br/>ClipEmbedder"]
        WhisperMod["whisper.rs<br/>WhisperTranscriber"]
        EncryptMod["encryption.rs<br/>Mv2eCapsule"]
        ParallelMod["parallel_builder.rs<br/>ParallelBuilder"]
        SymSpellMod["symspell_cleanup.rs<br/>fix_pdf_text_symspell"]
        TextEmbed["text_embed.rs<br/>LocalTextEmbedder"]
        ApiProvider["api_embed.rs<br/>OpenAIProvider"]
    end
    
    subgraph "Dependencies - Cargo.toml"
        Tantivy["tantivy<br/>BM25 search"]
        Hnsw["hnsw<br/>Vector index"]
        Ort["ort<br/>ONNX Runtime"]
        Image["image<br/>Image processing"]
        Candle["candle-core<br/>ML framework"]
        Argon2["argon2<br/>Key derivation"]
        NumCpus["num_cpus<br/>Thread pool"]
        SymSpellDep["symspell<br/>Spell correction"]
        Reqwest["reqwest<br/>HTTP client"]
    end
    
    Default --> Lex
    Default --> LexMod
    
    Lex --> Tantivy
    Lex --> LexMod
    
    Vec --> Hnsw
    Vec --> Ort
    Vec --> VecMod
    Vec --> TextEmbed
    
    Clip --> Vec
    Clip --> Image
    Clip --> ClipMod
    
    Whisper --> Candle
    Whisper --> WhisperMod
    
    Encrypt --> Argon2
    Encrypt --> EncryptMod
    
    Parallel --> NumCpus
    Parallel --> ParallelMod
    
    SymSpell --> SymSpellDep
    SymSpell --> SymSpellMod
    
    ApiEmbed --> Reqwest
    ApiEmbed --> ApiProvider
```

**Sources:** [Cargo.toml:99-135](), [src/symspell_cleanup.rs:1-497]()

### Feature Flag Reference

| Feature | Dependencies | Code Modules | Purpose |
|---------|-------------|--------------|---------|
| `lex` | `tantivy` | `lex.rs`, `lex_embedded.rs` | Lexical search with BM25 ranking |
| `vec` | `ort`, `hnsw`, `ndarray`, `tokenizers` | `vec.rs`, `text_embed.rs` | Vector embeddings and similarity search |
| `clip` | `image`, `vec` deps | `clip.rs` | Visual embeddings for image search |
| `whisper` | `candle-core`, `candle-nn`, `symphonia` | `whisper.rs` | Audio transcription |
| `encryption` | `argon2`, `aes-gcm`, `rand` | `encryption.rs` | `.mv2e` password-based encryption |
| `parallel_segments` | `num_cpus`, `crossbeam-channel` | `parallel_builder.rs` | High-throughput parallel ingestion |
| `symspell_cleanup` | `symspell` | `symspell_cleanup.rs` | PDF text spacing repair |
| `api_embed` | `reqwest` | `api_embed.rs` | OpenAI/cloud embedding APIs |
| `simd` | `wide` | `simd.rs` | SIMD-accelerated vector distances |

**Sources:** [Cargo.toml:99-135]()

---

## Build System Architecture

The Makefile provides a comprehensive set of targets for development, testing, and deployment. It wraps `cargo` commands with additional convenience features.

```mermaid
graph TB
    subgraph "Makefile Targets"
        Help["make help<br/>Show all targets"]
        Install["make install<br/>Setup toolchain"]
        Download["make download-models<br/>Fetch dictionaries"]
        
        Build["make build<br/>Debug build"]
        BuildRelease["make build-release<br/>Optimized build"]
        BuildAll["make build-all-features<br/>All features"]
        
        Test["make test<br/>Run tests"]
        TestInteg["make test-integration<br/>Integration only"]
        TestUnit["make test-unit<br/>Unit only"]
        
        Lint["make lint<br/>fmt + clippy"]
        Fmt["make fmt<br/>Format code"]
        Clippy["make clippy<br/>Lint warnings"]
        
        Doc["make doc<br/>Generate docs"]
        DocOpen["make doc-open<br/>Open in browser"]
        
        Docker["make docker-build<br/>Build image"]
        DockerTest["make docker-test<br/>Test image"]
    end
    
    subgraph "Cargo Commands"
        CargoBuild["cargo build<br/>--features lex,pdf_extract"]
        CargoTest["cargo test<br/>--features lex,pdf_extract"]
        CargoFmt["cargo fmt --all"]
        CargoClippy["cargo clippy<br/>-D warnings"]
        CargoDoc["cargo doc<br/>--no-deps"]
    end
    
    subgraph "External Tools"
        Rustc["rustc 1.85.0<br/>Compiler"]
        Rustfmt["rustfmt<br/>Formatter"]
        ClippyBin["clippy<br/>Linter"]
        Curl["curl<br/>Download models"]
    end
    
    Build --> CargoBuild
    BuildRelease --> CargoBuild
    Test --> CargoTest
    Fmt --> CargoFmt
    Clippy --> CargoClippy
    Doc --> CargoDoc
    
    CargoBuild --> Rustc
    CargoFmt --> Rustfmt
    CargoClippy --> ClippyBin
    
    Download --> Curl
    Install --> Rustc
```

**Sources:** [Makefile:1-237](), [Cargo.toml:1-165]()

### Essential Make Targets

| Target | Command | Description |
|--------|---------|-------------|
| `help` | `make` or `make help` | Display all available targets with descriptions |
| `install` | `make install` | Install Rust 1.85.0 and fetch dependencies |
| `download-models` | `make download-models` | Download SymSpell dictionaries to `data/` |
| `build` | `make build` | Debug build with default features |
| `build-release` | `make build-release` | Optimized release build |
| `test` | `make test` | Run all tests with default features |
| `test-integration` | `make test-integration` | Run integration tests only |
| `lint` | `make lint` | Run `fmt-check` and `clippy` |
| `verify` | `make verify` | Full CI pipeline: check, lint, test |
| `doc-open` | `make doc-open` | Generate and open API docs |

**Sources:** [Makefile:17-237]()

---

## Development Workflow

This diagram shows the typical development cycle from code changes to CI validation.

```mermaid
graph TB
    Start["Code Change"]
    
    subgraph "Local Development"
        Check["make check<br/>cargo check"]
        Format["make fmt<br/>cargo fmt"]
        Build["make build<br/>Debug compile"]
        Test["make test<br/>Unit + integration"]
        Lint["make clippy<br/>Warnings check"]
    end
    
    subgraph "Pre-Commit Validation"
        PreCommit["make pre-commit<br/>fmt-check + clippy + test"]
        Verify["make verify<br/>Full CI simulation"]
    end
    
    subgraph "CI Pipeline - .github/workflows/ci.yml"
        Checkout["actions/checkout@v6"]
        RustSetup["dtolnay/rust-toolchain"]
        Cache["actions/cache@v5<br/>cargo cache"]
        CIBuild["cargo build --verbose"]
        CITest["cargo test --verbose"]
        CIFmt["cargo fmt -- --check"]
        CIClippy["cargo clippy<br/>-D warnings"]
    end
    
    subgraph "Platforms"
        Ubuntu["ubuntu-latest"]
        MacOS["macos-latest"]
        Windows["windows-latest"]
    end
    
    Start --> Check
    Check --> Format
    Format --> Build
    Build --> Test
    Test --> Lint
    Lint --> PreCommit
    PreCommit --> Verify
    
    Verify --> Checkout
    Checkout --> RustSetup
    RustSetup --> Cache
    Cache --> CIBuild
    CIBuild --> CITest
    CITest --> CIFmt
    CIFmt --> CIClippy
    
    CIClippy --> Ubuntu
    CIClippy --> MacOS
    CIClippy --> Windows
```

**Sources:** [Makefile:156-160]()

### Recommended Development Flow

1. **Initial Setup**
   ```bash
   make install              # Install Rust toolchain
   make download-models      # Download SymSpell dictionaries
   ```

2. **Feature Development**
   ```bash
   make check               # Quick syntax check
   make build               # Compile with default features
   make test-unit           # Run unit tests
   ```

3. **Pre-Commit**
   ```bash
   make pre-commit          # Run fmt-check, clippy, and test
   ```

4. **Full Validation**
   ```bash
   make verify              # Simulate full CI pipeline
   make ci                  # verify + build-release
   ```

**Sources:** [Makefile:156-160](), [Makefile:236-237]()

---

## Testing Infrastructure

Memvid has a comprehensive test suite covering unit tests, integration tests, and benchmarks.

```mermaid
graph TB
    subgraph "Test Categories"
        Unit["Unit Tests<br/>src/**/*.rs<br/>#[test] functions"]
        Integration["Integration Tests<br/>tests/*.rs<br/>Full lifecycle"]
        Bench["Benchmarks<br/>benches/*.rs<br/>Performance"]
        Examples["Examples<br/>examples/*.rs<br/>Usage demos"]
    end
    
    subgraph "Integration Tests - tests/"
        SingleFile["single_file.rs<br/>File integrity<br/>No sidecar files"]
        Crash["crash_recovery.rs<br/>WAL recovery<br/>Corruption handling"]
        Doctor["doctor_recovery.rs<br/>Repair system<br/>6-phase recovery"]
        Lifecycle["lifecycle.rs<br/>Create, open, commit"]
        Search["search.rs<br/>Lex, vec, hybrid"]
        Mutation["mutation.rs<br/>Put, update, delete"]
        Encryption["encryption_capsule.rs<br/>.mv2e encryption"]
        Replay["replay_integrity.rs<br/>Time-travel"]
    end
    
    subgraph "Benchmarks - benches/"
        VecBench["vec_search_benchmark.rs<br/>HNSW vs brute force<br/>10k, 50k, 100k"]
        SearchPrec["search_precision_benchmark.rs<br/>BM25 precision<br/>Recall metrics"]
    end
    
    subgraph "Test Execution"
        CargoTest["cargo test<br/>All tests"]
        CargoTestLib["cargo test --lib<br/>Unit only"]
        CargoTestInteg["cargo test --test *<br/>Integration only"]
        CargoBench["cargo bench<br/>Benchmarks"]
    end
    
    Unit --> CargoTestLib
    Integration --> CargoTestInteg
    Bench --> CargoBench
    
    SingleFile --> CargoTestInteg
    Crash --> CargoTestInteg
    Doctor --> CargoTestInteg
    Lifecycle --> CargoTestInteg
    
    VecBench --> CargoBench
    SearchPrec --> CargoBench
```

**Sources:** [Cargo.toml:157-165](), [Makefile:61-92]()

### Test Organization

| Test Type | Location | Command | Purpose |
|-----------|----------|---------|---------|
| Unit | `src/**/*.rs` | `make test-unit` | Module-level tests in `#[cfg(test)]` blocks |
| Integration | `tests/*.rs` | `make test-integration` | End-to-end tests using public API |
| Benchmarks | `benches/*.rs` | `make bench` | Performance measurement with Criterion |
| Examples | `examples/*.rs` | `make run-example-*` | Runnable usage demonstrations |
| Doc tests | Code comments | `make test-doc` | Tests embedded in documentation |

**Sources:** [Makefile:61-92]()

### Key Integration Tests

**`single_file.rs`** - Validates single-file architecture guarantees:
- No sidecar files (`.wal`, `.shm`, `.lock`)
- Self-contained `.mv2` files
- Copy-anywhere portability

**`crash_recovery.rs`** - Tests crash safety:
- WAL recovery on corruption
- Footer repair with backward scan
- Doctor system validation

**`doctor_recovery.rs`** - Tests repair system:
- 6-phase recovery process
- Header healing
- Index rebuilding

**Sources:** [Makefile:87]()

---

## Code Organization and Key Modules

This section maps high-level concepts to specific code files and structures.

```mermaid
graph TB
    subgraph "Public API - memvid.rs"
        Memvid["Memvid struct<br/>Main entry point"]
        Create["Memvid::create()<br/>New .mv2 file"]
        Open["Memvid::open()<br/>Exclusive access"]
        OpenRO["Memvid::open_read_only()<br/>Snapshot access"]
        Put["put_bytes()<br/>Ingest data"]
        Search["search()<br/>Query interface"]
        Commit["commit()<br/>Persist changes"]
        Doctor["Memvid::doctor()<br/>Repair system"]
    end
    
    subgraph "Storage Layer"
        TOC["toc.rs<br/>TableOfContents<br/>Metadata + indexes"]
        WAL["wal.rs<br/>EmbeddedWal<br/>Crash safety"]
        Header["header.rs<br/>Mv2Header<br/>512-byte header"]
        Frames["frames.rs<br/>SmartFrame<br/>Immutable units"]
    end
    
    subgraph "Search Engines"
        LexEngine["lex.rs<br/>TantivyLexIndex<br/>BM25 ranking"]
        VecEngine["vec.rs<br/>VecIndex<br/>HNSW + brute force"]
        ClipEngine["clip.rs<br/>ClipEmbedder<br/>Visual search"]
        TimeEngine["time.rs<br/>TimeIndex<br/>Chronological"]
    end
    
    subgraph "Ingestion Pipeline"
        Readers["readers/<br/>ReaderRegistry<br/>PDF, XLSX, DOCX"]
        Extractors["extract/<br/>Content extraction<br/>Text, tables, images"]
        Chunker["chunking.rs<br/>Smart chunking<br/>Table-aware"]
        Embedders["text_embed.rs<br/>LocalTextEmbedder<br/>BGE, Nomic, GTE"]
    end
    
    subgraph "Advanced Features"
        ParallelBuilder["parallel_builder.rs<br/>ParallelBuilder<br/>High-throughput"]
        SymSpellMod["symspell_cleanup.rs<br/>fix_pdf_text_symspell<br/>PDF repair"]
        Encryption["encryption.rs<br/>Mv2eCapsule<br/>.mv2e format"]
        DoctorSys["doctor.rs<br/>DoctorPlan<br/>6-phase recovery"]
    end
    
    Memvid --> Create
    Memvid --> Open
    Memvid --> Put
    Memvid --> Search
    Memvid --> Commit
    
    Create --> Header
    Create --> TOC
    Create --> WAL
    
    Put --> Readers
    Put --> WAL
    Readers --> Extractors
    Extractors --> Chunker
    Chunker --> Embedders
    
    Commit --> TOC
    Commit --> LexEngine
    Commit --> VecEngine
    Commit --> TimeEngine
    
    Search --> LexEngine
    Search --> VecEngine
    Search --> ClipEngine
    
    Doctor --> DoctorSys
    DoctorSys --> TOC
    DoctorSys --> WAL
```

**Sources:** [Cargo.toml:13](), [src/symspell_cleanup.rs:1-497]()

### Core Type Definitions

**`Memvid`** - Primary API struct, manages `.mv2` file lifecycle.
- File path: `src/memvid/mod.rs`
- Key methods: `create()`, `open()`, `put_bytes()`, `commit()`, `search()`

**`TableOfContents`** - Metadata and index manifest stored in file footer.
- File path: `src/io/toc.rs`
- Contains: Frame descriptors, segment catalog, index manifests

**`EmbeddedWal`** - Write-ahead log for crash safety.
- File path: `src/io/wal.rs`
- Size: 1-64MB dynamic region in `.mv2` file

**`VecIndex`** - Vector search index with HNSW and brute-force variants.
- File path: `src/vec.rs`
- Types: `Uncompressed`, `Compressed`, `Hnsw`
- Threshold: HNSW used for ≥1000 vectors, brute force below

**`TantivyLexIndex`** - Lexical search with BM25 ranking.
- File path: `src/lex.rs`
- Uses: Embedded Tantivy segments in `.mv2` file

**Sources:** [Cargo.toml:1-165]()

---

## Feature Compilation Examples

Building with different feature combinations:

**Default Features** (lex, pdf_extract, simd):
```bash
cargo build
# or
make build
```

**Vector Search Enabled**:
```bash
cargo build --features vec
# or
FEATURES=lex,pdf_extract,vec make build
```

**Full Feature Set**:
```bash
cargo build --all-features
# or
make build-all-features
```

**Minimal Build** (no features):
```bash
cargo build --no-default-features
```

**Specific Feature Combination**:
```bash
cargo build --features "lex,vec,clip,encryption"
```

**Sources:** [Makefile:9](), [Cargo.toml:99-135]()

---

## Dependency Management

Memvid uses `Cargo.lock` for reproducible builds across all environments.

**Key Dependencies:**

| Dependency | Version | Feature | Purpose |
|------------|---------|---------|---------|
| `tantivy` | 0.25.0 | `lex` | Lexical search with BM25 |
| `hnsw` | 0.11.0 | `vec` | Hierarchical graph for ANN |
| `ort` | 2.0.0-rc.10 | `vec` | ONNX Runtime for embeddings |
| `symspell` | 0.4 | `symspell_cleanup` | PDF text repair |
| `pdfium-render` | 0.8.28 | `pdfium` | PDF rendering |
| `candle-core` | 0.9 | `whisper` | ML framework |
| `argon2` | 0.5 | `encryption` | Key derivation |
| `blake3` | 1.5.1 | always | Checksums |
| `zstd` | 0.13.1 | always | Compression |

**Update Dependencies:**
```bash
make update    # cargo update
make outdated  # Check for outdated crates
make audit     # Security audit
```

**Sources:** [Cargo.toml:15-93]()

---

## Platform-Specific Considerations

**Windows:**
- Some integration tests skipped due to Tantivy file locking.
- `--test-threads=1` used in CI to avoid file handle conflicts.
- Extractous disabled (GraalVM incompatibility).

**macOS:**
- `libc` dependency for stderr suppression [Cargo.toml:96-97]().
- Full feature support including Metal GPU acceleration.

**Linux:**
- Primary development platform.
- All features supported including CUDA.

**Cross-Platform:**
- Use `fs-err` for better error messages.
- Use `same-file` for file identity checks.
- Use `atomic-write-file` for safe writes.

**Sources:** [Cargo.toml:96-97]()

---

## CI/CD Pipeline

The GitHub Actions CI pipeline validates code across three platforms:

**Workflow:** `.github/workflows/ci.yml`

**Jobs:**
1. **Test Job** (ubuntu-latest, macos-latest, windows-latest)
   - Checkout code
   - Install Rust toolchain
   - Cache cargo artifacts
   - Build with `cargo build --verbose`
   - Test with `cargo test --verbose`

2. **Lint Job** (ubuntu-latest)
   - Check formatting with `cargo fmt --all -- --check`
   - Lint with `cargo clippy -- -D warnings`

**Caching Strategy:**
- Cache key: `${{ runner.os }}-cargo-${{ hashFiles('**/Cargo.toml') }}`
- Cached paths: `~/.cargo/`, `target/`

**Sources:** [CLAUDE.md:53-67]()

---

## Quick Reference

**Most Common Commands:**

| Task | Command |
|------|---------|
| Quick check | `make check` |
| Build debug | `make build` |
| Run tests | `make test` |
| Pre-commit validation | `make pre-commit` |
| Full CI simulation | `make verify` |
| Format code | `make fmt` |
| Lint code | `make clippy` |
| Generate docs | `make doc-open` |
| Run example | `make run-example-basic` |

**Environment Variables:**

| Variable | Purpose | Default |
|----------|---------|---------|
| `FEATURES` | Cargo features to build | `lex,pdf_extract` |
| `RUST_VERSION` | Rust toolchain version | `1.85.0` |
| `CARGO_TERM_COLOR` | Colored output | `always` |
| `RUST_BACKTRACE` | Stack traces on panic | `1` |

**Sources:** [Makefile:1-237]()

---

This guide provides the foundation for contributing to Memvid. For detailed environment setup, see [Development Environment Setup](#7.1). For comprehensive build options, see [Build System and Makefile](#7.2). For testing best practices, see [Testing Strategy](#7.3). For contribution workflow, see [Contributing Guidelines](#7.4).

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [Cargo.toml](Cargo.toml)
- [install/README.md](install/README.md)
- [install/install.ps1](install/install.ps1)
- [install/install.sh](install/install.sh)

</details>



## Purpose and Scope

This document provides step-by-step instructions for setting up a development environment to build, test, and contribute to the Memvid codebase. It covers Rust toolchain installation, system dependencies, feature flag configuration, and required model downloads. For information about the build system and Makefile targets, see [Build System and Makefile](#7.2). For testing infrastructure, see [Testing Strategy](#7.3).

---

## System Requirements

### Rust Toolchain

Memvid requires **Rust 1.85.0** or later. The minimum version is enforced in [Cargo.toml:5]():

```toml
rust-version = "1.85.0"
```

### Supported Platforms

The CI pipeline tests on three major platforms:

| Platform | Architecture | Status |
|----------|--------------|--------|
| Ubuntu Latest | x86_64, ARM64 | ✅ Primary |
| macOS Latest | x86_64, ARM64 | ✅ Supported |
| Windows Latest | x86_64 | ⚠️ Limited (ARM/WSL2 restrictions) |

**Note:** Some features like `extractous` (GraalVM-based document extraction) do not work on Windows ARM or WSL2 on ARM due to native compilation limitations [Cargo.toml:32-34]().

Sources: [Cargo.toml:1-13](), [install/install.sh:35-89](), [Cargo.toml:32-34]()

---

## Development Environment Architecture

```mermaid
graph TB
    subgraph "Developer Machine"
        RustToolchain["Rust Toolchain<br/>rustc 1.85.0+<br/>cargo"]
        DevTools["Development Tools<br/>rustfmt, clippy"]
        
        subgraph "System Dependencies"
            OpenSSL["OpenSSL<br/>(reqwest/rustls)"]
            BuildTools["Build Tools<br/>cc, pkg-config"]
            PlatformLibs["Platform-Specific<br/>libc (macOS)"]
        end
        
        subgraph "Optional Models"
            SymSpellDict["SymSpell Dictionaries<br/>frequency_dictionary_en_82_765.txt<br/>frequency_bigramdictionary_en_243_342.txt"]
            TextModels["Text Embedding Models<br/>bge-small-en-v1.5.onnx<br/>nomic-embed-text-v1.5.onnx"]
            ClipModels["CLIP Models<br/>mobileclip-s2.onnx<br/>siglip-base.onnx"]
            WhisperModels["Whisper Models<br/>whisper-small-fp32.bin"]
        end
        
        subgraph "Build System"
            Makefile["Makefile<br/>build targets"]
            CargoToml["Cargo.toml<br/>feature flags"]
        end
    end
    
    RustToolchain --> CargoToml
    DevTools --> RustToolchain
    CargoToml --> SystemDependencies
    Makefile --> SymSpellDict
    Makefile --> RustToolchain
    
    CargoToml -.->|"feature=symspell_cleanup"| SymSpellDict
    CargoToml -.->|"feature=vec"| TextModels
    CargoToml -.->|"feature=clip"| ClipModels
    CargoToml -.->|"feature=whisper"| WhisperModels
```

**Diagram: Development Environment Components and Dependencies**

Sources: [Cargo.toml:1-98](), [install/install.sh:138-222](), [install/install.ps1:81-124]()

---

## Installation Steps

### 1. Install Rust Toolchain

#### Using rustup (Recommended)

```bash
# Install rustup
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh

# Install Rust 1.85.0 or later
rustup toolchain install 1.85.0
rustup default 1.85.0
```

#### Verify Installation

```bash
rustc --version  # Should show 1.85.0 or later
cargo --version
```

The Makefile provides a convenience target for installation [Makefile:23-29]():

```bash
make install
```

This runs:
- `rustup toolchain install 1.85.0`
- `rustup default 1.85.0`
- `cargo fetch` to download all dependencies

Sources: [Makefile:23-29](), [Cargo.toml:5]()

---

### 2. Install Development Tools

#### Required Components

```bash
rustup component add rustfmt clippy
```

These components are required for code formatting and linting:

| Component | Purpose | Makefile Target |
|-----------|---------|-----------------|
| `rustfmt` | Code formatting | `make fmt` |
| `clippy` | Linting and static analysis | `make clippy` |

The CI pipeline enforces both [.github/workflows/ci.yml:47-63]():

```yaml
- name: Check formatting
  run: cargo fmt --all -- --check

- name: Clippy
  run: cargo clippy -- -D warnings -A clippy::non_std_lazy_statics
```

Sources: [.github/workflows/ci.yml:47-63](), [Makefile:93-107]()

---

### 3. Install System Dependencies

#### Linux (Ubuntu/Debian)

```bash
# Build essentials
sudo apt-get update
sudo apt-get install -y build-essential pkg-config libssl-dev

# Optional: For extractous feature
sudo apt-get install -y clang
```

The `install.sh` script handles common Linux distributions [install/install.sh:138-222]():

```bash
# Example for Debian family
if [[ "$DISTRO_FAMILY" == "debian" ]]; then
    # ... checks for ca-certificates, curl, libssl3
    sudo apt-get update
    sudo apt-get install -y --no-install-recommends "${DEPS_TO_INSTALL[@]}"
fi
```

#### macOS

```bash
# Install Xcode Command Line Tools
xcode-select --install

# Optional: Use Homebrew for additional tools
brew install pkg-config openssl
```

The `install.sh` script checks for Xcode Command Line Tools and Homebrew [install/install.sh:35-46](), [install/install.sh:96-135]():

```bash
# Check if Homebrew is installed
if ! command_exists brew; then
    print_error "Homebrew is not installed"
    # ... prompts for Homebrew installation
fi

# Check if Xcode CLI Tools are installed
if xcode-select -p &>/dev/null; then
    print_success "Xcode Command Line Tools already installed"
else
    print_error "Xcode Command Line Tools not found"
    # ... prompts for Xcode CLI Tools installation
fi
```

#### Windows

```powershell
# Install Visual Studio Build Tools
# Download from: https://visualstudio.microsoft.com/downloads/

# Or install via winget
winget install Microsoft.VisualStudio.2022.BuildTools
```

The `install.ps1` script uses `winget` to install `git` and `node` [install/install.ps1:81-124]():

```powershell
# Install git
winget install --id Git.Git -e --silent --accept-package-agreements --accept-source-agreements

# Install node (LTS)
winget install --id OpenJS.NodeJS.LTS -e --silent --accept-package-agreements --accept-source-agreements
```

**Platform-Specific Dependencies:**

The codebase includes platform-specific dependencies [Cargo.toml:95-97]():

```toml
[target.'cfg(target_os = "macos")'.dependencies]
libc = "0.2"
```

This is used for stderr suppression on macOS during model inference.

Sources: [Cargo.toml:95-97](), [install/install.sh:35-46](), [install/install.sh:96-135](), [install/install.sh:138-222](), [install/install.ps1:81-124]()

---

## Feature Flags Configuration

### Understanding Feature Flags

Memvid uses Cargo feature flags to enable optional functionality. The default features are minimal to reduce binary size and compilation time [Cargo.toml:100]():

```toml
default = ["lex", "pdf_extract", "simd"]
```

### Feature Flag Dependency Graph

```mermaid
graph TB
    default["default<br/>[lex, pdf_extract, simd]"]
    
    subgraph "Search Features"
        lex["lex<br/>Tantivy BM25"]
        vec["vec<br/>HNSW vector search"]
        clip["clip<br/>Visual search"]
    end
    
    subgraph "Document Processing"
        extractous["extractous<br/>GraalVM extraction"]
        pdf_extract["pdf_extract<br/>Pure Rust PDF"]
        pdf_oxide["pdf_oxide<br/>High-accuracy PDF"]
        pdfium["pdfium<br/>PDF rendering"]
    end
    
    subgraph "ML Features"
        logic_mesh["logic_mesh<br/>Entity graphs"]
        whisper["whisper<br/>Audio transcription"]
        symspell_cleanup["symspell_cleanup<br/>PDF text repair"]
    end
    
    subgraph "Advanced"
        encryption["encryption<br/>AES-GCM capsules"]
        api_embed["api_embed<br/>OpenAI API"]
        temporal_track["temporal_track<br/>Time-travel"]
        parallel_segments["parallel_segments<br/>Multi-threaded build"]
    end
    
    subgraph "Acceleration"
        simd["simd<br/>SIMD distance"]
        metal["metal<br/>Apple GPU"]
        cuda["cuda<br/>NVIDIA GPU"]
        accelerate["accelerate<br/>Apple Accelerate"]
    end
    
    default --> lex
    default --> pdf_extract
    default --> simd
    
    clip --> vec
    clip --> image[image]
    clip --> rayon[rayon]
    clip --> tokenizers[tokenizers]
    
    vec --> ort[ort]
    vec --> hnsw[hnsw]
    vec --> ndarray[ndarray]
    vec --> tokenizers
    
    whisper --> candle_core[candle-core]
    whisper --> candle_nn[candle-nn]
    whisper --> candle_transformers[candle-transformers]
    
    metal --> candle_core
    cuda --> candle_core
    accelerate --> candle_core
```

**Diagram: Feature Flag Dependencies**

Sources: [Cargo.toml:99-134]()

---

### Common Feature Combinations

#### Minimal Build (Default)
```bash
cargo build
# Includes: lex, pdf_extract, simd
```

#### Full Local AI (No API)
```bash
cargo build --features "vec,clip,whisper,symspell_cleanup"
```

#### Production Build with GPU
```bash
cargo build --release --features "vec,clip,whisper,metal,temporal_track,encryption"
```

#### Development with All Features
```bash
make build-all-features
# Equivalent to:
cargo build --release --all-features
```

### Feature Matrix

| Feature | Size Impact | Runtime Deps | Use Case |
|---------|-------------|--------------|----------|
| `lex` | +2MB | Tantivy | Full-text search (BM25) |
| `vec` | +15MB | ONNX Runtime | Semantic search |
| `clip` | +25MB | ONNX, image | Visual search |
| `whisper` | +50MB | Candle | Audio transcription |
| `extractous` | +100MB | GraalVM | Advanced PDF/DOCX |
| `symspell_cleanup` | +2MB | Dictionaries | PDF text repair |
| `encryption` | +500KB | None | AES-GCM encryption |
| `api_embed` | +1MB | None | OpenAI/Anthropic |

Sources: [Cargo.toml:99-134]()

---

## Model and Dictionary Downloads

### SymSpell Dictionaries (PDF Text Cleanup)

Required for `symspell_cleanup` feature [Cargo.toml:128-129]():

```bash
make download-models
```

This downloads two dictionary files [Makefile:30-34]():
- `frequency_dictionary_en_82_765.txt` (82,765 English words)
- `frequency_bigramdictionary_en_243_342.txt` (243,342 word pairs)

**Manual Download:**
```bash
mkdir -p data
curl -L 'https://raw.githubusercontent.com/wolfgarbe/SymSpell/master/SymSpell/frequency_dictionary_en_82_765.txt' \
  -o data/frequency_dictionary_en_82_765.txt
curl -L 'https://raw.githubusercontent.com/wolfgarbe/SymSpell/master/SymSpell/frequency_bigramdictionary_en_243_342.txt' \
  -o data/frequency_bigramdictionary_en_243_342.txt
```

The dictionaries are embedded in the binary at compile time [src/symspell_cleanup.rs:20-24]():

```rust
const FREQUENCY_DICT: &str = include_str!("../data/frequency_dictionary_en_82_765.txt");
const BIGRAM_DICT: &str = include_str!("../data/frequency_bigramdictionary_en_243_342.txt");
```

Sources: [Makefile:30-35](), [src/symspell_cleanup.rs:20-24](), [Cargo.toml:128-129]()

---

### Text Embedding Models

Required for `vec` feature examples [examples/text_embedding.rs:10-20]():

```bash
# BGE-small (384 dimensions, 90MB)
mkdir -p ~/.cache/memvid/text-models
curl -L 'https://huggingface.co/BAAI/bge-small-en-v1.5/resolve/main/onnx/model.onnx' \
  -o ~/.cache/memvid/text-models/bge-small-en-v1.5.onnx
curl -L 'https://huggingface.co/BAAI/bge-small-en-v1.5/resolve/main/tokenizer.json' \
  -o ~/.cache/memvid/text-models/bge-small-en-v1.5_tokenizer.json
```

**Available Models:**

| Model | Dimensions | Size | Quality | Use Case |
|-------|------------|------|---------|----------|
| bge-small-en-v1.5 | 384 | 90MB | Good | Fast, default |
| bge-base-en-v1.5 | 768 | 280MB | Better | Balanced |
| nomic-embed-text-v1.5 | 768 | 540MB | Better | Versatile |
| gte-large | 1024 | 670MB | Best | High quality |

Models are lazy-loaded on first use [src/vec.rs:386-391]():

```rust
let embedder = LocalTextEmbedder::new(config)?;
// Model loads on first embed_text() call
```

Sources: [examples/text_embedding.rs:10-20](), [examples/text_embed_cache_bench.rs:9-15](), [src/types/embedding.rs:78-109]()

---

### Model Cache Location Diagram

```mermaid
graph LR
    subgraph "File System"
        CacheRoot["~/.cache/memvid/"]
        
        subgraph "Text Embeddings"
            TextDir["text-models/"]
            BGESmall["bge-small-en-v1.5.onnx<br/>90MB"]
            BGETokenizer["bge-small-en-v1.5_tokenizer.json<br/>2MB"]
            Nomic["nomic-embed-text-v1.5.onnx<br/>540MB"]
            GTE["gte-large.onnx<br/>670MB"]
        end
        
        subgraph "Visual Embeddings"
            ClipDir["clip-models/"]
            MobileClip["mobileclip-s2.onnx"]
            SigLIP["siglip-base.onnx"]
        end
        
        subgraph "Audio"
            WhisperDir["whisper-models/"]
            WhisperSmall["whisper-small-fp32.bin<br/>244MB"]
            WhisperTiny["whisper-tiny.bin<br/>75MB"]
            WhisperQ["whisper-q8k.bin<br/>19MB"]
        end
    end
    
    CacheRoot --> TextDir
    CacheRoot --> ClipDir
    CacheRoot --> WhisperDir
    
    TextDir --> BGESmall
    TextDir --> BGETokenizer
    TextDir --> Nomic
    TextDir --> GTE
    
    ClipDir --> MobileClip
    ClipDir --> SigLIP
    
    WhisperDir --> WhisperSmall
    WhisperDir --> WhisperTiny
    WhisperDir --> WhisperQ
```

**Diagram: Model Cache Directory Structure**

Sources: [examples/text_embedding.rs:10-20](), [examples/text_embed_cache_bench.rs:9-15]()

---

## Verification and First Build

### Quick Verification

```bash
# Check code without building
make check

# Build debug binary
make build

# Run tests
make test

# Run all verification steps
make verify
```

The `verify` target runs check, lint, and test [Makefile:158]():

```makefile
verify: check lint test
```

### Build Targets

| Target | Command | Purpose |
|--------|---------|---------|
| `make build` | `cargo build --features lex,pdf_extract` | Debug build |
| `make build-release` | `cargo build --release --features ...` | Optimized build |
| `make build-verbose` | `cargo build --verbose --features ...` | Debug output |
| `make build-all-features` | `cargo build --release --all-features` | Full feature set |

Sources: [Makefile:37-60](), [Makefile:158]()

---

### Test Execution

```bash
# Run all tests
make test

# Run with output
make test-verbose

# Run integration tests only
make test-integration

# Run in release mode (faster)
make test-release
```

The test suite includes:
- **Unit tests**: `make test-unit` [Makefile:89-91]()
- **Integration tests**: Lifecycle, search, crash recovery [Makefile:85-87]()
- **Documentation tests**: `make test-doc` [Makefile:73-75]()

**Example Integration Test Execution:**

```bash
cargo test --test lifecycle --test search --test mutation \
  --test crash_recovery --test doctor_recovery \
  --test encryption_capsule --test replay_integrity \
  --test single_file --features lex,pdf_extract
```

Sources: [Makefile:62-92](), [tests/single_file.rs:1-430](), [tests/crash_recovery.rs:1-63]()

---

### CI Pipeline Validation

The CI pipeline validates builds on all platforms [.github/workflows/ci.yml:1-64]():

```yaml
strategy:
  matrix:
    os: [ubuntu-latest, macos-latest, windows-latest]
    rust: [stable]
```

**Local CI Simulation:**
```bash
make ci
# Equivalent to: make verify && make build-release
```

Sources: [.github/workflows/ci.yml:14-45](), [Makefile:160]()

---

## Common Issues and Solutions

### Issue 1: Rust Version Too Old

**Symptom:**
```
error: package `memvid-core` requires rustc 1.85.0 or newer
```

**Solution:**
```bash
rustup update
rustup default 1.85.0
```

### Issue 2: SymSpell Dictionaries Missing

**Symptom:**
```
error: couldn't read data/frequency_dictionary_en_82_765.txt
```

**Solution:**
```bash
make download-models
```

### Issue 3: Model Not Found (vec feature)

**Symptom:**
```
Error: Model file not found: ~/.cache/memvid/text-models/bge-small-en-v1.5.onnx
```

**Solution:**
```bash
mkdir -p ~/.cache/memvid/text-models
curl -L 'https://huggingface.co/...' -o ~/.cache/memvid/text-models/...
```

### Issue 4: Windows ARM/WSL2 Build Failure

**Symptom:**
```
error: extractous feature not supported on Windows ARM
```

**Solution:**
Build without extractous [Cargo.toml:32-34]():
```bash
cargo build --no-default-features --features lex,pdf_extract
```

### Issue 5: Clippy Warnings as Errors

**Symptom:**
```
error: unused variable: `foo`
```

**Solution:**
The CI allows specific warnings [.github/workflows/ci.yml:63]():
```bash
cargo clippy -- -D warnings -A clippy::non_std_lazy_statics
```

Sources: [Cargo.toml:5](), [Makefile:30-35](), [Cargo.toml:32-34](), [.github/workflows/ci.yml:63]()

---

## Development Workflow Summary

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Rust as Rust Toolchain
    participant Make as Makefile
    participant Cargo as Cargo Build
    participant Tests as Test Suite
    
    Dev->>Rust: rustup install 1.85.0
    Dev->>Make: make install
    Make->>Rust: cargo fetch
    
    Dev->>Make: make download-models
    Make->>Dev: SymSpell dictionaries downloaded
    
    Dev->>Make: make verify
    Make->>Cargo: cargo check
    Make->>Cargo: cargo fmt --check
    Make->>Cargo: cargo clippy
    Make->>Tests: cargo test
    Tests->>Dev: ✅ All checks passed
    
    Dev->>Make: make build-release
    Make->>Cargo: cargo build --release
    Cargo->>Dev: ✅ Binary ready
    
    Note over Dev,Tests: Optional: Download models for vec/clip/whisper
    Dev->>Dev: curl models to ~/.cache/memvid/
    
    Dev->>Make: make run-example-basic
    Make->>Cargo: cargo run --example basic_usage
    Cargo->>Dev: ✅ Example runs successfully
```

**Diagram: Complete Development Setup Flow**

Sources: [Makefile:1-237](), [.github/workflows/ci.yml:1-64]()

---

## Next Steps

After setting up your development environment:

1.  **Explore the Build System**: See [Build System and Makefile](#7.2) for advanced build targets and cross-compilation
2.  **Run Tests**: See [Testing Strategy](#7.3) for test infrastructure and writing new tests
3.  **Understand the Architecture**: See [Internal File Structure](#5.1) and [Search Indexes](#5.2) for core concepts
4.  **Contributing**: See [Contributing Guidelines](#7.4) for code style, PR process, and best practices

---

## Quick Reference

### Essential Commands

```bash
# Initial setup
rustup install 1.85.0
make install
make download-models

# Daily development
make check          # Fast syntax check
make test          # Run test suite
make fmt           # Format code
make clippy        # Lint code

# Build variants
make build         # Debug build
make build-release # Optimized build

# Pre-commit
make pre-commit    # fmt-check + clippy + test
```

### Feature Flag Quick Reference

```bash
# Minimal (default)
cargo build

# With vector search
cargo build --features vec

# With visual search
cargo build --features "vec,clip"

# Production ready
cargo build --release --features "vec,clip,encryption,temporal_track"

# Everything
cargo build --all-features
```

Sources: [Makefile:1-237](), [Cargo.toml:99-134]()

---

# Page: Build System and Makefile

# Build System and Makefile

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [Cargo.toml](Cargo.toml)
- [Makefile](Makefile)
- [src/symspell_cleanup.rs](src/symspell_cleanup.rs)

</details>



This document describes the build system and Makefile infrastructure for the Memvid project, including available targets, feature flag compilation, cross-platform builds, and Docker image generation. For development environment setup prerequisites, see [Development Environment Setup](). For testing procedures, see [Testing Strategy]().

---

## Overview

The Memvid build system is centered around a comprehensive Makefile that wraps Cargo commands, providing standardized targets for building, testing, and maintaining the codebase. The system supports conditional feature compilation via Cargo's feature flag mechanism, enabling developers to build minimal or full-featured binaries depending on requirements.

**Sources:** [Makefile:1-237](), [Cargo.toml:1-165]()

---

## Makefile Architecture

```mermaid
graph TB
    subgraph "Core Variables"
        CARGO["CARGO := cargo"]
        RUST_VER["RUST_VERSION := 1.85.0"]
        FEATURES["FEATURES := lex,pdf_extract"]
    end
    
    subgraph "Installation Targets"
        install["install"]
        download["download-models"]
        install --> CARGO
        download --> data["data/ directory"]
    end
    
    subgraph "Build Targets"
        build["build"]
        build-release["build-release"]
        build-verbose["build-verbose"]
        build-all["build-all-features"]
        check["check"]
        
        build --> cargo-build["cargo build"]
        build-release --> cargo-build-release["cargo build --release"]
        build-all --> cargo-all-features["cargo build --all-features"]
    end
    
    subgraph "Test Targets"
        test["test"]
        test-verbose["test-verbose"]
        test-integration["test-integration"]
        test-unit["test-unit"]
        test-doc["test-doc"]
        
        test --> cargo-test["cargo test"]
        test-integration --> integration-tests["--test lifecycle, search, mutation"]
    end
    
    subgraph "Quality Targets"
        fmt["fmt"]
        fmt-check["fmt-check"]
        clippy["clippy"]
        clippy-fix["clippy-fix"]
        
        fmt --> cargo-fmt["cargo fmt"]
        clippy --> cargo-clippy["cargo clippy"]
    end
    
    subgraph "Docker Targets"
        docker-build["docker-build"]
        docker-test["docker-test"]
        docker-push["docker-push"]
        docker-tag["docker-tag"]
        
        docker-build --> dockerfile["docker/cli/Dockerfile"]
    end
    
    subgraph "Advanced Targets"
        ci["ci: verify + build-release"]
        verify["verify: check + lint + test"]
        pre-commit["pre-commit: fmt-check + clippy + test"]
        
        ci --> verify
        verify --> check
        verify --> clippy
        verify --> test
    end
    
    FEATURES --> build
    FEATURES --> test
    RUST_VER --> install
```

The Makefile defines 50+ targets organized into functional groups. Each target uses colored output for better readability and standardized error handling.

**Sources:** [Makefile:1-21](), [Makefile:23-237]()

---

## Core Build Targets

### Basic Build Commands

| Target | Command | Description |
|--------|---------|-------------|
| `make check` | `cargo check --features $(FEATURES)` | Quick syntax check without building |
| `make build` | `cargo build --features $(FEATURES)` | Debug build with default features |
| `make build-release` | `cargo build --release --features $(FEATURES)` | Optimized release build |
| `make build-verbose` | `cargo build --verbose --features $(FEATURES)` | Debug build with verbose output |
| `make build-all-features` | `cargo build --release --all-features` | Build with all features enabled |

The default feature set is `lex,pdf_extract` as defined in [Makefile:9](). This can be overridden:

```bash
# Build with custom features
make build FEATURES="lex,vec,clip"

# Build with all features
make build-all-features
```

**Sources:** [Makefile:37-59]()

---

## Feature Flag System

```mermaid
graph TB
    subgraph "Feature Dependencies"
        default["default = ['lex', 'pdf_extract', 'simd']"]
        
        lex["lex"]
        pdf_extract["pdf_extract"]
        simd["simd"]
        vec["vec"]
        clip["clip"]
        whisper["whisper"]
        encryption["encryption"]
        symspell["symspell_cleanup"]
        api_embed["api_embed"]
        
        default --> lex
        default --> pdf_extract
        default --> simd
        
        lex --> tantivy["dep:tantivy"]
        pdf_extract --> pdf-extract-dep["dep:pdf-extract"]
        simd --> wide["dep:wide"]
        
        vec --> ort["dep:ort"]
        vec --> hnsw["dep:hnsw"]
        vec --> ndarray["dep:ndarray"]
        vec --> tokenizers["dep:tokenizers"]
        
        clip --> vec
        clip --> image["dep:image"]
        clip --> rayon["dep:rayon"]
        
        whisper --> symphonia["dep:symphonia"]
        whisper --> candle-core["dep:candle-core"]
        whisper --> candle-nn["dep:candle-nn"]
        whisper --> candle-transformers["dep:candle-transformers"]
        
        encryption --> argon2["dep:argon2"]
        encryption --> aes-gcm["dep:aes-gcm"]
        encryption --> rand["dep:rand"]
        
        symspell --> symspell-dep["dep:symspell"]
        api_embed --> reqwest["dep:reqwest"]
    end
    
    subgraph "GPU Acceleration (Optional)"
        metal["metal"]
        cuda["cuda"]
        accelerate["accelerate"]
        
        metal --> candle-metal["candle-core/metal"]
        cuda --> candle-cuda["candle-core/cuda"]
        accelerate --> candle-accelerate["candle-core/accelerate"]
    end
```

### Feature Flag Reference

| Feature | Dependencies | Description |
|---------|-------------|-------------|
| `lex` | `tantivy` | Full-text search with BM25 ranking |
| `pdf_extract` | `pdf-extract` | Pure Rust PDF text extraction |
| `vec` | `ort`, `hnsw`, `ndarray`, `tokenizers` | Vector similarity search with HNSW + local text embeddings |
| `clip` | `vec`, `image`, `rayon` | CLIP visual embeddings for image search |
| `whisper` | `symphonia`, `candle-*` | Audio transcription with Whisper models |
| `encryption` | `argon2`, `aes-gcm`, `rand` | Password-based encryption for .mv2e capsules |
| `symspell_cleanup` | `symspell` | PDF text repair fixing broken word spacing |
| `api_embed` | `reqwest` | Cloud API embeddings (OpenAI, etc.) |
| `temporal_track` | - | Natural language date parsing |
| `parallel_segments` | `num_cpus`, `crossbeam-channel` | Multi-threaded ingestion |
| `simd` | `wide` | SIMD acceleration for vector distance calculations |

**Sources:** [Cargo.toml:99-134]()

### Compilation Examples

```bash
# Minimal build (default features only)
cargo build --features "lex,pdf_extract"

# Full-featured build
cargo build --release --features "lex,vec,clip,whisper,temporal_track"

# GPU-accelerated Whisper (macOS)
cargo build --release --features "whisper,metal"

# GPU-accelerated Whisper (Linux/CUDA)
cargo build --release --features "whisper,cuda"
```

**Sources:** [Cargo.toml:121-123]()

---

## Test Targets

```mermaid
graph LR
    subgraph "Test Execution Flow"
        test["make test"]
        test-verbose["make test-verbose"]
        test-release["make test-release"]
        test-all["make test-all-targets"]
        test-integration["make test-integration"]
        test-unit["make test-unit"]
        test-doc["make test-doc"]
        
        test --> cargo-test["cargo test --features $(FEATURES)"]
        test-verbose --> cargo-test-nocapture["cargo test -- --nocapture"]
        test-release --> cargo-test-release["cargo test --release"]
        test-all --> cargo-test-all["cargo test --all-targets"]
        
        test-integration --> lifecycle["cargo test --test lifecycle"]
        test-integration --> search["cargo test --test search"]
        test-integration --> mutation["cargo test --test mutation"]
        test-integration --> crash["cargo test --test crash_recovery"]
        test-integration --> doctor["cargo test --test doctor_recovery"]
        test-integration --> encryption["cargo test --test encryption_capsule"]
        test-integration --> replay["cargo test --test replay_integrity"]
        test-integration --> single["cargo test --test single_file"]
        
        test-unit --> cargo-lib["cargo test --lib"]
        test-doc --> cargo-doc-test["cargo test --doc"]
    end
```

### Test Target Reference

| Target | Command | Purpose |
|--------|---------|---------|
| `make test` | `cargo test --features $(FEATURES)` | Run all tests |
| `make test-verbose` | `cargo test -- --nocapture` | Run tests with stdout output |
| `make test-release` | `cargo test --release` | Run tests in release mode |
| `make test-integration` | `cargo test --test lifecycle ...` | Run integration tests only |
| `make test-unit` | `cargo test --lib` | Run unit tests only |
| `make test-doc` | `cargo test --doc` | Run documentation tests |
| `make test-no-fail-fast` | `cargo test -- --no-fail-fast` | Run all tests even if one fails |

The integration test suite includes critical tests for file format integrity, crash recovery, and encryption:

- `lifecycle` - Basic operations (create, open, put, commit)
- `search` - Lexical, vector, and hybrid search
- `mutation` - Update and delete operations
- `crash_recovery` - WAL replay after simulated crashes
- `doctor_recovery` - File corruption repair with 6-phase recovery
- `encryption_capsule` - .mv2e password-based encryption
- `single_file` - Single-file guarantee (no sidecar files)

**Sources:** [Makefile:62-92]()

---

## Code Quality Targets

The Makefile provides targets for maintaining code quality through formatting and linting:

| Target | Command | Description |
|--------|---------|-------------|
| `make fmt` | `cargo fmt --all` | Format code |
| `make fmt-check` | `cargo fmt --all -- --check` | Check code formatting |
| `make clippy` | `cargo clippy --all-targets -- -D warnings` | Run clippy linter |
| `make clippy-fix` | `cargo clippy --fix --all-targets` | Auto-fix clippy issues |
| `make lint` | `fmt-check` + `clippy` | Run all linting checks |
| `make pre-commit` | `fmt-check` + `clippy` + `test` | Pre-commit validation |

### CI Pipeline

```mermaid
graph LR
    ci["make ci"]
    verify["make verify"]
    
    ci --> verify
    ci --> build-release["make build-release"]
    
    verify --> check["make check"]
    verify --> lint["make lint"]
    verify --> test["make test"]
    
    lint --> fmt-check["make fmt-check"]
    lint --> clippy["make clippy"]
    
    check --> cargo-check["cargo check"]
    clippy --> cargo-clippy["cargo clippy -D warnings"]
    test --> cargo-test["cargo test"]
```

The `make ci` target runs the full CI pipeline: verify code quality, then build optimized binary. This is the same sequence used by GitHub Actions CI.

**Sources:** [Makefile:94-108](), [Makefile:156-160]()

---

## Model Download Target

The `symspell_cleanup` feature requires dictionary files that must be downloaded separately:

```bash
make download-models
```

This target downloads:
- `data/frequency_dictionary_en_82_765.txt` - Unigram dictionary (82,765 English words)
- `data/frequency_bigramdictionary_en_243_342.txt` - Bigram dictionary (243,342 word pairs)

These dictionaries are used by [src/symspell_cleanup.rs:20-24]() for PDF text repair. The files are embedded at compile time via `include_str!` macros.

**Sources:** [Makefile:30-34](), [src/symspell_cleanup.rs:20-24]()

---

## Docker Build System

```mermaid
graph TB
    subgraph "Docker Build Workflow"
        docker-build["make docker-build"]
        docker-test["make docker-test"]
        docker-tag["make docker-tag"]
        docker-push["make docker-push"]
        
        docker-build --> dockerfile["docker/cli/Dockerfile"]
        dockerfile --> base["FROM ubuntu:24.04"]
        base --> nodejs["Install Node.js 24"]
        nodejs --> install-cli["npm install -g memvid-cli"]
        install-cli --> workdir["WORKDIR /data"]
        workdir --> image["memvid/cli:latest"]
        
        docker-test --> test-sh["docker/cli/test.sh"]
        test-sh --> run-container["docker run memvid/cli"]
        run-container --> verify["Verify CLI functionality"]
        
        docker-tag --> version["Extract version from Cargo.toml"]
        version --> tag["docker tag memvid/cli:VERSION"]
        
        docker-push --> registry["docker push memvid/cli"]
    end
    
    subgraph "Usage"
        docker-run["docker run -v $(pwd):/data memvid/cli:latest"]
        docker-run --> cli-commands["memvid create, search, etc."]
    end
```

### Docker Targets

| Target | Command | Description |
|--------|---------|-------------|
| `make docker-build` | `cd docker/cli && docker build -t memvid/cli:latest .` | Build Docker image |
| `make docker-test` | `cd docker/cli && ./test.sh` | Test Docker image |
| `make docker-tag` | Extract version, tag image | Tag image with version from Cargo.toml |
| `make docker-push` | `docker push memvid/cli:latest` | Push image to registry |

Docker image details:
- **Base**: Ubuntu 24.04
- **Runtime**: Node.js 24
- **Package**: `memvid-cli` npm package
- **Working directory**: `/data`
- **Multi-platform**: amd64/arm64

For detailed Docker usage, see [Using the Docker CLI Image]().

**Sources:** [Makefile:162-178]()

---

## Development Utility Targets

The Makefile includes several targets for development workflow:

| Target | Description | Required Tool |
|--------|-------------|---------------|
| `make update` | Update dependencies | - |
| `make audit` | Audit dependencies for security vulnerabilities | `cargo-audit` |
| `make tree` | Show dependency tree | - |
| `make tree-duplicates` | Show duplicate dependencies | - |
| `make outdated` | Check for outdated dependencies | `cargo-outdated` |
| `make bloat` | Analyze binary size bloat | `cargo-bloat` |
| `make coverage` | Generate test coverage report | `cargo-tarpaulin` |
| `make watch` | Watch for changes and run tests | `cargo-watch` |
| `make watch-build` | Watch for changes and rebuild | `cargo-watch` |
| `make package` | Create package for publishing | - |
| `make publish-dry-run` | Dry run of publish | - |

### Usage Examples

```bash
# Check for security vulnerabilities
make audit

# Analyze what's making the binary large
make bloat

# Continuous testing during development
make watch

# Check for outdated dependencies
make outdated
```

**Sources:** [Makefile:180-237]()

---

## Example Targets

The Makefile provides convenient targets for running examples with required feature flags:

```bash
# Basic usage example
make run-example-basic

# PDF ingestion example
make run-example-pdf PDF_PATH=examples/document.pdf

# CLIP visual search example
make run-example-clip PDF_PATH=examples/document.pdf

# Whisper transcription example
make run-example-whisper AUDIO_PATH=examples/audio.mp3
```

These targets automatically enable the necessary features:
- `run-example-clip` includes `clip` feature
- `run-example-whisper` includes `whisper` feature

**Sources:** [Makefile:125-154]()

---

## Version Management

The build system uses a single source of truth for versioning in [Cargo.toml:3]():

```toml
version = "2.0.140"
```

This version is:
- Used by `cargo package` and `cargo publish`
- Extracted by `docker-tag` for Docker image tagging
- Displayed in CLI `--version` output
- Included in generated documentation

The Rust edition is set to `2024` ([Cargo.toml:4]()), requiring Rust 1.85.0+ ([Cargo.toml:5]()).

**Sources:** [Cargo.toml:1-13](), [Makefile:176-178]()

---

## Cross-Platform Considerations

The build system is designed to work across Linux, macOS, and Windows:

### Platform-Specific Dependencies

```toml
[target.'cfg(target_os = "macos")'.dependencies]
libc = "0.2"
```

macOS builds include `libc` for stderr suppression during PDF rendering operations.

### Windows Limitations

Some features have Windows-specific constraints documented in [Cargo.toml:32-33]():

```toml
# extractous uses GraalVM native compilation which doesn't work on Windows ARM or WSL2 on ARM
# Enable with --features extractous for full document extraction (PDF, DOCX, etc.)
```

**Sources:** [Cargo.toml:96-97](), [Cargo.toml:32-33]()

---

## Build Artifacts and Cleaning

### Clean Targets

| Target | Command | Description |
|--------|---------|-------------|
| `make clean` | `cargo clean` | Clean build artifacts |
| `make clean-all` | `cargo clean && rm -rf target/` | Clean everything including target directory |

### Ignored Artifacts

The build system is configured to ignore intermediate and output files via `.gitignore`:

- `target/` - Cargo build output
- `*.mv2*` - Memvid data files and WAL files
- `models/` - Downloaded model files
- `.DS_Store` - macOS metadata
- `*.pdf`, `*.docx`, `*.xlsx` - Test documents (except `!data/*.txt` for SymSpell dictionaries)

**Sources:** [Makefile:117-124]()

---

## Benchmarking

The build system includes benchmark support for performance-critical components:

```bash
make bench
```

This runs benchmarks defined in `benches/`. For example:
- `search_precision_benchmark` - Search accuracy and ranking quality
- `vec_search_benchmark` - HNSW vs brute-force vector search performance

Benchmarks use the `criterion` framework with HTML report generation ([Cargo.toml:139]()).

**Sources:** [Makefile:180-182](), [Cargo.toml:139]()

---

## Documentation Generation

```bash
# Generate documentation
make doc

# Generate and open in browser
make doc-open
```

The `doc` target runs `cargo doc --features $(FEATURES) --no-deps`, generating documentation only for the memvid-core crate without dependencies. Documentation is output to `target/doc/`.

**Sources:** [Makefile:109-115]()

---

## Summary

The Memvid build system provides:

1. **Standardized Makefile** with 50+ targets for common operations
2. **Feature flag system** enabling conditional compilation of capabilities
3. **Comprehensive testing** with unit, integration, and documentation tests
4. **Docker support** for containerized CLI usage
5. **Quality tools** for formatting, linting, and auditing
6. **Cross-platform compatibility** with platform-specific handling

For contributing to the project, the most important targets are:
- `make pre-commit` - Run before committing code
- `make ci` - Verify full CI pipeline locally
- `make watch` - Continuous testing during development

**Sources:** [Makefile:1-237](), [Cargo.toml:1-165]()

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [benches/search_precision_benchmark.rs](benches/search_precision_benchmark.rs)
- [benches/vec_search_benchmark.rs](benches/vec_search_benchmark.rs)
- [examples/generate_performance_report.rs](examples/generate_performance_report.rs)
- [examples/test_implicit_or_bug.rs](examples/test_implicit_or_bug.rs)
- [examples/text_embed_cache_bench.rs](examples/text_embed_cache_bench.rs)
- [examples/text_embedding.rs](examples/text_embedding.rs)
- [src/reader/xlsx_chunker.rs](src/reader/xlsx_chunker.rs)
- [src/reader/xlsx_ooxml.rs](src/reader/xlsx_ooxml.rs)
- [src/reader/xlsx_table_detect.rs](src/reader/xlsx_table_detect.rs)
- [src/types/embedding.rs](src/types/embedding.rs)
- [src/vec.rs](src/vec.rs)
- [tests/crash_recovery.rs](tests/crash_recovery.rs)
- [tests/doctor_recovery.rs](tests/doctor_recovery.rs)
- [tests/lifecycle.rs](tests/lifecycle.rs)
- [tests/search.rs](tests/search.rs)
- [tests/single_file.rs](tests/single_file.rs)
- [tests/test_implicit_and.rs](tests/test_implicit_and.rs)
- [tests/xlsx_structured.rs](tests/xlsx_structured.rs)

</details>



**Purpose and Scope**: This document describes Memvid's comprehensive testing infrastructure, including unit tests, integration tests, benchmarks, and CI/CD workflows. For information about the build system, see [Build System and Makefile](#7.2). For development environment setup, see [Development Environment Setup](#7.1).

---

## Overview

Memvid employs a multi-layered testing strategy to ensure correctness, reliability, and performance across platforms:

| Test Type | Location | Purpose | Framework |
|-----------|----------|---------|-----------|
| **Unit Tests** | `src/**/*.rs` (inline) | Module-level correctness | `cargo test` |
| **Integration Tests** | `tests/*.rs` | End-to-end functionality | `cargo test` |
| **Benchmarks** | `benches/*.rs` | Performance regression detection | Criterion |
| **Examples** | `examples/*.rs` | Usage validation + docs | Manual execution |

### Coverage Areas

```mermaid
graph TB
    subgraph "Core System Tests"
        SingleFile["Single-File Guarantee<br/>tests/single_file.rs"]
        CrashRecovery["Crash Recovery<br/>tests/crash_recovery.rs"]
        DoctorRecovery["Doctor Recovery<br/>tests/doctor_recovery.rs"]
    end
    
    subgraph "Feature Tests"
        XlsxStructured["XLSX Processing<br/>tests/xlsx_structured.rs"]
        LexTests["Lex Search Tests"]
        VecTests["Vector Search Tests"]
    end
    
    subgraph "Performance Tests"
        VecBench["vec_search_benchmark.rs"]
        SearchPrecision["search_precision_benchmark.rs"]
    end
    
    subgraph "Unit Tests"
        TableDetect["xlsx_table_detect.rs::tests"]
        Chunker["xlsx_chunker.rs::tests"]
        OOXML["xlsx_ooxml.rs::tests"]
        EmbedTests["embedding.rs::tests"]
    end
    
    SingleFile --> CI[GitHub Actions CI]
    CrashRecovery --> CI
    DoctorRecovery --> CI
    XlsxStructured --> CI
    VecBench --> Manual[Manual Benchmarking]
    SearchPrecision --> Manual
```

Sources: [Cargo.toml:1-165](), [.github/workflows/ci.yml:1-64]()

---

## Unit Testing

Unit tests are embedded directly in source files using Rust's `#[cfg(test)]` module pattern. These tests validate individual functions and data structures in isolation.

### Test Organization Pattern

```mermaid
graph LR
    SourceFile["Source Module<br/>src/reader/xlsx_ooxml.rs"] --> PublicAPI["Public API<br/>Functions"]
    SourceFile --> PrivateHelpers["Private Helpers<br/>Internal Logic"]
    
    SourceFile --> TestModule["#[cfg(test)]<br/>mod tests"]
    TestModule --> UnitTests["Unit Tests<br/>#[test] functions"]
    
    UnitTests -.validates.-> PublicAPI
    UnitTests -.validates.-> PrivateHelpers
```

### Example: OOXML Metadata Parser Tests

The OOXML parser includes comprehensive unit tests for format classification:

```rust
// src/reader/xlsx_ooxml.rs:531-545
#[test]
fn test_classify_builtin_fmts() {
    assert_eq!(classify_builtin_fmt(0), NumFmtKind::General);
    assert_eq!(classify_builtin_fmt(14), NumFmtKind::Date);
    assert_eq!(classify_builtin_fmt(22), NumFmtKind::DateTime);
    // ... more assertions
}
```

### Unit Test Coverage by Module

| Module | Test Count | Focus Areas |
|--------|------------|-------------|
| `xlsx_table_detect.rs` | 6 tests | Header detection, column type inference, merged cells |
| `xlsx_chunker.rs` | 6 tests | Row formatting, chunk splitting, context prefixes |
| `xlsx_ooxml.rs` | 8+ tests | Format classification, date conversion, currency formatting |
| `embedding.rs` | 4 tests | Provider trait, batch processing, config validation |

Sources: [src/reader/xlsx_table_detect.rs:527-648](), [src/reader/xlsx_chunker.rs:322-512](), [src/reader/xlsx_ooxml.rs:530-649](), [src/types/embedding.rs:199-318]()

---

## Integration Testing

Integration tests in the `tests/` directory validate complete workflows across module boundaries. Each test file focuses on a specific subsystem or guarantee.

### Integration Test Architecture

```mermaid
graph TB
    subgraph "Test File Structure"
        TestFile["tests/doctor_recovery.rs<br/>749 lines"]
        
        TestFile --> WindowsDelay["windows_file_handle_delay()<br/>Platform-specific helper"]
        TestFile --> Test1["doctor_rebuilds_tantivy_index()<br/>100 docs, verify search"]
        TestFile --> Test2["doctor_handles_empty_file()<br/>Edge case validation"]
        TestFile --> Test3["doctor_recovers_corrupted_wal()<br/>WAL corruption simulation"]
        TestFile --> Test4["doctor_repairs_header_pointer()<br/>Footer offset corruption"]
        TestFile --> Test5["doctor_recovers_corrupted_toc()<br/>TOC magic corruption"]
    end
    
    subgraph "Test Execution Flow"
        Test1 --> CreateFile[Memvid::create]
        CreateFile --> AddDocs[put_bytes_with_options]
        AddDocs --> Commit[commit]
        Commit --> VerifySearch[SearchRequest]
        VerifySearch --> DoctorRun[Memvid::doctor]
        DoctorRun --> VerifyRepair[Search after repair]
    end
    
    subgraph "Assertions"
        VerifySearch --> HitCount["assert!(!results.hits.is_empty())"]
        DoctorRun --> Status["assert!(matches!(report.status, Healed | Clean))"]
        VerifyRepair --> PostRepairSearch["assert_eq!(results.hits.len(), 10)"]
    end
```

Sources: [tests/doctor_recovery.rs:1-749]()

### Key Integration Test Suites

#### 1. Single-File Guarantee Tests

Ensures no sidecar files are created during any operation:

```mermaid
graph LR
    TestScenario["Test Scenario"] --> Operations["Operations"]
    
    Operations --> Create["create()"]
    Operations --> Put["put_bytes()"]
    Operations --> Update["update_frame()"]
    Operations --> Delete["delete_frame()"]
    Operations --> Commit["commit()"]
    Operations --> Doctor["doctor()"]
    Operations --> EnableLex["enable_lex()"]
    
    Operations --> Assertion["count_files(dir.path())"]
    Assertion --> Verify["assert_eq!(file_count, 1)"]
```

Tests validate single-file guarantee after:
- Initial creation [tests/single_file.rs:39-56]()
- Multiple put operations [tests/single_file.rs:58-86]()
- Multiple commits [tests/single_file.rs:88-150]()
- Update operations [tests/single_file.rs:152-188]()
- Delete operations [tests/single_file.rs:190-224]()
- Lex index enablement [tests/single_file.rs:227-253]()
- Doctor repair [tests/single_file.rs:256-297]()
- Large file ingestion [tests/single_file.rs:398-429]()

Sources: [tests/single_file.rs:1-430]()

#### 2. Doctor Recovery Tests

Comprehensive validation of file corruption recovery:

| Test Function | Corruption Type | Recovery Method |
|---------------|----------------|-----------------|
| `doctor_rebuilds_tantivy_index()` | Index rebuild request | Phase 4: IndexRebuild |
| `doctor_handles_empty_file()` | Empty file edge case | Graceful handling |
| `doctor_recovers_corrupted_wal()` | WAL region 0xFF bytes | WAL zero & reset |
| `doctor_repairs_header_pointer()` | `footer_offset = u64::MAX` | Backward scan for MV2FOOT! |
| `doctor_recovers_corrupted_toc()` | Footer magic corruption | TOC hint-based recovery |
| `doctor_handles_missing_footer()` | Complete TOC destruction | Unrecoverable (documented) |
| `doctor_dry_run_returns_plan()` | Dry run mode | Plan without modification |
| `doctor_rejects_index_out_of_bounds()` | File truncation | Detection via bounds check |
| `doctor_vacuum_before_index_rebuild()` | Phase ordering | Vacuum → IndexRebuild |
| `doctor_preserves_footer_offset()` | Footer offset invariant | Bounds validation |

Sources: [tests/doctor_recovery.rs:24-748]()

#### 3. XLSX Structured Extraction Tests

Real-world workbook processing validation using a 1.7 MB real-estate pro forma (`arden.xlsx`):

```mermaid
graph TB
    ArdenXLSX["arden.xlsx<br/>19 sheets, 1.7 MB"]
    
    ArdenXLSX --> Extract["XlsxReader::extract_structured()"]
    
    Extract --> Test1["structured_extraction_completes_under_5s<br/>Performance validation"]
    Extract --> Test2["detects_multiple_tables_across_sheets<br/>≥5 tables, ≥3 sheets"]
    Extract --> Test3["chunks_have_header_context<br/>80% chunks with [Sheet:] prefix"]
    Extract --> Test4["chunks_respect_row_boundaries<br/>No mid-row splits"]
    Extract --> Test5["chunk_sizes_near_target<br/>avg < 2000 chars"]
    
    Extract --> Test6["merged_regions_detected<br/>OOXML metadata"]
    Extract --> Test7["number_formats_parsed<br/>Currency, dates, percentages"]
    
    Extract --> EndToEnd["End-to-End Tests"]
    EndToEnd --> Ingest["ingest_and_search_units<br/>Search '248 units'"]
    EndToEnd --> Financial["ingest_and_search_financial_terms<br/>≥3/5 queries match"]
    EndToEnd --> Context["search_hits_contain_header_context<br/>Verify structured output"]
    EndToEnd --> Timing["full_pipeline_timing<br/><40s release, <180s debug"]
```

Sources: [tests/xlsx_structured.rs:1-530]()

#### 4. Crash Recovery Tests

Validates recovery from interrupted commit operations:

```rust
// tests/crash_recovery.rs:8-62
#[test]
fn doctor_recovers_from_corrupted_commit_footer_single_commit() {
    // 1. Create + commit
    // 2. Corrupt final 16 bytes (simulates crash during sync)
    // 3. Verify open_read_only fails (strict snapshot reads)
    // 4. Verify open() succeeds (exclusive opens recover)
    // 5. Doctor rewrites clean TOC+footer
    // 6. Verify open_read_only succeeds
}
```

Sources: [tests/crash_recovery.rs:1-63]()

---

## Benchmark Infrastructure

Memvid uses the Criterion framework for performance regression detection. Benchmarks are defined in `benches/` and configured in `Cargo.toml`.

### Benchmark Configuration

```toml
# Cargo.toml:157-164
[[bench]]
name = "search_precision_benchmark"
harness = false

[[bench]]
name = "vec_search_benchmark"
harness = false
required-features = ["hnsw_bench"]
```

### Vector Search Benchmarks

Compares HNSW vs. brute-force search performance at different scales:

```mermaid
graph TB
    subgraph "Benchmark Setup"
        GenVectors["generate_vectors(count, dim)<br/>Random f32 vectors"]
        
        GenVectors --> BuildHNSW["VecIndexBuilder<br/>triggers HNSW for count ≥ 1000"]
        GenVectors --> BuildBrute["VecIndex::Uncompressed<br/>Manual construction"]
    end
    
    subgraph "Benchmark Scenarios"
        Bench10k["bench_search_10k<br/>10,000 vectors, 128d"]
        Bench50k["bench_search_50k<br/>50,000 vectors, 128d"]
        Bench100k["bench_search_100k<br/>100,000 vectors, 128d"]
    end
    
    subgraph "Measurements"
        Bench10k --> HNSWTime["HNSW search time"]
        Bench10k --> BruteTime["Brute-force search time"]
        
        HNSWTime --> Report["Criterion Report<br/>HTML + console"]
        BruteTime --> Report
    end
```

**Run command**:
```bash
cargo bench --bench vec_search_benchmark --features hnsw_bench
```

Sources: [benches/vec_search_benchmark.rs:1-146](), [Cargo.toml:157-164]()

### Example-Based Benchmarks

Some benchmarks are implemented as examples for easier execution:

| Example | Purpose | Feature Requirements |
|---------|---------|---------------------|
| `text_embed_cache_bench` | Embedding cache performance | `vec` |
| `text_embedding` | Embedding generation + similarity | `vec` |
| `generate_performance_report` | Search precision and latency | `lex` |

```bash
# Run cache benchmark (release mode for accurate timing)
cargo run --example text_embed_cache_bench --features vec --release
```

Sources: [examples/text_embed_cache_bench.rs:1-140](), [examples/text_embedding.rs:1-179](), [examples/generate_performance_report.rs:1-163]()

---

## CI/CD Pipeline

The GitHub Actions workflow runs tests on every push and pull request, ensuring cross-platform compatibility.

### CI Workflow Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        Push["push to main"]
        PR["pull_request to main"]
    end
    
    Push --> Jobs
    PR --> Jobs
    
    subgraph "Jobs"
        Test["test job<br/>Matrix strategy"]
        Lint["lint job<br/>Ubuntu only"]
    end
    
    subgraph "Test Matrix"
        Test --> Ubuntu["ubuntu-latest<br/>Rust stable"]
        Test --> MacOS["macos-latest<br/>Rust stable"]
        Test --> Windows["windows-latest<br/>Rust stable"]
    end
    
    subgraph "Test Steps"
        Ubuntu --> Checkout["actions/checkout@v6"]
        Checkout --> InstallRust["Install Rust stable"]
        InstallRust --> Cache["Cache cargo registry"]
        Cache --> Build["cargo build --verbose"]
        Build --> RunTests["cargo test --verbose"]
    end
    
    subgraph "Lint Steps"
        Lint --> CheckFormat["cargo fmt --all -- --check"]
        Lint --> Clippy["cargo clippy -- -D warnings"]
    end
    
    subgraph "Platform-Specific"
        Windows --> SingleThreaded["--test-threads=1<br/>Windows-specific flag"]
    end
```

### CI Configuration

```yaml
# .github/workflows/ci.yml:13-45
jobs:
  test:
    name: Test
    runs-on: ${{ matrix.os }}
    strategy:
      matrix:
        os: [ubuntu-latest, macos-latest, windows-latest]
        rust: [stable]
    steps:
      - name: Run tests
        run: cargo test --verbose ${{ runner.os == 'Windows' && '-- --test-threads=1' || '' }}
```

**Windows Note**: Tests run with `--test-threads=1` on Windows due to Tantivy file locking behavior that can cause spurious failures under parallel test execution.

Sources: [.github/workflows/ci.yml:1-64]()

---

## Platform-Specific Testing

Several tests require platform-specific handling due to differences in file locking and handle management.

### Windows File Handle Management

```mermaid
graph LR
    TantivyWrite["Tantivy Index Write"] --> FileHandle["Open File Handle"]
    FileHandle --> WindowsLock["Windows holds handle longer"]
    
    WindowsLock --> TempDirCleanup["TempDir cleanup"]
    TempDirCleanup --> AccessDenied["Error: Access denied (os error 5)"]
    
    Solution["windows_file_handle_delay()"] --> Sleep["thread::sleep(100ms)"]
    Sleep --> SafeCleanup["Successful cleanup"]
```

**Implementation**:

```rust
// tests/doctor_recovery.rs:12-22
#[cfg(target_os = "windows")]
fn windows_file_handle_delay() {
    std::thread::sleep(std::time::Duration::from_millis(100));
}

#[cfg(not(target_os = "windows"))]
fn windows_file_handle_delay() {
    // No-op on Unix systems
}
```

### Conditional Test Execution

Tests that simulate file corruption are skipped on Windows:

```rust
#[test]
#[cfg_attr(windows, ignore)]
fn doctor_recovers_corrupted_wal() {
    // Test body...
}
```

**Reason**: Windows file locking prevents proper corruption simulation while the file is in use.

Sources: [tests/doctor_recovery.rs:12-22](), [tests/doctor_recovery.rs:419](), [tests/single_file.rs:8-18]()

---

## Test Utilities and Helpers

### Temporary File Management

All integration tests use `tempfile::TempDir` for automatic cleanup:

```rust
let dir = TempDir::new().unwrap();
let path = dir.path().join("test.mv2");
// File automatically deleted when `dir` drops
```

Sources: [Cargo.toml:138]()

### Test Data Generation

#### Random Vector Generation

```rust
// benches/vec_search_benchmark.rs:5-15
fn generate_vectors(count: usize, dim: usize) -> Vec<Vec<f32>> {
    let mut vectors = Vec::with_capacity(count);
    for _ in 0..count {
        let mut vec = Vec::with_capacity(dim);
        for _ in 0..dim {
            vec.push(fastrand::f32());
        }
        vectors.push(vec);
    }
    vectors
}
```

#### Test Grid Construction

```rust
// src/reader/xlsx_table_detect.rs:531-541
fn make_grid(data: Vec<Vec<CellValue>>, sheet_name: &str) -> SheetGrid {
    let num_rows = data.len() as u32;
    let num_cols = data.iter().map(|r| r.len()).max().unwrap_or(0) as u32;
    SheetGrid {
        sheet_name: sheet_name.to_string(),
        rows: data,
        num_fmt_kinds: Vec::new(),
        num_rows,
        num_cols,
    }
}
```

Sources: [benches/vec_search_benchmark.rs:5-15](), [src/reader/xlsx_table_detect.rs:531-541]()

### Assertion Patterns

#### Search Result Validation

```rust
// tests/doctor_recovery.rs:78-82
assert!(
    !results.hits.is_empty(),
    "Search should return results before doctor"
);
assert!(results.total_hits >= 10, "Should have at least 10 hits");
```

#### Doctor Status Validation

```rust
// tests/doctor_recovery.rs:459-462
assert!(matches!(
    report.status,
    DoctorStatus::Healed | DoctorStatus::Clean
));
```

Sources: [tests/doctor_recovery.rs:78-82](), [tests/doctor_recovery.rs:459-462]()

---

## Test Execution Commands

### Run All Tests

```bash
# Default features
cargo test

# All features
cargo test --all-features

# Specific feature combinations
cargo test --features "lex vec"
```

### Run Specific Test Suites

```bash
# Integration tests only
cargo test --test doctor_recovery
cargo test --test single_file
cargo test --test xlsx_structured

# Unit tests in a specific module
cargo test --lib xlsx_table_detect

# Single test function
cargo test --test doctor_recovery doctor_rebuilds_tantivy_index
```

### Run Benchmarks

```bash
# All benchmarks
cargo bench

# Specific benchmark
cargo bench --bench vec_search_benchmark --features hnsw_bench

# Save baseline for comparison
cargo bench -- --save-baseline main
```

### Platform-Specific Execution

```bash
# Windows (single-threaded to avoid file locking issues)
cargo test -- --test-threads=1

# Unix (parallel execution)
cargo test
```

Sources: [Cargo.toml:1-165](), [.github/workflows/ci.yml:44-45]()

---

## Test Coverage Summary

### By Subsystem

| Subsystem | Unit Tests | Integration Tests | Benchmarks |
|-----------|------------|-------------------|------------|
| **Core (.mv2 format)** | Embedded in modules | `single_file`, `crash_recovery` | - |
| **Doctor/Repair** | - | `doctor_recovery` (10 tests) | - |
| **XLSX Processing** | `xlsx_*::tests` (20+ tests) | `xlsx_structured` (11 tests) | - |
| **Vector Search** | `vec.rs::tests` | - | `vec_search_benchmark` |
| **Text Embeddings** | `embedding.rs::tests` | - | `text_embed_cache_bench` |
| **Search Precision** | - | - | `search_precision_benchmark` |

### Test Reliability Metrics

- **CI Pass Rate**: Tracked per-platform via GitHub Actions
- **Windows-Specific**: 100ms delay required between Tantivy operations
- **Skipped Tests**: Corruption simulation tests skipped on Windows (file locking)
- **Conditional Features**: Tests require appropriate feature flags (`lex`, `vec`, `hnsw_bench`)

Sources: [Cargo.toml:136-165](), [tests/doctor_recovery.rs:1-749](), [tests/single_file.rs:1-430](), [tests/xlsx_structured.rs:1-530]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/i18n/CONTRIBUTING_TRANSLATIONS.md](docs/i18n/CONTRIBUTING_TRANSLATIONS.md)
- [docs/i18n/README.md](docs/i18n/README.md)
- [examples/clip_visual_search.rs](examples/clip_visual_search.rs)

</details>



This page documents code style, pull request process, testing requirements, and contribution best practices for the Memvid project. These guidelines ensure consistency, maintainability, and quality across the codebase.

For information about setting up your development environment, see [Development Environment Setup](#7.1). For details about the build system and compilation, see [Build System and Makefile](#7.2). For testing infrastructure and strategies, see [Testing Strategy](#7.3).

---

## Overview

Memvid follows standard Rust community conventions with additional project-specific requirements. All contributions must pass formatting checks, linting, and tests before merge. The CI pipeline enforces these requirements automatically.

**Key Requirements:**
- Rust 1.85.0+ toolchain
- Code formatted with `cargo fmt`
- Zero Clippy warnings (except explicitly allowed exceptions)
- All tests passing on Ubuntu, macOS, and Windows
- Documentation for public APIs

Sources: [CONTRIBUTING.md:9-10](), [CONTRIBUTING.md:48-49](), [CONTRIBUTING.md:79]()

---

## Contribution Workflow

```mermaid
graph TB
    Start["Fork Repository"]
    Clone["Clone Fork Locally"]
    Branch["Create Feature Branch"]
    Code["Make Changes"]
    Format["Run cargo fmt"]
    Lint["Run cargo clippy"]
    Test["Run cargo test"]
    Commit["Commit Changes"]
    Push["Push to Fork"]
    PR["Open Pull Request"]
    CI["CI Pipeline Runs"]
    Review["Code Review"]
    Merge["Merge to main"]
    
    Start --> Clone
    Clone --> Branch
    Branch --> Code
    Code --> Format
    Format --> Lint
    Lint --> Test
    Test --> Commit
    Commit --> Code
    Commit --> Push
    Push --> PR
    PR --> CI
    CI --> Review
    Review --> Code
    Review --> Merge
    
    style CI fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Review fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Standard Contribution Flow:**

1. **Fork** the repository on GitHub [CONTRIBUTING.md:14]()
2. **Clone** your fork and create a feature branch [CONTRIBUTING.md:16-20](), [CONTRIBUTING.md:36-40]()
3. **Develop** your changes locally [CONTRIBUTING.md:43]()
4. **Format** code with `cargo fmt` [CONTRIBUTING.md:48]()
5. **Lint** with `cargo clippy` [CONTRIBUTING.md:47]()
6. **Test** with `cargo test` [CONTRIBUTING.md:46]()
7. **Commit** with descriptive messages [CONTRIBUTING.md:51-57]()
8. **Push** to your fork and open a PR [CONTRIBUTING.md:61-71]()
9. **CI validation** runs automatically
10. **Code review** and iteration
11. **Merge** after approval

Sources: [CONTRIBUTING.md:14-71]()

---

## Code Style Requirements

### Formatting

All Rust code must be formatted with `rustfmt` using default settings.

**Check formatting:**
```bash
cargo fmt --all -- --check
```

**Auto-format:**
```bash
cargo fmt
```

The CI pipeline automatically rejects PRs with formatting violations.

Sources: [CONTRIBUTING.md:78]()

### Linting

Code must pass Clippy with `-D warnings` (all warnings promoted to errors), except for the explicitly allowed exception:

```bash
cargo clippy --workspace --all-targets -- -D warnings
```

**Allowed Exceptions:**
| Exception | Reason |
|-----------|--------|
| `cast_precision_loss` | Allowed for ML math in `src/lib.rs` [CONTRIBUTING.md:90]() |

**Common Clippy Categories:**
- Correctness (bugs, logic errors)
- Performance (inefficient patterns)
- Style (idiomatic Rust)
- Complexity (overly complex code)
- Pedantic (extra strict checks)

**Run linting:**
```bash
cargo clippy
```

Sources: [CONTRIBUTING.md:79](), [CONTRIBUTING.md:87-91]()

### Code Organization

```mermaid
graph TB
    subgraph "Module Structure"
        Lib["src/lib.rs<br/>Public API exports"]
        MemvidCore["src/memvid/<br/>Main Memvid struct and operations"]
        IO["src/io/<br/>File I/O layer"]
        Types["src/types/<br/>Type definitions"]
        
        Lib --> MemvidCore
        MemvidCore --> IO
        MemvidCore --> Types
    end
    
    subgraph "Feature Modules"
        Lex["src/lex.rs<br/>Full-text search (Tantivy)"]
        Vec["src/vec.rs<br/>Vector search (HNSW)"]
        Clip["src/clip.rs<br/>CLIP embeddings"]
        Whisper["src/whisper.rs<br/>Audio transcription"]
        
        MemvidCore --> Lex
        MemvidCore --> Vec
        MemvidCore --> Clip
        MemvidCore --> Whisper
    end
    
    subgraph "Tests & Examples"
        Unit["Unit tests<br/>#[cfg(test)] module"]
        Integration["tests/<br/>Integration tests"]
        Examples["examples/<br/>Usage examples"]
        
        MemvidCore -.->|tests| Unit
        MemvidCore -.->|tests| Integration
        Lib -.->|demos| Examples
    end
```

**Module Guidelines:**
- Keep public API surface in `src/lib.rs` [CLAUDE.md:15]()
- Private implementation in feature-gated modules
- Tests co-located with implementation or in `tests/` [CONTRIBUTING.md:101-102]()
- Examples in `examples/` directory [CONTRIBUTING.md:115]()

Sources: [CLAUDE.md:13-30](), [CONTRIBUTING.md:101-102](), [CONTRIBUTING.md:115]()

---

## Testing Requirements

### Test Coverage Levels

| Test Type | Location | Purpose | Required |
|-----------|----------|---------|----------|
| **Unit Tests** | `#[cfg(test)]` in source files | Test individual functions/modules | Yes |
| **Integration Tests** | `tests/*.rs` | Test end-to-end workflows | Yes |
| **Documentation Tests** | Doc comments with ```` ```rust ```` | Verify examples compile | Yes |
| **Examples** | `examples/*.rs` | Demonstrate usage patterns | Recommended |

**Minimum Coverage:**
- All public APIs must have unit tests [CONTRIBUTING.md:100]()
- Critical paths (create, put, search, commit) need integration tests
- Breaking changes require test coverage

Sources: [CONTRIBUTING.md:100-103]()

### Running Tests

```mermaid
graph LR
    subgraph "Test Execution Pipeline"
        All["cargo test"]
        Unit["Unit Tests<br/>cargo test --lib"]
        Integration["Integration Tests<br/>cargo test --test *"]
        Doc["Doc Tests<br/>cargo test --doc"]
        Examples["Examples<br/>cargo run --example *"]
    end
    
    All --> Unit
    All --> Integration
    All --> Doc
    All -.->|optional| Examples
    
    style All fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Quick Commands:**
```bash
# All tests (recommended before PR)
cargo test

# With output (for debugging)
cargo test -- --nocapture

# Specific test
cargo test test_name

# Integration tests only
cargo test --test lifecycle

# Unit tests only
cargo test --lib

# Release mode (slower but optimized)
cargo test --release
```

Sources: [CONTRIBUTING.md:29-30](), [CLAUDE.md:60-62]()

### Writing Tests

**Unit Test Pattern:**
```rust
#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_function_behavior() {
        // Arrange
        let input = "test data";
        
        // Act
        let result = my_function(input);
        
        // Assert
        assert_eq!(result, expected);
    }
}
```

**Integration Test Pattern:**
```rust
use memvid_core::{Memvid, PutOptions, SearchRequest};

#[test]
fn end_to_end_workflow() {
    let dir = tempfile::tempdir().expect("tmp");
    let path = dir.path().join("test.mv2");
    
    // Create and populate
    let mut mem = Memvid::create(&path).expect("create");
    mem.put_bytes(b"data").expect("put");
    mem.commit().expect("commit");
    
    // Verify
    let response = mem.search(SearchRequest {
        query: "data".into(),
        ..Default::default()
    }).expect("search");
    
    assert_eq!(response.hits.len(), 1);
}
```

Sources: [CONTRIBUTING.md:101-102](), [examples/clip_visual_search.rs:35-36]()

### Platform-Specific Tests

Some tests are disabled on specific platforms due to OS limitations.

The CI test matrix ensures coverage across different operating systems.

Sources: [CONTRIBUTING.md:14-45]()

---

## Pull Request Process

### PR Template

**Title Format:**
```
[Category] Brief description

Examples:
feat: add support for XYZ
fix: resolve issue with ABC
docs: update README examples
```

**Description Structure:**
```markdown
## Problem
What issue does this PR address?

## Solution
How does this PR solve it?

## Changes
- Specific change 1
- Specific change 2

## Testing
How was this tested?

## Breaking Changes
Any breaking changes? (None if N/A)
```

Sources: [CONTRIBUTING.md:51-57](), [CONTRIBUTING.md:69]()

### CI Validation Pipeline

```mermaid
graph TB
    subgraph "GitHub Actions CI"
        Trigger["PR Created/Updated"]
        Checkout["Checkout Code"]
        
        subgraph "Test Matrix"
            Ubuntu["Ubuntu Latest<br/>Rust Stable"]
            MacOS["macOS Latest<br/>Rust Stable"]
            Windows["Windows Latest<br/>Rust Stable"]
        end
        
        subgraph "Validation Steps"
            Build["cargo build"]
            Test["cargo test"]
            Format["cargo fmt --check"]
            Clippy["cargo clippy"]
        end
        
        Pass["✅ All Checks Pass"]
        Fail["❌ Fix Required"]
        Review["Ready for Review"]
    end
    
    Trigger --> Checkout
    Checkout --> Ubuntu
    Checkout --> MacOS
    Checkout --> Windows
    
    Ubuntu --> Build
    MacOS --> Build
    Windows --> Build
    
    Build --> Test
    Test --> Format
    Format --> Clippy
    
    Clippy --> Pass
    Clippy --> Fail
    Pass --> Review
    Fail -.->|fix & push| Trigger
```

**CI Requirements:**
- All platforms must pass
- Formatting must be correct
- Clippy must have zero warnings [CONTRIBUTING.md:87]()
- All tests must pass [CONTRIBUTING.md:46]()
- Build cache used for efficiency

Sources: [CONTRIBUTING.md:46-48](), [CONTRIBUTING.md:87]()

### Review Process

**Checklist for Contributors:**
- [ ] Code follows Rust style guidelines [CONTRIBUTING.md:76-82]()
- [ ] All tests pass locally [CONTRIBUTING.md:46]()
- [ ] New tests added for new functionality [CONTRIBUTING.md:45]()
- [ ] Documentation updated (if applicable) [CONTRIBUTING.md:92-96]()
- [ ] Breaking changes clearly documented
- [ ] Commit messages are descriptive [CONTRIBUTING.md:51-57]()
- [ ] Add examples for new features
- [ ] Consider backward compatibility

**Checklist for Reviewers:**
- [ ] Code quality and clarity
- [ ] Test coverage adequate
- [ ] No unnecessary complexity
- [ ] Documentation accurate
- [ ] Performance implications considered
- [ ] Security implications reviewed

Sources: [CONTRIBUTING.md:45-46](), [CONTRIBUTING.md:51-57](), [CONTRIBUTING.md:76-82](), [CONTRIBUTING.md:92-96]()

---

## Documentation Standards

### Public API Documentation

All public functions, types, and modules must have documentation:

```rust
/// Fix broken word spacing in PDF-extracted text using SymSpell.
///
/// Uses a hybrid approach:
/// 1. Pre-join obvious PDF fragments (single chars, 2-3 letter non-words)
/// 2. Use SymSpell lookup_compound for remaining issues
///
/// # Arguments
/// * `text` - The text to clean up
/// * `max_edit_distance` - Maximum edit distance for corrections (default: 2)
///
/// # Returns
/// The cleaned text with proper word spacing
///
/// # Example
/// ```
/// use memvid_core::symspell_cleanup::fix_pdf_text;
///
/// let dirty = "emp lo yee";
/// let clean = fix_pdf_text(dirty);
/// assert!(clean.contains("employee"));
/// ```
#[must_use]
pub fn fix_pdf_text_symspell(text: &str, max_edit_distance: i64) -> String {
    // implementation
}
```

**Required Sections:**
- Brief one-line summary
- Detailed explanation (if complex)
- `# Arguments` - parameter descriptions
- `# Returns` - return value description
- `# Errors` - error conditions (if applicable)
- `# Example` - usage example with ```` ```rust ````
- `# Panics` - panic conditions (if applicable)

Sources: [CONTRIBUTING.md:92-96]()

### Example Documentation

Examples should be self-contained and runnable:

```rust
//! CLIP Visual Search Example
//!
//! Demonstrates using CLIP embeddings to search PDF pages and images
//! using natural language queries.
//!
//! Run with:
//! ```bash
//! cargo run --example clip_visual_search --features clip,pdfium -- /path/to/pdf
//! ```
//!
//! Prerequisites:
//! 1. Download the MobileCLIP-S2 ONNX models:
//!    ```bash
//!    mkdir -p ~/.local/share/memvid/models
//!    curl -L 'https://huggingface.co/Xenova/mobileclip_s2/resolve/main/onnx/vision_model_int8.onnx' \
//!         -o ~/.local/share/memvid/models/mobileclip-s2_vision.onnx
//!    curl -L 'https://huggingface.co/Xenova/mobileclip_s2/resolve/main/onnx/text_model_int8.onnx' \
//!         -o ~/.local/share/memvid/models/mobileclip-s2_text.onnx
//!    ```
//!
//! 2. For PDF page rendering, install pdfium:
//!    - macOS: `brew install nicbarker/pdfium/pdfium-mac-arm64` or `pdfium-mac-x64`
//!    - Linux: Download from https://github.com/nicbarker/pdfium-builds/releases
```

Sources: [examples/clip_visual_search.rs:1-24]()

---

## Common Development Tasks

### Makefile Commands

The project provides a comprehensive Makefile for common tasks.

**Pre-Commit Workflow:**
```bash
# Recommended before committing
cargo fmt --all -- --check
cargo clippy
cargo test
```

Sources: [CONTRIBUTING.md:46-48]()

### Feature-Specific Builds

Memvid uses feature flags for optional functionality. Build with specific features:

```bash
# Lexical search only
cargo build --features lex

# Vector search with embeddings
cargo build --features vec

# Full feature set
cargo build --all-features

# Common combination
cargo build --features "lex,vec"
```

**Available Features:**
| Feature | Purpose |
|---------|---------|
| `lex` | Full-text search (default) |
| `vec` | Vector similarity search |
| `clip` | CLIP image embeddings |
| `whisper` | Audio transcription |
| `encryption` | AES-256-GCM encryption |

Sources: [CLAUDE.md:97-105](), [CONTRIBUTING.md:122-129]()

### Running Examples

Examples demonstrate usage patterns and can be run with specific features:

```bash
# Basic usage (create, put, search)
cargo run --example basic_usage

# Visual search (requires clip feature)
cargo run --example clip_visual_search --features clip -- /path/to/pdf

# Text embeddings (requires vec feature)
cargo run --example text_embedding --features vec
```

Sources: [CLAUDE.md:68-70](), [examples/clip_visual_search.rs:8-9]()

---

## Code Review Guidelines

### For Contributors

**Self-Review Checklist:**
1. Run `cargo fmt --all -- --check` before pushing
2. Run `cargo clippy` before pushing
3. Run `cargo test` before pushing
4. Verify all tests pass
5. Check for unnecessary dependencies
6. Ensure commit messages are descriptive [CONTRIBUTING.md:51-57]()
7. Update documentation for API changes [CONTRIBUTING.md:92-96]()
8. Add examples for new features
9. Consider backward compatibility

**Code Quality Standards:**
- Functions should be single-purpose
- Complex logic requires comments
- Error messages should be actionable
- Use `tracing` for logging, not `println!` [CLAUDE.md:110]()
- Avoid `unwrap()` and `expect()` in library code (use `?` or proper error handling) [CONTRIBUTING.md:88]()
- Public APIs need `#[must_use]` where appropriate

Sources: [CONTRIBUTING.md:45-48](), [CONTRIBUTING.md:51-57](), [CONTRIBUTING.md:88](), [CONTRIBUTING.md:92-96](), [CLAUDE.md:110]()

### For Reviewers

**Review Focus Areas:**

```mermaid
graph TB
    subgraph "Code Review Checklist"
        Correctness["Correctness<br/>Logic & Algorithms"]
        Tests["Test Coverage<br/>Unit & Integration"]
        Docs["Documentation<br/>API & Examples"]
        Style["Code Style<br/>Formatting & Idioms"]
        Perf["Performance<br/>Efficiency & Memory"]
        Security["Security<br/>Safety & Validation"]
        Compat["Compatibility<br/>Breaking Changes"]
    end
    
    Correctness -.-> Tests
    Tests -.-> Docs
    Docs -.-> Style
    Style -.-> Perf
    Perf -.-> Security
    Security -.-> Compat
```

**Review Questions:**
- Does this solve the stated problem?
- Are edge cases handled?
- Is the test coverage sufficient?
- Are error messages clear and actionable?
- Could this be simpler?
- Are there performance implications?
- Does this maintain backward compatibility?

---

## Commit Message Guidelines

### Format

```
type: subject

body

footer
```

**Types:**
- `feat`: A new feature [CONTRIBUTING.md:55]()
- `fix`: A bug fix [CONTRIBUTING.md:56]()
- `docs`: Documentation only changes [CONTRIBUTING.md:57]()
- `style`: Changes that do not affect the meaning of the code (white-space, formatting, missing semi-colons, etc)
- `refactor`: A code change that neither fixes a bug nor adds a feature
- `perf`: A code change that improves performance
- `test`: Adding missing tests or correcting existing tests
- `build`: Changes that affect the build system or external dependencies (example scopes: cargo, make)
- `ci`: Changes to our CI configuration files and scripts (example scopes: GitHub Actions)
- `chore`: Other changes that don't modify src or test files

**Examples:**
```
feat: add support for XYZ

This commit introduces support for the XYZ feature, allowing users to...
```

```
fix: resolve issue with ABC

This fixes a bug where ABC was not correctly handled, leading to...
```

Sources: [CONTRIBUTING.md:55-57]()

---

## Best Practices Summary

### Do's ✅

- **Always** run `cargo fmt`, `cargo clippy`, and `cargo test` before pushing [CONTRIBUTING.md:46-48]()
- **Always** add tests for new functionality [CONTRIBUTING.md:45]()
- **Always** update documentation for API changes [CONTRIBUTING.md:92-96]()
- Use descriptive variable and function names
- Keep functions small and focused
- Prefer `?` over `.unwrap()` in library code [CONTRIBUTING.md:88]()
- Use `tracing` for logging [CLAUDE.md:110]()
- Add doc examples that compile (tested automatically)
- Use feature flags appropriately [CONTRIBUTING.md:122-129]()
- Consider backward compatibility

### Don'ts ❌

- **Don't** commit without running tests [CONTRIBUTING.md:46]()
- **Don't** ignore Clippy warnings [CONTRIBUTING.md:87]()
- **Don't** use `println!` in library code (use `tracing`) [CLAUDE.md:110]()
- **Don't** add unnecessary dependencies
- **Don't** make breaking changes without discussion
- **Don't** commit commented-out code
- **Don't** use `unwrap()` or `expect()` without justification [CONTRIBUTING.md:88]()
- **Don't** push to main (use feature branches) [CONTRIBUTING.md:36-40]()
- **Don't** forget to update examples

Sources: [CONTRIBUTING.md:36-40](), [CONTRIBUTING.md:45-48](), [CONTRIBUTING.md:87-88](), [CONTRIBUTING.md:92-96](), [CONTRIBUTING.md:122-129](), [CLAUDE.md:110]()

---

## Getting Help

**Resources:**
- **Discussions**: https://github.com/memvid/memvid/discussions [CONTRIBUTING.md:147]()
- **Issues**: https://github.com/memvid/memvid/issues [CONTRIBUTING.md:148]()
- **Email**: contact@memvid.com [CONTRIBUTING.md:149]()

**For Specific Topics:**
- Development setup: See [Development Environment Setup](#7.1)
- Build issues: See [Build System and Makefile](#7.2)
- Testing help: See [Testing Strategy](#7.3)
- CI failures: See [Continuous Integration Workflow](#8.1)

Sources: [CONTRIBUTING.md:147-149]()

---

# Page: CI/CD and Automation

# CI/CD and Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docker-release.yml](.github/workflows/docker-release.yml)
- [docker/cli/.dockerignore](docker/cli/.dockerignore)
- [docker/cli/Dockerfile](docker/cli/Dockerfile)
- [examples/text_embed_cache_bench.rs](examples/text_embed_cache_bench.rs)
- [examples/text_embedding.rs](examples/text_embedding.rs)
- [src/types/embedding.rs](src/types/embedding.rs)
- [tests/crash_recovery.rs](tests/crash_recovery.rs)
- [tests/doctor_recovery.rs](tests/doctor_recovery.rs)

</details>



This document covers the continuous integration and continuous deployment infrastructure for Memvid, including GitHub Actions workflows, Docker image builds, multi-platform testing, and release automation. For information about the build system and local development setup, see [Development Guide](#7) and [Build System and Makefile](#7.2). For Docker usage and deployment, see [Docker Usage](#6).

## Overview

Memvid's CI/CD pipeline ensures code quality and reliability through automated testing on multiple platforms, static analysis, and streamlined release processes. The system uses GitHub Actions for orchestration and produces both Rust artifacts and Docker images for the CLI tool.

**Key Components:**
- Multi-platform CI testing (Ubuntu, macOS, Windows)
- Automated Docker image builds with multi-architecture support
- Cargo caching and Docker layer caching for performance
- Static analysis with Clippy and rustfmt
- Tag-based release automation

---

## Continuous Integration Workflow

This section provides a high-level overview of the continuous integration workflow. For detailed information on the GitHub Actions CI workflow, including multi-platform testing, formatting checks, and Clippy linting, see [Continuous Integration Workflow](#8.1).

### Workflow Structure

The CI workflow defined in `.github/workflows/ci.yml` runs on every push to `main` and on all pull requests. It consists of two parallel jobs: `test` and `lint`.

```mermaid
graph TB
    subgraph "Trigger Events"
        PushMain["Push to main"]
        PullRequest["Pull Request"]
    end
    
    subgraph "CI Workflow"
        Checkout["actions/checkout@v6.0.1"]
        
        subgraph "Test Job (Matrix)"
            TestUbuntu["Test: ubuntu-latest"]
            TestMacOS["Test: macos-latest"]
            TestWindows["Test: windows-latest"]
            
            TestUbuntu --> CargoTest1["cargo test --verbose"]
            TestMacOS --> CargoTest2["cargo test --verbose"]
            TestWindows --> CargoTest3["cargo test --verbose --test-threads=1"]
        end
        
        subgraph "Lint Job"
            LintSetup["Install rustfmt + clippy"]
            CargoFmt["cargo fmt --all -- --check"]
            CargoClippy["cargo clippy -- -D warnings -A clippy::non_std_lazy_statics"]
        end
    end
    
    PushMain --> Checkout
    PullRequest --> Checkout
    
    Checkout --> TestUbuntu
    Checkout --> TestMacOS
    Checkout --> TestWindows
    Checkout --> LintSetup
    
    LintSetup --> CargoFmt
    CargoFmt --> CargoClippy
```

Sources: [.github/workflows/ci.yml:1-64]()

### Matrix Testing Strategy

The test job uses a matrix strategy to run tests across three operating systems simultaneously:

| Platform | OS Version | Rust Toolchain | Special Flags |
|----------|-----------|----------------|---------------|
| Ubuntu | ubuntu-latest | stable | None |
| macOS | macos-latest | stable | None |
| Windows | windows-latest | stable | `--test-threads=1` |

The Windows platform uses `--test-threads=1` to serialize test execution, which prevents file locking conflicts that occur with parallel tests due to Windows' stricter file locking semantics [.github/workflows/ci.yml:45]().

**Platform-Specific Considerations:**

Some tests are explicitly disabled on Windows due to file locking constraints. For example, the `doctor_recovers_from_corrupted_commit_footer_single_commit` test uses the conditional compilation directive:

```rust
#[cfg(not(target_os = "windows"))]
```

This is necessary because Windows file locking prevents proper corruption simulation required for testing crash recovery mechanisms [tests/crash_recovery.rs:7]().

Sources: [.github/workflows/ci.yml:14-45](), [tests/crash_recovery.rs:1-62]()

### Caching Strategy

The workflow implements aggressive caching to reduce build times:

```mermaid
graph LR
    subgraph "Cache Key Generation"
        OS["runner.os"]
        CargoToml["Cargo.toml hash"]
        CacheKey["Cache Key:<br/>$OS-cargo-$HASH"]
    end
    
    subgraph "Cached Paths"
        CargoBin["~/.cargo/bin/"]
        RegistryIndex["~/.cargo/registry/index/"]
        RegistryCache["~/.cargo/registry/cache/"]
        GitDB["~/.cargo/git/db/"]
        Target["target/"]
    end
    
    OS --> CacheKey
    CargoToml --> CacheKey
    
    CacheKey --> CargoBin
    CacheKey --> RegistryIndex
    CacheKey --> RegistryCache
    CacheKey --> GitDB
    CacheKey --> Target
```

The cache uses `actions/cache@v5.0.1` with a composite key based on the OS and `Cargo.toml` hash. This ensures that dependency changes trigger cache invalidation while preserving builds across unchanged dependency trees [.github/workflows/ci.yml:30-39]().

Sources: [.github/workflows/ci.yml:30-39]()

### Static Analysis

The `lint` job performs two checks:

1. **Format Checking:** Runs `cargo fmt --all -- --check` to ensure code follows Rust formatting conventions [.github/workflows/ci.yml:60]()

2. **Clippy Linting:** Runs `cargo clippy -- -D warnings -A clippy::non_std_lazy_statics` which:
   - Treats all clippy warnings as errors (`-D warnings`)
   - Allows the `non_std_lazy_statics` pattern (`-A clippy::non_std_lazy_statics`), which is used for lazy static initialization in the codebase [.github/workflows/ci.yml:63]()

Sources: [.github/workflows/ci.yml:47-64]()

### Environment Configuration

The workflow sets global environment variables for all jobs:

| Variable | Value | Purpose |
|----------|-------|---------|
| `CARGO_TERM_COLOR` | `always` | Enable colored cargo output |
| `RUST_BACKTRACE` | `1` | Show full backtraces on panic |

These variables improve debugging by ensuring full error context is available in CI logs [.github/workflows/ci.yml:9-11]().

Sources: [.github/workflows/ci.yml:9-11]()

---

## Docker Release Pipeline

This section provides a high-level overview of the Docker release pipeline. For detailed information on automated Docker image building, publishing, version tagging, and multi-architecture support, see [Docker Release Pipeline](#8.2).

### Release Workflow

The Docker release workflow in `.github/workflows/docker-release.yml` automates the building and publishing of multi-architecture Docker images for the Memvid CLI.

```mermaid
graph TB
    subgraph "Trigger Conditions"
        TagPush["Git Tag Push<br/>(v*)"]
        ManualDispatch["workflow_dispatch<br/>(Manual Trigger)"]
    end
    
    subgraph "Setup Phase"
        Checkout["actions/checkout@v6.0.1"]
        QEMU["docker/setup-qemu-action@v3.7.0<br/>Enable ARM emulation"]
        Buildx["docker/setup-buildx-action@v3.12.0<br/>Multi-platform builder"]
        Login["docker/login-action@v3.6.0<br/>DOCKERHUB_USERNAME<br/>DOCKERHUB_TOKEN"]
    end
    
    subgraph "Version Extraction"
        ExtractVersion["Extract version from tag<br/>${GITHUB_REF#refs/tags/v}"]
    end
    
    subgraph "Build & Push"
        BuildPush["docker/build-push-action@v6.18.0"]
        
        subgraph "Build Targets"
            AMD64["linux/amd64"]
            ARM64["linux/arm64"]
        end
        
        subgraph "Tag Strategy"
            Latest["memvid/cli:latest"]
            Versioned["memvid/cli:$VERSION"]
        end
        
        subgraph "Cache Strategy"
            CacheFrom["cache-from: type=gha"]
            CacheTo["cache-to: type=gha,mode=max"]
        end
    end
    
    TagPush --> Checkout
    ManualDispatch --> Checkout
    
    Checkout --> QEMU
    QEMU --> Buildx
    Buildx --> Login
    Login --> ExtractVersion
    ExtractVersion --> BuildPush
    
    BuildPush --> AMD64
    BuildPush --> ARM64
    BuildPush --> Latest
    BuildPush --> Versioned
    BuildPush --> CacheFrom
    BuildPush --> CacheTo
```

Sources: [.github/workflows/docker-release.yml:1-51]()

### Trigger Mechanisms

The workflow activates under two conditions:

1. **Tag Push:** Automatically triggers when a tag matching the pattern `v*` is pushed (e.g., `v2.0.131`) [.github/workflows/docker-release.yml:5-6]()
2. **Manual Dispatch:** Can be manually triggered via the GitHub Actions UI using `workflow_dispatch` [.github/workflows/docker-release.yml:7]()

Sources: [.github/workflows/docker-release.yml:3-7]()

### Multi-Architecture Build

The workflow uses QEMU and Docker Buildx to produce images for both `linux/amd64` and `linux/arm64` platforms:

| Step | Action | Purpose |
|------|--------|---------|
| QEMU Setup | `docker/setup-qemu-action@v3.7.0` | Enable ARM64 emulation on x86 runners |
| Buildx Setup | `docker/setup-buildx-action@v3.12.0` | Configure multi-platform builder |
| Build | `docker/build-push-action@v6.18.0` | Build for both platforms simultaneously |

The build action specifies `platforms: linux/amd64,linux/arm64` to create a multi-arch manifest that Docker automatically resolves based on the host architecture [.github/workflows/docker-release.yml:44]().

Sources: [.github/workflows/docker-release.yml:24-28](), [.github/workflows/docker-release.yml:44]()

### Version Tagging Strategy

The workflow extracts the version number from the Git tag and creates two Docker image tags:

```bash
VERSION=${GITHUB_REF#refs/tags/v}  # Extract version from refs/tags/v2.0.131 → 2.0.131
```

Images are published with both tags:
- `memvid/cli:latest` (always points to most recent build)
- `memvid/cli:$VERSION` (immutable version-specific tag, e.g., `memvid/cli:2.0.131`)

This allows users to pin to specific versions or track the latest release [.github/workflows/docker-release.yml:36-48]().

Sources: [.github/workflows/docker-release.yml:36-48]()

### GitHub Actions Cache Integration

The workflow uses GitHub Actions cache for Docker layers to speed up subsequent builds:

```yaml
cache-from: type=gha
cache-to: type=gha,mode=max
```

The `mode=max` setting caches all layers (not just the final image), maximizing cache hit rates across builds [.github/workflows/docker-release.yml:49-50]().

Sources: [.github/workflows/docker-release.yml:49-50]()

### Docker Image Structure

The published Docker image is built from `docker/cli/Dockerfile`:

```mermaid
graph TB
    subgraph "Base Image"
        Ubuntu["ubuntu:24.04"]
    end
    
    subgraph "System Dependencies"
        SysDeps["ca-certificates<br/>curl<br/>libssl3"]
        NodeJS["Node.js 24.x<br/>(from nodesource)"]
    end
    
    subgraph "Application Layer"
        NPM["npm install -g<br/>memvid-cli@latest"]
        Cache["npm cache clean"]
    end
    
    subgraph "Security & Runtime"
        User["useradd -m memvid<br/>(non-root user)"]
        Workdir["/data<br/>(working directory)"]
        Entrypoint["ENTRYPOINT: memvid"]
        DefaultCmd["CMD: --help"]
    end
    
    Ubuntu --> SysDeps
    Ubuntu --> NodeJS
    SysDeps --> NPM
    NodeJS --> NPM
    NPM --> Cache
    Cache --> User
    User --> Workdir
    Workdir --> Entrypoint
    Entrypoint --> DefaultCmd
```

**Key Design Decisions:**

- **Base Image:** Ubuntu 24.04 for stability and wide compatibility [docker/cli/Dockerfile:2]()
- **Node.js 24:** Latest LTS for running the CLI (installed via NodeSource repository) [docker/cli/Dockerfile:16]()
- **Non-root User:** Creates `memvid` user for security best practices [docker/cli/Dockerfile:25-26]()
- **Pinned Version:** The Dockerfile specifies version `2.0.131` in labels but installs `memvid-cli@latest` [docker/cli/Dockerfile:9](), [docker/cli/Dockerfile:21]()
- **Working Directory:** `/data` is set as the default location for `.mv2` files [docker/cli/Dockerfile:29]()

Sources: [docker/cli/Dockerfile:1-34]()

### Docker Ignore Configuration

The `.dockerignore` file prevents unnecessary files from being copied into the Docker build context:

```
node_modules
npm-debug.log
.git
.gitignore
*.md
.env
.DS_Store
```

This reduces build context size and build time, especially by excluding `node_modules` and `.git` directories [docker/cli/.dockerignore:1-8]().

Sources: [docker/cli/.dockerignore:1-8]()

---

## Testing Infrastructure

### Test Categories

Memvid's test suite includes several categories of tests that are executed during CI:

```mermaid
graph TB
    subgraph "Test Execution"
        CargoTest["cargo test --verbose"]
    end
    
    subgraph "Unit Tests"
        EmbedTypes["types::embedding tests<br/>MockProvider"]
        ConfigTests["EmbeddingConfig variants"]
    end
    
    subgraph "Integration Tests"
        CrashRecovery["crash_recovery.rs<br/>doctor_recovers_from_corrupted_commit_footer_single_commit"]
        FileCorruption["Simulated file corruption<br/>Footer corruption scenarios"]
        DoctorSystem["Doctor system validation<br/>DoctorStatus checks"]
    end
    
    subgraph "Example Tests"
        TextEmbed["text_embedding.rs<br/>LocalTextEmbedder usage"]
        CacheBench["text_embed_cache_bench.rs<br/>Cache performance"]
    end
    
    subgraph "Platform Guards"
        WindowsSkip["#[cfg(not(target_os = windows))]<br/>Skip on Windows"]
    end
    
    CargoTest --> UnitTests
    CargoTest --> IntegrationTests
    CargoTest --> ExampleTests
    
    IntegrationTests --> WindowsSkip
```

Sources: [tests/crash_recovery.rs:1-62](), [src/types/embedding.rs:199-318](), [examples/text_embedding.rs:1-179](), [examples/text_embed_cache_bench.rs:1-140]()

### Crash Recovery Testing

The `crash_recovery.rs` test suite validates the robustness of Memvid's crash recovery mechanisms:

**Test: `doctor_recovers_from_corrupted_commit_footer_single_commit`**

This test simulates a crash during commit by:

1. Creating a `.mv2` file and committing data [tests/crash_recovery.rs:13-16]()
2. Manually corrupting the last 16 bytes of the commit footer [tests/crash_recovery.rs:28-29]()
3. Verifying that `open_read_only` fails with `InvalidToc` error [tests/crash_recovery.rs:34-48]()
4. Confirming that exclusive `open` can recover the TOC [tests/crash_recovery.rs:51]()
5. Running `Memvid::doctor` to repair and verify healing [tests/crash_recovery.rs:54-59]()
6. Verifying that `open_read_only` succeeds after repair [tests/crash_recovery.rs:61]()

This test is skipped on Windows due to file locking preventing corruption simulation:

```rust
#[cfg(not(target_os = "windows"))]
```

Sources: [tests/crash_recovery.rs:6-62]()

### Embedding System Testing

Unit tests for the embedding system validate the `EmbeddingProvider` trait and configuration:

**Mock Provider Tests:**
- `test_mock_provider`: Validates trait implementation with a mock [src/types/embedding.rs:228-235]()
- `test_batch_default_impl`: Tests default batch embedding implementation [src/types/embedding.rs:237-244]()
- `test_configs`: Verifies embedding configurations (OpenAI, Nomic, BGE) [src/types/embedding.rs:246-256]()

**Integration Test: `test_local_text_embedder_integration`**

This test validates the `LocalTextEmbedder` implementation:
- Checks `EmbeddingProvider` trait methods (`kind`, `model`, `dimension`, `is_ready`) [src/types/embedding.rs:277-280]()
- Tests single text embedding with normalization validation [src/types/embedding.rs:283-302]()
- Tests batch processing functionality [src/types/embedding.rs:305-316]()

The test gracefully skips if the BGE-small model is not downloaded, printing instructions for model setup [src/types/embedding.rs:268-274]().

Sources: [src/types/embedding.rs:199-318]()

### Example-Based Testing

The `examples/` directory contains runnable examples that serve as both documentation and integration tests:

**`text_embedding.rs`:**
- Demonstrates `LocalTextEmbedder` usage with BGE-small model [examples/text_embedding.rs:52-60]()
- Shows semantic similarity computation with cosine distance [examples/text_embedding.rs:76-88]()
- Illustrates batch processing and search ranking [examples/text_embedding.rs:96-147]()
- Documents model unloading for memory management [examples/text_embedding.rs:149-154]()

**`text_embed_cache_bench.rs`:**
- Benchmarks embedding cache performance [examples/text_embed_cache_bench.rs:54-79]()
- Compares cached vs uncached performance with repeated texts [examples/text_embed_cache_bench.rs:84-105]()
- Reports cache statistics (hits, misses, hit rate) [examples/text_embed_cache_bench.rs:73-79]()

These examples run with feature flags: `cargo run --example text_embedding --features vec` [examples/text_embedding.rs:25]().

Sources: [examples/text_embedding.rs:1-179](), [examples/text_embed_cache_bench.rs:1-140]()

---

## Security and Secrets Management

### Docker Hub Credentials

The Docker release workflow uses GitHub Secrets for authentication:

| Secret Name | Usage | Reference |
|-------------|-------|-----------|
| `DOCKERHUB_USERNAME` | Docker Hub username | [.github/workflows/docker-release.yml:33]() |
| `DOCKERHUB_TOKEN` | Docker Hub access token | [.github/workflows/docker-release.yml:34]() |

These secrets must be configured in the repository settings under Settings → Secrets and variables → Actions.

Sources: [.github/workflows/docker-release.yml:30-34]()

### GitHub Actions Permissions

The Docker release job declares explicit permissions:

```yaml
permissions:
  contents: read
  packages: write
```

This follows the principle of least privilege:
- `contents: read` allows checking out the repository
- `packages: write` allows publishing Docker images (though this example publishes to Docker Hub, not GitHub Packages)

Sources: [.github/workflows/docker-release.yml:16-18]()

---

## Build Artifact Management

### Cargo Build Artifacts

The CI workflow produces the following artifacts during the `test` job:

```mermaid
graph LR
    subgraph "Build Process"
        CargoBuild["cargo build --verbose"]
    end
    
    subgraph "Artifacts"
        Binary["target/debug/memvid<br/>(or .exe on Windows)"]
        Libs["target/debug/*.rlib<br/>(Rust libraries)"]
        Deps["target/debug/deps/*<br/>(Dependencies)"]
    end
    
    subgraph "Test Artifacts"
        TestBins["target/debug/*-*<br/>(Test executables)"]
        TestResults["Test output logs"]
    end
    
    CargoBuild --> Binary
    CargoBuild --> Libs
    CargoBuild --> Deps
    
    CargoTest["cargo test --verbose"] --> TestBins
    CargoTest --> TestResults
```

These artifacts are cached between runs using the cache action but are not published to GitHub Releases (for published releases, see the Docker images).

Sources: [.github/workflows/ci.yml:30-45]()

### Docker Image Distribution

Docker images are published to Docker Hub at `memvid/cli`:

- **Registry:** `docker.io` (Docker Hub) [.github/workflows/docker-release.yml:10]()
- **Image Name:** `memvid/cli` [.github/workflows/docker-release.yml:11]()
- **Architectures:** `linux/amd64`, `linux/arm64` [.github/workflows/docker-release.yml:44]()
- **Tags:** `latest` and version-specific (e.g., `2.0.131`) [.github/workflows/docker-release.yml:46-48]()

Users can pull the image with:
```bash
docker pull memvid/cli:latest
docker pull memvid/cli:2.0.131
```

Sources: [.github/workflows/docker-release.yml:10-48]()

---

## Workflow Dependencies and Actions Versioning

### GitHub Actions Dependencies

All GitHub Actions are pinned to specific SHA hashes for security and reproducibility:

| Action | Version | SHA Hash | Purpose |
|--------|---------|----------|---------|
| `actions/checkout` | v6.0.1 | `8e8c483...` | Repository checkout |
| `actions/cache` | v5.0.1 | `9255dc7...` | Cargo dependency caching |
| `docker/setup-qemu-action` | v3.7.0 | `c7c5346...` | ARM64 emulation |
| `docker/setup-buildx-action` | v3.12.0 | `8d2750c...` | Multi-platform builder |
| `docker/login-action` | v3.6.0 | `5e57cd1...` | Docker Hub login |
| `docker/build-push-action` | v6.18.0 | `2634353...` | Image build and push |

This pinning strategy prevents supply chain attacks by ensuring that the exact action code is used, even if a tag is moved to point to malicious code.

Sources: [.github/workflows/ci.yml:23](), [.github/workflows/ci.yml:31](), [.github/workflows/docker-release.yml:22](), [.github/workflows/docker-release.yml:25](), [.github/workflows/docker-release.yml:28](), [.github/workflows/docker-release.yml:31](), [.github/workflows/docker-release.yml:41]()

### Rust Toolchain Management

The workflows use `dtolnay/rust-toolchain@stable` to install the Rust toolchain [.github/workflows/ci.yml:26](), [.github/workflows/ci.yml:54](). This action automatically installs the latest stable Rust version, ensuring CI always tests against the current stable release.

Sources: [.github/workflows/ci.yml:25-28](), [.github/workflows/ci.yml:53-54]()

---

# Page: Continuous Integration Workflow

# Continuous Integration Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml.disable](.github/dependabot.yml.disable)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [examples/text_embed_cache_bench.rs](examples/text_embed_cache_bench.rs)
- [examples/text_embedding.rs](examples/text_embedding.rs)
- [src/types/embedding.rs](src/types/embedding.rs)
- [tests/crash_recovery.rs](tests/crash_recovery.rs)
- [tests/doctor_recovery.rs](tests/doctor_recovery.rs)

</details>



## Purpose and Scope

This page documents the automated Continuous Integration (CI) workflow that validates code quality for every push and pull request to the Memvid repository. The workflow runs tests across multiple platforms and performs linting to ensure code standards are met before changes are merged.

For information about local development builds and testing, see [Build System and Makefile](#7.2). For details about the Docker release automation, see [Docker Release Pipeline](#8.2). For the overall testing strategy, see [Testing Strategy](#7.3).

## Overview

The CI workflow is defined in [.github/workflows/ci.yml:1-64]() and consists of two parallel jobs:

1. **Test Job**: Builds and runs the test suite on Ubuntu, macOS, and Windows with stable Rust
2. **Lint Job**: Verifies code formatting and runs Clippy lints on Ubuntu

Both jobs run automatically on:
- Pushes to the `main` branch
- Pull requests targeting the `main` branch

```mermaid
graph TB
    subgraph "Trigger Events"
        PushMain["push to main branch"]
        PullRequest["pull_request to main branch"]
    end
    
    subgraph "CI Workflow (ci.yml)"
        TestJob["test job<br/>(parallel across platforms)"]
        LintJob["lint job<br/>(ubuntu-latest)"]
    end
    
    subgraph "Test Job Matrix"
        Ubuntu["ubuntu-latest + stable"]
        MacOS["macos-latest + stable"]
        Windows["windows-latest + stable"]
    end
    
    subgraph "Lint Job Steps"
        Format["cargo fmt --all -- --check"]
        Clippy["cargo clippy -- -D warnings"]
    end
    
    PushMain --> TestJob
    PushMain --> LintJob
    PullRequest --> TestJob
    PullRequest --> LintJob
    
    TestJob --> Ubuntu
    TestJob --> MacOS
    TestJob --> Windows
    
    LintJob --> Format
    Format --> Clippy
```

**Sources:** [.github/workflows/ci.yml:1-64]()

## Workflow Configuration

The workflow defines two environment variables that apply to all jobs:

| Environment Variable | Value | Purpose |
|---------------------|-------|---------|
| `CARGO_TERM_COLOR` | `always` | Ensures colored output in cargo commands for better readability in logs |
| `RUST_BACKTRACE` | `1` | Enables backtraces for Rust panics to aid in debugging test failures |

These are configured at [.github/workflows/ci.yml:9-11]().

**Trigger Configuration:**

```yaml
on:
  push:
    branches: [main]
  pull_request:
    branches: [main]
```

This configuration at [.github/workflows/ci.yml:3-7]() ensures the workflow runs for:
- Direct pushes to the main branch (post-merge validation)
- All pull requests targeting main (pre-merge validation)

**Sources:** [.github/workflows/ci.yml:3-11]()

## Test Job

The `test` job validates that the codebase builds and passes tests on all supported platforms. It uses a matrix strategy to run identical steps across three operating systems in parallel.

### Matrix Strategy

[.github/workflows/ci.yml:14-20]() defines the matrix configuration:

```yaml
strategy:
  matrix:
    os: [ubuntu-latest, macos-latest, windows-latest]
    rust: [stable]
```

This creates three parallel job instances:
- `ubuntu-latest` + `stable` Rust
- `macos-latest` + `stable` Rust  
- `windows-latest` + `stable` Rust

The matrix ensures cross-platform compatibility, which is critical for a tool that targets multiple operating systems through CLI and SDKs.

### Test Job Steps

```mermaid
graph TB
    Checkout["Step 1: actions/checkout@v6<br/>Clone repository"]
    InstallRust["Step 2: dtolnay/rust-toolchain@stable<br/>Install Rust toolchain"]
    Cache["Step 3: actions/cache@v4<br/>Restore cargo cache"]
    Build["Step 4: cargo build --verbose<br/>Compile project"]
    Test["Step 5: cargo test --verbose<br/>Run test suite"]
    
    Checkout --> InstallRust
    InstallRust --> Cache
    Cache --> Build
    Build --> Test
    
    subgraph "Cache Paths"
        CacheBin["~/.cargo/bin/"]
        CacheReg["~/.cargo/registry/"]
        CacheGit["~/.cargo/git/db/"]
        CacheTarget["target/"]
    end
    
    Cache -.restores/saves.-> CacheBin
    Cache -.restores/saves.-> CacheReg
    Cache -.restores/saves.-> CacheGit
    Cache -.restores/saves.-> CacheTarget
```

#### Step 1: Checkout Code

[.github/workflows/ci.yml:23]() uses the official `actions/checkout@8e8c483db84b4bee98b60c0593521ed34d9990e8` action to clone the repository at the commit that triggered the workflow.

#### Step 2: Install Rust Toolchain

[.github/workflows/ci.yml:25-28]() installs the Rust toolchain using `dtolnay/rust-toolchain`:

```yaml
- name: Install Rust
  uses: dtolnay/rust-toolchain@stable
  with:
    toolchain: ${{ matrix.rust }}
```

The toolchain version is determined by the matrix variable (`stable` in this case).

#### Step 3: Cache Cargo Dependencies

[.github/workflows/ci.yml:30-39]() configures aggressive caching to speed up subsequent runs:

```yaml
- name: Cache cargo
  uses: actions/cache@9255dc7a253b0ccc959486e2bca901246202afeb # v5.0.1
  with:
    path: |
      ~/.cargo/bin/
      ~/.cargo/registry/index/
      ~/.cargo/registry/cache/
      ~/.cargo/git/db/
      target/
    key: ${{ runner.os }}-cargo-${{ hashFiles('**/Cargo.toml') }}
```

The cache key is based on:
- `runner.os`: Creates separate caches for each platform
- `hashFiles('**/Cargo.toml')`: Invalidates cache when dependencies change. Note that `Cargo.toml` is used instead of `Cargo.lock` to ensure the cache is invalidated even if only `Cargo.toml` changes, which can happen with wildcard dependencies.

This caches:
- Compiled dependencies in `target/`
- Downloaded crates in `~/.cargo/registry/`
- Git dependencies in `~/.cargo/git/`
- Installed binaries in `~/.cargo/bin/`

#### Step 4: Build Project

[.github/workflows/ci.yml:41-42]() compiles the project:

```yaml
- name: Build
  run: cargo build --verbose
```

This builds with default features (see [Feature System](#3.3) for feature flag details). The `--verbose` flag provides detailed output for debugging build failures.

#### Step 5: Run Tests

[.github/workflows/ci.yml:44-45]() executes the test suite:

```yaml
- name: Run tests
  run: cargo test --verbose ${{ runner.os == 'Windows' && '-- --test-threads=1' || '' }}
```

This runs all unit tests and integration tests in the workspace. A special flag `-- --test-threads=1` is added for Windows to mitigate potential file handle issues that can occur with parallel tests, particularly those involving Tantivy index operations or temporary files, as seen in `tests/doctor_recovery.rs` and `tests/crash_recovery.rs`. For details on the testing strategy, see [Testing Strategy](#7.3).

**Sources:** [.github/workflows/ci.yml:14-45](), [tests/doctor_recovery.rs:12-22](), [tests/crash_recovery.rs:6-7]()

## Lint Job

The `lint` job enforces code quality standards through formatting checks and static analysis. It runs only on Ubuntu to avoid redundant checks across platforms.

```mermaid
graph TB
    Checkout["Step 1: actions/checkout@v6"]
    InstallRust["Step 2: dtolnay/rust-toolchain@stable<br/>components: rustfmt, clippy"]
    Format["Step 3: cargo fmt --all -- --check"]
    Clippy["Step 4: cargo clippy -- -D warnings -A clippy::non_std_lazy_statics"]
    
    Checkout --> InstallRust
    InstallRust --> Format
    Format --> Clippy
    
    subgraph "Formatting Check"
        FormatFail["Exit code 1 if formatting issues found"]
    end
    
    subgraph "Clippy Analysis"
        ClippyFail["Exit code 1 if warnings detected"]
    end
    
    Format -.on failure.-> FormatFail
    Clippy -.on failure.-> ClippyFail
```

### Lint Job Steps

#### Step 1-2: Setup

[.github/workflows/ci.yml:50-57]() checks out the code and installs Rust with additional components:

```yaml
- name: Install Rust
  uses: dtolnay/rust-toolchain@stable
  with:
    toolchain: stable
    components: rustfmt, clippy
```

The `rustfmt` component provides formatting capabilities, and `clippy` provides the linting tool.

#### Step 3: Check Formatting

[.github/workflows/ci.yml:59-60]() verifies that all code follows Rust formatting standards:

```yaml
- name: Check formatting
  run: cargo fmt --all -- --check
```

The `--check` flag makes `rustfmt` exit with a non-zero code if any file would be reformatted, without actually modifying files. The `--all` flag ensures all workspace members are checked.

#### Step 4: Run Clippy

[.github/workflows/ci.yml:62-63]() performs static analysis:

```yaml
- name: Clippy
  run: cargo clippy -- -D warnings -A clippy::non_std_lazy_statics
```

The `-D warnings` flag treats all warnings as errors, ensuring the codebase remains warning-free. Clippy catches common mistakes, style issues, and potential bugs. The additional `-A clippy::non_std_lazy_statics` argument allows the use of `lazy_static` macros, which might otherwise trigger a Clippy warning in favor of `std::lazy::OnceCell` or `std::sync::OnceLock` for certain use cases.

**Sources:** [.github/workflows/ci.yml:47-63]()

## Caching Strategy

The CI workflow implements an efficient caching strategy to reduce build times. Cargo builds can be expensive, especially for a project with dependencies like Tantivy, ONNX runtime, and PDF parsing libraries.

### Cache Key Structure

The cache key at [.github/workflows/ci.yml:39]() follows this pattern:

```
{runner.os}-cargo-{hash of Cargo.toml}
```

**Example keys:**
- `Linux-cargo-a1b2c3d4...`
- `macOS-cargo-a1b2c3d4...`
- `Windows-cargo-a1b2c3d4...`

### Cache Behavior

| Scenario | Behavior |
|----------|----------|
| First run on a commit | No cache hit; builds from scratch and saves cache |
| Same commit, same OS | Cache hit; restores all cached paths |
| Same commit, different OS | No cache hit; OS-specific cache doesn't exist yet |
| Different commit, dependencies unchanged | Cache hit; `Cargo.toml` hash matches |
| Different commit, dependencies changed | No cache hit; `Cargo.toml` hash differs |

### Cached Artifacts

The cache at [.github/workflows/ci.yml:30-39]() stores:

```mermaid
graph TB
    subgraph "Cache Scope: Per OS + Cargo.toml Hash"
        CargoHome["~/.cargo/<br/>(Cargo home directory)"]
        TargetDir["target/<br/>(Build artifacts)"]
    end
    
    subgraph "~/.cargo/ Contents"
        Bin["bin/<br/>Installed cargo binaries"]
        RegIdx["registry/index/<br/>Crate index"]
        RegCache["registry/cache/<br/>Downloaded .crate files"]
        Git["git/db/<br/>Git dependencies"]
    end
    
    subgraph "target/ Contents"
        Deps["debug/deps/<br/>Compiled dependencies"]
        Incremental["debug/incremental/<br/>Incremental compilation data"]
        Build["debug/build/<br/>Build script outputs"]
    end
    
    CargoHome --> Bin
    CargoHome --> RegIdx
    CargoHome --> RegCache
    CargoHome --> Git
    
    TargetDir --> Deps
    TargetDir --> Incremental
    TargetDir --> Build
```

**Cache Benefits:**

| Without Cache | With Cache (hit) | Speedup |
|--------------|------------------|---------|
| ~5-10 minutes (full dependency compilation) | ~1-2 minutes (incremental build only) | 3-5x faster |

The cache is automatically pruned by GitHub Actions when it exceeds 10 GB or after 7 days of inactivity.

**Sources:** [.github/workflows/ci.yml:30-39]()

## Job Execution Flow

The following diagram bridges natural language concepts to the actual code entities in the workflow:

```mermaid
graph TB
    subgraph "GitHub Event Triggers"
        Event["github.event<br/>(push or pull_request)"]
    end
    
    subgraph "Workflow: ci.yml"
        WorkflowEnv["env:<br/>CARGO_TERM_COLOR=always<br/>RUST_BACKTRACE=1"]
    end
    
    subgraph "jobs.test"
        TestStrategy["strategy.matrix:<br/>os: [ubuntu-latest,<br/>macos-latest,<br/>windows-latest]"]
        TestSteps["steps:<br/>1. actions/checkout@v6<br/>2. dtolnay/rust-toolchain<br/>3. actions/cache@v4<br/>4. cargo build --verbose<br/>5. cargo test --verbose<br/>   (Windows: -- --test-threads=1)"]
    end
    
    subgraph "jobs.lint"
        LintRuns["runs-on: ubuntu-latest"]
        LintSteps["steps:<br/>1. actions/checkout@v6<br/>2. dtolnay/rust-toolchain<br/>components: rustfmt, clippy<br/>3. cargo fmt --all -- --check<br/>4. cargo clippy -- -D warnings -A clippy::non_std_lazy_statics"]
    end
    
    Event --> WorkflowEnv
    WorkflowEnv --> TestStrategy
    WorkflowEnv --> LintRuns
    
    TestStrategy --> TestSteps
    LintRuns --> LintSteps
    
    subgraph "Test Outcomes"
        TestSuccess["All platforms pass:<br/>Green check on PR"]
        TestFail["Any platform fails:<br/>Red X on PR, blocks merge"]
    end
    
    subgraph "Lint Outcomes"
        LintSuccess["Formatting and clippy pass:<br/>Green check on PR"]
        LintFail["Issues found:<br/>Red X on PR, blocks merge"]
    end
    
    TestSteps --> TestSuccess
    TestSteps --> TestFail
    LintSteps --> LintSuccess
    LintSteps --> LintFail
```

**Sources:** [.github/workflows/ci.yml:1-64]()

## Integration with Development Workflow

The CI workflow integrates with the broader development process:

### Local Pre-CI Validation

Before pushing code, developers can run equivalent checks locally using the Makefile (see [Build System and Makefile](#7.2)):

| CI Step | Local Equivalent |
|---------|------------------|
| `cargo build --verbose` | `make build` |
| `cargo test --verbose` | `make test` |
| `cargo fmt --all -- --check` | `make fmt-check` or `make fmt` |
| `cargo clippy -- -D warnings` | `make clippy` or `make lint` |

Running these commands locally before pushing reduces the likelihood of CI failures.

### Pull Request Workflow

```mermaid
graph LR
    Dev["Developer commits<br/>and pushes branch"]
    PR["Opens pull request<br/>to main"]
    CITrigger["CI workflow triggered<br/>(push event)"]
    CIRun["Test + Lint jobs run<br/>(4 total: 3 test, 1 lint)"]
    
    subgraph "CI Results"
        Pass["All jobs pass:<br/>PR eligible for review"]
        Fail["Any job fails:<br/>Developer fixes issues"]
    end
    
    Review["Code review<br/>by maintainers"]
    Merge["Merge to main"]
    PostCI["CI runs again<br/>(push to main event)"]
    
    Dev --> PR
    PR --> CITrigger
    CITrigger --> CIRun
    CIRun --> Pass
    CIRun --> Fail
    Fail --> Dev
    Pass --> Review
    Review --> Merge
    Merge --> PostCI
```

The CI workflow acts as a gatekeeper, ensuring that only code passing all tests and lints on all platforms can be merged.

**Sources:** [.github/workflows/ci.yml:3-7]()

## Failure Scenarios and Debugging

### Common Failure Modes

| Failure Type | Indicator | Resolution |
|-------------|-----------|------------|
| **Platform-specific test failure** | Test passes on Ubuntu/macOS but fails on Windows | Check for path separator issues, line ending differences, or platform-specific behavior in [memvid-core](/) |
| **Dependency conflict** | Build fails after updating `Cargo.toml` | Review dependency changes; cache may be stale |
| **Formatting violation** | `cargo fmt` check fails | Run `make fmt` locally to auto-fix |
| **Clippy warning** | `cargo clippy` fails with new warning | Fix the warning or add `#[allow(clippy::warning_name)]` if justified |
| **Test timeout** | Job exceeds 6-hour GitHub Actions limit | Optimize slow tests or split test suite |

### Reading CI Logs

Each job produces logs accessible from the GitHub Actions UI. Key sections to check:

1. **Build step**: Look for compilation errors or dependency resolution issues
2. **Test step**: Review test output for failed assertions or panics with backtraces (enabled by `RUST_BACKTRACE=1`)
3. **Clippy step**: Review specific warnings and suggested fixes
4. **Cache step**: Check if cache was restored or created fresh

The `--verbose` flags on `cargo build` and `cargo test` at [.github/workflows/ci.yml:42]() and [.github/workflows/ci.yml:45]() provide detailed output for troubleshooting.

**Sources:** [.github/workflows/ci.yml:9-11](), [.github/workflows/ci.yml:42](), [.github/workflows/ci.yml:45]()

## Maintenance and Updates

### Keeping Actions Up to Date

The workflow uses pinned action versions:
- `actions/checkout@8e8c483db84b4bee98b60c0593521ed34d9990e8` at [.github/workflows/ci.yml:23]()
- `dtolnay/rust-toolchain@stable` at [.github/workflows/ci.yml:26]()
- `actions/cache@9255dc7a253b0ccc959486e2bca901246202afeb` at [.github/workflows/ci.yml:31]()

These should be periodically updated to receive bug fixes and new features. Dependabot is configured to manage updates for GitHub Actions, Cargo dependencies, and Docker images, as specified in `.github/dependabot.yml.disable`. This file is currently disabled but indicates the intended strategy for dependency management.

### Modifying the Test Matrix

To add a new platform or Rust version, modify the matrix at [.github/workflows/ci.yml:18-20]():

```yaml
strategy:
  matrix:
    os: [ubuntu-latest, macos-latest, windows-latest]
    rust: [stable]  # Could add: [stable, beta, nightly]
```

Adding more matrix entries increases CI time proportionally.

### Adding New Checks

To add additional validation steps (e.g., security audits, doc tests), either:
1. Add steps to existing jobs (if platform-specific)
2. Create a new job in the workflow (if platform-independent)

Follow the existing pattern for consistency.

**Sources:** [.github/workflows/ci.yml:14-20](), [.github/dependabot.yml.disable:1-32]()

---

# Page: Docker Release Pipeline

# Docker Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-release.yml](.github/workflows/docker-release.yml)
- [docker/README.md](docker/README.md)
- [docker/cli/.dockerignore](docker/cli/.dockerignore)
- [docker/cli/Dockerfile](docker/cli/Dockerfile)
- [docker/cli/README.md](docker/cli/README.md)
- [docker/cli/TESTING.md](docker/cli/TESTING.md)

</details>



## Purpose and Scope

This document details the automated Docker image building and publishing workflow for the `memvid/cli` Docker image on Docker Hub. The pipeline supports version tagging, multi-architecture builds for `amd64` and `arm64`, caching for efficient rebuilds, and secure authentication.

It is primarily implemented as a GitHub Actions workflow that triggers on version tags and manual invocations. This page covers the workflow’s implementation, data flow, key steps, and integration details.

For complementary topics see:
- [Docker Usage (#6)](../6)
- [Continuous Integration Workflow (#8.1)](../8.1)
- [Docker Image Architecture (#6.2)](../6.2)

---

## Workflow Overview

The Docker release pipeline is defined in the file `.github/workflows/docker-release.yml` at lines 1-51. It orchestrates the build process from checkout through login, build, multi-architecture support, tagging, caching, and pushing to the Docker Hub registry.

```mermaid
graph TB
    Trigger["Trigger: Git Tag (v*) or Manual Dispatch"]
    Checkout["actions/checkout@v4"]
    QEMU["docker/setup-qemu-action@v3"]
    Buildx["docker/setup-buildx-action@v3"]
    Login["docker/login-action@v3<br/>Secrets: DOCKERHUB_USERNAME, DOCKERHUB_TOKEN"]
    ExtractVersion["Extract Version<br/>VERSION=${GITHUB_REF#refs/tags/v}"]
    BuildPush["docker/build-push-action@v5<br/>Context: ./docker/cli<br/>Platforms: linux/amd64, linux/arm64"]
    DockerHub["Docker Hub Registry<br/>docker.io/memvid/cli"]

    Trigger --> Checkout
    Checkout --> QEMU
    QEMU --> Buildx
    Buildx --> Login
    Login --> ExtractVersion
    ExtractVersion --> BuildPush
    BuildPush --> DockerHub
```

Sources: [.github/workflows/docker-release.yml:1-51]()

---

## Trigger Mechanisms

The workflow can be triggered in two ways ([.github/workflows/docker-release.yml:3-7]()):

| Trigger Type       | Pattern                | Description                                      |
|--------------------|------------------------|------------------------------------------------|
| `push.tags`        | `v*` (e.g. v1.0.0)     | Automatic trigger on pushing a version tag     |
| `workflow_dispatch`| (manual)               | Manual execution via GitHub Actions UI          |

```mermaid
graph LR
    DevTag["Developer pushes git tag<br/>git tag v1.0.0<br/>git push origin v1.0.0"]
    GitHubDetect["GitHub detects push with tag pattern 'v*'"]
    WorkflowStart["Docker Release Workflow starts<br/>name: Docker Release"]
    
    ManualTrigger["Manual trigger via Actions UI"]

    DevTag --> GitHubDetect
    GitHubDetect --> WorkflowStart
    ManualTrigger --> WorkflowStart

    WorkflowStart --> ExtractVersion["Extract version from GITHUB_REF<br/>refs/tags/v1.0.0 → 1.0.0"]
```

The version is extracted by removing the `refs/tags/v` prefix from the Git ref string:

```bash
VERSION=${GITHUB_REF#refs/tags/v}
```

Sources: [.github/workflows/docker-release.yml:3-7](), [.github/workflows/docker-release.yml:36-38]()

---

## Environment Configuration and Permissions

The workflow uses global environment variables for Docker registry and image name:

| Variable    | Value       | Purpose                    |
|-------------|-------------|----------------------------|
| `REGISTRY`  | `docker.io` | Docker Hub registry host    |
| `IMAGE_NAME`| `memvid/cli`| Docker image repository name|

The build job runs on the `ubuntu-latest` runner with limited permissions to minimize security risks:

- `contents: read` (read access to repository)
- `packages: write` (required for package publishing; relevant actions in this pipeline)

Sources: [.github/workflows/docker-release.yml:9-18]()

---

## Multi-Architecture Build Setup

To produce a single, manifest-enabled image supporting both `amd64` and `arm64`, the workflow uses QEMU and Docker Buildx:

```mermaid
graph TB
    subgraph "Step 1: QEMU Setup"
        QEMU["docker/setup-qemu-action@v3"]
        QEMU --> Emulation["Enables CPU architecture emulation"]
    end
    
    subgraph "Step 2: Docker Buildx Setup"
        Buildx["docker/setup-buildx-action@v3"]
        Buildx --> Builder["Creates multi-platform build environment"]
    end
    
    subgraph "Step 3: Specify Multi-Arch Targets"
        Platforms["linux/amd64, linux/arm64"]
        Platforms --> TargetSupport["Supports Intel/AMD 64-bit and ARM 64-bit platforms"]
    end
    
    QEMU --> Buildx
    Buildx --> Platforms
```

- **QEMU (Quick Emulator)** allows building images for architectures not natively supported by the runner.
- **Buildx** replaces Docker’s standard builder, enabling multi-architecture builds, advanced caching, and manifests.

Sources: [.github/workflows/docker-release.yml:24-28](), [.github/workflows/docker-release.yml:44]()

---

## Authentication and Registry Access

Docker Hub login is performed via the `docker/login-action@v3`, referencing secrets stored in the GitHub repository:

```mermaid
graph LR
    Secrets["GitHub Secrets"]
    Username["DOCKERHUB_USERNAME"]
    Token["DOCKERHUB_TOKEN"]
    LoginAction["docker/login-action@v3"]
    DockerHub["Docker Hub Registry<br/>docker.io"]

    Secrets --> Username
    Secrets --> Token
    Username --> LoginAction
    Token --> LoginAction
    LoginAction --> DockerHub
```

- `DOCKERHUB_USERNAME`: Docker Hub user account name.
- `DOCKERHUB_TOKEN`: Docker Hub personal access token with appropriate write permissions.

Use of tokens rather than plaintext passwords is recommended for security best practices.

Sources: [.github/workflows/docker-release.yml:30-34]()

---

## Build and Push Process

The core build and publish step uses `docker/build-push-action@v5` to create images and push them to Docker Hub:

```mermaid
graph TB
    BuildAction["docker/build-push-action@v5"]
    
    subgraph Configuration
        Context["context: ./docker/cli<br/>(Dockerfile location)"]
        Platforms["platforms: linux/amd64,linux/arm64"]
        PushFlag["push: true (publish images)"]
    end
    
    subgraph Tagging
        TagLatest["memvid/cli:latest"]
        TagVersion["memvid/cli:${VERSION}"]
    end
    
    subgraph Caches
        CacheFrom["cache-from: type=gha"]
        CacheTo["cache-to: type=gha, mode=max"]
    end
    
    Context --> BuildAction
    Platforms --> BuildAction
    PushFlag --> BuildAction
    TagLatest --> BuildAction
    TagVersion --> BuildAction
    CacheFrom --> BuildAction
    CacheTo --> BuildAction
```

- **Context**: The Dockerfile and build context are located in `./docker/cli` relative to the repo root.
- **Platforms**: Targeted for `linux/amd64` and `linux/arm64`.
- **Push**: Ensures images are uploaded to Docker Hub after build.
- **Tagging**: Creates the `latest` tag for general usage and a version-specific tag based on the Git tag.
- **Caching**: Uses GitHub Actions cache to speed up subsequent builds by reusing previously built layers with mode set to `max` to cache all intermediate layers.

Sources: [.github/workflows/docker-release.yml:40-50]()

---

## Caching Strategy

The workflow uses GitHub Actions caching mechanisms via parameters `cache-from` and `cache-to`:

| Parameter | Description                               |
|-----------|-------------------------------------------|
| `cache-from=type=gha` | Restores cache from GitHub Actions cache |
| `cache-to=type=gha,mode=max` | Saves all layers (not only final) for maximum cache coverage |

```mermaid
graph TB
    FirstBuild["Initial Build - No Cache"]
    LayerDownload["Download Base & Dependencies"]
    CacheStore["Store full cache (mode=max)"]

    Rebuild["Subsequent Build"]
    CacheLoad["Load cache from GitHub Actions"]
    CacheReuse["Reuse unchanged layers"]
    CacheUpdate["Update cache with new layers"]

    FirstBuild --> LayerDownload --> CacheStore
    Rebuild --> CacheLoad --> CacheReuse --> CacheUpdate
    CacheStore -.cached layers.-> CacheLoad
```

This efficient caching significantly reduces build times and bandwidth usage on incremental builds and releases.

Sources: [.github/workflows/docker-release.yml:49-50]()

---

## Complete Pipeline Flow

The entire Docker release pipeline workflow can be visualized as follows:

```mermaid
graph TB
    TagPush["Git Tag Push (v*)"]
    ManualTrigger["Manual Workflow Dispatch"]
    
    Job["Job: build-and-push<br/>runs-on: ubuntu-latest"]
    
    Checkout["actions/checkout@v4"]
    SetupQEMU["docker/setup-qemu-action@v3"]
    SetupBuildx["docker/setup-buildx-action@v3"]
    LoginDocker["docker/login-action@v3<br/>Secrets: DOCKERHUB_USERNAME, DOCKERHUB_TOKEN"]
    ExtractVersion["Extract version from GITHUB_REF"]
    BuildPush["docker/build-push-action@v5<br/>context: ./docker/cli<br/>platforms: linux/amd64,linux/arm64<br/>push: true<br/>tags: latest, version-tag"]
    
    DockerHub["Docker Hub Registry<br/>memvid/cli images"]

    TagPush --> Job
    ManualTrigger --> Job
    
    Job --> Checkout
    Checkout --> SetupQEMU
    SetupQEMU --> SetupBuildx
    SetupBuildx --> LoginDocker
    LoginDocker --> ExtractVersion
    ExtractVersion --> BuildPush
    BuildPush --> DockerHub
```

This workflow automates the building, tagging, and pushing of multi-platform Docker images, enabling seamless distribution and easy usage.

Sources: [.github/workflows/docker-release.yml:1-51]()

---

## Usage and Integration

### Triggering a Release

Push a version tag to start an automated Docker image release:

```bash
git tag v1.2.3
git push origin v1.2.3
```

This triggers the workflow which extracts `1.2.3` as the version to tag the newly built image.

### Manual Workflow Run

You can also manually start the Docker release workflow via the GitHub UI under the Actions tab:

- Select "Docker Release"
- Click "Run workflow"
- Choose branch and confirm

### Pulling Published Images

Once published, images are available under:

- `docker.io/memvid/cli:latest`
- `docker.io/memvid/cli:<version>`

Example pull commands:

```bash
docker pull memvid/cli:latest
docker pull memvid/cli:1.2.3
```

Sources: [.github/workflows/docker-release.yml:3-7]()

---

## Security and Permissions

### GitHub Repository Permissions

The workflow is scoped to minimal necessary permissions:

- Read-only access to repo content
- Write access for packages (for Docker push)

### Secrets Management

Docker registry credentials must be stored securely in GitHub Secrets:

- `DOCKERHUB_USERNAME`
- `DOCKERHUB_TOKEN` (personal access token with write permissions)

### Best Practices

- Use tokens instead of passwords for registry login.
- Pin action versions to ensure consistency.
- Limit permission scopes where possible.
- Avoid printing secrets in logs.

Sources: [.github/workflows/docker-release.yml:16-18](), [.github/workflows/docker-release.yml:30-34]()

---

# Summary of Key Code Entities

```mermaid
graph LR
    A["GitHub Workflow YAML<br/>.github/workflows/docker-release.yml"]
    B["Dockerfile<br/>docker/cli/Dockerfile"]
    C["Docker context directory<br/>docker/cli/"]
    
    A --> B
    A --> C
```

- **`.github/workflows/docker-release.yml`**: Defines the automated pipeline including triggers, build setup, caching, login, and image publishing.
- **`docker/cli/Dockerfile`**: Specifies the Memvid CLI Docker image build instructions (Ubuntu 24.04 base, Node.js 24, memvid CLI installation, non-root user).
- **`docker/cli/`**: Directory context for Docker builds referenced in the workflow.

Sources: [.github/workflows/docker-release.yml:1-51](), [docker/cli/Dockerfile:1-34]()

---

# References

- `.github/workflows/docker-release.yml`: Primary YAML workflow for Docker release pipeline [1-51]()
- `docker/cli/Dockerfile`: Dockerfile for Memvid CLI image build [1-34]()
- `docker/README.md`: General overview of Docker images and publishing [1-83]()
- `docker/cli/README.md`: CLI Docker image usage and quickstart [1-102]()

---

This completes the detailed documentation of the Memvid Docker Release Pipeline.

---

# Page: License and Legal

# License and Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This page documents the licensing terms and legal framework governing the use, modification, and distribution of Memvid. It covers the Apache License 2.0 terms, copyright information, contributor agreements, and how these legal provisions apply across different distribution channels and components of the Memvid ecosystem.

For information about contributing code and the development workflow, see [Contributing Guidelines](#7.4).

---

## License Overview

Memvid is licensed under the **Apache License, Version 2.0** (January 2004). This is a permissive open-source license that grants broad rights to users while including explicit patent licenses and clear disclaimer terms.

**Key Characteristics:**
- Permissive usage, modification, and distribution rights
- Explicit patent grant from contributors
- Commercial use allowed
- No copyleft requirements (can be incorporated into proprietary software)
- Requires preservation of copyright and license notices
- Includes patent retaliation clause

Sources: [LICENSE:1-190]()

---

## Copyright and Ownership

The copyright for Memvid is held by **Memvid** as of the year **2026**:

```
Copyright 2026 Memvid
```

The copyright notice appears at [LICENSE:178]() and establishes the primary rights holder for the work. All contributions to the project are made under the terms of the Apache License 2.0, which means contributors retain copyright to their individual contributions but grant broad usage rights to users of the software.

Sources: [LICENSE:178]()

---

## License Application Across Distribution Channels

The Apache License 2.0 applies uniformly across all distribution mechanisms and package formats used by Memvid:

### License Distribution Flow

```mermaid
graph TB
    License["LICENSE file<br/>Apache 2.0"]
    
    subgraph "Source Repository"
        GitHubRepo["GitHub Repository<br/>memvid/memvid"]
    end
    
    subgraph "Rust Distribution"
        CratesPkg["Crates.io Package<br/>memvid-core"]
        CargoToml["Cargo.toml<br/>license = Apache-2.0"]
    end
    
    subgraph "Node.js Distribution"
        NPMPkg["npm Package<br/>@memvid/sdk, memvid-cli"]
        PackageJson["package.json<br/>license: Apache-2.0"]
    end
    
    subgraph "Python Distribution"
        PyPIPkg["PyPI Package<br/>memvid-sdk"]
        SetupPy["setup.py / pyproject.toml<br/>license: Apache-2.0"]
    end
    
    subgraph "Docker Distribution"
        DockerImage["Docker Hub<br/>memvid/cli"]
        ImageLabel["Image labels<br/>org.opencontainers.image.licenses"]
    end
    
    License --> GitHubRepo
    GitHubRepo --> CratesPkg
    GitHubRepo --> NPMPkg
    GitHubRepo --> PyPIPkg
    GitHubRepo --> DockerImage
    
    License -.embedded in.-> CargoToml
    License -.embedded in.-> PackageJson
    License -.embedded in.-> SetupPy
    License -.embedded in.-> ImageLabel
```

**Distribution Requirements:**

Each distribution channel must include:
- A copy of the LICENSE file or reference to it
- License identifier in package metadata
- Preservation of copyright notices from [LICENSE:178]()

Sources: [LICENSE:1-190]()

---

## Rights Granted to Users

The Apache License 2.0 grants users comprehensive rights through two primary mechanisms defined in Sections 2 and 3 of the license.

### Copyright License Grant

Section 2 [LICENSE:66-71]() grants a perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable copyright license with the following permissions:

| Permission | Scope |
|------------|-------|
| **Reproduce** | Make copies of the Work |
| **Prepare Derivative Works** | Modify and create derivative versions |
| **Publicly Display** | Show the Work publicly |
| **Publicly Perform** | Execute/run the Work publicly |
| **Sublicense** | Grant licenses to others |
| **Distribute** | Share in Source or Object form |

### Patent License Grant

Section 3 [LICENSE:73-87]() grants a perpetual, worldwide, non-exclusive, no-charge, royalty-free patent license covering:

- Making, using, and selling the Work
- Importing and transferring the Work
- Patent claims necessarily infringed by Contributions

**Patent Retaliation Clause:** If you initiate patent litigation claiming the Work infringes your patents, all patent licenses granted to you terminate on the date litigation is filed [LICENSE:82-87]().

### Permission Flow Diagram

```mermaid
graph LR
    subgraph "Contributors"
        Contributor1["Original Author<br/>Copyright Holder"]
        Contributor2["Code Contributors<br/>Additional Authors"]
    end
    
    subgraph "License Terms"
        Section2["Section 2<br/>Copyright Grant"]
        Section3["Section 3<br/>Patent Grant"]
        Section5["Section 5<br/>Contribution Terms"]
    end
    
    subgraph "Users/Recipients"
        EndUser["End Users<br/>Use, modify, distribute"]
        Commercial["Commercial Users<br/>Proprietary derivatives"]
        Redistributor["Redistributors<br/>Downstream licensing"]
    end
    
    Contributor1 -->|"Grants via"| Section2
    Contributor1 -->|"Grants via"| Section3
    Contributor2 -->|"Submits under"| Section5
    Contributor2 -->|"Grants via"| Section2
    Contributor2 -->|"Grants via"| Section3
    
    Section2 --> EndUser
    Section2 --> Commercial
    Section2 --> Redistributor
    Section3 --> EndUser
    Section3 --> Commercial
    Section3 --> Redistributor
```

Sources: [LICENSE:66-87]()

---

## Contributor Terms

### Submission of Contributions

Section 5 [LICENSE:130-136]() establishes the default terms for contributions:

**Default Rule:** Unless explicitly stated otherwise, any Contribution intentionally submitted for inclusion in the Work is automatically licensed under the Apache License 2.0, without additional terms or conditions.

**Definition of Contribution:** Per Section 1 [LICENSE:48-64](), a "Contribution" means:
- Any work of authorship, including the original version
- Modifications or additions to the Work or Derivative Works
- Intentionally submitted to the Licensor for inclusion
- Communication through electronic mailing lists, source control systems, or issue trackers managed by the Licensor
- Excludes communications marked "Not a Contribution"

### Contribution Lifecycle

```mermaid
graph TB
    Developer["Developer<br/>Creates code/documentation"]
    
    subgraph "Submission Process"
        PR["Pull Request<br/>GitHub submission"]
        IssueTracker["Issue Tracker<br/>Bug reports, features"]
        MailingList["Communication Channels<br/>Discussions"]
    end
    
    subgraph "Contribution Terms"
        Section5Terms["Section 5 Terms<br/>Apache 2.0 by default"]
        CopyrightGrant["Copyright Grant<br/>Section 2 rights"]
        PatentGrant["Patent Grant<br/>Section 3 rights"]
    end
    
    subgraph "Integration"
        MemvidRepo["Memvid Repository<br/>Incorporated work"]
        DownstreamUsers["Downstream Users<br/>Receive full rights"]
    end
    
    Developer --> PR
    Developer --> IssueTracker
    Developer --> MailingList
    
    PR -->|"Submitted under"| Section5Terms
    IssueTracker -->|"Submitted under"| Section5Terms
    MailingList -->|"Submitted under"| Section5Terms
    
    Section5Terms --> CopyrightGrant
    Section5Terms --> PatentGrant
    
    CopyrightGrant --> MemvidRepo
    PatentGrant --> MemvidRepo
    MemvidRepo --> DownstreamUsers
```

**Key Point:** Contributors do not need to sign a separate Contributor License Agreement (CLA). The act of submitting code under the Apache License 2.0 serves as the contribution agreement.

Sources: [LICENSE:48-64](), [LICENSE:130-136]()

---

## Redistribution Requirements

Section 4 [LICENSE:89-128]() establishes specific conditions for redistributing Memvid or derivative works. These requirements apply whether you're distributing the original Work or modified versions, in source or compiled form.

### Mandatory Requirements Table

| Requirement | Description | License Reference |
|-------------|-------------|-------------------|
| **Include License** | Provide copy of Apache License 2.0 | [LICENSE:94-95]() |
| **Mark Modifications** | Modified files must carry prominent change notices | [LICENSE:97-98]() |
| **Retain Notices** | Keep copyright, patent, trademark, attribution notices | [LICENSE:100-104]() |
| **NOTICE File** | Include NOTICE file contents if present (currently N/A) | [LICENSE:106-121]() |

### Redistribution Compliance Flow

```mermaid
graph TB
    subgraph "Your Derivative Work"
        ModifiedCode["Modified Source Code"]
        YourNotices["Your Additional Notices"]
        YourCopyright["Your Copyright Statement"]
    end
    
    subgraph "Required From Original"
        LICENSEFile["Copy of LICENSE<br/>Apache 2.0 text"]
        OriginalCopyright["Original Copyright Notice<br/>Copyright 2026 Memvid"]
        ChangeNotices["Modification Notices<br/>Changed files marked"]
        AttributionNotices["Attribution Notices<br/>From Source form"]
    end
    
    subgraph "Your Distribution Package"
        DistPackage["Distributed Work<br/>Source or Object form"]
    end
    
    ModifiedCode --> DistPackage
    YourNotices --> DistPackage
    YourCopyright --> DistPackage
    
    LICENSEFile -->|"REQUIRED"| DistPackage
    OriginalCopyright -->|"REQUIRED"| DistPackage
    ChangeNotices -->|"REQUIRED"| DistPackage
    AttributionNotices -->|"REQUIRED"| DistPackage
```

### Permitted Modifications

You may [LICENSE:123-128]():
- Add your own copyright statement to modifications
- Provide different license terms for your modifications
- License the derivative work as a whole under different terms

**Condition:** Your use, reproduction, and distribution must still comply with the Apache License 2.0 conditions for the original Work.

Sources: [LICENSE:89-128]()

---

## Disclaimers and Limitations

The Apache License 2.0 includes explicit disclaimers that limit liability and establish the "as-is" nature of the software.

### Warranty Disclaimer

Section 7 [LICENSE:143-151]() provides:

```
THE WORK IS PROVIDED "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND
```

**No Warranties:**
- Title
- Non-infringement
- Merchantability
- Fitness for a particular purpose

**User Responsibility:** You are solely responsible for determining the appropriateness of using or redistributing the Work and assume all risks.

### Limitation of Liability

Section 8 [LICENSE:153-163]() limits contributor liability:

**No Liability For:**
- Direct, indirect, special, incidental, or consequential damages
- Loss of goodwill
- Work stoppage
- Computer failure or malfunction
- Other commercial damages or losses

**Applies To:**
- All contributors
- All legal theories (tort, negligence, contract)
- Even if contributor was advised of possibility of damages

### Liability Framework

```mermaid
graph TB
    subgraph "Memvid Software"
        CoreLib["memvid-core<br/>Rust library"]
        CLITool["memvid-cli<br/>Command line tool"]
        SDKs["SDKs<br/>Node.js, Python"]
        DockerImg["Docker Image<br/>memvid/cli"]
    end
    
    subgraph "License Terms Applied"
        Section7["Section 7<br/>AS IS + No Warranty"]
        Section8["Section 8<br/>No Liability"]
    end
    
    subgraph "User Actions"
        Usage["Use Software"]
        Modification["Modify Software"]
        Redistribution["Redistribute Software"]
        AssumedRisk["User Assumes All Risk"]
    end
    
    CoreLib -.provided under.-> Section7
    CLITool -.provided under.-> Section7
    SDKs -.provided under.-> Section7
    DockerImg -.provided under.-> Section7
    
    Section7 --> AssumedRisk
    Section8 --> AssumedRisk
    
    AssumedRisk --> Usage
    AssumedRisk --> Modification
    AssumedRisk --> Redistribution
```

### Optional Support and Warranty

Section 9 [LICENSE:165-174]() allows you to optionally offer support, warranty, or indemnity when redistributing, but:
- You act on your own behalf only
- You accept sole responsibility
- You must indemnify and hold harmless all contributors

Sources: [LICENSE:143-174]()

---

## Trademark Usage

Section 6 [LICENSE:138-141]() addresses trademark rights:

**Not Granted:** The license does NOT grant permission to use:
- Trade names of the Licensor
- Trademarks
- Service marks
- Product names

**Exception:** Reasonable and customary use in:
- Describing the origin of the Work
- Reproducing the NOTICE file content

**Practical Implication:** You can state "based on Memvid" or "uses Memvid" to describe origin, but cannot use "Memvid" as part of your product's branding in a way that suggests endorsement or origin from the original project.

Sources: [LICENSE:138-141]()

---

## Key Definitions

The license includes precise definitions in Section 1 [LICENSE:7-64]() that establish the scope and meaning of key terms:

### Core Term Definitions

| Term | Definition | License Reference |
|------|------------|-------------------|
| **License** | The terms and conditions for use, reproduction, and distribution | [LICENSE:9-10]() |
| **Licensor** | Copyright owner or entity authorized by copyright owner | [LICENSE:12-13]() |
| **You / Your** | Individual or Legal Entity exercising permissions | [LICENSE:23-24]() |
| **Source** | Preferred form for modifications (source code, documentation, config) | [LICENSE:26-28]() |
| **Object** | Result of transformation of Source (compiled code, generated docs) | [LICENSE:30-33]() |
| **Work** | Work of authorship made available under the License | [LICENSE:35-38]() |
| **Derivative Works** | Work based on the Work representing original authorship | [LICENSE:40-46]() |
| **Contribution** | Work intentionally submitted for inclusion by copyright owner | [LICENSE:48-60]() |
| **Contributor** | Licensor and any entity whose Contribution was incorporated | [LICENSE:62-64]() |

### Legal Entity Definition

For entities, "Legal Entity" [LICENSE:15-21]() means:
- The acting entity PLUS
- All entities that control, are controlled by, or are under common control
- "Control" means:
  - Power to direct management (by contract or otherwise), OR
  - Ownership of 50%+ of outstanding shares, OR
  - Beneficial ownership of the entity

Sources: [LICENSE:7-64]()

---

## How to Comply

### For Users

When using Memvid in your projects:

1. **No additional requirements** for private use or internal modifications
2. **For public use:** Continue to include the Apache License 2.0 notice
3. **For modifications:** You can use the modified code freely, including in proprietary software

### For Redistributors

When redistributing Memvid or derivative works:

```mermaid
graph TD
    Start["Planning to Redistribute"]
    
    Q1{"Modified the<br/>source code?"}
    Q2{"Creating source<br/>distribution?"}
    Q3{"Creating binary<br/>distribution?"}
    
    A1["Add modification notices<br/>to changed files"]
    A2["Include LICENSE file<br/>in source package"]
    A3["Include LICENSE file<br/>in binary package"]
    A4["Retain all copyright notices<br/>from original source"]
    
    Complete["Compliant Distribution"]
    
    Start --> Q1
    Q1 -->|Yes| A1
    Q1 -->|No| Q2
    A1 --> Q2
    
    Q2 -->|Yes| A2
    Q2 -->|No| Q3
    
    Q3 -->|Yes| A3
    Q3 -->|No| A4
    
    A2 --> A4
    A3 --> A4
    A4 --> Complete
```

### For Contributors

When contributing to Memvid:

1. **Understand:** Your contribution is automatically under Apache 2.0 [LICENSE:130-136]()
2. **No CLA required:** Submission serves as agreement
3. **Patent grant:** You grant patent licenses for your contributions [LICENSE:73-87]()
4. **Retain copyright:** You keep copyright to your work while granting broad usage rights

Sources: [LICENSE:1-190]()

---

## License Text Location

The complete Apache License 2.0 text is available at:

- **Repository:** [LICENSE:1-190]()
- **Online:** http://www.apache.org/licenses/LICENSE-2.0

All package distributions (npm, PyPI, Crates.io, Docker Hub) include or reference this license file.

Sources: [LICENSE:1-190]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [data/frequency_bigramdictionary_en_243_342.txt](data/frequency_bigramdictionary_en_243_342.txt)
- [data/frequency_dictionary_en_82_765.txt](data/frequency_dictionary_en_82_765.txt)
- [src/clip.rs](src/clip.rs)
- [src/constants.rs](src/constants.rs)
- [src/encryption/capsule.rs](src/encryption/capsule.rs)
- [src/encryption/capsule_stream.rs](src/encryption/capsule_stream.rs)
- [src/encryption/error.rs](src/encryption/error.rs)
- [src/encryption/mod.rs](src/encryption/mod.rs)
- [src/enrich/rules.rs](src/enrich/rules.rs)
- [src/io/header.rs](src/io/header.rs)
- [src/lib.rs](src/lib.rs)
- [src/memvid/ask.rs](src/memvid/ask.rs)
- [src/memvid/frame.rs](src/memvid/frame.rs)
- [src/memvid/mutation.rs](src/memvid/mutation.rs)
- [src/memvid/search/helpers.rs](src/memvid/search/helpers.rs)
- [src/memvid/search/mod.rs](src/memvid/search/mod.rs)
- [src/memvid/ticket.rs](src/memvid/ticket.rs)
- [src/reader/mod.rs](src/reader/mod.rs)
- [src/reader/xlsx.rs](src/reader/xlsx.rs)
- [src/search/tantivy/engine.rs](src/search/tantivy/engine.rs)
- [src/tests_lex_flag.rs](src/tests_lex_flag.rs)
- [src/text_embed.rs](src/text_embed.rs)
- [src/toc.rs](src/toc.rs)
- [src/types/frame.rs](src/types/frame.rs)
- [src/types/mod.rs](src/types/mod.rs)
- [tests/mutation.rs](tests/mutation.rs)

</details>



This page provides definitions and detailed explanations of key Memvid-specific terms, jargon, abbreviations, and domain concepts critical for onboarding engineers. Each entry includes references to relevant code files and types to facilitate deep understanding and code exploration.

---

## Smart Frame

**Definition:**  
A Smart Frame is the fundamental immutable unit of Memvid's AI memory model. Inspired by video encoding, Smart Frames are append-only frames that store content, timestamps, metadata, and checksums. They enable versioned, persistent, and portable memory.

**Implementation Details:**  
- Each Smart Frame encapsulates a snapshot of memory at a point in time.  
- Frames are grouped to optimize compression, indexing, and parallel IO.  
- Write operations append new frames without modifying prior frames, ensuring crash safety and enabling time-travel debugging.  
- Frames contain the data and metadata necessary for efficient retrieval and temporal reasoning.

**Key Code Entities:**  
- `types::Frame`, `types::FrameId`, `types::FrameRole`, `types::FrameStatus` located in `src/types/frame.rs`.  
- Frame creation and ingestion are coordinated in `src/memvid/mutation.rs`, which transforms raw bytes/documents → extraction → chunking → metadata tagging → WAL entries → manifest and indexes.  
- Immutable nature enforced through append-only WAL (Write-Ahead Log) located in `src/io/wal.rs`.

**Related Concepts:**  
- Append-only architecture  
- Time-travel debugging  
- Compression via adapted video coding techniques

---

## Capsule Context (`.mv2` File)

**Definition:**  
The `.mv2` capsule is Memvid's self-contained file format that packages memory data, content chunks, embeddings, indexes, metadata, and rules governing the memory. It is portable and shareable, enabling serverless AI memory.

**Implementation Details:**  
- The `.mv2` is a single-file format containing:  
  - Header (fixed size, 512 bytes)  
  - Write-Ahead Log (embedded WAL for crash safety)  
  - Data segments (Smart Frames, blobs)  
  - Index regions (search indexes like lexical, vector, temporal, CLIP)  
  - Table of Contents (TOC) and footer with `MV2FOOT!` magic for integrity  
- The embedded WAL ensures atomic writes and safe recovery after crashes.  
- Indexed segments include Tantivy for lexical, HNSW for vector search, etc.  
- Supports multi-modal content and embedded metadata.

**Key Code Entities:**  
- Memvid lifecycle and file handling: `memvid::lifecycle::Memvid` in `src/memvid/lifecycle.rs` (not fully shown here).  
- WAL implementation: `io::wal::{EmbeddedWal, WalRecord}` in `src/io/wal.rs`.  
- File footer and TOC handling: `footer::CommitFooter` in `src/footer.rs`.  
- Capsule header formats: `io::header.rs`.  
- Commit operations managing capsule saves in `src/memvid/mutation.rs`.  

---

## Write-Ahead Log (WAL)

**Definition:**  
Embedded WAL is a crash-safe journaling mechanism that buffers mutations (frame insertions, metadata, embeddings) before committing atomically to the `.mv2` file.

**Function:**  
- New data and index records are staged in an embedded WAL region before updating the main file.  
- Allows atomic commit and recovery after crashes.  
- All mutations pass through the WAL to preserve deterministic and consistent state.

**Key Code Entities:**  
- `EmbeddedWal` struct and `WalRecord` types in `src/io/wal.rs`.  
- Mutation pipeline integrating WAL: `memvid::mutation.rs`.  

---

## Ingestion Pipeline

**Definition:**  
The pipeline that converts raw input bytes or documents into enriched, chunked, and indexed memory frames.

**Stages:**  
1. **Document reading and extraction:**  
   Uses format-specific readers to parse content (e.g., PDF, XLSX, DOCX, images).  
2. **Chunking:**  
   Splits extracted content into smaller chunks or segments suitable for indexing and retrieval.  
3. **Metadata & temporal tagging:**  
   Applies automatic tagging including temporal context extraction and triplet extraction.  
4. **WAL staging:**  
   Prepares frame and index mutations before commit.  
5. **Manifest and index updates:**  
   Updates global indexes (lexical, vector, temporal) and segment manifests.

**Key Code Entities:**  
- `Memvid::put_bytes_with_options` initiates ingestion ([src/memvid/mutation.rs:10-250]()).  
- Document readers in `src/reader/mod.rs` register specific format parsers (`PdfReader`, `XlsxReader`, `DocxReader`, etc).  
- Chunk planning via `memvid::chunks` module.  
- Temporal enrichment and triplet extraction also integrated here.

---

## DocumentReader and ReaderRegistry

**Definition:**  
A uniform interface and registry of document parsers that Memvid uses for extracting text and metadata from various file formats.

**Key Code Entities:**  
- Trait `DocumentReader` defines methods `name()`, `supports()`, and `extract()` for format-specific readers ([src/reader/mod.rs:165-175]()).  
- Predefined readers for formats:  
  - `PdfReader`: PDF format  
  - `DocxReader`: Microsoft Word DOCX  
  - `XlsxReader`: Excel XLSX  
  - `PassthroughReader`: fallback for plain text/unknown formats  
- `ReaderRegistry` holds instances of registered readers and picks appropriate one based on hints (`mime`, `magic_bytes`, `uri`, format) ([src/reader/mod.rs:177-220]()).

---

## Lexical Search (Lex/Tantivy)

**Definition:**  
Full-text search subsystem supporting lexical queries using BM25 ranking, enabling fast text-based retrieval.

**Key Details:**  
- Uses Tantivy (Rust's Lucene-like engine) internally for indexing and searching.  
- `lex` feature flag enables lexical indexing.  
- Supports searching, indexing, and ranking documents by text relevance.  
- Handles incremental segment updates during commits.

**Key Code Entities:**  
- Lexical index types and builders: `lex::{LexIndex, LexIndexBuilder}` ([src/lex/]()).  
- Search usage and integration in `memvid::ask.rs` ([src/memvid/ask.rs:22-4000]()).  
- Legacy lexical search via `Memvid::search_lex`.  
- Integration in mutation and commit pipeline.

---

## Vector Search (HNSW, Embeddings)

**Definition:**  
Semantic similarity search subsystem that indexes vector embeddings of the content using HNSW (Hierarchical Navigable Small World) algorithm.

**Key Details:**  
- `vec` feature flag enables vector search.  
- Embeddings are generated for text or images (e.g., CLIP visual embeddings).  
- Search supports approximate nearest neighbor queries with configurable top_k.  
- Integrates local ONNX Runtime-based embedding models for text embeddings.

**Key Code Entities:**  
- Types: `VecIndexManifest`, `VecEmbedder` ([src/types/mod.rs]()).  
- Embedding providers implemented in `src/text_embed.rs`: `LocalTextEmbedder` for text embeddings with ONNX ([src/text_embed.rs:1-400]()).  
- CLIP visual embeddings implemented separately ([src/clip.rs]()).  
- Vector search handled by HNSW module and integrated in Memvid's search subsystem.  

---

## Temporal Tracking and Enrichment (Feature: `temporal_track`)

**Definition:**  
Systems for natural language extraction, normalization, and indexing of temporal expressions and events detected in documents to support temporal queries and time-aware recall.

**Key Details:**  
- Parses temporal phrases (e.g., "last Tuesday", "next month") and normalizes them to timestamps.  
- Creates temporal anchors and mentions attached to Smart Frames.  
- Supports temporal filters in searches to constrain by date ranges.

**Key Code Entities:**  
- Temporal types: `TemporalMention`, `TemporalAnchor`, `TemporalContext` ([src/types/mod.rs, lines 60-80]()).  
- Enrichment and tracking in `analysis::temporal` and `memvid::mutation.rs` ([src/memvid/mutation.rs:60-180]()).  
- Indexed in time index manifest ([src/io/time_index.rs]()).  

---

## PutOptions and PutManyOpts

**Definition:**  
Configuration structs used when adding (putting) new documents or bytes into Memvid memory.

**Details:**  
- `PutOptions` specify metadata like URI, search text override, timestamps, tags, and ACL context when adding single frames.  
- `PutManyOpts` provide batching and ingestion controls over multiple documents.  
- Enable customization for ingestion behavior, indexing hints, and metadata enrichment.

**Key Code Entities:**  
- Defined in `src/types/mod.rs` under `types::PutOptions` and `types::PutManyOpts`.  
- Used in ingestion APIs in `memvid::mutation.rs` and exposed via `Memvid::put_bytes_with_options`.

---

## EnrichmentWorker

**Definition:**  
A background asynchronous worker that performs enrichment tasks such as embedding generation, triplet extraction, or temporal tagging after initial ingestion.

**Details:**  
- Improves indexing quality by asynchronously enriching frames.  
- Can run with or without embeddings depending on feature flags.  
- Integrates with Memvid to update additional indexes or metadata post-ingestion.

**Key Code Entities:**  
- Config and control types in `enrichment_worker::{EnrichmentWorkerConfig, EnrichmentWorkerStats}` ([src/enrichment_worker.rs]()).  
- Started via functions like `start_enrichment_worker` in `src/memvid/mod.rs`.

---

## Ask System

**Definition:**  
High-level retrieval-augmented generation (RAG) interface that uses hybrid search strategies (lexical + vector + temporal filtering) to answer queries with contextual answers.

**Features:**  
- Supports query classification to adapt search strategies (aggregation, recency, analytical questions).  
- Uses Reciprocal Rank Fusion (RRF) for merging results from multiple search engines.  
- Produces answer contexts with citations and detailed metadata.  
- Applies filters by time, URI scope, and ACL context.

**Key Code Entities:**  
- Implemented in `src/memvid/ask.rs`.  
- Uses `AskRequest`, `AskResponse`, `AskRetriever` and integrates with `Memvid::ask` method.  
- Makes use of indexing, vector embedding, and temporal features for intelligent recall.

---

## Document Chunking

**Definition:**  
Process of dividing long documents into smaller, semantically meaningful chunks suitable for embedding and indexing.

**Implementation Details:**  
- Uses content heuristics and structural hints to split documents.  
- Different chunkers exist for text, XLSX tables (`xlsx_chunker`), and others.  
- Ensures chunk boundaries do not break semantic coherence.

**Key Code Entities:**  
- XLSX chunking: `src/reader/xlsx_chunker.rs` and `xlsx_table_detect.rs`.  
- General chunk planning in `src/memvid/chunks.rs` (not included above).  
- Integration with ingestion pipeline in `src/memvid/mutation.rs`.

---

## ACL Context and Enforcement

**Definition:**  
Access control mechanism that supports tenant and role-based access, auditing, and enforcement modes when querying or updating memory.

**Details:**  
- ACL context metadata can be attached to frames to restrict or audit visibility.  
- Enforcement modes can differ between audit-only to strict enforcement.  
- Affects search results and data visibility.

**Code Entities:**  
- ACL types in `src/types/mod.rs` (e.g., `AclContext`, `AclEnforcementMode`).  
- Enforced within search queries (`AskRequest`, `SearchRequest`).  

---

# Connecting Concepts to Code Entities

The following diagrams map important system terms or components to their representative code constructs to bridge the natural language descriptions of Memvid's subsystems to concrete code entities.

---

### Diagram 1: From Natural Language Concepts to Memvid Core Code — High Level Overview

```mermaid
graph TD
  NL1["Smart Frames (immutable memory units)"] -->|represented by| CE1[types::Frame, FrameId, FrameRole, FrameStatus<br><sub>src/types/frame.rs</sub>]
  NL2["Capsule Context (.mv2 single-file memory)"] -->|managed by| CE2[memvid::lifecycle::Memvid<br><sub>src/memvid/lifecycle.rs</sub>]
  NL2 -->|uses embedded WAL| CE3[io::wal::EmbeddedWal, WalRecord<br><sub>src/io/wal.rs</sub>]
  NL3["Ingestion Pipeline"] -->|implemented in| CE4[memvid::mutation module<br><sub>src/memvid/mutation.rs</sub>]
  NL3 -->|uses document readers| CE5[reader::{PdfReader, XlsxReader, etc}<br><sub>src/reader/mod.rs</sub>]
  NL4["Lexical Search (BM25)"] -->|using| CE6[lex::{LexIndex, LexIndexBuilder}<br><sub>src/lex/</sub>]
  NL5["Vector Search (HNSW + Embeddings)"] -->|vectors from| CE7[text_embed::LocalTextEmbedder<br><sub>src/text_embed.rs</sub>]
  NL5 -->|indexed with| CE8[VecIndexManifest, HNSW<br><sub>src/types/mod.rs</sub>]
  NL6["Temporal Tracking"] -->|handled via| CE9[types::{TemporalMention, Anchor, Context}, mutators<br><sub>src/types/mod.rs, src/memvid/mutation.rs</sub>]
  NL7["Ask System (RAG interface)"] -->|implemented in| CE10[memvid::ask module<br><sub>src/memvid/ask.rs</sub>]
```

**Sources:**  
- `src/types/frame.rs`  
- `src/memvid/lifecycle.rs` (inferred from `memvid::lifecycle::Memvid`)  
- `src/io/wal.rs`  
- `src/memvid/mutation.rs`  
- `src/reader/mod.rs`  
- `src/lex.rs` (not fully included but referenced)  
- `src/text_embed.rs`  
- `src/types/mod.rs`  
- `src/memvid/ask.rs`  

---

### Diagram 2: Document Ingestion Flow - Mapping from Input to Storage and Indexing

```mermaid
flowchart LR
  InputRawBytes["Raw Input Bytes / Documents"] --> Reader[DocumentReader Trait<br>(e.g., PdfReader, XlsxReader)]
  Reader --> Extraction[ExtractedDocument + Metadata]
  Extraction --> Chunking[Chunking Pipeline<br>(e.g., XLSX Chunker)]
  Chunking --> AutoTagging[AutoTagger & Temporal Tagging]
  AutoTagging --> WALStaging[WAL Entries<br>Frame + Metadata + Index Updates]
  WALStaging --> Commit[Commit via EmbeddedWal]
  Commit --> TOCUpdate[Update TOC and Segments]
  TOCUpdate --> FilePersist[Persist .mv2 Single File]

  style Reader fill:#f9f,stroke:#333,stroke-width:2px
  style WALStaging fill:#bbf,stroke:#333,stroke-width:2px
  style Commit fill:#bfb,stroke:#333,stroke-width:2px
```

**Sources:**  
- `src/memvid/mutation.rs` (ingestion pipeline: lines 1-250)  
- `src/reader/mod.rs` (document readers)  
- `src/reader/xlsx.rs` (XLSX extraction and chunking pipeline)  
- `src/types/mod.rs` (types involved in chunking and metadata)  
- `src/io/wal.rs` (commit logic)  
- `src/footer.rs` (TOC/footer updates)  

---

## Additional Glossary Terms

| Term                  | Description                                                                                                   | Key Types / Files                               |
|-----------------------|---------------------------------------------------------------------------------------------------------------|------------------------------------------------|
| **WAL (Write-Ahead Log)** | Crash-safety log where all writes are first staged before commit for atomicity.                                 | `EmbeddedWal`, `WalRecord` ([src/io/wal.rs])             |
| **PutOptions**         | Options for putting data into Memvid, including URI, text, temporal tags, and metadata.                         | `PutOptions`, `PutManyOpts` ([src/types/mod.rs])         |
| **EnrichmentWorker**   | Background worker enhancing frames post-ingestion with embeddings, triplets, and temporal enrichment.            | `EnrichmentWorkerConfig` ([src/enrichment_worker.rs])     |
| **TemporalMention**    | Represents a recognized temporal expression linked to a frame, with normalization info.                         | `TemporalMention` ([src/types/mod.rs])                    |
| **ReaderHint**         | Hints passed to `DocumentReader` instances, such as MIME type, format, URI, and magic bytes for format detection. | `ReaderHint` ([src/reader/mod.rs])                         |
| **SearchHit**          | A single search result with metadata such as rank, snippet text, URI, and temporal context.                      | `SearchHit` ([src/types/mod.rs])                           |
| **ACL Context**        | Access Control List information attached to Frames and queries for enforcing role/tenant-based access control.    | `AclContext`, `AclEnforcementMode` ([src/types/mod.rs])   |
| **TripletExtractor**   | Module extracting Subject-Predicate-Object triples automatically from ingested text frames.                      | `triplet::TripletExtractor` ([src/triplet.rs])            |

---

## Summary Table of Key Terms and Code Locations

| Term                     | Description                                           | Code Location Reference                           |
|--------------------------|-------------------------------------------------------|--------------------------------------------------|
| Smart Frame              | Immutable memory unit                                  | `src/types/frame.rs`                              |
| Capsule Context (.mv2)   | Single-file memory capsule                             | `src/memvid/lifecycle.rs`, `src/io/wal.rs`       |
| Write-Ahead Log (WAL)    | Embedded, atomic, crash-safe mutation log             | `src/io/wal.rs`                                   |
| Ingestion Pipeline       | Document → Extraction → Chunking → Enrichment → WAL   | `src/memvid/mutation.rs`, `src/reader/mod.rs`    |
| DocumentReader           | Trait for format-specific extraction                   | `src/reader/mod.rs`                               |
| Lexical Search           | Full-text search via Tantivy/BM25                      | `src/lex.rs` (not fully provided), `src/memvid/ask.rs` |
| Vector Search            | Embedding-based semantic search (HNSW)                 | `src/text_embed.rs`, `src/types/mod.rs`          |
| Temporal Tracking        | Temporal expression detection and indexing             | `src/types/mod.rs`, `src/memvid/mutation.rs`     |
| PutOptions/PutManyOpts   | Metadata & ingestion configuration                       | `src/types/mod.rs`                                |
| EnrichmentWorker         | Background enrichment processing                         | `src/enrichment_worker.rs`                         |
| Ask System               | Hybrid RAG query interface                              | `src/memvid/ask.rs`                               |

---

# Notes for Engineers

- The core Memvid memory is accessed through `Memvid` struct, which manages Smart Frames and indexes internally along with lifecycle and commit protocols.  
- Ingestion and mutation code is complex and key to understanding how data flows from raw bytes to indexed search entities.  
- Document readers abstract away format-specific parsing; the ReaderRegistry helps pick the appropriate reader at runtime.  
- Search is hybrid: uses lexical (Tantivy) and vector (HNSW) indexes, combined dynamically in the Ask system.  
- Temporal features are gated by feature flags (`temporal_track`) and provide powerful filtering capabilities over time-aware frames.  
- Encryption (`.mv2e` capsules) are supported via streaming AES-GCM with derived keys from passwords; see `src/encryption/capsule_stream.rs`.

---

This glossary aims to help engineers orient themselves quickly within Memvid’s rich and modular codebase by linking domain concepts to the implementation artifacts and types they will encounter.

---

**Sources:**  
- `README.md:10-100` (concept overviews)  
- `src/memvid/mutation.rs:1-250` (mutation pipeline, ingestion)  
- `src/reader/mod.rs:1-221` (document readers)  
- `src/reader/xlsx.rs:1-180` (example reader/chunker)  
- `src/io/wal.rs` (embedded WAL)  
- `src/text_embed.rs` (embedding models)  
- `src/memvid/ask.rs` (Ask system)  
- `src/types/mod.rs` (core types)  
- `src/enrichment_worker.rs` (enrichment worker)  
- `src/encryption/capsule_stream.rs` (encryption streaming)