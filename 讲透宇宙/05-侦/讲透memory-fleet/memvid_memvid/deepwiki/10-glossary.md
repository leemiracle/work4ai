<!-- source: DeepWiki mcp.deepwiki.com · repo memvid/memvid · page 10 Glossary · fetched 2026-11-19 -->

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