<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/faiss · page 5 Index Types · fetched 2026-11-19 -->

# Index Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [faiss/Index.cpp](faiss/Index.cpp)
- [faiss/IndexBinary.cpp](faiss/IndexBinary.cpp)
- [faiss/IndexFlat.cpp](faiss/IndexFlat.cpp)
- [faiss/IndexFlat.h](faiss/IndexFlat.h)
- [faiss/IndexFlatCodes.cpp](faiss/IndexFlatCodes.cpp)
- [faiss/IndexFlatCodes.h](faiss/IndexFlatCodes.h)
- [faiss/MatrixStats.cpp](faiss/MatrixStats.cpp)
- [faiss/impl/DistanceComputer.h](faiss/impl/DistanceComputer.h)
- [faiss/impl/FaissAssert.h](faiss/impl/FaissAssert.h)
- [faiss/impl/FaissException.h](faiss/impl/FaissException.h)
- [faiss/impl/Quantizer.h](faiss/impl/Quantizer.h)
- [tests/test_binary_hashindex.py](tests/test_binary_hashindex.py)
- [tests/test_binary_io.py](tests/test_binary_io.py)
- [tests/test_build_blocks.py](tests/test_build_blocks.py)
- [tests/test_index.py](tests/test_index.py)
- [tests/test_index_composite.py](tests/test_index_composite.py)
- [tests/test_io.py](tests/test_io.py)
- [tests/test_rabitq_fastscan.py](tests/test_rabitq_fastscan.py)
- [tests/test_standalone_codec.py](tests/test_standalone_codec.py)
- [tests/test_swig_wrapper.py](tests/test_swig_wrapper.py)

</details>



This page provides a detailed overview of the Faiss index implementations. Faiss offers a wide variety of indexes that trade off search speed, memory usage, and accuracy. All indexes inherit from the base `Index` class [faiss/Index.h:21-21](), which defines the core `add`, `search`, and `train` interface.

## Flat Indexes
Flat indexes store vectors without any compression. They perform exhaustive brute-force search, providing exact results (up to floating-point precision).

*   **`IndexFlatL2`**: Measures L2 (Euclidean) distance [faiss/IndexFlat.h:81-92](). It can optionally cache L2 norms to accelerate computation by transforming L2 distance into dot products [faiss/IndexFlat.h:98-100]().
*   **`IndexFlatIP`**: Measures inner product, typically used for Maximum Inner Product Search (MIPS) [faiss/IndexFlat.h:76-79]().
*   **`IndexFlat1D`**: A specialized optimized version for 1D "vectors" that maintains a sorted permutation for faster searching [faiss/IndexFlat.h:201-224]().

