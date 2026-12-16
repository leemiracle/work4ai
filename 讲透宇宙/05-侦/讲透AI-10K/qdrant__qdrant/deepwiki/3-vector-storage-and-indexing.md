<!-- source: DeepWiki mcp.deepwiki.com · repo qdrant/qdrant · page 3 Vector Storage and Indexing · fetched 2026-11-19 -->

# Vector Storage and Indexing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/collection/src/operations/config_diff.rs](lib/collection/src/operations/config_diff.rs)
- [lib/segment/src/segment/vector_name_ops.rs](lib/segment/src/segment/vector_name_ops.rs)
- [lib/segment/src/segment_constructor/segment_constructor_base/create_segment.rs](lib/segment/src/segment_constructor/segment_constructor_base/create_segment.rs)
- [lib/segment/src/segment_constructor/segment_constructor_base/mod.rs](lib/segment/src/segment_constructor/segment_constructor_base/mod.rs)
- [lib/segment/src/segment_constructor/segment_constructor_base/paths.rs](lib/segment/src/segment_constructor/segment_constructor_base/paths.rs)
- [lib/segment/src/types.rs](lib/segment/src/types.rs)
- [tests/openapi/test_payload_indexing.py](tests/openapi/test_payload_indexing.py)

</details>



## Purpose and Scope

This page provides a high-level overview of how Qdrant stores, indexes, and searches vector data across segments. It outlines the abstractions responsible for vector persistence, approximate nearest neighbor (ANN) graphs, quantization, sparse representations, GPU acceleration, and I/O backends.

