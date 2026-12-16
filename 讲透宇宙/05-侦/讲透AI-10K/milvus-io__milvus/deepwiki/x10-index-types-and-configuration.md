<!-- source: DeepWiki mcp.deepwiki.com · repo milvus-io/milvus · extra page Index Types and Configuration · fetched 2026-11-19 -->

# Index Types and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design-docs/design_docs/20260204-channel_exclusive_mode.md](docs/design-docs/design_docs/20260204-channel_exclusive_mode.md)
- [docs/design-docs/design_docs/20260708-fm_index_scalar_index.md](docs/design-docs/design_docs/20260708-fm_index_scalar_index.md)
- [internal/core/src/common/ArrayValueTest.cpp](internal/core/src/common/ArrayValueTest.cpp)
- [internal/core/src/common/FieldData.cpp](internal/core/src/common/FieldData.cpp)
- [internal/core/src/common/FieldData.h](internal/core/src/common/FieldData.h)
- [internal/core/src/common/FieldDataInterface.h](internal/core/src/common/FieldDataInterface.h)
- [internal/core/src/common/RegexQuery.cpp](internal/core/src/common/RegexQuery.cpp)
- [internal/core/src/common/RegexQuery.h](internal/core/src/common/RegexQuery.h)
- [internal/core/src/exec/expression/JsonContainsByStatsTest.cpp](internal/core/src/exec/expression/JsonContainsByStatsTest.cpp)
- [internal/core/src/exec/expression/LikeConjunctExpr.cpp](internal/core/src/exec/expression/LikeConjunctExpr.cpp)
- [internal/core/src/exec/expression/LikeConjunctExpr.h](internal/core/src/exec/expression/LikeConjunctExpr.h)
- [internal/core/src/exec/expression/LikeConjunctExprTest.cpp](internal/core/src/exec/expression/LikeConjunctExprTest.cpp)
- [internal/core/src/index/BitmapIndex.cpp](internal/core/src/index/BitmapIndex.cpp)
- [internal/core/src/index/BitmapIndex.h](internal/core/src/index/BitmapIndex.h)
- [internal/core/src/index/BitmapIndexArrayTest.cpp](internal/core/src/index/BitmapIndexArrayTest.cpp)
- [internal/core/src/index/FMIndex.cpp](internal/core/src/index/FMIndex.cpp)
- [internal/core/src/index/FMIndex.h](internal/core/src/index/FMIndex.h)
- [internal/core/src/index/FMIndexTest.cpp](internal/core/src/index/FMIndexTest.cpp)
- [internal/core/src/index/HybridScalarIndex.cpp](internal/core/src/index/HybridScalarIndex.cpp)
- [internal/core/src/index/HybridScalarIndex.h](internal/core/src/index/HybridScalarIndex.h)
- [internal/core/src/index/HybridScalarIndexTest.cpp](internal/core/src/index/HybridScalarIndexTest.cpp)
- [internal/core/src/index/Index.h](internal/core/src/index/Index.h)
- [internal/core/src/index/IndexFactory.cpp](internal/core/src/index/IndexFactory.cpp)
- [internal/core/src/index/IndexFactory.h](internal/core/src/index/IndexFactory.h)
- [internal/core/src/index/IndexInfo.h](internal/core/src/index/IndexInfo.h)
- [internal/core/src/index/InvertedIndexTantivy.cpp](internal/core/src/index/InvertedIndexTantivy.cpp)
- [internal/core/src/index/InvertedIndexTantivy.h](internal/core/src/index/InvertedIndexTantivy.h)
- [internal/core/src/index/Meta.h](internal/core/src/index/Meta.h)
- [internal/core/src/index/NgramInvertedIndex.cpp](internal/core/src/index/NgramInvertedIndex.cpp)
- [internal/core/src/index/NgramInvertedIndex.h](internal/core/src/index/NgramInvertedIndex.h)
- [internal/core/src/index/NgramInvertedIndexTest.cpp](internal/core/src/index/NgramInvertedIndexTest.cpp)
- [internal/core/src/index/ScalarIndex.h](internal/core/src/index/ScalarIndex.h)
- [internal/core/src/index/ScalarIndexSort.cpp](internal/core/src/index/ScalarIndexSort.cpp)
- [internal/core/src/index/ScalarIndexSort.h](internal/core/src/index/ScalarIndexSort.h)
- [internal/core/src/index/StringIndexMarisa.cpp](internal/core/src/index/StringIndexMarisa.cpp)
- [internal/core/src/index/StringIndexMarisa.h](internal/core/src/index/StringIndexMarisa.h)
- [internal/core/src/index/StringIndexSort.cpp](internal/core/src/index/StringIndexSort.cpp)
- [internal/core/src/index/StringIndexSort.h](internal/core/src/index/StringIndexSort.h)
- [internal/core/src/index/json_stats/JsonKeyStats.cpp](internal/core/src/index/json_stats/JsonKeyStats.cpp)
- [internal/core/src/index/json_stats/JsonKeyStats.h](internal/core/src/index/json_stats/JsonKeyStats.h)
- [internal/core/src/indexbuilder/ScalarIndexCreator.cpp](internal/core/src/indexbuilder/ScalarIndexCreator.cpp)
- [internal/core/src/indexbuilder/ScalarIndexCreator.h](internal/core/src/indexbuilder/ScalarIndexCreator.h)
- [internal/core/src/indexbuilder/ScalarIndexCreatorTest.cpp](internal/core/src/indexbuilder/ScalarIndexCreatorTest.cpp)
- [internal/core/src/indexbuilder/VecIndexCreator.cpp](internal/core/src/indexbuilder/VecIndexCreator.cpp)
- [internal/core/src/indexbuilder/VecIndexCreator.h](internal/core/src/indexbuilder/VecIndexCreator.h)
- [internal/core/src/segcore/IndexCTest.cpp](internal/core/src/segcore/IndexCTest.cpp)
- [internal/core/src/segcore/Types.h](internal/core/src/segcore/Types.h)
- [internal/core/src/segcore/load_index_c.cpp](internal/core/src/segcore/load_index_c.cpp)
- [internal/core/src/segcore/load_index_c.h](internal/core/src/segcore/load_index_c.h)
- [internal/core/src/storage/DataCodecTest.cpp](internal/core/src/storage/DataCodecTest.cpp)
- [internal/core/src/storage/Event.cpp](internal/core/src/storage/Event.cpp)
- [internal/core/thirdparty/fmindex/index/fmindex/FMIndex.h](internal/core/thirdparty/fmindex/index/fmindex/FMIndex.h)
- [internal/core/thirdparty/fmindex/index/fmindex/FMIndexInl.h](internal/core/thirdparty/fmindex/index/fmindex/FMIndexInl.h)
- [internal/core/unittest/test_arrow_canonicalize.cpp](internal/core/unittest/test_arrow_canonicalize.cpp)
- [internal/core/unittest/test_json_stats/test_json_key_stats.cpp](internal/core/unittest/test_json_stats/test_json_key_stats.cpp)
- [internal/core/unittest/test_json_stats/test_traverse_json_for_build_stats.cpp](internal/core/unittest/test_json_stats/test_traverse_json_for_build_stats.cpp)
- [internal/core/unittest/test_loading.cpp](internal/core/unittest/test_loading.cpp)
- [internal/datanode/index/task_test.go](internal/datanode/index/task_test.go)
- [internal/querycoordv2/balance/balancer_factory.go](internal/querycoordv2/balance/balancer_factory.go)
- [internal/querycoordv2/balance/balancer_factory_test.go](internal/querycoordv2/balance/balancer_factory_test.go)
- [internal/querycoordv2/balance/channel_level_score_balancer_streaming_test.go](internal/querycoordv2/balance/channel_level_score_balancer_streaming_test.go)
- [internal/querynodev2/segments/load_index_info.go](internal/querynodev2/segments/load_index_info.go)
- [internal/querynodev2/segments/trace.go](internal/querynodev2/segments/trace.go)
- [pkg/util/crypto/crypto.go](pkg/util/crypto/crypto.go)
- [pkg/util/crypto/crypto_test.go](pkg/util/crypto/crypto_test.go)
- [tests/python_client/testcases/indexes/idx_fmindex.py](tests/python_client/testcases/indexes/idx_fmindex.py)
- [tests/python_client/testcases/indexes/test_fmindex.py](tests/python_client/testcases/indexes/test_fmindex.py)

