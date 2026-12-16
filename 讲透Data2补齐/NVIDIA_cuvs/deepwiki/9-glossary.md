<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/cuvs · page 9 Glossary · fetched 2026-11-22 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/src/neighbors/mg_cagra.cpp](c/src/neighbors/mg_cagra.cpp)
- [cpp/bench/ann/src/cuvs/cuvs_ann_bench_param_parser.h](cpp/bench/ann/src/cuvs/cuvs_ann_bench_param_parser.h)
- [cpp/bench/ann/src/cuvs/cuvs_cagra_diskann_wrapper.h](cpp/bench/ann/src/cuvs/cuvs_cagra_diskann_wrapper.h)
- [cpp/bench/ann/src/cuvs/cuvs_cagra_wrapper.h](cpp/bench/ann/src/cuvs/cuvs_cagra_wrapper.h)
- [cpp/bench/ann/src/cuvs/cuvs_mg_cagra_wrapper.h](cpp/bench/ann/src/cuvs/cuvs_mg_cagra_wrapper.h)
- [cpp/include/cuvs/cluster/kmeans.hpp](cpp/include/cuvs/cluster/kmeans.hpp)
- [cpp/include/cuvs/neighbors/cagra.hpp](cpp/include/cuvs/neighbors/cagra.hpp)
- [cpp/include/cuvs/neighbors/common.hpp](cpp/include/cuvs/neighbors/common.hpp)
- [cpp/src/cluster/detail/kmeans.cuh](cpp/src/cluster/detail/kmeans.cuh)
- [cpp/src/cluster/detail/kmeans_balanced.cuh](cpp/src/cluster/detail/kmeans_balanced.cuh)
- [cpp/src/cluster/detail/kmeans_common.cuh](cpp/src/cluster/detail/kmeans_common.cuh)
- [cpp/src/cluster/detail/kmeans_mg.cuh](cpp/src/cluster/detail/kmeans_mg.cuh)
- [cpp/src/cluster/detail/minClusterDistanceCompute.cu](cpp/src/cluster/detail/minClusterDistanceCompute.cu)
- [cpp/src/cluster/kmeans.cuh](cpp/src/cluster/kmeans.cuh)
- [cpp/src/distance/detail/fused_distance_nn.cuh](cpp/src/distance/detail/fused_distance_nn.cuh)
- [cpp/src/distance/detail/fused_distance_nn/cutile/fused_1nn_tile.cu](cpp/src/distance/detail/fused_distance_nn/cutile/fused_1nn_tile.cu)
- [cpp/src/distance/fused_distance_nn-inl.cuh](cpp/src/distance/fused_distance_nn-inl.cuh)
- [cpp/src/distance/top_1_nn.cu](cpp/src/distance/top_1_nn.cu)
- [cpp/src/distance/top_1_nn.cuh](cpp/src/distance/top_1_nn.cuh)
- [cpp/src/neighbors/cagra.cuh](cpp/src/neighbors/cagra.cuh)
- [cpp/src/neighbors/cagra_merge_inst.cu.in](cpp/src/neighbors/cagra_merge_inst.cu.in)
- [cpp/src/neighbors/detail/cagra/add_nodes.cuh](cpp/src/neighbors/detail/cagra/add_nodes.cuh)
- [cpp/src/neighbors/detail/cagra/cagra_build.cuh](cpp/src/neighbors/detail/cagra/cagra_build.cuh)
- [cpp/src/neighbors/detail/cagra/cagra_merge.cuh](cpp/src/neighbors/detail/cagra/cagra_merge.cuh)
- [cpp/src/neighbors/detail/cagra/graph_core.cuh](cpp/src/neighbors/detail/cagra/graph_core.cuh)
- [cpp/src/neighbors/mg/mg_cagra_inst.cu.in](cpp/src/neighbors/mg/mg_cagra_inst.cu.in)
- [cpp/tests/cluster/cluster_cost.cu](cpp/tests/cluster/cluster_cost.cu)
- [cpp/tests/cluster/kmeans.cu](cpp/tests/cluster/kmeans.cu)
- [cpp/tests/cluster/kmeans_predict_batching.cu](cpp/tests/cluster/kmeans_predict_batching.cu)
- [cpp/tests/neighbors/ann_cagra.cuh](cpp/tests/neighbors/ann_cagra.cuh)
- [cpp/tests/neighbors/ann_cagra/test_merge_fastener.cu](cpp/tests/neighbors/ann_cagra/test_merge_fastener.cu)
- [cpp/tests/neighbors/distance_nn.cu](cpp/tests/neighbors/distance_nn.cu)
- [cpp/tests/neighbors/mg.cuh](cpp/tests/neighbors/mg.cuh)
- [python/cuvs_bench/cuvs_bench/config/algos/constraints/__init__.py](python/cuvs_bench/cuvs_bench/config/algos/constraints/__init__.py)
- [python/cuvs_bench/cuvs_bench/config/algos/cuvs_cagra.yaml](python/cuvs_bench/cuvs_bench/config/algos/cuvs_cagra.yaml)

