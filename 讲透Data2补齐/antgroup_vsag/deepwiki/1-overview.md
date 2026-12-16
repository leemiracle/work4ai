<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/vsag · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/vsag/constants.h](include/vsag/constants.h)
- [include/vsag/index.h](include/vsag/index.h)
- [include/vsag/index_features.h](include/vsag/index_features.h)
- [src/algorithm/brute_force.cpp](src/algorithm/brute_force.cpp)
- [src/algorithm/brute_force.h](src/algorithm/brute_force.h)
- [src/algorithm/hgraph.cpp](src/algorithm/hgraph.cpp)
- [src/algorithm/hgraph.h](src/algorithm/hgraph.h)
- [src/algorithm/hgraph_parameter.cpp](src/algorithm/hgraph_parameter.cpp)
- [src/algorithm/hgraph_parameter.h](src/algorithm/hgraph_parameter.h)
- [src/algorithm/hnswlib/algorithm_interface.h](src/algorithm/hnswlib/algorithm_interface.h)
- [src/algorithm/hnswlib/hnswalg.cpp](src/algorithm/hnswlib/hnswalg.cpp)
- [src/algorithm/hnswlib/hnswalg.h](src/algorithm/hnswlib/hnswalg.h)
- [src/algorithm/hnswlib/hnswalg_static.h](src/algorithm/hnswlib/hnswalg_static.h)
- [src/algorithm/inner_index_interface.cpp](src/algorithm/inner_index_interface.cpp)
- [src/algorithm/inner_index_interface.h](src/algorithm/inner_index_interface.h)
- [src/algorithm/ivf.cpp](src/algorithm/ivf.cpp)
- [src/algorithm/ivf.h](src/algorithm/ivf.h)
- [src/constants.cpp](src/constants.cpp)
- [src/index/hnsw.cpp](src/index/hnsw.cpp)
- [src/index/hnsw.h](src/index/hnsw.h)
- [src/index/hnsw_test.cpp](src/index/hnsw_test.cpp)
- [src/index/index_impl.h](src/index/index_impl.h)
- [src/inner_string_params.h](src/inner_string_params.h)
- [tests/test_brute_force.cpp](tests/test_brute_force.cpp)
- [tests/test_hgraph.cpp](tests/test_hgraph.cpp)
- [tests/test_index.cpp](tests/test_index.cpp)
- [tests/test_index.h](tests/test_index.h)
- [tests/test_index_old.cpp](tests/test_index_old.cpp)
- [tests/test_ivf.cpp](tests/test_ivf.cpp)

</details>



## Purpose and Scope

This document provides a comprehensive overview of VSAG (Vector Similarity search with Approximation and Graph), a high-performance vector indexing library designed for similarity search operations. It introduces the library's architecture, key features, performance characteristics, available index algorithms, and real-world adoption.

