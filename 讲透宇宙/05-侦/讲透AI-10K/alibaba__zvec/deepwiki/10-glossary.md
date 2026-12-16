<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/zvec · page 10 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/tests/test_embedding.py](python/tests/test_embedding.py)
- [python/tests/test_params.py](python/tests/test_params.py)
- [python/tests/test_schema.py](python/tests/test_schema.py)
- [python/zvec/model/param/__init__.pyi](python/zvec/model/param/__init__.pyi)
- [src/binding/python/model/param/python_param.cc](src/binding/python/model/param/python_param.cc)
- [src/core/algorithm/flat_sparse/flat_sparse_streamer.cc](src/core/algorithm/flat_sparse/flat_sparse_streamer.cc)
- [src/core/algorithm/flat_sparse/flat_sparse_utility.h](src/core/algorithm/flat_sparse/flat_sparse_utility.h)
- [src/core/algorithm/hnsw_sparse/hnsw_sparse_builder_entity.cc](src/core/algorithm/hnsw_sparse/hnsw_sparse_builder_entity.cc)
- [src/core/interface/index.cc](src/core/interface/index.cc)
- [src/core/interface/index_param.cc](src/core/interface/index_param.cc)
- [src/db/collection.cc](src/db/collection.cc)
- [src/db/common/constants.h](src/db/common/constants.h)
- [src/db/index/column/vector_column/engine_helper.hpp](src/db/index/column/vector_column/engine_helper.hpp)
- [src/db/index/common/delete_store.h](src/db/index/common/delete_store.h)
- [src/db/index/common/schema.cc](src/db/index/common/schema.cc)
- [src/db/index/common/type_helper.h](src/db/index/common/type_helper.h)
- [src/db/index/segment/segment.cc](src/db/index/segment/segment.cc)
- [src/db/index/segment/segment.h](src/db/index/segment/segment.h)
- [src/db/index/storage/memory_forward_store.cc](src/db/index/storage/memory_forward_store.cc)
- [src/db/index/storage/memory_forward_store.h](src/db/index/storage/memory_forward_store.h)
- [src/db/sqlengine/planner/doc_filter.cc](src/db/sqlengine/planner/doc_filter.cc)
- [src/include/zvec/core/interface/index_param.h](src/include/zvec/core/interface/index_param.h)
- [src/include/zvec/core/interface/index_param_builders.h](src/include/zvec/core/interface/index_param_builders.h)
- [src/include/zvec/db/index_params.h](src/include/zvec/db/index_params.h)
- [tests/core/interface/index_interface_test.cc](tests/core/interface/index_interface_test.cc)
- [tests/db/collection_test.cc](tests/db/collection_test.cc)
- [tests/db/concurrent_read_test.cc](tests/db/concurrent_read_test.cc)
- [tests/db/index/common/schema_test.cc](tests/db/index/common/schema_test.cc)
- [tests/db/index/storage/mem_store_test.cc](tests/db/index/storage/mem_store_test.cc)
- [tests/db/sqlengine/mock_segment.h](tests/db/sqlengine/mock_segment.h)

</details>



This page provides definitions and technical context for the domain-specific terminology, core classes, abbreviations, and architectural concepts used within the `zvec` codebase.

## System Architecture Overview

The following diagram maps high-level conceptual terms to their primary implementation entities in the C++, Python, and C layers.

### Natural Language to Code Entity Mapping

```mermaid
graph TD
    subgraph "Conceptual_Space"
        A["Collection"]
        B["Segment"]
        C["Vector_Index"]
        D["Scalar_Index_/_FTS"]
        E["Quantization"]
        F["Document"]
    end

    subgraph "Code_Entity_Space_(C++)"
        A1["CollectionImpl"]
        B1["SegmentImpl"]
        C1["HnswStreamer_/_IVFBuilder_/_VamanaStreamer"]
        D1["InvertedColumnIndexer_/_FtsColumnIndexer"]
        E1["RaBitQ_/_FP16_/_INT8_/_INT4"]
        F1["Doc"]
    end

    subgraph "Code_Entity_Space_(Python/C)"
        A2["zvec.Collection"]
        F2["zvec.Doc"]
        A3["zvec_collection_t"]
        F3["zvec_doc_t"]
    end

    A <--> A1
    A1 <--> A2
    A1 <--> A3
    B <--> B1
    C <--> C1
    D <--> D1
    E <--> E1
    F <--> F1
    F1 <--> F2
    F1 <--> F3
    B1 --- F1
```
Sources: [src/db/collection.cc:70-80](), [src/db/index/segment/segment.cc:80-110]()

