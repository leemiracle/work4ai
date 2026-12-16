<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/cuvs · page 4 Clustering & Preprocessing · fetched 2026-11-22 -->

# Clustering & Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/src/preprocessing/quantize/pq.cpp](c/src/preprocessing/quantize/pq.cpp)
- [cpp/src/cluster/detail/kmeans_ann_assignment_core.cuh](cpp/src/cluster/detail/kmeans_ann_assignment_core.cuh)
- [cpp/src/distance/detail/top_1_nn_cagra.cuh](cpp/src/distance/detail/top_1_nn_cagra.cuh)
- [fern/pages/c_api/c-api-distance-distance.md](fern/pages/c_api/c-api-distance-distance.md)
- [fern/pages/c_api/c-api-neighbors-hnsw.md](fern/pages/c_api/c-api-neighbors-hnsw.md)
- [fern/pages/c_api/c-api-neighbors-mg-common.md](fern/pages/c_api/c-api-neighbors-mg-common.md)
- [fern/pages/cpp_api/cpp-api-cluster-agglomerative.md](fern/pages/cpp_api/cpp-api-cluster-agglomerative.md)
- [fern/pages/cpp_api/cpp-api-cluster-kmeans.md](fern/pages/cpp_api/cpp-api-cluster-kmeans.md)
- [fern/pages/cpp_api/cpp-api-distance-distance.md](fern/pages/cpp_api/cpp-api-distance-distance.md)
- [fern/pages/cpp_api/cpp-api-neighbors-cagra.md](fern/pages/cpp_api/cpp-api-neighbors-cagra.md)
- [fern/pages/cpp_api/cpp-api-neighbors-common.md](fern/pages/cpp_api/cpp-api-neighbors-common.md)
- [fern/pages/cpp_api/cpp-api-neighbors-hnsw.md](fern/pages/cpp_api/cpp-api-neighbors-hnsw.md)
- [fern/pages/cpp_api/cpp-api-neighbors-ivf-pq.md](fern/pages/cpp_api/cpp-api-neighbors-ivf-pq.md)
- [fern/pages/cpp_api/cpp-api-preprocessing-quantize-pq.md](fern/pages/cpp_api/cpp-api-preprocessing-quantize-pq.md)
- [fern/pages/python_api/python-api-neighbors-hnsw.md](fern/pages/python_api/python-api-neighbors-hnsw.md)

</details>



## Purpose and scope

cuVS clustering and preprocessing covers methods for assigning vectors to clusters, building cluster hierarchies, and preparing or compressing vectors for downstream workflows. K-Means parameters include cluster count, initialization, iteration limits, and an optional approximate nearest-centroid assignment; agglomerative clustering exposes single-linkage output through a dendrogram and labels; product quantization provides build and transform operations. For algorithm details, see the child pages below. [fern/pages/cpp_api/cpp-api-cluster-kmeans.md:55-76](), [fern/pages/cpp_api/cpp-api-cluster-agglomerative.md:30-68](), [fern/pages/cpp_api/cpp-api-preprocessing-quantize-pq.md:108-165]()

Sources: [fern/pages/cpp_api/cpp-api-cluster-kmeans.md:55-76](), [fern/pages/cpp_api/cpp-api-cluster-agglomerative.md:30-68](), [fern/pages/cpp_api/cpp-api-preprocessing-quantize-pq.md:108-165]()

### Overview of Capabilities

