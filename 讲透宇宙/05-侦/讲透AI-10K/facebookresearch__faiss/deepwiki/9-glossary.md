<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/faiss · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CMakeLists.txt](CMakeLists.txt)
- [INSTALL.md](INSTALL.md)
- [benchs/bench_hnsw_flat_panorama.py](benchs/bench_hnsw_flat_panorama.py)
- [faiss/CMakeLists.txt](faiss/CMakeLists.txt)
- [faiss/Index.h](faiss/Index.h)
- [faiss/IndexBinaryHNSW.cpp](faiss/IndexBinaryHNSW.cpp)
- [faiss/IndexFastScan.cpp](faiss/IndexFastScan.cpp)
- [faiss/IndexFastScan.h](faiss/IndexFastScan.h)
- [faiss/IndexHNSW.cpp](faiss/IndexHNSW.cpp)
- [faiss/IndexHNSW.h](faiss/IndexHNSW.h)
- [faiss/IndexIVF.cpp](faiss/IndexIVF.cpp)
- [faiss/IndexIVF.h](faiss/IndexIVF.h)
- [faiss/IndexIVFAdditiveQuantizer.cpp](faiss/IndexIVFAdditiveQuantizer.cpp)
- [faiss/IndexIVFAdditiveQuantizer.h](faiss/IndexIVFAdditiveQuantizer.h)
- [faiss/IndexIVFAdditiveQuantizerFastScan.cpp](faiss/IndexIVFAdditiveQuantizerFastScan.cpp)
- [faiss/IndexIVFFastScan.cpp](faiss/IndexIVFFastScan.cpp)
- [faiss/IndexIVFFastScan.h](faiss/IndexIVFFastScan.h)
- [faiss/IndexIVFFlat.cpp](faiss/IndexIVFFlat.cpp)
- [faiss/IndexIVFFlat.h](faiss/IndexIVFFlat.h)
- [faiss/IndexIVFFlatPanorama.cpp](faiss/IndexIVFFlatPanorama.cpp)
- [faiss/IndexIVFIndependentQuantizer.cpp](faiss/IndexIVFIndependentQuantizer.cpp)
- [faiss/IndexIVFPQ.cpp](faiss/IndexIVFPQ.cpp)
- [faiss/IndexIVFPQ.h](faiss/IndexIVFPQ.h)
- [faiss/IndexIVFPQFastScan.cpp](faiss/IndexIVFPQFastScan.cpp)
- [faiss/IndexIVFPQR.cpp](faiss/IndexIVFPQR.cpp)
- [faiss/IndexIVFRaBitQFastScan.cpp](faiss/IndexIVFRaBitQFastScan.cpp)
- [faiss/IndexIVFRaBitQFastScan.h](faiss/IndexIVFRaBitQFastScan.h)
- [faiss/IndexIVFSpectralHash.cpp](faiss/IndexIVFSpectralHash.cpp)
- [faiss/IndexPQ.cpp](faiss/IndexPQ.cpp)
- [faiss/IndexRaBitQFastScan.cpp](faiss/IndexRaBitQFastScan.cpp)
- [faiss/IndexRaBitQFastScan.h](faiss/IndexRaBitQFastScan.h)
- [faiss/IndexScalarQuantizer.cpp](faiss/IndexScalarQuantizer.cpp)
- [faiss/IndexScalarQuantizer.h](faiss/IndexScalarQuantizer.h)
- [faiss/gpu/impl/CuvsIVFPQ.cu](faiss/gpu/impl/CuvsIVFPQ.cu)
- [faiss/impl/HNSW.cpp](faiss/impl/HNSW.cpp)
- [faiss/impl/HNSW.h](faiss/impl/HNSW.h)
- [faiss/impl/ProductQuantizer.cpp](faiss/impl/ProductQuantizer.cpp)
- [faiss/impl/fast_scan/rabitq_result_handler.h](faiss/impl/fast_scan/rabitq_result_handler.h)
- [faiss/impl/index_read.cpp](faiss/impl/index_read.cpp)
- [faiss/impl/index_write.cpp](faiss/impl/index_write.cpp)
- [faiss/impl/io_macros.h](faiss/impl/io_macros.h)
- [faiss/impl/platform_macros.h](faiss/impl/platform_macros.h)
- [faiss/index_factory.cpp](faiss/index_factory.cpp)
- [faiss/index_io.h](faiss/index_io.h)
- [faiss/python/CMakeLists.txt](faiss/python/CMakeLists.txt)
- [faiss/python/setup.py](faiss/python/setup.py)
- [faiss/python/swigfaiss.swig](faiss/python/swigfaiss.swig)
- [faiss/utils/distances.cpp](faiss/utils/distances.cpp)
- [faiss/utils/distances.h](faiss/utils/distances.h)
- [faiss/utils/distances_simd.cpp](faiss/utils/distances_simd.cpp)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/test_hnsw_panorama.py](tests/test_hnsw_panorama.py)
- [tests/test_read_index_deserialize.cpp](tests/test_read_index_deserialize.cpp)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the Faiss library.

