<!-- source: DeepWiki mcp.deepwiki.com · repo lancedb/lancedb · page 11 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [java/pom.xml](java/pom.xml)
- [nodejs/lancedb/indices.ts](nodejs/lancedb/indices.ts)
- [nodejs/lancedb/query.ts](nodejs/lancedb/query.ts)
- [nodejs/package-lock.json](nodejs/package-lock.json)
- [nodejs/src/index.rs](nodejs/src/index.rs)
- [nodejs/src/query.rs](nodejs/src/query.rs)
- [python/Cargo.toml](python/Cargo.toml)
- [python/python/lancedb/_lancedb.pyi](python/python/lancedb/_lancedb.pyi)
- [python/python/lancedb/index.py](python/python/lancedb/index.py)
- [python/python/lancedb/query.py](python/python/lancedb/query.py)
- [python/python/lancedb/remote/table.py](python/python/lancedb/remote/table.py)
- [python/python/lancedb/table.py](python/python/lancedb/table.py)
- [python/python/lancedb/types.py](python/python/lancedb/types.py)
- [python/python/tests/test_fts.py](python/python/tests/test_fts.py)
- [python/python/tests/test_hybrid_query.py](python/python/tests/test_hybrid_query.py)
- [python/python/tests/test_index.py](python/python/tests/test_index.py)
- [python/python/tests/test_query.py](python/python/tests/test_query.py)
- [python/python/tests/test_table.py](python/python/tests/test_table.py)
- [python/src/index.rs](python/src/index.rs)
- [python/src/query.rs](python/src/query.rs)
- [python/src/table.rs](python/src/table.rs)
- [rust/lancedb/src/connection.rs](rust/lancedb/src/connection.rs)
- [rust/lancedb/src/database.rs](rust/lancedb/src/database.rs)
- [rust/lancedb/src/database/listing.rs](rust/lancedb/src/database/listing.rs)
- [rust/lancedb/src/database/namespace.rs](rust/lancedb/src/database/namespace.rs)
- [rust/lancedb/src/index.rs](rust/lancedb/src/index.rs)
- [rust/lancedb/src/index/vector.rs](rust/lancedb/src/index/vector.rs)
- [rust/lancedb/src/query.rs](rust/lancedb/src/query.rs)
- [rust/lancedb/src/remote.rs](rust/lancedb/src/remote.rs)
- [rust/lancedb/src/remote/db.rs](rust/lancedb/src/remote/db.rs)
- [rust/lancedb/src/remote/table.rs](rust/lancedb/src/remote/table.rs)
- [rust/lancedb/src/table.rs](rust/lancedb/src/table.rs)

</details>



This glossary defines technical terms, domain-specific jargon, and codebase-specific abstractions used within the LanceDB project. It serves as a reference for onboarding engineers to understand the underlying implementation of the multimodal AI lakehouse.

## Core Concepts & Data Structures

### Lance Format
The underlying columnar data format designed for high-performance machine learning workloads and random access. It is the storage foundation for LanceDB, managed via the `lance` and `lance-file` crates.
*   **Implementation**: Defined in the external `lance` repository, integrated via `workspace.dependencies` [Cargo.toml:16-29]().
*   **Data Flow**: Data is written to disk using `lance::dataset::WriteParams` [rust/lancedb/src/table.rs:22-22]().

### RecordBatch
An Apache Arrow structure representing a horizontal slice of a table (a chunk of rows). It is the primary unit of data movement between Rust core and the language SDKs.
*   **Implementation**: `arrow_array::RecordBatch` [rust/lancedb/src/table.rs:7-7]().
*   **FFI Usage**: Passed through the C Data Interface in Java [java/pom.xml:81-84]() or converted via PyO3 in Python [python/Cargo.toml:29-29]().

### Table Abstraction
The logical representation of a collection of data. In the Rust core, this is managed via traits and implementations that distinguish between local and remote storage.
*   **NativeTable**: A table stored on a local filesystem or object store (S3/GCS/Azure). Managed by `lance::dataset::Dataset` via `DatasetConsistencyWrapper` [rust/lancedb/src/table/dataset.rs:26-30]().
*   **RemoteTable**: A table hosted on a managed LanceDB service, accessed via REST API [rust/lancedb/src/remote/table.rs:71-80]().
*   **Implementation**: `rust/lancedb/src/table.rs` [rust/lancedb/src/table.rs:177-181]().

---

## Natural Language to Code Mapping

### Search Execution Flow
The following diagram maps high-level search concepts to the specific classes and traits that handle them in the Rust core and Python bindings.

