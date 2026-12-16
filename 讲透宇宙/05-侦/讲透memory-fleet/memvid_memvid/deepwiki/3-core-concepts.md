<!-- source: DeepWiki mcp.deepwiki.com · repo memvid/memvid · page 3 Core Concepts · fetched 2026-11-19 -->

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