</details>



This page defines cuVS-specific algorithm names, abbreviations, and domain concepts using the C++ implementation and API declarations available here. It focuses on CAGRA, graph construction, dataset representations, distance calculations, and K-Means; language-binding and C-API terms are included only where the available source files define them.

Sources: [cpp/include/cuvs/neighbors/cagra.hpp:43-81](), [cpp/include/cuvs/neighbors/common.hpp:67-80](), [cpp/include/cuvs/cluster/kmeans.hpp:23-29]()

---

## Core Concepts

### Resources

A `raft::resources` argument supplies the resource context used by the shown C++ algorithms. For example, CAGRA graph construction and K-Means helpers accept it, and K-Means code obtains the CUDA stream from it. The available source does not define `cuvsResources_t` or establish that a particular RAFT class is the resource type used in every language binding. [cpp/src/neighbors/detail/cagra/cagra_build.cuh:114-128](), [cpp/src/cluster/detail/kmeans.cuh:63-77](), [cpp/src/cluster/detail/kmeans.cuh:137-149]()

Sources: [cpp/src/neighbors/detail/cagra/cagra_build.cuh:114-128](), [cpp/src/cluster/detail/kmeans.cuh:63-77](), [cpp/src/cluster/detail/kmeans.cuh:137-149]()

### Dataset Views and Tensors

A `raft::mdspan` represents a matrix view passed to graph-building code; the shown CAGRA helper accepts a row-major dataset view and writes a host matrix of neighbor indices. The neighbors API distinguishes dataset representations such as empty, padded, standard, and VPQ, and separately distinguishes owning `dataset` objects from non-owning `dataset_view` objects. [cpp/src/neighbors/detail/cagra/cagra_build.cuh:160-165](), [cpp/src/neighbors/cagra.cuh:121-138](), [cpp/include/cuvs/neighbors/common.hpp:163-177]()

Sources: [cpp/src/neighbors/detail/cagra/cagra_build.cuh:160-165](), [cpp/src/neighbors/cagra.cuh:121-138](), [cpp/include/cuvs/neighbors/common.hpp:163-177]()

---

## Algorithm Glossary

### CAGRA (CUDA Accelerated Graph-based nearest-neighbor search)

CAGRA is cuVS’s graph-based approximate nearest-neighbor index. Its public API defines search choices `SINGLE_CTA`, `MULTI_CTA`, `MULTI_KERNEL`, and `AUTO`; search parameters include `itopk_size`, `search_width`, and iteration limits. The API describes `itopk_size` as the main accuracy-versus-speed control: retaining more intermediate candidates improves search accuracy. [cpp/include/cuvs/neighbors/cagra.hpp:43-81]()

The CAGRA implementation builds and searches graph indices, and its graph is a dense matrix of neighbor indices with a fixed number of neighbors per point. Graph construction can use IVF-PQ or NN-Descent as a building block; the available API documentation identifies both as alternatives for producing the initial kNN graph. [cpp/src/neighbors/cagra.cuh:83-91](), [cpp/src/neighbors/cagra.cuh:121-167]()

Sources: [cpp/include/cuvs/neighbors/cagra.hpp:43-81](), [cpp/src/neighbors/cagra.cuh:83-91](), [cpp/src/neighbors/cagra.cuh:121-167]()

### ACE (Augmented Core Extraction)

ACE is the expansion of the graph-build name used by the CAGRA API: `Augmented Core Extraction`. The API declares specialized `ace_params` for partitioned graph construction and notes that the partition count can be automatically derived from available host and GPU memory. [cpp/include/cuvs/neighbors/cagra.hpp:172-180]()

Sources: [cpp/include/cuvs/neighbors/cagra.hpp:172-180]()

### IVF-PQ (Inverted File with Product Quantization)

IVF-PQ combines an inverted-file partitioning approach with product-quantized vector representations. In the CAGRA graph-build API, `graph_build_params::ivf_pq_params` selects an IVF-PQ-based kNN graph build; the implementation shown accepts `L2Expanded`, `InnerProduct`, and `CosineExpanded` metrics for that path. [cpp/src/neighbors/cagra.cuh:83-91](), [cpp/src/neighbors/detail/cagra/cagra_build.cuh:160-170]()

The shared `vpq_params` type names PQ-related controls including `pq_bits`, `pq_dim`, and `vq_n_centers`. Its documentation describes `pq_bits` as the compressed element bit length and `vq_n_centers` as the number of coarse vector-quantization centers. [cpp/include/cuvs/neighbors/common.hpp:70-94]()

