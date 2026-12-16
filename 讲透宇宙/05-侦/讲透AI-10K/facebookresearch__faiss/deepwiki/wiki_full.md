# Page: Overview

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

# Page: Installation and Building

# Installation and Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-pull-request.yml](.github/workflows/build-pull-request.yml)
- [.github/workflows/build-release.yml](.github/workflows/build-release.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/retry_build.yml](.github/workflows/retry_build.yml)
- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [CMakeLists.txt](CMakeLists.txt)
- [INSTALL.md](INSTALL.md)
- [cmake/link_to_faiss_lib.cmake](cmake/link_to_faiss_lib.cmake)
- [faiss/Index.h](faiss/Index.h)
- [faiss/gpu/impl/CuvsIVFPQ.cu](faiss/gpu/impl/CuvsIVFPQ.cu)
- [faiss/python/CMakeLists.txt](faiss/python/CMakeLists.txt)
- [faiss/python/loader.py](faiss/python/loader.py)
- [faiss/python/setup.py](faiss/python/setup.py)

</details>



This page covers the complete installation and building system for Faiss, including pre-built conda packages, building from source with CMake, the conda packaging infrastructure, and the CI/CD pipeline that produces automated builds. For details on the core C++ library architecture, see [Core Architecture](#3). For Python interface specifics, see [Python Interface](#4). For GPU-specific building topics, see [GPU Acceleration](#6).

## Overview

Faiss supports two primary installation methods:

1.  **Conda packages** (recommended): Pre-built binaries distributed via the `pytorch` conda channel for multiple platforms and configurations. [INSTALL.md:1-5]()
2.  **Source builds**: CMake-based compilation for custom configurations or development. [INSTALL.md:57-58]()

The build system produces three package variants:
*   `faiss-cpu`: CPU-only, available on Linux (x86-64, aarch64), Windows (x86-64), and macOS (arm64). [INSTALL.md:7]()
*   `faiss-gpu`: GPU support via CUDA, available on Linux x86-64 only. [INSTALL.md:8]()
*   `faiss-gpu-cuvs`: GPU support with NVIDIA cuVS backend, available on Linux x86-64 only. [INSTALL.md:9]()

## Installation Methods

### Conda Installation (Quick Start)

The standard installation path uses conda packages from the `pytorch` channel. The `conda-forge` channel is required for up-to-date dependencies (MKL on x86-64, OpenBLAS on ARM). [INSTALL.md:11-26]()

```bash
# CPU-only version
conda install -c pytorch -c conda-forge faiss-cpu=1.14.1

# GPU version (includes CPU indices)
conda install -c pytorch -c nvidia -c conda-forge faiss-gpu=1.14.1

# GPU version with NVIDIA cuVS (requires rapidsai channel)
conda install -c pytorch -c nvidia -c rapidsai -c conda-forge libnvjitlink faiss-gpu-cuvs=1.14.1
```

**Nightly builds** are available for pre-release testing by using the `pytorch/label/nightly` channel. [INSTALL.md:32-45]()

### Platform Support Matrix

| Platform | `faiss-cpu` | `faiss-gpu` | `faiss-gpu-cuvs` |
| :--- | :--- | :--- | :--- |
| Linux x86_64 | ✓ | ✓ (CUDA 11.4, 12.1) | ✓ (CUDA 12.4) |
| Linux aarch64 | ✓ | ✗ | ✗ |
| Windows x86_64 | ✓ | ✗ | ✗ |
| OSX arm64 | ✓ | ✗ | ✗ |

**Sources:** [INSTALL.md:7-10]()

## Building from Source

### Build System Architecture

```mermaid
graph TB
    subgraph "Build Inputs"
        CPP["C++ Source<br/>faiss/*.cpp<br/>faiss/*.h"]
        SWIG_DEF["SWIG Interface<br/>swigfaiss.swig"]
        PY_SRC["Python Wrappers<br/>class_wrappers.py<br/>loader.py"]
        CMAKE_ROOT["Root CMakeLists.txt"]
    end
    
    subgraph "Build Configuration"
        OPT_LEVEL["FAISS_OPT_LEVEL<br/>generic, avx2, avx512,<br/>avx512_spr, sve"]
        ENABLE_GPU["FAISS_ENABLE_GPU"]
        ENABLE_CUVS["FAISS_ENABLE_CUVS"]
        ENABLE_ROCM["FAISS_ENABLE_ROCM"]
        ENABLE_SVS["FAISS_ENABLE_SVS"]
    end
    
    subgraph "Build Artifacts"
        LIB_FAISS["libfaiss.so / .a"]
        SWIG_MOD["_swigfaiss.so / .pyd"]
        PY_PKG["faiss Python package"]
    end
    
    CMAKE_ROOT --> OPT_LEVEL
    CMAKE_ROOT --> ENABLE_GPU
    
    CPP --> LIB_FAISS
    LIB_FAISS --> SWIG_MOD
    SWIG_DEF --> SWIG_MOD
    PY_SRC --> PY_PKG
    SWIG_MOD --> PY_PKG
```
**Sources:** [CMakeLists.txt:24-112](), [faiss/python/CMakeLists.txt:112-194](), [faiss/python/setup.py:15-132]()

### Prerequisites

**Required dependencies:**
*   C++20 compiler with OpenMP support. [CMakeLists.txt:56](), [INSTALL.md:64]()
*   BLAS implementation (Intel MKL strongly recommended for x86-64). [INSTALL.md:65-66]()

**Optional dependencies:**
*   CUDA Toolkit & `nvcc` (for GPU support). [INSTALL.md:69-71]()
*   AMD ROCm (for AMD GPU support). [INSTALL.md:72-73]()
*   `libcuvs=26.02` (for cuVS backend). [INSTALL.md:74-75]()
*   Python 3, NumPy, and SWIG (for Python bindings). [INSTALL.md:76-79]()

### CMake Build Steps

#### Step 1: Configure with CMake

```bash
cmake -B build .
```

Common configuration options [INSTALL.md:109-153](), [CMakeLists.txt:60-71]():

| Option | Values | Description |
| :--- | :--- | :--- |
| `FAISS_ENABLE_GPU` | `ON`/`OFF` | Enable GPU index support |
| `FAISS_ENABLE_CUVS` | `ON`/`OFF` | Enable NVIDIA cuVS implementations |
| `FAISS_ENABLE_PYTHON` | `ON`/`OFF` | Build Python extension |
| `FAISS_OPT_LEVEL` | `generic`, `avx2`, `avx512`, `avx512_spr`, `sve` | CPU SIMD optimization level |
| `FAISS_ENABLE_SVS` | `ON`/`OFF` | Enable Intel Scalable Vector Search integration |
| `FAISS_ENABLE_C_API` | `ON`/`OFF` | Build pure C API |

#### Step 2: Build and Install

```bash
# Build the library
make -C build -j faiss

# Build optimized variants (optional)
make -C build -j faiss_avx2

# Build Python bindings
make -C build -j swigfaiss
cd build/faiss/python && python setup.py install
```
**Sources:** [INSTALL.md:177-219](), [faiss/python/setup.py:15-24]()

### Runtime CPU Dispatch

Faiss supports loading different SIMD-optimized modules at runtime. The `loader.py` script detects CPU features using `numpy._core._multiarray_umath.__cpu_features__` (or legacy fallbacks) and imports the most optimized SWIG module available. [faiss/python/loader.py:15-158]()

```mermaid
graph LR
    START["import faiss"] --> DETECT["loader.py:<br/>supported_instruction_sets()"]
    DETECT --> SPR{"AVX512_SPR?"}
    SPR -- Yes --> LOAD_SPR["from .swigfaiss_avx512_spr import *"]
    SPR -- No --> AVX512{"AVX512?"}
    AVX512 -- Yes --> LOAD_512["from .swigfaiss_avx512 import *"]
    AVX512 -- No --> AVX2{"AVX2?"}
    AVX2 -- Yes --> LOAD_AVX2["from .swigfaiss_avx2 import *"]
    AVX2 -- No --> GENERIC["from .swigfaiss import *"]
```
**Sources:** [faiss/python/loader.py:91-158](), [faiss/python/setup.py:68-95]()

## CI/CD Pipeline

Faiss uses GitHub Actions for automated building and testing across Linux, Windows, and macOS.

*   **`build.yml`**: Main entry point for PRs and tags. [.github/workflows/build.yml:1-18]()
*   **`build-pull-request.yml`**: Runs CMake builds and tests for every PR, covering multiple optimization levels (`avx2`, `avx512`, `sve`, `dd`). [.github/workflows/build-pull-request.yml:33-137]()
*   **`nightly.yml`**: Scheduled daily builds that produce conda packages for all supported platforms and upload them to the nightly channel. [.github/workflows/nightly.yml:1-101]()
*   **`build-release.yml`**: Triggered on version tags to produce official release packages. [.github/workflows/build-release.yml:1-107]()

**Sources:** [.github/workflows/build.yml](), [.github/workflows/nightly.yml](), [.github/workflows/build-pull-request.yml]()

## Special Build Configurations

### NVIDIA cuVS Integration
Building with `FAISS_ENABLE_CUVS=ON` allows Faiss to use high-performance implementations of IVF-Flat, IVF-PQ, and CAGRA from the [NVIDIA cuVS](https://github.com/rapidsai/cuvs/) library. [INSTALL.md:86-92](), [CMakeLists.txt:36-47]()

### Intel SVS Integration
Building with `FAISS_ENABLE_SVS=ON` enables the Intel(R) Scalable Vector Search integration, allowing usage of graph-based indices like Vamana. The SVS library is automatically fetched by CMake. [INSTALL.md:94-99](), [CMakeLists.txt:71-73]()

### AMD ROCm Support
Faiss supports AMD GPUs via ROCm. When `FAISS_ENABLE_ROCM=ON` is set, the build system uses the `hipify.sh` script to translate CUDA source files into HIP. [CMakeLists.txt:76-82](), [INSTALL.md:72-73]()

**Sources:** [INSTALL.md](), [CMakeLists.txt]()

---

# Page: Installation Guide

# Installation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CMakeLists.txt](CMakeLists.txt)
- [INSTALL.md](INSTALL.md)
- [conda/faiss-gpu-cuvs/build-lib.sh](conda/faiss-gpu-cuvs/build-lib.sh)
- [conda/faiss-gpu/build-lib.sh](conda/faiss-gpu/build-lib.sh)
- [conda/faiss-gpu/build-pkg.sh](conda/faiss-gpu/build-pkg.sh)
- [conda/faiss-gpu/test_cpu_dispatch.sh](conda/faiss-gpu/test_cpu_dispatch.sh)
- [conda/faiss/build-lib.sh](conda/faiss/build-lib.sh)
- [conda/faiss/build-pkg-arm64.sh](conda/faiss/build-pkg-arm64.sh)
- [conda/faiss/build-pkg.sh](conda/faiss/build-pkg.sh)
- [faiss/Index.h](faiss/Index.h)
- [faiss/gpu/impl/CuvsIVFPQ.cu](faiss/gpu/impl/CuvsIVFPQ.cu)
- [faiss/python/CMakeLists.txt](faiss/python/CMakeLists.txt)
- [faiss/python/setup.py](faiss/python/setup.py)

</details>



## Purpose and Scope

This page provides instructions for installing pre-built Faiss packages using `conda`. This is the recommended installation method for most users as it provides pre-compiled binaries optimized for various CPU and GPU architectures. For detailed instructions on compiling Faiss from source with CMake, see [Building from Source (2.2)](2.2). For information about the internal packaging structure, see [Conda Packaging System (2.3)](2.3).

---

## Package Variants Overview

Faiss is distributed as three separate conda packages, each targeting different hardware and acceleration backends. Stable releases are pushed to the `pytorch` conda channel [INSTALL.md:1-5]().

| Package | Target Hardware | CUDA Support | cuVS Support | Platforms |
|---------|----------------|--------------|--------------|-----------|
| **`faiss-cpu`** | CPU only | No | No | Linux (x86-64, aarch64), Windows (x86-64), macOS (arm64) |
| **`faiss-gpu`** | CPU + NVIDIA GPU | Yes (11.4, 12.1) | No | Linux (x86-64 only) |
| **`faiss-gpu-cuvs`** | CPU + NVIDIA GPU | Yes (12.4+) | Yes (cuVS 26.02) | Linux (x86-64 only) |

**Decision guide:**
- Use **`faiss-cpu`** for CPU-only workloads or on ARM/macOS/Windows platforms [INSTALL.md:7]().
- Use **`faiss-gpu`** for standard NVIDIA GPU acceleration [INSTALL.md:8]().
- Use **`faiss-gpu-cuvs`** to leverage [NVIDIA cuVS](https://github.com/rapidsai/cuvs/) for state-of-the-art optimized implementations of IVF-Flat, IVF-PQ, and CAGRA [INSTALL.md:9, 86]().

Sources: [INSTALL.md:1-10](), [INSTALL.md:86-87]()

---

## Installation Decision Flow

The following diagram maps high-level requirements to specific `conda` installation commands.

```mermaid
flowchart TD
    START["Need to install Faiss"]
    
    HAS_GPU{"Do you have<br/>NVIDIA GPU?"}
    PLATFORM{"What platform?"}
    USE_CUVS{"Want to use<br/>cuVS algorithms?"}
    
    CPU_LINUX["Linux CPU<br/>x86-64 or ARM64"]
    CPU_WINDOWS["Windows CPU<br/>x86-64"]
    CPU_MACOS["macOS ARM64"]
    
    INSTALL_CPU["conda install -c pytorch<br/>-c conda-forge faiss-cpu=1.14.1"]
    INSTALL_GPU["conda install -c pytorch<br/>-c nvidia -c conda-forge<br/>faiss-gpu=1.14.1"]
    INSTALL_CUVS["conda install -c pytorch<br/>-c nvidia -c rapidsai<br/>-c conda-forge libnvjitlink<br/>faiss-gpu-cuvs=1.14.1"]
    
    START --> HAS_GPU
    HAS_GPU -->|No| PLATFORM
    HAS_GPU -->|Yes| USE_CUVS
    
    PLATFORM --> CPU_LINUX
    PLATFORM --> CPU_WINDOWS
    PLATFORM --> CPU_MACOS
    
    CPU_LINUX --> INSTALL_CPU
    CPU_WINDOWS --> INSTALL_CPU
    CPU_MACOS --> INSTALL_CPU
    
    USE_CUVS -->|No| INSTALL_GPU
    USE_CUVS -->|Yes| INSTALL_CUVS
```

Sources: [INSTALL.md:13-24]()

---

## Installing Stable Releases

The `conda-forge` channel is required for up-to-date dependencies like MKL (x86-64) and OpenBLAS (ARM) [INSTALL.md:26]().

### CPU-Only Installation

The CPU package supports Linux, Windows, and macOS (Apple Silicon) [INSTALL.md:7]().

```shell
# Install latest stable release (v1.14.1)
$ conda install -c pytorch -c conda-forge faiss-cpu=1.14.1
```

Sources: [INSTALL.md:7-15]()

### GPU Installation (Standard)

The standard GPU package includes both CPU and GPU index implementations [INSTALL.md:8]().

```shell
# Install with CUDA support
$ conda install -c pytorch -c nvidia -c conda-forge faiss-gpu=1.14.1
```

**Requirements:**
- Linux x86-64 only [INSTALL.md:8]().
- NVIDIA GPU with compatible drivers.
- The `nvidia` channel is required for the CUDA toolkit [INSTALL.md:28]().

Sources: [INSTALL.md:17-18](), [INSTALL.md:28]()

### GPU Installation (cuVS-Enabled)

The `faiss-gpu-cuvs` package integrates [NVIDIA cuVS](https://github.com/rapidsai/cuvs/) (version 26.02) for optimized GPU indices [INSTALL.md:9, 75]().

```shell
# Install with cuVS support
$ conda install -c pytorch -c nvidia -c rapidsai -c conda-forge \
    libnvjitlink faiss-gpu-cuvs=1.14.1
```

**Required Channels:** `pytorch`, `nvidia`, `rapidsai`, and `conda-forge` [INSTALL.md:30]().

Sources: [INSTALL.md:20-21](), [INSTALL.md:30]()

---

## Installing Nightly Builds

Nightly pre-release builds contain the latest features from the `main` branch.

```shell
# CPU nightly
$ conda install -c pytorch/label/nightly -c conda-forge faiss-cpu

# GPU nightly
$ conda install -c pytorch/label/nightly -c nvidia -c conda-forge faiss-gpu=1.14.1

# GPU with cuVS nightly (example for CUDA 12.6)
$ conda install -c pytorch -c rapidsai -c rapidsai-nightly -c conda-forge -c nvidia \
    pytorch/label/nightly::faiss-gpu-cuvs 'cuda-version=12.6'
```

Sources: [INSTALL.md:32-46]()

---

## Package Components Mapping

This diagram bridges the conceptual installation packages to the physical files and code entities generated during the build process.

```mermaid
flowchart TB
    subgraph "faiss-cpu Package"
        LIBFAISS["libfaiss.so / .dll / .dylib<br/>(Core C++ Library)"]
        LIBAVX2["libfaiss_avx2.so<br/>(AVX2 Optimized)"]
        LIBAVX512["libfaiss_avx512.so<br/>(AVX512 Optimized)"]
        SWIG_PY["swigfaiss.py<br/>(SWIG generated)"]
        LOADER["faiss/loader.py<br/>(Dynamic Dispatch)"]
    end
    
    subgraph "faiss-gpu Package"
        direction TB
        GPU_LIB["libfaiss.so<br/>(Compiled with FAISS_ENABLE_GPU=ON)"]
        GPU_WRAP["gpu_wrappers.py<br/>(Python GPU interface)"]
        GPU_RESOURCES["GpuResources<br/>(C++ Class)"]
    end
    
    subgraph "faiss-gpu-cuvs Package"
        CUVS_IMPL["CuvsIVFPQ.cu<br/>CuvsIVFFlat.cu"]
        LIBCUVS["libcuvs.so<br/>(External Dependency)"]
    end

    LIBFAISS --> LOADER
    LIBAVX2 --> LOADER
    LIBAVX512 --> LOADER
    LOADER --> SWIG_PY
    
    GPU_LIB --> GPU_WRAP
    GPU_RESOURCES --> GPU_WRAP
    
    LIBCUVS --> CUVS_IMPL
    CUVS_IMPL --> GPU_LIB
```

Sources: [faiss/python/setup.py:18-22](), [faiss/python/CMakeLists.txt:112-169](), [faiss/gpu/impl/CuvsIVFPQ.cu:41-69](), [CMakeLists.txt:96-98]()

---

## Version Information

The current stable version is **1.14.1**. Versioning is synchronized across the C++ core, CMake configuration, and Python metadata.

- **C++ Header**: Defined in `faiss/Index.h` using `FAISS_VERSION_MAJOR`, `FAISS_VERSION_MINOR`, and `FAISS_VERSION_PATCH` [faiss/Index.h:18-20]().
- **CMake**: Set in the top-level project definition [CMakeLists.txt:49-50]().
- **Python**: Defined in `setup.py` [faiss/python/setup.py:117]().

Sources: [faiss/Index.h:18-32](), [CMakeLists.txt:49-50](), [faiss/python/setup.py:117]()

---

## Optimization Levels and Runtime Dispatch

Faiss uses a multi-binary approach to SIMD optimization. During installation, multiple versions of the library (e.g., `libfaiss.so`, `libfaiss_avx2.so`) are installed [conda/faiss/build-lib.sh:10-22]().

The `faiss/loader.py` script (called during `import faiss`) detects the host CPU's instruction set and loads the most optimized `swigfaiss` variant available [faiss/python/setup.py:19, 68-96]().

| Level (`FAISS_OPT_LEVEL`) | Instruction Set | Architecture |
|---------------------------|-----------------|--------------|
| `generic` | Standard C++ / No SIMD | All |
| `avx2` | AVX2 | x86-64 |
| `avx512` | AVX512 | x86-64 |
| `avx512_spr` | AVX512 Sapphire Rapids | x86-64 |
| `sve` | ARM Scalable Vector Extension | aarch64 |

Sources: [CMakeLists.txt:60-61](), [INSTALL.md:128-132](), [faiss/python/CMakeLists.txt:65-74]()

---

## Dependencies

### Core Dependencies
- **C++20 Compiler**: Required for building or using C++ headers [INSTALL.md:64]().
- **BLAS Implementation**: Intel MKL is strongly recommended for x86-64 performance [INSTALL.md:65-66]().
- **Python Stack**: Python 3, NumPy, and SWIG (for bindings) [INSTALL.md:77-79]().

### Optional Backend Dependencies
- **GPU**: `nvcc` and CUDA Toolkit [INSTALL.md:70-71]().
- **cuVS**: `libcuvs=26.02` [INSTALL.md:75]().
- **SVS**: Intel Scalable Vector Search (automatically fetched if `FAISS_ENABLE_SVS` is `ON`) [INSTALL.md:98]().
- **ROCm**: AMD ROCm for AMD GPU support [INSTALL.md:73]().

Sources: [INSTALL.md:63-80](), [CMakeLists.txt:62-71]()

---

## Verifying Installation

### Basic Python Check
```python
import faiss
import numpy as np

# Verify version
print(faiss.__version__) 

# Create a simple IndexFlatL2
d = 64                           # dimension
nb = 10000                       # database size
xb = np.random.random((nb, d)).astype('float32')
index = faiss.IndexFlatL2(d)   
index.add(xb)                  
print(index.ntotal)              # should be 10000
```

### GPU Check (if using `faiss-gpu`)
```python
import faiss
res = faiss.StandardGpuResources()
# If this succeeds, GPU support is active
print(faiss.get_num_gpus())
```

Sources: [faiss/Index.h:101-123](), [faiss/python/setup.py:117]()

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-pull-request.yml](.github/workflows/build-pull-request.yml)
- [.github/workflows/build-release.yml](.github/workflows/build-release.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/retry_build.yml](.github/workflows/retry_build.yml)
- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [CMakeLists.txt](CMakeLists.txt)
- [INSTALL.md](INSTALL.md)
- [cmake/link_to_faiss_lib.cmake](cmake/link_to_faiss_lib.cmake)
- [faiss/Index.h](faiss/Index.h)
- [faiss/gpu/impl/CuvsIVFPQ.cu](faiss/gpu/impl/CuvsIVFPQ.cu)
- [faiss/python/CMakeLists.txt](faiss/python/CMakeLists.txt)
- [faiss/python/loader.py](faiss/python/loader.py)
- [faiss/python/setup.py](faiss/python/setup.py)
- [tutorial/cpp/7-PQFastScan.cpp](tutorial/cpp/7-PQFastScan.cpp)
- [tutorial/cpp/8-PQFastScanRefine.cpp](tutorial/cpp/8-PQFastScanRefine.cpp)
- [tutorial/cpp/9-RefineComparison.cpp](tutorial/cpp/9-RefineComparison.cpp)
- [tutorial/cpp/CMakeLists.txt](tutorial/cpp/CMakeLists.txt)

</details>



This page provides detailed instructions for compiling Faiss from source using CMake. Building from source is the recommended path for users requiring specific hardware optimizations, GPU acceleration backends (CUDA, ROCm, or cuVS), or the C API for FFI bindings.

## Overview

Faiss uses CMake (minimum version 3.24.0) as its build system [CMakeLists.txt:22](). The build process is designed to be modular, allowing users to enable or disable specific instruction sets (AVX2, AVX512, SVE) and hardware backends.

**Key capabilities of the source build:**
- **Optimization:** Tailor SIMD levels to the target CPU [INSTALL.md:128-131]().
- **GPU Support:** Enable NVIDIA CUDA [CMakeLists.txt:32](), NVIDIA cuVS [CMakeLists.txt:36](), or AMD ROCm [CMakeLists.txt:27]().
- **Interfaces:** Build Python bindings via SWIG [faiss/python/CMakeLists.txt:15]() or the pure C API [CMakeLists.txt:68]().
- **Extensions:** Integrate Intel Scalable Vector Search (SVS) for graph indexes [CMakeLists.txt:71]().

Sources: [CMakeLists.txt:22-74](), [INSTALL.md:55-80]()

## Prerequisites

| Requirement | Details |
| :--- | :--- |
| **Compiler** | C++20 compliant compiler (GCC 10+, Clang 11+) with OpenMP support [INSTALL.md:64](), [CMakeLists.txt:56](). |
| **BLAS** | Intel MKL (strongly recommended for x86) or OpenBLAS [INSTALL.md:65-66](). |
| **CMake** | Version 3.24.0 or higher [CMakeLists.txt:22](). |
| **SWIG** | Required for Python bindings [INSTALL.md:79](). |
| **CUDA/ROCm** | Toolkit required for GPU indices [INSTALL.md:69-73](). |

Sources: [INSTALL.md:63-80](), [CMakeLists.txt:22-56]()

## Build Configuration Options

### Core Options
These options are passed to CMake via `-D<OPTION>=<VALUE>`.

| Option | Description | Default |
| :--- | :--- | :--- |
| `FAISS_OPT_LEVEL` | SIMD level: `generic`, `avx2`, `avx512`, `avx512_spr`, `sve` [CMakeLists.txt:61](). | `generic` |
| `FAISS_ENABLE_GPU` | Enable support for GPU indexes [CMakeLists.txt:62](). | `ON` |
| `FAISS_ENABLE_PYTHON` | Build Python extension [CMakeLists.txt:67](). | `ON` |
| `FAISS_ENABLE_C_API` | Build pure C API (libfaiss_c) [CMakeLists.txt:68](). | `OFF` |
| `FAISS_ENABLE_CUVS` | Enable NVIDIA cuVS backend [CMakeLists.txt:64](). | `OFF` |
| `FAISS_ENABLE_SVS` | Enable Intel SVS integration [CMakeLists.txt:71](). | `OFF` |
| `BUILD_SHARED_LIBS` | Build shared library instead of static [INSTALL.md:119](). | `OFF` |

Sources: [CMakeLists.txt:60-74](), [INSTALL.md:109-132]()

### SIMD and Optimization Levels
Faiss uses architecture-specific flags to generate optimized kernels. On x86-64, levels are cumulative: `generic` -> `avx2` -> `avx512` -> `avx512_spr` [INSTALL.md:130](). On aarch64, `sve` is the primary optimization [INSTALL.md:131]().

**Diagram: Build System Data Flow**
This diagram maps the CMake configuration to the generated build targets and code entities.

```mermaid
graph TD
    subgraph "Configuration Space"
        opt["FAISS_OPT_LEVEL"]
        gpu["FAISS_ENABLE_GPU"]
        py["FAISS_ENABLE_PYTHON"]
        capi["FAISS_ENABLE_C_API"]
    end

    subgraph "Build Target Space"
        libfaiss["Target: faiss (Static/Shared)"]
        swig["Target: swigfaiss (Python)"]
        clib["Target: faiss_c_library"]
    end

    subgraph "Code Entity Space"
        cpp["faiss/*.cpp"]
        cu["faiss/gpu/*.cu"]
        swig_src["faiss/python/swigfaiss.swig"]
        c_src["c_api/*.cpp"]
    end

    opt -->|Sets SIMD Flags| libfaiss
    gpu -->|Includes| cu
    gpu -->|Links| libfaiss
    py -->|Processes| swig_src
    swig_src -->|Generates| swig
    capi -->|Wraps| libfaiss
    c_src -->|Builds| clib
    libfaiss -->|Dependency| swig
    libfaiss -->|Dependency| clib
```

Sources: [CMakeLists.txt:94-112](), [faiss/python/CMakeLists.txt:112-120](), [INSTALL.md:100-132]()

## Building Python Bindings

Faiss Python bindings are generated using SWIG. The build system creates different library variants based on the requested `FAISS_OPT_LEVEL` [faiss/python/CMakeLists.txt:63-74]().

### SWIG Variant Generation
If `FAISS_OPT_LEVEL` is set to a high-performance level (e.g., `avx2`), CMake duplicates the interface file to create specific modules like `swigfaiss_avx2` [faiss/python/CMakeLists.txt:65-68]().

**Diagram: Python Binding Architecture**
Associating system names with code entities in the Python build process.

```mermaid
graph LR
    subgraph "SWIG Generation"
        interface["swigfaiss.swig"]
        avx2_swig["swigfaiss_avx2.swig"]
    end

    subgraph "Compiled Modules"
        so_generic["_swigfaiss.so"]
        so_avx2["_swigfaiss_avx2.so"]
    end

    subgraph "Python Loader"
        loader["loader.py"]
        init["__init__.py"]
    end

    interface -->|swig_add_library| so_generic
    avx2_swig -->|swig_add_library| so_avx2
    loader -->|detects CPU features| so_avx2
    loader -->|fallback| so_generic
    init -->|calls| loader
```

Sources: [faiss/python/CMakeLists.txt:63-75](), [faiss/python/loader.py:91-158](), [faiss/python/setup.py:68-96]()

### Installation Steps
1. **Invoke CMake:** `cmake -B build -DFAISS_ENABLE_PYTHON=ON .` [INSTALL.md:103]()
2. **Build:** `make -C build -j swigfaiss` [INSTALL.md:211]()
3. **Install:**
   ```bash
   cd build/faiss/python
   python setup.py install
   ```
   [INSTALL.md:214-219]()

The `setup.py` script copies the generated `.so` (or `.pyd` on Windows) files into the `faiss/` package directory along with Python wrappers like `class_wrappers.py` and `loader.py` [faiss/python/setup.py:15-24]().

## GPU Backend Integration

Faiss supports multiple GPU backends. Enabling these requires specific CMake flags and dependencies.

### NVIDIA CUDA
Standard GPU support is enabled via `FAISS_ENABLE_GPU=ON` [CMakeLists.txt:62](). This enables the `CUDA` language in CMake and processes `.cu` files in `faiss/gpu/` [CMakeLists.txt:32]().

### NVIDIA cuVS
cuVS provides state-of-the-art implementations for IVF and CAGRA algorithms [INSTALL.md:86]().
- **Dependency:** `libcuvs=26.02` [INSTALL.md:90]().
- **Build Flag:** `-DFAISS_ENABLE_CUVS=ON` [INSTALL.md:116]().
- **Implementation:** Integrated via `CuvsIVFPQ.cu` and other cuVS-specific wrappers [faiss/gpu/impl/CuvsIVFPQ.cu]().

### AMD ROCm
ROCm support is enabled via `FAISS_ENABLE_ROCM=ON` [CMakeLists.txt:65]().
- **Translation:** The build process executes `faiss/gpu/hipify.sh` to convert CUDA kernels to HIP [CMakeLists.txt:82]().
- **Language:** Enables `HIP` as a CMake language [CMakeLists.txt:28]().

Sources: [CMakeLists.txt:26-47](), [CMakeLists.txt:75-88](), [INSTALL.md:84-93]()

## Building the C API

The C API is essential for using Faiss from languages like Rust or Julia. It provides a pure C wrapper around the C++ classes [INSTALL.md:121]().

**Steps to build:**
1. **Configure:** `cmake -B build -DFAISS_ENABLE_C_API=ON .` [INSTALL.md:121]().
2. **Build:** `make -C build faiss_c_library` [CMakeLists.txt:105]().

This generates `libfaiss_c.so` (or `.a`) in the `c_api/` subdirectory [CMakeLists.txt:105]().

Sources: [CMakeLists.txt:68](), [CMakeLists.txt:104-106](), [INSTALL.md:121-122]()

## Intel SVS Integration

Faiss can be built with Intel(R) Scalable Vector Search (SVS) to provide high-performance graph-based indices like Vamana [INSTALL.md:96]().

- **Build Flag:** `-DFAISS_ENABLE_SVS=ON` [INSTALL.md:123]().
- **Mechanism:** CMake automatically fetches the SVS runtime via `FetchContent` or uses a pre-installed version [INSTALL.md:98]().
- **Python Support:** SWIG flags `-DFAISS_ENABLE_SVS` are passed to include SVS classes in the Python module [faiss/python/CMakeLists.txt:36-40]().

Sources: [INSTALL.md:94-99](), [CMakeLists.txt:71-73](), [faiss/python/CMakeLists.txt:36-40]()

## Optimization and Build Types

| Build Type | CMake Flag | Effect |
| :--- | :--- | :--- |
| **Release** | `-DCMAKE_BUILD_TYPE=Release` | Enables `-O3` and standard optimizations [INSTALL.md:126-127](). |
| **LTO** | `-DFAISS_USE_LTO=ON` | Enables Link-Time Optimization for cross-TU performance [CMakeLists.txt:70](). |
| **Debug** | `-DCMAKE_BUILD_TYPE=Debug` | Includes symbols and disables optimizations for debugging. |

Sources: [INSTALL.md:125-132](), [CMakeLists.txt:70]()

---

# Page: Conda Packaging System

# Conda Packaging System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/build_cmake/action.yml](.github/actions/build_cmake/action.yml)
- [.github/actions/build_conda/action.yml](.github/actions/build_conda/action.yml)
- [conda/conda_build_config.yaml](conda/conda_build_config.yaml)
- [conda/faiss-gpu-cuvs/build-lib.sh](conda/faiss-gpu-cuvs/build-lib.sh)
- [conda/faiss-gpu-cuvs/meta.yaml](conda/faiss-gpu-cuvs/meta.yaml)
- [conda/faiss-gpu/build-lib.sh](conda/faiss-gpu/build-lib.sh)
- [conda/faiss-gpu/build-pkg.sh](conda/faiss-gpu/build-pkg.sh)
- [conda/faiss-gpu/meta.yaml](conda/faiss-gpu/meta.yaml)
- [conda/faiss-gpu/test_cpu_dispatch.sh](conda/faiss-gpu/test_cpu_dispatch.sh)
- [conda/faiss/build-lib.sh](conda/faiss/build-lib.sh)
- [conda/faiss/build-pkg-arm64.sh](conda/faiss/build-pkg-arm64.sh)
- [conda/faiss/build-pkg.sh](conda/faiss/build-pkg.sh)
- [conda/faiss/meta.yaml](conda/faiss/meta.yaml)

</details>



This document covers the conda packaging system for Faiss, including package structure, build configuration, SWIG Python bindings generation, and distribution workflows. For general installation instructions, see [Installation Guide](). For build system details, see [Building from Source]().

## Package Structure

Faiss uses conda's multi-output recipe system to produce separate C++ library and Python binding packages from a single recipe. Each package variant has its own recipe directory under `conda/`.

### Multi-Output Recipe Architecture

Each `meta.yaml` file defines multiple outputs using the `outputs:` key. The first output is the C++ library (`libfaiss`), and the second is the Python package (`faiss-cpu`, `faiss-gpu`, or `faiss-gpu-cuvs`). This structure ensures the C++ library can be used independently or as a dependency for the Python package.

**Conda Recipe Output Hierarchy**
```mermaid
graph TD
    subgraph "Recipe Files"
        META_CPU["conda/faiss/meta.yaml"]
        META_GPU["conda/faiss-gpu/meta.yaml"]
        META_CUVS["conda/faiss-gpu-cuvs/meta.yaml"]
        BUILD_CONFIG["conda/conda_build_config.yaml"]
    end
    
    subgraph "CPU Package Outputs"
        LIBFAISS_CPU["libfaiss output<br/>C++ shared library"]
        FAISS_CPU["faiss-cpu output<br/>Python bindings"]
    end
    
    subgraph "GPU Package Outputs"
        LIBFAISS_GPU["libfaiss output<br/>C++ library + CUDA"]
        FAISS_GPU["faiss-gpu output<br/>Python bindings"]
    end
    
    subgraph "cuVS Package Outputs"
        LIBFAISS_CUVS["libfaiss output<br/>C++ library + cuVS"]
        FAISS_CUVS["faiss-gpu-cuvs output<br/>Python bindings"]
    end
    
    META_CPU --> LIBFAISS_CPU
    META_CPU --> FAISS_CPU
    META_GPU --> LIBFAISS_GPU
    META_GPU --> FAISS_GPU
    META_CUVS --> LIBFAISS_CUVS
    META_CUVS --> FAISS_CUVS
    
    BUILD_CONFIG -.configures.-> META_CPU
    BUILD_CONFIG -.configures.-> META_GPU
    BUILD_CONFIG -.configures.-> META_CUVS
    
    FAISS_CPU -.depends on.-> LIBFAISS_CPU
    FAISS_GPU -.depends on.-> LIBFAISS_GPU
    FAISS_CUVS -.depends on.-> LIBFAISS_CUVS
```

### Platform-Specific Build Scripts

Each output specifies platform-conditional build scripts using selector syntax. For the `libfaiss` output:
- `build-lib.sh` for x86_64 Linux [conda/faiss/meta.yaml:29]()
- `build-lib-osx.sh` for x86_64 macOS [conda/faiss/meta.yaml:30]()
- `build-lib-arm64.sh` for ARM64 (Linux and macOS) [conda/faiss/meta.yaml:31]()
- `build-lib.bat` for Windows [conda/faiss/meta.yaml:32]()

For the Python package outputs (`faiss-cpu`, `faiss-gpu`, `faiss-gpu-cuvs`):
- `build-pkg.sh`, `build-pkg-osx.sh`, `build-pkg-arm64.sh`, `build-pkg.bat` [conda/faiss/meta.yaml:98-101]()

These scripts are selected at build time based on the target platform using conda-build selectors like `# [x86_64 and not win]`.

Sources: [conda/faiss/meta.yaml:27-101](), [conda/faiss-gpu/meta.yaml:37-83](), [conda/faiss-gpu-cuvs/meta.yaml:31-90]()

## Build Configuration Matrix

The file [conda/conda_build_config.yaml:1-7]() defines the build matrix for Python versions and NumPy compatibility. The conda-build system automatically generates builds for each combination of these parameters.

### Current Configuration

| Component | Values | Notes |
|-----------|---------|-------|
| Python | 3.12, 3.13, 3.14 | Configured in `conda_build_config.yaml` [conda/conda_build_config.yaml:1-4]() |
| NumPy | 2.3.3 | Target version for ABI compatibility [conda/conda_build_config.yaml:5-6]() |
| Architecture | x86_64, aarch64 | ARM64 handled as aarch64 in Linux [.github/actions/build_cmake/action.yml:44]() |
| Platforms | Linux, macOS, Windows | Windows support via `.bat` scripts [conda/faiss/meta.yaml:32]() |
| CUDA Toolkit | 12.6, 12.9 | 12.6 for standard GPU, 12.9 for cuVS variant [.github/actions/build_cmake/action.yml:74-77]() |

### BLAS Backend Selection

The packages use different BLAS implementations based on architecture:

**x86_64 packages:**
- MKL 2024.2.2 (Intel Math Kernel Library) [conda/faiss/meta.yaml:48-52]()
- Provides optimized routines for matrix operations.
- Used on Linux, macOS, and Windows.

**ARM64 packages:**
- OpenBLAS 0.3.32 [conda/faiss/meta.yaml:72]()
- Used on Linux ARM64 and macOS ARM64 (Apple Silicon).

### Compiler and Toolchain Versions

**Toolchain Association Diagram**
```mermaid
graph TD
    subgraph "x86_64 Build Tools"
        GXX_X64["gxx_linux-64=14.2"]
        SYSROOT_X64["sysroot_linux-64=2.17"]
        MKL_X64["mkl=2024.2.2"]
    end
    
    subgraph "ARM64 Build Tools"
        GXX_ARM["gxx_linux-aarch64=14.2"]
        SYSROOT_ARM["sysroot_linux-aarch64=2.17"]
        OPENBLAS_ARM["openblas=0.3.29"]
    end
    
    subgraph "GPU-Specific Tools"
        GXX_GPU["gxx_linux-64=12.4"]
        CUDA_TOOLKIT["cuda-toolkit=12.6"]
        LIBCUVS["libcuvs=26.02"]
    end
    
    subgraph "Common Tools"
        CMAKE["cmake>=3.30.4"]
        SWIG["swig=4.0"]
        MAKE["make=4.2 or 4.4"]
    end
    
    CMAKE --> GXX_X64
    CMAKE --> GXX_ARM
    CMAKE --> GXX_GPU
    SWIG --> GXX_X64
    SWIG --> GXX_ARM
```

CPU packages use GCC 14.2 [.github/actions/build_cmake/action.yml:65](), while GPU packages use GCC 12.4 for CUDA 12.6 compatibility [.github/actions/build_cmake/action.yml:74](). The cuVS variant additionally depends on `libcuvs=26.02` from the rapidsai channel [conda/faiss-gpu-cuvs/meta.yaml:64]().

Sources: [conda/conda_build_config.yaml:1-7](), [conda/faiss/meta.yaml:38-73](), [conda/faiss-gpu/meta.yaml:51-69](), [conda/faiss-gpu-cuvs/meta.yaml:44-76](), [.github/actions/build_cmake/action.yml:55-83]()

## Build Process Flow

The conda build process orchestrates CMake configuration, C++ compilation, SWIG binding generation, and Python package assembly through platform-specific shell scripts.

### libfaiss Build (C++ Library)

The `build-lib.sh` script performs the core compilation. It targets multiple optimization levels simultaneously (e.g., `avx512`) to support runtime dispatch [conda/faiss/build-lib.sh:15]().

**libfaiss Build Data Flow**
```mermaid
graph LR
    subgraph "build-lib.sh Execution"
        CMAKE_CONFIG["cmake configuration<br/>-DFAISS_ENABLE_GPU=OFF<br/>-DFAISS_OPT_LEVEL=avx512<br/>-DFAISS_ENABLE_PYTHON=OFF"]
        MAKE_BUILD["make -j$(nproc)<br/>Targets: faiss, faiss_avx2, faiss_avx512"]
        INSTALL["cmake --install<br/>Copy to $PREFIX and _libfaiss_stage/"]
    end
    
    subgraph "Output Artifacts"
        LIB_BASE["libfaiss.so"]
        LIB_AVX2["libfaiss_avx2.so"]
        LIB_AVX512["libfaiss_avx512.so"]
    end
    
    CMAKE_CONFIG --> MAKE_BUILD
    MAKE_BUILD --> LIB_BASE
    MAKE_BUILD --> LIB_AVX2
    MAKE_BUILD --> LIB_AVX512
    LIB_BASE --> INSTALL
    LIB_AVX2 --> INSTALL
    LIB_AVX512 --> INSTALL
```

For GPU packages, `build-lib.sh` sets `FAISS_ENABLE_GPU=ON` [conda/faiss-gpu/build-lib.sh:22]() and passes `CUDA_ARCHS` to CMake [conda/faiss-gpu/build-lib.sh:24]().

### Python Package Build (SWIG Bindings)

The `build-pkg.sh` script runs after `libfaiss` is built and staged in `_libfaiss_stage/` [conda/faiss/build-pkg.sh:12]():

1. **SWIG Generation**: Invokes SWIG 4.0 to generate Python wrapper code.
2. **Python Extension**: Compiles `swigfaiss`, `swigfaiss_avx2`, and `swigfaiss_avx512` extension modules [conda/faiss/build-pkg.sh:19]().
3. **Package Assembly**: Installs Python files using `setup.py` [conda/faiss/build-pkg.sh:23]().

Sources: [conda/faiss/build-lib.sh:11-25](), [conda/faiss/build-pkg.sh:11-23](), [conda/faiss-gpu/build-lib.sh:17-33](), [conda/faiss-gpu/build-pkg.sh:11-24]()

## Package Dependencies and Runtime Requirements

The conda recipes specify three dependency stages: `build`, `host`, and `run`.

### CPU Package Dependencies (faiss-cpu)

**libfaiss output:**
- **Build**: `cmake >=3.24.0`, `make`, `compiler(cxx)`, `sysroot_linux-64 =2.17` [conda/faiss/meta.yaml:38-46]().
- **Host/Run**: `python`, `mkl >=2024.2.2` (x86_64) or `openblas =0.3.32` (ARM64) [conda/faiss/meta.yaml:60-87]().

**faiss-cpu output (Python package):**
- **Build**: `swig =4.0`, `_openmp_mutex =4.5=2_kmp_llvm` [conda/faiss/meta.yaml:110-114]().
- **Host/Run**: `python`, `numpy >=2.0,<3.0`, `packaging`, and an exact pin to the `libfaiss` subpackage [conda/faiss/meta.yaml:125-154]().

### GPU Package Dependencies (faiss-gpu, faiss-gpu-cuvs)

GPU packages add CUDA runtime dependencies. The build string includes the CUDA version: `cuda{{ cudatoolkit }}` [conda/faiss-gpu/meta.yaml:44]().

**cuVS Specific Requirements:**
- **Host**: `libcuvs =26.02`, `cuda-version >=13.2,<13.3` [conda/faiss-gpu-cuvs/meta.yaml:64-65]().
- **Run**: `libcuvs =26.02`, `libnvjitlink`, `cuda-cudart` [conda/faiss-gpu-cuvs/meta.yaml:71-75]().

Sources: [conda/faiss/meta.yaml:37-154](), [conda/faiss-gpu/meta.yaml:50-109](), [conda/faiss-gpu-cuvs/meta.yaml:43-116]()

## Testing and Validation

Each package output includes a `test:` section that runs during the conda build process.

### libfaiss Library Tests
The C++ library tests verify file presence and correct linkage:
- `test -f $PREFIX/lib/libfaiss$SHLIB_EXT` [conda/faiss/meta.yaml:92]()
- `test -f $PREFIX/lib/libfaiss_avx2$SHLIB_EXT` (x86_64) [conda/faiss/meta.yaml:93]()
- `conda inspect linkages` to verify dynamic library dependencies [conda/faiss/meta.yaml:94]().

### Python Package Tests
Python tests use `unittest` discovery with `faulthandler` enabled to capture segmentation faults [conda/faiss/meta.yaml:169]().

**Test execution flow:**
- Core tests: `python -m unittest discover -s tests/ -p "test_*"` [conda/faiss/meta.yaml:169]().
- PyTorch integration: `python -m unittest discover -s tests/ -p "torch_*"` [conda/faiss/meta.yaml:170]().
- CPU Dispatch: `sh test_cpu_dispatch.sh` (Linux64 only) [conda/faiss/meta.yaml:171]().

For GPU packages, the `common_faiss_tests.py` is copied to the GPU test directory before running GPU-specific unit tests [conda/faiss-gpu/meta.yaml:123-124]().

Sources: [conda/faiss/meta.yaml:89-175](), [conda/faiss-gpu/meta.yaml:70-133](), [conda/faiss-gpu-cuvs/meta.yaml:77-140]()

## Distribution Workflows

The GitHub Action [.github/actions/build_conda/action.yml]() automates the building and uploading of packages.

- **CPU Builds**: Triggered when no `cuda` input is provided [build_conda/action.yml:61]().
- **GPU Builds**: Triggered with `cuda` input, uses `faiss-gpu` recipe [build_conda/action.yml:77]().
- **cuVS Builds**: Triggered with both `cuda` and `cuvs` inputs [build_conda/action.yml:95]().
- **Uploads**: If a `label` is provided (e.g., `nightly`), the `anaconda-client` is used to upload the resulting `.tar.bz2` or `.conda` files to the `pytorch` user on Anaconda Cloud [build_conda/action.yml:55-56]().

Sources: [.github/actions/build_conda/action.yml:1-112]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/build_cmake/action.yml](.github/actions/build_cmake/action.yml)
- [.github/actions/build_conda/action.yml](.github/actions/build_conda/action.yml)
- [.github/workflows/autoclose.yml](.github/workflows/autoclose.yml)
- [.github/workflows/build-pull-request.yml](.github/workflows/build-pull-request.yml)
- [.github/workflows/build-release.yml](.github/workflows/build-release.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/publish-docs.yml](.github/workflows/publish-docs.yml)
- [.github/workflows/retry_build.yml](.github/workflows/retry_build.yml)
- [.github/workflows/update-doxygen.yml](.github/workflows/update-doxygen.yml)
- [.gitignore](.gitignore)
- [Doxyfile](Doxyfile)
- [cmake/link_to_faiss_lib.cmake](cmake/link_to_faiss_lib.cmake)
- [conda/conda_build_config.yaml](conda/conda_build_config.yaml)
- [conda/faiss-gpu-cuvs/meta.yaml](conda/faiss-gpu-cuvs/meta.yaml)
- [conda/faiss-gpu/meta.yaml](conda/faiss-gpu/meta.yaml)
- [conda/faiss/meta.yaml](conda/faiss/meta.yaml)
- [faiss/python/loader.py](faiss/python/loader.py)

</details>



The CI/CD pipeline automates the building, testing, and distribution of Faiss packages across multiple platforms and configurations. It uses GitHub Actions workflows to orchestrate C++ compilation, Python binding generation, package creation, and deployment to Conda channels. For information about the CMake build system itself, see [Building from Source](2.2). For details on the conda package structure, see [Conda Packaging System](2.3).

## Overview

The CI/CD system implements three primary workflows:

1.  **Pull Request Validation** - Runs on every PR to verify code changes.
2.  **Nightly Builds** - Scheduled daily builds uploaded to `pytorch/label/nightly`.
3.  **Release Builds** - Triggered on version tags, uploaded to `pytorch` channel.

All workflows use two reusable composite actions (`build_cmake` and `build_conda`) to ensure consistent build procedures across different trigger types and platforms.

**Sources:** [.github/workflows/build.yml:1-18](), [.github/actions/build_cmake/action.yml:1-32](), [.github/actions/build_conda/action.yml:1-16]()

## Workflow Orchestration

The following diagram illustrates how GitHub events trigger specific workflows and how those workflows utilize reusable actions to perform builds.

**CI/CD Workflow Hierarchy**

```mermaid
graph TB
    subgraph "Trigger Events"
        PR["Pull Request<br/>branches: main"]
        TAG["Tag Push<br/>refs/tags/v*"]
        CRON["Scheduled Cron<br/>10 6 * * *"]
        MANUAL["workflow_dispatch"]
    end
    
    subgraph "Top-Level Workflows"
        BUILD["build.yml<br/>Orchestrator"]
        NIGHTLY["nightly.yml<br/>Nightly Jobs"]
        RELEASE["build-release.yml<br/>Release Jobs"]
        RETRY["retry_build.yml<br/>Auto-retry"]
    end
    
    subgraph "Job Logic"
        BUILD_PR["build-pull-request.yml<br/>Validation only"]
        BUILD_REL["build-release.yml<br/>With Anaconda upload"]
    end
    
    subgraph "Reusable Actions"
        CMAKE_ACT["build_cmake action<br/>C++ build + test"]
        CONDA_ACT["build_conda action<br/>Package + upload"]
    end
    
    PR --> BUILD
    TAG --> BUILD
    CRON --> NIGHTLY
    MANUAL --> BUILD
    
    BUILD --> BUILD_PR
    BUILD --> BUILD_REL
    NIGHTLY --> CONDA_ACT
    RELEASE --> CONDA_ACT
    BUILD_PR --> CMAKE_ACT
    BUILD_REL --> CONDA_ACT
    
    NIGHTLY -.auto-retry.-> RETRY
```

**Workflow Trigger Logic:**
*   [.github/workflows/build.yml:2-9]() defines triggers: `workflow_dispatch`, `pull_request` on `main`, and `push` on tags matching `v*`.
*   [.github/workflows/build.yml:11-17]() conditionally invokes `build-pull-request.yml` or `build-release.yml` based on event type.
*   [.github/workflows/nightly.yml:2-4]() runs on a cron schedule at 06:10 UTC daily.

**Sources:** [.github/workflows/build.yml:1-18](), [.github/workflows/nightly.yml:1-8](), [.github/workflows/build-release.yml:1-9]()

## Package Build Matrix

The pipeline produces three package variants across multiple platforms. The build matrix is defined by the interaction between workflow files and the `meta.yaml` files in the `conda/` directory.

| Package Name | Platforms | GPU Support | CUDA Version | cuVS Integration | Build Script |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `faiss-cpu` | Linux x86_64, Linux ARM64, Windows x86_64, macOS ARM64 | No | N/A | No | [conda/faiss/meta.yaml]() |
| `faiss-gpu` | Linux x86_64 | Yes | 12.6 | No | [conda/faiss-gpu/meta.yaml]() |
| `faiss-gpu-cuvs` | Linux x86_64 | Yes | 12.9 | Yes | [conda/faiss-gpu-cuvs/meta.yaml]() |

**Python Version Support:**
*   [conda/conda_build_config.yaml:1-4]() specifies Python 3.12, 3.13, and 3.14.

**CUDA Architecture Targets:**
*   [.github/workflows/nightly.yml:27]() sets `CUDA_ARCHS: "70-real;72-real;75-real;80;86-real"` for standard GPU nightlies.
*   [.github/workflows/build-release.yml:29]() sets the same `CUDA_ARCHS` for release packages.

**Sources:** [conda/faiss/meta.yaml:1-176](), [conda/faiss-gpu/meta.yaml:1-134](), [conda/faiss-gpu-cuvs/meta.yaml:1-141](), [conda/conda_build_config.yaml:1-7]()

## Nightly Build Jobs

Nightly builds are essential for catching regressions and providing developers with the latest features.

**Nightly Execution Flow**

```mermaid
graph TB
    subgraph "Nightly Jobs - Daily 06:10 UTC"
        N1["linux-x86_64-nightly<br/>Runner: 4-core-ubuntu<br/>Package: faiss-cpu"]
        N2["linux-x86_64-GPU-CUDA-12-6-nightly<br/>Runner: 4-core-ubuntu-gpu-t4<br/>Package: faiss-gpu"]
        N4["windows-x86_64-nightly<br/>Runner: windows-2022<br/>Package: faiss-cpu"]
        N5["osx-arm64-nightly<br/>Runner: macos-14<br/>Package: faiss-cpu"]
        N6["linux-arm64-nightly<br/>Runner: 2-core-ubuntu-arm<br/>Package: faiss-cpu"]
        RETRY_CHECK["auto-retry job<br/>Monitors run status"]
    end
    
    subgraph "Upload Destination"
        NIGHTLY_LABEL["pytorch/label/nightly<br/>Anaconda channel"]
    end
    
    N1 --> NIGHTLY_LABEL
    N2 --> NIGHTLY_LABEL
    N4 --> NIGHTLY_LABEL
    N5 --> NIGHTLY_LABEL
    N6 --> NIGHTLY_LABEL
    
    N1 -.failure.-> RETRY_CHECK
    N2 -.failure.-> RETRY_CHECK
    N4 -.failure.-> RETRY_CHECK
    N5 -.failure.-> RETRY_CHECK
    N6 -.failure.-> RETRY_CHECK
    
    RETRY_CHECK -.triggers.-> RETRY_WF["retry_build.yml<br/>Reruns failed jobs"]
```

**Auto-Retry Mechanism:**
*   [.github/workflows/nightly.yml:101-113]() defines an `auto-retry` job that triggers `retry_build.yml` if the workflow fails on the first attempt (when `run_attempt < 2`).

**Sources:** [.github/workflows/nightly.yml:9-114](), [.github/workflows/retry_build.yml:1-34]()

## build_cmake Composite Action

The `build_cmake` action compiles Faiss from source and runs the full test suite. It is the primary tool for Pull Request validation.

**C++ and Python Build Logic**

```mermaid
graph TB
    subgraph "Environment Setup"
        CONDA["Setup miniconda<br/>Python 3.12"]
        DEPS_X64["Install X64 deps<br/>mkl=2024.2.2, gxx_linux-64=14.2"]
        DEPS_ARM["Install ARM64 deps<br/>openblas=0.3.29, gxx_linux-aarch64=14.2"]
        DEPS_CUDA["Install CUDA 12.6<br/>cuda-libraries-dev, cuda-nvcc"]
        DEPS_CUVS["Install cuVS deps<br/>libcuvs=26.02, cuda-toolkit=12.9"]
        DEPS_ROCM["Install ROCm 6.2<br/>rocm-dev, rocm-libs"]
    end
    
    subgraph "Compilation"
        CMAKE["cmake -B build<br/>FAISS_ENABLE_GPU<br/>FAISS_OPT_LEVEL<br/>FAISS_ENABLE_CUVS"]
        MAKE["make -j$(nproc)"]
    end
    
    subgraph "Validation"
        CPP_TEST["make -C build test<br/>GTest XML output"]
        CPP_BENCH["Perf benchmarks<br/>bench* executables"]
        PY_TEST["pytest tests/<br/>pytest faiss/gpu/test/"]
    end
    
    CONDA --> DEPS_X64
    CONDA --> DEPS_ARM
    DEPS_X64 --> DEPS_CUDA
    DEPS_X64 --> DEPS_CUVS
    DEPS_X64 --> DEPS_ROCM
    
    DEPS_CUDA --> CMAKE
    DEPS_CUVS --> CMAKE
    DEPS_ROCM --> CMAKE
    DEPS_ARM --> CMAKE
    
    CMAKE --> MAKE
    MAKE --> CPP_TEST
    CPP_TEST --> CPP_BENCH
    CPP_BENCH --> PY_TEST
```

**Key Build Configuration:**
*   [.github/actions/build_cmake/action.yml:148-161]() configures CMake with flags:
    *   `FAISS_ENABLE_GPU=${{ inputs.gpu }}`
    *   `FAISS_ENABLE_CUVS=${{ inputs.cuvs }}`
    *   `FAISS_ENABLE_ROCM=${{ inputs.rocm }}`
    *   `FAISS_OPT_LEVEL=${{ inputs.opt_level }}`
    *   `BLA_VENDOR` is set to `Intel10_64_dyn` for X64 platforms to use MKL [.github/actions/build_cmake/action.yml:159]().

**Dependency Management:**
*   **X86_64:** Installs `mkl=2024.2.2` and `mkl-devel=2024.2.2` [.github/actions/build_cmake/action.yml:66]().
*   **ARM64:** Installs `openblas=0.3.29` and `gxx_linux-aarch64=14.2` [.github/actions/build_cmake/action.yml:59]().
*   **GPU:** Installs CUDA 12.6 libraries and `gxx_linux-64=12.4` [.github/actions/build_cmake/action.yml:74]().
*   **cuVS:** Installs `libcuvs=26.02` and `cuda-toolkit=12.9` [.github/actions/build_cmake/action.yml:77]().
*   **ROCm:** Downloads and installs ROCm 6.2 repositories and packages [.github/actions/build_cmake/action.yml:107-120]().

**Sources:** [.github/actions/build_cmake/action.yml:1-213]()

## build_conda Composite Action

The `build_conda` action handles the creation of Conda packages using `conda-build` and manages the upload to Anaconda Cloud.

**Package Generation Logic**

```mermaid
graph TB
    subgraph "Tools"
        C_BUILD["conda-build=25.3.1"]
        LIEF["liblief=0.14.1"]
        CLIENT["anaconda-client"]
    end

    subgraph "Conda Build Commands"
        B_CPU["conda build faiss<br/>--python 3.12"]
        B_GPU["conda build faiss-gpu<br/>--variants cudatoolkit"]
        B_CUVS["conda build faiss-gpu-cuvs<br/>--variants cudatoolkit"]
    end

    subgraph "Upload Logic"
        UL["anaconda_upload yes"]
        LBL["--label nightly/main"]
    end

    C_BUILD --> B_CPU
    C_BUILD --> B_GPU
    C_BUILD --> B_CUVS
    
    B_CPU --> UL
    B_GPU --> UL
    B_CUVS --> UL
    UL --> LBL
```

**Implementation Details:**
*   [.github/actions/build_conda/action.yml:46-47]() installs specific versions of `conda`, `conda-build`, and `liblief`.
*   [.github/actions/build_conda/action.yml:61-76]() handles CPU builds with and without anaconda uploads.
*   [.github/actions/build_conda/action.yml:77-94]() handles GPU builds using the `cudatoolkit` variant.
*   [.github/actions/build_conda/action.yml:95-112]() handles GPU builds with cuVS support.

**Sources:** [.github/actions/build_conda/action.yml:1-118]()

## Package Metadata Structure

The Conda recipes in `conda/` define how the library and its Python bindings are partitioned.

### libfaiss Output
This output contains the compiled C++ shared libraries.

*   **Versioning:** Version is derived from git tags using `GIT_DESCRIBE_TAG` [.conda/faiss/meta.yaml:6]().
*   **Optimization Variants:** The build script produces different library files (e.g., `libfaiss.so`, `libfaiss_avx2.so`) which are verified in the test section [.conda/faiss/meta.yaml:92-93]().
*   **SVS Support:** `libsvs-runtime =0.2.0` is a requirement for x86_64 Linux builds [.conda/faiss/meta.yaml:63]().

### faiss-cpu / faiss-gpu / faiss-gpu-cuvs Output
This output contains the Python bindings and the `faiss` Python package.

*   **SWIG Requirement:** `swig =4.0` is required at build time to generate the C++ to Python interface [.conda/faiss/meta.yaml:110]().
*   **Runtime Loader:** The `faiss/python/loader.py` script dynamically selects the best optimized library (AVX512, AVX2, SVE) at runtime by checking `supported_instruction_sets()` [faiss/python/loader.py:15-85]().
*   **PyTorch Integration:** CPU packages require `pytorch-cpu >=2.7` for testing [.conda/faiss/meta.yaml:159](), while GPU packages require `pytorch-gpu >=2.7` [.conda/faiss-gpu/meta.yaml:116]().

**Sources:** [conda/faiss/meta.yaml:1-176](), [conda/faiss-gpu/meta.yaml:1-134](), [faiss/python/loader.py:1-159]()

## Test Artifact Collection

The `build_cmake` action collects and uploads test results for every CI run.

*   **JUnit XML:** C++ tests generate XML via `GTEST_OUTPUT` [.github/actions/build_cmake/action.yml:167]().
*   **Pytest XML:** Python tests generate XML using `--junitxml` [.github/actions/build_cmake/action.yml:183]().
*   **Artifact Naming:** Artifacts are named based on the build configuration (arch, opt_level, gpu, etc.) to prevent collisions [.github/actions/build_cmake/action.yml:206]().

**Sources:** [.github/actions/build_cmake/action.yml:163-207]()

---

# Page: Core Architecture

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

# Page: Index Base Classes and Hierarchy

# Index Base Classes and Hierarchy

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



This page provides a deep dive into the `faiss::Index` abstract base class and the core type hierarchy that forms the backbone of the Faiss library. It covers the fundamental abstractions for distance computation, vector storage, and the relationships between exact, quantized, and partitioned index types.

## The Index Abstract Base Class

The `faiss::Index` class is the root of the floating-point index hierarchy. It defines the universal interface for all vector search operations. Vectors in Faiss are consistently represented as `float*` arrays, even if the internal storage uses compression or alternative numeric types.

### Core Attributes and State
The base class maintains essential metadata about the vector space and the current state of the index:
- `d`: The dimensionality of the input vectors [faiss/Index.h:105]().
- `ntotal`: The total number of vectors currently stored in the index [faiss/Index.h:106]().
- `metric_type`: The distance metric used (e.g., `METRIC_L2`, `METRIC_INNER_PRODUCT`) [faiss/Index.h:114]().
- `is_trained`: A boolean flag indicating if the index requires training or if training is complete [faiss/Index.h:111]().

### Primary Interface Methods
- `train(n, x)`: Learns parameters (like centroids or codebooks) from a representative dataset [faiss/Index.h:132]().
- `add(n, x)`: Inserts vectors into the index. This is an abstract method implemented by subclasses [faiss/Index.h:164]().
- `search(n, x, k, distances, labels)`: Performs k-nearest neighbor search [faiss/Index.h:207]().
- `reconstruct(key, recons)`: Retrieves the original (or approximate) vector for a given ID [faiss/Index.cpp:61]().

**Index Interface and Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Application"]
        Query["Query Vectors"]
        DB["Database Vectors"]
    end

    subgraph "Code Entity Space (faiss::Index)"
        IndexClass["Index (Abstract Base)"]
        AddMethod["add(idx_t n, const float* x)"]
        SearchMethod["search(idx_t n, const float* x, idx_t k, ...)"]
        TrainMethod["train(idx_t n, const float* x)"]
    end

    User -->|Provides| Query
    User -->|Provides| DB
    Query --> SearchMethod
    DB --> AddMethod
    DB --> TrainMethod
    
    AddMethod -->|Updates| ntotal["ntotal (idx_t)"]
    SearchMethod -->|Returns| Results["distances (float*), labels (idx_t*)"]
```
Sources: [faiss/Index.h:101-213](), [faiss/Index.cpp:21-113]()

---

## IndexFlat and IndexFlatCodes

`IndexFlat` is the simplest index type, performing exhaustive brute-force search. It inherits from `IndexFlatCodes`, which introduces an abstraction for indexes that store vectors as fixed-size "codes".

### IndexFlatCodes
`IndexFlatCodes` serves as a base for indexes where each vector is represented by a byte array of size `code_size` [faiss/IndexFlatCodes.h:26]().
- `codes`: A `std::vector<uint8_t>` that stores the concatenated codes for all vectors [faiss/IndexFlatCodes.h:29]().
- `sa_encode` / `sa_decode`: Methods for converting between raw floats and the internal code representation [faiss/IndexFlatCodes.cpp:76-83]().

### IndexFlat Implementation
In `IndexFlat`, the "code" is simply the raw `float` array. Therefore, `code_size` is exactly `sizeof(float) * d` [faiss/IndexFlat.cpp:26-27]().
- **Search**: Dispatches to highly optimized kernels like `knn_L2sqr` or `knn_inner_product` [faiss/IndexFlat.cpp:40-45]().
- **Memory Layout**: Vectors are stored contiguously in the `codes` vector, accessible via `get_xb()` [faiss/IndexFlat.h:59-64]().

**Flat Index Hierarchy**
```mermaid
graph TD
    Index["faiss::Index"] --> IndexFlatCodes["faiss::IndexFlatCodes"]
    IndexFlatCodes --> IndexFlat["faiss::IndexFlat"]
    IndexFlat --> IndexFlatL2["faiss::IndexFlatL2"]
    IndexFlat --> IndexFlatIP["faiss::IndexFlatIP"]
    IndexFlat --> IndexFlatPanorama["faiss::IndexFlatPanorama"]
```
Sources: [faiss/IndexFlat.h:21-201](), [faiss/IndexFlatCodes.h:21-52]()

---

## The DistanceComputer Abstraction

`DistanceComputer` is a critical abstraction that decouples the search algorithm (e.g., HNSW or IVF scanning) from the underlying vector storage and distance metric [faiss/impl/DistanceComputer.h:25]().

### Key Responsibilities
- **Stateful Query**: `set_query(x)` caches a query vector to optimize subsequent distance calculations [faiss/impl/DistanceComputer.h:28]().
- **Random Access**: `operator()(i)` computes the distance between the query and the $i$-th vector in the index [faiss/impl/DistanceComputer.h:31]().
- **Batching**: `distances_batch_4` allows computing four distances simultaneously, enabling SIMD optimizations [faiss/impl/DistanceComputer.h:36-54]().

### Specialized Variants
- **FlatCodesDistanceComputer**: Optimized for data stored in the `IndexFlatCodes` layout [faiss/impl/DistanceComputer.h:112]().
- **GenericDistanceComputer**: A fallback that uses `reconstruct()` to get vectors before computing distances [faiss/Index.cpp:167-193]().

**Distance Computation Pipeline**
```mermaid
graph LR
    subgraph "Search Logic"
        HNSW["IndexHNSW"]
        IVF["IndexIVF"]
    end

    subgraph "Abstraction Layer"
        DC["DistanceComputer"]
        Batch4["distances_batch_4"]
    end

    subgraph "Implementation (IndexFlat.cpp)"
        FlatL2["FlatL2Dis"]
        FlatIP["FlatIPDis"]
        SIMD["fvec_L2sqr_batch_4<SL>"]
    end

    HNSW --> DC
    IVF --> DC
    DC --> Batch4
    Batch4 --> FlatL2
    FlatL2 --> SIMD
```
Sources: [faiss/impl/DistanceComputer.h:25-200](), [faiss/IndexFlat.cpp:103-220]()

---

## Summary of Core Types

| Class | Role | Storage Representation |
| :--- | :--- | :--- |
| `Index` | Abstract Base | N/A |
| `IndexFlatCodes` | Base for Coded Storage | `std::vector<uint8_t> codes` |
| `IndexFlat` | Brute Force Search | Raw `float32` |
| `IndexFlatL2` | L2 Brute Force | Raw `float32` (optimized) |
| `IndexFlatIP` | Inner Product Brute Force | Raw `float32` (optimized) |
| `DistanceComputer` | Distance Computation Engine | Stateful query context |

Sources: [faiss/Index.h:101](), [faiss/IndexFlat.h:21](), [faiss/IndexFlatCodes.h:21](), [faiss/impl/DistanceComputer.h:25]()

---

# Page: Distance Computation Pipeline

# Distance Computation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [faiss/MetricType.h](faiss/MetricType.h)
- [faiss/impl/ProductQuantizer.cpp](faiss/impl/ProductQuantizer.cpp)
- [faiss/impl/platform_macros.h](faiss/impl/platform_macros.h)
- [faiss/invlists/DirectMap.h](faiss/invlists/DirectMap.h)
- [faiss/utils/distances.cpp](faiss/utils/distances.cpp)
- [faiss/utils/distances.h](faiss/utils/distances.h)
- [faiss/utils/distances_fused/avx512.cpp](faiss/utils/distances_fused/avx512.cpp)
- [faiss/utils/distances_fused/distances_fused.cpp](faiss/utils/distances_fused/distances_fused.cpp)
- [faiss/utils/distances_fused/distances_fused.h](faiss/utils/distances_fused/distances_fused.h)
- [faiss/utils/distances_fused/simdlib_based.cpp](faiss/utils/distances_fused/simdlib_based.cpp)
- [faiss/utils/distances_fused/simdlib_based_neon.cpp](faiss/utils/distances_fused/simdlib_based_neon.cpp)
- [faiss/utils/distances_fused/simdlib_kernel-inl.h](faiss/utils/distances_fused/simdlib_kernel-inl.h)
- [faiss/utils/distances_simd.cpp](faiss/utils/distances_simd.cpp)
- [faiss/utils/extra_distances.cpp](faiss/utils/extra_distances.cpp)
- [faiss/utils/extra_distances.h](faiss/utils/extra_distances.h)
- [tests/test_extra_distances.py](tests/test_extra_distances.py)

</details>



## Overview

The distance computation pipeline is the core computational engine of Faiss, transforming high-level search requests into optimized low-level distance calculations. The pipeline consists of multiple layers:

1.  **High-level entry points** - `knn_L2sqr()`, `knn_inner_product()`, `range_search_L2sqr()`, `exhaustive_*` functions.
2.  **Dispatch logic** - Smart routing between BLAS and SIMD implementations based on problem size.
3.  **SIMD kernels** - Architecture-specific implementations (AVX512, AVX2, NEON, SVE) found in `distances_simd.cpp` and `distances_dispatch.h`.
4.  **BLAS backend** - Highly optimized matrix multiplication via `sgemm_` with distance correction.
5.  **Quantization integration** - Asymmetric distance computation with precomputed tables.

### Data Flow and Entity Mapping

The following diagram maps high-level concepts to the specific C++ entities that implement them.

```mermaid
graph TB
    subgraph "Public API Layer (distances.h / distances.cpp)"
        KNN_L2["knn_L2sqr()"]
        KNN_IP["knn_inner_product()"]
        PAIRWISE["pairwise_L2sqr()"]
    end
    
    subgraph "Dispatch Layer (distances_dispatch.h)"
        DISPATCH_L2["fvec_L2sqr_dispatch()"]
        DISPATCH_IP["fvec_inner_product_dispatch()"]
        WITH_SIMD["with_simd_level&lt;SL&gt;()"]
    end
    
    subgraph "Kernel Layer (distances_simd.cpp)"
        SIMD_NONE["fvec_L2sqr&lt;SIMDLevel::NONE&gt;"]
        SIMD_AVX2["fvec_L2sqr&lt;SIMDLevel::AVX2&gt;"]
        SIMD_AVX512["fvec_L2sqr&lt;SIMDLevel::AVX512&gt;"]
    end

    subgraph "BLAS Backend (distances.cpp)"
        SGEMM["sgemm_"]
        EXH_BLAS["exhaustive_L2sqr_blas()"]
    end

    KNN_L2 --> DISPATCH_L2
    KNN_IP --> DISPATCH_IP
    DISPATCH_L2 --> WITH_SIMD
    WITH_SIMD --> SIMD_NONE
    WITH_SIMD --> SIMD_AVX2
    WITH_SIMD --> SIMD_AVX512
    
    PAIRWISE --> EXH_BLAS
    EXH_BLAS --> SGEMM
```
Sources: [faiss/utils/distances.h:28-40](), [faiss/utils/distances.cpp:58-78](), [faiss/utils/distances_simd.cpp:33-103](), [faiss/utils/distances.cpp:29-51]()

## Supported Distance Metrics

Faiss supports multiple distance metrics defined in the `MetricType` enumeration [faiss/MetricType.h:29-49]():

### Primary Metrics
The most commonly used metrics with hand-optimized SIMD implementations:

| Metric | Symbol | Description | Implementation |
| :--- | :--- | :--- | :--- |
| L2 | `METRIC_L2` | Squared Euclidean distance | [faiss/utils/distances_simd.cpp:93-103]() |
| Inner Product | `METRIC_INNER_PRODUCT` | Cosine similarity / dot product | [faiss/utils/distances_simd.cpp:69-90]() |

### Extended Metrics
Additional metrics implemented via a template dispatch system in `extra_distances.cpp` [faiss/utils/extra_distances.cpp:27-146]():

| Metric | Symbol | Use Case |
| :--- | :--- | :--- |
| L1 | `METRIC_L1` | Manhattan distance |
| L-infinity | `METRIC_Linf` | Maximum absolute difference |
| Lp | `METRIC_Lp` | General Lp norm (uses `metric_arg`) |
| Jaccard | `METRIC_Jaccard` | Set similarity for positive vectors |
| Gower | `METRIC_GOWER` | Mixed numeric/categorical distance |

These metrics use the `VectorDistance` pattern [faiss/utils/extra_distances.h:111-128]() and are dispatched via `with_metric_type` [faiss/utils/extra_distances.h:71-101]().

Sources: [faiss/MetricType.h:29-49](), [faiss/utils/extra_distances.cpp:87-100](), [faiss/utils/extra_distances.h:71-101]()

## SIMD Distance Kernels

The sequential path uses hand-optimized SIMD kernels. These kernels provide the fastest distance computation for small to medium batch sizes.

### Implementation Levels
Faiss implements these kernels for different SIMD levels [faiss/utils/distances_simd.cpp:17-27]():
*   **SIMDLevel::NONE**: Standard C++ loops, often used as a fallback [faiss/utils/distances_simd.cpp:33-43]().
*   **SIMDLevel::AVX2**: 256-bit vector registers (8 floats) [faiss/utils/distances_fused/simdlib_based.cpp:10-15]().
*   **SIMDLevel::AVX512**: 512-bit vector registers (16 floats) [faiss/utils/distances_fused/avx512.cpp:12-16]().

### Specialized Kernels
For performance-critical paths, Faiss uses specialized batch functions:
*   `fvec_inner_product_batch_4`: Computes 4 inner products simultaneously against one query [faiss/utils/distances.h:54-64]().
*   `fvec_L2sqr_batch_4`: Computes 4 L2 distances simultaneously [faiss/utils/distances.h:81-91]().
*   `fvec_L2sqr_ny_transposed`: Optimized for cases where database vectors are stored in a transposed layout [faiss/utils/distances_simd.cpp:46-67]().

Sources: [faiss/utils/distances_simd.cpp:33-67](), [faiss/utils/distances.h:54-104](), [faiss/utils/distances_fused/avx512.cpp:65-73]()

## BLAS Integration and Dispatch

Faiss automatically chooses between SIMD kernels and BLAS based on the problem size.

### The Dispatch Threshold
The decision is governed by `distance_compute_blas_threshold`. For large batches of queries (`nx`) and database vectors (`ny`), Faiss uses `sgemm_` (Single-precision General Matrix Multiply) [faiss/utils/distances.cpp:37-51]().

### BLAS Distance Computation Pattern
For `METRIC_L2`, Faiss uses the mathematical identity:
$$\|x - y\|^2 = \|x\|^2 + \|y\|^2 - 2 \langle x, y \rangle$$

1.  **Inner Products**: Computed via `sgemm_` for the entire block.
2.  **Norms**: Precomputed using `fvec_norms_L2sqr` [faiss/utils/distances.cpp:213-224]().
3.  **Correction**: The inner product results are adjusted by adding query and database norms.

```mermaid
graph TD
    subgraph "BLAS Pipeline (distances.cpp)"
        IN["Input: x (nx*d), y (ny*d)"]
        NORM_X["fvec_norms_L2sqr(x)"]
        NORM_Y["fvec_norms_L2sqr(y)"]
        GEMM["sgemm_ (transposed y)"]
        COMBINE["dis[i,j] = nx[i] + ny[j] - 2*gemm[i,j]"]
    end
    IN --> NORM_X
    IN --> NORM_Y
    IN --> GEMM
    NORM_X --> COMBINE
    NORM_Y --> COMBINE
    GEMM --> COMBINE
```
Sources: [faiss/utils/distances.cpp:37-51](), [faiss/utils/distances.cpp:213-224](), [faiss/utils/distances_simd.cpp:65-66]()

## Fused Kernels

In certain scenarios, Faiss uses "fused" kernels that combine distance computation with result handling (e.g., finding the minimum distance) to avoid large intermediate buffers.

*   **`exhaustive_L2sqr_fused_cmax`**: Dispatches to SIMD-specific fused kernels [faiss/utils/distances_fused/distances_fused.cpp:27-45]().
*   **AVX512 Fused**: Uses 512-bit registers to maintain `min_distances` and `min_indices` in-register during the distance loop [faiss/utils/distances_fused/avx512.cpp:99-108]().
*   **AVX2 Fused**: Uses `simdlib` to dispatch based on dimensionality (DIM) [faiss/utils/distances_fused/simdlib_based.cpp:18-40]().

Sources: [faiss/utils/distances_fused/distances_fused.cpp:27-45](), [faiss/utils/distances_fused/avx512.cpp:99-108](), [faiss/utils/distances_fused/simdlib_based.cpp:50-67]()

## Quantization Integration

Quantized indexes (like `IndexPQ`) use the distance pipeline to compute distances in the compressed domain.

*   **PQ Distance Tables**: `compute_PQ_dis_tables_dsub2` computes lookup tables for Product Quantization [faiss/utils/distances.cpp:183-194]().
*   **PQ Search**: `compute_1_code` iterates through subquantizers, finding the nearest centroid for each sub-vector using SIMD-optimized distance functions [faiss/impl/ProductQuantizer.cpp:208-230]().

Sources: [faiss/utils/distances.cpp:183-194](), [faiss/impl/ProductQuantizer.cpp:208-230]()

## Performance Optimization Macros

Faiss uses platform-specific macros to ensure compilers generate the most efficient code:
*   **`FAISS_PRAGMA_IMPRECISE_FUNCTION_BEGIN`**: Enables "fast-math" optimizations for specific functions while keeping the rest of the library precise [faiss/impl/platform_macros.h:152-199]().
*   **`FAISS_ALWAYS_INLINE`**: Forces inlining of critical distance kernels [faiss/impl/platform_macros.h:108-138]().
*   **`ALIGNED(x)`**: Ensures vector data is aligned for SIMD loads [faiss/impl/platform_macros.h:37-130]().

Sources: [faiss/impl/platform_macros.h:152-199](), [faiss/impl/platform_macros.h:108-138]()

---

# Page: SIMD Optimizations

# SIMD Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [faiss/impl/pq_code_distance/pq_code_distance-avx2.cpp](faiss/impl/pq_code_distance/pq_code_distance-avx2.cpp)
- [faiss/impl/pq_code_distance/pq_code_distance-avx512.cpp](faiss/impl/pq_code_distance/pq_code_distance-avx512.cpp)
- [faiss/impl/pq_code_distance/pq_code_distance-generic.cpp](faiss/impl/pq_code_distance/pq_code_distance-generic.cpp)
- [faiss/impl/pq_code_distance/pq_code_distance-inl.h](faiss/impl/pq_code_distance/pq_code_distance-inl.h)
- [faiss/impl/pq_code_distance/pq_code_distance-sve.cpp](faiss/impl/pq_code_distance/pq_code_distance-sve.cpp)
- [faiss/impl/simd_dispatch.h](faiss/impl/simd_dispatch.h)
- [faiss/impl/simdlib/simdlib_avx2.h](faiss/impl/simdlib/simdlib_avx2.h)
- [faiss/impl/simdlib/simdlib_avx512.h](faiss/impl/simdlib/simdlib_avx512.h)
- [faiss/impl/simdlib/simdlib_emulated.h](faiss/impl/simdlib/simdlib_emulated.h)
- [faiss/python/faiss_example_external_module.swig](faiss/python/faiss_example_external_module.swig)
- [faiss/utils/distances_dispatch.h](faiss/utils/distances_dispatch.h)
- [faiss/utils/partitioning.cpp](faiss/utils/partitioning.cpp)
- [faiss/utils/pq_code_distance.h](faiss/utils/pq_code_distance.h)
- [faiss/utils/quantize_lut.cpp](faiss/utils/quantize_lut.cpp)
- [faiss/utils/simd_impl/IVFFlatScanner-inl.h](faiss/utils/simd_impl/IVFFlatScanner-inl.h)
- [faiss/utils/simd_impl/distances_aarch64.cpp](faiss/utils/simd_impl/distances_aarch64.cpp)
- [faiss/utils/simd_impl/distances_arm_sve.cpp](faiss/utils/simd_impl/distances_arm_sve.cpp)
- [faiss/utils/simd_impl/distances_autovec-inl.h](faiss/utils/simd_impl/distances_autovec-inl.h)
- [faiss/utils/simd_impl/distances_avx2.cpp](faiss/utils/simd_impl/distances_avx2.cpp)
- [faiss/utils/simd_impl/distances_avx512.cpp](faiss/utils/simd_impl/distances_avx512.cpp)
- [faiss/utils/simd_impl/distances_simdlib256.h](faiss/utils/simd_impl/distances_simdlib256.h)
- [faiss/utils/simd_impl/distances_sse-inl.h](faiss/utils/simd_impl/distances_sse-inl.h)
- [faiss/utils/simd_levels.cpp](faiss/utils/simd_levels.cpp)
- [faiss/utils/simd_levels.h](faiss/utils/simd_levels.h)
- [tests/test_simd_levels.cpp](tests/test_simd_levels.cpp)
- [tests/test_simdlib.cpp](tests/test_simdlib.cpp)

</details>



## Purpose and Scope

This page documents Faiss's SIMD (Single Instruction, Multiple Data) optimizations that accelerate vector distance computations and quantization operations. SIMD instructions enable parallel processing of multiple data elements in a single CPU instruction, providing significant speedups (4-16x) over scalar code depending on the instruction set and data type.

Faiss implements a multi-layered SIMD strategy:
1.  **Architecture-Specific Kernels**: Hand-optimized C++ implementations for AVX2, AVX512, NEON, and SVE.
2.  **simdlib Abstraction**: A unified header-only library (`simdlib.h`) providing consistent vector types (e.g., `simd16uint16`) across platforms.
3.  **Dynamic Dispatch (DD)**: A runtime mechanism that detects CPU capabilities and selects the most performant implementation.
4.  **Template-Based Specialization**: Compile-time generation of optimized code for specific dimensions (e.g., D=1, 2, 4, 8).

For general distance computation architecture, see [3.2 Distance Computation Pipeline](). For quantization methods, see [3.4 Quantization Methods]().

## Instruction Set Support and Platform Macros

Faiss supports a wide range of SIMD instruction sets across x86-64 and ARM architectures. Support is managed via `faiss/impl/platform_macros.h` and `faiss/utils/simd_levels.h`.

### SIMD Levels and Hardware Mapping

| SIMDLevel | Instruction Set | Width (float32) | Hardware Examples |
| :--- | :--- | :--- | :--- |
| `AVX512_SPR` | AVX512 + BF16 + FP16 | 16 lanes | Intel Sapphire Rapids |
| `AVX512` | AVX-512 Foundation | 16 lanes | Intel Skylake-SP, Cascade Lake |
| `AVX2` | AVX2 + FMA | 8 lanes | Intel Haswell+, AMD Zen+ |
| `ARM_SVE` | Scalable Vector Extension | Variable | ARM Neoverse V1, Fujitsu A64FX |
| `ARM_NEON` | NEON (ASIMD) | 4 lanes | ARM Cortex-A, Apple Silicon |
| `NONE` | Scalar Fallback | 1 lane | Any architecture |

**Sources:** [faiss/utils/simd_levels.h:19-30](), [faiss/utils/simd_levels.h:91-102](), [faiss/impl/platform_macros.h:86-104]()

### Platform Detection Diagram

```mermaid
graph TB
    subgraph "Natural Language Space"
        CPU["Target CPU Hardware"]
        FLAGS["Compiler Flags"]
    end

    subgraph "Code Entity Space (platform_macros.h / simd_levels.h)"
        DETECTOR["SIMDConfig::auto_detect_simd_level()"]
        X86_MACRO["__x86_64__"]
        ARM_MACRO["__aarch64__"]
        
        LEVEL_AVX512["SIMDLevel::AVX512"]
        LEVEL_AVX2["SIMDLevel::AVX2"]
        LEVEL_SVE["SIMDLevel::ARM_SVE"]
        LEVEL_NEON["SIMDLevel::ARM_NEON"]
    end

    CPU --> DETECTOR
    DETECTOR --> X86_MACRO
    DETECTOR --> ARM_MACRO

    X86_MACRO -->|"CPUID (EAX=7)"| LEVEL_AVX512
    X86_MACRO -->|"CPUID (EBX bit 5)"| LEVEL_AVX2
    ARM_MACRO -->|"getauxval(AT_HWCAP)"| LEVEL_SVE
    ARM_MACRO -->|"Standard"| LEVEL_NEON
```

**Sources:** [faiss/utils/simd_levels.cpp:101-194](), [faiss/utils/simd_levels.cpp:23-54](), [faiss/impl/platform_macros.h:1-204]()

## Dynamic Dispatch Mechanism

Faiss uses a Dynamic Dispatch (DD) system to allow a single binary to run optimally on different CPUs. This is controlled by `faiss/impl/simd_dispatch.h`.

### Dispatch Logic Flow

The core of the system is the `with_simd_level` and `with_selected_simd_levels` functions. These take a generic lambda and execute it with the `SIMDLevel` passed as a compile-time template argument.

1.  **Detection**: At library load time, `SIMDConfig` runs `auto_detect_simd_level()` to set the global `SIMDConfig::level` [faiss/utils/simd_levels.cpp:66-78]().
2.  **Dispatch**: Code calls `with_simd_level([&]<SIMDLevel level>() { ... })` [faiss/impl/simd_dispatch.h:150-153]().
3.  **Branching**: The macro `FAISS_ENABLE_DD` enables a switch statement that checks the runtime `SIMDConfig::level` and calls the lambda with the corresponding template parameter [faiss/impl/simd_dispatch.h:59-106]().

### SIMD Dispatch Sequence

```mermaid
sequenceDiagram
    participant App as Application Code
    participant Dispatch as simd_dispatch.h
    participant Config as SIMDConfig (simd_levels.cpp)
    participant Kernel as Optimized Kernel (e.g., distances_avx2.cpp)

    App->>Config: get_level()
    Config-->>App: Returns detected SIMDLevel (e.g. AVX2)
    App->>Dispatch: with_simd_level(lambda)
    Dispatch->>Dispatch: switch(SIMDConfig::level)
    Dispatch->>Kernel: lambda.operator()<SIMDLevel::AVX2>()
    Kernel->>Kernel: Execute specialized AVX2 instructions
    Kernel-->>App: Return Result
```

**Sources:** [faiss/impl/simd_dispatch.h:57-118](), [faiss/utils/simd_levels.cpp:205-208](), [faiss/impl/simd_dispatch.h:120-148]()

## The simdlib Abstraction Layer

The `simdlib` provides a set of template classes that wrap architecture-specific intrinsics into a common interface. This allows writing complex logic (like FastScan or Heap operations) once while targeting multiple SIMD widths.

### Core Classes

- `simd256bit_tpl<Level>`: Base 256-bit register wrapper [faiss/impl/simdlib/simdlib_avx2.h:29-82]().
- `simd16uint16_tpl<Level>`: Vector of 16 unsigned 16-bit integers.
- `simd32uint8_tpl<Level>`: Vector of 32 unsigned 8-bit integers.
- `simd8float32_tpl<Level>`: Vector of 8 float32 values.

### Implementation Mapping

| Operation | AVX2 Implementation | NEON/SVE Implementation |
| :--- | :--- | :--- |
| **Load** | `_mm256_loadu_si256` | `vld1q_u16` (multiple) / `svld1_f32` |
| **Add** | `_mm256_add_epi16` | `vaddq_u16` / `svadd_f32_x` |
| **Compare** | `_mm256_cmpeq_epi16` | `vceqq_u16` / `svcmpeq_f32` |
| **Horizontal Sum** | `_mm256_extractf128_ps` + add | `vaddvq_f32` / `svaddv_f32` |

**Sources:** [faiss/impl/simdlib/simdlib_avx2.h:186-203](), [faiss/utils/simd_impl/distances_arm_sve.cpp:58-76](), [faiss/utils/simd_impl/distances_avx2.cpp:233-240](), [faiss/impl/simdlib/simdlib_emulated.h:198-212]()

## Optimized Distance Kernels

Faiss provides explicit specializations for distance functions (`fvec_madd`, `fvec_L2sqr`, etc.) across all supported SIMD levels.

### Example: fvec_madd (Multiply-Add)

This function computes `c[i] = a[i] + bf * b[i]`.

- **AVX2**: Uses `_mm256_fmadd_ps` and handles leftovers with mask loading `_mm256_maskload_ps` [faiss/utils/simd_impl/distances_avx2.cpp:56-107]().
- **AVX512**: Uses `_m512_fmadd_ps` and `__mmask16` for efficient tail processing [faiss/utils/simd_impl/distances_avx512.cpp:23-50]().
- **SVE**: Uses `svmla_n_f32_x` with scalable predicates (`svptrue_b32`, `svwhilelt_b32_u64`) to handle variable vector lengths and arbitrary array sizes [faiss/utils/simd_impl/distances_arm_sve.cpp:47-97]().

### Dimension-Specific Dispatch (D=1, 2, 4, 8)

For small, fixed dimensions, Faiss uses register-level transpositions to process multiple vectors in parallel.

**D=2 Inner Product (AVX512 Example)**:
1.  Broadcast components `x[0]` and `x[1]` to 512-bit registers `m0`, `m1` [faiss/utils/simd_impl/distances_avx512.cpp:202-203]().
2.  Load 16 vectors of dimension 2 (32 floats total) [faiss/utils/simd_impl/distances_avx512.cpp:205-214]().
3.  Perform `transpose_16x2` to get all x-components in one register and y-components in another [faiss/utils/simd_impl/distances_avx512.cpp:215-220]().
4.  Compute 16 distances simultaneously using FMA: `distances = m0*v0 + m1*v1` [faiss/utils/simd_impl/distances_avx512.cpp:222-223]().

**Sources:** [faiss/utils/simd_impl/distances_avx512.cpp:189-243](), [faiss/utils/simd_impl/distances_avx2.cpp:109-183]()

## SIMD in Quantization

SIMD is critical for the `ScalarQuantizer` and `ProductQuantizer` to handle high-throughput decoding.

### LUT Quantization

When performing search with quantized vectors, Faiss often quantizes the Lookup Table (LUT) to 8-bit or 16-bit integers to use fast integer SIMD instructions.
- `quantize_LUT_and_bias`: Scales and rounds floating-point distances into `uint8_t` (for LUTs) and `uint16_t` (for biases) [faiss/utils/quantize_lut.cpp:132-243]().
- It calculates a scaling factor `a` and offset `b` to maximize the dynamic range of the 8-bit representation [faiss/utils/quantize_lut.cpp:144-157]().

### PQ Code Distance

The Product Quantizer distance computation is specialized for SIMD to accelerate the `InvertedListScanner`.
- **AVX512/AVX2/SVE**: Specializations in `faiss/impl/pq_code_distance/` use architecture-specific instructions to look up and accumulate distances from the quantized LUTs [faiss/impl/pq_code_distance/pq_code_distance-avx512.cpp:1-20](), [faiss/impl/pq_code_distance/pq_code_distance-sve.cpp:1-20]().

## Summary of SIMD Components

| Component | File Path | Key Entities |
| :--- | :--- | :--- |
| **Dispatch Logic** | `faiss/impl/simd_dispatch.h` | `with_simd_level`, `AVAILABLE_SIMD_LEVELS_A0` |
| **Config/Detection** | `faiss/utils/simd_levels.cpp` | `SIMDConfig::auto_detect_simd_level` |
| **Abstraction Layer** | `faiss/impl/simdlib/` | `simd16uint16_tpl`, `simd256bit_tpl` |
| **x86 Kernels** | `faiss/utils/simd_impl/distances_avx2.cpp` | `fvec_madd<AVX2>`, `fvec_L2sqr_ny_transposed<AVX2>` |
| **ARM Kernels** | `faiss/utils/simd_impl/distances_arm_sve.cpp` | `fvec_madd<ARM_SVE>`, `fvec_op_ny_sve_d2` |
| **Partitioning** | `faiss/utils/partitioning.cpp` | `simd_partitioning::find_minimax` |

**Sources:** [faiss/impl/simd_dispatch.h:1-166](), [faiss/utils/simd_levels.cpp:1-210](), [faiss/utils/simd_impl/distances_avx2.cpp:1-250](), [faiss/utils/simd_impl/distances_arm_sve.cpp:1-210](), [faiss/utils/partitioning.cpp:227-257]()

---

# Page: Quantization Methods

# Quantization Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [faiss/IndexAdditiveQuantizer.cpp](faiss/IndexAdditiveQuantizer.cpp)
- [faiss/impl/AdditiveQuantizer.cpp](faiss/impl/AdditiveQuantizer.cpp)
- [faiss/impl/AdditiveQuantizer.h](faiss/impl/AdditiveQuantizer.h)
- [faiss/impl/LocalSearchQuantizer.cpp](faiss/impl/LocalSearchQuantizer.cpp)
- [faiss/impl/ProductAdditiveQuantizer.cpp](faiss/impl/ProductAdditiveQuantizer.cpp)
- [faiss/impl/ProductQuantizer-inl.h](faiss/impl/ProductQuantizer-inl.h)
- [faiss/impl/ProductQuantizer.cpp](faiss/impl/ProductQuantizer.cpp)
- [faiss/impl/ResidualQuantizer.cpp](faiss/impl/ResidualQuantizer.cpp)
- [faiss/impl/ResidualQuantizer.h](faiss/impl/ResidualQuantizer.h)
- [faiss/impl/ScalarQuantizer.cpp](faiss/impl/ScalarQuantizer.cpp)
- [faiss/impl/ScalarQuantizer.h](faiss/impl/ScalarQuantizer.h)
- [faiss/impl/platform_macros.h](faiss/impl/platform_macros.h)
- [faiss/impl/residual_quantizer_encode_steps.cpp](faiss/impl/residual_quantizer_encode_steps.cpp)
- [faiss/impl/residual_quantizer_encode_steps.h](faiss/impl/residual_quantizer_encode_steps.h)
- [faiss/impl/scalar_quantizer/codecs.h](faiss/impl/scalar_quantizer/codecs.h)
- [faiss/impl/scalar_quantizer/distance_computers.h](faiss/impl/scalar_quantizer/distance_computers.h)
- [faiss/impl/scalar_quantizer/quantizers.h](faiss/impl/scalar_quantizer/quantizers.h)
- [faiss/impl/scalar_quantizer/scanners.h](faiss/impl/scalar_quantizer/scanners.h)
- [faiss/impl/scalar_quantizer/similarities.h](faiss/impl/scalar_quantizer/similarities.h)
- [faiss/impl/scalar_quantizer/sq-avx2.cpp](faiss/impl/scalar_quantizer/sq-avx2.cpp)
- [faiss/impl/scalar_quantizer/sq-avx512.cpp](faiss/impl/scalar_quantizer/sq-avx512.cpp)
- [faiss/impl/scalar_quantizer/sq-neon.cpp](faiss/impl/scalar_quantizer/sq-neon.cpp)
- [faiss/impl/scalar_quantizer/training.cpp](faiss/impl/scalar_quantizer/training.cpp)
- [faiss/impl/scalar_quantizer/training.h](faiss/impl/scalar_quantizer/training.h)
- [faiss/utils/distances.cpp](faiss/utils/distances.cpp)
- [faiss/utils/distances.h](faiss/utils/distances.h)
- [faiss/utils/distances_simd.cpp](faiss/utils/distances_simd.cpp)
- [tests/test_residual_quantizer.py](tests/test_residual_quantizer.py)

</details>



This document covers the vector quantization techniques implemented in Faiss for compressing high-dimensional vectors while preserving similarity search quality. Quantization reduces memory usage and accelerates distance computations through compressed representations.

For information about specific index implementations that use these quantization methods, see **Index Types** (Section 5) and **Inverted File Indexes** (Section 5.2). For distance computation optimizations, see **Distance Computation Pipeline** (Section 3.2).

## Overview

Faiss implements several quantization approaches that trade off compression ratio, accuracy, and computational efficiency:

- **Scalar Quantization (SQ)**: Quantizes each vector component independently using uniform or non-uniform schemes.
- **Product Quantization (PQ)**: Divides vectors into subspaces and quantizes each subspace separately using k-means centroids.
- **Additive Quantization (AQ)**: Advanced methods including **Residual Quantization (RQ)** and **Local Search Quantization (LSQ)** that represent vectors as a sum of multiple codebook entries.

Each method supports multiple bit depths, SIMD optimizations, and different distance metrics.

## Scalar Quantization Architecture

Scalar quantization transforms floating-point vector components into compact integer representations. The `ScalarQuantizer` class [faiss/impl/ScalarQuantizer.h:24-118]() provides an architecture supporting multiple encoding schemes and optimization levels.

### Quantizer Types and Codecs
The `QuantizerType` [faiss/impl/ScalarQuantizer.h:25-37]() determines the bit depth and encoding strategy:
- `QT_8bit`: 8 bits per component (1 byte per dimension) [faiss/impl/ScalarQuantizer.cpp:41-47]().
- `QT_4bit`: 4 bits per component (packed 2 per byte) [faiss/impl/ScalarQuantizer.cpp:48-52]().
- `QT_6bit`: 6 bits per component [faiss/impl/ScalarQuantizer.cpp:53-56]().
- `QT_fp16` / `QT_bf16`: 16-bit floating point representations [faiss/impl/ScalarQuantizer.cpp:57-64]().

### Training and Scaling
The `ScalarQuantizer::train` function [faiss/impl/ScalarQuantizer.cpp:70-113]() estimates the range of representable values using different statistics defined by `RangeStat` [faiss/impl/ScalarQuantizer.h:46-51]():
- `RS_minmax`: Uses global or per-dimension min/max.
- `RS_meanstd`: Uses mean and standard deviation.
- `RS_quantiles`: Uses specific quantiles of the data distribution.

Training logic for uniform and non-uniform scaling is implemented in `train_Uniform` and `train_NonUniform` [faiss/impl/ScalarQuantizer.cpp:84-103]().

### SIMD Dispatch
Distance computation and encoding/decoding for SQ are dispatched based on the available SIMD level (AVX2, AVX512, NEON) using `with_simd_level` [faiss/impl/ScalarQuantizer.cpp:115-127]().

```mermaid
graph TD
    subgraph "ScalarQuantizer Code Entity Space"
        SQ["ScalarQuantizer (faiss/impl/ScalarQuantizer.h)"]
        QT["QuantizerType (QT_8bit, QT_4bit, etc.)"]
        SQU["SQuantizer (Inner Struct)"]
        SQDC["SQDistanceComputer"]
        ILS["InvertedListScanner"]
    end

    SQ -->|defines| QT
    SQ -->|selects| SQU
    SQ -->|provides| SQDC
    SQ -->|provides| ILS

    SQU -->|impl| SQ8["sq_select_quantizer&lt;SL&gt; (faiss/impl/ScalarQuantizer.cpp:118)"]
    SQDC -->|impl| SQDC_IMPL["sq_select_distance_computer&lt;SL&gt; (faiss/impl/ScalarQuantizer.cpp:154)"]
```
**Sources:** [faiss/impl/ScalarQuantizer.h:24-118](), [faiss/impl/ScalarQuantizer.cpp:32-68](), [faiss/impl/ScalarQuantizer.cpp:115-127]().

## Product Quantization Architecture

Product Quantization divides high-dimensional vectors into `M` subspaces of dimension `dsub = d/M`, then quantizes each subspace independently using `ksub = 2^nbits` centroids [faiss/impl/ProductQuantizer.cpp:51-71]().

### PQ Training
The `ProductQuantizer::train` function [faiss/impl/ProductQuantizer.cpp:127-204]() performs k-means clustering on each subspace. It supports several training types:
- `Train_default`: Standard k-means.
- `Train_shared`: Trains one set of centroids shared across all subspaces [faiss/impl/ProductQuantizer.cpp:189-203]().
- `Train_hypercube`: Initializes centroids on a hypercube [faiss/impl/ProductQuantizer.cpp:156-163]().

### Distance Computation
PQ accelerates search using **Asymmetric Distance Computation (ADC)**, where a distance table is precomputed between the query and all centroids [faiss/impl/ProductQuantizer.cpp:429-454]().
- `compute_distance_table`: Precomputes `M * ksub` distances [faiss/impl/ProductQuantizer.cpp:429]().
- `compute_PQ_dis_tables_dsub2`: Optimized SIMD path for `dsub=2` [faiss/utils/distances.cpp:183-193]().

**Sources:** [faiss/impl/ProductQuantizer.cpp:51-71](), [faiss/impl/ProductQuantizer.cpp:127-204](), [faiss/utils/distances.cpp:183-193]().

## Additive Quantization (RQ & LSQ)

Additive Quantization (AQ) represents a vector $x$ as a sum of $M$ centroids: $x \approx \sum_{m=1}^M C_m(i_m)$.

### Residual Quantization (RQ)
`ResidualQuantizer` [faiss/impl/ResidualQuantizer.h:27-146]() performs quantization in successive steps. At each step $m$, it quantizes the residual from step $m-1$.
- **Encoding**: Uses **Beam Search** to find the best combination of centroids [faiss/impl/ResidualQuantizer.cpp:224-250]().
- **Training**: Supports `Train_progressive_dim` and `Train_refine_codebook` [faiss/impl/ResidualQuantizer.h:34-43]().

### Local Search Quantization (LSQ)
`LocalSearchQuantizer` [faiss/impl/LocalSearchQuantizer.cpp:156-250]() refines codes using an Iterated Local Search (ILS) or Integrated Conditional Modes (ICM) approach.
- **Training**: Iteratively updates codebooks and refines codes using `icm_encode` [faiss/impl/LocalSearchQuantizer.cpp:220-250]().

### Search and LUT
AQ uses Look-Up Tables (LUT) for fast distance computation [faiss/IndexAdditiveQuantizer.cpp:74-110]().
- `AQDistanceComputerLUT`: Implements `distance_to_code` by summing precomputed values from the LUT [faiss/IndexAdditiveQuantizer.cpp:105-107]().

```mermaid
graph LR
    subgraph "AdditiveQuantizer Hierarchy"
        AQ["AdditiveQuantizer (faiss/impl/AdditiveQuantizer.h)"]
        RQ["ResidualQuantizer (faiss/impl/ResidualQuantizer.h)"]
        LSQ["LocalSearchQuantizer (faiss/impl/LocalSearchQuantizer.h)"]
    end

    AQ -->|inherits| RQ
    AQ -->|inherits| LSQ

    subgraph "Encoding Logic"
        BS["beam_search_encode_step (faiss/impl/ResidualQuantizer.cpp:224)"]
        ICM["icm_encode (faiss/impl/LocalSearchQuantizer.cpp:244)"]
    end

    RQ -->|uses| BS
    LSQ -->|uses| ICM
```
**Sources:** [faiss/impl/ResidualQuantizer.h:27-146](), [faiss/impl/LocalSearchQuantizer.cpp:156-250](), [faiss/IndexAdditiveQuantizer.cpp:74-110]().

## Distance Computation Pipeline

The quantization methods rely on low-level SIMD kernels for performance.

### Fused Kernels and Batching
Faiss provides batch distance functions to improve cache locality and instruction throughput:
- `fvec_L2sqr_batch_4`: Computes distances between one query and four vectors simultaneously [faiss/utils/distances.cpp:94-106]().
- `fvec_inner_products_ny`: Computes inner products for `ny` vectors against one query [faiss/utils/distances_simd.cpp:69-90]().

### SIMD Dispatch Mechanism
Distance functions are wrapped in dispatchers that select the best implementation (SSE, AVX, etc.) at runtime using `with_simd_level` [faiss/utils/distances.cpp:205-211]().

| Function | SIMD Level | Implementation Source |
| :--- | :--- | :--- |
| `fvec_L2sqr` | `NONE` | [faiss/utils/distances_simd.cpp:93-103]() |
| `fvec_inner_product` | `NONE` | [faiss/utils/distances_simd.cpp:70-90]() |
| `fvec_madd` | `NONE` | [faiss/utils/distances_simd.cpp:33-43]() |

**Sources:** [faiss/utils/distances.cpp:94-106](), [faiss/utils/distances_simd.cpp:33-103](), [faiss/utils/distances.h:28-104]().

## Comparison of Quantization Methods

| Feature | Scalar Quantization (SQ) | Product Quantization (PQ) | Additive Quantization (AQ) |
| :--- | :--- | :--- | :--- |
| **Compression** | Low to Medium | Medium to High | High to Very High |
| **Encoding Speed** | Very Fast | Fast | Slow (Beam Search/ILS) |
| **Search Speed** | Very Fast (SIMD) | Fast (LUT) | Medium (LUT) |
| **Accuracy** | Good | Better | Best |
| **Implementation** | `ScalarQuantizer` | `ProductQuantizer` | `ResidualQuantizer` / `LocalSearchQuantizer` |

**Sources:** [faiss/impl/ScalarQuantizer.cpp:32-68](), [faiss/impl/ProductQuantizer.cpp:51-71](), [faiss/impl/ResidualQuantizer.h:27-146](), [faiss/impl/LocalSearchQuantizer.cpp:156-250]().

---

# Page: Inverted Lists System

# Inverted Lists System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [faiss/impl/AuxIndexStructures.cpp](faiss/impl/AuxIndexStructures.cpp)
- [faiss/impl/CodePacker.cpp](faiss/impl/CodePacker.cpp)
- [faiss/impl/IDSelector.cpp](faiss/impl/IDSelector.cpp)
- [faiss/impl/IDSelector.h](faiss/impl/IDSelector.h)
- [faiss/impl/PolysemousTraining.cpp](faiss/impl/PolysemousTraining.cpp)
- [faiss/impl/PolysemousTraining.h](faiss/impl/PolysemousTraining.h)
- [faiss/impl/ResultHandler.h](faiss/impl/ResultHandler.h)
- [faiss/impl/io.cpp](faiss/impl/io.cpp)
- [faiss/impl/kmeans1d.cpp](faiss/impl/kmeans1d.cpp)
- [faiss/impl/lattice_Zn.cpp](faiss/impl/lattice_Zn.cpp)
- [faiss/impl/lattice_Zn.h](faiss/impl/lattice_Zn.h)
- [faiss/invlists/BlockInvertedLists.cpp](faiss/invlists/BlockInvertedLists.cpp)
- [faiss/invlists/BlockInvertedLists.h](faiss/invlists/BlockInvertedLists.h)
- [faiss/invlists/DirectMap.cpp](faiss/invlists/DirectMap.cpp)
- [faiss/invlists/InvertedLists.cpp](faiss/invlists/InvertedLists.cpp)
- [faiss/invlists/InvertedLists.h](faiss/invlists/InvertedLists.h)
- [faiss/invlists/InvertedListsIOHook.cpp](faiss/invlists/InvertedListsIOHook.cpp)
- [faiss/invlists/OnDiskInvertedLists.cpp](faiss/invlists/OnDiskInvertedLists.cpp)
- [faiss/invlists/OnDiskInvertedLists.h](faiss/invlists/OnDiskInvertedLists.h)
- [tests/test_merge_index.py](tests/test_merge_index.py)

</details>



The Inverted Lists System provides a pluggable storage abstraction for IVF (Inverted File) indexes in Faiss. It encapsulates how encoded vectors and their IDs are stored within each cluster partition, enabling different storage backends (in-memory, on-disk, specialized layouts) to be used interchangeably without modifying the search logic.

For information about IVF indexes themselves, see [Inverted File (IVF) Indexes](#5.2). For serialization of inverted lists, see [Storage and Serialization](#3.6).

## Overview

In an IVF index, the vector space is partitioned into `nlist` regions (Voronoi cells) by a coarse quantizer. Each partition has an associated **inverted list** that stores the vectors (or their encoded representations) assigned to that cluster. The `InvertedLists` abstraction decouples this storage mechanism from the index logic.

### System Architecture

The following diagram maps the high-level IVF search flow to the specific C++ entities in the Inverted Lists system.

```mermaid
graph TB
    subgraph "IndexIVF Search Flow"
        Query["Query Vector q"]
        Quantizer["Level1Quantizer<br/>(Index coarse_quantizer)"]
        Lists["InvertedLists<br/>(nlist partitions)"]
        Scanner["InvertedListScanner"]
        Results["ResultHandler"]
    end
    
    Query --> Quantizer
    Quantizer -->|"assign to k nearest<br/>centroids (nprobe)"| Lists
    Lists -->|"get_codes(list_no)<br/>get_ids(list_no)"| Scanner
    Scanner -->|"scan_codes()<br/>distance computation"| Results
    
    subgraph "InvertedLists Implementations"
        Array["ArrayInvertedLists<br/>(std::vector storage)"]
        OnDisk["OnDiskInvertedLists<br/>(memory-mapped files)"]
        Block["BlockInvertedLists<br/>(SIMD-friendly blocks)"]
        HStack["HStackInvertedLists<br/>(horizontal concat)"]
        VStack["VStackInvertedLists<br/>(vertical stack)"]
    end
    
    Lists -.implements.-> Array
    Lists -.implements.-> OnDisk
    Lists -.implements.-> Block
    Lists -.implements.-> HStack
    Lists -.implements.-> VStack
```

Sources: [faiss/invlists/InvertedLists.h:40-243](), [faiss/invlists/InvertedLists.cpp:20-22]()

## InvertedLists Base Interface

The `InvertedLists` class defines the abstract interface that all storage backends must implement. It represents a table with `nlist` rows, where each row is a list of encoded vectors.

### Core Data Structure

| Field | Type | Description |
|-------|------|-------------|
| `nlist` | `size_t` | Number of inverted lists (partitions) [faiss/invlists/InvertedLists.h:41]() |
| `code_size` | `size_t` | Size of each encoded vector in bytes [faiss/invlists/InvertedLists.h:42]() |
| `use_iterator` | `bool` | Request to use iterator interface instead of direct access [faiss/invlists/InvertedLists.h:45]() |

### Read and Write Operations

The interface supports both bulk access for search and incremental updates for index building.

| Method Type | Function | Description |
|-------------|----------|-------------|
| **Read** | `list_size(list_no)` | Returns number of vectors in list [faiss/invlists/InvertedLists.h:59]() |
| | `get_codes(list_no)` | Returns pointer to encoded vectors [faiss/invlists/InvertedLists.h:66]() |
| | `get_ids(list_no)` | Returns pointer to vector IDs [faiss/invlists/InvertedLists.h:73]() |
| | `prefetch_lists(ids, n)` | Hint to prefetch lists (e.g., for `OnDiskInvertedLists`) [faiss/invlists/InvertedLists.h:90]() |
| **Write** | `add_entries(list_no, n, ids, codes)` | Append vectors to a specific list [faiss/invlists/InvertedLists.h:114-118]() |
| | `update_entries(list_no, off, n, ids, codes)` | Modify existing entries [faiss/invlists/InvertedLists.h:126-131]() |
| | `resize(list_no, new_size)` | Change list capacity [faiss/invlists/InvertedLists.h:133]() |
| | `merge_from(oivf, add_id)` | Move entries from another `InvertedLists` object [faiss/invlists/InvertedLists.cpp:71-89]() |

Sources: [faiss/invlists/InvertedLists.h:55-135](), [faiss/invlists/InvertedLists.cpp:24-89]()

## Implementation Details

### ArrayInvertedLists (In-Memory)
The default implementation using `std::vector` for storage. It uses `MaybeOwnedVector` to manage the underlying memory for each list.
- **Codes Storage**: `std::vector<MaybeOwnedVector<uint8_t>> codes` [faiss/invlists/InvertedLists.h:253]()
- **IDs Storage**: `std::vector<MaybeOwnedVector<idx_t>> ids` [faiss/invlists/InvertedLists.h:254]()

### BlockInvertedLists (SIMD-Optimized)
Used for FastScan indexes. It packs vectors into blocks of size `block_size` containing `n_per_block` vectors.
- **Code Packer**: Uses a `CodePacker` to handle interleaved data layouts required for SIMD kernels [faiss/invlists/BlockInvertedLists.cpp:34-43]().
- **Packing Logic**: When adding entries, it uses `packer->pack_1` to transform standard codes into the blocked format [faiss/invlists/BlockInvertedLists.cpp:68-74]().

### OnDiskInvertedLists (Memory-Mapped)
Enables searching indexes larger than available RAM by mapping a file to memory.
- **Locking System**: Implements a three-level locking mechanism (`LockLevels`) to manage concurrent read/write/resize operations [faiss/invlists/OnDiskInvertedLists.cpp:32-138]().
- **Prefetching**: Uses `OngoingPrefetch` threads to warm up the OS page cache for specific lists before they are accessed by the search threads [faiss/invlists/OnDiskInvertedLists.cpp:144-240]().

Sources: [faiss/invlists/InvertedLists.h:246-278](), [faiss/invlists/BlockInvertedLists.cpp:23-76](), [faiss/invlists/OnDiskInvertedLists.cpp:1-240]()

## DirectMap System

`DirectMap` provides an auxiliary mapping from a vector's global `idx_t` ID back to its location in the inverted lists (`list_no` and `offset`). This is essential for $O(1)$ retrieval or update of specific vectors.

```mermaid
graph LR
    subgraph "DirectMap Entity Space"
        DM["DirectMap"]
        DMType["DirectMap::Type<br/>(NoMap, Array, Hashtable)"]
        ArrayMap["std::vector&lt;idx_t&gt; array"]
        HashMap["std::unordered_map&lt;idx_t, idx_t&gt; hashtable"]
    end

    subgraph "Storage Mapping"
        ID["Global ID"]
        EncodedLoc["Packed idx_t<br/>(lo_build)"]
        ListNo["list_no<br/>(lo_listno)"]
        Offset["offset<br/>(lo_offset)"]
    end

    DM --> DMType
    DMType -->|Array| ArrayMap
    DMType -->|Hashtable| HashMap
    ID --> DM
    DM --> EncodedLoc
    EncodedLoc --> ListNo
    EncodedLoc --> Offset
```

**Implementation Details:**
- **Packing**: The `list_no` and `offset` are packed into a single 64-bit `idx_t` using `lo_build` [faiss/invlists/DirectMap.h:26-34]().
- **Array Mode**: Efficient for sequential IDs starting at 0 [faiss/invlists/DirectMap.cpp:42-43]().
- **Hashtable Mode**: Used for sparse or non-sequential IDs [faiss/invlists/DirectMap.cpp:44-45]().
- **Removal**: `DirectMap::remove_ids` handles the complexity of updating the map when vectors are shifted during list shrinking [faiss/invlists/DirectMap.cpp:157-219]().

Sources: [faiss/invlists/DirectMap.h:1-68](), [faiss/invlists/DirectMap.cpp:22-113](), [faiss/invlists/DirectMap.cpp:157-219]()

## Resource Management: Scoped Helpers

To prevent memory leaks when backends allocate memory during `get_codes` or `get_ids`, Faiss provides RAII wrappers.

| Helper | Purpose | Source |
|--------|---------|--------|
| `ScopedIds` | Automatically calls `release_ids` when out of scope. | [faiss/invlists/InvertedLists.h:201-220]() |
| `ScopedCodes` | Automatically calls `release_codes` when out of scope. | [faiss/invlists/InvertedLists.h:222-242]() |

**Example Usage:**
```cpp
{
    InvertedLists::ScopedIds ids(invlists, list_no);
    InvertedLists::ScopedCodes codes(invlists, list_no);
    // Use ids.get() and codes.get()
} // release_ids and release_codes called here
```

Sources: [faiss/invlists/InvertedLists.h:201-242]()

## Serialization and I/O

The Inverted Lists system uses a `fourcc` tagging system to identify implementations during serialization.

| Implementation | FourCC Tag | I/O Hook |
|----------------|------------|----------|
| `ArrayInvertedLists` | `'ilar'` | `InvertedListsIOHook` |
| `OnDiskInvertedLists` | `'ilod'` | `OnDiskInvertedListsIOHook` |
| `BlockInvertedLists` | `'ilbl'` | `BlockInvertedListsIOHook` |

**Security Limits:** During deserialization, `get_deserialization_loop_limit()` is checked to prevent allocation attacks from corrupted files [faiss/invlists/BlockInvertedLists.cpp:173-181]().

Sources: [faiss/invlists/BlockInvertedLists.cpp:148-166](), [faiss/impl/io.cpp:241-251](), [faiss/invlists/OnDiskInvertedLists.cpp:554-560]()

---

# Page: Storage and Serialization

# Storage and Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/index-io-backward-compatibility.yml](.github/workflows/index-io-backward-compatibility.yml)
- [faiss/CMakeLists.txt](faiss/CMakeLists.txt)
- [faiss/impl/index_read.cpp](faiss/impl/index_read.cpp)
- [faiss/impl/index_write.cpp](faiss/impl/index_write.cpp)
- [faiss/impl/io.h](faiss/impl/io.h)
- [faiss/impl/io_macros.h](faiss/impl/io_macros.h)
- [faiss/impl/mapped_io.cpp](faiss/impl/mapped_io.cpp)
- [faiss/impl/mapped_io.h](faiss/impl/mapped_io.h)
- [faiss/impl/maybe_owned_vector.h](faiss/impl/maybe_owned_vector.h)
- [faiss/impl/zerocopy_io.cpp](faiss/impl/zerocopy_io.cpp)
- [faiss/impl/zerocopy_io.h](faiss/impl/zerocopy_io.h)
- [faiss/index_factory.cpp](faiss/index_factory.cpp)
- [faiss/index_io.h](faiss/index_io.h)
- [faiss/python/swigfaiss.swig](faiss/python/swigfaiss.swig)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/index_io_backward_compatibility/__init__.py](tests/index_io_backward_compatibility/__init__.py)
- [tests/index_io_backward_compatibility/cmake_conda_io_utils.py](tests/index_io_backward_compatibility/cmake_conda_io_utils.py)
- [tests/index_io_backward_compatibility/cmake_reader.py](tests/index_io_backward_compatibility/cmake_reader.py)
- [tests/index_io_backward_compatibility/cmake_writer.py](tests/index_io_backward_compatibility/cmake_writer.py)
- [tests/index_io_backward_compatibility/conda_reader.py](tests/index_io_backward_compatibility/conda_reader.py)
- [tests/index_io_backward_compatibility/conda_writer.py](tests/index_io_backward_compatibility/conda_writer.py)
- [tests/test_read_index_deserialize.cpp](tests/test_read_index_deserialize.cpp)

</details>



**Purpose**: This page describes Faiss's mechanisms for persisting indexes to disk and loading them back into memory, including binary serialization formats, I/O abstractions, memory-mapped storage, and the inverted lists storage system.

**Scope**: Covers the serialization of index structures, I/O backends (file-based, memory-mapped, zero-copy), the InvertedLists storage abstraction for IVF indexes, and deserialization safety mechanisms.

---

## Architecture Overview

Faiss implements a layered storage and serialization system that separates the logical structure of indexes from their physical storage representation.

**High-Level Storage Architecture**

```mermaid
graph TB
    subgraph "User API [faiss/index_io.h]"
        write_index["write_index()"]
        read_index["read_index()"]
        serialize["serialize_index()"]
        deserialize["deserialize_index()"]
    end
    
    subgraph "Serialization Layer [faiss/impl/index_write.cpp]"
        write_func["write_*() functions"]
        read_func["read_*() functions"]
        fourcc["fourcc Type Codes"]
    end
    
    subgraph "I/O Abstraction [faiss/impl/io.h]"
        IOWriter["IOWriter interface"]
        IOReader["IOReader interface"]
    end
    
    subgraph "I/O Backends [faiss/impl/io.cpp]"
        FileIO["FileIOWriter/Reader"]
        VectorIO["VectorIOWriter/Reader"]
        MappedIO["MappedFileIOReader"]
        ZeroCopyIO["ZeroCopyIOReader"]
    end
    
    subgraph "Storage Systems [faiss/invlists/]"
        InvLists["InvertedLists"]
        ArrayIL["ArrayInvertedLists"]
        OnDiskIL["OnDiskInvertedLists"]
        DirectMap["DirectMap"]
    end
    
    write_index --> write_func
    read_index --> read_func
    serialize --> write_func
    deserialize --> read_func
    
    write_func --> fourcc
    read_func --> fourcc
    write_func --> IOWriter
    read_func --> IOReader
    
    IOWriter --> FileIO
    IOWriter --> VectorIO
    
    IOReader --> FileIO
    IOReader --> VectorIO
    IOReader --> MappedIO
    IOReader --> ZeroCopyIO
    
    write_func --> InvLists
    read_func --> InvLists
    
    InvLists --> ArrayIL
    InvLists --> OnDiskIL
    
    write_func --> DirectMap
    read_func --> DirectMap
```

**Sources**: [faiss/index_io.h:42-118](), [faiss/impl/index_write.cpp:94-105](), [faiss/impl/index_read.cpp:1-80](), [faiss/impl/io.h:20-100]()

---

## Binary Serialization Format

Faiss uses a self-describing binary format based on **fourcc codes** (4-character type identifiers) to enable version-compatible deserialization.

### Fourcc Type System

Each index type and component is identified by a unique 4-byte code created using the `fourcc()` function. When a class structure changes, the fourcc is typically updated to maintain backward compatibility [faiss/impl/index_write.cpp:71-87]().

```mermaid
graph LR
    subgraph "Index Serialization Structure"
        header["Index Header [write_index_header]<br/>d, ntotal, metric"]
        fourcc_code["fourcc Type Code<br/>e.g., 'IxFl', 'IwFl'"]
        type_data["Type-Specific Data"]
    end
    
    subgraph "Common fourcc Codes"
        IxFl["'IxFl' - IndexFlat"]
        IwFl["'IwFl' - IndexIVFFlat"]
        IwPQ["'IwPQ' - IndexIVFPQ"]
        IHNf["'IHNf' - IndexHNSWFlat"]
        PCAm["'PCAm' - PCAMatrix"]
        ilar["'ilar' - ArrayInvertedLists"]
    end
    
    header --> fourcc_code
    fourcc_code --> type_data
```

**Key fourcc codes**:

| fourcc | Index/Component Type | Source |
|--------|---------------------|--------|
| `IxFl` | `IndexFlat` | [faiss/impl/index_write.cpp:581]() |
| `IwFl` | `IndexIVFFlat` | [faiss/impl/index_write.cpp:410]() |
| `IwPQ` | `IndexIVFPQ` | [faiss/impl/index_write.cpp:425]() |
| `IHNf` | `IndexHNSWFlat` | [faiss/impl/index_write.cpp:613]() |
| `ilar` | `ArrayInvertedLists` | [faiss/impl/index_write.cpp:261]() |
| `ilod` | `OnDiskInvertedLists` | [faiss/impl/index_write.cpp:273]() |
| `Pcam` | `PCAMatrix` | [faiss/impl/index_write.cpp:119]() |

**Sources**: [faiss/impl/index_write.cpp:71-138](), [faiss/impl/index_write.cpp:400-650]()

---

## I/O Abstraction Layer

Faiss defines abstract `IOWriter` and `IOReader` interfaces to decouple serialization logic from physical storage.

### IOWriter and IOReader Interfaces

Core operations involve writing/reading raw data blocks. Convenience macros like `WRITE1`, `READ1`, and `READVECTOR` are used extensively to handle common types and provide line-number reporting for errors [faiss/impl/io_macros.h:12-18]().

**I/O Backend Implementations**:

1.  **FileIOWriter/Reader**: Standard file-based I/O using `fopen`/`fwrite`/`fread` [faiss/impl/io.cpp:40-100]().
2.  **VectorIOWriter/Reader**: In-memory byte buffers using `std::vector<uint8_t>` [faiss/impl/io.cpp:120-150]().
3.  **MappedFileIOReader**: Memory-mapped file reading using `mmap` (Linux/FreeBSD) or `CreateFileMapping` (Windows) [faiss/impl/mapped_io.cpp:30-230]().
4.  **ZeroCopyIOReader**: Provides direct views into existing memory buffers without copying [faiss/impl/zerocopy_io.cpp:15-45]().

**Sources**: [faiss/impl/io.h:20-80](), [faiss/impl/io_macros.h:24-83](), [faiss/impl/mapped_io.cpp:30-230](), [faiss/impl/zerocopy_io.cpp:15-45]()

---

## Deserialization Safety and Limits

To prevent resource exhaustion or crashes when reading untrusted index files, Faiss implements configurable safety limits.

### Safety Mechanisms

*   **Loop Limit**: Prevents infinite or excessive loops during deserialization (e.g., deeply nested `IndexPreTransform` or massive `nlist`). Controlled via `set_deserialization_loop_limit()` [faiss/index_io.h:120-130]().
*   **Vector Byte Limit**: Limits the maximum memory allocation allowed for a single `READVECTOR` call. Default is 1 TB [faiss/impl/index_read.cpp:84](). Controlled via `set_deserialization_vector_byte_limit()` [faiss/index_io.h:133-138]().

**Validation Example**:
The `READVECTOR` macro checks the requested size against the byte limit before allocating memory to avoid `std::bad_alloc` or system instability [faiss/impl/io_macros.h:46-62]().

**Sources**: [faiss/impl/index_read.cpp:82-115](), [faiss/impl/io_macros.h:46-62](), [faiss/index_io.h:120-140]()

---

## Memory-Mapped and Zero-Copy I/O

For large indexes, Faiss supports memory-mapped loading to minimize memory footprint and enable zero-copy access.

### MaybeOwnedVector System

The `MaybeOwnedVector<T>` template enables vectors to either own their data (heap-allocated) or reference externally-managed memory (e.g., mmap region) [faiss/impl/maybe_owned_vector.h:24-51]().

**Memory-Mapped Read Flow**:

```mermaid
sequenceDiagram
    participant Reader as MappedFileIOReader
    participant File as OS File System
    participant Vector as MaybeOwnedVector
    participant Owner as MmappedFileMappingOwner
    
    Reader->>File: Open file & get size [fstat]
    Reader->>File: Map into address space [mmap/MapViewOfFile]
    Reader->>Owner: Store mapping pointer & size
    Reader->>Vector: create_view(address, size, owner)
    Note over Vector: Vector now points to file-backed memory
```

This system is used for:
*   HNSW neighbors arrays [faiss/impl/HNSW.cpp]().
*   InvertedLists codes and IDs [faiss/invlists/InvertedLists.cpp]().
*   Quantizer codebooks [faiss/impl/AdditiveQuantizer.cpp]().

**Sources**: [faiss/impl/maybe_owned_vector.h:24-152](), [faiss/impl/mapped_io.cpp:32-101](), [faiss/impl/index_read.cpp:126-207]()

---

## InvertedLists Storage System

The `InvertedLists` abstraction provides pluggable storage for IVF-based indexes.

### Implementations

*   **ArrayInvertedLists**: Standard in-memory storage using `std::vector<std::vector<uint8_t>>` [faiss/invlists/InvertedLists.cpp]().
*   **OnDiskInvertedLists**: Memory-mapped storage where inverted lists are stored in a large file on disk. Useful for datasets exceeding RAM [faiss/invlists/OnDiskInvertedLists.h]().
*   **BlockInvertedLists**: Stores codes in fixed-size blocks for SIMD-optimized "Fast Scan" indexes [faiss/invlists/BlockInvertedLists.h]().

### Serialization Logic

The `write_InvertedLists` function dispatches to specific writers based on the implementation type. For example, `ArrayInvertedLists` are serialized with the fourcc `ilar` [faiss/impl/index_write.cpp:261](), while `OnDiskInvertedLists` use `ilod` [faiss/impl/index_write.cpp:273]().

**Sources**: [faiss/invlists/InvertedLists.h:25-150](), [faiss/impl/index_write.cpp:250-300](), [faiss/impl/index_read.cpp:308-380]()

---

## I/O Flags

Faiss provides bit-flags to control the behavior of `read_index` and `write_index`.

| Flag | Value | Purpose | Source |
|------|-------|---------|--------|
| `IO_FLAG_SKIP_STORAGE` | 1 | Skip storage for graph-based indexes (HNSW) | [faiss/index_io.h:40]() |
| `IO_FLAG_READ_ONLY` | 2 | Open index in read-only mode | [faiss/index_io.h:51]() |
| `IO_FLAG_ONDISK_SAME_DIR` | 4 | Assume on-disk files are in the index directory | [faiss/index_io.h:53]() |
| `IO_FLAG_SKIP_IVF_DATA` | 8 | Load list sizes but not IVF codes/IDs | [faiss/index_io.h:56]() |
| `IO_FLAG_MMAP` | (complex) | Try to memmap data for ArrayInvertedLists | [faiss/index_io.h:67]() |
| `IO_FLAG_MMAP_IFC` | 512 | mmap codes for IndexFlatCodes and HNSW | [faiss/index_io.h:71]() |

**Sources**: [faiss/index_io.h:39-72]()

---

## Serialization of Quantizers

### ProductQuantizer (PQ)
Serialized fields include dimension `d`, number of sub-quantizers `M`, `nbits` per code, and the raw `centroids` vector [faiss/impl/index_write.cpp:177-182]().

### AdditiveQuantizer (AQ)
Includes `d`, `M`, `nbits` vector, `is_trained` status, `codebooks`, and `search_type`. If using specific search types like `ST_norm_cqint8`, it also serializes quantized norms [faiss/impl/index_write.cpp:184-204]().

**Sources**: [faiss/impl/index_write.cpp:177-216](), [faiss/impl/index_read.cpp:418-526]()

---

# Page: Python Interface

# Python Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [faiss/impl/ProductAdditiveQuantizer.h](faiss/impl/ProductAdditiveQuantizer.h)
- [faiss/python/__init__.py](faiss/python/__init__.py)
- [faiss/python/class_wrappers.py](faiss/python/class_wrappers.py)
- [faiss/python/extra_wrappers.py](faiss/python/extra_wrappers.py)
- [faiss/python/python_callbacks.cpp](faiss/python/python_callbacks.cpp)
- [faiss/python/python_callbacks.h](faiss/python/python_callbacks.h)
- [faiss/utils/sorting.h](faiss/utils/sorting.h)
- [tests/test_graph_based.py](tests/test_graph_based.py)
- [tests/test_search_params.py](tests/test_search_params.py)

</details>



## Purpose and Scope

This document describes Faiss's Python interface, which provides a NumPy and PyTorch-compatible API for vector similarity search. The Python interface wraps the C++ core library using SWIG (Simplified Wrapper and Interface Generator), enabling zero-copy data sharing between Python and C++ while providing Pythonic APIs for index operations.

For information about the underlying C++ index implementations, see [Index Types](#5). For GPU-specific Python APIs, see [GPU Acceleration](#6).

## Architecture Overview

The Python interface consists of four major layers that bridge user code to the C++ core:

Title: Python Interface Architecture
```mermaid
graph TB
    subgraph "User Layer"
        USER["User Python Code"]
        NP["numpy.ndarray"]
        TORCH["torch.Tensor"]
    end
    
    subgraph "Python Wrapper Layer"
        INIT["faiss/__init__.py<br/>Module initialization"]
        CLASS_WRAP["class_wrappers.py<br/>NumPy-friendly methods"]
        TORCH_WRAP["torch_utils.py<br/>PyTorch tensor support"]
        FACTORY["index_factory()<br/>String-based creation"]
        CONTRIB["contrib/*.py<br/>High-level utilities"]
    end
    
    subgraph "SWIG Generated Layer"
        SWIGFAISS["_swigfaiss.so<br/>Generated C extension"]
        SWIG_PTR["swig_ptr()<br/>Pointer conversion"]
        REV_SWIG_PTR["rev_swig_ptr()<br/>Array from pointer"]
    end
    
    subgraph "C++ Core"
        INDEX_CPP["Index classes"]
        QUANTIZER_CPP["Quantizer classes"]
        VT_CPP["VectorTransform classes"]
        UTILS_CPP["Distance computations"]
    end
    
    USER --> NP
    USER --> TORCH
    USER --> FACTORY
    
    NP --> CLASS_WRAP
    TORCH --> TORCH_WRAP
    FACTORY --> INIT
    
    CLASS_WRAP --> SWIGFAISS
    TORCH_WRAP --> SWIG_PTR
    FACTORY --> SWIGFAISS
    CONTRIB --> CLASS_WRAP
    
    SWIGFAISS --> SWIG_PTR
    SWIGFAISS --> REV_SWIG_PTR
    SWIG_PTR --> INDEX_CPP
    SWIG_PTR --> QUANTIZER_CPP
    SWIG_PTR --> VT_CPP
    SWIG_PTR --> UTILS_CPP
    
    REV_SWIG_PTR --> INDEX_CPP
```

**Sources:** [faiss/python/__init__.py:1-88](), [faiss/python/class_wrappers.py:1-30](), [faiss/python/extra_wrappers.py:1-20]()

## SWIG Binding Layer

The SWIG interface defines how C++ classes and functions are exposed to Python. This layer handles type mapping, memory management, and exception translation. For details, see [SWIG Bindings Layer](#4.1).

### Exception Handling and GIL Management

Faiss uses a custom exception handler to ensure that C++ errors are properly propagated to Python while maintaining thread safety.

Title: C++ to Python Exception Propagation
```mermaid
graph LR
    PY_CALL["Python Call<br/>index.search(x, k)"]
    GIL_RELEASE["Py_BEGIN_ALLOW_THREADS<br/>Release GIL"]
    CPP_EXEC["C++ Execution<br/>index->search()"]
    EXCEPTION{"Exception?"}
    GIL_ACQUIRE["PyEval_RestoreThread<br/>Acquire GIL"]
    RAISE["PyErr_SetString()<br/>Raise Python exception"]
    RETURN["Return to Python"]
    
    PY_CALL --> GIL_RELEASE
    GIL_RELEASE --> CPP_EXEC
    CPP_EXEC --> EXCEPTION
    EXCEPTION -->|"faiss::FaissException"| GIL_ACQUIRE
    EXCEPTION -->|"std::bad_alloc"| GIL_ACQUIRE
    EXCEPTION -->|"Success"| RETURN
    GIL_ACQUIRE --> RAISE
    RAISE --> RETURN
```

The interface automatically releases the GIL during C++ execution, allowing other Python threads to run during long-running operations like training or searching.

**Sources:** [faiss/python/python_callbacks.cpp:13-23](), [faiss/python/python_callbacks.h:1-17]()

## NumPy Integration

The `class_wrappers.py` module replaces raw SWIG methods with NumPy-friendly versions. These wrappers handle shape inference, contiguous memory checks, and result allocation. For details, see [Python Wrappers](#4.2).

### Index Class Wrappers

For every `Index` subclass, the wrapper adds methods that accept NumPy arrays directly:

| Method | Original C++ Signature | Python Wrapper | Location |
|--------|------------------------|----------------|----------|
| `train` | `void train(idx_t n, const float* x)` | `train(x)` - shape inference | [faiss/python/class_wrappers.py:218-230]() |
| `add` | `void add(idx_t n, const float* x)` | `add(x)` - shape inference | [faiss/python/class_wrappers.py:232-243]() |
| `search` | `void search(idx_t n, const float* x, idx_t k, float* D, idx_t* I)` | `search(x, k)` - returns (D, I) | [faiss/python/class_wrappers.py:245-269]() |

**Sources:** [faiss/python/class_wrappers.py:218-269](), [faiss/python/__init__.py:62-88]()

## PyTorch Integration

Faiss provides seamless integration with PyTorch tensors. This allows users to perform searches directly on GPU tensors without copying data back to the CPU. For details, see [PyTorch Integration](#4.3).

### GPU Stream Synchronization

When using PyTorch GPU tensors, Faiss ensures that operations are synchronized with the current PyTorch CUDA stream to prevent race conditions.

Title: PyTorch and Faiss GPU Synchronization
```mermaid
graph TB
    subgraph "PyTorch Stream Context"
        TORCH_STREAM["torch.cuda.current_stream()"]
        GET_STREAM["stream.cuda_stream"]
        STREAM_INT["Integer stream pointer"]
    end
    
    subgraph "Faiss GPU Index"
        GPU_RES["GpuResources"]
        SET_STREAM["setDefaultStream(device, stream)"]
        GPU_OPS["GPU Operations<br/>add(), search()"]
        SYNC["syncDefaultStream(device)"]
    end
    
    subgraph "using_stream Context Manager"
        ENTER["__enter__()<br/>Save old stream<br/>Set PyTorch stream"]
        EXECUTE["Execute Faiss operation"]
        EXIT["__exit__()<br/>Sync stream<br/>Restore old stream"]
    end
    
    TORCH_STREAM --> GET_STREAM
    GET_STREAM --> STREAM_INT
    
    STREAM_INT --> ENTER
    ENTER --> SET_STREAM
    SET_STREAM --> GPU_RES
    GPU_RES --> GPU_OPS
    GPU_OPS --> EXECUTE
    EXECUTE --> EXIT
    EXIT --> SYNC
```

**Sources:** [faiss/python/__init__.py:21-28](), [faiss/python/class_wrappers.py:32-54]()

## Index Factory

The index factory is a domain-specific language (DSL) for creating complex index structures from strings. For details, see [Index Factory](#4.4).

| Factory String | Resulting Index Structure |
|----------------|---------------------------|
| `"Flat"` | `IndexFlatL2` |
| `"IVF1024,Flat"` | `IndexIVFFlat` with 1024 centroids |
| `"IVF4096,PQ8"` | `IndexIVFPQ` with 4096 centroids and 8-byte codes |
| `"PCA64,IVF1024,PQ8"` | `IndexPreTransform` (PCA) wrapping `IndexIVFPQ` |

**Sources:** [faiss/python/class_wrappers.py:18-19](), [faiss/python/extra_wrappers.py:25-58]()

## Memory Management

Python and C++ have different ownership models. Faiss's Python interface manages object lifetimes using a `referenced_objects` list to prevent C++ objects from being deleted while Python still needs them.

Title: Python-C++ Object Reference Tracking
```mermaid
graph TB
    subgraph "Python Objects"
        PY_INDEX["IndexIVF instance<br/>(Python wrapper)"]
        PY_QUANT["IndexFlat instance<br/>(Python wrapper)"]
        REF_LIST["referenced_objects = [quantizer]"]
    end
    
    subgraph "C++ Objects"
        CPP_INDEX["IndexIVF*"]
        CPP_QUANT["IndexFlat*<br/>(quantizer member)"]
    end
    
    PY_INDEX --> CPP_INDEX
    PY_QUANT --> CPP_QUANT
    CPP_INDEX --> CPP_QUANT
    PY_INDEX -- "keeps alive" --> PY_QUANT
    PY_INDEX --> REF_LIST
    REF_LIST --> PY_QUANT
```

**Sources:** [faiss/python/__init__.py:90-137](), [faiss/python/__init__.py:167-200]()

## Contrib Modules

The `contrib/` directory contains high-level utilities for benchmarking, evaluation, and advanced index manipulation. For details, see [Contrib Modules](#4.5).

Key utilities include:
* **Datasets**: Loaders for standard datasets like SIFT1M [faiss/python/extra_wrappers.py:122-125]().
* **Evaluation**: Functions to compute recall and intersection size [faiss/python/extra_wrappers.py:128-140]().
* **Clustering**: High-level wrappers for the `Kmeans` class [faiss/python/class_wrappers.py:72-128]().
* **Sorting**: Optimized bucket sort for large-scale ID management [faiss/python/extra_wrappers.py:147-212]().

**Sources:** [faiss/python/extra_wrappers.py:25-212](), [faiss/python/class_wrappers.py:72-128]()

---

# Page: SWIG Bindings Layer

# SWIG Bindings Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-pull-request.yml](.github/workflows/build-pull-request.yml)
- [.github/workflows/build-release.yml](.github/workflows/build-release.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/retry_build.yml](.github/workflows/retry_build.yml)
- [.gitignore](.gitignore)
- [cmake/link_to_faiss_lib.cmake](cmake/link_to_faiss_lib.cmake)
- [faiss/CMakeLists.txt](faiss/CMakeLists.txt)
- [faiss/impl/ProductAdditiveQuantizer.h](faiss/impl/ProductAdditiveQuantizer.h)
- [faiss/impl/index_read.cpp](faiss/impl/index_read.cpp)
- [faiss/impl/index_write.cpp](faiss/impl/index_write.cpp)
- [faiss/impl/io_macros.h](faiss/impl/io_macros.h)
- [faiss/index_factory.cpp](faiss/index_factory.cpp)
- [faiss/index_io.h](faiss/index_io.h)
- [faiss/python/loader.py](faiss/python/loader.py)
- [faiss/python/python_callbacks.cpp](faiss/python/python_callbacks.cpp)
- [faiss/python/python_callbacks.h](faiss/python/python_callbacks.h)
- [faiss/python/swigfaiss.swig](faiss/python/swigfaiss.swig)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/test_read_index_deserialize.cpp](tests/test_read_index_deserialize.cpp)

</details>



## Purpose and Scope

The SWIG Bindings Layer is the interface generation system that automatically creates Python bindings for Faiss's C++ codebase. It uses SWIG (Simplified Wrapper and Interface Generator) to parse C++ headers and generate wrapper code that exposes C++ classes, functions, and types to Python while handling type conversions, memory management, threading concerns, and exception translation.

This document covers the SWIG interface definition, type mapping system, and binding generation. For information about the higher-level NumPy-friendly Python wrappers that build on these bindings, see [Python Wrappers](4.2). For PyTorch-specific integration, see [PyTorch Integration](4.3).

## Architecture Overview

```mermaid
graph TB
    subgraph "Python User Space"
        USER["User Python Script"]
        NUMPY["NumPy Arrays / PyTorch Tensors"]
    end
    
    subgraph "Python Wrapper Layer (4.2)"
        CLASS_WRAP["class_wrappers.py / loader.py"]
    end
    
    subgraph "SWIG Generated Bindings"
        SWIG_PY["_swigfaiss.so / _swigfaiss_avx2.so"]
        SWIG_WRAPPER["swigfaiss_wrap.cxx (Generated)"]
    end
    
    subgraph "SWIG Interface Definition"
        SWIG_MAIN["swigfaiss.swig"]
        TYPE_MAPS["Type Mappings (std::vector)"]
        GIL_MGMT["GIL Management (Py_BEGIN_ALLOW_THREADS)"]
        DOWNCAST["DOWNCAST macros"]
        PTR_CONV["Pointer Conversion (swig_ptr / rev_swig_ptr)"]
    end
    
    subgraph "C++ Core Space"
        INDEX_H["Index.h / IndexFlat.h / IndexIVF.h"]
        QUANT_H["ProductQuantizer.h / ScalarQuantizer.h"]
        VT_H["VectorTransform.h"]
        UTILS_H["distances.h / heap.h"]
    end
    
    USER --> CLASS_WRAP
    CLASS_WRAP --> SWIG_PY
    NUMPY --> PTR_CONV
    
    SWIG_PY --> SWIG_WRAPPER
    SWIG_WRAPPER --> INDEX_H
    SWIG_WRAPPER --> QUANT_H
    SWIG_WRAPPER --> VT_H
    SWIG_WRAPPER --> UTILS_H
    
    SWIG_MAIN --> TYPE_MAPS
    SWIG_MAIN --> GIL_MGMT
    SWIG_MAIN --> DOWNCAST
    SWIG_MAIN --> PTR_CONV
    
    SWIG_MAIN -.generates.-> SWIG_WRAPPER
    SWIG_MAIN -.generates.-> SWIG_PY
```

**SWIG Bindings Layer System Architecture**

The SWIG layer sits between Python and C++, with the `swigfaiss.swig` definition file generating both Python and C++ wrapper code. The generated `_swigfaiss.so` module provides direct access to C++ functionality.

Sources: [faiss/python/swigfaiss.swig:1-17](), [faiss/python/loader.py:91-158]()

## SWIG Interface File Structure

The main SWIG definition file `swigfaiss.swig` is organized into several logical sections:

- **Header Section**: Defines the module name `swigfaiss` and handles platform-specific macros like `_MSC_VER` for Windows [faiss/python/swigfaiss.swig:17-25]().
- **Verbatim C++ Block**: Includes essential C++ headers (e.g., `IndexFlat.h`, `VectorTransform.h`, `IndexIVF.h`) that SWIG needs to wrap [faiss/python/swigfaiss.swig:67-219]().
- **Exception Handling**: A global `%exception` block that wraps every C++ call to release the Python GIL and translate C++ exceptions to Python [faiss/python/swigfaiss.swig:230-252]().
- **Type Mappings**: Templates for `std::vector` and Faiss-specific structures like `AlignedTable` [faiss/python/swigfaiss.swig:256-324]().

Sources: [faiss/python/swigfaiss.swig:17-324]()

## Type System and Standard Library Mappings

SWIG provides mappings for C++ standard library types and Faiss-specific types to Python equivalents.

### Primitive Type Definitions

Faiss explicitly defines fixed-width integer types in the SWIG interface to ensure cross-platform consistency:

| C++ Type | SWIG Mapping |
|----------|--------------|
| `uint8_t` | `unsigned char` |
| `uint16_t` | `unsigned short` |
| `uint32_t` | `unsigned int` |
| `int64_t` | `long` or `long long` (depending on `SWIGWORDSIZE64`) |
| `size_t` | `uint64_t` |

Sources: [faiss/python/swigfaiss.swig:38-56]()

### Vector Template Instantiations

Standard C++ vectors are exposed to Python as specific named classes:

| C++ Template | Python Class |
|--------------|--------------|
| `std::vector<float>` | `Float32Vector` |
| `std::vector<double>` | `Float64Vector` |
| `std::vector<int64_t>` | `Int64Vector` |
| `std::vector<uint8_t>` | `UInt8Vector` |
| `std::vector<faiss::Index*>` | `IndexPtrVector` |

Sources: [faiss/python/swigfaiss.swig:281-317]()

## Global Interpreter Lock (GIL) Management

Python's Global Interpreter Lock (GIL) must be released during heavy C++ computation to allow multi-threading. The SWIG layer automates this using the `%exception` block.

```mermaid
graph TB
    subgraph "GIL Life Cycle"
        PY_CALL["Python Call"] --> GIL_REL["Py_BEGIN_ALLOW_THREADS"]
        GIL_REL --> CPP_EXEC["Execute C++ logic ($action)"]
        CPP_EXEC --> SUCCESS["Success?"]
        SUCCESS -->|Yes| GIL_ACQ["Py_END_ALLOW_THREADS"]
        SUCCESS -->|No| CATCH["catch(faiss::FaissException)"]
        CATCH --> RESTORE["PyEval_RestoreThread"]
        RESTORE --> THROW["PyErr_SetString"]
    end
```

**GIL Management Flow**

The wrapper uses `Py_BEGIN_ALLOW_THREADS` before the action and `Py_END_ALLOW_THREADS` after. If an exception occurs, the thread state is restored via `PyEval_RestoreThread` before propagating the error to the Python interpreter.

Sources: [faiss/python/swigfaiss.swig:230-252]()

## NumPy Array Integration

Faiss relies on NumPy for data input/output. The SWIG layer provides utilities to bridge NumPy arrays and C++ raw pointers.

### Python to C++: `swig_ptr`

The `swig_ptr` function extracts the memory address of a NumPy array:
1. It validates that the object is a NumPy array using `PyArray_Check` [faiss/python/swigfaiss.swig:1124]().
2. It ensures the array is C-contiguous using `PyArray_ISCONTIGUOUS` [faiss/python/swigfaiss.swig:1129]().
3. It returns a SWIG-wrapped pointer of the appropriate type (e.g., `float*`, `int64_t*`) [faiss/python/swigfaiss.swig:1140-1188]().

### C++ to Python: `rev_swig_ptr`

The `rev_swig_ptr` function creates a NumPy view over C++ memory without copying data. It uses `PyArray_SimpleNewFromData` to wrap a raw pointer and a shape into a `PyObject*` that Python treats as a standard NumPy array.

Sources: [faiss/python/swigfaiss.swig:1119-1189](), [faiss/python/swigfaiss.swig:1223-1245]()

## Polymorphic Type Downcasting

Faiss uses a deep class hierarchy (e.g., `IndexFlat` inherits from `Index`). When a C++ function returns a base `Index*`, SWIG by default wraps it as an `Index` object, losing access to derived-class methods. Faiss solves this with `DOWNCAST` macros.

```mermaid
graph TD
    RET["C++ returns Index*"]
    
    subgraph "Downcast Chain"
        D1["is IndexFlat?"] -->|No| D2["is IndexIVFFlat?"]
        D1 -->|Yes| W1["Wrap as IndexFlat"]
        D2 -->|No| D3["is IndexHNSW?"]
        D2 -->|Yes| W2["Wrap as IndexIVFFlat"]
        D3 -->|No| DEF["Wrap as Index"]
        D3 -->|Yes| W3["Wrap as IndexHNSW"]
    end
```

**Index Downcasting Decision Tree**

The logic uses `dynamic_cast` in C++ to check the runtime type. If successful, it re-wraps the pointer with the specific SWIG type descriptor for the derived class. This is applied to:
- `faiss::Index*` [faiss/python/swigfaiss.swig:734-824]()
- `faiss::IndexBinary*` [faiss/python/swigfaiss.swig:827-851]()
- `faiss::VectorTransform*` [faiss/python/swigfaiss.swig:853-867]()

Sources: [faiss/python/swigfaiss.swig:734-867]()

## SIMD Optimization Loader

Faiss builds multiple variants of the SWIG module, each optimized for different CPU instruction sets (AVX2, AVX512, SVE). The `loader.py` script dynamically selects the best variant at runtime.

1. **Feature Detection**: Uses `numpy._core._multiarray_umath.__cpu_features__` to detect supported instruction sets [faiss/python/loader.py:56-64]().
2. **Preference Order**:
   - `AVX512_SPR` (Sapphire Rapids) -> `swigfaiss_avx512_spr` [faiss/python/loader.py:105-116]()
   - `AVX512` -> `swigfaiss_avx512` [faiss/python/loader.py:117-128]()
   - `AVX2` -> `swigfaiss_avx2` [faiss/python/loader.py:129-140]()
   - `SVE` (ARM) -> `swigfaiss_sve` [faiss/python/loader.py:141-152]()
   - Generic -> `swigfaiss` [faiss/python/loader.py:153-158]()

The environment variable `FAISS_OPT_LEVEL` can be used to override this automatic selection [faiss/python/loader.py:92-102]().

Sources: [faiss/python/loader.py:15-178]()

## Framework Interoperability

To support PyTorch and other frameworks that provide raw memory addresses, Faiss includes explicit integer-to-pointer casting functions.

```cpp
float * cast_integer_to_float_ptr (int64_t x);
uint8_t * cast_integer_to_uint8_ptr (int64_t x);
faiss::idx_t* cast_integer_to_idx_t_ptr (int64_t x);
```

These allow a Python integer (obtained via `tensor.data_ptr()`) to be passed into Faiss C++ functions that expect typed pointers.

Sources: [faiss/python/swigfaiss.swig:1254-1274]()

---

# Page: Python Wrappers

# Python Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [faiss/python/__init__.py](faiss/python/__init__.py)
- [faiss/python/__init__.pyi](faiss/python/__init__.pyi)
- [faiss/python/class_wrappers.py](faiss/python/class_wrappers.py)
- [faiss/python/extra_wrappers.py](faiss/python/extra_wrappers.py)
- [faiss/python/py.typed](faiss/python/py.typed)
- [faiss/utils/sorting.h](faiss/utils/sorting.h)
- [tests/test_graph_based.py](tests/test_graph_based.py)
- [tests/test_search_params.py](tests/test_search_params.py)

</details>



## Purpose and Scope

This page documents the NumPy-friendly Python wrapper layer that makes Faiss indexes and methods convenient to use from Python with NumPy arrays. The wrappers add automatic array conversion, type checking, and reference management on top of the SWIG-generated bindings.

For the underlying SWIG binding generation mechanism, see [SWIG Bindings Layer](#4.1). For PyTorch tensor support, see [PyTorch Integration](#4.3). For string-based index construction, see [Index Factory](#4.4).

## Architecture Overview

```mermaid
graph TB
    USER["User Python Code<br/>numpy arrays"]
    CLASS_WRAP["class_wrappers.py<br/>NumPy-friendly methods"]
    ARRAY_CONV["Array Conversion<br/>swig_ptr / rev_swig_ptr"]
    SWIG_MOD["swigfaiss module<br/>SWIG-generated bindings"]
    CPP["C++ Core<br/>Index classes, algorithms"]
    
    USER --> CLASS_WRAP
    CLASS_WRAP --> ARRAY_CONV
    ARRAY_CONV --> SWIG_MOD
    SWIG_MOD --> CPP
    
    CLASS_WRAP -.reference management.-> SWIG_MOD
```

**Python Wrapper Architecture**: User code interacts with enhanced methods in `class_wrappers.py` that accept NumPy arrays. These wrappers convert arrays to C++ pointers using `swig_ptr()`, call the underlying SWIG-generated C++ methods (suffixed with `_c`), and convert results back with `rev_swig_ptr()`.

Sources: [faiss/python/__init__.py:1-89](), [faiss/python/class_wrappers.py:1-56]()

## Method Wrapping Pattern

The wrapper system follows a consistent pattern: original C++ methods are exposed through SWIG, then replaced with Python methods that handle NumPy arrays automatically.

```mermaid
graph LR
    ORIG["Original C++ Method<br/>Index::search(float*, int64_t*)"]
    SWIG["SWIG Method<br/>Index.search_c(ptr, ptr)"]
    WRAP["Wrapper Method<br/>Index.search(x, k)<br/>accepts numpy arrays"]
    
    ORIG --> SWIG
    SWIG --> WRAP
    WRAP -.calls.-> SWIG
```

**Method Replacement Flow**: The `replace_method()` function renames the original SWIG method by adding `_c` suffix, then installs a replacement that accepts NumPy arrays.

The core replacement function:

```python
def replace_method(the_class, name, replacement, ignore_missing=False):
    """ Replaces a method in a class with another version. The old method
    is renamed to method_name_c (because presumably it was implemented in C) """
    try:
        orig_method = getattr(the_class, name)
    except AttributeError:
        if ignore_missing:
            return
        raise
    if orig_method.__name__ == 'replacement_' + name:
        # replacement was done in parent class
        return
    setattr(the_class, name + '_c', orig_method)
    setattr(the_class, name, replacement)
```

Sources: [faiss/python/class_wrappers.py:56-70]()

## Index Class Wrappers

The `handle_Index()` function wraps all Index subclasses with NumPy-friendly methods for `add()`, `search()`, `train()`, `add_with_ids()`, `range_search()`, and more.

```mermaid
graph TB
    subgraph "Index Wrapper Methods"
        TRAIN["train(x)<br/>shape (n, d), dtype float32"]
        ADD["add(x)<br/>shape (n, d), dtype float32"]
        ADD_IDS["add_with_ids(x, ids)<br/>ids: shape (n,), dtype int64"]
        SEARCH["search(x, k)<br/>returns (distances, labels)"]
        RANGE["range_search(x, radius)<br/>returns RangeSearchResult"]
        RECONSTRUCT["reconstruct(key)<br/>returns vector of shape (d,)"]
        RECONSTRUCT_N["reconstruct_n(i0, ni)<br/>returns array shape (ni, d)"]
    end
    
    subgraph "Array Handling"
        CHECK["np.ascontiguousarray<br/>enforce contiguity"]
        CONVERT["swig_ptr(arr)<br/>get C++ pointer"]
        VALIDATE["assert shape and dtype"]
    end
    
    TRAIN --> CHECK
    ADD --> CHECK
    SEARCH --> CHECK
    CHECK --> VALIDATE
    VALIDATE --> CONVERT
```

**Index Method Signatures**: Each wrapper method accepts NumPy arrays with specific shape and dtype requirements. The wrappers enforce contiguity, validate dimensions, convert to C++ pointers, call the underlying `_c` method, and package results as NumPy arrays.

Key wrapper example for `search()`:

```python
def replacement_search(self, x, k, params=None):
    n, d = x.shape
    x = np.ascontiguousarray(x, dtype='float32')
    assert d == self.d
    distances = np.empty((n, k), dtype=np.float32)
    labels = np.empty((n, k), dtype=np.int64)
    if params is None:
        self.search_c(n, swig_ptr(x), k, swig_ptr(distances), swig_ptr(labels))
    else:
        self.search_params_c(n, swig_ptr(x), k, params, swig_ptr(distances), swig_ptr(labels))
    return distances, labels
```

Sources: [faiss/python/class_wrappers.py:207-398]()

## Quantizer Wrappers

The `handle_Quantizer()` function wraps quantizer classes (ProductQuantizer, ResidualQuantizer, LocalSearchQuantizer, etc.) with methods for training, encoding, and decoding.

| Method | Input | Output | Purpose |
|--------|-------|--------|---------|
| `train(x)` | `(n, d)` float32 | None | Train quantizer on vectors |
| `compute_codes(x)` | `(n, d)` float32 | `(n, code_size)` uint8 | Encode vectors to codes |
| `decode(codes)` | `(n, code_size)` uint8 | `(n, d)` float32 | Reconstruct vectors from codes |

The wrapper enforces that codes are `uint8` without automatic conversion to avoid ambiguity:

```python
def _check_dtype_uint8(codes):
    if codes.dtype != 'uint8':
        raise TypeError("Input argument %s must be ndarray of dtype "
                        " uint8, but found %s" % ("codes", codes.dtype))
    return np.ascontiguousarray(codes)
```

Sources: [faiss/python/class_wrappers.py:38-43](), [faiss/python/class_wrappers.py:147-204]()

## VectorTransform Wrappers

The `handle_VectorTransform()` function wraps transformation classes (PCAMatrix, OPQMatrix, NormalizationTransform, etc.) with `apply()`, `reverse_transform()`, and `vt_train()` methods.

```mermaid
graph LR
    INPUT["Input vectors<br/>(n, d_in) float32"]
    VT["VectorTransform<br/>apply(x)"]
    OUTPUT["Transformed vectors<br/>(n, d_out) float32"]
    REVERSE["reverse_transform(x)<br/>inverse operation"]
    
    INPUT --> VT
    VT --> OUTPUT
    OUTPUT -.optional.-> REVERSE
    REVERSE -.approx.-> INPUT
```

**VectorTransform Operations**: The `apply()` method transforms input vectors from dimension `d_in` to `d_out`. Some transforms support `reverse_transform()` for approximate inversion.

Sources: [faiss/python/class_wrappers.py:417-478]()

## Clustering Wrappers

The `handle_Clustering()` function wraps the `Clustering` class, which performs k-means clustering using a provided index for assignment.

```python
def replacement_train(self, x, index, weights=None):
    """Perform clustering on a set of vectors. The index is used for assignment."""
    n, d = x.shape
    x = np.ascontiguousarray(x, dtype='float32')
    assert d == self.d
    if weights is not None:
        weights = np.ascontiguousarray(weights, dtype='float32')
        assert weights.shape == (n, )
        self.train_c(n, swig_ptr(x), index, swig_ptr(weights))
    else:
        self.train_c(n, swig_ptr(x), index)
```

The clustering object maintains centroids that can be accessed as `clustering.centroids`, which is automatically converted to a NumPy array of shape `(k, d)`.

Sources: [faiss/python/class_wrappers.py:72-126]()

## Extra Wrappers and Utilities

The `extra_wrappers.py` module provides high-level utility functions that wrap underlying C++ kernels for common tasks.

| Function | Description |
|----------|-------------|
| `knn(xq, xb, k)` | Brute-force k-nearest neighbors between two matrices. |
| `pairwise_distances(xq, xb)` | Computes the full distance matrix between two sets of vectors. |
| `kmin(array, k)` | Returns k smallest values and indices for each row of an array. |
| `normalize_L2(x)` | In-place L2 normalization of vectors. |
| `bucket_sort(tab)` | Indirect bucket sort for integer arrays. |

Sources: [faiss/python/extra_wrappers.py:25-177]()

## Array Conversion Utilities

The conversion layer bridges NumPy arrays and C++ pointers using functions defined in the SWIG interface and exposed through the loader module.

```mermaid
graph TB
    subgraph "NumPy to C++"
        NP_ARR["NumPy Array<br/>np.ndarray"]
        CONTIG["np.ascontiguousarray<br/>enforce C-contiguous"]
        SWIG_PTR["swig_ptr(arr)<br/>extract data pointer"]
        CPP_PTR["C++ Pointer<br/>float*, int64_t*, uint8_t*"]
        
        NP_ARR --> CONTIG
        CONTIG --> SWIG_PTR
        SWIG_PTR --> CPP_PTR
    end
    
    subgraph "C++ to NumPy"
        CPP_PTR2["C++ Pointer + size"]
        REV_SWIG["rev_swig_ptr(ptr, size)<br/>wrap pointer"]
        VIEW["NumPy Array View<br/>no copy"]
        COPY["array.copy()<br/>optional"]
        
        CPP_PTR2 --> REV_SWIG
        REV_SWIG --> VIEW
        VIEW -.user choice.-> COPY
    end
```

**Bidirectional Array Conversion**: `swig_ptr()` extracts the data pointer from contiguous NumPy arrays for passing to C++. `rev_swig_ptr()` wraps C++ pointers as NumPy array views without copying data.

Sources: [faiss/python/class_wrappers.py:9-19](), [faiss/python/extra_wrappers.py:33-34]()

## Reference Management

Python must keep references to objects that C++ code points to, preventing premature garbage collection. This is handled through the `referenced_objects` field.

```mermaid
graph TB
    PY_INDEX["Python Index Object<br/>e.g., IndexIVFFlat"]
    PY_QUANT["Python Quantizer Object<br/>e.g., IndexFlatL2"]
    CPP_INDEX["C++ IndexIVFFlat<br/>holds Index* quantizer"]
    
    PY_INDEX -->|"referenced_objects = [quantizer]"| PY_QUANT
    PY_INDEX -.C++ pointer.-> CPP_INDEX
    CPP_INDEX -.holds pointer.-> PY_QUANT
```

**Reference Management Strategy**: When Python objects contain C++ pointers to other Python objects, the wrapper adds those objects to a `referenced_objects` list to prevent garbage collection.

Example from `__init__.py`:

```python
def add_ref_in_constructor(the_class, parameter_no):
    # adds a reference to parameter parameter_no in self
    original_init = the_class.__init__
    def replacement_init(self, *args):
        original_init(self, *args)
        self.referenced_objects = [args[parameter_no]]
    # ... logic for multiple params ...
    the_class.__init__ = replacement_init

# Applied to ensure quantizer isn't garbage collected
add_ref_in_constructor(IndexIVFFlat, 0)  # parameter 0 is the quantizer
```

Sources: [faiss/python/__init__.py:101-165](), [faiss/python/__init__.py:174-228]()

## Specialized Wrapper Categories

### Binary Index Wrappers

Binary indexes work with `uint8` arrays where each byte represents 8 binary dimensions. The `handle_IndexBinary()` function wraps these with similar patterns to float indexes but enforces `dtype=uint8`.

Sources: [faiss/python/class_wrappers.py:399-415]()

### IDSelector Wrappers

The `handle_IDSelectorSubset()` function wraps ID selector classes that filter search results based on vector IDs.

```python
def handle_IDSelectorSubset(the_class, class_owns=True, force_int64=True):
    def replacement_init(self, indices):
        indices = np.ascontiguousarray(indices, dtype='int64' if force_int64 else None)
        # ... logic to keep reference ...
        self.__init___c(n, swig_ptr(indices))
```

Sources: [faiss/python/class_wrappers.py:480-509](), [faiss/python/__init__.py:45-47]()

## Initialization and Registration

The module initialization process in `__init__.py` automatically wraps all Index subclasses:

```python
# Apply wrappers to all Index subclasses
for symbol in dir(this_module):
    obj = getattr(this_module, symbol)
    if inspect.isclass(obj):
        the_class = obj
        if issubclass(the_class, Index):
            class_wrappers.handle_Index(the_class)
        # ... other subclasses ...
```

This ensures all index types, regardless of when they're defined, receive the NumPy-friendly interface.

Sources: [faiss/python/__init__.py:59-88]()

---

# Page: PyTorch Integration

# PyTorch Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contrib/README.md](contrib/README.md)
- [contrib/big_batch_search.py](contrib/big_batch_search.py)
- [contrib/client_server.py](contrib/client_server.py)
- [contrib/clustering.py](contrib/clustering.py)
- [contrib/rpc.py](contrib/rpc.py)
- [contrib/torch/clustering.py](contrib/torch/clustering.py)
- [contrib/torch/quantization.py](contrib/torch/quantization.py)
- [contrib/torch_utils.py](contrib/torch_utils.py)
- [faiss/gpu/test/torch_test_contrib_gpu.py](faiss/gpu/test/torch_test_contrib_gpu.py)
- [tests/test_contrib_with_scipy.py](tests/test_contrib_with_scipy.py)
- [tests/torch_test_contrib.py](tests/torch_test_contrib.py)
- [tests/torch_test_neural_net.py](tests/torch_test_neural_net.py)

</details>



This page documents Faiss's PyTorch integration layer, which enables seamless use of PyTorch tensors with Faiss indexes. For general Python usage with NumPy arrays, see [Python Wrappers](#4.2). For GPU-specific functionality, see [GPU Architecture and Memory Management](#6.1).

## Purpose and Scope

The PyTorch integration allows Faiss indexes to accept PyTorch tensors as input and output, supporting both CPU and GPU tensors. This integration provides:

- Zero-copy data sharing between PyTorch and Faiss.
- Automatic GPU stream synchronization for GPU indexes. [contrib/torch_utils.py:12-15]()
- Support for multiple data types (float32, float16, bfloat16, int8, int32, int64, uint8). [contrib/torch_utils.py:36-82]()
- Backward compatibility with NumPy arrays after importing the module. [contrib/torch_utils.py:17-19]()

The integration is implemented in [contrib/torch_utils.py]() and extends the existing NumPy-based Python interface by patching the `faiss.Index` class hierarchy. [contrib/torch_utils.py:603-611]()

Sources: [contrib/torch_utils.py:1-22](), [contrib/torch_utils.py:603-611]()

## Architecture Overview

The PyTorch integration is a thin wrapper layer that sits on top of the NumPy-based Python interface. When imported, it patches index methods to detect and handle PyTorch tensors while maintaining full compatibility with NumPy arrays.

Title: Method Resolution and Interoperability
```mermaid
graph TB
    USER["User Code"]
    TORCH_TENSOR["PyTorch Tensors<br/>torch.Tensor"]
    NP_ARRAY["NumPy Arrays<br/>np.ndarray"]
    
    TORCH_METHODS["torch_replacement_*<br/>Methods in torch_utils.py"]
    NP_METHODS["replacement_*<br/>Methods in class_wrappers.py"]
    
    PTR_CONV["Pointer Conversion<br/>swig_ptr_from_*Tensor"]
    SWIG_PTR["swig_ptr<br/>NumPy pointer conversion"]
    
    STREAM_MGR["using_stream<br/>GPU stream coordination"]
    
    GPU_RES["GpuResources<br/>GPU memory and streams"]
    INDEX_CPP["C++ Index Implementation<br/>add_ex, search_ex, train_ex"]
    
    USER --> TORCH_TENSOR
    USER --> NP_ARRAY
    
    TORCH_TENSOR --> TORCH_METHODS
    NP_ARRAY --> TORCH_METHODS
    
    TORCH_METHODS -->|"type(x) is np.ndarray"| NP_METHODS
    TORCH_METHODS -->|"type(x) is torch.Tensor"| PTR_CONV
    
    NP_METHODS --> SWIG_PTR
    
    PTR_CONV --> STREAM_MGR
    SWIG_PTR --> INDEX_CPP
    STREAM_MGR --> GPU_RES
    STREAM_MGR --> INDEX_CPP
    
    GPU_RES --> INDEX_CPP
```

**Method Resolution Chain:**
1. User calls index method (e.g., `index.add(tensor)`). [contrib/torch_utils.py:140]()
2. `torch_replacement_add` checks input type. [contrib/torch_utils.py:141]()
3. If NumPy array: forward to `add_numpy` (the original NumPy wrapper). [contrib/torch_utils.py:143]()
4. If PyTorch tensor: convert pointer and call C++ implementation (`add_ex`). [contrib/torch_utils.py:149-166]()
5. For GPU tensors: synchronize streams via `using_stream` context manager. [contrib/torch_utils.py:162-163]()

Sources: [contrib/torch_utils.py:117-133](), [contrib/torch_utils.py:139-167]()

## Pointer Conversion System

The core of the PyTorch integration is a set of functions that extract raw pointers from PyTorch tensors, enabling zero-copy operation between PyTorch and Faiss.

### Pointer Conversion Functions

Title: PyTorch to Faiss SWIG Pointer Mapping
```mermaid
graph LR
    FLOAT32["torch.float32<br/>Tensor"]
    FLOAT16["torch.float16<br/>Tensor"]
    BFLOAT16["torch.bfloat16<br/>Tensor"]
    INT32["torch.int32<br/>Tensor"]
    INT64["torch.int64<br/>Tensor"]
    UINT8["torch.uint8<br/>Tensor"]
    
    PTR_FLOAT["swig_ptr_from_FloatTensor<br/>cast_integer_to_float_ptr"]
    PTR_HALF["swig_ptr_from_HalfTensor<br/>cast_integer_to_void_ptr"]
    PTR_BF16["swig_ptr_from_BFloat16Tensor<br/>cast_integer_to_void_ptr"]
    PTR_INT["swig_ptr_from_IntTensor<br/>cast_integer_to_int_ptr"]
    PTR_IDX["swig_ptr_from_IndicesTensor<br/>cast_integer_to_idx_t_ptr"]
    PTR_U8["swig_ptr_from_UInt8Tensor<br/>cast_integer_to_uint8_ptr"]
    
    FAISS_PTR["SWIG-wrapped C++ pointer"]
    
    FLOAT32 --> PTR_FLOAT
    FLOAT16 --> PTR_HALF
    BFLOAT16 --> PTR_BF16
    INT32 --> PTR_INT
    INT64 --> PTR_IDX
    UINT8 --> PTR_U8
    
    PTR_FLOAT --> FAISS_PTR
    PTR_HALF --> FAISS_PTR
    PTR_BF16 --> FAISS_PTR
    PTR_INT --> FAISS_PTR
    PTR_IDX --> FAISS_PTR
    PTR_U8 --> FAISS_PTR
```

Each conversion function:
1. Validates tensor is contiguous. [contrib/torch_utils.py:38]()
2. Validates tensor dtype matches expected type. [contrib/torch_utils.py:39]()
3. Extracts the storage data pointer: `x.untyped_storage().data_ptr()`. [contrib/torch_utils.py:41]()
4. Adjusts for storage offset: `data_ptr + x.storage_offset() * element_size`. [contrib/torch_utils.py:41]()
5. Casts the integer pointer to appropriate SWIG type using `faiss.cast_integer_to_*_ptr`. [contrib/torch_utils.py:40]()

| Tensor Type | Function | SWIG Cast Function | Offset Multiplier |
|-------------|----------|-------------------|-------------------|
| `torch.float32` | `swig_ptr_from_FloatTensor` | `cast_integer_to_float_ptr` | 4 bytes |
| `torch.float16` | `swig_ptr_from_HalfTensor` | `cast_integer_to_void_ptr` | 2 bytes |
| `torch.bfloat16` | `swig_ptr_from_BFloat16Tensor` | `cast_integer_to_void_ptr` | 2 bytes |
| `torch.int32` | `swig_ptr_from_IntTensor` | `cast_integer_to_int_ptr` | 4 bytes |
| `torch.int64` | `swig_ptr_from_IndicesTensor` | `cast_integer_to_idx_t_ptr` | 8 bytes |
| `torch.uint8` | `swig_ptr_from_UInt8Tensor` | `cast_integer_to_uint8_ptr` | 1 byte |

Sources: [contrib/torch_utils.py:36-83]()

## GPU Stream Synchronization

For GPU tensors, Faiss operations must execute on the same CUDA stream as PyTorch to ensure correct ordering of operations. The `using_stream` context manager handles this coordination. [contrib/torch_utils.py:89-115]()

Title: Stream Synchronization Data Flow
```mermaid
graph TB
    PYTORCH_OP["PyTorch Operation<br/>torch.cuda.current_stream()"]
    CONTEXT["using_stream context manager"]
    
    GET_STREAM["Get PyTorch CUDA stream<br/>pytorch_stream.cuda_stream"]
    CAST_STREAM["Cast to cudaStream_t<br/>cast_integer_to_cudastream_t"]
    
    SAVE_STATE["Save GpuResources state<br/>prior_dev, prior_stream"]
    SET_STREAM["Set Faiss stream<br/>res.setDefaultStream(device, stream)"]
    
    FAISS_OP["Faiss GPU Operation<br/>add, search, train"]
    
    RESTORE["Restore GpuResources state<br/>res.setDefaultStream(prior_dev, prior_stream)"]
    
    PYTORCH_OP --> CONTEXT
    CONTEXT --> GET_STREAM
    GET_STREAM --> CAST_STREAM
    CAST_STREAM --> SAVE_STATE
    SAVE_STATE --> SET_STREAM
    SET_STREAM --> FAISS_OP
    FAISS_OP --> RESTORE
```

The context manager ensures:
- Faiss uses the same CUDA stream as PyTorch. [contrib/torch_utils.py:108]()
- Stream state is properly restored after the operation. [contrib/torch_utils.py:114]()
- Operations from both frameworks execute in the correct order. [contrib/torch_utils.py:14-15]()

**Usage Pattern:**
```python
# Internal usage in torch_replacement_add
with using_stream(self.getResources()):
    self.add_ex(n, x_ptr, numeric_type)
```

Sources: [contrib/torch_utils.py:89-115](), [contrib/torch_utils.py:162-163]()

## Index Method Overrides

The PyTorch integration replaces standard index methods with versions that handle both tensor types.

### Method Replacement Strategy

Title: Method Dispatch Logic
```mermaid
graph TD
    METHOD["Index Method Call<br/>e.g., index.add(x)"]
    
    TYPE_CHECK{"Check input type"}
    
    NP_PATH["Forward to NumPy method<br/>self.add_numpy(x)"]
    TORCH_PATH["Process PyTorch tensor"]
    
    ASSERT_TENSOR["assert type(x) is torch.Tensor"]
    GET_SHAPE["Extract shape: n, d = x.shape"]
    VALIDATE["assert d == self.d"]
    
    CONVERT_PTR["Convert to pointer<br/>swig_ptr_from_*Tensor(x)"]
    
    CPU_CHECK{"Is tensor on GPU?"}
    
    CPU_CALL["Direct C++ call<br/>self.add_ex(n, x_ptr)"]
    GPU_CALL["GPU path with stream sync"]
    
    CHECK_GPU_IDX{"Has getDevice()?"}
    STREAM_SYNC["with using_stream(self.getResources()):<br/>    self.add_ex(n, x_ptr)"]
    
    METHOD --> TYPE_CHECK
    
    TYPE_CHECK -->|"np.ndarray"| NP_PATH
    TYPE_CHECK -->|"torch.Tensor"| TORCH_PATH
    
    TORCH_PATH --> ASSERT_TENSOR
    ASSERT_TENSOR --> GET_SHAPE
    GET_SHAPE --> VALIDATE
    VALIDATE --> CONVERT_PTR
    
    CONVERT_PTR --> CPU_CHECK
    
    CPU_CHECK -->|"CPU tensor"| CPU_CALL
    CPU_CHECK -->|"GPU tensor"| GPU_CALL
    
    GPU_CALL --> CHECK_GPU_IDX
    CHECK_GPU_IDX --> STREAM_SYNC
```

### Replaced Methods Table

| Method | Replacement Function | Supports Tensors | Supports NumPy |
|--------|---------------------|------------------|----------------|
| `add` | `torch_replacement_add` | ✓ (CPU/GPU) | ✓ |
| `add_with_ids` | `torch_replacement_add_with_ids` | ✓ (CPU/GPU) | ✓ |
| `search` | `torch_replacement_search` | ✓ (CPU/GPU) | ✓ |
| `train` | `torch_replacement_train` | ✓ (CPU/GPU) | ✓ |
| `assign` | `torch_replacement_assign` | ✓ (CPU/GPU) | ✓ |
| `reconstruct` | `torch_replacement_reconstruct` | ✓ (CPU/GPU) | ✓ |
| `reconstruct_n` | `torch_replacement_reconstruct_n` | ✓ (CPU/GPU) | ✓ |
| `update_vectors` | `torch_replacement_update_vectors` | ✓ (CPU/GPU) | ✓ |
| `sa_encode` | `torch_replacement_sa_encode` | ✓ (CPU/GPU) | ✓ |
| `sa_decode` | `torch_replacement_sa_decode` | ✓ (CPU/GPU) | ✓ |
| `search_and_reconstruct` | `torch_replacement_search_and_reconstruct` | ✓ (CPU/GPU) | ✓ |
| `search_preassigned` | `torch_replacement_search_preassigned` | ✓ (CPU/GPU) | ✓ |
| `range_search` | `torch_replacement_range_search` | ✓ (CPU only) | ✓ |
| `remove_ids` | `torch_replacement_remove_ids` | ✗ (NumPy only) | ✓ |

Sources: [contrib/torch_utils.py:139-600]()

## Module Initialization and Method Patching

When `torch_utils` is imported, it automatically patches all `Index` subclasses in the `faiss` module to add PyTorch support. [contrib/torch_utils.py:603-611]()

**Initialization Flow:**
1. Import iterates over all symbols in `faiss` module. [contrib/torch_utils.py:604]()
2. Identifies all classes that inherit from `faiss.Index`. [contrib/torch_utils.py:606]()
3. For each class, calls `handle_torch_Index(the_class)`. [contrib/torch_utils.py:607]()
4. `handle_torch_Index` replaces methods using `torch_replace_method`. [contrib/torch_utils.py:576-600]()
5. Original NumPy methods are preserved as `method_name_numpy`. [contrib/torch_utils.py:131]()
6. New torch methods are set as the default. [contrib/torch_utils.py:132]()

Sources: [contrib/torch_utils.py:117-133](), [contrib/torch_utils.py:603-611]()

## Supported Data Types and Operations

### Input Data Types

Title: Data Type and Kernel Dispatch
```mermaid
graph LR
    subgraph "Training and Adding Vectors"
        TRAIN_F32["torch.float32"]
        TRAIN_F16["torch.float16"]
    end
    
    subgraph "Searching"
        SEARCH_F32["torch.float32"]
        SEARCH_F16["torch.float16"]
    end
    
    subgraph "IDs"
        IDS_I64["torch.int64"]
    end
    
    subgraph "Codes"
        CODES_U8["torch.uint8"]
    end
    
    TRAIN_F32 --> |"add, train"| C_ADD["add_ex(n, x_ptr, Float32)"]
    TRAIN_F16 --> |"add, train"| C_ADD_F16["add_ex(n, x_ptr, Float16)"]
    
    SEARCH_F32 --> |"search"| C_SEARCH["search_ex(n, x_ptr, Float32, k, D, I)"]
    SEARCH_F16 --> |"search"| C_SEARCH_F16["search_ex(n, x_ptr, Float16, k, D, I)"]
    
    IDS_I64 --> |"add_with_ids"| C_ADD_IDS["add_with_ids_ex(n, x_ptr, type, ids_ptr)"]
    
    CODES_U8 --> |"sa_encode/decode"| C_SA["sa_encode_c/sa_decode_c"]
```

Sources: [contrib/torch_utils.py:139-167](), [contrib/torch_utils.py:231-258](), [contrib/torch_utils.py:517-544]()

## GPU-Specific Functions

The integration also provides PyTorch-enabled versions of standalone GPU functions for brute-force operations.

### `knn_gpu` Function

Performs k-nearest neighbor search on GPU without building an index. [contrib/torch_utils.py:662-756]()

**Supported configurations:**
- Query and database tensors can be row-major or column-major. [contrib/torch_utils.py:677-686]()
- Supports float32, float16, and bfloat16 for vectors. [contrib/torch_utils.py:688-693]()
- Supports int32 and int64 for indices output. [contrib/torch_utils.py:701-706]()
- Output distances are always float32. [contrib/torch_utils.py:700]()

Sources: [contrib/torch_utils.py:662-756]()

### `pairwise_distance_gpu` Function

Computes all pairwise distances between query and database vectors. [contrib/torch_utils.py:764-836]()

**Key difference from `knn_gpu`:**
- Returns full distance matrix (nq × nb) instead of top-k. [contrib/torch_utils.py:794]()
- Sets `args.k = -1` to signal pairwise mode. [contrib/torch_utils.py:821]()
- Only requires distance output, not indices. [contrib/torch_utils.py:822]()

Sources: [contrib/torch_utils.py:764-836]()

## Standalone `knn` Function (CPU)

For CPU tensors, a torch-enabled version of `faiss.knn` is provided. [contrib/torch_utils.py:615-656]()

Title: CPU KNN Dispatch
```mermaid
graph LR
    XQ_XB["PyTorch CPU Tensors<br/>xq, xb"]
    
    CONVERT["Convert to pointers:<br/>swig_ptr_from_FloatTensor"]
    
    ALLOC_OUT["Allocate outputs:<br/>D, I = torch.empty(...)"]
    
    CALL_KERN{"metric type?"}
    
    L2["faiss.knn_L2sqr<br/>(xq_ptr, xb_ptr, d, nq, nb, k, D_ptr, I_ptr)"]
    IP["faiss.knn_inner_product<br/>(xq_ptr, xb_ptr, d, nq, nb, k, D_ptr, I_ptr)"]
    EXTRA["faiss.knn_extra_metrics<br/>(xq_ptr, xb_ptr, d, nq, nb, metric, arg, k, D_ptr, I_ptr)"]
    
    RESULT["Return D, I"]
    
    XQ_XB --> CONVERT
    CONVERT --> ALLOC_OUT
    ALLOC_OUT --> CALL_KERN
    
    CALL_KERN -->|"METRIC_L2"| L2
    CALL_KERN -->|"METRIC_INNER_PRODUCT"| IP
    CALL_KERN -->|"other"| EXTRA
    
    L2 --> RESULT
    IP --> RESULT
    EXTRA --> RESULT
```

Sources: [contrib/torch_utils.py:615-656]()

## Output Tensor Allocation

For methods that produce outputs (like `search`), the PyTorch integration handles allocation automatically if not provided. [contrib/torch_utils.py:259-309]()

### Automatic Allocation Logic

Title: Output Tensor Allocation Logic
```mermaid
graph TD
    SEARCH["search method called"]
    
    CHECK_D{"D provided?"}
    CHECK_I{"I provided?"}
    
    ALLOC_D["D = torch.empty(n, k,<br/>device=x.device,<br/>dtype=torch.float32)"]
    ALLOC_I["I = torch.empty(n, k,<br/>device=x.device,<br/>dtype=torch.int64)"]
    
    VALIDATE_D["Validate D.shape == (n, k)"]
    VALIDATE_I["Validate I.shape == (n, k)"]
    
    USE_D["Use provided D"]
    USE_I["Use provided I"]
    
    SEARCH --> CHECK_D
    CHECK_D -->|"No"| ALLOC_D
    CHECK_D -->|"Yes"| VALIDATE_D
    VALIDATE_D --> USE_D
    
    SEARCH --> CHECK_I
    CHECK_I -->|"No"| ALLOC_I
    CHECK_I -->|"Yes"| VALIDATE_I
    VALIDATE_I --> USE_I
    
    ALLOC_D --> USE_D
    ALLOC_I --> USE_I
```

Sources: [contrib/torch_utils.py:259-309]()

## Limitations and Considerations

### Current Implementation Constraints

| Feature | Status | Notes |
|---------|--------|-------|
| `remove_ids` with tensors | ✗ Not implemented | Must use NumPy arrays. [contrib/torch_utils.py:444-453]() |
| `range_search` with GPU tensors | ✗ Not implemented | CPU tensors only. [contrib/torch_utils.py:311-343]() |
| Mixed NumPy/Torch inputs | ✗ Not supported | All inputs must be uniform. [contrib/torch_utils.py:17-19]() |
| Non-contiguous tensors | ✗ Not supported | Checked via `x.is_contiguous()`. [contrib/torch_utils.py:38]() |

Sources: [contrib/torch_utils.py:1-40](), [contrib/torch_utils.py:444-453]()

---

# Page: Index Factory

# Index Factory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [faiss/CMakeLists.txt](faiss/CMakeLists.txt)
- [faiss/factory_tools.cpp](faiss/factory_tools.cpp)
- [faiss/factory_tools.h](faiss/factory_tools.h)
- [faiss/impl/index_read.cpp](faiss/impl/index_read.cpp)
- [faiss/impl/index_write.cpp](faiss/impl/index_write.cpp)
- [faiss/impl/io_macros.h](faiss/impl/io_macros.h)
- [faiss/index_factory.cpp](faiss/index_factory.cpp)
- [faiss/index_factory.h](faiss/index_factory.h)
- [faiss/index_io.h](faiss/index_io.h)
- [faiss/python/swigfaiss.swig](faiss/python/swigfaiss.swig)
- [faiss/utils/AlignedTable.h](faiss/utils/AlignedTable.h)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/test_factory.py](tests/test_factory.py)
- [tests/test_factory_tools.cpp](tests/test_factory_tools.cpp)
- [tests/test_read_index_deserialize.cpp](tests/test_read_index_deserialize.cpp)

</details>



The Index Factory provides a string-based interface for creating Faiss indexes from textual descriptions. It allows users to specify complex index configurations using a concise, human-readable syntax that gets parsed into the appropriate C++ index objects. This system simplifies index construction by eliminating the need to manually instantiate and configure multiple index components.

For information about the underlying index types and their implementations, see [Index Base Classes and Hierarchy](3.1). For details about specific quantization methods referenced in factory strings, see [Quantization Methods](3.4).

## Overview

The Index Factory provides two main entry points: `index_factory(d, description, metric)` at [faiss/index_factory.cpp:685]() for float indexes and `index_binary_factory(d, description)` at [faiss/index_factory.cpp:931]() for binary indexes. Both functions delegate to `index_factory_sub()` at [faiss/index_factory.cpp:692](), which implements a recursive parser using `std::regex` for pattern matching.

The parser processes the description string in multiple passes, handling composition operators (commas), wrapper indexes (IDMap, Refine), and nested specifications (parentheses) before delegating to specialized parsing functions for specific index types.

```mermaid
graph TD
    UserCall["index_factory(d, 'IVF1024,PQ64', METRIC_L2)"]
    FactorySub["index_factory_sub(d, description, metric)"]
    
    CommaCheck{{"Contains comma?"}}
    ParenCheck{{"Contains parentheses?"}}
    
    PreTransform["IndexPreTransform creation"]
    ParseVT["parse_VectorTransform()"]
    
    ParseIVF["parse_coarse_quantizer()<br/>parse_IndexIVF()"]
    ParseHNSW["parse_IndexHNSW()"]
    ParseOther["parse_other_indexes()"]
    
    FixIVF["fix_ivf_fields()"]
    Result["Configured Index*"]
    
    UserCall --> FactorySub
    FactorySub --> CommaCheck
    CommaCheck -->|"Yes, split"| PreTransform
    CommaCheck -->|"No"| ParenCheck
    
    PreTransform --> ParseVT
    ParseVT --> FactorySub
    
    ParenCheck -->|"Extract nested"| FactorySub
    ParenCheck -->|"No"| ParseIVF
    
    ParseIVF --> FixIVF
    FixIVF --> Result
    ParseHNSW --> Result
    ParseOther --> Result
```

**Index Factory Processing Flow**

The factory implements a multi-pass parser that first handles high-level composition (IDMap, Refine), then extracts `VectorTransforms`, processes parentheses for nested specs, and finally delegates to type-specific parsers.

Sources: [faiss/index_factory.cpp:685-794](), [faiss/index_factory.h:17-31]()

## String Syntax and Grammar

Index factory strings follow a structured grammar where components are separated by commas and parameters are specified within tokens. The parser at [faiss/index_factory.cpp:692-794]() processes these from left to right with special handling for specific patterns.

### Basic Syntax Elements

| Component | Pattern | Parsed By | Example | Resulting Class |
|-----------|---------|-----------|---------|-----------------|
| Flat Index | `Flat` | `parse_other_indexes()` | `Flat` | `IndexFlat` |
| IVF Index | `IVF([0-9]+[kM]?)` | `parse_coarse_quantizer()` | `IVF1024` | Creates `IndexFlat` quantizer |
| HNSW Index | `HNSW([0-9]+)` | Pattern at line 757 | `HNSW32` | Delegates to `parse_IndexHNSW()` |
| PQ Encoding | `PQ([0-9]+)(x[0-9]+)?` | `parse_IndexIVF()` at line 354 | `PQ64` or `PQ64x8` | `IndexPQ`, `IndexIVFPQ` |
| SQ Encoding | `(SQ4\|SQ8\|SQfp16\|...)` | Uses `sq_types` map at line 150 | `SQ8` | `IndexScalarQuantizer` |

### Advanced Syntax Features

**Multipliers** (parsed by `parse_nlist()` at [faiss/index_factory.cpp:242-253]()):
- `1k` → 1024
- `1M` → 1048576
- Used in: `IVF1k,Flat`, `IVF4M,PQ32`

**Parentheses** (processed at [faiss/index_factory.cpp:715-738]()):
- Syntax: `IVF1024(Index0),Flat`
- Extracts nested specs using `find_matching_parentheses()` at [faiss/index_factory.cpp:86-115]()
- Stores in `parenthesis_indexes` vector
- References by number in main spec

**Refinement** (handled at [faiss/index_factory.cpp:698-707]()):
- Prefix: `R` for refinement
- `IVF1024,PQ64,RFlat` → `IndexRefineFlat` wrapping `IndexIVFPQ`
- `IVF1024,PQ64,Refine(IVF256,PQ32)` → `IndexRefine` with custom refiner

**Normalization suffixes** (for Additive Quantizers at [faiss/index_factory.cpp:162-171]()):
- `_Nfloat`, `_Nqint8`, `_Nqint4` specify search type
- Example: `RQ8x8_Nqint8` uses quantized norm for search

Sources: [faiss/index_factory.cpp:242-253](), [faiss/index_factory.cpp:150-160](), [faiss/index_factory.cpp:354-366](), [faiss/index_factory.cpp:698-738]()

## Parsing Architecture

The factory implements a multi-stage parser where `index_factory_sub()` coordinates the process. The function signature is `Index* index_factory_sub(int d, const std::string& description, MetricType mt, std::vector<std::unique_ptr<Index>>& parenthesis_indexes)` at [faiss/index_factory.cpp:692]().

```mermaid
graph TD
    Entry["index_factory_sub(d, desc, mt, paren_idxs)"]
    
    IDMapCheck{{"Ends with ',IDMap2'<br/>or ',IDMap'?"}}
    RefineCheck{{"Contains ',R'<br/>refine pattern?"}}
    CommaCheck{{"Contains comma<br/>for composition?"}}
    ParenCheck{{"Contains '(' )?"}}
    
    IDMapWrap["Recursive call<br/>wrap in IndexIDMap"]
    RefineWrap["Split at ',R'<br/>create IndexRefine"]
    VTSplit["Split at first comma<br/>parse_VectorTransform()<br/>create IndexPreTransform"]
    
    ParenExtract["find_matching_parentheses()<br/>recursive parse<br/>store in parenthesis_indexes"]
    
    HNSWMatch{{"re_match 'HNSW([0-9]+)'"}}
    NSGMatch{{"re_match 'NSG([0-9]+)'"}}
    MinMaxMatch{{"re_match 'RowwiseMinMax'"}}
    IVFMatch{{"parse_coarse_quantizer()<br/>returns quantizer?"}}
    
    ParseHNSW["parse_IndexHNSW(code, d, mt, M)"]
    ParseNSG["parse_IndexNSG(code, d, mt, R)"]
    CreateMinMax["new IndexRowwiseMinMax"]
    CreateIVF["parse_IndexIVF(code, quantizer,<br/>nlist, mt, own_il)<br/>fix_ivf_fields()"]
    ParseOther["parse_other_indexes(desc, d, mt)"]
    
    Entry --> IDMapCheck
    IDMapCheck -->|"Yes"| IDMapWrap
    IDMapCheck -->|"No"| RefineCheck
    
    RefineCheck -->|"Yes"| RefineWrap
    RefineCheck -->|"No"| CommaCheck
    
    CommaCheck -->|"Yes"| VTSplit
    CommaCheck -->|"No"| ParenCheck
    
    ParenCheck -->|"Yes"| ParenExtract
    ParenExtract --> Entry
    ParenCheck -->|"No"| HNSWMatch
    
    HNSWMatch -->|"Yes"| ParseHNSW
    HNSWMatch -->|"No"| NSGMatch
    
    NSGMatch -->|"Yes"| ParseNSG
    NSGMatch -->|"No"| MinMaxMatch
    
    MinMaxMatch -->|"Yes"| CreateMinMax
    MinMaxMatch -->|"No"| IVFMatch
    
    IVFMatch -->|"Quantizer"| CreateIVF
    IVFMatch -->|"Null"| ParseOther
```

**Parsing Decision Tree**

The parser follows a fixed order of pattern checks. Each specialized parser function (`parse_IndexHNSW`, `parse_IndexIVF`, `parse_other_indexes`) uses the `re_match()` helper at [faiss/index_factory.cpp:80-83]() with `std::regex` patterns to identify and extract parameters.

Sources: [faiss/index_factory.cpp:692-794](), [faiss/index_factory.cpp:80-83](), [faiss/index_factory.cpp:86-115](), [faiss/index_factory.cpp:135-140]()

## String Components to Code Entities

The factory uses regex patterns and lookup tables to map tokens to specific C++ classes. The key mapping tables are defined at [faiss/index_factory.cpp:149-176]().

### Core Index Type Mappings

```mermaid
graph TB
    subgraph "String Patterns"
        S_Flat["'Flat'<br/>line 799"]
        S_IVF["'IVF([0-9]+[kM]?)'<br/>line 269"]
        S_PQ["'PQ([0-9]+)(x[0-9]+)?'<br/>line 354, 837"]
        S_HNSW["'HNSW([0-9]+)'<br/>line 757"]
        S_SQ["'(SQ4|SQ8|SQfp16|...)'<br/>line 833, 159"]
        S_RQ["'RQ[0-9]+x[0-9]+'<br/>line 861"]
    end
    
    subgraph "Instantiation"
        I_Flat["new IndexFlat(d, mt)<br/>line 800"]
        I_IVFF["new IndexIVFFlat(q, d, nlist, mt)<br/>line 335"]
        I_IVFPQ["new IndexIVFPQ(q, d, nlist, M, nbit, mt)<br/>line 356-357"]
        I_PQ["new IndexPQ(d, M, nbit, mt)<br/>line 840"]
        I_HNSWF["new IndexHNSWFlat(d, M, mt)<br/>line 493"]
        I_HNSWPQ["new IndexHNSWPQ(d, M, hnsw_M, nbit)<br/>line 499"]
        I_SQ["new IndexScalarQuantizer(d, qtype, mt)<br/>line 833"]
        I_RQ["new IndexResidualQuantizer(d, nbits, mt, st)<br/>line 861"]
    end
    
    subgraph "Lookup Tables"
        SQ_MAP["sq_types map<br/>line 149-157:<br/>SQ8 → QT_8bit<br/>SQ4 → QT_4bit<br/>SQfp16 → QT_fp16"]
        AQ_SEARCH["aq_search_type map<br/>line 161-170:<br/>_Nfloat → ST_norm_float<br/>_Nqint8 → ST_norm_qint8"]
    end
    
    S_Flat --> I_Flat
    S_IVF --> I_IVFF
    S_PQ --> I_PQ
    S_PQ --> I_IVFPQ
    S_HNSW --> I_HNSWF
    S_HNSW --> I_HNSWPQ
    S_SQ --> SQ_MAP
    SQ_MAP --> I_SQ
    S_RQ --> AQ_SEARCH
    AQ_SEARCH --> I_RQ
```

**Pattern to Class Instantiation Flow**

### VectorTransform Mappings

The `parse_VectorTransform()` function at [faiss/index_factory.cpp:206-236]() maps transform strings to specific classes:

| String Pattern | Regex | Instantiated Class | Constructor Call |
|----------------|-------|-------------------|------------------|
| `PCA64` | `PCA(W?)(R?)([0-9]+)` | `PCAMatrix` | `new PCAMatrix(d, ndim, eigen_power, random_rotation)` |
| `PCAW64` | (with W flag) | `PCAMatrix` | `eigen_power = -0.5` (whitening) |
| `OPQ8_64` | `OPQ([0-9]+)(_[0-9]+)?` | `OPQMatrix` | `new OPQMatrix(d, M, d_out)` |
| `L2norm` | `L2[nN]orm` | `NormalizationTransform` | `new NormalizationTransform(d, 2.0)` |
| `RR64` | `RR([0-9]+)?` | `RandomRotationMatrix` | `new RandomRotationMatrix(d, d_out)` |

### IVF Coarse Quantizer Mappings

The `parse_coarse_quantizer()` function at [faiss/index_factory.cpp:256-317]() creates quantizers for IVF indexes:

| String Pattern | Regex | Quantizer Class | Notes |
|----------------|-------|----------------|-------|
| `IVF1024` | `IVF([0-9]+[kM]?)` | `IndexFlat` | Standard flat quantizer |
| `IVF1024_HNSW32` | `IVF([0-9]+[kM]?)_HNSW([0-9]*)` | `IndexHNSWFlat` | HNSW-based quantizer at [faiss/index_factory.cpp:282]() |
| `IMI2x8` | `IMI2x([0-9]+)` | `MultiIndexQuantizer` | Multi-index quantizer at [faiss/index_factory.cpp:274]() |
| `Residual1024` | `Residual([0-9]+)` | `IndexFlatL2` | For Index2Layer at [faiss/index_factory.cpp:308]() |

Sources: [faiss/index_factory.cpp:149-176](), [faiss/index_factory.cpp:206-236](), [faiss/index_factory.cpp:256-317](), [faiss/index_factory.cpp:321-476]()

## Supported Index Types

The factory supports a comprehensive set of index types through specialized parsing functions. Each category is handled by dedicated code paths with specific regex patterns.

### Vector Transforms (parsed by `parse_VectorTransform()` at [faiss/index_factory.cpp:206-236]())

| String | Pattern | Class | Parameters | Line |
|--------|---------|-------|------------|------|
| `PCA64` | `PCA(W?)(R?)([0-9]+)` | `PCAMatrix` | d_out=64, eigen_power=0 | 211 |
| `PCAW64` | With W flag | `PCAMatrix` | d_out=64, eigen_power=-0.5 (whitening) | 212 |
| `PCAR64` | With R flag | `PCAMatrix` | d_out=64, random_rotation=true | 213 |
| `OPQ8` | `OPQ([0-9]+)(_[0-9]+)?` | `OPQMatrix` | M=8, d_out=d | 226 |
| `OPQ8_64` | With d_out | `OPQMatrix` | M=8, d_out=64 | 226-229 |
| `L2norm` | `L2[nN]orm` | `NormalizationTransform` | norm=2.0 | 216-218 |
| `RR64` | `RR([0-9]+)?` | `RandomRotationMatrix` | d_out=64 or d | 220-221 |
| `ITQ64` | `ITQ([0-9]+)?` | `ITQTransform` | d_out=64, do_pca=true | 223-224 |
| `Pad128` | `Pad([0-9]+)` | `RemapDimensionsTransform` | d_out=max(128,d) | 231-233 |

### Quantization Methods

**Product Quantization** (parsed at [faiss/index_factory.cpp:354-360](), [faiss/index_factory.cpp:837-842]()):
- `PQ64` → `IndexPQ(d, M=64, nbits=8)` or `IndexIVFPQ` if within IVF.
- `PQ64x4` → nbits=4 explicitly specified.
- `PQ64np` → `do_polysemous_training = false` at [faiss/index_factory.cpp:358]().

**Scalar Quantization** (uses `sq_types` map at [faiss/index_factory.cpp:149-157]()):
- `SQ8` → `ScalarQuantizer::QT_8bit`
- `SQ4` → `ScalarQuantizer::QT_4bit`
- `SQ6` → `ScalarQuantizer::QT_6bit`
- `SQfp16` → `ScalarQuantizer::QT_fp16`
- `SQbf16` → `ScalarQuantizer::QT_bf16`

**Additive Quantization** (parsed at [faiss/index_factory.cpp:376-390](), [faiss/index_factory.cpp:853-877]()):
- `RQ8x8` → `IndexResidualQuantizer(d, nbits=[8,8,...], metric, search_type)`.
- `LSQ8x8` → `IndexLocalSearchQuantizer(d, M=8, nbits=8, metric, search_type)`.
- `PRQ2x8x8` → `IndexProductResidualQuantizer` with nsplits=2, Msub=8, nbit=8 at [faiss/index_factory.cpp:391-404]().
- Norm suffixes: `_Nfloat`, `_Nqint8`, `_Nqint4` set `search_type` via `aq_search_type` map at [faiss/index_factory.cpp:161-170]().

**Fast Scan Variants** (parsed at [faiss/index_factory.cpp:368-375](), [faiss/index_factory.cpp:406-437](), [faiss/index_factory.cpp:846-850]()):
- `PQ64x4fs` → `IndexPQFastScan(d, M=64, nbits=4, metric, bbs=32)`.
- `PQ64x4fs_32` → Explicit block batch size (bbs).
- `RQ8x4fs` → `IndexResidualQuantizerFastScan`.
- `by_residual` flag: `PQ64x4fsr` adds `by_residual=true` at [faiss/index_factory.cpp:373]().

### Graph-Based Indexes

**HNSW** (parsed by `parse_IndexHNSW()` at [faiss/index_factory.cpp:482-528]()):
- `HNSW32` → `IndexHNSWFlat(d, M=32, metric)` at [faiss/index_factory.cpp:493]().
- `HNSW32,PQ64` → `IndexHNSWPQ(d, M=64, hnsw_M=32, nbits=8)` at [faiss/index_factory.cpp:497-502]().
- `HNSW32,SQ8` → `IndexHNSWSQ(d, qtype=QT_8bit, hnsw_M=32, metric)` at [faiss/index_factory.cpp:505]().
- `HNSW32,2048+PQ64` → `IndexHNSW2Level` with `Index2Layer` storage at [faiss/index_factory.cpp:508-513]().

**NSG** (parsed by `parse_IndexNSG()` at [faiss/index_factory.cpp:534-560]()):
- `NSG32` → `IndexNSGFlat(d, R=32, metric)` at [faiss/index_factory.cpp:545]().
- `NSG32,PQ64` → `IndexNSGPQ(d, M=64, nsg_R=32, nbits=8)` at [faiss/index_factory.cpp:547-553]().
- `NSG32,SQ8` → `IndexNSGSQ(d, qtype=QT_8bit, nsg_R=32, metric)` at [faiss/index_factory.cpp:556]().

### Composite Indexes

**ID Mapping** (handled at [faiss/index_factory.cpp:795-810]()):
- `Flat,IDMap` → `IndexIDMap(base_index)` wraps base with external ID management.
- `Flat,IDMap2` → `IndexIDMap2(base_index)` with bidirectional mapping.
- Processed before other parsing by checking string suffix.

**Refinement** (handled at [faiss/index_factory.cpp:698-707]()):
- `IVF1024,PQ64,RFlat` → `IndexRefineFlat(base_index, IndexFlat)` two-stage search.
- `IVF1024,PQ64,Refine(IVF256,PQ32)` → `IndexRefine(base, refine)` with custom refiner.
- Uses regex `(.*)[\s,]+R(.+)` to split base and refiner.

**Pre-transform** (created when comma found at [faiss/index_factory.cpp:743-748]()):
- `PCA64,IVF1024,PQ32` → `IndexPreTransform(vt, base_index)`.
- `OPQ8,Flat` → `OPQ` preprocessing before flat index.
- Recursively parses both transform and base index.

### Specialized Indexes

**Other Types** (parsed by `parse_other_indexes()` at [faiss/index_factory.cpp:799-927]()):
- `Flat` → `IndexFlat(d, metric)` at [faiss/index_factory.cpp:800]().
- `FlatL2Panorama8` → `IndexFlatL2Panorama(d, nlevels=8)` at [faiss/index_factory.cpp:804-813]().
- `LSH256` → `IndexLSH(d, nbits=256)` at [faiss/index_factory.cpp:816-821]().
- `ZnLattice12x8_4` → `IndexLattice(d, M=12, nbit=4, r2=8)` at [faiss/index_factory.cpp:825-828]().

Sources: [faiss/index_factory.cpp:206-236](), [faiss/index_factory.cpp:321-476](), [faiss/index_factory.cpp:482-560](), [faiss/index_factory.cpp:799-927](), [faiss/index_factory.cpp:149-176]()

## Example Usage Patterns

### Basic Index Creation
```cpp
// Exact search
Index* flat = index_factory(128, "Flat");

// Product quantization  
Index* pq = index_factory(128, "PQ64");

// IVF with flat quantization
Index* ivf = index_factory(128, "IVF1024,Flat");
```

### Advanced Compositions
```cpp
// PCA preprocessing with IVF-PQ
Index* pca_ivf = index_factory(256, "PCA128,IVF1024,PQ64");

// HNSW with scalar quantization
Index* hnsw_sq = index_factory(128, "HNSW32,SQ8");

// Two-stage search with refinement
Index* refined = index_factory(128, "IVF1024,PQ64,RFlat");

// Custom quantizer in parentheses
Index* custom = index_factory(128, "IVF1024(PQ64),Flat");
```

### Binary Index Factory
The binary factory supports a more limited syntax focused on binary vector operations at [faiss/index_factory.cpp:931-971]():

```cpp
// Binary HNSW
IndexBinary* bhnsw = index_binary_factory(128, "BHNSW32");

// Binary IVF
IndexBinary* bivf = index_binary_factory(128, "BIVF1024");

// Binary hash
IndexBinary* bhash = index_binary_factory(128, "BHash64");
```

Sources: [faiss/index_factory.cpp:931-971](), [tests/test_factory.py:18-297]()

## Configuration and Debugging

The factory provides a global verbose flag for debugging parse operations:

```cpp
// Enable verbose output
faiss::index_factory_verbose = 1;
Index* index = index_factory(128, "PCA64,IVF1024,PQ32");
```

The verbose mode outputs detailed information about each parsing step, including `VectorTransform` processing, parentheses normalization, and final index construction.

When parsing fails, the factory throws `FAISS_THROW_FMT` exceptions with descriptive error messages indicating which component could not be parsed at [faiss/index_factory.cpp:108-114]().

Sources: [faiss/index_factory.cpp:72](), [faiss/index_factory.cpp:692-794](), [faiss/index_factory.cpp:108-114]()

---

# Page: Contrib Modules

# Contrib Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchs/bench_hybrid_cpu_gpu.py](benchs/bench_hybrid_cpu_gpu.py)
- [contrib/README.md](contrib/README.md)
- [contrib/big_batch_search.py](contrib/big_batch_search.py)
- [contrib/client_server.py](contrib/client_server.py)
- [contrib/clustering.py](contrib/clustering.py)
- [contrib/datasets.py](contrib/datasets.py)
- [contrib/evaluation.py](contrib/evaluation.py)
- [contrib/exhaustive_search.py](contrib/exhaustive_search.py)
- [contrib/ivf_tools.py](contrib/ivf_tools.py)
- [contrib/rpc.py](contrib/rpc.py)
- [contrib/torch/clustering.py](contrib/torch/clustering.py)
- [contrib/torch/quantization.py](contrib/torch/quantization.py)
- [contrib/torch_utils.py](contrib/torch_utils.py)
- [contrib/vecs_io.py](contrib/vecs_io.py)
- [faiss/gpu/test/test_contrib_gpu.py](faiss/gpu/test/test_contrib_gpu.py)
- [faiss/gpu/test/torch_test_contrib_gpu.py](faiss/gpu/test/torch_test_contrib_gpu.py)
- [tests/test_contrib.py](tests/test_contrib.py)
- [tests/test_contrib_with_scipy.py](tests/test_contrib_with_scipy.py)
- [tests/torch_test_contrib.py](tests/torch_test_contrib.py)
- [tests/torch_test_neural_net.py](tests/torch_test_neural_net.py)

</details>



The `contrib/` directory contains helper modules for Faiss that extend the core C++ functionality with Python-based utilities for dataset management, evaluation, interoperability with deep learning frameworks, and large-scale deployment tools. These modules are compiled into the `faiss.contrib` package. [contrib/README.md:2-9]()

## Overview and Architecture

The contrib modules bridge the gap between low-level index operations and high-level research/production workflows. They are designed to be modular, though some require additional dependencies like `torch`, `scipy`, or `h5py`. [contrib/README.md:9-10]()

### System-to-Code Entity Map

The following diagram associates high-level system components with their specific implementation files and primary classes/functions in the `contrib/` space.

```mermaid
graph TD
    subgraph "Data & I/O"
        VIO["vecs_io.py<br/>fvecs_read(), bvecs_mmap()"]
        DS["datasets.py<br/>Dataset, SyntheticDataset"]
    end
    
    subgraph "Search & Eval"
        EXH["exhaustive_search.py<br/>knn_ground_truth(), range_ground_truth()"]
        EVAL["evaluation.py<br/>knn_intersection_measure(), range_PR()"]
        BBS["big_batch_search.py<br/>big_batch_search()"]
    end
    
    subgraph "Deep Learning & RPC"
        TORCH["torch_utils.py<br/>using_stream(), handle_torch_Index()"]
        RPC["rpc.py<br/>Server, Client"]
        CS["client_server.py<br/>ServerIndex, ClientIndex"]
    end
    
    subgraph "Index Manipulation"
        IVF["ivf_tools.py<br/>add_preassigned(), replace_ivf_quantizer()"]
        CLUST["clustering.py<br/>two_level_clustering(), DatasetAssign"]
        INSP["inspect_tools.py<br/>get_invlist_sizes(), get_flat_data()"]
    end

    DS --> EXH
    EXH --> EVAL
    VIO --> DS
    TORCH -.-> IVF
    RPC --> CS
```
**Code Entity Map**

Sources: [contrib/README.md:15-77](), [tests/test_contrib.py:19-35]()

---

## PyTorch Interoperability

The `torch_utils.py` module provides seamless integration between Faiss and PyTorch. It overrides default Faiss methods to allow `torch.Tensor` objects (on both CPU and GPU) to be passed directly to Faiss indexes. [contrib/torch_utils.py:10-15]()

### Data Flow and Stream Synchronization

When using GPU tensors, `torch_utils` ensures that Faiss operations occur on the correct CUDA stream to prevent race conditions.

```mermaid
sequenceDiagram
    participant PT as PyTorch (Tensor)
    participant TU as torch_utils.py
    participant GR as GpuResources
    participant FI as Faiss GPU Index

    PT->>TU: index.search(xq_tensor)
    TU->>TU: swig_ptr_from_FloatTensor(xq_tensor)
    TU->>GR: using_stream(res, torch.cuda.current_stream())
    GR->>FI: setDefaultStream(current_device, cuda_stream)
    FI->>FI: search_ex(n, x_ptr, ...)
    FI->>GR: revert prior_stream
    TU->>PT: return D_tensor, I_tensor
```
**PyTorch-Faiss GPU Stream Synchronization**

Key Functions:
- `swig_ptr_from_FloatTensor(x)`: Extracts the underlying data pointer from a Torch tensor for SWIG. [contrib/torch_utils.py:53-59]()
- `using_stream(res, pytorch_stream)`: A context manager that sets the Faiss `GpuResources` to use the active PyTorch stream. [contrib/torch_utils.py:89-115]()
- `handle_torch_Index(the_class)`: Patches Faiss index classes to support `torch.Tensor` inputs for `add`, `search`, `train`, and `reconstruct`. [contrib/torch_utils.py:139-200]()

Sources: [contrib/torch_utils.py:1-200](), [faiss/gpu/test/torch_test_contrib_gpu.py:30-68]()

---

## Dataset Management and I/O

The `datasets.py` and `vecs_io.py` modules standardize access to common benchmarks (SIFT, BigANN, Deep1B) and handle specific vector file formats. [contrib/datasets.py:139-215]()

### Dataset Class Interface
The `Dataset` abstract base class [contrib/datasets.py:16-72]() defines the standard interface:
- `get_queries()`: Returns queries as `(nq, d)` array. [contrib/datasets.py:27-29]()
- `get_database()`: Returns database vectors as `(nb, d)` array. [contrib/datasets.py:35-37]()
- `database_iterator(bs)`: Returns an iterator to process large datasets in chunks. [contrib/datasets.py:39-51]()

### Vector File Formats
`vecs_io.py` implements readers and writers for `.fvecs`, `.ivecs`, and `.bvecs` formats. [contrib/vecs_io.py:11-13]()
- `fvecs_read(fname)`: Reads float vectors. [contrib/vecs_io.py:24-25]()
- `bvecs_mmap(fname)`: Memory-maps byte vectors for efficient access to massive datasets. [contrib/vecs_io.py:39-46]()
- `bvecs_iter_chunked(folder, bs)`: Iterates over a sequence of chunked files (e.g., `chunk_0000.bvecs`). [contrib/vecs_io.py:82-179]()

Sources: [contrib/datasets.py:16-100](), [contrib/vecs_io.py:16-179]()

---

## Exhaustive Search and Ground Truth

`exhaustive_search.py` is used to compute exact search results for datasets that may not fit in RAM by iterating through the database block-by-block. [contrib/exhaustive_search.py:15-19]()

### Ground Truth Computation
- `knn_ground_truth(xq, db_iterator, k, metric_type)`: Uses a `ResultHeap` to track the top-k results across database chunks. It can dispatch to multiple GPUs via `index_cpu_to_all_gpus`. [contrib/exhaustive_search.py:15-51]()
- `range_ground_truth(xq, db_iterator, threshold)`: Performs exact range search across blocks. [contrib/exhaustive_search.py:153-204]()
- `range_search_gpu()`: Emulates range search on GPU (which doesn't natively support it) using k-NN search and a CPU fallback for remaining results. [contrib/exhaustive_search.py:59-150]()

Sources: [contrib/exhaustive_search.py:15-204](), [tests/test_contrib.py:37-71]()

---

## IVF Tools and Clustering

The `ivf_tools.py` and `clustering.py` modules provide advanced manipulation of Inverted File indexes and custom training routines.

### IVF Manipulation
- `add_preassigned(index_ivf, x, a)`: Adds vectors to an IVF index when cluster assignments `a` are already known. [contrib/ivf_tools.py:12-27]()
- `replace_ivf_quantizer(index_ivf, new_quantizer)`: Swaps the coarse quantizer (e.g., replacing a `Flat` quantizer with `HNSW`) while managing ownership of the underlying C++ objects. [contrib/ivf_tools.py:98-119]()
- `permute_invlists(index_ivf, perm)`: Reorders the inverted lists and updates the quantizer entries to match. [contrib/ivf_tools.py:122-143]()

### Hierarchical Clustering
- `two_level_clustering(xt, nc1, nc2)`: Performs a first-level clustering into `nc1` centroids, then sub-clusters each partition into a total of `nc2` centroids. [contrib/clustering.py:26-94]()
- `DatasetAssign`: A Python abstraction for k-means that allows clustering on special data types like sparse matrices (via `scipy.sparse`). [contrib/clustering.py:132-163]()

Sources: [contrib/ivf_tools.py:1-149](), [contrib/clustering.py:26-163]()

---

## Remote Procedure Call (RPC)

`rpc.py` and `client_server.py` enable sharding Faiss indexes across multiple machines or processes. [contrib/README.md:15-22]()

### RPC Protocol
The `Server` class [contrib/rpc.py:96-101]() implements a simple request-response loop:
1. **Request**: Client sends `(fname, args)` pickled. [contrib/rpc.py:130]()
2. **Execution**: Server calls `getattr(self, fname)(*args)`. [contrib/rpc.py:137-143]()
3. **Response**: Server returns `(status, result)` pickled. [contrib/rpc.py:158]()

A `RestrictedUnpickler` is used to limit unpickling to safe modules like `numpy` to mitigate security risks. [contrib/rpc.py:35-43]()

Sources: [contrib/rpc.py:1-232](), [contrib/client_server.py:1-20]()

---

# Page: Index Types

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

# Page: Flat Indexes

# Flat Indexes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [faiss/Index.cpp](faiss/Index.cpp)
- [faiss/IndexBinary.cpp](faiss/IndexBinary.cpp)
- [faiss/IndexFlat.cpp](faiss/IndexFlat.cpp)
- [faiss/IndexFlat.h](faiss/IndexFlat.h)
- [faiss/IndexFlatCodes.cpp](faiss/IndexFlatCodes.cpp)
- [faiss/IndexFlatCodes.h](faiss/IndexFlatCodes.h)
- [faiss/IndexIVFPQR.h](faiss/IndexIVFPQR.h)
- [faiss/MatrixStats.cpp](faiss/MatrixStats.cpp)
- [faiss/impl/DistanceComputer.h](faiss/impl/DistanceComputer.h)
- [faiss/impl/FaissAssert.h](faiss/impl/FaissAssert.h)
- [faiss/impl/FaissException.h](faiss/impl/FaissException.h)
- [faiss/impl/Quantizer.h](faiss/impl/Quantizer.h)
- [tests/test_index_accuracy.py](tests/test_index_accuracy.py)
- [tests/test_index_binary.py](tests/test_index_binary.py)
- [tests/test_meta_index.py](tests/test_meta_index.py)

</details>



## Purpose and Scope

This page documents Faiss's flat indexes, which perform **exact nearest neighbor search** by exhaustively computing distances to all vectors in the database. Flat indexes are the simplest index type in Faiss and serve as both standalone exact search indexes and as building blocks for more complex approximate indexes.

For approximate nearest neighbor search using IVF partitioning, see [Inverted File (IVF) Indexes](5.2). For quantization-based compression, see [Product Quantization Indexes](5.5).

## Overview

Flat indexes store vectors in their original (uncompressed) form and perform exhaustive search by computing the distance from each query to every database vector. While this guarantees 100% recall, the computational cost scales linearly with the dataset size, making flat indexes suitable for:

- Small to medium datasets (up to ~1M vectors).
- Baseline accuracy measurements.
- Coarse quantizers in multi-stage indexes like `IndexIVF`.
- Applications requiring guaranteed exact results.

**Key characteristics:**
- **Storage**: Raw float32 vectors stored sequentially in memory.
- **Search**: Exhaustive distance computation using optimized BLAS or SIMD operations.
- **Training**: No training required (`is_trained = true` by default).
- **Accuracy**: 100% recall (exact search).

Sources: [faiss/IndexFlat.cpp:26-60](), [faiss/Index.cpp:23-25](), [tests/test_index_accuracy.py:35-46]()

## Core Classes and Hierarchy

Flat indexes are built on a hierarchy that separates storage logic from distance computation.

Title: Flat Index Class Hierarchy
```mermaid
graph TB
    subgraph "Base Classes"
        Index["faiss::Index<br/>(d, ntotal, metric_type)"]
        IndexFlatCodes["faiss::IndexFlatCodes<br/>(codes vector, code_size)"]
    end

    subgraph "Flat Implementations"
        IndexFlat["faiss::IndexFlat<br/>(Uncompressed float vectors)"]
        IndexFlatL2["faiss::IndexFlatL2<br/>(METRIC_L2)"]
        IndexFlatIP["faiss::faiss::IndexFlatIP<br/>(METRIC_INNER_PRODUCT)"]
        IndexFlat1D["faiss::IndexFlat1D<br/>(Optimized for d=1)"]
    end

    subgraph "Advanced Variants"
        IndexFlatPanorama["faiss::IndexFlatPanorama<br/>(Progressive filtering)"]
    end
    
    Index --> IndexFlatCodes
    IndexFlatCodes --> IndexFlat
    IndexFlat --> IndexFlatL2
    IndexFlat --> IndexFlatIP
    IndexFlat --> IndexFlat1D
    IndexFlat --> IndexFlatPanorama
```

**Class Hierarchy Details:**

| Class | Purpose | Metric Types |
|-------|---------|--------------|
| `IndexFlatCodes` | Base class providing sequential storage via `codes` vector. | Any |
| `IndexFlat` | Generic flat index with BLAS/SIMD-optimized search. | L2, Inner Product, Extra |
| `IndexFlatL2` | Convenience class fixing metric to L2. Supports norm caching. | L2 only |
| `IndexFlatIP` | Convenience class fixing metric to Inner Product. | Inner Product only |
| `IndexFlat1D` | Optimized for 1D vectors using sorted permutations. | L2 (L1 returned) |
| `IndexFlatPanorama` | Specialized variant for progressive filtering using `Panorama`. | L2, Inner Product |

Sources: [faiss/IndexFlat.h:21-224](), [faiss/IndexFlatCodes.h:22-92](), [faiss/IndexFlat.cpp:26-27]()

## Storage and Data Structures

### Memory Layout

Flat indexes store vectors in a contiguous `MaybeOwnedVector<uint8_t> codes` inherited from `IndexFlatCodes` [faiss/IndexFlatCodes.h:26](). For `IndexFlat`, each vector occupies `d * sizeof(float)` bytes [faiss/IndexFlat.cpp:27]().

**Key fields:**
- `codes`: Storage for all vectors as raw bytes [faiss/IndexFlatCodes.h:26]().
- `code_size`: Bytes per vector (`d * 4` for float32) [faiss/IndexFlatCodes.h:23]().
- `ntotal`: Total number of vectors in the index [faiss/Index.h:73]().

### Data Flow: Vector Addition

Title: Add Vector Data Flow
```mermaid
graph LR
    Input["float* x (n vectors)"] --> Encode["sa_encode()<br/>(Memcpy in IndexFlat)"]
    Encode --> Resize["codes.resize()<br/>(ntotal + n) * code_size"]
    Resize --> Store["memcpy to codes.data()"]
    Store --> Inc["ntotal += n"]
```

The `IndexFlatCodes::add` method handles the logic of appending vectors to the flat buffer [faiss/IndexFlatCodes.cpp:26-34](). For `IndexFlat`, `sa_encode` is a simple memory copy [faiss/IndexFlat.h:71]().

Sources: [faiss/IndexFlatCodes.cpp:26-34](), [faiss/IndexFlat.h:59-64](), [faiss/IndexFlatCodes.h:23-26]()

## Search Operations

### Distance Computation Pipeline

The `IndexFlat::search` implementation dispatches to optimized kernels based on the `metric_type` [faiss/IndexFlat.cpp:29-60]().

Title: Search Execution Logic
```mermaid
graph TD
    Search["IndexFlat::search(n, x, k)"] --> MetricCheck{"metric_type?"}
    
    MetricCheck -- "METRIC_INNER_PRODUCT" --> IP["knn_inner_product()"]
    MetricCheck -- "METRIC_L2" --> L2["knn_L2sqr()"]
    MetricCheck -- "Other" --> Extra["knn_extra_metrics()"]
    
    IP --> Result["ResultHandler / Heap"]
    L2 --> Result
    Extra --> Result
```

**Search Logic Details:**
- **Inner Product**: Uses `knn_inner_product` with a `float_minheap_array_t` [faiss/IndexFlat.cpp:40-42]().
- **L2 Distance**: Uses `knn_L2sqr` with a `float_maxheap_array_t` [faiss/IndexFlat.cpp:43-45]().
- **ID Selection**: If `SearchParameters::sel` is provided, the kernels filter vectors by ID [faiss/IndexFlat.cpp:36-59]().

Sources: [faiss/IndexFlat.cpp:29-60](), [faiss/IndexFlat.cpp:62-81](), [faiss/impl/DistanceComputer.h:112-160]()

### DistanceComputer Abstraction

Faiss uses `DistanceComputer` objects for random-access distance calculations, often used by graph-based indexes like HNSW. For flat indexes, this is implemented as `FlatCodesDistanceComputer` [faiss/impl/DistanceComputer.h:112]().

**Key Distance Computer implementations in `IndexFlat.cpp`:**
- `FlatL2Dis`: SIMD-optimized L2 distance using `fvec_L2sqr` [faiss/IndexFlat.cpp:103-114]().
- `FlatIPDis`: SIMD-optimized Inner Product using `fvec_inner_product` [faiss/IndexFlat.cpp:222-232]().
- `distances_batch_4`: Computes 4 distances simultaneously to leverage SIMD lanes [faiss/IndexFlat.cpp:145-175]().

Sources: [faiss/IndexFlat.cpp:103-220](), [faiss/impl/DistanceComputer.h:25-60]()

## Specialized Variants

### IndexFlat1D
Optimized for 1-dimensional vectors. It maintains a sorted permutation `perm` of the database indices [faiss/IndexFlat.h:201-205](). Search is performed via binary search on the sorted values, providing much faster results than a full scan for `d=1` [faiss/IndexFlat.h:217-224]().

### IndexFlatPanorama
Implements progressive filtering as described in the Panorama paper [faiss/impl/DistanceComputer.h:159-160](). It uses `n_levels` of bitmaps and a `batch_size` to skip vectors that do not satisfy query filters [faiss/IndexFlat.h:103-126]().

Sources: [faiss/IndexFlat.h:201-224](), [faiss/IndexFlat.h:103-168](), [faiss/impl/DistanceComputer.h:133-160]()

## Use Cases in Composite Indexes

Flat indexes are the foundation for many complex Faiss indexes:

1.  **IVF Quantizer**: `IndexIVFFlat` uses an `IndexFlat` (usually `IndexFlatL2`) as its coarse quantizer to find the nearest inverted list [tests/test_index_accuracy.py:48-49]().
2.  **Refinement**: `IndexRefineFlat` uses a flat index to re-rank results produced by an approximate index (like `IndexPQ`) [tests/test_index_accuracy.py:111-114]().
3.  **Sharding**: `IndexShards` can wrap multiple `IndexFlat` instances to parallelize search across CPU cores [tests/test_meta_index.py:83-93]().

Sources: [tests/test_index_accuracy.py:48-53](), [tests/test_meta_index.py:83-115](), [faiss/IndexFlat.h:21-27]()

## Summary of Key Functions

| Function | File | Description |
|---|-|---|
| `search` | [faiss/IndexFlat.cpp:29]() | Exhaustive k-NN search using optimized kernels. |
| `range_search` | [faiss/IndexFlat.cpp:62]() | Search for all vectors within a radius. |
| `add` | [faiss/IndexFlatCodes.cpp:26]() | Appends vectors to the internal byte buffer. |
| `reconstruct` | [faiss/IndexFlatCodes.cpp:81]() | Retrieves the original float vector for a given ID. |
| `remove_ids` | [faiss/IndexFlatCodes.cpp:54]() | Removes vectors and shifts remaining ones. |
| `compute_distance_subset` | [faiss/IndexFlat.cpp:83]() | Computes distances for specific query/label pairs. |

Sources: [faiss/IndexFlat.cpp:29-99](), [faiss/IndexFlatCodes.cpp:26-84]()

---

# Page: Inverted File (IVF) Indexes

# Inverted File (IVF) Indexes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [faiss/IndexIVF.cpp](faiss/IndexIVF.cpp)
- [faiss/IndexIVF.h](faiss/IndexIVF.h)
- [faiss/IndexIVFAdditiveQuantizer.cpp](faiss/IndexIVFAdditiveQuantizer.cpp)
- [faiss/IndexIVFAdditiveQuantizer.h](faiss/IndexIVFAdditiveQuantizer.h)
- [faiss/IndexIVFFlat.cpp](faiss/IndexIVFFlat.cpp)
- [faiss/IndexIVFFlat.h](faiss/IndexIVFFlat.h)
- [faiss/IndexIVFFlatPanorama.cpp](faiss/IndexIVFFlatPanorama.cpp)
- [faiss/IndexIVFPQ.cpp](faiss/IndexIVFPQ.cpp)
- [faiss/IndexIVFPQ.h](faiss/IndexIVFPQ.h)
- [faiss/IndexIVFPQR.cpp](faiss/IndexIVFPQR.cpp)
- [faiss/IndexIVFSpectralHash.cpp](faiss/IndexIVFSpectralHash.cpp)
- [faiss/IndexPQ.cpp](faiss/IndexPQ.cpp)
- [faiss/IndexScalarQuantizer.cpp](faiss/IndexScalarQuantizer.cpp)
- [faiss/IndexScalarQuantizer.h](faiss/IndexScalarQuantizer.h)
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



This document covers the Inverted File (IVF) index implementation in Faiss, which provides efficient approximate nearest neighbor search by partitioning the vector space into clusters and maintaining inverted lists for each cluster. For graph-based indexes, see [Graph-Based Indexes](#5.3). For product quantization techniques, see [Product Quantization Indexes](#5.5).

## Overview

The Inverted File (IVF) index family partitions the vector space into `nlist` clusters using a `Level1Quantizer`, storing vectors in cluster-specific `InvertedLists`. At search time, the query is assigned to `nprobe` nearest clusters, and only vectors in those clusters are examined. This provides approximate nearest neighbor search with configurable accuracy/speed tradeoffs.

IVF indexes differ primarily in how vectors are encoded within each inverted list:
- **IndexIVFFlat**: Stores raw float vectors (exact within cluster) [faiss/IndexIVFFlat.h:24-63]()
- **IndexIVFPQ**: Product Quantization encoding [faiss/IndexIVFPQ.h:34-151]()
- **IndexIVFScalarQuantizer**: Per-dimension scalar quantization [faiss/IndexScalarQuantizer.h:66-114]()
- **IndexIVFAdditiveQuantizer**: Residual/Local Search Quantization [faiss/IndexIVFAdditiveQuantizer.h:17-45]()

### IVF Architecture
The following diagram bridges the natural language concepts of training, adding, and searching to the specific C++ classes and methods used in the implementation.

```mermaid
graph TD
    subgraph "Training: IndexIVF::train()"
        TrainVecs["Training Vectors"] --> TrainQ1["Level1Quantizer::train_q1()"]
        TrainQ1 --> Clustering["Clustering::train()"]
        Clustering --> Centroids["centroids"]
        Centroids --> QuantAdd["quantizer->add(centroids)"]
        QuantAdd --> TrainEnc["IndexIVF::train_encoder()"]
    end
    
    subgraph "Adding: IndexIVF::add_with_ids()"
        AddVecs["New Vectors"] --> Assign["quantizer->assign()"]
        Assign --> CoarseIdx["coarse_idx[n]"]
        CoarseIdx --> EncVecs["IndexIVF::encode_vectors()"]
        EncVecs --> Codes["codes[n*code_size]"]
        Codes --> InvAdd["invlists->add_entry()"]
    end
    
    subgraph "Search: IndexIVF::search()"
        Query["Query Vector"] --> QAssign["quantizer->search(nprobe)"]
        QAssign --> Keys["keys[nprobe]"]
        Keys --> Prefetch["invlists->prefetch_lists()"]
        Prefetch --> ScanPre["IndexIVFInterface::search_preassigned()"]
        ScanPre --> Scanner["IndexIVF::get_InvertedListScanner()"]
        Scanner --> ScanCodes["InvertedListScanner::scan_codes()"]
        ScanCodes --> Results["Top-k Results"]
    end
```
Sources: [faiss/IndexIVF.h:176-214](), [faiss/IndexIVF.cpp:40-188](), [faiss/IndexIVF.cpp:296-394]()

## Core Components

### IndexIVF Class Hierarchy

```mermaid
classDiagram
    class Index {
        <<faiss/Index.h>>
        +search()
        +add()
        +train()
    }
    
    class Level1Quantizer {
        <<faiss/IndexIVF.h>>
        +Index* quantizer
        +size_t nlist
        +ClusteringParameters cp
        +train_q1()
        +encode_listno()
        +decode_listno()
    }
    
    class IndexIVFInterface {
        <<faiss/IndexIVF.h>>
        +size_t nprobe
        +size_t max_codes
        +search_preassigned()*
        +range_search_preassigned()*
    }
    
    class IndexIVF {
        <<faiss/IndexIVF.h>>
        +InvertedLists* invlists
        +size_t code_size
        +DirectMap direct_map
        +bool by_residual
        +int parallel_mode
        +add_core()
        +encode_vectors()*
        +train_encoder()
        +get_InvertedListScanner()*
    }
    
    class IndexIVFFlat {
        <<faiss/IndexIVFFlat.h>>
        +IndexIVFFlat(quantizer, d, nlist)
        +code_size = d*sizeof(float)
        +by_residual = false
    }
    
    class IndexIVFPQ {
        <<faiss/IndexIVFPQ.h>>
        +ProductQuantizer pq
        +int use_precomputed_table
        +size_t scan_table_threshold
        +precompute_table()
    }
    
    class IndexIVFAdditiveQuantizer {
        <<faiss/IndexIVFAdditiveQuantizer.h>>
        +AdditiveQuantizer* aq
        +bool by_residual
    }
    
    Index <|-- IndexIVF
    Level1Quantizer <|-- IndexIVFInterface
    IndexIVFInterface <|-- IndexIVF
    IndexIVF <|-- IndexIVFFlat
    IndexIVF <|-- IndexIVFPQ
    IndexIVF <|-- IndexIVFAdditiveQuantizer
```
Sources: [faiss/IndexIVF.h:28-214](), [faiss/IndexIVFFlat.h:24-63](), [faiss/IndexIVFPQ.h:34-151](), [faiss/IndexIVFAdditiveQuantizer.h:17-45]()

### Level1Quantizer
The `Level1Quantizer` manages coarse quantization mapping vectors to inverted list indices [faiss/IndexIVF.h:30-66]().

| Field | Type | Description |
|-------|------|-------------|
| `quantizer` | `Index*` | Index for coarse quantization (typically `IndexFlatL2`) |
| `nlist` | `size_t` | Number of inverted lists (Voronoi cells) |
| `quantizer_trains_alone` | `char` | Training mode: 0=k-means, 1=pass-through, 2=L2 quantizer |
| `cp` | `ClusteringParameters` | K-means parameters (niter, nredo, seed, etc.) |

**Training Modes** ([faiss/IndexIVF.cpp:56-121]()):
- **Mode 0**: Use `quantizer` as assignment index during k-means clustering.
- **Mode 1**: Pass training directly to `quantizer->train()` (for `MultiIndexQuantizer`).
- **Mode 2**: Cluster with a separate index (typically `IndexFlatL2`), then add centroids to `quantizer`.

**List Number Encoding**: Variable-length encoding based on `nlist`:
- `coarse_code_size()`: Returns bytes needed for `nlist` [faiss/IndexIVF.cpp:123-131]().
- `encode_listno()` / `decode_listno()`: Little-endian list number codec [faiss/IndexIVF.cpp:133-154]().

### InvertedLists Storage
The `InvertedLists` interface defines the storage backend. The default `ArrayInvertedLists` stores data in memory using vectors of `uint8_t` for codes and `idx_t` for IDs [faiss/IndexIVF.cpp:160-174]().

## Search Process

### Multi-Stage Search Pipeline
IVF search occurs in two phases: coarse quantization (finding the right lists) and fine scanning (finding vectors in those lists).

```mermaid
sequenceDiagram
    participant Client
    participant IndexIVF as "IndexIVF::search()"
    participant Quantizer as "quantizer->search()"
    participant InvLists as "InvertedLists"
    participant Scanner as "InvertedListScanner"
    
    Client->>IndexIVF: search(n, x, k, distances, labels)
    IndexIVF->>Quantizer: search(n, x, nprobe, coarse_dis, idx)
    Quantizer-->>IndexIVF: idx[n*nprobe], coarse_dis[n*nprobe]
    
    loop For each query i
        IndexIVF->>Scanner: set_query(x + i*d)
        loop For each probe ik in nprobe
            IndexIVF->>Scanner: set_list(keys[ik], coarse_dis[ik])
            IndexIVF->>InvLists: get_codes(list_no), get_ids(list_no)
            IndexIVF->>Scanner: scan_codes(list_size, codes, ids, simi, idxi, k)
        end
    end
    IndexIVF-->>Client: distances[n*k], labels[n*k]
```
Sources: [faiss/IndexIVF.cpp:300-394](), [faiss/IndexIVF.cpp:396-722]()

### Search Parameters
Key search parameters control the accuracy/speed tradeoff [faiss/IndexIVF.h:68-76]():
- `nprobe`: Number of inverted lists to search (default 1).
- `max_codes`: Maximum vectors to examine (0 = unlimited).
- `parallel_mode`: OpenMP parallelization strategy (0: queries, 1: lists, 2: both) [faiss/IndexIVF.h:192]().

## IVF Variants

### IndexIVFFlat
Stores raw uncompressed vectors in inverted lists. Provides exact distances within probed clusters [faiss/IndexIVFFlat.cpp:39-54]().
- **Code size**: `d * sizeof(float)` [faiss/IndexIVFFlat.cpp:52]().
- **By-residual**: Always `false` [faiss/IndexIVFFlat.cpp:53]().
- **Scanner**: Uses `IVFFlatScanner` for direct distance computation [faiss/IndexIVFFlat.cpp:153-161]().

### IndexIVFPQ
Compresses vectors using Product Quantization [faiss/IndexIVFPQ.cpp:42-64]().
- **Code size**: `pq.code_size` [faiss/IndexIVFPQ.cpp:52]().
- **By-residual**: `true` by default; encodes residuals from centroids [faiss/IndexIVFPQ.cpp:57]().
- **Precomputed Tables**: Can accelerate search by pre-calculating distances to centroids [faiss/IndexIVFPQ.cpp:58]().

### IndexIVFAdditiveQuantizer
Supports Additive Quantization (RQ, LSQ) for residual encoding [faiss/IndexIVFAdditiveQuantizer.cpp:26-35]().
- **By-residual**: `true` [faiss/IndexIVFAdditiveQuantizer.cpp:34]().
- **Scanner**: Uses `AQInvertedListScanner` which can operate via decompression or look-up tables [faiss/IndexIVFAdditiveQuantizer.cpp:169-204]().

## Advanced Features

### Direct Map for Reconstruction
The `DirectMap` maintains mappings from external IDs to `(list_no, offset)` pairs for vector reconstruction [faiss/invlists/DirectMap.h:20-115]().
- `NoMap`: No reconstruction possible.
- `Array`: Efficient for sequential IDs.
- `Hashtable`: Supports arbitrary sparse IDs.

### InvertedListScanner
The `InvertedListScanner` provides the core distance computation logic [faiss/IndexIVF.h:460-533]().
- `set_query()`: Initializes query state.
- `set_list()`: Provides coarse quantization context.
- `distance_to_code()`: Computes query-to-code distances.
- `scan_codes()`: Updates top-k results for a block of codes.

Sources: [faiss/IndexIVF.cpp:160-278](), [faiss/IndexIVFPQ.cpp:164-186](), [faiss/IndexIVFFlat.cpp:102-125](), [faiss/IndexIVFAdditiveQuantizer.cpp:66-91]()

---

# Page: Graph-Based Indexes

# Graph-Based Indexes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchs/bench_hnsw_flat_panorama.py](benchs/bench_hnsw_flat_panorama.py)
- [faiss/IndexBinaryHNSW.cpp](faiss/IndexBinaryHNSW.cpp)
- [faiss/IndexHNSW.cpp](faiss/IndexHNSW.cpp)
- [faiss/IndexHNSW.h](faiss/IndexHNSW.h)
- [faiss/IndexNNDescent.cpp](faiss/IndexNNDescent.cpp)
- [faiss/IndexNSG.cpp](faiss/IndexNSG.cpp)
- [faiss/IndexNSG.h](faiss/IndexNSG.h)
- [faiss/impl/AuxIndexStructures.h](faiss/impl/AuxIndexStructures.h)
- [faiss/impl/ClusteringInitialization.cpp](faiss/impl/ClusteringInitialization.cpp)
- [faiss/impl/HNSW.cpp](faiss/impl/HNSW.cpp)
- [faiss/impl/HNSW.h](faiss/impl/HNSW.h)
- [faiss/impl/NNDescent.cpp](faiss/impl/NNDescent.cpp)
- [faiss/impl/NNDescent.h](faiss/impl/NNDescent.h)
- [faiss/impl/NSG.cpp](faiss/impl/NSG.cpp)
- [faiss/impl/NSG.h](faiss/impl/NSG.h)
- [faiss/impl/Panorama.cpp](faiss/impl/Panorama.cpp)
- [faiss/impl/Panorama.h](faiss/impl/Panorama.h)
- [tests/test_flat_panorama.py](tests/test_flat_panorama.py)
- [tests/test_hnsw_panorama.py](tests/test_hnsw_panorama.py)
- [tests/test_ivf_flat_panorama.py](tests/test_ivf_flat_panorama.py)
- [tests/test_refine_panorama.py](tests/test_refine_panorama.py)

</details>



This document covers the graph-based index implementations in Faiss, including Hierarchical Navigable Small World (HNSW), Navigating Spreading-out Graph (NSG), and Nearest Neighbor Descent (NNDescent). These indexes provide efficient approximate nearest neighbor search by constructing and traversing graph structures where nodes represent vectors and edges represent proximity.

## HNSW: Hierarchical Navigable Small World

HNSW is the primary graph-based index in Faiss. it separates the graph topology (`HNSW` class) from the vector storage (`Index* storage`), allowing the graph to be built on top of flat, PQ, or SQ encoded vectors.

### Architecture and Component Interaction

The `IndexHNSW` class acts as a wrapper that manages both the `HNSW` link structure and an underlying `storage` index.

**HNSW Class Hierarchy and Data Flow**
```mermaid
graph TB
    subgraph "faiss::IndexHNSW Hierarchy"
        Index["Index<br/>d, metric_type"]
        IndexHNSW["IndexHNSW<br/>hnsw: HNSW<br/>storage: Index*"]
    end
    
    subgraph "Specialized Implementations"
        IndexHNSWFlat["IndexHNSWFlat<br/>storage: IndexFlat"]
        IndexHNSWPQ["IndexHNSWPQ<br/>storage: IndexPQ"]
        IndexHNSWSQ["IndexHNSWSQ<br/>storage: IndexScalarQuantizer"]
        IndexHNSW2Level["IndexHNSW2Level<br/>storage: Index2Layer"]
    end

    subgraph "Core Graph Engine"
        HNSW["HNSW (impl/HNSW.h)<br/>levels: std::vector&lt;int&gt;<br/>neighbors: MaybeOwnedVector&lt;int32_t&gt;<br/>offsets: std::vector&lt;size_t&gt;"]
        DistanceComputer["DistanceComputer (impl/DistanceComputer.h)<br/>set_query()<br/>operator()"]
    end

    subgraph "Search State"
        VisitedTable["VisitedTable (impl/VisitedTable.h)<br/>visited: std::vector&lt;uint8_t&gt;"]
        MinimaxHeap["MinimaxHeap (impl/HNSW.h)<br/>ids: std::vector&lt;int32_t&gt;<br/>dis: std::vector&lt;float&gt;"]
    end

    Index --> IndexHNSW
    IndexHNSW --> IndexHNSWFlat
    IndexHNSW --> IndexHNSWPQ
    IndexHNSW --> IndexHNSWSQ
    
    IndexHNSW -- "owns" --> HNSW
    IndexHNSW -- "delegates to" --> DistanceComputer
    HNSW -- "uses during search" --> VisitedTable
    HNSW -- "manages candidates" --> MinimaxHeap
```
Sources: [faiss/IndexHNSW.h:30-50](), [faiss/impl/HNSW.h:58-134](), [faiss/IndexHNSW.cpp:214-222]()

### HNSW Construction and efConstruction

Construction is performed incrementally. For each new vector, a maximum level is sampled from an exponential distribution. The vector is then inserted into all levels from its maximum level down to level 0.

- **`efConstruction`**: Controls the size of the candidate list during the search for neighbors to link to. Higher values result in a higher quality graph but slower build times. [faiss/impl/HNSW.h:141-141]()
- **`M`**: The number of neighbors to store for each node. Level 0 stores `2 * M` neighbors, while higher levels store `M` neighbors. [faiss/impl/HNSW.h:165-167]()

**Construction Call Sequence**
1. `IndexHNSW::add` calls `hnsw_add_vertices`. [faiss/IndexHNSW.cpp:60-62]()
2. `HNSW::prepare_level_tab` allocates memory for the new nodes. [faiss/impl/HNSW.cpp:211-222]()
3. `HNSW::add_with_locks` performs a greedy search to find entry points at each level and then calls `add_links_starting_from`. [faiss/impl/HNSW.cpp:531-582]()
4. `HNSW::shrink_neighbor_list` prunes the neighbor candidates to maintain the degree constraint while favoring diversity. [faiss/impl/HNSW.cpp:229-270]()

### HNSW Search and efSearch

Search starts at the `entry_point` on the `max_level`. It performs a greedy traversal to find the closest node at the current level before descending to the next level. At level 0, it performs a multi-candidate search (BFS-like) using a priority queue of size `efSearch`.

- **`efSearch`**: The size of the search beam. Increasing this improves recall at the expense of latency. [faiss/impl/HNSW.h:51-51]()
- **`check_relative_distance`**: A termination criterion that stops the search if the candidates in the queue are significantly farther than the current best results. [faiss/impl/HNSW.h:152-152]()

Sources: [faiss/impl/HNSW.cpp:937-996](), [faiss/impl/HNSW.cpp:592-735]()

## Panorama Progressive Pruning

`IndexHNSWFlatPanorama` is an extension that implements progressive pruning to accelerate search in high-dimensional spaces (typically $d > 512$).

- **Mechanism**: It maintains lower and upper bounds on distances using partial inner products (Cauchy-Schwarz bounds). [faiss/IndexHNSW.h:152-162]()
- **`num_panorama_levels`**: Controls the granularity of the progressive refinement. Candidates are eliminated early if their lower bound distance exceeds the current search threshold. [faiss/IndexHNSW.h:169-170]()
- **Data Structure**: Uses `cum_sums` to store partial energy of vectors to facilitate fast bound computation. [faiss/IndexHNSW.h:177-182]()

Sources: [faiss/IndexHNSW.h:139-163](), [faiss/impl/Panorama.h:15-30]()

## NSG: Navigating Spreading-out Graph

NSG is a graph-based index designed for low-latency search by ensuring the graph has a small diameter and high search efficiency.

- **`R`**: The maximum degree of the nodes in the final graph. [faiss/impl/NSG.h:125-125]()
- **`L`**: The search list size used during the `link` phase of construction. [faiss/impl/NSG.h:126-126]()
- **`C`**: The candidate pool size during construction. [faiss/impl/NSG.h:127-127]()

**NSG Build Process**
1. **Initialize**: Compute a "center" point of the dataset to serve as the `enterpoint`. [faiss/impl/NSG.cpp:210-244]()
2. **KNN Graph**: Requires a pre-built KNN graph (often built via NNDescent). [faiss/impl/NSG.cpp:140-143]()
3. **Link**: For each node, perform a search on the graph and select neighbors using the NSG selection algorithm (favoring nodes that "spread out"). [faiss/impl/NSG.cpp:158-175]()
4. **Tree Grow**: Ensure the graph is fully connected by attaching unlinked components to the entry point. [faiss/impl/NSG.cpp:177-177]()

Sources: [faiss/impl/NSG.h:24-38](), [faiss/impl/NSG.cpp:140-202]()

## NNDescent: KNN Graph Construction

NNDescent is an iterative algorithm used to build a K-Nearest Neighbor (KNN) graph. It is often used as a preprocessing step for NSG.

**NNDescent Algorithm Logic**
```mermaid
graph TD
    init["init_graph()<br/>Randomly initialize neighbors"] --> iter_loop["for (i = 0; i < iter; i++)"]
    iter_loop --> update["update()<br/>Sample new/old neighbors for local join"]
    update --> join["join()<br/>Local join: compare neighbors of neighbors"]
    join --> insert["Nhood::insert()<br/>Update candidate pool if closer node found"]
    insert --> eval["eval_recall()<br/>Check convergence"]
    eval --> iter_loop
```
Sources: [faiss/impl/NNDescent.cpp:162-178](), [faiss/impl/NNDescent.cpp:182-240](), [faiss/impl/NNDescent.h:91-152]()

- **`S`**: Number of sample neighbors to be updated for each node per iteration. [faiss/impl/NNDescent.h:137-137]()
- **`iter`**: Number of iterations to run. [faiss/impl/NNDescent.h:140-140]()
- **Local Join**: The core optimization where nodes $u$ and $v$ are compared only if they share a neighbor $w$ in the current graph. [faiss/impl/NNDescent.cpp:78-90]()

## Binary HNSW

`IndexBinaryHNSW` provides HNSW support for binary vectors using Hamming distance. It uses an `IndexBinaryFlat` as the internal storage.

- **Storage**: `storage` is an `IndexBinary*`. [faiss/IndexBinaryHNSW.h:29-29]()
- **Distance**: Uses `HammingDistanceComputer` via the `get_distance_computer()` interface. [faiss/IndexBinaryHNSW.cpp:122-123]()

Sources: [faiss/IndexBinaryHNSW.h:10-35](), [faiss/IndexBinaryHNSW.cpp:175-189]()

## Summary of Parameters

| Parameter | Index | Phase | Role |
|-----------|-------|-------|------|
| `efConstruction` | HNSW | Build | Candidate pool size for neighbor selection |
| `M` | HNSW | Build | Max neighbors per node (2*M at level 0) |
| `efSearch` | HNSW | Search | Search beam width |
| `R` | NSG | Build | Max degree of the graph |
| `search_L` | NSG | Search | Search path length |
| `iter` | NNDescent | Build | Number of refinement iterations |

Sources: [faiss/impl/HNSW.h:141-144](), [faiss/impl/NSG.h:125-130](), [faiss/impl/NNDescent.h:137-142]()

---

# Page: Fast Scan Indexes

# Fast Scan Indexes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [faiss/IndexFastScan.cpp](faiss/IndexFastScan.cpp)
- [faiss/IndexFastScan.h](faiss/IndexFastScan.h)
- [faiss/IndexIVFAdditiveQuantizerFastScan.cpp](faiss/IndexIVFAdditiveQuantizerFastScan.cpp)
- [faiss/IndexIVFAdditiveQuantizerFastScan.h](faiss/IndexIVFAdditiveQuantizerFastScan.h)
- [faiss/IndexIVFFastScan.cpp](faiss/IndexIVFFastScan.cpp)
- [faiss/IndexIVFFastScan.h](faiss/IndexIVFFastScan.h)
- [faiss/IndexIVFIndependentQuantizer.cpp](faiss/IndexIVFIndependentQuantizer.cpp)
- [faiss/IndexIVFPQFastScan.cpp](faiss/IndexIVFPQFastScan.cpp)
- [faiss/IndexIVFPQFastScan.h](faiss/IndexIVFPQFastScan.h)
- [faiss/IndexIVFRaBitQFastScan.cpp](faiss/IndexIVFRaBitQFastScan.cpp)
- [faiss/IndexIVFRaBitQFastScan.h](faiss/IndexIVFRaBitQFastScan.h)
- [faiss/IndexRaBitQFastScan.cpp](faiss/IndexRaBitQFastScan.cpp)
- [faiss/IndexRaBitQFastScan.h](faiss/IndexRaBitQFastScan.h)
- [faiss/impl/fast_scan/accumulate_loops.h](faiss/impl/fast_scan/accumulate_loops.h)
- [faiss/impl/fast_scan/decompose_qbs.h](faiss/impl/fast_scan/decompose_qbs.h)
- [faiss/impl/fast_scan/fast_scan.cpp](faiss/impl/fast_scan/fast_scan.cpp)
- [faiss/impl/fast_scan/fast_scan.h](faiss/impl/fast_scan/fast_scan.h)
- [faiss/impl/fast_scan/impl-neon.cpp](faiss/impl/fast_scan/impl-neon.cpp)
- [faiss/impl/fast_scan/kernels_simd256.h](faiss/impl/fast_scan/kernels_simd256.h)
- [faiss/impl/fast_scan/kernels_simd512.h](faiss/impl/fast_scan/kernels_simd512.h)
- [faiss/impl/fast_scan/rabitq_result_handler.h](faiss/impl/fast_scan/rabitq_result_handler.h)
- [faiss/impl/fast_scan/simd_result_handlers.h](faiss/impl/fast_scan/simd_result_handlers.h)
- [tests/test_fastscan_filter.cpp](tests/test_fastscan_filter.cpp)
- [tests/test_fastscan_filter.py](tests/test_fastscan_filter.py)
- [tests/test_pqfs_unaligned.cpp](tests/test_pqfs_unaligned.cpp)
- [tests/test_single_query_collect_handler.cpp](tests/test_single_query_collect_handler.cpp)

</details>



## Purpose and Scope

Fast Scan indexes are SIMD-optimized variants of quantized indexes that achieve 5-10x search speedup compared to standard implementations. They use uint8 quantized look-up tables (LUTs) and blocked memory layouts to enable efficient SIMD accumulation operations.

This page covers the technical implementation of `IndexFastScan`, `IndexIVFFastScan`, and their specialized variants like `IndexIVFPQFastScan` and `IndexIVFRaBitQFastScan`.

**Sources:** [faiss/IndexFastScan.h:22-34](), [faiss/IndexIVFFastScan.h:20-40]()

## Overview

FastScan indexes optimize the asymmetric distance computation (ADC) used in quantized search. In standard quantized search, distances between a query and database codes are computed using floating-point look-up tables. FastScan quantizes these LUTs to uint8 and rearranges database codes into blocks, enabling:

1.  **SIMD Accumulation**: uint8 values are accumulated using 8-bit or 16-bit SIMD instructions (AVX2, AVX512, NEON).
2.  **Blocked Code Layout**: Codes are organized in blocks of size `bbs` (typically 32 or 64) to match SIMD register widths.
3.  **Reduced Memory Bandwidth**: uint8 LUTs are significantly smaller than float32 LUTs, improving cache residency.

The core tradeoff is a small accuracy loss (typically <1% in recall) due to the second level of quantization (LUT quantization) in exchange for significant throughput gains.

**Sources:** [faiss/IndexFastScan.cpp:228-240](), [faiss/IndexIVFFastScan.cpp:43-52]()

## Architecture and Entity Mapping

The FastScan system bridges high-level index structures with low-level SIMD kernels.

### Entity Relationship Diagram

```mermaid
classDiagram
    class IndexFastScan {
        +int bbs
        +size_t M
        +AlignedTable codes
        +compute_quantized_LUT()
    }
    class IndexIVFFastScan {
        +int bbs
        +int implem
        +Quantizer fine_quantizer
        +search_preassigned()
    }
    class BlockInvertedLists {
        +CodePacker packer
        +std::vector codes
    }
    class CodePackerPQ4 {
        +pack_1()
        +unpack_1()
    }
    class FastScanCodeScanner {
        <<interface>>
        +accumulate_loop()
        +accumulate_loop_qbs()
    }

    IndexFastScan <|-- IndexPQFastScan
    IndexFastScan <|-- IndexRaBitQFastScan
    IndexIVFFastScan <|-- IndexIVFPQFastScan
    IndexIVFFastScan <|-- IndexIVFRaBitQFastScan
    IndexIVFFastScan *-- BlockInvertedLists
    BlockInvertedLists o-- CodePackerPQ4
    IndexFastScan ..> FastScanCodeScanner : make_knn_scanner()
```
**Sources:** [faiss/IndexFastScan.h:35-55](), [faiss/IndexIVFFastScan.h:42-63](), [faiss/IndexIVFFastScan.cpp:89-94](), [faiss/impl/fast_scan/fast_scan.h:178-204]()

### Data Flow: Vector Addition

```mermaid
sequenceDiagram
    participant User
    participant Index as IndexIVFFastScan
    participant Packer as CodePackerPQ4
    participant InvLists as BlockInvertedLists

    User->>Index: add_with_ids(n, x, ids)
    Index->>Index: quantizer->assign()
    Index->>Index: encode_vectors()
    Index->>Packer: pq4_pack_codes_range()
    Note over Packer: Rearrange codes into<br/>bbs-sized SIMD blocks
    Index->>InvLists: add_entries()
    InvLists-->>User: Done
```
**Sources:** [faiss/IndexIVFFastScan.cpp:115-221](), [faiss/impl/fast_scan/fast_scan.cpp:109-166]()

## Core Concepts

### Blocked Code Layout (`bbs`)

Database codes are not stored sequentially. Instead, they are grouped into blocks of size `bbs` (Build Block Size). This layout is required for the SIMD kernels to process multiple vectors in a single register.

*   **`bbs`**: Must be a multiple of 32 [faiss/IndexIVFFastScan.cpp:69-70]().
*   **Storage**: Handled by `BlockInvertedLists` [faiss/IndexIVFFastScan.cpp:83-87]().
*   **Packing**: Performed by `pq4_pack_codes` or `pq4_pack_codes_range` [faiss/impl/fast_scan/fast_scan.cpp:48-107]().

### Implementation Variants (`implem`)

The `implem` parameter selects the search kernel. Values 10-15 typically refer to SIMD-optimized versions:
*   **10/12**: Optimized int16 search with heap collection [faiss/IndexIVFFastScan.h:30-32]().
*   **14/15**: Internally multithreaded implementation over `nq * nprobe` [faiss/IndexIVFFastScan.h:34-35]().

### Query Batching (`qbs`)

The `qbs` (Query Block Size) parameter defines how many query vectors are processed together in the inner loop of the kernel to maximize register reuse.
*   **`qbs`**: Set at search time [faiss/IndexIVFFastScan.h:59-60]().
*   **Functions**: `pq4_preferred_qbs` and `pq4_qbs_to_nq` manage these blocks [faiss/impl/fast_scan/fast_scan.h:127-132]().

## Specialized Index Types

### IndexIVFPQFastScan
The standard FastScan implementation for 4-bit Product Quantization.
*   **Initialization**: Uses `init_fastscan` with `nbits=4` [faiss/IndexIVFPQFastScan.cpp:55-57]().
*   **LUT Computation**: `compute_LUT` generates distance tables for the coarse centroids [faiss/IndexIVFPQFastScan.cpp:218-228]().

### IndexIVFRaBitQFastScan
A specialized FastScan index for RaBitQ (Random Bit Quantization).
*   **Per-vector Storage**: Stores auxiliary factors alongside the bit patterns [faiss/IndexIVFRaBitQFastScan.cpp:106-108]().
*   **Post-processing**: `postprocess_packed_codes` writes these factors into the block auxiliary regions [faiss/IndexIVFRaBitQFastScan.cpp:123-148]().
*   **Result Handling**: Uses `IVFRaBitQHeapHandler` to apply distance corrections during the SIMD scan [faiss/IndexIVFRaBitQFastScan.h:170-172]().

### IndexIVFAdditiveQuantizerFastScan
FastScan variant for Additive Quantizers (RQ/LSQ).
*   **Metric Support**: Supports L2 (using `ST_norm_lsq2x4` or `ST_norm_rq2x4`) and Inner Product [faiss/IndexIVFAdditiveQuantizerFastScan.cpp:54-63]().
*   **Norm Scaling**: Includes `estimate_norm_scale` to calibrate the 4-bit norm quantization [faiss/IndexIVFAdditiveQuantizerFastScan.cpp:190-235]().

## Key Functions and Classes

### `CodePackerPQ4`
Implements the `CodePacker` API specifically for 4-bit PQ FastScan layout.
*   **`pack_1`**: Packs a single flat code into the blocked structure [faiss/impl/fast_scan/fast_scan.cpp:250-255]().
*   **`unpack_1`**: Extracts a single code from the blocked structure [faiss/impl/fast_scan/fast_scan.cpp:257-262]().

### `FastScanCodeScanner`
An abstraction that bundles a SIMD result handler and an accumulation kernel.
*   **`accumulate_loop`**: The main search loop for `bbs > 32` [faiss/impl/fast_scan/fast_scan.h:185-193]().
*   **`accumulate_loop_qbs`**: Optimized loop for `bbs == 32` using query batching [faiss/impl/fast_scan/fast_scan.h:196-203]().

### `compute_quantized_LUT`
Transforms floating-point query distances into the uint8 format required by SIMD kernels.
*   **Logic**: Finds min/max distances to determine quantization scale and bias [faiss/IndexFastScan.cpp:228-250]().

**Sources:** [faiss/IndexFastScan.cpp:103-113](), [faiss/IndexIVFFastScan.cpp:223-225](), [faiss/impl/fast_scan/fast_scan.cpp:236-248]()

## Summary Table: Parameters

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `bbs` | `int` | - | Build Block Size (vectors per SIMD block). Must be multiple of 32. |
| `nbits` | `size_t` | 4 | Bits per subquantizer. FastScan is optimized for 4-bit. |
| `implem` | `int` | 0 | Kernel implementation ID (0=auto, 10-15=SIMD). |
| `qbs` | `int` | 0 | Query Block Size for batching queries in kernels. |
| `by_residual`| `bool` | false | Whether to quantize residuals (often false in FastScan for speed). |

**Sources:** [faiss/IndexIVFFastScan.h:44-60](), [faiss/IndexIVFFastScan.cpp:49-51](), [faiss/IndexIVFPQFastScan.cpp:43-53]()

---

# Page: Product Quantization Indexes

# Product Quantization Indexes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [faiss/IndexBinaryHNSW.h](faiss/IndexBinaryHNSW.h)
- [faiss/IndexBinaryHash.h](faiss/IndexBinaryHash.h)
- [faiss/IndexIVFSpectralHash.h](faiss/IndexIVFSpectralHash.h)
- [faiss/IndexNNDescent.h](faiss/IndexNNDescent.h)
- [faiss/IndexPQ.h](faiss/IndexPQ.h)
- [faiss/IndexRowwiseMinMax.h](faiss/IndexRowwiseMinMax.h)
- [faiss/gpu/perf/PerfClustering.cpp](faiss/gpu/perf/PerfClustering.cpp)
- [faiss/impl/ProductQuantizer.cpp](faiss/impl/ProductQuantizer.cpp)
- [faiss/impl/platform_macros.h](faiss/impl/platform_macros.h)
- [faiss/utils/distances.cpp](faiss/utils/distances.cpp)
- [faiss/utils/distances.h](faiss/utils/distances.h)
- [faiss/utils/distances_simd.cpp](faiss/utils/distances_simd.cpp)
- [tests/common_faiss_tests.py](tests/common_faiss_tests.py)
- [tests/test_callback.cpp](tests/test_callback.cpp)
- [tests/test_callback_py.py](tests/test_callback_py.py)
- [tests/test_clustering.py](tests/test_clustering.py)
- [tests/test_fast_scan.py](tests/test_fast_scan.py)
- [tests/test_fast_scan_ivf.py](tests/test_fast_scan_ivf.py)
- [tests/test_local_search_quantizer.py](tests/test_local_search_quantizer.py)

</details>



## Purpose and Scope

This page documents Faiss indexes that use Product Quantization (PQ) to compress vectors, including `IndexPQ` (flat PQ index) and `IndexIVFPQ` (IVF with PQ encoding). Product Quantization compresses vectors by independently quantizing subvectors, achieving significant memory reduction while enabling fast approximate search.

For Scalar Quantization indexes, see [5.4](). For Additive Quantization methods (RQ, LSQ), see [5.6](). For IVF fundamentals, see [5.2]().

---

## Product Quantization Overview

### Compression Strategy

Product Quantization decomposes a $d$-dimensional vector into $M$ subvectors of dimension `dsub = d/M`. Each subvector is independently quantized using a learned codebook of `ksub = 2^nbits` centroids. The vector is then represented by $M$ indices, each requiring `nbits` bits, resulting in a total code size of `M * nbits` bits.

**Key Parameters:**
- `M`: Number of subquantizers (must divide $d$ evenly) [[faiss/impl/ProductQuantizer.cpp:61-63]()]
- `nbits`: Bits per subquantizer (typically 8, supporting up to 24) [[faiss/impl/ProductQuantizer.cpp:65]()]
- `ksub = 2^nbits`: Codebook size per subquantizer [[faiss/impl/ProductQuantizer.cpp:67]()]
- `dsub = d/M`: Subvector dimension [[faiss/impl/ProductQuantizer.cpp:64]()]
- `code_size = ⌈M * nbits / 8⌉`: Bytes per code [[faiss/impl/ProductQuantizer.cpp:66]()]

**Product Quantization Data Flow**
```mermaid
graph TB
    VEC["Input Vector<br/>[d dimensions]"]
    SPLIT["Split into M subvectors<br/>dsub = d/M each"]
    
    subgraph "Subvector Quantization"
        SUB1["Subvector 1<br/>[0:dsub]"]
        SUB2["Subvector 2<br/>[dsub:2*dsub]"]
        SUBM["Subvector M<br/>[(M-1)*dsub:d]"]
        
        CB1["Codebook 1<br/>ksub centroids"]
        CB2["Codebook 2<br/>ksub centroids"]
        CBM["Codebook M<br/>ksub centroids"]
        
        CODE1["Index 1<br/>nbits"]
        CODE2["Index 2<br/>nbits"]
        CODEM["Index M<br/>nbits"]
    end
    
    FINAL["Compressed Code<br/>M * nbits bits"]
    
    VEC --> SPLIT
    SPLIT --> SUB1
    SPLIT --> SUB2
    SPLIT --> SUBM
    
    SUB1 --> CB1
    SUB2 --> CB2
    SUBM --> CBM
    
    CB1 --> CODE1
    SUB1 --> CB1
    CB2 --> CODE2
    SUB2 --> CB2
    CBM --> CODEM
    SUBM --> CBM
    
    CODE1 --> FINAL
    CODE2 --> FINAL
    CODEM --> FINAL
```

**Sources:** [faiss/impl/ProductQuantizer.cpp:51-71]()

---

## ProductQuantizer Core Class

### Class Structure

The `ProductQuantizer` class in [faiss/impl/ProductQuantizer.cpp]() provides the core PQ functionality used by all PQ-based indexes.

**Code Entity Mapping: ProductQuantizer**
```mermaid
classDiagram
    class Quantizer {
        <<abstract>>
        +size_t d
        +size_t code_size
    }

    class ProductQuantizer {
        +size_t M
        +size_t nbits
        +size_t dsub
        +size_t ksub
        +vector~float~ centroids
        +train_type_t train_type
        +Index* assign_index
        +train(n, x)
        +compute_code(x, code)
        +decode(code, x)
        +compute_distance_table(x, dis_table)
        +set_derived_values()
    }
    
    Quantizer <|-- ProductQuantizer
```

**Key Methods:**

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `train()` | Learn codebooks via k-means | [faiss/impl/ProductQuantizer.cpp:127-204]() |
| `compute_code()` | Encode single vector | [faiss/impl/ProductQuantizer.cpp:252-270]() |
| `decode()` | Reconstruct vector | [faiss/impl/ProductQuantizer.cpp:332-348]() |
| `compute_distance_table()` | Precompute distances | [faiss/impl/ProductQuantizer.cpp:400-450]() |

**Sources:** [faiss/impl/ProductQuantizer.cpp:51-71](), [faiss/impl/ProductQuantizer.h:1-120]()

---

## Training Process

### Training Algorithm

PQ training learns $M$ independent codebooks by running k-means on subvectors. If `train_type` is `Train_shared`, all subquantizers share the same codebook [[faiss/impl/ProductQuantizer.cpp:189-203]()].

**Training Flow**
```mermaid
graph TB
    START["Training Data<br/>n vectors × d dims"]
    
    subgraph "For each subquantizer m"
        EXTRACT["Extract subvectors<br/>xslice = x[:, m*dsub:(m+1)*dsub]"]
        KMEANS["Clustering clus(dsub, ksub)<br/>faiss::Clustering::train"]
        STORE["set_params<br/>Store centroids"]
    end
    
    TRAINED["Trained ProductQuantizer<br/>centroids vector"]
    
    START --> EXTRACT
    EXTRACT --> KMEANS
    KMEANS --> STORE
    STORE --> TRAINED
```

### Training Types

The `train_type_t` enum controls initialization and sharing strategy [[faiss/impl/ProductQuantizer.cpp:128-188]()]:

| Type | Description | Use Case |
|------|-------------|----------|
| `Train_default` | Standard independent k-means per subvector | General purpose |
| `Train_shared` | Single codebook learned from all subvectors | When dimensions are homogeneous |
| `Train_hypercube` | Initialize centroids on hypercube corners | [faiss/impl/ProductQuantizer.cpp:79-104]() |
| `Train_hypercube_pca` | PCA-based hypercube initialization | [faiss/impl/ProductQuantizer.cpp:106-125]() |
| `Train_hot_start` | Use existing centroids as starting point | Fine-tuning |

**Sources:** [faiss/impl/ProductQuantizer.cpp:127-204](), [faiss/impl/ProductQuantizer.h:53-70]()

---

## IndexPQ: Flat Product Quantization

`IndexPQ` (defined in [faiss/IndexPQ.h]()) provides a flat index using PQ encoding without IVF partitioning. It inherits from `IndexFlatCodes` [[faiss/IndexPQ.h:24]()].

### Search Algorithm

IndexPQ search uses **asymmetric distance computation** (ADC). The query remains in full precision while database codes are approximated by centroids.

**ADC Search Pipeline**
1. **Precompute distance tables**: For query vector $q$, compute distances to all $ksub$ centroids in each of the $M$ subspaces [[faiss/impl/ProductQuantizer.cpp:400-450]()].
2. **Table lookup**: For each database code, sum the precomputed distances across the $M$ subspaces.
3. **Heap maintenance**: Track the $k$ nearest neighbors.

**Sources:** [faiss/IndexPQ.h:24-110](), [faiss/impl/ProductQuantizer.cpp:400-450]()

---

## Distance Computation and SIMD

Faiss relies on optimized kernels for distance computation. For PQ, this involves precomputing lookup tables (LUTs) and then performing fast lookups.

### SIMD Dispatch

Distance functions are dispatched based on available CPU features (AVX2, AVX512, NEON, etc.) via `SIMDLevel` [[faiss/utils/distances.h:18-19]()].

- **L2 Distance**: `fvec_L2sqr` [[faiss/utils/distances_simd.cpp:93-103]()]
- **Inner Product**: `fvec_inner_product` [[faiss/utils/distances_simd.cpp:70-90]()]
- **Transposed Optimization**: `fvec_L2sqr_ny_transposed` provides optimized computation when database vectors are stored in a transposed layout [[faiss/utils/distances_simd.cpp:46-67]()].

**Sources:** [faiss/utils/distances.cpp:59-170](), [faiss/utils/distances_simd.cpp:33-171](), [faiss/impl/platform_macros.h:89-105]()

---

## Polysemous Training

Polysemous codes enable a two-stage search: a fast Hamming distance pre-filter followed by standard PQ distance computation [[faiss/IndexPQ.h:58-82]()].

1. **Training**: Centroids are reordered such that their binary indices (the PQ codes) are correlated with their L2 distances in the original space. This is managed by the `PolysemousTraining` class [[faiss/IndexPQ.h:61]()].
2. **Search**: Candidates are first filtered using a Hamming distance threshold `polysemous_ht`. Only those passing the filter proceed to the expensive ADC calculation [[faiss/IndexPQ.h:83-91]()].

**Search Types (`Search_type_t`):**
- `ST_PQ`: Standard asymmetric PQ search.
- `ST_SDC`: Symmetric distance computation (distance between two PQ codes).
- `ST_polysemous`: Hamming filter + PQ combination.

**Sources:** [faiss/IndexPQ.h:58-91]()

---

## Transposed Centroid Optimization

To maximize cache efficiency and SIMD utilization during distance table computation, Faiss often uses a transposed layout for centroids. 

- **Standard Layout**: Centroids stored as `[M][ksub][dsub]`.
- **Transposed Layout**: Centroids stored as `[M][dsub][ksub]`.

The function `fvec_L2sqr_ny_transposed` is specifically designed to handle these cases, allowing SIMD lanes to process multiple centroids simultaneously across the `ksub` dimension [[faiss/utils/distances_simd.cpp:46-67]()].

**Sources:** [faiss/utils/distances_simd.cpp:46-67](), [faiss/utils/distances.h:161-178]()

---

## Multi-Index Quantization

The `MultiIndexQuantizer` allows for very large codebooks by treating the Cartesian product of sub-centroids as virtual centroids for a larger space [[faiss/IndexPQ.h:136-162]()].

- `MultiIndexQuantizer`: Uses a `ProductQuantizer` to define the virtual centroids.
- `MultiIndexQuantizer2`: Uses $M$ sub-indexes to perform the assignment in each subspace independently [[faiss/IndexPQ.h:169-191]()].

**Sources:** [faiss/IndexPQ.h:136-191]()

---

## Summary of Code Entities

| Class/Function | File | Description |
|----------------|------|-------------|
| `ProductQuantizer` | [faiss/impl/ProductQuantizer.h:24]() | Core logic for PQ encoding/decoding and training. |
| `IndexPQ` | [faiss/IndexPQ.h:24]() | Flat index implementation using PQ codes. |
| `fvec_L2sqr_ny_transposed` | [faiss/utils/distances.h:161]() | Optimized distance kernel for transposed centroids. |
| `PolysemousTraining` | [faiss/impl/PolysemousTraining.h]() | Optimizer for Hamming-friendly PQ code assignment. |
| `MultiIndexQuantizer` | [faiss/IndexPQ.h:136]() | Quantizer with virtual centroids from Cartesian products. |

**Sources:** [faiss/impl/ProductQuantizer.h:1-120](), [faiss/IndexPQ.h:1-196](), [faiss/utils/distances.h:1-250]()

---

# Page: Additive Quantization Indexes

# Additive Quantization Indexes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchs/bench_quantizer.py](benchs/bench_quantizer.py)
- [faiss/IndexAdditiveQuantizer.cpp](faiss/IndexAdditiveQuantizer.cpp)
- [faiss/impl/AdditiveQuantizer.cpp](faiss/impl/AdditiveQuantizer.cpp)
- [faiss/impl/AdditiveQuantizer.h](faiss/impl/AdditiveQuantizer.h)
- [faiss/impl/LocalSearchQuantizer.cpp](faiss/impl/LocalSearchQuantizer.cpp)
- [faiss/impl/LocalSearchQuantizer.h](faiss/impl/LocalSearchQuantizer.h)
- [faiss/impl/ProductAdditiveQuantizer.cpp](faiss/impl/ProductAdditiveQuantizer.cpp)
- [faiss/impl/ProductQuantizer-inl.h](faiss/impl/ProductQuantizer-inl.h)
- [faiss/impl/ResidualQuantizer.cpp](faiss/impl/ResidualQuantizer.cpp)
- [faiss/impl/ResidualQuantizer.h](faiss/impl/ResidualQuantizer.h)
- [faiss/impl/residual_quantizer_encode_steps.cpp](faiss/impl/residual_quantizer_encode_steps.cpp)
- [faiss/impl/residual_quantizer_encode_steps.h](faiss/impl/residual_quantizer_encode_steps.h)
- [tests/test_residual_quantizer.py](tests/test_residual_quantizer.py)

</details>



This document covers the additive quantization system in Faiss, which provides efficient vector compression through learned codebooks that sum rather than concatenate sub-vectors. For product quantization where sub-vectors are concatenated, see [5.5](). For fast scan implementations optimized for SIMD operations, see [5.4]().

## Overview

Additive quantization compresses vectors by representing them as sums of codewords from multiple learned codebooks, rather than concatenating sub-vectors as in product quantization. This approach often achieves better reconstruction quality and supports advanced search optimizations through lookup tables (LUTs).

The system centers around the abstract `AdditiveQuantizer` base class and provides two main implementations:
- **Residual Quantization (RQ)**: Uses beam search for progressive refinement during encoding. [faiss/impl/ResidualQuantizer.h:27-146]()
- **Local Search Quantization (LSQ)**: Uses iterative conditional mode (ICM) and simulated annealing. [faiss/impl/LocalSearchQuantizer.h:45-175]()

Sources: [faiss/impl/AdditiveQuantizer.h:20-26](), [faiss/IndexAdditiveQuantizer.cpp:25-31]()

## Architecture Overview

### Core Components

```mermaid
graph TB
    subgraph "Abstract Base"
        AQ["AdditiveQuantizer"]
        QUANTIZER["Quantizer"]
        QUANTIZER --> AQ
    end
    
    subgraph "Main Implementations"
        RQ["ResidualQuantizer"]
        LSQ["LocalSearchQuantizer"]
        PAQ["ProductAdditiveQuantizer"]
        AQ --> RQ
        AQ --> LSQ
        AQ --> PAQ
    end
    
    subgraph "Index Integration"
        IAQ["IndexAdditiveQuantizer"]
        IRQ["IndexResidualQuantizer"]
        ILSQ["IndexLocalSearchQuantizer"]
        
        AQ --> IAQ
        IAQ --> IRQ
        IAQ --> ILSQ
    end
    
    subgraph "Coarse Quantizers"
        ACQ["AdditiveCoarseQuantizer"]
        RCQ["ResidualCoarseQuantizer"]
        LSCQ["LocalSearchCoarseQuantizer"]
        AQ --> ACQ
        ACQ --> RCQ
        ACQ --> LSCQ
    end
```

Sources: [faiss/impl/AdditiveQuantizer.h:26](), [faiss/impl/ResidualQuantizer.h:27](), [faiss/impl/LocalSearchQuantizer.h:45](), [faiss/impl/ProductAdditiveQuantizer.h:22](), [faiss/IndexAdditiveQuantizer.h:25-114]()

### Data Flow and Encoding Process

```mermaid
graph LR
    subgraph "Input"
        X["float* x\n(n × d vectors)"]
    end
    
    subgraph "Training"
        TRAIN["train(n, x)"]
        CODEBOOKS["codebooks\n(M codebooks)"]
        X --> TRAIN
        TRAIN --> CODEBOOKS
    end
    
    subgraph "Encoding"
        ENCODE["compute_codes_add_centroids()"]
        CODES["uint8_t* codes\n(n × code_size)"]
        X --> ENCODE
        CODEBOOKS --> ENCODE
        ENCODE --> CODES
    end
    
    subgraph "Decoding"
        DECODE["decode()"]
        RECONSTRUCTED["float* x_recon\n(n × d vectors)"]
        CODES --> DECODE
        CODEBOOKS --> DECODE
        DECODE --> RECONSTRUCTED
    end
```

Sources: [faiss/impl/AdditiveQuantizer.h:102-117](), [faiss/impl/AdditiveQuantizer.h:141-152](), [faiss/impl/AdditiveQuantizer.cpp:131-155]()

## Core AdditiveQuantizer Interface

The `AdditiveQuantizer` class defines the fundamental interface and data structures. Unlike Product Quantization which splits the vector into sub-dimensions, Additive Quantization keeps the full dimensionality `d` and sums contributions from `M` codebooks. [faiss/impl/AdditiveQuantizer.h:20-25]()

### Key Data Members

| Member | Type | Purpose |
|--------|------|---------|
| `M` | `size_t` | Number of codebooks |
| `nbits` | `std::vector<size_t>` | Bits per codebook |
| `codebooks` | `std::vector<float>` | Concatenated codebook data (size total_codebook_size * d) |
| `codebook_offsets` | `std::vector<uint64_t>` | Start indices for each codebook in the table |
| `search_type` | `Search_type_t` | Controls search optimization strategy |
| `norm_min`, `norm_max` | `float` | Bounds for norm quantization |

Sources: [faiss/impl/AdditiveQuantizer.h:27-47](), [faiss/impl/AdditiveQuantizer.h:159-162]()

### Search Types

The `Search_type_t` enum controls how distances are computed and how norms are stored. This is critical for performance as it determines whether the index uses full decompression or fast Lookup Tables (LUT). [faiss/impl/AdditiveQuantizer.h:71-87]()

| Search Type | Description | Norm Bits |
|------------|-------------|--------------|
| `ST_decompress` | Decompress database vectors for exact distance | 0 |
| `ST_LUT_nonorm` | Use LUT, no norms (OK for IP) | 0 |
| `ST_norm_float` | LUT with float32 norm stored with vector | 32 |
| `ST_norm_qint8` | LUT with 8-bit linear quantized norm | 8 |
| `ST_norm_qint4` | LUT with 4-bit linear quantized norm | 4 |
| `ST_norm_cqint8` | LUT with 8-bit non-uniform (clustered) quantized norm | 8 |
| `ST_norm_lsq2x4` | LUT with 2x4 bits LSQ as norm quantizer | 8 |
| `ST_norm_rq2x4` | LUT with 2x4 bits RQ as norm quantizer | 8 |

Sources: [faiss/impl/AdditiveQuantizer.h:71-86](), [faiss/impl/AdditiveQuantizer.cpp:80-101]()

## Residual Quantization (RQ)

### Implementation Details

`ResidualQuantizer` uses a greedy approach refined by beam search. At each step `m`, it finds the codeword that best approximates the current residual (error) from the previous steps. [faiss/impl/ResidualQuantizer.cpp:131-140]()

```mermaid
graph TB
    subgraph "Training Process (ResidualQuantizer::train)"
        INIT["Initialize residuals = x"]
        LOOP["For m = 0 to M-1"]
        KMEANS["Clustering/K-means on residuals"]
        CB_STORE["Store centroids in codebooks"]
        BEAM["beam_search_encode_step\nUpdate residuals for next level"]
        
        INIT --> LOOP
        LOOP --> KMEANS
        KMEANS --> CB_STORE
        CB_STORE --> BEAM
        BEAM --> LOOP
    end
```

Sources: [faiss/impl/ResidualQuantizer.cpp:131-250](), [faiss/impl/residual_quantizer_encode_steps.cpp:46-60]()

### Beam Search Encoding

The quality of RQ depends on the `max_beam_size`. During `compute_codes`, Faiss maintains a "beam" of the `L` best partial reconstructions. [faiss/impl/ResidualQuantizer.h:57-58]()

1.  **Expansion**: For each candidate in the current beam, evaluate all `K` codewords in the next codebook. [faiss/impl/residual_quantizer_encode_steps.cpp:61-92]()
2.  **Pruning**: Keep only the top `L` candidates with the smallest reconstruction error. [faiss/impl/residual_quantizer_encode_steps.cpp:145-181]()
3.  **Approximation**: Use `approx_topk_mode` (e.g., `APPROX_TOPK_BUCKETS_B8_D3`) to speed up the selection of the top `L` candidates. [faiss/impl/residual_quantizer_encode_steps.cpp:159-171]()

Sources: [faiss/impl/ResidualQuantizer.cpp:470-500](), [faiss/impl/residual_quantizer_encode_steps.cpp:46-181]()

## Local Search Quantization (LSQ)

### Implementation Strategy

`LocalSearchQuantizer` treats quantization as an optimization problem, minimizing the reconstruction error `||x - Σ codebooks[m][codes[m]]||^2` through joint optimization of codes and codebooks. [faiss/impl/LocalSearchQuantizer.h:29-44]()

```mermaid
graph TB
    subgraph "LSQ Training Loop (LocalSearchQuantizer::train)"
        RAND["Randomly initialize codes"]
        ITER["For train_iters iterations"]
        UCB["update_codebooks\n(Solve Least Squares)"]
        PERT["perturb_codebooks\n(Simulated Annealing)"]
        ICM["icm_encode\n(Optimize codes)"]
        
        RAND --> ITER
        ITER --> UCB
        UCB --> PERT
        PERT --> ICM
        ICM --> ITER
    end
```

Sources: [faiss/impl/LocalSearchQuantizer.cpp:175-250](), [faiss/impl/LocalSearchQuantizer.h:48-60]()

### ICM Encoding

Encoding in LSQ uses Iterative Conditional Mode (ICM). It iterates through codebooks, fixing all `M-1` codes and finding the optimal code for the `m`-th codebook. [faiss/impl/LocalSearchQuantizer.h:108-113]()

-   **Unary Terms**: The interaction between the vector `x` and the codewords. [faiss/impl/LocalSearchQuantizer.cpp:684-703]()
-   **Binary Terms**: The interaction (dot products) between codewords of different codebooks. [faiss/impl/LocalSearchQuantizer.cpp:480-496]()

Sources: [faiss/impl/LocalSearchQuantizer.cpp:497-533](), [faiss/impl/LocalSearchQuantizer.h:124-129]()

## Index Integration

### IndexAdditiveQuantizer

`IndexAdditiveQuantizer` is a `IndexFlatCodes` subclass that stores vectors as additive codes. [faiss/IndexAdditiveQuantizer.cpp:25-31]()

### Distance Computation Strategies

The index provides two `DistanceComputer` implementations:

1.  **`AQDistanceComputerDecompress`**: Used when `search_type` is `ST_decompress`. It decodes the codes into the original space before computing distance. [faiss/IndexAdditiveQuantizer.cpp:39-72]()
2.  **`AQDistanceComputerLUT`**: Used for optimized search. It precomputes a Look-Up Table (LUT) of distances between the query and all codewords in all codebooks. Distance is then a sum of `M` lookups. [faiss/IndexAdditiveQuantizer.cpp:74-110]()

Sources: [faiss/IndexAdditiveQuantizer.cpp:188-216](), [faiss/IndexAdditiveQuantizer.cpp:149-184]()

## Product Additive Quantization

`ProductAdditiveQuantizer` (PAQ) combines Product Quantization with Additive Quantization. It splits the vector into `nsplits` sub-vectors and applies an `AdditiveQuantizer` (RQ or LSQ) to each sub-vector. [faiss/impl/ProductAdditiveQuantizer.h:22-26]()

-   **Training**: Each sub-quantizer is trained independently on its sub-vector space. [faiss/impl/ProductAdditiveQuantizer.cpp:88-109]()
-   **Encoding**: Codes are computed for each split and then bit-packed into a single code. [faiss/impl/ProductAdditiveQuantizer.cpp:139-150]()

Sources: [faiss/impl/ProductAdditiveQuantizer.cpp:44-76](), [faiss/impl/ProductAdditiveQuantizer.cpp:152-191]()

## Performance Considerations

### Memory and Batching
Beam search and ICM can be memory-intensive. Faiss manages this via:
-   `max_mem_distances`: Limits the temporary memory allocated for distance matrices during encoding (default 5GB). [faiss/impl/AdditiveQuantizer.h:59]()
-   **Batching**: `compute_codes` automatically splits large inputs into batches to stay within memory limits. [faiss/impl/ResidualQuantizer.cpp:407-420]()

### Codebook Tables
Before search, `compute_codebook_tables()` computes:
-   `centroid_norms`: L2 norms of all codewords. [faiss/impl/AdditiveQuantizer.cpp:167-168]()
-   `codebook_cross_products`: Dot products between codewords of different codebooks, used to accelerate L2 distance calculation via LUT. [faiss/impl/AdditiveQuantizer.cpp:178-209]()

Sources: [faiss/impl/AdditiveQuantizer.cpp:157-210](), [faiss/impl/ResidualQuantizer.cpp:141-145]()

---

# Page: Binary Indexes

# Binary Indexes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [faiss/Index2Layer.cpp](faiss/Index2Layer.cpp)
- [faiss/IndexAdditiveQuantizerFastScan.cpp](faiss/IndexAdditiveQuantizerFastScan.cpp)
- [faiss/IndexBinary.h](faiss/IndexBinary.h)
- [faiss/IndexBinaryFlat.cpp](faiss/IndexBinaryFlat.cpp)
- [faiss/IndexBinaryFromFloat.cpp](faiss/IndexBinaryFromFloat.cpp)
- [faiss/IndexBinaryHash.cpp](faiss/IndexBinaryHash.cpp)
- [faiss/IndexBinaryIVF.cpp](faiss/IndexBinaryIVF.cpp)
- [faiss/IndexIDMap.cpp](faiss/IndexIDMap.cpp)
- [faiss/IndexIDMap.h](faiss/IndexIDMap.h)
- [faiss/IndexIVFPQR.h](faiss/IndexIVFPQR.h)
- [faiss/IndexLSH.cpp](faiss/IndexLSH.cpp)
- [faiss/IndexLattice.cpp](faiss/IndexLattice.cpp)
- [faiss/utils/Heap.cpp](faiss/utils/Heap.cpp)
- [faiss/utils/Heap.h](faiss/utils/Heap.h)
- [faiss/utils/hamming-inl.h](faiss/utils/hamming-inl.h)
- [faiss/utils/hamming.cpp](faiss/utils/hamming.cpp)
- [faiss/utils/hamming.h](faiss/utils/hamming.h)
- [faiss/utils/hamming_distance/avx2-inl.h](faiss/utils/hamming_distance/avx2-inl.h)
- [faiss/utils/hamming_distance/generic-inl.h](faiss/utils/hamming_distance/generic-inl.h)
- [faiss/utils/hamming_distance/neon-inl.h](faiss/utils/hamming_distance/neon-inl.h)
- [faiss/utils/ordered_key_value.h](faiss/utils/ordered_key_value.h)
- [tests/test_approx_topk.cpp](tests/test_approx_topk.cpp)
- [tests/test_index_accuracy.py](tests/test_index_accuracy.py)
- [tests/test_index_binary.py](tests/test_index_binary.py)
- [tests/test_meta_index.py](tests/test_meta_index.py)

</details>



Binary indexes in Faiss are specialized data structures designed for efficient similarity search over binary vector representations, where each vector element is represented as a single bit. These indexes optimize for Hamming distance computation and provide memory-efficient storage and fast search capabilities for binary data.

For information about general index types and the base `Index` interface, see [3.1](). For GPU-accelerated binary indexes, see [6.2]().

## Binary Index Hierarchy

Binary indexes inherit from the `IndexBinary` base class, which provides the fundamental interface for binary vector operations. The main binary index types include inverted file structures, hash-based indexes, and graph-based approaches.

```mermaid
classDiagram
    class IndexBinary {
        +int d
        +size_t code_size
        +search(n, x, k, distances, labels)
        +add(n, x)
        +train(n, x)
    }
    
    class IndexBinaryIVF {
        +IndexBinary* quantizer
        +size_t nlist
        +InvertedLists* invlists
        +DirectMap direct_map
        +search_preassigned()
    }
    
    class IndexBinaryHash {
        +int b
        +int nflip
        +unordered_map invlists
    }
    
    class IndexBinaryFlat {
        +vector<uint8_t> xb
        +add(n, x)
        +search(n, x, k, distances, labels)
    }
    
    class IndexBinaryHNSW {
        +HNSW hnsw
        +IndexBinary* storage
    }
    
    IndexBinary <|-- IndexBinaryIVF
    IndexBinary <|-- IndexBinaryHash
    IndexBinary <|-- IndexBinaryFlat
    IndexBinary <|-- IndexBinaryHNSW
```

Sources: [faiss/IndexBinaryIVF.cpp:30-46](), [faiss/IndexBinaryHash.cpp:33-40](), [faiss/IndexBinaryFlat.cpp:21-25]()

## Binary Inverted File Indexes

The `IndexBinaryIVF` class implements inverted file structures optimized for binary vectors. It partitions the vector space using a binary quantizer and maintains inverted lists of binary codes for each partition.

### Core Architecture

```mermaid
graph TD
    subgraph "IndexBinaryIVF Structure"
        quantizer["quantizer: IndexBinary*"]
        invlists["invlists: InvertedLists*"]
        directmap["direct_map: DirectMap"]
    end
    
    subgraph "Search Pipeline"
        query["Query: uint8_t*"] --> assign["quantizer->search()"]
        assign --> search_pre["search_preassigned()"]
        search_pre --> scanner["InvertedListScanner"]
        scanner --> hamming["HammingComputer"]
    end
    
    subgraph "Search Strategies"
        heap["use_heap: heap-based"]
        count["!use_heap: count-based"]
    end
    
    quantizer --> assign
    invlists --> search_pre
    search_pre --> heap
    search_pre --> count
```

Sources: [faiss/IndexBinaryIVF.cpp:30-46](), [faiss/IndexBinaryIVF.cpp:119-167]()

### Training and Data Flow

The `IndexBinaryIVF` training involves preparing the coarse quantizer (usually an `IndexBinaryFlat`). The `add_core` function handles the distribution of vectors into inverted lists based on the quantizer's assignments.

| Function | Role | File Reference |
|----------|------|----------------|
| `add_core` | Assigns vectors to lists and stores them in `invlists` | [faiss/IndexBinaryIVF.cpp:61-105]() |
| `search` | Performs coarse quantization then calls `search_preassigned` | [faiss/IndexBinaryIVF.cpp:119-167]() |
| `make_direct_map` | Enables O(1) lookup of vectors by ID | [faiss/IndexBinaryIVF.cpp:107-113]() |

Sources: [faiss/IndexBinaryIVF.cpp:61-167]()

## Hash-Based Binary Indexes

### IndexBinaryHash

`IndexBinaryHash` uses a hash table (typically an `std::unordered_map`) to organize binary vectors. It extracts a prefix of `b` bits as a hash key. To improve recall, it can explore neighboring hash buckets by flipping up to `nflip` bits using a `FlipEnumerator`.

```mermaid
graph TD
    subgraph "IndexBinaryHash Components"
        hash_table["invlists: unordered_map<idx_t, InvertedList>"]
        flip_enum["FlipEnumerator"]
        hamming_comp["HammingComputer"]
    end
    
    subgraph "Search Process"
        query["Query Vector"] --> extract_hash["BitstringReader::read(b)"]
        extract_hash --> flip_enum
        flip_enum --> generate_neighbors["qhash ^ fe.x"]
        generate_neighbors --> lookup["invlists.find(hash)"]
        lookup --> verify["HammingComputer::hamming()"]
        verify --> results["KnnSearchResults::add()"]
    end
```

Sources: [faiss/IndexBinaryHash.cpp:51-65](), [faiss/IndexBinaryHash.cpp:136-176]()

### FlipEnumerator Logic

The `FlipEnumerator` is a utility struct that generates bit masks with a Hamming weight up to `maxflip`. This allows the index to perform "probabilistic" hashing by checking buckets that are close in Hamming space to the query hash.

Sources: [faiss/IndexBinaryHash.cpp:72-108]()

## Hamming Distance Computation

The performance of binary indexes is driven by the `HammingComputer` family. These are templated classes optimized for specific bit widths (4, 8, 16, 20, 32, 64 bytes).

### Implementation Variants

Faiss provides multiple implementations of Hamming distance based on hardware support:
1.  **Generic**: Uses `popcount64` on XORed 64-bit words. [faiss/utils/hamming_distance/generic-inl.h:22-43]()
2.  **NEON**: Optimized for ARM AArch64 using `vcntq_u8` and `vaddvq_u8`. [faiss/utils/hamming_distance/neon-inl.h:71-97]()
3.  **AVX2**: Uses SIMD instructions for batch processing.

### Distance Computer Dispatch

The `dispatch_HammingComputer` function (referenced in `IndexBinaryHash.cpp`) selects the most efficient `HammingComputer` variant at runtime based on the vector's `code_size`.

Sources: [faiss/IndexBinaryHash.cpp:195-197](), [faiss/utils/hamming_distance/generic-inl.h:82-220]()

## Implementation Details

### Memory Layout
Binary vectors are stored as packed `uint8_t` arrays. A vector of dimension `d` occupies `d/8` bytes. For example, a 256-bit vector is stored in 32 bytes. [faiss/IndexIDMap.cpp:29-32]()

### Search Performance and Stats
Binary indexes track performance via specific stat structures. `IndexBinaryIVF` uses `indexIVF_stats` to track quantization and search time, while `IndexBinaryHash` uses `indexBinaryHash_stats` to track the number of hash collisions (`n0`) and distance computations (`ndis`).

Sources: [faiss/IndexBinaryIVF.cpp:151-166](), [faiss/IndexBinaryHash.cpp:225-228]()

### Reconstruction
Most binary indexes support `reconstruct(key, recons)`, which retrieves the original binary code. In `IndexBinaryIVF`, this requires a `DirectMap` to be initialized.

Sources: [faiss/IndexBinaryIVF.cpp:169-172](), [faiss/IndexBinaryIVF.cpp:107-113]()

---

# Page: Composite and Wrapper Indexes

# Composite and Wrapper Indexes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [faiss/AutoTune.cpp](faiss/AutoTune.cpp)
- [faiss/Clustering.cpp](faiss/Clustering.cpp)
- [faiss/Clustering.h](faiss/Clustering.h)
- [faiss/IVFlib.cpp](faiss/IVFlib.cpp)
- [faiss/IVFlib.h](faiss/IVFlib.h)
- [faiss/Index2Layer.cpp](faiss/Index2Layer.cpp)
- [faiss/IndexAdditiveQuantizerFastScan.cpp](faiss/IndexAdditiveQuantizerFastScan.cpp)
- [faiss/IndexBinary.h](faiss/IndexBinary.h)
- [faiss/IndexBinaryFlat.cpp](faiss/IndexBinaryFlat.cpp)
- [faiss/IndexBinaryFromFloat.cpp](faiss/IndexBinaryFromFloat.cpp)
- [faiss/IndexBinaryHash.cpp](faiss/IndexBinaryHash.cpp)
- [faiss/IndexBinaryIVF.cpp](faiss/IndexBinaryIVF.cpp)
- [faiss/IndexIDMap.cpp](faiss/IndexIDMap.cpp)
- [faiss/IndexIDMap.h](faiss/IndexIDMap.h)
- [faiss/IndexLSH.cpp](faiss/IndexLSH.cpp)
- [faiss/IndexLattice.cpp](faiss/IndexLattice.cpp)
- [faiss/IndexNeuralNetCodec.cpp](faiss/IndexNeuralNetCodec.cpp)
- [faiss/IndexPQFastScan.cpp](faiss/IndexPQFastScan.cpp)
- [faiss/IndexPreTransform.cpp](faiss/IndexPreTransform.cpp)
- [faiss/IndexPreTransform.h](faiss/IndexPreTransform.h)
- [faiss/IndexRefine.cpp](faiss/IndexRefine.cpp)
- [faiss/IndexRefine.h](faiss/IndexRefine.h)
- [faiss/IndexReplicas.cpp](faiss/IndexReplicas.cpp)
- [faiss/IndexRowwiseMinMax.cpp](faiss/IndexRowwiseMinMax.cpp)
- [faiss/IndexShards.cpp](faiss/IndexShards.cpp)
- [faiss/IndexShardsIVF.cpp](faiss/IndexShardsIVF.cpp)
- [faiss/MetaIndexes.cpp](faiss/MetaIndexes.cpp)
- [faiss/MetaIndexes.h](faiss/MetaIndexes.h)
- [faiss/VectorTransform.cpp](faiss/VectorTransform.cpp)
- [faiss/VectorTransform.h](faiss/VectorTransform.h)
- [faiss/clone_index.cpp](faiss/clone_index.cpp)
- [faiss/utils/random.h](faiss/utils/random.h)
- [tests/test_ivflib.py](tests/test_ivflib.py)
- [tests/test_refine.py](tests/test_refine.py)

</details>



## Purpose and Scope

This page documents Faiss's composite and wrapper index types, which add functionality by wrapping or combining other indexes using the decorator pattern. These include ID translation (`IndexIDMap`, `IndexIDMap2`), transformation chains (`IndexPreTransform`), horizontal partitioning (`IndexShards`), and refinement (`IndexRefine`). These wrappers allow extending index behavior (e.g., adding external IDs or preprocessing) without modifying the core search algorithms of the underlying storage.

## Overview of Composite Index Architecture

Composite indexes wrap an underlying index (the "sub-index" or "storage") and intercept operations to add functionality. The wrapper pattern allows combining any index type with features like custom ID management or data transformations.

### Natural Language to Code Entity Mapping: Wrapper Pattern
The following diagram maps high-level wrapper concepts to their specific C++ class implementations in Faiss.

```mermaid
graph TD
    subgraph "Faiss Wrapper Ecosystem"
        USER["User Query"]
        
        subgraph "ID Management Wrappers"
            IDM["IndexIDMap / IndexIDMap2"]
        end
        
        subgraph "Transformation Wrappers"
            PT["IndexPreTransform"]
        end
        
        subgraph "Parallel/Distributed Wrappers"
            SH["IndexShards / IndexShardsIVF"]
            REP["IndexReplicas"]
        end
        
        subgraph "Accuracy/Precision Wrappers"
            REF["IndexRefine / IndexRefineFlat"]
            RMM["IndexRowwiseMinMax"]
        end

        USER --> IDM
        USER --> PT
        USER --> SH
        USER --> REF
        
        IDM --> SUB1["Sub-Index (Index*)"]
        PT --> SUB2["Sub-Index (Index*)"]
        SH --> SUB3["vector&lt;Index*&gt;"]
        REF --> SUB4["base_index & refine_index"]
    end
```
**Sources:** [faiss/MetaIndexes.h:12-100](), [faiss/IndexIDMap.h:19-124](), [faiss/IndexRefine.h:24-78]()

## IndexIDMap: External ID Management

`IndexIDMap` allows users to assign arbitrary `int64_t` IDs to vectors instead of using sequential internal IDs (0, 1, 2, ...). This is essential when integrating Faiss with external databases that use non-sequential identifiers.

### Data Flow: ID Translation
The diagram below illustrates how `IndexIDMapTemplate` (the base for `IndexIDMap` and `IndexBinaryIDMap`) intercepts the `search_ex` call to translate internal labels to user-provided IDs.

```mermaid
sequenceDiagram
    participant U as User Code
    participant IDM as IndexIDMapTemplate::search_ex
    participant SUB as Sub-Index::search_ex
    participant MAP as id_map (std::vector<idx_t>)

    U->>IDM: search(x, k)
    IDM->>SUB: search_ex(x, k)
    SUB-->>IDM: returns labels (internal IDs)
    Note over IDM: OpenMP parallel loop for translation
    loop for each label
        IDM->>MAP: lookup user_id = id_map[internal_id]
        MAP-->>IDM: user_id
    end
    IDM-->>U: returns user_ids
```
**Sources:** [faiss/IndexIDMap.cpp:170-203](), [faiss/IndexIDMap.h:130-148]()

### Key Implementations

| Class | Purpose | Key Data Structures |
| :--- | :--- | :--- |
| `IndexIDMap` | Basic translation | `std::vector<idx_t> id_map` [faiss/IndexIDMap.h:28]() |
| `IndexIDMap2` | Bidirectional mapping | `std::unordered_map<idx_t, idx_t> rev_map` [faiss/IndexIDMap.h:96]() |
| `IndexBinaryIDMap` | Binary vector IDs | `IndexIDMapTemplate<IndexBinary>` [faiss/IndexIDMap.h:88]() |

`IndexIDMap2` adds a `rev_map` to enable efficient `reconstruct` operations. Instead of a linear scan of `id_map`, it uses the hash map to find the internal index for a given user ID in $O(1)$ average time [faiss/IndexIDMap.cpp:338-344]().

**Sources:** [faiss/IndexIDMap.h:19-124](), [faiss/IndexIDMap.cpp:338-344]()

## IndexPreTransform: The Transformation Pipeline

`IndexPreTransform` applies a chain of `VectorTransform` objects (e.g., PCA, OPQ, Normalization) before passing vectors to a sub-index.

### Implementation Details
- **Chain Management**: It maintains a `std::vector<VectorTransform*> chain` [faiss/IndexPreTransform.h:26]().
- **Training**: It trains each transform in the chain sequentially, applying previous transforms to the data before training the next one [faiss/IndexPreTransform.cpp:115-144]().
- **Search/Add**: It applies the `apply_chain` function to input vectors before calling the sub-index [faiss/IndexPreTransform.cpp:159-165]().

**Sources:** [faiss/IndexPreTransform.h:20-50](), [faiss/IndexPreTransform.cpp:115-165]()

## IndexShards and IndexReplicas: Parallelism

These indexes manage multiple sub-indexes (shards or replicas) to improve throughput or handle large datasets.

### IndexShards
`IndexShards` partitions the dataset across $N$ sub-indexes.
- **Add**: Vectors are distributed across shards (typically round-robin or based on provided IDs) [faiss/IndexShards.cpp:131-194]().
- **Search**: Queries are run on all shards (often using `WorkerThread` for C++ parallelism), and results are merged using `merge_knn_results` [faiss/IndexShards.cpp:197-257]().
- **Successive IDs**: If `successive_ids` is true, it offsets IDs from each shard to ensure global uniqueness [faiss/IndexShards.cpp:214-220]().

### IndexReplicas
`IndexReplicas` maintains identical copies of the index. It is primarily used to parallelize search queries across multiple CPU cores or GPUs by dispatching queries to available replicas [faiss/IndexReplicas.cpp:1-50]().

**Sources:** [faiss/IndexShards.cpp:131-257](), [faiss/IndexShards.h:1-50](), [faiss/IndexReplicas.cpp:1-50]()

## IndexRefine: Two-Stage Search

`IndexRefine` improves search quality by first performing a search on a "coarse" (fast) `base_index` and then re-ranking the top $K \times \text{k\_factor}$ candidates using a "fine" (precise) `refine_index`.

### Data Flow: Refinement Pipeline
This diagram shows the code path for re-ranking candidates.

```mermaid
graph TD
    subgraph "IndexRefine::search"
        START["search(nq, x, k)"]
        BASE["base_index->search(nq, x, k * k_factor)"]
        CAND["Candidate Labels & Distances"]
        
        subgraph "Refinement Loop (OpenMP)"
            DC["DistanceComputer* dc = refine_index->get_distance_computer()"]
            CALC["dist = (*dc)(internal_id)"]
        end
        
        SORT["reorder_2_heaps (Sort by new distances)"]
        END["Final k results"]
        
        START --> BASE
        BASE --> CAND
        CAND --> DC
        DC --> CALC
        CALC --> SORT
        SORT --> END
    end
```
**Sources:** [faiss/IndexRefine.cpp:61-139](), [faiss/IndexRefine.h:24-78]()

### Key Functions
- **`search`**: Calls `base_index->search` to get $K_{base}$ candidates, then uses `refine_index->get_distance_computer()` to recompute exact distances for those candidates [faiss/IndexRefine.cpp:61-139]().
- **`sa_encode` / `sa_decode`**: Interleaves codes from the base index and refinement index for standalone storage [faiss/IndexRefine.cpp:188-210]().

**Sources:** [faiss/IndexRefine.cpp:61-210]()

## Specialized Wrappers

### IndexRowwiseMinMax
This wrapper stores the minimum and maximum values of each vector row (dimension-wise) to enable faster distance computations or quantization in specific hardware backends [faiss/IndexRowwiseMinMax.cpp:1-100]().

### Index2Layer
A composite index that uses two levels of quantization: a level-1 quantizer (`q1`) to find a coarse centroid and a level-2 product quantizer (`pq`) to encode the residual [faiss/Index2Layer.cpp:36-54](). It can be transferred to an `IndexIVFPQ` layout [faiss/Index2Layer.cpp:117-133]().

**Sources:** [faiss/IndexRowwiseMinMax.cpp:1-100](), [faiss/Index2Layer.cpp:36-133]()

## Cloning and Factory Integration

Faiss provides utilities to handle these composite structures during serialization and deep-copying.

- **`clone_index`**: The `Cloner` class in `clone_index.cpp` uses `dynamic_cast` to identify wrapper types and recursively clone their sub-indexes [faiss/clone_index.cpp:60-133]().
- **`IVFlib`**: Provides helper functions like `try_extract_index_ivf` to "unwrap" composite indexes (like `IndexPreTransform` or `IndexIDMap`) and reach the underlying IVF implementation [faiss/IVFlib.cpp:64-102]().

**Sources:** [faiss/clone_index.cpp:60-133](), [faiss/IVFlib.cpp:64-102]()

---

# Page: Specialized Indexes

# Specialized Indexes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchs/bench_rabitq_simd.cpp](benchs/bench_rabitq_simd.cpp)
- [faiss/IndexIVFRaBitQ.cpp](faiss/IndexIVFRaBitQ.cpp)
- [faiss/IndexIVFRaBitQ.h](faiss/IndexIVFRaBitQ.h)
- [faiss/IndexRaBitQ.cpp](faiss/IndexRaBitQ.cpp)
- [faiss/IndexRaBitQ.h](faiss/IndexRaBitQ.h)
- [faiss/impl/Panorama.cpp](faiss/impl/Panorama.cpp)
- [faiss/impl/Panorama.h](faiss/impl/Panorama.h)
- [faiss/impl/RaBitQUtils.cpp](faiss/impl/RaBitQUtils.cpp)
- [faiss/impl/RaBitQUtils.h](faiss/impl/RaBitQUtils.h)
- [faiss/impl/RaBitQuantizer.cpp](faiss/impl/RaBitQuantizer.cpp)
- [faiss/impl/RaBitQuantizer.h](faiss/impl/RaBitQuantizer.h)
- [faiss/impl/RaBitQuantizerMultiBit.cpp](faiss/impl/RaBitQuantizerMultiBit.cpp)
- [faiss/impl/RaBitQuantizerMultiBit.h](faiss/impl/RaBitQuantizerMultiBit.h)
- [faiss/svs/IndexSVSFaissUtils.h](faiss/svs/IndexSVSFaissUtils.h)
- [faiss/svs/IndexSVSFlat.h](faiss/svs/IndexSVSFlat.h)
- [faiss/svs/IndexSVSVamana.h](faiss/svs/IndexSVSVamana.h)
- [faiss/svs/IndexSVSVamanaLeanVec.cpp](faiss/svs/IndexSVSVamanaLeanVec.cpp)
- [faiss/svs/IndexSVSVamanaLeanVec.h](faiss/svs/IndexSVSVamanaLeanVec.h)
- [faiss/utils/rabitq_simd.h](faiss/utils/rabitq_simd.h)
- [faiss/utils/simd_impl/rabitq_avx2.cpp](faiss/utils/simd_impl/rabitq_avx2.cpp)
- [faiss/utils/simd_impl/rabitq_avx512.cpp](faiss/utils/simd_impl/rabitq_avx512.cpp)
- [faiss/utils/simd_impl/rabitq_neon.cpp](faiss/utils/simd_impl/rabitq_neon.cpp)
- [tests/test_flat_panorama.py](tests/test_flat_panorama.py)
- [tests/test_ivf_flat_panorama.py](tests/test_ivf_flat_panorama.py)
- [tests/test_rabitq.py](tests/test_rabitq.py)
- [tests/test_refine_panorama.py](tests/test_refine_panorama.py)
- [tests/test_svs_py.py](tests/test_svs_py.py)

</details>



This document covers Faiss index implementations designed for specific use cases or experimental optimizations. These indexes implement unique storage layouts, search algorithms, or serve specialized purposes like testing and hardware-specific acceleration.

---

## Panorama Indexes

The Panorama family implements a specialized storage layout and progressive filtering algorithm designed to reduce distance computations during search. Based on the paper "Panorama: A Multilevel Graph Framework for Cross-Domain Combinatorial Optimization", these indexes reorganize vectors into a level-oriented layout and compute partial distance bounds to prune candidates early.

### Core Concept

Panorama indexes work best when combined with orthogonal transforms (like PCA) that concentrate vector energy in early dimensions.

1.  **Energy Concentration**: Apply upstream transforms (PCA, Cayley) to concentrate signal in early dimensions.
2.  **Level-Oriented Storage**: Split each $d$-dimensional vector into `n_levels` segments and store them separately.
3.  **Cumulative Bounds**: Precompute cumulative sums of squared norms for each level.
4.  **Progressive Filtering**: During search, compute distances level-by-level and prune vectors that cannot be in the top-k using Cauchy-Schwarz bounds.

Sources: `[faiss/impl/Panorama.h:1-60]()`, `[tests/test_ivf_flat_panorama.py:9-15]()`

### Index Implementations

#### IndexFlatL2Panorama
A flat exact search index using level-oriented storage. It reorganizes vectors for progressive filtering but conceptually performs a full search.

**Key characteristics:**
*   **Metric**: Only supports L2 distance (`METRIC_L2`).
*   **Batch Size**: Fixed at 128 vectors per batch for SIMD efficiency `[faiss/impl/Panorama.h:63]()`.
*   **Overhead**: `(n_levels + 1)` floats per vector for cumulative sums `[faiss/impl/Panorama.cpp:110-135]()`.

#### IndexIVFFlatPanorama
Combines IVF partitioning with Panorama's progressive filtering within each cluster. It inherits from `IndexIVFFlat` but replaces standard storage with `ArrayInvertedListsPanorama`.

```mermaid
graph TB
    subgraph "IndexIVFFlatPanorama Code Entities"
        IVF_PANO["IndexIVFFlatPanorama"]
        IVF_FLAT["IndexIVFFlat"]
        PANO_ENG["Panorama Engine<br/>(faiss/impl/Panorama.h)"]
        STORAGE["ArrayInvertedListsPanorama"]
        SCANNER["IVFFlatScannerPanorama"]
    end
    
    IVF_PANO -- "inherits from" --> IVF_FLAT
    IVF_PANO -- "contains" --> PANO_ENG
    IVF_PANO -- "uses" --> STORAGE
    STORAGE -- "uses" --> PANO_ENG
    SCANNER -- "executes" --> PANO_ENG
    
    subgraph "Logic Flow"
        ADD["add_core()"]
        SEARCH["scan_codes()"]
        FILTER["progressive_filter_batch()"]
    end
    
    ADD -- "calls" --> STORAGE
    SEARCH -- "calls" --> FILTER
```
Sources: `[faiss/impl/Panorama.cpp:57-108]()`, `[faiss/impl/Panorama.h:1-80]()`

---

## RaBitQ Indexes

RaBitQ (Randomized Bit Quantization) is a quantization technique that uses 1-bit or multi-bit representations of vectors combined with an error-correcting distance estimation. It is particularly effective for high-dimensional vectors.

### RaBitQuantizer
The core engine for RaBitQ encoding and decoding. It supports 1 to 9 bits per dimension `[faiss/impl/RaBitQuantizer.cpp:31-43]()`.

**Data Layout:**
*   **1-bit**: `[binary_code: (d+7)/8 bytes][SignBitFactors: 8 bytes]` `[faiss/impl/RaBitQuantizer.cpp:52-53]()`.
*   **Multi-bit**: `[binary_code][SignBitFactorsWithError: 12 bytes][ex_code][ex_factors: 8 bytes]` `[faiss/impl/RaBitQuantizer.cpp:54-68]()`.

### Search Mechanism
RaBitQ uses a two-stage search with adaptive filtering for multi-bit codes.

1.  **Stage 1 (Coarse)**: Uses the sign bits and error bounds (`f_error * g_error`) to compute a lower bound distance `[faiss/IndexIVFRaBitQ.cpp:224-245]()`.
2.  **Stage 2 (Refinement)**: If the lower bound is below the current heap threshold, the full multi-bit code is used to refine the distance `[faiss/IndexIVFRaBitQ.cpp:247-259]()`.

```mermaid
graph TD
    subgraph "RaBitQ Distance Computation"
        QF["QueryFactorsData<br/>(faiss/impl/RaBitQUtils.h)"]
        VF["SignBitFactorsWithError<br/>(faiss/impl/RaBitQUtils.h)"]
        SIMD["bitwise_and_dot_product<br/>(faiss/utils/rabitq_simd.h)"]
        IP["compute_inner_product<br/>(faiss/impl/RaBitQuantizerMultiBit.h)"]
    end

    QF -- "Precomputed per query" --> SIMD
    VF -- "Stored per vector" --> SIMD
    SIMD -- "Stage 1: Sign bits" --> LB["Lower Bound Check"]
    LB -- "Pass" --> IP
    IP -- "Stage 2: Multi-bit Refinement" --> DIST["Final Distance"]
```
Sources: `[faiss/impl/RaBitQuantizer.cpp:113-174]()`, `[faiss/impl/RaBitQUtils.h:24-82]()`, `[faiss/utils/rabitq_simd.h:143-191]()`

### Index Implementations
*   **IndexRaBitQ**: A flat index using RaBitQ quantization `[faiss/IndexRaBitQ.h:21-35]()`.
*   **IndexIVFRaBitQ**: An IVF index where residuals are quantized using RaBitQ `[faiss/IndexIVFRaBitQ.h:27-42]()`.

---

## SVS Vamana Indexes

SVS (Scalable Vector Search) integration provides access to the Vamana graph-based indexing algorithm, which is the core of the DiskANN system.

### IndexSVSVamana
This index wraps the Vamana implementation. It is designed for high-performance graph search and supports advanced features like LeanVec (LVQ) for memory compression.

**Key Features:**
*   **Graph Construction**: Uses the Vamana algorithm for building highly navigable small-world graphs.
*   **LeanVec (LVQ)**: Optional low-bit quantization for vector storage to reduce memory footprint `[faiss/svs/IndexSVSVamanaLeanVec.h:1-30]()`.
*   **Interface**: Implements the standard Faiss `Index` interface, including `add`, `search`, and `remove_ids` `[tests/test_svs_py.py:76-109]()`.

**Constraints:**
*   Requires SVS to be enabled at compile time `[tests/test_svs_py.py:25-26]()`.
*   `is_lvq_leanvec_enabled()` checks for hardware/platform support for optimized quantization `[tests/test_svs_py.py:28-32]()`.

### IndexSVSFlat
A flat index implementation using the SVS backend, primarily used for benchmarking or as a component in more complex SVS-based structures.

Sources: `[faiss/svs/IndexSVSVamana.h:1-40]()`, `[faiss/svs/IndexSVSFlat.h:1-30]()`, `[tests/test_svs_py.py:41-75]()`

---

## Summary of Specialized Indexes

| Index Class | Algorithm | Primary Use Case | Key Files |
| :--- | :--- | :--- | :--- |
| `IndexIVFFlatPanorama` | Progressive Pruning | High-dim vectors with energy concentration (PCA) | `faiss/impl/Panorama.cpp`, `faiss/IndexIVFFlatPanorama.cpp` |
| `IndexRaBitQ` | Randomized Bit Quantization | Efficient 1-bit to 4-bit quantization with error bounds | `faiss/impl/RaBitQuantizer.cpp`, `faiss/IndexRaBitQ.cpp` |
| `IndexSVSVamana` | Vamana (Graph) | High-performance graph-based search (DiskANN style) | `faiss/svs/IndexSVSVamana.h` |
| `IndexSVSVamanaLeanVec` | Vamana + LVQ | Graph search with extreme memory compression | `faiss/svs/IndexSVSVamanaLeanVec.cpp` |

Sources: `[faiss/IndexIVFRaBitQ.h:27-35]()`, `[faiss/impl/RaBitQuantizer.h:31-43]()`, `[faiss/impl/Panorama.h:57-65]()`, `[faiss/svs/IndexSVSVamana.h:1-20]()`

---

# Page: GPU Acceleration

# GPU Acceleration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/thirdparty/fetch_rapids.cmake](cmake/thirdparty/fetch_rapids.cmake)
- [faiss/gpu/GpuCloner.cpp](faiss/gpu/GpuCloner.cpp)
- [faiss/gpu/GpuDistance.cu](faiss/gpu/GpuDistance.cu)
- [faiss/gpu/GpuIndex.cu](faiss/gpu/GpuIndex.cu)
- [faiss/gpu/GpuIndex.h](faiss/gpu/GpuIndex.h)
- [faiss/gpu/GpuIndexCagra.cu](faiss/gpu/GpuIndexCagra.cu)
- [faiss/gpu/GpuIndexCagra.h](faiss/gpu/GpuIndexCagra.h)
- [faiss/gpu/GpuResources.h](faiss/gpu/GpuResources.h)
- [faiss/gpu/StandardGpuResources.cpp](faiss/gpu/StandardGpuResources.cpp)
- [faiss/gpu/StandardGpuResources.h](faiss/gpu/StandardGpuResources.h)
- [faiss/gpu/impl/BinaryCuvsCagra.cu](faiss/gpu/impl/BinaryCuvsCagra.cu)
- [faiss/gpu/impl/CuvsCagra.cu](faiss/gpu/impl/CuvsCagra.cu)
- [faiss/gpu/impl/CuvsCagra.cuh](faiss/gpu/impl/CuvsCagra.cuh)
- [faiss/gpu/impl/CuvsFlatIndex.cu](faiss/gpu/impl/CuvsFlatIndex.cu)
- [faiss/gpu/test/TestGpuIndexCagra.cu](faiss/gpu/test/TestGpuIndexCagra.cu)
- [faiss/gpu/test/test_cagra.py](faiss/gpu/test/test_cagra.py)

</details>



Faiss provides GPU acceleration for similarity search operations through a comprehensive system that spans resource management, memory allocation, stream synchronization, and integration with CUDA and ROCm backends. GPU support enables significant performance improvements by leveraging parallel processing capabilities while maintaining compatibility with CPU index implementations.

This page provides an overview of GPU acceleration architecture in Faiss. For detailed information about specific topics, see:
- [GPU Architecture and Memory Management](#6.1) — `GpuResources`, `StandardGpuResources`, memory paging, temporary memory allocation, and CPU-GPU data transfer patterns.
- [GPU Index Types](#6.2) — `GpuIndexFlat`, `GpuIndexIVFFlat`, `GpuIndexIVFPQ`, `GpuIndexIVFScalarQuantizer`, `GpuIndexBinaryFlat` — GPU implementations and their CPU-GPU cloning interface.
- [cuVS Backend Integration](#6.3) — Using NVIDIA cuVS for GPU-accelerated IVF and CAGRA operations, including `CuvsIVFPQ`, `CuvsIVFFlat`, `CuvsCagra`, and the RAPIDS RAFT dependency.
- [ROCm Support](#6.4) — Building and using Faiss on AMD GPUs with ROCm, including the `hipify.sh` script for CUDA-to-HIP translation and ROCm-specific build configuration.

## Overview

Faiss GPU acceleration is built on a layered architecture that provides automatic memory management, multi-device support, and transparent data transfer between CPU and GPU. The system supports both NVIDIA GPUs (via CUDA) and AMD GPUs (via ROCm), with optional integration with NVIDIA's cuVS library for enhanced performance on supported indexes.

**GPU Acceleration Architecture**

```mermaid
graph TB
    subgraph "Python/C++ Interface"
        PY_USER["Python User Code"]
        CPP_USER["C++ User Code"]
        TORCH["PyTorch Tensors"]
    end
    
    subgraph "Index Layer"
        GPU_IDX["GpuIndex Base"]
        GPU_FLAT["GpuIndexFlat"]
        GPU_IVF["GpuIndexIVF*"]
        GPU_CAGRA["GpuIndexCagra"]
    end
    
    subgraph "Resource Management"
        GPU_RES["GpuResources"]
        STD_RES["StandardGpuResources"]
        MEM_ALLOC["Memory Allocation"]
        STREAM_MGR["Stream Management"]
    end
    
    subgraph "Backend Options"
        NATIVE["Native CUDA/ROCm"]
        CUVS["cuVS Backend"]
        SHOULD_USE["should_use_cuvs()"]
    end
    
    subgraph "GPU Platforms"
        CUDA["CUDA (NVIDIA)"]
        ROCM["ROCm/HIP (AMD)"]
    end
    
    PY_USER --> GPU_IDX
    CPP_USER --> GPU_IDX
    TORCH --> GPU_IDX
    
    GPU_IDX --> GPU_FLAT
    GPU_IDX --> GPU_IVF
    GPU_IDX --> GPU_CAGRA
    
    GPU_FLAT --> GPU_RES
    GPU_IVF --> GPU_RES
    GPU_CAGRA --> GPU_RES
    
    GPU_RES --> STD_RES
    STD_RES --> MEM_ALLOC
    STD_RES --> STREAM_MGR
    
    GPU_IVF --> SHOULD_USE
    SHOULD_USE -->|"use_cuvs=true"| CUVS
    SHOULD_USE -->|"use_cuvs=false"| NATIVE
    
    NATIVE --> CUDA
    NATIVE --> ROCM
    CUVS --> CUDA
```
Sources: [faiss/gpu/GpuIndex.h:55-83](), [faiss/gpu/GpuIndex.cu:46-53]()

## GpuIndex Base Architecture

The `GpuIndex` class serves as the abstract base for all GPU-accelerated index implementations. It inherits from the CPU `Index` class and adds GPU-specific functionality including device management, automatic data paging, and stream synchronization.

**GpuIndex Class Hierarchy**

```mermaid
graph TB
    INDEX["faiss::Index<br/>(CPU Base)"]
    
    GPU_IDX["faiss::gpu::GpuIndex<br/>Abstract GPU Base"]
    CONFIG["GpuIndexConfig<br/>device, memorySpace, use_cuvs"]
    
    GPU_FLAT["GpuIndexFlat"]
    GPU_IVF_FLAT["GpuIndexIVFFlat"]
    GPU_IVF_PQ["GpuIndexIVFPQ"]
    GPU_IVF_SQ["GpuIndexIVFScalarQuantizer"]
    GPU_CAGRA["GpuIndexCagra"]
    
    CUVS_FLAT["CuvsIVFFlat<br/>(Backend)"]
    CUVS_PQ["CuvsIVFPQ<br/>(Backend)"]
    
    INDEX --> GPU_IDX
    CONFIG --> GPU_IDX
    
    GPU_IDX --> GPU_FLAT
    GPU_IDX --> GPU_IVF_FLAT
    GPU_IDX --> GPU_IVF_PQ
    GPU_IDX --> GPU_IVF_SQ
    GPU_IDX --> GPU_CAGRA
    
    GPU_IVF_FLAT -.uses.-> CUVS_FLAT
    GPU_IVF_PQ -.uses.-> CUVS_PQ
```
Sources: [faiss/gpu/GpuIndex.h:55-138]()

Key methods in `GpuIndex`:
- `add()`, `add_ex()`: Add vectors with automatic paging for large datasets [faiss/gpu/GpuIndex.cu:117-120]().
- `add_with_ids()`, `add_with_ids_ex()`: Add vectors with explicit IDs [faiss/gpu/GpuIndex.cu:122-151]().
- `copyFrom()`, `copyTo()`: Transfer index data between CPU and GPU [faiss/gpu/GpuIndex.cu:89-103]().
- `setMinPagingSize()`: Configure paging threshold (default: 256MB) [faiss/gpu/GpuIndex.cu:105-107]().

The `_ex()` method variants support multiple numeric types (`NumericType::Float32`, `Float16`, `Int8`) for reduced memory usage and faster processing on supported hardware [faiss/gpu/GpuIndex.cu:194-202]().

## Automatic Data Paging

Faiss GPU indexes implement automatic paging to handle datasets that exceed GPU memory capacity. The system uses configurable page sizes and automatically chunks operations for both add and search operations.

**Data Paging Architecture**

```mermaid
flowchart TB
    ADD["add_ex(n, x, type, ids)"]
    SIZE_CHECK{"Total size > kAddPageSize<br/>OR n > kAddVecSize?"}
    
    subgraph "Non-Paged Path"
        DIRECT["addPage_ex_()"]
        TO_GPU["toDeviceTemporary()"]
        ADD_IMPL["addImpl_ex_()"]
    end
    
    subgraph "Paged Path"
        CALC_TILE["Calculate tile size:<br/>min(kAddPageSize/dims, kAddVecSize)"]
        LOOP["For each tile"]
        ADD_PAGE["addPage_ex_(tile)"]
    end
    
    ADD --> SIZE_CHECK
    SIZE_CHECK -->|No| DIRECT
    SIZE_CHECK -->|Yes| CALC_TILE
    
    DIRECT --> TO_GPU
    TO_GPU --> ADD_IMPL
    
    CALC_TILE --> LOOP
    LOOP --> ADD_PAGE
    ADD_PAGE --> TO_GPU
```
Sources: [faiss/gpu/GpuIndex.cu:29-44](), [faiss/gpu/GpuIndex.cu:168-191]()

Paging constants defined in `GpuIndex.cu`:
- `kMinPageSize` = 256MB: Default CPU search size for which paged copies are used [faiss/gpu/GpuIndex.cu:29]().
- `kAddPageSize` = 256MB: Default size for which we page add or search [faiss/gpu/GpuIndex.cu:36]().
- `kAddVecSize` = 512K vectors: Maximum number of vectors to consider per page [faiss/gpu/GpuIndex.cu:39]().
- `kSearchVecSize` = 32K vectors: Smaller search size for algorithms like IVFPQ [faiss/gpu/GpuIndex.cu:44]().

## GPU Resource Management

The `StandardGpuResources` class provides the primary interface for GPU resource management. It handles memory allocation, CUDA stream management, and integration with external libraries like `cuVS` and `RAFT`.

**StandardGpuResources Architecture**

```mermaid
graph TB
    subgraph "Public API"
        STD_GPU["StandardGpuResources"]
        NO_TEMP["noTempMemory()"]
        SET_TEMP["setTempMemory()"]
        SET_PINNED["setPinnedMemory()"]
    end
    
    subgraph "Per-Device Resources"
        DEVICE_0["Device 0"]
        DEVICE_N["Device N"]
        
        STREAMS_0["3 CUDA Streams<br/>default, alternate, async"]
        CUBLAS_0["cuBLAS Handle"]
        RAFT_0["RAFT Handle"]
        TEMP_0["StackDeviceMemory"]
        
        STREAMS_N["CUDA Streams"]
        CUBLAS_N["cuBLAS Handle"]
        RAFT_N["RAFT Handle"]
        TEMP_N["StackDeviceMemory"]
    end
    
    subgraph "Allocation Strategy"
        CHECK_SIZE{"AllocRequest size"}
        TEMP_POOL["Temporary Pool"]
        DEVICE_MEM["Device Memory"]
        UNIFIED_MEM["Unified Memory"]
    end
    
    STD_GPU --> NO_TEMP
    STD_GPU --> SET_TEMP
    STD_GPU --> SET_PINNED
    
    STD_GPU --> DEVICE_0
    STD_GPU --> DEVICE_N
    
    DEVICE_0 --> STREAMS_0
    DEVICE_0 --> CUBLAS_0
    DEVICE_0 --> RAFT_0
    DEVICE_0 --> TEMP_0
    
    DEVICE_N --> STREAMS_N
    DEVICE_N --> CUBLAS_N
    DEVICE_N --> RAFT_N
    DEVICE_N --> TEMP_N
    
    STD_GPU --> CHECK_SIZE
    CHECK_SIZE -->|"< temp size"| TEMP_POOL
    CHECK_SIZE -->|">= temp size"| DEVICE_MEM
    CHECK_SIZE -->|"Unified config"| UNIFIED_MEM
```
Sources: [faiss/gpu/StandardGpuResources.cpp:92-107](), [faiss/gpu/GpuResources.h:199-220]()

The resource system initializes per-device resources lazily via `initializeForDevice()`. Each device gets multiple CUDA streams for operation overlap, including `kNumStreams` (default 2) alternate streams [faiss/gpu/StandardGpuResources.cpp:46](). Temporary memory pools are sized based on GPU capacity: 512MB for ≤4GB GPUs, 1GB for ≤8GB GPUs, and a maximum of 1.5GB for larger GPUs [faiss/gpu/StandardGpuResources.cpp:52-58]().

## Memory Spaces and Allocation

Faiss GPU indexes support three memory spaces, each optimized for different use cases and GPU capabilities:

| Memory Space | Purpose | Allocation Method | Use Case |
|--------------|---------|------------------|----------|
| `MemorySpace::Device` | Standard GPU VRAM | `cudaMalloc()` or RMM | Default for all GPUs [faiss/gpu/GpuResources.h:95]() |
| `MemorySpace::Unified` | CPU-GPU shared memory | `cudaMallocManaged()` or RMM | Pascal+ GPUs (CC 6.0+) for datasets > GPU memory [faiss/gpu/GpuResources.h:98]() |
| `MemorySpace::Temporary` | Short-lived scratch space | `StackDeviceMemory` pool | Intermediate computations [faiss/gpu/GpuResources.h:92]() |

Memory space is configured via `GpuIndexConfig.memorySpace` when constructing GPU indexes. Unified memory requires Pascal or newer GPUs with compute capability ≥6.0 [faiss/gpu/GpuIndex.cu:72-77]().

## cuVS Backend Integration

When built with cuVS support (`USE_NVIDIA_CUVS`), GPU indexes can dispatch to NVIDIA's cuVS library for enhanced performance, particularly for graph-based search like `CAGRA`.

**cuVS Dispatch Logic**

```mermaid
flowchart TD
    CREATE["Create GpuIndex*"]
    CONFIG["GpuIndexConfig"]
    CHECK_CUVS{"use_cuvs flag?"}
    CHECK_CC{"Compute<br/>Capability >= 7.0?"}
    
    USE_NATIVE["Use native FAISS<br/>CUDA kernels"]
    USE_CUVS["Use cuVS backend<br/>e.g., GpuIndexCagra"]
    
    CREATE --> CONFIG
    CONFIG --> CHECK_CUVS
    CHECK_CUVS -->|No| USE_NATIVE
    CHECK_CUVS -->|Yes| CHECK_CC
    CHECK_CC -->|No| USE_NATIVE
    CHECK_CC -->|Yes| USE_CUVS
```
Sources: [faiss/gpu/GpuIndex.cu:46-53](), [faiss/gpu/GpuDistance.cu:51-59]()

cuVS integration provides:
- **CAGRA Support**: High-performance graph-based ANN search via `GpuIndexCagra` [faiss/gpu/GpuIndexCagra.h:175-200]().
- **RAFT Handles**: Integration with the RAPIDS RAFT library for resource management [faiss/gpu/GpuResources.h:35]().
- **Memory Management**: Integration with `RMM` (RAPIDS Memory Manager) for pooled allocations [faiss/gpu/StandardGpuResources.cpp:95-96]().

Example backend selection for CAGRA:
`GpuIndexCagra` supports multiple build algorithms including `IVF_PQ` and `NN_DESCENT` [faiss/gpu/GpuIndexCagra.h:43-50](). For binary vectors, it defaults to `NN_DESCENT` [faiss/gpu/impl/BinaryCuvsCagra.cu:66-70]().

Sources: [faiss/gpu/GpuIndexCagra.cu:93-149](), [faiss/gpu/impl/CuvsCagra.cu:175-189]()

---

# Page: GPU Architecture and Memory Management

# GPU Architecture and Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/thirdparty/fetch_rapids.cmake](cmake/thirdparty/fetch_rapids.cmake)
- [faiss/gpu/GpuCloner.cpp](faiss/gpu/GpuCloner.cpp)
- [faiss/gpu/GpuDistance.cu](faiss/gpu/GpuDistance.cu)
- [faiss/gpu/GpuIndex.cu](faiss/gpu/GpuIndex.cu)
- [faiss/gpu/GpuIndex.h](faiss/gpu/GpuIndex.h)
- [faiss/gpu/GpuIndexCagra.cu](faiss/gpu/GpuIndexCagra.cu)
- [faiss/gpu/GpuIndexCagra.h](faiss/gpu/GpuIndexCagra.h)
- [faiss/gpu/GpuResources.h](faiss/gpu/GpuResources.h)
- [faiss/gpu/StandardGpuResources.cpp](faiss/gpu/StandardGpuResources.cpp)
- [faiss/gpu/StandardGpuResources.h](faiss/gpu/StandardGpuResources.h)
- [faiss/gpu/impl/BinaryCuvsCagra.cu](faiss/gpu/impl/BinaryCuvsCagra.cu)
- [faiss/gpu/impl/BroadcastSum.cu](faiss/gpu/impl/BroadcastSum.cu)
- [faiss/gpu/impl/CuvsCagra.cu](faiss/gpu/impl/CuvsCagra.cu)
- [faiss/gpu/impl/CuvsCagra.cuh](faiss/gpu/impl/CuvsCagra.cuh)
- [faiss/gpu/impl/CuvsFlatIndex.cu](faiss/gpu/impl/CuvsFlatIndex.cu)
- [faiss/gpu/impl/FlatIndex.cu](faiss/gpu/impl/FlatIndex.cu)
- [faiss/gpu/impl/FlatIndex.cuh](faiss/gpu/impl/FlatIndex.cuh)
- [faiss/gpu/impl/PQCodeDistances-inl.cuh](faiss/gpu/impl/PQCodeDistances-inl.cuh)
- [faiss/gpu/impl/VectorResidual.cu](faiss/gpu/impl/VectorResidual.cu)
- [faiss/gpu/impl/VectorResidual.cuh](faiss/gpu/impl/VectorResidual.cuh)
- [faiss/gpu/test/TestGpuIndexCagra.cu](faiss/gpu/test/TestGpuIndexCagra.cu)
- [faiss/gpu/test/TestUtils.h](faiss/gpu/test/TestUtils.h)
- [faiss/gpu/test/test_cagra.py](faiss/gpu/test/test_cagra.py)
- [faiss/gpu/utils/DeviceUtils.cu](faiss/gpu/utils/DeviceUtils.cu)
- [faiss/gpu/utils/DeviceUtils.h](faiss/gpu/utils/DeviceUtils.h)

</details>



This page describes Faiss's GPU acceleration infrastructure, focusing on memory management, CPU-GPU data transfer patterns, and resource coordination. The `GpuResources` interface and `GpuIndex` base class provide the foundation for all GPU-accelerated indexes in Faiss.

**Key Components:**
- `GpuResources`: Manages GPU device resources (memory, streams, BLAS handles). [faiss/gpu/GpuResources.h:199-220]()
- `GpuIndex`: Base class for all GPU indexes, handles paging and data transfer. [faiss/gpu/GpuIndex.h:32-47]()
- `GpuIndexConfig`: Configuration for device selection and memory space. [faiss/gpu/GpuIndex.h:120-135]()
- **Memory Paging**: Automatic splitting of large datasets for GPU processing. [faiss/gpu/GpuIndex.cu:153-203]()
- **Temporary Memory**: Stack-based allocation for high-performance intermediate buffers. [faiss/gpu/StandardGpuResources.cpp:510-626]()

## GpuIndex and GpuIndexConfig

The `GpuIndex` class is the base class for all GPU-accelerated indexes. It inherits from `faiss::Index` and adds GPU-specific functionality for memory management and data transfer.

### GpuIndexConfig Structure

**Diagram: GpuIndexConfig and Memory Spaces**
```mermaid
graph TB
    subgraph "GpuIndexConfig"
        DEVICE["device: int<br/>GPU device ID"]
        MEMSPACE["memorySpace: MemorySpace<br/>Device or Unified"]
        USE_CUVS["use_cuvs: bool<br/>Dispatch to cuVS backend"]
    end
    
    subgraph "MemorySpace"
        MS_DEVICE["MemorySpace::Device<br/>Standard GPU memory"]
        MS_UNIFIED["MemorySpace::Unified<br/>CUDA Unified Memory<br/>(requires CC 6.0+)"]
    end
    
    subgraph "GpuIndex Base Class"
        RESOURCES["resources_: shared_ptr<GpuResources>"]
        CONFIG["config_: GpuIndexConfig"]
        MIN_PAGED["minPagedSize_: size_t<br/>Default: 256 MiB"]
    end
    
    DEVICE --> CONFIG
    MEMSPACE --> CONFIG
    USE_CUVS --> CONFIG
    
    MS_DEVICE --> MEMSPACE
    MS_UNIFIED --> MEMSPACE
    
    RESOURCES --> DEVICE
    CONFIG --> DEVICE
    MIN_PAGED --> CONFIG
```

Sources: [faiss/gpu/GpuIndex.h:32-47](), [faiss/gpu/GpuIndex.cu:55-83](), [faiss/gpu/GpuResources.h:88-100]()

### GpuIndex Initialization

The `GpuIndex` constructor validates the configuration and initializes resources:

- Validates GPU device ID is within range. [faiss/gpu/GpuIndex.cu:65-68]()
- Checks that dimensions are positive. [faiss/gpu/GpuIndex.cu:70]()
- For Unified Memory, validates device supports CUDA Unified Memory (CC 6.0+). [faiss/gpu/GpuIndex.cu:72-77]()
- Initializes `GpuResources` for the specified device. [faiss/gpu/GpuIndex.cu:82]()
- Sets default paging threshold to `kMinPageSize` (256 MiB). [faiss/gpu/GpuIndex.cu:29-30](), [faiss/gpu/GpuIndex.cu:64]()

## GpuResources Interface

The `GpuResources` interface provides centralized management of GPU devices, memory, and compute resources. The `StandardGpuResources` class is the standard implementation used by most applications.

### Resource Architecture

**Diagram: GpuResources Component Structure**
```mermaid
graph TB
    subgraph "Abstract Interface"
        GPURES["GpuResources<br/>(abstract base)"]
        STREAM_API["getDefaultStream(device)<br/>getAsyncCopyStream(device)<br/>setDefaultStream(device, stream)"]
        BLAS_API["getBlasHandle(device)"]
        MEMORY_API["allocMemory(AllocRequest)<br/>deallocMemory(device, ptr)"]
    end
    
    subgraph "Standard Implementation"
        STDRES["StandardGpuResources"]
        STDIMPL["StandardGpuResourcesImpl<br/>(pimpl idiom)"]
    end
    
    subgraph "Per-Device State"
        STREAMS["defaultStreams_[device]<br/>asyncCopyStreams_[device]<br/>alternateStreams_[device]"]
        HANDLES["blasHandles_[device]<br/>raftHandles_[device]"]
        MEMORY["tempMemory_[device]<br/>allocs_[device]<br/>map<void*, AllocRequest>"]
    end
    
    subgraph "Global State"
        PINNED["pinnedMemAlloc_<br/>pinnedMemAllocSize_<br/>First device only"]
        INIT["isInitialized_[device]<br/>Per-device init flag"]
    end
    
    GPURES --> STREAM_API
    GPURES --> BLAS_API
    GPURES --> MEMORY_API
    
    STDRES --> STDIMPL
    STDIMPL --> STREAMS
    STDIMPL --> HANDLES
    STDIMPL --> MEMORY
    STDIMPL --> PINNED
    STDIMPL --> INIT
```

Sources: [faiss/gpu/StandardGpuResources.cpp:92-178](), [faiss/gpu/StandardGpuResources.h:32-55](), [faiss/gpu/GpuResources.h:199-220]()

### Device Initialization

The `StandardGpuResourcesImpl::initializeForDevice()` method performs comprehensive device setup:

- **Pinned Memory**: Allocates 256 MiB of pinned memory for async CPU <-> GPU copies (on the first device initialized). [faiss/gpu/StandardGpuResources.cpp:48-49](), [faiss/gpu/StandardGpuResources.cpp:337-345]()
- **Streams**: Creates default computation streams, async copy streams, and multiple alternate streams for multi-streaming. [faiss/gpu/StandardGpuResources.cpp:45-46](), [faiss/gpu/StandardGpuResources.cpp:385-410]()
- **Handles**: Initializes `cublasHandle_t` and, if enabled, `raft::device_resources`. [faiss/gpu/StandardGpuResources.cpp:412-430]()
- **Memory Pools**: Initializes `StackDeviceMemory` for temporary allocations. [faiss/gpu/StandardGpuResources.cpp:443-452]()

Sources: [faiss/gpu/StandardGpuResources.cpp:337-456]()

## Memory Management

Faiss GPU memory management supports multiple memory spaces and allocation strategies with automatic fallback mechanisms.

### Memory Spaces and Allocation Types

| Memory Space | Description |
| :--- | :--- |
| `Temporary` | Backed by `StackDeviceMemory` pool; guaranteed free after top-level index call. [faiss/gpu/GpuResources.h:88-92]() |
| `Device` | Standard GPU device memory (`cudaMalloc`). [faiss/gpu/GpuResources.h:95]() |
| `Unified` | CUDA Unified Memory (`cudaMallocManaged`). [faiss/gpu/GpuResources.h:98-99]() |

**Diagram: Memory Management Entity Mapping**
```mermaid
graph TB
    subgraph "Code Entity Space"
        ALLOC_TYPE["AllocType (enum)"]
        MEM_SPACE["MemorySpace (enum)"]
        ALLOC_REQ["AllocRequest (struct)"]
        STACK_MEM["StackDeviceMemory (class)"]
        GPURESERVE["GpuMemoryReservation (struct)"]
    end

    subgraph "Natural Language Space"
        AT_FLAT["FlatData: raw vector storage"]
        AT_IVF["IVFLists: inverted list storage"]
        AT_TEMP_BUF["TemporaryMemoryBuffer: pool allocation"]
        AT_TEMP_OVER["TemporaryMemoryOverflow: cudaMalloc fallback"]
    end

    ALLOC_TYPE --- AT_FLAT
    ALLOC_TYPE --- AT_IVF
    ALLOC_TYPE --- AT_TEMP_BUF
    ALLOC_TYPE --- AT_TEMP_OVER
    
    ALLOC_REQ --> MEM_SPACE
    ALLOC_REQ --> ALLOC_TYPE
    STACK_MEM --> AT_TEMP_BUF
    GPURESERVE --> STACK_MEM
```

Sources: [faiss/gpu/GpuResources.h:44-82](), [faiss/gpu/GpuResources.h:88-100](), [faiss/gpu/GpuResources.h:145-168](), [faiss/gpu/GpuResources.h:171-195]()

### Temporary Memory Allocation Flow

The `allocMemory` method in `StandardGpuResourcesImpl` implements a stack-based allocation strategy:

1. **Alignment**: Requests are rounded up to 256-byte alignment. [faiss/gpu/StandardGpuResources.cpp:513-514]()
2. **Pool Attempt**: If `MemorySpace::Temporary` is requested, it tries `StackDeviceMemory::alloc`. [faiss/gpu/StandardGpuResources.cpp:516-520]()
3. **Fallback**: If the pool is exhausted, it falls back to `cudaMalloc` and marks the allocation as `AllocType::TemporaryMemoryOverflow`. [faiss/gpu/StandardGpuResources.cpp:522-526]()
4. **Logging**: If `allocLogging_` is enabled, all requests are tracked and logged. [faiss/gpu/StandardGpuResources.cpp:531-542]()

Sources: [faiss/gpu/StandardGpuResources.cpp:510-626]()

## CPU-GPU Data Transfer Patterns

The `GpuIndex` class provides utility functions to manage data movement, specifically handling cases where input data may exceed GPU memory.

### Paging and Tiling

For large `add` or `search` operations, Faiss uses paged copies to avoid exceeding GPU memory limits.

| Constant | Value | Purpose |
| :--- | :--- | :--- |
| `kAddPageSize` | 256 MiB | Max byte size for a single `add` page. [faiss/gpu/GpuIndex.cu:36]() |
| `kAddVecSize` | 512K | Max number of vectors per `add` page. [faiss/gpu/GpuIndex.cu:39]() |
| `kSearchVecSize` | 32K | Max vectors for search (due to IVFPQ precomputed code overhead). [faiss/gpu/GpuIndex.cu:44]() |

**Diagram: Data Transfer Flow (toDeviceTemporary)**
```mermaid
graph TD
    START["toDeviceTemporary<T, Dim>(resources, device, data, stream, size)"]
    CHECK_LOC["getDeviceForAddress(data)"]
    
    START --> CHECK_LOC
    CHECK_LOC -->|"-1 (CPU)"| ALLOC_TEMP["allocMemory(Temporary)"]
    CHECK_LOC -->|"Same GPU"| RETURN_ORIG["Return original pointer"]
    CHECK_LOC -->|"Different GPU"| ALLOC_TEMP
    
    ALLOC_TEMP --> ASYNC_COPY["cudaMemcpyAsync (pinned to device)"]
    ASYNC_COPY --> RETURN_TEMP["Return GpuMemoryReservation"]
```

Sources: [faiss/gpu/GpuIndex.cu:29-44](), [faiss/gpu/GpuIndex.cu:210-235](), [faiss/gpu/utils/CopyUtils.cuh]()

### Triple-Buffered Paging Pipeline

For search operations from CPU memory that exceed `minPagedSize_`, Faiss uses a triple-buffered pipeline to overlap CPU-to-pinned memory copies, pinned-to-device copies, and GPU execution.

1. **Stage 1**: Copy current page from CPU to pinned buffer A.
2. **Stage 2**: Copy previous page from pinned buffer B to device memory via `asyncCopyStream`.
3. **Stage 3**: Execute `searchImpl` on the GPU for the page copied two iterations ago via `defaultStream`.

Sources: [faiss/gpu/GpuIndex.cu:466-686]()

## cuVS and CAGRA Memory Patterns

Integration with NVIDIA cuVS (CAGRA) introduces specific memory management requirements, particularly for graph-based indexes.

### CAGRA Configuration and Resources

`GpuIndexCagra` utilizes `CuvsCagra` for graph construction and search. This backend requires `raft::device_resources` for managing internal temporary buffers. [faiss/gpu/impl/CuvsCagra.cuh:117-158]()

**Key Configuration Parameters:**
- `intermediate_graph_degree`: Degree used during graph pruning. [faiss/gpu/GpuIndexCagra.h:177]()
- `graph_degree`: Final degree of the output graph. [faiss/gpu/GpuIndexCagra.h:179]()
- `store_dataset`: Whether to keep the full dataset in GPU memory for search. [faiss/gpu/impl/CuvsCagra.cuh:132]()

### Binary CAGRA
Binary CAGRA (`BinaryCuvsCagra`) uses `BitwiseHamming` metric and specifically supports `INDICES_64_BIT`. It requires data to be either entirely on host or entirely on device to avoid fragmented copies during build. [faiss/gpu/impl/BinaryCuvsCagra.cu:55-71](), [faiss/gpu/impl/BinaryCuvsCagra.cu:138-141]()

Sources: [faiss/gpu/GpuIndexCagra.h:175-188](), [faiss/gpu/impl/CuvsCagra.cu:41-88](), [faiss/gpu/impl/BinaryCuvsCagra.cu:41-73]()

---

# Page: GPU Index Types

# GPU Index Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [faiss/gpu/GpuAutoTune.cpp](faiss/gpu/GpuAutoTune.cpp)
- [faiss/gpu/GpuDistance.h](faiss/gpu/GpuDistance.h)
- [faiss/gpu/GpuIndexBinaryFlat.cu](faiss/gpu/GpuIndexBinaryFlat.cu)
- [faiss/gpu/GpuIndexFlat.cu](faiss/gpu/GpuIndexFlat.cu)
- [faiss/gpu/GpuIndexFlat.h](faiss/gpu/GpuIndexFlat.h)
- [faiss/gpu/GpuIndexIVF.cu](faiss/gpu/GpuIndexIVF.cu)
- [faiss/gpu/GpuIndexIVF.h](faiss/gpu/GpuIndexIVF.h)
- [faiss/gpu/GpuIndexIVFFlat.cu](faiss/gpu/GpuIndexIVFFlat.cu)
- [faiss/gpu/GpuIndexIVFFlat.h](faiss/gpu/GpuIndexIVFFlat.h)
- [faiss/gpu/GpuIndexIVFPQ.cu](faiss/gpu/GpuIndexIVFPQ.cu)
- [faiss/gpu/GpuIndexIVFPQ.h](faiss/gpu/GpuIndexIVFPQ.h)
- [faiss/gpu/GpuIndexIVFScalarQuantizer.cu](faiss/gpu/GpuIndexIVFScalarQuantizer.cu)
- [faiss/gpu/GpuIndexIVFScalarQuantizer.h](faiss/gpu/GpuIndexIVFScalarQuantizer.h)
- [faiss/gpu/GpuResources.cpp](faiss/gpu/GpuResources.cpp)
- [faiss/gpu/impl/CuvsIVFFlat.cu](faiss/gpu/impl/CuvsIVFFlat.cu)
- [faiss/gpu/impl/IVFAppend.cu](faiss/gpu/impl/IVFAppend.cu)
- [faiss/gpu/impl/IVFAppend.cuh](faiss/gpu/impl/IVFAppend.cuh)
- [faiss/gpu/impl/IVFBase.cu](faiss/gpu/impl/IVFBase.cu)
- [faiss/gpu/impl/IVFBase.cuh](faiss/gpu/impl/IVFBase.cuh)
- [faiss/gpu/impl/IVFFlat.cu](faiss/gpu/impl/IVFFlat.cu)
- [faiss/gpu/impl/IVFFlat.cuh](faiss/gpu/impl/IVFFlat.cuh)
- [faiss/gpu/impl/IVFFlatScan.cu](faiss/gpu/impl/IVFFlatScan.cu)
- [faiss/gpu/impl/IVFFlatScan.cuh](faiss/gpu/impl/IVFFlatScan.cuh)
- [faiss/gpu/impl/IVFPQ.cu](faiss/gpu/impl/IVFPQ.cu)
- [faiss/gpu/impl/IVFUtils.cu](faiss/gpu/impl/IVFUtils.cu)
- [faiss/gpu/impl/IVFUtils.cuh](faiss/gpu/impl/IVFUtils.cuh)
- [faiss/gpu/impl/IndexUtils.cu](faiss/gpu/impl/IndexUtils.cu)
- [faiss/gpu/impl/IndexUtils.h](faiss/gpu/impl/IndexUtils.h)
- [faiss/gpu/impl/PQScanMultiPassNoPrecomputed-inl.cuh](faiss/gpu/impl/PQScanMultiPassNoPrecomputed-inl.cuh)
- [faiss/gpu/impl/PQScanMultiPassNoPrecomputed.cuh](faiss/gpu/impl/PQScanMultiPassNoPrecomputed.cuh)
- [faiss/gpu/impl/PQScanMultiPassPrecomputed.cu](faiss/gpu/impl/PQScanMultiPassPrecomputed.cu)
- [faiss/gpu/impl/PQScanMultiPassPrecomputed.cuh](faiss/gpu/impl/PQScanMultiPassPrecomputed.cuh)
- [faiss/gpu/test/TestGpuDistance.cu](faiss/gpu/test/TestGpuDistance.cu)
- [faiss/gpu/test/TestGpuIndexBinaryFlat.cpp](faiss/gpu/test/TestGpuIndexBinaryFlat.cpp)
- [faiss/gpu/test/TestGpuIndexFlat.cpp](faiss/gpu/test/TestGpuIndexFlat.cpp)
- [faiss/gpu/test/TestGpuIndexIVFFlat.cpp](faiss/gpu/test/TestGpuIndexIVFFlat.cpp)
- [faiss/gpu/test/TestGpuIndexIVFPQ.cpp](faiss/gpu/test/TestGpuIndexIVFPQ.cpp)
- [faiss/gpu/test/test_cuvs.py](faiss/gpu/test/test_cuvs.py)
- [faiss/gpu/test/test_gpu_basics.py](faiss/gpu/test/test_gpu_basics.py)
- [faiss/gpu/test/test_gpu_index.py](faiss/gpu/test/test_gpu_index.py)
- [faiss/gpu/test/test_gpu_index_ivfflat.py](faiss/gpu/test/test_gpu_index_ivfflat.py)
- [faiss/gpu/utils/DeviceVector.cuh](faiss/gpu/utils/DeviceVector.cuh)
- [faiss/python/gpu_wrappers.py](faiss/python/gpu_wrappers.py)

</details>



GPU index types in Faiss provide GPU-accelerated implementations of similarity search indexes, including traditional IVF-based indexes, flat indexes, and modern graph-based CAGRA indexes with cuVS integration. These implementations are designed for high-performance vector search on NVIDIA GPUs.

For information about CPU-based index implementations, see [Index Base Classes and Hierarchy](#3.1). For details about distance computation optimizations, see [Distance Computation Pipeline](#3.2).

## GPU Index Hierarchy

GPU indexes in Faiss inherit from the base `GpuIndex` class and provide GPU-accelerated implementations of various search algorithms. The hierarchy includes exact search, inverted file-based, and graph-based implementations.

### GPU Index Type Overview

Title: GPU Index Class Hierarchy and Configuration
```mermaid
graph TD
    subgraph "Base Classes"
        GpuIndex["GpuIndex"]
        GpuIndexBinary["GpuIndexBinary"]
    end
    
    subgraph "Flat/Exact Search"
        GpuIndexFlat["GpuIndexFlat"]
        GpuIndexBinaryFlat["GpuIndexBinaryFlat"]
    end
    
    subgraph "IVF-based Indexes"
        GpuIndexIVF["GpuIndexIVF"]
        GpuIndexIVFFlat["GpuIndexIVFFlat"]
        GpuIndexIVFPQ["GpuIndexIVFPQ"]
        GpuIndexIVFScalarQuantizer["GpuIndexIVFScalarQuantizer"]
    end
    
    subgraph "Configuration Classes"
        GpuIndexFlatConfig["GpuIndexFlatConfig"]
        GpuIndexIVFConfig["GpuIndexIVFConfig"]
        GpuIndexIVFFlatConfig["GpuIndexIVFFlatConfig"]
        GpuIndexIVFPQConfig["GpuIndexIVFPQConfig"]
    end
    
    GpuIndex --> GpuIndexFlat
    GpuIndex --> GpuIndexIVF
    GpuIndexIVF --> GpuIndexIVFFlat
    GpuIndexIVF --> GpuIndexIVFPQ
    GpuIndexIVF --> GpuIndexIVFScalarQuantizer
    GpuIndexBinary --> GpuIndexBinaryFlat
    
    GpuIndexFlatConfig -.-> GpuIndexFlat
    GpuIndexIVFConfig -.-> GpuIndexIVF
    GpuIndexIVFFlatConfig -.-> GpuIndexIVFFlat
    GpuIndexIVFPQConfig -.-> GpuIndexIVFPQ
```
Sources: [faiss/gpu/GpuIndexFlat.h:39-40](), [faiss/gpu/GpuIndexIVF.h:40-41](), [faiss/gpu/GpuIndexIVFFlat.cu:29-32](), [faiss/gpu/GpuIndexIVFPQ.cu:29-32]()

### Base GPU Index Class
The `GpuIndexIVF` class serves as the foundation for all inverted-file GPU indexes. It implements the `IndexIVFInterface` and manages the coarse quantizer and inverted list metadata [faiss/gpu/GpuIndexIVF.h:40-151]().

| Feature | Description | Implementation |
|---------|-------------|---------------|
| Coarse Quantization | Mapping vectors to IVF lists | `trainQuantizer_`, `updateQuantizer` |
| Search Preassigned | Search with provided list assignments | `search_preassigned` |
| IVF Metadata | List lengths and indices access | `getListLength`, `getListIndices` |
| Config Options | GPU-specific storage and fallback | `GpuIndexIVFConfig` |

Sources: [faiss/gpu/GpuIndexIVF.h:23-35](), [faiss/gpu/GpuIndexIVF.h:79-111]()

## GpuIndexFlat Family

The `GpuIndexFlat` family provides exact similarity search on GPU. It stores raw vectors in GPU memory using the `FlatIndex` implementation [faiss/gpu/GpuIndexFlat.h:139-140]().

### GpuIndexFlat Implementation

Title: GpuIndexFlat Data Flow and Backend Dispatch
```mermaid
graph LR
    subgraph "Input Processing"
        [QueryVecs] --> [searchImpl_]
        [DatabaseVecs] --> [addImpl_]
        [GpuIndexFlatConfig] --> [useFloat16]
    end
    
    subgraph "Backend"
        [FlatIndex] --> [DeviceTensor]
        [DeviceTensor] --> [DistanceKernels]
    end
    
    subgraph "Output"
        [searchImpl_] --> [Distances]
        [searchImpl_] --> [Labels]
    end
```

**Key Features:**
- **Float16 Support**: Can store vectors in half-precision to save memory via `useFloat16` [faiss/gpu/GpuIndexFlat.h:28-28]().
- **Direct Metric Support**: Specialized subclasses for L2 (`GpuIndexFlatL2`) and Inner Product (`GpuIndexFlatIP`) [faiss/gpu/GpuIndexFlat.h:145-214]().
- **Reconstruction**: Supports batch reconstruction of vectors from GPU memory to CPU buffers [faiss/gpu/GpuIndexFlat.h:92-97]().

Sources: [faiss/gpu/GpuIndexFlat.h:26-34](), [faiss/gpu/GpuIndexFlat.h:88-108](), [faiss/gpu/test/TestGpuIndexFlat.cpp:45-108]()

## GpuIndexIVF Family

The GPU IVF family provides approximate search by partitioning the vector space into Voronoi cells.

### IVF Index Types and Configurations

| Index Type | Quantization | Implementation Class | Configuration Class |
|------------|--------------|----------------------|----------------------|
| `GpuIndexIVFFlat` | None (raw residuals) | `IVFFlat` | `GpuIndexIVFFlatConfig` |
| `GpuIndexIVFPQ` | Product Quantization | `IVFPQ` | `GpuIndexIVFPQConfig` |
| `GpuIndexIVFScalarQuantizer` | Scalar Quantization | `IVFBase` | `GpuIndexIVFConfig` |

Sources: [faiss/gpu/GpuIndexIVFFlat.cu:135-146](), [faiss/gpu/GpuIndexIVFPQ.cu:144-157](), [faiss/gpu/GpuIndexIVFScalarQuantizer.h:23-45]()

### GpuIndexIVFFlat Implementation
`GpuIndexIVFFlat` can use either the internal Faiss GPU kernels or the NVIDIA cuVS backend [faiss/gpu/GpuIndexIVFFlat.cu:18-22](). When using cuVS, it utilizes `cuvs::neighbors::ivf_flat` for high-performance indexing and search [faiss/gpu/impl/CuvsIVFFlat.cu:130-136]().

Title: GpuIndexIVFFlat to cuVS Mapping
```mermaid
graph TB
    subgraph "Faiss GpuIndexIVFFlat"
        [GpuIndexIVFFlat::train] --> [should_use_cuvs]
        [GpuIndexIVFFlat::add] --> [CuvsIVFFlat::addVectors]
        [GpuIndexIVFFlat::search] --> [CuvsIVFFlat::search]
    end
    
    subgraph "cuVS Backend"
        [CuvsIVFFlat::search] --> [cuvs::neighbors::ivf_flat::search]
        [CuvsIVFFlat::addVectors] --> [cuvs::neighbors::ivf_flat::extend]
    end
```
Sources: [faiss/gpu/GpuIndexIVFFlat.cu:205-245](), [faiss/gpu/impl/CuvsIVFFlat.cu:97-136](), [faiss/gpu/impl/CuvsIVFFlat.cu:170-196]()

### GpuIndexIVFPQ Implementation
`GpuIndexIVFPQ` uses Product Quantization to compress vectors within IVF lists. It supports:
- **Precomputed Tables**: Accelerates L2 distance calculation by precomputing PQ centroid distances [faiss/gpu/GpuIndexIVFPQ.cu:228-231]().
- **Float16 Lookup**: Uses FP16 for distance lookup tables to increase cache efficiency [faiss/gpu/GpuIndexIVFPQ.cu:152-152]().
- **Interleaved Layout**: Organizes codes in memory to optimize GPU warp-level access [faiss/gpu/impl/IVFPQ.cu:47-47]().

Sources: [faiss/gpu/GpuIndexIVFPQ.cu:105-131](), [faiss/gpu/impl/IVFPQ.cu:37-76](), [faiss/gpu/impl/IVFPQ.cu:104-123]()

## Binary GPU Indexes

`GpuIndexBinaryFlat` provides exact search for binary vectors using Hamming distance.

- **Storage**: Vectors are stored as `uint8_t` arrays [faiss/gpu/test/test_gpu_basics.py:22-22]().
- **Search**: Computes bitwise XOR and population count to determine Hamming distance [faiss/gpu/test/test_gpu_basics.py:71-74]().
- **Interface**: Matches `IndexBinaryFlat` CPU interface for seamless cloning [faiss/gpu/test/test_gpu_basics.py:67-74]().

Sources: [faiss/gpu/test/test_gpu_basics.py:64-89]()

## CPU-GPU Cloning Interface

Faiss provides utilities to move indexes between CPU and GPU memory. This is typically handled by `index_cpu_to_gpu` and `index_gpu_to_cpu`.

### Cloning Logic
1. **Coarse Quantizer**: If the CPU index has a trained quantizer, it is copied to the GPU [faiss/gpu/GpuIndexIVFFlat.cu:111-115]().
2. **Inverted Lists**: Data is moved from CPU `InvertedLists` (e.g., `ArrayInvertedLists`) to GPU-side `IVFBase` structures [faiss/gpu/GpuIndexIVFFlat.cu:150-150]().
3. **PQ Centroids**: For IVFPQ, centroids are transferred to GPU `DeviceTensor` objects [faiss/gpu/GpuIndexIVFPQ.cu:205-212]().

Title: CPU to GPU Index Transfer (Cloning)
```mermaid
graph LR
    subgraph "CPU Memory"
        [IndexIVFFlat] --> [invlists]
        [IndexIVFFlat] --> [quantizer_cpu]
    end
    
    subgraph "Cloner"
        [copyFrom] --> [GpuResources]
        [copyFrom] --> [DeviceScope]
    end
    
    subgraph "GPU Memory"
        [GpuIndexIVFFlat] --> [baseIndex_]
        [baseIndex_] --> [DeviceTensor]
        [GpuIndexIVFFlat] --> [quantizer_gpu]
    end
    
    [invlists] -.-> [copyInvertedListsFrom] -.-> [DeviceTensor]
    [quantizer_cpu] -.-> [GpuIndexFlat] -.-> [quantizer_gpu]
```
Sources: [faiss/gpu/GpuIndexIVFFlat.cu:111-151](), [faiss/gpu/GpuIndexIVFPQ.cu:105-168](), [faiss/gpu/GpuIndexIVF.h:71-74]()

## Parameter Tuning

GPU indexes support `GpuParameterSpace` for automated tuning of parameters like `nprobe`.

| Parameter | Index Type | Description |
|-----------|------------|-------------|
| `nprobe` | `GpuIndexIVF` | Number of Voronoi cells to probe during search [faiss/gpu/GpuAutoTune.cpp:91-96](). |
| `use_precomputed_table` | `GpuIndexIVFPQ` | Toggles use of precomputed PQ distance tables [faiss/gpu/GpuAutoTune.cpp:97-102](). |
| `quantizer_*` | `GpuIndexIVF` | Parameters forwarded to the coarse quantizer [faiss/gpu/GpuAutoTune.cpp:104-110](). |

Sources: [faiss/gpu/GpuAutoTune.cpp:55-73](), [faiss/gpu/GpuAutoTune.cpp:81-114]()

---

# Page: cuVS Backend Integration

# cuVS Backend Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchs/bench_ivfflat_cuvs.py](benchs/bench_ivfflat_cuvs.py)
- [benchs/bench_ivfpq_cuvs.py](benchs/bench_ivfpq_cuvs.py)
- [cmake/thirdparty/fetch_rapids.cmake](cmake/thirdparty/fetch_rapids.cmake)
- [faiss/gpu/CMakeLists.txt](faiss/gpu/CMakeLists.txt)
- [faiss/gpu/GpuDistance.cu](faiss/gpu/GpuDistance.cu)
- [faiss/gpu/GpuIcmEncoder.cu](faiss/gpu/GpuIcmEncoder.cu)
- [faiss/gpu/GpuIcmEncoder.h](faiss/gpu/GpuIcmEncoder.h)
- [faiss/gpu/GpuIndexBinaryCagra.cu](faiss/gpu/GpuIndexBinaryCagra.cu)
- [faiss/gpu/GpuIndexBinaryCagra.h](faiss/gpu/GpuIndexBinaryCagra.h)
- [faiss/gpu/GpuIndexBinaryFlat.h](faiss/gpu/GpuIndexBinaryFlat.h)
- [faiss/gpu/GpuIndexCagra.cu](faiss/gpu/GpuIndexCagra.cu)
- [faiss/gpu/GpuIndexCagra.h](faiss/gpu/GpuIndexCagra.h)
- [faiss/gpu/GpuResources.h](faiss/gpu/GpuResources.h)
- [faiss/gpu/StandardGpuResources.cpp](faiss/gpu/StandardGpuResources.cpp)
- [faiss/gpu/StandardGpuResources.h](faiss/gpu/StandardGpuResources.h)
- [faiss/gpu/impl/BinaryCuvsCagra.cu](faiss/gpu/impl/BinaryCuvsCagra.cu)
- [faiss/gpu/impl/BinaryCuvsCagra.cuh](faiss/gpu/impl/BinaryCuvsCagra.cuh)
- [faiss/gpu/impl/CuvsCagra.cu](faiss/gpu/impl/CuvsCagra.cu)
- [faiss/gpu/impl/CuvsCagra.cuh](faiss/gpu/impl/CuvsCagra.cuh)
- [faiss/gpu/impl/CuvsFlatIndex.cu](faiss/gpu/impl/CuvsFlatIndex.cu)
- [faiss/gpu/impl/IcmEncoder.cuh](faiss/gpu/impl/IcmEncoder.cuh)
- [faiss/gpu/test/CMakeLists.txt](faiss/gpu/test/CMakeLists.txt)
- [faiss/gpu/test/TestGpuIcmEncoder.cpp](faiss/gpu/test/TestGpuIcmEncoder.cpp)
- [faiss/gpu/test/TestGpuIndexBinaryCagra.cu](faiss/gpu/test/TestGpuIndexBinaryCagra.cu)
- [faiss/gpu/test/test_binary_cagra.py](faiss/gpu/test/test_binary_cagra.py)
- [faiss/gpu/test/test_cagra.py](faiss/gpu/test/test_cagra.py)

</details>



## Purpose and Scope

This document describes the integration of NVIDIA's **cuVS** library as a GPU backend for Faiss. cuVS (part of the RAPIDS ecosystem) provides high-performance GPU-accelerated implementations for Vector Search. This integration adds support for **IVFFlat**, **IVFPQ**, and the state-of-the-art **CAGRA** (CUDA Annealing Graph Random Access) graph-based index.

For general GPU architecture and memory management, see [GPU Architecture and Memory Management](6.1). For native GPU index implementations, see [GPU Index Types](6.2).

---

## Overview

The cuVS integration allows Faiss to delegate core indexing and search operations to the `libcuvs` library. This is achieved through a set of wrapper classes that implement the standard Faiss `GpuIndex` interface while managing internal cuVS index structures.

### Integration Architecture

The following diagram shows how cuVS entities relate to the Faiss class hierarchy:

**Entity Mapping: Faiss to cuVS**

```mermaid
graph TB
    subgraph "Faiss User Space"
        GpuIndexCagra["GpuIndexCagra"]
        GpuIndexIVFFlat["GpuIndexIVFFlat"]
        GpuIndexIVFPQ["GpuIndexIVFPQ"]
    end

    subgraph "Faiss cuVS Backend (C++)"
        CuvsCagra["CuvsCagra&lt;T&gt;"]
        CuvsIVFFlat["CuvsIVFFlat"]
        CuvsIVFPQ["CuvsIVFPQ"]
    end

    subgraph "NVIDIA cuVS / RAFT"
        CuvsCagraIndex["cuvs::neighbors::cagra::index"]
        CuvsIVFFlatIndex["cuvs::neighbors::ivf_flat::index"]
        CuvsIVFPQIndex["cuvs::neighbors::ivf_pq::index"]
        RaftHandle["raft::device_resources"]
    end

    GpuIndexCagra --> CuvsCagra
    GpuIndexIVFFlat --> CuvsIVFFlat
    GpuIndexIVFPQ --> CuvsIVFPQ

    CuvsCagra --> CuvsCagraIndex
    CuvsIVFFlat --> CuvsIVFFlatIndex
    CuvsIVFPQ --> CuvsIVFPQIndex

    CuvsCagra -.-> RaftHandle
    CuvsIVFFlat -.-> RaftHandle
```
Sources: [faiss/gpu/GpuIndexCagra.h:41-41](), [faiss/gpu/impl/CuvsCagra.cuh:156-157](), [faiss/gpu/impl/CuvsCagra.cu:137-142]()

---

## Build Configuration

### Dependencies
The cuVS backend relies on the **RAPIDS RAFT** library for CUDA primitives and memory management.
- **RAPIDS Version**: 26.02 [cmake/thirdparty/fetch_rapids.cmake:18-18]()
- **Memory Resource**: Uses `rmm` (RAPIDS Memory Manager) for device and pinned host allocations when `USE_NVIDIA_CUVS` is defined [faiss/gpu/StandardGpuResources.cpp:24-30]().

### CMake Options
To enable the cuVS backend, build Faiss with:
```bash
cmake -DFAISS_ENABLE_GPU=ON -DFAISS_ENABLE_CUVS=ON ..
```
This triggers the download of RAPIDS CMake utilities and configures the `faiss_gpu` target to link against `cuvs::cuvs` [faiss/gpu/test/CMakeLists.txt:28-28]().

---

## CAGRA Integration (`GpuIndexCagra`)

CAGRA is a high-performance GPU graph-based ANN index. In Faiss, it is implemented via the `GpuIndexCagra` class, which wraps `CuvsCagra<T>`.

### Key Features
- **Data Types**: Supports `Float32`, `Float16`, and `Int8` [faiss/gpu/GpuIndexCagra.cu:93-149]().
- **Binary Support**: A specialized `BinaryCuvsCagra` exists for `BitwiseHamming` distance using `uint8_t` data [faiss/gpu/impl/BinaryCuvsCagra.cu:63-63]().
- **Graph Building**: Supports multiple algorithms to build the initial k-NN graph:
    - `IVF_PQ`: Uses IVF-PQ for fast approximate graph construction [faiss/gpu/GpuIndexCagra.h:45-45]().
    - `NN_DESCENT`: Iterative refinement [faiss/gpu/GpuIndexCagra.h:47-47]().
    - `ITERATIVE_SEARCH`: [faiss/gpu/GpuIndexCagra.h:49-49]().

### Implementation Details
The `CuvsCagra` class manages a `std::shared_ptr` to the underlying cuVS index [faiss/gpu/impl/CuvsCagra.cuh:156-157](). It requires `INDICES_64_BIT` [faiss/gpu/impl/CuvsCagra.cu:73-74]().

**Search Execution Flow**
```mermaid
sequenceDiagram
    participant U as User (Python/C++)
    participant G as GpuIndexCagra
    participant C as CuvsCagra<T>
    participant R as cuvs::neighbors::cagra

    U->>G: search(queries, k)
    G->>C: search(query_tensor, k, ...)
    C->>R: search(raft_handle, search_params, cuvs_index, ...)
    R-->>C: return indices/distances
    C-->>G: copy results
    G-->>U: return NumPy/Tensors
```
Sources: [faiss/gpu/GpuIndexCagra.cu:183-205](), [faiss/gpu/impl/CuvsCagra.cu:250-285]()

---

## GPU Resources and Memory

When cuVS is enabled, `StandardGpuResources` integrates with the RAPIDS Memory Manager (RMM).

### RMM Integration
- **Device Memory**: Managed via `rmm::mr::managed_memory_resource` [faiss/gpu/StandardGpuResources.cpp:95-95]().
- **Pinned Memory**: Managed via `rmm::mr::pinned_host_memory_resource` [faiss/gpu/StandardGpuResources.cpp:96-96]().
- **RAFT Handle**: Each `StandardGpuResources` instance maintains a map of `raft::device_resources` (RAFT handles) per device [faiss/gpu/StandardGpuResources.cpp:134-134]().

### Temporary Memory
Faiss still respects its internal temporary memory limits, but allocations can be routed through RMM if configured. Default limits are:
- **<= 4 GiB GPU**: 512 MiB [faiss/gpu/StandardGpuResources.cpp:52-52]()
- **<= 8 GiB GPU**: 1024 MiB [faiss/gpu/StandardGpuResources.cpp:55-55]()
- **Max**: 1536 MiB [faiss/gpu/StandardGpuResources.cpp:58-58]()

Sources: [faiss/gpu/StandardGpuResources.cpp:43-59](), [faiss/gpu/GpuResources.h:165-168]()

---

## IVF Backend (CuvsIVF)

Faiss supports using cuVS as the engine for IVF-Flat and IVF-PQ via `CuvsIVFFlat` and `CuvsIVFPQ`. These provide an alternative to the native Faiss GPU kernels.

### Configuration
The `GpuDistanceParams` struct includes a `use_cuvs` flag. The function `should_use_cuvs()` determines if the backend is compatible with the hardware (requires Pascal architecture or newer, Compute Capability >= 7.0) [faiss/gpu/GpuDistance.cu:51-59]().

### Brute Force k-NN
When `USE_NVIDIA_CUVS` is defined, `GpuDistance.cu` can dispatch brute-force k-NN computations to `cuvs::neighbors::brute_force` [faiss/gpu/GpuDistance.cu:36-46]().

---

## Technical Reference

### Key Classes and Structures

| Faiss Class | cuVS Dependency | Description |
| :--- | :--- | :--- |
| `GpuIndexCagraConfig` | `cagra::index_params` | Configuration for graph degree and build algorithms [faiss/gpu/GpuIndexCagra.h:175-184](). |
| `IVFPQBuildCagraConfig` | `ivf_pq::index_params` | Tuning for the IVF-PQ graph builder (n_lists, pq_bits, etc.) [faiss/gpu/GpuIndexCagra.h:58-126](). |
| `StandardGpuResourcesImpl` | `raft::device_resources` | Owner of RAFT handles and RMM resources [faiss/gpu/StandardGpuResources.cpp:92-107](). |

### File Summary
- `faiss/gpu/GpuIndexCagra.cu`: High-level Faiss Index implementation [faiss/gpu/GpuIndexCagra.cu:1-30]().
- `faiss/gpu/impl/CuvsCagra.cu`: Wrapper for cuVS CAGRA C++ API [faiss/gpu/impl/CuvsCagra.cu:1-36]().
- `faiss/gpu/impl/BinaryCuvsCagra.cu`: specialized implementation for Hamming distance [faiss/gpu/impl/BinaryCuvsCagra.cu:1-37]().
- `cmake/thirdparty/fetch_rapids.cmake`: Dependency management for RAPIDS [cmake/thirdparty/fetch_rapids.cmake:1-26]().

Sources: [faiss/gpu/GpuIndexCagra.h:1-184](), [faiss/gpu/StandardGpuResources.cpp:1-178](), [faiss/gpu/GpuDistance.cu:1-59]()

---

# Page: ROCm Support

# ROCm Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/build_cmake/action.yml](.github/actions/build_cmake/action.yml)
- [.github/actions/build_conda/action.yml](.github/actions/build_conda/action.yml)
- [conda/conda_build_config.yaml](conda/conda_build_config.yaml)
- [conda/faiss-gpu-cuvs/meta.yaml](conda/faiss-gpu-cuvs/meta.yaml)
- [conda/faiss-gpu/meta.yaml](conda/faiss-gpu/meta.yaml)
- [conda/faiss/meta.yaml](conda/faiss/meta.yaml)
- [faiss/gpu/hipify.sh](faiss/gpu/hipify.sh)
- [faiss/gpu/impl/GpuScalarQuantizer.cuh](faiss/gpu/impl/GpuScalarQuantizer.cuh)
- [faiss/gpu/impl/L2Norm.cu](faiss/gpu/impl/L2Norm.cu)
- [faiss/gpu/impl/L2Norm.cuh](faiss/gpu/impl/L2Norm.cuh)
- [faiss/gpu/utils/ConversionOperators.cuh](faiss/gpu/utils/ConversionOperators.cuh)
- [faiss/gpu/utils/Float16.cuh](faiss/gpu/utils/Float16.cuh)
- [faiss/gpu/utils/MathOperators.cuh](faiss/gpu/utils/MathOperators.cuh)
- [faiss/gpu/utils/MatrixMult-inl.cuh](faiss/gpu/utils/MatrixMult-inl.cuh)

</details>



Faiss includes support for AMD GPUs through the ROCm (Radeon Open Compute) platform. This page documents how ROCm support is implemented, how to build Faiss with ROCm enabled, and the architecture of the ROCm integration.

For information about GPU acceleration on NVIDIA GPUs, see [GPU Architecture and Memory Management](#6.1). For cuVS backend integration on NVIDIA GPUs, see [6.3. cuVS Backend Integration]().

## Overview

ROCm support in Faiss enables GPU-accelerated index operations on AMD GPUs by translating CUDA code to HIP (Heterogeneous-Interface for Portability). The implementation reuses the existing GPU index implementations with minimal modifications through automatic code translation and conditional compilation using the `USE_AMD_ROCM` macro [faiss/gpu/utils/MatrixMult-inl.cuh:23-24]().

**Current Status**: ROCm support is functional for building and testing. CI pipelines currently target ROCm version 6.2 [.github/actions/build_cmake/action.yml:107-108]().

**Key Implementation Strategy**:
- **Hipification**: Uses `hipify-perl` to convert `.cu` and `.cuh` files to `.hip` and `.cuh` equivalents [faiss/gpu/hipify.sh:50-60]().
- **Abstraction**: Uses templated wrappers (e.g., `Math<T>`, `GetCudaType<T>`) to unify math operations across CUDA and ROCm backends [faiss/gpu/utils/MatrixMult-inl.cuh:20-46]().

Sources: [.github/actions/build_cmake/action.yml:107-108](), [faiss/gpu/hipify.sh:1-60](), [faiss/gpu/utils/MatrixMult-inl.cuh:20-46]()

## Build Configuration

### CMake Integration

ROCm support is controlled by the `FAISS_ENABLE_ROCM` CMake option. When enabled alongside `FAISS_ENABLE_GPU`, the build system switches from CUDA to HIP compilation paths [.github/actions/build_cmake/action.yml:148-153]().

### Required Build Dependencies

When building with ROCm support, the following system dependencies are typically required in the environment:

| Dependency | Purpose | CI Package Example |
|------------|---------|--------------|
| ROCm Dev | Core development headers and HIP compiler | `rocm-dev6.2` |
| ROCm Utils | ROCm management utilities | `rocm-utils6.2` |
| ROCm Libs | Runtime libraries (hipBLAS, etc.) | `rocm-libs6.2` |
| Kmod/Wget | System utilities for driver/repo management | `kmod`, `wget` |

Sources: [.github/actions/build_cmake/action.yml:95-121]()

## Code Translation via hipify.sh

### Translation Process

Faiss uses a `hipify.sh` script to automatically convert CUDA code to HIP code. This script creates a temporary copy of the GPU directory, applies regex-based fixes for inaccurate conversions (like bfloat16 types), and runs `hipify-perl` [faiss/gpu/hipify.sh:10-60]().

**Hipification Logic Flow**

Title: Faiss Hipification Workflow
```mermaid
graph TD
    subgraph "Source Preparation"
        A["faiss/gpu/ (CUDA)"] --> B["Create gpu-tmp/"]
        B --> C["Fix bfloat16 types<br/>__nv_bfloat16 -> __hip_bfloat16"]
    end

    subgraph "Translation Phase"
        C --> D["hipify-perl parallel execution"]
        D --> E["Rename .cu to .hip"]
    end

    subgraph "Post-Processing"
        E --> F["Replace thrust::cuda::par<br/>with thrust::hip::par"]
        F --> G["Adjust header paths<br/>hipblas/hipblas.h"]
        G --> H["Update faiss/gpu/ with translated files"]
    end
```

Sources: [faiss/gpu/hipify.sh:10-114]()

### Library Mapping

The translation maintains API compatibility by remapping CUDA-specific libraries to their ROCm counterparts. For example, GEMM operations are dispatched to `hipblasGemmEx` instead of `cublasGemmEx` when `USE_AMD_ROCM` is defined [faiss/gpu/utils/MatrixMult-inl.cuh:85-112]().

**GEMM Dispatch Example**

| Feature | CUDA Path | ROCm Path |
|---------|-----------|-----------|
| Data Type | `cudaDataType_t` | `hipDataTypeCompat` |
| Handle | `cublasHandle_t` | `hipblasHandle_t` |
| Single GEMM | `cublasSgemmEx` | `hipblasGemmEx` |
| Batched GEMM | `cublasGemmStridedBatchedEx` | `hipblasGemmStridedBatchedEx` |

Sources: [faiss/gpu/utils/MatrixMult-inl.cuh:23-46](), [faiss/gpu/utils/MatrixMult-inl.cuh:85-112](), [faiss/gpu/utils/MatrixMult-inl.cuh:193-224]()

## GPU Kernel Adaptations

To support both architectures, Faiss utilizes abstraction layers for low-level GPU operations.

### Math and Type Abstractions

Kernels use templated `Math<T>` structs and `ConvertTo<T>` operators to ensure code remains identical across platforms while utilizing platform-specific intrinsics (like `__hadd` for CUDA vs HIP equivalents) [faiss/gpu/utils/MathOperators.cuh:22-45]().

**Kernel Entity Relationship**

Title: GPU Kernel Abstraction Layer
```mermaid
classDiagram
    class Math_T_ {
        +add(a, b)
        +mul(a, b)
        +reduceAdd(v)
    }
    class ConvertTo_T_ {
        +to(val)
    }
    class Codec_QT_Dim_ {
        +encode(data, vec, d, v)
        +decode(data, vec, d, out)
    }
    
    Math_T_ <|-- Math_float_
    Math_T_ <|-- Math_half_
    Codec_QT_Dim_ ..> Math_T_ : Uses for math
    Codec_QT_Dim_ ..> ConvertTo_T_ : Uses for type casting
```

Sources: [faiss/gpu/utils/MathOperators.cuh:22-260](), [faiss/gpu/impl/GpuScalarQuantizer.cuh:63-133](), [faiss/gpu/impl/L2Norm.cu:33-144]()

### Floating Point Support

Faiss explicitly manages half-precision (`fp16`) and brain-floating-point (`bf16`) support for ROCm. The `FAISS_USE_FULL_BFLOAT16` macro is automatically defined when `USE_AMD_ROCM` is present [faiss/gpu/utils/Float16.cuh:19-22]().

Sources: [faiss/gpu/utils/Float16.cuh:19-30]()

## Build System Integration

### GitHub Actions CI Configuration

The CI pipeline for ROCm performs specific setup steps that differ from standard CUDA builds:
1. **Repository Setup**: Adds the Radeon repository and installs `rocm-dev`, `rocm-utils`, and `rocm-libs` [.github/actions/build_cmake/action.yml:109-120]().
2. **Symlinking**: Manually symlinks system libraries (like `libc.so.6` and `libpthread.so.0`) to locations expected by the HIP compiler [.github/actions/build_cmake/action.yml:129-137]().
3. **Accelerator Emulation**: Fakes the presence of MI200-class accelerators (`gfx90a`) for the build environment [.github/actions/build_cmake/action.yml:122-123]().

Sources: [.github/actions/build_cmake/action.yml:109-137]()

### Conda Packaging

While Faiss provides robust Conda recipes for CPU and NVIDIA GPU (including cuVS variants), ROCm support is currently focused on source builds. The standard `faiss-gpu` and `faiss-gpu-cuvs` recipes target `cudatoolkit` versions [conda/faiss-gpu/meta.yaml:9-18](), [conda/faiss-gpu-cuvs/meta.yaml:9-12]().

Sources: [conda/faiss-gpu/meta.yaml:9-18](), [conda/faiss-gpu-cuvs/meta.yaml:9-12]()

## Testing Configuration

### C++ and Python Tests

Tests are executed via `make test` in the build directory [.github/actions/build_cmake/action.yml:168](). For ROCm, performance benchmarks are typically skipped in standard CI runs to focus on functional correctness [.github/actions/build_cmake/action.yml:171]().

### PyTorch Integration

ROCm-enabled Faiss can interoperate with PyTorch. However, in ROCm CI environments, PyTorch is often installed via `pip` rather than `conda` to ensure the ROCm-enabled variant of PyTorch is used, as Conda support for ROCm PyTorch varies [.github/actions/build_cmake/action.yml:86-88]().

Sources: [.github/actions/build_cmake/action.yml:86-88](), [.github/actions/build_cmake/action.yml:168-171]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c_api/AutoTune_c.cpp](c_api/AutoTune_c.cpp)
- [c_api/AutoTune_c.h](c_api/AutoTune_c.h)
- [c_api/IndexBinary_c.cpp](c_api/IndexBinary_c.cpp)
- [c_api/IndexBinary_c.h](c_api/IndexBinary_c.h)
- [c_api/IndexHNSW_c.cpp](c_api/IndexHNSW_c.cpp)
- [c_api/IndexHNSW_c.h](c_api/IndexHNSW_c.h)
- [faiss/AutoTune.cpp](faiss/AutoTune.cpp)
- [faiss/AutoTune.h](faiss/AutoTune.h)
- [faiss/Clustering.cpp](faiss/Clustering.cpp)
- [faiss/Clustering.h](faiss/Clustering.h)
- [faiss/IVFlib.cpp](faiss/IVFlib.cpp)
- [faiss/IVFlib.h](faiss/IVFlib.h)
- [faiss/IndexReplicas.cpp](faiss/IndexReplicas.cpp)
- [faiss/IndexRowwiseMinMax.cpp](faiss/IndexRowwiseMinMax.cpp)
- [faiss/IndexShards.cpp](faiss/IndexShards.cpp)
- [faiss/IndexShardsIVF.cpp](faiss/IndexShardsIVF.cpp)
- [faiss/MetaIndexes.cpp](faiss/MetaIndexes.cpp)
- [faiss/VectorTransform.cpp](faiss/VectorTransform.cpp)
- [faiss/VectorTransform.h](faiss/VectorTransform.h)
- [faiss/clone_index.cpp](faiss/clone_index.cpp)
- [faiss/utils/random.h](faiss/utils/random.h)
- [tests/test_ivflib.py](tests/test_ivflib.py)

</details>



**Purpose**: This page covers advanced Faiss features and utilities that extend beyond basic index usage. These include ID mapping, hyper-parameter auto-tuning, clustering variants, manual IVF manipulation, and utilities for large-scale deployment.

**Scope**: This page is a **PARENT** page providing a high-level overview of advanced subsystems. For technical details, see the following child pages:
- [ID Mapping System](#7.1) — Managing external IDs with `IndexIDMap` and `DirectMap`.
- [Dataset Management](#7.2) — Utilities for loading standard benchmarks (SIFT, GIST) and HDF5 support.
- [IVF Tools and Utilities](#7.3) — Advanced IVF manipulation, `AutoTune`, and `Clustering`.
- [C API](#7.4) — The pure C interface for FFI bindings (Rust, Julia, etc.).
- [Large-Scale Deployment](#7.5) — Patterns for on-disk indexes and distributed search.

## ID Mapping and Translation

Faiss indexes typically use internal sequential IDs (`0` to `ntotal-1`). The `IndexIDMap` and `IndexIDMap2` classes act as decorators to allow users to provide their own 64-bit integer IDs.

### ID Mapping Hierarchy

```mermaid
graph TD
    subgraph "Meta Indexes"
        IDMAP["IndexIDMap<br/>faiss::IndexIDMap"]
        IDMAP2["IndexIDMap2<br/>faiss::IndexIDMap2"]
    end

    subgraph "Core Functionality"
        ADD_WITH_IDS["add_with_ids(n, x, ids)<br/>Store external IDs"]
        RECONSTRUCT["reconstruct(id, x)<br/>O(n) for IDMap, O(1) for IDMap2"]
    end

    subgraph "Cloning Logic"
        CLONE["clone_IndexIDMap()<br/>faiss/clone_index.cpp:128-133"]
    end

    IDMAP --> ADD_WITH_IDS
    IDMAP2 --> ADD_WITH_IDS
    IDMAP2 --> RECONSTRUCT
    IDMAP --> CLONE
    IDMAP2 --> CLONE
```

**Sources**: [faiss/IndexIDMap.h:1-10](), [faiss/clone_index.cpp:128-133]()

For details on the relationship between internal and user-provided IDs, see [ID Mapping System](#7.1).

## Hyper-parameter Auto-tuning

The `AutoTune` subsystem provides tools to find the optimal balance between search speed and accuracy (recall). It uses `OperatingPoints` to track Pareto-optimal configurations.

### AutoTune Architecture

```mermaid
graph TB
    subgraph "Evaluation Criteria"
        CRIT["AutoTuneCriterion<br/>faiss/AutoTune.cpp:36-37"]
        RECALL["OneRecallAtRCriterion<br/>faiss/AutoTune.cpp:52-53"]
        INTER["IntersectionCriterion<br/>faiss/AutoTune.cpp:75-76"]
    end

    subgraph "Optimization Engine"
        OP["OperatingPoints<br/>faiss/AutoTune.cpp:97-98"]
        ADD_PT["add(perf, time, key)<br/>faiss/AutoTune.cpp:110-114"]
        PARETO["optimal_pts<br/>Pareto-optimal set"]
    end

    subgraph "Visualization"
        GNU["all_to_gnuplot()<br/>faiss/AutoTune.cpp:189-190"]
    end

    CRIT --> RECALL
    CRIT --> INTER
    RECALL --> ADD_PT
    INTER --> ADD_PT
    ADD_PT --> PARETO
    PARETO --> GNU
```

**Sources**: [faiss/AutoTune.cpp:36-114](), [faiss/AutoTune.h:1-20]()

For details on parameter optimization, see [IVF Tools and Utilities](#7.3).

## Advanced Clustering

Faiss provides a robust k-means implementation in the `Clustering` class, supporting spherical clustering (for inner product), weighted points, and progressive dimensions.

### Clustering Workflow

| Feature | Description | Implementation |
|---------|-------------|----------------|
| **Spherical** | Normalizes centroids to unit length | `spherical = true` [faiss/Clustering.cpp:37-39]() |
| **Subsampling** | Trains on a subset of data to save memory | `subsample_training_set` [faiss/Clustering.cpp:71-121]() |
| **Splitting** | Handles empty clusters by splitting large ones | `split_clusters` [faiss/Clustering.cpp:218-224]() |
| **1D Clustering** | Exact algorithm for one-dimensional data | `Clustering1D` [faiss/Clustering.h:154-155]() |

**Sources**: [faiss/Clustering.cpp:31-224](), [faiss/Clustering.h:100-148]()

For details on clustering variants and `kmeans1d`, see [IVF Tools and Utilities](#7.3).

## IVF Manipulation and Utilities

The `IVFlib` provides low-level tools for merging, sharding, and inspecting Inverted File (IVF) indexes.

- **Merging**: `merge_into` combines two compatible IVF indexes [faiss/IVFlib.cpp:104-114]().
- **Sharding**: `IndexShards` distributes search across multiple sub-indexes, often used for multi-GPU or multi-threaded CPU search [faiss/IndexShards.cpp:48-53]().
- **Centroid Search**: `search_centroid` finds the nearest coarse quantizer ID for a query [faiss/IVFlib.cpp:116-130]().

**Sources**: [faiss/IVFlib.cpp:8-130](), [faiss/IndexShards.cpp:48-203]()

For details on `ivf_tools` and index manipulation, see [IVF Tools and Utilities](#7.3).

## C API

Faiss includes a pure C interface (`libfaiss_c.so`) to facilitate integration with languages that support C FFI. This layer wraps C++ classes into C structs and handles error propagation via return codes.

- **Naming**: Functions follow the `faiss_ClassName_methodName` convention.
- **Error Handling**: Functions return `int` error codes; `faiss_get_last_error()` retrieves the message.
- **GPU Support**: Includes a dedicated C API for GPU resources and indexes.

For details on FFI bindings, see [C API](#7.4).

## Large-Scale Deployment

When datasets exceed RAM, Faiss supports on-disk storage and distributed patterns.

- **On-Disk IVF**: `OnDiskInvertedLists` allows storing trillions of vectors on SSD via memory mapping.
- **IndexReplicas**: Scales search throughput by replicating the same index across multiple threads or GPUs [faiss/IndexReplicas.cpp:29-30]().
- **Rowwise Quantization**: `IndexRowwiseMinMax` provides a memory-efficient wrapper for float16 scaling [faiss/IndexRowwiseMinMax.cpp:53-58]().

**Sources**: [faiss/IndexReplicas.cpp:29-201](), [faiss/IndexRowwiseMinMax.cpp:8-58]()

For details on scaling strategies, see [Large-Scale Deployment](#7.5).

---

# Page: ID Mapping System

# ID Mapping System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [faiss/Index2Layer.cpp](faiss/Index2Layer.cpp)
- [faiss/IndexAdditiveQuantizerFastScan.cpp](faiss/IndexAdditiveQuantizerFastScan.cpp)
- [faiss/IndexBinary.h](faiss/IndexBinary.h)
- [faiss/IndexBinaryFlat.cpp](faiss/IndexBinaryFlat.cpp)
- [faiss/IndexBinaryFromFloat.cpp](faiss/IndexBinaryFromFloat.cpp)
- [faiss/IndexBinaryHash.cpp](faiss/IndexBinaryHash.cpp)
- [faiss/IndexBinaryIVF.cpp](faiss/IndexBinaryIVF.cpp)
- [faiss/IndexIDMap.cpp](faiss/IndexIDMap.cpp)
- [faiss/IndexIDMap.h](faiss/IndexIDMap.h)
- [faiss/IndexLSH.cpp](faiss/IndexLSH.cpp)
- [faiss/IndexLattice.cpp](faiss/IndexLattice.cpp)
- [faiss/invlists/BlockInvertedLists.cpp](faiss/invlists/BlockInvertedLists.cpp)
- [faiss/invlists/BlockInvertedLists.h](faiss/invlists/BlockInvertedLists.h)
- [faiss/invlists/DirectMap.cpp](faiss/invlists/DirectMap.cpp)
- [faiss/invlists/InvertedLists.cpp](faiss/invlists/InvertedLists.cpp)
- [faiss/invlists/InvertedLists.h](faiss/invlists/InvertedLists.h)
- [faiss/invlists/InvertedListsIOHook.cpp](faiss/invlists/InvertedListsIOHook.cpp)
- [faiss/invlists/OnDiskInvertedLists.cpp](faiss/invlists/OnDiskInvertedLists.cpp)
- [faiss/invlists/OnDiskInvertedLists.h](faiss/invlists/OnDiskInvertedLists.h)
- [tests/test_merge_index.py](tests/test_merge_index.py)

</details>



The ID Mapping System enables indexes to support arbitrary user-provided IDs instead of sequential internal IDs. This wrapper-based system translates between external (user-provided) IDs and internal (sequential) IDs used by the underlying index implementation, allowing applications to use their own ID schemes while maintaining compatibility with all Faiss index types.

For information about the DirectMap system used within IVF indexes for ID-to-vector reconstruction, see the Inverted Lists System documentation ([3.5]()). For composite indexes in general, see [5.8]().

## Core Concepts

### Internal vs External ID Spaces

Faiss indexes internally use **sequential IDs** (0, 1, 2, ..., ntotal-1) to identify vectors. The ID Mapping System maintains a bidirectional translation:

| ID Space | Description | Usage |
|----------|-------------|-------|
| **Internal IDs** | Sequential integers starting at 0 | Used by underlying index for storage and internal operations |
| **External IDs** | Arbitrary user-provided `idx_t` values | Exposed to users in search results and API calls |
| **ID Map** | `std::vector<idx_t>` | Maps internal ID → external ID (always present) |
| **Reverse Map** | `std::unordered_map<idx_t, idx_t>` | Maps external ID → internal ID (IndexIDMap2 only) |

**Key constraint:** The value `-1` is reserved for "not found" in search results and should not be used as an external ID [faiss/IndexIDMap.cpp:201-202]().

Sources: [faiss/IndexIDMap.h:1-153](), [faiss/IndexIDMap.cpp:1-287]()

## Architecture Overview

The system is built on a template hierarchy that supports both standard `Index` (float) and `IndexBinary` base classes.

```mermaid
graph TB
    subgraph "Template Hierarchy"
        IndexT["IndexT<br/>(Index or IndexBinary)"]
        IndexIDMapTemplate["IndexIDMapTemplate&lt;IndexT&gt;<br/>faiss/IndexIDMap.h:21<br/>• std::vector&lt;idx_t&gt; id_map<br/>• IndexT* index<br/>• bool own_fields"]
        IndexIDMap2Template["IndexIDMap2Template&lt;IndexT&gt;<br/>faiss/IndexIDMap.h:94<br/>• std::unordered_map&lt;idx_t, idx_t&gt; rev_map<br/>• construct_rev_map()"]
        
        IndexT --> IndexIDMapTemplate
        IndexIDMapTemplate --> IndexIDMap2Template
    end
    
    subgraph "Concrete Types"
        IndexIDMap["IndexIDMap<br/>(alias for IndexIDMapTemplate&lt;Index&gt;)"]
        IndexBinaryIDMap["IndexBinaryIDMap<br/>(alias for IndexIDMapTemplate&lt;IndexBinary&gt;)"]
        IndexIDMap2["IndexIDMap2<br/>(alias for IndexIDMap2Template&lt;Index&gt;)"]
        IndexBinaryIDMap2["IndexBinaryIDMap2<br/>(alias for IndexIDMap2Template&lt;IndexBinary&gt;)"]
        
        IndexIDMapTemplate -.instantiated as.-> IndexIDMap
        IndexIDMapTemplate -.instantiated as.-> IndexBinaryIDMap
        IndexIDMap2Template -.instantiated as.-> IndexIDMap2
        IndexIDMap2Template -.instantiated as.-> IndexBinaryIDMap2
    end
    
    subgraph "Helper Classes"
        IDSelectorTranslated["IDSelectorTranslated<br/>faiss/IndexIDMap.h:130<br/>• const std::vector&lt;int64_t&gt;& id_map<br/>• const IDSelector* sel<br/>• is_member(idx_t id)"]
    end
    
    IndexIDMapTemplate -.uses.-> IDSelectorTranslated
```

Sources: [faiss/IndexIDMap.h:21-150](), [faiss/IndexIDMap.cpp:51-129]()

## IndexIDMap vs IndexIDMap2

`IndexIDMap` provides basic ID translation for `add` and `search` operations. It maintains only the forward mapping (internal → external) via the `id_map` vector [faiss/IndexIDMap.h:27-28]().

`IndexIDMap2` extends this with a `rev_map` (`std::unordered_map`) that enables reconstruction by external ID [faiss/IndexIDMap.h:98-115]().

```mermaid
graph LR
    subgraph "IndexIDMap (faiss/IndexIDMap.h:21)"
        IDM_Map["id_map vector<br/>[0] → external_id_0<br/>[1] → external_id_1"]
        IDM_Search["search()<br/>Translates labels<br/>internal → external"]
        IDM_Reconstruct["reconstruct(key)<br/>NOT SUPPORTED<br/>(uses internal IDs)"]
        
        IDM_Map --> IDM_Search
        IDM_Map -.x.-> IDM_Reconstruct
    end
    
    subgraph "IndexIDMap2 (faiss/IndexIDMap.h:94)"
        IDM2_Map["id_map vector<br/>[0] → external_id_0"]
        IDM2_RevMap["rev_map unordered_map<br/>external_id_0 → [0]"]
        IDM2_Search["search()<br/>Translates labels<br/>internal → external"]
        IDM2_Reconstruct["reconstruct(external_id)<br/>SUPPORTED<br/>Uses rev_map"]
        
        IDM2_Map --> IDM2_Search
        IDM2_RevMap --> IDM2_Reconstruct
        IDM2_Map -.synced with.-> IDM2_RevMap
    end
```

Sources: [faiss/IndexIDMap.h:19-124](), [faiss/IndexIDMap.cpp:170-203]()

## ID Translation Flow

### Add with IDs Operation

When vectors are added, they are first passed to the underlying index which assigns internal sequential IDs. The user-provided `xids` are then appended to the `id_map` vector [faiss/IndexIDMap.cpp:107-117]().

```mermaid
sequenceDiagram
    participant User
    participant IndexIDMapTemplate
    participant id_map as "id_map vector"
    participant index as "Underlying Index"
    
    User->>IndexIDMapTemplate: add_with_ids(n, x, xids)
    
    IndexIDMapTemplate->>index: add_ex(n, x, numeric_type)
    Note over index: Assigns internal IDs:<br/>[ntotal...ntotal+n-1]
    
    loop for each external ID in xids
        IndexIDMapTemplate->>id_map: push_back(xids[i])
    end
    
    IndexIDMapTemplate->>IndexIDMapTemplate: this->ntotal = index->ntotal
    IndexIDMapTemplate-->>User: Success
```

Sources: [faiss/IndexIDMap.cpp:107-129]()

### Search Operation

During search, the underlying index returns internal IDs. `IndexIDMap` then iterates through the result labels and replaces them with the corresponding external IDs from the `id_map` [faiss/IndexIDMap.cpp:198-202]().

```mermaid
sequenceDiagram
    participant User
    participant IndexIDMapTemplate
    participant IDSelectorTranslated
    participant index as "Underlying Index"
    participant id_map as "id_map vector"
    
    User->>IndexIDMapTemplate: search(n, x, k, distances, labels, params)
    
    alt params contains IDSelector
        IndexIDMapTemplate->>IDSelectorTranslated: Create with id_map & params->sel
        IndexIDMapTemplate->>IndexIDMapTemplate: Temporarily replace params->sel via ScopedSelChange
    end
    
    IndexIDMapTemplate->>index: search_ex(n, x, numeric_type, k, distances, labels, params)
    Note over index: Returns internal IDs:<br/>[3, 5, 8, ...]
    
    loop for each label in labels
        alt label >= 0
            IndexIDMapTemplate->>id_map: labels[i] = id_map[labels[i]]
        else label < 0
            IndexIDMapTemplate->>IndexIDMapTemplate: Keep as -1 (not found)
        end
    end
    
    IndexIDMapTemplate-->>User: distances, labels (external IDs)
```

Sources: [faiss/IndexIDMap.cpp:170-203](), [faiss/IndexIDMap.h:130-150]()

## ID Selector Translation

The `IDSelectorTranslated` class enables filtering operations (like `remove_ids`) to work with external IDs while the underlying index operates on internal IDs [faiss/IndexIDMap.h:130-150]().

```mermaid
graph TB
    subgraph "User Context"
        UserSelector["IDSelector with<br/>external ID logic<br/>is_member(external_id)"]
    end
    
    subgraph "IDSelectorTranslated (faiss/IndexIDMap.h:130)"
        Wrapper["IDSelectorTranslated<br/>• const vector&lt;idx_t&gt;& id_map<br/>• const IDSelector* sel"]
        IsMember["is_member(internal_id)<br/>faiss/IndexIDMap.h:147<br/>returns sel->is_member(id_map[internal_id])"]
        
        Wrapper --> IsMember
    end
    
    subgraph "Underlying Index"
        IndexOp["Index::remove_ids(sel)<br/>Uses internal IDs"]
    end
    
    UserSelector --> Wrapper
    IsMember --> IndexOp
```

Sources: [faiss/IndexIDMap.h:130-150](), [faiss/IndexIDMap.cpp:151-165]()

## DirectMap in IVF Indexes

While `IndexIDMap` is a general wrapper, IVF indexes use a specialized `DirectMap` to provide $O(1)$ mapping from external IDs to their location in the inverted lists [faiss/invlists/DirectMap.h:20](). This is essential for `reconstruct` and `update_entry` operations in IVF [faiss/IndexBinaryIVF.cpp:169-172]().

### DirectMap Types
*   **NoMap**: No direct access supported [faiss/invlists/DirectMap.cpp:22]().
*   **Array**: Uses a vector where index is the ID and value is a packed `(list_no, offset)` [faiss/invlists/DirectMap.cpp:42-43]().
*   **Hashtable**: Uses an `unordered_map` for non-sequential IDs [faiss/invlists/DirectMap.cpp:44-45]().

Sources: [faiss/invlists/DirectMap.cpp:24-65](), [faiss/invlists/DirectMap.h:20-60]()

## API Methods

### Core Operations

| Method | IndexIDMap | IndexIDMap2 | Description |
|--------|------------|-------------|-------------|
| `add_with_ids` | ✓ | ✓ | Add vectors with external IDs [faiss/IndexIDMap.cpp:107]() |
| `add` | ✗ Throws | ✗ Throws | Not supported - use `add_with_ids` [faiss/IndexIDMap.cpp:72]() |
| `search` | ✓ | ✓ | Search and return external IDs [faiss/IndexIDMap.cpp:206]() |
| `range_search`| ✓ | ✓ | Range search with external IDs [faiss/IndexIDMap.cpp:224]() |
| `remove_ids` | ✓ | ✓ | Remove by external ID selector [faiss/IndexIDMap.cpp:248]() |
| `reconstruct` | ✗ | ✓ | Reconstruct by external ID [faiss/IndexIDMap.h:115]() |
| `reset` | ✓ | ✓ | Clears id_map and underlying index [faiss/IndexIDMap.cpp:100]() |

Sources: [faiss/IndexIDMap.h:21-124](), [faiss/IndexIDMap.cpp:51-287]()

### Implementation Details

*   **Parallel Translation**: Search label translation is parallelized using `#pragma omp parallel for` [faiss/IndexIDMap.cpp:199]().
*   **Ownership**: The `own_fields` flag determines if the wrapper deletes the sub-index in its destructor [faiss/IndexIDMap.h:26]().
*   **Numeric Type Conversion**: The system supports `Float32` and `UInt8` components via `component_t_to_numeric` [faiss/IndexIDMap.cpp:37-45]().

Sources: [faiss/IndexIDMap.cpp:37-45](), [faiss/IndexIDMap.cpp:199-202](), [faiss/IndexIDMap.h:26]()

---

# Page: Dataset Management

# Dataset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchs/bench_fw/benchmark.py](benchs/bench_fw/benchmark.py)
- [benchs/bench_fw/benchmark_io.py](benchs/bench_fw/benchmark_io.py)
- [benchs/bench_fw/descriptors.py](benchs/bench_fw/descriptors.py)
- [benchs/bench_fw/index.py](benchs/bench_fw/index.py)
- [benchs/bench_fw/optimize.py](benchs/bench_fw/optimize.py)
- [benchs/bench_fw/utils.py](benchs/bench_fw/utils.py)
- [benchs/bench_fw_codecs.py](benchs/bench_fw_codecs.py)
- [benchs/bench_fw_ivf.py](benchs/bench_fw_ivf.py)
- [benchs/bench_fw_notebook.ipynb](benchs/bench_fw_notebook.ipynb)
- [benchs/bench_fw_optimize.py](benchs/bench_fw_optimize.py)
- [benchs/bench_fw_range.py](benchs/bench_fw_range.py)
- [benchs/bench_hybrid_cpu_gpu.py](benchs/bench_hybrid_cpu_gpu.py)
- [contrib/datasets.py](contrib/datasets.py)
- [contrib/evaluation.py](contrib/evaluation.py)
- [contrib/exhaustive_search.py](contrib/exhaustive_search.py)
- [contrib/ivf_tools.py](contrib/ivf_tools.py)
- [contrib/vecs_io.py](contrib/vecs_io.py)
- [faiss/gpu/test/test_contrib_gpu.py](faiss/gpu/test/test_contrib_gpu.py)
- [tests/test_contrib.py](tests/test_contrib.py)

</details>



This page documents the dataset management utilities in `faiss.contrib.datasets`, which provide abstractions for working with benchmark datasets, synthetic data generation, and ground truth computation. These utilities are primarily used for testing, benchmarking, and evaluating index performance.

For information about the IVF tools that manipulate index structures, see [IVF Tools and Utilities](#7.3). For general evaluation metrics and comparison utilities, see the `faiss.contrib.evaluation` module in [Contrib Modules](#4.5).

## Overview

The dataset management system provides three key capabilities:

1.  **Dataset Abstraction**: A unified interface (`Dataset` class) for accessing training vectors, database vectors, queries, and ground truth results.
2.  **Standard Benchmarks**: Pre-configured classes for well-known datasets (SIFT1M, BigANN, Deep1B, etc.).
3.  **Ground Truth Computation**: Efficient computation of exact search results on datasets too large to fit in memory.
4.  **Benchmarking Framework Integration**: Integration with `bench_fw` for automated performance measurement and Pareto optimization.

Sources: [contrib/datasets.py:16-73](), [benchs/bench_fw/descriptors.py:57-126]()

## Dataset Base Class

### Core Interface

The `Dataset` abstract class defines a standard interface for all datasets in Faiss:

```mermaid
classDiagram
    class Dataset {
        +int d
        +string metric
        +int nq
        +int nb
        +int nt
        +get_queries() ndarray
        +get_train(maxtrain) ndarray
        +get_database() ndarray
        +database_iterator(bs, split) Iterator
        +get_groundtruth(k) ndarray
        +get_groundtruth_range(thresh) tuple
        +check_sizes() void
        +__str__() string
    }
    
    class SyntheticDataset {
        +ndarray xt
        +ndarray xb
        +ndarray xq
        +int seed
        +__init__(d, nt, nb, nq, metric, seed)
    }
    
    class DatasetSIFT1M {
        +string basedir
        +__init__()
    }
    
    class DatasetBigANN {
        +int nb_M
        +string basedir
        +__init__(nb_M)
    }
    
    Dataset <|-- SyntheticDataset
    Dataset <|-- DatasetSIFT1M
    Dataset <|-- DatasetBigANN
```

**Key Attributes:**
*   `d`: Vector dimensionality [contrib/datasets.py:21]().
*   `metric`: Distance metric (`'L2'` or `'IP'`) [contrib/datasets.py:22]().
*   `nq`: Number of query vectors [contrib/datasets.py:23]().
*   `nb`: Number of database vectors [contrib/datasets.py:24]().
*   `nt`: Number of training vectors [contrib/datasets.py:25]().

**Key Methods:**
*   `get_queries()`: Returns query vectors as `(nq, d)` array [contrib/datasets.py:27-29]().
*   `get_database()`: Returns database vectors as `(nb, d)` array [contrib/datasets.py:35-37]().
*   `get_train(maxtrain)`: Returns up to `maxtrain` training vectors [contrib/datasets.py:31-33]().
*   `database_iterator(bs, split)`: Returns iterator over database in batches of size `bs`. Supports sharding via `split=(nsplit, rank)` [contrib/datasets.py:39-51]().
*   `get_groundtruth(k)`: Returns ground truth k-NN results as `(nq, k)` array [contrib/datasets.py:53-55]().

Sources: [contrib/datasets.py:16-73]()

## Synthetic Dataset Generation

### SyntheticDataset Class

The `SyntheticDataset` class generates non-trivial synthetic data for testing. It avoids completely random data by projecting low-dimensional Gaussian noise into a higher-dimensional space with non-linear transformations [contrib/datasets.py:75-92]().

```mermaid
graph TB
    Seed["RandomState(seed)"] --> Gauss["Generate n × d1<br/>Gaussian vectors (d1=10)"]
    Gauss --> Project["Linear projection<br/>to d dimensions"]
    Project --> Scale["Element-wise scaling<br/>(random factors 0.1 to 4.1)"]
    Scale --> Sine["sin() nonlinearity"]
    Sine --> Split["Split into xt, xb, xq"]
    
    Split --> xt["Training set (nt)"]
    Split --> xb["Database (nb)"]
    Split --> xq["Queries (nq)"]
```

**Key Properties:**
*   **Intrinsic Dimensionality**: Data lies on a `d1=10` dimensional manifold (where `d1 << d`) [contrib/datasets.py:83]().
*   **Nonlinearity**: `sin()` transformation creates non-linear structure [contrib/datasets.py:91]().
*   **Reproducibility**: Fixed `seed` ensures deterministic generation [contrib/datasets.py:85]().

Sources: [contrib/datasets.py:75-113](), [tests/test_contrib.py:79-104]()

## Standard Benchmark Datasets

### Dataset Registry

The `dataset_from_name()` function (used in `BenchmarkIO`) provides convenient access to standard datasets [benchs/bench_fw/benchmark_io.py:134-136]().

| Dataset String | Class | Size Options | Dimensionality |
| :--- | :--- | :--- | :--- |
| `sift1M` | `DatasetSIFT1M` | 1M fixed | 128 |
| `bigann1M` to `bigann1B` | `DatasetBigANN` | 1M to 1B | 128 |
| `deep1M` | `DatasetDeep1B` | 1M to 1B | 96 |

Sources: [contrib/datasets.py:139-212](), [benchs/bench_fw/benchmark_io.py:127-151]()

### Dataset Base Directory Configuration

Datasets are searched in specific local paths. Users can override this with `set_dataset_basedir(path)` [contrib/datasets.py:134-136]().

```mermaid
graph TD
    Search["dataset_basedir search"] --> Path1["/datasets01/simsearch/041218/"]
    Search --> Path2["/mnt/vol/gfsai-flash3-east/ai-group/datasets/simsearch/"]
    Search --> Path3["/home/{username}/simsearch/data/"]
    Search --> Path4["./data/"]
    
    Path1 --> Found{"Path exists?"}
    Path2 --> Found
    Path3 --> Found
    Path4 --> Found
    
    Found -->|Yes| Use["Use as dataset_basedir"]
    Found -->|No| Continue["Try next path"]
```

Sources: [contrib/datasets.py:121-136]()

## Vector I/O Utilities

### File Format Support

The `contrib.vecs_io` module provides readers for standard vector file formats used in the ANN community (SIFT, GIST, etc.) [contrib/vecs_io.py:10-13]().

| Function | Format | Mode | Return Type |
| :--- | :--- | :--- | :--- |
| `fvecs_read` | `.fvecs` | Load | `float32` ndarray |
| `ivecs_read` | `.ivecs` | Load | `int32` ndarray |
| `fvecs_mmap` | `.fvecs` | MMap | `float32` memmap |
| `bvecs_mmap` | `.bvecs` | MMap | `uint8` memmap |
| `bvecs_iter` | `.bvecs` | Iterator | `uint8` generator |

Sources: [contrib/vecs_io.py:16-63]()

### Chunked File Iteration

The `bvecs_iter_chunked()` function handles datasets split across multiple files, common in large-scale benchmarks like DINO10B [contrib/vecs_io.py:82-97]().

```mermaid
sequenceDiagram
    participant C as Client
    participant I as bvecs_iter_chunked
    participant F as File System
    
    C->>I: Iterate batches
    I->>F: Scan chunk_XXXX.bvecs
    I->>I: Verify sequence (no gaps)
    loop For each Chunk
        I->>F: mmap(chunk_N)
        loop While batch_size available
            I->>C: yield batch
        end
        I->>I: Buffer remainder
    end
```

Sources: [contrib/vecs_io.py:99-179]()

## Ground Truth Computation

### Exact KNN on Large Datasets

The `knn_ground_truth()` function computes exact k-NN results for datasets that don't fit in memory by processing them in blocks [contrib/exhaustive_search.py:15-19]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        A["Load Query Vectors"]
        B["Iterate Database in Blocks"]
        C["Compute Batch Top-K"]
        D["Merge into Global Top-K"]
    end

    subgraph "Code Entity Space"
        xq["xq (ndarray)"]
        db_iter["db_iterator (generator)"]
        rh["faiss.ResultHeap"]
        flat["faiss.IndexFlat"]
        gpu["faiss.index_cpu_to_all_gpus"]
    end

    A --- xq
    B --- db_iter
    C --- flat
    D --- rh
```

**Implementation Details:**
*   Uses `faiss.ResultHeap` to maintain the best results found so far across all database blocks [contrib/exhaustive_search.py:24]().
*   Can be accelerated by setting `ngpu > 0`, which uses `index_cpu_to_all_gpus` to distribute the flat search [contrib/exhaustive_search.py:30-34]().
*   The `index.reset()` call after each batch ensures that memory usage for the index itself does not grow [contrib/exhaustive_search.py:44]().

Sources: [contrib/exhaustive_search.py:15-51](), [tests/test_contrib.py:53-59]()

### Range Search Ground Truth

The `range_ground_truth()` function computes exact range search results. Since GPU indexes do not support range search directly, it provides a `range_search_gpu()` helper that emulates it using k-NN search followed by a CPU fallback for queries that exceed the GPU's k-limit [contrib/exhaustive_search.py:59-72]().

Sources: [contrib/exhaustive_search.py:153-204]()

## Benchmarking Framework (bench_fw)

The `bench_fw` directory contains a high-level framework for managing experiments, datasets, and index configurations.

### Descriptor System

The framework uses "Descriptors" to define the experiment state without loading the actual data [benchs/bench_fw/descriptors.py:23-24]().

```mermaid
graph TD
    subgraph "Descriptor Hierarchy"
        DD["DatasetDescriptor<br/>(namespace, tablename, num_vectors)"]
        ID["IndexDescriptorClassic<br/>(factory, construction_params)"]
        KD["KnnDescriptor<br/>(k, distance_metric)"]
    end

    DD --> BIO["BenchmarkIO.get_dataset(DD)"]
    ID --> IB["IndexBase.get_index()"]
    
    subgraph "IO and Execution"
        BIO --> Data["numpy.ndarray"]
        IB --> Index["faiss.Index"]
    end
```

**Key Descriptor Types:**
*   **DatasetDescriptor**: Defines where data comes from (standard Faiss datasets, synthetic, or local files) [benchs/bench_fw/descriptors.py:57-126]().
*   **IndexDescriptorClassic**: Defines the index factory string and parameters for construction and search [benchs/bench_fw/descriptors.py:24-51]().

Sources: [benchs/bench_fw/descriptors.py:23-155](), [benchs/bench_fw/benchmark_io.py:127-171]()

### Benchmark Execution

The `Benchmark` class orchestrates the training, adding, and searching phases [benchs/bench_fw/benchmark.py:215-225]().

1.  **Training**: Uses `TrainOperator` to train the index on training vectors defined in the descriptor [benchs/bench_fw/benchmark.py:215-217]().
2.  **Adding**: Adds database vectors.
3.  **Searching**: Executes KNN or range search and computes metrics like `knn_intersection_measure` [benchs/bench_fw/index.py:18-21]().
4.  **Pareto Optimization**: The `optimizer` function iterates through `OperatingPoints` to find the best trade-offs between performance (e.g., recall) and cost (e.g., search time) [benchs/bench_fw/benchmark.py:78-112]().

Sources: [benchs/bench_fw/benchmark.py:78-112](), [benchs/bench_fw/index.py:49-130]()

---

# Page: IVF Tools and Utilities

# IVF Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchs/bench_hybrid_cpu_gpu.py](benchs/bench_hybrid_cpu_gpu.py)
- [c_api/AutoTune_c.cpp](c_api/AutoTune_c.cpp)
- [c_api/AutoTune_c.h](c_api/AutoTune_c.h)
- [c_api/IndexBinary_c.cpp](c_api/IndexBinary_c.cpp)
- [c_api/IndexBinary_c.h](c_api/IndexBinary_c.h)
- [c_api/IndexHNSW_c.cpp](c_api/IndexHNSW_c.cpp)
- [c_api/IndexHNSW_c.h](c_api/IndexHNSW_c.h)
- [contrib/datasets.py](contrib/datasets.py)
- [contrib/evaluation.py](contrib/evaluation.py)
- [contrib/exhaustive_search.py](contrib/exhaustive_search.py)
- [contrib/ivf_tools.py](contrib/ivf_tools.py)
- [contrib/vecs_io.py](contrib/vecs_io.py)
- [faiss/AutoTune.cpp](faiss/AutoTune.cpp)
- [faiss/AutoTune.h](faiss/AutoTune.h)
- [faiss/Clustering.cpp](faiss/Clustering.cpp)
- [faiss/Clustering.h](faiss/Clustering.h)
- [faiss/IVFlib.cpp](faiss/IVFlib.cpp)
- [faiss/IVFlib.h](faiss/IVFlib.h)
- [faiss/IndexReplicas.cpp](faiss/IndexReplicas.cpp)
- [faiss/IndexRowwiseMinMax.cpp](faiss/IndexRowwiseMinMax.cpp)
- [faiss/IndexShards.cpp](faiss/IndexShards.cpp)
- [faiss/IndexShardsIVF.cpp](faiss/IndexShardsIVF.cpp)
- [faiss/MetaIndexes.cpp](faiss/MetaIndexes.cpp)
- [faiss/VectorTransform.cpp](faiss/VectorTransform.cpp)
- [faiss/VectorTransform.h](faiss/VectorTransform.h)
- [faiss/clone_index.cpp](faiss/clone_index.cpp)
- [faiss/gpu/test/test_contrib_gpu.py](faiss/gpu/test/test_contrib_gpu.py)
- [faiss/utils/random.h](faiss/utils/random.h)
- [tests/test_contrib.py](tests/test_contrib.py)
- [tests/test_ivflib.py](tests/test_ivflib.py)

</details>



This page covers advanced utilities for manipulating Inverted File (IVF) indexes, primarily through the `faiss.contrib.ivf_tools` module and the `IVFlib` C++ library. These tools enable operations that bypass standard index APIs, including preassigned search/add operations, quantizer replacement, and inverted list manipulation.

For background on IVF indexes, see [Inverted File (IVF) Indexes](#5.2). For the underlying inverted lists abstraction, see [Inverted Lists System](#3.5). For ID mapping utilities, see [ID Mapping System](#7.1).

## Overview

The `ivf_tools` module and `IVFlib` provide low-level access to IVF index internals. These are particularly useful for custom quantization schemes, hybrid CPU/GPU architectures, and manual control over inverted list organization.

**Key Tools and Utilities:**

| Component | Purpose | Key Entities |
|-----------|---------|--------------|
| `ivf_tools` | Python-side IVF manipulation | `add_preassigned`, `replace_ivf_quantizer` |
| `IVFlib` | C++ IVF management & merging | `merge_into`, `search_centroid`, `extract_index_ivf` |
| `AutoTune` | Parameter optimization | `AutoTuneCriterion`, `OperatingPoints` |
| `Clustering` | Centroid training | `Clustering`, `Kmeans` |

**IVF Tools Architecture Diagram:**

```mermaid
graph TB
    subgraph "Standard IVF Workflow"
        INDEX_ADD["Index::add(xb)"]
        QUANT1["Internal Quantizer"]
        ASSIGN1["Compute Assignments"]
        STORE1["InvertedLists"]
        
        INDEX_ADD --> QUANT1
        QUANT1 --> ASSIGN1
        ASSIGN1 --> STORE1
    end
    
    subgraph "Preassigned Workflow (ivf_tools)"
        EXTERNAL_Q["External Quantizer"]
        COMPUTE_A["Compute Assignments"]
        ADD_PRE["add_preassigned()"]
        STORE2["InvertedLists"]
        
        EXTERNAL_Q --> COMPUTE_A
        COMPUTE_A --> ADD_PRE
        ADD_PRE --> STORE2
    end
    
    subgraph "Index Manipulation (IVFlib)"
        EXTRACT["extract_index_ivf()"]
        MERGE["merge_into()"]
        SEARCH_C["search_centroid()"]
    end
    
    subgraph "Parameter Tuning (AutoTune)"
        CRIT["AutoTuneCriterion"]
        OP_PTS["OperatingPoints"]
    end
```
Sources: [faiss/contrib/ivf_tools.py:1-149](), [faiss/IVFlib.cpp:28-114](), [faiss/AutoTune.cpp:36-156]()

## Preassigned Operations

Preassigned operations allow adding and searching vectors when the coarse quantization has already been performed externally.

### add_preassigned

Add vectors to an IVF index with pre-computed list assignments. This bypasses the internal `index.quantizer.search` step.

**Python Implementation:**
```python
def add_preassigned(index_ivf, x, a, ids=None):
    # n: number of vectors, x: vectors, a: assignments
    index_ivf.add_core(n, faiss.swig_ptr(x), ids, faiss.swig_ptr(a))
```
[faiss/contrib/ivf_tools.py:12-26]()

### search_preassigned

Perform search with predetermined lists to visit, bypassing the coarse quantizer. This is critical for hybrid architectures where the quantizer runs on different hardware.

**Key Features:**
- Supports `IndexPreTransform` wrapper by applying the transform before calling the IVF core [faiss/contrib/ivf_tools.py:35-39]().
- Handles both float and binary IVF indexes [faiss/contrib/ivf_tools.py:41-45]().

**Preassigned Search Flow:**

```mermaid
graph LR
    XQ["Query xq"] --> TRANS["VectorTransform::apply"]
    TRANS --> SEARCH_P["IndexIVF::search_preassigned"]
    LISTS["list_nos"] --> SEARCH_P
    DIS["coarse_dis"] --> SEARCH_P
    SEARCH_P --> RES["Distances & Labels"]
```
Sources: [faiss/contrib/ivf_tools.py:29-57](), [faiss/IVFlib.cpp:163-181]()

## IVFlib: C++ Utilities

`IVFlib` provides C++ functions for deep IVF index manipulation, often used for merging and sharding.

### Index Extraction and Merging

Faiss indexes are often wrapped (e.g., `IndexPreTransform`, `IndexIDMap`). `IVFlib` provides utilities to "drill down" to the underlying IVF index.

- **`try_extract_index_ivf`**: Recursively searches through wrappers to find an `IndexIVF` [faiss/IVFlib.cpp:64-88]().
- **`merge_into`**: Merges `index1` into `index0`. It checks compatibility and then calls `ivf0->merge_from(*ivf1, ...)` [faiss/IVFlib.cpp:104-114]().

### Centroid Search
- **`search_centroid`**: Returns the centroid ID for a query by applying the index's transform chain and then calling `quantizer->assign` [faiss/IVFlib.cpp:116-130]().

Sources: [faiss/IVFlib.cpp:1-130]()

## AutoTune: Parameter Optimization

The `AutoTune` system helps find optimal search parameters (like `nprobe`) for a given accuracy/speed trade-off.

### OperatingPoints
The `OperatingPoints` class stores performance results (accuracy vs. time) and identifies Pareto-optimal configurations.
- **`add(perf, t, key, cno)`**: Adds a new measurement. If the point is faster than existing points at the same or lower accuracy, it is kept [faiss/AutoTune.cpp:110-156]().
- **`t_for_perf(perf)`**: Returns the minimum time required to reach a specific performance level [faiss/AutoTune.cpp:172-187]().

### Evaluation Criteria
- **`OneRecallAtRCriterion`**: Measures if the ground truth is within the top R results [faiss/AutoTune.cpp:52-73]().
- **`IntersectionCriterion`**: Measures the size of the intersection between search results and ground truth [faiss/AutoTune.cpp:75-91]().

Sources: [faiss/AutoTune.cpp:1-220]()

## Clustering Utilities

The `Clustering` class implements the k-means algorithm used to train IVF centroids.

**Clustering Process:**
1. **Subsampling**: If the training set is too large, it is subsampled to `k * max_points_per_centroid` [faiss/Clustering.cpp:71-121]().
2. **Initialization**: Centroids are initialized (randomly or from existing points).
3. **Iteration**:
    - **Assignment**: Training points are assigned to the nearest centroid using an `Index` (usually `IndexFlat`) [faiss/Clustering.cpp:51-58]().
    - **Centroid Update**: Centroids are recomputed as the mean of assigned points [faiss/Clustering.cpp:136-206]().
    - **Split Clusters**: Empty clusters are handled by splitting the most populated ones [faiss/Clustering.cpp:218-238]().

**Code Entity Mapping:**

```mermaid
graph TD
    subgraph "Clustering Logic"
        C_CLASS["Clustering"]
        C_TRAIN["Clustering::train"]
        COMP_C["compute_centroids"]
        SPLIT_C["split_clusters"]
    end
    
    subgraph "Supporting Utils"
        RNG["RandomGenerator"]
        SA_DEC["Index::sa_decode"]
        DIST["fvec_renorm_L2"]
    end
    
    C_TRAIN --> COMP_C
    COMP_C --> SA_DEC
    C_TRAIN --> SPLIT_C
    SPLIT_C --> RNG
```
Sources: [faiss/Clustering.cpp:31-238](), [faiss/Clustering.h:20-50]()

## Quantizer Management

### replace_ivf_quantizer
This utility allows swapping the coarse quantizer of an IVF index. This is useful for:
- **GPU Transfer**: Replacing an `IndexHNSW` quantizer with `IndexFlat` for GPU compatibility.
- **Quantizer Optimization**: Switching to a more efficient quantizer after initial training.

**Behavior:**
- If the `new_quantizer` is empty, it is trained/populated with centroids reconstructed from the old quantizer [faiss/contrib/ivf_tools.py:101-104]().
- Ownership is carefully managed to prevent memory leaks [faiss/contrib/ivf_tools.py:109-113]().

Sources: [faiss/contrib/ivf_tools.py:98-119]()

## Inverted List Utilities

### permute_invlists
Applies a permutation to the inverted lists. This requires updating both the `InvertedLists` storage and the `quantizer` entries to ensure the mapping remains consistent [faiss/contrib/ivf_tools.py:122-142]().

### sort_invlists_by_size
A specialized permutation that sorts lists by their occupancy (number of entries). This is useful for load balancing and identifying "hot" centroids [faiss/contrib/ivf_tools.py:145-149]().

Sources: [faiss/contrib/ivf_tools.py:122-149](), [faiss/contrib/inspect_tools.py:9-10]()

---

# Page: C API

# C API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c_api/CMakeLists.txt](c_api/CMakeLists.txt)
- [c_api/Clustering_c.cpp](c_api/Clustering_c.cpp)
- [c_api/Clustering_c.h](c_api/Clustering_c.h)
- [c_api/IndexBinaryFlat_c.cpp](c_api/IndexBinaryFlat_c.cpp)
- [c_api/IndexBinaryFlat_c.h](c_api/IndexBinaryFlat_c.h)
- [c_api/IndexFlat_c.cpp](c_api/IndexFlat_c.cpp)
- [c_api/IndexFlat_c.h](c_api/IndexFlat_c.h)
- [c_api/IndexIVFFlat_c.cpp](c_api/IndexIVFFlat_c.cpp)
- [c_api/IndexIVFFlat_c.h](c_api/IndexIVFFlat_c.h)
- [c_api/IndexIVF_c.cpp](c_api/IndexIVF_c.cpp)
- [c_api/IndexIVF_c.h](c_api/IndexIVF_c.h)
- [c_api/IndexLSH_c.cpp](c_api/IndexLSH_c.cpp)
- [c_api/IndexLSH_c.h](c_api/IndexLSH_c.h)
- [c_api/IndexPreTransform_c.cpp](c_api/IndexPreTransform_c.cpp)
- [c_api/IndexPreTransform_c.h](c_api/IndexPreTransform_c.h)
- [c_api/IndexReplicas_c.cpp](c_api/IndexReplicas_c.cpp)
- [c_api/IndexReplicas_c.h](c_api/IndexReplicas_c.h)
- [c_api/IndexShards_c.cpp](c_api/IndexShards_c.cpp)
- [c_api/IndexShards_c.h](c_api/IndexShards_c.h)
- [c_api/Index_c.cpp](c_api/Index_c.cpp)
- [c_api/Index_c.h](c_api/Index_c.h)
- [c_api/MetaIndexes_c.cpp](c_api/MetaIndexes_c.cpp)
- [c_api/MetaIndexes_c.h](c_api/MetaIndexes_c.h)
- [c_api/VectorTransform_c.cpp](c_api/VectorTransform_c.cpp)
- [c_api/VectorTransform_c.h](c_api/VectorTransform_c.h)
- [c_api/example_c.c](c_api/example_c.c)
- [c_api/faiss_c.h](c_api/faiss_c.h)
- [c_api/gpu/CMakeLists.txt](c_api/gpu/CMakeLists.txt)
- [c_api/gpu/DeviceUtils_c.cpp](c_api/gpu/DeviceUtils_c.cpp)
- [c_api/gpu/DeviceUtils_c.h](c_api/gpu/DeviceUtils_c.h)
- [c_api/gpu/GpuAutoTune_c.cpp](c_api/gpu/GpuAutoTune_c.cpp)
- [c_api/gpu/GpuAutoTune_c.h](c_api/gpu/GpuAutoTune_c.h)
- [c_api/gpu/GpuClonerOptions_c.cpp](c_api/gpu/GpuClonerOptions_c.cpp)
- [c_api/gpu/GpuClonerOptions_c.h](c_api/gpu/GpuClonerOptions_c.h)
- [c_api/gpu/GpuIndex_c.cpp](c_api/gpu/GpuIndex_c.cpp)
- [c_api/gpu/GpuIndex_c.h](c_api/gpu/GpuIndex_c.h)
- [c_api/gpu/GpuResources_c.cpp](c_api/gpu/GpuResources_c.cpp)
- [c_api/gpu/GpuResources_c.h](c_api/gpu/GpuResources_c.h)
- [c_api/gpu/StandardGpuResources_c.cpp](c_api/gpu/StandardGpuResources_c.cpp)
- [c_api/gpu/StandardGpuResources_c.h](c_api/gpu/StandardGpuResources_c.h)
- [c_api/gpu/example_gpu_c.c](c_api/gpu/example_gpu_c.c)
- [c_api/index_io_c.cpp](c_api/index_io_c.cpp)
- [c_api/index_io_c.h](c_api/index_io_c.h)
- [c_api/macros_impl.h](c_api/macros_impl.h)
- [c_api/utils/utils_c.cpp](c_api/utils/utils_c.cpp)
- [c_api/utils/utils_c.h](c_api/utils/utils_c.h)

</details>



The Faiss C API provides a pure C11 interface to the core Faiss library (`libfaiss_c.so`). This layer acts as a bridge for Foreign Function Interface (FFI) bindings in languages such as Rust, Julia, Go, and C#. It wraps the underlying C++ logic, including the GPU and SIMD-optimized variants, while providing C-compatible error handling and memory management.

### Implementation and Data Flow

The C API is implemented as a wrapper around the C++ library. It uses `extern "C"` blocks and opaque pointers to expose C++ objects to C.

#### Data Flow: C Caller to C++ Core
The following diagram illustrates how a call from a C application (or FFI) propagates through the C API layer into the C++ engine.

**C API Dispatch Mechanism**
```mermaid
graph TD
    subgraph "C Space (FFI/C App)"
        A["faiss_Index_search"]
    end

    subgraph "C API Wrapper (c_api/Index_c.cpp)"
        B["reinterpret_cast&lt;faiss::Index*&gt;(index)"]
        C["CATCH_AND_HANDLE"]
    end

    subgraph "C++ Core (faiss/Index.cpp)"
        D["faiss::Index::search"]
    end

    A --> B
    B --> D
    D -- "Throws Exception" --> C
    C -- "Sets Error String" --> A
```
Sources: `[c_api/Index_c.cpp:69-81]()`, `[c_api/macros_impl.h:1-20]()`

### Naming Conventions and Class Mapping

The C API follows strict naming conventions to map C++ classes and methods to C functions:

| C++ Entity | C Equivalent | Pattern |
|:---|:---|:---|
| `faiss::Index` | `FaissIndex*` | Opaque pointer to the C++ object. |
| `index->search()` | `faiss_Index_search` | `faiss_<ClassName>_<MethodName>` |
| `index->d` | `faiss_Index_d` | `faiss_<ClassName>_<PropertyName>` (Getters/Setters) |
| `new IndexFlatL2` | `faiss_IndexFlatL2_new` | `faiss_<ClassName>_new` |
| `delete index` | `faiss_Index_free` | `faiss_<ClassName>_free` |

Sources: `[c_api/Index_c.h:49-59]()`, `[c_api/IndexFlat_c.h:24-50]()`

### Error Handling

Since C does not support exceptions, the C API uses integer return codes and a global error state.
- **Return Value**: Most functions return an `int`. A value of `0` indicates success, while non-zero indicates an error `[c_api/Index_c.cpp:44-56]()`.
- **Error Retrieval**: If an error occurs, the message can be retrieved using `faiss_get_last_error()` `[c_api/example_c.c:23-29]()`.
- **Implementation**: The `CATCH_AND_HANDLE` macro in `c_api/macros_impl.h` wraps C++ calls in a `try-catch` block, catching `std::exception` and storing the message in a thread-local buffer `[c_api/error_impl.cpp:1-20]()`.

### Core Index Operations

The C API exposes the full lifecycle of a Faiss index, from creation via the factory to search and serialization.

**Index Entity Mapping**
```mermaid
graph LR
    subgraph "C API Handles"
        H1["FaissIndex*"]
        H2["FaissSearchParameters*"]
        H3["FaissIDSelector*"]
    end

    subgraph "C++ Backend Entities"
        E1["faiss::Index"]
        E2["faiss::SearchParameters"]
        E3["faiss::IDSelector"]
    end

    H1 -.->|wraps| E1
    H2 -.->|wraps| E2
    H3 -.->|wraps| E3

    F["faiss_index_factory"] --> H1
    S["faiss_Index_search_with_params"] --> H1
    S --> H2
```
Sources: `[c_api/Index_c.h:44-49]()`, `[c_api/index_factory_c.h:1-25]()`, `[c_api/Index_c.cpp:83-101]()`

#### Key Functions
- **Factory**: `faiss_index_factory` creates an index from a string description (e.g., `"IVF100,PQ8"`) `[c_api/index_factory_c.cpp:15-25]()`.
- **Search**: `faiss_Index_search` performs standard k-nearest neighbor search `[c_api/Index_c.cpp:69-81]()`.
- **I/O**: `faiss_write_index_fname` and `faiss_read_index_fname` handle disk persistence `[c_api/index_io_c.cpp:28-33]()`.
- **ID Selection**: Supports complex filtering during search via `FaissIDSelectorRange`, `FaissIDSelectorOr`, and `FaissIDSelectorAnd` `[c_api/example_c.c:95-172]()`.

### GPU C API

The GPU C API allows moving indexes to NVIDIA or AMD GPUs. It requires managing `FaissStandardGpuResources` and using the cloner interface.

| Function | Purpose |
|:---|:---|
| `faiss_StandardGpuResources_new` | Initializes GPU memory handlers and streams `[c_api/gpu/StandardGpuResources_c.cpp:15-25]()`. |
| `faiss_index_cpu_to_gpu` | Clones a CPU index to a specific GPU device `[c_api/gpu/GpuAutoTune_c.cpp:15-30]()`. |
| `faiss_get_num_gpus` | Returns the count of available CUDA/ROCm devices `[c_api/gpu/DeviceUtils_c.cpp:12-16]()`. |

Sources: `[c_api/gpu/example_gpu_c.c:60-75]()`, `[c_api/gpu/CMakeLists.txt:1-13]()`

### Build Configuration

The C API is built as a separate library `libfaiss_c.so`. The build system generates multiple variants to support different SIMD instruction sets.

- **faiss_c**: Base version.
- **faiss_c_avx2**: Optimized with AVX2, FMA, and POPCNT `[c_api/CMakeLists.txt:43-56]()`.
- **faiss_c_avx512**: Optimized for AVX-512 capable CPUs `[c_api/CMakeLists.txt:58-69]()`.
- **faiss_c_sve**: Optimized for ARM SVE `[c_api/CMakeLists.txt:84-108]()`.

The CMake flag `FAISS_ENABLE_C_API=ON` is required to build these targets `[c_api/CMakeLists.txt:40-41]()`.

Sources: `[c_api/CMakeLists.txt:1-41]()`

---

# Page: Large-Scale Deployment

# Large-Scale Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchs/bench_all_ivf/README.md](benchs/bench_all_ivf/README.md)
- [benchs/distributed_ondisk/README.md](benchs/distributed_ondisk/README.md)
- [benchs/distributed_ondisk/combined_index.py](benchs/distributed_ondisk/combined_index.py)
- [benchs/distributed_ondisk/distributed_kmeans.py](benchs/distributed_ondisk/distributed_kmeans.py)
- [benchs/distributed_ondisk/distributed_query_demo.py](benchs/distributed_ondisk/distributed_query_demo.py)
- [benchs/distributed_ondisk/make_index_vslice.py](benchs/distributed_ondisk/make_index_vslice.py)
- [benchs/distributed_ondisk/make_trained_index.py](benchs/distributed_ondisk/make_trained_index.py)
- [benchs/distributed_ondisk/merge_to_ondisk.py](benchs/distributed_ondisk/merge_to_ondisk.py)
- [benchs/distributed_ondisk/run_on_cluster.bash](benchs/distributed_ondisk/run_on_cluster.bash)
- [benchs/distributed_ondisk/search_server.py](benchs/distributed_ondisk/search_server.py)
- [c_api/INSTALL.md](c_api/INSTALL.md)
- [demos/offline_ivf/README.md](demos/offline_ivf/README.md)
- [demos/offline_ivf/__init__.py](demos/offline_ivf/__init__.py)
- [demos/offline_ivf/config_ssnpp.yaml](demos/offline_ivf/config_ssnpp.yaml)
- [demos/offline_ivf/create_sharded_ssnpp_files.py](demos/offline_ivf/create_sharded_ssnpp_files.py)
- [demos/offline_ivf/dataset.py](demos/offline_ivf/dataset.py)
- [demos/offline_ivf/generate_config.py](demos/offline_ivf/generate_config.py)
- [demos/offline_ivf/offline_ivf.py](demos/offline_ivf/offline_ivf.py)
- [demos/offline_ivf/run.py](demos/offline_ivf/run.py)
- [demos/offline_ivf/tests/test_iterate_input.py](demos/offline_ivf/tests/test_iterate_input.py)
- [demos/offline_ivf/tests/test_offline_ivf.py](demos/offline_ivf/tests/test_offline_ivf.py)
- [demos/offline_ivf/tests/testing_utils.py](demos/offline_ivf/tests/testing_utils.py)
- [faiss/invlists/BlockInvertedLists.cpp](faiss/invlists/BlockInvertedLists.cpp)
- [faiss/invlists/BlockInvertedLists.h](faiss/invlists/BlockInvertedLists.h)
- [faiss/invlists/DirectMap.cpp](faiss/invlists/DirectMap.cpp)
- [faiss/invlists/InvertedLists.cpp](faiss/invlists/InvertedLists.cpp)
- [faiss/invlists/InvertedLists.h](faiss/invlists/InvertedLists.h)
- [faiss/invlists/InvertedListsIOHook.cpp](faiss/invlists/InvertedListsIOHook.cpp)
- [faiss/invlists/OnDiskInvertedLists.cpp](faiss/invlists/OnDiskInvertedLists.cpp)
- [faiss/invlists/OnDiskInvertedLists.h](faiss/invlists/OnDiskInvertedLists.h)
- [tests/test_merge_index.py](tests/test_merge_index.py)

</details>



This page describes patterns and tools for deploying Faiss at scales exceeding a single machine's RAM or requiring distributed search capabilities. It covers the `OnDiskInvertedLists` implementation, strategies for offline index building, and the distributed RPC framework.

## On-Disk Inverted Lists

For datasets that do not fit in RAM, Faiss provides `OnDiskInvertedLists` [faiss/invlists/OnDiskInvertedLists.h:60-60](). This class stores the inverted lists of an IVF index in a memory-mapped file (`mmap`) [faiss/invlists/OnDiskInvertedLists.h:34-35]().

### Internal Layout and Memory Management
The data is stored in a single large file. Each inverted list is assigned a `capacity` (in entries) and an `offset` (in bytes) within the file [faiss/invlists/OnDiskOneList.h:25-30]().
*   **Storage Pattern**: For each list, the `codes` are stored first, followed by the `ids` [faiss/invlists/OnDiskInvertedLists.h:38-39]().
*   **Dynamic Resizing**: Addition and resizing are supported by rounding up capacities to powers of two and maintaining a list of empty `Slot` objects [faiss/invlists/OnDiskInvertedLists.h:44-47]().
*   **Concurrency**: Access is managed by `LockLevels`, which provides three levels of mutexes to allow concurrent reads while protecting against race conditions during `mmap` resizing or entry updates [faiss/invlists/OnDiskInvertedLists.cpp:32-49]().

### Prefetching
Because disk I/O is slower than RAM, `OnDiskInvertedLists` implements a `prefetch_lists` mechanism [faiss/invlists/OnDiskInvertedLists.cpp:216-240](). It spawns a set of threads (`prefetch_nthread`) to read the required lists into the OS page cache before the actual search begins [faiss/invlists/OnDiskInvertedLists.cpp:144-174]().

### Implementation Diagram: OnDiskInvertedLists

Title: OnDiskInvertedLists Data Flow and Code Entities
```mermaid
graph TD
    subgraph "Code Entity Space"
        ODIL["OnDiskInvertedLists (faiss/invlists/OnDiskInvertedLists.h)"]
        MMAP["mmap (system call)"]
        LL["LockLevels (faiss/invlists/OnDiskInvertedLists.cpp)"]
        OPF["OngoingPrefetch (faiss/invlists/OnDiskInvertedLists.cpp)"]
        ODOL["OnDiskOneList (faiss/invlists/OnDiskInvertedLists.h)"]
    end

    subgraph "Storage Space"
        FILE["Disk File (filename)"]
        SLOTS["Free Slots (std::list<Slot>)"]
    end

    ODIL -- "manages" --> MMAP
    ODIL -- "contains" --> ODOL
    MMAP -- "maps to" --> FILE
    ODIL -- "synchronizes with" --> LL
    ODIL -- "parallel read" --> OPF
    OPF -- "warms" --> FILE
    ODIL -- "tracks fragments" --> SLOTS
```
Sources: [faiss/invlists/OnDiskInvertedLists.h:60-140](), [faiss/invlists/OnDiskInvertedLists.cpp:32-138](), [faiss/invlists/OnDiskInvertedLists.cpp:144-240]()

## Offline IVF Building

Building a trillion-vector index cannot be done in a single pass in RAM. The recommended pattern is "Offline IVF building," which involves training an index on a sample and then populating it in shards.

### The Sharding Pattern
1.  **Training**: Train a `IndexIVF` (e.g., `IVF1M,SQ6`) on a representative sample of vectors. Save this as an "empty" trained index [demos/offline_ivf/offline_ivf.py:47-49]().
2.  **Sharding (Vertical Slices)**: Split the dataset into $N$ shards. For each shard, add vectors to the trained index and save the resulting index file [benchs/distributed_ondisk/README.md:124-128]().
3.  **Merging (Horizontal Slices)**: Use `merge_ondisk` to combine the inverted lists from all shards into a single `OnDiskInvertedLists` [demos/offline_ivf/offline_ivf.py:12-12]().

### Merge Operations
The `InvertedLists::merge_from` function [faiss/invlists/InvertedLists.cpp:71-89]() and `OnDiskInvertedLists::merge_from_multiple` [faiss/invlists/OnDiskInvertedLists.h:104-108]() are used to efficiently concatenate inverted lists without re-quantizing the vectors.

| Function | Scope | Use Case |
| :--- | :--- | :--- |
| `merge_from` | `InvertedLists` | Move entries from one IVF to another in RAM. |
| `merge_from_multiple` | `OnDiskInvertedLists` | Concatenate many on-disk shards into one compact file. |
| `copy_subset_to` | `InvertedLists` | Split or filter an index based on IDs or list ranges. |

Sources: [faiss/invlists/InvertedLists.cpp:71-182](), [faiss/invlists/OnDiskInvertedLists.h:104-111](), [benchs/distributed_ondisk/README.md:122-144]()

## Distributed Search with RPC

For multi-machine deployment, Faiss provides a lightweight RPC (Remote Procedure Call) layer in `faiss.contrib.rpc`. This is used to distribute search across a cluster of machines, each holding a portion of the index.

### System Components
*   **Search Server**: Wraps a Faiss index and exposes its methods (like `search` or `add`) over a socket [benchs/distributed_ondisk/search_server.py:23-32]().
*   **Client Dispatcher**: Manages a pool of remote server connections. It splits queries and merges results [benchs/distributed_ondisk/search_server.py:114-126]().
*   **Result Aggregator**: `ResultHeap` is used to collect $k$-NN results from multiple shards and maintain the global top-$k$ using a max-heap [benchs/distributed_ondisk/search_server.py:73-87]().

### Distributed Search Workflow
Title: Distributed Search Data Flow
```mermaid
sequenceDiagram
    participant C as Client (SplitPerListIndex)
    participant S1 as Server 1 (Rank 0)
    participant S2 as Server 2 (Rank 1)
    participant RH as ResultHeap

    C->>C: transform_and_assign(queries)
    C->>C: balance_lists()
    par Query Server 1
        C->>S1: ivf_search_preassigned(list_nos_0)
        S1-->>C: Distances_0, IDs_0
    and Query Server 2
        C->>S2: ivf_search_preassigned(list_nos_1)
        S2-->>C: Distances_1, IDs_1
    end
    C->>RH: add_batch_result(Distances_0, IDs_0)
    C->>RH: add_batch_result(Distances_1, IDs_1)
    RH->>RH: heaps.reorder()
    RH-->>C: Final Top-K
```
Sources: [benchs/distributed_ondisk/search_server.py:168-191](), [benchs/distributed_ondisk/search_server.py:73-98]()

## Block Inverted Lists

`BlockInvertedLists` [faiss/invlists/BlockInvertedLists.h:33-33]() is a specialized implementation where codes are organized in blocks (typically for SIMD "FastScan" indexes).
*   **Memory Layout**: Data is stored in `AlignedTable` to ensure 32-byte boundaries required for AVX/NEON instructions [faiss/invlists/BlockInvertedLists.h:20-26]().
*   **Code Packing**: Uses a `CodePacker` to interpret the bit-packed content within blocks [faiss/invlists/BlockInvertedLists.h:38-38]().
*   **Serialization**: Handled via `BlockInvertedListsIOHook`, which uses the fourcc tag `"ilbl"` [faiss/invlists/BlockInvertedLists.cpp:148-154]().

Sources: [faiss/invlists/BlockInvertedLists.h:33-41](), [faiss/invlists/BlockInvertedLists.cpp:148-166]()

## Distributed On-Disk Demo

The `benchs/distributed_ondisk/` directory contains a complete implementation for 1T-scale indexing [benchs/distributed_ondisk/README.md:1-5]().

### Key Scripts
1.  **`distributed_kmeans.py`**: A distributed implementation of the k-means algorithm. It splits training vectors across machines and uses RPC to perform centroid assignments in parallel [benchs/distributed_ondisk/README.md:13-22]().
2.  **`make_trained_index.py`**: Constructs the empty index structure, including random rotations and HNSW quantizers [benchs/distributed_ondisk/README.md:109-120]().
3.  **`make_index_vslice.py`**: Builds vertical shards of the index [benchs/distributed_ondisk/README.md:126-127]().
4.  **`merge_to_ondisk.py`**: Combines vertical shards into horizontal on-disk slices [benchs/distributed_ondisk/README.md:138-140]().

Sources: [benchs/distributed_ondisk/README.md:1-144]()

---

# Page: Testing and Evaluation

# Testing and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchs/bench_fw/benchmark.py](benchs/bench_fw/benchmark.py)
- [benchs/bench_fw/benchmark_io.py](benchs/bench_fw/benchmark_io.py)
- [benchs/bench_fw/descriptors.py](benchs/bench_fw/descriptors.py)
- [benchs/bench_fw/index.py](benchs/bench_fw/index.py)
- [benchs/bench_fw/optimize.py](benchs/bench_fw/optimize.py)
- [benchs/bench_fw/utils.py](benchs/bench_fw/utils.py)
- [benchs/bench_fw_codecs.py](benchs/bench_fw_codecs.py)
- [benchs/bench_fw_ivf.py](benchs/bench_fw_ivf.py)
- [benchs/bench_fw_notebook.ipynb](benchs/bench_fw_notebook.ipynb)
- [benchs/bench_fw_optimize.py](benchs/bench_fw_optimize.py)
- [benchs/bench_fw_range.py](benchs/bench_fw_range.py)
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



This document describes Faiss's testing infrastructure and evaluation framework. It covers the test suite organization, dataset utilities for benchmarking, ground truth computation methods, evaluation metrics, and performance benchmarking tools.

For details on specific test categories, see:
- [Testing Infrastructure](#8.1) — Detailed organization of Python and C++ tests, common utilities, and serialization testing.
- [Benchmarking Framework](#8.2) — Performance measurement tools, automated parameter optimization, and distributed benchmarking.
- [Tutorials and Examples](#8.3) — Step-by-step implementation examples for various index types and hardware backends.

---

## Test Suite Organization

Faiss includes a comprehensive test suite organized by functionality area. Tests are written using Python's `unittest` framework and verify both correctness and performance characteristics.

### Test File Structure

```mermaid
graph TB
    subgraph "Core Index Tests"
        TEST_INDEX["test_index.py<br/>IndexFlat, IVF, PQ, SQ<br/>RangeSearch, Reconstruct"]
        TEST_COMPOSITE["test_index_composite.py<br/>IDMap, PreTransform<br/>Shards, Replicas"]
    end
    
    subgraph "Specialized Index Tests"
        TEST_GRAPH["test_graph_based.py<br/>HNSW, NSG, NNDescent"]
        TEST_FASTSCAN["test_fast_scan.py<br/>test_fast_scan_ivf.py<br/>PQFastScan, IVFPQFastScan"]
        TEST_RABITQ["test_rabitq_fastscan.py<br/>RaBitQ specialized tests"]
    end
    
    subgraph "Infrastructure Tests"
        TEST_IO["test_io.py<br/>Serialization, Callbacks<br/>Memory-mapped IO"]
        TEST_BINARY_IO["test_binary_io.py<br/>Binary index serialization"]
        TEST_BUILD_BLOCKS["test_build_blocks.py<br/>PCA, LinearTransform<br/>HadamardRotation"]
    end
    
    subgraph "Common Utilities"
        COMMON["common_faiss_tests.py<br/>get_dataset, get_dataset_2"]
    end
    
    TEST_INDEX --> COMMON
    TEST_COMPOSITE --> COMMON
    TEST_GRAPH --> COMMON
    TEST_FASTSCAN --> COMMON
    TEST_BUILD_BLOCKS --> COMMON
    
    style TEST_RABITQ fill:#f9f9f9
    style COMMON fill:#e1f5e1
```

**Sources:** [tests/test_index.py:1-12](), [tests/test_index_composite.py:1-20](), [tests/test_io.py:1-16](), [tests/test_build_blocks.py:1-14](), [tests/test_binary_io.py:1-13]()

### Key Test Classes

| Test Class | Purpose | Key Methods |
|------------|---------|-------------|
| `TestIndexFlat` | Exact search correctness | `test_with_blas`, `test_noblas`, `do_test` |
| `EvalIVFPQAccuracy` | IVF+PQ accuracy validation | `test_IndexIVFPQ` |
| `TestPCA` | Vector transform validation | `test_pca`, `test_pca_epsilon` |
| `TestIOVariants` | Serialization error handling | `test_io_error` |
| `TestRemove` | ID management and removal | `test_remove_id_map`, `test_remove_ondisk` |

**Sources:** [tests/test_index.py:26-111](), [tests/test_index.py:194-220](), [tests/test_build_blocks.py:16-67](), [tests/test_io.py:25-58](), [tests/test_index_composite.py:59-160]()

---

## Dataset Utilities

The testing framework utilizes `common_faiss_tests.py` to generate consistent datasets for unit testing. For large-scale evaluation, the `DatasetDescriptor` in the benchmarking framework provides a unified abstraction.

### Dataset Interface Association

```mermaid
graph LR
    subgraph "Natural Language Space"
        DS_GEN["Dataset Generation"]
        STD_DS["Standard Datasets"]
        SYN_DS["Synthetic Data"]
    end

    subgraph "Code Entity Space"
        GET_DS2["common_faiss_tests.get_dataset_2()"]
        DS_DESC["benchs.bench_fw.descriptors.DatasetDescriptor"]
        DS_FROM_NAME["faiss.contrib.datasets.dataset_from_name()"]
        SYN_CLASS["faiss.contrib.datasets.SyntheticDataset"]
    end

    DS_GEN --> GET_DS2
    STD_DS --> DS_FROM_NAME
    SYN_DS --> SYN_CLASS
    DS_DESC --> DS_FROM_NAME
```

**Sources:** [tests/test_index.py:33](), [benchs/bench_fw/descriptors.py:57-128](), [benchs/bench_fw/benchmark_io.py:127-171]()

### Benchmarking Dataset Management
The `DatasetDescriptor` class handles dataset identification and loading across different namespaces:
- **std_t/d/q**: Standard training, database, or query sets (e.g., SIFT1M).
- **syn**: Synthetic data generated with specific seeds.
- **Local**: Files referenced relative to a `BenchmarkIO` path.

**Sources:** [benchs/bench_fw/descriptors.py:57-114](), [benchs/bench_fw/benchmark_io.py:127-151]()

---

## Benchmarking Framework

Faiss includes a structured benchmarking framework (`bench_fw`) designed for reproducible performance evaluation across various index configurations and hardware backends.

### Framework Architecture

```mermaid
graph TB
    subgraph "Benchmarking Core"
        BIO["BenchmarkIO<br/>Handles file I/O, nparray<br/>caching, and remote storage"]
        OP["IndexOperator<br/>Base for Train, Add,<br/>and Search operators"]
    end

    subgraph "Index Management"
        IDX_DESC["IndexDescriptorClassic<br/>Factory strings, params,<br/>and construction logic"]
        IDX_BASE["IndexBase<br/>Wraps IndexFromFactory<br/>and IndexFromCodec"]
    end

    subgraph "Evaluation Logic"
        OPT["optimizer()<br/>Pareto-optimal parameter<br/>search for search_params"]
        METRICS["Metrics<br/>knn_intersection_measure<br/>distance_ratio_measure"]
    end

    BIO --> IDX_BASE
    IDX_DESC --> IDX_BASE
    IDX_BASE --> OP
    OP --> OPT
    OPT --> METRICS
```

**Sources:** [benchs/bench_fw/benchmark_io.py:47-56](), [benchs/bench_fw/descriptors.py:24-54](), [benchs/bench_fw/index.py:49-143](), [benchs/bench_fw/benchmark.py:78-112]()

### Performance Evaluation
The framework evaluates performance using `OperatingPoints` to track the trade-off between accuracy (e.g., `knn_intersection`) and cost (e.g., search time). It supports:
- **Parameter Sweeps**: Automated testing of `nprobe`, `efSearch`, and `max_beam_size`.
- **Pareto Optimization**: Identifying the most efficient configurations for a given accuracy target.
- **Serialization Benchmarking**: Measuring index size and loading times.

For details, see [Benchmarking Framework](#8.2).

**Sources:** [benchs/bench_fw/benchmark.py:78-112](), [benchs/bench_fw/index.py:99-118](), [benchs/bench_fw_notebook.ipynb:101-122]()

---

## Codecs and Transforms Evaluation

Testing also covers standalone codecs and vector transformations to ensure reconstruction accuracy and mathematical correctness.

### Codec Test Components

| Component | Code Entity | Validation Method |
|-----------|-------------|-------------------|
| **Scalar Quantizer** | `TestEncodeDecode.test_SQ8` | `sa_encode` -> `sa_decode` consistency |
| **Product Quantizer** | `TestEncodeDecode.test_PQ6x8` | Double encoding stability check |
| **Vector Transform** | `TestPCA.test_pca` | Energy per component decrease check |
| **Linear Transform** | `TestOrthogonalReconstruct` | `reverse_transform` error margin |

**Sources:** [tests/test_standalone_codec.py:19-81](), [tests/test_build_blocks.py:16-35](), [tests/test_build_blocks.py:159-181]()

---

## Tutorials and Examples

Faiss provides a set of tutorials in both C++ and Python to demonstrate standard usage patterns. These serve as both documentation and functional tests for the library's high-level API.

- **Basic Indexes**: Flat, IVF, and PQ usage.
- **GPU Acceleration**: Single and multi-GPU indexing.
- **Advanced Features**: HNSW, FastScan, and cuVS integration.

For details, see [Tutorials and Examples](#8.3).

**Sources:** [benchs/bench_fw_notebook.ipynb:1-26]() (Note: Notebooks often serve as interactive tutorials for the benchmarking framework).

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/index-io-backward-compatibility.yml](.github/workflows/index-io-backward-compatibility.yml)
- [tests/index_io_backward_compatibility/__init__.py](tests/index_io_backward_compatibility/__init__.py)
- [tests/index_io_backward_compatibility/cmake_conda_io_utils.py](tests/index_io_backward_compatibility/cmake_conda_io_utils.py)
- [tests/index_io_backward_compatibility/cmake_reader.py](tests/index_io_backward_compatibility/cmake_reader.py)
- [tests/index_io_backward_compatibility/cmake_writer.py](tests/index_io_backward_compatibility/cmake_writer.py)
- [tests/index_io_backward_compatibility/conda_reader.py](tests/index_io_backward_compatibility/conda_reader.py)
- [tests/index_io_backward_compatibility/conda_writer.py](tests/index_io_backward_compatibility/conda_writer.py)
- [tests/test_binary_hashindex.py](tests/test_binary_hashindex.py)
- [tests/test_binary_io.py](tests/test_binary_io.py)
- [tests/test_build_blocks.py](tests/test_build_blocks.py)
- [tests/test_dealloc_invlists.cpp](tests/test_dealloc_invlists.cpp)
- [tests/test_hnsw.cpp](tests/test_hnsw.cpp)
- [tests/test_index.py](tests/test_index.py)
- [tests/test_index_composite.py](tests/test_index_composite.py)
- [tests/test_io.py](tests/test_io.py)
- [tests/test_lowlevel_ivf.cpp](tests/test_lowlevel_ivf.cpp)
- [tests/test_merge.cpp](tests/test_merge.cpp)
- [tests/test_pairs_decoding.cpp](tests/test_pairs_decoding.cpp)
- [tests/test_params_override.cpp](tests/test_params_override.cpp)
- [tests/test_rabitq_fastscan.py](tests/test_rabitq_fastscan.py)
- [tests/test_sliding_ivf.cpp](tests/test_sliding_ivf.cpp)
- [tests/test_standalone_codec.py](tests/test_standalone_codec.py)
- [tests/test_swig_wrapper.py](tests/test_swig_wrapper.py)
- [tests/test_threaded_index.cpp](tests/test_threaded_index.cpp)
- [tests/test_transfer_invlists.cpp](tests/test_transfer_invlists.cpp)
- [tests/test_util.h](tests/test_util.h)

</details>



## Purpose and Scope

This document covers the testing infrastructure used to validate Faiss functionality, accuracy, and performance. The testing framework encompasses unit tests, integration tests, accuracy validation, and performance benchmarks across CPU and GPU implementations. It also details the backward compatibility infrastructure for index serialization.

## Test Organization Structure

The Faiss testing infrastructure is organized into Python-based tests (using `unittest`) and C++ tests (using `gtest`).

### Core Test Categories

```mermaid
graph TB
    subgraph "Test Categories (Python)"
        BASIC["test_index.py<br/>Basic Index Tests"]
        ACCURACY["test_index_accuracy.py<br/>Accuracy Validation"]
        COMPOSITE["test_index_composite.py<br/>Complex Index Tests"]
        GPU["test_gpu_basics.py<br/>GPU Implementation Tests"]
        BINARY["test_index_binary.py<br/>Binary Index Tests"]
        IO["test_io.py<br/>Serialization Tests"]
    end
    
    subgraph "Specialized Tests (C++)"
        HNSW_CPP["test_hnsw.cpp<br/>Graph-based Internals"]
        IVF_LL["test_lowlevel_ivf.cpp<br/>IVF Scanner & Encoding"]
        MERGE["test_merge.cpp<br/>Index Merging Logic"]
        DEALLOC["test_dealloc_invlists.cpp<br/>Memory Management"]
    end
    
    subgraph "Test Utilities"
        COMMON["common_faiss_tests.py<br/>Shared Test Functions"]
        DATASETS["SyntheticDataset<br/>Test Data Generation"]
        UTIL_H["test_util.h<br/>C++ Test Helpers"]
    end
    
    BASIC --> COMMON
    ACCURACY --> COMMON
    COMPOSITE --> COMMON
    GPU --> COMMON
    BINARY --> COMMON
    IO --> COMMON
    HNSW_CPP --> UTIL_H
    IVF_LL --> UTIL_H
```

Sources: [tests/test_index.py:1-12]() , [tests/test_io.py:1-16]() , [tests/test_hnsw.cpp:1-20]() , [tests/test_lowlevel_ivf.cpp:1-27]() , [tests/test_merge.cpp:1-21]()

## Python Test Infrastructure

### Test Base Classes and Patterns

The Python testing infrastructure follows the `unittest` framework. Specialized classes target specific index families and features.

| Test Class | File | Purpose |
|------------|------|---------|
| `TestIndexFlat` | `test_index.py` | Validates `IndexFlat` with various metrics (L2, IP) and BLAS settings [tests/test_index.py:26-111](). |
| `TestIOVariants` | `test_io.py` | Tests index persistence, error handling during I/O, and `write_index`/`read_index` [tests/test_io.py:25-59](). |
| `TestEncodeDecode` | `test_standalone_codec.py` | Validates that `sa_encode` and `sa_decode` are consistent (encoding twice returns same codes) [tests/test_standalone_codec.py:19-81](). |
| `TestRemove` | `test_index_composite.py` | Tests `remove_ids` functionality for IVF, IDMap, and OnDisk indexes [tests/test_index_composite.py:59-160](). |

### Common Test Data Generation
Standardized data generation is provided by `common_faiss_tests.py`.
- `get_dataset_2(d, nt, nb, nq)`: Generates training, database, and query sets using a fixed random seed for reproducibility [tests/test_index.py:33](), [tests/test_io.py:16]().
- `make_binary_dataset(d, nt, nb, nq)`: Generates `uint8` datasets for binary index testing [tests/test_binary_hashindex.py:10]().

Sources: [tests/test_index.py:26-111](), [tests/test_io.py:25-59](), [tests/test_standalone_codec.py:19-81](), [tests/test_index_composite.py:59-160]()

## C++ Test Infrastructure

C++ tests focus on low-level implementation details, memory management, and performance-critical paths using the GoogleTest framework.

### Low-Level IVF Validation
`test_lowlevel_ivf.cpp` validates the `InvertedListScanner` abstraction. It compares manual list scanning against the standard `IndexIVF::search` path [tests/test_lowlevel_ivf.cpp:183-218]().

### Graph-Based Index Internals
`test_hnsw.cpp` provides deep inspection of the `HNSW` data structure.
- **MinimaxHeap**: Validates the `pop_min` operation against a reference implementation to ensure the heap used during HNSW search is correct [tests/test_hnsw.cpp:22-113]().
- **Metric Support**: Validates non-standard metrics like `METRIC_Lp` within the graph structure [tests/test_hnsw.cpp:200-219]().

### Index Merging and Sharding
`test_merge.cpp` ensures that merging multiple `IndexIVF` sub-indexes (including `OnDiskInvertedLists`) results in identical search results compared to a `IndexShards` configuration [tests/test_merge.cpp:66-123]().

Sources: [tests/test_lowlevel_ivf.cpp:183-218](), [tests/test_hnsw.cpp:22-113](), [tests/test_merge.cpp:66-123]()

## Serialization and Backward Compatibility

Faiss maintains a rigorous check for index serialization to ensure that indexes written by older versions or different build systems (Conda vs. CMake) remain readable.

### Serialization Utilities
- `PyCallbackIOWriter` / `PyCallbackIOReader`: Allows Python callables (like `file.write` or `os.read`) to be used as I/O backends for C++ serialization [tests/test_io.py:62-150]().
- `BufferedIOWriter` / `BufferedIOReader`: Wraps raw I/O to provide buffering, improving performance for high-latency streams [tests/test_io.py:73-110]().

### Backward Compatibility CI Pipeline
A dedicated GitHub Action workflow validates cross-compatibility between build environments.

```mermaid
graph LR
    subgraph "Scenario A: CMake to Conda"
        CW["cmake_writer.py<br/>Builds with CMake<br/>Writes Index"]
        CR["conda_reader.py<br/>Installs faiss-cpu (Conda)<br/>Reads Index"]
        CW -->|index file| CR
    end
    
    subgraph "Scenario B: Conda to CMake"
        CONW["conda_writer.py<br/>Installs faiss-cpu (Conda)<br/>Writes Index"]
        CONR["cmake_reader.py<br/>Builds with CMake<br/>Reads Index"]
        CONW -->|index file| CONR
    end
```

The workflow performs the following steps:
1. Builds Faiss from source (CMake).
2. Uses `cmake_writer.py` to serialize a set of standard indexes (Flat, IVFPQ, HNSW) [.github/workflows/index-io-backward-compatibility.yml:35-40]().
3. Creates a clean environment with a specific released version of `faiss-cpu` from Conda [.github/workflows/index-io-backward-compatibility.yml:49-56]().
4. Uses `conda_reader.py` to deserialize and verify search results [.github/workflows/index-io-backward-compatibility.yml:58-63]().

Sources: [tests/test_io.py:62-150](), [.github/workflows/index-io-backward-compatibility.yml:12-133]()

## Test Utilities and Helper Classes

### Memory Management Testing
`test_dealloc_invlists.cpp` uses a wrapper class `EncapsulateInvertedLists` to verify that `IndexIVF` correctly manages the lifecycle of `InvertedLists` when they are replaced or when the index is deleted [tests/test_dealloc_invlists.cpp:70-126]().

### Binary Index Utilities
Specialized functions for binary data:
- `bitvec_shuffle`: Tests bit-level permutations used in binary hashing [tests/test_binary_hashindex.py:13-21]().
- `IndexBinaryHash` / `IndexBinaryMultiHash`: Validates range search and k-NN search specifically for Hamming distances [tests/test_binary_hashindex.py:47-179]().

### PCA and Linear Transforms
`test_build_blocks.py` validates the mathematical components of the index pipeline:
- `PCAMatrix`: Ensures energy per component is decreasing and handles epsilon for singular matrices [tests/test_build_blocks.py:16-67]().
- `HadamardRotation`: Validates dimension padding to powers of 2 and L2 norm preservation [tests/test_build_blocks.py:83-157]().

Sources: [tests/test_dealloc_invlists.cpp:70-126](), [tests/test_binary_hashindex.py:13-21](), [tests/test_build_blocks.py:16-157]()

---

# Page: Benchmarking Framework

# Benchmarking Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchs/README.md](benchs/README.md)
- [benchs/bench_6bit_codec.cpp](benchs/bench_6bit_codec.cpp)
- [benchs/bench_cppcontrib_sa_decode.cpp](benchs/bench_cppcontrib_sa_decode.cpp)
- [benchs/bench_fw/benchmark.py](benchs/bench_fw/benchmark.py)
- [benchs/bench_fw/benchmark_io.py](benchs/bench_fw/benchmark_io.py)
- [benchs/bench_fw/descriptors.py](benchs/bench_fw/descriptors.py)
- [benchs/bench_fw/index.py](benchs/bench_fw/index.py)
- [benchs/bench_fw/optimize.py](benchs/bench_fw/optimize.py)
- [benchs/bench_fw/utils.py](benchs/bench_fw/utils.py)
- [benchs/bench_fw_codecs.py](benchs/bench_fw_codecs.py)
- [benchs/bench_fw_ivf.py](benchs/bench_fw_ivf.py)
- [benchs/bench_fw_notebook.ipynb](benchs/bench_fw_notebook.ipynb)
- [benchs/bench_fw_optimize.py](benchs/bench_fw_optimize.py)
- [benchs/bench_fw_range.py](benchs/bench_fw_range.py)
- [benchs/bench_hnsw_prune_headroom.py](benchs/bench_hnsw_prune_headroom.py)
- [demos/demo_sift1M.cpp](demos/demo_sift1M.cpp)
- [perf_tests/CMakeLists.txt](perf_tests/CMakeLists.txt)
- [perf_tests/bench_no_multithreading_rcq_search.cpp](perf_tests/bench_no_multithreading_rcq_search.cpp)
- [perf_tests/bench_scalar_quantizer_accuracy.cpp](perf_tests/bench_scalar_quantizer_accuracy.cpp)
- [perf_tests/bench_scalar_quantizer_decode.cpp](perf_tests/bench_scalar_quantizer_decode.cpp)
- [perf_tests/bench_scalar_quantizer_distance.cpp](perf_tests/bench_scalar_quantizer_distance.cpp)
- [perf_tests/bench_scalar_quantizer_encode.cpp](perf_tests/bench_scalar_quantizer_encode.cpp)
- [perf_tests/utils.cpp](perf_tests/utils.cpp)
- [perf_tests/utils.h](perf_tests/utils.h)
- [tutorial/python/7-PQFastScan.py](tutorial/python/7-PQFastScan.py)
- [tutorial/python/8-PQFastScanRefine.py](tutorial/python/8-PQFastScanRefine.py)

</details>



## Purpose and Scope

The Faiss benchmarking framework provides a suite of tools and methodologies for evaluating the performance and accuracy of similarity search indexes. It encompasses high-level Python frameworks like `bench_fw`, specialized C++ performance tests for low-level components (e.g., Scalar Quantizers), and large-scale distributed benchmarking scripts. These tools allow developers to measure recall, precision, search latency (QPS), and memory consumption across various index configurations and hardware backends.

---

## The `bench_fw` Framework

The `bench_fw` framework is a modular system designed to automate the lifecycle of benchmarking: data loading, index construction, training, searching, and result evaluation. It uses a descriptor-based approach to define experiments.

### Key Components and Data Flow

The framework is organized around several core classes that abstract the benchmarking process:

```mermaid
graph TD
    subgraph "Configuration Space"
        DD["DatasetDescriptor<br/>(descriptors.py)"]
        ID["IndexDescriptorClassic<br/>(descriptors.py)"]
    end

    subgraph "Execution Engine"
        BIO["BenchmarkIO<br/>(benchmark_io.py)"]
        BM["Benchmark<br/>(benchmark.py)"]
        IDX["IndexBase / IndexFromFactory<br/>(index.py)"]
    end

    subgraph "Storage & Results"
        JSON["result.json"]
        NPY["*.npy (Centroids/Vectors)"]
        IDX_FILE["*.index (Serialized Index)"]
    end

    DD --> BM
    ID --> BM
    BM --> BIO
    BM --> IDX
    IDX --> BIO
    BIO --> JSON
    BIO --> NPY
    BIO --> IDX_FILE
```
**Sources:** [benchs/bench_fw/descriptors.py:23-57](), [benchs/bench_fw/benchmark.py:214-230](), [benchs/bench_fw/index.py:49-204]()

### Dataset and Index Descriptors

Experiments are defined using `DatasetDescriptor` and `IndexDescriptorClassic`. These classes store metadata about where data is located and how the index should be built.

*   **`DatasetDescriptor`**: Defines the namespace (e.g., `std_t` for standard training, `syn` for synthetic), table names, and sampling rates [benchs/bench_fw/descriptors.py:57-126]().
*   **`IndexDescriptorClassic`**: Defines the `index_factory` string, construction parameters (e.g., `efConstruction`), and search-time parameters (e.g., `nprobe`) [benchs/bench_fw/descriptors.py:23-51]().

### Benchmark Execution Flow

The `Benchmark` class orchestrates the process. It uses `BenchmarkIO` to handle file persistence and `IndexFromFactory` to manage the underlying Faiss index objects.

1.  **Initialization**: The `Benchmark` object is created with descriptors for training, database, and query vectors [benchs/bench_fw/benchmark.py:534-546]().
2.  **Training**: If `train=True`, the framework calls `index.train()`. It caches the trained "codec" (the index without vectors) to avoid redundant training [benchs/bench_fw/index.py:435-470]().
3.  **Adding**: Database vectors are added to the trained codec [benchs/bench_fw/index.py:472-494]().
4.  **Searching**: The framework iterates through the provided `search_params` (e.g., a range of `nprobe` values) and calls `index.search()` [benchs/bench_fw/benchmark.py:650-700]().
5.  **Evaluation**: Results are compared against ground truth using metrics like `knn_intersection_measure` [benchs/bench_fw/index.py:18-21]().

**Sources:** [benchs/bench_fw/benchmark.py:534-750](), [benchs/bench_fw/index.py:435-494]()

---

## Performance Optimization and Auto-Tuning

The framework includes an `Optimizer` class to find the best trade-offs between accuracy and speed (Pareto optimal points).

### Pareto Optimization Flow

The `Optimizer` automates the selection of index parameters by benchmarking a grid of configurations and filtering for those on the Pareto frontier.

```mermaid
graph LR
    START["Define Search Grid<br/>(e.g., nlist, M, nprobe)"]
    BENCH["Benchmark.benchmark()<br/>(benchmark.py)"]
    FILTER["filter_results()<br/>(utils.py)"]
    PARETO["Pareto Optimal Points<br/>(Time vs Accuracy)"]

    START --> BENCH
    BENCH --> FILTER
    FILTER --> PARETO
```

*   **`optimize_quantizer`**: Specifically optimizes the coarse quantizer for IVF indexes by testing different `nlist` values and quantizer types (Flat vs HNSW) [benchs/bench_fw/optimize.py:90-126]().
*   **`optimize_ivf`**: Combines optimized quantizers with various product quantization (PQ) or scalar quantization (SQ) codecs [benchs/bench_fw/optimize.py:128-176]().

**Sources:** [benchs/bench_fw/optimize.py:24-176](), [benchs/bench_fw/utils.py:18-20]()

---

## Low-Level Performance Tests (`perf_tests`)

Faiss includes a set of C++ benchmarks using the Google Benchmark framework to evaluate the performance of core kernels, particularly the `ScalarQuantizer`.

### Scalar Quantizer Benchmarks

These tests measure the throughput and latency of quantization operations:
*   **`bench_scalar_quantizer_encode`**: Measures the speed of converting floating-point vectors into quantized codes [perf_tests/bench_scalar_quantizer_encode.cpp]().
*   **`bench_scalar_quantizer_decode`**: Measures the speed of reconstructing vectors from codes [perf_tests/bench_scalar_quantizer_decode.cpp]().
*   **`bench_scalar_quantizer_distance`**: Measures the performance of distance computations directly in the quantized domain using `SQDistanceComputer` [perf_tests/bench_scalar_quantizer_distance.cpp]().

### Accuracy Benchmarks
*   **`bench_scalar_quantizer_accuracy`**: Specifically measures the reconstruction error (L2 distance between original and decoded vectors) for different SQ types (QT_4bit, QT_8bit, etc.) [perf_tests/bench_scalar_quantizer_accuracy.cpp]().

**Sources:** [perf_tests/CMakeLists.txt:34-40](), [benchs/bench_6bit_codec.cpp:19-79]()

---

## Large-Scale and Distributed Benchmarks

For billion-scale datasets (BigANN, Deep1B), Faiss provides specialized scripts that handle massive data volumes and long-running experiments.

### Billion-Scale Benchmarking (`bench_polysemous_1bn.py`)

This script reproduces results from the "Billion-scale similarity search with GPUs" paper. It supports:
*   **Resuming**: Stores intermediate training results in temporary directories [benchs/README.md:91-93]().
*   **Auto-tuning**: Uses the `ParameterSpace` and `OperatingPoints` classes to sweep through runtime parameters like `nprobe` and Hamming thresholds (`ht`) [benchs/README.md:161-175]().
*   **Dataset Handling**: Specifically tuned for SIFT1000M (BigANN) and Deep1B [benchs/README.md:71-88]().

### Distributed Benchmarks
The framework supports launching jobs via `submitit` (a Slurm wrapper) for distributed execution across a cluster [benchs/bench_fw/benchmark_io.py:19](). The `BenchmarkIO.launch_jobs` method abstracts whether a job runs locally or on a remote cluster [benchs/bench_fw_codecs.py:126-127]().

**Sources:** [benchs/README.md:65-175](), [benchs/bench_fw/benchmark_io.py:19](), [benchs/bench_fw_codecs.py:82-127]()

---

## Summary of Benchmarking Metrics

| Metric Category | Specific Metrics | Code Entities |
| :--- | :--- | :--- |
| **Accuracy** | Recall@k, Intersection, L2 Reconstruction Error | `knn_intersection_measure`, `fvec_L2sqr` |
| **Speed** | Queries Per Second (QPS), Latency (ms/query) | `timer`, `StopWatch` |
| **Index Stats** | Training Time, Index Size (Bytes), Code Size | `state.counters["code_size"]`, `k_means_time` |
| **Search Ops** | Distance Computations, Cells Visited | `faiss.cvar.indexPanorama_stats` |

**Sources:** [benchs/bench_fw/index.py:18-36](), [benchs/bench_6bit_codec.cpp:46-47](), [benchs/bench_cppcontrib_sa_decode.cpp:87-103]()

---

# Page: Tutorials and Examples

# Tutorials and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchs/bench_gpu_sift1m.py](benchs/bench_gpu_sift1m.py)
- [benchs/bench_hnsw.py](benchs/bench_hnsw.py)
- [benchs/bench_ivf_fastscan.py](benchs/bench_ivf_fastscan.py)
- [benchs/bench_ivf_fastscan_single_query.py](benchs/bench_ivf_fastscan_single_query.py)
- [benchs/bench_polysemous_sift1m.py](benchs/bench_polysemous_sift1m.py)
- [benchs/bench_scalar_quantizer.py](benchs/bench_scalar_quantizer.py)
- [demos/demo_auto_tune.py](demos/demo_auto_tune.py)
- [tutorial/cpp/1-Flat.cpp](tutorial/cpp/1-Flat.cpp)
- [tutorial/cpp/2-IVFFlat.cpp](tutorial/cpp/2-IVFFlat.cpp)
- [tutorial/cpp/3-IVFPQ.cpp](tutorial/cpp/3-IVFPQ.cpp)
- [tutorial/cpp/4-GPU.cpp](tutorial/cpp/4-GPU.cpp)
- [tutorial/cpp/5-Multiple-GPUs.cpp](tutorial/cpp/5-Multiple-GPUs.cpp)
- [tutorial/cpp/6-HNSW.cpp](tutorial/cpp/6-HNSW.cpp)
- [tutorial/cpp/7-PQFastScan.cpp](tutorial/cpp/7-PQFastScan.cpp)
- [tutorial/cpp/8-PQFastScanRefine.cpp](tutorial/cpp/8-PQFastScanRefine.cpp)
- [tutorial/cpp/9-RefineComparison.cpp](tutorial/cpp/9-RefineComparison.cpp)
- [tutorial/cpp/CMakeLists.txt](tutorial/cpp/CMakeLists.txt)
- [tutorial/python/1-Flat.py](tutorial/python/1-Flat.py)
- [tutorial/python/2-IVFFlat.py](tutorial/python/2-IVFFlat.py)
- [tutorial/python/3-IVFPQ.py](tutorial/python/3-IVFPQ.py)
- [tutorial/python/4-GPU.py](tutorial/python/4-GPU.py)
- [tutorial/python/5-Multiple-GPUs.py](tutorial/python/5-Multiple-GPUs.py)

</details>



This page provides a technical walkthrough of the Faiss library's usage patterns through step-by-step examples in both C++ and Python. These tutorials cover the spectrum from basic brute-force search to advanced GPU acceleration and compressed-domain fast scanning.

## Basic Indexing: Flat and IVF

The most fundamental operations in Faiss involve creating an index, adding vectors, and performing a search.

### IndexFlatL2 (Brute Force)
`IndexFlatL2` performs an exhaustive search by computing the L2 distance between the query and every vector in the database. It is the baseline for accuracy but scales linearly with the number of vectors.

**Implementation Flow:**
1.  **Constructor:** Initialize `IndexFlatL2` with the vector dimension `d` [tutorial/cpp/1-Flat.cpp:42-42]().
2.  **Add:** Insert vectors into the index using `add(nb, xb)` [tutorial/cpp/1-Flat.cpp:44-44]().
3.  **Search:** Retrieve the `k` nearest neighbors using `search(nq, xq, k, D, I)` [tutorial/cpp/1-Flat.cpp:80-80]().

### IndexIVFFlat (Cell-Probe)
To accelerate search, `IndexIVFFlat` uses an inverted file structure. It partitions the vector space into `nlist` Voronoi cells using a quantizer (typically an `IndexFlatL2`).

**Key Parameters:**
*   `nlist`: Number of inverted lists (clusters) [tutorial/cpp/2-IVFFlat.cpp:43-43]().
*   `nprobe`: Number of cells searched during a query (defaults to 1). Increasing `nprobe` improves recall at the cost of speed [tutorial/cpp/3-IVFPQ.cpp:81-81]().

**Training Requirement:** Unlike flat indexes, IVF indexes must be trained on a representative dataset to determine cluster centroids before adding vectors [tutorial/cpp/2-IVFFlat.cpp:49-49]().

### Data Flow: CPU Indexing
The following diagram illustrates the lifecycle of an IVF index.

**IVF Index Lifecycle**
```mermaid
graph TD
    subgraph "Initialization Space"
        Q["faiss::IndexFlatL2 (Quantizer)"] --> IVF["faiss::IndexIVFFlat"]
    end

    subgraph "Training & Population"
        XB["xb (Database Vectors)"] -->|index.train| IVF
        XB -->|index.add| IVF
    end

    subgraph "Search Execution"
        XQ["xq (Query Vectors)"] -->|index.search| IVF
        IVF --> D["D (Distances)"]
        IVF --> I["I (Labels/Indices)"]
    end
    
    style Q stroke-dasharray: 5 5
```
Sources: [tutorial/cpp/2-IVFFlat.cpp:43-57](), [tutorial/python/2-IVFFlat.py:40-52]()

---

## Quantization and Compression

### IndexIVFPQ (Product Quantization)
`IndexIVFPQ` compresses vectors into codes of `m` bytes using Product Quantization. This significantly reduces memory footprint and allows for faster distance computations in the compressed domain.

*   **Initialization:** Requires `d`, `nlist`, `m` (number of sub-vectors), and bits per sub-vector (usually 8) [tutorial/cpp/3-IVFPQ.cpp:46-46]().
*   **Memory Impact:** A 64-dimensional vector (256 bytes in float32) can be compressed to 8 bytes (`m=8`), a 32x reduction [tutorial/cpp/3-IVFPQ.cpp:44-46]().

### PQFastScan
`IndexPQFastScan` and `IndexIVFPQFastScan` are specialized implementations that use SIMD-optimized kernels. They require a specific memory layout (blocked codes) to achieve maximum throughput [tutorial/cpp/7-PQFastScan.cpp:24-25]().

Sources: [tutorial/cpp/3-IVFPQ.cpp:42-49](), [tutorial/cpp/7-PQFastScan.cpp:6-25]()

---

## Graph-Based Search: HNSW

`IndexHNSWFlat` implements the Hierarchical Navigable Small World graph. It is highly efficient for high-accuracy approximate nearest neighbor search.

*   **Parameters:**
    *   `M`: Number of links per node in the graph (e.g., 32) [tutorial/cpp/6-HNSW.cpp:44-44]().
    *   `efConstruction`: Depth of search during graph construction [benchs/bench_hnsw.py:62-62]().
    *   `efSearch`: Depth of search during query time [benchs/bench_hnsw.py:74-74]().
*   **Usage:** HNSW does not require training for the `Flat` variant [benchs/bench_hnsw.py:58-58]().

Sources: [tutorial/cpp/6-HNSW.cpp:18-51](), [benchs/bench_hnsw.py:52-75]()

---

## GPU Acceleration

Faiss provides GPU-accelerated versions of Flat, IVF, and PQ indexes.

### Single GPU Usage
To use a GPU, one must initialize a `StandardGpuResources` object, which manages the device memory and CUDA streams [tutorial/cpp/4-GPU.cpp:43-43]().

**Pattern 1: Direct GPU Construction**
Create a `GpuIndexFlatL2` or `GpuIndexIVFFlat` directly [tutorial/cpp/4-GPU.cpp:47-47]().

**Pattern 2: CPU-to-GPU Cloning**
Move an existing CPU index to GPU using `index_cpu_to_gpu` [tutorial/python/4-GPU.py:26-26](). This is often combined with `GpuClonerOptions` to enable features like `useFloat16` for reduced memory usage [benchs/bench_gpu_sift1m.py:59-65]().

### Multi-GPU Usage
For very large datasets or higher throughput, `index_cpu_to_gpu_multiple` shards or replicates an index across all available devices [tutorial/cpp/5-Multiple-GPUs.cpp:57-58]().

**GPU Entity Mapping**
```mermaid
graph LR
    subgraph "CPU Memory Space"
        CI["faiss::IndexFlat (CPU Index)"]
        Data["xb (float*)"]
    end

    subgraph "GPU Management Space"
        Res["faiss::gpu::StandardGpuResources"]
        Cloner["faiss::gpu::index_cpu_to_gpu"]
    end

    subgraph "Device Space (GPU 0..N)"
        GI["faiss::gpu::GpuIndexFlat"]
    end

    CI --> Cloner
    Res --> Cloner
    Cloner --> GI
    Data -->|add| GI
```
Sources: [tutorial/cpp/4-GPU.cpp:43-47](), [tutorial/cpp/5-Multiple-GPUs.cpp:48-58](), [tutorial/python/4-GPU.py:19-26]()

---

## Advanced Usage and Tuning

### Index Factory
The `index_factory` is a high-level string-based DSL for creating complex index pipelines (e.g., `"IVF4096,PQ64"`) [benchs/bench_gpu_sift1m.py:54-54]().

### ParameterSpace and Auto-Tuning
The `ParameterSpace` class allows for programmatic exploration of index parameters (like `nprobe` or `efSearch`) to find the optimal trade-off between search time and accuracy [demos/demo_auto_tune.py:131-133]().

1.  **Initialize:** `params.initialize(index)` [demos/demo_auto_tune.py:133-133]().
2.  **Explore:** `params.explore(index, xq, crit)` finds the "operating points" (Pareto frontier) [demos/demo_auto_tune.py:143-143]().

### cuVS Integration
Faiss integrates with NVIDIA cuVS (part of RAPIDS RAFT) for highly optimized GPU implementations. This is typically accessed via the factory or specialized GPU index classes when `FAISS_ENABLE_CUVS` is toggled.

Sources: [benchs/bench_gpu_sift1m.py:54-54](), [demos/demo_auto_tune.py:118-143](), [tutorial/cpp/CMakeLists.txt:33-42]()

## Summary of Tutorial Files

| Feature | C++ File | Python File | Key Class/Function |
| :--- | :--- | :--- | :--- |
| Brute Force | `1-Flat.cpp` | `1-Flat.py` | `IndexFlatL2` |
| Cell-Probe | `2-IVFFlat.cpp` | `2-IVFFlat.py` | `IndexIVFFlat` |
| Compression | `3-IVFPQ.cpp` | `3-IVFPQ.py` | `IndexIVFPQ` |
| GPU (Single) | `4-GPU.cpp` | `4-GPU.py` | `GpuIndexFlatL2` |
| GPU (Multi) | `5-Multiple-GPUs.cpp` | `5-Multiple-GPUs.py` | `index_cpu_to_gpu_multiple` |
| Graph Search | `6-HNSW.cpp` | `bench_hnsw.py` | `IndexHNSWFlat` |
| Fast SIMD | `7-PQFastScan.cpp` | `bench_ivf_fastscan.py` | `IndexPQFastScan` |

Sources: [tutorial/cpp/CMakeLists.txt:6-31](), [tutorial/python/4-GPU.py:1-58]()

---

# Page: Glossary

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