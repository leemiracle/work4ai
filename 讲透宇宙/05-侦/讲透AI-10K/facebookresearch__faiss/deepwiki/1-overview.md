<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/faiss · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [CHANGELOG.md](CHANGELOG.md)
- [CMakeLists.txt](CMakeLists.txt)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [INSTALL.md](INSTALL.md)
- [README.md](README.md)
- [faiss/Index.h](faiss/Index.h)
- [faiss/gpu/impl/CuvsIVFPQ.cu](faiss/gpu/impl/CuvsIVFPQ.cu)
- [faiss/python/CMakeLists.txt](faiss/python/CMakeLists.txt)
- [faiss/python/setup.py](faiss/python/setup.py)

</details>



## Purpose and Scope

This document provides a high-level introduction to Faiss, a library for efficient similarity search and clustering of dense vectors. It covers the fundamental concepts, architecture, and capabilities of the system. For installation instructions, see [Installation Guide](#2.1). For detailed documentation of specific index types, see [Index Types](#5). For Python usage patterns, see [Python Interface](#4).

**Sources:** [README.md:1-93]()

## What is Faiss?

Faiss (Facebook AI Similarity Search) is a C++ library for efficient similarity search and clustering of dense vectors. It addresses the problem of finding vectors in a dataset that are most similar to a given query vector, supporting datasets from thousands to billions of vectors that may exceed available RAM.

**Key capabilities:**
- **Similarity search**: Find k-nearest neighbors for query vectors [faiss/Index.h:207-213]().
- **Range search**: Find all vectors within a distance threshold [faiss/Index.h:225-231]().
- **Clustering**: Group vectors using k-means and related algorithms [README.md:32]().
- **Vector compression**: Reduce memory footprint through quantization [README.md:13]().
- **GPU acceleration**: Leverage CUDA/ROCm for high-throughput search [README.md:15]().

The library assumes vectors are represented as dense float arrays (or binary arrays for `IndexBinary` variants) and are identified by integer IDs. It supports L2 (Euclidean) distance, inner product (dot product), and cosine similarity (normalized inner product). [README.md:11]().

**Sources:** [README.md:1-15](), [faiss/Index.h:207-231]()

## Core Concepts

### Vectors and Identifiers

Faiss operates on:
- **Vectors**: Dense arrays of floats (32-bit), typically representing embeddings from machine learning models [faiss/Index.h:98-99]().
- **IDs**: 64-bit integers (`idx_t` type) that uniquely identify each vector [faiss/Index.h:59]().
- **Dimensions**: Vector dimensionality (`d`), typically ranging from tens to thousands [faiss/Index.h:105]().

### Distance Metrics

| Metric | Code Symbol | Use Case | Formula |
|--------|-------------|----------|---------|
| L2 (Euclidean) | `METRIC_L2` | General-purpose similarity | `‖x - y‖²` |
| Inner Product | `METRIC_INNER_PRODUCT` | Maximum similarity, pre-normalized vectors | `⟨x, y⟩` |
| Cosine Similarity | N/A | Angular similarity | `⟨x, y⟩ / (‖x‖‖y‖)` |

The metric is specified via the `MetricType` enum. [faiss/Index.h:114-115]().

### The Index Abstraction

The central abstraction is `faiss::Index`, an abstract base class that defines the interface for all index types:

```cpp
struct Index {
    int d;              ///< vector dimension
    idx_t ntotal;       ///< total nb of indexed vectors
    MetricType metric_type;
    
    virtual void train(idx_t n, const float* x);
    virtual void add(idx_t n, const float* x) = 0;
    virtual void search(idx_t n, const float* x, idx_t k, 
                       float* distances, idx_t* labels,
                       const SearchParameters* params = nullptr) const = 0;
    virtual void reset() = 0;
};
```

**Sources:** [faiss/Index.h:101-213](), [README.md:22-31]()

## System Architecture

The following diagram maps Faiss's major subsystems to their primary code locations:

**Faiss Subsystem Mapping**
```mermaid
graph TB
    subgraph "Entry Points"
        CPP["C++ API<br/>faiss::Index base class<br/>[faiss/Index.h]"]
        PYTHON["Python API<br/>faiss.Index<br/>[faiss/python/class_wrappers.py]"]
        SWIG["SWIG Bindings<br/>[faiss/python/swigfaiss.swig]"]
    end
    
    subgraph "Core Index Families"
        FLAT["Flat Indexes<br/>faiss::IndexFlat<br/>[faiss/IndexFlat.h]"]
        IVF["IVF Indexes<br/>faiss::IndexIVF<br/>[faiss/IndexIVF.h]"]
        GRAPH["Graph Indexes<br/>faiss::IndexHNSW<br/>[faiss/IndexHNSW.h]"]
        QUANTIZE["Quantized Indexes<br/>faiss::IndexPQ<br/>[faiss/IndexPQ.h]"]
    end
    
    subgraph "Computational Backend"
        DISTANCE["Distance Computation<br/>knn_L2sqr()<br/>[faiss/utils/distances.cpp]"]
        SIMD["SIMD Kernels<br/>fvec_L2sqr_ny_*()<br/>[faiss/utils/distances_simd.cpp]"]
        QUANT_KERN["Quantization Kernels<br/>ProductQuantizer<br/>[faiss/impl/ProductQuantizer.cpp]"]
    end
    
    subgraph "Storage Layer"
        INVLISTS["InvertedLists<br/>[faiss/invlists/InvertedLists.h]"]
        IO["Serialization<br/>write_index()<br/>read_index()<br/>[faiss/impl/index_read.cpp]"]
    end
    
    subgraph "GPU Support"
        GPU["GPU Indexes<br/>faiss::gpu::GpuIndexFlat<br/>[faiss/gpu/GpuIndexFlat.h]"]
        CUVS["cuVS Backend<br/>faiss::gpu::CuvsIVFPQ<br/>[faiss/gpu/impl/CuvsIVFPQ.cu]"]
    end
    
    PYTHON --> SWIG
    SWIG --> CPP
    
    CPP --> FLAT
    CPP --> IVF
    CPP --> GRAPH
    CPP --> QUANTIZE
    
    FLAT --> DISTANCE
    IVF --> DISTANCE
    GRAPH --> DISTANCE
    QUANTIZE --> QUANT_KERN
    
    DISTANCE --> SIMD
    
    IVF --> INVLISTS
    CPP --> IO
    
    CPP --> GPU
    GPU --> CUVS
```

**Sources:** [README.md:1-53](), [faiss/Index.h:1-213](), [faiss/gpu/impl/CuvsIVFPQ.cu:41-73](), [faiss/python/setup.py:18-23]()

## Index Lifecycle and Operations

The following diagram shows the typical lifecycle of a Faiss index, mapping conceptual operations to actual method calls:

**Index Lifecycle**
```mermaid
graph LR
    CREATE["Create Index<br/>new IndexIVFPQ()"]
    TRAIN["train(n, x)<br/>[faiss/Index.h:132]"]
    ADD["add(n, x)<br/>[faiss/Index.h:164]"]
    SEARCH["search(n, x, k, ...)<br/>[faiss/Index.h:207]"]
    PERSIST["write_index(idx, fname)<br/>[faiss/index_io.h]"]
    LOAD["read_index(fname)<br/>[faiss/index_io.h]"]
    
    CREATE --> TRAIN
    TRAIN --> ADD
    ADD --> SEARCH
    SEARCH --> SEARCH
    SEARCH --> PERSIST
    PERSIST --> LOAD
    LOAD --> SEARCH
```

**Method signatures:**
- `train(idx_t n, const float* x)`: Learn index parameters (centroids, codebooks) from training data [faiss/Index.h:132]().
- `add(idx_t n, const float* x)`: Insert n vectors into the index [faiss/Index.h:164]().
- `search(idx_t n, const float* x, idx_t k, float* distances, idx_t* labels)`: Find k nearest neighbors [faiss/Index.h:207-213]().
- `reset()`: Clear all indexed vectors [faiss/Index.h:234]().

**Sources:** [faiss/Index.h:132-234](), [README.md:22-32]()

## Programming Interfaces

### C++ Interface

The native interface provides direct access to all Faiss functionality. It requires a C++20 compiler [INSTALL.md:64]().

**Primary headers:**
- [faiss/Index.h](): Base class and common types.
- [faiss/MetricType.h](): Definition of supported metrics.
- [faiss/impl/FaissAssert.h](): Error handling and assertions.

### Python Interface

Python bindings are generated via SWIG and enhanced with NumPy-aware wrappers [faiss/python/CMakeLists.txt:15]().

```python
import faiss
import numpy as np

# Python handles NumPy arrays and passes pointers to C++
index = faiss.IndexFlatL2(d)
index.add(xb)
D, I = index.search(xq, k)
```

The Python package includes several utility wrappers:
- `class_wrappers.py`: Standard index method enhancements [faiss/python/setup.py:20]().
- `gpu_wrappers.py`: GPU-specific logic [faiss/python/setup.py:21]().
- `loader.py`: Handles dynamic dispatch for SIMD-optimized libraries [faiss/python/setup.py:19]().

**Sources:** [faiss/python/setup.py:14-23](), [faiss/python/CMakeLists.txt:15-116](), [INSTALL.md:63-79]()

## GPU Acceleration

Faiss provides GPU implementations via CUDA or AMD ROCm [README.md:19](). GPU indexes can be used as drop-in replacements for CPU indexes [README.md:15]().

**cuVS integration:** NVIDIA's cuVS library provides optimized implementations for IVF-Flat, IVF-PQ, and CAGRA [INSTALL.md:115-117]().
- `CuvsIVFPQ`: Implemented in [faiss/gpu/impl/CuvsIVFPQ.cu:41-73]().

**AMD ROCm support:** Enabled via `FAISS_ENABLE_ROCM`, using a `hipify.sh` script to translate CUDA to HIP [CMakeLists.txt:75-82]().

**Sources:** [README.md:15-19](), [INSTALL.md:84-93](), [faiss/gpu/impl/CuvsIVFPQ.cu:41-73](), [CMakeLists.txt:75-82]()

## Build System and SIMD Optimization

Faiss uses CMake and supports multiple optimization levels via `FAISS_OPT_LEVEL` [INSTALL.md:128-132]().

| Level | Architecture | Description |
|-------|--------------|-------------|
| `generic` | All | No specific SIMD requirements |
| `avx2` | x86-64 | AVX2 instructions |
| `avx512` | x86-64 | AVX-512 instructions |
| `sve` | ARM64 | Scalable Vector Extension [CHANGELOG.md:28]() |

The build system generates separate shared libraries for different SIMD levels (e.g., `_swigfaiss_avx2.so`) which are selected at runtime by the Python loader [faiss/python/setup.py:37-41]().

**Sources:** [INSTALL.md:128-132](), [faiss/python/setup.py:37-41](), [CMakeLists.txt:60-61](), [CHANGELOG.md:28]()

## Development and Community

**Main contributors:**
- Hervé Jégou, Matthijs Douze, Jeff Johnson, Lucas Hosseini, Chengqi Deng, Alexandr Guzhva, Gergely Szilvasy [README.md:43-52]().

**Resources:**
- **Repository**: https://github.com/facebookresearch/faiss
- **License**: MIT License [README.md:90]().
- **C++ Version**: C++20 [CMakeLists.txt:56]().

**Sources:** [README.md:43-92](), [CMakeLists.txt:56](), [CONTRIBUTING.md:47]()

## Citations

When using Faiss in research, cite:
- **General library**: [README.md:58-65]()
- **GPU version**: [README.md:69-79]()

**Sources:** [README.md:54-79]()

---

