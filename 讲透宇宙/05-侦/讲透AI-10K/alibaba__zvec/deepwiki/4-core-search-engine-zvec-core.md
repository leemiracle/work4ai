<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/zvec · page 4 Core Search Engine (zvec_core) · fetched 2026-11-19 -->

# Core Search Engine (zvec_core)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/algorithm/flat/CMakeLists.txt](src/core/algorithm/flat/CMakeLists.txt)
- [src/core/algorithm/flat_sparse/CMakeLists.txt](src/core/algorithm/flat_sparse/CMakeLists.txt)
- [src/core/algorithm/hnsw/CMakeLists.txt](src/core/algorithm/hnsw/CMakeLists.txt)
- [src/core/algorithm/hnsw_sparse/CMakeLists.txt](src/core/algorithm/hnsw_sparse/CMakeLists.txt)
- [src/core/algorithm/ivf/CMakeLists.txt](src/core/algorithm/ivf/CMakeLists.txt)
- [src/core/algorithm/vamana/CMakeLists.txt](src/core/algorithm/vamana/CMakeLists.txt)
- [src/core/interface/index.cc](src/core/interface/index.cc)
- [src/core/interface/index_param.cc](src/core/interface/index_param.cc)
- [src/core/metric/CMakeLists.txt](src/core/metric/CMakeLists.txt)
- [src/core/mixed_reducer/CMakeLists.txt](src/core/mixed_reducer/CMakeLists.txt)
- [src/db/index/column/vector_column/engine_helper.hpp](src/db/index/column/vector_column/engine_helper.hpp)
- [src/include/zvec/core/interface/index_param.h](src/include/zvec/core/interface/index_param.h)
- [src/include/zvec/core/interface/index_param_builders.h](src/include/zvec/core/interface/index_param_builders.h)
- [tests/core/interface/index_interface_test.cc](tests/core/interface/index_interface_test.cc)

</details>



The `zvec_core` layer is the central C++ algorithmic foundation of the zvec vector database. It provides a unified, extensible framework for approximate nearest neighbor (ANN) search supporting a variety of index types, distance metrics, quantization schemes, and query refinement strategies. This modular design promotes flexibility via a plugin-based `IndexFactory` system that dynamically constructs diverse ANN index implementations and their components based on runtime parameters.

---

### System Architecture and Code Mapping

The core architecture connects high-level index interfaces with optimized search, quantization, and distance metric implementations. Key abstractions such as `zvec::core_interface::Index`, `zvec::core_interface::IndexFactory`, and `core::IndexMeta` orchestrate metric computations, vector transformations, and streaming search operations over various ANN algorithms.

Below is a diagram bridging natural language concepts to concrete code entities in `zvec_core`:

```mermaid
graph TD
    Title["System Architecture: Interface to Streamer Mapping"]
    subgraph "Interface Layer [src/include/zvec/core/interface/index.h]"
        IF["zvec::core_interface::IndexFactory"]
        IDX["zvec::core_interface::Index"]
    end

    subgraph "Algorithm Streamers [src/core/algorithm/]"
        HS["HnswStreamer"]
        IS["IVFStreamer"]
        FS["FlatStreamer"]
        VS["VamanaStreamer"]
        DAS["DiskAnnStreamer"]
        IRS["IvfRabitqStreamer"]
    end

    subgraph "Config & Metadata [src/include/zvec/core/interface/index_param.h]"
        IM["core::IndexMeta"]
        BP["zvec::core_interface::BaseIndexParam"]
    end

    subgraph "Math & Transformation [src/core/metric/]"
        MET["core::IndexMetric"]
        CONV["IndexConverter"]
        REF["IndexReformer"]
    end

    IDX -->|"acquire_context()"| HS
    IDX -->|"acquire_context()"| IS
    IDX -->|"acquire_context()"| FS
    IDX -->|"acquire_context()"| VS
    IDX -->|"acquire_context()"| DAS
    IDX -->|"acquire_context()"| IRS
    
    IF -->|"CreateAndInitIndex()"| IDX
    IDX -->|"uses"| IM
    IDX -->|"initializes"| MET
    IDX -->|"initializes"| CONV
    IDX -->|"initializes"| REF
```

This diagram illustrates how an `Index` instance corresponds to concrete streamer implementations, how `IndexFactory` creates these instances based on parameters, and how metrics, converters, and reformers are integrated for search operations.

Sources:
- [src/include/zvec/core/interface/index_param.h:35-37]()
- [src/include/zvec/core/interface/index_param.h:59-61]()
- [src/core/interface/index.cc:39-55]()
- [src/include/zvec/core/interface/index_param.h:66-77]()
- [tests/core/interface/index_interface_test.cc:27-55]()