As this is a parent page, deep technical implementations are deferred to the following child pages:
- [Vector Storage Formats](#3.1) — Detailed handling of dense, sparse, and multi-dense vector storage; memory-mapped vs in-memory placement; and underlying storage backends (`mmap`, RocksDB, gridstore/blobstore).
- [HNSW Index Implementation](#3.2) — In-depth architectural details of the HNSW graph structure, build phases, search algorithms (standard and ACORN), additional payload links, and graph link formats.
- [Vector Quantization](#3.3) — Comprehensive breakdown of scalar, product, binary, and `TurboQuant` compression methods, memory-accuracy trade-offs, and scoring dispatchers.
- [Sparse Vector Support](#3.4) — Inverted index implementations, posting list compression, and hybrid search capabilities for sparse vectors.
- [GPU Acceleration](#3.5) — GPU-assisted HNSW index building, device management abstractions, and CPU fallback mechanisms.
- [Universal IO and Object Storage Backends](#3.6) — The `universal_io` abstractions, `io_bridge` object store integrations (S3/AWS append contexts, multipart copy), and segment remote object storage interactions.

---

## Storage and Index Architecture Overview

Vector storage and indexing are implemented within individual `Segment` instances [lib/segment/src/segment_constructor/segment_constructor_base/create_segment.rs:43-52](). The architecture separates raw vector persistence (`VectorStorageEnum`) from index topologies (`VectorIndexEnum`) and compressed representations (`QuantizedVectors`).

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        NS_Segment[""Segment Instance""]
        NS_VectorStorage[""Raw Vector Storage""]
        NS_VectorIndex[""Search Index""]
    end

    subgraph "Code_Entity_Space"
        CE_Segment["Segment"]
        CE_VectorData["VectorData"]
        CE_VectorStorage["VectorStorageEnum"]
        CE_VectorIndex["VectorIndexEnum"]
        CE_HNSWIndex["HNSWIndex"]
        CE_PlainIndex["PlainVectorIndex"]
    end

    NS_Segment --> CE_Segment
    CE_Segment --> CE_VectorData
    CE_VectorData --> CE_VectorStorage
    CE_VectorData --> CE_VectorIndex
    CE_VectorIndex --> CE_HNSWIndex
    CE_VectorIndex --> CE_PlainIndex

    CE_VectorStorage -.backed by.-> CE_Segment
    CE_HNSWIndex -.references.-> CE_VectorStorage
```

**Diagram: Mapping Vector Storage Concepts to Code Entities**

Sources: [lib/segment/src/segment_constructor/segment_constructor_base/create_segment.rs:43-52](), [lib/segment/src/segment/vector_name_ops.rs:11-23]()

---

## 3.1 Vector Storage Formats

Qdrant supports distinct vector storage formats tailored for dense, sparse, and multi-dense embeddings [lib/segment/src/types.rs:49](). Storage engines can operate in-memory (volatile) or memory-mapped (`mmap`) via `VectorStorageType` [lib/segment/src/segment/vector_name_ops.rs:21](). Paths for vector data files within segments are managed systematically through `get_vector_storage_path` [lib/segment/src/segment_constructor/segment_constructor_base/paths.rs:39-44]().

For detailed information on dense block layouts, sparse coordinate storage, multi-vector structures, and storage backends (`mmap`, RocksDB, gridstore/blobstore), see [Vector Storage Formats](#3.1).

Sources: [lib/segment/src/segment_constructor/segment_constructor_base/paths.rs:39-44](), [lib/segment/src/segment/vector_name_ops.rs:21]()

---

## 3.2 HNSW Index Implementation

The Hierarchical Navigable Small World (`HNSWIndex`) structure provides sub-linear approximate nearest neighbor search across segment vectors. Graph links, layer assignments, and traversal pools work together with `RawScorer` instances to compute distances under filter constraints.

Configuration parameters such as edge degree `m` and construction beam size `ef_construct` are defined via `HnswConfigDiff` [lib/collection/src/operations/config_diff.rs:38-48]().

For detailed analysis of graph layers, link serialization formats, standard vs ACORN search traversals, and payload-aware link integration, see [HNSW Index Implementation](#3.2).

Sources: [lib/collection/src/operations/config_diff.rs:38-48]()

---

## 3.3 Vector Quantization

To reduce memory consumption and accelerate compute-heavy distance calculations, Qdrant incorporates vector quantization layers managed through `QuantizedVectors` [lib/segment/src/segment_constructor/segment_constructor_base/create_segment.rs:33](). Supported methods include scalar quantization, product quantization, binary quantization, and `TurboQuantization` [lib/collection/src/operations/config_diff.rs:9-11]().

For a complete explanation of compression ratios, quantization training algorithms, and fast distance scoring dispatchers, see [Vector Quantization](#3.3).

Sources: [lib/segment/src/segment_constructor/segment_constructor_base/create_segment.rs:33](), [lib/collection/src/operations/config_diff.rs:9-11]()

---

## 3.4 Sparse Vector Support

Sparse vectors are handled via specialized sparse storage backends and inverted index structures supporting lexical and hybrid search use cases [lib/segment/src/segment_constructor/segment_constructor_base/create_segment.rs:107-114](). 

For full details on sparse storage configurations, posting list compression, and integration into the query pipeline, see [Sparse Vector Support](#3.4).

Sources: [lib/segment/src/segment_constructor/segment_constructor_base/create_segment.rs:107-114]()

---

## 3.5 GPU Acceleration

Qdrant supports hardware acceleration for computationally intensive tasks like HNSW index construction. GPU device management layers coordinate acceleration batches while providing automatic fallback to CPU execution paths if hardware resources are unavailable.

For details on GPU device initialization, kernel invocation parameters, and CPU fallback logic, see [GPU Acceleration](#3.5).

Sources: [lib/segment/src/segment_constructor/segment_constructor_base/create_segment.rs:1-188]()

---

## 3.6 Universal IO and Object Storage Backends

Segment files, memory maps, and caches interact with disk and remote storage through the `universal_io` abstraction layer [lib/segment/src/segment_constructor/segment_constructor_base/create_segment.rs:11](). Additionally, `io_bridge` and `io_bridge_object_store` handle cloud synchronization tasks such as S3 append contexts and multipart copies.

For specifications on the `MmapFs` trait, asynchronous disk interactions, and remote segment loading over object storage, see [Universal IO and Object Storage Backends](#3.6).

Sources: [lib/segment/src/segment_constructor/segment_constructor_base/create_segment.rs:11]()

---