</details>



This document describes the supported vector and scalar index types in Milvus, their configuration parameters, and how they are initialized through the Knowhere and Tantivy libraries. Milvus supports multiple index algorithms optimized for different use cases, data types, and similarity metrics.

## Overview

Milvus uses the Knowhere library for vector indexing and Tantivy for scalar/text indexing. The system distinguishes between memory-based indexes for fast queries and disk-based indexes for large-scale data with limited memory.

- **Vector Memory Indexes** (`VectorMemIndex`): Built and stored in memory using Knowhere. [internal/core/src/index/VectorMemIndex.cpp:167-199]()
- **Vector Disk Indexes** (`VectorDiskIndex`): Optimized for disk storage using DiskANN. [internal/core/src/index/VectorDiskIndex.cpp:17-60]()
- **Scalar Indexes**: Supports sorting (`ScalarIndexSort`), tries (`StringIndexMarisa`), bitmaps (`BitmapIndex`), and hybrids (`HybridScalarIndex`). [internal/core/src/index/IndexFactory.cpp:37-55](), [internal/core/src/index/HybridScalarIndex.cpp:93-121]()
- **Text/Inverted Indexes**: Powered by Tantivy for full-text search, ngrams, and complex scalar filtering. [internal/core/src/index/InvertedIndexTantivy.cpp:95-114](), [internal/core/src/index/NgramInvertedIndex.cpp:84-111]()

