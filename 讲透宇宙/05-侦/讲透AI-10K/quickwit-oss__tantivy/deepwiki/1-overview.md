<!-- source: DeepWiki mcp.deepwiki.com · repo quickwit-oss/tantivy · page 1 Overview · fetched 2026-11-19 -->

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