## Core Concepts

### Index
The fundamental object in Faiss. An `Index` encapsulates a set of vectors and provides methods to search for the nearest neighbors of a query vector. Most indexes implement `add` to store vectors and `search` to retrieve them [faiss/Index.h:16-111]().

### MetricType
An enumeration defining the distance function used for similarity search.
*   `METRIC_L2`: Euclidean distance (squared).
*   `METRIC_INNER_PRODUCT`: Maximum Inner Product Search (MIPS).
*   `METRIC_L1`, `METRIC_Linf`, `METRIC_Canberra`, etc.
Defined in [faiss/MetricType.h:12-42]().

### Training
The process of optimizing index parameters (like centroids or codebooks) based on a distribution of data. Many indexes (like `IndexIVF` or `IndexPQ`) require a `train` phase before vectors can be added [faiss/Index.cpp:45-51]().

## Quantization Terms

### PQ (Product Quantization)
A compression method that splits a vector into $M$ sub-vectors and quantizes each into a codebook of size $2^{nbits}$ (usually 256).
*   **Implementation**: `ProductQuantizer` [faiss/impl/ProductQuantizer.h:26-34]().
*   **Usage**: `IndexPQ` [faiss/IndexPQ.h:21-30]() and `IndexIVFPQ` [faiss/IndexIVFPQ.h:26-40]().

### SQ (Scalar Quantizer)
Quantizes each component of a vector independently into a linear range.
*   **Implementation**: `ScalarQuantizer` [faiss/impl/ScalarQuantizer.h:23-118]().
*   **Usage**: `IndexScalarQuantizer` [faiss/IndexScalarQuantizer.h:22-38]().

### AQ (Additive Quantization)
A family of quantization methods where a vector is approximated as a sum of codewords from multiple codebooks. Includes **Residual Quantization (RQ)** and **Local Search Quantization (LSQ)** [faiss/impl/AdditiveQuantizer.h:27-55]().

## Indexing Structures

### IVF (Inverted File)
A data structure that partitions the vector space into $nlist$ Voronoi cells. At search time, only a fraction of cells ($nprobe$) are visited.
*   **Base Class**: `IndexIVF` [faiss/IndexIVF.h:61-105]().
*   **Coarse Quantizer**: The index used to determine which cell a vector belongs to [faiss/IndexIVF.h:68-68]().

### Inverted Lists
The storage backend for IVF indexes. It maps a cluster ID to a list of vector codes and IDs.
*   **Abstraction**: `InvertedLists` [faiss/invlists/InvertedLists.h:35-50]().
*   **Implementations**: `ArrayInvertedLists` (in-memory), `OnDiskInvertedLists` (mapped from disk) [faiss/invlists/OnDiskInvertedLists.h:25-35]().

### HNSW (Hierarchical Navigable Small World)
A graph-based index that builds a hierarchy of proximity graphs.
*   **Implementation**: `HNSW` class manages the graph structure [faiss/impl/HNSW.h:46-105]().
*   **Storage**: `IndexHNSW` wraps a "storage" index (usually `IndexFlat`) to hold the actual vector data [faiss/IndexHNSW.h:34-60]().