---

### IndexFactory and Plugin System

At the heart of `zvec_core` lies the `IndexFactory`—a plugin registry that instantiates index types, metrics, converters, and reformers dynamically from `IndexMeta` and `BaseIndexParam` configurations.

- **Index Creation:**  
  Constructs concrete index implementations such as `HNSW`, `IVF`, `Flat`, `Vamana`, `DiskAnn`, and hybrid forms like `HNSWRabitq`. The supported index types are enumerated in `IndexType` ([src/include/zvec/core/interface/index_param.h:66-77]()) and are linked to builder/streamer classes. Configuration deserialization leverages JSON for runtime flexibility ([src/include/zvec/core/interface/index_param.h:110-130](), [tests/core/interface/index_interface_test.cc:136-155]()).

- **Metric Dispatch:**  
  Maps logical metric types (e.g., squared Euclidean, inner product, cosine) to specialized `IndexMetric` components that handle distance computations during search ([src/core/interface/index.cc:91-129]()).

- **Quantization Pipeline:**  
  Selects suitable converters and optional reformers to preprocess or compress vectors to optimize storage and performance. Supported quantizer types include FP16, Int8, Int4, RaBitQ, and uniform integer formats ([src/include/zvec/core/interface/index_param.h:89-108]()). Transformations are chosen based on metric and data type ([src/core/interface/index.cc:153-209]()).