Sources: [internal/core/src/index/VectorMemIndex.cpp:167-199](), [internal/core/src/index/VectorDiskIndex.cpp:17-60](), [internal/core/src/index/IndexFactory.cpp:37-55](), [internal/core/src/index/HybridScalarIndex.cpp:93-121](), [internal/core/src/index/InvertedIndexTantivy.cpp:95-114](), [internal/core/src/index/NgramInvertedIndex.cpp:84-111]()

## Vector Index Types and Configuration

### Index Creation Flow
The `IndexFactory` serves as the entry point for creating index objects. It resolves the requested `IndexType` and `DataType` to instantiate the correct C++ class.

Title: Vector Index Initialization
```mermaid
graph TB
    subgraph "Natural Language Space"
        Req["Create Index Request<br/>(index_type='HNSW', metric_type='L2')"]
    end

    subgraph "Code Entity Space"
        IF["IndexFactory::CreateIndex()"]
        VMI["VectorMemIndex&lt;T&gt;"]
        VDI["VectorDiskIndex&lt;T&gt;"]
        KH["knowhere::IndexFactory::Create()"]
        
        Req --> IF
        IF -->|"Most Types"| VMI
        IF -->|"DISKANN"| VDI
        VMI --> KH
        VDI --> KH
    end

    classDef code font-family:monospace;
    class IF,VMI,VDI,KH code;
```
Sources: [internal/core/src/index/IndexFactory.cpp:17-55](), [internal/core/src/index/VectorMemIndex.cpp:188-199]()

### Supported Vector Indexes
Milvus supports a wide range of approximate nearest neighbor (ANN) algorithms through Knowhere:

| Index Type | Category | Description |
|---|---|---|
| `FLAT` | Brute Force | Exact search, no training required. [internal/core/src/query/SearchBruteForce.cpp:152-174]() |
| `IVF_FLAT` | Quantization | Inverted file with flat vectors. |
| `IVF_PQ` | Quantization | Product quantization for memory efficiency. |
| `HNSW` | Graph | Hierarchical Navigable Small World graph for low latency. |
| `DISKANN` | Disk-Graph | Disk-optimized graph index for large datasets. [internal/core/src/index/VectorDiskIndex.cpp:17-60]() |
| `SPARSE_INVERTED_INDEX` | Inverted | Specialized for sparse vectors. [internal/core/src/index/VectorMemIndex.cpp:68-70]() |

Sources: [internal/core/src/index/VectorMemIndex.cpp:167-199](), [internal/core/src/query/SearchBruteForce.cpp:152-174](), [internal/core/src/index/VectorDiskIndex.cpp:17-60]()

## Scalar and Text Indexes

Milvus extends its indexing capabilities to scalar fields using specialized structures enumerated via `ScalarIndexType` (`BITMAP`, `STLSORT`, `MARISA`, `INVERTED`, `HYBRID`, `JSONSTATS`, `RTREE`, `NGRAM`, `FMINDEX`). [internal/core/src/index/ScalarIndex.h:39-50]()

### Inverted Index (Tantivy)
The `InvertedIndexTantivy` class wraps the Rust-based Tantivy engine to provide inverted indexing for scalar and text fields (`Bool`, `I64`, `F64`, `Keyword`, `Text`, `JSON`). [internal/core/src/index/InvertedIndexTantivy.cpp:95-114](), [internal/core/src/index/InvertedIndexTantivy.h:51-87]() It supports `finish()` and `Upload()` workflows to persist index files to remote storage. [internal/core/src/index/InvertedIndexTantivy.cpp:133-192]()
- **Serialization**: Converts internal state into a `BinarySet` along with null offset tracking. [internal/core/src/index/InvertedIndexTantivy.cpp:138-155]()

### String Indexes
Milvus provides specialized string and text sorting or trie structures:
1. **Marisa Trie**: `StringIndexMarisa` uses a compact marisa-trie structure combined with CSR index representations for prefix searches and exact matches. [internal/core/src/index/StringIndexMarisa.cpp:76-83](), [internal/core/src/index/StringIndexMarisa.cpp:160-215]()
2. **Sort Index**: `StringIndexSort` and `ScalarIndexSort` provide sorted vector arrays for range queries and comparisons. [internal/core/src/index/IndexFactory.cpp:51](), [internal/core/src/index/ScalarIndexSort.cpp:82-98]()

