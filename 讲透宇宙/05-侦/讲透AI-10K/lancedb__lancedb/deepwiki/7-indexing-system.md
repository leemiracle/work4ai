<!-- source: DeepWiki mcp.deepwiki.com · repo lancedb/lancedb · page 7 Indexing System · fetched 2026-11-19 -->

# Indexing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nodejs/lancedb/indices.ts](nodejs/lancedb/indices.ts)
- [nodejs/src/index.rs](nodejs/src/index.rs)
- [python/python/lancedb/index.py](python/python/lancedb/index.py)
- [python/python/lancedb/types.py](python/python/lancedb/types.py)
- [python/python/tests/test_index.py](python/python/tests/test_index.py)
- [python/src/index.rs](python/src/index.rs)
- [rust/lancedb/src/index.rs](rust/lancedb/src/index.rs)
- [rust/lancedb/src/index/vector.rs](rust/lancedb/src/index/vector.rs)
- [rust/lancedb/src/table/create_index.rs](rust/lancedb/src/table/create_index.rs)

</details>



## Purpose and Scope

This document describes the indexing system in LanceDB, including index types, creation mechanisms, configuration, and management. The indexing system provides accelerated data access for vector similarity search, scalar filtering, and full-text search operations.

For information about using indices in queries, see [Query and Search System](#6). For details on specific index types and their parameters, see [Index Types and Architecture](#7.1), [Vector Indexes](#7.2), [Scalar Indexes](#7.3), and [Index Creation and Management](#7.4).

Sources: [rust/lancedb/src/index.rs:1-208]()

---

## Architecture Overview

The indexing system is organized around three primary index categories: **vector indices** for approximate nearest neighbor (ANN) search, **scalar indices** for filtering operations, and **full-text search (FTS) indices** for text queries. All indices are managed through a unified builder pattern and configuration system.

### Index System Components

```mermaid
graph TB
    subgraph "Index API Layer"
        IndexBuilder["IndexBuilder"]
        IndexEnum["Index enum"]
        IndexConfig["IndexConfig"]
    end
    
    subgraph "Vector Index Types"
        IvfFlat["IvfFlatIndexBuilder"]
        IvfPq["IvfPqIndexBuilder"]
        IvfSq["IvfSqIndexBuilder"]
        IvfRq["IvfRqIndexBuilder"]
        IvfHnswPq["IvfHnswPqIndexBuilder"]
        IvfHnswSq["IvfHnswSqIndexBuilder"]
        IvfHnswFlat["IvfHnswFlatIndexBuilder"]
    end
    
    subgraph "Scalar Index Types"
        BTree["BTreeIndexBuilder"]
        Bitmap["BitmapIndexBuilder"]
        LabelList["LabelListIndexBuilder"]
        Fm["FmIndexBuilder"]
    end
    
    subgraph "Text Index Types"
        FTS["FtsIndexBuilder"]
    end
    
    subgraph "Table Interface"
        BaseTable["BaseTable trait"]
        NativeTable["NativeTable"]
        CreateIndex["create_index()"]
    end
    
    IndexEnum --> IvfFlat
    IndexEnum --> IvfPq
    IndexEnum --> IvfSq
    IndexEnum --> IvfRq
    IndexEnum --> IvfHnswPq
    IndexEnum --> IvfHnswSq
    IndexEnum --> IvfHnswFlat
    IndexEnum --> BTree
    IndexEnum --> Bitmap
    IndexEnum --> LabelList
    IndexEnum --> Fm
    IndexEnum --> FTS
    
    IndexBuilder --> IndexEnum
    IndexBuilder --> BaseTable
    BaseTable --> CreateIndex
    NativeTable --"implements"--> BaseTable
    
    CreateIndex -.->|resolves| PreparedIndex["PreparedIndex (Tuple)"]
```

Sources: [rust/lancedb/src/index.rs:27-102](), [rust/lancedb/src/index.rs:187-195](), [rust/lancedb/src/table/create_index.rs:25-32](), [rust/lancedb/src/index/vector.rs:169-230]()

---

## Index Enum and Type System

The `Index` enum in [rust/lancedb/src/index.rs:29-102]() defines all supported index types. This enum wraps the specific builder types for each index variant:

| Index Variant | Builder Type | Use Case |
|--------------|--------------|----------|
| `Auto` | N/A | Automatic index type selection based on data type |
| `BTree` | `BTreeIndexBuilder` | Sorted scalar columns with high cardinality [rust/lancedb/src/index.rs:39]() |
| `Bitmap` | `BitmapIndexBuilder` | Low-cardinality scalar columns [rust/lancedb/src/index.rs:45]() |
| `LabelList` | `LabelListIndexBuilder` | List columns with array containment queries [rust/lancedb/src/index.rs:50]() |
| `Fm` | `FmIndexBuilder` | Substring search on raw bytes [rust/lancedb/src/index.rs:55]() |
| `FTS` | `FtsIndexBuilder` | Full-text search (BM25) on string columns [rust/lancedb/src/index.rs:77]() |
| `IvfFlat` | `IvfFlatIndexBuilder` | Uncompressed vector partitioning [rust/lancedb/src/index.rs:80]() |
| `IvfPq` | `IvfPqIndexBuilder` | Product quantization vector compression [rust/lancedb/src/index.rs:83]() |
| `IvfSq` | `IvfSqIndexBuilder` | Scalar quantization vector compression [rust/lancedb/src/index.rs:86]() |
| `IvfRq` | `IvfRqIndexBuilder` | Residual quantization vector compression [rust/lancedb/src/index.rs:89]() |
| `IvfHnswPq` | `IvfHnswPqIndexBuilder` | HNSW graph with product quantization [rust/lancedb/src/index.rs:93]() |
| `IvfHnswSq` | `IvfHnswSqIndexBuilder` | HNSW graph with scalar quantization [rust/lancedb/src/index.rs:97]() |
| `IvfHnswFlat` | `IvfHnswFlatIndexBuilder`| HNSW graph with raw vectors (high recall) [rust/lancedb/src/index.rs:101]() |

Sources: [rust/lancedb/src/index.rs:29-102]()

---

## IndexBuilder Pattern

The `IndexBuilder` struct in [rust/lancedb/src/index.rs:187-208]() implements a fluent builder pattern for index creation. It accumulates configuration options before executing the operation via the `BaseTable` trait.

```mermaid
graph LR
    User["User Code"] --> CreateIndex["table.create_index(cols, index)"]
    CreateIndex --> IndexBuilder["IndexBuilder::new()"]
    IndexBuilder --> Replace["replace(bool)"]
    Replace --> Name["name(String)"]
    Name --> Train["train(bool)"]
    Train --> Execute["execute()"]
    Execute --> Prepare["NativeTable::prepare_index()"]
    Prepare --> Build["NativeTable::build_index()"]
    Build --> LanceDataset["lance::Dataset::create_index()"]
```

**IndexBuilder Configuration Options:**

- **`columns: Vec<String>`**: The columns to index. Currently, multi-column indices are not supported [rust/lancedb/src/table/create_index.rs:117-121]().
- **`index: Index`**: The index variant and its builder configuration [rust/lancedb/src/index.rs:189]().
- **`replace: bool`**: Whether to replace an existing index (default: `true`) [rust/lancedb/src/index.rs:191]().
- **`train: bool`**: Whether to train with existing data (default: `true`) [rust/lancedb/src/index.rs:193]().
- **`name: Option<String>`**: Custom index name [rust/lancedb/src/index.rs:194]().

Example usage from [rust/lancedb/src/index.rs:119-124]():

```rust
table
    .create_index(&["vector"], Index::IvfPq(IvfPqIndexBuilder::default()))
    .execute()
    .await?;
```

Sources: [rust/lancedb/src/index.rs:187-208](), [rust/lancedb/src/table/create_index.rs:113-150]()

---

## Vector Index Infrastructure

Vector indices use a shared infrastructure of parameters defined in [rust/lancedb/src/index/vector.rs]():

### Distance Type Configuration
All vector indices support distance type configuration (e.g., `L2`, `Cosine`, `Dot`) via shared setters [rust/lancedb/src/index/vector.rs:42-59]().

### IVF Parameters
Indices using Inverted File (IVF) partitioning share common parameters [rust/lancedb/src/index/vector.rs:61-119]():
- **`num_partitions`**: Number of IVF clusters (default: `sqrt(num_rows)`).
- **`sample_rate`**: Training vectors per partition (default: 256).
- **`max_iterations`**: K-means convergence limit (default: 50).

### Quantization and HNSW
- **Quantization**: `PQ` (Product) and `RQ` (Residual) use `num_sub_vectors` and `num_bits` to control compression [rust/lancedb/src/index/vector.rs:121-144]().
- **HNSW**: Configures graph connectivity via `num_edges` (m) and `ef_construction` [rust/lancedb/src/index/vector.rs:146-167]().

Sources: [rust/lancedb/src/index/vector.rs:42-167]()

---

## Language Bindings

### Python Index Bindings
Python exposes index configuration through dataclasses like `BTree`, `IvfPq`, and `FTS` in [python/python/lancedb/index.py:34-210](). The Rust FFI layer in [python/src/index.rs:36-167]() extracts these Python objects and maps them to the core `LanceDbIndex` enum.

### Node.js Index Bindings
Node.js uses TypeScript interfaces (e.g., `IvfPqOptions`) in [nodejs/lancedb/indices.ts:9-113](). The NAPI bridge in [nodejs/src/index.rs:98-273]() provides factory methods that construct the corresponding Rust index builders.

Sources: [python/python/lancedb/index.py:1-210](), [python/src/index.rs:36-167](), [nodejs/lancedb/indices.ts:1-113](), [nodejs/src/index.rs:98-273]()

---

## Index Operations Flow

The internal implementation for `NativeTable` involves a two-step process: `prepare_index` and `build_index`.

```mermaid
sequenceDiagram
    participant User
    participant Table as "NativeTable"
    participant Prep as "prepare_index"
    participant Build as "build_index"
    participant Lance as "lance-index"
    
    User->>Table: create_index().execute()
    Table->>Prep: resolve field & params
    Prep->>Table: PreparedIndex (Column, Params, Type)
    Table->>Build: invoke lance builder
    Build->>Lance: create_index_builder()
    Lance->>Lance: Training & Quantization
    Lance-->>Build: new Dataset version
    Build-->>User: Success
```

Sources: [rust/lancedb/src/table/create_index.rs:113-150](), [python/python/tests/test_index.py:87-118]()

---

