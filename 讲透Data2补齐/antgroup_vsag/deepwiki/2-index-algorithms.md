<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/vsag · page 2 Index Algorithms · fetched 2026-11-22 -->

# Index Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cpp/107_index_pyramid.cpp](examples/cpp/107_index_pyramid.cpp)
- [include/vsag/filter.h](include/vsag/filter.h)
- [include/vsag/index.h](include/vsag/index.h)
- [include/vsag/index_features.h](include/vsag/index_features.h)
- [src/algorithm/brute_force.cpp](src/algorithm/brute_force.cpp)
- [src/algorithm/brute_force.h](src/algorithm/brute_force.h)
- [src/algorithm/hgraph.cpp](src/algorithm/hgraph.cpp)
- [src/algorithm/hgraph.h](src/algorithm/hgraph.h)
- [src/algorithm/hnswlib/algorithm_interface.h](src/algorithm/hnswlib/algorithm_interface.h)
- [src/algorithm/hnswlib/hnswalg.cpp](src/algorithm/hnswlib/hnswalg.cpp)
- [src/algorithm/hnswlib/hnswalg.h](src/algorithm/hnswlib/hnswalg.h)
- [src/algorithm/hnswlib/hnswalg_static.h](src/algorithm/hnswlib/hnswalg_static.h)
- [src/algorithm/inner_index_interface.cpp](src/algorithm/inner_index_interface.cpp)
- [src/algorithm/inner_index_interface.h](src/algorithm/inner_index_interface.h)
- [src/algorithm/ivf.cpp](src/algorithm/ivf.cpp)
- [src/algorithm/ivf.h](src/algorithm/ivf.h)
- [src/algorithm/pyramid.cpp](src/algorithm/pyramid.cpp)
- [src/algorithm/pyramid.h](src/algorithm/pyramid.h)
- [src/algorithm/pyramid_zparameters.cpp](src/algorithm/pyramid_zparameters.cpp)
- [src/algorithm/pyramid_zparameters.h](src/algorithm/pyramid_zparameters.h)
- [src/algorithm/pyramid_zparameters_test.cpp](src/algorithm/pyramid_zparameters_test.cpp)
- [src/algorithm/sindi/sindi.cpp](src/algorithm/sindi/sindi.cpp)
- [src/algorithm/sindi/sindi.h](src/algorithm/sindi/sindi.h)
- [src/algorithm/sindi/sindi_parameter.cpp](src/algorithm/sindi/sindi_parameter.cpp)
- [src/algorithm/sindi/sindi_parameter.h](src/algorithm/sindi/sindi_parameter.h)
- [src/algorithm/sindi/sindi_parameter_test.cpp](src/algorithm/sindi/sindi_parameter_test.cpp)
- [src/algorithm/sindi/sindi_test.cpp](src/algorithm/sindi/sindi_test.cpp)
- [src/common.h](src/common.h)
- [src/datacell/sparse_term_datacell.cpp](src/datacell/sparse_term_datacell.cpp)
- [src/datacell/sparse_term_datacell.h](src/datacell/sparse_term_datacell.h)
- [src/datacell/sparse_term_datacell_test.cpp](src/datacell/sparse_term_datacell_test.cpp)
- [src/impl/filter/inner_id_wrapper_filter.h](src/impl/filter/inner_id_wrapper_filter.h)
- [src/index/hnsw.cpp](src/index/hnsw.cpp)
- [src/index/hnsw.h](src/index/hnsw.h)
- [src/index/hnsw_test.cpp](src/index/hnsw_test.cpp)
- [src/index/index_impl.h](src/index/index_impl.h)
- [tests/test_brute_force.cpp](tests/test_brute_force.cpp)
- [tests/test_hgraph.cpp](tests/test_hgraph.cpp)
- [tests/test_index.cpp](tests/test_index.cpp)
- [tests/test_index.h](tests/test_index.h)
- [tests/test_index_old.cpp](tests/test_index_old.cpp)
- [tests/test_ivf.cpp](tests/test_ivf.cpp)
- [tests/test_pyramid.cpp](tests/test_pyramid.cpp)
- [tests/test_sindi.cpp](tests/test_sindi.cpp)

</details>