---

## Core Definitions and Classes

### Collection
The top-level logical container for data in `zvec`. It is defined by a `CollectionSchema` and manages multiple **Segments**. It provides the primary interface for DML and DQL operations.
*   **Implementation**: `CollectionImpl` [src/db/collection.cc:70-80]() (C++).
*   **Lifecycle**: Operations include `insert` [src/db/collection.cc:119-120](), `query` [src/db/collection.cc:129-131](), and `flush` [src/db/collection.cc:89]().
*   **Storage**: Persisted to a directory path provided during creation [src/db/collection.cc:74-75]().

Sources: [src/db/collection.cc:70-131]()

### Segment
A horizontal partition of a Collection. `zvec` uses a segmented architecture where data is written to segments that can be later merged or compacted via `optimize`.
*   **Implementation**: `SegmentImpl` [src/db/index/segment/segment.cc:80-110]() (C++).
*   **Management**: Handled via segment managers and versioning controls.

Sources: [src/db/index/segment/segment.cc:80-110]()

### IDMap
A mapping component that translates logical document keys or internal sequence assignments to physical storage addresses within segments.
*   **Implementation**: `IDMap` [src/db/collection.cc:47]() interface.

Sources: [src/db/collection.cc:47]()

### DeleteStore
A component responsible for tracking deleted documents within a segment using bitmap or roaring structures to filter out dropped records during scans and vector searches.
*   **Implementation**: `DeleteStore` [src/db/collection.cc:46]() interface.

Sources: [src/db/collection.cc:46]()

### IndexMeta
A metadata structure that describes the properties of an index, such as its data type, dimension, and metric type. It is crucial for the `zvec_core` layer to correctly initialize and manage index instances.
*   **Implementation**: `core::IndexMeta` [src/include/zvec/core/interface/index_param.h:59]() (aliased as `IndexMeta`).
*   **Usage**: Used by `Index::ParseMetricName` [src/core/interface/index.cc:91-129]() and `Index::CreateAndInitMetric` [src/core/interface/index.cc:131-150]() to configure metrics.

Sources: [src/include/zvec/core/interface/index_param.h:59-62](), [src/core/interface/index.cc:91-150]()

### Streamer
An abstraction in the `zvec_core` layer responsible for providing data access streams to index builders and searchers.
*   **Implementation**: `core::IndexStreamer` [src/core/interface/index.cc:83-85]().
*   **Usage**: `Index::index_searcher()` [src/core/interface/index.cc:83-85]() returns a streamer instance.

Sources: [src/core/interface/index.cc:81-89]()

### Reformer
A component that transforms vector data, often as part of a pre-processing or quantization pipeline (such as rotation or normalization), to improve search efficiency or reduce error.
*   **Implementation**: Initialized via `Index::CreateAndInitConverterReformer` [src/core/interface/index.cc:153-209]().

Sources: [src/core/interface/index.cc:153-209]()

### Converter
A component responsible for converting vector data between different formats or data types (e.g., FP32 to FP16, INT8, or quantized representations) during index ingestion or search.
*   **Implementation**: Initialized via `Index::CreateAndInitConverterReformer` [src/core/interface/index.cc:153-209]().

Sources: [src/core/interface/index.cc:153-209]()

### DocIterator
A mechanism for streaming full-collection document traversal across C++, C, and Python bindings, allowing batch iteration over records.
*   **Implementation**: `DocIterator` [src/db/collection.cc:34]() and its internal implementation.
*   **Usage**: `CollectionImpl::create_iterator` [src/db/collection.cc:141-143]() creates an iterator.

Sources: [src/db/collection.cc:34](), [src/db/collection.cc:141-143]()

---

## Vector Search & Quantization Concepts