Sources: [cpp/src/neighbors/cagra.cuh:83-91](), [cpp/src/neighbors/detail/cagra/cagra_build.cuh:160-170](), [cpp/include/cuvs/neighbors/common.hpp:70-94]()

### NN-Descent

NN-Descent constructs a kNN graph and is one of the graph-build alternatives exposed for CAGRA. The CAGRA API documents an NN-Descent graph as a dense neighbor-index matrix with a fixed neighbor count per point. [cpp/src/neighbors/cagra.cuh:141-167]()

K-Means also exposes optional approximate nearest-centroid assignment through CAGRA. Its `ann_assignment_params` configures a centroid index and search; the documented defaults use NN-Descent for that small centroid graph and set `itopk_size` to 32. [cpp/include/cuvs/cluster/kmeans.hpp:36-63]()

Sources: [cpp/src/neighbors/cagra.cuh:141-167](), [cpp/include/cuvs/cluster/kmeans.hpp:36-63]()

### K-Means

K-Means groups input samples around generated or supplied centroids. The public parameter type supports K-Means++ initialization, random sample initialization, or caller-provided centroid arrays, and exposes controls including `n_clusters`, `max_iter`, and convergence tolerance. [cpp/include/cuvs/cluster/kmeans.hpp:66-111]()

The implementation’s `kmeansPlusPlus` helper selects centroid candidates according to the documented K-Means++ strategy, while `cluster_cost` computes distances to centroids and reduces them into a cost. [cpp/src/cluster/detail/kmeans.cuh:109-143](), [cpp/src/cluster/detail/kmeans.cuh:63-103]()

Sources: [cpp/include/cuvs/cluster/kmeans.hpp:66-111](), [cpp/src/cluster/detail/kmeans.cuh:63-143]()

### Balanced K-Means

Balanced K-Means is identified as a distinct K-Means type by `kmeans_type::KMeansBalanced`. The neighbors API’s VPQ parameters select balanced K-Means as the default type for PQ training, and describe it as tending to be faster when the number of points per cluster is approximately equal. [cpp/include/cuvs/neighbors/common.hpp:52-60](), [cpp/include/cuvs/neighbors/common.hpp:108-114]()

Sources: [cpp/include/cuvs/neighbors/common.hpp:52-60](), [cpp/include/cuvs/neighbors/common.hpp:108-114]()

---

## Implementation Concepts

### System Mapping: Natural Language to Code

This diagram maps user tasks to the C++ code entities that represent them in the available source. CAGRA graph construction exposes IVF-PQ and NN-Descent paths; K-Means exposes parameters and implementation helpers for centroid initialization and cluster cost. [cpp/src/neighbors/cagra.cuh:121-167](), [cpp/include/cuvs/cluster/kmeans.hpp:66-111](), [cpp/src/cluster/detail/kmeans.cuh:63-143]()

Title: "User Tasks to C++ Entities"
```mermaid
graph TD
    subgraph "Natural Language Space"
        Build["Build a CAGRA kNN graph"]
        Search["Tune CAGRA graph search"]
        Cluster["Initialize and fit K-Means"]
    end

    subgraph "Code Entity Space"
        GraphAPI["cagra::build_knn_graph"]
        IVFPath["graph_build_params::ivf_pq_params"]
        NNPath["nn_descent_params"]
        SearchParams["cagra::search_params"]
        IterTopK["search_params::itopk_size"]
        KMeansParams["kmeans::params"]
        Seed["kmeansPlusPlus"]
        Cost["cluster_cost"]
    end

    Build --> GraphAPI
    GraphAPI --> IVFPath
    GraphAPI --> NNPath
    Search --> SearchParams
    SearchParams --> IterTopK
    Cluster --> KMeansParams
    KMeansParams --> Seed
    KMeansParams --> Cost
```

Sources: [cpp/src/neighbors/cagra.cuh:121-167](), [cpp/include/cuvs/neighbors/cagra.hpp:56-81](), [cpp/include/cuvs/cluster/kmeans.hpp:66-111](), [cpp/src/cluster/detail/kmeans.cuh:63-143]()

### Data Flow: CAGRA Graph Construction

The CAGRA API describes a kNN graph as the first building block for the index. The shown graph-build entry points construct that graph using IVF-PQ or NN-Descent; the IVF-PQ implementation checks supported distance metrics, and the graph-building helpers write neighbor indices while excluding self-neighbors. [cpp/src/neighbors/cagra.cuh:83-91](), [cpp/src/neighbors/cagra.cuh:121-167](), [cpp/src/neighbors/detail/cagra/cagra_build.cuh:160-170](), [cpp/src/neighbors/detail/cagra/cagra_build.cuh:90-111]()

