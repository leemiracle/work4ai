<!-- source: DeepWiki mcp.deepwiki.com · repo memvid/memvid · page 5 Architecture · fetched 2026-11-19 -->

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

