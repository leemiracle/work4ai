<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/cuvs · page 5 Language Bindings · fetched 2026-11-22 -->

# Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/CMakeLists.txt](c/CMakeLists.txt)
- [c/include/cuvs/core/all.h](c/include/cuvs/core/all.h)
- [c/include/cuvs/core/c_api.h](c/include/cuvs/core/c_api.h)
- [c/include/cuvs/neighbors/common.h](c/include/cuvs/neighbors/common.h)
- [c/include/cuvs/neighbors/mg_common.h](c/include/cuvs/neighbors/mg_common.h)
- [c/include/cuvs/preprocessing/quantize/binary.h](c/include/cuvs/preprocessing/quantize/binary.h)
- [c/src/core/c_api.cpp](c/src/core/c_api.cpp)
- [c/tests/CMakeLists.txt](c/tests/CMakeLists.txt)
- [c/tests/cmake/header_check.cmake](c/tests/cmake/header_check.cmake)
- [c/tests/core/headers.c](c/tests/core/headers.c)
- [c/tests/core/host_alloc.cpp](c/tests/core/host_alloc.cpp)
- [examples/c/src/bruteforce_c_example.c](examples/c/src/bruteforce_c_example.c)
- [fern/docs.yml](fern/docs.yml)
- [fern/pages/c_api/index.md](fern/pages/c_api/index.md)
- [fern/pages/cpp_api/cpp-api-cluster-gmm.md](fern/pages/cpp_api/cpp-api-cluster-gmm.md)
- [fern/pages/cpp_api/index.md](fern/pages/cpp_api/index.md)
- [fern/pages/java_api/index.md](fern/pages/java_api/index.md)
- [fern/pages/lucene_api/index.md](fern/pages/lucene_api/index.md)
- [fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-cuvs2510gpusearchcodec.md](fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-cuvs2510gpusearchcodec.md)
- [fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-lucene101acceleratedhnswcodec.md](fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-lucene101acceleratedhnswcodec.md)
- [fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-luceneacceleratedhnswscalarquantizedcodec.md](fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-luceneacceleratedhnswscalarquantizedcodec.md)
- [fern/pages/neighbors/vamana.md](fern/pages/neighbors/vamana.md)
- [fern/scripts/generate_api_reference.py](fern/scripts/generate_api_reference.py)
- [java/cuvs-java/src/main/java/com/nvidia/cuvs/VamanaIndex.java](java/cuvs-java/src/main/java/com/nvidia/cuvs/VamanaIndex.java)
- [java/cuvs-java/src/main/java/com/nvidia/cuvs/VamanaIndexParams.java](java/cuvs-java/src/main/java/com/nvidia/cuvs/VamanaIndexParams.java)

</details>



## Purpose and scope

cuVS exposes APIs for multiple programming languages. This page gives a high-level map of those bindings and their relationship to the C API, shared resource handles, and DLPack tensor interoperability. Follow the child pages for language-specific implementation details. The repository’s API-reference generator identifies source locations for the C, Python, Java, Lucene, Rust, and Go APIs. [fern/scripts/generate_api_reference.py:25-40]()

Sources: [fern/scripts/generate_api_reference.py:25-40]()

---

## Architecture Overview

The C API provides a common native interface for bindings. Its public header declares the opaque `cuvsResources_t` handle and includes DLPack’s `dlpack.h`; the implementation creates the resource handle by allocating a `single_gpu_resources` object. [c/include/cuvs/core/c_api.h:8-13](), [c/include/cuvs/core/c_api.h:76-88](), [c/src/core/c_api.cpp:73-76](), [c/src/core/c_api.cpp:132-138]()

### The C API Foundation

`cuvsResources_t` is an opaque C handle for the C++ type `raft::resources`. The C API exposes operations to create and destroy that handle, configure streams, and manage memory resources. The umbrella header `cuvs/core/all.h` lists the C headers used by Rust, Go, and Java bindings, including APIs for clustering, distance, neighbors, preprocessing, and selection. [c/include/cuvs/core/c_api.h:76-88](), [c/include/cuvs/core/c_api.h:116-174](), [c/include/cuvs/core/all.h:6-31]()

Sources: [c/include/cuvs/core/c_api.h:76-88](), [c/include/cuvs/core/c_api.h:116-174](), [c/include/cuvs/core/all.h:6-31](), [c/src/core/c_api.cpp:73-76](), [c/src/core/c_api.cpp:132-138]()

### Language Interop Diagram

Diagram: Language Names Mapped to Repository API Sources

```mermaid
graph TD
    subgraph "Language Space"
        PY["Python"]
        RS["Rust"]
        GO["Go"]
        JV["Java"]
        LU["Lucene"]
    end

    subgraph "Code Entity Space"
        PYDIR["python/cuvs/cuvs"]
        RUSTDIR["rust/cuvs/src"]
        GODIR["go"]
        JAVADIR["java/cuvs-java/src/main/java"]
        LUCENEDIR["java/cuvs-lucene/src/main/java"]
        CHEADERS["c/include/cuvs/core/all.h"]
        DLPACK["dlpack/dlpack.h"]
    end

    PY --> PYDIR
    RS --> RUSTDIR
    GO --> GODIR
    JV --> JAVADIR
    LU --> LUCENEDIR
    RS --> CHEADERS
    GO --> CHEADERS
    JV --> CHEADERS
    CHEADERS --> DLPACK
```

