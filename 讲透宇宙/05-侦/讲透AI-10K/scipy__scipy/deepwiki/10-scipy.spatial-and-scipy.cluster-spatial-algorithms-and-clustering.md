<!-- source: DeepWiki mcp.deepwiki.com · repo scipy/scipy · page 10 scipy.spatial and scipy.cluster - Spatial Algorithms and Clustering · fetched 2026-11-19 -->

# scipy.spatial and scipy.cluster - Spatial Algorithms and Clustering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/benchmarks/array_api.py](benchmarks/benchmarks/array_api.py)
- [benchmarks/benchmarks/cluster.py](benchmarks/benchmarks/cluster.py)
- [scipy/_build_utils/src/npy_2_compat.h](scipy/_build_utils/src/npy_2_compat.h)
- [scipy/cluster/_hierarchy.pyx](scipy/cluster/_hierarchy.pyx)
- [scipy/cluster/_optimal_leaf_ordering.pyx](scipy/cluster/_optimal_leaf_ordering.pyx)
- [scipy/cluster/_structures.pxi](scipy/cluster/_structures.pxi)
- [scipy/cluster/hierarchy.py](scipy/cluster/hierarchy.py)
- [scipy/cluster/tests/hierarchy_test_data.py](scipy/cluster/tests/hierarchy_test_data.py)
- [scipy/cluster/tests/test_hierarchy.py](scipy/cluster/tests/test_hierarchy.py)
- [scipy/cluster/tests/test_vq.py](scipy/cluster/tests/test_vq.py)
- [scipy/cluster/vq.py](scipy/cluster/vq.py)
- [scipy/spatial/distance.py](scipy/spatial/distance.py)
- [scipy/spatial/distance.pyi](scipy/spatial/distance.pyi)
- [scipy/spatial/src/distance_impl.h](scipy/spatial/src/distance_impl.h)
- [scipy/spatial/src/distance_metrics.h](scipy/spatial/src/distance_metrics.h)
- [scipy/spatial/src/distance_pybind.cpp](scipy/spatial/src/distance_pybind.cpp)
- [scipy/spatial/src/distance_wrap.c](scipy/spatial/src/distance_wrap.c)
- [scipy/spatial/src/function_ref.h](scipy/spatial/src/function_ref.h)
- [scipy/spatial/src/views.h](scipy/spatial/src/views.h)
- [scipy/spatial/tests/test_distance.py](scipy/spatial/tests/test_distance.py)
- [scipy/special/_ellip_harm.pxd](scipy/special/_ellip_harm.pxd)
- [scipy/special/_ellip_harm.py](scipy/special/_ellip_harm.py)
- [scipy/special/_ellip_harm_2.pxd](scipy/special/_ellip_harm_2.pxd)
- [scipy/special/_ellip_harm_2.pyx](scipy/special/_ellip_harm_2.pyx)
- [scipy/special/lapack_defs.h](scipy/special/lapack_defs.h)
- [scipy/special/tests/test_ellip_harm.py](scipy/special/tests/test_ellip_harm.py)

</details>



## Purpose and Scope

This document covers the spatial algorithms and clustering functionality in SciPy, encompassing two closely related modules:

- **`scipy.spatial`**: Provides spatial data structures and algorithms, including distance metrics, spatial data structures (KD-trees, Voronoi diagrams, Delaunay triangulation), and geometric transformations
- **`scipy.cluster`**: Implements clustering algorithms including hierarchical clustering and k-means/vector quantization

This page focuses primarily on **distance computation** and **clustering algorithms**. For other spatial functionality (KD-trees, Voronoi, Delaunay), see the main scipy.spatial documentation.

