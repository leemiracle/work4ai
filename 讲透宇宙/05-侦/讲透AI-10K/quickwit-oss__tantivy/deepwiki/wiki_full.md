# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [doc/assets/images/paradedb.png](doc/assets/images/paradedb.png)
- [src/indexer/delete_queue.rs](src/indexer/delete_queue.rs)
- [src/indexer/index_writer.rs](src/indexer/index_writer.rs)
- [src/indexer/merge_policy.rs](src/indexer/merge_policy.rs)
- [src/indexer/mod.rs](src/indexer/mod.rs)
- [src/indexer/segment_entry.rs](src/indexer/segment_entry.rs)
- [src/indexer/segment_manager.rs](src/indexer/segment_manager.rs)
- [src/indexer/segment_register.rs](src/indexer/segment_register.rs)
- [src/indexer/segment_updater.rs](src/indexer/segment_updater.rs)
- [src/lib.rs](src/lib.rs)

</details>



## Purpose and Scope

This document introduces Tantivy, a full-text search engine library written in Rust. It covers Tantivy's design philosophy, architectural overview, position in the search technology landscape, and key distinguishing characteristics. For detailed information about specific subsystems:

- Architecture and workspace structure: see [Architecture and Workspace](#1.1)
- Core concepts (Index, Segment, Schema, etc.): see [Core Concepts](#2)
- Document indexing pipeline: see [Indexing System](#3)
- Query processing: see [Query System](#5)
- Storage layer details: see [Storage Architecture](#8)

## What is Tantivy?

Tantivy is a **library**, not an off-the-shelf search server. It is closer to Apache Lucene than to Elasticsearch or Apache Solr. Applications embed Tantivy to add full-text search capabilities, as opposed to deploying it as a separate server process. The distinction is fundamental: Tantivy provides the building blocks for search engines, not a complete search service.

**Sources:** [README.md:14-15](), [Cargo.toml:7](), [src/lib.rs:15-16]()

## Position in the Ecosystem

```mermaid
graph TB
    subgraph "Search Servers (Deploy & Query)"
        ES["Elasticsearch"]
        SOLR["Apache Solr"]
        QW["Quickwit"]
    end
    
    subgraph "Search Libraries (Embed & Build)"
        LUCENE["Apache Lucene (Java)"]
        TANTIVY["Tantivy (Rust)"]
    end
    
    subgraph "Applications"
        APP1["Custom Search App"]
        APP2["tantivy-cli"]
        APP3["Language Bindings"]
    end
    
    LUCENE -.inspires.-> TANTIVY
    TANTIVY --> APP1
    TANTIVY --> APP2
    TANTIVY --> APP3
    TANTIVY -.used by.-> QW
    
    ES -.uses.-> LUCENE
    SOLR -.uses.-> LUCENE
```

**Sources:** [README.md:14-18](), [README.md:56](), [src/lib.rs:13-17]()

## Design Philosophy

Tantivy is strongly inspired by Lucene's architecture and shares several core design principles:

### Segment-Based Architecture

The index is composed of immutable **segments**, which are the atomic units of indexing and search. Documents are written to segments, and segments are periodically merged to optimize space and query performance. This design enables:

- **Concurrent indexing and searching**: Readers operate on immutable snapshots while writers create new segments
- **Crash recovery**: Committed segments are durable; uncommitted work is discarded
- **Lock-free reads**: Segment immutability eliminates the need for read locks

**Sources:** [src/lib.rs:117-122](), [Diagram 1 Analysis]()

### Write-Once-Read-Many (WORM) Storage

All segment files are written once and never modified. Deletes are tracked separately in `.del` files containing bitsets of deleted document IDs. Updates are implemented as delete + add operations.

**Sources:** [Diagram 5 Analysis](), [src/indexer/index_writer.rs:95-123]()

### Separation of Concerns

The architecture cleanly separates:

| Component | Responsibility | Key Types |
|-----------|---------------|-----------|
| **Indexing** | Writing documents to segments | `IndexWriter`, `SegmentWriter` |
| **Searching** | Querying segments, collecting results | `Searcher`, `Query`, `Collector` |
| **Storage** | Abstracting file I/O | `Directory`, `MmapDirectory` |
| **Schema** | Defining document structure | `Schema`, `Field`, `Term` |

**Sources:** [src/lib.rs:117-139]()

## High-Level Architecture

### Component Layering

```mermaid
graph TB
    subgraph "Client Layer"
        APP["Application Code"]
        CLI["tantivy-cli"]
        PYTHON["tantivy-py"]
    end
    
    subgraph "Core API - src/lib.rs"
        INDEX["Index<br/>[src/index/mod.rs]"]
        WRITER["IndexWriter<br/>[src/indexer/index_writer.rs]"]
        READER["IndexReader<br/>[src/reader.rs]"]
        SEARCHER["Searcher<br/>[src/core/searcher.rs]"]
        SCHEMA["Schema<br/>[src/schema/mod.rs]"]
    end
    
    subgraph "Processing Pipelines"
        SEGWRITER["SegmentWriter<br/>[src/indexer/segment_writer.rs]"]
        QUERY["Query Trait<br/>[src/query/mod.rs]"]
        COLLECTOR["Collector Trait<br/>[src/collector/mod.rs]"]
    end
    
    subgraph "Storage Layer"
        DIR["Directory Trait<br/>[src/directory/mod.rs]"]
        MMAP["MmapDirectory"]
        RAM["RamDirectory"]
    end
    
    subgraph "On-Disk Structures"
        SEGMENTS[("Segments<br/>meta.json<br/>.idx .pos .store .fast")]
    end
    
    APP --> INDEX
    CLI --> INDEX
    PYTHON --> INDEX
    
    INDEX --> WRITER
    INDEX --> READER
    INDEX --> SCHEMA
    
    WRITER --> SEGWRITER
    READER --> SEARCHER
    SEARCHER --> QUERY
    SEARCHER --> COLLECTOR
    
    INDEX --> DIR
    DIR --> MMAP
    DIR --> RAM
    DIR --> SEGMENTS
```

**Sources:** [Diagram 1](), [src/lib.rs:184-231]()

### Data Flow Overview

The system processes documents through two primary flows:

**Indexing (Write Path):**
```
Document → Schema Validation → Tokenization → SegmentWriter → {Inverted Index, FastFields, DocStore} → Segment Files
```

**Searching (Read Path):**
```
Query String → QueryParser → Query → Weight → Scorer → Collector → Results → Document Retrieval
```

**Sources:** [Diagram 2](), [Diagram 3](), [Diagram 6]()

## Core Components

### Index

The `Index` struct is the top-level entry point, representing a collection of segments. It provides:

- Factory methods: `Index::create_in_dir()`, `Index::create_in_ram()`
- Access to writers: `Index::writer()` returns `IndexWriter`
- Access to readers: `Index::reader()` returns `IndexReader`
- Schema retrieval: `Index::schema()`

**Sources:** [src/lib.rs:117-118](), [src/index/mod.rs]()

### IndexWriter

The `IndexWriter` manages the indexing pipeline:

- Document ingestion: `add_document()`, `run()` for batched operations
- Delete operations: `delete_term()`, `delete_query()`
- Transactional commits: `commit()`, `prepare_commit()`, `rollback()`
- Merge policy management: `set_merge_policy()`

It coordinates multiple worker threads that build segments in parallel, each with its own memory budget (configurable via `IndexWriterOptions`).

**Sources:** [src/lib.rs:126-128](), [src/indexer/index_writer.rs:65-93]()

### Searcher

The `Searcher` provides a point-in-time snapshot of the index for searching:

- Query execution: `search(query, collector)` 
- Document retrieval: `doc(doc_address)`
- Statistics: `num_docs()`, `doc_freq(term)`

A `Searcher` is obtained from an `IndexReader`, which can be configured to reload periodically or manually.

**Sources:** [src/lib.rs:129-133](), [src/core/searcher.rs]()

### Schema

The `Schema` defines the structure of documents, specifying field types and indexing options:

```rust
// Example from src/lib.rs:40-52
let mut schema_builder = Schema::builder();
let title = schema_builder.add_text_field("title", TEXT | STORED);
let body = schema_builder.add_text_field("body", TEXT);
let schema = schema_builder.build();
```

Field types include: `Text`, `u64`/`i64`/`f64`, `Date`, `JSON`, `Bytes`, `Facet`, `IpAddr`, and `Bool`.

**Sources:** [src/lib.rs:122-124](), [src/schema/mod.rs]()

## Workspace Structure

Tantivy is organized as a Cargo workspace with multiple internal crates:

| Crate | Path | Purpose |
|-------|------|---------|
| **tantivy** | `.` | Main library |
| **tantivy-columnar** | `columnar/` | Columnar storage for fast fields |
| **tantivy-sstable** | `sstable/` | SSTable implementation for term dictionary |
| **tantivy-query-grammar** | `query-grammar/` | Query parser (nom-based) |
| **tantivy-tokenizer-api** | `tokenizer-api/` | Tokenizer trait definitions |
| **tantivy-stacker** | `stacker/` | Term dictionary and hashmap |
| **tantivy-bitpacker** | `bitpacker/` | SIMD integer compression |
| **tantivy-common** | `common/` | Shared utilities |
| **ownedbytes** | `ownedbytes/` | Memory-mapped byte arrays |

This modular structure allows components to evolve independently and enables use of subcomponents (e.g., the columnar crate) in other projects.

**Sources:** [Cargo.toml:60-66](), [Cargo.toml:137-147]()

## Key Features and Characteristics

### Performance

- **Fast indexing**: English Wikipedia indexed in <3 minutes (multi-threaded)
- **Low latency**: ~2x faster than Lucene in search benchmarks
- **Minimal startup**: <10ms cold start, suitable for CLI tools
- **SIMD optimizations**: Integer compression via `bitpacking` crate when SSE2 is available

**Sources:** [README.md:32-33](), [README.md:38](), [README.md:130-131](), [src/lib.rs:141]()

### Storage Efficiency

- **Compression**: LZ4 or Zstd for document store, block compression for postings
- **Codec selection**: Automatic selection of optimal codec for fast fields (constant, GCD, bitpacked, sparse)
- **Memory-mapped I/O**: Leverages OS page cache via `MmapDirectory`

**Sources:** [README.md:44](), [Diagram 5 Analysis](), [Cargo.toml:30-31]()

### Indexing Features

- **Multi-threaded indexing**: Configurable worker threads (default 1, max 8)
- **Memory budgeting**: Per-thread memory limits trigger segment flushes
- **Merge policy**: `LogMergePolicy` balances segment count and size
- **Atomic commits**: All-or-nothing transactional semantics

**Sources:** [src/indexer/index_writer.rs:36](), [src/indexer/index_writer.rs:48-63](), [Diagram 2 Analysis]()

### Query Capabilities

Supported query types (see [Query System](#5) for details):

- Term queries, phrase queries (with slop), prefix queries
- Boolean queries (AND/OR/NOT), range queries
- Fuzzy queries, regex queries
- Faceted search
- Aggregations (terms, histogram, stats, percentiles)

**Sources:** [README.md:30-51](), [src/query/mod.rs]()

## Versioning and Compatibility

Tantivy maintains backward compatibility for index formats within major versions:

- **Current version**: 0.26.0 (index format version 7)
- **Oldest supported**: Can read indices from version 4
- **Rust requirement**: 1.85+

Index format changes are carefully managed to ensure existing indices remain readable across library updates.

**Sources:** [Cargo.toml:3](), [src/lib.rs:234-236](), [Cargo.toml:14]()

## Typical Usage Pattern

```rust
// 1. Define schema
let mut schema_builder = Schema::builder();
let title = schema_builder.add_text_field("title", TEXT | STORED);
let body = schema_builder.add_text_field("body", TEXT);
let schema = schema_builder.build();

// 2. Create index
let index = Index::create_in_dir(&index_path, schema.clone())?;

// 3. Index documents
let mut index_writer = index.writer(100_000_000)?; // 100MB budget
index_writer.add_document(doc!(title => "...", body => "..."))?;
index_writer.commit()?;

// 4. Search
let reader = index.reader()?;
let searcher = reader.searcher();
let query_parser = QueryParser::for_index(&index, vec![title, body]);
let query = query_parser.parse_query("search terms")?;
let top_docs = searcher.search(&query, &TopDocs::with_limit(10))?;

// 5. Retrieve documents
for (_score, doc_address) in top_docs {
    let doc = searcher.doc::<TantivyDocument>(doc_address)?;
    // process document...
}
```

**Sources:** [src/lib.rs:18-102]()

## Version Information

The library exposes version information via:

- `tantivy::version()` → `&Version` struct
- `tantivy::version_string()` → e.g., "tantivy v0.26.0, index_format v7"
- `INDEX_FORMAT_VERSION` constant

**Sources:** [src/lib.rs:234-282]()

---

**Page Summary:** Tantivy is a Lucene-inspired search library (not server) for Rust that uses a segment-based, immutable architecture. It provides high-performance indexing and searching through a clean separation of concerns (Index/IndexWriter/Searcher), multi-crate modular design, and extensive feature support for full-text search use cases.

---

# Page: Architecture and Workspace

# Architecture and Workspace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.toml](Cargo.toml)
- [src/indexer/delete_queue.rs](src/indexer/delete_queue.rs)
- [src/indexer/index_writer.rs](src/indexer/index_writer.rs)
- [src/indexer/merge_policy.rs](src/indexer/merge_policy.rs)
- [src/indexer/mod.rs](src/indexer/mod.rs)
- [src/indexer/segment_entry.rs](src/indexer/segment_entry.rs)
- [src/indexer/segment_manager.rs](src/indexer/segment_manager.rs)
- [src/indexer/segment_register.rs](src/indexer/segment_register.rs)
- [src/indexer/segment_updater.rs](src/indexer/segment_updater.rs)
- [src/lib.rs](src/lib.rs)

</details>



## Purpose and Scope

This document explains Tantivy's workspace structure, the role of internal crates (columnar, sstable, query-grammar, etc.), and how they compose into the main `tantivy` library. It covers the physical organization of the codebase and the architectural layering of modules within the main library.

For details on the core indexing and search concepts, see [Core Concepts](#2). For the indexing pipeline implementation, see [Indexing System](#3).

---

## Cargo Workspace Overview

Tantivy uses a Cargo workspace containing multiple internal crates. The main `tantivy` crate acts as the public-facing library that composes these internal crates into a cohesive search engine.

### Workspace Members

The workspace contains eight internal crates defined in [Cargo.toml:137-147]():

| Crate | Package Name | Purpose |
|-------|--------------|---------|
| `columnar` | `tantivy-columnar` | Columnar storage for fast fields with codec selection |
| `sstable` | `tantivy-sstable` | SSTable implementation (optional, for quickwit integration) |
| `stacker` | `tantivy-stacker` | Term deduplication and memory arena management |
| `query-grammar` | `tantivy-query-grammar` | Query string parsing (nom-based parser) |
| `bitpacker` | `tantivy-bitpacker` | Bitpacking and compression utilities |
| `common` | `tantivy-common` | Shared utilities (BinarySerializable, ByteCount, etc.) |
| `ownedbytes` | `ownedbytes` | Zero-copy owned byte buffer abstraction |
| `tokenizer-api` | `tantivy-tokenizer-api` | Stable tokenizer API for cross-version compatibility |

**Sources:** [Cargo.toml:137-147](), [Cargo.toml:60-66]()

---

## Internal Crate Architecture

### Dependency Relationships

```mermaid
graph TB
    subgraph "Main Library"
        TANTIVY["tantivy<br/>(main crate)"]
    end
    
    subgraph "Storage & Serialization"
        COLUMNAR["columnar<br/>(tantivy-columnar)"]
        SSTABLE["sstable<br/>(tantivy-sstable)"]
        OWNEDBYTES["ownedbytes"]
        COMMON["common<br/>(tantivy-common)"]
    end
    
    subgraph "Query Processing"
        QUERYGRAMMAR["query-grammar<br/>(tantivy-query-grammar)"]
    end
    
    subgraph "Indexing Infrastructure"
        STACKER["stacker<br/>(tantivy-stacker)"]
        BITPACKER["bitpacker<br/>(tantivy-bitpacker)"]
    end
    
    subgraph "Tokenization"
        TOKENAPI["tokenizer-api<br/>(tantivy-tokenizer-api)"]
    end
    
    TANTIVY --> COLUMNAR
    TANTIVY --> SSTABLE
    TANTIVY --> STACKER
    TANTIVY --> QUERYGRAMMAR
    TANTIVY --> BITPACKER
    TANTIVY --> COMMON
    TANTIVY --> TOKENAPI
    
    COLUMNAR --> COMMON
    COLUMNAR --> OWNEDBYTES
    SSTABLE --> COMMON
    STACKER --> COMMON
    BITPACKER --> COMMON
    TANTIVY --> OWNEDBYTES
```

**Sources:** [Cargo.toml:60-72](), [Cargo.toml:137-147]()

---

### Core Internal Crates

#### columnar (tantivy-columnar)

**Role:** Provides columnar storage for fast fields with automatic codec selection based on data characteristics.

**Key Features:**
- Supports optional, single-valued, and multi-valued fast fields
- Multiple codecs: constant, GCD, bitpacked, sparse
- Unified storage for typed and untyped fields
- JSON fast field support (schemaless columnar storage)

**Dependency:** [Cargo.toml:60]()

**Related:** See [Fast Fields (Columnar Storage)](#7) for usage details.

---

#### sstable (tantivy-sstable)

**Role:** SSTable implementation for sorted key-value storage, primarily used by the `quickwit` feature.

**Key Features:**
- FST-based index for fast key lookups
- Optional dependency controlled by the `quickwit` feature flag

**Dependency:** [Cargo.toml:61]()

**Feature Flag:** Enabled with `quickwit` feature [Cargo.toml:130]()

---

#### stacker (tantivy-stacker)

**Role:** Manages term deduplication and memory arena for indexing operations.

**Key Features:**
- Hash-based term deduplication during indexing
- Memory-efficient term storage
- Supports `compare_hash_only` feature for faster indexing at the cost of rare hash collisions

**Dependency:** [Cargo.toml:62]()

**Feature Flag:** `compare_hash_only` [Cargo.toml:135]()

**Related:** See [Postings Recording](#3.3) for usage in indexing.

---

#### query-grammar (tantivy-query-grammar)

**Role:** Nom-based parser for query strings, producing AST structures.

**Key Structures:**
- `UserInputAst` - Raw parsed query structure
- `LogicalAst` - Normalized query for execution

**Dependency:** [Cargo.toml:63]()

**Related:** See [Query Parsing and Grammar](#5.1) for details.

---

#### bitpacker (tantivy-bitpacker)

**Role:** Bitpacking utilities for efficient integer compression in postings and fast fields.

**Key Features:**
- SIMD-accelerated bitpacking (bitpacker4x)
- Block-based compression (128-doc blocks)

**Dependency:** [Cargo.toml:64]()

**External Dependency:** Uses `bitpacking` crate [Cargo.toml:42-44]()

---

#### common (tantivy-common)

**Role:** Shared utilities used across all crates.

**Key Exports:**
- `BinarySerializable` - Serialization trait
- `ByteCount` - Byte size representation
- `DateTime` - Date/time type
- Helper functions: `f64_to_u64`, `i64_to_u64`, etc.

**Dependency:** [Cargo.toml:65]()

**Re-exported:** [src/lib.rs:172]()

---

#### tokenizer-api (tantivy-tokenizer-api)

**Role:** Stable tokenizer API that allows tokenizers to work across different tantivy versions.

**Key Features:**
- Separate crate with independent versioning
- Enables third-party tokenizer implementations

**Dependency:** [Cargo.toml:66]()

**Background:** Extracted to separate crate in version 0.20 (see [CHANGELOG.md:237]())

---

## Main Tantivy Library Structure

### Module Organization

The main `tantivy` crate is organized into functional modules as declared in [src/lib.rs:184-214]():

```mermaid
graph TB
    subgraph "Public API Layer"
        INDEX["index<br/>(Index, IndexBuilder)"]
        INDEXER["indexer<br/>(IndexWriter)"]
        READER["reader<br/>(IndexReader, Searcher)"]
        SCHEMA["schema<br/>(Schema, Field types)"]
    end
    
    subgraph "Query Layer"
        QUERY["query<br/>(Query/Weight/Scorer)"]
        COLLECTOR["collector<br/>(TopDocs, Count, etc.)"]
        AGG["aggregation<br/>(Agg framework)"]
    end
    
    subgraph "Data Structure Layer"
        POSTINGS["postings<br/>(Inverted index)"]
        FASTFIELD["fastfield<br/>(Columnar access)"]
        STORE["store<br/>(Document store)"]
        TERMDICT["termdict<br/>(Term dictionary)"]
        FIELDNORM["fieldnorm<br/>(BM25 norms)"]
    end
    
    subgraph "Storage Layer"
        DIRECTORY["directory<br/>(Storage abstraction)"]
    end
    
    subgraph "Utilities"
        TOKENIZER["tokenizer<br/>(Text analysis)"]
        ERROR["error<br/>(TantivyError)"]
        DOCSET["docset<br/>(DocSet trait)"]
        SNIPPET["snippet<br/>(Search highlighting)"]
    end
    
    INDEX --> SCHEMA
    INDEX --> DIRECTORY
    INDEXER --> INDEX
    READER --> INDEX
    
    QUERY --> POSTINGS
    QUERY --> FASTFIELD
    COLLECTOR --> QUERY
    AGG --> FASTFIELD
    
    INDEXER --> POSTINGS
    INDEXER --> FASTFIELD
    INDEXER --> STORE
    INDEXER --> TERMDICT
    
    TOKENIZER --> SCHEMA
```

**Sources:** [src/lib.rs:184-214](), [src/lib.rs:111-152]()

---

### Key Module Descriptions

| Module | Purpose | Main Types |
|--------|---------|------------|
| `index` | Index management, segment coordination | `Index`, `Segment`, `SegmentMeta`, `SegmentReader` |
| `indexer` | Document indexing, merging | `IndexWriter`, `SegmentWriter`, `IndexMerger` |
| `reader` | Search snapshot management | `IndexReader`, `Searcher`, `ReloadPolicy` |
| `schema` | Field definitions, document structure | `Schema`, `Field`, `Document`, `Term` |
| `query` | Query execution pipeline | `Query`, `Weight`, `Scorer`, `QueryParser` |
| `collector` | Result collection | `TopDocs`, `Count`, `FacetCollector` |
| `aggregation` | Aggregation framework | `AggregationCollector`, bucket/metric aggregations |
| `postings` | Inverted index access | `SegmentPostings`, `PostingsWriter` |
| `fastfield` | Fast field access | `FastFieldReaders`, `FastFieldsWriter` |
| `store` | Document storage | `StoreReader`, `StoreWriter` |
| `directory` | Storage abstraction | `Directory`, `MmapDirectory`, `RamDirectory` |
| `tokenizer` | Text analysis | `Tokenizer`, `TokenStream` |

**Sources:** [src/lib.rs:184-231](), [src/lib.rs:111-152]()

---

### Type Re-exports

The library flattens commonly-used types to the crate root for ergonomic imports [src/lib.rs:172-231]():

```rust
// From internal crates
pub use common::{ByteCount, DateTime};
pub use {columnar, query_grammar, time};

// From modules
pub use crate::core::{Executor, Searcher, SearcherGeneration};
pub use crate::index::{Index, Segment, SegmentReader, ...};
pub use crate::indexer::{IndexWriter, SingleSegmentIndexWriter};
pub use crate::schema::{Document, TantivyDocument, Term};
pub use crate::reader::{IndexReader, IndexReaderBuilder, ReloadPolicy};
```

**Sources:** [src/lib.rs:172-231]()

---

## Indexing System Architecture

The indexing system spans multiple modules and internal crates:

```mermaid
graph LR
    subgraph "IndexWriter Thread Management"
        IW["IndexWriter"]
        WORKERS["Worker Threads"]
        UPDATER["SegmentUpdater"]
        STAMPER["Stamper<br/>(Opstamp generation)"]
    end
    
    subgraph "Segment Creation"
        SW["SegmentWriter"]
        STACKER_C["stacker crate<br/>(term deduplication)"]
        RECORDER["Recorder<br/>(term recording)"]
    end
    
    subgraph "Output Components"
        POST["PostingsWriter<br/>(.idx, .pos files)"]
        FF["FastFieldsWriter<br/>(.fast file)"]
        STORE_W["StoreWriter<br/>(.store file)"]
        COLUMNAR_C["columnar crate"]
    end
    
    subgraph "Merge System"
        MERGER["IndexMerger"]
        POLICY["MergePolicy<br/>(LogMergePolicy)"]
        MTHREADS["Merge Thread Pool"]
    end
    
    IW --> WORKERS
    IW --> UPDATER
    IW --> STAMPER
    
    WORKERS --> SW
    SW --> STACKER_C
    SW --> RECORDER
    
    RECORDER --> POST
    SW --> FF
    SW --> STORE_W
    
    FF --> COLUMNAR_C
    
    UPDATER --> MERGER
    UPDATER --> POLICY
    MERGER --> MTHREADS
```

**Sources:** [src/indexer/index_writer.rs:1-92](), [src/indexer/segment_updater.rs:253-270](), [src/indexer/segment_writer.rs]()

---

### Indexing Component Integration

**IndexWriter** [src/indexer/index_writer.rs:65-93]() coordinates:
- Worker thread pool (configured via `IndexWriterOptions`)
- `Stamper` for monotonic opstamp assignment
- `DeleteQueue` for delete operation broadcasting
- `SegmentUpdater` for segment lifecycle management

**SegmentWriter** uses:
- `stacker` crate for term memory arena and deduplication
- `columnar` crate for fast field writing
- `PostingsWriter` for inverted index construction

**SegmentUpdater** [src/indexer/segment_updater.rs:253-270]() manages:
- `SegmentManager` for tracking segment state
- Merge thread pool (separate from indexing threads)
- `MergePolicy` consultation for merge candidate selection

**Sources:** [src/indexer/index_writer.rs:65-93](), [src/indexer/segment_updater.rs:253-320]()

---

## Feature Flags and Optional Components

### Default Features

[Cargo.toml:116]() defines:
```toml
default = ["mmap", "stopwords", "lz4-compression", 
           "columnar-zstd-compression", "stemmer"]
```

| Feature | Components Enabled |
|---------|-------------------|
| `mmap` | `MmapDirectory`, file locking (`fs4`, `tempfile`, `memmap2`) |
| `lz4-compression` | LZ4 document store compression (`lz4_flex`) |
| `zstd-compression` | Zstandard document store compression (`zstd`) |
| `columnar-zstd-compression` | Zstandard in columnar crate |
| `stemmer` | Language stemmers (`rust-stemmers`) |
| `stopwords` | Built-in stopword lists |

**Sources:** [Cargo.toml:116-126]()

---

### Optional Features

| Feature | Purpose | Dependencies |
|---------|---------|--------------|
| `quickwit` | Quickwit integration | Enables `sstable`, `futures-util`, `futures-channel` |
| `compare_hash_only` | Fast indexing mode | Uses hash comparison instead of full string comparison in stacker |
| `failpoints` | Testing infrastructure | Enables controlled failure injection |
| `unstable` | Benchmark features | Unstable features for performance testing |

**Sources:** [Cargo.toml:127-136]()

---

## Directory Abstraction and Storage

The `directory` module provides a storage abstraction layer:

```mermaid
graph TB
    DIR["Directory trait<br/>(WORM semantics)"]
    
    MMAP["MmapDirectory<br/>(Production)"]
    RAM["RamDirectory<br/>(Testing)"]
    MANAGED["ManagedDirectory<br/>(GC wrapper)"]
    
    FS["File System<br/>(via memmap2)"]
    HASHMAP["HashMap<br/>(in-memory)"]
    
    DIR --> MMAP
    DIR --> RAM
    DIR --> MANAGED
    
    MANAGED --> MMAP
    MANAGED --> RAM
    
    MMAP --> FS
    RAM --> HASHMAP
```

**Key Operations:**
- `open_read` / `open_write` - File handle creation
- `atomic_write` - Atomic file updates (for `meta.json`)
- `acquire_lock` - File locks (`META_LOCK`, `INDEX_WRITER_LOCK`)
- `garbage_collect` - Remove unreferenced files

**Sources:** [src/lib.rs:192](), [src/lib.rs:136]()

**Related:** See [Directory Abstraction](#8.1) for implementation details.

---

## Version Compatibility and Index Format

### Version Information

The library tracks both software version and index format version [src/lib.rs:234-282]():

| Constant | Value | Purpose |
|----------|-------|---------|
| `INDEX_FORMAT_VERSION` | 7 | Current index format |
| `INDEX_FORMAT_OLDEST_SUPPORTED_VERSION` | 4 | Oldest readable format |

The `Version` struct [src/lib.rs:239-246]() contains:
- Software version (major.minor.patch)
- Index format version
- Exposed via `version()` and `version_string()` functions

**Backward Compatibility:** Tantivy 0.26 can read indices created with format versions 4-7, spanning releases from Tantivy 0.21 onwards.

**Sources:** [src/lib.rs:234-282](), [CHANGELOG.md:1-32]()

---

## Integration Points

### SegmentUpdater as Coordination Hub

The `SegmentUpdater` [src/indexer/segment_updater.rs:64-73]() serves as the central coordinator:

```mermaid
graph TB
    subgraph "SegmentUpdater State"
        META["active_index_meta<br/>(RwLock<Arc<IndexMeta>>)"]
        SEGMGR["segment_manager<br/>(SegmentManager)"]
        POLICY["merge_policy<br/>(RwLock<Arc<MergePolicy>>)"]
        POOL["pool<br/>(ThreadPool - single thread)"]
        MERGE["merge_thread_pool<br/>(ThreadPool)"]
    end
    
    subgraph "Operations"
        ADD["schedule_add_segment"]
        COMMIT["schedule_commit"]
        MERGE_OP["start_merge"]
        GC["schedule_garbage_collect"]
    end
    
    ADD --> SEGMGR
    COMMIT --> META
    MERGE_OP --> MERGE
    GC --> POOL
    
    POLICY --> MERGE_OP
```

**Thread Pools:**
- Single-threaded pool for segment updates (sequential consistency)
- Multi-threaded pool for parallel merges [src/indexer/segment_updater.rs:277]()

**Sources:** [src/indexer/segment_updater.rs:253-320](), [src/indexer/segment_updater.rs:64-73]()

---

### SegmentManager State Tracking

The `SegmentManager` [src/indexer/segment_manager.rs:50-77]() maintains segment state:

```mermaid
graph LR
    subgraph "SegmentManager"
        REG["SegmentRegisters<br/>(RwLock)"]
    end
    
    subgraph "State"
        UNCOMMIT["uncommitted<br/>(SegmentRegister)"]
        COMMIT["committed<br/>(SegmentRegister)"]
    end
    
    REG --> UNCOMMIT
    REG --> COMMIT
    
    subgraph "SegmentRegister Contents"
        MAP["HashMap<SegmentId, SegmentEntry>"]
    end
    
    UNCOMMIT --> MAP
    COMMIT --> MAP
```

**State Transitions:**
- New segments start in `uncommitted` register
- `commit()` moves segments from `uncommitted` to `committed`
- Merges operate on segments within a single register

**Sources:** [src/indexer/segment_manager.rs:11-77](), [src/indexer/segment_register.rs:16-40]()

---

### DeleteQueue Broadcasting

The `DeleteQueue` [src/indexer/delete_queue.rs:22-35]() implements a broadcast channel pattern:

- **Structure:** Linked list of immutable `Block`s containing `DeleteOperation`s
- **Producers:** Single writer (IndexWriter)
- **Consumers:** Multiple `DeleteCursor`s (one per segment)

**Key Operations:**
- `push()` - Append delete operation to writer buffer
- `flush()` - Create new block from pending operations
- `DeleteCursor::skip_to()` - Advance to target opstamp

**Sources:** [src/indexer/delete_queue.rs:1-115]()

**Related:** See [Delete Operations](#3.5) for usage patterns.

---

## Summary

Tantivy's architecture consists of:

1. **Workspace Structure:** Eight internal crates providing specialized functionality (columnar storage, query parsing, tokenization, etc.)

2. **Main Library:** Modular organization with clear separation between API layer, query execution, data structures, and storage

3. **Integration:** Internal crates compose via well-defined interfaces, with the main library acting as the coordinating layer

4. **Configurability:** Feature flags enable optional components (mmap, compression algorithms, quickwit integration)

5. **Version Management:** Explicit index format versioning with backward compatibility guarantees

The workspace structure enables independent development and testing of components while maintaining a cohesive public API through the main `tantivy` crate.

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.toml](Cargo.toml)
- [src/core/mod.rs](src/core/mod.rs)
- [src/core/searcher.rs](src/core/searcher.rs)
- [src/indexer/delete_queue.rs](src/indexer/delete_queue.rs)
- [src/indexer/index_writer.rs](src/indexer/index_writer.rs)
- [src/indexer/merge_policy.rs](src/indexer/merge_policy.rs)
- [src/indexer/mod.rs](src/indexer/mod.rs)
- [src/indexer/segment_entry.rs](src/indexer/segment_entry.rs)
- [src/indexer/segment_manager.rs](src/indexer/segment_manager.rs)
- [src/indexer/segment_register.rs](src/indexer/segment_register.rs)
- [src/indexer/segment_updater.rs](src/indexer/segment_updater.rs)
- [src/indexer/segment_writer.rs](src/indexer/segment_writer.rs)
- [src/lib.rs](src/lib.rs)
- [src/postings/postings_writer.rs](src/postings/postings_writer.rs)
- [src/query/query_parser/query_parser.rs](src/query/query_parser/query_parser.rs)
- [src/schema/field_entry.rs](src/schema/field_entry.rs)
- [src/schema/field_type.rs](src/schema/field_type.rs)
- [src/schema/mod.rs](src/schema/mod.rs)
- [src/schema/schema.rs](src/schema/schema.rs)
- [src/schema/term.rs](src/schema/term.rs)
- [src/schema/text_options.rs](src/schema/text_options.rs)

</details>



This page introduces the fundamental concepts that underpin Tantivy's architecture: the `Index`, `Segment`s, immutability, `Opstamp`s, and the write-once-read-many (WORM) model. Understanding these concepts is essential before diving into the indexing pipeline, query execution, or storage details.

For details on the indexing pipeline and segment lifecycle, see [Indexing System](#3). For query execution mechanics, see [Query System](#5). For storage abstractions, see [Storage Architecture](#8).

---

## The Index: Top-Level Container

The `Index` struct is Tantivy's top-level entry point representing a complete search index. It owns the `Directory` (storage abstraction) and `Schema` (field definitions) and provides factory methods to create `IndexWriter` and `IndexReader` instances.

**Diagram: Index Structure and Dependencies**

```mermaid
graph TB
    Index["Index"]
    
    Index --> Dir["Directory<br/>(Storage Layer)"]
    Index --> Schema["Schema<br/>(Field Definitions)"]
    Index --> Settings["IndexSettings"]
    
    Dir --> MmapDir["MmapDirectory"]
    Dir --> RamDir["RamDirectory"]
    
    Schema --> Fields["FieldEntry[]<br/>(name, type, options)"]
    
    Index -.creates.-> IW["IndexWriter<br/>(Exclusive)"]
    Index -.creates.-> IR["IndexReader<br/>(Shared)"]
    
    IW -.writes.-> MetaJSON["meta.json"]
    IR -.reads.-> MetaJSON
```

**Core Index Responsibilities:**

| Responsibility | Description | Code Reference |
|----------------|-------------|----------------|
| **Storage Management** | Owns and provides access to `Directory` | [src/index/index.rs]() |
| **Schema Access** | Provides shared access to field definitions | [src/schema/schema.rs]() |
| **Writer Creation** | Creates exclusive `IndexWriter` with lock | [src/index/index.rs]() |
| **Reader Creation** | Creates shared `IndexReader` instances | [src/index/index.rs]() |
| **Metadata Loading** | Loads `IndexMeta` from `meta.json` | [src/index/index_meta.rs]() |

The `Index` itself does not hold locks or track state—it delegates locking to `IndexWriter` and state tracking to `IndexReader`.

**Sources:** [src/lib.rs:222-227](), [src/index/mod.rs](), [src/core/mod.rs:13-15]()

---

## Schema: Field Definitions

The `Schema` defines the structure of documents in the index. It specifies which fields exist, their types, and how they should be indexed and stored. The schema is immutable after index creation and is stored in `meta.json`.

**Diagram: Schema Construction and Field Types**

```mermaid
graph TB
    subgraph "Schema Construction"
        SB["SchemaBuilder"]
        SB --> AddText["add_text_field()"]
        SB --> AddU64["add_u64_field()"]
        SB --> AddI64["add_i64_field()"]
        SB --> AddF64["add_f64_field()"]
        SB --> AddDate["add_date_field()"]
        SB --> AddJson["add_json_field()"]
        SB --> AddBool["add_bool_field()"]
        SB --> AddBytes["add_bytes_field()"]
        SB --> AddFacet["add_facet_field()"]
        SB --> AddIp["add_ip_addr_field()"]
        SB --> Build["build()"]
        Build --> Schema["Schema"]
    end
    
    subgraph "Field Options"
        Schema --> FE["FieldEntry"]
        FE --> FieldType["FieldType<br/>(Str, U64, I64, etc.)"]
        FE --> Options["Field Options"]
        
        Options --> INDEXED["INDEXED<br/>(Searchable)"]
        Options --> STORED["STORED<br/>(Retrievable)"]
        Options --> FAST["FAST<br/>(Columnar)"]
    end
    
    subgraph "Usage"
        Schema --> Field["Field<br/>(u32 handle)"]
        Field --> DocCreation["Document Creation"]
        Field --> QueryParsing["Query Parsing"]
        Field --> FastFieldAccess["Fast Field Access"]
    end
```

### Field Types

| Type | Rust Type | Use Case | Example |
|------|-----------|----------|---------|
| `Str` | `String` / `&str` | Full-text search | Article titles, body text |
| `U64` | `u64` | Numeric filtering/sorting | IDs, counts |
| `I64` | `i64` | Signed numeric values | Timestamps, deltas |
| `F64` | `f64` | Floating-point values | Scores, prices |
| `Bool` | `bool` | Boolean flags | Published, active |
| `Date` | `DateTime` | Date/time values | Created dates |
| `JsonObject` | `serde_json::Value` | Schemaless nested data | Dynamic attributes |
| `Facet` | `Facet` | Hierarchical categories | `/category/electronics/phones` |
| `Bytes` | `Vec<u8>` | Binary data | Feature vectors |
| `IpAddr` | `Ipv6Addr` | IP addresses | Client IPs |

### Field Options Flags

**`INDEXED`**: Field is searchable via inverted index
- Required for: term queries, phrase queries, full-text search
- Creates: `.term`, `.idx`, `.pos` files

**`STORED`**: Field is stored in document store
- Required for: retrieving field values in search results
- Creates: `.store` file entries

**`FAST`**: Field is stored in columnar format
- Required for: sorting, aggregations, filtering, scoring (fieldnorms)
- Creates: `.fast` file

**Example Schema Definition:**

```rust
let mut schema_builder = Schema::builder();

// Full-text search field (indexed + stored)
let title = schema_builder.add_text_field("title", TEXT | STORED);

// Numeric field for filtering and sorting (indexed + fast)
let price = schema_builder.add_f64_field("price", INDEXED | FAST);

// Stored-only field (not searchable)
let thumbnail = schema_builder.add_bytes_field("thumbnail", STORED);

// JSON field (schemaless)
let metadata = schema_builder.add_json_field("metadata", TEXT | FAST | STORED);

let schema = schema_builder.build();
```

**Sources:** [src/schema/schema.rs:1-265](), [src/schema/field_entry.rs](), [src/schema/field_type.rs](), [src/schema/text_options.rs](), [src/lib.rs:18-52]()

---

## Document: Unit of Indexing

A `Document` is the fundamental unit of data in Tantivy. Documents are collections of field-value pairs that get indexed and stored. Tantivy supports custom document types via the `Document` trait, with `TantivyDocument` as the default implementation.

**Diagram: Document Structure and Flow**

```mermaid
graph TB
    subgraph "Document Creation"
        AppData["Application Data"] --> DocMacro["doc! macro"]
        AppData --> CustomDoc["Custom Document Type"]
        
        DocMacro --> TantivyDoc["TantivyDocument"]
        CustomDoc --> DocTrait["Document trait"]
        
        TantivyDoc --> DocTrait
    end
    
    subgraph "Document Structure"
        DocTrait --> Fields["iter_fields_and_values()"]
        Fields --> FieldValue["(Field, OwnedValue)"]
        
        FieldValue --> TextVal["Str(String)"]
        FieldValue --> U64Val["U64(u64)"]
        FieldValue --> I64Val["I64(i64)"]
        FieldValue --> F64Val["F64(f64)"]
        FieldValue --> DateVal["Date(DateTime)"]
        FieldValue --> JsonVal["Object(JsonObject)"]
        FieldValue --> BytesVal["Bytes(Vec<u8>)"]
    end
    
    subgraph "Indexing Pipeline"
        DocTrait --> IW["IndexWriter::add_document()"]
        IW --> SegWriter["SegmentWriter"]
        
        SegWriter --> InvIndex["Inverted Index<br/>(term → doc)"]
        SegWriter --> FastFields["Fast Fields<br/>(doc → value)"]
        SegWriter --> DocStore["Document Store<br/>(doc → full doc)"]
    end
```

### TantivyDocument Structure

`TantivyDocument` stores field values internally as a `Vec<(Field, OwnedValue)>`, supporting multiple values per field (for multi-valued fields).

```rust
// Using the doc! macro
let doc = doc!(
    title => "Search Engine Basics",
    body => "Full-text search allows...",
    price => 29.99,
    tags => "search",  // First value
    tags => "tutorial" // Second value (multi-valued)
);

// Field access
for (field, value) in doc.iter_fields_and_values() {
    // Process field-value pairs
}
```

### Document Trait

Custom document types implement the `Document` trait, enabling zero-copy indexing of application-native data structures:

```rust
pub trait Document: Send + Sync + 'static {
    type Value<'a>: ReferenceValue<'a> where Self: 'a;
    
    fn iter_fields_and_values(&self) 
        -> impl Iterator<Item = (Field, Self::Value<'_>)>;
}
```

This trait allows applications to index data directly without first converting to `TantivyDocument`, reducing allocations and copies.

**Sources:** [src/schema/document/mod.rs](), [src/lib.rs:18-102](), [src/indexer/segment_writer.rs:147-344]()

---

## DocAddress: Document Identification

A `DocAddress` uniquely identifies a document within a `Searcher` by combining a segment ordinal and a segment-local document ID. This two-level addressing scheme reflects Tantivy's segment-based architecture.

**Diagram: DocAddress Structure and Usage**

```mermaid
graph TB
    subgraph "DocAddress Composition"
        DocAddr["DocAddress"]
        DocAddr --> SegOrd["segment_ord: u32<br/>(position in Searcher)"]
        DocAddr --> DocId["doc_id: u32<br/>(position in Segment)"]
    end
    
    subgraph "Searcher Context"
        Searcher["Searcher"] --> SR0["SegmentReader[0]"]
        Searcher --> SR1["SegmentReader[1]"]
        Searcher --> SR2["SegmentReader[2]"]
        
        SR0 --> Docs0["Documents 0..999"]
        SR1 --> Docs1["Documents 0..1499"]
        SR2 --> Docs2["Documents 0..499"]
    end
    
    subgraph "Document Retrieval"
        DA["DocAddress {<br/>segment_ord: 1,<br/>doc_id: 742<br/>}"]
        
        DA --> Lookup["searcher.doc(doc_address)"]
        Lookup --> SelectSeg["Select SegmentReader[1]"]
        SelectSeg --> GetDoc["store_reader.get(742)"]
        GetDoc --> Doc["Retrieved Document"]
    end
```

### DocAddress Fields

```rust
pub struct DocAddress {
    pub segment_ord: u32,  // Index into Searcher's segment array
    pub doc_id: u32,       // Document ID within that segment
}
```

**`segment_ord`**: Ordinal position in the `Searcher`'s segment array
- **Not** a `SegmentId` (UUID)
- Changes if segments are added/removed/reordered
- Valid only for the `Searcher` that produced it

**`doc_id`**: Segment-local document identifier
- Assigned sequentially during indexing: 0, 1, 2, ...
- Immutable for the lifetime of the segment
- May have gaps due to deletes (but logically contiguous)

### Usage Pattern

```rust
// Search returns DocAddress instances
let top_docs: Vec<(Score, DocAddress)> = 
    searcher.search(&query, &TopDocs::with_limit(10))?;

// Use DocAddress to fetch full documents
for (score, doc_address) in top_docs {
    let doc: TantivyDocument = searcher.doc(doc_address)?;
    println!("Score: {}, Title: {}", score, doc.get_first(title_field));
}
```

### Why Two-Level Addressing?

| Design Choice | Rationale |
|---------------|-----------|
| **Segment Ordinal** | Avoids global document IDs that would require renumbering on merge |
| **Local Doc IDs** | Enables segments to be self-contained and immutable |
| **Temporary Nature** | `DocAddress` is transient—not stored, only used during query processing |
| **Searcher-Specific** | Different `Searcher` generations have different segment orderings |

**Important:** `DocAddress` values are **not stable** across `Searcher` reloads. They should not be cached or stored persistently.

**Sources:** [src/lib.rs:317-342](), [src/core/searcher.rs:84-91](), [src/collector/top_docs.rs]()

---

## Segments: Immutable Building Blocks

At the heart of Tantivy's design is the `Segment`—an immutable, self-contained unit of indexed data. Each segment contains a subset of documents along with all necessary data structures for searching them: inverted indexes, fast fields (columnar storage), and the compressed document store.

**Diagram: Segment Structure**

```mermaid
graph TB
    subgraph "Segment (Immutable)"
        SegMeta["SegmentMeta<br/>(id, max_doc, deletes)"]
        
        subgraph "Inverted Index Files"
            Term[".term<br/>FST term dictionary"]
            Idx[".idx<br/>postings (doc IDs + freqs)"]
            Pos[".pos<br/>term positions"]
        end
        
        subgraph "Fast Fields Files"
            Fast[".fast<br/>columnar storage"]
        end
        
        subgraph "Document Store Files"
            Store[".store<br/>compressed documents<br/>LZ4/Zstd"]
        end
        
        subgraph "Metadata Files"
            FNorm[".fieldnorm<br/>field lengths for BM25"]
            Del[".del<br/>deleted doc bitset<br/>(optional)"]
        end
    end
    
    SegMeta --> Term
    SegMeta --> Fast
    SegMeta --> Store
    SegMeta --> FNorm
    SegMeta -.optional.-> Del
```

**Key Segment Properties:**

1. **Immutability:** Once written to disk, segment files never change
2. **Self-Contained:** Each segment can be searched independently
3. **Identified by UUID:** Each `SegmentMeta` has a unique `SegmentId` (UUID)
4. **Atomic Creation:** All segment files written before being made searchable
5. **Delete Tracking:** Deletions tracked separately via `.del` files (lazy delete)

**Sources:** [src/index/segment.rs](), [src/index/segment_meta.rs](), [Diagram 4: Storage Architecture]()

### Segment Lifecycle States

Segments transition through distinct states during their lifetime:

| State | Description | Searchable? | Modifiable? |
|-------|-------------|-------------|-------------|
| **In-Memory** | Being built by `SegmentWriter` | No | Yes (before finalize) |
| **Uncommitted** | Written to disk, tracked by `SegmentManager` | No | No (immutable on disk) |
| **Committed** | Listed in `meta.json` | Yes | No (immutable) |
| **Merging** | Selected for merge, still searchable | Yes | No (source for new segment) |
| **Obsolete** | Replaced by merge, awaiting GC | No | No (pending deletion) |

**Sources:** [src/indexer/segment_writer.rs](), [src/indexer/segment_manager.rs](), [Diagram 5: Segment Lifecycle]()

## Write-Once-Read-Many (WORM) Model

Tantivy follows a **Write-Once-Read-Many** (WORM) model where data is written immutably and never modified in place. This design principle permeates the entire system and provides several critical benefits.

**Diagram: WORM Data Flow**

```mermaid
graph LR
    subgraph "Write Path"
        Docs["Documents"] --> SW["SegmentWriter<br/>(In-Memory)"]
        SW --> Finalize["finalize()"]
        Finalize --> Disk["Write to Disk<br/>(Immutable Files)"]
    end
    
    subgraph "Modification = New Segment"
        Disk --> Commit["Commit<br/>(meta.json updated)"]
        Commit --> SearchableOld["Old Segment<br/>(Searchable)"]
        Commit --> SearchableNew["New Segment<br/>(Searchable)"]
        
        SearchableOld -.merge.-> Merge["Merge Operation"]
        SearchableNew -.merge.-> Merge
        Merge --> MergedSeg["Merged Segment<br/>(New Immutable Segment)"]
        
        MergedSeg --> GC["Garbage Collection"]
        GC --> Delete["Delete Old Segments"]
    end
```

### WORM Benefits

| Benefit | Description | Implementation |
|---------|-------------|----------------|
| **Lock-Free Reads** | Readers never block on writers or each other | Segments are immutable after creation |
| **Crash Safety** | Uncommitted data never corrupts committed data | Atomic `meta.json` updates |
| **Simple Concurrency** | No complex locking or MVCC required | Reference counting via `Arc<SegmentReader>` |
| **Cache Friendly** | Immutable data can be aggressively cached | OS page cache, application caches |
| **Merge Simplicity** | Merge = sequential read + write | No coordination with concurrent writes |

**Sources:** [src/indexer/segment_writer.rs:182-226](), [src/directory/mod.rs](), [Diagram 1: Overall System Architecture]()

### Handling Updates and Deletes

Since segments are immutable, updates and deletes require special handling:

**Updates:** Implemented as delete + add
1. Delete operation queued with `Opstamp N`
2. New document added with `Opstamp N+1`
3. Both operations applied during commit or merge

**Deletes:** Lazy deletion via bitsets
1. Delete operation queued in `DeleteQueue`
2. During commit, affected documents marked in `.del` file (bitset)
3. During merge, deleted documents simply not copied to new segment

```mermaid
graph TB
    Delete["delete_term(term)"] --> DQ["DeleteQueue<br/>(Opstamp N)"]
    
    DQ --> Commit["commit()"]
    Commit --> ApplyDel["Apply Deletes"]
    
    ApplyDel --> DelFile["Write .del File<br/>(Alive Bitset)"]
    DelFile --> MetaUpdate["Update SegmentMeta<br/>(delete_opstamp = N)"]
    
    MetaUpdate --> Search["Search<br/>(Skip Deleted Docs)"]
    
    Search --> Merge["Merge Operation"]
    Merge --> NewSeg["New Segment<br/>(Deleted Docs Excluded)"]
```

**Sources:** [src/indexer/delete_queue.rs](), [src/indexer/index_writer.rs:95-123](), [src/fastfield/write_alive_bitset.rs]()

## Opstamp: Total Ordering of Operations

An `Opstamp` (operation stamp) is a monotonically increasing `u64` assigned to every index operation. It establishes a **total ordering** across all adds and deletes, ensuring deterministic and consistent behavior.

**Diagram: Opstamp Assignment and Ordering**

```mermaid
graph TB
    Stamper["Stamper<br/>AtomicU64"]
    
    Op1["add_document(doc1)<br/>→ Opstamp 1000"]
    Op2["delete_term(term_a)<br/>→ Opstamp 1001"]
    Op3["add_document(doc2)<br/>→ Opstamp 1002"]
    Op4["delete_term(term_b)<br/>→ Opstamp 1003"]
    Op5["commit()<br/>→ Returns 1003"]
    
    Stamper --> Op1
    Stamper --> Op2
    Stamper --> Op3
    Stamper --> Op4
    Stamper --> Op5
    
    Op1 -.-> Timeline["Timeline"]
    Op2 -.-> Timeline
    Op3 -.-> Timeline
    Op4 -.-> Timeline
    Op5 -.-> Timeline
```

### Opstamp Semantics

**Monotonic Assignment:**
- Each call to `stamper.stamp()` returns the next sequential `u64`
- Shared `Stamper` instance ensures global ordering
- Thread-safe via `AtomicU64`

**Delete Visibility Rules:**
```
Given: delete_term(term) receives Opstamp D
       add_document(doc) receives Opstamp A

If A < D:
  - Document added BEFORE delete
  - Delete APPLIES to document (if term matches)

If A >= D:
  - Document added AFTER delete
  - Delete does NOT apply to document
```

**Example Ordering:**

| Opstamp | Operation | Notes |
|---------|-----------|-------|
| 1000 | `add_document(doc1, field="foo")` | Doc1 added |
| 1001 | `delete_term(field="foo")` | Deletes doc1 (Opstamp 1000 < 1001) |
| 1002 | `add_document(doc2, field="foo")` | Doc2 added |
| 1003 | `add_document(doc3, field="bar")` | Doc3 added |
| 1004 | `delete_term(field="bar")` | Deletes doc3 (1003 < 1004), NOT doc2 |
| 1005 | `commit()` | All operations ≤ 1005 now committed |

**Sources:** [src/lib.rs:293-301](), [src/indexer/stamper.rs](), [src/indexer/index_writer.rs:91-92]()

### Opstamp in Segment Metadata

Each `SegmentMeta` tracks two opstamps:

```rust
pub struct SegmentMeta {
    // ... other fields
    max_doc_opstamp: Opstamp,     // Highest opstamp of docs in segment
    delete_opstamp: Option<Opstamp>, // Highest delete applied to segment
}
```

This enables precise tracking of which deletes have been applied to which segments.

**Sources:** [src/index/segment_meta.rs](), [src/indexer/doc_opstamp_mapping.rs]()

## The Commit Model: Visibility Boundary

A **commit** is the operation that makes buffered changes visible to readers. It represents an atomic transition from uncommitted to committed state, updating the `meta.json` file to reflect the new set of searchable segments.

**Diagram: Commit Process**

```mermaid
sequenceDiagram
    participant Client
    participant IW as IndexWriter
    participant Workers as Worker Threads
    participant SU as SegmentUpdater
    participant Dir as Directory
    participant IR as IndexReader
    
    Note over Client,IW: Phase 1: Buffered Operations
    Client->>IW: add_document(doc1)
    Client->>IW: add_document(doc2)
    Client->>IW: delete_term(term)
    
    Note over Client,IW: Changes in memory, not visible
    
    Note over Client,IW: Phase 2: Commit Triggered
    Client->>IW: commit()
    IW->>IW: prepare_commit()
    IW->>Workers: stop accepting new docs
    IW->>Workers: join all worker threads
    Workers->>Workers: finalize in-memory segments
    Workers-->>IW: segments complete
    
    Note over IW,SU: Phase 3: Segment Registration
    IW->>SU: schedule_commit(opstamp)
    SU->>SU: purge_deletes(opstamp)
    SU->>SU: segment_manager.commit()
    
    Note over SU,Dir: Phase 4: Atomic Metadata Update
    SU->>Dir: atomic_write(meta.json, new_segments)
    Dir->>Dir: sync_directory()
    
    Note over IR: Phase 5: Reader Reload
    IR->>Dir: reload()
    Dir-->>IR: new meta.json
    IR->>IR: create new Searcher
    
    Note over Client,IR: Changes now visible to new searchers
```

### Commit Atomicity Guarantees

1. **Pre-Written Segments:** All segment files fully written to disk before `meta.json` update
2. **Atomic Metadata Write:** `meta.json` updated atomically via `Directory::atomic_write()`
3. **Directory Sync:** `sync_directory()` ensures metadata durability
4. **Crash Recovery:** On restart, index reverts to last successfully committed `meta.json`

### What Happens During Commit

| Step | Action | Result |
|------|--------|--------|
| 1. **Stop Workers** | Block new documents, join worker threads | All pending segments finalized |
| 2. **Apply Deletes** | Process `DeleteQueue` up to commit opstamp | `.del` files written for affected segments |
| 3. **Update State** | Move segments from uncommitted to committed | `SegmentManager` state updated |
| 4. **Write Metadata** | Serialize `IndexMeta` to `meta.json` | New segment list persisted atomically |
| 5. **Garbage Collect** | Schedule cleanup of obsolete files | Old merged segments marked for removal |

**Sources:** [src/indexer/index_writer.rs:618-666](), [src/indexer/segment_updater.rs:383-419](), [src/indexer/segment_updater.rs:31-53]()

### Uncommitted vs. Committed Segments

The `SegmentManager` maintains two separate registries:

```mermaid
graph TB
    SM["SegmentManager"]
    
    SM --> Uncommitted["Uncommitted Registry<br/>SegmentRegister"]
    SM --> Committed["Committed Registry<br/>SegmentRegister"]
    
    Uncommitted --> U1["Segment A<br/>(just flushed)"]
    Uncommitted --> U2["Segment B<br/>(just flushed)"]
    
    Committed --> C1["Segment X<br/>(in meta.json)"]
    Committed --> C2["Segment Y<br/>(in meta.json)"]
    Committed --> C3["Segment Z<br/>(in meta.json)"]
    
    Commit["commit()"] -.moves.-> Uncommitted
    Commit -.to.-> Committed
```

**Uncommitted Segments:**
- Written to disk but not in `meta.json`
- Not visible to readers
- Can be discarded on rollback
- Merge candidates (background merges can start early)

**Committed Segments:**
- Listed in `meta.json`
- Visible to new `Searcher` instances
- Durable (survive crashes)
- Protected from GC while referenced

**Sources:** [src/indexer/segment_manager.rs](), [src/indexer/segment_register.rs]()

## Single Writer, Multiple Readers

Tantivy enforces a **single writer, multiple readers** concurrency model through exclusive locking and immutable data structures.

**Diagram: Concurrency Model**

```mermaid
graph TB
    subgraph "Single Writer (Exclusive)"
        Lock["DirectoryLock<br/>(Filesystem Lock)"]
        IW["IndexWriter"]
        
        Lock --> IW
        
        IW --> Workers["Worker Threads<br/>(Parallel Indexing)"]
        IW --> SU["SegmentUpdater<br/>(Single-Threaded)"]
        IW --> DQ["DeleteQueue"]
    end
    
    subgraph "Multiple Readers (Concurrent)"
        IR["IndexReader<br/>(Arc-wrapped)"]
        
        IR --> S1["Searcher 1<br/>(Thread 1)"]
        IR --> S2["Searcher 2<br/>(Thread 2)"]
        IR --> S3["Searcher 3<br/>(Thread N)"]
        
        S1 --> Segs1["SegmentReaders<br/>(Arc-wrapped)"]
        S2 --> Segs1
        S3 --> Segs2["SegmentReaders<br/>(Different Generation)"]
    end
    
    Directory["Directory<br/>(Shared Storage)"]
    
    IW -.writes.-> Directory
    IR -.reads.-> Directory
```

### Writer Exclusivity

**Exclusive Lock Mechanism:**
1. `IndexWriter::new()` attempts to acquire `DirectoryLock`
2. Lock acquisition fails if another `IndexWriter` exists
3. Lock automatically released when `IndexWriter` is dropped
4. Prevents concurrent writers that could corrupt index

**Lock File Location:** `<index_dir>/.tantivy-writer.lock`

```rust
// Attempting concurrent writers
let writer1 = index.writer(50_000_000)?; // Succeeds
let writer2 = index.writer(50_000_000)?; // Fails with Error::FileAlreadyExists
```

**Sources:** [src/indexer/index_writer.rs:72-74](), [src/indexer/index_writer.rs:266-340](), [src/directory/lock.rs]()

### Reader Concurrency

**Lock-Free Reading:**
- No locks required for read operations
- `Searcher` instances use `Arc<SegmentReader>` for reference counting
- Each `SegmentReader` holds `Arc` to underlying data structures
- Multiple threads can search simultaneously without contention

**Thread Safety Guarantees:**
- `Searcher` is `Clone + Send + Sync`
- Immutable segments prevent data races
- OS page cache shared across all readers
- No writer-reader blocking

**Sources:** [src/core/searcher.rs:68-71](), [src/index/segment_reader.rs]()

### Interaction Pattern

| Writer Action | Reader Impact | Coordination |
|---------------|---------------|--------------|
| `add_document()` | None (uncommitted) | No coordination needed |
| `delete_term()` | None (uncommitted) | No coordination needed |
| `commit()` | New segments available after reload | Via `meta.json` update |
| Segment merge | Old segments remain accessible | Reference counting |
| Garbage collection | Only removes unreferenced files | `ManagedDirectory` tracking |

**Sources:** [src/lib.rs:107-148](), [Diagram 1: Overall System Architecture]()

---

## Commit and Visibility Model

Documents and deletes become visible to readers only after a successful `commit()`. The commit process involves multiple coordinated steps.

```mermaid
sequenceDiagram
    participant Client
    participant IW as IndexWriter
    participant Workers as Worker Threads
    participant SU as SegmentUpdater
    participant Dir as Directory
    participant IR as IndexReader
    
    Client->>IW: add_document(doc1)
    Client->>IW: add_document(doc2)
    Client->>IW: delete_term(term)
    
    Note over Client,IW: Changes buffered, not visible
    
    Client->>IW: commit()
    IW->>IW: prepare_commit()
    IW->>IW: recreate_document_channel()
    IW->>Workers: join all workers
    Workers->>Workers: finalize segments
    Workers->>SU: schedule_add_segment()
    
    IW->>SU: schedule_commit(opstamp)
    SU->>SU: purge_deletes(opstamp)
    SU->>SU: segment_manager.commit()
    SU->>Dir: save_metas() → meta.json
    Dir->>Dir: atomic_write + sync
    
    IW-->>Client: Opstamp
    
    Note over IR: Changes now visible
    
    Client->>IR: reload()
    IR->>Dir: load meta.json
    IR->>IR: create new Searcher
    Client->>IR: searcher()
    IR-->>Client: Searcher (new generation)
```

### Atomicity Guarantees

1. **Atomic Metadata Write:** `meta.json` is written atomically via `Directory::atomic_write()`
2. **Segment Files Pre-Written:** All segment files are written before `meta.json` update
3. **Crash Recovery:** On restart, the index reverts to the last committed `meta.json`

**Sources:** [src/indexer/index_writer.rs:618-666](), [src/indexer/segment_updater.rs:383-419](), [src/indexer/segment_updater.rs:31-53]()

---

## Opstamp: Total Ordering

An `Opstamp` is a monotonically increasing `u64` assigned to every index operation (add or delete). It establishes a total ordering across all operations, ensuring consistency.

```mermaid
graph TB
    Stamper["Stamper<br/>(Shared via Arc)"]
    
    Stamper --> Counter["AtomicU64<br/>(current_opstamp)"]
    
    IW["IndexWriter"] --> |stamp| Stamper
    DQ["DeleteQueue"] --> |stamp| Stamper
    SU["SegmentUpdater"] --> |stamp| Stamper
    
    Op1["Add Doc<br/>Opstamp=1000"]
    Op2["Delete Term<br/>Opstamp=1001"]
    Op3["Add Doc<br/>Opstamp=1002"]
    Op4["Commit<br/>Opstamp=1002"]
    
    Counter -.-> Op1
    Counter -.-> Op2
    Counter -.-> Op3
    Counter -.-> Op4
```

### Opstamp Semantics

- **Add Operations:** Assigned an opstamp when `add_document()` is called
- **Delete Operations:** Assigned an opstamp when `delete_term()` or `delete_query()` is called
- **Commit Boundary:** `commit()` returns the highest opstamp included in that commit
- **Delete Visibility:** A delete at opstamp `N` only affects documents added at opstamp `< N`

### Example Ordering

```
Opstamp  Operation              Visible After Commit?
------------------------------------------------------
1000     Add Doc A              Yes (if committed ≥ 1000)
1001     Delete "term:foo"      Yes (affects Doc A)
1002     Add Doc B              Yes (if committed ≥ 1002)
1003     Delete "term:bar"      Yes (does NOT affect Doc A or B)
1004     Commit                 ← All ops ≤ 1004 now visible
```

**Sources:** [src/lib.rs:295-303](), [src/indexer/stamper.rs](), [src/indexer/index_writer.rs:91-92]()

---

## Write and Read Path Separation

Tantivy's architecture enforces strict separation between write and read paths, preventing readers from blocking writers and vice versa.

| Aspect | Write Path | Read Path |
|--------|------------|-----------|
| **Concurrency** | Single-threaded coordination via `SegmentUpdater` | Highly concurrent, lock-free |
| **Entry Point** | `IndexWriter` | `IndexReader` → `Searcher` |
| **Lock Mechanism** | Exclusive `DirectoryLock` | Reference counting (`Arc`) |
| **Segment State** | Modifies uncommitted segments | Reads committed segments |
| **Visibility** | Changes visible after `commit()` | Immutable snapshots |
| **Thread Safety** | Internally synchronized | `Send + Sync` |

### Write Path Components

```mermaid
graph TB
    subgraph "Write Path (Exclusive)"
        IW["IndexWriter<br/>(Exclusive Lock)"]
        Workers["Worker Threads<br/>(Parallel Indexing)"]
        SW["SegmentWriter<br/>(Per Thread)"]
        SU["SegmentUpdater<br/>(Single Thread)"]
        SM["SegmentManager"]
        MP["MergePolicy"]
        Merger["IndexMerger<br/>(Merge Threads)"]
    end
    
    IW --> Workers
    Workers --> SW
    SW --> SU
    SU --> SM
    SU --> MP
    MP --> Merger
    Merger --> SU
```

### Read Path Components

```mermaid
graph TB
    subgraph "Read Path (Shared)"
        IR["IndexReader<br/>(Arc-wrapped)"]
        S1["Searcher 1<br/>(Arc-wrapped)"]
        S2["Searcher 2<br/>(Arc-wrapped)"]
        SN["Searcher N<br/>(Arc-wrapped)"]
    end
    
    subgraph "Per Searcher"
        SR["SegmentReader<br/>(Immutable)"]
        InvIdx["InvertedIndex"]
        FF["FastFields"]
        Store["DocStore"]
    end
    
    IR --> S1
    IR --> S2
    IR --> SN
    
    S1 --> SR
    SR --> InvIdx
    SR --> FF
    SR --> Store
```

**Sources:** [src/lib.rs:107-148](), [src/indexer/index_writer.rs:65-93](), [src/core/searcher.rs:64-71]()

---

## Directory Lock and Lifecycle

The `IndexWriter` acquires a `DirectoryLock` on creation, preventing multiple writers. The lock is released when the `IndexWriter` is dropped, allowing a new writer to be created.

```mermaid
stateDiagram-v2
    [*] --> Unlocked: Index exists
    Unlocked --> Locked: IndexWriter::new()
    Locked --> Unlocked: IndexWriter dropped
    Locked --> [*]: Error/Panic
    
    note right of Locked
        Only one IndexWriter
        can exist at a time
    end note
    
    note right of Unlocked
        Multiple readers
        can exist concurrently
    end note
```

### Lock Files

- **`INDEX_WRITER_LOCK`:** Prevents concurrent `IndexWriter` instances
- **`META_LOCK`:** Used during `meta.json` write operations (short-lived)

**Sources:** [src/indexer/index_writer.rs:72-74](), [src/indexer/index_writer.rs:266-340]()

---

## Rollback Mechanism

The `IndexWriter::rollback()` method discards all uncommitted changes and reverts to the last committed state. This is implemented by killing the current `IndexWriter` and creating a new one.

```mermaid
sequenceDiagram
    participant Client
    participant IW as IndexWriter
    participant SU as SegmentUpdater
    participant Lock as DirectoryLock
    
    Client->>IW: add_document(doc1)
    Client->>IW: add_document(doc2)
    
    Note over Client,IW: Changes not yet committed
    
    Client->>IW: rollback()
    IW->>SU: kill()
    IW->>Lock: take lock
    IW->>IW: Create new IndexWriter
    IW->>IW: Drain document channel
    
    IW-->>Client: committed_opstamp
    
    Note over Client,IW: All uncommitted changes discarded
```

**Sources:** [src/indexer/index_writer.rs:556-595]()

---

## Summary

Tantivy's core architecture achieves high-performance concurrent search and indexing through:

1. **Exclusive Writer:** Single `IndexWriter` with `DirectoryLock` eliminates write-write conflicts
2. **Immutable Readers:** `Searcher` snapshots provide lock-free, thread-safe reads
3. **Opstamp Ordering:** Monotonic `Opstamp` values establish total ordering across operations
4. **SearcherGeneration:** Precise tracking enables efficient caching and warming
5. **Commit Atomicity:** Atomic `meta.json` writes ensure crash consistency
6. **Path Separation:** Independent write and read paths prevent mutual blocking

This design allows Tantivy to support thousands of concurrent searches while continuously indexing new documents, with readers never blocking writers and vice versa.

**Sources:** [src/lib.rs:107-148](), [src/indexer/index_writer.rs:65-93](), [src/core/searcher.rs:15-71](), [src/indexer/segment_updater.rs:253-270]()

---

# Page: Indexing System

# Indexing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.toml](Cargo.toml)
- [src/indexer/delete_queue.rs](src/indexer/delete_queue.rs)
- [src/indexer/index_writer.rs](src/indexer/index_writer.rs)
- [src/indexer/merge_policy.rs](src/indexer/merge_policy.rs)
- [src/indexer/mod.rs](src/indexer/mod.rs)
- [src/indexer/segment_entry.rs](src/indexer/segment_entry.rs)
- [src/indexer/segment_manager.rs](src/indexer/segment_manager.rs)
- [src/indexer/segment_register.rs](src/indexer/segment_register.rs)
- [src/indexer/segment_updater.rs](src/indexer/segment_updater.rs)
- [src/lib.rs](src/lib.rs)

</details>



## Purpose and Scope

This document provides an overview of Tantivy's indexing pipeline, covering how documents flow from the `IndexWriter` entry point through parallel worker threads to persistent segments on disk. It describes the role of the `SegmentUpdater` in coordinating segment lifecycle operations and the progression of segments from creation through merging.

For detailed information about:
- Internal segment construction mechanics, see [Segment Writer and Index Construction](#3.1)
- Merge policies and merge execution, see [Segment Merging and Management](#3.2)
- Delete operation handling, see [Delete Operations](#3.3)
- Query execution across segments, see [Query System](#5)
- Storage layer details, see [Storage System](#8)

---

## Architecture Overview

The indexing system is designed around a multi-threaded producer-consumer architecture where a single `IndexWriter` distributes documents to multiple worker threads, each building independent segments in parallel. A single-threaded `SegmentUpdater` coordinates segment lifecycle operations to ensure consistency.

**High-Level Indexing Architecture**

```mermaid
graph TB
    Client["Client Code"]
    IW["IndexWriter<br/>(Main Thread)"]
    Channel["crossbeam_channel<br/>Bounded Queue<br/>(10,000 docs)"]
    
    subgraph "Worker Threads (Parallel)"
        W1["Worker 1"]
        W2["Worker 2"]
        WN["Worker N"]
    end
    
    subgraph "Per-Worker State"
        SW1["SegmentWriter 1<br/>(Memory Buffer)"]
        SW2["SegmentWriter 2<br/>(Memory Buffer)"]
        SWN["SegmentWriter N<br/>(Memory Buffer)"]
    end
    
    subgraph "Coordination (Single Thread)"
        SU["SegmentUpdater<br/>(Coordination)"]
        SM["SegmentManager<br/>(State Tracking)"]
    end
    
    subgraph "Persistence"
        UncommittedSegs["Uncommitted Segments<br/>(On Disk)"]
        CommittedSegs["Committed Segments<br/>(meta.json)"]
    end
    
    Client --> |"add_document()"| IW
    IW --> |"send"| Channel
    Channel --> W1
    Channel --> W2
    Channel --> WN
    
    W1 --> |"uses"| SW1
    W2 --> |"uses"| SW2
    WN --> |"uses"| SWN
    
    SW1 --> |"finalize()<br/>(memory full)"| UncommittedSegs
    SW2 --> |"finalize()"| UncommittedSegs
    SWN --> |"finalize()"| UncommittedSegs
    
    UncommittedSegs --> |"schedule_add_segment()"| SU
    SU --> |"manages"| SM
    SU --> |"commit()<br/>persist"| CommittedSegs
    SU --> |"consider_merge_options()"| SU
    
    CommittedSegs -.-> |"merge"| CommittedSegs
```

Sources: [src/indexer/index_writer.rs:1-800](), [src/indexer/segment_updater.rs:1-100](), [src/indexer/segment_manager.rs:1-80]()

---

## IndexWriter: Entry Point

The `IndexWriter` is the primary entry point for all indexing operations. It holds an exclusive write lock on the index and manages the indexing pipeline.

### Key Components

| Component | Type | Purpose |
|-----------|------|---------|
| `operation_sender` | `AddBatchSender<D>` | Sends documents to worker threads |
| `workers_join_handle` | `Vec<JoinHandle>` | Tracks worker thread handles |
| `segment_updater` | `SegmentUpdater` | Coordinates segment lifecycle |
| `delete_queue` | `DeleteQueue` | Broadcasts delete operations |
| `stamper` | `Stamper` | Generates monotonic opstamps |
| `_directory_lock` | `DirectoryLock` | Ensures exclusive write access |

### Configuration Options

The `IndexWriterOptions` struct controls indexing behavior:

```rust
IndexWriterOptions {
    memory_budget_per_thread: usize,  // Default: 15MB minimum
    num_worker_threads: usize,        // Default: 1
    num_merge_threads: usize,         // Default: 4
}
```

**Memory Management:**
- `MEMORY_BUDGET_NUM_BYTES_MIN = 15,000,000` bytes per thread
- `MARGIN_IN_BYTES = 1,000,000` bytes safety margin
- When buffer reaches `memory_budget - MARGIN_IN_BYTES`, segment is flushed

**Pipeline Capacity:**
- `PIPELINE_MAX_SIZE_IN_DOCS = 10,000` documents in flight
- Backpressure applied when queue is full

Sources: [src/indexer/index_writer.rs:27-40](), [src/indexer/index_writer.rs:48-63](), [src/indexer/index_writer.rs:265-340]()

---

## Document Indexing Pipeline

Documents flow through the indexing pipeline in several distinct stages, each with specific responsibilities.

**Document Flow Through Indexing Pipeline**

```mermaid
graph TD
    AddDoc["IndexWriter::add_document()"]
    Stamp["Stamper::stamp()<br/>(assign opstamp)"]
    Send["operation_sender.send()"]
    Queue["crossbeam_channel<br/>(bounded queue)"]
    
    subgraph "Worker Thread Loop"
        Receive["document_receiver.iter()"]
        Peek["peek() batch"]
        CreateSeg["index.new_segment()"]
        CreateWriter["SegmentWriter::for_segment()"]
        
        subgraph "Indexing Loop"
            AddToSeg["segment_writer.add_document()"]
            CheckMem["check mem_usage()"]
            MemFull{"memory >= budget?"}
        end
        
        Finalize["segment_writer.finalize()"]
        ApplyDel["apply_deletes()"]
        Schedule["segment_updater<br/>.schedule_add_segment()"]
    end
    
    AddDoc --> Stamp
    Stamp --> |"AddOperation<br/>{opstamp, document}"| Send
    Send --> Queue
    
    Queue --> Receive
    Receive --> Peek
    Peek --> CreateSeg
    CreateSeg --> CreateWriter
    
    CreateWriter --> AddToSeg
    AddToSeg --> CheckMem
    CheckMem --> MemFull
    MemFull --> |"No"| AddToSeg
    MemFull --> |"Yes"| Finalize
    
    Finalize --> |"Vec<Opstamp>"| ApplyDel
    ApplyDel --> |"SegmentEntry"| Schedule
    Schedule --> |"loop"| Receive
```

Sources: [src/indexer/index_writer.rs:720-731](), [src/indexer/index_writer.rs:182-226](), [src/indexer/index_writer.rs:414-462]()

### Pipeline Stages

**1. Document Submission** (`add_document`)
- Client calls `IndexWriter::add_document(doc)` 
- `Stamper` assigns monotonic `Opstamp`
- Creates `AddOperation { opstamp, document }`
- Sends to bounded channel (blocks if full)

**2. Worker Thread Processing** (`index_documents`)
- Worker thread receives batch from channel
- Creates new `Segment` via `index.new_segment()`
- Initializes `SegmentWriter::for_segment(memory_budget, segment)`
- Processes documents until memory budget exceeded

**3. Segment Construction**
- Each `add_document()` call updates in-memory structures
- Memory usage tracked via `segment_writer.mem_usage()`
- When `mem_usage >= memory_budget - MARGIN_IN_BYTES`, triggers finalization

**4. Segment Finalization**
- `segment_writer.finalize()` returns `Vec<Opstamp>` for all documents
- `apply_deletes()` checks delete queue and creates alive bitset if needed
- Creates `SegmentEntry` with metadata, delete cursor, and optional alive bitset

**5. Segment Registration**
- `segment_updater.schedule_add_segment(segment_entry)` queues segment
- `SegmentUpdater` adds to `SegmentManager` as uncommitted
- Triggers `consider_merge_options()` to check if merges needed

Sources: [src/indexer/index_writer.rs:182-226](), [src/indexer/index_writer.rs:229-263]()

---

## Segment Lifecycle States

Segments progress through distinct lifecycle states managed by the `SegmentManager`.

**Segment State Transitions**

```mermaid
stateDiagram-v2
    [*] --> Creating: new_segment()
    Creating --> Uncommitted: finalize() + schedule_add_segment()
    Uncommitted --> Committed: commit()
    Committed --> InMerge: start_merge()
    InMerge --> MergedUncommitted: merge complete
    MergedUncommitted --> Committed: commit()
    Committed --> [*]: garbage_collect()
    
    note right of Creating
        Worker thread building
        segment in memory
    end note
    
    note right of Uncommitted
        Flushed to disk, tracked by
        SegmentManager.uncommitted
    end note
    
    note right of Committed
        Persisted in meta.json,
        visible to searchers
    end note
    
    note right of InMerge
        Being merged with other segments,
        tracked by MergeOperationInventory
    end note
```

### State Details

| State | Location | Searchable | Description |
|-------|----------|------------|-------------|
| **Creating** | Worker thread memory | No | `SegmentWriter` buffering documents |
| **Uncommitted** | Disk + `SegmentRegister.uncommitted` | No | Flushed but not in meta.json |
| **Committed** | Disk + `SegmentRegister.committed` | Yes | Persisted in meta.json |
| **InMerge** | Disk (marked) | Yes | Being merged, excluded from new merges |
| **Deleted** | - | No | Removed after GC |

### State Management Code Entities

The `SegmentManager` maintains two separate `SegmentRegister` instances:

```rust
struct SegmentRegisters {
    uncommitted: SegmentRegister,  // Not in meta.json
    committed: SegmentRegister,     // In meta.json, searchable
}
```

Operations that trigger state transitions:
- `SegmentManager::add_segment()` - adds to uncommitted
- `SegmentManager::commit()` - moves all to committed, clears uncommitted
- `SegmentManager::start_merge()` - marks segments (doesn't move them)
- `SegmentManager::end_merge()` - replaces source segments with merged segment

Sources: [src/indexer/segment_manager.rs:11-44](), [src/indexer/segment_manager.rs:137-144](), [src/indexer/segment_manager.rs:151-178]()

---

## SegmentUpdater: Coordination Hub

The `SegmentUpdater` runs on a dedicated single thread to ensure consistency of all segment lifecycle operations. It coordinates between parallel indexing workers and sequential operations like commits and merges.

### Responsibilities

| Operation | Method | Description |
|-----------|--------|-------------|
| Add Segment | `schedule_add_segment()` | Register new uncommitted segment |
| Commit | `schedule_commit()` | Apply deletes, move to committed, save meta.json |
| Merge | `start_merge()` | Execute merge operation on thread pool |
| GC | `schedule_garbage_collect()` | Remove unreferenced files |
| Policy | `consider_merge_options()` | Check merge policy and schedule merges |

### Threading Model

```mermaid
graph LR
    subgraph "Worker Threads (N threads)"
        W1["Worker 1"]
        W2["Worker 2"]
        WN["Worker N"]
    end
    
    subgraph "SegmentUpdater Thread (1 thread)"
        Pool["ThreadPool<br/>(1 thread)"]
        Queue["Task Queue"]
    end
    
    subgraph "Merge Threads (4 threads default)"
        MT1["Merge Thread 1"]
        MT2["Merge Thread 2"]
        MT3["Merge Thread 3"]
        MT4["Merge Thread 4"]
    end
    
    W1 --> |"schedule_add_segment()"| Queue
    W2 --> |"schedule_add_segment()"| Queue
    WN --> |"schedule_add_segment()"| Queue
    
    Queue --> Pool
    Pool --> |"consider_merge_options()"| Pool
    Pool --> |"start_merge()"| MT1
    Pool --> |"start_merge()"| MT2
    Pool --> |"start_merge()"| MT3
    Pool --> |"start_merge()"| MT4
```

**Single-Threaded Execution Guarantee:**
- All state changes processed serially on `SegmentUpdater` thread
- Prevents race conditions in segment state transitions
- Merge execution happens on separate thread pool (CPU-intensive)
- Coordination returns to `SegmentUpdater` thread after merge completes

### Task Scheduling

The `SegmentUpdater` uses `schedule_task()` to queue operations:

```rust
fn schedule_task<T, F>(&self, task: F) -> FutureResult<T>
where F: FnOnce() -> crate::Result<T> + Send + 'static
```

All tasks execute on the single-threaded pool, returning `FutureResult<T>` for async waiting.

Sources: [src/indexer/segment_updater.rs:253-320](), [src/indexer/segment_updater.rs:331-355](), [src/indexer/segment_updater.rs:290-307]()

---

## Commit Process

The commit process makes indexed documents searchable by moving segments from uncommitted to committed state and persisting metadata.

**Commit Sequence**

```mermaid
sequenceDiagram
    participant Client
    participant IndexWriter
    participant Workers
    participant SegmentUpdater
    participant SegmentManager
    participant Directory
    
    Client->>IndexWriter: commit()
    IndexWriter->>IndexWriter: prepare_commit()
    IndexWriter->>IndexWriter: recreate_document_channel()
    Note over IndexWriter: Drop old sender,<br/>create new channel
    
    IndexWriter->>Workers: (channel closed)
    Workers->>Workers: finish current segment
    Workers->>SegmentUpdater: schedule_add_segment()
    Workers-->>IndexWriter: join() complete
    
    IndexWriter->>IndexWriter: add_indexing_worker() × N
    Note over IndexWriter: Restart workers with new channel
    
    IndexWriter->>SegmentUpdater: schedule_commit(opstamp)
    
    SegmentUpdater->>SegmentUpdater: purge_deletes(opstamp)
    Note over SegmentUpdater: Apply pending deletes<br/>to all segments
    
    SegmentUpdater->>SegmentManager: commit(segment_entries)
    Note over SegmentManager: Move uncommitted → committed<br/>Clear uncommitted register
    
    SegmentUpdater->>SegmentUpdater: save_metas(opstamp)
    SegmentUpdater->>Directory: atomic_write(meta.json)
    Directory-->>SegmentUpdater: OK
    
    SegmentUpdater->>SegmentUpdater: garbage_collect_files()
    SegmentUpdater->>SegmentUpdater: consider_merge_options()
    
    SegmentUpdater-->>IndexWriter: Opstamp
    IndexWriter-->>Client: Opstamp
```

### Commit Steps Detail

**1. Prepare Commit** (`prepare_commit`)
- Closes current document channel sender
- Waits for all worker threads to finish current segments
- Restarts workers with fresh channel
- Returns `PreparedCommit` object

**2. Purge Deletes** (`purge_deletes`)
- Applies all delete operations up to commit opstamp
- Updates each segment's alive bitset
- Writes `.del` files if needed via `advance_deletes()`

**3. Move to Committed** (`SegmentManager::commit`)
- Clears both uncommitted and committed registers
- Adds all segment entries to committed register
- Atomic state transition

**4. Persist Metadata** (`save_metas`)
- Serializes `IndexMeta` to JSON
- Calls `directory.atomic_write(META_FILEPATH, buffer)`
- Ensures atomic update of meta.json

**5. Post-Commit** 
- Triggers garbage collection of unreferenced files
- Checks merge policy for merge opportunities

Sources: [src/indexer/index_writer.rs:618-649](), [src/indexer/index_writer.rs:664-666](), [src/indexer/segment_updater.rs:441-455](), [src/indexer/segment_updater.rs:383-419]()

---

## Opstamp Ordering

Opstamps provide total ordering of all index operations (adds and deletes) to ensure consistency.

### Stamper Mechanism

The `Stamper` wraps an `Arc<AtomicU64>` to provide thread-safe monotonic stamp generation:

```rust
pub struct Stamper(Arc<AtomicU64>);

impl Stamper {
    pub fn stamp(&self) -> Opstamp {
        self.0.fetch_add(1u64, Ordering::SeqCst)
    }
    
    pub fn stamps(&self, n: u64) -> Range<Opstamp> {
        let start = self.0.fetch_add(n, Ordering::SeqCst);
        Range { start, end: start + n }
    }
}
```

### Operation Ordering Rules

| Rule | Implication |
|------|-------------|
| **Monotonic** | Opstamps never decrease |
| **Atomic** | Each operation gets unique opstamp |
| **Ordering** | Operations visible in opstamp order |
| **Delete Semantics** | Delete with opstamp N only affects docs with opstamp < N |

### Usage in Indexing

**Single Document:**
```rust
pub fn add_document(&self, document: D) -> crate::Result<Opstamp> {
    let opstamp = self.stamper.stamp();
    self.send_add_documents_batch(smallvec![AddOperation { opstamp, document }])
}
```

**Batch Operations:**
```rust
pub fn run<I>(&self, user_operations: I) -> crate::Result<Opstamp>
where I: IntoIterator<Item = UserOperation<D>>
{
    let count = user_operations_it.len() as u64;
    let (batch_opstamp, stamps) = self.get_batch_opstamps(count);
    // Assigns contiguous opstamps to all operations in batch
    for (user_op, opstamp) in user_operations_it.zip(stamps) { ... }
}
```

**Delete Operations:**
- Deletes also receive opstamps from same stamper
- Delete with opstamp N affects documents with opstamp < N
- Ensures causal consistency across adds and deletes

Sources: [src/indexer/stamper.rs:1-39](), [src/indexer/index_writer.rs:720-731](), [src/indexer/index_writer.rs:762-796]()

---

## Merge Integration

While detailed merge mechanics are covered in [Segment Merging and Management](#3.2), the indexing system integrates merge operations at key points.

### Merge Trigger Points

```mermaid
graph TD
    AddSeg["schedule_add_segment()"]
    Commit["schedule_commit()"]
    Consider["consider_merge_options()"]
    GetPolicy["get_merge_policy()"]
    Compute["MergePolicy::compute_merge_candidates()"]
    HasCandidates{"candidates?"}
    StartMerge["start_merge()"]
    MergePool["merge_thread_pool.spawn()"]
    
    AddSeg --> Consider
    Commit --> Consider
    Consider --> GetPolicy
    GetPolicy --> Compute
    Compute --> HasCandidates
    HasCandidates --> |"Yes"| StartMerge
    HasCandidates --> |"No"| Consider
    StartMerge --> MergePool
```

**When Merges Are Considered:**
1. After adding new segment (`schedule_add_segment`)
2. After commit (`schedule_commit`)
3. Merge policy evaluates current segment state
4. If candidates found, merge scheduled on thread pool

**Merge Isolation:**
- Segments in merge tracked by `MergeOperationInventory`
- `SegmentManager::get_mergeable_segments()` excludes in-merge segments
- Prevents conflicting concurrent merges

Sources: [src/indexer/segment_updater.rs:494-542](), [src/indexer/merge_operation.rs:1-78](), [src/indexer/segment_manager.rs:79-92]()

---

## Error Handling and Cleanup

The indexing system includes mechanisms for handling failures and ensuring cleanup.

### Worker Thread Failures

**IndexWriterStatus Bomb Pattern:**
- Each worker holds an `IndexWriterBomb` 
- If worker panics or exits unexpectedly, bomb not defused
- Kills the operation receiver, preventing further indexing
- Forces users to recreate `IndexWriter`

```rust
let index_writer_bomb = self.index_writer_status.create_bomb();
// ... worker operations ...
index_writer_bomb.defuse();  // Only if successful
```

### Rollback

The `rollback()` operation reverts to last committed state:

1. Kills current `SegmentUpdater` (marks as not alive)
2. Takes `DirectoryLock` from old writer
3. Creates fresh `IndexWriter` with same lock
4. Reverts `Stamper` to `committed_opstamp`
5. Old writer dropped, channels drained

### Resource Cleanup

**Segment Resource Tracking:**
- Uncommitted segments tracked until commit or rollback
- Inventory system via `TrackedObject` and `Inventory`
- Automatic cleanup when `SegmentEntry` dropped

**File Garbage Collection:**
- `schedule_garbage_collect()` removes unreferenced files
- Lists all files from `SegmentMeta` of committed segments
- Deletes files not in current meta.json
- Uses `ManagedDirectory` for safe deletion

Sources: [src/indexer/index_writer.rs:564-595](), [src/indexer/segment_updater.rs:421-439](), [src/indexer/index_writer_status.rs:1-100]()

---

## Configuration and Tuning

Key configuration parameters affect indexing performance and resource usage.

### Memory Configuration

| Parameter | Default | Range | Impact |
|-----------|---------|-------|--------|
| `memory_budget_per_thread` | 15 MB | 15 MB - 4 GB | Segment size, flush frequency |
| `num_worker_threads` | 1 | 1-8 | Indexing throughput, segment count |
| `num_merge_threads` | 4 | 1+ | Merge throughput |

**Memory Budget Calculation:**
- Total memory = `memory_budget_per_thread × num_worker_threads`
- Higher budget = larger segments, fewer files, less frequent flushes
- Lower budget = smaller segments, more files, more frequent flushes

### Thread Configuration

**Worker Threads:**
- More workers = higher indexing throughput
- More workers = more concurrent segments
- Trade-off: more segments require more merges

**Merge Threads:**
- Independent of worker threads
- CPU-intensive operations
- Usually set to number of CPU cores

### Pipeline Configuration

**Document Queue:**
- Fixed at `PIPELINE_MAX_SIZE_IN_DOCS = 10,000`
- Provides backpressure when workers fall behind
- Prevents unbounded memory growth

Sources: [src/indexer/index_writer.rs:27-36](), [src/indexer/index_writer.rs:48-63](), [src/indexer/index_writer.rs:285-301]()

---

# Page: IndexWriter and Lifecycle Management

# IndexWriter and Lifecycle Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.toml](Cargo.toml)
- [src/indexer/delete_queue.rs](src/indexer/delete_queue.rs)
- [src/indexer/index_writer.rs](src/indexer/index_writer.rs)
- [src/indexer/merge_policy.rs](src/indexer/merge_policy.rs)
- [src/indexer/mod.rs](src/indexer/mod.rs)
- [src/indexer/segment_entry.rs](src/indexer/segment_entry.rs)
- [src/indexer/segment_manager.rs](src/indexer/segment_manager.rs)
- [src/indexer/segment_register.rs](src/indexer/segment_register.rs)
- [src/indexer/segment_updater.rs](src/indexer/segment_updater.rs)
- [src/lib.rs](src/lib.rs)

</details>



This page covers the `IndexWriter` component, which is the primary interface for adding documents to a Tantivy index. It explains how `IndexWriter` coordinates with `SegmentUpdater`, `SegmentManager`, and worker threads to manage the lifecycle of segments from creation through commit, making them searchable. 

For details on how individual segments are written and serialized, see [SegmentWriter and Field Processing](#3.2). For information about merging segments, see [Segment Merging](#3.3). For delete operation handling, see [Delete Operations](#3.4).

## IndexWriter Structure

`IndexWriter` is the user-facing API for indexing operations. It manages a pool of worker threads, each with its own `SegmentWriter`, and coordinates with `SegmentUpdater` to transition segments through their lifecycle states.

### Core Components

```mermaid
graph TB
    IW["IndexWriter"]
    IWS["IndexWriterStatus"]
    SU["SegmentUpdater"]
    SM["SegmentManager"]
    DQ["DeleteQueue"]
    ST["Stamper"]
    
    IW --> IWS
    IW --> SU
    IW --> DQ
    IW --> ST
    SU --> SM
    
    subgraph "Worker Threads"
        WT1["Worker Thread 1<br/>SegmentWriter"]
        WT2["Worker Thread 2<br/>SegmentWriter"]
        WTN["Worker Thread N<br/>SegmentWriter"]
    end
    
    IW -.spawns.-> WT1
    IW -.spawns.-> WT2
    IW -.spawns.-> WTN
    
    subgraph "Communication"
        Chan["crossbeam_channel<br/>AddBatch<D>"]
    end
    
    IW --> Chan
    Chan --> WT1
    Chan --> WT2
    Chan --> WTN
```

**Sources:** [src/indexer/index_writer.rs:71-93]()

| Component | Purpose | Key Responsibilities |
|-----------|---------|---------------------|
| `IndexWriter` | Main indexing API | Accepts documents, assigns opstamps, coordinates workers |
| `IndexWriterStatus` | Channel management | Holds receiver for document batches |
| `SegmentUpdater` | State coordinator | Manages segment state transitions, schedules merges |
| `SegmentManager` | State tracking | Maintains committed/uncommitted segment registries |
| `DeleteQueue` | Delete operations | Queue of pending delete operations with opstamps |
| `Stamper` | Opstamp generation | Generates monotonic opstamps for operations |

**Sources:** [src/indexer/index_writer.rs:71-93](), [src/indexer/segment_updater.rs:253-270]()

### IndexWriter Configuration

`IndexWriterOptions` controls the behavior and resource allocation for indexing:

```mermaid
graph LR
    IWO["IndexWriterOptions"]
    
    IWO --> MBT["memory_budget_per_thread<br/>default: 15MB<br/>min: 15MB<br/>max: ~4GB"]
    IWO --> NWT["num_worker_threads<br/>default: 1<br/>max: 8"]
    IWO --> NMT["num_merge_threads<br/>default: 4"]
```

**Sources:** [src/indexer/index_writer.rs:48-63]()

The memory budget per thread determines when a `SegmentWriter` finalizes its in-memory segment to disk. Constants define bounds:

- `MEMORY_BUDGET_NUM_BYTES_MIN`: 15MB minimum (baseline is ~12MB)
- `MEMORY_BUDGET_NUM_BYTES_MAX`: ~4GB maximum
- `MARGIN_IN_BYTES`: 1MB margin before finalization
- `MAX_NUM_THREAD`: 8 maximum worker threads
- `PIPELINE_MAX_SIZE_IN_DOCS`: 10,000 documents max in queue

**Sources:** [src/indexer/index_writer.rs:27-40]()

## Segment Lifecycle States

Segments transition through distinct states from creation to becoming searchable. The `SegmentManager` maintains two separate registries to track these states.

### State Diagram

```mermaid
stateDiagram-v2
    [*] --> InMemory: SegmentWriter creates
    InMemory --> Uncommitted: finalize() writes to disk
    
    state Uncommitted {
        [*] --> Tracked: SegmentUpdater.schedule_add_segment
        Tracked --> DeletesApplied: advance_deletes()
    }
    
    Uncommitted --> Committed: IndexWriter.commit()
    
    state Committed {
        [*] --> Searchable: meta.json updated
        Searchable --> Searchable: IndexReader reloads
    }
    
    Committed --> [*]: GC after merge
    
    note right of Uncommitted
        Tracked by SegmentManager
        in uncommitted registry
    end note
    
    note right of Committed
        Tracked by SegmentManager
        in committed registry
        Visible to readers
    end note
```

**Sources:** [src/indexer/segment_manager.rs:11-22](), [src/indexer/index_writer.rs:182-226]()

### SegmentEntry State

A `SegmentEntry` represents a segment at a specific point in its lifecycle:

| Field | Type | Purpose |
|-------|------|---------|
| `meta` | `SegmentMeta` | Segment metadata (id, num_docs, delete info) |
| `alive_bitset` | `Option<BitSet>` | Transient delete bitset for uncommitted deletes |
| `delete_cursor` | `DeleteCursor` | Position in delete queue for this segment |

**Sources:** [src/indexer/segment_entry.rs:8-21]()

The `alive_bitset` tracks documents deleted since the segment was finalized but not yet written to a `.del` file. The `delete_cursor` marks which delete operations have been applied.

## SegmentManager Architecture

`SegmentManager` maintains two `SegmentRegister` instances to track segment states:

```mermaid
graph TB
    SM["SegmentManager"]
    
    subgraph "RwLock&lt;SegmentRegisters&gt;"
        SR["SegmentRegisters"]
        UC["uncommitted: SegmentRegister"]
        CM["committed: SegmentRegister"]
        
        SR --> UC
        SR --> CM
    end
    
    SM --> SR
    
    UC --> USE1["SegmentEntry"]
    UC --> USE2["SegmentEntry"]
    
    CM --> CSE1["SegmentEntry"]
    CM --> CSE2["SegmentEntry"]
    CM --> CSE3["SegmentEntry"]
    
    style UC fill:#ffe1e1
    style CM fill:#e1ffe1
```

**Sources:** [src/indexer/segment_manager.rs:11-53]()

### Key Operations

| Method | Purpose | Behavior |
|--------|---------|----------|
| `add_segment()` | Add new segment | Adds to `uncommitted` registry |
| `commit()` | Commit segments | Clears both registries, moves all to `committed` |
| `start_merge()` | Begin merge | Validates segments are in same state, returns entries |
| `end_merge()` | Complete merge | Removes source segments, adds merged segment |
| `segment_entries()` | Get all segments | Returns uncommitted + committed entries |
| `committed_segment_metas()` | Get committed | Returns only committed segment metadata |

**Sources:** [src/indexer/segment_manager.rs:78-221]()

The `SegmentManager` uses `RwLock` for thread-safe access. All state transitions happen atomically within lock guards.

## SegmentUpdater Coordination

`SegmentUpdater` is the central coordinator for segment lifecycle operations. It runs on a dedicated single-threaded pool to serialize state changes.

### Component Structure

```mermaid
graph TB
    SU["SegmentUpdater<br/>(Arc wrapper)"]
    ISU["InnerSegmentUpdater"]
    
    SU --> ISU
    
    ISU --> AIM["active_index_meta<br/>RwLock&lt;Arc&lt;IndexMeta&gt;&gt;"]
    ISU --> Pool["pool: ThreadPool<br/>(1 thread)"]
    ISU --> MTP["merge_thread_pool<br/>ThreadPool<br/>(N threads)"]
    ISU --> SM["segment_manager<br/>SegmentManager"]
    ISU --> MP["merge_policy<br/>RwLock&lt;Arc&lt;dyn MergePolicy&gt;&gt;"]
    ISU --> Index["index: Index"]
    ISU --> Stamper["stamper: Stamper"]
    ISU --> MergeOps["merge_operations<br/>MergeOperationInventory"]
```

**Sources:** [src/indexer/segment_updater.rs:253-270]()

### Task Scheduling

`SegmentUpdater` schedules all operations through its single-threaded pool to ensure serialized execution:

```mermaid
sequenceDiagram
    participant Client
    participant SU as SegmentUpdater
    participant Pool as ThreadPool(1)
    participant Task
    
    Client->>SU: schedule_task(task)
    SU->>SU: Check is_alive()
    SU->>Pool: spawn(task)
    SU-->>Client: FutureResult<T>
    
    Pool->>Task: execute()
    Task->>Task: perform operation
    Task->>Client: send(result) via FutureResult
```

**Sources:** [src/indexer/segment_updater.rs:331-346]()

Key scheduled operations include:
- `schedule_add_segment()`: Add newly finalized segment
- `schedule_commit()`: Commit and apply deletes
- `schedule_garbage_collect()`: Remove unused files
- `start_merge()`: Initiate merge (on merge thread pool)

**Sources:** [src/indexer/segment_updater.rs:348-490]()

## Commit Process

The commit process transitions uncommitted segments to committed state and makes them searchable by atomically updating `meta.json`.

### Commit Flow

```mermaid
sequenceDiagram
    participant User
    participant IW as IndexWriter
    participant PC as PreparedCommit
    participant SU as SegmentUpdater
    participant SM as SegmentManager
    participant Dir as Directory
    
    User->>IW: commit()
    IW->>IW: prepare_commit()
    IW->>IW: recreate_document_channel()
    IW->>IW: join worker threads
    IW->>IW: restart workers
    IW->>PC: PreparedCommit::new()
    IW->>PC: commit()
    
    PC->>SU: schedule_commit(opstamp)
    
    SU->>SU: purge_deletes(opstamp)
    Note over SU: Apply all deletes up to opstamp<br/>to each segment
    
    SU->>SM: commit(segment_entries)
    Note over SM: Move all segments from<br/>uncommitted to committed
    
    SU->>SU: save_metas(opstamp, payload)
    SU->>Dir: atomic_write(meta.json)
    
    SU->>SU: garbage_collect_files()
    SU->>SU: consider_merge_options()
    
    SU-->>PC: FutureResult<Opstamp>
    PC-->>User: Opstamp
```

**Sources:** [src/indexer/index_writer.rs:618-666](), [src/indexer/segment_updater.rs:441-455](), [src/indexer/prepared_commit.rs]()

### Preparing a Commit

The `prepare_commit()` method ensures all pending documents are indexed before committing:

1. **Recreate channel**: Drop old `operation_sender`, create new channel
2. **Join workers**: Wait for all worker threads to finish current segments
3. **Restart workers**: Spawn new worker threads for next batch
4. **Stamp commit**: Assign final commit opstamp

**Sources:** [src/indexer/index_writer.rs:618-649]()

### Applying Deletes

The `purge_deletes()` method applies delete operations to segments:

```rust
// Conceptual flow from advance_deletes() and compute_deleted_bitset()
fn advance_deletes(segment, segment_entry, target_opstamp) {
    // 1. Load or create alive bitset
    let mut alive_bitset = segment_entry.alive_bitset()
        .cloned()
        .unwrap_or_else(|| BitSet::with_max_value_and_full(max_doc));
    
    // 2. Process delete operations
    while let Some(delete_op) = delete_cursor.get() {
        if delete_op.opstamp > target_opstamp { break; }
        
        // Execute delete query on segment
        delete_op.target.for_each_no_score(segment_reader, |matching_docs| {
            for doc_id in matching_docs {
                if doc_opstamps.is_deleted(doc_id, delete_op.opstamp) {
                    alive_bitset.remove(doc_id);
                }
            }
        });
        delete_cursor.advance();
    }
    
    // 3. Write new .del file if there are new deletes
    if num_deleted_docs > segment.meta().num_deleted_docs() {
        segment.with_delete_meta(num_deleted_docs, target_opstamp);
        write_alive_bitset(&alive_bitset, segment.open_write(SegmentComponent::Delete));
    }
}
```

**Sources:** [src/indexer/index_writer.rs:131-180](), [src/indexer/index_writer.rs:95-123]()

### Atomic Meta Update

The `save_metas()` function atomically updates `meta.json`:

1. **Collect segments**: Get all committed segment metas from `SegmentManager`
2. **Sort segments**: Order by max_doc descending for search efficiency
3. **Create IndexMeta**: Package segments, schema, opstamp, payload
4. **Sync directory**: Ensure filesystem sync
5. **Atomic write**: Use `Directory::atomic_write()` for atomicity
6. **Store local copy**: Update `active_index_meta` in `SegmentUpdater`

**Sources:** [src/indexer/segment_updater.rs:383-419](), [src/indexer/segment_updater.rs:31-53]()

## Worker Thread Architecture

`IndexWriter` spawns multiple worker threads to parallelize document indexing. Each worker processes documents from a shared bounded channel.

### Thread Spawning

```mermaid
graph TB
    IW["IndexWriter::new()"]
    
    IW --> SW["start_workers()"]
    SW --> AW1["add_indexing_worker() #1"]
    SW --> AW2["add_indexing_worker() #2"]
    SW --> AWN["add_indexing_worker() #N"]
    
    AW1 --> WT1["Worker Thread 1<br/>thrd-tantivy-index0"]
    AW2 --> WT2["Worker Thread 2<br/>thrd-tantivy-index1"]
    AWN --> WTN["Worker Thread N<br/>thrd-tantivy-indexN"]
    
    subgraph "Thread Loop"
        Loop["loop"]
        Peek["Peek at channel"]
        Index["index_documents()"]
        Finalize["SegmentWriter::finalize()"]
        
        Loop --> Peek
        Peek -->|"has docs"| Index
        Index -->|"memory full"| Finalize
        Finalize --> Peek
        Peek -->|"no docs"| Exit["Exit (commit or shutdown)"]
    end
    
    WT1 --> Loop
```

**Sources:** [src/indexer/index_writer.rs:474-479](), [src/indexer/index_writer.rs:414-462]()

### Document Processing

Each worker thread runs the `index_documents()` function:

```mermaid
sequenceDiagram
    participant Worker
    participant Channel
    participant SW as SegmentWriter
    participant Segment
    participant SU as SegmentUpdater
    
    Worker->>Channel: peek()
    alt has documents
        Worker->>Channel: iterate batches
        loop for each batch
            loop for each doc in batch
                Worker->>SW: add_document(doc)
            end
            Worker->>SW: mem_usage()
            alt memory >= threshold
                Worker->>Worker: break
            end
        end
        
        Worker->>SW: finalize()
        Note over SW: Returns Vec<Opstamp><br/>for doc_id mapping
        
        Worker->>Worker: apply_deletes()
        Note over Worker: Check delete queue,<br/>compute alive_bitset
        
        Worker->>Segment: with_max_doc(max_doc)
        Worker->>SU: schedule_add_segment(entry)
        
    else no documents
        Worker->>Worker: exit thread
    end
```

**Sources:** [src/indexer/index_writer.rs:182-226](), [src/indexer/index_writer.rs:427-457]()

### Memory Threshold

Segments are finalized when memory usage reaches the threshold:

```rust
// From index_documents()
let mem_usage = segment_writer.mem_usage();
if mem_usage >= memory_budget - MARGIN_IN_BYTES {
    info!("Buffer limit reached, flushing segment with maxdoc={}.", 
          segment_writer.max_doc());
    break;
}
```

**Sources:** [src/indexer/index_writer.rs:194-201]()

The `MARGIN_IN_BYTES` (1MB) provides a safety buffer to prevent memory overruns.

## Operation Stamping and Ordering

The `Stamper` generates monotonic `Opstamp` values (u64) for all operations, ensuring total ordering.

### Stamper Operations

| Method | Purpose | Behavior |
|--------|---------|----------|
| `stamp()` | Single opstamp | Returns next opstamp, increments by 1 |
| `stamps(n)` | Range of n opstamps | Returns Range<Opstamp> of n consecutive stamps |
| `revert(opstamp)` | Rollback | Sets next opstamp to given value |

**Sources:** [src/indexer/stamper.rs]()

### Operation Batching

The `run()` method allows atomic batches of operations:

```rust
// From IndexWriter::run()
let (batch_opstamp, stamps) = self.get_batch_opstamps(count);

for (user_op, opstamp) in user_operations_it.zip(stamps) {
    match user_op {
        UserOperation::Delete(term) => {
            // Create delete operation with opstamp
            let delete_operation = DeleteOperation { opstamp, target: weight };
            self.delete_queue.push(delete_operation);
        }
        UserOperation::Add(document) => {
            // Create add operation with opstamp
            let add_operation = AddOperation { opstamp, document };
            adds.push(add_operation);
        }
    }
}
```

**Sources:** [src/indexer/index_writer.rs:762-796]()

Each operation in a batch receives consecutive opstamps, with the batch itself receiving one additional opstamp. This ensures the batch is atomic with respect to the index state.

### Delete Queue Integration

Delete operations are pushed to the `DeleteQueue` with their opstamps:

```mermaid
graph LR
    IW["IndexWriter"]
    DQ["DeleteQueue"]
    DC1["DeleteCursor 1"]
    DC2["DeleteCursor 2"]
    DCN["DeleteCursor N"]
    
    IW -->|"push(DeleteOperation)"| DQ
    DQ -.cursor.-> DC1
    DQ -.cursor.-> DC2
    DQ -.cursor.-> DCN
    
    DC1 -.reads.-> DQ
    DC2 -.reads.-> DQ
    DCN -.reads.-> DQ
```

Each `DeleteCursor` independently tracks its position in the queue, allowing different segments to apply deletes at different rates.

**Sources:** [src/indexer/delete_queue.rs](), [src/indexer/index_writer.rs:698-707]()

## Rollback and Error Handling

`IndexWriter` supports rollback to cancel uncommitted changes.

### Rollback Process

```mermaid
sequenceDiagram
    participant User
    participant IW as IndexWriter
    participant SU as SegmentUpdater
    participant DL as DirectoryLock
    
    User->>IW: rollback()
    IW->>IW: Get committed_opstamp
    IW->>SU: kill()
    Note over SU: Mark as not alive,<br/>future operations fail
    
    IW->>DL: take() lock
    IW->>IW: IndexWriter::new(lock)
    Note over IW: Create fresh IndexWriter<br/>from index state on disk
    
    IW->>IW: Replace self with new writer
    Note over IW: Drop old channels,<br/>workers will terminate
    
    IW-->>User: committed_opstamp
```

**Sources:** [src/indexer/index_writer.rs:564-595]()

The rollback:
1. Kills the `SegmentUpdater` to prevent new operations
2. Takes the directory lock
3. Creates a fresh `IndexWriter` from disk state
4. Replaces itself with the new writer
5. Old worker threads drain the channel and exit

### Error Propagation

Worker threads communicate errors through the `IndexWriterStatus`:

```rust
// Conceptual flow
let index_writer_bomb = self.index_writer_status.create_bomb();

// In worker thread:
match index_documents(...) {
    Ok(_) => {
        index_writer_bomb.defuse(); // Success
        Ok(())
    }
    Err(e) => {
        // Bomb not defused, will trigger error state
        Err(e)
    }
}
```

**Sources:** [src/indexer/index_writer.rs:416-447](), [src/indexer/index_writer_status.rs]()

If a worker thread encounters an error or panics, subsequent calls to `operation_receiver()` will fail, preventing further indexing.

## Thread Lifecycle and Shutdown

### Normal Shutdown

During commit, worker threads are cleanly shut down:

1. **Close channel**: Drop `operation_sender` by calling `recreate_document_channel()`
2. **Workers detect closure**: No more documents available, peek returns None
3. **Workers exit**: Defuse bomb, return Ok(())
4. **Main thread joins**: Wait for all worker JoinHandles

**Sources:** [src/indexer/index_writer.rs:549-554](), [src/indexer/index_writer.rs:635-643]()

### Complete Shutdown

The `wait_merging_threads()` method ensures clean shutdown:

```rust
pub fn wait_merging_threads(mut self) -> crate::Result<()> {
    // Drop sender to stop workers
    self.drop_sender();
    
    // Join all worker threads
    for join_handle in self.workers_join_handle {
        join_handle.join()
            .map_err(|_| error_in_index_worker_thread("Worker thread panicked."))?
            .map_err(|_| error_in_index_worker_thread("Worker thread failed."))?;
    }
    
    // Wait for merge threads
    self.segment_updater.wait_merging_thread()
        .map_err(|_| error_in_index_worker_thread("Failed to join merging thread."))
}
```

**Sources:** [src/indexer/index_writer.rs:354-377]()

This ensures:
- All indexing work completes
- All merge operations finish
- Resources are released cleanly

---

# Page: SegmentWriter and Field Processing

# SegmentWriter and Field Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/indexer/segment_writer.rs](src/indexer/segment_writer.rs)
- [src/postings/postings_writer.rs](src/postings/postings_writer.rs)
- [src/query/query_parser/query_parser.rs](src/query/query_parser/query_parser.rs)
- [src/schema/field_entry.rs](src/schema/field_entry.rs)
- [src/schema/field_type.rs](src/schema/field_type.rs)
- [src/schema/mod.rs](src/schema/mod.rs)
- [src/schema/schema.rs](src/schema/schema.rs)
- [src/schema/term.rs](src/schema/term.rs)
- [src/schema/text_options.rs](src/schema/text_options.rs)

</details>



**Purpose**: This page explains how `SegmentWriter` processes documents and routes field values to appropriate indexing subsystems. It covers the document-to-segment transformation, field type-specific processing, memory management, and serialization.

**Scope**: This page focuses on the document processing logic within a single segment writer. For information about segment lifecycle and coordination, see [IndexWriter and Lifecycle Management](#3.1). For details on postings recording mechanics, see [Postings Recording](#3.3). For fast field specifics, see [Fast Fields](#7).

---

## SegmentWriter Architecture

The `SegmentWriter` is the core component responsible for transforming documents into on-disk segment files. It coordinates multiple specialized writers, each handling a different aspect of indexing.

### Core Structure

```mermaid
graph TB
    SW["SegmentWriter"]
    
    SW --> CTX["ctx: IndexingContext<br/>(memory arena + term hash table)"]
    SW --> PFPW["per_field_postings_writers<br/>PerFieldPostingsWriter<br/>(inverted index)"]
    SW --> FFW["fast_field_writers<br/>FastFieldsWriter<br/>(columnar storage)"]
    SW --> FNW["fieldnorms_writer<br/>FieldNormsWriter<br/>(BM25 norms)"]
    SW --> SEGS["segment_serializer<br/>SegmentSerializer<br/>(document store)"]
    SW --> JPW["json_path_writer<br/>JsonPathWriter<br/>(JSON path tracking)"]
    SW --> ANAL["per_field_text_analyzers<br/>Vec<TextAnalyzer><br/>(tokenizers)"]
    SW --> SCHEMA["schema: Schema"]
    SW --> TERMBUF["term_buffer: IndexingTerm"]
    
    style SW fill:#f9f9f9
    style CTX fill:#e8f4f8
    style PFPW fill:#e8f4f8
    style FFW fill:#e8f4f8
    style FNW fill:#e8f4f8
    style SEGS fill:#e8f4f8
```

**Key Components**:

| Component | Type | Purpose |
|-----------|------|---------|
| `ctx` | `IndexingContext` | Memory arena and term hash table for postings data |
| `per_field_postings_writers` | `PerFieldPostingsWriter` | Per-field postings writers for inverted index |
| `fast_field_writers` | `FastFieldsWriter` | Columnar writer for fast field access |
| `fieldnorms_writer` | `FieldNormsWriter` | Stores document length normalization for BM25 |
| `segment_serializer` | `SegmentSerializer` | Manages document store and file writing |
| `json_path_writer` | `JsonPathWriter` | Tracks JSON paths with dot expansion handling |
| `per_field_text_analyzers` | `Vec<TextAnalyzer>` | One tokenizer per field, pre-resolved from schema |
| `term_buffer` | `IndexingTerm` | Reusable buffer for term construction |
| `max_doc` | `DocId` | Current document count in segment |
| `doc_opstamps` | `Vec<Opstamp>` | Operation stamps for each document |

**Sources**: [src/indexer/segment_writer.rs:48-61]()

---

## Initialization and Memory Budget

The `SegmentWriter` is created with a memory budget that controls when segments are flushed to disk.

### Creation Flow

```mermaid
sequenceDiagram
    participant Caller
    participant SW as SegmentWriter
    participant Schema
    participant TokMgr as TokenizerManager
    participant CTX as IndexingContext
    
    Caller->>SW: for_segment(memory_budget, segment)
    SW->>Schema: get field entries
    
    loop for each field
        SW->>Schema: get field type
        alt is text or JSON field
            SW->>TokMgr: get(tokenizer_name)
            TokMgr-->>SW: TextAnalyzer
        end
    end
    
    SW->>SW: compute_initial_table_size(memory_budget)
    Note over SW: Determines hash table capacity<br/>as power of 2, capped at 2^19
    
    SW->>CTX: new(table_size)
    SW->>SW: create per-field writers
    SW-->>Caller: SegmentWriter
```

**Hash Table Sizing**: The memory budget is divided, with approximately 1/3 allocated to the term hash table. The table size is computed as a power of 2 to balance memory usage and rehashing overhead.

```rust
// Simplified logic from compute_initial_table_size
let table_memory_upper_bound = per_thread_memory_budget / 3;
let table_size = (10..20)  // Powers 2^10 to 2^19 (1K to 512K capacity)
    .map(|power| 1 << power)
    .take_while(|capacity| compute_table_memory_size(*capacity) < table_memory_upper_bound)
    .last()
    .ok_or(...)?;
```

**Sources**: [src/indexer/segment_writer.rs:27-41](), [src/indexer/segment_writer.rs:73-119]()

---

## Document Processing Flow

When a document is added, the `SegmentWriter` orchestrates a parallel write to three data structures: inverted index, fast fields, and document store.

```mermaid
graph TB
    DOC["Document"]
    
    DOC --> AD["add_document()"]
    AD --> DOCOP["Store opstamp<br/>in doc_opstamps"]
    
    AD --> IND["index_document()"]
    AD --> FF["fast_field_writers<br/>.add_document()"]
    AD --> STORE["segment_serializer<br/>.get_store_writer()<br/>.store()"]
    
    IND --> GROUP["Group values<br/>by field"]
    GROUP --> ROUTE["Route by<br/>field type"]
    
    ROUTE --> TEXT["Text/String"]
    ROUTE --> NUM["Numeric"]
    ROUTE --> JSON["JSON"]
    ROUTE --> OTHER["Facet/Bytes/IpAddr"]
    
    TEXT --> TOK["Tokenize"]
    TOK --> POST1["PostingsWriter<br/>.index_text()"]
    TEXT --> NORM1["FieldNormsWriter<br/>.record()"]
    
    NUM --> TERM["Create Term"]
    TERM --> POST2["PostingsWriter<br/>.subscribe()"]
    NUM --> NORM2["FieldNormsWriter<br/>.record()"]
    
    JSON --> EXPAND["Expand paths"]
    EXPAND --> RECURSIVE["index_json_value()"]
    RECURSIVE --> POST3["PostingsWriter<br/>.subscribe()"]
    
    OTHER --> POST4["PostingsWriter<br/>.subscribe()"]
    
    style DOC fill:#f9f9f9
    style IND fill:#ffe8e8
    style FF fill:#e8f4e8
    style STORE fill:#e8e8f4
```

**Sources**: [src/indexer/segment_writer.rs:349-361](), [src/indexer/segment_writer.rs:147-344]()

---

## Field Routing by Type

The `index_document()` method contains a large match statement that routes each field type to its appropriate handler. Fields are processed in sorted order by field ID.

### Field Type Processing Table

| Field Type | Tokenization | Term Construction | Position Tracking | Special Handling |
|------------|--------------|-------------------|-------------------|------------------|
| `Str` (text) | Yes, via `TextAnalyzer` | Token text as bytes | Yes, if indexed with positions | Multiple values per field supported |
| `Str` (raw string) | No (raw tokenizer) | String as bytes | No | Used for exact matching |
| `U64` | No | `to_u64().to_be_bytes()` | No (position=0) | FastValue trait |
| `I64` | No | `to_u64().to_be_bytes()` | No (position=0) | Monotonic mapping |
| `F64` | No | `to_u64().to_be_bytes()` | No (position=0) | Monotonic mapping |
| `Bool` | No | `to_u64().to_be_bytes()` | No (position=0) | FastValue trait |
| `Date` | No | Truncated `to_u64().to_be_bytes()` | No (position=0) | Precision: milliseconds |
| `Facet` | Yes, via `FacetTokenizer` | Encoded facet path | No | Hierarchical paths |
| `Bytes` | No | Raw bytes | No (position=0) | Base64 in JSON |
| `JsonObject` | Mixed | Depends on leaf type | Yes for text leaves | Recursive path expansion |
| `IpAddr` | No | IPv6 `to_u128().to_be_bytes()` | No (position=0) | Always IPv6 internally |

**Sources**: [src/indexer/segment_writer.rs:176-341]()

---

## Text Field Processing

Text fields undergo tokenization before indexing, with positions tracked for phrase queries.

### Tokenization Flow

```mermaid
sequenceDiagram
    participant IDoc as index_document()
    participant Analyzer as TextAnalyzer
    participant TokenStream
    participant PW as PostingsWriter
    participant TB as term_buffer
    participant CTX as IndexingContext
    participant FN as FieldNormsWriter
    
    IDoc->>Analyzer: token_stream(text)
    Analyzer-->>TokenStream: BoxTokenStream
    
    IDoc->>PW: index_text(doc_id, token_stream, ...)
    
    loop for each token
        TokenStream->>PW: process(token)
        Note over PW: Skip if token.text.len() > MAX_TOKEN_LEN
        PW->>TB: truncate_value_bytes()
        PW->>TB: append_bytes(token.text)
        PW->>PW: subscribe(doc_id, position, term_buffer, ctx)
        Note over PW: position = indexing_position.end_position<br/>+ token.position
    end
    
    PW->>PW: Update end_position with POSITION_GAP
    
    alt field has fieldnorms
        IDoc->>FN: record(doc_id, field, num_tokens)
    end
```

**Position Calculation**: Token positions are cumulative within a field, with a `POSITION_GAP` (1 token) added between multiple field values to prevent cross-value phrase matches.

**Token Length Limit**: Tokens exceeding `MAX_TOKEN_LEN` are dropped with a warning to prevent excessive memory usage.

**Sources**: [src/indexer/segment_writer.rs:194-221](), [src/postings/postings_writer.rs:127-162]()

### Pre-tokenized Text

Tantivy supports pre-tokenized text where the application provides tokens directly:

```rust
// Field value can be PreTokenizedString
if let Some(tok_str) = value.into_pre_tokenized_text() {
    BoxTokenStream::new(PreTokenizedStream::from(*tok_str.clone()))
}
```

**Sources**: [src/indexer/segment_writer.rs:203-206]()

---

## Numeric and Date Field Processing

Numeric fields (U64, I64, F64, Bool, Date) bypass tokenization and create terms directly from their values.

### Direct Term Subscription

```mermaid
graph LR
    VAL["Field Value<br/>(e.g., u64: 42)"]
    
    VAL --> CONV["Convert to<br/>monotonic u64"]
    CONV --> BYTES["Serialize as<br/>big-endian bytes"]
    BYTES --> TERM["term_buffer.set_u64(val)"]
    
    TERM --> SUB["PostingsWriter<br/>.subscribe(doc_id, 0, term, ctx)"]
    
    SUB --> NORM["FieldNormsWriter<br/>.record(doc_id, field, num_vals)"]
    
    style VAL fill:#f9f9f9
    style SUB fill:#e8f4f8
```

**Monotonic Mapping**: All numeric types are converted to `u64` via monotonic mappings that preserve sort order:
- **U64**: Identity mapping
- **I64**: XOR with `1 << 63` to flip sign bit (makes negative numbers sort before positive)
- **F64**: Special IEEE 754 bit manipulation for correct sorting
- **Bool**: `false = 0`, `true = 1`
- **Date**: Truncated to millisecond precision, then mapped as I64

**Position Zero**: All non-text fields use position 0 since they don't have a concept of token positions.

**Field Norms**: For numeric fields, the fieldnorm value is the count of values (for multi-valued fields).

**Sources**: [src/indexer/segment_writer.rs:223-340](), [src/schema/term.rs:128-191]()

---

## JSON Field Processing

JSON fields require special handling to index nested structures with dynamic paths.

### JSON Path Expansion

```mermaid
graph TB
    JSON["JSON Value<br/>{\"user\":{\"name\":\"alice\"}}"]
    
    JSON --> CHECK["Check expand_dots<br/>option"]
    
    CHECK --> CLEAR["Clear json_path_writer<br/>Clear json_positions_per_path"]
    
    CLEAR --> INDEX["index_json_value(doc_id, value, ...)"]
    
    INDEX --> RECUR["Recursively traverse"]
    
    RECUR --> OBJ["Object"]
    RECUR --> ARR["Array"]
    RECUR --> LEAF["Leaf value"]
    
    OBJ --> PUSH["Push key to path"]
    PUSH --> RECUR
    
    ARR --> IDX["Iterate elements"]
    IDX --> RECUR
    
    LEAF --> PATH["Finalize path<br/>json_path_writer.set_end()"]
    PATH --> TERM["Create term with<br/>field + path + type + value"]
    
    TERM --> TYPEOF{Type?}
    
    TYPEOF --> LEAFTXT["Text"]
    TYPEOF --> LEAFNUM["Number"]
    TYPEOF --> LEAFOTHER["Bool/Null"]
    
    LEAFTXT --> ANALYZE["Tokenize and index"]
    ANALYZE --> POSTXT["PostingsWriter<br/>.index_text()"]
    
    LEAFNUM --> FASTTXT["Convert to fast value"]
    FASTTXT --> POSNUM["PostingsWriter<br/>.subscribe()"]
    
    LEAFOTHER --> POSOTHER["PostingsWriter<br/>.subscribe()"]
    
    style JSON fill:#f9f9f9
    style INDEX fill:#ffe8e8
    style ANALYZE fill:#e8f4e8
```

**Path Encoding**: JSON paths are encoded with a special separator byte (`0x01`) and terminated with `JSON_END_OF_PATH` byte. The term structure for JSON is:
```
[field_id: 4 bytes][Type::Json: 1 byte][path bytes][JSON_END_OF_PATH][value_type: 1 byte][value bytes]
```

**Dot Expansion**: If `expand_dots_enabled` is set, keys like `"k8s.node"` are treated as nested paths `k8s` → `node`. Otherwise, dots must be escaped: `"k8s\.node"`.

**Position Tracking Per Path**: The `json_positions_per_path` map tracks token positions separately for each JSON path, ensuring phrase queries work correctly within nested text fields.

**Sources**: [src/indexer/segment_writer.rs:305-326](), [src/json_utils.rs]() (referenced but not provided)

### Example JSON Indexing

Given document:
```json
{
  "product": {
    "title": "wireless mouse",
    "specs": {
      "weight": 85
    }
  }
}
```

Terms created:
1. `[field_id][j][product.title][END][s][wireless]` (text, position 0)
2. `[field_id][j][product.title][END][s][mouse]` (text, position 1)
3. `[field_id][j][product.specs.weight][END][i][85 as i64]` (numeric)

**Sources**: [src/indexer/segment_writer.rs:576-729]() (test examples)

---

## Memory Management

The `SegmentWriter` tracks memory usage across its components to determine when to flush.

### Memory Usage Calculation

```mermaid
graph LR
    MEM["mem_usage()"]
    
    MEM --> CTX["ctx.mem_usage()<br/>(term hash table + arena)"]
    MEM --> FN["fieldnorms_writer<br/>.mem_usage()"]
    MEM --> FF["fast_field_writers<br/>.mem_usage()"]
    MEM --> STORE["segment_serializer<br/>.mem_usage()"]
    
    CTX --> SUM["Sum"]
    FN --> SUM
    FF --> SUM
    STORE --> SUM
    
    SUM --> CMP["Compare to<br/>memory_budget"]
    CMP --> FLUSH["Flush if exceeded"]
```

**Memory Budget Allocation**:
- **~33%**: Term hash table (computed during initialization)
- **~67%**: Shared between:
  - Memory arena (postings data)
  - Field norms buffer
  - Fast field buffers
  - Document store buffer

**IndexingContext**: The `ctx.mem_usage()` method accounts for:
- Hash table capacity × entry size
- Memory arena allocations (postings lists, positions)

**Sources**: [src/indexer/segment_writer.rs:138-145](), [src/indexer/segment_writer.rs:27-41]()

---

## Serialization Process

When `finalize()` is called (either due to memory pressure or commit), the `SegmentWriter` serializes all in-memory data to disk.

```mermaid
sequenceDiagram
    participant Caller
    participant SW as SegmentWriter
    participant RAW as remap_and_write()
    participant FNS as FieldNormsWriter
    participant SPS as serialize_postings()
    participant FFS as FastFieldsWriter
    participant SS as SegmentSerializer
    participant DIR as Directory
    
    Caller->>SW: finalize()
    SW->>FNS: fill_up_to_max_doc(max_doc)
    Note over FNS: Ensures all doc IDs have norms entries
    
    SW->>RAW: remap_and_write(...)
    
    RAW->>FNS: serialize(fieldnorms_serializer)
    FNS->>DIR: write .fieldnorm file
    
    RAW->>SS: open_read(FieldNorms)
    SS-->>RAW: fieldnorm_data
    RAW->>RAW: FieldNormReaders::open(fieldnorm_data)
    
    Note over RAW: Field norms needed for postings serialization
    
    RAW->>SPS: serialize_postings(ctx, schema, ...)
    
    loop for each field
        SPS->>SPS: sort terms by (field, path, bytes)
        SPS->>SPS: serialize_one_term() per term
        SPS->>DIR: write .idx, .pos, .term files
    end
    
    RAW->>FFS: serialize(fast_field_writer)
    FFS->>DIR: write .fast file
    
    RAW->>SS: close()
    SS->>DIR: finalize .store file
    
    SW-->>Caller: doc_opstamps Vec
```

**Serialization Order**:
1. **Field Norms**: Written first and immediately re-opened for reading (needed by postings serialization)
2. **Postings**: Terms are sorted globally, then serialized per field
3. **Fast Fields**: Columnar data serialized
4. **Store**: Already buffered during indexing, finalized on close

**Term Sorting**: Terms are sorted by `(field, path_id, term_bytes)` to ensure lexicographic order within each field. For JSON fields, `path_id` is an ordered identifier assigned during indexing.

**Sources**: [src/indexer/segment_writer.rs:125-136](), [src/indexer/segment_writer.rs:389-419](), [src/postings/postings_writer.rs:48-95]()

### Postings Serialization Detail

```mermaid
graph TB
    TERMS["term_index HashMap<br/>(unordered)"]
    
    TERMS --> COLLECT["Collect to Vec:<br/>(Field, OrderedPathId, bytes, Addr)"]
    
    COLLECT --> SORT["Sort by<br/>(field, path_id, bytes)"]
    
    SORT --> PART["Partition by field"]
    
    PART --> F1["Field 1 range"]
    PART --> F2["Field 2 range"]
    PART --> FN["Field N range"]
    
    F1 --> SER1["Serialize field 1"]
    F2 --> SER2["Serialize field 2"]
    FN --> SERN["Serialize field N"]
    
    SER1 --> FS1["FieldSerializer<br/>.new_term()<br/>.close_term()"]
    
    FS1 --> FILES[".term file<br/>.idx file<br/>.pos file"]
    
    style TERMS fill:#f9f9f9
    style SORT fill:#ffe8e8
    style FILES fill:#e8f4e8
```

**Path ID Remapping**: For JSON fields, unordered path IDs (assigned during indexing) are remapped to ordered IDs before sorting. This ensures deterministic term ordering across segments.

**Recorder Polymorphism**: The `PostingsWriter` is generic over `Recorder` type (DocIdRecorder, TermFrequencyRecorder, TfAndPositionRecorder), determined by the field's `IndexRecordOption`.

**Sources**: [src/postings/postings_writer.rs:48-95](), [src/postings/postings_writer.rs:182-197]()

---

## SegmentWriter Lifecycle Summary

```mermaid
stateDiagram-v2
    [*] --> Created: for_segment(memory_budget, segment)
    
    Created --> Active: First add_document()
    
    Active --> Active: add_document()<br/>(if mem_usage() < budget)
    
    Active --> Full: add_document()<br/>(if mem_usage() >= budget)
    
    Active --> Finalizing: finalize()
    Full --> Finalizing: finalize()
    
    Finalizing --> Serializing: remap_and_write()
    
    Serializing --> WritingNorms: serialize fieldnorms
    WritingNorms --> WritingPostings: serialize postings
    WritingPostings --> WritingFast: serialize fast fields
    WritingFast --> WritingStore: close store
    
    WritingStore --> [*]: Return doc_opstamps
```

**Sources**: [src/indexer/segment_writer.rs:48-382]()

---

## Integration Points

The `SegmentWriter` is created and managed by the `IndexWriter` (see [IndexWriter and Lifecycle Management](#3.1)) and integrates with several subsystems:

- **PostingsWriter**: Receives term subscriptions and builds in-memory postings. See [Postings Recording](#3.3).
- **FastFieldsWriter**: Builds columnar data structures. See [Fast Field Writing](#7.1).
- **StoreWriter**: Buffers and compresses documents. See [Document Store](#8.2).
- **FieldNormsWriter**: Tracks document lengths for BM25 scoring.
- **Schema**: Provides field metadata and tokenizer configuration. See [Schema and Data Model](#4).

**Sources**: [src/indexer/segment_writer.rs:1-420]()

---

# Page: Postings Recording

# Postings Recording

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/postings/recorder.rs](src/postings/recorder.rs)
- [src/postings/term_info.rs](src/postings/term_info.rs)

</details>



## Purpose and Scope

This document describes the **postings recording** subsystem within Tantivy's indexing pipeline. Postings recording is the process of capturing term occurrence information in memory during document indexing, before serialization to disk. The system uses the `Recorder` trait and its implementations to track different levels of detail depending on field configuration (document IDs only, term frequencies, or full positional information).

For the broader context of how `Recorder` fits into segment writing, see [SegmentWriter and Field Processing](#3.2). For details on how recorded postings are serialized to the `.idx` and `.pos` files on disk, see [Inverted Index Storage](#8.3).

**Sources:** [src/postings/recorder.rs:1-318]()

---

## Overview

During indexing, when a term appears in a document, Tantivy must record this occurrence in memory before eventually writing it to disk. The `Recorder` trait provides a flexible abstraction for capturing different types of posting information based on the field's `TextOptions`:

- **Document IDs only**: When only term presence matters (e.g., exact match filtering)
- **Document IDs + Term Frequencies**: For BM25 scoring without phrase queries
- **Document IDs + Term Frequencies + Positions**: For phrase queries and proximity scoring

Each `Recorder` implementation writes data to a `MemoryArena` using variable-length integer encoding for space efficiency. The recorded data is later serialized via `FieldSerializer` to produce the final inverted index files.

**Sources:** [src/postings/recorder.rs:49-85]()

---

## Architecture Overview

```mermaid
graph TB
    subgraph "Indexing Context"
        SW["SegmentWriter"]
        MA["MemoryArena"]
        TERM["Term"]
    end
    
    subgraph "Recorder Trait"
        REC["Recorder trait<br/>(new_doc, record_position, close_doc)"]
        DID["DocIdRecorder"]
        TF["TermFrequencyRecorder"]
        TFPOS["TfAndPositionRecorder"]
    end
    
    subgraph "Memory Storage"
        STACK["ExpUnrolledLinkedList"]
        ARENA["MemoryArena chunks"]
        VINT["Variable-length encoded data"]
    end
    
    subgraph "Serialization"
        BL["BufferLender"]
        FS["FieldSerializer"]
        IDX[".idx file (postings)"]
        POS[".pos file (positions)"]
    end
    
    subgraph "Metadata"
        TI["TermInfo"]
        DOCFREQ["doc_freq"]
        PRANGES["postings_range"]
        POSRANGES["positions_range"]
    end
    
    SW --> REC
    TERM --> REC
    REC --> DID
    REC --> TF
    REC --> TFPOS
    
    DID --> STACK
    TF --> STACK
    TFPOS --> STACK
    
    STACK --> MA
    MA --> ARENA
    ARENA --> VINT
    
    REC --> BL
    BL --> FS
    FS --> IDX
    FS --> POS
    
    FS --> TI
    TI --> DOCFREQ
    TI --> PRANGES
    TI --> POSRANGES
```

**Diagram: Postings Recording Architecture**

This diagram shows how recorders interact with the memory arena and serialization components.

**Sources:** [src/postings/recorder.rs:1-318](), [src/postings/term_info.rs:1-79]()

---

## The Recorder Trait

The `Recorder` trait defines the interface for capturing term occurrence information during indexing. It is designed to be copy-able and thread-safe for efficient multi-threaded processing.

### Trait Definition

| Method | Purpose |
|--------|---------|
| `current_doc()` | Returns the last document ID recorded |
| `new_doc(doc, arena)` | Begins recording for a new document containing the term |
| `record_position(position, arena)` | Records a term position within the current document |
| `close_doc(arena)` | Finalizes recording for the current document (writes term frequency) |
| `serialize(arena, serializer, buffer_lender)` | Writes accumulated data to the `FieldSerializer` |
| `term_doc_freq()` | Returns the number of documents containing the term (if tracked) |
| `has_term_freq()` | Indicates whether term frequencies are recorded |

**Sources:** [src/postings/recorder.rs:49-85]()

### Trait Bounds

The `Recorder` trait requires implementations to be `Copy + Default + Send + Sync + 'static`. These bounds enable:

- **Copy**: Recorders are lightweight handles to arena-allocated data
- **Default**: New recorders start with clean state
- **Send + Sync**: Recorders can be used across thread boundaries
- **'static**: No lifetime dependencies on external data

**Sources:** [src/postings/recorder.rs:58]()

---

## Memory Management: MemoryArena and ExpUnrolledLinkedList

Recorders store data in a `MemoryArena` using `ExpUnrolledLinkedList` as the underlying storage structure. This design provides efficient append-only operations with minimal fragmentation.

### ExpUnrolledLinkedList

An `ExpUnrolledLinkedList` is a linked list where each node contains an exponentially growing array. This structure offers:

- **Append efficiency**: O(1) amortized writes via `write_u32_vint()`
- **Memory locality**: Data within a node is contiguous
- **Arena allocation**: Nodes are allocated from the `MemoryArena`

Each recorder maintains an `ExpUnrolledLinkedList` handle (which is just a struct with a pointer/index into the arena).

**Sources:** [src/postings/recorder.rs:2](), [src/postings/recorder.rs:89-92]()

### Variable-Length Integer Encoding

All numeric data (document IDs, term frequencies, positions) is encoded using variable-length integers (vint) to minimize memory usage. The `common::read_u32_vint` and `write_u32_vint` functions handle encoding/decoding.

**Sources:** [src/postings/recorder.rs:1](), [src/postings/recorder.rs:104]()

---

## Recorder Implementations

```mermaid
graph LR
    subgraph "DocIdRecorder"
        D1["Field: stack: ExpUnrolledLinkedList"]
        D2["Field: current_doc: DocId"]
        D3["Data format: delta_doc1, delta_doc2, ..."]
    end
    
    subgraph "TermFrequencyRecorder"
        T1["Field: stack: ExpUnrolledLinkedList"]
        T2["Field: current_doc: DocId"]
        T3["Field: current_tf: u32"]
        T4["Field: term_doc_freq: u32"]
        T5["Data format: delta_doc1, tf1, delta_doc2, tf2, ..."]
    end
    
    subgraph "TfAndPositionRecorder"
        P1["Field: stack: ExpUnrolledLinkedList"]
        P2["Field: current_doc: DocId"]
        P3["Field: term_doc_freq: u32"]
        P4["Data format: delta_doc1, pos1+1, pos2+1, ..., 0, delta_doc2, ..."]
    end
```

**Diagram: Recorder Implementation Structures**

**Sources:** [src/postings/recorder.rs:88-272]()

### Comparison Table

| Feature | DocIdRecorder | TermFrequencyRecorder | TfAndPositionRecorder |
|---------|---------------|----------------------|----------------------|
| **Use Case** | Exact match, filters | BM25 scoring | Phrase queries, proximity |
| **Records Doc IDs** | ✓ (delta-encoded) | ✓ (delta-encoded) | ✓ (delta-encoded) |
| **Records Term Freq** | ✗ | ✓ | ✓ (implicit from position count) |
| **Records Positions** | ✗ | ✗ | ✓ (delta-encoded + 1) |
| **term_doc_freq()** | None | Some(count) | Some(count) |
| **has_term_freq()** | false | true | true |
| **Memory Overhead** | Lowest | Medium | Highest |

**Sources:** [src/postings/recorder.rs:88-272]()

---

## DocIdRecorder

The simplest recorder implementation captures only document IDs in delta-encoded form.

### Data Format

```
[delta_doc1, delta_doc2, delta_doc3, ...]
```

Where `delta_docN = docN - docN-1` (starting with `delta_doc1 = doc1 - 0`).

### Key Implementation Details

- **new_doc**: Computes and writes the document ID delta
- **record_position**: No-op (positions not tracked)
- **close_doc**: No-op (term frequency not tracked)
- **serialize**: Reconstructs absolute document IDs via cumulative sum, writes to `FieldSerializer` with `term_freq = 0`

```mermaid
sequenceDiagram
    participant SW as SegmentWriter
    participant DID as DocIdRecorder
    participant Arena as MemoryArena
    participant Stack as ExpUnrolledLinkedList
    
    SW->>DID: new_doc(5, arena)
    DID->>DID: delta = 5 - 0 = 5
    DID->>Stack: write_u32_vint(5)
    Stack->>Arena: allocate/append
    
    SW->>DID: new_doc(7, arena)
    DID->>DID: delta = 7 - 5 = 2
    DID->>Stack: write_u32_vint(2)
    Stack->>Arena: allocate/append
    
    SW->>DID: serialize(arena, serializer, buffer_lender)
    DID->>Stack: read_to_end(arena, buffer)
    DID->>DID: decompress vints: [5, 2]
    DID->>DID: compute sum: [5, 7]
    DID->>SW: write_doc(5, 0, [])
    DID->>SW: write_doc(7, 0, [])
```

**Diagram: DocIdRecorder Operation Sequence**

**Sources:** [src/postings/recorder.rs:88-135]()

---

## TermFrequencyRecorder

This recorder extends `DocIdRecorder` by tracking term frequency (the number of times a term appears in each document).

### Data Format

```
[delta_doc1, tf1, delta_doc2, tf2, delta_doc3, tf3, ...]
```

### Key Implementation Details

- **new_doc**: Writes document ID delta, increments `term_doc_freq` counter
- **record_position**: Increments `current_tf` counter
- **close_doc**: Writes `current_tf` to stack, resets counter to 0
- **serialize**: Alternates between reading document ID deltas and term frequencies, writes to `FieldSerializer`

The `term_doc_freq` field tracks the total number of documents containing the term, which is later stored in `TermInfo`.

**Sources:** [src/postings/recorder.rs:146-202]()

### Example Recording

Consider indexing two documents:
- Doc 5: "quick brown fox" (term "brown" appears once)
- Doc 7: "brown brown bear" (term "brown" appears twice)

```
Stack contents: [5, 1, 2, 2]
               │  │  │  └── term frequency in doc 7
               │  │  └───── delta (7-5)
               │  └──────── term frequency in doc 5
               └─────────── delta (5-0)
```

**Sources:** [src/postings/recorder.rs:146-202]()

---

## TfAndPositionRecorder

The most detailed recorder captures term frequencies and positions for phrase query support.

### Data Format

```
[delta_doc1, pos1+1, pos2+1, ..., 0, delta_doc2, pos1+1, pos2+1, ..., 0, ...]
```

Positions are stored as `position + 1` to distinguish them from the sentinel value `POSITION_END = 0` that marks the end of a document's positions.

### Key Implementation Details

- **new_doc**: Writes document ID delta, increments `term_doc_freq`
- **record_position**: Writes `position + 1` using `wrapping_add(1)` for safety
- **close_doc**: Writes `POSITION_END` sentinel (0) to mark end of positions
- **serialize**: Reads document deltas, collects positions until `POSITION_END`, delta-encodes positions, writes to `FieldSerializer`

**Sources:** [src/postings/recorder.rs:204-272]()

### Position Delta Encoding

During serialization, positions are delta-encoded for compression:

```
Original positions: [2, 5, 7]
Encoded as: [3, 6, 8]  (each + 1)
Read as: [3, 6, 8]
Delta-encoded: [3, 3, 2]  (differences between consecutive values)
```

This encoding is performed in the `serialize()` method:

```mermaid
graph TD
    START["Start serialize()"] --> READ["Read from ExpUnrolledLinkedList"]
    READ --> LOOP["For each document"]
    LOOP --> READDOC["Read delta_doc_id"]
    READDOC --> INITPOS["prev_position_plus_one = 1"]
    INITPOS --> POSLOOP["Read next value"]
    POSLOOP --> CHECK{"Value == POSITION_END<br/>or None?"}
    CHECK -->|Yes| WRITE["write_doc(doc_id, tf, delta_positions)"]
    CHECK -->|No| DELTA["Compute delta = value - prev"]
    DELTA --> APPEND["Append delta to buffer_positions"]
    APPEND --> UPDATE["prev = value"]
    UPDATE --> POSLOOP
    WRITE --> LOOP
    LOOP --> END["End"]
```

**Diagram: TfAndPositionRecorder Serialization Flow**

**Sources:** [src/postings/recorder.rs:237-267]()

---

## BufferLender

The `BufferLender` struct provides reusable temporary buffers for serialization, avoiding repeated allocations.

### Structure

```rust
pub(crate) struct BufferLender {
    buffer_u8: Vec<u8>,
    buffer_u32: Vec<u32>,
}
```

### Methods

- **lend_u8()**: Clears and returns mutable reference to `buffer_u8`
- **lend_all()**: Clears and returns mutable references to both buffers

This pattern enables zero-allocation serialization when processing multiple terms, as the same buffers are cleared and reused.

**Sources:** [src/postings/recorder.rs:9-25]()

---

## TermInfo Metadata

The `TermInfo` struct holds metadata about a term's postings, generated during the serialization process and stored in the term dictionary.

### Structure

| Field | Type | Description |
|-------|------|-------------|
| `doc_freq` | `u32` | Number of documents containing the term |
| `postings_range` | `Range<usize>` | Byte range in `.idx` file for posting list |
| `positions_range` | `Range<usize>` | Byte range in `.pos` file for positions (if present) |

**Sources:** [src/postings/term_info.rs:6-16]()

### Serialization Format

`TermInfo` uses a fixed binary serialization format:

```
[doc_freq: u32][postings_start: u64][postings_num_bytes: u32]
[positions_start: u64][positions_num_bytes: u32]

Total size: 28 bytes (3 * 4 + 2 * 8)
```

This fixed size is defined by `TermInfo::SIZE_IN_BYTES = 28`. However, in practice, `TermInfo` objects are stored in blocks within the term dictionary (`.term` file), where they are delta-encoded and bitpacked for compression. Only the first `TermInfo` in each block is stored uncompressed.

**Sources:** [src/postings/term_info.rs:32-47]()

### Example

After serializing a term that appears in 100 documents:

```rust
TermInfo {
    doc_freq: 100,
    postings_range: 5000..5842,  // 842 bytes of postings
    positions_range: 12000..14235, // 2235 bytes of positions
}
```

This metadata enables:
- **Skip lists**: During search, knowing `doc_freq` allows efficient skipping
- **Direct access**: Byte ranges enable seeking to specific term data
- **Memory estimation**: Byte sizes inform query planning and caching

**Sources:** [src/postings/term_info.rs:6-30]()

---

## Serialization Process Flow

```mermaid
sequenceDiagram
    participant SW as SegmentWriter
    participant Rec as Recorder
    participant Arena as MemoryArena
    participant BL as BufferLender
    participant FS as FieldSerializer
    participant TI as TermInfo
    
    Note over SW,TI: During SegmentWriter::finalize()
    
    SW->>Rec: serialize(arena, serializer, buffer_lender)
    Rec->>Arena: read_to_end(buffer)
    Arena-->>Rec: raw vint-encoded bytes
    
    Rec->>Rec: decode vints (delta docs, tfs, positions)
    Rec->>Rec: reconstruct absolute doc IDs
    Rec->>Rec: delta-encode positions
    
    loop For each document
        Rec->>FS: write_doc(doc_id, term_freq, positions)
        FS->>FS: append to .idx file
        FS->>FS: append to .pos file (if positions exist)
        FS->>FS: update byte ranges
    end
    
    FS->>TI: create TermInfo
    Note over TI: doc_freq, postings_range, positions_range
    FS-->>SW: TermInfo
    SW->>SW: store in term dictionary
```

**Diagram: End-to-End Serialization Process**

**Sources:** [src/postings/recorder.rs:70-76](), [src/postings/recorder.rs:113-126](), [src/postings/recorder.rs:181-197](), [src/postings/recorder.rs:238-267]()

---

## VInt32Reader Utility

The `VInt32Reader` is an internal iterator that lazily decodes variable-length integers from a byte slice.

### Usage Pattern

```rust
let buffer: &[u8] = // vint-encoded data
let mut reader = VInt32Reader::new(buffer);
while let Some(value) = reader.next() {
    // process value
}
```

This iterator is used within all three recorder implementations during `serialize()` to decode the compressed data from the memory arena before passing it to the `FieldSerializer`.

**Sources:** [src/postings/recorder.rs:27-47]()

---

## Integration with SegmentWriter

Recorders are instantiated and used within `SegmentWriter` based on the field's `IndexRecordOption`:

- **IndexRecordOption::Basic**: Uses `DocIdRecorder`
- **IndexRecordOption::WithFreqs**: Uses `TermFrequencyRecorder`
- **IndexRecordOption::WithFreqsAndPositions**: Uses `TfAndPositionRecorder`

The `SegmentWriter` maintains a separate recorder instance for each unique term, stored in a hash map keyed by term. During `finalize()`, all recorders are serialized via their respective `serialize()` methods.

For more details on this integration, see [SegmentWriter and Field Processing](#3.2).

**Sources:** [src/postings/recorder.rs:49-85]()

---

## Performance Characteristics

### Memory Efficiency

| Aspect | Optimization |
|--------|-------------|
| **Delta encoding** | Document IDs stored as small deltas (typically 1-2 bytes) |
| **Vint encoding** | Values use 1-5 bytes depending on magnitude |
| **Arena allocation** | Minimal fragmentation, cache-friendly access |
| **Buffer reuse** | `BufferLender` eliminates serialization allocations |

### Time Complexity

| Operation | Complexity | Notes |
|-----------|------------|-------|
| `new_doc()` | O(1) amortized | Append to `ExpUnrolledLinkedList` |
| `record_position()` | O(1) amortized | Single vint write |
| `close_doc()` | O(1) | Single vint write (TF recorders) |
| `serialize()` | O(n) | Where n = number of document occurrences |

**Sources:** [src/postings/recorder.rs:1-318]()

---

## Summary

The postings recording system provides a flexible, memory-efficient mechanism for capturing term occurrence information during indexing. The three `Recorder` implementations offer different trade-offs between detail and overhead:

- **DocIdRecorder**: Minimal overhead for exact-match scenarios
- **TermFrequencyRecorder**: Enables BM25 scoring without position overhead
- **TfAndPositionRecorder**: Full support for phrase queries and proximity scoring

All recorders use delta encoding and variable-length integers to minimize memory consumption, writing data to a `MemoryArena` for efficient batch processing. The resulting `TermInfo` metadata enables efficient query execution by providing document frequencies and byte ranges for direct access to posting data.

**Sources:** [src/postings/recorder.rs:1-318](), [src/postings/term_info.rs:1-79]()

---

# Page: Segment Merging

# Segment Merging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/indexer/merger.rs](src/indexer/merger.rs)
- [src/postings/mod.rs](src/postings/mod.rs)
- [src/postings/segment_postings.rs](src/postings/segment_postings.rs)
- [src/postings/serializer.rs](src/postings/serializer.rs)

</details>



## Purpose and Scope

This document details the segment merge process in Tantivy, focusing on the `IndexMerger` implementation, merge policy strategies, document ID remapping, and optimization techniques for segment consolidation.

Segment merging combines multiple smaller segments into larger ones to:
- Reduce the total number of segments, improving query performance
- Reclaim space occupied by deleted documents
- Optimize segment sizes for efficient search

This page covers:
- Merge policy interface and implementations (`LogMergePolicy`, `NoMergePolicy`)
- `IndexMerger` architecture and merge execution flow
- Document ID remapping strategies (stacked vs shuffled)
- Data structure-specific merge operations (inverted indexes, fast fields, document store)
- Optimization strategies and when to apply them

For segment lifecycle management and merge coordination, see page 3.1. For delete handling, see page 3.4.

---

## Overview of Merge Process

The merge process operates on immutable segments, creating a new merged segment while leaving source segments unchanged:

**High-Level Merge Flow Diagram**

```mermaid
graph TB
    Input["Input Segments<br/>[Seg A, Seg B, Seg C]"] --> Open["IndexMerger::open()"]
    
    Open --> Readers["Create SegmentReaders<br/>for each input segment"]
    
    Readers --> DocMap["get_doc_id_from_concatenated_data()<br/>Build document ID mapping"]
    
    DocMap --> HasDeletes{Has deletes?}
    HasDeletes -->|No| Stacked["MappingType::Stacked<br/>Sequential doc IDs"]
    HasDeletes -->|Yes| Shuffled["MappingType::StackedWithDeletes<br/>Skip deleted docs"]
    
    Stacked --> Merge["IndexMerger::write()"]
    Shuffled --> Merge
    
    Merge --> FN["write_fieldnorms()"]
    Merge --> Post["write_postings()"]
    Merge --> Store["write_storable_fields()"]
    Merge --> FF["write_fast_fields()"]
    
    FN --> Output["Output Segment<br/>(merged)"]
    Post --> Output
    Store --> Output
    FF --> Output
```

Sources: [src/indexer/merger.rs:79-193](), [src/indexer/merger.rs:528-553]()

---

## Merge Policy System

The `MergePolicy` trait defines strategies for selecting which segments to merge.

**MergePolicy Trait and Implementations**

```mermaid
classDiagram
    class MergePolicy {
        <<trait>>
        +compute_merge_candidates(segments: &[SegmentMeta]) Vec~MergeCandidate~
    }
    
    class LogMergePolicy {
        -min_merge_size: usize
        -min_layer_size: u32
        -level_log_size: f64
        -max_docs_before_merge: usize
        +compute_merge_candidates() Vec~MergeCandidate~
    }
    
    class NoMergePolicy {
        +compute_merge_candidates() Vec~MergeCandidate~
    }
    
    class MergeCandidate {
        +segment_ids: Vec~SegmentId~
    }
    
    MergePolicy <|.. LogMergePolicy: implements
    MergePolicy <|.. NoMergePolicy: implements
    MergePolicy ..> MergeCandidate: returns
```

Sources: [src/indexer/merge_policy.rs:10-36]()

### LogMergePolicy Configuration

`LogMergePolicy` groups segments into logarithmic size tiers and merges segments within each tier. This is Tantivy's default strategy, similar to Lucene's `TieredMergePolicy`.

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `min_merge_size` | 8 | Minimum number of segments to merge |
| `min_layer_size` | 10,000 | Minimum segment size (docs) to consider for merge |
| `level_log_size` | 0.75 | Base of logarithm for tier sizing (controls growth rate) |
| `max_docs_before_merge` | 10M | Maximum docs before forcing merge regardless of policy |

The policy organizes segments into "layers" based on size, then selects `min_merge_size` segments from the same layer that are close in size.

Sources: [src/indexer/log_merge_policy.rs]()

### NoMergePolicy

`NoMergePolicy` disables automatic merging entirely, always returning an empty list of merge candidates. This is useful for:
- Testing scenarios
- Write-once indexes where merging isn't needed
- Custom merge scheduling logic

Sources: [src/indexer/merge_policy.rs:38-47]()

---

## IndexMerger Architecture

The `IndexMerger` struct coordinates the merge of multiple segments into a single output segment.

**IndexMerger Structure**

```mermaid
classDiagram
    class IndexMerger {
        -schema: Schema
        -readers: Vec~SegmentReader~
        -max_doc: u32
        +open(schema, segments) IndexMerger
        +open_with_custom_alive_set(schema, segments, alive_bitsets) IndexMerger
        +write(serializer: SegmentSerializer) u32
        -get_doc_id_from_concatenated_data() SegmentDocIdMapping
        -write_fieldnorms(serializer, mapping)
        -write_postings(serializer, fieldnorm_readers, mapping)
        -write_storable_fields(store_writer)
        -write_fast_fields(fast_field_wrt, mapping)
    }
    
    class SegmentDocIdMapping {
        +new_doc_id_to_old_doc_addr: Vec~DocAddress~
        +mapping_type: MappingType
        +alive_bitsets: Vec~Option~ReadOnlyBitSet~~
        +iter_old_doc_addrs() Iterator~DocAddress~
        +mapping_type() MappingType
    }
    
    class MappingType {
        <<enumeration>>
        Stacked
        StackedWithDeletes
    }
    
    IndexMerger --> SegmentDocIdMapping: creates
    SegmentDocIdMapping --> MappingType: uses
```

Sources: [src/indexer/merger.rs:79-193](), [src/indexer/doc_id_mapping.rs:1-80]()

### IndexMerger::open

The `open()` method initializes the merger by opening `SegmentReader` instances for each input segment:

1. Filter out empty segments (0 docs)
2. Create `SegmentReader` for each non-empty segment
3. Calculate total `max_doc` (sum of `num_docs()`)
4. Validate that merged segment won't exceed `MAX_DOC_LIMIT` (2^31 docs)

The `open_with_custom_alive_set()` variant allows passing custom delete bitsets, useful for operations like demultiplexing.

Sources: [src/indexer/merger.rs:148-193]()

### MAX_DOC_LIMIT

Tantivy enforces a hard limit on segment size:

```rust
pub const MAX_DOC_LIMIT: u32 = 1 << 31;  // 2,147,483,648 documents
```

Attempts to create segments larger than this limit result in an `InvalidArgument` error.

Sources: [src/indexer/merger.rs:24-27]()

---

## Document ID Remapping

Before merging data structures, `IndexMerger` computes a mapping from old (segment, doc_id) pairs to new doc IDs in the merged segment.

**Document ID Mapping Strategies**

```mermaid
graph TB
    Start["get_doc_id_from_concatenated_data()"] --> CheckDeletes{Any segment<br/>has deletes?}
    
    CheckDeletes -->|No| Stacked["MappingType::Stacked"]
    CheckDeletes -->|Yes| StackedDel["MappingType::StackedWithDeletes"]
    
    Stacked --> StackedLogic["Sequential mapping:<br/>Seg0: 0-99 → 0-99<br/>Seg1: 0-49 → 100-149<br/>Seg2: 0-199 → 150-349"]
    
    StackedDel --> FilterLogic["Filter deleted docs:<br/>Seg0: [0,2,5] alive → [0,1,2]<br/>Seg1: [1,3] alive → [3,4]<br/>Compact sequence"]
    
    StackedLogic --> Output["SegmentDocIdMapping<br/>new_doc_id → (segment_ord, old_doc_id)"]
    FilterLogic --> Output
```

Sources: [src/indexer/merger.rs:244-284](), [src/indexer/doc_id_mapping.rs:1-80]()

### SegmentDocIdMapping Structure

The `SegmentDocIdMapping` provides efficient bidirectional lookup:

| Field | Type | Purpose |
|-------|------|---------|
| `new_doc_id_to_old_doc_addr` | `Vec<DocAddress>` | Maps new doc ID (index) to old (segment_ord, doc_id) |
| `mapping_type` | `MappingType` | Indicates if simple stacking or delete-aware shuffling |
| `alive_bitsets` | `Vec<Option<ReadOnlyBitSet>>` | Alive bitsets from each source segment |

The mapping is consumed by all merge operations to correctly remap document references.

Sources: [src/indexer/doc_id_mapping.rs:12-80]()

### MappingType Enumeration

```rust
pub enum MappingType {
    Stacked,              // No deletes, simple concatenation
    StackedWithDeletes,   // Has deletes, skip deleted docs
}
```

The `MappingType` determines how fast fields and other data structures are merged:
- `Stacked`: Enables zero-copy "stacking" optimizations
- `StackedWithDeletes`: Requires "shuffling" to reorder data

Sources: [src/indexer/doc_id_mapping.rs:7-10]()

### Mapping Construction Example

**Without Deletes:**
```
Segment 0: max_doc=100, all alive
Segment 1: max_doc=50, all alive  
Segment 2: max_doc=200, all alive

Mapping:
  new_doc[0]   → (segment_ord=0, doc_id=0)
  new_doc[1]   → (segment_ord=0, doc_id=1)
  ...
  new_doc[99]  → (segment_ord=0, doc_id=99)
  new_doc[100] → (segment_ord=1, doc_id=0)
  ...
  new_doc[149] → (segment_ord=1, doc_id=49)
  new_doc[150] → (segment_ord=2, doc_id=0)
  ...
  new_doc[349] → (segment_ord=2, doc_id=199)
```

**With Deletes:**
```
Segment 0: docs {0, 2, 5} alive (others deleted)
Segment 1: docs {1, 3} alive

Mapping:
  new_doc[0] → (segment_ord=0, doc_id=0)
  new_doc[1] → (segment_ord=0, doc_id=2)
  new_doc[2] → (segment_ord=0, doc_id=5)
  new_doc[3] → (segment_ord=1, doc_id=1)
  new_doc[4] → (segment_ord=1, doc_id=3)
```

Sources: [src/indexer/merger.rs:251-284]()

---

## Merging Inverted Indexes

The inverted index merge process combines posting lists from multiple segments using `TermMerger` for term dictionary coordination.

**Posting List Merge Flow**

```mermaid
sequenceDiagram
    participant WP as write_postings_for_field
    participant TM as TermMerger
    participant FS as FieldSerializer
    participant IR as InvertedIndexReader
    
    WP->>IR: Get field readers from each segment
    WP->>TM: new(field_term_streams)
    
    loop while merged_terms.advance()
        TM-->>WP: term_bytes, segment_ords, term_infos
        
        WP->>WP: Calculate total_doc_freq<br/>across segments
        
        loop For each segment with term
            WP->>IR: read_postings_from_terminfo(term_info)
            WP->>WP: Check alive_bitset<br/>compute actual doc_freq
        end
        
        alt total_doc_freq == 0
            WP->>WP: Skip term (all docs deleted)
        else total_doc_freq > 0
            WP->>FS: new_term(term_bytes, total_doc_freq, has_term_freq)
            
            loop For each segment posting
                loop For each doc in postings
                    WP->>WP: old_to_new_doc_id[doc]
                    alt doc is deleted
                        WP->>WP: Skip (no mapping entry)
                    else doc is alive
                        WP->>WP: positions_buffer ← positions
                        WP->>WP: delta_positions ← compute_delta
                        WP->>FS: write_doc(new_doc_id, term_freq, delta_positions)
                    end
                end
            end
            
            WP->>FS: close_term()
        end
    end
    
    WP->>FS: close()
```

Sources: [src/indexer/merger.rs:286-466]()

### TermMerger K-Way Merge

`TermMerger` performs a multi-way merge of term dictionary streams, advancing all streams in lockstep:

1. Each segment provides a term stream iterator
2. `TermMerger` advances the stream with the lexicographically smallest term
3. Returns current term bytes and which segments contain it
4. Continues until all streams are exhausted

This ensures terms are written in sorted order to the merged segment's term dictionary.

Sources: [src/termdict/term_merger.rs](), [src/indexer/merger.rs:306-314]()

### Document ID Remapping in Postings

For each posting, the merger:

1. Creates `merged_doc_id_map: Vec<Vec<Option<DocId>>>` indexed by `[segment_ord][old_doc_id]`
2. Populates from `doc_id_mapping.iter_old_doc_addrs()`
3. During posting iteration, looks up `merged_doc_id_map[segment_ord][doc_id]`
4. If `Some(new_doc_id)`, writes posting with remapped ID
5. If `None`, skips (document was deleted)

Sources: [src/indexer/merger.rs:317-329](), [src/indexer/merger.rs:435-456]()

### Position Delta Encoding

Positions are stored as delta-encoded values. The `DeltaComputer` converts absolute positions to deltas:

```rust
positions: [10, 15, 18, 25]  →  deltas: [10, 5, 3, 7]
```

This compression is applied before writing positions to the `.pos` file.

Sources: [src/indexer/merger.rs:85-107]()

### Term Frequency Consistency

The merger validates that term frequencies are consistent across segments. For JSON fields, terms may have frequencies (strings) or not (numbers). The code checks that all segments agree:

```rust
if has_term_freq == postings.block_cursor.freqs().is_empty() {
    return Err(DataCorruption::comment_only(
        "Term freqs are inconsistent across segments"
    ).into());
}
```

Sources: [src/indexer/merger.rs:397-426]()

---

## Merging Fast Fields

Fast fields use the `columnar` crate's merge functionality to combine columnar data from multiple segments.

**Fast Field Merge Process**

```mermaid
graph TB
    Start["write_fast_fields()"] --> Extract["extract_fast_field_required_columns(schema)"]
    
    Extract --> Collect["Collect ColumnarReaders<br/>from each segment"]
    
    Collect --> Convert["convert_to_merge_order(columnars, doc_id_mapping)"]
    
    Convert --> CheckType{mapping_type?}
    
    CheckType -->|Stacked| Stack["MergeRowOrder::Stack<br/>StackMergeOrder::stack(columnars)"]
    CheckType -->|StackedWithDeletes| Shuffle["MergeRowOrder::Shuffled<br/>ShuffleMergeOrder with<br/>new_row_id_to_old_row_id"]
    
    Stack --> Merge["columnar::merge_columnar(<br/>columnars,<br/>required_columns,<br/>merge_row_order,<br/>output_write)"]
    
    Shuffle --> Merge
    
    Merge --> Output["Merged .fast file"]
```

Sources: [src/indexer/merger.rs:220-240](), [src/indexer/merger.rs:109-132]()

### MergeRowOrder Strategies

The `columnar` crate supports two merge strategies:

| Strategy | When Used | Operation |
|----------|-----------|-----------|
| `StackMergeOrder` | No deletes (`MappingType::Stacked`) | Concatenates columnar data sequentially, minimal overhead |
| `ShuffleMergeOrder` | Has deletes (`MappingType::StackedWithDeletes`) | Reorders rows according to `new_row_id_to_old_row_id` mapping |

The conversion from `SegmentDocIdMapping` to `MergeRowOrder` is zero-cost:

```rust
let new_row_id_to_old_row_id: Vec<RowAddr> = doc_id_mapping
    .new_doc_id_to_old_doc_addr
    .into_iter()
    .map(|doc_addr| RowAddr {
        segment_ord: doc_addr.segment_ord,
        row_id: doc_addr.doc_id,
    })
    .collect();
```

Sources: [src/indexer/merger.rs:109-132]()

### Required Columns Extraction

Only fast fields marked in the schema are merged:

```rust
schema
    .fields()
    .filter(|(_, field_entry)| field_entry.is_fast())
    .filter_map(|field_entry| {
        let column_name = field_entry.name().to_string();
        let column_type = value_type_to_column_type(field_entry.field_type().value_type())?;
        Some((column_name, column_type))
    })
```

This ensures only necessary columns are processed, improving merge performance.

Sources: [src/indexer/merger.rs:134-145]()

---

## Merging Document Store

The document store merge optimizes for performance by avoiding decompression when possible.

**Document Store Merge Decision Tree**

```mermaid
graph TB
    Start["write_storable_fields()"] --> Loop["For each SegmentReader"]
    
    Loop --> GetReader["store_reader = reader.get_store_reader(1)"]
    
    GetReader --> Check1{reader.has_deletes()?}
    Check1 -->|Yes| Recompress["Decompress & Recompress"]
    
    Check1 -->|No| Check2{block_checkpoints()<br/>.count() >= 6?}
    Check2 -->|No| Recompress
    
    Check2 -->|Yes| Check3{store_reader.decompressor()<br/>== store_writer.compressor()?}
    Check3 -->|No| Recompress
    Check3 -->|Yes| Stack["store_writer.stack(store_reader)"]
    
    Recompress --> IterRaw["store_reader.iter_raw(alive_bitset)"]
    IterRaw --> WriteBytes["store_writer.store_bytes(doc_bytes)"]
    
    Stack --> Next["Next segment"]
    WriteBytes --> Next
    Next --> Loop
```

Sources: [src/indexer/merger.rs:489-521]()

### Stacking Optimization

Stacking avoids decompression by directly copying compressed blocks:

**Requirements:**
1. No deletes in segment
2. Same compression algorithm (LZ4, Zstd, etc.)
3. At least 6 full blocks (~96KB of data)

The 6-block threshold prevents creating many small blocks. Without this, merging could produce:
```
[Seg1: 1 doc block][Seg2: 5 full blocks][Seg2: 1 doc block]
```
Results in 2 partial blocks (1/7th overhead).

Sources: [src/indexer/merger.rs:495-518]()

### Re-compression Path

When stacking isn't possible:

1. `store_reader.iter_raw(alive_bitset)` iterates alive documents
2. Each document is decompressed to bytes
3. `store_writer.store_bytes()` re-compresses into new blocks
4. Deleted documents are skipped automatically

This ensures the merged segment has optimal block packing.

Sources: [src/indexer/merger.rs:512-515]()

---

## Merging Field Norms

Field norms store document length information for BM25 scoring. They are merged by remapping according to the document ID mapping.

**Field Norm Merge Process**

```mermaid
graph TB
    Start["write_fieldnorms()"] --> GetFields["FieldNormsWriter::fields_with_fieldnorm(schema)"]
    
    GetFields --> Loop["For each field with fieldnorms"]
    
    Loop --> GetReaders["Collect FieldNormReader<br/>for field from each segment"]
    
    GetReaders --> Iterate["For old_doc_addr in doc_id_mapping.iter_old_doc_addrs()"]
    
    Iterate --> Lookup["fieldnorms_reader = readers[segment_ord]<br/>fieldnorm_id = fieldnorms_reader.fieldnorm_id(doc_id)"]
    
    Lookup --> Append["fieldnorms_data.push(fieldnorm_id)"]
    
    Append --> CheckDone{More docs?}
    CheckDone -->|Yes| Iterate
    CheckDone -->|No| Serialize["fieldnorms_serializer.serialize_field(field, fieldnorms_data)"]
    
    Serialize --> CheckFields{More fields?}
    CheckFields -->|Yes| Loop
    CheckFields -->|No| Close["fieldnorms_serializer.close()"]
```

Sources: [src/indexer/merger.rs:195-218]()

### Field Norm Encoding

Field norms are stored as `u8` values representing quantized document lengths:

- `fieldnorm_id` is the quantized value (0-255)
- `FieldNormReader::id_to_fieldnorm()` converts back to approximate length
- During merge, the quantized ID is copied directly (no re-quantization)

This preserves the original field norm encoding from source segments.

Sources: [src/indexer/merger.rs:209-213](), [src/fieldnorm/reader.rs]()

---

## Merge Workflow Example

Complete flow of a merge operation:

```mermaid
sequenceDiagram
    participant IW as IndexWriter
    participant SU as SegmentUpdater
    participant MP as MergePolicy
    participant SM as SegmentManager
    participant MTP as Merge Thread Pool
    
    IW->>SU: schedule_add_segment(new_segment)
    SU->>SM: add_segment(new_segment)
    SU->>SU: consider_merge_options()
    
    SU->>SM: get_mergeable_segments()
    SM-->>SU: committed, uncommitted
    
    SU->>MP: compute_merge_candidates(committed)
    MP-->>SU: [MergeCandidate([A, B, C])]
    
    SU->>SM: start_merge([A, B, C])
    SM-->>SU: [SegmentEntry A, B, C]
    
    SU->>SU: make_merge_operation([A, B, C])
    Note over SU: Creates MergeOperation<br/>target_opstamp = current
    
    SU->>MTP: spawn(merge_task)
    
    par Merge executes on thread pool
        MTP->>MTP: advance_deletes(A)
        MTP->>MTP: advance_deletes(B)
        MTP->>MTP: advance_deletes(C)
        
        MTP->>MTP: IndexMerger::open([A, B, C])
        MTP->>MTP: merger.write(serializer)
        
        Note over MTP: Creates segment D
        
        MTP->>SU: schedule_add_segment(D)
    end
    
    SU->>SM: end_merge([A, B, C], Some(D))
    SM->>SM: Remove A, B, C
    SM->>SM: Add D
    
    Note over SU: MergeOperation dropped<br/>Segments unlocked
```

Sources: [src/indexer/segment_updater.rs:473-585]()

---

## Segment Meta Persistence

The `SegmentUpdater` persists segment state to `meta.json` during commits:

**save_metas function** ([segment_updater.rs:38-53]()):
1. Get committed segment metas from `SegmentManager`
2. Sort by document count (optimization for search)
3. Create `IndexMeta` with opstamp and segments
4. Serialize to JSON
5. Atomic write to `meta.json`

The `save_metas` operation is atomic - either it fully succeeds or leaves `meta.json` untouched.

Sources: [src/indexer/segment_updater.rs:38-53](), [src/indexer/segment_updater.rs:383-419]()

---

## Garbage Collection

After merges, old segment files must be removed:

```mermaid
graph TB
    SU[SegmentUpdater] -->|schedule_garbage_collect| GC[garbage_collect_files]
    
    GC -->|list_files| Active[Active Files]
    Active --> Meta[meta.json]
    Active --> Seg1[Segment 1 files]
    Active --> Seg2[Segment 2 files]
    
    GC -->|Pass to Directory| Dir[Directory]
    
    Dir -->|List all files| All[All Files in Directory]
    All --> File1[file1.idx]
    All --> File2[file2.store]
    All --> File3[file3.del]
    All --> Old1[old_segment.idx]
    
    Dir -->|Delete if not in active| Old1
    
    Dir -->|Return| Result[GarbageCollectionResult<br/>deleted_files, bytes_freed]
```

The `list_files()` method collects all files referenced by current segment metas plus `meta.json`. The `Directory` implementation then deletes unreferenced files.

Garbage collection is triggered:
- After commits
- When scheduled explicitly via `IndexWriter.garbage_collect_files()`

Sources: [src/indexer/segment_updater.rs:75-83](), [src/indexer/segment_updater.rs:421-439]()

---

# Page: Delete Operations

# Delete Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.toml](Cargo.toml)
- [src/indexer/delete_queue.rs](src/indexer/delete_queue.rs)
- [src/indexer/index_writer.rs](src/indexer/index_writer.rs)
- [src/indexer/merge_policy.rs](src/indexer/merge_policy.rs)
- [src/indexer/mod.rs](src/indexer/mod.rs)
- [src/indexer/segment_entry.rs](src/indexer/segment_entry.rs)
- [src/indexer/segment_manager.rs](src/indexer/segment_manager.rs)
- [src/indexer/segment_register.rs](src/indexer/segment_register.rs)
- [src/indexer/segment_updater.rs](src/indexer/segment_updater.rs)
- [src/lib.rs](src/lib.rs)

</details>



## Purpose and Scope

This page explains tantivy's delete operation system, which implements lazy deletion through a queue-based approach. Delete operations mark documents as deleted without immediately removing them from disk, deferring physical deletion to merge operations. For information about the merge process that physically removes deleted documents, see [Segment Merging](#3.3). For the commit process that applies pending deletes, see [IndexWriter and Lifecycle Management](#3.1).

## Delete Model Overview

Tantivy implements a **lazy deletion model** where delete operations are queued and applied incrementally rather than immediately modifying segment files. This design maintains the immutability of segments while allowing documents to be logically deleted.

**Key characteristics:**

| Aspect | Implementation |
|--------|---------------|
| **Execution Model** | Asynchronous - deletes are queued, not applied immediately |
| **Ordering** | Uses monotonic `Opstamp` values to ensure consistency |
| **Scope** | Deletes only affect documents added in previous commits or earlier in the same commit |
| **Visibility** | Deletes become visible only after `commit()` is called |
| **Physical Removal** | Deleted documents are physically removed during segment merges |
| **Tracking Mechanism** | `alive_bitset` (BitSet) marks which documents are alive |

```mermaid
graph TB
    subgraph "Delete Operation Lifecycle"
        UserCall["IndexWriter::delete_term()<br/>or delete_query()"]
        Stamp["Assign Opstamp<br/>(monotonic timestamp)"]
        CreateOp["Create DeleteOperation<br/>{opstamp, target: Weight}"]
        Queue["Push to DeleteQueue"]
        
        UserCall --> Stamp
        Stamp --> CreateOp
        CreateOp --> Queue
        
        Queue --> Pending["DeleteOperation pending<br/>in queue"]
        
        Pending --> Commit["Commit triggered"]
        Commit --> Apply["Apply deletes to segments<br/>compute_deleted_bitset()"]
        Apply --> WriteDel["Write .del file<br/>(alive_bitset serialized)"]
        
        Pending --> Merge["Merge triggered"]
        Merge --> ApplyMerge["Apply deletes during merge<br/>advance_deletes()"]
        ApplyMerge --> Physical["Physically remove deleted docs<br/>not copied to merged segment"]
    end
    
    style Pending fill:#fff9c4
    style WriteDel fill:#c8e6c9
    style Physical fill:#c8e6c9
```

**Sources:** [src/indexer/index_writer.rs:680-707](), [src/indexer/segment_updater.rs:374-381]()

## Delete Queue and Cursor Architecture

The delete system uses three core data structures that work together to track and apply deletions.

```mermaid
classDiagram
    class DeleteQueue {
        +Vec~DeleteOperation~ operations
        +push(DeleteOperation)
        +cursor() DeleteCursor
    }
    
    class DeleteCursor {
        +Arc~DeleteQueue~ queue
        +usize position
        +get() Option~DeleteOperation~
        +advance()
        +skip_to(Opstamp)
        +clone() DeleteCursor
    }
    
    class DeleteOperation {
        +Opstamp opstamp
        +Box~Weight~ target
        +for_each_no_score()
    }
    
    class SegmentEntry {
        +SegmentMeta meta
        +Option~BitSet~ alive_bitset
        +DeleteCursor delete_cursor
        +delete_cursor() &mut DeleteCursor
        +alive_bitset() Option~BitSet~
    }
    
    DeleteQueue "1" --> "*" DeleteOperation : contains
    DeleteQueue --> DeleteCursor : creates
    DeleteCursor --> DeleteQueue : references
    SegmentEntry --> DeleteCursor : tracks position
    SegmentEntry --> BitSet : caches deletes
    DeleteOperation --> Weight : executes query
```

**Sources:** [src/indexer/index_writer.rs:89-93](), [src/indexer/segment_entry.rs:8-63]()

### DeleteQueue

The `DeleteQueue` is a shared, append-only queue that stores all delete operations in order. Each `IndexWriter` has a single `DeleteQueue` instance.

- **Thread-safe**: Multiple threads can push delete operations
- **Append-only**: Operations are never removed, only read
- **Ordered by opstamp**: Operations maintain temporal ordering

**Sources:** [src/indexer/index_writer.rs:89]()

### DeleteCursor

A `DeleteCursor` is a lightweight pointer into the `DeleteQueue` that tracks which delete operations have been applied to a particular segment.

**Key methods:**
- `get()`: Returns the delete operation at the current cursor position
- `advance()`: Moves the cursor forward by one position
- `skip_to(opstamp)`: Advances cursor to the first operation >= given opstamp
- `clone()`: Creates a new cursor pointing to the same position

Each `SegmentEntry` maintains its own `DeleteCursor`, allowing different segments to track deletes independently.

**Sources:** [src/indexer/segment_entry.rs:14-21](), [src/indexer/index_writer.rs:98-122]()

### DeleteOperation

A `DeleteOperation` represents a single delete request:

```rust
struct DeleteOperation {
    opstamp: Opstamp,        // When this delete was issued
    target: Box<dyn Weight>, // Query identifying docs to delete
}
```

The `target` is a `Weight` (compiled query) that can be executed against any segment to identify matching documents. This allows complex deletion patterns beyond simple term matching.

**Sources:** [src/indexer/operation.rs]() (referenced in [src/indexer/index_writer.rs:698-707]())

## Delete Workflow

### Issuing a Delete Operation

```mermaid
sequenceDiagram
    participant User
    participant IndexWriter
    participant Stamper
    participant DeleteQueue
    participant Schema
    
    User->>IndexWriter: delete_term(term)
    IndexWriter->>IndexWriter: create TermQuery from term
    IndexWriter->>Schema: get schema for EnableScoring
    IndexWriter->>IndexWriter: create Weight from query
    IndexWriter->>Stamper: stamp()
    Stamper-->>IndexWriter: opstamp
    IndexWriter->>IndexWriter: create DeleteOperation{opstamp, target}
    IndexWriter->>DeleteQueue: push(delete_operation)
    IndexWriter-->>User: return opstamp
```

**Sources:** [src/indexer/index_writer.rs:680-707]()

The process for deleting documents:

1. **User calls `delete_term(term)` or `delete_query(query)`**
   - `delete_term` is a convenience method that creates a `TermQuery` internally
   - Both methods eventually call the internal delete machinery

2. **Query compilation**
   ```rust
   // From index_writer.rs:698-707
   pub fn delete_query(&self, query: Box<dyn Query>) -> crate::Result<Opstamp> {
       let weight = query.weight(EnableScoring::disabled_from_schema(&self.index.schema()))?;
       let opstamp = self.stamper.stamp();
       let delete_operation = DeleteOperation {
           opstamp,
           target: weight,
       };
       self.delete_queue.push(delete_operation);
       Ok(opstamp)
   }
   ```

3. **Opstamp assignment**
   - The `Stamper` assigns a monotonic `Opstamp` to the delete
   - This ensures proper ordering relative to document additions

4. **Queue insertion**
   - The `DeleteOperation` is pushed to the shared `DeleteQueue`
   - At this point, the delete is pending but not yet applied

**Sources:** [src/indexer/index_writer.rs:680-707]()

## Alive Bitset

The `alive_bitset` is a `BitSet` data structure that efficiently tracks which documents in a segment are alive (not deleted). Each bit corresponds to a `DocId` in the segment.

| Bit Value | Document State |
|-----------|----------------|
| `1` (set) | Document is alive (not deleted) |
| `0` (unset) | Document is deleted |

```mermaid
graph LR
    subgraph "Segment with max_doc = 8"
        Docs["DocIds: 0 1 2 3 4 5 6 7"]
        Bitset["alive_bitset:<br/>1 1 0 1 1 0 1 1"]
        State["Status:<br/>✓ ✓ ✗ ✓ ✓ ✗ ✓ ✓"]
    end
    
    Docs --> Bitset
    Bitset --> State
```

### Bitset Lifecycle

1. **Initial state**: When a segment is created, `alive_bitset` is `None`, meaning all documents are alive
2. **First delete**: When the first delete affects a segment, a bitset is created with all bits set to 1
3. **Applying deletes**: As delete operations are processed, matching documents have their bits set to 0
4. **Persisted state**: The bitset is written to a `.del` file during commit
5. **Merge cleanup**: During merge, deleted documents (bit = 0) are not copied to the new segment

**Sources:** [src/indexer/segment_entry.rs:8-42](), [src/indexer/index_writer.rs:148-152]()

### Bitset Storage

```mermaid
graph TB
    subgraph "In-Memory State"
        Entry["SegmentEntry"]
        Bitset1["Option&lt;BitSet&gt;<br/>alive_bitset"]
        Entry --> Bitset1
    end
    
    subgraph "On-Disk State"
        SegFiles["Segment Files"]
        DelFile[".del file<br/>serialized BitSet"]
        SegFiles --> DelFile
    end
    
    Commit["commit() called"] --> Write["write_alive_bitset()"]
    Write --> DelFile
    
    Bitset1 -.cached in memory.-> Entry
    DelFile -.persisted to disk.-> SegFiles
```

**Sources:** [src/indexer/index_writer.rs:171-176]()

## Computing Deleted Bitsets

The core logic for applying deletes to a segment is in the `compute_deleted_bitset` function:

```mermaid
flowchart TD
    Start["compute_deleted_bitset()"] --> Init["alive_bitset: BitSet<br/>(all docs initially alive)"]
    Init --> Loop["while delete_cursor.get()"]
    
    Loop --> Check{"delete_op.opstamp ><br/>target_opstamp?"}
    Check -->|Yes| Break["break<br/>(future deletes)"]
    Check -->|No| Execute["Execute delete query<br/>against segment"]
    
    Execute --> Match["Get matching DocIds"]
    Match --> Filter["For each matching doc"]
    Filter --> OpsCheck{"doc opstamp <<br/>delete opstamp?"}
    
    OpsCheck -->|Yes| Mark["alive_bitset.remove(doc_id)"]
    OpsCheck -->|No| Skip["skip doc<br/>(added after delete)"]
    
    Mark --> Advance["delete_cursor.advance()"]
    Skip --> Advance
    Advance --> Loop
    
    Break --> MergeExisting{"Existing .del file?"}
    MergeExisting -->|Yes| Intersect["alive_bitset.intersect_update()<br/>with existing deletes"]
    MergeExisting -->|No| Return
    Intersect --> Return["return might_have_changed"]
    
    style Mark fill:#ffe1e1
    style Intersect fill:#ffe1e1
```

**Sources:** [src/indexer/index_writer.rs:95-123]()

### Key Logic Details

**Opstamp comparison:**
```rust
// From index_writer.rs:114-118
if doc_opstamps.is_deleted(doc_matching_delete_query, delete_op.opstamp) {
    alive_bitset.remove(doc_matching_delete_query);
    might_have_changed = true;
}
```

The `is_deleted` check ensures that:
- A delete operation with opstamp `N` only affects documents added with opstamp < `N`
- This maintains consistency: documents added after a delete should not be affected by it

**Merging with existing deletes:**
If a segment already has a `.del` file from a previous commit, the new `alive_bitset` is intersected with it to preserve previous deletions.

**Sources:** [src/indexer/index_writer.rs:95-123](), [src/indexer/doc_opstamp_mapping.rs]() (referenced in code)

## Advancing Deletes for Segments

The `advance_deletes` function brings a segment's delete state up to a target opstamp:

```mermaid
sequenceDiagram
    participant Caller
    participant advance_deletes
    participant SegmentEntry
    participant SegmentReader
    participant compute_deleted_bitset
    participant Directory
    
    Caller->>advance_deletes: advance_deletes(segment, entry, target_opstamp)
    
    advance_deletes->>SegmentEntry: check delete_opstamp
    alt Already up-to-date
        SegmentEntry-->>advance_deletes: delete_opstamp == target
        advance_deletes-->>Caller: return Ok() (early exit)
    end
    
    advance_deletes->>SegmentEntry: get alive_bitset or create full
    advance_deletes->>SegmentReader: open segment
    
    advance_deletes->>compute_deleted_bitset: apply pending deletes
    compute_deleted_bitset-->>advance_deletes: updated alive_bitset
    
    alt New deletes exist
        advance_deletes->>advance_deletes: compare num_deleted_docs
        advance_deletes->>Directory: write .del file
        advance_deletes->>advance_deletes: update segment.meta with delete info
    end
    
    advance_deletes->>SegmentEntry: set_meta(updated meta)
    advance_deletes-->>Caller: return Ok()
```

**Sources:** [src/indexer/index_writer.rs:131-180]()

### Implementation Details

```rust
// Simplified from index_writer.rs:131-180
pub fn advance_deletes(
    mut segment: Segment,
    segment_entry: &mut SegmentEntry,
    target_opstamp: Opstamp,
) -> crate::Result<()> {
    // Early exit if already up-to-date
    if segment_entry.meta().delete_opstamp() == Some(target_opstamp) {
        return Ok(());
    }

    // Open segment for reading
    let segment_reader = SegmentReader::open(&segment)?;
    let max_doc = segment_reader.max_doc();
    
    // Get or create alive bitset
    let mut alive_bitset: BitSet = match segment_entry.alive_bitset() {
        Some(previous) => (*previous).clone(),
        None => BitSet::with_max_value_and_full(max_doc),
    };

    // Apply pending deletes
    compute_deleted_bitset(
        &mut alive_bitset,
        &segment_reader,
        segment_entry.delete_cursor(),
        &DocToOpstampMapping::None,
        target_opstamp,
    )?;

    // Merge with existing .del file if present
    if let Some(seg_alive_bitset) = segment_reader.alive_bitset() {
        alive_bitset.intersect_update(seg_alive_bitset.bitset());
    }

    // Write new .del file if there are new deletes
    let num_alive_docs = alive_bitset.len() as u32;
    let num_deleted_docs = max_doc - num_alive_docs;
    if num_deleted_docs > num_deleted_docs_before {
        segment = segment.with_delete_meta(num_deleted_docs, target_opstamp);
        let mut alive_doc_file = segment.open_write(SegmentComponent::Delete)?;
        write_alive_bitset(&alive_bitset, &mut alive_doc_file)?;
        alive_doc_file.terminate()?;
    }

    segment_entry.set_meta(segment.meta().clone());
    Ok(())
}
```

**Key steps:**

1. **Check if already current**: If `segment_entry.meta().delete_opstamp() == Some(target_opstamp)`, no work needed
2. **Initialize bitset**: Clone existing bitset or create a full one (all docs alive)
3. **Apply queued deletes**: Call `compute_deleted_bitset` to process delete operations
4. **Merge with disk state**: Intersect with any existing `.del` file
5. **Write if changed**: If `num_deleted_docs` increased, write new `.del` file and update metadata

**Sources:** [src/indexer/index_writer.rs:131-180]()

## Delete Application Points

Deletes are applied at three key points in the indexing lifecycle:

### 1. Newly Created Segments (during indexing)

When a `SegmentWriter` finishes and creates a new segment, deletes are applied immediately:

```mermaid
flowchart LR
    SW["SegmentWriter::finalize()"] --> DocOps["Returns doc_opstamps<br/>Vec&lt;Opstamp&gt;"]
    DocOps --> Apply["apply_deletes()"]
    Apply --> Cursor["Use delete_cursor<br/>from worker thread"]
    Cursor --> Compute["compute_deleted_bitset()"]
    Compute --> Result["alive_bitset: Option&lt;BitSet&gt;"]
    Result --> Entry["SegmentEntry created<br/>with alive_bitset"]
```

**Sources:** [src/indexer/index_writer.rs:182-226](), [src/indexer/index_writer.rs:229-263]()

Key code from `index_documents`:
```rust
// From index_writer.rs:214-218
let doc_opstamps: Vec<Opstamp> = segment_writer.finalize()?;
let alive_bitset_opt = apply_deletes(&segment_with_max_doc, &mut delete_cursor, &doc_opstamps)?;
let segment_entry = SegmentEntry::new(meta, delete_cursor, alive_bitset_opt);
```

### 2. Commit Time (purge_deletes)

During commit, all segments have their deletes advanced to the commit opstamp:

```mermaid
flowchart TD
    Commit["IndexWriter::commit()"] --> Prepare["prepare_commit()"]
    Prepare --> PurgeDeletes["SegmentUpdater::purge_deletes(target_opstamp)"]
    
    PurgeDeletes --> GetSegments["Get all segment_entries"]
    GetSegments --> Loop["For each segment_entry"]
    
    Loop --> Advance["advance_deletes(segment, entry, target_opstamp)"]
    Advance --> WriteDelFile["Write .del file if changed"]
    WriteDelFile --> UpdateMeta["Update segment meta"]
    
    UpdateMeta --> Loop
    Loop --> SaveMeta["save_metas() - write meta.json"]
    SaveMeta --> GC["garbage_collect_files()"]
```

**Sources:** [src/indexer/segment_updater.rs:370-381](), [src/indexer/segment_updater.rs:441-455]()

From `segment_updater.rs`:
```rust
// Lines 374-381
fn purge_deletes(&self, target_opstamp: Opstamp) -> crate::Result<Vec<SegmentEntry>> {
    let mut segment_entries = self.segment_manager.segment_entries();
    for segment_entry in &mut segment_entries {
        let segment = self.index.segment(segment_entry.meta().clone());
        advance_deletes(segment, segment_entry, target_opstamp)?;
    }
    Ok(segment_entries)
}
```

### 3. Merge Operations

During merges, deletes are applied and deleted documents are physically removed:

```mermaid
flowchart TD
    StartMerge["start_merge()"] --> GetEntries["Get segment_entries to merge"]
    GetEntries --> AdvanceAll["For each entry:<br/>advance_deletes(entry, target_opstamp)"]
    
    AdvanceAll --> OpenMerger["IndexMerger::open(segments)"]
    OpenMerger --> CreateMapping["SegmentDocIdMapping<br/>remaps doc_ids,<br/>skips deleted docs"]
    
    CreateMapping --> MergeData["Merge inverted index,<br/>fast fields, store"]
    MergeData --> Physical["Deleted docs not copied<br/>(physical removal)"]
    
    Physical --> NewSegment["New merged segment<br/>with no .del file"]
```

**Sources:** [src/indexer/segment_updater.rs:86-128](), [src/indexer/merger.rs]() (referenced)

From the `merge` function in `segment_updater.rs`:
```rust
// Lines 100-107
// First apply all deletes to the segments being merged
for segment_entry in &mut segment_entries {
    let segment = index.segment(segment_entry.meta().clone());
    advance_deletes(segment, segment_entry, target_opstamp)?;
}

// IndexMerger physically removes deleted documents
let merger: IndexMerger = IndexMerger::open(index.schema(), &segments[..])?;
```

The `IndexMerger` reads the `alive_bitset` from each source segment and only copies documents that are marked as alive. This is the point where deletes become physical removals.

**Sources:** [src/indexer/segment_updater.rs:86-128]()

## Interaction with Opstamps

The `Opstamp` system ensures delete operations maintain proper ordering relative to document additions:

```mermaid
timeline
    title Opstamp Timeline and Delete Ordering
    
    Opstamp 100 : Add Doc A : Add Doc B
    Opstamp 150 : Delete "term:X"
    Opstamp 200 : Add Doc C
    Opstamp 250 : Commit
    Opstamp 300 : Add Doc D
    Opstamp 350 : Delete "term:Y"
```

### Ordering Rules

| Scenario | Behavior | Reason |
|----------|----------|--------|
| `doc.opstamp < delete.opstamp` | Document **can be** deleted | Delete affects past documents |
| `doc.opstamp >= delete.opstamp` | Document **cannot be** deleted | Delete doesn't affect future documents |
| Multiple deletes | Applied in opstamp order | Maintains temporal consistency |

### Example Scenario

```rust
// opstamp = 100
index_writer.add_document(doc!(field => "value_X"));  // Doc 0, opstamp 100

// opstamp = 150  
index_writer.delete_term(Term::from_field_text(field, "value_X"));

// opstamp = 200
index_writer.add_document(doc!(field => "value_X"));  // Doc 1, opstamp 200

index_writer.commit();  // Both docs indexed, only Doc 0 deleted
```

**Result after commit:**
- Doc 0 (opstamp 100): **Deleted** - added before delete (100 < 150)
- Doc 1 (opstamp 200): **Alive** - added after delete (200 > 150)

This ordering is enforced in `compute_deleted_bitset`:
```rust
// From index_writer.rs:114-118
if doc_opstamps.is_deleted(doc_matching_delete_query, delete_op.opstamp) {
    alive_bitset.remove(doc_matching_delete_query);
    might_have_changed = true;
}
```

**Sources:** [src/indexer/index_writer.rs:95-123](), [src/indexer/doc_opstamp_mapping.rs]() (referenced)

## Delete Files and Storage

### .del File Format

When deletes are committed, the `alive_bitset` is serialized to a `.del` file:

```mermaid
graph TB
    subgraph "Segment Files on Disk"
        Term[".term<br/>term dictionary"]
        Idx[".idx<br/>postings"]
        Store[".store<br/>document store"]
        Fast[".fast<br/>fast fields"]
        Del[".del<br/>alive bitset"]
        Meta["meta.json<br/>includes delete_opstamp"]
    end
    
    Del --> BitsetData["Serialized BitSet<br/>compact binary format"]
    Meta --> DelInfo["delete_opstamp: 150<br/>num_deleted_docs: 42"]
    
    style Del fill:#ffe1e1
```

The `.del` file is created when:
- A segment with deletes is committed
- `advance_deletes` is called and new deletes exist
- The file contains a serialized `BitSet` using tantivy's fastfield encoding

**Sources:** [src/indexer/index_writer.rs:171-176](), [src/fastfield/write_alive_bitset.rs]() (referenced)

### SegmentMeta Delete Information

The `SegmentMeta` tracks delete state:

```rust
struct SegmentMeta {
    // ... other fields ...
    num_deleted_docs: u32,         // Count of deleted documents
    delete_opstamp: Option<Opstamp>, // Opstamp of last delete applied
}
```

This metadata is persisted in `meta.json` and used to:
- Determine if `advance_deletes` needs to run
- Calculate the number of live documents: `max_doc - num_deleted_docs`
- Track which deletes have been applied to each segment

**Sources:** [src/index/segment_meta.rs]() (referenced in [src/indexer/index_writer.rs:154-176]())

## Thread Safety and Concurrency

The delete system is designed to work safely with concurrent indexing:

```mermaid
graph TB
    subgraph "IndexWriter Thread"
        IW["IndexWriter"]
        DQ["DeleteQueue<br/>(shared, thread-safe)"]
        IW --> DQ
    end
    
    subgraph "Worker Thread 1"
        W1["Worker 1"]
        DC1["DeleteCursor 1<br/>(clone of queue cursor)"]
        W1 --> DC1
    end
    
    subgraph "Worker Thread 2"
        W2["Worker 2"]
        DC2["DeleteCursor 2<br/>(clone of queue cursor)"]
        W2 --> DC2
    end
    
    subgraph "Merge Thread"
        MT["Merge Thread"]
        DC3["DeleteCursor 3<br/>(from segment entry)"]
        MT --> DC3
    end
    
    DQ -.shared reference.-> DC1
    DQ -.shared reference.-> DC2
    DQ -.shared reference.-> DC3
    
    style DQ fill:#c8e6c9
```

**Concurrency properties:**

1. **DeleteQueue**: Append-only, uses Arc for shared ownership
2. **DeleteCursor**: Each worker/segment has its own cursor (cloned)
3. **Stamper**: Uses atomic operations to ensure unique, monotonic opstamps
4. **SegmentEntry**: Each segment tracks its own delete state independently
5. **No locks during query execution**: Delete queries execute without holding global locks

**Sources:** [src/indexer/index_writer.rs:414-461](), [src/indexer/stamper.rs]() (referenced)

## Performance Considerations

### Memory Usage

| Component | Memory Impact | Notes |
|-----------|--------------|-------|
| `DeleteQueue` | O(num_deletes) | Shared across all segments |
| `DeleteCursor` | O(1) per segment | Lightweight pointer |
| `alive_bitset` | O(max_doc / 8) bytes | 1 bit per document |
| In-memory vs disk | Uncommitted: RAM<br/>Committed: disk | `.del` files written on commit |

### Query Performance Impact

Deletes affect query performance through `alive_bitset` checks:

```mermaid
flowchart LR
    Query["Execute Query"] --> Postings["Iterate Postings"]
    Postings --> DocId["Get DocId"]
    DocId --> Check{"is_deleted(doc_id)?"}
    Check -->|No| Process["Process document"]
    Check -->|Yes| Skip["Skip to next doc"]
    Process --> Next["Next posting"]
    Skip --> Next
    Next --> Postings
```

**Cost:** O(1) bitset lookup per document checked

**Optimization:** During merges, deleted documents are removed, eliminating the need for bitset checks in the merged segment.

**Sources:** [src/lib.rs:551-560]() (test showing delete checking)

### Lazy Application Benefits

1. **Write amplification**: Avoids rewriting segments for each delete
2. **Batch processing**: Multiple deletes applied together efficiently
3. **Immutability**: Segments remain immutable until merged
4. **Concurrency**: No lock contention during delete operations

### Merge Optimization

Deletes create an incentive to merge segments with many deleted documents:

```
Segment A: 10,000 docs, 8,000 deleted (80% deleted)
Segment B: 10,000 docs, 100 deleted (1% deleted)

-> Merge benefit for A is high (reclaim 80% space)
-> Merge benefit for B is low (reclaim 1% space)
```

The `LogMergePolicy` considers both segment size and delete ratio when selecting merge candidates.

**Sources:** [src/indexer/log_merge_policy.rs]() (referenced in architecture)

## Error Handling

Delete operations can fail at several points:

| Failure Point | Error Type | Recovery |
|--------------|------------|----------|
| Invalid term/query | `TantivyError::InvalidArgument` | Return error to caller |
| Query weight creation | `TantivyError` | Return error, delete not queued |
| Segment read during apply | `io::Error` | Propagate error, may trigger rollback |
| .del file write | `io::Error` | Commit fails, changes rolled back |
| Merge failure | `TantivyError` | Merge aborted, original segments kept |

**Rollback behavior:**

```rust
// From index_writer.rs - rollback clears pending deletes
pub fn rollback(&mut self) -> crate::Result<Opstamp> {
    // Drops IndexWriter, recreates with fresh delete queue
    // All uncommitted deletes are lost
}
```

**Sources:** [src/indexer/index_writer.rs:564-595]()

## Summary

Tantivy's delete system implements a sophisticated lazy deletion model:

1. **Queue-based architecture**: Deletes are queued, not applied immediately
2. **Opstamp ordering**: Ensures consistent delete semantics relative to additions  
3. **Bitset tracking**: Efficiently marks deleted documents using minimal memory
4. **Lazy application**: Deletes applied at commit/merge time to maintain immutability
5. **Physical removal**: Merge operations physically remove deleted documents
6. **Thread-safe design**: Independent cursors per segment enable concurrent operation

This design balances write performance, query performance, and storage efficiency while maintaining strong consistency guarantees.

**Sources:** [src/indexer/index_writer.rs:95-263](), [src/indexer/segment_updater.rs:86-128](), [src/indexer/segment_updater.rs:370-381](), [src/indexer/segment_entry.rs:8-63]()

---

# Page: Schema and Data Model

# Schema and Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/indexer/segment_writer.rs](src/indexer/segment_writer.rs)
- [src/postings/postings_writer.rs](src/postings/postings_writer.rs)
- [src/query/query_parser/query_parser.rs](src/query/query_parser/query_parser.rs)
- [src/schema/field_entry.rs](src/schema/field_entry.rs)
- [src/schema/field_type.rs](src/schema/field_type.rs)
- [src/schema/mod.rs](src/schema/mod.rs)
- [src/schema/schema.rs](src/schema/schema.rs)
- [src/schema/term.rs](src/schema/term.rs)
- [src/schema/text_options.rs](src/schema/text_options.rs)

</details>



## Purpose and Scope

This document describes Tantivy's schema system and how field values are represented and serialized. It covers the `Schema` structure that defines fields and their configurations, the `Term` structure that represents indexed values, and the type system that governs value encoding. For information about how schemas are used during indexing, see [Indexing System](#3). For query parsing and schema field resolution, see [Query System](#5).

---

## Schema Structure

The `Schema` is the central contract between the application and Tantivy's indexing/search systems. It is immutable once built and defines all fields in the index along with their types and indexing options.

### Core Components

```mermaid
graph TB
    APP["Application Code"] --> BUILDER["SchemaBuilder"]
    BUILDER --> SCHEMA["Schema"]
    
    SCHEMA --> INNER["InnerSchema"]
    INNER --> ENTRIES["Vec<FieldEntry>"]
    INNER --> MAP["HashMap<String, Field>"]
    
    ENTRIES --> FE1["FieldEntry"]
    ENTRIES --> FE2["FieldEntry"]
    ENTRIES --> FEN["..."]
    
    FE1 --> NAME1["field name: String"]
    FE1 --> FT1["field_type: FieldType"]
    
    FT1 --> TYPE1["Type (U64, Str, etc.)"]
    FT1 --> OPTIONS1["Options (indexed, stored, fast)"]
    
    MAP --> LOOKUP["Field name → Field"]
    
    FIELD["Field"] --> FIELDID["field_id: u32"]
    
    style SCHEMA fill:#f9f9f9
    style BUILDER fill:#f9f9f9
```

**Schema Construction Flow**

The schema is constructed using the builder pattern:

1. Create `SchemaBuilder` via `Schema::builder()`
2. Add fields via `add_text_field()`, `add_u64_field()`, etc.
3. Each method creates a `FieldEntry` and returns a `Field` handle
4. Call `build()` to produce an immutable `Schema`

**Sources:** [src/schema/schema.rs:32-215](), [src/schema/field_entry.rs:1-135]()

---

## Field and FieldEntry

A `Field` is a lightweight handle (wrapping a `u32` field_id) used throughout the codebase to refer to a field. A `FieldEntry` contains the field's metadata.

```mermaid
graph LR
    FIELD["Field<br/>field_id: u32"] --> |"schema.get_field_entry(field)"| ENTRY["FieldEntry"]
    
    ENTRY --> NAME["name: String"]
    ENTRY --> FIELDTYPE["field_type: FieldType"]
    
    FIELDTYPE --> STR["Str(TextOptions)"]
    FIELDTYPE --> U64["U64(NumericOptions)"]
    FIELDTYPE --> JSON["JsonObject(JsonObjectOptions)"]
    FIELDTYPE --> OTHER["Date, IpAddr, Facet, etc."]
```

**Field Resolution**

The `Schema` provides methods to resolve field names:
- `get_field(name)` - Returns `Field` for exact field name
- `find_field(full_path)` - Splits on non-escaped dots, returns `(Field, json_path)` for JSON fields
- `get_field_entry(field)` - Returns the `FieldEntry` for a `Field` handle

**Sources:** [src/schema/schema.rs:278-370](), [src/schema/field_entry.rs:23-134]()

---

## Type System

Tantivy distinguishes between the **value type** (`Type`) and the **field configuration** (`FieldType`).

### Type Enum

The `Type` enum represents the fundamental data type of a value. Each type has a single-byte code used in serialization.

| Type | Code | Description | Size (bytes) |
|------|------|-------------|--------------|
| `Type::Str` | `'s'` | UTF-8 string | Variable |
| `Type::U64` | `'u'` | Unsigned 64-bit integer | 8 |
| `Type::I64` | `'i'` | Signed 64-bit integer | 8 |
| `Type::F64` | `'f'` | 64-bit floating point | 8 |
| `Type::Bool` | `'o'` | Boolean | 8 (stored as u64) |
| `Type::Date` | `'d'` | DateTime (i64 timestamp) | 8 |
| `Type::Facet` | `'h'` | Hierarchical facet | Variable |
| `Type::Bytes` | `'b'` | Arbitrary byte array | Variable |
| `Type::Json` | `'j'` | JSON path + nested value | Variable |
| `Type::IpAddr` | `'p'` | IPv6 address | 16 |

**Sources:** [src/schema/field_type.rs:48-163]()

### FieldType Enum

`FieldType` wraps a `Type` with configuration options specific to that type:

```mermaid
graph TB
    FIELDTYPE["FieldType"]
    
    FIELDTYPE --> STR["Str(TextOptions)"]
    FIELDTYPE --> U64["U64(NumericOptions)"]
    FIELDTYPE --> I64["I64(NumericOptions)"]
    FIELDTYPE --> F64["F64(NumericOptions)"]
    FIELDTYPE --> BOOL["Bool(NumericOptions)"]
    FIELDTYPE --> DATE["Date(DateOptions)"]
    FIELDTYPE --> FACET["Facet(FacetOptions)"]
    FIELDTYPE --> BYTES["Bytes(BytesOptions)"]
    FIELDTYPE --> JSON["JsonObject(JsonObjectOptions)"]
    FIELDTYPE --> IP["IpAddr(IpAddrOptions)"]
    
    STR --> INDEXING["TextFieldIndexing<br/>- tokenizer<br/>- IndexRecordOption<br/>- fieldnorms"]
    STR --> STORED1["stored: bool"]
    STR --> FAST1["fast: bool"]
    
    U64 --> INDEXED["indexed: bool"]
    U64 --> STORED2["stored: bool"]
    U64 --> FAST2["fast: bool"]
    U64 --> NORM["fieldnorms: bool"]
```

**Sources:** [src/schema/field_type.rs:165-352]()

---

## Field Options

Fields can be configured with multiple indexing strategies using flags and option structs.

### Core Flags

| Flag | Meaning | Applies To |
|------|---------|-----------|
| `INDEXED` | Enables inverted index for searching | All types |
| `STORED` | Stores original value in document store | All types |
| `FAST` | Creates columnar fast field | All types |
| `COERCE` | Coerce values from JSON (e.g., number → string) | Text, Numeric |

**Sources:** [src/schema/flags.rs](), [src/schema/mod.rs:144]()

### IndexRecordOption

For text and JSON fields, `IndexRecordOption` controls what information is stored in the inverted index:

```mermaid
graph LR
    BASIC["IndexRecordOption::Basic<br/>Only presence (DocId)"]
    FREQ["IndexRecordOption::WithFreqs<br/>+ Term frequency"]
    POS["IndexRecordOption::WithFreqsAndPositions<br/>+ Token positions"]
    
    BASIC --> |"Enables"| TERMQ["TermQuery"]
    FREQ --> |"Enables"| BM25["BM25 scoring"]
    POS --> |"Enables"| PHRASE["PhraseQuery"]
    
    style BASIC fill:#f9f9f9
    style FREQ fill:#f9f9f9
    style POS fill:#f9f9f9
```

**Usage Pattern:**
- `Basic` - Minimal footprint, only boolean queries
- `WithFreqs` - Enables BM25 relevance scoring
- `WithFreqsAndPositions` - Required for phrase queries (e.g., `"hello world"`)

**Sources:** [src/schema/index_record_option.rs](), [src/schema/text_options.rs:188-261]()

### TextOptions Configuration

```mermaid
graph TB
    TEXTOPTS["TextOptions"]
    
    TEXTOPTS --> IDX["indexing: Option<TextFieldIndexing>"]
    TEXTOPTS --> ST["stored: bool"]
    TEXTOPTS --> FST["fast: FastFieldTextOptions"]
    TEXTOPTS --> COERCE["coerce: bool"]
    
    IDX --> TOK["tokenizer: String<br/>(e.g., 'default', 'raw')"]
    IDX --> REC["record: IndexRecordOption"]
    IDX --> NORM["fieldnorms: bool"]
    
    FST --> BOOL["IsEnabled(bool)"]
    FST --> TOKTOK["EnabledWithTokenizer<br/>{ with_tokenizer: String }"]
```

**Preset Constants:**
- `TEXT` - Tokenized with positions: `TextFieldIndexing { tokenizer: "default", record: WithFreqsAndPositions, fieldnorms: true }`
- `STRING` - Untokenized: `TextFieldIndexing { tokenizer: "raw", record: Basic, fieldnorms: true }`

**Sources:** [src/schema/text_options.rs:11-349]()

### NumericOptions Configuration

For numeric types (u64, i64, f64, bool), `NumericOptions` provides:
- `indexed` - Whether to index in inverted index
- `stored` - Whether to store in document store  
- `fast` - Whether to create fast field (columnar)
- `fieldnorms` - Whether to compute field norms (for scoring)

**Sources:** [src/schema/numeric_options.rs]()

---

## Term Structure

A `Term` is the fundamental unit in the inverted index, representing a field-value pair in serialized form.

### Term Format

```mermaid
graph LR
    TERM["Term"] --> FIELD["field: Field<br/>(4 bytes when serialized)"]
    TERM --> VALBYTES["serialized_value_bytes: Vec<u8>"]
    
    VALBYTES --> TYPECODE["[0] Type code<br/>(1 byte)"]
    VALBYTES --> PAYLOAD["[1..] Value payload<br/>(variable)"]
```

**Serialized Format (deprecated API):**
```
[field_id: 4 bytes BE][type_code: 1 byte][value_payload: N bytes]
```

**Term Creation Methods:**
- `Term::from_field_text(field, "hello")` - String term
- `Term::from_field_u64(field, 42)` - Numeric term
- `Term::from_field_date(field, datetime)` - Date term
- `Term::from_field_json_path(field, "user.name", expand_dots)` - JSON term

**Sources:** [src/schema/term.rs:17-287]()

### ValueBytes Structure

`ValueBytes` wraps the serialized value (without the field id) and provides typed accessors:

```mermaid
graph TB
    VB["ValueBytes<B: AsRef<[u8]>>"]
    
    VB --> TC["typ_code() → u8"]
    VB --> TYP["typ() → Type"]
    
    VB --> STR["as_str() → Option<&str>"]
    VB --> U64["as_u64() → Option<u64>"]
    VB --> I64["as_i64() → Option<i64>"]
    VB --> JSON["as_json() → Option<(&[u8], ValueBytes)>"]
    VB --> OTHER["as_f64(), as_bool(), as_date(),<br/>as_facet(), as_bytes(), as_ip_addr()"]
```

**Sources:** [src/schema/term.rs:289-527]()

---

## Value Serialization

Tantivy serializes values to ensure lexicographical ordering matches the natural ordering of the type.

### Numeric Types (u64, i64, f64, bool, Date, IpAddr)

All fixed-size numeric types are serialized as **8 bytes in big-endian format** using the `FastValue` trait:

```
[type_code: 1 byte][value_as_u64_be: 8 bytes]
```

- **u64**: Direct `to_be_bytes()`
- **i64**: `(i64 ^ i64::MIN).to_be_bytes()` - XOR with MIN to make ordering work
- **f64**: `f64_to_u64(f64).to_be_bytes()` - Maps to unsigned preserving order
- **bool**: `0u64` or `1u64`
- **Date**: `i64` timestamp (with precision truncation for indexed values)
- **IpAddr**: 16 bytes as `u128` big-endian

**Sources:** [src/fastfield/mod.rs (FastValue trait)](), [src/schema/term.rs:128-191]()

### String and Bytes

- **Type::Str**: UTF-8 bytes directly (no length prefix)
- **Type::Bytes**: Raw bytes directly (no length prefix)
- **Type::Facet**: Encoded hierarchical path with separators

**Sources:** [src/schema/term.rs:196-207]()

### JSON Type Serialization

JSON fields have a unique two-level encoding:

```
[Type::Json code][json_path][JSON_END_OF_PATH][nested_type_code][value_payload]
```

**Example:** For `{"user": {"name": "alice"}}` on field `json_field`:
```
[j][user\x01name\x01][\x00][s][alice]
```

Where:
- `j` = Type::Json code
- `\x01` = JSON_PATH_SEGMENT_SEP
- `\x00` = JSON_END_OF_PATH marker
- `s` = Type::Str code
- `alice` = UTF-8 bytes

**JSON Path Handling:**
- Paths are separated by `\x01` (not `.`)
- The path ends with `\x00` marker
- If `expand_dots_enabled`, literal dots in keys are preserved
- If not, dots must be escaped as `\.` in queries

**Sources:** [src/schema/term.rs:70-113](), [src/json_utils.rs](), [common/src/json_path_writer.rs]()

---

## Schema Field Resolution

The schema provides flexible field resolution to support both regular and JSON fields.

### Field Lookup Process

```mermaid
graph TB
    INPUT["Input: 'user.name'"]
    
    INPUT --> EXACT["Try exact match:<br/>schema.get_field('user.name')"]
    EXACT --> |Found| RETURN1["Return (field, '')"]
    EXACT --> |Not found| SPLIT["Split on unescaped dots:<br/>['user.name'], ['user', 'name']"]
    
    SPLIT --> TRY["Try longest prefix match"]
    TRY --> CHECK1["Check 'user' in fields_map"]
    CHECK1 --> |Found| RETURN2["Return (field, 'name')"]
    CHECK1 --> |Not found| DEFAULT["Try default JSON fields"]
    
    DEFAULT --> RETURN3["Return (default_json_field, 'user.name')"]
    DEFAULT --> |No defaults| ERR["FieldDoesNotExist error"]
```

**locate_splitting_dots Algorithm:**

The function [src/schema/schema.rs:253-276]() identifies positions of unescaped dots:
```
Input: "a\.b.c.d"
Escaped state tracking:
  'a' → '\' → '.' (escaped, skip) → 'b' → '.' (split at pos 4) → 'c' → '.' (split at pos 6) → 'd'
Output: [4, 6]
```

**Sources:** [src/schema/schema.rs:253-345]()

---

## Schema Usage in Indexing

During indexing, `SegmentWriter` uses the schema to determine how to process each field in a document.

### Indexing Dispatch Flow

```mermaid
graph TB
    DOC["Document"] --> SW["SegmentWriter::add_document()"]
    SW --> ITER["Iterate fields in doc"]
    
    ITER --> GETENTRY["schema.get_field_entry(field)"]
    GETENTRY --> CHECK["field_entry.is_indexed()?"]
    CHECK --> |No| SKIP["Skip field"]
    CHECK --> |Yes| MATCH["Match field_entry.field_type()"]
    
    MATCH --> TEXT["FieldType::Str"]
    MATCH --> NUMERIC["FieldType::U64/I64/F64/Bool"]
    MATCH --> DATE["FieldType::Date"]
    MATCH --> FACET["FieldType::Facet"]
    MATCH --> JSON["FieldType::JsonObject"]
    MATCH --> BYTES["FieldType::Bytes"]
    MATCH --> IP["FieldType::IpAddr"]
    
    TEXT --> TOKENIZE["per_field_text_analyzers[field_id]<br/>.token_stream(text)"]
    TOKENIZE --> POSTWRITE["postings_writer.index_text()"]
    
    NUMERIC --> TERM["term_buffer.set_u64(val)"]
    TERM --> SUB["postings_writer.subscribe(doc_id, 0, term, ctx)"]
    
    JSON --> JSONINDEX["index_json_value(doc_id, json_value, ...)"]
```

**Key Points:**
- Schema determines which `PostingsWriter` is used per field type
- Text fields retrieve their tokenizer from `per_field_text_analyzers` (populated from schema in constructor)
- JSON fields recursively index nested values with path prefixes
- Fieldnorms are recorded only if `field_entry.has_fieldnorms()` is true

**Sources:** [src/indexer/segment_writer.rs:73-119](), [src/indexer/segment_writer.rs:147-361]()

### Term Creation During Indexing

The `IndexingTerm` (alias for `Term`) is reused for efficiency:

```mermaid
sequenceDiagram
    participant SW as SegmentWriter
    participant TB as term_buffer (IndexingTerm)
    participant PW as PostingsWriter
    participant CTX as IndexingContext
    
    SW->>TB: clear_with_field(field)
    Note over TB: Sets field, clears value,<br/>keeps type code
    
    alt Text Field
        SW->>TB: append_bytes(token.text)
        Note over TB: Grows serialized_value_bytes
    else Numeric Field
        SW->>TB: set_u64(val) / set_i64(val)
        Note over TB: Overwrites value bytes
    else JSON Field
        SW->>TB: append JSON path bytes
        SW->>TB: append nested type + value
    end
    
    SW->>PW: subscribe(doc_id, pos, term_buffer, ctx)
    PW->>CTX: term_index.mutate_or_create(term.serialized_term(), ...)
    Note over CTX: Stores term in MemoryArena
```

**Sources:** [src/indexer/indexing_term.rs](), [src/indexer/segment_writer.rs:174-341]()

---

## Schema Usage in Query Parsing

The `QueryParser` uses the schema to validate fields, determine types, and generate appropriate `Term` objects for queries.

### Query Field Resolution

```mermaid
graph TB
    QUERY["Query: 'title:hello'"] --> PARSE["QueryParser::parse_query()"]
    PARSE --> LITERAL["UserInputLiteral { field_name: 'title', phrase: 'hello' }"]
    
    LITERAL --> TRIPLET["compute_path_triplets_for_literal()"]
    TRIPLET --> SPLIT["schema.split_full_path('title')"]
    SPLIT --> FOUND["Found: (title_field, '')"]
    
    FOUND --> LEAF["compute_logical_ast_for_leaf(field, '', 'hello', ...)"]
    LEAF --> ENTRY["schema.get_field_entry(field)"]
    ENTRY --> TYPE["Match field_entry.field_type()"]
    
    TYPE --> STRTYPE["FieldType::Str"]
    TYPE --> U64TYPE["FieldType::U64"]
    TYPE --> JSONTYPE["FieldType::JsonObject"]
    
    STRTYPE --> TOK["Get tokenizer from tokenizer_manager"]
    TOK --> TOKENIZE["text_analyzer.token_stream('hello')"]
    TOKENIZE --> TERMS["Generate Term objects"]
    TERMS --> LITERAL1["LogicalLiteral::Term(term)"]
    
    U64TYPE --> PARSENUM["u64::from_str('hello')?"]
    PARSENUM --> |Error| ERR["QueryParserError::ExpectedInt"]
    PARSENUM --> |Ok| TERM["Term::from_field_u64(field, val)"]
```

**Type Validation:**

The query parser enforces type constraints:
- Numeric fields: Must parse as valid u64/i64/f64
- Date fields: Must parse as RFC3339
- IP fields: Must parse as valid IP address
- Boolean fields: Must parse as true/false
- Text fields: Any string accepted (tokenized if indexed)

**Sources:** [src/query/query_parser/query_parser.rs:429-628]()

### Boundary Term Generation for Range Queries

Range queries (`field:[a TO b]`) create boundary terms:

```mermaid
graph LR
    RANGE["RangeQuery: count:[10 TO 100]"] --> LOWER["compute_boundary_term(field, '', '10')"]
    RANGE --> UPPER["compute_boundary_term(field, '', '100')"]
    
    LOWER --> CHECKTYPE["schema.get_field_entry(field).field_type()"]
    CHECKTYPE --> U64["FieldType::U64"]
    U64 --> PARSE["u64::from_str('10') = 10"]
    PARSE --> TERM1["Term::from_field_u64(field, 10)"]
    
    UPPER --> TERM2["Term::from_field_u64(field, 100)"]
    
    TERM1 --> RQ["RangeQuery::new(Bound::Included(term1), Bound::Excluded(term2))"]
    TERM2 --> RQ
```

**Sources:** [src/query/query_parser/query_parser.rs:429-528]()

---

## Field Type Methods

The `FieldType` enum provides query methods for indexing options:

| Method | Returns | Description |
|--------|---------|-------------|
| `value_type()` | `Type` | Returns the underlying value type |
| `is_indexed()` | `bool` | Whether field appears in inverted index |
| `is_stored()` | `bool` | Whether field appears in document store |
| `is_fast()` | `bool` | Whether field has fast field (columnar) |
| `has_fieldnorms()` | `bool` | Whether field norms are computed |
| `index_record_option()` | `Option<IndexRecordOption>` | Returns indexing level for text fields |

**Usage Example from SegmentWriter:**

```rust
let field_entry = schema.get_field_entry(field);
if !field_entry.is_indexed() {
    continue; // Skip non-indexed fields
}
match field_entry.field_type() {
    FieldType::Str(text_options) => {
        let text_indexing = text_options.get_indexing_options()?;
        let tokenizer = tokenizer_manager.get(text_indexing.tokenizer())?;
        // ... tokenize and index
    }
    FieldType::U64(_) => {
        term_buffer.set_u64(value);
        postings_writer.subscribe(doc_id, 0, term_buffer, ctx);
    }
    // ...
}
```

**Sources:** [src/schema/field_type.rs:194-352](), [src/indexer/segment_writer.rs:176-341]()

---

## JSON Field Handling

JSON fields require special handling due to their dynamic schema.

### JSON Path Construction

```mermaid
graph TB
    JSON["JSON: {\"user\": {\"age\": 30}}"] --> FIELD["json_field"]
    
    FIELD --> PATH["JsonPathWriter"]
    PATH --> PUSH1["push('user')"]
    PUSH1 --> PUSH2["push('age')"]
    PUSH2 --> END["set_end()"]
    
    END --> BYTES["as_str() → 'user\x01age\x01\x00'"]
    
    BYTES --> TERM["Term::from_field_json_path(field, 'user.age', expand_dots)"]
    TERM --> APPEND["append_type_and_fast_value(30i64)"]
    
    APPEND --> FINAL["Final Term:<br/>[field][j][user\x01age\x01][\x00][i][30_as_be_bytes]"]
```

**Dynamic Type Handling:**

JSON values are indexed with their runtime type:
- String → `Type::Str`
- Number (integer) → `Type::I64`
- Number (float) → `Type::F64`
- Boolean → `Type::Bool`
- Array → Each element indexed separately with same path
- Object → Recursively processed with extended path

**Sources:** [src/json_utils.rs](), [src/indexer/segment_writer.rs:305-326](), [src/schema/term.rs:70-113]()

### JSON Fast Fields

When a JSON field has `fast: true`, the columnar store automatically detects types and creates appropriate columns:

- Path `"user.age"` with i64 values → Column `"json_field.user.age"` of type `ColumnType::I64`
- Path `"user.name"` with string values → Column `"json_field.user.name"` of type `ColumnType::Str`

Multiple types at the same path create multiple columns with type suffixes.

**Sources:** [src/fastfield/writer.rs](), [columnar crate]()

---

## Summary

The schema and data model system provides:

1. **Schema Definition:** Immutable schema built via `SchemaBuilder`, containing `FieldEntry` objects that define field names, types, and options

2. **Type System:** Separation between `Type` (value type) and `FieldType` (configuration), enabling flexible indexing strategies

3. **Term Serialization:** Terms serialize field values with type tags, ensuring lexicographical ordering matches natural ordering for efficient range queries

4. **Field Options:** Fine-grained control via `INDEXED`, `STORED`, `FAST` flags and type-specific options like `IndexRecordOption` for text fields

5. **JSON Support:** Dynamic schema for JSON fields with path-based indexing and type detection

6. **Integration Points:** Schema governs both indexing (`SegmentWriter`) and querying (`QueryParser`), ensuring type safety and proper term generation

**Key Files:**
- [src/schema/schema.rs:1-413]() - Schema and SchemaBuilder
- [src/schema/term.rs:1-574]() - Term and ValueBytes
- [src/schema/field_type.rs:1-600]() - Type and FieldType enums
- [src/schema/field_entry.rs:1-135]() - FieldEntry
- [src/schema/text_options.rs:1-437]() - Text field configuration
- [src/indexer/segment_writer.rs:147-361]() - Schema usage in indexing
- [src/query/query_parser/query_parser.rs:429-628]() - Schema usage in query parsing

---

# Page: Query System

# Query System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/query/boolean_query/boolean_weight.rs](src/query/boolean_query/boolean_weight.rs)
- [src/query/boolean_query/mod.rs](src/query/boolean_query/mod.rs)
- [src/query/mod.rs](src/query/mod.rs)
- [src/query/term_query/mod.rs](src/query/term_query/mod.rs)
- [src/query/term_query/term_scorer.rs](src/query/term_query/term_scorer.rs)
- [src/query/term_query/term_weight.rs](src/query/term_query/term_weight.rs)
- [src/query/weight.rs](src/query/weight.rs)

</details>



## Purpose and Scope

The Query System is responsible for transforming user search requests into executable scoring computations over document segments. This page describes the core query processing architecture, focusing on the `Query` → `Weight` → `Scorer` hierarchy, the role of `EnableScoring`, and how queries are distributed across segments for parallel execution.

For information about parsing user query strings into `Query` objects, see [Query Grammar and Parsing](#5.1). For details on specific query execution strategies and scorer implementations, see [Query Execution](#5.2). For specialized query types like fuzzy matching and phrase queries, see [Specialized Query Types](#5.3).

## Query Processing Architecture

Tantivy's query system is built around a three-level abstraction that separates query representation from execution:

1. **Query**: A logical representation of a search request, independent of any particular segment
2. **Weight**: A segment-specific specialization of a query that encapsulates scoring parameters
3. **Scorer**: An iterator over matching documents in a segment that can compute relevance scores

This separation enables query reuse across segments, parallel execution, and optimization at each level.

```mermaid
graph TB
    subgraph "Query Construction"
        UserInput["User Query String"]
        QP["QueryParser"]
        QueryObj["Box&lt;dyn Query&gt;"]
    end
    
    subgraph "Weight Creation Per Segment"
        QueryObj --> Weight1["Weight (Segment 1)"]
        QueryObj --> Weight2["Weight (Segment 2)"]
        QueryObj --> WeightN["Weight (Segment N)"]
        
        EnableScoring["EnableScoring"]
        EnableScoring -.-> Weight1
        EnableScoring -.-> Weight2
        EnableScoring -.-> WeightN
    end
    
    subgraph "Scorer Creation"
        Weight1 --> Scorer1["Scorer (Segment 1)"]
        Weight2 --> Scorer2["Scorer (Segment 2)"]
        WeightN --> ScorerN["Scorer (Segment N)"]
        
        SR1["SegmentReader 1"]
        SR2["SegmentReader 2"]
        SRN["SegmentReader N"]
        
        SR1 --> Scorer1
        SR2 --> Scorer2
        SRN --> ScorerN
    end
    
    subgraph "Document Iteration"
        Scorer1 --> DocSet1["DocSet::advance()"]
        Scorer1 --> Score1["Scorer::score()"]
        
        DocSet1 --> Doc1["doc: DocId"]
        Score1 --> ScoreVal["score: Score"]
    end
    
    UserInput --> QP
    QP --> QueryObj
```

**Diagram 1: Query Processing Flow from User Input to Document Scoring**

Sources: [src/query/query.rs](), [src/query/weight.rs:66-133](), [src/query/scorer.rs:8-24]()

## The Query Trait

The `Query` trait represents a logical search operation. It is the primary entry point for search requests and defines how a query is transformed into executable weights for each segment.

| Method | Purpose | Returns |
|--------|---------|---------|
| `weight()` | Creates a segment-independent `Weight` | `Box<dyn Weight>` |
| `query_terms()` | Extracts terms used by the query | Calls callback with terms |
| `count()` | Counts matching documents across all segments | `u32` |
| `explain()` | Explains score for a specific document | `Explanation` |

The `Query` trait is defined in [src/query/query.rs]() and implemented by numerous concrete types exported in [src/query/mod.rs:37-69]().

### Query Type Hierarchy

```mermaid
graph TB
    Query["Query Trait<br/>(src/query/query.rs)"]
    
    Query --> TermQuery["TermQuery<br/>Single term match"]
    Query --> BooleanQuery["BooleanQuery<br/>Boolean combinations"]
    Query --> PhraseQuery["PhraseQuery<br/>Ordered term sequences"]
    Query --> RangeQuery["RangeQuery<br/>Value ranges"]
    Query --> FuzzyQuery["FuzzyTermQuery<br/>Edit distance matching"]
    Query --> RegexQuery["RegexQuery<br/>Pattern matching"]
    Query --> AllQuery["AllQuery<br/>Match all documents"]
    Query --> EmptyQuery["EmptyQuery<br/>Match no documents"]
    Query --> BoostQuery["BoostQuery<br/>Score multiplier wrapper"]
    Query --> ConstScoreQuery["ConstScoreQuery<br/>Fixed score wrapper"]
    Query --> DisjunctionMaxQuery["DisjunctionMaxQuery<br/>Best clause score"]
    Query --> PhrasePrefixQuery["PhrasePrefixQuery<br/>Phrase with prefix"]
    Query --> ExistsQuery["ExistsQuery<br/>Field presence"]
    Query --> MoreLikeThisQuery["MoreLikeThisQuery<br/>Similar documents"]
    Query --> TermSetQuery["TermSetQuery<br/>Term set membership"]
    
    BooleanQuery --> SubQueries["Vec&lt;(Occur, Box&lt;dyn Query&gt;)&gt;"]
    SubQueries --> Must["Occur::Must<br/>AND logic"]
    SubQueries --> Should["Occur::Should<br/>OR logic"]
    SubQueries --> MustNot["Occur::MustNot<br/>NOT logic"]
```

**Diagram 2: Query Type Hierarchy with Concrete Implementations**

Sources: [src/query/mod.rs:37-69](), [src/query/boolean_query/mod.rs](), [src/query/term_query/mod.rs]()

## The Weight Trait

A `Weight` is a query specialized for a particular set of segments. It contains precomputed statistics (like term frequencies and document counts) needed for scoring, and can create `Scorer` instances for individual segments.

**Key Responsibilities:**

- Store scoring parameters (e.g., BM25 weights computed from term statistics)
- Create `Scorer` instances for specific segments
- Provide optimized iteration methods (`for_each`, `for_each_no_score`, `for_each_pruning`)
- Generate score explanations for debugging

```mermaid
graph TB
    Weight["Weight Trait<br/>(src/query/weight.rs:66-133)"]
    
    Weight --> scorer["scorer(reader, boost)<br/>Returns Box&lt;dyn Scorer&gt;"]
    Weight --> explain["explain(reader, doc)<br/>Returns Explanation"]
    Weight --> count["count(reader)<br/>Returns u32"]
    Weight --> for_each["for_each(reader, callback)<br/>Iterate with scores"]
    Weight --> for_each_no_score["for_each_no_score(reader, callback)<br/>Iterate without scores"]
    Weight --> for_each_pruning["for_each_pruning(threshold, reader, callback)<br/>Iterate with pruning"]
    
    subgraph "Concrete Weight Types"
        TermWeight["TermWeight<br/>(term_query/term_weight.rs)"]
        BooleanWeight["BooleanWeight&lt;TScoreCombiner&gt;<br/>(boolean_query/boolean_weight.rs)"]
        Bm25Weight["Bm25Weight<br/>(bm25.rs)"]
    end
    
    Weight -.implements.- TermWeight
    Weight -.implements.- BooleanWeight
    
    TermWeight --> Bm25Weight
```

**Diagram 3: Weight Trait and Key Implementations**

Sources: [src/query/weight.rs:66-133](), [src/query/term_query/term_weight.rs:13-144](), [src/query/boolean_query/boolean_weight.rs:100-378]()

### Weight Creation Process

The transformation from `Query` to `Weight` happens through the `Query::weight()` method, which accepts an `EnableScoring` parameter:

```mermaid
graph LR
    Query["Query::weight(enable_scoring)"]
    
    Query --> CheckScoring{"EnableScoring?"}
    
    CheckScoring -->|"enabled"| ComputeStats["Compute BM25 Statistics<br/>- Term frequencies<br/>- Document counts<br/>- Average field norms"]
    CheckScoring -->|"disabled"| SkipStats["Skip scoring setup<br/>Use constant weights"]
    
    ComputeStats --> CreateWeight["Create Weight<br/>with scoring_enabled=true"]
    SkipStats --> CreateWeight2["Create Weight<br/>with scoring_enabled=false"]
    
    CreateWeight --> Return["Box&lt;dyn Weight&gt;"]
    CreateWeight2 --> Return
```

**Diagram 4: Weight Creation with EnableScoring**

Sources: [src/query/query.rs](), [src/query/term_query/term_weight.rs:95-107](), [src/query/boolean_query/boolean_weight.rs:108-136]()

## The Scorer Trait

A `Scorer` is a segment-specific iterator over matching documents that can compute relevance scores. It extends the `DocSet` trait with scoring capabilities.

**Core Trait Definition:**

[src/query/scorer.rs:11-16]() defines the `Scorer` trait:

```
pub trait Scorer: Downcast + DocSet + 'static {
    fn score(&mut self) -> Score;
}
```

The `Scorer` inherits document iteration capabilities from `DocSet`:
- `doc()`: Returns the current document ID
- `advance()`: Moves to the next matching document
- `seek(target)`: Jumps to a document >= target
- `size_hint()`: Estimates the number of remaining documents

### Scorer Execution Flow

```mermaid
graph TB
    Weight["Weight"]
    SR["SegmentReader"]
    
    Weight --> scorer_method["weight.scorer(reader, boost)"]
    SR --> scorer_method
    
    scorer_method --> Scorer["Box&lt;dyn Scorer&gt;"]
    
    Scorer --> doc["scorer.doc()<br/>Get current DocId"]
    Scorer --> advance["scorer.advance()<br/>Move to next doc"]
    Scorer --> seek["scorer.seek(target)<br/>Jump to target"]
    Scorer --> score["scorer.score()<br/>Compute relevance"]
    
    subgraph "Iteration Pattern"
        Start["doc = scorer.doc()"]
        Check{"doc != TERMINATED?"}
        Process["Process doc<br/>score = scorer.score()"]
        Next["doc = scorer.advance()"]
        
        Start --> Check
        Check -->|"Yes"| Process
        Process --> Next
        Next --> Check
        Check -->|"No"| End["Done"]
    end
```

**Diagram 5: Scorer Creation and Iteration Pattern**

Sources: [src/query/scorer.rs:8-24](), [src/query/weight.rs:72-96](), [src/query/term_query/term_scorer.rs:100-124]()

### Concrete Scorer Implementations

| Scorer Type | Purpose | Implementation |
|-------------|---------|----------------|
| `TermScorer` | Iterates over postings for a single term | [term_query/term_scorer.rs:9-124]() |
| `Intersection<T>` | AND logic - documents matching all sub-scorers | [intersection.rs]() |
| `Disjunction<T>` | OR logic with minimum_match_required | [disjunction.rs]() |
| `BufferedUnionScorer<T>` | Optimized OR with block-based processing | [union.rs]() |
| `RequiredOptionalScorer<T>` | Required + optional clause combination | [reqopt_scorer.rs]() |
| `Exclude<T>` | Filters out documents matching exclusion scorer | [exclude.rs]() |
| `AllScorer` | Matches all documents in segment | [all_query.rs]() |
| `EmptyScorer` | Matches no documents | [empty_query.rs]() |

Sources: [src/query/mod.rs:37-69](), [src/query/term_query/term_scorer.rs](), [src/query/boolean_query/boolean_weight.rs:17-83]()

## EnableScoring Mechanism

The `EnableScoring` struct controls whether queries compute relevance scores or simply iterate over matching documents. This optimization is critical for operations like counting or filtering that don't need scores.

**EnableScoring Modes:**

| Mode | When Used | Impact |
|------|-----------|--------|
| Enabled | TopDocs, aggregations with scoring | Full BM25 computation, fieldnorm reads |
| Disabled | Count collector, existence checks | Constant scores, skip fieldnorm I/O |

**Creation Methods:**

- `EnableScoring::enabled_from_searcher(searcher)`: Enables scoring with searcher statistics
- `EnableScoring::disabled_from_schema(schema)`: Disables scoring

When scoring is disabled, weights skip expensive operations:
- No BM25 statistics computation
- No fieldnorm reads from disk
- Constant score values (typically 1.0)
- Simpler scorer implementations (e.g., `TermScorer` without scoring becomes pure posting iteration)

[src/query/boolean_query/boolean_weight.rs:260-283]() shows how `BooleanWeight` adapts based on `scoring_enabled`:

```
if self.scoring_enabled {
    self.complex_scorer(reader, boost, &self.score_combiner_fn)
} else {
    self.complex_scorer(reader, boost, DoNothingCombiner::default)
}
```

Sources: [src/query/query.rs](), [src/query/term_query/term_weight.rs:95-107](), [src/query/boolean_query/boolean_weight.rs:260-283]()

## Query Execution Across Segments

Queries execute independently on each segment, with results merged by collectors. This enables parallelization and allows each segment to use its local statistics.

```mermaid
graph TB
    subgraph "Searcher Context"
        Searcher["Searcher<br/>(Immutable Snapshot)"]
        SR1["SegmentReader 1"]
        SR2["SegmentReader 2"]
        SRN["SegmentReader N"]
        
        Searcher --> SR1
        Searcher --> SR2
        Searcher --> SRN
    end
    
    subgraph "Query Execution"
        Query["Box&lt;dyn Query&gt;"]
        Query --> weight_call["query.weight(enable_scoring)"]
        weight_call --> Weight["Weight (shared)"]
        
        Weight --> scorer1["weight.scorer(SR1, 1.0)"]
        Weight --> scorer2["weight.scorer(SR2, 1.0)"]
        Weight --> scorerN["weight.scorer(SRN, 1.0)"]
        
        scorer1 --> S1["Scorer 1"]
        scorer2 --> S2["Scorer 2"]
        scorerN --> SN["Scorer N"]
    end
    
    subgraph "Parallel Processing"
        Executor["Executor Thread Pool"]
        
        S1 --> Collector1["SegmentCollector 1"]
        S2 --> Collector2["SegmentCollector 2"]
        SN --> CollectorN["SegmentCollector N"]
        
        Executor -.distributes.- Collector1
        Executor -.distributes.- Collector2
        Executor -.distributes.- CollectorN
    end
    
    subgraph "Result Aggregation"
        Collector1 --> Fruit1["Segment Fruit 1"]
        Collector2 --> Fruit2["Segment Fruit 2"]
        CollectorN --> FruitN["Segment Fruit N"]
        
        Fruit1 --> merge["Collector::merge_fruits()"]
        Fruit2 --> merge
        FruitN --> merge
        
        merge --> Final["Final Result"]
    end
```

**Diagram 6: Query Execution Flow Across Multiple Segments**

Sources: [src/query/weight.rs:66-133](), [src/collector/mod.rs](), Diagram 3 from high-level overview

### Per-Segment Independence

Each segment maintains:
- Its own inverted index with term dictionaries and posting lists
- Independent fast fields for numeric/date access
- Segment-local document IDs (0 to max_doc)
- Optional delete bitsets

Scorers read from these segment-local data structures without coordination. The `SegmentReader` provides access:

```mermaid
graph LR
    Scorer["Scorer"]
    
    Scorer --> InvIndex["inverted_index(field)<br/>SegmentPostings"]
    Scorer --> FastFields["fast_fields()<br/>Columnar access"]
    Scorer --> FieldNorms["fieldnorms_readers()<br/>FieldNormReader"]
    Scorer --> DeleteBitset["alive_bitset()<br/>Optional&lt;AliveBitSet&gt;"]
    
    InvIndex --> Postings["SegmentPostings<br/>Iterator over (doc, freq)"]
    FastFields --> Column["Column&lt;T&gt;<br/>Random access to values"]
    FieldNorms --> NormValue["Field length normalization"]
    DeleteBitset --> Filter["Filter deleted docs"]
```

**Diagram 7: Scorer Access to Segment Data Structures**

Sources: [src/query/term_query/term_weight.rs:113-143](), [src/query/term_query/term_scorer.rs:15-26](), [src/index/segment_reader.rs]()

## Optimization Methods on Weight

The `Weight` trait provides three specialized iteration methods beyond basic `scorer()` creation:

### for_each

Standard iteration with scores: `for_each(reader, callback: &mut dyn FnMut(DocId, Score))`

Used when all matching documents need processing with their scores. The callback receives each `(doc_id, score)` pair.

Implementation in [src/query/weight.rs:89-97]():

```
fn for_each(&self, reader: &SegmentReader, callback: &mut dyn FnMut(DocId, Score))
```

### for_each_no_score

Iteration without score computation: `for_each_no_score(reader, callback: &mut dyn FnMut(&[DocId]))`

Used when only document IDs are needed (e.g., counting, existence checks). Documents are delivered in buffered batches for efficiency.

Implementation in [src/query/weight.rs:101-111]() uses block buffering:

```
let mut buffer = [0u32; COLLECT_BLOCK_BUFFER_LEN];
for_each_docset_buffered(&mut docset, &mut buffer, callback);
```

### for_each_pruning

Iteration with score thresholding: `for_each_pruning(threshold, reader, callback)`

Used for top-k retrieval where only documents scoring above a threshold matter. The callback returns updated thresholds, enabling dynamic pruning. This method enables critical optimizations like BlockWAND.

**BlockWAND Optimization:**

For `BooleanQuery` with OR clauses containing only `TermQuery` instances, [src/query/boolean_query/boolean_weight.rs:361-377]() uses specialized block-level pruning:

```
fn for_each_pruning(&self, threshold, reader, callback) -> Result<()> {
    let scorer = self.complex_scorer(reader, 1.0, &self.score_combiner_fn)?;
    match scorer {
        SpecializedScorer::TermUnion(term_scorers) => {
            block_wand(term_scorers, threshold, callback);
        }
        SpecializedScorer::Other(mut scorer) => {
            for_each_pruning_scorer(scorer.as_mut(), threshold, callback);
        }
    }
}
```

The `block_wand` function uses precomputed block maximum scores to skip entire blocks of documents that cannot exceed the threshold, dramatically reducing score computations for top-k queries.

Sources: [src/query/weight.rs:89-133](), [src/query/boolean_query/boolean_weight.rs:305-377](), [src/query/term_query/term_weight.rs:82-91]()

## Query Composition with BooleanQuery

`BooleanQuery` enables complex query construction by combining sub-queries with `Occur` clauses:

**Occur Types:**

| Occur | Semantics | Scoring Impact |
|-------|-----------|----------------|
| `Occur::Must` | Document must match (AND) | Score contributes to total |
| `Occur::Should` | Document may match (OR) | Score contributes to total |
| `Occur::MustNot` | Document must not match (NOT) | No score contribution |

**Construction Pattern:**

```
BooleanQuery::new(vec![
    (Occur::Must, term_query_a),
    (Occur::Should, term_query_b),
    (Occur::MustNot, term_query_c),
])
```

### Boolean Weight Scorer Selection

[src/query/boolean_query/boolean_weight.rs:138-258]() implements sophisticated scorer selection based on clause combinations:

```mermaid
graph TB
    Start["BooleanWeight::scorer()"]
    
    Start --> PerOccur["Group clauses by Occur type"]
    
    PerOccur --> Must["Must clauses"]
    PerOccur --> Should["Should clauses"]
    PerOccur --> MustNot["MustNot clauses"]
    
    Must --> MustScorer["intersect_scorers()<br/>Intersection scorer"]
    
    Should --> CheckMinMatch{"minimum_number<br/>_should_match"}
    CheckMinMatch -->|"= 0"| ShouldOptional["Optional scorer<br/>RequiredOptionalScorer"]
    CheckMinMatch -->|"= 1"| ShouldRequired["Union scorer<br/>BufferedUnionScorer"]
    CheckMinMatch -->|"> 1"| ShouldDisjunction["Disjunction scorer<br/>with min_match"]
    
    MustNot --> ExcludeScorer["Union of exclusions"]
    
    MustScorer --> Combine["Combine Must + Should"]
    ShouldOptional --> Combine
    ShouldRequired --> Combine
    ShouldDisjunction --> Combine
    
    Combine --> CheckExclude{"Have MustNot?"}
    CheckExclude -->|"Yes"| Exclude["Exclude scorer"]
    CheckExclude -->|"No"| Final["Final scorer"]
    
    ExcludeScorer --> Exclude
    Exclude --> Final
```

**Diagram 8: BooleanWeight Scorer Selection Logic**

**Special Optimizations:**

1. **Term-only unions**: When all OR clauses are `TermQuery` instances, uses `SpecializedScorer::TermUnion` for BlockWAND optimization [boolean_query/boolean_weight.rs:56-76]()

2. **Single clause elimination**: Single `Must` clauses skip wrapper overhead [boolean_query/boolean_weight.rs:264-271]()

3. **Score combiner selection**: Uses `DoNothingCombiner` when `scoring_enabled=false` [boolean_query/boolean_weight.rs:272-282]()

Sources: [src/query/boolean_query/boolean_weight.rs:138-258](), [src/query/boolean_query/mod.rs:1-7](), [src/query/mod.rs:35]()

## Integration with Collectors

Queries don't directly produce results—they produce `Scorer` instances that collectors consume. The separation enables flexible result aggregation strategies:

```mermaid
graph LR
    Weight["Weight"]
    Scorer["Scorer"]
    Collector["Collector"]
    
    Weight -->|"scorer(reader, boost)"| Scorer
    Collector -->|"for_segment(reader)"| SC["SegmentCollector"]
    
    Scorer -->|"doc(), score()"| SC
    
    SC -->|"collect(doc, score)"| Process["Process matches"]
    SC -->|"harvest()"| Fruit["SegmentFruit"]
    
    Fruit -->|"merge_fruits()"| Final["Final Result"]
```

**Diagram 9: Query and Collector Integration**

The collector determines which `Weight` method gets called:
- `TopDocs` → `for_each_pruning()` with BlockWAND
- `Count` → `for_each_no_score()` without scoring
- `FacetCollector` → `for_each()` with scores for ranking within facets

For more on collectors, see [Collector System](#6).

Sources: [src/query/weight.rs:66-133](), [src/collector/mod.rs]()

---

# Page: Query Parsing and Grammar

# Query Grammar and Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [query-grammar/src/infallible.rs](query-grammar/src/infallible.rs)
- [query-grammar/src/lib.rs](query-grammar/src/lib.rs)
- [query-grammar/src/occur.rs](query-grammar/src/occur.rs)
- [query-grammar/src/query_grammar.rs](query-grammar/src/query_grammar.rs)
- [query-grammar/src/user_input_ast.rs](query-grammar/src/user_input_ast.rs)
- [src/query/query_parser/logical_ast.rs](src/query/query_parser/logical_ast.rs)

</details>



This document describes Tantivy's query parsing pipeline, which transforms user query strings into executable query objects. The parsing process consists of two main stages: (1) syntactic parsing using a nom-based grammar parser that produces a `UserInputAst`, and (2) semantic transformation via `QueryParser` that resolves field names, tokenizes text, and produces a `LogicalAst`. This page focuses on the grammar and parsing stages; for information about query execution, see [Query Execution](#5.2).

## Overview of the Parsing Pipeline

The query parsing pipeline transforms a user-provided query string through multiple intermediate representations before producing executable query objects.

### Parsing Pipeline Flow

```mermaid
graph TB
    QueryString["Query String<br/>(e.g., 'title:hello AND body:world')"]
    
    subgraph "Stage 1: Syntactic Parsing"
        Grammar["query_grammar crate<br/>nom-based parser"]
        UserInputAst["UserInputAst<br/>Field-agnostic syntax tree"]
    end
    
    subgraph "Stage 2: Semantic Analysis"
        QueryParser["QueryParser<br/>Field resolution & tokenization"]
        Schema["Schema<br/>Field definitions"]
        TokenizerMgr["TokenizerManager<br/>Text analyzers"]
        LogicalAst["LogicalAst<br/>Field-resolved, tokenized terms"]
    end
    
    subgraph "Stage 3: Query Construction"
        Converter["convert_to_query()<br/>AST to Query conversion"]
        QueryObj["Query trait objects<br/>(BooleanQuery, TermQuery, etc.)"]
    end
    
    QueryString --> Grammar
    Grammar --> UserInputAst
    UserInputAst --> QueryParser
    Schema --> QueryParser
    TokenizerMgr --> QueryParser
    QueryParser --> LogicalAst
    LogicalAst --> Converter
    Converter --> QueryObj
    
    style UserInputAst fill:#f9f9f9
    style LogicalAst fill:#f9f9f9
    style QueryObj fill:#f9f9f9
```

**Stage 1** performs syntactic parsing without knowledge of the index schema. **Stage 2** resolves field references, tokenizes text, and validates field types. **Stage 3** converts the logical AST into concrete query objects (covered in [Query Execution](#5.2)).

Sources: [query-grammar/src/query_grammar.rs:1-900](), [src/query/query_parser/query_parser.rs:1-200](), [query-grammar/src/lib.rs:1-69]()

## Query Grammar Syntax

Tantivy supports a rich query syntax inspired by Lucene. The grammar is implemented using the `nom` parser combinator library in the `query-grammar` crate.

### Supported Query Types

| Query Type | Syntax | Example |
|------------|--------|---------|
| Term Query | `field:term` or `term` | `title:hello`, `world` |
| Phrase Query | `field:"phrase"` | `title:"hello world"` |
| Phrase with Slop | `field:"phrase"~N` | `title:"big wolf"~1` |
| Phrase Prefix | `field:"phrase"*` | `title:"hello wo"*` |
| Range Query | `field:[low TO high]` | `price:[10 TO 100]` |
| Unbounded Range | `field:>value`, `field:<=value` | `price:>50`, `age:<=30` |
| Set Query | `field: IN [a b c]` | `status: IN [active pending]` |
| Boolean AND | `term1 AND term2` | `title:hello AND body:world` |
| Boolean OR | `term1 OR term2` | `title:hello OR title:goodbye` |
| Boolean NOT | `-term` or `NOT term` | `-deleted`, `title:hello NOT title:spam` |
| Required | `+term` | `+required optional` |
| Boost | `term^boost` | `title:important^2.0` |
| Term Group | `field:(term1 term2)` | `title:(hello world)` |
| All Documents | `*` | `*` |
| Regex Query | `field:/pattern/` | `title:/hel+o/` |

Sources: [src/query/query_parser/query_parser.rs:131-203](), [query-grammar/src/query_grammar.rs:449-545]()

### Grammar Parser Implementation

The grammar parser is implemented in `query-grammar/src/query_grammar.rs` using nom parser combinators. The parser has two parallel implementations: strict (fallible) and lenient (infallible).

#### Parser Function Hierarchy

```mermaid
graph TB
    subgraph "Public API"
        parse_to_ast["parse_to_ast()<br/>Strict mode entry"]
        parse_to_ast_lenient["parse_to_ast_lenient()<br/>Lenient mode entry"]
    end
    
    subgraph "Top-Level Parsers"
        ast["ast()<br/>IResult fallible"]
        ast_infallible["ast_infallible()<br/>JResult infallible"]
    end
    
    subgraph "Expression Parsers"
        occur_leaf["occur_leaf()<br/>Parse +/- prefix + leaf"]
        operand_leaf["operand_leaf()<br/>Parse AND/OR + occur + leaf"]
        boosted_leaf["boosted_leaf()<br/>Parse leaf^boost"]
        aggregate["aggregate_binary_expressions()<br/>Combine clauses with operators"]
    end
    
    subgraph "Leaf Parsers (Strict)"
        leaf["leaf()<br/>Parentheses, NOT, literal"]
        literal["literal()<br/>Field resolution + leaf type"]
        term_or_phrase["term_or_phrase()"]
        range["range()"]
        set["set()"]
        term_group["term_group()"]
        regex["regex()"]
    end
    
    subgraph "Leaf Parsers (Lenient)"
        leaf_infallible["leaf_infallible()"]
        literal_infallible["literal_infallible()"]
        term_or_phrase_infallible["term_or_phrase_infallible()"]
        range_infallible["range_infallible()"]
        set_infallible["set_infallible()"]
        term_group_infallible["term_group_infallible()"]
    end
    
    subgraph "Terminal Parsers"
        field_name["field_name()<br/>Parses 'field:'"]
        simple_term["simple_term()<br/>Quoted/unquoted words"]
        word["word()<br/>Validates not AND/OR/NOT"]
        slop_or_prefix_val["slop_or_prefix_val()<br/>Parses ~N or *"]
    end
    
    parse_to_ast --> ast
    parse_to_ast_lenient --> ast_infallible
    
    ast --> occur_leaf
    ast --> operand_leaf
    occur_leaf --> boosted_leaf
    operand_leaf --> aggregate
    boosted_leaf --> leaf
    
    leaf --> literal
    literal --> term_or_phrase
    literal --> range
    literal --> set
    literal --> term_group
    literal --> regex
    
    ast_infallible --> leaf_infallible
    leaf_infallible --> literal_infallible
    literal_infallible --> term_or_phrase_infallible
    literal_infallible --> range_infallible
    literal_infallible --> set_infallible
    literal_infallible --> term_group_infallible
    
    term_or_phrase --> field_name
    term_or_phrase --> simple_term
    simple_term --> word
    term_or_phrase --> slop_or_prefix_val
```

**Key Parser Characteristics:**

1. **Recursive descent**: Higher-level parsers compose lower-level ones via nom combinators
2. **Operator precedence**: Binary operators are handled by `aggregate_binary_expressions()` [query-grammar/src/query_grammar.rs:894-1027](), which processes clauses with AND/OR operators and assigns proper `Occur` values
3. **Parallel implementations**: Most parsers have both strict (`IResult`) and lenient (`JResult`) variants

Sources: [query-grammar/src/query_grammar.rs:29-90](), [query-grammar/src/query_grammar.rs:227-277](), [query-grammar/src/query_grammar.rs:758-818](), [query-grammar/src/query_grammar.rs:894-1027](), [query-grammar/src/query_grammar.rs:1039-1072]()

#### Nom Combinator Usage

The parser uses nom combinators extensively. Common patterns:

| Combinator | Purpose | Example |
|------------|---------|---------|
| `map` | Transform parser output | `map(simple_term, |(delim, text)| UserInputLiteral{...})` |
| `tuple` | Sequence of parsers | `tuple((field_name, multispace0, literal))` |
| `alt` | Try alternatives | `alt((range, set, exists, regex, term_or_phrase))` |
| `delimited` | Parse between delimiters | `delimited(char('('), ast, char(')'))` |
| `preceded` | Skip prefix | `preceded(char('~'), u32)` for slop |
| `terminated` | Skip suffix | `terminated(field_name, char(':'))` |
| `separated_pair` | Parse two items with separator | `separated_pair(lower_bound, tag("TO"), upper_bound)` |
| `opt` | Optional parser | `opt(field_name)` |
| `many0`/`many1` | Repeat parser | `many1(operand_leaf)` for boolean expressions |

Example from `range()` parser [query-grammar/src/query_grammar.rs:453-517]():

```
alt((
    elastic_unbounded_range,  // >=5, <=10, >5, <10
    lower_to_upper            // [5 TO 10], {5 TO 10}
))
```

The `elastic_unbounded_range` uses `preceded(multispace0, alt((tag(">="), tag("<="), tag("<"), tag(">"))))` to parse comparison operators.

Sources: [query-grammar/src/query_grammar.rs:453-517](), [query-grammar/src/query_grammar.rs:227-241](), [query-grammar/src/query_grammar.rs:633-697]()

### Escape Sequences and Special Characters

The parser handles escape sequences to allow special characters in field names and search terms.

#### Special Character Sets

```
SPECIAL_CHARS (field names): + ^ ` : { } " ' [ ] ( ) ! \ * <space>
ESCAPE_IN_WORD (term words):  ^ ` : { } " ' [ ] ( ) \

Field name restrictions: Cannot start with - (minus sign)
```

Defined in [query-grammar/src/query_grammar.rs:23-25]() and [query-grammar/src/query_grammar.rs:46]().

#### Escape Interpretation

The `interpret_escape()` function [query-grammar/src/query_grammar.rs:48-68]() processes backslash escape sequences:

- **Preserved escapes**: `\:`, `\(`, `\)`, `\ ` (whitespace), etc. → backslash removed
- **Unnecessary escapes**: `\a`, `\z` → backslash preserved as literal `\a`, `\z`

This allows queries like `field\:name:value` where the colon is part of the field name, not a separator.

#### Field Name Parsing

The `field_name()` parser [query-grammar/src/query_grammar.rs:29-44]() enforces:

1. First character: Cannot be `-` (would be confused with negation operator)
2. Subsequent characters: Any non-special character or escaped special character
3. Termination: Must end with `:` followed by optional whitespace

Example accepted field names:
- `simple_field:`
- `field\-with\-dashes:`
- `k8s\.node.id:` (escaped dot is part of field name)

Sources: [query-grammar/src/query_grammar.rs:23-68]()

## UserInputAst: Field-Agnostic Representation

The `UserInputAst` is the intermediate representation produced by the grammar parser. It represents the syntactic structure of the query without any knowledge of the index schema.

### UserInputAst Data Structures

```mermaid
classDiagram
    class UserInputAst {
        <<enum>>
        Clause(Vec~Option~Occur~, UserInputAst~)
        Boost(Box~UserInputAst~, f64)
        Leaf(Box~UserInputLeaf~)
    }
    
    class UserInputLeaf {
        <<enum>>
        Literal(UserInputLiteral)
        All
        Range(field, lower, upper)
        Set(field, elements)
        Exists(field)
        Regex(field, pattern)
    }
    
    class UserInputLiteral {
        field_name: Option~String~
        phrase: String
        delimiter: Delimiter
        slop: u32
        prefix: bool
    }
    
    class UserInputBound {
        <<enum>>
        Inclusive(String)
        Exclusive(String)
        Unbounded
    }
    
    class Delimiter {
        <<enum>>
        SingleQuotes
        DoubleQuotes
        None
    }
    
    class Occur {
        <<enum>>
        Should
        Must
        MustNot
    }
    
    UserInputAst --> UserInputLeaf
    UserInputAst --> Occur
    UserInputLeaf --> UserInputLiteral
    UserInputLeaf --> UserInputBound
    UserInputLiteral --> Delimiter
```

Key characteristics of `UserInputAst`:
- **Field-agnostic**: Field names are stored as `Option<String>` without validation
- **Type-agnostic**: Range bounds and literals are stored as strings
- **Preserves syntax**: Delimiter type (quotes vs none) is preserved
- **Boost-aware**: Boost values are captured but not yet applied

Sources: [query-grammar/src/user_input_ast.rs:1-333]()

### Example: Query String to UserInputAst

For the query `title:"hello world"~2 OR price:[10 TO 100]`:

```
UserInputAst::Clause([
    (Some(Occur::Should), UserInputAst::Leaf(
        UserInputLeaf::Literal(UserInputLiteral {
            field_name: Some("title"),
            phrase: "hello world",
            delimiter: Delimiter::DoubleQuotes,
            slop: 2,
            prefix: false
        })
    )),
    (Some(Occur::Should), UserInputAst::Leaf(
        UserInputLeaf::Range {
            field: Some("price"),
            lower: UserInputBound::Inclusive("10"),
            upper: UserInputBound::Inclusive("100")
        }
    ))
])
```

This representation captures the query structure but doesn't resolve field types or tokenize text.

Sources: [query-grammar/src/user_input_ast.rs:207-283]()

## QueryParser: Semantic Analysis and Field Resolution

The `QueryParser` transforms a `UserInputAst` into a `LogicalAst` by performing semantic analysis. This involves field resolution, type validation, tokenization, and term generation.

### QueryParser Configuration

```mermaid
graph TB
    subgraph "QueryParser State"
        Schema["schema: Schema<br/>Field definitions"]
        DefaultFields["default_fields: Vec~Field~<br/>Fields when none specified"]
        TokenizerMgr["tokenizer_manager: TokenizerManager<br/>Text analyzers"]
        Conjunction["conjunction_by_default: bool<br/>Default AND vs OR"]
        Boost["boost: HashMap~Field, Score~<br/>Per-field boost factors"]
        Fuzzy["fuzzy: HashMap~Field, Fuzzy~<br/>Fuzzy query config"]
        RegexAllowed["regexes_allowed: bool<br/>Allow regex queries"]
    end
    
    subgraph "Configuration Methods"
        SetConjunction["set_conjunction_by_default()"]
        SetFieldBoost["set_field_boost()"]
        SetFieldFuzzy["set_field_fuzzy()"]
        AllowRegexes["allow_regexes()"]
    end
    
    SetConjunction --> Conjunction
    SetFieldBoost --> Boost
    SetFieldFuzzy --> Fuzzy
    AllowRegexes --> RegexAllowed
```

The `QueryParser` is constructed with a schema and list of default fields. Configuration methods allow customizing parsing behavior.

Sources: [src/query/query_parser/query_parser.rs:204-330]()

### Field Resolution Process

Field resolution converts field name strings into validated `Field` handles and optionally JSON paths.

```mermaid
graph TB
    FullPath["Full Path String<br/>(e.g., 'json_field.path.to.value')"]
    
    subgraph "Field Resolution"
        SplitPath["split_full_path()<br/>Try to split field.jsonpath"]
        FindField["Schema::find_field()<br/>Locate field by name"]
        LocateDots["locate_splitting_dots()<br/>Find unescaped dots"]
    end
    
    subgraph "Field Types"
        DirectField["Direct Field<br/>(field='json_field', path='')"]
        JsonField["JSON Field with Path<br/>(field='json_field', path='path.to.value')"]
        DefaultFields["Default Fields<br/>Use configured defaults"]
    end
    
    FullPath --> SplitPath
    SplitPath --> FindField
    FindField --> LocateDots
    
    LocateDots --> DirectField
    LocateDots --> JsonField
    FullPath --> DefaultFields
    
    DirectField --> Validated["(Field, json_path: &str)"]
    JsonField --> Validated
    DefaultFields --> Multiple["Vec~(Field, json_path: &str)~"]
```

The resolution algorithm works as follows:

1. **Exact match**: Check if the full path matches a field name exactly [src/schema/schema.rs:326-329]()
2. **Split on dots**: Try splitting at each unescaped `.` character [src/schema/schema.rs:331-343]()
3. **Longest prefix**: Select the longest matching field name prefix [src/schema/schema.rs:332-337]()
4. **Default fields**: If no field specified, use `default_fields` [src/query/query_parser/query_parser.rs:729-737]()

For JSON fields with paths like `k8s\.node.id`, the backslash escapes the dot so it's part of the field name, not a path separator.

Sources: [src/schema/schema.rs:318-345](), [src/query/query_parser/query_parser.rs:270-274](), [src/query/query_parser/query_parser.rs:721-751]()

### Term Generation and Tokenization

Once fields are resolved, the `QueryParser` generates `Term` objects by tokenizing text and encoding values appropriately for each field type.

```mermaid
graph TB
    subgraph "Input Processing"
        UserLiteral["UserInputLiteral<br/>phrase: String"]
        FieldType["Field Type<br/>(Str, U64, Date, Json, etc.)"]
    end
    
    subgraph "Text Field Processing"
        Tokenizer["Get Tokenizer<br/>from TokenizerManager"]
        TokenStream["tokenizer.token_stream(phrase)"]
        GenTerms["Generate Term per token<br/>Term::from_field_text()"]
    end
    
    subgraph "Numeric Field Processing"
        Parse["Parse string to number<br/>u64::from_str()"]
        CreateTerm["Term::from_field_u64()"]
    end
    
    subgraph "JSON Field Processing"
        JsonPath["Append JSON path<br/>Term::from_field_json_path()"]
        DetectType["Auto-detect value type<br/>convert_to_fast_value()"]
        AppendValue["Append type + value<br/>append_type_and_fast_value()"]
    end
    
    subgraph "Output"
        LogicalLiteral["LogicalLiteral::Term(term)<br/>or LogicalLiteral::Phrase"]
    end
    
    UserLiteral --> FieldType
    
    FieldType -->|Str| Tokenizer
    Tokenizer --> TokenStream
    TokenStream --> GenTerms
    GenTerms --> LogicalLiteral
    
    FieldType -->|U64/I64/F64| Parse
    Parse --> CreateTerm
    CreateTerm --> LogicalLiteral
    
    FieldType -->|Json| JsonPath
    JsonPath --> DetectType
    DetectType --> AppendValue
    AppendValue --> LogicalLiteral
```

The `compute_logical_ast_for_leaf()` function [src/query/query_parser/query_parser.rs:530-628]() handles term generation for different field types:

- **Text fields**: Tokenize using configured tokenizer, create a `Term` per token [src/query/query_parser/query_parser.rs:576-599]()
- **Numeric fields**: Parse string and create typed term [src/query/query_parser/query_parser.rs:551-575]()
- **JSON fields**: Parse JSON path, detect value type, encode appropriately [src/query/query_parser/query_parser.rs:600-607]()

For phrases (delimiter != None or slop > 0), multiple terms are collected into a `LogicalLiteral::Phrase`.

Sources: [src/query/query_parser/query_parser.rs:530-628](), [src/indexer/segment_writer.rs:146-343]()

## LogicalAst: Schema-Resolved Representation

The `LogicalAst` is the output of `QueryParser` and represents a fully-resolved, field-validated query with tokenized terms.

### LogicalAst Data Structures

```mermaid
classDiagram
    class LogicalAst {
        <<enum>>
        Clause(Vec~Occur, LogicalAst~)
        Leaf(Box~LogicalLiteral~)
        Boost(Box~LogicalAst~, Score)
    }
    
    class LogicalLiteral {
        <<enum>>
        Term(Term)
        Phrase(terms, slop, prefix)
        Range(lower, upper)
        Set(elements)
        All
        Regex(pattern, field)
    }
    
    class Term {
        field_id: u32
        type_code: u8
        value_bytes: Vec~u8~
    }
    
    class Occur {
        <<enum>>
        Should
        Must
        MustNot
    }
    
    LogicalAst --> LogicalLiteral
    LogicalAst --> Occur
    LogicalLiteral --> Term
```

Key differences from `UserInputAst`:
- **Concrete Terms**: Field references resolved to `Field` handles, values encoded as `Term` bytes
- **Tokenized**: Text fields tokenized into individual terms or phrase term lists
- **Type-validated**: Range bounds and set elements validated against field types
- **No field names**: Field references stored as numeric IDs within `Term` objects

Sources: [src/query/query_parser/logical_ast.rs:1-165]()

### Term Encoding

The `Term` struct [src/schema/term.rs:16-285]() encodes field ID, type code, and value bytes:

```
Term layout: [field_id: 4 bytes][type_code: 1 byte][value_bytes: variable]

Examples:
- Text term:     [field=0][type='s'][utf8 bytes]
- U64 term:      [field=1][type='u'][8-byte big-endian u64]
- JSON term:     [field=2][type='j'][json_path][0x00][type][value]
```

The big-endian encoding for numeric types preserves lexicographical ordering, which is critical for range queries and term dictionary lookup.

Sources: [src/schema/term.rs:16-285](), [src/schema/term.rs:83-175]()

### AST Simplification

The `LogicalAst::simplify()` method [src/query/query_parser/logical_ast.rs:49-75]() optimizes the AST by flattening nested clauses with the same occur:

```
Before: (+(+(a b) c))
After:  (+(a b c))
```

This optimization reduces query tree depth without changing semantics.

Sources: [src/query/query_parser/logical_ast.rs:49-75]()

## Infallible Parsing Infrastructure

The lenient parsing mode is built on an "infallible" parsing infrastructure that allows parsers to always succeed while accumulating errors.

### JResult and Error Accumulation

The infallible infrastructure defines custom types in [query-grammar/src/infallible.rs]():

```
type ErrorList = Vec<LenientErrorInternal>;
type JResult<I, O> = IResult<I, (O, ErrorList), Infallible>;

// Standard nom result:     IResult<Input, Output, Error>
// Infallible result:       IResult<Input, (Output, ErrorList), Infallible>
```

Every infallible parser returns `(output, errors)` tuple wrapped in an `IResult` with `Infallible` error type. The `Infallible` type guarantees the parser never returns `Err(...)` at the top level.

**LenientErrorInternal structure** [query-grammar/src/infallible.rs:12-16]():

```rust
struct LenientErrorInternal {
    pub pos: usize,        // Position from end of string
    pub message: String,   // Error description
}
```

Sources: [query-grammar/src/infallible.rs:1-33]()

### Infallible Combinators

The module provides infallible versions of common nom combinators:

| Combinator | Type | Description |
|------------|------|-------------|
| `opt_i` | `F -> JResult<Option<O>>` | Optional parser, never fails |
| `opt_i_err` | `F, msg -> JResult<Option<O>>` | Optional with error on failure |
| `tuple_infallible` | `(F1, F2, ...) -> JResult<(O1, O2, ...)>` | Sequence of infallible parsers |
| `delimited_infallible` | `(F1, F2, F3) -> JResult<O2>` | Parse between delimiters |
| `separated_list_infallible` | `(sep, F) -> JResult<Vec<O>>` | Separated list |
| `alt_infallible` | `List, default -> JResult<O>` | Try alternatives with fallback |

**Example: `opt_i_err`** [query-grammar/src/infallible.rs:59-79]():

```rust
opt_i_err(char(')'), "expected ')'")
// Returns: (Some(')'), []) if successful
// Returns: (None, [error("expected ')'")]) if missing
```

**Error Accumulation**: The `tuple_infallible` macro [query-grammar/src/infallible.rs:175-223]() automatically concatenates error lists from each sub-parser.

Sources: [query-grammar/src/infallible.rs:48-79](), [query-grammar/src/infallible.rs:136-154](), [query-grammar/src/infallible.rs:261-302](), [query-grammar/src/infallible.rs:365-373]()

### Fallback to Standard Parsing

The `fallible()` combinator [query-grammar/src/infallible.rs:106-118]() converts infallible parsers back to standard nom parsers by discarding accumulated errors:

```rust
fn fallible<I, O>(f: JResult<I, O>) -> IResult<I, O> {
    // Unwraps (output, errors) -> output, discards errors
}
```

This allows mixing infallible and fallible parsers when needed.

Sources: [query-grammar/src/infallible.rs:106-118]()

## Error Handling: Strict vs Lenient Parsing

Tantivy provides two parsing modes with different error handling strategies.

### Parsing Modes Comparison

| Aspect | Strict Mode | Lenient Mode |
|--------|-------------|--------------|
| Entry Point | `QueryParser::parse_query()` | `QueryParser::parse_query_lenient()` |
| Grammar Parser | `parse_query()` in lib.rs | `parse_query_lenient()` in lib.rs |
| Grammar Implementation | `parse_to_ast()` | `parse_to_ast_lenient()` |
| Return Type | `Result<UserInputAst, Error>` | `(UserInputAst, Vec<LenientError>)` |
| On Syntax Error | Fail immediately | Accumulate errors, build partial AST |
| On Field Error | Fail immediately | Replace with empty clause + error |
| Error Type | `Infallible` in grammar parsers | `std::convert::Infallible` |
| Best For | API validation | User-facing search boxes |

### Strict Parsing Flow

**Grammar Level (query-grammar crate):**

```mermaid
graph TB
    QueryString["Query String"]
    parse_to_ast["parse_to_ast()"]
    ast["ast() parser"]
    nom_error["nom::Err?"]
    UserInputAst["UserInputAst"]
    
    QueryString --> parse_to_ast
    parse_to_ast --> ast
    ast --> nom_error
    nom_error -->|Error| GrammarError["Return Err(Error)"]
    nom_error -->|Ok| UserInputAst
```

The `parse_to_ast()` function [query-grammar/src/query_grammar.rs:1074-1077]() directly returns the nom parser result. On failure, returns `Err(nom::Err<nom::error::Error<&str>>)` which is converted to `query_grammar::Error` by the public API [query-grammar/src/lib.rs:22-25]().

**QueryParser Level:**

```mermaid
graph TB
    UserInputAst["UserInputAst"]
    compute_logical_ast["compute_logical_ast()"]
    validation["Field/type validation"]
    error_check["Validation error?"]
    LogicalAst["LogicalAst"]
    
    UserInputAst --> compute_logical_ast
    compute_logical_ast --> validation
    validation --> error_check
    error_check -->|Error| QueryParserError["Return Err(QueryParserError)"]
    error_check -->|Ok| LogicalAst
```

Strict parsing fails immediately on first error without attempting recovery.

Sources: [query-grammar/src/query_grammar.rs:1074-1077](), [query-grammar/src/lib.rs:22-25](), [src/query/query_parser/query_parser.rs:332-390]()

### Lenient Parsing Flow

**Grammar Level (query-grammar crate):**

```mermaid
graph TB
    QueryString["Query String"]
    parse_to_ast_lenient["parse_to_ast_lenient()"]
    ast_infallible["ast_infallible() parser"]
    accumulate["Accumulate errors in ErrorList"]
    position_convert["Convert error positions<br/>end-relative to start-relative"]
    Result["(UserInputAst, Vec&lt;LenientError&gt;)"]
    
    QueryString --> parse_to_ast_lenient
    parse_to_ast_lenient --> ast_infallible
    ast_infallible --> accumulate
    accumulate --> position_convert
    position_convert --> Result
```

The `parse_to_ast_lenient()` function [query-grammar/src/query_grammar.rs:1079-1091]():
1. Calls `ast_infallible()` which returns `JResult<&str, UserInputAst>`
2. Extracts `(ast, errors)` tuple from the infallible result
3. Converts `LenientErrorInternal` (end-relative positions) to `LenientError` (start-relative positions)
4. Always returns `(ast, errors)`, never fails

**Error Position Conversion** [query-grammar/src/infallible.rs:26-33]():
- Internal errors use `pos = remaining_input.len()` (distance from end)
- Public errors use `pos = original_len - internal_pos` (distance from start)

**QueryParser Level:**

```mermaid
graph TB
    UserInputAst["UserInputAst + grammar errors"]
    compute_logical_ast_lenient["compute_logical_ast_lenient()"]
    try_resolve["Try to resolve each clause"]
    on_error["On resolution error"]
    empty_clause["Replace with empty clause<br/>Add error to list"]
    merge_errors["Merge grammar + resolution errors"]
    Result["(LogicalAst, Vec&lt;LenientError&gt;)"]
    
    UserInputAst --> compute_logical_ast_lenient
    compute_logical_ast_lenient --> try_resolve
    try_resolve --> on_error
    on_error --> empty_clause
    empty_clause --> merge_errors
    merge_errors --> Result
```

The `compute_logical_ast_lenient()` wraps field resolution errors and continues parsing [src/query/query_parser/query_parser.rs:112-129](). Empty clauses are filtered during AST simplification.

Sources: [query-grammar/src/query_grammar.rs:1079-1091](), [query-grammar/src/infallible.rs:26-33](), [src/query/query_parser/query_parser.rs:341-410](), [src/query/query_parser/query_parser.rs:112-129]()

### Error Types

**Grammar-Level Errors** [query-grammar/src/infallible.rs:18-24]():

```rust
pub struct LenientError {
    pub pos: usize,        // Character position (0-indexed from start)
    pub message: String,   // Human-readable error description
}
```

Common grammar error messages:
- `"expected word"` - Missing term after field name
- `"expected ')'"` - Unclosed parenthesis
- `"missing delimiter /"` - Unclosed regex
- `"missing keyword TO"` - Malformed range query
- `"parsed keyword NOT as term. It should be quoted"` - Unquoted keyword

**QueryParser-Level Errors** [src/query/query_parser/query_parser.rs:32-107]():

The `QueryParserError` enum defines semantic validation errors:

- `SyntaxError` - Grammar parsing failed (strict mode only)
- `FieldDoesNotExist(String)` - Unknown field name
- `FieldNotIndexed(String)` - Field exists but not indexed
- `NoDefaultFieldDeclared` - No field specified and no defaults configured
- `ExpectedInt/ExpectedFloat/ExpectedBool(String)` - Type mismatch in range/set queries
- `UnknownTokenizer(String, String)` - Tokenizer not registered for field
- `RangeMustNotHavePhrase(String)` - Range bounds cannot be phrases
- `AllButQueryForbidden` - Query is only negative clauses (e.g., `-term`)
- `ExpectedBase64(String)` - Invalid base64 for bytes field

Sources: [query-grammar/src/infallible.rs:18-24](), [src/query/query_parser/query_parser.rs:32-107]()

## JSON Path Handling

JSON fields support path-based querying to target nested values within JSON documents.

### JSON Path Syntax

JSON paths use dot-separated components: `json_field.path.to.value`

- Dots are path separators: `product.price` → field=`product`, path=`price`
- Escaped dots are literal: `k8s\.node.id` → field=`k8s.node`, path=`id`
- Arrays are transparent: `items.name` matches `items[0].name`, `items[1].name`, etc.

### JSON Path Resolution Algorithm

```mermaid
graph TB
    FullPath["Full Path<br/>'json_field.nested.value'"]
    
    subgraph "Resolution Steps"
        TryExact["Try exact field match<br/>fields_map.get(full_path)"]
        SplitDots["locate_splitting_dots()<br/>Find unescaped dots"]
        TryPrefixes["Try prefixes longest-first<br/>(json_field.nested, json_field)"]
        CheckType["Verify field is JSON type"]
    end
    
    subgraph "Result"
        FieldHandle["Field handle"]
        JsonPath["JSON path string<br/>'nested.value'"]
    end
    
    FullPath --> TryExact
    TryExact -->|Found| FieldHandle
    TryExact -->|Not found| SplitDots
    SplitDots --> TryPrefixes
    TryPrefixes --> CheckType
    CheckType --> FieldHandle
    CheckType --> JsonPath
```

The `Schema::find_field()` method [src/schema/schema.rs:318-345]() implements this algorithm. It uses `locate_splitting_dots()` [src/schema/schema.rs:257-276]() to find unescaped dots, then tries each prefix from longest to shortest.

Sources: [src/schema/schema.rs:318-345](), [src/schema/schema.rs:257-276]()

### JSON Term Encoding

Terms for JSON fields have a special encoding that includes the JSON path:

```
JSON Term layout:
[field_id: 4 bytes]
[type_code='j': 1 byte]
[json_path_bytes with internal separators]
[0x00: path terminator]
[value_type_code: 1 byte]
[value_bytes: variable]
```

The `Term::from_field_json_path()` function [src/schema/term.rs:38-58]() creates the path prefix, then `append_type_and_fast_value()` or `append_type_and_str()` [src/schema/term.rs:224-240]() appends the value.

During indexing, JSON paths use internal separators (not dots) and the path ends with a special terminator byte `JSON_END_OF_PATH` [src/schema/term.rs:475-485](). This encoding ensures proper term ordering in the dictionary.

Sources: [src/schema/term.rs:38-82](), [src/schema/term.rs:224-240](), [src/schema/term.rs:475-485]()

## Special Query Handling

### Default Field Behavior

When no field is specified, terms are expanded to all `default_fields`:

```
Query: "hello"
Default fields: [title, body]
Expands to: (title:hello OR body:hello)
```

If `conjunction_by_default` is set, the expansion uses AND instead of OR [src/query/query_parser/query_parser.rs:283-290]().

Sources: [src/query/query_parser/query_parser.rs:721-751]()

### All-Negative Query Prevention

Queries that only contain negative clauses are forbidden: `-title:spam` is invalid. The parser detects this with `all_negative()` [src/query/query_parser/query_parser.rs:221-229]() and adds an implicit `*` (all documents) term [src/query/query_parser/query_parser.rs:232-238]() in lenient mode, or returns an error in strict mode.

Sources: [src/query/query_parser/query_parser.rs:221-238]()

### Field Boost Application

Field-level boosts configured via `set_field_boost()` are multiplied with query-level boosts:

```
QueryParser config: title boost = 2.0
Query: title:hello^1.5
Effective boost: 2.0 * 1.5 = 3.0
```

The boost is applied in `compute_logical_ast_from_leaf_lenient()` [src/query/query_parser/query_parser.rs:753-794]() before constructing the logical AST.

Sources: [src/query/query_parser/query_parser.rs:689-691](), [src/query/query_parser/query_parser.rs:753-794]()

## Example: Complete Parsing Flow

For the query `title:"search engine"~1 OR price:>100`, the complete parsing flow:

### Stage 1: Grammar Parsing → UserInputAst

```
Input: title:"search engine"~1 OR price:>100

UserInputAst::Clause([
    (Some(Occur::Should), UserInputAst::Leaf(
        UserInputLeaf::Literal(UserInputLiteral {
            field_name: Some("title"),
            phrase: "search engine",
            delimiter: DoubleQuotes,
            slop: 1,
            prefix: false
        })
    )),
    (Some(Occur::Should), UserInputAst::Leaf(
        UserInputLeaf::Range {
            field: Some("price"),
            lower: UserInputBound::Exclusive("100"),
            upper: UserInputBound::Unbounded
        }
    ))
])
```

### Stage 2: QueryParser → LogicalAst

```
Resolve "title" → Field(0), get tokenizer "default"
Tokenize "search engine" → ["search", "engine"]
Create phrase terms: [(0, Term(field=0, "search")), (1, Term(field=0, "engine"))]

Resolve "price" → Field(1), validate numeric field
Parse "100" → 100u64
Create term: Term(field=1, 100u64)

LogicalAst::Clause([
    (Occur::Should, LogicalAst::Leaf(
        LogicalLiteral::Phrase {
            terms: [(0, Term{field=0, "search"}), (1, Term{field=0, "engine"})],
            slop: 1,
            prefix: false
        }
    )),
    (Occur::Should, LogicalAst::Leaf(
        LogicalLiteral::Range {
            lower: Bound::Excluded(Term{field=1, 100u64}),
            upper: Bound::Unbounded
        }
    ))
])
```

This `LogicalAst` is then converted to executable `Query` objects in the next stage (see [Query Execution](#5.2)).

Sources: [src/query/query_parser/query_parser.rs:382-390](), [src/query/query_parser/query_parser.rs:530-628](), [src/query/query_parser/query_parser.rs:753-858]()

---

# Page: Query Execution Pipeline

# Query Execution Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/query/boolean_query/boolean_weight.rs](src/query/boolean_query/boolean_weight.rs)
- [src/query/boolean_query/mod.rs](src/query/boolean_query/mod.rs)
- [src/query/mod.rs](src/query/mod.rs)
- [src/query/term_query/mod.rs](src/query/term_query/mod.rs)
- [src/query/term_query/term_scorer.rs](src/query/term_query/term_scorer.rs)
- [src/query/term_query/term_weight.rs](src/query/term_query/term_weight.rs)
- [src/query/weight.rs](src/query/weight.rs)

</details>



This page details the three-stage query execution pipeline: `Query` → `Weight` → `Scorer`. This architecture separates query definition from segment-specific execution, enabling efficient parallel processing across segments. For query parsing and construction, see [Query Parsing and Grammar](#5.1). For BM25 scoring implementation and Block WAND optimization, see [Scoring and Optimizations](#5.3).

## The Three-Trait Architecture

The query execution pipeline consists of three trait levels, each with distinct responsibilities:

### Query Trait

The `Query` trait represents an abstract search query independent of any segment data. It stores query parameters and produces `Weight` instances.

**Responsibilities:**
- Store query definition (terms, clauses, parameters)
- Create segment-specific `Weight` instances
- Extract terms for highlighting/explanation
- Provide query cloning via `QueryClone`

**Examples:** `TermQuery`, `BooleanQuery`, `PhraseQuery`, `RangeQuery`, `FuzzyTermQuery`

### Weight Trait  

The `Weight` trait represents a query specialized for a segment. It computes statistics (e.g., BM25 IDF) and creates `Scorer` instances for document iteration.

**Responsibilities:**
- Hold segment-level statistics for scoring
- Create `Scorer` instances per segment  
- Provide explanations for document scores
- Implement optimized iteration methods

### Scorer Trait

The `Scorer` trait combines `DocSet` (document iteration) with scoring. It iterates matching documents in a segment and computes relevance scores.

**Responsibilities:**
- Iterate through matching documents via `DocSet` interface
- Compute scores for current document
- Support seeking to specific document IDs
- Provide block-level score bounds (for Block WAND)

### Architecture Diagram

```mermaid
graph TB
    APP["Application"]
    Q["Query Trait<br/>(index-wide definition)"]
    W["Weight Trait<br/>(segment-specific)"]
    S["Scorer Trait<br/>(document iteration + scoring)"]
    SEG1["Segment 1"]
    SEG2["Segment 2"]
    SEGN["Segment N"]
    
    APP -->|"create"| Q
    Q -->|"weight(enable_scoring)"| W
    W -->|"scorer(segment_reader, boost)"| S
    
    Q -.->|"parallel"| SEG1
    Q -.->|"parallel"| SEG2  
    Q -.->|"parallel"| SEGN
    
    SEG1 --> W
    SEG2 --> W
    SEG3["Segment 3"] --> W
    
    W --> S
```

**Why This Separation?**

1. **Segment-based parallelism**: Each segment gets independent `Scorer` instances
2. **Statistics isolation**: BM25 statistics computed per-segment, merged at collection
3. **Memory efficiency**: Only active scorers consume memory
4. **Optimization opportunities**: Each stage can specialize for different query types

Sources: [src/query/query.rs](), [src/query/weight.rs:66-133](), [src/query/scorer.rs]()

## Query Type Implementations

### Available Query Types

Tantivy provides numerous `Query` implementations, each with corresponding `Weight` and `Scorer`:

| Query Type | Purpose | Files |
|------------|---------|-------|
| `TermQuery` | Match single term | [src/query/term_query/]() |
| `BooleanQuery` | Combine with AND/OR/NOT | [src/query/boolean_query/]() |
| `PhraseQuery` | Match exact phrase | [src/query/phrase_query/]() |
| `PhrasePrefixQuery` | Phrase with prefix on last term | [src/query/phrase_prefix_query/]() |
| `RangeQuery` | Match value ranges | [src/query/range_query/]() |
| `FuzzyTermQuery` | Match with edit distance | [src/query/fuzzy_query.rs]() |
| `RegexQuery` | Match regular expressions | [src/query/regex_query.rs]() |
| `AllQuery` | Match all documents | [src/query/all_query.rs]() |
| `EmptyQuery` | Match no documents | [src/query/empty_query.rs]() |
| `ExistsQuery` | Match documents with field | [src/query/exist_query.rs]() |
| `BoostQuery` | Multiply query score | [src/query/boost_query.rs]() |
| `ConstScoreQuery` | Replace score with constant | [src/query/const_score_query.rs]() |

Sources: [src/query/mod.rs:1-69]()

### Special Sentinel Queries

`AllQuery` and `EmptyQuery` serve as optimization sentinels:

**AllQuery:**
- Matches all documents in segment
- Returns `AllScorer` that iterates 0..max_doc
- Used when conditions are trivially satisfied

**EmptyQuery:**  
- Matches no documents
- Returns `EmptyScorer` that immediately terminates
- Used when conditions are unsatisfiable

These enable boolean query optimizations where branches collapse to all-or-nothing.

Sources: [src/query/all_query.rs](), [src/query/empty_query.rs]()

## TermQuery: Fundamental Execution

`TermQuery` is the fundamental building block, matching documents containing a specific term.

### Query to Weight Creation

```mermaid
graph TB
    TQ["TermQuery<br/>{term, index_record_option}"]
    STATS["Statistics Gathering"]
    SEARCHER["Searcher<br/>(all segments)"]
    DF["doc_freq: 150"]
    TOTAL["total_docs: 10000"]
    AVGDL["avg_fieldnorm: 100"]
    BM25W["Bm25Weight<br/>{idf: 4.2, avgdl: 100}"]
    TW["TermWeight<br/>{term, bm25_weight, scoring_enabled}"]
    
    TQ -->|"weight(enable_scoring)"| STATS
    STATS --> SEARCHER
    SEARCHER -->|"aggregate"| DF
    SEARCHER -->|"aggregate"| TOTAL
    SEARCHER -->|"aggregate"| AVGDL
    DF --> BM25W
    TOTAL --> BM25W
    AVGDL --> BM25W
    BM25W --> TW
    
    style TQ fill:#f9f9f9
    style TW fill:#f9f9f9
```

**TermWeight Creation Process:**

When `TermQuery::weight(enable_scoring)` is called:

1. **Aggregate statistics** across all segments:
   - Document frequency (how many docs contain term)
   - Total document count
   - Average field length (for BM25 normalization)

2. **Compute BM25 parameters:**
   - IDF (inverse document frequency)
   - Configure k1 and b parameters

3. **Create TermWeight** with term, BM25 weight, and scoring flag

Sources: [src/query/term_query/term_weight.rs:13-18](), [src/query/bm25.rs]()

### Weight to Scorer Creation

```mermaid
graph LR
    TW["TermWeight"]
    SR["SegmentReader"]
    II["InvertedIndex"]
    TI["TermInfo<br/>{doc_freq: 50,<br/>postings_offset: 12480}"]
    SP["SegmentPostings<br/>{block_cursor,<br/>positions}"]
    FNR["FieldNormReader"]
    
    TS["TermScorer<br/>{postings,<br/>fieldnorm_reader,<br/>bm25_weight}"]
    ES["EmptyScorer"]
    AS["AllScorer"]
    
    TW -->|"scorer(reader, boost)"| SR
    SR --> II
    II -->|"get_term_info(term)"| TI
    TI -->|"if found"| SP
    TI -->|"if not found"| ES
    SP -->|"if all docs + no scoring"| AS
    SR --> FNR
    SP --> TS
    FNR --> TS
    
    style TS fill:#f9f9f9
```

**TermWeight Scorer Creation:**

[src/query/term_query/term_weight.rs:179-207]()

```rust
fn specialized_scorer(&self, reader: &SegmentReader, boost: Score) 
    -> Result<TermOrEmptyOrAllScorer> {
    let field = self.term.field();
    let inverted_index = reader.inverted_index(field)?;
    
    // Look up term in segment's inverted index
    let Some(term_info) = inverted_index.get_term_info(&self.term)? else {
        return Ok(TermOrEmptyOrAllScorer::Empty);  // Term not in segment
    };
    
    // Optimization: if term matches all docs and scoring disabled
    if !self.scoring_enabled && term_info.doc_freq == reader.max_doc() {
        return Ok(TermOrEmptyOrAllScorer::AllMatch(
            AllScorer::new(reader.max_doc())
        ));
    }
    
    // Read postings from inverted index
    let segment_postings = inverted_index
        .read_postings_from_terminfo(&term_info, self.index_record_option)?;
    
    // Get field norms for BM25 normalization
    let fieldnorm_reader = self.fieldnorm_reader(reader)?;
    
    // Create scorer
    let similarity_weight = self.similarity_weight.boost_by(boost);
    Ok(TermOrEmptyOrAllScorer::TermScorer(Box::new(
        TermScorer::new(segment_postings, fieldnorm_reader, similarity_weight)
    )))
}
```

Sources: [src/query/term_query/term_weight.rs:36-220]()

### TermScorer Execution

`TermScorer` implements both `DocSet` (iteration) and `Scorer` (scoring):

**Key Components:**
- `postings: SegmentPostings` - Compressed posting list with skip blocks
- `fieldnorm_reader: FieldNormReader` - Document length normalization
- `similarity_weight: Bm25Weight` - Precomputed BM25 parameters

**Core Methods:**

```rust
impl DocSet for TermScorer {
    fn doc(&self) -> DocId { 
        self.postings.doc() 
    }
    
    fn advance(&mut self) -> DocId { 
        self.postings.advance() 
    }
    
    fn seek(&mut self, target: DocId) -> DocId { 
        self.postings.seek(target) 
    }
}

impl Scorer for TermScorer {
    fn score(&mut self) -> Score {
        let fieldnorm_id = self.fieldnorm_reader.fieldnorm_id(self.doc());
        let term_freq = self.postings.term_freq();
        self.similarity_weight.score(fieldnorm_id, term_freq)
    }
}
```

**Additional Methods:**
- `block_max_score()`: Maximum score in current block (for Block WAND)
- `seek_block(target)`: Skip to block containing target (shallow seek)

Sources: [src/query/term_query/term_scorer.rs:1-130]()

## BooleanQuery: Combining Queries

`BooleanQuery` combines multiple queries using boolean logic (AND/OR/NOT).

### Occur Types

Clauses are tagged with `Occur` to specify combination semantics:

```rust
pub enum Occur {
    Must,     // AND - document must match
    Should,   // OR - document should match  
    MustNot,  // NOT - document must not match
}
```

**Semantics:**
- **Must**: All Must clauses must match (intersection)
- **Should**: At least one Should should match (union), OR just boost score if Must exists
- **MustNot**: None of the MustNot clauses can match (exclusion)
- **minimum_number_should_match**: Can require N Should clauses to match

Sources: [query_grammar crate](), [src/query/boolean_query/boolean_query.rs]()

### BooleanQuery to BooleanWeight

```mermaid
graph TB
    BQ["BooleanQuery<br/>{clauses: Vec&lt;(Occur, Box&lt;dyn Query&gt;)&gt;,<br/>minimum_number_should_match}"]
    
    subgraph "Sub-Queries"
        Q1["Query 1<br/>(Must)"]
        Q2["Query 2<br/>(Should)"]
        Q3["Query 3<br/>(MustNot)"]
    end
    
    subgraph "Sub-Weights"
        W1["Weight 1<br/>(Must)"]
        W2["Weight 2<br/>(Should)"]
        W3["Weight 3<br/>(MustNot)"]
    end
    
    BW["BooleanWeight<br/>{weights: Vec&lt;(Occur, Box&lt;dyn Weight&gt;)&gt;,<br/>minimum_number_should_match,<br/>scoring_enabled,<br/>score_combiner_fn}"]
    
    BQ --> Q1
    BQ --> Q2
    BQ --> Q3
    
    Q1 -->|"weight()"| W1
    Q2 -->|"weight()"| W2
    Q3 -->|"weight()"| W3
    
    W1 --> BW
    W2 --> BW
    W3 --> BW
    
    style BQ fill:#f9f9f9
    style BW fill:#f9f9f9
```

Each sub-query creates its own `Weight`, preserving the `Occur` annotation. The `BooleanWeight` holds these weights along with configuration like `minimum_number_should_match` and `scoring_enabled`.

Sources: [src/query/boolean_query/boolean_weight.rs:169-204]()

### BooleanWeight Scorer Creation

The scorer creation involves complex logic with multiple optimizations:

```mermaid
graph TB
    BW["BooleanWeight"]
    
    subgraph "1. Create Sub-Scorers"
        MS["must_scorers: Vec&lt;Scorer&gt;"]
        SS["should_scorers: Vec&lt;Scorer&gt;"]
        MNS["mustnot_scorers: Vec&lt;Scorer&gt;"]
    end
    
    subgraph "2. Remove Special Scorers"
        RAS["Remove AllScorers<br/>(track count)"]
        RES["Remove EmptyScorers<br/>(track count)"]
    end
    
    subgraph "3. Early Exit Checks"
        CHK1["Any Must is Empty?<br/>→ EmptyScorer"]
        CHK2["Any MustNot is All?<br/>→ EmptyScorer"]
        CHK3["Too few Should?<br/>→ EmptyScorer"]
    end
    
    subgraph "4. Combine Scorers"
        INT["Intersection<br/>(Must scorers)"]
        UNION["BufferedUnionScorer<br/>(Should scorers)"]
        REQOPT["RequiredOptionalScorer<br/>(Must + Should)"]
        EXC["Exclude<br/>(result - MustNot)"]
    end
    
    BW --> MS
    BW --> SS
    BW --> MNS
    
    MS --> RAS
    SS --> RAS
    MNS --> RES
    
    RAS --> CHK1
    RES --> CHK2
    RAS --> CHK3
    
    CHK1 -.->|"if ok"| INT
    CHK2 -.->|"if ok"| UNION
    CHK3 -.->|"if ok"| REQOPT
    
    INT --> REQOPT
    UNION --> REQOPT
    REQOPT --> EXC
    MNS --> EXC
    
    style BW fill:#f9f9f9
    style EXC fill:#f9f9f9
```

**Scorer Creation Algorithm:**

[src/query/boolean_query/boolean_weight.rs:206-388]()

1. **Create sub-scorers**: Call `weight.scorer(reader, boost)` for each clause

2. **Group by Occur**: Separate into `must_scorers`, `should_scorers`, `mustnot_scorers`

3. **Remove special scorers** and track counts:
   - Extract `AllScorer` instances (matches all docs)
   - Extract `EmptyScorer` instances (matches no docs)

4. **Early exit checks**:
   - Any Must clause is `EmptyScorer` → return `EmptyScorer`
   - Any MustNot clause is `AllScorer` → return `EmptyScorer` (excluding all)
   - Too few Should scorers for `minimum_number_should_match` → return `EmptyScorer`

5. **Combine Must scorers**:
   - If all removed as `AllScorer` → restore one `AllScorer` (preserve semantics)
   - Otherwise → `intersect_scorers(must_scorers)` creates `Intersection`

6. **Combine Should scorers**:
   - Adjust `minimum_number_should_match` by subtracting removed `AllScorer` count
   - If `minimum_number_should_match == 0` → Should is optional (for scoring only)
   - If `minimum_number_should_match == 1` → Should is required
   - If `minimum_number_should_match == N` → Use `Disjunction` with minimum match
   - If any `AllScorer` removed → union result with `AllScorer` (preserve semantics)

7. **Combine Must and Should**:
   - No Must, no Should → `EmptyScorer`
   - No Must, has Should → Should becomes required scorer
   - Has Must, no Should → Use Must scorer
   - Has Must, optional Should → `RequiredOptionalScorer(must, should)`
   - Has Must, required Should → `Intersection(must, should)`

8. **Apply MustNot**: Wrap final scorer in `Exclude(include, mustnot_scorers)`

Sources: [src/query/boolean_query/boolean_weight.rs:100-541]()

### AllScorer Preservation Logic

Critical correctness issue: When `AllScorer` instances are removed during optimization, semantics must be preserved.

**Problem Example:**

```
Query: (RangeQuery(age > 0) OR TermQuery(name:alice))
```

If all documents have `age > 0`, `RangeQuery` returns `AllScorer`. Naively removing it would reduce to just `TermQuery(name:alice)`, incorrectly excluding documents without "alice".

**Solution:**

[src/query/boolean_query/boolean_weight.rs:100-157]()

```rust
fn effective_must_scorer(
    must_scorers: Vec<Box<dyn Scorer>>,
    removed_all_scorer_count: usize,
    max_doc: DocId,
    num_docs: u32,
) -> Option<Box<dyn Scorer>> {
    if must_scorers.is_empty() {
        if removed_all_scorer_count > 0 {
            // Had AllScorer(s) only - all docs match
            Some(Box::new(AllScorer::new(max_doc)))
        } else {
            None  // No MUST constraint
        }
    } else {
        Some(intersect_scorers(must_scorers, num_docs))
    }
}

fn effective_should_scorer_for_union(
    should_scorer: SpecializedScorer,
    removed_all_scorer_count: usize,
    max_doc: DocId,
    scoring_enabled: bool,
    // ...
) -> SpecializedScorer {
    if removed_all_scorer_count > 0 {
        if scoring_enabled {
            // Union to get score contributions from both
            union(should_scorer, AllScorer::new(max_doc))
        } else {
            // AllScorer alone is sufficient
            AllScorer::new(max_doc)
        }
    } else {
        should_scorer
    }
}
```

**Testing:**

Extensive regression tests ensure correctness:
- [src/query/boolean_query/mod.rs:422-673]() - AllScorer preservation tests
- Tests for SHOULD + AllScorer, MUST + AllScorer, RangeQuery in boolean contexts

Sources: [src/query/boolean_query/boolean_weight.rs:100-157](), [src/query/boolean_query/mod.rs:422-673]()

### Specialized Scorer Types

To avoid performance overhead, `BooleanWeight` uses specialized scorer types:

**SpecializedScorer Enum:**

```rust
enum SpecializedScorer {
    TermUnion(Vec<TermScorer>),      // Specialized for Block WAND
    Other(Box<dyn Scorer>),           // Generic scorer
}
```

This enables keeping `Vec<TermScorer>` unboxed for Block WAND optimization when all Should clauses are term queries with frequencies.

**Intersection Scorers:**

[src/query/intersection.rs]()
- `Intersection<TermScorer>` - Specialized for term-only intersections
- `Intersection<Box<dyn Scorer>>` - Generic intersection

**Union Scorers:**

[src/query/union.rs]()
- `BufferedUnionScorer` - Priority queue merge with `ScoreCombiner`
- Supports `SumCombiner`, `DisjunctionMaxCombiner`, custom combiners

**RequiredOptionalScorer:**

[src/query/reqopt_scorer.rs]()

Combines required scorer (Must) with optional scorer (Should):
1. Iterates through required documents
2. For each, seeks optional scorer to current position
3. Combines scores if optional matches, uses required score otherwise

Sources: [src/query/boolean_query/boolean_weight.rs:17-98](), [src/query/intersection.rs](), [src/query/union.rs](), [src/query/reqopt_scorer.rs]()

## Weight Trait Interface

The `Weight` trait defines the contract for segment-specific execution.

### Core Method Signatures

```rust
pub trait Weight: Send + Sync + 'static {
    fn scorer(&self, reader: &SegmentReader, boost: Score) 
        -> crate::Result<Box<dyn Scorer>>;
    
    fn explain(&self, reader: &SegmentReader, doc: DocId) 
        -> crate::Result<Explanation>;
    
    fn count(&self, reader: &SegmentReader) -> crate::Result<u32>;
    
    fn for_each(&self, reader: &SegmentReader, 
        callback: &mut dyn FnMut(DocId, Score)) -> crate::Result<()>;
    
    fn for_each_no_score(&self, reader: &SegmentReader,
        callback: &mut dyn FnMut(&[DocId])) -> crate::Result<()>;
    
    fn for_each_pruning(&self, threshold: Score, reader: &SegmentReader,
        callback: &mut dyn FnMut(DocId, Score) -> Score) -> crate::Result<()>;
}
```

Sources: [src/query/weight.rs:66-133]()

### Iteration Methods

Weights provide three iteration modes optimized for different collectors:

**1. for_each - Full Scoring**

[src/query/weight.rs:89-97]()

```rust
fn for_each(&self, reader: &SegmentReader, 
    callback: &mut dyn FnMut(DocId, Score)) -> crate::Result<()> {
    let mut scorer = self.scorer(reader, 1.0)?;
    for_each_scorer(scorer.as_mut(), callback);
    Ok(())
}
```

- Calls `callback(doc_id, score)` for every matching document
- Used by collectors needing scores: `TopDocs`, custom scorers
- Default implementation creates scorer and iterates

**2. for_each_no_score - Counting**

[src/query/weight.rs:101-111]()

```rust
fn for_each_no_score(&self, reader: &SegmentReader,
    callback: &mut dyn FnMut(&[DocId])) -> crate::Result<()> {
    let mut docset = self.scorer(reader, 1.0)?;
    let mut buffer = [0u32; COLLECT_BLOCK_BUFFER_LEN];
    for_each_docset_buffered(&mut docset, &mut buffer, callback);
    Ok(())
}
```

- Calls `callback(&[doc_id])` with batches of document IDs
- Used by `Count` collector and filters
- More efficient: no score computation, batched calls

**3. for_each_pruning - Threshold-Based**

[src/query/weight.rs:123-132]()

```rust
fn for_each_pruning(&self, threshold: Score, reader: &SegmentReader,
    callback: &mut dyn FnMut(DocId, Score) -> Score) -> crate::Result<()> {
    let mut scorer = self.scorer(reader, 1.0)?;
    for_each_pruning_scorer(scorer.as_mut(), threshold, callback);
    Ok(())
}
```

- Callback returns updated threshold after processing document
- Only documents with `score > threshold` are passed to callback
- Enables Block WAND optimization: skip blocks with `block_max_score <= threshold`
- Used by `TopDocs` to skip low-scoring documents

### Overriding for Optimization

Weights can override default implementations for performance:

**BooleanWeight Override:**

[src/query/boolean_query/boolean_weight.rs:460-532]()

```rust
fn for_each_pruning(&self, threshold: Score, reader: &SegmentReader,
    callback: &mut dyn FnMut(DocId, Score) -> Score) -> crate::Result<()> {
    let scorer = self.complex_scorer(reader, 1.0, &self.score_combiner_fn)?;
    match scorer {
        SpecializedScorer::TermUnion(term_scorers) => {
            // Use Block WAND for term unions
            super::block_wand(term_scorers, threshold, callback);
        }
        SpecializedScorer::Other(mut scorer) => {
            for_each_pruning_scorer(scorer.as_mut(), threshold, callback);
        }
    }
    Ok(())
}
```

This enables specialized Block WAND algorithm when all Should clauses are term queries.

Sources: [src/query/weight.rs:1-134](), [src/query/boolean_query/boolean_weight.rs:415-533]()

## Scorer Trait and DocSet

The `Scorer` trait extends `DocSet` with scoring capability.

### DocSet Interface

```rust
pub trait DocSet: Send {
    fn advance(&mut self) -> DocId;
    fn seek(&mut self, target: DocId) -> DocId;
    fn doc(&self) -> DocId;
    fn size_hint(&self) -> u32;
    fn fill_buffer(&mut self, buffer: &mut [DocId]) -> usize;
}
```

**Method Semantics:**

- `doc()`: Returns current document ID (or `TERMINATED` if exhausted)
- `advance()`: Moves to next matching document, returns new `doc()`
- `seek(target)`: Jumps to first document >= `target`
- `size_hint()`: Estimated remaining documents (for optimizations)
- `fill_buffer(buffer)`: Batch fill buffer with doc IDs, returns count

**Iteration Pattern:**

```rust
let mut scorer = weight.scorer(reader, 1.0)?;
let mut doc = scorer.doc();
while doc != TERMINATED {
    // Process doc
    doc = scorer.advance();
}
```

Sources: [src/docset.rs]()

### Scorer Trait

```rust
pub trait Scorer: DocSet {
    fn score(&mut self) -> Score;
}
```

The `Scorer` trait adds a single method: `score()` computes the relevance score for `doc()`.

**Important:** `score()` is only valid when `doc() != TERMINATED`. Calling `score()` before first `advance()` or after `TERMINATED` is undefined.

Sources: [src/query/scorer.rs]()

### Common Scorer Implementations

| Scorer Type | Purpose | Implementation Location |
|-------------|---------|------------------------|
| `TermScorer` | Single term match | [src/query/term_query/term_scorer.rs]() |
| `AllScorer` | Match all docs | [src/query/all_query.rs]() |
| `EmptyScorer` | Match no docs | [src/query/empty_query.rs]() |
| `Intersection<T>` | AND multiple scorers | [src/query/intersection.rs]() |
| `BufferedUnionScorer` | OR multiple scorers | [src/query/union.rs]() |
| `Disjunction` | OR with min match | [src/query/disjunction.rs]() |
| `RequiredOptionalScorer` | Must + optional Should | [src/query/reqopt_scorer.rs]() |
| `Exclude` | Include - Exclude | [src/query/exclude.rs]() |
| `ConstScorer` | Fixed score wrapper | [src/query/const_score_query.rs]() |

Sources: [src/query/mod.rs:1-69]()

## Complete Execution Example

Let's trace execution for: `(title:rust OR body:rust) AND category:programming`

### Step 1: Query Construction

```mermaid
graph TB
    ROOT["BooleanQuery<br/>(root)"]
    OR["BooleanQuery<br/>(OR subquery)"]
    TQ1["TermQuery<br/>(title:rust)"]
    TQ2["TermQuery<br/>(body:rust)"]
    TQ3["TermQuery<br/>(category:programming)"]
    
    ROOT -->|"Must"| OR
    ROOT -->|"Must"| TQ3
    OR -->|"Should"| TQ1
    OR -->|"Should"| TQ2
    
    style ROOT fill:#f9f9f9
```

Application creates nested `BooleanQuery` with `TermQuery` leaves.

Sources: [src/query/boolean_query/boolean_query.rs]()

### Step 2: Weight Creation

For each segment, `Query::weight()` creates segment-specific `Weight`:

```mermaid
graph TB
    subgraph "Statistics Collection"
        SEG["All Segments"]
        RUST_TITLE["title:rust<br/>df=120, total=10000"]
        RUST_BODY["body:rust<br/>df=450, total=10000"]
        PROG["category:programming<br/>df=3200, total=10000"]
    end
    
    subgraph "Weights Created"
        ROOT_W["BooleanWeight"]
        OR_W["BooleanWeight (OR)"]
        TW1["TermWeight<br/>(bm25: idf=4.32)"]
        TW2["TermWeight<br/>(bm25: idf=3.11)"]
        TW3["TermWeight<br/>(bm25: idf=1.14)"]
    end
    
    SEG --> RUST_TITLE
    SEG --> RUST_BODY
    SEG --> PROG
    
    RUST_TITLE --> TW1
    RUST_BODY --> TW2
    PROG --> TW3
    
    TW1 --> OR_W
    TW2 --> OR_W
    OR_W --> ROOT_W
    TW3 --> ROOT_W
    
    style ROOT_W fill:#f9f9f9
```

**Weight Creation Process:**

1. Aggregate term statistics from all segments
2. Compute BM25 IDF for each term
3. Create `TermWeight` instances with BM25 parameters
4. Nest `BooleanWeight` instances preserving query structure

Sources: [src/query/bm25.rs](), [src/query/term_query/term_weight.rs](), [src/query/boolean_query/boolean_weight.rs]()

### Step 3: Scorer Creation (Per Segment)

For one segment, `Weight::scorer()` creates segment-specific `Scorer`:

```mermaid
graph TB
    ROOT_W["BooleanWeight"]
    
    subgraph "OR Scorer Creation"
        OR_W["BooleanWeight (OR)"]
        TW1["TermWeight<br/>(title)"]
        TW2["TermWeight<br/>(body)"]
        TS1["TermScorer<br/>(title postings)"]
        TS2["TermScorer<br/>(body postings)"]
        UNION["BufferedUnionScorer<br/>(SumCombiner)"]
        
        OR_W --> TW1
        OR_W --> TW2
        TW1 -->|"read postings"| TS1
        TW2 -->|"read postings"| TS2
        TS1 --> UNION
        TS2 --> UNION
    end
    
    subgraph "AND Combination"
        TW3["TermWeight<br/>(category)"]
        TS3["TermScorer<br/>(category postings)"]
        INTER["Intersection<br/>&lt;Box&lt;dyn Scorer&gt;&gt;"]
        
        TW3 -->|"read postings"| TS3
        UNION -->|"boxed"| INTER
        TS3 -->|"boxed"| INTER
    end
    
    ROOT_W --> OR_W
    ROOT_W --> TW3
    
    style INTER fill:#f9f9f9
```

**Scorer Creation:**

1. OR clause creates `BufferedUnionScorer` from two `TermScorer` instances
2. Category creates `TermScorer`
3. Root creates `Intersection` of union scorer and category scorer

Sources: [src/query/boolean_query/boolean_weight.rs:206-388]()

### Step 4: Document Iteration

The `Intersection` scorer coordinates iteration:

```
Intersection::advance():
  while true:
    doc_left = union_scorer.doc()
    doc_right = category_scorer.seek(doc_left)
    
    if doc_right == doc_left:
      return doc_left  // Both match
    
    if doc_right == TERMINATED:
      return TERMINATED
    
    doc_left = union_scorer.seek(doc_right)
    if doc_left == TERMINATED:
      return TERMINATED
```

**Example Execution:**

```
Initial state:
  union_scorer.doc() = 5
  category_scorer.doc() = 7

Step 1: category_scorer.seek(5) → 7 (not equal)
Step 2: union_scorer.seek(7) → 7 (equal!)
  → return doc 7

Step 3: union_scorer.advance() → 15
  category_scorer.seek(15) → 15 (equal!)
  → return doc 15
```

Sources: [src/query/intersection.rs]()

### Step 5: Score Computation

When collector requests score for doc 7:

```
1. Intersection::score()
     = union_scorer.score() + category_scorer.score()

2. BufferedUnionScorer::score()
     = title_scorer.score() + body_scorer.score()
     = (found in title: 0.0) + (found in body: 2.8)
     = 2.8

3. TermScorer(category)::score()
     = bm25_weight.score(fieldnorm_id, term_freq)
     = 0.9

4. Final: 2.8 + 0.9 = 3.7
```

Sources: [src/query/term_query/term_scorer.rs:122-129](), [src/query/union.rs](), [src/query/intersection.rs]()

## EnableScoring Configuration

The `EnableScoring` struct controls whether scoring is needed throughout the pipeline:

```rust
pub struct EnableScoring<'a> {
    pub is_scoring_enabled: bool,
    // Statistics provider for BM25
    // ...
}
```

**Creation:**
- `EnableScoring::enabled_from_searcher(&searcher)` - Enable scoring
- `EnableScoring::disabled_from_schema(&schema)` - Disable scoring

**Impact on Pipeline:**

1. **Weight creation**: `Query::weight(enable_scoring)` passes flag down
2. **TermWeight optimization**: Can return `AllScorer` when scoring disabled and term matches all docs
3. **BooleanWeight optimization**: Can skip `RequiredOptionalScorer` and return just Must scorer
4. **Score computation**: Skipped entirely when disabled

**Performance Impact:**

Disabling scoring for `Count` queries provides significant speedup:
- No BM25 computation
- No field norm lookups
- Simpler scorer types (e.g., `AllScorer` instead of `TermScorer`)
- No score combining in boolean queries

Sources: [src/query/query.rs](), [src/query/term_query/term_weight.rs:193-197](), [src/query/boolean_query/boolean_weight.rs:309-343]()

## Optimization Patterns

### 1. Early Termination with EmptyScorer

If any Must clause produces `EmptyScorer`, entire boolean query immediately returns `EmptyScorer`:

[src/query/boolean_query/boolean_weight.rs:236-238]()

```rust
if must_special_scorer_counts.num_empty_scorers > 0 {
    return Ok(SpecializedScorer::Other(Box::new(EmptyScorer)));
}
```

### 2. AllScorer Promotion

When scoring disabled and term matches all documents, return `AllScorer` instead of iterating postings:

[src/query/term_query/term_weight.rs:193-197]()

```rust
if !self.scoring_enabled && term_info.doc_freq == reader.max_doc() {
    return Ok(TermOrEmptyOrAllScorer::AllMatch(AllScorer::new(reader.max_doc())));
}
```

### 3. Type-Specialized Scorers

`BooleanWeight` uses `SpecializedScorer` enum to avoid boxing `TermScorer` unions:

[src/query/boolean_query/boolean_weight.rs:17-20]()

```rust
enum SpecializedScorer {
    TermUnion(Vec<TermScorer>),  // Unboxed for Block WAND
    Other(Box<dyn Scorer>),       // Generic boxed scorer
}
```

This enables keeping `Vec<TermScorer>` concrete for Block WAND algorithm.

### 4. Block WAND Optimization

When `for_each_pruning()` is called on boolean query with term-only Should clauses:

[src/query/boolean_query/boolean_weight.rs:522-532]()

```rust
match scorer {
    SpecializedScorer::TermUnion(term_scorers) => {
        super::block_wand(term_scorers, threshold, callback);
    }
    // ...
}
```

Block WAND skips entire posting list blocks when `block_max_score <= threshold`.

### 5. Buffered Iteration

[src/query/weight.rs:23-35]()

```rust
fn for_each_docset_buffered<T: DocSet>(
    docset: &mut T,
    buffer: &mut [DocId; COLLECT_BLOCK_BUFFER_LEN],
    callback: impl FnMut(&[DocId]),
) {
    loop {
        let num_items = docset.fill_buffer(buffer);
        callback(&buffer[..num_items]);
        if num_items != buffer.len() { break; }
    }
}
```

Batching document IDs reduces virtual dispatch overhead and improves cache locality.

Sources: [src/query/weight.rs:1-60](), [src/query/boolean_query/boolean_weight.rs](), [src/query/boolean_query/block_wand.rs]()

## Summary

The Query → Weight → Scorer pipeline architecture provides:

**Separation of Concerns:**
- `Query`: Index-wide query definition
- `Weight`: Segment-specific statistics and configuration
- `Scorer`: Document iteration and scoring

**Key Benefits:**
1. **Parallel execution**: Independent scorers per segment
2. **Optimization opportunities**: Each stage can specialize
3. **Flexible iteration**: Scoring, non-scoring, pruning modes
4. **Type safety**: Concrete types where possible, trait objects where needed

**Implementation Patterns:**
- Trait-based polymorphism with specialized optimizations
- Sentinel scorers (`AllScorer`, `EmptyScorer`) for edge cases
- Lazy scorer creation (only when needed)
- Batch iteration for efficiency
- AllScorer preservation for correctness
- Block WAND for top-K queries

The pipeline enables efficient execution of complex boolean queries across multi-segment indexes while supporting both scored and unscored collection modes.

Sources: [src/query/query.rs](), [src/query/weight.rs](), [src/query/scorer.rs](), [src/query/boolean_query/](), [src/query/term_query/](), [src/query/mod.rs]()

---

# Page: Scoring and Optimizations

# Scoring and Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/query/boolean_query/boolean_weight.rs](src/query/boolean_query/boolean_weight.rs)
- [src/query/boolean_query/mod.rs](src/query/boolean_query/mod.rs)
- [src/query/mod.rs](src/query/mod.rs)
- [src/query/term_query/mod.rs](src/query/term_query/mod.rs)
- [src/query/term_query/term_scorer.rs](src/query/term_query/term_scorer.rs)
- [src/query/term_query/term_weight.rs](src/query/term_query/term_weight.rs)
- [src/query/weight.rs](src/query/weight.rs)

</details>



## Purpose and Scope

This page describes how Tantivy computes relevance scores for matching documents and the optimizations applied during query execution. Topics covered include the BM25 scoring algorithm, the `Scorer` trait hierarchy, specialized scorer implementations (`TermScorer`, `AllScorer`, `EmptyScorer`), the distinction between scoring and non-scoring execution paths, and the Block WAND optimization for efficient top-K retrieval.

For information about the overall query execution pipeline (Query → Weight → Scorer), see [Query Execution Pipeline](#5.2). For details on result collection with and without scores, see [Collector Framework](#6.2).

---

## BM25 Scoring Algorithm

Tantivy implements the BM25 (Best Matching 25) ranking function, a probabilistic information retrieval model widely used in search engines. The `Bm25Weight` struct encapsulates the BM25 parameters and provides score computation.

### BM25 Formula Components

The BM25 score for a term in a document is calculated based on:
- **Term Frequency (TF)**: Number of times the term appears in the document
- **Document Frequency (DF)**: Number of documents containing the term
- **Fieldnorm**: Document length normalization (stored as `fieldnorm_id`)
- **Average Fieldnorm**: Average document length across the segment
- **IDF (Inverse Document Frequency)**: Computed from total document count and term document frequency

```mermaid
graph TB
    subgraph "BM25 Score Calculation"
        TF["Term Frequency<br/>(from postings)"]
        FN["Fieldnorm ID<br/>(from fieldnorm reader)"]
        DF["Document Frequency<br/>(from term info)"]
        AVGFN["Average Fieldnorm<br/>(segment statistic)"]
        
        BM25["Bm25Weight::score()"]
        
        TF --> BM25
        FN --> BM25
        DF --> IDF["IDF Component<br/>log((N - df + 0.5) / (df + 0.5))"]
        IDF --> BM25
        AVGFN --> BM25
        
        BM25 --> SCORE["Final Score"]
    end
    
    subgraph "BM25 Parameters"
        K1["k1 = 1.2<br/>(term saturation)"]
        B["b = 0.75<br/>(length normalization)"]
        K1 --> BM25
        B --> BM25
    end
```

**Diagram: BM25 Score Components and Parameters**

The `Bm25Weight` struct is created during the query → weight transformation and carries these statistics for efficient score computation during document iteration.

**Sources:** [src/query/bm25.rs](), [src/query/term_query/term_scorer.rs:85-89]()

---

## Scorer Trait and Implementations

The `Scorer` trait extends `DocSet` to add scoring capabilities. All scorers can iterate documents, but only scorers with scoring enabled compute actual relevance scores.

### Scorer Trait Hierarchy

```mermaid
graph TB
    DocSet["DocSet trait<br/>doc() / advance() / seek()"]
    Scorer["Scorer trait<br/>extends DocSet<br/>+ score()"]
    
    DocSet --> Scorer
    
    Scorer --> TermScorer["TermScorer<br/>(single term matching)"]
    Scorer --> Intersection["Intersection&lt;S&gt;<br/>(AND logic)"]
    Scorer --> Union["BufferedUnionScorer<br/>(OR logic with buffering)"]
    Scorer --> Disjunction["Disjunction<br/>(OR with min match)"]
    Scorer --> ReqOpt["RequiredOptionalScorer<br/>(MUST + SHOULD)"]
    Scorer --> Exclude["Exclude<br/>(MUST_NOT logic)"]
    Scorer --> AllScorer["AllScorer<br/>(optimization: all docs)"]
    Scorer --> EmptyScorer["EmptyScorer<br/>(optimization: no docs)"]
    Scorer --> ConstScorer["ConstScorer<br/>(constant score)"]
```

**Diagram: Scorer Trait Hierarchy**

### TermScorer: The Fundamental Scorer

`TermScorer` is the core scorer implementation for term queries. It wraps a `SegmentPostings` to iterate matching documents and uses `FieldNormReader` and `Bm25Weight` to compute scores.

| Component | Purpose |
|-----------|---------|
| `SegmentPostings` | Provides document IDs and term frequencies via block-compressed posting lists |
| `FieldNormReader` | Maps document IDs to fieldnorm IDs for length normalization |
| `Bm25Weight` | Encapsulates BM25 parameters and scoring logic |
| `block_max_score()` | Pre-computed maximum score for current block (used by Block WAND) |

```mermaid
graph LR
    TermScorer["TermScorer"]
    Postings["SegmentPostings<br/>(block cursor)"]
    FNReader["FieldNormReader"]
    BM25W["Bm25Weight"]
    
    TermScorer --> Postings
    TermScorer --> FNReader
    TermScorer --> BM25W
    
    Postings --> Doc["doc() / term_freq()"]
    FNReader --> FNID["fieldnorm_id(doc)"]
    BM25W --> ScoreCalc["score(fnid, tf)"]
    
    Doc --> Score["score() method"]
    FNID --> Score
    ScoreCalc --> Score
```

**Diagram: TermScorer Internal Structure**

**Key Methods:**
- `score()`: Computes BM25 score for current document [src/query/term_query/term_scorer.rs:124-128]()
- `block_max_score()`: Returns maximum possible score in current block for pruning [src/query/term_query/term_scorer.rs:71-75]()
- `term_freq()`: Returns term frequency in current document [src/query/term_query/term_scorer.rs:77-79]()

**Sources:** [src/query/term_query/term_scorer.rs:8-130](), [src/query/scorer.rs]()

---

## Scoring vs Non-Scoring Execution Paths

Tantivy optimizes query execution by separating scoring and non-scoring paths. When scores are not needed (e.g., for `Count` collector or certain filters), the system uses optimized non-scoring implementations.

### EnableScoring Flag

The `EnableScoring` enum controls whether scoring is enabled during weight creation:

```mermaid
graph TB
    Query["Query"]
    Weight["Weight::scorer()"]
    
    Query --> |"weight(EnableScoring)"| Weight
    
    EnableScoring["EnableScoring enum"]
    Enabled["enabled_from_searcher()"]
    Disabled["disabled_from_schema()"]
    
    EnableScoring --> Enabled
    EnableScoring --> Disabled
    
    Enabled --> Scoring["Scoring Path<br/>- Compute BM25<br/>- Use FieldNormReader<br/>- RequiredOptionalScorer"]
    Disabled --> NonScoring["Non-Scoring Path<br/>- Skip score computation<br/>- Use AllScorer optimization<br/>- Return TermScorer only"]
```

**Diagram: Scoring vs Non-Scoring Path Selection**

### Optimizations in Non-Scoring Mode

When scoring is disabled (`EnableScoring::disabled_from_schema`), several optimizations apply:

1. **AllScorer Substitution**: When a term matches all documents, `TermWeight` returns `AllScorer` instead of `TermScorer` [src/query/term_query/term_weight.rs:193-197]()

2. **Simplified Boolean Logic**: `BooleanWeight` can skip `RequiredOptionalScorer` and return only the required clause [src/query/boolean_query/boolean_weight.rs:98-102]()

3. **No Fieldnorm Reading**: `FieldNormReader` returns a constant value, avoiding disk I/O [src/query/term_query/term_weight.rs:218]()

4. **DoNothingCombiner**: Score combination uses a no-op implementation instead of `SumCombiner` [src/query/boolean_query/boolean_weight.rs:433-436]()

**Sources:** [src/query/query.rs](), [src/query/term_query/term_weight.rs:179-207](), [src/query/boolean_query/boolean_weight.rs:427-437]()

---

## Query Weight Optimizations

`BooleanWeight` applies several optimizations during scorer construction to reduce execution overhead.

### AllScorer and EmptyScorer Edge Cases

Special scorers handle degenerate cases efficiently:

| Scorer | When Used | Behavior |
|--------|-----------|----------|
| `AllScorer` | Query matches all documents (e.g., range covering all values) | Iterates doc IDs 0..max_doc without checking inverted index |
| `EmptyScorer` | Query matches no documents (e.g., term not in index) | Immediately returns `TERMINATED` |

### BooleanWeight Optimization Logic

The `BooleanWeight::complex_scorer()` method performs several optimizations:

```mermaid
graph TB
    Start["complex_scorer()"]
    
    Start --> RemoveSpecial["remove_and_count_all_and_empty_scorers()<br/>for MUST, SHOULD, MUST_NOT clauses"]
    
    RemoveSpecial --> CheckEmpty{"Any EmptyScorer<br/>in MUST?"}
    CheckEmpty -->|Yes| ReturnEmpty["Return EmptyScorer"]
    CheckEmpty -->|No| CheckMustNot
    
    CheckMustNot{"Any AllScorer<br/>in MUST_NOT?"}
    CheckMustNot -->|Yes| ReturnEmpty2["Return EmptyScorer<br/>(excludes everything)"]
    CheckMustNot -->|No| CheckMinMatch
    
    CheckMinMatch{"min_should_match ><br/>num_should_scorers?"}
    CheckMinMatch -->|"Greater"| ReturnEmpty3["Return EmptyScorer<br/>(impossible to satisfy)"]
    CheckMinMatch -->|"OK"| BuildScorer
    
    BuildScorer["Build scorer hierarchy:<br/>- effective_must_scorer()<br/>- effective_should_scorer_for_union()<br/>- Handle AllScorer removal"]
    
    BuildScorer --> Return["Return SpecializedScorer"]
```

**Diagram: BooleanWeight Optimization Decision Tree**

### AllScorer Preservation

A critical optimization ensures `AllScorer` semantics are preserved when removed from clause lists. If an `AllScorer` is removed from SHOULD clauses (optimization), the result must still match all documents. The `effective_should_scorer_for_union()` function handles this [src/query/boolean_query/boolean_weight.rs:130-157]():

```mermaid
graph TB
    RemoveAll["AllScorer removed<br/>from SHOULD clauses"]
    
    RemoveAll --> CheckScoring{"scoring_enabled?"}
    
    CheckScoring -->|Yes| Union["Union remaining SHOULD<br/>with AllScorer<br/>(need score contributions)"]
    CheckScoring -->|No| JustAll["Return AllScorer alone<br/>(scores not needed)"]
    
    Union --> Result["All docs matched<br/>with correct scores"]
    JustAll --> Result
```

**Diagram: AllScorer Preservation in Boolean Queries**

**Sources:** [src/query/boolean_query/boolean_weight.rs:100-413](), [src/query/all_query.rs](), [src/query/empty_query.rs]()

---

## Block WAND Optimization

Block WAND (Weak AND) is an optimization for top-K retrieval that skips documents known to have scores below the current threshold. It leverages pre-computed maximum scores per posting list block.

### Block WAND Concept

Traditional top-K retrieval scores all matching documents. Block WAND improves efficiency by:
1. Maintaining a dynamic score threshold (minimum score in current top-K heap)
2. Computing upper bounds on document scores without full scoring
3. Skipping entire blocks when their maximum possible score cannot beat the threshold

```mermaid
graph TB
    subgraph "Traditional Approach"
        T1["Score all<br/>matching docs"]
        T2["Keep top-K<br/>in heap"]
        T1 --> T2
    end
    
    subgraph "Block WAND Approach"
        W1["For each posting list:<br/>check block_max_score()"]
        W2{"block_max ><br/>threshold?"}
        W3["Skip entire block<br/>(seek to next block)"]
        W4["Score docs in block<br/>update threshold"]
        
        W1 --> W2
        W2 -->|No| W3
        W2 -->|Yes| W4
        W4 --> W1
    end
```

**Diagram: Block WAND vs Traditional Scoring**

### Block Maximum Score Storage

During indexing, the `SegmentWriter` computes and stores the maximum BM25 score achievable in each 128-document block. This is stored in the posting list metadata as a `(fieldnorm_id, term_freq)` pair that maximizes the score given the segment's average fieldnorm [src/query/term_query/term_scorer.rs:58-70]().

### Block WAND Implementation

The `block_wand()` function implements Block WAND for unions of term queries:

```mermaid
graph TB
    Init["block_wand(term_scorers, threshold)"]
    
    Init --> Heap["Build min-heap of scorers<br/>ordered by doc()"]
    
    Heap --> Loop["Main loop"]
    
    Loop --> PivotCalc["Calculate pivot:<br/>K-th smallest doc ID<br/>where K = num terms"]
    
    PivotCalc --> ScoreSum["Sum block_max_score()<br/>for scorers with doc() <= pivot"]
    
    ScoreSum --> Check{"sum > threshold?"}
    
    Check -->|No| Advance["Advance lowest scorer<br/>to pivot + 1"]
    Check -->|Yes| ScoreBlock["Score all docs at pivot<br/>update threshold if needed"]
    
    Advance --> Loop
    ScoreBlock --> Loop
    
    Loop --> Done{"All scorers<br/>TERMINATED?"}
    Done -->|Yes| End["Return"]
    Done -->|No| Loop
```

**Diagram: Block WAND Algorithm Flow**

**Key Functions:**
- `block_wand()`: Main Block WAND implementation for multiple term scorers [src/query/boolean_query/block_wand.rs]()
- `block_wand_single_scorer()`: Simplified version for single term queries [src/query/boolean_query/block_wand.rs]()
- `TermScorer::block_max_score()`: Returns pre-computed maximum score for current block [src/query/term_query/term_scorer.rs:71-75]()

### Weight::for_each_pruning Method

The `Weight` trait provides `for_each_pruning()` to enable Block WAND optimization:

```mermaid
graph LR
    TopDocs["TopDocs Collector"]
    Weight["Weight::for_each_pruning()"]
    Callback["Callback closure<br/>updates heap threshold"]
    
    TopDocs --> |"initial threshold"| Weight
    Weight --> Callback
    Callback --> |"new threshold"| Weight
    
    Weight --> SpecCheck{"SpecializedScorer<br/>type?"}
    SpecCheck -->|"TermUnion"| WAND["block_wand()"]
    SpecCheck -->|"Other"| Fallback["for_each_pruning_scorer()"]
```

**Diagram: Integration of Block WAND with TopDocs Collection**

The `BooleanWeight::for_each_pruning()` method detects when it has a `SpecializedScorer::TermUnion` and calls `block_wand()` instead of the generic pruning implementation [src/query/boolean_query/boolean_weight.rs:516-532]().

**Sources:** [src/query/boolean_query/block_wand.rs](), [src/query/boolean_query/boolean_weight.rs:516-532](), [src/query/term_query/term_weight.rs:118-141](), [src/query/weight.rs:37-60]()

---

## Score Combination

When combining scores from multiple clauses (e.g., OR queries, MUST + SHOULD), Tantivy uses `ScoreCombiner` implementations.

### ScoreCombiner Trait

The `ScoreCombiner` trait defines how scores are aggregated:

| Implementation | Use Case | Behavior |
|----------------|----------|----------|
| `SumCombiner` | Default for OR and MUST+SHOULD | Sums scores from all matching clauses |
| `DisjunctionMaxCombiner` | DisMax queries | Takes maximum score among clauses |
| `DoNothingCombiner` | Non-scoring path | No-op implementation for performance |

```mermaid
graph TB
    Multi["Multiple matching clauses"]
    
    Multi --> Combiner["ScoreCombiner"]
    
    Combiner --> Sum["SumCombiner<br/>score = Σ(clause_scores)"]
    Combiner --> Max["DisjunctionMaxCombiner<br/>score = max(clause_scores)"]
    Combiner --> NoOp["DoNothingCombiner<br/>score = 1.0 (ignored)"]
    
    Sum --> Union["BufferedUnionScorer"]
    Sum --> ReqOpt["RequiredOptionalScorer"]
    Max --> DisMax["DisjunctionMaxQuery"]
```

**Diagram: ScoreCombiner Implementations and Usage**

### RequiredOptionalScorer

The `RequiredOptionalScorer` efficiently handles MUST + SHOULD combinations where the MUST clause determines matching but SHOULD clauses contribute to scoring:

```mermaid
graph LR
    ReqOpt["RequiredOptionalScorer"]
    
    ReqOpt --> Required["Required Scorer<br/>(MUST clause)"]
    ReqOpt --> Optional["Optional Scorer<br/>(SHOULD clause)"]
    ReqOpt --> Combiner["ScoreCombiner"]
    
    Required --> |"determines doc iteration"| Iterate["advance() / seek()"]
    Optional --> |"synchronized to required.doc()"| Sync["seek to match required"]
    
    Iterate --> Score["score() method"]
    Sync --> Score
    Combiner --> Score
    
    Score --> Combined["Combined score:<br/>required.score() + optional.score()"]
```

**Diagram: RequiredOptionalScorer Structure**

When scoring is disabled, `BooleanWeight` returns only the required scorer, skipping the optional scorer entirely [src/query/boolean_query/boolean_weight.rs:340-342]().

**Sources:** [src/query/score_combiner.rs](), [src/query/reqopt_scorer.rs](), [src/query/boolean_query/boolean_weight.rs:309-344]()

---

## SpecializedScorer for Term Unions

`BooleanWeight` uses a `SpecializedScorer` enum to enable Block WAND for unions of term queries:

```mermaid
graph TB
    Analyze["BooleanWeight analyzes<br/>SHOULD clause scorers"]
    
    Analyze --> Check{"All scorers<br/>are TermScorer?"}
    
    Check -->|Yes| CheckFreq{"All read<br/>frequencies?"}
    Check -->|No| Generic["SpecializedScorer::Other<br/>(BufferedUnionScorer)"]
    
    CheckFreq -->|Yes| TermUnion["SpecializedScorer::TermUnion<br/>(Vec&lt;TermScorer&gt;)"]
    CheckFreq -->|No| Buffered["SpecializedScorer::Other<br/>(BufferedUnionScorer)"]
    
    TermUnion --> ForEach["for_each_pruning() called"]
    ForEach --> WAND["block_wand() optimization"]
    
    Generic --> ForEachGeneric["for_each_pruning() called"]
    Buffered --> ForEachGeneric
    ForEachGeneric --> Fallback["for_each_pruning_scorer()<br/>(no Block WAND)"]
```

**Diagram: SpecializedScorer Selection for WAND Optimization**

The `scorer_union()` function in `BooleanWeight` performs this analysis [src/query/boolean_query/boolean_weight.rs:42-83]():
- Checks if all scorers are `TermScorer` instances
- Verifies they read term frequencies (required for BM25 scoring)
- Returns `SpecializedScorer::TermUnion` to enable Block WAND

**Sources:** [src/query/boolean_query/boolean_weight.rs:22-98](), [src/query/boolean_query/boolean_weight.rs:460-532]()

---

## Performance Implications

### Key Optimization Techniques

| Optimization | Impact | When Applied |
|--------------|--------|--------------|
| AllScorer substitution | Avoids inverted index reads | Term matches all docs, scoring disabled |
| EmptyScorer early return | Skips all processing | Term not in index or impossible boolean combination |
| Block WAND pruning | Reduces scoring by 10-100x for top-K | TopDocs collector with term unions |
| Non-scoring path | Eliminates fieldnorm reads and score computation | Count, filter-only queries |
| SpecializedScorer | Enables Block WAND for term unions | Boolean queries with pure SHOULD term clauses |
| DoNothingCombiner | Eliminates score combination overhead | Non-scoring boolean queries |

### Block WAND Effectiveness

Block WAND is most effective when:
1. K (top-K limit) is small relative to matching documents
2. Score distribution has high variance (some documents score much higher)
3. Query contains multiple term disjunctions (OR clauses)
4. Posting lists are long (many matching documents)

The optimization can skip 90%+ of score computations for typical web search queries (top-10 from millions of matches).

**Sources:** [src/query/boolean_query/boolean_weight.rs](), [src/query/boolean_query/block_wand.rs](), [src/query/term_query/term_weight.rs]()

---

# Page: Search and Result Collection

# Search and Result Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/mod.rs](src/core/mod.rs)
- [src/core/searcher.rs](src/core/searcher.rs)

</details>



## Purpose and Scope

This page provides a high-level overview of how searches are executed in tantivy and how results are collected and aggregated. It introduces the core abstractions (`Searcher`, `Collector`, and parallel execution model) and explains the overall flow from query submission to final results.

**Related Pages:**
- [Searcher and IndexReader](#6.1): Details on `Searcher` lifecycle, `SearcherGeneration` versioning, and `IndexReader` reload mechanism
- [Collector Framework](#6.2): Implementation details of `Collector` and `SegmentCollector` traits, including `TopDocs`, `Count`, and `FacetCollector`
- [Aggregation System](#6.3): Bucket and metric aggregations with intermediate result merging
- [Query System](#5): Query parsing, `Query`/`Weight`/`Scorer` architecture, and BM25 scoring
- [Query Execution Pipeline](#5.2): How queries are transformed into segment-level scorers

## Overview

Search in tantivy follows a multi-stage pipeline that separates query execution from result collection:

```mermaid
graph LR
    App["Application"]
    IR["IndexReader"]
    S["Searcher<br/>(snapshot)"]
    Q["Query"]
    W["Weight"]
    E["Executor<br/>(thread pool)"]
    C["Collector"]
    
    App -->|"acquires"| IR
    IR -->|"returns"| S
    App -->|"search(query, collector)"| S
    S -->|"creates"| W
    Q -->|"weight()"| W
    S -->|"parallel map"| E
    E -->|"per segment"| Seg1["SegmentReader 0"]
    E -->|"per segment"| Seg2["SegmentReader 1"]
    E -->|"per segment"| SegN["SegmentReader N"]
    C -->|"collect_segment()"| Seg1
    C -->|"collect_segment()"| Seg2
    C -->|"collect_segment()"| SegN
    Seg1 -->|"SegmentFruit"| M["merge_fruits()"]
    Seg2 -->|"SegmentFruit"| M
    SegN -->|"SegmentFruit"| M
    M -->|"Fruit"| App
```

**Key Stages:**

1. **Snapshot Acquisition**: `IndexReader` produces a `Searcher` containing an immutable snapshot of segment readers (see [Searcher and IndexReader](#6.1))
2. **Query Preparation**: `Query::weight()` creates a `Weight` with optional BM25 statistics (see [Query Execution Pipeline](#5.2))
3. **Parallel Execution**: `Executor` distributes work across segments, with each segment processed independently
4. **Per-Segment Collection**: `Collector::collect_segment()` creates a `SegmentCollector` that gathers results from one segment
5. **Result Merging**: `Collector::merge_fruits()` combines per-segment results into final output (see [Collector Framework](#6.2))

This architecture enables **concurrent search and indexing**: searches use immutable segment snapshots while `IndexWriter` continues to modify the index independently.

**Sources:** [src/core/searcher.rs:166-237]()

## Searcher as an Index Snapshot

### Internal Structure

The `Searcher` is an immutable snapshot of the index at a specific point in time:

```mermaid
graph TB
    S["Searcher<br/>Arc&lt;SearcherInner&gt;"]
    SI["SearcherInner"]
    
    Schema["schema: Schema"]
    Index["index: Index"]
    SegReaders["segment_readers:<br/>Vec&lt;SegmentReader&gt;"]
    StoreReaders["store_readers:<br/>Vec&lt;StoreReader&gt;"]
    Gen["generation:<br/>TrackedObject&lt;SearcherGeneration&gt;"]
    
    S -->|"wraps"| SI
    SI --> Schema
    SI --> Index
    SI --> SegReaders
    SI --> StoreReaders
    SI --> Gen
    
    SegReaders --> SR0["SegmentReader[0]"]
    SegReaders --> SR1["SegmentReader[1]"]
    SegReaders --> SRN["SegmentReader[N]"]
    
    StoreReaders --> StR0["StoreReader[0]"]
    StoreReaders --> StR1["StoreReader[1]"]
    StoreReaders --> StRN["StoreReader[N]"]
    
    SR0 -.paired with.-> StR0
    SR1 -.paired with.-> StR1
    SRN -.paired with.-> StRN
```

| Component | Purpose |
|-----------|---------|
| `Searcher` | Lightweight `Arc` wrapper enabling cheap cloning |
| `SearcherInner` | Actual snapshot data shared across clones |
| `segment_readers` | Access to inverted indexes and fast fields for query execution |
| `store_readers` | Block-cached access to compressed document store |
| `generation` | Version identifier for cache management (see [Searcher and IndexReader](#6.1)) |

The `Arc<SearcherInner>` design [src/core/searcher.rs:64-71]() allows multiple threads to share a single snapshot with minimal overhead. Each segment is immutable, enabling lock-free concurrent reads.

**Sources:** [src/core/searcher.rs:64-71](), [src/core/searcher.rs:259-296]()

## Search Execution Flow

### Searcher::search() Entry Point

The `Searcher::search()` method [src/core/searcher.rs:180-186]() is the primary entry point for executing queries:

```rust
pub fn search<C: Collector>(
    &self,
    query: &dyn Query,
    collector: &C,
) -> crate::Result<C::Fruit>
```

**Execution Sequence:**

```mermaid
sequenceDiagram
    participant App["Application"]
    participant S["Searcher"]
    participant C["Collector"]
    participant Q["Query"]
    participant E["Executor"]
    participant SC["SegmentCollector"]
    
    App->>S: "search(query, collector)"
    S->>C: "requires_scoring()?"
    C-->>S: "bool"
    
    Note over S: "Determine EnableScoring<br/>based on collector needs"
    
    S->>Q: "weight(enabled_scoring)?"
    Q-->>S: "Box&lt;dyn Weight&gt;"
    
    S->>C: "check_schema(schema)?"
    
    S->>E: "map(closure, segment_readers)"
    
    loop "Each Segment (Parallel)"
        E->>C: "collect_segment(weight, ord, reader)"
        C->>SC: "create SegmentCollector"
        SC->>SC: "iterate docs and collect"
        SC-->>C: "SegmentFruit"
    end
    
    E-->>S: "Vec&lt;SegmentFruit&gt;"
    S->>C: "merge_fruits(segment_fruits)"
    C-->>S: "Fruit"
    S-->>App: "Result&lt;Fruit&gt;"
```

**Key Steps:**

1. **Scoring Decision** [src/core/searcher.rs:199-203](): `Collector::requires_scoring()` determines if BM25 scoring is needed. If false, scoring computation is skipped for performance.

2. **Weight Creation** [src/core/searcher.rs:227](): `Query::weight()` creates a segment-independent execution plan with optional BM25 statistics (see [Query Execution Pipeline](#5.2)).

3. **Parallel Execution** [src/core/searcher.rs:230-235](): The `Executor` thread pool processes segments in parallel. Each segment produces an independent `SegmentFruit` result.

4. **Result Merging** [src/core/searcher.rs:236](): `Collector::merge_fruits()` combines per-segment results into final output (see [Collector Framework](#6.2)).

**Sources:** [src/core/searcher.rs:180-237]()

### Search Method Variants

| Method | Signature | Use Case |
|--------|-----------|----------|
| `search()` | `search(query, collector)` | Standard search using `Searcher` for BM25 statistics |
| `search_with_statistics_provider()` | `search(..., statistics_provider)` | Custom BM25 statistics for distributed search |
| `search_with_executor()` | `search(..., executor, enabled_scoring)` | Full control over threading and scoring |

The `search_with_statistics_provider()` method [src/core/searcher.rs:193-206]() enables distributed scenarios where statistics are aggregated across multiple shards.

**Sources:** [src/core/searcher.rs:180-237]()

## The Collector Pattern

The `Collector` trait defines how search results are aggregated across segments. It follows a **scatter-gather** pattern:

```mermaid
graph TB
    C["Collector trait"]
    
    subgraph "Phase 1: Per-Segment Collection (Scatter)"
        CS["collect_segment(weight, ord, reader)<br/>→ SegmentFruit"]
        SC0["SegmentCollector<br/>for segment 0"]
        SC1["SegmentCollector<br/>for segment 1"]
        SCN["SegmentCollector<br/>for segment N"]
    end
    
    subgraph "Phase 2: Global Merge (Gather)"
        MF["merge_fruits(Vec&lt;SegmentFruit&gt;)<br/>→ Fruit"]
    end
    
    C --> CS
    CS -->|"creates"| SC0
    CS -->|"creates"| SC1
    CS -->|"creates"| SCN
    
    SC0 -->|"produces"| SF0["SegmentFruit 0"]
    SC1 -->|"produces"| SF1["SegmentFruit 1"]
    SCN -->|"produces"| SFN["SegmentFruit N"]
    
    SF0 --> MF
    SF1 --> MF
    SFN --> MF
    
    MF --> Final["Final Fruit"]
```

### Collector Trait Methods

| Method | Purpose | Called By |
|--------|---------|-----------|
| `requires_scoring()` | Indicates if BM25 scoring is needed | `Searcher` before creating `Weight` |
| `collect_segment()` | Processes one segment, returns partial result | `Executor` for each segment in parallel |
| `merge_fruits()` | Combines per-segment results into final output | `Searcher` after all segments complete |

**Example Implementations:**

- **`TopDocs`**: Each segment maintains a min-heap of top-K documents. `merge_fruits()` performs a K-way merge of heaps. (See [Collector Framework](#6.2))
- **`Count`**: Each segment counts matching documents. `merge_fruits()` sums the counts.
- **`FacetCollector`**: Each segment builds facet counts. `merge_fruits()` merges `BTreeMap`s.
- **`AggregationCollector`**: Each segment computes bucket metrics. `merge_fruits()` combines intermediate aggregation results. (See [Aggregation System](#6.3))

The `requires_scoring()` method enables a critical optimization: when `false`, tantivy skips BM25 score computation entirely, reducing CPU usage for filters, counts, and facet queries.

For implementation details and examples, see [Collector Framework](#6.2).

**Sources:** Referenced from [src/core/searcher.rs:180-237]()

## Segment-Level Parallelism

### Parallel Execution Model

Tantivy parallelizes search by distributing segments across threads:

```mermaid
graph TB
    S["Searcher::search()"]
    E["Executor<br/>(thread pool from Index)"]
    
    W["Weight"]
    C["Collector"]
    
    S -->|"index.search_executor()"| E
    S -->|"provides"| W
    S -->|"provides"| C
    
    E -->|"Task 1"| T1["Thread 1<br/>collect_segment(seg 0)"]
    E -->|"Task 2"| T2["Thread 2<br/>collect_segment(seg 1)"]
    E -->|"Task 3"| T3["Thread 3<br/>collect_segment(seg 2)"]
    E -->|"Task N"| TN["Thread N<br/>collect_segment(seg N-1)"]
    
    T1 --> F1["SegmentFruit 0"]
    T2 --> F2["SegmentFruit 1"]
    T3 --> F3["SegmentFruit 2"]
    TN --> FN["SegmentFruit N-1"]
    
    F1 --> M["merge_fruits()"]
    F2 --> M
    F3 --> M
    FN --> M
    
    M --> Result["Final Result"]
```

The `Executor::map()` method [src/core/searcher.rs:230-235]() distributes segments across the thread pool:

```rust
let fruits = executor.map(
    |(segment_ord, segment_reader)| {
        collector.collect_segment(weight.as_ref(), segment_ord as u32, segment_reader)
    },
    segment_readers.iter().enumerate(),
)?;
```

**Characteristics:**

- **One task per segment**: Parallelism is limited by segment count, not CPU cores
- **No data sharing**: Each segment is processed independently with no inter-thread communication
- **Immutable data**: Segments are read-only, enabling lock-free access

This model works well when the index has multiple segments of similar size. For indices with one large segment, search is effectively single-threaded. The merging policy (see [Segment Merging](#3.4)) balances query parallelism with index size.

**Sources:** [src/core/searcher.rs:230-235]()

## Document Retrieval

After collecting `DocAddress` results, applications retrieve full documents:

```rust
pub fn doc<D: DocumentDeserialize>(&self, doc_address: DocAddress) -> crate::Result<D>
```

**Process:**

```mermaid
graph LR
    DA["DocAddress<br/>{segment_ord, doc_id}"]
    S["Searcher"]
    SR["store_readers[segment_ord]"]
    SReader["StoreReader"]
    BC["BlockCache<br/>(LRU)"]
    Store[".store file"]
    D["Document"]
    
    DA -->|"doc(address)"| S
    S -->|"route"| SR
    SR -->|"get(doc_id)"| SReader
    SReader -->|"check"| BC
    BC -.miss.-> Store
    Store -.decompress.-> BC
    SReader -->|"deserialize"| D
```

The `DocAddress` [src/core/searcher.rs:88-91]() contains `segment_ord` (index into `store_readers`) and `doc_id` (document within segment). The `StoreReader` uses block-level LRU caching for decompression (see [Document Store](#8.2)).

**Additional Methods:**

- `doc_async()`: Async document retrieval for remote storage backends [src/core/searcher.rs:106-115]()
- `doc_store_cache_stats()`: Returns cache hit/miss statistics [src/core/searcher.rs:93-104]()

**Sources:** [src/core/searcher.rs:84-115]()

## Utility Methods

The `Searcher` provides various accessor and statistics methods:

| Method | Returns | Purpose |
|--------|---------|---------|
| `schema()` | `&Schema` | Access field definitions for validation |
| `num_docs()` | `u64` | Total document count across segments (excludes deletes) |
| `doc_freq(term)` | `u64` | Documents containing term (for BM25 statistics) |
| `segment_readers()` | `&[SegmentReader]` | Direct access to segment readers |
| `segment_reader(ord)` | `&SegmentReader` | Access specific segment by ordinal |
| `index()` | `&Index` | Reference to parent index |
| `generation()` | `&SearcherGeneration` | Snapshot version identifier |
| `space_usage()` | `SearcherSpaceUsage` | Storage footprint breakdown by component |

The `num_docs()` and `doc_freq()` methods [src/core/searcher.rs:122-154]() aggregate statistics across segments for BM25 scoring. The `Searcher` implements `Bm25StatisticsProvider` to supply these statistics during weight creation.

**Sources:** [src/core/searcher.rs:74-246]()

## Summary

The search and result collection system in tantivy centers on three key abstractions:

1. **`Searcher`**: The primary API for executing searches, managing segment readers, and coordinating result collection
2. **`SearcherGeneration`**: A versioning mechanism that identifies snapshots and enables cache management in the Warmer API
3. **`Collector` Pattern**: A flexible framework for parallel result aggregation across segments

The design emphasizes:
- **Immutability**: Segments are immutable, enabling safe concurrent access
- **Parallelism**: Search work distributes across segments via the `Executor`
- **Flexibility**: The `Collector` trait supports diverse aggregation strategies (top-K, counting, faceting, analytics)
- **Efficiency**: Scoring can be disabled when unnecessary, and document store access uses block-level caching

For deeper dives into specific topics:
- `IndexReader` lifecycle and reload mechanisms: [Searcher and IndexReader](#6.1)
- Collector implementations (TopDocs, Count, Facets): [Collector Framework](#6.2)  
- Aggregation framework: [Aggregation System](#6.3)
- Query execution details: [Query Execution](#5.2)

**Sources:** [src/core/searcher.rs:1-309](), [src/core/mod.rs:1-26]()

---

# Page: Searcher and IndexReader

# Searcher and IndexReader

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/mod.rs](src/core/mod.rs)
- [src/core/searcher.rs](src/core/searcher.rs)

</details>



## Purpose and Scope

The `Searcher` and `IndexReader` components form tantivy's read path, providing the interface for executing queries and retrieving documents from the index. The `IndexReader` manages the lifecycle of `Searcher` instances and handles index reloading, while `Searcher` provides the actual search API and guarantees segment stability during query execution.

This page covers:
- `Searcher` structure and lifecycle management
- `SearcherGeneration` versioning system
- Segment reader coordination
- Search execution interface
- Document retrieval and statistics

For query execution details, see [Query Execution](#5.2). For collector implementations, see [Collector Framework](#6.2). For segment merging that produces new searcher generations, see [Segment Merging](#3.3).

---

## SearcherGeneration: Versioning and Identity

`SearcherGeneration` provides a stable identifier for a specific index snapshot, combining both a monotonically increasing generation ID and the exact set of segments with their delete opstamps.

```mermaid
graph TB
    SG["SearcherGeneration"]
    GenID["generation_id: u64<br/>monotonic counter"]
    SegMap["segments: BTreeMap&lt;SegmentId, Option&lt;Opstamp&gt;&gt;<br/>segment → delete opstamp mapping"]
    
    SG --> GenID
    SG --> SegMap
    
    WA["Warmer API<br/>artifact management"]
    GC["Garbage Collection<br/>safe removal"]
    Cache["Cache Invalidation<br/>segment-level caches"]
    
    SG --> WA
    SG --> GC
    SG --> Cache
    
    Note1["Per-generation artifacts:<br/>- searcher-level aggregates<br/>- column metadata"]
    Note2["Per-segment artifacts:<br/>- segment-level caches<br/>- precomputed statistics"]
    Note3["Per-document artifacts:<br/>- immutable doc data<br/>ignore delete opstamp"]
    
    WA -.creates.-> Note1
    WA -.creates.-> Note2
    WA -.creates.-> Note3
```

**Diagram: SearcherGeneration Structure and Use Cases**

The `SearcherGeneration` type serves multiple purposes:

| Component | Data Used | Purpose |
|-----------|-----------|---------|
| Generation ID | `generation_id` | Uniquely identifies searcher instance |
| Segment Mapping | `segments: BTreeMap<SegmentId, Option<Opstamp>>` | Maps segment IDs to their delete opstamps |
| Warmer API | Both | Determines which artifacts to warm/refresh |
| Garbage Collector | Both | Identifies safe-to-delete files |

The dual-component design enables flexible artifact management strategies in the Warmer API:
- **Generation-level**: Searcher aggregates, global statistics
- **Segment-level**: Segment caches, per-segment analytics  
- **Document-level**: Immutable data independent of deletes

**Sources:** [src/core/searcher.rs:15-62]()

```mermaid
sequenceDiagram
    participant IR as IndexReader
    participant SR as SegmentReader[]
    participant SG as SearcherGeneration
    participant S as Searcher
    
    IR->>SR: collect segment readers
    IR->>SG: from_segment_readers(readers, gen_id)
    
    loop For each SegmentReader
        SG->>SR: segment_id()
        SG->>SR: delete_opstamp()
        SG->>SG: insert into BTreeMap
    end
    
    SG-->>IR: SearcherGeneration
    IR->>S: new Searcher(readers, generation)
    
    Note over S,SG: Searcher holds TrackedObject&lt;SearcherGeneration&gt;<br/>enabling automatic cleanup tracking
```

**Diagram: SearcherGeneration Construction Flow**

**Sources:** [src/core/searcher.rs:38-51]()

---

## Searcher Structure and Architecture

The `Searcher` is a lightweight, cloneable handle to `SearcherInner`, which holds the actual segment readers and resources.

```mermaid
graph TB
    subgraph "Public API: Searcher"
        S["Searcher<br/>Clone-friendly handle"]
        Arc["Arc&lt;SearcherInner&gt;"]
        S --> Arc
    end
    
    subgraph "Internal: SearcherInner"
        SI["SearcherInner"]
        Schema["schema: Schema"]
        Index["index: Index"]
        SR["segment_readers: Vec&lt;SegmentReader&gt;"]
        StoreR["store_readers: Vec&lt;StoreReader&gt;"]
        Gen["generation: TrackedObject&lt;SearcherGeneration&gt;"]
        
        SI --> Schema
        SI --> Index
        SI --> SR
        SI --> StoreR
        SI --> Gen
    end
    
    Arc --> SI
    
    Cache["BlockCache<br/>LRU for .store files"]
    InvIdx["InvertedIndexReader<br/>per field"]
    FF["FastFieldReaders<br/>columnar access"]
    
    StoreR --> Cache
    SR --> InvIdx
    SR --> FF
```

**Diagram: Searcher Memory Layout and Component Ownership**

### Component Responsibilities

| Field | Type | Purpose |
|-------|------|---------|
| `schema` | `Schema` | Field definitions for validation and access |
| `index` | `Index` | Reference to parent index for executor access |
| `segment_readers` | `Vec<SegmentReader>` | One reader per segment for parallel search |
| `store_readers` | `Vec<StoreReader>` | Cached document store readers (1:1 with segments) |
| `generation` | `TrackedObject<SearcherGeneration>` | Version tracking and cleanup coordination |

The `Arc<SearcherInner>` design enables cheap cloning of `Searcher` instances across threads while maintaining strong ownership of segment readers, preventing premature garbage collection.

**Sources:** [src/core/searcher.rs:64-71](), [src/core/searcher.rs:259-296]()

---

## Searcher Creation and Lifecycle

```mermaid
flowchart TD
    Start["IndexReader<br/>monitors meta.json"] --> Check{Index<br/>changed?}
    
    Check -->|No| Wait["Sleep/Wait<br/>polling interval"]
    Wait --> Check
    
    Check -->|Yes| Load["Load new meta.json"]
    Load --> BuildSR["Build SegmentReaders<br/>one per segment"]
    
    BuildSR --> GenID["Increment generation_id"]
    GenID --> CreateGen["SearcherGeneration::from_segment_readers<br/>capture SegmentId → Opstamp"]
    
    CreateGen --> CreateStoreR["Create StoreReaders<br/>with BlockCache"]
    CreateStoreR --> Warm{Warmer<br/>configured?}
    
    Warm -->|Yes| WarmCall["warmer.warm(searcher)"]
    WarmCall --> Ready
    
    Warm -->|No| Ready["SearcherInner::new"]
    
    Ready --> Publish["Update IndexReader<br/>atomic pointer swap"]
    
    Publish --> OldSearcher["Old Searcher<br/>still held by queries"]
    OldSearcher --> Ref{References<br/>remain?}
    
    Ref -->|Yes| InUse["Continue serving<br/>in-flight queries"]
    Ref -->|No| Drop["Drop Searcher<br/>release SegmentReaders"]
    
    Drop --> GC["Garbage Collection<br/>safe after no references"]
```

**Diagram: Searcher Lifecycle from Index Changes to Garbage Collection**

### Creation Parameters

The `SearcherInner::new()` constructor validates consistency and initializes resources:

```
SearcherInner::new(
    schema: Schema,
    index: Index,
    segment_readers: Vec<SegmentReader>,
    generation: TrackedObject<SearcherGeneration>,
    doc_store_cache_num_blocks: usize,  // Cache size per segment
) -> io::Result<SearcherInner>
```

**Validation**: The constructor asserts that the segment readers exactly match the segments in `SearcherGeneration`, ensuring consistency [src/core/searcher.rs:276-283]().

**Store Reader Initialization**: Each segment gets its own `StoreReader` with an independent `BlockCache` of configurable size [src/core/searcher.rs:284-287]().

**Sources:** [src/core/searcher.rs:268-296]()

---

## Core Search Operations

### Main Search Interface

```mermaid
sequenceDiagram
    participant User
    participant S as Searcher
    participant Q as Query
    participant W as Weight
    participant Exec as Executor
    participant C as Collector
    
    User->>S: search(query, collector)
    S->>C: requires_scoring()?
    
    alt Scoring Required
        S->>S: EnableScoring::enabled_from_statistics_provider
    else No Scoring
        S->>S: EnableScoring::disabled_from_searcher
    end
    
    S->>Q: weight(enabled_scoring)
    Q-->>S: Box<dyn Weight>
    
    S->>C: check_schema(schema)?
    
    S->>Exec: executor.map(closure, segment_readers)
    
    loop For each segment (parallel)
        Exec->>C: collect_segment(weight, segment_ord, reader)
        C->>W: scorer(reader, boost)
        W-->>C: Box<dyn Scorer>
        C->>C: collect documents
        C-->>Exec: SegmentFruit
    end
    
    Exec-->>S: Vec<SegmentFruit>
    S->>C: merge_fruits(fruits)
    C-->>User: Collector::Fruit
```

**Diagram: Search Execution Flow Through Collector Pattern**

### Search Method Variants

| Method | Purpose | Thread Model |
|--------|---------|--------------|
| `search(query, collector)` | Standard search | Uses index's default executor |
| `search_with_statistics_provider(query, collector, provider)` | Custom BM25 stats | Uses index's default executor |
| `search_with_executor(query, collector, executor, enabled_scoring)` | Full control | Explicit executor and scoring mode |

**Statistics Provider Flexibility**: The `search_with_statistics_provider()` variant enables custom BM25 statistics, useful for distributed search where global statistics differ from local segment statistics [src/core/searcher.rs:188-206]().

**Parallelization Strategy**: Search parallelizes at segment granularity. For indexes with one large segment, parallelization provides no benefit. The executor dispatches `collect_segment()` calls across segments [src/core/searcher.rs:220-237]().

**Sources:** [src/core/searcher.rs:166-237]()

---

## Document Retrieval and Routing

### Document Access Pattern

```mermaid
graph LR
    DA["DocAddress<br/>segment_ord: u32<br/>doc_id: u32"]
    
    S["Searcher::doc(doc_address)"]
    
    DA --> S
    
    Route["Route by segment_ord<br/>store_readers[segment_ord]"]
    
    S --> Route
    
    SR["StoreReader<br/>for target segment"]
    
    Route --> SR
    
    Block["BlockCache::get_block<br/>decompress if needed"]
    
    SR --> Block
    
    Deser["Deserialize<br/>DocumentDeserialize trait"]
    
    Block --> Deser
    
    Doc["Document<br/>or typed struct"]
    
    Deser --> Doc
```

**Diagram: Document Retrieval Routing Through Store Readers**

The `doc()` method provides O(1) routing to the correct segment:

1. **Segment Selection**: Use `segment_ord` to index into `store_readers` array [src/core/searcher.rs:89]()
2. **Store Reader Dispatch**: Delegate to `StoreReader::get(doc_id)` [src/core/searcher.rs:90]()
3. **Deserialization**: Generic `DocumentDeserialize` trait enables flexible target types [src/core/searcher.rs:88]()

**Async Variant**: The `doc_async()` method (behind `quickwit` feature) uses the index's executor for asynchronous I/O, enabling efficient document fetches in async contexts [src/core/searcher.rs:106-115]().

**Sources:** [src/core/searcher.rs:84-115]()

---

## Statistics and Metadata Access

### Document and Term Statistics

```mermaid
graph TB
    subgraph "Searcher Statistics API"
        NumDocs["num_docs() → u64<br/>total alive documents"]
        DocFreq["doc_freq(term) → u64<br/>documents containing term"]
        Schema["schema() → &Schema<br/>field definitions"]
        SpaceUsage["space_usage() → SearcherSpaceUsage<br/>storage breakdown"]
    end
    
    subgraph "Aggregation Strategy"
        NumDocs --> Loop1["for segment_reader in segment_readers"]
        Loop1 --> SR1["segment_reader.num_docs()"]
        SR1 --> Sum1["sum across segments"]
        
        DocFreq --> Loop2["for segment_reader in segment_readers"]
        Loop2 --> InvIdx["inverted_index(field)"]
        InvIdx --> TermFreq["inverted_index.doc_freq(term)"]
        TermFreq --> Sum2["sum across segments"]
        
        SpaceUsage --> Loop3["for segment_reader in segment_readers"]
        Loop3 --> SegSpace["segment_reader.space_usage()"]
        SegSpace --> Agg["aggregate by type"]
    end
```

**Diagram: Statistics Methods and Aggregation Patterns**

### Implementation Details

**Document Count**: Aggregates `num_docs()` across all segment readers, which accounts for deletions via `alive_bitset` [src/core/searcher.rs:122-129]().

**Term Document Frequency**: Iterates segments to sum per-segment document frequencies, used for BM25 IDF calculation [src/core/searcher.rs:133-141]().

| Method | Async Variant | Use Case |
|--------|---------------|----------|
| `doc_freq(term)` | `doc_freq_async(term)` | BM25 scoring, query planning |
| `num_docs()` | N/A | Result pagination, statistics |
| `space_usage()` | N/A | Monitoring, capacity planning |

**Cache Statistics**: The `doc_store_cache_stats()` method aggregates `BlockCache` hit rates across all store readers, enabling cache tuning [src/core/searcher.rs:93-104]().

**Sources:** [src/core/searcher.rs:122-154](), [src/core/searcher.rs:240-246]()

---

## Segment Reader Management

### Segment Reader Array Structure

```mermaid
graph TB
    subgraph "Parallel Access Pattern"
        SR["segment_readers: Vec&lt;SegmentReader&gt;"]
        
        SR0["SegmentReader[0]<br/>segment_id: uuid_a"]
        SR1["SegmentReader[1]<br/>segment_id: uuid_b"]
        SR2["SegmentReader[2]<br/>segment_id: uuid_c"]
        
        SR --> SR0
        SR --> SR1
        SR --> SR2
    end
    
    subgraph "Concurrent Query Execution"
        Q1["Query Thread 1<br/>processes segment 0"]
        Q2["Query Thread 2<br/>processes segment 1"]
        Q3["Query Thread 3<br/>processes segment 2"]
        
        Q1 --> SR0
        Q2 --> SR1
        Q3 --> SR2
    end
    
    subgraph "Per-Segment Resources"
        SR0 --> Inv0["InvertedIndexReader"]
        SR0 --> FF0["FastFieldReaders"]
        SR0 --> Del0["DeleteBitSet (optional)"]
        
        SR1 --> Inv1["InvertedIndexReader"]
        SR1 --> FF1["FastFieldReaders"]
        SR1 --> Del1["DeleteBitSet (optional)"]
    end
```

**Diagram: Segment Reader Array Enabling Parallel Query Execution**

### Public Access Methods

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `segment_readers()` | `&[SegmentReader]` | Access all segment readers |
| `segment_reader(segment_ord)` | `&SegmentReader` | Access specific segment by ordinal |
| `segment_reader(segment_ord).segment_id()` | `SegmentId` | Unique segment identifier (UUID) |
| `segment_reader(segment_ord).delete_opstamp()` | `Option<Opstamp>` | Delete operation timestamp |

**Segment Ordinal Stability**: The segment ordinal (`u32`) is stable within a `Searcher` instance but changes across `SearcherGeneration` boundaries when segments are merged or added [src/core/searcher.rs:156-164]().

**Sources:** [src/core/searcher.rs:156-164]()

---

## Integration with Index and Executor

### Searcher Dependencies

```mermaid
graph TB
    S["Searcher"]
    
    Index["Index<br/>parent index handle"]
    Schema["Schema<br/>from index"]
    Exec["Executor<br/>from index.search_executor()"]
    
    S --> Index
    Index --> Schema
    Index --> Exec
    
    Search["search() method"]
    DocAsync["doc_async() method"]
    
    S --> Search
    S --> DocAsync
    
    Search --> Exec
    DocAsync --> Exec
    
    Note["Executor provides:<br/>- Thread pool<br/>- Async runtime<br/>- Parallel mapping"]
    
    Exec --> Note
```

**Diagram: Searcher Dependencies on Index and Executor**

The `Searcher` maintains a reference to the parent `Index` for:

1. **Schema Access**: Field definitions and type information [src/core/searcher.rs:117-120]()
2. **Executor Access**: Thread pool for parallel search [src/core/searcher.rs:204]()
3. **Async Runtime**: For async document retrieval (quickwit feature) [src/core/searcher.rs:112]()

**Lightweight Design**: The `Searcher` struct itself is lightweight (`Arc<SearcherInner>`), enabling cheap cloning across threads without duplicating segment readers or cache state [src/core/searcher.rs:68-71]().

**Sources:** [src/core/searcher.rs:74-77](), [src/core/searcher.rs:117-120](), [src/core/searcher.rs:204]()

---

## Warmer API Integration

The `SearcherGeneration` structure is designed for the Warmer API, which enables pre-computation of expensive artifacts before a `Searcher` becomes active.

### Warmer Use Cases

| Artifact Type | Keyed By | Example |
|---------------|----------|---------|
| Searcher-level | `generation_id` | Global facet ordinals, aggregation metadata |
| Segment-level | `(segment_id, delete_opstamp)` | Cached aggregation results, BM25 norms |
| Document-level | `segment_id` | Immutable doc attributes, precomputed features |
| Hybrid | `(generation_id, segment_id)` | Consistent dynamic columns across segments |

The dual-component structure (`generation_id` + `segments` map) allows Warmer implementations to:
- **Reuse**: Keep artifacts when only `generation_id` changes (segment set unchanged)
- **Invalidate**: Drop artifacts when segment contents change (deletes applied)
- **Garbage Collect**: Clean up artifacts for unreferenced segments

**Sources:** [src/core/searcher.rs:15-30]()

---

## Export and Visibility

The `Searcher` and `SearcherGeneration` types are re-exported at the crate root for public API access:

```
pub use self::searcher::{Searcher, SearcherGeneration};
```

**Sources:** [src/core/mod.rs:1-11]()

---

# Page: Collector Framework

# Collector Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/collector/count_collector.rs](src/collector/count_collector.rs)
- [src/collector/facet_collector.rs](src/collector/facet_collector.rs)
- [src/collector/mod.rs](src/collector/mod.rs)
- [src/collector/multi_collector.rs](src/collector/multi_collector.rs)
- [src/collector/top_collector.rs](src/collector/top_collector.rs)
- [src/collector/top_score_collector.rs](src/collector/top_score_collector.rs)

</details>



## Purpose and Scope

The Collector Framework defines how tantivy extracts information from documents that match a query. Collectors determine what information becomes the search "fruit" - whether that's document counts, top-K results ranked by score or field values, facet aggregations, or custom metrics. This page covers the `Collector` and `SegmentCollector` trait architecture, built-in collector implementations, and composition patterns.

For information about how collectors are invoked during search execution, see [Searcher and IndexReader](#6.1). For the aggregation-specific collector implementation, see [Aggregation System](#6.3).

## Collector and SegmentCollector Trait Architecture

Tantivy uses a two-tier trait design to parallelize collection across segments while maintaining type safety:

```mermaid
graph TB
    Collector["Collector trait<br/>(implements Sync + Send)"]
    SegmentCollector["SegmentCollector trait<br/>(per-segment instance)"]
    Fruit["Collector::Fruit<br/>(final result type)"]
    SegmentFruit["SegmentCollector::Fruit<br/>(per-segment result)"]
    
    Collector -->|"for_segment()"| SegmentCollector
    SegmentCollector -->|"collect(doc, score)"| SegmentFruit
    SegmentCollector -->|"harvest()"| SegmentFruit
    Collector -->|"merge_fruits()"| Fruit
    
    SegmentFruit -.merged into.-> Fruit
```

**Sources:** [src/collector/mod.rs:141-184]()

### Collector Trait

The `Collector` trait acts as a factory that creates per-segment collectors and merges their results:

| Method | Purpose | Returns |
|--------|---------|---------|
| `for_segment()` | Creates a `SegmentCollector` for a specific segment | `Self::Child` |
| `requires_scoring()` | Indicates if BM25 scores are needed | `bool` |
| `merge_fruits()` | Combines segment fruits into final fruit | `Self::Fruit` |
| `check_schema()` | Validates collector configuration against schema | `Result<()>` |

The `Collector` must be `Sync + Send` because it's shared across search threads. Each segment gets its own `SegmentCollector` instance to avoid synchronization overhead during collection.

**Sources:** [src/collector/mod.rs:141-184]()

### SegmentCollector Trait

The `SegmentCollector` performs the actual collection work within a single segment:

| Method | Purpose | Called By |
|--------|---------|-----------|
| `collect(doc, score)` | Processes a single matching document | Scorer/Weight |
| `collect_block(docs)` | Processes multiple documents when scoring not required | Scorer/Weight |
| `harvest()` | Extracts the segment-level result | Search execution |

The `collect()` method is invoked for every matching document in the segment. For collectors that don't require scoring (like `Count`), tantivy uses `collect_block()` to batch process documents more efficiently.

**Sources:** [src/collector/mod.rs:296-317]()

### Fruit Type System

The "fruit" is the result type produced by collection. Both traits have associated `Fruit` types:

```mermaid
graph LR
    SegmentFruit1["SegmentCollector::Fruit<br/>(Segment 0)"]
    SegmentFruit2["SegmentCollector::Fruit<br/>(Segment 1)"]
    SegmentFruitN["SegmentCollector::Fruit<br/>(Segment N)"]
    
    MergeFruits["Collector::merge_fruits()"]
    
    FinalFruit["Collector::Fruit<br/>(final result)"]
    
    SegmentFruit1 --> MergeFruits
    SegmentFruit2 --> MergeFruits
    SegmentFruitN --> MergeFruits
    MergeFruits --> FinalFruit
```

The fruit must implement the `Fruit` marker trait, which requires `Send + downcast_rs::Downcast`. The downcast capability enables dynamic collector composition via `MultiCollector`.

**Sources:** [src/collector/mod.rs:119-123]()

## Built-in Collector Implementations

### Count Collector

The simplest collector counts matching documents without requiring scores:

```mermaid
graph TB
    Count["Count<br/>(Collector)"]
    SegmentCountCollector["SegmentCountCollector<br/>(SegmentCollector)"]
    
    Count -->|"for_segment()"| SegmentCountCollector
    SegmentCountCollector -->|"count field"| CountValue["usize"]
    Count -->|"merge_fruits()"| Sum["sum of counts"]
    
    CountValue -.harvest.-> Count
```

**Implementation Details:**
- `Collector::Fruit = usize`
- `SegmentCollector::Fruit = usize`
- `requires_scoring()` returns `false`
- `merge_fruits()` sums segment counts

**Sources:** [src/collector/count_collector.rs:1-76]()

### TopDocs Collector

`TopDocs` maintains the top-K documents sorted by score or a custom sort key. It uses a sophisticated two-phase algorithm:

```mermaid
graph TB
    TopDocs["TopDocs<br/>(configuration)"]
    
    SortConfig{"Sorting By?"}
    
    TopDocs --> SortConfig
    
    SortConfig -->|Score| TopByScore["TopBySortKeyCollector<br/>SortBySimilarityScore"]
    SortConfig -->|FastField| TopByField["TopBySortKeyCollector<br/>SortByStaticFastValue"]
    SortConfig -->|Custom| TopByCustom["TopBySortKeyCollector<br/>custom SortKeyComputer"]
    
    TopByScore --> TopNComputer["TopNComputer<br/>(per-segment)"]
    TopByField --> TopNComputer
    TopByCustom --> TopNComputer
    
    TopNComputer -->|"buffer: Vec<ComparableDoc>"| Buffer["2 * top_n capacity"]
    TopNComputer -->|"threshold: Option<Score>"| Threshold["prunes documents"]
```

The `TopNComputer` maintains a buffer with capacity `2 * top_n`. When full, it uses `select_nth_unstable_by()` to partition and truncate to the top N elements, updating the threshold to prune future documents.

**Key Classes:**
- `TopDocs`: Configuration object with `limit` and `offset` [src/collector/top_score_collector.rs:61-144]()
- `TopNComputer<Score, D, C>`: Core top-K algorithm [src/collector/top_score_collector.rs:509-680]()
- `ComparableDoc<T, D>`: Document with sort key and doc address [src/collector/top_collector.rs:6-13]()

**Algorithm Characteristics:**
- Theoretical complexity: O(N + K) for N documents and K results
- Stable sorting: ties broken by ascending `DocAddress`
- Threshold pruning: eliminates documents below current Kth element
- Pattern-defeating QuickSort used for final ordering

**Sources:** [src/collector/top_score_collector.rs:18-437](), [src/collector/top_score_collector.rs:494-696]()

### TopNComputer Implementation Details

The `TopNComputer` is the core data structure for efficient top-K computation:

| Field | Type | Purpose |
|-------|------|---------|
| `buffer` | `Vec<ComparableDoc<Score, D>>` | Stores candidates (capacity = 2 * top_n) |
| `top_n` | `usize` | Target number of results |
| `threshold` | `Option<Score>` | Current minimum qualifying score |
| `comparator` | `C` | Defines ordering (natural or reverse) |

**Collection Process:**
1. `push()` checks if score exceeds threshold [src/collector/top_score_collector.rs:622-630]()
2. `append_doc()` adds to buffer if capacity available [src/collector/top_score_collector.rs:636-645]()
3. When buffer reaches capacity, `truncate_top_n()` partitions at Kth element [src/collector/top_score_collector.rs:648-659]()
4. `into_sorted_vec()` produces final sorted results [src/collector/top_score_collector.rs:662-669]()

**Sources:** [src/collector/top_score_collector.rs:509-680]()

### FacetCollector

`FacetCollector` computes hierarchical facet counts by collapsing child facets to their parent level:

```mermaid
graph TB
    FacetCollector["FacetCollector<br/>field_name + facets"]
    
    FacetSegmentCollector["FacetSegmentCollector"]
    
    FacetCollector -->|"for_segment()"| FacetSegmentCollector
    
    FacetReader["FacetReader<br/>(per-document facet ords)"]
    
    CollapseMapping["compressed_collapse_mapping<br/>facet_ord → collapse_id"]
    
    Counts["counts: Vec<u64><br/>collapse_id → count"]
    
    FacetSegmentCollector --> FacetReader
    FacetSegmentCollector --> CollapseMapping
    FacetSegmentCollector --> Counts
    
    FacetReader -->|"facet_ords(doc)"| DocFacets["Iterator<facet_ord>"]
    DocFacets --> CollapseMapping
    CollapseMapping --> Counts
```

**Collapse Mapping Algorithm:**

For a query requesting facets at `/category`, documents with facets like `/category/fiction/fantasy` and `/category/fiction/horror` both collapse to `/category/fiction`. The mapping is precomputed during `for_segment()`:

1. `compute_collapse_mapping()` iterates the segment's facet dictionary [src/collector/facet_collector.rs:344-365]()
2. For each facet, determines parent at requested depth [src/collector/facet_collector.rs:309-342]()
3. `compress_mapping()` creates compact representation of duplicates [src/collector/facet_collector.rs:237-258]()

**Collection Process:**

During `collect()`, the collector:
1. Iterates all facet ordinals for the document [src/collector/facet_collector.rs:372]()
2. Maps each ordinal to its collapsed parent [src/collector/facet_collector.rs:373]()
3. Increments count only once per unique parent [src/collector/facet_collector.rs:374]()

**Sources:** [src/collector/facet_collector.rs:183-409]()

## Collector Composition Patterns

### Tuple Composition

Tantivy implements the `Collector` and `SegmentCollector` traits for tuples up to size 4, enabling zero-cost composition:

```mermaid
graph LR
    TupleCollector["(CollectorA, CollectorB)"]
    
    TupleSegment["(SegmentCollectorA, SegmentCollectorB)"]
    
    TupleCollector -->|"for_segment()"| TupleSegment
    
    TupleSegment -->|"collect(doc, score)"| CollectA["segA.collect()"]
    TupleSegment -->|"collect(doc, score)"| CollectB["segB.collect()"]
    
    TupleSegment -->|"harvest()"| TupleFruit["(FruitA, FruitB)"]
```

**Example Usage:**
```rust
let (count, top_docs) = searcher.search(
    &query, 
    &(Count, TopDocs::with_limit(10).order_by_score())
)?;
```

The tuple implementation delegates to each component:
- `requires_scoring()`: returns `true` if any component requires it [src/collector/mod.rs:346-348]()
- `collect()`: calls collect on both components [src/collector/mod.rs:374-377]()
- `merge_fruits()`: merges fruits independently [src/collector/mod.rs:350-364]()

**Sources:** [src/collector/mod.rs:322-387]()

### MultiCollector for Dynamic Composition

When collector types are unknown at compile time, `MultiCollector` provides dynamic composition via trait objects:

```mermaid
graph TB
    MultiCollector["MultiCollector<br/>(owns Vec of boxed collectors)"]
    
    AddCollector["add_collector()"]
    
    FruitHandle["FruitHandle<TFruit><br/>(typed extraction handle)"]
    
    MultiCollector --> AddCollector
    AddCollector --> FruitHandle
    
    BoxedCollector["Box<dyn Collector>"]
    
    MultiCollector -.contains.-> BoxedCollector
    
    MultiFruit["MultiFruit<br/>(Vec of boxed fruits)"]
    
    Extract["handle.extract()"]
    
    MultiFruit --> Extract
    Extract --> TypedFruit["TFruit<br/>(downcast)"]
```

**Type-Erased Architecture:**

`MultiCollector` uses wrapper types to convert typed collectors into trait objects:
- `CollectorWrapper<TCollector>` wraps a concrete collector [src/collector/multi_collector.rs:14-55]()
- `SegmentCollectorWrapper<TSegmentCollector>` wraps segment collectors [src/collector/multi_collector.rs:85-102]()
- `BoxableSegmentCollector` trait enables dynamic dispatch [src/collector/multi_collector.rs:75-83]()

**Usage Pattern:**
```rust
let mut collectors = MultiCollector::new();
let top_handle = collectors.add_collector(TopDocs::with_limit(10));
let count_handle = collectors.add_collector(Count);

let mut fruits = searcher.search(&query, &collectors)?;

let top_docs = top_handle.extract(&mut fruits);
let count = count_handle.extract(&mut fruits);
```

**Sources:** [src/collector/multi_collector.rs:1-281]()

## Collection Execution Flow

The `Searcher::search()` method orchestrates collection across segments:

```mermaid
sequenceDiagram
    participant Searcher
    participant Collector
    participant Weight
    participant SegmentCollector
    
    Searcher->>Collector: requires_scoring()
    Collector-->>Searcher: bool
    
    loop for each segment
        Searcher->>Collector: for_segment(ord, reader)
        Collector-->>Searcher: SegmentCollector
        
        Searcher->>Weight: scorer(reader)
        Weight-->>Searcher: Scorer
        
        alt scoring required
            loop for each matching doc
                Weight->>SegmentCollector: collect(doc, score)
            end
        else no scoring
            loop for each doc block
                Weight->>SegmentCollector: collect_block(docs)
            end
        end
        
        Searcher->>SegmentCollector: harvest()
        SegmentCollector-->>Searcher: SegmentFruit
    end
    
    Searcher->>Collector: merge_fruits(vec[SegmentFruit])
    Collector-->>Searcher: Fruit
```

**Scoring vs Non-Scoring Paths:**

The execution path branches based on `requires_scoring()`:

| Path | Method | Deleted Docs | Use Case |
|------|--------|--------------|----------|
| Scoring | `for_each(reader, \|doc, score\|)` | Filtered via `alive_bitset` | TopDocs by score |
| No Scoring | `for_each_no_score(reader, \|docs\|)` | Filtered via `alive_bitset` | Count, facets |

When scoring is not required, tantivy passes blocks of document IDs to `collect_block()`, enabling vectorized processing and better CPU cache utilization.

**Sources:** [src/collector/mod.rs:186-221]()

## Default Collection Implementation

Tantivy provides `default_collect_segment_impl()` as the standard way to collect from a segment:

```mermaid
graph TB
    Start["default_collect_segment_impl()"]
    
    CheckAlive{"alive_bitset<br/>exists?"}
    CheckScoring{"requires<br/>scoring?"}
    
    Start --> CheckAlive
    Start --> CheckScoring
    
    CheckAlive -->|Yes| AliveTrue["filter deletions"]
    CheckAlive -->|No| AliveFalse["all docs alive"]
    
    CheckScoring -->|Yes| ScoreTrue["for_each(doc, score)"]
    CheckScoring -->|No| ScoreFalse["for_each_no_score(docs)"]
    
    AliveTrue --> ScoreTrue
    AliveTrue --> ScoreFalse
    AliveFalse --> ScoreTrue
    AliveFalse --> ScoreFalse
    
    ScoreTrue --> Collect1["segment_collector.collect()"]
    ScoreFalse --> Collect2["segment_collector.collect_block()"]
```

This function handles four combinations:
1. **With alive_bitset + scoring**: Filter deletions, call `collect(doc, score)` [src/collector/mod.rs:193-198]()
2. **With alive_bitset + no scoring**: Filter deletions, call `collect_block(docs)` [src/collector/mod.rs:200-207]()
3. **No alive_bitset + scoring**: Call `collect(doc, score)` directly [src/collector/mod.rs:209-212]()
4. **No alive_bitset + no scoring**: Call `collect_block(docs)` directly [src/collector/mod.rs:214-218]()

Collectors can override `Collector::collect_segment()` for custom behavior, but most use this default implementation.

**Sources:** [src/collector/mod.rs:186-221]()

## Sort Key Abstraction

For collectors that sort by custom criteria, tantivy provides the `SortKeyComputer` abstraction:

```mermaid
graph TB
    SortKeyComputer["SortKeyComputer<br/>(trait at searcher level)"]
    
    SegmentSortKeyComputer["SegmentSortKeyComputer<br/>(trait at segment level)"]
    
    SortKeyComputer -->|"segment_sort_key_computer()"| SegmentSortKeyComputer
    
    Implementations["Implementations"]
    
    SortBySimilarityScore["SortBySimilarityScore<br/>(BM25)"]
    SortByStaticFastValue["SortByStaticFastValue<br/>(fast field)"]
    SortByString["SortByString<br/>(string fast field)"]
    TweakScoreFn["TweakScoreFn<br/>(custom function)"]
    
    Implementations --> SortBySimilarityScore
    Implementations --> SortByStaticFastValue
    Implementations --> SortByString
    Implementations --> TweakScoreFn
    
    SortKeyComputer -.implemented by.-> Implementations
```

The `SortKeyComputer` trait separates global setup from per-segment computation:

| Method | Level | Purpose |
|--------|-------|---------|
| `segment_sort_key_computer(reader)` | Searcher | Creates per-segment computer with fast field readers |
| `segment_sort_key(doc, score)` | Segment | Computes sort key for a document |
| `convert_segment_sort_key(key)` | Searcher | Converts segment-local key to global key |

**Example: Tweaking Scores**

The `tweak_score()` method enables custom scoring via closures:

```rust
TopDocs::with_limit(10)
    .tweak_score(|segment_reader: &SegmentReader| {
        let popularity = segment_reader
            .fast_fields()
            .u64("popularity")?
            .first_or_default_col(0);
        
        move |doc: DocId, score: Score| {
            let pop = popularity.get_val(doc);
            score * (2.0 + pop as f32).log2()
        }
    })
```

The outer closure captures segment-level resources (fast field readers), while the inner closure computes per-document sort keys.

**Sources:** [src/collector/top_score_collector.rs:426-492]()

---

# Page: Aggregation System

# Aggregation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/aggregation/agg_req.rs](src/aggregation/agg_req.rs)
- [src/aggregation/agg_result.rs](src/aggregation/agg_result.rs)
- [src/aggregation/agg_tests.rs](src/aggregation/agg_tests.rs)
- [src/aggregation/bucket/histogram/histogram.rs](src/aggregation/bucket/histogram/histogram.rs)
- [src/aggregation/bucket/mod.rs](src/aggregation/bucket/mod.rs)
- [src/aggregation/bucket/range.rs](src/aggregation/bucket/range.rs)
- [src/aggregation/bucket/term_agg.rs](src/aggregation/bucket/term_agg.rs)
- [src/aggregation/collector.rs](src/aggregation/collector.rs)
- [src/aggregation/intermediate_agg_result.rs](src/aggregation/intermediate_agg_result.rs)
- [src/aggregation/metric/stats.rs](src/aggregation/metric/stats.rs)
- [src/aggregation/mod.rs](src/aggregation/mod.rs)
- [src/aggregation/segment_agg_result.rs](src/aggregation/segment_agg_result.rs)

</details>



The aggregation system provides functionality to compute statistics and group documents in search results. This system implements bucket aggregations (terms, histogram, range) that group documents by criteria, and metric aggregations that compute statistics over document values. The framework uses a three-tier architecture (request → intermediate → final) that enables distributed aggregation with result merging across segments and indices.

For information about the collector pattern and how aggregations integrate with search execution, see [Collector Framework](#6.2).

## Purpose and Scope

This document explains:
- **Core bucket aggregations**: Terms (group by unique values), Histogram (fixed-interval buckets), Range (user-defined ranges)
- **Metric aggregations**: Statistics computed over field values (avg, count, min, max, sum, stats, percentiles, etc.)
- **Intermediate results**: The intermediate representation that enables distributed merging
- **Three-tier architecture**: How requests convert to intermediate results and then final results
- **Distributed merging**: Combining aggregation results across segments and indices
- **Memory management**: Limits on bucket count and memory consumption

**Prerequisites**: All aggregations operate on [fast fields](#7) of types `u64`, `f64`, `i64`, `date`, and text fields with fast field configuration enabled.

Sources: [src/aggregation/mod.rs:1-129]()

## Architecture Overview

The aggregation framework uses a three-tier architecture to support both single-index and distributed aggregation scenarios:

### Three-Tier Result Model

**Diagram: Three-Tier Architecture for Aggregation Results**
```mermaid
graph TB
    subgraph "Request Tier"
        AggReq["Aggregations<br/>(FxHashMap&lt;String, Aggregation&gt;)<br/>src/aggregation/agg_req.rs"]
        AggVar["AggregationVariants<br/>(enum: Terms/Range/Histogram/Average/etc)<br/>src/aggregation/agg_req.rs:118-223"]
        AggReq --> AggVar
    end
    
    subgraph "Collection Tier - Segment Level"
        SegCol["trait SegmentAggregationCollector<br/>src/aggregation/segment_agg_result.rs:13-37"]
        TermCol["SegmentTermCollector<br/>src/aggregation/bucket/term_agg.rs:698-709"]
        HistCol["SegmentHistogramCollector<br/>src/aggregation/bucket/histogram/histogram.rs:284-289"]
        RangeCol["SegmentRangeCollector<br/>src/aggregation/bucket/range.rs:154-160"]
        StatsCol["SegmentStatsCollector<br/>src/aggregation/metric/stats.rs:190-202"]
        
        SegCol -.implements.- TermCol
        SegCol -.implements.- HistCol
        SegCol -.implements.- RangeCol
        SegCol -.implements.- StatsCol
    end
    
    subgraph "Intermediate Tier"
        IntermRes["IntermediateAggregationResults<br/>src/aggregation/intermediate_agg_result.rs:38-41"]
        IntermBucket["IntermediateBucketResult<br/>(Terms/Histogram/Range/Filter)<br/>src/aggregation/intermediate_agg_result.rs:423-448"]
        IntermMetric["IntermediateMetricResult<br/>(Average/Count/Stats/etc)<br/>src/aggregation/intermediate_agg_result.rs:300-322"]
        
        IntermRes --> IntermBucket
        IntermRes --> IntermMetric
    end
    
    subgraph "Final Tier"
        FinalRes["AggregationResults<br/>src/aggregation/agg_result.rs:18-20"]
        BucketRes["BucketResult<br/>src/aggregation/agg_result.rs:130-161"]
        MetricRes["MetricResult<br/>src/aggregation/agg_result.rs:82-104"]
        
        FinalRes --> BucketRes
        FinalRes --> MetricRes
    end
    
    AggReq --> SegCol
    SegCol --> |harvest| IntermRes
    IntermRes --> |merge_fruits| IntermRes
    IntermRes --> |into_final_result| FinalRes
```

**Request Tier**: User-defined aggregation structure (`Aggregations` type alias for `FxHashMap<String, Aggregation>`) with nested sub-aggregations. Elasticsearch-compatible JSON format.

**Intermediate Tier**: Optimized for merging results across segments. Contains raw statistics (sum, count) rather than computed values (average). The `IntermediateAggregationResults` struct [src/aggregation/intermediate_agg_result.rs:38-41]() holds a map of aggregation name to result. Serializable via Postcard for distributed aggregation.

**Final Tier**: Computed user-facing results in `AggregationResults` [src/aggregation/agg_result.rs:18-20](). Intermediate values are finalized (e.g., sum/count → average) during the `into_final_result` conversion [src/aggregation/intermediate_agg_result.rs:123-140]().

Sources: [src/aggregation/mod.rs:118-128](), [src/aggregation/intermediate_agg_result.rs:1-42](), [src/aggregation/agg_result.rs:1-44](), [src/aggregation/agg_req.rs:44-48]()

### Collector Integration

**Diagram: Collector Hierarchy and Data Flow**
```mermaid
graph LR
    subgraph "Top-Level Collectors"
        AggColl["AggregationCollector<br/>src/aggregation/collector.rs:23-36<br/>Fruit: AggregationResults"]
        DistColl["DistributedAggregationCollector<br/>src/aggregation/collector.rs:46-59<br/>Fruit: IntermediateAggregationResults"]
    end
    
    subgraph "Segment Level"
        AggSegColl["AggregationSegmentCollector<br/>src/aggregation/collector.rs:137-163"]
        AggData["AggregationsSegmentCtx<br/>src/aggregation/agg_data.rs<br/>(per-segment fast field accessors)"]
        BufColl["BufAggregationCollector<br/>src/aggregation/buf_collector.rs<br/>(batches 64 documents)"]
    end
    
    subgraph "Per-Document Collection"
        SegColl["Box&lt;dyn SegmentAggregationCollector&gt;"]
        TermData["TermsAggReqData<br/>src/aggregation/bucket/term_agg.rs:32-55"]
        HistData["HistogramAggReqData<br/>src/aggregation/bucket/histogram/histogram.rs:24-44"]
        MetricData["MetricAggReqData<br/>src/aggregation/metric/mod.rs"]
    end
    
    AggColl --> |for_segment| AggSegColl
    DistColl --> |for_segment| AggSegColl
    
    AggSegColl --> BufColl
    AggSegColl --> AggData
    BufColl --> SegColl
    
    AggData --> TermData
    AggData --> HistData
    AggData --> MetricData
    
    SegColl --> |collect_block| AggData
    SegColl --> |harvest| IntermRes["IntermediateAggregationResults"]
```

The `AggregationCollector` [src/aggregation/collector.rs:23-36]() creates `AggregationSegmentCollector` instances per segment via `for_segment` [src/aggregation/collector.rs:96-107](). Each segment collector uses `BufAggregationCollector` to buffer documents in blocks (DOC_BLOCK_SIZE = 64) before passing them to the underlying collectors for efficiency.

Sources: [src/aggregation/collector.rs:1-211](), [src/aggregation/buf_collector.rs:1-100]()

## Aggregation Types

### Type Hierarchy

```mermaid
graph TB
    Agg["Aggregation"]
    AggVar["AggregationVariants"]
    
    Agg --> AggVar
    Agg --> |sub_aggregation| SubAggs["Aggregations<br/>(nested)"]
    
    subgraph "Bucket Aggregations"
        Terms["Terms<br/>TermsAggregation"]
        Hist["Histogram<br/>HistogramAggregation"]
        DateHist["DateHistogram<br/>DateHistogramAggregationReq"]
        Range["Range<br/>RangeAggregation"]
        Filter["Filter<br/>FilterAggregation"]
    end
    
    subgraph "Metric Aggregations"
        Avg["Average<br/>AverageAggregation"]
        Count["Count<br/>CountAggregation"]
        Max["Max<br/>MaxAggregation"]
        Min["Min<br/>MinAggregation"]
        Sum["Sum<br/>SumAggregation"]
        Stats["Stats<br/>StatsAggregation"]
        ExtStats["ExtendedStats<br/>ExtendedStatsAggregation"]
        Perc["Percentiles<br/>PercentilesAggregationReq"]
        Card["Cardinality<br/>CardinalityAggregationReq"]
        TopHits["TopHits<br/>TopHitsAggregationReq"]
    end
    
    AggVar --> Terms
    AggVar --> Hist
    AggVar --> DateHist
    AggVar --> Range
    AggVar --> Filter
    
    AggVar --> Avg
    AggVar --> Count
    AggVar --> Max
    AggVar --> Min
    AggVar --> Sum
    AggVar --> Stats
    AggVar --> ExtStats
    AggVar --> Perc
    AggVar --> Card
    AggVar --> TopHits
    
    SubAggs -.can contain.- Agg
```

**Bucket Aggregations** create buckets (groups) of documents and can contain sub-aggregations. Each bucket has a key, document count, and optional nested aggregation results.

**Metric Aggregations** compute statistics over numeric field values. They are leaf aggregations (no sub-aggregations).

Sources: [src/aggregation/agg_req.rs:118-223](), [src/aggregation/mod.rs:38-54]()

### Supported Aggregation Details

| Type | Category | Description | Fast Field Types |
|------|----------|-------------|------------------|
| `Terms` | Bucket | Groups by unique field values | u64, i64, f64, text, date, bool, ipaddr |
| `Histogram` | Bucket | Fixed-interval numeric buckets | u64, i64, f64, date |
| `DateHistogram` | Bucket | Date-based histogram with calendar intervals | date |
| `Range` | Bucket | User-defined numeric ranges | u64, i64, f64, date |
| `Filter` | Bucket | Single bucket matching a query | N/A (query-based) |
| `Average` | Metric | Mean value | u64, i64, f64, date |
| `Count` | Metric | Value count | u64, i64, f64, date |
| `Max` / `Min` | Metric | Maximum/minimum value | u64, i64, f64, date |
| `Sum` | Metric | Sum of values | u64, i64, f64, date |
| `Stats` | Metric | Count, sum, min, max, avg | u64, i64, f64, date |
| `ExtendedStats` | Metric | Stats + variance, std dev | u64, i64, f64, date |
| `Percentiles` | Metric | Percentile values (TDigest) | u64, i64, f64, date |
| `Cardinality` | Metric | Approximate unique value count (HyperLogLog) | u64, i64, f64, text, date, bool, ipaddr |
| `TopHits` | Metric | Top N documents by sort order | Any field |

Sources: [src/aggregation/mod.rs:38-54]()

## Request Structure

### JSON Format

Aggregation requests use Elasticsearch-compatible JSON:

```json
{
  "price_ranges": {
    "range": {
      "field": "price",
      "ranges": [
        { "to": 50.0 },
        { "from": 50.0, "to": 100.0 },
        { "from": 100.0 }
      ]
    },
    "aggs": {
      "avg_in_range": {
        "avg": { "field": "price" }
      }
    }
  },
  "category_counts": {
    "terms": {
      "field": "category",
      "size": 10
    }
  }
}
```

The top-level structure is a map from user-defined names to `Aggregation` objects. Each aggregation has a type-specific configuration and an optional `aggs` field for sub-aggregations.

Sources: [src/aggregation/agg_req.rs:1-48](), [src/aggregation/mod.rs:24-88]()

### Core Data Structures

```mermaid
graph TB
    Aggs["Aggregations<br/>type: HashMap&lt;String, Aggregation&gt;"]
    Agg["Aggregation"]
    AggVar["AggregationVariants"]
    SubAgg["sub_aggregation: Aggregations"]
    
    Aggs --> |contains| Agg
    Agg --> |agg field| AggVar
    Agg --> |sub_aggregation field| SubAgg
    SubAgg -.recursive.- Aggs
    
    subgraph "Bucket Config Examples"
        TermsCfg["TermsAggregation<br/>field: String<br/>size: u32<br/>segment_size: u32<br/>order: CustomOrder"]
        HistCfg["HistogramAggregation<br/>field: String<br/>interval: f64<br/>offset: f64<br/>min_doc_count: u64"]
        RangeCfg["RangeAggregation<br/>field: String<br/>ranges: Vec&lt;RangeAggregationRange&gt;<br/>keyed: bool"]
    end
    
    subgraph "Metric Config Examples"
        StatsCfg["StatsAggregation<br/>field: String<br/>missing: Option&lt;f64&gt;"]
        AvgCfg["AverageAggregation<br/>field: String"]
    end
    
    AggVar --> TermsCfg
    AggVar --> HistCfg
    AggVar --> RangeCfg
    AggVar --> StatsCfg
    AggVar --> AvgCfg
```

The `Aggregation` struct [src/aggregation/agg_req.rs:50-63]() contains:
- `agg`: The aggregation type and configuration (`AggregationVariants`)
- `sub_aggregation`: Nested aggregations (`Aggregations`)

Sources: [src/aggregation/agg_req.rs:44-107]()

## Execution Flow

### From Request to Results

```mermaid
graph TB
    subgraph "1. Initialization"
        Req["Aggregations"]
        Collector["AggregationCollector::from_aggs"]
        Req --> Collector
    end
    
    subgraph "2. Per-Segment Setup"
        ForSeg["Collector::for_segment"]
        BuildData["build_aggregations_data_from_req"]
        BuildCollector["build_segment_agg_collectors_root"]
        
        ForSeg --> BuildData
        BuildData --> BuildCollector
        BuildCollector --> SegCollector["AggregationSegmentCollector"]
    end
    
    subgraph "3. Document Collection"
        Collect["collect / collect_block"]
        BufColl["BufAggregationCollector<br/>(buffers 64 docs)"]
        ActualColl["SegmentAggregationCollector<br/>(terms/histogram/range/etc)"]
        
        Collect --> BufColl
        BufColl --> |flush when full| ActualColl
    end
    
    subgraph "4. Per-Segment Harvest"
        Harvest["harvest"]
        ToIntermediate["add_intermediate_aggregation_result"]
        IntermResult["IntermediateAggregationResults"]
        
        Harvest --> ToIntermediate
        ToIntermediate --> IntermResult
    end
    
    subgraph "5. Merge and Finalize"
        MergeFruits["merge_fruits"]
        IntoFinal["into_final_result"]
        FinalResult["AggregationResults"]
        
        IntermResult --> MergeFruits
        MergeFruits --> IntoFinal
        IntoFinal --> FinalResult
    end
    
    Collector --> ForSeg
    SegCollector --> Collect
    ActualColl --> Harvest
```

**Step 1**: Create `AggregationCollector` from request [src/aggregation/collector.rs:28-36]()

**Step 2**: For each segment, build `AggregationsSegmentCtx` containing accessors to fast fields and create segment-level collectors [src/aggregation/collector.rs:96-107]()

**Step 3**: Documents are collected in blocks via `collect_block` [src/aggregation/collector.rs:184-194](). The `BufAggregationCollector` buffers up to 64 documents before flushing to actual collectors.

**Step 4**: On `harvest`, collectors convert their internal state to `IntermediateAggregationResults` [src/aggregation/collector.rs:196-209]()

**Step 5**: The collector merges intermediate results from all segments and converts to final results [src/aggregation/collector.rs:113-119]()

Sources: [src/aggregation/collector.rs:91-134](), [src/aggregation/buf_collector.rs:1-100]()

### Segment Context

```mermaid
graph TB
    AggData["AggregationsSegmentCtx"]
    
    subgraph "Per-Request Data Collections"
        TermVec["term_req_data: Vec&lt;TermsAggReqData&gt;"]
        HistVec["histogram_req_data: Vec&lt;HistogramAggReqData&gt;"]
        RangeVec["range_req_data: Vec&lt;RangeAggReqData&gt;"]
        MetricVec["metric_req_data: Vec&lt;MetricAggReqData&gt;"]
    end
    
    subgraph "Request Data Contents"
        TermReq["TermsAggReqData:<br/>accessor: Column&lt;u64&gt;<br/>column_block_accessor: ColumnBlockAccessor&lt;u64&gt;<br/>sub_aggregation_blueprint: Option&lt;Box&lt;dyn SegmentAggregationCollector&gt;&gt;"]
        
        HistReq["HistogramAggReqData:<br/>accessor: Column&lt;u64&gt;<br/>bounds: HistogramBounds<br/>offset: f64"]
        
        MetricReq["MetricAggReqData:<br/>accessor: Column&lt;u64&gt;<br/>field_type: ColumnType<br/>collecting_for: StatsType"]
    end
    
    AggData --> TermVec
    AggData --> HistVec
    AggData --> RangeVec
    AggData --> MetricVec
    
    TermVec -.example.- TermReq
    HistVec -.example.- HistReq
    MetricVec -.example.- MetricReq
    
    AggData --> Context["context: AggContextParams<br/>(limits, tokenizers)"]
```

`AggregationsSegmentCtx` [src/aggregation/agg_data.rs:1-500]() holds all segment-specific data needed during collection:
- Fast field accessors (`Column<u64>`) for reading values
- Block accessors (`ColumnBlockAccessor<u64>`) for efficient batch reads
- Sub-aggregation blueprints for creating nested collectors
- Context with memory limits and tokenizers

Sources: [src/aggregation/agg_data.rs:1-100]()

## Bucket Aggregations

### Terms Aggregation

Groups documents by unique field values, similar to SQL `GROUP BY`.

**Key Components**:
- `SegmentTermCollector` [src/aggregation/bucket/term_agg.rs:358-460](): Collects term IDs and counts per segment
- `TermBuckets` [src/aggregation/bucket/term_agg.rs:334-354](): HashMap of term_id → count, plus sub-aggregation collectors
- `IntermediateTermBucketResult` [src/aggregation/intermediate_agg_result.rs:588-641](): Merges results across segments

**Important Parameters**:
- `size`: Number of top buckets to return (default 10)
- `segment_size`: Number of buckets to collect per segment before cutoff (default 10 * size)
- `order`: Sort by `_count`, `_key`, or metric sub-aggregation
- `min_doc_count`: Minimum documents required for bucket inclusion (default 1)
- `missing`: Value to use for documents without the field

**Diagram: Terms Aggregation Collection Process**
```mermaid
graph LR
    Doc["Document"] --> Fetch["ColumnBlockAccessor::fetch_block<br/>src/aggregation/bucket/term_agg.rs:746-755"]
    Fetch --> TermID["term_id: u64<br/>(dictionary ordinal for text)"]
    TermID --> Entry["TermAggregationMap::term_entry<br/>src/aggregation/bucket/term_agg.rs:554-558"]
    Entry --> Increment["bucket.count += 1<br/>src/aggregation/bucket/term_agg.rs:786"]
    
    TermID --> SubAgg["bucket.sub_agg.collect?<br/>src/aggregation/bucket/term_agg.rs:787"]
    SubAgg --> SubResult["Sub-aggregation results"]
```

When collecting, the `SegmentTermCollector::collect_block` [src/aggregation/bucket/term_agg.rs:736-801]() fetches term IDs from the fast field via `ColumnBlockAccessor` (for text fields, these are dictionary ordinals). It increments counts in either a `VecTermBuckets` or `HashMapTermBuckets` depending on the term cardinality, and recursively collects sub-aggregations for each term.

Sources: [src/aggregation/bucket/term_agg.rs:736-801]()

**Accuracy Considerations**:
- Each segment returns up to `segment_size` terms
- `sum_other_doc_count`: Documents that didn't make it into top terms
- `doc_count_error_upper_bound`: Upper bound on document count error (if `show_term_doc_count_error` is true)

The terms aggregation tracks the largest bucket that didn't fit to estimate error bounds [src/aggregation/bucket/term_agg.rs:77-94]().

**String Handling**: For text fields, term IDs are ordinals in the dictionary. Final results convert ordinals to strings via `Dictionary::sorted_ords_to_term_cb` [src/aggregation/bucket/term_agg.rs:629-644]().

Sources: [src/aggregation/bucket/term_agg.rs:1-777](), [src/aggregation/bucket/term_agg.rs:67-135]()

### Histogram Aggregation

Creates fixed-interval buckets for numeric or date values.

**Bucket Calculation**:
```
bucket_pos = floor((value - offset) / interval)
bucket_key = bucket_pos * interval + offset
```

**Example**: With interval=10.0, offset=5.0:
- Value 9 → bucket_pos=0, key=5 (range [5, 15))
- Value 12 → bucket_pos=0, key=5 (range [5, 15))
- Value 18 → bucket_pos=1, key=15 (range [15, 25))

**Key Components**:
- `SegmentHistogramCollector` [src/aggregation/bucket/histogram/histogram.rs:283-371](): Maintains buckets as HashMap<bucket_pos, bucket_entry>
- `HistogramAggregation` [src/aggregation/bucket/histogram/histogram.rs:96-206](): Configuration with interval, offset, bounds

**Important Parameters**:
- `interval`: Bucket width (must be positive)
- `offset`: Shift the bucket grid (default 0, must be in [0, interval))
- `min_doc_count`: Filter empty buckets (default 0 = include all)
- `hard_bounds`: Filter values outside [min, max]
- `extended_bounds`: Extend range to include empty buckets (cannot use with `min_doc_count > 0`)
- `keyed`: Return buckets as HashMap instead of array

**Gap Filling**: When `min_doc_count == 0`, the system generates all buckets between min and max values, creating empty buckets for missing intervals [src/aggregation/bucket/histogram/histogram.rs:448-502]().

**Date Histogram**: The `DateHistogram` variant normalizes intervals from milliseconds to nanoseconds (tantivy's internal date representation) [src/aggregation/bucket/histogram/histogram.rs:159-174]().

Sources: [src/aggregation/bucket/histogram/histogram.rs:1-605](), [src/aggregation/bucket/histogram/histogram.rs:52-206]()

### Range Aggregation

Creates buckets for user-defined numeric ranges.

**Key Features**:
- Ranges are `[from, to)` (inclusive start, exclusive end)
- Gaps between ranges are automatically filled
- Buckets extended to cover `[u64::MIN, u64::MAX]`

**Collection Process**:
```mermaid
graph LR
    Value["Field value: u64"] --> BinSearch["Binary search by range.start"]
    BinSearch --> BucketPos["bucket_pos"]
    BucketPos --> Increment["buckets[pos].doc_count += 1"]
    BucketPos --> SubAgg["sub_aggregation?.collect"]
```

The collector uses binary search to find the matching bucket [src/aggregation/bucket/range.rs:353-361]().

**Range Extension**: User ranges are sorted and extended:
1. If first range doesn't start at `u64::MIN`, prepend `[MIN, first.start)`
2. Fill gaps between consecutive ranges
3. If last range doesn't end at `u64::MAX`, append `[last.end, MAX)`

This ensures all documents fall into exactly one bucket [src/aggregation/bucket/range.rs:402-444]().

**Key Conversion**: For fast fields, ranges in f64 space are converted to u64 space using monotonic mappings, preserving order [src/aggregation/bucket/range.rs:376-398]().

Sources: [src/aggregation/bucket/range.rs:1-474](), [src/aggregation/bucket/range.rs:41-86]()

### Filter Aggregation

Creates a single bucket containing documents matching a query.

**Structure**:
```json
{
  "electronics_only": {
    "filter": {
      "term": { "category": "electronics" }
    },
    "aggs": {
      "avg_price": {
        "avg": { "field": "price" }
      }
    }
  }
}
```

The filter aggregation parses the query, executes it per segment, and collects matching documents into a single bucket. Sub-aggregations are computed only on documents matching the filter.

Sources: [src/aggregation/bucket/filter.rs:1-300]()

## Metric Aggregations

### Statistics Aggregations

All statistics aggregations use a common collector `SegmentStatsCollector` [src/aggregation/metric/stats.rs:190-309]() that maintains:
- `count`: Number of values
- `sum`: Sum using Kahan algorithm for numerical stability
- `min` / `max`: Minimum and maximum values
- `delta`: Compensation term for Kahan summation

**Kahan Summation**: Reduces floating-point rounding errors when summing many values [src/aggregation/metric/stats.rs:157-161]():
```
y = value - delta
t = sum + y  
delta = (t - sum) - y
sum = t
```

**StatsType Enum** [src/aggregation/metric/stats.rs:169-188]() determines what the collector computes:
| StatsType | Output | Description |
|-----------|--------|-------------|
| `Average` | `avg` | sum / count |
| `Count` | `count` | Number of values |
| `Max` | `max` | Maximum value |
| `Min` | `min` | Minimum value |
| `Sum` | `sum` | Sum of values |
| `Stats` | All stats | count, sum, min, max, avg |
| `ExtendedStats` | Extended | Stats + sum_of_squares, variance, std_deviation |

**Intermediate Results**: The collector converts to appropriate intermediate result based on `StatsType` [src/aggregation/metric/stats.rs:244-261]().

Sources: [src/aggregation/metric/stats.rs:1-310]()

### Specialized Metric Aggregations

**Percentiles** [src/aggregation/metric/percentiles.rs:1-500](): Uses TDigest algorithm for approximate percentile computation. Maintains centroids that represent value clusters, allowing efficient merging across segments.

**Cardinality** [src/aggregation/metric/cardinality.rs:1-400](): Uses HyperLogLog++ for approximate unique value counting. Provides memory-efficient cardinality estimation with controllable precision.

**TopHits** [src/aggregation/metric/top_hits.rs:1-600](): Maintains a TopN data structure with document IDs and sort values. Returns the top N documents within each bucket, sorted by specified fields.

Sources: [src/aggregation/metric/mod.rs:1-100]()

## Distributed Aggregation

### Three-Tier Design Rationale

The separation between intermediate and final results enables distributed aggregation:

```mermaid
graph TB
    subgraph "Index 1"
        S1A["Segment 1A"] --> I1A["Intermediate"]
        S1B["Segment 1B"] --> I1B["Intermediate"]
        I1A --> M1["Merge"]
        I1B --> M1
        M1 --> Index1Result["IntermediateAggregationResults"]
    end
    
    subgraph "Index 2"
        S2A["Segment 2A"] --> I2A["Intermediate"]
        S2B["Segment 2B"] --> I2B["Intermediate"]
        I2A --> M2["Merge"]
        I2B --> M2
        M2 --> Index2Result["IntermediateAggregationResults"]
    end
    
    Index1Result --> |Serialize| Wire["Network/Postcard"]
    Index2Result --> |Serialize| Wire
    
    Wire --> Coordinator["Coordinator"]
    Coordinator --> |merge_fruits| Combined["Combined Intermediate"]
    Combined --> |into_final_result| Final["AggregationResults"]
```

**Distributed Collector**: `DistributedAggregationCollector` [src/aggregation/collector.rs:38-89]() returns `IntermediateAggregationResults` instead of `AggregationResults`, allowing results to be serialized and merged across nodes.

**Serialization**: Intermediate results should use binary formats like Postcard, not JSON [src/aggregation/mod.rs:27-28](). JSON de/serialization is only for final results.

Sources: [src/aggregation/collector.rs:38-89](), [src/aggregation/mod.rs:119-128]()

### Merging Strategy

#### Metric Merging

Metrics merge by combining raw statistics in `IntermediateMetricResult::merge_fruits` [src/aggregation/intermediate_agg_result.rs:362-418]():
- **Average**: Merge `IntermediateAverage` by summing counts and values [src/aggregation/metric/average.rs:1-100]()
- **Stats**: Merge `IntermediateStats` using Kahan summation algorithm [src/aggregation/metric/stats.rs:113-125]() to maintain numerical precision
- **Percentiles**: Merge `PercentilesCollector` TDigest centroids [src/aggregation/metric/percentiles.rs:1-100]()
- **Cardinality**: Merge `CardinalityCollector` HyperLogLog registers [src/aggregation/metric/cardinality.rs:1-100]()

#### Bucket Merging

**Terms**: The `IntermediateTermBucketResult::merge_fruits` [src/aggregation/intermediate_agg_result.rs:594-641]() merges HashMaps of term → bucket entry:
```rust
merge_maps(&mut term_res_left.entries, term_res_right.entries)?;
term_res_left.sum_other_doc_count += term_res_right.sum_other_doc_count;
term_res_left.doc_count_error_upper_bound += term_res_right.doc_count_error_upper_bound;
```

**Histogram**: The `IntermediateBucketResult::Histogram` variant [src/aggregation/intermediate_agg_result.rs:568-619]() merges bucket vectors by key, summing doc_counts for matching buckets using a two-pointer merge.

**Range**: The `IntermediateRangeBucketResult` [src/aggregation/intermediate_agg_result.rs:563-567]() merges by range key string (like "3-7"), combining buckets with same key.

**Recursive Merging**: Sub-aggregations are merged recursively within each bucket via `IntermediateAggregationResults::merge_fruits` [src/aggregation/intermediate_agg_result.rs:655-662]().

Sources: [src/aggregation/intermediate_agg_result.rs:546-640](), [src/aggregation/metric/stats.rs:113-125]()

### Code Entity Mapping for Distributed Flow

**Diagram: Distributed Aggregation Code Entity Flow**
```mermaid
graph TB
    subgraph "Collector Construction"
        DistColl["DistributedAggregationCollector::from_aggs<br/>src/aggregation/collector.rs:51-58<br/>(agg: Aggregations, context: AggContextParams)"]
        AggSegColl["AggregationSegmentCollector::from_agg_req_and_reader<br/>src/aggregation/collector.rs:143-162<br/>(agg: &Aggregations, reader: &SegmentReader)"]
    end
    
    subgraph "Segment Collection"
        CollectBlock["SegmentAggregationCollector::collect_block<br/>src/aggregation/segment_agg_result.rs:26-30<br/>(docs: &[DocId], agg_data: &mut AggregationsSegmentCtx)"]
        SegCollectors["SegmentTermCollector::collect_block<br/>src/aggregation/bucket/term_agg.rs:736-801<br/><br/>SegmentHistogramCollector::collect_block<br/>src/aggregation/bucket/histogram/histogram.rs:316-362<br/><br/>SegmentRangeCollector::collect_block<br/>src/aggregation/bucket/range.rs:252-277"]
    end
    
    subgraph "Harvest to Intermediate"
        Harvest["AggregationSegmentCollector::harvest<br/>src/aggregation/collector.rs:196-209"]
        AddIntermediate["SegmentAggregationCollector::add_intermediate_aggregation_result<br/>src/aggregation/segment_agg_result.rs:14-18<br/>(agg_data, results: &mut IntermediateAggregationResults)"]
        IntermRes["IntermediateAggregationResults<br/>src/aggregation/intermediate_agg_result.rs:38-41"]
    end
    
    subgraph "Merge Phase"
        MergeFruits["IntermediateAggregationResults::merge_fruits<br/>src/aggregation/intermediate_agg_result.rs:184-197<br/>(other: IntermediateAggregationResults)"]
        BucketMerge["IntermediateBucketResult::merge_fruits<br/>src/aggregation/intermediate_agg_result.rs:546-640"]
        MetricMerge["IntermediateMetricResult::merge_fruits<br/>src/aggregation/intermediate_agg_result.rs:362-418"]
    end
    
    subgraph "Finalization"
        IntoFinal["IntermediateAggregationResults::into_final_result<br/>src/aggregation/intermediate_agg_result.rs:123-140<br/>(req: Aggregations, limits: AggregationLimitsGuard)"]
        FinalRes["AggregationResults<br/>src/aggregation/agg_result.rs:18-20"]
    end
    
    DistColl --> AggSegColl
    AggSegColl --> CollectBlock
    CollectBlock --> SegCollectors
    SegCollectors --> Harvest
    Harvest --> AddIntermediate
    AddIntermediate --> IntermRes
    
    IntermRes --> MergeFruits
    MergeFruits --> BucketMerge
    MergeFruits --> MetricMerge
    
    IntermRes --> IntoFinal
    IntoFinal --> FinalRes
```

Sources: [src/aggregation/collector.rs:46-89](), [src/aggregation/intermediate_agg_result.rs:183-198](), [src/aggregation/intermediate_agg_result.rs:123-140](), [src/aggregation/segment_agg_result.rs:13-37]()

## Memory and Limits

### Limit Enforcement

The framework enforces limits to prevent excessive memory usage and unbounded bucket creation:

**Default Limits**:
- `DEFAULT_BUCKET_LIMIT`: 65,000 buckets [src/aggregation/collector.rs:15]()
- `DEFAULT_MEMORY_LIMIT`: 500 MB [src/aggregation/collector.rs:18]()

**AggregationLimitsGuard** [src/aggregation/agg_limits.rs:1-200]() tracks:
- `memory_consumed`: Bytes allocated for aggregation data structures
- `bucket_count`: Total number of buckets created
- Limits are checked via `add_memory_consumed` before allocations

**Memory Tracking Points**:
- Creating new buckets in Terms aggregation [src/aggregation/bucket/term_agg.rs:444-450]()
- Histogram bucket creation [src/aggregation/bucket/histogram/histogram.rs:353-359]()
- Range bucket initialization [src/aggregation/bucket/range.rs:342-344]()

**Failure Mode**: When limits are exceeded, collection returns `TantivyError::AggregationError(AggregationError::BucketLimitExceeded)` or similar [src/aggregation/collector.rs:131-138]().

### Memory Consumption Calculation

Each aggregation type estimates its memory usage:
- **Terms**: `size_of::<Self>() + HashMap memory + sub_aggregation memory` [src/aggregation/bucket/term_agg.rs:462-467]()
- **Histogram**: `size_of::<Self>() + HashMap memory + sub_aggregation memory` [src/aggregation/bucket/histogram/histogram.rs:374-379]()

The `MemoryConsumption` trait [src/aggregation/agg_limits.rs:1-50]() provides consistent memory estimation for HashMaps and other collections.

Sources: [src/aggregation/collector.rs:14-18](), [src/aggregation/agg_limits.rs:1-200]()

## Nested Sub-Aggregations

### Sub-Aggregation Blueprint Pattern

Bucket aggregations support nested sub-aggregations via a blueprint pattern:

1. **Blueprint Creation**: During collector initialization, build a prototype `Box<dyn SegmentAggregationCollector>` [src/aggregation/bucket/term_agg.rs:497-505]()

2. **Per-Bucket Cloning**: When a document falls into a bucket, clone the blueprint if needed [src/aggregation/bucket/term_agg.rs:435-441]():
```rust
let sub_aggregations = self
    .term_buckets
    .sub_aggs
    .entry(term_id)
    .or_insert_with(|| blueprint.clone());
sub_aggregations.collect(doc, agg_data)?;
```

3. **Harvest**: Convert each bucket's sub-aggregation collector to intermediate results [src/aggregation/bucket/term_agg.rs:558-580]()

This pattern allows each bucket to maintain independent aggregation state for its documents.

### Example: Terms with Average Sub-Aggregation

```json
{
  "category_breakdown": {
    "terms": { "field": "category" },
    "aggs": {
      "avg_price": {
        "avg": { "field": "price" }
      }
    }
  }
}
```

**Collection Flow**:
1. Terms collector creates buckets for each category
2. Each bucket has its own `SegmentStatsCollector` for average
3. When doc falls into category "electronics", its price is collected by that bucket's average collector
4. Final result contains average price per category

Sources: [src/aggregation/bucket/term_agg.rs:497-510](), [src/aggregation/agg_data.rs:1-100]()

### Ordering by Sub-Aggregation

Terms aggregation supports ordering by metric sub-aggregation values [src/aggregation/bucket/term_agg.rs:520-546]():

```json
{
  "terms": {
    "field": "category",
    "order": { "avg_price": "desc" }
  },
  "aggs": {
    "avg_price": { "avg": { "field": "price" } }
  }
}
```

The `OrderTarget::SubAggregation(name)` variant identifies which metric to use for sorting. The system validates that the named sub-aggregation exists and is a metric [src/aggregation/bucket/term_agg.rs:484-494]().

Sources: [src/aggregation/bucket/term_agg.rs:232-245](), [src/aggregation/bucket/mod.rs:53-86]()

---

# Page: Fast Fields (Columnar Storage)

# Fast Fields (Columnar Storage)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/fastfield/mod.rs](src/fastfield/mod.rs)
- [src/fastfield/writer.rs](src/fastfield/writer.rs)

</details>



Fast fields are tantivy's column-oriented storage system, equivalent to Lucene's DocValues. They provide efficient random access to field values by document ID, enabling operations that require accessing the same field across many documents: scoring, sorting, grouping, aggregation, filtering, and faceting.

Unlike the inverted index which is optimized for finding documents that contain specific terms, fast fields are optimized for retrieving field values given a document ID. This page covers the fast field architecture and data model. For implementation details, see [Fast Field Writing](#7.1) and [Fast Field Reading](#7.2). For storage layer details, see [Storage Architecture](#8).

## Core Architecture

Fast fields use a columnar storage model where each field is stored as a separate column, allowing random access by document ID with O(1) lookup performance. The system is built on the `columnar` sub-crate which handles compression and encoding.

```mermaid
graph TB
    subgraph "Fast Field System"
        FFWriter["FastFieldsWriter"]
        FFReaders["FastFieldReaders"]
        Schema["Schema<br/>(FAST flag)"]
    end
    
    subgraph "Columnar Layer"
        ColWriter["ColumnarWriter<br/>(from columnar crate)"]
        ColReader["ColumnarReader"]
        Column["Column&lt;T&gt;<br/>(typed accessor)"]
    end
    
    subgraph "Storage"
        FastFile[".fast file<br/>(per segment)"]
        Directory["Directory"]
    end
    
    Schema -->|"fields with FAST flag"| FFWriter
    FFWriter -->|"records values"| ColWriter
    ColWriter -->|"serialize"| FastFile
    
    FastFile -->|"open"| ColReader
    ColReader -->|"access column"| FFReaders
    FFReaders -->|"typed access"| Column
    
    FastFile <-->|"read/write"| Directory
    
    Column -.->|"get_val(DocId)<br/>O(1) lookup"| DocAccess["Document Value"]
```

**Sources:** [src/fastfield/mod.rs:1-29](), [src/fastfield/writer.rs:16-26]()

The system consists of three main components:

| Component | Purpose | Key Types |
|-----------|---------|-----------|
| **Writing** | Convert document values to columnar format during indexing | `FastFieldsWriter`, `ColumnarWriter` |
| **Storage** | Persist compressed columnar data in `.fast` files | Various codecs (bitpacking, linear, etc.) |
| **Reading** | Provide random access to values by document ID | `FastFieldReaders`, `Column<T>` |

## The FastValue Trait

The `FastValue` trait defines types that can be stored in fast fields. It extends `MonotonicallyMappableToU64` from the columnar crate, which enables all numeric types to be stored efficiently as `u64` values internally.

```mermaid
graph TB
    subgraph "Type System"
        FastValue["FastValue trait"]
        Monotonic["MonotonicallyMappableToU64<br/>(from columnar crate)"]
        Type["Type enum<br/>(schema types)"]
    end
    
    subgraph "Supported Types"
        U64["u64"]
        I64["i64"]
        F64["f64"]
        Bool["bool"]
        DateTime["DateTime"]
        Str["String/Text"]
        Bytes["Bytes"]
        IpAddr["Ipv6Addr"]
        Facet["Facet"]
    end
    
    FastValue -->|"extends"| Monotonic
    FastValue -->|"to_type()"| Type
    
    U64 -.implements.-> FastValue
    I64 -.implements.-> FastValue
    F64 -.implements.-> FastValue
    Bool -.implements.-> FastValue
    DateTime -.implements.-> FastValue
    
    Str -.->|"term ordinals"| Monotonic
    Bytes -.-> Monotonic
    IpAddr -.-> Monotonic
    Facet -.->|"sorted ordinals"| Monotonic
```

**Sources:** [src/fastfield/mod.rs:39-73]()

The `FastValue` trait is implemented for numeric types that map monotonically to `u64`:

| Type | `to_type()` | Mapping Strategy |
|------|-------------|------------------|
| `u64` | `Type::U64` | Identity (no conversion) |
| `i64` | `Type::I64` | Two's complement offset mapping |
| `f64` | `Type::F64` | IEEE 754 with sign bit manipulation |
| `bool` | `Type::Bool` | 0 or 1 |
| `DateTime` | `Type::Date` | Truncated timestamp as `i64`, then mapped |

For string types, facets, and bytes, the system uses dictionary encoding: values are stored as ordinals (term IDs) that map to the actual values through a separate dictionary structure.

**Sources:** [src/fastfield/mod.rs:46-73]()

## Schema Declaration

Fields must be explicitly marked with the `FAST` flag in the schema to enable fast field storage. This flag can be combined with other flags like `INDEXED` and `STORED`.

```rust
// Examples from tests
schema_builder.add_u64_field("count", FAST);
schema_builder.add_i64_field("score", FAST);
schema_builder.add_text_field("category", TEXT | FAST);
schema_builder.add_json_field("metadata", STORED | FAST);
```

**Sources:** [src/fastfield/mod.rs:103-104](), [src/fastfield/mod.rs:269](), [src/fastfield/mod.rs:450]()

## Data Flow Overview

```mermaid
flowchart LR
    subgraph "Indexing Time"
        Doc["Document"]
        SW["SegmentWriter"]
        FFW["FastFieldsWriter"]
        CW["ColumnarWriter"]
    end
    
    subgraph "Storage"
        FF[".fast file<br/>(compressed columns)"]
    end
    
    subgraph "Query Time"
        SR["SegmentReader"]
        FFR["FastFieldReaders"]
        Col["Column&lt;T&gt;"]
        Access["get_val(doc_id)"]
    end
    
    Doc -->|"field values"| SW
    SW -->|"add_document"| FFW
    FFW -->|"record_numerical<br/>record_str<br/>record_datetime"| CW
    CW -->|"serialize"| FF
    
    FF -->|"open"| SR
    SR -->|"fast_fields()"| FFR
    FFR -->|"u64/i64/str/date"| Col
    Col -->|"O(1) lookup"| Access
```

**Sources:** [src/fastfield/writer.rs:109-118](), [src/fastfield/mod.rs:136-143]()

During indexing:
1. `SegmentWriter` calls `FastFieldsWriter::add_document` for each document
2. `FastFieldsWriter` routes values to `ColumnarWriter` based on field type
3. `ColumnarWriter` accumulates values in memory
4. On serialization, it chooses optimal compression codecs and writes to the `.fast` file

During querying:
1. `SegmentReader` opens the `.fast` file via `FastFieldReaders::open`
2. Users request typed columns by field name (e.g., `u64("field_name")`)
3. The returned `Column<T>` provides efficient random access via `get_val(doc_id)`

## Type Handling

Different field types are handled through specialized paths in the fast field system:

```mermaid
graph TB
    subgraph "Field Types"
        Numeric["Numeric Types<br/>(u64, i64, f64, bool)"]
        DateTime["DateTime<br/>(with precision)"]
        Text["Text/String<br/>(with optional tokenizer)"]
        JSON["JSON Objects<br/>(nested paths)"]
        Facet["Facets<br/>(hierarchical)"]
        Bytes["Bytes"]
        IpAddr["IP Addresses"]
    end
    
    subgraph "Processing"
        NumVal["NumericalValue<br/>(to u64 mapping)"]
        StrDict["String Dictionary<br/>(term ordinals)"]
        JsonPath["JsonPathWriter<br/>(flatten hierarchy)"]
        FacetOrd["Sorted Facet Ordinals"]
    end
    
    Numeric -->|"MonotonicallyMappableToU64"| NumVal
    DateTime -->|"truncate + map"| NumVal
    
    Text -->|"tokenize (optional)"| StrDict
    JSON -->|"recursive flatten"| JsonPath
    JsonPath --> StrDict
    JsonPath --> NumVal
    
    Facet -->|"sort values"| FacetOrd
    
    Bytes --> StrDict
    IpAddr --> NumVal
```

**Sources:** [src/fastfield/writer.rs:120-221](), [src/fastfield/writer.rs:232-347]()

### Numeric Types

Numeric types (`u64`, `i64`, `f64`, `bool`) are stored using `NumericalValue` which provides a uniform interface for the `ColumnarWriter`. Each type implements `MonotonicallyMappableToU64` to convert to/from `u64` representation:

- **u64**: Direct storage (identity mapping)
- **i64**: Maps to `u64` by adding `i64::MIN` offset
- **f64**: IEEE 754 bit pattern with sign bit manipulation for ordering
- **bool**: 0 for false, 1 for true

**Sources:** [src/fastfield/writer.rs:147-167]()

### DateTime with Precision

DateTime fields store timestamps truncated to a specified precision (`DateTimePrecision`). The precision is stored per-field and applied during indexing to reduce storage size:

```rust
// From writer.rs
let date_precision = self.date_precisions[field.field_id() as usize];
let truncated_datetime = val.truncate(date_precision);
self.columnar_writer.record_datetime(doc_id, field_name, truncated_datetime);
```

**Sources:** [src/fastfield/writer.rs:168-173](), [src/fastfield/writer.rs:43-46]()

### Text Fields with Tokenization

Text fields can optionally specify a tokenizer for fast field values. When configured, the text is tokenized and each token is stored separately in the columnar storage:

```rust
// From writer.rs
if let Some(tokenizer) = &mut self.per_field_tokenizer[field.field_id() as usize] {
    let mut token_stream = tokenizer.token_stream(val);
    token_stream.process(&mut |token: &Token| {
        self.columnar_writer.record_str(doc_id, field_name, &token.text);
    })
}
```

This enables case-insensitive or normalized term aggregations.

**Sources:** [src/fastfield/writer.rs:135-145](), [src/fastfield/writer.rs:72-81]()

### JSON Object Flattening

JSON objects are recursively flattened into individual columns with paths encoded using the null separator (`\u{1}`). The `JsonPathWriter` manages the path construction:

```rust
// Field: {"user": {"name": "Alice", "age": 30}}
// Results in columns:
// - "fieldname\u{1}user\u{1}name" -> "Alice"
// - "fieldname\u{1}user\u{1}age" -> 30
```

Optionally, the `expand_dots` flag controls whether dots in JSON keys are treated as path separators.

**Sources:** [src/fastfield/writer.rs:199-217](), [src/fastfield/writer.rs:232-251]()

### Facet Sorting

Facet fields have a special requirement: values within a single document must be sorted. This is enforced by passing `sort_values_within_row = true` to the `ColumnarWriter`:

```rust
let sort_values_within_row = value_type == Type::Facet;
columnar_writer.record_column_type(
    field_entry.name(),
    column_type,
    sort_values_within_row,
);
```

This ensures that facet hierarchies are maintained correctly.

**Sources:** [src/fastfield/writer.rs:83-90]()

## Use Cases

Fast fields are essential for several search engine operations:

| Operation | Why Fast Fields? | Access Pattern |
|-----------|------------------|----------------|
| **Scoring** | BM25 requires field lengths (field norms) | Sequential scan through matched docs |
| **Sorting** | Sort results by field value | Random access to sort key for each result |
| **Aggregations** | Group by field values, compute statistics | Random access for all matched docs |
| **Faceting** | Count unique values per facet | Random access + dictionary lookups |
| **Filtering** | Range queries on numeric fields | Bitmap generation via value comparison |
| **Grouping** | Collapse results by field value | Random access to group key |

Fast fields are **not** suitable for:
- Full-text search (use inverted index instead)
- Retrieving full document content (use document store instead)
- Fields with very high cardinality that don't need aggregation

**Sources:** [src/fastfield/mod.rs:10-11]()

## Multi-valued Fields

Fast fields naturally support multi-valued fields. When a document has multiple values for a field, they're all stored in the column. The `Column<T>` accessor provides `values_for_doc(doc_id)` which returns an iterator over all values for that document:

```rust
// From test in mod.rs
let dates_fast_field = fast_fields.column_opt::<DateTime>("multi_date").unwrap().unwrap();
let dates: Vec<DateTime> = dates_fast_field.values_for_doc(0u32).collect();
assert_eq!(dates.len(), 2);
```

For single-valued fields where a default is acceptable, `first_or_default_col(default_value)` returns a `Column` that provides exactly one value per document.

**Sources:** [src/fastfield/mod.rs:686-749]()

## Compression and Codecs

The columnar crate automatically selects the best compression codec based on the data distribution. Common codecs include:

- **Bitpacking**: For values with limited range
- **Linear interpolation**: For monotonically increasing sequences
- **GCD (Greatest Common Divisor)**: For values with common factors
- **Constant**: For uniform values

The codec selection happens transparently during serialization, optimizing for both size and access speed.

**Sources:** [src/fastfield/mod.rs:17-18](), [src/fastfield/mod.rs:865-905]()

## Memory Usage

The `FastFieldsWriter` accumulates all values in memory during indexing. When the memory threshold is reached (controlled by `IndexWriter`), the segment is finalized and fast fields are serialized to disk:

```rust
pub fn mem_usage(&self) -> usize {
    self.columnar_writer.mem_usage()
}
```

**Sources:** [src/fastfield/writer.rs:103-106]()

## Integration with Segments

Each segment has its own `.fast` file containing all fast field data for documents in that segment. During merging, fast fields from multiple segments are combined:

- **Without deletions**: Columns are simply stacked
- **With deletions**: Document IDs are remapped and values are shuffled to skip deleted documents

The merge process is handled by the segment merging system, ensuring that document ID ordering is preserved.

**Sources:** From high-level architecture diagrams

## Example: Complete Fast Field Lifecycle

```mermaid
sequenceDiagram
    participant Doc as Document
    participant IW as IndexWriter
    participant SW as SegmentWriter
    participant FFW as FastFieldsWriter
    participant CW as ColumnarWriter
    participant File as .fast file
    participant SR as SegmentReader
    participant FFR as FastFieldReaders
    participant Col as Column<u64>
    
    Doc->>IW: add_document(doc)
    IW->>SW: route to worker thread
    SW->>FFW: add_document(doc)
    FFW->>CW: record_numerical(doc_id, field, value)
    Note over CW: Values accumulate in memory
    
    IW->>SW: finalize (memory threshold)
    SW->>FFW: serialize()
    FFW->>CW: serialize(num_docs, writer)
    CW->>File: write compressed columns
    
    Note over File: Segment becomes searchable
    
    SR->>File: open segment
    File->>FFR: load .fast file
    FFR->>Col: get column("field_name")
    Col-->>SR: Column<u64> accessor
    
    Note over Col: O(1) random access
    Col->>Col: get_val(doc_id) -> value
```

**Sources:** [src/fastfield/writer.rs:109-118](), [src/fastfield/writer.rs:225-229](), [src/fastfield/mod.rs:115-145]()

## Field Name Resolution

Fast field readers support flexible field name resolution for JSON fields:

- **Exact match**: Direct field name lookup
- **JSON path**: Use `\u{1}` separator for nested paths (e.g., `"json.user.name"`)
- **Escaped dots**: Use `\` to escape dots in field names (e.g., `"field\.with\.dot"`)
- **Expand dots**: When enabled, dots are automatically converted to path separators

This flexibility allows querying nested JSON structures while supporting field names that contain literal dots.

**Sources:** [src/fastfield/mod.rs:1088-1162](), [src/fastfield/mod.rs:1186-1205]()

## Related Components

- For writing fast fields during indexing, see [Fast Field Writing](#7.1)
- For reading fast fields during queries, see [Fast Field Reading](#7.2)
- For storage details and the Directory abstraction, see [Directory Abstraction](#8.1)
- For how fast fields are used in aggregations, see [Aggregation System](#6.3)
- For the Schema system that declares fast fields, see [Schema and Data Model](#4)

---

# Page: Fast Field Writing

# Fast Field Writing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/fastfield/mod.rs](src/fastfield/mod.rs)
- [src/fastfield/writer.rs](src/fastfield/writer.rs)

</details>



Fast field writing is the process of converting document field values into columnar storage format during indexing. This document covers how `FastFieldsWriter` processes documents and writes them to the `.fast` file format. For information about reading fast fields back during search, see [Fast Field Reading](#7.2). For an overview of fast fields and their role in tantivy, see [Fast Fields (Columnar Storage)](#7).

## Overview

Fast fields provide column-oriented storage for document fields, enabling efficient random access by document ID. During indexing, `FastFieldsWriter` receives document field values from `SegmentWriter`, processes them according to their types, and accumulates them in memory using `ColumnarWriter`. When the segment is finalized, the accumulated data is serialized to disk as a single `.fast` file containing all fast field columns for that segment.

**Sources:** [src/fastfield/writer.rs:16-26](), [src/fastfield/mod.rs:1-21]()

## FastFieldsWriter Structure

The `FastFieldsWriter` manages the writing of all fast field columns for a segment:

```mermaid
graph TB
    subgraph "FastFieldsWriter Components"
        FFW["FastFieldsWriter"]
        CW["columnar_writer: ColumnarWriter"]
        FFN["fast_field_names: Vec&lt;Option&lt;String&gt;&gt;"]
        PFT["per_field_tokenizer: Vec&lt;Option&lt;TextAnalyzer&gt;&gt;"]
        DP["date_precisions: Vec&lt;DateTimePrecision&gt;"]
        ED["expand_dots: Vec&lt;bool&gt;"]
        JPB["json_path_buffer: JsonPathWriter"]
    end
    
    FFW --> CW
    FFW --> FFN
    FFW --> PFT
    FFW --> DP
    FFW --> ED
    FFW --> JPB
    
    CW -.writes to.-> DotFastFile[".fast file"]
    
    Schema["Schema<br/>field definitions"] --> FFW
    TokenMgr["TokenizerManager"] --> FFW
    
    SegWriter["SegmentWriter"] --> FFW
    FFW --> Serialize["serialize()"]
    Serialize --> DotFastFile
```
**FastFieldsWriter Component Diagram**

The writer maintains parallel vectors indexed by field ID to store per-field configuration:

| Component | Type | Purpose |
|-----------|------|---------|
| `columnar_writer` | `ColumnarWriter` | Accumulates all column data in memory before serialization |
| `fast_field_names` | `Vec<Option<String>>` | Maps field IDs to field names; `None` if field is not fast |
| `per_field_tokenizer` | `Vec<Option<TextAnalyzer>>` | Text analyzers for fields with fast field tokenization |
| `date_precisions` | `Vec<DateTimePrecision>` | Precision settings for date fields (seconds, microseconds, etc.) |
| `expand_dots` | `Vec<bool>` | Whether to expand dots in JSON field names |
| `json_path_buffer` | `JsonPathWriter` | Reusable buffer for building JSON path strings |
| `num_docs` | `DocId` | Counter tracking number of documents added |

**Sources:** [src/fastfield/writer.rs:16-26](), [src/fastfield/writer.rs:28-101]()

## Initialization and Schema Integration

`FastFieldsWriter` is initialized from the schema during `SegmentWriter` creation:

```mermaid
flowchart TD
    Schema["Schema"] --> FromSchema["FastFieldsWriter::<br/>from_schema_and_tokenizer_manager()"]
    TokenMgr["TokenizerManager"] --> FromSchema
    
    FromSchema --> InitCW["Initialize ColumnarWriter"]
    FromSchema --> ScanFields["Scan schema fields"]
    
    ScanFields --> CheckFast{"field.is_fast()?"}
    CheckFast -->|No| Skip["Skip field"]
    CheckFast -->|Yes| RecordName["Record field name<br/>in fast_field_names"]
    
    RecordName --> CheckType{"Field Type?"}
    
    CheckType -->|Date| StorePrecision["Store DateTimePrecision<br/>in date_precisions"]
    CheckType -->|Json| ConfigJson["Configure expand_dots<br/>and tokenizer"]
    CheckType -->|Str| ConfigStr["Configure tokenizer<br/>if specified"]
    CheckType -->|Other| RecordCol["Record column type<br/>in ColumnarWriter"]
    
    StorePrecision --> RecordCol
    ConfigJson --> RecordCol
    ConfigStr --> RecordCol
    
    RecordCol --> NextField["Process next field"]
    Skip --> NextField
    NextField -.loop.-> ScanFields
    
    ScanFields --> Return["Return FastFieldsWriter"]
```
**FastFieldsWriter Initialization Flow**

The initialization process:
1. Creates a `ColumnarWriter` instance for accumulating column data
2. Iterates through schema fields and identifies those marked as `FAST`
3. Extracts field-specific configuration (date precision, JSON expand_dots, tokenizer names)
4. Resolves tokenizer names to `TextAnalyzer` instances from `TokenizerManager`
5. Registers column types with `ColumnarWriter` using `record_column_type()`
6. For facet fields, sets `sort_values_within_row` to ensure facets are sorted

**Sources:** [src/fastfield/writer.rs:36-101]()

## Document Processing Pipeline

Documents flow through `add_document()` which dispatches field values based on their types:

```mermaid
flowchart TD
    Doc["Document"] --> AddDoc["add_document()"]
    AddDoc --> IterFields["Iterate fields<br/>and values"]
    
    IterFields --> AddDocVal["add_doc_value(doc_id, field, value)"]
    
    AddDocVal --> LookupName["Lookup field name<br/>in fast_field_names"]
    LookupName --> CheckExists{"Field has<br/>fast field?"}
    CheckExists -->|No| Return1["Return Ok"]
    CheckExists -->|Yes| MatchType["Match value type"]
    
    MatchType --> Leaf{"Leaf?"}
    MatchType --> Array{"Array?"}
    MatchType --> Object{"Object?"}
    
    Leaf --> ProcessLeaf["Process leaf value<br/>(see Type Handling)"]
    Array --> RecurseArray["Recursively call<br/>add_doc_value() for each element"]
    Object --> ProcessJson["Process JSON object<br/>(see JSON Processing)"]
    
    ProcessLeaf --> IncrDocId["Increment num_docs"]
    RecurseArray --> IncrDocId
    ProcessJson --> IncrDocId
    IncrDocId --> Return2["Return Ok"]
```
**Document Processing Flow Through add_document()**

The `add_document()` method:
1. Receives a document reference implementing the `Document` trait
2. Iterates through all field-value pairs via `doc.iter_fields_and_values()`
3. For each field, checks if it has fast field support via `fast_field_names`
4. Routes values to appropriate handling based on type (leaf, array, object)
5. Increments the document counter after processing all fields

**Sources:** [src/fastfield/writer.rs:108-118](), [src/fastfield/writer.rs:120-221]()

## Field Type Handling

Leaf values are processed differently based on their type, with all values ultimately recorded to `ColumnarWriter`:

```mermaid
flowchart LR
    LeafVal["ReferenceValueLeaf"] --> CheckType{"Type?"}
    
    CheckType -->|Str| CheckTok{"Has<br/>tokenizer?"}
    CheckTok -->|Yes| Tokenize["Create token_stream<br/>process tokens"]
    CheckTok -->|No| RecordStr["record_str()"]
    Tokenize --> RecordStr
    
    CheckType -->|U64/I64/F64| RecordNum["record_numerical()<br/>as NumericalValue"]
    
    CheckType -->|Date| TruncDate["Truncate to precision<br/>from date_precisions"]
    TruncDate --> RecordDT["record_datetime()"]
    
    CheckType -->|Facet| RecordFacetStr["record_str()"]
    
    CheckType -->|Bytes| RecordBytes["record_bytes()"]
    
    CheckType -->|IpAddr| RecordIP["record_ip_addr()"]
    
    CheckType -->|Bool| RecordBool["record_bool()"]
    
    CheckType -->|PreTokStr| IterTokens["Iterate tokens"]
    IterTokens --> RecordTokStr["record_str() for each"]
    
    CheckType -->|Null| Skip["Skip (no-op)"]
    
    RecordStr --> CW["ColumnarWriter"]
    RecordNum --> CW
    RecordDT --> CW
    RecordFacetStr --> CW
    RecordBytes --> CW
    RecordIP --> CW
    RecordBool --> CW
    RecordTokStr --> CW
```
**Leaf Value Type Handling**

### String and Text Fields

String values support optional tokenization via `TextAnalyzer`:
- If `per_field_tokenizer` contains an analyzer for the field, the text is tokenized
- Each token from the token stream is recorded separately via `record_str()`
- Without tokenization, the original string is recorded as-is

**Sources:** [src/fastfield/writer.rs:134-146]()

### Numeric Fields

Numeric types (u64, i64, f64) are converted to `NumericalValue` and recorded via `record_numerical()`:
- `NumericalValue` is an enum from the `columnar` crate supporting all numeric types
- The columnar writer automatically selects optimal encoding (bitpacking, GCD compression, etc.)

**Sources:** [src/fastfield/writer.rs:147-167]()

### Date Fields

Date values are truncated to the field's configured precision before recording:
- Precision is retrieved from `date_precisions` vector indexed by field ID
- `DateTime::truncate()` rounds down to the nearest precision unit
- The truncated datetime is recorded via `record_datetime()`

**Sources:** [src/fastfield/writer.rs:168-173]()

### Other Leaf Types

- **Facets**: Recorded as strings via `record_str()` with sorting enabled
- **Bytes**: Recorded via `record_bytes()`
- **IP Addresses**: Recorded via `record_ip_addr()`
- **Booleans**: Recorded via `record_bool()`
- **Pre-tokenized Strings**: Each token's text is recorded separately

**Sources:** [src/fastfield/writer.rs:174-191]()

## JSON Object Processing

JSON objects require special handling to flatten nested structures into columnar paths:

```mermaid
flowchart TD
    JsonObj["JSON Object Value"] --> PrepPath["Prepare json_path_buffer"]
    PrepPath --> SetExpandFalse["Set expand_dots = false"]
    SetExpandFalse --> PushField["Push field name"]
    PushField --> SetExpandDots["Set expand_dots from config"]
    
    SetExpandDots --> RecordJsonObj["record_json_obj_to_columnar_writer()"]
    
    RecordJsonObj --> IterKV["Iterate key-value pairs"]
    IterKV --> PushKey["json_path_buffer.push(key)"]
    PushKey --> RecordJsonVal["record_json_value_to_columnar_writer()"]
    
    RecordJsonVal --> CheckDepth{"Remaining<br/>depth > 0?"}
    CheckDepth -->|No| Return["Return (truncate)"]
    CheckDepth -->|Yes| DecrDepth["Decrement depth"]
    
    DecrDepth --> MatchVal{"Value Type?"}
    
    MatchVal -->|Leaf| ProcessLeaf2["Process as leaf<br/>(with tokenizer if configured)"]
    MatchVal -->|Array| RecurseArr["Recursively process<br/>each array element"]
    MatchVal -->|Object| RecurseObj["Recursively process<br/>nested object"]
    
    ProcessLeaf2 --> RecordPath["record_*() with<br/>json_path_buffer.as_str()"]
    RecurseArr --> RecordPath
    RecurseObj --> IterKV
    
    RecordPath --> PopKey["json_path_buffer.pop()"]
    PopKey --> NextPair["Process next key-value"]
    NextPair -.loop.-> IterKV
```
**JSON Object Traversal and Path Building**

### Path Construction

The `JsonPathWriter` builds hierarchical paths using the ASCII `\x01` separator:
- For JSON `{"user": {"name": "Alice"}}`, the path becomes `"fieldname\x01user\x01name"`
- The expand_dots feature controls whether dots in keys are expanded:
  - With `expand_dots=false`: `"field.key"` stays as `"fieldname\x01field.key"`
  - With `expand_dots=true`: `"field.key"` becomes `"fieldname\x01field\x01key"`

**Sources:** [src/fastfield/writer.rs:199-217]()

### Depth Limiting

JSON recursion is limited to prevent stack overflow:
- `JSON_DEPTH_LIMIT` is set to 20 levels
- When the limit is reached, deeper values are silently truncated
- Each level of nesting (objects and arrays) decrements the counter

**Sources:** [src/fastfield/writer.rs:12-14](), [src/fastfield/writer.rs:262-265]()

### JSON Tokenization

JSON string values can be tokenized if the parent field has a fast field tokenizer configured:
- The tokenizer is passed through the recursion via the `tokenizer` parameter
- When a string leaf is encountered, it's tokenized if a tokenizer is present
- Each token is recorded as a separate value at the same columnar path

**Sources:** [src/fastfield/writer.rs:270-278]()

## FastValue Trait and Type Mapping

The `FastValue` trait defines types that can be stored as fast fields:

```mermaid
classDiagram
    class MonotonicallyMappableToU64 {
        <<trait>>
        +to_u64() u64
        +from_u64(u64) Self
    }
    
    class FastValue {
        <<trait>>
        +to_type() Type
    }
    
    FastValue --|> MonotonicallyMappableToU64
    
    u64 ..|> FastValue
    i64 ..|> FastValue
    f64 ..|> FastValue
    bool ..|> FastValue
    DateTime ..|> FastValue
    
    class u64 {
        +to_type() Type::U64
    }
    class i64 {
        +to_type() Type::I64
    }
    class f64 {
        +to_type() Type::F64
    }
    class bool {
        +to_type() Type::Bool
    }
    class DateTime {
        +to_type() Type::Date
    }
```
**FastValue Type Hierarchy**

The trait hierarchy enables:
1. **Type Safety**: `FastValue` associates schema types with Rust types
2. **Monotonic Mapping**: All fast values convert to/from u64 for storage efficiency
3. **Codec Selection**: The columnar writer uses the u64 representation to choose optimal codecs

Example mappings:
- **i64**: Mapped via zigzag encoding: `i64::MIN → 0u64`, `0i64 → 0x8000000000000000u64`
- **f64**: Mapped via bit reinterpretation with sign-bit manipulation for proper ordering
- **DateTime**: Stored as i64 timestamp then mapped to u64

**Sources:** [src/fastfield/mod.rs:39-73]()

## Serialization

Once all documents are processed, `serialize()` writes the accumulated data:

```mermaid
sequenceDiagram
    participant SW as SegmentWriter
    participant FFW as FastFieldsWriter
    participant CW as ColumnarWriter
    participant File as .fast file

    SW->>FFW: serialize(&mut write)
    FFW->>FFW: Read num_docs
    FFW->>CW: columnar_writer.serialize(num_docs, wrt)
    
    Note over CW: Select optimal codecs<br/>for each column
    
    CW->>File: Write file header
    CW->>File: Write column metadata
    CW->>File: Write column data<br/>(compressed/encoded)
    CW->>File: Write footer
    
    File-->>FFW: Ok(())
    FFW-->>SW: Ok(())
```
**Serialization Sequence**

The serialization process:
1. `FastFieldsWriter::serialize()` is called by `SegmentWriter` during segment finalization
2. The method takes ownership of self (consuming the writer)
3. Passes `num_docs` and the output writer to `ColumnarWriter::serialize()`
4. `ColumnarWriter` analyzes each column to select optimal encoding:
   - Constant values: Single value stored
   - Small ranges: Bitpacked representation
   - Values with GCD: GCD compression
   - Sparse columns: Null bitmap + compressed values
   - Dictionary encoding: For string columns
5. Writes all columns to a single `.fast` file with metadata

**Sources:** [src/fastfield/writer.rs:223-230]()

## Memory Management

`FastFieldsWriter` provides memory usage tracking via `mem_usage()`:

```rust
pub fn mem_usage(&self) -> usize {
    self.columnar_writer.mem_usage()
}
```

This delegates to `ColumnarWriter`, which tracks:
- In-memory column data buffers
- String dictionaries for text columns
- Temporary encoding buffers

The memory usage is monitored by `SegmentWriter` to determine when to finalize segments based on `IndexWriter`'s memory budget.

**Sources:** [src/fastfield/writer.rs:103-106]()

## Integration with Segment Writing

The following diagram shows how `FastFieldsWriter` fits into the overall segment writing process:

```mermaid
flowchart TB
    IW["IndexWriter"] --> SW["SegmentWriter::new()"]
    SW --> CreateFFW["Create FastFieldsWriter<br/>from_schema_and_tokenizer_manager()"]
    
    CreateFFW --> Ready["FastFieldsWriter ready"]
    
    Doc["Document"] --> SWAddDoc["SegmentWriter::add_document()"]
    SWAddDoc --> FFWAddDoc["FastFieldsWriter::add_document()"]
    FFWAddDoc --> MemCheck["Check mem_usage()"]
    
    MemCheck --> Accumulate["Continue accumulating<br/>in ColumnarWriter"]
    
    Threshold["Memory threshold<br/>or commit"] --> SWFinalize["SegmentWriter::finalize()"]
    
    SWFinalize --> FFWSerialize["FastFieldsWriter::serialize()"]
    FFWSerialize --> WriteFast["Write .fast file<br/>via Directory"]
    
    SWFinalize --> InvIdx["Serialize inverted index<br/>.idx, .pos, .term"]
    SWFinalize --> Store["Serialize document store<br/>.store"]
    
    WriteFast --> Segment["Complete Segment"]
    InvIdx --> Segment
    Store --> Segment
```
**FastFieldsWriter Integration in Segment Writing**

The writer is created once per segment and accumulates data until segment finalization, at which point all fast field data is written atomically to the `.fast` file.

**Sources:** [src/fastfield/writer.rs:16-230]()

---

# Page: Fast Field Reading

# Fast Field Reading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/fastfield/mod.rs](src/fastfield/mod.rs)
- [src/fastfield/writer.rs](src/fastfield/writer.rs)

</details>



This document explains how fast field data is read and accessed during query execution. Fast field reading is implemented by the `FastFieldReaders` class, which provides typed access to columnar data stored in the `.fast` segment file. For information about writing fast fields during indexing, see [Fast Field Writing](#7.1). For details on storage formats and codecs, see [Storage Architecture](#8).

**Sources:** [src/fastfield/readers.rs:1-380]()

## Overview

`FastFieldReaders` is the primary interface for accessing fast field data from a segment. It wraps a `ColumnarReader` from the `columnar` crate and provides schema-aware field resolution and typed accessors. Fast field reading is optimized for rapid random access to field values by document ID, with performance comparable to array lookups for most operations.

### Architecture

```mermaid
graph TB
    Searcher["Searcher"]
    SegmentReader["SegmentReader"]
    FFReaders["FastFieldReaders"]
    ColumnarReader["ColumnarReader<br/>(columnar crate)"]
    Schema["Schema"]
    FileSlice["FileSlice<br/>(.fast file)"]
    
    Searcher --> SegmentReader
    SegmentReader --> FFReaders
    FFReaders --> ColumnarReader
    FFReaders --> Schema
    ColumnarReader --> FileSlice
    
    subgraph "Typed Accessors"
        ColU64["Column&lt;u64&gt;"]
        ColI64["Column&lt;i64&gt;"]
        ColF64["Column&lt;f64&gt;"]
        ColDate["Column&lt;DateTime&gt;"]
        ColBool["Column&lt;bool&gt;"]
        ColIP["Column&lt;Ipv6Addr&gt;"]
        StrCol["StrColumn"]
        BytesCol["BytesColumn"]
    end
    
    FFReaders --> ColU64
    FFReaders --> ColI64
    FFReaders --> ColF64
    FFReaders --> ColDate
    FFReaders --> ColBool
    FFReaders --> ColIP
    FFReaders --> StrCol
    FFReaders --> BytesCol
    
    subgraph "Dynamic Access"
        DynColHandle["DynamicColumnHandle"]
        DynCol["DynamicColumn"]
        ColType["ColumnType enum"]
    end
    
    FFReaders --> DynColHandle
    DynColHandle --> DynCol
    DynCol --> ColType
```

**Sources:** [src/fastfield/readers.rs:17-31](), [src/fastfield/mod.rs:1-21]()

### Key Components

| Component | Type | Purpose |
|-----------|------|---------|
| `columnar` | `Arc<ColumnarReader>` | Underlying columnar storage reader from the `columnar` crate |
| `schema` | `Schema` | Schema used for field name resolution and type validation |

The `FastFieldReaders` struct maintains a reference to both the low-level `ColumnarReader` and the `Schema`. The `ColumnarReader` provides access to the raw columnar data using various codecs optimized for different value distributions, while the `Schema` enables field name resolution, JSON path handling, and type validation.

**Sources:** [src/fastfield/readers.rs:22-25]()

## Field Name Resolution

Field name resolution is a critical feature that transforms user-supplied field names into internal column names used in the columnar storage. This process is particularly complex for JSON fields with nested paths.

### Resolution Process

```mermaid
flowchart TD
    UserField["User-supplied field name<br/>e.g., 'attributes.color'"]
    
    FindField["Schema::find_field_with_default<br/>Split by non-escaped dots<br/>Find longest matching field"]
    
    FoundField{Field found?}
    
    DefaultField["Try default_field_opt<br/>(e.g., '_dynamic')"]
    
    HasDefault{Has default<br/>field?}
    
    NoColumn["Return None"]
    
    ValidateFast["Validate field<br/>is configured as fast"]
    
    IsFast{Is fast field?}
    
    Error["Return error:<br/>'not configured as fast field'"]
    
    EncodeColumn["Encode column name<br/>based on field type"]
    
    subgraph "Encoding Logic"
        IsJSON{Is JSON field<br/>with path?}
        ExpandDots{expand_dots<br/>enabled?}
        
        EncodePath["encode_column_name<br/>field_name + path + expand_dots"]
        SimpleName["Use field name as-is"]
    end
    
    ResolvedColumn["Resolved column name<br/>e.g., 'attributes\u{1}color'"]
    
    UserField --> FindField
    FindField --> FoundField
    FoundField -->|No| DefaultField
    DefaultField --> HasDefault
    HasDefault -->|No| NoColumn
    HasDefault -->|Yes| ValidateFast
    FoundField -->|Yes| ValidateFast
    ValidateFast --> IsFast
    IsFast -->|No| Error
    IsFast -->|Yes| EncodeColumn
    
    EncodeColumn --> IsJSON
    IsJSON -->|Yes| ExpandDots
    ExpandDots -->|Yes/No| EncodePath
    IsJSON -->|No| SimpleName
    
    EncodePath --> ResolvedColumn
    SimpleName --> ResolvedColumn
```

**Sources:** [src/fastfield/readers.rs:33-107]()

### JSON Path Handling

For JSON fields, the resolution process handles:

1. **Dot Separation**: User paths like `"attributes.color"` are split by non-escaped dots
2. **Expand Dots Option**: If `expand_dots_enabled` is configured, escaped dots are also expanded into path separators
3. **Path Encoding**: The path components are joined with the `\u{1}` separator character

For example:
- Input: `"json_field.attr.color"` where `json_field` is a JSON fast field
- Schema lookup: Finds field `json_field` with remaining path `"attr.color"`
- Encoded output: `"json_field\u{1}attr\u{1}color"`

**Sources:** [src/fastfield/readers.rs:58-107]()

### Dynamic Field Fallback

When the `quickwit` feature is enabled, `FastFieldReaders` supports a special `"_dynamic"` field as a fallback. If a user-supplied field name doesn't match any schema field, it's treated as a path under the dynamic field.

**Sources:** [src/fastfield/readers.rs:33-40]()

## Typed Column Accessors

`FastFieldReaders` provides strongly-typed accessor methods for retrieving columns. These methods ensure type safety and provide ergonomic APIs for common use cases.

### Accessor Method Hierarchy

```mermaid
graph TB
    subgraph "Public API"
        U64["u64(field_name)"]
        I64["i64(field_name)"]
        F64["f64(field_name)"]
        Date["date(field_name)"]
        IPAddr["ip_addr(field_name)"]
        Bool["bool(field_name)"]
        Str["str(field_name)"]
        Bytes["bytes(field_name)"]
        
        FirstOrDefault["column_first_or_default(field)"]
    end
    
    subgraph "Internal Generic Methods"
        ColumnOpt["column_opt&lt;T&gt;(field_name)<br/>Returns Option&lt;Column&lt;T&gt;&gt;"]
        Column["column&lt;T&gt;(field_name)<br/>Returns Column&lt;T&gt;"]
        DynColHandle["dynamic_column_handle(field_name, type)"]
    end
    
    U64 --> Column
    I64 --> Column
    F64 --> Column
    Date --> Column
    IPAddr --> Column
    Bool --> Column
    
    Column --> ColumnOpt
    ColumnOpt --> DynColHandle
    
    Str --> DynColHandle
    Bytes --> DynColHandle
    
    FirstOrDefault --> Column
    
    subgraph "Resolution and Opening"
        Resolve["resolve_field(field_name)<br/>Returns resolved column name"]
        ReadCols["columnar.read_columns(resolved_name)<br/>Returns Vec&lt;DynamicColumnHandle&gt;"]
        Filter["Filter by ColumnType"]
        Open["dynamic_column_handle.open()<br/>Returns DynamicColumn"]
        Convert["DynamicColumn::into()<br/>Convert to Option&lt;Column&lt;T&gt;&gt;"]
    end
    
    DynColHandle --> Resolve
    Resolve --> ReadCols
    ReadCols --> Filter
    Filter --> Open
    Open --> Convert
```

**Sources:** [src/fastfield/readers.rs:109-380]()

### Typed Accessor Methods

| Method | Return Type | Use Case |
|--------|-------------|----------|
| `u64(field_name)` | `Result<Column<u64>>` | Unsigned 64-bit integers |
| `i64(field_name)` | `Result<Column<i64>>` | Signed 64-bit integers |
| `f64(field_name)` | `Result<Column<f64>>` | Floating-point numbers |
| `date(field_name)` | `Result<Column<DateTime>>` | Date/time values |
| `ip_addr(field_name)` | `Result<Column<Ipv6Addr>>` | IP addresses |
| `bool(field_name)` | `Result<Column<bool>>` | Boolean values |
| `str(field_name)` | `Result<Option<StrColumn>>` | String values with dictionary |
| `bytes(field_name)` | `Result<Option<BytesColumn>>` | Byte arrays |

**Sources:** [src/fastfield/readers.rs:176-214]()

### Generic Column Access

The internal `column_opt<T>` and `column<T>` methods provide generic type-parameterized access:

```
column_opt<T>(field_name) -> Result<Option<Column<T>>>
    where T: HasAssociatedColumnType,
          DynamicColumn: Into<Option<Column<T>>>
```

These methods:
1. Resolve the field name to a column name
2. Read the column handle from the `ColumnarReader`
3. Filter by the expected `ColumnType`
4. Open the column to get a `DynamicColumn`
5. Attempt to convert to the typed `Column<T>`

**Sources:** [src/fastfield/readers.rs:114-126](), [src/fastfield/readers.rs:160-171]()

## DynamicColumn System

The `DynamicColumn` system provides runtime type checking and flexible column access. This is essential for JSON fields where the actual type may vary across documents.

### DynamicColumnHandle Flow

```mermaid
flowchart LR
    FFReaders["FastFieldReaders"]
    
    ReadCols["columnar.read_columns(name)<br/>Returns Vec&lt;DynamicColumnHandle&gt;"]
    
    DynColHandle["DynamicColumnHandle<br/>Unopened column reference<br/>+ ColumnType metadata"]
    
    Open["dynamic_column_handle.open()<br/>Actually reads column data"]
    
    DynCol["DynamicColumn<br/>Runtime-typed column"]
    
    TryConvert{"Convert to<br/>specific type?"}
    
    ColU64["Column&lt;u64&gt;"]
    ColStr["StrColumn"]
    ColBytes["BytesColumn"]
    None["None"]
    
    FFReaders --> ReadCols
    ReadCols --> DynColHandle
    DynColHandle --> Open
    Open --> DynCol
    
    DynCol --> TryConvert
    TryConvert -->|"ColumnType::U64"| ColU64
    TryConvert -->|"ColumnType::Str"| ColStr
    TryConvert -->|"ColumnType::Bytes"| ColBytes
    TryConvert -->|"Type mismatch"| None
```

**Sources:** [src/fastfield/readers.rs:216-231]()

### Multiple Columns per Field

In JSON fields, a single logical field can have multiple columns with different types. For example, `"json.foo"` might have:
- A `Column<i64>` for numeric values
- A `Column<bool>` for boolean values  
- A `StrColumn` for string values

The `dynamic_column_handles` method returns all columns associated with a field name, while `dynamic_column_handle` returns only the first matching column of a specific type.

**Sources:** [src/fastfield/readers.rs:233-247]()

### Subpath Column Handles

For JSON fields, `dynamic_subpath_column_handles` retrieves all columns that are nested under a given path prefix:

```
json_field -> [] (no direct columns)
json_field.foo -> [Column<i64>, Column<bool>, StrColumn]
json_field.bar -> [Column<u64>]

dynamic_subpath_column_handles("json_field") returns all 4 columns
```

**Sources:** [src/fastfield/readers.rs:249-263]()

## Lenient U64 Reading

Many tantivy types are stored internally as `u64` values using the `FastValue` trait's monotonic mapping. Lenient reading allows accessing these values as raw `u64` regardless of their original type.

### Type Mapping to U64

| Original Type | U64 Representation | ColumnType |
|---------------|-------------------|------------|
| `u64` | Direct value | `U64` |
| `i64` | Sign-bit flip mapping | `I64` |
| `f64` | IEEE754 bit pattern adjusted | `F64` |
| `DateTime` | Unix timestamp | `DateTime` |
| `bool` | 0 or 1 | `Bool` |
| String | Term ordinal (dictionary ID) | `Str` |
| Bytes | Term ordinal (dictionary ID) | `Bytes` |

**Sources:** [src/fastfield/readers.rs:295-319]()

### Lenient Reading Methods

```mermaid
graph TB
    U64Lenient["u64_lenient(field_name)<br/>No type filter"]
    
    U64LenientForType["u64_lenient_for_type(whitelist, field_name)<br/>Type whitelist filter"]
    
    U64LenientForTypeAll["u64_lenient_for_type_all(whitelist, field_name)<br/>All matching columns"]
    
    Resolve["resolve_field(field_name)"]
    
    ReadCols["columnar.read_columns(resolved_name)"]
    
    ForEach["For each DynamicColumnHandle"]
    
    CheckWhitelist{Type in<br/>whitelist?}
    
    OpenLenient["column_handle.open_u64_lenient()<br/>Returns Option&lt;Column&lt;u64&gt;&gt;"]
    
    HasU64{Has u64<br/>representation?}
    
    Return["Return (Column&lt;u64&gt;, ColumnType)"]
    
    U64Lenient --> U64LenientForType
    U64LenientForType --> Resolve
    U64LenientForTypeAll --> Resolve
    
    Resolve --> ReadCols
    ReadCols --> ForEach
    ForEach --> CheckWhitelist
    CheckWhitelist -->|Yes or None| OpenLenient
    CheckWhitelist -->|No| ForEach
    OpenLenient --> HasU64
    HasU64 -->|Yes| Return
    HasU64 -->|No| ForEach
```

**Sources:** [src/fastfield/readers.rs:299-359]()

### Use Cases for Lenient Reading

Lenient U64 reading is primarily used in:

1. **Aggregations**: When bucketing values, the exact type may not matter as long as values can be compared as `u64`
2. **Sorting**: For cross-type sorting where values need a common representation
3. **Range Queries**: When evaluating numeric ranges that could span multiple numeric types

The `u64_lenient_for_type_all` method is particularly important for JSON fields, where a single logical field may contain both numeric values (stored as `I64`/`U64`/`F64`) and string values (stored as term ordinals).

**Sources:** [src/fastfield/readers.rs:320-347]()

## Space Usage Reporting

`FastFieldReaders` can report the storage space used by each column:

```mermaid
graph LR
    SpaceUsage["space_usage()"]
    IterCols["columnar.iter_columns()"]
    ForEach["For each column"]
    HandleUsage["column_handle.space_usage()"]
    FieldUsage["Create FieldUsage<br/>with column space"]
    PerField["PerFieldSpaceUsage"]
    
    SpaceUsage --> IterCols
    IterCols --> ForEach
    ForEach --> HandleUsage
    HandleUsage --> FieldUsage
    FieldUsage --> PerField
```

The `space_usage` method iterates through all columns in the segment and reports the byte count for each field, enabling storage analysis and optimization.

**Sources:** [src/fastfield/readers.rs:42-52]()

## Accessor Method Summary

| Access Pattern | Method | Returns | Notes |
|----------------|--------|---------|-------|
| Single typed column | `column_opt<T>()` | `Option<Column<T>>` | Returns None if missing/wrong type |
| Single typed column (strict) | `column<T>()` | `Column<T>` | Returns error if missing/wrong type |
| First value with default | `column_first_or_default<T>()` | `Arc<dyn ColumnValues<T>>` | Handles multi-valued fields |
| Dynamic column by type | `dynamic_column_handle()` | `Option<DynamicColumnHandle>` | Runtime type checking |
| All dynamic columns | `dynamic_column_handles()` | `Vec<DynamicColumnHandle>` | For multi-typed JSON fields |
| Subpath columns | `dynamic_subpath_column_handles()` | `Vec<DynamicColumnHandle>` | For JSON hierarchy traversal |
| Lenient u64 access | `u64_lenient()` | `Option<(Column<u64>, ColumnType)>` | Cross-type numeric access |
| Byte count | `column_num_bytes()` | `ByteCount` | Storage size for a field |

**Sources:** [src/fastfield/readers.rs:109-380]()

---

# Page: Storage Architecture

# Storage Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/directory/directory.rs](src/directory/directory.rs)
- [src/directory/error.rs](src/directory/error.rs)
- [src/directory/managed_directory.rs](src/directory/managed_directory.rs)
- [src/directory/mod.rs](src/directory/mod.rs)
- [src/directory/ram_directory.rs](src/directory/ram_directory.rs)
- [src/error.rs](src/error.rs)

</details>



## Purpose and Scope

This document provides an overview of Tantivy's storage layer, which manages how index data is persisted to disk. The storage layer is built around a **Write-Once Read-Many (WORM)** abstraction called `Directory`, which provides a pluggable interface for different storage backends. This page covers the fundamental storage semantics, the directory abstraction, and the organization of on-disk files.

For detailed information about specific storage components:
- Directory trait implementations and garbage collection: see [Directory Abstraction](#8.1)
- Compressed document storage: see [Document Store](#8.2)
- Inverted index file formats: see [Inverted Index Storage](#8.3)

---

## Write-Once Read-Many Semantics

Tantivy's storage layer enforces **WORM (Write-Once Read-Many)** semantics, which means files cannot be modified after they are written. This design choice provides several critical benefits:

| Characteristic | Description |
|----------------|-------------|
| **Immutability** | Once a file is closed, its contents never change |
| **Concurrency** | Readers never observe partially written data |
| **Simplicity** | No complex locking for read operations |
| **Caching** | Memory-mapped files can be safely cached by the OS |

The WORM model is enforced at the `Directory` trait level [src/directory/directory.rs:107-226](). Attempting to open an existing file for writing returns `OpenWriteError::FileAlreadyExists` [src/directory/error.rs:69-70]().

**Key Implications:**
- Updates are implemented by writing new files, not modifying existing ones
- Deletes are tracked separately (via `.del` files) rather than modifying segments
- Segment merging creates entirely new segment files
- The `meta.json` file is the only file that gets atomically replaced

**Sources:** [src/directory/directory.rs:100-226](), [src/directory/error.rs:65-90]()

---

## Directory Trait Hierarchy

```mermaid
classDiagram
    class Directory {
        <<trait>>
        +open_read(path) FileSlice
        +open_write(path) WritePtr
        +atomic_read(path) Vec~u8~
        +atomic_write(path, data)
        +delete(path)
        +exists(path) bool
        +acquire_lock(lock) DirectoryLock
        +watch(callback) WatchHandle
        +sync_directory()
    }
    
    class MmapDirectory {
        -root_path: PathBuf
        +open(path) MmapDirectory
        +memory-mapped file I/O
        +OS page cache
    }
    
    class RamDirectory {
        -fs: HashMap~PathBuf, FileSlice~
        -watch_router: WatchCallbackList
        +create() RamDirectory
        +in-memory storage
    }
    
    class ManagedDirectory {
        -directory: Box~Directory~
        -meta_informations: HashSet~PathBuf~
        +wrap(dir) ManagedDirectory
        +garbage_collect()
        +list_managed_files()
    }
    
    Directory <|.. MmapDirectory : implements
    Directory <|.. RamDirectory : implements
    Directory <|.. ManagedDirectory : wraps
    ManagedDirectory o-- Directory : decorates
```

**Directory Implementations:**

1. **`MmapDirectory`** - Production storage backend using memory-mapped files for efficient I/O via OS page cache
2. **`RamDirectory`** - In-memory storage using a `HashMap<PathBuf, FileSlice>` [src/directory/ram_directory.rs:73-76](), primarily for testing
3. **`ManagedDirectory`** - Decorator that wraps any `Directory` to add garbage collection by tracking created files [src/directory/managed_directory.rs:40-43]()

The trait defines both sequential I/O operations (`open_read`, `open_write`) and atomic operations (`atomic_read`, `atomic_write`) for small metadata files [src/directory/directory.rs:164-180]().

**Sources:** [src/directory/directory.rs:107-226](), [src/directory/managed_directory.rs:39-93](), [src/directory/ram_directory.rs:117-167]()

---

## Core File Operations

```mermaid
sequenceDiagram
    participant App as Application
    participant Dir as Directory
    participant FS as FileSystem
    
    rect rgb(240, 240, 240)
        note right of App: Sequential Write Path
        App->>Dir: open_write(path)
        Dir->>FS: create file
        Dir-->>App: WritePtr (BufWriter)
        App->>Dir: write data
        App->>Dir: flush()
        App->>Dir: terminate()
        Note over Dir,FS: File now immutable
    end
    
    rect rgb(240, 240, 240)
        note right of App: Read Path
        App->>Dir: open_read(path)
        Dir->>FS: open file handle
        Dir-->>App: FileSlice
        App->>Dir: read_bytes()
        Dir-->>App: OwnedBytes
    end
    
    rect rgb(240, 240, 240)
        note right of App: Atomic Write Path
        App->>Dir: atomic_write(path, data)
        Dir->>FS: write to temp file
        Dir->>FS: atomic rename
        Note over Dir,FS: Atomic visibility
    end
```

**Operation Types:**

| Operation | Use Case | Atomicity | Buffering |
|-----------|----------|-----------|-----------|
| `open_write()` | Large files (segments) | Not atomic | Buffered via `WritePtr` |
| `atomic_write()` | Small files (meta.json) | Atomic | Unbuffered |
| `open_read()` | Any file | N/A | Memory-mapped or cached |
| `atomic_read()` | Small files (meta.json) | Atomic | Unbuffered |

**Important:** The `WritePtr` type is defined as `BufWriter<Box<dyn TerminatingWrite>>` [src/directory/mod.rs:51-55](). Users **must** call `flush()` or `terminate()` before dropping the writer - the destructor does not automatically flush [src/directory/ram_directory.rs:38-49]().

**Sources:** [src/directory/directory.rs:138-180](), [src/directory/mod.rs:51-55](), [src/directory/ram_directory.rs:17-70]()

---

## Segment File Structure

Tantivy organizes data into **segments**, where each segment is a complete, self-contained index. The index metadata file `meta.json` serves as the single source of truth, listing all active segments.

```mermaid
graph TB
    subgraph "Index Directory"
        META["meta.json<br/>(IndexMeta)"]
        MANAGED[".managed.json<br/>(File tracking)"]
        
        subgraph "Segment: UUID_1"
            TERM1[".term<br/>Term Dictionary<br/>(FST)"]
            IDX1[".idx<br/>Postings Lists<br/>(Block compressed)"]
            POS1[".pos<br/>Positions<br/>(Delta encoded)"]
            STORE1[".store<br/>Documents<br/>(LZ4/Zstd)"]
            FAST1[".fast<br/>Fast Fields<br/>(Columnar)"]
            NORM1[".fieldnorm<br/>Field Norms<br/>(BM25)"]
            DEL1[".del<br/>(Optional)<br/>Deleted Docs"]
        end
        
        subgraph "Segment: UUID_2"
            TERM2[".term"]
            IDX2[".idx"]
            POS2[".pos"]
            STORE2[".store"]
            FAST2[".fast"]
            NORM2[".fieldnorm"]
        end
        
        META -.references.-> TERM1
        META -.references.-> TERM2
        MANAGED -.tracks.-> META
        MANAGED -.tracks.-> TERM1
        MANAGED -.tracks.-> STORE1
    end
```

**File Types by Purpose:**

| File Extension | Purpose | Access Pattern | Details |
|----------------|---------|----------------|---------|
| `.term` | Term dictionary | Sequential scan, prefix search | FST-based structure |
| `.idx` | Postings lists | Block-sequential | 128-doc blocks, SIMD compression |
| `.pos` | Term positions | Sequential within posting | Delta-encoded for phrase queries |
| `.store` | Original documents | Random access by DocId | Block-compressed, cached |
| `.fast` | Fast fields (columnar) | Sequential scan, random access | Multiple codecs (bitpacked, sparse) |
| `.fieldnorm` | Document length norms | Random access | For BM25 scoring |
| `.del` | Deleted documents | Bitmap scan | Optional, created on first delete |

Each segment is identified by a UUID, and segment file names follow the pattern `{uuid}.{extension}`.

**Sources:** [src/directory/managed_directory.rs:19-28](), [src/core/mod.rs]()

---

## Index Metadata and Segment Management

```mermaid
graph LR
    subgraph "meta.json Structure"
        META["IndexMeta"]
        META --> SEGMENTS["segments: Vec&lt;SegmentMeta&gt;"]
        META --> OPSTAMP["opstamp: u64"]
        META --> PAYLOAD["payload: Option&lt;String&gt;"]
        
        SEGMENTS --> SEG1["SegmentMeta<br/>id: SegmentId<br/>max_doc: u32<br/>deletes: Option&lt;u64&gt;"]
        SEGMENTS --> SEG2["SegmentMeta<br/>id: SegmentId<br/>..."]
    end
    
    subgraph "Atomicity Guarantee"
        ATOMIC["atomic_write()"]
        ATOMIC --> TEMP["Write to .meta.json.tmp"]
        TEMP --> RENAME["Atomic rename"]
        RENAME --> VISIBLE["New meta.json visible"]
    end
    
    META -.updated via.-> ATOMIC
```

The `meta.json` file is the **single atomic commit point** for the entire index [src/directory/directory.rs:174-180](). All changes to the index (commits, merges, deletes) are made visible by atomically updating this file.

**Key Properties:**
- Lists all segments and their metadata (document count, delete opstamp)
- Updated atomically via `Directory::atomic_write()` [src/directory/directory.rs:174-180]()
- Watched for changes via `Directory::watch()` to enable hot reload [src/directory/directory.rs:211-225]()
- Never modified in-place, always replaced entirely

The `meta.json` format is JSON for human readability and cross-version compatibility. Binary formats are used only for segment data files where performance is critical.

**Sources:** [src/directory/directory.rs:174-225](), [src/core/meta.rs]()

---

## File Lifecycle and Garbage Collection

```mermaid
stateDiagram-v2
    [*] --> Created: open_write()
    Created --> Writing: write data
    Writing --> Flushed: flush()
    Flushed --> Writing: more writes
    Flushed --> Closed: terminate()
    Closed --> Referenced: Added to meta.json
    Referenced --> Living: In active segment
    
    Living --> Orphaned: Removed from meta.json<br/>(after merge/delete)
    Orphaned --> Tracked: In .managed.json
    Tracked --> Deleted: garbage_collect()
    Deleted --> [*]
    
    Living --> Deleted: Direct delete<br/>(rare)
    
    note right of Referenced
        Files in meta.json are "living"
    end note
    
    note right of Orphaned
        Orphaned files await GC
    end note
```

**Managed File Tracking:**

`ManagedDirectory` wraps any `Directory` to provide garbage collection [src/directory/managed_directory.rs:30-43]():

1. **Registration:** Files are added to `.managed.json` **before** creation [src/directory/managed_directory.rs:202-240]()
2. **Living Files:** A callback determines which files are still referenced by `meta.json` [src/directory/managed_directory.rs:109-112]()
3. **Deletion:** Files in `.managed.json` but not in living files are deleted [src/directory/managed_directory.rs:141-146]()
4. **Lock Coordination:** Acquires `META_LOCK` during GC to prevent race conditions [src/directory/managed_directory.rs:138-151]()

**Windows Special Case:** On Windows, memory-mapped files cannot be deleted while mapped. Failed deletions are logged but not treated as errors [src/directory/managed_directory.rs:170-176](), and the files remain in `.managed.json` for the next GC cycle.

**Sources:** [src/directory/managed_directory.rs:95-200](), [src/directory/directory_lock.rs]()

---

## Locking and Concurrency

Tantivy uses file-based locks to coordinate access:

```mermaid
graph TB
    subgraph "Lock Types"
        META_LOCK["META_LOCK<br/>(.tantivy-meta.lock)"]
        WRITER_LOCK["INDEX_WRITER_LOCK<br/>(.tantivy-writer.lock)"]
    end
    
    subgraph "Lock Holders"
        READER["IndexReader::reload()"]
        GC["garbage_collect()"]
        WRITER["IndexWriter::new()"]
    end
    
    READER -.acquires.-> META_LOCK
    GC -.acquires.-> META_LOCK
    WRITER -.acquires.-> WRITER_LOCK
    
    META_LOCK -.prevents.-> RACES["Prevents:<br/>- GC during reload<br/>- Concurrent meta.json updates"]
    WRITER_LOCK -.prevents.-> MULTI["Prevents:<br/>- Multiple writers"]
```

**Lock Semantics:**

- **`META_LOCK`**: Short-lived lock held during `meta.json` reads to prevent GC from deleting files being opened [src/directory/managed_directory.rs:138-151]()
- **`INDEX_WRITER_LOCK`**: Long-lived exclusive lock held by `IndexWriter` to ensure single-writer semantics
- Locks are implemented as empty files whose existence indicates the lock is held [src/directory/directory.rs:74-87]()
- Blocking locks retry with exponential backoff [src/directory/directory.rs:89-98]()

**Sources:** [src/directory/directory.rs:39-98](), [src/directory/managed_directory.rs:138-151](), [src/directory/directory_lock.rs]()

---

## Directory Abstraction Design

The `Directory` trait provides a platform-independent abstraction over filesystem operations, enabling:

1. **Testing:** `RamDirectory` allows fast in-memory tests without I/O
2. **Production:** `MmapDirectory` leverages OS page cache for performance
3. **Composition:** `ManagedDirectory` adds features via decoration pattern
4. **Extensibility:** Custom implementations for cloud storage, encryption, etc.

**Trait Design Highlights:**

- All methods take `&self` (shared reference), enabling concurrent reads [src/directory/directory.rs:107]()
- `DirectoryClone` trait enables `Box<dyn Directory>` cloning [src/directory/directory.rs:229-240]()
- Error types are specific and actionable [src/directory/error.rs:1-203]()
- `sync_directory()` provides `fsync()`-like durability guarantees [src/directory/directory.rs:182-186]()

For detailed implementation specifics, see [Directory Abstraction](#8.1).

**Sources:** [src/directory/directory.rs:100-253](), [src/directory/mod.rs:1-59]()

---

# Page: Directory Abstraction

# Directory Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/directory/directory.rs](src/directory/directory.rs)
- [src/directory/error.rs](src/directory/error.rs)
- [src/directory/managed_directory.rs](src/directory/managed_directory.rs)
- [src/directory/mod.rs](src/directory/mod.rs)
- [src/directory/ram_directory.rs](src/directory/ram_directory.rs)
- [src/error.rs](src/error.rs)

</details>



## Purpose and Scope

The Directory abstraction provides a Write Once Read Many (WORM) interface for all file I/O operations in Tantivy. It decouples the index implementation from the underlying storage mechanism, enabling pluggable storage backends while maintaining consistent semantics across different environments.

This document covers the `Directory` trait, its implementations (`MmapDirectory`, `RamDirectory`, `ManagedDirectory`), file locking, and the watch mechanism. For information about the specific file formats stored via Directory (inverted index, fast fields, document store), see [Inverted Index Storage](#8.3), [Fast Field Writing](#7.1), and [Document Store](#8.2).

Sources: [src/directory/directory.rs:100-226](), [src/directory/mod.rs:1-60]()

## The Directory Trait

The `Directory` trait defines a WORM abstraction where files can be written once and read multiple times. Once a file is written and flushed, its contents become immutable. This design enables efficient memory-mapping and concurrent read access without coordination.

### Core Operations

The trait defines several categories of operations:

| Operation Category | Methods | Semantics |
|-------------------|---------|-----------|
| Read Operations | `get_file_handle()`, `open_read()`, `atomic_read()` | Open files for reading, return `FileSlice` or raw bytes |
| Write Operations | `open_write()`, `atomic_write()` | Create new files, error if file exists |
| File Management | `delete()`, `exists()` | Remove files, check existence |
| Synchronization | `sync_directory()` | Ensure durability of directory metadata |
| Locking | `acquire_lock()` | Coordinate between processes |
| Watching | `watch()` | Detect changes to `meta.json` |

**Write-Once Semantics**: Methods like `open_write()` will fail with `FileAlreadyExists` if the file already exists, enforcing the WORM model. The `atomic_write()` method is used for small metadata files like `meta.json` where atomic replacement is needed.

**Flush Requirements**: The trait contract explicitly states that users must call `flush()` on write handles - implementations like `RamDirectory` will panic if `flush()` is not called before drop.

Sources: [src/directory/directory.rs:107-226](), [src/directory/error.rs:64-90]()

### Directory Trait and Implementations

**Directory Trait Method Signatures**

```mermaid
classDiagram
    class Directory {
        <<trait>>
        +get_file_handle(path: &Path) Result~Arc~FileHandle~~
        +open_read(path: &Path) Result~FileSlice~
        +open_write(path: &Path) Result~WritePtr~
        +atomic_read(path: &Path) Result~Vec~u8~~
        +atomic_write(path: &Path, data: &[u8]) io::Result
        +delete(path: &Path) Result~DeleteError~
        +exists(path: &Path) Result~bool~
        +acquire_lock(lock: &Lock) Result~DirectoryLock~
        +watch(callback: WatchCallback) Result~WatchHandle~
        +sync_directory() io::Result
        +box_clone() Box~dyn Directory~
    }
    
    class MmapDirectory {
        -inner: Arc~RwLock~MmapDirectoryInner~~
    }
    
    class MmapDirectoryInner {
        -root_path: PathBuf
        -mmap_cache: MmapCache
        -watcher: Option~Arc~FileWatcher~~
    }
    
    class RamDirectory {
        -fs: Arc~RwLock~InnerDirectory~~
    }
    
    class InnerDirectory {
        -fs: HashMap~PathBuf FileSlice~
        -watch_router: WatchCallbackList
    }
    
    class ManagedDirectory {
        -directory: Box~dyn Directory~
        -meta_informations: Arc~RwLock~MetaInformation~~
    }
    
    class MetaInformation {
        -managed_paths: HashSet~PathBuf~
    }
    
    Directory <|.. MmapDirectory : implements
    Directory <|.. RamDirectory : implements
    Directory <|.. ManagedDirectory : implements
    ManagedDirectory o-- Directory : wraps
    MmapDirectory *-- MmapDirectoryInner
    RamDirectory *-- InnerDirectory
    ManagedDirectory *-- MetaInformation
```

Sources: [src/directory/directory.rs:107-253](), [src/directory/ram_directory.rs:117-124](), [src/directory/ram_directory.rs:72-76](), [src/directory/managed_directory.rs:40-48]()

## MmapDirectory

`MmapDirectory` is the primary production implementation that stores data in files on disk and accesses them via memory-mapping. It provides efficient random access by mapping file contents directly into the process address space.

### Architecture

The `MmapDirectory` consists of:
- **Root Path**: Directory on filesystem where files are stored
- **Mmap Cache**: In-process cache of memory-mapped file objects
- **File Watcher**: Monitors `meta.json` for changes

```mermaid
graph TB
    subgraph "MmapDirectory Structure"
        MMDir["MmapDirectory"]
        Inner["MmapDirectoryInner"]
        Cache["MmapCache"]
        Watcher["FileWatcher"]
        
        MMDir --> Inner
        Inner --> Cache
        Inner --> Watcher
        Inner --> RootPath["root_path: PathBuf"]
    end
    
    subgraph "Cache Structure"
        Cache --> Counters["CacheCounters<br/>{hit, miss}"]
        Cache --> HashMap["cache: HashMap<br/>PathBuf → WeakArcBytes"]
        Cache --> Advice["madvice_opt (Unix only)"]
    end
    
    subgraph "File Operations"
        OpenRead["open_read()"]
        GetMmap["get_mmap()"]
        CheckCache{"In cache?"}
        MmapFile["mmap file<br/>memmap2::Mmap"]
        Return["Return<br/>OwnedBytes"]
        
        OpenRead --> GetMmap
        GetMmap --> CheckCache
        CheckCache -->|Yes| Return
        CheckCache -->|No| MmapFile
        MmapFile --> Return
    end
    
    Cache --> GetMmap
```

Sources: [src/directory/mmap_directory.rs:164-202](), [src/directory/mmap_directory.rs:79-149]()

### MmapCache Implementation

**MmapCache Structure (from mmap_directory.rs:79-110)**

```mermaid
graph TB
    subgraph "MmapCache"
        Cache["MmapCache"]
        CacheInner["CacheInner"]
        CacheMap["cache: HashMap<br/>PathBuf → Weak&lt;ArcBytes&gt;"]
        Counters["counters: CacheCounters"]
        Advice["madvice_opt: Option&lt;Advice&gt;"]
        
        Cache --> CacheInner
        CacheInner --> CacheMap
        CacheInner --> Counters
        CacheInner --> Advice
    end
    
    subgraph "CacheCounters (lines 43-48)"
        Hit["hit: AtomicU64"]
        Miss["miss: AtomicU64"]
        Counters --> Hit
        Counters --> Miss
    end
    
    subgraph "ArcBytes Type Alias"
        ArcBytes["Arc&lt;dyn Deref&lt;Target = [u8]&gt;<br/>+ Send + Sync&gt;"]
    end
```

The cache stores `Weak<ArcBytes>` references. When the last strong `Arc` is dropped (no readers accessing the file), the weak reference becomes invalid and the entry can be purged on next access.

**Key Implementation Details**:
- `get_mmap()` method checks cache first, increments hit/miss counters [src/directory/mmap_directory.rs:112-149]()
- Empty files (0 bytes) return `OwnedBytes::empty()` without mmapping [src/directory/mmap_directory.rs:137-139]()
- `madvise()` hints applied via `Advice` enum on Unix platforms [src/directory/mmap_directory.rs:89-93]()

Sources: [src/directory/mmap_directory.rs:79-149](), [src/directory/mmap_directory.rs:43-62]()

### File Writing

Write operations create files atomically using a temporary file pattern:

1. Create temporary file in target directory (same filesystem)
2. Write content and flush
3. Call `sync_data()` to ensure durability
4. Atomically rename to target path via `persist()`

This ensures that partial writes are never visible. The `SafeFileWriter` wrapper ensures `sync_data()` is called on flush.

```mermaid
sequenceDiagram
    participant Client
    participant MmapDirectory
    participant SafeFileWriter
    participant Filesystem
    
    Client->>MmapDirectory: open_write(path)
    MmapDirectory->>Filesystem: OpenOptions::create_new()
    Filesystem-->>MmapDirectory: File handle
    MmapDirectory->>SafeFileWriter: new(file)
    MmapDirectory-->>Client: BufWriter<SafeFileWriter>
    
    Client->>SafeFileWriter: write(data)
    SafeFileWriter->>Filesystem: write to file
    
    Client->>SafeFileWriter: terminate()
    SafeFileWriter->>Filesystem: flush()
    SafeFileWriter->>Filesystem: sync_data()
    
    Note over MmapDirectory,Filesystem: For atomic writes
    Client->>MmapDirectory: atomic_write(path, data)
    MmapDirectory->>Filesystem: create tempfile
    MmapDirectory->>Filesystem: write + flush + sync
    MmapDirectory->>Filesystem: persist to target path
```

Sources: [src/directory/mmap_directory.rs:416-447](), [src/directory/mmap_directory.rs:469-474](), [src/directory/mmap_directory.rs:352-368](), [src/directory/mmap_directory.rs:313-337]()

### Directory Synchronization

On POSIX systems, creating a new file requires calling `fsync()` on the parent directory to ensure the directory entry is durably written. The `sync_directory()` method handles this platform-specifically:

- **Unix/Linux**: Opens directory with `O_RDONLY` and calls `sync_data()`
- **Windows**: No-op (directory sync is automatic on local disks, but may error on virtual drives)

Sources: [src/directory/mmap_directory.rs:501-522]()

## RamDirectory

`RamDirectory` stores all data in memory using a `HashMap<PathBuf, FileSlice>`. It is primarily used for testing but can also be used for temporary indexes that don't need persistence.

### Structure

The directory maintains:
- **File System**: `HashMap` mapping paths to `FileSlice` (byte arrays)
- **Watch Router**: `WatchCallbackList` for notifying listeners of changes
- **Shared State**: Wrapped in `Arc<RwLock<>>` for thread safety and cloning

**Cloning Behavior**: 
- `Clone` shares the underlying storage (shallow clone)
- `deep_clone()` duplicates all files (deep clone for test isolation)

```mermaid
graph LR
    subgraph "RamDirectory"
        Ram["RamDirectory"]
        Arc["Arc&lt;RwLock&lt;InnerDirectory&gt;&gt;"]
        Inner["InnerDirectory"]
        
        Ram --> Arc
        Arc --> Inner
    end
    
    subgraph "InnerDirectory"
        HashMap["fs: HashMap<br/>PathBuf → FileSlice"]
        WatchRouter["watch_router:<br/>WatchCallbackList"]
        
        Inner --> HashMap
        Inner --> WatchRouter
    end
    
    subgraph "Write Operations"
        VecWriter["VecWriter"]
        Buffer["data: Cursor&lt;Vec&lt;u8&gt;&gt;"]
        SharedDir["shared_directory:<br/>RamDirectory"]
        
        VecWriter --> Buffer
        VecWriter --> SharedDir
    end
    
    VecWriter -.flush.-> HashMap
```

Sources: [src/directory/ram_directory.rs:117-167](), [src/directory/ram_directory.rs:72-109](), [src/directory/ram_directory.rs:17-70]()

### VecWriter Implementation

**VecWriter Structure (from ram_directory.rs:17-70)**

```mermaid
graph LR
    subgraph "VecWriter Fields"
        VW["VecWriter"]
        Path["path: PathBuf"]
        SharedDir["shared_directory:<br/>RamDirectory"]
        Data["data: Cursor&lt;Vec&lt;u8&gt;&gt;"]
        Flushed["is_flushed: bool"]
        
        VW --> Path
        VW --> SharedDir
        VW --> Data
        VW --> Flushed
    end
    
    subgraph "Write Flow"
        Write["write(buf)"]
        SetFalse["is_flushed = false"]
        Buffer["data.write_all(buf)"]
        
        Write --> SetFalse
        SetFalse --> Buffer
    end
    
    subgraph "Flush Flow"
        Flush["flush()"]
        Lock["fs.write().unwrap()"]
        Update["fs.write(path, data)"]
        SetTrue["is_flushed = true"]
        
        Flush --> Lock
        Lock --> Update
        Update --> SetTrue
    end
```

The `VecWriter` implements `Write` and `TerminatingWrite` traits:
- `write()` sets `is_flushed = false` and buffers data [src/directory/ram_directory.rs:52-56]()
- `flush()` acquires write lock, updates the `HashMap`, sets `is_flushed = true` [src/directory/ram_directory.rs:58-63]()
- `Drop` implementation warns if `is_flushed` is false [src/directory/ram_directory.rs:38-49]()

Sources: [src/directory/ram_directory.rs:17-70]()

### Persistence

The `persist()` method writes all in-memory files to another `Directory`:

```rust
// Pseudo-code showing the pattern
for (path, file_slice) in ram_directory.files {
    let mut dest_writer = destination.open_write(path)?;
    dest_writer.write_all(file_slice.as_bytes())?;
    dest_writer.terminate()?;
}
```

This is useful for migrating from in-memory development to persistent storage.

Sources: [src/directory/ram_directory.rs:152-166]()

## ManagedDirectory

`ManagedDirectory` wraps any `Directory` implementation to add:
1. **Garbage Collection**: Tracks and removes unused files
2. **Checksum Validation**: Verifies file integrity via CRC32
3. **File Tracking**: Maintains persistent list of managed files in `.managed.json`

### ManagedDirectory Wrapper Pattern

**ManagedDirectory Structure and File Lifecycle**

```mermaid
graph TB
    subgraph "ManagedDirectory (lines 40-48)"
        MD["ManagedDirectory"]
        DirField["directory:<br/>Box&lt;dyn Directory&gt;"]
        MetaField["meta_informations:<br/>Arc&lt;RwLock&lt;MetaInformation&gt;&gt;"]
        
        MD --> DirField
        MD --> MetaField
    end
    
    subgraph "MetaInformation (lines 45-48)"
        ManagedPaths["managed_paths:<br/>HashSet&lt;PathBuf&gt;"]
    end
    
    subgraph "Write Path"
        OpenWrite["open_write(path)"]
        RegManaged["register_file_as_managed(path)"]
        SaveManaged["save_managed_paths()"]
        AtomicWrite["directory.atomic_write(<br/>MANAGED_FILEPATH)"]
        CallWrapped["directory.open_write(path)"]
        WrapFooter["FooterProxy::new(writer)"]
        
        OpenWrite --> RegManaged
        RegManaged --> SaveManaged
        SaveManaged --> AtomicWrite
        AtomicWrite --> CallWrapped
        CallWrapped --> WrapFooter
    end
    
    subgraph "Read Path (lines 277-283)"
        OpenRead["open_read(path)"]
        CallDirRead["directory.open_read(path)"]
        ExtractFtr["Footer::extract_footer(file_slice)"]
        CheckCompat["footer.is_compatible()"]
        ReturnSlice["Return FileSlice"]
        
        OpenRead --> CallDirRead
        CallDirRead --> ExtractFtr
        ExtractFtr --> CheckCompat
        CheckCompat --> ReturnSlice
    end
```

**Constants**: `MANAGED_FILEPATH` = `Path::new(".managed.json")` [src/core.rs]()

Sources: [src/directory/managed_directory.rs:40-48](), [src/directory/managed_directory.rs:213-240](), [src/directory/managed_directory.rs:285-295](), [src/directory/managed_directory.rs:277-283]()

### File Registration Process

**register_file_as_managed() Implementation (lines 213-240)**

```mermaid
graph TD
    Start["register_file_as_managed(filepath)"]
    IsManaged["is_managed(filepath)?<br/>(lines 24-28)"]
    LockMeta["meta_wlock = meta_informations.write()"]
    Insert["meta_wlock.managed_paths<br/>.insert(filepath)"]
    HasChanged{"has_changed?"}
    SavePaths["save_managed_paths()<br/>(lines 52-60)"]
    Serialize["serde_json::to_vec(&managed_paths)"]
    AtomicWrite["directory.atomic_write(<br/>MANAGED_FILEPATH, json)"]
    CheckFirst{"managed_paths.len() > 1?"}
    SyncDir["directory.sync_directory()"]
    Done["Return Ok()"]
    
    Start --> IsManaged
    IsManaged -->|"starts with '.'"| Done
    IsManaged -->|"normal file"| LockMeta
    LockMeta --> Insert
    Insert --> HasChanged
    HasChanged -->|false| Done
    HasChanged -->|true| SavePaths
    SavePaths --> Serialize
    Serialize --> AtomicWrite
    AtomicWrite --> CheckFirst
    CheckFirst -->|true| Done
    CheckFirst -->|"false (first file)"| SyncDir
    SyncDir --> Done
```

**Key Functions**:
- `is_managed(path)` returns false if path starts with '.' [src/directory/managed_directory.rs:24-28]()
- Files registered **before** actual creation (fail-safe for crashes) [src/directory/managed_directory.rs:203-208]()
- `sync_directory()` called only for first managed file to ensure `.managed.json` is durable [src/directory/managed_directory.rs:234-238]()

Sources: [src/directory/managed_directory.rs:213-240](), [src/directory/managed_directory.rs:52-60](), [src/directory/managed_directory.rs:24-28]()

### Garbage Collection

The `garbage_collect()` method removes files that are tracked but no longer needed:

```mermaid
sequenceDiagram
    participant Client
    participant ManagedDir
    participant MetaLock as META_LOCK
    participant WrappedDir
    
    Client->>ManagedDir: garbage_collect(get_living_files)
    ManagedDir->>ManagedDir: Acquire read lock on meta_informations
    ManagedDir->>MetaLock: acquire_lock(&META_LOCK)
    
    Note over ManagedDir,MetaLock: Prevents race with readers loading segments
    
    ManagedDir->>Client: Invoke get_living_files()
    Client-->>ManagedDir: living_files: HashSet<PathBuf>
    
    ManagedDir->>ManagedDir: Identify files_to_delete<br/>(managed but not living)
    
    loop For each file_to_delete
        ManagedDir->>WrappedDir: delete(file)
        alt Success
            ManagedDir->>ManagedDir: Add to deleted_files
        else FileDoesNotExist
            ManagedDir->>ManagedDir: Add to deleted_files<br/>(already gone)
        else IoError
            ManagedDir->>ManagedDir: Add to failed_to_delete_files
            Note over ManagedDir: On Windows, mmapped files<br/>cannot be deleted
        end
    end
    
    ManagedDir->>ManagedDir: Remove deleted_files from managed_paths
    ManagedDir->>WrappedDir: sync_directory()
    ManagedDir->>ManagedDir: save_managed_paths()
    
    ManagedDir-->>Client: GarbageCollectionResult
```

**Race Condition Prevention**: The function acquires `META_LOCK` before computing living files. This prevents the following scenario:
1. Process A loads segment list from `meta.json`
2. Process B commits new `meta.json` (e.g., after merge)
3. GC runs and deletes a file Process A needs
4. Process A tries to open the deleted file

Sources: [src/directory/managed_directory.rs:109-200]()

### Footer and Checksum Validation

`ManagedDirectory` uses `FooterProxy` to append metadata to each file:

**Footer Structure** (at end of file):
- Tantivy version information
- Index format version
- Compression format
- CRC32 checksum of file content
- Magic bytes for footer identification

When reading, `Footer::extract_footer()` splits the file into content and footer, validates version compatibility, and returns the content slice.

Sources: [src/directory/managed_directory.rs:242-257](), [src/directory/managed_directory.rs:277-283]()

## File Locking

Tantivy uses file-based locking to coordinate between multiple processes. Locks are represented by the `Lock` struct which specifies a filepath and whether the lock is blocking.

### Lock Types

| Lock | Filepath | Purpose | Blocking |
|------|----------|---------|----------|
| `META_LOCK` | `.tantivy-meta.lock` | Protects `meta.json` during commits and GC | Yes (blocking) |
| `INDEX_WRITER_LOCK` | `.tantivy-writer.lock` | Ensures single writer | No (non-blocking) |

Sources: [src/directory/directory_lock.rs]() (referenced in imports)

### Platform-Specific Lock Implementation

Lock implementation varies by platform, using the `fs4` crate:

- **Unix/MacOS**: Uses `flock()` (BSD locks)
- **Windows**: Uses Win32 file locking APIs

**Lock Lifetime**: The lock is held as long as the `DirectoryLock` object exists. When dropped, the underlying file descriptor is closed, releasing the lock.

### Lock Retry Policy Implementation

**RetryPolicy Structure and acquire_lock() Flow (lines 11-209)**

```mermaid
graph TD
    Start["acquire_lock(&Lock)"]
    Policy["retry_policy(lock.is_blocking)<br/>(lines 89-98)"]
    IsBlocking{"lock.is_blocking"}
    BlockPolicy["RetryPolicy {<br/>num_retries: 100,<br/>wait_in_ms: 100 }"]
    NoRetryPolicy["RetryPolicy {<br/>num_retries: 0,<br/>wait_in_ms: 0 }"]
    Loop["Loop"]
    TryAcquire["try_acquire_lock(&lock.filepath)<br/>(lines 74-87)"]
    OpenWrite["directory.open_write(filepath)"]
    CheckResult{"Result?"}
    Success["Return Ok(DirectoryLock)"]
    FileExists["TryAcquireLockError::FileExists"]
    CheckRetry["retry_policy.wait_and_retry()?<br/>(lines 27-36)"]
    Wait["thread::sleep(Duration::from_millis(<br/>wait_in_ms))"]
    DecrRetries["num_retries -= 1"]
    RetryAvail{"num_retries > 0?"}
    ReturnBusy["Return Err(LockError::LockBusy)"]
    
    Start --> Policy
    Policy --> IsBlocking
    IsBlocking -->|true| BlockPolicy
    IsBlocking -->|false| NoRetryPolicy
    BlockPolicy --> Loop
    NoRetryPolicy --> Loop
    Loop --> TryAcquire
    TryAcquire --> OpenWrite
    OpenWrite --> CheckResult
    CheckResult -->|Ok| Success
    CheckResult -->|FileAlreadyExists| FileExists
    FileExists --> CheckRetry
    CheckRetry --> RetryAvail
    RetryAvail -->|true| Wait
    RetryAvail -->|false| ReturnBusy
    Wait --> DecrRetries
    DecrRetries --> Loop
```

**RetryPolicy Struct Fields** [src/directory/directory.rs:14-17]():
- `num_retries: usize` - Remaining retry attempts
- `wait_in_ms: u64` - Milliseconds to wait between retries

**Blocking vs Non-blocking**:
- `META_LOCK`: blocking (100 retries × 100ms = ~10 seconds max wait)
- `INDEX_WRITER_LOCK`: non-blocking (0 retries, fails immediately)

Sources: [src/directory/directory.rs:14-37](), [src/directory/directory.rs:74-98](), [src/directory/directory.rs:191-209]()

### DirectoryLock and DirectoryLockGuard

**Lock Acquisition and Cleanup (lines 39-87)**

```mermaid
graph TB
    subgraph "DirectoryLock (line 43)"
        Lock["DirectoryLock(Box&lt;dyn Send + Sync&gt;)"]
    end
    
    subgraph "DirectoryLockGuard (lines 45-48)"
        Guard["DirectoryLockGuard"]
        GDir["directory: Box&lt;dyn Directory&gt;"]
        GPath["path: PathBuf"]
        
        Guard --> GDir
        Guard --> GPath
    end
    
    subgraph "try_acquire_lock() (lines 74-87)"
        TryAcq["try_acquire_lock(filepath, directory)"]
        OpenWrt["directory.open_write(filepath)"]
        CheckErr{"OpenWriteError?"}
        FileExists["FileAlreadyExists →<br/>TryAcquireLockError::FileExists"]
        IoErr["IoError →<br/>TryAcquireLockError::IoError"]
        Flush["write.flush()"]
        CreateGuard["DirectoryLockGuard {<br/>directory: directory.box_clone(),<br/>path: filepath }"]
        BoxGuard["Box::new(guard)"]
        WrapLock["DirectoryLock::from(boxed)"]
        
        TryAcq --> OpenWrt
        OpenWrt --> CheckErr
        CheckErr -->|FileAlreadyExists| FileExists
        CheckErr -->|IoError| IoErr
        CheckErr -->|Ok| Flush
        Flush --> CreateGuard
        CreateGuard --> BoxGuard
        BoxGuard --> WrapLock
    end
    
    subgraph "Drop Cleanup (lines 56-62)"
        Drop["Drop for DirectoryLockGuard"]
        Delete["directory.delete(&path)"]
        
        Drop --> Delete
    end
    
    Lock --> Guard
```

**Lock File Lifecycle**:
1. `open_write()` creates lock file atomically - fails if already exists [src/directory/directory.rs:78-81]()
2. `flush()` ensures file is written to disk [src/directory/directory.rs:82]()
3. `DirectoryLockGuard` wraps the directory and path [src/directory/directory.rs:83-86]()
4. On drop, guard calls `delete()` to remove lock file [src/directory/directory.rs:56-62]()

Sources: [src/directory/directory.rs:39-87]()

## Watch Mechanism

The `watch()` API allows registering callbacks that trigger when `meta.json` is modified. This enables the `OnCommitWithDelay` reload policy, which automatically refreshes searchers when new commits are detected.

### Watch Mechanism Implementation

**WatchCallback Type and Flow**

```mermaid
graph TB
    subgraph "Type Definitions (mod.rs:28)"
        WCB["WatchCallback = Arc&lt;dyn Fn()<br/>+ Send + Sync + 'static&gt;"]
        WHandle["WatchHandle (opaque token)"]
    end
    
    subgraph "MmapDirectory Watch"
        MDir["MmapDirectory"]
        Inner["MmapDirectoryInner"]
        Watcher["watcher: Option&lt;Arc&lt;FileWatcher&gt;&gt;"]
        
        MDir --> Inner
        Inner --> Watcher
    end
    
    subgraph "RamDirectory Watch (lines 224-235)"
        RDir["RamDirectory"]
        InnerD["InnerDirectory"]
        Router["watch_router: WatchCallbackList"]
        
        RDir --> InnerD
        InnerD --> Router
    end
    
    subgraph "Event Trigger Flow"
        AtomicW["atomic_write(path, data)"]
        CheckPath{"path == META_FILEPATH?"}
        Broadcast["watch_router.broadcast()"]
        InvokeAll["Invoke all registered callbacks"]
        
        AtomicW --> CheckPath
        CheckPath -->|true| Broadcast
        Broadcast --> InvokeAll
    end
    
    subgraph "Registration"
        Watch["directory.watch(callback)"]
        Subscribe["watch_router.subscribe(callback)"]
        RetHandle["Return WatchHandle"]
        
        Watch --> Subscribe
        Subscribe --> RetHandle
    end
```

**Key Implementation Details**:
- `WatchCallback` type alias: `Arc<dyn Fn() + Send + Sync + 'static>` [src/directory/mod.rs:28]()
- `RamDirectory` broadcasts on `atomic_write(META_FILEPATH)` [src/directory/ram_directory.rs:227-229]()
- `WatchHandle` lifetime controls callback registration - drop unregisters
- Multiple concurrent watches supported via `WatchCallbackList`

Sources: [src/directory/mod.rs:28](), [src/directory/ram_directory.rs:102-104](), [src/directory/ram_directory.rs:224-235]()

## Error Handling

The directory module defines specific error types for different failure scenarios:

### Error Type Hierarchy

```mermaid
graph TB
    subgraph "Error Types"
        OpenDirErr["OpenDirectoryError"]
        OpenReadErr["OpenReadError"]
        OpenWriteErr["OpenWriteError"]
        DeleteErr["DeleteError"]
        LockErr["LockError"]
        
        DoesNotExist["DoesNotExist(PathBuf)"]
        NotADirectory["NotADirectory(PathBuf)"]
        FailedTemp["FailedToCreateTempDir"]
        
        FileNotExist1["FileDoesNotExist(PathBuf)"]
        IoError1["IoError { io_error, filepath }"]
        Incompatible["IncompatibleIndex(Incompatibility)"]
        
        FileExists["FileAlreadyExists(PathBuf)"]
        IoError2["IoError { io_error, filepath }"]
        
        FileNotExist2["FileDoesNotExist(PathBuf)"]
        IoError3["IoError { io_error, filepath }"]
        
        LockBusy["LockBusy"]
        IoError4["IoError(Arc&lt;io::Error&gt;)"]
        
        OpenDirErr --> DoesNotExist
        OpenDirErr --> NotADirectory
        OpenDirErr --> FailedTemp
        
        OpenReadErr --> FileNotExist1
        OpenReadErr --> IoError1
        OpenReadErr --> Incompatible
        
        OpenWriteErr --> FileExists
        OpenWriteErr --> IoError2
        
        DeleteErr --> FileNotExist2
        DeleteErr --> IoError3
        
        LockErr --> LockBusy
        LockErr --> IoError4
    end
    
    subgraph "Incompatibility Variants"
        Incompatible --> CompMismatch["CompressionMismatch"]
        Incompatible --> IdxMismatch["IndexMismatch"]
    end
```

### Common Error Scenarios

| Scenario | Error Type | Variant | Common Cause |
|----------|------------|---------|--------------|
| Opening non-existent directory | `OpenDirectoryError` | `DoesNotExist` | Path doesn't exist on filesystem |
| Creating existing file | `OpenWriteError` | `FileAlreadyExists` | WORM violation - file already written |
| Reading missing file | `OpenReadError` | `FileDoesNotExist` | File was deleted or never created |
| Index version mismatch | `OpenReadError` | `IncompatibleIndex` | Footer version check failed |
| Lock already held | `LockError` | `LockBusy` | Another process holds the lock |
| Deleting mmapped file (Windows) | `DeleteError` | `IoError` | File is memory-mapped and locked |

Sources: [src/directory/error.rs:1-203]()

### Incompatibility Detection

When reading files, `ManagedDirectory` extracts and validates the footer:

1. Check Tantivy version matches
2. Check compression format matches (Lz4/Zstd/Snappy)
3. If mismatch → return `OpenReadError::IncompatibleIndex`

This provides actionable error messages like:
```
Library was compiled with "lz4" compression, index was compressed with "zstd".
Change the feature flag to "zstd" and rebuild the library.
```

Sources: [src/directory/error.rs:91-149](), [src/directory/managed_directory.rs:277-283]()

## Usage Patterns

### Creating and Opening Directories

```
// MmapDirectory for production
let directory = MmapDirectory::open("/path/to/index")?;

// RamDirectory for testing
let directory = RamDirectory::create();

// ManagedDirectory wrapper for GC
let mmap_dir = MmapDirectory::open("/path/to/index")?;
let managed = ManagedDirectory::wrap(Box::new(mmap_dir))?;
```

### File Operations Example

```
// Writing
let mut writer = directory.open_write(Path::new("segment.idx"))?;
writer.write_all(&data)?;
writer.flush()?;
writer.terminate()?;  // TerminatingWrite trait

// Reading
let file_slice = directory.open_read(Path::new("segment.idx"))?;
let bytes = file_slice.read_bytes()?;

// Atomic operations
directory.atomic_write(Path::new("meta.json"), &json_bytes)?;
let contents = directory.atomic_read(Path::new("meta.json"))?;
```

Sources: [src/directory/directory.rs:120-180]()

### Integration with Index

The Directory is passed to `Index::create()` or `Index::open()`:

```
let schema = /* ... */;
let directory = MmapDirectory::open("/path/to/index")?;
let index = Index::create(directory, schema, IndexSettings::default())?;
```

All segment files (`.idx`, `.pos`, `.term`, `.fast`, `.store`, `.fieldnorm`) are written through the Directory abstraction, making storage fully pluggable.

Sources: Inferred from architecture diagrams and trait usage

---

# Page: Document Store

# Document Store

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/indexer/segment_serializer.rs](src/indexer/segment_serializer.rs)
- [src/store/mod.rs](src/store/mod.rs)
- [src/store/reader.rs](src/store/reader.rs)
- [src/store/writer.rs](src/store/writer.rs)

</details>



The Document Store is Tantivy's compressed row-oriented storage system for document content. It stores the actual field values marked as `stored` in the schema, enabling retrieval of full documents after search operations. The store is optimized for sequential access patterns and uses block-based compression with LRU caching to balance space efficiency and read performance.

For information about columnar storage (fast fields), see [Fast Fields (Columnar Storage)](#7). For inverted index storage, see [Inverted Index Storage](#8.3). For the overall storage architecture, see [Storage Architecture](#8).

## Architecture Overview

The document store uses a block-based architecture where documents are buffered, compressed into blocks, and written to disk with a skip index for efficient lookup.

**Block-Based Storage Architecture**

```mermaid
graph TB
    subgraph "Write Path"
        Doc["Document Input"]
        Buffer["In-Memory Buffer<br/>(current_block)"]
        BlockComp["BlockCompressor"]
        DiskBlocks["Compressed Blocks<br/>on Disk"]
        SkipIdx["SkipIndex Builder<br/>(in-memory)"]
    end
    
    subgraph "Read Path"
        DocId["DocId Lookup"]
        SkipSearch["SkipIndex::seek"]
        Checkpoint["Checkpoint<br/>(block location)"]
        Cache["BlockCache<br/>(LRU)"]
        Decomp["Decompressor"]
        DocBytes["Document Bytes"]
    end
    
    Doc --> Buffer
    Buffer -->|"block_size exceeded"| BlockComp
    BlockComp --> DiskBlocks
    BlockComp --> SkipIdx
    
    DocId --> SkipSearch
    SkipSearch --> Checkpoint
    Checkpoint --> Cache
    Cache -->|"cache miss"| DiskBlocks
    DiskBlocks --> Decomp
    Decomp --> Cache
    Cache --> DocBytes
    
    SkipIdx -.persisted at close.-> SkipSearch
```

Sources: [src/store/mod.rs:1-30](), [src/store/writer.rs:20-27](), [src/store/reader.rs:63-70]()

The store operates in two phases:

1. **Write Phase**: Documents are serialized and buffered. When the buffer exceeds `block_size` (default 16KB), the block is compressed and written to disk. A skip index tracks the mapping from document ID ranges to byte ranges.

2. **Read Phase**: Given a document ID, the skip index locates the containing block, which is decompressed (with LRU caching) and the document is extracted from the block.

| Component | Purpose | Default Configuration |
|-----------|---------|----------------------|
| `block_size` | Target size before compression | 16,384 bytes |
| `DOCSTORE_CACHE_CAPACITY` | Number of cached blocks | 100 blocks |
| Compressor | Compression algorithm | LZ4 |
| Decompressor | Decompression engine | Matches writer |

Sources: [src/store/reader.rs:25](), [src/store/mod.rs:6-8]()

## StoreWriter: Write Path

The `StoreWriter` accumulates documents into an in-memory buffer and flushes compressed blocks to disk when the buffer threshold is exceeded.

**StoreWriter Block Buffering Flow**

```mermaid
flowchart TD
    Store["StoreWriter::store<br/>(document, schema)"]
    Serialize["BinaryDocumentSerializer<br/>serialize to current_block"]
    RecordPos["Record doc position<br/>in doc_pos array"]
    CheckSize{"current_block.len()<br/>+ index_len<br/>> block_size?"}
    Continue["Continue buffering"]
    Flush["send_current_block_to_compressor"]
    
    subgraph "Block Preparation"
        AppendIdx["Append doc_pos array<br/>to block"]
        AppendLen["Append index length<br/>(u32)"]
    end
    
    Compress["BlockCompressor::compress_block_and_write"]
    UpdateSkip["Update skip index<br/>with checkpoint"]
    WriteDisk["Write compressed block<br/>to disk"]
    ClearBuf["Clear current_block<br/>and doc_pos"]
    
    Store --> RecordPos
    RecordPos --> Serialize
    Serialize --> CheckSize
    CheckSize -->|"No"| Continue
    CheckSize -->|"Yes"| Flush
    Flush --> AppendIdx
    AppendIdx --> AppendLen
    AppendLen --> Compress
    Compress --> UpdateSkip
    UpdateSkip --> WriteDisk
    WriteDisk --> ClearBuf
```

Sources: [src/store/writer.rs:99-108](), [src/store/writer.rs:61-69](), [src/store/writer.rs:72-93]()

### Key Implementation Details

**Document Buffering** [src/store/writer.rs:20-27]()

The `StoreWriter` maintains:
- `current_block`: Raw serialized document bytes
- `doc_pos`: Array of byte offsets for each document in the block
- `num_docs_in_current_block`: Document count for this block

**Block Structure** [src/store/writer.rs:78-85]()

Each compressed block has this layout:
```
[doc_0 bytes][doc_1 bytes]...[doc_n bytes][offset_0][offset_1]...[offset_n][num_docs]
                                           ^                               ^
                                           |--- doc_pos array ---|    index length
```

The index at the end allows extraction of individual documents without decompressing neighbors.

**Flush Logic** [src/store/writer.rs:61-69]()

```rust
// Pseudo-code from check_flush_block
let index_len = self.doc_pos.len() * size_of::<usize>();
if self.current_block.len() + index_len > self.block_size {
    self.send_current_block_to_compressor()?;
}
```

The check includes the index overhead to ensure blocks don't exceed the target size.

Sources: [src/store/writer.rs:20-142]()

### Compression Options

The store supports multiple compression algorithms configured via `Compressor` enum [src/store/compressors.rs]():

| Compressor | Trade-off | Use Case |
|------------|-----------|----------|
| `None` | No compression overhead | Testing, pre-compressed data |
| `Lz4` | Fast compression/decompression | Default, good balance |
| `Zstd` | Higher compression ratio | Space-constrained deployments |

The compressor is set at index creation and stored in the footer [src/store/reader.rs:64-65]().

Sources: [src/store/mod.rs:39](), [src/indexer/segment_serializer.rs:23-30]()

## StoreReader: Read Path

The `StoreReader` provides random access to documents by document ID, using a skip index and LRU block cache.

**Document Retrieval Flow**

```mermaid
flowchart TD
    Get["StoreReader::get(doc_id)"]
    BlockCP["block_checkpoint(doc_id)"]
    SkipSeek["SkipIndex::seek(doc_id)"]
    Checkpoint["Checkpoint<br/>{byte_range, doc_range}"]
    
    ReadBlock["read_block(checkpoint)"]
    CacheLookup{"BlockCache<br/>contains block?"}
    CacheHit["Return cached block"]
    
    ReadCompressed["get_compressed_block<br/>data.slice(byte_range)"]
    Decompress["decompressor.decompress"]
    CachePut["Put into BlockCache"]
    
    ExtractDoc["get_document_bytes_from_block"]
    IndexLookup["Read block index<br/>at end of block"]
    SliceDoc["Slice doc bytes<br/>using index offsets"]
    Deserialize["BinaryDocumentDeserializer"]
    Return["Document"]
    
    Get --> BlockCP
    BlockCP --> SkipSeek
    SkipSeek --> Checkpoint
    Checkpoint --> ReadBlock
    
    ReadBlock --> CacheLookup
    CacheLookup -->|"Hit"| CacheHit
    CacheLookup -->|"Miss"| ReadCompressed
    
    ReadCompressed --> Decompress
    Decompress --> CachePut
    CachePut --> CacheHit
    CacheHit --> ExtractDoc
    
    ExtractDoc --> IndexLookup
    IndexLookup --> SliceDoc
    SliceDoc --> Deserialize
    Deserialize --> Return
```

Sources: [src/store/reader.rs:239-246](), [src/store/reader.rs:254-258](), [src/store/reader.rs:214-228]()

### Skip Index Lookup

The `SkipIndex` maps document IDs to block locations via `Checkpoint` structures [src/store/reader.rs:197-201]():

```rust
// Pseudo-code from block_checkpoint
fn block_checkpoint(&self, doc_id: DocId) -> Result<Checkpoint> {
    self.skip_index.seek(doc_id).ok_or_else(|| 
        TantivyError::InvalidArgument(format!("Failed to lookup Doc #{doc_id}."))
    )
}
```

A `Checkpoint` contains:
- `byte_range`: Location of compressed block in the file
- `doc_range`: Range of document IDs in this block

Sources: [src/store/index.rs](), [src/store/reader.rs:180-201]()

### Block Extraction

Once a block is decompressed, individual documents are extracted using the in-block index [src/store/reader.rs:357-377]():

```rust
// Simplified from block_read_index
fn block_read_index(block: &[u8], doc_pos: u32) -> Result<Range<usize>> {
    // Index is at the end: [...][offset_0][offset_1]...[offset_n][index_len]
    let index_len_pos = block.len() - size_of::<u32>();
    let index_len = u32::deserialize(&block[index_len_pos..])? as usize;
    
    let index_start = block.len() - (index_len + 1) * size_of::<u32>();
    let index = &block[index_start..index_start + index_len * size_of::<u32>()];
    
    let start_offset = u32::deserialize(&index[doc_pos * size_of::<u32>()..])?;
    let end_offset = u32::deserialize(&index[(doc_pos + 1) * size_of::<u32>()..])?;
    
    Ok(start_offset..end_offset)
}
```

Sources: [src/store/reader.rs:263-272](), [src/store/reader.rs:357-377]()

## BlockCache: LRU Caching

The `BlockCache` uses an LRU (Least Recently Used) strategy to cache decompressed blocks, significantly improving performance for locality of reference.

**BlockCache Implementation**

```mermaid
graph TB
    subgraph "BlockCache Structure"
        Cache["Mutex<LruCache<usize, Block>>"]
        Hits["AtomicUsize cache_hits"]
        Misses["AtomicUsize cache_misses"]
    end
    
    subgraph "Cache Operations"
        GetCache["get_from_cache(pos)"]
        PutCache["put_into_cache(pos, block)"]
        Stats["stats() -> CacheStats"]
    end
    
    GetCache -->|"Hit"| Hits
    GetCache -->|"Miss"| Misses
    PutCache --> Cache
    GetCache --> Cache
    Cache --> Stats
    Hits --> Stats
    Misses --> Stats
```

Sources: [src/store/reader.rs:72-119]()

### Cache Key and Capacity

- **Cache Key**: The `byte_range.start` position of the compressed block [src/store/reader.rs:215]()
- **Default Capacity**: 100 blocks (`DOCSTORE_CACHE_CAPACITY`) [src/store/reader.rs:25]()
- **Configurable**: Capacity set when opening the store reader [src/store/reader.rs:157]()

### Cache Statistics

The `CacheStats` structure tracks cache performance [src/store/reader.rs:121-130]():

| Field | Description |
|-------|-------------|
| `num_entries` | Current number of cached blocks |
| `cache_hits` | Total successful cache lookups |
| `cache_misses` | Total failed cache lookups |

Cache statistics help identify access patterns and tune cache size. High hit rates indicate good locality; high miss rates suggest increasing cache capacity or re-evaluating access patterns.

Sources: [src/store/reader.rs:72-150]()

## File Format and Serialization

The document store is persisted as a `.store` file within each segment, consisting of compressed blocks followed by a skip index and footer.

**Store File Layout**

```mermaid
graph TB
    subgraph ".store File Structure"
        direction TB
        B1["Compressed Block 0<br/>{docs 0-n1, index}"]
        B2["Compressed Block 1<br/>{docs n1+1-n2, index}"]
        Bn["Compressed Block k<br/>{docs nk+1-N, index}"]
        SI["Skip Index<br/>(Checkpoints)"]
        Footer["DocStoreFooter<br/>{version, offset, compressor}"]
        
        B1 --> B2
        B2 --> Bn
        Bn --> SI
        SI --> Footer
    end
    
    subgraph "Footer Contents"
        Version["doc_store_version: DocStoreVersion"]
        Offset["offset: u64<br/>(skip index start)"]
        Decompressor["decompressor: Decompressor"]
    end
    
    Footer -.contains.-> Version
    Footer -.contains.-> Offset
    Footer -.contains.-> Decompressor
```

Sources: [src/store/footer.rs](), [src/store/reader.rs:158-178]()

### DocStoreFooter

The footer is extracted when opening the store [src/store/reader.rs:158]():

```rust
// From StoreReader::open
let (footer, data_and_offset) = DocStoreFooter::extract_footer(store_file)?;
let (data_file, offset_index_file) = data_and_offset.split(footer.offset as usize);
```

The footer contains:
- `doc_store_version`: Format version (currently V2) [src/store/reader.rs:29-34]()
- `offset`: Byte offset where skip index begins [src/store/footer.rs]()
- `decompressor`: Which algorithm to use for decompression [src/store/reader.rs:64-65]()

### Version Evolution

The `DocStoreVersion` enum tracks format changes [src/store/reader.rs:29-60]():

| Version | Description |
|---------|-------------|
| V1 | Original format |
| V2 | Current format with enhanced features |

Version checking ensures backward compatibility when reading older segments.

Sources: [src/store/footer.rs](), [src/store/reader.rs:29-60](), [src/store/reader.rs:152-178]()

## Store Iteration

The `StoreReader` provides efficient iteration over all documents in a segment, with optional filtering by `alive_bitset` to skip deleted documents.

**Iteration Implementation**

```mermaid
flowchart TD
    IterRaw["iter_raw(alive_bitset)"]
    Setup["Setup checkpoint iterator<br/>Load first block"]
    Loop["For each doc_id in segment"]
    CheckCP{"doc_id >= current<br/>checkpoint.doc_range.end?"}
    NextCP["Load next checkpoint<br/>Decompress block"]
    CheckAlive{"alive_bitset.is_alive<br/>(doc_id)?"}
    Extract["Extract doc bytes<br/>using block_read_index"]
    Skip["Skip document"]
    Yield["Yield document bytes"]
    
    IterRaw --> Setup
    Setup --> Loop
    Loop --> CheckCP
    CheckCP -->|"Yes"| NextCP
    CheckCP -->|"No"| CheckAlive
    NextCP --> CheckAlive
    CheckAlive -->|"True"| Extract
    CheckAlive -->|"False"| Skip
    Extract --> Yield
    Yield --> Loop
    Skip --> Loop
```

Sources: [src/store/reader.rs:274-349]()

### Iteration Optimization

The iterator maintains state to avoid redundant decompression [src/store/reader.rs:303-321]():

```rust
// Simplified from iter_raw
let mut checkpoint_block_iter = self.block_checkpoints();
let mut curr_checkpoint = checkpoint_block_iter.next();
let mut curr_block = curr_checkpoint
    .as_ref()
    .map(|checkpoint| self.read_block(checkpoint));

// Reuse current block until doc_id exceeds its range
if doc_id >= curr_checkpoint.as_ref().unwrap().doc_range.end {
    curr_checkpoint = checkpoint_block_iter.next();
    curr_block = // load next block
}
```

This ensures each block is decompressed exactly once during iteration.

Sources: [src/store/reader.rs:294-349](), [src/store/mod.rs:106-157]()

## Optimization: Block Stacking

During segment merges, if the source segments use the same compressor as the target, the store can use "stacking" to avoid decompression/recompression cycles.

**Stacking vs Standard Merge**

```mermaid
graph TB
    subgraph "Standard Merge"
        S1["Source StoreReader"]
        S2["Source StoreReader"]
        Decomp1["Decompress blocks"]
        Decomp2["Decompress blocks"]
        Recomp["Recompress to<br/>new blocks"]
        T1["Target StoreWriter"]
        
        S1 --> Decomp1
        S2 --> Decomp2
        Decomp1 --> Recomp
        Decomp2 --> Recomp
        Recomp --> T1
    end
    
    subgraph "Stacking Optimization"
        SS1["Source StoreReader"]
        SS2["Source StoreReader"]
        Copy["Copy compressed<br/>blocks directly"]
        Adjust["Adjust skip index"]
        TT1["Target StoreWriter"]
        
        SS1 --> Copy
        SS2 --> Copy
        Copy --> Adjust
        Adjust --> TT1
    end
```

Sources: [src/store/writer.rs:122-131]()

### Stacking Implementation

The `StoreWriter::stack` method enables this optimization [src/store/writer.rs:126-131]():

```rust
pub fn stack(&mut self, store_reader: StoreReader) -> io::Result<()> {
    // Flush current block first before stacking
    self.send_current_block_to_compressor()?;
    self.block_compressor.stack_reader(store_reader)?;
    Ok(())
}
```

**Requirements for Stacking**:
1. Source and target must use the same `Compressor` [src/store/mod.rs:289-291]()
2. Current write buffer must be flushed first
3. Skip index must be adjusted for document ID remapping

When these conditions aren't met (e.g., compressor changed), standard iteration and re-serialization is used [src/store/mod.rs:261-319]().

Sources: [src/store/writer.rs:122-131](), [src/store/store_compressor.rs]()

## Integration with Segment Serialization

The `StoreWriter` is managed by `SegmentSerializer`, which coordinates serialization of all segment components.

**SegmentSerializer Store Integration**

```mermaid
graph LR
    SS["SegmentSerializer"]
    SW["StoreWriter"]
    Settings["Index Settings"]
    Component["SegmentComponent::Store"]
    
    SS -->|"creates"| SW
    Settings -.configures.-> SW
    SW -->|"writes to"| Component
    
    subgraph "Store Configuration"
        BlockSize["docstore_blocksize<br/>(default 16384)"]
        Compressor["docstore_compression<br/>(default Lz4)"]
        DedicatedThread["docstore_compress_dedicated_thread<br/>(default true)"]
    end
    
    Settings --> BlockSize
    Settings --> Compressor
    Settings --> DedicatedThread
```

Sources: [src/indexer/segment_serializer.rs:11-17](), [src/indexer/segment_serializer.rs:23-31]()

### Initialization

The `SegmentSerializer` creates the `StoreWriter` with index-level settings [src/indexer/segment_serializer.rs:23-31]():

```rust
let store_writer = {
    let store_write = segment.open_write(SegmentComponent::Store)?;
    StoreWriter::new(
        store_write,
        settings.docstore_compression,
        settings.docstore_blocksize,
        settings.docstore_compress_dedicated_thread,
    )?
};
```

### Lifecycle

1. **Creation**: `SegmentSerializer::for_segment` initializes the writer
2. **Writing**: Document fields marked `stored` are written via `get_store_writer()`
3. **Finalization**: `SegmentSerializer::close` calls `store_writer.close()` to flush remaining blocks and write the skip index [src/indexer/segment_serializer.rs:86]()

Sources: [src/indexer/segment_serializer.rs:1-89]()

## Performance Characteristics

The document store is optimized for specific access patterns with measurable performance trade-offs.

| Operation | Complexity | Notes |
|-----------|-----------|-------|
| Sequential Write | O(1) amortized | Buffering amortizes compression cost |
| Random Read (cold) | O(log n + decompress) | Skip index seek + block decompression |
| Random Read (warm) | O(log n) | Cache hit avoids decompression |
| Sequential Read | O(n) | Each block decompressed once |
| Stacking (merge) | O(n) | Direct block copy, no decompression |

**Cache Hit Rate Impact**: With good locality (e.g., processing search results in doc ID order), cache hit rates can exceed 90%, eliminating most decompression overhead [src/store/reader.rs:464-505]().

**Block Size Trade-offs**:
- **Smaller blocks**: Lower decompression cost per document, higher index overhead
- **Larger blocks**: Better compression ratio, higher decompression cost
- **Default (16KB)**: Balanced for typical search result retrieval patterns

Sources: [src/store/mod.rs:1-30](), [src/store/reader.rs:230-246]()

## Async Support (Quickwit Feature)

When compiled with the `quickwit` feature, the store reader provides async methods for non-blocking document retrieval.

**Async Read Path**

```mermaid
flowchart TD
    GetAsync["get_async(doc_id, executor)"]
    BytesAsync["get_document_bytes_async"]
    CPLookup["block_checkpoint(doc_id)<br/>(sync)"]
    ReadAsync["read_block_async"]
    CacheCheck{"BlockCache lookup"}
    
    SliceAsync["data.slice.read_bytes_async()"]
    SpawnBlock["executor.spawn_blocking<br/>(decompress)"]
    CachePut["Put into cache"]
    Extract["get_document_bytes_from_block<br/>(sync)"]
    Deserialize["Deserialize<br/>(sync)"]
    
    GetAsync --> BytesAsync
    BytesAsync --> CPLookup
    CPLookup --> ReadAsync
    ReadAsync --> CacheCheck
    CacheCheck -->|"Hit"| Extract
    CacheCheck -->|"Miss"| SliceAsync
    SliceAsync --> SpawnBlock
    SpawnBlock --> CachePut
    CachePut --> Extract
    Extract --> Deserialize
```

Sources: [src/store/reader.rs:379-439]()

### Async Implementation Details

The async methods maintain the same caching behavior but allow the I/O and decompression to happen without blocking [src/store/reader.rs:386-413]():

```rust
async fn read_block_async(&self, checkpoint: &Checkpoint, executor: &Executor) 
    -> io::Result<Block> 
{
    if let Some(block) = self.cache.get_from_cache(checkpoint.byte_range.start) {
        return Ok(block);  // Cache hit is synchronous
    }
    
    // Async I/O
    let compressed_block = self.data
        .slice(checkpoint.byte_range.clone())
        .read_bytes_async()
        .await?;
    
    // Decompression offloaded to thread pool
    let decompressed_block = executor
        .spawn_blocking(move || decompressor.decompress(compressed_block.as_ref()))
        .await?;
    
    self.cache.put_into_cache(cache_key, decompressed_block.clone());
    Ok(decompressed_block)
}
```

Sources: [src/store/reader.rs:379-439]()

## Space Usage Reporting

The `StoreReader` tracks space usage statistics via `StoreSpaceUsage`, breaking down storage by component.

```rust
pub struct StoreSpaceUsage {
    data_num_bytes: usize,      // Compressed blocks
    index_num_bytes: usize,     // Skip index
}
```

This enables monitoring of:
- Compression effectiveness (data_num_bytes vs. uncompressed size)
- Index overhead (index_num_bytes)
- Total store footprint

Sources: [src/store/reader.rs:162-163](), [src/store/reader.rs:352-354](), [src/space_usage.rs]()

---

# Page: Inverted Index Storage

# Inverted Index Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/indexer/merger.rs](src/indexer/merger.rs)
- [src/postings/mod.rs](src/postings/mod.rs)
- [src/postings/recorder.rs](src/postings/recorder.rs)
- [src/postings/segment_postings.rs](src/postings/segment_postings.rs)
- [src/postings/serializer.rs](src/postings/serializer.rs)
- [src/postings/term_info.rs](src/postings/term_info.rs)

</details>



This page describes how tantivy stores the inverted index on disk, including the term dictionary, postings lists, and position data. The inverted index maps terms to the list of documents containing them, enabling efficient full-text search.

**Scope**: This page covers the physical storage format and serialization of inverted indexes. For the Directory abstraction that provides the underlying file I/O, see [Directory Abstraction](#8.1). For the in-memory data structures used during indexing, see [SegmentWriter and Field Processing](#3.2). For query execution using the inverted index, see [Query Execution](#5.2).

## Purpose and File Components

The inverted index is stored in three primary files per segment:

| File Extension | Purpose | Content |
|----------------|---------|---------|
| `.term` | Term Dictionary | FST-based sorted mapping of terms to `TermInfo` metadata |
| `.idx` | Postings | Block-compressed doc IDs and term frequencies |
| `.pos` | Positions | Delta-encoded term positions for phrase queries |

The serialization is coordinated by `InvertedIndexSerializer`, which opens all three files and provides a `FieldSerializer` for each indexed field.

Sources: [src/postings/serializer.rs:18-54](), [src/postings/serializer.rs:58-67]()

## Architecture Overview

```mermaid
graph TB
    subgraph "Write Path"
        IIS["InvertedIndexSerializer"]
        FS["FieldSerializer"]
        PS["PostingsSerializer"]
        PosS["PositionSerializer"]
        TDB["TermDictionaryBuilder"]
    end
    
    subgraph "File Outputs"
        TermFile[".term file<br/>FST term dictionary"]
        IdxFile[".idx file<br/>compressed postings"]
        PosFile[".pos file<br/>position data"]
    end
    
    subgraph "Data Structures"
        Block["Block[128]<br/>doc IDs + freqs"]
        SkipList["SkipSerializer<br/>block metadata"]
        BlockEncoder["BlockEncoder<br/>bitpacking/vint"]
    end
    
    IIS -->|"per field"| FS
    FS --> TDB
    FS --> PS
    FS --> PosS
    
    PS --> Block
    PS --> BlockEncoder
    PS --> SkipList
    
    TDB -->|"write"| TermFile
    PS -->|"write"| IdxFile
    PosS -->|"write"| PosFile
    
    Block --> BlockEncoder
```

Sources: [src/postings/serializer.rs:49-101](), [src/postings/serializer.rs:294-311]()

## Term Dictionary Storage

The term dictionary uses a Finite State Transducer (FST) to map term bytes to `TermInfo` structures. Terms are stored in lexicographically sorted order, which enables efficient prefix queries and range scans.

### TermInfo Structure

Each term in the dictionary maps to a `TermInfo` that contains:

```
TermInfo {
    doc_freq: u32,              // Number of documents containing term
    postings_range: Range<usize>, // Byte offset range in .idx file
    positions_range: Range<usize> // Byte offset range in .pos file
}
```

The `TermDictionaryBuilder` writes terms sequentially and must receive them in sorted order.

Sources: [src/postings/term_info.rs](), [src/postings/serializer.rs:106-111](), [src/postings/serializer.rs:152-165]()

## Postings List Storage Format

Postings lists are written to the `.idx` file using a hybrid compression scheme that adapts to the posting list length.

### Storage Strategy

```mermaid
flowchart TD
    Start["Term with N documents"]
    CheckSize{"N >= 128<br/>(COMPRESSION_BLOCK_SIZE)?"}
    
    CheckSize -->|Yes| Blocks["Divide into 128-doc blocks"]
    CheckSize -->|No| VInt["Use VInt encoding"]
    
    Blocks --> FullBlocks["Full blocks: bitpacked"]
    Blocks --> Remainder{"Remainder<br/>< 128 docs?"}
    
    Remainder -->|Yes| RemVInt["Last block: VInt encoded"]
    Remainder -->|No| Done
    
    FullBlocks --> WriteSkip["Write skip list metadata"]
    WriteSkip --> Done["Write to .idx file"]
    RemVInt --> Done
    VInt --> Done
```

Sources: [src/postings/serializer.rs:365-416](), [src/postings/serializer.rs:429-462]()

### Block-Based Compression

For terms appearing in ≥128 documents, postings are compressed in fixed-size blocks of 128 documents each.

**Block Structure:**

1. **Doc IDs**: Delta-encoded from the last doc ID in the previous block, then bitpacked
2. **Term Frequencies** (if enabled): Bitpacked without delta encoding
3. **Skip Data**: For efficient seeking within large posting lists

The `BlockEncoder` determines the optimal number of bits needed to represent all values in a block, then packs them tightly.

Sources: [src/postings/serializer.rs:365-416](), [src/postings/compression/]()

### Block Encoding Process

```mermaid
sequenceDiagram
    participant PS as PostingsSerializer
    participant Block as Block[128]
    participant BE as BlockEncoder
    participant Skip as SkipSerializer
    participant Out as .idx file
    
    loop For each doc in term
        PS->>Block: append_doc(doc_id, term_freq)
        alt Block full (128 docs)
            Block->>BE: compress_block_sorted(doc_ids)
            BE->>Out: Write bitpacked doc IDs
            Block->>BE: compress_block_unsorted(term_freqs)
            BE->>Out: Write bitpacked term freqs
            Block->>Skip: write_doc(last_doc_id, num_bits)
            Block->>Skip: write_term_freq(num_bits)
            Block->>Skip: write_blockwand_max(...)
        end
    end
    
    alt Incomplete block
        Block->>BE: compress_vint_sorted(doc_ids)
        BE->>Out: Write VInt-encoded doc IDs
        Block->>BE: compress_vint_unsorted(term_freqs)
        BE->>Out: Write VInt-encoded term freqs
    end
    
    alt doc_freq >= 128
        Skip->>Out: Write skip list header
    end
```

Sources: [src/postings/serializer.rs:365-416](), [src/postings/serializer.rs:418-423](), [src/postings/serializer.rs:429-462]()

### VInt Encoding for Small Lists

For terms with fewer than 128 documents, or for the remainder after full blocks, tantivy uses Variable Integer (VInt) encoding. This avoids the overhead of skip lists for short posting lists.

Sources: [src/postings/serializer.rs:437-450]()

## Skip Lists

Skip lists enable efficient seeking within large posting lists without scanning every document. They store metadata about each 128-document block.

### Skip List Data Per Block

| Field | Type | Purpose |
|-------|------|---------|
| `last_doc_id` | VInt | Highest doc ID in block |
| `doc_num_bits` | u8 | Bits per doc ID in bitpacking |
| `tf_num_bits` | u8 | Bits per term frequency (if freqs enabled) |
| `tf_sum` | VInt | Sum of term freqs in block (for position navigation) |
| `fieldnorm_id` | u8 | Field norm ID for max BM25 score in block |
| `max_term_freq` | u32 | Term freq for max BM25 score in block |

The skip list is written at the beginning of the postings data when `doc_freq >= COMPRESSION_BLOCK_SIZE`. The length of the skip data is written as a VInt, followed by the skip data itself.

**Block WAND Support**: The `fieldnorm_id` and `max_term_freq` fields enable Block-level WAND optimization, storing the maximum possible BM25 score contribution from any document in the block. This allows query execution to skip entire blocks that cannot contribute to top-K results.

Sources: [src/postings/serializer.rs:365-416](), [src/postings/serializer.rs:452-456](), [src/postings/skip.rs]()

## Position Storage

Term positions are stored separately in the `.pos` file to optimize memory usage. Positions are only loaded when needed (e.g., for phrase queries).

### Position Encoding

Positions are delta-encoded within each document:
- Original positions: `[2, 3, 17]`
- Encoded as deltas: `[2, 1, 14]`

The `PositionSerializer` writes these delta-encoded positions sequentially for all documents containing the term.

### Position File Layout

```
.pos file format:
┌─────────────────────────────┐
│ Term 1, Doc 1: [pos deltas] │
│ Term 1, Doc 2: [pos deltas] │
│ ...                         │
│ Term 1, Doc N: [pos deltas] │
├─────────────────────────────┤
│ Term 2, Doc 1: [pos deltas] │
│ ...                         │
└─────────────────────────────┘
```

The `TermInfo.positions_range` stores the byte offset range for each term's position data. Within that range, the skip list's `tf_sum` field helps navigate to specific documents by tracking cumulative term frequencies.

Sources: [src/postings/serializer.rs:202-206](), [src/postings/serializer.rs:222-226](), [src/positions/]()

## Serialization API

### InvertedIndexSerializer

The top-level serializer manages the three output files and delegates field-level serialization.

**Usage Pattern:**
```
1. InvertedIndexSerializer::open(segment)
2. For each field:
   a. serializer.new_field(field, total_num_tokens, fieldnorms)
   b. For each term (in sorted order):
      i.   field_serializer.new_term(term_bytes, doc_freq, has_freq)
      ii.  For each doc:
           field_serializer.write_doc(doc_id, term_freq, positions)
      iii. field_serializer.close_term()
   c. field_serializer.close()
3. serializer.close()
```

Sources: [src/postings/serializer.rs:27-48](), [src/postings/serializer.rs:56-101]()

### FieldSerializer

Coordinates serialization of a single field's inverted index. It manages:
- `TermDictionaryBuilder` for `.term` file
- `PostingsSerializer` for `.idx` file
- `PositionSerializer` for `.pos` file (optional)

The serializer tracks the current `TermInfo` and updates byte offsets as data is written.

Sources: [src/postings/serializer.rs:103-244]()

### PostingsSerializer

Handles the actual compression and serialization of posting lists:

```mermaid
graph TB
    subgraph "PostingsSerializer State"
        Block["Current Block<br/>(max 128 docs)"]
        LastDoc["last_doc_id_encoded<br/>(for delta encoding)"]
        SkipBuf["SkipSerializer<br/>(metadata buffer)"]
        PostBuf["postings_write<br/>(data buffer)"]
    end
    
    WriteDoc["write_doc(doc_id, term_freq)"]
    
    WriteDoc --> Append["Block.append_doc()"]
    
    Append --> CheckFull{"Block full?"}
    CheckFull -->|Yes| Compress["write_block()"]
    CheckFull -->|No| Wait["Continue"]
    
    Compress --> DeltaEncode["Delta encode doc IDs"]
    DeltaEncode --> Bitpack["Bitpack to PostBuf"]
    Bitpack --> UpdateSkip["Update SkipBuf metadata"]
    UpdateSkip --> ClearBlock["Block.clear()"]
```

Sources: [src/postings/serializer.rs:294-478]()

## Reading the Inverted Index

### SegmentPostings

The `SegmentPostings` structure provides read access to posting lists:

```mermaid
graph LR
    subgraph "Read Components"
        SP["SegmentPostings"]
        BSP["BlockSegmentPostings<br/>(block cursor)"]
        PR["PositionReader<br/>(optional)"]
    end
    
    subgraph "Data Flow"
        IdxSlice[".idx FileSlice"]
        PosSlice[".pos FileSlice"]
    end
    
    IdxSlice --> BSP
    PosSlice --> PR
    BSP --> SP
    PR --> SP
    
    SP -->|advance| NextDoc["Next doc in block"]
    SP -->|seek| SkipSeek["Use skip list"]
    SP -->|positions| ReadPos["Read from PositionReader"]
```

**Key Methods:**
- `advance()`: Move to next document (within or across blocks)
- `seek(target)`: Skip to target doc ID using skip list
- `doc()`: Current document ID
- `term_freq()`: Term frequency in current document
- `positions(output)`: Decode positions for current document

Sources: [src/postings/segment_postings.rs:16-248]()

### Seeking Within Posting Lists

The `seek()` operation uses skip lists for efficient jumping:

1. If target is in current block: linear scan within block
2. Otherwise: use skip list to find the block containing target
3. Load and decompress that block
4. Linear scan within the block to target

This provides O(log N + 128) seek performance for posting lists with N documents.

Sources: [src/postings/segment_postings.rs:172-184](), [src/postings/block_segment_postings.rs]()

## Merging Inverted Indexes

During segment merging, posting lists from multiple segments are merged together. The `IndexMerger` coordinates this process.

### Merge Process for Postings

```mermaid
sequenceDiagram
    participant Merger as IndexMerger
    participant TM as TermMerger
    participant Readers as SegmentReaders
    participant Serializer as FieldSerializer
    
    Merger->>TM: Create with term streams
    
    loop While terms remain
        TM->>TM: merged_terms.advance()
        TM->>Readers: Get posting lists for term
        
        loop For each segment with term
            Readers->>Readers: Apply alive_bitset filter
            Readers->>Readers: Remap doc IDs
        end
        
        Readers->>Serializer: new_term(term_bytes, total_doc_freq)
        
        loop For each doc (sorted)
            Readers->>Serializer: write_doc(new_doc_id, term_freq, positions)
        end
        
        Serializer->>Serializer: close_term()
    end
```

**Key Steps:**
1. `TermMerger` iterates through terms in sorted order across all segments
2. For each term, retrieve posting lists from all segments containing it
3. Skip deleted documents using `alive_bitset`
4. Remap document IDs from segment-local to merged segment IDs
5. Merge-sort documents by remapped ID
6. Write to new segment's inverted index

The merger recomputes position deltas and handles segments where term frequencies may differ (e.g., JSON fields with mixed value types).

Sources: [src/indexer/merger.rs:286-466](), [src/termdict/]()

### Document ID Remapping

During merging, document IDs must be remapped because segments are stacked or shuffled:

**Stacked Merging** (no deletes):
- Segment 0 docs: `[0, max_doc_0)`
- Segment 1 docs: `[max_doc_0, max_doc_0 + max_doc_1)`
- Segment 2 docs: `[max_doc_0 + max_doc_1, max_doc_0 + max_doc_1 + max_doc_2)`

**Shuffled Merging** (with deletes):
- Documents are remapped based on `SegmentDocIdMapping.new_doc_id_to_old_doc_addr`
- Deleted docs are skipped entirely

The merge process builds a `merged_doc_id_map` that translates old segment-local doc IDs to new merged segment doc IDs.

Sources: [src/indexer/merger.rs:317-329](), [src/indexer/doc_id_mapping.rs]()

## Index Record Options

The amount of data stored in the inverted index depends on the `IndexRecordOption` setting:

| Option | Doc IDs | Term Freqs | Positions |
|--------|---------|------------|-----------|
| `Basic` | ✓ | ✗ | ✗ |
| `WithFreqs` | ✓ | ✓ | ✗ |
| `WithFreqsAndPositions` | ✓ | ✓ | ✓ |

This is configured per-field in the schema and affects:
- Storage size (positions can be large)
- Query capabilities (phrase queries require positions)
- BM25 scoring (requires term frequencies)

Sources: [src/postings/serializer.rs:123-141](), [src/schema/index_record_option.rs]()

## File Format Summary

### .idx File Structure

```
┌──────────────────────────────────┐
│ Total num tokens (u64)           │ ← Per field
├──────────────────────────────────┤
│ Term 1:                          │
│   [Skip list length (VInt)]      │ ← If doc_freq >= 128
│   [Skip list data]               │
│   [Block 0: bitpacked doc IDs]   │
│   [Block 0: bitpacked term freqs]│
│   [Block 1: ...]                 │
│   [Remainder: VInt-encoded]      │
├──────────────────────────────────┤
│ Term 2:                          │
│   ...                            │
└──────────────────────────────────┘
```

### .term File Structure

The `.term` file is an FST (Finite State Transducer) that maps term bytes to serialized `TermInfo` values. The FST provides:
- Compressed storage of the term dictionary
- O(term length) term lookup
- Efficient prefix iteration
- Range scans

### .pos File Structure

The `.pos` file is a simple sequence of delta-encoded position arrays, one per document per term. The `TermInfo.positions_range` provides the byte offset range for each term.

Sources: [src/postings/serializer.rs:18-23](), [src/termdict/]()