# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)
- [include/vsag/constants.h](include/vsag/constants.h)
- [include/vsag/index.h](include/vsag/index.h)
- [include/vsag/index_features.h](include/vsag/index_features.h)
- [src/algorithm/hgraph.cpp](src/algorithm/hgraph.cpp)
- [src/algorithm/hgraph.h](src/algorithm/hgraph.h)
- [src/algorithm/hgraph_parameter.cpp](src/algorithm/hgraph_parameter.cpp)
- [src/algorithm/hgraph_parameter.h](src/algorithm/hgraph_parameter.h)
- [src/algorithm/inner_index_interface.cpp](src/algorithm/inner_index_interface.cpp)
- [src/algorithm/inner_index_interface.h](src/algorithm/inner_index_interface.h)
- [src/constants.cpp](src/constants.cpp)
- [src/index/index_impl.h](src/index/index_impl.h)
- [src/inner_string_params.h](src/inner_string_params.h)
- [tests/test_hgraph.cpp](tests/test_hgraph.cpp)
- [tests/test_index.cpp](tests/test_index.cpp)
- [tests/test_index.h](tests/test_index.h)

</details>



This document provides a quick introduction to VSAG (Vector Similarity Search and Graph), covering basic installation, core concepts, and simple usage examples to help you get started with the library.

For detailed information about specific index algorithms, see [Index Algorithms](#2). For comprehensive API documentation, see [API Reference](#6). For development setup and building from source, see [Build System](#5.1).

## What is VSAG

VSAG is a high-performance vector indexing library for similarity search. It enables efficient nearest neighbor search across vector datasets of various sizes, including those exceeding available memory. VSAG is written in C++ with a Python wrapper (`pyvsag`), designed for production use in databases and AI applications.

**Key Features:**
- **HGraph algorithm** - Primary index achieving 2x speed over previous state-of-the-art at 90% recall
- **Multiple index types** - HNSW, DiskANN, IVF, Pyramid, and BruteForce options
- **Quantization support** - FP32, FP16, SQ8, SQ4, PQ for memory efficiency
- **Disk-based indexing** - Handle datasets larger than RAM with DiskANN
- **SIMD acceleration** - Optimized for AVX512, AVX2, AVX, SSE with automatic fallback
- **Production-ready** - Used by OceanBase, TuGraph, GreptimeDB, Hologres, PolarDB

Sources: [README.md:21-27](), [README.md:69-75]()

## Quick Start: 5-Minute Tutorial

VSAG provides both C++ and Python interfaces. Here's the fastest way to get started with each.

### Python Quick Start

```python
# Install
pip install pyvsag

# Create index and search (complete example)
import pyvsag
import numpy as np

# Generate sample data
dimension = 128
num_vectors = 1000
vectors = np.random.rand(num_vectors, dimension).astype('float32')
ids = np.arange(num_vectors)

# Create HNSW index
index = pyvsag.Index('hnsw', '{"dim": 128, "metric_type": "l2", '
                              '"hnsw": {"max_degree": 16, "ef_construction": 200}}')

# Build index
index.build(vectors, ids)

# Search
query = np.random.rand(1, dimension).astype('float32')
k = 10
result_ids, result_dists = index.knn_search(query, k, '{"hnsw": {"ef_search": 100}}')
print(f"Top-{k} neighbors: {result_ids[0]}")
```

See [examples/python/example_hnsw.py]() for complete Python examples.

### C++ Quick Start

```cpp
// Compile with: g++ -std=c++11 example.cpp -lvsag

#include <vsag/vsag.h>
#include <iostream>

int main() {
    // Create index
    std::string params = R"(
        {"dim": 128, "metric_type": "l2",
         "hnsw": {"max_degree": 16, "ef_construction": 200}}
    )";
    auto index = vsag::Factory::CreateIndex("hnsw", params).value();
    
    // Prepare data
    int64_t num = 1000, dim = 128;
    auto ids = new int64_t[num];
    auto vectors = new float[dim * num];
    // ... fill with data ...
    
    auto dataset = vsag::Dataset::Make();
    dataset->NumElements(num)->Dim(dim)->Ids(ids)->Float32Vectors(vectors);
    
    // Build and search
    index->Build(dataset);
    auto query = vsag::Dataset::Make();
    // ... prepare query ...
    auto result = index->KnnSearch(query, 10, 
                                   R"({"hnsw": {"ef_search": 100}})");
    
    return 0;
}
```

See [examples/cpp/101_index_hnsw.cpp]() and [examples/cpp/103_index_hgraph.cpp]() for complete C++ examples.

Sources: [examples/python/example_hnsw.py](), [examples/cpp/101_index_hnsw.cpp:1-100](), [README.md:61-64]()

## Installation

### Python Installation

Install via pip (simplest method):

```bash
pip install pyvsag
```

Verify installation:

```python
import pyvsag
print(pyvsag.__version__)
```

Sources: [README.md:12-17]()

### C++ Installation

**Option 1: CMake FetchContent (Recommended)**

Add to your `CMakeLists.txt`:

```cmake
cmake_minimum_required(VERSION 3.11)
project(myproject)

set(CMAKE_CXX_STANDARD 11)

# Fetch VSAG
include(FetchContent)
FetchContent_Declare(
  vsag
  GIT_REPOSITORY https://github.com/antgroup/vsag
  GIT_TAG main
)
FetchContent_MakeAvailable(vsag)

# Link your executable
add_executable(myapp src/main.cpp)
target_link_libraries(myapp PRIVATE vsag)
```

**Option 2: Build and Install from Source**

```bash
# Clone repository
git clone https://github.com/antgroup/vsag.git
cd vsag

# Build release version (uses CMake + Makefile)
make release

# Or build debug version with tests
make debug

# Install system-wide (requires sudo)
sudo make install
```

The `Makefile` provides convenient targets:
- `make debug` - Build with debug symbols and enable tests [Makefile:44-47]()
- `make release` - Build optimized release version [Makefile:121-124]()
- `make test` - Build and run unit tests [Makefile:49-55]()
- `make asan` - Build with AddressSanitizer [Makefile:57-60]()
- `make tsan` - Build with ThreadSanitizer [Makefile:68-71]()

**Option 3: Pre-built Packages**

Download pre-compiled libraries from [GitHub Releases](https://github.com/antgroup/vsag/releases).

Sources: [README.md:34-59](), [DEVELOPMENT.md:46-77](), [Makefile:44-124]()

### Build Requirements

For building from source:
- **OS**: Ubuntu 20.04+, CentOS 7+
- **Compiler**: GCC 9.4.0+ or Clang 13.0.0+
- **CMake**: 3.18.0+
- **Dependencies**: gfortran, python3.6+, libomp, libaio, libcurl

Install dependencies:

```bash
# Ubuntu/Debian
./scripts/deps/install_deps_ubuntu.sh

# CentOS/AliyunOS
./scripts/deps/install_deps_centos.sh
```

Build options can be controlled via environment variables before running `make`:
- `VSAG_ENABLE_TESTS=ON/OFF` - Enable test building (default: ON)
- `VSAG_ENABLE_INTEL_MKL=ON/OFF` - Enable Intel MKL (default: ON)
- `VSAG_ENABLE_LIBAIO=ON/OFF` - Enable libaio support (default: ON)
- `COMPILE_JOBS=N` - Number of parallel compilation jobs (default: 6)

Sources: [DEVELOPMENT.md:22-44](), [Makefile:1-14](), [CMakeLists.txt:51-76]()

## Basic Usage Flow

The typical workflow for using VSAG follows these steps:

**VSAG Usage Flow**

```mermaid
graph TB
    CreateIndex["1. Create Index<br/>vsag::Factory::CreateIndex()"]
    PrepareData["2. Prepare Data<br/>vsag::Dataset::Make()"]
    BuildIndex["3. Build Index<br/>index->Build(dataset)"]
    Search["4. Search<br/>index->KnnSearch(query, k, params)"]
    Serialize["5. Save/Load<br/>index->Serialize() / Deserialize()"]
    
    CreateIndex --> PrepareData
    PrepareData --> BuildIndex
    BuildIndex --> Search
    Search --> Serialize
```

### Core Classes and Architecture

VSAG uses a three-tier architecture that separates public API from internal implementation:

**Three-Tier Index Architecture**

```mermaid
graph TB
    UserApp["User Application"]
    Factory["vsag::Factory<br/>(Factory Pattern)"]
    Index["vsag::Index<br/>(Public Interface)"]
    IndexImpl["vsag::IndexImpl&lt;T&gt;<br/>(Adapter Template)"]
    InnerIndex["InnerIndexInterface<br/>(Internal Base Class)"]
    HGraph["HGraph<br/>(Concrete Implementation)"]
    HNSW["HNSW<br/>(Concrete Implementation)"]
    IVF["IVF<br/>(Concrete Implementation)"]
    
    UserApp --> Factory
    Factory --> Index
    Index --> IndexImpl
    IndexImpl --> InnerIndex
    InnerIndex --> HGraph
    InnerIndex --> HNSW
    InnerIndex --> IVF
```

**Core Classes**

| Class | Location | Purpose | Key Methods |
|-------|----------|---------|-------------|
| `vsag::Factory` | [include/vsag/factory.h]() | Static factory for creating indexes | `CreateIndex(type, params)` |
| `vsag::Index` | [include/vsag/index.h:59-400]() | Public interface for all index types | `Build()`, `KnnSearch()`, `RangeSearch()`, `Serialize()` |
| `vsag::IndexImpl<T>` | [src/index/index_impl.h:30-350]() | Template adapter wrapping internal index | Constructor, error handling wrapper |
| `vsag::InnerIndexInterface` | [src/algorithm/inner_index_interface.h:62-400]() | Internal base class for algorithms | Virtual methods for index operations |
| `vsag::Dataset` | [include/vsag/dataset.h]() | Container for vectors and metadata | `Make()`, `NumElements()`, `Dim()`, `Ids()`, `Float32Vectors()` |
| `vsag::HGraph` | [src/algorithm/hgraph.h:48-385]() | HGraph algorithm implementation | `Add()`, `Build()`, `KnnSearch()`, `Train()` |

Sources: [include/vsag/factory.h](), [include/vsag/index.h:59-400](), [src/index/index_impl.h:30-350](), [src/algorithm/inner_index_interface.h:62-400](), [src/algorithm/hgraph.h:48-385]()

## Complete C++ Example

Here's a complete working example demonstrating the essential VSAG workflow:

### Step-by-Step Example

```cpp
#include <vsag/vsag.h>
#include <iostream>
#include <random>

int main() {
    // Step 1: Create index with HNSW algorithm
    std::string params = R"({
        "dtype": "float32",
        "metric_type": "l2",
        "dim": 128,
        "hnsw": {
            "max_degree": 16,
            "ef_construction": 200
        }
    })";
    
    auto index = vsag::Factory::CreateIndex("hnsw", params).value();
    
    // Step 2: Prepare dataset
    int64_t num_vectors = 1000;
    int64_t dim = 128;
    auto ids = new int64_t[num_vectors];
    auto vectors = new float[dim * num_vectors];
    
    std::mt19937 rng(47);
    std::uniform_real_distribution<> distrib;
    
    for (int64_t i = 0; i < num_vectors; ++i) {
        ids[i] = i;
        for (int64_t j = 0; j < dim; ++j) {
            vectors[i * dim + j] = distrib(rng);
        }
    }
    
    auto dataset = vsag::Dataset::Make();
    dataset->NumElements(num_vectors)
           ->Dim(dim)
           ->Ids(ids)
           ->Float32Vectors(vectors)
           ->Owner(false);
    
    // Step 3: Build index
    auto build_result = index->Build(dataset);
    if (!build_result.has_value()) {
        std::cerr << "Build failed: " << build_result.error().message << "\n";
        return 1;
    }
    
    std::cout << "Index built with " << index->GetNumElements() << " vectors\n";
    
    // Step 4: Prepare query
    auto query_vector = new float[dim];
    for (int64_t i = 0; i < dim; ++i) {
        query_vector[i] = distrib(rng);
    }
    
    auto query = vsag::Dataset::Make();
    query->NumElements(1)->Dim(dim)->Float32Vectors(query_vector)->Owner(true);
    
    // Step 5: Search
    std::string search_params = R"({"hnsw": {"ef_search": 100}})";
    int64_t k = 10;
    
    auto result = index->KnnSearch(query, k, search_params);
    if (result.has_value()) {
        std::cout << "Top-" << k << " neighbors:\n";
        for (int64_t i = 0; i < result.value()->GetDim(); ++i) {
            std::cout << "  ID: " << result.value()->GetIds()[i]
                      << ", Distance: " << result.value()->GetDistances()[i] << "\n";
        }
    }
    
    // Step 6: Save index (optional)
    auto binary_set = index->Serialize();
    if (binary_set.has_value()) {
        std::cout << "Index serialized successfully\n";
        // Save to file or storage...
    }
    
    delete[] ids;
    delete[] vectors;
    delete[] query_vector;
    
    return 0;
}
```

**Compile and run:**
```bash
g++ -std=c++11 example.cpp -lvsag -o example
./example
```

Sources: [examples/cpp/101_index_hnsw.cpp:1-150](), [src/index/hnsw.cpp:104-155]()

### Error Handling

VSAG uses `tl::expected<T, Error>` for error handling instead of exceptions:

```cpp
// Check if operation succeeded
auto result = index->Build(dataset);
if (result.has_value()) {
    // Success - use result.value()
    auto failed_ids = result.value();
} else {
    // Error - check result.error()
    std::cerr << "Error type: " << static_cast<int>(result.error().type) << "\n";
    std::cerr << "Message: " << result.error().message << "\n";
}
```

Sources: [include/vsag/errors.h:1-50](), [include/vsag/expected.hpp:1-100]()

## Choosing an Index Algorithm

VSAG provides multiple index algorithms, each suited for different scenarios:

**Index Algorithm Decision Tree**

```mermaid
graph TD
    Start["Choose Index"]
    DataSize{"Dataset Size"}
    Performance{"Priority"}
    MemoryFit{"Fits in<br/>Memory?"}
    
    HGraph["HGraph<br/>(Recommended)<br/>2x faster than SOTA"]
    HNSW["HNSW<br/>Mature & Stable"]
    DiskANN["DiskANN<br/>Disk-based"]
    IVF["IVF<br/>Bucket Partitioning"]
    BruteForce["BruteForce<br/>Exact Search"]
    
    Start --> DataSize
    DataSize -->|"< 10K vectors"| BruteForce
    DataSize -->|"10K - 10M"| MemoryFit
    DataSize -->|"> 10M"| DiskANN
    
    MemoryFit -->|Yes| Performance
    MemoryFit -->|No| DiskANN
    
    Performance -->|"Speed"| HGraph
    Performance -->|"Stability"| HNSW
    Performance -->|"Memory"| IVF
```

### Index Comparison

| Algorithm | Speed | Memory | Disk Support | Best For | Importance Score |
|-----------|-------|--------|--------------|----------|------------------|
| **HGraph** | ⭐⭐⭐⭐⭐ | Medium | ❌ | High-performance in-memory search | **243.77** |
| **HNSW** | ⭐⭐⭐⭐ | Medium | ❌ | General-purpose, production-stable | 104.45 |
| **IVF** | ⭐⭐⭐ | Low | ❌ | Memory-constrained environments | 106.83 |
| **DiskANN** | ⭐⭐⭐ | Low | ✅ | Large datasets (> memory) | 33.59 |
| BruteForce | ⭐ | Low | ❌ | Ground truth, small datasets | 106.83 |

Sources: Based on system architecture diagrams showing importance scores

### Creating Different Index Types

```cpp
// HGraph - Recommended for best performance
auto hgraph = vsag::Factory::CreateIndex("hgraph", R"({
    "dtype": "float32",
    "metric_type": "l2",
    "dim": 128,
    "index_param": {
        "base_quantization_type": "sq8",
        "max_degree": 24,
        "ef_construction": 200
    }
})").value();

// HNSW - Stable and widely used
auto hnsw = vsag::Factory::CreateIndex("hnsw", R"({
    "dtype": "float32",
    "metric_type": "l2",
    "dim": 128,
    "hnsw": {
        "max_degree": 16,
        "ef_construction": 200
    }
})").value();

// DiskANN - For large datasets
auto diskann = vsag::Factory::CreateIndex("diskann", R"({
    "dtype": "float32",
    "metric_type": "l2",
    "dim": 128,
    "diskann": {
        "max_degree": 32,
        "ef_construction": 200,
        "pq_dims": 32
    }
})").value();
```

Sources: [examples/cpp/103_index_hgraph.cpp:1-50](), [examples/cpp/101_index_hnsw.cpp:1-50](), [examples/cpp/102_index_diskann.cpp:1-50]()

## Understanding the Parameter Configuration System

VSAG uses a hierarchical parameter system that maps user-friendly external parameters to internal configuration structures.

### Parameter Flow Architecture

**Parameter Configuration Flow**

```mermaid
graph TB
    UserJSON["User JSON Parameters<br/>(External Keys)"]
    Constants["vsag::constants<br/>(Public API Keys)"]
    Mapping["CheckAndMappingExternalParam()<br/>(Parameter Mapper)"]
    InnerJSON["Internal JSON<br/>(Nested Structure)"]
    ParamObj["Parameter Object<br/>(e.g., HGraphParameter)"]
    IndexImpl["Index Implementation<br/>(e.g., HGraph)"]
    
    UserJSON --> Constants
    Constants --> Mapping
    Mapping --> InnerJSON
    InnerJSON --> ParamObj
    ParamObj --> IndexImpl
```

### External vs Internal Parameter Keys

VSAG provides public constants in [include/vsag/constants.h]() that map to internal keys in [src/inner_string_params.h]():

| External Key (Public) | Internal Key | Purpose |
|----------------------|--------------|---------|
| `vsag::INDEX_HGRAPH` | `INDEX_TYPE_HGRAPH` | Index type identifier |
| `vsag::HGRAPH_BASE_QUANTIZATION_TYPE` | `BASE_CODES_KEY` → `QUANTIZATION_PARAMS_KEY` → `TYPE_KEY` | Quantization type for base vectors |
| `vsag::HGRAPH_GRAPH_MAX_DEGREE` | `GRAPH_KEY` → `GRAPH_PARAM_MAX_DEGREE_KEY` | Graph maximum degree |
| `vsag::HGRAPH_BUILD_EF_CONSTRUCTION` | `EF_CONSTRUCTION_KEY` | Build-time search quality |
| `vsag::METRIC_L2` | Mapped to internal metric type | L2 distance metric |

The mapping is performed by `CheckAndMappingExternalParam()` in each index implementation. For HGraph, see [src/algorithm/hgraph.cpp:133-505]().

Sources: [include/vsag/constants.h:19-184](), [src/inner_string_params.h:24-256](), [src/algorithm/hgraph.cpp:133-505]()

### Common Parameters

**All Indexes Require These Base Parameters:**

```json
{
    "dtype": "float32",           // Data type: "float32", "int8", "float16"
    "metric_type": "l2",          // Distance metric: "l2", "ip", "cosine"
    "dim": 128                    // Vector dimension (must match your data)
}
```

**Parameter Constants Mapping:**
- `"dtype"` → Uses `PARAMETER_DTYPE` [src/constants.cpp:68]()
- `"metric_type"` → Uses `PARAMETER_METRIC_TYPE` [src/constants.cpp:70]()
- `"dim"` → Uses `PARAMETER_DIM` [src/constants.cpp:69]()

Sources: [src/constants.cpp:68-70](), [include/vsag/constants.h:64-66]()

### Index-Specific Parameters

**HNSW Parameters:**
```json
{
    "hnsw": {
        "max_degree": 16,         // HNSW_PARAMETER_M - Graph connectivity (12-64 typical)
        "ef_construction": 200,   // HNSW_PARAMETER_CONSTRUCTION - Build quality
        "ef_search": 100          // HNSW_PARAMETER_EF_RUNTIME - Search quality
    }
}
```

The `max_degree` parameter maps to `HNSW_PARAMETER_M` internally [include/vsag/constants.h:96]().

**HGraph Parameters (Nested Structure):**
```json
{
    "index_param": {
        "base_quantization_type": "sq8",  // Maps to BASE_CODES_KEY → QUANTIZATION_PARAMS_KEY → TYPE_KEY
        "max_degree": 24,                 // Maps to GRAPH_KEY → GRAPH_PARAM_MAX_DEGREE_KEY
        "ef_construction": 200,           // Maps to EF_CONSTRUCTION_KEY
        "use_reorder": true,              // Maps to USE_REORDER_KEY
        "graph_type": "nsw"               // Maps to GRAPH_KEY → GRAPH_TYPE_KEY
    }
}
```

The external HGraph parameters are mapped using the `ConstParamMap` defined in [src/algorithm/hgraph.cpp:134-415](). This mapping creates the internal nested structure required by `HGraphParameter::FromJson()` [src/algorithm/hgraph_parameter.cpp:38-127]().

Sources: [src/algorithm/hgraph.cpp:134-415](), [src/algorithm/hgraph_parameter.cpp:38-127](), [include/vsag/constants.h:96-178]()

### Search Parameters

Search parameters control the accuracy vs speed trade-off at query time:

**HNSW Search:**
```json
{
    "hnsw": {
        "ef_search": 100          // Higher = more accurate, slower (50-500 typical)
    }
}
```

**HGraph Search:**
```json
{
    "hgraph": {
        "ef_search": 100,         // Search quality parameter
        "use_extra_info_filter": false  // Enable extra info filtering
    }
}
```

These are parsed by index-specific search parameter classes:
- `HGraphSearchParameters::FromJson()` [src/algorithm/hgraph_parameter.cpp]()
- Constants: `HGRAPH_PARAMETER_EF_RUNTIME`, `HGRAPH_USE_EXTRA_INFO_FILTER` [include/vsag/constants.h:177-181]()

**Parameter Guidelines:**
- `ef_search` typically 50-500 (higher → better recall, slower)
- `max_degree` affects memory (4-8 bytes per edge per vector) and build time
- `ef_construction` affects build quality (trade build time for search quality)
- Higher `ef_construction` during build → better graph quality → better search performance

Sources: [src/algorithm/hgraph_parameter.cpp](), [include/vsag/constants.h:177-181](), [tests/test_hgraph.cpp:111-117]()

### Example: Full Parameter Specification

Complete HGraph index creation with all parameter levels:

```cpp
std::string params = R"({
    "dtype": "float32",
    "metric_type": "l2",
    "dim": 128,
    "index_param": {
        "base_quantization_type": "sq8",
        "max_degree": 96,
        "ef_construction": 500,
        "build_thread_count": 5,
        "graph_type": "nsw",
        "use_reorder": true,
        "precise_quantization_type": "fp32"
    }
})";

auto index = vsag::Factory::CreateIndex("hgraph", params).value();
```

This JSON is:
1. Parsed by `Factory::CreateIndex()` 
2. Mapped via `HGraph::CheckAndMappingExternalParam()` [src/algorithm/hgraph.cpp:133-505]()
3. Converted to `HGraphParameter` object [src/algorithm/hgraph_parameter.cpp:30-127]()
4. Used to construct `HGraph` instance [src/algorithm/hgraph.cpp:45-103]()

Sources: [src/algorithm/hgraph.cpp:45-103](), [src/algorithm/hgraph.cpp:133-505](), [src/algorithm/hgraph_parameter.cpp:30-127](), [tests/test_hgraph.cpp:136-250]()

## Python Usage Example

Complete Python example demonstrating VSAG integration:

```python
import pyvsag
import numpy as np

# Create index
params = {
    "dtype": "float32",
    "metric_type": "l2",
    "dim": 128,
    "hnsw": {
        "max_degree": 16,
        "ef_construction": 200
    }
}

index = pyvsag.Index('hnsw', str(params))

# Prepare data
num_vectors = 1000
dim = 128
vectors = np.random.rand(num_vectors, dim).astype('float32')
ids = np.arange(num_vectors, dtype=np.int64)

# Build index
failed_ids = index.build(vectors, ids)
print(f"Index built, failed IDs: {failed_ids}")

# Search
query = np.random.rand(1, dim).astype('float32')
k = 10
search_params = {"hnsw": {"ef_search": 100}}

result_ids, result_dists = index.knn_search(query, k, str(search_params))

print(f"Top-{k} neighbors:")
for i in range(k):
    print(f"  ID: {result_ids[0][i]}, Distance: {result_dists[0][i]}")

# Save and load
index.serialize('/tmp/index.bin')
new_index = pyvsag.Index('hnsw', str(params))
new_index.deserialize('/tmp/index.bin')
```

### Key Differences from C++

| Feature | Python | C++ |
|---------|--------|-----|
| Index creation | `pyvsag.Index(type, params)` | `vsag::Factory::CreateIndex(type, params)` |
| Data format | NumPy arrays | Raw pointers + Dataset wrapper |
| Error handling | Python exceptions | `tl::expected<T, Error>` |
| Search results | Tuple of arrays | `Dataset` object |

Sources: [examples/python/example_hnsw.py:1-100](), [python_bindings/]()

## Next Steps

After completing this getting started guide, explore these areas:

1. **Index Algorithms** - Learn about specific algorithms and their optimizations ([Index Algorithms](#2))
2. **Advanced Features** - Explore filtering, range search, and custom allocators ([Advanced Features](#7.2))
3. **Performance Tuning** - Optimize parameters for your use case ([Performance Tuning](#7.3))
4. **API Reference** - Comprehensive documentation of all classes and methods ([API Reference](#6))

### Example Programs

The repository includes comprehensive examples in [examples/cpp/]():
- Basic index usage: `101_index_hnsw.cpp`, `103_index_hgraph.cpp`
- Advanced features: `301_feature_filter.cpp`, `302_feature_range_search.cpp`
- Custom components: `201_custom_allocator.cpp`, `202_custom_logger.cpp`

Sources: [examples/cpp/CMakeLists.txt:1-75](), [README.md:59-63]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/vsag/constants.h](include/vsag/constants.h)
- [include/vsag/index.h](include/vsag/index.h)
- [include/vsag/index_features.h](include/vsag/index_features.h)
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
- [src/constants.cpp](src/constants.cpp)
- [src/index/hnsw.cpp](src/index/hnsw.cpp)
- [src/index/hnsw.h](src/index/hnsw.h)
- [src/index/hnsw_test.cpp](src/index/hnsw_test.cpp)
- [src/index/index_impl.h](src/index/index_impl.h)
- [src/inner_string_params.h](src/inner_string_params.h)
- [tests/test_hgraph.cpp](tests/test_hgraph.cpp)
- [tests/test_index.cpp](tests/test_index.cpp)
- [tests/test_index.h](tests/test_index.h)
- [tests/test_index_old.cpp](tests/test_index_old.cpp)

</details>



This page explains the fundamental architectural concepts in vsag, focusing on the three-tier index architecture, the contract defined by `InnerIndexInterface`, index feature capabilities, and the parameter mapping system. For details on specific index implementations, see [Index Algorithms](#2). For parameter configuration details, see [Parameters and Configuration](#6.4).

---

## Three-Tier Index Architecture

The vsag index system employs a three-layer architecture that separates public API, type erasure, and internal implementation:

```mermaid
graph TB
    subgraph "Layer 1: Public API"
        Index["vsag::Index<br/>(Abstract Interface)"]
    end
    
    subgraph "Layer 2: Adapter"
        IndexImpl["IndexImpl&lt;T&gt;<br/>(Template Adapter)"]
    end
    
    subgraph "Layer 3: Internal Implementation"
        InnerInterface["InnerIndexInterface<br/>(Internal Base Class)"]
        HGraph["HGraph"]
        HNSW["HNSW"]
        IVF["IVF"]
        Pyramid["Pyramid"]
        SINDI["SINDI"]
        BruteForce["BruteForce"]
    end
    
    subgraph "Creation Flow"
        Factory["Factory::CreateIndex"]
        CheckParam["CheckAndMappingExternalParam"]
    end
    
    User["User Code"] --> Factory
    Factory --> CheckParam
    CheckParam --> IndexImpl
    
    Index -.inherits.-> IndexImpl
    IndexImpl -.contains.-> InnerInterface
    
    InnerInterface -.inherits.-> HGraph
    InnerInterface -.inherits.-> HNSW
    InnerInterface -.inherits.-> IVF
    InnerInterface -.inherits.-> Pyramid
    InnerInterface -.inherits.-> SINDI
    InnerInterface -.inherits.-> BruteForce
```

**Sources:** [src/index/index_impl.h:22-50](), [include/vsag/index.h:59-60](), [src/algorithm/inner_index_interface.h:38-62]()

### Layer 1: Public Index Interface

The `vsag::Index` abstract class defines the public API exposed to users. It provides pure virtual methods for all index operations:

| Operation Category | Key Methods |
|-------------------|-------------|
| Building | `Build()`, `Train()`, `ContinueBuild()` |
| Updating | `Add()`, `Remove()`, `UpdateId()`, `UpdateVector()` |
| Searching | `KnnSearch()`, `RangeSearch()` |
| Serialization | `Serialize()`, `Deserialize()` |
| Introspection | `GetNumElements()`, `CheckFeature()`, `GetStats()` |

**Sources:** [include/vsag/index.h:59-430]()

### Layer 2: IndexImpl Template Adapter

`IndexImpl<T>` is a template class that bridges the public `Index` interface to concrete internal implementations. It performs several critical functions:

1. **Type Erasure**: Hides the specific internal index type behind the `Index` interface
2. **Parameter Translation**: Calls `T::CheckAndMappingExternalParam()` to convert public parameters to internal structures
3. **Error Handling**: Wraps all operations with `SAFE_CALL` macro for consistent exception handling
4. **Immutability Checks**: Enforces read-only semantics when `SetImmutable()` has been called

```mermaid
graph LR
    subgraph "IndexImpl&lt;HGraph&gt; Responsibilities"
        ParamMap["Parameter Mapping<br/>External→Internal"]
        TypeErase["Type Erasure<br/>HGraph→Index"]
        ErrorWrap["Error Wrapping<br/>SAFE_CALL"]
        Immutable["Immutability<br/>Enforcement"]
    end
    
    ExternalCall["External Call<br/>index->Build()"] --> ParamMap
    ParamMap --> ErrorWrap
    ErrorWrap --> Immutable
    Immutable --> InternalCall["Internal Call<br/>hgraph->Build()"]
```

**Sources:** [src/index/index_impl.h:29-50](), [src/index/index_impl.h:72-89]()

### Layer 3: InnerIndexInterface

The `InnerIndexInterface` base class defines the contract that all concrete index implementations must follow. It provides:

- **Pure Virtual Methods**: `Add()`, `Build()`, `Deserialize()`, `GetName()`, `GetNumElements()`, `GetIndexType()`
- **Common Infrastructure**: `LabelTable` for ID mapping, `ExtraInfoInterface` for metadata, `AttributeInvertedInterface` for filtering
- **Default Implementations**: `Build()` delegates to `Add()`, serialization helpers, feature checking
- **Shared State**: Allocator, dimension, metric type, thread pool

**Sources:** [src/algorithm/inner_index_interface.h:62-280](), [src/algorithm/inner_index_interface.cpp:35-68]()

---

## InnerIndexInterface Contract

All internal index implementations inherit from `InnerIndexInterface` and must implement this contract:

### Mandatory Methods

| Method | Purpose | Example Implementation |
|--------|---------|----------------------|
| `Add(DatasetPtr)` | Insert vectors into index | [src/algorithm/hgraph.cpp:652-738]() |
| `Deserialize(StreamReader&)` | Load index from stream | [src/algorithm/hgraph.cpp:1682-1741]() |
| `GetName()` | Return index type string | [src/algorithm/hgraph.h:106-109]() |
| `GetNumElements()` | Return vector count | [src/algorithm/hgraph.h:111-114]() |
| `GetIndexType()` | Return enum type | [src/algorithm/hgraph.h:127-130]() |

### Common Virtual Methods

The base class provides default implementations that can be overridden:

```mermaid
graph TB
    subgraph "Common Operations with Defaults"
        Build["Build()<br/>Delegates to Add()"]
        KnnSearch["KnnSearch()<br/>Base routing logic"]
        CalcDist["CalcDistanceById()<br/>Throws not supported"]
        Serialize["Serialize()<br/>Stream-based helper"]
        Clone["Clone()<br/>Creates deep copy"]
    end
    
    subgraph "Override Patterns"
        HGraphBuild["HGraph::Build()<br/>NSW or ODescent"]
        HGraphSearch["HGraph::KnnSearch()<br/>Multi-layer routing"]
        HGraphCalc["HGraph::CalcDistanceById()<br/>Direct computation"]
    end
    
    Build -.override.-> HGraphBuild
    KnnSearch -.override.-> HGraphSearch
    CalcDist -.override.-> HGraphCalc
```

**Sources:** [src/algorithm/inner_index_interface.cpp:72-75](), [src/algorithm/inner_index_interface.h:76-280]()

---

## Index Features and Capabilities

The `IndexFeature` enum defines capability flags that indexes can support. Users check features before calling operations:

### Feature Flag System

```mermaid
graph LR
    subgraph "Feature Definition"
        Enum["IndexFeature enum<br/>in index_features.h"]
    end
    
    subgraph "Feature Registration"
        Init["InitFeatures()<br/>in constructor"]
        List["IndexFeatureList<br/>feature_list_"]
    end
    
    subgraph "Feature Checking"
        CheckAPI["Index::CheckFeature()"]
        UserCode["if (index->CheckFeature(SUPPORT_ADD))"]
    end
    
    Enum --> Init
    Init --> List
    List --> CheckAPI
    CheckAPI --> UserCode
```

### Core Features

| Feature Flag | Meaning | Typical Support |
|--------------|---------|----------------|
| `SUPPORT_BUILD` | Can build from scratch | All indexes |
| `SUPPORT_ADD_AFTER_BUILD` | Can add vectors post-build | HNSW, HGraph, Pyramid |
| `SUPPORT_ADD_FROM_EMPTY` | Can start empty and add | HNSW, HGraph |
| `SUPPORT_KNN_SEARCH` | Supports k-nearest neighbor | All indexes |
| `SUPPORT_KNN_SEARCH_WITH_ID_FILTER` | KNN with filtering | HGraph, HNSW, IVF |
| `SUPPORT_RANGE_SEARCH` | Distance-based range query | Most indexes |
| `SUPPORT_DELETE_BY_ID` | Can remove vectors | HGraph, HNSW |
| `SUPPORT_UPDATE_ID_CONCURRENT` | Thread-safe ID updates | HGraph, HNSW |
| `SUPPORT_CAL_DISTANCE_BY_ID` | Compute distance by ID | HGraph, BruteForce |
| `SUPPORT_TUNE` | Runtime parameter tuning | HGraph |

**Sources:** [include/vsag/index_features.h:20-63](), [src/index_feature_list.h:24-67]()

### Feature Initialization Example

Each index registers its features during initialization:

```mermaid
graph TB
    subgraph "HGraph Feature Registration"
        Constructor["HGraph::HGraph()"]
        InitCall["InitFeatures()"]
        SetFeatures["Set feature flags"]
    end
    
    Constructor --> InitCall
    InitCall --> SetFeatures
    
    SetFeatures --> F1["SUPPORT_BUILD"]
    SetFeatures --> F2["SUPPORT_ADD_AFTER_BUILD"]
    SetFeatures --> F3["SUPPORT_KNN_SEARCH"]
    SetFeatures --> F4["SUPPORT_DELETE_BY_ID"]
    SetFeatures --> F5["SUPPORT_TUNE"]
    SetFeatures --> F6["...more features..."]
```

**Sources:** [src/algorithm/hgraph.cpp:45-103](), [src/algorithm/inner_index_interface.cpp:35-68]()

---

## Parameter System Architecture

The parameter system uses a two-level namespace to separate public API contracts from internal implementation details:

### External to Internal Mapping

```mermaid
graph LR
    subgraph "External Parameters"
        ExtConst["vsag::constants<br/>HGRAPH_USE_REORDER<br/>HGRAPH_BASE_QUANTIZATION_TYPE<br/>HGRAPH_GRAPH_MAX_DEGREE"]
    end
    
    subgraph "Mapping Layer"
        ConstMap["ConstParamMap<br/>External→Internal paths"]
        Mapper["map_hgraph_param()"]
    end
    
    subgraph "Internal Parameters"
        IntKeys["inner_string_params.h<br/>USE_REORDER_KEY<br/>BASE_CODES_KEY<br/>GRAPH_PARAM_MAX_DEGREE_KEY"]
    end
    
    subgraph "Parameter Objects"
        HGParam["HGraphParameter"]
        GraphParam["GraphInterfaceParam"]
        QuantParam["QuantizationParam"]
    end
    
    ExtConst --> ConstMap
    ConstMap --> Mapper
    Mapper --> IntKeys
    IntKeys --> HGParam
    HGParam --> GraphParam
    HGParam --> QuantParam
```

### Parameter Mapping Process

The mapping from flat external parameters to nested internal structures happens in `CheckAndMappingExternalParam`:

1. **User provides JSON** with flat keys like `"use_reorder": true, "max_degree": 64`
2. **ConstParamMap defines paths** from external key to internal JSON path
3. **Template is populated** with default values for all parameters
4. **External values override** defaults via path mapping
5. **Parameter object created** from the nested JSON structure

**Example ConstParamMap entry:**

| External Key | Internal Path | Description |
|--------------|---------------|-------------|
| `HGRAPH_USE_REORDER` | `["use_reorder"]` | Top-level boolean |
| `HGRAPH_BASE_QUANTIZATION_TYPE` | `["base_codes", "quantization_params", "type"]` | Nested quantization type |
| `HGRAPH_GRAPH_MAX_DEGREE` | `["graph", "max_degree"]` | Graph parameter |

**Sources:** [src/algorithm/hgraph.cpp:133-505](), [include/vsag/constants.h:19-218](), [src/inner_string_params.h:24-256]()

### Parameter Validation

```mermaid
graph TB
    UserJSON["User JSON<br/>{dim: 128, metric: 'l2', ...}"]
    Factory["Factory::CreateIndex()"]
    CheckParam["T::CheckAndMappingExternalParam()"]
    
    UserJSON --> Factory
    Factory --> CheckParam
    
    CheckParam --> Validate["Validate Required Fields<br/>Check dim > 0<br/>Check valid metric"]
    Validate --> MapDefault["Apply Default Values<br/>Fill template JSON"]
    MapDefault --> MapExternal["Map External→Internal<br/>Use ConstParamMap"]
    MapExternal --> Construct["Construct Parameter Object<br/>HGraphParameter::FromJson()"]
    
    Construct --> Success["Return ParamPtr"]
    Validate --> Error["Throw Exception"]
```

**Sources:** [src/algorithm/hgraph.cpp:1278-1310](), [src/algorithm/hgraph_parameter.cpp:28-95]()

---

## Index Lifecycle Operations

Understanding the typical lifecycle of an index helps clarify the role of each interface method:

### Build-Time Flow

```mermaid
graph TB
    Create["Factory::CreateIndex<br/>(parameters)"]
    Train["index->Train<br/>(training_data)"]
    Build["index->Build<br/>(base_vectors)"]
    Save["index->Serialize<br/>(output)"]
    
    Create --> CheckTrain{"Needs Training?<br/>NEED_TRAIN feature"}
    CheckTrain -->|Yes| Train
    CheckTrain -->|No| Build
    Train --> Build
    Build --> Save
    
    subgraph "Internal Build Flow"
        IBuild["InnerIndex::Build()"]
        InsertCodes["Insert into FlattenInterface"]
        BuildGraph["Construct Graph<br/>NSW or ODescent"]
        BuildRoute["Build Route Graphs<br/>(hierarchical)"]
    end
    
    Build --> IBuild
    IBuild --> InsertCodes
    InsertCodes --> BuildGraph
    BuildGraph --> BuildRoute
```

**Sources:** [src/algorithm/hgraph.cpp:116-130](), [src/algorithm/inner_index_interface.cpp:72-75]()

### Search-Time Flow

```mermaid
graph TB
    Search["index->KnnSearch<br/>(query, k, params)"]
    Check["Check Index Status<br/>Check k validity"]
    Parse["Parse Search Parameters<br/>ef_search, etc."]
    
    Search --> Check
    Check --> Parse
    
    subgraph "Multi-Layer Search"
        Route["Search Route Graphs<br/>(top to bottom)"]
        Bottom["Search Bottom Graph<br/>(main layer)"]
        Reorder["Optional Reorder<br/>(high precision)"]
    end
    
    Parse --> Route
    Route --> Bottom
    Bottom --> Reorder
    Reorder --> Results["Return Dataset<br/>(ids, distances)"]
```

**Sources:** [src/algorithm/hgraph.cpp:740-894](), [src/index/hnsw.cpp:234-381]()

### Runtime Update Flow

For indexes that support dynamic updates:

```mermaid
graph TB
    Add["index->Add<br/>(new_vectors)"]
    Remove["index->Remove<br/>(id)"]
    Update["index->UpdateVector<br/>(id, new_data)"]
    
    subgraph "Add Flow"
        AcquireLock["Acquire add_mutex_"]
        GetInnerId["Allocate InnerIdType"]
        InsertLabel["Update LabelTable"]
        InsertCode["Insert into codes"]
        InsertGraph["Add graph edges"]
    end
    
    subgraph "Remove Flow"
        MarkDelete["Mark as deleted"]
        UpdateCount["Increment delete_count_"]
        SkipSearch["Skip in future searches"]
    end
    
    Add --> AcquireLock
    AcquireLock --> GetInnerId
    GetInnerId --> InsertLabel
    InsertLabel --> InsertCode
    InsertCode --> InsertGraph
    
    Remove --> MarkDelete
    MarkDelete --> UpdateCount
    UpdateCount --> SkipSearch
```

**Sources:** [src/algorithm/hgraph.cpp:652-738](), [src/algorithm/hgraph.cpp:2180-2234]()

---

## Component Relationships

The following diagram shows how the core architectural components interact during index creation and usage:

```mermaid
graph TB
    subgraph "User Interaction"
        UserCode["User Application"]
        JsonConfig["JSON Configuration"]
    end
    
    subgraph "Factory Layer"
        Factory["Factory::CreateIndex"]
        Registry["Index Type Registry<br/>hgraph→IndexImpl&lt;HGraph&gt;"]
    end
    
    subgraph "Adapter Layer"
        IndexImpl["IndexImpl&lt;HGraph&gt;"]
        ParamCheck["CheckAndMappingExternalParam"]
    end
    
    subgraph "Implementation Layer"
        HGraph["HGraph : InnerIndexInterface"]
        Components["LabelTable<br/>FlattenInterface<br/>GraphInterface<br/>ExtraInfoInterface"]
    end
    
    subgraph "Support Layer"
        Allocator["Allocator"]
        ThreadPool["ThreadPool"]
        SIMD["SIMD Functions"]
    end
    
    UserCode --> JsonConfig
    JsonConfig --> Factory
    Factory --> Registry
    Registry --> ParamCheck
    ParamCheck --> IndexImpl
    IndexImpl --> HGraph
    HGraph --> Components
    Components --> Allocator
    Components --> ThreadPool
    HGraph --> SIMD
```

**Sources:** [src/index/index_impl.h:35-40](), [src/algorithm/inner_index_interface.h:62-68](), [src/algorithm/hgraph.h:48-333]()

---

## Type Safety and Compile-Time Checks

The `IndexImpl<T>` template enforces compile-time requirements on index implementations:

```mermaid
graph LR
    subgraph "Template Requirements"
        Constraint1["static_assert<br/>is_base_of&lt;InnerIndexInterface, T&gt;"]
        Constraint2["has_static_CheckAndMappingExternalParam&lt;T&gt;"]
    end
    
    subgraph "Compilation Check"
        Valid["✓ HGraph meets requirements"]
        Invalid["✗ Type without CheckAndMapping<br/>fails to compile"]
    end
    
    Constraint1 --> Valid
    Constraint2 --> Valid
    Constraint2 --> Invalid
```

The `GENERATE_HAS_STATIC_CLASS_FUNCTION` macro creates compile-time checks that each index type provides the required static method:

**Sources:** [src/index/index_impl.h:24-32]()

---

## Summary

The vsag architecture achieves several design goals through its three-tier structure:

1. **API Stability**: Public `Index` interface remains stable while internal implementations evolve
2. **Type Safety**: Template constraints ensure compile-time verification of index contracts
3. **Flexibility**: `InnerIndexInterface` allows diverse implementations with different characteristics
4. **Feature Discovery**: Runtime feature checking enables graceful degradation
5. **Parameter Isolation**: Two-level namespace prevents internal changes from breaking user code

This architecture enables vsag to support multiple index types with different capabilities while presenting a unified, type-safe API to users.

**Sources:** [src/index/index_impl.h:29-50](), [src/algorithm/inner_index_interface.h:62-280](), [include/vsag/index.h:59-430]()

---

# Page: Index Algorithms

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

# Page: HGraph

# HGraph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/vsag/index.h](include/vsag/index.h)
- [include/vsag/index_features.h](include/vsag/index_features.h)
- [src/algorithm/hgraph.cpp](src/algorithm/hgraph.cpp)
- [src/algorithm/hgraph.h](src/algorithm/hgraph.h)
- [src/algorithm/inner_index_interface.cpp](src/algorithm/inner_index_interface.cpp)
- [src/algorithm/inner_index_interface.h](src/algorithm/inner_index_interface.h)
- [src/index/index_impl.h](src/index/index_impl.h)
- [tests/test_hgraph.cpp](tests/test_hgraph.cpp)
- [tests/test_index.cpp](tests/test_index.cpp)
- [tests/test_index.h](tests/test_index.h)

</details>



HGraph is VSAG's primary hierarchical graph-based vector index algorithm, designed for high-performance approximate nearest neighbor search with configurable precision trade-offs. It combines a multi-level routing structure with optional two-tier quantization to achieve superior speed and accuracy.

For general index concepts and the public API, see [Core Concepts](#1.2). For other index algorithms, see [Index Algorithms](#2).

---

## Overview

HGraph employs a hierarchical graph structure consisting of multiple **route graphs** for coarse-to-fine navigation and a single **bottom graph** for detailed search. This architecture enables efficient search by progressively narrowing the search space through hierarchical levels before performing fine-grained exploration.

**Key characteristics:**
- **Hierarchical structure**: Route graphs (sparse) + bottom graph (dense)
- **Dual precision**: Optional two-tier quantization (base codes for speed, precise codes for accuracy)
- **Flexible graph construction**: ODescent (batch) or NSW (incremental)
- **Concurrent operations**: Fine-grained per-node locking with `PointsMutex`
- **Advanced features**: Deletion support, duplicate IDs, attribute filtering, raw vector storage

**Sources:** [src/algorithm/hgraph.h:47-379](), [src/algorithm/hgraph.cpp:45-104]()

---

## Core Architecture

### Class Structure

```mermaid
classDiagram
    class HGraph {
        +FlattenInterfacePtr basic_flatten_codes_
        +FlattenInterfacePtr high_precise_codes_
        +Vector~GraphInterfacePtr~ route_graphs_
        +GraphInterfacePtr bottom_graph_
        +LabelTablePtr label_table_
        +BasicSearcherPtr searcher_
        +ParallelSearcherPtr parallel_searcher_
        +InnerIdType entry_point_id_
        +double mult_
        +Build(dataset) vector~int64_t~
        +Add(dataset) vector~int64_t~
        +KnnSearch(query, k, params) DatasetPtr
        +RangeSearch(query, radius, params) DatasetPtr
        +Remove(id) bool
        +UpdateId(old_id, new_id) bool
        +UpdateVector(id, new_base) bool
    }
    
    class InnerIndexInterface {
        <<interface>>
        +LabelTablePtr label_table_
        +MetricType metric_
        +DataTypes data_type_
        +int64_t dim_
        +bool use_reorder_
    }
    
    class FlattenInterface {
        <<interface>>
        +Train(data, count)
        +InsertVector(vector, id)
        +GetDistanceByIds(query, ids, size) float*
        +code_size_ uint32_t
    }
    
    class GraphInterface {
        <<interface>>
        +AddNode(id)
        +AddNeighbor(from, to)
        +GetNeighbors(id) InnerIdType*
        +maximum_degree_ uint32_t
    }
    
    class BasicSearcher {
        +Search(graph, flatten, visited, query, param) DistHeapPtr
    }
    
    InnerIndexInterface <|-- HGraph
    HGraph o-- FlattenInterface : basic_flatten_codes_
    HGraph o-- FlattenInterface : high_precise_codes_
    HGraph o-- GraphInterface : bottom_graph_
    HGraph o-- GraphInterface : route_graphs_
    HGraph o-- BasicSearcher : searcher_
```

**Sources:** [src/algorithm/hgraph.h:47-379](), [src/algorithm/inner_index_interface.h:62-457]()

### Hierarchical Graph Structure

HGraph uses a probabilistic hierarchical structure similar to HNSW, but with a distinct two-graph-type architecture:

```mermaid
graph TB
    subgraph "Hierarchical Structure"
        EP["Entry Point<br/>entry_point_id_"]
        
        subgraph "Route Graphs (Sparse)"
            RG2["route_graphs_[2]<br/>Level 2<br/>Fewest nodes"]
            RG1["route_graphs_[1]<br/>Level 1"]
            RG0["route_graphs_[0]<br/>Level 0<br/>More nodes"]
        end
        
        subgraph "Bottom Graph (Dense)"
            BG["bottom_graph_<br/>All vectors<br/>max_degree edges per node"]
        end
        
        EP --> RG2
        RG2 --> RG1
        RG1 --> RG0
        RG0 --> BG
    end
    
    subgraph "Level Assignment"
        RandomLevel["get_random_level()<br/>-log(uniform(0,1)) * mult_"]
        Prob["Higher levels: exponentially fewer nodes<br/>mult_ = 1 / log(max_degree)"]
    end
    
    RandomLevel -.determines.-> RG2
    RandomLevel -.determines.-> RG1
    RandomLevel -.determines.-> RG0
    Prob -.controls.-> RandomLevel
```

**Sources:** [src/algorithm/hgraph.h:331-348](), [src/algorithm/hgraph.cpp:154-165]()

### Two-Tier Quantization System

```mermaid
graph LR
    subgraph "Base Tier (Speed)"
        BC["basic_flatten_codes_<br/>FlattenInterface"]
        BCTypes["Types: SQ8, SQ4, PQ, FP16, BF16"]
        BCUsage["Used for: Graph traversal,<br/>candidate generation"]
    end
    
    subgraph "Precise Tier (Accuracy)"
        PC["high_precise_codes_<br/>FlattenInterface"]
        PCTypes["Types: FP32, FP16, BF16"]
        PCUsage["Used for: Reordering top-k,<br/>final distance refinement"]
    end
    
    subgraph "Reorder Process"
        Reorder["reorder()<br/>Recompute distances with precise codes"]
    end
    
    BC --> BCUsage
    BCTypes --> BC
    PC --> PCUsage
    PCTypes --> PC
    BCUsage --> Reorder
    PCUsage --> Reorder
```

**Configuration:**
- `use_reorder_`: Enable/disable two-tier precision [src/algorithm/hgraph.h:432]()
- `build_by_base_`: Which codes to use for graph construction [src/algorithm/hgraph.h:337]()
- `ignore_reorder_`: Disable reordering at serialization [src/algorithm/hgraph.h:336]()

**Sources:** [src/algorithm/hgraph.cpp:60-81](), [src/algorithm/hgraph.cpp:777-828]()

---

## Build Process

### Build Flow

```mermaid
flowchart TD
    Start["Build(dataset)"] --> CheckEmpty["Check index is empty"]
    CheckEmpty --> Train["Train()<br/>Train quantization codes"]
    Train --> SelectMode{"graph_type_"}
    
    SelectMode -->|"NSW"| IncrementalAdd["Add()<br/>Incremental insertion"]
    SelectMode -->|"ODescent"| BatchBuild["build_by_odescent()"]
    
    BatchBuild --> InsertCodes["Insert all vectors into codes"]
    InsertCodes --> AssignLevels["Assign random levels<br/>get_random_level()"]
    AssignLevels --> BuildBottom["Build bottom_graph_<br/>ODescent with all vectors"]
    BuildBottom --> BuildRoute["Build each route_graphs_[i]<br/>ODescent with level >= i vectors"]
    
    IncrementalAdd --> AddLoop["For each vector:<br/>add_one_point()"]
    AddLoop --> InsertOne["Insert into basic_flatten_codes_"]
    InsertOne --> ComputeLevel["Compute level = get_random_level() - 1"]
    ComputeLevel --> UpdateRoutes["Add to route_graphs_[0..level]"]
    UpdateRoutes --> ConnectBottom["Connect in bottom_graph_"]
    
    BuildRoute --> OptimizeELP{"use_elp_optimizer_?"}
    ConnectBottom --> OptimizeELP
    OptimizeELP -->|Yes| ELP["elp_optimize()<br/>Entry point optimization"]
    OptimizeELP -->|No| End["Return failed_ids"]
    ELP --> End
```

**Sources:** [src/algorithm/hgraph.cpp:114-128](), [src/algorithm/hgraph.cpp:131-186](), [src/algorithm/hgraph.cpp:189-274]()

### ODescent Graph Construction

ODescent is a batch graph construction algorithm that typically produces better quality graphs than incremental NSW:

```mermaid
sequenceDiagram
    participant Client
    participant HGraph
    participant ODescent
    participant FlattenInterface
    participant GraphInterface
    
    Client->>HGraph: build_by_odescent(dataset)
    HGraph->>HGraph: get_unique_inner_ids(count)
    HGraph->>HGraph: Assign random levels
    
    loop For each vector
        HGraph->>FlattenInterface: InsertVector(vector, inner_id)
        Note over HGraph: Store in route_graph_ids[level]
    end
    
    Note over HGraph: Build bottom graph first
    HGraph->>ODescent: Build(all vectors)
    ODescent->>FlattenInterface: Compute distances
    ODescent->>GraphInterface: SaveGraph(bottom_graph_)
    
    loop For each route_graph_ids[i]
        HGraph->>ODescent: Build(route_graph_ids[i])
        ODescent->>FlattenInterface: Compute distances
        ODescent->>GraphInterface: SaveGraph(route_graphs_[i])
    end
    
    HGraph-->>Client: Return failed_ids
```

**Key ODescent parameters:**
- `odescent_param_->max_degree`: Controls graph connectivity (uses `bottom_graph_->MaximumDegree()`)
- `odescent_param_->graph_iter_turn`: Number of optimization iterations
- `odescent_param_->neighbor_sample_rate`: Sampling rate for neighbor selection

**Sources:** [src/algorithm/hgraph.cpp:131-186](), [include/vsag/hgraph_parameter.h]()

---

## Search Process

### Search Flow

```mermaid
flowchart TD
    Start["KnnSearch(query, k, params)"] --> ParseParams["Parse HGraphSearchParameters<br/>ef_search, use_extra_info_filter"]
    ParseParams --> InitEP["entry_point = entry_point_id_"]
    
    InitEP --> RouteLoop["For i = max_level down to 0"]
    RouteLoop --> SearchRoute["search_one_graph()<br/>route_graphs_[i], ef=1"]
    SearchRoute --> UpdateEP["entry_point = result.top"]
    UpdateEP --> NextRoute{"More route levels?"}
    NextRoute -->|Yes| RouteLoop
    NextRoute -->|No| SearchBottom
    
    SearchBottom["search_one_graph()<br/>bottom_graph_, ef=ef_search"] --> CandidateHeap["Candidates in DistHeap"]
    CandidateHeap --> CheckReorder{"use_reorder_?"}
    
    CheckReorder -->|Yes| Reorder["reorder()<br/>high_precise_codes_<br/>Recompute distances"]
    CheckReorder -->|No| MapIDs
    Reorder --> MapIDs["Map internal IDs to external IDs<br/>label_table_->GetLabelById()"]
    
    MapIDs --> ReturnResult["Return Dataset<br/>ids, distances, extra_infos"]
```

**Sources:** [src/algorithm/hgraph.cpp:277-429](), [src/algorithm/hgraph.cpp:486-529]()

### Graph Traversal Details

```mermaid
graph TB
    subgraph "BasicSearcher::Search"
        Init["Initialize candidates queue<br/>visited list, result heap"]
        Init --> Loop["While candidates not empty"]
        Loop --> PopCandidate["Pop closest candidate"]
        PopCandidate --> CheckDistance{"Distance < current_worst?"}
        CheckDistance -->|No| Loop
        CheckDistance -->|Yes| GetNeighbors["graph->GetNeighbors(candidate_id)"]
        GetNeighbors --> IterNeighbors["For each neighbor"]
        IterNeighbors --> CheckVisited{"Visited?"}
        CheckVisited -->|Yes| NextNeighbor
        CheckVisited -->|No| ComputeDist["flatten->ComputeDistance(query, neighbor)"]
        ComputeDist --> CheckFilter{"Filter allows?"}
        CheckFilter -->|Yes| AddCandidate["Add to candidates & results"]
        CheckFilter -->|No| NextNeighbor
        AddCandidate --> NextNeighbor["Next neighbor"]
        NextNeighbor --> IterNeighbors
        IterNeighbors --> Loop
        Loop --> Return["Return result heap"]
    end
```

**Key search parameters:**
- `ef_search`: Size of candidate list (larger = better recall, slower)
- `use_extra_info_filter`: Use extra info for filtering instead of external IDs
- `factor`: Adjust ef_search dynamically (experimental)

**Sources:** [src/algorithm/hgraph.cpp:486-529](), [src/impl/searcher/basic_searcher.h]()

---

## Concurrency Model

### Locking Strategy

HGraph uses a hierarchical locking strategy for concurrent operations:

```mermaid
graph TB
    subgraph "Global Locks"
        GlobalMutex["global_mutex_<br/>shared_mutex<br/>Protects: metadata operations"]
        AddMutex["add_mutex_<br/>shared_mutex<br/>Protects: total_count_, resize"]
        LabelMutex["label_lookup_mutex_<br/>shared_mutex<br/>Protects: label_table_"]
    end
    
    subgraph "Fine-grained Locks"
        NeighborsMutex["neighbors_mutex_<br/>PointsMutex<br/>Per-node locking"]
        NodeLock1["Lock for node 0"]
        NodeLock2["Lock for node 1"]
        NodeLockN["Lock for node N"]
    end
    
    NeighborsMutex --> NodeLock1
    NeighborsMutex --> NodeLock2
    NeighborsMutex --> NodeLockN
```

**Locking patterns:**

| Operation | Locks Required |
|-----------|---------------|
| Search | None (read-only, uses visited lists) |
| Add | `add_mutex_` (exclusive), `label_lookup_mutex_` (exclusive), per-node locks during graph connection |
| Remove | `label_lookup_mutex_` (exclusive) |
| UpdateId | `label_lookup_mutex_` (exclusive) |
| UpdateVector | Per-node locks, `label_lookup_mutex_` (shared) |

**Sources:** [src/algorithm/hgraph.h:357-359](), [src/algorithm/hgraph.cpp:59](), [src/algorithm/hgraph.cpp:199-274]()

### Concurrent Add Pattern

```mermaid
sequenceDiagram
    participant Thread1
    participant Thread2
    participant add_mutex_
    participant label_lookup_mutex_
    participant neighbors_mutex_
    
    Thread1->>add_mutex_: Lock (get inner_id)
    Thread1->>Thread1: inner_id = get_unique_inner_ids(1)
    Thread1->>Thread1: Resize if needed
    Thread1->>add_mutex_: Unlock
    
    Thread2->>add_mutex_: Lock (get inner_id)
    Thread2->>Thread2: inner_id = get_unique_inner_ids(1)
    Thread2->>Thread2: Resize if needed
    Thread2->>add_mutex_: Unlock
    
    Thread1->>label_lookup_mutex_: Lock
    Thread1->>Thread1: label_table_->Insert(inner_id, label)
    Thread1->>label_lookup_mutex_: Unlock
    
    Thread1->>neighbors_mutex_: Lock node neighbors
    Thread1->>Thread1: Connect in graphs
    Thread1->>neighbors_mutex_: Unlock
    
    Thread2->>label_lookup_mutex_: Lock
    Thread2->>Thread2: label_table_->Insert(inner_id, label)
    Thread2->>label_lookup_mutex_: Unlock
    
    Thread2->>neighbors_mutex_: Lock node neighbors
    Thread2->>Thread2: Connect in graphs
    Thread2->>neighbors_mutex_: Unlock
```

**Sources:** [src/algorithm/hgraph.cpp:189-274]()

---

## Serialization

### Serialization Format (v0.15+)

HGraph uses a footer-based serialization format introduced in v0.15:

```mermaid
graph LR
    subgraph "Serialization Order"
        LabelInfo["Label Table<br/>label_table_->Serialize()"]
        BaseCode["Basic Codes<br/>basic_flatten_codes_->Serialize()"]
        BottomGraph["Bottom Graph<br/>bottom_graph_->Serialize()"]
        PreciseCode["Precise Codes (optional)<br/>high_precise_codes_->Serialize()"]
        RouteGraphs["Route Graphs<br/>For each route_graphs_[i]"]
        ExtraInfo["Extra Infos (optional)<br/>extra_infos_->Serialize()"]
        AttrFilter["Attribute Filter (optional)<br/>attr_filter_index_->Serialize()"]
        RawVector["Raw Vectors (optional)<br/>raw_vector_->Serialize()"]
        Footer["Footer<br/>Metadata with basic_info JSON"]
    end
    
    LabelInfo --> BaseCode
    BaseCode --> BottomGraph
    BottomGraph --> PreciseCode
    PreciseCode --> RouteGraphs
    RouteGraphs --> ExtraInfo
    ExtraInfo --> AttrFilter
    AttrFilter --> RawVector
    RawVector --> Footer
```

**Footer Metadata (JSON):**
```json
{
  "use_reorder": bool,
  "dim": int,
  "metric": int,
  "entry_point_id": int,
  "ef_construct": int,
  "extra_info_size": int,
  "data_type": int,
  "mult": string (base64),
  "max_capacity": int,
  "max_level": int,
  "index_param": string
}
```

**Compatibility:**
- v0.15+: Footer-based format with metadata
- v0.12-v0.14: Legacy format without footer (still supported for reading)
- `use_old_serial_format_`: Flag to force legacy format

**Sources:** [src/algorithm/hgraph.cpp:776-828](), [src/algorithm/hgraph.cpp:831-908](), [src/algorithm/hgraph.cpp:675-739]()

---

## Configuration Parameters

### HGraphParameter

The `HGraphParameter` class encapsulates all configuration for HGraph:

```mermaid
classDiagram
    class HGraphParameter {
        +int max_degree
        +int ef_construction
        +float alpha
        +bool use_reorder
        +bool build_by_base
        +bool use_elp_optimizer
        +bool ignore_reorder
        +bool support_duplicate
        +bool support_tombstone
        +string graph_type
        +FlattenInterfaceParamPtr base_codes_param
        +FlattenInterfaceParamPtr precise_codes_param
        +GraphInterfaceParamPtr bottom_graph_param
        +SparseGraphDatacellParamPtr hierarchical_graph_param
        +ODescentParameterPtr odescent_param
        +FlattenInterfaceParamPtr raw_vector_param
    }
```

**Key parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `max_degree` | int | 96 | Maximum edges per node in bottom graph |
| `ef_construction` | int | 400-500 | Size of candidate list during construction |
| `alpha` | float | 1.2 | Pruning parameter for graph construction |
| `use_reorder` | bool | false | Enable two-tier precision |
| `graph_type` | string | "nsw" | "nsw" or "odescent" |
| `base_quantization_type` | string | "sq8" | FP32, FP16, BF16, SQ8, SQ4, PQ, RaBitQ |
| `precise_quantization_type` | string | "fp32" | FP32, FP16, BF16 (when use_reorder=true) |
| `graph_storage_type` | string | "flat" | Storage type for graphs |
| `support_remove` | bool | false | Enable deletion support |
| `support_duplicate` | bool | false | Allow duplicate external IDs |
| `use_attribute_filter` | bool | false | Enable attribute-based filtering |
| `store_raw_vector` | bool | false | Store original vectors |

**Search parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `ef_search` | int | 100 | Candidate list size during search |
| `use_extra_info_filter` | bool | false | Use extra info instead of external ID for filtering |
| `factor` | float | 1.0 | Dynamic ef_search adjustment |

**Sources:** [include/vsag/hgraph_parameter.h](), [src/algorithm/hgraph.cpp:45-104]()

### Example JSON Configuration

```json
{
  "dtype": "float32",
  "metric_type": "l2",
  "dim": 128,
  "index_param": {
    "max_degree": 96,
    "ef_construction": 500,
    "alpha": 1.2,
    "use_reorder": true,
    "base_quantization_type": "sq8",
    "precise_quantization_type": "fp32",
    "graph_type": "odescent",
    "graph_storage_type": "flat",
    "build_thread_count": 8,
    "support_remove": true,
    "use_attribute_filter": false,
    "store_raw_vector": false,
    "support_duplicate": false
  }
}
```

**Sources:** [tests/test_hgraph.cpp:137-249]()

---

## Advanced Features

### Deletion Support

HGraph supports deletion through a tombstone mechanism:

```mermaid
flowchart TD
    Remove["Remove(id)"] --> CheckSupport{"support_tombstone_?"}
    CheckSupport -->|No| Error["Return error"]
    CheckSupport -->|Yes| CheckExists["label_table_->CheckLabel(id)"]
    CheckExists -->|No| NotFound["Return false"]
    CheckExists -->|Yes| GetInner["inner_id = GetIdByLabel(id)"]
    GetInner --> MarkTomb["tomb_label_table_->Insert(inner_id, id)"]
    MarkTomb --> RemoveLabel["label_table_->Remove(id)"]
    RemoveLabel --> IncrementDelete["delete_count_++"]
    IncrementDelete --> Success["Return true"]
```

**Recovery mechanism:**
- `try_recover_tombstone()`: Reuse tombstone slots for new vectors with same ID
- Useful for update-heavy workloads

**Sources:** [src/algorithm/hgraph.cpp:1001-1044]()

### Duplicate ID Support

When `support_duplicate=true`, multiple internal IDs can map to the same external ID:

```mermaid
graph LR
    External1["External ID: 100"]
    External2["External ID: 100"]
    Internal1["Internal ID: 0"]
    Internal2["Internal ID: 5"]
    Internal3["Internal ID: 12"]
    
    External1 --> Internal1
    External1 --> Internal2
    External2 --> Internal3
```

**Behavior:**
- Search returns all duplicates
- `label_table_->compress_duplicate_data_=true` enables compression
- Useful for multi-version scenarios

**Sources:** [src/algorithm/hgraph.cpp:57](), [src/impl/label_table.h]()

### Attribute Filtering

HGraph supports attribute-based filtering via inverted index:

```mermaid
graph TB
    subgraph "Attribute Storage"
        AttrFilter["attr_filter_index_<br/>AttributeInvertedInterface"]
        Insert["Insert(attrs, inner_id)"]
        Query["Query(attrs) -> inner_ids"]
    end
    
    subgraph "Search Integration"
        KnnSearch["KnnSearch(query, k, filter)"]
        Filter["Check filter->IsAllowed(inner_id)"]
        Result["Return filtered results"]
    end
    
    Insert --> AttrFilter
    Query --> AttrFilter
    KnnSearch --> Filter
    Filter --> AttrFilter
    Filter --> Result
```

**Usage:**
- Set `use_attribute_filter=true` in parameters
- Provide `AttributeSet` during `Add()`
- Use `AttributeFilter` during search

**Sources:** [src/algorithm/hgraph.cpp:213-214](), [src/datacell/attribute_inverted_interface.h]()

### Raw Vector Storage

Store original vectors for exact distance computation:

```mermaid
graph LR
    Config["store_raw_vector=true"] --> Create["raw_vector_<br/>FlattenInterface"]
    Create --> Insert["InsertVector() during Add"]
    Insert --> Retrieve["GetVectorByInnerId()<br/>Returns original vectors"]
```

**Use cases:**
- Exact distance recomputation
- Vector export
- Model retraining

**Sources:** [src/algorithm/hgraph.cpp:1158-1163](), [src/algorithm/hgraph.cpp:103]()

---

## Performance Considerations

### Memory Usage

```mermaid
graph TB
    subgraph "Memory Components"
        BasicCodes["basic_flatten_codes_<br/>code_size * num_elements"]
        BottomGraph["bottom_graph_<br/>(max_degree + 1) * sizeof(int32) * num_elements"]
        PreciseCodes["high_precise_codes_ (optional)<br/>code_size * num_elements"]
        RouteGraphs["route_graphs_<br/>~5% * bottom_graph_size"]
        LabelTable["label_table_<br/>~40 bytes * num_elements"]
        Overhead["Other overhead<br/>mutexes, pools, etc."]
    end
    
    Total["Total Memory<br/>EstimateMemory()"]
    
    BasicCodes --> Total
    BottomGraph --> Total
    PreciseCodes --> Total
    RouteGraphs --> Total
    LabelTable --> Total
    Overhead --> Total
```

**Memory estimation:**
- Use `EstimateMemory(num_elements)` for planning
- Quantization significantly reduces memory: SQ8 uses 1 byte/dim vs FP32 4 bytes/dim
- Route graphs add ~5% overhead
- Reordering adds precise codes (typically FP32)

**Sources:** [src/algorithm/hgraph.cpp:431-479]()

### Performance Tuning

**For speed:**
- Lower quantization: SQ8, SQ4
- Disable reordering: `use_reorder=false`
- Reduce `ef_search`
- Use ODescent for graph construction

**For accuracy:**
- Enable reordering: `use_reorder=true`, `precise_quantization_type=fp32`
- Higher `ef_search`
- Higher `ef_construction`
- Higher `max_degree`

**For build performance:**
- Use ODescent: `graph_type=odescent`
- Increase `build_thread_count`
- Reduce `ef_construction` initially

**Sources:** [tests/test_hgraph.cpp]()

### Benchmarking Results

From the system overview diagrams, HGraph achieves:
- 2x faster than Glass (previous SOTA) at 90% recall
- 4x faster than HNSWLIB baseline
- Tested on GIST-960-euclidean dataset (ann-benchmarks.com)

**Sources:** Overview system diagrams

---

## API Usage Examples

### Basic Index Creation and Search

```cpp
// Create index
auto build_param = R"({
    "dtype": "float32",
    "metric_type": "l2",
    "dim": 128,
    "index_param": {
        "max_degree": 96,
        "ef_construction": 500,
        "base_quantization_type": "sq8"
    }
})";
auto index = vsag::Factory::CreateIndex("hgraph", build_param).value();

// Build
auto dataset = vsag::Dataset::Make();
dataset->Dim(128)->NumElements(10000)->Float32Vectors(vectors)->Ids(ids);
auto failed = index->Build(dataset).value();

// Search
auto query = vsag::Dataset::Make();
query->Dim(128)->NumElements(1)->Float32Vectors(query_vector);
auto search_param = R"({"hgraph": {"ef_search": 100}})";
auto result = index->KnnSearch(query, 10, search_param).value();
```

**Sources:** [tests/test_hgraph.cpp:463-494]()

### With Reordering

```cpp
auto build_param = R"({
    "dtype": "float32",
    "metric_type": "l2",
    "dim": 128,
    "index_param": {
        "max_degree": 96,
        "ef_construction": 500,
        "use_reorder": true,
        "base_quantization_type": "sq8",
        "precise_quantization_type": "fp32"
    }
})";
```

**Sources:** [tests/test_hgraph.cpp:137-249]()

### Incremental Addition

```cpp
// Build with subset
auto train_dataset = /* 80% of data */;
index->Build(train_dataset);

// Add remaining
auto new_dataset = /* 20% of data */;
index->Add(new_dataset);
```

**Sources:** [tests/test_hgraph.cpp:596-639]()

---

## Implementation Details

### Key Classes and Methods

| Class/Method | File | Purpose |
|--------------|------|---------|
| `HGraph` | [src/algorithm/hgraph.h:48-378]() | Main index class |
| `HGraph::Build()` | [src/algorithm/hgraph.cpp:114-128]() | Index construction entry point |
| `HGraph::build_by_odescent()` | [src/algorithm/hgraph.cpp:131-186]() | Batch construction with ODescent |
| `HGraph::Add()` | [src/algorithm/hgraph.cpp:189-274]() | Incremental insertion |
| `HGraph::KnnSearch()` | [src/algorithm/hgraph.cpp:277-429]() | Search interface |
| `HGraph::search_one_graph()` | [src/algorithm/hgraph.cpp:486-529]() | Single graph search |
| `HGraph::Serialize()` | [src/algorithm/hgraph.cpp:776-828]() | Serialization |
| `HGraph::Deserialize()` | [src/algorithm/hgraph.cpp:831-908]() | Deserialization |
| `HGraphParameter` | [include/vsag/hgraph_parameter.h]() | Parameter class |
| `IndexImpl<HGraph>` | [src/index/index_impl.h:29-487]() | Public API wrapper |

**Sources:** [src/algorithm/hgraph.h](), [src/algorithm/hgraph.cpp]()

### Relationship to Other Indexes

- **vs HNSW**: HGraph uses separate route/bottom graphs instead of layers in a single graph
- **vs DiskANN**: HGraph is memory-based, not disk-based
- **vs IVF**: HGraph uses graph structure, not partition-based search
- **vs BruteForce**: HGraph is approximate, BruteForce is exact

**Sources:** Overview system diagrams, [src/algorithm/inner_index_interface.h]()

---

## Testing

HGraph has comprehensive test coverage:

| Test Category | File | Coverage |
|--------------|------|----------|
| Factory tests | [tests/test_hgraph.cpp:291-460]() | Parameter validation, edge cases |
| Build tests | [tests/test_hgraph.cpp:496-542]() | Build and continue-add patterns |
| Search tests | [tests/test_index.cpp:404-442]() | KNN, range, filter search |
| Concurrency tests | [tests/test_index.cpp:211-220]() | Concurrent operations |
| Serialization tests | [tests/test_index.cpp:182-208]() | Save/load validation |
| Update tests | [tests/test_index.cpp:91-171]() | UpdateId, UpdateVector |

**Test fixtures:**
- `HGraphTestIndex`: Main test class [tests/test_hgraph.cpp:38-92]()
- `TestDatasetPool`: Dataset generation [fixtures/test_dataset_pool.h]()
- `TestIndex`: Base test utilities [tests/test_index.h:39-322]()

**Sources:** [tests/test_hgraph.cpp](), [tests/test_index.cpp](), [tests/test_index.h]()

---

# Page: HNSW

# HNSW

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/algorithm/hnswlib/algorithm_interface.h](src/algorithm/hnswlib/algorithm_interface.h)
- [src/algorithm/hnswlib/hnswalg.cpp](src/algorithm/hnswlib/hnswalg.cpp)
- [src/algorithm/hnswlib/hnswalg.h](src/algorithm/hnswlib/hnswalg.h)
- [src/algorithm/hnswlib/hnswalg_static.h](src/algorithm/hnswlib/hnswalg_static.h)
- [src/index/hnsw.cpp](src/index/hnsw.cpp)
- [src/index/hnsw.h](src/index/hnsw.h)
- [src/index/hnsw_test.cpp](src/index/hnsw_test.cpp)
- [tests/test_index_old.cpp](tests/test_index_old.cpp)

</details>



## Purpose and Scope

This document covers the HNSW (Hierarchical Navigable Small World) index implementation in vsag. HNSW is an approximate nearest neighbor search algorithm that builds a multi-layer graph structure where each layer is a proximity graph with increasingly sparse connections. The implementation provides both dynamic and static variants, with optional features including conjugate graph enhancement, reversed edges for efficient removal, and product quantization for memory optimization.

For information about the HGraph index (the most feature-rich index in vsag), see [HGraph](#2.1). For other index types, see [Index Algorithms](#2).

---

## Architecture Overview

The HNSW implementation consists of three architectural layers: a public API wrapper (`vsag::HNSW`), core algorithm implementations (`hnswlib::HierarchicalNSW` and `hnswlib::StaticHierarchicalNSW`), and optional enhancement structures.

### Component Hierarchy

```mermaid
graph TB
    subgraph "Public API Layer"
        HNSW["vsag::HNSW<br/>Index Interface"]
    end
    
    subgraph "Algorithm Layer"
        AlgoInterface["hnswlib::AlgorithmInterface&lt;float&gt;<br/>Virtual Base"]
        HierNSW["hnswlib::HierarchicalNSW<br/>Dynamic HNSW"]
        StaticNSW["hnswlib::StaticHierarchicalNSW<br/>Static HNSW + PQ"]
    end
    
    subgraph "Enhancement Structures"
        ConjGraph["ConjugateGraph<br/>Search Enhancement"]
        RevEdges["Reversed Edges<br/>Removal Support"]
    end
    
    subgraph "Core Components"
        Space["SpaceInterface<br/>Distance Function"]
        VisitedPool["VisitedListPool<br/>Visited Tracking"]
        BlockMgr["BlockManager<br/>Memory Management"]
        LabelLookup["label_lookup_<br/>ID Mapping"]
    end
    
    HNSW --> HierNSW
    HNSW --> StaticNSW
    HierNSW --> AlgoInterface
    StaticNSW --> AlgoInterface
    
    HNSW -.optional.-> ConjGraph
    HierNSW -.optional.-> RevEdges
    
    HierNSW --> Space
    HierNSW --> VisitedPool
    HierNSW --> BlockMgr
    HierNSW --> LabelLookup
    
    StaticNSW --> Space
    StaticNSW --> VisitedPool
    StaticNSW --> BlockMgr
```

**Sources:** [src/index/hnsw.h:61-485](), [src/algorithm/hnswlib/hnswalg.h:62-469](), [src/algorithm/hnswlib/hnswalg_static.h:41-254]()

---

## Key Classes and Their Roles

### vsag::HNSW

The public-facing index class that implements the `vsag::Index` interface. It acts as a wrapper that manages the underlying algorithm implementation and provides thread-safe operations.

| Member | Type | Purpose |
|--------|------|---------|
| `alg_hnsw_` | `std::shared_ptr<hnswlib::AlgorithmInterface<float>>` | Pointer to actual algorithm (HierarchicalNSW or StaticHierarchicalNSW) |
| `space_` | `std::shared_ptr<hnswlib::SpaceInterface>` | Distance function (L2, IP, Cosine) |
| `conjugate_graph_` | `std::shared_ptr<ConjugateGraph>` | Optional enhancement structure |
| `use_static_` | `bool` | Flag for static vs dynamic variant |
| `use_reversed_edges_` | `bool` | Flag for reversed edges support |
| `rw_mutex_` | `std::shared_mutex` | Reader-writer lock for thread safety |

**Sources:** [src/index/hnsw.h:456-485](), [src/index/hnsw.cpp:53-103]()

### hnswlib::HierarchicalNSW

The core dynamic HNSW implementation that supports incremental insertions, updates, and deletions.

| Member | Type | Purpose |
|--------|------|---------|
| `data_level0_memory_` | `std::shared_ptr<BlockManager>` | Storage for layer 0 (base layer) data |
| `link_lists_` | `char**` | Storage for higher layer connections |
| `element_levels_` | `int*` | Level assignment for each element |
| `label_lookup_` | `vsag::STLUnorderedMap<LabelType, InnerIdType>` | External ID to internal ID mapping |
| `enterpoint_node_` | `InnerIdType` | Entry point for search |
| `max_level_` | `int` | Current maximum layer |
| `visited_list_pool_` | `VisitedListPool*` | Pool for visited tracking arrays |
| `reversed_level0_link_list_` | `reverselinklist**` | Optional reversed edges for layer 0 |
| `reversed_link_lists_` | `vsag::UnorderedMap<int, reverselinklist>**` | Optional reversed edges for upper layers |

**Sources:** [src/algorithm/hnswlib/hnswalg.h:62-469](), [src/algorithm/hnswlib/hnswalg.cpp:28-79]()

### hnswlib::StaticHierarchicalNSW

A static variant optimized for read-only workloads with product quantization support for reduced memory footprint.

| Member | Type | Purpose |
|--------|------|---------|
| `pq_map` | `uint8_t*` | Product quantization codes |
| `pq_book` | `CodeBook` | PQ codebook (clusters per subspace) |
| `node_cluster_dist_` | `float*` | Cluster distances for DCO optimization |
| `error_quantile` | `float` | Error quantile for search optimization |

**Sources:** [src/algorithm/hnswlib/hnswalg_static.h:41-254](), [src/algorithm/hnswlib/hnswalg_static.h:102-111]()

---

## Multi-Layer Graph Structure

HNSW organizes vectors in a hierarchical graph where each layer is a proximity graph. Higher layers have sparser connections, enabling fast navigation to the search region.

### Layer Architecture

```mermaid
graph TB
    subgraph "Layer Structure"
        L2["Layer 2 (Sparse)<br/>M connections per node"]
        L1["Layer 1 (Medium)<br/>M connections per node"]
        L0["Layer 0 (Dense)<br/>2M connections per node"]
    end
    
    subgraph "Node Assignment"
        Entry["enterpoint_node_<br/>Top Layer Entry"]
        Level["element_levels_[i]<br/>Random level per vector"]
        Mult["mult_ = 1/log(M)<br/>Level probability"]
    end
    
    subgraph "Memory Layout - Layer 0"
        Block["BlockManager<br/>data_level0_memory_"]
        Layout["Per Node:<br/>├─ linklistsizeint (neighbors count)<br/>├─ InnerIdType[2M] (neighbor IDs)<br/>├─ Vector Data (dim * sizeof(type))<br/>└─ LabelType (external ID)"]
    end
    
    subgraph "Memory Layout - Upper Layers"
        LinkList["char** link_lists_<br/>Per-element allocation"]
        UpperLayout["Per Node Per Layer:<br/>├─ linklistsizeint (neighbors count)<br/>└─ InnerIdType[M] (neighbor IDs)"]
    end
    
    Entry --> L2
    L2 --> L1
    L1 --> L0
    
    Level -.determines.-> L2
    Level -.determines.-> L1
    
    Mult -.controls.-> Level
    
    Block --> Layout
    LinkList --> UpperLayout
```

**Sources:** [src/algorithm/hnswlib/hnswalg.h:66-113](), [src/algorithm/hnswlib/hnswalg.cpp:44-78](), [src/algorithm/hnswlib/hnswalg.cpp:61-77]()

### Memory Layout Details

Layer 0 uses contiguous block-based allocation via `BlockManager`, while upper layers use per-element allocations:

| Layout Component | Size | Purpose |
|------------------|------|---------|
| `linklistsizeint` | 4 bytes | Number of neighbors (upper 2 bytes: count, lower 2 bytes: delete mark) |
| Neighbor IDs (L0) | `maxM0_ * 4` bytes | Up to `2M` neighbor internal IDs |
| Neighbor IDs (L1+) | `maxM_ * 4` bytes | Up to `M` neighbor internal IDs |
| Vector Data | `dim * data_size` | Actual vector (float32 or int8) |
| External Label | 8 bytes | User-provided ID |

**Sources:** [src/algorithm/hnswlib/hnswalg.cpp:61-77]()

---

## Core Operations

### Build Operation

The build process initializes the index with a batch of vectors, constructing the hierarchical graph structure.

```mermaid
graph TB
    Start["HNSW::build()"]
    ValidateDim["Validate dimension"]
    Lock["Acquire write lock<br/>unique_lock(rw_mutex_)"]
    
    subgraph "Per Vector"
        GetLevel["getRandomLevel()<br/>Assign layer"]
        AddL0["Add to layer 0<br/>searchBaseLayer()"]
        Connect0["mutuallyConnectNewElement()<br/>Connect at layer 0"]
        AddUpper["For each upper layer"]
        SearchUpper["searchBaseLayer(layer)"]
        ConnectUpper["mutuallyConnectNewElement(layer)"]
    end
    
    UpdateEntry["Update enterpoint_node_<br/>if new max level"]
    EncodeStatic["encode_hnsw_data()<br/>(Static variant only)"]
    
    Start --> ValidateDim
    ValidateDim --> Lock
    Lock --> GetLevel
    GetLevel --> AddL0
    AddL0 --> Connect0
    Connect0 --> AddUpper
    AddUpper --> SearchUpper
    SearchUpper --> ConnectUpper
    ConnectUpper --> UpdateEntry
    UpdateEntry --> EncodeStatic
```

**Sources:** [src/index/hnsw.cpp:105-156](), [src/algorithm/hnswlib/hnswalg.cpp:757-826]()

### Search Operation

KNN search traverses the graph from top to bottom, maintaining a candidate set at each layer.

```mermaid
graph TB
    Start["HNSW::knn_search()"]
    ValidateParams["Validate k, ef_search, dim"]
    GetEntry["ep_id = enterpoint_node_"]
    
    subgraph "Upper Layers (L2→L1)"
        SearchUpper["searchBaseLayer(ep_id, layer)<br/>Find closest at this layer"]
        UpdateEP["ep_id = closest node"]
    end
    
    subgraph "Layer 0 Search"
        SearchL0["searchBaseLayerST<br/>&lt;has_deletions&gt;(ep_id, ef)"]
        Filter["Apply filter (optional)"]
        IterCtx["IteratorFilterContext<br/>(optional for iterative search)"]
        CandSet["Maintain candidate_set<br/>and top_candidates"]
        Visited["Track visited nodes<br/>via VisitedListPool"]
    end
    
    subgraph "Enhancement (Optional)"
        ConjEnh["ConjugateGraph::EnhanceResult()<br/>Add conjugate neighbors"]
    end
    
    Results["Return top-k results"]
    
    Start --> ValidateParams
    ValidateParams --> GetEntry
    GetEntry --> SearchUpper
    SearchUpper --> UpdateEP
    UpdateEP --> SearchL0
    SearchL0 --> Filter
    SearchL0 --> IterCtx
    Filter --> CandSet
    IterCtx --> CandSet
    CandSet --> Visited
    Visited --> ConjEnh
    ConjEnh --> Results
```

**Sources:** [src/index/hnsw.cpp:253-381](), [src/algorithm/hnswlib/hnswalg.cpp:491-619]()

### Add Operation with Tombstone Recovery

The add operation includes special handling for mark-deleted (tombstone) vectors, attempting to recover them.

```mermaid
graph TB
    Start["HNSW::add()"]
    CheckDim["Validate dimension"]
    
    subgraph "Per Vector"
        CheckTomb{"isTombLabel(id)?"}
        RecoverMark["recoverMarkDelete(id)"]
        TryUpdate["UpdateVector(id, vector, false)"]
        UpdateSuccess{"Update successful?"}
        MarkAgain["markDelete(id)"]
        NormalAdd["addPoint(vector, id)"]
        CheckDup{"Already exists?"}
    end
    
    Start --> CheckDim
    CheckDim --> CheckTomb
    
    CheckTomb -->|Yes| RecoverMark
    RecoverMark --> TryUpdate
    TryUpdate --> UpdateSuccess
    UpdateSuccess -->|Yes| Next["Continue"]
    UpdateSuccess -->|No| MarkAgain
    MarkAgain --> NormalAdd
    
    CheckTomb -->|No| NormalAdd
    NormalAdd --> CheckDup
    CheckDup -->|Yes| AddToFailed["Add to failed_ids"]
    CheckDup -->|No| Next
```

**Sources:** [src/index/hnsw.cpp:158-232](), [src/algorithm/hnswlib/hnswalg.cpp:185-218]()

---

## Update and Remove Operations

### Update Vector

Vector updates verify neighborhood consistency before modifying data in-place.

The `update_vector` function implements a safety check mechanism:

1. **Self-distance check**: Compares old and new vector distances to itself
2. **Neighborhood check**: Ensures new vector is still closer to itself than to its neighbors
3. **Force update option**: Bypasses checks when `force_update = true`

```mermaid
graph TB
    Start["HNSW::update_vector(id, new_vec, force)"]
    StaticCheck{"use_static_?"}
    GetInternal["internal_id = getInternalId(id)"]
    
    subgraph "Safety Checks (if !force)"
        SelfDist["Compare old vs new<br/>self-distance"]
        SelfSame{"Distance same?"}
        GetNeighbors["getNeighborsInternalId()"]
        
        subgraph "Per Neighbor"
            NeighDist["Calculate distance to<br/>new vector"]
            Compare{"neighbor_dist < self_dist?"}
        end
    end
    
    UpdateData["updateVector(id, new_vec)<br/>In-place update"]
    
    Start --> StaticCheck
    StaticCheck -->|Yes| Error["ErrorType::UNSUPPORTED"]
    StaticCheck -->|No| GetInternal
    GetInternal --> SelfDist
    SelfDist --> SelfSame
    SelfSame -->|Yes| Return["Return true"]
    SelfSame -->|No| GetNeighbors
    GetNeighbors --> NeighDist
    NeighDist --> Compare
    Compare -->|Yes| ReturnFalse["Return false"]
    Compare -->|No| UpdateData
    UpdateData --> Return
```

**Sources:** [src/index/hnsw.cpp:786-838](), [src/algorithm/hnswlib/hnswalg.cpp:434-435]()

### Remove with Reversed Edges

When `use_reversed_edges_ = true`, removal modifies the graph structure. Otherwise, it only marks deletion.

| Remove Mode | Implementation | Graph Modification |
|-------------|----------------|-------------------|
| **Mark-only** (default) | `markDelete(id)` | Sets DELETE_MARK bit in linklistsizeint |
| **With reversed edges** | `removePoint(id)` | Removes node and repairs incoming edges |

The reversed edges variant maintains `reversed_level0_link_list_` and `reversed_link_lists_` structures:

```mermaid
graph LR
    Node["Node A"]
    NeighborB["Neighbor B"]
    NeighborC["Neighbor C"]
    
    subgraph "Forward Edges"
        Node -->|"link_lists_"| NeighborB
        Node -->|"link_lists_"| NeighborC
    end
    
    subgraph "Reversed Edges"
        NeighborB -->|"reversed_level0_link_list_"| Node
        NeighborC -->|"reversed_level0_link_list_"| Node
    end
```

**Sources:** [src/index/hnsw.cpp:840-867](), [src/algorithm/hnswlib/hnswalg.cpp:369-370](), [src/algorithm/hnswlib/hnswalg.cpp:105-123]()

---

## Static HNSW with Product Quantization

The static variant (`StaticHierarchicalNSW`) is optimized for read-only workloads and includes product quantization for memory reduction.

### PQ-Enhanced Search

Static HNSW uses Distance Computation Optimization (DCO) to reduce exact distance calculations.

```mermaid
graph TB
    Start["searchBaseLayerPQinfer()"]
    Init["Initialize:<br/>answers (KNN set R1)<br/>top_candidates (result set R2)<br/>candidate_set (search set S)"]
    
    subgraph "Main Search Loop"
        GetCandidate["Get smallest from S"]
        TermCheck{"(-distance) > R.top<br/>and |R| == ef?"}
        GetNeighbors["Get neighbors of current"]
        
        subgraph "Per Neighbor"
            Visited{"Already visited?"}
            RFull{"R1 full (|R1| == k)?"}
            ExactDist["Calculate exact distance<br/>fstdistfunc_()"]
            ApproxDist["Calculate PQ distance<br/>naive_product_map_dist()"]
            DCO{"app_dist - node_dist<br/>> lower_bound?"}
            AddToCand["Add to S with approx dist"]
            ExactCalc["Calculate exact distance"]
            AddToR["Add to R1 and R2"]
        end
    end
    
    Return["Return R1 (answers)"]
    
    Start --> Init
    Init --> GetCandidate
    GetCandidate --> TermCheck
    TermCheck -->|Yes| Return
    TermCheck -->|No| GetNeighbors
    GetNeighbors --> Visited
    Visited -->|No| RFull
    RFull -->|No| ExactDist
    RFull -->|Yes| ApproxDist
    ApproxDist --> DCO
    DCO -->|Yes| AddToCand
    DCO -->|No| ExactCalc
    ExactCalc --> AddToR
    ExactDist --> AddToR
    AddToR --> GetCandidate
```

**Sources:** [src/algorithm/hnswlib/hnswalg_static.h:568-673]()

### PQ Data Structures

| Component | Type | Purpose |
|-----------|------|---------|
| `pq_map` | `uint8_t*` | Quantized codes for each vector |
| `pq_book` | `std::vector<std::vector<std::vector<float>>>` | Codebook: [chunk][cluster][sub_dim] |
| `node_cluster_dist_` | `float*` | Pre-computed cluster distances for DCO |
| `pq_chunk` | `size_t` | Number of subspaces |
| `pq_cluster` | `size_t` | Number of clusters per subspace |

**Sources:** [src/algorithm/hnswlib/hnswalg_static.h:102-111]()

---

## Conjugate Graph Enhancement

The conjugate graph is an auxiliary structure that stores additional edges between vectors, improving recall for difficult queries.

### ConjugateGraph Architecture

```mermaid
graph TB
    Main["Main HNSW Graph"]
    Conj["ConjugateGraph"]
    
    subgraph "ConjugateGraph Components"
        AddNeighbor["AddNeighbor(from, to)<br/>Add edge"]
        UpdateId["UpdateId(old, new)<br/>Update labels"]
        Enhance["EnhanceResult(results, dist_func)<br/>Add conjugate neighbors"]
        Serialize["Serialize()/Deserialize()"]
    end
    
    subgraph "Usage Flow"
        Search["KnnSearch()"]
        BaseResults["Base search results<br/>(size = k)"]
        Expand["Expand to LOOK_AT_K"]
        Filter["EnhanceResult()<br/>Add conjugate neighbors"]
        TopK["Select top-k from enhanced"]
    end
    
    Main -.augments.-> Conj
    Search --> BaseResults
    BaseResults --> Expand
    Expand --> Filter
    Filter --> TopK
```

**Sources:** [src/index/hnsw.cpp:312-356](), [src/impl/conjugate_graph.h]()

### Feedback and Pretrain

The conjugate graph supports two methods for building its structure:

1. **Feedback**: Learn from search results vs ground truth
2. **Pretrain**: Build from known vector relationships

```mermaid
graph TB
    subgraph "Feedback Flow"
        Query["Query vector"]
        Search["KnnSearch(query, k)"]
        GetGT["Get ground truth<br/>(brute_force or provided)"]
        BuildEdges["For each result:<br/>AddNeighbor(result[i], gt[0])"]
    end
    
    subgraph "Pretrain Flow"
        BaseVec["Base vector ID"]
        GenQuery["Generate synthetic query<br/>(base + random perturbation)"]
        SearchKNN["KnnSearch(synthetic_query, k)"]
        BuildEdges2["For each result:<br/>AddNeighbor(result[i], base_id)"]
    end
```

**Sources:** [src/index/hnsw.cpp:869-936](), [src/index/hnsw.cpp:991-1096]()

---

## Configuration Parameters

HNSW configuration is managed through `HnswParameters` and `HnswSearchParameters` structures.

### Build Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `max_degree` (M) | `size_t` | 16 | Maximum outgoing edges per node (min 2, max 2000) |
| `ef_construction` | `size_t` | 200 | Size of candidate set during build |
| `use_static` | `bool` | false | Enable static variant with PQ |
| `use_conjugate_graph` | `bool` | false | Enable conjugate graph enhancement |
| `use_reversed_edges` | `bool` | false | Enable reversed edges for removal |
| `normalize` | `bool` | false | Normalize vectors (for Cosine metric) |

**Sources:** [src/index/hnsw_zparameters.h](), [src/index/hnsw.cpp:53-103]()

### Search Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `ef_search` | `int64_t` | 100 | Size of candidate set during search (1 to AMPLIFICATION_FACTOR * k) |
| `use_conjugate_graph_search` | `bool` | false | Use conjugate graph enhancement |
| `skip_ratio` | `float` | 0.9 | Skip ratio for filtered search optimization |

The parameter parsing flow:

```mermaid
graph LR
    JSON["JSON String<br/>parameters"]
    Parse["HnswSearchParameters::<br/>FromJson()"]
    Validate["Validate ranges:<br/>1 ≤ ef_search ≤ max"]
    Execute["searchKnn(ef_search)"]
    
    JSON --> Parse
    Parse --> Validate
    Validate --> Execute
```

**Sources:** [src/index/hnsw.cpp:284-289](), [src/index/hnsw_zparameters.h]()

---

## Thread Safety and Concurrency

HNSW implements multi-level locking for concurrent operations.

### Locking Hierarchy

```mermaid
graph TB
    subgraph "Global Locks"
        ResizeMutex["resize_mutex_<br/>Protects resize operations"]
        MaxLevelMutex["max_level_mutex_<br/>Protects max_level and enterpoint"]
        LabelLookup["label_lookup_lock_<br/>Protects label_lookup_ map"]
        RWMutex["rw_mutex_ (in HNSW)<br/>Reader-writer lock"]
    end
    
    subgraph "Per-Node Locks"
        PointsLocks["points_locks_<br/>PointsMutex array<br/>Protects link lists and labels"]
    end
    
    subgraph "Concurrent Operations"
        Search["Search (Shared)<br/>Multiple threads simultaneously"]
        Add["Add (Shared + Fine-grained)<br/>Global shared, per-node exclusive"]
        Update["Update (Exclusive)<br/>Single thread at a time"]
    end
    
    ResizeMutex -.-> Add
    MaxLevelMutex -.-> Add
    LabelLookup -.-> Search
    LabelLookup -.-> Add
    RWMutex -.-> Search
    RWMutex -.-> Update
    PointsLocks -.-> Add
    PointsLocks -.-> Update
```

**Sources:** [src/algorithm/hnswlib/hnswalg.h:82-89](), [src/index/hnsw.h:477-478](), [src/algorithm/hnswlib/hnswalg.cpp:59]()

### Concurrent Search

Search operations acquire only shared locks, enabling multiple concurrent searches:

1. **Global shared lock**: `resize_mutex_` (shared)
2. **Label lookup**: Protected by read lock in `label_lookup_lock_`
3. **Point data access**: Protected by `SharedLock` in `points_locks_`

**Sources:** [src/algorithm/hnswlib/hnswalg.cpp:491-619]()

---

## Memory Management

HNSW uses specialized memory structures for efficient allocation and access.

### BlockManager for Layer 0

Layer 0 uses `BlockManager` for contiguous block-based allocation:

```mermaid
graph TB
    subgraph "BlockManager Architecture"
        Mgr["BlockManager<br/>data_level0_memory_"]
        Blocks["std::vector&lt;Block&gt;<br/>Multiple blocks"]
        
        Block1["Block 0<br/>[element 0...N-1]"]
        Block2["Block 1<br/>[element N...2N-1]"]
        BlockK["Block K<br/>[element KN...]"]
    end
    
    subgraph "Access Pattern"
        GetPtr["GetElementPtr(id, offset)"]
        CalcBlock["block_idx = id / elements_per_block"]
        CalcOffset["in_block_offset = id % elements_per_block"]
        Return["Return block[block_idx] + in_block_offset + offset"]
    end
    
    Mgr --> Blocks
    Blocks --> Block1
    Blocks --> Block2
    Blocks --> BlockK
    
    GetPtr --> CalcBlock
    CalcBlock --> CalcOffset
    CalcOffset --> Return
```

**Sources:** [src/algorithm/hnswlib/hnswalg.cpp:68-69](), [src/algorithm/hnswlib/block_manager.h]()

### Upper Layer Allocation

Upper layers use simple per-element allocations:

- Allocated via `allocator_->Allocate(element_levels_[i] * size_links_per_element_)`
- Stored in `link_lists_[i]`
- Each level within an element stored sequentially

**Sources:** [src/algorithm/hnswlib/hnswalg.cpp:96](), [src/algorithm/hnswlib/hnswalg.cpp:130-133]()

### Memory Estimation

```cpp
// Formula: estimateMemory(num_elements)
size_t size = 0;
size += sizeof(unsigned short int) * num_elements;  // visited_list_pool_
size += sizeof(int) * num_elements;                 // element_levels_
size += num_elements * size_data_per_element_;      // data_level0_memory_
if (use_reversed_edges_) {
    size += sizeof(reverselinklist*) * num_elements * 2;  // reversed edges
}
if (normalize_) {
    size += sizeof(float) * num_elements;  // molds_
}
size += sizeof(void*) * num_elements;              // link_lists_
size += sizeof(std::shared_mutex) * num_elements; // points_locks_
```

**Sources:** [src/algorithm/hnswlib/hnswalg.cpp:137-154]()

---

## Serialization Format

HNSW supports two serialization formats: BinarySet (multi-file) and stream (single-file).

### Serialization Structure

```mermaid
graph TB
    subgraph "BinarySet Format"
        Meta["SERIAL_META_KEY<br/>Metadata JSON"]
        HData["HNSW_DATA<br/>Graph structure + vectors"]
        CGData["CONJUGATE_GRAPH_DATA<br/>(Optional)"]
    end
    
    subgraph "Stream Format"
        GraphData["Graph Data<br/>From alg_hnsw_->saveIndex()"]
        ConjData["Conjugate Graph<br/>(Optional)"]
        Footer["Footer<br/>Metadata + Magic"]
    end
    
    subgraph "Graph Data Contents"
        MaxElems["max_elements_"]
        CurCount["cur_element_count_"]
        SizeData["size_data_per_element_"]
        MaxLevel["maxlevel_"]
        Entry["enterpoint_node_"]
        Levels["element_levels_[]"]
        L0Data["Layer 0 data"]
        UpperData["Upper layers data"]
        Labels["Label lookup table"]
    end
```

**Sources:** [src/index/hnsw.cpp:511-552](), [src/index/hnsw.cpp:668-703]()

### Deserialization with Backward Compatibility

The implementation detects format version:

1. Check for `SERIAL_META_KEY` (v0.15+) or `BLANK_INDEX` (v0.11)
2. Parse footer if present in stream format
3. Fall back to old format if neither found

**Sources:** [src/index/hnsw.cpp:554-610](), [src/index/hnsw.cpp:706-740]()

---

## Comparison: Dynamic vs Static HNSW

| Feature | Dynamic (HierarchicalNSW) | Static (StaticHierarchicalNSW) |
|---------|---------------------------|--------------------------------|
| **Incremental Add** | ✓ Supported | ✗ Not supported |
| **Remove** | ✓ Supported (mark or true removal) | ✗ Not supported |
| **Update** | ✓ Supported | ✗ Not supported |
| **Product Quantization** | ✗ Not available | ✓ Supported |
| **Memory Footprint** | Higher | Lower (with PQ) |
| **Build Speed** | Slower (incremental) | Faster (batch + encode) |
| **Search Speed** | Fast | Fast (DCO optimization) |
| **Range Search** | ✓ Supported | ✗ Not supported |
| **Dimension Constraint** | Any | Must be divisible by 4 |

**Sources:** [src/index/hnsw.cpp:77-100](), [src/index/hnsw.cpp:145-149](), [src/index/hnsw.cpp:169-172](), [src/index/hnsw.cpp:420-423]()

---

## Usage Example Pattern

Typical usage flow from factory creation to search:

```mermaid
sequenceDiagram
    participant User
    participant Factory
    participant HNSW
    participant HierarchicalNSW
    participant Space
    
    User->>Factory: CreateIndex("hnsw", params)
    Factory->>HNSW: new HNSW(HnswParameters)
    HNSW->>Space: new L2Space(dim)
    HNSW->>HierarchicalNSW: new HierarchicalNSW(space, M, ef)
    HierarchicalNSW->>HierarchicalNSW: init_memory_space()
    
    User->>HNSW: Build(dataset)
    HNSW->>HierarchicalNSW: addPoint() for each
    HierarchicalNSW->>HierarchicalNSW: searchBaseLayer() + connect
    
    User->>HNSW: KnnSearch(query, k, params)
    HNSW->>HierarchicalNSW: searchKnn()
    HierarchicalNSW->>HierarchicalNSW: searchBaseLayerST()
    HierarchicalNSW-->>HNSW: priority_queue results
    HNSW-->>User: DatasetPtr with IDs + distances
```

**Sources:** [src/index/hnsw.cpp:105-156](), [src/index/hnsw.cpp:253-381]()

---

# Page: IVF

# IVF

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/algorithm/brute_force.cpp](src/algorithm/brute_force.cpp)
- [src/algorithm/brute_force.h](src/algorithm/brute_force.h)
- [src/algorithm/ivf.cpp](src/algorithm/ivf.cpp)
- [src/algorithm/ivf.h](src/algorithm/ivf.h)
- [tests/test_brute_force.cpp](tests/test_brute_force.cpp)
- [tests/test_ivf.cpp](tests/test_ivf.cpp)

</details>



## Purpose and Scope

The IVF (Inverted File) index is a clustering-based approximate nearest neighbor search algorithm that partitions the vector space into buckets (clusters) for efficient retrieval. This document covers the IVF implementation in vsag, including its bucket-based architecture, partition strategies, training process, search flow, and support for quantization and filtering.

For information about other index types, see [Index Algorithms](#2). For exact brute-force search, see [BruteForce](#2.6).

**Sources:** [src/algorithm/ivf.h:35-183](), [src/algorithm/ivf.cpp:39-87]()

---

## Architecture Overview

The IVF index implements the `InnerIndexInterface` and consists of three primary subsystems: bucket storage, partition strategy, and optional reordering. Vectors are assigned to one or more buckets during insertion, and search operations scan a subset of candidate buckets to find approximate nearest neighbors.

```mermaid
graph TB
    subgraph "IVF Class"
        IVFClass["IVF<br/>(InnerIndexInterface)"]
    end
    
    subgraph "Core Components"
        Bucket["BucketInterface<br/>bucket_"]
        Partition["IVFPartitionStrategy<br/>partition_strategy_"]
        Reorder["FlattenInterface<br/>reorder_codes_<br/>(optional)"]
        LocationMap["Vector&lt;uint64_t&gt;<br/>location_map_"]
    end
    
    subgraph "Partition Strategies"
        IVFNearest["IVFNearestPartition<br/>(standard k-means)"]
        GNOIMI["GNOIMIPartition<br/>(two-level product)"]
    end
    
    subgraph "Support Systems"
        LabelTable["LabelTable<br/>label_table_"]
        AttrFilter["AttributeInvertedInterface<br/>attr_filter_index_"]
        ThreadPool["SafeThreadPool<br/>thread_pool_"]
    end
    
    IVFClass --> Bucket
    IVFClass --> Partition
    IVFClass --> Reorder
    IVFClass --> LocationMap
    IVFClass --> LabelTable
    IVFClass --> AttrFilter
    IVFClass --> ThreadPool
    
    Partition --> IVFNearest
    Partition --> GNOIMI
```

**Architecture Diagram: IVF Components and Dependencies**

The `IVF` class maintains:
- **bucket_**: Stores quantized vectors organized by bucket ID
- **partition_strategy_**: Determines bucket assignments for vectors and queries
- **location_map_**: Maps internal IDs to (bucket_id, offset_id) pairs for direct access
- **reorder_codes_**: Optional high-precision vectors for result reordering
- **thread_pool_**: Optional thread pool for parallel build and search operations

**Sources:** [src/algorithm/ivf.h:164-182](), [src/algorithm/ivf.cpp:240-275]()

---

## Key Components

### BucketInterface

The `BucketInterface` manages vector storage across multiple buckets. Each bucket stores vectors using a quantization scheme and maintains inner IDs for retrieval.

| Method | Purpose |
|--------|---------|
| `InsertVector()` | Add a vector to a specific bucket |
| `GetBucketSize()` | Get number of vectors in a bucket |
| `GetInnerIds()` | Retrieve inner IDs stored in a bucket |
| `ScanBucketById()` | Compute distances for all vectors in a bucket |
| `GetCodesById()` | Retrieve quantized code for a vector |
| `Train()` | Train quantizer on sample data |

**Sources:** [src/algorithm/ivf.cpp:245-248](), [src/algorithm/ivf.cpp:368-372]()

### IVFPartitionStrategy

The partition strategy determines which bucket(s) a vector belongs to. The base class `IVFPartitionStrategy` defines the interface:

| Method | Purpose |
|--------|---------|
| `Train()` | Learn bucket centroids from training data |
| `ClassifyDatas()` | Assign data vectors to buckets (build-time) |
| `ClassifyDatasForSearch()` | Find candidate buckets for query (search-time) |

Two implementations are provided:

**IVFNearestPartition**: Standard k-means based partitioning where each vector is assigned to its nearest centroid(s).

**GNOIMIPartition**: Two-level product quantization approach that creates `first_order_buckets × second_order_buckets` total buckets by partitioning the vector space into two subspaces.

**Sources:** [src/algorithm/ivf.cpp:249-257](), [src/algorithm/ivf.cpp:365-366](), [src/algorithm/ivf.cpp:729-730]()

### Location Map

The `location_map_` provides O(1) lookup from internal vector ID to its storage location:

```cpp
// location_map_[inner_id] = (bucket_id << 32) | offset_id
std::pair<BucketIdType, InnerIdType> get_location(InnerIdType inner_id);
```

The upper 32 bits store the bucket ID, and the lower 32 bits store the offset within that bucket.

**Sources:** [src/algorithm/ivf.h:179-181](), [src/algorithm/ivf.cpp:525-532]()

---

## Build and Train Flow

IVF requires a training phase before indexing. The process involves training the partition strategy and quantizers, then adding vectors to their assigned buckets.

```mermaid
flowchart TD
    Build["Build(dataset)"] --> Train["Train(dataset)"]
    Train --> SampleData["sample_train_data()<br/>(if needed)"]
    SampleData --> TrainPartition["partition_strategy_->Train()"]
    TrainPartition --> TrainBucket["bucket_->Train()"]
    TrainBucket --> TrainReorder["reorder_codes_->Train()<br/>(if use_reorder_)"]
    TrainReorder --> SetTrained["is_trained_ = true"]
    
    Build --> Add["Add(dataset)"]
    Add --> CheckTrained["Check is_trained_"]
    CheckTrained --> ClassifyVectors["partition_strategy_-><br/>ClassifyDatas()"]
    ClassifyVectors --> InsertLoop["For each vector"]
    InsertLoop --> InsertBucket["bucket_->InsertVector()"]
    InsertBucket --> UpdateLocation["Update location_map_"]
    UpdateLocation --> UpdateLabel["label_table_->Insert()"]
    UpdateLabel --> UpdateAttr["attr_filter_index_->Insert()<br/>(if enabled)"]
```

**Build and Train Flow Diagram**

### Training Process

1. **Sample Training Data**: If `train_sample_count` < total vectors, randomly sample vectors for training [src/algorithm/ivf.cpp:361-363]()
2. **Train Partition Strategy**: Learn bucket centroids using k-means or other clustering [src/algorithm/ivf.cpp:365]()
3. **Train Bucket Quantizer**: Learn quantization parameters (codebooks, scaling factors) [src/algorithm/ivf.cpp:368]()
4. **Train Reorder Codes**: If reordering enabled, train high-precision quantizer [src/algorithm/ivf.cpp:369-371]()

### Adding Vectors

1. **Unpack Buckets**: Prepare bucket storage for insertion [src/algorithm/ivf.cpp:381]()
2. **Classify Data**: Determine bucket assignment(s) for each vector [src/algorithm/ivf.cpp:389-390]()
3. **Insert Vectors**: Add to buckets, potentially using thread pool for parallelism [src/algorithm/ivf.cpp:407-444]()
4. **Update Metadata**: Maintain location map, label table, and attribute filter [src/algorithm/ivf.cpp:412-427]()
5. **Package Buckets**: Finalize bucket storage [src/algorithm/ivf.cpp:445]()

The `buckets_per_data_` parameter controls how many buckets each vector is assigned to. When > 1, the same vector appears in multiple buckets to improve recall.

**Sources:** [src/algorithm/ivf.cpp:346-447](), [src/algorithm/ivf.cpp:354-373]()

---

## Search Flow

Search operates by identifying candidate buckets for the query, scanning vectors within those buckets, and optionally reordering results.

```mermaid
flowchart TD
    Search["search&lt;mode&gt;(query, param)"] --> ClassifyQuery["partition_strategy_-><br/>ClassifyDatasForSearch()"]
    ClassifyQuery --> CreateComputer["bucket_->FactoryComputer()"]
    CreateComputer --> InitHeaps["Initialize heaps<br/>(one per thread)"]
    
    InitHeaps --> ParallelCheck{Parallel<br/>search?}
    ParallelCheck -->|Yes| ParallelScan["Multiple threads<br/>fetch buckets atomically"]
    ParallelCheck -->|No| SingleScan["Single thread<br/>scans buckets"]
    
    ParallelScan --> ScanBucket["For each bucket"]
    SingleScan --> ScanBucket
    
    ScanBucket --> ComputeDist["bucket_->ScanBucketById()"]
    ComputeDist --> FilterCheck{Apply<br/>filters?}
    FilterCheck -->|Yes| CheckAttr["Check attr_filter"]
    FilterCheck -->|No| CheckID["Check id_filter"]
    CheckAttr --> CheckID
    CheckID --> PushHeap["heap->Push(dist, id)"]
    
    PushHeap --> MoreBuckets{More<br/>buckets?}
    MoreBuckets -->|Yes| ScanBucket
    MoreBuckets -->|No| MergeHeaps["Merge thread heaps"]
    
    MergeHeaps --> Dedup{buckets_per_data<br/>> 1?}
    Dedup -->|Yes| DeduplicateIDs["Keep min distance<br/>per origin_id"]
    Dedup -->|No| ReturnHeap["Return heap"]
    DeduplicateIDs --> ReturnHeap
```

**Search Flow Diagram**

### Search Parameters

The `InnerSearchParam` structure controls search behavior:

| Parameter | Purpose |
|-----------|---------|
| `scan_bucket_size` | Number of buckets to scan |
| `factor` | Multiplier for topk when reordering |
| `first_order_scan_ratio` | Ratio for GNO-IMI first-order scanning |
| `parallel_search_thread_count` | Number of threads for parallel search |
| `is_inner_id_allowed` | Filter for valid IDs |

**Sources:** [src/algorithm/ivf.cpp:674-693]()

### Bucket Scanning

Each candidate bucket is scanned by:
1. Computing distances for all vectors in the bucket [src/algorithm/ivf.cpp:782]()
2. Applying attribute filters if configured [src/algorithm/ivf.cpp:783-787]()
3. Checking ID filter validity [src/algorithm/ivf.cpp:793]()
4. Pushing valid results to the heap [src/algorithm/ivf.cpp:796-808]()

### Deduplication

When `buckets_per_data_ > 1`, vectors appear in multiple buckets. After scanning, duplicate IDs are removed by keeping only the minimum distance for each unique origin ID [src/algorithm/ivf.cpp:838-864]().

**Sources:** [src/algorithm/ivf.cpp:724-867]()

---

## Configuration Parameters

### External Parameter Mapping

IVF uses the `CheckAndMappingExternalParam()` pattern to map user-friendly external parameters to internal nested structures:

```cpp
{
  "buckets_count": 300,                     // -> BUCKET_PARAMS_KEY.BUCKETS_COUNT_KEY
  "base_quantization_type": "sq8",          // -> BUCKET_PARAMS_KEY.QUANTIZATION_PARAMS_KEY.TYPE_KEY
  "precise_quantization_type": "fp32",      // -> PRECISE_CODES_KEY.QUANTIZATION_PARAMS_KEY.TYPE_KEY
  "use_reorder": true,                      // -> USE_REORDER_KEY
  "use_residual": false,                    // -> BUCKET_PARAMS_KEY.BUCKET_USE_RESIDUAL_KEY
  "buckets_per_data": 1,                    // -> BUCKET_PER_DATA_KEY
  "thread_count": 1,                        // -> BUILD_THREAD_COUNT_KEY
  "ivf_train_sample_count": 65536,          // -> IVF_TRAIN_SAMPLE_COUNT_KEY
  "partition_strategy_type": "ivf"          // -> IVF_PARTITION_STRATEGY_PARAMS_KEY.IVF_PARTITION_STRATEGY_TYPE_KEY
}
```

**Sources:** [src/algorithm/ivf.cpp:89-238]()

### Internal Parameter Structure

The `IVFParameter` class contains nested parameter objects:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `bucket_param` | `BucketParameter` | Bucket storage and quantization settings |
| `ivf_partition_strategy_parameter` | `IVFPartitionStrategyParameter` | Partition strategy configuration |
| `precise_codes_param` | `FlattenParameter` | High-precision reorder codes |
| `buckets_per_data` | `int` | Number of buckets per vector |
| `use_reorder` | `bool` | Enable two-stage reordering |
| `build_thread_count` | `int` | Threads for parallel build |
| `train_sample_count` | `int64_t` | Maximum training samples |

**Sources:** [src/algorithm/ivf.cpp:234-237]()

---

## Partition Strategies

### IVFNearestPartition

Standard IVF using k-means clustering. Each vector is assigned to its `buckets_per_data` nearest centroids.

**Training**: Runs k-means on training data to learn `buckets_count` centroids.

**Build-time Classification**: Finds nearest centroids for each data vector.

**Search-time Classification**: Finds `scan_buckets_count` nearest centroids to the query.

**Sources:** [src/algorithm/ivf.cpp:249-252]()

### GNOIMIPartition

Two-level product quantization that splits the vector into two subspaces, creating `first_order_buckets_count × second_order_buckets_count` total buckets.

**Training**: Learns separate centroids for each subspace.

**Build-time Classification**: Assigns based on nearest centroids in each subspace.

**Search-time Classification**: Uses `first_order_scan_ratio` to control first-order bucket selection, then selects second-order buckets within each first-order bucket.

**Configuration Example**:
```json
{
  "partition_strategy_type": "gno_imi",
  "first_order_buckets_count": 15,
  "second_order_buckets_count": 15
  // Total buckets = 15 × 15 = 225
}
```

**Sources:** [src/algorithm/ivf.cpp:253-256](), [tests/test_ivf.cpp:216-277]()

---

## Quantization and Reordering

### Base Quantization

Vectors stored in buckets are quantized according to `base_quantization_type`:

| Type | Description | Memory |
|------|-------------|--------|
| `fp32` | Full precision | 4 bytes/dim |
| `bf16` | Brain float 16 | 2 bytes/dim |
| `fp16` | Half precision | 2 bytes/dim |
| `sq8` | 8-bit scalar quantization | 1 byte/dim |
| `sq8_uniform` | Uniform 8-bit quantization | 1 byte/dim |
| `pq` | Product quantization | configurable |
| `pqfs` | Fast scan product quantization | configurable |

**Sources:** [tests/test_ivf.cpp:84-92]()

### Residual Quantization

When `use_residual = true`, vectors are stored as residuals (differences from their assigned centroids) rather than original vectors. This can improve quantization accuracy but changes distance semantics.

**Configuration**:
```cpp
bucket_->SetStrategy(partition_strategy_);  // Enable residual computation
```

**Sources:** [src/algorithm/ivf.cpp:263-265]()

### Two-Stage Reordering

When `use_reorder = true`, IVF performs a two-stage search:

1. **Stage 1**: Search buckets using base quantization with `topk × factor` results
2. **Stage 2**: Reorder top candidates using high-precision `reorder_codes_`

This trades compute time for higher recall by using fast quantized search followed by precise reranking.

**Sources:** [src/algorithm/ivf.cpp:258-262](), [src/algorithm/ivf.cpp:457-475](), [src/algorithm/ivf.cpp:696-710]()

---

## Concurrency Model

### Parallel Build

Build operations can use a thread pool for parallel vector insertion:

```mermaid
graph LR
    Main["Main Thread"] --> Classify["ClassifyDatas()"]
    Classify --> Enqueue["Enqueue tasks"]
    Enqueue --> T1["Thread 1:<br/>InsertVector()"]
    Enqueue --> T2["Thread 2:<br/>InsertVector()"]
    Enqueue --> T3["Thread 3:<br/>InsertVector()"]
    T1 --> Wait["Wait all futures"]
    T2 --> Wait
    T3 --> Wait
    Wait --> Package["Package buckets"]
```

**Parallel Build Diagram**

Each thread:
1. Inserts vectors into buckets [src/algorithm/ivf.cpp:411-413]()
2. Acquires `label_lookup_mutex_` to update location map [src/algorithm/ivf.cpp:414-418]()
3. Updates attribute filter if enabled [src/algorithm/ivf.cpp:419-423]()

**Sources:** [src/algorithm/ivf.cpp:430-444](), [src/algorithm/ivf.cpp:266-270]()

### Parallel Search

Search supports multiple threads scanning buckets concurrently:

```mermaid
graph TB
    Query["Query Vector"] --> Classify["ClassifyDatasForSearch()"]
    Classify --> CandidateBuckets["Candidate Buckets<br/>[B1, B2, ..., Bn]"]
    CandidateBuckets --> AtomicCounter["atomic&lt;uint64_t&gt;<br/>cur_bucket_num"]
    
    AtomicCounter --> T1["Thread 1:<br/>fetch_add(1)"]
    AtomicCounter --> T2["Thread 2:<br/>fetch_add(1)"]
    AtomicCounter --> T3["Thread 3:<br/>fetch_add(1)"]
    
    T1 --> Scan1["ScanBucketById()"]
    T2 --> Scan2["ScanBucketById()"]
    T3 --> Scan3["ScanBucketById()"]
    
    Scan1 --> Heap1["Local Heap"]
    Scan2 --> Heap2["Local Heap"]
    Scan3 --> Heap3["Local Heap"]
    
    Heap1 --> Merge["Merge all heaps"]
    Heap2 --> Merge
    Heap3 --> Merge
```

**Parallel Search Diagram**

Each thread maintains its own heap and atomically fetches bucket IDs to process [src/algorithm/ivf.cpp:760-812](). After all buckets are scanned, heaps are merged [src/algorithm/ivf.cpp:824-836]().

**Sources:** [src/algorithm/ivf.cpp:754-836]()

---

## Serialization and Deserialization

### Serialization Format (v0.15+)

IVF uses a footer-based serialization format:

```
+---------------------------+
| BucketInterface           |
+---------------------------+
| IVFPartitionStrategy      |
+---------------------------+
| LabelTable                |
+---------------------------+
| FlattenInterface (reorder)|  (if use_reorder_)
+---------------------------+
| AttributeInvertedInterface|  (if use_attribute_filter_)
+---------------------------+
| Footer                    |
|  - Metadata               |
|    - basic_info           |
|    - datacell_offsets     |
|    - datacell_sizes       |
+---------------------------+
```

### Metadata Structure

The footer contains:
- **basic_info**: `total_elements_`, `use_reorder_`, `is_trained_`, `dim_`, `data_type_`, `metric_`, `index_param`
- **datacell_offsets**: Byte offsets for each serialized component
- **datacell_sizes**: Size in bytes of each component

**Sources:** [src/algorithm/ivf.cpp:556-592]()

### Deserialization Process

1. Parse footer from end of stream [src/algorithm/ivf.cpp:602]()
2. If footer exists (v0.15+):
   - Extract metadata [src/algorithm/ivf.cpp:628-648]()
   - Read components by offset and size [src/algorithm/ivf.cpp:655-664]()
3. If no footer (v0.14):
   - Read components sequentially [src/algorithm/ivf.cpp:607-624]()
4. Rebuild location map [src/algorithm/ivf.cpp:669]()

**Sources:** [src/algorithm/ivf.cpp:599-672]()

---

## Merge Support

IVF supports merging multiple indexes with compatible models using the `Merge()` operation.

### Merge Requirements

Two IVF indexes can be merged if:
1. Both have the same index type (IVF)
2. `use_reorder_` settings match
3. Exported models are identical (centroids, quantization parameters)

### Merge Process

```cpp
void merge_one_unit(const MergeUnit& unit) {
    // 1. Validate compatibility
    check_merge_illegal(unit);
    
    // 2. Merge label tables with ID mapping function
    this->label_table_->MergeOther(other->label_table_, unit.id_map_func);
    
    // 3. Merge bucket storage with bias
    auto bias = this->total_elements_;
    this->bucket_->MergeOther(other->bucket_, bias);
    
    // 4. Merge reorder codes if enabled
    if (this->use_reorder_) {
        this->reorder_codes_->MergeOther(other->reorder_codes_, bias);
    }
    
    // 5. Update total element count
    this->total_elements_ += other->total_elements_;
}
```

After merging all units, `fill_location_map()` rebuilds the location map by scanning all buckets.

**Sources:** [src/algorithm/ivf.cpp:516-523](), [src/algorithm/ivf.cpp:870-884](), [src/algorithm/ivf.cpp:971-985]()

---

## Feature Support Matrix

| Feature | Supported | Notes |
|---------|-----------|-------|
| Build | ✓ | Requires training first |
| Add After Build | ✓ | Concurrent adds supported |
| KNN Search | ✓ | With optional filtering |
| Range Search | ✓ | Only with FP32/BF16/FP16 base quantization |
| ID Filter | ✓ | Via `FilterPtr` |
| Attribute Filter | ✓ | Requires `use_attribute_filter = true` |
| Concurrent Search | ✓ | Multiple threads per query |
| Concurrent Add | ✓ | Parallel insertion |
| Serialize | ✓ | File, BinarySet, StreamWriter |
| Deserialize | ✓ | File, ReaderSet, StreamReader |
| Cal Distance By ID | ✓ | If base or reorder is FP32 |
| Get Data By IDs | ✓ | If FP32 base (non-cosine, non-residual) |
| Clone | ✓ | Via deep copy |
| Export Model | ✓ | For merge operations |
| Merge Index | ✓ | With compatible models |
| Train | ✓ | Required for quantization |

**Sources:** [src/algorithm/ivf.cpp:284-343]()

---

## Performance Considerations

### Memory Usage

Total memory depends on:
- **Bucket storage**: `total_vectors × base_code_size`
- **Reorder codes**: `total_vectors × precise_code_size` (if enabled)
- **Location map**: `total_vectors × 8 bytes`
- **Partition centroids**: `buckets_count × dim × 4 bytes`

### Search Performance Tuning

| Parameter | Effect | Recommendation |
|-----------|--------|----------------|
| `scan_buckets_count` | Higher → better recall, slower | Start with ~10% of total buckets |
| `factor` | Higher → better reorder recall, slower | Use 2-4 when reordering enabled |
| `buckets_per_data` | Higher → better recall, more memory | Use 1-2 for most cases |
| `parallel_search_thread_count` | Higher → faster search | Set to available CPU cores |
| `first_order_scan_ratio` | Controls GNO-IMI trade-off | 0.5-1.0 for GNO-IMI |

**Sources:** [src/algorithm/ivf.cpp:674-693](), [tests/test_ivf.cpp:113-120]()

### Build Performance

- Use `thread_count > 1` to parallelize insertion [tests/test_ivf.cpp:149]()
- Reduce `train_sample_count` for faster training on large datasets [tests/test_ivf.cpp:44]()
- Training time dominated by k-means clustering

**Sources:** [src/algorithm/ivf.cpp:266-270]()

---

# Page: Pyramid

# Pyramid

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cpp/107_index_pyramid.cpp](examples/cpp/107_index_pyramid.cpp)
- [src/algorithm/pyramid.cpp](src/algorithm/pyramid.cpp)
- [src/algorithm/pyramid.h](src/algorithm/pyramid.h)
- [src/algorithm/pyramid_zparameters.cpp](src/algorithm/pyramid_zparameters.cpp)
- [src/algorithm/pyramid_zparameters.h](src/algorithm/pyramid_zparameters.h)
- [src/algorithm/pyramid_zparameters_test.cpp](src/algorithm/pyramid_zparameters_test.cpp)
- [tests/test_pyramid.cpp](tests/test_pyramid.cpp)

</details>



## Purpose and Scope

This document describes the **Pyramid** index, a hierarchical tree-based indexing structure that organizes vectors using path-based routing. Pyramid provides approximate nearest neighbor search by partitioning data into a multi-level tree where each node can contain either a flat list of vectors or a navigable graph structure. This page covers the `IndexNode` architecture, path routing mechanism, node state transitions, build strategies, search operations, and concurrent access patterns.

For information about other graph-based indexes, see [HGraph](#2.1) and [HNSW](#2.2). For inverted file approaches, see [IVF](#2.3).

---

## Overview

The Pyramid index organizes vectors in a hierarchical tree structure where each node is represented by an `IndexNode` that can exist in one of three states: `NO_INDEX` (unbuilt), `FLAT` (flat vector list), or `GRAPH` (navigable graph). Users provide path strings (e.g., `"a/b/c"`) to route vectors through the tree during insertion and search operations.

### Architecture Diagram

```mermaid
graph TB
    subgraph "Pyramid Index Structure"
        Pyramid["Pyramid<br/>Main Index Class"]
        Root["root_<br/>shared_ptr&lt;IndexNode&gt;<br/>Root Node"]
        
        Pyramid --> Root
        
        Root --> Children1["children_<br/>UnorderedMap&lt;string, IndexNode&gt;"]
        Children1 --> Node1["IndexNode<br/>level_=1, status_=GRAPH"]
        Children1 --> Node2["IndexNode<br/>level_=1, status_=FLAT"]
        
        Node1 --> Children2["children_<br/>Level 2 Nodes"]
        Children2 --> Node3["IndexNode<br/>level_=2, status_=GRAPH"]
        
        Node1 --> Graph1["graph_<br/>SparseGraphDataCell"]
        Node3 --> Graph3["graph_<br/>SparseGraphDataCell"]
        
        Node2 --> IDs2["ids_<br/>Vector&lt;InnerIdType&gt;"]
    end
    
    subgraph "Storage and Support"
        BaseCodes["base_codes_<br/>FlattenInterfacePtr<br/>Vector Storage"]
        PreciseCodes["precise_codes_<br/>FlattenInterfacePtr<br/>Reorder Storage"]
        Pool["pool_<br/>VisitedListPool<br/>Search State"]
        Searcher["searcher_<br/>BasicSearcher<br/>Graph Navigation"]
        LabelTable["label_table_<br/>LabelTable<br/>ID Mapping"]
    end
    
    Pyramid --> BaseCodes
    Pyramid --> PreciseCodes
    Pyramid --> Pool
    Pyramid --> Searcher
    Pyramid --> LabelTable
```

**Sources:** [src/algorithm/pyramid.h:1-240](), [src/algorithm/pyramid.cpp:1-752]()

---

## IndexNode Structure

The `IndexNode` class is the fundamental building block of the Pyramid hierarchy. Each node represents a level in the tree and maintains its own index structure.

### IndexNode Class Definition

```mermaid
classDiagram
    class IndexNode {
        +enum Status
        +GraphInterfacePtr graph_
        +InnerIdType entry_point_
        +uint32_t level_
        +shared_mutex mutex_
        +Vector~InnerIdType~ ids_
        +uint32_t index_min_size_
        +Status status_
        -UnorderedMap children_
        -Allocator* allocator_
        -GraphInterfaceParamPtr graph_param_
        
        +Build(ODescent& odescent)
        +Init()
        +Search(SearchFunc, VisitedListPtr, DistHeapPtr, ef_search)
        +AddChild(string key)
        +GetChild(string key, bool need_init)
        +Serialize(StreamWriter)
        +Deserialize(StreamReader)
    }
    
    class Status {
        <<enumeration>>
        NO_INDEX
        FLAT
        GRAPH
    }
    
    IndexNode --> Status
```

### Key Data Members

| Member | Type | Purpose |
|--------|------|---------|
| `graph_` | `GraphInterfacePtr` | Graph structure when `status_ == GRAPH` |
| `entry_point_` | `InnerIdType` | Entry point ID for graph search |
| `level_` | `uint32_t` | Depth level in the tree hierarchy |
| `mutex_` | `std::shared_mutex` | Concurrent access control |
| `ids_` | `Vector<InnerIdType>` | Vector IDs when `status_ == FLAT` or during building |
| `children_` | `UnorderedMap<string, shared_ptr<IndexNode>>` | Child nodes indexed by path segment |
| `status_` | `Status` | Current node state: NO_INDEX, FLAT, or GRAPH |
| `index_min_size_` | `uint32_t` | Minimum size threshold to transition to GRAPH |

**Sources:** [src/algorithm/pyramid.h:42-87]()

---

## Path-Based Routing

Pyramid uses path strings to route vectors through the hierarchical tree during both insertion and search operations. Paths are delimited by `/` for single paths and `|` for multiple paths.

### Path Format

```mermaid
graph LR
    subgraph "Path String Examples"
        P1["'a/b/c'<br/>Single Path<br/>Level 0: a<br/>Level 1: b<br/>Level 2: c"]
        P2["'a/d|a/e'<br/>Multiple Paths<br/>Search both branches"]
        P3["'a'<br/>Shallow Path<br/>Only Level 0"]
    end
    
    subgraph "Parsed Structure"
        Parse["parse_path()"]
        Result["vector&lt;vector&lt;string&gt;&gt;<br/>[[a,b,c]]<br/>or [[a,d], [a,e]]"]
    end
    
    P1 --> Parse
    P2 --> Parse
    Parse --> Result
```

### Path Parsing Implementation

The `parse_path()` function splits path strings using delimiters:

| Function | Delimiter | Purpose |
|----------|-----------|---------|
| `split(str, PART_BAR)` | `\|` | Separate multiple paths |
| `split(str, PART_SLASH)` | `/` | Separate levels within a path |

During **insertion** [src/algorithm/pyramid.cpp:407-428](), the path is split and the vector is added to each node along the path (unless the level is in `no_build_levels_`):

1. Start at root node
2. For each path segment, get or create child node
3. Add vector ID to node's `ids_` (if level should be built)
4. Continue to next level

During **search** [src/algorithm/pyramid.cpp:276-296](), the query path is parsed and search is performed at matching nodes:

1. Parse query path into segments
2. Traverse tree following each path
3. Collect results from all valid leaf nodes
4. Merge and rank results

**Sources:** [src/algorithm/pyramid.cpp:33-39](), [src/algorithm/pyramid.cpp:679-688](), [src/algorithm/pyramid.cpp:276-296](), [src/algorithm/pyramid.cpp:407-428]()

---

## Node States and Transitions

Each `IndexNode` progresses through three states based on the number of vectors it contains.

### State Transition Diagram

```mermaid
stateDiagram-v2
    [*] --> NO_INDEX: Node created
    
    NO_INDEX --> FLAT: ids_.size() < index_min_size_<br/>Init() called
    NO_INDEX --> GRAPH: ids_.size() >= index_min_size_<br/>Init() called
    
    FLAT --> FLAT: Add more vectors<br/>Still below threshold
    
    GRAPH --> GRAPH: ODescent.Build()<br/>Graph constructed
    
    note right of NO_INDEX
        Initial state
        Accumulating ids_
        No index structure
    end note
    
    note right of FLAT
        Flat vector list
        Linear search
        Low overhead
    end note
    
    note right of GRAPH
        Graph navigation
        Approximate search
        High performance
    end note
```

### State Implementation

The `Init()` method [src/algorithm/pyramid.cpp:138-149]() determines the state transition:

```
if (status_ == Status::NO_INDEX) {
    if (ids_.size() >= index_min_size_) {
        graph_ = std::make_shared<SparseGraphDataCell>(...);
        status_ = Status::GRAPH;
    } else {
        status_ = Status::FLAT;
    }
}
```

### Search Behavior by State

| State | Search Method | Implementation |
|-------|---------------|----------------|
| `NO_INDEX` | Recurse to children | [src/algorithm/pyramid.cpp:168-171]() |
| `FLAT` | Brute force scan | [src/algorithm/pyramid.cpp:700-735]() |
| `GRAPH` | Graph navigation | [src/algorithm/pyramid.cpp:736-746]() |

In `FLAT` state [src/algorithm/pyramid.cpp:700-735]():
- Iterate through `ids_` vector
- Compute distances using `codes->Query()`
- Apply filter if provided
- Return heap of nearest neighbors

In `GRAPH` state [src/algorithm/pyramid.cpp:736-746]():
- Use `BasicSearcher` to navigate graph
- Start from `entry_point_`
- Apply graph-based pruning
- Return heap of nearest neighbors

**Sources:** [src/algorithm/pyramid.h:44](), [src/algorithm/pyramid.cpp:138-149](), [src/algorithm/pyramid.cpp:152-172](), [src/algorithm/pyramid.cpp:690-749]()

---

## Building Process

Pyramid supports two graph construction strategies: **NSW** (Navigable Small World) and **ODescent** (Optimized Descent). The strategy is selected via the `graph_type` parameter.

### Build Methods Comparison

```mermaid
graph TB
    subgraph "Build Strategy Selection"
        BuildCall["Build(DatasetPtr base)"]
        CheckType{"graph_type_ ==<br/>GRAPH_TYPE_VALUE_NSW?"}
        
        BuildCall --> CheckType
        
        CheckType -->|Yes| NSWBuild["Add(base)<br/>Incremental NSW<br/>Mutually connect points"]
        CheckType -->|No| ODescentBuild["build_by_odescent(base)<br/>Batch ODescent<br/>Global optimization"]
    end
    
    subgraph "NSW Incremental Build"
        NSWLoop["For each vector:<br/>add_one_point()"]
        NSWSearch["Graph search<br/>from entry_point_"]
        NSWConnect["mutually_connect_new_element()<br/>Update neighbors"]
        
        NSWLoop --> NSWSearch
        NSWSearch --> NSWConnect
    end
    
    subgraph "ODescent Batch Build"
        ODescentInit["root_->Build(odescent)"]
        ODescentRecurse["Recursively build<br/>all child nodes"]
        ODescentGraph["ODescent.Build(ids_)<br/>Construct graph"]
        ODescentSave["ODescent.SaveGraph(graph_)"]
        
        ODescentInit --> ODescentRecurse
        ODescentRecurse --> ODescentGraph
        ODescentGraph --> ODescentSave
    end
    
    NSWBuild --> NSWLoop
    ODescentBuild --> ODescentInit
```

### NSW Build Process

For NSW mode [src/algorithm/pyramid.cpp:625-631](), building uses incremental insertion via `Add()`:

1. **Initial Setup** [src/algorithm/pyramid.cpp:601-623](): Parse paths and populate `ids_` for each node
2. **Incremental Add** [src/algorithm/pyramid.cpp:407-443](): For each vector:
   - Traverse path to target nodes
   - Call `add_one_point()` at each node
3. **Point Insertion** [src/algorithm/pyramid.cpp:633-677]():
   - If node is empty, initialize entry point
   - Otherwise, search graph for nearest neighbors
   - Call `mutually_connect_new_element()` to update edges
   - Update entry point with probability `1/total_count`

### ODescent Build Process

For ODescent mode [src/algorithm/pyramid.cpp:175-195](), building is done in batch:

1. **Data Preparation**: Insert all vectors into `base_codes_`
2. **Recursive Build** [src/algorithm/pyramid.cpp:52-67](): `root_->Build(odescent)`
   - For each node with `ids_`, call `Init()` to determine state
   - If `GRAPH`, call `ODescent.Build(ids_)` and save graph
   - Recursively build all children
3. **Graph Construction**: ODescent globally optimizes graph connectivity

### No-Build Levels

The `no_build_levels_` parameter [src/algorithm/pyramid_zparameters.h:51]() specifies levels that should remain in `NO_INDEX` state:

- Vectors are still added to these nodes
- No index structure is created
- Search recurses directly to children
- Reduces memory for intermediate levels

**Sources:** [src/algorithm/pyramid.cpp:175-195](), [src/algorithm/pyramid.cpp:600-631](), [src/algorithm/pyramid.cpp:52-67](), [src/algorithm/pyramid.cpp:633-677](), [src/algorithm/pyramid_zparameters.h:51]()

---

## Search Operations

Pyramid supports both KNN search and range search with path-based filtering.

### Search Flow Diagram

```mermaid
sequenceDiagram
    participant Client
    participant Pyramid
    participant ParsePath as parse_path()
    participant Node as IndexNode
    participant SearchNode as search_node()
    participant Searcher as BasicSearcher
    participant Reorder as FlattenReorder
    
    Client->>Pyramid: KnnSearch(query, k, params)
    Pyramid->>ParsePath: Parse query paths
    ParsePath-->>Pyramid: vector<vector<string>>
    
    loop For each path
        Pyramid->>Node: Traverse tree via GetChild()
        Node-->>Pyramid: Target node
        Pyramid->>Node: Search(search_func, vl, result, ef_search)
        
        alt status == FLAT
            Node->>SearchNode: Brute force scan
            SearchNode->>SearchNode: Query distances via codes->Query()
            SearchNode->>SearchNode: Apply filter
            SearchNode-->>Node: DistHeapPtr results
        else status == GRAPH
            Node->>SearchNode: Graph navigation
            SearchNode->>Searcher: Search(graph, codes, vl, query, param)
            Searcher-->>SearchNode: DistHeapPtr results
        end
        
        Node-->>Pyramid: Merge results into heap
    end
    
    opt use_reorder_ == true
        Pyramid->>Reorder: Reorder(search_result, query, limit)
        Reorder-->>Pyramid: Refined results
    end
    
    Pyramid-->>Client: DatasetPtr results
```

### KNN Search Implementation

The `KnnSearch()` method [src/algorithm/pyramid.cpp:197-225]() performs:

1. **Parse Parameters** [src/algorithm/pyramid.cpp:202-216]():
   - Extract `ef_search`, `topk`, enable timeout
   - Wrap filter with `InnerIdWrapperFilter`

2. **Create Search Function** [src/algorithm/pyramid.cpp:218-220]():
   ```
   SearchFunc search_func = [&](const IndexNode* node, const VisitedListPtr& vl) {
       return this->search_node(node, vl, search_param, query, base_codes_, stats);
   };
   ```

3. **Execute Search** [src/algorithm/pyramid.cpp:222](): Call `search_impl()` which:
   - Parses query paths [src/algorithm/pyramid.cpp:276-292]()
   - Traverses tree to matching nodes
   - Calls `node->Search()` at each node
   - Merges results into single heap [src/algorithm/pyramid.cpp:152-172]()

4. **Optional Reordering** [src/algorithm/pyramid.cpp:298-300](): If `use_reorder_`, refine with `precise_codes_`

5. **Return Results** [src/algorithm/pyramid.cpp:310-328](): Convert heap to `Dataset`

### Range Search Implementation

`RangeSearch()` [src/algorithm/pyramid.cpp:227-259]() is similar to KNN search but:

- Sets `search_param.radius` instead of `topk`
- Multiplies user radius by `RADIUS_EPSILON = 1.1` for tolerance
- Applies `limited_size` constraint
- Filters results by distance threshold [src/algorithm/pyramid.cpp:306-308]()

### Search Without Paths

When `query_path == nullptr` [src/algorithm/pyramid.cpp:293-295](), search recurses through entire tree:

```
root_->Search(search_func, vl, search_result, ef_search);
```

This mode is only valid when root level is built (not in `no_build_levels_`).

**Sources:** [src/algorithm/pyramid.cpp:197-259](), [src/algorithm/pyramid.cpp:262-329](), [src/algorithm/pyramid.cpp:690-749](), [src/algorithm/pyramid.cpp:152-172]()

---

## Concurrent Operations

Pyramid supports concurrent add and search operations through multi-level locking.

### Concurrency Model

```mermaid
graph TB
    subgraph "Index-Level Mutexes"
        ResizeMutex["resize_mutex_<br/>shared_mutex<br/>Protects capacity changes"]
        CountMutex["cur_element_count_mutex_<br/>mutex<br/>Protects element count"]
        EntryMutex["entry_point_mutex_<br/>mutex<br/>Protects entry point updates"]
    end
    
    subgraph "Node-Level Mutexes"
        NodeMutex["IndexNode::mutex_<br/>shared_mutex<br/>Protects node state"]
    end
    
    subgraph "Point-Level Mutexes"
        PointsMutex["points_mutex_<br/>PointsMutex<br/>Protects per-point neighbors"]
    end
    
    subgraph "Operations"
        Add["Add()"]
        Search["Search()"]
        Resize["resize()"]
    end
    
    Add --> CountMutex
    Add --> ResizeMutex
    Add --> NodeMutex
    Add --> PointsMutex
    
    Search --> ResizeMutex
    Search --> NodeMutex
    
    Resize --> ResizeMutex
```

### Add Concurrency

The `Add()` method [src/algorithm/pyramid.cpp:375-444]() uses multi-threaded insertion:

1. **Global Lock** [src/algorithm/pyramid.cpp:383-400]():
   - Acquire `cur_element_count_mutex_`
   - Check/resize capacity
   - Update element count
   - Insert vectors into codes
   - Release lock

2. **Shared Resize Lock** [src/algorithm/pyramid.cpp:401]():
   - Acquire `resize_mutex_` in shared mode
   - Prevents resize during insertion
   - Allows concurrent adds

3. **Parallel Insertion** [src/algorithm/pyramid.cpp:430-442]():
   - Enqueue tasks to `build_pool_`
   - Each task calls `add_one_point()` for one vector
   - Wait for all futures to complete

4. **Node-Level Locks** [src/algorithm/pyramid.cpp:637]():
   - Each `add_one_point()` acquires node's `mutex_`
   - Protects node state transitions
   - Released before graph search (unless updating entry point)

### Search Concurrency

The `search_node()` method [src/algorithm/pyramid.cpp:697]() acquires shared lock:

```
std::shared_lock lock(node->mutex_);
```

This allows:
- Multiple concurrent searches on same node
- Concurrent search and add (if entry point not being updated)
- Isolation from node state changes

### Entry Point Updates

Entry point updates [src/algorithm/pyramid.cpp:656-675]() use probabilistic locking:

- With probability `1/total_count`, hold exclusive node lock during search
- Otherwise, release lock before search
- Controlled by `is_update_entry_point()` [src/algorithm/pyramid.h:185-190]()

### Thread Pool Configuration

The `build_pool_` [src/algorithm/pyramid.cpp:432-442]() is configured via `BUILD_THREAD_COUNT_KEY` parameter and used for:
- Parallel vector insertion during `Add()`
- Concurrent graph construction
- Optional (can be `nullptr` for serial execution)

**Sources:** [src/algorithm/pyramid.cpp:375-444](), [src/algorithm/pyramid.cpp:633-677](), [src/algorithm/pyramid.cpp:690-749](), [src/algorithm/pyramid.h:227-229](), [src/algorithm/pyramid.h:185-190]()

---

## Configuration Parameters

Pyramid is configured through `PyramidParameters` which contains nested parameter structures.

### Parameter Structure

```mermaid
graph TB
    subgraph "PyramidParameters"
        PP["PyramidParameters"]
        
        GraphParam["graph_param<br/>GraphInterfaceParamPtr"]
        BaseCodesParam["base_codes_param<br/>FlattenInterfaceParamPtr"]
        ODescentParam["odescent_param<br/>ODescentParameterPtr"]
        
        PP --> GraphParam
        PP --> BaseCodesParam
        PP --> ODescentParam
    end
    
    subgraph "Graph Parameters"
        MaxDegree["max_degree: int64_t<br/>Default: 64"]
        GraphType["graph_type: string<br/>nsw | odescent"]
        Alpha["alpha: float<br/>Default: 1.2"]
        
        GraphParam --> MaxDegree
        GraphParam --> GraphType
        GraphParam --> Alpha
    end
    
    subgraph "Codes Parameters"
        QuantType["quantization_type<br/>fp32 | sq8 | rabitq"]
        IOType["io_type<br/>memory_io | block_memory_io"]
        
        BaseCodesParam --> QuantType
        BaseCodesParam --> IOType
    end
    
    subgraph "Build Parameters"
        EFConst["ef_construction: uint64_t<br/>Default: 400"]
        NoBuildLevels["no_build_levels: vector&lt;int32_t&gt;<br/>Default: []"]
        IndexMinSize["index_min_size: uint32_t<br/>Default: 0"]
        
        PP --> EFConst
        PP --> NoBuildLevels
        PP --> IndexMinSize
    end
```

### Key Parameters Table

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `max_degree` | `int64_t` | 64 | Maximum graph degree per node |
| `ef_construction` | `uint64_t` | 400 | Search width during NSW construction |
| `alpha` | `float` | 1.2 | Pruning parameter for graph edges |
| `graph_type` | `string` | "nsw" | Graph construction: "nsw" or "odescent" |
| `no_build_levels` | `vector<int32_t>` | [] | Levels to skip indexing (remain NO_INDEX) |
| `index_min_size` | `uint32_t` | 0 | Minimum vectors to build GRAPH (else FLAT) |
| `use_reorder` | `bool` | false | Enable high-precision reordering |
| `base_quantization_type` | `string` | "fp32" | Quantization for base codes |
| `precise_quantization_type` | `string` | "fp32" | Quantization for reorder codes |

### External Parameter Mapping

The `CheckAndMappingExternalParam()` method [src/algorithm/pyramid.cpp:558-591]() maps user-facing parameter keys to internal structure:

| External Key | Internal Path | Example Value |
|--------------|---------------|---------------|
| `PYRAMID_GRAPH_MAX_DEGREE` | `graph.max_degree` | 32 |
| `PYRAMID_EF_CONSTRUCTION` | `ef_construction` | 400 |
| `PYRAMID_NO_BUILD_LEVELS` | `no_build_levels` | [0, 1, 2] |
| `PYRAMID_BASE_QUANTIZATION_TYPE` | `base_codes.quantization_params.type` | "sq8" |
| `PYRAMID_GRAPH_TYPE` | `graph.graph_type` | "odescent" |
| `PYRAMID_INDEX_MIN_SIZE` | `index_min_size` | 1000 |

**Sources:** [src/algorithm/pyramid_zparameters.h:34-70](), [src/algorithm/pyramid_zparameters.cpp:28-66](), [src/algorithm/pyramid.cpp:558-591]()

---

## Serialization

Pyramid supports serialization to binary format with version compatibility.

### Serialization Format

```mermaid
graph LR
    subgraph "Serialized Structure"
        LabelTable["label_table_<br/>Vector&lt;LabelType&gt;"]
        BaseCodes["base_codes_<br/>Serialized"]
        PreciseCodes["precise_codes_<br/>Serialized (if use_reorder)"]
        RootNode["root_ IndexNode<br/>Serialized Recursively"]
        Footer["Footer<br/>Metadata + max_capacity"]
    end
    
    LabelTable --> BaseCodes
    BaseCodes --> PreciseCodes
    PreciseCodes --> RootNode
    RootNode --> Footer
```

### IndexNode Serialization

Each `IndexNode` is serialized [src/algorithm/pyramid.cpp:115-137]() with:

1. **Scalar Fields**: `entry_point_`, `level_`, `status_`
2. **Index Data**:
   - If `status_ == GRAPH`: Serialize `graph_`
   - If `status_ == FLAT`: Serialize `ids_` vector
3. **Children**: Recursively serialize each child node with its key

### Footer Metadata

Since version 0.15 [src/algorithm/pyramid.cpp:345-351](), footer contains:
- `basic_info["max_capacity"]`: Maximum capacity for memory allocation

This enables proper resizing during deserialization [src/algorithm/pyramid.cpp:354-373]().

**Sources:** [src/algorithm/pyramid.cpp:336-352](), [src/algorithm/pyramid.cpp:354-373](), [src/algorithm/pyramid.cpp:115-137](), [src/algorithm/pyramid.cpp:91-113]()

---

## Supported Features

The `InitFeatures()` method [src/algorithm/pyramid.cpp:462-497]() declares Pyramid's capabilities:

### Feature Matrix

| Category | Features |
|----------|----------|
| **Build & Add** | SUPPORT_BUILD, SUPPORT_ADD_AFTER_BUILD, SUPPORT_ADD_FROM_EMPTY |
| **Search** | SUPPORT_KNN_SEARCH, SUPPORT_KNN_SEARCH_WITH_ID_FILTER, SUPPORT_RANGE_SEARCH, SUPPORT_RANGE_SEARCH_WITH_ID_FILTER |
| **Concurrency** | SUPPORT_SEARCH_CONCURRENT, SUPPORT_ADD_CONCURRENT, SUPPORT_ADD_SEARCH_CONCURRENT |
| **Serialization** | SUPPORT_SERIALIZE_FILE, SUPPORT_DESERIALIZE_FILE, SUPPORT_SERIALIZE_BINARY_SET, SUPPORT_DESERIALIZE_BINARY_SET |
| **Other** | SUPPORT_CLONE |

**Sources:** [src/algorithm/pyramid.cpp:462-497]()

---

## Use Cases and Trade-offs

### When to Use Pyramid

Pyramid is suitable for scenarios with:

1. **Hierarchical Data**: Natural path-based organization (e.g., product categories, geographic regions)
2. **Selective Search**: Query paths narrow search scope significantly
3. **Incremental Building**: Support for adding vectors after initial build
4. **Mixed Scale Nodes**: Some nodes have few vectors (FLAT), others have many (GRAPH)

### Comparison with Other Indexes

| Aspect | Pyramid | HGraph | HNSW | IVF |
|--------|---------|--------|------|-----|
| **Organization** | Tree with paths | Hierarchical graphs | Multi-layer graph | Bucket partitioning |
| **Path Routing** | ✓ Required | ✗ | ✗ | ✗ |
| **Incremental Add** | ✓ NSW mode | ✓ | ✓ | ✗ Build required |
| **Quantization** | ✓ Optional | ✓ Multiple | ✗ | ✓ Multiple |
| **Dynamic Levels** | ✓ Configurable | ✓ | ✓ | ✗ |

### Performance Characteristics

- **Build Time**: ODescent mode requires batch build; NSW mode allows incremental
- **Memory**: FLAT nodes use less memory than GRAPH nodes
- **Search Speed**: Path filtering can significantly reduce search space
- **Recall**: Depends on `ef_search`, `max_degree`, and path specificity

**Sources:** [examples/cpp/107_index_pyramid.cpp:1-165](), [tests/test_pyramid.cpp:104-336]()

---

# Page: SINDI

# SINDI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/vsag/filter.h](include/vsag/filter.h)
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
- [tests/test_sindi.cpp](tests/test_sindi.cpp)

</details>



This document covers the SINDI (Sparse Index) algorithm, a specialized indexing system for sparse vector search in VSAG. SINDI is designed for approximate nearest neighbor search on sparse vectors using the inner product metric, with support for query and document pruning optimizations.

For information about other sparse vector handling, see [Filtering and Bitsets](#3.5). For general indexing concepts, see [Core Concepts](#1.2).

## Overview

SINDI (Sparse Index) implements a window-based inverted index for sparse vector approximate nearest neighbor search using inner product distance. The index partitions vectors into fixed-size windows, where each window maintains term-based inverted lists through a `SparseTermDataCell` structure. Each term ID maps to a posting list containing document IDs and values, enabling efficient accumulation of inner products during search.

The algorithm supports two-stage search: an initial approximate stage using pruned term lists, optionally followed by high-precision reranking using exact sparse inner product computation via `SparseIndex`.

**Key Features:**
- Term-based inverted lists with window partitioning
- Document and query term pruning (configurable retention ratios)
- Optional exact reranking via `rerank_flat_index_`
- Two heap insertion strategies: term-list iteration vs distance-array scanning
- Support for KNN and range search with filtering
- Concurrent search with shared read locks

Sources: [src/algorithm/sindi/sindi.h:25-152](), [src/algorithm/sindi/sindi.cpp:33-47](), [src/datacell/sparse_term_datacell.h:28-139]()

## Architecture

### SINDI Class Hierarchy

```mermaid
graph TD
    InnerIndexInterface["InnerIndexInterface<br/>Base Interface"]
    SINDI_Class["SINDI<br/>Main Implementation"]
    SINDIParameter["SINDIParameter<br/>Build Configuration"]
    SINDISearchParameter["SINDISearchParameter<br/>Search Configuration"]
    
    SparseTermComputer["SparseTermComputer<br/>Query Processing"]
    SparseTermDataCell["SparseTermDataCell<br/>Window Storage"]
    SparseIndex["SparseIndex<br/>Reranking Index"]
    
    InnerIndexInterface --> SINDI_Class
    SINDIParameter --> SINDI_Class
    SINDI_Class --> SparseTermComputer
    SINDI_Class --> SparseTermDataCell
    SINDI_Class --> SparseIndex
    SINDISearchParameter --> SparseTermComputer
```

**SINDI Core Architecture**

Sources: [src/algorithm/sindi/sindi.h:24-30](), [src/algorithm/sindi/sindi_parameter.h:31-75]()

### Window-Based Data Organization

SINDI partitions vectors into fixed-size windows, each managed by a `SparseTermDataCell`. The window index is computed as `cur_window = cur_element_count_ / window_size_`, with vectors within a window assigned local inner IDs (`inner_id = cur_element_count_ - window_start_id`).

```mermaid
graph TB
    subgraph "SINDI::window_term_list_"
        Win0["window_term_list_[0]<br/>SparseTermDataCell"]
        Win1["window_term_list_[1]<br/>SparseTermDataCell"]
        WinN["window_term_list_[N]<br/>SparseTermDataCell"]
    end
    
    subgraph "Window 0: Docs 0 to window_size-1"
        W0_term_ids["term_ids_: Vector&lt;unique_ptr&lt;Vector&lt;uint32_t&gt;&gt;&gt;"]
        W0_term_datas["term_datas_: Vector&lt;unique_ptr&lt;Vector&lt;float&gt;&gt;&gt;"]
        W0_term_sizes["term_sizes_: Vector&lt;uint32_t&gt;"]
        
        W0_example["Example:<br/>term_ids_[5] = [0, 3, 7]<br/>term_datas_[5] = [0.8, 0.6, 0.9]<br/>term_sizes_[5] = 3"]
    end
    
    subgraph "Optional Reranking"
        Rerank["rerank_flat_index_<br/>shared_ptr&lt;SparseIndex&gt;<br/>Enabled if use_reorder=true"]
    end
    
    Win0 --> W0_term_ids
    Win0 --> W0_term_datas
    Win0 --> W0_term_sizes
    W0_term_ids --> W0_example
    W0_term_datas --> W0_example
```

**SINDI Window and Term List Structure**

Each `SparseTermDataCell` maintains inverted lists where index `i` corresponds to term ID `i`. The posting list at `term_ids_[i]` contains local document IDs that have term `i`, with corresponding values in `term_datas_[i]`.

Sources: [src/algorithm/sindi/sindi.h:139](), [src/algorithm/sindi/sindi.cpp:71-84](), [src/datacell/sparse_term_datacell.h:131-136]()

## Parameters

### Build Parameters (SINDIParameter)

| Parameter | Type | Description | Default | Validation |
|-----------|------|-------------|---------|------------|
| `term_id_limit` | `uint32_t` | Maximum term ID allowed | `DEFAULT_TERM_ID_LIMIT` (1000000) | (0, 10000000] |
| `window_size` | `uint32_t` | Vectors per window | `DEFAULT_WINDOW_SIZE` (100000) | [10000, 1000000] |
| `doc_prune_ratio` | `float` | Document pruning ratio (1-ratio retained) | `DEFAULT_DOC_PRUNE_RATIO` (0.0) | [0.0, 0.9] |
| `use_reorder` | `bool` | Enable exact reranking via `SparseIndex` | `DEFAULT_USE_REORDER` (false) | - |
| `deserialize_without_footer` | `bool` | Skip footer validation on deserialize | `false` | - |
| `deserialize_without_buffer` | `bool` | Skip buffering during deserialize | `false` | - |

### Search Parameters (SINDISearchParameter)

| Parameter | Type | Description | Default | Validation |
|-----------|------|-------------|---------|------------|
| `n_candidate` | `uint32_t` | Candidates before reranking | `DEFAULT_N_CANDIDATE` (0) | ≤ `SPARSE_AMPLIFICATION_FACTOR * k` (500k) |
| `query_prune_ratio` | `float` | Query term pruning ratio | `DEFAULT_QUERY_PRUNE_RATIO` (0.0) | [0.0, 0.9] |
| `term_prune_ratio` | `float` | Posting list pruning ratio | `DEFAULT_TERM_PRUNE_RATIO` (0.0) | [0.0, 0.9] |
| `use_term_lists_heap_insert` | `bool` | Use term-list iteration (vs dist-array scan) | `true` | - |

**Pruning Ratios:** A ratio of `0.2` means 20% of terms/documents are pruned, retaining 80%. Computed as `retain_ratio = 1.0 - prune_ratio`.

Sources: [src/algorithm/sindi/sindi_parameter.h:26-73](), [src/algorithm/sindi/sindi_parameter.cpp:23-128](), [src/common.h:61-68]()

## Core Components

### SparseTermDataCell Structure

`SparseTermDataCell` implements the term-based inverted index within each window. It stores three parallel data structures for each term:

```mermaid
graph TB
    SparseTermDataCell["SparseTermDataCell"]
    
    subgraph "Term Storage Arrays"
        TermIDs["term_ids_<br/>Vector&lt;unique_ptr&lt;Vector&lt;uint32_t&gt;&gt;&gt;<br/>Posting lists: doc IDs per term"]
        TermDatas["term_datas_<br/>Vector&lt;unique_ptr&lt;Vector&lt;float&gt;&gt;&gt;<br/>Values per term"]
        TermSizes["term_sizes_<br/>Vector&lt;uint32_t&gt;<br/>Length of each posting list"]
        TermCapacity["term_capacity_<br/>uint32_t<br/>Max term ID allocated"]
    end
    
    subgraph "Key Methods"
        InsertVector["InsertVector(sparse_base, base_id)<br/>Add document with doc pruning"]
        Query["Query(global_dists, computer)<br/>Accumulate distances for all docs"]
        InsertHeapByTermLists["InsertHeapByTermLists&lt;mode,type&gt;()<br/>Iterate posting lists to fill heap"]
        InsertHeapByDists["InsertHeapByDists&lt;mode,type&gt;()<br/>Scan distance array to fill heap"]
    end
    
    SparseTermDataCell --> TermIDs
    SparseTermDataCell --> TermDatas
    SparseTermDataCell --> TermSizes
    SparseTermDataCell --> TermCapacity
    
    SparseTermDataCell --> InsertVector
    SparseTermDataCell --> Query
    SparseTermDataCell --> InsertHeapByTermLists
    SparseTermDataCell --> InsertHeapByDists
```

**SparseTermDataCell Structure and Methods**

For example, if term ID 5 appears in documents [0, 3, 7] with values [0.8, 0.6, 0.9]:
- `term_ids_[5]` = `{0, 3, 7}`
- `term_datas_[5]` = `{0.8, 0.6, 0.9}`
- `term_sizes_[5]` = `3`

The `DocPrune()` method sorts document terms by value and retains only the top `doc_retain_ratio` portion based on cumulative mass.

Sources: [src/datacell/sparse_term_datacell.h:29-139](), [src/datacell/sparse_term_datacell.cpp:222-258](), [src/datacell/sparse_term_datacell.cpp:201-220]()

### SparseTermComputer

`SparseTermComputer` processes query vectors for search operations:

```mermaid
graph LR
    Input["SparseVector raw_query_"]
    Sort["sort_sparse_vector()<br/>Sort by term ID"]
    Prune["Apply query_prune_ratio<br/>Set pruned_len_"]
    Negate["Negate values<br/>For inner product"]
    
    TermIter["term_iterator_<br/>Current term position"]
    
    ScanAccum["ScanForAccumulate()<br/>Accumulate to global_dists"]
    ScanDist["ScanForCalculateDist()<br/>Compute single distance"]
    
    Input --> Sort
    Sort --> Prune
    Prune --> Negate
    Negate --> TermIter
    
    TermIter --> ScanAccum
    TermIter --> ScanDist
```

**SparseTermComputer Query Processing**

The computer maintains `sorted_query_` (pruned and negated) and provides iteration via `HasNextTerm()`, `NextTermIter()`, `GetTerm()`. The `term_retain_ratio_` is applied to posting lists during accumulation.

Sources: [src/quantization/sparse_quantization/sparse_term_computer.h:28-140](), [src/quantization/sparse_quantization/sparse_term_computer.cpp:23-103]()

### Search Process Flow

SINDI implements template-based search supporting both KNN and range modes, with optional filtering:

```mermaid
graph TD
    Start["SINDI::KnnSearch() or RangeSearch()"]
    
    CreateComp["Create SparseTermComputer<br/>with query and search params"]
    
    InitHeap["MaxHeap heap<br/>Vector&lt;float&gt; dists(window_size)"]
    
    LoopWindows["For cur in [min_window_id, max_window_id]"]
    
    Query["term_list->Query(dists.data(), computer)<br/>Accumulate inner products"]
    
    HeapChoice{"use_term_lists_<br/>heap_insert?"}
    
    InsertByTerms["term_list->InsertHeapByTermLists&lt;mode,type&gt;<br/>Iterate posting lists"]
    InsertByDists["term_list->InsertHeapByDists&lt;mode,type&gt;<br/>Scan distance array"]
    
    RerankCheck{"use_reorder?"}
    
    LowPrecision["Extract top-k from heap<br/>Convert to Dataset"]
    
    HighPrecision["For each candidate:<br/>rerank_flat_index_->CalDistanceByIdUnsafe<br/>Insert into high_precise_heap"]
    
    Result["Return DatasetPtr"]
    
    Start --> CreateComp
    CreateComp --> InitHeap
    InitHeap --> LoopWindows
    LoopWindows --> Query
    Query --> HeapChoice
    
    HeapChoice -->|true| InsertByTerms
    HeapChoice -->|false| InsertByDists
    
    InsertByTerms --> LoopWindows
    InsertByDists --> LoopWindows
    
    LoopWindows --> RerankCheck
    
    RerankCheck -->|false| LowPrecision
    RerankCheck -->|true| HighPrecision
    
    LowPrecision --> Result
    HighPrecision --> Result
```

**SINDI Search Implementation Flow**

The template parameter `mode` is `KNN_SEARCH` or `RANGE_SEARCH`, and `type` is `PURE` or `WITH_FILTER`. The method `search_impl<mode>()` handles both paths.

Sources: [src/algorithm/sindi/sindi.cpp:123-169](), [src/algorithm/sindi/sindi.cpp:171-281]()

## Implementation Details

### Heap Insertion Strategies

SINDI provides two strategies for inserting candidates into the result heap:

**1. InsertHeapByTermLists (default):**
- Iterates through posting lists for each query term
- Accesses only documents that share terms with query
- More efficient for high-dimensional sparse vectors
- Implementation: [src/datacell/sparse_term_datacell.cpp:113-163]()

**2. InsertHeapByDists:**
- Scans entire distance array after accumulation
- Checks all documents in window sequentially
- More efficient for low-dimensional or dense sparse vectors
- Implementation: [src/datacell/sparse_term_datacell.cpp:165-198]()

Both strategies support filtering and range/KNN modes via template parameters:
```cpp
template <InnerSearchMode mode, InnerSearchType type>
void InsertHeapByTermLists(float* dists, const SparseTermComputerPtr& computer, 
                           MaxHeap& heap, const InnerSearchParam& param, 
                           uint32_t offset_id) const;
```

### Distance Computation and Conversion

SINDI computes inner product distances with sign negation:

1. **Accumulation Phase:** `SparseTermDataCell::Query()` computes `global_dists[doc_id] = Σ(-query_val[term] * doc_val[term])`
2. **Result Conversion:** Output distances are `1 - inner_product`, so `dist = 1 + global_dists[doc_id]` [src/algorithm/sindi/sindi.cpp:275]()

For reranking, `SparseIndex::CalDistanceByIdUnsafe()` computes exact inner product on sorted vectors.

Sources: [src/algorithm/sindi/sindi.cpp:275](), [src/datacell/sparse_term_datacell.cpp:23-46](), [src/datacell/sparse_term_datacell.cpp:279-306]()

### Window Management and ID Mapping

Window assignment and inner ID calculation:
```cpp
auto cur_window = cur_element_count_ / window_size_;
auto window_start_id = cur_window * window_size_;
uint32_t inner_id = cur_element_count_ - window_start_id;
```

The `get_min_max_window_id()` method optimizes search by determining window bounds from filter valid IDs, avoiding unnecessary window scans.

Sources: [src/algorithm/sindi/sindi.cpp:71-81](), [src/algorithm/sindi/sindi.cpp:574-604]()

### Concurrency Model

SINDI uses a `std::shared_mutex global_mutex_` for reader-writer locking:

| Operation | Thread Safety | Lock Type | Code Reference |
|-----------|--------------|-----------|----------------|
| `Build()` | Exclusive | `std::scoped_lock<std::shared_mutex>` | [src/algorithm/sindi/sindi.cpp:51]() |
| `Add()` | Exclusive | `std::scoped_lock<std::shared_mutex>` | [src/algorithm/sindi/sindi.cpp:51]() |
| `KnnSearch()` | Concurrent | `std::shared_lock<std::shared_mutex>` | [src/algorithm/sindi/sindi.cpp:137]() |
| `RangeSearch()` | Concurrent | `std::shared_lock<std::shared_mutex>` | [src/algorithm/sindi/sindi.cpp:289]() |
| `UpdateId()` | Exclusive | `std::scoped_lock<std::shared_mutex>` | [src/algorithm/sindi/sindi.cpp:400]() |
| `Serialize()` | Concurrent | `std::shared_lock<std::shared_mutex>` | [src/algorithm/sindi/sindi.cpp:321]() |
| `Deserialize()` | Exclusive | `std::scoped_lock<std::shared_mutex>` | [src/algorithm/sindi/sindi.cpp:347]() |

Multiple concurrent searches are supported. If `use_reorder=true`, the `rerank_flat_index_` must also be thread-safe.

Sources: [src/algorithm/sindi/sindi.h:133](), [src/algorithm/sindi/sindi.cpp:51](), [src/algorithm/sindi/sindi.cpp:137](), [src/algorithm/sindi/sindi.cpp:289]()

## Usage Examples

### Basic Index Creation

```json
{
    "dtype": "sparse",
    "dim": 128,
    "metric_type": "ip",
    "index_param": {
        "use_reorder": true,
        "doc_prune_ratio": 0.0,
        "window_size": 100000
    }
}
```

### Search Configuration

```json
{
    "sindi": {
        "query_prune_ratio": 0.0,
        "term_prune_ratio": 0.0,
        "n_candidate": 20
    }
}
```

Sources: [examples/cpp/109_index_sindi.cpp:120-131](), [examples/cpp/109_index_sindi.cpp:190-197]()

## Performance Characteristics

### Memory Estimation

The `EstimateMemory()` method computes:
```cpp
uint64_t mem = 0;
// Label table (LabelTable)
mem += 2 * sizeof(int64_t) * num_elements;

// Term data (term_ids + term_datas)
mem += ESTIMATE_DOC_TERM * num_elements * sizeof(float) * 2;

// Rerank index (SparseIndex, if enabled)
if (use_reorder) {
    mem *= 2;
}

// Term list overhead
mem += sizeof(std::vector<float>) * 2 * term_id_limit;
```

Where `ESTIMATE_DOC_TERM = 100` is an estimated average number of terms per document.

Sources: [src/algorithm/sindi/sindi.cpp:425-442](), [src/common.h:61]()

### Computational Complexity

**Build:**
- Time: O(N × T_avg × log(T_avg)) for sorting and inserting N documents with avg T_avg terms
- Space: O(term_id_limit × avg_posting_list_size)

**Search:**
- Time: O(W × T_query × P_avg) where W=windows, T_query=query terms, P_avg=avg posting list length
- Reranking adds: O(n_candidate × T_avg) for exact inner product computation
- Space: O(window_size) for temporary distance array

Sources: [src/algorithm/sindi/sindi.cpp:186-214](), [src/datacell/sparse_term_datacell.cpp:113-163]()

## Supported Features

SINDI implements the following `IndexFeature` capabilities:

**Build Operations:**
- `SUPPORT_BUILD`
- `SUPPORT_BUILD_WITH_MULTI_THREAD`
- `SUPPORT_ADD_AFTER_BUILD`

**Search Operations:**
- `SUPPORT_KNN_SEARCH`
- `SUPPORT_KNN_SEARCH_WITH_ID_FILTER`
- `SUPPORT_RANGE_SEARCH`
- `SUPPORT_RANGE_SEARCH_WITH_ID_FILTER`

**Persistence:**
- `SUPPORT_SERIALIZE_BINARY_SET`
- `SUPPORT_SERIALIZE_FILE`
- `SUPPORT_DESERIALIZE_BINARY_SET`
- `SUPPORT_DESERIALIZE_FILE`

**Utility:**
- `SUPPORT_CAL_DISTANCE_BY_ID`
- `SUPPORT_ESTIMATE_MEMORY`
- `SUPPORT_UPDATE_ID_CONCURRENT`

Sources: [src/algorithm/sindi/sindi.cpp:451-488]()

---

# Page: BruteForce

# BruteForce

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/algorithm/brute_force.cpp](src/algorithm/brute_force.cpp)
- [src/algorithm/brute_force.h](src/algorithm/brute_force.h)
- [src/algorithm/ivf.cpp](src/algorithm/ivf.cpp)
- [src/algorithm/ivf.h](src/algorithm/ivf.h)
- [tests/test_brute_force.cpp](tests/test_brute_force.cpp)
- [tests/test_ivf.cpp](tests/test_ivf.cpp)

</details>



The BruteForce index is an exact search implementation that provides 100% recall by performing exhaustive linear scans over all vectors. It serves as a baseline reference for validating approximate search algorithms and is suitable for small-to-medium datasets where exact results are required.

For approximate search with graph-based methods, see [HGraph](#2.1) and [HNSW](#2.2). For partitioning-based approximate search, see [IVF](#2.3).

---

## Overview and Purpose

The BruteForce index implements exhaustive nearest neighbor search by computing distances to every vector in the dataset. While computationally expensive for large datasets, it guarantees exact results and supports various quantization schemes to reduce memory footprint.

**Key characteristics:**
- **Exact search**: Computes distances to all vectors, ensuring 100% recall
- **Quantization support**: FP32, FP16, BF16, SQ8, SQ8_UNIFORM, PQ, and other quantizers
- **Concurrent operations**: Thread-safe search, add, and delete operations
- **Simple architecture**: Linear storage with no graph or tree structures

Sources: [src/algorithm/brute_force.h:31-144](), [src/algorithm/brute_force.cpp:38-47]()

---

## Architecture

The BruteForce index follows a simple architecture with contiguous vector storage and ID mapping:

```mermaid
graph TB
    subgraph "BruteForce Class"
        BF["BruteForce<br/>(InnerIndexInterface)"]
    end
    
    subgraph "Core Components"
        Flatten["FlattenInterface<br/>inner_codes_<br/>Vector Storage"]
        LabelTable["LabelTable<br/>ID Mapping"]
        AttrFilter["AttributeInvertedInterface<br/>attr_filter_index_<br/>Optional Attribute Filter"]
    end
    
    subgraph "Concurrency Control"
        GlobalMutex["global_mutex_<br/>shared_mutex<br/>Read/Write Lock"]
        AddMutex["add_mutex_<br/>shared_mutex<br/>Add Operation Lock"]
        LabelMutex["label_lookup_mutex_<br/>ID Table Lock"]
    end
    
    subgraph "Memory Management"
        MaxCap["max_capacity_<br/>atomic<InnerIdType><br/>Current Capacity"]
        TotalCount["total_count_<br/>uint64_t<br/>Element Count"]
        ResizeBit["resize_increase_count_bit_<br/>Power-of-2 Resize"]
    end
    
    BF --> Flatten
    BF --> LabelTable
    BF --> AttrFilter
    BF --> GlobalMutex
    BF --> AddMutex
    BF --> LabelMutex
    BF --> MaxCap
    BF --> TotalCount
    BF --> ResizeBit
    
    Flatten -.uses.-> Quantizer["Quantizer<br/>FP32/SQ8/BF16/FP16/PQ"]
    Flatten -.uses.-> Computer["Computer<br/>Distance Computation"]
```

**Component responsibilities:**

| Component | Type | Purpose |
|-----------|------|---------|
| `inner_codes_` | `FlattenInterfacePtr` | Stores encoded vectors with quantization |
| `label_table_` | `LabelTablePtr` | Maps external IDs to internal indices |
| `attr_filter_index_` | `AttributeInvertedInterfacePtr` | Optional attribute filtering support |
| `global_mutex_` | `std::shared_mutex` | Protects resize operations |
| `add_mutex_` | `std::shared_mutex` | Serializes add operations |
| `total_count_` | `uint64_t` | Current number of elements |
| `max_capacity_` | `std::atomic<InnerIdType>` | Current allocated capacity |

Sources: [src/algorithm/brute_force.h:131-143](), [src/algorithm/brute_force.cpp:38-47]()

---

## Data Storage and Memory Management

### FlattenInterface Integration

The BruteForce index delegates vector storage to `FlattenInterface`, which handles quantization and encoding:

```mermaid
graph LR
    subgraph "Vector Storage Pipeline"
        RawVec["Raw Vector<br/>float* data<br/>dim elements"]
        Quantizer["Quantizer<br/>Encode/Decode"]
        FlattenIF["FlattenInterface<br/>inner_codes_<br/>InsertVector/GetCodesById"]
        Storage["Contiguous Storage<br/>code_size bytes per vector"]
    end
    
    RawVec --> Quantizer
    Quantizer --> FlattenIF
    FlattenIF --> Storage
    
    Search["Search Operation"] --> Computer["Computer<br/>FactoryComputer"]
    Computer --> FlattenIF
    FlattenIF --> Distance["Distance Computation<br/>Query method"]
```

The `FlattenInterface` provides:
- **Encoding**: Converts float vectors to quantized codes
- **Decoding**: Reconstructs float vectors from codes  
- **Distance computation**: Efficient distance calculation via `Computer` objects
- **Memory layout**: Contiguous storage for cache efficiency

Sources: [src/algorithm/brute_force.cpp:38-47](), [src/algorithm/brute_force.cpp:608-610]()

### Power-of-2 Resizing Strategy

Memory allocation uses a power-of-2 growth strategy to minimize reallocations:

```mermaid
graph TB
    AddOp["Add Operation<br/>New Vector"]
    CheckSize["Check:<br/>total_count_ + 1 > max_capacity_?"]
    CalcNewSize["Calculate new_size_power_2<br/>next_multiple_of_power_of_two"]
    AcquireLock["Acquire global_mutex_<br/>Exclusive Lock"]
    Resize["inner_codes_->Resize<br/>new_size_power_2"]
    UpdateCap["max_capacity_.store<br/>new_size_power_2"]
    InsertVec["inner_codes_->InsertVector<br/>data, inner_id"]
    
    AddOp --> CheckSize
    CheckSize -->|Yes| CalcNewSize
    CheckSize -->|No| InsertVec
    CalcNewSize --> AcquireLock
    AcquireLock --> Resize
    Resize --> UpdateCap
    UpdateCap --> InsertVec
```

The resize calculation uses `resize_increase_count_bit_` (typically 10, representing 2^10 = 1024 elements) to determine growth increments:

**Resize logic:**
1. Compute `new_size_power_2 = next_multiple_of_power_of_two(new_size, resize_increase_count_bit_)`
2. Check if current `max_capacity_` is sufficient (double-checked locking pattern)
3. Acquire `global_mutex_` and call `inner_codes_->Resize(new_size_power_2)`
4. Update `max_capacity_` atomically

Sources: [src/algorithm/brute_force.cpp:42-44](), [src/algorithm/brute_force.cpp:592-605]()

---

## Operations

### Build and Train

The `Build()` method combines training and data insertion:

```mermaid
sequenceDiagram
    participant Client
    participant BruteForce
    participant FlattenIF as FlattenInterface
    participant LabelTbl as LabelTable
    
    Client->>BruteForce: Build(dataset)
    BruteForce->>BruteForce: Train(dataset)
    BruteForce->>FlattenIF: Train(vectors, count)
    Note over FlattenIF: Learn quantization<br/>parameters
    FlattenIF-->>BruteForce: Training complete
    BruteForce->>BruteForce: Add(dataset)
    loop For each vector
        BruteForce->>BruteForce: add_func(vector, label)
        BruteForce->>LabelTbl: Insert(inner_id, label)
        BruteForce->>FlattenIF: InsertVector(data, inner_id)
    end
    BruteForce-->>Client: failed_ids
```

**Key steps:**
1. **Train phase**: Quantizer learns encoding parameters (e.g., centroids for PQ, min/max for SQ8)
2. **Add phase**: Vectors are encoded and inserted sequentially
3. **ID mapping**: External labels are mapped to internal sequential IDs

Sources: [src/algorithm/brute_force.cpp:56-59](), [src/algorithm/brute_force.cpp:62-64](), [src/algorithm/brute_force.cpp:67-147]()

### Add Operation with Concurrency

The `Add()` method supports concurrent insertion with optional thread pool:

```mermaid
graph TB
    Start["Add(dataset)"]
    CheckTrain["Lock add_mutex_<br/>Check if trained"]
    Train["Train if needed"]
    CheckDup["Lock label_lookup_mutex_<br/>Check for duplicate IDs"]
    SkipDup["Skip duplicate<br/>Add to failed_ids"]
    EnqueueTask["Enqueue add_func<br/>to build_pool_"]
    ExecSerial["Execute add_func<br/>serially"]
    AddFunc["add_func:<br/>Lock mutexes<br/>Allocate inner_id<br/>Resize if needed<br/>Insert vector"]
    Wait["Wait for futures"]
    Return["Return failed_ids"]
    
    Start --> CheckTrain
    CheckTrain --> Train
    Train --> CheckDup
    CheckDup -->|Duplicate| SkipDup
    CheckDup -->|New| EnqueueTask
    CheckDup -->|New & No Pool| ExecSerial
    EnqueueTask --> AddFunc
    ExecSerial --> AddFunc
    AddFunc --> Wait
    SkipDup --> CheckDup
    Wait --> Return
```

**Concurrency model:**
- **Duplicate check**: Serialized under `label_lookup_mutex_` to prevent races
- **ID allocation**: Serialized under both `label_lookup_mutex_` and `add_mutex_`
- **Vector insertion**: Parallel execution via thread pool, but resize is synchronized
- **Attribute insertion**: Protected by `global_mutex_` (shared lock)

Sources: [src/algorithm/brute_force.cpp:67-147]()

### KNN Search

KNN search performs exhaustive distance computation with optional filtering:

```mermaid
graph TB
    Start["KnnSearch(query, k)"]
    AcquireLock["Acquire global_mutex_<br/>Shared Lock"]
    CreateComp["Computer = inner_codes_-><br/>FactoryComputer(query)"]
    CreateHeap["Create DistHeap<br/>size = k"]
    
    subgraph "Parallel Search"
        DivideWork["Divide work into chunks<br/>parallel_search_thread_count"]
        SearchFunc["search_func(start, end)"]
        
        subgraph "Per-Thread Loop"
            IterVec["For i in [start, end)"]
            CheckAttr["Attribute Filter?<br/>CheckValid(i)"]
            CheckID["ID Filter?<br/>CheckValid(label)"]
            QueryDist["inner_codes_->Query<br/>&dist, computer, &i, 1"]
            PushHeap["heap->Push(dist, i)"]
            
            IterVec --> CheckAttr
            CheckAttr --> CheckID
            CheckID --> QueryDist
            QueryDist --> PushHeap
            PushHeap --> IterVec
        end
        
        DivideWork --> SearchFunc
        SearchFunc --> IterVec
    end
    
    MergeHeaps["Merge per-thread heaps"]
    ConvertResult["Convert InnerIDs<br/>to external labels"]
    Return["Return Dataset<br/>distances + IDs"]
    
    Start --> AcquireLock
    AcquireLock --> CreateComp
    CreateComp --> CreateHeap
    CreateHeap --> DivideWork
    MergeHeaps --> ConvertResult
    ConvertResult --> Return
```

**Search parameters:**
- `parallelism`: Number of parallel search threads (default: 1)

**Filtering:**
- **ID filter**: User-provided filter checked via `filter->CheckValid(label)`
- **Attribute filter**: Expression-based filtering via `Executor` and `AttributeInvertedInterface`

Sources: [src/algorithm/brute_force.cpp:180-275]()

### Remove Operation

The `Remove()` method deletes a vector by swapping with the last element:

```mermaid
sequenceDiagram
    participant Client
    participant BruteForce
    participant LabelTable
    participant FlattenIF as FlattenInterface
    
    Client->>BruteForce: Remove(label)
    BruteForce->>BruteForce: Lock add_mutex_ +<br/>label_lookup_mutex_
    BruteForce->>LabelTable: GetIdByLabel(label)
    LabelTable-->>BruteForce: inner_id
    BruteForce->>LabelTable: GetLabelById(last_inner_id)
    LabelTable-->>BruteForce: last_label
    BruteForce->>BruteForce: GetVectorByInnerId(last_inner_id)
    BruteForce->>FlattenIF: InsertVector(last_vector, inner_id)
    Note over BruteForce,FlattenIF: Overwrite removed slot<br/>with last element
    BruteForce->>LabelTable: Remove(label)
    BruteForce->>LabelTable: Remove(last_label)
    BruteForce->>LabelTable: Insert(inner_id, last_label)
    Note over BruteForce: Update last element's<br/>mapping to new position
    BruteForce->>BruteForce: total_count_--
    BruteForce-->>Client: true
```

**Removal strategy:**
1. Find `inner_id` for the label to remove
2. Copy the last vector to position `inner_id` (overwrite)
3. Update label table to reflect the swap
4. Decrement `total_count_`

**Limitation:** Remove is not supported when `use_attribute_filter_ = true` because attribute indices are not updated during removal.

Sources: [src/algorithm/brute_force.cpp:149-177]()

---

## Quantization Support

The BruteForce index supports multiple quantization schemes via `FlattenInterface`:

| Quantization | Code Size | Recall Loss | Use Case |
|--------------|-----------|-------------|----------|
| **FP32** | 4 × dim bytes | 0% | Exact distances, baseline |
| **BF16** | 2 × dim bytes | ~1% | Memory reduction with high precision |
| **FP16** | 2 × dim bytes | ~1-2% | Memory reduction with high precision |
| **SQ8** | 1 × dim bytes | ~5-10% | 75% memory reduction, good recall |
| **SQ8_UNIFORM** | 1 × dim bytes | ~5-10% | Uniform quantization, simpler |
| **PQ** | (dim/sub_dim) bytes | ~10-20% | High compression, configurable |

**Quantization configuration:**
```json
{
    "base_quantization_type": "sq8",
    "base_pq_dim": 8  // Only for PQ
}
```

**Training requirement:**
- FP32, BF16, FP16: No training needed
- SQ8, SQ8_UNIFORM, PQ: Requires training to learn encoding parameters

Sources: [src/algorithm/brute_force.cpp:392-406](), [tests/test_brute_force.cpp:68-74]()

---

## Concurrency Model

### Multi-Level Locking Strategy

The BruteForce index uses a three-level locking scheme:

```mermaid
graph TB
    subgraph "Lock Hierarchy"
        L1["Level 1: global_mutex_<br/>shared_mutex<br/>Protects: Resize operations"]
        L2["Level 2: add_mutex_<br/>shared_mutex<br/>Protects: Add/Remove operations"]
        L3["Level 3: label_lookup_mutex_<br/>mutex<br/>Protects: LabelTable access"]
    end
    
    subgraph "Operations"
        Search["Search<br/>Shared lock on global_mutex_"]
        Add["Add<br/>Exclusive lock on add_mutex_<br/>+ label_lookup_mutex_"]
        Remove["Remove<br/>Exclusive lock on add_mutex_<br/>+ label_lookup_mutex_"]
        Resize["Resize<br/>Exclusive lock on global_mutex_"]
    end
    
    Search -.reads.-> L1
    Add -.modifies.-> L2
    Add -.modifies.-> L3
    Remove -.modifies.-> L2
    Remove -.modifies.-> L3
    Resize -.modifies.-> L1
```

**Lock acquisition patterns:**

| Operation | Locks Acquired | Lock Mode | Purpose |
|-----------|---------------|-----------|---------|
| **Search** | `global_mutex_` | Shared | Prevents resize during search |
| **Add** | `label_lookup_mutex_` + `add_mutex_` | Exclusive | Serializes ID allocation and insertion |
| **Remove** | `label_lookup_mutex_` + `add_mutex_` | Exclusive | Serializes removal and swap |
| **Resize** | `global_mutex_` | Exclusive | Prevents concurrent access during resize |

**Parallel search:**
- Multiple search threads can execute concurrently (shared lock on `global_mutex_`)
- Each thread maintains a local heap
- Results are merged after parallel execution

Sources: [src/algorithm/brute_force.cpp:86-103](), [src/algorithm/brute_force.cpp:196-260](), [src/algorithm/brute_force.cpp:422-426]()

---

## Serialization Format

### Binary Format Structure

The BruteForce index uses a footer-based serialization format introduced in v0.15:

```mermaid
graph TB
    subgraph "Serialization Layout"
        AttrCell["AttributeInvertedInterface<br/>Serialized Data<br/>(if use_attribute_filter)"]
        InnerCodes["FlattenInterface<br/>Serialized Data<br/>(inner_codes_)"]
        LabelTbl["LabelTable<br/>Serialized Data<br/>(label_table_)"]
        Footer["Footer<br/>Metadata + Offsets"]
    end
    
    Start["File Start"] --> AttrCell
    AttrCell --> InnerCodes
    InnerCodes --> LabelTbl
    LabelTbl --> Footer
    Footer --> End["File End"]
```

**Footer metadata structure:**
```json
{
    "basic_info": {
        "dim": 128,
        "total_count": 1000,
        "index_param": "{...serialized parameters...}"
    }
}
```

**Version compatibility:**
- **v0.13 format**: Legacy format without footer (still supported for deserialization)
- **v0.15+ format**: Footer-based format with metadata

Sources: [src/algorithm/brute_force.cpp:320-344](), [src/algorithm/brute_force.cpp:346-389]()

### Serialization Methods

```mermaid
graph LR
    subgraph "Serialization"
        SerFile["Serialize(file_path)"]
        SerBinary["Serialize(BinarySet)"]
        SerFunc["Serialize(WriteFunc)"]
    end
    
    subgraph "Deserialization"
        DeserFile["Deserialize(file_path)"]
        DeserBinary["Deserialize(BinarySet)"]
        DeserReader["Deserialize(ReaderSet)"]
    end
    
    SerFile --> StreamWriter["StreamWriter<br/>IOStreamWriter"]
    SerBinary --> StreamWriter
    SerFunc --> StreamWriter
    
    DeserFile --> StreamReader["StreamReader<br/>IOStreamReader"]
    DeserBinary --> StreamReader
    DeserReader --> StreamReader
    
    StreamWriter --> Format["Binary Format"]
    StreamReader --> Format
```

All serialization methods ultimately use `StreamWriter` and `StreamReader` abstractions, providing flexibility in storage backends.

Sources: [src/algorithm/brute_force.cpp:320-344](), [src/algorithm/brute_force.cpp:346-389]()

---

## Parameter Configuration

### Build Parameters

The BruteForce index accepts the following parameters during construction:

```json
{
    "dtype": "float32",
    "metric_type": "l2",
    "dim": 128,
    "index_param": {
        "base_quantization_type": "sq8",
        "base_pq_dim": 8,
        "base_io_type": "memory_io",
        "base_file_path": "",
        "thread_count": 4,
        "store_raw_vector": false,
        "use_attribute_filter": false
    }
}
```

**Parameter mapping:**

| External Parameter | Internal Path | Description |
|-------------------|---------------|-------------|
| `base_quantization_type` | `BASE_CODES_KEY.QUANTIZATION_PARAMS_KEY.TYPE_KEY` | Quantization type: fp32, sq8, bf16, etc. |
| `base_pq_dim` | `BASE_CODES_KEY.QUANTIZATION_PARAMS_KEY.PRODUCT_QUANTIZATION_DIM_KEY` | Sub-dimension for PQ quantization |
| `base_io_type` | `BASE_CODES_KEY.IO_PARAMS_KEY.TYPE_KEY` | I/O type: memory_io, block_memory_io |
| `base_file_path` | `BASE_CODES_KEY.IO_PARAMS_KEY.IO_FILE_PATH_KEY` | File path for disk-backed storage |
| `thread_count` | `BUILD_THREAD_COUNT_KEY` | Parallel add threads |
| `store_raw_vector` | `QUANTIZATION_PARAMS_KEY.HOLD_MOLDS` | Store original vectors |
| `use_attribute_filter` | `USE_ATTRIBUTE_FILTER_KEY` | Enable attribute filtering |

Sources: [src/algorithm/brute_force.cpp:446-589]()

### Search Parameters

```json
{
    "parallelism": 4
}
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `parallelism` | int | 1 | Number of parallel search threads |

Sources: [src/algorithm/brute_force.cpp:217-219]()

---

## Performance Characteristics

### Computational Complexity

| Operation | Time Complexity | Space Complexity |
|-----------|----------------|------------------|
| **Build** | O(n) | O(n × code_size) |
| **Add (single)** | O(1) amortized | O(1) |
| **KnnSearch** | O(n × k) | O(k) per thread |
| **RangeSearch** | O(n) | O(result_size) |
| **Remove** | O(1) | O(1) |

where:
- n = number of vectors
- k = number of neighbors
- code_size = quantized code size per vector

### Memory Estimation

The `EstimateMemory()` method provides memory usage estimates:

```cpp
uint64_t memory = num_elements * (dim * sizeof(float) + 
                                   sizeof(LabelType) * 2 + 
                                   sizeof(InnerIdType));
```

**Memory components:**
- **Vector storage**: `num_elements × dim × sizeof(float)` (for FP32)
- **Label table**: `num_elements × sizeof(LabelType) × 2` (bidirectional mapping)
- **ID storage**: `num_elements × sizeof(InnerIdType)`

Sources: [src/algorithm/brute_force.cpp:49-53]()

### Use Cases

**When to use BruteForce:**
- **Ground truth generation**: Validating approximate search results
- **Small datasets**: < 10,000 vectors where exact search is feasible
- **Exact results required**: Applications that cannot tolerate false negatives
- **Baseline comparison**: Performance benchmarking for approximate methods

**When NOT to use BruteForce:**
- **Large datasets**: > 100,000 vectors (use [IVF](#2.3) or [HGraph](#2.1))
- **Real-time search**: Latency-critical applications (use graph-based indexes)
- **Memory-constrained**: Limited memory budget (use quantized approximate indexes)

Sources: [tests/test_brute_force.cpp:60]()

---

## Feature Support Matrix

The BruteForce index supports the following features:

| Feature | Supported | Notes |
|---------|-----------|-------|
| `SUPPORT_BUILD` | ✓ | Build with training |
| `SUPPORT_ADD_FROM_EMPTY` | ✓ | FP32, BF16 only |
| `SUPPORT_ADD_AFTER_BUILD` | ✓ | Incremental addition |
| `SUPPORT_ADD_CONCURRENT` | ✓ | Thread-safe add |
| `SUPPORT_DELETE_BY_ID` | ✓ | Swap-based removal |
| `SUPPORT_DELETE_CONCURRENT` | ✓ | Thread-safe delete |
| `SUPPORT_KNN_SEARCH` | ✓ | Exhaustive search |
| `SUPPORT_KNN_SEARCH_WITH_ID_FILTER` | ✓ | User-provided filter |
| `SUPPORT_RANGE_SEARCH` | ✓ | FP32, BF16 only |
| `SUPPORT_RANGE_SEARCH_WITH_ID_FILTER` | ✓ | FP32, BF16 only |
| `SUPPORT_SEARCH_CONCURRENT` | ✓ | Parallel search |
| `SUPPORT_CAL_DISTANCE_BY_ID` | ✓ | FP32, BF16 only |
| `SUPPORT_GET_RAW_VECTOR_BY_IDS` | ✓ | If stored |
| `SUPPORT_SERIALIZE_*` | ✓ | All serialization methods |
| `SUPPORT_DESERIALIZE_*` | ✓ | All deserialization methods |
| `SUPPORT_ESTIMATE_MEMORY` | ✓ | Memory usage estimation |
| `SUPPORT_CHECK_ID_EXIST` | ✓ | ID existence check |
| `SUPPORT_CLONE` | ✓ | Index cloning |
| `NEED_TRAIN` | Conditional | SQ8, PQ quantizers |

Sources: [src/algorithm/brute_force.cpp:392-444]()

---

## Implementation Details

### Class Hierarchy

```mermaid
graph TB
    InnerIndexIF["InnerIndexInterface<br/>Abstract Base"]
    BruteForce["BruteForce<br/>Concrete Implementation"]
    IndexImpl["IndexImpl&lt;BruteForce&gt;<br/>Public API Adapter"]
    Index["vsag::Index<br/>Public Interface"]
    
    Index --> IndexImpl
    IndexImpl --> BruteForce
    BruteForce --> InnerIndexIF
    
    InnerIndexIF -.provides.-> LabelTable["LabelTable<br/>ID Mapping"]
    InnerIndexIF -.provides.-> AttrFilter["AttributeInvertedInterface<br/>Attribute Filtering"]
    InnerIndexIF -.provides.-> ExtraInfo["ExtraInfoWrapper<br/>Extra Information"]
```

The BruteForce class inherits core functionality from `InnerIndexInterface`, including:
- **LabelTable**: Maps external user IDs to internal sequential IDs
- **AttributeInvertedInterface**: Manages attribute-based filtering
- **ExtraInfoWrapper**: Stores additional metadata per vector

Sources: [src/algorithm/brute_force.h:32](), [src/algorithm/brute_force.cpp:38-47]()

### Factory Registration

The BruteForce index is registered with the factory system via `CheckAndMappingExternalParam()`:

```mermaid
sequenceDiagram
    participant Client
    participant Factory
    participant BruteForce
    participant Param as BruteForceParameter
    
    Client->>Factory: CreateIndex("brute_force", json_params)
    Factory->>BruteForce: CheckAndMappingExternalParam
    Note over BruteForce: Parse external JSON<br/>Map to internal structure
    BruteForce->>Param: FromJson(inner_json)
    Param-->>BruteForce: BruteForceParameterPtr
    BruteForce-->>Factory: ParamPtr
    Factory->>BruteForce: new BruteForce(param)
    BruteForce-->>Factory: IndexImpl<BruteForce>
    Factory-->>Client: Index
```

The parameter mapping system translates user-friendly external keys (e.g., `base_quantization_type`) to nested internal structures used by the implementation.

Sources: [src/algorithm/brute_force.cpp:489-589]()

---

# Page: Data Management

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/vsag/index.h](include/vsag/index.h)
- [include/vsag/index_features.h](include/vsag/index_features.h)
- [src/algorithm/hgraph.cpp](src/algorithm/hgraph.cpp)
- [src/algorithm/hgraph.h](src/algorithm/hgraph.h)
- [src/algorithm/inner_index_interface.cpp](src/algorithm/inner_index_interface.cpp)
- [src/algorithm/inner_index_interface.h](src/algorithm/inner_index_interface.h)
- [src/index/index_impl.h](src/index/index_impl.h)
- [src/io/basic_io.h](src/io/basic_io.h)
- [src/io/memory_block_io.h](src/io/memory_block_io.h)
- [src/io/memory_block_io_test.cpp](src/io/memory_block_io_test.cpp)
- [src/io/memory_io.cpp](src/io/memory_io.cpp)
- [src/io/memory_io.h](src/io/memory_io.h)
- [src/io/memory_io_test.cpp](src/io/memory_io_test.cpp)
- [src/metric_type.h](src/metric_type.h)
- [src/quantization/computer.h](src/quantization/computer.h)
- [src/quantization/fp32_quantizer.h](src/quantization/fp32_quantizer.h)
- [src/quantization/fp32_quantizer_test.cpp](src/quantization/fp32_quantizer_test.cpp)
- [src/quantization/quantizer.h](src/quantization/quantizer.h)
- [src/quantization/quantizer_test.h](src/quantization/quantizer_test.h)
- [tests/test_hgraph.cpp](tests/test_hgraph.cpp)
- [tests/test_index.cpp](tests/test_index.cpp)
- [tests/test_index.h](tests/test_index.h)

</details>



This document describes the data management subsystems in vsag, covering how vectors, graphs, and metadata are stored, compressed, serialized, and accessed. Data management provides the foundational storage abstractions that index algorithms build upon.

For information about specific index algorithm implementations, see [Index Algorithms](#2). For performance optimization techniques that use these storage systems, see [Performance Optimizations](#4).

---

## Overview

The vsag data management layer consists of six major subsystems:

| Subsystem | Purpose | Key Abstractions |
|-----------|---------|------------------|
| **Vector Storage** | Store and retrieve vector data with various I/O backends | `BasicIO`, `MemoryIO`, `MemoryBlockIO`, `FlattenInterface` |
| **Graph Structures** | Manage graph connectivity for navigation-based indexes | `GraphInterface`, `SparseGraphDataCell` |
| **Quantization** | Compress vectors to reduce memory footprint | `Quantizer<T>`, `Computer<T>`, quantizer implementations |
| **Serialization** | Persist and load index data structures | `StreamWriter`, `StreamReader`, `BinarySet`, `ReaderSet` |
| **Filtering** | Support filtered search operations | `Filter`, `AttributeInvertedInterface`, filter wrappers |
| **ID Mapping** | Map external user IDs to internal sequential IDs | `LabelTable` |

Each subsystem is designed with template-based abstractions to support multiple implementations and optimization strategies.

**Sources:** [src/algorithm/hgraph.h:1-386](), [src/algorithm/inner_index_interface.h:1-466](), [include/vsag/index.h:1-601]()

---

## Data Management Architecture

```mermaid
graph TB
    subgraph "Index Algorithms Layer"
        HGraph["HGraph"]
        HNSW["HNSW"]
        IVF["IVF"]
    end
    
    subgraph "Storage Abstraction Layer"
        FlattenInterface["FlattenInterface<br/>Vector Storage API"]
        GraphInterface["GraphInterface<br/>Graph Storage API"]
        ExtraInfoInterface["ExtraInfoInterface<br/>Metadata Storage"]
    end
    
    subgraph "I/O Backend Layer"
        BasicIO["BasicIO&lt;IOTmpl&gt;<br/>CRTP Base"]
        MemoryIO["MemoryIO<br/>Contiguous Memory"]
        MemoryBlockIO["MemoryBlockIO<br/>Fixed-Size Blocks"]
        MMapIO["MMapIO<br/>File-Mapped"]
    end
    
    subgraph "Quantization Layer"
        Quantizer["Quantizer&lt;QuantT&gt;<br/>Compression API"]
        Computer["Computer&lt;QuantT&gt;<br/>Distance Computation"]
        FP32["FP32Quantizer"]
        SQ8["SQ8Quantizer"]
        PQ["PQQuantizer"]
        RaBitQ["RaBitQQuantizer"]
    end
    
    subgraph "Serialization Layer"
        StreamWriter["StreamWriter<br/>Write Operations"]
        StreamReader["StreamReader<br/>Read Operations"]
        BinarySet["BinarySet<br/>Memory Serialization"]
        ReaderSet["ReaderSet<br/>Stream Deserialization"]
    end
    
    subgraph "Filtering & Mapping Layer"
        LabelTable["LabelTable<br/>ID Mapping"]
        AttrInverted["AttributeInvertedInterface<br/>Attribute Index"]
        FilterWrappers["InnerIdWrapperFilter<br/>ExtraInfoWrapperFilter"]
    end
    
    HGraph --> FlattenInterface
    HGraph --> GraphInterface
    HGraph --> ExtraInfoInterface
    HGraph --> LabelTable
    HGraph --> AttrInverted
    
    HNSW --> FlattenInterface
    IVF --> FlattenInterface
    
    FlattenInterface --> Quantizer
    FlattenInterface --> BasicIO
    GraphInterface --> BasicIO
    ExtraInfoInterface --> BasicIO
    
    BasicIO --> MemoryIO
    BasicIO --> MemoryBlockIO
    BasicIO --> MMapIO
    
    Quantizer --> FP32
    Quantizer --> SQ8
    Quantizer --> PQ
    Quantizer --> RaBitQ
    
    Quantizer --> Computer
    Computer --> StreamWriter
    
    FlattenInterface --> StreamWriter
    GraphInterface --> StreamWriter
    
    StreamWriter --> BinarySet
    StreamReader --> ReaderSet
    
    style FlattenInterface fill:#f9f9f9
    style GraphInterface fill:#f9f9f9
    style BasicIO fill:#e8e8e8
    style Quantizer fill:#f0f0f0
    style LabelTable fill:#f9f9f9
```

**Architecture Overview Diagram**

This diagram shows the layered architecture of data management. Index algorithms interact with high-level storage abstractions (`FlattenInterface`, `GraphInterface`), which delegate to I/O backends and quantization layers for actual storage and compression.

**Sources:** [src/algorithm/hgraph.h:334-384](), [src/io/basic_io.h:1-235](), [src/quantization/quantizer.h:1-246](), [src/algorithm/inner_index_interface.h:419-463]()

---

## Vector Storage and I/O

Vector storage is managed through a three-tier abstraction:

1. **FlattenInterface**: High-level vector storage API
2. **BasicIO<IOTmpl>**: CRTP-based I/O abstraction
3. **Concrete I/O implementations**: MemoryIO, MemoryBlockIO, MMapIO

### BasicIO Template (CRTP Pattern)

The `BasicIO<IOTmpl>` template uses the Curiously Recurring Template Pattern (CRTP) to provide a compile-time polymorphic I/O interface with zero overhead:

```mermaid
classDiagram
    class BasicIO~IOTmpl~ {
        +Write(data, size, offset)
        +Read(size, offset, data) bool
        +Read(size, offset, need_release) uint8_t*
        +MultiRead(datas, sizes, offsets, count) bool
        +Prefetch(offset, cache_line)
        +Serialize(writer)
        +Deserialize(reader)
        #allocator_ Allocator*
        #size_ uint64_t
    }
    
    class MemoryIO {
        +WriteImpl(data, size, offset)
        +ReadImpl(size, offset, data) bool
        +DirectReadImpl(size, offset, need_release) uint8_t*
        +MultiReadImpl(datas, sizes, offsets, count) bool
        +PrefetchImpl(offset, cache_line)
        -start_ uint8_t*
        -check_and_realloc(size)
    }
    
    class MemoryBlockIO {
        +WriteImpl(data, size, offset)
        +ReadImpl(size, offset, data) bool
        +DirectReadImpl(size, offset, need_release) uint8_t*
        +MultiReadImpl(datas, sizes, offsets, count) bool
        +PrefetchImpl(offset, cache_line)
        -blocks_ Vector~uint8_t*~
        -block_size_ uint64_t
        -block_bit_ uint64_t
        -in_block_mask_ uint64_t
        -get_data_ptr(offset) uint8_t*
        -check_in_one_block(off1, off2) bool
    }
    
    BasicIO~IOTmpl~ <|-- MemoryIO : CRTP
    BasicIO~IOTmpl~ <|-- MemoryBlockIO : CRTP
```

**BasicIO Class Hierarchy**

The CRTP pattern enables static dispatch to derived implementations without virtual function overhead. Each derived class must implement `*Impl` methods that are called through the base class interface.

**Sources:** [src/io/basic_io.h:38-196](), [src/io/memory_io.h:27-77](), [src/io/memory_block_io.h:24-92]()

### MemoryIO: Contiguous Storage

`MemoryIO` provides contiguous memory storage using dynamic reallocation:

| Feature | Implementation |
|---------|----------------|
| **Memory Layout** | Single contiguous buffer (`start_`) |
| **Reallocation** | `Allocator::Reallocate()` when size exceeds capacity |
| **Direct Read** | Returns pointer into buffer (zero-copy) |
| **Performance** | Fast for sequential access, potential fragmentation on resize |

Key methods in [src/io/memory_io.cpp:20-56]():
- `WriteImpl`: Reallocates if necessary, then `memcpy` at offset
- `DirectReadImpl`: Returns `start_ + offset` (no allocation)
- `MultiReadImpl`: Sequential reads with validation

**Sources:** [src/io/memory_io.h:27-77](), [src/io/memory_io.cpp:1-57]()

### MemoryBlockIO: Block-Based Storage

`MemoryBlockIO` uses fixed-size blocks to avoid reallocation overhead and memory fragmentation:

| Feature | Implementation |
|---------|----------------|
| **Memory Layout** | Array of fixed-size blocks (`blocks_` vector) |
| **Block Size** | Default 128MB, configurable via constructor |
| **Block Addressing** | `block_no = offset >> block_bit_`, `block_offset = offset & in_block_mask_` |
| **Direct Read** | Returns pointer within block, or allocates copy if spans blocks |
| **Performance** | Predictable allocation, good for large datasets |

The block addressing scheme in [src/io/memory_block_io.h:67-77]() enables O(1) offset-to-pointer conversion:

```cpp
const uint8_t* get_data_ptr(uint64_t offset) const {
    auto block_no = offset >> block_bit_;
    auto block_off = offset & in_block_mask_;
    return blocks_[block_no] + block_off;
}
```

**Sources:** [src/io/memory_block_io.h:24-92](), [src/io/memory_block_io_test.cpp:1-44]()

### FlattenInterface: Vector Storage API

`FlattenInterface` wraps I/O backends with vector-specific operations and integrates quantization:

```mermaid
graph LR
    FlattenInterface["FlattenInterface"]
    
    subgraph "Core Operations"
        Train["Train(data, count)"]
        InsertVector["InsertVector(data, id)"]
        GetVector["GetVector(id, dest)"]
    end
    
    subgraph "Integrated Components"
        Quantizer["Quantizer&lt;QuantT&gt;"]
        BasicIO["BasicIO&lt;IOTmpl&gt;"]
        Computer["Computer&lt;QuantT&gt;"]
    end
    
    FlattenInterface --> Train
    FlattenInterface --> InsertVector
    FlattenInterface --> GetVector
    
    Train --> Quantizer
    InsertVector --> Quantizer
    InsertVector --> BasicIO
    GetVector --> BasicIO
    GetVector --> Quantizer
    
    Quantizer --> Computer
```

**FlattenInterface Data Flow**

`FlattenInterface` coordinates quantization and storage:
1. **Train**: Learns quantizer parameters from training data
2. **InsertVector**: Encodes vector via quantizer, writes code to I/O backend
3. **GetVector**: Reads code from I/O, decodes via quantizer

The `code_size_` member determines storage size per vector, computed by the quantizer during initialization.

**Sources:** [src/algorithm/hgraph.cpp:60-82](), [src/algorithm/hgraph.h:334-336]()

---

## Graph Structures

Graph-based indexes (HGraph, HNSW, Pyramid) store neighbor connectivity using `GraphInterface`:

### GraphInterface Abstraction

```mermaid
classDiagram
    class GraphInterface {
        +GetNeighbors(id, count) InnerIdType*
        +SetNeighbors(id, neighbors, count)
        +GetNeighborSize(id) uint32_t
        +MaximumDegree() uint32_t
        +TotalCount() uint64_t
        +InMemory() bool
        +Serialize(writer)
        +Deserialize(reader)
        #maximum_degree_ uint32_t
        #max_capacity_ uint64_t
    }
    
    class SparseGraphDataCell {
        +GetNeighbors(id, count) InnerIdType*
        +SetNeighbors(id, neighbors, count)
        -data_ UnorderedMap~InnerIdType, Vector~InnerIdType~~
        -io_ BasicIO*
    }
    
    class DenseGraphDataCell {
        +GetNeighbors(id, count) InnerIdType*
        +SetNeighbors(id, neighbors, count)
        -io_ BasicIO*
        -layout_ Fixed~max_degree + 1~ * id
    }
    
    GraphInterface <|-- SparseGraphDataCell : implements
    GraphInterface <|-- DenseGraphDataCell : implements
```

**GraphInterface Implementations**

- **SparseGraphDataCell**: Uses `UnorderedMap` for sparse graphs (route graphs in HGraph)
- **DenseGraphDataCell**: Uses fixed-layout storage for dense graphs (bottom graph in HGraph)

**Sources:** [src/algorithm/hgraph.h:337-339](), [src/algorithm/hgraph.cpp:946-949]()

### Graph Storage in HGraph

HGraph uses a hierarchical graph structure with different storage strategies:

```mermaid
graph TB
    subgraph "HGraph Structure"
        EntryPoint["entry_point_id_<br/>InnerIdType"]
        
        subgraph "Route Graphs (Sparse)"
            RouteGraphs["route_graphs_<br/>Vector&lt;GraphInterfacePtr&gt;"]
            Level2["Route Graph Level 2<br/>SparseGraphDataCell"]
            Level1["Route Graph Level 1<br/>SparseGraphDataCell"]
        end
        
        subgraph "Bottom Graph (Dense)"
            BottomGraph["bottom_graph_<br/>GraphInterfacePtr"]
            DenseCell["Dense Storage<br/>All base vectors"]
        end
    end
    
    EntryPoint --> Level2
    Level2 --> Level1
    Level1 --> BottomGraph
    
    RouteGraphs --> Level2
    RouteGraphs --> Level1
    BottomGraph --> DenseCell
    
    Level2 -.- SparseMap["UnorderedMap storage<br/>~5% of vectors"]
    Level1 -.- SparseMap2["UnorderedMap storage<br/>~20% of vectors"]
    DenseCell -.- DenseLayout["Fixed layout<br/>degree * sizeof(InnerIdType)"]
```

**HGraph Hierarchical Storage**

HGraph's hierarchical design in [src/algorithm/hgraph.h:337-339]() uses:
- **Route graphs**: Sparse storage via `SparseGraphDataCell`, generated probabilistically during build
- **Bottom graph**: Dense storage for all vectors, supports efficient navigation

The route graphs enable efficient multi-level search with reduced memory overhead for upper levels.

**Sources:** [src/algorithm/hgraph.cpp:68-69](), [src/algorithm/hgraph.cpp:639-647](), [src/algorithm/hgraph.h:337-339]()

---

## Quantization and Compression

Quantization reduces memory footprint by encoding float32 vectors into compressed representations. The quantization layer provides a template-based framework with multiple implementations.

### Quantizer Template Design

```mermaid
classDiagram
    class Quantizer~QuantT~ {
        +Train(data, count) bool
        +EncodeOne(data, codes) bool
        +EncodeBatch(data, codes, count) bool
        +DecodeOne(codes, data) bool
        +DecodeBatch(codes, data, count) bool
        +Compute(codes1, codes2) float
        +ProcessQuery(query, computer)
        +ComputeDist(computer, codes, dists)
        +FactoryComputer() Computer~QuantT~
        +Serialize(writer)
        +Deserialize(reader)
        #dim_ int
        #code_size_ uint64_t
        #metric_ MetricType
        #is_trained_ bool
        #allocator_ Allocator*
    }
    
    class Computer~QuantT~ {
        +SetQuery(query)
        +ComputeDist(codes, dists)
        +ScanBatchDists(count, codes, dists)
        +ComputeDistsBatch4(codes1-4, dists1-4)
        -quantizer_ QuantT*
        -buf_ uint8_t*
        -raw_query_ Vector~float~
        -allocator_ Allocator*
    }
    
    class FP32Quantizer~metric~ {
        +TrainImpl(data, count) bool
        +EncodeOneImpl(data, codes) bool
        +DecodeOneImpl(codes, data) bool
        +ComputeImpl(codes1, codes2) float
        +ProcessQueryImpl(query, computer)
        +ComputeDistImpl(computer, codes, dists)
    }
    
    class SQ8Quantizer~metric~ {
        +TrainImpl(data, count) bool
        +EncodeOneImpl(data, codes) bool
        +DecodeOneImpl(codes, data) bool
        -min_ Vector~float~
        -diff_ Vector~float~
    }
    
    class PQQuantizer~metric~ {
        +TrainImpl(data, count) bool
        +EncodeOneImpl(data, codes) bool
        -subspace_centroids_ Vector~float~
        -nsub_ int
    }
    
    Quantizer~QuantT~ <|-- FP32Quantizer~metric~ : CRTP
    Quantizer~QuantT~ <|-- SQ8Quantizer~metric~ : CRTP
    Quantizer~QuantT~ <|-- PQQuantizer~metric~ : CRTP
    
    Quantizer~QuantT~ --> Computer~QuantT~ : creates
    Computer~QuantT~ --> Quantizer~QuantT~ : uses
```

**Quantizer Template Architecture**

The CRTP pattern enables:
- **Static dispatch**: Zero overhead compared to virtual functions
- **Type-safe Computer pairing**: Each quantizer gets a typed `Computer<QuantT>`
- **Optimized distance computation**: Quantizer-specific implementations

**Sources:** [src/quantization/quantizer.h:35-246](), [src/quantization/computer.h:38-117]()

### Quantizer Implementations

| Quantizer | Code Size | Compression Ratio | Accuracy | Use Case |
|-----------|-----------|-------------------|----------|----------|
| **FP32** | `dim * 4 bytes` | 1x (no compression) | 100% | Baseline, high precision |
| **FP16** | `dim * 2 bytes` | 2x | ~99.9% | Balanced accuracy/memory |
| **SQ8** | `dim * 1 byte` | 4x | ~95% | Good compression, moderate accuracy |
| **SQ4** | `dim * 0.5 bytes` | 8x | ~90% | High compression |
| **PQ** | `nsub * 1 byte` | `dim/nsub` x | Configurable | Extreme compression |
| **RaBitQ** | `dim/8 bytes + residual` | Variable | ~85% | Binary + residual refinement |

### FP32Quantizer: Identity Encoding

`FP32Quantizer` provides no compression but establishes the baseline interface:

```cpp
// From fp32_quantizer.h - no actual compression
bool EncodeOneImpl(const DataType* data, uint8_t* codes) {
    memcpy(codes, data, dim_ * sizeof(float));
    return true;
}

bool DecodeOneImpl(const uint8_t* codes, DataType* data) {
    memcpy(data, codes, dim_ * sizeof(float));
    return true;
}
```

The `ProcessQueryImpl` method in [src/quantization/fp32_quantizer.h:61-62]() prepares distance computation by storing the raw query in the `Computer` object for SIMD-optimized distance calculations.

**Sources:** [src/quantization/fp32_quantizer.h:26-91](), [src/quantization/fp32_quantizer_test.cpp:1-100]()

### Computer: Distance Computation State

The `Computer<QuantT>` class maintains per-query state for optimized distance computation:

```mermaid
sequenceDiagram
    participant Query as Query Vector
    participant Computer as Computer<QuantT>
    participant Quantizer as Quantizer<QuantT>
    participant Codes as Encoded Vectors
    
    Query->>Computer: SetQuery(query)
    Computer->>Quantizer: ProcessQuery(query, computer)
    Quantizer->>Computer: Stores preprocessed query state
    
    loop For each candidate
        Codes->>Computer: ComputeDist(codes, &dist)
        Computer->>Quantizer: ComputeDistImpl(computer, codes, &dist)
        Quantizer->>Computer: Returns computed distance
    end
    
    Note over Computer,Quantizer: Computer maintains:<br/>- Preprocessed query<br/>- Temporary buffers<br/>- SIMD-aligned data
```

**Computer Query Processing Flow**

The `Computer` object lifecycle:
1. **Creation**: Allocated once per search via `FactoryComputer()` [src/quantization/quantizer.h:152-155]()
2. **Query setup**: `SetQuery()` calls quantizer's `ProcessQuery()` to preprocess
3. **Distance computation**: Reused across multiple candidates with `ComputeDist()`
4. **Cleanup**: Destructor calls `ReleaseComputer()` to free buffers

This design amortizes query preprocessing cost across multiple distance calculations.

**Sources:** [src/quantization/computer.h:38-82](), [src/quantization/quantizer.h:152-166]()

### Quantization Integration in FlattenInterface

`FlattenInterface` integrates quantization for transparent compressed storage:

```mermaid
graph LR
    subgraph "Write Path"
        RawVec["float* vector<br/>dim floats"]
        Encode["EncodeOne()<br/>Quantizer"]
        Codes["uint8_t* codes<br/>code_size bytes"]
        Write["Write()<br/>BasicIO"]
        Storage["Storage Backend"]
    end
    
    subgraph "Read Path"
        ReadOp["Read()<br/>BasicIO"]
        ReadCodes["uint8_t* codes"]
        Decode["DecodeOne()<br/>Quantizer"]
        OutVec["float* vector"]
    end
    
    RawVec --> Encode --> Codes --> Write --> Storage
    Storage --> ReadOp --> ReadCodes --> Decode --> OutVec
    
    style Encode fill:#f0f0f0
    style Decode fill:#f0f0f0
```

**FlattenInterface Quantization Pipeline**

The quantization is transparent to index algorithms - they always work with float vectors, while `FlattenInterface` handles encoding/decoding automatically at storage boundaries.

**Sources:** [src/algorithm/hgraph.cpp:60-66](), [tests/test_hgraph.cpp:137-249]()

---

## Serialization

Serialization enables index persistence and loading through a stream-based abstraction:

### StreamWriter and StreamReader

```mermaid
classDiagram
    class StreamWriter {
        +Write(data, size)
        +WriteObj~T~(obj)
        +WriteVector~T~(vec)
        +WriteString(str)
        +cursor_ uint64_t
    }
    
    class StreamReader {
        +Read(size, dest)
        +ReadObj~T~(obj)
        +ReadVector~T~(vec)
        +ReadString() string
        +cursor_ uint64_t
    }
    
    class BufferStreamWriter {
        +Write(data, size)
        -buffer_ char*
    }
    
    class WriteFuncStreamWriter {
        +Write(data, size)
        -write_func_ WriteFuncType
    }
    
    class IOStreamWriter {
        +Write(data, size)
        -stream_ ostream
    }
    
    class ReadFuncStreamReader {
        +Read(size, dest)
        -read_func_ ReadFuncType
    }
    
    class IOStreamReader {
        +Read(size, dest)
        -stream_ istream
    }
    
    StreamWriter <|-- BufferStreamWriter
    StreamWriter <|-- WriteFuncStreamWriter
    StreamWriter <|-- IOStreamWriter
    
    StreamReader <|-- ReadFuncStreamReader
    StreamReader <|-- IOStreamReader
```

**StreamWriter/StreamReader Hierarchy**

The stream abstraction supports multiple backends:
- **BufferStreamWriter**: Direct memory buffer
- **WriteFuncStreamWriter**: Custom write function (e.g., user-provided callback)
- **IOStreamWriter**: Standard C++ iostream
- **ReadFuncStreamReader**: Custom read function (supports Reader interface)
- **IOStreamReader**: Standard C++ istream

**Sources:** [src/algorithm/inner_index_interface.cpp:128-270]()

### Serialization Format

The serialization format includes metadata and index-specific data:

```mermaid
graph LR
    subgraph "Serialization Structure"
        Meta["Metadata<br/>SERIAL_META_KEY"]
        Index["Index Data<br/>index.GetName()"]
        Footer["Footer<br/>(optional)"]
    end
    
    subgraph "Metadata Contents"
        Version["Version Info"]
        EmptyFlag["Empty Index Flag"]
        IndexType["Index Type"]
    end
    
    subgraph "Index Data Contents"
        BasicInfo["Basic Info<br/>dim, metric, etc."]
        LabelInfo["Label Table<br/>ID mappings"]
        VectorData["Vector Data<br/>via FlattenInterface"]
        GraphData["Graph Data<br/>via GraphInterface"]
        ExtraInfo["Extra Info<br/>via ExtraInfoInterface"]
    end
    
    Meta --> Index --> Footer
    Meta --> Version
    Meta --> EmptyFlag
    Meta --> IndexType
    
    Index --> BasicInfo
    Index --> LabelInfo
    Index --> VectorData
    Index --> GraphData
    Index --> ExtraInfo
```

**Serialization Format Structure**

The format supports:
- **BinarySet**: In-memory binary dictionary [src/algorithm/inner_index_interface.cpp:128-148]()
- **ReaderSet**: Stream-based reading with lazy loading [src/algorithm/inner_index_interface.cpp:196-231]()
- **Iostream**: Standard file I/O [src/algorithm/inner_index_interface.cpp:244-270]()

**Sources:** [src/algorithm/inner_index_interface.cpp:128-278](), [src/algorithm/hgraph.cpp:280-298]()

### HGraph Serialization Example

HGraph serialization demonstrates the multi-component approach:

```cpp
// From hgraph.cpp serialization
void HGraph::Serialize(StreamWriter& writer) const {
    // 1. Basic info (JSON)
    auto basic_info = serialize_basic_info();  // dim, metric, count, etc.
    StreamWriter::WriteString(writer, basic_info.Dump());
    
    // 2. Label table (ID mappings)
    serialize_label_info(writer);
    
    // 3. Vector data
    basic_flatten_codes_->Serialize(writer);
    if (use_reorder_) {
        high_precise_codes_->Serialize(writer);
    }
    
    // 4. Graph structure
    bottom_graph_->Serialize(writer);
    for (auto& route_graph : route_graphs_) {
        route_graph->Serialize(writer);
    }
    
    // 5. Extra info and attributes
    if (extra_infos_) extra_infos_->Serialize(writer);
    if (attr_filter_index_) attr_filter_index_->Serialize(writer);
}
```

Each component serializes independently, enabling modular deserialization and potential lazy loading via `ReaderSet`.

**Sources:** [src/algorithm/hgraph.cpp:1630-1773]()

---

## Filtering and Attributes

Filtering enables subset search based on ID predicates or attribute constraints:

### Filter Interface Hierarchy

```mermaid
classDiagram
    class Filter {
        +CheckValid(id) bool
        +CheckValid(data) bool
        +ValidRatio() float
    }
    
    class BlackListFilter {
        +CheckValid(id) bool
        -filter_func_ function~bool(int64_t)~
        -bitset_ BitsetPtr
    }
    
    class InnerIdWrapperFilter {
        +CheckValid(inner_id) bool
        -external_filter_ FilterPtr
        -label_table_ LabelTable
    }
    
    class ExtraInfoWrapperFilter {
        +CheckValid(inner_id) bool
        -external_filter_ FilterPtr
        -extra_infos_ ExtraInfoInterface
    }
    
    Filter <|-- BlackListFilter : implements
    Filter <|-- InnerIdWrapperFilter : wraps
    Filter <|-- ExtraInfoWrapperFilter : wraps
    
    InnerIdWrapperFilter --> Filter : uses
    ExtraInfoWrapperFilter --> Filter : uses
```

**Filter Implementation Hierarchy**

The filter system supports two access patterns:
1. **ID-based filtering**: `CheckValid(int64_t id)` for user-facing external IDs
2. **Data-based filtering**: `CheckValid(const char* data)` for extra info filtering

**Sources:** [tests/test_index.cpp:492-524](), [src/algorithm/hgraph.cpp:795-802]()

### Filter Wrapping Pattern

Index implementations use wrapper filters to translate between external and internal representations:

```mermaid
sequenceDiagram
    participant User as User Filter
    participant Wrapper as InnerIdWrapperFilter
    participant LabelTable as LabelTable
    participant Index as Index Search
    
    User->>Wrapper: Create with external filter
    Wrapper->>LabelTable: Store reference
    
    Index->>Wrapper: CheckValid(inner_id)
    Wrapper->>LabelTable: GetLabelById(inner_id)
    LabelTable->>Wrapper: Returns external_id
    Wrapper->>User: CheckValid(external_id)
    User->>Wrapper: Returns bool
    Wrapper->>Index: Returns bool
```

**Filter Wrapping Flow**

The wrapping pattern in [src/algorithm/hgraph.cpp:795-802]() enables:
- Index algorithms to work with internal IDs exclusively
- Users to provide filters based on external IDs
- Automatic translation at filter evaluation time

**Sources:** [src/algorithm/hgraph.cpp:795-802](), [src/algorithm/inner_index_interface.cpp:78-126]()

### AttributeInvertedInterface: Attribute Indexing

For attribute-based filtering, `AttributeInvertedInterface` maintains an inverted index:

```mermaid
graph TB
    subgraph "Attribute Storage"
        AttrIndex["AttributeInvertedInterface"]
        AttrData["attribute → Set&lt;InnerIdType&gt;"]
    end
    
    subgraph "Operations"
        Insert["Insert(attrs, inner_id)"]
        Search["Search(attrs) Set&lt;InnerIdType&gt;"]
        Update["UpdateAttribute(inner_id, new_attrs, old_attrs)"]
    end
    
    subgraph "Integration"
        HGraph["HGraph"]
        SearchOp["KnnSearch with attr filter"]
    end
    
    AttrIndex --> AttrData
    
    Insert --> AttrData
    Search --> AttrData
    Update --> AttrData
    
    HGraph --> AttrIndex
    SearchOp --> Search
```

**Attribute Inverted Index Structure**

When `use_attribute_filter_` is enabled, the index maintains:
- Forward mapping: `inner_id → AttributeSet`
- Inverted mapping: `attribute → Set<InnerIdType>` for efficient lookup

Attribute filtering intersects search results with attribute match sets.

**Sources:** [src/algorithm/inner_index_interface.h:62-67](), [src/algorithm/hgraph.cpp:674-678]()

---

## ID Mapping

### LabelTable: External to Internal ID Mapping

The `LabelTable` class maps user-facing external IDs (int64_t) to internal sequential IDs (InnerIdType):

```mermaid
graph LR
    subgraph "External API"
        UserID["User ID<br/>int64_t"]
    end
    
    subgraph "LabelTable"
        ForwardMap["labels_<br/>Vector&lt;LabelType&gt;<br/>inner_id → label"]
        ReverseMap["label_lookup_<br/>UnorderedMap<br/>label → inner_id"]
    end
    
    subgraph "Internal Index"
        InnerID["Inner ID<br/>InnerIdType<br/>Sequential: 0, 1, 2..."]
    end
    
    UserID --> ReverseMap
    ReverseMap --> InnerID
    InnerID --> ForwardMap
    ForwardMap --> UserID
```

**LabelTable Bidirectional Mapping**

Key operations:
- **Insert(inner_id, label)**: Adds bidirectional mapping
- **GetInnerIdByLabel(label)**: Returns internal ID for user ID
- **GetLabelById(inner_id)**: Returns user ID for internal ID
- **CheckLabel(label)**: Tests if external ID exists

The table supports:
- **Duplicate handling**: Multiple user IDs can map to same internal ID when `compress_duplicate_data_` is enabled [src/algorithm/hgraph.h:57]()
- **Tombstone support**: Tracks removed IDs when `support_tombstone_` is enabled [src/algorithm/hgraph.h:58]()

**Sources:** [src/algorithm/inner_index_interface.h:431-432](), [src/algorithm/hgraph.cpp:609-710](), [tests/test_index.cpp:92-172]()

### ID Mapping in Search Operations

ID translation happens at API boundaries:

```mermaid
sequenceDiagram
    participant User as User
    participant API as Index API
    participant Core as Index Core
    participant LabelTable as LabelTable
    
    User->>API: KnnSearch(query, k, filter)
    API->>Core: KnnSearch (internal)
    
    Core->>Core: Search with inner IDs
    Core->>LabelTable: GetLabelById(inner_id)
    LabelTable->>Core: Returns external_id
    
    Core->>API: Results with external IDs
    API->>User: Dataset with external IDs
```

**ID Translation in Search Flow**

The translation occurs in [src/algorithm/hgraph.cpp:880-882]() during result construction, ensuring users never see internal IDs.

**Sources:** [src/algorithm/hgraph.cpp:880-882](), [src/algorithm/inner_index_interface.h:431-432]()

---

## Extra Info Storage

The `ExtraInfoInterface` provides arbitrary metadata storage per vector:

```mermaid
classDiagram
    class ExtraInfoInterface {
        +InsertExtraInfo(data, inner_id)
        +GetExtraInfoById(inner_id, dest)
        +ExtraInfoSize() uint64_t
        +Serialize(writer)
        +Deserialize(reader)
        +InMemory() bool
        #io_ BasicIO*
        #extra_info_size_ uint64_t
    }
    
    class ExtraInfoWrapperFilter {
        +CheckValid(inner_id) bool
        -external_filter_ FilterPtr
        -extra_infos_ ExtraInfoInterface*
    }
    
    ExtraInfoInterface --> BasicIO : uses
    ExtraInfoWrapperFilter --> ExtraInfoInterface : reads
```

**Extra Info Storage**

Extra info storage enables:
- **Metadata per vector**: Arbitrary binary blobs up to `extra_info_size_` bytes
- **Filter by extra info**: `ExtraInfoWrapperFilter` reads extra info and passes to user filter [src/algorithm/hgraph.cpp:797-798]()
- **Result enrichment**: Extra info returned with search results [src/algorithm/hgraph.cpp:875-887]()

Configuration:
```cpp
// Set extra_info_size in IndexCommonParam
IndexCommonParam common_param;
common_param.extra_info_size_ = 64;  // 64 bytes per vector

// Access in search results
auto results = index->KnnSearch(query, k, params);
const char* extra_infos = results->GetExtraInfos();
```

**Sources:** [src/algorithm/inner_index_interface.h:49-53](), [src/algorithm/hgraph.cpp:673-678](), [src/algorithm/hgraph.cpp:875-887]()

---

## Memory Management and Allocation

All data management components use a custom allocator interface:

### Allocator Interface

```mermaid
graph TB
    subgraph "Allocator Interface"
        Alloc["Allocator<br/>Virtual Interface"]
        Methods["Allocate(size)<br/>Deallocate(ptr)<br/>Reallocate(ptr, size)<br/>Name()"]
    end
    
    subgraph "Implementations"
        Default["DefaultAllocator<br/>malloc/free"]
        Safe["SafeAllocator<br/>Thread-safe wrapper"]
        Custom["User Custom<br/>Pool, Arena, etc."]
    end
    
    subgraph "Usage"
        BasicIO["BasicIO<br/>allocator_"]
        Quantizer["Quantizer<br/>allocator_"]
        LabelTable["LabelTable<br/>allocator_"]
        Vector["Vector&lt;T&gt;<br/>allocator_"]
    end
    
    Alloc --> Methods
    Alloc --> Default
    Alloc --> Safe
    Alloc --> Custom
    
    Default --> BasicIO
    Default --> Quantizer
    Default --> LabelTable
    Default --> Vector
```

**Allocator Usage Pattern**

All allocations flow through the allocator interface, enabling:
- **Custom memory management**: Users can provide pool allocators, NUMA-aware allocators, etc.
- **Memory tracking**: Wrapper allocators can track allocation statistics
- **Thread safety**: `SafeAllocator` adds locking for multi-threaded scenarios

The allocator is passed through `IndexCommonParam` during index creation [src/algorithm/inner_index_interface.h:35-68]().

**Sources:** [src/algorithm/inner_index_interface.h:35-68](), [src/io/basic_io.h:46-58](), [src/quantization/quantizer.h:38-39]()

---

## Performance Considerations

### Memory Layout Optimization

Data management components optimize memory layout for cache efficiency:

| Component | Optimization | Benefit |
|-----------|-------------|---------|
| **MemoryBlockIO** | Fixed block size (128MB default) | Reduces allocator overhead, improves cache locality |
| **DenseGraphDataCell** | Fixed-stride layout per vector | Sequential access during graph traversal |
| **Quantizer codes** | Compact encoding (SQ8: 1 byte/dim) | More vectors fit in cache |
| **Computer buffers** | SIMD-aligned allocations | Efficient SIMD distance computation |

### I/O Performance

```mermaid
graph LR
    subgraph "Read Patterns"
        Sequential["Sequential Read<br/>MemoryIO fastest"]
        Random["Random Access<br/>MemoryBlockIO better"]
        Prefetch["Prefetch<br/>PrefetchImpl()"]
    end
    
    subgraph "Write Patterns"
        Batch["Batch Write<br/>EncodeBatch()"]
        Streaming["Streaming<br/>Serialize()"]
    end
    
    subgraph "Optimizations"
        ZeroCopy["Zero-copy Read<br/>DirectReadImpl()"]
        BlockCache["Block Caching<br/>Fixed blocks"]
    end
    
    Sequential --> ZeroCopy
    Random --> BlockCache
    Batch --> Streaming
```

**I/O Performance Patterns**

Best practices:
- Use `MemoryIO` for small datasets or sequential access
- Use `MemoryBlockIO` for large datasets with random access [src/io/memory_block_io.h:84]()
- Batch operations (`EncodeBatch`, `MultiRead`) amortize overhead
- Prefetch graph neighbors before distance computation [src/algorithm/hgraph.cpp:95]()

**Sources:** [src/io/memory_block_io.h:80-90](), [src/algorithm/hgraph.cpp:93-96]()

---

## Summary

The data management layer provides:

1. **Flexible I/O**: Template-based abstractions supporting memory, block, and file-mapped backends
2. **Transparent quantization**: Automatic encoding/decoding with minimal overhead via CRTP
3. **Efficient serialization**: Stream-based format with multiple backend support
4. **Rich filtering**: ID-based and attribute-based filtering with wrapper pattern
5. **ID mapping**: Bidirectional mapping between external and internal ID spaces
6. **Custom allocation**: Pluggable allocator interface throughout the stack

These components work together to provide index algorithms with high-performance, flexible storage abstractions while maintaining clean separation of concerns.

**Sources:** [src/algorithm/hgraph.h:1-386](), [src/io/basic_io.h:1-235](), [src/quantization/quantizer.h:1-246](), [src/algorithm/inner_index_interface.h:1-466]()

---

# Page: Vector Storage and I/O

# Vector Storage and I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/io/basic_io.h](src/io/basic_io.h)
- [src/io/memory_block_io.h](src/io/memory_block_io.h)
- [src/io/memory_block_io_test.cpp](src/io/memory_block_io_test.cpp)
- [src/io/memory_io.cpp](src/io/memory_io.cpp)
- [src/io/memory_io.h](src/io/memory_io.h)
- [src/io/memory_io_test.cpp](src/io/memory_io_test.cpp)
- [src/metric_type.h](src/metric_type.h)

</details>



This document describes the two-layer storage system in VSAG: the low-level **I/O abstraction layer** and the high-level **vector storage layer** (FlattenInterface). The I/O layer provides memory management and data access patterns through `BasicIO`, `MemoryIO`, and `MemoryBlockIO`. The FlattenInterface layer builds on top of the I/O layer to provide quantized vector storage, encoding, and distance computation. For information about graph structures used alongside vector storage, see [Graph Structures](#3.2). For details on specific quantization algorithms, see [Quantization and Compression](#3.3).

---

## System Architecture Overview

The storage system consists of two primary layers:

```mermaid
graph TB
    subgraph "Index Algorithms"
        HGraph["HGraph"]
        IVF["IVF"]
        HNSW["HNSW"]
        BruteForce["BruteForce"]
    end
    
    subgraph "Vector Storage Layer"
        FlattenIF["FlattenInterface<br/>Quantization & Distance"]
        FP32["FP32 Storage"]
        SQ8["SQ8 Quantizer"]
        PQ["PQ Quantizer"]
    end
    
    subgraph "I/O Abstraction Layer"
        BasicIO["BasicIO&lt;IOTmpl&gt;<br/>CRTP Template"]
        MemoryIO["MemoryIO<br/>Contiguous Storage"]
        MemBlockIO["MemoryBlockIO<br/>Block-based Storage"]
    end
    
    subgraph "Memory Management"
        Allocator["Allocator<br/>Memory allocation"]
    end
    
    HGraph --> FlattenIF
    IVF --> FlattenIF
    HNSW --> FlattenIF
    BruteForce --> FlattenIF
    
    FlattenIF --> BasicIO
    FP32 --> BasicIO
    SQ8 --> BasicIO
    PQ --> BasicIO
    
    BasicIO --> MemoryIO
    BasicIO --> MemBlockIO
    
    MemoryIO --> Allocator
    MemBlockIO --> Allocator
```

**Diagram: Two-layer storage architecture showing I/O abstraction and vector storage layers**

**Sources:** [src/io/basic_io.h:38-43](), [src/io/memory_io.h:27-31](), [src/io/memory_block_io.h:24-28]()

---

## I/O Abstraction Layer

The I/O layer provides low-level data access and memory management primitives used by FlattenInterface and other components.

### BasicIO CRTP Pattern

`BasicIO` is a CRTP (Curiously Recurring Template Pattern) base class that defines the I/O interface. Concrete implementations inherit from `BasicIO<Derived>` and provide implementation methods.

```mermaid
graph TB
    subgraph "CRTP Pattern"
        BasicIO["BasicIO&lt;IOTmpl&gt;<br/>Template base class"]
        
        Methods["Public Methods:<br/>Write(), Read()<br/>DirectRead(), MultiRead()<br/>Serialize(), Deserialize()"]
        
        ImplMethods["Implementation Methods:<br/>WriteImpl()<br/>ReadImpl()<br/>DirectReadImpl()<br/>MultiReadImpl()<br/>PrefetchImpl()<br/>ReleaseImpl()"]
    end
    
    subgraph "Concrete Implementations"
        MemIO["MemoryIO : BasicIO&lt;MemoryIO&gt;"]
        BlockIO["MemoryBlockIO : BasicIO&lt;MemoryBlockIO&gt;"]
    end
    
    BasicIO --> Methods
    BasicIO --> ImplMethods
    
    MemIO -.implements.-> ImplMethods
    BlockIO -.implements.-> ImplMethods
```

**Diagram: BasicIO CRTP pattern with public interface and implementation methods**

#### Key Properties

| Property | Type | Description |
|----------|------|-------------|
| `InMemory` | `static constexpr bool` | Whether data is memory-resident |
| `SkipDeserialize` | `static constexpr bool` | Whether to skip copying during deserialization |
| `size_` | `uint64_t` | Total size of stored data |
| `start_` | `uint64_t` | Start position for memory-mapped I/O |
| `allocator_` | `Allocator*` | Memory allocator for data storage |

**Sources:** [src/io/basic_io.h:38-58](), [src/io/basic_io.h:222-252]()

#### Core Operations

The `BasicIO` interface provides the following operations:

| Method | Purpose |
|--------|---------|
| `Write(data, size, offset)` | Write data at specified offset |
| `Read(size, offset, data)` | Read data into provided buffer |
| `Read(size, offset, need_release)` | Direct read returning pointer to data |
| `MultiRead(datas, sizes, offsets, count)` | Batch read multiple blocks |
| `Prefetch(offset, cache_line)` | Prefetch data for cache optimization |
| `Release(data)` | Release memory from direct read |
| `Serialize(writer)` | Write data to StreamWriter |
| `Deserialize(reader)` | Load data from StreamReader |

**Sources:** [src/io/basic_io.h:70-219]()

### MemoryIO: Contiguous Storage

`MemoryIO` provides simple contiguous memory storage that grows dynamically using `Reallocate`.

```mermaid
graph LR
    subgraph "MemoryIO Structure"
        Start["start_<br/>(uint8_t*)"]
        
        Data["Contiguous Memory<br/>[offset 0 ... size_]"]
        
        Alloc["Allocator<br/>Reallocate on growth"]
    end
    
    Start --> Data
    Data --> Alloc
```

**Diagram: MemoryIO contiguous memory layout**

#### Implementation Details

- **Storage**: Single contiguous buffer pointed to by `start_`
- **Growth Strategy**: Doubles size on reallocation via `check_and_realloc()`
- **Direct Read**: Returns pointer directly into `start_` buffer with `need_release = false`
- **Memory Overhead**: Minimal - single allocation per instance

Key methods:
- `WriteImpl()`: [src/io/memory_io.cpp:21-24]()
- `ReadImpl()`: [src/io/memory_io.cpp:27-33]()
- `DirectReadImpl()`: [src/io/memory_io.cpp:36-42]()
- `check_and_realloc()`: [src/io/memory_io.h:66-72]()

**Sources:** [src/io/memory_io.h:27-76](), [src/io/memory_io.cpp:20-56]()

### MemoryBlockIO: Block-Based Storage

`MemoryBlockIO` uses fixed-size blocks for better memory management with large datasets. The default block size is 128MB.

```mermaid
graph TB
    subgraph "MemoryBlockIO Structure"
        Blocks["blocks_<br/>Vector&lt;uint8_t*&gt;"]
        
        Block0["Block 0<br/>[128MB]"]
        Block1["Block 1<br/>[128MB]"]
        Block2["Block 2<br/>[128MB]"]
        BlockN["Block N<br/>[128MB]"]
        
        Calc["Address Calculation:<br/>block_no = offset >> block_bit_<br/>block_off = offset & in_block_mask_"]
    end
    
    Blocks --> Block0
    Blocks --> Block1
    Blocks --> Block2
    Blocks --> BlockN
    
    Calc -.-> Block1
```

**Diagram: MemoryBlockIO block-based memory layout with address calculation**

#### Implementation Details

- **Block Size**: Default 128MB (`DEFAULT_BLOCK_SIZE = 128 * 1024 * 1024`)
- **Block Addressing**: Uses bit manipulation for fast block/offset calculation
  - `block_no = offset >> block_bit_` (default `block_bit_ = 27`)
  - `block_off = offset & in_block_mask_` (default `in_block_mask_ = (1 << 27) - 1`)
- **Cross-Block Reads**: Handles reads spanning multiple blocks
- **Direct Read**: May allocate temporary buffer if data spans blocks (`need_release = true`)

Key methods:
- `get_data_ptr()`: [src/io/memory_block_io.h:68-72]()
- `check_in_one_block()`: [src/io/memory_block_io.h:75-77]()
- `WriteImpl()`: Handles block allocation and cross-block writes
- `DirectReadImpl()`: Returns direct pointer if in one block, else allocates buffer

Block size constants:
- `DEFAULT_BLOCK_SIZE`: [src/io/memory_block_io.h:84]()
- `DEFAULT_BLOCK_BIT`: [src/io/memory_block_io.h:86]()

**Sources:** [src/io/memory_block_io.h:24-92]()

### I/O Operation Patterns

#### Write Operation Flow

```mermaid
sequenceDiagram
    participant Client
    participant BasicIO
    participant Impl as "MemoryIO/MemoryBlockIO"
    participant Allocator
    
    Client->>BasicIO: Write(data, size, offset)
    BasicIO->>Impl: WriteImpl(data, size, offset)
    Impl->>Impl: check_and_realloc(size)
    alt Need reallocation
        Impl->>Allocator: Reallocate(new_size)
        Allocator-->>Impl: new_pointer
    end
    Impl->>Impl: memcpy(dest, data, size)
    Impl-->>BasicIO: return
    BasicIO-->>Client: return
```

**Diagram: Write operation flow showing reallocation when needed**

**Sources:** [src/io/basic_io.h:70-74](), [src/io/memory_io.cpp:21-24]()

#### Direct Read Operation

```mermaid
graph TB
    subgraph "Direct Read Flow"
        Call["Read(size, offset, need_release)"]
        
        Check["DirectReadImpl()<br/>Check validity"]
        
        InMemory{"In Memory &<br/>Contiguous?"}
        
        DirectPtr["Return direct pointer<br/>need_release = false"]
        AllocBuf["Allocate buffer<br/>Copy data<br/>need_release = true"]
        
        Client["Client uses data"]
        Release["Client calls Release(data)<br/>if need_release == true"]
    end
    
    Call --> Check
    Check --> InMemory
    InMemory -->|Yes| DirectPtr
    InMemory -->|No| AllocBuf
    DirectPtr --> Client
    AllocBuf --> Client
    Client --> Release
```

**Diagram: Direct read operation with conditional memory allocation**

**Sources:** [src/io/basic_io.h:104-108](), [src/io/memory_io.cpp:36-42](), [src/io/memory_block_io.h:45-52]()

#### Serialization Pattern

The `Serialize()` and `Deserialize()` methods enable persistence:

- **Serialization**: Writes `size_` followed by data in chunks (2MB buffer)
- **Deserialization**: Reads `size_` and reconstructs data, with optional skip for memory-mapped I/O

Implementation:
- `Serialize()`: [src/io/basic_io.h:149-160]()
- `Deserialize()`: [src/io/basic_io.h:167-185]()

**Sources:** [src/io/basic_io.h:149-185]()

---

## FlattenInterface Vector Storage Layer

`FlattenInterface` builds on the I/O layer to provide quantized vector storage with distance computation capabilities.

### Purpose and Scope

`FlattenInterface` serves as the high-level storage abstraction for all vector data in VSAG indexes. Its primary responsibilities include:

- **Quantization**: Converting full-precision vectors (FP32) to compressed formats (SQ8, SQ4, PQ, FP16, BF16)
- **Training**: Learning quantization parameters from sample data
- **Storage Management**: Using I/O layer for encoded vector storage
- **Distance Computation**: Providing efficient distance calculation on quantized data
- **Serialization**: Persisting and loading quantized vectors

Every index type in VSAG (HGraph, IVF, HNSW, BruteForce, etc.) relies on FlattenInterface implementations to store vector codes efficiently.

**Sources:** [src/algorithm/hgraph.h:24](), [src/algorithm/inner_index_interface.h:1-36]()

---

## Architecture Overview

### FlattenInterface in the System Hierarchy

```mermaid
graph TB
    subgraph "Index Implementations"
        HGraph["HGraph<br/>basic_flatten_codes_<br/>high_precise_codes_"]
        IVF["IVF<br/>bucket_->codes<br/>reorder_codes_"]
        BruteForce["BruteForce<br/>inner_codes_"]
        DiskANN["DiskANN<br/>quantized codes"]
    end
    
    subgraph "FlattenInterface Abstraction"
        FlattenIF["FlattenInterface<br/>MakeInstance()"]
    end
    
    subgraph "Concrete Implementations"
        FP32["FP32 Storage<br/>No quantization<br/>4 bytes/dim"]
        FP16["FP16 Storage<br/>Half precision<br/>2 bytes/dim"]
        BF16["BF16 Storage<br/>Brain float<br/>2 bytes/dim"]
        SQ8["SQ8 Quantization<br/>Scalar 8-bit<br/>1 byte/dim"]
        SQ4["SQ4 Quantization<br/>Scalar 4-bit<br/>0.5 bytes/dim"]
        PQ["Product Quantization<br/>Subvector encoding<br/>Configurable"]
        RaBitQ["RaBitQ<br/>Residual quantization<br/>Ultra-compressed"]
    end
    
    HGraph --> FlattenIF
    IVF --> FlattenIF
    BruteForce --> FlattenIF
    DiskANN --> FlattenIF
    
    FlattenIF -.creates.-> FP32
    FlattenIF -.creates.-> FP16
    FlattenIF -.creates.-> BF16
    FlattenIF -.creates.-> SQ8
    FlattenIF -.creates.-> SQ4
    FlattenIF -.creates.-> PQ
    FlattenIF -.creates.-> RaBitQ
```

**Diagram: FlattenInterface implementation hierarchy and usage across index types**

**Sources:** [src/algorithm/hgraph.h:328-329](), [src/algorithm/ivf.h:174](), [src/algorithm/brute_force.h:131]()

### FlattenInterface Properties

| Property | Type | Description |
|----------|------|-------------|
| `code_size_` | `uint32_t` | Bytes per encoded vector |
| `dim_` | `int64_t` | Original vector dimensionality |
| `metric_` | `MetricType` | Distance metric (L2, IP, Cosine) |
| `data_type_` | `DataTypes` | Input data type (FLOAT, INT8, SPARSE) |
| `io_` | `BasicIO*` | Underlying I/O implementation (MemoryIO/MemoryBlockIO) |

**Sources:** [src/algorithm/hgraph.cpp:73-79]()

---

## Instantiation and Factory Pattern

### Creating FlattenInterface Instances

FlattenInterface uses a factory pattern via `MakeInstance()`:

```cpp
FlattenInterface::MakeInstance(param, common_param)
```

The `param` argument specifies the quantization scheme through a `FlattenInterfaceParamPtr`, typically configured via JSON:

```json
{
  "base_quantization_type": "sq8",
  "precise_quantization_type": "fp32",
  "io_params": { "type": "block_memory_io" }
}
```

**Common quantization type values:**
- `"fp32"` - Full precision (no quantization)
- `"fp16"` - Half precision floating point
- `"bf16"` - Brain floating point
- `"sq8"` - Scalar quantization, 8-bit
- `"sq8_uniform"` - Uniform scalar quantization, 8-bit  
- `"sq4_uniform"` - Uniform scalar quantization, 4-bit
- `"pq"` - Product quantization
- `"rabitq"` - Residual quantization

**Sources:** [src/algorithm/hgraph.cpp:60-65](), [tests/test_hgraph.cpp:97-109]()

### HGraph Dual-Code Pattern

HGraph uses a two-tier approach for balancing speed and accuracy:

```mermaid
graph LR
    subgraph "HGraph Storage Strategy"
        BaseQuery["Query Vector"]
        
        BaseCodes["basic_flatten_codes_<br/>Fast approximation<br/>(e.g., SQ8)"]
        PreciseCodes["high_precise_codes_<br/>Accurate reranking<br/>(e.g., FP32)"]
        
        CoarseResults["Candidate Set<br/>(ef_search results)"]
        FinalResults["Reranked Results<br/>(topK results)"]
    end
    
    BaseQuery -->|"Initial Search"| BaseCodes
    BaseCodes --> CoarseResults
    CoarseResults -->|"Reorder (optional)"| PreciseCodes
    PreciseCodes --> FinalResults
```

**Diagram: HGraph's two-tier vector storage for speed/accuracy tradeoff**

Implementation locations:
- Base codes creation: [src/algorithm/hgraph.cpp:60-61]()
- Precise codes creation: [src/algorithm/hgraph.cpp:62-65]()
- Reordering logic: [src/algorithm/hgraph.cpp:394-396]()

**Sources:** [src/algorithm/hgraph.h:328-329](), [src/algorithm/hgraph.cpp:60-65]()

---

### Integration with I/O Layer

FlattenInterface instances use the I/O layer for storing encoded vectors:

```mermaid
graph TB
    subgraph "FlattenInterface Storage"
        Flatten["FlattenInterface"]
        
        EncodeVec["Encode Vector<br/>(quantization)"]
        
        CodeData["Encoded Data<br/>(code_size_ bytes)"]
        
        IOWrite["io_->Write(code, code_size_, offset)"]
        IORead["io_->Read(code_size_, offset, buffer)"]
    end
    
    subgraph "I/O Layer"
        BasicIO["BasicIO"]
        MemIO["MemoryIO / MemoryBlockIO"]
    end
    
    Flatten --> EncodeVec
    EncodeVec --> CodeData
    CodeData --> IOWrite
    CodeData --> IORead
    
    IOWrite --> BasicIO
    IORead --> BasicIO
    BasicIO --> MemIO
```

**Diagram: FlattenInterface using I/O layer for encoded vector storage**

The FlattenInterface configuration includes I/O parameters:

```json
{
  "base_quantization_type": "sq8",
  "io_params": { 
    "type": "block_memory_io",
    "block_size": 134217728
  }
}
```

**Sources:** [src/io/memory_block_io.h:30-35]()

---

## FlattenInterface Core Operations

### Training

Before inserting vectors, quantization schemes (except FP32/FP16/BF16) require training to learn encoding parameters:

```cpp
void Train(const float* vectors, int64_t count)
```

Training process varies by quantization type:

| Quantization | Training Process |
|--------------|------------------|
| FP32/FP16/BF16 | No training needed |
| SQ8 | Learn min/max per dimension |
| SQ8_uniform | Learn global scale/offset |
| PQ | K-means clustering of subvectors |
| RaBitQ | Learn residual codebook |

Training invocation in indexes:
- HGraph: [src/algorithm/hgraph.cpp:106-112]()
- IVF: [src/algorithm/ivf.cpp:354-372]()
- BruteForce: [src/algorithm/brute_force.cpp:62-64]()

**Sources:** [src/algorithm/hgraph.cpp:106-112](), [src/algorithm/ivf.cpp:366-370]()

### Vector Insertion

Vectors are inserted into FlattenInterface storage using:

```cpp
void InsertVector(const float* vector, InnerIdType inner_id)
void BatchInsertVector(const float* vectors, int64_t count)
```

The insertion process:
1. Quantizes the input vector according to trained parameters
2. Stores the quantized code at the specified `inner_id` position
3. Manages memory allocation/reallocation as needed

Example from HGraph build:
- Individual insertion: [src/algorithm/hgraph.cpp:150-153]()
- Batch insertion in IVF: [src/algorithm/ivf.cpp:396-398]()

**Sources:** [src/algorithm/hgraph.cpp:150-153](), [src/algorithm/ivf.cpp:396-398]()

### Distance Computation

FlattenInterface implementations provide optimized distance computation methods:

```cpp
ComputerInterfacePtr FactoryComputer(const void* query)
```

The returned `ComputerInterface` enables:
- **Single distance**: `ComputeDistance(InnerIdType id)`
- **Batch distance**: `ComputeDistanceBatch(const InnerIdType* ids, int count, float* distances)`
- **SIMD optimization**: Implementations use AVX512/AVX2/SSE instructions

Distance computation is used in:
- Graph search traversal: [src/algorithm/hgraph.cpp:505-508]()
- Reordering candidates: [src/algorithm/hgraph.cpp:394-396]()
- Brute force scanning: [src/algorithm/brute_force.cpp:196-230]()

**Sources:** [src/algorithm/hgraph.cpp:505-508](), [src/algorithm/brute_force.cpp:196-230]()

---

## Usage Patterns Across Index Types

### HGraph: Two-Tier Storage

```mermaid
graph TB
    subgraph "HGraph Vector Storage"
        BuildData["Build Dataset<br/>FP32 vectors"]
        
        Train1["Train basic_flatten_codes_<br/>(e.g., SQ8)"]
        Train2["Train high_precise_codes_<br/>(e.g., FP32)"]
        
        Insert1["BatchInsertVector<br/>→ basic_flatten_codes_"]
        Insert2["BatchInsertVector<br/>→ high_precise_codes_"]
        
        Search["Search Phase"]
        Approx["Approximate search<br/>using basic_flatten_codes_"]
        Rerank["Rerank candidates<br/>using high_precise_codes_"]
    end
    
    BuildData --> Train1
    BuildData --> Train2
    Train1 --> Insert1
    Train2 --> Insert2
    
    Search --> Approx
    Approx -->|"if use_reorder_"| Rerank
```

**Diagram: HGraph's dual FlattenInterface usage pattern**

Configuration example from tests:
```json
{
  "base_quantization_type": "sq8",
  "use_reorder": true,
  "precise_quantization_type": "fp32"
}
```

**Sources:** [src/algorithm/hgraph.cpp:60-65](), [src/algorithm/hgraph.cpp:106-112](), [src/algorithm/hgraph.cpp:394-396]()

### IVF: Bucket-Based Storage

IVF uses FlattenInterface within buckets:
- Vectors are partitioned into buckets by clustering
- Each bucket stores vectors using the same FlattenInterface implementation
- Optional reorder codes stored separately: [src/algorithm/ivf.cpp:258-262]()

Bucket codes managed by `BucketInterface`:
- Vector insertion per bucket: [src/algorithm/ivf.cpp:411-412]()
- Location tracking: [src/algorithm/ivf.cpp:413-418]()

**Sources:** [src/algorithm/ivf.cpp:245-262](), [src/algorithm/ivf.cpp:411-418]()

### BruteForce: Single FlattenInterface

BruteForce uses one FlattenInterface for all vectors:
- Simple sequential storage: [src/algorithm/brute_force.cpp:40]()
- Direct insertion: [src/algorithm/brute_force.cpp:101]()
- Full scan search: [src/algorithm/brute_force.cpp:196-230]()

**Sources:** [src/algorithm/brute_force.cpp:40](), [src/algorithm/brute_force.cpp:101]()

---

## Quantization Schemes Comparison

| Scheme | Bytes/Dim | Training Required | Accuracy | Use Case |
|--------|-----------|-------------------|----------|----------|
| FP32 | 4 | No | 100% | Baseline, ground truth |
| FP16 | 2 | No | ~99% | High accuracy with 2x compression |
| BF16 | 2 | No | ~98% | Alternative to FP16 |
| SQ8 | 1 | Yes | 95-98% | Balanced compression/accuracy |
| SQ4_uniform | 0.5 | Yes | 90-95% | Aggressive compression |
| PQ | Variable | Yes | 85-95% | High compression, tunable |
| RaBitQ | <0.5 | Yes | 70-90% | Maximum compression |

**Recall comparisons from tests:**
- FP32: 0.99 recall ([tests/test_hgraph.cpp:98]())
- FP16/BF16: 0.98 recall ([tests/test_hgraph.cpp:99-100]())
- SQ8: 0.95 recall ([tests/test_hgraph.cpp:101]())
- PQ with FP32 reorder: 0.95 recall ([tests/test_hgraph.cpp:104]())
- RaBitQ with FP32 reorder: 0.3 recall ([tests/test_hgraph.cpp:103]())

**Sources:** [tests/test_hgraph.cpp:97-109](), [tests/test_ivf.cpp:84-92]()

---

## Memory Management

### Code Size Calculation

Each FlattenInterface implementation has a `code_size_` indicating bytes per vector:

```cpp
uint32_t code_size_ = calculate_based_on_quantization(dim, quantization_type)
```

HGraph uses code size to determine block allocation:
- Block size calculation: [src/algorithm/hgraph.cpp:72-86]()
- Resize strategy: [src/algorithm/hgraph.cpp:86-88]()

### In-Memory vs Disk-Based Storage

FlattenInterface supports different I/O backends:

```cpp
bool InMemory() const
```

Storage options configured via `io_params`:
- `"block_memory_io"` - Memory-resident with block allocation
- `"aio"` - Asynchronous disk I/O for large datasets
- `"memory_io"` - Simple memory storage

**Sources:** [src/algorithm/hgraph.cpp:72-86](), [src/algorithm/hgraph.cpp:444-446]()

### Memory Estimation

Indexes estimate memory usage based on FlattenInterface code size:

```cpp
uint64_t EstimateMemory(uint64_t num_elements) const {
    return basic_flatten_codes_->code_size_ * num_elements + ...
}
```

Memory estimation in HGraph: [src/algorithm/hgraph.cpp:432-478]()

**Sources:** [src/algorithm/hgraph.cpp:432-478](), [src/algorithm/brute_force.cpp:50-53]()

---

## Serialization and Deserialization

### Serialization Flow

FlattenInterface instances serialize their state including:
1. Quantization parameters (scales, offsets, codebooks)
2. Encoded vector data
3. Metadata (dimensions, code size, metric type)

```mermaid
graph LR
    subgraph "Index Serialization"
        IndexSerialize["Index::Serialize()"]
        
        BasicCodes["basic_flatten_codes_<br/>->Serialize(writer)"]
        PreciseCodes["high_precise_codes_<br/>->Serialize(writer)"]
        
        Footer["Footer with metadata"]
    end
    
    IndexSerialize --> BasicCodes
    IndexSerialize --> PreciseCodes
    BasicCodes --> Footer
    PreciseCodes --> Footer
```

**Diagram: FlattenInterface serialization within index serialization flow**

HGraph serialization order:
1. Label table: [src/algorithm/hgraph.cpp:801]()
2. Basic flatten codes: [src/algorithm/hgraph.cpp:802]()
3. Bottom graph: [src/algorithm/hgraph.cpp:803]()
4. High precise codes (if reorder): [src/algorithm/hgraph.cpp:804-806]()
5. Route graphs: [src/algorithm/hgraph.cpp:807-809]()

**Sources:** [src/algorithm/hgraph.cpp:776-828](), [src/algorithm/hgraph.cpp:801-806]()

### Deserialization

Deserialization reconstructs FlattenInterface instances:
- Basic codes: [src/algorithm/hgraph.cpp:840]() (old format), [src/algorithm/hgraph.cpp:873]() (new format)
- Precise codes: [src/algorithm/hgraph.cpp:842-844]() (old format), [src/algorithm/hgraph.cpp:875-877]() (new format)

**Sources:** [src/algorithm/hgraph.cpp:830-908]()

---

## Parameter Configuration

### Common Parameters

FlattenInterface parameters are typically nested within index parameters:

```json
{
  "dim": 128,
  "metric_type": "l2",
  "index_param": {
    "base_quantization_type": "sq8",
    "base_pq_dim": 64,
    "use_reorder": true,
    "precise_quantization_type": "fp32",
    "precise_io_type": "block_memory_io"
  }
}
```

### HGraph Parameter Mapping

HGraph configuration from tests:
- Base quantization: [tests/test_hgraph.cpp:147-149]()
- PQ dimension: [tests/test_hgraph.cpp:152]()
- Precise quantization: [tests/test_hgraph.cpp:153]()
- I/O configuration: [tests/test_hgraph.cpp:154]()

**Sources:** [tests/test_hgraph.cpp:136-250]()

### IVF Parameter Mapping

IVF bucket codes configuration: [src/algorithm/ivf.cpp:93-99]()
IVF precise codes for reordering: [src/algorithm/ivf.cpp:117-124]()

**Sources:** [src/algorithm/ivf.cpp:89-238]()

---

## Runtime Parameters

### SIMD Optimization Settings

FlattenInterface implementations accept runtime parameters:

```cpp
void SetRuntimeParameters(const UnorderedMap<std::string, float>& params)
```

Example from HGraph:
```cpp
default_param.insert({PREFETCH_DEPTH_CODE, (code_size_ + 63.0) / 64.0});
basic_flatten_codes_->SetRuntimeParameters(default_param);
```

This configures prefetch depth for SIMD operations based on code size.

**Sources:** [src/algorithm/hgraph.cpp:95-98]()

---

## Integration with SIMD

FlattenInterface implementations leverage SIMD for distance computation:

```mermaid
graph TB
    subgraph "Distance Computation Pipeline"
        Query["Query Vector<br/>(FP32)"]
        
        Quantize["Quantize query<br/>(if needed)"]
        
        SIMD["SIMD Distance Kernel<br/>AVX512/AVX2/SSE"]
        
        Batch["Batch processing<br/>Multiple candidates"]
        
        Results["Distance results"]
    end
    
    Query --> Quantize
    Quantize --> SIMD
    SIMD --> Batch
    Batch --> Results
```

**Diagram: SIMD integration in FlattenInterface distance computation**

SIMD usage is transparent to index implementations - the FlattenInterface abstracts the SIMD details while providing optimized computation.

**Sources:** [src/algorithm/hgraph.cpp:505-508]()

---

## Summary of Key Files

| File | Purpose |
|------|---------|
| `src/datacell/flatten_interface.h` | FlattenInterface abstract base class |
| `src/datacell/flatten_datacell.cpp` | Concrete implementations (FP32, SQ8, etc.) |
| `src/algorithm/hgraph.cpp` | Primary usage example with dual codes |
| `src/algorithm/ivf.cpp` | Bucket-based usage pattern |
| `src/algorithm/brute_force.cpp` | Simple single-code usage |
| `tests/test_hgraph.cpp` | Quantization scheme testing |

**Sources:** [src/algorithm/hgraph.cpp:1-934](), [src/algorithm/ivf.cpp:1-747](), [src/algorithm/brute_force.cpp:1-400]()

---

# Page: Graph Structures

# Graph Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cpp/107_index_pyramid.cpp](examples/cpp/107_index_pyramid.cpp)
- [include/vsag/index.h](include/vsag/index.h)
- [include/vsag/index_features.h](include/vsag/index_features.h)
- [src/algorithm/hgraph.cpp](src/algorithm/hgraph.cpp)
- [src/algorithm/hgraph.h](src/algorithm/hgraph.h)
- [src/algorithm/hnswlib/algorithm_interface.h](src/algorithm/hnswlib/algorithm_interface.h)
- [src/algorithm/hnswlib/hnswalg.cpp](src/algorithm/hnswlib/hnswalg.cpp)
- [src/algorithm/hnswlib/hnswalg.h](src/algorithm/hnswlib/hnswalg.h)
- [src/algorithm/hnswlib/hnswalg_static.h](src/algorithm/hnswlib/hnswalg_static.h)
- [src/algorithm/inner_index_interface.cpp](src/algorithm/inner_index_interface.cpp)
- [src/algorithm/inner_index_interface.h](src/algorithm/inner_index_interface.h)
- [src/algorithm/pyramid.cpp](src/algorithm/pyramid.cpp)
- [src/algorithm/pyramid.h](src/algorithm/pyramid.h)
- [src/algorithm/pyramid_zparameters.cpp](src/algorithm/pyramid_zparameters.cpp)
- [src/algorithm/pyramid_zparameters.h](src/algorithm/pyramid_zparameters.h)
- [src/algorithm/pyramid_zparameters_test.cpp](src/algorithm/pyramid_zparameters_test.cpp)
- [src/index/hnsw.cpp](src/index/hnsw.cpp)
- [src/index/hnsw.h](src/index/hnsw.h)
- [src/index/hnsw_test.cpp](src/index/hnsw_test.cpp)
- [src/index/index_impl.h](src/index/index_impl.h)
- [tests/test_hgraph.cpp](tests/test_hgraph.cpp)
- [tests/test_index.cpp](tests/test_index.cpp)
- [tests/test_index.h](tests/test_index.h)
- [tests/test_index_old.cpp](tests/test_index_old.cpp)
- [tests/test_pyramid.cpp](tests/test_pyramid.cpp)

</details>



## Purpose and Scope

This document explains the graph abstractions used throughout vsag for approximate nearest neighbor (ANN) search. Graph structures form the core navigation mechanism for most index algorithms in vsag, enabling efficient traversal from entry points to nearest neighbors.

**Related pages:** For vector data storage patterns, see [Vector Storage and I/O](#3.1). For quantization of vectors stored alongside graphs, see [Quantization and Compression](#3.3). For index algorithm implementations, see [Index Algorithms](#2).

---

## GraphInterface Abstraction

The `GraphInterface` class provides a unified abstraction for graph-based index structures. All graph implementations in vsag inherit from this interface, enabling different index algorithms to work with various graph storage strategies.

### Core Interface Design

```mermaid
graph TB
    GI["GraphInterface<br/>(Abstract Base)"]
    
    SGD["SparseGraphDataCell<br/>(Sparse/Hierarchical)"]
    FGD["FlattenGraphDataCell<br/>(Flat Storage)"]
    
    HG["HGraph<br/>route_graphs_<br/>bottom_graph_"]
    HN["HNSW<br/>link_lists_<br/>linklistsizeint"]
    PY["Pyramid<br/>IndexNode::graph_"]
    
    GI --> SGD
    GI --> FGD
    
    SGD --> HG
    FGD --> HG
    SGD --> PY
    FGD --> HN
    
    GI -.provides.-> GetNeighbors
    GI -.provides.-> SetNeighbors
    GI -.provides.-> MaximumDegree
    GI -.provides.-> TotalCount
    
    style GI fill:#f9f9f9
    style SGD fill:#f9f9f9
    style FGD fill:#f9f9f9
```

**Core GraphInterface Methods:**

| Method | Purpose | Returns |
|--------|---------|---------|
| `GetNeighbors(InnerIdType)` | Retrieve neighbor list for a node | `const InnerIdType*` |
| `SetNeighbors(InnerIdType, InnerIdType*, size_t)` | Update neighbor connections | `void` |
| `MaximumDegree()` | Maximum edges per node | `size_t` |
| `TotalCount()` | Number of nodes in graph | `InnerIdType` |
| `Resize(uint64_t)` | Allocate space for nodes | `bool` |

Sources: [src/datacell/graph_interface.h](), [src/algorithm/hgraph.h:68-69]()

---

## Graph Storage Implementations

### SparseGraphDataCell

`SparseGraphDataCell` is the primary implementation for hierarchical and sparse graph structures. It stores neighbor connections using a cell-based format optimized for dynamic graphs.

```mermaid
graph LR
    subgraph "SparseGraphDataCell Memory Layout"
        Cell0["Cell 0<br/>[degree|neighbor0|neighbor1|...]"]
        Cell1["Cell 1<br/>[degree|neighbor0|neighbor1|...]"]
        CellN["Cell N<br/>[degree|neighbor0|neighbor1|...]"]
    end
    
    subgraph "Per-Cell Structure"
        Deg["uint32_t degree"]
        N0["InnerIdType neighbors[0]"]
        N1["InnerIdType neighbors[1]"]
        Nk["InnerIdType neighbors[k]"]
        
        Deg --> N0
        N0 --> N1
        N1 --> Nk
    end
```

**Key Characteristics:**
- **Variable-length storage:** Each node stores exactly `degree + 1` values (degree count + neighbor IDs)
- **Sparse allocation:** Memory allocated only for active nodes
- **Used by:** HGraph route graphs, Pyramid IndexNode graphs
- **Parameters:** `maximum_degree_`, `init_max_capacity_`

Sources: [src/datacell/sparse_graph_datacell.h](), [src/algorithm/hgraph.cpp:947-949]()

### FlattenGraphDataCell

For dense, flat graph structures, `FlattenGraphDataCell` uses fixed-size allocations per node:

**Memory Layout:**
```
Node 0: [neighbor_0][neighbor_1]...[neighbor_MaxDegree-1]
Node 1: [neighbor_0][neighbor_1]...[neighbor_MaxDegree-1]
...
```

- **Fixed-size storage:** Each node reserves `MaximumDegree * sizeof(InnerIdType)` bytes
- **Dense access patterns:** Better cache locality for graphs with uniform degree
- **Used by:** HNSW level-0 and higher-level layers

Sources: [src/datacell/flatten_graph_datacell.h]()

---

## Graph Usage in Index Algorithms

### HGraph: Hierarchical Multi-Layer Graphs

HGraph maintains a **hierarchical graph structure** with multiple route graphs and one bottom graph.

#### HGraph Multi-Layer Architecture

```mermaid
graph TB
    EP["Entry Point<br/>entry_point_id_"]
    
    subgraph "Route Graphs (Sparse)"
        RG2["route_graphs_[2]<br/>SparseGraphDataCell<br/>Max Degree: M/2"]
        RG1["route_graphs_[1]<br/>SparseGraphDataCell<br/>Max Degree: M/2"]
        RG0["route_graphs_[0]<br/>SparseGraphDataCell<br/>Max Degree: M/2"]
    end
    
    BG["bottom_graph_<br/>SparseGraphDataCell<br/>Max Degree: M"]
    
    EP --> RG2
    RG2 --> RG1
    RG1 --> RG0
    RG0 --> BG
    
    BG --> Data["All Data Points<br/>total_count_ vectors"]
    
    RG2 -.subset.-> RG1
    RG1 -.subset.-> RG0
    RG0 -.subset.-> BG
```

**Layer Selection Logic:**
- Nodes are assigned to route graph layers based on `get_random_level()` using exponential distribution
- Higher layers contain fewer nodes (controlled by `mult_` parameter)
- Bottom graph contains all vectors

Sources: [src/algorithm/hgraph.h:337-338](), [src/algorithm/hgraph.cpp:617-628]()

#### Graph Building Strategies

HGraph supports two graph construction methods:

**1. NSW (Navigable Small World) - Incremental**
```mermaid
graph LR
    AddPoint["add_one_point()"] --> CheckLevel["get_random_level()"]
    CheckLevel --> UpdateRoute["Update route_graphs_[level]"]
    UpdateRoute --> UpdateBottom["Update bottom_graph_"]
    UpdateBottom --> Connect["Connect neighbors<br/>via greedy search"]
```

**2. ODescent - Batch**
```mermaid
graph LR
    Build["build_by_odescent()"] --> InsertAll["Insert all vectors<br/>to basic_flatten_codes_"]
    InsertAll --> AssignLevels["Assign levels<br/>route_graph_ids"]
    AssignLevels --> BuildBottom["ODescent::Build()<br/>on bottom_graph_"]
    BuildBottom --> BuildRoute["ODescent::Build()<br/>on each route_graph_"]
```

Sources: [src/algorithm/hgraph.cpp:121-129](), [src/algorithm/hgraph.cpp:591-648]()

#### Neighbor Management

Neighbors are managed through `GraphInterface` with locking via `PointsMutex`:

```cpp
// From hgraph.cpp
neighbors_mutex_ = std::make_shared<PointsMutex>(0, common_param.allocator_.get());

// Graph operations require locking specific nodes
vsag::LockGuard lock(neighbors_mutex_, inner_id);
```

Sources: [src/algorithm/hgraph.cpp:59](), [src/utils/lock_strategy.h]()

---

### HNSW: Link Lists with Hierarchical Layers

HNSW uses a different graph structure based on **link lists** rather than the GraphInterface abstraction.

#### HNSW Graph Storage

```mermaid
graph TB
    subgraph "HNSW Node Structure"
        L0["Level 0 (All Nodes)<br/>data_level0_memory_<br/>size_links_level0_"]
        L1["Level 1 Links<br/>link_lists_[node][level]"]
        L2["Level 2 Links<br/>link_lists_[node][level]"]
        Ln["Level N Links<br/>link_lists_[node][level]"]
    end
    
    subgraph "Link List Format"
        LS["linklistsizeint<br/>(neighbor count)"]
        NB0["InnerIdType neighbors[0]"]
        NB1["InnerIdType neighbors[1]"]
        NBm["InnerIdType neighbors[M-1]"]
        
        LS --> NB0
        NB0 --> NB1
        NB1 --> NBm
    end
    
    L0 --> LS
    L1 --> LS
```

**Key Data Structures:**

| Structure | Purpose | Location |
|-----------|---------|----------|
| `data_level0_memory_` | Block-based storage for level-0 graph + vector data | [src/algorithm/hnswlib/hnswalg.h:101]() |
| `link_lists_` | Pointer array to higher-level link lists | [src/algorithm/hnswlib/hnswalg.h:102]() |
| `element_levels_` | Per-node level assignment | [src/algorithm/hnswlib/hnswalg.h:103]() |
| `linklistsizeint` | Unsigned int storing neighbor count | [src/algorithm/hnswlib/hnswalg.h:49]() |

Sources: [src/algorithm/hnswlib/hnswalg.h:62-149](), [src/algorithm/hnswlib/hnswalg.cpp:28-79]()

#### Reversed Edges

HNSW optionally maintains **reversed edge information** for bidirectional navigation:

```cpp
// Reversed edge storage
reverselinklist** reversed_level0_link_list_;
UnorderedMap<int, reverselinklist>** reversed_link_lists_;

// reverselinklist is UnorderedSet<uint32_t>
using reverselinklist = vsag::UnorderedSet<uint32_t>;
```

When `use_reversed_edges_` is enabled:
- Forward edge `A -> B` also records reverse edge `B -> A`
- Used for graph validation and update operations
- Increases memory overhead but enables bidirectional queries

Sources: [src/algorithm/hnswlib/hnswalg.h:106-107](), [src/algorithm/hnswlib/hnswalg.h:50]()

#### Conjugate Graph Enhancement

HNSW supports a **conjugate graph** for improved recall:

```mermaid
graph LR
    Search["searchKnn()"] --> Base["Base HNSW Search<br/>Returns top-k candidates"]
    Base --> Check{"use_conjugate_graph_<br/>&& params.use_conjugate_graph_search"}
    Check -->|Yes| Enhance["conjugate_graph_->EnhanceResult()<br/>Refine results using conjugate edges"]
    Check -->|No| Return["Return Results"]
    Enhance --> Return
```

The `ConjugateGraph` maintains additional edges to improve search quality at the cost of memory.

Sources: [src/index/hnsw.cpp:343-356](), [src/impl/conjugate_graph.h]()

---

### Pyramid: Status-Based Graph Construction

Pyramid uses a **hierarchical tree structure** where each `IndexNode` may contain a graph based on its status.

#### IndexNode States

```mermaid
stateDiagram-v2
    [*] --> NO_INDEX: Node created<br/>ids_ empty
    NO_INDEX --> FLAT: ids_.size() > 0<br/>< index_min_size_
    NO_INDEX --> GRAPH: ids_.size() >= index_min_size_
    FLAT --> GRAPH: Node grows<br/>triggers indexing
    
    note right of FLAT
        Status::FLAT
        Vector<InnerIdType> ids_
        No graph structure
    end note
    
    note right of GRAPH
        Status::GRAPH
        GraphInterfacePtr graph_
        InnerIdType entry_point_
    end note
```

**IndexNode Structure:**

```cpp
class IndexNode {
public:
    enum class Status { NO_INDEX = 0, GRAPH = 1, FLAT = 2 };
    
    GraphInterfacePtr graph_{nullptr};          // Only allocated if Status::GRAPH
    InnerIdType entry_point_{0};
    Vector<InnerIdType> ids_;                    // Used in Status::FLAT
    Status status_{Status::NO_INDEX};
    
    UnorderedMap<std::string, std::shared_ptr<IndexNode>> children_;
};
```

Sources: [src/algorithm/pyramid.h:42-87](), [src/algorithm/pyramid.cpp:41-67]()

#### Pyramid Graph Building

```mermaid
graph TB
    Build["IndexNode::Build(ODescent&)"] --> CheckIDs{"ids_.empty()?"}
    CheckIDs -->|No| Init["Init()<br/>Determine status"]
    CheckIDs -->|Yes| SkipNode["Skip this node"]
    
    Init --> CheckStatus{"status_"}
    CheckStatus -->|GRAPH| BuildGraph["ODescent::Build(ids_)<br/>ODescent::SaveGraph(graph_)"]
    CheckStatus -->|FLAT| KeepFlat["Keep as flat list"]
    
    BuildGraph --> ClearIDs["Vector<InnerIdType>().swap(ids_)"]
    ClearIDs --> Children["Recursively build children_"]
    KeepFlat --> Children
    SkipNode --> Children
```

**Init() Logic:**
- If `ids_.size() < index_min_size_`: Status remains `FLAT`
- If `ids_.size() >= index_min_size_` and `no_build_levels` doesn't include current level: Status becomes `GRAPH`
- Allocates `SparseGraphDataCell` for `graph_`

Sources: [src/algorithm/pyramid.cpp:52-67](), [src/algorithm/pyramid.cpp:130-158]()

---

## Graph Navigation and Search

### Search Flow in HGraph

```mermaid
sequenceDiagram
    participant Query
    participant RouteGraph as route_graphs_[i]
    participant BottomGraph as bottom_graph_
    participant Searcher as BasicSearcher
    
    Query->>RouteGraph: search_one_graph()<br/>Start at entry_point_id_
    RouteGraph->>Searcher: Search(graph, flatten, visited_list)
    Searcher->>RouteGraph: Greedy navigation<br/>GetNeighbors()
    RouteGraph-->>Query: Return closest node
    
    Query->>Query: Descend to next layer<br/>Update entry point
    
    Query->>BottomGraph: search_one_graph()<br/>ef_search candidates
    BottomGraph->>Searcher: Search(graph, flatten, visited_list)
    Searcher->>BottomGraph: Explore neighbors<br/>Expand candidate set
    BottomGraph-->>Query: Return top-k results
```

**Search Process:**
1. **Route graph traversal:** Start at `entry_point_id_`, greedily descend through route graphs from highest to lowest
2. **Bottom graph exploration:** Expand search with `ef_search` parameter to explore broader neighborhood
3. **Visited list:** Maintain `VisitedListPool` to avoid revisiting nodes

Sources: [src/algorithm/hgraph.cpp:829-843](), [src/algorithm/hgraph.cpp:846-857](), [src/impl/searcher/basic_searcher.h]()

### HNSW Search with Link Lists

```mermaid
graph LR
    Start["Entry Point<br/>enterpoint_node_"] --> TopLevel["Search Top Level<br/>searchBaseLayer()"]
    TopLevel --> GetLinks["getLinklistAtLevel(node, level)"]
    GetLinks --> ReadSize["getListCount(linklist)"]
    ReadSize --> Iterate["For each neighbor:<br/>data[1..size]"]
    Iterate --> Compute["fstdistfunc_()<br/>Compute distance"]
    Compute --> Update["Update candidate set"]
    Update --> Descend{"More levels?"}
    Descend -->|Yes| NextLevel["Move to level-1"]
    Descend -->|No| Return["Return k-NN"]
    NextLevel --> GetLinks
```

**Link List Access:**
```cpp
// Get link list at specific level
linklistsizeint* ll_cur = getLinklistAtLevel(internal_id, level);

// Read neighbor count
size_t size = getListCount(ll_cur);

// Access neighbors
InnerIdType* neighbors = (InnerIdType*)(ll_cur + 1);
```

Sources: [src/algorithm/hnswlib/hnswalg.cpp:418-493](), [src/algorithm/hnswlib/hnswalg.h:276-309]()

---

## Memory Management

### Graph Memory Allocation

Different graph implementations use different memory strategies:

**SparseGraphDataCell:**
- Uses `BasicIO` abstraction (typically `MemoryBlockIO`)
- Allocates blocks on-demand as graph grows
- Variable-size cells: `(degree + 1) * sizeof(InnerIdType)`

**HNSW Link Lists:**
- Level-0: `BlockManager` with `block_size_limit` (default 128MB)
- Higher levels: Direct allocator allocation via `allocator_->Allocate()`
- Fixed-size per level: `maxM_ * sizeof(InnerIdType) + sizeof(linklistsizeint)`

**Memory Estimation (HGraph):**
```cpp
uint64_t EstimateMemory(uint64_t num_elements) const {
    // Bottom graph memory
    auto bottom_graph_memory = 
        (bottom_graph_->maximum_degree_ + 1) * sizeof(InnerIdType) * element_count;
    
    // Sparse route graphs memory (exponential decay)
    auto sparse_graph_memory = (mult_ * 0.05 * element_count) *
        sizeof(InnerIdType) * (bottom_graph_->maximum_degree_ / 2 + 1);
    
    return estimate_memory;
}
```

Sources: [src/algorithm/hgraph.cpp:897-943](), [src/algorithm/hnswlib/hnswalg.cpp:137-154]()

### Concurrent Access

Graphs use multiple locking strategies for thread safety:

| Lock Type | Scope | Purpose |
|-----------|-------|---------|
| `global_mutex_` | Index-wide | Protects structural changes |
| `neighbors_mutex_` (PointsMutex) | Per-node array | Fine-grained neighbor updates |
| `resize_mutex_` | HNSW-specific | Protects memory reallocation |
| `points_locks_` | HNSW per-node | Link list modifications |

```cpp
// HGraph fine-grained locking
vsag::LockGuard lock(neighbors_mutex_, inner_id);
bottom_graph_->SetNeighbors(inner_id, new_neighbors, count);

// HNSW point-specific locking  
vsag::LockGuard lock(points_locks_, internal_id);
setListCount(ll_cur, new_neighbor_count);
```

Sources: [src/algorithm/hgraph.h:363-365](), [src/algorithm/hnswlib/hnswalg.h:82-89](), [src/utils/lock_strategy.h]()

---

## Graph Serialization

### SparseGraphDataCell Serialization

```mermaid
graph LR
    Serialize["Serialize()"] --> WriteSize["Write total_count_"]
    WriteSize --> WriteParam["Write max_capacity_<br/>maximum_degree_"]
    WriteParam --> WriteCells["For each node:<br/>Write [degree|neighbors...]"]
    WriteCells --> WriteIO["Serialize BasicIO"]
    
    Deserialize["Deserialize()"] --> ReadSize["Read total_count_"]
    ReadSize --> ReadParam["Read max_capacity_<br/>maximum_degree_"]
    ReadParam --> ReadCells["For each node:<br/>Read [degree|neighbors...]"]
    ReadCells --> ReadIO["Deserialize BasicIO"]
```

**Format:**
1. `uint64_t total_count_`
2. `InnerIdType max_capacity_`
3. `size_t maximum_degree_`
4. For each node: `[uint32_t degree][InnerIdType neighbor_0]...[InnerIdType neighbor_n]`
5. Underlying `BasicIO` state

Sources: [src/datacell/sparse_graph_datacell.cpp]()

### HNSW Link List Serialization

HNSW serializes:
1. Global metadata: `max_elements_`, `cur_element_count_`, `M_`, `maxM_`, `ef_construction_`
2. Per-node data: `element_levels_[i]`, link lists at each level
3. Label lookup table: `label_lookup_`
4. Optional: reversed edges, conjugate graph

Sources: [src/index/hnsw.cpp:511-579]()

---

## Summary: Graph Types by Index

| Index | Graph Implementation | Layers | Max Degree | Building Method |
|-------|---------------------|--------|------------|-----------------|
| **HGraph** | `SparseGraphDataCell` | Multi-layer route + bottom | 64 (bottom), 32 (route) | NSW or ODescent |
| **HNSW** | Custom link lists (`linklistsizeint`) | Hierarchical (exponential) | M=16 (default), 2M (level-0) | Greedy insertion |
| **Pyramid** | `SparseGraphDataCell` (status-based) | Tree-structured | 32 (default) | ODescent per node |

**Key Differences:**
- **HGraph:** Explicit multi-layer with route graphs for fast routing to bottom layer
- **HNSW:** Integrated link lists with data storage, exponential layer assignment
- **Pyramid:** Conditional graph construction based on node size, tree-based partitioning

Sources: [src/algorithm/hgraph.h](), [src/algorithm/hnswlib/hnswalg.h](), [src/algorithm/pyramid.h]()

---

# Page: Quantization and Compression

# Quantization and Compression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/quantization/computer.h](src/quantization/computer.h)
- [src/quantization/fp32_quantizer.h](src/quantization/fp32_quantizer.h)
- [src/quantization/fp32_quantizer_test.cpp](src/quantization/fp32_quantizer_test.cpp)
- [src/quantization/quantizer.h](src/quantization/quantizer.h)
- [src/quantization/quantizer_test.h](src/quantization/quantizer_test.h)

</details>



## Purpose and Scope

This document details the quantization and compression subsystem in vsag, which provides memory-efficient vector storage through various encoding schemes. The quantization layer sits between index algorithms and vector storage, enabling configurable trade-offs between memory usage, search speed, and accuracy.

For information about how quantization is configured through parameters, see [Parameters and Configuration](#6.4). For details on how indexes use quantization, see specific index documentation: [HGraph](#2.1), [IVF](#2.3).

Sources: [src/quantization/quantizer.h:1-293]()

## System Architecture

The quantization system uses a template-based CRTP (Curiously Recurring Template Pattern) design that provides compile-time polymorphism while maintaining zero runtime overhead. The system consists of three main components: the `Quantizer` template base class, specific quantizer implementations (FP32, SQ8, SQ4, PQ, RaBitQ), and the `Computer` class for query processing.

```mermaid
graph TB
    subgraph "Template Base"
        Quantizer["Quantizer&lt;QuantT&gt;<br/>CRTP Base Template"]
    end
    
    subgraph "Quantizer Implementations"
        FP32["FP32Quantizer&lt;metric&gt;<br/>32-bit Float (No Compression)"]
        SQ8["SQ8Quantizer&lt;metric&gt;<br/>8-bit Scalar Quantization"]
        SQ4["SQ4Quantizer&lt;metric&gt;<br/>4-bit Scalar Quantization"]
        PQ["ProductQuantizer&lt;metric&gt;<br/>Product Quantization"]
        RaBitQ["RaBitQuantizer&lt;metric&gt;<br/>Binary + Residual"]
        FP16["FP16Quantizer&lt;metric&gt;<br/>16-bit Half Precision"]
    end
    
    subgraph "Query Processing"
        Computer["Computer&lt;QuantT&gt;<br/>Query Handler"]
        ComputerInterface["ComputerInterface<br/>Base Interface"]
    end
    
    subgraph "Index Usage"
        HGraph["HGraph Index"]
        IVF["IVF Index"]
        FlattenInterface["FlattenInterface"]
    end
    
    Quantizer --> FP32
    Quantizer --> SQ8
    Quantizer --> SQ4
    Quantizer --> PQ
    Quantizer --> RaBitQ
    Quantizer --> FP16
    
    FP32 -.creates.-> Computer
    SQ8 -.creates.-> Computer
    PQ -.creates.-> Computer
    
    Computer --> ComputerInterface
    
    FlattenInterface --> Quantizer
    HGraph --> FlattenInterface
    IVF --> FlattenInterface
    
    style Quantizer fill:#f9f9f9
    style Computer fill:#f9f9f9
```

**Diagram: Quantization System Architecture** - Shows the CRTP template hierarchy, quantizer implementations, and integration points with index algorithms.

Sources: [src/quantization/quantizer.h:35-293](), [src/quantization/computer.h:38-82](), [src/quantization/fp32_quantizer.h:25-91]()

## Quantizer Template Class

The `Quantizer<QuantT>` template class defines the interface for all quantization schemes. It uses the CRTP pattern where `QuantT` is the derived implementation type. This design eliminates virtual function call overhead while providing a uniform interface.

### Key Responsibilities

| Operation | Purpose | Methods |
|-----------|---------|---------|
| Training | Learn encoding parameters from data | `Train()`, `ReTrain()` |
| Encoding | Compress vectors to codes | `EncodeOne()`, `EncodeBatch()` |
| Decoding | Reconstruct vectors from codes | `DecodeOne()`, `DecodeBatch()` |
| Distance | Compute distances between codes | `Compute()`, `ComputeDist()` |
| Persistence | Save/load quantizer state | `Serialize()`, `Deserialize()` |

### Template Structure

```mermaid
graph LR
    subgraph "CRTP Pattern"
        Base["Quantizer&lt;QuantT&gt;"]
        Derived["QuantT (e.g., SQ8Quantizer)"]
    end
    
    subgraph "Public Interface"
        Train["Train(data, count)"]
        Encode["EncodeOne/Batch(data, codes)"]
        Decode["DecodeOne/Batch(codes, data)"]
        Compute["Compute(codes1, codes2)"]
    end
    
    subgraph "Implementation Methods (Impl)"
        TrainImpl["TrainImpl(data, count)"]
        EncodeImpl["EncodeOneImpl(data, codes)"]
        DecodeImpl["DecodeOneImpl(codes, data)"]
        ComputeImpl["ComputeImpl(codes1, codes2)"]
    end
    
    Base --> Derived
    
    Train -.delegates.-> TrainImpl
    Encode -.delegates.-> EncodeImpl
    Decode -.delegates.-> DecodeImpl
    Compute -.delegates.-> ComputeImpl
    
    Derived -.implements.-> TrainImpl
    Derived -.implements.-> EncodeImpl
    Derived -.implements.-> DecodeImpl
    Derived -.implements.-> ComputeImpl
```

**Diagram: CRTP Delegation Pattern** - Shows how public methods delegate to implementation methods through static polymorphism.

The base class holds common state in [src/quantization/quantizer.h:266-274]():
- `dim_`: Vector dimensionality
- `code_size_`: Size of encoded vector in bytes
- `query_code_size_`: Size of query-specific encoding
- `is_trained_`: Whether training has been performed
- `metric_`: Distance metric type (L2SQR, IP, COSINE)
- `allocator_`: Memory allocator reference
- `hold_molds_`: Whether to maintain encoding templates

Sources: [src/quantization/quantizer.h:35-293]()

## Computer Class for Query Processing

The `Computer<QuantT>` class handles query preprocessing and efficient batch distance computation. Each quantizer creates `Computer` instances via `FactoryComputer()`. The computer maintains query-specific state that enables optimized distance calculations.

### Computer Lifecycle

```mermaid
sequenceDiagram
    participant Index as "Index Algorithm"
    participant Quantizer as "Quantizer&lt;QuantT&gt;"
    participant Computer as "Computer&lt;QuantT&gt;"
    participant Codes as "Encoded Vectors"
    
    Index->>Quantizer: FactoryComputer()
    Quantizer->>Computer: new Computer(this, allocator)
    Computer-->>Index: computer instance
    
    Index->>Computer: SetQuery(query_vector)
    Computer->>Quantizer: ProcessQuery(query, *this)
    Note over Quantizer: Store preprocessed query<br/>in computer.buf_
    
    loop For each candidate
        Index->>Computer: ComputeDist(codes, &dist)
        Computer->>Quantizer: ComputeDist(*this, codes, &dist)
        Quantizer-->>Computer: distance value
        Computer-->>Index: distance value
    end
    
    Index->>Computer: ScanBatchDists(count, codes, dists)
    Computer->>Quantizer: ScanBatchDists(*this, count, codes, dists)
    Note over Quantizer: Optimized batch processing
    Quantizer-->>Computer: distance array
    Computer-->>Index: distance array
    
    Index->>Computer: delete (destructor)
    Computer->>Quantizer: ReleaseComputer(*this)
    Note over Quantizer: Free query-specific resources
```

**Diagram: Computer Usage Flow** - Shows how indexes use Computer objects for query processing.

The `Computer` class stores:
- `allocator_`: Memory allocator for temporary buffers
- `quantizer_`: Pointer to parent quantizer
- `buf_`: Buffer for preprocessed query data (implementation-specific)
- `raw_query_`: Copy of original query vector

Sources: [src/quantization/computer.h:38-82](), [src/quantization/quantizer.h:152-180]()

## Quantization Schemes

Each quantization scheme provides a different trade-off between memory usage, computation speed, and accuracy. The following table summarizes the available implementations:

| Quantizer | Code Size | Compression Ratio | Accuracy | Use Case |
|-----------|-----------|-------------------|----------|----------|
| FP32 | `4 × dim` bytes | 1× (baseline) | Exact | Baseline/small datasets |
| FP16 | `2 × dim` bytes | 2× | ~99.9% | High accuracy with 2× savings |
| SQ8 | `dim` bytes | 4× | ~95-98% | Balanced accuracy/memory |
| SQ4 | `dim/2` bytes | 8× | ~90-95% | Aggressive compression |
| PQ | `(dim/subvec_count)` bytes | Variable | ~85-95% | Large-scale datasets |
| RaBitQ | `dim/8 + residual` bytes | ~10-20× | ~90-95% | Maximum compression |

### FP32 Quantizer (Baseline)

`FP32Quantizer<metric>` stores vectors in full 32-bit floating-point precision. It serves as the baseline implementation and for validation/ground truth. No compression is applied.

```mermaid
graph LR
    Input["Input Vector<br/>[f32, f32, ..., f32]<br/>dim elements"]
    
    Encode["EncodeOneImpl<br/>memcpy"]
    
    Codes["Encoded Codes<br/>[f32, f32, ..., f32]<br/>4 × dim bytes"]
    
    Decode["DecodeOneImpl<br/>memcpy"]
    
    Output["Decoded Vector<br/>[f32, f32, ..., f32]<br/>dim elements"]
    
    Input --> Encode
    Encode --> Codes
    Codes --> Decode
    Decode --> Output
```

**Diagram: FP32 Encoding/Decoding** - Direct memory copy with no transformation.

Sources: [src/quantization/fp32_quantizer.h:25-91](), [src/quantization/fp32_quantizer_test.cpp:31-95]()

### SQ8 Quantizer (8-bit Scalar)

`SQ8Quantizer<metric>` quantizes each vector component to 8 bits using learned min/max ranges. During training, it computes the minimum and maximum values across all dimensions, then linearly maps values to the range [0, 255].

**Training**: Computes per-dimension `min_val` and `max_val` from training data.

**Encoding**: For each dimension `d`:
```
normalized = (value[d] - min_val[d]) / (max_val[d] - min_val[d])
code[d] = round(normalized × 255)
```

**Decoding**: For each dimension `d`:
```
normalized = code[d] / 255.0
value[d] = normalized × (max_val[d] - min_val[d]) + min_val[d]
```

Sources: Testing framework at [src/quantization/quantizer_test.h:99-132]()

### SQ4 Quantizer (4-bit Scalar)

`SQ4Quantizer<metric>` further compresses to 4 bits per component (16 possible values). Similar to SQ8 but with reduced precision. Two components are packed into each byte.

**Code Size**: `⌈dim / 2⌉` bytes (two 4-bit values per byte)

Sources: [src/quantization/quantizer_test.h:134-175]()

### Product Quantizer (PQ)

`ProductQuantizer<metric>` divides the vector into subvectors and quantizes each subvector separately using learned codebooks. This enables very high compression ratios.

**Structure**:
1. Split `dim`-dimensional vector into `M` subvectors of size `dim/M`
2. Learn a codebook of `K` centroids for each subvector (typically K=256)
3. Encode each subvector as the index of its nearest centroid (1 byte if K=256)

**Training**: Uses k-means clustering on each subvector space to learn codebooks.

**Encoding**: For each subvector, find nearest centroid and store its index.

**Distance Computation**: Uses precomputed lookup tables for efficient query-to-code distance calculation.

Sources: References in [src/quantization/quantizer_test.h:177-202]()

### RaBitQ Quantizer (Binary + Residual)

`RaBitQuantizer<metric>` uses binary quantization with residual correction. It stores the sign of each component (1 bit) plus a small residual for error correction.

**Encoding**:
1. Compute centroid and subtract from vector
2. Store sign bit for each dimension
3. Optionally store residual magnitude

**Testing**: Verification at [src/quantization/quantizer_test.h:33-97]() checks that sign agreement rate exceeds threshold after encoding/decoding.

Sources: [src/quantization/quantizer_test.h:33-97]()

## Core Operations

### Training Phase

Training learns the encoding parameters from representative data. The `Train()` method is idempotent (only trains once), while `ReTrain()` forces retraining.

```mermaid
graph TB
    Input["Training Data<br/>float* data<br/>count vectors"]
    
    CheckTrained{"is_trained_?"}
    
    TrainImpl["QuantT::TrainImpl(data, count)"]
    
    LearnParams["Learn Encoding Parameters<br/>• FP32: none<br/>• SQ8: min/max per dimension<br/>• PQ: codebooks via k-means<br/>• RaBitQ: centroid"]
    
    SetFlag["is_trained_ = true"]
    
    Done["Ready for Encoding"]
    
    Input --> CheckTrained
    CheckTrained -->|false| TrainImpl
    CheckTrained -->|true| Done
    TrainImpl --> LearnParams
    LearnParams --> SetFlag
    SetFlag --> Done
```

**Diagram: Training Flow** - Shows the one-time training process for learning encoding parameters.

Sources: [src/quantization/quantizer.h:50-69]()

### Encoding and Decoding

Encoding transforms floating-point vectors into compact codes. Batch operations are often optimized with SIMD instructions.

**Single Vector Operations**:
- `EncodeOne(data, codes)`: Encode one `dim`-dimensional vector → `code_size_` bytes [src/quantization/quantizer.h:78-81]()
- `DecodeOne(codes, data)`: Decode `code_size_` bytes → one `dim`-dimensional vector [src/quantization/quantizer.h:103-106]()

**Batch Operations**:
- `EncodeBatch(data, codes, count)`: Encode `count` vectors in one call [src/quantization/quantizer.h:91-94]()
- `DecodeBatch(codes, data, count)`: Decode `count` codes in one call [src/quantization/quantizer.h:116-119]()

Batch operations enable vectorized SIMD processing for better throughput.

Sources: [src/quantization/quantizer.h:78-119]()

### Distance Computation

The quantization system provides multiple distance computation interfaces optimized for different access patterns:

| Method | Use Case | Implementation |
|--------|----------|----------------|
| `Compute(codes1, codes2)` | Compare two codes | Direct code-to-code distance |
| `ComputeDist(computer, codes)` | Single query vs candidate | Uses preprocessed query in Computer |
| `ScanBatchDists(computer, count, codes, dists)` | Query vs many candidates | Optimized batch scanning |
| `ComputeDistsBatch4(...)` | Query vs 4 candidates | SIMD-optimized 4-way computation |

```mermaid
graph TB
    subgraph "Direct Code Comparison"
        Codes1["codes1"]
        Codes2["codes2"]
        Compute["Compute(codes1, codes2)"]
        DirectDist["distance"]
        Codes1 --> Compute
        Codes2 --> Compute
        Compute --> DirectDist
    end
    
    subgraph "Query Processing Pipeline"
        Query["Query Vector"]
        CreateComputer["FactoryComputer()"]
        Computer["Computer&lt;QuantT&gt;"]
        SetQuery["SetQuery(query)"]
        ProcessQuery["ProcessQuery()<br/>Preprocess query"]
        
        Query --> CreateComputer
        CreateComputer --> Computer
        Query --> SetQuery
        SetQuery --> ProcessQuery
        Computer --> ProcessQuery
    end
    
    subgraph "Distance Computation"
        CodesSingle["Single Code"]
        CodesBatch["Batch of Codes"]
        Codes4["4 Codes"]
        
        ComputeDist["ComputeDist(computer, code)"]
        ScanBatch["ScanBatchDists(computer, count, codes)"]
        Batch4["ComputeDistsBatch4(computer, codes×4)"]
        
        DistSingle["single distance"]
        DistArray["distance array"]
        Dist4["4 distances"]
        
        CodesSingle --> ComputeDist
        CodesBatch --> ScanBatch
        Codes4 --> Batch4
        
        ComputeDist --> DistSingle
        ScanBatch --> DistArray
        Batch4 --> Dist4
    end
    
    ProcessQuery -.provides.-> ComputeDist
    ProcessQuery -.provides.-> ScanBatch
    ProcessQuery -.provides.-> Batch4
```

**Diagram: Distance Computation Strategies** - Shows different methods for computing distances based on access patterns.

The `Computer` object maintains preprocessed query state that enables fast distance computation. For example, in inner product metrics, it may store the query normalized or in a SIMD-friendly layout.

Sources: [src/quantization/quantizer.h:129-201](), [src/quantization/computer.h:48-74]()

## Testing and Validation

The quantization system includes comprehensive test utilities to verify correctness, accuracy, and performance. The test framework in [src/quantization/quantizer_test.h:1-426]() provides several validation functions:

### Test Functions

| Test Function | Purpose | Validation Criteria |
|---------------|---------|---------------------|
| `TestQuantizerEncodeDecode` | Round-trip accuracy | Decode error < threshold |
| `TestEncodeDecodeRaBitQ` | RaBitQ sign preservation | Sign agreement rate > 50% |
| `TestComputeCodes` | Code-to-code distance accuracy | Distance error < threshold |
| `TestComputer` | Computer-based distance accuracy | Error rates within bounds |
| `TestInversePair` | Ranking preservation | Inverse pair rate < 50% |
| `TestSerializeAndDeserialize` | Persistence correctness | Round-trip state preservation |

### Accuracy Testing Pattern

```mermaid
graph LR
    Generate["Generate Test Vectors<br/>fixtures::generate_vectors()"]
    
    Train["Train Quantizer<br/>ReTrain(vecs, count)"]
    
    Encode["Encode Vectors<br/>EncodeBatch(vecs, codes, count)"]
    
    Decode["Decode Codes<br/>DecodeBatch(codes, decoded, count)"]
    
    Compare["Compare Original vs Decoded<br/>∑|original[i] - decoded[i]|"]
    
    Verify["REQUIRE(error < threshold)"]
    
    Generate --> Train
    Train --> Encode
    Encode --> Decode
    Decode --> Compare
    Compare --> Verify
```

**Diagram: Encode/Decode Validation Pattern** - Shows the testing flow for verifying quantization accuracy.

Sources: [src/quantization/quantizer_test.h:99-132](), [src/quantization/quantizer_test.h:177-202](), [src/quantization/quantizer_test.h:269-303]()

## Integration with Index Algorithms

Index algorithms use quantization through the `FlattenInterface` abstraction, which provides a uniform API for vector storage regardless of quantization scheme. The integration points are:

```mermaid
graph TB
    subgraph "Index Layer"
        HGraph["HGraph Index"]
        IVF["IVF Index"]
    end
    
    subgraph "Storage Abstraction"
        FlattenInterface["FlattenInterface<br/>Abstract Storage"]
        QuantParam["QuantizationParam<br/>Configuration"]
    end
    
    subgraph "Quantizer Selection"
        Factory["Quantizer Factory"]
        FP32Q["FP32Quantizer"]
        SQ8Q["SQ8Quantizer"]
        PQQ["ProductQuantizer"]
        RaBitQQ["RaBitQuantizer"]
    end
    
    subgraph "Operations"
        Train["Train(data, count)"]
        Add["Add(vector) → code"]
        Get["Get(id) → vector"]
        Search["Search(query) → candidates"]
    end
    
    HGraph --> FlattenInterface
    IVF --> FlattenInterface
    
    FlattenInterface --> QuantParam
    QuantParam --> Factory
    
    Factory -.creates.-> FP32Q
    Factory -.creates.-> SQ8Q
    Factory -.creates.-> PQQ
    Factory -.creates.-> RaBitQQ
    
    FlattenInterface --> Train
    FlattenInterface --> Add
    FlattenInterface --> Get
    FlattenInterface --> Search
```

**Diagram: Index-Quantizer Integration** - Shows how indexes use quantization through FlattenInterface.

### Configuration Parameters

Quantization is configured via JSON parameters under the `FLATTEN_CODES` section:

```json
{
  "flatten_codes": {
    "quantization_type": "sq8",  // "fp32", "sq8", "sq4", "pq", "rabitq"
    "pq_subvector_count": 16,    // For PQ: number of subvectors
    "pq_codebook_size": 256      // For PQ: centroid count per subvector
  }
}
```

The quantization type determines the compression scheme applied to stored vectors. Indexes automatically train the quantizer during the build phase if training data is required.

Sources: Index integration patterns discussed in overall architecture documentation.

## Serialization and Persistence

Quantizers support serialization to enable saving and loading trained models. The serialization format includes:

1. **Header**: Dimension, metric type, code size, training status [src/quantization/quantizer.h:135-140]()
2. **Implementation-specific data**: Encoding parameters (min/max, codebooks, centroids)

### Serialization Flow

```mermaid
sequenceDiagram
    participant Index as "Index Algorithm"
    participant Quantizer as "Quantizer&lt;QuantT&gt;"
    participant Writer as "StreamWriter"
    participant Storage as "BinarySet/File"
    
    Index->>Quantizer: Serialize(writer)
    Quantizer->>Writer: WriteObj(dim_)
    Quantizer->>Writer: WriteObj(metric_)
    Quantizer->>Writer: WriteObj(code_size_)
    Quantizer->>Writer: WriteObj(is_trained_)
    Quantizer->>Quantizer: SerializeImpl(writer)
    Note over Quantizer: Write implementation-specific data<br/>(e.g., min/max for SQ8)
    Quantizer->>Writer: Write encoding params
    Writer->>Storage: Flush to storage
    
    Note over Index,Storage: --- Later: Load ---
    
    Index->>Quantizer: Deserialize(reader)
    Storage->>Writer: Read from storage
    Writer->>Quantizer: ReadObj(dim_)
    Writer->>Quantizer: ReadObj(metric_)
    Writer->>Quantizer: ReadObj(code_size_)
    Writer->>Quantizer: ReadObj(is_trained_)
    Quantizer->>Quantizer: DeserializeImpl(reader)
    Note over Quantizer: Restore encoding parameters
```

**Diagram: Quantizer Serialization Protocol** - Shows the save/load sequence for quantizer state.

The serialization test validates round-trip correctness: [src/quantization/quantizer_test.h:379-425](). After deserialization, the quantizer should produce identical encodings and distance computations.

Sources: [src/quantization/quantizer.h:135-150](), [src/quantization/quantizer_test.h:379-425]()

## Performance Considerations

### Memory vs. Accuracy Trade-offs

The choice of quantization scheme depends on dataset characteristics and requirements:

- **High accuracy requirements (>99% recall)**: Use FP32 or SQ8
- **Memory constrained**: Use SQ4 or PQ with tuned parameters
- **Maximum compression**: Use RaBitQ for 10-20× reduction
- **Large-scale (billions of vectors)**: PQ provides best scalability

### Computational Overhead

| Quantization | Encoding Cost | Decoding Cost | Distance Cost | Notes |
|--------------|---------------|---------------|---------------|-------|
| FP32 | None | None | Baseline | No transformation |
| SQ8 | Low | Low | ~Same as FP32 | Simple linear scaling |
| SQ4 | Low | Medium | ~Same as FP32 | Bit unpacking overhead |
| PQ | High | High | Low with tables | Training expensive, query fast |
| RaBitQ | Medium | Medium | Very low | Bit operations, SIMD-friendly |

### SIMD Optimization

Batch operations (`EncodeBatch`, `ScanBatchDists`) leverage SIMD instructions for improved throughput. The quantization system automatically uses available SIMD extensions (AVX512, AVX2, SSE) for supported operations. For more details on SIMD optimizations, see [SIMD Optimizations](#4.1).

Sources: [src/quantization/quantizer_test.h:305-377]() (performance testing), general system architecture from context.

---

# Page: Serialization

# Serialization and I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/vsag/index.h](include/vsag/index.h)
- [include/vsag/index_features.h](include/vsag/index_features.h)
- [src/algorithm/hgraph.cpp](src/algorithm/hgraph.cpp)
- [src/algorithm/hgraph.h](src/algorithm/hgraph.h)
- [src/algorithm/hnswlib/algorithm_interface.h](src/algorithm/hnswlib/algorithm_interface.h)
- [src/algorithm/hnswlib/hnswalg.cpp](src/algorithm/hnswlib/hnswalg.cpp)
- [src/algorithm/hnswlib/hnswalg.h](src/algorithm/hnswlib/hnswalg.h)
- [src/algorithm/hnswlib/hnswalg_static.h](src/algorithm/hnswlib/hnswalg_static.h)
- [src/algorithm/inner_index_interface.cpp](src/algorithm/inner_index_interface.cpp)
- [src/algorithm/inner_index_interface.h](src/algorithm/inner_index_interface.h)
- [src/index/hnsw.cpp](src/index/hnsw.cpp)
- [src/index/hnsw.h](src/index/hnsw.h)
- [src/index/hnsw_test.cpp](src/index/hnsw_test.cpp)
- [src/index/index_impl.h](src/index/index_impl.h)
- [src/io/basic_io.h](src/io/basic_io.h)
- [src/io/memory_block_io.h](src/io/memory_block_io.h)
- [src/io/memory_block_io_test.cpp](src/io/memory_block_io_test.cpp)
- [src/io/memory_io.cpp](src/io/memory_io.cpp)
- [src/io/memory_io.h](src/io/memory_io.h)
- [src/io/memory_io_test.cpp](src/io/memory_io_test.cpp)
- [src/metric_type.h](src/metric_type.h)
- [tests/test_hgraph.cpp](tests/test_hgraph.cpp)
- [tests/test_index.cpp](tests/test_index.cpp)
- [tests/test_index.h](tests/test_index.h)
- [tests/test_index_old.cpp](tests/test_index_old.cpp)

</details>



VSAG's Serialization and I/O system handles the persistence and loading of index structures. The system provides multiple serialization pathways (BinarySet, ReaderSet, stream-based) and maintains backward compatibility through versioned formats. Since v0.15, indexes use a footer-based metadata format that enables robust version detection and future extensibility.

This page documents the serialization formats, the Reader/Writer abstraction layer, and versioning strategies. For information about in-memory data structures, see [Vector Storage (FlattenInterface)](#3.1) and [Graph Structures (GraphInterface)](#3.2).

## Serialization Architecture Overview

VSAG indexes implement serialization through a multi-layered architecture. The `InnerIndexInterface` provides standard serialization entry points, while concrete index implementations (HGraph, HNSW, DiskANN, etc.) serialize their internal state using `StreamWriter` and `StreamReader` abstractions.

**Serialization Architecture**
```mermaid
graph TB
    subgraph "Public API Layer"
        IndexSerialize["Index::Serialize()"]
        IndexDeserialize["Index::Deserialize()"]
    end
    
    subgraph "Adapter Layer"
        IndexImplSerialize["IndexImpl&lt;T&gt;::Serialize()"]
        IndexImplDeserialize["IndexImpl&lt;T&gt;::Deserialize()"]
    end
    
    subgraph "Core Index Layer"
        InnerSerialize["InnerIndexInterface::Serialize()"]
        InnerDeserialize["InnerIndexInterface::Deserialize()"]
        HGraphSerialize["HGraph::Serialize(StreamWriter&)"]
        HGraphDeserialize["HGraph::Deserialize(StreamReader&)"]
    end
    
    subgraph "Stream Abstraction Layer"
        StreamWriter["StreamWriter<br/>Abstract write interface"]
        StreamReader["StreamReader<br/>Abstract read interface"]
        
        BufferStreamWriter["BufferStreamWriter"]
        IOStreamWriter["IOStreamWriter"]
        WriteFuncStreamWriter["WriteFuncStreamWriter"]
        
        BufferStreamReader["BufferStreamReader"]
        IOStreamReader["IOStreamReader"]
        ReadFuncStreamReader["ReadFuncStreamReader"]
    end
    
    subgraph "Serialization Targets"
        BinarySet["BinarySet<br/>In-memory binary data"]
        ReaderSet["ReaderSet<br/>File-based readers"]
        OStream["std::ostream<br/>Stream-based output"]
        IStream["std::istream<br/>Stream-based input"]
    end
    
    IndexSerialize --> IndexImplSerialize
    IndexImplSerialize --> InnerSerialize
    InnerSerialize --> HGraphSerialize
    
    HGraphSerialize --> StreamWriter
    StreamWriter --> BufferStreamWriter
    StreamWriter --> IOStreamWriter
    StreamWriter --> WriteFuncStreamWriter
    
    BufferStreamWriter --> BinarySet
    IOStreamWriter --> OStream
    WriteFuncStreamWriter --> CustomFunc["User-provided WriteFuncType"]
    
    IndexDeserialize --> IndexImplDeserialize
    IndexImplDeserialize --> InnerDeserialize
    InnerDeserialize --> HGraphDeserialize
    
    HGraphDeserialize --> StreamReader
    StreamReader --> BufferStreamReader
    StreamReader --> IOStreamReader
    StreamReader --> ReadFuncStreamReader
    
    BufferStreamReader --> BinarySet
    IOStreamReader --> IStream
    ReadFuncStreamReader --> ReaderSet
```

**Sources:** [src/algorithm/inner_index_interface.cpp:127-269](), [src/index/index_impl.h:389-402](), [src/algorithm/hgraph.cpp:776-828](), [src/algorithm/hgraph.cpp:831-908]()

## Footer-Based Serialization Format (v0.15+)

Starting with v0.15, VSAG indexes use a footer-based serialization format that embeds metadata at the end of the serialized data. This design enables version detection, empty index handling, and extensibility.

**Footer Structure**
```mermaid
graph TB
    subgraph "Serialized Index File Layout"
        ComponentData["Index Component Data<br/>(label_table, codes, graphs, etc.)"]
        BasicInfo["Basic Info JSON<br/>(dim, metric, entry_point, etc.)"]
        Metadata["Metadata Object<br/>(contains basic_info)"]
        Footer["Footer<br/>(magic + metadata_size + metadata)"]
    end
    
    ComponentData --> BasicInfo
    BasicInfo --> Metadata
    Metadata --> Footer
    
    subgraph "Footer Contents"
        Magic["magic_: uint64_t<br/>FOOTER_MAGIC = 0x1234567890ABCDEF"]
        MetadataSize["metadata_size_: uint64_t<br/>Size of serialized metadata"]
        MetadataBytes["Serialized Metadata bytes"]
    end
    
    Footer --> Magic
    Footer --> MetadataSize
    Footer --> MetadataBytes
```

### Footer Components

| Component | Type | Purpose |
|-----------|------|---------|
| `FOOTER_MAGIC` | `uint64_t` | Magic number `0x1234567890ABCDEF` for format detection |
| `metadata_size_` | `uint64_t` | Size of the serialized metadata JSON |
| `metadata_` | `Metadata*` | Contains index configuration and basic info |

The `Footer` class provides static parsing:

```cpp
// Footer::Parse() reads from end of stream
auto footer = Footer::Parse(reader);
if (footer == nullptr) {
    // Old format (v0.14 or earlier)
} else {
    // New format (v0.15+)
    auto metadata = footer->GetMetadata();
    auto basic_info = metadata->Get(BASIC_INFO);
}
```

**Sources:** [src/algorithm/hgraph.cpp:820-828](), [src/algorithm/hgraph.cpp:833-870](), [src/storage/serialization.h]() (referenced), [src/algorithm/inner_index_interface.cpp:256-264]()

### Metadata Structure

The `Metadata` object contains index configuration stored as JSON. For HGraph, the basic info includes:

| Field | Description |
|-------|-------------|
| `use_reorder` | Whether precision reordering is enabled |
| `dim` | Vector dimensionality |
| `metric` | Distance metric (L2, IP, Cosine) |
| `entry_point_id` | Graph entry point internal ID |
| `ef_construct` | Build-time search parameter |
| `extra_info_size` | Size of extra info per vector |
| `data_type` | Vector data type (float32, int8, sparse) |
| `mult` | Level generation multiplier |
| `max_capacity` | Maximum internal ID capacity |
| `max_level` | Number of route graph levels |
| `index_param` | Full parameter JSON string |

**Sources:** [src/algorithm/hgraph.cpp:675-692](), [src/algorithm/hgraph.cpp:704-739]()

## StreamWriter and StreamReader Abstractions

VSAG uses abstract `StreamWriter` and `StreamReader` classes to decouple serialization logic from the underlying storage mechanism. This enables the same index code to serialize to memory buffers, files, or custom destinations.

**StreamWriter Implementations**
```mermaid
graph TB
    subgraph "StreamWriter Interface"
        WriteObj["WriteObj(obj)<br/>Template write primitive"]
        WriteVector["WriteVector(vector)<br/>Container serialization"]
        Write["Write(buffer, size)<br/>Raw byte output"]
    end
    
    subgraph "Implementations"
        BufferWriter["BufferStreamWriter<br/>Writes to char* buffer"]
        IOWriter["IOStreamWriter<br/>Writes to std::ostream"]
        FuncWriter["WriteFuncStreamWriter<br/>Calls user WriteFuncType"]
    end
    
    WriteObj --> BufferWriter
    WriteObj --> IOWriter
    WriteObj --> FuncWriter
    
    BufferWriter --> MemBuffer["In-memory buffer<br/>Used by BinarySet"]
    IOWriter --> FileStream["std::ofstream or<br/>std::stringstream"]
    FuncWriter --> CustomLogic["User callback<br/>void(offset, size, data)"]
```

### StreamWriter Usage Pattern

```cpp
// Serialize with BufferStreamWriter (for BinarySet)
BufferStreamWriter writer(buffer);
StreamWriter::WriteObj(writer, dim_);
StreamWriter::WriteObj(writer, entry_point_id_);
basic_flatten_codes_->Serialize(writer);
bottom_graph_->Serialize(writer);

// Serialize with IOStreamWriter (for std::ostream)
IOStreamWriter writer(out_stream);
this->Serialize(writer);

// Serialize with WriteFuncStreamWriter (for custom I/O)
WriteFuncStreamWriter writer(write_func, 0);
this->Serialize(writer);
```

**Sources:** [src/storage/stream_writer.h]() (referenced), [src/algorithm/hgraph.cpp:776-828](), [src/algorithm/inner_index_interface.cpp:149-156](), [src/algorithm/inner_index_interface.cpp:243-248]()

**StreamReader Implementations**
```mermaid
graph TB
    subgraph "StreamReader Interface"
        ReadObj["ReadObj(obj)<br/>Template read primitive"]
        ReadVector["ReadVector(vector)<br/>Container deserialization"]
        Read["Read(buffer, size)<br/>Raw byte input"]
    end
    
    subgraph "Implementations"
        BufferReader["BufferStreamReader<br/>Reads from buffer<br/>with size limit"]
        IOReader["IOStreamReader<br/>Reads from std::istream"]
        FuncReader["ReadFuncStreamReader<br/>Calls read callback"]
    end
    
    ReadObj --> BufferReader
    ReadObj --> IOReader
    ReadObj --> FuncReader
    
    BufferReader --> MemSource["Memory buffer<br/>+ max_size limit"]
    IOReader --> FileInput["std::ifstream or<br/>std::stringstream"]
    FuncReader --> ReaderSet["Reader objects<br/>from ReaderSet"]
```

### StreamReader Usage Pattern

```cpp
// Deserialize from BinarySet
Binary b = binary_set.Get(INDEX_HGRAPH);
auto func = [&](uint64_t offset, uint64_t len, void* dest) {
    std::memcpy(dest, b.data.get() + offset, len);
};
ReadFuncStreamReader reader(func, 0, b.size);
this->Deserialize(reader);

// Deserialize from std::istream
IOStreamReader reader(in_stream);
auto footer = Footer::Parse(reader);
this->Deserialize(reader);

// Deserialize with BufferStreamReader (after footer parse)
BufferStreamReader buffer_reader(&reader, max_size, allocator_);
this->deserialize_label_info(buffer_reader);
```

**Sources:** [src/storage/stream_reader.h]() (referenced), [src/algorithm/hgraph.cpp:865-898](), [src/algorithm/inner_index_interface.cpp:181-189](), [src/algorithm/inner_index_interface.cpp:218-224]()

## BinarySet Serialization

The `BinarySet` class represents a collection of named binary blobs, used for in-memory serialization and simple file persistence. Each index component is serialized into a separate entry.

**BinarySet Structure**
```mermaid
graph TB
    subgraph "BinarySet Contents"
        MetaEntry["Key: SERIAL_META_KEY<br/>Value: Metadata JSON"]
        IndexEntry["Key: INDEX_HGRAPH<br/>Value: Index binary data"]
    end
    
    subgraph "Binary Structure"
        BinaryData["Binary::data<br/>shared_ptr&lt;int8_t[]&gt;"]
        BinarySize["Binary::size<br/>size_t"]
    end
    
    MetaEntry --> BinaryData
    IndexEntry --> BinaryData
    BinaryData --> BinarySize
    
    subgraph "Serialization Flow"
        CalcSize["CalSerializeSize()<br/>Determine total size"]
        AllocBuffer["Allocate buffer<br/>new int8_t[size]"]
        BufferWriter["BufferStreamWriter<br/>Write to buffer"]
        SetEntry["bs.Set(name, binary)"]
    end
    
    CalcSize --> AllocBuffer
    AllocBuffer --> BufferWriter
    BufferWriter --> SetEntry
```

### BinarySet Serialization Example

```cpp
// Serialize to BinarySet
BinarySet InnerIndexInterface::Serialize() const {
    uint64_t num_bytes = this->CalSerializeSize();
    std::shared_ptr<int8_t[]> bin(new int8_t[num_bytes]);
    auto* buffer = reinterpret_cast<char*>(bin.get());
    
    BufferStreamWriter writer(buffer);
    this->Serialize(writer);
    
    Binary b{.data = bin, .size = num_bytes};
    BinarySet bs;
    bs.Set(this->GetName(), b);
    return bs;
}

// Deserialize from BinarySet
void InnerIndexInterface::Deserialize(const BinarySet& binary_set) {
    // Check for metadata (v0.15+)
    if (binary_set.Contains(SERIAL_META_KEY)) {
        auto metadata = std::make_shared<Metadata>(
            binary_set.Get(SERIAL_META_KEY));
        if (metadata->EmptyIndex()) {
            return;  // Empty index
        }
    }
    
    Binary b = binary_set.Get(this->GetName());
    auto func = [&](uint64_t offset, uint64_t len, void* dest) {
        std::memcpy(dest, b.data.get() + offset, len);
    };
    ReadFuncStreamReader reader(func, 0, b.size);
    this->Deserialize(reader);
}
```

**Sources:** [src/algorithm/inner_index_interface.cpp:127-147](), [src/algorithm/inner_index_interface.cpp:159-193](), [include/vsag/binaryset.h]() (referenced)

## Usage Patterns and Performance Characteristics

### MemoryIO vs MemoryBlockIO Selection Criteria

| Aspect | MemoryIO | MemoryBlockIO |
|--------|----------|---------------|
| **Best For** | Small datasets (< 100MB) | Large datasets (> 100MB) |
| **Memory Pattern** | Contiguous allocation | Non-contiguous blocks |
| **Reallocation Cost** | High for large sizes | Low (block granularity) |
| **Cache Performance** | Excellent for sequential access | Good with block-aware access |
| **Memory Fragmentation** | None | Potential between blocks |
| **Direct Read Efficiency** | Optimal | Good (single block reads) |

### Integration with Index Implementations

Both IO implementations are used extensively throughout VSAG's index algorithms:

```mermaid
graph LR
    subgraph "Index Integration"
        HGraph["HGraph Index"]
        HNSW["HNSW Index"] 
        IVF["IVF Index"]
        DiskANN["DiskANN Index"]
    end
    
    subgraph "IO Usage Patterns"
        VectorStorage["Vector Data Storage<br/>Large sequential blocks"]
        GraphStorage["Graph Structure Storage<br/>Random access patterns"] 
        MetadataStorage["Index Metadata<br/>Small structured data"]
        QuantizedStorage["Quantized Vectors<br/>Compressed representations"]
    end
    
    HGraph --> VectorStorage
    HGraph --> GraphStorage
    HNSW --> GraphStorage
    IVF --> VectorStorage
    IVF --> QuantizedStorage
    DiskANN --> VectorStorage
    
    VectorStorage --> MemoryBlockIO
    GraphStorage --> MemoryIO
    MetadataStorage --> MemoryIO
    QuantizedStorage --> MemoryBlockIO
```

**Sources:** Test files demonstrate usage: [src/io/memory_io_test.cpp:26-37](), [src/io/memory_block_io_test.cpp:28-43]()

The IO System provides the essential foundation for all data management operations in VSAG, enabling efficient storage and retrieval of vector data while supporting the diverse access patterns required by different index algorithms.

---

# Page: Filtering and Attributes

# Filtering and Attributes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/vsag/filter.h](include/vsag/filter.h)
- [include/vsag/index.h](include/vsag/index.h)
- [include/vsag/index_features.h](include/vsag/index_features.h)
- [src/algorithm/hgraph.cpp](src/algorithm/hgraph.cpp)
- [src/algorithm/hgraph.h](src/algorithm/hgraph.h)
- [src/algorithm/inner_index_interface.cpp](src/algorithm/inner_index_interface.cpp)
- [src/algorithm/inner_index_interface.h](src/algorithm/inner_index_interface.h)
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
- [src/index/index_impl.h](src/index/index_impl.h)
- [tests/test_hgraph.cpp](tests/test_hgraph.cpp)
- [tests/test_index.cpp](tests/test_index.cpp)
- [tests/test_index.h](tests/test_index.h)
- [tests/test_sindi.cpp](tests/test_sindi.cpp)

</details>



## Purpose and Scope

The filtering and attributes system in VSAG provides flexible mechanisms for constraining search results based on metadata. VSAG supports multiple filtering approaches: functional filters via the `Filter` interface, ID-based filtering using bitsets, attribute-based filtering through inverted indexes, and extra-information filtering. These mechanisms enable indexes to efficiently eliminate irrelevant vectors during search operations based on application-defined criteria.

For vector storage abstractions, see [Vector Storage (FlattenInterface)](#3.1). For ID management, see [ID Mapping (LabelTable)](#3.6).

## Filter Interface and Abstraction

VSAG provides a flexible filtering system through the `Filter` abstract interface and `FilterPtr` smart pointer. This abstraction allows indexes to support arbitrary filtering predicates during search operations.

**Filter Interface Design**
```mermaid
classDiagram
    class Filter {
        <<interface>>
        +CheckValid(int64_t id) bool
        +CheckValid(const char* data) bool
        +ValidRatio() float
    }
    
    class BlackListFilter {
        -filter_func_ function~bool(int64_t)~
        -bitset_ BitsetPtr
        +CheckValid(int64_t id) bool
        +ValidRatio() float
    }
    
    class InnerIdWrapperFilter {
        -filter_ FilterPtr
        -label_table_ LabelTable
        +CheckValid(InnerIdType inner_id) bool
    }
    
    class ExtraInfoWrapperFilter {
        -filter_ FilterPtr
        -extra_infos_ ExtraInfoInterface
        +CheckValid(InnerIdType inner_id) bool
    }
    
    class IteratorFilter {
        -iter_ctx_ IteratorFilterContext
        +CheckValid(InnerIdType inner_id) bool
    }
    
    Filter <|.. BlackListFilter
    Filter <|.. InnerIdWrapperFilter
    Filter <|.. ExtraInfoWrapperFilter
    Filter <|.. IteratorFilter
```

### Filter Methods

| Method | Purpose | Return Value |
|--------|---------|--------------|
| `CheckValid(int64_t id)` | Tests if external ID should be included in results | `true` if valid, `false` to filter out |
| `CheckValid(const char* data)` | Tests if extra info data should be included | `true` if valid, `false` to filter out |
| `ValidRatio()` | Provides hint about proportion of valid elements | Float between 0.0 and 1.0 for optimization |

### Filter Implementations

**BlackListFilter**: Wraps a functional filter (`std::function<bool(int64_t)>`) or bitset to provide ID-based filtering. The filter function returns `true` for IDs to exclude.

**InnerIdWrapperFilter**: Translates between external labels and internal IDs using `LabelTable`. Wraps another filter and maps internal IDs to external labels before checking validity.

**ExtraInfoWrapperFilter**: Filters based on extra information stored with vectors. Retrieves extra info by internal ID and passes it to the wrapped filter's `CheckValid(const char*)` method.

**IteratorFilter**: Integrates with `IteratorFilterContext` for multi-stage iterator-based filtering, allowing results to be filtered across multiple search calls.

Sources: [tests/test_index.cpp:491-523](), [src/algorithm/hgraph.cpp:333-339](), [src/impl/filter/filter_headers.h]()

## Attribute Filtering System

VSAG provides an attribute-based filtering system through the `AttributeInverted` interface, which maintains an inverted index mapping attribute values to internal IDs.

**Attribute System Architecture**
```mermaid
graph TD
    subgraph "Attribute Data Structures"
        AttributeSet["AttributeSet<br/>Array of attribute values"]
        AttrInverted["attr_filter_index_<br/>AttributeInvertedInterface"]
    end
    
    subgraph "Index Integration"
        HGraph["HGraph<br/>use_attribute_filter_ = true"]
        Add["Add(dataset)"]
        Search["KnnSearch(query, filter)"]
    end
    
    subgraph "Operations"
        Insert["Insert(AttributeSet, inner_id)"]
        Query["Query by attributes<br/>Returns internal IDs"]
        Filter["Filter during search"]
    end
    
    AttributeSet --> Add
    Add --> Insert
    Insert --> AttrInverted
    
    Search --> Query
    Query --> AttrInverted
    AttrInverted --> Filter
    
    HGraph --> AttrInverted
```

### AttributeSet Structure

The `AttributeSet` structure stores attribute values associated with vectors. Attributes are passed through the `Dataset` interface during insertion operations.

### Index Integration

Indexes that support attribute filtering (such as HGraph) enable this feature through the `use_attribute_filter` parameter:

```
"use_attribute_filter": true
```

When enabled:
1. **Insertion**: Attributes are stored in `attr_filter_index_` during `Add()` operations [src/algorithm/hgraph.cpp:213-214]()
2. **Search**: Attribute filters can be applied to constrain search results
3. **Serialization**: Attribute indexes are persisted with the index [src/algorithm/hgraph.cpp:813-814]()

### Attribute Operations

The `AttributeInverted` interface provides:
- `Insert(const AttributeSet&, InnerIdType)`: Associates attributes with internal ID
- Attribute-based querying to retrieve matching internal IDs
- Serialization support for persistence

Sources: [src/algorithm/hgraph.cpp:213-214](), [src/algorithm/hgraph.cpp:257-260](), [src/algorithm/hgraph.h:23](), [src/algorithm/inner_index_interface.h:166]()

## Filter Usage in Search Operations

Filters integrate into search operations through the `FilterPtr` parameter in search methods. The following example demonstrates filter usage:

**Filter Flow in Search**
```mermaid
sequenceDiagram
    participant User
    participant Index
    participant FilterWrapper
    participant LabelTable
    participant Search
    
    User->>Index: KnnSearch(query, k, params, filter)
    Index->>FilterWrapper: Create InnerIdWrapperFilter(filter, label_table)
    
    loop Graph Traversal
        Search->>Search: Get candidate internal_id
        Search->>FilterWrapper: CheckValid(internal_id)
        FilterWrapper->>LabelTable: GetLabelById(internal_id)
        LabelTable-->>FilterWrapper: external_label
        FilterWrapper->>User Filter: CheckValid(external_label)
        User Filter-->>FilterWrapper: true/false
        FilterWrapper-->>Search: true/false
        
        alt Filter returns true
            Search->>Search: Include in results
        else Filter returns false
            Search->>Search: Skip candidate
        end
    end
    
    Search-->>Index: Filtered results
    Index-->>User: Dataset with valid IDs
```

### Filter Creation in HGraph

HGraph creates filter wrappers based on search parameters:

```cpp
FilterPtr ft = nullptr;
if (filter != nullptr) {
    if (params.use_extra_info_filter) {
        ft = std::make_shared<ExtraInfoWrapperFilter>(filter, this->extra_infos_);
    } else {
        ft = std::make_shared<InnerIdWrapperFilter>(filter, *this->label_table_);
    }
}
```

The `use_extra_info_filter` search parameter determines whether filtering operates on IDs or extra information.

### Custom Filter Implementation

Users can implement custom filters by extending the `Filter` interface:

```cpp
class CustomFilter : public vsag::Filter {
public:
    bool CheckValid(int64_t id) const override {
        // Return false to exclude this ID from results
        return my_filtering_logic(id);
    }
    
    float ValidRatio() const override {
        return 0.5f;  // Hint that ~50% of IDs pass filter
    }
};
```

Sources: [src/algorithm/hgraph.cpp:333-339](), [tests/test_index.cpp:491-523](), [tests/test_index.cpp:598-656]()

## Iterator Filtering Context

VSAG supports multi-stage filtering through `IteratorFilterContext`, which allows search results to be retrieved incrementally across multiple calls while maintaining consistent filtering state.

**Iterator Filter Architecture**
```mermaid
graph TD
    subgraph "IteratorFilterContext"
        CandidateHeap["Candidate Heap<br/>Stores potential results"]
        DiscardSet["Discard Set<br/>Previously filtered IDs"]
        FirstUsed["first_used_ flag"]
    end
    
    subgraph "Multi-Stage Search"
        Call1["KnnSearch(k=10, iter_ctx, false)"]
        Call2["KnnSearch(k=10, iter_ctx, false)"]
        Call3["KnnSearch(k=10, iter_ctx, true)"]
    end
    
    subgraph "Context Operations"
        AddDiscard["AddDiscardNode(dist, id)"]
        GetTop["GetTopID() / GetTopDist()"]
        PopDiscard["PopDiscard()"]
    end
    
    Call1 --> CandidateHeap
    CandidateHeap --> Call2
    Call2 --> CandidateHeap
    CandidateHeap --> Call3
    
    Call1 --> DiscardSet
    Call2 --> DiscardSet
    Call3 --> DiscardSet
    
    AddDiscard --> DiscardSet
    GetTop --> CandidateHeap
    PopDiscard --> CandidateHeap
```

### Iterator Filter Usage

The `KnnSearch` method accepts an `IteratorContext*&` parameter and `is_last_filter` flag:

1. **First Call**: Pass `nullptr` for `iter_ctx`, which is initialized internally
2. **Subsequent Calls**: Reuse the same `iter_ctx` pointer, passing `is_last_filter=false`
3. **Final Call**: Pass `is_last_filter=true` to retrieve remaining results

The context maintains:
- Heap of candidate results that passed initial filtering
- Set of discarded IDs from previous iterations
- State for resuming graph traversal

Sources: [src/algorithm/hgraph.cpp:341-428](), [tests/test_index.cpp:525-595](), [src/index/iterator_filter.h]()

## Bitset Filtering

Bitsets provide an efficient mechanism for ID-based filtering, particularly when filtering large sets of IDs. VSAG provides two bitset implementations through the `ComputableBitset` interface:

**Bitset Implementation Strategy**
```mermaid
graph TD
    subgraph "Bitset Interface"
        Bitset["Bitset<br/>Base interface"]
        ComputableBitset["ComputableBitset<br/>Operations: Or, And, Not"]
    end
    
    subgraph "Implementations"
        FastBitset["FastBitset<br/>Dense: uint64_t* array<br/>SIMD accelerated"]
        SparseBitset["SparseBitset<br/>Sparse: Roaring Bitmaps<br/>Thread-safe"]
    end
    
    subgraph "Filter Integration"
        BlackListFilter["BlackListFilter<br/>Wraps bitset_"]
        CheckValid["CheckValid(id)<br/>Returns !bitset_->Test(id)"]
    end
    
    Bitset --> ComputableBitset
    ComputableBitset --> FastBitset
    ComputableBitset --> SparseBitset
    
    FastBitset --> BlackListFilter
    SparseBitset --> BlackListFilter
    BlackListFilter --> CheckValid
```

### Bitset Implementations

| Implementation | Storage | Thread Safety | Best Use Case |
|---------------|---------|---------------|---------------|
| `FastBitset` | `uint64_t*` array with SIMD operations | Not thread-safe | Dense bitsets, single-threaded access |
| `SparseBitset` | `roaring::Roaring` compressed bitmap | Thread-safe with mutex | Sparse bitsets, few set bits |

### FastBitset Characteristics

- **Memory Management**: Manual allocation with `uint64_t* data_`
- **Fill Bit Optimization**: Stores default fill value in MSB of `capacity_` field
- **SIMD Operations**: Uses `BitOr`, `BitAnd`, `BitNot` from `simd/bit_simd.h`
- **Population Count**: Leverages `__builtin_popcountll` for bit counting
- **Dynamic Resizing**: Expands automatically when bit positions exceed capacity

### SparseBitset Characteristics

- **Roaring Backend**: Uses `roaring::Roaring` for compressed storage
- **Thread Safety**: All operations protected by `mutable std::mutex`
- **Deadlock Prevention**: Binary operations use `std::lock()` for safe multi-mutex acquisition
- **Memory Efficiency**: Optimal for sparse datasets with few set bits

Sources: [src/impl/bitset/fast_bitset.cpp:25-247](), [src/impl/bitset/sparse_bitset.cpp:23-116](), [src/impl/bitset/computable_bitset.h:23-136]()

### Bitset Creation and Usage

Bitsets are created through factory methods and wrapped in filters:

```cpp
// Create bitset
auto bitset = vsag::Bitset::Make();
bitset->Set(100, true);   // Mark ID 100 as filtered
bitset->Set(200, true);   // Mark ID 200 as filtered

// Wrap in filter (note: CheckValid returns false for set bits)
auto filter = std::make_shared<BlackListFilter>(bitset);

// Use in search
auto results = index->KnnSearch(query, k, params, filter);
```

The `BlackListFilter` interprets set bits as IDs to **exclude** from results, implementing a blacklist pattern where `CheckValid()` returns `!bitset->Test(id)`.

Sources: [src/impl/bitset/fast_bitset.cpp:25-247](), [src/impl/bitset/sparse_bitset.cpp:23-116]()

## Performance Optimizations

### SIMD Integration

The bitset system integrates with VSAG's SIMD infrastructure for accelerated bitwise operations:

| Operation | SIMD Function | Purpose |
|-----------|--------------|---------|
| Bitwise OR | `BitOr(src1, src2, length, dst)` | Combines bitsets with logical OR |
| Bitwise AND | `BitAnd(src1, src2, length, dst)` | Intersects bitsets with logical AND |
| Bitwise XOR | `BitXor(src1, src2, length, dst)` | Performs exclusive OR on bitsets |
| Bitwise NOT | `BitNot(src, length, dst)` | Inverts all bits in bitset |

These operations process data in chunks using available SIMD instruction sets, falling back to scalar implementations when necessary.

### Concurrency Design

The bitset implementations handle thread safety differently:

**FastBitset Concurrency**:
- **No Built-in Thread Safety**: FastBitset does not include internal locking mechanisms
- **External Synchronization Required**: Applications must provide their own synchronization when accessing FastBitset from multiple threads
- **Performance Focused**: Avoids locking overhead for single-threaded or externally synchronized usage

**SparseBitset Concurrency**:
- **Mutex Protection**: All operations protected by `mutable std::mutex mutex_`
- **Deadlock Prevention**: Binary operations use `std::lock(mutex_, another_ptr->mutex_)` to acquire both mutexes safely
- **Thread-Safe Operations**: All public methods can be safely called from multiple threads

Sources: [src/impl/bitset/fast_bitset.cpp:25-247](), [src/impl/bitset/sparse_bitset.cpp:50-82]()

## Integration with Search Operations

### Filter Pipeline in Search Context

```mermaid
graph TD
    subgraph "Search Request"
        Query["Vector Query"]
        FilterSpec["Filter Specification"]
    end
    
    subgraph "Filter Processing"
        FilterFactory["Filter Creation"]
        BitsetGeneration["Bitset Generation"]
        FilterApplication["Filter Application"]
    end
    
    subgraph "Index Operations"
        CandidateGeneration["Candidate Generation"]
        FilteredCandidates["Filtered Candidates"]
        DistanceComputation["Distance Computation"]
    end
    
    Query --> CandidateGeneration
    FilterSpec --> FilterFactory
    FilterFactory --> BitsetGeneration
    BitsetGeneration --> FilterApplication
    
    CandidateGeneration --> FilterApplication
    FilterApplication --> FilteredCandidates
    FilteredCandidates --> DistanceComputation
```

### ROW_ID_MASK Integration

The filtering system uses `ROW_ID_MASK` for efficient ID validation, where `int64_t bit_index = id & ROW_ID_MASK` extracts the relevant bit position for testing in the bitset. This pattern enables fast membership testing during search operations.

### Memory Efficiency

The system optimizes memory usage through:
- **Sparse Representation**: `SparseBitset` for low-density scenarios
- **Dense Representation**: `FastBitset` with 64-bit word packing
- **Dynamic Allocation**: Automatic resizing based on maximum bit position
- **Efficient Serialization**: Compact binary format for persistence

Sources: [src/base_filter_functor.h:38-44](), [src/impl/bitset/fast_bitset.cpp:26-37]()

---

# Page: ID Mapping

# ID Mapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/vsag/index.h](include/vsag/index.h)
- [include/vsag/index_features.h](include/vsag/index_features.h)
- [src/algorithm/brute_force.cpp](src/algorithm/brute_force.cpp)
- [src/algorithm/brute_force.h](src/algorithm/brute_force.h)
- [src/algorithm/hgraph.cpp](src/algorithm/hgraph.cpp)
- [src/algorithm/hgraph.h](src/algorithm/hgraph.h)
- [src/algorithm/inner_index_interface.cpp](src/algorithm/inner_index_interface.cpp)
- [src/algorithm/inner_index_interface.h](src/algorithm/inner_index_interface.h)
- [src/algorithm/ivf.cpp](src/algorithm/ivf.cpp)
- [src/algorithm/ivf.h](src/algorithm/ivf.h)
- [src/index/index_impl.h](src/index/index_impl.h)
- [tests/test_brute_force.cpp](tests/test_brute_force.cpp)
- [tests/test_hgraph.cpp](tests/test_hgraph.cpp)
- [tests/test_index.cpp](tests/test_index.cpp)
- [tests/test_index.h](tests/test_index.h)
- [tests/test_ivf.cpp](tests/test_ivf.cpp)

</details>



## Purpose and Scope

The `LabelTable` class provides bidirectional mapping between external user IDs (`int64_t` labels visible to applications) and internal sequential IDs (`InnerIdType`, zero-based dense indices) used within VSAG indexes. This mapping layer enables:

- **Sparse external ID spaces:** Users can specify arbitrary 64-bit IDs (e.g., database primary keys)
- **Dense internal storage:** Indexes store vectors at contiguous positions 0, 1, 2, ...
- **Efficient lookup:** O(1) bidirectional translation between external and internal IDs
- **Concurrent access:** Thread-safe operations during parallel index construction and search

This document covers the internal architecture of `LabelTable`, concurrent access patterns, deletion semantics (including tombstone support), and integration with index implementations (HGraph, IVF, BruteForce).

For information about how external IDs flow through the public API (Dataset creation, search results), see [Dataset and Data Types (6.3)]. For details on how individual indexes use LabelTable during search operations, see the respective index documentation: [HGraph (2.1)], [HNSW (2.2)], [IVF (2.3)].

---

## System Architecture

### LabelTable in the Index Hierarchy

```mermaid
graph TB
    subgraph "Public API Layer"
        User["User Application"]
        Dataset["vsag::Dataset<br/>External IDs (int64_t)"]
    end
    
    subgraph "Index Layer"
        Index["vsag::Index"]
        IndexImpl["IndexImpl&lt;T&gt;"]
    end
    
    subgraph "Inner Index Implementations"
        HGraph["HGraph"]
        IVF["IVF"]
        BruteForce["BruteForce"]
        HNSW["HNSW"]
    end
    
    subgraph "ID Mapping Component"
        LabelTable["LabelTable<br/>External ↔ Internal ID<br/>Tombstone Management"]
        label_table_map["label_table_<br/>Vector&lt;LabelType&gt;<br/>InnerIdType → LabelType"]
        label_remap_map["label_remap_<br/>UnorderedMap<br/>LabelType → InnerIdType"]
        tomb_table["tomb_label_table_<br/>Tombstone Tracking"]
    end
    
    subgraph "Storage Layer"
        Codes["FlattenInterface<br/>Vector Storage"]
        Graph["GraphInterface<br/>Graph Storage"]
    end
    
    User -->|"Build(Dataset)<br/>Add(Dataset)"| Index
    Index --> IndexImpl
    IndexImpl --> HGraph
    IndexImpl --> IVF
    IndexImpl --> BruteForce
    
    HGraph -->|"Insert(inner_id, label)<br/>GetLabelById(inner_id)<br/>GetIdByLabel(label)"| LabelTable
    IVF --> LabelTable
    BruteForce --> LabelTable
    HNSW --> LabelTable
    
    LabelTable --> label_table_map
    LabelTable --> label_remap_map
    LabelTable --> tomb_table
    
    HGraph --> Codes
    HGraph --> Graph
    IVF --> Codes
    
    Dataset -.provides.-> User
    Dataset -.contains.-> ExternalIDs["External IDs"]
    
    LabelTable -.maps to.-> InternalIDs["Internal IDs<br/>(InnerIdType)"]
    Codes -.indexed by.-> InternalIDs
    Graph -.indexed by.-> InternalIDs
```

**Sources:** [src/algorithm/inner_index_interface.h:40](), [src/algorithm/inner_index_interface.cpp:44-45](), [src/algorithm/hgraph.cpp:143-149](), [src/algorithm/ivf.cpp:400](), [src/algorithm/brute_force.cpp:89-94]()

---

## Core Data Structures

### LabelTable Class Structure

```mermaid
graph LR
    subgraph "LabelTable Instance"
        label_table_vec["label_table_<br/>Vector&lt;LabelType&gt;<br/>Dense array<br/>index = InnerIdType<br/>value = LabelType"]
        label_remap_hash["label_remap_<br/>UnorderedMap<br/>key = LabelType<br/>value = InnerIdType"]
        total_count["total_count_<br/>uint64_t<br/>Active element count"]
        
        flags["Configuration Flags"]
        compress_dup["compress_duplicate_data_<br/>bool<br/>Handle duplicate labels"]
        support_tomb["support_tombstone_<br/>bool<br/>Enable deletion tracking"]
    end
    
    subgraph "Access Patterns"
        ForwardLookup["Forward Lookup<br/>InnerIdType → LabelType<br/>O(1) array access"]
        ReverseLookup["Reverse Lookup<br/>LabelType → InnerIdType<br/>O(1) hash lookup"]
        CheckExists["CheckLabel(label)<br/>Existence check"]
        Insert["Insert(inner_id, label)<br/>Bidirectional update"]
        Remove["Remove(label)<br/>Optional tombstone"]
    end
    
    label_table_vec -->|"label_table_[inner_id]"| ForwardLookup
    label_remap_hash -->|"label_remap_[label]"| ReverseLookup
    
    Insert --> label_table_vec
    Insert --> label_remap_hash
    
    CheckExists --> label_remap_hash
    Remove --> compress_dup
    Remove --> support_tomb
    
    compress_dup -.enables.-> DuplicateHandling["Allows multiple<br/>inner IDs per label"]
    support_tomb -.enables.-> TombstoneTracking["Tracks deleted IDs"]
```

**Diagram: LabelTable Internal Structure and Access Methods**

**Sources:** [src/algorithm/hgraph.cpp:57-58](), [src/algorithm/hgraph.cpp:633-641](), [src/algorithm/hgraph.cpp:660-670]()

### Type Definitions

| Type | Definition | Purpose |
|------|------------|---------|
| `LabelType` | `int64_t` | External ID visible to users |
| `InnerIdType` | `uint32_t` or `uint64_t` | Internal index position (0-based, dense) |
| `label_table_` | `Vector<LabelType>` | Forward mapping: inner ID → external ID |
| `label_remap_` | `UnorderedMap<LabelType, InnerIdType>` | Reverse mapping: external ID → inner ID |

**Sources:** [src/typing.h](), [src/algorithm/hgraph.cpp:633-641]()

---

## ID Mapping Lifecycle

### Insert Operation Flow

```mermaid
sequenceDiagram
    participant Index as "Index (HGraph/IVF/etc)"
    participant LabelTable as "LabelTable"
    participant label_table as "label_table_<br/>(Vector)"
    participant label_remap as "label_remap_<br/>(UnorderedMap)"
    
    Index->>LabelTable: CheckLabel(external_id)
    LabelTable->>label_remap: contains(external_id)?
    
    alt Label Already Exists
        label_remap-->>LabelTable: true
        LabelTable-->>Index: Duplicate detected
        Note over Index: Add to failed_ids
    else Label is New
        label_remap-->>LabelTable: false
        Index->>Index: Allocate inner_id = total_count++
        Index->>LabelTable: Insert(inner_id, external_id)
        
        LabelTable->>label_table: Resize if needed<br/>label_table_[inner_id] = external_id
        label_table-->>LabelTable: OK
        
        LabelTable->>label_remap: label_remap_[external_id] = inner_id
        label_remap-->>LabelTable: OK
        
        LabelTable-->>Index: Insertion complete
        Index->>Index: Store vector at inner_id position
    end
```

**Diagram: ID Mapping Creation During Vector Addition**

**Sources:** [src/algorithm/hgraph.cpp:143-149](), [src/algorithm/hgraph.cpp:238-248](), [src/algorithm/ivf.cpp:399-405](), [src/algorithm/brute_force.cpp:86-95]()

### Lookup Operations

```mermaid
graph TB
    subgraph "Forward Lookup: Internal → External"
        SearchResult["Search Result<br/>Contains InnerIdType"]
        GetLabelById["GetLabelById(inner_id)"]
        label_table_access["label_table_[inner_id]<br/>O(1) array access"]
        ExternalID["Return LabelType<br/>(External ID)"]
        
        SearchResult --> GetLabelById
        GetLabelById --> label_table_access
        label_table_access --> ExternalID
    end
    
    subgraph "Reverse Lookup: External → Internal"
        UserQuery["User Query<br/>UpdateVector/UpdateId/Remove"]
        GetIdByLabel["GetIdByLabel(label)"]
        label_remap_access["label_remap_[label]<br/>O(1) hash lookup"]
        InternalID["Return InnerIdType<br/>(Internal ID)"]
        
        UserQuery --> GetIdByLabel
        GetIdByLabel --> label_remap_access
        label_remap_access --> InternalID
    end
    
    subgraph "Existence Check"
        AnyOperation["Any Operation<br/>Needs ID Validation"]
        CheckLabel["CheckLabel(label)"]
        label_remap_check["label_remap_.contains(label)"]
        BoolResult["Return bool"]
        
        AnyOperation --> CheckLabel
        CheckLabel --> label_remap_check
        label_remap_check --> BoolResult
    end
```

**Diagram: Three Primary Lookup Operations**

**Sources:** [src/algorithm/hgraph.cpp:417](), [src/algorithm/hgraph.cpp:609](), [src/algorithm/ivf.cpp:471-502](), [src/algorithm/brute_force.cpp:156]()

---

## Deletion and Tombstone Mechanism

### Tombstone Support

The `LabelTable` supports soft deletion through a tombstone mechanism when `support_tombstone_` is enabled. This allows marking vectors as deleted without immediate physical removal, which is critical for concurrent operations and for supporting removal recovery.

```mermaid
graph TB
    subgraph "Normal State"
        ActiveMapping["label_table_: [10, 20, 30, 40]<br/>label_remap_: {10→0, 20→1, 30→2, 40→3}"]
    end
    
    subgraph "After Remove(label=20)"
        TombstoneCheck{{"support_tombstone_<br/>enabled?"}}
        
        WithTombstone["Tombstone Mode<br/>label_remap_: {10→0, 30→2, 40→3}<br/>tomb_label_table_: {20→1}<br/>label_table_[1] still = 20<br/>Vector data preserved"]
        
        WithoutTombstone["Hard Delete Mode<br/>Move last element to gap<br/>label_table_: [10, 40, 30]<br/>label_remap_: {10→0, 40→1, 30→2}<br/>Vector data moved"]
    end
    
    ActiveMapping --> TombstoneCheck
    TombstoneCheck -->|"true"| WithTombstone
    TombstoneCheck -->|"false"| WithoutTombstone
    
    WithTombstone --> RecoveryPossible["try_recover_tombstone()<br/>Can resurrect deleted vectors"]
    WithoutTombstone --> NoRecovery["Cannot recover<br/>Data physically removed"]
```

**Diagram: Tombstone vs Hard Delete Modes**

**Sources:** [src/algorithm/hgraph.cpp:57-58](), [src/algorithm/brute_force.cpp:149-177]()

### Tombstone Recovery Flow

```mermaid
sequenceDiagram
    participant User as "User"
    participant Index as "Index (HGraph)"
    participant LabelTable as "label_table_"
    participant TombTable as "tomb_label_table_"
    participant Storage as "Vector Storage"
    
    Note over User,Storage: Phase 1: Vector Deleted
    User->>Index: Remove(label=100)
    Index->>LabelTable: Remove(100)
    LabelTable->>TombTable: Insert(100 → inner_id_5)
    Note over LabelTable: label_remap_[100] removed
    Note over Storage: Vector at inner_id_5 preserved
    
    Note over User,Storage: Phase 2: Attempt Re-add Same Label
    User->>Index: Add(label=100, new_vector)
    Index->>Index: try_recover_tombstone(label=100)
    Index->>TombTable: CheckLabel(100)?
    TombTable-->>Index: Yes, inner_id_5 exists
    
    Index->>Storage: Overwrite vector at inner_id_5
    Storage-->>Index: Vector updated
    
    Index->>LabelTable: Insert(inner_id_5, 100)
    Index->>TombTable: Remove(100)
    TombTable-->>Index: Tombstone cleared
    
    Index-->>User: Success (reused slot)
    
    Note over Index: No new inner_id allocated<br/>Reused tombstone slot
```

**Diagram: Tombstone Recovery During Vector Re-addition**

**Sources:** [src/algorithm/hgraph.cpp:228-235](), [src/algorithm/hgraph.cpp:304-308]()

---

## Duplicate Label Support

When `compress_duplicate_data_` is enabled (typically with `support_duplicate` parameter), the LabelTable allows multiple internal IDs to map to the same external label. This enables storing multiple copies of the same logical vector with different internal positions.

### Duplicate Mapping Structure

| Mode | `compress_duplicate_data_` | Behavior |
|------|----------------------------|----------|
| **Standard** | `false` | One-to-one mapping. `CheckLabel()` rejects duplicates. `label_remap_[label]` → single `InnerIdType` |
| **Duplicate Support** | `true` | One-to-many mapping. Multiple `InnerIdType` values can have same `LabelType`. `label_remap_[label]` → first occurrence only |

```mermaid
graph LR
    subgraph "Standard Mode (compress_duplicate_data_ = false)"
        StdInsert1["Insert(0, label=100)"]
        StdInsert2["Insert(1, label=100)"]
        StdCheck["CheckLabel(100)"]
        
        StdInsert1 --> StdOK["✓ label_table_[0] = 100<br/>label_remap_[100] = 0"]
        StdInsert2 --> StdCheck
        StdCheck --> StdReject["✗ Duplicate rejected<br/>Add to failed_ids"]
    end
    
    subgraph "Duplicate Mode (compress_duplicate_data_ = true)"
        DupInsert1["Insert(0, label=100)"]
        DupInsert2["Insert(1, label=100)"]
        
        DupInsert1 --> DupOK1["✓ label_table_[0] = 100<br/>label_remap_[100] = 0"]
        DupInsert2 --> DupOK2["✓ label_table_[1] = 100<br/>label_remap_[100] = 0 (unchanged)"]
        
        DupOK2 --> DupNote["Reverse lookup returns<br/>first occurrence (inner_id=0)<br/>Forward lookup works for both"]
    end
```

**Diagram: Duplicate Label Handling Modes**

**Sources:** [src/algorithm/hgraph.cpp:57](), [tests/test_hgraph.cpp:475-476]()

---

## Thread Safety and Concurrency

The LabelTable is accessed from multiple threads during concurrent operations (Add, Search, UpdateId). Indexes using LabelTable employ multiple levels of synchronization:

### Locking Strategy

```mermaid
graph TB
    subgraph "Index-Level Mutexes (HGraph example)"
        global_mutex["global_mutex_<br/>shared_mutex<br/>Protects overall index state"]
        add_mutex["add_mutex_<br/>shared_mutex<br/>Serializes Add operations"]
        label_lookup_mutex["label_lookup_mutex_<br/>shared_mutex<br/>Protects LabelTable access"]
    end
    
    subgraph "Concurrent Operations"
        ConcurrentAdd["Multiple Add Threads"]
        ConcurrentSearch["Multiple Search Threads"]
        UpdateOp["UpdateId/UpdateVector"]
    end
    
    subgraph "LabelTable Operations"
        Insert["Insert(inner_id, label)"]
        GetLabelById["GetLabelById(inner_id)"]
        GetIdByLabel["GetIdByLabel(label)"]
        CheckLabel["CheckLabel(label)"]
    end
    
    ConcurrentAdd -->|"scoped_lock"| add_mutex
    ConcurrentAdd -->|"scoped_lock"| label_lookup_mutex
    add_mutex --> Insert
    label_lookup_mutex --> Insert
    label_lookup_mutex --> CheckLabel
    
    ConcurrentSearch -->|"read operations<br/>no lock needed"| GetLabelById
    
    UpdateOp -->|"scoped_lock"| label_lookup_mutex
    label_lookup_mutex --> GetIdByLabel
    
    style label_lookup_mutex fill:#fff,stroke:#333,stroke-width:2px
```

**Diagram: Multi-Level Locking for LabelTable Access**

### Locking Patterns in Different Operations

| Operation | Locks Required | Pattern | Example Code |
|-----------|---------------|---------|--------------|
| **Add (with new label)** | `add_mutex_` + `label_lookup_mutex_` | Exclusive | [hgraph.cpp:238-248]() |
| **CheckLabel** | `label_lookup_mutex_` | Exclusive (during critical path) | [hgraph.cpp:245-246]() |
| **Search (GetLabelById)** | None (read-only) | Lock-free | [hgraph.cpp:417]() |
| **UpdateId** | `label_lookup_mutex_` | Exclusive | Tests |
| **Serialize** | `global_mutex_` (index-level) | Shared read | [hgraph.cpp:742-773]() |

**Sources:** [src/algorithm/hgraph.cpp:238-248](), [src/algorithm/hgraph.cpp:357-360](), [src/algorithm/hgraph.h:357-360](), [src/algorithm/ivf.cpp:394-405](), [src/algorithm/brute_force.cpp:86-95]()

---

## Serialization and Deserialization

### Standard Serialization Format

The LabelTable is serialized as part of the index serialization process. In newer versions (v0.15+), it has a dedicated section in the serialization stream.

```mermaid
graph TB
    subgraph "Serialization (v0.15+)"
        SerStart["Serialize() call"]
        CheckMode{{"compress_duplicate_data_?"}}
        
        StandardSer["Standard Mode<br/>serialize_label_info()"]
        DupSer["Duplicate Mode<br/>label_table_->Serialize()"]
        
        SerStart --> CheckMode
        CheckMode -->|"false"| StandardSer
        CheckMode -->|"true"| DupSer
        
        StandardSer --> WriteVec["Write label_table_<br/>as Vector&lt;LabelType&gt;"]
        WriteVec --> WriteSize["Write label_remap_ size"]
        WriteSize --> WriteMap["Write each<br/>(key, value) pair"]
        
        DupSer --> DupMethod["Custom Serialize()<br/>with duplicate handling"]
    end
    
    subgraph "Deserialization"
        DeserStart["Deserialize() call"]
        ReadMode{{"compress_duplicate_data_?"}}
        
        StandardDeser["deserialize_label_info()"]
        DupDeser["label_table_->Deserialize()"]
        
        DeserStart --> ReadMode
        ReadMode -->|"false"| StandardDeser
        ReadMode -->|"true"| DupDeser
        
        StandardDeser --> ReadVec["Read Vector&lt;LabelType&gt;<br/>into label_table_"]
        ReadVec --> ReadSize["Read label_remap_ size"]
        ReadSize --> ReadPairs["Read each pair<br/>reconstruct map"]
    end
```

**Diagram: LabelTable Serialization Flow**

### Old Format (v0.14)

Prior to v0.15, LabelTable was serialized inline with basic index info:

```cpp
// v0.14 serialization (simplified)
StreamWriter::WriteVector(writer, this->label_table_->label_table_);
uint64_t size = this->label_table_->label_remap_.size();
StreamWriter::WriteObj(writer, size);
for (const auto& pair : this->label_table_->label_remap_) {
    StreamWriter::WriteObj(writer, pair.first);   // LabelType
    StreamWriter::WriteObj(writer, pair.second);  // InnerIdType
}
```

### New Format (v0.15+)

In v0.15+, LabelTable serialization is abstracted into `serialize_label_info()` and `deserialize_label_info()`, with support for compression modes:

```cpp
// v0.15+ serialization
void serialize_label_info(StreamWriter& writer) const {
    if (this->label_table_->CompressDuplicateData()) {
        this->label_table_->Serialize(writer);  // Custom format
        return;
    }
    // Standard format: Vector + HashMap
    StreamWriter::WriteVector(writer, this->label_table_->label_table_);
    // ... write label_remap_
}
```

**Sources:** [src/algorithm/hgraph.cpp:633-641](), [src/algorithm/hgraph.cpp:742-773](), [src/algorithm/hgraph.cpp:758-773](), [src/algorithm/hgraph.cpp:830-908]()

---

## Usage Patterns Across Indexes

### Build-Time Usage

```mermaid
graph LR
    subgraph "HGraph Build"
        HGBuild["Build(dataset)"]
        HGTrain["Train quantizers"]
        HGInsert["For each vector:<br/>inner_id = get_unique_inner_ids()<br/>CheckLabel(label)<br/>Insert(inner_id, label)"]
        HGBuildGraph["Construct graphs"]
    end
    
    subgraph "IVF Build"
        IVFBuild["Build(dataset)"]
        IVFTrain["Train(dataset)<br/>partition_strategy_"]
        IVFAdd["Add(dataset)"]
        IVFInsert["For each vector:<br/>inner_id = total_elements_++<br/>Insert(inner_id, label)"]
    end
    
    subgraph "BruteForce Build"
        BFBuild["Build(dataset)"]
        BFTrain["Train(dataset)"]
        BFAdd["Add(dataset)"]
        BFInsert["For each vector:<br/>CheckLabel(label)<br/>inner_id = total_count_++<br/>Insert(inner_id, label)"]
    end
    
    HGBuild --> HGTrain
    HGTrain --> HGInsert
    HGInsert --> HGBuildGraph
    
    IVFBuild --> IVFTrain
    IVFTrain --> IVFAdd
    IVFAdd --> IVFInsert
    
    BFBuild --> BFTrain
    BFTrain --> BFAdd
    BFAdd --> BFInsert
```

**Diagram: LabelTable Usage During Index Construction**

### Search-Time Usage

```mermaid
sequenceDiagram
    participant User
    participant Index
    participant Search as "Search Logic"
    participant LabelTable
    participant Result as "Result Dataset"
    
    User->>Index: KnnSearch(query, k, params)
    Index->>Search: Execute graph traversal
    Note over Search: Collect top-k candidates<br/>as InnerIdType values
    
    Search->>Search: Build result heap<br/>(distance, inner_id) pairs
    
    loop For each result
        Search->>LabelTable: GetLabelById(inner_id)
        LabelTable-->>Search: external_id (LabelType)
        Search->>Result: Add (external_id, distance)
    end
    
    Result-->>User: Dataset with external IDs
```

**Diagram: LabelTable Role in Search Result Translation**

**Sources:** [src/algorithm/hgraph.cpp:415-425](), [src/algorithm/ivf.cpp:467-476](), [src/algorithm/brute_force.cpp:258-268]()

### Update Operations

| Operation | LabelTable Methods | Index Examples |
|-----------|-------------------|----------------|
| **UpdateId** | `GetIdByLabel(old_id)` → `Remove(old_id)` → `Insert(inner_id, new_id)` | HGraph, tests |
| **UpdateVector** | `GetIdByLabel(id)` → access vector storage at `inner_id` | HGraph |
| **CheckIdExist** | `CheckLabel(id)` | All indexes |
| **Remove** | `GetIdByLabel(id)` → `Remove(id)` (optionally to tombstone table) | BruteForce, HGraph (with tombstones) |

**Sources:** [tests/test_index.cpp:91-171](), [tests/test_index.cpp:173-285](), [src/algorithm/brute_force.cpp:149-177]()

---

## Integration Examples

### HGraph Integration

HGraph is the most sophisticated user of LabelTable, leveraging both tombstone support and duplicate compression:

```
Configuration:
- compress_duplicate_data_ = hgraph_param->support_duplicate
- support_tombstone_ = hgraph_param->support_tombstone

Key usage points:
1. Build: Insert mappings for all vectors [hgraph.cpp:143-166]
2. Add: Check for duplicates, insert new mappings [hgraph.cpp:228-274]
3. Search: Translate internal IDs to external [hgraph.cpp:415-428]
4. UpdateId: Remove old mapping, insert new [tests]
5. Tombstone recovery: try_recover_tombstone() [hgraph.cpp:228-235]
6. Serialization: serialize_label_info() / deserialize_label_info() [hgraph.cpp:742-773]
```

### IVF Integration

IVF uses LabelTable for straightforward external-to-internal mapping:

```
Configuration:
- Standard mode (no duplicates, no tombstones)

Key usage points:
1. Add: Sequential inner_id assignment [ivf.cpp:399-405]
2. Search: Batch translation after bucket scanning [ivf.cpp:467-476]
3. GetIdByLabel: For attribute updates [ivf.cpp:536-545]
4. Serialization: Part of IVF serialization stream [ivf.cpp:556-616]
```

### BruteForce Integration

BruteForce demonstrates both standard and tombstone-free deletion:

```
Configuration:
- Standard mode by default
- support_tombstone_ configurable

Key usage points:
1. Add: CheckLabel + Insert with collision detection [brute_force.cpp:86-103]
2. Remove: Hard delete with element swap (when no tombstones) [brute_force.cpp:149-177]
3. Search: Simple GetLabelById translation [brute_force.cpp:258-268]
4. Serialization: Inline with index data [brute_force.cpp:290-311]
```

**Sources:** [src/algorithm/hgraph.cpp:45-104](), [src/algorithm/ivf.cpp:240-275](), [src/algorithm/brute_force.cpp:38-47]()

---

## Performance Considerations

### Memory Footprint

| Component | Memory per Element | Notes |
|-----------|-------------------|-------|
| `label_table_` | 8 bytes (LabelType) | Dense vector, O(n) where n = max inner_id |
| `label_remap_` | ~24 bytes | HashMap overhead: key (8) + value (4-8) + pointers (~8-16) |
| **Total per mapping** | ~32 bytes | Estimated, varies by allocator |

### Lookup Performance

- **Forward lookup (InnerIdType → LabelType):** O(1) array access, ~1-2 CPU cycles
- **Reverse lookup (LabelType → InnerIdType):** O(1) hash table lookup, ~10-20 CPU cycles
- **Existence check:** O(1) hash table lookup

### Scalability Notes

- The `label_table_` vector grows to accommodate the highest internal ID, which may waste memory if IDs are not contiguous (especially after deletions without tombstone reuse)
- The `label_remap_` hash map has efficient memory usage proportional to the actual number of active mappings
- Duplicate support does not significantly increase memory as only the first occurrence is stored in `label_remap_`

**Sources:** [src/algorithm/hgraph.cpp:465-467]() (memory estimation), [src/algorithm/brute_force.cpp:49-53]() (memory estimation)

---

## Error Handling

### Common Failure Scenarios

| Scenario | Detection Method | Response |
|----------|------------------|----------|
| **Duplicate label during Add** | `CheckLabel(label)` returns `true` | Add to `failed_ids` vector, skip insertion |
| **Invalid label during Update** | `GetIdByLabel(label)` throws or returns invalid | Return `tl::unexpected(Error)` |
| **Label not found during Remove** | `CheckLabel(label)` returns `false` | Throw exception or return error |
| **Serialization size mismatch** | Size validation during deserialization | Throw `VsagException` |

### Example Error Flow (from HGraph)

```cpp
// Duplicate detection during Add
for (int64_t i = 0; i < total; ++i) {
    auto label = labels[i];
    if (this->label_table_->CheckLabel(label)) {
        failed_ids.emplace_back(label);  // User-visible error
        continue;
    }
    // ... proceed with insertion
}
```

**Sources:** [src/algorithm/hgraph.cpp:143-147](), [src/algorithm/brute_force.cpp:89-90](), [tests/test_index.cpp:132-147]()

---

## Testing Strategies

The LabelTable system is tested extensively through index-level tests that verify:

1. **ID consistency:** After Build/Add, verify that search results return correct external IDs [tests/test_index.cpp:404-442]()
2. **Duplicate handling:** Build with duplicate IDs, verify failed_ids list [tests/test_hgraph.cpp:475-476]()
3. **UpdateId correctness:** Update IDs, verify search results reflect changes [tests/test_index.cpp:91-171]()
4. **Serialization round-trip:** Serialize → Deserialize → verify ID mappings intact [tests/test_index.cpp:182-208]()
5. **Concurrent access:** Multiple threads Add/Search, verify no corruption [tests/test_index.cpp:211-250]()
6. **Tombstone recovery:** Remove → Re-add same label → verify slot reuse [tests]()
7. **GetMinAndMaxId:** Verify correct min/max external ID tracking [tests/test_index.cpp:177-179]()

**Sources:** [tests/test_index.cpp](), [tests/test_hgraph.cpp](), [tests/test_ivf.cpp](), [tests/test_brute_force.cpp]()

---

# Page: Performance Optimizations

# Performance Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/vsag/index.h](include/vsag/index.h)
- [include/vsag/index_features.h](include/vsag/index_features.h)
- [src/algorithm/hgraph.cpp](src/algorithm/hgraph.cpp)
- [src/algorithm/hgraph.h](src/algorithm/hgraph.h)
- [src/algorithm/inner_index_interface.cpp](src/algorithm/inner_index_interface.cpp)
- [src/algorithm/inner_index_interface.h](src/algorithm/inner_index_interface.h)
- [src/index/index_impl.h](src/index/index_impl.h)
- [src/quantization/computer.h](src/quantization/computer.h)
- [src/quantization/fp32_quantizer.h](src/quantization/fp32_quantizer.h)
- [src/quantization/fp32_quantizer_test.cpp](src/quantization/fp32_quantizer_test.cpp)
- [src/quantization/quantizer.h](src/quantization/quantizer.h)
- [src/quantization/quantizer_test.h](src/quantization/quantizer_test.h)
- [src/simd/CMakeLists.txt](src/simd/CMakeLists.txt)
- [src/simd/avx.cpp](src/simd/avx.cpp)
- [src/simd/avx2.cpp](src/simd/avx2.cpp)
- [src/simd/avx512.cpp](src/simd/avx512.cpp)
- [src/simd/fp32_simd.h](src/simd/fp32_simd.h)
- [src/simd/generic.cpp](src/simd/generic.cpp)
- [src/simd/simd.h](src/simd/simd.h)
- [src/simd/sse.cpp](src/simd/sse.cpp)
- [tests/test_hgraph.cpp](tests/test_hgraph.cpp)
- [tests/test_index.cpp](tests/test_index.cpp)
- [tests/test_index.h](tests/test_index.h)

</details>



VSAG achieves state-of-the-art performance through a comprehensive optimization strategy that spans multiple architectural layers. The system delivers over 2x throughput compared to the previous state-of-the-art (Glass) and over 4x compared to baseline implementations (HNSWLIB) at 90% recall on standard benchmarks.

This page provides an overview of the four primary optimization pillars that enable VSAG's performance characteristics. Each pillar is documented in detail in its respective subsection.

## Performance Architecture Overview

VSAG achieves high performance through a three-layer optimization stack, with additional partitioning and concurrency strategies applied at the index level.

**Three-Layer Optimization Stack:**

```mermaid
graph TB
    subgraph "Application Layer"
        Query["Query Vector"]
        Index["Index Algorithm<br/>HGraph, HNSW, IVF"]
    end
    
    subgraph "Layer 1: SIMD Compute Optimization"
        SimdDispatch["SimdComputeInterface<br/>Runtime dispatch"]
        AVX512["avx512::FP32ComputeIP<br/>avx512::FP32ComputeL2Sqr"]
        AVX2["avx2::FP32ComputeIP<br/>avx2::FP32ComputeL2Sqr"]
        SSE["sse::FP32ComputeIP<br/>sse::FP32ComputeL2Sqr"]
        Generic["generic::FP32ComputeIP<br/>generic::FP32ComputeL2Sqr"]
        
        SimdDispatch --> AVX512
        AVX512 -.fallback.-> AVX2
        AVX2 -.fallback.-> SSE
        SSE -.fallback.-> Generic
    end
    
    subgraph "Layer 2: Quantization/Compression"
        QuantizerInterface["Quantizer<T>"]
        FP32Quant["FP32Quantizer"]
        SQ8Quant["SQ8Quantizer"]
        SQ4Quant["SQ4Quantizer"]
        PQQuant["PQQuantizer"]
        RaBitQQuant["RaBitQQuantizer"]
        Computer["Computer<T><br/>distance computation"]
        
        QuantizerInterface --> FP32Quant
        QuantizerInterface --> SQ8Quant
        QuantizerInterface --> SQ4Quant
        QuantizerInterface --> PQQuant
        QuantizerInterface --> RaBitQQuant
        SQ8Quant --> Computer
        SQ4Quant --> Computer
    end
    
    subgraph "Layer 3: I/O and Memory Management"
        BasicIO["BasicIO<T> CRTP"]
        MemoryIO["MemoryIO<br/>Contiguous memory"]
        BlockIO["MemoryBlockIO<br/>Fixed-size blocks"]
        MMapIO["MMap<br/>File-backed memory"]
        BlockMgr["BlockManager<br/>power-of-2 allocation"]
        
        BasicIO --> MemoryIO
        BasicIO --> BlockIO
        BasicIO --> MMapIO
        BlockIO --> BlockMgr
    end
    
    subgraph "Cross-cutting Concerns"
        Partition["Partitioning<br/>IVFNearestPartition<br/>GNOIMIPartition<br/>See Section 4.2"]
        Concurrency["Concurrency<br/>PointsMutex<br/>SafeThreadPool<br/>See Section 4.4"]
    end
    
    Query --> Index
    Index --> SimdDispatch
    Index --> QuantizerInterface
    Index --> BasicIO
    Index --> Partition
    Index --> Concurrency
    
    Computer --> SimdDispatch
```

**Optimization Layer Responsibilities:**

| Layer | Purpose | Key Components | Performance Impact |
|-------|---------|----------------|-------------------|
| **SIMD** | Vectorized distance computation | `FP32ComputeIP`, `FP32ComputeL2Sqr`, batch operations | 4-16x throughput vs scalar |
| **Quantization** | Memory compression, fast approximate search | `SQ8Quantizer`, `SQ4Quantizer`, `PQQuantizer`, `RaBitQQuantizer` | 4-32x memory reduction |
| **I/O** | Data layout and access patterns | `MemoryIO`, `MemoryBlockIO`, `BlockManager` | Cache-line alignment, reduced fragmentation |

Sources: [src/simd/simd.h:22-36](), [src/quantization/quantizer.h:28-46](), [src/algorithm/hgraph.cpp:59-103](), [src/simd/CMakeLists.txt:78-86]()

## Benchmark Results

VSAG's optimizations translate to significant performance improvements on standard benchmarks:

| Comparison | Dataset | Configuration | Performance Improvement |
|------------|---------|---------------|------------------------|
| VSAG vs Glass | GIST-960-euclidean | 90% recall, --parallelism 31 | **2x QPS** |
| VSAG vs HNSWLIB | GIST-960-euclidean | 90% recall, --parallelism 31 | **4x QPS** |

**Test Environment:**
- Hardware: AWS r6i.16xlarge instance
- Configuration: Single CPU, hyperthreading disabled, parallelism=31
- Benchmark framework: [ann-benchmarks.com](https://ann-benchmarks.com/)

Sources: [README.md:25-31]()

## Layer 1: SIMD Compute Optimization

VSAG achieves computational efficiency through vectorized SIMD (Single Instruction, Multiple Data) instructions. The system implements a hierarchical fallback chain that automatically selects the optimal instruction set based on runtime CPU detection.

**SIMD Function Dispatch Hierarchy:**

```mermaid
graph TB
    subgraph "Runtime Dispatch"
        GetSIMDStatus["GetSIMDStatus()<br/>CPU detection via cpuinfo"]
        DispatchTable["Function Pointer Table<br/>L2Sqr, InnerProduct, etc."]
    end
    
    subgraph "AVX512 Implementation"
        AVX512IP["avx512::FP32ComputeIP<br/>__m512 sum (16 floats)<br/>_mm512_fmadd_ps<br/>Loop unroll: 4 accumulators"]
        AVX512L2["avx512::FP32ComputeL2Sqr<br/>__m512 sum (16 floats)<br/>_mm512_sub_ps + _mm512_fmadd_ps"]
        AVX512Batch["avx512::FP32ComputeIPBatch4<br/>Process 4 vectors simultaneously"]
    end
    
    subgraph "AVX2 Implementation"
        AVX2IP["avx2::FP32ComputeIP<br/>__m256 sum (8 floats)<br/>_mm256_fmadd_ps"]
        AVX2L2["avx2::FP32ComputeL2Sqr<br/>__m256 sum (8 floats)"]
        AVX2Batch["avx2::FP32ComputeIPBatch4"]
    end
    
    subgraph "SSE Implementation"
        SSEIP["sse::FP32ComputeIP<br/>__m128 sum (4 floats)<br/>_mm_mul_ps + _mm_add_ps"]
        SSEL2["sse::FP32ComputeL2Sqr<br/>__m128 sum (4 floats)"]
    end
    
    subgraph "Generic Fallback"
        GenericIP["generic::FP32ComputeIP<br/>Scalar loop: result += query[i] * codes[i]"]
        GenericL2["generic::FP32ComputeL2Sqr<br/>Scalar loop: result += val * val"]
    end
    
    GetSIMDStatus --> DispatchTable
    
    DispatchTable --> AVX512IP
    AVX512IP -.dim_lt_16.-> AVX2IP
    AVX2IP -.dim_lt_8.-> SSEIP
    SSEIP -.fallback.-> GenericIP
    
    DispatchTable --> AVX512L2
    AVX512L2 -.dim_lt_16.-> AVX2L2
    AVX2L2 -.dim_lt_8.-> SSEL2
    SSEL2 -.fallback.-> GenericL2
    
    DispatchTable --> AVX512Batch
    AVX512Batch -.fallback.-> AVX2Batch
```

**Core SIMD Functions by Category:**

| Category | Function | AVX512 File | Generic Fallback |
|----------|----------|-------------|------------------|
| **Distance** | `FP32ComputeIP` | [src/simd/avx512.cpp:81-127]() | [src/simd/generic.cpp:97-104]() |
| **Distance** | `FP32ComputeL2Sqr` | [src/simd/avx512.cpp:130-185]() | [src/simd/generic.cpp:107-114]() |
| **Batch** | `FP32ComputeIPBatch4` | [src/simd/avx512.cpp:188-242]() | [src/simd/generic.cpp:117-133]() |
| **Batch** | `FP32ComputeL2SqrBatch4` | [src/simd/avx512.cpp:245-301]() | [src/simd/generic.cpp:136-152]() |
| **Quantization** | `SQ8ComputeIP` | [src/simd/sq8_simd.cpp]() | fallback chain |
| **Quantization** | `SQ4ComputeIP` | [src/simd/sq4_simd.cpp]() | fallback chain |
| **RaBitQ** | `RaBitQFloatBinaryIP` | [src/simd/rabitq_simd.cpp]() | fallback chain |

**SIMD Optimization Techniques:**

1. **Loop Unrolling with Multiple Accumulators:** AVX512 implementations use 4 separate `__m512` accumulators to maximize instruction-level parallelism [src/simd/avx512.cpp:86-109]()

2. **Fused Multiply-Add (FMA):** `_mm512_fmadd_ps(a, b, sum)` performs `sum += a * b` in a single instruction, reducing latency [src/simd/avx512.cpp:105]()

3. **Dimension-based Fallback:** If `dim < 16`, AVX512 functions fall back to AVX2 to avoid overhead [src/simd/avx512.cpp:83-84]()

4. **Batch Processing:** `FP32ComputeIPBatch4` processes 4 code vectors against 1 query simultaneously, amortizing memory loads [src/simd/avx512.cpp:209-220]()

**Performance Characteristics:**

- **AVX512**: 16 floats per operation, ~16x throughput vs scalar
- **AVX2**: 8 floats per operation, ~8x throughput vs scalar  
- **SSE**: 4 floats per operation, ~4x throughput vs scalar
- **Batch operations**: Reduce function call overhead and improve cache locality

For detailed SIMD implementation documentation, see [Section 4.1: SIMD Optimizations](#4.1).

Sources: [src/simd/avx512.cpp:81-127](), [src/simd/avx512.cpp:188-242](), [src/simd/avx2.cpp:109-131](), [src/simd/sse.cpp:109-147](), [src/simd/generic.cpp:97-104](), [src/simd/simd.h:22-36]()

## Layer 2: Quantization and Compression

VSAG employs quantization to reduce memory footprint and enable fast approximate distance computation. The `Quantizer<T>` template provides a uniform interface for different quantization schemes, each with different compression ratios and accuracy trade-offs.

**Quantizer Architecture:**

```mermaid
graph TB
    subgraph "Quantizer Interface"
        QuantizerBase["Quantizer<T> base class<br/>EncodeOne, EncodeBatch<br/>DecodeOne, DecodeBatch<br/>Train, ProcessQuery"]
    end
    
    subgraph "Quantizer Implementations"
        FP32Q["FP32Quantizer<br/>No compression<br/>code_size = dim * 4 bytes"]
        FP16Q["FP16Quantizer<br/>2x compression<br/>code_size = dim * 2 bytes"]
        BF16Q["BF16Quantizer<br/>2x compression<br/>code_size = dim * 2 bytes"]
        SQ8Q["SQ8Quantizer<br/>4x compression<br/>code_size = dim + 8 bytes"]
        SQ4Q["SQ4Quantizer<br/>8x compression<br/>code_size = dim/2 + 8 bytes"]
        PQQ["PQQuantizer<br/>8-32x compression<br/>code_size = pq_dim * 1 byte"]
        RaBitQQ["RaBitQQuantizer<br/>32x compression<br/>code_size = dim/8 bytes"]
    end
    
    subgraph "Computer for Distance Computation"
        ComputerInterface["Computer<T><br/>template instantiated per quantizer"]
        ComputeImpl["ComputeWithCodes(query, codes, count)<br/>Uses SIMD functions:<br/>SQ8ComputeIP, SQ4ComputeIP, etc."]
    end
    
    QuantizerBase --> FP32Q
    QuantizerBase --> FP16Q
    QuantizerBase --> BF16Q
    QuantizerBase --> SQ8Q
    QuantizerBase --> SQ4Q
    QuantizerBase --> PQQ
    QuantizerBase --> RaBitQQ
    
    SQ8Q --> ComputerInterface
    SQ4Q --> ComputerInterface
    PQQ --> ComputerInterface
    RaBitQQ --> ComputerInterface
    ComputerInterface --> ComputeImpl
```

**Quantization Methods:**

| Quantizer | Compression Ratio | Code Size Formula | Training Required | SIMD Support |
|-----------|------------------|-------------------|-------------------|--------------|
| `FP32Quantizer` | 1x (baseline) | `dim * 4` | No | Yes |
| `FP16Quantizer` | 2x | `dim * 2` | No | Yes |
| `BF16Quantizer` | 2x | `dim * 2` | No | Yes |
| `SQ8Quantizer` | 4x | `dim + 8` | Yes (min/max) | Yes |
| `SQ4Quantizer` | 8x | `dim/2 + 8` | Yes (min/max) | Yes |
| `PQQuantizer` | 8-32x | `pq_dim * 1` | Yes (k-means) | Yes |
| `RaBitQQuantizer` | 32x | `dim/8` | Yes (PCA, FHT) | Yes |

**Quantizer Workflow:**

```mermaid
graph LR
    subgraph "Training Phase"
        TrainData["Training Vectors<br/>Train(data, count)"]
        LearnParams["Learn Parameters<br/>SQ8: min/max<br/>PQ: codebook<br/>RaBitQ: rotation matrix"]
        TrainData --> LearnParams
    end
    
    subgraph "Encoding Phase"
        OrigVector["Original Vector<br/>float32[dim]"]
        EncodeOne["EncodeOne(vector, codes)<br/>Quantize to compressed format"]
        CompressedCode["Compressed Code<br/>uint8_t[code_size]"]
        OrigVector --> EncodeOne
        EncodeOne --> CompressedCode
    end
    
    subgraph "Search Phase"
        QueryVector["Query Vector"]
        ProcessQuery["ProcessQuery(query)<br/>Preprocess for fast computation"]
        ProcessedQuery["Processed Query<br/>e.g., SQ8: quantized query"]
        ComputeDist["Computer::ComputeWithCodes<br/>Batch distance computation<br/>Uses SIMD: SQ8ComputeIP, etc."]
        Distances["Distance Results"]
        
        QueryVector --> ProcessQuery
        ProcessQuery --> ProcessedQuery
        ProcessedQuery --> ComputeDist
        CompressedCode --> ComputeDist
        ComputeDist --> Distances
    end
```

**Two-Tier Strategy in HGraph:**

HGraph uses a two-tier quantization strategy to balance search speed and accuracy:

1. **Base Codes** (`basic_flatten_codes_`): Fast approximate search
   - Typically SQ8 or SQ4 for 4-8x compression
   - Used during graph traversal
   - Referenced in [src/algorithm/hgraph.cpp:60-61]()

2. **Precise Codes** (`high_precise_codes_`): High-accuracy reordering
   - Typically FP32 or FP16
   - Used for final top-k reranking
   - Referenced in [src/algorithm/hgraph.cpp:63-65]()

**Quantizer Key Methods:**

| Method | Purpose | Code Reference |
|--------|---------|----------------|
| `Train(data, count)` | Learn quantization parameters from training data | [src/quantization/quantizer.h:44-46]() |
| `EncodeOne(vector, codes)` | Compress single vector to quantized representation | [src/quantization/quantizer.h:52-54]() |
| `EncodeBatch(vectors, codes, count)` | Batch encode multiple vectors | [src/quantization/quantizer.h:62-64]() |
| `DecodeOne(codes, vector)` | Decompress code back to approximate vector | [src/quantization/quantizer.h:73-75]() |
| `ProcessQuery(query, processed)` | Preprocess query for fast distance computation | [src/quantization/quantizer.h:81-83]() |

**Computer Class for Distance Computation:**

The `Computer<T>` class provides optimized batch distance computation for quantized codes:

```cpp
Computer<QuantizerType> computer(quantizer, allocator);
computer.ComputeWithCodes(
    processed_query,  // Preprocessed query
    codes,            // Batch of quantized codes
    count,            // Number of codes
    results           // Output distances
);
```

Implementation reference: [src/quantization/computer.h:38-60]()

Sources: [src/quantization/quantizer.h:28-130](), [src/quantization/computer.h:38-60](), [src/algorithm/hgraph.cpp:60-65](), [tests/test_hgraph.cpp:98-109]()

## Layer 3: I/O and Memory Management

VSAG implements specialized I/O abstractions and memory management to optimize cache utilization, reduce allocation overhead, and support different storage backends.

**I/O Abstraction Hierarchy:**

```mermaid
graph TB
    subgraph "BasicIO CRTP Template"
        BasicIOTemplate["BasicIO<T> CRTP base<br/>read(offset, buf)<br/>write(offset, buf)<br/>resize(new_size)"]
    end
    
    subgraph "Concrete I/O Implementations"
        MemoryIO["MemoryIO<br/>Single contiguous allocation<br/>std::vector<uint8_t> data"]
        BlockIO["MemoryBlockIO<br/>Fixed-size blocks (e.g., 2MB)<br/>std::vector<Block*> blocks"]
        MMapIO["MMap<br/>File-backed memory mapping<br/>mmap() system call"]
    end
    
    subgraph "Storage Use Cases"
        FlattenInterface["FlattenInterface<br/>Vector storage<br/>Uses BasicIO for codes"]
        GraphInterface["GraphInterface<br/>Graph neighbor arrays<br/>Uses BasicIO for edges"]
        ExtraInfoInterface["ExtraInfoInterface<br/>Metadata storage"]
    end
    
    subgraph "Block Management"
        BlockManager["BlockManager<br/>Power-of-2 allocation<br/>resize_increase_count_bit_"]
        BlockAlloc["Allocate blocks in batches<br/>Reduce malloc() calls"]
    end
    
    BasicIOTemplate --> MemoryIO
    BasicIOTemplate --> BlockIO
    BasicIOTemplate --> MMapIO
    
    MemoryIO --> FlattenInterface
    BlockIO --> FlattenInterface
    BlockIO --> GraphInterface
    MMapIO --> FlattenInterface
    
    BlockIO --> BlockManager
    BlockManager --> BlockAlloc
```

**I/O Implementation Comparison:**

| Implementation | Memory Layout | Allocation Strategy | Use Case | Resizing |
|----------------|---------------|---------------------|----------|----------|
| `MemoryIO` | Single contiguous buffer | One `malloc()` | Small datasets, simple access | Copy entire buffer |
| `MemoryBlockIO` | Array of fixed-size blocks | Batch `malloc()` per block | Large dynamic datasets | Allocate new blocks |
| `MMap` | File-backed mapping | `mmap()` system call | Persistent storage, large datasets | Extend file, remap |

**Power-of-2 Block Allocation:**

HGraph uses power-of-2 allocation to reduce fragmentation and optimize for dynamic growth:

```mermaid
graph LR
    subgraph "Resize Strategy"
        CurrentSize["Current Size<br/>e.g., 1000 vectors"]
        CalcNextSize["next_multiple_of_power_of_two<br/>resize_increase_count_bit_ = 10<br/>increase = 2^10 = 1024"]
        NextSize["Next Size<br/>= 2048 vectors (2 * 1024)"]
        AllocBlocks["Allocate Blocks<br/>block_size = 2MB<br/>allocate enough blocks"]
        
        CurrentSize --> CalcNextSize
        CalcNextSize --> NextSize
        NextSize --> AllocBlocks
    end
```

**HGraph Block Size Calculation:**

The block size is determined by the maximum of all component sizes:

```cpp
auto block_size_per_vector = basic_flatten_codes_->code_size_;
block_size_per_vector = std::max(
    block_size_per_vector,
    static_cast<uint32_t>(bottom_graph_->maximum_degree_ * sizeof(InnerIdType))
);
if (use_reorder_) {
    block_size_per_vector = std::max(block_size_per_vector, high_precise_codes_->code_size_);
}
```

Reference: [src/algorithm/hgraph.cpp:73-80]()

**Cache Optimization Techniques:**

1. **Cache-line Alignment:** 64-byte alignment for AVX512 operations
   - Macro: `PORTABLE_ALIGN64` [src/simd/avx512.cpp:24-25]()
   - Ensures vectors align with CPU cache lines

2. **Software Prefetch:** Explicit prefetch instructions
   - Used in graph traversal to prefetch neighbors
   - Reduces memory access latency

3. **Contiguous Storage:** Block-based allocation maintains locality
   - Vectors within a block are contiguous
   - Improves sequential access performance

**Memory Estimation:**

HGraph provides memory estimation for capacity planning:

```cpp
uint64_t EstimateMemory(uint64_t num_elements) const;
```

Calculation includes:
- Base codes: `basic_flatten_codes_->code_size_ * element_count`
- Bottom graph: `(bottom_graph_->maximum_degree_ + 1) * sizeof(InnerIdType) * element_count`
- Precise codes (if reordering): `high_precise_codes_->code_size_ * element_count`
- Label map: `element_count * (sizeof(std::pair<LabelType, InnerIdType>) + 2 * sizeof(void*))`

Reference: [src/algorithm/hgraph.cpp:897-944]()

For detailed memory management documentation, see [Section 4.3: Memory Management](#4.3).

Sources: [src/algorithm/hgraph.cpp:73-103](), [src/algorithm/hgraph.cpp:897-944](), [src/simd/avx512.cpp:24-25]()

## Cross-Cutting Optimization: Partitioning Strategies

Beyond the three core optimization layers, VSAG employs intelligent partitioning strategies to reduce search space and improve query performance. These strategies are index-specific optimizations that work in conjunction with the three layers.

**Partitioning Approaches in VSAG:**

```mermaid
graph TB
    subgraph "IVF Partitioning Classes"
        PartitionInterface["Partition base interface<br/>ClassifyDatas(vectors, partitions)<br/>GetClusterDistance(query)"]
        NearestPartition["IVFNearestPartition<br/>Assign to nearest centroid<br/>Uses L2 or IP distance"]
        GNOIMIPartition["GNOIMIPartition<br/>Multi-assignment strategy<br/>Vector in multiple buckets"]
    end
    
    subgraph "IVF Bucket Structure"
        Centroids["Cluster Centroids<br/>Learned via k-means<br/>num_clusters = nlist"]
        Buckets["Buckets (Inverted Lists)<br/>bucket_id -> vector_ids<br/>Store quantized codes"]
        Search["Bucket Selection<br/>Select top nprobe buckets<br/>by distance to query"]
    end
    
    subgraph "SINDI Window Partitioning"
        SINDIIndex["SINDI sparse index"]
        Windows["Windows<br/>Partition by term ranges<br/>window_size parameter"]
        InvertedLists["Term Inverted Lists<br/>term_id -> posting list<br/>SparseTermDataCell"]
    end
    
    PartitionInterface --> NearestPartition
    PartitionInterface --> GNOIMIPartition
    NearestPartition --> Centroids
    Centroids --> Buckets
    Buckets --> Search
    
    SINDIIndex --> Windows
    Windows --> InvertedLists
```

**IVF Partition Parameters:**

| Parameter | Purpose | Impact on Performance | Typical Values |
|-----------|---------|----------------------|----------------|
| `nlist` | Number of clusters/buckets | More partitions = finer granularity | 256-4096 |
| `nprobe` | Number of buckets to search | Higher = better recall, slower search | 8-128 |
| `partition_type` | Assignment strategy | Nearest vs. multi-assignment | `nearest`, `gnoimi` |

**SINDI Partition Parameters:**

| Parameter | Purpose | Impact on Performance | Typical Values |
|-----------|---------|----------------------|----------------|
| `window_size` | Terms per window | Larger = more candidates per query | 4-16 |
| `term_limit` | Max terms to process | Controls recall-latency trade-off | 100-1000 |

**Partitioning Search Flow:**

```mermaid
graph LR
    subgraph "IVF Search"
        Query["Query Vector"]
        ComputeDist["Compute distances to centroids<br/>FP32ComputeIP(query, centroid)"]
        SelectBuckets["Select top nprobe buckets<br/>by distance"]
        ScanBuckets["Scan selected buckets<br/>distance computation on codes"]
        Results["Top-k results"]
        
        Query --> ComputeDist
        ComputeDist --> SelectBuckets
        SelectBuckets --> ScanBuckets
        ScanBuckets --> Results
    end
```

**Performance Impact:**

- **Complexity Reduction:** Reduces search space from O(N) to O(N/nlist * nprobe)
- **Cache Efficiency:** Scanning fewer buckets improves cache hit rate
- **Parallelization:** Independent bucket scans can be parallelized
- **Memory Access:** Clustered data improves memory access patterns

**Integration with Three-Layer Stack:**

1. **SIMD Layer:** Centroid distance computation uses `FP32ComputeIP`
2. **Quantization Layer:** Bucket vectors stored as quantized codes (SQ8, PQ)
3. **I/O Layer:** Buckets stored using `MemoryBlockIO` for efficient access

For detailed partitioning implementation documentation, see [Section 4.2: Partitioning Strategies](#4.2).

Sources: High-level system diagrams (Diagram 2), [README.md:116-118]()

## Performance Testing and Benchmarking

VSAG includes comprehensive benchmarking infrastructure to validate and measure performance improvements:

### SIMD Benchmark Framework

The testing framework in [src/simd/rabitq_simd_test.cpp]() provides systematic performance evaluation:

- Accuracy testing across all SIMD implementations
- Performance benchmarks using Catch2 benchmark framework
- Cross-platform validation (x86, ARM, generic)
- Automated testing of optimization correctness

**Benchmark Example Structure:**
```cpp
BENCHMARK_ADVANCED("avx512::RaBitQFloatBinaryIP") {
    for (int i = 0; i < count; ++i) {
        avx512::RaBitQFloatBinaryIP(query, bits, dim, inv_sqrt_d);
    }
    return;
}
```

Sources: [src/simd/rabitq_simd_test.cpp:176-204](), [src/simd/rabitq_simd_test.cpp:87-116]()

---

# Page: SIMD Optimizations

# SIMD Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/simd/CMakeLists.txt](src/simd/CMakeLists.txt)
- [src/simd/avx.cpp](src/simd/avx.cpp)
- [src/simd/avx2.cpp](src/simd/avx2.cpp)
- [src/simd/avx512.cpp](src/simd/avx512.cpp)
- [src/simd/fp32_simd.h](src/simd/fp32_simd.h)
- [src/simd/generic.cpp](src/simd/generic.cpp)
- [src/simd/simd.h](src/simd/simd.h)
- [src/simd/sse.cpp](src/simd/sse.cpp)

</details>



This page documents VSAG's SIMD (Single Instruction Multiple Data) acceleration system, which provides architecture-specific optimized implementations of vector operations. The SIMD system implements a hierarchical fallback chain across CPU instruction set extensions (AVX512 → AVX2 → AVX → SSE → Generic C++) to maximize performance on available hardware. For information about vector storage and quantization schemes, see [Vector Storage (FlattenInterface)](#3.1). For build system configuration, see [Build System](#5.1).

## System Architecture

The SIMD system is organized into independent implementation layers, each targeting a specific CPU instruction set. At runtime, operations automatically select the best available implementation through a fallback chain.

### Hierarchical Fallback Chain

```mermaid
graph TD
    Query["Vector Operation Request<br/>(e.g., FP32ComputeIP)"]
    
    AVX512["vsag::avx512 Namespace<br/>src/simd/avx512.cpp<br/>Processes 16 floats per iteration"]
    AVX2["vsag::avx2 Namespace<br/>src/simd/avx2.cpp<br/>Processes 8 floats per iteration"]
    AVX["vsag::avx Namespace<br/>src/simd/avx.cpp<br/>Processes 8 floats per iteration"]
    SSE["vsag::sse Namespace<br/>src/simd/sse.cpp<br/>Processes 4 floats per iteration"]
    Generic["vsag::generic Namespace<br/>src/simd/generic.cpp<br/>Pure C++ fallback"]
    
    Query --> AVX512
    AVX512 -->|"dim < 16 or<br/>!ENABLE_AVX512"| AVX2
    AVX2 -->|"dim < 8 or<br/>!ENABLE_AVX2"| AVX
    AVX -->|"dim < 8 or<br/>!ENABLE_AVX"| SSE
    SSE -->|"dim < 4 or<br/>!ENABLE_SSE"| Generic
    
    AVX512 -.->|"handles remainder<br/>elements"| AVX2
    AVX2 -.->|"handles remainder<br/>elements"| AVX
    AVX -.->|"handles remainder<br/>elements"| SSE
    SSE -.->|"handles remainder<br/>elements"| Generic
```

**Sources:** [src/simd/avx512.cpp:82-127](), [src/simd/avx2.cpp:105-126](), [src/simd/avx.cpp:109-130](), [src/simd/sse.cpp:106-127](), [src/simd/generic.cpp:97-104]()

Each implementation processes vectors in chunks appropriate for its instruction set width, then delegates remaining elements to the next lower implementation level. For example, `avx512::FP32ComputeIP` processes elements in groups of 16, then calls `avx2::FP32ComputeIP` for the final 0-15 elements.

### Implementation Organization

The SIMD system uses namespace-based organization to separate implementations:

```mermaid
graph TB
    subgraph "Header Interface"
        MainHeader["include/simd/simd.h<br/>Public API"]
        FP32Header["include/simd/fp32_simd.h"]
        INT8Header["include/simd/int8_simd.h"]
        SQ8Header["include/simd/sq8_simd.h"]
        BF16Header["include/simd/bf16_simd.h"]
        FP16Header["include/simd/fp16_simd.h"]
    end
    
    subgraph "Implementation Files"
        AVX512Impl["src/simd/avx512.cpp<br/>namespace vsag::avx512"]
        AVX2Impl["src/simd/avx2.cpp<br/>namespace vsag::avx2"]
        AVXImpl["src/simd/avx.cpp<br/>namespace vsag::avx"]
        SSEImpl["src/simd/sse.cpp<br/>namespace vsag::sse"]
        GenericImpl["src/simd/generic.cpp<br/>namespace vsag::generic"]
    end
    
    subgraph "Compilation Control"
        CMake["src/simd/CMakeLists.txt<br/>Sets ENABLE_* flags<br/>Adds architecture flags"]
    end
    
    MainHeader --> AVX512Impl
    MainHeader --> AVX2Impl
    MainHeader --> AVXImpl
    MainHeader --> SSEImpl
    MainHeader --> GenericImpl
    
    CMake -.->|"-DENABLE_AVX512"| AVX512Impl
    CMake -.->|"-DENABLE_AVX2"| AVX2Impl
    CMake -.->|"-DENABLE_AVX"| AVXImpl
    CMake -.->|"-DENABLE_SSE"| SSEImpl
```

**Sources:** [src/simd/simd.h:16-44](), [src/simd/CMakeLists.txt:17-109]()

Each implementation file is compiled with architecture-specific compiler flags. For instance, `avx512.cpp` receives `-mavx512f -mavx512pf -mavx512er -mavx512cd -mavx512vl -mavx512bw -mavx512dq -mavx512ifma -mavx512vbmi` flags.

## Core Operations

The SIMD system implements operations across multiple categories, all following the same namespace-based fallback pattern.

### Distance Computation Functions

| Function | Purpose | Input Types | Key Implementations |
|----------|---------|-------------|---------------------|
| `FP32ComputeIP` | Inner product for FP32 vectors | `float*, float*, uint64_t` | [avx512.cpp:81-127](), [avx2.cpp:105-126]() |
| `FP32ComputeL2Sqr` | L2 squared distance for FP32 | `float*, float*, uint64_t` | [avx512.cpp:130-185](), [avx2.cpp:130-152]() |
| `INT8ComputeIP` | Inner product for INT8 vectors | `int8_t*, int8_t*, uint64_t` | [avx512.cpp:400-425](), [avx2.cpp:561-598]() |
| `INT8ComputeL2Sqr` | L2 squared distance for INT8 | `int8_t*, int8_t*, uint64_t` | [avx512.cpp:428-469](), [avx2.cpp:517-558]() |
| `BF16ComputeIP` | Inner product for BFloat16 | `uint8_t*, uint8_t*, uint64_t` | [avx512.cpp:472-500](), [avx2.cpp:383-412]() |
| `FP16ComputeIP` | Inner product for Float16 | `uint8_t*, uint8_t*, uint64_t` | [avx512.cpp:535-563](), [avx2.cpp:450-479]() |

**Sources:** [src/simd/fp32_simd.h](), [src/simd/int8_simd.h](), [src/simd/bf16_simd.h](), [src/simd/fp16_simd.h]()

### Batch Operations

Batch operations compute distances between one query and multiple candidates simultaneously, improving throughput by reusing loaded query data:

```mermaid
graph LR
    Query["Single Query Vector<br/>float* query"]
    
    Codes1["Candidate 1<br/>float* codes1"]
    Codes2["Candidate 2<br/>float* codes2"]
    Codes3["Candidate 3<br/>float* codes3"]
    Codes4["Candidate 4<br/>float* codes4"]
    
    BatchFunc["FP32ComputeIPBatch4<br/>Processes 4 candidates<br/>in parallel"]
    
    Result1["float& result1"]
    Result2["float& result2"]
    Result3["float& result3"]
    Result4["float& result4"]
    
    Query --> BatchFunc
    Codes1 --> BatchFunc
    Codes2 --> BatchFunc
    Codes3 --> BatchFunc
    Codes4 --> BatchFunc
    
    BatchFunc --> Result1
    BatchFunc --> Result2
    BatchFunc --> Result3
    BatchFunc --> Result4
```

**Sources:** [src/simd/avx512.cpp:188-242](), [src/simd/avx2.cpp:156-216]()

The `FP32ComputeIPBatch4` function loads the query vector once per iteration and multiplies it with four different code vectors, accumulating results in four separate SIMD registers. This is used extensively in graph search when computing distances to multiple neighbors.

### Quantization Operations

SIMD optimizations for quantized vector computations require additional parameters for dequantization:

```mermaid
graph TB
    subgraph "SQ8 (Scalar Quantization 8-bit)"
        SQ8Func["SQ8ComputeIP<br/>SQ8ComputeL2Sqr"]
        SQ8Params["Parameters:<br/>- query: float*<br/>- codes: uint8_t*<br/>- lower_bound: float*<br/>- diff: float*"]
        SQ8Formula["Dequantize:<br/>value = codes[i]/255.0 * diff[i]<br/>+ lower_bound[i]"]
        
        SQ8Params --> SQ8Func
        SQ8Formula -.-> SQ8Func
    end
    
    subgraph "SQ4 (Scalar Quantization 4-bit)"
        SQ4Func["SQ4ComputeIP<br/>SQ4ComputeL2Sqr"]
        SQ4Params["Parameters:<br/>- query: float*<br/>- codes: uint8_t* (packed)<br/>- lower_bound: float*<br/>- diff: float*"]
        SQ4Formula["Dequantize:<br/>lo = (codes[i>>1] & 0x0f)/15.0<br/>hi = (codes[i>>1] >> 4)/15.0"]
        
        SQ4Params --> SQ4Func
        SQ4Formula -.-> SQ4Func
    end
    
    subgraph "Uniform Quantization"
        UniformFunc["SQ8UniformComputeCodesIP<br/>SQ4UniformComputeCodesIP"]
        UniformNote["No dequantization params<br/>Integer arithmetic only<br/>Higher throughput"]
        
        UniformNote -.-> UniformFunc
    end
```

**Sources:** [src/simd/avx512.cpp:598-664](), [src/simd/avx512.cpp:739-808](), [src/simd/avx512.cpp:810-842]()

Scalar quantization functions (`SQ8ComputeIP`, `SQ4ComputeIP`) dequantize on-the-fly using per-dimension bounds, while uniform quantization functions (`SQ8UniformComputeCodesIP`) operate purely on integer values for higher performance when comparing quantized vectors directly.

### Vector Arithmetic Operations

| Function | Operation | SIMD Width (AVX512) | Implementation |
|----------|-----------|---------------------|----------------|
| `FP32Add` | Element-wise addition | 16 floats | [avx512.cpp:324-342]() |
| `FP32Sub` | Element-wise subtraction | 16 floats | [avx512.cpp:303-321]() |
| `FP32Mul` | Element-wise multiplication | 16 floats | [avx512.cpp:345-363]() |
| `FP32Div` | Element-wise division | 16 floats | [avx512.cpp:366-384]() |
| `DivScalar` | Scalar division | 16 floats | [avx512.cpp:957-978]() |
| `Normalize` | L2 normalization | Uses `FP32ComputeIP` + `DivScalar` | [avx512.cpp:981-985]() |

**Sources:** [src/simd/basic_func.h](), [src/simd/normalize.h]()

## Implementation Details

### AVX512 Example: Inner Product Computation

The AVX512 implementation of `FP32ComputeIP` demonstrates the key optimization techniques:

```mermaid
graph TD
    Start["FP32ComputeIP<br/>(query, codes, dim)"]
    
    CheckDim{"dim < 16?"}
    FallbackAVX2["Call avx2::FP32ComputeIP"]
    
    InitRegisters["Initialize 4 accumulators:<br/>__m512 sum0-sum3<br/>= _mm512_setzero_ps()"]
    
    MainLoop["Loop: i < dim-63, i+=64"]
    LoadData["Load 4x16 floats:<br/>_mm512_loadu_ps(query+i)<br/>_mm512_loadu_ps(codes+i)"]
    FMA["Fused multiply-add:<br/>_mm512_fmadd_ps(a, b, sum)"]
    
    RemainderLoop["Loop: i < dim-15, i+=16"]
    SingleBlock["Process single 16-element block"]
    
    Reduce["Horizontal reduce:<br/>_mm512_reduce_add_ps(sum)"]
    
    FinalRemainder["Handle final < 16 elements<br/>via avx2::FP32ComputeIP"]
    
    Return["Return float result"]
    
    Start --> CheckDim
    CheckDim -->|Yes| FallbackAVX2
    CheckDim -->|No| InitRegisters
    InitRegisters --> MainLoop
    MainLoop --> LoadData
    LoadData --> FMA
    FMA --> MainLoop
    MainLoop --> RemainderLoop
    RemainderLoop --> SingleBlock
    SingleBlock --> RemainderLoop
    RemainderLoop --> Reduce
    Reduce --> FinalRemainder
    FinalRemainder --> Return
    FallbackAVX2 --> Return
```

**Sources:** [src/simd/avx512.cpp:81-127]()

Key optimizations:
1. **Loop unrolling**: Processes 64 elements (4×16) per iteration using four accumulator registers to increase instruction-level parallelism
2. **Fused multiply-add (FMA)**: `_mm512_fmadd_ps` combines multiplication and addition in a single instruction
3. **Hierarchical processing**: Main loop handles 64-element chunks, cleanup loop handles 16-element chunks, final fallback handles remainder
4. **Horizontal reduction**: `_mm512_reduce_add_ps` efficiently sums all 16 elements in a SIMD register

### Compilation Configuration

The build system conditionally compiles and enables SIMD implementations based on target architecture:

```mermaid
graph TB
    CMake["CMakeLists.txt<br/>Detects CPU features"]
    
    SSECheck{"DIST_CONTAINS_SSE?"}
    AVXCheck{"DIST_CONTAINS_AVX?"}
    AVX2Check{"DIST_CONTAINS_AVX2?"}
    AVX512Check{"DIST_CONTAINS_AVX512?"}
    
    SSECompile["Compile sse.cpp with:<br/>-msse -msse2 -msse3<br/>-mssse3 -msse4 -msse4a<br/>-msse4.1 -msse4.2"]
    AVXCompile["Compile avx.cpp with:<br/>-mavx -mf16c"]
    AVX2Compile["Compile avx2.cpp with:<br/>-mavx2 -mfma -mf16c"]
    AVX512Compile["Compile avx512.cpp with:<br/>-mavx512f -mavx512pf<br/>-mavx512er -mavx512cd<br/>-mavx512vl -mavx512bw<br/>-mavx512dq -mavx512ifma<br/>-mavx512vbmi"]
    
    SSEDefine["Add definition:<br/>-DENABLE_SSE=1"]
    AVXDefine["Add definition:<br/>-DENABLE_AVX=1"]
    AVX2Define["Add definition:<br/>-DENABLE_AVX2=1"]
    AVX512Define["Add definition:<br/>-DENABLE_AVX512=1"]
    
    CMake --> SSECheck
    CMake --> AVXCheck
    CMake --> AVX2Check
    CMake --> AVX512Check
    
    SSECheck -->|True| SSECompile
    SSECheck -->|True| SSEDefine
    
    AVXCheck -->|True| AVXCompile
    AVXCheck -->|True| AVXDefine
    
    AVX2Check -->|True| AVX2Compile
    AVX2Check -->|True| AVX2Define
    
    AVX512Check -->|True| AVX512Compile
    AVX512Check -->|True| AVX512Define
    
    SSECompile --> LibSIMD["libsimd.a"]
    AVXCompile --> LibSIMD
    AVX2Compile --> LibSIMD
    AVX512Compile --> LibSIMD
```

**Sources:** [src/simd/CMakeLists.txt:42-76](), [src/simd/CMakeLists.txt:89-101]()

The macro `simd_add_definitions` conditionally adds preprocessor definitions, which control conditional compilation within each `.cpp` file. For example, `avx512.cpp` wraps most code in `#if defined(ENABLE_AVX512)` blocks, falling back to `avx2::` implementations when not enabled.

### Special Operations

The SIMD system includes specialized operations for advanced quantization schemes:

**PQ Fast Scan Lookup** (`PQFastScanLookUp32`): Performs table lookups for Product Quantization distance computation. Uses SIMD shuffle instructions to efficiently index lookup tables.

```
// Processes 4 PQ dimensions at a time
for (i = 0; i + 3 < pq_dim; i += 4) {
    dict = _mm512_loadu_si512(lookup_table);  // 64 bytes
    code = _mm512_loadu_si512(codes);          // 64 codes (4-bit each)
    // Unpack 4-bit codes and shuffle lookup table
    res1 = _mm512_shuffle_epi8(dict, code1);
    res2 = _mm512_shuffle_epi8(dict, code2);
    // Accumulate results
}
```

**Sources:** [src/simd/avx512.cpp:988-1030]()

**RaBitQ Operations** (`RaBitQFloatBinaryIP`, `RaBitQSQ4UBinaryIP`): Compute inner products between float vectors and binary-quantized vectors, or between SQ4-quantized and binary-quantized vectors. Uses bit manipulation and population count operations.

**Sources:** [src/simd/avx512.cpp:845-880](), [src/simd/avx512.cpp:883-954]()

**Bit Operations** (`BitAnd`, `BitOr`, `BitXor`, `BitNot`): SIMD-accelerated bitwise operations on byte arrays, used for bitmap filtering and mask operations.

**Sources:** [src/simd/avx512.cpp:1033-1104]()

## Integration with Index Implementations

SIMD functions are accessed through the `vsag::` namespace and automatically select the optimal implementation based on available CPU features and vector dimensions:

```mermaid
graph TB
    subgraph "Index Layer"
        HGraph["HGraph::KnnSearch"]
        Flatten["FlattenInterface::ComputeIP"]
    end
    
    subgraph "SIMD Dispatcher"
        TopLevel["vsag::FP32ComputeIP<br/>(namespace-qualified call)"]
        Runtime["Runtime CPU detection<br/>(setup_simd)"]
    end
    
    subgraph "Implementation Selection"
        AVX512Impl["vsag::avx512::FP32ComputeIP"]
        AVX2Impl["vsag::avx2::FP32ComputeIP"]
        GenericImpl["vsag::generic::FP32ComputeIP"]
    end
    
    HGraph --> Flatten
    Flatten --> TopLevel
    TopLevel --> Runtime
    
    Runtime -->|"CPU has AVX512"| AVX512Impl
    Runtime -->|"CPU has AVX2"| AVX2Impl
    Runtime -->|"Fallback"| GenericImpl
    
    AVX512Impl -.->|"remainder"| AVX2Impl
    AVX2Impl -.->|"remainder"| GenericImpl
```

**Sources:** [src/simd/simd.cpp](), [src/simd/simd_status.cpp]()

The `setup_simd()` function, called during initialization, detects CPU capabilities using the cpuinfo library and selects the appropriate function pointers for each operation. Index implementations call SIMD functions through consistent interfaces without awareness of the specific implementation being used.

### Usage in Vector Storage

Quantized vector storage classes use SIMD operations extensively:

| Storage Class | SIMD Functions Used | Purpose |
|---------------|---------------------|---------|
| `FlattenFP32` | `FP32ComputeIP`, `FP32ComputeL2Sqr` | Direct FP32 distance computation |
| `FlattenSQ8` | `SQ8ComputeIP`, `SQ8ComputeL2Sqr` | Dequantized SQ8 distances |
| `FlattenSQ4` | `SQ4ComputeIP`, `SQ4ComputeL2Sqr` | Dequantized SQ4 distances |
| `FlattenBF16` | `BF16ComputeIP`, `BF16ComputeL2Sqr` | BFloat16 distances |
| `FlattenFP16` | `FP16ComputeIP`, `FP16ComputeL2Sqr` | Float16 distances |
| `FlattenINT8` | `INT8ComputeIP`, `INT8ComputeL2Sqr` | INT8 distances |

All flatten implementations inherit from `FlattenInterface` and delegate distance computation to SIMD functions.

### Usage in Graph Search

Graph-based indexes (HGraph, HNSW, Pyramid) use batch operations during neighbor traversal:

```mermaid
sequenceDiagram
    participant Search as BasicSearcher::Search
    participant Graph as GraphInterface
    participant Codes as FlattenInterface
    participant SIMD as SIMD Functions
    
    Search->>Graph: GetNeighbors(node)
    Graph-->>Search: [n1, n2, n3, n4, ...]
    
    loop For each batch of 4 neighbors
        Search->>Codes: GetCode(n1), GetCode(n2),<br/>GetCode(n3), GetCode(n4)
        Codes-->>Search: codes1*, codes2*, codes3*, codes4*
        Search->>SIMD: FP32ComputeIPBatch4(query, codes1-4)
        SIMD-->>Search: dist1, dist2, dist3, dist4
    end
    
    Search->>Search: Update candidate priority queue
```

**Sources:** [src/algorithm/basic_searcher.h]()

By processing neighbors in batches of 4, the search algorithm reduces redundant query vector loads and maximizes SIMD register utilization.

## Performance Characteristics

### Throughput by Instruction Set

Relative performance improvements over generic C++ implementation for inner product computation (dim=128):

| Instruction Set | Floats per Cycle | Speedup Factor | Key Intrinsics Used |
|-----------------|------------------|----------------|---------------------|
| Generic | ~0.5 | 1.0× (baseline) | Scalar loops |
| SSE | ~2 | ~4× | `_mm_loadu_ps`, `_mm_mul_ps`, `_mm_add_ps` |
| AVX | ~4 | ~8× | `_mm256_loadu_ps`, `_mm256_mul_ps` |
| AVX2 | ~4 | ~10× | `_mm256_fmadd_ps` (FMA) |
| AVX512 | ~8 | ~16× | `_mm512_fmadd_ps`, `_mm512_reduce_add_ps` |

Performance scales near-linearly with SIMD width for large dimensions. For small dimensions (< instruction set width), fallback overhead reduces benefits.

### Dimension-Dependent Behavior

Each implementation has threshold dimensions where fallback occurs:

- **AVX512**: Processes chunks of 16 elements, falls back to AVX2 for `dim < 16`
- **AVX2/AVX**: Processes chunks of 8 elements, falls back to SSE for `dim < 8`
- **SSE**: Processes chunks of 4 elements, falls back to generic for `dim < 4`

For dimensions not evenly divisible by the SIMD width, implementations use a two-phase approach: vectorized main loop + fallback for remainder.

### Quantization Performance

Quantized operations exhibit different performance characteristics:

| Operation Type | Relative Throughput | Memory Bandwidth |
|----------------|---------------------|------------------|
| FP32 | 1.0× (baseline) | High (4 bytes/element) |
| BF16 | ~1.5× | Medium (2 bytes/element) |
| FP16 | ~1.5× | Medium (2 bytes/element) |
| INT8 | ~2× | Low (1 byte/element) |
| SQ8 (with deq.) | ~1.2× | Low + overhead |
| SQ4 (with deq.) | ~0.8× | Very low + overhead |
| SQ8 Uniform | ~2.5× | Low (integer only) |

Quantization reduces memory bandwidth while maintaining high computational throughput, particularly beneficial for memory-bound workloads. Uniform quantization (no dequantization) provides highest throughput for code-to-code distances.

## Compiler Optimizations

Beyond SIMD-specific flags, the build system applies aggressive optimization flags to all SIMD code:

```cmake
set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -O3")
set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -ftree-vectorize")
set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -fopenmp -fopenmp-simd")
set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -funroll-loops")
```

**Sources:** [src/simd/CMakeLists.txt:78-85]()

- `-O3`: Maximum optimization level, enables aggressive inlining and loop transformations
- `-ftree-vectorize`: Auto-vectorization for loops not explicitly vectorized
- `-fopenmp-simd`: Enables OpenMP SIMD directives
- `-funroll-loops`: Unrolls loops to reduce branch overhead

These flags work synergistically with explicit SIMD intrinsics to maximize performance.

---

# Page: Partitioning Strategies

# Partitioning Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/algorithm/brute_force.cpp](src/algorithm/brute_force.cpp)
- [src/algorithm/brute_force.h](src/algorithm/brute_force.h)
- [src/algorithm/ivf.cpp](src/algorithm/ivf.cpp)
- [src/algorithm/ivf.h](src/algorithm/ivf.h)
- [tests/test_brute_force.cpp](tests/test_brute_force.cpp)
- [tests/test_ivf.cpp](tests/test_ivf.cpp)

</details>



This document describes the partitioning strategies used by the IVF index to divide the vector space into buckets for efficient approximate nearest neighbor search. Partitioning is a key performance optimization that reduces search space by clustering similar vectors together.

For information about the IVF index algorithm overall, see [IVF](#2.3). For other performance optimizations including SIMD and memory management, see [Performance Optimizations](#4).

---

## Overview

The IVF (Inverted File) index partitions the vector space into multiple buckets (also called clusters or cells). During search, only a subset of these buckets are scanned, dramatically reducing the number of distance computations required. The quality of partitioning directly impacts both recall and search speed.

VSAG provides two partitioning strategies:

| Strategy | Type | Description | Use Case |
|----------|------|-------------|----------|
| **IVFNearestPartition** | Single-level | Assigns vectors to nearest centroid | Standard IVF, moderate bucket counts |
| **GNOIMIPartition** | Two-level hierarchical | Uses product of two independent partitions | Large-scale datasets, many buckets |

**Key Workflow Diagram: Partitioning Lifecycle**

```mermaid
graph LR
    subgraph "Training Phase"
        TrainData["Training<br/>Vectors"] --> Train["partition_strategy_<br/>->Train()"]
        Train --> Centroids["Learned<br/>Centroids"]
    end
    
    subgraph "Build Phase"
        BaseData["Base<br/>Vectors"] --> Classify["partition_strategy_<br/>->ClassifyDatas()"]
        Centroids --> Classify
        Classify --> BucketAssignment["Bucket<br/>Assignments"]
        BucketAssignment --> BucketStore["bucket_<br/>->InsertVector()"]
    end
    
    subgraph "Search Phase"
        Query["Query<br/>Vector"] --> SearchClassify["partition_strategy_<br/>->ClassifyDatasForSearch()"]
        Centroids --> SearchClassify
        SearchClassify --> CandidateBuckets["Candidate<br/>Buckets"]
        CandidateBuckets --> ScanBuckets["bucket_<br/>->ScanBucketById()"]
    end
```

Sources: [src/algorithm/ivf.cpp:365-373](), [src/algorithm/ivf.cpp:389-391](), [src/algorithm/ivf.cpp:729-730]()

---

## Partition Strategy Interface

Both partition strategies implement the `IVFPartitionStrategy` interface, which defines the contract for training, classification, and serialization.

**Class Hierarchy**

```mermaid
classDiagram
    class IVFPartitionStrategy {
        <<interface>>
        +Train(dataset)
        +ClassifyDatas(vectors, count, buckets_per_data, stats)
        +ClassifyDatasForSearch(query, count, param, stats)
        +Serialize(writer)
        +Deserialize(reader)
        +is_trained bool
    }
    
    class IVFNearestPartition {
        +bucket_count_ BucketIdType
        +centroids_ Vector~float~
        +train_type_ IVFTrainType
    }
    
    class GNOIMIPartition {
        +first_order_buckets_count_ int
        +second_order_buckets_count_ int
        +first_centroids_ Vector~float~
        +second_centroids_ Vector~float~
    }
    
    IVFPartitionStrategy <|-- IVFNearestPartition
    IVFPartitionStrategy <|-- GNOIMIPartition
    
    class IVF {
        +partition_strategy_ IVFPartitionStrategyPtr
        +bucket_ BucketInterfacePtr
        +buckets_per_data_ BucketIdType
    }
    
    IVF --> IVFPartitionStrategy : uses
```

The strategy is selected during index construction based on the `partition_strategy_type` parameter:

Sources: [src/algorithm/ivf.cpp:249-257](), [src/algorithm/ivf.h:167]()

---

## IVFNearestPartition

`IVFNearestPartition` implements traditional IVF partitioning where each vector is assigned to its nearest centroid. This is the default strategy and is suitable for most use cases.

### Training

Training learns `bucket_count_` centroids that represent the cluster centers. Two training methods are supported:

| Train Type | Method | Description |
|------------|--------|-------------|
| `KMEANS` | K-means clustering | Iteratively refines centroids (default) |
| `RANDOM` | Random selection | Randomly samples vectors as centroids |

**Configuration Example**

```json
{
    "partition_strategy_type": "ivf",
    "buckets_count": 300,
    "ivf_train_type": "kmeans",
    "ivf_train_sample_count": 65536
}
```

Sources: [src/algorithm/ivf.cpp:149-153](), [tests/test_ivf.cpp:122-183]()

### Data Classification

During the build phase, `ClassifyDatas()` assigns each vector to one or more buckets based on distance to centroids. The `buckets_per_data` parameter controls how many buckets each vector is assigned to (default is 1).

**Classification Process**

```mermaid
flowchart TB
    Vector["Input Vector"] --> ComputeDist["Compute Distance<br/>to All Centroids"]
    ComputeDist --> SelectNearest["Select K Nearest<br/>Centroids"]
    SelectNearest --> BucketIDs["Return Bucket IDs<br/>(buckets_per_data count)"]
    
    BucketIDs --> Store1["bucket_->InsertVector()<br/>bucket[0], offset[0]"]
    BucketIDs --> Store2["bucket_->InsertVector()<br/>bucket[1], offset[1]"]
    BucketIDs --> StoreN["..."]
    
    Store1 --> LocationMap["location_map_[inner_id]<br/>= (bucket_id << 32) | offset_id"]
```

The index maintains a `location_map_` that stores the bucket and offset for each vector using bit packing:
- Upper 32 bits: bucket_id
- Lower 32 bits: offset within bucket

Sources: [src/algorithm/ivf.cpp:389-429](), [src/algorithm/ivf.cpp:525-532](), [src/algorithm/ivf.h:179-181]()

### Search-Time Bucket Selection

During search, `ClassifyDatasForSearch()` identifies candidate buckets to scan. The `scan_buckets_count` parameter controls how many buckets are examined.

**Search Bucket Selection**

```mermaid
flowchart LR
    Query["Query Vector"] --> FindNearest["Find Nearest<br/>Centroids"]
    FindNearest --> TopK["Select Top-K<br/>Buckets"]
    TopK --> CandidateList["Candidate<br/>Bucket IDs"]
    
    CandidateList --> Scan["Scan Each<br/>Bucket"]
    Scan --> Heap["Maintain<br/>Top-K Heap"]
    Heap --> Results["Search Results"]
```

The search parameter format:

```json
{
    "ivf": {
        "scan_buckets_count": 200,
        "factor": 4.0,
        "first_order_scan_ratio": 1.0
    }
}
```

Sources: [src/algorithm/ivf.cpp:726-736](), [src/algorithm/ivf.cpp:754-811](), [tests/test_ivf.cpp:113-120]()

---

## GNOIMIPartition

`GNOIMIPartition` implements a two-level hierarchical partitioning strategy inspired by Inverted Multi-Index (IMI). It partitions the vector space along two independent dimensions, creating a product quantization-like structure.

### Two-Level Structure

The strategy maintains two independent sets of centroids:
- **First-order centroids**: `first_order_buckets_count` clusters
- **Second-order centroids**: `second_order_buckets_count` clusters

Total buckets = `first_order_buckets_count × second_order_buckets_count`

**GNO-IMI Architecture**

```mermaid
graph TB
    subgraph "Vector Space Decomposition"
        Vector["Input Vector<br/>(full dimension)"] --> Split1["First Half<br/>Dimensions"]
        Vector --> Split2["Second Half<br/>Dimensions"]
    end
    
    subgraph "First-Order Partition"
        Split1 --> FirstCentroids["first_centroids_<br/>(M1 clusters)"]
        FirstCentroids --> FirstBucket["First Bucket ID<br/>(0 to M1-1)"]
    end
    
    subgraph "Second-Order Partition"
        Split2 --> SecondCentroids["second_centroids_<br/>(M2 clusters)"]
        SecondCentroids --> SecondBucket["Second Bucket ID<br/>(0 to M2-1)"]
    end
    
    subgraph "Bucket Mapping"
        FirstBucket --> Combine["Final Bucket ID =<br/>first_id * M2 + second_id"]
        SecondBucket --> Combine
        Combine --> FinalBucket["Bucket ID<br/>(0 to M1*M2-1)"]
    end
```

**Configuration Example**

```json
{
    "partition_strategy_type": "gno_imi",
    "first_order_buckets_count": 15,
    "second_order_buckets_count": 15
}
```

This creates 15 × 15 = 225 total buckets.

Sources: [src/algorithm/ivf.cpp:163-177](), [tests/test_ivf.cpp:216-277]()

### Advantages

The GNO-IMI strategy provides several benefits for large-scale scenarios:

| Aspect | Benefit |
|--------|---------|
| **Memory Efficiency** | Stores 2×√N centroids instead of N centroids |
| **Training Speed** | Trains two smaller problems instead of one large one |
| **Scalability** | Handles very large bucket counts (e.g., 10,000+) |
| **Expressiveness** | Can capture two independent dimensions of similarity |

### Search-Time Ratio Control

The `first_order_scan_ratio` parameter controls the balance between first and second-order bucket scanning:

```mermaid
flowchart TB
    Query["Query"] --> ScanRatio{"first_order_<br/>scan_ratio"}
    
    ScanRatio -->|"= 1.0"| Balanced["Balanced Scan<br/>√N from each order"]
    ScanRatio -->|"< 1.0"| SecondHeavy["More Second-Order<br/>Buckets"]
    ScanRatio -->|"> 1.0"| FirstHeavy["More First-Order<br/>Buckets"]
    
    Balanced --> SelectBuckets["Select Bucket<br/>Combinations"]
    SecondHeavy --> SelectBuckets
    FirstHeavy --> SelectBuckets
    
    SelectBuckets --> ScanPhase["Scan Selected<br/>Buckets"]
```

Sources: [src/algorithm/ivf.cpp:682-687]()

---

## Training Phase Implementation

The training phase is crucial for learning good centroids that partition the space effectively.

**Training Data Flow**

```mermaid
sequenceDiagram
    participant User
    participant IVF
    participant PartitionStrategy
    participant Bucket
    
    User->>IVF: Build(dataset)
    IVF->>IVF: Train(dataset)
    
    alt Need Sampling
        IVF->>IVF: sample_train_data()<br/>(limit to train_sample_count)
    end
    
    IVF->>PartitionStrategy: Train(train_data)
    
    alt IVFNearestPartition
        PartitionStrategy->>PartitionStrategy: Run K-means or<br/>Random selection
    else GNOIMIPartition
        PartitionStrategy->>PartitionStrategy: Split dimensions<br/>Train two centroid sets
    end
    
    PartitionStrategy-->>IVF: is_trained = true
    
    IVF->>Bucket: Train(vectors, count)
    Note over Bucket: Train quantizers if needed
    
    IVF->>IVF: is_trained_ = true
```

The training process:

1. **Sample Training Data**: If dataset is large, sample up to `train_sample_count` vectors (default 65536)
2. **Train Partition Strategy**: Learn centroids using k-means or random selection
3. **Train Quantizers**: If using quantization (SQ8, PQ, etc.), train quantizers on sampled data
4. **Mark as Trained**: Set `is_trained_` flag to enable subsequent Add operations

Sources: [src/algorithm/ivf.cpp:354-373](), [src/algorithm/ivf.h:171-172]()

---

## Bucket Assignment During Build

Once trained, vectors are assigned to buckets during the build/add phase. The assignment process handles multi-bucket assignment and maintains location tracking.

**Build Phase Data Flow**

```mermaid
flowchart TB
    Dataset["Dataset<br/>(N vectors)"] --> ClassifyDatas["partition_strategy_<br/>->ClassifyDatas()"]
    
    ClassifyDatas --> BucketList["buckets[N * buckets_per_data]<br/>Flat array of bucket IDs"]
    
    subgraph "Per-Vector Processing"
        BucketList --> IterVectors["For each vector i"]
        IterVectors --> IterBuckets["For each bucket j<br/>(0 to buckets_per_data-1)"]
        
        IterBuckets --> GetBucket["bucket_id = buckets[<br/>i * buckets_per_data + j]"]
        GetBucket --> InsertVector["offset_id = bucket_<br/>->InsertVector()"]
        
        InsertVector --> FirstCheck{"j == 0?"}
        FirstCheck -->|Yes| UpdateLocation["location_map_[i] =<br/>(bucket_id << 32) | offset_id"]
        FirstCheck -->|No| Skip["Skip location update"]
        
        UpdateLocation --> CheckAttr{"use_attribute_<br/>filter?"}
        Skip --> CheckAttr
        CheckAttr -->|Yes| InsertAttr["attr_filter_index_<br/>->Insert()"]
        CheckAttr -->|No| Next["Next bucket"]
        InsertAttr --> Next
    end
    
    Next --> Done["Bucket populated"]
```

**Key Implementation Details**:

- **Location Map**: Only the first bucket assignment is stored in `location_map_` for ID lookup
- **Thread Pool**: Build phase can use multi-threading if `build_thread_count > 1`
- **Attribute Filter**: If enabled, attribute indices are updated per bucket
- **Extra Info**: Associated metadata is stored with the inner_id

Sources: [src/algorithm/ivf.cpp:407-445](), [src/algorithm/ivf.cpp:263-270]()

---

## Search-Time Bucket Scanning

During search, the partition strategy identifies candidate buckets, which are then scanned to find nearest neighbors.

**Search Process with Partitioning**

```mermaid
flowchart TB
    Query["Query Vector"] --> ClassifySearch["partition_strategy_<br/>->ClassifyDatasForSearch()"]
    
    ClassifySearch --> CandidateBuckets["candidate_buckets<br/>(scan_buckets_count entries)"]
    
    CandidateBuckets --> ParallelCheck{"parallel_search_<br/>thread_count > 1?"}
    
    ParallelCheck -->|Yes| ParallelScan["Parallel Bucket Scan<br/>(multiple threads)"]
    ParallelCheck -->|No| SequentialScan["Sequential Bucket Scan<br/>(single thread)"]
    
    ParallelScan --> PerBucket["For each bucket_id"]
    SequentialScan --> PerBucket
    
    subgraph "Per-Bucket Processing"
        PerBucket --> GetSize["bucket_size =<br/>GetBucketSize(bucket_id)"]
        GetSize --> GetIDs["ids =<br/>GetInnerIds(bucket_id)"]
        GetIDs --> ScanBucket["bucket_->ScanBucketById()<br/>Compute all distances"]
        
        ScanBucket --> FilterLoop["For each vector in bucket"]
        FilterLoop --> AttrFilter{"Attribute<br/>filter?"}
        AttrFilter -->|Pass| IDFilter{"ID filter?"}
        AttrFilter -->|Fail| Skip["Skip vector"]
        IDFilter -->|Pass| HeapInsert["heap->Push(dist, id)"]
        IDFilter -->|Fail| Skip
        
        HeapInsert --> CheckHeapSize{"heap->Size()<br/>> topk?"}
        CheckHeapSize -->|Yes| PopHeap["heap->Pop()"]
        CheckHeapSize -->|No| NextVector["Next vector"]
        PopHeap --> NextVector
    end
    
    NextVector --> MoreBuckets{"More buckets?"}
    MoreBuckets -->|Yes| PerBucket
    MoreBuckets -->|No| MergeHeaps{"Multiple<br/>threads?"}
    
    MergeHeaps -->|Yes| MergeResults["Merge thread heaps"]
    MergeHeaps -->|No| SingleHeap["Use single heap"]
    
    MergeResults --> Deduplicate{"buckets_per_<br/>data > 1?"}
    SingleHeap --> Deduplicate
    
    Deduplicate -->|Yes| DeduplicateIDs["Deduplicate by<br/>origin_id = id / buckets_per_data<br/>Keep min distance"]
    Deduplicate -->|No| FinalResults["Final Results"]
    
    DeduplicateIDs --> FinalResults
```

**Deduplication Logic**: When `buckets_per_data > 1`, vectors appear in multiple buckets. The search results are deduplicated by dividing the inner_id by `buckets_per_data` to get the original vector ID, keeping only the smallest distance for each unique vector.

Sources: [src/algorithm/ivf.cpp:726-867](), [src/algorithm/ivf.cpp:838-864]()

---

## Configuration Parameters

### IVFNearestPartition Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `buckets_count` | int | 10 | Number of partitions/clusters |
| `ivf_train_type` | string | "kmeans" | Training method: "kmeans" or "random" |
| `ivf_train_sample_count` | int | 65536 | Max vectors to use for training |
| `buckets_per_data` | int | 1 | How many buckets each vector is assigned to |
| `use_residual` | bool | false | Store residual vectors (vector - centroid) |

**External Parameter Mapping**:

```cpp
{
    IVF_BUCKETS_COUNT,          // "buckets_count"
    {
        BUCKET_PARAMS_KEY,      // "bucket_params"
        BUCKETS_COUNT_KEY,      // "buckets_count"
    },
}
```

Sources: [src/algorithm/ivf.cpp:142-147](), [src/algorithm/ivf.cpp:218-222](), [tests/test_ivf.cpp:122-183]()

### GNOIMIPartition Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `first_order_buckets_count` | int | 10 | Number of first-order clusters |
| `second_order_buckets_count` | int | 10 | Number of second-order clusters |
| `partition_strategy_type` | string | "ivf" | Must be set to "gno_imi" |
| `ivf_train_type` | string | "kmeans" | Training method for both levels |

Total buckets = `first_order_buckets_count × second_order_buckets_count`

**External Parameter Mapping**:

```cpp
{
    GNO_IMI_FIRST_ORDER_BUCKETS_COUNT,
    {
        IVF_PARTITION_STRATEGY_PARAMS_KEY,
        IVF_PARTITION_STRATEGY_TYPE_GNO_IMI,
        GNO_IMI_FIRST_ORDER_BUCKETS_COUNT_KEY,
    },
}
```

Sources: [src/algorithm/ivf.cpp:163-177](), [tests/test_ivf.cpp:216-277]()

### Search Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `scan_buckets_count` | int | Required | Number of buckets to scan during search |
| `topk_factor` | float | 4.0 | Multiplier for pre-reordering topk |
| `first_order_scan_ratio` | float | 1.0 | GNO-IMI: ratio of first to second order buckets |
| `parallelism` | int | 1 | Number of threads for parallel bucket scanning |
| `timeout_ms` | float | - | Optional timeout for search operations |

**Search Parameter Example**:

```json
{
    "ivf": {
        "scan_buckets_count": 200,
        "factor": 4.0,
        "first_order_scan_ratio": 1.0,
        "parallelism": 3,
        "timeout_ms": 20.0
    }
}
```

Sources: [src/algorithm/ivf.cpp:674-693](), [tests/test_ivf.cpp:544-552]()

---

## Implementation Details

### Partition Strategy Selection

The partition strategy is selected during IVF construction based on configuration:

```cpp
if (param->ivf_partition_strategy_parameter->partition_strategy_type ==
    IVFPartitionStrategyType::IVF) {
    this->partition_strategy_ = std::make_shared<IVFNearestPartition>(
        bucket_->bucket_count_, common_param, param->ivf_partition_strategy_parameter);
} else if (param->ivf_partition_strategy_parameter->partition_strategy_type ==
           IVFPartitionStrategyType::GNO_IMI) {
    this->partition_strategy_ = std::make_shared<GNOIMIPartition>(
        common_param, param->ivf_partition_strategy_parameter);
}
```

Sources: [src/algorithm/ivf.cpp:249-257]()

### Location Map Management

The `location_map_` provides fast lookup of bucket and offset for any inner_id:

**Location Map Structure**:

```
location_map_[inner_id] = uint64_t value
  ┌─────────────────┬─────────────────┐
  │  Bits 63-32     │  Bits 31-0      │
  │  bucket_id      │  offset_id      │
  └─────────────────┴─────────────────┘
```

**Extraction**:

```cpp
auto loc = this->location_map_[inner_id];
constexpr uint64_t mask = (1ULL << LOCATION_SPLIT_BIT) - 1ULL;
auto bucket_id = static_cast<BucketIdType>(loc >> LOCATION_SPLIT_BIT);
auto offset_id = static_cast<InnerIdType>(loc & mask);
```

The location map is filled during deserialization and after merge operations.

Sources: [src/algorithm/ivf.cpp:525-532](), [src/algorithm/ivf.cpp:971-985](), [src/algorithm/ivf.h:179-181]()

### Thread Safety

Partitioning operations have different thread safety characteristics:

| Operation | Thread Safety | Locking |
|-----------|---------------|---------|
| Train | Not thread-safe | N/A (single-threaded) |
| ClassifyDatas (Build) | Thread-safe | Per-vector concurrent insert with locks |
| ClassifyDatasForSearch | Read-only, thread-safe | No locks (concurrent reads) |

The build phase uses `label_lookup_mutex_` to protect the label table and `add_mutex_` for coordinating additions.

Sources: [src/algorithm/ivf.cpp:394-405](), [src/algorithm/ivf.cpp:726-867]()

### Serialization

Partition strategies are serialized as part of the IVF index:

```cpp
WRITE_DATACELL_WITH_NAME(writer, "partition_strategy", partition_strategy_);
```

During deserialization, the partition strategy is reconstructed:

```cpp
READ_DATACELL_WITH_NAME(buffer_reader, "partition_strategy", this->partition_strategy_);
```

The strategy type and all learned centroids are preserved across serialization.

Sources: [src/algorithm/ivf.cpp:556-592](), [src/algorithm/ivf.cpp:600-672]()

---

## Performance Considerations

### Bucket Count Selection

Choosing the right number of buckets is crucial for performance:

| Scenario | Recommended Buckets | Rationale |
|----------|---------------------|-----------|
| Small dataset (< 100K) | √N to N/100 | Fewer buckets for better recall |
| Medium dataset (100K-1M) | N/100 to N/500 | Balance recall and speed |
| Large dataset (> 1M) | N/500 to N/1000 | More partitioning for speed |
| Very large (> 10M) | Use GNO-IMI with 100×100+ | Memory-efficient hierarchical |

### Training Sample Count

The `ivf_train_sample_count` parameter controls how many vectors are used for training centroids:

- **Default**: 65536 vectors
- **Recommendation**: At least 30-100× the number of buckets
- **Trade-off**: More samples improve quality but increase training time

Sources: [src/algorithm/ivf.cpp:354-373](), [src/algorithm/ivf.h:171]()

### Multi-Bucket Assignment

Setting `buckets_per_data > 1` improves recall by placing each vector in multiple buckets:

- **Benefit**: Higher recall (vector found in more searches)
- **Cost**: Increased memory usage (factor of `buckets_per_data`)
- **Deduplication**: Automatic during search to avoid duplicate results

Sources: [src/algorithm/ivf.cpp:838-864](), [src/algorithm/ivf.h:168]()

### Parallel Bucket Scanning

The `parallelism` parameter enables multi-threaded bucket scanning:

- **Single-threaded** (`parallelism=1`): Sequential bucket scan
- **Multi-threaded** (`parallelism>1`): Parallel scan with heap merging
- **Recommendation**: Use 2-4 threads for balanced performance

Sources: [src/algorithm/ivf.cpp:754-836]()

---

## Comparison: IVFNearestPartition vs GNOIMIPartition

| Aspect | IVFNearestPartition | GNOIMIPartition |
|--------|---------------------|-----------------|
| **Structure** | Single-level flat | Two-level hierarchical |
| **Centroids Memory** | O(buckets × dim) | O(√buckets × dim) |
| **Training Time** | O(buckets × samples × iterations) | 2 × O(√buckets × samples × iterations) |
| **Search Buckets** | Direct nearest search | Product of first/second order |
| **Best For** | < 1000 buckets | > 1000 buckets |
| **Flexibility** | Simple configuration | More tuning parameters |

**When to Use GNO-IMI**:
- Large-scale datasets requiring many buckets (> 1000)
- Memory-constrained environments
- When training time is a concern
- Two-dimensional similarity patterns in data

**When to Use IVFNearest**:
- Standard datasets with moderate bucket counts
- Simpler configuration desired
- Direct control over bucket count

Sources: [src/algorithm/ivf.cpp:249-257](), [tests/test_ivf.cpp:216-277]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/vsag/index.h](include/vsag/index.h)
- [include/vsag/index_features.h](include/vsag/index_features.h)
- [src/algorithm/hgraph.cpp](src/algorithm/hgraph.cpp)
- [src/algorithm/hgraph.h](src/algorithm/hgraph.h)
- [src/algorithm/inner_index_interface.cpp](src/algorithm/inner_index_interface.cpp)
- [src/algorithm/inner_index_interface.h](src/algorithm/inner_index_interface.h)
- [src/index/index_impl.h](src/index/index_impl.h)
- [src/io/basic_io.h](src/io/basic_io.h)
- [src/io/memory_block_io.h](src/io/memory_block_io.h)
- [src/io/memory_block_io_test.cpp](src/io/memory_block_io_test.cpp)
- [src/io/memory_io.cpp](src/io/memory_io.cpp)
- [src/io/memory_io.h](src/io/memory_io.h)
- [src/io/memory_io_test.cpp](src/io/memory_io_test.cpp)
- [src/metric_type.h](src/metric_type.h)
- [tests/test_hgraph.cpp](tests/test_hgraph.cpp)
- [tests/test_index.cpp](tests/test_index.cpp)
- [tests/test_index.h](tests/test_index.h)

</details>



This document covers the memory management infrastructure in VSAG, including the `Allocator` interface for pluggable memory allocation, `SafeAllocator` wrapper for bounds checking, `BlockManager` for efficient block-based allocation, memory estimation methods via `EstimateMemory()`, and power-of-2 resizing strategies. For data storage abstractions, see [Vector Storage and I/O](3.1). For thread-safe memory access patterns, see [Concurrency and Thread Safety](4.4).

## Overview

VSAG provides a flexible memory management framework built around three key abstractions:

1. **Allocator Interface**: Pluggable custom allocators for all memory operations
2. **SafeAllocator**: Production allocator with bounds checking and error handling  
3. **BlockManager**: Block-based allocation eliminating fragmentation and expensive reallocation

All indexes receive an `Allocator*` through `IndexCommonParam` and route memory operations through it, enabling custom memory pools, tracking, and optimization. The `BlockManager` uses this allocator to manage large contiguous blocks sized by `Options::Instance().block_size_limit()` (default 128MB), allocating memory in power-of-2 increments determined by `resize_increase_count_bit_`.

Sources: [src/algorithm/hgraph.cpp:45-103](), [include/vsag/allocator.h:1-50](), [src/impl/allocator/safe_allocator.h:1-50]()

## Allocator Interface

### Core Abstraction

The `Allocator` interface provides the foundation for all memory operations in VSAG:

```mermaid
graph TB
    subgraph "vsag::Allocator Interface"
        Name["Name() -> string<br/>Identifies allocator type"]
        Allocate["Allocate(size) -> void*<br/>Allocate size bytes"]
        Deallocate["Deallocate(ptr)<br/>Free allocated memory"]
        Reallocate["Reallocate(ptr, size) -> void*<br/>Resize allocation"]
    end
    
    subgraph "Implementations"
        SafeAlloc["SafeAllocator<br/>Production allocator with checks"]
        DefaultAlloc["DefaultAllocator<br/>Simple malloc/free wrapper"]
        CustomAlloc["Custom Allocators<br/>User-provided implementations"]
    end
    
    subgraph "Usage Pattern"
        IndexCommonParam["IndexCommonParam<br/>allocator_: shared_ptr<Allocator>"]
        IndexConstructor["Index Constructor<br/>receives allocator via common_param"]
        MemoryOps["All Memory Operations<br/>allocator_->Allocate/Deallocate"]
    end
    
    Name --> SafeAlloc
    Allocate --> SafeAlloc
    Deallocate --> SafeAlloc
    Reallocate --> SafeAlloc
    
    SafeAlloc --> IndexCommonParam
    DefaultAlloc --> IndexCommonParam
    CustomAlloc --> IndexCommonParam
    
    IndexCommonParam --> IndexConstructor
    IndexConstructor --> MemoryOps
```

All indexes store `Allocator* const allocator_` from `IndexCommonParam` and use it for all memory operations. This enables:
- Custom memory pools and arenas
- Memory usage tracking and profiling
- Allocation failure handling
- Testing with mock allocators

Sources: [include/vsag/allocator.h:1-50](), [src/algorithm/inner_index_interface.h:436](), [src/index/index_common_param.h:1-100]()

### SafeAllocator Implementation

`SafeAllocator` is the default production allocator with comprehensive error handling:

```mermaid
graph TB
    subgraph "SafeAllocator Class"
        Allocate["Allocate(size)<br/>1. Check size validity<br/>2. Call malloc<br/>3. Throw if nullptr"]
        Deallocate["Deallocate(ptr)<br/>1. Check ptr validity<br/>2. Call free"]
        Reallocate["Reallocate(ptr, size)<br/>1. Check inputs<br/>2. Call realloc<br/>3. Throw if nullptr"]
    end
    
    subgraph "Error Handling"
        CheckSize["if size == 0 or size > limit<br/>throw NO_ENOUGH_MEMORY"]
        CheckAlloc["if result == nullptr<br/>throw NO_ENOUGH_MEMORY"]
        CheckPtr["if ptr == nullptr<br/>return early"]
    end
    
    subgraph "Factory Methods"
        FactoryDefault["FactoryDefaultAllocator()<br/>Returns shared_ptr<SafeAllocator>"]
        GlobalInstance["Used throughout VSAG<br/>Default for IndexCommonParam"]
    end
    
    Allocate --> CheckSize
    Allocate --> CheckAlloc
    Deallocate --> CheckPtr
    Reallocate --> CheckSize
    Reallocate --> CheckAlloc
    
    FactoryDefault --> GlobalInstance
```

Key characteristics:
- **Bounds checking**: Validates size parameters before allocation
- **Null checking**: Throws `VsagException(ErrorType::NO_ENOUGH_MEMORY)` on allocation failure
- **Thread-safe**: Each allocation is independent (uses system malloc/free)
- **Factory pattern**: `SafeAllocator::FactoryDefaultAllocator()` provides shared instance

Sources: [src/impl/allocator/safe_allocator.h:1-60](), [src/impl/allocator/safe_allocator.cpp:1-80]()

## BlockManager: Efficient Block-Based Allocation

### Architecture and Implementation

`BlockManager` provides the primary allocation system for graph-based indexes (HNSW, HGraph), eliminating expensive reallocation and copy operations:

```mermaid
graph TB
    subgraph "BlockManager Template Class"
        TypeParam["Template: BlockManager<T><br/>T is element type"]
        Constructor["BlockManager(allocator, capacity, block_size)"]
        Storage["blocks_: Vector<T*><br/>Pointers to allocated blocks"]
        Sizing["capacity_: size_t<br/>elements_per_block_: size_t<br/>block_size_bytes_: size_t"]
    end
    
    subgraph "Key Operations"
        GetElement["operator[](idx)<br/>block = idx / elements_per_block<br/>offset = idx % elements_per_block<br/>return blocks_[block][offset]"]
        Resize["Resize(new_capacity)<br/>Calculate blocks needed<br/>Allocate additional blocks<br/>Update capacity_"]
        Clear["Clear()<br/>Deallocate all blocks<br/>Reset capacity"]
    end
    
    subgraph "Memory Layout"
        Block0["Block 0: T[elements_per_block]<br/>Indices [0, N-1]"]
        Block1["Block 1: T[elements_per_block]<br/>Indices [N, 2N-1]"]
        BlockK["Block K: T[remaining]<br/>Indices [KN, capacity-1]"]
    end
    
    Constructor --> Storage
    Constructor --> Sizing
    Storage --> GetElement
    Sizing --> GetElement
    
    GetElement --> Block0
    GetElement --> Block1
    GetElement --> BlockK
    
    Resize --> Storage
```

Address translation is O(1) via integer division:
```
element_ptr = blocks_[index / elements_per_block_] + (index % elements_per_block_)
```

Sources: [src/algorithm/hnswlib/hnswalg.h:1-50](), [src/algorithm/hnswlib/hnswalg.cpp:28-79]()

### Usage in HNSW

HNSW uses `BlockManager` for level-0 element storage in `data_level0_memory_`:

```mermaid
graph LR
    subgraph "HNSW Constructor"
        CalcSize["size_data_per_element_ =<br/>size_links_level0_ + data_size_ + sizeof(labeltype)"]
        CalcCapacity["elements_per_block =<br/>block_size / size_data_per_element_"]
        AllocBlockMgr["data_level0_memory_ =<br/>new BlockManager(allocator, init_capacity, block_size)"]
    end
    
    subgraph "Element Layout in Block"
        Links["size_links_level0_:<br/>(maxM0_ + 1) * sizeof(InnerIdType)"]
        Data["data_size_:<br/>vector bytes"]
        Label["sizeof(labeltype):<br/>external ID"]
    end
    
    subgraph "Access Pattern"
        GetElement["getLinklist0(id)<br/>= data_level0_memory_[id]"]
        GetData["getDataByInternalId(id)<br/>= getLinklist0(id) + size_links_level0_"]
        GetLabel["getExternalLabel(id)<br/>= getLinklist0(id) + offsetLabel_"]
    end
    
    CalcSize --> CalcCapacity
    CalcCapacity --> AllocBlockMgr
    
    Links --> CalcSize
    Data --> CalcSize
    Label --> CalcSize
    
    AllocBlockMgr --> GetElement
    GetElement --> GetData
    GetElement --> GetLabel
```

Element structure per internal ID:
```
[Offset 0] Level-0 neighbor list: (maxM0_ + 1) * sizeof(InnerIdType)
[Offset size_links_level0_] Vector data: data_size_ bytes  
[Offset offsetLabel_] External label: sizeof(labeltype)
```

Sources: [src/algorithm/hnswlib/hnswalg.cpp:61-79](), [src/algorithm/hnswlib/hnswalg.h:68-108]()

### Usage in HGraph via FlattenInterface and GraphInterface

HGraph uses `BlockManager` internally through `FlattenInterface` and `GraphInterface` components:

| Component | Internal BlockManager | Purpose |
|-----------|----------------------|---------|
| `basic_flatten_codes_` | MemoryBlockIO blocks | Quantized vectors for search |
| `high_precise_codes_` | MemoryBlockIO blocks | Higher precision vectors for reordering |
| `bottom_graph_` | SparseGraphDataCell blocks | Main connectivity graph neighbor lists |
| `route_graphs_` | SparseGraphDataCell blocks | Hierarchical routing graph neighbor lists |

Each component's block size is calculated based on element size:

```mermaid
graph TB
    subgraph "HGraph Constructor Sizing"
        GetBlockSize["step_block_size =<br/>Options::Instance().block_size_limit()"]
        CalcPerVector["block_size_per_vector =<br/>max(code_size, graph_degree * sizeof(InnerIdType), extra_info_size)"]
        CalcIncrease["increase_count =<br/>step_block_size / block_size_per_vector"]
        CalcResizeBit["resize_increase_count_bit_ =<br/>max(DEFAULT_RESIZE_BIT, log2(increase_count))"]
    end
    
    subgraph "Resize Strategy"
        NextCapacity["next_capacity =<br/>next_multiple_of_power_of_two(count, resize_bit)"]
        TriggerResize["if (count > max_capacity_)<br/>resize(next_capacity)"]
    end
    
    GetBlockSize --> CalcPerVector
    CalcPerVector --> CalcIncrease
    CalcIncrease --> CalcResizeBit
    CalcResizeBit --> NextCapacity
    NextCapacity --> TriggerResize
```

Example calculation:
```
Given: dim=128, SQ8 quantization, max_degree=64
- code_size = 128 bytes
- graph_size = 64 * 4 = 256 bytes  
- block_size_per_vector = 256 bytes
- block_size = 128MB = 134,217,728 bytes
- increase_count = 134,217,728 / 256 = 524,288
- resize_increase_count_bit_ = log2(524,288) = 19
→ Resize in 512K (2^19) element increments
```

Sources: [src/algorithm/hgraph.cpp:72-89](), [src/algorithm/hgraph.cpp:630]()

### Block Size Configuration via Options

The global block size limit controls allocation granularity:

```mermaid
graph TB
    subgraph "Options Singleton"
        BlockSizeLimit["block_size_limit_<br/>Default: 128MB<br/>Configurable at runtime"]
        GetMethod["Options::Instance().block_size_limit()<br/>Returns current limit"]
        SetMethod["Options::Instance().set_block_size_limit(size)<br/>Updates limit"]
    end
    
    subgraph "Impact on Indexes"
        ResizeGranularity["Resize Granularity<br/>Larger blocks = fewer resizes"]
        MemoryOverhead["Memory Overhead<br/>Larger blocks = more unused capacity"]
        CacheLocality["Cache Locality<br/>Block size vs cache size trade-off"]
    end
    
    GetMethod --> ResizeGranularity
    GetMethod --> MemoryOverhead
    GetMethod --> CacheLocality
    
    SetMethod --> BlockSizeLimit
    BlockSizeLimit --> GetMethod
```

Typical configurations:
- **Default (128MB)**: Balanced for general workloads
- **Small (16MB)**: Memory-constrained environments  
- **Large (512MB)**: High-throughput scenarios with ample memory

Sources: [include/vsag/options.h:1-100](), [src/algorithm/hgraph.cpp:72]()

## Memory Layout in Graph Indexes

### HNSW Memory Organization

HNSW organizes memory into distinct regions for different data types:

```mermaid
graph TB
    subgraph "HNSW Memory Components"
        DataLevel0["data_level0_memory_: BlockManager<br/>Per-element: level-0 links + data + label"]
        LinkLists["link_lists_: char**<br/>Higher-level neighbor lists"]
        ElementLevels["element_levels_: int*<br/>Max level per element"]
        VisitedPool["visited_list_pool_: VisitedListPool<br/>Search state tracking"]
        LabelLookup["label_lookup_: UnorderedMap<br/>External ID → Internal ID"]
    end
    
    subgraph "Element Layout in data_level0_memory_"
        Links0["Level-0 Links<br/>maxM0_ * sizeof(InnerIdType) + sizeint"]
        VectorData["Vector Data<br/>data_size_ bytes"]
        Label["Label<br/>sizeof(LabelType)"]
    end
    
    subgraph "Optional Components"
        ReversedEdges["reversed_level0_link_list_: reverselinklist**<br/>If use_reversed_edges"]
        Molds["molds_: float*<br/>If normalize enabled"]
    end
    
    DataLevel0 --> Links0
    Links0 --> VectorData
    VectorData --> Label
    
    DataLevel0 -.allocates.-> ElementLevels
    DataLevel0 -.allocates.-> VisitedPool
```

Memory layout per element in `data_level0_memory_`:
```
[offset 0] Level-0 neighbor list (maxM0_ * sizeof(InnerIdType) + sizeof(linklistsizeint))
[offset size_links_level0_] Vector data (data_size_ bytes)
[offset label_offset_] External label (sizeof(LabelType))
```

Sources: [src/algorithm/hnswlib/hnswalg.h:68-108](), [src/algorithm/hnswlib/hnswalg.cpp:61-79]()

### HGraph Memory Organization

HGraph uses multiple specialized memory regions for its hierarchical structure:

```mermaid
graph TB
    subgraph "HGraph Memory Components"
        BasicCodes["basic_flatten_codes_: FlattenInterface<br/>Quantized vectors for search"]
        PreciseCodes["high_precise_codes_: FlattenInterface<br/>Higher precision for reordering"]
        BottomGraph["bottom_graph_: GraphInterface<br/>Main connectivity graph"]
        RouteGraphs["route_graphs_: Vector<GraphInterface><br/>Hierarchical routing graphs"]
    end
    
    subgraph "Supporting Structures"
        LabelTable["label_table_: LabelTable<br/>ID mapping + tombstones"]
        ExtraInfos["extra_infos_: ExtraInfoInterface<br/>User metadata per vector"]
        AttrFilter["attr_filter_index_: AttributeInverted<br/>Attribute filtering"]
        RawVector["raw_vector_: FlattenInterface<br/>Optional unquantized storage"]
    end
    
    subgraph "Memory Calculation (EstimateMemory)"
        CodeMem["basic_flatten_codes<br/>code_size * element_count"]
        GraphMem["bottom_graph<br/>(max_degree + 1) * sizeof(InnerIdType) * element_count"]
        PreciseMem["high_precise_codes<br/>code_size * element_count (if use_reorder)"]
        SparseGraphMem["route_graphs<br/>~5% of elements * (max_degree/2 + 1) * sizeof(InnerIdType)"]
    end
    
    BasicCodes -.uses BlockManager.-> CodeMem
    BottomGraph -.uses BlockManager.-> GraphMem
    PreciseCodes -.optional.-> PreciseMem
    RouteGraphs -.sparse.-> SparseGraphMem
```

Each component uses BlockManager internally for efficient memory management:
- **FlattenInterface implementations**: Store quantized/compressed vectors in blocks
- **GraphInterface implementations**: Store neighbor lists in blocks
- **Resize strategy**: Allocate memory in powers of 2 (`resize_increase_count_bit_`)

Sources: [src/algorithm/hgraph.h:328-374](), [src/algorithm/hgraph.cpp:60-90](), [src/algorithm/hgraph.cpp:432-479]()

## Memory Estimation Methods

### EstimateMemory in Indexes

Indexes provide `EstimateMemory()` methods to predict memory requirements before building:

#### HGraph Memory Estimation

```mermaid
graph TB
    subgraph "HGraph::EstimateMemory(num_elements)"
        Input["num_elements: uint64_t"]
        RoundUp["element_count = next_power_of_2(num_elements)"]
        BlockCeil["block_memory_ceil(memory, block_size)"]
    end
    
    subgraph "Component Calculations"
        BasicCodes["basic_flatten_codes<br/>code_size * element_count<br/>Rounded to block boundary"]
        BottomGraph["bottom_graph<br/>(max_degree + 1) * sizeof(InnerIdType) * element_count<br/>Rounded to block boundary"]
        PreciseCodes["high_precise_codes (if use_reorder)<br/>code_size * element_count<br/>Rounded to block boundary"]
        ExtraInfo["extra_infos (if configured)<br/>extra_info_size * element_count<br/>Rounded to block boundary"]
        LabelMap["label_table<br/>element_count * (sizeof(pair) + 2*sizeof(void*))"]
        SparseGraphs["route_graphs<br/>~5% of elements * (max_degree/2 + 1) * sizeof(InnerIdType)"]
        OtherMem["Per-element overhead<br/>sizeof(LabelType) + sizeof(shared_mutex) + sizeof(shared_ptr)"]
    end
    
    subgraph "Total Calculation"
        Sum["Sum all components"]
        Result["Return estimated bytes"]
    end
    
    Input --> RoundUp
    RoundUp --> BasicCodes
    RoundUp --> BottomGraph
    RoundUp --> PreciseCodes
    RoundUp --> ExtraInfo
    RoundUp --> LabelMap
    RoundUp --> SparseGraphs
    RoundUp --> OtherMem
    
    BasicCodes --> BlockCeil
    BottomGraph --> BlockCeil
    PreciseCodes --> BlockCeil
    ExtraInfo --> BlockCeil
    
    BlockCeil --> Sum
    LabelMap --> Sum
    SparseGraphs --> Sum
    OtherMem --> Sum
    Sum --> Result
```

The estimation accounts for:
- **Block alignment**: Memory rounded up to block boundaries for BlockManager
- **Power-of-2 growth**: Capacity increases in powers of 2 based on `resize_increase_count_bit_`
- **Hierarchical structure**: Route graphs consume ~5% of elements at reduced degree
- **Optional features**: Precise codes, extra info, raw vectors added conditionally

Example calculation:
```
Given: 1M vectors, dim=128, SQ8 quantization, max_degree=64, block_size=128MB
- basic_flatten_codes: 128 bytes * 1M = 128MB → 128MB (aligned)
- bottom_graph: 65 * 4 bytes * 1M = 260MB → 256MB (aligned)  
- label_table: 1M * 24 bytes = 24MB
- route_graphs: 50k * 33 * 4 bytes = 6.6MB
- other: 1M * 32 bytes = 32MB
Total: ~447MB
```

Sources: [src/algorithm/hgraph.cpp:432-479]()

#### HNSW Memory Estimation

```cpp
uint64_t estimateMemory(uint64_t num_elements) {
    size_t size = 0;
    size += sizeof(unsigned short int) * num_elements;  // visited_list_pool_
    size += sizeof(int) * num_elements;                 // element_levels_
    size += num_elements * size_data_per_element_;      // data_level0_memory_
    if (use_reversed_edges_) {
        size += sizeof(reverselinklist*) * num_elements;  
        size += sizeof(UnorderedMap<int, reverselinklist>*) * num_elements;
    }
    if (normalize_) {
        size += sizeof(float) * num_elements;  // molds_
    }
    size += sizeof(void*) * num_elements;              // link_lists_
    size += sizeof(std::shared_mutex) * num_elements;  // points_locks_
    return size;
}
```

HNSW estimation is simpler as it uses a single BlockManager for level-0 data. Higher-level link lists are allocated on-demand and not included in base estimation.

Sources: [src/algorithm/hnswlib/hnswalg.cpp:137-154]()

## Memory Layout Optimization

## Power-of-2 Resizing Strategy

### Algorithm and Implementation

VSAG indexes use power-of-2 growth to minimize resize operations and maintain efficient address computation:

```mermaid
graph TB
    subgraph "HGraph::resize(new_size)"
        Input["Input: new_size (requested capacity)"]
        CalcNext["next_capacity =<br/>next_multiple_of_power_of_two(new_size, resize_increase_count_bit_)"]
        CheckResize["if (next_capacity > max_capacity_)"]
        ResizeComponents["Resize each component:<br/>basic_flatten_codes_->Resize(next_capacity)<br/>bottom_graph_->Resize(next_capacity)<br/>high_precise_codes_->Resize(next_capacity)<br/>extra_infos_->Resize(next_capacity)"]
        UpdateCapacity["max_capacity_ = next_capacity"]
    end
    
    subgraph "Utility Function"
        NextPowerOf2["next_multiple_of_power_of_two(n, bit):<br/>mask = (1 << bit) - 1<br/>return (n + mask) & ~mask"]
    end
    
    subgraph "Example Sequence"
        Seq["resize_increase_count_bit_ = 19 (512K)<br/>Requests: 100K → 600K → 1.5M<br/>Capacities: 512K → 1M → 2M"]
    end
    
    Input --> CalcNext
    CalcNext --> CheckResize
    CheckResize -->|yes| ResizeComponents
    ResizeComponents --> UpdateCapacity
    
    CalcNext -.uses.-> NextPowerOf2
    NextPowerOf2 -.example.-> Seq
```

The `next_multiple_of_power_of_two()` utility rounds up to the next multiple of 2^bit:
```cpp
inline uint64_t next_multiple_of_power_of_two(uint64_t n, uint64_t bit) {
    uint64_t mask = (1ULL << bit) - 1;
    return (n + mask) & ~mask;
}
```

Benefits of this strategy:
- **Amortized O(1) insertion**: Resizes become exponentially less frequent
- **Cache-friendly**: Power-of-2 alignment improves cache line utilization  
- **Predictable memory**: Capacity sequence is deterministic
- **Efficient computation**: Bit operations avoid expensive division/modulo

Sources: [src/algorithm/hgraph.cpp:630](), [src/utils/util_functions.h:1-100]()

### Resize Trigger Points

Resizes occur at calculated trigger points based on `resize_increase_count_bit_`:

| resize_bit | Increment | Capacity Sequence | Memory Overhead |
|-----------|-----------|------------------|----------------|
| 10 | 1K | 1K → 2K → 4K → 8K | Low (max 50% overhead) |
| 16 | 64K | 64K → 128K → 256K | Moderate (~50% average) |
| 19 | 512K | 512K → 1M → 2M | Higher (~50% average) |
| 20 | 1M | 1M → 2M → 4M | Higher (~50% average) |

The bit value is determined by block size and element size:
```
resize_increase_count_bit_ = max(10, log2(block_size / element_size))
```

Default 128MB blocks with typical 256-byte elements → bit = 19 (512K increments).

Sources: [src/algorithm/hgraph.cpp:72-89](), [src/algorithm/hgraph.h:369-370]()

### Cache Locality and Memory Access

The BlockManager design optimizes cache performance:

| Access Pattern | Optimization |
|----------------|--------------|
| Sequential scan | Elements stored contiguously within blocks |
| Random access | Fast O(1) address translation via bit shifts |
| Graph traversal | Neighbors stored in adjacent memory in graph blocks |
| Search operations | Visited list pool reuses allocated memory |

The fixed block size (128MB default) is chosen to:
- Fit within L3 cache for hot blocks
- Minimize TLB misses with large pages
- Balance allocation overhead vs. fragmentation

Sources: [src/algorithm/hgraph.cpp:72-89](), [src/algorithm/hnswlib/hnswalg.cpp:68-79]()

## Resource Management and Cleanup

### Allocator Integration Pattern

All index components receive the same allocator for consistent memory management:

```mermaid
graph TB
    subgraph "Index Construction Flow"
        UserCode["User Code<br/>auto allocator = SafeAllocator::FactoryDefaultAllocator()"]
        CommonParam["IndexCommonParam<br/>common_param.allocator_ = allocator"]
        IndexCtor["Index Constructor<br/>HGraph/HNSW(param, common_param)"]
        StoreAlloc["Store allocator_:<br/>allocator_ = common_param.allocator_.get()"]
    end
    
    subgraph "Component Creation"
        CreateFlatten["basic_flatten_codes_ =<br/>FlattenInterface::MakeInstance(param, common_param)"]
        CreateGraph["bottom_graph_ =<br/>GraphInterface::MakeInstance(param, common_param)"]
        CreateExtra["extra_infos_ =<br/>ExtraInfoInterface::MakeInstance(param, common_param)"]
        CreateLabel["label_table_ =<br/>new LabelTable(allocator_)"]
    end
    
    subgraph "Memory Operations"
        AllUseAlloc["All components use same allocator_<br/>for Allocate/Deallocate/Reallocate"]
    end
    
    UserCode --> CommonParam
    CommonParam --> IndexCtor
    IndexCtor --> StoreAlloc
    
    StoreAlloc --> CreateFlatten
    StoreAlloc --> CreateGraph
    StoreAlloc --> CreateExtra
    StoreAlloc --> CreateLabel
    
    CreateFlatten --> AllUseAlloc
    CreateGraph --> AllUseAlloc
    CreateExtra --> AllUseAlloc
    CreateLabel --> AllUseAlloc
```

This pattern ensures:
- **Unified tracking**: All allocations from single allocator enable accurate usage tracking
- **Consistent policy**: Same allocation/deallocation behavior across components  
- **Custom pools**: User can provide arena allocator for entire index
- **Testing**: Mock allocators can track and verify all allocations

Sources: [src/algorithm/hgraph.cpp:45-103](), [src/algorithm/inner_index_interface.cpp:35-68]()

### RAII and Destructor Chain

Indexes use RAII (Resource Acquisition Is Initialization) for automatic cleanup:

```mermaid
graph TB
    subgraph "Index Destructor Sequence"
        IndexDtor["~HGraph() or ~HNSW()<br/>Destructor invoked"]
        SmartPtrDtor["Smart pointer members destroyed:<br/>basic_flatten_codes_.reset()<br/>bottom_graph_.reset()<br/>route_graphs_.clear()"]
        ComponentDtor["Component destructors called:<br/>~FlattenInterface()<br/>~GraphInterface()"]
        BlockMgrDtor["~BlockManager() or ~MemoryBlockIO()<br/>Iterate blocks and deallocate"]
        AllocDeallocate["allocator_->Deallocate(block)<br/>for each block"]
    end
    
    subgraph "Allocator Lifetime"
        AllocSharedPtr["IndexCommonParam holds<br/>shared_ptr<Allocator>"]
        AllocRefCount["Allocator destroyed when<br/>last Index destroyed"]
    end
    
    IndexDtor --> SmartPtrDtor
    SmartPtrDtor --> ComponentDtor
    ComponentDtor --> BlockMgrDtor
    BlockMgrDtor --> AllocDeallocate
    
    AllocSharedPtr -.outlives.-> IndexDtor
    IndexDtor --> AllocRefCount
```

Destructor responsibilities by component:

| Component | Destructor Action | Memory Freed |
|-----------|------------------|--------------|
| `HGraph::~HGraph()` | Reset smart pointers, clear containers | None directly |
| `FlattenInterface::~FlattenInterface()` | Destroy MemoryBlockIO | All vector storage blocks |
| `GraphInterface::~GraphInterface()` | Destroy SparseGraphDataCell | All graph neighbor blocks |
| `BlockManager::~BlockManager()` | Deallocate all blocks | All block allocations |
| `LabelTable::~LabelTable()` | Clear UnorderedMap | Hash table storage |

The allocator's shared_ptr ensures it outlives all indexes sharing it.

Sources: [src/algorithm/hgraph.cpp:45-103](), [src/algorithm/hnswlib/hnswalg.cpp:156-173](), [src/io/memory_block_io.cpp:1-100]()

### Thread-Safe Shared Ownership

Components accessed during concurrent operations use `shared_ptr` for safe lifetime management:

```mermaid
graph TB
    subgraph "HGraph Concurrent-Safe Components"
        Pool["pool_: shared_ptr<VisitedListPool><br/>Reused visited arrays for search"]
        Searcher["searcher_: shared_ptr<BasicSearcher><br/>Search algorithm implementation"]
        Reorder["reorder_: shared_ptr<FlattenReorder><br/>High-precision reordering"]
    end
    
    subgraph "Search Thread Access"
        SearchCall["KnnSearch() called"]
        AcquirePtr["Copy shared_ptrs:<br/>auto visited = pool_->TakeOne()<br/>auto result = searcher_->Search(...)"]
        UseComponents["Use components safely<br/>even if another thread resizes"]
        ReleasePtr["Return resources:<br/>pool_->ReturnOne(visited)"]
    end
    
    subgraph "Resize Thread"
        ResizeCall["Add() triggers resize()"]
        NoDestroy["Components NOT destroyed<br/>shared_ptr keeps alive"]
        SearchCompletes["Search threads complete"]
        RefCountZero["Last shared_ptr released<br/>Component destroyed"]
    end
    
    SearchCall --> AcquirePtr
    AcquirePtr --> UseComponents
    UseComponents --> ReleasePtr
    
    ResizeCall --> NoDestroy
    ReleasePtr --> SearchCompletes
    SearchCompletes --> RefCountZero
```

Benefits:
- **No premature destruction**: Components remain valid while searches use them
- **Automatic cleanup**: Components destroyed when last reference released
- **Thread-safe reference counting**: `shared_ptr` uses atomic operations
- **No manual tracking**: Compiler handles lifetime management

Sources: [src/algorithm/hgraph.h:361-381](), [src/algorithm/hgraph.cpp:90-92]()

## Performance Considerations

### Memory Access Patterns

| Strategy | Best For | Trade-offs |
|----------|----------|------------|
| `MemoryIO` | Sequential access, moderate sizes | Simple but may require large copies on resize |
| `MemoryBlockIO` | Random access, large datasets | More complex but avoids memory moves |
| Direct pointers | High-performance reads | Requires careful lifetime management |

### Block Size Optimization

The `MemoryBlockIO` default block size of 128MB is optimized for:
- Minimizing block allocation overhead
- Reducing cross-block operation frequency  
- Balancing memory usage vs. fragmentation
- Leveraging power-of-2 addressing for fast bit operations

Sources: [src/io/memory_block_io.h:121-127](), [src/io/memory_block_io.h:96-108]()

### Zero-Copy Operations

Both IO implementations support zero-copy reads when possible:
- `MemoryIO`: Always returns direct pointers (contiguous memory)
- `MemoryBlockIO`: Returns direct pointers for single-block reads, allocates temporary buffer for cross-block reads

This optimization eliminates unnecessary memory copies for performance-critical operations while maintaining a consistent API.

Sources: [src/io/memory_io.h:99-106](), [src/io/memory_block_io.h:172-186]()

---

# Page: Concurrency and Thread Safety

# Concurrency and Thread Safety

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cpp/107_index_pyramid.cpp](examples/cpp/107_index_pyramid.cpp)
- [include/vsag/index.h](include/vsag/index.h)
- [include/vsag/index_features.h](include/vsag/index_features.h)
- [src/algorithm/hgraph.cpp](src/algorithm/hgraph.cpp)
- [src/algorithm/hgraph.h](src/algorithm/hgraph.h)
- [src/algorithm/inner_index_interface.cpp](src/algorithm/inner_index_interface.cpp)
- [src/algorithm/inner_index_interface.h](src/algorithm/inner_index_interface.h)
- [src/algorithm/pyramid.cpp](src/algorithm/pyramid.cpp)
- [src/algorithm/pyramid.h](src/algorithm/pyramid.h)
- [src/algorithm/pyramid_zparameters.cpp](src/algorithm/pyramid_zparameters.cpp)
- [src/algorithm/pyramid_zparameters.h](src/algorithm/pyramid_zparameters.h)
- [src/algorithm/pyramid_zparameters_test.cpp](src/algorithm/pyramid_zparameters_test.cpp)
- [src/index/index_impl.h](src/index/index_impl.h)
- [tests/test_hgraph.cpp](tests/test_hgraph.cpp)
- [tests/test_index.cpp](tests/test_index.cpp)
- [tests/test_index.h](tests/test_index.h)
- [tests/test_pyramid.cpp](tests/test_pyramid.cpp)

</details>



This document describes the concurrency control mechanisms and thread safety guarantees in vsag. It covers the multi-level locking strategies, thread pool usage, and concurrent operation patterns implemented across different index types.

For information about building indexes with multiple threads, see [Build System](#5.1). For details on parallel search optimizations at the SIMD level, see [SIMD Optimizations](#4.1).

## Overview

vsag implements a sophisticated concurrency model that allows multiple operations to proceed safely in parallel while maintaining index consistency. The system uses a combination of:

- **Multi-level mutex hierarchy** with different locks protecting different subsystems
- **Fine-grained locking** using per-point mutex arrays for graph modifications
- **Thread pools** for parallelizing build and search operations
- **Shared mutexes** (`std::shared_mutex`) allowing concurrent read access

The concurrency model varies by index type, with HGraph and Pyramid providing the most comprehensive concurrent operation support.

## Multi-Level Locking Hierarchy

### Mutex Types and Responsibilities

vsag employs multiple mutex types to protect different aspects of index state:

#### Global Mutex (`global_mutex_`)
- **Type**: `std::shared_mutex`
- **Purpose**: Protects index-wide state transitions and structural changes
- **Used by**: HGraph
- **Location**: [src/algorithm/hgraph.h:363]()

#### Add Mutex (`add_mutex_`)
- **Type**: `std::shared_mutex`  
- **Purpose**: Serializes vector insertion operations to prevent race conditions during capacity expansion
- **Used by**: HGraph
- **Typical usage**: Acquired exclusively during `Add()` operations
- **Location**: [src/algorithm/hgraph.h:365]()

```mermaid
graph TB
    subgraph "HGraph Mutex Hierarchy"
        GM["global_mutex_<br/>(std::shared_mutex)<br/>Index-wide operations"]
        AM["add_mutex_<br/>(std::shared_mutex)<br/>Insertion operations"]
        LLM["label_lookup_mutex_<br/>(std::shared_mutex)<br/>ID mapping"]
        NM["neighbors_mutex_<br/>(PointsMutex)<br/>Per-point graph edges"]
    end
    
    subgraph "Protected Operations"
        Build["Build()<br/>Write lock: global_mutex_"]
        Add["Add()<br/>Write lock: add_mutex_"]
        Search["KnnSearch()<br/>No global locks"]
        UpdateID["UpdateId()<br/>Write lock: label_lookup_mutex_"]
        GraphMod["Graph Edge Modification<br/>Lock: neighbors_mutex_[inner_id]"]
    end
    
    GM -.protects.-> Build
    AM -.protects.-> Add
    LLM -.protects.-> UpdateID
    NM -.protects.-> GraphMod
    
    Search -.concurrent_with.-> Search
    Search -.concurrent_with.-> GraphMod
```

**Mutex Hierarchy Diagram: HGraph locking structure with different mutex types protecting different operations**

Sources: [src/algorithm/hgraph.h:363-365](), [src/algorithm/hgraph.cpp:539-662-701]()

#### Label Lookup Mutex (`label_lookup_mutex_`)
- **Type**: `std::shared_mutex`
- **Purpose**: Protects the bidirectional mapping between external user IDs and internal sequential IDs
- **Used by**: All index types inheriting from `InnerIndexInterface`
- **Access pattern**: Shared lock for lookups, exclusive lock for insertions/updates
- **Location**: [src/algorithm/inner_index_interface.h:432]()

#### Neighbors Mutex (`neighbors_mutex_`)
- **Type**: `MutexArrayPtr` (array of `std::shared_mutex`)
- **Purpose**: Provides per-vector fine-grained locking for graph edge modifications
- **Implementation**: `PointsMutex` class maintains an array that grows with the index
- **Used by**: HGraph, Pyramid
- **Advantage**: Allows concurrent modifications to different vectors without contention
- **Location**: [src/algorithm/hgraph.h:364](), [src/algorithm/hgraph.cpp:59]()

### Pyramid IndexNode Mutex

Pyramid uses a different concurrency model with per-node locking:

```cpp
// IndexNode in Pyramid
std::shared_mutex mutex_;  // Protects node state and children map
```

Each `IndexNode` in the hierarchical tree structure has its own mutex, allowing concurrent operations on different branches of the tree.

**Location**: [src/algorithm/pyramid.h:77]()

## Locking Patterns

### HGraph Add Operation

The `Add()` operation in HGraph demonstrates the multi-level locking strategy:

```mermaid
sequenceDiagram
    participant Client
    participant Add
    participant LabelTable
    participant BasicCodes
    participant Graph
    participant ThreadPool

    Client->>Add: Add(dataset)
    
    Note over Add: 1. Acquire add_mutex_
    Add->>Add: scoped_lock(add_mutex_)
    Add->>Add: Train() if first add
    Add->>Add: get_unique_inner_ids()
    Add->>Add: resize(new_count)
    
    Note over Add: 2. Acquire label_lookup_mutex_
    Add->>LabelTable: scoped_lock(label_lookup_mutex_)
    Add->>LabelTable: Insert(inner_id, label)
    
    Note over Add: 3. Parallel add via thread pool
    loop For each vector
        Add->>ThreadPool: Enqueue add_func
        ThreadPool->>BasicCodes: InsertVector()
        ThreadPool->>Graph: add_one_point()
        Note over Graph: Acquires neighbors_mutex_[inner_id]
    end
    
    ThreadPool-->>Add: All futures complete
    Add-->>Client: Return failed_ids
```

**HGraph Add Operation Sequence: Shows the progression of lock acquisitions during vector insertion**

Sources: [src/algorithm/hgraph.cpp:652-737]()

Key points:
1. **Line 662**: `scoped_lock` on `add_mutex_` protects the entire insertion logic
2. **Line 701**: Another `scoped_lock` acquires `add_mutex_` for `get_unique_inner_ids()`
3. **Line 708-710**: `scoped_lock` on `label_lookup_mutex_` for ID insertion
4. **Line 724-730**: Work is enqueued to thread pool for parallel processing
5. Each graph modification acquires only the specific point's mutex from `neighbors_mutex_`

### Search Operation (Lock-Free)

Search operations in HGraph are designed to run concurrently without acquiring global locks:

```mermaid
graph LR
    subgraph "Concurrent Searches"
        S1["Search Thread 1"]
        S2["Search Thread 2"]
        S3["Search Thread 3"]
    end
    
    subgraph "Shared Read-Only Data"
        BC["basic_flatten_codes_<br/>(vector data)"]
        BG["bottom_graph_<br/>(graph structure)"]
        RG["route_graphs_<br/>(hierarchical layers)"]
        LT["label_table_<br/>(ID mapping)"]
    end
    
    subgraph "Thread-Local Resources"
        VL1["VisitedListPool<br/>TakeOne()"]
        VL2["VisitedListPool<br/>TakeOne()"]
        VL3["VisitedListPool<br/>TakeOne()"]
    end
    
    S1 --> VL1
    S2 --> VL2
    S3 --> VL3
    
    VL1 -.read.-> BC
    VL1 -.read.-> BG
    VL1 -.read.-> RG
    VL1 -.read.-> LT
    
    VL2 -.read.-> BC
    VL2 -.read.-> BG
    VL2 -.read.-> RG
    VL2 -.read.-> LT
    
    VL3 -.read.-> BC
    VL3 -.read.-> BG
    VL3 -.read.-> RG
    VL3 -.read.-> LT
```

**Concurrent Search Pattern: Multiple search threads operate on shared read-only data using thread-local resources**

The search path through HGraph:
1. **No global mutex acquisition** - searches proceed without blocking each other
2. **VisitedListPool** provides thread-local visited lists to avoid contention
3. **Read-only access** to graph and vector data structures
4. **Return visited list** to pool after search completes

Sources: [src/algorithm/hgraph.cpp:741-893](), [src/algorithm/hgraph.cpp:959-979]()

## Thread Pools and Parallel Operations

### SafeThreadPool

vsag uses `SafeThreadPool` for parallelizing build and add operations:

```cpp
std::shared_ptr<SafeThreadPool> build_pool_{nullptr};
```

**Configuration**:
- Thread count specified via `build_thread_count_` parameter
- Pool size can be adjusted dynamically via `SetPoolSize()`
- Shared across multiple operations within an index

**Location**: [src/algorithm/inner_index_interface.h:460]()

### Parallel Search with ParallelSearcher

HGraph supports parallel search using `ParallelSearcher`:

```cpp
ParallelSearcherPtr parallel_searcher_;
```

When `parallel_search_thread_count > 1` in search parameters:
1. Query is distributed across multiple threads
2. Each thread searches a portion of the graph concurrently
3. Results are merged before returning

**Implementation**: [src/algorithm/hgraph.cpp:90-91](), [src/algorithm/hgraph.cpp:968-970]()

### Thread Pool Usage in Build Operations

```mermaid
graph TB
    subgraph "Build Operation Flow"
        BuildCall["Build(dataset)"]
        Train["Train()<br/>Quantizer training"]
        
        subgraph "Parallel Phase"
            Enqueue["Enqueue tasks<br/>to build_pool_"]
            T1["Thread 1:<br/>InsertVector()<br/>GraphBuild()"]
            T2["Thread 2:<br/>InsertVector()<br/>GraphBuild()"]
            TN["Thread N:<br/>InsertVector()<br/>GraphBuild()"]
        end
        
        Wait["Wait for futures<br/>future.get()"]
        Optimize["elp_optimize()<br/>if enabled"]
    end
    
    BuildCall --> Train
    Train --> Enqueue
    Enqueue --> T1
    Enqueue --> T2
    Enqueue --> TN
    T1 --> Wait
    T2 --> Wait
    TN --> Wait
    Wait --> Optimize
```

**Build Operation Thread Pool Usage: Parallel vector insertion and graph construction**

Sources: [src/algorithm/hgraph.cpp:117-129](), [src/algorithm/hgraph.cpp:724-735]()

## Index-Specific Concurrency Models

### HGraph Concurrency

HGraph provides comprehensive concurrent operation support:

#### Supported Concurrent Operations

| Operation | Concurrency Level | Locking Strategy |
|-----------|------------------|------------------|
| `KnnSearch()` | Fully concurrent | No global locks, thread-local `VisitedList` |
| `Add()` | Serialized at top level | Exclusive `add_mutex_`, parallel at vector level |
| `UpdateId()` | Concurrent with search | Exclusive `label_lookup_mutex_` |
| `UpdateVector()` | Concurrent with search | Point-specific lock in `neighbors_mutex_` |
| `Remove()` | Concurrent with search | Updates mark vector as deleted |

#### Features Enabling Concurrency

**SUPPORT_SEARCH_CONCURRENT**: Multiple threads can search simultaneously
- Implemented via lock-free search path
- Each thread gets its own `VisitedList` from pool
- No contention on shared data structures

**SUPPORT_ADD_CONCURRENT**: Controlled parallel insertion
- Top-level serialization via `add_mutex_`
- Parallel processing of individual vectors via thread pool
- Each vector's graph edges protected by fine-grained locks

**SUPPORT_UPDATE_ID_CONCURRENT** and **SUPPORT_UPDATE_VECTOR_CONCURRENT**:
- Updates acquire only necessary locks
- Can proceed concurrently with searches
- Point-specific modifications use `neighbors_mutex_[inner_id]`

**Location**: [src/algorithm/hgraph.cpp:45-103]()

#### HGraph Resize Operation

The resize operation demonstrates the careful coordination needed for concurrent-safe capacity expansion:

```cpp
void HGraph::resize(uint64_t new_size) {
    // Atomic check and update of capacity
    InnerIdType old_capacity = max_capacity_.load();
    if (new_size <= old_capacity) {
        return;
    }
    
    // Round up to power of 2 for efficient allocation
    new_size = next_multiple_of_power_of_two(new_size, resize_increase_count_bit_);
    
    // Atomic compare-and-swap to avoid duplicate resizes
    if (max_capacity_.compare_exchange_strong(old_capacity, new_size)) {
        // Resize all data structures
        basic_flatten_codes_->Resize(new_size);
        bottom_graph_->Resize(new_size);
        neighbors_mutex_->Resize(new_size);
        label_table_->Resize(new_size);
        // ... other structures
    }
}
```

**Key mechanisms**:
1. **Atomic capacity check**: `max_capacity_` is `std::atomic<InnerIdType>`
2. **Compare-and-swap**: Only one thread performs the resize
3. **Coordinated resizing**: All components resize together
4. **Power-of-2 sizing**: Reduces frequency of resizes

Sources: [src/algorithm/hgraph.cpp:704](), [src/algorithm/hgraph.h:367]()

### Pyramid Concurrency

Pyramid uses a hierarchical node-based locking model:

#### Per-Node Concurrency

```cpp
class IndexNode {
    mutable std::shared_mutex mutex_;  // Protects this node
    UnorderedMap<std::string, std::shared_ptr<IndexNode>> children_;
    // ...
};
```

**Access patterns**:
- **GetChild()**: Acquires `std::unique_lock` to check/create children [src/algorithm/pyramid.cpp:77-88]()
- **Build()**: Acquires `std::unique_lock` for node initialization [src/algorithm/pyramid.cpp:52-67]()
- **Search()**: Read-only access, no exclusive locks needed

#### Advantages of Hierarchical Locking

1. **Independent branches**: Operations on different tree branches don't contend
2. **Fine-grained parallelism**: Multiple threads can work on different paths simultaneously
3. **Scalability**: Lock contention decreases as tree grows deeper

Sources: [src/algorithm/pyramid.h:42-87](), [src/algorithm/pyramid.cpp:41-89]()

## Concurrent Operation Testing

The test suite validates concurrent behavior extensively:

### Concurrent Search Test

```cpp
void TestIndex::TestConcurrentKnnSearch(
    const IndexPtr& index,
    const TestDatasetPtr& dataset,
    const std::string& search_param,
    float expected_recall,
    bool expected_success)
```

- Spawns multiple threads performing searches simultaneously
- Validates that all searches complete successfully
- Verifies recall is maintained under concurrent load

**Location**: [tests/test_index.cpp:211-220]()

### Concurrent Add Test

```cpp
void TestIndex::TestConcurrentAdd(
    const IndexPtr& index,
    const TestDatasetPtr& dataset,
    bool expected_success)
```

- Tests parallel vector insertion
- Ensures all vectors are successfully added
- Validates index consistency after concurrent adds

**Location**: [tests/test_index.cpp:235-238]()

### Concurrent Add-Search-Remove Test

```cpp
void TestIndex::TestConcurrentAddSearchRemove(
    const IndexPtr& index,
    const TestDatasetPtr& dataset,
    const std::string& search_param,
    bool expected_success)
```

- Runs add, search, and remove operations concurrently
- Most demanding test of thread safety
- Validates that operations don't corrupt index state

**Location**: [tests/test_index.cpp:240-244]()

## VisitedList Pool for Lock-Free Search

A key mechanism enabling concurrent searches is the `VisitedListPool`:

```cpp
std::shared_ptr<VisitedListPool> pool_{nullptr};
```

**Design**:
- **Pool of pre-allocated visited lists** to avoid allocation overhead
- **TakeOne()**: Gets a visited list for exclusive use by one search thread
- **ReturnOne()**: Returns the list to the pool for reuse
- **Thread-local**: Each search thread operates on its own visited list

**Usage pattern**:
```cpp
VisitedListPtr visited_list = this->pool_->TakeOne();
// ... perform search using visited_list ...
this->pool_->ReturnOne(visited_list);
```

This design eliminates the need for locks during search graph traversal.

Sources: [src/algorithm/hgraph.cpp:959-979](), [src/algorithm/hgraph.h:361]()

## Memory Ordering and Atomic Operations

### Atomic Counters

Several counters use atomic types to avoid locks:

```cpp
std::atomic<uint64_t> total_count_{0};      // Total vectors in index
std::atomic<InnerIdType> max_capacity_{0};  // Current capacity
std::atomic<int64_t> delete_count_{0};      // Number of deleted vectors
```

These are accessed using `load()` and `store()` with appropriate memory ordering, or via atomic operations like `compare_exchange_strong()`.

**Location**: [src/algorithm/hgraph.h:359-374]()

## Best Practices for Concurrent Operations

### For Index Users

1. **Prefer concurrent searches**: Search operations are fully concurrent and scale linearly with threads
2. **Batch additions**: Use `Build()` or batched `Add()` calls rather than many small adds
3. **Separate read/write phases**: Build the index fully before serving search traffic for best performance
4. **Configure thread pools**: Set `build_thread_count` appropriately for your hardware

### For Index Developers

1. **Minimize lock scope**: Acquire locks for the shortest duration necessary
2. **Use fine-grained locks**: Prefer per-point locks over global locks where possible
3. **Avoid nested locks**: Document and carefully order any necessary nested lock acquisitions to prevent deadlock
4. **Use shared_mutex**: Allow concurrent readers when write access isn't needed
5. **Atomic operations**: Use atomics for simple counters to avoid lock overhead
6. **Thread-local resources**: Allocate per-thread resources (like VisitedList) to avoid contention

Sources: [src/algorithm/hgraph.cpp:45-103](), [src/algorithm/inner_index_interface.cpp:35-68]()

## Summary Table: Concurrency by Index Type

| Index Type | Search Concurrency | Add Concurrency | Update Concurrency | Locking Model |
|------------|-------------------|-----------------|-------------------|---------------|
| HGraph | Full | Serialized top-level, parallel vector-level | Concurrent with search | Multi-level: global + add + label + neighbors |
| Pyramid | Full | Serialized | Not supported | Per-node hierarchical |
| HNSW | Full | Serialized | Limited | Similar to HGraph |
| IVF | Full | Serialized | Not supported | Bucket-level locking |
| BruteForce | Full | Serialized | Not supported | Simple mutex |

Sources: [src/algorithm/hgraph.h:48-384](), [src/algorithm/pyramid.h:90-196]()

---

**Key Takeaway**: vsag achieves high concurrency through a carefully designed multi-level locking strategy, with fine-grained locks protecting independent subsystems, thread pools for parallel work, and lock-free search paths. The HGraph index provides the most comprehensive concurrent operation support, while Pyramid uses a hierarchical locking model that scales with tree depth.

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.circleci/fresh_ci_cache.commit](.circleci/fresh_ci_cache.commit)
- [.github/workflows/asan_build_and_test.yml](.github/workflows/asan_build_and_test.yml)
- [.github/workflows/asan_with_simd_option.yml](.github/workflows/asan_with_simd_option.yml)
- [.github/workflows/check_compatibility.yml](.github/workflows/check_compatibility.yml)
- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/daily_test.yml](.github/workflows/daily_test.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/tsan_build_and_test.yml](.github/workflows/tsan_build_and_test.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)
- [include/vsag/vsag.h](include/vsag/vsag.h)
- [tests/fixtures/fixtures.cpp](tests/fixtures/fixtures.cpp)
- [tests/fixtures/fixtures.h](tests/fixtures/fixtures.h)
- [tests/fixtures/test_dataset.cpp](tests/fixtures/test_dataset.cpp)
- [tests/fixtures/test_dataset.h](tests/fixtures/test_dataset.h)
- [tests/fixtures/test_dataset_pool.cpp](tests/fixtures/test_dataset_pool.cpp)
- [tests/fixtures/test_dataset_pool.h](tests/fixtures/test_dataset_pool.h)

</details>



This guide provides comprehensive information for developers contributing to the vsag project. It covers the build system architecture, testing framework, and continuous integration/deployment pipeline. For information about using vsag as a library, see [Getting Started](#1.1). For API documentation, see [API Reference](#6).

## Build System Architecture

The vsag build system uses a two-tier approach: a developer-friendly Makefile provides convenient targets, while CMake handles the actual build configuration and dependency management.

### Build System Overview

```mermaid
graph TB
    Dev["Developer"]
    Makefile["Makefile<br/>User Interface"]
    CMake["CMakeLists.txt<br/>Build Configuration"]
    
    subgraph "Build Types"
        Debug["Debug Build<br/>-O0 -g"]
        Release["Release Build<br/>-Ofast"]
        Sanitize["Sanitize Build<br/>-O2 + ASan/TSan"]
    end
    
    subgraph "Output Artifacts"
        LibStatic["libvsag_static.a"]
        LibShared["libvsag.so"]
        Tests["Test Executables<br/>unittests, functests"]
        Tools["Tools<br/>Optional"]
        PyBinds["_pyvsag.so<br/>Python Bindings"]
    end
    
    subgraph "Configuration Options"
        ASan["ENABLE_ASAN"]
        TSan["ENABLE_TSAN"]
        Coverage["ENABLE_COVERAGE"]
        CCache["ENABLE_CCACHE"]
        MKL["ENABLE_INTEL_MKL"]
        ABI["ENABLE_CXX11_ABI"]
    end
    
    Dev --> Makefile
    Makefile --> CMake
    CMake --> Debug
    CMake --> Release
    CMake --> Sanitize
    
    Debug --> LibStatic
    Debug --> LibShared
    Debug --> Tests
    Release --> LibStatic
    Release --> LibShared
    Release --> Tools
    Release --> PyBinds
    
    CMake -.configures.-> ASan
    CMake -.configures.-> TSan
    CMake -.configures.-> Coverage
    CMake -.configures.-> CCache
    CMake -.configures.-> MKL
    CMake -.configures.-> ABI
```

Sources: [Makefile:1-171](), [CMakeLists.txt:1-383]()

### Makefile Targets

The Makefile provides the primary developer interface with categorized targets for different workflows.

| Category | Target | Description |
|----------|--------|-------------|
| **Development** | `debug` | Build with debug symbols, no optimization |
| | `test` | Build and run all unit tests |
| | `asan` | Build with AddressSanitizer |
| | `test_asan` | Run tests with AddressSanitizer |
| | `tsan` | Build with ThreadSanitizer |
| | `test_tsan` | Run tests with ThreadSanitizer |
| | `clean` | Remove build directory |
| **Integration** | `fmt` | Format code with clang-format |
| | `cov` | Build with code coverage enabled |
| | `lint` | Run clang-tidy checks |
| | `fix-lint` | Auto-fix lint issues (use with caution) |
| | `test_parallel` | Run tests in parallel (for CI) |
| **Distribution** | `release` | Build optimized release version |
| | `dist-pre-cxx11-abi` | Build with pre-C++11 ABI |
| | `dist-cxx11-abi` | Build with C++11 ABI |
| | `dist-libcxx` | Build with libc++ |
| | `pyvsag` | Build Python wheel for specific version |
| | `pyvsag-all` | Build wheels for all Python versions |
| | `install` | Install release build to system |

Sources: [Makefile:35-171]()

### Environment Variables

The Makefile respects several environment variables for customization:

```
CMAKE_GENERATOR ?= "Unix Makefiles"    # or "Ninja" for faster builds
CMAKE_INSTALL_PREFIX ?= "/usr/local/"  # Installation directory
COMPILE_JOBS ?= 6                      # Parallel compilation jobs
DEBUG_BUILD_DIR ?= "./build/"          # Debug build output
RELEASE_BUILD_DIR ?= "./build-release/" # Release build output
VSAG_ENABLE_TESTS ?= ON                # Build tests
VSAG_ENABLE_PYBINDS ?= ON              # Build Python bindings
VSAG_ENABLE_TOOLS ?= ON                # Build tools
VSAG_ENABLE_EXAMPLES ?= ON             # Build examples
VSAG_ENABLE_INTEL_MKL ?= ON            # Use Intel MKL
VSAG_ENABLE_LIBAIO ?= ON               # Use libaio
```

Sources: [Makefile:2-13]()

### CMake Configuration Options

CMake provides fine-grained control over the build process through numerous options:

**Memory Safety Options:**
- `ENABLE_ASAN` - AddressSanitizer for memory error detection
- `ENABLE_TSAN` - ThreadSanitizer for race condition detection
- `ENABLE_COVERAGE` - Code coverage instrumentation

**Performance Options:**
- `ENABLE_THIN_LTO` - Thin Link Time Optimization
- `ENABLE_FRAME_POINTER` - Keep frame pointers for debugging
- `ENABLE_CCACHE` - Use ccache for faster rebuilds

**ABI/Library Options:**
- `ENABLE_CXX11_ABI` - Use C++11 ABI (default ON)
- `ENABLE_LIBCXX` - Use libc++ instead of libstdc++ (Clang only)
- `ENABLE_INTEL_MKL` - Use Intel MKL for BLAS operations

**SIMD Control Options:**
- `DISABLE_SSE_FORCE` - Disable SSE and higher
- `DISABLE_AVX_FORCE` - Disable AVX and higher
- `DISABLE_AVX2_FORCE` - Disable AVX2 and higher
- `DISABLE_AVX512_FORCE` - Disable AVX512
- `DISABLE_NEON_FORCE` - Disable ARM NEON
- `DISABLE_SVE_FORCE` - Disable ARM SVE

Sources: [CMakeLists.txt:52-76]()

## Building the Project

### Basic Build Commands

```bash
# Clone the repository
git clone https://github.com/antgroup/vsag.git
cd vsag

# Debug build (for development)
make debug

# Run tests
make test

# Release build (optimized)
make release

# Build with specific options
export CMAKE_GENERATOR="Ninja"
export COMPILE_JOBS=8
make debug
```

### Build Types Explained

The project supports three primary build types, each configured in [CMakeLists.txt:262-270]():

**Debug Build:**
- Flags: `-g -O0`
- Use: Development and debugging
- All assertions enabled
- No optimization for accurate debugging

**Release Build:**
- Flags: `-g -Ofast`
- Use: Production deployment
- Maximum optimization
- Debug symbols retained for profiling

**Sanitize Build:**
- Flags: `-g -O2`
- Use: Testing with sanitizers
- Moderate optimization to catch bugs
- Compatible with ASan/TSan

### Using ccache

ccache dramatically speeds up rebuilds by caching compilation results:

```bash
# Enable ccache
export ENABLE_CCACHE=ON
make debug

# ccache is automatically detected and enabled if installed
```

The build system automatically uses ccache when available and `ENABLE_CCACHE=ON` is set, as configured in [CMakeLists.txt:157-162]().

### Distribution Builds

The project provides three distribution variants for different deployment scenarios:

```bash
# Pre-C++11 ABI (compatible with older systems)
make dist-pre-cxx11-abi

# C++11 ABI (modern systems)
make dist-cxx11-abi

# libc++ build (Clang with libc++)
make dist-libcxx
```

Each distribution build:
1. Disables Intel MKL for portability
2. Runs the full test suite
3. Validates the build with `run-dist-tests`

Sources: [Makefile:133-151](), [CMakeLists.txt:77-134]()

## Testing Framework

The testing framework provides comprehensive utilities for generating test data, computing ground truth, and validating index behavior.

### Test Structure

```mermaid
graph TB
    subgraph "Test Executables"
        Unittests["unittests<br/>Unit Tests"]
        Functests["functests<br/>Functional Tests"]
        MockTests["tests_mockimpl<br/>Mock Implementation Tests"]
    end
    
    subgraph "Test Fixtures"
        Fixtures["fixtures.cpp<br/>Vector Generation"]
        TestDataset["TestDataset<br/>Complete Test Scenario"]
        TestPool["TestDatasetPool<br/>Dataset Caching"]
    end
    
    subgraph "Test Utilities"
        GenVec["GenerateVectors<br/>Float/Int8/Sparse"]
        BruteForce["brute_force<br/>Ground Truth"]
        GenAttr["generate_attributes<br/>Attribute Sets"]
        TempDir["TempDir<br/>Temporary Files"]
    end
    
    Unittests --> Fixtures
    Functests --> TestDataset
    MockTests --> Fixtures
    
    TestDataset --> Fixtures
    TestPool --> TestDataset
    
    Fixtures --> GenVec
    Fixtures --> BruteForce
    Fixtures --> GenAttr
    Fixtures --> TempDir
```

Sources: [tests/fixtures/fixtures.h:1-355](), [tests/fixtures/test_dataset.h:1-71]()

### Test Fixtures

The `fixtures` namespace provides fundamental test data generation utilities:

**Vector Generation:**
- `GenerateVectors<T>()` - Generate random vectors (float, int8, etc.)
- `GenerateSparseVectors()` - Generate sparse vectors with random dimensions
- `GenerateBinaryVectorsAndCodes()` - Generate binary vectors and codes
- `generate_vectors()` - Convenience wrapper for float vectors
- `generate_int8_codes()` - Generate int8 quantized vectors

**Ground Truth Computation:**
- `brute_force()` - Compute exact k-NN ground truth
- Supports L2, inner product, and cosine metrics
- Handles both dense and sparse vectors

**Test Data Helpers:**
- `generate_ids_and_vectors()` - Generate ID/vector pairs
- `generate_extra_infos()` - Generate extra info metadata
- `generate_attributes()` - Generate attribute sets for filtering
- `TempDir` - RAII temporary directory management

Sources: [tests/fixtures/fixtures.cpp:27-632](), [tests/fixtures/fixtures.h:31-355]()

### TestDataset Class

`TestDataset` encapsulates a complete test scenario with queries, ground truth, and filtering:

```mermaid
graph LR
    subgraph "TestDataset Components"
        Base["base_<br/>Base Vectors"]
        Query["query_<br/>Query Vectors"]
        GT["ground_truth_<br/>Top-k Results"]
        FilterGT["filter_ground_truth_<br/>Filtered Results"]
        RangeGT["range_ground_truth_<br/>Range Search Results"]
    end
    
    subgraph "Creation Methods"
        Create["CreateTestDataset<br/>Standard Dataset"]
        CreateNan["CreateNanDataset<br/>NaN Test Cases"]
    end
    
    Create --> Base
    Create --> Query
    Create --> GT
    Create --> FilterGT
    Create --> RangeGT
    
    CreateNan --> Base
    CreateNan --> Query
```

**Key Features:**
- Pre-computed ground truth for multiple query types
- Support for path-based filtering (Pyramid index)
- Configurable filter ratios and extra info
- Range search test data with computed radius

**Creation Parameters:**
- `dim` - Vector dimensionality
- `count` - Number of base vectors (queries are fixed at 100)
- `metric_str` - Distance metric ("l2", "ip", "cosine")
- `with_path` - Enable path-based filtering
- `valid_ratio` - Fraction of vectors passing filter (default 0.8)
- `vector_type` - "dense" or "sparse"
- `extra_info_size` - Size of extra info metadata

Sources: [tests/fixtures/test_dataset.cpp:321-407](), [tests/fixtures/test_dataset.h:24-71]()

### TestDatasetPool

`TestDatasetPool` caches `TestDataset` instances to avoid regenerating expensive test data:

```cpp
// Usage example
fixtures::TestDatasetPool pool;

// First call creates and caches the dataset
auto dataset1 = pool.GetDatasetAndCreate(128, 1000, "l2");

// Second call with same parameters returns cached instance
auto dataset2 = pool.GetDatasetAndCreate(128, 1000, "l2");
// dataset1 == dataset2 (same shared_ptr)

// Different parameters create new dataset
auto dataset3 = pool.GetDatasetAndCreate(256, 1000, "ip");
```

**Methods:**
- `GetDatasetAndCreate()` - Get or create standard dataset
- `GetDuplicateDataset()` - Get dataset with duplicate vectors
- `GetNanDataset()` - Get dataset with NaN values
- `GetSparseDatasetAndCreate()` - Get sparse vector dataset

Sources: [tests/fixtures/test_dataset_pool.cpp:1-82](), [tests/fixtures/test_dataset_pool.h:23-67]()

### Running Tests

**Basic Test Execution:**
```bash
# Run all tests
make test

# Run with AddressSanitizer
make test_asan

# Run with ThreadSanitizer
make test_tsan

# Run specific test case
export CASE="[test_name]"
make test

# Run tests in parallel (CI mode)
make test_parallel
```

**Test Filtering:**
The test executables use Catch2, supporting tag-based filtering:
- `[daily]` - Expensive tests run only in daily CI
- `[concurrent]` - Concurrency tests for ThreadSanitizer
- `[pr]` - Tests excluded from pull request checks

Sources: [Makefile:49-118](), [tests/fixtures/fixtures.cpp:1-632]()

### Test Data Generation Patterns

**Common Dimensions:**
The test suite uses carefully selected dimensions to exercise different SIMD code paths:

```cpp
// From fixtures.cpp:59-71
get_common_used_dims() returns:
{
    7, 8, 9,        // generic (dim < 32)
    32, 33, 48,     // SSE(32) + generic(dim < 16)
    64, 65, 70,     // AVX(64) + generic(dim < 16)
    96, 97, 109,    // AVX(64) + SSE(32) + generic(dim < 16)
    128, 129,       // AVX512(128) + generic(dim < 16)
    160, 161,       // AVX512(128) + SSE(32) + generic(dim < 16)
    192, 193,       // AVX512(128) + AVX(64) + generic(dim < 16)
    224, 225,       // AVX512(128) + AVX(64) + SSE(32) + generic(dim < 16)
    256, 512,       // common used dims
    784, 960,       // common used dims (960 is minimum for RaBitQ)
    1024, 1536      // common used dims
}
```

Sources: [tests/fixtures/fixtures.cpp:57-72]()

## Continuous Integration Pipeline

The CI/CD pipeline ensures code quality through comprehensive automated testing across multiple platforms and configurations.

### CI/CD Architecture

```mermaid
graph TB
    subgraph "Triggers"
        PR["Pull Request"]
        Push["Push to main"]
        Daily["Daily Schedule"]
        Manual["Workflow Dispatch"]
    end
    
    subgraph "GitHub Actions"
        ASan["ASan Build & Test<br/>x86 + aarch64"]
        TSan["TSan Build & Test<br/>Concurrency"]
        SIMD["SIMD Variants<br/>AVX/SSE/Generic"]
        Coverage["Code Coverage<br/>Codecov Upload"]
        Lint["Static Analysis<br/>clang-tidy"]
        DailyTests["Daily Tests<br/>Extended Suite"]
    end
    
    subgraph "CircleCI"
        PRCheck["PR Check<br/>Fast Validation"]
        MainCheck["Main Check<br/>Full Validation"]
    end
    
    subgraph "Quality Gates"
        MemSafety["Memory Safety<br/>No Leaks/Races"]
        CodeQuality["Code Quality<br/>No Lint Issues"]
        TestPass["Test Pass<br/>All Tests Green"]
        CovTarget["Coverage Target<br/>Track Coverage"]
    end
    
    PR --> ASan
    PR --> TSan
    PR --> SIMD
    PR --> Coverage
    PR --> Lint
    PR --> PRCheck
    
    Push --> ASan
    Push --> TSan
    Push --> Coverage
    Push --> Lint
    Push --> MainCheck
    
    Daily --> DailyTests
    Manual --> DailyTests
    
    ASan --> MemSafety
    TSan --> MemSafety
    Lint --> CodeQuality
    Coverage --> CovTarget
    ASan --> TestPass
    TSan --> TestPass
```

Sources: [.github/workflows/asan_build_and_test.yml:1-182](), [.circleci/config.yml:1-86]()

### GitHub Actions Workflows

The project uses multiple GitHub Actions workflows for comprehensive testing:

#### ASan Build & Test Parallel

**File:** [.github/workflows/asan_build_and_test.yml:1-182]()

Runs AddressSanitizer checks on both x86 and aarch64 architectures with parallel test execution.

**Job Structure:**
1. `build_asan_x86` - Build with ASan on x86 container
2. `build_asan_aarch64` - Build with ASan on ARM64 runner
3. `test_asan_x86` - Run tests in parallel (unittests, functests)
4. `test_asan_aarch64` - Run tests in parallel on ARM64
5. `clean_up` - Remove artifacts after completion

**Key Features:**
- Parallel test execution via matrix strategy
- Artifact upload/download for test binaries
- ccache for faster rebuilds
- Leak suppression for OpenMP (`omp.supp`)

#### TSan Build & Test

**File:** [.github/workflows/tsan_build_and_test.yml:1-68]()

Detects race conditions and thread safety issues.

**Configuration:**
- Runs only `[concurrent]` tagged tests
- Suppressions for known OpenMP and fmt false positives
- Single-threaded build, parallel test execution

#### SIMD Variants Testing

**File:** [.github/workflows/asan_with_simd_option.yml:1-123]()

Tests different SIMD instruction set builds to ensure fallback code paths work correctly.

**Matrix Strategy:**
```yaml
simd_option:
  - "avx;-DDISABLE_AVX2_FORCE=1"
  - "sse;-DDISABLE_AVX_FORCE=1"
  - "generic;-DDISABLE_SSE_FORCE=1"
```

Each variant builds and tests with progressively fewer SIMD instructions, validating the dispatch hierarchy.

#### Code Coverage

**File:** [.github/workflows/coverage.yml:1-53]()

Generates code coverage reports and uploads to Codecov.

**Process:**
1. Build with coverage flags (`--coverage`)
2. Run all tests
3. Collect coverage with `lcov`
4. Upload to Codecov with cpp flag

#### Lint Checks

**File:** [.github/workflows/lint.yml:1-33]()

Runs static analysis with clang-tidy.

**Configuration:**
- Uses clang-tidy-15
- Filters source files with regex: `^.*vsag/src.*(?<!_test)\.cpp$`
- Runs on release build for accurate analysis

Sources: [.github/workflows/asan_build_and_test.yml:1-182](), [.github/workflows/tsan_build_and_test.yml:1-68](), [.github/workflows/asan_with_simd_option.yml:1-123](), [.github/workflows/coverage.yml:1-53](), [.github/workflows/lint.yml:1-33]()

### CircleCI Configuration

**File:** [.circleci/config.yml:1-86]()

CircleCI provides fast validation for pull requests and main branch changes.

**Workflows:**
- `pull-request-workflow` - Fast checks on PR branches
- `main-branch-workflow` - Full validation on main/release branches

**Key Features:**
- Uses ubuntu-2204:2025.09.1 machine image
- Creates swap file for memory-intensive builds
- Caches build artifacts keyed by CMakeLists.txt and cache commit
- Runs parallel tests via `test_parallel` target
- Disables Intel MKL for faster CI builds

Sources: [.circleci/config.yml:1-86]()

### Caching Strategy

The CI pipeline uses sophisticated caching to minimize build times:

**Cache Key Components:**
```
build-{architecture}-{CMakeLists.txt hash}-{cache commit hash}
```

The cache commit hash (`.circleci/fresh_ci_cache.commit`) allows manual cache invalidation when dependencies change significantly.

**GitHub Actions ccache:**
- Max size: 2-5GB depending on workflow
- Saved on non-PR events (push to main)
- Restored on all events
- Uses `hendrikmuhs/ccache-action@v1.2`

**CircleCI cache:**
- Keyed separately for fork PRs vs main branch
- Stores entire `./build` directory
- Invalidated via fresh_ci_cache.commit

Sources: [.github/workflows/asan_build_and_test.yml:25-30](), [.circleci/config.yml:29-31](), [.circleci/fresh_ci_cache.commit:1-2]()

### Test Parallelization

Test execution is parallelized to reduce CI time:

**Parallel Test Script:**
[scripts/testing/test_parallel_by_name.sh]() executes tests with sharding:
- Divides test cases across multiple processes
- Aggregates results and logs
- Fails fast on first error

**Matrix Parallelization:**
GitHub Actions uses job matrices for parallel execution:
```yaml
strategy:
  matrix:
    test_type: [unittests, functests]
    # Runs 2 jobs in parallel
```

Sources: [.github/workflows/asan_build_and_test.yml:88-90]()

### Daily Testing

**File:** [.github/workflows/daily_test.yml:1-348]()

Runs extended test suite daily at 14:00 UTC (schedule: `'0 14 * * *'`).

**Additional Coverage:**
- Tests tagged `[daily]` not run in PR checks
- Full SIMD variant matrix
- Extended timeout limits
- TSan with concurrent tests
- Aarch64 architecture validation

**Test Exclusion:**
Daily tests filter out `[pr]` tagged tests to focus on expensive long-running scenarios.

Sources: [.github/workflows/daily_test.yml:1-348]()

### Debugging CI Failures

**Accessing Logs:**
1. GitHub Actions: Click on failed job → Expand failed step
2. CircleCI: Click on failed build → View log output
3. Downloaded artifacts contain detailed test logs

**Common Issues:**

| Issue | Symptom | Solution |
|-------|---------|----------|
| Memory leak | ASan detects leak | Check allocation/deallocation pairs |
| Race condition | TSan reports race | Review concurrent access patterns |
| Test timeout | Job times out | Optimize test or increase timeout |
| Cache corruption | Unexpected build failures | Update fresh_ci_cache.commit |
| Dependency failure | CMake configure fails | Update extern/ submodule |

**Reproducing Locally:**
```bash
# ASan build
make asan
./build/tests/unittests

# TSan with concurrent tests
make tsan
./build/tests/functests "[concurrent]"

# Coverage build
make cov
./scripts/coverage/collect_cpp_coverage.sh
```

Sources: [Makefile:58-77](), [.github/workflows/asan_build_and_test.yml:106-112]()

### Adding New Tests

When contributing new tests:

1. **Choose Test Type:**
   - Unit tests: Test individual components in isolation
   - Functional tests: Test end-to-end scenarios

2. **Use Fixtures:**
   ```cpp
   #include "fixtures.h"
   
   TEST_CASE("My Test") {
       auto vectors = fixtures::generate_vectors(100, 128);
       auto dataset = fixtures::TestDataset::CreateTestDataset(128, 1000);
       // Test implementation
   }
   ```

3. **Tag Appropriately:**
   ```cpp
   TEST_CASE("Expensive Test", "[daily]") {
       // Only runs in daily CI
   }
   
   TEST_CASE("Concurrent Test", "[concurrent]") {
       // Runs with TSan
   }
   ```

4. **Verify Locally:**
   ```bash
   # Run new test
   export CASE="[My Test]"
   make test
   
   # Check with sanitizers
   make test_asan
   ```

Sources: [tests/fixtures/fixtures.h:1-355]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)

</details>



## Purpose and Scope

This document describes the vsag build system architecture, which provides a two-layer interface combining a developer-friendly Makefile with a comprehensive CMake configuration. The build system supports multiple build types (debug, release, sanitizer), distribution variants (pre-C++11 ABI, C++11 ABI, libcxx), and extensive compilation options including SIMD optimizations and memory safety tools.

For information about the CI/CD pipeline that uses this build system, see [CI/CD Pipeline](#5.3). For testing infrastructure, see [Testing Framework](#5.2).

---

## Build System Architecture

The vsag build system consists of two layers: a high-level Makefile that provides convenient targets for developers, and a lower-level CMake configuration that handles the actual build orchestration, dependency management, and cross-platform support.

```mermaid
graph TB
    subgraph "Developer Interface"
        Make["Makefile<br/>User-facing targets"]
    end
    
    subgraph "Configuration Layer"
        CMake["CMakeLists.txt<br/>Build configuration"]
        EnvVars["Environment Variables<br/>CMAKE_GENERATOR<br/>COMPILE_JOBS<br/>VSAG_ENABLE_*"]
    end
    
    subgraph "External Dependencies"
        JSON["extern/json/<br/>nlohmann::json"]
        Boost["extern/boost/<br/>boost libraries"]
        BLAS["extern/openblas/<br/>extern/mkl/<br/>Linear algebra"]
        Spdlog["extern/spdlog/<br/>Logging"]
        Catch2["extern/catch2/<br/>Testing framework"]
        Diskann["extern/diskann/<br/>Graph algorithms"]
        Others["extern/fmt/<br/>extern/tsl/<br/>extern/roaringbitmap/<br/>..."]
    end
    
    subgraph "Build Outputs"
        VSAGLib["libvsag.so<br/>Shared library"]
        VSAGStatic["libvsag.a<br/>Static library"]
        Tests["tests/unittests<br/>tests/functests<br/>mockimpl/tests_mockimpl"]
        Tools["tools/*<br/>Optional utilities"]
        Examples["examples/cpp/*<br/>Sample code"]
        PyBinds["_pyvsag.*.so<br/>Python bindings"]
    end
    
    Make --> EnvVars
    Make --> CMake
    EnvVars --> CMake
    
    CMake --> JSON
    CMake --> Boost
    CMake --> BLAS
    CMake --> Spdlog
    CMake --> Catch2
    CMake --> Diskann
    CMake --> Others
    
    CMake --> VSAGLib
    CMake --> VSAGStatic
    CMake --> Tests
    CMake --> Tools
    CMake --> Examples
    CMake --> PyBinds
```

**Sources:** [Makefile:1-171](), [CMakeLists.txt:1-383]()

---

## Makefile Interface

The [Makefile]() provides a developer-friendly interface with organized targets grouped by purpose. All targets ultimately invoke CMake with appropriate configuration flags.

### Configuration Variables

The Makefile accepts several environment variables that control the build:

| Variable | Default | Purpose |
|----------|---------|---------|
| `CMAKE_GENERATOR` | "Unix Makefiles" | CMake generator (can be "Ninja") |
| `CMAKE_INSTALL_PREFIX` | "/usr/local/" | Installation directory |
| `COMPILE_JOBS` | 6 | Parallel compilation jobs |
| `DEBUG_BUILD_DIR` | "./build/" | Debug build output directory |
| `RELEASE_BUILD_DIR` | "./build-release/" | Release build output directory |
| `VSAG_ENABLE_TESTS` | ON | Build test executables |
| `VSAG_ENABLE_PYBINDS` | ON | Build Python bindings |
| `VSAG_ENABLE_TOOLS` | ON | Build utility tools |
| `VSAG_ENABLE_EXAMPLES` | ON | Build example programs |
| `VSAG_ENABLE_INTEL_MKL` | ON | Use Intel MKL for BLAS |
| `VSAG_ENABLE_LIBAIO` | ON | Enable async I/O support |

**Sources:** [Makefile:2-13]()

### Development Targets

```mermaid
graph LR
    subgraph "Primary Development Targets"
        debug["make debug<br/>Debug build with symbols"]
        test["make test<br/>Build and run tests"]
        asan["make asan<br/>AddressSanitizer build"]
        tsan["make tsan<br/>ThreadSanitizer build"]
        test_asan["make test_asan<br/>Run tests with ASan"]
        test_tsan["make test_tsan<br/>Run tests with TSan"]
        clean["make clean<br/>Remove build artifacts"]
    end
    
    debug --> BuildDir["build/<br/>CMAKE_BUILD_TYPE=Debug<br/>ENABLE_CCACHE=ON"]
    test --> BuildDir
    test --> RunTests["Execute:<br/>unittests<br/>functests<br/>tests_mockimpl"]
    
    asan --> ASanBuild["build/<br/>CMAKE_BUILD_TYPE=Sanitize<br/>ENABLE_ASAN=ON"]
    test_asan --> ASanBuild
    test_asan --> RunTests
    
    tsan --> TSanBuild["build/<br/>CMAKE_BUILD_TYPE=Sanitize<br/>ENABLE_TSAN=ON"]
    test_tsan --> TSanBuild
    test_tsan --> RunTests
```

The `debug` target builds with debugging symbols and ccache enabled [Makefile:44-47]():

```
make debug
```

The `test` target builds and executes all test suites with optional filtering [Makefile:49-56]():

```
make test CASE="[tag]"      # Run specific test cases
make test SHARD="1/4"       # Run sharded tests (for parallelization)
```

The `asan` and `tsan` targets enable memory and thread sanitizers respectively [Makefile:58-77]().

**Sources:** [Makefile:43-81]()

### Integration Targets

```mermaid
graph TB
    subgraph "Integration Targets"
        fmt["make fmt<br/>Format C++ code"]
        cov["make cov<br/>Code coverage build"]
        lint["make lint<br/>Static analysis"]
        fix_lint["make fix-lint<br/>Auto-fix issues"]
        test_parallel["make test_parallel<br/>Parallel test execution"]
    end
    
    fmt --> FormatScript["scripts/format/<br/>format-cpp.sh"]
    
    cov --> CovBuild["build/<br/>ENABLE_COVERAGE=ON<br/>ENABLE_CCACHE=ON"]
    
    lint --> ClangTidy["scripts/linters/<br/>run-clang-tidy.py<br/>-p build-release/<br/>src filter"]
    
    fix_lint --> ClangTidy
    fix_lint --> ApplyFixes["clang-apply-replacements<br/>In-place fixes"]
    
    test_parallel --> ParallelScript["scripts/testing/<br/>test_parallel_bg.sh"]
```

The `fmt` target runs clang-format on C++ source files [Makefile:85-87]().

The `cov` target enables code coverage instrumentation [Makefile:89-92]():

```
make cov
# Run tests, then generate coverage report with lcov
```

The `lint` target performs static analysis using clang-tidy [Makefile:94-96]():

```
make lint COMPILE_JOBS=8
```

**Sources:** [Makefile:84-117]()

### Distribution Targets

The Makefile provides targets for building distribution-ready artifacts with different C++ ABI variants:

```mermaid
graph TB
    subgraph "Distribution Targets"
        release["make release<br/>Standard release build"]
        pre_cxx11["make dist-pre-cxx11-abi<br/>Pre-C++11 ABI variant"]
        cxx11["make dist-cxx11-abi<br/>C++11 ABI variant"]
        libcxx["make dist-libcxx<br/>libc++ variant"]
        pyvsag["make pyvsag<br/>Python wheel"]
        pyvsag_all["make pyvsag-all<br/>All Python versions"]
    end
    
    release --> ReleaseBuild["build-release/<br/>CMAKE_BUILD_TYPE=Release"]
    
    pre_cxx11 --> PreCxx11Build["build-release/<br/>ENABLE_CXX11_ABI=off<br/>ENABLE_INTEL_MKL=off"]
    pre_cxx11 --> RunDistTests["run-dist-tests<br/>Validation"]
    
    cxx11 --> Cxx11Build["build-release/<br/>ENABLE_CXX11_ABI=on<br/>ENABLE_INTEL_MKL=off"]
    cxx11 --> RunDistTests
    
    libcxx --> LibcxxBuild["build-release/<br/>ENABLE_LIBCXX=on"]
    
    pyvsag --> WheelScript["scripts/python/<br/>local_build_wheel.sh<br/>PY_VERSION=3.10"]
    
    pyvsag_all --> WheelScript
```

Distribution builds disable Intel MKL to avoid licensing restrictions [Makefile:133-150](). The pre-C++11 ABI variant (`_GLIBCXX_USE_CXX11_ABI=0`) is for compatibility with older Linux distributions.

Python wheel builds support specific versions [Makefile:156-162]():

```
make pyvsag PY_VERSION=3.10    # Build for Python 3.10
make pyvsag-all                # Build for all supported versions
```

**Sources:** [Makefile:120-171]()

---

## CMake Configuration

The [CMakeLists.txt]() file defines the core build configuration with extensive options and external dependency management.

### Build Options

The CMake configuration provides numerous options to control features and optimizations:

| Option | Default | Purpose |
|--------|---------|---------|
| `ENABLE_JEMALLOC` | OFF | Link jemalloc allocator |
| `ENABLE_ASAN` | OFF | AddressSanitizer instrumentation |
| `ENABLE_COVERAGE` | OFF | Code coverage instrumentation |
| `ENABLE_FUZZ_TEST` | OFF | Fuzzing test builds |
| `ENABLE_WERROR` | ON | Treat warnings as errors |
| `ENABLE_TSAN` | OFF | ThreadSanitizer instrumentation |
| `ENABLE_FRAME_POINTER` | ON | Build with frame pointers |
| `ENABLE_THIN_LTO` | OFF | Thin link-time optimization |
| `ENABLE_CCACHE` | OFF | Use ccache for compilation |
| `ENABLE_INTEL_MKL` | ON | Use Intel MKL (x86 only) |
| `ENABLE_CXX11_ABI` | ON | Use C++11 ABI for libstdc++ |
| `ENABLE_LIBCXX` | OFF | Use libc++ instead of libstdc++ |
| `ENABLE_TOOLS` | OFF | Build utility tools |
| `ENABLE_EXAMPLES` | ON | Build example programs |
| `ENABLE_TESTS` | ON | Build test executables |
| `ENABLE_LIBAIO` | ON | Linux async I/O support |
| `DISABLE_SSE_FORCE` | OFF | Force disable SSE |
| `DISABLE_AVX_FORCE` | OFF | Force disable AVX |
| `DISABLE_AVX2_FORCE` | OFF | Force disable AVX2 |
| `DISABLE_AVX512_FORCE` | OFF | Force disable AVX512 |
| `DISABLE_NEON_FORCE` | OFF | Force disable NEON (ARM) |
| `DISABLE_SVE_FORCE` | OFF | Force disable SVE (ARM) |

**Sources:** [CMakeLists.txt:51-76]()

### C++ ABI Configuration

The build system supports three C++ standard library configurations:

```mermaid
graph TB
    subgraph "C++ Standard Library Options"
        ABI_Choice{"ABI Selection"}
    end
    
    ABI_Choice -->|ENABLE_CXX11_ABI=ON<br/>ENABLE_LIBCXX=OFF| LibStdCxx11["libstdc++<br/>C++11 ABI<br/>_GLIBCXX_USE_CXX11_ABI=1<br/>Default for modern systems"]
    
    ABI_Choice -->|ENABLE_CXX11_ABI=OFF<br/>ENABLE_LIBCXX=OFF| LibStdPreCxx11["libstdc++<br/>Pre-C++11 ABI<br/>_GLIBCXX_USE_CXX11_ABI=0<br/>Compatibility with old systems<br/>-fvisibility-inlines-hidden"]
    
    ABI_Choice -->|ENABLE_LIBCXX=ON| Libcxx["libc++<br/>Clang only<br/>C++11 ABI<br/>-stdlib=libc++<br/>-fuse-ld=lld<br/>Requires libc++.a and libc++abi.a"]
    
    LibStdPreCxx11 --> SymbolNote["Note: -fvisibility-inlines-hidden<br/>to avoid _Rep::_S_create conflict"]
```

The pre-C++11 ABI mode (`_GLIBCXX_USE_CXX11_ABI=0`) is configured at [CMakeLists.txt:77-86]() and requires special visibility settings to avoid symbol conflicts.

The libc++ mode is only supported with Clang and requires the static libc++ and libc++abi libraries [CMakeLists.txt:110-134]().

**Sources:** [CMakeLists.txt:77-134]()

### External Dependencies

The build system uses CMake's `ExternalProject` to manage third-party dependencies:

```mermaid
graph TB
    subgraph "Core Dependencies"
        JSON["nlohmann/json<br/>JSON parsing<br/>extern/json/json.cmake"]
        Spdlog["spdlog<br/>Logging framework<br/>extern/spdlog/spdlog.cmake"]
        Fmt["fmt<br/>String formatting<br/>extern/fmt/fmt.cmake"]
    end
    
    subgraph "Math Libraries"
        OpenBLAS["OpenBLAS<br/>BLAS implementation<br/>extern/openblas/openblas.cmake"]
        MKL["Intel MKL<br/>Optimized BLAS (x86)<br/>extern/mkl/mkl.cmake<br/>Controlled by ENABLE_INTEL_MKL"]
    end
    
    subgraph "Algorithm Libraries"
        Diskann["DiskANN<br/>Graph algorithms<br/>extern/diskann/diskann.cmake"]
        Boost["Boost<br/>Dynamic bitset, etc<br/>extern/boost/boost.cmake"]
        Roaring["Roaring Bitmap<br/>Compressed bitmaps<br/>extern/roaringbitmap/roaringbitmap.cmake"]
        TSL["Tessil containers<br/>robin_map, sparse_map<br/>extern/tsl/tsl.cmake"]
    end
    
    subgraph "Testing & Tools"
        Catch2["Catch2<br/>Test framework<br/>extern/catch2/catch2.cmake"]
        HDF5["HDF5<br/>Data format (tools only)<br/>extern/hdf5/hdf5.cmake"]
        Argparse["argparse<br/>CLI parsing (tools only)<br/>extern/argparse/argparse.cmake"]
    end
    
    subgraph "Utilities"
        ThreadPool["thread-pool<br/>Thread pool<br/>extern/thread_pool/thread_pool.cmake"]
        CPUInfo["cpuinfo<br/>CPU feature detection<br/>extern/cpuinfo/cpuinfo.cmake"]
        Antlr4["ANTLR4<br/>Parser generator<br/>extern/antlr4/antlr4.cmake"]
    end
```

All external dependencies are declared via `include()` statements in [CMakeLists.txt:226-251](). Tool dependencies (HDF5, argparse, etc.) are only included when both `ENABLE_TOOLS` and `ENABLE_CXX11_ABI` are enabled, as they cannot be built with the pre-C++11 ABI.

**Sources:** [CMakeLists.txt:224-251]()

### Compiler Configuration

The build system applies different compiler flags based on the build type:

```mermaid
graph TB
    subgraph "Build Type Selection"
        BuildType{"CMAKE_BUILD_TYPE"}
    end
    
    BuildType -->|Debug| DebugFlags["-g -O0<br/>Full symbols<br/>No optimization"]
    
    BuildType -->|Release| ReleaseFlags["-g -Ofast<br/>Debug symbols<br/>Maximum optimization"]
    
    BuildType -->|Sanitize| SanitizeFlags["-g -O2<br/>Debug symbols<br/>Moderate optimization<br/>for sanitizers"]
    
    subgraph "Common Flags"
        CommonFlags["-fPIC<br/>-Werror=suggest-override<br/>-static-libstdc++<br/>-fvisibility=hidden (shared lib)"]
    end
    
    subgraph "Optional Flags"
        ASan["ENABLE_ASAN<br/>-fsanitize=address,undefined<br/>-fno-omit-frame-pointer<br/>-fno-optimize-sibling-calls"]
        
        TSan["ENABLE_TSAN<br/>-fsanitize=thread<br/>-g<br/>TSAN_OPTIONS=report_atomic_races=0"]
        
        Coverage["ENABLE_COVERAGE<br/>--coverage<br/>-fprofile-update=atomic<br/>-O0 -g"]
        
        FramePtr["ENABLE_FRAME_POINTER<br/>-fno-omit-frame-pointer"]
    end
    
    DebugFlags --> CommonFlags
    ReleaseFlags --> CommonFlags
    SanitizeFlags --> CommonFlags
```

The base compiler flags are set at [CMakeLists.txt:262-270](). AddressSanitizer configuration includes undefined behavior sanitizer on modern compilers [CMakeLists.txt:289-301]().

ThreadSanitizer is mutually exclusive with AddressSanitizer [CMakeLists.txt:303-313]().

Code coverage instrumentation uses atomic updates for thread safety [CMakeLists.txt:277-286]().

**Sources:** [CMakeLists.txt:262-313]()

---

## Build Types

The vsag build system supports three distinct build types, each optimized for different use cases:

### Debug Build

Debug builds prioritize debuggability over performance:

- Optimization level: `-O0` (no optimization)
- Debug symbols: `-g` (full debugging information)
- Frame pointers: preserved for better stack traces
- Default build directory: `./build/`

Used for development and debugging [CMakeLists.txt:264-265]().

### Release Build

Release builds maximize runtime performance:

- Optimization level: `-Ofast` (aggressive optimization)
- Debug symbols: `-g` (included for profiling)
- Link-time optimization: optional via `ENABLE_THIN_LTO`
- Default build directory: `./build-release/`

Used for production deployments and benchmarking [CMakeLists.txt:266-267]().

### Sanitize Build

Sanitize builds enable runtime error detection with moderate optimization:

- Optimization level: `-O2` (balanced)
- Debug symbols: `-g` (full debugging information)
- Sanitizers: AddressSanitizer and/or ThreadSanitizer
- Frame pointers: always preserved

Used in CI/CD for detecting memory errors, undefined behavior, and race conditions [CMakeLists.txt:268-269]().

**Sources:** [CMakeLists.txt:262-270](), [Makefile:44-77]()

---

## ccache Integration

The build system supports ccache (compiler cache) to accelerate recompilation by caching object files:

```mermaid
graph LR
    subgraph "ccache Configuration"
        Detection["find_program(ccache)"]
        Enabled{"ENABLE_CCACHE=ON"}
    end
    
    Detection --> Found{Found?}
    Found -->|Yes| Enabled
    Found -->|No| NoCcache["No caching"]
    
    Enabled -->|Yes| SetupCcache["set_property(GLOBAL<br/>RULE_LAUNCH_COMPILE ccache)<br/>set_property(GLOBAL<br/>RULE_LAUNCH_LINK ccache)"]
    
    Enabled -->|No| NoCcache
    
    SetupCcache --> AllCompiles["All compilation<br/>and linking<br/>goes through ccache"]
```

ccache is automatically detected and enabled when `ENABLE_CCACHE=ON` is set [CMakeLists.txt:156-162](). The Makefile enables ccache by default for development targets (`debug`, `test`, `asan`, `tsan`, `cov`) but disables it for parallel testing to avoid cache corruption [Makefile:46,51,59,70,91,104]().

**Sources:** [CMakeLists.txt:156-162](), [Makefile:46-104]()

---

## Platform-Specific Configuration

The build system adapts to different platforms and architectures:

### Architecture Detection

```mermaid
graph TB
    subgraph "Platform Detection"
        Arch["CMAKE_HOST_SYSTEM_PROCESSOR"]
    end
    
    Arch --> x86["x86_64<br/>x86-specific features"]
    Arch --> ARM["aarch64/arm64<br/>ARM-specific features"]
    
    x86 --> SIMD_x86["SIMD Detection:<br/>SSE, AVX, AVX2, AVX512<br/>cmake/CheckSIMDCompilerFlag.cmake"]
    x86 --> MKL_Option["Intel MKL option<br/>ENABLE_INTEL_MKL"]
    
    ARM --> SIMD_ARM["SIMD Detection:<br/>NEON, SVE<br/>cmake/CheckSIMDCompilerFlag.cmake"]
    ARM --> NoMKL["No Intel MKL<br/>(not available)"]
    
    SIMD_x86 --> ForceDisable["Force Disable Options:<br/>DISABLE_SSE_FORCE<br/>DISABLE_AVX_FORCE<br/>DISABLE_AVX2_FORCE<br/>DISABLE_AVX512_FORCE"]
    
    SIMD_ARM --> ForceDisableARM["Force Disable Options:<br/>DISABLE_NEON_FORCE<br/>DISABLE_SVE_FORCE"]
```

The system prints the detected architecture at [CMakeLists.txt:31]() and loads SIMD detection logic from [cmake/CheckSIMDCompilerFlag.cmake]() at [CMakeLists.txt:224]().

### Compiler-Specific Configuration

```mermaid
graph TB
    subgraph "Compiler Detection"
        Compiler{"CMAKE_CXX_COMPILER_ID"}
    end
    
    Compiler -->|Clang| ClangConfig["Clang Configuration<br/>-gdwarf-4<br/>-Wno-deprecated-builtins (>=15)<br/>-stdlib=libstdc++ (default)<br/>-stdlib=libc++ (optional)"]
    
    Compiler -->|GNU/GCC| GCCConfig["GCC Configuration<br/>libstdc++ only<br/>Cannot use libc++"]
    
    ClangConfig --> ClangVersion{Version}
    ClangVersion -->|">=17"| Cxx20["C++20 standard"]
    ClangVersion -->|"<17"| Cxx17["C++17 standard"]
    
    GCCConfig --> Cxx17
```

Clang-specific flags are set at [CMakeLists.txt:96-108](). Clang 17+ uses C++20 standard [CMakeLists.txt:256-260]().

**Sources:** [CMakeLists.txt:31](), [CMakeLists.txt:96-108](), [CMakeLists.txt:224](), [CMakeLists.txt:256-260]()

---

## Library Linking Strategy

The build system carefully manages library linking and symbol visibility:

```mermaid
graph TB
    subgraph "Linker Configuration"
        SharedFlags["Shared Library Flags<br/>-static-libstdc++<br/>-fvisibility=hidden"]
        ExeFlags["Executable Flags<br/>-static-libstdc++"]
    end
    
    subgraph "Standard Library Linking"
        LibStdCxx["libstdc++<br/>Static linking<br/>-static-libstdc++"]
        LibCxx["libc++<br/>Static linking<br/>libc++.a + libc++abi.a<br/>-fuse-ld=lld<br/>-Wl,-rpath"]
    end
    
    subgraph "Symbol Visibility"
        Visibility["Default: hidden<br/>-fvisibility=hidden<br/>Public API exported<br/>via visibility attributes"]
        
        PreCxx11["Pre-C++11 ABI:<br/>-fvisibility-inlines-hidden<br/>Avoid _Rep::_S_create conflict"]
    end
    
    SharedFlags --> LibStdCxx
    SharedFlags --> LibCxx
    SharedFlags --> Visibility
    
    ExeFlags --> LibStdCxx
    
    PreCxx11 --> Visibility
```

The shared library uses `-fvisibility=hidden` to hide internal symbols [CMakeLists.txt:94](). Static libstdc++ linking ensures the library works on systems with different C++ runtimes [CMakeLists.txt:92-93](). The pre-C++11 ABI build adds `-fvisibility-inlines-hidden` to avoid symbol conflicts [CMakeLists.txt:85]().

**Sources:** [CMakeLists.txt:85](), [CMakeLists.txt:92-94](), [CMakeLists.txt:122-126]()

---

## Python Bindings Build

When `ENABLE_PYBINDS=ON`, the build system creates Python extension modules:

```mermaid
graph TB
    subgraph "Python Build Process"
        FindPython["find_package(Python3<br/>Interpreter Development.Module)"]
        PyBind11["ExternalProject<br/>extern/pybind11/pybind11.cmake"]
    end
    
    FindPython --> PyVersion["Detect:<br/>Python3_EXECUTABLE<br/>Python3_VERSION<br/>Python3_INCLUDE_DIRS<br/>Python3_SOABI"]
    
    PyBind11 --> BuildModule["pybind11_add_module(_pyvsag<br/>python_bindings/binding.cpp)"]
    
    PyVersion --> BuildModule
    
    BuildModule --> LinkVsag["target_link_libraries(<br/>_pyvsag vsag)"]
    
    BuildModule --> StaticLink["target_link_options(<br/>-static-libstdc++<br/>-static-libgcc)"]
    
    BuildModule --> OutputName["_pyvsag*.so<br/>Platform-specific suffix"]
```

The Python3 package is located at [CMakeLists.txt:342-360](). The module is built with static C++ runtime linking to avoid dependency issues [CMakeLists.txt:356]().

For building wheels, the Makefile provides dedicated targets [Makefile:152-162]():

```
make pyvsag PY_VERSION=3.10    # Specific version
make pyvsag-all                # All versions
```

These invoke [scripts/python/local_build_wheel.sh]().

**Sources:** [CMakeLists.txt:337-360](), [Makefile:152-162]()

---

## Installation

The build system provides installation rules for headers, libraries, and binaries:

```mermaid
graph TB
    subgraph "Installation Targets"
        Headers["include/<br/>Public headers<br/>CMAKE_INSTALL_INCLUDEDIR"]
        SharedLib["libvsag.so<br/>Shared library<br/>CMAKE_INSTALL_LIBDIR"]
        StaticLib["libvsag.a<br/>Static library<br/>CMAKE_INSTALL_LIBDIR"]
        Binaries["test_performance (optional)<br/>tools (optional)<br/>CMAKE_INSTALL_BINDIR"]
    end
    
    subgraph "Installation Process"
        Build["cmake --build build-release"]
        Install["cmake --install build-release/<br/>or<br/>make install"]
    end
    
    Build --> Install
    Install --> Headers
    Install --> SharedLib
    Install --> StaticLib
    Install --> Binaries
```

Installation rules are defined at [CMakeLists.txt:362-372](). The installation prefix defaults to `/usr/local/` but can be overridden via `CMAKE_INSTALL_PREFIX` [Makefile:4]().

To install:

```bash
make release
make install
```

**Sources:** [CMakeLists.txt:362-372](), [Makefile:4,168-170]()

---

## Version Management

The build system generates version information from git:

```mermaid
graph LR
    subgraph "Version Generation"
        GitInfo["Git repository<br/>tags, commit hash"]
        Template["src/version.h.in<br/>Template file"]
        Script["cmake/GenerateVersionHeader.cmake<br/>Generation script"]
    end
    
    GitInfo --> Script
    Template --> Script
    
    Script --> VersionHeader["src/version.h<br/>Generated header<br/>with version info"]
    
    VersionHeader --> LibBuild["libvsag build<br/>Includes version"]
```

A custom CMake target `version` generates [src/version.h]() from [src/version.h.in]() using git information [CMakeLists.txt:375-382](). This target is a dependency of the main `vsag` library target [CMakeLists.txt:382]().

**Sources:** [CMakeLists.txt:375-382]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/fixtures/fixtures.cpp](tests/fixtures/fixtures.cpp)
- [tests/fixtures/fixtures.h](tests/fixtures/fixtures.h)
- [tests/fixtures/test_dataset.cpp](tests/fixtures/test_dataset.cpp)
- [tests/fixtures/test_dataset.h](tests/fixtures/test_dataset.h)
- [tests/fixtures/test_dataset_pool.cpp](tests/fixtures/test_dataset_pool.cpp)
- [tests/fixtures/test_dataset_pool.h](tests/fixtures/test_dataset_pool.h)

</details>



This page documents the testing infrastructure in VSAG. The framework provides test fixture generation, dataset management through `TestDataset` and `TestDatasetPool`, ground truth calculation utilities, and execution patterns for unit and functional tests. The system uses Catch2 as the test framework and provides specialized utilities for validating vector indexing algorithms.

Related topics: [Build System](#5.1) covers compilation targets; [CI/CD Pipeline](#5.3) covers automated testing workflows.

## Framework Overview

The testing infrastructure consists of four primary components:

1. **Test Fixtures**: Located in [tests/fixtures/](), providing data generation and validation utilities
2. **Test Dataset Management**: `TestDataset` and `TestDatasetPool` classes for managing test data lifecycle
3. **Ground Truth Calculation**: Brute-force implementations for validating approximate algorithms
4. **Test Templates**: Specialized templates in [src/quantization/quantizer_test.h]() for quantizer validation

**Testing Framework Component Architecture**
```mermaid
graph TB
    subgraph "Fixture Generation"
        FixturesCpp["fixtures.cpp<br/>generate_vectors()<br/>GenerateSparseVectors()<br/>generate_attributes()"]
        FixturesH["fixtures.h<br/>Template functions<br/>Utility classes"]
    end

    subgraph "Dataset Management"
        TestDataset["TestDataset<br/>test_dataset.cpp<br/>CreateTestDataset()<br/>CreateNanDataset()"]
        TestDatasetPool["TestDatasetPool<br/>test_dataset_pool.cpp<br/>GetDatasetAndCreate()<br/>GetSparseDatasetAndCreate()"]
    end

    subgraph "Ground Truth"
        BruteForce["brute_force()<br/>CalDistanceFloatMetrix()<br/>CalTopKGroundTruth()"]
        Recall["test_knn_recall()<br/>Search validation"]
    end

    subgraph "Test Execution"
        UnitTests["unittests<br/>src/**/*_test.cpp"]
        FuncTests["functests<br/>tests/**/*.cpp"]
        MockTests["tests_mockimpl<br/>mockimpl/tests/*.cpp"]
    end

    FixturesCpp --> TestDataset
    FixturesH --> TestDataset
    TestDataset --> TestDatasetPool
    TestDataset --> BruteForce
    BruteForce --> Recall
    
    FixturesCpp --> UnitTests
    TestDatasetPool --> FuncTests
    Recall --> FuncTests
```

Sources: [tests/fixtures/fixtures.h:1-354](), [tests/fixtures/fixtures.cpp:1-633](), [tests/fixtures/test_dataset.h:1-71](), [tests/fixtures/test_dataset.cpp:1-435](), [tests/fixtures/test_dataset_pool.h:1-67](), [tests/fixtures/test_dataset_pool.cpp:1-82]()

## Test Categories

Tests are organized into three categories based on scope and execution:

### Unit Tests

Unit tests validate individual components in isolation. Source files with suffix `_test.cpp` are co-located with implementation files in [src/]().

| Component | Location | Test Functions |
|-----------|----------|----------------|
| **Quantizers** | [src/quantization/]() | `TestQuantizerEncodeDecode()`, `TestComputeCodes()`, `TestComputer()` |
| **Distance Functions** | [src/simd/]() | Tested via quantizer templates with different metrics |
| **Data Structures** | [src/impl/]() | Component-specific tests for bitsets, graphs |
| **Graph Algorithms** | [src/algorithm/]() | Graph construction and traversal tests |

Example unit test pattern from [src/quantization/product_quantization/product_quantizer_test.cpp:30-58]():
```cpp
TEST_CASE("ProductQuantizer validation", "[ut][ProductQuantizer]") {
    auto allocator = SafeAllocator::FactoryDefaultAllocator();
    ProductQuantizer<MetricType::METRIC_TYPE_L2SQR> quantizer(dim, pq_dim, allocator.get());
    
    TestQuantizerEncodeDecode(quantizer, dim, count, error);
    TestComputeCodes<ProductQuantizer<...>, MetricType::METRIC_TYPE_L2SQR>(quantizer, dim, count, error);
}
```

### Functional Tests

Functional tests validate end-to-end index behavior. Tests are located in [tests/]() directory and use `TestDataset` and `TestDatasetPool` for data management.

Test areas:
- **Index Build**: Creating and populating indexes with `Build()`, `Add()`
- **Search Operations**: `KnnSearch()`, `RangeSearch()` with recall validation
- **Serialization**: Round-trip `Serialize()`/`Deserialize()` validation
- **Filtering**: Bitset and functional filters during search

### Mock Implementation Tests

Mock tests validate public interfaces using simplified implementations in [mockimpl/](). Build targets:
- `vsag_mockimpl`: Shared library with mock implementations
- `vsag_mockimpl_static`: Static library variant
- `tests_mockimpl`: Test executable

Mock components from [mockimpl/CMakeLists.txt:7-17]():
- `simpleflat.cpp`: Minimal index implementation
- `factory.cpp`: Mock factory for index creation
- Bitset implementations: `fast_bitset.cpp`, `sparse_bitset.cpp`

Sources: [src/quantization/quantizer_test.h:1-353](), [tests/fixtures/test_dataset.h:24-71](), [mockimpl/CMakeLists.txt:1-42]()

## Fixture Generation

The `fixtures` namespace in [tests/fixtures/fixtures.cpp]() provides data generation functions for test setup.

### Vector Generation

**Dense Vector Generation**

`generate_vectors()` from [tests/fixtures/fixtures.cpp:206-209]() generates float vectors:
```cpp
std::vector<float> generate_vectors(uint64_t count, uint32_t dim, bool need_normalize, int seed);
```

`GenerateVectors<T>()` template functions from [tests/fixtures/fixtures.h:87-118]():
- For integral types: uniform random distribution between `min` and `max`
- For floating point: uniform distribution [0.1, 0.9] with optional normalization

**Sparse Vector Generation**

`GenerateSparseVectors()` from [tests/fixtures/fixtures.cpp:80-110]() creates sparse vectors:
- Random dimension count between `max_dim/2` and `max_dim`
- Unique random IDs between 0 and `max_id`
- Random values between `min_val` and `max_val`

**Quantization Code Generation**

| Function | Type | Purpose |
|----------|------|---------|
| `generate_int8_codes()` | int8_t | Quantized vector codes |
| `generate_uint8_codes()` | uint8_t | Unsigned quantized codes |
| `generate_int4_codes()` | uint8_t | 4-bit quantized codes |

From [tests/fixtures/fixtures.cpp:211-224]().

### Auxiliary Data Generation

**IDs and Attributes**

- `generate_ids_and_vectors()` [fixtures.cpp:226-231](): Generates sequential IDs with vectors
- `generate_attributes()` [fixtures.cpp:383-417](): Creates `AttributeSet` with random attributes
- `generate_extra_infos()` [fixtures.cpp:260-270](): Generates extra information payloads

**Dimension Selection**

`get_common_used_dims()` from [tests/fixtures/fixtures.cpp:57-72]() returns dimensions covering different SIMD code paths:
- Generic: 7, 8, 9 (dim < 32)
- SSE: 32, 33, 48
- AVX: 64, 65, 70, 96, 97, 109
- AVX512: 128, 129, 160, 161, 192, 193, 224, 225
- Common: 256, 512, 784, 960, 1024, 1536

### Utility Classes

**TempDir**

Defined in [tests/fixtures/fixtures.h:221-267](), manages temporary test directories:
```cpp
TempDir(const std::string& prefix);  // Creates /tmp/vsagtest_{prefix}_{timestamp}_{random}/
std::string GenerateRandomFile(bool create_file = true);  // Creates random filename
~TempDir();  // Removes directory and contents
```

**comparable_float_t**

Defined in [tests/fixtures/fixtures.h:269-291](), provides epsilon-based float comparison:
```cpp
struct comparable_float_t {
    float value;
    const double epsilon = 2e-6;
    bool operator==(const comparable_float_t& d) const;
};
```

Used for safe floating-point assertions in tests.

Sources: [tests/fixtures/fixtures.h:34-354](), [tests/fixtures/fixtures.cpp:33-632]()

## TestDataset and TestDatasetPool

### TestDataset Class

`TestDataset` from [tests/fixtures/test_dataset.h:24-67]() manages test datasets with pre-computed ground truth.

**Class Structure**:
```cpp
class TestDataset {
public:
    DatasetPtr base_;              // Base vectors for indexing
    DatasetPtr query_;             // Query vectors
    DatasetPtr ground_truth_;      // Top-k ground truth
    int64_t top_k;                 // Number of neighbors
    
    DatasetPtr range_query_;       // Range search queries
    DatasetPtr range_ground_truth_; // Range search ground truth
    std::vector<float> range_radius_; // Radius per query
    
    DatasetPtr filter_query_;      // Filtered search queries
    DatasetPtr filter_ground_truth_; // Filtered ground truth
    std::function<bool(int64_t)> filter_function_; // ID-based filter
    std::function<bool(const char*)> ex_filter_function_; // Extra info filter
    
    uint64_t dim_;
    uint64_t count_;
    float valid_ratio_;            // Ratio of vectors passing filter
};
```

**Creation Methods**:

`CreateTestDataset()` from [tests/fixtures/test_dataset.cpp:321-407]():
```cpp
static TestDatasetPtr CreateTestDataset(
    uint64_t dim,
    uint64_t count,
    std::string metric_str = "l2",
    bool with_path = false,        // Generate pyramid paths
    float valid_ratio = 0.8,       // Filter pass ratio
    std::string vector_type = "dense", // "dense" or "sparse"
    uint64_t extra_info_size = 0,  // Extra info bytes per vector
    bool has_duplicate = false,    // Duplicate half the dataset
    int64_t id_shift = 16          // Bit shift for internal IDs
);
```

`CreateNanDataset()` from [tests/fixtures/test_dataset.cpp:409-432](): Creates dataset with NaN and zero vectors for edge case testing.

**Ground Truth Calculation**

Ground truth computation from [tests/fixtures/test_dataset.cpp:132-182]():

1. `CalDistanceFloatMetrix()`: Computes full distance matrix using parallel processing
   - Supports L2, IP, and cosine metrics
   - Handles dense and sparse vectors
   - Uses OpenMP for parallelization

2. `CalTopKGroundTruth()`: Extracts top-k results from distance matrix

3. `CalFilterGroundTruth()`: Applies filter function to generate filtered ground truth

4. `CalGroundTruthWithPath()`: Generates ground truth respecting pyramid path constraints

### TestDatasetPool Class

`TestDatasetPool` from [tests/fixtures/test_dataset_pool.h:27-65]() caches `TestDataset` instances to avoid regeneration.

**Methods**:
```cpp
TestDatasetPtr GetDatasetAndCreate(
    uint64_t dim, uint64_t count,
    const std::string& metric_str = "l2",
    bool with_path = false,
    float valid_ratio = 0.8,
    uint64_t extra_info_size = 0,
    int64_t id_shift = 16
);

TestDatasetPtr GetSparseDatasetAndCreate(uint64_t count, uint64_t dim, float valid_ratio = 0.8);
TestDatasetPtr GetDuplicateDataset(...);  // Dataset with duplicated vectors
TestDatasetPtr GetNanDataset(const std::string& metric_str);
```

Key generation from [tests/fixtures/test_dataset_pool.cpp:31-42]():
```cpp
std::string key_gen(int64_t dim, uint64_t count, const std::string& metric_str,
                    bool with_path, float filter_ratio, uint64_t extra_info_size, int64_t id_shift);
```

Creates unique key from parameters for caching.

**Usage Pattern**:
```cpp
TestDatasetPool pool;
auto dataset = pool.GetDatasetAndCreate(128, 10000, "l2");
// Subsequent calls with same parameters return cached dataset
auto same_dataset = pool.GetDatasetAndCreate(128, 10000, "l2");
```

Sources: [tests/fixtures/test_dataset.h:1-71](), [tests/fixtures/test_dataset.cpp:1-435](), [tests/fixtures/test_dataset_pool.h:1-67](), [tests/fixtures/test_dataset_pool.cpp:1-82]()

## Ground Truth Calculation

Ground truth provides exact results for validating approximate algorithms.

### Brute Force Search

`brute_force()` functions from [tests/fixtures/fixtures.cpp:460-557]() compute exact k-NN results:

**Overload 1: Float32 vectors with L2 metric**
```cpp
vsag::DatasetPtr brute_force(
    const vsag::DatasetPtr& query,
    const vsag::DatasetPtr& base,
    int64_t k,
    const std::string& metric_type  // Must be "l2"
);
```

**Overload 2: Multi-type and multi-metric**
```cpp
vsag::DatasetPtr brute_force(
    const vsag::DatasetPtr& query,
    const vsag::DatasetPtr& base,
    int64_t k,
    const std::string& metric_type,  // "l2", "ip", "cosine"
    const std::string& data_type     // "float32", "int8"
);
```

Implementation from [tests/fixtures/fixtures.cpp:491-517]():
- Uses `std::priority_queue` to maintain top-k candidates
- Calls SIMD distance functions: `vsag::L2Sqr()`, `vsag::InnerProductDistance()`, `vsag::INT8InnerProductDistance()`
- Returns `Dataset` with sorted IDs and distances

### Recall Calculation

`test_knn_recall()` from [tests/fixtures/fixtures.cpp:419-441]() measures search accuracy:

```cpp
float test_knn_recall(
    const vsag::IndexPtr& index,
    const std::string& search_parameters,
    int64_t num_vectors,
    int64_t dim,
    std::vector<int64_t>& ids,
    std::vector<float>& vectors
);
```

Algorithm:
1. For each vector in the dataset:
   - Use vector as query
   - Perform k=10 search
   - Check if correct ID appears in results
2. Return: `correct_count / num_vectors`

### Distance Matrix Computation

`CalDistanceFloatMetrix()` from [tests/fixtures/test_dataset.cpp:132-182]() computes full distance matrices:

```cpp
static std::pair<float*, int64_t*> CalDistanceFloatMetrix(
    const vsag::DatasetPtr query,
    const vsag::DatasetPtr base,
    const std::string& metric_str,
    const std::string& vector_type = "dense"
);
```

Features:
- OpenMP parallel processing with `#pragma omp parallel for schedule(dynamic)`
- Supports L2, IP, cosine metrics via function pointers
- Handles dense and sparse vectors
- Returns heap-allocated arrays for distances and IDs

Variant `CalDistanceFloatMetrixWithExFilter()` from [tests/fixtures/test_dataset.cpp:184-240]() applies extra info filters during computation.

### Sparse Vector Distance

`GetSparseDistance()` from [tests/fixtures/fixtures.cpp:610-630]() computes sparse vector similarity:

```cpp
float GetSparseDistance(const vsag::SparseVector& vec1, const vsag::SparseVector& vec2);
```

Computes inner product distance (1 - dot_product) by:
1. Building hashmap from vec1 IDs to values
2. Iterating vec2, looking up matching IDs
3. Accumulating dot product

Sources: [tests/fixtures/fixtures.cpp:419-630](), [tests/fixtures/test_dataset.cpp:132-240]()

## Test Execution

### Build Targets

Build system provides multiple test configurations via Makefile targets:

| Target | Compiler Flags | Purpose |
|--------|---------------|---------|
| `make debug` | `-g -O0` | Debug symbols, no optimization |
| `make release` | `-O3 -DNDEBUG` | Production optimization |
| `make asan` | `-fsanitize=address -g` | Address Sanitizer |
| `make tsan` | `-fsanitize=thread -g` | Thread Sanitizer |
| `make cov` | `--coverage` | Code coverage instrumentation |

Build outputs:
- `build/tests/unittests`: Unit test executable
- `build/tests/functests`: Functional test executable
- `build/tests_mockimpl`: Mock implementation test executable

### Sanitizer Builds

**Address Sanitizer (ASan)**

Detects memory errors:
- Use-after-free
- Heap buffer overflow
- Stack buffer overflow
- Memory leaks
- Use-after-return

Build and run:
```bash
make asan
./build/tests/unittests
./build/tests/functests
```

ASan flags from [Makefile]() and [.github/workflows/asan_build_and_test.yml]():
```
-fsanitize=address -fno-omit-frame-pointer -g
```

**Thread Sanitizer (TSan)**

Detects threading issues:
- Data races
- Deadlocks
- Thread leaks

Build and run:
```bash
make tsan
./build/tests/unittests
./build/tests/functests
```

TSan flags:
```
-fsanitize=thread -g
```

TSan requires special handling for concurrent operations. Tests in parallel mode are validated with TSan.

### Running Tests

**Direct Execution**:
```bash
./build/tests/unittests              # All unit tests
./build/tests/functests              # All functional tests
./build/tests_mockimpl               # Mock tests
```

**Catch2 Filtering**:
```bash
# By tag
./build/tests/unittests "[quantization]"
./build/tests/unittests "[ut][ProductQuantizer]"

# By test name pattern
./build/tests/unittests "ProductQuantizer*"

# Verbose output
./build/tests/unittests -v

# List tests without running
./build/tests/unittests --list-tests
```

**Parallel Execution**:

Scripts from [scripts/]():
```bash
./scripts/test_parallel_by_name.sh unittests
./scripts/test_parallel_by_name.sh functests
```

These scripts execute tests in parallel, used by CI/CD pipeline.

Sources: [Makefile](), [scripts/test_parallel_by_name.sh](), [.github/workflows/asan_build_and_test.yml](), [.github/workflows/tsan_build_and_test.yml]()

## Quantizer Testing Templates

Quantizer tests validate encoding, distance computation, and persistence. Templates are in [src/quantization/quantizer_test.h]().

### Test Template Functions

**TestQuantizerEncodeDecode**

From [src/quantization/quantizer_test.h:82-115]():
```cpp
template <typename T>
void TestQuantizerEncodeDecode(Quantizer& quantizer, int64_t dim, int64_t count, 
                                float unbounded_numeric_error_rate, 
                                float unbounded_related_error_rate = 0.01);
```

Validates:
- Single vector encode/decode accuracy
- Batch encode/decode accuracy
- Error within thresholds: `|decoded - original| < unbounded_numeric_error_rate`

**TestComputeCodes**

From [src/quantization/quantizer_test.h:160-185]():
```cpp
template <typename Quantizer, MetricType metric>
void TestComputeCodes(Quantizer& quantizer, int64_t dim, int64_t count, float error);
```

Validates distance computation by comparing:
- Quantizer's `ComputeCodes()` result
- Ground truth distance on original vectors
- Checks: `|quantized_dist - exact_dist| < error`

**TestComputer**

From [src/quantization/quantizer_test.h:220-247]():
```cpp
template <typename Quantizer, MetricType metric>
void TestComputer(Quantizer& quantizer, int64_t dim, int64_t count, float error);
```

Validates `Computer` interface:
- Creates `Computer` with `quantizer.GetComputer()`
- Tests batch processing: `ComputeDistances(query, codes, count)`
- Compares with single distance computations

**TestSerializeAndDeserialize**

From [src/quantization/quantizer_test.h:298-320]():
```cpp
template <typename T, MetricType metric>
void TestSerializeAndDeserialize(Quantizer& q1, Quantizer& q2, int64_t dim, int64_t count);
```

Validates persistence:
1. Serialize q1 to stream
2. Deserialize into q2
3. Verify identical encoding results

**TestEncodeDecodeRaBitQ**

From [src/quantization/quantizer_test.h:117-158]():
```cpp
template <typename T>
void TestEncodeDecodeRaBitQ(Quantizer& quantizer, int64_t dim, int64_t count, float same_sign_rate);
```

Validates binary quantization:
- Checks sign preservation: `(original[i] >= 0) == (decoded[i] >= 0)`
- Requires: `same_sign_ratio >= same_sign_rate`

### Error Threshold Parameters

| Parameter | Purpose | Typical Value |
|-----------|---------|---------------|
| `unbounded_numeric_error_rate` | Absolute error tolerance | 0.05 - 0.2 |
| `unbounded_related_error_rate` | Relative error tolerance | 0.01 - 0.05 |
| `same_sign_rate` | Binary quantization quality | 0.5 - 0.9 |

### Usage Example

From [src/quantization/product_quantization/product_quantizer_test.cpp:40-120]():
```cpp
TEST_CASE("ProductQuantizer L2", "[ut][ProductQuantizer]") {
    auto allocator = SafeAllocator::FactoryDefaultAllocator();
    ProductQuantizer<MetricType::METRIC_TYPE_L2SQR> quantizer(dim, pq_dim, allocator.get());
    
    // Train on sample data
    auto train_data = fixtures::generate_vectors(train_count, dim, false);
    quantizer.Train(train_data.data(), train_count);
    
    // Test encode/decode
    TestQuantizerEncodeDecode<float>(quantizer, dim, count, 0.05);
    
    // Test distance computation
    TestComputeCodes<ProductQuantizer<MetricType::METRIC_TYPE_L2SQR>, 
                     MetricType::METRIC_TYPE_L2SQR>(quantizer, dim, count, 0.4);
    
    // Test computer interface
    TestComputer<ProductQuantizer<MetricType::METRIC_TYPE_L2SQR>,
                 MetricType::METRIC_TYPE_L2SQR>(quantizer, dim, count, 0.4);
}
```

Sources: [src/quantization/quantizer_test.h:1-353](), [src/quantization/product_quantization/product_quantizer_test.cpp:30-120]()

## Writing Tests

### Test Structure

Tests use Catch2 framework. Basic structure:

```cpp
#include <catch2/catch_test_macros.hpp>
#include "fixtures/fixtures.h"

TEST_CASE("Component test", "[component_tag]") {
    // Setup
    auto data = fixtures::generate_vectors(count, dim, need_normalize);
    
    // Execute
    auto result = function_under_test(data);
    
    // Validate
    REQUIRE(result.has_value());
    REQUIRE(fixtures::comparable_float_t(result.value()) == 
            fixtures::comparable_float_t(expected));
}
```

### Test Patterns

**Unit Test with TestDataset**:
```cpp
TEST_CASE("Index search", "[functional]") {
    TestDatasetPool pool;
    auto dataset = pool.GetDatasetAndCreate(128, 10000, "l2");
    
    // Build index
    auto index = vsag::Factory::CreateIndex("hnsw", build_params).value();
    index->Build(dataset->base_);
    
    // Validate search
    for (int i = 0; i < dataset->query_->GetNumElements(); ++i) {
        auto query = vsag::Dataset::Make();
        query->NumElements(1)
             ->Dim(dataset->dim_)
             ->Float32Vectors(dataset->query_->GetFloat32Vectors() + i * dataset->dim_)
             ->Owner(false);
        
        auto result = index->KnnSearch(query, dataset->top_k, search_params);
        REQUIRE(result.has_value());
        
        // Check against ground truth
        auto gt_ids = dataset->ground_truth_->GetIds() + i * dataset->top_k;
        // Validate result IDs match ground truth
    }
}
```

**Quantizer Test**:
```cpp
TEST_CASE("Quantizer validation", "[ut][quantization]") {
    auto allocator = SafeAllocator::FactoryDefaultAllocator();
    SomeQuantizer<MetricType::METRIC_TYPE_L2SQR> q(dim, allocator.get());
    
    auto train_data = fixtures::generate_vectors(10000, dim, false);
    q.Train(train_data.data(), 10000);
    
    TestQuantizerEncodeDecode<float>(q, dim, 1000, 0.05);
    TestComputeCodes<SomeQuantizer<...>, MetricType::METRIC_TYPE_L2SQR>(q, dim, 1000, 0.4);
}
```

**Serialization Test with TempDir**:
```cpp
TEST_CASE("Serialization", "[serialization]") {
    fixtures::TempDir dir("index");
    std::string filename = dir.GenerateRandomFile();
    
    // Serialize
    std::ofstream out(filename, std::ios::binary);
    index->Serialize(out);
    out.close();
    
    // Deserialize
    auto new_index = vsag::Factory::CreateIndex(index_type, params).value();
    std::ifstream in(filename, std::ios::binary);
    auto result = new_index->Deserialize(in);
    REQUIRE(result.has_value());
    in.close();
    
    // Validate equivalence
    // ... test searches produce same results
}
```

**Filtered Search Test**:
```cpp
TEST_CASE("Filtered search", "[functional]") {
    TestDatasetPool pool;
    auto dataset = pool.GetDatasetAndCreate(128, 10000, "l2", false, 0.8);
    
    auto index = /* build index */;
    
    // Create bitset filter
    auto bitset = vsag::Bitset::Make();
    for (int64_t i = 0; i < dataset->count_; ++i) {
        if (dataset->filter_function_(i << dataset->id_shift)) {
            bitset->Set(i, false);
        } else {
            bitset->Set(i, true);
        }
    }
    
    // Search with filter
    auto result = index->KnnSearch(query, k, search_params, bitset);
    
    // Validate against filter_ground_truth_
    // ...
}
```

### Best Practices

1. **Data Generation**: Use `fixtures::generate_vectors()` and related functions with consistent seeds for reproducibility
2. **Ground Truth**: Use `TestDataset` for pre-computed ground truth, or `fixtures::brute_force()` for small datasets
3. **Float Comparison**: Wrap float comparisons in `fixtures::comparable_float_t` for epsilon-based equality
4. **Resource Management**: Use `TempDir` for temporary files, ensure proper cleanup in destructors
5. **Dimension Coverage**: Test with `fixtures::get_common_used_dims()` to cover different SIMD paths
6. **Error Thresholds**: Set quantization error thresholds based on quantizer type (PQ: ~0.4, SQ: ~0.2)
7. **Tags**: Use Catch2 tags `[ut]`, `[functional]`, `[component_name]` for filtering

Sources: [tests/fixtures/fixtures.h:1-354](), [tests/fixtures/test_dataset.h:24-71](), [src/quantization/quantizer_test.h:82-320]()

## Testing Quality Metrics

The framework validates both correctness and quality through systematic metrics:

### Recall and Accuracy Validation

| Metric | Function | Purpose |
|--------|----------|---------|
| **Search Recall** | `test_knn_recall()` | Measures k-NN search accuracy against ground truth |
| **Quantization Error** | `TestQuantizerEncodeDecode()` | Validates encoding/decoding precision |
| **Distance Accuracy** | `TestComputeCodes()` | Measures distance computation accuracy |
| **Same Sign Rate** | `TestEncodeDecodeRaBitQ()` | Binary quantization quality (RaBitQ) |

### Performance and Quality Testing

**Recall Testing Pattern**:
```cpp
// Generate ground truth with brute force
auto gt_result = fixtures::brute_force(query, base, k, "l2");

// Test index search
auto index_result = index->KnnSearch(query, k, search_params);

// Measure recall
float recall = fixtures::test_knn_recall(index, search_params, num_vectors, dim, ids, vectors);
REQUIRE(recall > expected_threshold);
```

**Quantization Quality Validation**:
```cpp
// Test encoding accuracy
TestQuantizerEncodeDecode<float>(quantizer, dim, count, error_threshold);

// Test distance computation accuracy  
TestComputeCodes<float, MetricType::METRIC_TYPE_L2SQR>(quantizer, dim, count, distance_error);

// Test statistical properties (for RaBitQ)
TestEncodeDecodeRaBitQ<float>(quantizer, dim, count, same_sign_rate);
```

### Common Test Dimensions

The framework tests across dimensions that exercise different SIMD code paths:

```cpp
auto dims = fixtures::get_common_used_dims();
// Returns: [7, 8, 9, 32, 33, 48, 64, 65, 70, 96, 97, 109, 
//          128, 129, 160, 161, 192, 193, 224, 225, 256, 512, 784, 960, 1024, 1536, 2048]
```

These dimensions ensure testing of:
- **Generic code paths** (dim < 32)
- **SSE code paths** (32-bit aligned)  
- **AVX code paths** (64-bit aligned)
- **AVX512 code paths** (128-bit aligned)
- **Common application dimensions** (784, 960, 1024, 1536, 2048)

**Testing Quality Validation Flow**
```mermaid
flowchart TD
    subgraph "Input Generation"
        DimGen["Dimension Selection<br/>get_common_used_dims()<br/>SIMD path coverage"]
        VecGen["Vector Generation<br/>generate_vectors()<br/>Normalization control"]
        QueryGen["Query Generation<br/>Separate seed for queries"]
    end
    
    subgraph "Ground Truth"
        BruteForce["Brute Force Search<br/>brute_force()<br/>Exact k-NN results"]
        GroundTruthDist["Distance Computation<br/>L2Sqr(), InnerProduct()<br/>Exact distances"]
    end
    
    subgraph "Quality Metrics"
        RecallTest["Recall Testing<br/>test_knn_recall()<br/>Search accuracy"]
        QuantError["Quantization Error<br/>Encoding/decoding precision"]
        DistError["Distance Error<br/>Approximate vs exact"]
        StatValidation["Statistical Validation<br/>Same sign rate, error distribution"]
    end
    
    subgraph "Pass/Fail Criteria"
        RecallThresh["Recall > threshold<br/>Typically 0.95+"]
        ErrorThresh["Error < threshold<br/>Configurable per test"]
        StatThresh["Statistical thresholds<br/>Same sign rate > 0.5"]
    end
    
    DimGen --> VecGen
    VecGen --> QueryGen
    
    VecGen --> BruteForce
    QueryGen --> BruteForce
    VecGen --> GroundTruthDist
    
    BruteForce --> RecallTest
    GroundTruthDist --> QuantError
    GroundTruthDist --> DistError
    
    RecallTest --> RecallThresh
    QuantError --> ErrorThresh
    DistError --> ErrorThresh
    StatValidation --> StatThresh
```

Sources: [tests/fixtures/fixtures.cpp:34-54](), [tests/fixtures/fixtures.cpp:209-231](), [src/quantization/quantizer_test.h:160-185]()

## Testing Performance and Quality Metrics

VSAG tests evaluate both correctness and quality metrics:

### Recall Testing

```cpp
float recall = fixtures::test_knn_recall(index, search_params, count, dim, ids, vectors);
REQUIRE(recall > expected_recall);
```

### Quantization Quality Testing

```cpp
// Verify encoding/decoding introduces acceptable error
TestQuantizerEncodeDecode<float>(quantizer, dim, count, error_threshold);

// Verify distance computation accuracy
TestComputeCodes<float, MetricType::METRIC_TYPE_L2SQR>(
    quantizer, dim, count, error_threshold);
```

### Performance Testing

While not formally part of the test framework, performance can be measured with timer utilities:

```cpp
auto start_time = std::chrono::high_resolution_clock::now();
// Operation to time
auto end_time = std::chrono::high_resolution_clock::now();
auto duration = std::chrono::duration_cast<std::chrono::milliseconds>(
    end_time - start_time).count();
```

Sources: [tests/fixtures/fixtures.cpp:206-228](), [src/quantization/quantizer_test.h:82-115](), [src/quantization/quantizer_test.h:160-185]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/fresh_ci_cache.commit](.circleci/fresh_ci_cache.commit)
- [.github/workflows/asan_build_and_test.yml](.github/workflows/asan_build_and_test.yml)
- [.github/workflows/asan_with_simd_option.yml](.github/workflows/asan_with_simd_option.yml)
- [.github/workflows/check_compatibility.yml](.github/workflows/check_compatibility.yml)
- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/daily_test.yml](.github/workflows/daily_test.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/tsan_build_and_test.yml](.github/workflows/tsan_build_and_test.yml)
- [include/vsag/vsag.h](include/vsag/vsag.h)

</details>



## Purpose and Scope

This document describes VSAG's continuous integration and continuous deployment (CI/CD) infrastructure, which ensures code quality through automated testing, sanitizer checks, coverage analysis, and cross-platform validation. The pipeline runs on two platforms: CircleCI for basic pull request validation and GitHub Actions for comprehensive quality checks including AddressSanitizer (ASan), ThreadSanitizer (TSan), code coverage, linting, and compatibility testing across x86 and aarch64 architectures.

For information about the build system that the CI/CD pipeline invokes, see [Build System](#5.1). For details on the testing framework and test fixtures, see [Testing Framework](#5.2).

## CI/CD Platform Overview

VSAG uses a dual-platform CI/CD strategy:

| Platform | Primary Use Case | Workflows | Architectures |
|----------|-----------------|-----------|---------------|
| CircleCI | Fast pull request validation | Basic test suite | x86 only |
| GitHub Actions | Comprehensive quality checks | ASan, TSan, Coverage, Lint, SIMD variants, Compatibility | x86, aarch64 |

### Workflow Trigger Patterns

Both platforms trigger on similar branch patterns:

```yaml
branches: [ "main", "0.*" ]
```

This configuration targets the main development branch and all release branches (0.1, 0.2, etc.).

Sources: [.circleci/config.yml:1-56](), [.github/workflows/asan_build_and_test.yml:1-10]()

## CircleCI Configuration

### Workflow Structure

```mermaid
graph TB
    subgraph "CircleCI Workflows"
        PR["pull-request-workflow<br/>(non-main branches)"]
        Main["main-branch-workflow<br/>(main, 0.* branches)"]
    end
    
    subgraph "Jobs"
        PRJob["pull-request-check<br/>image: vsaglib/vsag:ci-x86<br/>resource_class: large"]
        MainJob["main-branch-check<br/>image: vsaglib/vsag:ci-x86<br/>resource_class: large"]
    end
    
    subgraph "Cache Keys"
        ForkCache["fork-cache-<br/>CMakeLists.txt-<br/>fresh_ci_cache.commit"]
        MainCache["main-ccache-<br/>CMakeLists.txt-<br/>fresh_ci_cache.commit"]
    end
    
    subgraph "Build Commands"
        BuildCmd["CMAKE_GENERATOR=Ninja<br/>COMPILE_JOBS=4<br/>make test_parallel"]
    end
    
    PR --> PRJob
    Main --> MainJob
    
    PRJob --> ForkCache
    PRJob --> BuildCmd
    
    MainJob --> MainCache
    MainJob --> BuildCmd
```

### Job Configuration

Both CircleCI jobs share a common structure:

1. **Docker Image**: `vsaglib/vsag:ci-x86` [.circleci/config.yml:25,42]()
2. **Resource Class**: `large` for adequate compute resources [.circleci/config.yml:26,43]()
3. **Build Command**: `make test_parallel` with Ninja generator and 4 parallel jobs [.circleci/config.yml:33,50]()
4. **Timeout**: 50 minutes with no output timeout [.circleci/config.yml:34,51]()

### Cache Management

CircleCI uses separate cache keys for pull requests and main branch:

- **Fork Cache**: `fork-cache-{{ checksum "CMakeLists.txt" }}-{{ checksum ".circleci/fresh_ci_cache.commit" }}` [.circleci/config.yml:31,36]()
- **Main Cache**: `main-ccache-{{ checksum "CMakeLists.txt" }}-{{ checksum ".circleci/fresh_ci_cache.commit" }}` [.circleci/config.yml:48,53]()

The cache invalidation mechanism uses two checksums:
1. `CMakeLists.txt` checksum - invalidates when build configuration changes
2. `.circleci/fresh_ci_cache.commit` - manual cache bust trigger [.circleci/fresh_ci_cache.commit:1]()

Cache stores the entire `./build` directory [.circleci/config.yml:38,55]().

Sources: [.circleci/config.yml:1-56](), [.circleci/fresh_ci_cache.commit:1]()

## GitHub Actions Workflows

### ASan (AddressSanitizer) Testing

The ASan workflow provides comprehensive memory safety testing across both x86 and aarch64 architectures.

```mermaid
graph TB
    subgraph "ASan Build Phase"
        BuildX86["build_asan_x86<br/>ubuntu-22.04<br/>vsaglib/vsag:ci-x86"]
        BuildARM["build_asan_aarch64<br/>ubuntu-22.04-arm<br/>native environment"]
    end
    
    subgraph "Artifact Storage"
        ArtX86["test_x86-<br/>github.run_id"]
        ArtARM["test_aarch64-<br/>github.run_id"]
    end
    
    subgraph "Test Phase"
        TestX86Unit["test_asan_x86<br/>unittests"]
        TestX86Func["test_asan_x86<br/>functests"]
        TestARMUnit["test_asan_aarch64<br/>unittests"]
        TestARMFunc["test_asan_aarch64<br/>functests"]
    end
    
    subgraph "Cleanup Phase"
        Cleanup["clean_up<br/>Overwrite artifacts"]
    end
    
    BuildX86 --> ArtX86
    BuildARM --> ArtARM
    
    ArtX86 --> TestX86Unit
    ArtX86 --> TestX86Func
    ArtARM --> TestARMUnit
    ArtARM --> TestARMFunc
    
    TestX86Unit --> Cleanup
    TestX86Func --> Cleanup
    TestARMUnit --> Cleanup
    TestARMFunc --> Cleanup
```

### Build Jobs

**X86 Build** [.github/workflows/asan_build_and_test.yml:11-44]():
- Runs in Docker container `vsaglib/vsag:ci-x86`
- Uses `hendrikmuhs/ccache-action@v1.2` for caching [.github/workflows/asan_build_and_test.yml:26-30]()
- Maximum cache size: 2GB
- Executes `make asan` with Ninja generator [.github/workflows/asan_build_and_test.yml:32]()
- Cleans object files to reduce artifact size [.github/workflows/asan_build_and_test.yml:34-36]()
- Uploads build artifact with 1-day retention [.github/workflows/asan_build_and_test.yml:38-44]()

**Aarch64 Build** [.github/workflows/asan_build_and_test.yml:46-75]():
- Runs on `ubuntu-22.04-arm` native runner (no Docker)
- Installs dependencies via `./scripts/deps/install_deps_ubuntu.sh` [.github/workflows/asan_build_and_test.yml:57]()
- Separate cache key: `build-aarch-` prefix [.github/workflows/asan_build_and_test.yml:63]()

### Test Jobs

Test execution uses a matrix strategy to parallelize unit tests and functional tests:

```yaml
strategy:
  matrix:
    test_type: [ unittests, functests ]
```

Each test job:
1. Downloads the build artifact [.github/workflows/asan_build_and_test.yml:98-101,136-139]()
2. Sets up leak suppression for OpenMP [.github/workflows/asan_build_and_test.yml:104-105,142-143]():
   ```bash
   echo leak:libomp.so > omp.supp
   export LSAN_OPTIONS=suppressions=omp.supp
   ```
3. Executes parallel test script [.github/workflows/asan_build_and_test.yml:107,145]():
   ```bash
   ./scripts/testing/test_parallel_by_name.sh ${{ matrix.test_type }}
   ```
4. Uploads log files as artifacts [.github/workflows/asan_build_and_test.yml:108-115,146-153]()

### Cleanup Job

The `clean_up` job overwrites test artifacts with an empty file to reduce storage usage [.github/workflows/asan_build_and_test.yml:155-177]().

Sources: [.github/workflows/asan_build_and_test.yml:1-178]()

## TSan (ThreadSanitizer) Testing

TSan testing focuses on detecting race conditions and thread safety issues.

```mermaid
graph LR
    subgraph "TSAN Workflow"
        Build["build_tsan<br/>vsaglib/vsag:ci-x86<br/>make tsan"]
        Artifact["test_x86-<br/>github.run_id-tsan"]
        Test["test_tsan<br/>functests [concurrent]"]
    end
    
    Build --> Artifact
    Artifact --> Test
```

### Build Configuration

The TSan build job [.github/workflows/tsan_build_and_test.yml:11-40]():
- Uses larger cache: 5GB maximum [.github/workflows/tsan_build_and_test.yml:26]()
- Executes `make tsan` to compile with ThreadSanitizer [.github/workflows/tsan_build_and_test.yml:30]()
- Cache key: `build-tsan-` prefix [.github/workflows/tsan_build_and_test.yml:28]()

### Test Execution

TSan tests run only concurrent functional tests with race condition suppressions [.github/workflows/tsan_build_and_test.yml:60-67]():

```bash
echo race:libomp.so > omp.supp
echo race:libomp.so.5 >> omp.supp
echo race:fmt::v10::detail::format_decimal >> omp.supp
export TSAN_OPTIONS=suppressions=omp.supp
chmod +x ./build/tests/functests
./build/tests/functests "[concurrent]~[daily]"
```

The test filter `[concurrent]~[daily]` selects concurrent tests while excluding daily tests.

Sources: [.github/workflows/tsan_build_and_test.yml:1-68]()

## Coverage Testing

The coverage workflow measures code coverage and uploads results to Codecov.

### Workflow Steps

```mermaid
graph TB
    Checkout["Checkout code<br/>fetch-depth: 0"]
    InstallLcov["Install lcov v2.3<br/>from linux-test-project"]
    Cache["Load ccache<br/>5GB max<br/>build-cov- prefix"]
    Build["Compile with Coverage<br/>make cov"]
    RunTest["Execute tests<br/>test_parallel_bg.sh"]
    Collect["Collect coverage info<br/>collect_cpp_coverage.sh"]
    Upload["Upload to Codecov<br/>coverage/coverage.info"]
    
    Checkout --> InstallLcov
    InstallLcov --> Cache
    Cache --> Build
    Build --> RunTest
    RunTest --> Collect
    Collect --> Upload
```

### lcov Installation

The workflow installs lcov v2.3 from source [.github/workflows/coverage.yml:23-29]():

```bash
apt install -y libcapture-tiny-perl libdatetime-perl curl jq
git clone https://github.com/linux-test-project/lcov.git
cd lcov && git checkout v2.3 && make install
```

### Coverage Collection

Coverage data is collected using a custom script [.github/workflows/coverage.yml:42-44]():

```bash
bash scripts/coverage/collect_cpp_coverage.sh
```

### Codecov Upload

Results are uploaded with specific configuration [.github/workflows/coverage.yml:45-52]():

```yaml
uses: codecov/codecov-action@v5
with:
  fail_ci_if_error: true
  files: coverage/coverage.info
  disable_search: true
  flags: cpp
  token: ${{ secrets.CODECOV_TOKEN }}
```

The `fail_ci_if_error: true` setting ensures CI fails if coverage upload fails.

Sources: [.github/workflows/coverage.yml:1-53]()

## SIMD Variant Testing

The SIMD workflow validates correctness across different SIMD instruction sets by forcing specific SIMD levels.

### SIMD Matrix Configuration

```mermaid
graph TB
    subgraph "SIMD Variants"
        AVX["avx<br/>-DDISABLE_AVX2_FORCE=1"]
        SSE["sse<br/>-DDISABLE_AVX_FORCE=1"]
        Generic["generic<br/>-DDISABLE_SSE_FORCE=1"]
    end
    
    subgraph "Test Matrix"
        AVXUnit["avx + unittests"]
        AVXFunc["avx + functests"]
        SSEUnit["sse + unittests"]
        SSEFunc["sse + functests"]
        GenUnit["generic + unittests"]
        GenFunc["generic + functests"]
    end
    
    AVX --> AVXUnit
    AVX --> AVXFunc
    SSE --> SSEUnit
    SSE --> SSEFunc
    Generic --> GenUnit
    Generic --> GenFunc
```

### Build Matrix

The workflow defines SIMD variants [.github/workflows/asan_with_simd_option.yml:23-29]():

```yaml
matrix:
  simd_option: [
    "avx;-DDISABLE_AVX2_FORCE=1",
    "sse;-DDISABLE_AVX_FORCE=1",
    "generic;-DDISABLE_SSE_FORCE=1",
  ]
```

Each option disables higher instruction sets to force the use of specific SIMD implementations.

### Build Process

The build extracts the compile flag and creates a keyed artifact [.github/workflows/asan_with_simd_option.yml:44-50]():

```bash
export EXTRA_DEFINED=`echo "${{ matrix.simd_option }}" | awk -F';' '{print $2}'`
export EXTRA_KEY=`echo "${{ matrix.simd_option }}" | awk -F';' '{print $1}'`
echo "SIMD_KEY=${EXTRA_KEY}" >> $GITHUB_ENV
export CMAKE_GENERATOR="Ninja"; make asan
```

### Test Matrix

Tests run with a cross-product matrix [.github/workflows/asan_with_simd_option.yml:66-74]():

```yaml
matrix:
  test_type: [ unittests, functests ]
  simd_key: [ avx, sse, generic ]
```

This creates 6 test jobs (3 SIMD variants × 2 test types).

### Trigger Conditions

The workflow only triggers on changes to SIMD source files [.github/workflows/asan_with_simd_option.yml:4-11]():

```yaml
on:
  push:
    paths:
      - 'src/simd/**'
```

Sources: [.github/workflows/asan_with_simd_option.yml:1-123]()

## Code Linting

The lint workflow enforces code style using `clang-tidy`.

### Workflow Configuration

```mermaid
graph LR
    Checkout["Checkout code"]
    Install["Install clang-tidy-15<br/>ln -s to clang-tidy"]
    Cache["Load ccache<br/>build-lint- prefix"]
    Build["make release"]
    Lint["make lint"]
    
    Checkout --> Install
    Install --> Cache
    Cache --> Build
    Build --> Lint
```

### clang-tidy Installation

The workflow installs a specific version and creates a symlink [.github/workflows/lint.yml:24]():

```bash
apt install clang-tidy-15 -y && ln -s /usr/bin/clang-tidy-15 /usr/bin/clang-tidy
```

### Lint Execution

Linting requires a release build first [.github/workflows/lint.yml:32]():

```bash
export CMAKE_GENERATOR="Ninja" && make release && make lint
```

The `make lint` target invokes `clang-tidy` with project-specific configuration.

Sources: [.github/workflows/lint.yml:1-33]()

## Compatibility Testing

The compatibility workflow ensures backward compatibility with previous index formats.

### Workflow Process

```mermaid
graph TB
    Clone["Clone old_version_index branch<br/>github.com/antgroup/vsag"]
    Copy["Copy to /tmp"]
    Checkout["Checkout current code"]
    Build["Compile check tools<br/>make release"]
    Test["Run compatibility check<br/>check_compatibility.sh"]
    
    Clone --> Copy
    Copy --> Checkout
    Checkout --> Build
    Build --> Test
```

### Data Preparation

The workflow prepares test data from a separate branch [.github/workflows/check_compatibility.yml:20-23]():

```bash
git clone -b old_version_index https://github.com/antgroup/vsag.git
cp -r ./vsag/* /tmp/
```

The `old_version_index` branch contains index files from previous VSAG versions.

### Compatibility Check

The test script validates that current code can load old index formats [.github/workflows/check_compatibility.yml:28]():

```bash
bash ./scripts/check_compatibility.sh
```

Sources: [.github/workflows/check_compatibility.yml:1-29]()

## Build and Test Artifacts

### Artifact Naming Convention

All workflows follow a consistent artifact naming pattern:

| Workflow | Artifact Name Pattern | Example |
|----------|----------------------|---------|
| ASan x86 | `test_x86-{run_id}` | `test_x86-1234567890` |
| ASan aarch64 | `test_aarch64-{run_id}` | `test_aarch64-1234567890` |
| TSan | `test_x86-{run_id}-tsan` | `test_x86-1234567890-tsan` |
| SIMD variants | `test-x86-{simd_key}-{run_id}` | `test-x86-avx-1234567890` |
| Logs | `log-{arch}-{test_type}-{run_id}` | `log-x86-unittests-1234567890` |

### Artifact Lifecycle

1. **Build Phase**: Upload build artifacts with compression level 1 [.github/workflows/asan_build_and_test.yml:42]()
2. **Test Phase**: Download artifacts, execute tests, upload logs [.github/workflows/asan_build_and_test.yml:98-115]()
3. **Cleanup Phase**: Overwrite with empty file to save storage [.github/workflows/asan_build_and_test.yml:162-169]()

### Artifact Retention

All artifacts use 1-day retention [.github/workflows/asan_build_and_test.yml:43,114,152,168]():

```yaml
retention-days: 1
```

### Artifact Optimization

Build artifacts are optimized before upload [.github/workflows/asan_build_and_test.yml:34-36]():

```bash
find ./build -type f -name "*.o" -exec rm -f {} +
rm -rf ./build/tools
```

This removes object files and tool binaries to reduce artifact size while preserving test executables.

Sources: [.github/workflows/asan_build_and_test.yml:34-44,98-115,162-169]()

## Caching Strategy

### Cache Types

VSAG uses two caching mechanisms:

1. **CircleCI Native Cache**: Caches entire `./build` directory [.circleci/config.yml:37-38,54-55]()
2. **GitHub Actions ccache**: Caches compiled object files via `hendrikmuhs/ccache-action@v1.2`

### Cache Key Structure

```mermaid
graph TB
    subgraph "Cache Key Components"
        Workflow["Workflow Identifier<br/>build-/build-asan-/<br/>build-tsan-/build-cov-/<br/>build-lint-"]
        CMake["CMakeLists.txt checksum"]
        Fresh["fresh_ci_cache.commit<br/>checksum"]
    end
    
    subgraph "Example Keys"
        AsanKey["build-asan-<br/>hash(CMakeLists.txt)-<br/>hash(fresh_ci_cache.commit)"]
        TsanKey["build-tsan-<br/>hash(CMakeLists.txt)-<br/>hash(fresh_ci_cache.commit)"]
    end
    
    Workflow --> AsanKey
    CMake --> AsanKey
    Fresh --> AsanKey
    
    Workflow --> TsanKey
    CMake --> TsanKey
    Fresh --> TsanKey
```

### Cache Sizes

| Workflow | Cache Size | Save Condition |
|----------|-----------|----------------|
| ASan | 2GB | Not a pull request [.github/workflows/asan_build_and_test.yml:29]() |
| TSan | 5GB | Not a pull request [.github/workflows/tsan_build_and_test.yml:27]() |
| Coverage | 5GB | Not a pull request [.github/workflows/coverage.yml:34]() |
| Lint | 5GB | Not a pull request [.github/workflows/lint.yml:29]() |
| SIMD variants | 5GB | Not a pull request [.github/workflows/asan_with_simd_option.yml:41]() |

### Cache Invalidation

Manual cache invalidation is triggered by updating `.circleci/fresh_ci_cache.commit` [.circleci/fresh_ci_cache.commit:1](), which contains a git commit hash. Changing this hash invalidates all caches.

### Save Conditions

Caches are only saved for main branch builds [.github/workflows/asan_build_and_test.yml:29]():

```yaml
save: ${{ github.event_name != 'pull_request' }}
```

This prevents pull requests from polluting the cache while allowing them to benefit from existing caches.

Sources: [.circleci/config.yml:29-38,46-55](), [.github/workflows/asan_build_and_test.yml:26-30](), [.github/workflows/tsan_build_and_test.yml:24-28](), [.github/workflows/coverage.yml:31-35](), [.circleci/fresh_ci_cache.commit:1]()

## Concurrency Control

### Concurrency Group Configuration

All workflows use concurrency groups to prevent resource conflicts and enable cancellation.

### Concurrency Pattern

```yaml
concurrency:
  group: {workflow_name}-{distinguisher}-${{ github.event.pull_request.number }}
  cancel-in-progress: ${{ github.event_name == 'pull_request' }}
```

### Concurrency Groups by Workflow

| Workflow | Group Pattern | Cancellable |
|----------|---------------|-------------|
| ASan x86 build | `asan_build_x86-{pr_number}` | On PR only |
| ASan x86 test | `test_asan_x86-{test_type}-{pr_number}` | On PR only |
| ASan aarch64 build | `asan_build_aarch-{pr_number}` | On PR only |
| ASan aarch64 test | `test_asan_aarch64-{test_type}-{pr_number}` | On PR only |
| TSan | `test_tsan_x86-{pr_number}` | On PR only |
| Coverage | `coverage-{pr_number}` | On PR only |
| Lint | `lint-{pr_number}` | On PR only |
| Compatibility | `compatibility-{pr_number}` | On PR only |
| SIMD build | `build-{simd_option}-{pr_number}` | On PR only |
| SIMD test | `test-{simd_key}-{test_type}-{pr_number}` | On PR only |

### Cancellation Behavior

The `cancel-in-progress` setting uses a conditional expression [.github/workflows/asan_build_and_test.yml:20]():

```yaml
cancel-in-progress: ${{ github.event_name == 'pull_request' }}
```

This means:
- **Pull Requests**: New pushes cancel in-progress runs
- **Main/Release Branches**: Runs complete even if new commits arrive

### Purpose

Concurrency control serves two purposes:
1. **Resource Management**: Prevents multiple builds from running simultaneously for the same PR
2. **Cost Optimization**: Cancels outdated runs when new code is pushed to a PR

Sources: [.github/workflows/asan_build_and_test.yml:18-20,49-51,81-83,124-126](), [.github/workflows/tsan_build_and_test.yml:14-16,46-48](), [.github/workflows/coverage.yml:14-16]()

## Docker Environment

### Container Image

All x86 workflows use the same Docker image:

```yaml
container:
  image: vsaglib/vsag:ci-x86
```

### Image Usage by Workflow

| Workflow | Uses Docker | Image |
|----------|------------|-------|
| CircleCI | Yes | `vsaglib/vsag:ci-x86` |
| ASan x86 | Yes | `vsaglib/vsag:ci-x86` |
| ASan aarch64 | No | Native runner |
| TSan | Yes | `vsaglib/vsag:ci-x86` |
| Coverage | Yes | `vsaglib/vsag:ci-x86` |
| Lint | Yes | `vsaglib/vsag:ci-x86` |
| Compatibility | Yes | `vsaglib/vsag:ci-x86` |
| SIMD variants | Yes | `vsaglib/vsag:ci-x86` |

### Volume Mounts

Some workflows mount volumes to enable disk space cleanup [.github/workflows/asan_build_and_test.yml:16-17]():

```yaml
volumes:
  - /opt:/useless
```

This allows the workflow to delete `/opt/hostedtoolcache` via `/useless` to free disk space [.github/workflows/asan_build_and_test.yml:23]():

```bash
rm -rf /useless/hostedtoolcache
```

### Aarch64 Special Case

The aarch64 workflow runs on native Ubuntu 22.04 ARM runners without Docker [.github/workflows/asan_build_and_test.yml:48]():

```yaml
runs-on: ubuntu-22.04-arm
```

It installs dependencies directly [.github/workflows/asan_build_and_test.yml:57]():

```bash
sudo bash ./scripts/deps/install_deps_ubuntu.sh
```

Sources: [.circleci/config.yml:24-25,42](), [.github/workflows/asan_build_and_test.yml:14-17,48,87-88]()

## Test Execution Strategy

### Parallel Test Execution

VSAG uses custom scripts for parallel test execution across multiple test binaries.

```mermaid
graph TB
    subgraph "Test Binaries"
        UnitTests["./build/tests/unittests"]
        FuncTests["./build/tests/functests"]
    end
    
    subgraph "Execution Scripts"
        ParallelByName["test_parallel_by_name.sh<br/>Single binary, parallel cases"]
        ParallelBg["test_parallel_bg.sh<br/>Background execution"]
    end
    
    subgraph "CircleCI/ASan/TSan"
        TestCmd1["make test_parallel"]
    end
    
    subgraph "Coverage"
        TestCmd2["test_parallel_bg.sh"]
    end
    
    TestCmd1 --> ParallelByName
    TestCmd2 --> ParallelBg
    
    ParallelByName --> UnitTests
    ParallelByName --> FuncTests
    ParallelBg --> UnitTests
    ParallelBg --> FuncTests
```

### Test Scripts

**test_parallel_by_name.sh** [.github/workflows/asan_build_and_test.yml:107,145]():
- Takes test binary name as argument (`unittests` or `functests`)
- Executes test cases in parallel within the binary
- Used by ASan and TSan workflows

**test_parallel_bg.sh** [.github/workflows/coverage.yml:40]():
- Executes tests in background mode
- Used by coverage workflow

### Test Filters

TSan uses specific test filters [.github/workflows/tsan_build_and_test.yml:67]():

```bash
./build/tests/functests "[concurrent]~[daily]"
```

Filter syntax:
- `[concurrent]`: Select tests tagged as concurrent
- `~[daily]`: Exclude tests tagged as daily

### Environment Variables

Test execution sets sanitizer-specific environment variables:

**ASan/LSan** [.github/workflows/asan_build_and_test.yml:104-105]():
```bash
export LSAN_OPTIONS=suppressions=omp.supp
```

**TSan** [.github/workflows/tsan_build_and_test.yml:65]():
```bash
export TSAN_OPTIONS=suppressions=omp.supp
```

### Suppression Files

Both sanitizers suppress known false positives from OpenMP:

**ASan suppression** [.github/workflows/asan_build_and_test.yml:104]():
```bash
echo leak:libomp.so > omp.supp
```

**TSan suppression** [.github/workflows/tsan_build_and_test.yml:62-64]():
```bash
echo race:libomp.so > omp.supp
echo race:libomp.so.5 >> omp.supp
echo race:fmt::v10::detail::format_decimal >> omp.supp
```

### Compilation Parallelism

CircleCI limits compilation jobs [.circleci/config.yml:33,50]():

```bash
export COMPILE_JOBS=4
```

This prevents resource exhaustion during parallel compilation in Docker containers.

Sources: [.circleci/config.yml:33,50](), [.github/workflows/asan_build_and_test.yml:104-107,142-145](), [.github/workflows/tsan_build_and_test.yml:61-67](), [.github/workflows/coverage.yml:40]()

## Workflow Dependencies

### Job Dependency Graph

```mermaid
graph TB
    subgraph "ASan Workflow"
        AsanBuildX86["build_asan_x86"]
        AsanBuildARM["build_asan_aarch64"]
        
        AsanTestX86Unit["test_asan_x86<br/>unittests"]
        AsanTestX86Func["test_asan_x86<br/>functests"]
        AsanTestARMUnit["test_asan_aarch64<br/>unittests"]
        AsanTestARMFunc["test_asan_aarch64<br/>functests"]
        
        AsanCleanup["clean_up"]
    end
    
    subgraph "TSan Workflow"
        TsanBuild["build_tsan"]
        TsanTest["test_tsan"]
    end
    
    subgraph "SIMD Workflow"
        SimdBuild["build_asan_simd<br/>matrix: simd_option"]
        SimdTest["test_asan_simd<br/>matrix: test_type × simd_key"]
        SimdCleanup["clean_up<br/>matrix: simd_key"]
    end
    
    AsanBuildX86 --> AsanTestX86Unit
    AsanBuildX86 --> AsanTestX86Func
    AsanBuildARM --> AsanTestARMUnit
    AsanBuildARM --> AsanTestARMFunc
    
    AsanTestX86Unit --> AsanCleanup
    AsanTestX86Func --> AsanCleanup
    AsanTestARMUnit --> AsanCleanup
    AsanTestARMFunc --> AsanCleanup
    
    TsanBuild --> TsanTest
    
    SimdBuild --> SimdTest
    SimdTest --> SimdCleanup
```

### Dependency Declaration

Job dependencies are declared using `needs` [.github/workflows/asan_build_and_test.yml:79,119,157]():

```yaml
test_asan_x86:
  needs: build_asan_x86

test_asan_aarch64:
  needs: build_asan_aarch64

clean_up:
  needs: [ test_asan_x86, test_asan_aarch64 ]
```

### Parallel Execution

Jobs without dependencies run in parallel:
- `build_asan_x86` and `build_asan_aarch64` execute concurrently
- Test matrix jobs within a strategy execute concurrently
- Independent workflows (ASan, TSan, Coverage, Lint) run concurrently

### Resource Optimization

The dependency structure optimizes resource usage:
1. **Build Once, Test Multiple**: Build artifacts are reused across test matrix jobs
2. **Parallel Testing**: Matrix strategy parallelizes test execution
3. **Late Cleanup**: Cleanup only runs after all tests complete
4. **Artifact Reuse**: Test binaries are built once and downloaded by multiple jobs

Sources: [.github/workflows/asan_build_and_test.yml:79,119,157](), [.github/workflows/tsan_build_and_test.yml:44](), [.github/workflows/asan_with_simd_option.yml:64,102]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/vsag/constants.h](include/vsag/constants.h)
- [include/vsag/index.h](include/vsag/index.h)
- [include/vsag/index_features.h](include/vsag/index_features.h)
- [src/algorithm/hgraph.cpp](src/algorithm/hgraph.cpp)
- [src/algorithm/hgraph.h](src/algorithm/hgraph.h)
- [src/algorithm/hgraph_parameter.cpp](src/algorithm/hgraph_parameter.cpp)
- [src/algorithm/hgraph_parameter.h](src/algorithm/hgraph_parameter.h)
- [src/algorithm/inner_index_interface.cpp](src/algorithm/inner_index_interface.cpp)
- [src/algorithm/inner_index_interface.h](src/algorithm/inner_index_interface.h)
- [src/constants.cpp](src/constants.cpp)
- [src/index/index_impl.h](src/index/index_impl.h)
- [src/inner_string_params.h](src/inner_string_params.h)
- [tests/test_hgraph.cpp](tests/test_hgraph.cpp)
- [tests/test_index.cpp](tests/test_index.cpp)
- [tests/test_index.h](tests/test_index.h)

</details>



This section provides comprehensive documentation of VSAG's public C++ API. The API is designed around three core concepts: the `Factory` for index creation, the `Index` interface for all index operations, and the `Dataset` structure for data exchange. All API methods return results wrapped in `tl::expected<T, Error>` for explicit error handling.

For language-specific integration, see [Getting Started](#1.1). For conceptual understanding of the API design, see [Core Concepts](#1.2).

## Purpose and Scope

This API reference covers the public interface exposed in the `include/vsag/` directory. Internal implementation details, index algorithm specifics, and optimization strategies are documented in their respective sections ([Index Algorithms](#2), [Performance Optimizations](#4)).

---

## API Architecture Overview

The VSAG API follows a layered architecture where the public `Index` interface delegates to concrete implementations through the `IndexImpl<T>` adapter pattern.

```mermaid
graph TB
    subgraph "Public API Layer (include/vsag/)"
        Factory["vsag::Factory<br/>Static CreateIndex()"]
        Index["vsag::Index<br/>Pure Virtual Interface"]
        Dataset["vsag::Dataset<br/>Data Container"]
        Error["vsag::Error<br/>Error Information"]
    end
    
    subgraph "Adapter Layer (src/index/)"
        IndexImpl["IndexImpl&lt;T&gt;<br/>Template Adapter<br/>Error Handling<br/>Validation"]
    end
    
    subgraph "Implementation Layer (src/algorithm/)"
        HGraph["HGraph"]
        HNSW["HNSW"]
        DiskANN["DiskANN"]
        IVF["IVF"]
        Others["Pyramid, SINDI,<br/>BruteForce"]
    end
    
    User["User Code"]
    
    User -->|"CreateIndex()"| Factory
    Factory -->|"creates"| Index
    Index -.->|"wraps"| IndexImpl
    IndexImpl -.->|"delegates to"| HGraph
    IndexImpl -.->|"delegates to"| HNSW
    IndexImpl -.->|"delegates to"| DiskANN
    IndexImpl -.->|"delegates to"| IVF
    IndexImpl -.->|"delegates to"| Others
    
    User -->|"Build/Search with"| Dataset
    Index -->|"returns<br/>tl::expected"| Error
```

**Sources**: [include/vsag/index.h:59-673](), [src/index/index_impl.h:29-50](), [src/algorithm/inner_index_interface.h:39-62]()

---

## Public API Components

### Factory Pattern

The `Factory` class provides static methods to create index instances from JSON parameter strings.

| Method | Signature | Purpose |
|--------|-----------|---------|
| `CreateIndex` | `static tl::expected<IndexPtr, Error> CreateIndex(const std::string& name, const std::string& parameters)` | Create index by type name and JSON config |

Supported index type names: `"hgraph"`, `"hnsw"`, `"diskann"`, `"fresh_hnsw"`, `"ivf"`, `"pyramid"`, `"sindi"`, `"brute_force"`

**Sources**: [include/vsag/index.h:59](), [src/algorithm/hgraph.cpp:45-58]()

---

### Index Interface Hierarchy

```mermaid
graph LR
    Index["vsag::Index<br/>(Pure Virtual)"]
    IndexImpl["IndexImpl&lt;T&gt;<br/>(Template)"]
    InnerIndexInterface["InnerIndexInterface<br/>(Base Class)"]
    HGraph["HGraph<br/>(Concrete)"]
    HNSW["HNSW<br/>(Concrete)"]
    
    Index -.->|"implemented by"| IndexImpl
    IndexImpl -.->|"wraps"| InnerIndexInterface
    InnerIndexInterface -->|"inherited by"| HGraph
    InnerIndexInterface -->|"inherited by"| HNSW
    
    IndexImpl -.->|"handles<br/>validation"| Validation["Empty Dataset Check<br/>Immutable Check<br/>Exception to Error"]
```

**Sources**: [include/vsag/index.h:59](), [src/index/index_impl.h:30-49](), [src/algorithm/inner_index_interface.h:62-70]()

---

### Error Handling Pattern

VSAG uses `tl::expected<T, Error>` for explicit error handling without exceptions:

```mermaid
graph TB
    Call["API Method Call"]
    Expected["tl::expected&lt;T, Error&gt;"]
    HasValue{"has_value()?"}
    Success["T value()"]
    Failure["Error error()"]
    
    Call --> Expected
    Expected --> HasValue
    HasValue -->|"true"| Success
    HasValue -->|"false"| Failure
    
    Failure --> ErrorType["error().type<br/>ErrorType enum"]
    Failure --> ErrorMsg["error().message<br/>std::string"]
```

| Error Type | Cause |
|------------|-------|
| `INVALID_ARGUMENT` | Invalid parameters or data |
| `NO_ENOUGH_MEMORY` | Memory allocation failure |
| `UNSUPPORTED_INDEX_OPERATION` | Operation not supported by index type |
| `READ_ERROR` / `WRITE_ERROR` | I/O operation failure |
| `INTERNAL_ERROR` | Unexpected internal condition |

**Sources**: [include/vsag/index.h:69-73](), [src/index/index_impl.h:51-64](), [include/vsag/errors.h]()

---

## Core Operation Categories

### Build Operations

Methods for constructing and populating indexes:

```mermaid
graph LR
    Build["Build(dataset)"]
    Train["Train(dataset)"]
    Add["Add(dataset)"]
    ContinueBuild["ContinueBuild(dataset, checkpoint)"]
    
    Empty["Empty Index"]
    Trained["Trained Model"]
    Populated["Populated Index"]
    
    Empty -->|"Train()"| Trained
    Empty -->|"Build()"| Populated
    Trained -->|"Add()"| Populated
    Populated -->|"Add()"| Populated
    Empty -->|"ContinueBuild()"| Populated
    
    Build -.->|"returns"| FailedIDs["vector&lt;int64_t&gt;<br/>Failed IDs"]
    ContinueBuild -.->|"returns"| Checkpoint["Checkpoint<br/>Intermediate Data"]
```

**Sources**: [include/vsag/index.h:69-118](), [src/index/index_impl.h:72-139]()

---

### Search Operations

Methods for querying the index:

```mermaid
graph TB
    subgraph "Search Methods"
        KnnSearch["KnnSearch(query, k, params)"]
        RangeSearch["RangeSearch(query, radius, params)"]
        SearchWithRequest["SearchWithRequest(request)"]
    end
    
    subgraph "Filtering Options"
        NoFilter["No Filter"]
        Bitset["BitsetPtr<br/>ID-based Blacklist"]
        Function["std::function&lt;bool(int64_t)&gt;<br/>Custom Filter"]
        FilterObj["FilterPtr<br/>Filter Interface"]
        Iterator["IteratorContext<br/>Multi-stage Filtering"]
    end
    
    KnnSearch --> NoFilter
    KnnSearch --> Bitset
    KnnSearch --> Function
    KnnSearch --> FilterObj
    KnnSearch --> Iterator
    
    RangeSearch --> NoFilter
    RangeSearch --> Bitset
    RangeSearch --> Function
    RangeSearch --> FilterObj
    
    Result["DatasetPtr<br/>IDs + Distances"]
    
    KnnSearch --> Result
    RangeSearch --> Result
    SearchWithRequest --> Result
```

**Sources**: [include/vsag/index.h:197-348](), [src/index/index_impl.h:251-381](), [tests/test_index.cpp:404-442]()

---

### Update Operations

Methods for modifying existing data:

| Method | Signature | Purpose | Thread-Safety |
|--------|-----------|---------|---------------|
| `UpdateId` | `tl::expected<bool, Error> UpdateId(int64_t old_id, int64_t new_id)` | Change vector ID | SUPPORT_UPDATE_ID_CONCURRENT |
| `UpdateVector` | `tl::expected<bool, Error> UpdateVector(int64_t id, const DatasetPtr& new_base, bool force_update)` | Replace vector data | SUPPORT_UPDATE_VECTOR_CONCURRENT |
| `UpdateAttribute` | `tl::expected<void, Error> UpdateAttribute(int64_t id, const AttributeSet& new_attrs)` | Update attributes | Index-specific |
| `UpdateExtraInfo` | `tl::expected<bool, Error> UpdateExtraInfo(const DatasetPtr& new_base)` | Update extra info | SUPPORT_UPDATE_EXTRA_INFO_CONCURRENT |
| `Remove` | `tl::expected<bool, Error> Remove(int64_t id)` | Delete vector | SUPPORT_DELETE_BY_ID |

**Sources**: [include/vsag/index.h:127-186](), [tests/test_index.cpp:91-285]()

---

### Serialization Operations

Methods for persistence:

```mermaid
graph LR
    subgraph "Serialization"
        SerializeBinarySet["Serialize()<br/>→ BinarySet"]
        SerializeStream["Serialize(ostream)"]
        SerializeFunc["Serialize(write_func)"]
    end
    
    subgraph "Deserialization"
        DeserializeBinarySet["Deserialize(BinarySet)"]
        DeserializeStream["Deserialize(istream)"]
        DeserializeReaderSet["Deserialize(ReaderSet)"]
    end
    
    Index["Index Instance"]
    Storage["Persistent Storage"]
    
    Index --> SerializeBinarySet
    Index --> SerializeStream
    Index --> SerializeFunc
    
    SerializeBinarySet --> Storage
    SerializeStream --> Storage
    SerializeFunc --> Storage
    
    Storage --> DeserializeBinarySet
    Storage --> DeserializeStream
    Storage --> DeserializeReaderSet
    
    DeserializeBinarySet --> Index
    DeserializeStream --> Index
    DeserializeReaderSet --> Index
```

**Sources**: [include/vsag/index.h:423-469](), [src/index/index_impl.h:389-402](), [src/algorithm/hgraph.cpp:776-908]()

---

## Dataset Structure

The `Dataset` class is VSAG's primary data container, using a builder pattern for construction:

```mermaid
graph TB
    Dataset["vsag::Dataset"]
    
    subgraph "Vector Data"
        Float32["Float32Vectors()<br/>float*"]
        Int8["Int8Vectors()<br/>int8_t*"]
        Sparse["SparseVectors()<br/>SparseVector*"]
    end
    
    subgraph "Metadata"
        IDs["Ids()<br/>int64_t*"]
        Distances["Distances()<br/>float*"]
        Dim["Dim()<br/>int64_t"]
        NumElements["NumElements()<br/>int64_t"]
    end
    
    subgraph "Optional Data"
        ExtraInfos["ExtraInfos()<br/>char*"]
        Attributes["AttributeSets()<br/>AttributeSet*"]
        Paths["Paths()<br/>int64_t*"]
        Statistics["Statistics()<br/>std::string"]
    end
    
    Dataset --> Float32
    Dataset --> Int8
    Dataset --> Sparse
    Dataset --> IDs
    Dataset --> Distances
    Dataset --> Dim
    Dataset --> NumElements
    Dataset --> ExtraInfos
    Dataset --> Attributes
    Dataset --> Paths
    Dataset --> Statistics
```

**Builder pattern example from code:**
```cpp
auto dataset = vsag::Dataset::Make();
dataset->NumElements(1000)
       ->Dim(128)
       ->Float32Vectors(vectors)
       ->Ids(ids)
       ->Owner(false);  // No memory management by Dataset
```

**Sources**: [include/vsag/dataset.h](), [tests/test_index.cpp:43-54](), [src/dataset_impl.h]()

---

## Feature Detection

Indexes expose capabilities through the `IndexFeature` enum:

```mermaid
graph TB
    CheckFeature["CheckFeature(feature)<br/>→ bool"]
    
    subgraph "Core Features"
        Build["SUPPORT_BUILD"]
        AddEmpty["SUPPORT_ADD_FROM_EMPTY"]
        AddAfter["SUPPORT_ADD_AFTER_BUILD"]
        KnnSearch["SUPPORT_KNN_SEARCH"]
        RangeSearch["SUPPORT_RANGE_SEARCH"]
    end
    
    subgraph "Filter Features"
        IDFilter["SUPPORT_KNN_SEARCH_WITH_ID_FILTER"]
        ExFilter["SUPPORT_KNN_SEARCH_WITH_EX_FILTER"]
        IterFilter["SUPPORT_KNN_ITERATOR_FILTER_SEARCH"]
    end
    
    subgraph "Update Features"
        UpdateID["SUPPORT_UPDATE_ID_CONCURRENT"]
        UpdateVec["SUPPORT_UPDATE_VECTOR_CONCURRENT"]
        Delete["SUPPORT_DELETE_BY_ID"]
    end
    
    subgraph "Utility Features"
        CalcDist["SUPPORT_CAL_DISTANCE_BY_ID"]
        CheckID["SUPPORT_CHECK_ID_EXIST"]
        EstimateMem["SUPPORT_ESTIMATE_MEMORY"]
        Merge["SUPPORT_MERGE_INDEX"]
    end
    
    CheckFeature --> Build
    CheckFeature --> AddEmpty
    CheckFeature --> AddAfter
    CheckFeature --> KnnSearch
    CheckFeature --> RangeSearch
    CheckFeature --> IDFilter
    CheckFeature --> ExFilter
    CheckFeature --> IterFilter
    CheckFeature --> UpdateID
    CheckFeature --> UpdateVec
    CheckFeature --> Delete
    CheckFeature --> CalcDist
    CheckFeature --> CheckID
    CheckFeature --> EstimateMem
    CheckFeature --> Merge
```

**Sources**: [include/vsag/index_features.h:20-84](), [src/index/index_impl.h:111-114](), [tests/test_index.cpp:60-61]()

---

## Memory Management

The API provides control over memory ownership and allocation:

```mermaid
graph TB
    subgraph "Dataset Memory"
        Owner["Dataset::Owner(bool, Allocator*)"]
        NoOwner["owner=false<br/>User Manages Memory"]
        WithOwner["owner=true<br/>Dataset Manages Memory"]
        
        Owner --> NoOwner
        Owner --> WithOwner
        WithOwner --> Allocator["Uses Provided<br/>Allocator"]
    end
    
    subgraph "Search Memory"
        SearchParam["SearchParam"]
        SearchAllocator["search_param.allocator"]
        DefaultAlloc["nullptr → Default"]
        CustomAlloc["Custom Allocator"]
        
        SearchParam --> SearchAllocator
        SearchAllocator --> DefaultAlloc
        SearchAllocator --> CustomAlloc
    end
    
    subgraph "Index Memory"
        EstimateMemory["EstimateMemory(num_elements)"]
        GetMemoryUsage["GetMemoryUsage()"]
        GetMemoryDetail["GetMemoryUsageDetail()"]
    end
```

**Sources**: [include/vsag/dataset.h](), [include/vsag/search_param.h](), [tests/test_index.cpp:659-738](), [src/algorithm/hgraph.cpp:432-479]()

---

## Index Lifecycle

The typical lifecycle of an index instance:

```mermaid
stateDiagram-v2
    [*] --> Created: Factory::CreateIndex()
    
    Created --> Trained: Train(dataset)
    Created --> Built: Build(dataset)
    Trained --> Built: Add(dataset)
    
    Built --> Querying: KnnSearch/RangeSearch
    Querying --> Querying
    
    Built --> Updated: Add/Remove/Update
    Updated --> Built
    Updated --> Querying
    
    Built --> Serialized: Serialize()
    Serialized --> Built: Deserialize()
    
    Built --> Immutable: SetImmutable()
    Immutable --> Querying
    
    Built --> Cloned: Clone()
    Cloned --> Built
    
    Built --> Merged: Merge()
    Merged --> Built
    
    note right of Immutable
        No further modifications
        allowed after SetImmutable()
    end note
    
    note right of Cloned
        Creates independent copy
        with optional new Allocator
    end note
```

**Sources**: [include/vsag/index.h:69-490](), [src/index/index_impl.h:72-460](), [tests/test_index.cpp:57-324]()

---

## Thread Safety

VSAG provides index-specific thread safety guarantees:

| Operation Category | Support Feature | Thread Safety |
|-------------------|----------------|---------------|
| Concurrent Reads | `SUPPORT_SEARCH_CONCURRENT` | Multiple threads can search simultaneously |
| Concurrent Writes | `SUPPORT_ADD_CONCURRENT` | Multiple threads can add simultaneously |
| Read + Write | `SUPPORT_ADD_SEARCH_CONCURRENT` | Add and search can happen concurrently |
| Update ID | `SUPPORT_UPDATE_ID_CONCURRENT` | ID updates are thread-safe |
| Update Vector | `SUPPORT_UPDATE_VECTOR_CONCURRENT` | Vector updates are thread-safe |
| Delete | `SUPPORT_DELETE_CONCURRENT` | Deletions are thread-safe |
| Mixed Operations | `SUPPORT_ADD_SEARCH_DELETE_CONCURRENT` | All operations can be concurrent |

Check feature support before assuming thread safety: `index->CheckFeature(SUPPORT_ADD_SEARCH_CONCURRENT)`

**Sources**: [include/vsag/index_features.h:52-62](), [tests/test_index.cpp:211-249](), [src/algorithm/hgraph.h:357-359]()

---

## Parameter System

Index behavior is configured via JSON parameters passed as strings:

```mermaid
graph TB
    JSONString["JSON Parameter String"]
    
    subgraph "Common Parameters"
        dtype["dtype: float32/int8/sparse"]
        metric["metric_type: l2/ip/cosine"]
        dim["dim: vector dimension"]
        extra["extra_info_size: bytes"]
    end
    
    subgraph "Index-Specific"
        IndexParam["index_param: {...}"]
        HGraphParam["HGraphParameter"]
        HNSWParam["HnswParameters"]
        DiskANNParam["DiskannParameters"]
    end
    
    subgraph "Search Parameters"
        SearchString["JSON Search String"]
        EfSearch["ef_search"]
        Factor["factor"]
        UseReorder["use_reorder"]
    end
    
    JSONString --> dtype
    JSONString --> metric
    JSONString --> dim
    JSONString --> extra
    JSONString --> IndexParam
    
    IndexParam --> HGraphParam
    IndexParam --> HNSWParam
    IndexParam --> DiskANNParam
    
    SearchString --> EfSearch
    SearchString --> Factor
    SearchString --> UseReorder
```

**Sources**: [tests/test_hgraph.cpp:136-250](), [src/algorithm/hgraph_parameter.h](), [include/vsag/constants.h]()

---

## Detailed API Documentation

For comprehensive details on specific API components, see:

- **[Factory and Index Creation](#6.1)**: `Factory::CreateIndex()`, index type strings, parameter JSON formats
- **[Index Operations](#6.2)**: Build, Add, Search, Update, Remove, Serialize/Deserialize methods
- **[Dataset and Data Types](#6.3)**: Dataset structure, vector types, metadata fields, builder pattern
- **[Parameters and Configuration](#6.4)**: Parameter classes, JSON schemas, constants, compatibility checking

**Sources**: Table of contents from prompt, [include/vsag/index.h:1-673](), [src/index/index_impl.h:1-460]()

---

# Page: Factory and Index Creation

# Factory and Index Creation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/vsag/constants.h](include/vsag/constants.h)
- [include/vsag/index.h](include/vsag/index.h)
- [include/vsag/index_features.h](include/vsag/index_features.h)
- [src/algorithm/hgraph.cpp](src/algorithm/hgraph.cpp)
- [src/algorithm/hgraph.h](src/algorithm/hgraph.h)
- [src/algorithm/hgraph_parameter.cpp](src/algorithm/hgraph_parameter.cpp)
- [src/algorithm/hgraph_parameter.h](src/algorithm/hgraph_parameter.h)
- [src/algorithm/inner_index_interface.cpp](src/algorithm/inner_index_interface.cpp)
- [src/algorithm/inner_index_interface.h](src/algorithm/inner_index_interface.h)
- [src/constants.cpp](src/constants.cpp)
- [src/index/index_impl.h](src/index/index_impl.h)
- [src/inner_string_params.h](src/inner_string_params.h)
- [tests/test_hgraph.cpp](tests/test_hgraph.cpp)
- [tests/test_index.cpp](tests/test_index.cpp)
- [tests/test_index.h](tests/test_index.h)

</details>



## Purpose and Scope

This page documents the index creation process in vsag, focusing on `Factory::CreateIndex` and the `CheckAndMappingExternalParam` pattern that transforms user-facing JSON parameters into internal index structures. This page covers the construction phase only; for information about index operations (Build, Add, Search), see [Index Operations](#6.2). For parameter reference documentation, see [Parameters and Configuration](#6.4).

---

## Factory Method Overview

The vsag library uses a factory pattern to create index instances. The primary entry point is `Factory::CreateIndex`, which accepts an index name and JSON configuration string:

```cpp
tl::expected<IndexPtr, Error> Factory::CreateIndex(
    const std::string& name,
    const std::string& parameters
);
```

**Supported Index Types:**
- `"hgraph"` - Hierarchical graph index (most feature-rich)
- `"hnsw"` - Hierarchical NSW index
- `"ivf"` - Inverted file index
- `"pyramid"` - Hierarchical tree index
- `"sindi"` - Sparse vector index
- `"brute_force"` - Exact search baseline

The factory returns an `IndexPtr` (shared pointer to `Index` interface), which provides a uniform API regardless of the underlying implementation.

**Sources:** [include/vsag/constants.h:19-31](), [src/constants.cpp:21-31](), [tests/test_index.h:48-55]()

---

## Three-Tier Index Architecture

```mermaid
graph TB
    User["User Code"]
    Factory["Factory::CreateIndex()"]
    
    subgraph "Public API Layer"
        Index["Index Interface<br/>(vsag::Index)"]
    end
    
    subgraph "Adapter Layer"
        IndexImpl["IndexImpl&lt;T&gt;<br/>Template Adapter"]
    end
    
    subgraph "Implementation Layer"
        InnerIndex["InnerIndexInterface<br/>(e.g., HGraph, HNSW)"]
    end
    
    User -->|"name, JSON params"| Factory
    Factory -->|"creates"| Index
    Index -.->|"wraps"| IndexImpl
    IndexImpl -->|"wraps"| InnerIndex
    
    IndexImpl -->|"calls CheckAndMappingExternalParam"| InnerIndex
    IndexImpl -->|"calls InitFeatures"| InnerIndex
```

**Architecture Layers:**

1. **Public API Layer (`Index`)**: User-facing interface with standardized methods
2. **Adapter Layer (`IndexImpl<T>`)**: Template class that wraps inner implementations and handles error conversion
3. **Implementation Layer (`InnerIndexInterface`)**: Concrete index algorithms (HGraph, HNSW, etc.)

The adapter pattern allows different index types to share common code for error handling, feature checking, and API standardization while maintaining type safety through templates.

**Sources:** [src/index/index_impl.h:29-45](), [include/vsag/index.h:37-59](), [src/algorithm/inner_index_interface.h:39-68]()

---

## Parameter Mapping System

### External vs Internal Parameters

vsag uses a two-level parameter system:

- **External Parameters**: User-facing keys defined in `vsag::constants` (e.g., `HGRAPH_BASE_QUANTIZATION_TYPE`)
- **Internal Parameters**: Implementation keys in `inner_string_params.h` (e.g., nested JSON structure)

This separation provides API stability while allowing internal restructuring.

**Sources:** [include/vsag/constants.h:153-184](), [src/inner_string_params.h:24-167]()

### CheckAndMappingExternalParam Pattern

Each index type implements a static method that maps external parameters to internal structures:

```cpp
static ParamPtr CheckAndMappingExternalParam(
    const JsonType& external_param,
    const IndexCommonParam& common_param
);
```

This method:
1. Validates external parameters
2. Maps flat external keys to nested internal JSON structure using `ConstParamMap`
3. Constructs internal parameter objects (e.g., `HGraphParameter`)
4. Returns a `ParamPtr` for index construction

**Sources:** [src/algorithm/hgraph.h:50-52](), [src/index/index_impl.h:24-39]()

### ConstParamMap Pattern

```mermaid
graph LR
    subgraph "External JSON"
        E1["HGRAPH_BASE_QUANTIZATION_TYPE:<br/>sq8"]
        E2["HGRAPH_GRAPH_MAX_DEGREE:<br/>96"]
        E3["HGRAPH_USE_REORDER:<br/>true"]
    end
    
    subgraph "ConstParamMap"
        M["Mapping Rules<br/>(external → internal path)"]
    end
    
    subgraph "Internal JSON"
        I1["base_codes ➜<br/>quantization_params ➜<br/>type: sq8"]
        I2["graph ➜<br/>max_degree: 96"]
        I3["use_reorder: true"]
    end
    
    E1 --> M
    E2 --> M
    E3 --> M
    M --> I1
    M --> I2
    M --> I3
```

The `ConstParamMap` is a mapping table where keys are external parameter names and values are nested JSON paths:

```cpp
static const ConstParamMap external_mapping = {
    {
        HGRAPH_BASE_QUANTIZATION_TYPE,  // External key
        {
            BASE_CODES_KEY,              // Internal path: base_codes
            QUANTIZATION_PARAMS_KEY,     //                -> quantization_params
            TYPE_KEY,                    //                -> type
        },
    },
    {
        HGRAPH_GRAPH_MAX_DEGREE,
        {
            GRAPH_KEY,                   // graph
            GRAPH_PARAM_MAX_DEGREE_KEY,  // -> max_degree
        },
    },
    // ... more mappings
};
```

**Sources:** [src/algorithm/hgraph.cpp:134-415](), [src/inner_string_params.h:174-254]()

---

## Index Construction Flow

```mermaid
sequenceDiagram
    participant User
    participant Factory
    participant IndexImpl
    participant HGraph
    participant HGraphParameter
    
    User->>Factory: CreateIndex("hgraph", json_str)
    Factory->>Factory: Parse JSON
    Factory->>Factory: Create IndexCommonParam
    
    Factory->>HGraph: CheckAndMappingExternalParam()
    HGraph->>HGraph: map_hgraph_param()
    Note over HGraph: Apply ConstParamMap<br/>to transform parameters
    HGraph->>HGraph: Create param template JSON
    HGraph->>HGraph: mapping_external_param_to_inner()
    
    HGraph->>HGraphParameter: new HGraphParameter(inner_json)
    HGraphParameter->>HGraphParameter: FromJson(inner_json)
    Note over HGraphParameter: Parse graph params<br/>Parse codes params<br/>Parse ODescent params
    HGraphParameter-->>HGraph: return ParamPtr
    
    HGraph-->>Factory: return ParamPtr
    Factory->>IndexImpl: new IndexImpl<HGraph>(param, common_param)
    IndexImpl->>HGraph: new HGraph(param, common_param)
    
    HGraph->>HGraph: Initialize components:<br/>- basic_flatten_codes_<br/>- bottom_graph_<br/>- route_graphs_<br/>- label_table_
    
    IndexImpl->>HGraph: InitFeatures()
    HGraph->>HGraph: Register supported features
    
    IndexImpl-->>Factory: return IndexPtr
    Factory-->>User: return Index
```

**Key Steps:**

1. **Parse External JSON**: Factory parses user-provided JSON string
2. **Create Common Parameters**: Extract dimension, metric type, data type, allocator
3. **Map Parameters**: Call `CheckAndMappingExternalParam` to transform external → internal
4. **Create Parameter Object**: Instantiate typed parameter class (e.g., `HGraphParameter`)
5. **Construct Index**: Create `IndexImpl<T>` wrapper with inner index instance
6. **Initialize Components**: Inner index creates data structures (graphs, quantizers, label tables)
7. **Register Features**: Call `InitFeatures()` to populate feature flags

**Sources:** [src/algorithm/hgraph.cpp:45-103](), [src/algorithm/hgraph.cpp:133-505](), [src/index/index_impl.h:35-45]()

---

## HGraph Parameter Mapping Example

### External Parameter JSON (User-Facing)

```json
{
    "dtype": "float32",
    "metric_type": "l2",
    "dim": 128,
    "index_param": {
        "base_quantization_type": "sq8",
        "max_degree": 96,
        "ef_construction": 400,
        "use_reorder": true,
        "precise_quantization_type": "fp32"
    }
}
```

### Internal JSON Structure (After Mapping)

```json
{
    "type": "hgraph",
    "use_reorder": true,
    "graph": {
        "io_params": {
            "type": "block_memory_io"
        },
        "graph_type": "nsw",
        "max_degree": 96
    },
    "base_codes": {
        "io_params": {
            "type": "block_memory_io"
        },
        "codes_type": "flatten",
        "quantization_params": {
            "type": "sq8"
        }
    },
    "precise_codes": {
        "io_params": {
            "type": "block_memory_io"
        },
        "codes_type": "flatten",
        "quantization_params": {
            "type": "fp32"
        }
    },
    "ef_construction": 400
}
```

### Parameter Object Hierarchy

```mermaid
graph TB
    HGraphParam["HGraphParameter"]
    
    subgraph "Component Parameters"
        BaseCodesParam["base_codes_param<br/>(FlattenInterfaceParameter)"]
        PreciseCodesParam["precise_codes_param<br/>(FlattenInterfaceParameter)"]
        BottomGraphParam["bottom_graph_param<br/>(GraphInterfaceParameter)"]
        HierarchicalGraphParam["hierarchical_graph_param<br/>(SparseGraphDatacellParameter)"]
        ODescentParam["odescent_param<br/>(ODescentParameter, optional)"]
    end
    
    subgraph "Nested Parameters"
        QuantParam1["QuantizationParam<br/>(SQ8)"]
        IOParam1["IOParam<br/>(MemoryBlockIO)"]
        
        QuantParam2["QuantizationParam<br/>(FP32)"]
        IOParam2["IOParam<br/>(MemoryBlockIO)"]
    end
    
    HGraphParam --> BaseCodesParam
    HGraphParam --> PreciseCodesParam
    HGraphParam --> BottomGraphParam
    HGraphParam --> HierarchicalGraphParam
    HGraphParam --> ODescentParam
    
    BaseCodesParam --> QuantParam1
    BaseCodesParam --> IOParam1
    
    PreciseCodesParam --> QuantParam2
    PreciseCodesParam --> IOParam2
```

The parameter mapping creates a hierarchical parameter structure where:
- **Top-level**: `HGraphParameter` holds index-wide settings
- **Component-level**: Specialized parameter objects for graphs, quantization, I/O
- **Nested-level**: Configuration for specific implementations (SQ8, FP32, etc.)

**Sources:** [src/algorithm/hgraph_parameter.h:32-69](), [src/algorithm/hgraph_parameter.cpp:30-127](), [src/algorithm/hgraph.cpp:416-505]()

---

## Parameter Classes

### InnerIndexParameter (Base Class)

All index parameter classes inherit from `InnerIndexParameter`:

| Field | Type | Purpose |
|-------|------|---------|
| `use_reorder` | `bool` | Enable high-precision reordering |
| `use_attribute_filter` | `bool` | Enable attribute-based filtering |
| `build_thread_count` | `uint64_t` | Number of threads for index construction |
| `extra_info_param` | `ExtraInfoDataCellParameterPtr` | Configuration for extra info storage |
| `attr_inverted_interface_param` | `AttributeInvertedInterfaceParamPtr` | Configuration for attribute index |

**Sources:** [src/algorithm/inner_index_parameter.h:25-50]()

### HGraphParameter (Concrete Class)

Extends `InnerIndexParameter` with HGraph-specific settings:

| Field | Type | Purpose |
|-------|------|---------|
| `base_codes_param` | `FlattenInterfaceParamPtr` | Base quantization configuration (SQ8, PQ, etc.) |
| `precise_codes_param` | `FlattenInterfaceParamPtr` | Reorder quantization (usually FP32) |
| `bottom_graph_param` | `GraphInterfaceParamPtr` | Bottom graph layer configuration |
| `hierarchical_graph_param` | `SparseGraphDatacellParamPtr` | Route graph layers configuration |
| `odescent_param` | `ODescentParameterPtr` | ODescent builder settings (if graph_type="odescent") |
| `graph_type` | `std::string` | "nsw" or "odescent" |
| `use_elp_optimizer` | `bool` | Enable entry-level pruning |
| `ignore_reorder` | `bool` | Skip reorder during search |
| `build_by_base` | `bool` | Build graph using base quantization |
| `ef_construction` | `uint64_t` | Beam width during construction |
| `alpha` | `float` | Graph pruning parameter |
| `support_duplicate` | `bool` | Allow duplicate IDs |
| `support_tombstone` | `bool` | Enable tombstone deletion |

**Sources:** [src/algorithm/hgraph_parameter.h:32-69](), [src/algorithm/hgraph_parameter.cpp:38-127]()

---

## Component Initialization

### Index Construction Sequence

After parameter mapping, the index constructor initializes internal components:

```mermaid
graph TD
    Constructor["HGraph Constructor"]
    
    Constructor --> LabelTable["Create LabelTable<br/>(ID mapping)"]
    Constructor --> NeighborsMutex["Create PointsMutex<br/>(concurrency control)"]
    Constructor --> BasicCodes["Create basic_flatten_codes_<br/>(FlattenInterface::MakeInstance)"]
    Constructor --> HighPreciseCodes["Create high_precise_codes_<br/>(if use_reorder)"]
    Constructor --> Searcher["Create BasicSearcher"]
    Constructor --> BottomGraph["Create bottom_graph_<br/>(GraphInterface::MakeInstance)"]
    Constructor --> ParallelSearcher["Create ParallelSearcher"]
    Constructor --> Optimizer["Create Optimizer<br/>(if use_elp_optimizer)"]
    Constructor --> RawVector["Check and init raw_vector_<br/>(if needed)"]
    Constructor --> Resize["Resize to initial capacity"]
    
    BasicCodes -.->|"calls"| QuantizerFactory["Quantizer Factory<br/>(SQ8, PQ, RaBitQ, etc.)"]
    BottomGraph -.->|"calls"| GraphFactory["Graph Factory<br/>(Flat, Compressed)"]
```

### Key Component Factories

| Component | Factory Method | Purpose |
|-----------|---------------|---------|
| `basic_flatten_codes_` | `FlattenInterface::MakeInstance()` | Creates quantizer for base vectors (SQ8, PQ, etc.) |
| `high_precise_codes_` | `FlattenInterface::MakeInstance()` | Creates high-precision storage for reordering |
| `bottom_graph_` | `GraphInterface::MakeInstance()` | Creates main navigation graph |
| `route_graphs_` | `generate_one_route_graph()` | Creates hierarchical routing layers |
| `searcher_` | `std::make_shared<BasicSearcher>()` | Creates single-threaded searcher |
| `parallel_searcher_` | `std::make_shared<ParallelSearcher>()` | Creates multi-threaded searcher |

Each factory method internally:
1. Validates parameters
2. Selects appropriate implementation based on configuration
3. Allocates memory using provided allocator
4. Returns shared pointer to interface

**Sources:** [src/algorithm/hgraph.cpp:45-103](), [src/datacell/flatten_interface.cpp:30-80](), [src/datacell/graph_interface.cpp:25-60]()

---

## Feature Initialization

After construction, `InitFeatures()` registers supported index capabilities:

```cpp
void HGraph::InitFeatures() {
    this->index_feature_list_->SetFeature(SUPPORT_BUILD);
    this->index_feature_list_->SetFeature(SUPPORT_ADD_FROM_EMPTY);
    this->index_feature_list_->SetFeature(SUPPORT_ADD_AFTER_BUILD);
    this->index_feature_list_->SetFeature(SUPPORT_KNN_SEARCH);
    this->index_feature_list_->SetFeature(SUPPORT_RANGE_SEARCH);
    this->index_feature_list_->SetFeature(SUPPORT_SERIALIZE_FILE);
    this->index_feature_list_->SetFeature(SUPPORT_DESERIALIZE_FILE);
    // ... more features
}
```

Features control:
- Which operations are available (Build, Add, Search, Remove)
- Concurrency support (concurrent add, search, delete)
- Serialization formats (file, binary set, reader set)
- Filter support (ID filter, attribute filter, iterator filter)
- Metric types (L2, IP, cosine)

Users can check features via `Index::CheckFeature(IndexFeature)` before calling operations.

**Sources:** [include/vsag/index_features.h:20-86](), [src/algorithm/inner_index_interface.h:237-240]()

---

## Complete Example: Creating an HGraph Index

```cpp
#include <vsag/vsag.h>
#include <vsag/constants.h>

// 1. Define parameters using external keys
std::string build_params = R"(
{
    "dtype": "float32",
    "metric_type": "l2",
    "dim": 128,
    "index_param": {
        "base_quantization_type": "sq8",
        "max_degree": 96,
        "ef_construction": 400,
        "use_reorder": true,
        "precise_quantization_type": "fp32",
        "build_thread_count": 10
    }
}
)";

// 2. Create index via factory
auto index_result = vsag::Factory::CreateIndex(
    vsag::INDEX_HGRAPH,  // Index type
    build_params         // JSON parameters
);

// 3. Check result and get index
if (!index_result.has_value()) {
    std::cerr << "Failed to create index: " 
              << index_result.error().message << std::endl;
    return -1;
}
auto index = index_result.value();

// 4. Verify features are available
assert(index->CheckFeature(vsag::SUPPORT_BUILD));
assert(index->CheckFeature(vsag::SUPPORT_KNN_SEARCH));
assert(index->CheckFeature(vsag::SUPPORT_UPDATE_VECTOR_CONCURRENT));

// 5. Index is ready to use
// See [Index Operations](#6.2) for Build, Add, Search examples
```

### Parameter Flow Summary

```mermaid
graph LR
    UserJSON["User JSON<br/>(external keys)"]
    ConstMap["ConstParamMap<br/>(mapping rules)"]
    InternalJSON["Internal JSON<br/>(nested structure)"]
    HGraphParam["HGraphParameter<br/>(typed object)"]
    HGraphIndex["HGraph<br/>(index instance)"]
    
    UserJSON -->|"map_hgraph_param()"| ConstMap
    ConstMap -->|"mapping_external_param_to_inner()"| InternalJSON
    InternalJSON -->|"FromJson()"| HGraphParam
    HGraphParam -->|"constructor"| HGraphIndex
    
    HGraphIndex -->|"creates"| Components["Components:<br/>- basic_flatten_codes_<br/>- bottom_graph_<br/>- searcher_<br/>- label_table_"]
```

**Sources:** [tests/test_hgraph.cpp:136-250](), [tests/test_index.cpp:48-90](), [src/algorithm/hgraph.cpp:45-103]()

---

## Index-Specific Parameter Mapping

Different index types have their own `CheckAndMappingExternalParam` implementations:

| Index Type | Mapping Function | Parameter Class | Key External Parameters |
|------------|-----------------|-----------------|------------------------|
| HGraph | `HGraph::map_hgraph_param()` | `HGraphParameter` | `HGRAPH_BASE_QUANTIZATION_TYPE`, `HGRAPH_GRAPH_MAX_DEGREE`, `HGRAPH_USE_REORDER` |
| HNSW | `HNSW::map_hnsw_param()` | `HnswParameters` | `HNSW_PARAMETER_M`, `HNSW_PARAMETER_CONSTRUCTION`, `HNSW_PARAMETER_USE_STATIC` |
| IVF | `IVF::map_ivf_param()` | `IVFParameter` | `IVF_BUCKETS_COUNT`, `IVF_BASE_QUANTIZATION_TYPE`, `IVF_USE_REORDER` |
| Pyramid | `Pyramid::map_pyramid_param()` | `PyramidParameters` | `PYRAMID_GRAPH_MAX_DEGREE`, `PYRAMID_NO_BUILD_LEVELS`, `PYRAMID_INDEX_MIN_SIZE` |
| SINDI | `SINDI::map_sindi_param()` | `SINDIParameter` | `SPARSE_WINDOW_SIZE`, `SPARSE_TERM_ID_LIMIT` |

Each mapping function follows the same pattern but applies different transformation rules appropriate for that index type's architecture.

**Sources:** [src/algorithm/hgraph.cpp:133-505](), [include/vsag/constants.h:95-220]()

---

## Error Handling

The factory and parameter mapping process validates inputs and returns errors via `tl::expected`:

```cpp
// Factory validates index name
auto result = vsag::Factory::CreateIndex("invalid_name", params);
if (!result.has_value()) {
    // result.error().type == ErrorType::INVALID_ARGUMENT
    // result.error().message contains details
}

// Parameter mapping validates required fields
auto params_missing_dim = R"({"metric_type": "l2"})";
auto result2 = vsag::Factory::CreateIndex("hgraph", params_missing_dim);
// Returns error: "base.dim must be equal to index.dim"

// Parameter mapping validates value ranges
auto params_invalid_metric = R"({
    "dim": 128, 
    "metric_type": "invalid_metric"
})";
auto result3 = vsag::Factory::CreateIndex("hgraph", params_invalid_metric);
// Returns error: "invalid metric_type"
```

Common validation checks:
- Required fields present (dim, metric_type, base_quantization_type)
- Valid enum values (metric types, quantization types, graph types)
- Reasonable numeric ranges (dim > 0, ef_construction > 0)
- Compatibility between options (e.g., use_reorder requires precise_quantization_type)

**Sources:** [src/algorithm/hgraph.cpp:653-660](), [tests/test_hgraph.cpp:294-431](), [src/index/index_impl.h:51-76]()

---

# Page: Index Operations

# Index Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/vsag/index.h](include/vsag/index.h)
- [include/vsag/index_features.h](include/vsag/index_features.h)
- [src/algorithm/hgraph.cpp](src/algorithm/hgraph.cpp)
- [src/algorithm/hgraph.h](src/algorithm/hgraph.h)
- [src/algorithm/hnswlib/algorithm_interface.h](src/algorithm/hnswlib/algorithm_interface.h)
- [src/algorithm/hnswlib/hnswalg.cpp](src/algorithm/hnswlib/hnswalg.cpp)
- [src/algorithm/hnswlib/hnswalg.h](src/algorithm/hnswlib/hnswalg.h)
- [src/algorithm/hnswlib/hnswalg_static.h](src/algorithm/hnswlib/hnswalg_static.h)
- [src/algorithm/inner_index_interface.cpp](src/algorithm/inner_index_interface.cpp)
- [src/algorithm/inner_index_interface.h](src/algorithm/inner_index_interface.h)
- [src/index/hnsw.cpp](src/index/hnsw.cpp)
- [src/index/hnsw.h](src/index/hnsw.h)
- [src/index/hnsw_test.cpp](src/index/hnsw_test.cpp)
- [src/index/index_impl.h](src/index/index_impl.h)
- [tests/test_hgraph.cpp](tests/test_hgraph.cpp)
- [tests/test_index.cpp](tests/test_index.cpp)
- [tests/test_index.h](tests/test_index.h)
- [tests/test_index_old.cpp](tests/test_index_old.cpp)

</details>



This page documents the operations available on VSAG index instances through the `vsag::Index` interface. It covers the lifecycle of index operations from creation to search, including data modification, serialization, and error handling patterns.

For index creation and parameter configuration, see [Factory and Index Creation](#6.1). For the `Dataset` structure used in operations, see [Dataset and Data Types](#6.3). For parameter formats, see [Parameters and Configuration](#6.4).

---

## Purpose and Scope

The `Index` interface provides the public API for all VSAG index operations. Every operation returns `tl::expected<T, Error>` for robust error handling, allowing callers to check for success before accessing results. This page documents:

- **Build and modification operations**: `Build()`, `Add()`, `Remove()`, `UpdateId()`, `UpdateVector()`
- **Search operations**: `KnnSearch()`, `RangeSearch()`
- **Serialization operations**: `Serialize()`, `Deserialize()`
- **Utility operations**: `CalcDistanceById()`, `GetNumElements()`, `CheckIdExist()`
- **Error handling patterns** and concurrency models

---

## Operation Flow Architecture

### Three-Tier Delegation Pattern

All index operations flow through three architectural layers before reaching the actual algorithm implementation:

```mermaid
graph TB
    User["User Code"]
    Index["vsag::Index<br/>(Public Interface)"]
    IndexImpl["IndexImpl&lt;T&gt;<br/>(Template Wrapper)"]
    InnerIndex["InnerIndexInterface<br/>(Internal Contract)"]
    Concrete["Concrete Implementation<br/>(HGraph, HNSW, etc.)"]
    
    User -->|"Build(dataset)"| Index
    Index -->|"delegates"| IndexImpl
    IndexImpl -->|"validation<br/>error wrapping"| InnerIndex
    InnerIndex -->|"polymorphic call"| Concrete
    
    IndexImpl -->|"CHECK_IMMUTABLE_INDEX<br/>CHECK_NONEMPTY_DATASET"| IndexImpl
    IndexImpl -->|"SAFE_CALL macro"| IndexImpl
    
    Concrete -->|"returns result"| InnerIndex
    InnerIndex -->|"raw result"| IndexImpl
    IndexImpl -->|"tl::expected<T,Error>"| Index
    Index -->|"tl::expected<T,Error>"| User
    
    style Index fill:#e8f5e9
    style IndexImpl fill:#fff3e0
    style Concrete fill:#e3f2fd
```

**Sources**: [src/index/index_impl.h:29-50](), [include/vsag/index.h:59-79](), [src/algorithm/inner_index_interface.h:62-69]()

---

## Build Operations

Build operations construct the index structure from a dataset. Different indexes support different build patterns.

### Build Method

The `Build()` method is the primary way to construct a complete index from a dataset:

```mermaid
sequenceDiagram
    participant User
    participant Index
    participant IndexImpl
    participant HGraph
    participant FlattenCodes
    participant Graph
    participant LabelTable
    
    User->>Index: Build(dataset)
    Index->>IndexImpl: Build(dataset)
    
    IndexImpl->>IndexImpl: CHECK_IMMUTABLE_INDEX
    IndexImpl->>IndexImpl: CHECK_NONEMPTY_DATASET
    
    IndexImpl->>HGraph: Build(dataset)
    
    HGraph->>HGraph: Train(dataset)
    HGraph->>FlattenCodes: Train(vectors, count)
    FlattenCodes-->>HGraph: quantization trained
    
    alt graph_type == NSW
        HGraph->>HGraph: Add(dataset)
        Note over HGraph: Incremental insertion
    else graph_type == ODescent
        HGraph->>HGraph: build_by_odescent(dataset)
        Note over HGraph: Batch construction
    end
    
    HGraph->>FlattenCodes: InsertVector(vectors, inner_id)
    HGraph->>Graph: Build graph structure
    HGraph->>LabelTable: Insert(inner_id, label)
    
    HGraph-->>IndexImpl: vector<failed_ids>
    IndexImpl-->>Index: expected<vector<int64_t>, Error>
    Index-->>User: expected<vector<int64_t>, Error>
```

**Key Characteristics**:
- **Purpose**: Build index from scratch with all vectors at once
- **Requirements**: Index must be empty (`GetNumElements() == 0`)
- **Return Value**: `tl::expected<std::vector<int64_t>, Error>` - IDs that failed to insert
- **Thread Safety**: Not thread-safe with other operations
- **Indexes Supporting**: All indexes support `SUPPORT_BUILD` feature

**Example Flow** (HGraph):
1. **Validation**: Check index is empty and dataset is non-empty [src/algorithm/hgraph.cpp:115-117]()
2. **Training**: Train quantization codebooks if needed [src/algorithm/hgraph.cpp:106-112]()
3. **Insertion**: Either incremental (NSW) or batch (ODescent) [src/algorithm/hgraph.cpp:119-128]()
4. **Graph Building**: Construct connectivity graph [src/algorithm/hgraph.cpp:170-184]()
5. **Post-processing**: Optional ELP optimization [src/algorithm/hgraph.cpp:124-126]()

**Sources**: [include/vsag/index.h:63-70](), [src/index/index_impl.h:84-89](), [src/algorithm/hgraph.cpp:114-128](), [tests/test_index.cpp:56-71]()

### Train Method

Some indexes support separate training before data insertion:

```mermaid
graph LR
    Train["Train(dataset)"]
    Add["Add(partial_data)"]
    
    Train -->|"1. Train quantization"| Step1["Learn codebooks<br/>clustering centroids"]
    Step1 -->|"2. Ready for insertion"| Add
    Add -->|"3. Insert vectors"| Step2["Use trained<br/>quantizers"]
    
    style Train fill:#fff3e0
    style Add fill:#e8f5e9
```

**Usage Pattern**:
- Call `Train(full_dataset)` with representative data
- Call `Add(subset)` repeatedly with batches
- Enables training on more data than can fit in memory at once

**Sources**: [include/vsag/index.h:82-90](), [tests/test_index.cpp:327-361]()

### ContinueBuild Method

Provides incremental building for indexes that don't natively support insertions:

**Return Type**: `tl::expected<Checkpoint, Error>` where `Checkpoint` contains:
- `BinarySet data` - Intermediate state to resume from
- `bool finish` - Whether building is complete

**Sources**: [include/vsag/index.h:92-107](), [src/index/index_impl.h:134-138]()

---

## Modification Operations

Modification operations alter the index contents after initial construction.

### Add Method

Adds new vectors to an existing index:

| Property | Value |
|----------|-------|
| **Signature** | `Add(const DatasetPtr& base)` |
| **Return Type** | `tl::expected<std::vector<int64_t>, Error>` |
| **Failed IDs** | Vector IDs that could not be inserted (duplicates, conflicts) |
| **Feature Check** | `SUPPORT_ADD_FROM_EMPTY` or `SUPPORT_ADD_AFTER_BUILD` |
| **Thread Safety** | Varies by index (HGraph supports concurrent Add) |

**Implementation Pattern** (HGraph):
```mermaid
graph TB
    Start["Add(dataset)"]
    Validate["Validate dimensions<br/>Check features"]
    Train["Train if first add<br/>(total_count == 0)"]
    Process["Process each vector"]
    Tombstone["Check tombstone<br/>recovery"]
    Allocate["Allocate inner_id"]
    Insert["Insert codes<br/>Update graph<br/>Map label"]
    Return["Return failed_ids"]
    
    Start --> Validate
    Validate --> Train
    Train --> Process
    Process --> Tombstone
    Tombstone -->|"recovered"| Process
    Tombstone -->|"new vector"| Allocate
    Allocate --> Insert
    Insert --> Process
    Process --> Return
    
    style Train fill:#fff3e0
    style Insert fill:#e3f2fd
```

**Key Steps**:
1. **Dimension Validation**: Ensure `dataset->GetDim() == index.dim_` [src/algorithm/hgraph.cpp:192-195]()
2. **Auto-Training**: Train quantizers on first add if not built [src/algorithm/hgraph.cpp:199-203]()
3. **Tombstone Recovery**: Try to reuse deleted slots [src/algorithm/hgraph.cpp:228-235]()
4. **Parallel Insertion**: Use thread pool if available [src/algorithm/hgraph.cpp:261-273]()
5. **Graph Connectivity**: Insert into hierarchical graph structure [src/algorithm/hgraph.cpp:216]()

**Sources**: [include/vsag/index.h:109-118](), [src/index/index_impl.h:72-77](), [src/algorithm/hgraph.cpp:188-275](), [tests/test_index.cpp:73-88]()

### Remove Method

Marks a vector as deleted without physically removing it:

| Property | Value |
|----------|-------|
| **Signature** | `Remove(int64_t id)` |
| **Return Type** | `tl::expected<bool, Error>` |
| **Behavior** | Logical deletion (tombstone marking) |
| **Feature Check** | `SUPPORT_DELETE_BY_ID` |
| **Graph Impact** | Edges remain but marked as deleted during search |

**Sources**: [include/vsag/index.h:120-129](), [src/index/index_impl.h:287-291]()

### UpdateId Method

Changes the external ID of an existing vector:

| Property | Value |
|----------|-------|
| **Signature** | `UpdateId(int64_t old_id, int64_t new_id)` |
| **Return Type** | `tl::expected<bool, Error>` |
| **Requirements** | `old_id` must exist, `new_id` must not exist |
| **Feature Check** | `SUPPORT_UPDATE_ID_CONCURRENT` |
| **Atomicity** | Label table update is atomic |

**Test Pattern**:
```mermaid
sequenceDiagram
    participant Test
    participant Index
    participant LabelTable
    
    Test->>Index: KnnSearch(query, k)
    Index-->>Test: result with old_id
    
    Test->>Index: UpdateId(old_id, new_id)
    Index->>LabelTable: Check old_id exists
    Index->>LabelTable: Check new_id doesn't exist
    Index->>LabelTable: Update mapping
    Index-->>Test: true
    
    Test->>Index: CheckIdExist(old_id)
    Index-->>Test: false
    
    Test->>Index: CheckIdExist(new_id)
    Index-->>Test: true
    
    Test->>Index: KnnSearch(query, k)
    Index-->>Test: result with new_id
```

**Sources**: [include/vsag/index.h:131-141](), [src/index/index_impl.h:293-297](), [tests/test_index.cpp:90-171]()

### UpdateVector Method

Updates the vector data for an existing ID:

| Property | Value |
|----------|-------|
| **Signature** | `UpdateVector(int64_t id, const DatasetPtr& new_base, bool force_update)` |
| **Return Type** | `tl::expected<bool, Error>` |
| **force_update** | If false, checks graph connectivity; if true, always updates |
| **Feature Check** | `SUPPORT_UPDATE_VECTOR_CONCURRENT` |
| **Validation** | Computes distance before/after to verify improvement |

**Validation Logic**:
- Computes `before_update_dist = CalcDistanceById(original_vector, id)`
- Updates the vector codes
- Computes `after_update_dist = CalcDistanceById(original_vector, id)`
- Returns `false` if connectivity significantly degrades (unless `force_update=true`)

**Sources**: [include/vsag/index.h:143-154](), [src/index/index_impl.h:299-303](), [tests/test_index.cpp:173-285]()

---

## Search Operations

Search operations retrieve nearest neighbors or vectors within a radius.

### KnnSearch Method

Performs K-nearest neighbor search with multiple overload variants:

```mermaid
graph TB
    KnnSearchAPI["KnnSearch API<br/>Multiple Overloads"]
    
    BitsetOverload["KnnSearch(query, k, params, bitset)"]
    FunctionOverload["KnnSearch(query, k, params, function)"]
    FilterOverload["KnnSearch(query, k, params, FilterPtr)"]
    IteratorOverload["KnnSearch(query, k, params, FilterPtr, ctx, is_last)"]
    ParamOverload["KnnSearch(query, k, SearchParam)"]
    
    KnnSearchAPI --> BitsetOverload
    KnnSearchAPI --> FunctionOverload
    KnnSearchAPI --> FilterOverload
    KnnSearchAPI --> IteratorOverload
    KnnSearchAPI --> ParamOverload
    
    BitsetOverload -->|"converts to"| FilterOverload
    FunctionOverload -->|"converts to"| FilterOverload
    
    FilterOverload --> InternalSearch["Internal Search Logic"]
    IteratorOverload --> IteratorSearch["Iterator Filter Search"]
    ParamOverload --> SearchParam["SearchParam struct"]
    
    InternalSearch --> HierarchicalSearch["Route Graphs<br/>→ Bottom Graph"]
    InternalSearch --> Reorder["Optional Reordering<br/>with precise codes"]
    
    style KnnSearchAPI fill:#e8f5e9
    style FilterOverload fill:#fff3e0
    style InternalSearch fill:#e3f2fd
```

**Common Parameters**:

| Parameter | Type | Description |
|-----------|------|-------------|
| `query` | `DatasetPtr` | Query vector(s), must have `NumElements() == 1` |
| `k` | `int64_t` | Number of nearest neighbors to return |
| `parameters` | `std::string` | JSON string with index-specific search params |
| `filter` | Various | Optional filter to exclude IDs (bitset, function, FilterPtr) |

**Return Type**: `tl::expected<DatasetPtr, Error>` where Dataset contains:
- `ids`: Array of `k` nearest neighbor IDs
- `distances`: Corresponding distances
- `dim`: Equal to `k`
- `num_elements`: Equal to 1

**HGraph Search Flow**:
```mermaid
sequenceDiagram
    participant User
    participant Index
    participant HGraph
    participant RouteGraph
    participant BottomGraph
    participant Reorder
    
    User->>Index: KnnSearch(query, k, params, filter)
    Index->>HGraph: KnnSearch(query, k, params, filter)
    
    HGraph->>HGraph: Parse HGraphSearchParameters
    HGraph->>HGraph: Validate ef_search, k
    
    Note over HGraph: Hierarchical Navigation
    
    loop For each route_graph (top to bottom)
        HGraph->>RouteGraph: Search(ef=1, ep=current_ep)
        RouteGraph-->>HGraph: Single best entry point
    end
    
    HGraph->>BottomGraph: Search(ef=ef_search, ep=final_ep)
    BottomGraph-->>HGraph: Top-ef candidates
    
    opt use_reorder enabled
        HGraph->>Reorder: Reorder(query, precise_codes, candidates, k)
        Reorder-->>HGraph: Refined top-k
    end
    
    HGraph->>HGraph: Map internal IDs to external IDs
    HGraph-->>Index: Dataset(ids, distances)
    Index-->>User: expected<Dataset, Error>
```

**Key Validation Checks** [src/algorithm/hgraph.cpp:309-330]():
- Query dataset contains exactly 1 vector
- Query dimension matches index dimension
- `k > 0`
- `ef_search` in valid range `[1, AMPLIFICATION_FACTOR * k]`

**Empty Index Handling** [src/index/index_impl.h:51-54]():
- Returns empty dataset with `dim=0` if `GetNumElements() == 0`

**Sources**: [include/vsag/index.h:187-235](), [src/index/index_impl.h:250-278](), [src/algorithm/hgraph.cpp:277-429](), [tests/test_index.cpp:403-442]()

### RangeSearch Method

Returns all vectors within a specified distance radius:

| Property | Value |
|----------|-------|
| **Signature** | `RangeSearch(query, radius, parameters, filter, limited_size)` |
| **Return Type** | `tl::expected<DatasetPtr, Error>` |
| **radius** | Maximum distance threshold (metric-dependent) |
| **limited_size** | Optional cap on result count (`-1` for unlimited) |
| **Feature Check** | `SUPPORT_RANGE_SEARCH` or `SUPPORT_RANGE_SEARCH_WITH_ID_FILTER` |

**Validation Requirements** [src/algorithm/hgraph.cpp:542-556]():
- `query->GetNumElements() == 1`
- `radius >= 0`
- `limited_size != 0`

**Search Process** (HGraph):
1. Navigate through route graphs to find entry point [src/algorithm/hgraph.cpp:564-572]()
2. Search bottom graph with radius constraint [src/algorithm/hgraph.cpp:584-589]()
3. Apply optional reordering [src/algorithm/hgraph.cpp:590-592]()
4. Limit results to `limited_size` if specified [src/algorithm/hgraph.cpp:594-598]()

**Sources**: [include/vsag/index.h:237-270](), [src/algorithm/hgraph.cpp:531-619](), [tests/test_index.cpp:444-489]()

---

## Utility Operations

### CalcDistanceById

Computes the distance between a query vector and a vector in the index by ID:

```mermaid
graph LR
    Query["Query Vector"]
    CalcDist["CalcDistanceById(query, id)"]
    Lookup["Lookup internal_id<br/>by external ID"]
    GetCodes["Get vector codes<br/>from storage"]
    Compute["Compute distance<br/>using metric"]
    Return["Return float distance"]
    
    Query --> CalcDist
    CalcDist --> Lookup
    Lookup --> GetCodes
    GetCodes --> Compute
    Compute --> Return
```

**Overloads**:
- `CalcDistanceById(const float* query, int64_t id)` - Raw float pointer
- `CalcDistanceById(const DatasetPtr& query, int64_t id)` - Dataset wrapper

**Return Type**: `tl::expected<float, Error>`

**Feature Check**: `SUPPORT_CAL_DISTANCE_BY_ID`

**Batch Variant**: `CalDistanceById(query, ids[], count)` returns `DatasetPtr` with `count` distances

**Sources**: [include/vsag/index.h:272-297](), [src/index/index_impl.h:91-109](), [tests/test_index.cpp:740-773]()

### GetNumElements

Returns the current number of vectors in the index (excluding deleted):

**Implementation**: `GetNumElements() = total_count - delete_count` [src/algorithm/hgraph.h:109-111]()

**Sources**: [include/vsag/index.h:353-357]()

### CheckIdExist

Checks whether an external ID exists in the index:

**Implementation** (HGraph):
- Looks up ID in `label_table_` [src/impl/label_table.h]()
- Checks if not marked as tombstone

**Return Type**: `bool`

**Feature Check**: `SUPPORT_CHECK_ID_EXIST`

**Sources**: [include/vsag/index.h:394-396](), [tests/test_index.cpp:137-141]()

### GetMinAndMaxId

Returns the minimum and maximum external IDs currently in the index:

**Return Type**: `tl::expected<std::pair<int64_t, int64_t>, Error>`

**Sources**: [include/vsag/index.h:398-400](), [src/algorithm/hgraph.cpp:1147-1165]()

---

## Serialization Operations

Serialization enables saving and loading index state.

### Serialize Methods

Multiple serialization targets are supported:

```mermaid
graph TB
    Index["Index Instance"]
    
    SerializeFile["Serialize(ostream)<br/>to file stream"]
    SerializeBinary["Serialize()<br/>to BinarySet"]
    SerializeFunc["Serialize(write_func)<br/>to callback"]
    
    Index --> SerializeFile
    Index --> SerializeBinary
    Index --> SerializeFunc
    
    SerializeFile --> FileOutput["std::ofstream<br/>or file handle"]
    SerializeBinary --> BinarySet["BinarySet object<br/>in memory"]
    SerializeFunc --> Callback["Custom WriteFuncType<br/>user-defined storage"]
    
    BinarySet --> Binary["Binary struct:<br/>- shared_ptr<int8_t[]> data<br/>- uint64_t size"]
    
    style SerializeBinary fill:#e8f5e9
    style BinarySet fill:#fff3e0
```

**BinarySet Serialization** (Most Common):
```cpp
auto serialize_result = index->Serialize();
if (serialize_result.has_value()) {
    BinarySet bs = serialize_result.value();
    // bs contains serialized index data
}
```

**Return Types**:
- `Serialize()` → `tl::expected<BinarySet, Error>`
- `Serialize(ostream&)` → `tl::expected<void, Error>`
- `Serialize(write_func)` → `tl::expected<void, Error>`

**Serialization Format** (v0.15+):
1. **Label Information**: ID mappings, tombstones [src/algorithm/hgraph.cpp:801]()
2. **Base Codes**: Quantized vectors [src/algorithm/hgraph.cpp:802]()
3. **Bottom Graph**: Level-0 connectivity [src/algorithm/hgraph.cpp:803]()
4. **Precise Codes**: Optional reordering codes [src/algorithm/hgraph.cpp:804-806]()
5. **Route Graphs**: Hierarchical navigation layers [src/algorithm/hgraph.cpp:807-809]()
6. **Extra Info**: Optional metadata [src/algorithm/hgraph.cpp:810-812]()
7. **Footer**: JSON metadata with version info [src/algorithm/hgraph.cpp:820-827]()

**Sources**: [include/vsag/index.h:299-333](), [src/algorithm/hgraph.cpp:776-828](), [tests/test_index.cpp:1090-1135]()

### Deserialize Methods

Loads index state from serialized format:

**Overloads**:
- `Deserialize(const BinarySet& binary_set)` - From memory
- `Deserialize(const ReaderSet& reader_set)` - From I/O readers
- `Deserialize(std::istream& in_stream)` - From stream

**Return Type**: `tl::expected<void, Error>`

**Version Detection** [src/algorithm/hgraph.cpp:831-862]():
```mermaid
graph TB
    Start["Deserialize(reader)"]
    ParseFooter["Try parse footer<br/>at end of stream"]
    
    HasFooter{Has Footer?}
    OldFormat["v0.14 format<br/>deserialize_basic_info_v0_14()"]
    NewFormat["v0.15+ format<br/>deserialize_basic_info()"]
    
    ReadLabel["Read label_info"]
    ReadCodes["Read codes"]
    ReadGraph["Read graphs"]
    Resize["Resize structures"]
    Done["Post-processing"]
    
    Start --> ParseFooter
    ParseFooter --> HasFooter
    HasFooter -->|"null"| OldFormat
    HasFooter -->|"exists"| NewFormat
    
    OldFormat --> ReadLabel
    NewFormat --> ReadLabel
    
    ReadLabel --> ReadCodes
    ReadCodes --> ReadGraph
    ReadGraph --> Resize
    Resize --> Done
    
    style NewFormat fill:#e8f5e9
    style OldFormat fill:#ffebee
```

**Post-Deserialization**:
- Resize mutexes and visited list pools [src/algorithm/hgraph.cpp:850-853]()
- Optionally run ELP optimizer [src/algorithm/hgraph.cpp:905-907]()

**Sources**: [include/vsag/index.h:335-346](), [src/index/index_impl.h:140-153](), [src/algorithm/hgraph.cpp:830-908]()

---

## Error Handling

All operations use `tl::expected<T, Error>` for error reporting.

### Expected Type Pattern

```mermaid
graph LR
    Operation["Index Operation"]
    Expected["tl::expected<T, Error>"]
    Success["has_value() == true<br/>value() returns T"]
    Failure["has_value() == false<br/>error() returns Error"]
    
    Operation --> Expected
    Expected -->|"success case"| Success
    Expected -->|"error case"| Failure
    
    Failure --> ErrorType["Error.type<br/>(ErrorType enum)"]
    Failure --> ErrorMsg["Error.message<br/>(std::string)"]
    
    style Success fill:#e8f5e9
    style Failure fill:#ffebee
```

**Usage Pattern**:
```cpp
auto result = index->KnnSearch(query, k, params);
if (result.has_value()) {
    DatasetPtr dataset = result.value();
    const int64_t* ids = dataset->GetIds();
    const float* distances = dataset->GetDistances();
    // Process results
} else {
    Error error = result.error();
    // Handle error based on error.type
}
```

### Common Error Types

| ErrorType | Description | Common Causes |
|-----------|-------------|---------------|
| `INVALID_ARGUMENT` | Invalid input parameters | Wrong dimensions, invalid k, bad parameters |
| `UNSUPPORTED_INDEX_OPERATION` | Operation not supported | Calling Add on static index, Remove on unsupported index |
| `WRONG_STATUS` | Invalid index state | Operating on destroyed index |
| `INDEX_NOT_EMPTY` | Index must be empty | Calling Build on non-empty index |
| `NO_ENOUGH_MEMORY` | Memory allocation failed | Out of memory during build/add |
| `INTERNAL_ERROR` | Unexpected internal error | Algorithm failures, corruption |

**Sources**: [include/vsag/errors.h](), [src/index/index_impl.h:62-64](), [src/algorithm/hgraph.cpp:194-195]()

### IndexImpl Validation Macros

The `IndexImpl` wrapper uses macros for common validation patterns:

```cpp
// Check if index is immutable
#define CHECK_IMMUTABLE_INDEX(operation_str)
    if (this->inner_index_->immutable_) {
        return tl::unexpected(Error(ErrorType::UNSUPPORTED_INDEX_OPERATION,
                                    "immutable index no support " operation_str));
    }

// Check if dataset is non-empty
#define CHECK_NONEMPTY_DATASET(dataset)
    if ((dataset)->GetNumElements() == 0) {
        return std::vector<int64_t>();
    }

// Wrap calls with exception handling
#define SAFE_CALL(statement)
    try { statement; }
    catch (const VsagException& e) { return tl::unexpected(Error(e.type(), e.what())); }
    catch (const std::exception& e) { return tl::unexpected(Error(ErrorType::INTERNAL_ERROR, e.what())); }
```

**Sources**: [src/index/index_impl.h:51-69](), [src/index/index_impl.h:72-89]()

---

## Concurrency and Thread Safety

Different operations have different thread-safety guarantees:

### Operation Concurrency Matrix

| Operation | Concurrent with Self | Concurrent with Search | Concurrent with Add |
|-----------|---------------------|------------------------|---------------------|
| `Build()` | ❌ No | ❌ No | ❌ No |
| `Add()` | Varies by index | Varies by index | Varies by index |
| `KnnSearch()` | ✅ Yes (all) | ✅ Yes (all) | Varies by index |
| `RangeSearch()` | ✅ Yes (all) | ✅ Yes (all) | Varies by index |
| `Remove()` | Varies by index | Varies by index | Varies by index |
| `UpdateId()` | ❌ No | ✅ Yes (HGraph) | ✅ Yes (HGraph) |
| `UpdateVector()` | ❌ No | ✅ Yes (HGraph) | ✅ Yes (HGraph) |
| `Serialize()` | ✅ Yes | ✅ Yes | ❌ No |

**Feature Checks for Concurrency**:
- `SUPPORT_SEARCH_CONCURRENT` - Multiple searches can run simultaneously
- `SUPPORT_ADD_CONCURRENT` - Multiple adds can run simultaneously
- `SUPPORT_ADD_SEARCH_CONCURRENT` - Add and search can run simultaneously
- `SUPPORT_UPDATE_ID_CONCURRENT` - UpdateId can run with search
- `SUPPORT_UPDATE_VECTOR_CONCURRENT` - UpdateVector can run with search

### HGraph Concurrency Architecture

```mermaid
graph TB
    GlobalMutex["global_mutex_<br/>shared_mutex"]
    AddMutex["add_mutex_<br/>shared_mutex"]
    LabelLookupMutex["label_lookup_mutex_<br/>shared_mutex"]
    NeighborsMutex["neighbors_mutex_<br/>PointsMutex (per-node)"]
    
    Build["Build()"]
    Add["Add()"]
    Search["KnnSearch()"]
    Update["UpdateId()"]
    
    Build -.->|"exclusive"| GlobalMutex
    Build -.->|"exclusive"| AddMutex
    
    Add -.->|"shared"| GlobalMutex
    Add -.->|"exclusive (scoped)"| AddMutex
    Add -.->|"exclusive (scoped)"| LabelLookupMutex
    
    Search -.->|"shared"| GlobalMutex
    Search -.->|"shared"| NeighborsMutex
    
    Update -.->|"exclusive (scoped)"| LabelLookupMutex
    Update -.->|"shared"| GlobalMutex
    
    NeighborsMutex -.->|"per-node locking"| Node1["Node 0"]
    NeighborsMutex -.->|"per-node locking"| Node2["Node 1"]
    NeighborsMutex -.->|"per-node locking"| NodeN["Node N"]
    
    style Search fill:#e8f5e9
    style NeighborsMutex fill:#fff3e0
```

**Locking Hierarchy** (HGraph):
1. **global_mutex_**: Protects index-wide state changes [src/algorithm/hgraph.h:357]()
2. **add_mutex_**: Serializes vector insertions [src/algorithm/hgraph.h:359]()
3. **label_lookup_mutex_**: Protects ID mappings [src/algorithm/hgraph.cpp:238-248]()
4. **neighbors_mutex_**: Fine-grained per-node locks [src/algorithm/hgraph.h:358]()

**Search Concurrency**: Multiple searches use shared locks and per-thread visited lists from `VisitedListPool` [src/algorithm/hgraph.cpp:495-512]()

**Sources**: [src/algorithm/hgraph.h:357-359](), [src/algorithm/hgraph.cpp:199-203](), [src/algorithm/hgraph.cpp:238-248](), [tests/test_index.cpp:1230-1312]()

---

## Operation Feature Matrix

The following table summarizes which indexes support which operations:

| Operation | HGraph | HNSW | DiskANN | IVF | Pyramid | BruteForce | SINDI |
|-----------|--------|------|---------|-----|---------|------------|-------|
| Build | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Add (empty) | ✅ | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| Add (after build) | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| Remove | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| UpdateId | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| UpdateVector | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| KnnSearch | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| RangeSearch | ✅ | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| ID Filter | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| CalcDistanceById | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Serialize | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |

**Check at Runtime**: Use `index->CheckFeature(IndexFeature::SUPPORT_*)` before calling operations.

**Sources**: [include/vsag/index_features.h](), [src/algorithm/hgraph.cpp:1281-1322](), [src/index/hnsw.cpp:1163-1198]()

---

# Page: Dataset and Data Types

# Dataset and Data Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/vsag/constants.h](include/vsag/constants.h)
- [src/algorithm/hgraph_parameter.cpp](src/algorithm/hgraph_parameter.cpp)
- [src/algorithm/hgraph_parameter.h](src/algorithm/hgraph_parameter.h)
- [src/constants.cpp](src/constants.cpp)
- [src/inner_string_params.h](src/inner_string_params.h)
- [tests/fixtures/fixtures.cpp](tests/fixtures/fixtures.cpp)
- [tests/fixtures/fixtures.h](tests/fixtures/fixtures.h)
- [tests/fixtures/test_dataset.cpp](tests/fixtures/test_dataset.cpp)
- [tests/fixtures/test_dataset.h](tests/fixtures/test_dataset.h)
- [tests/fixtures/test_dataset_pool.cpp](tests/fixtures/test_dataset_pool.cpp)
- [tests/fixtures/test_dataset_pool.h](tests/fixtures/test_dataset_pool.h)

</details>



## Purpose and Scope

This page documents the `Dataset` structure and the various data types used in VSAG for vector indexing and search operations. The Dataset serves as the primary container for passing vector data, metadata, and search results between the application and VSAG indexes. For information about how indexes use datasets during operations, see [Index Operations](#6.2). For details on the parameter system that configures indexes, see [Parameters and Configuration](#6.4).

---

## Dataset Overview

The `Dataset` is VSAG's core data container that encapsulates vectors and associated metadata. It uses a builder pattern for construction and supports multiple vector representations and auxiliary data types.

### Dataset Structure

```mermaid
graph TB
    Dataset["vsag::Dataset"]
    
    subgraph "Vector Data"
        Float32["Float32Vectors<br/>(float*)"]
        Int8["Int8Vectors<br/>(int8_t*)"]
        Sparse["SparseVectors<br/>(SparseVector*)"]
    end
    
    subgraph "Metadata"
        IDs["Ids<br/>(int64_t*)"]
        Distances["Distances<br/>(float*)"]
        NumElements["NumElements<br/>(int64_t)"]
        Dim["Dim<br/>(int64_t)"]
    end
    
    subgraph "Auxiliary Data"
        Paths["Paths<br/>(std::string*)"]
        Attributes["AttributeSets<br/>(AttributeSet*)"]
        ExtraInfo["ExtraInfos<br/>(char*)"]
        ExtraSize["ExtraInfoSize<br/>(uint32_t)"]
    end
    
    subgraph "Memory Control"
        Owner["Owner<br/>(bool)"]
    end
    
    Dataset --> Float32
    Dataset --> Int8
    Dataset --> Sparse
    Dataset --> IDs
    Dataset --> Distances
    Dataset --> NumElements
    Dataset --> Dim
    Dataset --> Paths
    Dataset --> Attributes
    Dataset --> ExtraInfo
    Dataset --> ExtraSize
    Dataset --> Owner
```

**Sources:** [tests/fixtures/test_dataset.cpp:57-98](), [tests/fixtures/fixtures.cpp:228-253]()

---

## Vector Data Types

### Dense Vectors

VSAG supports two primary dense vector representations:

#### Float32 Vectors

The standard representation for most indexing operations. Float32 vectors are arrays of 32-bit floating-point values.

| Property | Description |
|----------|-------------|
| **Type** | `float*` |
| **Usage** | Build, Add, Search operations |
| **Normalization** | Optional; may be required for certain metrics (e.g., cosine) |
| **Memory Layout** | Contiguous array: `vector_count × dimension` |

#### Int8 Vectors

Quantized 8-bit signed integer representation for memory-efficient storage and computation.

| Property | Description |
|----------|-------------|
| **Type** | `int8_t*` |
| **Usage** | Build, Add, Search operations with quantization |
| **Range** | -128 to 127 |
| **Memory Layout** | Contiguous array: `vector_count × dimension` |

**Sources:** [tests/fixtures/fixtures.cpp:206-224](), [tests/fixtures/test_dataset.cpp:63-85]()

### Sparse Vectors

Sparse vectors store only non-zero elements using index-value pairs, efficient for high-dimensional vectors with many zeros.

```mermaid
graph LR
    SparseVec["vsag::SparseVector"]
    Len["len_<br/>(uint32_t)<br/>Number of non-zero elements"]
    IDs["ids_<br/>(uint32_t*)<br/>Dimension indices"]
    Vals["vals_<br/>(float*)<br/>Non-zero values"]
    
    SparseVec --> Len
    SparseVec --> IDs
    SparseVec --> Vals
```

#### Sparse Vector Structure

| Field | Type | Description |
|-------|------|-------------|
| `len_` | `uint32_t` | Number of non-zero elements |
| `ids_` | `uint32_t*` | Array of dimension indices |
| `vals_` | `float*` | Array of corresponding values |

**Example Generation:**
- Maximum dimension: defines upper bound for `ids_` values
- Maximum ID: defines range for random dimension selection
- Value range: min/max for random value generation

**Sources:** [tests/fixtures/fixtures.cpp:80-140](), [tests/fixtures/fixtures.h:120-135]()

---

## Metadata and Auxiliary Data

### IDs

Vector identifiers map vectors to external application entities.

| Property | Description |
|----------|-------------|
| **Type** | `int64_t*` |
| **Purpose** | External identifier for each vector |
| **Build** | Required; provided by application |
| **Search Results** | Returned; indicates matched vectors |
| **Uniqueness** | Should be unique within index |

### Distances

Similarity/distance scores between query and result vectors.

| Property | Description |
|----------|-------------|
| **Type** | `float*` |
| **Context** | Search results only |
| **Interpretation** | Depends on metric (L2, IP, Cosine) |
| **Ordering** | Lower is better for L2; higher is better for IP |

**Sources:** [tests/fixtures/test_dataset.cpp:242-257](), [tests/fixtures/fixtures.cpp:469-518]()

### Paths

Hierarchical path strings for the Pyramid index algorithm, enabling path-based filtering.

| Property | Description |
|----------|-------------|
| **Type** | `std::string*` |
| **Format** | Path segments separated by `/`, multiple paths separated by `\|` |
| **Example** | `"a/d/f"` or `"a/d\|b/e/h"` |
| **Usage** | Pyramid index filtering |

**Sources:** [tests/fixtures/fixtures.cpp:168-204](), [tests/fixtures/test_dataset.cpp:66-68]()

### Attributes

Typed attribute sets for filtering and metadata storage.

```mermaid
graph TB
    AttributeSet["vsag::AttributeSet"]
    Attrs["attrs_<br/>(vector&lt;Attribute*&gt;)"]
    
    AttributeValue["vsag::AttributeValue&lt;T&gt;<br/>(template)"]
    Name["name_<br/>(string)"]
    Values["value_<br/>(vector&lt;T&gt;)"]
    
    AttributeSet --> Attrs
    Attrs --> AttributeValue
    AttributeValue --> Name
    AttributeValue --> Values
    
    subgraph "Supported Types"
        INT8["INT8"]
        UINT8["UINT8"]
        INT16["INT16"]
        UINT16["UINT16"]
        INT32["INT32"]
        UINT32["UINT32"]
        INT64["INT64"]
        UINT64["UINT64"]
        STRING["STRING"]
    end
    
    AttributeValue -.-> INT8
    AttributeValue -.-> UINT8
    AttributeValue -.-> INT16
    AttributeValue -.-> UINT16
    AttributeValue -.-> INT32
    AttributeValue -.-> UINT32
    AttributeValue -.-> INT64
    AttributeValue -.-> UINT64
    AttributeValue -.-> STRING
```

#### Attribute Types

| Type | Description | Usage |
|------|-------------|-------|
| `INT8`, `UINT8` | 8-bit integers | Flags, small enumerations |
| `INT16`, `UINT16` | 16-bit integers | Medium-range values |
| `INT32`, `UINT32` | 32-bit integers | Standard integer fields |
| `INT64`, `UINT64` | 64-bit integers | Large values, timestamps |
| `STRING` | Variable-length strings | Text metadata |

**Sources:** [tests/fixtures/fixtures.cpp:272-381](), [tests/fixtures/fixtures.cpp:383-417]()

### Extra Information

Arbitrary binary data attached to each vector.

| Property | Description |
|----------|-------------|
| **Type** | `char*` |
| **Layout** | Contiguous array: `vector_count × extra_info_size` |
| **Size Field** | `ExtraInfoSize` specifies bytes per vector |
| **Usage** | Application-specific metadata |
| **Filtering** | Can be used with functional filters |

**Sources:** [tests/fixtures/fixtures.cpp:260-270](), [tests/fixtures/test_dataset.cpp:93-96]()

---

## Dataset Creation and Manipulation

### Builder Pattern

Datasets are created using `vsag::Dataset::Make()` and configured via chained method calls.

```mermaid
sequenceDiagram
    participant App as Application
    participant Factory as Dataset::Make
    participant DS as Dataset Instance
    
    App->>Factory: Make()
    Factory-->>DS: Create Dataset
    App->>DS: Dim(dimension)
    App->>DS: NumElements(count)
    App->>DS: Ids(id_array)
    App->>DS: Float32Vectors(vector_array)
    App->>DS: Owner(true)
    DS-->>App: Configured Dataset
```

#### Build Dataset Example

For index build operations:

```
Dataset Creation Pattern (from test_dataset.cpp:74-85):
1. auto base = vsag::Dataset::Make()
2. base->Dim(dimension)
3. base->NumElements(vector_count)
4. base->Ids(id_pointer)
5. base->Float32Vectors(vector_pointer)
6. base->Owner(memory_ownership_flag)
```

#### Search Result Dataset Example

For search results:

```
Result Dataset Pattern (from test_dataset.cpp:247-256):
1. auto result = vsag::Dataset::Make()
2. result->Ids(result_ids)
3. result->Distances(result_distances)
4. result->NumElements(k)
5. result->Owner(true)
```

**Sources:** [tests/fixtures/test_dataset.cpp:60-98](), [tests/fixtures/fixtures.cpp:247-258]()

---

## Memory Ownership

The `Owner` flag controls Dataset memory management behavior.

| Owner Value | Behavior | Use Case |
|-------------|----------|----------|
| `true` | Dataset owns memory; will deallocate on destruction | Results, temporary datasets |
| `false` | Dataset does not own memory; caller manages lifetime | Input data, application-owned buffers |

### Ownership Patterns

```mermaid
graph TB
    subgraph "Owner = true"
        OwnedDS["Dataset"]
        OwnedMem["Memory<br/>(allocated by Dataset)"]
        OwnedDS -->|"Manages & Deallocates"| OwnedMem
    end
    
    subgraph "Owner = false"
        BorrowDS["Dataset"]
        BorrowMem["Memory<br/>(owned by Application)"]
        BorrowDS -.->|"References Only"| BorrowMem
        App["Application"] -->|"Manages Lifetime"| BorrowMem
    end
```

**Important:** When `Owner` is `false`, the application must ensure referenced memory remains valid for the Dataset's lifetime.

**Sources:** [tests/fixtures/test_dataset.cpp:79-85](), [tests/fixtures/fixtures.cpp:248-253]()

---

## Usage Patterns

### Index Build Flow

```mermaid
graph LR
    App["Application"]
    BuildDS["Build Dataset"]
    Index["Index::Build"]
    
    App -->|"1. Create vectors"| Vectors["float* vectors<br/>int64_t* ids"]
    Vectors -->|"2. Wrap in Dataset"| BuildDS
    BuildDS -->|"3. Pass to index"| Index
    
    BuildDS -.->|"Dim"| D1["dimension"]
    BuildDS -.->|"NumElements"| N1["count"]
    BuildDS -.->|"Float32Vectors"| V1["vector data"]
    BuildDS -.->|"Ids"| I1["identifiers"]
    BuildDS -.->|"Owner"| O1["false"]
```

### Search Flow

```mermaid
graph LR
    App["Application"]
    QueryDS["Query Dataset"]
    Search["Index::KnnSearch"]
    ResultDS["Result Dataset"]
    
    App -->|"1. Create query"| Query["float* query"]
    Query -->|"2. Wrap in Dataset"| QueryDS
    QueryDS -->|"3. Search"| Search
    Search -->|"4. Return"| ResultDS
    
    QueryDS -.->|"Dim"| QD["dimension"]
    QueryDS -.->|"NumElements"| QN["1 (single query)"]
    QueryDS -.->|"Float32Vectors"| QV["query vector"]
    QueryDS -.->|"Owner"| QO["false"]
    
    ResultDS -.->|"Ids"| RI["matched vector ids"]
    ResultDS -.->|"Distances"| RD["similarity scores"]
    ResultDS -.->|"NumElements"| RN["k (top-k results)"]
    ResultDS -.->|"Owner"| RO["true"]
```

**Sources:** [tests/fixtures/fixtures.cpp:233-258](), [tests/fixtures/test_dataset.cpp:428-436]()

### Ground Truth Computation

Test fixtures compute brute-force ground truth using Dataset:

```mermaid
graph TB
    Query["Query Dataset"]
    Base["Base Dataset"]
    BF["brute_force Function"]
    GT["Ground Truth Dataset"]
    
    Query -->|"query vectors"| BF
    Base -->|"base vectors"| BF
    BF -->|"exhaustive search"| Scores["Distance Matrix"]
    Scores -->|"top-k selection"| GT
    
    GT -->|"contains"| GTIDs["Correct IDs"]
    GT -->|"contains"| GTDists["Correct Distances"]
```

**Sources:** [tests/fixtures/fixtures.cpp:460-557](), [tests/fixtures/test_dataset.cpp:132-182]()

---

## Test Dataset Utilities

VSAG provides test utilities for generating datasets with various properties.

### TestDataset Structure

| Field | Type | Description |
|-------|------|-------------|
| `base_` | `DatasetPtr` | Base vectors for indexing |
| `query_` | `DatasetPtr` | Query vectors |
| `ground_truth_` | `DatasetPtr` | Expected top-k results |
| `filter_ground_truth_` | `DatasetPtr` | Ground truth with filtering |
| `filter_function_` | `function<bool(int64_t)>` | ID-based filter |
| `ex_filter_function_` | `function<bool(const char*)>` | ExtraInfo-based filter |

### TestDatasetPool

Caches generated datasets to avoid regeneration:

```mermaid
graph LR
    Pool["TestDatasetPool"]
    Key["Key<br/>(dim, count, metric, etc.)"]
    Cache["Dataset Cache<br/>(unordered_map)"]
    
    Request["GetDatasetAndCreate"] -->|"1. Generate key"| Key
    Key -->|"2. Check cache"| Cache
    Cache -->|"3a. Hit"| Return["Return cached"]
    Cache -->|"3b. Miss"| Create["Create & cache"]
    Create --> Return
```

**Sources:** [tests/fixtures/test_dataset.h:24-69](), [tests/fixtures/test_dataset_pool.cpp:8-80]()

---

## Data Type Summary

| Category | Type | C++ Type | Usage Context |
|----------|------|----------|---------------|
| **Dense Vector** | Float32 | `float*` | Standard indexing/search |
| **Dense Vector** | Int8 | `int8_t*` | Quantized operations |
| **Sparse Vector** | Sparse | `SparseVector*` | SINDI index |
| **Identifier** | ID | `int64_t*` | Vector identification |
| **Score** | Distance | `float*` | Search results |
| **Dimension** | Dim | `int64_t` | Vector dimensionality |
| **Count** | NumElements | `int64_t` | Number of vectors |
| **Hierarchy** | Path | `std::string*` | Pyramid filtering |
| **Metadata** | Attributes | `AttributeSet*` | Typed metadata |
| **Metadata** | ExtraInfo | `char*` | Binary metadata |

**Sources:** [tests/fixtures/test_dataset.cpp:57-98](), [tests/fixtures/fixtures.cpp:80-140](), [tests/fixtures/fixtures.cpp:260-270](), [tests/fixtures/fixtures.cpp:383-417]()

---

# Page: Parameters and Configuration

# Parameters and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/vsag/constants.h](include/vsag/constants.h)
- [src/algorithm/hgraph_parameter.cpp](src/algorithm/hgraph_parameter.cpp)
- [src/algorithm/hgraph_parameter.h](src/algorithm/hgraph_parameter.h)
- [src/constants.cpp](src/constants.cpp)
- [src/inner_string_params.h](src/inner_string_params.h)

</details>



This page documents VSAG's parameter system, which standardizes configuration across all index types. The parameter system consists of string constants that define parameter keys, parameter classes that encapsulate index-specific configurations, JSON serialization mechanisms for external configuration, and compatibility checking for index operations.

For information about using parameters when creating indexes, see [Factory and Index Creation](#6.1). For details on search-time parameter usage, see [Index Operations](#6.2).

---

## Overview of the Parameter System

VSAG's parameter system provides a three-layer architecture for configuration management:

```mermaid
graph TB
    User["User Application"]
    JsonConfig["JSON Configuration String"]
    Constants["Constants Layer<br/>vsag::PARAMETER_*<br/>vsag::INDEX_*"]
    ParamClasses["Parameter Classes Layer<br/>HGraphParameter<br/>DiskannParameters<br/>HnswParameters"]
    Validation["Validation Layer<br/>FromJson()<br/>ToJson()<br/>CheckCompatibility()"]
    Index["Index Implementation"]
    
    User -->|"Provides JSON"| JsonConfig
    JsonConfig -->|"Keys reference"| Constants
    JsonConfig -->|"Parsed into"| ParamClasses
    ParamClasses -->|"Validated by"| Validation
    ParamClasses -->|"Configures"| Index
    Constants -->|"Used by"| ParamClasses
    Validation -->|"Enforces constraints"| ParamClasses
    
    style Constants fill:#f9f9f9
    style ParamClasses fill:#f9f9f9
    style Validation fill:#f9f9f9
```

**Sources:** [include/vsag/constants.h:1-217](), [src/constants.cpp:1-221](), [src/inner_string_params.h:1-251]()

---

## Constant Definitions

VSAG defines all configuration keys as `const char* const` constants to prevent typos and enable compile-time checking. Constants are organized into several categories:

### Index Type Constants

These constants identify specific index implementations when calling `Factory::CreateIndex()`:

| Constant | Value | Index Type |
|----------|-------|------------|
| `INDEX_HGRAPH` | "hgraph" | HGraph hierarchical index |
| `INDEX_DISKANN` | "diskann" | DiskANN disk-based index |
| `INDEX_HNSW` | "hnsw" | HNSW graph index |
| `INDEX_FRESH_HNSW` | "fresh_hnsw" | HNSW with deletion support |
| `INDEX_PYRAMID` | "pyramid" | Pyramid hierarchical index |
| `INDEX_SINDI` | "sindi" | SINDI sparse vector index |
| `INDEX_BRUTE_FORCE` | "brute_force" | Exhaustive search baseline |
| `INDEX_IVF` | "ivf" | IVF partitioned index |

**Sources:** [include/vsag/constants.h:19-27](), [src/constants.cpp:21-30]()

### Common Parameter Constants

These constants define parameters shared across multiple index types:

```mermaid
graph LR
    Common["Common Parameters"]
    
    Common --> Dtype["PARAMETER_DTYPE<br/>Data type specification"]
    Common --> Dim["PARAMETER_DIM<br/>Vector dimensionality"]
    Common --> Metric["PARAMETER_METRIC_TYPE<br/>Distance metric"]
    Common --> ConjGraph["PARAMETER_USE_CONJUGATE_GRAPH<br/>Enable conjugate graph"]
    
    Dtype --> Float32["DATATYPE_FLOAT32 = 'float32'"]
    Dtype --> Int8["DATATYPE_INT8 = 'int8'"]
    Dtype --> Sparse["DATATYPE_SPARSE = 'sparse'"]
    
    Metric --> L2["METRIC_L2 = 'l2'"]
    Metric --> IP["METRIC_IP = 'ip'"]
    Metric --> Cosine["METRIC_COSINE = 'cosine'"]
```

**Sources:** [include/vsag/constants.h:63-69](), [src/constants.cpp:67-73]()

### Index-Specific Parameter Constants

Each index type defines its own parameter constants:

#### HGraph Parameters

| Constant | Value | Description |
|----------|-------|-------------|
| `HGRAPH_GRAPH_MAX_DEGREE` | "max_degree" | Maximum neighbors per node |
| `HGRAPH_BUILD_EF_CONSTRUCTION` | "ef_construction" | Build-time search list size |
| `HGRAPH_BUILD_ALPHA` | "alpha" | Pruning parameter |
| `HGRAPH_PARAMETER_EF_RUNTIME` | "ef_search" | Search-time candidate list size |
| `HGRAPH_USE_REORDER` | "use_reorder" | Enable precision reordering |
| `HGRAPH_BASE_QUANTIZATION_TYPE` | "base_quantization_type" | Fast search quantization |
| `HGRAPH_PRECISE_QUANTIZATION_TYPE` | "precise_quantization_type" | Reorder quantization |
| `HGRAPH_GRAPH_TYPE` | "graph_type" | Graph construction algorithm |

**Sources:** [include/vsag/constants.h:155-175](), [src/constants.cpp:140-162]()

#### DiskANN Parameters

| Constant | Value | Description |
|----------|-------|-------------|
| `DISKANN_PARAMETER_L` | "ef_construction" | Build-time beam width |
| `DISKANN_PARAMETER_R` | "max_degree" | Graph degree |
| `DISKANN_PARAMETER_DISK_PQ_DIMS` | "pq_dims" | PQ compression dimensions |
| `DISKANN_PARAMETER_P_VAL` | "pq_sample_rate" | PQ training sample rate |
| `DISKANN_PARAMETER_PRELOAD` | "use_pq_search" | Preload graph in memory |
| `DISKANN_PARAMETER_EF_SEARCH` | "ef_search" | Search-time candidate list |
| `DISKANN_PARAMETER_BEAM_SEARCH` | "beam_search" | Parallel search beams |
| `DISKANN_PARAMETER_IO_LIMIT` | "io_limit" | Maximum disk I/O operations |
| `DISKANN_PARAMETER_REORDER` | "use_reorder" | Rerank with full precision |

**Sources:** [include/vsag/constants.h:70-92](), [src/constants.cpp:74-97]()

#### HNSW Parameters

| Constant | Value | Description |
|----------|-------|-------------|
| `HNSW_PARAMETER_M` | "max_degree" | Graph connections per layer |
| `HNSW_PARAMETER_CONSTRUCTION` | "ef_construction" | Build-time search candidates |
| `HNSW_PARAMETER_EF_RUNTIME` | "ef_search" | Search-time candidates |
| `HNSW_PARAMETER_USE_STATIC` | "use_static" | Static vs dynamic index |
| `HNSW_PARAMETER_REVERSED_EDGES` | "use_reversed_edges" | Bidirectional edges |

**Sources:** [include/vsag/constants.h:94-99](), [src/constants.cpp:99-105]()

### Internal Parameter Keys

VSAG uses additional internal constants for fine-grained configuration:

```mermaid
graph TB
    Internal["Internal Parameter Keys"]
    
    Internal --> Quant["Quantization"]
    Internal --> IO["I/O Configuration"]
    Internal --> Graph["Graph Storage"]
    
    Quant --> QuantType["QUANTIZATION_TYPE_VALUE_*<br/>sq8, sq4, fp32, fp16, pq"]
    Quant --> QuantParam["PRODUCT_QUANTIZATION_DIM_KEY<br/>SQ4_UNIFORM_TRUNC_RATE"]
    
    IO --> IOType["IO_TYPE_VALUE_*<br/>memory_io, mmap_io, block_memory_io"]
    IO --> IOPath["IO_FILE_PATH_KEY<br/>File path specification"]
    
    Graph --> GraphType["GRAPH_TYPE_VALUE_*<br/>nsw, odescent"]
    Graph --> GraphStorage["GRAPH_STORAGE_TYPE_VALUE_*<br/>flat, compressed"]
```

**Sources:** [src/inner_string_params.h:65-120]()

---

## Parameter Classes

VSAG defines strongly-typed parameter classes for each index type. These classes encapsulate configuration, provide JSON parsing, and implement compatibility checking.

### Parameter Class Hierarchy

```mermaid
graph TB
    InnerIndexParam["InnerIndexParameter<br/>Base class for build parameters"]
    IndexSearchParam["IndexSearchParameter<br/>Base class for search parameters"]
    
    InnerIndexParam --> HGraphParam["HGraphParameter"]
    InnerIndexParam --> IVFParam["IVFParameter"]
    InnerIndexParam --> PyramidParam["PyramidParameter"]
    
    HGraphParam --> BuildParams["Build Configuration<br/>- base_codes_param<br/>- bottom_graph_param<br/>- ef_construction<br/>- alpha"]
    HGraphParam --> Flags["Feature Flags<br/>- use_reorder<br/>- use_elp_optimizer<br/>- support_duplicate"]
    
    IndexSearchParam --> HGraphSearch["HGraphSearchParameters"]
    IndexSearchParam --> DiskannSearch["DiskannSearchParameters"]
    IndexSearchParam --> HnswSearch["HnswSearchParameters"]
    
    HGraphSearch --> SearchConfig["Search Configuration<br/>- ef_search<br/>- topk_factor<br/>- use_reorder"]
```

**Sources:** [src/algorithm/hgraph_parameter.h:24-86](), [src/index/diskann_zparameters.h:26-76](), [src/index/hnsw_zparameters.h:27-71]()

### HGraphParameter

`HGraphParameter` configures HGraph indexes and demonstrates the parameter class structure:

```mermaid
graph LR
    HGraphParam["HGraphParameter"]
    
    HGraphParam --> VectorStorage["Vector Storage Params<br/>base_codes_param<br/>FlattenInterfaceParamPtr"]
    HGraphParam --> GraphConfig["Graph Configuration<br/>bottom_graph_param<br/>GraphInterfaceParamPtr"]
    HGraphParam --> BuildConfig["Build Parameters<br/>ef_construction: uint64_t<br/>alpha: float<br/>build_thread_count"]
    HGraphParam --> Features["Feature Flags<br/>use_reorder: bool<br/>use_elp_optimizer: bool<br/>support_duplicate: bool"]
    
    VectorStorage --> BaseQuant["Base Quantization<br/>Fast approximate search"]
    VectorStorage --> PreciseQuant["Precise Quantization<br/>Optional reordering"]
    
    GraphConfig --> GraphType["graph_type: string<br/>nsw or odescent"]
    GraphConfig --> GraphStorage["Graph Storage Type<br/>flat or compressed"]
```

**Key members:**
- `base_codes_param`: Configures quantization for fast approximate search
- `precise_codes_param`: Configures quantization for reordering (when `use_reorder=true`)
- `bottom_graph_param`: Graph structure configuration (degree, storage type)
- `hierarchical_graph_param`: Route graph configuration
- `odescent_param`: ODescent-specific parameters (when using ODescent graph type)

**Sources:** [src/algorithm/hgraph_parameter.h:31-69](), [src/algorithm/hgraph_parameter.cpp:30-141]()

### DiskannParameters

`DiskannParameters` configures DiskANN indexes with disk-based storage:

```mermaid
graph TB
    DiskannParam["DiskannParameters"]
    
    DiskannParam --> Required["Required Parameters"]
    DiskannParam --> Optional["Optional Parameters"]
    
    Required --> Dim["dim: int64_t<br/>Vector dimensionality"]
    Required --> Metric["metric: diskann::Metric<br/>L2, IP, or COSINE"]
    Required --> Degree["max_degree: int64_t<br/>Graph connectivity"]
    Required --> EF["ef_construction: int64_t<br/>Build-time search width"]
    Required --> PQ["PQ Configuration<br/>pq_dims: int64_t<br/>pq_sample_rate: float"]
    
    Optional --> Preload["use_preload: bool<br/>Load graph in memory"]
    Optional --> Reference["use_reference: bool<br/>Reference-based build"]
    Optional --> OPQ["use_opq: bool<br/>Optimized PQ rotation"]
    Optional --> GraphType["graph_type: string<br/>vamana or odescent"]
```

**Graph type specifics:**
- When `graph_type="vamana"`: Uses Vamana graph construction, requires `ef_construction`
- When `graph_type="odescent"`: Uses ODescent graph construction, supports `alpha`, `turn`, `sample_rate` parameters

**Sources:** [src/index/diskann_zparameters.h:26-55](), [src/index/diskann_zparameters.cpp:28-145]()

### HnswParameters

`HnswParameters` configures HNSW and FreshHNSW indexes:

| Field | Type | Description |
|-------|------|-------------|
| `space` | `shared_ptr<hnswlib::SpaceInterface>` | Distance metric implementation |
| `max_degree` | `int64_t` | Connections per layer (M parameter) |
| `ef_construction` | `int64_t` | Build-time candidate list size |
| `use_conjugate_graph` | `bool` | Enable conjugate graph for updates |
| `use_static` | `bool` | Static vs dynamic index variant |
| `use_reversed_edges` | `bool` | Enable bidirectional edges (FreshHNSW) |
| `normalize` | `bool` | Normalize vectors for cosine metric |
| `type` | `DataTypes` | Vector data type (float32 or int8) |

**Constraints enforced in `FromJson()`:**
- `4 <= max_degree <= max(dim, 128)`
- `max_degree <= ef_construction <= max(1000, AMPLIFICATION_FACTOR * max_degree)`

**Sources:** [src/index/hnsw_zparameters.h:27-54](), [src/index/hnsw_zparameters.cpp:24-85]()

---

## JSON Serialization

All parameter classes implement JSON serialization through `FromJson()` and `ToJson()` methods, enabling external configuration management.

### Parameter JSON Structure

```mermaid
graph TB
    RootJSON["Root JSON Object"]
    
    RootJSON --> Common["Common Parameters<br/>dtype, dim, metric_type"]
    RootJSON --> IndexConfig["Index-Specific Config<br/>hgraph, diskann, hnsw, etc."]
    
    IndexConfig --> HGraphJSON["hgraph: {...}"]
    IndexConfig --> DiskannJSON["diskann: {...}"]
    
    HGraphJSON --> BaseCodesJSON["base_codes: {<br/>quantization_params,<br/>io_params<br/>}"]
    HGraphJSON --> GraphJSON["graph: {<br/>max_degree,<br/>ef_construction,<br/>graph_type<br/>}"]
    HGraphJSON --> PreciseCodesJSON["precise_codes: {<br/>quantization_params<br/>}"]
    
    DiskannJSON --> DiskannBuild["Build Parameters<br/>max_degree,<br/>ef_construction,<br/>pq_dims"]
```

### Example: HGraph JSON Configuration

```json
{
  "dtype": "float32",
  "metric_type": "l2",
  "dim": 128,
  "hgraph": {
    "max_degree": 64,
    "ef_construction": 400,
    "alpha": 1.2,
    "use_reorder": true,
    "base_codes": {
      "quantization_params": {
        "type": "sq8"
      },
      "io_params": {
        "type": "memory_io"
      }
    },
    "precise_codes": {
      "quantization_params": {
        "type": "fp32"
      },
      "io_params": {
        "type": "memory_io"
      }
    },
    "graph": {
      "max_degree": 64,
      "ef_construction": 400,
      "graph_type": "odescent",
      "graph_storage_type": "flat"
    }
  }
}
```

**Sources:** [src/algorithm/hgraph_parameter.cpp:38-127]()

### FromJson() Implementation Pattern

Parameter classes follow a consistent pattern for JSON parsing:

```mermaid
graph TB
    FromJson["FromJson(JsonType& json)"]
    
    FromJson --> ValidateRequired["CHECK_ARGUMENT<br/>Validate required fields exist"]
    FromJson --> ParseCommon["Parse common parameters<br/>InnerIndexParameter::FromJson()"]
    FromJson --> ParseSpecific["Parse index-specific fields"]
    FromJson --> ValidateRanges["Validate parameter ranges"]
    FromJson --> CreateSubParams["Create sub-parameter objects<br/>FlattenParam, GraphParam"]
    FromJson --> SetDefaults["Set optional parameter defaults"]
    
    ValidateRequired -->|"Missing field"| ThrowException["throw VsagException"]
    ValidateRanges -->|"Out of range"| ThrowException
```

**Example from DiskannParameters:**

```cpp
// Validate required field exists
CHECK_ARGUMENT(
    diskann_param_obj.Contains(DISKANN_PARAMETER_R),
    fmt::format("parameters[{}] must contains {}", INDEX_DISKANN, DISKANN_PARAMETER_R));

// Parse and validate range
obj.max_degree = diskann_param_obj[DISKANN_PARAMETER_R].GetInt();
CHECK_ARGUMENT((5 <= obj.max_degree) and (obj.max_degree <= 128),
               fmt::format("max_degree({}) must in range[5, 128]", obj.max_degree));
```

**Sources:** [src/index/diskann_zparameters.cpp:28-145]()

---

## Parameter Validation and Compatibility

### Build-Time Validation

Parameter validation occurs at two stages:

1. **JSON parsing stage** (`FromJson()`): Validates parameter existence, types, and ranges
2. **Index creation stage** (`CheckCompatibility()`): Validates parameter consistency for merge/update operations

```mermaid
graph LR
    UserJSON["User JSON Config"]
    Parse["FromJson()"]
    Validate["Validation Checks"]
    ParamObject["Parameter Object"]
    IndexBuild["Index Build"]
    
    UserJSON --> Parse
    Parse --> Validate
    Validate --> ParamObject
    ParamObject --> IndexBuild
    
    Validate --> CheckExists["Field Existence<br/>CHECK_ARGUMENT"]
    Validate --> CheckType["Type Checking<br/>IsNumberInteger()"]
    Validate --> CheckRange["Range Validation<br/>min <= val <= max"]
    Validate --> CheckCompatible["Cross-field Checks<br/>max_degree <= ef_construction"]
    
    CheckExists -->|"Fail"| Error["throw VsagException<br/>ErrorType::INVALID_ARGUMENT"]
    CheckType -->|"Fail"| Error
    CheckRange -->|"Fail"| Error
    CheckCompatible -->|"Fail"| Error
```

**Sources:** [src/algorithm/hgraph_parameter.cpp:38-127](), [src/index/diskann_zparameters.cpp:28-145]()

### Compatibility Checking for Index Operations

The `CheckCompatibility()` method validates that two parameter configurations are compatible for operations like index merging or incremental updates:

```mermaid
graph TB
    CheckCompat["CheckCompatibility(other: ParamPtr)"]
    
    CheckCompat --> TypeCheck["Verify parameter class type<br/>dynamic_pointer_cast"]
    CheckCompat --> ReorderCheck["Check use_reorder consistency"]
    CheckCompat --> QuantCheck["Check quantization compatibility<br/>base_codes_param->CheckCompatibility()"]
    CheckCompat --> GraphCheck["Check graph structure compatibility<br/>bottom_graph_param->CheckCompatibility()"]
    CheckCompat --> FilterCheck["Check attribute filter consistency"]
    CheckCompat --> DuplicateCheck["Check duplicate support consistency"]
    
    TypeCheck -->|"Mismatch"| ReturnFalse["return false"]
    ReorderCheck -->|"Mismatch"| ReturnFalse
    QuantCheck -->|"Incompatible"| ReturnFalse
    GraphCheck -->|"Incompatible"| ReturnFalse
    FilterCheck -->|"Mismatch"| ReturnFalse
    DuplicateCheck -->|"Mismatch"| ReturnFalse
    
    TypeCheck -->|"Match"| ReturnTrue["return true"]
    ReorderCheck -->|"Match"| ReturnTrue
    QuantCheck -->|"Compatible"| ReturnTrue
    GraphCheck -->|"Compatible"| ReturnTrue
    FilterCheck -->|"Match"| ReturnTrue
    DuplicateCheck -->|"Match"| ReturnTrue
```

**Example from HGraphParameter:**

```cpp
bool HGraphParameter::CheckCompatibility(const ParamPtr& other) const {
    auto hgraph_param = std::dynamic_pointer_cast<HGraphParameter>(other);
    if (hgraph_param == nullptr) {
        logger::error("HGraphParameter::CheckCompatibility: other is not HGraphParameter");
        return false;
    }
    
    auto have_reorder = this->use_reorder && not this->ignore_reorder;
    auto have_reorder_other = hgraph_param->use_reorder && not hgraph_param->ignore_reorder;
    if (have_reorder != have_reorder_other) {
        logger::error("HGraphParameter::CheckCompatibility: use_reorder must be the same");
        return false;
    }
    
    if (not this->base_codes_param->CheckCompatibility(hgraph_param->base_codes_param)) {
        logger::error("HGraphParameter::CheckCompatibility: base_codes_param is not compatible");
        return false;
    }
    
    // ... additional checks
    return true;
}
```

**Sources:** [src/algorithm/hgraph_parameter.cpp:143-182]()

---

## Search Parameters

Search parameters are separate from build parameters and control query-time behavior. They are passed as JSON strings to search methods.

### Search Parameter Classes

```mermaid
graph TB
    SearchParams["IndexSearchParameter<br/>Base class"]
    
    SearchParams --> HGraphSearch["HGraphSearchParameters"]
    SearchParams --> DiskannSearch["DiskannSearchParameters"]
    SearchParams --> HnswSearch["HnswSearchParameters"]
    
    HGraphSearch --> HGFields["- ef_search: int64_t<br/>- topk_factor: float<br/>- use_reorder: bool<br/>- use_extra_info_filter: bool"]
    
    DiskannSearch --> DAFields["- ef_search: int64_t<br/>- beam_search: uint64_t<br/>- io_limit: int64_t<br/>- use_reorder: bool<br/>- use_async_io: bool"]
    
    HnswSearch --> HNFields["- ef_search: int64_t<br/>- skip_ratio: float<br/>- use_conjugate_graph_search: bool"]
```

**Sources:** [src/algorithm/hgraph_parameter.h:71-84](), [src/index/diskann_zparameters.h:57-74](), [src/index/hnsw_zparameters.h:56-69]()

### HGraphSearchParameters

```json
{
  "hgraph": {
    "ef_search": 100,
    "factor": 1.5,
    "use_extra_info_filter": false
  }
}
```

**Parameter descriptions:**
- `ef_search`: Size of dynamic candidate list during search (higher = more accurate, slower)
- `factor`: Multiplicative factor for initial candidate list size (optional, default 0.0)
- `use_extra_info_filter`: Enable filtering based on extra info field (optional)

**Sources:** [src/algorithm/hgraph_parameter.cpp:184-211]()

### DiskannSearchParameters

```json
{
  "diskann": {
    "ef_search": 200,
    "beam_search": 4,
    "io_limit": 100,
    "use_reorder": true,
    "use_async_io": false
  }
}
```

**Parameter descriptions:**
- `ef_search`: Search list size (range: [1, 1000])
- `beam_search`: Number of parallel search beams (range: [1, 64])
- `io_limit`: Maximum disk I/O operations per query (range: [1, 512])
- `use_reorder`: Rerank results with full precision vectors (optional, default false)
- `use_async_io`: Use asynchronous I/O for disk reads (optional, default false)

**Automatic adjustments:**
- When `use_reorder=true` and `use_preload=true`: `ef_search >= 2*k`, `io_limit >= 2*k`
- Otherwise: `ef_search >= k`, `io_limit >= k`

**Sources:** [src/index/diskann_zparameters.cpp:147-192]()

### HnswSearchParameters

```json
{
  "hnsw": {
    "ef_search": 64,
    "use_conjugate_graph_search": true,
    "skip_ratio": 0.9
  }
}
```

**Parameter descriptions:**
- `ef_search`: Number of candidates to explore during search
- `use_conjugate_graph_search`: Use conjugate graph if available (optional, default true)
- `skip_ratio`: Ratio of nodes to skip during search (optional, default 0.9)

**Sources:** [src/index/hnsw_zparameters.cpp:87-122]()

---

## Parameter Validation Utilities

VSAG provides utility functions for validating parameter configurations before index creation:

```mermaid
graph LR
    Validation["Parameter Validation"]
    
    Validation --> BuildCheck["check_diskann_hnsw_build_parameters()"]
    Validation --> SearchCheck["check_diskann_hnsw_search_parameters()"]
    
    BuildCheck --> ParseJSON["Parse JSON string"]
    BuildCheck --> CreateCommon["Create IndexCommonParam"]
    BuildCheck --> ValidateIndex["Validate index-specific params"]
    
    SearchCheck --> ValidateHnsw["Validate HnswSearchParameters"]
    SearchCheck --> ValidateDiskann["Validate DiskannSearchParameters"]
    
    ParseJSON -->|"Invalid JSON"| ReturnError["return tl::unexpected<Error>"]
    CreateCommon -->|"Invalid common params"| ReturnError
    ValidateIndex -->|"Invalid params"| ReturnError
    ValidateHnsw -->|"Invalid params"| ReturnError
    ValidateDiskann -->|"Invalid params"| ReturnError
    
    ValidateIndex -->|"Success"| ReturnTrue["return true"]
    ValidateHnsw -->|"Success"| ReturnTrue
    ValidateDiskann -->|"Success"| ReturnTrue
```

**Usage example:**

```cpp
// Validate build parameters before creating index
auto result = check_diskann_hnsw_build_parameters(build_params_json);
if (!result.has_value()) {
    // Handle validation error
    std::cerr << "Invalid build parameters: " << result.error().message << std::endl;
    return;
}

// Validate search parameters before executing search
auto search_result = check_diskann_hnsw_search_parameters(search_params_json);
if (!search_result.has_value()) {
    // Handle validation error
    std::cerr << "Invalid search parameters: " << search_result.error().message << std::endl;
    return;
}
```

**Sources:** [src/parameter_check.cpp:30-76]()

---

## Summary

VSAG's parameter system provides:

1. **Type-safe constants**: String constants prevent typos and enable IDE auto-completion
2. **Strongly-typed parameter classes**: Encapsulate configuration with compile-time type safety
3. **JSON serialization**: Enable external configuration management and persistence
4. **Validation**: Comprehensive checks at parse-time and compatibility-checking for operations
5. **Index-specific customization**: Each index type defines its own parameter space while sharing common infrastructure

This architecture ensures configuration correctness while maintaining flexibility for different index algorithms and use cases.

**Sources:** [include/vsag/constants.h:1-217](), [src/constants.cpp:1-221](), [src/inner_string_params.h:1-251](), [src/algorithm/hgraph_parameter.cpp:1-213](), [src/index/diskann_zparameters.cpp:1-197](), [src/index/hnsw_zparameters.cpp:1-135]()

---

# Page: Usage Examples

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/vsag/index.h](include/vsag/index.h)
- [include/vsag/index_features.h](include/vsag/index_features.h)
- [src/algorithm/hgraph.cpp](src/algorithm/hgraph.cpp)
- [src/algorithm/hgraph.h](src/algorithm/hgraph.h)
- [src/algorithm/hnswlib/algorithm_interface.h](src/algorithm/hnswlib/algorithm_interface.h)
- [src/algorithm/hnswlib/hnswalg.cpp](src/algorithm/hnswlib/hnswalg.cpp)
- [src/algorithm/hnswlib/hnswalg.h](src/algorithm/hnswlib/hnswalg.h)
- [src/algorithm/hnswlib/hnswalg_static.h](src/algorithm/hnswlib/hnswalg_static.h)
- [src/algorithm/inner_index_interface.cpp](src/algorithm/inner_index_interface.cpp)
- [src/algorithm/inner_index_interface.h](src/algorithm/inner_index_interface.h)
- [src/index/hnsw.cpp](src/index/hnsw.cpp)
- [src/index/hnsw.h](src/index/hnsw.h)
- [src/index/hnsw_test.cpp](src/index/hnsw_test.cpp)
- [src/index/index_impl.h](src/index/index_impl.h)
- [tests/fixtures/fixtures.cpp](tests/fixtures/fixtures.cpp)
- [tests/fixtures/fixtures.h](tests/fixtures/fixtures.h)
- [tests/fixtures/test_dataset.cpp](tests/fixtures/test_dataset.cpp)
- [tests/fixtures/test_dataset.h](tests/fixtures/test_dataset.h)
- [tests/fixtures/test_dataset_pool.cpp](tests/fixtures/test_dataset_pool.cpp)
- [tests/fixtures/test_dataset_pool.h](tests/fixtures/test_dataset_pool.h)
- [tests/test_hgraph.cpp](tests/test_hgraph.cpp)
- [tests/test_index.cpp](tests/test_index.cpp)
- [tests/test_index.h](tests/test_index.h)
- [tests/test_index_old.cpp](tests/test_index_old.cpp)

</details>



This document provides practical examples demonstrating how to use the vsag library for vector similarity search. It covers common usage patterns from basic index operations to advanced features and performance optimization techniques.

**Scope**: This page focuses on code-level usage patterns and API examples. For detailed API documentation, see [API Reference](#6). For understanding the underlying architecture, see [Core Concepts](#1.2) and [Index Algorithms](#2).

**Related Pages**:
- [Getting Started](#1.1) - Initial setup and installation
- [Parameters and Configuration](#6.4) - Comprehensive parameter reference
- [Index Algorithms](#2) - Detailed algorithm documentation

---

## Basic Index Operations Workflow

The following diagram illustrates the typical lifecycle of working with a vsag index, mapping to the actual API methods:

```mermaid
flowchart TB
    Start["Application Start"]
    CreateIndex["Factory::CreateIndex()<br/>Create Index Instance"]
    Train["Index::Train()<br/>(Optional for some types)"]
    Build["Index::Build()<br/>Bulk Insert Vectors"]
    Add["Index::Add()<br/>Incremental Insert"]
    Search["Index::KnnSearch()<br/>Query Similar Vectors"]
    Serialize["Index::Serialize()<br/>Save to Disk"]
    Deserialize["Index::Deserialize()<br/>Load from Disk"]
    End["Application End"]
    
    Start --> CreateIndex
    CreateIndex --> Train
    Train --> Build
    CreateIndex --> Deserialize
    Build --> Search
    Build --> Add
    Add --> Search
    Search --> Search
    Search --> Serialize
    Deserialize --> Search
    Serialize --> End
    Search --> End
    
    style CreateIndex fill:#f9f9f9
    style Build fill:#f9f9f9
    style Search fill:#f9f9f9
```

Sources: [include/vsag/index.h:59-436](), [src/index/index_impl.h:30-50]()

---

## Creating and Building an Index

### Factory Pattern for Index Creation

The vsag library uses the `Factory::CreateIndex()` method to instantiate indexes. Parameters are provided as JSON strings that map to internal configurations.

**Index Creation Pattern** (from test code):

```cpp
// Parameter structure used in tests
auto index_parameters = R"({
    "dtype": "float32",
    "metric_type": "l2",
    "dim": 128,
    "index_param": {
        "base_quantization_type": "sq8"
    }
})";

// Factory method creates the index
auto index = vsag::Factory::CreateIndex("hgraph", index_parameters);
```

Sources: [tests/test_hgraph.cpp:475-478](), [tests/test_index.cpp:48-55]()

### Parameter Mapping Architecture

The following shows how external JSON parameters are mapped to internal parameter objects:

```mermaid
flowchart LR
    UserJSON["User JSON String<br/>{dim, metric_type, index_param}"]
    Factory["Factory::CreateIndex()"]
    Mapping["CheckAndMappingExternalParam()"]
    InternalParam["Internal Parameter Objects<br/>HGraphParameter<br/>HnswParameters"]
    IndexImpl["IndexImpl&lt;T&gt;<br/>Template Wrapper"]
    InnerIndex["InnerIndexInterface<br/>Actual Implementation"]
    
    UserJSON --> Factory
    Factory --> Mapping
    Mapping --> InternalParam
    InternalParam --> IndexImpl
    IndexImpl --> InnerIndex
    
    style Mapping fill:#f9f9f9
    style InternalParam fill:#f9f9f9
```

**Key Parameter Mapping Methods**:
- `HGraph::CheckAndMappingExternalParam()` [src/algorithm/hgraph.cpp:133-505]()
- `HNSW::CheckAndMappingExternalParam()` [src/index/hnsw.cpp:656-830]()

Sources: [src/index/index_impl.h:35-40](), [src/algorithm/hgraph.h:50-52]()

---

## Building Index with Vectors

### Build Operation Flow

The `Build()` method performs bulk insertion of vectors. The actual implementation varies by index type:

| Index Type | Build Method | Train Required | Supports Concurrent Build |
|------------|--------------|----------------|---------------------------|
| HGraph | `HGraph::Build()` | Optional | Yes (controlled by `build_thread_count`) |
| HNSW | `HNSW::build()` | No | No |
| IVF | `IVF::Build()` | Yes (for clustering) | Yes |
| Pyramid | `Pyramid::Build()` | No | Yes |
| BruteForce | `BruteForce::Build()` | No | No |

**Build Pattern from Tests**:

```cpp
// Dataset preparation
auto base = vsag::Dataset::Make();
base->NumElements(num_vectors)
    ->Dim(dim)
    ->Ids(ids.get())
    ->Float32Vectors(vectors.get())
    ->Owner(false);

// Build returns failed IDs
auto result = index->Build(base);
if (result.has_value()) {
    auto failed_ids = result.value();  // IDs that failed to insert
    // Check if index has expected number of elements
    assert(index->GetNumElements() == num_vectors - failed_ids.size());
}
```

Sources: [tests/test_index.cpp:58-71](), [src/algorithm/hgraph.cpp:117-130]()

### Training Before Build

Some index types (e.g., quantized indexes) benefit from training:

```cpp
// Optional training step
index->Train(training_dataset);

// Then build with actual data
index->Build(base_dataset);
```

Sources: [tests/test_index.cpp:342-343](), [src/algorithm/hgraph.cpp:105-114]()

---

## Incremental Insertion

### Add Operation

The `Add()` method supports incremental insertion after index construction:

**Supported Index Types**:
- HGraph: ✓ (supports `SUPPORT_ADD_AFTER_BUILD`)
- HNSW: ✓ (supports `SUPPORT_ADD_AFTER_BUILD`)
- IVF: Limited
- Pyramid: ✓
- BruteForce: ✓

**Add Pattern**:

```cpp
// Add single vector
auto data_one = vsag::Dataset::Make();
data_one->Dim(dim)
    ->Ids(ids + j)
    ->NumElements(1)
    ->Float32Vectors(vectors + j * dim)
    ->Owner(false);

auto add_result = index->Add(data_one);
if (add_result.has_value()) {
    auto failed = add_result.value();
    // Check for duplicates or errors
}
```

Sources: [tests/test_index.cpp:308-323](), [src/algorithm/hgraph.cpp:652-738]()

### Continue Add Pattern

The following diagram shows the typical pattern for building an index incrementally:

```mermaid
flowchart TB
    Dataset["Full Dataset<br/>N vectors"]
    Split["Split Dataset<br/>temp_count = N/2"]
    BuildFirst["Build with First Half<br/>index->Build(temp_dataset)"]
    Loop["For each remaining vector"]
    AddOne["Add Single Vector<br/>index->Add(data_one)"]
    CheckCount["Verify Count<br/>index->GetNumElements()"]
    
    Dataset --> Split
    Split --> BuildFirst
    BuildFirst --> Loop
    Loop --> AddOne
    AddOne --> CheckCount
    CheckCount --> Loop
    
    style BuildFirst fill:#f9f9f9
    style AddOne fill:#f9f9f9
```

Sources: [tests/test_index.cpp:289-325]()

---

## Search Operations

### KNN Search

The `KnnSearch()` method retrieves the k nearest neighbors for a query vector.

**Search Parameter Structure**:

| Index Type | Key Parameters | Default Values |
|------------|----------------|----------------|
| HGraph | `ef_search` | 100 |
| HNSW | `ef_search` | 100 |
| IVF | `nprobe` | 10 |
| Pyramid | `ef_search` | 100 |

**Basic Search Pattern**:

```cpp
// Prepare query
auto query = vsag::Dataset::Make();
query->NumElements(1)
    ->Dim(dim)
    ->Float32Vectors(query_vector)
    ->Owner(false);

// Search parameters
std::string search_params = R"({
    "hgraph": {
        "ef_search": 200
    }
})";

// Perform search
int64_t k = 10;
auto result = index->KnnSearch(query, k, search_params);

if (result.has_value()) {
    auto dataset = result.value();
    const int64_t* result_ids = dataset->GetIds();
    const float* distances = dataset->GetDistances();
    int64_t result_count = dataset->GetDim();
}
```

Sources: [tests/test_index.cpp:405-442](), [src/algorithm/hgraph.cpp:741-761]()

### Range Search

Range search retrieves all vectors within a specified distance radius:

```cpp
// Range search with radius
float radius = 0.5;
int64_t limited_size = 100;  // Max results, -1 for unlimited

auto result = index->RangeSearch(query, radius, search_params, limited_size);

if (result.has_value()) {
    auto dataset = result.value();
    // Process results within radius
}
```

Sources: [tests/test_index.cpp:446-489](), [src/algorithm/hgraph.cpp:997-1048]()

---

## Filtering and Attribute Search

### Filter Types Hierarchy

```mermaid
flowchart TB
    Filter["vsag::Filter<br/>Base Interface"]
    BlackListFilter["BlackListFilter<br/>ID-based filtering"]
    InnerIdWrapperFilter["InnerIdWrapperFilter<br/>External→Internal ID mapping"]
    ExtraInfoWrapperFilter["ExtraInfoWrapperFilter<br/>Extra info filtering"]
    AttributeFilter["AttributeInvertedInterface<br/>Attribute-based filtering"]
    
    Filter --> BlackListFilter
    Filter --> InnerIdWrapperFilter
    Filter --> ExtraInfoWrapperFilter
    Filter --> AttributeFilter
    
    LambdaFilter["Lambda: std::function&lt;bool(int64_t)&gt;"]
    BitsetFilter["Bitset: BitsetPtr"]
    
    LambdaFilter -.wraps.-> BlackListFilter
    BitsetFilter -.wraps.-> BlackListFilter
    
    style Filter fill:#f9f9f9
    style BlackListFilter fill:#f9f9f9
```

Sources: [include/vsag/filter.h:20-56](), [src/impl/filter/filter_headers.h:1-30]()

### ID-Based Filtering

**Lambda Filter Pattern**:

```cpp
// Define filter function
auto filter_function = [](int64_t id) -> bool {
    // Return true if ID should be EXCLUDED
    return (id % 2 == 0);  // Filter out even IDs
};

// Search with filter
auto result = index->KnnSearch(query, k, search_params, filter_function);
```

**Filter Object Pattern**:

```cpp
class CustomFilter : public vsag::Filter {
public:
    bool CheckValid(int64_t id) const override {
        // Return true if ID is VALID (should be included)
        return id % 2 == 1;  // Include only odd IDs
    }
    
    float ValidRatio() const override {
        return 0.5;  // Hint: ~50% of vectors are valid
    }
};

auto filter = std::make_shared<CustomFilter>();
auto result = index->KnnSearch(query, k, search_params, filter);
```

Sources: [tests/test_index.cpp:492-524](), [tests/test_index.cpp:599-656]()

### Attribute-Based Search

HGraph and Pyramid support attribute-based filtering when `use_attribute_filter` is enabled:

**Configuration**:

```cpp
auto params = R"({
    "dtype": "float32",
    "metric_type": "l2",
    "dim": 128,
    "index_param": {
        "use_attribute_filter": true
    }
})";
```

**Using Attributes**:

```cpp
// Add vectors with attributes
vsag::AttributeSet attr_set;
attr_set.attr1 = 100;
attr_set.attr2 = 200;

auto base = vsag::Dataset::Make();
base->NumElements(1)
    ->Dim(dim)
    ->Ids(&id)
    ->Float32Vectors(vector)
    ->AttributeSets(&attr_set)
    ->Owner(false);

index->Add(base);

// Update attributes
vsag::AttributeSet new_attrs;
new_attrs.attr1 = 150;
index->UpdateAttribute(id, new_attrs);
```

Sources: [src/algorithm/inner_index_interface.h:171-174](), [src/datacell/attribute_inverted_interface.h:25-50]()

---

## Iterator Filter Search

Iterator filter search allows incremental result retrieval with filtering:

### Iterator Search Flow

```mermaid
sequenceDiagram
    participant User
    participant Index
    participant IterCtx as IteratorFilterContext
    participant Search as search_one_graph()
    
    User->>Index: KnnSearch(k1, filter, iter_ctx=null)
    Index->>IterCtx: Create new context
    Index->>Search: Search with ef_search
    Search->>IterCtx: Store candidates
    IterCtx-->>Index: Top k1 results
    Index-->>User: Return k1 results
    
    User->>Index: KnnSearch(k2, filter, iter_ctx=existing)
    Index->>IterCtx: Reuse context
    IterCtx-->>Index: Next k2 results
    Index-->>User: Return k2 results
    
    User->>Index: KnnSearch(k3, filter, iter_ctx, is_last=true)
    Index->>IterCtx: Final retrieval
    IterCtx-->>Index: Final k3 results
    Index-->>User: Return k3 results
    User->>IterCtx: Delete context
```

**Iterator Pattern**:

```cpp
// First search - creates context
vsag::IteratorContext* filter_ctx = nullptr;
int64_t first_k = 10;

auto res1 = index->KnnSearch(query, first_k, search_params, 
                              filter, filter_ctx, false);

// Second search - reuses context
int64_t second_k = 10;
auto res2 = index->KnnSearch(query, second_k, search_params,
                              filter, filter_ctx, false);

// Final search
int64_t third_k = 10;
auto res3 = index->KnnSearch(query, third_k, search_params,
                              filter, filter_ctx, true);  // is_last=true

// Clean up
delete filter_ctx;
```

Sources: [tests/test_index.cpp:527-595](), [src/algorithm/hgraph.cpp:764-894]()

---

## Serialization and Deserialization

### Serialization Methods

vsag supports multiple serialization approaches:

| Method | Use Case | Key Class |
|--------|----------|-----------|
| BinarySet | In-memory serialization | `BinarySet` |
| File Stream | Direct file I/O | `std::ofstream` / `std::ifstream` |
| ReaderSet | Custom I/O backends | `ReaderSet` |
| Write Function | Callback-based writing | `WriteFuncType` |

### BinarySet Pattern

```cpp
// Serialize to BinarySet
auto binary_set = index->Serialize();
if (binary_set.has_value()) {
    auto bs = binary_set.value();
    // BinarySet contains multiple Binary objects
    // Can be stored, transmitted, etc.
}

// Deserialize from BinarySet
auto new_index = vsag::Factory::CreateIndex("hgraph", params);
auto deserialize_result = new_index->Deserialize(bs);

// Verify deserialized index
assert(new_index->GetNumElements() == original_count);
```

Sources: [src/algorithm/inner_index_interface.cpp:128-148](), [src/algorithm/inner_index_interface.cpp:160-194]()

### File Stream Pattern

```cpp
// Serialize to file
std::ofstream out_file("index.bin", std::ios::binary);
auto serialize_result = index->Serialize(out_file);

// Deserialize from file
std::ifstream in_file("index.bin", std::ios::binary);
auto new_index = vsag::Factory::CreateIndex("hgraph", params);
auto deserialize_result = new_index->Deserialize(in_file);
```

Sources: [src/algorithm/inner_index_interface.cpp:199-216]()

### ReaderSet Pattern

The ReaderSet approach allows custom I/O backends (e.g., distributed storage, database):

```cpp
// Custom reader implementation
class CustomReader : public vsag::Reader {
public:
    void Read(uint64_t offset, uint64_t len, void* dest) override {
        // Custom read logic (e.g., from database)
    }
    uint64_t Size() const override {
        // Return total size
    }
};

// Create ReaderSet
vsag::ReaderSet reader_set;
reader_set.Set("hgraph", std::make_shared<CustomReader>());

// Deserialize
auto deserialize_result = index->Deserialize(reader_set);
```

Sources: [src/algorithm/inner_index_interface.cpp:218-241](), [include/vsag/readerset.h:1-50]()

---

## Update Operations

### Update ID

Changes the external ID of a vector without modifying the vector data:

```cpp
int64_t old_id = 100;
int64_t new_id = 200;

auto result = index->UpdateId(old_id, new_id);
if (result.has_value() && result.value()) {
    // Update successful
    assert(index->CheckIdExist(old_id) == false);
    assert(index->CheckIdExist(new_id) == true);
}
```

**Update ID Constraints**:
- Old ID must exist
- New ID must not exist (unless same as old ID)
- Supported by HGraph and HNSW

Sources: [tests/test_index.cpp:92-172](), [src/algorithm/hgraph.cpp:1335-1350]()

### Update Vector

Modifies the vector data while preserving the ID:

```cpp
// Prepare new vector data
auto new_base = vsag::Dataset::Make();
new_base->NumElements(1)
    ->Dim(dim)
    ->Float32Vectors(new_vector_data)
    ->Owner(false);

// Update without force (checks connectivity)
auto result = index->UpdateVector(id, new_base, false);

// Force update (skips connectivity check)
auto force_result = index->UpdateVector(id, new_base, true);
```

**Update Vector Behavior**:
- `force_update=false`: Checks if new vector maintains good graph connectivity
- `force_update=true`: Always updates, may degrade graph quality
- Returns false if update would harm connectivity (when `force_update=false`)

Sources: [tests/test_index.cpp:175-286](), [src/algorithm/hgraph.cpp:1352-1436]()

---

## Advanced Features

### Distance Calculation by ID

Calculate distance between a query vector and vectors in the index by ID:

**Single ID**:

```cpp
float* query_vector = /* ... */;
int64_t target_id = 42;

auto dist_result = index->CalcDistanceById(query_vector, target_id);
if (dist_result.has_value()) {
    float distance = dist_result.value();
}
```

**Batch IDs**:

```cpp
int64_t ids[] = {10, 20, 30, 40, 50};
int64_t count = 5;

auto result = index->CalDistanceById(query_vector, ids, count);
if (result.has_value()) {
    auto dataset = result.value();
    const float* distances = dataset->GetDistances();
    // distances[i] is distance to ids[i]
}
```

Sources: [tests/test_index.cpp:742-773](), [tests/test_index.cpp:777-801]()

### Retrieve Raw Vectors by ID

Retrieve the actual vector data stored in the index:

```cpp
int64_t ids[] = {1, 2, 3, 4, 5};
int64_t count = 5;

auto result = index->GetVectorByIds(ids, count);
if (result.has_value()) {
    auto dataset = result.value();
    const float* vectors = dataset->GetFloat32Vectors();
    int64_t dim = dataset->GetDim();
    // vectors contains count * dim float values
}
```

**Note**: Raw vector retrieval is only available if `store_raw_vector: true` is configured or the index uses uncompressed storage (FP32).

Sources: [src/algorithm/inner_index_interface.cpp:320-348]()

### Extra Info Management

Attach and retrieve arbitrary metadata with vectors:

**Adding with Extra Info**:

```cpp
int64_t extra_info_size = 128;  // bytes per vector

// Configure index
auto params = R"({
    "dtype": "float32",
    "metric_type": "l2",
    "dim": 128,
    "extra_info_size": 128,
    "index_param": { }
})";

// Add vectors with extra info
char extra_info[128] = {/* metadata */};
auto base = vsag::Dataset::Make();
base->NumElements(1)
    ->Dim(dim)
    ->Ids(&id)
    ->Float32Vectors(vector)
    ->ExtraInfos(extra_info)
    ->Owner(false);

index->Build(base);
```

**Retrieving Extra Info**:

```cpp
int64_t ids[] = {1, 2, 3};
int64_t count = 3;
char* extra_infos = new char[count * extra_info_size];

index->GetExtraInfoByIds(ids, count, extra_infos);
// extra_infos now contains metadata for each ID
```

Sources: [src/algorithm/inner_index_interface.cpp:361-371]()

---

## Performance Tuning

### Index Type Selection Matrix

Choose the appropriate index type based on your requirements:

| Index | Accuracy | Speed | Memory | Updates | Quantization | Best For |
|-------|----------|-------|--------|---------|--------------|----------|
| **HGraph** | ★★★★★ | ★★★★ | ★★★★ | ✓ | SQ8/PQ/RaBitQ | Large-scale, high accuracy |
| **HNSW** | ★★★★ | ★★★★★ | ★★★ | ✓ | None | Fast search, moderate memory |
| **IVF** | ★★★ | ★★★ | ★★★★★ | Limited | SQ8/PQ | Memory constrained |
| **Pyramid** | ★★★★ | ★★★ | ★★★ | ✓ | None | Hierarchical data |
| **BruteForce** | ★★★★★ | ★ | ★★★★★ | ✓ | None | Small datasets, baselines |
| **SINDI** | ★★★★ | ★★★★ | ★★★★ | ✓ | None | Sparse vectors |

Sources: [src/algorithm/hgraph.h:48-384](), [src/index/hnsw.h:61-300]()

### Critical Parameters by Index Type

#### HGraph Parameters

**Build Parameters**:

| Parameter | Default | Range | Impact |
|-----------|---------|-------|--------|
| `max_degree` | 64 | 16-128 | Graph connectivity, search speed vs memory |
| `ef_construction` | 400 | 100-1000 | Build quality vs build time |
| `base_quantization_type` | "fp32" | fp32/sq8/sq4/pq/rabitq | Memory vs accuracy |
| `use_reorder` | false | true/false | Accuracy boost via rerank |
| `build_thread_count` | 10 | 1-100 | Parallel build speed |

**Search Parameters**:

```cpp
std::string search_params = R"({
    "hgraph": {
        "ef_search": 200     // 100-1000, higher = better accuracy
    }
})";
```

Sources: [src/algorithm/hgraph.cpp:416-498](), [tests/test_hgraph.cpp:137-249]()

#### HNSW Parameters

**Build Parameters**:

| Parameter | Default | Range | Impact |
|-----------|---------|-------|--------|
| `max_degree` (M) | 16 | 8-48 | Graph connectivity |
| `ef_construction` | 200 | 100-500 | Build quality |
| `use_conjugate_graph` | false | true/false | Improved recall |

**Search Parameters**:

```cpp
std::string search_params = R"({
    "hnsw": {
        "ef_search": 100,           // Higher = better recall
        "use_conjugate_graph_search": true
    }
})";
```

Sources: [src/index/hnsw.cpp:656-830](), [src/index/hnsw.h:63-76]()

### Quantization Selection

#### Quantization Types Comparison

```mermaid
graph TB
    FP32["FP32<br/>No compression<br/>100% accuracy<br/>4 bytes/dim"]
    SQ8["SQ8<br/>8-bit scalar<br/>~95% accuracy<br/>1 byte/dim"]
    SQ4["SQ4<br/>4-bit scalar<br/>~90% accuracy<br/>0.5 bytes/dim"]
    PQ["PQ<br/>Product quantization<br/>~90% accuracy<br/>configurable"]
    RaBitQ["RaBitQ<br/>Binary residual<br/>~85% accuracy<br/>very low memory"]
    FP16["FP16<br/>Half precision<br/>~98% accuracy<br/>2 bytes/dim"]
    BF16["BF16<br/>Brain float<br/>~98% accuracy<br/>2 bytes/dim"]
    
    Choice{"Memory<br/>Constraints?"}
    AccReq{"Accuracy<br/>Requirement?"}
    DimCheck{"Dimension<br/>> 960?"}
    
    Choice -->|"None"| FP32
    Choice -->|"Some"| AccReq
    AccReq -->|"High >95%"| SQ8
    AccReq -->|"Medium >90%"| PQ
    AccReq -->|"Low >85%"| DimCheck
    DimCheck -->|"Yes"| RaBitQ
    DimCheck -->|"No"| SQ4
    
    style FP32 fill:#f9f9f9
    style SQ8 fill:#f9f9f9
    style RaBitQ fill:#f9f9f9
```

**Quantization Configuration**:

```cpp
// SQ8 (8-bit scalar quantization)
auto params_sq8 = R"({
    "index_param": {
        "base_quantization_type": "sq8"
    }
})";

// PQ (Product Quantization)
auto params_pq = R"({
    "index_param": {
        "base_quantization_type": "pq",
        "base_pq_dim": 64  // subvector dimension
    }
})";

// RaBitQ (requires dim >= 960)
auto params_rabitq = R"({
    "index_param": {
        "base_quantization_type": "rabitq",
        "rabitq_pca_dim": 256,
        "rabitq_bits_per_dim_query": 8
    }
})";
```

Sources: [tests/test_hgraph.cpp:97-109](), [src/quantization/]()

#### Reordering for Accuracy

Enable reordering to improve accuracy by storing high-precision vectors:

```cpp
auto params_with_reorder = R"({
    "index_param": {
        "use_reorder": true,
        "base_quantization_type": "sq8",      // Low precision for search
        "precise_quantization_type": "fp32"   // High precision for rerank
    }
})";
```

**Reordering Trade-offs**:
- Memory: +100% (stores both base and precise codes)
- Latency: +10-20% (rerank top-k results)
- Accuracy: +5-10% improvement

Sources: [src/algorithm/hgraph.cpp:62-81](), [src/impl/reorder/flatten_reorder.h:1-50]()

### SIMD Optimization

vsag automatically detects and uses the best available SIMD instruction set:

**SIMD Hierarchy** (highest to lowest priority):
1. AVX-512 (16 floats per operation)
2. AVX2 (8 floats per operation)
3. AVX (8 floats per operation)
4. SSE (4 floats per operation)
5. Generic (scalar fallback)

**Dimension Optimization**:

Aligning dimensions to SIMD boundaries improves performance:

| Dimension Range | Optimal For | Operations |
|----------------|-------------|------------|
| Multiple of 16 | AVX-512 | Full vectorization |
| Multiple of 8 | AVX2/AVX | Full vectorization |
| Multiple of 4 | SSE | Full vectorization |
| Other | Generic | Partial vectorization |

Sources: [src/simd/](), [tests/fixtures/fixtures.cpp:58-78]()

### Memory Estimation

Estimate memory requirements before building:

```cpp
uint64_t num_vectors = 1000000;
auto estimated_bytes = index->EstimateMemory(num_vectors);

// For HGraph, estimation includes:
// - Base codes (dim * code_size * num_vectors)
// - Graph structure (max_degree * sizeof(InnerIdType) * num_vectors)
// - Precise codes (if use_reorder)
// - Label map overhead
// - Route graphs
```

Sources: [src/algorithm/hgraph.cpp:897-944](), [tests/test_index.cpp:254-256]()

### Concurrent Operations

#### Thread Safety Levels

| Operation | HGraph | HNSW | Thread Safety |
|-----------|--------|------|---------------|
| KnnSearch | ✓ | ✓ | Fully concurrent |
| Add | ✓ | ✓ | Serialized with locks |
| Build | ✓ | ✓ | Single-threaded entry |
| UpdateId | ✓ | ✓ | Serialized |
| UpdateVector | ✓ | ✓ | Serialized |

**Concurrent Search Pattern**:

```cpp
// Multiple threads can search simultaneously
std::vector<std::thread> threads;
for (int t = 0; t < num_threads; ++t) {
    threads.emplace_back([&, t]() {
        for (int i = t; i < query_count; i += num_threads) {
            auto query = get_query(i);
            auto result = index->KnnSearch(query, k, search_params);
            // Process result
        }
    });
}

for (auto& thread : threads) {
    thread.join();
}
```

Sources: [tests/test_index.cpp:211-244](), [src/algorithm/hgraph.h:363-365]()

---

## Memory-Constrained Scenarios

### Block Size Configuration

Control memory allocation granularity:

```cpp
// Set block size before creating index
vsag::Options::Instance().set_block_size_limit(2 * 1024 * 1024);  // 2MB blocks

// Create index - will use specified block size
auto index = vsag::Factory::CreateIndex("hgraph", params);
```

Smaller block sizes reduce peak memory usage but may increase allocation overhead.

Sources: [tests/test_hgraph.cpp:500-527](), [src/algorithm/hgraph.cpp:72-102]()

### External Storage I/O

Use file-backed storage for vectors and graphs:

```cpp
auto params = R"({
    "index_param": {
        "base_io_type": "memory_block_io",        // or "mmap"
        "base_file_path": "/path/to/base.bin",
        "graph_io_type": "memory_block_io",
        "graph_file_path": "/path/to/graph.bin"
    }
})";
```

**I/O Type Options**:
- `memory_io`: In-memory (fastest)
- `memory_block_io`: Blocked memory allocation
- `mmap`: Memory-mapped files (OS-managed paging)

Sources: [src/algorithm/hgraph.cpp:183-236](), [src/io/]()

---

This completes the usage examples documentation. For more detailed parameter descriptions, see [Parameters and Configuration](#6.4). For algorithm-specific details, see the individual index algorithm pages under [Index Algorithms](#2).

---

# Page: Basic Usage Patterns

# Basic Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/vsag/index.h](include/vsag/index.h)
- [include/vsag/index_features.h](include/vsag/index_features.h)
- [src/algorithm/hgraph.cpp](src/algorithm/hgraph.cpp)
- [src/algorithm/hgraph.h](src/algorithm/hgraph.h)
- [src/algorithm/inner_index_interface.cpp](src/algorithm/inner_index_interface.cpp)
- [src/algorithm/inner_index_interface.h](src/algorithm/inner_index_interface.h)
- [src/index/index_impl.h](src/index/index_impl.h)
- [tests/fixtures/fixtures.cpp](tests/fixtures/fixtures.cpp)
- [tests/fixtures/fixtures.h](tests/fixtures/fixtures.h)
- [tests/fixtures/test_dataset.cpp](tests/fixtures/test_dataset.cpp)
- [tests/fixtures/test_dataset.h](tests/fixtures/test_dataset.h)
- [tests/fixtures/test_dataset_pool.cpp](tests/fixtures/test_dataset_pool.cpp)
- [tests/fixtures/test_dataset_pool.h](tests/fixtures/test_dataset_pool.h)
- [tests/test_hgraph.cpp](tests/test_hgraph.cpp)
- [tests/test_index.cpp](tests/test_index.cpp)
- [tests/test_index.h](tests/test_index.h)

</details>



This page demonstrates fundamental VSAG operations through simple, practical examples. It covers the essential workflow: creating an index, populating it with vectors, performing searches, and persisting/loading index state. Both C++ and Python interfaces are shown.

For production optimization and parameter tuning, see [Performance Tuning Guide](#7.3). For advanced features like filtering, reordering, and conjugate graphs, see [Advanced Features](#7.2). For integration into build systems, see [Getting Started](#1.1).

---

## Typical Usage Workflow

The standard VSAG workflow follows a create-build-search-serialize pattern:

```mermaid
graph TB
    CreateIndex["1. Factory::CreateIndex()<br/>Create Index Instance"]
    PrepareData["2. Dataset::Make()<br/>Prepare Vector Data"]
    BuildIndex["3. index->Build()<br/>Populate Index"]
    Search["4. index->KnnSearch()<br/>Query Vectors"]
    Serialize["5. index->Serialize()<br/>Persist to Storage"]
    
    CreateIndex --> PrepareData
    PrepareData --> BuildIndex
    BuildIndex --> Search
    Search --> Serialize
    
    Deserialize["index->Deserialize()<br/>Load from Storage"]
    Deserialize --> Search
    
    style CreateIndex fill:#f9f9f9
    style BuildIndex fill:#f9f9f9
    style Search fill:#f9f9f9
    style Serialize fill:#f9f9f9
    style Deserialize fill:#f9f9f9
```

**Sources:** [src/index/hnsw_test.cpp:48-117](), [tests/test_index_old.cpp:226-278]()

---

## Creating an Index

Indexes are created through the `vsag::Factory` singleton using a JSON parameter string. The factory pattern abstracts index-specific construction details.

```mermaid
graph LR
    User["User Code"]
    Factory["vsag::Factory"]
    IndexImpl["IndexImpl&lt;HNSW&gt;"]
    HNSW["HNSW Instance"]
    
    User -->|"CreateIndex(type, params)"| Factory
    Factory -->|"instantiates"| IndexImpl
    IndexImpl -->|"wraps"| HNSW
    Factory -->|"returns"| User
    
    ParamJSON["Parameters JSON:<br/>- index type: 'hnsw'<br/>- dim: 128<br/>- metric_type: 'l2'<br/>- max_degree: 16<br/>- ef_construction: 200"]
    ParamJSON -.->|"parsed into"| HNSW
```

### C++ Index Creation

The `Factory::CreateIndex` method requires an index type string (e.g., `"hnsw"`, `"diskann"`) and a JSON parameter string specifying dimensions, metric type, and algorithm-specific settings.

**Index Type Constants:**
- `INDEX_HNSW`: Hierarchical NSW graph index
- `INDEX_DISKANN`: Disk-based index with PQ compression
- `INDEX_HGRAPH`: Hierarchical graph with route layers (most performant)

**Core Parameters (all indexes):**
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `dim` | integer | Yes | Vector dimensionality |
| `dtype` | string | Yes | Data type: `"float32"`, `"int8"` |
| `metric_type` | string | Yes | Distance metric: `"l2"`, `"ip"`, `"cosine"` |

**HNSW-Specific Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `max_degree` | integer | 16 | Maximum edges per node (M) |
| `ef_construction` | integer | 200 | Construction-time beam width |
| `use_static` | boolean | false | Use static HNSW variant (no updates) |
| `use_conjugate_graph` | boolean | false | Enable conjugate graph enhancement |

**Example:**
```cpp
// Parameters for 128-dim L2 distance HNSW index
std::string params = R"({
    "dim": 128,
    "dtype": "float32",
    "metric_type": "l2",
    "hnsw": {
        "max_degree": 16,
        "ef_construction": 200
    }
})";

auto result = vsag::Factory::CreateIndex("hnsw", params);
if (!result.has_value()) {
    // Handle error: result.error().message
}
std::shared_ptr<vsag::Index> index = result.value();
```

**Error Handling:** `CreateIndex` returns `tl::expected<std::shared_ptr<Index>, Error>`. Check `has_value()` before accessing the index. Common errors include invalid JSON, unsupported index types, or incompatible parameter combinations.

**Sources:** [src/index/hnsw_test.cpp:48-62](), [tests/test_index_old.cpp:236-245](), [include/vsag/factory.h (referenced)]()

---

## Building the Index

After creating an index, populate it with vectors using the `Build` method. This accepts a `Dataset` containing vector data and IDs.

```mermaid
graph TB
    subgraph "Dataset Preparation"
        VectorArray["float* vectors<br/>(num_vectors × dim)"]
        IDArray["int64_t* ids<br/>(num_vectors)"]
        DatasetMake["Dataset::Make()"]
        
        VectorArray --> DatasetMake
        IDArray --> DatasetMake
    end
    
    subgraph "Build Operation"
        Dataset["Dataset<br/>NumElements(n)<br/>Dim(d)<br/>Ids(ids)<br/>Float32Vectors(vecs)"]
        Index["Index::Build(dataset)"]
        FailedIDs["tl::expected<<br/>vector&lt;int64_t&gt;,<br/>Error&gt;"]
        
        Dataset --> Index
        Index --> FailedIDs
    end
    
    DatasetMake --> Dataset
    
    subgraph "Index Population"
        AddToIndex["Internal:<br/>- Train quantization (if needed)<br/>- Insert vectors into graph<br/>- Build connectivity"]
    end
    
    Index --> AddToIndex
```

### Dataset Construction

`Dataset` is a builder-pattern container for vector data. It does not own data by default (shallow copy for performance). Set `Owner(true)` to transfer ownership.

**Required Methods:**
- `NumElements(count)`: Number of vectors
- `Dim(dimensions)`: Vector dimensionality
- `Ids(int64_t*)`: External IDs for vectors
- `Float32Vectors(float*)` or `Int8Vectors(int8_t*)`: Vector data

**Example:**
```cpp
int64_t num_vectors = 1000;
int64_t dim = 128;

// Allocate and populate data
std::vector<int64_t> ids(num_vectors);
std::vector<float> vectors(num_vectors * dim);
// ... fill ids and vectors ...

// Create dataset (non-owning by default)
auto dataset = vsag::Dataset::Make();
dataset->NumElements(num_vectors)
       ->Dim(dim)
       ->Ids(ids.data())
       ->Float32Vectors(vectors.data())
       ->Owner(false);

// Build index
auto build_result = index->Build(dataset);
if (!build_result.has_value()) {
    // Handle build error
}
std::vector<int64_t> failed_ids = build_result.value();
// failed_ids contains IDs that couldn't be inserted (e.g., duplicates)
```

**Build Return Value:** Returns `expected<vector<int64_t>, Error>`. The success value is a vector of failed insertion IDs (typically empty for clean datasets). Duplicates are rejected and their IDs appear here.

**Memory Considerations:** For large datasets, ensure vector arrays remain valid for the `Build` call duration. If using `Owner(true)`, the dataset will manage memory lifecycle.

**Sources:** [src/index/hnsw_test.cpp:107-116](), [src/index/hnsw.cpp:105-155](), [tests/test_index_old.cpp:247-262]()

---

## Searching the Index

Query the index using `KnnSearch` for k-nearest neighbors. Search parameters control accuracy-performance tradeoffs.

```mermaid
graph TB
    subgraph "Query Preparation"
        QueryVector["float* query<br/>(1 × dim)"]
        QueryDataset["Dataset::Make()<br/>NumElements(1)"]
        QueryVector --> QueryDataset
    end
    
    subgraph "Search Parameters"
        SearchParams["JSON Parameters:<br/>- ef_search: beam width<br/>- use_conjugate_graph_search<br/>- skip_ratio"]
    end
    
    subgraph "Search Execution"
        KnnSearch["index->KnnSearch(<br/>query, k, params)"]
        ResultDataset["tl::expected<<br/>DatasetPtr,<br/>Error&gt;"]
        
        QueryDataset --> KnnSearch
        SearchParams --> KnnSearch
        KnnSearch --> ResultDataset
    end
    
    subgraph "Result Extraction"
        IDs["int64_t* GetIds()<br/>k nearest IDs"]
        Distances["float* GetDistances()<br/>k distances"]
        Dim["int64_t GetDim()<br/>result count"]
        
        ResultDataset --> IDs
        ResultDataset --> Distances
        ResultDataset --> Dim
    end
```

### KNN Search

**Method Signature:**
```cpp
tl::expected<DatasetPtr, Error> 
KnnSearch(const DatasetPtr& query, 
          int64_t k, 
          const std::string& parameters);
```

**Parameters:**
- `query`: Dataset containing exactly 1 query vector
- `k`: Number of nearest neighbors to return
- `parameters`: JSON string with search-time parameters

**HNSW Search Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `ef_search` | integer | Beam width (higher = more accurate, slower)<br/>Must be ≥ k, typically 100-1000 |
| `use_conjugate_graph_search` | boolean | Enable conjugate graph enhancement |
| `skip_ratio` | float | Filter optimization ratio (0.0-1.0) |

**Example:**
```cpp
// Prepare single query vector
std::vector<float> query_vector(dim);
// ... fill query_vector ...

auto query = vsag::Dataset::Make();
query->NumElements(1)
     ->Dim(dim)
     ->Float32Vectors(query_vector.data())
     ->Owner(false);

// Search parameters
std::string search_params = R"({
    "hnsw": {
        "ef_search": 100
    }
})";

int64_t k = 10;
auto result = index->KnnSearch(query, k, search_params);

if (result.has_value()) {
    auto dataset = result.value();
    const int64_t* result_ids = dataset->GetIds();
    const float* distances = dataset->GetDistances();
    int64_t actual_count = dataset->GetDim();  // May be < k if index has fewer vectors
    
    for (int64_t i = 0; i < actual_count; ++i) {
        // Process result_ids[i] with distances[i]
    }
}
```

**Result Dataset Fields:**
- `GetIds()`: Array of neighbor IDs (length = GetDim())
- `GetDistances()`: Corresponding distances (length = GetDim())
- `GetDim()`: Actual result count (≤ k)
- `NumElements()`: Always 1 (query count)

**Distance Interpretation:**
- **L2 metric**: Lower distances = more similar
- **IP metric**: Higher inner product = more similar (reported as `1 - inner_product`)
- **Cosine metric**: Lower cosine distance = more similar

**Sources:** [src/index/hnsw_test.cpp:119-196](), [src/index/hnsw.cpp:236-383](), [tests/test_index_old.cpp:60-74]()

---

## Serialization and Deserialization

VSAG supports multiple serialization formats for persisting index state to storage and restoring it.

```mermaid
graph TB
    subgraph "Serialization Paths"
        Index["Index Instance"]
        
        SerializeBinary["Serialize()"]
        SerializeStream["Serialize(ostream)"]
        
        Index --> SerializeBinary
        Index --> SerializeStream
        
        BinarySet["BinarySet<br/>(in-memory)"]
        FileStream["File Stream<br/>(disk)"]
        
        SerializeBinary --> BinarySet
        SerializeStream --> FileStream
    end
    
    subgraph "Deserialization Paths"
        NewIndex["New Index Instance"]
        
        DeserializeBinary["Deserialize(BinarySet)"]
        DeserializeStream["Deserialize(istream)"]
        DeserializeReader["Deserialize(ReaderSet)"]
        
        BinarySet --> DeserializeBinary
        FileStream --> DeserializeStream
        ReaderSet["ReaderSet<br/>(custom I/O)"] --> DeserializeReader
        
        DeserializeBinary --> NewIndex
        DeserializeStream --> NewIndex
        DeserializeReader --> NewIndex
    end
    
    subgraph "Serialization Format v0.15+"
        Footer["Footer<br/>(metadata)"]
        IndexData["Index-Specific<br/>Binary Data"]
        
        IndexData -.->|"appended"| Footer
    end
```

### BinarySet Serialization (In-Memory)

The `BinarySet` approach serializes the entire index to memory buffers, suitable for short-term caching or network transmission.

**Serialization:**
```cpp
auto serialize_result = index->Serialize();
if (!serialize_result.has_value()) {
    // Handle serialization error
}

vsag::BinarySet binary_set = serialize_result.value();
// binary_set contains named Binary objects (key-value pairs)

// Access serialized data
if (binary_set.Contains("HNSW_DATA")) {
    vsag::Binary data = binary_set.Get("HNSW_DATA");
    // data.data is std::shared_ptr<int8_t[]>
    // data.size is size_t
}
```

**Deserialization:**
```cpp
// Create empty index with same parameters
auto new_index = vsag::Factory::CreateIndex("hnsw", params).value();

auto deserialize_result = new_index->Deserialize(binary_set);
if (!deserialize_result.has_value()) {
    // Handle deserialization error
}

// Index is now restored and ready for searches
```

**Key Names in BinarySet:**
- `HNSW_DATA`: HNSW graph and vector data
- `CONJUGATE_GRAPH_DATA`: Conjugate graph data (if enabled)
- `METADATA`: Index metadata (format version, configuration)

**Sources:** [src/index/hnsw_test.cpp:295-330](), [src/index/hnsw.cpp:513-554](), [src/index/hnsw.cpp:556-612]()

### Stream Serialization (File Persistence)

Stream-based serialization writes directly to file streams, efficient for large indexes.

**Serialization to File:**
```cpp
std::fstream out_stream("index.bin", std::ios::out | std::ios::binary);
auto result = index->Serialize(out_stream);
out_stream.close();

if (!result.has_value()) {
    // Handle error
}
```

**Deserialization from File:**
```cpp
std::fstream in_stream("index.bin", std::ios::in | std::ios::binary);

auto new_index = vsag::Factory::CreateIndex("hnsw", params).value();
auto result = new_index->Deserialize(in_stream);
in_stream.close();

if (!result.has_value()) {
    // Handle error
}
```

**Format Notes:**
- Version 0.15+ appends a `Footer` with metadata for format validation
- Backward compatible with v0.11 format (no footer)
- Use `use_old_serial_format` parameter to disable footer for compatibility

**Sources:** [tests/test_index_old.cpp:284-382](), [src/index/hnsw.cpp:669-705](), [src/index/hnsw.cpp:707-742]()

### ReaderSet Deserialization (Custom I/O)

For advanced scenarios (remote storage, compression), `ReaderSet` provides a callback-based deserialization interface. See [Serialization and I/O](#3.4) for details.

```cpp
// Custom reader implementation
class MyReader : public vsag::Reader {
    void Read(uint64_t offset, uint64_t len, void* dest) override {
        // Custom read logic (e.g., from remote storage)
    }
    uint64_t Size() const override {
        // Return total data size
    }
};

vsag::ReaderSet reader_set;
reader_set.Set("HNSW_DATA", std::make_shared<MyReader>());

auto new_index = vsag::Factory::CreateIndex("hnsw", params).value();
new_index->Deserialize(reader_set);
```

**Sources:** [src/index/hnsw.cpp:614-667]()

---

## Python Integration (pyvsag)

VSAG provides Python bindings through the `pyvsag` package, offering identical functionality with Pythonic interfaces.

```mermaid
graph TB
    subgraph "Python Layer"
        PythonCode["Python User Code"]
        PyVsag["pyvsag Module<br/>(installed via pip)"]
        PythonCode --> PyVsag
    end
    
    subgraph "Binding Layer"
        PyBind11["PyBind11 Bindings<br/>python_bindings/"]
        PyVsag --> PyBind11
    end
    
    subgraph "C++ Core"
        Factory["vsag::Factory"]
        Index["vsag::Index"]
        Dataset["vsag::Dataset"]
        
        PyBind11 --> Factory
        PyBind11 --> Index
        PyBind11 --> Dataset
    end
    
    Note["Same API Surface:<br/>- factory.create_index()<br/>- index.build()<br/>- index.knn_search()<br/>- index.serialize()"]
    PyBind11 -.-> Note
```

### Python Installation

```bash
pip install pyvsag
```

### Python Usage Example

The Python API mirrors the C++ interface with snake_case naming conventions:

```python
import pyvsag
import numpy as np

# Create index with same JSON parameters
params = {
    "dim": 128,
    "dtype": "float32",
    "metric_type": "l2",
    "hnsw": {
        "max_degree": 16,
        "ef_construction": 200
    }
}

index = pyvsag.Index("hnsw", params)

# Prepare data (NumPy arrays)
num_vectors = 1000
dim = 128
ids = np.arange(num_vectors, dtype=np.int64)
vectors = np.random.random((num_vectors, dim)).astype(np.float32)

# Build index
failed_ids = index.build(vectors, ids)

# Search
query = np.random.random((1, dim)).astype(np.float32)
k = 10
search_params = {"hnsw": {"ef_search": 100}}

result_ids, distances = index.knn_search(query, k, search_params)

# Serialization
binary_data = index.serialize()
# Save to file, database, etc.

# Deserialization
new_index = pyvsag.Index("hnsw", params)
new_index.deserialize(binary_data)
```

**Key Differences from C++:**
- Direct NumPy array support (no explicit Dataset construction)
- Snake_case method names (`knn_search` vs `KnnSearch`)
- Python exceptions instead of `tl::expected` error handling
- Automatic memory management (no manual pointer handling)

**Sources:** [README.md:60-64](), [examples/python/ (referenced)](), [python_bindings/ (directory)]()

---

## Complete C++ Example

This example demonstrates the full workflow: create, build, search, serialize, deserialize.

```cpp
#include <vsag/vsag.h>
#include <iostream>
#include <fstream>
#include <vector>
#include <random>

int main() {
    // 1. Configure and create index
    std::string params = R"({
        "dim": 128,
        "dtype": "float32",
        "metric_type": "l2",
        "hnsw": {
            "max_degree": 16,
            "ef_construction": 200
        }
    })";
    
    auto index_result = vsag::Factory::CreateIndex("hnsw", params);
    if (!index_result.has_value()) {
        std::cerr << "Failed to create index: " << index_result.error().message << std::endl;
        return 1;
    }
    auto index = index_result.value();
    
    // 2. Generate and build dataset
    int64_t num_vectors = 10000;
    int64_t dim = 128;
    
    std::vector<int64_t> ids(num_vectors);
    std::vector<float> vectors(num_vectors * dim);
    
    std::mt19937 rng(42);
    std::uniform_real_distribution<float> dist(0.0f, 1.0f);
    
    for (int64_t i = 0; i < num_vectors; ++i) {
        ids[i] = i;
        for (int64_t d = 0; d < dim; ++d) {
            vectors[i * dim + d] = dist(rng);
        }
    }
    
    auto dataset = vsag::Dataset::Make();
    dataset->NumElements(num_vectors)
           ->Dim(dim)
           ->Ids(ids.data())
           ->Float32Vectors(vectors.data())
           ->Owner(false);
    
    auto build_result = index->Build(dataset);
    if (!build_result.has_value()) {
        std::cerr << "Failed to build index: " << build_result.error().message << std::endl;
        return 1;
    }
    
    std::cout << "Built index with " << num_vectors << " vectors" << std::endl;
    
    // 3. Search
    std::vector<float> query_vector(dim);
    for (int64_t d = 0; d < dim; ++d) {
        query_vector[d] = dist(rng);
    }
    
    auto query = vsag::Dataset::Make();
    query->NumElements(1)->Dim(dim)->Float32Vectors(query_vector.data())->Owner(false);
    
    std::string search_params = R"({"hnsw": {"ef_search": 100}})";
    int64_t k = 10;
    
    auto search_result = index->KnnSearch(query, k, search_params);
    if (!search_result.has_value()) {
        std::cerr << "Search failed: " << search_result.error().message << std::endl;
        return 1;
    }
    
    auto result_dataset = search_result.value();
    const int64_t* result_ids = result_dataset->GetIds();
    const float* distances = result_dataset->GetDistances();
    int64_t count = result_dataset->GetDim();
    
    std::cout << "Top " << count << " results:" << std::endl;
    for (int64_t i = 0; i < count; ++i) {
        std::cout << "  ID=" << result_ids[i] << ", distance=" << distances[i] << std::endl;
    }
    
    // 4. Serialize to file
    std::fstream out_stream("index.bin", std::ios::out | std::ios::binary);
    auto serialize_result = index->Serialize(out_stream);
    out_stream.close();
    
    if (!serialize_result.has_value()) {
        std::cerr << "Serialization failed" << std::endl;
        return 1;
    }
    std::cout << "Index serialized to index.bin" << std::endl;
    
    // 5. Deserialize and search again
    auto new_index = vsag::Factory::CreateIndex("hnsw", params).value();
    
    std::fstream in_stream("index.bin", std::ios::in | std::ios::binary);
    auto deserialize_result = new_index->Deserialize(in_stream);
    in_stream.close();
    
    if (!deserialize_result.has_value()) {
        std::cerr << "Deserialization failed" << std::endl;
        return 1;
    }
    
    auto verify_result = new_index->KnnSearch(query, k, search_params);
    std::cout << "Verified: restored index returned " << verify_result.value()->GetDim() 
              << " results" << std::endl;
    
    return 0;
}
```

**Compilation:**
```bash
g++ -std=c++11 example.cpp -o example -lvsag
```

**Sources:** [examples/cpp/101_index_hnsw.cpp (referenced)](), [tests/test_index_old.cpp:20-75]()

---

## Error Handling Patterns

VSAG uses `tl::expected<T, Error>` for error handling, avoiding exceptions in performance-critical paths.

**Checking for Errors:**
```cpp
auto result = index->KnnSearch(query, k, params);

if (result.has_value()) {
    // Success path
    auto dataset = result.value();
} else {
    // Error path
    const vsag::Error& error = result.error();
    std::cerr << "Error type: " << static_cast<int>(error.type) << std::endl;
    std::cerr << "Message: " << error.message << std::endl;
}
```

**Common Error Types:**
- `ErrorType::INVALID_ARGUMENT`: Invalid parameters, dimensions mismatch, k ≤ 0
- `ErrorType::WRONG_STATUS`: Operating on destroyed or invalid index
- `ErrorType::READ_ERROR`: Deserialization failure (corrupt data, version mismatch)
- `ErrorType::NO_ENOUGH_MEMORY`: Memory allocation failure
- `ErrorType::UNSUPPORTED_INDEX_OPERATION`: Operation not supported (e.g., Add on static HNSW)

**Sources:** [include/vsag/errors.h (referenced)](), [src/index/hnsw.cpp:107-110](), [src/index/hnsw_test.cpp:76-86]()

---

## Summary Table: API Quick Reference

| Operation | C++ Method | Python Method | Returns |
|-----------|-----------|---------------|---------|
| Create Index | `Factory::CreateIndex(type, params)` | `pyvsag.Index(type, params)` | `expected<Index, Error>` / Index |
| Build | `index->Build(dataset)` | `index.build(vectors, ids)` | `expected<vector<int64_t>, Error>` / list |
| Add Vectors | `index->Add(dataset)` | `index.add(vectors, ids)` | `expected<vector<int64_t>, Error>` / list |
| KNN Search | `index->KnnSearch(query, k, params)` | `index.knn_search(query, k, params)` | `expected<DatasetPtr, Error>` / tuple |
| Range Search | `index->RangeSearch(query, radius, params)` | `index.range_search(query, radius, params)` | `expected<DatasetPtr, Error>` / tuple |
| Serialize | `index->Serialize()` | `index.serialize()` | `expected<BinarySet, Error>` / bytes |
| Serialize Stream | `index->Serialize(ostream)` | N/A | `expected<void, Error>` |
| Deserialize | `index->Deserialize(binaryset)` | `index.deserialize(bytes)` | `expected<void, Error>` / None |
| Deserialize Stream | `index->Deserialize(istream)` | N/A | `expected<void, Error>` |

**Sources:** [include/vsag/index.h (referenced)](), [README.md:60-64]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/vsag/filter.h](include/vsag/filter.h)
- [include/vsag/index.h](include/vsag/index.h)
- [include/vsag/index_features.h](include/vsag/index_features.h)
- [src/algorithm/hgraph.cpp](src/algorithm/hgraph.cpp)
- [src/algorithm/hgraph.h](src/algorithm/hgraph.h)
- [src/algorithm/inner_index_interface.cpp](src/algorithm/inner_index_interface.cpp)
- [src/algorithm/inner_index_interface.h](src/algorithm/inner_index_interface.h)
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
- [src/index/index_impl.h](src/index/index_impl.h)
- [tests/test_hgraph.cpp](tests/test_hgraph.cpp)
- [tests/test_index.cpp](tests/test_index.cpp)
- [tests/test_index.h](tests/test_index.h)
- [tests/test_sindi.cpp](tests/test_sindi.cpp)

</details>



This page documents advanced VSAG capabilities beyond basic index construction and search. These features enable precision tuning, specialized search modes, filtering, concurrency, and distributed index management.

For basic index operations, see [Basic Usage Examples](#7.1). For performance optimization strategies, see [Performance Tuning Guide](#7.3).

---

## Reordering for Precision

Reordering is a two-tier precision enhancement technique that trades memory for improved recall. The index stores vectors in two quantization formats: a fast approximate representation for initial candidate selection, and a precise representation for final reranking.

### Architecture

```mermaid
graph TB
    Query["Query Vector"]
    
    subgraph "Phase 1: Fast Candidate Selection"
        BaseSearch["Search with base_codes_<br/>(e.g., SQ8, PQ)"]
        Candidates["Top ef_search * factor<br/>Candidates"]
    end
    
    subgraph "Phase 2: Precise Reranking"
        PreciseReorder["Recompute distances with<br/>precise_codes_ (e.g., FP32, FP16)"]
        FinalResults["Top k Results<br/>with Higher Precision"]
    end
    
    Query --> BaseSearch
    BaseSearch --> Candidates
    Candidates --> PreciseReorder
    PreciseReorder --> FinalResults
    
    BaseCodeStorage["FlattenInterface base_codes_<br/>Fast Quantization"]
    PreciseCodeStorage["FlattenInterface precise_codes_<br/>High Precision"]
    
    BaseSearch -.uses.-> BaseCodeStorage
    PreciseReorder -.uses.-> PreciseCodeStorage
```

**Diagram: Two-Tier Reordering Pipeline**

Sources: [src/algorithm/hgraph.cpp:62-65](), [src/algorithm/hgraph.cpp:394-396](), [src/algorithm/ivf.cpp:258-262](), [src/algorithm/ivf.cpp:462-466]()

### Configuration

Reordering is enabled by specifying both `base_quantization_type` and `precise_quantization_type`:

| Parameter | Type | Description |
|-----------|------|-------------|
| `use_reorder` | bool | Enable reordering (automatically true if both quantizers specified) |
| `base_quantization_type` | string | Fast quantizer: `"sq8"`, `"sq4_uniform"`, `"pq"`, `"rabitq"` |
| `precise_quantization_type` | string | Precise quantizer: `"fp32"`, `"fp16"`, `"bf16"`, `"sq8_uniform"` |
| `factor` | float | Candidate expansion factor (search parameter, default 4.0) |

**HGraph Example**:
```json
{
  "index_param": {
    "base_quantization_type": "sq8",
    "precise_quantization_type": "fp32",
    "use_reorder": true
  }
}
```

**IVF Example**:
```json
{
  "index_param": {
    "base_quantization_type": "pq",
    "base_pq_dim": 64,
    "precise_quantization_type": "fp16",
    "use_reorder": true
  }
}
```

**SINDI Example** (Sparse Vectors):
```json
{
  "dtype": "sparse",
  "metric_type": "ip",
  "index_param": {
    "use_reorder": true
  }
}
```

For SINDI sparse vector indexes, reordering uses the `rerank_flat_index_` member [src/algorithm/sindi/sindi.cpp:43-46]() to store uncompressed sparse vectors. During search, candidates are first selected using inverted lists, then reranked using exact inner product calculations [src/algorithm/sindi/sindi.cpp:216-252]().

Sources: [src/algorithm/hgraph.cpp:62-81](), [src/algorithm/ivf.cpp:258-262](), [src/algorithm/sindi/sindi.cpp:33-46](), [src/algorithm/sindi/sindi.cpp:216-252](), [tests/test_hgraph.cpp:140-169](), [tests/test_ivf.cpp:134-183](), [tests/test_sindi.cpp:163-179]()

### Implementation Details

The reordering process occurs in `FlattenReorder::Reorder()`:

1. **Candidate Selection**: Initial search retrieves `k * factor` candidates using `base_codes_`
2. **Distance Recomputation**: For each candidate, recompute distance using `precise_codes_`
3. **Re-sorting**: Sort candidates by precise distance and return top `k`

Memory overhead: `element_count * (base_code_size + precise_code_size)` bytes.

Sources: [src/algorithm/hgraph.cpp:394-396](), [src/impl/reorder/flatten_reorder.h:28-47](), [src/algorithm/ivf.cpp:462-476]()

---

## Conjugate Graph Feedback (HNSW)

Conjugate graph is a dynamic edge enhancement mechanism for HNSW that learns from search queries to improve future recall. When enabled, the system maintains a secondary graph that records query-result relationships and uses them to expand search results.

### How It Works

```mermaid
graph LR
    subgraph "Standard HNSW Search"
        Query["Query Q"]
        HNSWGraph["HNSW Graph<br/>Traversal"]
        InitialResults["Initial k Results"]
    end
    
    subgraph "Conjugate Enhancement"
        ConjugateGraph["ConjugateGraph<br/>Query-Result Edges"]
        EnhanceResults["EnhanceResult()<br/>Add Related Vectors"]
        FinalResults["Enhanced k Results"]
    end
    
    subgraph "Feedback Loop"
        FeedbackAPI["Index.Feedback()<br/>Update Graph"]
        GlobalOptimum["Global Optimum Tag"]
    end
    
    Query --> HNSWGraph
    HNSWGraph --> InitialResults
    InitialResults --> EnhanceResults
    ConjugateGraph -.provides edges.-> EnhanceResults
    EnhanceResults --> FinalResults
    
    FinalResults --> FeedbackAPI
    GlobalOptimum --> FeedbackAPI
    FeedbackAPI --> ConjugateGraph
```

**Diagram: Conjugate Graph Enhancement Flow**

Sources: [src/index/hnsw.cpp:314-358](), [src/impl/conjugate_graph.h:24-56]()

### Configuration and Usage

**Build Parameters**:
```json
{
  "hnsw": {
    "use_conjugate_graph": true
  }
}
```

**Search with Conjugate Graph**:
```json
{
  "hnsw": {
    "ef_search": 200,
    "use_conjugate_graph_search": true
  }
}
```

**Feedback After Search**:
```cpp
auto search_result = index->KnnSearch(query, k, search_params);

// Provide feedback to improve future searches
// global_optimum_tag_id: the ID of the known best result (ground truth)
uint32_t edges_added = index->Feedback(query, k, search_params, global_optimum_tag_id);
```

The `Feedback()` method updates the conjugate graph with edges from the query to the global optimum, improving recall for similar queries.

Sources: [src/index/hnsw.cpp:72-74](), [src/index/hnsw.cpp:314-358](), [include/vsag/index.h:259-270]()

### Key Classes

- **`ConjugateGraph`**: Stores query-result edges in `conjugate_graph_` member [src/impl/conjugate_graph.h:24-56]()
- **`EnhanceResult()`**: Expands initial results using conjugate edges [src/index/hnsw.cpp:349-357]()
- **`Feedback()`**: Updates conjugate graph with known optimal results [include/vsag/index.h:259-270]()

---

## Attribute Filtering

Attribute filtering enables vector search with metadata constraints. VSAG supports attribute-based filtering through an inverted index structure that maps attribute values to vector IDs.

### Filter Types

```mermaid
graph TB
    subgraph "Filter API Types"
        IDFilter["ID-Based Filter<br/>std::function&lt;bool(int64_t)&gt;"]
        FilterObj["Filter Object<br/>vsag::Filter interface"]
        ExtraInfoFilter["Extra-Info Filter<br/>CheckValid(const char*)"]
    end
    
    subgraph "Internal Wrappers"
        BlackListFilter["BlackListFilter<br/>Wraps function"]
        InnerIdWrapperFilter["InnerIdWrapperFilter<br/>External→Internal ID"]
        ExtraInfoWrapperFilter["ExtraInfoWrapperFilter<br/>Accesses extra_infos_"]
    end
    
    subgraph "Storage"
        AttrInverted["AttributeInvertedInterface<br/>attr_filter_index_"]
        ExtraInfo["ExtraInfoInterface<br/>extra_infos_"]
        LabelTable["LabelTable<br/>ID Mapping"]
    end
    
    IDFilter --> BlackListFilter
    FilterObj --> BlackListFilter
    BlackListFilter --> InnerIdWrapperFilter
    BlackListFilter --> ExtraInfoWrapperFilter
    
    InnerIdWrapperFilter -.uses.-> LabelTable
    ExtraInfoWrapperFilter -.uses.-> ExtraInfo
    AttrInverted -.provides.-> InnerIdWrapperFilter
```

**Diagram: Attribute Filtering Architecture**

Sources: [src/algorithm/hgraph.cpp:332-339](), [src/impl/filter/filter_headers.h:1-50](), [src/datacell/attribute_inverted_interface.h:1-100]()

### Using Attribute Filters

**1. Enable Attribute Filtering in Index**:
```json
{
  "index_param": {
    "use_attribute_filter": true
  }
}
```

**2. Insert Vectors with Attributes**:
```cpp
auto dataset = vsag::Dataset::Make();
dataset->NumElements(num)
       ->Dim(dim)
       ->Ids(ids)
       ->Float32Vectors(vectors)
       ->AttributeSets(attribute_sets);  // Array of AttributeSet

index->Build(dataset);
```

**3. Search with ID-Based Filter**:
```cpp
auto filter_func = [](int64_t id) -> bool {
    return id % 2 == 0;  // Only even IDs
};

auto result = index->KnnSearch(query, k, search_params, filter_func);
```

**4. Search with Filter Object**:
```cpp
class MyFilter : public vsag::Filter {
public:
    bool CheckValid(int64_t id) const override {
        return id >= 1000 && id < 2000;
    }
    
    float ValidRatio() const override {
        return 0.1f;  // Hint: ~10% of vectors pass filter
    }
};

auto filter = std::make_shared<MyFilter>();
auto result = index->KnnSearch(query, k, search_params, filter);
```

**5. Filtering with Sparse Vectors (SINDI)**:

SINDI supports filtering through the same `FilterPtr` interface. The filter is internally wrapped in `InnerIdWrapperFilter` to map external IDs to internal window-based IDs [src/algorithm/sindi/sindi.cpp:160-164]():

```cpp
auto sparse_query = vsag::Dataset::Make();
sparse_query->NumElements(1)->SparseVectors(sparse_vectors);

auto filter = std::make_shared<MyFilter>();
auto result = index->KnnSearch(sparse_query, k, search_params, filter);
```

The SINDI search implementation scans term inverted lists and applies the filter during heap insertion [src/datacell/sparse_term_datacell.cpp:113-214]().

Sources: [tests/test_index.cpp:491-523](), [src/algorithm/hgraph.cpp:332-339](), [src/algorithm/ivf.cpp:419-423](), [src/algorithm/sindi/sindi.cpp:124-169](), [src/datacell/sparse_term_datacell.cpp:113-214]()

### Extra-Info Filtering

For filters based on auxiliary metadata (not just IDs), enable `use_extra_info_filter` in search parameters:

```json
{
  "hgraph": {
    "ef_search": 200,
    "use_extra_info_filter": true
  }
}
```

This bypasses ID mapping and directly checks the extra info buffer stored with each vector.

Sources: [src/algorithm/hgraph.cpp:334-338](), [tests/test_hgraph.cpp:262-283]()

### Attribute Update

Update attributes without rebuilding the index:

```cpp
AttributeSet new_attrs;
new_attrs.insert("category");
new_attrs.insert("priority");

index->UpdateAttribute(vector_id, new_attrs);

// Or specify original attributes for efficiency
index->UpdateAttribute(vector_id, new_attrs, origin_attrs);
```

Sources: [src/algorithm/ivf.cpp:535-546](), [include/vsag/index.h:169-181]()

---

## Iterator Filtering

Iterator filtering allows paginated filtered search, retrieving results across multiple calls while maintaining search state.

### Usage Pattern

```mermaid
sequenceDiagram
    participant User
    participant Index
    participant IteratorContext
    participant SearchState["Search State<br/>(VisitedList, Heap)"]
    
    User->>Index: KnnSearch(query, k1, params, filter, ctx=nullptr, false)
    Index->>IteratorContext: Create new IteratorFilterContext
    IteratorContext->>SearchState: Initialize state
    Index->>SearchState: Perform search
    Index-->>User: First k1 results, ctx updated
    
    User->>Index: KnnSearch(query, k2, params, filter, ctx, false)
    Index->>SearchState: Continue search with existing state
    Index-->>User: Next k2 results, ctx updated
    
    User->>Index: KnnSearch(query, k3, params, filter, ctx, true)
    Note over Index,SearchState: is_last_filter=true:<br/>no new search, drain heap
    Index-->>User: Final k3 results
    
    User->>IteratorContext: delete ctx
```

**Diagram: Iterator Filtering Sequence**

Sources: [src/algorithm/hgraph.cpp:301-429](), [src/index/iterator_filter.h:30-80]()

### Example Code

```cpp
vsag::IteratorContext* iter_ctx = nullptr;
std::vector<int64_t> all_ids;

auto filter = std::make_shared<MyFilter>();

// First batch
auto result1 = index->KnnSearch(query, 10, search_params, filter, iter_ctx, false);
append_ids(all_ids, result1);

// Second batch (continues search)
auto result2 = index->KnnSearch(query, 10, search_params, filter, iter_ctx, false);
append_ids(all_ids, result2);

// Final batch (drains remaining results)
auto result3 = index->KnnSearch(query, 10, search_params, filter, iter_ctx, true);
append_ids(all_ids, result3);

delete iter_ctx;  // Clean up
```

**Key Points**:
- `iter_ctx` starts as `nullptr`, index creates `IteratorFilterContext` on first call
- `is_last_filter=false`: continues graph search
- `is_last_filter=true`: only drains heap, no new search
- User must `delete iter_ctx` when done

Sources: [tests/test_index.cpp:526-595](), [src/algorithm/hgraph.cpp:341-429]()

---

## Range Search

Range search retrieves all vectors within a distance threshold, unlike KNN which retrieves exactly `k` neighbors.

### API Comparison

| Feature | KNN Search | Range Search |
|---------|-----------|--------------|
| **Criteria** | Top k nearest neighbors | Distance ≤ radius |
| **Result Count** | Exactly k (or fewer if filtered) | Variable (0 to all vectors) |
| **Parameters** | `k`, `ef_search` | `radius`, `limited_size` |
| **Use Case** | Fixed-size neighbor sets | Similarity threshold queries |

### Usage

```cpp
float radius = 0.5f;       // Distance threshold
int64_t limited_size = 100; // Optional: cap result count (-1 for unlimited)

auto result = index->RangeSearch(query, radius, search_params, limited_size);

int64_t found_count = result.value()->GetDim();  // Actual result count
const int64_t* ids = result.value()->GetIds();
const float* distances = result.value()->GetDistances();
```

**Search Parameters**:
```json
{
  "hgraph": {
    "ef_search": 200
  }
}
```

Sources: [src/algorithm/hgraph.cpp:532-619](), [src/algorithm/ivf.cpp:479-508](), [include/vsag/index.h:219-233]()

### With Filtering

Range search supports ID-based and extra-info filters:

```cpp
auto filter_func = [](int64_t id) -> bool {
    return id > 1000;
};

auto result = index->RangeSearch(query, radius, search_params, filter_func, limited_size);
```

SINDI also supports range search with filtering [src/algorithm/sindi/sindi.cpp:283-317](). The implementation uses `InnerSearchMode::RANGE_SEARCH` template mode to collect all results within the radius threshold rather than a fixed `k` count [src/datacell/sparse_term_datacell.cpp:48-87]().

Sources: [tests/test_index.cpp:445-489](), [src/algorithm/hgraph.cpp:537-540](), [src/algorithm/sindi/sindi.cpp:283-317](), [src/datacell/sparse_term_datacell.cpp:48-87]()

### Internal Implementation

Range search parameters in `InnerSearchParam`:

- `search_mode = RANGE_SEARCH` [src/impl/inner_search_param.h:40-70]()
- `radius`: distance threshold [src/impl/inner_search_param.h:54]()
- `range_search_limit_size`: maximum results [src/impl/inner_search_param.h:60]()
- `consider_duplicate`: allows duplicate IDs (for HGraph with multiple entries per vector) [src/algorithm/hgraph.cpp:582]()

The searcher continues until the candidate pool is exhausted or the limit is reached.

Sources: [src/algorithm/hgraph.cpp:559-619](), [src/impl/searcher/basic_searcher.cpp:200-300]()

---

## Concurrent Operations

VSAG indexes support concurrent reads and writes through hierarchical locking mechanisms. Different indexes have different concurrency guarantees.

### Concurrency Model

```mermaid
graph TB
    subgraph "Lock Hierarchy (Outer to Inner)"
        GlobalMutex["global_mutex_<br/>std::shared_mutex<br/>Protects structural changes"]
        AddMutex["add_mutex_<br/>std::shared_mutex<br/>Serializes additions"]
        LabelLookupMutex["label_lookup_mutex_<br/>std::shared_mutex<br/>Protects label_table_"]
        PointsMutex["PointsMutex<br/>Per-node fine-grained locks<br/>Protects individual nodes"]
    end
    
    subgraph "Concurrent Operations"
        Search1["Search Thread 1"]
        Search2["Search Thread 2"]
        AddThread["Add Thread"]
        RemoveThread["Remove Thread"]
    end
    
    Search1 --> GlobalMutex
    Search2 --> GlobalMutex
    AddThread --> AddMutex
    RemoveThread --> GlobalMutex
    
    GlobalMutex --> LabelLookupMutex
    AddMutex --> LabelLookupMutex
    LabelLookupMutex --> PointsMutex
    
    Note1["Shared lock:<br/>Multiple reads OK"]
    Note2["Exclusive lock:<br/>Single writer"]
```

**Diagram: VSAG Locking Hierarchy**

Sources: [src/algorithm/hgraph.h:357-359](), [src/algorithm/hgraph.cpp:199](), [src/algorithm/hgraph.cpp:238]()

### Supported Concurrent Operations

| Index Type | Concurrent Search | Concurrent Add | Concurrent Add+Search | Concurrent Remove |
|------------|-------------------|----------------|----------------------|-------------------|
| HGraph | ✓ | ✓ | ✓ | ✓ |
| HNSW | ✓ | ✓ | ✓ | ✓ |
| IVF | ✓ | ✓ | Limited | ✗ |
| BruteForce | ✓ | ✓ | ✓ | ✓ |
| DiskANN | ✓ | ✗ | ✗ | ✗ |

Check feature support:
```cpp
bool supports_concurrent_add = index->CheckFeature(vsag::SUPPORT_ADD_CONCURRENT);
bool supports_concurrent_search = index->CheckFeature(vsag::SUPPORT_SEARCH_CONCURRENT);
```

Sources: [src/algorithm/hgraph.cpp:1067-1075](), [src/index/hnsw.cpp:100-110](), [src/algorithm/ivf.cpp:284-299]()

### Concurrent Search Example

```cpp
std::vector<std::thread> threads;
for (int t = 0; t < num_threads; ++t) {
    threads.emplace_back([&index, &queries, t]() {
        for (int i = t; i < queries->GetNumElements(); i += num_threads) {
            auto query = get_one_query(queries, i);
            auto result = index->KnnSearch(query, k, search_params);
            // Process result
        }
    });
}

for (auto& thread : threads) {
    thread.join();
}
```

Sources: [tests/test_index.cpp:976-1012]()

### Concurrent Add and Search

```cpp
std::atomic<bool> keep_searching{true};

// Search thread
auto search_thread = std::thread([&]() {
    while (keep_searching) {
        auto result = index->KnnSearch(query, k, params);
        // Process results
    }
});

// Add thread
auto add_thread = std::thread([&]() {
    for (int i = 0; i < batch_count; ++i) {
        auto batch = get_batch(i);
        index->Add(batch);
    }
    keep_searching = false;
});

add_thread.join();
search_thread.join();
```

Sources: [tests/test_index.cpp:1113-1172]()

### Thread Safety Guarantees

**Search Operations** (shared locks):
- Multiple threads can search simultaneously
- `global_mutex_` taken in shared mode
- No interference between searches

**Add Operations** (exclusive locks):
- `add_mutex_` serializes additions
- `label_lookup_mutex_` protects ID table
- `PointsMutex` protects per-node data during graph updates

**Critical Sections**:
```cpp
// Example from HGraph::Add
{
    std::scoped_lock lock(this->add_mutex_);
    inner_id = this->get_unique_inner_ids(1).at(0);
    this->resize(new_count);
}

{
    std::scoped_lock label_lock(this->label_lookup_mutex_);
    this->label_table_->Insert(inner_id, label);
}
```

Sources: [src/algorithm/hgraph.cpp:199](), [src/algorithm/hgraph.cpp:238](), [src/algorithm/hgraph.cpp:245-248]()

### PointsMutex (Fine-Grained Locking)

`PointsMutex` is an array of mutexes, one per node, enabling concurrent updates to different nodes:

```cpp
// Lock only the specific node being updated
vsag::LockGuard lock(points_locks_, internal_id);
// Modify node's neighbors
```

This allows multiple threads to add/update different nodes simultaneously without global contention.

Sources: [src/utils/lock_strategy.h:30-60](), [src/algorithm/hnswlib/hnswalg.cpp:296-307]()

---

## Merge Operations

Merge operations combine multiple independently-built indexes into a single unified index, enabling distributed index construction.

### Merge Architecture

```mermaid
graph TB
    subgraph "Distributed Build"
        Data1["Data Shard 1"]
        Data2["Data Shard 2"]
        Data3["Data Shard 3"]
        
        Index1["Index 1<br/>Build(shard1)"]
        Index2["Index 2<br/>Build(shard2)"]
        Index3["Index 3<br/>Build(shard3)"]
        
        Data1 --> Index1
        Data2 --> Index2
        Data3 --> Index3
    end
    
    subgraph "Merge Phase"
        MergeUnits["Vector&lt;MergeUnit&gt;<br/>index + id_map_func"]
        TargetIndex["Target Index<br/>Merge(merge_units)"]
        
        Index1 --> MergeUnits
        Index2 --> MergeUnits
        Index3 --> MergeUnits
        MergeUnits --> TargetIndex
    end
    
    subgraph "ID Mapping"
        IdMapFunc["IdMapFunction<br/>(old_id) → (valid, new_id)"]
        GlobalIdSpace["Global ID Space<br/>Unified IDs"]
        
        MergeUnits --> IdMapFunc
        IdMapFunc --> GlobalIdSpace
    end
    
    FinalIndex["Merged Index<br/>Unified Search"]
    TargetIndex --> FinalIndex
```

**Diagram: Distributed Build and Merge**

Sources: [src/algorithm/ivf.cpp:516-523](), [include/vsag/index.h:41-44](), [tests/test_index.cpp:1219-1285]()

### MergeUnit Structure

```cpp
struct MergeUnit {
    IndexPtr index = nullptr;           // Source index to merge
    IdMapFunction id_map_func = nullptr; // Optional ID remapping
};

// IdMapFunction signature:
// Returns: (bool valid, int64_t new_id)
using IdMapFunction = std::function<std::tuple<bool, int64_t>(int64_t old_id)>;
```

Sources: [include/vsag/index.h:41-44]()

### Basic Merge Example

```cpp
// Create target index
auto target_index = vsag::Factory::CreateIndex("ivf", build_params);

// Build source indexes on different shards
auto index1 = build_index_on_shard(shard1);
auto index2 = build_index_on_shard(shard2);

// Prepare merge units
std::vector<vsag::MergeUnit> merge_units;
merge_units.push_back({index1, nullptr});  // No ID remapping
merge_units.push_back({index2, nullptr});

// Perform merge
target_index->Merge(merge_units);
```

Sources: [tests/test_index.cpp:1219-1245]()

### Merge with ID Remapping

When source indexes have overlapping or conflicting IDs, use ID mapping functions:

```cpp
std::vector<vsag::MergeUnit> merge_units;

// First index: IDs 0-999
merge_units.push_back({
    index1,
    [](int64_t old_id) -> std::tuple<bool, int64_t> {
        return {true, old_id};  // Keep original IDs
    }
});

// Second index: Remap IDs 0-999 to 1000-1999
merge_units.push_back({
    index2,
    [](int64_t old_id) -> std::tuple<bool, int64_t> {
        return {true, old_id + 1000};  // Shift ID space
    }
});

// Third index: Filter and remap
merge_units.push_back({
    index3,
    [](int64_t old_id) -> std::tuple<bool, int64_t> {
        if (old_id % 2 == 0) {
            return {true, old_id + 2000};  // Even IDs only
        }
        return {false, 0};  // Skip odd IDs
    }
});

target_index->Merge(merge_units);
```

The ID mapping function returns `(valid, new_id)`:
- `valid=true`: include this vector with `new_id`
- `valid=false`: skip this vector

Sources: [tests/test_index.cpp:1246-1285]()

### Supported Index Types

| Index Type | Supports Merge | Notes |
|------------|----------------|-------|
| IVF | ✓ | Merges buckets and vectors |
| HGraph | ✓ | Merges graphs and label tables |
| HNSW | ✗ | Not supported |
| DiskANN | ✗ | Not supported |
| BruteForce | ✓ | Merges flat vector arrays |

Check support:
```cpp
bool can_merge = index->CheckFeature(vsag::SUPPORT_MERGE_INDEX);
```

Sources: [src/algorithm/ivf.cpp:284-342](), [src/algorithm/hgraph.cpp:1067-1092]()

### Implementation Details

**IVF Merge Process** [src/algorithm/ivf.cpp:516-523]():
1. Unpack source index buckets
2. For each vector in source:
   - Apply ID mapping function
   - Insert vector into target bucket
   - Update location map
3. Rebuild inverted indexes if using attribute filtering

**Memory Considerations**:
- Merge operates in-memory; ensure sufficient RAM for target index
- Source indexes remain unchanged
- Use `EstimateMemory()` to plan capacity

Sources: [src/algorithm/ivf.cpp:516-523](), [src/algorithm/ivf.cpp:625-650](), [src/algorithm/inner_index_interface.cpp:356-388]()

---

## Feature Availability Matrix

This table summarizes which advanced features are supported by each index type:

| Feature | HGraph | HNSW | IVF | DiskANN | Pyramid | BruteForce |
|---------|--------|------|-----|---------|---------|------------|
| **Reordering** | ✓ | ✗ | ✓ | ✓ | ✓ | ✗ |
| **Conjugate Graph** | ✗ | ✓ | ✗ | ✗ | ✗ | ✗ |
| **Attribute Filtering** | ✓ | ✗ | ✓ | ✗ | ✓ | ✓ |
| **Range Search** | ✓ | ✓ | ✓ | ✗ | ✓ | ✓ |
| **Iterator Filtering** | ✓ | ✓ | ✗ | ✗ | ✗ | ✗ |
| **Concurrent Search** | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| **Concurrent Add** | ✓ | ✓ | ✓ | ✗ | ✓ | ✓ |
| **Merge** | ✓ | ✗ | ✓ | ✗ | ✗ | ✓ |

Check features programmatically:
```cpp
if (index->CheckFeature(vsag::SUPPORT_KNN_SEARCH_WITH_ID_FILTER)) {
    // Use filtered search
}
```

Sources: [src/algorithm/hgraph.cpp:1067-1092](), [src/index/hnsw.cpp:100-123](), [src/algorithm/ivf.cpp:284-343](), [include/vsag/index_features.h:20-60]()

---

# Page: Performance Tuning

# Performance Tuning Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/vsag/index.h](include/vsag/index.h)
- [include/vsag/index_features.h](include/vsag/index_features.h)
- [src/algorithm/hgraph.cpp](src/algorithm/hgraph.cpp)
- [src/algorithm/hgraph.h](src/algorithm/hgraph.h)
- [src/algorithm/inner_index_interface.cpp](src/algorithm/inner_index_interface.cpp)
- [src/algorithm/inner_index_interface.h](src/algorithm/inner_index_interface.h)
- [src/index/index_impl.h](src/index/index_impl.h)
- [src/quantization/computer.h](src/quantization/computer.h)
- [src/quantization/fp32_quantizer.h](src/quantization/fp32_quantizer.h)
- [src/quantization/fp32_quantizer_test.cpp](src/quantization/fp32_quantizer_test.cpp)
- [src/quantization/quantizer.h](src/quantization/quantizer.h)
- [src/quantization/quantizer_test.h](src/quantization/quantizer_test.h)
- [src/simd/CMakeLists.txt](src/simd/CMakeLists.txt)
- [src/simd/avx.cpp](src/simd/avx.cpp)
- [src/simd/avx2.cpp](src/simd/avx2.cpp)
- [src/simd/avx512.cpp](src/simd/avx512.cpp)
- [src/simd/fp32_simd.h](src/simd/fp32_simd.h)
- [src/simd/generic.cpp](src/simd/generic.cpp)
- [src/simd/simd.h](src/simd/simd.h)
- [src/simd/sse.cpp](src/simd/sse.cpp)
- [tests/test_hgraph.cpp](tests/test_hgraph.cpp)
- [tests/test_index.cpp](tests/test_index.cpp)
- [tests/test_index.h](tests/test_index.h)

</details>



## Purpose and Scope

This guide provides comprehensive information for tuning VSAG indexes to achieve optimal performance. It covers parameter selection, quantization strategies, SIMD optimization, and benchmarking methodologies for production deployments.

**Related pages:**
- For index algorithm details, see [Index Algorithms](#2)
- For basic usage patterns, see [Basic Usage Examples](#7.1)
- For advanced features, see [Advanced Features](#7.2)

---

## Performance Trade-offs Overview

VSAG performance tuning involves balancing three primary dimensions:

| Dimension | Description | Key Parameters |
|-----------|-------------|----------------|
| **Recall** | Search accuracy (percentage of true nearest neighbors found) | `ef_search`, `ef_construction`, `max_degree` |
| **Throughput (QPS)** | Queries per second | `ef_search`, quantization type, parallelism |
| **Memory Usage** | RAM consumption | quantization type, `max_degree`, graph storage |
| **Build Time** | Index construction time | `build_thread_count`, graph type, quantization |

According to benchmark results, HGraph achieves 2x faster QPS than the previous state-of-the-art (Glass) and 4x faster than HNSWLIB at 90% recall on the GIST-960-euclidean dataset.

**Sources:** [README.md:26-32]()

---

## Index Selection Guide

```mermaid
graph TB
    Start["Start: Choose Index Type"]
    
    DataSize{"Dataset Size?"}
    MemoryFit{"Fits in Memory?"}
    UpdateFreq{"Frequent Updates?"}
    Sparse{"Sparse Vectors?"}
    
    HGraph["HGraph<br/>Best Overall<br/>243.77 importance"]
    HNSW["HNSW<br/>Simple & Reliable<br/>104.45 importance"]
    DiskANN["DiskANN<br/>Disk-Based<br/>33.59 importance"]
    IVF["IVF<br/>Partition-Based<br/>106.83 importance"]
    SINDI["SINDI<br/>Sparse Vector Index<br/>50.27 importance"]
    BruteForce["BruteForce<br/>Ground Truth<br/>106.83 importance"]
    
    Start --> Sparse
    Sparse -->|"Yes"| SINDI
    Sparse -->|"No"| DataSize
    
    DataSize -->|"< 10M vectors"| MemoryFit
    DataSize -->|"> 10M vectors"| DiskANN
    
    MemoryFit -->|"Yes"| UpdateFreq
    MemoryFit -->|"No"| DiskANN
    
    UpdateFreq -->|"High"| HGraph
    UpdateFreq -->|"Low"| Choice{"Prefer?"}
    
    Choice -->|"Max Performance"| HGraph
    Choice -->|"Simplicity"| HNSW
    Choice -->|"Ground Truth"| BruteForce
    Choice -->|"Partitioning"| IVF
```

**Index Characteristics:**

| Index | Best For | Memory | Build Speed | Search Speed | Updates |
|-------|----------|--------|-------------|--------------|---------|
| **HGraph** | Production systems | Medium-High | Medium | **Fastest** | ✓ Concurrent |
| **HNSW** | Simple deployments | Medium | Fast | Fast | ✓ Add-only |
| **DiskANN** | Large datasets | Low (disk) | Slow | Medium | ✗ |
| **IVF** | Partitioned search | Low | Fast | Medium | ✓ |
| **SINDI** | Sparse vectors | Very Low | Fast | Fast | ✓ |

**Sources:** [src/algorithm/hgraph.h:48-379](), [README.md:21-32]()

---

## Build-Time Parameter Tuning

### HGraph Build Parameters

```mermaid
graph LR
    subgraph "Core Build Parameters"
        EfConst["ef_construction<br/>Default: 400"]
        MaxDeg["max_degree<br/>Default: 96"]
        Alpha["alpha<br/>Default: 1.2"]
        GraphType["graph_type<br/>NSW or ODescent"]
    end
    
    subgraph "Performance Impact"
        BuildTime["Build Time"]
        GraphQuality["Graph Quality"]
        SearchSpeed["Search Speed"]
    end
    
    EfConst -->|"Higher → Better"| GraphQuality
    EfConst -->|"Higher → Slower"| BuildTime
    
    MaxDeg -->|"Higher → Better"| SearchSpeed
    MaxDeg -->|"Higher → More"| MemUsage["Memory Usage"]
    
    Alpha -->|"1.0-1.5 optimal"| GraphQuality
    
    GraphType -->|"ODescent: Faster"| BuildTime
    GraphType -->|"NSW: Better"| SearchSpeed
```

**Parameter Details:**

| Parameter | Type | Range | Description | Default |
|-----------|------|-------|-------------|---------|
| `ef_construction` | int | 100-1000 | Search depth during build (higher = better graph, slower build) | 400 |
| `max_degree` | int | 32-128 | Maximum edges per node (higher = faster search, more memory) | 96 |
| `alpha` | float | 1.0-1.5 | Graph pruning factor (ODescent only) | 1.2 |
| `graph_type` | string | "nsw", "odescent" | Graph construction algorithm | "nsw" |
| `build_thread_count` | int | 1-64 | Parallel build threads | 5 |
| `graph_iter_turn` | int | 5-20 | ODescent iterations | 10 |
| `neighbor_sample_rate` | float | 0.1-0.5 | ODescent sampling rate | 0.3 |

**Example Configuration (High Quality):**

```json
{
  "index_param": {
    "ef_construction": 500,
    "max_degree": 96,
    "alpha": 1.2,
    "graph_type": "odescent",
    "build_thread_count": 16,
    "graph_iter_turn": 10,
    "neighbor_sample_rate": 0.3
  }
}
```

**Example Configuration (Fast Build):**

```json
{
  "index_param": {
    "ef_construction": 200,
    "max_degree": 64,
    "alpha": 1.0,
    "graph_type": "nsw",
    "build_thread_count": 32
  }
}
```

**Sources:** [src/algorithm/hgraph_parameter.h:32-69](), [src/algorithm/hgraph_parameter.cpp:101-118](), [tests/test_hgraph.cpp:137-169](), [src/constants.cpp:148-151]()

### HNSW Build Parameters

| Parameter | Type | Range | Description | Default |
|-----------|------|-------|-------------|---------|
| `ef_construction` | int | 100-500 | Build-time search depth | 200 |
| `max_degree` (M) | int | 16-64 | Connections per layer | 16 |
| `use_static` | bool | true/false | Static vs dynamic construction | false |
| `use_reversed_edges` | bool | true/false | Bidirectional edges | false |

**Sources:** [src/constants.cpp:99-104](), [include/vsag/constants.h:94-99]()

### DiskANN Build Parameters

| Parameter | Type | Range | Description | Default |
|-----------|------|-------|-------------|---------|
| `ef_construction` (L) | int | 75-150 | Build-time search width | 100 |
| `max_degree` (R) | int | 32-128 | Graph degree | 64 |
| `pq_sample_rate` | float | 0.1-0.5 | PQ training sample ratio | 0.3 |
| `pq_dims` | int | dim/2 to dim/8 | Product quantization dimensions | dim/2 |
| `use_opq` | bool | true/false | Optimized Product Quantization | false |
| `use_bsa` | bool | true/false | Beam Search Acceleration | false |

**Sources:** [src/constants.cpp:74-82](), [include/vsag/constants.h:70-78]()

### IVF Build Parameters

| Parameter | Type | Range | Description | Default |
|-----------|------|-------|-------------|---------|
| `buckets_count` | int | sqrt(N) to N/100 | Number of partitions | sqrt(N) |
| `ivf_train_type` | string | "random", "kmeans" | Centroid training method | "kmeans" |
| `use_residual` | bool | true/false | Store residuals | false |

**Sources:** [src/constants.cpp:181-186](), [include/vsag/constants.h:194-200]()

---

## Search-Time Parameter Tuning

### HGraph Search Parameters

```mermaid
graph TB
    Query["Query Vector"]
    
    EfSearch["ef_search<br/>Search beam width"]
    Factor["factor<br/>Topk multiplier"]
    Reorder["use_reorder<br/>Precision refinement"]
    Parallel["parallelism<br/>Thread count"]
    Timeout["timeout_ms<br/>Max search time"]
    
    RouteGraphs["Route Graphs<br/>Hierarchical Navigation"]
    BottomGraph["Bottom Graph<br/>Main Search"]
    BaseCode["base_codes_<br/>Fast approximation"]
    PreciseCode["precise_codes_<br/>Reordering"]
    
    Results["Ranked Results"]
    
    Query --> EfSearch
    EfSearch --> RouteGraphs
    EfSearch --> BottomGraph
    
    Factor -.->|"Multiplies topk"| BottomGraph
    Parallel -.->|"Multi-thread"| BottomGraph
    Timeout -.->|"Early stop"| BottomGraph
    
    RouteGraphs --> BottomGraph
    BottomGraph --> BaseCode
    
    BaseCode --> Reorder
    Reorder -->|"Yes"| PreciseCode
    Reorder -->|"No"| Results
    PreciseCode --> Results
```

**Parameter Tuning Table:**

| Parameter | Type | Range | Impact | Recommended Values |
|-----------|------|-------|--------|-------------------|
| `ef_search` | int | 10-1000 | **Primary recall control** | 50 (low), 100 (medium), 200+ (high) |
| `factor` | float | 0.5-10.0 | Multiplies effective topk | 1.0 (default), 2.0 (over-search) |
| `use_reorder` | bool | true/false | Enables precision refinement | true (high recall), false (speed) |
| `use_extra_info_filter` | bool | true/false | Filter by extra info | false (default) |
| `parallelism` | int | 1-32 | Search threads | 1 (latency), 4+ (throughput) |
| `timeout_ms` | int | 10-10000 | Max search time (ms) | - |

**ef_search Guidelines:**

- **For 90% recall:** ef_search = 50-100 (HGraph), 100-200 (HNSW)
- **For 95% recall:** ef_search = 100-200 (HGraph), 200-400 (HNSW)
- **For 99% recall:** ef_search = 200-500 (HGraph), 400-800 (HNSW)

**Example Search Configuration:**

```json
{
  "hgraph": {
    "ef_search": 200,
    "factor": 1.0,
    "use_reorder": true,
    "parallelism": 1
  }
}
```

**Sources:** [src/algorithm/hgraph.cpp:278-429](), [src/algorithm/hgraph_parameter.h:71-84](), [tests/test_hgraph.cpp:551-583](), [src/inner_string_params.h:162-164]()

### HNSW Search Parameters

| Parameter | Type | Range | Impact |
|-----------|------|-------|--------|
| `ef_search` | int | k to 1000 | Search beam width (must be ≥ k) |
| `use_conjugate_graph_search` | bool | true/false | Use conjugate graph for better recall |

**Sources:** [src/constants.cpp:99](), [include/vsag/constants.h:94]()

### DiskANN Search Parameters

| Parameter | Type | Range | Impact |
|-----------|------|-------|--------|
| `ef_search` | int | k to 500 | Search list size |
| `beam_search` | int | 2-8 | Beam width for disk I/O |
| `io_limit` | int | 10-1000 | Max I/O operations |
| `use_reorder` | bool | true/false | Rerank with full precision |

**Sources:** [src/constants.cpp:84-92](), [include/vsag/constants.h:89-92]()

### IVF Search Parameters

| Parameter | Type | Range | Impact |
|-----------|------|-------|--------|
| `scan_buckets_count` | int | 1 to buckets_count | Number of buckets to scan |
| `parallelism` | int | 1-32 | Search threads |

**Bucket Scanning Guidelines:**
- For 90% recall: scan 5-10% of buckets
- For 95% recall: scan 10-20% of buckets
- For 99% recall: scan 20-50% of buckets

**Sources:** [src/inner_string_params.h:162](), [tests/test_index.cpp:404-442]()

---

## Quantization Selection Guide

```mermaid
graph TB
    Start["Choose Quantization"]
    
    MemBudget{"Memory<br/>Budget?"}
    RecallReq{"Recall<br/>Requirement?"}
    Dim{"Vector<br/>Dimension?"}
    
    FP32["FP32<br/>No quantization<br/>Memory: 1.0x<br/>Recall: 99%+"]
    FP16["FP16/BF16<br/>Half precision<br/>Memory: 0.5x<br/>Recall: 98%+"]
    SQ8["SQ8/SQ8_UNIFORM<br/>8-bit scalar<br/>Memory: 0.25x<br/>Recall: 95%+"]
    SQ4["SQ4_UNIFORM<br/>4-bit scalar<br/>Memory: 0.125x<br/>Recall: 90%+"]
    PQ["PQ<br/>Product quantization<br/>Memory: configurable<br/>Recall: 85-95%"]
    RaBitQ["RaBitQ<br/>Advanced PQ<br/>Memory: very low<br/>Recall: 80-90%"]
    Reorder["Use Reordering?<br/>base_quantization +<br/>precise_quantization"]
    
    Start --> MemBudget
    
    MemBudget -->|"High"| RecallReq
    MemBudget -->|"Low"| Dim
    
    RecallReq -->|"99%+"| FP32
    RecallReq -->|"95%+"| SQ8
    RecallReq -->|"90%+"| SQ4
    
    Dim -->|"> 256"| RaBitQ
    Dim -->|"< 256"| PQ
    
    FP32 --> Done["Done"]
    FP16 --> Done
    SQ8 --> Reorder
    SQ4 --> Reorder
    PQ --> Reorder
    RaBitQ --> Reorder
    
    Reorder -->|"Yes: base=SQ8<br/>precise=FP32"| TwoTier["Two-Tier Precision"]
    Reorder -->|"No"| Done
    TwoTier --> Done
```

### Quantization Comparison Table

| Type | Memory | Recall | Build Time | Search Speed | Best For |
|------|--------|--------|------------|--------------|----------|
| **FP32** | 1.0x | 99%+ | Fast | Baseline | Baseline, small datasets |
| **FP16** | 0.5x | 98%+ | Fast | Fast | Memory-constrained, good recall |
| **BF16** | 0.5x | 98%+ | Fast | Fast | Similar to FP16 |
| **SQ8** | 0.25x | 95%+ | Fast | Very Fast | Balanced |
| **SQ8_UNIFORM** | 0.25x | 95%+ | Fast | Very Fast | Uniform distributions |
| **SQ4_UNIFORM** | 0.125x | 90%+ | Fast | Fastest | Low memory, acceptable recall |
| **PQ** | 0.03-0.25x | 85-95% | Medium | Fast | Large datasets, tunable |
| **RaBitQ** | Very low | 80-90% | Slow | Fast | Very large datasets (>256D) |

### Two-Tier Precision Strategy

VSAG supports a powerful two-tier precision approach where:
1. **Base codes** (fast quantization like SQ8) are used for approximate search
2. **Precise codes** (FP32/FP16) are used for reordering the top candidates

**Configuration Example:**

```json
{
  "index_param": {
    "use_reorder": true,
    "base_quantization_type": "sq8",
    "precise_quantization_type": "fp32"
  }
}
```

**Performance Impact:**
- Recall: Can achieve 99%+ recall with 2-tier approach
- Speed: 10-20% slower than single-tier due to reordering
- Memory: Approximately 1.25x of base quantization only

**Sources:** [src/algorithm/hgraph.cpp:62-81](), [tests/test_hgraph.cpp:97-109](), [src/inner_string_params.h:67-79]()

### Quantization Parameter Details

**SQ4_UNIFORM Parameters:**
- `sq4_uniform_trunc_rate`: Truncation rate for outliers (default: 0.0)

**PQ Parameters:**
- `pq_dim`: Subvector dimensions (typically dim/2 to dim/8)
- `pq_bits`: Bits per subvector (8 or 16)

**RaBitQ Parameters:**
- `rabitq_pca_dim`: PCA dimensions for transformation
- `rabitq_bits_per_dim_query`: Query quantization bits
- `rabitq_use_fht`: Use Fast Hadamard Transform

**Sources:** [src/constants.cpp:134-138](), [include/vsag/constants.h:145-149]()

---

## SIMD Optimization

### SIMD Hierarchy and Fallback Chain

```mermaid
graph LR
    Query["Distance Computation"]
    
    AVX512["AVX512<br/>Newest Intel"]
    AVX2["AVX2<br/>Modern Intel/AMD"]
    AVX["AVX<br/>Older Intel/AMD"]
    SSE["SSE<br/>Basic x86"]
    Generic["Generic C++<br/>Portable"]
    
    Query --> Check512{"CPU has<br/>AVX512?"}
    Check512 -->|"Yes"| AVX512
    Check512 -->|"No"| Check2{"CPU has<br/>AVX2?"}
    
    Check2 -->|"Yes"| AVX2
    Check2 -->|"No"| CheckAVX{"CPU has<br/>AVX?"}
    
    CheckAVX -->|"Yes"| AVX
    CheckAVX -->|"No"| CheckSSE{"CPU has<br/>SSE?"}
    
    CheckSSE -->|"Yes"| SSE
    CheckSSE -->|"No"| Generic
    
    AVX512 -.->|"Fallback"| AVX2
    AVX2 -.->|"Fallback"| AVX
    AVX -.->|"Fallback"| SSE
    SSE -.->|"Fallback"| Generic
```

VSAG automatically detects available SIMD instructions and uses the best available implementation at runtime. The fallback chain ensures portability across different CPU architectures.

### SIMD Performance Impact

| SIMD Level | Relative Speed | Availability |
|------------|----------------|--------------|
| **AVX512** | 2.0-2.5x | Newer Intel (Skylake-X+) |
| **AVX2** | 1.5-2.0x | Intel Haswell+, AMD Ryzen+ |
| **AVX** | 1.2-1.5x | Intel Sandy Bridge+, AMD Bulldozer+ |
| **SSE** | 1.0-1.2x | All modern x86-64 |
| **Generic** | 1.0x (baseline) | All architectures |

### SIMD Compilation Options

VSAG can be compiled with different SIMD support levels:

```cmake
# CMake build options
-DENABLE_AVX512=ON   # Enable AVX512 (default: ON if supported)
-DENABLE_AVX2=ON     # Enable AVX2 (default: ON)
-DENABLE_AVX=ON      # Enable AVX (default: ON)
-DENABLE_SSE=ON      # Enable SSE (default: ON)
```

### SIMD Batch Operations

VSAG implements batch distance computations for efficiency:

- `FP32ComputeIPBatch4`: Computes distance between 1 query and 4 codes simultaneously
- Batch operations improve cache utilization and instruction-level parallelism

**Sources:** [simd/fp32_simd.h](), [tests/test_index.cpp:23]()

---

## Memory Management and Capacity Planning

### Memory Estimation

```mermaid
graph TB
    Dataset["Dataset<br/>N vectors<br/>D dimensions"]
    
    EstMem["EstimateMemory(N)"]
    
    Components["Memory Components"]
    
    VecStorage["Vector Storage<br/>code_size × N"]
    GraphStorage["Graph Storage<br/>(max_degree+1) × 4 × N"]
    RouteGraph["Route Graphs<br/>~5% × Graph Storage"]
    LabelMap["Label Mapping<br/>24 × N bytes"]
    Overhead["Other Overhead<br/>~10% of total"]
    
    PreciseStorage["Precise Codes<br/>(if use_reorder)<br/>precise_code_size × N"]
    ExtraInfo["Extra Info<br/>(if used)<br/>extra_info_size × N"]
    
    BlockAlign["Block Alignment<br/>Round up to block_size_limit"]
    
    Total["Total Memory<br/>Estimate"]
    
    Dataset --> EstMem
    EstMem --> Components
    
    Components --> VecStorage
    Components --> GraphStorage
    Components --> RouteGraph
    Components --> LabelMap
    Components --> Overhead
    
    Components -.->|"Optional"| PreciseStorage
    Components -.->|"Optional"| ExtraInfo
    
    VecStorage --> BlockAlign
    GraphStorage --> BlockAlign
    PreciseStorage --> BlockAlign
    ExtraInfo --> BlockAlign
    
    BlockAlign --> Total
    RouteGraph --> Total
    LabelMap --> Total
    Overhead --> Total
```

### Memory Calculation Formula

For HGraph index:

```
Total Memory ≈ 
  + ceil(base_code_size × N / block_size) × block_size
  + ceil((max_degree + 1) × 4 × N / block_size) × block_size
  + (use_reorder ? ceil(precise_code_size × N / block_size) × block_size : 0)
  + route_graphs_memory (≈ 5% of bottom graph)
  + label_mapping (≈ 24 × N bytes)
  + extra overhead (≈ 10%)
```

Where:
- `base_code_size` = dimension × bytes_per_element (4 for FP32, 2 for FP16, 1 for SQ8, 0.5 for SQ4)
- `N` = number of vectors
- `max_degree` = maximum graph degree (default: 96)
- `block_size` = block_size_limit (default: 2MB for most operations)

### Block Size Configuration

The `block_size_limit` controls memory allocation granularity:

```cpp
// Set block size limit (in bytes)
vsag::Options::Instance().set_block_size_limit(2 * 1024 * 1024);  // 2MB
```

**Guidelines:**
- **Default:** 2MB (good for most cases)
- **Large datasets:** 4-8MB (reduces allocation overhead)
- **Small datasets:** 512KB-1MB (reduces memory waste)

**Sources:** [src/algorithm/hgraph.cpp:432-479](), [tests/test_hgraph.cpp:500-530]()

### Memory Management Strategy

VSAG uses a `BlockManager` for contiguous memory allocation:

1. **Pre-allocation:** Reserves memory in large blocks
2. **Block reuse:** Reuses deallocated blocks when possible
3. **Alignment:** Aligns data structures for SIMD efficiency

**Resize Strategy:**

```cpp
// HGraph resizes capacity in powers of 2
resize_increase_count_bit_ = log2(block_size / bytes_per_vector)
new_capacity = next_multiple_of_power_of_two(count, resize_increase_count_bit_)
```

**Sources:** [src/algorithm/hgraph.cpp:72-89]()

---

## Thread Pool Configuration

### Build Thread Count

```mermaid
graph LR
    BuildParam["build_thread_count<br/>Parameter"]
    
    ThreadPool["SafeThreadPool<br/>build_pool_"]
    
    Tasks["Parallel Tasks"]
    
    VectorInsertion["Vector Insertion<br/>FlattenInterface::InsertVector"]
    GraphBuild["Graph Construction<br/>ODescent or NSW"]
    ReorderComp["Reorder Computation<br/>Distance refinement"]
    
    CPUCores["Available CPU Cores"]
    
    BuildParam --> ThreadPool
    ThreadPool --> Tasks
    
    Tasks --> VectorInsertion
    Tasks --> GraphBuild
    Tasks --> ReorderComp
    
    CPUCores -.->|"Recommendation"| BuildParam
```

### Thread Count Guidelines

| Operation | Thread Count | Guideline | Bottleneck |
|-----------|-------------|-----------|------------|
| **Build (HGraph)** | 4-32 | num_cores - 2 | CPU |
| **Build (HNSW)** | 1-16 | num_cores / 2 | Memory bandwidth |
| **Search (Single)** | 1 | Always 1 | Latency-critical |
| **Search (Batch)** | 4-16 | num_queries / 4 | CPU |
| **Parallel Search (Level 0)** | 2-8 | Experimental | Graph traversal |

**Optimal Build Thread Count:**
- **Small datasets (<1M):** 4-8 threads
- **Medium datasets (1-10M):** 8-16 threads
- **Large datasets (>10M):** 16-32 threads
- **Rule of thumb:** Use 50-75% of available cores

**Search Parallelism:**
- **Single-query latency:** Always use 1 thread
- **Batch throughput:** Use `parallelism` parameter for batch operations
- **Concurrent search:** Index supports concurrent searches from multiple threads

### Thread Pool Management

```cpp
// Configure build thread pool
index->SetBuildThreadsCount(16);

// Search with parallelism (batch mode)
{
  "hgraph": {
    "ef_search": 200,
    "parallelism": 4  // Use 4 threads for this search
  }
}
```

**Sources:** [src/algorithm/hgraph.cpp:179-182](), [src/algorithm/inner_index_interface.cpp:54-60](), [tests/test_hgraph.cpp:45-46]()

---

## Graph Storage and I/O Strategies

### Graph Storage Types

```mermaid
graph TB
    GraphStorage["Graph Storage Type"]
    
    Flat["Flat Storage<br/>GRAPH_STORAGE_TYPE_VALUE_FLAT"]
    Compressed["Compressed Storage<br/>GRAPH_STORAGE_TYPE_VALUE_COMPRESSED"]
    
    FlatMem["In-Memory<br/>Fastest access"]
    FlatBlock["Block Memory<br/>Chunked allocation"]
    FlatMmap["Memory-Mapped<br/>File-backed"]
    
    CompMem["Compressed Memory<br/>Lower memory"]
    
    GraphStorage --> Flat
    GraphStorage --> Compressed
    
    Flat --> FlatMem
    Flat --> FlatBlock
    Flat --> FlatMmap
    
    Compressed --> CompMem
```

### I/O Type Comparison

| I/O Type | Memory Usage | Speed | Use Case |
|----------|--------------|-------|----------|
| `memory_io` | High | **Fastest** | Small-medium datasets, all in RAM |
| `block_memory_io` | Medium | Fast | Large datasets, chunked loading |
| `mmap_io` | Low | Medium | Very large datasets, OS-managed |
| `reader_io` | Configurable | Medium | Custom I/O backends |
| `async_io` | Low | Medium | Disk-based search (DiskANN) |

### Configuration Examples

**Memory I/O (Default):**
```json
{
  "graph_io_type": "memory_io"
}
```

**Block Memory I/O:**
```json
{
  "graph_io_type": "block_memory_io",
  "graph_file_path": "./graph_data"
}
```

**Memory-Mapped I/O:**
```json
{
  "graph_io_type": "mmap_io",
  "graph_file_path": "./graph_data"
}
```

**Sources:** [src/inner_string_params.h:50-58](), [src/constants.cpp:153-154]()

---

## Advanced Tuning Features

### ELP Optimizer

The Entry-Level Point (ELP) optimizer improves search quality by optimizing entry points:

```json
{
  "index_param": {
    "use_elp_optimizer": true
  }
}
```

**When to use:**
- After building or deserializing the index
- When search quality plateaus at high ef_search
- **Cost:** One-time computation during build/deserialize
- **Benefit:** 1-5% recall improvement at same ef_search

**Sources:** [src/algorithm/hgraph.cpp:100-102](), [src/algorithm/hgraph.cpp:905-907]()

### Reordering Strategy

Two-tier precision with reordering provides the best recall/memory trade-off:

```json
{
  "index_param": {
    "use_reorder": true,
    "build_by_base": false,  // Build graph with precise codes
    "ignore_reorder": false,  // Allow serialization of precise codes
    "base_quantization_type": "sq8",
    "precise_quantization_type": "fp32"
  }
}
```

**Reordering Options:**
- `use_reorder=true`: Enable two-tier precision
- `build_by_base=false`: Build graph with precise codes (better quality)
- `build_by_base=true`: Build graph with base codes (faster build)
- `ignore_reorder=false`: Serialize both base and precise codes

**Search-time control:**
```json
{
  "hgraph": {
    "ef_search": 200,
    "use_reorder": true  // Can disable reordering at search time
  }
}
```

**Sources:** [src/algorithm/hgraph.cpp:49-50](), [src/algorithm/hgraph.cpp:394-396]()

### Conjugate Graph (HNSW)

For HNSW indexes, conjugate graphs provide feedback-based search improvement:

```json
{
  "use_conjugate_graph": true
}
```

**Feedback mechanism:**
```cpp
// Provide feedback with global optimum
uint32_t improvement = index->Feedback(query, k, params, global_optimum_id);
```

**Sources:** [src/constants.cpp:70-71]()

### Attribute Filtering

Enable attribute-based filtering for complex queries:

```json
{
  "use_attribute_filter": true
}
```

**Memory overhead:** ~5-10% additional memory for inverted attribute index

**Use when:**
- Queries frequently filter by attributes
- Attributes have moderate cardinality
- Willing to trade memory for filter performance

**Sources:** [src/algorithm/inner_index_interface.cpp:62-66]()

### Duplicate and Tombstone Support

For indexes requiring deletion support:

```json
{
  "index_param": {
    "support_duplicate": true,  // Allow duplicate IDs
    "support_remove": true,      // Enable deletion
    "remove_flag_bit": 1         // Bits for deletion flags
  }
}
```

**Sources:** [src/algorithm/hgraph.cpp:57-58]()

---

## Benchmarking Methodology

### Benchmark Setup

```mermaid
graph TB
    Dataset["Benchmark Dataset"]
    
    BaseVecs["Base Vectors<br/>(Index data)"]
    QueryVecs["Query Vectors<br/>(Test queries)"]
    GroundTruth["Ground Truth<br/>(Brute force results)"]
    
    BuildIndex["Build Index"]
    WarmUp["Warm-up Queries<br/>(Discard results)"]
    BenchQueries["Benchmark Queries<br/>(Measure performance)"]
    
    Metrics["Compute Metrics"]
    
    Recall["Recall<br/>Intersection(GT, Results) / k"]
    QPS["QPS<br/>Queries per Second"]
    Latency["P50/P99 Latency<br/>Response time"]
    Memory["Memory Usage<br/>Peak RSS"]
    
    Dataset --> BaseVecs
    Dataset --> QueryVecs
    Dataset --> GroundTruth
    
    BaseVecs --> BuildIndex
    BuildIndex --> WarmUp
    WarmUp --> BenchQueries
    
    QueryVecs --> BenchQueries
    GroundTruth --> Metrics
    BenchQueries --> Metrics
    
    Metrics --> Recall
    Metrics --> QPS
    Metrics --> Latency
    Metrics --> Memory
```

### Dataset Preparation

**1. Generate or Load Test Data:**

```cpp
// Use test fixtures for standard datasets
auto dataset = fixtures::TestDatasetPool::GetDatasetAndCreate(
    dim,           // Vector dimension
    base_count,    // Number of base vectors
    metric_type    // "l2", "ip", or "cosine"
);
```

**2. Components:**
- `base_`: Base vectors for building the index (N vectors)
- `query_`: Query vectors for searching (typically 100-1000 vectors)
- `ground_truth_`: True k-nearest neighbors for each query
- `top_k`: Number of neighbors to retrieve (typically 10 or 100)

**Sources:** [tests/test_index.cpp:56-89]()

### Ground Truth Calculation

Use BruteForce index to compute ground truth:

```cpp
// Build brute force index for ground truth
auto bf_index = vsag::Factory::CreateIndex("brute_force", bf_params);
bf_index->Build(dataset->base_);

// Compute ground truth
for (int i = 0; i < query_count; ++i) {
    auto query = get_one_query(dataset->query_, i);
    auto gt = bf_index->KnnSearch(query, k, "{}");
    // Store gt->GetIds() and gt->GetDistances()
}
```

**Sources:** [tests/test_index.cpp:29-40](), [tests/test_index.cpp:404-442]()

### Recall Measurement

Recall is the primary quality metric:

```cpp
// Compute recall for one query
int64_t intersection = 0;
for (int j = 0; j < k; ++j) {
    for (int m = 0; m < k; ++m) {
        if (ground_truth_ids[j] == result_ids[m]) {
            intersection++;
            break;
        }
    }
}
float recall = static_cast<float>(intersection) / k;

// Average over all queries
float total_recall = 0.0f;
for (int i = 0; i < query_count; ++i) {
    total_recall += compute_recall(queries[i]);
}
float avg_recall = total_recall / query_count;
```

**Target Recall Levels:**
- **Low:** 85-90% (very fast, approximate)
- **Medium:** 90-95% (balanced)
- **High:** 95-99% (accurate, slower)
- **Very High:** 99%+ (nearly exact, slowest)

**Sources:** [tests/test_index.cpp:430-441]()

### QPS (Throughput) Measurement

```cpp
// Single-threaded QPS measurement
auto start = std::chrono::high_resolution_clock::now();

for (int i = 0; i < query_count; ++i) {
    auto query = get_one_query(dataset->query_, i);
    auto result = index->KnnSearch(query, k, search_params);
}

auto end = std::chrono::high_resolution_clock::now();
auto duration = std::chrono::duration<double>(end - start).count();
double qps = query_count / duration;

std::cout << "QPS: " << qps << " queries/sec" << std::endl;
```

**Multi-threaded QPS:**
```cpp
// Concurrent search from multiple threads
std::vector<std::thread> threads;
std::atomic<int> completed{0};

auto start = std::chrono::high_resolution_clock::now();

for (int t = 0; t < num_threads; ++t) {
    threads.emplace_back([&]() {
        for (int i = t; i < query_count; i += num_threads) {
            auto query = get_one_query(dataset->query_, i);
            auto result = index->KnnSearch(query, k, search_params);
            completed++;
        }
    });
}

for (auto& th : threads) th.join();

auto end = std::chrono::high_resolution_clock::now();
auto duration = std::chrono::duration<double>(end - start).count();
double qps = query_count / duration;

std::cout << "Multi-threaded QPS: " << qps << std::endl;
```

**Sources:** [tests/test_index.cpp:386-400]()

### Memory Profiling

**Built-in Memory Reporting:**

```cpp
// Get total memory usage
int64_t memory = index->GetMemoryUsage();

// Get detailed memory breakdown (HGraph only)
std::string detail = index->GetMemoryUsageDetail();
// Returns JSON: {
//   "basic_flatten_codes": 1234567,
//   "bottom_graph": 2345678,
//   "high_precise_codes": 3456789,
//   "route_graph": 456789,
//   "__total_size__": 7493823
// }

// Estimate memory before building
uint64_t estimated = index->EstimateMemory(num_elements);
```

**System-level profiling:**
- **Linux:** Monitor `/proc/self/status` for VmRSS, VmHWM
- **Tools:** Valgrind massif, heaptrack, gperftools

**Sources:** [src/algorithm/hgraph.cpp:911-931](), [tests/test_hgraph.cpp:283-288]()

### Statistical Analysis

**Statistics collected during search:**

```cpp
auto result = index->KnnSearch(query, k, search_params);
std::string stats = result->GetStatistics();
// Returns JSON: {
//   "is_timeout": false,
//   "dist_cmp": 12345,  // Number of distance computations
//   "hops": 67          // Number of graph hops
// }
```

**Index statistics:**

```cpp
std::string index_stats = index->GetStats();
// Returns JSON with index-specific metrics
```

**Sources:** [src/algorithm/inner_index_interface.h:45-60]()

---

## Common Tuning Scenarios

### Scenario 1: High-Throughput Web Service

**Goal:** Maximize QPS while maintaining 90% recall

**Configuration:**
```json
{
  "dtype": "float32",
  "metric_type": "l2",
  "dim": 128,
  "index_param": {
    "base_quantization_type": "sq8",
    "max_degree": 64,
    "ef_construction": 200,
    "build_thread_count": 16,
    "graph_type": "odescent"
  }
}
```

**Search Parameters:**
```json
{
  "hgraph": {
    "ef_search": 50,
    "use_reorder": false
  }
}
```

**Expected Performance:**
- Recall: 90-92%
- QPS: Very high (2-3x baseline)
- Memory: ~0.4x of FP32
- Build time: Medium

**Sources:** [tests/test_hgraph.cpp:97-109]()

---

### Scenario 2: High-Precision Recommendation System

**Goal:** Achieve 99%+ recall, QPS is secondary

**Configuration:**
```json
{
  "dtype": "float32",
  "metric_type": "ip",
  "dim": 256,
  "index_param": {
    "use_reorder": true,
    "base_quantization_type": "sq8_uniform",
    "precise_quantization_type": "fp32",
    "max_degree": 96,
    "ef_construction": 500,
    "build_thread_count": 16,
    "graph_type": "nsw",
    "build_by_base": false
  }
}
```

**Search Parameters:**
```json
{
  "hgraph": {
    "ef_search": 400,
    "use_reorder": true
  }
}
```

**Expected Performance:**
- Recall: 99%+
- QPS: Medium
- Memory: ~1.4x of FP32 (both base and precise codes)
- Build time: Slower

---

### Scenario 3: Memory-Constrained Embedded System

**Goal:** Minimize memory while maintaining acceptable recall (85%+)

**Configuration:**
```json
{
  "dtype": "float32",
  "metric_type": "cosine",
  "dim": 512,
  "index_param": {
    "base_quantization_type": "sq4_uniform",
    "max_degree": 32,
    "ef_construction": 200,
    "build_thread_count": 4,
    "graph_type": "nsw"
  }
}
```

**Search Parameters:**
```json
{
  "hgraph": {
    "ef_search": 100
  }
}
```

**Expected Performance:**
- Recall: 85-90%
- QPS: High
- Memory: ~0.2x of FP32
- Build time: Fast

---

### Scenario 4: Large-Scale Disk-Based Search

**Goal:** Handle billions of vectors with disk storage

**Configuration:**
```json
{
  "dtype": "float32",
  "metric_type": "l2",
  "dim": 768,
  "index_param": {
    "ef_construction": 100,
    "max_degree": 64,
    "pq_sample_rate": 0.3,
    "pq_dims": 96,
    "use_opq": true,
    "use_async_io": true,
    "graph_type": "vamana"
  }
}
```

**Search Parameters:**
```json
{
  "diskann": {
    "ef_search": 100,
    "beam_search": 4,
    "io_limit": 100,
    "use_reorder": true
  }
}
```

**Expected Performance:**
- Recall: 90-95%
- QPS: Medium (I/O bound)
- Memory: Very low (disk-based)
- Build time: Very slow

---

### Scenario 5: Balanced Production System

**Goal:** Good recall, reasonable QPS, moderate memory

**Configuration:**
```json
{
  "dtype": "float32",
  "metric_type": "l2",
  "dim": 384,
  "index_param": {
    "use_reorder": true,
    "base_quantization_type": "sq8_uniform",
    "precise_quantization_type": "fp16",
    "max_degree": 96,
    "ef_construction": 400,
    "build_thread_count": 16,
    "graph_type": "odescent",
    "alpha": 1.2,
    "use_elp_optimizer": true
  }
}
```

**Search Parameters:**
```json
{
  "hgraph": {
    "ef_search": 200,
    "use_reorder": true
  }
}
```

**Expected Performance:**
- Recall: 95-98%
- QPS: Good
- Memory: ~0.8x of FP32
- Build time: Medium

**Sources:** [tests/test_hgraph.cpp:137-249]()

---

## Parameter Selection Quick Reference

### Build Parameters Quick Guide

| Priority | Parameter | Low Recall (85%) | Medium Recall (90-95%) | High Recall (95-99%) |
|----------|-----------|------------------|------------------------|----------------------|
| **Critical** | `ef_construction` | 100-200 | 200-400 | 400-800 |
| **Critical** | `max_degree` | 32-64 | 64-96 | 96-128 |
| **Important** | Quantization | SQ4 | SQ8 | SQ8+FP32 reorder |
| **Important** | `graph_type` | NSW | ODescent | NSW |
| **Optional** | `alpha` | 1.0 | 1.2 | 1.2-1.5 |
| **Optional** | `build_thread_count` | 4-8 | 8-16 | 16-32 |

### Search Parameters Quick Guide

| Index | Recall Target | ef_search | Additional |
|-------|---------------|-----------|------------|
| **HGraph** | 90% | 50-100 | - |
| **HGraph** | 95% | 100-200 | use_reorder=true |
| **HGraph** | 99% | 300-500 | use_reorder=true |
| **HNSW** | 90% | 100-200 | - |
| **HNSW** | 95% | 200-400 | - |
| **HNSW** | 99% | 500-1000 | - |
| **DiskANN** | 90% | 80-120 | io_limit=50 |
| **DiskANN** | 95% | 120-200 | io_limit=100, use_reorder=true |

### Quantization Quick Reference

| Memory Budget | Recall Target | Recommended | Configuration |
|---------------|---------------|-------------|---------------|
| **No constraint** | 99%+ | FP32 | `"base_quantization_type": "fp32"` |
| **50% of FP32** | 98%+ | FP16/BF16 | `"base_quantization_type": "fp16"` |
| **25% of FP32** | 95%+ | SQ8 | `"base_quantization_type": "sq8"` |
| **25% of FP32** | 98%+ | SQ8 + Reorder | `"base_quantization_type": "sq8"`, `"use_reorder": true`, `"precise_quantization_type": "fp32"` |
| **12.5% of FP32** | 90%+ | SQ4 | `"base_quantization_type": "sq4_uniform"` |
| **<10% of FP32** | 85-95% | PQ | `"base_quantization_type": "pq"`, `"base_pq_dim": dim/4` |

---

## Troubleshooting Performance Issues

### Issue: Low Recall Despite High ef_search

**Possible causes:**
1. **Too low ef_construction during build**
   - Solution: Rebuild with higher ef_construction (≥2× ef_search)
2. **Aggressive quantization without reordering**
   - Solution: Enable use_reorder with precise codes
3. **Graph degree too low**
   - Solution: Increase max_degree to 96 or higher
4. **Graph disconnected (ODescent with bad parameters)**
   - Solution: Increase graph_iter_turn, adjust neighbor_sample_rate

**Diagnostic:**
```cpp
std::string stats = index->GetStats();
// Check graph connectivity metrics
```

### Issue: Slow Search Performance

**Possible causes:**
1. **ef_search too high**
   - Solution: Reduce ef_search, accept lower recall
2. **Reordering overhead**
   - Solution: Disable use_reorder at search time, or use lighter quantization
3. **Too many graph hops**
   - Solution: Increase max_degree, enable use_elp_optimizer
4. **SIMD not enabled**
   - Solution: Verify AVX2/AVX512 compilation flags

**Diagnostic:**
```cpp
auto result = index->KnnSearch(query, k, params);
std::string stats = result->GetStatistics();
// Check: "dist_cmp" and "hops" values
```

### Issue: High Memory Usage

**Possible causes:**
1. **Not using quantization**
   - Solution: Use SQ8 or SQ4 quantization
2. **Both base and precise codes stored**
   - Solution: Set ignore_reorder=true if reordering not needed
3. **Too high max_degree**
   - Solution: Reduce to 64 or even 32
4. **Block size too large**
   - Solution: Reduce block_size_limit

**Diagnostic:**
```cpp
std::string detail = index->GetMemoryUsageDetail();
// Check breakdown of memory components
```

### Issue: Slow Build Time

**Possible causes:**
1. **Too high ef_construction**
   - Solution: Reduce to 200-400 range
2. **Not enough build threads**
   - Solution: Increase build_thread_count to 75% of cores
3. **ODescent with too many iterations**
   - Solution: Reduce graph_iter_turn to 5-8
4. **Slow quantization training**
   - Solution: Use simpler quantization (SQ8 instead of PQ)

**Diagnostic:**
```bash
# Time different build phases
time_train = end_train - start_train
time_build_graph = end_build - end_train
```

**Sources:** [tests/test_index.cpp:404-442](), [src/algorithm/hgraph.cpp:278-429]()

---

## Performance Monitoring in Production

### Real-time Metrics

**Key metrics to monitor:**

1. **Search Latency (P50, P95, P99)**
   ```cpp
   auto start = std::chrono::high_resolution_clock::now();
   auto result = index->KnnSearch(query, k, params);
   auto latency = std::chrono::high_resolution_clock::now() - start;
   ```

2. **Search Statistics**
   - `dist_cmp`: Distance computations per query
   - `hops`: Graph traversal hops
   - `is_timeout`: Timeout occurrences

3. **Memory Usage**
   ```cpp
   int64_t memory_bytes = index->GetMemoryUsage();
   ```

4. **Element Count**
   ```cpp
   int64_t count = index->GetNumElements();
   ```

### Performance Alerts

**Set alerts for:**
- P99 latency > 100ms (or your SLA)
- Memory usage > 90% of available RAM
- Average hops > 2× expected value
- Timeout rate > 0.1%

### A/B Testing Index Configurations

```cpp
// Test two configurations
auto indexA = CreateIndexWithConfigA();
auto indexB = CreateIndexWithConfigB();

// Split traffic 50/50
if (query_id % 2 == 0) {
    result = indexA->KnnSearch(query, k, params);
} else {
    result = indexB->KnnSearch(query, k, params);
}

// Compare metrics over time
```

**Sources:** [src/algorithm/inner_index_interface.h:45-60]()

---

**Sources:** [src/algorithm/hgraph.cpp](), [src/algorithm/hgraph.h](), [src/algorithm/hgraph_parameter.cpp](), [src/algorithm/hgraph_parameter.h](), [tests/test_hgraph.cpp](), [tests/test_index.cpp](), [tests/test_index.h](), [src/constants.cpp](), [include/vsag/constants.h](), [src/inner_string_params.h](), [src/algorithm/inner_index_interface.cpp](), [src/algorithm/inner_index_interface.h](), [README.md]()