**Related pages:**
- For statistical analysis functions, see [scipy.stats - Statistical Analysis](#3)
- For optimization algorithms, see [scipy.optimize - Optimization](#5)
- For the Array API compatibility layer used throughout, see [Array API Compatibility Layer](#2.2)

---

## Architecture Overview

The spatial and clustering modules follow a layered architecture where `scipy.cluster` depends on `scipy.spatial.distance` for computing distances between observations.

**Diagram: Module Relationship and Core Functions**

```mermaid
graph TB
    subgraph "User API Layer"
        pdist["pdist()<br/>Pairwise distances<br/>in condensed form"]
        cdist["cdist()<br/>Cross distances<br/>between two sets"]
        linkage["linkage()<br/>Hierarchical clustering<br/>7 methods"]
        kmeans["kmeans()/kmeans2()<br/>K-means clustering<br/>multiple init strategies"]
        vq_func["vq()<br/>Vector quantization<br/>assign to codebook"]
        whiten["whiten()<br/>Normalize features<br/>to unit variance"]
    end
    
    subgraph "scipy.spatial.distance - Distance Computation"
        dist_validation["Input Validation<br/>_validate_vector()<br/>_validate_cdist_input()"]
        metric_dispatch["Metric Dispatch<br/>_METRIC_ALIAS<br/>MetricInfo dataclass"]
        python_impl["Python Implementations<br/>euclidean(), cosine()<br/>hamming(), jaccard()"]
    end
    
    subgraph "Performance Layer - C/C++ Extensions"
        distance_wrap["distance_wrap.c<br/>C implementations<br/>GIL release"]
        distance_pybind["distance_pybind.cpp<br/>C++ template metaprogramming<br/>ILP optimization"]
        distance_impl["distance_impl.h<br/>Optimized kernels<br/>SIMD vectorization"]
    end
    
    subgraph "scipy.cluster - Clustering Algorithms"
        hierarchy_cy["_hierarchy.pyx<br/>Cython implementation<br/>MST & NN-chain algorithms"]
        vq_cy["_vq (C extension)<br/>Fast vq and kmeans<br/>update_cluster_means()"]
    end
    
    pdist --> dist_validation
    cdist --> dist_validation
    dist_validation --> metric_dispatch
    metric_dispatch --> python_impl
    metric_dispatch --> distance_wrap
    metric_dispatch --> distance_pybind
    distance_wrap --> distance_impl
    distance_pybind --> distance_impl
    
    linkage --> pdist
    kmeans --> vq_func
    vq_func --> cdist
    vq_func --> vq_cy
    linkage --> hierarchy_cy
```

Sources: [scipy/spatial/distance.py:1-120](), [scipy/cluster/hierarchy.py:1-155](), [scipy/cluster/vq.py:1-82]()

---

## Distance Computation Infrastructure

### Core Functions: pdist and cdist

The distance computation infrastructure provides two primary functions implemented in [scipy/spatial/distance.py]():

| Function | Purpose | Input Format | Output Format |
|----------|---------|--------------|---------------|
| `pdist(X, metric='euclidean', **kwargs)` | Compute pairwise distances between observations in a single dataset | `(n, d)` observation matrix | `(n*(n-1)/2,)` condensed distance matrix |
| `cdist(XA, XB, metric='euclidean', **kwargs)` | Compute distances between two collections of observations | Two `(m, d)` and `(n, d)` matrices | `(m, n)` distance matrix |

The condensed format used by `pdist` stores only the upper triangular portion of the distance matrix (excluding the diagonal) as a 1D array. Helper functions `squareform()`, `is_valid_y()`, and `is_valid_dm()` convert between condensed and square formats.

**Diagram: Distance Computation Pipeline**

```mermaid
graph LR
    input["Input Arrays<br/>X or (XA, XB)"]
    validate["Validation<br/>_validate_pdist_input()<br/>_validate_cdist_input()"]
    lookup["Metric Lookup<br/>_METRIC_ALIAS dict<br/>MetricInfo dataclass"]
    type_select["Type Selection<br/>Choose best dtype<br/>from MetricInfo.types"]
    kwargs_validate["Kwargs Validation<br/>MetricInfo.validator<br/>(e.g., _validate_minkowski_kwargs)"]
    
    subgraph "Execution Path"
        python_path["Python Path<br/>Pure Python metric function"]
        c_path["C/C++ Path<br/>distance_wrap or<br/>distance_pybind"]
        custom_path["Custom Callable<br/>User-provided function"]
    end
    
    output["Output Distance Matrix"]
    
    input --> validate
    validate --> lookup
    lookup --> type_select
    type_select --> kwargs_validate
    kwargs_validate --> python_path
    kwargs_validate --> c_path
    kwargs_validate --> custom_path
    python_path --> output
    c_path --> output
    custom_path --> output
```

Sources: [scipy/spatial/distance.py:186-268](), [scipy/spatial/distance.py:1462-1598]()

### Available Distance Metrics

**Diagram: Distance Metric Categories**

```mermaid
graph TB
    subgraph "Continuous Metrics"
        euclidean["euclidean<br/>L2 norm"]
        sqeuclidean["sqeuclidean<br/>Squared L2"]
        cityblock["cityblock<br/>L1 / Manhattan"]
        chebyshev["chebyshev<br/>L∞ / max"]
        minkowski["minkowski<br/>Lp norm, p parameter"]
        mahalanobis["mahalanobis<br/>Covariance-weighted"]
        seuclidean["seuclidean<br/>Variance-standardized"]
    end
    
    subgraph "Similarity-based Metrics"
        cosine["cosine<br/>1 - dot product of normalized"]
        correlation["correlation<br/>1 - Pearson correlation"]
    end
    
    subgraph "Statistical Metrics"
        braycurtis["braycurtis<br/>Sum of abs diff / sum of abs"]
        canberra["canberra<br/>Sum of weighted abs diff"]
        jensenshannon["jensenshannon<br/>Jensen-Shannon divergence"]
    end
    
    subgraph "Boolean Metrics"
        hamming["hamming<br/>Proportion of disagreements"]
        jaccard["jaccard<br/>Jaccard dissimilarity"]
        dice["dice<br/>Dice dissimilarity"]
        yule["yule<br/>Yule dissimilarity"]
        rogerstanimoto["rogerstanimoto"]
        russellrao["russellrao"]
        sokalsneath["sokalsneath"]
    end
```

Sources: [scipy/spatial/distance.py:73-101](), [scipy/spatial/distance.py:433-1203]()

### MetricInfo System

The metric dispatch system uses a `MetricInfo` dataclass defined in [scipy/spatial/distance.py:1273-1296]() to store metadata about each metric:

```python
@dataclasses.dataclass
class MetricInfo:
    canonical_name: str  # Standard name for the metric
    aka: tuple  # Alternative names/aliases
    validator: Callable | None  # Validates and preprocesses kwargs
    types: list  # Supported dtypes (e.g., [np.float64, np.float32])
    # ... additional fields for wrapped C functions
```

Each metric is registered in the `_METRIC_ALIAS` dictionary [scipy/spatial/distance.py:1300-1460](), mapping metric names to their `MetricInfo` objects. This enables:

1. **Flexible naming**: Users can use canonical names or aliases (e.g., "euclidean" or "euclid")
2. **Type dispatch**: Automatically select the best dtype and corresponding C implementation
3. **Parameter validation**: Call metric-specific validators (e.g., `_validate_minkowski_kwargs` for Minkowski with parameter `p`)

Sources: [scipy/spatial/distance.py:1273-1460]()

---

## Performance Optimization Strategy

The distance computation module employs a sophisticated multi-layered optimization strategy to achieve high performance while maintaining flexibility.

**Diagram: Performance Optimization Layers**

```mermaid
graph TB
    layer1["Layer 1: Python API<br/>distance.py<br/>- Input validation<br/>- Type checking<br/>- Parameter preprocessing"]
    
    layer2["Layer 2: Python Implementations<br/>Pure Python metric functions<br/>- Fallback for all types<br/>- Custom callables<br/>- ~20x slower than C"]
    
    layer3["Layer 3: C Extensions<br/>distance_wrap.c<br/>- GIL release with NPY_BEGIN_ALLOW_THREADS<br/>- Direct array data access<br/>- Auto-vectorization hints (GCC pragmas)"]
    
    layer4["Layer 4: C++ Template Metaprogramming<br/>distance_pybind.cpp<br/>- Instruction-level parallelism (ILP)<br/>- Manual loop unrolling<br/>- ForceUnroll template"]
    
    layer5["Layer 5: SIMD Kernels<br/>distance_impl.h & distance_metrics.h<br/>- Compiler auto-vectorization<br/>- Optimized memory access patterns<br/>- Multiple accumulators for ILP"]
    
    layer1 --> layer2
    layer1 --> layer3
    layer3 --> layer5
    layer1 -.->|"pybind11 wrapper"| layer4
    layer4 --> layer5
```

Sources: [scipy/spatial/distance.py:1-120](), [scipy/spatial/src/distance_wrap.c:35-44](), [scipy/spatial/src/distance_pybind.cpp:1-25](), [scipy/spatial/src/distance_metrics.h:1-48]()

### Instruction-Level Parallelism (ILP) Optimization

The C++ implementation in [scipy/spatial/src/distance_pybind.cpp]() uses template metaprogramming to achieve instruction-level parallelism:

**Key optimization technique** from [scipy/spatial/src/distance_metrics.h:31-47]():

```cpp
template <int unroll>
struct ForceUnroll {
    template <typename Func>
    ALWAYS_INLINE void operator()(const Func& f) const {
        ForceUnroll<unroll - 1>{}(f);  // Recursively unroll
        f(unroll - 1);
    }
};
```

This `ForceUnroll` template forces the compiler to completely unroll loops with a fixed iteration count (typically 4), enabling:

1. **Multiple independent accumulator chains**: Process 4 distance computations simultaneously to avoid data dependencies
2. **Better instruction scheduling**: CPU can execute multiple arithmetic operations in parallel
3. **Reduced loop overhead**: No branch instructions for small fixed loops

The `transform_reduce_2d_` function [scipy/spatial/src/distance_metrics.h:49-120]() applies this pattern:

```cpp
template <int ilp_factor=4, ...>
void transform_reduce_2d_(...) {
    for (; i + (ilp_factor - 1) < x.shape[0]; i += ilp_factor) {
        AccumulateType dist[ilp_factor] = {};  // 4 independent accumulators
        for (intptr_t j = 0; j < x.shape[1]; ++j) {
            ForceUnroll<ilp_factor>{}([&](int k) {
                auto val = map(x_rows[k][j], y_rows[k][j]);
                dist[k] = reduce(dist[k], val);  // 4 parallel reductions
            });
        }
    }
}
```

Sources: [scipy/spatial/src/distance_metrics.h:31-120](), [scipy/spatial/src/distance_pybind.cpp:71-141]()

### GCC Auto-Vectorization Pragmas

The C implementation enables compiler optimizations in [scipy/spatial/src/distance_wrap.c:35-44]():

```c
#pragma GCC optimize("tree-vectorize")
#pragma GCC optimize("unsafe-math-optimizations")
#pragma GCC optimize("unroll-loops")
```

These pragmas enable:
- **tree-vectorize**: Automatic SIMD vectorization of loops
- **unsafe-math-optimizations**: Relaxed floating-point associativity for vectorization
- **unroll-loops**: Automatic loop unrolling for ~5% performance gain

Sources: [scipy/spatial/src/distance_wrap.c:35-44]()

---

## Hierarchical Clustering

Hierarchical clustering in `scipy.cluster.hierarchy` builds a tree (dendrogram) representing the nested grouping of observations based on their distances.

### Linkage Matrix Format

The `linkage()` function returns an `(n-1, 4)` matrix `Z` where row `i` describes the merging of clusters at step `i`:

| Column | Name | Description |
|--------|------|-------------|
| `Z[i, 0]` | Left child | Index of first cluster merged (< n: observation, ≥ n: cluster n + offset) |
| `Z[i, 1]` | Right child | Index of second cluster merged |
| `Z[i, 2]` | Distance | Distance between the two clusters being merged |
| `Z[i, 3]` | Count | Number of original observations in the newly formed cluster |

Sources: [scipy/cluster/hierarchy.py:814-834]()

### Linkage Methods

**Diagram: Hierarchical Clustering Methods**

```mermaid
graph TB
    subgraph "Distance-based Methods"
        single["single (min/nearest point)<br/>d(u,v) = min(dist(u[i], v[j]))<br/>Uses MST algorithm"]
        complete["complete (max/farthest point)<br/>d(u,v) = max(dist(u[i], v[j]))<br/>Uses NN-chain algorithm"]
        average["average (UPGMA)<br/>d(u,v) = mean of all pairwise distances"]
        weighted["weighted (WPGMA)<br/>Weighted average by cluster size"]
    end
    
    subgraph "Centroid-based Methods (Require Euclidean)"
        centroid["centroid (UPGMC)<br/>Distance between centroids<br/>Can produce inversions"]
        median["median (WPGMC)<br/>Weighted centroid distance"]
        ward["ward<br/>Minimize within-cluster variance<br/>Popular for balanced clusters"]
    end
    
    subgraph "Implementation Algorithms"
        mst["Minimum Spanning Tree<br/>Prim's algorithm<br/>O(n² log n)"]
        nnchain["Nearest-Neighbor Chain<br/>Efficient for reducible methods<br/>O(n²)"]
    end
    
    single --> mst
    complete --> nnchain
    average --> nnchain
    weighted --> nnchain
    ward --> nnchain
```

Sources: [scipy/cluster/hierarchy.py:143-145](), [scipy/cluster/hierarchy.py:814-1105]()

### Core Algorithms

The hierarchical clustering implementation in [scipy/cluster/_hierarchy.pyx]() uses two main algorithmic approaches:

**1. Minimum Spanning Tree (MST) Algorithm** [scipy/cluster/_hierarchy.pyx:327-449]()

Used for the `single` (nearest-point) method:
- Builds an MST using Prim's algorithm
- Each edge in the MST corresponds to a cluster merge
- Time complexity: O(n² log n) using a binary heap
- The `Heap` class [scipy/cluster/_structures.pxi:10-140]() implements the priority queue

**2. Nearest-Neighbor Chain Algorithm** [scipy/cluster/_hierarchy.pyx:452-598]()

Used for reducible methods (`complete`, `average`, `weighted`, `centroid`, `median`, `ward`):
- Maintains a chain of mutually nearest neighbors
- More efficient than naive approach: O(n²) instead of O(n³)
- Key property: If cluster `a`'s nearest neighbor is `b`, and `b`'s nearest neighbor is `a`, they can be merged

**Diagram: Nearest-Neighbor Chain Algorithm**

```mermaid
graph LR
    start["Initialize<br/>All clusters active"]
    build_chain["Build NN Chain<br/>Follow nearest neighbors"]
    merge["Merge Last Two<br/>in Chain"]
    update["Update Distances<br/>Using linkage method"]
    check{"More than<br/>1 cluster?"}
    done["Complete<br/>Return Z"]
    
    start --> build_chain
    build_chain --> merge
    merge --> update
    update --> check
    check -->|Yes| build_chain
    check -->|No| done
```

Sources: [scipy/cluster/_hierarchy.pyx:327-598](), [scipy/cluster/_structures.pxi:10-140]()

### Distance Update Functions

Each linkage method has a corresponding distance update function that determines how to compute the distance between a newly formed cluster `u` and an existing cluster `v`. These are defined in [scipy/cluster/_hierarchy.pyx:15-17]() via inclusion of `_hierarchy_distance_update.pxi`:

| Method | Update Formula | Notes |
|--------|---------------|-------|
| single | `d(u,v) = min(d(s,v), d(t,v))` | Minimum of distances |
| complete | `d(u,v) = max(d(s,v), d(t,v))` | Maximum of distances |
| average | `d(u,v) = (|s|·d(s,v) + |t|·d(t,v))/(|s|+|t|)` | Weighted by cluster sizes |
| ward | Lance-Williams formula with β=-√((|s|+|v|)/(|u|+|v|)) | Variance minimization |

Sources: [scipy/cluster/_hierarchy.pyx:13-17]()

### Optimal Leaf Ordering

The `optimal_leaf_ordering=True` parameter in `linkage()` improves dendrogram visualization by reordering leaves to minimize the sum of distances between adjacent leaves. Implementation in [scipy/cluster/_optimal_leaf_ordering.pyx:224-308]() uses dynamic programming with Θ(n³) time complexity.

Sources: [scipy/cluster/hierarchy.py:814-1105](), [scipy/cluster/_optimal_leaf_ordering.pyx:224-308]()

---

## K-means and Vector Quantization

The `scipy.cluster.vq` module provides k-means clustering and vector quantization functionality.

**Diagram: K-means and VQ Architecture**

```mermaid
graph TB
    subgraph "User API"
        whiten_api["whiten(obs)<br/>Normalize features to unit variance"]
        kmeans_api["kmeans(obs, k_or_guess, iter=20)<br/>Run k-means multiple times"]
        kmeans2_api["kmeans2(obs, k, minit='random')<br/>Single k-means run<br/>Multiple initialization methods"]
        vq_api["vq(obs, code_book)<br/>Assign observations to centroids"]
    end
    
    subgraph "Core Algorithms"
        _kmeans["_kmeans(obs, guess, thresh)<br/>Core k-means iteration<br/>1. Assign to nearest centroid<br/>2. Recompute centroids<br/>3. Check convergence"]
        py_vq["py_vq(obs, code_book)<br/>Pure Python VQ<br/>Uses cdist from spatial.distance"]
        c_vq["_vq.vq (C extension)<br/>Fast C implementation<br/>~20x faster than Python"]
        update_means["_vq.update_cluster_means<br/>C function to recompute centroids"]
    end
    
    subgraph "Initialization Methods (kmeans2)"
        random_init["random<br/>Random observations as centroids"]
        points_init["points<br/>User-specified initial centroids"]
        kmeans_plusplus["++<br/>k-means++ initialization<br/>Probabilistic selection"]
    end
    
    whiten_api --> kmeans_api
    kmeans_api --> _kmeans
    kmeans2_api --> random_init
    kmeans2_api --> points_init
    kmeans2_api --> kmeans_plusplus
    random_init --> _kmeans
    points_init --> _kmeans
    kmeans_plusplus --> _kmeans
    _kmeans --> vq_api
    _kmeans --> update_means
    vq_api --> py_vq
    vq_api --> c_vq
```

Sources: [scipy/cluster/vq.py:1-82](), [scipy/cluster/vq.py:279-330](), [scipy/cluster/vq.py:332-470]()

### Whitening Preprocessing

The `whiten()` function [scipy/cluster/vq.py:88-148]() normalizes features by dividing each feature dimension by its standard deviation across all observations:

```python
def whiten(obs):
    std_dev = xp.std(obs, axis=0)
    zero_std_mask = std_dev == 0
    std_dev = xpx.at(std_dev, zero_std_mask).set(1.0)  # Avoid division by zero
    return obs / std_dev
```

This ensures all features have unit variance, preventing features with larger scales from dominating the distance calculations.

Sources: [scipy/cluster/vq.py:88-148]()

### K-means Algorithm

The core k-means iteration in `_kmeans()` [scipy/cluster/vq.py:279-330]():

1. **Assignment step**: Use `vq()` to assign each observation to its nearest centroid
2. **Update step**: Call `_vq.update_cluster_means()` C function to recompute centroids as the mean of assigned observations
3. **Convergence check**: Compute the change in average distortion; terminate if `|Δavg_dist| ≤ thresh`

The `kmeans()` function [scipy/cluster/vq.py:332-470]() runs this iteration multiple times (default `iter=20`) and returns the codebook with the lowest distortion.

### Initialization Strategies (kmeans2)

The `kmeans2()` function [scipy/cluster/vq.py:472-713]() provides multiple initialization methods via the `minit` parameter:

| Method | Description | Use Case |
|--------|-------------|----------|
| `'random'` | Randomly select k observations as initial centroids | Simple, may need multiple runs |
| `'points'` | User provides initial centroids as `(k, d)` array | When domain knowledge available |
| `'++' ` | k-means++ probabilistic initialization | Better initial centroids, slower |
| `'++'` alias for `'+++'` in older versions | k-means++ (three pluses) | Legacy compatibility |

The k-means++ initialization [scipy/cluster/vq.py:745-834]() selects centroids sequentially, choosing each new centroid with probability proportional to its distance from the nearest existing centroid. This generally leads to faster convergence and better final clustering.

Sources: [scipy/cluster/vq.py:472-834]()

---

## Array API Compatibility

Both `scipy.spatial.distance` and `scipy.cluster` leverage the Array API compatibility layer (see [Array API Compatibility Layer](#2.2)) to support multiple array backends.

**Distance module compatibility** [scipy/spatial/distance.py:112-114]():
- Uses `_asarray` for input validation
- Uses `array_namespace()` to detect backend
- Supports NumPy, CuPy, JAX, and other Array API compatible libraries

**Clustering module compatibility**:
- `scipy.cluster.hierarchy.linkage` decorated with `@lazy_cython` [scipy/cluster/hierarchy.py:171-174]() to handle lazy arrays (e.g., Dask)
- K-means functions use `@xp_capabilities()` decorator [scipy/cluster/vq.py:88]() to mark array API support

The compatibility layer enables automatic testing across backends via `make_xp_test_case` as seen in [scipy/cluster/tests/test_hierarchy.py:79-102]() and [scipy/cluster/tests/test_vq.py:82-218]().

Sources: [scipy/spatial/distance.py:112-114](), [scipy/cluster/hierarchy.py:137-174](), [scipy/cluster/vq.py:70-74]()

---

## Testing Infrastructure

### Reference Data Validation

The testing strategy employs multiple approaches to validate correctness:

**1. Pre-computed Reference Data**

Test data files in [scipy/spatial/tests/data/]() contain expected outputs from MATLAB and other reference implementations:
- `pdist-*.txt`: Expected pdist outputs for various metrics
- `linkage-*.txt`: Expected linkage matrices for different methods

These are loaded in [scipy/spatial/tests/test_distance.py:123-137]():

```python
def load_testing_files():
    for fn in _filenames:
        name = fn.replace(".txt", "").replace("-ml", "")
        fqfn = os.path.join(os.path.dirname(__file__), 'data', fn)
        eo[name] = np.loadtxt(open(fqfn))  # Store in global dict
```

**2. Parametric Testing**

Tests iterate over all metrics and methods using pytest parametrization [scipy/spatial/tests/test_distance.py:68-73]():

```python
@pytest.fixture(params=_METRICS_NAMES, scope="session")
def metric(request):
    return request.param
```

**3. Weight Validation**

The `_weight_checked` decorator [scipy/spatial/tests/test_distance.py:278-377]() verifies that distance functions handle weights correctly by:
- Testing with uniform weights (should match unweighted)
- Testing with scaled weights (should match original result)
- Adding zero-weighted dummy observations (should not affect result)
- Splitting observations with fractional weights (weighted duplication)

Sources: [scipy/spatial/tests/test_distance.py:68-401](), [scipy/cluster/tests/test_hierarchy.py:1-75]()

### Hierarchical Clustering Tests

The hierarchy tests in [scipy/cluster/tests/test_hierarchy.py]() validate:

**Linkage correctness**: Compare against pre-computed reference linkage matrices [scipy/cluster/tests/test_hierarchy.py:94-128]()

**Isomorphism checking**: Use `is_isomorphic()` to verify cluster assignments are equivalent up to label permutation [scipy/cluster/tests/test_hierarchy.py:349-432]()

**Special cases**: 
- Empty and single-element clusters
- Tied distances
- Non-Euclidean distance matrices
- Optimal leaf ordering

Sources: [scipy/cluster/tests/test_hierarchy.py:79-464](), [scipy/cluster/tests/hierarchy_test_data.py:1-166]()

---