| Area | Role in the broader workflow | Details |
|---|---|---|
| K-Means | Forms clusters and centroids; its parameters also support an optional CAGRA-based centroid assignment path. | [K-Means Clustering](#4.1) |
| Agglomerative clustering and graph connectivity | Produces single-linkage clustering outputs; linkage can use pairwise distances or a KNN graph. | [Agglomerative Clustering & Graph Connectivity](#4.2) |
| Preprocessing and quantization | Prepares or encodes vectors; product quantization exposes codebook build and data transform operations. | [Vector Preprocessing & Quantization](#4.3) |
| GMM and cluster statistics | Covers model-based clustering and evaluation topics. | [Gaussian Mixture Models & Cluster Statistics](#4.4) |

K-Means also appears in quantization-related workflows: product quantization parameters select regular or balanced K-Means for codebook training, and CAGRA’s VPQ parameters include a K-Means type for training. [fern/pages/cpp_api/cpp-api-preprocessing-quantize-pq.md:21-49](), [fern/pages/cpp_api/cpp-api-neighbors-cagra.md:36-67]()

Sources: [fern/pages/cpp_api/cpp-api-cluster-kmeans.md:55-76](), [fern/pages/cpp_api/cpp-api-cluster-agglomerative.md:30-68](), [fern/pages/cpp_api/cpp-api-preprocessing-quantize-pq.md:21-49](), [fern/pages/cpp_api/cpp-api-neighbors-cagra.md:36-67]()

### System Architecture: Clustering Components

The diagrams connect user-facing concepts to documented C++ API entities. The first shows K-Means parameter and algorithm names; the second maps product quantization’s build-and-transform workflow to its API names. [fern/pages/cpp_api/cpp-api-cluster-kmeans.md:55-76](), [fern/pages/cpp_api/cpp-api-preprocessing-quantize-pq.md:88-165]()

**K-Means concept-to-API map**

```mermaid
graph LR
    subgraph "Natural Language Space"
        CLUSTERING["K-Means clustering"]
        INITIALIZATION["Centroid initialization"]
        ASSIGNMENT["Nearest-centroid assignment"]
    end

    subgraph "Code Entity Space"
        PARAMS["cluster::kmeans::params"]
        INIT["InitMethod"]
        ANN_PARAMS["ann_assignment_params"]
        USE_ANN["use_ann_for_assignment"]
        KMEANS_TYPE["cluster::kmeans::kmeans_type"]
    end

    CLUSTERING --> PARAMS
    INITIALIZATION --> INIT
    ASSIGNMENT --> ANN_PARAMS
    ASSIGNMENT --> USE_ANN
    CLUSTERING --> KMEANS_TYPE
```

Sources: [fern/pages/cpp_api/cpp-api-cluster-kmeans.md:55-76](), [fern/pages/cpp_api/cpp-api-cluster-kmeans.md:83-94](), [fern/pages/cpp_api/cpp-api-neighbors-common.md:11-23]()

**Quantization concept-to-API map**

```mermaid
graph LR
    subgraph "Natural Language Space"
        TRAIN["Train product quantizer"]
        ENCODE["Encode dataset"]
        DECODE["Reconstruct from codes"]
    end

    subgraph "Code Entity Space"
        PQ_PARAMS["preprocessing::quantize::pq::params"]
        BUILD["preprocessing::quantize::pq::build"]
        QUANTIZER["preprocessing::quantize::pq::quantizer"]
        TRANSFORM["preprocessing::quantize::pq::transform"]
        INVERSE["preprocessing::quantize::pq::inverse_transform"]
    end

    TRAIN --> PQ_PARAMS
    TRAIN --> BUILD
    BUILD --> QUANTIZER
    ENCODE --> TRANSFORM
    DECODE --> INVERSE
```

Sources: [fern/pages/cpp_api/cpp-api-preprocessing-quantize-pq.md:21-36](), [fern/pages/cpp_api/cpp-api-preprocessing-quantize-pq.md:88-117](), [fern/pages/cpp_api/cpp-api-preprocessing-quantize-pq.md:155-165]()

---

## K-Means Clustering

The K-Means API groups shared settings in `cluster::kmeans::base_params` and algorithm settings in `cluster::kmeans::params`. The parameters include `n_clusters`, `init`, `max_iter`, and an optional `ann_assignment_params` for approximate centroid assignment. The algorithm type is represented by `cluster::kmeans::kmeans_type`, with `KMeans` and `KMeansBalanced` values. [fern/pages/cpp_api/cpp-api-cluster-kmeans.md:11-20](), [fern/pages/cpp_api/cpp-api-cluster-kmeans.md:55-76](), [fern/pages/cpp_api/cpp-api-neighbors-common.md:11-23]()

K-Means connects clustering with quantization and graph workflows: PQ training accepts regular or balanced K-Means parameters, while the optional approximate assignment settings refer to CAGRA build and search parameters. For details, see [K-Means Clustering](#4.1). [fern/pages/cpp_api/cpp-api-preprocessing-quantize-pq.md:21-49](), [fern/pages/cpp_api/cpp-api-cluster-kmeans.md:30-53]()

Sources: [fern/pages/cpp_api/cpp-api-cluster-kmeans.md:11-20](), [fern/pages/cpp_api/cpp-api-cluster-kmeans.md:30-76](), [fern/pages/cpp_api/cpp-api-neighbors-common.md:11-23](), [fern/pages/cpp_api/cpp-api-preprocessing-quantize-pq.md:21-49]()

---

## Agglomerative Clustering & Graph Connectivity

The `cluster::agglomerative::single_linkage` API produces a dendrogram and cluster labels. Its `Linkage` option distinguishes `PAIRWISE` and `KNN_GRAPH`; the API documentation describes the KNN-graph option as a way to control memory use, with the trade-off of potentially requiring additional MST iterations. [fern/pages/cpp_api/cpp-api-cluster-agglomerative.md:11-28](), [fern/pages/cpp_api/cpp-api-cluster-agglomerative.md:30-64]()

The same API documentation describes `build_linkage` as building a KNN graph, connecting graph components, and building linkage. For the single-linkage and spectral-clustering pipeline details, see [Agglomerative Clustering & Graph Connectivity](#4.2). [fern/pages/cpp_api/cpp-api-cluster-agglomerative.md:110-126]()

Sources: [fern/pages/cpp_api/cpp-api-cluster-agglomerative.md:11-28](), [fern/pages/cpp_api/cpp-api-cluster-agglomerative.md:30-64](), [fern/pages/cpp_api/cpp-api-cluster-agglomerative.md:110-126]()

---

## Vector Preprocessing & Quantization

The preprocessing API documented here centers on `preprocessing::quantize::pq`: `build` trains a quantizer, `transform` applies it to a dataset, and the `quantizer` stores parameters and codebooks. Its parameters include product-quantization dimensions and bits, optional vector quantization, and the K-Means variant used for training. For PCA, spectral embedding, other quantization methods, and language APIs, see [Vector Preprocessing & Quantization](#4.3). [fern/pages/cpp_api/cpp-api-preprocessing-quantize-pq.md:21-49](), [fern/pages/cpp_api/cpp-api-preprocessing-quantize-pq.md:88-117](), [fern/pages/cpp_api/cpp-api-preprocessing-quantize-pq.md:155-165]()

The C API implementation of product quantization accepts DLPack tensors, dispatches build and transform operations based on host or device accessibility, and stores the quantizer through an opaque address field. [c/src/preprocessing/quantize/pq.cpp:18-55](), [c/src/preprocessing/quantize/pq.cpp:58-86](), [c/src/preprocessing/quantize/pq.cpp:144-159]()

Sources: [fern/pages/cpp_api/cpp-api-preprocessing-quantize-pq.md:21-49](), [fern/pages/cpp_api/cpp-api-preprocessing-quantize-pq.md:88-117](), [fern/pages/cpp_api/cpp-api-preprocessing-quantize-pq.md:155-165](), [c/src/preprocessing/quantize/pq.cpp:18-55](), [c/src/preprocessing/quantize/pq.cpp:58-86](), [c/src/preprocessing/quantize/pq.cpp:144-159]()

---

## Gaussian Mixture Models & Cluster Statistics

This child page covers Gaussian Mixture Model fitting and prediction, plus cluster-statistics topics including silhouette and trustworthiness scores. See [Gaussian Mixture Models & Cluster Statistics](#4.4) for details.

Sources: [fern/pages/cpp_api/cpp-api-cluster-kmeans.md:5-8]()

---

