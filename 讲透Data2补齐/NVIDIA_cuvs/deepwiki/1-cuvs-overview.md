<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/cuvs · page 1 cuVS Overview · fetched 2026-11-22 -->

# cuVS Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [.github/workflows/clib-build.yaml](.github/workflows/clib-build.yaml)
- [.github/workflows/matrix-job.yaml](.github/workflows/matrix-job.yaml)
- [.github/workflows/pr.yaml](.github/workflows/pr.yaml)
- [.github/workflows/test.yaml](.github/workflows/test.yaml)
- [.github/workflows/trigger-breaking-change-alert.yaml](.github/workflows/trigger-breaking-change-alert.yaml)
- [CHANGELOG.md](CHANGELOG.md)
- [RAPIDS_BRANCH](RAPIDS_BRANCH)
- [README.md](README.md)
- [cmake/RAPIDS.cmake](cmake/RAPIDS.cmake)
- [cmake/rapids_config.cmake](cmake/rapids_config.cmake)
- [cpp/CMakeLists.txt](cpp/CMakeLists.txt)
- [cpp/tests/CMakeLists.txt](cpp/tests/CMakeLists.txt)
- [examples/c/CMakeLists.txt](examples/c/CMakeLists.txt)
- [examples/cpp/CMakeLists.txt](examples/cpp/CMakeLists.txt)
- [java/internal/CMakeLists.txt](java/internal/CMakeLists.txt)
- [python/cuvs/CMakeLists.txt](python/cuvs/CMakeLists.txt)
- [python/cuvs_bench/cuvs_bench/plot/__main__.py](python/cuvs_bench/cuvs_bench/plot/__main__.py)
- [python/libcuvs/CMakeLists.txt](python/libcuvs/CMakeLists.txt)

</details>



cuVS is a high-performance, GPU-accelerated library dedicated to vector similarity search and clustering. It provides state-of-the-art implementations of Approximate Nearest Neighbor (ANN) algorithms, enabling efficient retrieval and data mining tasks on NVIDIA GPUs [README.md:24-26](). 

The library is designed to serve as a foundational building block for vector databases, recommendation systems, and Retrieval Augmented Generation (RAG) pipelines [README.md:37-45](). It leverages the RAPIDS RAFT library for low-level machine learning primitives and high-performance CUDA kernels [README.md:70-74]().

### Purpose and Scope
cuVS aims to simplify GPU acceleration for vector search by providing:
*   **Fast Index Building:** Significant speedups in creating searchable indices compared to CPU-only implementations [README.md:60]().
*   **High Throughput & Low Latency:** Optimized for both batch processing and real-time query serving [README.md:61]().
*   **Interoperability:** Support for building indices on GPUs and deploying them on CPUs where necessary [README.md:64]().
*   **Multi-language Support:** Native-feeling APIs for Python, C++, C, Rust, Go, and Java [README.md:65]().

Sources: [README.md:24-74]()

---

### Core Algorithms
cuVS implements a variety of ANN and clustering algorithms, each optimized for different hardware constraints and recall requirements.

| Algorithm Category | Key Implementations | Primary Use Case |
| :--- | :--- | :--- |
| **Graph-Based** | `CAGRA`, `HNSW`, `Vamana` | High-recall, low-latency search [README.md:89-115]() |
| **Inverted File** | `IVF-PQ`, `IVF-Flat`, `IVF-SQ` | Memory-efficient search for large-scale datasets [CHANGELOG.md:54]() |
| **Clustering** | `K-Means`, `Gaussian Mixture Models` | Data mining and unsupervised learning [README.md:48-50](), [CHANGELOG.md:61]() |
| **Primitives** | `Brute Force`, `NN-Descent` | Exact search and graph construction seeds [CHANGELOG.md:48-52]() |

Sources: [README.md:48-115](), [CHANGELOG.md:48-61]()

---

### System Integration & Code Architecture
The following diagrams illustrate how high-level search concepts map to specific code entities within the cuVS repository, bridging natural language space to code entity space.

#### Diagram 1: API Layering and Language Bindings
This diagram shows how the different language-specific libraries interface with the core C++ engine through the stable C ABI.

```mermaid
graph TD
    subgraph "Language_Bindings_Code_Entity_Space"
        PY["python/cuvs/neighbors"]
        RS["rust/cuvs"]
        JV["java/cuvs-java"]
        GO["go/cuvs"]
    end

    subgraph "Core_Interface"
        C_API["c/include/cuvs/neighbors/cagra.h"]
    end

    subgraph "Cpp_Backend"
        CPP_CORE["cpp/include/cuvs/neighbors/cagra.hpp"]
        RAFT["NVIDIA/RAFT Primitives"]
    end

    PY -- "Cython" --> C_API
    RS -- "bindgen" --> C_API
    JV -- "FFM/Panama" --> C_API
    GO -- "CGo" --> C_API
    C_API -- "Calls" --> CPP_CORE
    CPP_CORE -- "Uses" --> RAFT
```
Sources: [README.md:91-170](), [cpp/CMakeLists.txt:1-30]()

#### Diagram 2: Algorithm Execution Flow (CAGRA Example)
This diagram bridges the conceptual "Index Build" and "Search" steps to the actual function names used in the C and C++ APIs.

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        BUILD["Index Building"]
        SEARCH["Vector Search"]
        RES["Resource Management"]
    end

    subgraph "Code_Entity_Space_C_API"
        cuvsCagraBuild["cuvsCagraBuild"]
        cuvsCagraSearch["cuvsCagraSearch"]
        cuvsResourcesCreate["cuvsResourcesCreate"]
    end

    subgraph "Code_Entity_Space_CPP_API"
        cppBuild["cuvs::neighbors::cagra::build"]
        cppSearch["cuvs::neighbors::cagra::search"]
        cppRes["raft::device_resources"]
    end

    BUILD --> cuvsCagraBuild
    BUILD --> cppBuild
    SEARCH --> cuvsCagraSearch
    SEARCH --> cppSearch
    RES --> cuvsResourcesCreate
    RES --> cppRes
```
Sources: [README.md:102-140](), [CHANGELOG.md:29-37]()

---

### Repository Organization
The repository is structured to separate the core C++ implementation from its various language wrappers and benchmarking tools.

*   `cpp/`: Core C++ template library and ANN implementations [cpp/CMakeLists.txt:1-30]().
*   `c/`: Stable C ABI headers and implementation for cross-language support [examples/c/CMakeLists.txt:1-40]().
*   `examples/`: Standalone usage examples for C, C++, and other supported languages [examples/cpp/CMakeLists.txt:1-50](), [examples/c/CMakeLists.txt:1-60]().

Sources: [cpp/CMakeLists.txt:1-30](), [examples/cpp/CMakeLists.txt:1-50](), [examples/c/CMakeLists.txt:1-60]()

---

### Further Reading & Child Pages
For detailed information on specific topics, refer to the following child sections:

*   **1.1. Getting Started & Installation:** Install via Conda, pip wheels, or source; devcontainers, CUDA versions, architectures, and build scripts. For details, see [Getting Started & Installation](#1.1).
*   **1.2. Integrations & Use Cases:** Integration with OpenSearch, Elasticsearch, Lucene, ML frameworks and vector DB stacks; RAG, semantic search, and clustering use cases. For details, see [Integrations & Use Cases](#1.2).

Sources: [README.md:1-140](), [CHANGELOG.md:1-55]()

---