## Purpose and Scope

This page provides an overview of the vector similarity search algorithms available in VSAG, their characteristics, performance trade-offs, and selection criteria. For detailed implementation documentation of specific algorithms, see the individual algorithm pages: [HGraph](#2.1), [HNSW](#2.2), [DiskANN](#2.3), [IVF](#2.4), [Pyramid](#2.5), [SINDI](#2.6), and [BruteForce](#2.7). For information about how these algorithms are instantiated and used through the public API, see [Factory and Index Creation](#6.1).

**Sources:** [include/vsag/index.h:1-459](), [src/algorithm/inner_index_interface.h:1-459]()

---

## Index Algorithm Categories

VSAG provides seven index implementations organized into three categories based on their search strategy:

| Category | Algorithms | Primary Use Case |
|----------|-----------|------------------|
| **Graph-Based** | HGraph, HNSW, Pyramid, DiskANN | High-recall similarity search with navigable graph structures |
| **Partition-Based** | IVF, SINDI | Large-scale datasets requiring space partitioning |
| **Baseline** | BruteForce | Ground truth generation and small datasets |

**Sources:** [src/algorithm/hgraph.h:1-380](), [src/algorithm/inner_index_interface.h:38-61]()

---

## Algorithm Comparison

### Performance and Feature Matrix

| Index Type | Recall @ 90% | Relative Speed | Memory Efficiency | Dynamic Updates | Sparse Vectors |
|-----------|--------------|----------------|-------------------|-----------------|----------------|
| HGraph | Excellent | 4x vs HNSWLIB | High (quantization) | Add/Update/Remove | No |
| HNSW | Excellent | Baseline | Medium | Add only | No |
| DiskANN | Good | Fast (disk-based) | Very High (PQ+disk) | Limited | No |
| IVF | Good | Fast (partitioned) | High (quantization) | Merge support | No |
| Pyramid | Good | Fast (path-based) | Medium | Add support | No |
| SINDI | Good | Fast (sparse opt) | High | Window-based | Yes |
| BruteForce | Perfect | Slow (exhaustive) | Low (no index) | Always accurate | Yes |

**Performance Characteristics:**
- HGraph achieves 2x QPS improvement over Glass (previous SOTA) and 4x over HNSWLIB at 90% recall on GIST-960-euclidean
- Graph-based indexes excel at high-recall scenarios but require more memory
- Partition-based indexes trade some recall for speed and memory efficiency
- BruteForce guarantees exact results but scales O(n) with dataset size

**Sources:** [README.md:20-32](), [tests/test_hgraph.cpp:97-109](), [tests/test_index.cpp:1-325]()

---

## Architecture: Index Type Hierarchy

```mermaid
graph TB
    subgraph "Public API - include/vsag/"
        IndexInterface["Index<br/>(index.h)"]
        IndexType["enum IndexType<br/>HGRAPH, HNSW, DISKANN<br/>IVF, PYRAMID, SINDI, BRUTEFORCE"]
    end
    
    subgraph "Adapter Layer - src/index/"
        IndexImpl["IndexImpl&lt;T&gt;<br/>(index_impl.h)<br/>Template wrapper"]
    end
    
    subgraph "Core Implementations - src/algorithm/"
        InnerIndexInterface["InnerIndexInterface<br/>(inner_index_interface.h)<br/>Base class"]
        
        HGraph["HGraph<br/>(hgraph.h/cpp)<br/>★ Most Important<br/>243.77"]
        HNSW["HNSW<br/>(hnsw.h/cpp)<br/>104.45"]
        DiskANN["DiskANN<br/>(diskann.h/cpp)<br/>33.59"]
        IVF["IVF<br/>(ivf.h/cpp)<br/>106.83"]
        Pyramid["Pyramid<br/>(pyramid.h/cpp)<br/>44.26"]
        SINDI["SINDI<br/>(sindi.h/cpp)<br/>50.27"]
        BruteForce["BruteForce<br/>(brute_force.h/cpp)<br/>106.83"]
    end
    
    IndexInterface -->|wraps| IndexImpl
    IndexImpl -->|delegates to| InnerIndexInterface
    InnerIndexInterface -.implements.-> HGraph
    InnerIndexInterface -.implements.-> HNSW
    InnerIndexInterface -.implements.-> DiskANN
    InnerIndexInterface -.implements.-> IVF
    InnerIndexInterface -.implements.-> Pyramid
    InnerIndexInterface -.implements.-> SINDI
    InnerIndexInterface -.implements.-> BruteForce
    
    style HGraph fill:#f9f9f9,stroke:#333,stroke-width:3px
```

**Architecture Notes:**
- `Index` provides the public C++ API with `tl::expected` error handling
- `IndexImpl<T>` is a template wrapper that adds validation, immutability checks, and empty dataset handling
- All concrete implementations inherit from `InnerIndexInterface` which provides common functionality
- HGraph has the highest importance score (243.77) based on code frequency analysis

**Sources:** [include/vsag/index.h:36-46](), [src/index/index_impl.h:29-50](), [src/algorithm/inner_index_interface.h:62-70]()

---

## Core Index Implementation Interface

The `InnerIndexInterface` class defines the contract that all index implementations must fulfill:

```mermaid
classDiagram
    class InnerIndexInterface {
        <<abstract>>
        +Build(DatasetPtr) vector~int64_t~
        +Add(DatasetPtr) vector~int64_t~
        +KnnSearch(query, k, params, filter) DatasetPtr*
        +RangeSearch(query, radius, params, filter) DatasetPtr
        +Remove(id) bool
        +UpdateId(old_id, new_id) bool
        +UpdateVector(id, dataset, force) bool
        +Serialize(StreamWriter) void
        +Deserialize(StreamReader) void
        +GetNumElements() int64_t
        +GetIndexType() IndexType*
        +EstimateMemory(num_elements) uint64_t
        +CheckFeature(feature) bool
        #label_table_ LabelTablePtr
        #allocator_ Allocator*
        #dim_ int64_t
        #metric_ MetricType
        #data_type_ DataTypes
    }
    
    class HGraph {
        +Build() vector~int64_t~
        +Add() vector~int64_t~
        +KnnSearch() DatasetPtr
        +RangeSearch() DatasetPtr
        +Remove() bool
        -basic_flatten_codes_ FlattenInterfacePtr
        -high_precise_codes_ FlattenInterfacePtr
        -bottom_graph_ GraphInterfacePtr
        -route_graphs_ Vector~GraphInterfacePtr~
        -searcher_ BasicSearcherPtr
        -pool_ VisitedListPoolPtr
    }
    
    class HNSW {
        +Build() vector~int64_t~
        +Add() vector~int64_t~
        +KnnSearch() DatasetPtr
    }
    
    class IVF {
        +Build() vector~int64_t~
        +KnnSearch() DatasetPtr
        +Merge() void
    }
    
    class DiskANN {
        +Build() vector~int64_t~
        +KnnSearch() DatasetPtr
        +SetIO() void
    }
    
    InnerIndexInterface <|-- HGraph
    InnerIndexInterface <|-- HNSW
    InnerIndexInterface <|-- IVF
    InnerIndexInterface <|-- DiskANN
```

**Key Abstract Methods:**
- `Build()` / `Add()`: Insert vectors into the index, returning failed IDs
- `KnnSearch()`: K-nearest neighbor search with optional filtering
- `RangeSearch()`: Distance-bounded search with optional result limiting
- `Serialize()` / `Deserialize()`: Persistence via `StreamWriter`/`StreamReader`
- `GetNumElements()`, `GetIndexType()`: Metadata accessors

**Common Protected Members:**
- `label_table_`: Maps external IDs (int64_t) to internal IDs (InnerIdType)
- `allocator_`: Custom memory allocator for all dynamic allocations
- `dim_`: Vector dimensionality
- `metric_`: Distance metric (L2, IP, Cosine)

**Sources:** [src/algorithm/inner_index_interface.h:62-253](), [src/algorithm/hgraph.h:48-379]()

---

## Index Feature Capabilities

Each index advertises its supported features through the `IndexFeature` enum:

```mermaid
graph LR
    subgraph "IndexFeatureList"
        FeatureList["index_feature_list_<br/>(IndexFeatureList)"]
    end
    
    subgraph "Build Operations"
        SUPPORT_BUILD["SUPPORT_BUILD"]
        SUPPORT_ADD_AFTER_BUILD["SUPPORT_ADD_AFTER_BUILD"]
        SUPPORT_ADD_FROM_EMPTY["SUPPORT_ADD_FROM_EMPTY"]
    end
    
    subgraph "Search Operations"
        SUPPORT_KNN_SEARCH["SUPPORT_KNN_SEARCH"]
        SUPPORT_KNN_SEARCH_WITH_ID_FILTER["SUPPORT_KNN_SEARCH_WITH_ID_FILTER"]
        SUPPORT_RANGE_SEARCH["SUPPORT_RANGE_SEARCH"]
        SUPPORT_KNN_ITERATOR_FILTER_SEARCH["SUPPORT_KNN_ITERATOR_FILTER_SEARCH"]
    end
    
    subgraph "Update Operations"
        SUPPORT_DELETE_BY_ID["SUPPORT_DELETE_BY_ID"]
        SUPPORT_UPDATE_ID_CONCURRENT["SUPPORT_UPDATE_ID_CONCURRENT"]
        SUPPORT_UPDATE_VECTOR_CONCURRENT["SUPPORT_UPDATE_VECTOR_CONCURRENT"]
    end
    
    subgraph "Concurrency"
        SUPPORT_SEARCH_CONCURRENT["SUPPORT_SEARCH_CONCURRENT"]
        SUPPORT_ADD_SEARCH_CONCURRENT["SUPPORT_ADD_SEARCH_CONCURRENT"]
    end
    
    FeatureList --> SUPPORT_BUILD
    FeatureList --> SUPPORT_ADD_AFTER_BUILD
    FeatureList --> SUPPORT_KNN_SEARCH
    FeatureList --> SUPPORT_DELETE_BY_ID
    FeatureList --> SUPPORT_SEARCH_CONCURRENT
```

**Feature Query Usage:**
```cpp
// Check if index supports a feature
bool can_delete = index->CheckFeature(vsag::SUPPORT_DELETE_BY_ID);
bool can_update = index->CheckFeature(vsag::SUPPORT_UPDATE_ID_CONCURRENT);
```

**Common Feature Patterns:**
- **Graph-based indexes** (HGraph, HNSW): Support concurrent search, add operations
- **Partition-based indexes** (IVF): Support merge operations, batch processing
- **All indexes**: Support serialization, KNN search, and metadata queries

**Sources:** [include/vsag/index_features.h:20-84](), [src/algorithm/inner_index_interface.h:109-114](), [tests/test_index.h:47-322]()

---

## Build and Search Patterns

### Build Operation Flow

```mermaid
sequenceDiagram
    participant User
    participant IndexImpl as IndexImpl&lt;T&gt;
    participant Index as InnerIndexInterface
    participant LabelTable
    participant Flatten as FlattenInterface
    participant Graph as GraphInterface
    
    User->>IndexImpl: Build(dataset)
    IndexImpl->>IndexImpl: Validate non-empty
    IndexImpl->>IndexImpl: Check immutability
    IndexImpl->>Index: Build(dataset)
    
    opt Training Required
        Index->>Flatten: Train(vectors)
        Note over Flatten: Learn quantization params
    end
    
    loop For each vector
        Index->>LabelTable: Insert(inner_id, external_id)
        Index->>Flatten: InsertVector(vector, inner_id)
        opt Graph Construction
            Index->>Graph: AddNode(inner_id)
            Index->>Graph: ConnectNeighbors(inner_id)
        end
    end
    
    Index-->>IndexImpl: Return failed_ids
    IndexImpl-->>User: expected&lt;vector&lt;int64_t&gt;&gt;
```

**Build Variants:**
1. **Incremental (NSW)**: Insert vectors one-by-one with graph updates (HGraph, HNSW)
2. **Batch (ODescent)**: Build graph structure in batch after inserting all vectors (HGraph with ODescent)
3. **Partition-then-Build**: Create partitions, then build per-partition structures (IVF)

**Sources:** [src/algorithm/inner_index_interface.cpp:71-74](), [src/algorithm/hgraph.cpp:114-128](), [src/index/index_impl.h:84-89]()

---

### Search Operation Flow

```mermaid
sequenceDiagram
    participant User
    participant IndexImpl as IndexImpl&lt;T&gt;
    participant Index as InnerIndexInterface
    participant Searcher as BasicSearcher
    participant Graph as GraphInterface
    participant Flatten as FlattenInterface
    participant LabelTable
    participant SIMD
    
    User->>IndexImpl: KnnSearch(query, k, params)
    IndexImpl->>IndexImpl: Validate non-empty
    IndexImpl->>Index: KnnSearch(query, k, params, filter)
    
    Index->>Index: Parse search parameters
    Index->>Searcher: Search(graph, flatten, query, ef_search)
    
    loop Graph Traversal
        Searcher->>Graph: GetNeighbors(current_id)
        Graph-->>Searcher: neighbor_ids[]
        loop For each neighbor
            Searcher->>Flatten: GetCode(neighbor_id)
            Flatten-->>Searcher: quantized_vector
            Searcher->>SIMD: ComputeDistance(query, vector)
            SIMD-->>Searcher: distance
            Searcher->>Searcher: Update candidate heap
        end
    end
    
    opt Reordering
        Searcher->>Flatten: GetPreciseCode(top_ids)
        Searcher->>SIMD: ComputePreciseDistance()
    end
    
    Searcher-->>Index: top_k candidates
    
    loop For each result
        Index->>LabelTable: GetLabelById(inner_id)
        LabelTable-->>Index: external_id
    end
    
    Index-->>IndexImpl: Dataset(ids, distances)
    IndexImpl-->>User: expected&lt;DatasetPtr&gt;
```

**Search Parameters by Index:**
- **HGraph**: `ef_search`, `use_reorder`, `use_extra_info_filter`
- **HNSW**: `ef_search`, `use_conjugate_graph`
- **IVF**: `nprobe`, `use_reorder`
- **DiskANN**: `beam_width`, `max_io_num`

**Sources:** [src/algorithm/hgraph.cpp:278-298](), [src/index/index_impl.h:250-278]()

---

## Index Selection Guide

### Decision Tree

```mermaid
graph TD
    Start["Start: Select Index"]
    
    SparseCheck{"Sparse<br/>vectors?"}
    DatasetSize{"Dataset<br/>size?"}
    MemoryConstraint{"Memory<br/>constrained?"}
    RecallReq{"Recall<br/>requirement?"}
    DynamicReq{"Dynamic<br/>updates?"}
    
    UseSINDI["SINDI<br/>Sparse-optimized<br/>window partitioning"]
    UseBruteForce["BruteForce<br/>Exact search<br/>&lt;10k vectors"]
    UseDiskANN["DiskANN<br/>Disk-based<br/>PQ compression"]
    UseIVF["IVF<br/>Partition-based<br/>Merge support"]
    UseHGraph["HGraph<br/>★ Recommended<br/>Best performance"]
    UseHNSW["HNSW<br/>Standard graph<br/>Add support"]
    UsePyramid["Pyramid<br/>Path-based<br/>Hierarchical"]
    
    Start --> SparseCheck
    SparseCheck -->|Yes| UseSINDI
    SparseCheck -->|No| DatasetSize
    
    DatasetSize -->|"&lt;10k"| UseBruteForce
    DatasetSize -->|"&gt;10k"| MemoryConstraint
    
    MemoryConstraint -->|Yes| UseDiskANN
    MemoryConstraint -->|No| RecallReq
    
    RecallReq -->|"&lt;85%"| UseIVF
    RecallReq -->|"&gt;85%"| DynamicReq
    
    DynamicReq -->|Frequent| UseHGraph
    DynamicReq -->|Rare| UseHGraph
    DynamicReq -->|Special| UsePyramid
```

**Selection Criteria:**

1. **HGraph (Recommended Default)**
   - Best overall performance (2x faster than previous SOTA)
   - Supports all operations: Build, Add, Update, Remove
   - Hierarchical graph structure (route graphs + bottom graph)
   - Two-tier precision with optional reordering
   - Use when: High performance and full feature set required

2. **HNSW (Standard Alternative)**
   - Well-established HNSW algorithm
   - Good performance baseline (4x slower than HGraph)
   - Supports incremental Add operations
   - Use when: Standard HNSW behavior desired

3. **DiskANN (Memory Constrained)**
   - Disk-based storage with PQ compression
   - Vamana or ODescent graph types
   - Use when: Dataset too large for memory

4. **IVF (Large Scale with Lower Recall)**
   - Partition-based search (faster, lower recall)
   - Supports merge operations across partitions
   - Use when: Speed prioritized over maximum recall

5. **Pyramid (Specialized Hierarchical)**
   - Path-based hierarchical structure
   - Query-guided traversal through node tree
   - Use when: Hierarchical organization beneficial

6. **SINDI (Sparse Vectors)**
   - Window-based partitioning for sparse data
   - Term-centric scanning
   - Use when: Sparse vector support required

7. **BruteForce (Ground Truth)**
   - Exhaustive search, no index structure
   - Perfect recall, O(n) complexity
   - Use when: Exact results needed or dataset very small

**Sources:** [README.md:25-31](), [tests/test_hgraph.cpp:29-91]()

---

## Shared Infrastructure Components

All index implementations build upon common foundational components:

```mermaid
graph TB
    subgraph "Index Implementations"
        HGraph["HGraph"]
        HNSW["HNSW"]
        IVF["IVF"]
    end
    
    subgraph "Vector Storage - src/datacell/"
        FlattenInterface["FlattenInterface<br/>(flatten_interface.h)"]
        FP32["FP32Flatten"]
        SQ8["SQ8Flatten"]
        PQ["PQFlatten"]
        FP16["FP16Flatten"]
    end
    
    subgraph "Graph Structures - src/datacell/"
        GraphInterface["GraphInterface<br/>(graph_interface.h)"]
        NSW["NSWGraph"]
        ODescent["ODescentGraph"]
        Vamana["VamanaGraph"]
        SparseGraph["SparseGraphDataCell"]
    end
    
    subgraph "Distance Computation - src/simd/"
        SIMD["SIMD Functions<br/>(fp32_simd.h)"]
        AVX512["AVX512 Impl"]
        AVX2["AVX2 Impl"]
        Generic["Generic Impl"]
    end
    
    subgraph "ID Management - src/data_cell/"
        LabelTable["LabelTable<br/>(label_table.h)<br/>External↔Internal ID"]
    end
    
    subgraph "Search Infrastructure - src/impl/searcher/"
        BasicSearcher["BasicSearcher<br/>(basic_searcher.h)"]
        ParallelSearcher["ParallelSearcher<br/>(parallel_searcher.h)"]
    end
    
    HGraph -.uses.-> FlattenInterface
    HGraph -.uses.-> GraphInterface
    HGraph -.uses.-> SIMD
    HGraph -.uses.-> LabelTable
    HGraph -.uses.-> BasicSearcher
    
    HNSW -.uses.-> GraphInterface
    HNSW -.uses.-> SIMD
    HNSW -.uses.-> LabelTable
    
    IVF -.uses.-> FlattenInterface
    IVF -.uses.-> SIMD
    IVF -.uses.-> LabelTable
    
    FlattenInterface --> FP32
    FlattenInterface --> SQ8
    FlattenInterface --> PQ
    FlattenInterface --> FP16
    
    GraphInterface --> NSW
    GraphInterface --> ODescent
    GraphInterface --> Vamana
    GraphInterface --> SparseGraph
    
    SIMD --> AVX512
    AVX512 -.fallback.-> AVX2
    AVX2 -.fallback.-> Generic
```

**Component Responsibilities:**

- **FlattenInterface**: Vector quantization and storage (FP32, FP16, SQ8, SQ4, PQ)
- **GraphInterface**: Graph connectivity structures (NSW, ODescent, Vamana)
- **SIMD**: Optimized distance computations with architecture-specific fallback
- **LabelTable**: Bidirectional ID mapping with tombstone support for deletions
- **BasicSearcher**: Graph traversal with beam search and visited list management
- **ParallelSearcher**: Multi-threaded search execution

For detailed information on these components, see [Vector Storage (FlattenInterface)](#3.1), [Graph Structures (GraphInterface)](#3.2), and [SIMD Optimizations](#4.1).

**Sources:** [src/algorithm/hgraph.h:328-375](), [src/algorithm/inner_index_interface.h:412-456]()

---

## Index Creation via Factory

Indexes are instantiated through the `vsag::Factory` API:

```cpp
// Create index from JSON parameters
std::string params = R"({
    "dtype": "float32",
    "metric_type": "l2",
    "dim": 128,
    "index_param": {
        "base_quantization_type": "sq8"
    }
})";

auto index = vsag::Factory::CreateIndex("hgraph", params);
if (index.has_value()) {
    // Use index
    auto build_result = index.value()->Build(dataset);
}
```

**Index Type String Constants:**
- `INDEX_HGRAPH` → "hgraph"
- `INDEX_HNSW` → "hnsw"
- `INDEX_DISKANN` → "diskann"
- `INDEX_IVF` → "ivf"
- `INDEX_PYRAMID` → "pyramid"
- `INDEX_SINDI` → "sindi"
- `INDEX_BRUTEFORCE` → "bruteforce"

**Parameter Validation Flow:**
1. `Factory::CreateIndex()` routes to index-specific parameter class
2. Static method `CheckAndMappingExternalParam()` validates and converts JSON
3. `IndexImpl<T>` template instantiated with validated parameters
4. `InnerIndexInterface` implementation constructed with `IndexCommonParam`

**Sources:** [src/index/index_impl.h:24-50](), [tests/test_index.h:48-55]()

---

## Testing and Validation

The test infrastructure validates index implementations through common test patterns:

```mermaid
graph LR
    subgraph "Test Infrastructure - tests/"
        TestIndex["TestIndex<br/>(test_index.h/cpp)"]
        TestDatasetPool["TestDatasetPool<br/>(fixtures/)"]
    end
    
    subgraph "Common Test Operations"
        TestBuildIndex["TestBuildIndex()"]
        TestKnnSearch["TestKnnSearch()"]
        TestContinueAdd["TestContinueAdd()"]
        TestUpdateId["TestUpdateId()"]
        TestSerialize["TestSerializeFile()"]
    end
    
    subgraph "Index-Specific Tests"
        TestHGraph["test_hgraph.cpp"]
        TestHNSW["test_hnsw.cpp"]
        TestIVF["test_ivf.cpp"]
    end
    
    TestIndex --> TestBuildIndex
    TestIndex --> TestKnnSearch
    TestIndex --> TestContinueAdd
    TestIndex --> TestUpdateId
    TestIndex --> TestSerialize
    
    TestHGraph -.uses.-> TestIndex
    TestHNSW -.uses.-> TestIndex
    TestIVF -.uses.-> TestIndex
    
    TestDatasetPool -.provides.-> TestIndex
```

**Standard Test Patterns:**
- `TestBuildIndex()`: Validates build operation and element count
- `TestKnnSearch()`: Measures recall against ground truth
- `TestContinueAdd()`: Tests incremental addition after initial build
- `TestUpdateId()` / `TestUpdateVector()`: Validates update operations
- `TestSerialize()`: Tests persistence and deserialization

**Recall Threshold:** Tests require `recall > expected_recall * query_count * 0.85` (RECALL_THRESHOLD)

**Sources:** [tests/test_index.h:39-322](), [tests/test_index.cpp:56-442](), [tests/test_hgraph.cpp:257-288]()

---

## Summary

VSAG provides seven index algorithms optimized for different scenarios:

- **HGraph**: Production-grade default with best performance (2x faster than previous SOTA)
- **HNSW**: Standard graph-based alternative with good performance
- **DiskANN**: Disk-based solution for memory-constrained environments
- **IVF**: Fast partition-based search with merge support
- **Pyramid**: Specialized hierarchical path-based organization
- **SINDI**: Sparse vector optimization with window partitioning
- **BruteForce**: Exact search baseline for ground truth

All indexes implement `InnerIndexInterface`, share common infrastructure (SIMD, quantization, graphs), and are accessed through the `IndexImpl` template wrapper. Selection depends on dataset characteristics, memory constraints, recall requirements, and update frequency.

**Sources:** [src/algorithm/inner_index_interface.h:62-253](), [README.md:20-32](), [include/vsag/index.h:36-46]()

---