### FastScan
A high-performance implementation of PQ or AQ that uses a blocked memory layout and SIMD instructions to compute distances extremely quickly.
*   **Key Classes**: `IndexPQFastScan` [faiss/IndexPQFastScan.h:21-35](), `IndexIVFPQFastScan` [faiss/IndexIVFPQFastScan.h:23-45]().

## System and Infrastructure

### SIMD Dispatch
Faiss uses different SIMD instruction sets (AVX2, AVX512, NEON, SVE) depending on the CPU. The build system generates multiple versions of core kernels.
*   **Mechanism**: `simdlib` provides an abstraction layer [faiss/impl/simdlib/simdlib.h]().
*   **Dynamic Selection**: `simd_levels.cpp` detects CPU capabilities at runtime [faiss/utils/simd_levels.cpp:15-40]().

### FourCC
A 4-character identifier used in the serialization format to identify index types during I/O.
*   **Examples**: `IxfL` for `IndexFlatL2`, `Ivfl` for `IndexIVFFlat`.
*   **Implementation**: Used in `index_read.cpp` and `index_write.cpp` [faiss/impl/index_read.cpp:1030-1050]().

## Code Entity Mapping

### Search Execution Flow
The following diagram maps the conceptual search process to the primary C++ classes and functions involved in a standard IVF search.

**Search Data Flow: IVF Search**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Query["Query Vector"]
        TopK["Retrieve Top K"]
    end

    subgraph "Code Entity Space (faiss/)"
        SearchFunc["IndexIVF::search()"]
        Quantizer["IndexIVF::quantizer->search()"]
        Scanner["InvertedListScanner::scan_codes()"]
        Result["Heap::add_result()"]
    end

    Query --> SearchFunc
    SearchFunc -->|"Find Cells"| Quantizer
    Quantizer -->|"nprobe cells"| SearchFunc
    SearchFunc -->|"For each cell"| Scanner
    Scanner -->|"Distances"| Result
    Result --> TopK
```
*Sources: [faiss/IndexIVF.cpp:450-550](), [faiss/impl/ResultHandler.h:20-40]()*

### Quantization Architecture
Mapping between the user-facing Index and the internal compression logic.

**Quantizer Hierarchy**
```mermaid
graph LR
    subgraph "User Index"
        IPQ["IndexPQ"]
        IIVFPQ["IndexIVFPQ"]
    end

    subgraph "Compression Logic (impl/)"
        PQ["ProductQuantizer"]
        Codecs["ScalarQuantizer::Codec"]
    end

    subgraph "SIMD Kernels (utils/)"
        AVX2["distances_avx2.cpp"]
        NEON["distances_aarch64.cpp"]
    end

    IPQ --> PQ
    IIVFPQ --> PQ
    PQ --> AVX2
    PQ --> NEON
```
*Sources: [faiss/impl/ProductQuantizer.cpp:20-60](), [faiss/CMakeLists.txt:11-40]()*

## Technical Terminology Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **DirectMap** | A mapping from internal Faiss IDs to external user IDs, allowing $O(1)$ retrieval of vectors by ID. | [faiss/invlists/DirectMap.h:24-45]() |
| **nprobe** | The number of IVF clusters (cells) to check during a search. | [faiss/IndexIVF.h:100-100]() |
| **efSearch** | The number of neighbors to explore during HNSW search. | [faiss/impl/HNSW.h:112-112]() |
| **CodePacker** | Utility to rearrange quantized codes into memory layouts optimized for SIMD FastScan. | [faiss/impl/CodePacker.h:18-35]() |
| **DistanceComputer** | Abstract class used by graph indexes to compute distances without exposing storage details. | [faiss/impl/DistanceComputer.h:19-45]() |
| **IndexFactory** | A string-based DSL parser to create complex index structures (e.g., `"IVF1024,PQ16"`). | [faiss/index_factory.cpp:70-200]() |
| **Mmap-ing** | Using `mmap` to map large index files directly into the process address space. | [faiss/impl/mapped_io.cpp:15-40]() |

*Sources: [faiss/IndexIVF.h](), [faiss/impl/HNSW.h](), [faiss/index_factory.cpp](), [faiss/impl/DistanceComputer.h]()*