### RaBitQ
An error-correction based binary/compact quantization technique for fast distance estimation and memory compression in high-dimensional vector spaces.
*   **Implementation**: Configured via `IVFRabitqIndexParam` [tests/core/interface/index_interface_test.cc:158-168]() and `HnswRabitqIndexParam` [python/zvec/model/param/__init__.pyi:23]().
*   **Flags**: Controlled by build-time flags such as `RABITQ_SUPPORTED` [src/db/index/segment/segment.cc:40]().

Sources: [src/db/index/segment/segment.cc:40-42](), [tests/core/interface/index_interface_test.cc:157-176]()

### PQ-INT8
Product Quantization combined with 8-bit integer quantization codes. A specific configuration of `PqQuantizerParam` [src/include/zvec/core/interface/index_param.h:162-175]() where vectors are divided into chunks and quantized.
*   **Implementation**: `PqQuantizerParam` [src/include/zvec/core/interface/index_param.h:162-175]().

Sources: [src/include/zvec/core/interface/index_param.h:162-175]()

### DiskANN
A disk-resident Approximate Nearest Neighbor (ANN) algorithm designed for large-scale vector search where high-dimensional vectors reside on disk while compressed vectors or graph structures are kept in memory.
*   **Implementation**: `DiskAnnIndexParam` [python/zvec/model/param/__init__.pyi:140-174]().

Sources: [python/zvec/model/param/__init__.pyi:140-174]()

### io_uring backend
A high-performance asynchronous I/O interface provided by the Linux kernel, utilized by storage engines and DiskANN reader paths to reduce system call overhead during vector fetching.
*   **Implementation**: Storage and I/O options in `StorageOptions` [src/include/zvec/core/interface/index_param.h:40-52]().

Sources: [src/include/zvec/core/interface/index_param.h:40-52]()

---

## Subsystem Terminology & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **WAL** | Write-Ahead Log: Guarantees durability by logging write operations prior to memory/index application. | [src/db/index/storage/wal/wal_file.h:1]() |
| **FTS** | Full-Text Search: Native keyword-based search and tokenization on string fields. | [src/db/index/column/fts_column/fts_column_indexer.h:1]() |
| **BM25** | Best Match 25: Scoring function used during FTS execution to rank document relevance. | [src/db/index/column/fts_column/fts_indexer.h:1]() |
| **turbo** | The `zvec_turbo` library providing SIMD-accelerated distance kernels and quantizers. | [src/turbo/turbo.cc:1]() |
| **ailego** | The `zvec_ailego` utility library providing concurrency primitives, file helpers, and logging. | [src/db/collection.cc:27-32]() |
| **manifest** | Persistent metadata file recording collection schema, active segments, and global states. | [src/db/index/common/meta.h:1]() |
| **VersionManager** | Component coordinating atomic version transitions across segment snapshots and writes. | [src/db/index/common/version_manager.h:1]() |

Sources: [src/db/collection.cc:27-32](), [src/db/index/common/meta.h:1](), [src/db/index/common/version_manager.h:1](), [src/db/index/storage/wal/wal_file.h:1]()

---

## Memory & Storage Management

`zvec` employs memory backend abstractions to balance performance and resource limits across storage tiers.

### Memory Backend Mapping

```mermaid
graph TD
    subgraph "Memory_Backend_Space"
        A["kMMAP"]
        B["kBufferPool"]
        C["kMemory"]
    end

    subgraph "Implementation_Entities"
        A1["MmapForwardStore"]
        B1["BufferPoolForwardStore"]
        C1["MemoryForwardStore"]
    end

    subgraph "Consumer_Space"
        E["SegmentImpl"]
        F["VectorColumnIndexer"]
    end

    A --> A1
    B --> B1
    C --> C1
    A1 --> E
    B1 --> E
    C1 --> E
    E --> F
```
Sources: [src/db/index/segment/segment.cc:56-60](), [src/db/index/segment/segment.cc:152-168]()

---

## Internal Constants

| Constant | Purpose | Code Pointer |
| :--- | :--- | :--- |
| `MAX_DIMENSION` | Maximum supported dimension limit for dense vector fields (65536). | [src/include/zvec/core/interface/index_param.h:31]() |
| `RABITQ_SUPPORTED` | Build-time conditional compilation flag for RaBitQ hardware acceleration. | [src/db/index/segment/segment.cc:40]() |

Sources: [src/include/zvec/core/interface/index_param.h:31](), [src/db/index/segment/segment.cc:40]()