### Ngram and FM Indexes
- **Ngram Inverted Index**: `NgramInvertedIndex` handles substring and wildcard pattern matching across `String`, `VarChar`, and `JSON` fields using configurable `min_gram` and `max_gram` parameters. [internal/core/src/index/NgramInvertedIndex.cpp:84-111]()
- **FM-Index**: Provides compressed full-text indexes via `FMIndex`. [internal/core/src/index/IndexFactory.cpp:47]()

### JSON Key Statistics
For dynamic JSON fields, Milvus implements `JsonKeyStats` to parse parquet files and track the distribution of keys and values, enabling optimized filtering on JSON paths and structures. [internal/core/src/index/json_stats/JsonKeyStats.cpp:87-163]()

Sources: [internal/core/src/index/ScalarIndex.h:39-50](), [internal/core/src/index/InvertedIndexTantivy.cpp:95-192](), [internal/core/src/index/InvertedIndexTantivy.h:51-87](), [internal/core/src/index/StringIndexMarisa.cpp:76-83](), [internal/core/src/index/ScalarIndexSort.cpp:82-98](), [internal/core/src/index/NgramInvertedIndex.cpp:84-111](), [internal/core/src/index/json_stats/JsonKeyStats.cpp:87-163]()

## SIMD and System Configuration

### SegcoreConfig
Milvus allows runtime configuration of the core engine through `SegcoreConfig`. This includes tuning thread pools, memory limits, and SIMD instruction sets.

### SIMD Optimization
Knowhere automatically detects and utilizes the best available SIMD instructions (SSE4.2, AVX, AVX2, AVX512). The SIMD type can be dynamically adjusted or queried.

Title: SIMD Configuration Flow
```mermaid
graph LR
    subgraph "Go Layer"
        G["SegcoreSetSimdType(type)"]
    end

    subgraph "CGO/C++ Layer"
        C["SegcoreSetSimdType (C API)"]
        KH["knowhere::Config::SetSimdType"]
        
        G --> C
        C --> KH
    end

    classDef code font-family:monospace;
    class G,C,KH code;
```
Sources: [internal/core/src/segcore/segcore_init_c.cpp:64-70](), [internal/core/src/config/ConfigKnowhere.cpp:54-72]()

### Thread Pool Management
Milvus manages separate thread pools for different index operations to prevent resource contention:
- **Build Pool**: For index construction and training tasks. [internal/core/src/segcore/segcore_init_c.cpp:125-131]()
- **Search Pool**: For parallel query execution across segments and shards. [internal/core/src/segcore/segcore_init_c.cpp:133-139]()

Sources: [internal/core/src/segcore/segcore_init_c.cpp:64-139](), [internal/core/src/config/ConfigKnowhere.cpp:54-72]()

## Search on Different Segment Types

Index configuration directly impacts how searches are executed across different segment states.

### Search on Sealed Segments
Sealed segments use the built index whenever possible. If an index exists, `SearchOnSealedIndex` is called, which interacts with `knowhere::DataSet`.

- **Function**: `SearchOnSealedIndex` [internal/core/src/query/SearchOnSealed.cpp:51-60]()
- **Offset Mapping**: Handles the mapping between index internal IDs and Milvus segment offsets. [internal/core/src/query/SearchOnSealed.cpp:93-117]()

### Search on Growing Segments
Growing segments usually perform brute-force search unless a small-scale index has been built in real-time.

- **Brute Force**: `BruteForceSearch` is used for unindexed chunks. [internal/core/src/query/SearchBruteForce.cpp:152-160]()
- **Growing Index**: `FloatSegmentIndexSearch` handles queries against indexes built on growing data. [internal/core/src/query/SearchOnGrowing.cpp:57-64]()

Sources: [internal/core/src/query/SearchOnSealed.cpp:51-117](), [internal/core/src/query/SearchBruteForce.cpp:152-160](), [internal/core/src/query/SearchOnGrowing.cpp:57-64]()

## Dependency and Build Integration

Milvus integrates Knowhere via CMake's `FetchContent`. The build system supports conditional compilation for features like DiskANN and GPU acceleration.

- **FetchContent**: [internal/core/thirdparty/knowhere/CMakeLists.txt:51-57]()
- **GPU Support**: Enabled via `WITH_CUVS`. [internal/core/thirdparty/knowhere/CMakeLists.txt:38-42]()
- **DiskANN Support**: Enabled via `WITH_DISKANN`. [internal/core/thirdparty/knowhere/CMakeLists.txt:26-30]()

Sources: [internal/core/thirdparty/knowhere/CMakeLists.txt:26-57]()

---