For details, see [Flat Indexes](#5.1).

Sources: [faiss/IndexFlat.h:21-101](), [faiss/IndexFlat.cpp:26-60]()

## Inverted File (IVF) Indexes
IVF indexes speed up search by partitioning the vector space into Voronoi cells using a coarse quantizer. At search time, only a subset of cells (`nprobe`) are inspected.

*   **`IndexIVFFlat`**: Stores raw vectors in the inverted lists [tests/test_index_composite.py:71-72]().
*   **`IndexIVFPQ`**: Uses Product Quantization to compress vectors within the inverted lists [tests/test_index.py:209-214]().
*   **`IndexIVFSQ`**: Uses Scalar Quantization for compression [tests/test_standalone_codec.py:61-62]().

For details, see [Inverted File (IVF) Indexes](#5.2).

Sources: [tests/test_index.py:196-218](), [tests/test_index_composite.py:61-100]()

## Graph-Based Indexes
These indexes build a graph where nodes are vectors and edges connect "close" neighbors.

*   **`IndexHNSW`**: Implements the Hierarchical Navigable Small World algorithm. It can wrap any other index (e.g., `IndexFlat`, `IndexPQ`) as its storage layer [tests/test_index.py:123-131]().
*   **`IndexNSG`** and **`IndexNNDescent`**: Alternative graph-based structures for efficient navigation.

For details, see [Graph-Based Indexes](#5.3).

Sources: [tests/test_index.py:123-135]()

## Fast Scan Indexes
Fast Scan indexes are SIMD-optimized versions of quantized indexes. They use a blocked memory layout (e.g., `PQ5x4fs`) to allow extremely fast distance computations using bit-shuffling and SIMD lookups.

*   **`IndexPQFastScan`**: Product Quantization with SIMD-accelerated distance computation.
*   **`IndexIVFPQFastScan`**: The IVF version of the Fast Scan PQ.

For details, see [Fast Scan Indexes](#5.4).

Sources: [tests/test_index_composite.py:23-30]()

## Product Quantization Indexes
`IndexPQ` decomposes the vector space into a Cartesian product of low-dimensional subspaces and quantizes each subspace independently. This allows for massive compression (e.g., 128D float vector to 8 bytes).

For details, see [Product Quantization Indexes](#5.5).

Sources: [tests/test_standalone_codec.py:67-74]()

## Additive Quantization Indexes
Additive Quantization (AQ) represents vectors as a sum of codewords from multiple codebooks. This family includes:

*   **`IndexResidual`**: Residual Quantization (RQ) [tests/test_standalone_codec.py:79-81]().
*   **`IndexLocalSearchQuantizer`**: LSQ, which uses local search to refine codewords.

For details, see [Additive Quantization Indexes](#5.6).

Sources: [tests/test_standalone_codec.py:79-81]()

## Binary Indexes
The `IndexBinary` family is designed for vectors composed of bits (e.g., 256-bit hashes), using Hamming distance.

*   **`IndexBinaryFlat`**: Brute-force Hamming search [tests/test_binary_hashindex.py:54-55]().
*   **`IndexBinaryHash`**: Uses a hash table to store binary vectors [tests/test_binary_hashindex.py:61-62]().
*   **`IndexBinaryMultiHash`**: Uses multiple hash tables for improved recall [tests/test_binary_hashindex.py:103-104]().

For details, see [Binary Indexes](#5.7).

Sources: [faiss/IndexBinary.cpp:18-30](), [tests/test_binary_hashindex.py:47-62]()

## Composite and Wrapper Indexes
These indexes follow the decorator pattern to add functionality to existing indexes.

*   **`IndexIDMap`**: Maps internal sequential IDs to arbitrary user-provided 64-bit IDs [tests/test_index_composite.py:128-130]().
*   **`IndexPreTransform`**: Applies a `VectorTransform` (like `PCAMatrix`) before adding/searching vectors [tests/test_build_blocks.py:59-65]().
*   **`IndexRefine`**: Uses a second index to re-rank results from a fast, approximate first index.

For details, see [Composite and Wrapper Indexes](#5.8).

Sources: [tests/test_index_composite.py:124-132](), [tests/test_build_blocks.py:59-65]()

## Specialized Indexes
Faiss includes several specialized implementations for specific research or production needs:

*   **`IndexPanorama`**: Implements progressive pruning for high-dimensional search [faiss/IndexFlat.h:103-127]().
*   **`IndexRaBitQ`**: Quantization based on random orthogonal projections.

For details, see [Specialized Indexes](#5.9).

Sources: [faiss/IndexFlat.h:103-127](), [tests/test_index.py:148-160]()

## System Map: Natural Language to Code Entities

The following diagrams map the high-level index concepts to their specific C++ class implementations and data structures.

### Vector Storage and Distance Mapping
This diagram shows how different `Index` types manage their underlying `codes` storage and associate with `DistanceComputer` entities.

```mermaid
graph TD
    subgraph "Natural Language: Storage & Distance"
        FLAT_STR["Flat Storage"]
        QUANT_STR["Quantized Storage"]
        L2_DIST["L2 Distance"]
        IP_DIST["Inner Product"]
    end

    subgraph "Code Entity Space"
        IndexFlat["IndexFlat (IndexFlat.h)"]
        IndexFlatCodes["IndexFlatCodes (IndexFlatCodes.h)"]
        FlatL2Dis["FlatL2Dis (IndexFlat.cpp)"]
        FlatIPDis["FlatIPDis (IndexFlat.cpp)"]
        codes["codes: std::vector<uint8_t>"]
    end

    FLAT_STR -.-> IndexFlat
    QUANT_STR -.-> IndexFlatCodes
    IndexFlat -- "inherits" --> IndexFlatCodes
    IndexFlatCodes -- "contains" --> codes
    
    L2_DIST -.-> FlatL2Dis
    IP_DIST -.-> FlatIPDis
    
    IndexFlat -- "get_FlatCodesDistanceComputer()" --> FlatL2Dis
    IndexFlat -- "get_FlatCodesDistanceComputer()" --> FlatIPDis
```
Sources: [faiss/IndexFlat.h:21-21](), [faiss/IndexFlatCodes.h:26-31](), [faiss/IndexFlat.cpp:104-104](), [faiss/IndexFlat.cpp:223-223]()

### Index Decorator Architecture
This diagram illustrates the relationship between wrapper indexes and their sub-indexes.

```mermaid
graph LR
    subgraph "Natural Language: Composite Logic"
        ID_MAP["ID Mapping"]
        TRANSFORM["Pre-processing"]
        SHARDING["Data Sharding"]
    end

    subgraph "Code Entity Space"
        IndexIDMap["IndexIDMap (IndexIDMap.h)"]
        IndexPreTransform["IndexPreTransform (IndexPreTransform.h)"]
        IndexShards["IndexShards (IndexShards.h)"]
        VectorTransform["VectorTransform (VectorTransform.h)"]
        SubIndex["index: Index*"]
    end

    ID_MAP -.-> IndexIDMap
    TRANSFORM -.-> IndexPreTransform
    SHARDING -.-> IndexShards

    IndexIDMap -- "wraps" --> SubIndex
    IndexPreTransform -- "contains" --> VectorTransform
    IndexPreTransform -- "wraps" --> SubIndex
    IndexShards -- "manages list of" --> SubIndex
```
Sources: [tests/test_index_composite.py:128-130](), [tests/test_build_blocks.py:59-65]()

---

