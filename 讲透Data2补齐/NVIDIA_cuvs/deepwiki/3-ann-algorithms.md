<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/cuvs · page 3 ANN Algorithms · fetched 2026-11-22 -->

# ANN Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/bench/ann/src/cuvs/cuvs_ann_bench_param_parser.h](cpp/bench/ann/src/cuvs/cuvs_ann_bench_param_parser.h)
- [cpp/bench/ann/src/cuvs/cuvs_cagra_diskann_wrapper.h](cpp/bench/ann/src/cuvs/cuvs_cagra_diskann_wrapper.h)
- [cpp/bench/ann/src/cuvs/cuvs_cagra_wrapper.h](cpp/bench/ann/src/cuvs/cuvs_cagra_wrapper.h)
- [cpp/include/cuvs/neighbors/common.hpp](cpp/include/cuvs/neighbors/common.hpp)
- [cpp/include/cuvs/neighbors/refine.hpp](cpp/include/cuvs/neighbors/refine.hpp)
- [cpp/src/core/nvtx.hpp](cpp/src/core/nvtx.hpp)
- [cpp/src/neighbors/ivf_common.cu](cpp/src/neighbors/ivf_common.cu)
- [cpp/src/neighbors/ivf_common.cuh](cpp/src/neighbors/ivf_common.cuh)
- [cpp/src/neighbors/ivf_flat/ivf_flat_interleaved_scan_explicit_inst.cuh](cpp/src/neighbors/ivf_flat/ivf_flat_interleaved_scan_explicit_inst.cuh)
- [cpp/src/neighbors/ivf_flat/ivf_flat_interleaved_scan_ext.cuh](cpp/src/neighbors/ivf_flat/ivf_flat_interleaved_scan_ext.cuh)
- [cpp/src/neighbors/ivf_flat_index.cpp](cpp/src/neighbors/ivf_flat_index.cpp)
- [cpp/src/neighbors/ivf_pq/ivf_pq_fp_8bit.cuh](cpp/src/neighbors/ivf_pq/ivf_pq_fp_8bit.cuh)
- [cpp/src/neighbors/refine/refine_device.cuh](cpp/src/neighbors/refine/refine_device.cuh)
- [python/cuvs_bench/cuvs_bench/config/algos/constraints/__init__.py](python/cuvs_bench/cuvs_bench/config/algos/constraints/__init__.py)
- [python/cuvs_bench/cuvs_bench/config/algos/cuvs_cagra.yaml](python/cuvs_bench/cuvs_bench/config/algos/cuvs_cagra.yaml)

</details>



## Purpose and scope

cuVS provides approximate and exact nearest-neighbor search algorithms with different index structures and search parameters. This parent page compares the algorithm families at a high level and links to their detailed child pages; it does not prescribe a single best choice, since trade-offs depend on dataset size, recall needs, memory limits, and query workload. The common neighbors API defines shared index and parameter types, including the distance metric, while benchmark wrappers expose distinct algorithm configurations. [cpp/include/cuvs/neighbors/common.hpp:130-146](), [cpp/bench/ann/src/cuvs/cuvs_cagra_wrapper.h:141-175]()

Sources: [cpp/include/cuvs/neighbors/common.hpp:130-146](), [cpp/bench/ann/src/cuvs/cuvs_cagra_wrapper.h:141-175]()

## Algorithm Selection Guide

Use the table as a starting point, not as a performance guarantee. The code exposes graph-based and inverted-file families, among others, and benchmarks parameterize build and search independently. For example, CAGRA has graph-build and search-width parameters, while IVF variants expose list and probe settings. [python/cuvs_bench/cuvs_bench/config/algos/cuvs_cagra.yaml:5-33](), [cpp/bench/ann/src/cuvs/cuvs_ann_bench_param_parser.h:80-98]()