For details on the factory registry, parameter building, and serialization formats, see [Index Framework and Factory](#4.0).

Sources:
- [src/include/zvec/core/interface/index_param.h:66-77]()
- [src/include/zvec/core/interface/index_param.h:89-108]()
- [src/include/zvec/core/interface/index_param.h:110-130]()
- [src/core/interface/index.cc:91-129]()
- [src/core/interface/index.cc:153-209]()
- [tests/core/interface/index_interface_test.cc:136-155]()

---

### Core Components Overview

- **IndexMeta:**  
  Encapsulates index metadata—for example, vector data type, dimension, metric type, and quantizer parameters. It serves as the main descriptor for initializing indexes ([src/include/zvec/core/interface/index_param.h:59-61]()).

- **Index Interface and Storage:**  
  `Index` is the abstract base class exposing lifecycle methods (`open`, `close`, `flush`), vector insertion/fetch, and the search API. Each `Index` uses an associated `IndexStreamer` encapsulating the underlying algorithm logic for ANN search. Various storage backends are supported, configured via `StorageOptions` ([src/include/zvec/core/interface/index_param.h:40-52]()).

- **External Vector Mode:**  
  Supports indexing modes where raw vectors aren't stored inside the index, but fetched live from an external vector provider source.

Sources:
- [src/include/zvec/core/interface/index_param.h:40-52]()
- [src/include/zvec/core/interface/index_param.h:59-61]()
- [src/include/zvec/core/interface/index.cc:83-89]()

---

### ANN Algorithm Families

`zvec_core` supports a broad spectrum of approximate nearest neighbor algorithms, letting users balance indexing time, memory, accuracy, and query speed:

| Algorithm Family | Type | Description | Child Page |
| :--------------- | :--- | :---------- | :---------- |
| **Flat** | Brute-force exact | Exact linear scan for small or ground-truth datasets | [Flat (Brute-Force) Index](#4.3) |
| **IVF** | Inverted-file clustering | Large-scale indexing with k-means centroids | [IVF and IVF-RaBitQ Indexes](#4.2) |
| **HNSW** | Graph-based proximity | High-accuracy ANN for dense and sparse vectors | [HNSW Index (Dense and Sparse)](#4.1) |
| **HNSW-RaBitQ** | Quantized hybrid graph | Combines RaBitQ quantization with HNSW search | [HNSW-RaBitQ Index](#4.4) |
| **IVF-RaBitQ** | Hybrid quantized IVF | IVF with integrated RaBitQ quantization | [IVF and IVF-RaBitQ Indexes](#4.2) |
| **Vamana (DiskANN)** | Disk-optimized graph ANN | Handles very large scale datasets with disk I/O | [Vamana (In-Memory DiskANN) Index](#4.5) |
| **DiskANN** | Disk-resident graph ANN | Optimized for disk-resident indexes with async I/O | [DiskANN Index and Async I/O](#4.6) |

Sources:
- [src/include/zvec/core/interface/index_param.h:66-77]()
- [tests/core/interface/index_interface_test.cc:130-134]()

---

### Search Execution and Thread Safety

Search queries are executed using an `IndexContext` which holds thread-local state and resources for query processing and result accumulation. The `Index` class manages these contexts via `acquire_context()`, caching them per thread for efficient reuse to minimize overhead and support safe concurrent queries ([src/core/interface/index.cc:37-58]()).

**Query Dispatch Workflow**

```mermaid
sequenceDiagram
    participant User as "User::Index::search()"
    participant IDX as "zvec::core_interface::Index"
    participant REF as "IndexReformer"
    participant STR as "core::IndexStreamer"
    participant MET as "core::IndexMetric"

    User->>IDX: search(query, params)
    IDX->>IDX: acquire_context()
    IDX->>REF: transform(query)
    IDX->>STR: search(transformed_query, context)
    STR->>MET: compute_distance()
    MET-->>STR: distance_scores
    STR-->>IDX: search results
    IDX-->>User: results
```

This interaction shows how queries are optionally transformed via reformers, dispatched to streamer layers which perform distance computations and neighbor retrieval, then results are returned.

Sources:
- [src/core/interface/index.cc:37-58]()

---

### Index Parameter Configuration

Index options and construction parameters use strongly-typed builder classes per algorithm family:

```mermaid
graph LR
    Title["Parameter Builders to Parameter Objects Mapping"]
    subgraph "Builders [src/include/zvec/core/interface/index_param_builders.h]"
        FPB["FlatIndexParamBuilder"]
        HPB["HNSWIndexParamBuilder"]
        IPB["IVFIndexParamBuilder"]
        VPB["VamanaIndexParamBuilder"]
        HRPB["HNSWRabitqIndexParamBuilder"]
        IRPB["IVFRabitqIndexParamBuilder"]
        DAPB["DiskAnnIndexParamBuilder"]
    end

    subgraph "Objects [src/include/zvec/core/interface/index_param.h]"
        FPO["FlatIndexParam"]
        HPO["HNSWIndexParam"]
        IPO["IVFIndexParam"]
        VPO["VamanaIndexParam"]
        HRPO["HNSWRabitqIndexParam"]
        IRPO["IVFRabitqIndexParam"]
        DAPO["DiskAnnIndexParam"]
    end

    FPB -->|"build()"| FPO
    HPB -->|"build()"| HPO
    IPB -->|"build()"| IPO
    VPB -->|"build()"| VPO
    HRPB -->|"build()"| HRPO
    IRPB -->|"build()"| IRPO
    DAPB -->|"build()"| DAPO

    FPO --|> BPO["BaseIndexParam"]
    HPO --|> BPO
    IPO --|> BPO
    VPO --|> BPO
    HRPO --|> BPO
    IRPO --|> BPO
    DAPO --|> BPO
```

These builders encapsulate configuration such as metric type, data type, dimension, quantization settings, and algorithm-specific options. For example, `IVFIndexParamBuilder` sets clustering iteration counts ([tests/core/interface/index_interface_test.cc:108-128]()), and `DiskAnnIndexParamBuilder` handles parameters like `max_degree` and `pq_chunk_num` ([tests/core/interface/index_interface_test.cc:136-155]()).

Sources:
- [src/include/zvec/core/interface/index_param_builders.h:32-189]()
- [src/include/zvec/core/interface/index_param.h:110-155]()
- [tests/core/interface/index_interface_test.cc:108-128]()
- [tests/core/interface/index_interface_test.cc:136-155]()

---

### Sub-Pages for Details

This overview page introduces key components and system design. For deep technical details on each algorithm and subsystem, consult the dedicated child pages:

- [Index Framework and Factory](#4.0) — IndexMeta serialization, builder/streamer/searcher abstractions, IndexFactory registry, param builders, storages, and index formats.
- [HNSW Index (Dense and Sparse)](#4.1) — HNSW graph construction and search specifics including sparse variants and pruning.
- [IVF and IVF-RaBitQ Indexes](#4.2) — Inverted-file index with centroid training, IVF-RaBitQ variant, and entity lifecycle.
- [Flat (Brute-Force) Index](#4.3) — Exact search implementations and buffer streaming.
- [HNSW-RaBitQ Index](#4.4) — Hybrid index with RaBitQ quantization and hardware dispatch.
- [Vamana (In-Memory DiskANN) Index](#4.5) — DiskANN-inspired graph ANN details, streaming entities and parameters.
- [DiskANN Index and Async I/O](#4.6) — Disk-resident DiskANN with PQ chunks and async IO backends.
- [Metrics and Quantization](#4.7) — Metric implementations and quantizer pipeline including converters and reformers.

Sources:
- [src/include/zvec/core/interface/index.h]()
- [src/include/zvec/core/interface/index_param.h]()
- [src/include/zvec/core/interface/index_param_builders.h]()

---