Title: Search Logic Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Find similar vectors'"]
        B["'Filter by metadata'"]
        C["'Full Text Search'"]
    end

    subgraph "Code Entity Space (Rust & Python)"
        A --> VQ["VectorQuery (rust/lancedb/src/query.rs)"]
        B --> EX["datafusion_expr::Expr"]
        C --> FTS["MatchQuery (rust/lancedb/src/table/query.rs)"]
        
        VQ --> PVQ["LanceVectorQueryBuilder (python/python/lancedb/query.py)"]
        FTS --> PFTS["LanceFtsQueryBuilder (python/python/lancedb/query.py)"]
        EX --> PEX["Expr (python/python/lancedb/expr.py)"]
    end

    subgraph "Execution Layer"
        PVQ --> DF["DataFusion ExecutionPlan"]
        PFTS --> DF
        DF --> RB["RecordBatchStream (rust/lancedb/src/table.rs)"]
    end
```
Sources: [rust/lancedb/src/query.rs:60-60](), [rust/lancedb/src/table/query.rs:29-29](), [python/python/lancedb/query.py:89-89](), [python/python/lancedb/expr.py:1-50]()

### Table Management Mapping
Mapping of user actions to the internal Table and Database management entities.

Title: Table Management Entities
```mermaid
graph LR
    subgraph "User API"
        U["db.create_table()"]
        T["table.add()"]
    end

    subgraph "Rust Core Entities"
        U --> DB["Database Trait (rust/lancedb/src/database.rs)"]
        DB --> LDB["ListingDatabase (rust/lancedb/src/database/listing.rs)"]
        DB --> RDB["RemoteDatabase (rust/lancedb/src/remote/db.rs)"]
        
        T --> ATB["AddDataBuilder (rust/lancedb/src/table.rs)"]
        ATB --> DCW["DatasetConsistencyWrapper (rust/lancedb/src/table/dataset.rs)"]
    end

    subgraph "Storage Layer"
        LDB --> OS["object_store::ObjectStore"]
        DCW --> LDT["lance::dataset::Dataset"]
    end
```
Sources: [rust/lancedb/src/database.rs:25-28](), [rust/lancedb/src/table.rs:89-89](), [rust/lancedb/src/table/dataset.rs:26-26]()

---

## Indexing Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **IVF-PQ** | Inverted File Index with Product Quantization. Clusters vectors and compresses them. | `IvfPq` [python/python/lancedb/index.py:63-63]() |
| **HNSW** | Hierarchical Navigable Small Worlds. A graph-based index for fast vector similarity search. | `HnswPq` [python/python/lancedb/index.py:69-69]() |
| **Refine Factor** | An optional step in ANN search where more results are fetched and re-ranked using full-precision vectors. | `Query` [rust/lancedb/src/query.rs:60-60]() |
| **Scalar Index** | Indexes for non-vector data types (B-Tree, Bitmap, LabelList) used to speed up `WHERE` clauses. | `BTree`, `Bitmap`, `LabelList` [python/python/lancedb/index.py:61-67]() |

---

## System Abbreviations

*   **FFI (Foreign Function Interface)**: The mechanism used to expose Rust functionality to Python (via `PyO3`) and Node.js (via `NAPI-RS`).
    *   Python: `lancedb-python` crate [python/Cargo.toml:2-2]()
    *   Node.js: `@lancedb/lancedb` package [nodejs/package-lock.json:2-2]()
*   **ANN (Approximate Nearest Neighbor)**: The category of algorithms (like IVF-PQ) used to search high-dimensional vector spaces.
*   **FTS (Full-Text Search)**: Keyword-based search implemented using the Tantivy engine integrated into Lance.
    *   Implementation: `LanceFtsQueryBuilder` [python/python/lancedb/query.py:86-86]()
*   **RRF (Reciprocal Rank Fusion)**: An algorithm used in Hybrid Search to merge rankings from vector search and FTS.
    *   Implementation: `RRFReranker` [python/python/lancedb/rerankers/rrf.py:42-42]()

## Domain Concepts

### Embedding Function
A function that transforms unstructured data (text, images) into a vector (embedding). LanceDB provides a registry to manage these automatically during ingestion and query.
*   **Registry**: `EmbeddingFunctionRegistry` [python/python/lancedb/embeddings.py:59-59]().
*   **Config**: `EmbeddingDefinition` [rust/lancedb/src/table.rs:54-54]().

### Reranker
A secondary model or algorithm applied to the results of a search to improve precision.
*   **Base Class**: `Reranker` [python/python/lancedb/rerankers/base.py:41-41]().
*   **Implementation**: `RRFReranker` [python/python/lancedb/rerankers/rrf.py:42-42]().

### Compaction
The process of merging small data files into larger ones to optimize read performance and clean up deleted fragments.
*   **Options**: `CompactionOptions` [rust/lancedb/src/table.rs:104-104]().
*   **Stats**: `CompactionStats` [python/python/lancedb/table.py:176-176]().

Sources: [rust/lancedb/src/table.rs:1-111](), [python/python/lancedb/table.py:1-200](), [python/python/lancedb/query.py:1-100](), [Cargo.toml:1-60]()