| Algorithm family | Index/search approach | High-level trade-off | Explore |
| :--- | :--- | :--- | :--- |
| **CAGRA** | Navigable graph | Offers configurable graph construction and search; benchmark configurations include NN-Descent and IVF-PQ graph seeds. | [CAGRA: Graph-Based ANN](#3.1) |
| **IVF-PQ** | Inverted lists with product-quantized representations | Compression parameters trade index size against codebook quality and recall. | [IVF-PQ: Inverted File with Product Quantization](#3.2) |
| **IVF-Flat, IVF-SQ, IVF-Binary & IVF-RaBitQ** | Inverted-file variants | Select among exact-vector and compressed representations, according to the needs of the application. | [IVF-Flat, IVF-SQ, IVF-Binary & IVF-RaBitQ](#3.3) |
| **HNSW** | Hierarchical graph | A graph-index option covered alongside CPU search and CAGRA conversion. | [HNSW: Hierarchical Navigable Small Worlds](#3.4) |
| **NN-Descent** | KNN graph construction | A graph-construction method that can seed CAGRA. | [NN-Descent: KNN Graph Construction](#3.5) |
| **Brute force, ScaNN, Vamana & other algorithms** | Exact search and specialized index families | Includes exact KNN and alternative graph or quantization approaches. | [Brute Force, ScaNN, Vamana & Other Algorithms](#3.6) |

Sources: [cpp/include/cuvs/neighbors/common.hpp:67-68](), [cpp/include/cuvs/neighbors/common.hpp:70-125](), [cpp/bench/ann/src/cuvs/cuvs_ann_bench_param_parser.h:80-98](), [python/cuvs_bench/cuvs_bench/config/algos/cuvs_cagra.yaml:5-33]()

## Graph-Based ANN

Graph approaches organize neighbor relationships to support search through a graph. In the shared neighbors declarations, `GRAPH_BUILD_ALGO` names `BRUTE_FORCE`, `IVF_PQ`, `NN_DESCENT`, and `ACE` as graph-build choices; the CAGRA benchmark configuration also varies graph degree, intermediate graph degree, and search width. [cpp/include/cuvs/neighbors/common.hpp:67-68](), [python/cuvs_bench/cuvs_bench/config/algos/cuvs_cagra.yaml:5-13]()

### CAGRA: Graph-Based ANN

CAGRA is a GPU-oriented graph-index family with configurable build and search settings. The benchmark configuration includes NN-Descent and IVF-PQ as graph-build choices, as well as split-and-merge configurations using FASTENER or REBUILD. For details, see [CAGRA: Graph-Based ANN](#3.1). [python/cuvs_bench/cuvs_bench/config/algos/cuvs_cagra.yaml:5-13](), [python/cuvs_bench/cuvs_bench/config/algos/cuvs_cagra.yaml:34-77]()

### HNSW: Hierarchical Navigable Small Worlds

HNSW is covered as a separate graph-index family, including hnswlib integration, CAGRA-to-HNSW conversion, and CPU search. The provided benchmark parameter constraints include an HNSW search `ef` setting that must be at least `k`. For details, see [HNSW: Hierarchical Navigable Small Worlds](#3.4). [python/cuvs_bench/cuvs_bench/config/algos/constraints/__init__.py:130-132]()

### NN-Descent: KNN Graph Construction

NN-Descent is a graph-construction option in the shared `GRAPH_BUILD_ALGO` enum and appears as a CAGRA build choice in benchmark configuration. Its role and construction details are covered in the child page. For details, see [NN-Descent: KNN Graph Construction](#3.5). [cpp/include/cuvs/neighbors/common.hpp:67-68](), [python/cuvs_bench/cuvs_bench/config/algos/cuvs_cagra.yaml:5-10]()

Sources: [cpp/include/cuvs/neighbors/common.hpp:67-68](), [python/cuvs_bench/cuvs_bench/config/algos/cuvs_cagra.yaml:5-13](), [python/cuvs_bench/cuvs_bench/config/algos/cuvs_cagra.yaml:34-77](), [python/cuvs_bench/cuvs_bench/config/algos/constraints/__init__.py:130-132]()

## Quantization & Inverted File (IVF)

Inverted-file search works with selected lists, with `n_probes` controlling how many are searched in the IVF benchmark parameters. The shared IVF implementation computes cumulative chunk offsets for the selected clusters and maps result positions back to database indices. [cpp/bench/ann/src/cuvs/cuvs_ann_bench_param_parser.h:80-98](), [cpp/src/neighbors/ivf_common.cu:17-50](), [cpp/src/neighbors/ivf_common.cuh:141-146]()

### IVF-PQ: Inverted File with Product Quantization

IVF-PQ combines list-based search with product-quantization configuration. Its exposed parameters include `pq_bits`, `pq_dim`, and codebook kind; the shared VPQ parameters document the general size-versus-recall trade-off of smaller PQ bit widths. For details, see [IVF-PQ: Inverted File with Product Quantization](#3.2). [cpp/bench/ann/src/cuvs/cuvs_ann_bench_param_parser.h:124-149](), [cpp/include/cuvs/neighbors/common.hpp:70-87]()

### IVF-Flat, IVF-SQ, IVF-Binary & IVF-RaBitQ

These variants provide alternative inverted-file representations. The IVF-Flat index stores list data and associated indices, along with cluster centers and list sizes; IVF-SQ, IVF-Binary, and IVF-RaBitQ are separate benchmarked families. Their representation and operational differences are detailed on the child page. For details, see [IVF-Flat, IVF-SQ, IVF-Binary & IVF-RaBitQ](#3.3). [cpp/src/neighbors/ivf_flat_index.cpp:28-46](), [cpp/bench/ann/src/cuvs/cuvs_ann_bench_param_parser.h:12-16](), [cpp/bench/ann/src/cuvs/cuvs_ann_bench_param_parser.h:27-48]()

Sources: [cpp/bench/ann/src/cuvs/cuvs_ann_bench_param_parser.h:80-98](), [cpp/src/neighbors/ivf_common.cu:17-50](), [cpp/src/neighbors/ivf_common.cuh:141-146](), [cpp/bench/ann/src/cuvs/cuvs_ann_bench_param_parser.h:124-149](), [cpp/include/cuvs/neighbors/common.hpp:70-87](), [cpp/src/neighbors/ivf_flat_index.cpp:28-46](), [cpp/bench/ann/src/cuvs/cuvs_ann_bench_param_parser.h:12-16](), [cpp/bench/ann/src/cuvs/cuvs_ann_bench_param_parser.h:27-48]()

## Specialized & Exact Search

### Brute Force, ScaNN, Vamana & Other Algorithms

The neighbors build-algorithm enum includes `BRUTE_FORCE` as a graph-build option. The broader algorithm collection also includes exact brute-force KNN, ScaNN, Vamana/DiskANN, ball cover, and all-neighbors construction; see the child page for family-specific detail. For details, see [Brute Force, ScaNN, Vamana & Other Algorithms](#3.6). [cpp/include/cuvs/neighbors/common.hpp:67-68]()

Sources: [cpp/include/cuvs/neighbors/common.hpp:67-68]()

## Mapping Algorithms to Code Entities

These diagrams connect algorithm concepts to code symbols that can be searched in the repository.

### Algorithm Families and Shared Neighbors Types

Title: "Algorithm Families and Shared Neighbors Types"

```mermaid
graph TD
    Shared["cuvs::neighbors::index"]
    Params["cuvs::neighbors::index_params"]
    BuildAlgo["GRAPH_BUILD_ALGO"]
    CAGRA["cuvs::neighbors::cagra"]
    IVFPQ["cuvs::neighbors::ivf_pq"]
    IVFFlat["cuvs::neighbors::ivf_flat"]
    NNDescent["cuvs::neighbors::nn_descent"]
    BruteForce["BRUTE_FORCE"]
    IVFPQBuild["IVF_PQ"]
    NNDescentBuild["NN_DESCENT"]
    ACE["ACE"]
    Shared --> CAGRA
    Shared --> IVFPQ
    Shared --> IVFFlat
    Params --> BuildAlgo
    BuildAlgo --> BruteForce
    BuildAlgo --> IVFPQBuild
    BuildAlgo --> NNDescentBuild
    BuildAlgo --> ACE
    NNDescent --> NNDescentBuild
```

Sources: [cpp/include/cuvs/neighbors/common.hpp:67-68](), [cpp/include/cuvs/neighbors/common.hpp:130-146](), [cpp/bench/ann/src/cuvs/cuvs_cagra_wrapper.h:13-20]()

### CAGRA Benchmark Configuration and Build Choices

Title: "CAGRA Benchmark Configuration to Code Entities"

```mermaid
flowchart LR
    Config["cuvs_cagra.yaml"]
    Build["graph_build_algo"]
    Search["search_width"]
    Degree["graph_degree"]
    NND["NN_DESCENT"]
    PQ["IVF_PQ"]
    Merge["merge_type"]
    Fastener["FASTENER"]
    Rebuild["REBUILD"]
    Config --> Build
    Config --> Search
    Config --> Degree
    Build --> NND
    Build --> PQ
    Config --> Merge
    Merge --> Fastener
    Merge --> Rebuild
```

Sources: [python/cuvs_bench/cuvs_bench/config/algos/cuvs_cagra.yaml:1-13](), [python/cuvs_bench/cuvs_bench/config/algos/cuvs_cagra.yaml:34-77]()

## Advanced Index Features

Advanced features operate across or alongside individual index families. Refinement reranks a set of approximate candidates by calculating their distances to the query and selecting the top `k`; it can therefore complement a compressed or approximate search. Other topics in this area include dynamic batching, multi-GPU search, and prefiltering. For details, see [Advanced Index Features](#3.7). [cpp/include/cuvs/neighbors/refine.hpp:25-33](), [cpp/bench/ann/src/cuvs/cuvs_cagra_wrapper.h:150-162]()

Sources: [cpp/include/cuvs/neighbors/refine.hpp:25-33](), [cpp/bench/ann/src/cuvs/cuvs_cagra_wrapper.h:150-162]()

---

