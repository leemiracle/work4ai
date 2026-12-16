<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/faiss · page 2 Installation and Building · fetched 2026-11-19 -->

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

