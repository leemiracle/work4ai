<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/faiss · page 3 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CMakeLists.txt](CMakeLists.txt)
- [INSTALL.md](INSTALL.md)
- [faiss/Index.cpp](faiss/Index.cpp)
- [faiss/Index.h](faiss/Index.h)
- [faiss/IndexBinary.cpp](faiss/IndexBinary.cpp)
- [faiss/IndexFlat.cpp](faiss/IndexFlat.cpp)
- [faiss/IndexFlat.h](faiss/IndexFlat.h)
- [faiss/IndexFlatCodes.cpp](faiss/IndexFlatCodes.cpp)
- [faiss/IndexFlatCodes.h](faiss/IndexFlatCodes.h)
- [faiss/MatrixStats.cpp](faiss/MatrixStats.cpp)
- [faiss/gpu/impl/CuvsIVFPQ.cu](faiss/gpu/impl/CuvsIVFPQ.cu)
- [faiss/impl/DistanceComputer.h](faiss/impl/DistanceComputer.h)
- [faiss/impl/FaissAssert.h](faiss/impl/FaissAssert.h)
- [faiss/impl/FaissException.h](faiss/impl/FaissException.h)
- [faiss/impl/Quantizer.h](faiss/impl/Quantizer.h)
- [faiss/python/CMakeLists.txt](faiss/python/CMakeLists.txt)
- [faiss/python/setup.py](faiss/python/setup.py)

</details>



This page provides a deep dive into the internal architecture and design patterns of Faiss. It serves as a high-level overview of the library's structural components, linking to specialized child pages for implementation details.

## Core Index Interface

The foundation of Faiss is the `Index` abstract base class, defined in `faiss/Index.h`. It establishes a standardized interface for all similarity search structures, ensuring that whether an index is a simple brute-force tracker or a complex multi-level quantized structure, it adheres to the same operational contract.

### Index Base Class and Hierarchy
The `Index` class defines the fundamental properties: dimension (`d`), total vectors (`ntotal`), and the metric used for search (`metric_type`) [[faiss/Index.h:101-124]](). Key virtual methods include `train`, `add`, and `search` [[faiss/Index.h:132-213]]().

Faiss uses a deep inheritance hierarchy to share functionality:
*   **`IndexFlatCodes`**: A base class for indexes that store vectors as fixed-size codes (either raw floats or compressed bytes) [[faiss/IndexFlatCodes.h:21-22]]().
*   **`IndexFlat`**: Inherits from `IndexFlatCodes` to implement exhaustive brute-force search by storing full vectors [[faiss/IndexFlat.h:21-25]]().
*   **`IndexIVF`**: The base for Inverted File indexes, which partition the space into Voronoi cells.

For a detailed breakdown of the class hierarchy and the `DistanceComputer` abstraction, see **[Index Base Classes and Hierarchy](#3.1)**.

### Architectural Data Flow
The following diagram illustrates how the core C++ entities interact during the lifecycle of an index.

**System Entity Relationship**
```mermaid
graph TD
    subgraph "Interface Layer"
        Index["faiss::Index (Abstract Base)"]
    end

    subgraph "Implementation Layer"
        Flat["faiss::IndexFlat"]
        IVF["faiss::IndexIVF"]
        PQ["faiss::IndexPQ"]
    end

    subgraph "Execution Primitives"
        DC["faiss::DistanceComputer"]
        InLists["faiss::InvertedLists"]
        Quant["faiss::Quantizer"]
    end

    Index --> Flat
    Index --> IVF
    Index --> PQ

    Flat --> DC
    IVF --> InLists
    IVF --> Quant
    PQ --> Quant
```
Sources: [faiss/Index.h:101-213](), [faiss/IndexFlat.h:21-74](), [faiss/impl/DistanceComputer.h:25-60]()

## Distance Computation Pipeline

Distance computation is the most performance-critical part of Faiss. The library employs a multi-tiered strategy:
1.  **BLAS Integration**: For large batches of vectors, Faiss dispatches to BLAS (typically Intel MKL) to leverage matrix multiplication kernels [[faiss/IndexFlat.cpp:40-45]]().
2.  **Kernels**: Small-batch or specialized distances use `fvec` kernels (e.g., `fvec_L2sqr`, `fvec_inner_product`) [[faiss/IndexFlat.cpp:113-122]]().
3.  **DistanceComputer**: An abstraction that allows indexes to provide a specialized object for computing distances to specific queries, supporting optimizations like `distances_batch_4` [[faiss/impl/DistanceComputer.h:36-54]]().

For details on BLAS thresholds and the batching logic, see **[Distance Computation Pipeline](#3.2)**.

## SIMD Optimizations

To achieve maximum throughput on modern CPUs, Faiss relies heavily on SIMD (Single Instruction, Multiple Data) instructions. The architecture uses a **Dynamic Dispatch** mechanism:
*   **Multiple Compilations**: Critical files are compiled multiple times with different compiler flags (AVX2, AVX512, NEON, SVE) [[faiss/python/CMakeLists.txt:65-74]]().
*   **Runtime Selection**: At runtime, the `loader.py` or C++ dispatchers detect CPU features and load the most optimized shared library [[faiss/python/setup.py:36-52]]().

For details on the `simdlib` abstraction and platform-specific kernels, see **[SIMD Optimizations](#3.3)**.

## Quantization and Storage

### Quantization Methods
Faiss provides several ways to compress vectors:
*   **Product Quantization (PQ)**: Divides vectors into sub-vectors and quantizes each independently.
*   **Scalar Quantization (SQ)**: Quantizes each component of the vector to a lower precision (e.g., 4-bit or 8-bit) [[CHANGELOG.md:16-17]]().
*   **Additive Quantization**: Includes Residual Quantization (RQ) and Local Search Quantization (LSQ).

For details on training and encoding, see **[Quantization Methods](#3.4)**.

### Inverted Lists and Persistence
For IVF indexes, the `InvertedLists` class abstracts how partitioned data is stored [[faiss/Index.h:52-56]](). This allows for different backends, such as `ArrayInvertedLists` (RAM) or `OnDiskInvertedLists` (Memory-mapped disk) [[CHANGELOG.md:103-104]]().

Serialization is handled via `IOWriter` and `IOReader` objects, using a **fourcc** tagging system to identify index types during deserialization [[faiss/Index.h:18-32]]().

For details on storage backends, see **[Inverted Lists System](#3.5)** and **[Storage and Serialization](#3.6)**.

## Summary of Core Components

| Component | Code Entity | Responsibility |
| :--- | :--- | :--- |
| **Indexing** | `faiss::Index` | High-level API for `add` and `search`. |
| **Metrics** | `faiss::MetricType` | Defines L2, Inner Product, etc. [[faiss/Index.h:13-14]]() |
| **Distance** | `faiss::DistanceComputer` | Low-level per-vector distance logic. |
| **Quantization** | `faiss::Quantizer` | Vector compression and codebook management. |
| **Storage** | `faiss::InvertedLists` | Management of posting lists for IVF. |

Sources: [faiss/Index.h:101-124](), [faiss/IndexFlat.cpp:29-60](), [faiss/impl/DistanceComputer.h:25-60](), [INSTALL.md:63-79]()

---