Sources: [fern/scripts/generate_api_reference.py:25-40](), [c/include/cuvs/core/all.h:6-14](), [c/include/cuvs/core/c_api.h:8-13]()

### C API and Resource Flow

Diagram: `cuvsResourcesCreate` and the Opaque Resource Handle

```mermaid
flowchart LR
    CALLER["C API caller"]
    CREATE["cuvsResourcesCreate"]
    HANDLE["cuvsResources_t"]
    IMPL["single_gpu_resources"]
    RAFT["raft::resources"]
    HEADER["cuvs/core/c_api.h"]
    DLPACK["dlpack/dlpack.h"]

    CALLER --> CREATE
    CREATE --> IMPL
    IMPL --> HANDLE
    HANDLE --> RAFT
    HEADER --> HANDLE
    HEADER --> DLPACK
```

Sources: [c/include/cuvs/core/c_api.h:8-13](), [c/include/cuvs/core/c_api.h:76-88](), [c/src/core/c_api.cpp:73-76](), [c/src/core/c_api.cpp:132-138]()

---

## Python Bindings (Cython)

The API-reference generator reads Python sources from `python/cuvs/cuvs` without importing the package or compiling native code. For the Python package’s modules, Cython interfaces, resources, and DLPack handling, see [Python Bindings (Cython)](#5.1). [fern/scripts/generate_api_reference.py:5-9](), [fern/scripts/generate_api_reference.py:25-30]()

Sources: [fern/scripts/generate_api_reference.py:5-9](), [fern/scripts/generate_api_reference.py:25-30]()

---

## Java Bindings (FFM/Panama) & Lucene Integration

The Java API-reference source is `java/cuvs-java/src/main/java`, with an additional Java 22 source directory. The Lucene API is generated from `java/cuvs-lucene/src/main/java` and Lucene-version-specific source directories. For Java interop, resource and matrix APIs, and Lucene codecs, see [Java Bindings (FFM/Panama)](#5.2) and [cuvs-lucene: GPU-Accelerated Lucene Codecs](#5.2.1). [fern/scripts/generate_api_reference.py:31-40]()

Sources: [fern/scripts/generate_api_reference.py:31-40]()

---

## Rust Bindings

The Rust API-reference generator reads the high-level crate sources under `rust/cuvs/src`; the C umbrella header also identifies Rust as a consumer of the C API headers. For the `cuvs` and `cuvs-sys` crates, index APIs, and DLPack integration, see [Rust Bindings](#5.3). [fern/scripts/generate_api_reference.py:25-30](), [c/include/cuvs/core/all.h:6-8]()

Sources: [fern/scripts/generate_api_reference.py:25-30](), [c/include/cuvs/core/all.h:6-8]()

---

## Go Bindings

The API-reference generator reads Go sources from the repository’s `go` directory, and the C umbrella header lists Go among its binding consumers. For Go packages, resource and tensor types, and CGo integration, see [Go Bindings](#5.4). [fern/scripts/generate_api_reference.py:25-30](), [c/include/cuvs/core/all.h:6-8]()

Sources: [fern/scripts/generate_api_reference.py:25-30](), [c/include/cuvs/core/all.h:6-8]()

---

## Common Patterns Across Bindings

The C API gives language bindings a shared native boundary: `cuvsResources_t` represents the RAFT resources object, and the header includes DLPack declarations. Its resource functions expose creation, destruction, stream configuration, and workspace-related setup. The exact wrapper types and ownership conventions differ by language; see the child pages for details. [c/include/cuvs/core/c_api.h:8-13](), [c/include/cuvs/core/c_api.h:76-88](), [c/include/cuvs/core/c_api.h:116-174]()

| Shared concern | C API entity | Role |
|---|---|---|
| Native resource handle | `cuvsResources_t` | Opaque handle for `raft::resources`. [c/include/cuvs/core/c_api.h:76-80]() |
| Resource creation and cleanup | `cuvsResourcesCreate`, `cuvsResourcesDestroy` | Create and destroy the opaque handle. [c/include/cuvs/core/c_api.h:82-88](), [c/include/cuvs/core/c_api.h:116-122]() |
| Tensor interoperability | `dlpack/dlpack.h` | DLPack declarations are included by the C API header. [c/include/cuvs/core/c_api.h:8-13]() |
| API surface for bindings | `cuvs/core/all.h` | Collects C API headers for Rust, Go, and Java bindings. [c/include/cuvs/core/all.h:6-14]() |

Sources: [c/include/cuvs/core/c_api.h:8-13](), [c/include/cuvs/core/c_api.h:76-88](), [c/include/cuvs/core/c_api.h:116-174](), [c/include/cuvs/core/all.h:6-14]()

---

