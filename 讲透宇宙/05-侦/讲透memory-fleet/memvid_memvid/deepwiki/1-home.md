<!-- source: DeepWiki mcp.deepwiki.com · repo memvid/memvid · page 1 Home · fetched 2026-11-19 -->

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