For detailed information about specific topics:
- Getting started with installation and basic usage: see [Getting Started](#1.1)
- Understanding fundamental concepts like `Index`, `Dataset`, and parameters: see [Core Concepts](#1.2)
- Deep dives into specific index algorithms: see [Index Algorithms](#2)
- Development and contribution guidelines: see [Development Guide](#5)

**Sources:** [README.md:1-145](), [DEVELOPMENT.md:1-93]()

---

## What is VSAG

VSAG is a vector indexing library that enables efficient similarity search across large-scale vector datasets, including those that cannot fit entirely in memory. The library provides:

- **Multiple index algorithms** optimized for different use cases and scale requirements
- **Automatic parameter generation** based on vector dimensions and data scale
- **Production-ready C++ implementation** with Python bindings via `pyvsag`
- **State-of-the-art performance** exceeding previous SOTA algorithms

The library is developed by Ant Group's Vector Database Team and maintained as an open-source project with active community contributions.

**Sources:** [README.md:21-23](), [README.md:81-83]()

---

## Key Features

### High Performance

VSAG achieves significant performance improvements over existing solutions:

| Comparison | Performance Gain | Test Conditions |
|------------|------------------|-----------------|
| vs. Glass (previous SOTA) | **>100% QPS improvement** | GIST-960-euclidean, 90% recall |
| vs. HNSWLIB (baseline) | **>300% QPS improvement** | GIST-960-euclidean, 90% recall |

Testing conducted on AWS r6i.16xlarge instances with single-CPU configuration and hyperthreading disabled, using `--parallelism 31` on [ann-benchmarks.com](https://ann-benchmarks.com/).

**Sources:** [README.md:25-31]()

### Advanced Optimizations

- **SIMD Acceleration**: Hierarchical fallback chain supporting AVX512 → AVX2 → AVX → SSE → Generic implementations
- **Multiple Quantization Schemes**: FP32, FP16, BF16, SQ8, SQ4, Product Quantization (PQ), RaBitQ
- **Flexible Graph Structures**: NSW, ODescent, Vamana, SparseGraph with deletion support
- **Concurrent Operations**: Fine-grained locking with per-node `PointsMutex` for simultaneous search and build
- **Disk-based Indexing**: DiskANN implementation for datasets exceeding memory capacity

**Sources:** Diagram 1, Diagram 3, Diagram 6 from high-level architecture

### Language Support

- **C++11/C++17**: Primary implementation with CMake integration
- **Python**: `pyvsag` package available via PyPI with PyBind11 bindings
- **Cross-platform**: Supports x86_64 and aarch64 architectures

**Sources:** [README.md:13-14](), [README.md:34-59](), [DEVELOPMENT.md:23-36]()

---

## Architecture Overview

VSAG employs a three-tier architecture that separates public contracts, adaptation logic, and pluggable index implementations:

```mermaid
graph TB
    subgraph PublicAPI["Public API Layer"]
        Factory["vsag::Factory"]
        Index["vsag::Index"]
        Dataset["vsag::Dataset"]
        Constants["vsag::constants"]
    end
    
    subgraph AdapterLayer["Adapter Layer"]
        IndexImpl["vsag::IndexImpl&lt;T&gt;"]
    end
    
    subgraph CoreImpl["Core Index Implementations (InnerIndexInterface)"]
        HGraph["vsag::HGraph"]
        HNSW["vsag::HNSW"]
        IVF["vsag::IVF"]
        Pyramid["vsag::Pyramid"]
        SINDI["vsag::SINDI"]
        BruteForce["vsag::BruteForce"]
    end
    
    subgraph SharedComp["Shared Components"]
        InnerIndexInterface["InnerIndexInterface"]
        FlattenInterface["FlattenInterface"]
        GraphInterface["GraphInterface"]
        LabelTable["LabelTable"]
        BasicSearcher["BasicSearcher"]
    end
    
    Factory -->|"CreateIndex(name, json)"| IndexImpl
    IndexImpl -->|"wraps"| Index
    IndexImpl -->|"delegates to"| InnerIndexInterface
    
    InnerIndexInterface <|-- HGraph
    InnerIndexInterface <|-- HNSW
    InnerIndexInterface <|-- IVF
    InnerIndexInterface <|-- Pyramid
    InnerIndexInterface <|-- SINDI
    InnerIndexInterface <|-- BruteForce
    
    HGraph -->|"uses"| FlattenInterface
    HGraph -->|"uses"| GraphInterface
    HGraph -->|"uses"| LabelTable
    HGraph -->|"uses"| BasicSearcher
    
    HNSW -->|"uses"| GraphInterface
    IVF -->|"uses"| FlattenInterface
```

**Figure 1: VSAG Three-Tier Architecture**

### Three-Tier Architecture Details

The architecture follows this pattern: **`Index` → `IndexImpl<T>` → `InnerIndexInterface`**

| Layer | Key Classes | File Locations | Responsibilities |
|-------|-------------|----------------|------------------|
| **Public API** | `vsag::Index`<br/>`vsag::Factory`<br/>`vsag::Dataset` | [include/vsag/index.h]()<br/>[include/vsag/factory.h]()<br/>[include/vsag/dataset.h]() | User-facing interface, index creation via factory pattern, data containers |
| **Adapter** | `vsag::IndexImpl<T>` | [src/index/index_impl.h:29-30]() | Template-based wrapper that performs error handling, parameter validation, and immutability checks before delegating to concrete implementations |
| **Internal Implementation** | `vsag::InnerIndexInterface`<br/>`vsag::HGraph`<br/>`vsag::HNSW`<br/>`vsag::IVF` | [src/algorithm/inner_index_interface.h:62]()<br/>[src/algorithm/hgraph.h:48]()<br/>[src/index/hnsw.h]()<br/>[src/algorithm/ivf.h]() | Algorithm-specific indexing, search logic, and graph management |

### Parameter Mapping Flow

Index creation follows this data flow:

1. User provides JSON string with public parameter keys from `vsag::constants` ([include/vsag/constants.h:19-218]())
2. `Factory::CreateIndex()` routes to appropriate `IndexImpl<T>` constructor
3. `IndexImpl` calls static method `T::CheckAndMappingExternalParam()` ([src/index/index_impl.h:37]())
4. External parameters are mapped to internal parameter structures via `ConstParamMap` ([src/inner_string_params.h:174-254]())
5. Internal parameter objects (e.g., `HGraphParameter`, `IVFParameter`) are constructed and passed to the index implementation

**Sources:** [src/index/index_impl.h:29-50](), [src/algorithm/inner_index_interface.h:62-69](), [src/algorithm/hgraph.h:48](), [src/algorithm/hgraph.cpp:45-103](), [src/algorithm/ivf.h](), [include/vsag/constants.h:19-218](), [src/inner_string_params.h:174-254]()

---

## Index Algorithms

VSAG provides six primary index implementations, each optimized for different workload characteristics:

```mermaid
graph TB
    subgraph GraphBased["Graph-Based Indexes (Dense Vectors)"]
        HGraph["HGraph<br/>(vsag::HGraph)<br/>Hierarchical NSW"]
        HNSW["HNSW<br/>(vsag::HNSW)<br/>Multi-layer Graph"]
        Pyramid["Pyramid<br/>(vsag::Pyramid)<br/>Path-based Tree"]
    end
    
    subgraph PartitionBased["Partition-Based Indexes"]
        IVF["IVF<br/>(vsag::IVF)<br/>Inverted File"]
        SINDI["SINDI<br/>(vsag::SINDI)<br/>Sparse Vectors"]
    end
    
    subgraph Baseline["Baseline"]
        BruteForce["BruteForce<br/>(vsag::BruteForce)<br/>Exact Search"]
    end
```

**Figure 2: Index Algorithm Categories**

### Index Implementation Details

| Index | Class | Key Features | Primary Use Case |
|-------|-------|--------------|------------------|
| **HGraph** | `vsag::HGraph` | `route_graphs_` (hierarchical layers)<br/>`bottom_graph_` (NSW/ODescent)<br/>`basic_flatten_codes_` (quantization)<br/>`high_precise_codes_` (reorder) | Production workloads requiring highest performance with configurable memory-accuracy tradeoffs |
| **HNSW** | `vsag::HNSW` | `alg_hnsw_` (HierarchicalNSW)<br/>`use_static_` flag<br/>`conjugate_graph_` enhancement<br/>`use_reversed_edges_` | General-purpose ANN search with standard HNSW algorithm |
| **IVF** | `vsag::IVF` | `bucket_` (BucketInterface)<br/>`partition_strategy_` (IVFNearestPartition/GNOIMIPartition)<br/>`reorder_codes_` (optional) | Large-scale datasets with batch query patterns |
| **Pyramid** | `vsag::Pyramid` | Hierarchical tree structure<br/>Path-based routing<br/>Window-based organization | Filtered search with dynamic query routing |
| **SINDI** | `vsag::SINDI` | Sparse vector support<br/>Window-based term inverted lists<br/>`SparseTermDataCell` structure | Sparse vector inner product search |
| **BruteForce** | `vsag::BruteForce` | `inner_codes_` (FlattenInterface)<br/>Exhaustive linear scan | Exact search baseline for ground truth validation |

### Index Type Identifiers

Indexes are created using string identifiers defined in `vsag::constants`:

```cpp
// From include/vsag/constants.h
extern const char* const INDEX_HGRAPH;        // "hgraph"
extern const char* const INDEX_HNSW;          // "hnsw"
extern const char* const INDEX_IVF;           // "ivf"
extern const char* const INDEX_PYRAMID;       // "pyramid"
extern const char* const INDEX_SINDI;         // "sindi"
extern const char* const INDEX_BRUTE_FORCE;   // "brute_force"
```

For detailed documentation of each algorithm:
- HGraph: see [HGraph](#2.1)
- HNSW: see [HNSW](#2.2)
- IVF: see [IVF](#2.3)
- Pyramid: see [Pyramid](#2.4)
- SINDI: see [SINDI](#2.5)
- BruteForce: see [BruteForce](#2.6)

**Sources:** [src/algorithm/hgraph.h:48](), [src/algorithm/hgraph.cpp:45-103](), [src/index/hnsw.h](), [src/index/hnsw.cpp:53-103](), [src/algorithm/ivf.h](), [src/algorithm/ivf.cpp:240-275](), [src/algorithm/brute_force.h](), [src/algorithm/brute_force.cpp:38-63](), [include/vsag/constants.h:19-30](), [include/vsag/index.h:46]()

---

## Core Components

VSAG's architecture relies on several shared components that provide common functionality across all index implementations:

```mermaid
graph TB
    subgraph SIMDSys["SIMD System"]
        SIMDDispatch["SIMD Dispatch"]
        AVX512["AVX512"]
        AVX2["AVX2"]
        AVX["AVX"]
        SSE["SSE"]
        Generic["Generic"]
        
        SIMDDispatch -->|"fallback"| AVX512
        AVX512 -->|"fallback"| AVX2
        AVX2 -->|"fallback"| AVX
        AVX -->|"fallback"| SSE
        SSE -->|"fallback"| Generic
    end
    
    subgraph VectorStorage["Vector Storage"]
        FlattenInterface["FlattenInterface"]
        FlattenDataCell["FlattenDataCell"]
        FP32Quant["FP32Quantizer"]
        FP16Quant["FP16Quantizer"]
        SQ8Quant["SQ8Quantizer"]
        SQ4Quant["SQ4UniformQuantizer"]
        PQQuant["ProductQuantizer"]
        
        FlattenInterface -->|"uses"| FlattenDataCell
        FlattenDataCell -->|"quantization"| FP32Quant
        FlattenDataCell -->|"quantization"| FP16Quant
        FlattenDataCell -->|"quantization"| SQ8Quant
        FlattenDataCell -->|"quantization"| SQ4Quant
        FlattenDataCell -->|"quantization"| PQQuant
    end
    
    subgraph GraphStructures["Graph Structures"]
        GraphInterface["GraphInterface"]
        FlatGraphDataCell["FlatGraphDataCell"]
        SparseGraphDataCell["SparseGraphDataCell"]
        
        GraphInterface -->|"implements"| FlatGraphDataCell
        GraphInterface -->|"implements"| SparseGraphDataCell
    end
    
    subgraph SupportingInfra["Supporting Infrastructure"]
        LabelTable["LabelTable"]
        BasicSearcher["BasicSearcher"]
        ParallelSearcher["ParallelSearcher"]
        VisitedListPool["VisitedListPool"]
        PointsMutex["PointsMutex"]
        SafeThreadPool["SafeThreadPool"]
    end
```

**Figure 4: Core Component Architecture**

### Component Descriptions

| Component | Purpose | Key Classes/Files | Usage Example |
|-----------|---------|-------------------|---------------|
| **SIMD System** | Hardware-accelerated distance computation with runtime fallback | [src/simd/simd.h]()<br/>[src/simd/fp32_simd.h]() | `HGraph` uses SIMD via `FlattenInterface` for distance calculations during search |
| **Vector Storage** | Quantization and compressed storage | `FlattenInterface`<br/>`FlattenDataCell`<br/>Quantizer implementations | `HGraph::basic_flatten_codes_` stores compressed vectors; `high_precise_codes_` for reordering |
| **Graph Structures** | Neighbor connectivity management | `GraphInterface`<br/>`FlatGraphDataCell`<br/>`SparseGraphDataCell` | `HGraph::bottom_graph_` stores NSW or ODescent connectivity; `route_graphs_` for hierarchical layers |
| **Search Infrastructure** | Graph traversal and result management | `BasicSearcher`<br/>`ParallelSearcher`<br/>`VisitedListPool` | `HGraph::searcher_` performs greedy best-first search on graph structures |
| **ID Mapping** | External ↔ Internal ID translation with tombstone support | `LabelTable` | All indexes use `label_table_` to map user IDs to internal sequential IDs |
| **Concurrency Control** | Thread-safe operations with fine-grained locking | `PointsMutex`<br/>`SafeThreadPool`<br/>Various `std::shared_mutex` | `HGraph::neighbors_mutex_` provides per-point locking during concurrent add/search |

### Key Data Structures in HGraph

```cpp
// From src/algorithm/hgraph.h:334-384
class HGraph : public InnerIndexInterface {
private:
    FlattenInterfacePtr basic_flatten_codes_{nullptr};     // Compressed vectors
    FlattenInterfacePtr high_precise_codes_{nullptr};      // High-precision for reorder
    
    Vector<GraphInterfacePtr> route_graphs_;                // Hierarchical layers
    GraphInterfacePtr bottom_graph_{nullptr};               // Base NSW/ODescent graph
    
    BasicSearcherPtr searcher_;                             // Single-thread search
    ParallelSearcherPtr parallel_searcher_;                 // Multi-thread search
    
    InnerIdType entry_point_id_;                            // Graph entry point
    
    std::shared_ptr<VisitedListPool> pool_{nullptr};        // Visited tracking
    mutable MutexArrayPtr neighbors_mutex_;                 // Per-point locks
    
    std::atomic<uint64_t> total_count_{0};                  // Total vectors
    std::atomic<int64_t> delete_count_{0};                  // Deleted count
};
```

For detailed documentation:
- SIMD optimizations: see [SIMD Optimizations](#4.1)
- Vector storage and quantization: see [Vector Storage and I/O](#3.1) and [Quantization and Compression](#3.3)
- Graph structures: see [Graph Structures](#3.2)
- Serialization: see [Serialization](#3.4)
- Concurrency: see [Concurrency and Thread Safety](#4.4)

**Sources:** [src/algorithm/hgraph.h:334-384](), [src/algorithm/hgraph.cpp:45-103](), [src/datacell/flatten_interface.h](), [src/datacell/graph_interface.h](), [src/impl/searcher/basic_searcher.h](), [src/impl/label_table.h](), [src/utils/lock_strategy.h]()

---

## Real-World Adoption

VSAG is deployed in production environments across multiple database and analytics platforms:

| Organization | Product | Use Case |
|--------------|---------|----------|
| **OceanBase** | [OceanBase](https://github.com/oceanbase/oceanbase) | Distributed database vector search |
| **TuGraph** | [TuGraph](https://github.com/TuGraph-family/tugraph-db) | Graph database similarity queries |
| **GreptimeDB** | [GreptimeDB](https://github.com/GreptimeTeam/greptimedb) | Time-series database vector indexing |
| **Alibaba Cloud** | [Hologres](https://www.aliyun.com/product/bigdata/hologram) | Real-time data warehouse |
| **Alibaba Cloud** | [PolarDB](https://www.aliyun.com/product/polardb/mysql) | Cloud-native database |

**Sources:** [README.md:69-76]()

---

## Technical Publications

VSAG's algorithms and optimizations are documented in peer-reviewed academic publications:

1. **VSAG: An Optimized Search Framework for Graph-based Approximate Nearest Neighbor Search** (VLDB 2025)
   - Describes HGraph's hierarchical architecture and performance optimizations
   - [README.md:108-110]()

2. **Effective and General Distance Computation for Approximate Nearest Neighbor Search** (ICDE 2025)
   - Details SIMD optimization strategies and distance computation methods
   - [README.md:112-114]()

3. **SINDI: an Efficient Index for Approximate Maximum Inner Product Search on Sparse Vectors** (arxiv 2025)
   - Presents window-based partitioning for sparse vector search
   - [README.md:116-118]()

4. **EnhanceGraph: A Continuously Enhanced Graph-based Index** (arxiv 2025)
   - Explains conjugate graph enhancement techniques
   - [README.md:120-122]()

**Sources:** [README.md:106-127]()

---

## Getting Started

### Quick Integration

VSAG integrates with C++ projects via CMake's FetchContent:

```cmake
include(FetchContent)
FetchContent_Declare(
  vsag
  GIT_REPOSITORY https://github.com/antgroup/vsag
  GIT_TAG main
)
FetchContent_MakeAvailable(vsag)
target_link_libraries(your_target PRIVATE vsag)
```

### Python Installation

```bash
pip install pyvsag
```

### Index Creation Flow

The typical index creation and usage flow involves these key classes:

```mermaid
sequenceDiagram
    participant User
    participant Factory as vsag::Factory
    participant IndexImpl as IndexImpl&lt;HGraph&gt;
    participant HGraph as vsag::HGraph
    participant Dataset as vsag::Dataset

    User->>Factory: CreateIndex("hgraph", json_params)
    Factory->>IndexImpl: new IndexImpl&lt;HGraph&gt;(json, common_param)
    IndexImpl->>HGraph: CheckAndMappingExternalParam(json)
    HGraph-->>IndexImpl: HGraphParameterPtr
    IndexImpl->>HGraph: new HGraph(param_ptr, common_param)
    HGraph-->>IndexImpl: constructed
    IndexImpl-->>Factory: IndexPtr
    Factory-->>User: tl::expected&lt;IndexPtr&gt;
    
    User->>Dataset: Dataset::Make()
    Dataset-->>User: DatasetPtr
    User->>IndexImpl: Build(dataset)
    IndexImpl->>HGraph: Build(dataset)
    HGraph->>HGraph: Train(dataset)
    HGraph->>HGraph: Add(dataset) or build_by_odescent(dataset)
    HGraph-->>IndexImpl: vector&lt;failed_ids&gt;
    IndexImpl-->>User: tl::expected&lt;vector&lt;int64_t&gt;&gt;
    
    User->>IndexImpl: KnnSearch(query, k, params)
    IndexImpl->>HGraph: KnnSearch(query, k, params, filter)
    HGraph->>HGraph: search_one_graph() on route_graphs_
    HGraph->>HGraph: search_one_graph() on bottom_graph_
    HGraph-->>IndexImpl: DatasetPtr (results)
    IndexImpl-->>User: tl::expected&lt;DatasetPtr&gt;
```

**Figure 3: Index Creation and Search Sequence**

### Example Usage

Basic index creation and search:

```cpp
// C++ example
#include "vsag/vsag.h"

// Create index via Factory
auto index_result = vsag::Factory::CreateIndex("hgraph", parameters_json);
if (!index_result.has_value()) {
    // Handle error
}
auto index = index_result.value();

// Build index
auto build_result = index->Build(dataset);

// Search
auto search_result = index->KnnSearch(query, k, search_params);
if (search_result.has_value()) {
    auto results = search_result.value();
    auto ids = results->GetIds();
    auto distances = results->GetDistances();
}
```

For comprehensive examples and tutorials:
- C++ examples: [examples/cpp/]()
- Python examples: [examples/python/]()
- Detailed getting started guide: see [Getting Started](#1.1)

**Sources:** [src/index/index_impl.h:35-40](), [src/algorithm/hgraph.cpp:45-103](), [src/algorithm/hgraph.cpp:116-130](), [src/algorithm/hgraph.cpp:740-761](), [include/vsag/index.h:59-70]()

---

## Development and Contribution

### Build System

VSAG uses Make as a user-friendly interface over CMake:

```bash
make debug      # Build with debug symbols
make release    # Build optimized release
make test       # Run unit tests
make asan       # Build with AddressSanitizer
make tsan       # Build with ThreadSanitizer
make cov        # Generate code coverage report
make pyvsag     # Build Python bindings
```

### Quality Standards

- **Code Coverage**: ≥90% required for pull requests
- **Sanitizers**: ASan and TSan checks in CI/CD pipeline
- **Testing**: Unit tests co-located with source code, functional tests in `tests/`
- **Code Style**: Based on Google C++ Style Guide with 4-space indentation

### CI/CD Pipeline

- **CircleCI**: Pull request validation
- **GitHub Actions**: ASan/TSan/coverage matrix testing across x86_64 and aarch64
- **Docker**: Consistent build environments with `vsaglib/vsag:ubuntu` image

For detailed development information:
- Build system: see [Build System](#5.1)
- Testing framework: see [Testing Framework](#5.2)
- CI/CD pipeline: see [CI/CD Pipeline](#5.3)
- Contributing guidelines: [CONTRIBUTING.md]()

**Sources:** [DEVELOPMENT.md:1-93](), [CONTRIBUTING.md:1-108](), [README.md:80-84]()

---

## System Requirements

### Runtime Requirements

| Component | Minimum Version |
|-----------|----------------|
| Operating System | Ubuntu 20.04+ or CentOS 7+ |
| Compiler | GCC 9.4.0+ or Clang 13.0.0+ |
| C++ Standard | C++11 (C++17 recommended) |
| Python | 3.6+ (for pyvsag) |

### Dependencies

- OpenMP (omp)
- libaio (aio)
- gfortran
- curl

### Optional Features

- AVX512/AVX2/AVX/SSE CPU extensions for SIMD acceleration
- CUDA-capable GPU for accelerated index building (planned v0.16)
- NEON instruction support for ARM platforms (planned v0.16)

**Sources:** [DEVELOPMENT.md:24-36](), [README.md:93-105]()

---

## API Overview

### Factory Pattern

Index creation follows a factory pattern with error handling:

```cpp
// From include/vsag/index.h and src/index/factory.cpp
auto index = vsag::Factory::CreateIndex(
    "hgraph",           // Index type: hgraph, hnsw, ivf, pyramid, sindi, brute_force
    parameters_json     // JSON configuration string
);
// Returns: tl::expected<IndexPtr, Error>
```

Available index type strings are defined in [include/vsag/constants.h:19-30]():
- `vsag::INDEX_HGRAPH` → "hgraph"
- `vsag::INDEX_HNSW` → "hnsw"  
- `vsag::INDEX_IVF` → "ivf"
- `vsag::INDEX_PYRAMID` → "pyramid"
- `vsag::INDEX_SINDI` → "sindi"
- `vsag::INDEX_BRUTE_FORCE` → "brute_force"

### Core Operations

All operations return `tl::expected<T, Error>` for explicit error handling:

| Operation | Method Signature | Description | Returns on Success |
|-----------|-----------------|-------------|-------------------|
| **Build** | `Build(const DatasetPtr& base)` | Build index from scratch with all vectors | `std::vector<int64_t>` (failed IDs) |
| **Add** | `Add(const DatasetPtr& base)` | Incrementally add vectors to existing index | `std::vector<int64_t>` (failed IDs) |
| **Train** | `Train(const DatasetPtr& data)` | Train quantizers/partitions before building | `void` |
| **KNN Search** | `KnnSearch(query, k, params)` | Find k nearest neighbors | `DatasetPtr` with IDs and distances |
| **Range Search** | `RangeSearch(query, radius, params)` | Find all neighbors within radius | `DatasetPtr` with IDs and distances |
| **Remove** | `Remove(int64_t id)` | Mark vector for deletion (if supported) | `bool` (success) |
| **UpdateId** | `UpdateId(old_id, new_id)` | Change vector's external ID | `bool` (success) |
| **Serialize** | `Serialize()` | Persist index to BinarySet | `BinarySet` |
| **Deserialize** | `Deserialize(binary_set)` | Load index from BinarySet | `void` |

### Dataset Structure

```cpp
// Creating a dataset
auto dataset = vsag::Dataset::Make();
dataset->NumElements(num)         // Number of vectors
       ->Dim(dim)                 // Dimension
       ->Ids(ids_ptr)             // External IDs (int64_t*)
       ->Float32Vectors(vec_ptr)  // Float vectors (float*)
       ->Owner(false);            // Memory ownership
```

Dataset fields are defined in [include/vsag/constants.h:32-42]():
- `vsag::NUM_ELEMENTS` → "num_elements"
- `vsag::DIM` → "dim"
- `vsag::IDS` → "ids"
- `vsag::FLOAT32_VECTORS` → "f32_vectors"
- `vsag::DISTS` → "dists"

For complete API documentation:
- Factory and index creation: see [Factory and Index Creation](#6.1)
- Index operations: see [Index Operations](#6.2)
- Dataset structure: see [Dataset and Data Types](#6.3)
- Parameters: see [Parameters and Configuration](#6.4)

**Sources:** [include/vsag/index.h:59-229](), [include/vsag/constants.h:19-42](), [src/index/index_impl.h:72-88](), [src/algorithm/inner_index_interface.h:76-86]()

---

## Roadmap

### Upcoming Features

| Version | Release Date | Key Features |
|---------|-------------|--------------|
| **v0.15** | April 2025 | Sparse vector search support, pluggable PQ in datacell |
| **v0.16** | May 2025 | NEON acceleration (ARM), GPU-accelerated index building, parameter optimizer |
| **v0.17** | June 2025 | AMX acceleration (Intel), attribute storage, graph compression |

**Sources:** [README.md:93-105]()

---

## License

VSAG is licensed under the Apache License 2.0.

**Sources:** [README.md:142-143]()

---