Title: "CAGRA Graph Construction Flow"
```mermaid
graph LR
    Dataset["row_major dataset mdspan"]
    BuildAPI["cagra::build_knn_graph"]
    IVF["graph_build_params::ivf_pq_params"]
    NN["nn_descent_params"]
    Graph["knn_graph host matrix"]
    Index["cagra::index or device_padded_index"]

    Dataset --> BuildAPI
    BuildAPI --> IVF
    BuildAPI --> NN
    IVF --> Graph
    NN --> Graph
    Graph --> Index
```

Sources: [cpp/src/neighbors/cagra.cuh:83-91](), [cpp/src/neighbors/cagra.cuh:121-167](), [cpp/src/neighbors/detail/cagra/cagra_build.cuh:90-111]()

### System Mapping: Graph Search and Centroid Assignment

CAGRA search parameters expose candidate retention and traversal controls. In K-Means, `ann_assignment_params` uses a CAGRA index over centroids to find approximate nearest-centroid assignments; its documented defaults select NN-Descent graph construction and an `itopk_size` of 32. [cpp/include/cuvs/neighbors/cagra.hpp:56-81](), [cpp/include/cuvs/cluster/kmeans.hpp:36-63]()

Title: "Search and Assignment Code Entities"
```mermaid
graph TD
    subgraph "Natural Language Space"
        Query["Search a CAGRA index"]
        Assign["Assign samples to nearest centroids"]
    end

    subgraph "Code Entity Space"
        SearchParams["cagra::search_params"]
        SearchAlgo["search_params::algo"]
        SearchWidth["search_params::search_width"]
        Itopk["search_params::itopk_size"]
        Assignment["kmeans::ann_assignment_params"]
        CentroidIndex["ann_assignment_params::index_params"]
        CentroidSearch["ann_assignment_params::search_params"]
        NNBuild["graph_build_params::nn_descent_params"]
    end

    Query --> SearchParams
    SearchParams --> SearchAlgo
    SearchParams --> SearchWidth
    SearchParams --> Itopk
    Assign --> Assignment
    Assignment --> CentroidIndex
    Assignment --> CentroidSearch
    CentroidIndex --> NNBuild
```

Sources: [cpp/include/cuvs/neighbors/cagra.hpp:43-81](), [cpp/include/cuvs/cluster/kmeans.hpp:36-63]()

---

## Abbreviations & Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **ANN** | Approximate nearest neighbors; the neighbors API describes its index structures as approximate KNN indexes. | [cpp/include/cuvs/neighbors/common.hpp:130-146]() |
| **ACE** | Augmented Core Extraction; a specialized partitioned CAGRA graph-build option. | [cpp/include/cuvs/neighbors/cagra.hpp:172-180]() |
| **CTA** | CUDA thread block; the CAGRA search algorithm names include `SINGLE_CTA` and `MULTI_CTA`. | [cpp/include/cuvs/neighbors/cagra.hpp:43-50]() |
| **IVF** | Inverted File; part of the IVF-PQ graph-build method name. | [cpp/src/neighbors/cagra.cuh:83-91]() |
| **kNN** | k-Nearest Neighbors; graph rows store neighbor indices for dataset points. | [cpp/src/neighbors/cagra.cuh:83-91]() |
| **PQ** | Product Quantization; referenced by the `vpq_params` PQ bit-length and dimension controls. | [cpp/include/cuvs/neighbors/common.hpp:70-94]() |
| **RAFT** | The foundational resource and multidimensional-view types used in the shown cuVS C++ interfaces and implementations. | [cpp/include/cuvs/neighbors/common.hpp:10-23](), [cpp/src/neighbors/detail/cagra/cagra_build.cuh:15-25]() |
| **VPQ** | Vector quantization representation/configuration; the shared API declares `vpq_params` for PQ compression and recognizes VPQ datasets. | [cpp/include/cuvs/neighbors/common.hpp:70-94](), [cpp/include/cuvs/neighbors/common.hpp:163-177]() |
| **L2Expanded** | A distance metric used by CAGRA graph construction and the default K-Means metric. | [cpp/src/neighbors/detail/cagra/cagra_build.cuh:167-170](), [cpp/include/cuvs/cluster/kmeans.hpp:23-29]() |
| **InnerProduct** | A distance metric accepted by the shown IVF-PQ CAGRA graph-build path. | [cpp/src/neighbors/detail/cagra/cagra_build.cuh:167-170]() |

Sources: [cpp/include/cuvs/neighbors/common.hpp:10-23](), [cpp/include/cuvs/neighbors/common.hpp:70-94](), [cpp/include/cuvs/neighbors/common.hpp:130-177](), [cpp/include/cuvs/neighbors/cagra.hpp:43-50](), [cpp/src/neighbors/cagra.cuh:83-91](), [cpp/src/neighbors/detail/cagra/cagra_build.cuh:167-170](), [cpp/include/cuvs/cluster/kmeans.hpp:23-29]()