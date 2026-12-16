# Page: cuVS Overview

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

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/cuda12.9-conda/devcontainer.json](.devcontainer/cuda12.9-conda/devcontainer.json)
- [.devcontainer/cuda12.9-pip/devcontainer.json](.devcontainer/cuda12.9-pip/devcontainer.json)
- [.gitignore](.gitignore)
- [VERSION](VERSION)
- [build.sh](build.sh)
- [ci/release/update-version.sh](ci/release/update-version.sh)
- [fern/pages/build.md](fern/pages/build.md)
- [fern/pages/installation/go.md](fern/pages/installation/go.md)
- [fern/pages/installation/rust.md](fern/pages/installation/rust.md)
- [java/.gitignore](java/.gitignore)
- [java/README.md](java/README.md)
- [java/build.sh](java/build.sh)
- [java/cuvs-java/pom.xml](java/cuvs-java/pom.xml)
- [java/docker-build/Dockerfile](java/docker-build/Dockerfile)
- [java/docker-build/README.md](java/docker-build/README.md)
- [java/panama-bindings/generate-bindings.sh](java/panama-bindings/generate-bindings.sh)
- [rust/Cargo.toml](rust/Cargo.toml)

</details>



## Purpose and scope

This page describes the installation and development paths evidenced by the repository configuration: Conda- and pip-based devcontainers, building components from source with `build.sh`, selecting CUDA architectures, and the repository’s version-update workflow. The supplied files do not specify user-facing Conda installation commands or pip wheel installation instructions, so those procedures are not reproduced here.

Sources: [.devcontainer/cuda12.9-conda/devcontainer.json:1-37](), [.devcontainer/cuda12.9-pip/devcontainer.json:1-33](), [build.sh:22-75]()

## Supported environments and architectures

The supplied devcontainer configurations target CUDA 12.9. One uses a Conda-oriented RAPIDS base image; the other uses a pip-oriented base image. Both declare GPU access optional for the container host. These are development-container configurations, not a complete compatibility matrix for released cuVS packages. [.devcontainer/cuda12.9-conda/devcontainer.json:2-23](), [.devcontainer/cuda12.9-pip/devcontainer.json:2-23]()

The container Dockerfile accepts a CUDA version and package-manager selection as build arguments, sets `CUDA_VERSION` and `PYTHON_PACKAGE_MANAGER`, and configures `CUDAARCHS` to `RAPIDS`. [.devcontainer/Dockerfile:6-8](), [.devcontainer/Dockerfile:27-34]()

| Concern | Repository configuration |
|---|---|
| CUDA in the supplied devcontainers | `12.9` [.devcontainer/cuda12.9-conda/devcontainer.json:5-9](), [.devcontainer/cuda12.9-pip/devcontainer.json:5-9]() |
| Container package-manager variants | `conda` and `pip` [.devcontainer/cuda12.9-conda/devcontainer.json:5-9](), [.devcontainer/cuda12.9-pip/devcontainer.json:5-9]() |
| Architectures recognized by Java’s CUDA-header lookup | `x86_64` and `aarch64` [java/panama-bindings/generate-bindings.sh:13-30]() |
| CMake CUDA architecture selection | `--gpu-arch` values are passed to CMake’s `CUDA_ARCHITECTURES`; `--allgpuarch` requests all supported GPU architectures [build.sh:47-54]() |

Sources: [.devcontainer/cuda12.9-conda/devcontainer.json:5-9](), [.devcontainer/cuda12.9-pip/devcontainer.json:5-9](), [.devcontainer/Dockerfile:27-34](), [java/panama-bindings/generate-bindings.sh:13-30](), [build.sh:47-54]()

## Installation via Conda

The repository includes a Conda devcontainer configuration. It selects `PYTHON_PACKAGE_MANAGER` as `conda`, uses a RAPIDS Mambaforge base image, and mounts persistent Conda package and environment directories from the host workspace’s parent directory. This configuration is a development environment; the supplied files do not include a Conda package installation command or package dependency specification. [.devcontainer/cuda12.9-conda/devcontainer.json:2-9](), [.devcontainer/cuda12.9-conda/devcontainer.json:28-37]()

The container’s `hostRequirements` marks GPU availability as optional. The configuration adds RAPIDS build utilities and mounts the cuVS checkout at `/home/coder/cuvs`. [.devcontainer/cuda12.9-conda/devcontainer.json:21-31](), [.devcontainer/cuda12.9-conda/devcontainer.json:39-45]()

Sources: [.devcontainer/cuda12.9-conda/devcontainer.json:2-9](), [.devcontainer/cuda12.9-conda/devcontainer.json:21-45]()

## Installation via pip wheels

The supplied files show a pip-oriented devcontainer, but do not document a command for installing a released cuVS pip wheel. The devcontainer selects `PYTHON_PACKAGE_MANAGER` as `pip`, uses a CUDA 12.9 RAPIDS C++ base image, and configures `PIP_EXTRA_INDEX_URL` for the RAPIDS nightly wheel index. The latter is a container environment setting and should not be taken as a general release-installation instruction. [.devcontainer/cuda12.9-pip/devcontainer.json:2-9](), [.devcontainer/cuda12.9-pip/devcontainer.json:21-33]()

The pip container also enables CUDA-related features for cuBLAS, cuSOLVER, cuRAND, and cuSPARSE. [.devcontainer/cuda12.9-pip/devcontainer.json:25-33]()

Sources: [.devcontainer/cuda12.9-pip/devcontainer.json:2-9](), [.devcontainer/cuda12.9-pip/devcontainer.json:21-33]()

## Building from source

The repository-root `build.sh` is the unified entry point for building cuVS components. It recognizes targets for the C++ library, Python, Rust, Go, Java, Lucene, documentation, tests, ANN benchmarks, examples, and a standalone C library tarball. With no arguments, its help text describes the default action as building `libcuvs`, tests, and cuVS targets. [build.sh:22-37](), [build.sh:75-76]()

### The `build.sh` entry point

`build.sh` resolves the repository directory relative to the script, establishes component build directories, and defaults the CMake generator to Ninja. The default C++ build directory is `cpp/build`; the installation prefix is selected from `INSTALL_PREFIX`, `PREFIX`, `CONDA_PREFIX`, or the build directory’s `install` subdirectory, in that order. [build.sh:18-20](), [build.sh:77-93](), [build.sh:120-128]()

| Target or option | Purpose |
|---|---|
| `clean` | Remove existing build artifacts and configuration. [build.sh:22-27]() |
| `libcuvs` | Build the C++ code and its C-wrapper library. [build.sh:26-27]() |
| `python`, `rust`, `go`, `java` | Build the corresponding language package or bindings. [build.sh:28-31]() |
| `lucene` | Build the cuvs-lucene codecs; the help text notes that Java bindings are required. [build.sh:31-32]() |
| `docs`, `tests`, `bench-ann`, `examples` | Build documentation, tests, end-to-end ANN benchmarks, or examples. [build.sh:33-36]() |
| `tarball` | Build a standalone C library tarball with Docker. [build.sh:37]() |
| `--gpu-arch` | Pass selected CUDA architecture values to CMake’s `CUDA_ARCHITECTURES`. [build.sh:47-54]() |
| `--allgpuarch` | Build for all supported GPU architectures. [build.sh:47-48]() |
| `--no-mg` | Disable multi-GPU support. [build.sh:55]() |
| `-g`, `-v`, `-n` | Select debug, verbose, or no-install build behavior. [build.sh:39-44]() |

Sources: [build.sh:18-37](), [build.sh:39-69](), [build.sh:75-128]()

### CUDA architecture selection

The `--gpu-arch` option passes its values to CMake’s `CUDA_ARCHITECTURES` property. The script’s help distinguishes `-virtual` architectures, which generate PTX, from `-real` architectures, which generate SASS, and recommends `-real` when unsure. `--allgpuarch` is the alternative when the build should target all supported GPU architectures. [build.sh:47-54]()

Sources: [build.sh:47-54]()

### Build orchestration and code entities

This diagram connects the user-facing build targets to the component names and build directories declared by `build.sh`. The script’s help identifies the targets; its directory variables identify the corresponding build locations. [build.sh:22-37](), [build.sh:77-93]()

**Diagram: `build.sh` targets and component build directories**

```mermaid
graph TD
    User["Developer selects a build target"] --> Script["build.sh"]
    Script --> Libcuvs["libcuvs"]
    Script --> Python["python"]
    Script --> Rust["rust"]
    Script --> Go["go"]
    Script --> Java["java"]
    Script --> Lucene["lucene"]
    Script --> Tests["tests"]
    Script --> Bench["bench-ann"]
    Script --> Examples["examples"]
    Libcuvs --> CppBuild["cpp/build"]
    Python --> PythonBuild["python/cuvs/_skbuild"]
    Rust --> RustBuild["rust/target"]
    Java --> JavaBuild["java/cuvs-java/target"]
    Java --> JavaInternal["java/internal/build"]
    Lucene --> LuceneTargets["java/cuvs-lucene/target"]
```

Sources: [build.sh:22-37](), [build.sh:77-93]()

### Java build path

The top-level build script exposes a `java` target and a `lucene` target, with Lucene identified as depending on the Java bindings. [build.sh:30-32]()

For the Java module, `java/build.sh` detects the CUDA major version through `nvcc`, derives a Maven build profile from that version and the host architecture, configures and builds `java/internal`, regenerates Panama FFM bindings, and runs Maven verification for `cuvs-java`. The script uses `CMAKE_PREFIX_PATH` when provided; otherwise, it defaults to `../cpp/build`. [java/build.sh:14-32](), [java/build.sh:43-52]()

The binding-generation script maps `x86_64` to `x86_64-linux` and `aarch64` to `sbsa-linux` when locating CUDA headers. It searches the active Conda prefix before `/usr/local/cuda`, and exits with an error if it cannot find a suitable include directory. [java/panama-bindings/generate-bindings.sh:13-30]()

Sources: [build.sh:30-32](), [java/build.sh:14-32](), [java/build.sh:43-52](), [java/panama-bindings/generate-bindings.sh:13-30]()

### Build flow: natural-language tasks and code entities

The diagram maps common developer tasks to the repository’s concrete scripts and configuration entities. The Java edges reflect the behavior in `java/build.sh`; the devcontainer edges reflect the files’ declared image arguments and Dockerfile path. [.devcontainer/cuda12.9-conda/devcontainer.json:2-9](), [.devcontainer/cuda12.9-pip/devcontainer.json:2-9](), [build.sh:22-37](), [java/build.sh:28-32](), [java/build.sh:43-52]()

**Diagram: developer tasks mapped to build-system entities**

```mermaid
graph LR
    SourceBuild["Build cuVS components"] --> BuildScript["build.sh"]
    BuildScript --> CppTarget["libcuvs"]
    BuildScript --> PythonTarget["python"]
    BuildScript --> RustTarget["rust"]
    BuildScript --> GoTarget["go"]
    BuildScript --> JavaTarget["java"]
    JavaTarget --> JavaBuildScript["java/build.sh"]
    JavaBuildScript --> InternalCMake["java/internal"]
    JavaBuildScript --> PanamaGenerator["java/panama-bindings/generate-bindings.sh"]
    JavaBuildScript --> MavenModule["java/cuvs-java"]
    CondaDev["Conda development container"] --> CondaConfig[".devcontainer/cuda12.9-conda/devcontainer.json"]
    PipDev["Pip development container"] --> PipConfig[".devcontainer/cuda12.9-pip/devcontainer.json"]
    CondaConfig --> DevcontainerDockerfile[".devcontainer/Dockerfile"]
    PipConfig --> DevcontainerDockerfile
```

Sources: [build.sh:22-37](), [java/build.sh:28-32](), [java/build.sh:43-52](), [java/panama-bindings/generate-bindings.sh:8-30](), [.devcontainer/cuda12.9-conda/devcontainer.json:2-9](), [.devcontainer/cuda12.9-pip/devcontainer.json:2-9](), [.devcontainer/Dockerfile:6-34]()

## Devcontainer setup

The repository provides separate CUDA 12.9 devcontainer configurations for Conda and pip workflows. Both point to `.devcontainer/Dockerfile`, use RAPIDS base images, declare GPU requirements as optional, and mount the checkout into `/home/coder/cuvs`. [.devcontainer/cuda12.9-conda/devcontainer.json:2-9](), [.devcontainer/cuda12.9-conda/devcontainer.json:21-31](), [.devcontainer/cuda12.9-pip/devcontainer.json:2-9](), [.devcontainer/cuda12.9-pip/devcontainer.json:21-23]()

The shared Dockerfile accepts the selected base image through `BASE` and selects the package-manager base stage using `PYTHON_PACKAGE_MANAGER`. It sets `CUDA_VERSION` from the configured CUDA value and sets `CUDAARCHS` to `RAPIDS`. [.devcontainer/Dockerfile:6-8](), [.devcontainer/Dockerfile:21-34]()

**Diagram: devcontainer configuration to container build inputs**

```mermaid
graph TD
    CondaChoice["Conda development environment"] --> CondaJson[".devcontainer/cuda12.9-conda/devcontainer.json"]
    PipChoice["Pip development environment"] --> PipJson[".devcontainer/cuda12.9-pip/devcontainer.json"]
    CondaJson --> Dockerfile[".devcontainer/Dockerfile"]
    PipJson --> Dockerfile
    CondaJson --> CondaManager["PYTHON_PACKAGE_MANAGER=conda"]
    PipJson --> PipManager["PYTHON_PACKAGE_MANAGER=pip"]
    CondaJson --> Cuda129["CUDA=12.9"]
    PipJson --> Cuda129
    Dockerfile --> CudaArchs["CUDAARCHS=RAPIDS"]
```

Sources: [.devcontainer/cuda12.9-conda/devcontainer.json:2-9](), [.devcontainer/cuda12.9-pip/devcontainer.json:2-9](), [.devcontainer/Dockerfile:6-8](), [.devcontainer/Dockerfile:21-34]()

## Versioning and release

`ci/release/update-version.sh` documents a `YY.MM.PP` version format and supports `main` or `release` run contexts. It writes the new full version to the repository’s `VERSION` file and updates `RAPIDS_BRANCH` according to the selected context. [ci/release/update-version.sh:8-19](), [ci/release/update-version.sh:64-105]()

The script updates dependency pins in `dependencies.yaml`, Conda environment files, and Python `pyproject.toml` files. It also updates the Rust workspace version after removing leading zeroes from the version components. [ci/release/update-version.sh:107-129](), [ci/release/update-version.sh:157-159]()

The Java Maven project declares its artifact version in `java/cuvs-java/pom.xml`; the project comment says this version is automatically updated when the release script is invoked. [java/cuvs-java/pom.xml:9-16]()

Sources: [ci/release/update-version.sh:8-19](), [ci/release/update-version.sh:64-105](), [ci/release/update-version.sh:107-129](), [ci/release/update-version.sh:157-159](), [java/cuvs-java/pom.xml:9-16]()

---

# Page: Integrations & Use Cases

# Integrations & Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/java/cuvs-java/pom.xml](examples/java/cuvs-java/pom.xml)
- [examples/java/cuvs-lucene/pom.xml](examples/java/cuvs-lucene/pom.xml)
- [fern/pages/installation/java.md](fern/pages/installation/java.md)
- [java/cuvs-lucene/README.md](java/cuvs-lucene/README.md)
- [java/cuvs-lucene/build.sh](java/cuvs-lucene/build.sh)
- [java/cuvs-lucene/lucene-10.2/src/main/java/com/nvidia/cuvs/lucene/LuceneCompat.java](java/cuvs-lucene/lucene-10.2/src/main/java/com/nvidia/cuvs/lucene/LuceneCompat.java)
- [java/cuvs-lucene/lucene-10.3/src/main/java/com/nvidia/cuvs/lucene/LuceneCompat.java](java/cuvs-lucene/lucene-10.3/src/main/java/com/nvidia/cuvs/lucene/LuceneCompat.java)
- [java/cuvs-lucene/lucene-10.4/src/main/java/com/nvidia/cuvs/lucene/LuceneCompat.java](java/cuvs-lucene/lucene-10.4/src/main/java/com/nvidia/cuvs/lucene/LuceneCompat.java)
- [java/cuvs-lucene/pom.xml](java/cuvs-lucene/pom.xml)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/BaseAcceleratedHNSWScalarQuantizedVectorsFormat.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/BaseAcceleratedHNSWScalarQuantizedVectorsFormat.java)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVSCodecs.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVSCodecs.java)
- [python/cuvs_bench/cuvs_bench/backends/__init__.py](python/cuvs_bench/cuvs_bench/backends/__init__.py)
- [python/cuvs_bench/cuvs_bench/backends/base.py](python/cuvs_bench/cuvs_bench/backends/base.py)
- [python/cuvs_bench/cuvs_bench/backends/cpp_gbench.py](python/cuvs_bench/cuvs_bench/backends/cpp_gbench.py)
- [python/cuvs_bench/cuvs_bench/backends/elasticsearch.py](python/cuvs_bench/cuvs_bench/backends/elasticsearch.py)
- [python/cuvs_bench/cuvs_bench/backends/opensearch.py](python/cuvs_bench/cuvs_bench/backends/opensearch.py)
- [python/cuvs_bench/cuvs_bench/backends/search_spaces.py](python/cuvs_bench/cuvs_bench/backends/search_spaces.py)
- [python/cuvs_bench/cuvs_bench/orchestrator/__init__.py](python/cuvs_bench/cuvs_bench/orchestrator/__init__.py)
- [python/cuvs_bench/cuvs_bench/orchestrator/config_loaders.py](python/cuvs_bench/cuvs_bench/orchestrator/config_loaders.py)
- [python/cuvs_bench/cuvs_bench/orchestrator/orchestrator.py](python/cuvs_bench/cuvs_bench/orchestrator/orchestrator.py)
- [python/cuvs_bench/cuvs_bench/run/__main__.py](python/cuvs_bench/cuvs_bench/run/__main__.py)
- [python/cuvs_bench/cuvs_bench/run/run.py](python/cuvs_bench/cuvs_bench/run/run.py)
- [python/cuvs_bench/cuvs_bench/run/runners.py](python/cuvs_bench/cuvs_bench/run/runners.py)
- [python/cuvs_bench/cuvs_bench/tests/test_cpp_gbench.py](python/cuvs_bench/cuvs_bench/tests/test_cpp_gbench.py)
- [python/cuvs_bench/cuvs_bench/tests/test_data_export.py](python/cuvs_bench/cuvs_bench/tests/test_data_export.py)
- [python/cuvs_bench/cuvs_bench/tests/test_modularization.py](python/cuvs_bench/cuvs_bench/tests/test_modularization.py)
- [python/cuvs_bench/cuvs_bench/tests/test_opensearch.py](python/cuvs_bench/cuvs_bench/tests/test_opensearch.py)
- [python/cuvs_bench/cuvs_bench/tests/test_registry.py](python/cuvs_bench/cuvs_bench/tests/test_registry.py)
- [python/cuvs_bench/cuvs_bench/tests/test_run.py](python/cuvs_bench/cuvs_bench/tests/test_run.py)

</details>



## Purpose and scope

This page describes integration points and workload patterns supported by the provided code. It focuses on `cuvs-lucene`, which integrates cuVS with Apache Lucene, and `cuvs-bench`, whose backend-oriented design includes configuration for external search systems. The provided files do not establish implementation details for ML-framework integrations, general vector-database integrations, or production RAG pipelines, so those are not described as implemented features here. [java/cuvs-lucene/README.md:3-4]()[python/cuvs_bench/cuvs_bench/orchestrator/orchestrator.py:32-40]()[python/cuvs_bench/cuvs_bench/run/__main__.py:177-182]()

Sources: [java/cuvs-lucene/README.md:3-4](), [python/cuvs_bench/cuvs_bench/orchestrator/orchestrator.py:32-40](), [python/cuvs_bench/cuvs_bench/run/__main__.py:177-182]()

---

## Ecosystem Integration Architecture

The code shown here exposes two concrete integration surfaces: Lucene codecs for vector indexing and search, and `cuvs-bench` backend configuration for benchmark runs. The diagrams map workload language to code entities; they do not imply that RAG, semantic search, or any particular database deployment is implemented by these modules. [java/cuvs-lucene/README.md:14-28]()[python/cuvs_bench/cuvs_bench/orchestrator/orchestrator.py:32-40]()[python/cuvs_bench/cuvs_bench/run/__main__.py:177-182]()

Sources: [java/cuvs-lucene/README.md:14-28](), [python/cuvs_bench/cuvs_bench/orchestrator/orchestrator.py:32-40](), [python/cuvs_bench/cuvs_bench/run/__main__.py:177-182]()

### Natural Language to Code Entity Mapping (Database & Search Focus)

This mapping connects semantic-search and retrieval workload concepts to the concrete Lucene codec factory and benchmark orchestration/configuration entities. `OpenSearch` and `elastic` are accepted backend-type values in the CLI configuration contract; the supplied excerpts do not show their backend implementation details. [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVSCodecs.java:45-64]()[python/cuvs_bench/cuvs_bench/run/__main__.py:177-182]()

**Diagram: Workload concepts mapped to integration code entities**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Retrieval["Retrieval workload"]
        Semantic["Semantic search"]
        Benchmark["Search-system benchmarking"]
    end

    subgraph "IntegrationCode"
        Factory["CuVSCodecs.acceleratedHNSW()"]
        Orchestrator["BenchmarkOrchestrator"]
        BackendType["backend field: opensearch or elastic"]
    end

    subgraph "ImplementationSpace"
        Compat["LuceneCompat.acceleratedHNSWCodec()"]
        Loader["ConfigLoader.load()"]
    end

    Retrieval --> Factory
    Semantic --> Factory
    Factory --> Compat
    Benchmark --> Orchestrator
    Orchestrator --> BackendType
    Orchestrator --> Loader
```

Sources: [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVSCodecs.java:45-64](), [java/cuvs-lucene/lucene-10.2/src/main/java/com/nvidia/cuvs/lucene/LuceneCompat.java:92-100](), [python/cuvs_bench/cuvs_bench/orchestrator/orchestrator.py:32-40](), [python/cuvs_bench/cuvs_bench/orchestrator/config_loaders.py:128-149](), [python/cuvs_bench/cuvs_bench/run/__main__.py:177-182]()

### Natural Language to Code Entity Mapping (Lucene Index Lifecycle)

For Lucene applications, the integration boundary is a `KnnVectorsFormat` or `Codec` created through `CuVSCodecs`. The factory checks Lucene-version compatibility and delegates to release-specific methods in `LuceneCompat`. [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVSCodecs.java:30-64]()[java/cuvs-lucene/lucene-10.2/src/main/java/com/nvidia/cuvs/lucene/LuceneCompat.java:92-124]()

**Diagram: Lucene vector workload mapped to codec creation**

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Build["Build vector index"]
        Search["Search vector index"]
        Quantized["Reduce vector index footprint"]
    end

    subgraph "PublicIntegration"
        HNSW["CuVSCodecs.acceleratedHNSW()"]
        GPU["CuVSCodecs.gpuSearch()"]
        SQ["CuVSCodecs.acceleratedHNSWScalarQuantized()"]
        BQ["CuVSCodecs.acceleratedHNSWBinaryQuantized()"]
    end

    subgraph "LuceneCodeEntitySpace"
        HNSWCompat["LuceneCompat.acceleratedHNSWCodec()"]
        GPUCompat["LuceneCompat.gpuSearchCodec()"]
        SQCompat["LuceneCompat.acceleratedHNSWScalarQuantizedCodec()"]
        BQCompat["LuceneCompat.acceleratedHNSWBinaryQuantizedCodec()"]
    end

    Build --> HNSW
    Search --> GPU
    Quantized --> SQ
    Quantized --> BQ
    HNSW --> HNSWCompat
    GPU --> GPUCompat
    SQ --> SQCompat
    BQ --> BQCompat
```

Sources: [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVSCodecs.java:45-64](), [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVSCodecs.java:87-105](), [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVSCodecs.java:131-149](), [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVSCodecs.java:175-191](), [java/cuvs-lucene/lucene-10.2/src/main/java/com/nvidia/cuvs/lucene/LuceneCompat.java:92-124]()

---

## Vector Database & Framework Integrations

The concrete integration described in the supplied code is Apache Lucene. `cuvs-lucene` provides pluggable `KnnVectorsFormat` implementations that offload vector index construction—and, for one codec family, search—to cuVS-backed GPU paths. The benchmark CLI also accepts backend configuration naming `opensearch` or `elastic`; the supplied files do not provide enough implementation detail to describe those backends’ indexing or query behavior. [java/cuvs-lucene/README.md:14-28]()[python/cuvs_bench/cuvs_bench/run/__main__.py:177-182]()

Sources: [java/cuvs-lucene/README.md:14-28](), [python/cuvs_bench/cuvs_bench/run/__main__.py:177-182]()

### 1. Apache Lucene (`cuvs-lucene`)

`cuvs-lucene` implements a pluggable Lucene `KnnVectorsFormat` integration. Applications create codecs through `CuVSCodecs`, which guards against using an artifact with an incompatible Lucene release and delegates codec construction to the module-specific `LuceneCompat`. [java/cuvs-lucene/README.md:14-16]()[java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVSCodecs.java:30-64]()[java/cuvs-lucene/lucene-10.2/src/main/java/com/nvidia/cuvs/lucene/LuceneCompat.java:92-124]()

| Integration option | Build/search role | Format or compatibility detail |
|---|---|---|
| `CuVSCodecs.acceleratedHNSW()` | GPU-accelerated HNSW construction with CPU HNSW search. | Writes standard Lucene HNSW format, readable through the standard Lucene reader. It can fall back to CPU graph construction when no GPU is present. [java/cuvs-lucene/README.md:18-20]() |
| `CuVSCodecs.acceleratedHNSWScalarQuantized()` | Builds HNSW over scalar-quantized vectors. | Provides a quantized alternative; the format name and codec generation vary with supported Lucene versions. [java/cuvs-lucene/README.md:20-21]()[java/cuvs-lucene/README.md:25-32]() |
| `CuVSCodecs.acceleratedHNSWBinaryQuantized()` | Builds HNSW over binary-quantized vectors. | Uses a binary-quantized vector representation. [java/cuvs-lucene/README.md:20-21]() |
| `CuVSCodecs.gpuSearch()` | GPU-accelerated build and GPU search. | Requires a GPU. [java/cuvs-lucene/README.md:22-23]() |

The factory methods in `CuVSCodecs` call `LuceneVersionGuard.ensureCompatible()` before delegating to `LuceneCompat`. For example, `acceleratedHNSW(AcceleratedHNSWParams)` delegates to `LuceneCompat.acceleratedHNSWCodec(params)`, while the GPU-search codec path delegates to `LuceneCompat.gpuSearchCodec(params, filterCacheConfig)`. [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVSCodecs.java:41-43]()[java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVSCodecs.java:61-64]()[java/cuvs-lucene/lucene-10.2/src/main/java/com/nvidia/cuvs/lucene/LuceneCompat.java:94-100]()[java/cuvs-lucene/lucene-10.2/src/main/java/com/nvidia/cuvs/lucene/LuceneCompat.java:118-124]()

Lucene minor releases have different codec APIs. The Maven parent builds a separate module per supported Lucene version, with shared sources and compatibility code selected for each module. `CuVSCodecs.checkLuceneVersion()` provides an explicit startup check; the README recommends calling it when applications should fail early on a mismatch. [java/cuvs-lucene/pom.xml:57-88]()[java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVSCodecs.java:30-43]()[java/cuvs-lucene/README.md:50-66]()

**Build and runtime requirements:** the README specifies CUDA Toolkit 12.2+, an Ampere-or-newer GPU for accelerated paths, JDK 21 or newer, and Maven 3.10+. GPU acceleration requires a JDK 22-or-newer runtime; JDK 21 runs the accelerated HNSW codecs’ graph construction on the CPU, while the GPU-search codec is unavailable. Native cuVS libraries must be installed separately and discoverable by the JVM. [java/cuvs-lucene/README.md:39-46]()[fern/pages/installation/java.md:68-74]()[fern/pages/installation/java.md:98-100]()

The build script checks for the `cuvs-java` artifact in the local Maven repository, adds a local native-library directory to `LD_LIBRARY_PATH` when available, and runs Maven `clean install` across the Lucene modules. Tests can be enabled with `--run-java-tests`. [java/cuvs-lucene/build.sh:21-40]()[java/cuvs-lucene/build.sh:43-49]()

Sources: [java/cuvs-lucene/README.md:14-32](), [java/cuvs-lucene/README.md:39-46](), [java/cuvs-lucene/README.md:50-66](), [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVSCodecs.java:30-64](), [java/cuvs-lucene/lucene-10.2/src/main/java/com/nvidia/cuvs/lucene/LuceneCompat.java:92-124](), [java/cuvs-lucene/pom.xml:57-88](), [java/cuvs-lucene/build.sh:21-49](), [fern/pages/installation/java.md:68-74](), [fern/pages/installation/java.md:98-100]()

### 2. OpenSearch & Elasticsearch (`cuvs-bench` Backends)

The `cuvs-bench` command-line interface accepts a `--backend-config` YAML file whose `backend` field identifies a backend type; its help text gives `opensearch` and `elastic` as examples. Backend-specific values are passed through as parameters. The orchestrator is designed around a backend registry and backend-specific configuration loaders, but the provided excerpts do not show the OpenSearch or Elasticsearch backend implementations. [python/cuvs_bench/cuvs_bench/run/__main__.py:177-182]()[python/cuvs_bench/cuvs_bench/orchestrator/orchestrator.py:32-40]()[python/cuvs_bench/cuvs_bench/orchestrator/orchestrator.py:71-88]()

For benchmark configuration, `ConfigLoader.load()` loads dataset YAML, resolves a dataset, constructs `DatasetConfig`, discovers algorithm groups, expands build and search parameter grids, and delegates backend-specific construction of `BenchmarkConfig` objects. `BenchmarkConfig` carries index configurations and backend-specific settings. [python/cuvs_bench/cuvs_bench/orchestrator/config_loaders.py:52-71]()[python/cuvs_bench/cuvs_bench/orchestrator/config_loaders.py:128-149]()[python/cuvs_bench/cuvs_bench/orchestrator/config_loaders.py:169-205]()

| Concern | Code entity | Role |
|---|---|---|
| Select backend | `BenchmarkOrchestrator(backend_type=...)` | Resolves backend and config-loader classes through the registry. [python/cuvs_bench/cuvs_bench/orchestrator/orchestrator.py:71-88]() |
| Supply backend settings | `--backend-config` | Accepts YAML with a `backend` field and passes remaining fields as backend-specific parameters. [python/cuvs_bench/cuvs_bench/run/__main__.py:177-182]() |
| Normalize benchmark setup | `ConfigLoader.load()` | Builds dataset and benchmark configurations from shared inputs and backend hooks. [python/cuvs_bench/cuvs_bench/orchestrator/config_loaders.py:128-149]()[python/cuvs_bench/cuvs_bench/orchestrator/config_loaders.py:169-205]() |
| Run measurements | `BenchmarkOrchestrator.run_benchmark()` | Coordinates build/search execution and returns benchmark results. [python/cuvs_bench/cuvs_bench/orchestrator/orchestrator.py:90-104]() |

**Sources:** [python/cuvs_bench/cuvs_bench/run/__main__.py:177-182](), [python/cuvs_bench/cuvs_bench/orchestrator/orchestrator.py:32-40](), [python/cuvs_bench/cuvs_bench/orchestrator/orchestrator.py:71-104](), [python/cuvs_bench/cuvs_bench/orchestrator/config_loaders.py:52-71](), [python/cuvs_bench/cuvs_bench/orchestrator/config_loaders.py:128-149](), [python/cuvs_bench/cuvs_bench/orchestrator/config_loaders.py:169-205]()

---

## Integration Execution Flow

The flow below separates the documented Lucene codec factory path from details not present in the supplied sources. `CuVSCodecs` checks version compatibility and delegates to the Lucene-version-specific compatibility class. The Lucene README describes which codec choices build on the GPU and which support GPU search; the provided excerpts do not show the complete native-call chain for query execution. [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVSCodecs.java:41-64]()[java/cuvs-lucene/lucene-10.2/src/main/java/com/nvidia/cuvs/lucene/LuceneCompat.java:92-124]()[java/cuvs-lucene/README.md:18-23]()

Sources: [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVSCodecs.java:41-64](), [java/cuvs-lucene/lucene-10.2/src/main/java/com/nvidia/cuvs/lucene/LuceneCompat.java:92-124](), [java/cuvs-lucene/README.md:18-23]()

### Pluggable Codec Execution Flow

**Diagram: Lucene codec selection and delegation**

```mermaid
graph TD
    App["Lucene application"]
    Factory["CuVSCodecs.acceleratedHNSW(params)"]
    Guard["LuceneVersionGuard.ensureCompatible()"]
    Compat["LuceneCompat.acceleratedHNSWCodec(params)"]
    Codec["Lucene101AcceleratedHNSWCodec"]
    GPUBuild["GPU HNSW graph construction"]
    CPUSearch["Standard Lucene CPU HNSW search"]
    GPUCodec["CuVSCodecs.gpuSearch()"]
    GPUCompat["LuceneCompat.gpuSearchCodec(params, filterCacheConfig)"]
    GPUSearch["GPU build and GPU search"]

    App --> Factory
    Factory --> Guard
    Guard --> Compat
    Compat --> Codec
    Codec --> GPUBuild
    Codec --> CPUSearch
    App --> GPUCodec
    GPUCodec --> Guard
    Guard --> GPUCompat
    GPUCompat --> GPUSearch
```

Sources: [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVSCodecs.java:41-64](), [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVSCodecs.java:175-191](), [java/cuvs-lucene/lucene-10.2/src/main/java/com/nvidia/cuvs/lucene/LuceneCompat.java:92-100](), [java/cuvs-lucene/lucene-10.2/src/main/java/com/nvidia/cuvs/lucene/LuceneCompat.java:118-124](), [java/cuvs-lucene/README.md:18-23]()

### Benchmark Configuration and Run Flow

The benchmark command can supply dataset and algorithm options and optionally select an external backend through `--backend-config`. `BenchmarkOrchestrator` resolves the backend and its loader; the loader standardizes dataset and benchmark configurations before the orchestrator runs build/search work and collects results. [python/cuvs_bench/cuvs_bench/run/__main__.py:177-182]()[python/cuvs_bench/cuvs_bench/orchestrator/orchestrator.py:71-104]()[python/cuvs_bench/cuvs_bench/orchestrator/config_loaders.py:169-205]()

**Diagram: Benchmark setup mapped to orchestration entities**

```mermaid
graph LR
    CLI["cuvs_bench.run.__main__.main"]
    BackendConfig["--backend-config: backend field"]
    Orchestrator["BenchmarkOrchestrator"]
    Registry["get_backend_class() and get_config_loader()"]
    Loader["ConfigLoader.load()"]
    Dataset["DatasetConfig"]
    BenchConfigs["List of BenchmarkConfig"]
    Run["run_benchmark()"]
    Results["BuildResult and SearchResult"]

    CLI --> BackendConfig
    CLI --> Orchestrator
    Orchestrator --> Registry
    Registry --> Loader
    Loader --> Dataset
    Loader --> BenchConfigs
    BenchConfigs --> Run
    Run --> Results
```

Sources: [python/cuvs_bench/cuvs_bench/run/__main__.py:177-207](), [python/cuvs_bench/cuvs_bench/orchestrator/orchestrator.py:71-104](), [python/cuvs_bench/cuvs_bench/orchestrator/config_loaders.py:52-71](), [python/cuvs_bench/cuvs_bench/orchestrator/config_loaders.py:128-149](), [python/cuvs_bench/cuvs_bench/orchestrator/config_loaders.py:169-205]()

---

## Key Use Cases

The sources support describing Lucene vector indexing/search integration and configurable benchmarking. The workload examples below are use-case framings of those capabilities, not claims that the supplied code implements an end-to-end RAG system, framework adapter, or clustering pipeline.

### 1. Retrieval-Augmented Generation (RAG) & Semantic Search

A Lucene application can use `cuvs-lucene` codecs to build vector indexes through cuVS-backed paths. The standard-format accelerated HNSW option retains CPU-side Lucene search, while `CuVSCodecs.gpuSearch()` provides a codec for GPU build and GPU search. These are vector retrieval building blocks; the supplied sources do not describe prompt construction, document chunking, embedding generation, or RAG orchestration. [java/cuvs-lucene/README.md:14-23]()[java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVSCodecs.java:45-64]()[java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVSCodecs.java:175-191]()

### 2. Search-System Benchmarking

`cuvs-bench` supports benchmark runs through a pluggable backend and configuration-loader architecture. The CLI exposes dataset, algorithm, build/search, and backend-configuration options; `BenchmarkOrchestrator` coordinates the run and returns build/search results. The backend configuration help names `opensearch` and `elastic`, but the supplied excerpts do not establish specific engine features or performance behavior. [python/cuvs_bench/cuvs_bench/run/__main__.py:22-97]()[python/cuvs_bench/cuvs_bench/run/__main__.py:177-207]()[python/cuvs_bench/cuvs_bench/orchestrator/orchestrator.py:32-40]()[python/cuvs_bench/cuvs_bench/orchestrator/orchestrator.py:90-104]()

### 3. Clustering and Data Preparation

The supplied files for this page do not show clustering implementations or their APIs. Clustering is therefore outside the integration details documented here; consult the clustering and preprocessing documentation for those code paths.

Sources: [java/cuvs-lucene/README.md:14-23](), [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVSCodecs.java:45-64](), [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVSCodecs.java:175-191](), [python/cuvs_bench/cuvs_bench/run/__main__.py:22-97](), [python/cuvs_bench/cuvs_bench/run/__main__.py:177-207](), [python/cuvs_bench/cuvs_bench/orchestrator/orchestrator.py:32-40](), [python/cuvs_bench/cuvs_bench/orchestrator/orchestrator.py:90-104]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/src/neighbors/brute_force.cpp](c/src/neighbors/brute_force.cpp)
- [c/src/neighbors/ivf_flat.cpp](c/src/neighbors/ivf_flat.cpp)
- [c/src/neighbors/mg_ivf_flat.cpp](c/src/neighbors/mg_ivf_flat.cpp)
- [c/src/neighbors/mg_ivf_pq.cpp](c/src/neighbors/mg_ivf_pq.cpp)
- [cpp/bench/ann/src/cuvs/cuvs_ann_bench_param_parser.h](cpp/bench/ann/src/cuvs/cuvs_ann_bench_param_parser.h)
- [cpp/bench/ann/src/cuvs/cuvs_cagra_diskann_wrapper.h](cpp/bench/ann/src/cuvs/cuvs_cagra_diskann_wrapper.h)
- [cpp/bench/ann/src/cuvs/cuvs_cagra_wrapper.h](cpp/bench/ann/src/cuvs/cuvs_cagra_wrapper.h)
- [cpp/cmake/thirdparty/get_cuvs.cmake](cpp/cmake/thirdparty/get_cuvs.cmake)
- [cpp/cmake/thirdparty/get_raft.cmake](cpp/cmake/thirdparty/get_raft.cmake)
- [cpp/include/cuvs/neighbors/common.hpp](cpp/include/cuvs/neighbors/common.hpp)
- [cpp/include/cuvs/util/file_io.hpp](cpp/include/cuvs/util/file_io.hpp)
- [cpp/src/neighbors/brute_force_serialize.cu](cpp/src/neighbors/brute_force_serialize.cu)
- [cpp/src/neighbors/ivf_flat/ivf_flat_serialize.cuh](cpp/src/neighbors/ivf_flat/ivf_flat_serialize.cuh)
- [examples/README.md](examples/README.md)
- [examples/cmake/thirdparty/get_cuvs.cmake](examples/cmake/thirdparty/get_cuvs.cmake)
- [examples/cpp/src/balanced_kmeans_example.cu](examples/cpp/src/balanced_kmeans_example.cu)
- [python/cuvs_bench/cuvs_bench/config/algos/constraints/__init__.py](python/cuvs_bench/cuvs_bench/config/algos/constraints/__init__.py)
- [python/cuvs_bench/cuvs_bench/config/algos/cuvs_cagra.yaml](python/cuvs_bench/cuvs_bench/config/algos/cuvs_cagra.yaml)

</details>



cuVS separates its C++ algorithms from a C-facing interface and organizes shared execution and data-view concepts around RAFT types. This page outlines those architectural boundaries and links to the child pages for implementation details. [cpp/include/cuvs/neighbors/common.hpp:9-22]()

Sources: [cpp/include/cuvs/neighbors/common.hpp:9-22]()

## Layered System Overview

The C++ layer exposes algorithm and shared types under namespaces such as `cuvs::neighbors` and `cuvs::distance`. The C API provides a C-callable boundary for operations such as brute-force index construction and search, translating tensor inputs into C++ views before invoking the C++ API. [cpp/include/cuvs/neighbors/common.hpp:46-61]()[c/src/neighbors/brute_force.cpp:27-46]()

System Layers and Code Entities:
```mermaid
graph TD
    C["C caller"] --> API["cuvsBruteForceBuild"]
    API --> DLPACK["DLManagedTensor"]
    API --> CPP["cuvs::neighbors::brute_force::build"]
    CPP --> RES["raft::resources"]
    CPP --> VIEW["raft::device_matrix_view"]
    CPP --> METRIC["cuvs::distance::DistanceType"]
```
Sources: [c/src/neighbors/brute_force.cpp:27-46](), [c/src/neighbors/brute_force.cpp:143-158](), [cpp/include/cuvs/neighbors/common.hpp:9-22](), [cpp/include/cuvs/neighbors/common.hpp:135-144]()

RAFT is a direct infrastructure dependency: cuVS configures the `raft::raft` target, and shared neighbor headers use RAFT resource, array, span, and accessor types. [cpp/cmake/thirdparty/get_raft.cmake:40-58]()[cpp/include/cuvs/neighbors/common.hpp:10-22]()

Sources: [cpp/cmake/thirdparty/get_raft.cmake:40-58](), [cpp/include/cuvs/neighbors/common.hpp:10-22]()

---

## Core Components

### RAFT Dependency and Resources

The C++ APIs accept `raft::resources` as the execution context; for example, brute-force serialization and deserialization use it directly. The C brute-force implementation converts `cuvsResources_t` to a `raft::resources` pointer before calling into C++ APIs. [cpp/src/neighbors/brute_force_serialize.cu:22-26]()[cpp/src/neighbors/brute_force_serialize.cu:86-89]()[c/src/neighbors/brute_force.cpp:29-45]()

Sources: [cpp/src/neighbors/brute_force_serialize.cu:22-26](), [cpp/src/neighbors/brute_force_serialize.cu:86-89](), [c/src/neighbors/brute_force.cpp:29-45]()

### Common Data Structures

Shared neighbor headers include RAFT mdarray, mdspan, resource, and accessor facilities. They declare `dataset` and `dataset_view` abstractions, while the C brute-force API adapts `DLManagedTensor` inputs to RAFT device-matrix views. [cpp/include/cuvs/neighbors/common.hpp:10-22]()[cpp/include/cuvs/neighbors/common.hpp:163-177]()[c/src/neighbors/brute_force.cpp:35-45]()

Code entities at the tensor boundary:
```mermaid
flowchart LR
    TENSOR["DLManagedTensor"] --> CONVERT["cuvs::core::from_dlpack"]
    CONVERT --> VIEW["raft::device_matrix_view"]
    VIEW --> BUILD["cuvs::neighbors::brute_force::build"]
    BUILD --> INDEX["cuvs::neighbors::brute_force::index"]
```
Sources: [c/src/neighbors/brute_force.cpp:27-46](), [c/src/neighbors/brute_force.cpp:60-67]()

Sources: [cpp/include/cuvs/neighbors/common.hpp:10-22](), [cpp/include/cuvs/neighbors/common.hpp:163-177](), [c/src/neighbors/brute_force.cpp:35-45]()

### Distance Metrics

`cuvs::neighbors::index_params` carries a `cuvs::distance::DistanceType` metric and a `metric_arg`. The C brute-force build path converts its `cuvsDistanceType` input to that C++ metric type before building the index. For details, see [Distance Metrics & Primitives](#2.1). [cpp/include/cuvs/neighbors/common.hpp:135-144]()[c/src/neighbors/brute_force.cpp:40-45]()

Sources: [cpp/include/cuvs/neighbors/common.hpp:135-144](), [c/src/neighbors/brute_force.cpp:40-45]()

---

## Subsystem Interaction

This example traces the C brute-force build boundary: a C API function receives a managed tensor and resource handle, adapts the tensor to a RAFT view, then calls the C++ build API. [c/src/neighbors/brute_force.cpp:27-46]()[c/src/neighbors/brute_force.cpp:143-158]()

Brute-Force Build Boundary:
```mermaid
sequenceDiagram
    participant Caller as "C caller"
    participant CAPI as "cuvsBruteForceBuild"
    participant Adapt as "cuvs::core::from_dlpack"
    participant Core as "cuvs::neighbors::brute_force::build"
    Caller->>CAPI: "dataset_tensor, cuvsResources_t"
    CAPI->>Adapt: "DLManagedTensor*"
    Adapt-->>CAPI: "raft::device_matrix_view"
    CAPI->>Core: "raft::resources, index_params, view"
    Core-->>CAPI: "brute_force::index"
    CAPI-->>Caller: "opaque index address"
```
Sources: [c/src/neighbors/brute_force.cpp:27-46](), [c/src/neighbors/brute_force.cpp:143-158]()

Sources: [c/src/neighbors/brute_force.cpp:27-46](), [c/src/neighbors/brute_force.cpp:143-158]()

---

## Child Pages

### [Distance Metrics & Primitives](#2.1)

Covers distance metrics and related primitives. [cpp/include/cuvs/neighbors/common.hpp:135-144]()

Sources: [cpp/include/cuvs/neighbors/common.hpp:135-144]()

### [C API Layer](#2.2)

Covers the C ABI, including resource handles, opaque index handles, and DLPack tensor interoperability. [c/src/neighbors/brute_force.cpp:27-46]()[c/src/neighbors/brute_force.cpp:120-140]()

Sources: [c/src/neighbors/brute_force.cpp:27-46](), [c/src/neighbors/brute_force.cpp:120-140]()

### [JIT LTO Kernel System](#2.3)

Covers the JIT LTO kernel system and its supporting build components. [cpp/cmake/thirdparty/get_raft.cmake:40-58]()

Sources: [cpp/cmake/thirdparty/get_raft.cmake:40-58]()

---

# Page: Distance Metrics & Primitives

# Distance Metrics & Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/include/cuvs/cluster/kmeans.hpp](cpp/include/cuvs/cluster/kmeans.hpp)
- [cpp/src/cluster/detail/kmeans.cuh](cpp/src/cluster/detail/kmeans.cuh)
- [cpp/src/cluster/detail/kmeans_balanced.cuh](cpp/src/cluster/detail/kmeans_balanced.cuh)
- [cpp/src/cluster/detail/kmeans_common.cuh](cpp/src/cluster/detail/kmeans_common.cuh)
- [cpp/src/cluster/detail/kmeans_mg.cuh](cpp/src/cluster/detail/kmeans_mg.cuh)
- [cpp/src/cluster/detail/minClusterDistanceCompute.cu](cpp/src/cluster/detail/minClusterDistanceCompute.cu)
- [cpp/src/cluster/kmeans.cuh](cpp/src/cluster/kmeans.cuh)
- [cpp/src/distance/detail/distance.cuh](cpp/src/distance/detail/distance.cuh)
- [cpp/src/distance/detail/distance_ops/l2_exp.cuh](cpp/src/distance/detail/distance_ops/l2_exp.cuh)
- [cpp/src/distance/detail/fused_distance_nn.cuh](cpp/src/distance/detail/fused_distance_nn.cuh)
- [cpp/src/distance/detail/fused_distance_nn/cutile/fused_1nn_tile.cu](cpp/src/distance/detail/fused_distance_nn/cutile/fused_1nn_tile.cu)
- [cpp/src/distance/detail/kernels/kernel_matrices.cu](cpp/src/distance/detail/kernels/kernel_matrices.cu)
- [cpp/src/distance/detail/sparse/bin_distance.cuh](cpp/src/distance/detail/sparse/bin_distance.cuh)
- [cpp/src/distance/detail/sparse/common.hpp](cpp/src/distance/detail/sparse/common.hpp)
- [cpp/src/distance/detail/sparse/coo_spmv.cuh](cpp/src/distance/detail/sparse/coo_spmv.cuh)
- [cpp/src/distance/detail/sparse/coo_spmv_kernel.cuh](cpp/src/distance/detail/sparse/coo_spmv_kernel.cuh)
- [cpp/src/distance/detail/sparse/coo_spmv_strategies/base_strategy.cuh](cpp/src/distance/detail/sparse/coo_spmv_strategies/base_strategy.cuh)
- [cpp/src/distance/detail/sparse/coo_spmv_strategies/dense_smem_strategy.cuh](cpp/src/distance/detail/sparse/coo_spmv_strategies/dense_smem_strategy.cuh)
- [cpp/src/distance/detail/sparse/coo_spmv_strategies/hash_strategy.cuh](cpp/src/distance/detail/sparse/coo_spmv_strategies/hash_strategy.cuh)
- [cpp/src/distance/detail/sparse/l2_distance.cuh](cpp/src/distance/detail/sparse/l2_distance.cuh)
- [cpp/src/distance/detail/sparse/lp_distance.cuh](cpp/src/distance/detail/sparse/lp_distance.cuh)
- [cpp/src/distance/detail/sparse/utils.cuh](cpp/src/distance/detail/sparse/utils.cuh)
- [cpp/src/distance/fused_distance_nn-inl.cuh](cpp/src/distance/fused_distance_nn-inl.cuh)
- [cpp/src/distance/top_1_nn.cu](cpp/src/distance/top_1_nn.cu)
- [cpp/src/distance/top_1_nn.cuh](cpp/src/distance/top_1_nn.cuh)
- [cpp/tests/cluster/cluster_cost.cu](cpp/tests/cluster/cluster_cost.cu)
- [cpp/tests/cluster/kmeans.cu](cpp/tests/cluster/kmeans.cu)
- [cpp/tests/cluster/kmeans_predict_batching.cu](cpp/tests/cluster/kmeans_predict_batching.cu)
- [cpp/tests/distance/dist_l2_exp.cu](cpp/tests/distance/dist_l2_exp.cu)
- [cpp/tests/distance/gram.cu](cpp/tests/distance/gram.cu)
- [cpp/tests/distance/sparse_distance.cu](cpp/tests/distance/sparse_distance.cu)
- [cpp/tests/neighbors/brute_force.cu](cpp/tests/neighbors/brute_force.cu)
- [cpp/tests/neighbors/distance_nn.cu](cpp/tests/neighbors/distance_nn.cu)
- [cpp/tests/preprocessing/scalar_quantization.cu](cpp/tests/preprocessing/scalar_quantization.cu)
- [cpp/tests/test_utils.cuh](cpp/tests/test_utils.cuh)
- [go/brute_force/brute_force_test.go](go/brute_force/brute_force_test.go)

</details>



The distance layer provides GPU primitives for measuring relationships between dense or sparse vectors, including pairwise distance matrices and nearest-neighbor reductions. This page covers metric selection, pairwise computation, fused top-1 nearest-neighbor execution, sparse distance strategies, and Gram/kernel matrices. The supplied code excerpts expose the fused top-1 path and its use by clustering; the public metric and pairwise API details below retain the citations from the existing page.

Sources: `[cpp/src/distance/detail/fused_distance_nn.cuh:38-55]()`, `[cpp/src/distance/fused_distance_nn-inl.cuh:42-48]()`, `[cpp/src/cluster/detail/kmeans.cuh:63-103]()`

## Supported Metrics

Metrics are selected with `cuvs::distance::DistanceType`. The API distinguishes expanded and unexpanded forms of some L2 metrics: expanded L2 uses the identity \(\lVert x-y\rVert^2=\lVert x\rVert^2+\lVert y\rVert^2-2x\cdot y\), while unexpanded forms compute the difference directly. The dense metric inventory includes L2 and square-root L2 variants, inner product, cosine, L1, Linf, Lp, and Haversine. `[cpp/include/cuvs/distance/distance.hpp:19-67]()` Python bindings expose metric names through `DISTANCE_TYPES` and `SUPPORTED_DISTANCES`. `[python/cuvs/cuvs/distance/distance.pyx:17-46]()`

| Metric family | `DistanceType` examples | Notes |
|---|---|---|
| L2 | `L2Expanded`, `L2Unexpanded` | Squared Euclidean distance. `[cpp/include/cuvs/distance/distance.hpp:22-30]()` |
| Square-root L2 | `L2SqrtExpanded`, `L2SqrtUnexpanded` | Euclidean distance with square root applied. `[cpp/include/cuvs/distance/distance.hpp:24-32]()` |
| Similarity-derived | `InnerProduct`, `CosineExpanded` | Dot-product and cosine-based metrics. `[cpp/include/cuvs/distance/distance.hpp:26-34]()` |
| Other dense metrics | `L1`, `Linf`, `LpUnexpanded`, `Haversine` | Manhattan, Chebyshev, generalized Lp, and geographic distance. `[cpp/include/cuvs/distance/distance.hpp:28-48]()` |
| Hamming and set metrics | `HammingUnexpanded`, `BitwiseHamming`, Jaccard, Dice | Includes ordinary Hamming and bit-packed Hamming forms. `[cpp/include/cuvs/distance/distance.hpp:44-62]()` |
| Sparse-oriented metrics | `KLDivergence`, `JensenShannon`, `RusselRao` | Sparse distance support includes these metric families. `[cpp/include/cuvs/distance/distance.hpp:52-58]()` |

Metric availability is backend-dependent. For example, the top-1 primitive’s support checks allow `InnerProduct`, expanded L2 variants, and `CosineExpanded` for `Auto` and `Cutile`; `Cutlass` and `Unfused` support expanded L2 and cosine; `Cagra` supports expanded L2 variants. `[cpp/src/distance/detail/fused_distance_nn.cuh:127-142]()` The public fused distance API also validates its inputs: it requires row-major matrices, accepts only `BitwiseHamming` for `uint8_t` inputs, and restricts floating-point inputs to cosine and expanded L2 metrics. `[cpp/src/distance/fused_distance_nn-inl.cuh:82-113]()`

Sources: `[cpp/include/cuvs/distance/distance.hpp:19-67]()`, `[python/cuvs/cuvs/distance/distance.pyx:17-46]()`, `[cpp/src/distance/detail/fused_distance_nn.cuh:127-142]()`, `[cpp/src/distance/fused_distance_nn-inl.cuh:82-113]()`

## Pairwise Distance API

`pairwise_distance` computes an \(N\times M\) matrix from row-major or column-major inputs \(X\) with shape \(N\times K\) and \(Y\) with shape \(M\times K\). The public C++ API accepts RAFT matrix views; the Python API exposes pairwise computation through its distance module. `[cpp/include/cuvs/distance/distance.hpp:163-213]()`, `[python/cuvs/cuvs/distance/distance.pyx:51-135]()`

### Data Flow & Dispatch

The pairwise implementation routes a metric selection to a metric-specific operation and then to matrix execution. The implementation’s `distance_impl`, `distance_tag`, and `pairwise_matrix_dispatch` symbols describe this dispatch path. `[cpp/src/distance/detail/distance.cuh:78-100]()`

1. **Public call:** C++ callers provide matrix views; Python callers pass tensor-backed inputs to the binding. `[cpp/include/cuvs/distance/distance.hpp:163-170]()`, `[python/cuvs/cuvs/distance/distance.pyx:122-134]()`
2. **Metric dispatch:** `distance_impl` uses `distance_tag<Metric>` to select a metric specialization. `[cpp/src/distance/detail/distance.cuh:78-81]()`
3. **Operation selection:** The selected specialization maps to a distance operator. `[cpp/src/distance/detail/distance.cuh:93-93]()`
4. **Matrix execution:** `pairwise_matrix_dispatch` handles matrix layout and execution. `[cpp/src/distance/detail/distance.cuh:99-100]()`

### Pairwise data flow: API entities and implementation dispatch

```mermaid
flowchart LR
    Caller["C++ caller"] --> Pairwise["pairwise_distance"]
    Python["Python distance binding"] --> Pairwise
    Pairwise --> Impl["distance_impl"]
    Impl --> Tag["distance_tag<Metric>"]
    Tag --> Op["metric-specific distance operator"]
    Op --> Dispatch["pairwise_matrix_dispatch"]
    Dispatch --> Matrix["N x M distance matrix"]
```

Sources: `[cpp/include/cuvs/distance/distance.hpp:163-213]()`, `[cpp/src/distance/detail/distance.cuh:78-100]()`, `[python/cuvs/cuvs/distance/distance.pyx:51-135]()`

Sources: `[cpp/include/cuvs/distance/distance.hpp:163-213]()`, `[cpp/src/distance/detail/distance.cuh:78-100]()`, `[python/cuvs/cuvs/distance/distance.pyx:51-135]()`

## Fused Distance NN

`fusedDistanceNN` combines distance calculation with a reduction, avoiding a full intermediate distance matrix. Its documented benefits are eliminating the GEMM output buffer and reducing reads of that intermediate during the 1-nearest-neighbor reduction. `[cpp/src/distance/fused_distance_nn-inl.cuh:42-48]()`

The top-1 API has a planning layer. `Top1nnPlan` records the resolved backend, output representation, norm policy, required output and workspace sizes and alignments, dimensions, metric, and tuning. The available backends include `Auto`, `Cutile`, `Cutlass`, `Unfused`, and `Cagra`. `[cpp/src/distance/detail/fused_distance_nn.cuh:41-113]()` A caller can probe backend availability before allocating backend-native output storage; the probe rejects unsupported metrics and invalid or empty inputs. `[cpp/src/distance/detail/fused_distance_nn.cuh:144-175]()`

### Implementation Details

- **Fused dispatcher:** `fusedDistanceNN` checks row-major layout, non-negative dimensions, and metric/type compatibility before dispatching. For \(m=0\), it returns without launching work. `[cpp/src/distance/fused_distance_nn-inl.cuh:82-115]()`
- **Kernel-family dispatch:** The implementation includes fused L2, cosine, and bitwise-Hamming paths, plus a SIMT implementation and optional cuTile support. `[cpp/src/distance/detail/fused_distance_nn.cuh:8-18]()`
- **Tile selection:** The dispatcher selects a “skinny” policy when the feature width \(k\) is below 32 to avoid redundant work from a tile sized for \(k=32\). It also checks input alignment to select an implementation path. `[cpp/src/distance/fused_distance_nn-inl.cuh:116-153]()`
- **Backend and result planning:** `Top1nnBackend` and `Top1nnPlan` express backend selection and the storage requirements for results and workspace. The result can use a key-value-pair or separate layout, and the norm policy can be native, TF32, or none. `[cpp/src/distance/detail/fused_distance_nn.cuh:41-113]()`
- **cuTile launch:** The cuTile launcher builds a `Fused1nnTilePlanner`, obtains a launcher and tile configuration, maps supported metrics to kernel metric codes, and constructs tensor shapes and strides for the query, candidate, norms, and outputs. `[cpp/src/distance/detail/fused_distance_nn/cutile/fused_1nn_tile.cu:102-167]()`

### Natural Language to Code Entity Mapping (Fused top-1)

Title: Fused top-1 execution and code entities

```mermaid
flowchart LR
    Query["query matrix x (m x k)"] --> API["top_1_nn"]
    Candidates["candidate matrix y (n x k)"] --> API
    Metric["DistanceType"] --> Probe["probe_top_1_nn"]
    API --> Probe
    Probe --> Plan["Top1nnPlan"]
    Plan --> Backend["Top1nnBackend"]
    Backend --> Fused["fusedDistanceNN"]
    Backend --> Tile["Fused1nnTilePlanner"]
    Fused --> Result["top-1 result"]
    Tile --> Result
```

Sources: `[cpp/src/distance/detail/fused_distance_nn.cuh:41-113]()`, `[cpp/src/distance/fused_distance_nn-inl.cuh:82-153]()`, `[cpp/src/distance/detail/fused_distance_nn/cutile/fused_1nn_tile.cu:94-167]()`

### Clustering use of top-1 distance

K-means uses nearest-centroid computation rather than retaining every sample-to-centroid distance when assigning labels. `predict_core` routes expanded L2, square-root expanded L2, and cosine through `minClusterAndDistanceCompute`; it then copies the selected indices into cluster labels. `[cpp/src/cluster/detail/kmeans_balanced.cuh:135-177]()` The shared k-means implementation aliases `MinClusterAndDistanceResult` to `Top1nnResultView`, connecting clustering’s result handling to the distance layer. `[cpp/src/cluster/detail/kmeans_common.cuh:100-101]()`

For the cluster-cost path, `cluster_cost` calls `minClusterDistanceCompute` with `L2Expanded`, optionally weights the returned distances, and reduces them into a cost scalar. `[cpp/src/cluster/detail/kmeans.cuh:63-103]()` The distance computation accepts batching parameters and a workspace, allowing the operation to be tiled rather than requiring an unbounded full distance matrix. `[cpp/src/cluster/detail/kmeans.cuh:71-96]()`

### Natural Language to Code Entity Mapping (K-means assignment)

Title: K-means nearest-centroid assignment and code entities

```mermaid
flowchart LR
    Dataset["dataset"] --> Predict["predict_core"]
    Centers["centers"] --> Predict
    Metric["balanced_params.metric"] --> Predict
    Predict --> MinNN["minClusterAndDistanceCompute"]
    MinNN --> Result["MinClusterAndDistanceResult"]
    Result --> Copy["copyClusterLabels"]
    Copy --> Labels["labels"]
    Dataset --> Cost["cluster_cost"]
    Centers --> Cost
    Cost --> MinDistance["minClusterDistanceCompute"]
    MinDistance --> Reduce["computeClusterCost"]
```

Sources: `[cpp/src/cluster/detail/kmeans_balanced.cuh:135-177]()`, `[cpp/src/cluster/detail/kmeans_common.cuh:100-134]()`, `[cpp/src/cluster/detail/kmeans.cuh:63-103]()`

Sources: `[cpp/src/distance/fused_distance_nn-inl.cuh:42-48]()`, `[cpp/src/distance/fused_distance_nn-inl.cuh:82-153]()`, `[cpp/src/distance/detail/fused_distance_nn.cuh:41-175]()`, `[cpp/src/distance/detail/fused_distance_nn/cutile/fused_1nn_tile.cu:102-167]()`, `[cpp/src/cluster/detail/kmeans_balanced.cuh:135-177]()`, `[cpp/src/cluster/detail/kmeans_common.cuh:100-134]()`, `[cpp/src/cluster/detail/kmeans.cuh:63-103]()`

## Sparse Distance Primitives

Sparse distance computations target high-dimensional data with many zero-valued features. The sparse implementation includes COO-based sparse distance code and strategies for processing COO data through sparse matrix-vector operations. `[cpp/src/distance/detail/sparse/l2_distance.cuh:1-1]()`, `[cpp/src/distance/detail/sparse/coo_spmv.cuh:1-1]()`

### SPMV Strategies

The COO SpMV implementation uses strategy components, including a base strategy, a dense shared-memory strategy, and a hash strategy. `[cpp/src/distance/detail/sparse/coo_spmv_strategies/base_strategy.cuh:1-1]()`, `[cpp/src/distance/detail/sparse/coo_spmv_strategies/dense_smem_strategy.cuh:18-21]()`, `[cpp/src/distance/detail/sparse/coo_spmv_strategies/hash_strategy.cuh:37-51]()`

- **Dense shared memory:** `dense_smem_strategy` provides a shared-memory strategy for COO SpMV. `[cpp/src/distance/detail/sparse/coo_spmv_strategies/dense_smem_strategy.cuh:18-91]()`
- **Hash-based:** `hash_strategy` provides a hash-based strategy for COO SpMV. `[cpp/src/distance/detail/sparse/coo_spmv_strategies/hash_strategy.cuh:37-51]()`

### Sparse kernel architecture

The sparse distance sources include the COO SpMV kernel and strategy utilities; the available file inventory also includes a balanced COO generalized SpMV kernel implementation. `[cpp/src/distance/detail/sparse/coo_spmv_kernel.cuh:85-103]()`

Title: Sparse COO distance code entities

```mermaid
flowchart LR
    COO["COO sparse input"] --> SpMV["coo_spmv"]
    SpMV --> Kernel["coo_spmv_kernel"]
    Kernel --> Base["base_strategy"]
    Base --> Dense["dense_smem_strategy"]
    Base --> Hash["hash_strategy"]
    SpMV --> Distance["sparse distance operation"]
```

Sources: `[cpp/src/distance/detail/sparse/coo_spmv.cuh:1-1]()`, `[cpp/src/distance/detail/sparse/coo_spmv_kernel.cuh:85-103]()`, `[cpp/src/distance/detail/sparse/coo_spmv_strategies/base_strategy.cuh:1-1]()`, `[cpp/src/distance/detail/sparse/coo_spmv_strategies/dense_smem_strategy.cuh:18-91]()`, `[cpp/src/distance/detail/sparse/coo_spmv_strategies/hash_strategy.cuh:37-51]()`

Sources: `[cpp/src/distance/detail/sparse/l2_distance.cuh:1-1]()`, `[cpp/src/distance/detail/sparse/coo_spmv.cuh:1-1]()`, `[cpp/src/distance/detail/sparse/coo_spmv_kernel.cuh:85-103]()`, `[cpp/src/distance/detail/sparse/coo_spmv_strategies/base_strategy.cuh:1-1]()`, `[cpp/src/distance/detail/sparse/coo_spmv_strategies/dense_smem_strategy.cuh:18-91]()`, `[cpp/src/distance/detail/sparse/coo_spmv_strategies/hash_strategy.cuh:37-51]()`

## Gram and Kernel Matrices

The distance layer includes a kernel-matrix implementation, and the repository’s distance tests include Gram-matrix coverage. `[cpp/src/distance/detail/kernels/kernel_matrices.cu:1-1]()`, `[cpp/tests/distance/gram.cu:1-1]()` This page’s supplied file excerpts identify these implementation and test files but do not expose their function signatures or detailed computation flow.

Sources: `[cpp/src/distance/detail/kernels/kernel_matrices.cu:1-1]()`, `[cpp/tests/distance/gram.cu:1-1]()`

---

# Page: C API Layer

# C API Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check-c-abi.yaml](.github/workflows/check-c-abi.yaml)
- [.github/workflows/store-c-abi-baseline.yaml](.github/workflows/store-c-abi-baseline.yaml)
- [.github/workflows/update-c-abi-baseline.yaml](.github/workflows/update-c-abi-baseline.yaml)
- [Dockerfile](Dockerfile)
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
- [ci/check_c_abi/pyproject.toml](ci/check_c_abi/pyproject.toml)
- [ci/standalone_c/build_standalone_c.sh](ci/standalone_c/build_standalone_c.sh)
- [ci/test_standalone_c.sh](ci/test_standalone_c.sh)
- [examples/c/src/bruteforce_c_example.c](examples/c/src/bruteforce_c_example.c)
- [fern/pages/c_api/index.md](fern/pages/c_api/index.md)
- [fern/pages/cuvs_bench/install.md](fern/pages/cuvs_bench/install.md)

</details>



## Purpose and scope

The cuVS C API provides a C-facing ABI for resources, tensor interoperability, and algorithm interfaces. This page covers the resource-handle model, public-header boundary, ABI compatibility checks, and standalone C-library build and test workflows. [c/include/cuvs/core/c_api.h:6-17](), [c/include/cuvs/core/all.h:6-13](), [c/CMakeLists.txt:85-123]()

Sources: [c/include/cuvs/core/c_api.h:6-17](), [c/include/cuvs/core/all.h:6-13](), [c/CMakeLists.txt:85-123]()

## Overview and purpose

The public C interface is declared with C linkage and uses C-compatible types, including `cuvsError_t`, `cuvsResources_t`, CUDA stream types, and DLPack declarations. [c/include/cuvs/core/c_api.h:8-17](), [c/include/cuvs/core/c_api.h:23-38](), [c/include/cuvs/core/c_api.h:76-80]()

The `cuvs_c` shared-library target compiles C++ implementation files behind that interface, sets hidden C++ symbol visibility, and exports the C API target as `cuvs::c_api`. [c/CMakeLists.txt:85-123]()

The umbrella header `cuvs/core/all.h` lists the headers used by language bindings and includes core, clustering, distance, neighbors, preprocessing, and selection APIs; optional HNSW and multi-GPU headers are conditional on build configuration. [c/include/cuvs/core/all.h:6-51]()

Sources: [c/include/cuvs/core/c_api.h:8-17](), [c/include/cuvs/core/c_api.h:23-38](), [c/include/cuvs/core/c_api.h:76-80](), [c/CMakeLists.txt:85-123](), [c/include/cuvs/core/all.h:6-51]()

### C API resource creation and execution data flow

`cuvsResourcesCreate` allocates a `single_gpu_resources`, stores its address in the integer handle, and returns through `cuvs::core::translate_exceptions`. The public declaration describes `cuvsResources_t` as an opaque handle for `raft::resources`. [c/src/core/c_api.cpp:132-138](), [c/include/cuvs/core/c_api.h:76-88]()

Resource configuration functions recover or use the resource object to set stream pools, workspace pools, or device-memory pools. The header also declares stream set/get/sync and device-ID retrieval operations. [c/src/core/c_api.cpp:140-173](), [c/include/cuvs/core/c_api.h:140-183]()

**Diagram: C-facing resource handle to RAFT resource configuration**

```mermaid
flowchart LR
    Caller["C caller"]
    Create["cuvsResourcesCreate"]
    Handle["cuvsResources_t"]
    Impl["single_gpu_resources"]
    Config["cuvsResourcesSetStreamPool or cuvsResourcesSetWorkspacePool"]
    Raft["raft::resources"]
    Caller --> Create
    Create --> Impl
    Impl --> Handle
    Handle --> Config
    Config --> Raft
```

Sources: [c/src/core/c_api.cpp:73-81](), [c/src/core/c_api.cpp:132-173](), [c/include/cuvs/core/c_api.h:76-88](), [c/include/cuvs/core/c_api.h:140-183]()

## Core entities and resource management

### `cuvsResources_t`

`cuvsResources_t` is defined as `uintptr_t` and documented as an opaque C handle for the C++ type `raft::resources`. [c/include/cuvs/core/c_api.h:76-80]()

`cuvsResourcesCreate` constructs a `single_gpu_resources` and stores its pointer in the output handle. The resource implementation derives `single_gpu_resources` from `raft::resources`; its destructor calls `reset_memory_pool()`. [c/src/core/c_api.cpp:73-76](), [c/src/core/c_api.cpp:132-138]()

The resource configuration API includes:

| Function | Role and constraints |
|---|---|
| `cuvsResourcesSetMemoryPool` | Sets a device memory pool as a percentage of free device memory. The implementation requires a value in `[1, 100]` and checks that workspace resources have not already been configured or used. [c/include/cuvs/core/c_api.h:124-138](), [c/src/core/c_api.cpp:65-71](), [c/src/core/c_api.cpp:77-102]() |
| `cuvsResourcesSetStreamPool` | Configures a pool of CUDA streams; the implementation requires `num_streams > 0`. [c/include/cuvs/core/c_api.h:140-147](), [c/src/core/c_api.cpp:151-159]() |
| `cuvsResourcesSetWorkspacePool` | Configures an uncapped workspace pool backed by the current device memory resource, with an initial reservation. [c/include/cuvs/core/c_api.h:185-195](), [c/src/core/c_api.cpp:162-173]() |
| `cuvsStreamSet`, `cuvsStreamGet`, `cuvsStreamSync` | Public operations for setting, retrieving, and synchronizing the CUDA stream associated with a resources handle. [c/include/cuvs/core/c_api.h:149-174]() |
| `cuvsDeviceIdGet` | Public operation for retrieving the device ID associated with a resources handle. [c/include/cuvs/core/c_api.h:176-183]() |

`cuvsResourcesSetMemoryPool` accepts only handles created by `cuvsResourcesCreate`; the header states that memory-tracking resource handles are unsupported for this operation. The implementation performs a `dynamic_cast` and rejects non-`single_gpu_resources` handles. [c/include/cuvs/core/c_api.h:124-138](), [c/src/core/c_api.cpp:140-149]()

The memory-pool implementation tracks installations per device under a mutex. When a resource is destroyed, its installation is marked inactive; inactive pools are unwound from the end of the per-device installation list so pools still used as upstream resources are not removed prematurely. [c/src/core/c_api.cpp:47-63](), [c/src/core/c_api.cpp:105-128]()

### Memory-tracking resources

`cuvsResourcesCreateWithMemoryTracking` accepts a CSV path and sampling interval. Its public contract describes tracking reachable host, pinned, managed, device, workspace, and large-workspace resources, and restoring global resources when the handle is destroyed. [c/include/cuvs/core/c_api.h:90-114]()

The implementation shown validates that the CSV path is non-null and non-empty and that `sample_interval_ms` is nonnegative before constructing `raft::memory_tracking_resources`. [c/src/core/c_api.cpp:175-186]()

Sources: [c/include/cuvs/core/c_api.h:76-80](), [c/include/cuvs/core/c_api.h:90-114](), [c/include/cuvs/core/c_api.h:124-195](), [c/src/core/c_api.cpp:47-128](), [c/src/core/c_api.cpp:132-186]()

### Opaque index handles and public-header boundary

The C API avoids requiring consumers to include internal C++ implementation headers by exposing a curated header set through `cuvs/core/all.h`. That list includes C headers for algorithms such as CAGRA, IVF-Flat, IVF-PQ, IVF-SQ, brute force, and Vamana, alongside distance, clustering, preprocessing, and selection interfaces. [c/include/cuvs/core/all.h:11-51]()

This supplied source set does not show the definitions of algorithm-specific opaque index-handle types or their implementation-side conversions. The reliable boundary visible here is the umbrella header’s list of C API headers and the `cuvsResources_t` resource handle definition. [c/include/cuvs/core/all.h:11-51](), [c/include/cuvs/core/c_api.h:76-80]()

**Diagram: public C names mapped to implementation entities**

```mermaid
flowchart LR
    Umbrella["cuvs/core/all.h"]
    ResourceAPI["cuvsResourcesCreate"]
    ResourceType["cuvsResources_t"]
    ImplFunction["cuvsResourcesCreate in c_api.cpp"]
    ImplType["single_gpu_resources"]
    RaftType["raft::resources"]
    AlgHeaders["cuvs/neighbors/cagra.h and ivf headers"]
    Umbrella --> ResourceAPI
    ResourceAPI --> ResourceType
    ResourceAPI --> ImplFunction
    ImplFunction --> ImplType
    ImplType --> RaftType
    Umbrella --> AlgHeaders
```

Sources: [c/include/cuvs/core/all.h:11-43](), [c/include/cuvs/core/c_api.h:76-88](), [c/src/core/c_api.cpp:73-76](), [c/src/core/c_api.cpp:132-138]()

## Error handling and logging

The C header defines `cuvsError_t` with `CUVS_ERROR` and `CUVS_SUCCESS` values, and declares per-thread error-text accessors `cuvsGetLastErrorText` and `cuvsSetLastErrorText`. [c/include/cuvs/core/c_api.h:23-38]()

The implementation of `cuvsResourcesCreate`, `cuvsResourcesSetMemoryPool`, `cuvsResourcesSetStreamPool`, and `cuvsResourcesSetWorkspacePool` wraps their operation bodies in `cuvs::core::translate_exceptions`, providing the exception-translation path for those functions. [c/src/core/c_api.cpp:132-173]()

The public header also defines `cuvsLogLevel_t` and declares `cuvsGetLogLevel` and `cuvsSetLogLevel`. [c/include/cuvs/core/c_api.h:42-68]()

Sources: [c/include/cuvs/core/c_api.h:23-68](), [c/src/core/c_api.cpp:132-173]()

## Data exchange via DLPack

The C API header includes `dlpack/dlpack.h`, making DLPack declarations available to C API consumers. [c/include/cuvs/core/c_api.h:8-13]()

DLPack’s `DLManagedTensor` is the managed tensor representation relevant to this boundary; however, the supplied code excerpts do not show a specific C API function consuming or returning a `DLManagedTensor`, nor do they establish ownership-transfer behavior for such tensors. [c/include/cuvs/core/c_api.h:8-13]()

Sources: [c/include/cuvs/core/c_api.h:8-13]()

## C-ABI stability workflow

The C-ABI check workflow obtains a baseline ABI description and compares the current public headers against it. It prefers a baseline from the PR merge-base commit, falls back to the latest `main` baseline, and finally can extract a baseline from `main` if neither artifact is available. [`.github/workflows/check-c-abi.yaml:31-71]()

The extraction and analysis steps use `check-c-abi` with `c/include` as the header path, `cuvs/core/all.h` as the include file, and the DLPack include directory as an additional include path. [`.github/workflows/check-c-abi.yaml:60-95]()

The workflow describes breaking changes as including removed public functions, changed function signatures, removed or changed struct members, and removed or changed enum values. On detection, it reports the failure in the PR workflow. [`.github/workflows/check-c-abi.yaml:97-138]()

A separate workflow extracts and stores a baseline when relevant C headers or the ABI-check tool change on `main`. [`.github/workflows/update-c-abi-baseline.yaml:1-10](), [`.github/workflows/update-c-abi-baseline.yaml:38-63]()

At the library level, `cuvs_c` is built as a shared target by default, with C++ visibility hidden. When `c/CMakeLists.txt` is the top-level project, the build derives `VERSION` and `SOVERSION` from `determine_cuvs_abi_version.cmake`. [c/CMakeLists.txt:28-35](), [c/CMakeLists.txt:113-135]()

**Diagram: ABI baseline and comparison workflow**

```mermaid
flowchart TD
    Change["C header or ABI-check tool change"]
    Update["update-c-abi-baseline.yaml"]
    Extract["check-c-abi extract"]
    MainBaseline["c_abi.json.gz baseline"]
    PR["check-c-abi.yaml"]
    MergeBase["merge-base artifact"]
    Fallback["main artifact or fresh main extraction"]
    Analyze["check-c-abi analyze"]
    Result["ABI compatibility result"]
    Change --> Update
    Update --> Extract
    Extract --> MainBaseline
    PR --> MergeBase
    PR --> Fallback
    MergeBase --> Analyze
    Fallback --> Analyze
    MainBaseline --> Fallback
    Analyze --> Result
```

Sources: [.github/workflows/update-c-abi-baseline.yaml:1-10](), [.github/workflows/update-c-abi-baseline.yaml:38-62](), [.github/workflows/check-c-abi.yaml:31-95](), [.github/workflows/check-c-abi.yaml:97-138]()

## Standalone C library build

The standalone build script builds the C++ project first, then configures the C project to link against the static cuVS library. It installs the C library, installs the `cuvs_standalone_runtime` component, optionally installs tests, collects license information, and invokes the repository tarball build. [ci/standalone_c/build_standalone_c.sh:41-54](), [ci/standalone_c/build_standalone_c.sh:59-94]()

The script uses `-DCUVSC_STATIC_CUVS_LIBRARY=ON` for the C project and sets `CMAKE_PREFIX_PATH` to the C++ build directory. Tests are enabled for the C build only when the script is invoked with `--tarball-build-tests`. [ci/standalone_c/build_standalone_c.sh:17-20](), [ci/standalone_c/build_standalone_c.sh:61-67]()

In `c/CMakeLists.txt`, `CUVSC_STATIC_CUVS_LIBRARY` selects the `cuvs_static` package component when locating cuVS and selects `cuvs::cuvs_static` for the C wrapper’s link dependency. The shared C target itself is named `cuvs_c` and has the alias `cuvs::c_api`. [c/CMakeLists.txt:34-46](), [c/CMakeLists.txt:85-112](), [c/CMakeLists.txt:171-178]()

The standalone build installs a runtime component from the C++ build because the script documents that the statically linked cuVS library uses a private KvikIO shared library for its ACE implementation. [ci/standalone_c/build_standalone_c.sh:72-83]()

**Diagram: standalone C build and packaging pipeline**

```mermaid
flowchart LR
    Script["build_standalone_c.sh"]
    CppConfigure["cmake -S cpp"]
    CppBuild["cpp/build"]
    CConfigure["cmake -S c"]
    CBuild["c/build"]
    InstallC["cmake --install c/build"]
    Runtime["cuvs_standalone_runtime"]
    Tarball["build.sh tarball"]
    Script --> CppConfigure
    CppConfigure --> CppBuild
    CppBuild --> CConfigure
    CConfigure --> CBuild
    CBuild --> InstallC
    InstallC --> Runtime
    Runtime --> Tarball
```

Sources: [ci/standalone_c/build_standalone_c.sh:41-54](), [ci/standalone_c/build_standalone_c.sh:59-94]()

### Standalone artifact validation

The standalone test script downloads the `libcuvs_c` artifact for the configured CUDA version and architecture, extracts it into a staging directory, and searches `lib` and `lib64` for `libcuvs_c.so`. [ci/test_standalone_c.sh:10-40]()

It compiles `ci/standalone_c/dlsym_smoke.c` as C11 with warnings treated as errors, runs that executable against the shared library with its directory on `LD_LIBRARY_PATH`, and then runs the installed C API tests with `ctest`. [ci/test_standalone_c.sh:76-87]()

The C test CMake configuration registers API and algorithm test targets, including C header/API tests, resource-pool tests, and neighbor-algorithm tests. It also installs the test suite into `bin/gtests/libcuvs` for top-level builds. [c/tests/CMakeLists.txt:77-116](), [c/tests/CMakeLists.txt:125-129]()

Sources: [ci/test_standalone_c.sh:10-40](), [ci/test_standalone_c.sh:76-87](), [c/tests/CMakeLists.txt:77-129]()

---

# Page: JIT LTO Kernel System

# JIT LTO Kernel System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/.clang-format](cpp/.clang-format)
- [cpp/cmake/modules/generate_cutile_kernels.cmake](cpp/cmake/modules/generate_cutile_kernels.cmake)
- [cpp/include/cuvs/detail/jit_lto/cagra/cagra_fragments.hpp](cpp/include/cuvs/detail/jit_lto/cagra/cagra_fragments.hpp)
- [cpp/include/cuvs/detail/jit_lto/common_fragments.hpp](cpp/include/cuvs/detail/jit_lto/common_fragments.hpp)
- [cpp/include/cuvs/detail/jit_lto/cutile_arch_tags.hpp](cpp/include/cuvs/detail/jit_lto/cutile_arch_tags.hpp)
- [cpp/include/cuvs/detail/jit_lto/fused_distance_nn/fused_1nn_fragments.hpp](cpp/include/cuvs/detail/jit_lto/fused_distance_nn/fused_1nn_fragments.hpp)
- [cpp/src/detail/jit_lto/cutile_smoke/cutile_smoke_matrix.json](cpp/src/detail/jit_lto/cutile_smoke/cutile_smoke_matrix.json)
- [cpp/src/distance/detail/fused_distance_nn/cutile/export_fused_1nn.py](cpp/src/distance/detail/fused_distance_nn/cutile/export_fused_1nn.py)
- [cpp/src/distance/detail/fused_distance_nn/cutile/fused_1nn_cutile_matrix.json](cpp/src/distance/detail/fused_distance_nn/cutile/fused_1nn_cutile_matrix.json)
- [cpp/src/distance/detail/fused_distance_nn/cutile/fused_1nn_kernel.py](cpp/src/distance/detail/fused_distance_nn/cutile/fused_1nn_kernel.py)
- [cpp/src/distance/detail/fused_distance_nn/cutile/fused_1nn_planner.hpp](cpp/src/distance/detail/fused_distance_nn/cutile/fused_1nn_planner.hpp)
- [cpp/src/neighbors/detail/cagra/cagra_filter_payload.hpp](cpp/src/neighbors/detail/cagra/cagra_filter_payload.hpp)
- [cpp/src/neighbors/detail/cagra/jit_lto_kernels/cagra_bitset.cuh](cpp/src/neighbors/detail/cagra/jit_lto_kernels/cagra_bitset.cuh)
- [cpp/src/neighbors/detail/cagra/jit_lto_kernels/cagra_filter_payload.cuh](cpp/src/neighbors/detail/cagra/jit_lto_kernels/cagra_filter_payload.cuh)
- [cpp/src/neighbors/detail/cagra/jit_lto_kernels/cagra_jit_launcher_factory.hpp](cpp/src/neighbors/detail/cagra/jit_lto_kernels/cagra_jit_launcher_factory.hpp)
- [cpp/src/neighbors/detail/cagra/jit_lto_kernels/cagra_planner_base.hpp](cpp/src/neighbors/detail/cagra/jit_lto_kernels/cagra_planner_base.hpp)
- [cpp/src/neighbors/detail/cagra/jit_lto_kernels/kernel_def.hpp](cpp/src/neighbors/detail/cagra/jit_lto_kernels/kernel_def.hpp)
- [cpp/src/neighbors/detail/cagra/jit_lto_kernels/sample_filter_impl.cuh](cpp/src/neighbors/detail/cagra/jit_lto_kernels/sample_filter_impl.cuh)
- [cpp/src/neighbors/detail/cagra/jit_lto_kernels/sample_filter_matrix.json](cpp/src/neighbors/detail/cagra/jit_lto_kernels/sample_filter_matrix.json)
- [cpp/src/neighbors/detail/cagra/jit_lto_kernels/sample_filter_udf.cuh](cpp/src/neighbors/detail/cagra/jit_lto_kernels/sample_filter_udf.cuh)
- [cpp/src/neighbors/detail/cagra/jit_lto_kernels/search_multi_cta_jit.cuh](cpp/src/neighbors/detail/cagra/jit_lto_kernels/search_multi_cta_jit.cuh)
- [cpp/src/neighbors/detail/cagra/jit_lto_kernels/search_multi_cta_planner.hpp](cpp/src/neighbors/detail/cagra/jit_lto_kernels/search_multi_cta_planner.hpp)
- [cpp/src/neighbors/detail/cagra/jit_lto_kernels/search_single_cta_jit.cuh](cpp/src/neighbors/detail/cagra/jit_lto_kernels/search_single_cta_jit.cuh)
- [cpp/src/neighbors/detail/cagra/jit_lto_kernels/search_single_cta_p_kernel.cu.in](cpp/src/neighbors/detail/cagra/jit_lto_kernels/search_single_cta_p_kernel.cu.in)
- [cpp/src/neighbors/detail/cagra/jit_lto_kernels/search_single_cta_planner.hpp](cpp/src/neighbors/detail/cagra/jit_lto_kernels/search_single_cta_planner.hpp)
- [cpp/src/neighbors/detail/cagra/search_multi_cta_inst.cu.in](cpp/src/neighbors/detail/cagra/search_multi_cta_inst.cu.in)
- [cpp/src/neighbors/detail/cagra/search_multi_cta_kernel_launcher_jit.cuh](cpp/src/neighbors/detail/cagra/search_multi_cta_kernel_launcher_jit.cuh)
- [cpp/src/neighbors/detail/cagra/search_multi_kernel_launcher_jit.cuh](cpp/src/neighbors/detail/cagra/search_multi_kernel_launcher_jit.cuh)
- [cpp/src/neighbors/detail/cagra/search_single_cta_inst.cu.in](cpp/src/neighbors/detail/cagra/search_single_cta_inst.cu.in)
- [cpp/src/neighbors/detail/cagra/search_single_cta_kernel_launcher_jit.cuh](cpp/src/neighbors/detail/cagra/search_single_cta_kernel_launcher_jit.cuh)
- [cpp/src/neighbors/detail/cagra/shared_launcher_jit.hpp](cpp/src/neighbors/detail/cagra/shared_launcher_jit.hpp)
- [cpp/tests/detail/jit_lto/cutile_smoke.cu](cpp/tests/detail/jit_lto/cutile_smoke.cu)

</details>



## Purpose and scope

cuVS uses JIT LTO kernel components to select and launch specialized device code. This page focuses on the implementation visible in the supplied files: CAGRA JIT launcher call sites, the cuTile fused 1-NN planner and embedded cubins, and the CMake module that generates cuTile kernel artifacts. The supplied file contents do not include the general `generate_jit_lto_kernels` module or the core JIT LTO planner and launcher definitions, so those APIs are not described here. [cpp/src/neighbors/detail/cagra/search_multi_cta_kernel_launcher_jit.cuh:38-72](), [cpp/src/distance/detail/fused_distance_nn/cutile/fused_1nn_planner.hpp:19-56](), [cpp/cmake/modules/generate_cutile_kernels.cmake:12-30]()

Sources: [cpp/src/neighbors/detail/cagra/search_multi_cta_kernel_launcher_jit.cuh:38-72](), [cpp/src/distance/detail/fused_distance_nn/cutile/fused_1nn_planner.hpp:19-56](), [cpp/cmake/modules/generate_cutile_kernels.cmake:12-30]()

---

## System Architecture

The visible JIT kernel paths share a pattern: code-generation artifacts are registered as fragments, an algorithm-specific planner selects a kernel, and a launcher is used to dispatch it. For cuTile fused 1-NN, `Fused1nnTilePlanner` derives from `TileAlgorithmPlanner`, registers architecture-specific `StaticCubinFragmentEntry` fragments, and uses an entrypoint name that must match the exported kernel symbol. [cpp/src/distance/detail/fused_distance_nn/cutile/fused_1nn_planner.hpp:19-56](), [cpp/src/distance/detail/fused_distance_nn/cutile/fused_1nn_planner.hpp:123-134]()

CAGRA’s JIT call sites use factory functions such as `make_cagra_multi_cta_jit_launcher` and `make_cagra_multi_kernel_jit_launcher`; the resulting `rtcx::algorithm_launcher` supplies the kernel used by RAFT’s launch helpers. [cpp/src/neighbors/detail/cagra/search_multi_cta_kernel_launcher_jit.cuh:61-72](), [cpp/src/neighbors/detail/cagra/search_multi_kernel_launcher_jit.cuh:50-70]()

### Natural Language to Code Entity Mapping

This diagram maps the system concepts to the concrete cuTile and CAGRA entities shown in the supplied code. [cpp/src/distance/detail/fused_distance_nn/cutile/fused_1nn_planner.hpp:19-56](), [cpp/src/neighbors/detail/cagra/search_multi_cta_kernel_launcher_jit.cuh:61-72]()

**Concept-to-entity mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Composition["Kernel composition"]
        Specialization["Architecture-specific specialization"]
        Selection["Kernel selection"]
        Dispatch["Kernel dispatch"]
    end

    subgraph "Code Entity Space"
        Planner["Fused1nnTilePlanner"]
        Base["TileAlgorithmPlanner"]
        Fragment["StaticCubinFragmentEntry"]
        ArchTag["cutile_arch_8_0 / cutile_arch_8_6 / cutile_arch_9_0"]
        Factory["make_cagra_multi_cta_jit_launcher"]
        Launcher["rtcx::algorithm_launcher"]
        Launch["raft::launch_kernel"]
    end

    Composition --> Planner
    Planner --> Base
    Specialization --> Fragment
    Fragment --> ArchTag
    Selection --> Factory
    Factory --> Launcher
    Dispatch --> Launch
    Launcher --> Launch
```
Sources: [cpp/src/distance/detail/fused_distance_nn/cutile/fused_1nn_planner.hpp:19-56](), [cpp/src/distance/detail/fused_distance_nn/cutile/fused_1nn_planner.hpp:123-134](), [cpp/src/neighbors/detail/cagra/search_multi_cta_kernel_launcher_jit.cuh:61-72](), [cpp/src/neighbors/detail/cagra/search_multi_cta_kernel_launcher_jit.cuh:115-149]()

### Natural Language to Code Entity Mapping: cuTile Build Path

The cuTile build path maps a matrix configuration to generated cubin artifacts and embedded C++ fragment wrappers. `process_cutile_matrix_entry` obtains matrix variables, configures a fragment type as `StaticCubinFragmentEntry<fragment_tag>`, constructs output artifact paths, prepares Python export arguments, and either copies a prebuilt artifact or begins a custom-command path. [cpp/cmake/modules/generate_cutile_kernels.cmake:140-187]()

**cuTile build concepts and entities**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Matrix["Kernel configuration matrix"]
        Export["Kernel export"]
        Artifact["Cubin artifact"]
        Embedding["C++ fragment embedding"]
    end

    subgraph "Code Entity Space"
        JSON["fused_1nn_cutile_matrix.json"]
        Entry["process_cutile_matrix_entry"]
        Args["_cutile_make_python_args"]
        Exporter["export_fused_1nn.py"]
        Cubin[".cubin"]
        Header["embedded_cubin header"]
        FragmentType["StaticCubinFragmentEntry<fragment_tag>"]
    end

    Matrix --> JSON
    JSON --> Entry
    Entry --> Args
    Args --> Exporter
    Exporter --> Cubin
    Entry --> Header
    Header --> FragmentType
    Cubin --> Header
```
Sources: [cpp/cmake/modules/generate_cutile_kernels.cmake:106-138](), [cpp/cmake/modules/generate_cutile_kernels.cmake:140-187](), [cpp/src/distance/detail/fused_distance_nn/cutile/fused_1nn_cutile_matrix.json:1-47](), [cpp/src/distance/detail/fused_distance_nn/cutile/export_fused_1nn.py:193-217]()

---

## Build-Time: cuTile Kernel Generation

The supplied CMake implementation is `generate_cutile_kernels.cmake`. It includes `compute_matrix_product.cmake` and provides `process_cutile_matrix_entry` for processing a cuTile matrix entry. Its arguments include the kernel directory and basename, Python export script, output directory, cubin fragment-tag format, matrix JSON entry, Python and `bin2c` paths, and optional fragment-tag header files. [cpp/cmake/modules/generate_cutile_kernels.cmake:8-12](), [cpp/cmake/modules/generate_cutile_kernels.cmake:140-148]()

### Toolchain detection

`cuvs_cutile_setup` probes once and returns the enabled state, Python interpreter, and `bin2c` tool through caller-specified output variables. `_cutile_detect` initializes cuTile as disabled, requires a CUDA toolkit, checks for `CUDA::bin2c`, and tests whether the selected Python can import `cuda.tile`. CUDA versions before 13.0 disable cuTile; for versions from 13.1, missing prerequisites are configuration errors. [cpp/cmake/modules/generate_cutile_kernels.cmake:26-75](), [cpp/cmake/modules/generate_cutile_kernels.cmake:77-104]()

### Matrix-entry processing

`process_cutile_matrix_entry` calls `populate_matrix_variables` for the JSON entry and currently accepts only `register` value `cubin`. It configures the supplied fragment tag, chooses the C++ fragment-entry type `cuvs::detail::jit_lto::StaticCubinFragmentEntry<fragment_tag>`, and constructs paths for the cubin, embedded header, and generated fragment `.cpp` using the kernel basename and artifact metadata. [cpp/cmake/modules/generate_cutile_kernels.cmake:140-164]()

The export argument builder passes the output format, data type, metric, index type, tile dimensions, and GPU code to the Python exporter; matrix layout, occupancy, and CTA count are appended when present. If a prebuilt artifact is configured, CMake creates a command to copy it to the generated artifact path. Otherwise, the shown source begins a custom-command branch; its remaining implementation is not included in the supplied contents. [cpp/cmake/modules/generate_cutile_kernels.cmake:106-138](), [cpp/cmake/modules/generate_cutile_kernels.cmake:166-187]()

| Build concern | Implementation detail |
|---|---|
| Toolchain probe | `_cutile_detect` checks CUDA, `CUDA::bin2c`, and Python’s `cuda.tile` import. [cpp/cmake/modules/generate_cutile_kernels.cmake:30-75]() |
| Probe interface | `cuvs_cutile_setup(enabled_var python_var bin2c_var)` returns the cached global-property values. [cpp/cmake/modules/generate_cutile_kernels.cmake:77-104]() |
| Matrix inputs | `process_cutile_matrix_entry` parses kernel, export, output, matrix-entry, Python, bin2c, and fragment-header arguments. [cpp/cmake/modules/generate_cutile_kernels.cmake:140-148]() |
| Supported registration type | The shown entry-processing function errors for any `register` value other than `cubin`. [cpp/cmake/modules/generate_cutile_kernels.cmake:150-155]() |
| Artifact naming | The function derives the artifact stem and cubin, embedded-header, and fragment-source paths from the kernel basename and artifact metadata. [cpp/cmake/modules/generate_cutile_kernels.cmake:159-164]() |
| Prebuilt artifact | A configured prebuilt artifact is copied to the generated artifact path with `copy_if_different`. [cpp/cmake/modules/generate_cutile_kernels.cmake:173-184]() |

**cuTile generation flow**
```mermaid
flowchart LR
    Matrix["Matrix JSON entry"] --> Populate["populate_matrix_variables"]
    Populate --> Process["process_cutile_matrix_entry"]
    Process --> Args["_cutile_make_python_args"]
    Args --> Python["Python export script"]
    Process --> Prebuilt{"Prebuilt artifact configured?"}
    Prebuilt -->|Yes| Copy["copy_if_different"]
    Prebuilt -->|No| Custom["Custom-command generation branch"]
    Python --> Cubin["Cubin artifact"]
    Copy --> Cubin
    Cubin --> Header["Embedded header path"]
    Process --> Fragment["StaticCubinFragmentEntry<fragment_tag>"]
```
Sources: [cpp/cmake/modules/generate_cutile_kernels.cmake:106-138](), [cpp/cmake/modules/generate_cutile_kernels.cmake:140-187]()

---

## Runtime: Fragment Registration and Launch

### cuTile fragments and planner

`Fused1nnTilePlanner<DataT, AbiTag>` selects a symbol using `fused_1nn_kernel_entrypoint<DataTag, AbiTag>()`, with a comment requiring the name to match `kernel_symbol()` in the Python exporter. Its `add_entrypoint()` method chooses tile configuration types based on data type and ABI, then registers architecture-specific `fragment_tag_fused_1nn_cubin` types using `add_static_fragment`. [cpp/src/distance/detail/fused_distance_nn/cutile/fused_1nn_planner.hpp:19-50](), [cpp/src/distance/detail/fused_distance_nn/cutile/fused_1nn_planner.hpp:54-80](), [cpp/src/distance/detail/fused_distance_nn/cutile/fused_1nn_planner.hpp:123-134]()

The architecture tags encode compute capability as `cc_major` and `cc_minor`. `is_embedded_cubin_arch` identifies the architectures represented by embedded cubins, with SM 10.3 and SM 10.7 gated by compile-time feature macros. The header also defines SM 8.9 as compatible with the embedded SM 8.6 cubin. [cpp/include/cuvs/detail/jit_lto/cutile_arch_tags.hpp:22-71](), [cpp/include/cuvs/detail/jit_lto/cutile_arch_tags.hpp:79-83]()

The smoke test demonstrates the runtime path: it adds static cubin fragments to a `TileAlgorithmPlanner`, obtains a launcher with `try_get_launcher()`, and dispatches the kernel with a CUDA stream, grid/block dimensions, and arguments. The test also checks architecture resolution, including the SM 8.9 compatibility case. [cpp/tests/detail/jit_lto/cutile_smoke.cu:35-65](), [cpp/tests/detail/jit_lto/cutile_smoke.cu:69-101](), [cpp/tests/detail/jit_lto/cutile_smoke.cu:117-158]()

### CAGRA JIT launcher call sites

CAGRA’s multi-CTA search extracts the sample-filter payload, calls `make_cagra_multi_cta_jit_launcher`, fails if no launcher is returned, obtains the kernel through `launcher->get_kernel()`, and launches it through RAFT. [cpp/src/neighbors/detail/cagra/search_multi_cta_kernel_launcher_jit.cuh:61-72](), [cpp/src/neighbors/detail/cagra/search_multi_cta_kernel_launcher_jit.cuh:115-149]()

The multi-kernel search helpers use `make_cagra_multi_kernel_jit_launcher` for named kernels such as `random_pickup`; other helper functions receive a launcher and pass its kernel to `raft::launch_kernel`. [cpp/src/neighbors/detail/cagra/search_multi_kernel_launcher_jit.cuh:32-52](), [cpp/src/neighbors/detail/cagra/search_multi_kernel_launcher_jit.cuh:85-110](), [cpp/src/neighbors/detail/cagra/search_multi_kernel_launcher_jit.cuh:119-145]()

| Runtime role | Code entity and behavior |
|---|---|
| Architecture metadata | `cutile_arch_*` types provide compute-capability values for planner registration. [cpp/include/cuvs/detail/jit_lto/cutile_arch_tags.hpp:24-62]() |
| Embedded-architecture predicate | `is_embedded_cubin_arch` reports the built-in architecture set, including macro-gated targets. [cpp/include/cuvs/detail/jit_lto/cutile_arch_tags.hpp:64-75]() |
| SM 8.9 compatibility | `can_use_sm86_compat_cubin` identifies SM 8.9 as compatible with SM 8.6 SASS. [cpp/include/cuvs/detail/jit_lto/cutile_arch_tags.hpp:79-83]() |
| cuTile planner | `Fused1nnTilePlanner::add_entrypoint` registers architecture-specific fused 1-NN cubin fragments. [cpp/src/distance/detail/fused_distance_nn/cutile/fused_1nn_planner.hpp:54-80](), [cpp/src/distance/detail/fused_distance_nn/cutile/fused_1nn_planner.hpp:123-134]() |
| CAGRA launcher factory | `make_cagra_multi_cta_jit_launcher` creates the launcher for a multi-CTA search configuration. [cpp/src/neighbors/detail/cagra/search_multi_cta_kernel_launcher_jit.cuh:61-72]() |
| Kernel launch | The selected CAGRA kernel is wrapped with `raft::kernel_ref` and launched with `raft::launch_kernel`. [cpp/src/neighbors/detail/cagra/search_multi_cta_kernel_launcher_jit.cuh:115-149]() |

**Runtime registration and dispatch**
```mermaid
sequenceDiagram
    participant Caller as "Algorithm caller"
    participant Planner as "TileAlgorithmPlanner"
    participant Fragments as "StaticCubinFragmentEntry fragments"
    participant Launcher as "launcher"
    participant GPU as "CUDA device"

    Caller->>Planner: "add_static_fragment"
    Planner->>Fragments: "register architecture-specific cubins"
    Caller->>Planner: "try_get_launcher"
    Planner-->>Caller: "launcher"
    Caller->>Launcher: "dispatch(stream, grid, block, args)"
    Launcher->>GPU: "launch selected kernel"
```
Sources: [cpp/tests/detail/jit_lto/cutile_smoke.cu:52-65](), [cpp/tests/detail/jit_lto/cutile_smoke.cu:117-158]()

---

## cuTile Fused 1-NN Example

The cuTile fused 1-NN implementation illustrates how a Python kernel, export signature, configuration matrix, and C++ planner fit together.

`fused_1nn_kernel.py` defines `make_kernel` for half or float inputs, runtime metric selection, int32 or int64 indices, tile dimensions, and optional GPU-specific occupancy and CTA-count settings. The kernel tiles the point and candidate matrices, accumulates a matrix product, computes a score according to the runtime metric code, and reduces scores to the best candidate. [cpp/src/distance/detail/fused_distance_nn/cutile/fused_1nn_kernel.py:54-97](), [cpp/src/distance/detail/fused_distance_nn/cutile/fused_1nn_kernel.py:99-140](), [cpp/src/distance/detail/fused_distance_nn/cutile/fused_1nn_kernel.py:142-190]()

`export_fused_1nn.py` builds a `KernelSignature` containing matrix, norm, index, distance, scalar, and constant tile parameters. Its matrix constraints express row-major layout assumptions, including a unit last-dimension stride and 16-byte base alignment; strict and high-dimensional layouts request a TMA-friendly pitch, and strict SM 8.0/8.6 exports request an additional shape constraint. [cpp/src/distance/detail/fused_distance_nn/cutile/export_fused_1nn.py:61-101](), [cpp/src/distance/detail/fused_distance_nn/cutile/export_fused_1nn.py:135-190]()

The JSON matrix supplies export dimensions and architecture/ABI variants, including data type, tile sizes, ABI label, GPU code, and architecture tag. The C++ planner selects the corresponding entrypoint name and registers the architecture-tagged fragment types. [cpp/src/distance/detail/fused_distance_nn/cutile/fused_1nn_cutile_matrix.json:1-47](), [cpp/src/distance/detail/fused_distance_nn/cutile/fused_1nn_planner.hpp:19-50](), [cpp/src/distance/detail/fused_distance_nn/cutile/fused_1nn_planner.hpp:123-134]()

Sources: [cpp/src/distance/detail/fused_distance_nn/cutile/fused_1nn_kernel.py:54-97](), [cpp/src/distance/detail/fused_distance_nn/cutile/fused_1nn_kernel.py:99-190](), [cpp/src/distance/detail/fused_distance_nn/cutile/export_fused_1nn.py:61-101](), [cpp/src/distance/detail/fused_distance_nn/cutile/export_fused_1nn.py:135-190](), [cpp/src/distance/detail/fused_distance_nn/cutile/fused_1nn_cutile_matrix.json:1-47](), [cpp/src/distance/detail/fused_distance_nn/cutile/fused_1nn_planner.hpp:19-50](), [cpp/src/distance/detail/fused_distance_nn/cutile/fused_1nn_planner.hpp:123-134]()

---

## Smoke Tests and Architecture Coverage

`CutileSmoke.ResolvesExactArchitectureOrSm89Compatibility` checks that supported compute capabilities resolve to expected fragments and that unsupported capabilities return `nullptr`. It explicitly checks SM 8.9 resolving to the SM 8.6 fragment, and conditionally checks the SM 10.3 and SM 10.7 entries. [cpp/tests/detail/jit_lto/cutile_smoke.cu:69-101]()

`CutileSmoke.LaunchesCompatibleCubin` queries runtime capabilities, skips when there is no CUDA device or no compatible embedded cubin, creates a `TileAlgorithmPlanner`, registers smoke fragments, obtains a launcher, dispatches the kernel, and verifies the output. When cuTile is disabled, the test is skipped. [cpp/tests/detail/jit_lto/cutile_smoke.cu:21-27](), [cpp/tests/detail/jit_lto/cutile_smoke.cu:104-123](), [cpp/tests/detail/jit_lto/cutile_smoke.cu:144-166]()

Sources: [cpp/tests/detail/jit_lto/cutile_smoke.cu:21-27](), [cpp/tests/detail/jit_lto/cutile_smoke.cu:69-101](), [cpp/tests/detail/jit_lto/cutile_smoke.cu:104-123](), [cpp/tests/detail/jit_lto/cutile_smoke.cu:144-166]()

---

# Page: ANN Algorithms

# ANN Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/bench/ann/src/cuvs/cuvs_ann_bench_param_parser.h](cpp/bench/ann/src/cuvs/cuvs_ann_bench_param_parser.h)
- [cpp/bench/ann/src/cuvs/cuvs_cagra_diskann_wrapper.h](cpp/bench/ann/src/cuvs/cuvs_cagra_diskann_wrapper.h)
- [cpp/bench/ann/src/cuvs/cuvs_cagra_wrapper.h](cpp/bench/ann/src/cuvs/cuvs_cagra_wrapper.h)
- [cpp/include/cuvs/neighbors/common.hpp](cpp/include/cuvs/neighbors/common.hpp)
- [cpp/include/cuvs/neighbors/refine.hpp](cpp/include/cuvs/neighbors/refine.hpp)
- [cpp/src/core/nvtx.hpp](cpp/src/core/nvtx.hpp)
- [cpp/src/neighbors/ivf_common.cu](cpp/src/neighbors/ivf_common.cu)
- [cpp/src/neighbors/ivf_common.cuh](cpp/src/neighbors/ivf_common.cuh)
- [cpp/src/neighbors/ivf_flat/ivf_flat_interleaved_scan_explicit_inst.cuh](cpp/src/neighbors/ivf_flat/ivf_flat_interleaved_scan_explicit_inst.cuh)
- [cpp/src/neighbors/ivf_flat/ivf_flat_interleaved_scan_ext.cuh](cpp/src/neighbors/ivf_flat/ivf_flat_interleaved_scan_ext.cuh)
- [cpp/src/neighbors/ivf_flat_index.cpp](cpp/src/neighbors/ivf_flat_index.cpp)
- [cpp/src/neighbors/ivf_pq/ivf_pq_fp_8bit.cuh](cpp/src/neighbors/ivf_pq/ivf_pq_fp_8bit.cuh)
- [cpp/src/neighbors/refine/refine_device.cuh](cpp/src/neighbors/refine/refine_device.cuh)
- [python/cuvs_bench/cuvs_bench/config/algos/constraints/__init__.py](python/cuvs_bench/cuvs_bench/config/algos/constraints/__init__.py)
- [python/cuvs_bench/cuvs_bench/config/algos/cuvs_cagra.yaml](python/cuvs_bench/cuvs_bench/config/algos/cuvs_cagra.yaml)

</details>



## Purpose and scope

cuVS provides approximate and exact nearest-neighbor search algorithms with different index structures and search parameters. This parent page compares the algorithm families at a high level and links to their detailed child pages; it does not prescribe a single best choice, since trade-offs depend on dataset size, recall needs, memory limits, and query workload. The common neighbors API defines shared index and parameter types, including the distance metric, while benchmark wrappers expose distinct algorithm configurations. [cpp/include/cuvs/neighbors/common.hpp:130-146](), [cpp/bench/ann/src/cuvs/cuvs_cagra_wrapper.h:141-175]()

Sources: [cpp/include/cuvs/neighbors/common.hpp:130-146](), [cpp/bench/ann/src/cuvs/cuvs_cagra_wrapper.h:141-175]()

## Algorithm Selection Guide

Use the table as a starting point, not as a performance guarantee. The code exposes graph-based and inverted-file families, among others, and benchmarks parameterize build and search independently. For example, CAGRA has graph-build and search-width parameters, while IVF variants expose list and probe settings. [python/cuvs_bench/cuvs_bench/config/algos/cuvs_cagra.yaml:5-33](), [cpp/bench/ann/src/cuvs/cuvs_ann_bench_param_parser.h:80-98]()

| Algorithm family | Index/search approach | High-level trade-off | Explore |
| :--- | :--- | :--- | :--- |
| **CAGRA** | Navigable graph | Offers configurable graph construction and search; benchmark configurations include NN-Descent and IVF-PQ graph seeds. | [CAGRA: Graph-Based ANN](#3.1) |
| **IVF-PQ** | Inverted lists with product-quantized representations | Compression parameters trade index size against codebook quality and recall. | [IVF-PQ: Inverted File with Product Quantization](#3.2) |
| **IVF-Flat, IVF-SQ, IVF-Binary & IVF-RaBitQ** | Inverted-file variants | Select among exact-vector and compressed representations, according to the needs of the application. | [IVF-Flat, IVF-SQ, IVF-Binary & IVF-RaBitQ](#3.3) |
| **HNSW** | Hierarchical graph | A graph-index option covered alongside CPU search and CAGRA conversion. | [HNSW: Hierarchical Navigable Small Worlds](#3.4) |
| **NN-Descent** | KNN graph construction | A graph-construction method that can seed CAGRA. | [NN-Descent: KNN Graph Construction](#3.5) |
| **Brute force, ScaNN, Vamana & other algorithms** | Exact search and specialized index families | Includes exact KNN and alternative graph or quantization approaches. | [Brute Force, ScaNN, Vamana & Other Algorithms](#3.6) |

Sources: [cpp/include/cuvs/neighbors/common.hpp:67-68](), [cpp/include/cuvs/neighbors/common.hpp:70-125](), [cpp/bench/ann/src/cuvs/cuvs_ann_bench_param_parser.h:80-98](), [python/cuvs_bench/cuvs_bench/config/algos/cuvs_cagra.yaml:5-33]()

## Graph-Based ANN

Graph approaches organize neighbor relationships to support search through a graph. In the shared neighbors declarations, `GRAPH_BUILD_ALGO` names `BRUTE_FORCE`, `IVF_PQ`, `NN_DESCENT`, and `ACE` as graph-build choices; the CAGRA benchmark configuration also varies graph degree, intermediate graph degree, and search width. [cpp/include/cuvs/neighbors/common.hpp:67-68](), [python/cuvs_bench/cuvs_bench/config/algos/cuvs_cagra.yaml:5-13]()

### CAGRA: Graph-Based ANN

CAGRA is a GPU-oriented graph-index family with configurable build and search settings. The benchmark configuration includes NN-Descent and IVF-PQ as graph-build choices, as well as split-and-merge configurations using FASTENER or REBUILD. For details, see [CAGRA: Graph-Based ANN](#3.1). [python/cuvs_bench/cuvs_bench/config/algos/cuvs_cagra.yaml:5-13](), [python/cuvs_bench/cuvs_bench/config/algos/cuvs_cagra.yaml:34-77]()

### HNSW: Hierarchical Navigable Small Worlds

HNSW is covered as a separate graph-index family, including hnswlib integration, CAGRA-to-HNSW conversion, and CPU search. The provided benchmark parameter constraints include an HNSW search `ef` setting that must be at least `k`. For details, see [HNSW: Hierarchical Navigable Small Worlds](#3.4). [python/cuvs_bench/cuvs_bench/config/algos/constraints/__init__.py:130-132]()

### NN-Descent: KNN Graph Construction

NN-Descent is a graph-construction option in the shared `GRAPH_BUILD_ALGO` enum and appears as a CAGRA build choice in benchmark configuration. Its role and construction details are covered in the child page. For details, see [NN-Descent: KNN Graph Construction](#3.5). [cpp/include/cuvs/neighbors/common.hpp:67-68](), [python/cuvs_bench/cuvs_bench/config/algos/cuvs_cagra.yaml:5-10]()

Sources: [cpp/include/cuvs/neighbors/common.hpp:67-68](), [python/cuvs_bench/cuvs_bench/config/algos/cuvs_cagra.yaml:5-13](), [python/cuvs_bench/cuvs_bench/config/algos/cuvs_cagra.yaml:34-77](), [python/cuvs_bench/cuvs_bench/config/algos/constraints/__init__.py:130-132]()

## Quantization & Inverted File (IVF)

Inverted-file search works with selected lists, with `n_probes` controlling how many are searched in the IVF benchmark parameters. The shared IVF implementation computes cumulative chunk offsets for the selected clusters and maps result positions back to database indices. [cpp/bench/ann/src/cuvs/cuvs_ann_bench_param_parser.h:80-98](), [cpp/src/neighbors/ivf_common.cu:17-50](), [cpp/src/neighbors/ivf_common.cuh:141-146]()

### IVF-PQ: Inverted File with Product Quantization

IVF-PQ combines list-based search with product-quantization configuration. Its exposed parameters include `pq_bits`, `pq_dim`, and codebook kind; the shared VPQ parameters document the general size-versus-recall trade-off of smaller PQ bit widths. For details, see [IVF-PQ: Inverted File with Product Quantization](#3.2). [cpp/bench/ann/src/cuvs/cuvs_ann_bench_param_parser.h:124-149](), [cpp/include/cuvs/neighbors/common.hpp:70-87]()

### IVF-Flat, IVF-SQ, IVF-Binary & IVF-RaBitQ

These variants provide alternative inverted-file representations. The IVF-Flat index stores list data and associated indices, along with cluster centers and list sizes; IVF-SQ, IVF-Binary, and IVF-RaBitQ are separate benchmarked families. Their representation and operational differences are detailed on the child page. For details, see [IVF-Flat, IVF-SQ, IVF-Binary & IVF-RaBitQ](#3.3). [cpp/src/neighbors/ivf_flat_index.cpp:28-46](), [cpp/bench/ann/src/cuvs/cuvs_ann_bench_param_parser.h:12-16](), [cpp/bench/ann/src/cuvs/cuvs_ann_bench_param_parser.h:27-48]()

Sources: [cpp/bench/ann/src/cuvs/cuvs_ann_bench_param_parser.h:80-98](), [cpp/src/neighbors/ivf_common.cu:17-50](), [cpp/src/neighbors/ivf_common.cuh:141-146](), [cpp/bench/ann/src/cuvs/cuvs_ann_bench_param_parser.h:124-149](), [cpp/include/cuvs/neighbors/common.hpp:70-87](), [cpp/src/neighbors/ivf_flat_index.cpp:28-46](), [cpp/bench/ann/src/cuvs/cuvs_ann_bench_param_parser.h:12-16](), [cpp/bench/ann/src/cuvs/cuvs_ann_bench_param_parser.h:27-48]()

## Specialized & Exact Search

### Brute Force, ScaNN, Vamana & Other Algorithms

The neighbors build-algorithm enum includes `BRUTE_FORCE` as a graph-build option. The broader algorithm collection also includes exact brute-force KNN, ScaNN, Vamana/DiskANN, ball cover, and all-neighbors construction; see the child page for family-specific detail. For details, see [Brute Force, ScaNN, Vamana & Other Algorithms](#3.6). [cpp/include/cuvs/neighbors/common.hpp:67-68]()

Sources: [cpp/include/cuvs/neighbors/common.hpp:67-68]()

## Mapping Algorithms to Code Entities

These diagrams connect algorithm concepts to code symbols that can be searched in the repository.

### Algorithm Families and Shared Neighbors Types

Title: "Algorithm Families and Shared Neighbors Types"

```mermaid
graph TD
    Shared["cuvs::neighbors::index"]
    Params["cuvs::neighbors::index_params"]
    BuildAlgo["GRAPH_BUILD_ALGO"]
    CAGRA["cuvs::neighbors::cagra"]
    IVFPQ["cuvs::neighbors::ivf_pq"]
    IVFFlat["cuvs::neighbors::ivf_flat"]
    NNDescent["cuvs::neighbors::nn_descent"]
    BruteForce["BRUTE_FORCE"]
    IVFPQBuild["IVF_PQ"]
    NNDescentBuild["NN_DESCENT"]
    ACE["ACE"]
    Shared --> CAGRA
    Shared --> IVFPQ
    Shared --> IVFFlat
    Params --> BuildAlgo
    BuildAlgo --> BruteForce
    BuildAlgo --> IVFPQBuild
    BuildAlgo --> NNDescentBuild
    BuildAlgo --> ACE
    NNDescent --> NNDescentBuild
```

Sources: [cpp/include/cuvs/neighbors/common.hpp:67-68](), [cpp/include/cuvs/neighbors/common.hpp:130-146](), [cpp/bench/ann/src/cuvs/cuvs_cagra_wrapper.h:13-20]()

### CAGRA Benchmark Configuration and Build Choices

Title: "CAGRA Benchmark Configuration to Code Entities"

```mermaid
flowchart LR
    Config["cuvs_cagra.yaml"]
    Build["graph_build_algo"]
    Search["search_width"]
    Degree["graph_degree"]
    NND["NN_DESCENT"]
    PQ["IVF_PQ"]
    Merge["merge_type"]
    Fastener["FASTENER"]
    Rebuild["REBUILD"]
    Config --> Build
    Config --> Search
    Config --> Degree
    Build --> NND
    Build --> PQ
    Config --> Merge
    Merge --> Fastener
    Merge --> Rebuild
```

Sources: [python/cuvs_bench/cuvs_bench/config/algos/cuvs_cagra.yaml:1-13](), [python/cuvs_bench/cuvs_bench/config/algos/cuvs_cagra.yaml:34-77]()

## Advanced Index Features

Advanced features operate across or alongside individual index families. Refinement reranks a set of approximate candidates by calculating their distances to the query and selecting the top `k`; it can therefore complement a compressed or approximate search. Other topics in this area include dynamic batching, multi-GPU search, and prefiltering. For details, see [Advanced Index Features](#3.7). [cpp/include/cuvs/neighbors/refine.hpp:25-33](), [cpp/bench/ann/src/cuvs/cuvs_cagra_wrapper.h:150-162]()

Sources: [cpp/include/cuvs/neighbors/refine.hpp:25-33](), [cpp/bench/ann/src/cuvs/cuvs_cagra_wrapper.h:150-162]()

---

# Page: CAGRA: Graph-Based ANN

# CAGRA: Graph-Based ANN

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/src/neighbors/mg_cagra.cpp](c/src/neighbors/mg_cagra.cpp)
- [cpp/bench/ann/src/cuvs/cuvs_mg_cagra_wrapper.h](cpp/bench/ann/src/cuvs/cuvs_mg_cagra_wrapper.h)
- [cpp/include/cuvs/neighbors/cagra.hpp](cpp/include/cuvs/neighbors/cagra.hpp)
- [cpp/src/neighbors/cagra.cuh](cpp/src/neighbors/cagra.cuh)
- [cpp/src/neighbors/cagra_merge_inst.cu.in](cpp/src/neighbors/cagra_merge_inst.cu.in)
- [cpp/src/neighbors/cagra_optimize.cu](cpp/src/neighbors/cagra_optimize.cu)
- [cpp/src/neighbors/cagra_search_inst.cu.in](cpp/src/neighbors/cagra_search_inst.cu.in)
- [cpp/src/neighbors/detail/cagra/add_nodes.cuh](cpp/src/neighbors/detail/cagra/add_nodes.cuh)
- [cpp/src/neighbors/detail/cagra/cagra_build.cuh](cpp/src/neighbors/detail/cagra/cagra_build.cuh)
- [cpp/src/neighbors/detail/cagra/cagra_merge.cuh](cpp/src/neighbors/detail/cagra/cagra_merge.cuh)
- [cpp/src/neighbors/detail/cagra/cagra_search.cuh](cpp/src/neighbors/detail/cagra/cagra_search.cuh)
- [cpp/src/neighbors/detail/cagra/factory.cuh](cpp/src/neighbors/detail/cagra/factory.cuh)
- [cpp/src/neighbors/detail/cagra/graph_core.cuh](cpp/src/neighbors/detail/cagra/graph_core.cuh)
- [cpp/src/neighbors/detail/cagra/graph_shared.cu](cpp/src/neighbors/detail/cagra/graph_shared.cu)
- [cpp/src/neighbors/detail/cagra/search_multi_cta.cuh](cpp/src/neighbors/detail/cagra/search_multi_cta.cuh)
- [cpp/src/neighbors/detail/cagra/search_multi_cta_inst.cuh](cpp/src/neighbors/detail/cagra/search_multi_cta_inst.cuh)
- [cpp/src/neighbors/detail/cagra/search_multi_cta_kernel.cuh](cpp/src/neighbors/detail/cagra/search_multi_cta_kernel.cuh)
- [cpp/src/neighbors/detail/cagra/search_multi_kernel.cuh](cpp/src/neighbors/detail/cagra/search_multi_kernel.cuh)
- [cpp/src/neighbors/detail/cagra/search_plan.cuh](cpp/src/neighbors/detail/cagra/search_plan.cuh)
- [cpp/src/neighbors/detail/cagra/search_single_cta.cuh](cpp/src/neighbors/detail/cagra/search_single_cta.cuh)
- [cpp/src/neighbors/detail/cagra/search_single_cta_inst.cuh](cpp/src/neighbors/detail/cagra/search_single_cta_inst.cuh)
- [cpp/src/neighbors/detail/cagra/search_single_cta_kernel.cuh](cpp/src/neighbors/detail/cagra/search_single_cta_kernel.cuh)
- [cpp/src/neighbors/detail/promoted_i4_warp_mma.cuh](cpp/src/neighbors/detail/promoted_i4_warp_mma.cuh)
- [cpp/src/neighbors/mg/mg_cagra_inst.cu.in](cpp/src/neighbors/mg/mg_cagra_inst.cu.in)
- [cpp/src/preprocessing/quantize/bbq.cu](cpp/src/preprocessing/quantize/bbq.cu)
- [cpp/src/preprocessing/quantize/detail/bbq_distance.cuh](cpp/src/preprocessing/quantize/detail/bbq_distance.cuh)
- [cpp/tests/neighbors/ann_cagra.cuh](cpp/tests/neighbors/ann_cagra.cuh)
- [cpp/tests/neighbors/ann_cagra/test_float_uint32_t.cu](cpp/tests/neighbors/ann_cagra/test_float_uint32_t.cu)
- [cpp/tests/neighbors/ann_cagra/test_half_uint32_t.cu](cpp/tests/neighbors/ann_cagra/test_half_uint32_t.cu)
- [cpp/tests/neighbors/ann_cagra/test_int8_t_uint32_t.cu](cpp/tests/neighbors/ann_cagra/test_int8_t_uint32_t.cu)
- [cpp/tests/neighbors/ann_cagra/test_merge_fastener.cu](cpp/tests/neighbors/ann_cagra/test_merge_fastener.cu)
- [cpp/tests/neighbors/ann_cagra/test_optimize_uint32_t.cu](cpp/tests/neighbors/ann_cagra/test_optimize_uint32_t.cu)
- [cpp/tests/neighbors/ann_cagra/test_uint8_t_uint32_t.cu](cpp/tests/neighbors/ann_cagra/test_uint8_t_uint32_t.cu)
- [cpp/tests/neighbors/ann_nn_descent_bbq.cuh](cpp/tests/neighbors/ann_nn_descent_bbq.cuh)
- [cpp/tests/neighbors/mg.cuh](cpp/tests/neighbors/mg.cuh)
- [java/cuvs-java/src/test/java/com/nvidia/cuvs/CagraBbqIT.java](java/cuvs-java/src/test/java/com/nvidia/cuvs/CagraBbqIT.java)
- [notebooks/VectorSearch_QuestionRetrieval.ipynb](notebooks/VectorSearch_QuestionRetrieval.ipynb)
- [notebooks/ivf_flat_example.ipynb](notebooks/ivf_flat_example.ipynb)
- [notebooks/tutorial_ivf_pq.ipynb](notebooks/tutorial_ivf_pq.ipynb)

</details>



## Purpose and scope

CAGRA is a graph-based approximate nearest-neighbor index. This page covers the construction and optimization interfaces visible in the supplied code, search parameters and dispatch, ACE build parameters, index extension, and index merging. The available source excerpts do not show the serialization implementation or the fastener merge path, so those topics are limited to what can be established from the shown code. [cpp/include/cuvs/neighbors/cagra.hpp:43-56](), [cpp/src/neighbors/cagra.cuh:83-111](), [cpp/src/neighbors/detail/cagra/cagra_merge.cuh:38-68]()

Sources: [cpp/include/cuvs/neighbors/cagra.hpp:43-56](), [cpp/src/neighbors/cagra.cuh:83-111](), [cpp/src/neighbors/detail/cagra/cagra_merge.cuh:38-68]()

---

## 1. Index Construction Pipeline

CAGRA represents each dataset row with a fixed-width neighbor row: the graph is a dense matrix of neighbor indices, with one row per point and a common degree. A kNN graph is the starting structure for the index. [cpp/src/neighbors/cagra.cuh:83-91]()

### Construction Workflow & Seeding Strategies

The public construction interfaces include `build_knn_graph` overloads for IVF-PQ and NN-Descent graph seeding, as well as `cagra::build` for constructing an index. The IVF-PQ overload delegates to `cagra::detail::build_knn_graph`; the documented build path then optimizes the intermediate graph and constructs an index from the result. [cpp/src/neighbors/cagra.cuh:97-139](), [cpp/src/neighbors/cagra.cuh:141-167]()

| Stage | Code entity | Role |
|---|---|---|
| IVF-PQ seeding | `build_knn_graph(..., ivf_pq_params)` | Produces a host kNN graph; the detail implementation accepts `L2Expanded`, `InnerProduct`, and `CosineExpanded` metrics. [cpp/src/neighbors/cagra.cuh:121-139](), [cpp/src/neighbors/detail/cagra/cagra_build.cuh:160-170]() |
| NN-Descent seeding | `build_knn_graph(..., nn_descent::index_params)` | Alternative interface for producing the initial graph; the shown API documentation lists `L2Expanded` support. [cpp/src/neighbors/cagra.cuh:141-167]() |
| Degree validation | `check_graph_degree` | Requires at least two dataset rows; caps the intermediate degree at `dataset_size - 1` and reduces the output degree if it exceeds the intermediate degree. [cpp/src/neighbors/detail/cagra/cagra_build.cuh:64-88]() |
| Index construction | `cagra::build` | Builds an index; the documented example constructs one from the dataset and optimized graph. [cpp/src/neighbors/cagra.cuh:97-111]() |

In the IVF-PQ implementation, `write_to_graph` copies candidate neighbors into the output graph while skipping the point itself. The host refinement path optionally calls `cuvs::neighbors::refine` when the requested `top_k` differs from the GPU candidate count, then writes the refined neighbors. [cpp/src/neighbors/detail/cagra/cagra_build.cuh:90-112](), [cpp/src/neighbors/detail/cagra/cagra_build.cuh:114-158]()

**Diagram: Construction APIs and code entities**

```mermaid
flowchart TD
    Dataset["dataset: row-major matrix"] --> IVF["build_knn_graph(..., ivf_pq_params)"]
    Dataset --> NND["build_knn_graph(..., nn_descent::index_params)"]
    IVF --> Detail["cagra::detail::build_knn_graph"]
    Detail --> Refine["refine_host_and_write_graph"]
    NND --> Graph["knn_graph"]
    Refine --> Graph
    Graph --> Optimize["cagra::optimize"]
    Optimize --> Build["cagra::build"]
    Build --> Index["cagra::index"]
```

Sources: [cpp/src/neighbors/cagra.cuh:97-167](), [cpp/src/neighbors/detail/cagra/cagra_build.cuh:64-158]()

### Pruning and Optimization

The graph optimization implementation includes `kern_fused_prune`. For each node, it loads the current neighbor row into shared memory and counts detour paths of the form `A → D → B`; these counts inform which candidate edges are retained. The kernel also has a `VariableDegree` mode that records a per-node natural degree. [cpp/src/neighbors/detail/cagra/graph_core.cuh:92-116](), [cpp/src/neighbors/detail/cagra/graph_core.cuh:153-179]()

Graph sorting is implemented by `kern_sort`: it computes distances from each source node to its listed neighbors, sorts neighbor IDs by those distances, and writes the sorted row back. The shown distance branches include `InnerProduct`, `CosineExpanded`, `L2Expanded`, `L1`, and `BitwiseHamming`. [cpp/src/neighbors/detail/cagra/graph_shared.cu:27-33](), [cpp/src/neighbors/detail/cagra/graph_shared.cu:43-120]()

Sources: [cpp/src/neighbors/detail/cagra/graph_core.cuh:92-116](), [cpp/src/neighbors/detail/cagra/graph_core.cuh:153-179](), [cpp/src/neighbors/detail/cagra/graph_shared.cu:27-120]()

---

## 2. ACE: Augmented Core Extraction

The public header defines `graph_build_params::ace_params` for ACE (Augmented Core Extraction) partitioned graph builds. Its `n_partitions` setting defaults to zero, in which case the documented behavior is to derive the partition count from available host and GPU memory. [cpp/include/cuvs/neighbors/cagra.hpp:172-181]()

The supplied tests show a host-dataset build path: when a host dataset is supplied, the test calls `cagra::build` and then attaches padded device storage with `cagra::update_dataset`. The test comment identifies the in-memory ACE result as graph-only. Otherwise, it builds from the padded dataset view and calls `update_dataset`. [cpp/tests/neighbors/ann_cagra.cuh:58-80]()

The available implementation excerpt does not show ACE partition-label generation, disk-workspace behavior, or the partition build/assembly algorithm. Those implementation details therefore cannot be described from the provided source lines. [cpp/include/cuvs/neighbors/cagra.hpp:172-181](), [cpp/tests/neighbors/ann_cagra.cuh:58-80]()

**Diagram: ACE parameters, host build, and dataset attachment**

```mermaid
flowchart TD
    Params["graph_build_params::ace_params"] --> Build["cagra::build"]
    Host["ace_host_dataset"] --> Build
    Build --> GraphIndex["host-built index: graph-only"]
    Padded["device_padded_dataset_view"] --> Attach["cagra::update_dataset"]
    GraphIndex --> Attach
    Attach --> SearchIndex["device_padded_index"]
```

Sources: [cpp/include/cuvs/neighbors/cagra.hpp:172-181](), [cpp/tests/neighbors/ann_cagra.cuh:58-80]()

---

## 3. Search Algorithms & Execution Plans

`cagra::search_params` exposes controls for query batching, retained intermediate results, iteration bounds, search width, thread-block size, hash-map behavior, filtering, and shared-memory data type. `itopk_size` is documented as the main accuracy-versus-speed control: increasing it improves search accuracy. [cpp/include/cuvs/neighbors/cagra.hpp:56-81](), [cpp/include/cuvs/neighbors/cagra.hpp:83-135]()

### Search Strategies

The search algorithm enum includes `SINGLE_CTA`, `MULTI_CTA`, `MULTI_KERNEL`, and `AUTO`. The parameter comments identify `SINGLE_CTA` as intended for large batches and `MULTI_CTA` for small batches. When `AUTO` is resolved in `search_plan_impl_base`, persistent mode selects `SINGLE_CTA`; otherwise the code selects `SINGLE_CTA` when `itopk_size <= 512` and the configured maximum query count is at least twice the GPU SM count, and selects `MULTI_CTA` otherwise. [cpp/include/cuvs/neighbors/cagra.hpp:43-50](), [cpp/src/neighbors/detail/cagra/search_plan.cuh:100-133]()

`search_main_core` creates a plan through `factory::create`, checks it, prepares padded query storage when needed, and invokes the plan in batches. If the query row stride differs from its logical dimension, it processes queries individually; otherwise it uses the batched path. [cpp/src/neighbors/detail/cagra/cagra_search.cuh:51-61](), [cpp/src/neighbors/detail/cagra/cagra_search.cuh:85-113](), [cpp/src/neighbors/detail/cagra/cagra_search.cuh:114-164]()

`factory::dispatch_kernel` maps `SINGLE_CTA` to `single_cta_search::search`, `MULTI_CTA` to `multi_cta_search::search`, and the remaining algorithm choice to `multi_kernel_search::search`. [cpp/src/neighbors/detail/cagra/factory.cuh:27-44](), [cpp/src/neighbors/detail/cagra/factory.cuh:46-70]()

| Search parameter | Meaning |
|---|---|
| `max_queries` | Maximum concurrent query batch; zero requests automatic selection. [cpp/include/cuvs/neighbors/cagra.hpp:56-59]() |
| `itopk_size` | Number of intermediate results retained; principal accuracy/speed tuning parameter. [cpp/include/cuvs/neighbors/cagra.hpp:60-66]() |
| `max_iterations`, `min_iterations` | Upper and lower iteration bounds; zero maximum requests automatic selection. [cpp/include/cuvs/neighbors/cagra.hpp:67-69](), [cpp/include/cuvs/neighbors/cagra.hpp:79-84]() |
| `search_width` | Number of graph nodes selected as starting points per iteration. [cpp/include/cuvs/neighbors/cagra.hpp:79-82]() |
| `persistent` | Enables the persistent-kernel option; the header documents support for `SINGLE_CTA` only. [cpp/include/cuvs/neighbors/cagra.hpp:99-121]() |
| `filtering_rate` | Expected fraction of nodes filtered out; a negative value requests automatic inference where possible. [cpp/include/cuvs/neighbors/cagra.hpp:123-131]() |

**Diagram: Search API and code dispatch**

```mermaid
flowchart TD
    Queries["queries: device matrix"] --> Core["search_main_core"]
    Graph["graph: device matrix"] --> Core
    Params["cagra::search_params"] --> Factory["factory::create"]
    Core --> Factory
    Factory --> Plan["search_plan_impl"]
    Plan --> Dispatch{"search_algo"}
    Dispatch --> Single["single_cta_search::search"]
    Dispatch --> Multi["multi_cta_search::search"]
    Dispatch --> Kernel["multi_kernel_search::search"]
    Single --> Results["neighbors and distances"]
    Multi --> Results
    Kernel --> Results
```

Sources: [cpp/include/cuvs/neighbors/cagra.hpp:43-135](), [cpp/src/neighbors/detail/cagra/cagra_search.cuh:51-61](), [cpp/src/neighbors/detail/cagra/cagra_search.cuh:85-164](), [cpp/src/neighbors/detail/cagra/factory.cuh:27-70](), [cpp/src/neighbors/detail/cagra/search_plan.cuh:100-133]()

---

## 4. Index Extension and Merging

### Index Extension (`add_node_core`)

`add_node_core` extends an index using an additional dataset view and an output graph. It derives the existing graph degree, dimension, and dataset size from the index, and uses a temporary base degree of twice the graph degree. It also counts incoming edges for existing nodes before processing new vectors. [cpp/src/neighbors/detail/cagra/add_nodes.cuh:23-50]()

The function estimates a search batch size from available workspace and per-vector temporary storage. For each batch, it copies new vectors into query storage, calls `neighbors::cagra::search` to find `base_degree` neighbors, copies neighbor IDs to host memory, and proceeds to rank-based reordering. The shown code warns when search results contain IDs outside the old dataset range. [cpp/src/neighbors/detail/cagra/add_nodes.cuh:55-80](), [cpp/src/neighbors/detail/cagra/add_nodes.cuh:87-145](), [cpp/src/neighbors/detail/cagra/add_nodes.cuh:148-158]()

Sources: [cpp/src/neighbors/detail/cagra/add_nodes.cuh:23-50](), [cpp/src/neighbors/detail/cagra/add_nodes.cuh:55-80](), [cpp/src/neighbors/detail/cagra/add_nodes.cuh:87-158]()

### Merging

The shown `merge_rebuild` implementation merges indexes by validating inputs and rebuilding an index over a merged dataset. It requires attached, dense row-major datasets; validates compatible dimensions and row strides; and checks that the supplied merged dataset has the expected row count, dimension, and stride. The shown merge filter handling supports `None` and `Bitset`; bitmap, bloom, and roaring filters are rejected in the rebuild path. [cpp/src/neighbors/detail/cagra/cagra_merge.cuh:40-59](), [cpp/src/neighbors/detail/cagra/cagra_merge.cuh:62-124]()

The rebuild path copies rows from each input dataset into the merged output, disables dataset attachment during the build, calls `cagra::build`, and then attaches the merged dataset with `cagra::update_dataset`. [cpp/src/neighbors/detail/cagra/cagra_merge.cuh:126-161]()

The supplied excerpts do not show the implementation of the fastener merge path or its selection criteria; those details cannot be established here. [cpp/src/neighbors/detail/cagra/cagra_merge.cuh:38-68]()

**Diagram: Index merge rebuild flow**

```mermaid
flowchart TD
    Indices["input cagra::index objects"] --> Validate["merge_rebuild validation"]
    Filter["row_filter: None or Bitset"] --> Count["merged_dataset_size"]
    Indices --> Count
    Indices --> Copy["merge_dataset row copies"]
    Count --> Dataset["merged_dataset"]
    Copy --> Dataset
    Dataset --> Build["cagra::build"]
    Params["cagra::index_params"] --> Build
    Build --> Update["cagra::update_dataset"]
    Update --> Merged["merged CAGRA index"]
```

Sources: [cpp/src/neighbors/detail/cagra/cagra_merge.cuh:40-59](), [cpp/src/neighbors/detail/cagra/cagra_merge.cuh:62-124](), [cpp/src/neighbors/detail/cagra/cagra_merge.cuh:126-161]()

---

## 5. Serialization and Interoperability

The supplied code shows the multi-GPU benchmark wrapper calling `cagra::serialize` to save its index and `cagra::deserialize` to load it. After loading, the wrapper derives `query_dim_` from the loaded index when an index is present. These call sites establish that the wrapper uses the CAGRA serialization APIs, but the provided excerpts do not include their implementations or define the serialized format. [cpp/bench/ann/src/cuvs/cuvs_mg_cagra_wrapper.h:142-159]()

The available sources do not show a CAGRA-to-HNSW export implementation, its heuristics, or a native serialization layout; those details are not described here. [cpp/bench/ann/src/cuvs/cuvs_mg_cagra_wrapper.h:142-159]()

**Diagram: Serialization call sites in the multi-GPU wrapper**

```mermaid
flowchart LR
    Index["cuvs_mg_cagra::index_"] --> Save["cagra::serialize"]
    Save --> File["file"]
    File --> Load["cagra::deserialize"]
    Load --> Index
    Index --> Dim["query_dim_"]
```

Sources: [cpp/bench/ann/src/cuvs/cuvs_mg_cagra_wrapper.h:142-159]()

---

# Page: IVF-PQ: Inverted File with Product Quantization

# IVF-PQ: Inverted File with Product Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/include/cuvs/neighbors/ivf_pq.h](c/include/cuvs/neighbors/ivf_pq.h)
- [c/src/neighbors/ivf_pq.cpp](c/src/neighbors/ivf_pq.cpp)
- [cpp/cmake/modules/ConfigureCUDA.cmake](cpp/cmake/modules/ConfigureCUDA.cmake)
- [cpp/include/cuvs/neighbors/ivf_flat.hpp](cpp/include/cuvs/neighbors/ivf_flat.hpp)
- [cpp/include/cuvs/neighbors/ivf_pq.hpp](cpp/include/cuvs/neighbors/ivf_pq.hpp)
- [cpp/src/neighbors/detail/ann_utils.cuh](cpp/src/neighbors/detail/ann_utils.cuh)
- [cpp/src/neighbors/detail/cagra/utils.hpp](cpp/src/neighbors/detail/cagra/utils.hpp)
- [cpp/src/neighbors/ivf_flat/ivf_flat_build.cuh](cpp/src/neighbors/ivf_flat/ivf_flat_build.cuh)
- [cpp/src/neighbors/ivf_flat/ivf_flat_search.cuh](cpp/src/neighbors/ivf_flat/ivf_flat_search.cuh)
- [cpp/src/neighbors/ivf_pq/ivf_pq_build.cuh](cpp/src/neighbors/ivf_pq/ivf_pq_build.cuh)
- [cpp/src/neighbors/ivf_pq/ivf_pq_build_common.cu](cpp/src/neighbors/ivf_pq/ivf_pq_build_common.cu)
- [cpp/src/neighbors/ivf_pq/ivf_pq_codepacking.cuh](cpp/src/neighbors/ivf_pq/ivf_pq_codepacking.cuh)
- [cpp/src/neighbors/ivf_pq/ivf_pq_compute_similarity.cuh](cpp/src/neighbors/ivf_pq/ivf_pq_compute_similarity.cuh)
- [cpp/src/neighbors/ivf_pq/ivf_pq_compute_similarity.hpp](cpp/src/neighbors/ivf_pq/ivf_pq_compute_similarity.hpp)
- [cpp/src/neighbors/ivf_pq/ivf_pq_compute_similarity_impl.cuh](cpp/src/neighbors/ivf_pq/ivf_pq_compute_similarity_impl.cuh)
- [cpp/src/neighbors/ivf_pq/ivf_pq_search.cuh](cpp/src/neighbors/ivf_pq/ivf_pq_search.cuh)
- [cpp/src/neighbors/ivf_pq/ivf_pq_serialize.cuh](cpp/src/neighbors/ivf_pq/ivf_pq_serialize.cuh)
- [cpp/src/neighbors/refine/refine_host.hpp](cpp/src/neighbors/refine/refine_host.hpp)
- [cpp/tests/cluster/kmeans_balanced.cu](cpp/tests/cluster/kmeans_balanced.cu)
- [python/cuvs/cuvs/neighbors/ivf_flat/__init__.py](python/cuvs/cuvs/neighbors/ivf_flat/__init__.py)
- [python/cuvs/cuvs/neighbors/ivf_flat/ivf_flat.pxd](python/cuvs/cuvs/neighbors/ivf_flat/ivf_flat.pxd)
- [python/cuvs/cuvs/neighbors/ivf_flat/ivf_flat.pyx](python/cuvs/cuvs/neighbors/ivf_flat/ivf_flat.pyx)
- [python/cuvs/cuvs/neighbors/ivf_pq/__init__.py](python/cuvs/cuvs/neighbors/ivf_pq/__init__.py)
- [python/cuvs/cuvs/neighbors/ivf_pq/ivf_pq.pxd](python/cuvs/cuvs/neighbors/ivf_pq/ivf_pq.pxd)
- [python/cuvs/cuvs/neighbors/ivf_pq/ivf_pq.pyx](python/cuvs/cuvs/neighbors/ivf_pq/ivf_pq.pyx)
- [python/cuvs/cuvs/tests/test_ivf_flat.py](python/cuvs/cuvs/tests/test_ivf_flat.py)
- [python/cuvs/cuvs/tests/test_ivf_pq.py](python/cuvs/cuvs/tests/test_ivf_pq.py)

</details>



## Purpose and scope

IVF-PQ combines an inverted-file index with lossy Product Quantization (PQ): coarse clustering assigns vectors to lists, and PQ represents vectors compactly with codes. Search selects a subset of lists and evaluates candidates using compressed representations and lookup-table-based similarity computation. This page covers the documented C++ parameters and implementation entry points, the Python-facing API, list layouts, search flow, and serialization interfaces. [cpp/include/cuvs/neighbors/ivf_pq.hpp:29-90](), [cpp/src/neighbors/ivf_pq/ivf_pq_search.cuh:52-71](), [python/cuvs/cuvs/neighbors/ivf_pq/ivf_pq.pxd:125-163]()

Sources: [cpp/include/cuvs/neighbors/ivf_pq.hpp:29-90](), [cpp/src/neighbors/ivf_pq/ivf_pq_search.cuh:52-71](), [python/cuvs/cuvs/neighbors/ivf_pq/ivf_pq.pxd:125-163]()

## Coarse IVF Clustering

The index parameter `n_lists` specifies the number of inverted lists (clusters); the C++ API suggests approximately 1,000–10,000 vectors per list as a configuration hint. Build parameters also expose the K-means iteration count and training-set fraction. [cpp/include/cuvs/neighbors/ivf_pq.hpp:47-58]()

The IVF-PQ build implementation includes the K-means API and a balanced K-means implementation, but the available excerpts do not show the build call site that selects or invokes clustering. Accordingly, the include alone does not establish which clustering implementation is used for a particular build. [cpp/src/neighbors/ivf_pq/ivf_pq_build.cuh:20-24]()

For coarse clustering, `coarse_clustering_metric` maps `InnerProduct` to `L2Expanded` and leaves other metrics unchanged. [cpp/src/neighbors/ivf_pq/ivf_pq_build.cuh:72-78]()

The build helpers document residuals as rotated differences between data vectors and their assigned centers. `select_residuals` gathers rows by index, subtracts a center, and multiplies by the rotation matrix. `flat_compute_residuals` documents the corresponding per-row operation using labels and centers; for cosine distance, it normalizes data after type conversion before residual computation. [cpp/src/neighbors/ivf_pq/ivf_pq_build.cuh:80-131](), [cpp/src/neighbors/ivf_pq/ivf_pq_build.cuh:134-180]()

### Data Flow: Coarse Clustering to Residuals

This diagram connects the clustering and residual concepts to named code entities. It shows the documented flow and helpers, not an assertion that the excerpt includes every build call site. [cpp/include/cuvs/neighbors/ivf_pq.hpp:47-58](), [cpp/src/neighbors/ivf_pq/ivf_pq_build.cuh:67-131]()

**Diagram: Coarse-clustering and residual helpers**

```mermaid
graph TD
    Dataset["Dataset rows"] --> KMeansAPI["cuvs::cluster::kmeans"]
    KMeansAPI --> Centers["Coarse centers"]
    Dataset --> SelectResiduals["select_residuals"]
    Centers --> SelectResiduals
    Dataset --> FlatResiduals["flat_compute_residuals"]
    Centers --> FlatResiduals
    SelectResiduals --> Residuals["Rotated residual vectors"]
    FlatResiduals --> Residuals
```

Sources: [cpp/include/cuvs/neighbors/ivf_pq.hpp:47-58](), [cpp/src/neighbors/ivf_pq/ivf_pq_build.cuh:67-131](), [cpp/src/neighbors/ivf_pq/ivf_pq_build.cuh:134-180]()

## Product Quantization (PQ)

PQ configuration is exposed through `index_params`. `pq_dim` specifies the dimensionality of the compressed representation; if it is zero, the API selects a value using a heuristic. The product `pq_dim * pq_bits` must be a multiple of eight. The API describes smaller `pq_dim` and `pq_bits` as reducing index size and potentially improving search performance at the cost of recall. Supported `pq_bits` values are 4 through 8. [cpp/include/cuvs/neighbors/ivf_pq.hpp:60-80]()

`codebook_gen` selects between `PER_SUBSPACE` and `PER_CLUSTER` codebook generation. The parameter `max_train_points_per_pq_code` limits the number of training points used per PQ code; the documented training-point count per codebook is `pq_book_size * max_train_points_per_pq_code`. [cpp/include/cuvs/neighbors/ivf_pq.hpp:33-37](), [cpp/include/cuvs/neighbors/ivf_pq.hpp:125-132]()

Rotation behavior is controlled by `force_random_rotation`. The API documents that when the input dimension is not divisible by `pq_dim`, a rotation is applied to transform the working dimension to a multiple of `pq_dim`; when dimensions already match, the default transform is the identity unless random rotation is forced. [cpp/include/cuvs/neighbors/ivf_pq.hpp:92-104]()

The build helpers describe residual transformation as `rotation_matrix %* (dataset - center)`. In the flat residual helper, cosine inputs are converted to float and row-normalized before the residual operation. [cpp/src/neighbors/ivf_pq/ivf_pq_build.cuh:80-83](), [cpp/src/neighbors/ivf_pq/ivf_pq_build.cuh:134-180]()

Sources: [cpp/include/cuvs/neighbors/ivf_pq.hpp:33-37](), [cpp/include/cuvs/neighbors/ivf_pq.hpp:60-80](), [cpp/include/cuvs/neighbors/ivf_pq.hpp:92-104](), [cpp/include/cuvs/neighbors/ivf_pq.hpp:125-132](), [cpp/src/neighbors/ivf_pq/ivf_pq_build.cuh:80-83](), [cpp/src/neighbors/ivf_pq/ivf_pq_build.cuh:134-180]()

## Index Layout and Memory Management

`list_layout` controls how PQ codes are stored in IVF lists. `FLAT` stores each vector’s codes contiguously; `INTERLEAVED` interleaves codes from multiple vectors for coalesced GPU memory access and is the C++ default. [cpp/include/cuvs/neighbors/ivf_pq.hpp:39-45](), [cpp/include/cuvs/neighbors/ivf_pq.hpp:84-90]()

| Layout | Documented representation | Intended consideration |
|---|---|---|
| `FLAT` | Each vector’s PQ codes are contiguous. | Contiguous per-vector representation. |
| `INTERLEAVED` | Codes from multiple vectors are interleaved. | Coalesced GPU access during search; default layout. |

Sources: [cpp/include/cuvs/neighbors/ivf_pq.hpp:39-45](), [cpp/include/cuvs/neighbors/ivf_pq.hpp:84-90]()

The C++ parameter `conservative_memory_allocation` selects minimum required list allocation when enabled. When disabled, the documented default behavior allocates extra space to reduce memory allocation and data-copy costs during repeated `extend` calls. `add_data_on_build` controls whether `build` populates the index with the dataset or trains the model and leaves the index empty for subsequent extension. [cpp/include/cuvs/neighbors/ivf_pq.hpp:106-123]()

Sources: [cpp/include/cuvs/neighbors/ivf_pq.hpp:106-123]()

## Search Implementation and LUT-Based Search

Search parameters include `n_probes`, the number of clusters to search, and `lut_dtype`, the data type for the lookup table created during search. The API documents low-precision LUT types as reducing shared-memory requirements; available choices listed there include 32-bit float, 16-bit float, and 8-bit unsigned integer. [cpp/include/cuvs/neighbors/ivf_pq.hpp:156-169]()

`select_clusters` computes query-to-center scores with GEMM, then calls `cuvs::selection::select_k` to choose the `n_probes` clusters for each query. For L2 metrics, the implementation uses a transformed score based on center norms and query-center dot products; for inner product and cosine, it uses negative dot products, with cosine queries and centers described as row-normalized. The resulting cluster scores are used to choose lists rather than as the final IVF-PQ distances. [cpp/src/neighbors/ivf_pq/ivf_pq_search.cuh:52-71](), [cpp/src/neighbors/ivf_pq/ivf_pq_search.cuh:80-106](), [cpp/src/neighbors/ivf_pq/ivf_pq_search.cuh:108-167]()

The search implementation includes `ivf_pq_compute_similarity.cuh` and `ivf_pq_fp_8bit.cuh`. The available excerpt does not show their implementations or the list-scanning call site, so details of LUT construction, code-to-LUT accumulation, and final candidate selection cannot be specified from these contents alone. [cpp/src/neighbors/ivf_pq/ivf_pq_search.cuh:8-14]()

**Diagram: Search pipeline and code entities**

```mermaid
graph LR
    Queries["queries"] --> SelectClusters["select_clusters"]
    Centers["cluster_centers"] --> SelectClusters
    SelectClusters --> Probes["clusters_to_probe"]
    Probes --> SearchStage["IVF-PQ search stage"]
    SimilarityHeader["ivf_pq_compute_similarity.cuh"] --> SearchStage
    FP8Header["ivf_pq_fp_8bit.cuh"] --> SearchStage
    SearchStage --> Results["neighbors and distances"]
```

Sources: [cpp/src/neighbors/ivf_pq/ivf_pq_search.cuh:8-14](), [cpp/src/neighbors/ivf_pq/ivf_pq_search.cuh:52-71](), [cpp/src/neighbors/ivf_pq/ivf_pq_search.cuh:80-106](), [cpp/src/neighbors/ivf_pq/ivf_pq_search.cuh:108-167]()

## Serialization and Codepacker Helpers

### Serialization

The C API declares `cuvsIvfPqSerialize` and `cuvsIvfPqDeserialize`, taking a resources handle, filename, and IVF-PQ index. The Python tests exercise the corresponding `ivf_pq.save` and `ivf_pq.load` calls by saving an index to a temporary file and loading it back. The provided contents do not expose the serialized format or identify its exact persisted fields. [python/cuvs/cuvs/neighbors/ivf_pq/ivf_pq.pxd:146-152](), [python/cuvs/cuvs/tests/test_ivf_pq.py:62-67]()

### Codepacker Helpers

The build implementation includes `ivf_pq_codepacking.cuh`, and the Cython declarations expose `cuvsIvfPqIndexUnpackContiguousListData` for unpacking contiguous list data. The implementation details of the codepacker are not included in the provided file excerpts, so its packing algorithm and layout conversion mechanics are not described here. [cpp/src/neighbors/ivf_pq/ivf_pq_build.cuh:8-15](), [python/cuvs/cuvs/neighbors/ivf_pq/ivf_pq.pxd:115-119]()

**Diagram: Serialization and list-data API mapping**

```mermaid
graph LR
    PythonSave["ivf_pq.save"] --> CSerialize["cuvsIvfPqSerialize"]
    PythonLoad["ivf_pq.load"] --> CDeserialize["cuvsIvfPqDeserialize"]
    CSerialize --> File["filename"]
    CDeserialize --> File
    BuildHeader["ivf_pq_build.cuh"] --> CodepackingHeader["ivf_pq_codepacking.cuh"]
    CUnpack["cuvsIvfPqIndexUnpackContiguousListData"] --> ListData["contiguous list data"]
```

Sources: [cpp/src/neighbors/ivf_pq/ivf_pq_build.cuh:8-15](), [python/cuvs/cuvs/neighbors/ivf_pq/ivf_pq.pxd:115-119](), [python/cuvs/cuvs/neighbors/ivf_pq/ivf_pq.pxd:146-152](), [python/cuvs/cuvs/tests/test_ivf_pq.py:62-67]()

## API Reference

### Key C++ Structures

- `cuvs::neighbors::ivf_pq::index_params` configures list count, K-means training, PQ dimensions and bits, codebook generation, rotation, allocation, and whether build adds the dataset. [cpp/include/cuvs/neighbors/ivf_pq.hpp:47-151]()
- `cuvs::neighbors::ivf_pq::search_params` configures the number of probed clusters and search-time LUT settings. [cpp/include/cuvs/neighbors/ivf_pq.hpp:156-169]()
- `codebook_gen` provides `PER_SUBSPACE` and `PER_CLUSTER`; `list_layout` provides `FLAT` and `INTERLEAVED`. [cpp/include/cuvs/neighbors/ivf_pq.hpp:33-45]()

Sources: [cpp/include/cuvs/neighbors/ivf_pq.hpp:33-45](), [cpp/include/cuvs/neighbors/ivf_pq.hpp:47-151](), [cpp/include/cuvs/neighbors/ivf_pq.hpp:156-169]()

### Python and C API Surface

The Cython declarations expose C API operations for building an index, building from precomputed PQ and center data, searching, serializing and deserializing, extending, and transforming data. The declarations also expose accessors for centers, PQ centers, list sizes, rotation data, and list indices. [python/cuvs/cuvs/neighbors/ivf_pq/ivf_pq.pxd:81-163]()

The Python test exercises `IndexParams`, `build`, `SearchParams`, `search`, `extend`, and save/load workflows. It also checks that the index’s center count matches `n_lists`, the PQ-center codebook-size dimension equals `1 << pq_bits`, and list IDs cover the dataset’s input IDs in the tested build. [python/cuvs/cuvs/tests/test_ivf_pq.py:17-38](), [python/cuvs/cuvs/tests/test_ivf_pq.py:45-67](), [python/cuvs/cuvs/tests/test_ivf_pq.py:93-122]()

**Diagram: Natural-language API concepts mapped to code entities**

```mermaid
graph TD
    BuildConfiguration["Build configuration"] --> IndexParams["IndexParams"]
    IndexParams --> CIndexParams["cuvsIvfPqIndexParams"]
    BuildOperation["Build index"] --> PythonBuild["ivf_pq.build"]
    PythonBuild --> CBuild["cuvsIvfPqBuild"]
    SearchConfiguration["Search configuration"] --> SearchParams["SearchParams"]
    SearchParams --> CSearchParams["cuvsIvfPqSearchParams"]
    SearchOperation["Search vectors"] --> PythonSearch["ivf_pq.search"]
    PythonSearch --> CSearch["cuvsIvfPqSearch"]
    ExtendOperation["Add vectors"] --> CExtend["cuvsIvfPqExtend"]
```

Sources: [python/cuvs/cuvs/neighbors/ivf_pq/ivf_pq.pxd:25-60](), [python/cuvs/cuvs/neighbors/ivf_pq/ivf_pq.pxd:125-163](), [python/cuvs/cuvs/tests/test_ivf_pq.py:45-60](), [python/cuvs/cuvs/tests/test_ivf_pq.py:93-106]()

### Key Functions

- `select_clusters` performs coarse query-to-center scoring and selects cluster IDs to probe. [cpp/src/neighbors/ivf_pq/ivf_pq_search.cuh:52-71](), [cpp/src/neighbors/ivf_pq/ivf_pq_search.cuh:141-167]()
- `select_residuals` gathers selected rows, subtracts a center, and applies the rotation matrix to form residuals. [cpp/src/neighbors/ivf_pq/ivf_pq_build.cuh:80-131]()
- `flat_compute_residuals` computes residuals using centers and labels, with a cosine-specific normalization path. [cpp/src/neighbors/ivf_pq/ivf_pq_build.cuh:134-180]()
- `cuvsIvfPqBuild`, `cuvsIvfPqSearch`, `cuvsIvfPqExtend`, `cuvsIvfPqSerialize`, and `cuvsIvfPqDeserialize` are declared in the C API declarations consumed by the Cython layer. [python/cuvs/cuvs/neighbors/ivf_pq/ivf_pq.pxd:125-157]()

Sources: [cpp/src/neighbors/ivf_pq/ivf_pq_build.cuh:80-131](), [cpp/src/neighbors/ivf_pq/ivf_pq_build.cuh:134-180](), [cpp/src/neighbors/ivf_pq/ivf_pq_search.cuh:52-71](), [cpp/src/neighbors/ivf_pq/ivf_pq_search.cuh:141-167](), [python/cuvs/cuvs/neighbors/ivf_pq/ivf_pq.pxd:125-157]()

---

# Page: IVF-Flat, IVF-SQ, IVF-Binary & IVF-RaBitQ

# IVF-Flat, IVF-SQ, IVF-Binary & IVF-RaBitQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/include/cuvs/neighbors/ivf_sq.h](c/include/cuvs/neighbors/ivf_sq.h)
- [c/src/neighbors/ivf_sq.hpp](c/src/neighbors/ivf_sq.hpp)
- [c/src/preprocessing/quantize/binary.cpp](c/src/preprocessing/quantize/binary.cpp)
- [c/tests/neighbors/ann_ivf_sq_c.cu](c/tests/neighbors/ann_ivf_sq_c.cu)
- [c/tests/neighbors/c_api.c](c/tests/neighbors/c_api.c)
- [c/tests/neighbors/run_ivf_sq_c.c](c/tests/neighbors/run_ivf_sq_c.c)
- [cpp/include/cuvs/core/dataset/binary.hpp](cpp/include/cuvs/core/dataset/binary.hpp)
- [cpp/include/cuvs/neighbors/ivf_binary.hpp](cpp/include/cuvs/neighbors/ivf_binary.hpp)
- [cpp/include/cuvs/neighbors/ivf_sq.hpp](cpp/include/cuvs/neighbors/ivf_sq.hpp)
- [cpp/include/cuvs/neighbors/tiered_index.hpp](cpp/include/cuvs/neighbors/tiered_index.hpp)
- [cpp/include/cuvs/preprocessing/quantize/binary.hpp](cpp/include/cuvs/preprocessing/quantize/binary.hpp)
- [cpp/src/neighbors/detail/tiered_index.cuh](cpp/src/neighbors/detail/tiered_index.cuh)
- [cpp/src/neighbors/ivf_binary/ivf_binary.cu](cpp/src/neighbors/ivf_binary/ivf_binary.cu)
- [cpp/src/neighbors/ivf_binary/ivf_binary_build.cuh](cpp/src/neighbors/ivf_binary/ivf_binary_build.cuh)
- [cpp/src/neighbors/ivf_binary_index.cpp](cpp/src/neighbors/ivf_binary_index.cpp)
- [cpp/src/neighbors/ivf_rabitq.cu](cpp/src/neighbors/ivf_rabitq.cu)
- [cpp/src/neighbors/ivf_rabitq/gpu_index/initializer_gpu.cu](cpp/src/neighbors/ivf_rabitq/gpu_index/initializer_gpu.cu)
- [cpp/src/neighbors/ivf_rabitq/gpu_index/initializer_gpu.cuh](cpp/src/neighbors/ivf_rabitq/gpu_index/initializer_gpu.cuh)
- [cpp/src/neighbors/ivf_rabitq/gpu_index/ivf_gpu.cu](cpp/src/neighbors/ivf_rabitq/gpu_index/ivf_gpu.cu)
- [cpp/src/neighbors/ivf_rabitq/gpu_index/ivf_gpu.cuh](cpp/src/neighbors/ivf_rabitq/gpu_index/ivf_gpu.cuh)
- [cpp/src/neighbors/ivf_rabitq/gpu_index/quantizer_gpu.cu](cpp/src/neighbors/ivf_rabitq/gpu_index/quantizer_gpu.cu)
- [cpp/src/neighbors/ivf_rabitq/gpu_index/quantizer_gpu.cuh](cpp/src/neighbors/ivf_rabitq/gpu_index/quantizer_gpu.cuh)
- [cpp/src/neighbors/ivf_rabitq/gpu_index/rotator_gpu.cu](cpp/src/neighbors/ivf_rabitq/gpu_index/rotator_gpu.cu)
- [cpp/src/neighbors/ivf_rabitq/gpu_index/rotator_gpu.cuh](cpp/src/neighbors/ivf_rabitq/gpu_index/rotator_gpu.cuh)
- [cpp/src/neighbors/ivf_rabitq/gpu_index/searcher_gpu.cu](cpp/src/neighbors/ivf_rabitq/gpu_index/searcher_gpu.cu)
- [cpp/src/neighbors/ivf_rabitq/gpu_index/searcher_gpu.cuh](cpp/src/neighbors/ivf_rabitq/gpu_index/searcher_gpu.cuh)
- [cpp/src/neighbors/ivf_rabitq/gpu_index/searcher_gpu_quantize_query.cu](cpp/src/neighbors/ivf_rabitq/gpu_index/searcher_gpu_quantize_query.cu)
- [cpp/src/neighbors/ivf_rabitq/utils/reductions.cuh](cpp/src/neighbors/ivf_rabitq/utils/reductions.cuh)
- [cpp/src/neighbors/ivf_sq/ivf_sq_build.cuh](cpp/src/neighbors/ivf_sq/ivf_sq_build.cuh)
- [cpp/src/neighbors/ivf_sq/ivf_sq_serialize.cuh](cpp/src/neighbors/ivf_sq/ivf_sq_serialize.cuh)
- [cpp/src/neighbors/tiered_index.cu](cpp/src/neighbors/tiered_index.cu)
- [cpp/tests/neighbors/ann_brute_force.cuh](cpp/tests/neighbors/ann_brute_force.cuh)
- [cpp/tests/neighbors/ann_ivf_binary.cu](cpp/tests/neighbors/ann_ivf_binary.cu)
- [cpp/tests/neighbors/ann_ivf_flat.cuh](cpp/tests/neighbors/ann_ivf_flat.cuh)
- [cpp/tests/neighbors/ann_ivf_flat/test_float_int64_t.cu](cpp/tests/neighbors/ann_ivf_flat/test_float_int64_t.cu)
- [cpp/tests/neighbors/ann_ivf_rabitq.cuh](cpp/tests/neighbors/ann_ivf_rabitq.cuh)
- [cpp/tests/neighbors/ann_ivf_rabitq/test_exact_match.cu](cpp/tests/neighbors/ann_ivf_rabitq/test_exact_match.cu)
- [cpp/tests/neighbors/ann_ivf_rabitq/test_float_int64_t.cu](cpp/tests/neighbors/ann_ivf_rabitq/test_float_int64_t.cu)
- [cpp/tests/neighbors/ann_ivf_sq.cuh](cpp/tests/neighbors/ann_ivf_sq.cuh)
- [cpp/tests/neighbors/ann_ivf_sq/test_float_int64_t.cu](cpp/tests/neighbors/ann_ivf_sq/test_float_int64_t.cu)
- [cpp/tests/neighbors/hnsw.cu](cpp/tests/neighbors/hnsw.cu)
- [cpp/tests/neighbors/tiered_index.cu](cpp/tests/neighbors/tiered_index.cu)
- [cpp/tests/preprocessing/binary_quantization.cu](cpp/tests/preprocessing/binary_quantization.cu)
- [fern/pages/c_api/c-api-neighbors-ivf-sq.md](fern/pages/c_api/c-api-neighbors-ivf-sq.md)
- [fern/pages/cpp_api/cpp-api-core-dataset-binary.md](fern/pages/cpp_api/cpp-api-core-dataset-binary.md)
- [fern/pages/cpp_api/cpp-api-neighbors-ivf-binary.md](fern/pages/cpp_api/cpp-api-neighbors-ivf-binary.md)
- [fern/pages/cpp_api/cpp-api-neighbors-ivf-sq.md](fern/pages/cpp_api/cpp-api-neighbors-ivf-sq.md)

</details>



## Purpose and scope

This page covers four cuVS inverted-file variants: IVF-Flat, IVF-SQ, IVF-Binary, and IVF-RaBitQ. It describes the APIs and implementation details supported by the available source excerpts, including IVF-SQ’s scalar codes, binary quantization utilities, IVF-RaBitQ’s GPU data path, and the IVF-Flat and IVF-RaBitQ build/search patterns exercised by tests. [cpp/include/cuvs/neighbors/ivf_sq.hpp:138-180](), [cpp/include/cuvs/preprocessing/quantize/binary.hpp:27-47](), [cpp/src/neighbors/ivf_rabitq/gpu_index/ivf_gpu.cu:42-80](), [cpp/tests/neighbors/ann_ivf_flat.cuh:68-150](), [cpp/tests/neighbors/ann_ivf_rabitq.cuh:126-180]()

Sources: [cpp/include/cuvs/neighbors/ivf_sq.hpp:138-180](), [cpp/include/cuvs/preprocessing/quantize/binary.hpp:27-47](), [cpp/src/neighbors/ivf_rabitq/gpu_index/ivf_gpu.cu:42-80](), [cpp/tests/neighbors/ann_ivf_flat.cuh:68-150](), [cpp/tests/neighbors/ann_ivf_rabitq.cuh:126-180]()

---

## IVF-Flat: Exact Inverted File

IVF-Flat exposes `index_params` and `search_params`; the test harness sets the list count, distance metric, adaptive-center option, and probe count before building. It builds from device or host matrix views, and exercises `extend` both with implicit IDs and with supplied vector indices. [cpp/tests/neighbors/ann_ivf_flat.cuh:108-150](), [cpp/tests/neighbors/ann_ivf_flat.cuh:151-163]()

### Build and extension

The test path compares IVF-Flat results against `naive_knn`, then builds an index and extends it in two portions. Its parameters include `n_lists`, `metric`, `adaptive_centers`, `n_probes`, `add_data_on_build`, `kmeans_trainset_fraction`, and `metric_arg`. [cpp/tests/neighbors/ann_ivf_flat.cuh:82-120]()

The tests also cover host-resident input, adaptive centers, and a host-batch scenario that uses pinned memory and a CUDA stream pool. [cpp/tests/neighbors/ann_ivf_flat.cuh:123-163](), [cpp/tests/neighbors/ann_ivf_flat/test_float_int64_t.cu:36-82]()

### Search and validation

The test harness computes a reference with `naive_knn`, runs IVF-Flat search with the configured `n_probes`, and uses `n_probes / n_lists` as a minimum-recall lower-bound estimate in the test. [cpp/tests/neighbors/ann_ivf_flat.cuh:82-105]()

The available test excerpt also exercises stream-based serialization and deserialization, then checks that the loaded index retains its size, dimension, and list count. [cpp/tests/neighbors/ann_ivf_flat/test_float_int64_t.cu:85-104]()

Sources: [cpp/tests/neighbors/ann_ivf_flat.cuh:68-163](), [cpp/tests/neighbors/ann_ivf_flat/test_float_int64_t.cu:36-104]()

---

## IVF-SQ: Scalar Quantized Inverted File

IVF-SQ assigns each database vector to a nearest cluster center and stores scalar-quantized residuals in inverted lists. The current implementation specifies 8-bit `uint8_t` codes, one per dimension. For each component, the code is computed from the vector-minus-centroid residual, learned minimum, and step size; reconstruction adds the centroid, minimum, and scaled code. [cpp/include/cuvs/neighbors/ivf_sq.hpp:138-166]()

### Parameters and list representation

`ivf_sq::index_params` defines the list count, K-Means iteration count, maximum training points per cluster, memory-allocation policy, and whether build also adds the dataset to the index. `search_params::n_probes` controls how many clusters are searched. [cpp/include/cuvs/neighbors/ivf_sq.hpp:29-61](), [cpp/include/cuvs/neighbors/ivf_sq.hpp:69-79]()

The list storage specification enforces `CodeT = uint8_t`. It pads the dimension to a multiple of `kVecLen` (16), rounds row counts to `kIndexGroupSize` (32), and chooses a maximum alignment based on `conservative_memory_allocation`. [cpp/include/cuvs/neighbors/ivf_sq.hpp:27-27](), [cpp/include/cuvs/neighbors/ivf_sq.hpp:90-126]()

### C API surface

The C API exposes `cuvsIvfSqIndexParams`, `cuvsIvfSqSearchParams`, and an opaque-style `cuvsIvfSqIndex` carrying an address and active `DLDataType`. Its documented build inputs include CUDA, CUDA-host, CUDA-managed, and CPU devices, with float16 or float32 data. [c/include/cuvs/neighbors/ivf_sq.h:29-64](), [c/include/cuvs/neighbors/ivf_sq.h:93-98](), [c/include/cuvs/neighbors/ivf_sq.h:123-132](), [c/include/cuvs/neighbors/ivf_sq.h:175-181]()

Sources: [cpp/include/cuvs/neighbors/ivf_sq.hpp:27-79](), [cpp/include/cuvs/neighbors/ivf_sq.hpp:90-180](), [c/include/cuvs/neighbors/ivf_sq.h:29-64](), [c/include/cuvs/neighbors/ivf_sq.h:93-98](), [c/include/cuvs/neighbors/ivf_sq.h:123-181]()

---

## IVF-Binary: Binary-Coded Inverted File Variant

The supplied source excerpts show the binary quantization utilities and their tests, but do not include the IVF-Binary index’s implementation or public API definitions. The binary quantizer supports `zero`, `mean`, and `sampling_median` threshold methods; the latter two calculate thresholds separately per dimension. The parameter object also includes a sampling ratio. [cpp/include/cuvs/preprocessing/quantize/binary.hpp:27-47]()

A quantizer can represent either a dimension-only zero-threshold quantizer or a vector of per-dimension thresholds. The transform contract sets a bit when the input component exceeds its corresponding threshold. [cpp/include/cuvs/preprocessing/quantize/binary.hpp:49-57](), [cpp/include/cuvs/preprocessing/quantize/binary.hpp:119-127]()

Tests exercise host and device training and transforms, store output as `uint8_t`, and size the packed output dimension as the input dimension rounded up by eight. These tests validate the quantization utility; they do not, in the provided excerpt, establish IVF-Binary index build, search, filtering, or serialization behavior. [cpp/tests/preprocessing/binary_quantization.cu:51-91]()

Sources: [cpp/include/cuvs/preprocessing/quantize/binary.hpp:27-57](), [cpp/include/cuvs/preprocessing/quantize/binary.hpp:119-127](), [cpp/tests/preprocessing/binary_quantization.cu:51-91]()

---

## IVF-RaBitQ: GPU Inverted-File Index

The GPU implementation’s `IVFGPU` constructor records the vector count, dimension, centroid count, and padded dimension; it rounds the dimension up to 64 and creates a `DataQuantizerGPU` and `RotatorGPU`. `AllocateDeviceMemory` allocates device arrays for short data, long codes, extra factors, IDs, cluster metadata, and the initializer. [cpp/src/neighbors/ivf_rabitq/gpu_index/ivf_gpu.cu:42-80]()

The GPU quantizer’s transformation path includes a fused kernel that subtracts a rotated centroid from rotated data, computes the residual norm, normalizes the residual, and binarizes its components. [cpp/src/neighbors/ivf_rabitq/gpu_index/quantizer_gpu.cu:98-116](), [cpp/src/neighbors/ivf_rabitq/gpu_index/quantizer_gpu.cu:129-164]()

### Build, input location, and streaming

The test harness calls `ivf_rabitq::build` with either a device matrix view or a host matrix view. It also tests forced streaming construction by setting `force_streaming` and a `streaming_batch_size` before building from host input. [cpp/tests/neighbors/ann_ivf_rabitq.cuh:126-144](), [cpp/tests/neighbors/ann_ivf_rabitq.cuh:166-180]()

The parameterized tests vary dimensions, probe count, `k`, bits per dimension, and search mode. They include `LUT16`, `LUT32`, `QUANT4`, and `QUANT8` search modes. [cpp/tests/neighbors/ann_ivf_rabitq.cuh:30-40](), [cpp/tests/neighbors/ann_ivf_rabitq.cuh:56-68](), [cpp/tests/neighbors/ann_ivf_rabitq/test_float_int64_t.cu:10-19]()

### GPU storage and quantization

`IVFGPU::AllocateDeviceMemory` allocates separate arrays for short data and its factors, long codes, extra factors, and IDs, plus per-cluster metadata. Host staging arrays are also provided for the short data, long codes, extra factors, and IDs. [cpp/src/neighbors/ivf_rabitq/gpu_index/ivf_gpu.cu:57-98]()

The GPU query quantization code has an `exrabitq_quantize_query` kernel that normalizes a row, quantizes it to signed 8-bit codes, and produces a `delta` factor. The kernel uses block reduction to combine per-thread factors. [cpp/src/neighbors/ivf_rabitq/gpu_index/searcher_gpu_quantize_query.cu:33-51](), [cpp/src/neighbors/ivf_rabitq/gpu_index/searcher_gpu_quantize_query.cu:67-133]()

Sources: [cpp/src/neighbors/ivf_rabitq/gpu_index/ivf_gpu.cu:42-98](), [cpp/src/neighbors/ivf_rabitq/gpu_index/quantizer_gpu.cu:98-164](), [cpp/src/neighbors/ivf_rabitq/gpu_index/searcher_gpu_quantize_query.cu:33-51](), [cpp/src/neighbors/ivf_rabitq/gpu_index/searcher_gpu_quantize_query.cu:67-133](), [cpp/tests/neighbors/ann_ivf_rabitq.cuh:126-180](), [cpp/tests/neighbors/ann_ivf_rabitq/test_float_int64_t.cu:10-19]()

---

## System Architecture & Data Flow

The diagrams connect the variant names used by callers and tests to code entities visible in the provided source excerpts. [cpp/tests/neighbors/ann_ivf_flat.cuh:108-150](), [cpp/tests/neighbors/ann_ivf_rabitq.cuh:126-180](), [cpp/include/cuvs/neighbors/ivf_sq.hpp:171-189](), [cpp/src/neighbors/ivf_rabitq/gpu_index/ivf_gpu.cu:42-80]()

### Variant APIs to implementation entities

Diagram: IVF variant entry points and code entities

```mermaid
graph TD
    subgraph "IVF-Flat test path"
        "ivf_flat::build" --> "ivf_flat::index"
        "ivf_flat::extend" --> "index_2"
        "ivf_flat::search_params" --> "n_probes"
    end

    subgraph "IVF-SQ API entities"
        "ivf_sq::index_params" --> "ivf_sq::index<uint8_t>"
        "ivf_sq::search_params" --> "n_probes"
        "list_spec" --> "ivf::list"
    end

    subgraph "IVF-RaBitQ GPU entities"
        "ivf_rabitq::build" --> "IVFGPU"
        "IVFGPU" --> "DataQuantizerGPU"
        "IVFGPU" --> "RotatorGPU"
        "IVFGPU" --> "GPUClusterMeta"
    end
```

Sources: [cpp/tests/neighbors/ann_ivf_flat.cuh:108-150](), [cpp/include/cuvs/neighbors/ivf_sq.hpp:90-126](), [cpp/include/cuvs/neighbors/ivf_sq.hpp:171-189](), [cpp/tests/neighbors/ann_ivf_rabitq.cuh:126-144](), [cpp/src/neighbors/ivf_rabitq/gpu_index/ivf_gpu.cu:42-80]()

### Quantization concepts to code entities

Diagram: Quantization path entities

```mermaid
graph LR
    subgraph "IVF-SQ"
        "vector_component" --> "centroid_component"
        "centroid_component" --> "residual"
        "residual" --> "sq_vmin"
        "sq_vmin" --> "sq_delta"
        "sq_delta" --> "uint8_t_code"
        "list_spec" --> "ivf::list"
    end

    subgraph "Binary quantization utility"
        "binary::params" --> "binary::train"
        "binary::train" --> "binary::quantizer"
        "binary::quantizer" --> "binary::transform"
        "binary::transform" --> "uint8_t_output"
    end

    subgraph "IVF-RaBitQ GPU"
        "RotatorGPU" --> "data_transformation_batch_opt"
        "subtract_normalize_binarize_Kernel" --> "d_bin_XP"
        "rabitq_codes_and_factors_fused" --> "short_data"
        "exrabitq_codes_and_factors_fused" --> "long_code"
    end
```

Sources: [cpp/include/cuvs/neighbors/ivf_sq.hpp:140-155](), [cpp/include/cuvs/neighbors/ivf_sq.hpp:90-126](), [cpp/include/cuvs/preprocessing/quantize/binary.hpp:32-47](), [cpp/include/cuvs/preprocessing/quantize/binary.hpp:119-127](), [cpp/tests/preprocessing/binary_quantization.cu:62-84](), [cpp/src/neighbors/ivf_rabitq/gpu_index/quantizer_gpu.cu:38-96](), [cpp/src/neighbors/ivf_rabitq/gpu_index/quantizer_gpu.cu:98-164]()

---

## Implementation Details

### IVF-SQ list alignment

IVF-SQ’s `list_spec` pads each list’s row count to a multiple of 32 and its dimension to a multiple of 16. The code type is restricted to `uint8_t`; the maximum list alignment is either 32 or 1024 depending on the conservative allocation setting. [cpp/include/cuvs/neighbors/ivf_sq.hpp:27-27](), [cpp/include/cuvs/neighbors/ivf_sq.hpp:90-126]()

Diagram: IVF-SQ list extents

```mermaid
graph LR
    "n_rows" --> "round_up_to_32"
    "dim" --> "round_up_to_16"
    "round_up_to_32" --> "list_extents"
    "round_up_to_16" --> "list_extents"
    "uint8_t_CodeT" --> "list_data"
    "list_spec" --> "list_data"
```

Sources: [cpp/include/cuvs/neighbors/ivf_sq.hpp:90-126]()

### Binary quantizer representation

The owning `quantizer` stores either a dimension value, which denotes the zero quantizer, or a vector of thresholds. Its `view()` methods expose mutable or const non-owning views. [cpp/include/cuvs/preprocessing/quantize/binary.hpp:49-117](), [cpp/include/cuvs/preprocessing/quantize/binary.hpp:134-185]()

Sources: [cpp/include/cuvs/preprocessing/quantize/binary.hpp:49-117](), [cpp/include/cuvs/preprocessing/quantize/binary.hpp:134-185]()

### IVF-RaBitQ residual transformation and reductions

The fused residual kernel uses one CUDA block per row. It subtracts the rotated centroid, stores residuals, computes the L2 norm with a block reduction, then normalizes and binarizes each component. [cpp/src/neighbors/ivf_rabitq/gpu_index/quantizer_gpu.cu:108-164]()

`warpReduceSum` performs a warp-level sum using shuffle instructions. `FloatSumN<N>` provides component-wise sums that can be reduced together with CUB block reduction. [cpp/src/neighbors/ivf_rabitq/utils/reductions.cuh:14-41]()

Sources: [cpp/src/neighbors/ivf_rabitq/gpu_index/quantizer_gpu.cu:108-164](), [cpp/src/neighbors/ivf_rabitq/utils/reductions.cuh:14-41]()

---

## Search, Filtering, and Serialization

The available IVF-Flat test excerpt demonstrates construction, extension, and comparison against `naive_knn`; its later test code is not included here, so this page does not specify filter behavior. [cpp/tests/neighbors/ann_ivf_flat.cuh:82-150]()

For IVF-SQ, the supplied public C++ header defines `n_probes` as the number of clusters to search. The provided excerpt does not show IVF-SQ search implementation or filtering behavior. [cpp/include/cuvs/neighbors/ivf_sq.hpp:69-79]()

For IVF-RaBitQ, tests exercise build followed by serialize/deserialize and search, including device and host input paths. The GPU index loader reads the header fields, validates dimensions, bit configuration, centroid count, and a multiplication-overflow condition, then allocates device memory and loads centroids and stored arrays. [cpp/tests/neighbors/ann_ivf_rabitq.cuh:146-164](), [cpp/src/neighbors/ivf_rabitq/gpu_index/ivf_gpu.cu:100-170]()

Sources: [cpp/tests/neighbors/ann_ivf_flat.cuh:82-150](), [cpp/include/cuvs/neighbors/ivf_sq.hpp:69-79](), [cpp/tests/neighbors/ann_ivf_rabitq.cuh:146-164](), [cpp/src/neighbors/ivf_rabitq/gpu_index/ivf_gpu.cu:100-170]()

---

## Summary Table

| Variant | Representation and configuration | Evidence in provided excerpts |
|---|---|---|
| IVF-Flat | Test path builds an index from host or device data and supports extension with optional vector IDs. | [cpp/tests/neighbors/ann_ivf_flat.cuh:108-163]() |
| IVF-SQ | One `uint8_t` scalar code per dimension; residual components use learned minimums and step sizes. | [cpp/include/cuvs/neighbors/ivf_sq.hpp:138-166]() |
| IVF-Binary | Binary quantizer utilities support zero, mean, and sampling-median threshold methods; output tests use `uint8_t`. | [cpp/include/cuvs/preprocessing/quantize/binary.hpp:32-47](), [cpp/tests/preprocessing/binary_quantization.cu:59-91]() |
| IVF-RaBitQ | GPU implementation allocates short-data, long-code, factor, ID, and cluster-metadata arrays; tests cover several search modes. | [cpp/src/neighbors/ivf_rabitq/gpu_index/ivf_gpu.cu:57-80](), [cpp/tests/neighbors/ann_ivf_rabitq.cuh:30-40]() |

Sources: [cpp/tests/neighbors/ann_ivf_flat.cuh:108-163](), [cpp/include/cuvs/neighbors/ivf_sq.hpp:138-166](), [cpp/include/cuvs/preprocessing/quantize/binary.hpp:32-47](), [cpp/tests/preprocessing/binary_quantization.cu:59-91](), [cpp/src/neighbors/ivf_rabitq/gpu_index/ivf_gpu.cu:57-80](), [cpp/tests/neighbors/ann_ivf_rabitq.cuh:30-40]()

---

# Page: HNSW: Hierarchical Navigable Small Worlds

# HNSW: Hierarchical Navigable Small Worlds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/include/cuvs/neighbors/hnsw.h](c/include/cuvs/neighbors/hnsw.h)
- [c/src/neighbors/hnsw.cpp](c/src/neighbors/hnsw.cpp)
- [c/tests/neighbors/ann_cagra_c.cu](c/tests/neighbors/ann_cagra_c.cu)
- [c/tests/neighbors/ann_hnsw_c.cu](c/tests/neighbors/ann_hnsw_c.cu)
- [cpp/bench/ann/src/cuvs/cuvs_cagra_hnswlib.cu](cpp/bench/ann/src/cuvs/cuvs_cagra_hnswlib.cu)
- [cpp/bench/ann/src/cuvs/cuvs_cagra_hnswlib_wrapper.h](cpp/bench/ann/src/cuvs/cuvs_cagra_hnswlib_wrapper.h)
- [cpp/include/cuvs/neighbors/hnsw.hpp](cpp/include/cuvs/neighbors/hnsw.hpp)
- [cpp/src/cluster/kmeans_balanced_build_clusters_impl.cuh](cpp/src/cluster/kmeans_balanced_build_clusters_impl.cuh)
- [cpp/src/neighbors/detail/cagra/cagra_serialize.cuh](cpp/src/neighbors/detail/cagra/cagra_serialize.cuh)
- [cpp/src/neighbors/detail/hnsw.hpp](cpp/src/neighbors/detail/hnsw.hpp)
- [cpp/src/neighbors/hnsw.cpp](cpp/src/neighbors/hnsw.cpp)
- [cpp/tests/neighbors/ann_hnsw_ace.cuh](cpp/tests/neighbors/ann_hnsw_ace.cuh)
- [cpp/tests/neighbors/ann_hnsw_ace/test_float_uint32_t.cu](cpp/tests/neighbors/ann_hnsw_ace/test_float_uint32_t.cu)
- [cpp/tests/neighbors/ann_hnsw_ace/test_half_uint32_t.cu](cpp/tests/neighbors/ann_hnsw_ace/test_half_uint32_t.cu)
- [cpp/tests/neighbors/ann_hnsw_ace/test_int8_t_uint32_t.cu](cpp/tests/neighbors/ann_hnsw_ace/test_int8_t_uint32_t.cu)
- [cpp/tests/neighbors/ann_hnsw_ace/test_uint8_t_uint32_t.cu](cpp/tests/neighbors/ann_hnsw_ace/test_uint8_t_uint32_t.cu)
- [cpp/tests/neighbors/ann_ivf_pq.cuh](cpp/tests/neighbors/ann_ivf_pq.cuh)
- [java/cuvs-java/src/main/java/com/nvidia/cuvs/HnswIndexParams.java](java/cuvs-java/src/main/java/com/nvidia/cuvs/HnswIndexParams.java)
- [python/cuvs/cuvs/neighbors/hnsw/hnsw.pxd](python/cuvs/cuvs/neighbors/hnsw/hnsw.pxd)
- [python/cuvs/cuvs/neighbors/hnsw/hnsw.pyx](python/cuvs/cuvs/neighbors/hnsw/hnsw.pyx)
- [python/cuvs/cuvs/tests/test_cagra_ace.py](python/cuvs/cuvs/tests/test_cagra_ace.py)
- [python/cuvs/cuvs/tests/test_hnsw.py](python/cuvs/cuvs/tests/test_hnsw.py)

</details>



## Purpose and scope

cuVS exposes HNSW through an `hnswlib`-based index wrapper, with CPU search and GPU-assisted construction options. This page covers HNSW configuration, direct and CAGRA-derived builds, ACE parameters, search and serialization usage, and the Python and C interfaces evidenced by the supplied files. [cpp/include/cuvs/neighbors/hnsw.hpp:23-28]()[cpp/src/neighbors/detail/hnsw.hpp:27-28]()[cpp/src/neighbors/hnsw.cpp:29-41]()

Sources: [cpp/include/cuvs/neighbors/hnsw.hpp:23-28](), [cpp/src/neighbors/detail/hnsw.hpp:27-28](), [cpp/src/neighbors/hnsw.cpp:29-41]()

## Overview and Integration

The public C++ API is in `cuvs::neighbors::hnsw`; its implementation includes `hnswlib` and defines `cuvs::neighbors::hnsw::detail::index_impl`. [cpp/include/cuvs/neighbors/hnsw.hpp:23-25]()[cpp/src/neighbors/detail/hnsw.hpp:27-28]()[cpp/src/neighbors/detail/hnsw.hpp:216-223]()

The implementation provides both `build` and `from_cagra` entry points. The public API describes `HnswHierarchy::NONE` as a base-layer-only index, while `CPU` and `GPU` construct a full hierarchy. [cpp/include/cuvs/neighbors/hnsw.hpp:35-42]()[cpp/src/neighbors/hnsw.cpp:29-53]()

### System Architecture and Data Flow

**HNSW build and search: natural-language workflow mapped to code entities**

```mermaid
flowchart LR
    Dataset["Host dataset"] --> Build["cuvs::neighbors::hnsw::build"]
    Params["cuvs::neighbors::hnsw::index_params"] --> Build
    Build --> Impl["detail::build"]
    Impl --> Index["cuvs::neighbors::hnsw::index"]
    Queries["Host queries"] --> Search["cuvs::neighbors::hnsw::search"]
    SearchParams["cuvs::neighbors::hnsw::search_params"] --> Search
    Index --> Search
    Search --> Results["Host neighbors and distances"]
```

Sources: [cpp/src/neighbors/hnsw.cpp:29-41](), [cpp/src/neighbors/hnsw.cpp:129-145](), [cpp/include/cuvs/neighbors/hnsw.hpp:158-180]()

**CAGRA graph conversion: natural-language workflow mapped to code entities**

```mermaid
flowchart LR
    Dataset["Dataset"] --> CagraBuild["cuvs::neighbors::cagra::build"]
    CagraBuild --> CagraIndex["cuvs::neighbors::cagra::index"]
    CagraIndex --> FromCagra["cuvs::neighbors::hnsw::from_cagra"]
    HnswParams["cuvs::neighbors::hnsw::index_params"] --> FromCagra
    FromCagra --> DetailConversion["cuvs::neighbors::hnsw::detail::from_cagra"]
    DetailConversion --> HnswIndex["cuvs::neighbors::hnsw::index"]
    HnswIndex --> CpuSearch["cuvs::neighbors::hnsw::search"]
```

Sources: [cpp/include/cuvs/neighbors/hnsw.hpp:115-140](), [cpp/src/neighbors/hnsw.cpp:45-110](), [cpp/src/neighbors/hnsw.cpp:129-145]()

## HNSW Index and Parameters

The C++ translation unit explicitly instantiates HNSW `build`, `from_cagra`, `extend`, and `search` for `float`, `half`, `uint8_t`, and `int8_t`. [cpp/src/neighbors/hnsw.cpp:29-41]()[cpp/src/neighbors/hnsw.cpp:45-110]()[cpp/src/neighbors/hnsw.cpp:113-145]()

### Hierarchy Types

`HnswHierarchy` selects the upper-layer construction mode when converting from CAGRA: `NONE` creates a base-layer-only index, `CPU` constructs a full hierarchy on CPU, and `GPU` constructs a full hierarchy on GPU. [cpp/include/cuvs/neighbors/hnsw.hpp:35-42]()

| Option | Meaning |
|---|---|
| `HnswHierarchy::NONE` | Base-layer-only index. [cpp/include/cuvs/neighbors/hnsw.hpp:35-42]() |
| `HnswHierarchy::CPU` | Full hierarchy constructed on CPU. [cpp/include/cuvs/neighbors/hnsw.hpp:35-42]() |
| `HnswHierarchy::GPU` | Full hierarchy constructed on GPU. [cpp/include/cuvs/neighbors/hnsw.hpp:35-42]() |

### Configuration Classes

`hnsw::index_params` extends the common `index_params` and configures hierarchy, output format, construction candidate-list size, host thread count, link parameter `M`, and optional ACE graph-build parameters. The defaults shown in the public header are `GPU`, `HNSWLIB`, `ef_construction = 200`, `num_threads = 0`, and `M = 32`. [cpp/include/cuvs/neighbors/hnsw.hpp:64-83]()

`num_threads = 0` lets the implementation determine the maximum available host-thread count. Even for GPU hierarchy construction, the API notes that index initialization and some other work use CPU threads. [cpp/include/cuvs/neighbors/hnsw.hpp:72-79]()

The public API defines `HnswOutputFormat::HNSWLIB` and `HnswOutputFormat::GRAPH_ONLY`. Graph-only output requires GPU hierarchy construction and disk-backed ACE; its documented load path uses the two-filename `deserialize` overload to read vectors from a separate local dataset. [cpp/include/cuvs/neighbors/hnsw.hpp:44-55]()

Sources: [cpp/include/cuvs/neighbors/hnsw.hpp:35-83]()

## CAGRA-to-HNSW Conversion

`hnsw::from_cagra` accepts CAGRA index variants backed by device or host storage, in padded or standard form. The implementation provides these overloads for the four explicitly instantiated element types. [cpp/src/neighbors/hnsw.cpp:45-110]()

The public API documents a workflow in which a CAGRA index is built first and then passed with HNSW parameters to `hnsw::from_cagra`. It also cautions that a converted index and a reference HNSW index can have different recall and QPS at the same `ef`, although their recall–QPS curves should be similar. [cpp/include/cuvs/neighbors/hnsw.hpp:115-140]()

`to_cagra_params` maps an HNSW-oriented configuration to CAGRA parameters using `cagra::index_params::from_hnsw_params` and the `SAME_GRAPH_FOOTPRINT` heuristic. The public declaration is marked deprecated in favor of `cagra::index_params::from_hnsw_params` directly. [cpp/include/cuvs/neighbors/hnsw.hpp:115-147]()[cpp/src/neighbors/hnsw.cpp:16-27]()

**CAGRA conversion call path**

```mermaid
sequenceDiagram
    participant Caller as "Caller"
    participant Cagra as "cuvs::neighbors::cagra::build"
    participant From as "cuvs::neighbors::hnsw::from_cagra"
    participant Detail as "detail::from_cagra"
    Caller->>Cagra: "Build CAGRA index"
    Cagra-->>Caller: "CAGRA index"
    Caller->>From: "Pass index and hnsw::index_params"
    From->>Detail: "Dispatch conversion"
    Detail-->>From: "Construct HNSW index"
    From-->>Caller: "unique_ptr<hnsw::index<T>>"
```

Sources: [cpp/include/cuvs/neighbors/hnsw.hpp:115-140](), [cpp/src/neighbors/hnsw.cpp:45-110]()

## ACE-based HNSW Build & Out-of-Core Workspaces

HNSW parameters can carry `graph_build_params::ace_params` for GPU-accelerated graph building. The API describes ACE as supporting datasets too large to fit in GPU memory; ACE parameters configure partition count, disk use, and build directory. [cpp/include/cuvs/neighbors/hnsw.hpp:85-112]()

The optional `npartitions` value controls partitioning; Python documents `0` as automatic selection based on available host and GPU memory. Python’s `AceParams` also exposes `max_host_memory_gb` and `max_gpu_memory_gb`, both defaulting to `0` to use available memory. [python/cuvs/cuvs/neighbors/hnsw/hnsw.pyx:31-70]()

For disk-backed ACE, `build_dir` may already exist, but ACE’s named CAGRA artifacts and the selected HNSW output must not already exist. Concurrent builds should use distinct directories. HNSW output is published only after serialization completes, but the full build is not transactional: if conversion fails after CAGRA succeeds, completed CAGRA artifacts remain. [cpp/include/cuvs/neighbors/hnsw.hpp:105-110]()

Python’s `IndexParams` documents hierarchy values `"none"`, `"cpu"`, and `"gpu"`, plus `ef_construction`, `num_threads`, `M`, metric, and optional ACE parameters. Its constructor maps those hierarchy strings to the C enum values and rejects other strings. [python/cuvs/cuvs/neighbors/hnsw/hnsw.pyx:120-176]()

**ACE configuration and HNSW build flow**

```mermaid
flowchart TD
    AceParams["hnsw::graph_build_params::ace_params"] --> Build["hnsw::build"]
    IndexParams["hnsw::index_params"]
    IndexParams --> Build
    Dataset["Host dataset"] --> Build
    Build --> CagraArtifacts["ACE / CAGRA build artifacts"]
    CagraArtifacts --> HnswOutput["HNSW output artifact"]
    HnswOutput --> Publish["Publish after serialization succeeds"]
```

Sources: [cpp/include/cuvs/neighbors/hnsw.hpp:85-112](), [cpp/src/neighbors/hnsw.cpp:29-41]()

## Serialization and Search API

The C++ implementation exposes `search` with host matrix views for queries, `uint64_t` neighbor IDs, and `float` distances; the wrapper dispatches to `detail::search`. [cpp/src/neighbors/hnsw.cpp:129-145]()

The C API test demonstrates the CPU workflow: serialize a host-resident CAGRA index to an HNSWLIB artifact, deserialize it with `HnswHierarchy::NONE`, then call `cuvsHnswSearch` with host DLPack tensors for queries and outputs. [c/tests/neighbors/ann_hnsw_c.cu:69-71]()[c/tests/neighbors/ann_hnsw_c.cu:112-129]()

The HNSW implementation defines `exclusive_hnsw_temp_file` to create a sibling temporary path with `mkstemp` and publish it with `link(2)` after writing. `exclusive_hnsw_output_file` wraps that helper with a `kvikio_ofstream`; its `publish` closes and checks the stream before publishing the temporary file. [cpp/src/neighbors/detail/hnsw.hpp:62-114]()[cpp/src/neighbors/detail/hnsw.hpp:116-142]()

Sources: [cpp/src/neighbors/hnsw.cpp:129-145](), [cpp/src/neighbors/detail/hnsw.hpp:62-142](), [c/tests/neighbors/ann_hnsw_c.cu:69-71](), [c/tests/neighbors/ann_hnsw_c.cu:112-129]()

## Language Bindings

### Python (Cython)

The Cython module defines `AceParams` and `IndexParams`. `AceParams` creates and destroys the C ACE parameter object and forwards partition, directory, disk, and memory-limit settings. `IndexParams` similarly owns a C HNSW parameter object and maps Python configuration to the native fields. [python/cuvs/cuvs/neighbors/hnsw/hnsw.pyx:31-95]()[python/cuvs/cuvs/neighbors/hnsw/hnsw.pyx:120-176]()

The Python tests exercise both HNSW build paths: CAGRA construction followed by `hnsw.from_cagra`, and direct `hnsw.build`. They also search the resulting index and compare returned neighbors against a scikit-learn reference. [python/cuvs/cuvs/tests/test_hnsw.py:14-69]()[python/cuvs/cuvs/tests/test_hnsw.py:94-115]()

The ACE test exercises disk-based CAGRA construction, conversion via `hnsw.from_cagra`, loading the serialized HNSW index, and CPU search. [python/cuvs/cuvs/tests/test_cagra_ace.py:116-160]()

### C API

The C API test creates `cuvsResources_t`, HNSW index and parameter handles, deserializes an HNSWLIB artifact, and invokes `cuvsHnswSearch` with host-backed DLPack tensors. A separate test calls `cuvsHnswBuild` with a host dataset tensor. [c/tests/neighbors/ann_hnsw_c.cu:33-39]()[c/tests/neighbors/ann_hnsw_c.cu:112-140]()[c/tests/neighbors/ann_hnsw_c.cu:143-171]()

Sources: [python/cuvs/cuvs/neighbors/hnsw/hnsw.pyx:31-95](), [python/cuvs/cuvs/neighbors/hnsw/hnsw.pyx:120-176](), [python/cuvs/cuvs/tests/test_hnsw.py:14-69](), [python/cuvs/cuvs/tests/test_hnsw.py:94-115](), [python/cuvs/cuvs/tests/test_cagra_ace.py:116-160](), [c/tests/neighbors/ann_hnsw_c.cu:33-39](), [c/tests/neighbors/ann_hnsw_c.cu:112-171]()

---

# Page: NN-Descent: KNN Graph Construction

# NN-Descent: KNN Graph Construction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/include/cuvs/neighbors/nn_descent.h](c/include/cuvs/neighbors/nn_descent.h)
- [c/src/neighbors/nn_descent.cpp](c/src/neighbors/nn_descent.cpp)
- [cpp/include/cuvs/neighbors/nn_descent.hpp](cpp/include/cuvs/neighbors/nn_descent.hpp)
- [cpp/src/neighbors/detail/nn_descent.cuh](cpp/src/neighbors/detail/nn_descent.cuh)
- [cpp/src/neighbors/detail/nn_descent_gnnd.hpp](cpp/src/neighbors/detail/nn_descent_gnnd.hpp)
- [cpp/src/neighbors/nn_descent.cuh](cpp/src/neighbors/nn_descent.cuh)
- [cpp/tests/neighbors/ann_nn_descent.cuh](cpp/tests/neighbors/ann_nn_descent.cuh)
- [cpp/tests/neighbors/ann_nn_descent/test_convergence.cu](cpp/tests/neighbors/ann_nn_descent/test_convergence.cu)
- [cpp/tests/neighbors/ann_nn_descent/test_float_uint32_t.cu](cpp/tests/neighbors/ann_nn_descent/test_float_uint32_t.cu)
- [cpp/tests/neighbors/ann_nn_descent/test_uint8_t_uint32_t.cu](cpp/tests/neighbors/ann_nn_descent/test_uint8_t_uint32_t.cu)
- [cpp/tests/neighbors/ann_utils.cuh](cpp/tests/neighbors/ann_utils.cuh)
- [cpp/tests/neighbors/naive_knn.cuh](cpp/tests/neighbors/naive_knn.cuh)
- [fern/pages/c_api/c-api-neighbors-nn-descent.md](fern/pages/c_api/c-api-neighbors-nn-descent.md)
- [fern/pages/cpp_api/cpp-api-neighbors-nn-descent.md](fern/pages/cpp_api/cpp-api-neighbors-nn-descent.md)
- [fern/pages/neighbors/nn_descent.md](fern/pages/neighbors/nn_descent.md)
- [python/cuvs/cuvs/neighbors/nn_descent/nn_descent.pxd](python/cuvs/cuvs/neighbors/nn_descent/nn_descent.pxd)
- [python/cuvs/cuvs/neighbors/nn_descent/nn_descent.pyx](python/cuvs/cuvs/neighbors/nn_descent/nn_descent.pyx)
- [python/cuvs/cuvs/tests/test_nn_descent.py](python/cuvs/cuvs/tests/test_nn_descent.py)

</details>



## Purpose and Scope
This page details the implementation of **NN-Descent** (specifically the GNND GPU-accelerated solver) within cuVS [cpp/src/neighbors/detail/nn_descent_gnnd.hpp:1-27](). NN-Descent is an efficient algorithm for constructing Approximate K-Nearest Neighbor (KNN) graphs [cpp/include/cuvs/neighbors/nn_descent.hpp:91-100](). In cuVS, NN-Descent serves a dual role: it provides high-quality graph seeds for graph-based indices like **CAGRA**, and it acts as an underlying graph build engine for **all-neighbors** batch construction pipelines [cpp/include/cuvs/neighbors/nn_descent.hpp:91-100]().

Sources: `[cpp/include/cuvs/neighbors/nn_descent.hpp:91-100]`, `[cpp/src/neighbors/detail/nn_descent_gnnd.hpp:1-27]()`.

---

## Algorithm Overview

The NN-Descent algorithm starts with a random graph and iteratively improves it by exploring the neighbors of neighbors based on the heuristic that "a neighbor of my neighbor is likely to be my neighbor."

### Key Phases
1. **Initialization**: A random neighbor graph is initialized where each node connects to random peers via `GnndGraph::init_random_graph()` [cpp/src/neighbors/detail/nn_descent_gnnd.hpp:184-184]().
2. **Sampling**: In each iteration, "new" and "old" neighbor candidates are sampled for local joins. A probabilistic Bloom filter tracks explored paths to avoid redundancy [cpp/src/neighbors/detail/nn_descent_gnnd.hpp:175-188]().
3. **Local Join**: Pairwise distances are computed among sampled neighborhood candidates. If closer peers are discovered, the adjacency list is updated via `GnndGraph::update_graph()` [cpp/src/neighbors/detail/nn_descent_gnnd.hpp:189-192]().
4. **Refinement Iterations**: Refinement repeats up to `max_iterations` or until updates drop below the `termination_threshold` [cpp/include/cuvs/neighbors/nn_descent.hpp:65-69]().

### Data Flow and Code Entity Mapping

The following diagram bridges the natural language concepts of NN-Descent to the concrete classes and functions in the codebase.

Title: "NN-Descent Component Mapping"
```mermaid
graph TD
    PublicAPI["cuvs::neighbors::nn_descent::build()"] -->|invokes| DetailBuild["cuvs::neighbors::nn_descent::detail::build()"]
    IndexParamsStruct["cuvs::neighbors::nn_descent::index_params"] -->|configures| DetailBuild
    DetailBuild -->|manages| GnndGraphStruct["cuvs::neighbors::nn_descent::detail::GnndGraph"]
    GnndGraphStruct -->|samples via| BloomFilterClass["cuvs::neighbors::nn_descent::detail::BloomFilter"]
    GnndGraphStruct -->|sorts lists| SortLists["GnndGraph::sort_lists()"]
    DetailBuild -->|populates| IndexStruct["cuvs::neighbors::nn_descent::index"]
```
Sources: `[cpp/include/cuvs/neighbors/nn_descent.hpp:65-135]`, `[cpp/src/neighbors/detail/nn_descent_gnnd.hpp:157-196]`, `[cpp/src/neighbors/nn_descent.cuh:54-60]()`.

---

## Implementation Details

### WMMA vs. SIMT Kernels and Precision
The local join phase evaluates large batches of pairwise distances on the GPU:
* **Precision Control (`DIST_COMP_DTYPE`)**: Controlled via `index_params::dist_comp_dtype`, users can select `AUTO`, `FP32`, or `FP16` [cpp/include/cuvs/neighbors/nn_descent.hpp:41-71](). `AUTO` selects the optimal precision based on dataset dimensions.
* **Bank Conflict Avoidance**: Shared memory layouts apply `skew_dim<T>()` to pad dimensions and eliminate shared memory bank conflicts during parallel matrix updates [cpp/src/neighbors/detail/nn_descent.cuh:124-132]().

### Bloom Filter Sampling
To prevent redundant distance calculations across iterations, `BloomFilter<Index_t>` maintains compact bitsets [cpp/src/neighbors/detail/nn_descent_gnnd.hpp:75-155]().
* **Hash Functions**: Employs two fast integer hash routines (`hash_0` and `hash_1`) to map neighbor IDs into bitset indices [cpp/src/neighbors/detail/nn_descent_gnnd.hpp:129-147]().
* **Efficiency**: `GnndGraph::sample_graph_new()` uses the Bloom filter to quickly identify unvisited candidates for local joining without maintaining dense transition matrices [cpp/src/neighbors/detail/nn_descent_gnnd.hpp:187-188]().

### Memory Management & Host/Device Split
* **Graph Storage**: The resulting KNN graph is stored as a host matrix (`raft::host_matrix`) of indices inside `cuvs::neighbors::nn_descent::index` [cpp/include/cuvs/neighbors/nn_descent.hpp:103-135]().
* **Distances**: If requested, computed distances reside in a device matrix (`raft::device_matrix`) [cpp/include/cuvs/neighbors/nn_descent.hpp:131-134]().
* **Pinned Buffers**: Internal iteration state vectors allocate pinned host memory (`raft::pinned_matrix`, `raft::pinned_vector`) to maximize PCIe transfer throughput between CPU and GPU [cpp/src/neighbors/detail/nn_descent_gnnd.hpp:170-174]().

Sources: `[cpp/include/cuvs/neighbors/nn_descent.hpp:41-135]`, `[cpp/src/neighbors/detail/nn_descent.cuh:124-132]`, `[cpp/src/neighbors/detail/nn_descent_gnnd.hpp:75-196]()`.

---

## Configuration Parameters

The `index_params` struct exposes the primary tuning knobs for the NN-Descent algorithm:

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `graph_degree` | `size_t` | 64 | Final output degree of the KNN graph per node [cpp/include/cuvs/neighbors/nn_descent.hpp:66-66](). |
| `intermediate_graph_degree` | `size_t` | 128 | Internal working degree during graph refinement (recommended $\ge 1.5 \times \text{graph\_degree}$) [cpp/include/cuvs/neighbors/nn_descent.hpp:67-67](). |
| `max_iterations` | `size_t` | 20 | Maximum refinement iterations [cpp/include/cuvs/neighbors/nn_descent.hpp:68-68](). |
| `termination_threshold` | `float` | 0.001 | Convergence threshold based on graph update deltas [cpp/include/cuvs/neighbors/nn_descent.hpp:69-69](). |
| `dist_comp_dtype` | `enum` | `AUTO` | Distance computation precision (`AUTO`, `FP32`, or `FP16`) [cpp/include/cuvs/neighbors/nn_descent.hpp:71-71](). |

Sources: `[cpp/include/cuvs/neighbors/nn_descent.hpp:65-72]()`.

---

## Data Structures and Core Classes

### ResultItem and InternalID_t
* `ResultItem<Index_t>`: Tracks candidate neighbor IDs and distances inside CUDA kernels, utilizing sign-bit manipulation to distinguish between newly discovered (`is_new() == true`) and established graph edges [cpp/src/neighbors/detail/nn_descent.cuh:58-112]().
* `InternalID_t<Index_t>`: Internal representation used by `GnndGraph` to pack flags and node identifiers into single integers [cpp/src/neighbors/detail/nn_descent_gnnd.hpp:31-59]().

### GnndGraph and BloomFilter Class Hierarchy

Title: "NN-Descent Internal Data Structures"
```mermaid
classDiagram
    class GnndGraph {
        +InternalID_t* h_graph
        +raft::host_matrix h_dists
        +raft::pinned_matrix h_graph_new
        +raft::pinned_matrix h_graph_old
        +BloomFilter bloom_filter
        +init_random_graph()
        +sample_graph_new(InternalID_t* new_neighbors, size_t width)
        +update_graph(...)
        +sort_lists()
    }
    class BloomFilter {
        -std::vector~bool~ bitsets_
        -size_t nrow_
        +add(size_t list_id, Index_t key)
        +check(size_t list_id, Index_t key)
        +clear()
    }
    GnndGraph *-- BloomFilter : "owns and queries"
```
Sources: `[cpp/src/neighbors/detail/nn_descent_gnnd.hpp:75-196]`, `[cpp/src/neighbors/detail/nn_descent.cuh:58-112]()`.

---

## Role as CAGRA and All-Neighbors Graph Seed

NN-Descent is critical across multiple cuVS subsystems:
1. **CAGRA Seed**: While CAGRA provides ultra-fast GPU graph-based search, its index quality relies heavily on initial graph connectivity. NN-Descent yields superior recall-latency curves compared to random or IVF seeding [cpp/include/cuvs/neighbors/nn_descent.hpp:91-100]().
2. **All-Neighbors Graph Builder**: NN-Descent powers batched global graph construction workflows for vector indexing and similarity joins [cpp/include/cuvs/neighbors/nn_descent.hpp:91-100]().

Sources: `[cpp/include/cuvs/neighbors/nn_descent.hpp:91-100]()`.

---

# Page: Brute Force, ScaNN, Vamana & Other Algorithms

# Brute Force, ScaNN, Vamana & Other Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/include/cuvs/neighbors/all_neighbors.h](c/include/cuvs/neighbors/all_neighbors.h)
- [c/src/neighbors/all_neighbors.cpp](c/src/neighbors/all_neighbors.cpp)
- [cpp/include/cuvs/neighbors/all_neighbors.hpp](cpp/include/cuvs/neighbors/all_neighbors.hpp)
- [cpp/include/cuvs/neighbors/brute_force.hpp](cpp/include/cuvs/neighbors/brute_force.hpp)
- [cpp/include/cuvs/neighbors/scann.hpp](cpp/include/cuvs/neighbors/scann.hpp)
- [cpp/include/cuvs/neighbors/vamana.hpp](cpp/include/cuvs/neighbors/vamana.hpp)
- [cpp/src/cluster/detail/agglomerative.cuh](cpp/src/cluster/detail/agglomerative.cuh)
- [cpp/src/cluster/detail/connectivities.cuh](cpp/src/cluster/detail/connectivities.cuh)
- [cpp/src/neighbors/all_neighbors/all_neighbors.cu](cpp/src/neighbors/all_neighbors/all_neighbors.cu)
- [cpp/src/neighbors/all_neighbors/all_neighbors.cuh](cpp/src/neighbors/all_neighbors/all_neighbors.cuh)
- [cpp/src/neighbors/all_neighbors/all_neighbors_batched.cuh](cpp/src/neighbors/all_neighbors/all_neighbors_batched.cuh)
- [cpp/src/neighbors/all_neighbors/all_neighbors_builder.cuh](cpp/src/neighbors/all_neighbors/all_neighbors_builder.cuh)
- [cpp/src/neighbors/all_neighbors/all_neighbors_merge.cuh](cpp/src/neighbors/all_neighbors/all_neighbors_merge.cuh)
- [cpp/src/neighbors/ball_cover/ball_cover.cuh](cpp/src/neighbors/ball_cover/ball_cover.cuh)
- [cpp/src/neighbors/ball_cover/common.cuh](cpp/src/neighbors/ball_cover/common.cuh)
- [cpp/src/neighbors/ball_cover/registers.cuh](cpp/src/neighbors/ball_cover/registers.cuh)
- [cpp/src/neighbors/brute_force.cu](cpp/src/neighbors/brute_force.cu)
- [cpp/src/neighbors/detail/dataset_serialize.hpp](cpp/src/neighbors/detail/dataset_serialize.hpp)
- [cpp/src/neighbors/detail/faiss_distance_utils.h](cpp/src/neighbors/detail/faiss_distance_utils.h)
- [cpp/src/neighbors/detail/knn_brute_force.cuh](cpp/src/neighbors/detail/knn_brute_force.cuh)
- [cpp/src/neighbors/detail/knn_graph.cuh](cpp/src/neighbors/detail/knn_graph.cuh)
- [cpp/src/neighbors/detail/reachability.cuh](cpp/src/neighbors/detail/reachability.cuh)
- [cpp/src/neighbors/detail/vamana/greedy_search.cuh](cpp/src/neighbors/detail/vamana/greedy_search.cuh)
- [cpp/src/neighbors/detail/vamana/macros.cuh](cpp/src/neighbors/detail/vamana/macros.cuh)
- [cpp/src/neighbors/detail/vamana/priority_queue.cuh](cpp/src/neighbors/detail/vamana/priority_queue.cuh)
- [cpp/src/neighbors/detail/vamana/robust_prune.cuh](cpp/src/neighbors/detail/vamana/robust_prune.cuh)
- [cpp/src/neighbors/detail/vamana/vamana_build.cuh](cpp/src/neighbors/detail/vamana/vamana_build.cuh)
- [cpp/src/neighbors/detail/vamana/vamana_serialize.cuh](cpp/src/neighbors/detail/vamana/vamana_serialize.cuh)
- [cpp/src/neighbors/detail/vamana/vamana_structs.cuh](cpp/src/neighbors/detail/vamana/vamana_structs.cuh)
- [cpp/src/neighbors/ivf_list.cuh](cpp/src/neighbors/ivf_list.cuh)
- [cpp/src/neighbors/scann/detail/scann_avq.cuh](cpp/src/neighbors/scann/detail/scann_avq.cuh)
- [cpp/src/neighbors/scann/detail/scann_build.cuh](cpp/src/neighbors/scann/detail/scann_build.cuh)
- [cpp/src/neighbors/scann/detail/scann_common.cuh](cpp/src/neighbors/scann/detail/scann_common.cuh)
- [cpp/src/neighbors/scann/detail/scann_quantize.cuh](cpp/src/neighbors/scann/detail/scann_quantize.cuh)
- [cpp/src/neighbors/scann/detail/scann_serialize.cuh](cpp/src/neighbors/scann/detail/scann_serialize.cuh)
- [cpp/src/neighbors/scann/detail/scann_soar.cuh](cpp/src/neighbors/scann/detail/scann_soar.cuh)
- [cpp/tests/neighbors/all_neighbors.cuh](cpp/tests/neighbors/all_neighbors.cuh)
- [cpp/tests/neighbors/all_neighbors/test_float.cu](cpp/tests/neighbors/all_neighbors/test_float.cu)
- [cpp/tests/neighbors/ann_scann.cuh](cpp/tests/neighbors/ann_scann.cuh)
- [cpp/tests/neighbors/ann_scann/test_float_int64_t.cu](cpp/tests/neighbors/ann_scann/test_float_int64_t.cu)
- [cpp/tests/neighbors/ann_vamana.cuh](cpp/tests/neighbors/ann_vamana.cuh)
- [cpp/tests/neighbors/ball_cover.cu](cpp/tests/neighbors/ball_cover.cu)
- [cpp/tests/neighbors/roaring_allowlist.cu](cpp/tests/neighbors/roaring_allowlist.cu)
- [examples/cpp/src/scann_example.cu](examples/cpp/src/scann_example.cu)
- [examples/cpp/src/scann_two_level_example.cu](examples/cpp/src/scann_two_level_example.cu)
- [examples/cpp/src/vamana_example.cu](examples/cpp/src/vamana_example.cu)
- [fern/pages/cpp_api/cpp-api-neighbors-scann.md](fern/pages/cpp_api/cpp-api-neighbors-scann.md)
- [notebooks/scann_protobuf_example.ipynb](notebooks/scann_protobuf_example.ipynb)
- [python/cuvs/cuvs/neighbors/all_neighbors/all_neighbors.pyx](python/cuvs/cuvs/neighbors/all_neighbors/all_neighbors.pyx)
- [python/cuvs/cuvs/tests/test_all_neighbors.py](python/cuvs/cuvs/tests/test_all_neighbors.py)

</details>



## Purpose and scope

This page describes cuVS implementations for exact brute-force KNN, experimental ScaNN, Vamana graph construction, and all-neighbors graph building. It also identifies ball cover as an algorithm family in this area, but the supplied code excerpts do not include its implementation details. [cpp/include/cuvs/neighbors/brute_force.hpp:26-38](), [cpp/src/neighbors/scann/detail/scann_build.cuh:32-40](), [cpp/src/neighbors/detail/vamana/vamana_build.cuh:47-50](), [cpp/include/cuvs/neighbors/all_neighbors.hpp:29-38]()

Sources: [cpp/include/cuvs/neighbors/brute_force.hpp:26-38](), [cpp/src/neighbors/scann/detail/scann_build.cuh:32-40](), [cpp/src/neighbors/detail/vamana/vamana_build.cuh:47-50](), [cpp/include/cuvs/neighbors/all_neighbors.hpp:29-38]()

---

## 1. Brute Force KNN Search

The brute-force index stores a dataset on the device and can store precomputed norms. Its public index type is `cuvs::neighbors::brute_force::index`; the internal `tiled_brute_force_knn` routine computes KNN by tiling over both query and index rows, limiting the pairwise-distance working set. [cpp/include/cuvs/neighbors/brute_force.hpp:30-38](), [cpp/src/neighbors/detail/knn_brute_force.cuh:60-86]()

### Implementation Details

- **Index ownership and views:** Constructors support host data, owned device data, and non-owning device views. The index exposes dataset shape, metric, and optional norms; it also has `update_dataset` overloads. [cpp/include/cuvs/neighbors/brute_force.hpp:57-101](), [cpp/include/cuvs/neighbors/brute_force.hpp:127-175]()
- **Tile selection and temporary storage:** `tiled_brute_force_knn` selects tile sizes through `faiss_select::chooseTileSize`, accepts optional tile-size caps, ensures the column tile is at least `k`, and allocates a temporary distance matrix for the current tile. [cpp/src/neighbors/detail/knn_brute_force.cuh:88-105]()
- **Expanded metrics:** For `L2Expanded`, `L2SqrtExpanded`, and `CosineExpanded`, the routine computes missing query and index norms once, or uses supplied norms. For this path it changes the pairwise metric to `InnerProduct`. Cosine uses L2 norms; the L2-expanded variants use the norm operation without the square-root epilogue. [cpp/src/neighbors/detail/knn_brute_force.cuh:107-150]()
- **Column-tile merging:** The routine calculates the number of column tiles and sizes temporary output storage for each tile’s candidate results. [cpp/src/neighbors/detail/knn_brute_force.cuh:152-160]()
- **Column-major input:** The index implementation transposes column-major device inputs into its row-major storage because the tiled routine’s pairwise-distance path does not support the required independent matrix layouts and custom strides. [cpp/src/neighbors/brute_force.cu:96-124]()

### Brute Force Code Architecture

**Diagram: From exact KNN search to implementation entities**

```mermaid
graph TD
    User["Exact nearest neighbors"] --> API["cuvs::neighbors::brute_force"]
    API --> Index["brute_force::index"]
    Index --> Dataset["dataset_view_"]
    Index --> Norms["norms_view_"]
    API --> Tiled["tiled_brute_force_knn"]
    Tiled --> TileChoice["faiss_select::chooseTileSize"]
    Tiled --> Pairwise["pairwise-distance tile computation"]
    Tiled --> Merge["knn_merge_parts.hpp"]
    Tiled --> Select["select_k.hpp"]
```

Sources: [cpp/include/cuvs/neighbors/brute_force.hpp:30-38](), [cpp/include/cuvs/neighbors/brute_force.hpp:153-175](), [cpp/src/neighbors/detail/knn_brute_force.cuh:8-17](), [cpp/src/neighbors/detail/knn_brute_force.cuh:88-105](), [cpp/src/neighbors/detail/knn_brute_force.cuh:152-160]()

Sources: [cpp/include/cuvs/neighbors/brute_force.hpp:30-38](), [cpp/include/cuvs/neighbors/brute_force.hpp:153-175](), [cpp/src/neighbors/detail/knn_brute_force.cuh:8-17](), [cpp/src/neighbors/detail/knn_brute_force.cuh:88-105](), [cpp/src/neighbors/detail/knn_brute_force.cuh:152-160]()

---

## 2. ScaNN (SOAR/AVQ)

ScaNN is implemented under `cuvs::neighbors::experimental::scann::detail`. The build code includes dedicated SOAR and AVQ components, along with common and quantization helpers. The available excerpt shows k-means training and batched k-means prediction, but not the full index-build or search flow. [cpp/src/neighbors/scann/detail/scann_build.cuh:27-33]()

### Key Components

- **K-means training:** `train_kmeans` samples `n_rows_train` rows from the dataset, chooses a workspace resource based on available memory, and fits either balanced or standard k-means. Standard k-means is configured with random initialization, the requested cluster count, and a tolerance of `1e-5`. [cpp/src/neighbors/scann/detail/scann_build.cuh:53-115]()
- **Batched prediction:** `predict_kmeans` creates a batch-load iterator, predicts labels for each loaded batch, prefetches the next batch, and synchronizes before the batch buffers are reused. [cpp/src/neighbors/scann/detail/scann_build.cuh:131-175]()
- **SOAR and AVQ code entities:** `scann_build.cuh` includes `scann_soar.cuh` and `scann_avq.cuh`; the available AVQ excerpt contains helpers for cluster construction, cluster offsets, reductions, and a Cholesky solver. The excerpt does not establish the full SOAR or AVQ algorithm behavior. [cpp/src/neighbors/scann/detail/scann_build.cuh:27-30](), [cpp/src/neighbors/scann/detail/scann_avq.cuh:35-51](), [cpp/src/neighbors/scann/detail/scann_avq.cuh:53-131](), [cpp/src/neighbors/scann/detail/scann_avq.cuh:159-174]()
- **Tested index artifacts:** ScaNN tests check dimensions of quantized residuals, SOAR residuals, and the PQ codebook; they also check that quantized codes are not all zero and that 4-bit codes remain within the expected range. [cpp/tests/neighbors/ann_scann.cuh:124-147](), [cpp/tests/neighbors/ann_scann.cuh:149-180]()

**Diagram: ScaNN build helpers and code entities**

```mermaid
graph TD
    Build["scann::detail::build"] --> Train["train_kmeans"]
    Train --> Sample["raft::matrix::sample_rows"]
    Train --> Fit["cuvs::cluster::kmeans::fit"]
    Build --> Predict["predict_kmeans"]
    Predict --> Batches["utils::make_batch_load_iterator"]
    Predict --> Labels["cuvs::cluster::kmeans::predict"]
    Build --> SOAR["scann_soar.cuh"]
    Build --> AVQ["scann_avq.cuh"]
    Build --> Quantize["scann_quantize.cuh"]
```

Sources: [cpp/src/neighbors/scann/detail/scann_build.cuh:27-33](), [cpp/src/neighbors/scann/detail/scann_build.cuh:53-115](), [cpp/src/neighbors/scann/detail/scann_build.cuh:131-175]()

Sources: [cpp/src/neighbors/scann/detail/scann_build.cuh:27-33](), [cpp/src/neighbors/scann/detail/scann_build.cuh:53-115](), [cpp/src/neighbors/scann/detail/scann_build.cuh:131-175]()

---

## 3. Vamana (DiskANN Graph Index)

The Vamana builder’s `batched_insert_vamana` function inserts vectors into an initially empty graph in batches. The implementation uses graph-degree and batch-related parameters, and allocates device-side candidate and visited buffers for the inserts. [cpp/src/neighbors/detail/vamana/vamana_build.cuh:107-124](), [cpp/src/neighbors/detail/vamana/vamana_build.cuh:131-184]()

### Build Process & Batched Insertion

- **Insert ordering:** `create_insert_permutation` initializes an order of vector IDs and shuffles it on the host. [cpp/src/neighbors/detail/vamana/vamana_build.cuh:57-72]()
- **Batch sizing:** The builder derives `max_batchsize` from `params.max_fraction * N`, caps it at the dataset size, and reads iteration, base, pruning, visited-set, and queue parameters from `index_params`. It clamps the reverse-edge batch size to `N` and rounds `visited_size` up to a power of two when needed. [cpp/src/neighbors/detail/vamana/vamana_build.cuh:131-157]()
- **Graph initialization and working storage:** The device graph is initialized with invalid neighbor indices. The builder allocates query IDs, `QueryCandidates` storage, and visited ID and distance arrays for the batch. [cpp/src/neighbors/detail/vamana/vamana_build.cuh:163-184]()
- **Search and pruning components:** `vamana_build.cuh` includes `greedy_search.cuh` and `robust_prune.cuh`. Their algorithm bodies are not present in the supplied excerpts, so their detailed behavior is not described here. [cpp/src/neighbors/detail/vamana/vamana_build.cuh:8-13]()
- **Example usage:** `vamana_example.cu` configures `max_fraction`, `visited_size`, `graph_degree`, and `vamana_iters`, calls `vamana::build`, and serializes the resulting index. If a codebook prefix is provided, it deserializes codebooks and uses the disk-sector-aligned serialization option. [examples/cpp/src/vamana_example.cu:30-60]()

### Vamana Implementation Flow

**Diagram: Vamana build API and implementation entities**

```mermaid
graph TD
    Example["vamana_example.cu"] --> Params["vamana::index_params"]
    Example --> Build["vamana::build"]
    Params --> Insert["batched_insert_vamana"]
    Build --> Insert
    Insert --> Permutation["create_insert_permutation"]
    Insert --> Candidates["QueryCandidates"]
    Insert --> Greedy["greedy_search.cuh"]
    Insert --> Prune["robust_prune.cuh"]
    Build --> Serialize["vamana::serialize"]
```

Sources: [cpp/src/neighbors/detail/vamana/vamana_build.cuh:8-13](), [cpp/src/neighbors/detail/vamana/vamana_build.cuh:57-72](), [cpp/src/neighbors/detail/vamana/vamana_build.cuh:107-124](), [cpp/src/neighbors/detail/vamana/vamana_build.cuh:163-184](), [examples/cpp/src/vamana_example.cu:30-60]()

Sources: [cpp/src/neighbors/detail/vamana/vamana_build.cuh:8-13](), [cpp/src/neighbors/detail/vamana/vamana_build.cuh:57-72](), [cpp/src/neighbors/detail/vamana/vamana_build.cuh:107-124](), [cpp/src/neighbors/detail/vamana/vamana_build.cuh:163-184](), [examples/cpp/src/vamana_example.cu:30-60]()

---

## 4. All-Neighbors Batch Construction

`all_neighbors::build` constructs nearest-neighbor results for every training vector. The public parameters describe a scalable strategy: partition vectors into overlapping clusters, build local KNN graphs, and merge the local graphs. The selected local-graph backend can be brute force, NN-Descent, or IVF-PQ. [cpp/include/cuvs/neighbors/all_neighbors.hpp:29-47]()

### Scalability Strategy

1. **Configure the graph builder:** `all_neighbors_params` holds a `GraphBuildParams` variant, `overlap_factor`, `n_clusters`, and a distance metric. The documented defaults are `overlap_factor = 2` and `n_clusters = 1`; setting `n_clusters` to 1 disables batching. [cpp/include/cuvs/neighbors/all_neighbors.hpp:25-27](), [cpp/include/cuvs/neighbors/all_neighbors.hpp:40-94]()
2. **Validate outputs and algorithm/metric combinations:** `check_params_validity` checks output memory-space and shape consistency, then selects the build-algorithm enum according to the variant. It also restricts the supported metrics for each backend and for mutual-reachability output. [cpp/src/neighbors/all_neighbors/all_neighbors.cuh:25-63](), [cpp/src/neighbors/all_neighbors/all_neighbors.cuh:65-125]()
3. **Assign rows to clusters:** `get_centroids_on_data_subsample` samples rows and fits balanced k-means. `single_gpu_assign_clusters` wraps the centroids in a brute-force index and assigns each dataset batch to its nearest clusters. [cpp/src/neighbors/all_neighbors/all_neighbors_batched.cuh:79-103](), [cpp/src/neighbors/all_neighbors/all_neighbors_batched.cuh:105-156]()
4. **Build and merge local graphs:** The public API describes computing local graphs on overlapping clusters and merging them into a global graph. The supplied excerpts include a test helper that selects brute force, NN-Descent, or IVF-PQ parameters and calls `all_neighbors::build`; implementation details of the merge are not included in the excerpts. [cpp/include/cuvs/neighbors/all_neighbors.hpp:29-47](), [cpp/tests/neighbors/all_neighbors.cuh:71-97](), [cpp/tests/neighbors/all_neighbors.cuh:155-171]()
5. **Optional mutual reachability:** The test helper computes core distances and passes a `ReachabilityPostProcess` epilogue to `tiled_brute_force_knn` when mutual reachability is enabled. [cpp/tests/neighbors/all_neighbors.cuh:115-147]()

The documented relationship between batching parameters is that larger `n_clusters` reduces device-memory use, while larger `overlap_factor` can improve graph accuracy at additional memory or performance cost. The documentation estimates rows resident at once as approximately `(overlap_factor / n_clusters) * num_rows_in_entire_data`. [cpp/include/cuvs/neighbors/all_neighbors.hpp:65-90]()

**Diagram: all-neighbors API mapped to build and clustering entities**

```mermaid
graph TD
    User["all-neighbors KNN graph"] --> API["all_neighbors::build"]
    API --> Params["all_neighbors_params"]
    Params --> Variant["GraphBuildParams"]
    Variant --> BF["brute_force_params"]
    Variant --> NND["nn_descent_params"]
    Variant --> IVFPQ["ivf_pq_params"]
    API --> Validate["check_params_validity"]
    API --> Centroids["get_centroids_on_data_subsample"]
    Centroids --> KMeans["cuvs::cluster::kmeans::fit"]
    API --> Assign["single_gpu_assign_clusters"]
    Assign --> BFIndex["cuvs::neighbors::brute_force::index"]
    Assign --> BFSearch["cuvs::neighbors::brute_force::search"]
    API --> Merge["local graph merge"]
```

Sources: [cpp/include/cuvs/neighbors/all_neighbors.hpp:25-47](), [cpp/include/cuvs/neighbors/all_neighbors.hpp:65-90](), [cpp/src/neighbors/all_neighbors/all_neighbors.cuh:25-30](), [cpp/src/neighbors/all_neighbors/all_neighbors_batched.cuh:79-103](), [cpp/src/neighbors/all_neighbors/all_neighbors_batched.cuh:105-156]()

Sources: [cpp/include/cuvs/neighbors/all_neighbors.hpp:25-47](), [cpp/include/cuvs/neighbors/all_neighbors.hpp:65-90](), [cpp/src/neighbors/all_neighbors/all_neighbors.cuh:25-30](), [cpp/src/neighbors/all_neighbors/all_neighbors_batched.cuh:79-103](), [cpp/src/neighbors/all_neighbors/all_neighbors_batched.cuh:105-156]()

---

## 5. Epsilon Neighborhood & Ball Cover

The supplied excerpts do not include the epsilon-neighborhood implementation or its public API. They also do not show the ball-cover implementation bodies: only the names `cpp/src/neighbors/ball_cover/ball_cover.cuh` and related files are listed. This page therefore does not specify their query semantics or internal data flow.

Sources: `cpp/src/neighbors/ball_cover/ball_cover.cuh` (file listed; contents not supplied)

---

## 6. Summary of Algorithm Parameters

| Algorithm | Parameters or artifacts visible in supplied excerpts | Notes |
| :--- | :--- | :--- |
| **Brute force** | `metric`, `metric_arg`, optional norms, tile-size caps | The index exposes metric and metric argument; the internal routine accepts precomputed norms and optional filter bits. [cpp/include/cuvs/neighbors/brute_force.hpp:141-166](), [cpp/src/neighbors/detail/knn_brute_force.cuh:68-86]() |
| **ScaNN** | `n_rows_train`, k-means type, `n_iters`; test parameters include `n_leaves`, `pq_dim`, and `pq_bits` | The build excerpt shows training and prediction helpers; tests exercise quantized residual and codebook artifacts. [cpp/src/neighbors/scann/detail/scann_build.cuh:53-64](), [cpp/tests/neighbors/ann_scann.cuh:27-38](), [cpp/tests/neighbors/ann_scann.cuh:129-145]() |
| **Vamana** | `max_fraction`, `visited_size`, `graph_degree`, `vamana_iters`; optional codebook prefix | The example sets these build parameters and serializes the index. [examples/cpp/src/vamana_example.cu:30-60]() |
| **All-neighbors** | `graph_build_params`, `overlap_factor`, `n_clusters`, `metric` | The public parameters select a local graph backend and control partitioning. [cpp/include/cuvs/neighbors/all_neighbors.hpp:25-27](), [cpp/include/cuvs/neighbors/all_neighbors.hpp:40-94]() |

Sources: [cpp/include/cuvs/neighbors/brute_force.hpp:141-166](), [cpp/src/neighbors/detail/knn_brute_force.cuh:68-86](), [cpp/src/neighbors/scann/detail/scann_build.cuh:53-64](), [cpp/tests/neighbors/ann_scann.cuh:27-38](), [cpp/tests/neighbors/ann_scann.cuh:129-145](), [examples/cpp/src/vamana_example.cu:30-60](), [cpp/include/cuvs/neighbors/all_neighbors.hpp:25-27](), [cpp/include/cuvs/neighbors/all_neighbors.hpp:40-94]()

---

# Page: Advanced Index Features

# Advanced Index Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coderabbit.yaml](.coderabbit.yaml)
- [cpp/REVIEW_GUIDELINES.md](cpp/REVIEW_GUIDELINES.md)
- [cpp/bench/ann/src/common/thread_pool.hpp](cpp/bench/ann/src/common/thread_pool.hpp)
- [cpp/bench/ann/src/cuvs/cuvs_mg_ivf_flat_wrapper.h](cpp/bench/ann/src/cuvs/cuvs_mg_ivf_flat_wrapper.h)
- [cpp/bench/ann/src/cuvs/cuvs_mg_ivf_pq_wrapper.h](cpp/bench/ann/src/cuvs/cuvs_mg_ivf_pq_wrapper.h)
- [cpp/include/cuvs/core/bloom_filter.hpp](cpp/include/cuvs/core/bloom_filter.hpp)
- [cpp/include/cuvs/neighbors/dynamic_batching.hpp](cpp/include/cuvs/neighbors/dynamic_batching.hpp)
- [cpp/scripts/gtest_memory_usage.sh](cpp/scripts/gtest_memory_usage.sh)
- [cpp/src/core/bloom_filter.cu](cpp/src/core/bloom_filter.cu)
- [cpp/src/core/omp_wrapper.cpp](cpp/src/core/omp_wrapper.cpp)
- [cpp/src/core/omp_wrapper.hpp](cpp/src/core/omp_wrapper.hpp)
- [cpp/src/distance/detail/sparse/coo_spmv_strategies/coo_mask_row_iterators.cuh](cpp/src/distance/detail/sparse/coo_spmv_strategies/coo_mask_row_iterators.cuh)
- [cpp/src/neighbors/detail/cagra/jit_lto_kernels/apply_filter_kernel.cu.in](cpp/src/neighbors/detail/cagra/jit_lto_kernels/apply_filter_kernel.cu.in)
- [cpp/src/neighbors/detail/cagra/jit_lto_kernels/compute_distance_to_child_nodes_kernel.cu.in](cpp/src/neighbors/detail/cagra/jit_lto_kernels/compute_distance_to_child_nodes_kernel.cu.in)
- [cpp/src/neighbors/detail/cagra/jit_lto_kernels/search_multi_cta_kernel.cu.in](cpp/src/neighbors/detail/cagra/jit_lto_kernels/search_multi_cta_kernel.cu.in)
- [cpp/src/neighbors/detail/cagra/jit_lto_kernels/search_multi_jit.cuh](cpp/src/neighbors/detail/cagra/jit_lto_kernels/search_multi_jit.cuh)
- [cpp/src/neighbors/detail/dynamic_batching.cuh](cpp/src/neighbors/detail/dynamic_batching.cuh)
- [cpp/src/neighbors/iface/iface.hpp](cpp/src/neighbors/iface/iface.hpp)
- [cpp/src/neighbors/mg/snmg.cuh](cpp/src/neighbors/mg/snmg.cuh)
- [cpp/tests/neighbors/ann_cagra/bug_nan_queries_multi_kernel.cu](cpp/tests/neighbors/ann_cagra/bug_nan_queries_multi_kernel.cu)
- [cpp/tests/neighbors/ann_cagra_bbq.cuh](cpp/tests/neighbors/ann_cagra_bbq.cuh)
- [cpp/tests/neighbors/brute_force_prefiltered.cu](cpp/tests/neighbors/brute_force_prefiltered.cu)
- [cpp/tests/neighbors/dynamic_batching.cuh](cpp/tests/neighbors/dynamic_batching.cuh)
- [cpp/tests/neighbors/dynamic_batching/test_cagra.cu](cpp/tests/neighbors/dynamic_batching/test_cagra.cu)
- [cpp/tests/neighbors/knn_merge_parts.cu](cpp/tests/neighbors/knn_merge_parts.cu)
- [cpp/tests/test_main.cpp](cpp/tests/test_main.cpp)
- [python/REVIEW_GUIDELINES.md](python/REVIEW_GUIDELINES.md)

</details>



This page covers cross-cutting features in cuVS that extend beyond individual ANN algorithms: multi-GPU index construction and search infrastructure, dynamic batching, and filtering primitives. The available code excerpts provide implementation detail for SNMG setup, dynamic batching internals, and Bloom-filter and bitmap support. They do not provide enough implementation detail to describe tiered indexing, result refinement, or UDF filters as implemented features. [cpp/src/neighbors/mg/snmg.cuh:32-42](), [cpp/src/neighbors/detail/dynamic_batching.cuh:40-77](), [cpp/src/core/bloom_filter.cu:20-29](), [cpp/tests/neighbors/brute_force_prefiltered.cu:193-205]()

Sources: [cpp/src/neighbors/mg/snmg.cuh:32-42](), [cpp/src/neighbors/detail/dynamic_batching.cuh:40-77](), [cpp/src/core/bloom_filter.cu:20-29](), [cpp/tests/neighbors/brute_force_prefiltered.cu:193-205]()

## Multi-GPU Search (SNMG)

The SNMG implementation builds and deserializes one ANN interface per rank in a RAFT multi-GPU resource clique. `deserialize_and_distribute` deserializes an index from a filename separately on each rank; `deserialize` reads the distribution mode and rank count from the serialized stream, checks that the serialized rank count matches the clique, and then deserializes one interface per rank. [cpp/src/neighbors/mg/snmg.cuh:48-59](), [cpp/src/neighbors/mg/snmg.cuh:62-93]()

In `build`, `REPLICATED` mode builds each rank’s local index from the complete host dataset. `SHARDED` mode divides the rows into rank-sized partitions using ceiling division, forms a host matrix view over each partition, and builds that rank’s local index from its view. Both paths use an OpenMP parallel loop, set the current device to the corresponding rank, synchronize that rank’s stream after its build, and restore OpenMP settings afterward. [cpp/src/neighbors/mg/snmg.cuh:95-130](), [cpp/src/neighbors/mg/snmg.cuh:131-166]()

The file includes `knn_merge_parts.hpp` and declares an SNMG-facing `search` function, but the provided excerpt does not include that function’s implementation. Therefore, the diagram below describes the evidenced per-rank build and index-interface relationships, not the details of search-result aggregation. [cpp/src/neighbors/mg/snmg.cuh:21-26](), [cpp/src/neighbors/mg/snmg.cuh:35-42](), [cpp/src/neighbors/mg/snmg.cuh:95-166]()

### Distribution modes and implementation

| Mode | Dataset supplied to each local build | Implementation |
|---|---|---|
| `REPLICATED` | The full host dataset | Each rank builds from `index_dataset`. [cpp/src/neighbors/mg/snmg.cuh:101-123]() |
| `SHARDED` | A contiguous row partition | Each rank builds from a host matrix view spanning its calculated offset and row count. [cpp/src/neighbors/mg/snmg.cuh:131-161]() |

**SNMG Code-Space Architecture**

```mermaid
graph TD
    Clique["raft::resources clique"] --> Build["snmg::detail::build"]
    Build --> Mode{"index.mode_"}
    Mode -->|"REPLICATED"| Full["index_dataset"]
    Mode -->|"SHARDED"| Partition["n_rows_per_shard and partition view"]
    Full --> RankLoop["OpenMP rank loop"]
    Partition --> RankLoop
    RankLoop --> Device["set_current_device_to_rank"]
    Device --> Interface["index.ann_interfaces_[rank]"]
    Interface --> LocalBuild["cuvs::neighbors::build"]
    LocalBuild --> Sync["resource::sync_stream"]
```

Sources: [cpp/src/neighbors/mg/snmg.cuh:95-166]()

### Deserialization flow

`deserialize` reads the stored distribution mode and rank count using the root-rank resource, rejects a rank-count mismatch with the active NCCL clique, and deserializes one ANN interface per rank. The separate `deserialize_and_distribute` overload instead invokes filename-based deserialization once per rank. [cpp/src/neighbors/mg/snmg.cuh:48-59](), [cpp/src/neighbors/mg/snmg.cuh:62-93]()

Sources: [cpp/src/neighbors/mg/snmg.cuh:48-59](), [cpp/src/neighbors/mg/snmg.cuh:62-93]()

## Tiered Index (CAGRA + HNSW)

The supplied excerpts do not show a tiered-index implementation, a CAGRA-to-HNSW handoff, or a CPU fallback layer. They are therefore insufficient to document tiered-index data flow or identify its implementation API. The available CAGRA test excerpt concerns CAGRA search and recall for BBQ-quantized build paths, not tiered indexing. [cpp/tests/neighbors/ann_cagra_bbq.cuh:99-168]()

Sources: [cpp/tests/neighbors/ann_cagra_bbq.cuh:99-168]()

## Result Refinement

The supplied excerpts do not show a refinement API or a search path that reranks candidate IDs using exact distances. They do show a CAGRA BBQ test helper that computes brute-force neighbors as a recall ground truth, but that is test evaluation rather than evidence of an index refinement feature. [cpp/tests/neighbors/ann_cagra_bbq.cuh:99-118](), [cpp/tests/neighbors/ann_cagra_bbq.cuh:121-152]()

Sources: [cpp/tests/neighbors/ann_cagra_bbq.cuh:99-118](), [cpp/tests/neighbors/ann_cagra_bbq.cuh:121-152]()

## Pre-Filtering with Bitsets, Bitmaps, and Bloom Filters

The supplied code shows two filtering-related mechanisms: GPU Bloom-filter support in `cuvs::core::bloom_filter` and bitmap population in a brute-force prefilter test. The excerpts do not establish a complete integration path from these structures into a production ANN search API. [cpp/src/core/bloom_filter.cu:107-139](), [cpp/tests/neighbors/brute_force_prefiltered.cu:193-205]()

### Bloom filter

The Bloom-filter implementation wraps `cuco::bloom_filter` in `bloom_filter::impl`. Construction derives a number of filter blocks from the dataset row count, expected filtering rate, and target false-positive rate. The implementation estimates expected false positives for the default policy and uses a doubling search followed by binary search to find a block count satisfying the target. [cpp/src/core/bloom_filter.cu:24-32](), [cpp/src/core/bloom_filter.cu:41-103](), [cpp/src/core/bloom_filter.cu:107-150]()

The public operations shown include synchronous and asynchronous clear and add methods. `add` obtains the CUDA stream from `raft::resources`, validates the number of keys against the configured dataset row count, and passes the device key range and stream to the underlying filter. [cpp/src/core/bloom_filter.cu:132-139](), [cpp/src/core/bloom_filter.cu:157-173]()

### Bitmap population

The test helper `set_bitmap_kernel` maps each `(row, col)` edge to a flattened bit position, divides that position into a 32-bit word index and bit index, and sets the bit using `atomicOr`. The provided excerpt shows bitmap construction mechanics but does not show how the resulting bitmap is consumed by a search implementation. [cpp/tests/neighbors/brute_force_prefiltered.cu:193-205]()

**Pre-Filtering and Bloom-Filter Code-Space Architecture**

```mermaid
graph TD
    Rates["dataset_rows and filtering_rate and target_false_positive_rate"] --> Blocks["compute_num_blocks_from_rates"]
    Blocks --> Filter["bloom_filter::impl"]
    Filter --> Cuco["cuco::bloom_filter"]
    Keys["device key view"] --> Add["bloom_filter::add"]
    Add --> Cuco
    Edges["src and dst edge arrays"] --> BitmapKernel["set_bitmap_kernel"]
    BitmapKernel --> Bitmap["uint32_t bitmap with atomicOr"]
```

Sources: [cpp/src/core/bloom_filter.cu:41-103](), [cpp/src/core/bloom_filter.cu:107-173](), [cpp/tests/neighbors/brute_force_prefiltered.cu:193-205]()

## UDF Custom Distance and Filters

The supplied excerpts do not show an IVF-Flat UDF implementation, a custom distance callback, or a user-defined filter API. The dynamic-batching interfaces do accept a `filtering::base_filter` reference in their upstream search function type, but the excerpt does not document UDF semantics or show how a custom filter is implemented. [cpp/src/neighbors/detail/dynamic_batching.cuh:154-170]()

Sources: [cpp/src/neighbors/detail/dynamic_batching.cuh:154-170]()

## Dynamic Batching

Dynamic batching wraps an upstream ANN index and search function so that concurrent, smaller query requests can be processed through the dynamic-batching index. The test fixture constructs an upstream index and then initializes `dynamic_batching::index` with the upstream index, upstream search parameters, and dynamic-batching parameters including `k`, `max_batch_size`, `n_queues`, and `conservative_dispatch`. [cpp/tests/neighbors/dynamic_batching.cuh:92-105](), [cpp/tests/neighbors/dynamic_batching.cuh:121-137]()

The test compares direct upstream search over all queries with dynamic-batching search under concurrent request conditions. It creates a CUDA stream pool and per-thread copies of `raft::resources`, assigns a separate stream to each resource, and issues requests using multiple minibatch sizes. The excerpt shows the test setup and beginning of this request-generation path; it does not include the remainder of the test helper. [cpp/tests/neighbors/dynamic_batching.cuh:139-165]()

The implementation detail header contains helpers for cooperative wait loops: `local_waiter` begins with short non-sleeping iterations, then yields, and subsequently sleeps for an increasing duration. It also defines a move-only `cuda_event` wrapper and helpers that create views into slices of 2D and 3D mdspans. These are implementation utilities; the supplied excerpt does not include the complete batching queue and dispatch logic. [cpp/src/neighbors/detail/dynamic_batching.cuh:42-77](), [cpp/src/neighbors/detail/dynamic_batching.cuh:79-104](), [cpp/src/neighbors/detail/dynamic_batching.cuh:121-148]()

**Dynamic-Batching Code-Space Architecture**

```mermaid
graph TD
    UpstreamBuild["UpstreamBuildF"] --> UpstreamIndex["upstream_type index"]
    UpstreamIndex --> DynamicIndex["dynamic_batching::index"]
    Params["dynamic_batching::index_params"] --> DynamicIndex
    Request["query request"] --> Search["dynamic_batching::search"]
    Search --> Queues["n_queues and max_batch_size"]
    Queues --> UpstreamSearch["UpstreamSearchF"]
    UpstreamSearch --> Results["neighbors and distances"]
    Resources["raft::resources with per-request CUDA streams"] --> Search
```

Sources: [cpp/tests/neighbors/dynamic_batching.cuh:56-68](), [cpp/tests/neighbors/dynamic_batching.cuh:92-105](), [cpp/tests/neighbors/dynamic_batching.cuh:121-159](), [cpp/src/neighbors/detail/dynamic_batching.cuh:154-170]()

### Dynamic-batching test coverage

The CAGRA dynamic-batching tests instantiate the common fixture for float and unsigned-byte data. The fixture’s CAGRA builder creates a padded dataset view, builds a CAGRA index, and updates the index with that dataset. Parameterized tests exercise `SINGLE_CTA`, `MULTI_CTA`, and `MULTI_KERNEL` upstream search configurations. [cpp/tests/neighbors/dynamic_batching/test_cagra.cu:17-41](), [cpp/tests/neighbors/dynamic_batching/test_cagra.cu:52-89]()

A separate error-propagation test deliberately configures CAGRA with `itopk_size < k`, causing upstream search failure, then checks that each asynchronous request reports an exception rather than waiting indefinitely. [cpp/tests/neighbors/dynamic_batching/test_cagra.cu:95-165]()

Sources: [cpp/tests/neighbors/dynamic_batching/test_cagra.cu:17-41](), [cpp/tests/neighbors/dynamic_batching/test_cagra.cu:52-89](), [cpp/tests/neighbors/dynamic_batching/test_cagra.cu:95-165]()

---

# Page: Clustering & Preprocessing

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

# Page: K-Means Clustering

# K-Means Clustering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/include/cuvs/cluster/kmeans.h](c/include/cuvs/cluster/kmeans.h)
- [c/include/cuvs/cluster/mg_kmeans.h](c/include/cuvs/cluster/mg_kmeans.h)
- [c/src/cluster/kmeans.cpp](c/src/cluster/kmeans.cpp)
- [c/src/cluster/mg_kmeans.cpp](c/src/cluster/mg_kmeans.cpp)
- [c/tests/cluster/kmeans_c.cu](c/tests/cluster/kmeans_c.cu)
- [c/tests/cluster/kmeans_mg_c.cu](c/tests/cluster/kmeans_mg_c.cu)
- [cpp/include/cuvs/cluster/kmeans.hpp](cpp/include/cuvs/cluster/kmeans.hpp)
- [cpp/src/cluster/detail/kmeans.cuh](cpp/src/cluster/detail/kmeans.cuh)
- [cpp/src/cluster/detail/kmeans_balanced.cuh](cpp/src/cluster/detail/kmeans_balanced.cuh)
- [cpp/src/cluster/detail/kmeans_common.cuh](cpp/src/cluster/detail/kmeans_common.cuh)
- [cpp/src/cluster/detail/kmeans_mg.cuh](cpp/src/cluster/detail/kmeans_mg.cuh)
- [cpp/src/cluster/detail/kmeans_mg_batched_init.cuh](cpp/src/cluster/detail/kmeans_mg_batched_init.cuh)
- [cpp/src/cluster/detail/minClusterDistanceCompute.cu](cpp/src/cluster/detail/minClusterDistanceCompute.cu)
- [cpp/src/cluster/kmeans.cuh](cpp/src/cluster/kmeans.cuh)
- [cpp/src/cluster/kmeans_balanced.cuh](cpp/src/cluster/kmeans_balanced.cuh)
- [cpp/src/cluster/kmeans_balanced_fit_float.cu](cpp/src/cluster/kmeans_balanced_fit_float.cu)
- [cpp/src/cluster/kmeans_balanced_fit_half.cu](cpp/src/cluster/kmeans_balanced_fit_half.cu)
- [cpp/src/cluster/kmeans_balanced_fit_int8.cu](cpp/src/cluster/kmeans_balanced_fit_int8.cu)
- [cpp/src/cluster/kmeans_balanced_fit_predict_float.cu](cpp/src/cluster/kmeans_balanced_fit_predict_float.cu)
- [cpp/src/cluster/kmeans_balanced_fit_predict_int8.cu](cpp/src/cluster/kmeans_balanced_fit_predict_int8.cu)
- [cpp/src/cluster/kmeans_balanced_fit_uint8.cu](cpp/src/cluster/kmeans_balanced_fit_uint8.cu)
- [cpp/src/cluster/kmeans_balanced_predict_float.cu](cpp/src/cluster/kmeans_balanced_predict_float.cu)
- [cpp/src/cluster/kmeans_balanced_predict_int8.cu](cpp/src/cluster/kmeans_balanced_predict_int8.cu)
- [cpp/src/cluster/kmeans_cluster_cost.cu](cpp/src/cluster/kmeans_cluster_cost.cu)
- [cpp/src/cluster/kmeans_fit_double.cu](cpp/src/cluster/kmeans_fit_double.cu)
- [cpp/src/cluster/kmeans_fit_float.cu](cpp/src/cluster/kmeans_fit_float.cu)
- [cpp/src/cluster/kmeans_impl.cuh](cpp/src/cluster/kmeans_impl.cuh)
- [cpp/src/distance/detail/fused_distance_nn.cuh](cpp/src/distance/detail/fused_distance_nn.cuh)
- [cpp/src/distance/detail/fused_distance_nn/cutile/fused_1nn_tile.cu](cpp/src/distance/detail/fused_distance_nn/cutile/fused_1nn_tile.cu)
- [cpp/src/distance/fused_distance_nn-inl.cuh](cpp/src/distance/fused_distance_nn-inl.cuh)
- [cpp/src/distance/top_1_nn.cu](cpp/src/distance/top_1_nn.cu)
- [cpp/src/distance/top_1_nn.cuh](cpp/src/distance/top_1_nn.cuh)
- [cpp/tests/cluster/cluster_cost.cu](cpp/tests/cluster/cluster_cost.cu)
- [cpp/tests/cluster/kmeans.cu](cpp/tests/cluster/kmeans.cu)
- [cpp/tests/cluster/kmeans_predict_batching.cu](cpp/tests/cluster/kmeans_predict_batching.cu)
- [cpp/tests/neighbors/distance_nn.cu](cpp/tests/neighbors/distance_nn.cu)
- [fern/pages/c_api/c-api-cluster-kmeans.md](fern/pages/c_api/c-api-cluster-kmeans.md)
- [fern/pages/c_api/c-api-cluster-mg-kmeans.md](fern/pages/c_api/c-api-cluster-mg-kmeans.md)
- [fern/pages/python_api/python-api-cluster-kmeans.md](fern/pages/python_api/python-api-cluster-kmeans.md)
- [python/cuvs/cuvs/cluster/kmeans/kmeans.pxd](python/cuvs/cuvs/cluster/kmeans/kmeans.pxd)
- [python/cuvs/cuvs/cluster/kmeans/kmeans.pyx](python/cuvs/cuvs/cluster/kmeans/kmeans.pyx)
- [python/cuvs/cuvs/cluster/mg/kmeans/kmeans.pxd](python/cuvs/cuvs/cluster/mg/kmeans/kmeans.pxd)
- [python/cuvs/cuvs/cluster/mg/kmeans/kmeans.pyx](python/cuvs/cuvs/cluster/mg/kmeans/kmeans.pyx)

</details>



## Purpose and Scope
K-Means is a fundamental clustering algorithm used throughout cuVS for data partitioning, vector quantization, and as a core building block for inverted file (IVF) index structures. cuVS provides multiple GPU-accelerated implementations tailored to diverse hardware constraints and workflow requirements: standard Lloyd's algorithm, balanced K-Means (used internally by IVF for load balancing), multi-GPU clustering, and auto-find-k, exposed via C++ templates, a stable C ABI, and Python bindings.

Sources: [cpp/include/cuvs/cluster/kmeans.hpp:1-21](), [c/include/cuvs/cluster/kmeans.h:1-20]()

---

## Architecture Overview

The cuVS K-Means subsystem builds upon RAFT linear algebra and distance primitives. It accepts GPU-resident or host-resident datasets (`raft::device_matrix_view` and `raft::host_matrix_view`), managing temporary memory using `rmm::device_uvector` and RMM asynchronous memory resources.

### System Components & Code Mapping
The following diagram maps the high-level clustering interfaces to their internal C++ and execution-level code entities, bridging natural language concepts to concrete code symbols.

```mermaid
graph TD
    subgraph "API_Layer"
        C_API["cuvsKMeansFit (c/include/cuvs/cluster/kmeans.h)"]
        CPP_API["cuvs::cluster::kmeans::fit (cpp/src/cluster/kmeans.cuh)"]
        PY_API["KMeans.fit (python/cuvs/cuvs/cluster/kmeans/kmeans.pxd)"]
    end

    subgraph "Logic_Implementation_Layer"
        C_IMPL["_fit (c/src/cluster/kmeans.cpp)"]
        FIT_CORE["cuvs::cluster::kmeans::mg::detail::mnmg_fit"]
        BALANCED_CORE["cuvs::cluster::kmeans::detail::predict_core"]
    end

    subgraph "Execution_Primitives"
        INIT_PP["kmeansPlusPlus (cpp/src/cluster/detail/kmeans.cuh)"]
        INIT_RND["initRandom (cpp/src/cluster/detail/kmeans.cuh)"]
        COUNT_LABELS["countLabels (cpp/src/cluster/detail/kmeans_common.cuh)"]
    end

    PY_API --> C_API
    C_API --> C_IMPL
    C_IMPL --> CPP_API
    CPP_API --> FIT_CORE
    CPP_API --> BALANCED_CORE
    CPP_API --> INIT_PP
    CPP_API --> INIT_RND
    INIT_PP --> COUNT_LABELS
```
Sources: [cpp/include/cuvs/cluster/kmeans.hpp:81-88](), [cpp/src/cluster/detail/kmeans.cuh:63-112](), [c/src/cluster/kmeans.cpp:45-141](), [python/cuvs/cuvs/cluster/kmeans/kmeans.pxd:46-52]()

---

## Implementation Details

### Standard K-Means
Standard K-Means executes Lloyd's iterative refinement loop, supporting `InitMethod::KMeansPlusPlus`, `InitMethod::Random`, and user-supplied initial centers via `InitMethod::Array` [cpp/include/cuvs/cluster/kmeans.hpp:69-86](). 

*   **Fused Distance Kernels**: To optimize memory bandwidth, distance-reduction kernels are dispatched via optimized primitives like `fusedDistanceNN` [cpp/src/distance/fused_distance_nn-inl.cuh:83-100]() and `minClusterDistanceCompute` [cpp/src/cluster/detail/kmeans.cuh:83-96]().
*   **Tiled Computation**: `batch_samples` and `batch_centroids` parameterize 1-Nearest-Neighbor distance matrix tiling to cap temporary memory consumption [cpp/include/cuvs/cluster/kmeans.hpp:143-156]().

Sources: [cpp/include/cuvs/cluster/kmeans.hpp:69-156](), [cpp/src/cluster/detail/kmeans.cuh:83-96](), [cpp/src/distance/fused_distance_nn-inl.cuh:83-100]()

### Balanced K-Means
Balanced K-Means enforces uniform cluster sizes, which prevents search bottlenecks in IVF-based indices. It relies on hierarchical rebalancing parameters and prediction logic implemented via `predict_core` [cpp/src/cluster/detail/kmeans_balanced.cuh:135-148]() to compute assignments and update clusters under cardinality constraints.

Sources: [cpp/src/cluster/detail/kmeans_balanced.cuh:57-148]()

### Multi-GPU Clustering (MNMG / SNMG)
Multi-GPU clustering (`mnmg_fit`) coordinates execution across multiple ranks using NCCL or RAFT communication primitives [cpp/src/cluster/detail/kmeans_mg.cuh:107-141](). Each rank processes local data partitions (`X_parts`) and sample weights (`sample_weight_parts`), performing local reductions followed by collective `AllReduce` operations for centroid updates, convergence checks, and inertia computation [cpp/src/cluster/detail/kmeans_mg.cuh:107-118]().

### Multi-GPU Initialization Data Flow
```mermaid
graph LR
    subgraph "Rank0_Root"
        R0_INIT["initRandom / kmeansPlusPlus"]
        R0_BCAST["Broadcast Centroids via NCCL"]
    end
    subgraph "RankN_Worker"
        RN_RECV["Receive Centroids"]
        RN_DIST["minClusterDistanceCompute"]
        RN_REDUCE["AllReduce Partial Sums"]
    end
    R0_BCAST --> RN_RECV
    RN_RECV --> RN_DIST
    RN_DIST --> RN_REDUCE
    RN_REDUCE -->|Updated Centroids| R0_INIT
```
Sources: [cpp/src/cluster/detail/kmeans.cuh:63-112](), [cpp/src/cluster/detail/kmeans_mg.cuh:107-141]()

---

## API Reference

### C++ API
Configured via `cuvs::cluster::kmeans::params` and executed via `cuvs::cluster::kmeans::fit` / `cuvs::cluster::kmeans::predict` [cpp/include/cuvs/cluster/kmeans.hpp:69-158](), [cpp/src/cluster/kmeans.cuh:74-80]().

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `n_clusters` | `int` | Number of clusters to form (default: `8`) [cpp/include/cuvs/cluster/kmeans.hpp:91]() |
| `init` | `InitMethod` | Initialization strategy: `KMeansPlusPlus`, `Random`, or `Array` [cpp/include/cuvs/cluster/kmeans.hpp:101]() |
| `max_iter` | `int` | Maximum Lloyd iterations per run (default: `300`) [cpp/include/cuvs/cluster/kmeans.hpp:106]() |
| `tol` | `double` | Relative tolerance for inertia convergence (default: `1e-4`) [cpp/include/cuvs/cluster/kmeans.hpp:111]() |
| `metric` | `DistanceType` | Distance metric (e.g., `L2Expanded`, `InnerProduct`) [cpp/include/cuvs/cluster/kmeans.hpp:28]() |

Sources: [cpp/include/cuvs/cluster/kmeans.hpp:23-158](), [cpp/src/cluster/kmeans.cuh:74-80]()

### C API
The C API exposes a stable ABI using `cuvsResources_t`, `cuvsKMeansParams_t`, and DLPack `DLManagedTensor` structures [c/include/cuvs/cluster/kmeans.h:45-131]().

*   `cuvsKMeansParamsCreate` / `cuvsKMeansParamsDestroy`: Parameter lifecycle management [c/include/cuvs/cluster/kmeans.h:139-147]().
*   `cuvsKMeansFit`: Computes cluster centroids from training data `X` [c/include/cuvs/cluster/kmeans.h:182-188]().
*   `cuvsKMeansPredict`: Assigns new samples to nearest centroids [c/include/cuvs/cluster/kmeans.h:209-217]().

Sources: [c/include/cuvs/cluster/kmeans.h:45-217]()

### Python API
Wrapped via Cython in `cuvs.cluster.kmeans`, accepting any array container supporting `__cuda_array_interface__` or NumPy [python/cuvs/cuvs/cluster/kmeans/kmeans.pxd:1-67]().

Sources: [python/cuvs/cuvs/cluster/kmeans/kmeans.pxd:1-67]()

---

## Internal Functions and Utilities

| Function / Class | File Path | Role |
| :--- | :--- | :--- |
| `kmeansPlusPlus` | `cpp/src/cluster/detail/kmeans.cuh:137` | Scalable K-Means++ seeding algorithm |
| `initRandom` | `cpp/src/cluster/detail/kmeans.cuh:111` | Uniform random centroid sampling |
| `countLabels` | `cpp/src/cluster/detail/kmeans_common.cuh:138` | Histogram computation using `cub::DeviceHistogram` |
| `mnmg_fit` | `cpp/src/cluster/detail/kmeans_mg.cuh:107` | Multi-GPU distributed K-Means fit coordination |
| `predict_core` | `cpp/src/cluster/detail/kmeans_balanced.cuh:135` | Balanced K-Means cluster label prediction |

Sources: [cpp/src/cluster/detail/kmeans.cuh:111-137](), [cpp/src/cluster/detail/kmeans_common.cuh:138-176](), [cpp/src/cluster/detail/kmeans_balanced.cuh:135-148](), [cpp/src/cluster/detail/kmeans_mg.cuh:107-118]()

---

# Page: Agglomerative Clustering & Graph Connectivity

# Agglomerative Clustering & Graph Connectivity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/include/cuvs/cluster/agglomerative.hpp](cpp/include/cuvs/cluster/agglomerative.hpp)
- [cpp/include/cuvs/cluster/spectral.hpp](cpp/include/cuvs/cluster/spectral.hpp)
- [cpp/include/cuvs/preprocessing/spectral_embedding.hpp](cpp/include/cuvs/preprocessing/spectral_embedding.hpp)
- [cpp/src/cluster/detail/mst.cuh](cpp/src/cluster/detail/mst.cuh)
- [cpp/src/cluster/detail/single_linkage.cuh](cpp/src/cluster/detail/single_linkage.cuh)
- [cpp/src/cluster/detail/spectral.cuh](cpp/src/cluster/detail/spectral.cuh)
- [cpp/src/cluster/single_linkage_float.cu](cpp/src/cluster/single_linkage_float.cu)
- [cpp/src/cluster/spectral.cu](cpp/src/cluster/spectral.cu)
- [cpp/src/preprocessing/spectral/detail/spectral_embedding.cuh](cpp/src/preprocessing/spectral/detail/spectral_embedding.cuh)
- [cpp/src/preprocessing/spectral/spectral_embedding.cu](cpp/src/preprocessing/spectral/spectral_embedding.cu)
- [cpp/src/sparse/neighbors/cross_component_nn.cuh](cpp/src/sparse/neighbors/cross_component_nn.cuh)
- [cpp/src/sparse/neighbors/detail/cross_component_nn.cuh](cpp/src/sparse/neighbors/detail/cross_component_nn.cuh)
- [cpp/tests/cluster/connect_knn.cu](cpp/tests/cluster/connect_knn.cu)
- [cpp/tests/cluster/linkage.cu](cpp/tests/cluster/linkage.cu)
- [cpp/tests/cluster/spectral.cu](cpp/tests/cluster/spectral.cu)
- [cpp/tests/distance/distance_base.cuh](cpp/tests/distance/distance_base.cuh)
- [cpp/tests/sparse/neighbors/cross_component_nn.cu](cpp/tests/sparse/neighbors/cross_component_nn.cu)

</details>



## Purpose and scope

This page covers cuVS single-linkage agglomerative clustering, MST-based connectivity for sparse KNN graphs, cross-component nearest-neighbor search, and spectral embedding and clustering APIs. It focuses on the C++ interfaces and implementation paths represented in the cited files. [cpp/include/cuvs/cluster/agglomerative.hpp:31-85](), [cpp/include/cuvs/cluster/spectral.hpp:17-90](), [cpp/include/cuvs/preprocessing/spectral_embedding.hpp:20-83]()

Sources: [cpp/include/cuvs/cluster/agglomerative.hpp:31-85](), [cpp/include/cuvs/cluster/spectral.hpp:17-90](), [cpp/include/cuvs/preprocessing/spectral_embedding.hpp:20-83]()

## Single-Linkage Agglomerative Clustering

Single linkage defines cluster-to-cluster distance by the nearest pair of points across the two clusters. The public `cuvs::cluster::agglomerative::single_linkage` API accepts a row-major device matrix, output dendrogram and labels, a distance metric, and a requested cluster count. It supports two linkage strategies through `cuvs::cluster::agglomerative::Linkage`. [cpp/include/cuvs/cluster/agglomerative.hpp:31-47](), [cpp/include/cuvs/cluster/agglomerative.hpp:58-85]()

### Linkage Construction Strategies

`Linkage::PAIRWISE` uses a pairwise distance matrix and is documented as a fast option for relatively small datasets, with a stated example scale of roughly 50,000 points. `Linkage::KNN_GRAPH` builds a KNN graph and can add edges if the graph’s MST computation produces a forest instead of one connected tree; it is documented as the strategy that scales to larger datasets. [cpp/include/cuvs/cluster/agglomerative.hpp:31-47]()

The public API’s optional `c` parameter controls KNN graph construction. The header describes the neighbor count as indirectly controlled by `c`; its parameter documentation gives `k = log(n) + c`, while the file-level constant comment describes the default in terms of `sqrt(n) + c`. Treat those comments as differing descriptions rather than a single unambiguous formula. The default value is `DEFAULT_CONST_C`, which is 15. [cpp/include/cuvs/cluster/agglomerative.hpp:22-23](), [cpp/include/cuvs/cluster/agglomerative.hpp:69-85](), [cpp/include/cuvs/cluster/agglomerative.hpp:89-100]()

| Strategy or parameter | Role |
|---|---|
| `Linkage::PAIRWISE` | Full pairwise-distance input to the MST; intended for smaller datasets. [cpp/include/cuvs/cluster/agglomerative.hpp:31-39]() |
| `Linkage::KNN_GRAPH` | Sparse KNN-graph input; can add edges when needed to connect components. [cpp/include/cuvs/cluster/agglomerative.hpp:41-47]() |
| `linkage_graph_params::distance_params` | Selects `dist_type` and carries `c` for regular distance-based graph construction. [cpp/include/cuvs/cluster/agglomerative.hpp:89-100]() |
| `linkage_graph_params::mutual_reachability_params` | Carries `min_samples`, `alpha`, and `all_neighbors_params` for mutual-reachability graph construction. [cpp/include/cuvs/cluster/agglomerative.hpp:102-139]() |

Sources: [cpp/include/cuvs/cluster/agglomerative.hpp:22-47](), [cpp/include/cuvs/cluster/agglomerative.hpp:58-100](), [cpp/include/cuvs/cluster/agglomerative.hpp:102-139]()

### Data Flow: From Vectors to Dendrogram

The implementation’s linkage-building paths include KNN construction, sparse graph preparation, MST computation, and dendrogram construction. In the mutual-reachability path, `build_mr_linkage` obtains neighbor indices and distances through `cuvs::neighbors::all_neighbors::build`, symmetrizes the graph, converts sorted COO rows to CSR offsets, and calls `detail::build_sorted_mst`. It then invokes `detail::build_dendrogram_host` on the MST edges. [cpp/src/cluster/detail/single_linkage.cuh:47-59](), [cpp/src/cluster/detail/single_linkage.cuh:64-95](), [cpp/src/cluster/detail/single_linkage.cuh:106-145]()

The public float API dispatches to a `detail::single_linkage` specialization based on whether the requested strategy is `KNN_GRAPH` or `PAIRWISE`. The helper `build_linkage` separately dispatches between `distance_params` and `mutual_reachability_params`; the mutual-reachability branch requires caller-provided core-distance storage sized to the number of input rows. [cpp/src/cluster/single_linkage_float.cu:14-31](), [cpp/src/cluster/single_linkage_float.cu:34-88]()

**Agglomerative clustering: API concepts mapped to implementation entities**

```mermaid
flowchart LR
    Input["Input vectors: X"] --> API["cuvs::cluster::agglomerative::single_linkage"]
    API --> Strategy{"Linkage"}
    Strategy --> Pairwise["Linkage::PAIRWISE"]
    Strategy --> KNN["Linkage::KNN_GRAPH"]
    Pairwise --> Dispatch["detail::single_linkage"]
    KNN --> Dispatch
    Dispatch --> Build["detail::build_dist_linkage or detail::build_mr_linkage"]
    Build --> MST["detail::build_sorted_mst"]
    MST --> Dendrogram["detail::build_dendrogram_host"]
    Dendrogram --> Outputs["dendrogram, labels, optional distances"]
```

Sources: [cpp/include/cuvs/cluster/agglomerative.hpp:31-85](), [cpp/src/cluster/single_linkage_float.cu:14-31](), [cpp/src/cluster/single_linkage_float.cu:34-88](), [cpp/src/cluster/detail/single_linkage.cuh:47-59](), [cpp/src/cluster/detail/single_linkage.cuh:122-145]()

## Graph Connectivity & Cross-Component NN

A sparse KNN graph can yield an MST result that is a forest. `detail::connect_knn_graph` addresses this case by calling `cuvs::sparse::neighbors::cross_component_nn` with the input vectors and MST color labels. It converts the returned COO edges to CSR and invokes the MST solver again using the original colors. [cpp/src/cluster/detail/mst.cuh:100-111](), [cpp/src/cluster/detail/mst.cuh:113-159]()

The implementation uses default row and column batch sizes of 4096 and 16, respectively, capped by the input dimensions. These batches are passed to `cross_component_nn` along with a reduction operator. For mutual-reachability linkage, `MutualReachabilityFixConnectivitiesRedOp` incorporates core distances into the candidate edge weight; the regular `FixConnectivitiesRedOp` selects by the candidate distance. [cpp/src/cluster/detail/mst.cuh:126-141](), [cpp/src/sparse/neighbors/detail/cross_component_nn.cuh:53-99](), [cpp/src/sparse/neighbors/detail/cross_component_nn.cuh:102-148]()

`mst_edge_less` sorts MST edge tuples by weight first. For equal weights, it orders using canonicalized endpoint pairs and then the original source and destination, providing deterministic ordering within equal-weight buckets. `sort_mst_edges` applies this comparator to zipped source, destination, and weight arrays. [cpp/src/cluster/detail/mst.cuh:34-76]()

**Cross-component connectivity: algorithm concepts mapped to code entities**

```mermaid
flowchart LR
    Graph["KNN graph: COO / CSR"] --> MST["raft::sparse::solver::mst"]
    MST --> Colors["color component labels"]
    Colors --> CCNN["cuvs::sparse::neighbors::cross_component_nn"]
    Vectors["X: device vectors"] --> CCNN
    CCNN --> Edges["connected_edges: COO"]
    Edges --> CSR["sorted_coo_to_csr"]
    CSR --> Retry["raft::sparse::solver::mst with original colors"]
    Retry --> Updated["updated MST edge list"]
    Updated --> Sort["sort_mst_edges"]
```

Sources: [cpp/src/cluster/detail/mst.cuh:34-76](), [cpp/src/cluster/detail/mst.cuh:100-159](), [cpp/src/sparse/neighbors/detail/cross_component_nn.cuh:45-99]()

### Mutual Reachability Linkage

`build_mr_linkage` constructs a mutual-reachability graph for density-aware hierarchical clustering. It asks `all_neighbors::build` for neighbor indices, distances, and core distances; symmetrizes the neighbor data into a COO graph; and replaces self-loop values with the maximum representable distance before MST construction. [cpp/src/cluster/detail/single_linkage.cuh:64-91](), [cpp/src/cluster/detail/single_linkage.cuh:93-114]()

The MST reduction operator evaluates a candidate edge using the maximum of the two endpoints’ core distances and the edge’s distance. This same reduction operator is passed to `build_sorted_mst`, so connectivity repair can use mutual-reachability weights as well. The helper API’s `mutual_reachability_params` includes `min_samples`, `alpha`, and `all_neighbors_params`; `alpha` is documented as disabling its weighting when set to 1.0. [cpp/src/sparse/neighbors/detail/cross_component_nn.cuh:102-148](), [cpp/src/cluster/detail/single_linkage.cuh:116-136](), [cpp/include/cuvs/cluster/agglomerative.hpp:102-139]()

Sources: [cpp/include/cuvs/cluster/agglomerative.hpp:102-139](), [cpp/src/cluster/detail/single_linkage.cuh:64-136](), [cpp/src/sparse/neighbors/detail/cross_component_nn.cuh:102-148]()

## Spectral Clustering & Embedding

Spectral embedding computes coordinates from graph-Laplacian eigenvectors. The preprocessing API provides overloads for a dense row-major dataset and for a precomputed COO connectivity graph. The output is a column-major embedding matrix. [cpp/include/cuvs/preprocessing/spectral_embedding.hpp:76-83](), [cpp/include/cuvs/preprocessing/spectral_embedding.hpp:118-121](), [cpp/include/cuvs/preprocessing/spectral_embedding.hpp:123-173]()

### Spectral Embedding Pipeline

The dense-data path constructs a KNN connectivity graph, while the precomputed-graph path starts from the supplied COO matrix. The implementation then creates a normalized or unnormalized Laplacian and computes eigenpairs with RAFT’s Lanczos solver. [cpp/src/preprocessing/spectral/detail/spectral_embedding.cuh:118-131](), [cpp/src/preprocessing/spectral/detail/spectral_embedding.cuh:133-153]()

`create_laplacian` selects `laplacian_normalized` or `compute_graph_laplacian` according to `norm_laplacian`, then negates the resulting sparse matrix elements. `compute_eigenpairs` configures the Lanczos solver with `n_components`, a tolerance, a seed, and a derived `ncv`; it requests `LANCZOS_WHICH::LA`. If normalized Laplacian mode is enabled, it scales eigenvectors using the diagonal. It then optionally drops the first component and gathers the selected columns into the output embedding. [cpp/src/preprocessing/spectral/detail/spectral_embedding.cuh:31-51](), [cpp/src/preprocessing/spectral/detail/spectral_embedding.cuh:54-116]()

The spectral embedding parameters include `n_components`, `n_neighbors`, `norm_laplacian`, `drop_first`, `tolerance`, and an optional random seed. The API documentation describes `drop_first` as useful for discarding the constant first eigenvector in normalized mode. [cpp/include/cuvs/preprocessing/spectral_embedding.hpp:20-69]()

### Spectral Clustering API

`cuvs::cluster::spectral::fit_predict` accepts either a sparse COO connectivity graph or, for the float overload, a dense row-major dataset. The graph overloads accept float or double graph values and write integer cluster labels. The dense overload is documented as constructing the connectivity graph using KNN. [cpp/include/cuvs/cluster/spectral.hpp:54-90](), [cpp/include/cuvs/cluster/spectral.hpp:92-161]()

The clustering parameters include `n_clusters`, `n_components`, `n_init`, `n_neighbors`, `tolerance`, and an RNG state. The header’s example constructs a graph with `spectral_embedding::helpers::create_connectivity_graph` and passes it to `fit_predict`; the implementation of the high-level clustering internals is not shown in the supplied files. [cpp/include/cuvs/cluster/spectral.hpp:23-43](), [cpp/include/cuvs/cluster/spectral.hpp:63-85]()

| Code entity | Role |
|---|---|
| `cuvs::preprocessing::spectral_embedding::params` | Controls embedding dimension, neighbor count, Laplacian normalization, first-component dropping, tolerance, and seed. [cpp/include/cuvs/preprocessing/spectral_embedding.hpp:28-69]() |
| `detail::create_connectivity_graph` | Allocates neighbor index and distance matrices and configures `all_neighbors` graph construction for the dataset. [cpp/src/preprocessing/spectral/detail/spectral_embedding.cuh:133-153]() |
| `detail::create_laplacian` | Chooses normalized or unnormalized sparse Laplacian construction and negates its elements. [cpp/src/preprocessing/spectral/detail/spectral_embedding.cuh:31-52]() |
| `detail::compute_eigenpairs` | Configures and calls Lanczos, applies optional normalized-mode scaling, and gathers embedding columns. [cpp/src/preprocessing/spectral/detail/spectral_embedding.cuh:54-116]() |
| `cuvs::cluster::spectral::fit_predict` | Public API for producing labels from a graph or dense input. [cpp/include/cuvs/cluster/spectral.hpp:54-90](), [cpp/include/cuvs/cluster/spectral.hpp:130-161]() |

**Spectral pipeline: API concepts mapped to implementation entities**

```mermaid
flowchart LR
    Dense["dataset: row-major device matrix"] --> GraphBuild["detail::create_connectivity_graph"]
    GraphBuild --> AllNeighbors["cuvs::neighbors::all_neighbors::all_neighbors_params"]
    AllNeighbors --> COO["connectivity_graph: device COO"]
    Precomputed["precomputed connectivity_graph: device COO"] --> COO
    COO --> Laplacian["detail::create_laplacian"]
    Laplacian --> Eigenpairs["detail::compute_eigenpairs"]
    Eigenpairs --> Lanczos["raft::sparse::solver::lanczos_compute_eigenpairs"]
    Lanczos --> Embedding["column-major embedding"]
    Embedding --> FitPredict["cuvs::cluster::spectral::fit_predict"]
    FitPredict --> Labels["cluster labels"]
```

Sources: [cpp/include/cuvs/preprocessing/spectral_embedding.hpp:28-69](), [cpp/include/cuvs/preprocessing/spectral_embedding.hpp:76-83](), [cpp/src/preprocessing/spectral/detail/spectral_embedding.cuh:31-51](), [cpp/src/preprocessing/spectral/detail/spectral_embedding.cuh:54-131](), [cpp/src/preprocessing/spectral/detail/spectral_embedding.cuh:133-153](), [cpp/include/cuvs/cluster/spectral.hpp:54-90](), [cpp/include/cuvs/cluster/spectral.hpp:130-161]()

---

# Page: Vector Preprocessing & Quantization

# Vector Preprocessing & Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/src/preprocessing/quantize/binary.cpp](c/src/preprocessing/quantize/binary.cpp)
- [cpp/include/cuvs/core/dataset/binary.hpp](cpp/include/cuvs/core/dataset/binary.hpp)
- [cpp/include/cuvs/neighbors/ivf_binary.hpp](cpp/include/cuvs/neighbors/ivf_binary.hpp)
- [cpp/include/cuvs/preprocessing/quantize/binary.hpp](cpp/include/cuvs/preprocessing/quantize/binary.hpp)
- [cpp/include/cuvs/preprocessing/quantize/pq.hpp](cpp/include/cuvs/preprocessing/quantize/pq.hpp)
- [cpp/src/neighbors/detail/cagra/graph_shared.cu](cpp/src/neighbors/detail/cagra/graph_shared.cu)
- [cpp/src/neighbors/detail/promoted_i4_warp_mma.cuh](cpp/src/neighbors/detail/promoted_i4_warp_mma.cuh)
- [cpp/src/neighbors/detail/vpq_dataset.cuh](cpp/src/neighbors/detail/vpq_dataset.cuh)
- [cpp/src/neighbors/ivf_binary/ivf_binary.cu](cpp/src/neighbors/ivf_binary/ivf_binary.cu)
- [cpp/src/neighbors/ivf_binary/ivf_binary_build.cuh](cpp/src/neighbors/ivf_binary/ivf_binary_build.cuh)
- [cpp/src/neighbors/ivf_binary_index.cpp](cpp/src/neighbors/ivf_binary_index.cpp)
- [cpp/src/preprocessing/quantize/bbq.cu](cpp/src/preprocessing/quantize/bbq.cu)
- [cpp/src/preprocessing/quantize/detail/bbq_distance.cuh](cpp/src/preprocessing/quantize/detail/bbq_distance.cuh)
- [cpp/src/preprocessing/quantize/detail/binary.cuh](cpp/src/preprocessing/quantize/detail/binary.cuh)
- [cpp/src/preprocessing/quantize/detail/pq.cuh](cpp/src/preprocessing/quantize/detail/pq.cuh)
- [cpp/src/preprocessing/quantize/detail/pq_codepacking.cuh](cpp/src/preprocessing/quantize/detail/pq_codepacking.cuh)
- [cpp/src/preprocessing/quantize/detail/scalar.cuh](cpp/src/preprocessing/quantize/detail/scalar.cuh)
- [cpp/src/preprocessing/quantize/pq.cu](cpp/src/preprocessing/quantize/pq.cu)
- [cpp/tests/neighbors/ann_ivf_binary.cu](cpp/tests/neighbors/ann_ivf_binary.cu)
- [cpp/tests/neighbors/ann_nn_descent_bbq.cuh](cpp/tests/neighbors/ann_nn_descent_bbq.cuh)
- [cpp/tests/preprocessing/binary_quantization.cu](cpp/tests/preprocessing/binary_quantization.cu)
- [cpp/tests/preprocessing/product_quantization.cu](cpp/tests/preprocessing/product_quantization.cu)
- [fern/pages/cpp_api/cpp-api-core-dataset-binary.md](fern/pages/cpp_api/cpp-api-core-dataset-binary.md)
- [fern/pages/cpp_api/cpp-api-neighbors-ivf-binary.md](fern/pages/cpp_api/cpp-api-neighbors-ivf-binary.md)
- [java/cuvs-java/src/test/java/com/nvidia/cuvs/CagraBbqIT.java](java/cuvs-java/src/test/java/com/nvidia/cuvs/CagraBbqIT.java)

</details>



## Purpose and scope

This page covers quantization paths visible in the supplied cuVS implementation: binary quantization, scalar quantization, product quantization (PQ), and VPQ-related training helpers. It also describes the available binary C API bridge. PCA and spectral embedding are in scope for the broader preprocessing area, but the source excerpts supplied here do not include their definitions or implementations; this page therefore does not characterize their behavior.

Sources: [cpp/src/preprocessing/quantize/detail/binary.cuh:24-45](), [cpp/src/preprocessing/quantize/detail/scalar.cuh:22-42](), [cpp/src/preprocessing/quantize/detail/pq.cuh:20-30](), [c/src/preprocessing/quantize/binary.cpp:95-121]()

---

## Dimensionality Reduction

### Principal Component Analysis (PCA)

PCA is within the requested page scope, but no PCA header, implementation, or binding source was included in the supplied file contents. The available material is insufficient to document its parameters, data flow, or C/Python API accurately.

Sources: No PCA source file was included in the supplied file contents.

### Spectral Embedding

Spectral embedding is within the requested page scope, but no spectral embedding header or implementation was included in the supplied file contents. Its graph construction and eigensolver path cannot be verified from the available sources.

Sources: No spectral embedding source file was included in the supplied file contents.

---

## Vector Quantization

Quantization converts input vectors into compact representations. The supplied implementations cover scalar and binary transforms, PQ codebook training, and bit-level operations used by BBQ-related distance calculations.

Sources: [cpp/src/preprocessing/quantize/detail/scalar.cuh:41-72](), [cpp/src/preprocessing/quantize/detail/binary.cuh:38-105](), [cpp/src/preprocessing/quantize/detail/pq.cuh:75-149](), [cpp/src/preprocessing/quantize/detail/bbq_distance.cuh:24-47]()

### Binary Quantization (BQ)

Binary quantization compares each input component to a threshold and packs the resulting bits into output elements. `binary::params` selects `zero`, `mean`, or `sampling_median` thresholding; mean and sampling-median thresholds are dimension-specific. The quantizer represents either a dimension-only zero-threshold quantizer or a vector of per-dimension thresholds. [cpp/include/cuvs/preprocessing/quantize/binary.hpp:32-47](), [cpp/include/cuvs/preprocessing/quantize/binary.hpp:49-99]()

The GPU `binary_quantization_kernel` assigns vectors to warp lanes, tests input values against the corresponding threshold when one is provided, and packs bits into `pack_t` output. Its shared-memory rearrangement organizes the packed results for stores; the output width is the input dimension rounded up to the number of bits per output element. [cpp/src/preprocessing/quantize/detail/binary.cuh:38-105]()

For half-precision input, `mean_f16_in_f32` accumulates per-dimension sums in `float`, then divides by the number of rows and writes the means back as `half`. [cpp/src/preprocessing/quantize/detail/binary.cuh:107-162]()

| Concern | Code entity | Role |
|---|---|---|
| Threshold selection | `binary::bit_threshold` | Enumerates `zero`, `mean`, and `sampling_median`. [cpp/include/cuvs/preprocessing/quantize/binary.hpp:32-36]() |
| Configuration | `binary::params` | Holds the threshold method and sampling ratio. [cpp/include/cuvs/preprocessing/quantize/binary.hpp:38-47]() |
| Quantizer state | `binary::quantizer` / `quantizer_view` | Owns or views either the dimension-only zero quantizer or a threshold vector. [cpp/include/cuvs/preprocessing/quantize/binary.hpp:49-99](), [cpp/include/cuvs/preprocessing/quantize/binary.hpp:134-168]() |
| Encoding kernel | `binary_quantization_kernel` | Thresholds and bit-packs rows on the GPU. [cpp/src/preprocessing/quantize/detail/binary.cuh:38-105]() |
| Half mean calculation | `mean_f16_in_f32` | Computes per-dimension means using float accumulation. [cpp/src/preprocessing/quantize/detail/binary.cuh:107-162]() |

The C API bridges DLPack tensors to C++ row-major host or device matrix views. `cuvsBinaryQuantizerTrain` selects a C++ input type from the DLPack dtype, maps C threshold values to `binary::bit_threshold`, and stores the trained quantizer behind the opaque handle. Transform dispatch similarly selects the input type and accepts host- or device-accessible input; unsupported memory placement or dtype raises an error through the C exception-translation wrapper. [c/src/preprocessing/quantize/binary.cpp:18-50](), [c/src/preprocessing/quantize/binary.cpp:52-91](), [c/src/preprocessing/quantize/binary.cpp:118-158]()

**Diagram: Binary quantization concepts mapped to implementation entities**

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Input["Input vectors"]
        Threshold["Per-dimension threshold"]
        Packed["Packed binary codes"]
        CInterface["C API caller"]
    end

    subgraph "Code Entity Space"
        Train["binary::train"]
        Transform["binary::transform"]
        Kernel["binary_quantization_kernel"]
        Params["binary::params"]
        Quantizer["binary::quantizer"]
        CTrain["cuvsBinaryQuantizerTrain"]
        CTransform["cuvsBinaryQuantizerTransformWithParams"]
        DLPack["DLManagedTensor"]
    end

    Input --> Train
    Params --> Train
    Train --> Quantizer
    Quantizer --> Transform
    Input --> Transform
    Transform --> Kernel
    Kernel --> Packed
    CInterface --> CTrain
    CTrain --> DLPack
    CTrain --> Train
    CInterface --> CTransform
    CTransform --> DLPack
    CTransform --> Transform
```

Sources: [cpp/include/cuvs/preprocessing/quantize/binary.hpp:32-47](), [cpp/include/cuvs/preprocessing/quantize/binary.hpp:134-168](), [cpp/src/preprocessing/quantize/detail/binary.cuh:38-105](), [c/src/preprocessing/quantize/binary.cpp:18-50](), [c/src/preprocessing/quantize/binary.cpp:52-91](), [c/src/preprocessing/quantize/binary.cpp:118-158]()

### Scalar Quantization (SQ)

Scalar quantization maps values into a selected integer type using a linear scale and offset derived from the training bounds. `quantize_op` clamps values at the integer type’s minimum and maximum when they fall outside the learned input range; its inverse operator maps quantized values back to the input type. [cpp/src/preprocessing/quantize/detail/scalar.cuh:41-72]()

`quantile_min_max` uses a deterministic random state to sample rows, sorts the sampled values with CUB’s `DeviceMergeSort`, and selects lower and upper positions based on the configured quantile. `train` validates that the quantile lies in `(0, 1]`, obtains the bounds, and returns a `scalar::quantizer`. Device and host matrix-view overloads are provided. [cpp/src/preprocessing/quantize/detail/scalar.cuh:74-129](), [cpp/src/preprocessing/quantize/detail/scalar.cuh:131-163]()

`transform` applies `quantize_op` through `raft::linalg::map` to the input matrix and writes the quantized output. [cpp/src/preprocessing/quantize/detail/scalar.cuh:165-175]()

| Stage | Entity | Implementation detail |
|---|---|---|
| Bounds estimation | `quantile_min_max` | Samples rows, sorts the sample, and selects quantile-derived minimum and maximum values. [cpp/src/preprocessing/quantize/detail/scalar.cuh:74-129]() |
| Training | `train` | Checks the quantile range and constructs `scalar::quantizer<T>` from the estimated bounds. [cpp/src/preprocessing/quantize/detail/scalar.cuh:131-163]() |
| Forward/inverse mapping | `quantize_op` | Defines clamped forward quantization and inverse scaling. [cpp/src/preprocessing/quantize/detail/scalar.cuh:41-72]() |
| Matrix encoding | `transform` | Applies the operator elementwise to a device matrix. [cpp/src/preprocessing/quantize/detail/scalar.cuh:165-175]() |

Sources: [cpp/src/preprocessing/quantize/detail/scalar.cuh:41-72](), [cpp/src/preprocessing/quantize/detail/scalar.cuh:74-129](), [cpp/src/preprocessing/quantize/detail/scalar.cuh:131-175]()

### Product Quantization (PQ)

PQ divides vectors into subspaces and trains a codebook for each subspace. The implementation requires the input dimension to be divisible by `pq_dim`; the subspace length is derived from the dimension and number of subspaces. The number of codebook centers is `2^pq_bits`, and training checks that the training-row count is at least that many centers. [cpp/src/preprocessing/quantize/detail/pq.cuh:75-95]()

`train_pq_subspaces` optionally prepares residual training data by subsampling rows, predicting VQ labels, and subtracting the corresponding VQ center from each row. It then copies each subspace into a working matrix and trains that subspace’s PQ centers through `train_pq_centers`. The latter dispatches between balanced K-Means and classic K-Means; the classic path sets the cluster count from the center matrix and uses `L2Expanded`. [cpp/src/preprocessing/quantize/detail/pq.cuh:91-111](), [cpp/src/preprocessing/quantize/detail/pq.cuh:114-148](), [cpp/src/neighbors/detail/vpq_dataset.cuh:76-121]()

`pq::build` is the training implementation entry point shown in the supplied code. The public implementation file provides host and device `build` overloads and `transform` overloads, with explicit instantiation for `float` and `uint8_t` codes. It also provides `inverse_transform` for that instantiation. [cpp/src/preprocessing/quantize/detail/pq.cuh:151-165](), [cpp/src/preprocessing/quantize/pq.cu:14-57]()

The PQ helper maps PQ settings into `cuvs::neighbors::vpq_params`: it carries the bit width, subspace count, VQ center count, K-Means iteration count and type, and point limits; the conversion sets the VQ and PQ training fractions to `1.0`. [cpp/src/preprocessing/quantize/detail/pq.cuh:32-72]()

| Concept | Code entity | Role |
|---|---|---|
| PQ configuration | `cuvs::preprocessing::quantize::pq::params` | Public parameter type used by build and transform entry points. [cpp/src/preprocessing/quantize/detail/pq.cuh:22-30](), [cpp/src/preprocessing/quantize/detail/pq.cuh:75-80]() |
| Training entry | `pq::detail::build` | Builds a quantizer from a row-major dataset view. [cpp/src/preprocessing/quantize/detail/pq.cuh:151-165]() |
| Subspace training | `train_pq_subspaces` | Produces PQ centers by training each subspace. [cpp/src/preprocessing/quantize/detail/pq.cuh:75-149]() |
| K-Means dispatch | `train_pq_centers` | Selects balanced or classic K-Means from the parameter variant. [cpp/src/neighbors/detail/vpq_dataset.cuh:76-121]() |
| VPQ parameter conversion | `to_vpq_params` | Converts PQ configuration to neighbor VPQ configuration. [cpp/src/preprocessing/quantize/detail/pq.cuh:32-72]() |
| Public implementation instantiations | `CUVS_INST_QUANTIZATION` | Defines float input with `uint8_t` code entry points. [cpp/src/preprocessing/quantize/pq.cu:16-57]() |

Sources: [cpp/src/preprocessing/quantize/detail/pq.cuh:22-30](), [cpp/src/preprocessing/quantize/detail/pq.cuh:32-72](), [cpp/src/preprocessing/quantize/detail/pq.cuh:75-149](), [cpp/src/preprocessing/quantize/detail/pq.cuh:151-165](), [cpp/src/neighbors/detail/vpq_dataset.cuh:76-121](), [cpp/src/preprocessing/quantize/pq.cu:14-57]()

**Diagram: PQ/VPQ training concepts mapped to implementation entities**

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Dataset["Training dataset"]
        Coarse["Optional VQ centers"]
        Residuals["Residual or original vectors"]
        Subspaces["PQ subspaces"]
        Codebooks["Subspace codebooks"]
        Encoded["Quantized codes"]
    end

    subgraph "Code Entity Space"
        Build["pq::detail::build"]
        SubspaceTrain["train_pq_subspaces"]
        Predict["predict_vq"]
        KMeans["train_pq_centers"]
        Classic["cuvs::cluster::kmeans::fit"]
        Balanced["kmeans_balanced::helpers::build_clusters"]
        Transform["pq::transform"]
    end

    Dataset --> Build
    Build --> SubspaceTrain
    Dataset --> Predict
    Coarse --> Predict
    Predict --> Residuals
    Dataset --> Residuals
    Residuals --> SubspaceTrain
    SubspaceTrain --> Subspaces
    Subspaces --> KMeans
    KMeans --> Classic
    KMeans --> Balanced
    KMeans --> Codebooks
    Dataset --> Transform
    Codebooks --> Transform
    Transform --> Encoded
```

Sources: [cpp/src/preprocessing/quantize/detail/pq.cuh:75-149](), [cpp/src/preprocessing/quantize/detail/pq.cuh:151-165](), [cpp/src/neighbors/detail/vpq_dataset.cuh:76-121](), [cpp/src/preprocessing/quantize/pq.cu:29-53]()

### Binary BBQ code layouts and distance operations

The supplied BBQ distance helper defines code-layout geometry for packed and transposed representations. `get_code_planes` reports two planes for `transposed_2b`, four for `transposed_4b`, and one for other layouts. The helper also includes a conversion from packed one-bit codes to a four-bit-width representation. [cpp/src/preprocessing/quantize/detail/bbq_distance.cuh:24-76]()

For bit-sliced rows, `code_inner_product_planes` computes cross-plane binary inner products using population counts and weights each plane-pair contribution by `2^(i+j)`. For packed four-bit rows, `code_inner_product_packed_4b` uses `dp4a` for complete words and handles remaining bytes directly. [cpp/src/preprocessing/quantize/detail/bbq_distance.cuh:83-120](), [cpp/src/preprocessing/quantize/detail/bbq_distance.cuh:122-150]()

The ANN test excerpt demonstrates the dataset path used in NN-Descent tests: `quantize_to_device` creates a BBQ dataset, which is passed to `nn_descent::build`; the test compares returned neighbors against a brute-force reference. It also skips packed-four-bit tests on devices below compute capability 7.5. [cpp/tests/neighbors/ann_nn_descent_bbq.cuh:61-77](), [cpp/tests/neighbors/ann_nn_descent_bbq.cuh:85-139]()

Sources: [cpp/src/preprocessing/quantize/detail/bbq_distance.cuh:24-76](), [cpp/src/preprocessing/quantize/detail/bbq_distance.cuh:83-150](), [cpp/tests/neighbors/ann_nn_descent_bbq.cuh:61-77](), [cpp/tests/neighbors/ann_nn_descent_bbq.cuh:85-139]()

---

## Technical Implementation Details

### K-Means in Quantization

PQ center training accepts a K-Means parameter variant. For balanced parameters, `train_pq_centers` sets the metric to `L2Expanded` and calls `kmeans_balanced::helpers::build_clusters`. Otherwise it sets the classic parameter cluster count from the output center matrix, sets `L2Expanded`, and calls `cuvs::cluster::kmeans::fit`. [cpp/src/neighbors/detail/vpq_dataset.cuh:76-121]()

Sources: [cpp/src/neighbors/detail/vpq_dataset.cuh:76-121]()

**Diagram: Quantization data flow**

```mermaid
flowchart LR
    Input["Input dataset"]
    PQBuild["pq::detail::build"]
    VQ["Optional VQ prediction"]
    Residual["Residual training data"]
    Split["train_pq_subspaces"]
    KMeans["train_pq_centers"]
    Centers["PQ centers"]
    Transform["pq::transform"]
    Codes["PQ codes"]
    Inverse["pq::inverse_transform"]
    Reconstructed["Reconstructed vectors"]

    Input --> PQBuild
    PQBuild --> Split
    Input --> VQ
    VQ --> Residual
    Input --> Residual
    Residual --> Split
    Split --> KMeans
    KMeans --> Centers
    Input --> Transform
    Centers --> Transform
    Transform --> Codes
    Codes --> Inverse
    Centers --> Inverse
    Inverse --> Reconstructed
```

Sources: [cpp/src/preprocessing/quantize/detail/pq.cuh:75-149](), [cpp/src/preprocessing/quantize/detail/pq.cuh:151-165](), [cpp/src/preprocessing/quantize/pq.cu:29-53]()

---

# Page: Gaussian Mixture Models & Cluster Statistics

# Gaussian Mixture Models & Cluster Statistics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/include/cuvs/cluster/gmm.hpp](cpp/include/cuvs/cluster/gmm.hpp)
- [cpp/include/cuvs/stats/silhouette_score.hpp](cpp/include/cuvs/stats/silhouette_score.hpp)
- [cpp/include/cuvs/stats/trustworthiness_score.hpp](cpp/include/cuvs/stats/trustworthiness_score.hpp)
- [cpp/src/cluster/detail/gmm_impl.cuh](cpp/src/cluster/detail/gmm_impl.cuh)
- [cpp/src/cluster/detail/gmm_kernels.cuh](cpp/src/cluster/detail/gmm_kernels.cuh)
- [cpp/src/cluster/gmm.cuh](cpp/src/cluster/gmm.cuh)
- [cpp/src/cluster/gmm_inst.cu.in](cpp/src/cluster/gmm_inst.cu.in)
- [cpp/src/cluster/gmm_matrix.json](cpp/src/cluster/gmm_matrix.json)
- [cpp/src/stats/detail/batched/silhouette_score.cuh](cpp/src/stats/detail/batched/silhouette_score.cuh)
- [cpp/src/stats/detail/silhouette_score.cuh](cpp/src/stats/detail/silhouette_score.cuh)
- [cpp/src/stats/detail/trustworthiness_score.cuh](cpp/src/stats/detail/trustworthiness_score.cuh)
- [cpp/src/stats/silhouette_score.cu](cpp/src/stats/silhouette_score.cu)
- [cpp/src/stats/trustworthiness_score.cu](cpp/src/stats/trustworthiness_score.cu)
- [cpp/tests/cluster/gmm.cu](cpp/tests/cluster/gmm.cu)
- [cpp/tests/stats/silhouette_score.cu](cpp/tests/stats/silhouette_score.cu)
- [fern/pages/cluster/gmm.md](fern/pages/cluster/gmm.md)

</details>



## Purpose and scope

This page documents cuVS’s Gaussian Mixture Model (GMM) fit and prediction entrypoints, the visible CUDA implementation structure for GMM probability calculations, and the GPU implementations of silhouette and trustworthiness scores. It also describes the explicit GMM type instantiations shown in the supplied sources. [cpp/src/cluster/gmm.cuh:55-158]()[cpp/src/cluster/gmm_kernels.cuh:36-119]()[cpp/src/stats/detail/silhouette_score.cuh:27-105]()[cpp/src/stats/detail/trustworthiness_score.cuh:22-70]()

Sources: `cpp/src/cluster/gmm.cuh`, `cpp/src/cluster/gmm_kernels.cuh`, `cpp/src/stats/detail/silhouette_score.cuh`, `cpp/src/stats/detail/trustworthiness_score.cuh`

---

## 1. Gaussian Mixture Model (GMM) Architecture & APIs

A GMM models the dataset as a weighted sum of Gaussian components and learns component weights, means, and covariance structures with the Expectation-Maximization (EM) algorithm. Its outputs can support probabilistic cluster assignments as well as density scoring. [fern/pages/cluster/gmm.md:1-5]()

The C++ implementation is in the `cuvs::cluster::gmm` namespace. The `fit` entrypoint accepts input matrix `X`, output buffers for weights, means, covariances, precision Cholesky factors, precisions, and labels, plus host-side convergence outputs and a `warm_start` flag. It validates the arguments and forwards their data handles and dimensions to `detail::fit_impl`. [cpp/src/cluster/gmm.cuh:16-16]()[cpp/src/cluster/gmm.cuh:55-110]()

`predict` takes fitted weights, means, and precision Cholesky factors and writes one integer label per input row. `predict_proba` writes a responsibility matrix with shape `(n_samples, n_components)`. Their wrappers validate shared inputs and delegate to `detail::predict_impl` and `detail::predict_proba_impl`, respectively. [cpp/src/cluster/gmm.cuh:113-158]()

The generated instantiation wrapper also exposes `score_samples`, which forwards to the templated `score_samples<data_t>` implementation. The provided implementation excerpt does not include the corresponding generic wrapper definition, so its internal execution path is not described here. [cpp/src/cluster/gmm_inst.cu.in:69-78]()

### Covariance types and argument validation

The `check_common_args` helper validates the common `X`, weights, means, and `precisions_chol` arguments. It checks that the covariance type is in the supported enum range, that input dimensions and component count are positive, that `n_components` is at most 65535, and that sample and feature counts fit the internal 32-bit indexing. It also verifies the expected extents of weights, means, and precision Cholesky storage, then converts the dimensions to `int` for internal use. [cpp/src/cluster/gmm.cuh:20-51]()

The fit wrapper performs additional checks: covariance and precision buffer sizes must match the selected covariance type; labels must have one entry per sample; initialization, `n_init`, `max_iter`, `tol`, and `reg_covar` must satisfy their bounds; and `n_components` cannot exceed the number of samples. [cpp/src/cluster/gmm.cuh:82-94]()

The internal helper `cov_elems` determines covariance-shaped storage size for the selected type. The supplied API documentation describes the logical layouts as full `(K, d, d)`, tied `(d, d)`, diagonal `(K, d)`, and spherical `(K,)`; corresponding covariance-related buffers are passed to the wrapper as flat device vectors. [cpp/src/cluster/gmm.cuh:45-47]()[fern/pages/cluster/gmm.md:86-97]()

| Covariance type | Logical covariance layout | Storage elements |
|---|---:|---:|
| `FULL` | `(K, d, d)` | `K * d * d` |
| `TIED` | `(d, d)` | `d * d` |
| `DIAG` | `(K, d)` | `K * d` |
| `SPHERICAL` | `(K,)` | `K` |

Sources: `cpp/src/cluster/gmm.cuh`, `fern/pages/cluster/gmm.md`

### GMM API-to-implementation map

The diagram maps user-facing operations to the wrapper and implementation symbols visible in the provided code. `fit_impl`, `predict_impl`, and `predict_proba_impl` are called by the corresponding typed wrappers; the generated instantiation layer calls those wrappers for its selected `data_t`. [cpp/src/cluster/gmm.cuh:55-110]()[cpp/src/cluster/gmm.cuh:113-158]()[cpp/src/cluster/gmm_inst.cu.in:16-67]()

**Diagram 1: GMM API names mapped to code entities**

```mermaid
flowchart TD
  App["User application"] --> Fit["cuvs::cluster::gmm::fit"]
  App --> Predict["cuvs::cluster::gmm::predict"]
  App --> Proba["cuvs::cluster::gmm::predict_proba"]
  App --> Score["cuvs::cluster::gmm::score_samples"]
  Fit --> Check["check_common_args"]
  Predict --> Check
  Proba --> Check
  Check --> FitImpl["detail::fit_impl<T>"]
  Check --> PredictImpl["detail::predict_impl<T>"]
  Check --> ProbaImpl["detail::predict_proba_impl<T>"]
  Score --> ScoreTemplate["score_samples<data_t>"]
  Inst["gmm_inst.cu.in"] --> Fit
  Inst --> Predict
  Inst --> Proba
  Inst --> Score
```

Sources: `cpp/src/cluster/gmm.cuh`, `cpp/src/cluster/gmm_inst.cu.in`

---

## 2. GMM Implementation Details & EM Loop

The implementation wrapper in `cpp/src/cluster/gmm.cuh` delegates fitting to `detail::fit_impl`; the implementation header includes `gmm_kernels.cuh` and RAFT interfaces for resources, linear algebra, random-number generation, and related operations. The visible implementation excerpt defines local batched cuSOLVER/cuBLAS wrappers, while the CUDA kernel header documents kernels for GMM E- and M-steps across the four covariance parameterizations. [cpp/src/cluster/gmm.cuh:96-110]()[cpp/src/cluster/detail/gmm_impl.cuh:8-27]()[cpp/src/cluster/detail/gmm_impl.cuh:62-70]()[cpp/src/cluster/detail/gmm_kernels.cuh:6-9]()

### E-step probability kernels

`e_step_log_prob_small_kernel` handles full or tied covariance calculations for dimensions up to 64. It selects the component from `blockIdx.y`, loads that component’s mean and the relevant precision Cholesky data into shared memory, and computes a log probability for each row assigned to the block. Its score combines the component weight, log determinant, Gaussian normalization term, and a Mahalanobis-distance term computed from the centered input and the triangular precision factor. [cpp/src/cluster/detail/gmm_kernels.cuh:40-56]()[cpp/src/cluster/detail/gmm_kernels.cuh:58-82]()[cpp/src/cluster/detail/gmm_kernels.cuh:84-119]()

For full and tied covariance with dimension greater than 64, `e_step_log_prob_large_d_thread64_kernel` processes the precision matrix in 64-column tiles. It uses the same component-level log-probability terms and accumulates the Mahalanobis contribution while iterating over tiles. [cpp/src/cluster/detail/gmm_kernels.cuh:121-136]()[cpp/src/cluster/detail/gmm_kernels.cuh:138-179]()

The provided kernel excerpt establishes these two E-step paths for full/tied covariance. It does not show the complete dispatch logic or the corresponding diagonal and spherical kernel bodies, so those details are not inferred here. [cpp/src/cluster/detail/gmm_kernels.cuh:36-45]()[cpp/src/cluster/detail/gmm_kernels.cuh:121-125]()

### Batched factorization wrappers

`potrf_batched` specializes float and double calls to `cusolverDnSpotrfBatched` and `cusolverDnDpotrfBatched`, setting the cuSOLVER stream before each call. `trsm_batched` similarly specializes float and double calls to `cublasStrsmBatched` and `cublasDtrsmBatched`, setting the cuBLAS stream first. The source comments identify these local wrappers as temporary pending corresponding RAFT wrappers. [cpp/src/cluster/detail/gmm_impl.cuh:62-70]()[cpp/src/cluster/detail/gmm_impl.cuh:71-105]()[cpp/src/cluster/detail/gmm_impl.cuh:107-109]()[cpp/src/cluster/detail/gmm_impl.cuh:110-158]()

### EM and kernel data flow

The GMM documentation describes EM as alternating between an E-step that computes component responsibilities and an M-step that updates component parameters from those responsibilities. The implementation wrapper passes its fit inputs and outputs to `detail::fit_impl`; the supplied excerpts do not show the complete body of that function, so the diagram distinguishes documented algorithm stages from the code-level wrapper and visible E-step kernels. [fern/pages/cluster/gmm.md:77-84]()[cpp/src/cluster/gmm.cuh:96-110]()[cpp/src/cluster/detail/gmm_kernels.cuh:36-45]()

**Diagram 2: EM stages mapped to GMM code entities**

```mermaid
flowchart TD
  Input["X and initialized mixture parameters"] --> Fit["cuvs::cluster::gmm::fit"]
  Fit --> Validate["check_common_args"]
  Validate --> Impl["detail::fit_impl<T>"]
  Impl --> EStep["E-step: log component probabilities"]
  EStep --> Small["e_step_log_prob_small_kernel"]
  EStep --> Large["e_step_log_prob_large_d_thread64_kernel"]
  EStep --> Responsibilities["Responsibilities"]
  Responsibilities --> MStep["M-step: update mixture parameters"]
  MStep --> Potrf["potrf_batched"]
  MStep --> Trsm["trsm_batched"]
  MStep --> Iterate["EM iteration and convergence"]
  Iterate --> Impl
```

Sources: `fern/pages/cluster/gmm.md`, `cpp/src/cluster/gmm.cuh`, `cpp/src/cluster/detail/gmm_impl.cuh`, `cpp/src/cluster/detail/gmm_kernels.cuh`

### Type instantiations

`gmm_inst.cu.in` defines a generated wrapper for the configured `data_t`, forwarding `fit`, `predict`, `predict_proba`, and `score_samples` to their typed template implementations. The associated `gmm_matrix.json` lists `float` and `double` as the configured data types. [cpp/src/cluster/gmm_inst.cu.in:10-14]()[cpp/src/cluster/gmm_inst.cu.in:16-78]()[cpp/src/cluster/gmm_matrix.json:1-12]()

Sources: `cpp/src/cluster/gmm_inst.cu.in`, `cpp/src/cluster/gmm_matrix.json`

---

## 3. Cluster Quality Statistics: Silhouette Score

The public API provides `silhouette_score` and `silhouette_score_batched` overloads for `float` and `double`. Both accept row-major input data, integer labels, an optional per-sample output vector, the number of unique labels, and a distance metric. The batched overload additionally accepts a batch size. [cpp/include/cuvs/stats/silhouette_score.hpp:19-38]()[cpp/include/cuvs/stats/silhouette_score.hpp:40-62]()[cpp/include/cuvs/stats/silhouette_score.hpp:64-108]()

### Distance accumulation and score calculation

`countLabels` uses CUB’s `DeviceHistogram::HistogramEven` to populate cluster counts. It first queries the temporary storage requirement, resizes the supplied workspace, and then performs the histogram operation. [cpp/src/stats/detail/silhouette_score.cuh:99-135]()

`populateAKernel` calculates each sample’s average distance to its own cluster by dividing the within-cluster distance sum by the cluster count minus one. When the sample is in a singleton cluster, it sets that sample’s `a` value to `-1`. For a non-singleton cluster, it also replaces that cluster’s accumulated distance entry with the maximum value so it will not be selected as the nearest other cluster. [cpp/src/stats/detail/silhouette_score.cuh:50-85]()

`SilOp` maps the intra-cluster value `a` and the nearest-other-cluster value `b` to a per-sample silhouette coefficient. It returns zero for its special equal/zero cases and for singleton samples; otherwise it divides `b - a` by the larger of `a` and `b`. `DivOp` supplies guarded division for the distance aggregation path by returning a maximum value when the divisor is zero. [cpp/src/stats/detail/silhouette_score.cuh:138-168]()

The batched implementation’s `compute_chunked_a_b_kernel` maps chunk-local row and column indices to global pairwise-matrix offsets. It skips out-of-range and diagonal elements, adds same-cluster distances to `a` divided by the cluster size minus one, and adds other-cluster distances to the corresponding row/cluster entry of `b` divided by that cluster’s count. `fill_b_kernel` initializes those `b` entries so own-cluster and empty-cluster entries do not interfere with the minimum operation. [cpp/src/stats/detail/batched/silhouette_score.cuh:27-62]()[cpp/src/stats/detail/batched/silhouette_score.cuh:64-105]()

### Silhouette data flow

The public API accepts the dataset and labels; the internal routines count labels, accumulate distance information, derive per-sample values, and reduce to a score. In the batched path, the chunk kernel operates on pairwise-distance tiles using row and column offsets. [cpp/include/cuvs/stats/silhouette_score.hpp:19-62]()[cpp/src/stats/detail/silhouette_score.cuh:99-135]()[cpp/src/stats/detail/silhouette_score.cuh:151-168]()[cpp/src/stats/detail/batched/silhouette_score.cuh:64-105]()

**Diagram 3: Silhouette API and kernel data flow**

```mermaid
flowchart TD
  API["cuvs::stats::silhouette_score or silhouette_score_batched"] --> Data["X and labels"]
  Data --> Counts["countLabels"]
  Counts --> Pairwise["pairwise distances"]
  Pairwise --> FullOrChunks["full matrix or distance chunks"]
  FullOrChunks --> A["populateAKernel or compute_chunked_a_b_kernel: a"]
  FullOrChunks --> B["compute_chunked_a_b_kernel: b"]
  Counts --> BInit["fill_b_kernel initialization"]
  BInit --> B
  A --> Sil["SilOp"]
  B --> Sil
  Sil --> Output["per-sample scores and aggregate score"]
```

Sources: `cpp/include/cuvs/stats/silhouette_score.hpp`, `cpp/src/stats/detail/silhouette_score.cuh`, `cpp/src/stats/detail/batched/silhouette_score.cuh`

### Validation coverage

The silhouette tests compare standard and batched GPU results with a host reference. The reference forms pairwise distances, counts samples per label, computes average intra-cluster and nearest other-cluster distances, assigns zero for singleton or both-zero cases, and averages the per-sample coefficients. The fixture calls both public score functions using the configured chunk size and metric. [cpp/tests/stats/silhouette_score.cu:50-61]()[cpp/tests/stats/silhouette_score.cu:75-90]()[cpp/tests/stats/silhouette_score.cu:92-159]()[cpp/tests/stats/silhouette_score.cu:162-193]()

Sources: `cpp/tests/stats/silhouette_score.cu`

---

## 4. Cluster Quality Statistics: Trustworthiness Score

The public `trustworthiness_score` API accepts row-major matrices for original data `X` and embedded data `X_embedded`, a neighbor count, a distance metric, and a batch size. Its documentation notes that the constness of the embedded input is currently cast away and that the data is slightly modified. [cpp/include/cuvs/stats/trustworthiness_score.hpp:19-37]()

### k-NN, rank lookup, and penalty accumulation

`run_knn` builds a brute-force index for its input matrix and searches that same matrix for its nearest neighbors, returning indices and distances. [cpp/src/stats/detail/trustworthiness_score.cuh:72-102]()

`build_lookup_table` converts sorted original-space distance indices into a per-sample lookup table of neighbor ranks. For each work item, it derives the sample and neighbor positions and stores the rank at the location indexed by the neighbor’s sample index. [cpp/src/stats/detail/trustworthiness_score.cuh:22-40]()

`compute_rank` processes embedding-space neighbor indices, looks up each neighbor’s rank in the original-space table, and accumulates a positive penalty when that rank exceeds the requested neighborhood boundary. [cpp/src/stats/detail/trustworthiness_score.cuh:42-70]()

The `trustworthiness_score` implementation obtains the RAFT CUDA stream, allocates buffers for embedding-space neighbors and batched original-space pairwise distances, and calls `run_knn` on the embedding with `n_neighbors + 1`. It processes original-space distances in batches, sorts each batch’s distances by row to obtain indices, and builds the rank lookup table for the batch. [cpp/src/stats/detail/trustworthiness_score.cuh:116-138]()[cpp/src/stats/detail/trustworthiness_score.cuh:143-183]()

### Trustworthiness data flow

The implementation compares neighbors found in the embedding with their ranks in the original space. Embedding neighbors come from `run_knn`; original-space ranks are built from batched pairwise distances and sorted indices; `compute_rank` accumulates the rank penalties. [cpp/src/stats/detail/trustworthiness_score.cuh:52-70]()[cpp/src/stats/detail/trustworthiness_score.cuh:82-102]()[cpp/src/stats/detail/trustworthiness_score.cuh:127-183]()

**Diagram 4: Trustworthiness API and implementation symbols**

```mermaid
flowchart TD
  API["cuvs::stats::trustworthiness_score"] --> Inputs["X and X_embedded"]
  Inputs --> EmbeddingKNN["run_knn on X_embedded"]
  EmbeddingKNN --> Brute["cuvs::neighbors::brute_force::build and search"]
  Inputs --> Batch["Batched pairwise_distance on X"]
  Batch --> Sort["raft::matrix::sort_cols_per_row"]
  Sort --> Lookup["build_lookup_table"]
  EmbeddingKNN --> Rank["compute_rank"]
  Lookup --> Rank
  Rank --> Result["Trustworthiness score"]
```

Sources: `cpp/include/cuvs/stats/trustworthiness_score.hpp`, `cpp/src/stats/detail/trustworthiness_score.cuh`

### Batching and workspace

The implementation uses `batchSize` to bound the number of original-space rows processed in each pairwise-distance operation. It allocates distance, index, and lookup buffers sized from `batchSize * n`, then computes a batch size as the smaller of the remaining rows and the configured batch size. The public API defaults `batch_size` to 512. [cpp/src/stats/detail/trustworthiness_score.cuh:116-125]()[cpp/src/stats/detail/trustworthiness_score.cuh:135-146]()[cpp/include/cuvs/stats/trustworthiness_score.hpp:31-37]()

Sources: `cpp/include/cuvs/stats/trustworthiness_score.hpp`, `cpp/src/stats/detail/trustworthiness_score.cuh`

---

# Page: Language Bindings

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

# Page: Python Bindings (Cython)

# Python Bindings (Cython)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/include/cuvs/neighbors/cagra.h](c/include/cuvs/neighbors/cagra.h)
- [c/src/neighbors/cagra.cpp](c/src/neighbors/cagra.cpp)
- [c/src/neighbors/ivf_sq.cpp](c/src/neighbors/ivf_sq.cpp)
- [fern/pages/c_api/c-api-neighbors-cagra.md](fern/pages/c_api/c-api-neighbors-cagra.md)
- [fern/pages/java_api/java-api-com-nvidia-cuvs-cagraindexparams.md](fern/pages/java_api/java-api-com-nvidia-cuvs-cagraindexparams.md)
- [fern/pages/python_api/index.md](fern/pages/python_api/index.md)
- [fern/pages/python_api/python-api-neighbors-ivf-sq.md](fern/pages/python_api/python-api-neighbors-ivf-sq.md)
- [java/cuvs-java/src/main/java/com/nvidia/cuvs/CagraIndexParams.java](java/cuvs-java/src/main/java/com/nvidia/cuvs/CagraIndexParams.java)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CagraIndexParamsFactory.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CagraIndexParamsFactory.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCagraIndexParamsFactory.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCagraIndexParamsFactory.java)
- [python/cuvs/cuvs/common/CMakeLists.txt](python/cuvs/cuvs/common/CMakeLists.txt)
- [python/cuvs/cuvs/common/__init__.py](python/cuvs/cuvs/common/__init__.py)
- [python/cuvs/cuvs/common/c_api.pxd](python/cuvs/cuvs/common/c_api.pxd)
- [python/cuvs/cuvs/common/mg_resources.pyx](python/cuvs/cuvs/common/mg_resources.pyx)
- [python/cuvs/cuvs/common/resources.pxd](python/cuvs/cuvs/common/resources.pxd)
- [python/cuvs/cuvs/common/resources.pyx](python/cuvs/cuvs/common/resources.pyx)
- [python/cuvs/cuvs/distance/CMakeLists.txt](python/cuvs/cuvs/distance/CMakeLists.txt)
- [python/cuvs/cuvs/distance/__init__.py](python/cuvs/cuvs/distance/__init__.py)
- [python/cuvs/cuvs/distance/distance.pyx](python/cuvs/cuvs/distance/distance.pyx)
- [python/cuvs/cuvs/distance_type.pxd](python/cuvs/cuvs/distance_type.pxd)
- [python/cuvs/cuvs/neighbors/CMakeLists.txt](python/cuvs/cuvs/neighbors/CMakeLists.txt)
- [python/cuvs/cuvs/neighbors/__init__.py](python/cuvs/cuvs/neighbors/__init__.py)
- [python/cuvs/cuvs/neighbors/brute_force/CMakeLists.txt](python/cuvs/cuvs/neighbors/brute_force/CMakeLists.txt)
- [python/cuvs/cuvs/neighbors/brute_force/brute_force.pyx](python/cuvs/cuvs/neighbors/brute_force/brute_force.pyx)
- [python/cuvs/cuvs/neighbors/cagra/CMakeLists.txt](python/cuvs/cuvs/neighbors/cagra/CMakeLists.txt)
- [python/cuvs/cuvs/neighbors/cagra/__init__.py](python/cuvs/cuvs/neighbors/cagra/__init__.py)
- [python/cuvs/cuvs/neighbors/cagra/cagra.pxd](python/cuvs/cuvs/neighbors/cagra/cagra.pxd)
- [python/cuvs/cuvs/neighbors/cagra/cagra.pyx](python/cuvs/cuvs/neighbors/cagra/cagra.pyx)
- [python/cuvs/cuvs/neighbors/common.py](python/cuvs/cuvs/neighbors/common.py)
- [python/cuvs/cuvs/neighbors/filters/CMakeLists.txt](python/cuvs/cuvs/neighbors/filters/CMakeLists.txt)
- [python/cuvs/cuvs/neighbors/hnsw/CMakeLists.txt](python/cuvs/cuvs/neighbors/hnsw/CMakeLists.txt)
- [python/cuvs/cuvs/neighbors/ivf_flat/CMakeLists.txt](python/cuvs/cuvs/neighbors/ivf_flat/CMakeLists.txt)
- [python/cuvs/cuvs/neighbors/ivf_pq/CMakeLists.txt](python/cuvs/cuvs/neighbors/ivf_pq/CMakeLists.txt)
- [python/cuvs/cuvs/neighbors/ivf_sq/CMakeLists.txt](python/cuvs/cuvs/neighbors/ivf_sq/CMakeLists.txt)
- [python/cuvs/cuvs/neighbors/ivf_sq/__init__.py](python/cuvs/cuvs/neighbors/ivf_sq/__init__.py)
- [python/cuvs/cuvs/neighbors/ivf_sq/ivf_sq.pxd](python/cuvs/cuvs/neighbors/ivf_sq/ivf_sq.pxd)
- [python/cuvs/cuvs/neighbors/ivf_sq/ivf_sq.pyx](python/cuvs/cuvs/neighbors/ivf_sq/ivf_sq.pyx)
- [python/cuvs/cuvs/neighbors/nn_descent/CMakeLists.txt](python/cuvs/cuvs/neighbors/nn_descent/CMakeLists.txt)
- [python/cuvs/cuvs/neighbors/nn_descent/__init__.pxd](python/cuvs/cuvs/neighbors/nn_descent/__init__.pxd)
- [python/cuvs/cuvs/neighbors/nn_descent/__init__.py](python/cuvs/cuvs/neighbors/nn_descent/__init__.py)
- [python/cuvs/cuvs/neighbors/refine.pyx](python/cuvs/cuvs/neighbors/refine.pyx)
- [python/cuvs/cuvs/tests/test_brute_force.py](python/cuvs/cuvs/tests/test_brute_force.py)
- [python/cuvs/cuvs/tests/test_cagra.py](python/cuvs/cuvs/tests/test_cagra.py)
- [python/cuvs/cuvs/tests/test_ivf_sq.py](python/cuvs/cuvs/tests/test_ivf_sq.py)
- [python/cuvs/cuvs/tests/test_resources.py](python/cuvs/cuvs/tests/test_resources.py)
- [rust/cuvs-sys/src/bindings.rs](rust/cuvs-sys/src/bindings.rs)

</details>



## Purpose and Scope

The cuVS Python package (`cuvs`) provides high-performance GPU-accelerated vector search, clustering, and vector preprocessing capabilities by wrapping the stable cuVS C API using Cython (`.pyx` and `.pxd` files). It relies on the DLPack protocol and the CUDA Array Interface (CAI) for zero-copy data exchange with Python tensor libraries such as NumPy, CuPy, and PyTorch.

Sources: `[python/cuvs/CMakeLists.txt:48-59]`, `[python/cuvs/cuvs/neighbors/CMakeLists.txt:1-29]()`

---

## Package Structure and Submodules

The Python bindings mirror the structure of the underlying C++ core and C API layers, compiling extension modules via `scikit-build-core` and `rapids-cython`.

### Submodules Overview
*   **`cuvs.neighbors`**: Approximate Nearest Neighbor (ANN) and exact search algorithms, including CAGRA [python/cuvs/cuvs/neighbors/cagra/cagra.pyx:1-50](), IVF-PQ [python/cuvs/cuvs/neighbors/ivf_pq/ivf_pq.pyx:40-125](), IVF-Flat, IVF-SQ, HNSW, NN-Descent, and Brute Force.
*   **`cuvs.common`**: Device resource management (`Resources`) and zero-copy tensor interop (`cydlpack`) [python/cuvs/cuvs/common/c_api.pxd:14-28](), [python/cuvs/cuvs/common/resources.pyx:26-76]().
*   **`cuvs.distance`**: Pairwise distance metrics supporting L2, cosine, inner product, and others [python/cuvs/cuvs/distance/distance.pyx:17-52]().
*   **`cuvs.cluster`**: GPU-accelerated clustering algorithms including K-Means.
*   **`cuvs.preprocessing`**: Vector transformations, dimensionality reduction, and quantization utilities.

Sources: `[python/cuvs/CMakeLists.txt:48-59]`, `[python/cuvs/cuvs/neighbors/CMakeLists.txt:1-29]()`

---

## Resources, DLPack, and Memory Layer

### `Resources` Lifecycle and Synchronization
The `Resources` class wraps the C-level opaque `cuvsResources_t` handle, managing CUDA streams, execution contexts, and optional memory tracking [python/cuvs/cuvs/common/resources.pyx:26-76](). Functions decorated with `@auto_sync_resources` automatically synchronize CUDA streams upon completion if explicit resource handles are omitted [python/cuvs/cuvs/common/resources.pyx:149-175]().

### Zero-Copy Interop via DLPack
Python arrays supporting the CUDA Array Interface are converted to `DLManagedTensor` pointers through `cuvs.common.cydlpack`, allowing direct ingestion into C library functions without host memory duplication [python/cuvs/cuvs/common/cydlpack.pyx:1-15]().

Sources: `[python/cuvs/cuvs/common/resources.pyx:26-175]`, `[python/cuvs/cuvs/common/cydlpack.pyx:1-15]()`

---

## Algorithms and Parameter Bindings

Cython classes wrap parameter structures defined in the C API, exposing configuration options for index construction and search execution:

*   **`cagra.IndexParams`**: Controls metric selection, `intermediate_graph_degree`, `graph_degree`, and build algorithms (`ivf_pq` or `nn_descent`) [python/cuvs/cuvs/neighbors/cagra/cagra.pyx:176-187]().
*   **`cagra.AceParams`**: Configures Augmented Core Extraction (ACE) for constructing indexes for datasets that exceed GPU memory by partitioning via balanced k-means [python/cuvs/cuvs/neighbors/cagra/cagra.pyx:59-110]().
*   **`cagra.SearchParams`**: Configures search strategies (`SINGLE_CTA`, `MULTI_CTA`, `MULTI_KERNEL`), hash map modes, and query batch limits [python/cuvs/cuvs/neighbors/cagra/cagra.pxd:87-116]().

Sources: `[python/cuvs/cuvs/neighbors/cagra/cagra.pyx:59-187]`, `[python/cuvs/cuvs/neighbors/cagra/cagra.pxd:87-116]()`

---

## Data Flow and Interop Layer

The execution flow from Python array inputs down to C API invocation is illustrated below.

**Diagram: PythonToCAPI_DataFlow**
```mermaid
graph TD
    subgraph PythonSpace["PythonSpace"]
        PY_DATA["NumPyOrCuPyArray"]
        PY_PARAMS["IndexParams"]
    end

    subgraph CythonLayer["CythonLayer"]
        WRAP["cai_wrapper"]
        DL_CONV["cydlpack.dlpack_c"]
        CY_INDEX["cdef class Index"]
    end

    subgraph CAPI["CAPILayer"]
        C_PARAMS["cuvsCagraIndexParams_t"]
        C_BUILD["cuvsCagraBuild"]
        C_INDEX["cuvsCagraIndex_t"]
    end

    PY_DATA --> WRAP
    WRAP --> DL_CONV
    DL_CONV -->|"DLManagedTensor"| C_BUILD
    PY_PARAMS -->|"get_handle"| C_PARAMS
    C_PARAMS --> C_BUILD
    C_BUILD --> C_INDEX
    C_INDEX --> CY_INDEX
```
Sources: `[python/cuvs/cuvs/neighbors/cagra/cagra.pyx:59-174]`, `[python/cuvs/cuvs/neighbors/cagra/cagra.pxd:75-153]`, `[python/cuvs/cuvs/common/cydlpack.pyx:1-15]()`

---

## Code Entity Mapping

### Natural Language to Code Entity Mapping: Initialization and Build
This diagram bridges conceptual requirements to exact code symbols for resource management and index construction.

**Diagram: ConceptToCode_BuildMapping**
```mermaid
classDiagram
    class NaturalLanguageSpace {
        <<Concept>>
        +InitializeCUDAStreamAndResources
        +BuildCAGRAIndexFromDeviceTensor
    }
    class PythonAPIEntity {
        <<Python>>
        +Resources.__cinit__()
        +cagra.build()
    }
    class CythonExportEntity {
        <<Cython>>
        +auto_sync_resources
        +cagra_build_pyx
    }
    class CAPIEntity {
        <<C ABI>>
        +cuvsResourcesCreate()
        +cuvsCagraBuild()
    }
    NaturalLanguageSpace --> PythonAPIEntity : "invokes"
    PythonAPIEntity --> CythonExportEntity : "delegates"
    CythonExportEntity --> CAPIEntity : "calls"
```
Sources: `[python/cuvs/cuvs/common/resources.pyx:78-94]`, `[python/cuvs/cuvs/neighbors/cagra/cagra.pyx:149-153]`, `[python/cuvs/cuvs/neighbors/cagra/cagra.pxd:149-152]()`

### Natural Language to Code Entity Mapping: Search and Serialization
This diagram links search execution and index persistence concepts to underlying Cython and C ABI symbols.

**Diagram: ConceptToCode_SearchMapping**
```mermaid
classDiagram
    class NaturalLanguageSpace {
        <<Concept>>
        +ExecuteApproximateNearestNeighborSearch
        +SerializeIndexToDisk
    }
    class PythonAPIEntity {
        <<Python>>
        +cagra.search()
        +cagra.save()
    }
    class CythonExportEntity {
        <<Cython>>
        +cagra_search_pyx
        +cagra_serialize_pyx
    }
    class CAPIEntity {
        <<C ABI>>
        +cuvsCagraSearch()
        +cuvsCagraSerializeGraphAndDataset()
    }
    NaturalLanguageSpace --> PythonAPIEntity : "invokes"
    PythonAPIEntity --> CythonExportEntity : "delegates"
    CythonExportEntity --> CAPIEntity : "calls"
```
Sources: `[python/cuvs/cuvs/neighbors/cagra/cagra.pyx:107-114]`, `[python/cuvs/cuvs/neighbors/cagra/cagra.pxd:154-172]()`

---

## Testing and Validation

Test suites in `python/cuvs/cuvs/tests/` use `pytest` to validate precision against CPU baselines (such as `scikit-learn`) [python/cuvs/cuvs/tests/test_cagra.py:122-136]().

| Test File | Algorithm Tested | Key Validation Focus |
| :--- | :--- | :--- |
| `test_ivf_pq.py` | IVF-PQ | Recall verification > 0.7 against brute-force baseline, serialization roundtrips |
| `test_cagra.py` | CAGRA | Graph degree verification, dataset roundtrip, extend operations [python/cuvs/cuvs/tests/test_cagra.py:138-152]() |
| `test_ivf_flat.py` | IVF-Flat | Inverted file center management and exact vector search validation |

### Standard Test Execution Flow
1.  **Data Generation**: Construct test feature matrices using `generate_data` [python/cuvs/cuvs/tests/test_cagra.py:40-40]().
2.  **Index Construction**: Instantiate `IndexParams` and build index via `cagra.build` [python/cuvs/cuvs/tests/test_cagra.py:47-80]().
3.  **Search Invocation**: Execute `cagra.search` with query arrays and `SearchParams` [python/cuvs/cuvs/tests/test_cagra.py:105-114]().
4.  **Metric Verification**: Compute recall against `NearestNeighbors` from `scikit-learn` [python/cuvs/cuvs/tests/test_cagra.py:122-136]().

Sources: `[python/cuvs/cuvs/tests/test_cagra.py:23-172]()`

---

# Page: Java Bindings (FFM/Panama)

# Java Bindings (FFM/Panama)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fern/pages/c_api/c-api-neighbors-vamana.md](fern/pages/c_api/c-api-neighbors-vamana.md)
- [fern/pages/java_api/java-api-com-nvidia-cuvs-bruteforcequery.md](fern/pages/java_api/java-api-com-nvidia-cuvs-bruteforcequery.md)
- [fern/pages/java_api/java-api-com-nvidia-cuvs-cagraindex.md](fern/pages/java_api/java-api-com-nvidia-cuvs-cagraindex.md)
- [fern/pages/java_api/java-api-com-nvidia-cuvs-cagraquery.md](fern/pages/java_api/java-api-com-nvidia-cuvs-cagraquery.md)
- [fern/pages/java_api/java-api-com-nvidia-cuvs-cuvsresources.md](fern/pages/java_api/java-api-com-nvidia-cuvs-cuvsresources.md)
- [fern/pages/java_api/java-api-com-nvidia-cuvs-spi-cuvsprovider.md](fern/pages/java_api/java-api-com-nvidia-cuvs-spi-cuvsprovider.md)
- [fern/pages/java_api/java-api-com-nvidia-cuvs-spi-cuvsserviceprovider.md](fern/pages/java_api/java-api-com-nvidia-cuvs-spi-cuvsserviceprovider.md)
- [fern/pages/java_api/java-api-com-nvidia-cuvs-tieredindexquery.md](fern/pages/java_api/java-api-com-nvidia-cuvs-tieredindexquery.md)
- [fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-acceleratedhnswparams.md](fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-acceleratedhnswparams.md)
- [fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-cagraindexparamsfactory.md](fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-cagraindexparamsfactory.md)
- [fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-cuvs2510gpuvectorswriter.md](fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-cuvs2510gpuvectorswriter.md)
- [fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-gpusearchparams.md](fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-gpusearchparams.md)
- [fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-utils.md](fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-utils.md)
- [fern/pages/python_api/python-api-neighbors-vamana.md](fern/pages/python_api/python-api-neighbors-vamana.md)
- [java/cuvs-java/src/main/java/com/nvidia/cuvs/BruteForceQuery.java](java/cuvs-java/src/main/java/com/nvidia/cuvs/BruteForceQuery.java)
- [java/cuvs-java/src/main/java/com/nvidia/cuvs/CagraIndex.java](java/cuvs-java/src/main/java/com/nvidia/cuvs/CagraIndex.java)
- [java/cuvs-java/src/main/java/com/nvidia/cuvs/CagraQuery.java](java/cuvs-java/src/main/java/com/nvidia/cuvs/CagraQuery.java)
- [java/cuvs-java/src/main/java/com/nvidia/cuvs/CuVSAceParams.java](java/cuvs-java/src/main/java/com/nvidia/cuvs/CuVSAceParams.java)
- [java/cuvs-java/src/main/java/com/nvidia/cuvs/CuVSDeviceMatrix.java](java/cuvs-java/src/main/java/com/nvidia/cuvs/CuVSDeviceMatrix.java)
- [java/cuvs-java/src/main/java/com/nvidia/cuvs/CuVSHostMatrix.java](java/cuvs-java/src/main/java/com/nvidia/cuvs/CuVSHostMatrix.java)
- [java/cuvs-java/src/main/java/com/nvidia/cuvs/CuVSMatrix.java](java/cuvs-java/src/main/java/com/nvidia/cuvs/CuVSMatrix.java)
- [java/cuvs-java/src/main/java/com/nvidia/cuvs/CuVSResources.java](java/cuvs-java/src/main/java/com/nvidia/cuvs/CuVSResources.java)
- [java/cuvs-java/src/main/java/com/nvidia/cuvs/DelegatingScopedAccess.java](java/cuvs-java/src/main/java/com/nvidia/cuvs/DelegatingScopedAccess.java)
- [java/cuvs-java/src/main/java/com/nvidia/cuvs/HnswAceParams.java](java/cuvs-java/src/main/java/com/nvidia/cuvs/HnswAceParams.java)
- [java/cuvs-java/src/main/java/com/nvidia/cuvs/HnswIndex.java](java/cuvs-java/src/main/java/com/nvidia/cuvs/HnswIndex.java)
- [java/cuvs-java/src/main/java/com/nvidia/cuvs/SynchronizedCuVSResources.java](java/cuvs-java/src/main/java/com/nvidia/cuvs/SynchronizedCuVSResources.java)
- [java/cuvs-java/src/main/java/com/nvidia/cuvs/TieredIndexQuery.java](java/cuvs-java/src/main/java/com/nvidia/cuvs/TieredIndexQuery.java)
- [java/cuvs-java/src/main/java/com/nvidia/cuvs/internal/BitsetPacker.java](java/cuvs-java/src/main/java/com/nvidia/cuvs/internal/BitsetPacker.java)
- [java/cuvs-java/src/main/java/com/nvidia/cuvs/spi/CuVSProvider.java](java/cuvs-java/src/main/java/com/nvidia/cuvs/spi/CuVSProvider.java)
- [java/cuvs-java/src/main/java/com/nvidia/cuvs/spi/CuVSServiceProvider.java](java/cuvs-java/src/main/java/com/nvidia/cuvs/spi/CuVSServiceProvider.java)
- [java/cuvs-java/src/main/java/com/nvidia/cuvs/spi/ProviderInitializationException.java](java/cuvs-java/src/main/java/com/nvidia/cuvs/spi/ProviderInitializationException.java)
- [java/cuvs-java/src/main/java/com/nvidia/cuvs/spi/UnsupportedProvider.java](java/cuvs-java/src/main/java/com/nvidia/cuvs/spi/UnsupportedProvider.java)
- [java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/BruteForceIndexImpl.java](java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/BruteForceIndexImpl.java)
- [java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/CagraIndexImpl.java](java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/CagraIndexImpl.java)
- [java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/CagraSearchResults.java](java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/CagraSearchResults.java)
- [java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/CuVSDeviceMatrixImpl.java](java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/CuVSDeviceMatrixImpl.java)
- [java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/CuVSHostMatrixImpl.java](java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/CuVSHostMatrixImpl.java)
- [java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/CuVSMatrixBaseImpl.java](java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/CuVSMatrixBaseImpl.java)
- [java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/CuVSMatrixInternal.java](java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/CuVSMatrixInternal.java)
- [java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/CuVSParamsHelper.java](java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/CuVSParamsHelper.java)
- [java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/CuVSResourcesImpl.java](java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/CuVSResourcesImpl.java)
- [java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/GPUInfoProviderImpl.java](java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/GPUInfoProviderImpl.java)
- [java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/HnswIndexImpl.java](java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/HnswIndexImpl.java)
- [java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/ScopedAccessWithHostBuffer.java](java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/ScopedAccessWithHostBuffer.java)
- [java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/SearchResultsImpl.java](java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/SearchResultsImpl.java)
- [java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/TieredIndexImpl.java](java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/TieredIndexImpl.java)
- [java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/common/CloseableHandle.java](java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/common/CloseableHandle.java)
- [java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/common/CompositeCloseableHandle.java](java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/common/CompositeCloseableHandle.java)
- [java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/common/NativeLibraryUtils.java](java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/common/NativeLibraryUtils.java)
- [java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/common/OmpThreadScope.java](java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/common/OmpThreadScope.java)
- [java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/common/PinnedMemoryBuffer.java](java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/common/PinnedMemoryBuffer.java)
- [java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/common/Util.java](java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/common/Util.java)
- [java/cuvs-java/src/main/java22/com/nvidia/cuvs/spi/JDKProvider.java](java/cuvs-java/src/main/java22/com/nvidia/cuvs/spi/JDKProvider.java)
- [java/cuvs-java/src/main/java22/com/nvidia/cuvs/spi/NativeDependencyLoader.java](java/cuvs-java/src/main/java22/com/nvidia/cuvs/spi/NativeDependencyLoader.java)
- [java/cuvs-java/src/test/java/com/nvidia/cuvs/BruteForceAndSearchIT.java](java/cuvs-java/src/test/java/com/nvidia/cuvs/BruteForceAndSearchIT.java)
- [java/cuvs-java/src/test/java/com/nvidia/cuvs/BruteForceRandomizedIT.java](java/cuvs-java/src/test/java/com/nvidia/cuvs/BruteForceRandomizedIT.java)
- [java/cuvs-java/src/test/java/com/nvidia/cuvs/CagraAceBuildAndSearchIT.java](java/cuvs-java/src/test/java/com/nvidia/cuvs/CagraAceBuildAndSearchIT.java)
- [java/cuvs-java/src/test/java/com/nvidia/cuvs/CagraBuildAndSearchIT.java](java/cuvs-java/src/test/java/com/nvidia/cuvs/CagraBuildAndSearchIT.java)
- [java/cuvs-java/src/test/java/com/nvidia/cuvs/CagraMultiThreadStabilityIT.java](java/cuvs-java/src/test/java/com/nvidia/cuvs/CagraMultiThreadStabilityIT.java)
- [java/cuvs-java/src/test/java/com/nvidia/cuvs/CagraRandomizedIT.java](java/cuvs-java/src/test/java/com/nvidia/cuvs/CagraRandomizedIT.java)
- [java/cuvs-java/src/test/java/com/nvidia/cuvs/CheckedCuVSResources.java](java/cuvs-java/src/test/java/com/nvidia/cuvs/CheckedCuVSResources.java)
- [java/cuvs-java/src/test/java/com/nvidia/cuvs/CuVSMatrixIT.java](java/cuvs-java/src/test/java/com/nvidia/cuvs/CuVSMatrixIT.java)
- [java/cuvs-java/src/test/java/com/nvidia/cuvs/CuVSResourcesIT.java](java/cuvs-java/src/test/java/com/nvidia/cuvs/CuVSResourcesIT.java)
- [java/cuvs-java/src/test/java/com/nvidia/cuvs/CuVSTestCase.java](java/cuvs-java/src/test/java/com/nvidia/cuvs/CuVSTestCase.java)
- [java/cuvs-java/src/test/java/com/nvidia/cuvs/HnswAceBuildAndSearchIT.java](java/cuvs-java/src/test/java/com/nvidia/cuvs/HnswAceBuildAndSearchIT.java)
- [java/cuvs-java/src/test/java/com/nvidia/cuvs/HnswBuildAndSearchIT.java](java/cuvs-java/src/test/java/com/nvidia/cuvs/HnswBuildAndSearchIT.java)
- [java/cuvs-java/src/test/java/com/nvidia/cuvs/HnswRandomizedIT.java](java/cuvs-java/src/test/java/com/nvidia/cuvs/HnswRandomizedIT.java)
- [java/cuvs-java/src/test/java/com/nvidia/cuvs/OmpThreadsIT.java](java/cuvs-java/src/test/java/com/nvidia/cuvs/OmpThreadsIT.java)
- [java/panama-bindings/headers.h](java/panama-bindings/headers.h)

</details>



## Purpose and scope

`cuvs-java` provides Java interfaces to cuVS operations through the Foreign Function & Memory (FFM) API. This parent page outlines the Java-to-native boundary, resource and matrix concepts, index implementations, provider SPI, and how the Lucene integration fits into the Java layer. For details on the Lucene codecs and queries, see [cuvs-lucene: GPU-Accelerated Lucene Codecs](#5.2.1). [java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/common/Util.java:19-27](), [java/cuvs-java/src/main/java/com/nvidia/cuvs/spi/CuVSProvider.java:15-18]()

Sources: [java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/common/Util.java:19-27](), [java/cuvs-java/src/main/java/com/nvidia/cuvs/spi/CuVSProvider.java:15-18]()

## Architecture and native interop

The Java implementation uses FFM types such as `MemorySegment` and `Arena` to represent and scope native memory. Generated bindings in `com.nvidia.cuvs.internal.panama` expose native functions and layouts; `Util` supplies shared linker, symbol lookup, tensor preparation, and native error-checking helpers. [java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/common/Util.java:19-27](), [java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/common/Util.java:73-84](), [java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/common/Util.java:119-142]()

### Data flow and memory management

Matrices are passed through the native boundary as tensor representations. For example, the brute-force implementation prepares a tensor from device memory and invokes native build operations; the HNSW implementation prepares query, neighbor, and distance tensors for its search call. [java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/BruteForceIndexImpl.java:126-152](), [java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/HnswIndexImpl.java:112-140]()

The public `CuVSProvider` interface exposes builders for host and device matrices, including stride-aware variants, as well as factories for matrices backed by native memory. This separates the Java-facing matrix API from provider-specific allocation and construction. [java/cuvs-java/src/main/java/com/nvidia/cuvs/spi/CuVSProvider.java:65-120]()

### Natural Language to Code Entity Space: Native interop

Title: "Java FFM Native Interop"
```mermaid
graph LR
    Matrix["CuVSMatrix"]
    Internal["CuVSMatrixInternal"]
    Tensor["prepareTensor"]
    Layouts["DLManagedTensor / DLTensor"]
    Native["cuvsBruteForceBuild"]
    Matrix --> Internal
    Internal --> Tensor
    Tensor --> Layouts
    Layouts --> Native
```

Sources: [java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/BruteForceIndexImpl.java:116-152](), [java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/common/Util.java:13-18]()

## Core components

### `CuVSResources` lifecycle

Index builders and search operations receive a `CuVSResources` instance. The provider SPI defines resource creation, and index implementations access the resource handle while making native calls. Callers should manage resources and indexes as separate closeable objects; integration tests demonstrate scoped resource and index lifetimes with try-with-resources. [java/cuvs-java/src/main/java/com/nvidia/cuvs/spi/CuVSProvider.java:38-39](), [java/cuvs-java/src/main/java/com/nvidia/cuvs/spi/CuVSProvider.java:131-145](), [java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/CagraIndexImpl.java:66-72](), [java/cuvs-java/src/test/java/com/nvidia/cuvs/CagraBuildAndSearchIT.java:138-150]()

The provider also exposes RMM memory configuration operations. Their availability is mediated through the provider rather than directly through index interfaces. [java/cuvs-java/src/test/java/com/nvidia/cuvs/CagraBuildAndSearchIT.java:55-84]()

Sources: [java/cuvs-java/src/main/java/com/nvidia/cuvs/spi/CuVSProvider.java:38-39](), [java/cuvs-java/src/main/java/com/nvidia/cuvs/spi/CuVSProvider.java:131-145](), [java/cuvs-java/src/test/java/com/nvidia/cuvs/CagraBuildAndSearchIT.java:55-84](), [java/cuvs-java/src/test/java/com/nvidia/cuvs/CagraBuildAndSearchIT.java:138-150]()

### Matrix and tensor boundary

`CuVSProvider` offers host- and device-matrix builders, array-based matrix creation, and native-memory matrix factories. Implementations convert these inputs to tensor structures for native operations; the Java API therefore bridges application data, memory placement, and cuVS native calls. [java/cuvs-java/src/main/java/com/nvidia/cuvs/spi/CuVSProvider.java:65-129](), [java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/common/Util.java:13-18]()

| Java-facing concept | Role in the boundary |
|---|---|
| `CuVSMatrix.Builder<CuVSHostMatrix>` | Build a host-memory matrix through the provider. |
| `CuVSMatrix.Builder<CuVSDeviceMatrix>` | Build a device-memory matrix using `CuVSResources`. |
| `newNativeMatrixBuilder()` | Obtain a `MethodHandle` factory for a matrix backed by a `MemorySegment`. |
| `prepareTensor` | Prepare tensor data for native calls. |

Sources: [java/cuvs-java/src/main/java/com/nvidia/cuvs/spi/CuVSProvider.java:65-120](), [java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/common/Util.java:13-18]()

## Index implementations

The Java API exposes index interfaces and provider builders, while implementation classes translate operations into native calls. The supplied implementations include CAGRA, brute-force, HNSW, and tiered indexes. Their lifecycle and supported operations differ by index; consult the relevant API and implementation for details. [java/cuvs-java/src/main/java/com/nvidia/cuvs/spi/CuVSProvider.java:131-145](), [java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/CagraIndexImpl.java:51-56](), [java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/BruteForceIndexImpl.java:43-54](), [java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/HnswIndexImpl.java:41-51](), [java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/TieredIndexImpl.java:37-52]()

### Natural Language to Code Entity Space: index implementations

Title: "Java Index API to Native Calls"
```mermaid
graph LR
    Cagra["CagraIndex"] --> CagraImpl["CagraIndexImpl"]
    CagraImpl --> CagraNative["cuvsCagraIndexDestroy"]
    Brute["BruteForceIndex"] --> BruteImpl["BruteForceIndexImpl"]
    BruteImpl --> BruteNative["cuvsBruteForceBuild"]
    Hnsw["HnswIndex"] --> HnswImpl["HnswIndexImpl"]
    HnswImpl --> HnswNative["cuvsHnswSearch"]
    Tiered["TieredIndex"] --> TieredImpl["TieredIndexImpl"]
    TieredImpl --> TieredNative["cuvsTieredIndexBuild"]
```

Sources: [java/cuvs-java/src/main/java/com/nvidia/cuvs/CagraIndex.java:14-26](), [java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/CagraIndexImpl.java:148-164](), [java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/BruteForceIndexImpl.java:116-152](), [java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/HnswIndexImpl.java:127-144](), [java/cuvs-java/src/main/java22/com/nvidia/cuvs/internal/TieredIndexImpl.java:134-149]()

## SPI providers

`CuVSProvider` is the extension point for creating resources, matrices, and index builders. The Java 22 `JDKProvider` loads native libraries, checks the native cuVS version against the Maven artifact version, and supplies the FFM-backed implementation. An `UnsupportedProvider` is also present and throws `UnsupportedOperationException` for unsupported operations. [java/cuvs-java/src/main/java/com/nvidia/cuvs/spi/CuVSProvider.java:15-18](), [java/cuvs-java/src/main/java22/com/nvidia/cuvs/spi/JDKProvider.java:148-165](), [java/cuvs-java/src/main/java/com/nvidia/cuvs/spi/UnsupportedProvider.java:15-29]()

Sources: [java/cuvs-java/src/main/java/com/nvidia/cuvs/spi/CuVSProvider.java:15-18](), [java/cuvs-java/src/main/java22/com/nvidia/cuvs/spi/JDKProvider.java:148-165](), [java/cuvs-java/src/main/java/com/nvidia/cuvs/spi/UnsupportedProvider.java:15-29]()

## Build and testing

The Java module is built with Maven. Its integration tests exercise end-to-end index workflows, including CAGRA build, serialization/deserialization, and search; randomized tests also cover different dataset memory kinds and query flows. For build configuration and supported runtime requirements, consult the module’s Maven configuration and Java README. [java/cuvs-java/src/test/java/com/nvidia/cuvs/CagraBuildAndSearchIT.java:129-165](), [java/cuvs-java/src/test/java/com/nvidia/cuvs/CagraRandomizedIT.java:32-46]()

Sources: [java/cuvs-java/src/test/java/com/nvidia/cuvs/CagraBuildAndSearchIT.java:129-165](), [java/cuvs-java/src/test/java/com/nvidia/cuvs/CagraRandomizedIT.java:32-46]()

## Child pages and integrations

The Java bindings also support a Lucene integration for GPU-accelerated vector search. For details on `CuVS2510GPUVectors`, accelerated HNSW codecs, quantized formats, and Lucene query integration, see [cuvs-lucene: GPU-Accelerated Lucene Codecs](#5.2.1). Sources: [java/cuvs-java/src/main/java/com/nvidia/cuvs/spi/CuVSProvider.java:131-145]()

---

# Page: cuvs-lucene: GPU-Accelerated Lucene Codecs

# cuvs-lucene: GPU-Accelerated Lucene Codecs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/java/cuvs-java/pom.xml](examples/java/cuvs-java/pom.xml)
- [examples/java/cuvs-lucene/pom.xml](examples/java/cuvs-lucene/pom.xml)
- [fern/pages/installation/java.md](fern/pages/installation/java.md)
- [fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-acceleratedhnswutils.md](fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-acceleratedhnswutils.md)
- [fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-cuvs2510gpuvectorsformat.md](fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-cuvs2510gpuvectorsformat.md)
- [fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-cuvs2510gpuvectorsreader.md](fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-cuvs2510gpuvectorsreader.md)
- [fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-cuvscodecs.md](fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-cuvscodecs.md)
- [fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-gpuknnfloatvectorquery.md](fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-gpuknnfloatvectorquery.md)
- [fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-lucene104acceleratedhnswscalarquantizedvectorsformat.md](fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-lucene104acceleratedhnswscalarquantizedvectorsformat.md)
- [fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-lucene99acceleratedhnswvectorsformat.md](fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-lucene99acceleratedhnswvectorsformat.md)
- [fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-lucene99acceleratedhnswvectorswriter.md](fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-lucene99acceleratedhnswvectorswriter.md)
- [fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-luceneacceleratedhnswbinaryquantizedvectorsformat.md](fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-luceneacceleratedhnswbinaryquantizedvectorsformat.md)
- [fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-luceneacceleratedhnswbinaryquantizedvectorswriter.md](fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-luceneacceleratedhnswbinaryquantizedvectorswriter.md)
- [fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-luceneacceleratedhnswscalarquantizedvectorsformat.md](fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-luceneacceleratedhnswscalarquantizedvectorsformat.md)
- [fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-luceneacceleratedhnswscalarquantizedvectorswriter.md](fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-luceneacceleratedhnswscalarquantizedvectorswriter.md)
- [fern/pages/user_guide/lucene.md](fern/pages/user_guide/lucene.md)
- [java/cuvs-lucene/MAINTAINING.md](java/cuvs-lucene/MAINTAINING.md)
- [java/cuvs-lucene/README.md](java/cuvs-lucene/README.md)
- [java/cuvs-lucene/build.sh](java/cuvs-lucene/build.sh)
- [java/cuvs-lucene/compat/README.md](java/cuvs-lucene/compat/README.md)
- [java/cuvs-lucene/compat/knn-float-vector-query-102-bits/src/main/java/com/nvidia/cuvs/lucene/CompatKnnFloatVectorQuery.java](java/cuvs-lucene/compat/knn-float-vector-query-102-bits/src/main/java/com/nvidia/cuvs/lucene/CompatKnnFloatVectorQuery.java)
- [java/cuvs-lucene/compat/knn-float-vector-query-103-acceptdocs/src/main/java/com/nvidia/cuvs/lucene/CompatKnnFloatVectorQuery.java](java/cuvs-lucene/compat/knn-float-vector-query-103-acceptdocs/src/main/java/com/nvidia/cuvs/lucene/CompatKnnFloatVectorQuery.java)
- [java/cuvs-lucene/compat/knn-vectors-writer-102-void/src/main/java/com/nvidia/cuvs/lucene/CompatKnnVectorsWriter.java](java/cuvs-lucene/compat/knn-vectors-writer-102-void/src/main/java/com/nvidia/cuvs/lucene/CompatKnnVectorsWriter.java)
- [java/cuvs-lucene/compat/knn-vectors-writer-105-iorunnable/src/main/java/com/nvidia/cuvs/lucene/CompatKnnVectorsWriter.java](java/cuvs-lucene/compat/knn-vectors-writer-105-iorunnable/src/main/java/com/nvidia/cuvs/lucene/CompatKnnVectorsWriter.java)
- [java/cuvs-lucene/lucene-10.2/src/main/java/com/nvidia/cuvs/lucene/LuceneCompat.java](java/cuvs-lucene/lucene-10.2/src/main/java/com/nvidia/cuvs/lucene/LuceneCompat.java)
- [java/cuvs-lucene/lucene-10.3/src/main/java/com/nvidia/cuvs/lucene/LuceneCompat.java](java/cuvs-lucene/lucene-10.3/src/main/java/com/nvidia/cuvs/lucene/LuceneCompat.java)
- [java/cuvs-lucene/lucene-10.4/src/main/java/com/nvidia/cuvs/lucene/LuceneCompat.java](java/cuvs-lucene/lucene-10.4/src/main/java/com/nvidia/cuvs/lucene/LuceneCompat.java)
- [java/cuvs-lucene/pom.xml](java/cuvs-lucene/pom.xml)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/AcceleratedHNSWParams.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/AcceleratedHNSWParams.java)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/AcceleratedHNSWUtils.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/AcceleratedHNSWUtils.java)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/BaseAcceleratedHNSWScalarQuantizedVectorsFormat.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/BaseAcceleratedHNSWScalarQuantizedVectorsFormat.java)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUSearchCodec.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUSearchCodec.java)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsFormat.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsFormat.java)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsReader.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsReader.java)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsWriter.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsWriter.java)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVSCodecs.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVSCodecs.java)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/FilterBitsetCache.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/FilterBitsetCache.java)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/FilterCuVSProvider.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/FilterCuVSProvider.java)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/GPUFieldWriter.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/GPUFieldWriter.java)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/GPUIndex.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/GPUIndex.java)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/GPUKnnFloatVectorQuery.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/GPUKnnFloatVectorQuery.java)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/GPUSearchParams.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/GPUSearchParams.java)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/Lucene101AcceleratedHNSWCodec.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/Lucene101AcceleratedHNSWCodec.java)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/Lucene99AcceleratedHNSWVectorsFormat.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/Lucene99AcceleratedHNSWVectorsFormat.java)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/Lucene99AcceleratedHNSWVectorsWriter.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/Lucene99AcceleratedHNSWVectorsWriter.java)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/LuceneAcceleratedHNSWBinaryQuantizedCodec.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/LuceneAcceleratedHNSWBinaryQuantizedCodec.java)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/LuceneAcceleratedHNSWBinaryQuantizedVectorsFormat.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/LuceneAcceleratedHNSWBinaryQuantizedVectorsFormat.java)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/LuceneAcceleratedHNSWBinaryQuantizedVectorsWriter.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/LuceneAcceleratedHNSWBinaryQuantizedVectorsWriter.java)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/LuceneAcceleratedHNSWScalarQuantizedCodec.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/LuceneAcceleratedHNSWScalarQuantizedCodec.java)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/LuceneAcceleratedHNSWScalarQuantizedVectorsFormat.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/LuceneAcceleratedHNSWScalarQuantizedVectorsFormat.java)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/LuceneAcceleratedHNSWScalarQuantizedVectorsWriter.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/LuceneAcceleratedHNSWScalarQuantizedVectorsWriter.java)
- [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/Utils.java](java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/Utils.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestAcceleratedHNSWDeletedDocuments.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestAcceleratedHNSWDeletedDocuments.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestAcceleratedHNSWParams.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestAcceleratedHNSWParams.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestAcceleratedHNSWVectorsFormatThrowableHandling.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestAcceleratedHNSWVectorsFormatThrowableHandling.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestBackCompat.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestBackCompat.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCagraToHnswSerializationAndSearch.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCagraToHnswSerializationAndSearch.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCagraToHnswSerializationAndSearchWithFallbackWriter.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCagraToHnswSerializationAndSearchWithFallbackWriter.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCompatKnnFloatVectorQuery.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCompatKnnFloatVectorQuery.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCuVSAcceleratedHNSWDeletedDocuments.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCuVSAcceleratedHNSWDeletedDocuments.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCuVSAcceleratedHNSWGaps.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCuVSAcceleratedHNSWGaps.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCuVSDeletedDocuments.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCuVSDeletedDocuments.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCuVSGaps.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCuVSGaps.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCuVSRandomizedHNSWVectorSearch.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCuVSRandomizedHNSWVectorSearch.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCuVSRandomizedVectorSearch.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCuVSRandomizedVectorSearch.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCuVSVectorsFormat.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCuVSVectorsFormat.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestFilterBitsetCache.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestFilterBitsetCache.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestGPUSearchParams.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestGPUSearchParams.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestGPUSelectiveFilterFallback.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestGPUSelectiveFilterFallback.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestLucene99AcceleratedHNSWVectorsFormat.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestLucene99AcceleratedHNSWVectorsFormat.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestMerge.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestMerge.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestMultiSegmentGPUFilterConcurrency.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestMultiSegmentGPUFilterConcurrency.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestQuantizedVectorsFormats.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestQuantizedVectorsFormats.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestScalarQuantization.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestScalarQuantization.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestScalarQuantizedCagraGraph.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestScalarQuantizedCagraGraph.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestSearchSegmentsOpenedForMerge.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestSearchSegmentsOpenedForMerge.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestUtils.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestUtils.java)
- [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestUtilsThrowableHandling.java](java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestUtilsThrowableHandling.java)

</details>



## Purpose and Scope

`cuvs-lucene` provides pluggable Apache Lucene codecs that use cuVS to offload vector-index construction and, for some codecs, search to NVIDIA GPUs. It supports Lucene 10.2 through 10.6. The codecs integrate through Lucene’s vector-format APIs, allowing applications to select GPU-backed behavior through codec configuration rather than replacing Lucene’s indexing and search APIs. [java/cuvs-lucene/README.md:1-16]()

This page covers the GPU-vector format and its reader/writer, accelerated HNSW codecs, GPU query and filtering paths, merge-related behavior, version-specific compatibility modules, and the build and test workflow. [java/cuvs-lucene/README.md:16-32]()[java/cuvs-lucene/pom.xml:57-88]()

Sources: `java/cuvs-lucene/README.md:1-16`, `java/cuvs-lucene/pom.xml:57-88`

---

## Codecs and Formats Architecture

The codecs provide two main operating patterns:

- `CuVSCodecs.acceleratedHNSW()` builds an HNSW graph using the GPU when available, but writes the standard Lucene HNSW on-disk format. Search can therefore use Lucene’s standard reader and does not require a GPU. If no GPU is available, graph construction falls back to the CPU. [java/cuvs-lucene/README.md:18-20]()
- `CuVSCodecs.acceleratedHNSWScalarQuantized()` and `CuVSCodecs.acceleratedHNSWBinaryQuantized()` provide scalar-quantized and binary-quantized variants of the accelerated HNSW path. [java/cuvs-lucene/README.md:20-23]()
- `CuVSCodecs.gpuSearch()` selects GPU-accelerated construction and GPU search; this codec requires a GPU. [java/cuvs-lucene/README.md:22-23]()

The GPU-search format uses `CuVS2510GPUVectorsWriter` and `CuVS2510GPUVectorsReader`. The writer accepts Lucene float32 vector fields, creates per-field GPU indexes according to `GPUSearchParams`, and writes index and metadata files for a segment. [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsWriter.java:60-73]()[java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsWriter.java:114-148]()[java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsWriter.java:150-165]()

### Natural-language concepts mapped to code entities

**GPU codec construction and serialized segment files**

```mermaid
graph TD
    IndexWriter["Lucene IndexWriter"] -->|"selects vector format"| CuVS2510GPUVectorsFormat["CuVS2510GPUVectorsFormat"]
    CuVS2510GPUVectorsFormat -->|"creates"| CuVS2510GPUVectorsWriter["CuVS2510GPUVectorsWriter"]
    CuVS2510GPUVectorsWriter -->|"accepts FLOAT32 field"| addField["addField(FieldInfo)"]
    addField -->|"delegates raw vectors"| FlatVectorsWriter["FlatVectorsWriter"]
    addField -->|"tracks GPU field"| GPUFieldWriter["GPUFieldWriter"]
    CuVS2510GPUVectorsWriter -->|"writes segment outputs"| IndexOutput["IndexOutput"]
    IndexOutput -->|"metadata extension"| CUVS_META_CODEC_EXT["CUVS_META_CODEC_EXT"]
    IndexOutput -->|"index extension"| CUVS_INDEX_EXT["CUVS_INDEX_EXT"]
```

Sources: `java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsWriter.java:7-14`, `java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsWriter.java:60-73`, `java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsWriter.java:114-165`

Lucene’s codec API changes between minor versions. The Maven parent declares one module per supported Lucene release; each module compiles shared sources from `../src` and selects compatibility implementations from `../compat`. [java/cuvs-lucene/pom.xml:57-88]() The project documents that release-specific codec classes can differ—for example, `Lucene101AcceleratedHNSWCodec` is used for Lucene 10.2, `Lucene103AcceleratedHNSWCodec` for 10.3, and `Lucene104AcceleratedHNSWCodec` for 10.4–10.6. [java/cuvs-lucene/README.md:25-32]()

Sources: `java/cuvs-lucene/pom.xml:57-88`, `java/cuvs-lucene/README.md:25-32`

---

## Index Writers and Readers

### `CuVS2510GPUVectorsWriter` and `CuVS2510GPUVectorsReader`

`CuVS2510GPUVectorsWriter` extends `CompatKnnVectorsWriter`. Its constructor creates the segment’s metadata and GPU-index outputs and writes codec headers containing the current format version, segment ID, and suffix. [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsWriter.java:55-60]()[java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsWriter.java:114-148]()

The writer’s `IndexType` supports three configurations: CAGRA, brute force, or both. When Lucene adds a field, `addField(FieldInfo)` rejects any encoding other than `FLOAT32`, delegates raw-vector writing to the supplied `FlatVectorsWriter`, wraps its field writer in a `GPUFieldWriter`, and tracks that GPU field writer for subsequent work. [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsWriter.java:76-103]()[java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsWriter.java:150-165]()

The visible writer implementation also shows the purpose of `writeFieldInternal`: it handles empty fields separately and otherwise proceeds to write one or more configured index types. The method’s detailed build and serialization steps continue beyond the provided excerpt. [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsWriter.java:167-182]()

`CuVS2510GPUVectorsReader` extends `CompatKnnVectorsReader`, keeps the raw-vector `FlatVectorsReader`, field metadata, GPU-index maps, and the GPU-index input. It validates the metadata codec header and reads field metadata during construction. [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsReader.java:57-92]()[java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsReader.java:102-147]()

A reader opened for a merge does not eagerly load GPU indexes. This reduces device-memory use during merges by approximately 50%; if a pooled merge reader is also used for a near-real-time search, it loads the requested field’s index on first use. [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsReader.java:146-154]() The reader API documentation describes `doSearch` as using CAGRA or brute force for float vectors, while byte-vector access and byte-vector search are unsupported. [fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-cuvs2510gpuvectorsreader.md:82-102]()

### Accelerated HNSW writers

`Lucene99AcceleratedHNSWVectorsWriter` extends `CompatKnnVectorsWriter` and writes an HNSW-format index. Its constructor creates the HNSW metadata and vector-index files and writes Lucene codec headers. [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/Lucene99AcceleratedHNSWVectorsWriter.java:50-71]()[java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/Lucene99AcceleratedHNSWVectorsWriter.java:81-119]()

For each field, `addField(FieldInfo)` requires float32 vectors and registers the field with the flat writer and a `FieldWriter`. The flush/sorting path in `writeFieldInternal` handles trivial fields separately; otherwise it creates a host matrix, adds each vector, and passes the built matrix to `writeNonTrivialField`. [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/Lucene99AcceleratedHNSWVectorsWriter.java:121-159]()

**Natural-language concepts mapped to code entities: segment writing and reading**

```mermaid
graph TD
    SegmentWriteState["SegmentWriteState"] -->|"initializes"| CuVS2510GPUVectorsWriter["CuVS2510GPUVectorsWriter"]
    CuVS2510GPUVectorsWriter -->|"validates encoding"| FLOAT32["FLOAT32"]
    CuVS2510GPUVectorsWriter -->|"delegates vector storage"| FlatVectorsWriter["FlatVectorsWriter"]
    CuVS2510GPUVectorsWriter -->|"writes metadata and index"| CUVS_META_CODEC_EXT["CUVS_META_CODEC_EXT"]
    CuVS2510GPUVectorsWriter -->|"writes metadata and index"| CUVS_INDEX_EXT["CUVS_INDEX_EXT"]
    SegmentReadState["SegmentReadState"] -->|"initializes"| CuVS2510GPUVectorsReader["CuVS2510GPUVectorsReader"]
    CuVS2510GPUVectorsReader -->|"checks header and reads fields"| readFields["readFields(meta)"]
    SegmentReadState -->|"merge context"| IOContext["IOContext"]
    IOContext -->|"avoids eager GPU loading"| lazyIndices["lazyIndices"]
    lazyIndices -->|"first-use loading"| getCagraIndexForField["getCagraIndexForField(field)"]
```

Sources: `java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsWriter.java:114-165`, `java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsReader.java:75-92`, `java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsReader.java:102-154`, `fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-cuvs2510gpuvectorsreader.md:104-133`

Sources: `java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsWriter.java:55-73`, `java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsWriter.java:76-103`, `java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsWriter.java:114-182`, `java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsReader.java:57-154`, `java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/Lucene99AcceleratedHNSWVectorsWriter.java:50-159`, `fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-cuvs2510gpuvectorsreader.md:82-102`

---

## GPU Search and Query Execution

`GPUKnnFloatVectorQuery` extends the Lucene float-vector query path for GPU-only search. When all index segments use `CuVS2510GPUVectorsReader`, its optimized rewrite path can submit one cuVS multi-partition search, with one Lucene segment per cuVS partition. cuVS performs per-partition CAGRA searches, distance post-processing, and cross-partition top-k merging; the host maps the results back to Lucene document IDs. [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/GPUKnnFloatVectorQuery.java:48-57]()

The optimized path can pass one filter handle per segment. When the query has an explicit filter or a segment has deleted documents, the acceptance mask combines the filter with live documents. Host-side packed arrays are cached by filter, single-segment reader key, and field; the filter handle caches device upload across threads. [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/GPUKnnFloatVectorQuery.java:59-63]()

The query falls back to Lucene’s per-segment path when segments use mixed reader types, a segment lacks a CAGRA index for the field, or the graphs have different degrees. It also falls back when Lucene’s exact-search rules for selective filters apply. [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/GPUKnnFloatVectorQuery.java:65-82]() In the per-leaf path, a segment with only a CAGRA index has a bounded result count: at most 1024 hits, or 512 with `SINGLE_CTA`. If Lucene expects more, that segment is searched exactly on the CPU; a brute-force index avoids that particular CAGRA result limit. [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/GPUKnnFloatVectorQuery.java:84-87]()

**GPU query path and fallback conditions**

```mermaid
graph TD
    GPUKnnFloatVectorQuery["GPUKnnFloatVectorQuery"] -->|"checks segment compatibility"| OptimizedPath["multi-partition search"]
    OptimizedPath -->|"requires CuVS2510GPUVectorsReader"| CuVS2510GPUVectorsReader["CuVS2510GPUVectorsReader"]
    OptimizedPath -->|"submits partitions"| searchCagraMultiPartition["searchCagraMultiPartition"]
    searchCagraMultiPartition -->|"uses GPU resources"| CuVSResources["CuVSResources"]
    searchCagraMultiPartition -->|"applies per-segment filters"| FilterBitsetHandle["FilterBitsetHandle"]
    OptimizedPath -->|"maps results to Lucene IDs"| DocIds["Lucene doc IDs"]
    GPUKnnFloatVectorQuery -->|"mixed readers, missing CAGRA, degree mismatch"| PerLeafFallback["Lucene per-leaf path"]
    GPUKnnFloatVectorQuery -->|"selective filter or insufficient approximate hits"| ExactFallback["Lucene exact-search rules"]
```

Sources: `java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/GPUKnnFloatVectorQuery.java:48-87`, `java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/FilterCuVSProvider.java:69-83`

Sources: `java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/GPUKnnFloatVectorQuery.java:48-87`, `java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/FilterCuVSProvider.java:69-83`

---

## Parameters and Factories

The GPU-vector writer receives `GPUSearchParams`, while the accelerated-HNSW writer receives `AcceleratedHNSWParams`. The shown writer constructors establish these parameter-object boundaries; detailed parameter fields and defaults are not included in the provided source excerpts. [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsWriter.java:69-73]()[java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsWriter.java:105-120]()[java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/Lucene99AcceleratedHNSWVectorsWriter.java:62-90]()

`GPUKnnFloatVectorQuery` exposes bounds for search configuration: `MIN_ITOPK`, `MAX_ITOPK`, `MAX_SINGLE_CTA_ITOPK`, and `MIN_SEARCH_WIDTH`. Its documentation cautions that the representational `MAX_ITOPK` is not a practical supported maximum, since native CAGRA may reject oversized combinations based on search width, iteration count, graph degree, and dataset size. [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/GPUKnnFloatVectorQuery.java:91-120]()

| Configuration surface | Code entity | Role |
| --- | --- | --- |
| GPU index construction/search | `GPUSearchParams` | Passed to `CuVS2510GPUVectorsWriter`. [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsWriter.java:69-73]() |
| Accelerated HNSW construction | `AcceleratedHNSWParams` | Passed to `Lucene99AcceleratedHNSWVectorsWriter`. [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/Lucene99AcceleratedHNSWVectorsWriter.java:62-90]() |
| CAGRA query intermediate results | `MIN_ITOPK`, `MAX_ITOPK`, `MAX_SINGLE_CTA_ITOPK` | Bounds and documented algorithm constraints. [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/GPUKnnFloatVectorQuery.java:91-117]() |
| CAGRA entry-point search width | `MIN_SEARCH_WIDTH` | Minimum supported search width. [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/GPUKnnFloatVectorQuery.java:119-120]() |

Sources: `java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsWriter.java:69-73`, `java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsWriter.java:105-120`, `java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/Lucene99AcceleratedHNSWVectorsWriter.java:62-90`, `java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/GPUKnnFloatVectorQuery.java:91-120`

---

## Segment Merging and Deleted-Document Handling

A merge-opened `CuVS2510GPUVectorsReader` avoids eager GPU-index loading, and the reader documentation describes `getMergeInstance()` and `finishMerge()` as part of the raw-vector merge lifecycle. This separates merge-time raw-vector access from retaining all participating GPU indexes on the device. [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsReader.java:146-154]()[fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-cuvs2510gpuvectorsreader.md:190-218]()

For GPU query filtering, deleted documents are incorporated into each segment’s acceptance mask when any segment has live-document deletes. The GPU query combines that mask with an explicit filter when present. [java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/GPUKnnFloatVectorQuery.java:59-63]()

The supplied test utility `assertVectorsKeepTheirDocuments` checks vector/document association by stored document ID rather than assuming that merge output preserves ordinal order. Its comments explain that merge policies can shuffle segments and reorder document IDs. [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestUtils.java:49-90]()

Sources: `java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/CuVS2510GPUVectorsReader.java:146-154`, `fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-cuvs2510gpuvectorsreader.md:190-218`, `java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/GPUKnnFloatVectorQuery.java:59-63`, `java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestUtils.java:49-90`

---

## Compatibility Modules

The Maven parent defines modules for Lucene 10.2, 10.3, 10.4, 10.5, and 10.6, plus a relocation module. It points modules at shared sources in `../src` and compatibility sources in `../compat`; modules select a compatibility variant for each API that differs between Lucene releases. [java/cuvs-lucene/pom.xml:57-88]()

The README advises applications to depend on the artifact matching their Lucene minor version. Calling `CuVSCodecs.checkLuceneVersion()` at startup can fail early when the wrong artifact is used. [java/cuvs-lucene/README.md:48-66]() The Maven parent also declares Lucene core and backward-codecs dependencies using the module’s `lucene.version` property. [java/cuvs-lucene/pom.xml:145-164]()

Sources: `java/cuvs-lucene/pom.xml:57-88`, `java/cuvs-lucene/pom.xml:145-164`, `java/cuvs-lucene/README.md:48-66`

---

## Tests

`TestCagraToHnswSerializationAndSearch` verifies that an accelerated-HNSW codec can index a generated dataset, reopen the index, retrieve vector values with the expected dimensions and count, and search for approximate nearest neighbors. It also has a single-vector test that verifies indexing, reopening, and finding the indexed vector. [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCagraToHnswSerializationAndSearch.java:42-115]()[java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCagraToHnswSerializationAndSearch.java:117-161]()

`TestUtils.assertSearchFindsNearestNeighbors` compares query results with a brute-force reference and checks result count, distinct document IDs, ordering, and approximate-neighbor recall. `assertVectorsKeepTheirDocuments` checks that vectors remain associated with their original stored IDs. [java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestUtils.java:49-90]()[java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestUtils.java:93-145]()

Sources: `java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCagraToHnswSerializationAndSearch.java:42-115`, `java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestCagraToHnswSerializationAndSearch.java:117-161`, `java/cuvs-lucene/src/test/java/com/nvidia/cuvs/lucene/TestUtils.java:49-145`

---

## Build System, Maven Configuration, and Test Workflow

The parent POM defines the `com.nvidia.cuvs.lucene` group, the `cuvs-lucene-parent` artifact, Java compiler release 21, and Lucene-version-specific modules. [java/cuvs-lucene/pom.xml:9-24]()[java/cuvs-lucene/pom.xml:61-88]() The build script checks for the locally installed `cuvs-java` artifact, adds the native library directory to `LD_LIBRARY_PATH` when available, and runs `mvn clean install` across the Lucene modules. Tests run when `--run-java-tests` is supplied; otherwise the script adds `-DskipTests`. [java/cuvs-lucene/build.sh:17-40]()[java/cuvs-lucene/build.sh:43-49]()

The README gives the full repository build command as `./build.sh libcuvs java lucene`; when the native libraries and Java bindings are already available, the Lucene-only target can be built with `./build.sh lucene`. [java/cuvs-lucene/README.md:68-82]()

**Build and verification flow**

```mermaid
graph TD
    NativeBuild["./build.sh libcuvs java"] -->|"installs local artifact"| cuvsJava["com.nvidia.cuvs:cuvs-java"]
    cuvsJava -->|"dependency for"| cuvsLucene["java/cuvs-lucene"]
    cuvsLucene -->|"runs Maven reactor"| MavenModules["lucene-10.2 through lucene-10.6"]
    MavenModules -->|"shared implementation"| SharedSources["../src"]
    MavenModules -->|"release-specific APIs"| CompatSources["../compat"]
    MavenModules -->|"optional test run"| runJavaTests["--run-java-tests"]
    MavenModules -->|"installs artifacts"| LocalMavenRepo["~/.m2/repository"]
```

Sources: `java/cuvs-lucene/build.sh:17-49`, `java/cuvs-lucene/pom.xml:57-88`

Sources: `java/cuvs-lucene/pom.xml:9-24`, `java/cuvs-lucene/pom.xml:61-88`, `java/cuvs-lucene/build.sh:17-49`, `java/cuvs-lucene/README.md:68-82`

---

# Page: Rust Bindings

# Rust Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish-rust.yaml](.github/workflows/publish-rust.yaml)
- [rust/cuvs-sys/build.rs](rust/cuvs-sys/build.rs)
- [rust/cuvs-sys/cuvs_c_wrapper.h](rust/cuvs-sys/cuvs_c_wrapper.h)
- [rust/cuvs/Cargo.toml](rust/cuvs/Cargo.toml)
- [rust/cuvs/examples/cagra.rs](rust/cuvs/examples/cagra.rs)
- [rust/cuvs/src/cluster/kmeans/mod.rs](rust/cuvs/src/cluster/kmeans/mod.rs)
- [rust/cuvs/src/cluster/kmeans/params.rs](rust/cuvs/src/cluster/kmeans/params.rs)
- [rust/cuvs/src/cluster/mod.rs](rust/cuvs/src/cluster/mod.rs)
- [rust/cuvs/src/distance/mod.rs](rust/cuvs/src/distance/mod.rs)
- [rust/cuvs/src/dlpack.rs](rust/cuvs/src/dlpack.rs)
- [rust/cuvs/src/error.rs](rust/cuvs/src/error.rs)
- [rust/cuvs/src/lib.rs](rust/cuvs/src/lib.rs)
- [rust/cuvs/src/resources.rs](rust/cuvs/src/resources.rs)

</details>



## Purpose and Scope

The Rust bindings expose cuVS functionality through the `cuvs` crate, with low-level FFI supplied by `cuvs-sys`. The high-level crate provides modules for neighbors, clustering, distance operations, DLPack tensor interoperability, resources, and errors [rust/cuvs/src/lib.rs:6-27](). This page covers the Rust-facing API and data flow, the sys-crate build script, tensor borrowing, representative index and algorithm APIs, and release publishing.

Sources: [rust/cuvs/src/lib.rs:6-27]()

---

## Crate Structure and Cargo Workspace

The high-level package is named `cuvs`, and declares its version, edition, repository, homepage, authors, and license through workspace metadata. It depends on `cuvs-sys` as well as `bon`, `thiserror`, and `tinyvec`; its `doc-only` feature forwards to `cuvs-sys/doc-only` [rust/cuvs/Cargo.toml:1-19](). The crate root imports `cuvs_sys` as `ffi`, exposes the public API modules, and re-exports `Resources`, `LibraryError`, and the principal DLPack traits and view types [rust/cuvs/src/lib.rs:10-27]().

`cuvs-sys` is the low-level boundary used by the high-level crate: the build script locates cuVS metadata and can generate bindings, while `cuvs` calls the resulting FFI through its internal `ffi` alias [rust/cuvs-sys/build.rs:41-68](), [rust/cuvs/src/lib.rs:10-10]().

### Cargo Workspace and Publishing Data Flow

```mermaid
graph TD
    subgraph "Rust crates"
        Sys["cuvs-sys"]
        Main["cuvs"]
        FFI["ffi alias in cuvs"]
        Sys -->|"dependency"| Main
        Main -->|"extern crate cuvs_sys as ffi"| FFI
    end
    subgraph "Release publishing"
        Workflow["publish-rust.yaml"]
        SysPublish["cargo publish in rust/cuvs-sys"]
        Wait["sleep 30"]
        MainPublish["cargo publish in rust/cuvs"]
        Registry["crates.io"]
        Workflow -->|"release build only"| SysPublish
        SysPublish --> Wait
        Wait --> MainPublish
        SysPublish --> Registry
        MainPublish --> Registry
    end
```

Sources: [rust/cuvs/Cargo.toml:15-19](), [rust/cuvs/src/lib.rs:10-10](), [.github/workflows/publish-rust.yaml:27-36](), [.github/workflows/publish-rust.yaml:52-63]()

---

## Bindgen-Based Sys Crate Build

The `cuvs-sys` build script has a `generate_bindings` function gated by the `generate-bindings` feature. It configures `bindgen` to parse `cuvs_c_wrapper.h`, require `cuvsError_t`, allow functions matching `cuvs.*`, allow and rustify types matching `(cuvs|DL).*`, and block CUDA items that are supplied separately [rust/cuvs-sys/build.rs:8-38](). The wrapper header includes `<cuvs/core/all.h>` as the base header set for Rust bindings [rust/cuvs-sys/cuvs_c_wrapper.h:6-8]().

### Build Process Workflow

1. The script emits Cargo rerun directives for `cmake.rs`, the CUDA stub header, and several environment variables [rust/cuvs-sys/build.rs:41-47]().
2. If `doc-only` is enabled, `main` returns without locating cuVS [rust/cuvs-sys/build.rs:49-51]().
3. Otherwise, `main` calls `cmake::locate_cuvs()` and exits with an error if locating metadata fails [rust/cuvs-sys/build.rs:53-59]().
4. The resulting include and library directories are exposed as Cargo metadata named `include` and `lib` [rust/cuvs-sys/build.rs:61-64]().
5. With `generate-bindings` enabled, the located include paths are passed to `generate_bindings`, which writes `cuvs_bindings.rs` under Cargo’s `OUT_DIR` [rust/cuvs-sys/build.rs:12-38](), [rust/cuvs-sys/build.rs:66-67]().

### Bindgen-to-FFI Flow

```mermaid
flowchart LR
    Header["cuvs_c_wrapper.h"]
    Stub["bindgen-stubs include"]
    Locate["cmake::locate_cuvs"]
    Include["metadata.include_dir"]
    Bindgen["bindgen::Builder"]
    Output["OUT_DIR/cuvs_bindings.rs"]
    High["cuvs ffi alias"]
    Header --> Bindgen
    Stub --> Bindgen
    Locate --> Include
    Include --> Bindgen
    Bindgen -->|"generate and write"| Output
    Output -->|"low-level declarations consumed as ffi"| High
```

Sources: [rust/cuvs-sys/cuvs_c_wrapper.h:6-8](), [rust/cuvs-sys/build.rs:12-38](), [rust/cuvs-sys/build.rs:53-67](), [rust/cuvs/src/lib.rs:10-10]()

---

## Managed Tensors and DLPack Interop

The `cuvs::dlpack` module passes tensors across the C library boundary using the DLPack ABI. It does not provide a public tensor-storage type: callers implement `AsDlTensor` for read-only inputs and `AsDlTensorMut` for writable outputs. The returned views are non-owning, and the Rust borrow ties the view lifetime to the value that owns the underlying buffer [rust/cuvs/src/dlpack.rs:6-25](), [rust/cuvs/src/dlpack.rs:89-100]().

`DType` maps a Rust element type to DLPack metadata; built-in implementations cover signed and unsigned integers and `f32`/`f64` [rust/cuvs/src/dlpack.rs:102-125](). `DLTensorView` stores the data pointer, device, dtype, shape, optional strides, and a lifetime marker [rust/cuvs/src/dlpack.rs:163-172](). A crate-private `ManagedTensorRef` wraps `ffi::DLManagedTensor` with a lifetime marker and provides a pointer for FFI calls [rust/cuvs/src/dlpack.rs:146-160]().

The supported-device helper recognizes CUDA and CUDA-managed device types [rust/cuvs/src/dlpack.rs:36-44](). Tensor conversion can report unsupported devices or dtypes, mismatched stride rank, or invalid metadata through `DLPackError` [rust/cuvs/src/dlpack.rs:128-144]().

### Natural Language to Code Entity Space: Tensor Borrowing

```mermaid
graph LR
    subgraph "Natural Language Space"
        Input["Read-only input tensor"]
        Output["Writable output tensor"]
        Type["Element type metadata"]
        Borrow["Borrowed tensor view"]
    end
    subgraph "Code Entity Space"
        TraitIn["AsDlTensor"]
        TraitOut["AsDlTensorMut"]
        DType["DType"]
        View["DLTensorView<'a>"]
        ViewMut["DLTensorViewMut<'a>"]
        Managed["ManagedTensorRef<'a>"]
        ABI["ffi::DLManagedTensor"]
    end
    Input --> TraitIn
    Output --> TraitOut
    Type --> DType
    Borrow --> View
    Borrow --> ViewMut
    TraitIn --> View
    TraitOut --> ViewMut
    View --> Managed
    ViewMut --> Managed
    Managed --> ABI
```

Sources: [rust/cuvs/src/dlpack.rs:6-25](), [rust/cuvs/src/dlpack.rs:89-104](), [rust/cuvs/src/dlpack.rs:146-172]()

### Tensor Data Flow into a C API Call

`pairwise_distance` demonstrates the common tensor-to-FFI pattern: convert input values with `as_dl_tensor`, convert the output with `as_dl_tensor_mut`, then pass their DLPack representations along with the `Resources` handle to the C API [rust/cuvs/src/distance/mod.rs:152-185](). The DLPack view and managed-tensor wrapper are temporary interop structures; the Rust binding borrows the caller’s storage rather than owning it [rust/cuvs/src/dlpack.rs:17-25](), [rust/cuvs/src/dlpack.rs:146-160]().

Sources: [rust/cuvs/src/distance/mod.rs:152-185](), [rust/cuvs/src/dlpack.rs:17-25](), [rust/cuvs/src/dlpack.rs:146-160]()

---

## High-Level Index APIs

The crate root exposes `neighbors` as a public module [rust/cuvs/src/lib.rs:12-19](). The supplied CAGRA example demonstrates the high-level index API: it builds an `Index` from a dataset using `IndexParams`, then prepares query, neighbor, and distance tensors and creates `SearchParams` for the search path [rust/cuvs/examples/cagra.rs:22-27](), [rust/cuvs/examples/cagra.rs:177-204](). The example uses a user-defined `CudaTensor` implementing the public DLPack adapter traits, illustrating that the index API accepts caller-managed device memory [rust/cuvs/examples/cagra.rs:70-75](), [rust/cuvs/examples/cagra.rs:149-175]().

| API entity | Role |
|---|---|
| `cuvs::neighbors::cagra::Index` | CAGRA index built from a dataset [rust/cuvs/examples/cagra.rs:22-27](), [rust/cuvs/examples/cagra.rs:190-193]() |
| `IndexParams` | Builder input for index construction [rust/cuvs/examples/cagra.rs:27-27](), [rust/cuvs/examples/cagra.rs:190-192]() |
| `SearchParams` | Builder input for search [rust/cuvs/examples/cagra.rs:27-27](), [rust/cuvs/examples/cagra.rs:201-204]() |
| `AsDlTensor` / `AsDlTensorMut` | Tensor adapter interfaces for inputs and outputs [rust/cuvs/src/dlpack.rs:89-100]() |

### Natural Language to Code Entity Space: CAGRA

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Dataset["Dataset on GPU"]
        Build["Build approximate-neighbor index"]
        Query["Query vectors"]
        Results["Neighbor IDs and distances"]
    end
    subgraph "Code Entity Space"
        Tensor["CudaTensor"]
        Adapter["AsDlTensor and AsDlTensorMut"]
        Params["IndexParams::builder"]
        Index["Index::build"]
        SearchParams["SearchParams::builder"]
        Search["CAGRA search API"]
        Outputs["neighbors and distances CudaTensor"]
    end
    Dataset --> Tensor
    Tensor --> Adapter
    Adapter --> Index
    Build --> Params
    Params --> Index
    Query --> Tensor
    Index --> Search
    SearchParams --> Search
    Search --> Outputs
    Outputs --> Results
```

Sources: [rust/cuvs/examples/cagra.rs:22-27](), [rust/cuvs/examples/cagra.rs:149-175](), [rust/cuvs/examples/cagra.rs:177-204]()

---

## K-Means Clustering and Distance APIs

The crate root exposes `cluster` and `distance` modules [rust/cuvs/src/lib.rs:12-19](). Their APIs use the same borrowed DLPack tensor model as the neighbor APIs [rust/cuvs/src/cluster/kmeans/mod.rs:6-12](), [rust/cuvs/src/distance/mod.rs:6-15]().

### K-Means Clustering

The `cluster::kmeans` module provides `fit`, `predict`, and `cluster_cost`. `fit` accepts an input tensor, optional sample weights, and writable centroid output; it returns inertia and iteration count. `predict` writes labels and returns inertia, while `cluster_cost` computes inertia for existing centroids [rust/cuvs/src/cluster/kmeans/mod.rs:39-78](), [rust/cuvs/src/cluster/kmeans/mod.rs:80-124](), [rust/cuvs/src/cluster/kmeans/mod.rs:126-148]().

K-means parameters are represented by `Params`, constructed through a builder. The constructor validates selected values, creates the native parameter handle, and applies specified options; `Drop` destroys the handle [rust/cuvs/src/cluster/kmeans/params.rs:20-23](), [rust/cuvs/src/cluster/kmeans/params.rs:25-96](), [rust/cuvs/src/cluster/kmeans/params.rs:99-122]().

Sources: [rust/cuvs/src/cluster/kmeans/mod.rs:39-148](), [rust/cuvs/src/cluster/kmeans/params.rs:20-23](), [rust/cuvs/src/cluster/kmeans/params.rs:25-96](), [rust/cuvs/src/cluster/kmeans/params.rs:99-122]()

### Distance Metrics

`DistanceType` represents the supported metrics, including L2 variants, cosine, inner product, L1, Minkowski, Hamming, and several other metrics; conversions map the Rust enum to and from the FFI enum [rust/cuvs/src/distance/mod.rs:19-67](), [rust/cuvs/src/distance/mod.rs:80-138](). `pairwise_distance` computes distances between rows of two input matrices and writes the result tensor through `AsDlTensorMut`; for Minkowski distance, `LpUnexpanded(p)` supplies the exponent [rust/cuvs/src/distance/mod.rs:152-185]().

Sources: [rust/cuvs/src/distance/mod.rs:19-67](), [rust/cuvs/src/distance/mod.rs:80-138](), [rust/cuvs/src/distance/mod.rs:152-185]()

---

## Resources, Error Handling, and Publishing

### Resources and Error Handling

`Resources` wraps `ffi::cuvsResources_t` and provides a handle bound to the current CUDA device. It also supports memory tracking, construction with a caller-provided stream, stream retrieval, and stream synchronization; `Drop` destroys the native resource handle [rust/cuvs/src/resources.rs:28-34](), [rust/cuvs/src/resources.rs:36-109](), [rust/cuvs/src/resources.rs:111-118]().

`check_cuvs` converts native status codes into `LibraryError`. On failure it immediately reads and copies the thread-local text from `cuvsGetLastErrorText`, avoiding later FFI calls overwriting the message [rust/cuvs/src/error.rs:13-19](), [rust/cuvs/src/error.rs:21-43](). Operation-specific error types wrap `LibraryError` and DLPack conversion errors; for example, `DistanceError` covers both classes [rust/cuvs/src/distance/mod.rs:140-150]().

Sources: [rust/cuvs/src/resources.rs:28-34](), [rust/cuvs/src/resources.rs:36-109](), [rust/cuvs/src/resources.rs:111-118](), [rust/cuvs/src/error.rs:13-43](), [rust/cuvs/src/distance/mod.rs:140-150]()

### Publishing Workflow

The reusable `publish-rust` workflow checks whether the run is a release build and only then creates the Rust dependency environment and publishes crates [`.github/workflows/publish-rust.yaml:27-46`]() . It publishes `cuvs-sys` first, waits 30 seconds for the crates.io index update, and then publishes `cuvs` [`.github/workflows/publish-rust.yaml:52-63`](). The registry token is provided through the optional `GPUTESTER_CRATES_TOKEN` secret [`.github/workflows/publish-rust.yaml:3-7`](), [`.github/workflows/publish-rust.yaml:64-65`](). The `cuvs` package also declares the `doc-only` feature for docs.rs builds [rust/cuvs/Cargo.toml:11-13](), [rust/cuvs/Cargo.toml:26-27]().

Sources: [.github/workflows/publish-rust.yaml:3-7](), [.github/workflows/publish-rust.yaml:27-46](), [.github/workflows/publish-rust.yaml:52-65](), [rust/cuvs/Cargo.toml:11-13](), [rust/cuvs/Cargo.toml:26-27]()

---

# Page: Go Bindings

# Go Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/go/README.md](examples/go/README.md)
- [go/brute_force/brute_force.go](go/brute_force/brute_force.go)
- [go/cagra/cagra.go](go/cagra/cagra.go)
- [go/cagra/cagra_test.go](go/cagra/cagra_test.go)
- [go/cagra/extend_params.go](go/cagra/extend_params.go)
- [go/cagra/extend_params_test.go](go/cagra/extend_params_test.go)
- [go/cagra/index_params.go](go/cagra/index_params.go)
- [go/cagra/index_params_test.go](go/cagra/index_params_test.go)
- [go/cagra/search_params.go](go/cagra/search_params.go)
- [go/distance_test.go](go/distance_test.go)
- [go/dlpack_test.go](go/dlpack_test.go)
- [go/go.mod](go/go.mod)
- [go/ivf_flat/index_params.go](go/ivf_flat/index_params.go)
- [go/ivf_flat/ivf_flat.go](go/ivf_flat/ivf_flat.go)
- [go/ivf_flat/ivf_flat_test.go](go/ivf_flat/ivf_flat_test.go)
- [python/cuvs/cuvs/tests/ann_utils.py](python/cuvs/cuvs/tests/ann_utils.py)

</details>



The Go bindings expose cuVS vector-search operations to Go through CGo wrappers around the cuVS C API. The documented workflow uses `Resource` and `Tensor` values from the core Go package, algorithm-specific packages, and explicit transfers between host and device memory. [examples/go/README.md:1-4]()[go/cagra/cagra_test.go:20-35]()

Sources: [examples/go/README.md:1-4](), [go/cagra/cagra_test.go:20-35]()

## Package Structure

The Go module is organized around a core package and algorithm-specific packages. The README’s example imports the core package and `cagra`; the provided implementation files also show CGo wrappers for `ivf_flat` and `brute_force`. [examples/go/README.md:33-47]()[go/ivf_flat/ivf_flat.go:1-11]()[go/brute_force/brute_force.go:1-11]()

| Package | Role evidenced by the provided files |
|---|---|
| `github.com/nvidia/cuvs/go` | Core package imported by the examples and algorithm wrappers; provides the `Resource`, `Tensor`, and distance symbols used by those files. [examples/go/README.md:38-41]()[go/ivf_flat/ivf_flat.go:6-10]()[go/brute_force/brute_force.go:6-10]() |
| `github.com/nvidia/cuvs/go/cagra` | CAGRA index, dataset-handle, and parameter wrappers. [go/cagra/cagra.go:13-37]()[go/cagra/index_params.go:12-28]() |
| `github.com/nvidia/cuvs/go/ivf_flat` | IVF-Flat index creation, build, search, and metadata-access wrappers. [go/ivf_flat/ivf_flat.go:13-17]()[go/ivf_flat/ivf_flat.go:19-45]()[go/ivf_flat/ivf_flat.go:56-115]() |
| `github.com/nvidia/cuvs/go/ivf_pq` | Listed in the requested Go-binding scope; implementation details are not shown in the supplied file contents. |
| `github.com/nvidia/cuvs/go/brute_force` | Brute-force index creation, build, and search wrappers. [go/brute_force/brute_force.go:13-17]()[go/brute_force/brute_force.go:19-85]() |

Sources: [examples/go/README.md:33-47](), [go/cagra/cagra.go:13-37](), [go/cagra/index_params.go:12-28](), [go/ivf_flat/ivf_flat.go:13-17](), [go/ivf_flat/ivf_flat.go:19-45](), [go/ivf_flat/ivf_flat.go:56-115](), [go/brute_force/brute_force.go:13-17](), [go/brute_force/brute_force.go:19-85]()

## Core Types and Data Flow

The algorithm wrappers accept a `cuvs.Resource` for operations that need cuVS resources and pass tensor handles to the C API as `DLManagedTensor` pointers. The CGo conversion is explicit in the wrapper calls shown for IVF-Flat and brute force. [go/ivf_flat/ivf_flat.go:38-40]()[go/brute_force/brute_force.go:48-56]()

### Resource Management

Tests create a resource with `cuvs.NewResource(nil)` and defer `Close()`. They pass the resource to tensor transfers and index operations, and call `Sync()` before validating results. [go/cagra/cagra_test.go:20-21]()[go/cagra/cagra_test.go:69-79]()[go/cagra/cagra_test.go:96-105]()

### Tensor and DLPack

The tests create tensors from Go slices using `cuvs.NewTensor`, allocate device tensors with `cuvs.NewTensorOnDevice`, and transfer data using `ToDevice` and `ToHost`. The CGo wrappers reinterpret each tensor’s `C_tensor` handle as `*C.DLManagedTensor` when calling the C API. [go/cagra/cagra_test.go:31-35]()[go/cagra/cagra_test.go:57-67]()[go/cagra/cagra_test.go:69-71]()[go/ivf_flat/ivf_flat.go:38-40]()[go/brute_force/brute_force.go:55-56]()

### Go to C API Mapping

**Entity mapping: Go wrapper types to C API entities**

```mermaid
graph LR
    subgraph "Go code entities"
        Resource["cuvs.Resource"]
        Tensor["cuvs.Tensor[T]"]
        CagraIndex["cagra.CagraIndex"]
        IvfFlatIndex["ivf_flat.IvfFlatIndex"]
        BruteForceIndex["brute_force.BruteForceIndex"]
    end
    subgraph "C API entities"
        ResourcesC["cuvsResources_t"]
        ManagedTensor["DLManagedTensor"]
        CagraHandle["cuvsCagraIndex_t"]
        IvfFlatHandle["cuvsIvfFlatIndex_t"]
        BruteForceHandle["cuvsBruteForceIndex_t"]
    end
    Resource -->|"Resource field passed to C calls"| ResourcesC
    Tensor -->|"C_tensor cast"| ManagedTensor
    CagraIndex -->|"index field"| CagraHandle
    IvfFlatIndex -->|"index field"| IvfFlatHandle
    BruteForceIndex -->|"index field"| BruteForceHandle
```

The diagram maps wrapper fields and C parameter types visible in the algorithm implementations; it does not imply that the supplied files define the core `Resource` or `Tensor` types. [go/cagra/cagra.go:13-17]()[go/ivf_flat/ivf_flat.go:13-17]()[go/brute_force/brute_force.go:13-17]()[go/ivf_flat/ivf_flat.go:38-40]()[go/brute_force/brute_force.go:48-56]()

Sources: [go/cagra/cagra.go:13-17](), [go/ivf_flat/ivf_flat.go:13-17](), [go/brute_force/brute_force.go:13-17](), [go/ivf_flat/ivf_flat.go:38-40](), [go/brute_force/brute_force.go:48-56]()

## Implementation Details

### Index Lifecycle

The shown index wrappers follow a create/build/search/close pattern, with a `trained` flag preventing search before a successful build. IVF-Flat and brute force expose `CreateIndex`, `BuildIndex`, `SearchIndex`, and `Close`; CAGRA exposes `CreateIndex`, and its visible build path is not included in the supplied excerpt. [go/ivf_flat/ivf_flat.go:19-28]()[go/ivf_flat/ivf_flat.go:38-45]()[go/ivf_flat/ivf_flat.go:47-54]()[go/ivf_flat/ivf_flat.go:66-76]()[go/brute_force/brute_force.go:19-29]()[go/brute_force/brute_force.go:31-38]()[go/brute_force/brute_force.go:48-62]()[go/brute_force/brute_force.go:72-85]()[go/cagra/cagra.go:207-216]()

Parameter wrappers own C parameter handles and expose `Close`. CAGRA’s `IndexParams` setters configure intermediate and output graph degree, build algorithm, and NN-Descent iterations; the algorithm setter rejects values absent from its mapping. [go/cagra/index_params.go:12-14]()[go/cagra/index_params.go:16-28]()[go/cagra/index_params.go:30-42]()[go/cagra/index_params.go:44-84]()

### CAGRA Dataset Handles and Parameters

CAGRA defines owning `PaddedDataset` handles and non-owning padded and standard dataset views. `MakePaddedDataset` infers host-versus-device residency from the tensor’s DLPack device type; the view constructors pass the tensor handle into C API dataset constructors. The wrapper exposes `Close` methods for these handles and `UpdateDataset` for attaching a padded dataset or view to a built index. [go/cagra/cagra.go:19-37]()[go/cagra/cagra.go:74-97]()[go/cagra/cagra.go:107-185]()[go/cagra/cagra.go:187-205]()

CAGRA’s `BuildAlgo` values map to the C constants `IVF_PQ`, `NN_DESCENT`, and `AUTO_SELECT`. `ExtendParams.SetMaxChunkSize` sets the C parameter; its documentation notes that zero selects automatically and describes the chunk-size trade-offs. [go/cagra/index_params.go:16-28]()[go/cagra/index_params.go:57-67]()[go/cagra/extend_params.go:10-13]()[go/cagra/extend_params.go:29-45]()

### IVF-Flat and Brute-Force Calls

`ivf_flat.BuildIndex` passes the resource, parameter handle, tensor’s DLPack handle, and index handle to `cuvsIvfFlatBuild`; on success it marks the Go wrapper as trained. `SearchIndex` checks that state, builds a `NO_FILTER` filter value, and calls `cuvsIvfFlatSearch` with query, neighbor, and distance tensors. [go/ivf_flat/ivf_flat.go:38-45]()[go/ivf_flat/ivf_flat.go:66-76]()

`brute_force.BuildIndex` maps the Go `Distance` value through `cuvs.CDistances`, returns an error for an unknown metric, then calls `cuvsBruteForceBuild` with the mapped metric and `metric_arg`. Its search wrapper likewise checks the trained flag and supplies a `NO_FILTER` value to `cuvsBruteForceSearch`. [go/brute_force/brute_force.go:48-62]()[go/brute_force/brute_force.go:72-85]()

**Entity mapping: Go calls to C API entry points**

```mermaid
flowchart LR
    GoBuild["ivf_flat.BuildIndex"]
    GoSearch["ivf_flat.SearchIndex"]
    GoBruteBuild["brute_force.BuildIndex"]
    GoBruteSearch["brute_force.SearchIndex"]
    CBuild["C.cuvsIvfFlatBuild"]
    CSearch["C.cuvsIvfFlatSearch"]
    CBruteBuild["C.cuvsBruteForceBuild"]
    CBruteSearch["C.cuvsBruteForceSearch"]
    Result["neighbors Tensor and distances Tensor"]
    GoBuild -->|"passes Resource, params, DLManagedTensor, index"| CBuild
    GoSearch -->|"passes Resource, params, index, query and output tensors"| CSearch
    GoBruteBuild -->|"passes Resource, metric, metric_arg and dataset"| CBruteBuild
    GoBruteSearch -->|"passes Resource, index, query and output tensors"| CBruteSearch
    CSearch --> Result
    CBruteSearch --> Result
```

Sources: [go/ivf_flat/ivf_flat.go:38-45](), [go/ivf_flat/ivf_flat.go:66-76](), [go/brute_force/brute_force.go:48-62](), [go/brute_force/brute_force.go:72-85]()

## Search and Filtering

The shown IVF-Flat and brute-force `SearchIndex` implementations construct a C filter with type `NO_FILTER`; the provided wrappers do not show a Go filter argument for these calls. [go/ivf_flat/ivf_flat.go:66-76]()[go/brute_force/brute_force.go:72-85]()

**Data flow: IVF-Flat test search**

```mermaid
sequenceDiagram
    participant Test as "ivf_flat_test.go"
    participant Wrapper as "ivf_flat.SearchIndex"
    participant CAPI as "C.cuvsIvfFlatSearch"
    participant Tensors as "neighbors and distances Tensor"

    Test->>Test: "queries.ToDevice"
    Test->>Wrapper: "SearchIndex(resource, params, index, queries, neighbors, distances)"
    Wrapper->>Wrapper: "check index.trained"
    Wrapper->>CAPI: "pass cuvsResources_t and DLManagedTensor handles"
    CAPI-->>Tensors: "write nearest-neighbor indices and distances"
    Test->>Test: "ToHost, Sync, Slice"
```

The test transfers queries to the device, calls `SearchIndex`, transfers the result tensors to the host, synchronizes, and reads them with `Slice`. [go/ivf_flat/ivf_flat_test.go:121-169]()[go/ivf_flat/ivf_flat.go:66-76]()

Sources: [go/ivf_flat/ivf_flat.go:66-76](), [go/ivf_flat/ivf_flat_test.go:121-169]()

## Usage Example: CAGRA Search

The CAGRA test demonstrates the lifecycle: create a resource, construct dataset and query tensors, allocate device output tensors, move the dataset to the device, build the index, and synchronize. It then moves queries to the device, creates search parameters, searches, transfers results to the host, synchronizes, and validates the first neighbor for each query. [go/cagra/cagra_test.go:10-17]()[go/cagra/cagra_test.go:20-35]()[go/cagra/cagra_test.go:37-67]()[go/cagra/cagra_test.go:69-105]()[go/cagra/cagra_test.go:108-129]()

The README directs readers to `examples/go/main.go` for an example implementation. The contents of that file are not included in the supplied material. [examples/go/README.md:33-47]()

Sources: [go/cagra/cagra_test.go:10-17](), [go/cagra/cagra_test.go:20-35](), [go/cagra/cagra_test.go:37-67](), [go/cagra/cagra_test.go:69-105](), [go/cagra/cagra_test.go:108-129](), [examples/go/README.md:33-47]()

## CGo Integration and Environment

The Go module requires CGo compilation and installed cuVS C libraries. The README instructs users to set include and library search paths, link CUDA runtime and cuVS libraries, and set `CC=clang`; it warns that installation fails when the C libraries or environment variables are not configured correctly. [examples/go/README.md:15-31]()

The documented setup creates and activates a Conda environment from `conda/environments/go_cuda-134_arch-$(uname -m).yaml`. The README also gives a `go get` command for installing the module. [examples/go/README.md:5-13]()[examples/go/README.md:25-31]()

Sources: [examples/go/README.md:5-13](), [examples/go/README.md:15-31]()

---

# Page: Benchmarking

# Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/tests/neighbors/ann_mg_c.cu](c/tests/neighbors/ann_mg_c.cu)
- [cpp/bench/ann/CMakeLists.txt](cpp/bench/ann/CMakeLists.txt)
- [cpp/bench/ann/src/cuvs/cuvs_cagra_diskann.cu](cpp/bench/ann/src/cuvs/cuvs_cagra_diskann.cu)
- [cpp/bench/ann/src/cuvs/cuvs_vamana.cu](cpp/bench/ann/src/cuvs/cuvs_vamana.cu)
- [cpp/bench/ann/src/cuvs/cuvs_vamana_wrapper.h](cpp/bench/ann/src/cuvs/cuvs_vamana_wrapper.h)
- [cpp/bench/ann/src/diskann/diskann_benchmark.cpp](cpp/bench/ann/src/diskann/diskann_benchmark.cpp)
- [cpp/bench/ann/src/diskann/diskann_wrapper.h](cpp/bench/ann/src/diskann/diskann_wrapper.h)
- [cpp/bench/ann/src/faiss/faiss_cpu_benchmark.cpp](cpp/bench/ann/src/faiss/faiss_cpu_benchmark.cpp)
- [cpp/bench/ann/src/faiss/faiss_cpu_wrapper.h](cpp/bench/ann/src/faiss/faiss_cpu_wrapper.h)
- [cpp/bench/ann/src/faiss/faiss_gpu_benchmark.cu](cpp/bench/ann/src/faiss/faiss_gpu_benchmark.cu)
- [cpp/bench/ann/src/faiss/faiss_gpu_wrapper.h](cpp/bench/ann/src/faiss/faiss_gpu_wrapper.h)
- [cpp/cmake/patches/faiss-1.14-cuvs-26.08.diff](cpp/cmake/patches/faiss-1.14-cuvs-26.08.diff)
- [python/cuvs_bench/cuvs_bench/config/algorithms.yaml](python/cuvs_bench/cuvs_bench/config/algorithms.yaml)
- [python/cuvs_bench/cuvs_bench/config/algos/cuvs_cagra_diskann.yaml](python/cuvs_bench/cuvs_bench/config/algos/cuvs_cagra_diskann.yaml)
- [python/cuvs_bench/cuvs_bench/config/algos/cuvs_vamana.yaml](python/cuvs_bench/cuvs_bench/config/algos/cuvs_vamana.yaml)
- [python/cuvs_bench/cuvs_bench/config/algos/diskann_memory.yaml](python/cuvs_bench/cuvs_bench/config/algos/diskann_memory.yaml)
- [python/cuvs_bench/cuvs_bench/config/algos/diskann_ssd.yaml](python/cuvs_bench/cuvs_bench/config/algos/diskann_ssd.yaml)

</details>



The benchmarking area has two related entry points: the `cuvs_bench` Python tool and a C++ ANN benchmark harness. The Python configuration maps algorithm names to benchmark executables and indicates whether they require a GPU; the C++ harness provides benchmark implementations for cuVS and external algorithms. Dataset handling and result analysis are covered in the child pages. [python/cuvs_bench/cuvs_bench/config/algorithms.yaml:1-84](), [cpp/bench/ann/CMakeLists.txt:13-55]()

Sources: [python/cuvs_bench/cuvs_bench/config/algorithms.yaml:1-84](), [cpp/bench/ann/CMakeLists.txt:13-55]()

---

### Benchmarking Architecture

At a high level, algorithm names in the Python configuration map to named C++ benchmark executables. The C++ build options determine which algorithm implementations can be included; benchmark source files provide algorithm-specific wrappers and entry points. [python/cuvs_bench/cuvs_bench/config/algorithms.yaml:1-84](), [cpp/bench/ann/CMakeLists.txt:13-55](), [cpp/bench/ann/src/faiss/faiss_cpu_benchmark.cpp:101-139](), [cpp/bench/ann/src/diskann/diskann_benchmark.cpp:76-106]()

**Diagram: Algorithm Configuration to Benchmark Implementation**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["algorithms.yaml: cuvs_cagra"] --> B["Executable: CUVS_CAGRA_ANN_BENCH"]
        C["algorithms.yaml: faiss_cpu_ivf_flat"] --> D["Executable: FAISS_CPU_IVF_FLAT_ANN_BENCH"]
        E["algorithms.yaml: diskann_memory"] --> F["Executable: DISKANN_MEMORY_ANN_BENCH"]
    end
    subgraph "Code Entity Space"
        B --> G["CUVS_ANN_BENCH_USE_CUVS_CAGRA"]
        D --> H["create_algo: faiss_cpu_ivf_flat"]
        F --> I["create_algo: diskann_memory"]
        H --> J["run_main"]
        I --> J
    end
```

Sources: [python/cuvs_bench/cuvs_bench/config/algorithms.yaml:13-15](), [python/cuvs_bench/cuvs_bench/config/algorithms.yaml:22-24](), [python/cuvs_bench/cuvs_bench/config/algorithms.yaml:73-75](), [cpp/bench/ann/CMakeLists.txt:31-35](), [cpp/bench/ann/src/faiss/faiss_cpu_benchmark.cpp:110-139](), [cpp/bench/ann/src/faiss/faiss_cpu_benchmark.cpp:169-172](), [cpp/bench/ann/src/diskann/diskann_benchmark.cpp:86-106](), [cpp/bench/ann/src/diskann/diskann_benchmark.cpp:130-133]()

**Diagram: C++ Harness Algorithm Dispatch**

```mermaid
graph LR
    A["run_main"] --> B["REGISTER_ALGO_INSTANCE"]
    B --> C["create_algo"]
    C --> D["faiss_cpu_ivf_flat"]
    C --> E["diskann_memory"]
    C --> F["cuvs_vamana"]
    D --> G["faiss_cpu<T>"]
    E --> H["diskann_memory<T>"]
    F --> I["cuvs_vamana<T, IdxT>"]
```

Sources: [cpp/bench/ann/src/faiss/faiss_cpu_benchmark.cpp:101-139](), [cpp/bench/ann/src/faiss/faiss_cpu_benchmark.cpp:165-172](), [cpp/bench/ann/src/diskann/diskann_benchmark.cpp:86-106](), [cpp/bench/ann/src/diskann/diskann_benchmark.cpp:126-133](), [cpp/bench/ann/src/cuvs/cuvs_vamana.cu:31-50](), [cpp/bench/ann/src/cuvs/cuvs_vamana.cu:68-80]()

---

### [cuvs_bench Python Tool](#6.1)

The Python package’s `algorithms.yaml` connects benchmark algorithm names—including cuVS, Faiss, HNSWlib, and DiskANN variants—to executable names and GPU requirements. This configuration is the high-level mapping between experiment choices and the C++ benchmark programs. [python/cuvs_bench/cuvs_bench/config/algorithms.yaml:1-84]()

For details on the Python tool, its backends, configurations, dataset and ground-truth handling, exports, and plots, see [cuvs_bench Python Tool](#6.1).

Sources: [python/cuvs_bench/cuvs_bench/config/algorithms.yaml:1-84]()

---

### [C++ ANN Benchmark Harness](#6.2)

The C++ ANN benchmark build exposes options for selecting algorithm implementations, including cuVS algorithms and wrappers for Faiss, HNSWlib, DiskANN, and other implementations. Individual benchmark sources define algorithm creation and parameter parsing; for example, the Faiss CPU and DiskANN benchmark sources dispatch from algorithm names to wrappers. [cpp/bench/ann/CMakeLists.txt:13-55](), [cpp/bench/ann/src/faiss/faiss_cpu_benchmark.cpp:101-139](), [cpp/bench/ann/src/diskann/diskann_benchmark.cpp:86-106]()

For details on the runner, data loading, wrappers, instrumentation, and result storage, see [C++ ANN Benchmark Harness](#6.2).

Sources: [cpp/bench/ann/CMakeLists.txt:13-55](), [cpp/bench/ann/src/faiss/faiss_cpu_benchmark.cpp:101-139](), [cpp/bench/ann/src/diskann/diskann_benchmark.cpp:86-106]()

---

### Supported Algorithms & Dataset Management

The configuration and CMake options show that the harness can include a range of cuVS and third-party algorithms. The table gives examples rather than an exhaustive inventory; availability depends on build options and GPU requirements. Detailed dataset management and result analysis are described in the child pages. [python/cuvs_bench/cuvs_bench/config/algorithms.yaml:1-84](), [cpp/bench/ann/CMakeLists.txt:13-55]()

| Category | Examples in benchmark configuration/build | Configuration or build indicators |
| :--- | :--- | :--- |
| cuVS | `cuvs_cagra`, `cuvs_ivf_flat`, `cuvs_ivf_pq`, `cuvs_brute_force`, `cuvs_vamana` | `CUVS_ANN_BENCH_USE_CUVS_*` options |
| Faiss | GPU and CPU Flat, IVF, CAGRA, and HNSW variants | `CUVS_ANN_BENCH_USE_FAISS_*` options |
| Other implementations | `hnswlib`, `diskann_memory`, `diskann_ssd`, GGNN | Corresponding benchmark options and executable mappings |

Sources: [python/cuvs_bench/cuvs_bench/config/algorithms.yaml:1-84](), [cpp/bench/ann/CMakeLists.txt:13-55]()

---

# Page: cuvs_bench Python Tool

# cuvs_bench Python Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [.github/workflows/clib-build.yaml](.github/workflows/clib-build.yaml)
- [.github/workflows/matrix-job.yaml](.github/workflows/matrix-job.yaml)
- [.github/workflows/pr.yaml](.github/workflows/pr.yaml)
- [.github/workflows/test.yaml](.github/workflows/test.yaml)
- [.github/workflows/trigger-breaking-change-alert.yaml](.github/workflows/trigger-breaking-change-alert.yaml)
- [RAPIDS_BRANCH](RAPIDS_BRANCH)
- [README.md](README.md)
- [fern/pages/cuvs_bench/figures/diskann_bigann.png](fern/pages/cuvs_bench/figures/diskann_bigann.png)
- [fern/pages/cuvs_bench/figures/diskann_falcon.png](fern/pages/cuvs_bench/figures/diskann_falcon.png)
- [fern/pages/cuvs_bench/figures/diskann_wiki.png](fern/pages/cuvs_bench/figures/diskann_wiki.png)
- [fern/pages/cuvs_bench/figures/pipeline.png](fern/pages/cuvs_bench/figures/pipeline.png)
- [fern/pages/cuvs_bench/synthesize_dataset.md](fern/pages/cuvs_bench/synthesize_dataset.md)
- [python/cuvs_bench/cuvs_bench/_bin_format.py](python/cuvs_bench/cuvs_bench/_bin_format.py)
- [python/cuvs_bench/cuvs_bench/backends/__init__.py](python/cuvs_bench/cuvs_bench/backends/__init__.py)
- [python/cuvs_bench/cuvs_bench/backends/_utils.py](python/cuvs_bench/cuvs_bench/backends/_utils.py)
- [python/cuvs_bench/cuvs_bench/backends/base.py](python/cuvs_bench/cuvs_bench/backends/base.py)
- [python/cuvs_bench/cuvs_bench/backends/cpp_gbench.py](python/cuvs_bench/cuvs_bench/backends/cpp_gbench.py)
- [python/cuvs_bench/cuvs_bench/backends/elasticsearch.py](python/cuvs_bench/cuvs_bench/backends/elasticsearch.py)
- [python/cuvs_bench/cuvs_bench/backends/opensearch.py](python/cuvs_bench/cuvs_bench/backends/opensearch.py)
- [python/cuvs_bench/cuvs_bench/backends/search_spaces.py](python/cuvs_bench/cuvs_bench/backends/search_spaces.py)
- [python/cuvs_bench/cuvs_bench/config/algos/cuvs_cagra_hnswlib.yaml](python/cuvs_bench/cuvs_bench/config/algos/cuvs_cagra_hnswlib.yaml)
- [python/cuvs_bench/cuvs_bench/config/algos/cuvs_ivf_pq.yaml](python/cuvs_bench/cuvs_bench/config/algos/cuvs_ivf_pq.yaml)
- [python/cuvs_bench/cuvs_bench/config/algos/faiss_cpu_hnsw_flat.yaml](python/cuvs_bench/cuvs_bench/config/algos/faiss_cpu_hnsw_flat.yaml)
- [python/cuvs_bench/cuvs_bench/config/algos/faiss_cpu_ivf_flat.yaml](python/cuvs_bench/cuvs_bench/config/algos/faiss_cpu_ivf_flat.yaml)
- [python/cuvs_bench/cuvs_bench/config/algos/faiss_gpu_cagra.yaml](python/cuvs_bench/cuvs_bench/config/algos/faiss_gpu_cagra.yaml)
- [python/cuvs_bench/cuvs_bench/config/algos/faiss_gpu_cagra_hnsw.yaml](python/cuvs_bench/cuvs_bench/config/algos/faiss_gpu_cagra_hnsw.yaml)
- [python/cuvs_bench/cuvs_bench/config/algos/faiss_gpu_ivf_flat.yaml](python/cuvs_bench/cuvs_bench/config/algos/faiss_gpu_ivf_flat.yaml)
- [python/cuvs_bench/cuvs_bench/config/algos/faiss_gpu_ivf_pq.yaml](python/cuvs_bench/cuvs_bench/config/algos/faiss_gpu_ivf_pq.yaml)
- [python/cuvs_bench/cuvs_bench/config/algos/hnswlib.yaml](python/cuvs_bench/cuvs_bench/config/algos/hnswlib.yaml)
- [python/cuvs_bench/cuvs_bench/config/datasets/datasets.yaml](python/cuvs_bench/cuvs_bench/config/datasets/datasets.yaml)
- [python/cuvs_bench/cuvs_bench/generate_groundtruth/__main__.py](python/cuvs_bench/cuvs_bench/generate_groundtruth/__main__.py)
- [python/cuvs_bench/cuvs_bench/generate_groundtruth/utils.py](python/cuvs_bench/cuvs_bench/generate_groundtruth/utils.py)
- [python/cuvs_bench/cuvs_bench/get_dataset/fbin_to_f16bin.py](python/cuvs_bench/cuvs_bench/get_dataset/fbin_to_f16bin.py)
- [python/cuvs_bench/cuvs_bench/get_dataset/hdf5_to_fbin.py](python/cuvs_bench/cuvs_bench/get_dataset/hdf5_to_fbin.py)
- [python/cuvs_bench/cuvs_bench/orchestrator/__init__.py](python/cuvs_bench/cuvs_bench/orchestrator/__init__.py)
- [python/cuvs_bench/cuvs_bench/orchestrator/config_loaders.py](python/cuvs_bench/cuvs_bench/orchestrator/config_loaders.py)
- [python/cuvs_bench/cuvs_bench/orchestrator/orchestrator.py](python/cuvs_bench/cuvs_bench/orchestrator/orchestrator.py)
- [python/cuvs_bench/cuvs_bench/plot/__main__.py](python/cuvs_bench/cuvs_bench/plot/__main__.py)
- [python/cuvs_bench/cuvs_bench/run/__main__.py](python/cuvs_bench/cuvs_bench/run/__main__.py)
- [python/cuvs_bench/cuvs_bench/run/data_export.py](python/cuvs_bench/cuvs_bench/run/data_export.py)
- [python/cuvs_bench/cuvs_bench/run/run.py](python/cuvs_bench/cuvs_bench/run/run.py)
- [python/cuvs_bench/cuvs_bench/run/runners.py](python/cuvs_bench/cuvs_bench/run/runners.py)
- [python/cuvs_bench/cuvs_bench/synthesize_dataset/__init__.py](python/cuvs_bench/cuvs_bench/synthesize_dataset/__init__.py)
- [python/cuvs_bench/cuvs_bench/synthesize_dataset/__main__.py](python/cuvs_bench/cuvs_bench/synthesize_dataset/__main__.py)
- [python/cuvs_bench/cuvs_bench/tests/test_cli.py](python/cuvs_bench/cuvs_bench/tests/test_cli.py)
- [python/cuvs_bench/cuvs_bench/tests/test_cpp_gbench.py](python/cuvs_bench/cuvs_bench/tests/test_cpp_gbench.py)
- [python/cuvs_bench/cuvs_bench/tests/test_data_export.py](python/cuvs_bench/cuvs_bench/tests/test_data_export.py)
- [python/cuvs_bench/cuvs_bench/tests/test_modularization.py](python/cuvs_bench/cuvs_bench/tests/test_modularization.py)
- [python/cuvs_bench/cuvs_bench/tests/test_opensearch.py](python/cuvs_bench/cuvs_bench/tests/test_opensearch.py)
- [python/cuvs_bench/cuvs_bench/tests/test_registry.py](python/cuvs_bench/cuvs_bench/tests/test_registry.py)
- [python/cuvs_bench/cuvs_bench/tests/test_run.py](python/cuvs_bench/cuvs_bench/tests/test_run.py)
- [python/cuvs_bench/cuvs_bench/tests/test_utils.py](python/cuvs_bench/cuvs_bench/tests/test_utils.py)

</details>



The `cuvs_bench` package is a Python-based benchmarking infrastructure designed to evaluate Approximate Nearest Neighbor (ANN) search algorithms across diverse execution backends. It provides a unified interface for orchestrating benchmark sweeps, managing datasets in various formats (such as HDF5 and flat binary `.fbin`/`.ibin` files), generating exact ground truth via GPU/CPU acceleration, configuring hyperparameter search spaces through YAML files, exporting structured CSV/JSON metrics, and generating Pareto frontier plots.

Sources: [python/cuvs_bench/cuvs_bench/run/__main__.py:1-20](), [python/cuvs_bench/cuvs_bench/orchestrator/orchestrator.py:1-25]()

---

## System Architecture & Benchmarking Pipeline

The `cuvs_bench` tool acts as an orchestrator that bridges high-level user configurations with low-level execution engines. It handles the complete lifecycle from dataset preparation and ground truth calculation to index building, searching, data export, and plotting.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        YAML["AlgorithmConfigYAML"]
        DS_YAML["DatasetConfigYAML"]
    end

    subgraph "CodeEntitySpace"
        CLI["cuvs_bench.run.__main__.main"]
        ORCH["cuvs_bench.orchestrator.orchestrator.BenchmarkOrchestrator"]
        LOADER["cuvs_bench.run.run.load_yaml_file"]
        BACKEND["cuvs_bench.backends.base.BenchmarkBackend"]
    end

    subgraph "ExecutionAndStorage"
        CPP["cpp_gbench.CPPGBenchmarkBackend"]
        OS["opensearch.OpenSearchBackend"]
        ES["elasticsearch.ElasticsearchBackend"]
        DATA[(".fbin/.ibin/Datasets")]
        RESULTS[("CSV/JSON Results")]
    end

    YAML --> LOADER
    DS_YAML --> LOADER
    CLI --> ORCH
    LOADER --> ORCH
    ORCH --> BACKEND
    BACKEND --> CPP
    BACKEND --> OS
    BACKEND --> ES
    CPP --> DATA
    CPP --> RESULTS
```
Sources: [python/cuvs_bench/cuvs_bench/run/__main__.py:22-184](), [python/cuvs_bench/cuvs_bench/orchestrator/orchestrator.py:32-104](), [python/cuvs_bench/cuvs_bench/run/run.py:34-50]()

---

## Core Components

### 1. Orchestrator and CLI Runner (`cuvs_bench.run`)
The entry point `cuvs_bench.run.__main__` uses `click` to expose command-line options for running benchmark sweeps, configuring subset sizes, and tuning parameters [python/cuvs_bench/cuvs_bench/run/__main__.py:22-184]().

*   **`main`**: Parses command-line arguments such as `--subset-size`, `-k` (count), `-bs` (batch size), `--dataset`, `--algorithms`, `--groups`, and `--mode` [python/cuvs_bench/cuvs_bench/run/__main__.py:184-207]().
*   **`BenchmarkOrchestrator`**: Coordinates backend instantiation via configuration loaders, parameter space evaluation, and execution of build and search phases [python/cuvs_bench/cuvs_bench/orchestrator/orchestrator.py:32-104]().
*   **`load_yaml_file` & `load_algorithms_conf`**: Utility functions within `cuvs_bench.run.run` that load YAML files and filter algorithm configurations by allowed names and groups [python/cuvs_bench/cuvs_bench/run/run.py:34-50](), [python/cuvs_bench/cuvs_bench/run/run.py:150-198]().

Sources: [python/cuvs_bench/cuvs_bench/run/__main__.py:22-207](), [python/cuvs_bench/cuvs_bench/orchestrator/orchestrator.py:32-104](), [python/cuvs_bench/cuvs_bench/run/run.py:34-198]()

### 2. Pluggable Backends System
The benchmarking framework supports multiple execution backends registered through internal modules and registry patterns:
*   **`cpp_gbench`**: The default C++ harness (`libcuvs-bench-ann`) executing high-performance GPU and CPU algorithms [python/cuvs_bench/cuvs_bench/backends/cpp_gbench.py:1-30]() [python/cuvs_bench/cuvs_bench/tests/test_modularization.py:38-51]().
*   **`opensearch`**: Integrates OpenSearch vector search engines, supporting Lucene and Faiss engines as well as remote GPU index build services [python/cuvs_bench/cuvs_bench/backends/opensearch.py:7-40]().
*   **`elasticsearch`**: Interfaces with Elasticsearch GPU HTTP endpoints for `hnsw`, `int8_hnsw`, `int4_hnsw`, and `bbq_hnsw` indexing types [python/cuvs_bench/cuvs_bench/backends/elasticsearch.py:6-36]().

Sources: [python/cuvs_bench/cuvs_bench/backends/opensearch.py:7-40](), [python/cuvs_bench/cuvs_bench/backends/elasticsearch.py:6-36](), [python/cuvs_bench/cuvs_bench/backends/cpp_gbench.py:1-30]()

```mermaid
graph TD
    subgraph "RegistrySpace"
        REG["cuvs_bench.backends.registry"]
        BASE["cuvs_bench.backends.base.BenchmarkBackend"]
    end

    subgraph "BackendImplementations"
        CPP_BE["cpp_gbench.CPPGBenchmarkBackend"]
        OS_BE["opensearch.OpenSearchBackend"]
        ES_BE["elasticsearch.ElasticsearchBackend"]
    end

    REG -->|registers| CPP_BE
    REG -->|registers| OS_BE
    REG -->|registers| ES_BE
    CPP_BE --> BASE
    OS_BE --> BASE
    ES_BE --> BASE
```
Sources: [python/cuvs_bench/cuvs_bench/backends/base.py:1-40](), [python/cuvs_bench/cuvs_bench/backends/cpp_gbench.py:1-25](), [python/cuvs_bench/cuvs_bench/backends/opensearch.py:7-30]()

---

## Algorithm YAML Configurations & Search Spaces

Algorithm hyperparameters are defined in YAML configuration files under `cuvs_bench/config/algos/`. Each configuration file specifies algorithm constraints, group definitions, and hyperparameter grids for both index construction and querying.

*   **Groups**: Named parameter sets (e.g., `base`, `test`, `large`) that allow selective hyperparameter sweeps [python/cuvs_bench/cuvs_bench/run/run.py:183-197]().
*   **Build Parameters**: Configure structural properties such as `nlist`, `M`, `graph_degree`, and quantization bits [python/cuvs_bench/cuvs_bench/config/algos/faiss_gpu_ivf_pq.yaml:1-40]().
*   **Search Parameters**: Configure query-time parameters such as `nprobe`, `refine_ratio`, `itopk`, and `search_width` [python/cuvs_bench/cuvs_bench/config/algos/faiss_gpu_ivf_pq.yaml:41-88]().

Sources: [python/cuvs_bench/cuvs_bench/run/run.py:183-197](), [python/cuvs_bench/cuvs_bench/config/algos/faiss_gpu_ivf_pq.yaml:1-88]()

---

## Dataset Management and Ground Truth Generation

`cuvs_bench` provides dataset acquisition, conversion utilities, and ground truth generation tools located in `cuvs_bench.generate_groundtruth` [python/cuvs_bench/cuvs_bench/generate_groundtruth/__main__.py:1-20]().

*   **Formats**: Supports HDF5 (`.hdf5`) and flat binary files (`.fbin` for vectors, `.ibin` for neighbor indices) [python/cuvs_bench/cuvs_bench/tests/test_cli.py:32-38]().
*   **Ground Truth Calculation**: `calc_truth` uses batched exact k-NN queries via `cuvs.neighbors.brute_force` on GPU (accelerated via RMM and CuPy) with automatic fallback to NumPy (`cpu_search`) [python/cuvs_bench/cuvs_bench/generate_groundtruth/__main__.py:66-94](), [python/cuvs_bench/cuvs_bench/generate_groundtruth/__main__.py:131-192]().

```mermaid
sequenceDiagram
    participant CLI as cuvs_bench.generate_groundtruth.__main__
    participant GPU as cuvs.neighbors.brute_force.build
    participant CPU as cpu_search
    participant Disk as BinaryFiles (.fbin/.ibin)

    CLI->>Disk: Load Dataset & Queries
    alt GPU System Available
        CLI->>GPU: cuvs.neighbors.brute_force.build()
        CLI->>GPU: cuvs.neighbors.brute_force.search()
        GPU-->>CLI: Exact Distances & Indices
    else CPU Fallback
        CLI->>CPU: cpu_search(dataset, queries, k)
        CPU-->>CLI: Exact Distances & Indices
    end
    CLI->>Disk: write_groundtruth_neighbors()
```
Sources: [python/cuvs_bench/cuvs_bench/generate_groundtruth/__main__.py:66-94](), [python/cuvs_bench/cuvs_bench/generate_groundtruth/__main__.py:131-209]()

---

## Data Export and Pareto Plotting

The data export and plotting modules process raw benchmark outputs, standardize metrics, save structured CSV/JSON frontier files, and render Pareto performance curves [python/cuvs_bench/cuvs_bench/run/data_export.py:56-84](), [python/cuvs_bench/cuvs_bench/plot/__main__.py:94-202]().

*   **Result Export**: `write_results_to_csv` converts build and search results into tabular DataFrames, computing throughput (queries per second), latency, and recall [python/cuvs_bench/cuvs_bench/run/data_export.py:56-84]().
*   **Metrics Tracked**:
    *   `k-nn`: Recall accuracy against ground truth [python/cuvs_bench/cuvs_bench/run/data_export.py:39-44]().
    *   `throughput`: Queries processed per second (`1/s`) [python/cuvs_bench/cuvs_bench/run/data_export.py:45-48]().
    *   `latency`: Search response time in seconds [python/cuvs_bench/cuvs_bench/run/data_export.py:49-53]().
*   **Plotting Engine**: `cuvs_bench.plot.__main__` uses `matplotlib` to generate Pareto frontier curves comparing recall against throughput or latency across algorithms [python/cuvs_bench/cuvs_bench/plot/__main__.py:94-202]().

Sources: [python/cuvs_bench/cuvs_bench/run/data_export.py:39-84](), [python/cuvs_bench/cuvs_bench/plot/__main__.py:94-202]()

---

# Page: C++ ANN Benchmark Harness

# C++ ANN Benchmark Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/tests/neighbors/ann_mg_c.cu](c/tests/neighbors/ann_mg_c.cu)
- [cpp/bench/ann/CMakeLists.txt](cpp/bench/ann/CMakeLists.txt)
- [cpp/bench/ann/src/common/ann_types.hpp](cpp/bench/ann/src/common/ann_types.hpp)
- [cpp/bench/ann/src/common/benchmark.hpp](cpp/bench/ann/src/common/benchmark.hpp)
- [cpp/bench/ann/src/common/blob.hpp](cpp/bench/ann/src/common/blob.hpp)
- [cpp/bench/ann/src/common/conf.hpp](cpp/bench/ann/src/common/conf.hpp)
- [cpp/bench/ann/src/common/dataset.hpp](cpp/bench/ann/src/common/dataset.hpp)
- [cpp/bench/ann/src/common/nvtx_stats.hpp](cpp/bench/ann/src/common/nvtx_stats.hpp)
- [cpp/bench/ann/src/common/util.hpp](cpp/bench/ann/src/common/util.hpp)
- [cpp/bench/ann/src/cuvs/cuvs_ann_bench_utils.h](cpp/bench/ann/src/cuvs/cuvs_ann_bench_utils.h)
- [cpp/bench/ann/src/cuvs/cuvs_cagra_diskann.cu](cpp/bench/ann/src/cuvs/cuvs_cagra_diskann.cu)
- [cpp/bench/ann/src/cuvs/cuvs_ivf_flat_wrapper.h](cpp/bench/ann/src/cuvs/cuvs_ivf_flat_wrapper.h)
- [cpp/bench/ann/src/cuvs/cuvs_ivf_pq_wrapper.h](cpp/bench/ann/src/cuvs/cuvs_ivf_pq_wrapper.h)
- [cpp/bench/ann/src/cuvs/cuvs_ivf_rabitq_wrapper.h](cpp/bench/ann/src/cuvs/cuvs_ivf_rabitq_wrapper.h)
- [cpp/bench/ann/src/cuvs/cuvs_ivf_sq_wrapper.h](cpp/bench/ann/src/cuvs/cuvs_ivf_sq_wrapper.h)
- [cpp/bench/ann/src/cuvs/cuvs_vamana.cu](cpp/bench/ann/src/cuvs/cuvs_vamana.cu)
- [cpp/bench/ann/src/cuvs/cuvs_vamana_wrapper.h](cpp/bench/ann/src/cuvs/cuvs_vamana_wrapper.h)
- [cpp/bench/ann/src/cuvs/cuvs_wrapper.h](cpp/bench/ann/src/cuvs/cuvs_wrapper.h)
- [cpp/bench/ann/src/diskann/diskann_benchmark.cpp](cpp/bench/ann/src/diskann/diskann_benchmark.cpp)
- [cpp/bench/ann/src/diskann/diskann_wrapper.h](cpp/bench/ann/src/diskann/diskann_wrapper.h)
- [cpp/bench/ann/src/faiss/faiss_cpu_benchmark.cpp](cpp/bench/ann/src/faiss/faiss_cpu_benchmark.cpp)
- [cpp/bench/ann/src/faiss/faiss_cpu_wrapper.h](cpp/bench/ann/src/faiss/faiss_cpu_wrapper.h)
- [cpp/bench/ann/src/faiss/faiss_gpu_benchmark.cu](cpp/bench/ann/src/faiss/faiss_gpu_benchmark.cu)
- [cpp/bench/ann/src/faiss/faiss_gpu_wrapper.h](cpp/bench/ann/src/faiss/faiss_gpu_wrapper.h)
- [cpp/cmake/patches/faiss-1.14-cuvs-26.08.diff](cpp/cmake/patches/faiss-1.14-cuvs-26.08.diff)
- [cpp/cmake/patches/faiss_override.json](cpp/cmake/patches/faiss_override.json)
- [cpp/cmake/thirdparty/get_sqlite.cmake](cpp/cmake/thirdparty/get_sqlite.cmake)
- [cpp/src/neighbors/ivf_sq/ivf_sq_search.cuh](cpp/src/neighbors/ivf_sq/ivf_sq_search.cuh)
- [examples/cpp/src/cagra_hnsw_ace_example.cu](examples/cpp/src/cagra_hnsw_ace_example.cu)
- [python/cuvs_bench/cuvs_bench/config/algorithms.yaml](python/cuvs_bench/cuvs_bench/config/algorithms.yaml)
- [python/cuvs_bench/cuvs_bench/config/algos/cuvs_cagra_diskann.yaml](python/cuvs_bench/cuvs_bench/config/algos/cuvs_cagra_diskann.yaml)
- [python/cuvs_bench/cuvs_bench/config/algos/cuvs_vamana.yaml](python/cuvs_bench/cuvs_bench/config/algos/cuvs_vamana.yaml)
- [python/cuvs_bench/cuvs_bench/config/algos/diskann_memory.yaml](python/cuvs_bench/cuvs_bench/config/algos/diskann_memory.yaml)
- [python/cuvs_bench/cuvs_bench/config/algos/diskann_ssd.yaml](python/cuvs_bench/cuvs_bench/config/algos/diskann_ssd.yaml)

</details>



## Purpose and scope

The C++ ANN benchmark harness provides a shared benchmarking framework for approximate-nearest-neighbor algorithms. Its visible runner code covers index construction, JSON build parameters, algorithm creation, dataset memory preferences, GPU timing, NVTX scopes, and index-file handling. Dataset and ground-truth support is implemented in `dataset.hpp`; CMake options select which algorithm integrations are enabled. [cpp/bench/ann/src/common/benchmark.hpp:30-35]() [cpp/bench/ann/src/common/benchmark.hpp:97-175]() [cpp/bench/ann/src/common/dataset.hpp:37-68]() [cpp/bench/ann/CMakeLists.txt:13-54]()

Sources: [cpp/bench/ann/src/common/benchmark.hpp:30-35]() [cpp/bench/ann/src/common/benchmark.hpp:97-175]() [cpp/bench/ann/src/common/dataset.hpp:37-68]() [cpp/bench/ann/CMakeLists.txt:13-54]()

## Core Architecture and Data Flow

The visible build path in `benchmark.hpp` reads benchmark state and index configuration, creates an algorithm through `create_algo<T>`, obtains the base vectors using the algorithm’s memory preference, and invokes `build`. Dataset and ground-truth structures are defined separately in `dataset.hpp`. The provided source excerpts do not show the full runner entry point, configuration parser, or result-writing implementation, so this page describes only behavior supported by the supplied lines. [cpp/bench/ann/src/common/benchmark.hpp:108-140]() [cpp/bench/ann/src/common/dataset.hpp:37-68]() [cpp/bench/ann/src/common/dataset.hpp:146-164]()

### System Components Diagram

**Benchmark concepts mapped to code entities**

```mermaid
graph TD
    subgraph "Natural Language Space"
        Config["Benchmark index configuration"]
        Data["Base vectors and ground truth"]
        Metrics["Timing and profiling"]
        Results["Persisted benchmark results"]
    end

    subgraph "Code Entity Space"
        Runner["bench_build"]
        Factory["create_algo<T>"]
        Dataset["dataset<T>"]
        GT["ground_truth_map<T>"]
        Timer["cuda_timer"]
        NVTX["nvtx_stats and nvtx_case"]
        SQLite["get_sqlite dependency"]
    end

    Config --> Runner
    Runner --> Factory
    Factory --> Runner
    Data --> Dataset
    Dataset --> GT
    Runner --> Timer
    Runner --> NVTX
    Results -. "SQLite dependency is fetched" .-> SQLite
```

The diagram maps the visible build runner and dataset/recall entities to their code names. `get_sqlite` is included by the ANN benchmark CMake configuration; the supplied excerpts do not establish the schema or write path for benchmark results. [cpp/bench/ann/src/common/benchmark.hpp:108-175]() [cpp/bench/ann/src/common/dataset.hpp:37-68]() [cpp/bench/ann/CMakeLists.txt:124-130]()

Sources: [cpp/bench/ann/src/common/benchmark.hpp:108-175]() [cpp/bench/ann/src/common/dataset.hpp:37-68]() [cpp/bench/ann/CMakeLists.txt:124-130]()

### Key Classes and Roles

| Code entity | Role evidenced by the supplied source |
|---|---|
| `cuvs::bench::dataset<T>` | Holds dataset identity and distance metadata, base and query blobs, an optional filter bitset, and optional ground-truth maps. [cpp/bench/ann/src/common/dataset.hpp:146-164]() |
| `cuvs::bench::ground_truth_map<T>` | Loads ground truth, optionally filters neighbor IDs through a bitset, and provides `count_matches` for comparing candidates with stored ground truth. [cpp/bench/ann/src/common/dataset.hpp:37-68]() [cpp/bench/ann/src/common/dataset.hpp:120-144]() |
| `bench_build` | Creates the configured algorithm, selects the base-set memory type from its preferences, measures build work, and saves the resulting index unless the benchmark is skipped. [cpp/bench/ann/src/common/benchmark.hpp:108-175]() |
| `cuda_timer` | Uses a GPU algorithm’s synchronization stream, when available, to time GPU work with CUDA events. [cpp/bench/ann/src/common/util.hpp:58-73]() [cpp/bench/ann/src/common/util.hpp:75-149]() |
| `configured_raft_resources` | Provides a RAFT resource handle with a stream from the benchmark stream pool and shared large-memory-resource state. [cpp/bench/ann/src/cuvs/cuvs_ann_bench_utils.h:110-170]() |

Sources: [cpp/bench/ann/src/common/dataset.hpp:37-68]() [cpp/bench/ann/src/common/dataset.hpp:120-164]() [cpp/bench/ann/src/common/benchmark.hpp:108-175]() [cpp/bench/ann/src/common/util.hpp:58-149]() [cpp/bench/ann/src/cuvs/cuvs_ann_bench_utils.h:110-170]()

## Data Loading and Memory Management

### Blob and Memory Mapping

`dataset<T>` owns `blob<DataT>` instances for its base and query sets, and can hold an optional `blob<uint32_t>` filter bitset. The supplied `dataset.hpp` excerpt includes the `blob.hpp` interface but not its implementation; therefore, details such as file format parsing, memory mapping, and allocation behavior cannot be verified from the available source lines. [cpp/bench/ann/src/common/dataset.hpp:7-8]() [cpp/bench/ann/src/common/dataset.hpp:146-164]()

Sources: [cpp/bench/ann/src/common/dataset.hpp:7-8]() [cpp/bench/ann/src/common/dataset.hpp:146-164]()

### Dataset Management and Recall

`dataset<T>` stores the dataset name and distance, base and query blobs, an optional filter bitset, and an optional `ground_truth_map`. The shown fields also include a mutex protecting lazy blob mutations and an atomic cached dimension. [cpp/bench/ann/src/common/dataset.hpp:146-164]()

`ground_truth_map<T>` reads the ground-truth blob and records its maximum neighbor count. When a filter bitset is supplied, it checks each ground-truth ID against the corresponding bit. It builds lookup maps for sampled queries, limiting recall-map construction to at most `kMaxQueriesForRecall` queries; `count_matches` then counts candidate IDs whose stored ground-truth rank is less than `k`. [cpp/bench/ann/src/common/dataset.hpp:37-68]() [cpp/bench/ann/src/common/dataset.hpp:79-115]() [cpp/bench/ann/src/common/dataset.hpp:120-144]()

**Dataset and recall entities**

```mermaid
flowchart LR
    File["Dataset and ground-truth files"]
    Blob["blob<T>"]
    Data["dataset<T>"]
    Filter["optional filter_bitset"]
    Map["ground_truth_map<T>"]
    Count["count_matches"]
    File --> Blob
    Blob --> Data
    Data --> Filter
    Data --> Map
    Filter --> Map
    Map --> Count
```

The dataset owns blob-backed base/query data and optional filtering and ground-truth state; the ground-truth map builds sampled per-query lookup maps and exposes `count_matches`. The diagram does not assert blob implementation details beyond the types and ownership visible in `dataset.hpp`. [cpp/bench/ann/src/common/dataset.hpp:7-8]() [cpp/bench/ann/src/common/dataset.hpp:37-68]() [cpp/bench/ann/src/common/dataset.hpp:79-115]() [cpp/bench/ann/src/common/dataset.hpp:120-164]()

Sources: [cpp/bench/ann/src/common/dataset.hpp:7-8]() [cpp/bench/ann/src/common/dataset.hpp:37-68]() [cpp/bench/ann/src/common/dataset.hpp:79-115]() [cpp/bench/ann/src/common/dataset.hpp:120-164]()

## Algorithm Wrappers

The benchmark build runner calls `create_algo<T>` with the configured algorithm name, dataset distance and dimension, and build parameters. Algorithm wrappers implement the `algo<T>` interface; the excerpts show examples for Faiss and DiskANN. CMake options determine whether several cuVS, Faiss, HNSWlib, and DiskANN integrations are included. [cpp/bench/ann/src/common/benchmark.hpp:128-135]() [cpp/bench/ann/CMakeLists.txt:13-54]()

### cuVS Wrappers

The supplied cuVS utility header maps benchmark metrics to cuVS distance types: inner product maps to `InnerProduct`, and Euclidean distance maps to `L2Expanded`. It also defines `configured_raft_resources`, which creates a RAFT device-resources object on a stream from the global benchmark stream pool and assigns a shared large-workspace resource. [cpp/bench/ann/src/cuvs/cuvs_ann_bench_utils.h:34-46]() [cpp/bench/ann/src/cuvs/cuvs_ann_bench_utils.h:110-170]()

CMake exposes separate switches for cuVS IVF-Flat, IVF-SQ, IVF-PQ, IVF-RaBitQ, CAGRA, brute force, CAGRA/HNSWlib, multi-GPU algorithms, and Vamana/DiskANN combinations. The supplied excerpts establish these build options, but do not show the implementations of each cuVS algorithm wrapper. [cpp/bench/ann/CMakeLists.txt:31-54]()

Sources: [cpp/bench/ann/src/cuvs/cuvs_ann_bench_utils.h:34-46]() [cpp/bench/ann/src/cuvs/cuvs_ann_bench_utils.h:110-170]() [cpp/bench/ann/CMakeLists.txt:31-54]()

### Third-Party Wrappers

| Integration | Wrapper behavior visible in the supplied source |
|---|---|
| Faiss GPU | `faiss_gpu<T>` maps benchmark inner-product and Euclidean metrics to Faiss metrics, owns `StandardGpuResources`, and declares build, search, and stream-access methods. Its preference requests host memory for both dataset and query data. [cpp/bench/ann/src/faiss/faiss_gpu_wrapper.h:41-50]() [cpp/bench/ann/src/faiss/faiss_gpu_wrapper.h:75-129]() |
| Faiss CPU | `faiss_cpu<T>` maps the same supported metric types, declares build and search methods, and requests host memory for dataset and query data. Its `set_search_param` implementation rejects filtering and applies IVF search parameters where applicable. [cpp/bench/ann/src/faiss/faiss_cpu_wrapper.h:27-36]() [cpp/bench/ann/src/faiss/faiss_cpu_wrapper.h:41-102]() [cpp/bench/ann/src/faiss/faiss_cpu_wrapper.h:151-165]() |
| DiskANN in-memory | `diskann_memory<T>` uses `MemoryType::kHostMmap` for dataset input and host memory for queries. Its search implementation processes each query in the supplied batch through the DiskANN index. [cpp/bench/ann/src/diskann/diskann_wrapper.h:39-78]() [cpp/bench/ann/src/diskann/diskann_wrapper.h:139-150]() |
| DiskANN SSD | `diskann_ssd<T>` is declared as a separate wrapper with build and search parameters for SSD-oriented operation. Its complete implementation is not included in the supplied excerpt. [cpp/bench/ann/src/diskann/diskann_wrapper.h:171-196]() |
| HNSWlib | CMake options enable HNSWlib and cuVS CAGRA/HNSWlib benchmark integrations, and conditionally fetch the HNSWlib dependency. The wrapper implementation is not included in the supplied excerpts. [cpp/bench/ann/CMakeLists.txt:36-37]() [cpp/bench/ann/CMakeLists.txt:124-126]() |

For Faiss GPU, the wrapper’s `get_sync_stream` returns the default stream from its Faiss GPU resource. The wrapper comments caution that the GPU resource and index are shared, and that thread safety and throughput-mode accuracy have not been investigated. [cpp/bench/ann/src/faiss/faiss_gpu_wrapper.h:108-120]() [cpp/bench/ann/src/faiss/faiss_gpu_wrapper.h:139-154]()

Sources: [cpp/bench/ann/src/faiss/faiss_gpu_wrapper.h:41-50]() [cpp/bench/ann/src/faiss/faiss_gpu_wrapper.h:75-129]() [cpp/bench/ann/src/faiss/faiss_gpu_wrapper.h:139-154]() [cpp/bench/ann/src/faiss/faiss_cpu_wrapper.h:27-36]() [cpp/bench/ann/src/faiss/faiss_cpu_wrapper.h:41-102]() [cpp/bench/ann/src/faiss/faiss_cpu_wrapper.h:151-165]() [cpp/bench/ann/src/diskann/diskann_wrapper.h:39-78]() [cpp/bench/ann/src/diskann/diskann_wrapper.h:139-150]() [cpp/bench/ann/src/diskann/diskann_wrapper.h:171-196]() [cpp/bench/ann/CMakeLists.txt:36-37]() [cpp/bench/ann/CMakeLists.txt:124-126]()

## Execution and Benchmarking

The shown runner code implements `bench_build` and begins `bench_search`. `bench_build` sets benchmark thread-local identifiers, emits build parameters as benchmark counters or labels, handles an existing index file, constructs an algorithm, selects the dataset memory type, times build iterations, and saves the resulting index when the run has not been skipped. [cpp/bench/ann/src/common/benchmark.hpp:75-95]() [cpp/bench/ann/src/common/benchmark.hpp:108-175]()

The supplied `bench_search` excerpt shows setup only: it sets thread-local benchmark identifiers, retrieves search parameters, emits parameters on thread zero, and reads `k` and `n_queries`. The remainder of its search loop is not included in the provided lines. [cpp/bench/ann/src/common/benchmark.hpp:177-197]()

### Build and Search Lifecycle

1. **Configure the build case.** `bench_build` stores the benchmark thread index and thread count in thread-local variables and passes build parameters to `dump_parameters`. [cpp/bench/ann/src/common/benchmark.hpp:108-118]()
2. **Handle an existing index file.** If the index file exists, the runner logs an overwrite when `force_overwrite` is set; otherwise it skips the case with a message. [cpp/bench/ann/src/common/benchmark.hpp:119-126]()
3. **Create the algorithm and select dataset memory.** The runner calls `create_algo<T>` with algorithm name, distance, dimension, and build parameters. It then reads the algorithm’s preference and requests the base set in that memory type. [cpp/bench/ann/src/common/benchmark.hpp:128-140]()
4. **Measure and execute build iterations.** A `cuda_timer` and NVTX scopes surround the benchmark loop. Each iteration calls `algo->build`; exceptions are reported through benchmark state. [cpp/bench/ann/src/common/benchmark.hpp:140-166]()
5. **Record and save.** If GPU timing is active, the runner adds a `GPU` counter averaged across iterations; it also records `index_size`. If the benchmark was not skipped, it creates the parent directory and calls `algo->save`. [cpp/bench/ann/src/common/benchmark.hpp:167-175]()
6. **Search setup.** `bench_search` obtains the selected search-parameter JSON and reads `k` and `n_queries`; the supplied excerpt does not show the subsequent search loop. [cpp/bench/ann/src/common/benchmark.hpp:177-197]()

Sources: [cpp/bench/ann/src/common/benchmark.hpp:75-95]() [cpp/bench/ann/src/common/benchmark.hpp:108-197]()

### NVTX and Performance Stats

`bench_build` creates an `nvtx_stats` object and an `nvtx_case` named from the benchmark state, then creates an NVTX lap for each benchmark iteration. The supplied code therefore shows NVTX instrumentation in the build path; it does not include the implementation of `nvtx_stats` or the full search-path instrumentation. [cpp/bench/ann/src/common/benchmark.hpp:140-159]() [cpp/bench/ann/src/common/benchmark.hpp:177-197]()

For GPU algorithms that expose a synchronization stream, `cuda_timer` records CUDA events on that stream and accumulates elapsed time. Its `lap` method returns a timing scope only when enabled and when a stream is present. The build runner uses laps around benchmark work and places the resulting total in the `GPU` counter. [cpp/bench/ann/src/common/util.hpp:58-73]() [cpp/bench/ann/src/common/util.hpp:75-149]() [cpp/bench/ann/src/common/benchmark.hpp:140-169]()

Sources: [cpp/bench/ann/src/common/benchmark.hpp:140-169]() [cpp/bench/ann/src/common/util.hpp:58-149]()

### Result Storage

The ANN benchmark CMake configuration includes `cmake/thirdparty/get_sqlite` to fetch SQLite. The supplied files do not show the results database implementation, schema, or write calls; accordingly, this page does not infer which benchmark metrics are persisted or how they are queried. [cpp/bench/ann/CMakeLists.txt:124-130]()

Sources: [cpp/bench/ann/CMakeLists.txt:124-130]()

**Algorithm factory and execution entities**

```mermaid
graph LR
    subgraph "Code Entity Space"
        Config["configuration::index"]
        Build["bench_build"]
        Search["bench_search"]
        Create["create_algo<T>"]
        Algo["algo<T> wrapper"]
        Timer["cuda_timer"]
        NVTX["nvtx_stats"]
        Save["algo->save"]
        SQLite["get_sqlite"]
    end

    Config --> Build
    Config --> Search
    Build --> Create
    Create --> Algo
    Build --> Timer
    Build --> NVTX
    Build --> Save
    SQLite -. "CMake dependency" .-> Build
```

This diagram uses the visible build and search function names and the algorithm factory call in `benchmark.hpp`. The SQLite node represents a CMake dependency only; no result-store code is shown in the supplied excerpts. [cpp/bench/ann/src/common/benchmark.hpp:108-175]() [cpp/bench/ann/src/common/benchmark.hpp:177-197]() [cpp/bench/ann/CMakeLists.txt:124-130]()

Sources: [cpp/bench/ann/src/common/benchmark.hpp:108-175]() [cpp/bench/ann/src/common/benchmark.hpp:177-197]() [cpp/bench/ann/CMakeLists.txt:124-130]()

## Build Configuration

`cpp/bench/ann/CMakeLists.txt` defines options for algorithm integrations. The shown defaults enable the listed Faiss GPU and CPU variants, cuVS ANN variants, HNSWlib, and DiskANN options; GGNN is off by default. On ARM-family processors, the configuration shown disables DiskANN and the cuVS Vamana/DiskANN combinations. [cpp/bench/ann/CMakeLists.txt:13-54]()

| Option | Purpose | Default or condition shown |
|---|---|---|
| `CUVS_ANN_BENCH_USE_FAISS_GPU_CAGRA` | Include Faiss CAGRA in the benchmark. | `ON` [cpp/bench/ann/CMakeLists.txt:17-20]() |
| `CUVS_ANN_BENCH_USE_CUVS_CAGRA` | Include cuVS CAGRA in the benchmark. | `ON` [cpp/bench/ann/CMakeLists.txt:31-36]() |
| `CUVS_ANN_BENCH_USE_HNSWLIB` | Include HNSWlib in the benchmark. | `ON` [cpp/bench/ann/CMakeLists.txt:36-37]() |
| `CUVS_ANN_BENCH_USE_DISKANN` | Include DiskANN search in the benchmark. | `ON`; disabled on ARM-family processors. [cpp/bench/ann/CMakeLists.txt:39-48]() |
| `CUVS_ANN_BENCH_USE_GGNN` | Include GGNN in the benchmark. | `OFF` [cpp/bench/ann/CMakeLists.txt:37-39]() |
| `CUVS_ANN_BENCH_SINGLE_EXE` | Select a single-executable build mode for benchmark modules. | `OFF` [cpp/bench/ann/CMakeLists.txt:49-51]() |

The CMake file discovers whether any `CUVS_ANN_BENCH_USE_FAISS...` option is enabled and uses that result to set `CUVS_ANN_BENCH_USE_FAISS`. It also makes Faiss GPU support conditional on `BUILD_CPU_ONLY`, derives whether cuVS is enabled from the individual cuVS options, and includes SQLite as an ANN benchmark dependency. [cpp/bench/ann/CMakeLists.txt:59-80]() [cpp/bench/ann/CMakeLists.txt:84-119]() [cpp/bench/ann/CMakeLists.txt:124-144]()

Sources: [cpp/bench/ann/CMakeLists.txt:13-54]() [cpp/bench/ann/CMakeLists.txt:59-80]() [cpp/bench/ann/CMakeLists.txt:84-119]() [cpp/bench/ann/CMakeLists.txt:124-144]()

---

# Page: Build System & CI/CD

# Build System & CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [VERSION](VERSION)
- [build.sh](build.sh)
- [ci/release/update-version.sh](ci/release/update-version.sh)
- [cmake/RAPIDS.cmake](cmake/RAPIDS.cmake)
- [cmake/rapids_config.cmake](cmake/rapids_config.cmake)
- [cpp/CMakeLists.txt](cpp/CMakeLists.txt)
- [cpp/tests/CMakeLists.txt](cpp/tests/CMakeLists.txt)
- [examples/c/CMakeLists.txt](examples/c/CMakeLists.txt)
- [examples/cpp/CMakeLists.txt](examples/cpp/CMakeLists.txt)
- [java/.gitignore](java/.gitignore)
- [java/README.md](java/README.md)
- [java/build.sh](java/build.sh)
- [java/cuvs-java/pom.xml](java/cuvs-java/pom.xml)
- [java/internal/CMakeLists.txt](java/internal/CMakeLists.txt)
- [java/panama-bindings/generate-bindings.sh](java/panama-bindings/generate-bindings.sh)
- [python/cuvs/CMakeLists.txt](python/cuvs/CMakeLists.txt)
- [python/libcuvs/CMakeLists.txt](python/libcuvs/CMakeLists.txt)
- [rust/Cargo.toml](rust/Cargo.toml)

</details>



## Purpose and scope

This page summarizes how cuVS coordinates its C++/CUDA build, language-specific builds, tests, release version updates, and documentation build entrypoint. It is a parent page: detailed configuration and workflows are covered in the child pages below. The root `build.sh` exposes targets for C++, Python, Rust, Go, Java, Lucene, docs, tests, benchmarks, and examples [build.sh:22-37]().

Sources: [build.sh:22-37]()

---

## Unified Build Entrypoint: `build.sh`

The root `build.sh` provides a common interface for invoking component builds and related tasks. It defaults to Ninja when no CMake generator is specified and identifies separate build directories for C++, Python, Rust, and Java [build.sh:77-93](), [build.sh:127-128](). Its targets are entrypoints to the underlying component build systems, rather than a replacement for them.

| Target | Component or task | Build-system connection |
| :--- | :--- | :--- |
| `libcuvs` | C++ core and C-wrapper library | CMake [build.sh:26-27]() |
| `python` | Python package | Python build target [build.sh:28]() |
| `rust` | Rust bindings | Rust build target [build.sh:29]() |
| `go` | Go bindings | Go build target [build.sh:30]() |
| `java` | Java bindings | Java build target [build.sh:31]() |
| `lucene` | Lucene codecs; requires Java bindings | Java build target [build.sh:32]() |
| `docs` | Documentation | Documentation build target [build.sh:33]() |
| `tests` | Test targets | Test build target [build.sh:34]() |
| `bench-ann` | ANN benchmarks | Benchmark build target [build.sh:35]() |
| `examples` | Example programs | Example build target [build.sh:36]() |

Sources: [build.sh:22-37](), [build.sh:77-93](), [build.sh:127-128]()

**Build entrypoints and code entities**

```mermaid
flowchart LR
    root["build.sh"]
    cpp["libcuvs"]
    python["python"]
    rust["rust"]
    go["go"]
    java["java"]
    lucene["lucene"]
    docs["docs"]
    tests["tests"]
    bench["bench-ann"]
    examples["examples"]
    cmake["cpp/CMakeLists.txt"]
    pycmake["python/cuvs/CMakeLists.txt"]
    javabuild["java/build.sh"]
    maven["java/cuvs-java/pom.xml"]

    root --> cpp
    root --> python
    root --> rust
    root --> go
    root --> java
    root --> lucene
    root --> docs
    root --> tests
    root --> bench
    root --> examples
    cpp --> cmake
    python --> pycmake
    java --> javabuild
    javabuild --> maven
```

Sources: [build.sh:22-37](), [cpp/CMakeLists.txt:6-29](), [python/cuvs/CMakeLists.txt:8-25](), [java/build.sh:28-50](), [java/cuvs-java/pom.xml:5-16]()

---

## Build System Architecture

The native C++ project is configured through `cpp/CMakeLists.txt`, which initializes RAPIDS CMake modules, configures C/C++ and optionally CUDA languages, and exposes build options for libraries, tests, benchmarks, and multi-GPU support [cpp/CMakeLists.txt:6-29](), [cpp/CMakeLists.txt:60-86](). The root `build.sh` coordinates this native build with language targets; for detailed CMake configuration, see [C++ CMake Build System](#7.1).

Sources: [cpp/CMakeLists.txt:6-29](), [cpp/CMakeLists.txt:60-86](), [build.sh:22-37]()

### C++ & CUDA (CMake)

CMake controls the native cuVS build and its options, including CPU-only builds, test and C-library builds, and CUDA architecture initialization [cpp/CMakeLists.txt:13-29](), [cpp/CMakeLists.txt:60-86](). For details, see [C++ CMake Build System](#7.1).

Sources: [cpp/CMakeLists.txt:13-29](), [cpp/CMakeLists.txt:60-86]()

### Python & Conda Packaging

The Python package has a CMake project in `python/cuvs/CMakeLists.txt`; it initializes CUDA and Cython build support, finds cuVS components, and adds Python package subdirectories [python/cuvs/CMakeLists.txt:8-25](), [python/cuvs/CMakeLists.txt:33-59](). The packaging and Conda recipe details are covered in [Python & Conda Packaging](#7.2).

Sources: [python/cuvs/CMakeLists.txt:8-25](), [python/cuvs/CMakeLists.txt:33-59]()

### Multi-Language Bindings

The root build script has separate targets for Rust, Go, and Java, and a Lucene target that requires Java bindings [build.sh:22-37](). The Java build script configures and builds native support, generates Panama bindings, then runs Maven verification for `cuvs-java` [java/build.sh:28-50](). For language-binding build details, see [Python & Conda Packaging](#7.2) for Python packaging and [CI/CD Workflows & Testing](#7.3) for build and test automation.

Sources: [build.sh:22-37](), [java/build.sh:28-50]()

---

## CI/CD Workflows & Testing

The supplied build configuration shows how C++ tests are registered: `cpp/tests/CMakeLists.txt` enables testing, defines a shared test entrypoint, and uses `ConfigureTest` to create and register test executables [cpp/tests/CMakeLists.txt:8-20](), [cpp/tests/CMakeLists.txt:22-46](), [cpp/tests/CMakeLists.txt:100-110](). The root build script also exposes options for limiting test targets, selecting a cache tool, and building Java tests [build.sh:45-68](). For GitHub Actions pipelines and broader CI details, see [CI/CD Workflows & Testing](#7.3).

Sources: [cpp/tests/CMakeLists.txt:8-20](), [cpp/tests/CMakeLists.txt:22-46](), [cpp/tests/CMakeLists.txt:100-110](), [build.sh:45-68]()

**Test build flow and code entities**

```mermaid
flowchart LR
    build["build.sh"]
    target["tests"]
    cmake["cpp/tests/CMakeLists.txt"]
    enable["enable_testing"]
    configure["ConfigureTest"]
    register["rapids_test_add"]
    exe["NEIGHBORS_TEST"]
    build --> target
    target --> cmake
    cmake --> enable
    cmake --> configure
    configure --> exe
    configure --> register
```

Sources: [build.sh:22-35](), [cpp/tests/CMakeLists.txt:8-13](), [cpp/tests/CMakeLists.txt:22-46](), [cpp/tests/CMakeLists.txt:100-110](), [cpp/tests/CMakeLists.txt:117-124]()

---

## Documentation Site (Fern & Doxygen)

The root build script includes a `docs` target and sets `FERN_DOCS_DIR` to the repository’s `fern` directory [build.sh:22-37](), [build.sh:77-84](). The supplied files do not show the docs navigation or generation configuration; for those details, see [Documentation Site (Fern & Doxygen)](#7.4).

Sources: [build.sh:22-37](), [build.sh:77-84]()

---

## Release & Versioning

`ci/release/update-version.sh` accepts a version and a `main` or `release` run context, with command-line input taking precedence over the environment variable and default [ci/release/update-version.sh:8-19](), [ci/release/update-version.sh:34-68](). It updates the root `VERSION` and `RAPIDS_BRANCH`, dependency pins, Python project metadata, workflow references, and selected documentation and code references [ci/release/update-version.sh:103-135](), [ci/release/update-version.sh:137-165](). The Java Maven project also marks its version for automatic update by this script [java/cuvs-java/pom.xml:9-13]().

**Release version update flow**

```mermaid
flowchart LR
    script["ci/release/update-version.sh"]
    context["RUN_CONTEXT"]
    version["VERSION"]
    branch["RAPIDS_BRANCH"]
    deps["dependencies.yaml"]
    projects["python/*/pyproject.toml"]
    workflows[".github/workflows/*.yaml"]
    rust["rust/Cargo.toml"]
    docs["fern/pages/developer_guide.md"]
    pom["java/cuvs-java/pom.xml"]

    script --> context
    script --> version
    script --> branch
    script --> deps
    script --> projects
    script --> workflows
    script --> rust
    script --> docs
    script -. "Java version update marker" .-> pom
```

Sources: [ci/release/update-version.sh:52-68](), [ci/release/update-version.sh:103-135](), [ci/release/update-version.sh:137-159](), [java/cuvs-java/pom.xml:9-13]()

---

## Child Pages

- [C++ CMake Build System](#7.1) — CMake configuration, dependencies, CUDA architecture setup, and JIT LTO generation.
- [Python & Conda Packaging](#7.2) — Python packaging and Conda build details.
- [CI/CD Workflows & Testing](#7.3) — CI pipelines, test automation, and related checks.
- [Documentation Site (Fern & Doxygen)](#7.4) — Documentation build and site configuration.

---

# Page: C++ CMake Build System

# C++ CMake Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/RAPIDS.cmake](cmake/RAPIDS.cmake)
- [cmake/rapids_config.cmake](cmake/rapids_config.cmake)
- [cpp/CMakeLists.txt](cpp/CMakeLists.txt)
- [cpp/cmake/modules/ConfigureCUDA.cmake](cpp/cmake/modules/ConfigureCUDA.cmake)
- [cpp/cmake/modules/FindSVE.cmake](cpp/cmake/modules/FindSVE.cmake)
- [cpp/cmake/modules/generate_cuvs_export.cmake](cpp/cmake/modules/generate_cuvs_export.cmake)
- [cpp/cmake/patches/cutlass/Support-both-CUDA-12-and-13-cccl-header-locations.patch](cpp/cmake/patches/cutlass/Support-both-CUDA-12-and-13-cccl-header-locations.patch)
- [cpp/cmake/patches/cutlass_override.json](cpp/cmake/patches/cutlass_override.json)
- [cpp/cmake/patches/ggnn_override.json](cpp/cmake/patches/ggnn_override.json)
- [cpp/cmake/patches/hnswlib_override.json](cpp/cmake/patches/hnswlib_override.json)
- [cpp/cmake/thirdparty/get_cutlass.cmake](cpp/cmake/thirdparty/get_cutlass.cmake)
- [cpp/cmake/thirdparty/get_cuvs.cmake](cpp/cmake/thirdparty/get_cuvs.cmake)
- [cpp/cmake/thirdparty/get_diskann.cmake](cpp/cmake/thirdparty/get_diskann.cmake)
- [cpp/cmake/thirdparty/get_faiss.cmake](cpp/cmake/thirdparty/get_faiss.cmake)
- [cpp/cmake/thirdparty/get_ggnn.cmake](cpp/cmake/thirdparty/get_ggnn.cmake)
- [cpp/cmake/thirdparty/get_hnswlib.cmake](cpp/cmake/thirdparty/get_hnswlib.cmake)
- [cpp/cmake/thirdparty/get_raft.cmake](cpp/cmake/thirdparty/get_raft.cmake)
- [cpp/include/cuvs/util/cutlass_utils.hpp](cpp/include/cuvs/util/cutlass_utils.hpp)
- [cpp/src/distance/detail/fused_distance_nn/cutlass_base.cuh](cpp/src/distance/detail/fused_distance_nn/cutlass_base.cuh)
- [cpp/src/distance/detail/pairwise_distance_cutlass_base.cuh](cpp/src/distance/detail/pairwise_distance_cutlass_base.cuh)
- [cpp/src/neighbors/ivf_pq/ivf_pq_compute_similarity.cuh](cpp/src/neighbors/ivf_pq/ivf_pq_compute_similarity.cuh)
- [cpp/src/neighbors/ivf_pq/ivf_pq_compute_similarity.hpp](cpp/src/neighbors/ivf_pq/ivf_pq_compute_similarity.hpp)
- [cpp/src/neighbors/ivf_pq/ivf_pq_compute_similarity_impl.cuh](cpp/src/neighbors/ivf_pq/ivf_pq_compute_similarity_impl.cuh)
- [cpp/src/neighbors/refine/refine_host.hpp](cpp/src/neighbors/refine/refine_host.hpp)
- [cpp/tests/CMakeLists.txt](cpp/tests/CMakeLists.txt)
- [examples/README.md](examples/README.md)
- [examples/c/CMakeLists.txt](examples/c/CMakeLists.txt)
- [examples/cmake/thirdparty/get_cuvs.cmake](examples/cmake/thirdparty/get_cuvs.cmake)
- [examples/cpp/CMakeLists.txt](examples/cpp/CMakeLists.txt)
- [examples/cpp/src/balanced_kmeans_example.cu](examples/cpp/src/balanced_kmeans_example.cu)
- [java/internal/CMakeLists.txt](java/internal/CMakeLists.txt)
- [python/cuvs/CMakeLists.txt](python/cuvs/CMakeLists.txt)
- [python/libcuvs/CMakeLists.txt](python/libcuvs/CMakeLists.txt)

</details>



The purpose and scope of this page is to describe the C++ CMake configuration of cuVS, including project initialization, build options, dependency configuration, CUDA compiler settings, test targets, and the available entry points for standalone examples. The supplied CMake excerpts document RAFT, Faiss, and CUTLASS configuration; they do not provide implementation details for HNSWlib, DiskANN, SQLite, JIT LTO generation, or export modules. [cpp/CMakeLists.txt:6-23]() [cpp/cmake/thirdparty/get_raft.cmake:7-59]() [cpp/cmake/thirdparty/get_faiss.cmake:8-63]() [cpp/cmake/thirdparty/get_cutlass.cmake:8-53]()

Sources: [cpp/CMakeLists.txt:6-23]() [cpp/cmake/thirdparty/get_raft.cmake:7-59]() [cpp/cmake/thirdparty/get_faiss.cmake:8-63]() [cpp/cmake/thirdparty/get_cutlass.cmake:8-53]()

## Build System Architecture

The C++ project requires CMake 4.3 and includes RAPIDS CMake modules for configuration, CPM dependency management, exports, and package finding. Unless `BUILD_CPU_ONLY` is enabled, it initializes CUDA architectures before declaring the `CUVS` project with CUDA enabled; CPU-only mode declares only C and CXX languages. The project version comes from `RAPIDS_VERSION`. [cpp/CMakeLists.txt:6-29]()

When Python is found, the top-level configuration asks RAPIDS Cython support to locate package prefixes from the Python executable and prepends those paths to `CMAKE_PREFIX_PATH`, allowing CMake to find packages provided by installed wheels. It also writes `include/cuvs/version_config.h`, chooses Release as the default build type, and disables C++ module scanning. [cpp/CMakeLists.txt:31-55]()

### Key Build Options

The options below are declared in `cpp/CMakeLists.txt`. Some settings cause other options to be disabled or alter which library targets are built. [cpp/CMakeLists.txt:60-115]()

| Option | Default | Build-system effect |
|---|---:|---|
| `BUILD_SHARED_LIBS` | `ON` | Selects shared and static library targets by default; when disabled, the build selects the static-only mode. [cpp/CMakeLists.txt:60]() [cpp/CMakeLists.txt:107-115]() |
| `BUILD_TESTS` | `ON` | Controls whether unit tests are requested. If tests are disabled, `BUILD_MNMG_TESTS` is forced off. [cpp/CMakeLists.txt:61]() [cpp/CMakeLists.txt:69-73]() |
| `BUILD_C_LIBRARY` | `ON` | Controls building the cuVS C API library. [cpp/CMakeLists.txt:62]() |
| `BUILD_CPU_ONLY` | `OFF` | Selects the CPU-only configuration; this mode forces shared libraries, tests, the C library, and the CAGRA/HNSWlib interface off, and disables C++ header installation. [cpp/CMakeLists.txt:13]() [cpp/CMakeLists.txt:88-98]() |
| `BUILD_CUVS_BENCH` | `OFF` | Controls whether cuVS ANN benchmarks are built. [cpp/CMakeLists.txt:63]() |
| `BUILD_CAGRA_HNSWLIB` | `ON` | Controls the CAGRA/HNSWlib interface; it is disabled in CPU-only mode and when shared libraries are disabled. [cpp/CMakeLists.txt:64]() [cpp/CMakeLists.txt:88-98]() |
| `BUILD_MG_ALGOS` | `ON` | Controls the multi-GPU build option. [cpp/CMakeLists.txt:65]() |
| `BUILD_MNMG_TESTS` | `OFF` | Requests multi-node, multi-GPU tests; the option is forced off when `BUILD_TESTS` is off. [cpp/CMakeLists.txt:66-73]() |
| `CUDA_STATIC_MATH_LIBRARIES` | `OFF` | Selects static CUDA math libraries when enabled. [cpp/CMakeLists.txt:78]() |
| `CUVS_STATIC_RAPIDS_LIBRARIES` | `OFF` | Requests static RAPIDS libraries. [cpp/CMakeLists.txt:79]() |
| `CUVS_COMPILE_DYNAMIC_ONLY` | `OFF` | Selects the shared-only cuVS compile mode when enabled. [cpp/CMakeLists.txt:84]() [cpp/CMakeLists.txt:107-115]() |
| `DETECT_CONDA_ENV` | `ON` | Enables Conda environment detection; if no install prefix was supplied and `CONDA_PREFIX` exists, it becomes the install prefix. [cpp/CMakeLists.txt:81]() [cpp/CMakeLists.txt:142-150]() |

The selected library targets are represented by `_cuvs_lib_targets` and `cuvs_compile_mode`: normally both `cuvs` and `cuvs_static` are selected; `CUVS_COMPILE_DYNAMIC_ONLY` selects `cuvs`; and disabling shared libraries selects `cuvs_static`. [cpp/CMakeLists.txt:100-115]()

Sources: [cpp/CMakeLists.txt:13-23]() [cpp/CMakeLists.txt:60-115]() [cpp/CMakeLists.txt:142-150]()

## Dependency Acquisition

The top-level project includes `rapids-cpm`, and the shown third-party configuration functions use `rapids_cpm_find` to resolve packages. The available excerpts establish configuration details for RAFT, Faiss, and CUTLASS. Other dependency names may appear in the project, but their acquisition behavior cannot be described from the supplied file contents. [cpp/CMakeLists.txt:7-11]() [cpp/cmake/thirdparty/get_raft.cmake:15-59]() [cpp/cmake/thirdparty/get_faiss.cmake:8-63]() [cpp/cmake/thirdparty/get_cutlass.cmake:8-53]()

### Core Dependencies

- **RAFT:** `get_raft.cmake` sets `RAFT_VERSION` from `RAPIDS_VERSION_MAJOR_MINOR`, uses the NVIDIA fork, and takes its pinned tag from `rapids-cmake-checkout-tag`. `find_and_configure_raft` invokes `rapids_cpm_find` for the `raft::raft` target and places it in the `cuvs-exports` build and install export sets. It can request the `distributed` component for MNMG dependencies, and configures RAFT with tests and primitive benchmarks disabled and `RAFT_COMPILE_LIBRARY` off. [cpp/cmake/thirdparty/get_raft.cmake:7-59]()

- **RAFT source selection and logging:** `find_and_configure_raft` can request a local clone when the pinned tag differs from the default checkout tag, or when static dependencies are requested and no local RAFT source is set. `overwrite_raft_log_active_level` removes an existing `RAFT_LOG_ACTIVE_LEVEL` interface definition and appends the value derived from `LIBRAFT_LOGGING_LEVEL`; the file validates that setting against the supported level names. [cpp/cmake/thirdparty/get_raft.cmake:20-32]() [cpp/cmake/thirdparty/get_raft.cmake:61-102]()

- **CUTLASS:** `get_cutlass.cmake` configures CUTLASS as header-only, sets its namespace to `cuvs_cutlass`, disables its cuBLAS integration, and calls `rapids_cpm_find` for `nvidia::cutlass::cutlass`. If the `CUTLASS` target exists but the namespaced target does not, the file creates an alias. [cpp/cmake/thirdparty/get_cutlass.cmake:14-49]()

### Third-Party ANN Libraries

- **Faiss:** `get_faiss.cmake` uses a generated find module based on `faiss/IndexFlat.h` and the `faiss` library, applies the package override, and resolves the package through `rapids_cpm_find`. It selects the CPU optimization level using AVX2 and optional SVE detection, and passes GPU, cuVS, Python, and CUDA static-toolkit options to the Faiss build. [cpp/cmake/thirdparty/get_faiss.cmake:8-63]()

- **Faiss targets and linking:** The function creates namespaced aliases for available Faiss targets and links Conda environment information where applicable. It exports Faiss targets if Faiss was added by CPM. For static GPU builds it sets a link-group expression; otherwise it selects an AVX2, SVE, or generic Faiss target according to detected features and options. [cpp/cmake/thirdparty/get_faiss.cmake:66-119]()

- **HNSWlib, DiskANN, and SQLite:** The supplied material lists files for HNSWlib and DiskANN configuration but does not show their contents; it provides no SQLite CMake implementation. Their package versions, acquisition rules, targets, and linking behavior therefore cannot be established from the available excerpts. [cpp/cmake/thirdparty/get_hnswlib.cmake]() [cpp/cmake/thirdparty/get_diskann.cmake]()

Sources: [cpp/CMakeLists.txt:7-11]() [cpp/cmake/thirdparty/get_raft.cmake:7-102]() [cpp/cmake/thirdparty/get_faiss.cmake:8-126]() [cpp/cmake/thirdparty/get_cutlass.cmake:8-53]() [cpp/cmake/thirdparty/get_hnswlib.cmake]() [cpp/cmake/thirdparty/get_diskann.cmake]()

## CUDA Configuration and Architecture

The top-level project initializes CUDA architecture configuration through `rapids_cuda_init_architectures(CUVS)` when `BUILD_CPU_ONLY` is off, then enables the CUDA language for the project. It also initializes the CUDA runtime with static runtime selection in the CUDA-enabled configuration. [cpp/CMakeLists.txt:15-23]() [cpp/CMakeLists.txt:160-165]()

`ConfigureCUDA.cmake` assembles `CUVS_CXX_FLAGS`, `CUVS_CUDA_FLAGS`, and `CUVS_DEBUG_CUDA_FLAGS`. The options and compiler checks control deprecation warnings, OpenMP-related pragmas, GCC warning strictness, compile-time logging, CUDA language extensions, fatbin compression, line information, and Debug CUDA flags. [cpp/cmake/modules/ConfigureCUDA.cmake:8-59]()

### Compilation Flags

- The CUDA flags enable extended lambdas and relaxed constexpr; the CXX and CUDA flags define `CUDA_API_PER_THREAD_DEFAULT_STREAM`. [cpp/cmake/modules/ConfigureCUDA.cmake:40-42]()
- RAPIDS fatbin compression is enabled for `CUVS_CUDA_FLAGS`, tuned for RAPIDS. [cpp/cmake/modules/ConfigureCUDA.cmake:43-45]()
- `CUDA_ENABLE_LINEINFO` adds `-lineinfo`; if OpenMP is found, its C++ flags are passed through the CUDA host compiler. [cpp/cmake/modules/ConfigureCUDA.cmake:47-55]()
- For GCC, the module adds warning flags and, with CUDA compiler version 11.2 or newer, treats all CUDA warnings as errors. `CUDA_LOG_COMPILE_TIME` adds NVCC’s `--time=nvcc_compile_log.csv` option. [cpp/cmake/modules/ConfigureCUDA.cmake:20-38]()
- Debug CUDA flags include `-G`, `-rdynamic`, a register-count limit, and a ptxas stack-size-warning suppression option. [cpp/cmake/modules/ConfigureCUDA.cmake:57-59]()

### Build-to-Code Association: CUDA Setup

This diagram associates the configuration names used in CMake with the CUDA project and compiler-flag variables. [cpp/CMakeLists.txt:15-29]() [cpp/cmake/modules/ConfigureCUDA.cmake:36-59]()

**CUDA architecture and compiler configuration**

```mermaid
graph TD
    CMakeLists["cpp/CMakeLists.txt"]
    BuildCPU["BUILD_CPU_ONLY"]
    ArchInit["rapids_cuda_init_architectures(CUVS)"]
    Project["project(CUVS LANGUAGES CXX C CUDA)"]
    Configure["cpp/cmake/modules/ConfigureCUDA.cmake"]
    Flags["CUVS_CUDA_FLAGS"]
    Compression["rapids_cuda_enable_fatbin_compression"]
    NVCC["CUDA compiler"]

    CMakeLists --> BuildCPU
    BuildCPU --> ArchInit
    ArchInit --> Project
    CMakeLists --> Configure
    Configure --> Flags
    Configure --> Compression
    Flags --> NVCC
```

Sources: [cpp/CMakeLists.txt:15-29]() [cpp/cmake/modules/ConfigureCUDA.cmake:8-59]()

## JIT LTO Kernel Generation

The supplied file contents do not include the JIT LTO CMake module or its generation logic. They therefore do not establish how kernels are configured, compiled, embedded, or registered, or which CMake functions and targets implement those steps. The test CMake file does show a cuTile smoke-test integration: when `CUVS_CUTILE_ENABLED` is true, it adds generated fragment registrations from `cutile_smoke_files`, compiles `TileAlgorithmPlanner.cpp` into `CUTILE_SMOKE_TEST`, and adds the generated include directory. [cpp/tests/CMakeLists.txt:149-170]()

Sources: [cpp/tests/CMakeLists.txt:149-170]()

## Testing and Examples

### Unit Tests

`cpp/tests/CMakeLists.txt` enables testing and initializes RAPIDS test support. It creates the `cuvs_test_main` object library, then defines `ConfigureTest`, which parses test options and arguments, applies default GPU and percentage settings, creates an executable, links cuVS and test dependencies, sets C++20 and CUDA20 requirements, and registers the test through `rapids_test_add`. Optional behavior includes a `NOCUDA` test variant, codebook downloads, and serial execution. [cpp/tests/CMakeLists.txt:11-20]() [cpp/tests/CMakeLists.txt:22-111]()

The shown test declarations include neighbor and clustering suites and `CUTILE_SMOKE_TEST`. The latter receives cuTile compile definitions and, when cuTile is enabled, adds generated smoke-test sources and the planner implementation. [cpp/tests/CMakeLists.txt:117-170]()

Sources: [cpp/tests/CMakeLists.txt:11-20]() [cpp/tests/CMakeLists.txt:22-111]() [cpp/tests/CMakeLists.txt:117-170]()

### Standalone Examples

The C++ examples project initializes RAPIDS CMake and CUDA architecture configuration, enables C++ and CUDA, initializes CPM, disables the C library for its cuVS dependency setup, and creates example executables linked to `cuvs::cuvs`. The listed targets cover brute force, balanced K-means, CAGRA, HNSW, IVF-Flat, IVF-PQ, Vamana, and ScaNN examples. [examples/cpp/CMakeLists.txt:7-37]() [examples/cpp/CMakeLists.txt:39-92]()

The C examples project enables C, C++, and CUDA, configures the cuVS C library, and creates C example executables linked to `cuvs::c_api` and `CUDA::cudart_static`. [examples/c/CMakeLists.txt:7-31]() [examples/c/CMakeLists.txt:33-63]()

**Standalone C example dependency path**

```mermaid
graph LR
    ExampleCMake["examples/c/CMakeLists.txt"]
    GetCuVS["examples/cmake/thirdparty/get_cuvs.cmake"]
    CApiTarget["cuvs::c_api"]
    CudaRuntime["CUDA::cudart_static"]
    CExample["CAGRA_C_EXAMPLE"]

    ExampleCMake --> GetCuVS
    ExampleCMake --> CExample
    CExample --> CApiTarget
    CExample --> CudaRuntime
```

The diagram shows the C example target and its declared CMake link dependencies; the supplied excerpt does not include the implementation of `get_cuvs.cmake`. [examples/c/CMakeLists.txt:27-39]()

Sources: [examples/cpp/CMakeLists.txt:7-37]() [examples/cpp/CMakeLists.txt:39-92]() [examples/c/CMakeLists.txt:7-31]() [examples/c/CMakeLists.txt:33-63]()

---

# Page: Python & Conda Packaging

# Python & Conda Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/build_cpp.sh](ci/build_cpp.sh)
- [ci/build_python.sh](ci/build_python.sh)
- [ci/build_wheel.sh](ci/build_wheel.sh)
- [ci/build_wheel_cuvs.sh](ci/build_wheel_cuvs.sh)
- [ci/build_wheel_libcuvs.sh](ci/build_wheel_libcuvs.sh)
- [ci/test_wheel_cuvs.sh](ci/test_wheel_cuvs.sh)
- [ci/validate_wheel.sh](ci/validate_wheel.sh)
- [conda/environments/all_cuda-129_arch-aarch64.yaml](conda/environments/all_cuda-129_arch-aarch64.yaml)
- [conda/environments/all_cuda-129_arch-x86_64.yaml](conda/environments/all_cuda-129_arch-x86_64.yaml)
- [conda/environments/all_cuda-134_arch-aarch64.yaml](conda/environments/all_cuda-134_arch-aarch64.yaml)
- [conda/environments/all_cuda-134_arch-x86_64.yaml](conda/environments/all_cuda-134_arch-x86_64.yaml)
- [conda/environments/bench_ann_cuda-129_arch-aarch64.yaml](conda/environments/bench_ann_cuda-129_arch-aarch64.yaml)
- [conda/environments/bench_ann_cuda-129_arch-x86_64.yaml](conda/environments/bench_ann_cuda-129_arch-x86_64.yaml)
- [conda/environments/bench_ann_cuda-134_arch-aarch64.yaml](conda/environments/bench_ann_cuda-134_arch-aarch64.yaml)
- [conda/environments/bench_ann_cuda-134_arch-x86_64.yaml](conda/environments/bench_ann_cuda-134_arch-x86_64.yaml)
- [conda/environments/go_cuda-129_arch-aarch64.yaml](conda/environments/go_cuda-129_arch-aarch64.yaml)
- [conda/environments/go_cuda-129_arch-x86_64.yaml](conda/environments/go_cuda-129_arch-x86_64.yaml)
- [conda/environments/go_cuda-134_arch-aarch64.yaml](conda/environments/go_cuda-134_arch-aarch64.yaml)
- [conda/environments/go_cuda-134_arch-x86_64.yaml](conda/environments/go_cuda-134_arch-x86_64.yaml)
- [conda/environments/rust_cuda-129_arch-aarch64.yaml](conda/environments/rust_cuda-129_arch-aarch64.yaml)
- [conda/environments/rust_cuda-129_arch-x86_64.yaml](conda/environments/rust_cuda-129_arch-x86_64.yaml)
- [conda/environments/rust_cuda-134_arch-aarch64.yaml](conda/environments/rust_cuda-134_arch-aarch64.yaml)
- [conda/environments/rust_cuda-134_arch-x86_64.yaml](conda/environments/rust_cuda-134_arch-x86_64.yaml)
- [conda/recipes/cuvs-bench-cpu/conda_build_config.yaml](conda/recipes/cuvs-bench-cpu/conda_build_config.yaml)
- [conda/recipes/cuvs-bench-cpu/recipe.yaml](conda/recipes/cuvs-bench-cpu/recipe.yaml)
- [conda/recipes/cuvs-bench/recipe.yaml](conda/recipes/cuvs-bench/recipe.yaml)
- [conda/recipes/cuvs/conda_build_config.yaml](conda/recipes/cuvs/conda_build_config.yaml)
- [conda/recipes/cuvs/recipe.yaml](conda/recipes/cuvs/recipe.yaml)
- [conda/recipes/libcuvs/conda_build_config.yaml](conda/recipes/libcuvs/conda_build_config.yaml)
- [conda/recipes/libcuvs/recipe.yaml](conda/recipes/libcuvs/recipe.yaml)
- [dependencies.yaml](dependencies.yaml)
- [python/cuvs/pyproject.toml](python/cuvs/pyproject.toml)
- [python/cuvs_bench/pyproject.toml](python/cuvs_bench/pyproject.toml)
- [python/libcuvs/pyproject.toml](python/libcuvs/pyproject.toml)

</details>



The cuVS Python packaging pipeline provides high-performance GPU-accelerated vector search through multiple distribution channels, including Conda packages and PyPI wheels. The system integrates modern packaging tools such as `scikit-build-core`, `rapids-build-backend`, and `rattler-build` to manage complex CUDA dependencies, C++ shared libraries, and Cython extensions [dependencies.yaml:1-30](), [python/cuvs/pyproject.toml:4-10](), [ci/build_python.sh:36-38]().

## Dependency Management System

cuVS uses a centralized dependency management system governed by `dependencies.yaml` [dependencies.yaml:1-2](). This file acts as the single source of truth for build-time, run-time, and test-time requirements across Conda, `requirements.txt`, and `pyproject.toml` configurations [dependencies.yaml:3-272]().

### The Dependency Generator
The `rapids-dependency-file-generator` utility parses `dependencies.yaml` to dynamically synchronize configuration files across the repository:
*   **Conda Environment Files**: Generates isolated architecture- and CUDA-specific environment YAML files under `conda/environments/` [dependencies.yaml:3-7](), [conda/environments/all_cuda-129_arch-x86_64.yaml:1-2]().
*   **pyproject.toml Metadata**: Automatically populates `build-system.requires`, `project.dependencies`, and `tool.rapids-build-backend` configurations for `libcuvs`, `cuvs`, and `cuvs_bench` [python/cuvs/pyproject.toml:4-27](), [python/libcuvs/pyproject.toml:4-28]().

### Data Flow: Dependency Resolution
The following diagram illustrates how dependency specifications flow from `dependencies.yaml` through the generator tool to the build backends and package outputs, mapping system names directly to underlying code entities.

**Title: Dependency Resolution and Generation Pipeline (`dependencies.yaml`)**
```mermaid
graph TD
    YAML["dependencies.yaml"] -- "rapids-dependency-file-generator" --> CONDA["conda/environments/all_cuda-129_arch-x86_64.yaml"]
    YAML -- "rapids-dependency-file-generator" --> PYPROJ_CUVS["python/cuvs/pyproject.toml"]
    YAML -- "rapids-dependency-file-generator" --> PYPROJ_LIBCUVS["python/libcuvs/pyproject.toml"]
    
    subgraph "Build Backends"
        RBB["rapids_build_backend.build"]
        SBC["scikit_build_core.build"]
        RBB -- "Delegates to" --> SBC
    end

    PYPROJ_CUVS -- "build-system.requires" --> RBB
    PYPROJ_LIBCUVS -- "build-system.requires" --> RBB
    SBC -- "Compiles & Packages" --> WHEEL["Python Wheel (.whl)"]
```
Sources: [dependencies.yaml:1-126](), [python/cuvs/pyproject.toml:4-118](), [python/libcuvs/pyproject.toml:4-89]()

---

## Python Packaging Stack

cuVS employs a layered Python build stack to compile C++ shared libraries, wrap interfaces via Cython, and package artifacts using standard PEP 517 build backends [python/cuvs/pyproject.toml:4-10](), [python/libcuvs/pyproject.toml:4-9]().

### Key Build Backends and Tools
*   **`rapids-build-backend`**: A RAPIDS-specific wrapper around `scikit-build-core` that handles automated versioning, dependency tracking, and CUDA suffixing [python/cuvs/pyproject.toml:107-120]().
*   **`scikit-build-core`**: The underlying PEP 517 build backend that bridges Python packaging with CMake configurations (`CMakeLists.txt`) [python/cuvs/pyproject.toml:92-96](), [python/libcuvs/pyproject.toml:65-70]().
*   **`cython`**: Used in the main `cuvs` package to compile low-overhead bindings (`.pyx`, `.pxd`) against the C API [dependencies.yaml:266-270](), [conda/recipes/cuvs/recipe.yaml:73]().

### Package Distribution Structure
The Python project is divided into three distinct packages:
1.  **`libcuvs`**: A library wheel containing C++ headers, shared libraries (`libcuvs.so`, `libcuvs_c.so`), and CMake configuration entry points [python/libcuvs/pyproject.toml:12-38](), [python/libcuvs/pyproject.toml:75]().
2.  **`cuvs`**: The primary Python package containing Cython modules for neighboring algorithms, clustering, distance metrics, and preprocessing [python/cuvs/pyproject.toml:12-27]().
3.  **`cuvs-bench`**: A standalone benchmarking utility package integrating with OpenSearch, Elasticsearch, and internal test runners [conda/recipes/cuvs-bench/recipe.yaml](), [python/cuvs_bench/pyproject.toml]().

Sources: [python/cuvs/pyproject.toml:4-118](), [python/libcuvs/pyproject.toml:4-89]()

---

## Conda Distribution (`rattler-build`)

cuVS uses `rattler-build` for creating optimized Conda packages across multiple CUDA versions and hardware architectures [ci/build_python.sh:36-38]().

### Recipe Implementations
The recipes leverage Jinja2 templating to determine dynamic package versions, build strings, and runtime constraints [conda/recipes/libcuvs/recipe.yaml:5-14]().

| Recipe Path | Output Package Name | Key Dependencies |
| :--- | :--- | :--- |
| `conda/recipes/libcuvs` | `libcuvs` | `libraft`, `librmm`, `cuda-version`, `libkvikio` [conda/recipes/libcuvs/recipe.yaml:88-90]() |
| `conda/recipes/cuvs` | `cuvs` | `libcuvs`, `pylibraft`, `cuda-python`, `numpy` [conda/environments/all_cuda-129_arch-x86_64.yaml:13-42]() |
| `conda/recipes/cuvs-bench` | `cuvs-bench` | `cuvs`, `cupy`, `pandas`, `click` [conda/environments/bench_ann_cuda-129_arch-x86_64.yaml:11-44]() |

### Build Orchestration Workflow
The build script `ci/build_python.sh` manages local channel integration and executes `rattler-build` sequentially for each package [ci/build_python.sh:16-59](). C++ packages are built first and published to a local channel so that subsequent Python binding packages can resolve them at build time [ci/build_python.sh:16-28]().

**Title: Conda Package Build Pipeline (`ci/build_python.sh`)**
```mermaid
graph TD
    START["ci/build_python.sh"] --> DL["rapids-download-from-github (libcuvs conda package)"]
    DL --> PREP["rapids-rattler-channel-string"]
    PREP --> BUILD_CUVS["rattler-build build --recipe conda/recipes/cuvs"]
    BUILD_CUVS --> BUILD_BENCH["rattler-build build --recipe conda/recipes/cuvs-bench"]
    BUILD_BENCH --> CHECK_MAJOR{"RAPIDS_CUDA_MAJOR == 13"}
    CHECK_MAJOR -- "Yes" --> BUILD_CPU["rattler-build build --recipe conda/recipes/cuvs-bench-cpu"]
    CHECK_MAJOR -- "No" --> END["Package Build Complete"]
    BUILD_CPU --> END
```
Sources: [conda/recipes/libcuvs/recipe.yaml:1-110](), [ci/build_python.sh:1-63]()

---

## Wheel Distribution, Repair & Validation

Python wheels are compiled using `pip wheel` within `ci/build_wheel.sh` and subsequently processed with `auditwheel` to bundle or exclude shared objects [ci/build_wheel.sh:69-100]().

### Build and Repair Pipeline
The script `ci/build_wheel.sh` handles environment initialization, compiler caching via `sccache`, wheel compilation, and `auditwheel repair` [ci/build_wheel.sh:26-100]().

**Title: Wheel Build and Audit Repair Workflow (`ci/build_wheel.sh`)**
```mermaid
graph LR
    subgraph "Compilation Phase"
        INIT["ci/build_wheel.sh"] --> SCCACHE["rapids-configure-sccache"]
        SCCACHE --> PIP_WHEEL["pip wheel -w dist ."]
        PIP_WHEEL --> RAW_WHEEL["dist/*.whl (Raw Wheel)"]
    end

    subgraph "Repair Phase"
        RAW_WHEEL --> AUDIT["python -m auditwheel repair"]
        EXCLUDES["EXCLUDE_ARGS"] -- "Excludes libcublas, libraft, librmm, etc." --> AUDIT
        AUDIT --> OUTPUT["RAPIDS_WHEEL_BLD_OUTPUT_DIR/*.whl"]
    end
```
Sources: [ci/build_wheel.sh:26-100]()

### Exclusion Management (`EXCLUDE_ARGS`)
To prevent package bloat and avoid symbol conflicts with host CUDA drivers or sibling RAPIDS libraries, `ci/build_wheel.sh` explicitly excludes standard system and runtime libraries from wheel bundling [ci/build_wheel.sh:38-58](). Exclusions include:
*   CUDA runtime and math libraries (`libcublas.so.*`, `libcusolver.so.*`, `libnvrtc.so.*`) [ci/build_wheel.sh:39-47]().
*   RAPIDS core dependencies (`libraft.so`, `librmm.so`, `libkvikio.so*`) [ci/build_wheel.sh:44-50]().
*   Internal C++ binaries (`libcuvs.so`, `libcuvs_c.so`) when building top-level Python wheels [ci/build_wheel.sh:53-58]().

### Wheel Validation and Testing
Post-build validation is handled by `ci/validate_wheel.sh` using `pydistcheck`, `twine check`, and `abi3audit` [ci/validate_wheel.sh:14-54](). Functional testing is managed by `ci/test_wheel_cuvs.sh`, which provisions a clean virtual environment, verifies shared library loading (`libcuvs.load_library()`), and executes the pytest suite [ci/test_wheel_cuvs.sh:18-41]().

Sources: [ci/build_wheel.sh:38-58](), [ci/validate_wheel.sh:14-54](), [ci/test_wheel_cuvs.sh:18-41]()

---

## CUDA Suffixing and Matrix Builds

To support concurrent installations of multiple CUDA toolkit versions on PyPI (e.g., `cuvs-cu12`), the packaging system utilizes CUDA suffixing [python/cuvs/pyproject.toml:107-120]().

*   **Matrix Configuration**: Configured in `pyproject.toml` under `[tool.rapids-build-backend]` using parameters like `matrix-entry = "cuda_suffixed=true;use_cuda_wheels=true"` [python/cuvs/pyproject.toml:107-120](), [python/libcuvs/pyproject.toml:82-94]().
*   **Version Independence**: Conda recipes specify `version_independent: true` for the Python layer, decoupling the Python package version from specific Python interpreter minor versions [conda/recipes/libcuvs/recipe.yaml]().
*   **Stable ABI**: Build scripts support a `--stable` flag configuring `skbuild.wheel.py-api` (such as `cp311` or `abi3`) to generate ABI-3 compliant wheels that work across multiple Python minor versions without recompilation [ci/build_wheel.sh:12-18](), [ci/build_wheel.sh:76-79]().

Sources: [python/cuvs/pyproject.toml:107-120](), [python/libcuvs/pyproject.toml:82-94](), [ci/build_wheel.sh:12-79]()

---

# Page: CI/CD Workflows & Testing

# CI/CD Workflows & Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/CODE_OF_CONDUCT.md](.github/CODE_OF_CONDUCT.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/labeler.yml](.github/labeler.yml)
- [.github/release.yml](.github/release.yml)
- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [.github/workflows/check-c-abi.yaml](.github/workflows/check-c-abi.yaml)
- [.github/workflows/clib-build.yaml](.github/workflows/clib-build.yaml)
- [.github/workflows/labeler.yml](.github/workflows/labeler.yml)
- [.github/workflows/matrix-job.yaml](.github/workflows/matrix-job.yaml)
- [.github/workflows/pr.yaml](.github/workflows/pr.yaml)
- [.github/workflows/store-c-abi-baseline.yaml](.github/workflows/store-c-abi-baseline.yaml)
- [.github/workflows/test.yaml](.github/workflows/test.yaml)
- [.github/workflows/trigger-breaking-change-alert.yaml](.github/workflows/trigger-breaking-change-alert.yaml)
- [.github/workflows/update-c-abi-baseline.yaml](.github/workflows/update-c-abi-baseline.yaml)
- [.github/zizmor.yml](.github/zizmor.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.yamllint.yaml](.yamllint.yaml)
- [Dockerfile](Dockerfile)
- [RAPIDS_BRANCH](RAPIDS_BRANCH)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [VERSION](VERSION)
- [build.sh](build.sh)
- [ci/build_docs.sh](ci/build_docs.sh)
- [ci/build_go.sh](ci/build_go.sh)
- [ci/build_java.sh](ci/build_java.sh)
- [ci/build_lucene.sh](ci/build_lucene.sh)
- [ci/build_rust.sh](ci/build_rust.sh)
- [ci/check_c_abi/pyproject.toml](ci/check_c_abi/pyproject.toml)
- [ci/check_style.sh](ci/check_style.sh)
- [ci/checks/run_spotless.sh](ci/checks/run_spotless.sh)
- [ci/release/update-version.sh](ci/release/update-version.sh)
- [ci/test_cpp.sh](ci/test_cpp.sh)
- [ci/test_java.sh](ci/test_java.sh)
- [ci/test_lucene.sh](ci/test_lucene.sh)
- [ci/test_python.sh](ci/test_python.sh)
- [cpp/tests/python/test_compute_matrix_product.py](cpp/tests/python/test_compute_matrix_product.py)
- [examples/java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/examples/AcceleratedHnswExample.java](examples/java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/examples/AcceleratedHnswExample.java)
- [examples/java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/examples/IndexAndSearchonGPUExample.java](examples/java/cuvs-lucene/src/main/java/com/nvidia/cuvs/lucene/examples/IndexAndSearchonGPUExample.java)
- [fern/pages/cuvs_bench/install.md](fern/pages/cuvs_bench/install.md)
- [java/.gitignore](java/.gitignore)
- [java/README.md](java/README.md)
- [java/build.sh](java/build.sh)
- [java/cuvs-java/pom.xml](java/cuvs-java/pom.xml)
- [java/panama-bindings/generate-bindings.sh](java/panama-bindings/generate-bindings.sh)
- [python/cuvs_bench/cuvs_bench/plot/__main__.py](python/cuvs_bench/cuvs_bench/plot/__main__.py)
- [rust/Cargo.toml](rust/Cargo.toml)

</details>



## Purpose and scope

This page describes the repository’s GitHub Actions workflows, changed-file filtering, language-specific build and test entry points, C-ABI checks, pre-commit validation, build caching, and release version updates. The workflows combine repository-defined scripts with reusable RAPIDS workflows. [`.github/workflows/pr.yaml:1-46`]() [`.github/workflows/build.yaml:1-63`]() [`.github/workflows/test.yaml:1-52`]() [`build.sh:6-10`]()  
Sources: [`.github/workflows/pr.yaml:1-46`]() [`.github/workflows/build.yaml:1-63`]() [`.github/workflows/test.yaml:1-52`]() [`build.sh:6-10`]()

---

## 1. Pipeline Architecture & Workflows

The CI configuration has three principal workflow entry points:

- **PR workflow (`.github/workflows/pr.yaml`)**: runs on pushes to branches matching `pull-request/[0-9]+`. Its `pr-builder` job depends on build details, changed-file analysis, checks, C-ABI and security jobs, language build and test jobs, documentation jobs, wheel jobs, and the devcontainer job. It runs with `if: always()` and passes the collected job results to the reusable PR builder. [`.github/workflows/pr.yaml:1-44`]()
- **Build workflow (`.github/workflows/build.yaml`)**: runs on pushes to `main` and `release/*`, on matching version tags, or by manual dispatch. Manual inputs identify the target branch, date, commit SHA, and build type. The workflow uses reusable RAPIDS workflows and repository-local reusable workflows to build components. [`.github/workflows/build.yaml:1-36`]() [`.github/workflows/build.yaml:52-88`]()
- **Test workflow (`.github/workflows/test.yaml`)**: is manually dispatched with branch, date, SHA, and build type inputs. It invokes C++ post-build checks and test jobs, Python tests, Java and Lucene scripts, and wheel tests. [`.github/workflows/test.yaml:1-23`]() [`.github/workflows/test.yaml:27-52`]() [`.github/workflows/test.yaml:96-157`]()

Both `pr.yaml` and `build.yaml` define concurrency groups and enable cancellation of an earlier run in the same group. The build workflow includes event and build-type information in its concurrency key; the PR workflow groups by workflow and ref. [`.github/workflows/pr.yaml:6-8`]() [`.github/workflows/build.yaml:31-33`]()

### PR-to-build-and-test flow

The diagram maps workflow-level job names and script entry points. Some jobs are reusable workflows hosted in `rapidsai/shared-workflows`; their internal implementation is not defined in the supplied repository excerpts. [`.github/workflows/pr.yaml:10-44`]() [`.github/workflows/build.yaml:54-70`]() [`.github/workflows/test.yaml:27-71`]() [`.github/workflows/test.yaml:96-157`]()

**PR and test workflow job relationships**

```mermaid
graph TD
    PR["pull-request branch push"] --> CF["changed-files"]
    PR --> BD["build-details"]
    PR --> NIGHT["check-nightly-ci"]
    PR --> CABI["check-c-abi"]
    PR --> CPPBUILD["conda-cpp-build"]
    CPPBUILD --> CPPTEST["conda-cpp-tests"]
    CPPBUILD --> PYBUILD["conda-python-build"]
    CPPBUILD --> RUST["rust-build"]
    CPPBUILD --> GO["go-build"]
    CPPBUILD --> JAVA["java-build"]
    JAVA --> LUCENE["lucene-build"]
    PYBUILD --> PYTEST["conda-python-tests"]
    CPPTEST --> FINAL["pr-builder"]
    PYTEST --> FINAL
    CABI --> FINAL
    RUST --> FINAL
    GO --> FINAL
    JAVA --> FINAL
    LUCENE --> FINAL
    CF --> FINAL
    BD --> FINAL
    NIGHT --> FINAL
    TESTWF["test.yaml workflow_dispatch"] --> CPPTEST
    TESTWF --> PYTEST
    TESTWF --> JAVATEST["conda-java-tests"]
    TESTWF --> LUCENETEST["conda-lucene-tests"]
    TESTWF --> WHEEL["wheel-tests-cuvs"]
```

Sources: [`.github/workflows/pr.yaml:10-44`]() [`.github/workflows/build.yaml:54-70`]() [`.github/workflows/test.yaml:27-71`]() [`.github/workflows/test.yaml:96-157`]()

### Build workflow and binding dependencies

The build workflow makes `rust-build`, `go-build`, and `java-build` depend on `cpp-build`. `lucene-build` depends on `java-build` because it consumes the Java artifact. The Rust and Go jobs use `matrix-job.yaml` with `ci/build_rust.sh` and `ci/build_go.sh`; Java uses `ci/build_java.sh`, and Lucene uses `ci/build_lucene.sh`. [`.github/workflows/build.yaml:54-70`]() [`.github/workflows/build.yaml:88-170`]()

`python-build` depends on both `build-details` and `cpp-build`, uses the reusable conda Python build workflow, and runs `ci/build_python.sh`. Its matrix filter selects the minimum supported Python version for each CUDA-version and architecture pair. [`.github/workflows/build.yaml:171-190`]()

**Build workflow dependency chain**

```mermaid
graph TD
    DETAILS["build-details"] --> CPP["cpp-build"]
    CPP --> RUST["rust-build"]
    CPP --> GO["go-build"]
    CPP --> JAVA["java-build"]
    JAVA --> LUCENE["lucene-build"]
    DETAILS --> PYTHON["python-build"]
    CPP --> PYTHON
    CPP --> UPLOAD["upload-conda"]
    PYTHON --> UPLOAD
    CPP --> SCRIPTCPP["ci/build_cpp.sh"]
    RUST --> SCRIPTRUST["ci/build_rust.sh"]
    GO --> SCRIPTGO["ci/build_go.sh"]
    JAVA --> SCRIPTJAVA["ci/build_java.sh"]
    LUCENE --> SCRIPTLUCENE["ci/build_lucene.sh"]
    PYTHON --> SCRIPTPY["ci/build_python.sh"]
```

Sources: [`.github/workflows/build.yaml:52-70`]() [`.github/workflows/build.yaml:88-170`]() [`.github/workflows/build.yaml:171-196`]()

---

## 2. Changed-Files Optimization & Smart Filtering

The PR workflow calls the reusable `changed-files.yaml` workflow and supplies a `files_yaml` mapping that defines path patterns for categories such as `build_docs`, `test_cpp`, `test_standalone_c`, `test_java`, and `test_python_conda`. Positive patterns select relevant changes; negative patterns exclude paths that should not trigger a category. [`.github/workflows/pr.yaml:66-123`]() [`.github/workflows/pr.yaml:136-206`]()

For example, `test_cpp` includes C/C++ sources, CMake files, dependency metadata, the C++ build and test scripts, and the PR workflow itself. It excludes review-guideline files and C++ Doxygen content. [`.github/workflows/pr.yaml:108-122`]() `test_standalone_c` similarly includes C API, standalone-C, CMake, and C++ paths. [`.github/workflows/pr.yaml:123-135`]()

The visible `test_java` filter uses a broad initial `**` pattern followed by exclusions for many unrelated project areas, including Python, Rust, Go, examples, documentation, and several build/test scripts. The supplied workflow excerpt does not show the end of the filter or the downstream job conditions that consume the categories, so the exact complete Java matching behavior cannot be inferred here. [`.github/workflows/pr.yaml:136-196`]()

The `build_docs` filter also starts broadly and excludes selected repository metadata, workflow files, CI scripts, and other non-documentation paths. This is a path-selection policy, not a description of the reusable workflow’s internal scheduling logic. [`.github/workflows/pr.yaml:74-107`]()

Sources: [`.github/workflows/pr.yaml:66-123`]() [`.github/workflows/pr.yaml:123-135`]() [`.github/workflows/pr.yaml:136-206`]()

---

## 3. Multi-Language Testing & Build Scripts

The test workflow delegates C++ and Python testing to RAPIDS reusable workflows and invokes repository scripts for Java, Lucene, and wheel testing. It provides the same manual-dispatch build coordinates—`branch`, `date`, `sha`, and `build_type`—to these jobs. [`.github/workflows/test.yaml:3-23`]() [`.github/workflows/test.yaml:27-157`]()

| Area | Workflow job / script | Behavior visible in the supplied files |
|---|---|---|
| C++ post-build checks | `conda-cpp-checks` | Calls the reusable `conda-cpp-post-build-checks.yaml` workflow for package `libcuvs`; specifies symbol exclusions for Thrust and CUB. [`.github/workflows/test.yaml:27-42`]() |
| C++ tests | `conda-cpp-tests` → `ci/test_cpp.sh` | Splits tests into four shards and passes the shard number and total to the script. Configures a CUDA JIT cache for the job. [`.github/workflows/test.yaml:43-95`]() |
| Python tests | `conda-python-tests` → `ci/test_python.sh` | Calls the reusable conda Python test workflow with the selected branch, date, SHA, and build type. [`.github/workflows/test.yaml:96-111`]() |
| Java tests | `conda-java-tests` → `ci/test_java.sh` | Runs through the repository’s `matrix-job.yaml` reusable workflow. [`.github/workflows/test.yaml:112-126`]() |
| Lucene tests | `conda-lucene-tests` → `ci/test_lucene.sh` | Runs through `matrix-job.yaml`. [`.github/workflows/test.yaml:127-141`]() |
| Wheel tests | `wheel-tests-cuvs` → `ci/test_wheel_cuvs.sh` | Calls the reusable wheel-test workflow. [`.github/workflows/test.yaml:142-157`]() |

### C++ sharding and test setup

`ci/test_cpp.sh` defaults to one shard when arguments are not supplied. With shard arguments, it passes the shard and shard count to CTest’s `-I` option so separate CI jobs execute portions of the test list. The workflow configures four shards and disables fail-fast for the shard matrix. [`.github/workflows/test.yaml:43-63`]() [`ci/test_cpp.sh:7-12`]() [`ci/test_cpp.sh:68-72`]()

The script configures strict Conda channel priority, downloads the C++ package artifact for the CUDA version, generates a test environment using the `test_cpp` dependency key, creates and activates that environment, and prepares a test-results directory. It sets up `CUDA_CACHE_PATH`, prints environment and GPU information, and fetches the Vamana test dataset. [`.ci/test_cpp.sh:13-56`]() *Correction: the source path is `ci/test_cpp.sh`.* [`ci/test_cpp.sh:13-56`]()

The first shard runs the Python build-utilities tests under `cpp/tests/python`; all shards run the C++ tests from the `libcuvs-tests` package using CTest with a timeout. The script reports the JIT cache contents before and after the tests. [`ci/test_cpp.sh:38-46`]() [`ci/test_cpp.sh:62-75`]()

**C++ test data flow**

```mermaid
graph TD
    JOB["conda-cpp-tests"] --> SHARD["matrix.shard and matrix.num_shards"]
    SHARD --> SCRIPT["ci/test_cpp.sh"]
    SCRIPT --> ARTIFACT["rapids-download-from-github"]
    SCRIPT --> DEPS["rapids-dependency-file-generator test_cpp"]
    DEPS --> ENV["conda environment test"]
    ENV --> DATA["ci/get_test_data.sh"]
    DATA --> PYTEST["pytest cpp/tests/python on shard 1"]
    DATA --> CTEST["ctest -I SHARD,,NUM_SHARDS"]
    CACHE["CUDA_CACHE_PATH"] --> SCRIPT
    CACHEKEY["cache-key-files and cache-key-matrix-fields"] --> JOB
```

Sources: [`.github/workflows/test.yaml:43-95`]() [`ci/test_cpp.sh:7-56`]() [`ci/test_cpp.sh:62-75`]()

### Local build entry point

The repository’s `build.sh` supports targets for `libcuvs`, Python, Rust, Go, Java, Lucene, documentation, tests, benchmarks, examples, and the standalone C tarball. Its help text also exposes a `--cache-tool=<tool>` option, listing `ccache`, `sccache`, and `distcc` as examples. This establishes that the local build entry point can accept a build-cache tool; it does not establish that every CI job enables `sccache`. [`build.sh:22-37`]() [`build.sh:64-70`]()

Sources: [`build.sh:22-37`]() [`build.sh:64-70`]() [`.github/workflows/test.yaml:43-157`]()

---

## 4. Code Quality & Pre-commit Hooks

`.pre-commit-config.yaml` defines repository hooks for security scanning, formatting, linting, generated API-reference updates, and source checks. The secret scan is listed before the formatting hooks, with a comment explaining that it should run first. [`.pre-commit-config.yaml:4-17`]()

| Check area | Hooks and scope |
|---|---|
| Secrets and basic file checks | `secret-scan-trufflehog`, JSON/XML checks, trailing-whitespace cleanup, end-of-file fixing, and symlink checks. [`.pre-commit-config.yaml:4-17`]() |
| Python and Cython | `isort` for Cython files under `python/`; `ruff-check` with `--fix`; `ruff-format`; `mypy` over specified Python, CMake-module, test, and CI-check paths; and `pydocstyle`. [`.pre-commit-config.yaml:18-50`]() |
| C, C++, and CUDA | `clang-format` for C/C++/CUDA file types, using the repository style file. [`.pre-commit-config.yaml:51-56`]() |
| Generated Fern API reference | The local `fern-api-reference` hook runs `fern/scripts/generate_api_reference.py --quiet` when API source or generated reference paths match its configured file patterns. [`.pre-commit-config.yaml:57-78`]() |
| CMake and includes | Local `cmake-format` and `cmake-lint` hooks call `cpp/scripts/run-cmake-format.sh`; `include-check` invokes `cpp/scripts/include_checker.py` on benchmark, include, and test trees. [`.pre-commit-config.yaml:85-114`]() |
| Rust and Java | `cargo-fmt` formats the Rust workspace manifest; `spotless-fmt` invokes `ci/checks/run_spotless.sh` for configured Java source paths. [`.pre-commit-config.yaml:115-127`]() |
| Template formatting and spelling | `clang-format-with-cmake-placeholders` checks configured template extensions, and `codespell` uses `pyproject.toml`. [`.pre-commit-config.yaml:129-151`]() |
| Dependency and copyright checks | RAPIDS hooks include `verify-dependencies` and `verify-copyright`, with configured source-file patterns and exclusions. [`.pre-commit-config.yaml:152-180`]() |

The PR workflow includes a `checks` job in the final `pr-builder` dependency list; the supplied excerpt does not expose the job’s complete configuration or prove that every listed pre-commit hook runs for every PR. [`.github/workflows/pr.yaml:10-44`]() The main-branch build workflow calls the shared `checks.yaml` workflow and disables several checks that are specific to PRs, including size, generated-file, PR-job-dependency, and version-file checks. [`.github/workflows/build.yaml:37-51`]()

Sources: [`.pre-commit-config.yaml:4-180`]() [`.github/workflows/pr.yaml:10-44`]() [`.github/workflows/build.yaml:37-51`]()

---

## 5. C-ABI Stability & Specialized Builds

### C-ABI check

The PR workflow lists `check-c-abi` as a required dependency of `pr-builder`. The build workflow also defines a Rocky 8 standalone C-library build job using the repository-local `.github/workflows/clib-build.yaml` workflow. [`.github/workflows/pr.yaml:10-19`]() [`.github/workflows/build.yaml:74-87`]()

The supplied contents identify `.github/workflows/check-c-abi.yaml`, `.github/workflows/store-c-abi-baseline.yaml`, and `.github/workflows/update-c-abi-baseline.yaml` as related workflow files, but do not include their contents. Consequently, details of ABI comparison, baseline storage or updates, and the precise API compatibility rules are not established by the excerpts available for this page. [`.github/workflows/pr.yaml:16-18`]() *The workflow filenames are listed in the supplied additional-files inventory; no line ranges for their contents were provided.*  
Sources: [`.github/workflows/pr.yaml:10-19`]() [`.github/workflows/build.yaml:74-87`]()

### Rocky 8 standalone C-library build

The build workflow delegates `rocky8-clib-standalone-build` to `.github/workflows/clib-build.yaml`, passing `build_type`, `branch`, `date`, `sha`, and `matrix_type`. The PR workflow includes both `rocky8-clib-standalone-build` and `rocky8-clib-tests` in the final status dependencies. The supplied excerpt does not expose the local reusable workflow’s implementation or the standalone test job details. [`.github/workflows/build.yaml:74-87`]() [`.github/workflows/pr.yaml:17-25`]()  
Sources: [`.github/workflows/build.yaml:74-87`]() [`.github/workflows/pr.yaml:17-25`]()

Sources: [`.github/workflows/pr.yaml:10-25`]() [`.github/workflows/build.yaml:74-87`]()

---

## 6. Caching, Infrastructure & Release Management

### CUDA JIT cache and build-cache tooling

The C++ test workflow configures a cache path at `.cache/cuda-jit` and constructs cache identity from JIT-relevant CMake, kernel, test, and dependency paths. It also includes matrix fields for CUDA version, architecture, Linux version, GPU, driver, and dependencies. The cache is read-only when the input branch is not `main`, so PR jobs can restore the shared cache without writing to it. [`.github/workflows/test.yaml:64-95`]()

`ci/test_cpp.sh` reads `CUDA_CACHE_PATH`, defaults it to `.cache/cuda-jit` when unset, converts relative paths to absolute paths, exports it, and creates the directory. It reports cache file counts before and after testing. [`ci/test_cpp.sh:38-46`]() The workflow comments explain that cache keys are shard-specific and that the cache is intended to reuse CUDA driver JIT entries. [`.github/workflows/test.yaml:64-94`]()

Separately, `build.sh` exposes a `--cache-tool` option and names `sccache` as one possible tool. The supplied workflow excerpts do not show `sccache` being selected in a GitHub Actions job; the explicit CI cache configuration shown here is for the CUDA driver JIT cache. [`build.sh:64-70`]() [`.github/workflows/test.yaml:64-95`]()

**Cache data flow**

```mermaid
graph TD
    SOURCES["JIT source and test paths"] --> KEY["cache-key-files"]
    MATRIX["CUDA_VER ARCH LINUX_VER GPU DRIVER DEPENDENCIES"] --> KEY
    SHARD["shard number"] --> PREFIX["cache-key-prefix"]
    KEY --> WORKFLOW["conda-cpp-tests cache"]
    PREFIX --> WORKFLOW
    MAIN["inputs.branch equals main"] --> WRITE["cache read-write"]
    PR["inputs.branch differs from main"] --> READONLY["cache read-only"]
    WORKFLOW --> PATH["CUDA_CACHE_PATH"]
    PATH --> SCRIPT["ci/test_cpp.sh"]
    SCRIPT --> DRIVER["CUDA driver JIT cache"]
```

Sources: [`.github/workflows/test.yaml:64-95`]() [`ci/test_cpp.sh:38-46`]() [`build.sh:64-70`]()

### Release workflow triggers and version updates

The build workflow runs on pushes to `main` or `release/*`, and on tags matching the configured `vYY.MM.PP`-style numeric pattern. Manual dispatch accepts an explicit `build_type` whose default is `nightly`. [`.github/workflows/build.yaml:3-29`]()

`ci/release/update-version.sh` must be run from the repository root, where it verifies the presence of `VERSION`, the script itself, and the `python` directory. Its CLI `--run-context` takes precedence over `RAPIDS_RUN_CONTEXT`; if neither is set, it defaults to `main`. Only `main` and `release` are accepted contexts. [`ci/release/update-version.sh:8-32`]() [`ci/release/update-version.sh:34-68`]()

The script reads a new version in `YY.MM.PP` form, obtains the current tag from tags merged into `HEAD`, and derives short and full version values. In `main` context it targets `main`; in `release` context it targets `release/<YY.MM>`. It then writes the new version to `VERSION` and the chosen branch to `RAPIDS_BRANCH`. [`ci/release/update-version.sh:70-105`]()

The updater also rewrites matching dependency constraints in `dependencies.yaml`, Conda environment YAML files, and Python project `pyproject.toml` files; updates shared-workflow references and version-like strings in GitHub workflow YAML; and adjusts selected documentation, README, Rust manifest, and devcontainer references. The shown excerpt includes the devcontainer update logic through line 166. [`ci/release/update-version.sh:107-166`]() The Java Maven manifest documents that its project version is automatically updated by this script. [`java/cuvs-java/pom.xml:9-13`]()

### Breaking-change notifications

The separate `Trigger Breaking Change Notifications` workflow listens for pull-request close, reopen, label, and unlabel events. Its job runs only when the PR has a `breaking` label, then calls the shared breaking-change alert workflow with PR and sender metadata and a Slack webhook secret. [`.github/workflows/trigger-breaking-change-alert.yaml:1-35`]()

Sources: [`.github/workflows/test.yaml:64-95`]() [`ci/test_cpp.sh:38-46`]() [`build.sh:64-70`]() [`.github/workflows/build.yaml:3-29`]() [`ci/release/update-version.sh:8-32`]() [`ci/release/update-version.sh:34-68`]() [`ci/release/update-version.sh:70-105`]() [`ci/release/update-version.sh:107-166`]() [`java/cuvs-java/pom.xml:9-13`]() [`.github/workflows/trigger-breaking-change-alert.yaml:1-35`]()

---

## 7. Code Entity to CI Mapping

This diagram associates CI responsibilities with repository-defined workflow job identifiers, scripts, and configuration files. Reusable shared workflows are shown as workflow targets where the repository configuration names them; their internal implementation is outside the supplied file excerpts. [`.github/workflows/pr.yaml:10-44`]() [`.github/workflows/build.yaml:54-70`]() [`.github/workflows/build.yaml:88-190`]() [`.github/workflows/test.yaml:27-157`]() [`.pre-commit-config.yaml:4-180`]() [`ci/release/update-version.sh:8-19`]()

**CI responsibility to code-entity mapping**

```mermaid
graph TD
    PR["PR status aggregation"] --> PRBUILDER["pr-builder"]
    PRBUILDER --> PRYAML[".github/workflows/pr.yaml"]
    CHANGES["path-based job selection"] --> CHANGED["changed-files"]
    CHANGED --> PRYAML
    CPP["C++ build"] --> CPPSCRIPT["ci/build_cpp.sh"]
    CPPSCRIPT --> BUILD["cpp-build"]
    PY["Python build and tests"] --> PYBUILD["ci/build_python.sh"]
    PY --> PYTEST["ci/test_python.sh"]
    RUST["Rust build"] --> RUSTSCRIPT["ci/build_rust.sh"]
    GO["Go build"] --> GOSCRIPT["ci/build_go.sh"]
    JAVA["Java and Lucene build"] --> JAVASCRIPT["ci/build_java.sh"]
    JAVA --> LUCENESCRIPT["ci/build_lucene.sh"]
    TESTS["C++ test execution"] --> TESTCPP["ci/test_cpp.sh"]
    TESTCPP --> CTEST["ctest shard selection"]
    ABI["C-ABI status requirement"] --> CABI["check-c-abi"]
    STYLE["style and source checks"] --> PRECOMMIT[".pre-commit-config.yaml"]
    VERSION["release version update"] --> UPDATE["ci/release/update-version.sh"]
    VERSION --> RAPIDSBRANCH["RAPIDS_BRANCH"]
    BUILD --> BUILDYAML[".github/workflows/build.yaml"]
    TESTS --> TESTYAML[".github/workflows/test.yaml"]
```

Sources: [`.github/workflows/pr.yaml:10-44`]() [`.github/workflows/build.yaml:54-70`]() [`.github/workflows/build.yaml:88-190`]() [`.github/workflows/test.yaml:27-157`]() [`.pre-commit-config.yaml:4-180`]() [`ci/release/update-version.sh:8-19`]() [`ci/release/update-version.sh:89-105`]()

---

# Page: Documentation Site (Fern & Doxygen)

# Documentation Site (Fern & Doxygen)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/src/preprocessing/quantize/pq.cpp](c/src/preprocessing/quantize/pq.cpp)
- [cpp/src/cluster/detail/kmeans_ann_assignment_core.cuh](cpp/src/cluster/detail/kmeans_ann_assignment_core.cuh)
- [cpp/src/distance/detail/top_1_nn_cagra.cuh](cpp/src/distance/detail/top_1_nn_cagra.cuh)
- [fern/docs.yml](fern/docs.yml)
- [fern/pages/build.md](fern/pages/build.md)
- [fern/pages/c_api/c-api-distance-distance.md](fern/pages/c_api/c-api-distance-distance.md)
- [fern/pages/c_api/c-api-neighbors-hnsw.md](fern/pages/c_api/c-api-neighbors-hnsw.md)
- [fern/pages/c_api/c-api-neighbors-mg-common.md](fern/pages/c_api/c-api-neighbors-mg-common.md)
- [fern/pages/cpp_api/cpp-api-cluster-agglomerative.md](fern/pages/cpp_api/cpp-api-cluster-agglomerative.md)
- [fern/pages/cpp_api/cpp-api-cluster-gmm.md](fern/pages/cpp_api/cpp-api-cluster-gmm.md)
- [fern/pages/cpp_api/cpp-api-cluster-kmeans.md](fern/pages/cpp_api/cpp-api-cluster-kmeans.md)
- [fern/pages/cpp_api/cpp-api-distance-distance.md](fern/pages/cpp_api/cpp-api-distance-distance.md)
- [fern/pages/cpp_api/cpp-api-neighbors-cagra.md](fern/pages/cpp_api/cpp-api-neighbors-cagra.md)
- [fern/pages/cpp_api/cpp-api-neighbors-common.md](fern/pages/cpp_api/cpp-api-neighbors-common.md)
- [fern/pages/cpp_api/cpp-api-neighbors-hnsw.md](fern/pages/cpp_api/cpp-api-neighbors-hnsw.md)
- [fern/pages/cpp_api/cpp-api-neighbors-ivf-pq.md](fern/pages/cpp_api/cpp-api-neighbors-ivf-pq.md)
- [fern/pages/cpp_api/cpp-api-preprocessing-quantize-pq.md](fern/pages/cpp_api/cpp-api-preprocessing-quantize-pq.md)
- [fern/pages/cpp_api/index.md](fern/pages/cpp_api/index.md)
- [fern/pages/installation/go.md](fern/pages/installation/go.md)
- [fern/pages/installation/rust.md](fern/pages/installation/rust.md)
- [fern/pages/java_api/index.md](fern/pages/java_api/index.md)
- [fern/pages/lucene_api/index.md](fern/pages/lucene_api/index.md)
- [fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-cuvs2510gpusearchcodec.md](fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-cuvs2510gpusearchcodec.md)
- [fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-lucene101acceleratedhnswcodec.md](fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-lucene101acceleratedhnswcodec.md)
- [fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-luceneacceleratedhnswscalarquantizedcodec.md](fern/pages/lucene_api/lucene-api-com-nvidia-cuvs-lucene-luceneacceleratedhnswscalarquantizedcodec.md)
- [fern/pages/neighbors/vamana.md](fern/pages/neighbors/vamana.md)
- [fern/pages/python_api/python-api-neighbors-hnsw.md](fern/pages/python_api/python-api-neighbors-hnsw.md)
- [fern/scripts/generate_api_reference.py](fern/scripts/generate_api_reference.py)
- [java/cuvs-java/src/main/java/com/nvidia/cuvs/VamanaIndex.java](java/cuvs-java/src/main/java/com/nvidia/cuvs/VamanaIndex.java)
- [java/cuvs-java/src/main/java/com/nvidia/cuvs/VamanaIndexParams.java](java/cuvs-java/src/main/java/com/nvidia/cuvs/VamanaIndexParams.java)
- [java/docker-build/Dockerfile](java/docker-build/Dockerfile)
- [java/docker-build/README.md](java/docker-build/README.md)

</details>



## Purpose and Scope
This page describes the cuVS documentation site configuration and the documentation-generation inputs visible in the provided repository files. Fern’s site configuration defines publishing, theme, redirects, and navigation; the API-reference generator reads language source files to produce Fern pages. The provided files do not show a Doxygen build configuration or a documentation CI script, so those implementation details cannot be confirmed here. [fern/docs.yml:1-80]() [fern/scripts/generate_api_reference.py:5-10]()

Sources: `fern/docs.yml`, `fern/scripts/generate_api_reference.py`

---

## 1. Documentation Site Configuration & Navigation (`docs.yml`)
Fern configuration is defined in `fern/docs.yml`. It sets the site title, NVIDIA global theme, publication instance and custom domain, and enables `multi-source`. It also configures a custom footer, logos, favicon, page layout, and a broken-link check that treats broken links as errors. [fern/docs.yml:3-16]() [fern/docs.yml:27-29]() [fern/docs.yml:51-70]()

Navigation is declared as a hierarchy of pages and sections. The visible portion includes Installation guides for C, C++, Python, Java, Go, and Rust; Getting Started content; and a User Guide with API, clustering, indexing, and preprocessing sections. Some pages are marked hidden, and selected C++ page navigation uses an explicit slug. [fern/docs.yml:78-185]()

Redirect rules map several previous guide paths to current locations, including compatibility, integration patterns, advanced topics, JIT compilation, ABI stability, and link-time optimization. [fern/docs.yml:30-50]()

### Navigation and configuration flow
**Diagram: Fern configuration mapped to site entities**

```mermaid
flowchart TD
  docsYml["fern/docs.yml"] --> fernTheme["global-theme: nvidia"]
  docsYml --> publish["instances: URL and custom-domain"]
  docsYml --> redirects["redirects"]
  docsYml --> navigation["navigation"]
  navigation --> install["Installation: pages/build.md"]
  navigation --> gettingStarted["Getting Started: pages/getting_started.md"]
  navigation --> userGuide["User Guide: pages/user_guide.md"]
  userGuide --> apiGuide["API Guide: pages/api_guide.md"]
  apiGuide --> clusterGuide["Clustering Guide: pages/cluster/index.md"]
  apiGuide --> indexingGuide["Indexing Guide: pages/neighbors/neighbors.md"]
```

Sources: `fern/docs.yml`

Sources: `fern/docs.yml:3-16` `fern/docs.yml:30-50` `fern/docs.yml:78-185`

---

## 2. Per-Language API Reference Architecture
The API-reference generator describes itself as reading source files directly rather than importing `cuvs` or compiling native code. Its declared inputs include C and C++ headers, Python sources, Rust sources, Go sources, Java sources, and cuvs-lucene Java sources. The visible source-directory constants point to `c/include`, `cpp/include`, `python/cuvs/cuvs`, `rust/cuvs/src`, `go`, Java main and Java 22 source directories, and cuvs-lucene main and version-specific source directories. [fern/scripts/generate_api_reference.py:5-10]() [fern/scripts/generate_api_reference.py:25-40]()

The generator declares API navigation groups for C, C++, Python, Java, Lucene, Rust, and Go, with corresponding reference directories such as `c_api`, `cpp_api`, and `lucene_api`. This establishes the language-level organization; the supplied excerpt does not include the generator’s complete parsing or page-writing implementation. [fern/scripts/generate_api_reference.py:41-85]() [fern/scripts/generate_api_reference.py:98-106]()

Generated pages expose API entities in Fern-friendly Markdown. For example, a C++ CAGRA page identifies its source header and documents entities such as `neighbors::cagra::search_algo` and `index_params::graph_build_heuristic`. A Lucene API index groups generated pages into common types and codecs/formats and explains the source trees used for those pages. [fern/pages/cpp_api/cpp-api-neighbors-cagra.md:1-23]() [fern/pages/cpp_api/cpp-api-neighbors-cagra.md:103-129]() [fern/pages/lucene_api/index.md:1-5]() [fern/pages/lucene_api/index.md:7-32]()

### Source-to-reference flow
**Diagram: API source directories mapped to generator entities and Fern page groups**

```mermaid
flowchart LR
  nativeHeaders["c/include and cpp/include"] --> generator["generate_api_reference.py"]
  pythonSources["python/cuvs/cuvs"] --> generator
  rustSources["rust/cuvs/src"] --> generator
  goSources["go"] --> generator
  javaSources["java/cuvs-java/src/main/java and java22"] --> generator
  luceneSources["java/cuvs-lucene/src/main/java and lucene version sources"] --> generator
  generator --> cApi["c_api"]
  generator --> cppApi["cpp_api"]
  generator --> pythonApi["python_api"]
  generator --> javaApi["java_api"]
  generator --> luceneApi["lucene_api"]
  generator --> rustApi["rust_api"]
  generator --> goApi["go_api"]
```

Sources: `fern/scripts/generate_api_reference.py`

### Example API entity mapping
**Diagram: Natural-language API reference concepts mapped to code entities**

```mermaid
flowchart TD
  cplusplusReference["C++ API reference"] --> cagraPage["cpp-api-neighbors-cagra.md"]
  cagraPage --> cagraSearch["neighbors::cagra::search_algo"]
  cagraPage --> buildHeuristic["index_params::graph_build_heuristic"]
  kmeansReference["K-Means reference"] --> kmeansPage["cpp-api-cluster-kmeans.md"]
  kmeansPage --> paramsType["cluster::kmeans::params"]
  kmeansPage --> assignmentParams["cluster::kmeans::ann_assignment_params"]
```

Sources: `fern/pages/cpp_api/cpp-api-neighbors-cagra.md`, `fern/pages/cpp_api/cpp-api-cluster-kmeans.md`

### Language groups and Lucene API pages
The generator’s declared navigation groups include a separate Lucene API section as well as C, C++, Python, Java, Rust, and Go. [fern/scripts/generate_api_reference.py:41-85]()

The Lucene API index says its pages are generated from `java/cuvs-lucene/src/main` and version-specific `lucene-*/src/since` sources. It groups the listed API pages into “Common” and “Codecs and Formats”; examples include `GPUIndex`, `CuVS2510GPUVectorsReader`, and `GPUKnnFloatVectorQuery`. [fern/pages/lucene_api/index.md:1-5]() [fern/pages/lucene_api/index.md:7-32]()

Sources: `fern/scripts/generate_api_reference.py`, `fern/pages/lucene_api/index.md`

---

## 3. Doxygen Integration & C/C++ Documentation
The provided files establish that the API-reference generator reads original C and C++ headers directly and that generated C++ reference pages identify their source header. The generator also defines patterns for Doxygen-style comments and commands, including `@` and backslash-prefixed command names. [fern/scripts/generate_api_reference.py:5-10]() [fern/scripts/generate_api_reference.py:108-110]()

A generated C++ page illustrates the resulting documentation format: it names the originating header, presents documented types and functions, and includes signatures, descriptions, parameters, and return information. The available files do not show a Doxygen executable invocation, Doxygen configuration file, HTML header customization, or an integration step that imports Doxygen output into Fern. [fern/pages/cpp_api/cpp-api-neighbors-cagra.md:5-23]() [fern/pages/cpp_api/cpp-api-neighbors-cagra.md:103-129]() [fern/scripts/generate_api_reference.py:5-10]()

### Header-to-reference mapping
**Diagram: C++ header entities mapped to a Fern API page**

```mermaid
flowchart LR
  header["cuvs/neighbors/cagra.hpp"] --> generator["fern/scripts/generate_api_reference.py"]
  generator --> page["fern/pages/cpp_api/cpp-api-neighbors-cagra.md"]
  page --> searchEnum["neighbors::cagra::search_algo"]
  page --> heuristic["index_params::graph_build_heuristic"]
```

Sources: `fern/scripts/generate_api_reference.py`, `fern/pages/cpp_api/cpp-api-neighbors-cagra.md`

Sources: `fern/scripts/generate_api_reference.py:5-10` `fern/scripts/generate_api_reference.py:108-110` `fern/pages/cpp_api/cpp-api-neighbors-cagra.md:5-23` `fern/pages/cpp_api/cpp-api-neighbors-cagra.md:103-129`

---

## 4. Custom NVIDIA Theme & Styling
The site selects Fern’s `nvidia` global theme and configures NVIDIA logo assets for light and dark modes, a favicon, a custom footer component, and a logo link. The configuration sets green accent values and light and dark backgrounds. [fern/docs.yml:3-26]()

The layout configuration places search and tabs in the header, sets page, sidebar, and content widths, hides feedback, and selects toolbar page actions and minimal footer navigation. Stylesheets include the NVIDIA main CSS and author, expandable-code, metrics-table, notebook-viewer, and trajectory-viewer styles. The configuration also registers the NVIDIA MDX components directory. [fern/docs.yml:51-70]()

Sources: `fern/docs.yml:3-26` `fern/docs.yml:51-70`

---

## 5. CI/CD Build Pipeline
The supplied files do not include `ci/build_docs.sh` or another documentation CI build script. Consequently, the previous description of a CI job creating a Conda environment and invoking Fern validation or preview deployment cannot be verified from the current file contents.

The repository’s visible installation guide does describe `build.sh` as the common source-build wrapper for CMake and language-specific targets, but that is a cuVS software build workflow, not evidence of the documentation publishing pipeline. [fern/pages/build.md:22-24]()

Sources: `fern/pages/build.md:22-24`

---

# Page: Code Examples & Notebooks

# Code Examples & Notebooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/scripts/run-cmake-format.sh](cpp/scripts/run-cmake-format.sh)
- [cpp/tests/distance/masked_nn.cu](cpp/tests/distance/masked_nn.cu)
- [examples/build.sh](examples/build.sh)
- [examples/cpp/src/brute_force_bitmap.cu](examples/cpp/src/brute_force_bitmap.cu)
- [examples/cpp/src/cagra_persistent_example.cu](examples/cpp/src/cagra_persistent_example.cu)
- [examples/cpp/src/dynamic_batching_example.cu](examples/cpp/src/dynamic_batching_example.cu)
- [examples/cpp/src/ivf_flat_example.cu](examples/cpp/src/ivf_flat_example.cu)
- [examples/cpp/src/ivf_pq_example.cu](examples/cpp/src/ivf_pq_example.cu)

</details>



## Purpose and scope

This page provides a high-level guide to cuVS examples and notebooks. It connects example categories to their source-code entry points and describes the shared C/C++ example build script. For detailed programs and language-specific run instructions, see [C & C++ Examples](#8.1) and [Rust, Go, Java & Notebook Examples](#8.2).

Sources: `examples/build.sh:74-105`, `examples/cpp/src/ivf_flat_example.cu:110-136`

---

## Overview of Examples

The examples illustrate how application code uses cuVS operations such as building and searching an index. The C++ examples shown here use RAFT device resources and device matrices; for algorithm walkthroughs and other example categories, see [C & C++ Examples](#8.1). Rust, Go, Java, and notebook examples are covered in [Rust, Go, Java & Notebook Examples](#8.2).

Sources: `examples/cpp/src/ivf_flat_example.cu:110-136`

### Language-specific examples

| Category | Where to go |
|---|---|
| C and C++ | [C & C++ Examples](#8.1) |
| Rust, Go, and Java | [Rust, Go, Java & Notebook Examples](#8.2) |
| Jupyter notebooks | [Rust, Go, Java & Notebook Examples](#8.2) |

Sources: `examples/build.sh:74-105`

### Jupyter notebooks

Notebook-specific topics and run instructions belong to the child page [Rust, Go, Java & Notebook Examples](#8.2).

Sources: `examples/build.sh:74-105`

---

## C & C++ Examples

The C++ examples include complete index build-and-search flows. For example, `ivf_flat_example.cu` creates a `raft::device_resources` object, builds an IVF-Flat index, and searches it; `ivf_pq_example.cu` demonstrates IVF-PQ search followed by refinement. See [C & C++ Examples](#8.1) for the full set of algorithm examples and the standalone build details.

Sources: `examples/cpp/src/ivf_flat_example.cu:19-53`, `examples/cpp/src/ivf_pq_example.cu:17-73`

### Build and run orientation

`examples/build.sh` configures and builds the `c` and `cpp` example directories with CMake. It defaults the CUDA architecture selection to `NATIVE`, supports `--gpu-arch` or `--allgpuarch`, and allows a `clean` argument to remove the example build directories. Consult [C & C++ Examples](#8.1) for the complete instructions and standalone CPM build details.

Sources: `examples/build.sh:18-58`, `examples/build.sh:60-105`

---

## Rust, Go, Java & Notebook Examples

This child page groups examples outside the C/C++ build flow: Rust, Go, and Java programs, plus Jupyter notebooks. For language-specific prerequisites and instructions for running them, see [Rust, Go, Java & Notebook Examples](#8.2).

Sources: `examples/build.sh:74-105`

---

## Mapping Concepts to Code

The diagrams below connect common example concepts to code entities visible in the supplied C++ sources.

### Example operations and resources

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Build an IVF-Flat index"]
        B["Search for nearest neighbors"]
        C["Provide GPU resources"]
    end

    subgraph "Code Entity Space"
        D["ivf_flat::build"]
        E["ivf_flat::search"]
        F["raft::device_resources"]
        G["ivf_flat_build_search_simple"]
    end

    A --> G
    B --> G
    G --> D
    G --> E
    C --> F
```

Sources: `examples/cpp/src/ivf_flat_example.cu:19-53`, `examples/cpp/src/ivf_flat_example.cu:110-130`

### Build script flow

```mermaid
graph LR
    subgraph "Natural Language Space"
        A["Choose CUDA architecture"]
        B["Configure each example"]
        C["Build example targets"]
    end

    subgraph "Code Entity Space"
        D["gpuArch"]
        E["build_example"]
        F["cmake -S"]
        G["cmake --build"]
        H["build_example c"]
        I["build_example cpp"]
    end

    A --> D
    B --> E
    E --> F
    C --> G
    E --> H
    E --> I
```

Sources: `examples/build.sh:24-58`, `examples/build.sh:88-105`

---

# Page: C & C++ Examples

# C & C++ Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/cmake/thirdparty/get_cuvs.cmake](cpp/cmake/thirdparty/get_cuvs.cmake)
- [cpp/cmake/thirdparty/get_raft.cmake](cpp/cmake/thirdparty/get_raft.cmake)
- [cpp/scripts/run-cmake-format.sh](cpp/scripts/run-cmake-format.sh)
- [cpp/tests/distance/masked_nn.cu](cpp/tests/distance/masked_nn.cu)
- [examples/.clang-format](examples/.clang-format)
- [examples/.clang-tidy](examples/.clang-tidy)
- [examples/.clangd](examples/.clangd)
- [examples/README.md](examples/README.md)
- [examples/build.sh](examples/build.sh)
- [examples/c/src/L2_c_example.c](examples/c/src/L2_c_example.c)
- [examples/c/src/cagra_c_example.c](examples/c/src/cagra_c_example.c)
- [examples/c/src/common.h](examples/c/src/common.h)
- [examples/c/src/ivf_flat_c_example.c](examples/c/src/ivf_flat_c_example.c)
- [examples/c/src/ivf_pq_c_example.c](examples/c/src/ivf_pq_c_example.c)
- [examples/cmake/thirdparty/get_cuvs.cmake](examples/cmake/thirdparty/get_cuvs.cmake)
- [examples/cpp/src/balanced_kmeans_example.cu](examples/cpp/src/balanced_kmeans_example.cu)
- [examples/cpp/src/brute_force_bitmap.cu](examples/cpp/src/brute_force_bitmap.cu)
- [examples/cpp/src/cagra_persistent_example.cu](examples/cpp/src/cagra_persistent_example.cu)
- [examples/cpp/src/common.cuh](examples/cpp/src/common.cuh)
- [examples/cpp/src/dynamic_batching_example.cu](examples/cpp/src/dynamic_batching_example.cu)
- [examples/cpp/src/ivf_flat_example.cu](examples/cpp/src/ivf_flat_example.cu)
- [examples/cpp/src/ivf_pq_example.cu](examples/cpp/src/ivf_pq_example.cu)

</details>



## Purpose and scope

The `examples` tree contains standalone C and C++ programs that demonstrate building and using cuVS APIs. This page covers the example build workflow and the implementation patterns visible in the CAGRA persistent-search, IVF-Flat, and IVF-PQ examples, as well as the C API equivalents for IVF-Flat and IVF-PQ. The example target list also includes brute-force, ScaNN, Vamana, balanced k-means, and dynamic-batching programs. [examples/build.sh:74-105](), [examples/cpp/CMakeLists.txt:39-53](), [examples/c/src/ivf_flat_c_example.c:12-61](), [examples/c/src/ivf_pq_c_example.c:13-62]()

Sources: [examples/build.sh:74-105](), [examples/cpp/CMakeLists.txt:39-53](), [examples/c/src/ivf_flat_c_example.c:12-61](), [examples/c/src/ivf_pq_c_example.c:13-62]()

---

## CPM-Based Standalone Build Infrastructure

The example CMake projects use CPM to locate or fetch cuVS. `examples/cmake/thirdparty/get_cuvs.cmake` configures the `cuvs::cuvs` target and selects the `c_api` component when the C library is enabled. Its CPM configuration points at the `cpp` source subdirectory, disables tests, and passes the example’s C-library and NVTX options. [examples/cmake/thirdparty/get_cuvs.cmake:12-38]()

The build script uses the repository’s `cpp/build` directory as the default `cuvs_ROOT`; alternatively, it can pass a local cuVS checkout through `CPM_cuvs_SOURCE`. The corresponding CMake configuration accepts the source override through CPM. [examples/build.sh:74-83](), [examples/cmake/thirdparty/get_cuvs.cmake:41-49]()

### Build Script and CMake Targets

`examples/build.sh` configures and builds the `c` and `cpp` example projects. It defaults to a Release build, uses `nproc` for parallelism unless `PARALLEL_LEVEL` is set, enables NVTX for the examples, and selects CUDA architectures through `--gpu-arch` or `--allgpuarch`; the default is `NATIVE`. The script rejects simultaneous use of `--gpu-arch` and `--allgpuarch`, and rejects multiple `--gpu-arch` options. Passing `clean` removes the C and C++ build directories. [examples/build.sh:8-22](), [examples/build.sh:24-72](), [examples/build.sh:88-105]()

The C++ target list includes examples for CAGRA, persistent CAGRA search, dynamic batching, IVF-Flat, IVF-PQ, balanced k-means, brute force, Vamana, and ScaNN. The C project includes C API examples; its CMake configuration is the source for the precise target names and linkage details. [examples/cpp/CMakeLists.txt:39-53](), [examples/c/CMakeLists.txt:34-62]()

| Build concern | Implementation |
|---|---|
| Example directories | `build_example c` and `build_example cpp` [examples/build.sh:88-105]() |
| cuVS dependency | CPM `rapids_cpm_find(cuvs ...)`, target `cuvs::cuvs` [examples/cmake/thirdparty/get_cuvs.cmake:22-38]() |
| Local cuVS source | `CPM_cuvs_SOURCE` override or `cuvs_ROOT` [examples/cmake/thirdparty/get_cuvs.cmake:41-49](), [examples/build.sh:77-83]() |
| GPU architecture | `--gpu-arch=...`, `--allgpuarch`, or default `NATIVE` [examples/build.sh:24-72]() |
| Build parallelism | `PARALLEL_LEVEL`, defaulting to `nproc` [examples/build.sh:60-61](), [examples/build.sh:88-102]() |

Sources: [examples/build.sh:8-22](), [examples/build.sh:24-105](), [examples/cmake/thirdparty/get_cuvs.cmake:12-49](), [examples/cpp/CMakeLists.txt:39-53](), [examples/c/CMakeLists.txt:34-62]()

---

## Core Algorithm & Advanced Serving Examples

### CAGRA and Advanced Graph Variants

The C++ target list includes a basic CAGRA example and a persistent CAGRA example. In `cagra_persistent_example.cu`, `cagra_build_search_variants` creates a padded dataset view, builds a CAGRA index with `cagra::build`, and passes the index through `cagra::update_dataset`. It sets `itopk_size` to 512 for search and creates a second parameter object with `persistent = true`, `algo = cagra::search_algo::SINGLE_CTA`, and `persistent_device_usage = 0.95`. [examples/cpp/CMakeLists.txt:39-53](), [examples/cpp/src/cagra_persistent_example.cu:44-95]()

The example defines a shared `search_batch` lambda that calls `cagra::search` and optionally synchronizes the RAFT stream. Its comments distinguish the standard stream-based launch from persistent search, which blocks until results are available and does not use the CUDA stream in the same way. The file also begins an asynchronous small-batch search path; details beyond the displayed excerpt are not described here. [examples/cpp/src/cagra_persistent_example.cu:103-146]()

The C++ target list additionally names CAGRA filter, Bloom-filter, and HNSW/ACE-related examples. Their implementation details are not shown in the supplied source excerpt. [examples/cpp/CMakeLists.txt:39-53]()

Sources: [examples/cpp/CMakeLists.txt:39-53](), [examples/cpp/src/cagra_persistent_example.cu:44-146]()

### Inverted File Variants (IVF-Flat & IVF-PQ)

The IVF-Flat C++ example presents two workflows. `ivf_flat_build_search_simple` builds an index with 1,024 lists, a 0.1 k-means training-set fraction, and `L2Expanded`; it searches with `n_probes = 50` and synchronizes before printing results. [examples/cpp/src/ivf_flat_example.cu:19-54]()

`ivf_flat_build_extend_search` creates dataset indices, samples a training set, builds an index with 100 lists and `add_data_on_build = false`, then populates the index with `ivf_flat::extend`. It searches with `n_probes = 10`, synchronizes the stream, and prints the results. The example’s `main` creates the device resource and a 1 GiB RMM pool, generates a 10,000-row, 3-dimensional dataset and 10 queries, and invokes both workflows. [examples/cpp/src/ivf_flat_example.cu:56-108](), [examples/cpp/src/ivf_flat_example.cu:110-136]()

The IVF-PQ C++ example configures 1,024 lists, a 0.1 training-set fraction, `L2Expanded`, 8-bit PQ codes, and `pq_dim = 2`. It searches with 50 probes and uses 16-bit internal-distance and lookup-table types, then calls `cuvs::neighbors::refine` with the original dataset and queries to rerank the initial candidates. [examples/cpp/src/ivf_pq_example.cu:17-74]()

The C examples follow the same broad build/search pattern through C API handles and DLPack tensors. The C IVF-Flat example creates index and search parameters, builds with `cuvsIvfFlatBuild`, and searches through `cuvsIvfFlatSearch`; its second workflow builds from a training tensor with `add_data_on_build = false` and adds vectors with `cuvsIvfFlatExtend`. [examples/c/src/ivf_flat_c_example.c:12-61](), [examples/c/src/ivf_flat_c_example.c:86-155]()

The C IVF-PQ example configures the index and search parameters, calls `cuvsIvfPqBuild` and `cuvsIvfPqSearch`, then uses `cuvsRefine` with the original dataset and query tensors. [examples/c/src/ivf_pq_c_example.c:13-62](), [examples/c/src/ivf_pq_c_example.c:77-103]()

Sources: [examples/cpp/src/ivf_flat_example.cu:19-136](), [examples/cpp/src/ivf_pq_example.cu:17-97](), [examples/c/src/ivf_flat_c_example.c:12-61](), [examples/c/src/ivf_flat_c_example.c:86-155](), [examples/c/src/ivf_pq_c_example.c:13-103]()

### Brute Force & Balanced K-Means

The C++ target list includes a brute-force bitmap example and a balanced k-means example. The supplied file listing identifies `brute_force_bitmap.cu` and `balanced_kmeans_example.cu`, but does not include their contents; therefore, their internal API calls and execution flows are not specified here. [examples/cpp/CMakeLists.txt:39-53]()

Sources: [examples/cpp/CMakeLists.txt:39-53]()

### Dynamic Batching, ScaNN, and Vamana

The C++ target list includes dynamic batching, ScaNN, and Vamana examples. Their source filenames are identified in the provided file list, but their implementations are not shown in the supplied excerpts. The target list establishes their presence as buildable examples; it does not support further claims about their runtime behavior. [examples/cpp/CMakeLists.txt:39-53]()

Sources: [examples/cpp/CMakeLists.txt:39-53]()

### Persistent CAGRA Search

The persistent-search example separates index construction from search-parameter selection. After building and updating the CAGRA index, it prepares regular and persistent search parameter sets; both use the same index and search interface. [examples/cpp/src/cagra_persistent_example.cu:69-95]()

For the regular batch path, `search_batch` calls `cagra::search` and optionally invokes `raft::resource::sync_stream`. The comments explain that synchronization is needed for a fair timing comparison with standard asynchronous work, while persistent search blocks until results are available. [examples/cpp/src/cagra_persistent_example.cu:96-117]()

**Diagram: CAGRA persistent-search code path**

```mermaid
flowchart LR
    A["dataset"] --> B["make_device_padded_dataset_view"]
    B --> C["cagra::build"]
    C --> D["cagra::update_dataset"]
    D --> E["cagra::index"]
    E --> F["cagra::search"]
    G["cagra::search_params"] --> F
    H["search_params_persistent.persistent = true"] --> I["search_params_persistent.algo = SINGLE_CTA"]
    I --> F
    F --> J["neighbors"]
    F --> K["distances"]
    L["needs_sync"] --> M["raft::resource::sync_stream"]
```

Sources: [examples/cpp/src/cagra_persistent_example.cu:69-117]()

Sources: [examples/cpp/src/cagra_persistent_example.cu:69-117]()

---

## Data Flow and Implementation Patterns

### Resource and Memory Management

The C++ IVF examples take `raft::device_resources const&` and device matrix views as inputs, allocate device matrices with `raft::make_device_matrix`, and pass views into cuVS APIs. The IVF-Flat and IVF-PQ `main` functions set an RMM pool memory resource before allocating their sample data. [examples/cpp/src/ivf_flat_example.cu:19-21](), [examples/cpp/src/ivf_flat_example.cu:110-125](), [examples/cpp/src/ivf_pq_example.cu:17-19](), [examples/cpp/src/ivf_pq_example.cu:76-91]()

The C examples use `cuvsResources_t`, opaque index and parameter handles, and `DLManagedTensor` descriptors. In the shown IVF-PQ `main`, host arrays are copied into RMM allocations and represented as DLPack tensors before the build/search function is called. [examples/c/src/ivf_pq_c_example.c:139-171]()

The shared C++ helper `generate_dataset` fills the dataset with RAFT-generated blobs and fills query storage with uniform random values. `print_results` copies neighbor indices and distances to host matrices on the RAFT stream, synchronizes, and prints a sample of the results. [examples/cpp/src/common.cuh:23-36](), [examples/cpp/src/common.cuh:38-63]()

The C helper `float_tensor_initialize` and `int_tensor_initialize` set DLPack data pointers, CUDA device type, dimensions, dtype, and shape. `CHECK_CUVS` and `CHECK_CUDA` report errors and exit when an API call fails. [examples/c/src/common.h:14-36](), [examples/c/src/common.h:38-76]()

Sources: [examples/cpp/src/common.cuh:23-63](), [examples/cpp/src/ivf_flat_example.cu:19-21](), [examples/cpp/src/ivf_flat_example.cu:110-125](), [examples/cpp/src/ivf_pq_example.cu:76-91](), [examples/c/src/common.h:14-76](), [examples/c/src/ivf_pq_c_example.c:139-171]()

### Code Entity Association

This mapping connects the C++ and C API names used in the IVF-Flat examples to the resource, tensor, index, and search-parameter concepts they represent. [examples/cpp/src/ivf_flat_example.cu:19-48](), [examples/c/src/ivf_flat_c_example.c:12-61]()

**Diagram: IVF-Flat concepts mapped to code entities**

```mermaid
flowchart LR
    subgraph "NaturalLanguageSpace"
        N1["Device resource"]
        N2["Input matrix"]
        N3["IVF-Flat index"]
        N4["Search parameters"]
        N5["Neighbor and distance outputs"]
    end
    subgraph "CppCodeEntitySpace"
        C1["raft::device_resources"]
        C2["raft::device_matrix_view"]
        C3["ivf_flat::build"]
        C4["ivf_flat::search_params"]
        C5["neighbors.view() and distances.view()"]
    end
    subgraph "CCodeEntitySpace"
        D1["cuvsResources_t"]
        D2["DLManagedTensor"]
        D3["cuvsIvfFlatIndex_t"]
        D4["cuvsIvfFlatSearchParams_t"]
        D5["neighbors_tensor and distances_tensor"]
    end
    N1 --> C1
    N1 --> D1
    N2 --> C2
    N2 --> D2
    N3 --> C3
    N3 --> D3
    N4 --> C4
    N4 --> D4
    N5 --> C5
    N5 --> D5
```

Sources: [examples/cpp/src/ivf_flat_example.cu:19-48](), [examples/c/src/ivf_flat_c_example.c:12-61]()

### Execution Pipeline Data Flow

The IVF-Flat C++ example builds an index, allocates output matrices, searches, synchronizes the RAFT stream, and prints results. The C example instead passes DLPack input and output tensors through the C API and copies the output allocations to host memory for printing. [examples/cpp/src/ivf_flat_example.cu:30-54](), [examples/c/src/ivf_flat_c_example.c:24-73]()

**Diagram: IVF-Flat build and search paths**

```mermaid
sequenceDiagram
    participant Cpp as "ivf_flat_build_search_simple"
    participant CApi as "ivf_flat_build_search_simple C"
    participant Build as "ivf_flat::build or cuvsIvfFlatBuild"
    participant Search as "ivf_flat::search or cuvsIvfFlatSearch"
    participant Output as "neighbors and distances"

    Cpp->>Build: "build(dev_resources, index_params, dataset)"
    Build-->>Cpp: "index"
    Cpp->>Search: "search(dev_resources, search_params, index, queries, outputs)"
    Search-->>Output: "device result matrices"
    Cpp->>Cpp: "raft::resource::sync_stream"
    Cpp->>Cpp: "print_results"

    CApi->>Build: "cuvsIvfFlatBuild(*res, index_params, dataset_tensor, index)"
    Build-->>CApi: "cuvsIvfFlatIndex_t"
    CApi->>Search: "cuvsIvfFlatSearch(*res, search_params, index, queries_tensor, outputs, filter)"
    Search-->>Output: "DLManagedTensor outputs"
    CApi->>CApi: "cudaMemcpy and print_results"
```

Sources: [examples/cpp/src/ivf_flat_example.cu:30-54](), [examples/c/src/ivf_flat_c_example.c:24-73]()

### Asynchronous Work and Synchronization

The C++ IVF-Flat example explicitly synchronizes after `ivf_flat::search` before accessing results. The shared `print_results` helper also synchronizes after copying device results to host memory. These synchronization points ensure the example reads completed output. [examples/cpp/src/ivf_flat_example.cu:46-53](), [examples/cpp/src/common.cuh:48-56]()

The C IVF-Flat example copies the device output allocations to host arrays before printing. The C IVF-PQ example follows the same output-copy pattern for the initial results and for refined results. [examples/c/src/ivf_flat_c_example.c:63-73](), [examples/c/src/ivf_pq_c_example.c:64-75](), [examples/c/src/ivf_pq_c_example.c:105-120]()

Sources: [examples/cpp/src/ivf_flat_example.cu:46-53](), [examples/cpp/src/common.cuh:48-56](), [examples/c/src/ivf_flat_c_example.c:63-73](), [examples/c/src/ivf_pq_c_example.c:64-75](), [examples/c/src/ivf_pq_c_example.c:105-120]()

---

## Example Program Summary

| Algorithm / feature | Example or target | Demonstrated API or role |
|---|---|---|
| CAGRA persistent search | `cagra_persistent_example.cu` | `cagra::build`, `cagra::update_dataset`, `cagra::search`, and persistent search parameters [examples/cpp/src/cagra_persistent_example.cu:69-117]() |
| IVF-Flat, C++ | `ivf_flat_example.cu` | `ivf_flat::build`, `ivf_flat::extend`, and `ivf_flat::search` [examples/cpp/src/ivf_flat_example.cu:19-108]() |
| IVF-Flat, C | `ivf_flat_c_example.c` | `cuvsIvfFlatBuild`, `cuvsIvfFlatExtend`, and `cuvsIvfFlatSearch` [examples/c/src/ivf_flat_c_example.c:24-61](), [examples/c/src/ivf_flat_c_example.c:110-155]() |
| IVF-PQ, C++ | `ivf_pq_example.cu` | `ivf_pq::build`, `ivf_pq::search`, and `cuvs::neighbors::refine` [examples/cpp/src/ivf_pq_example.cu:23-74]() |
| IVF-PQ, C | `ivf_pq_c_example.c` | `cuvsIvfPqBuild`, `cuvsIvfPqSearch`, and `cuvsRefine` [examples/c/src/ivf_pq_c_example.c:17-62](), [examples/c/src/ivf_pq_c_example.c:77-103]() |
| Brute force | C++ target list includes a brute-force example [examples/cpp/CMakeLists.txt:39-53]() | Implementation details are not shown in the supplied source excerpt. |
| Balanced k-means | C++ target list includes a balanced k-means example [examples/cpp/CMakeLists.txt:39-53]() | Implementation details are not shown in the supplied source excerpt. |
| Dynamic batching | C++ target list includes a dynamic-batching example [examples/cpp/CMakeLists.txt:39-53]() | Implementation details are not shown in the supplied source excerpt. |
| ScaNN | C++ target list includes a ScaNN example [examples/cpp/CMakeLists.txt:39-53]() | Implementation details are not shown in the supplied source excerpt. |
| Vamana | C++ target list includes a Vamana example [examples/cpp/CMakeLists.txt:39-53]() | Implementation details are not shown in the supplied source excerpt. |

Sources: [examples/cpp/CMakeLists.txt:39-53](), [examples/cpp/src/cagra_persistent_example.cu:69-117](), [examples/cpp/src/ivf_flat_example.cu:19-108](), [examples/cpp/src/ivf_pq_example.cu:23-74](), [examples/c/src/ivf_flat_c_example.c:24-61](), [examples/c/src/ivf_flat_c_example.c:110-155](), [examples/c/src/ivf_pq_c_example.c:17-62](), [examples/c/src/ivf_pq_c_example.c:77-103]()

---

# Page: Rust, Go, Java & Notebook Examples

# Rust, Go, Java & Notebook Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/src/neighbors/cagra_optimize.cu](cpp/src/neighbors/cagra_optimize.cu)
- [cpp/tests/neighbors/ann_cagra/test_optimize_uint32_t.cu](cpp/tests/neighbors/ann_cagra/test_optimize_uint32_t.cu)
- [examples/go/README.md](examples/go/README.md)
- [notebooks/VectorSearch_QuestionRetrieval.ipynb](notebooks/VectorSearch_QuestionRetrieval.ipynb)
- [notebooks/ivf_flat_example.ipynb](notebooks/ivf_flat_example.ipynb)
- [notebooks/tutorial_ivf_pq.ipynb](notebooks/tutorial_ivf_pq.ipynb)
- [rust/cuvs-sys/build.rs](rust/cuvs-sys/build.rs)
- [rust/cuvs-sys/cuvs_c_wrapper.h](rust/cuvs-sys/cuvs_c_wrapper.h)
- [rust/cuvs/Cargo.toml](rust/cuvs/Cargo.toml)
- [rust/cuvs/examples/cagra.rs](rust/cuvs/examples/cagra.rs)
- [rust/cuvs/src/cluster/kmeans/mod.rs](rust/cuvs/src/cluster/kmeans/mod.rs)
- [rust/cuvs/src/cluster/kmeans/params.rs](rust/cuvs/src/cluster/kmeans/params.rs)
- [rust/cuvs/src/cluster/mod.rs](rust/cuvs/src/cluster/mod.rs)
- [rust/cuvs/src/distance/mod.rs](rust/cuvs/src/distance/mod.rs)
- [rust/cuvs/src/dlpack.rs](rust/cuvs/src/dlpack.rs)
- [rust/cuvs/src/error.rs](rust/cuvs/src/error.rs)
- [rust/cuvs/src/lib.rs](rust/cuvs/src/lib.rs)
- [rust/cuvs/src/resources.rs](rust/cuvs/src/resources.rs)

</details>



## Purpose and scope

This page describes the Rust and Go example entry points and the supplied Jupyter notebooks, including their data flow and how to run the Go module and notebooks. The available file contents do not include Java example sources or the Rust example source itself, so Java run instructions and Rust example-specific build steps cannot be verified here. [examples/go/README.md:1-47](), [rust/cuvs/src/lib.rs:6-33](), [rust/cuvs/src/dlpack.rs:22-26](), [notebooks/VectorSearch_QuestionRetrieval.ipynb:8-15](), [notebooks/ivf_flat_example.ipynb:8-20]()

Sources: [examples/go/README.md:1-47](), [rust/cuvs/src/lib.rs:6-33](), [rust/cuvs/src/dlpack.rs:22-26](), [notebooks/VectorSearch_QuestionRetrieval.ipynb:8-15](), [notebooks/ivf_flat_example.ipynb:8-20]()

## Rust Example

The Rust crate exposes modules for clustering, distance operations, DLPack interoperability, neighbors, and resource management. The `cagra.rs` example is identified by the DLPack module documentation as a runnable adapter using the raw CUDA runtime; its implementation is not included in the supplied file contents, so this section describes the shared API mechanisms rather than asserting details of that example’s code. [rust/cuvs/src/lib.rs:6-27](), [rust/cuvs/src/dlpack.rs:22-26]()

### Implementation Details

`Resources::new` creates a cuVS resource handle bound to the current CUDA device. The handle provides shared state such as CUDA streams and other resources, and is destroyed through `Drop`. [rust/cuvs/src/resources.rs:28-42](), [rust/cuvs/src/resources.rs:111-117]()

Tensor data is passed to the C library through borrowed DLPack views. Implementations of `AsDlTensor` provide read-only inputs; `AsDlTensorMut` provides writable outputs. The views do not own storage, and their lifetimes are tied to the Rust borrow. Algorithms that require GPU inputs expect device-resident buffers. [rust/cuvs/src/dlpack.rs:6-26](), [rust/cuvs/src/dlpack.rs:89-100]()

The distance module illustrates the common FFI pattern: convert inputs to DLPack views, pass the resource handle and tensor metadata to the C API, then convert the returned status into a Rust error. `DistanceType` maps Rust metric variants to the C enum, and `pairwise_distance` uses `check_cuvs` to report failures. [rust/cuvs/src/distance/mod.rs:19-67](), [rust/cuvs/src/distance/mod.rs:80-108](), [rust/cuvs/src/distance/mod.rs:152-185](), [rust/cuvs/src/error.rs:21-43]()

Sources: [rust/cuvs/src/lib.rs:6-27](), [rust/cuvs/src/dlpack.rs:6-26](), [rust/cuvs/src/dlpack.rs:89-100](), [rust/cuvs/src/resources.rs:28-42](), [rust/cuvs/src/resources.rs:111-117](), [rust/cuvs/src/distance/mod.rs:19-67](), [rust/cuvs/src/distance/mod.rs:152-185](), [rust/cuvs/src/error.rs:21-43]()

### Running the Rust Example

The available content identifies `rust/cuvs/examples/cagra.rs` as a complete runnable adapter, but does not provide that file or a Rust-specific environment setup and invocation. The crate manifest declares `cuvs` and `cuvs-sys` dependencies and a `doc-only` feature; the `doc-only` feature is intended for documentation builds and is forwarded to `cuvs-sys`. [rust/cuvs/src/dlpack.rs:22-26](), [rust/cuvs/Cargo.toml:11-19](), [rust/cuvs/Cargo.toml:26-27]()

The sys crate build script locates cuVS unless `doc-only` is enabled. When binding generation is enabled, it uses bindgen on `cuvs_c_wrapper.h` and writes generated bindings into Cargo’s output directory. A normal executable run therefore requires the native cuVS C library to be discoverable by the build. [rust/cuvs-sys/build.rs:8-38](), [rust/cuvs-sys/build.rs:49-68](), [rust/cuvs-sys/cuvs_c_wrapper.h:6-8]()

Sources: [rust/cuvs/src/dlpack.rs:22-26](), [rust/cuvs/Cargo.toml:11-19](), [rust/cuvs/Cargo.toml:26-27](), [rust/cuvs-sys/build.rs:8-38](), [rust/cuvs-sys/build.rs:49-68](), [rust/cuvs-sys/cuvs_c_wrapper.h:6-8]()

### Rust Data Flow: Rust Types to cuVS C API

**Rust-to-C API tensor and resource flow**

```mermaid
flowchart LR
    A["Rust input buffer"] --> B["AsDlTensor"]
    B --> C["DLTensorView"]
    D["Rust output buffer"] --> E["AsDlTensorMut"]
    E --> F["DLTensorViewMut"]
    G["Resources::new"] --> H["Resources::handle"]
    C --> I["pairwise_distance"]
    F --> I
    H --> I
    I --> J["ffi::cuvsPairwiseDistance"]
    J --> K["check_cuvs"]
    K --> L["Result or LibraryError"]
```

Sources: [rust/cuvs/src/dlpack.rs:89-100](), [rust/cuvs/src/dlpack.rs:163-175](), [rust/cuvs/src/resources.rs:36-42](), [rust/cuvs/src/resources.rs:105-108](), [rust/cuvs/src/distance/mod.rs:159-185](), [rust/cuvs/src/error.rs:21-43]()

## Go Example

The Go bindings are installed as a Go module and require CGO to compile against the native cuVS libraries. The README’s example imports the root `github.com/nvidia/cuvs/go` package and the `github.com/nvidia/cuvs/go/cagra` subpackage; it points to `main.go` for the example implementation. [examples/go/README.md:25-31](), [examples/go/README.md:33-47]()

### Configuration and Build

The documented Conda environment is created from the architecture-specific `go_cuda-134` environment file. Before building, set `CGO_CFLAGS` to the Conda include directory, set `CGO_LDFLAGS` to link the CUDA runtime and cuVS libraries, add the Conda library directory to `LD_LIBRARY_PATH`, and select `clang` as `CC`. [examples/go/README.md:5-13](), [examples/go/README.md:17-23]()

The README gives a versioned `go get` command for installing the module and says to build a project with the usual `go build`. It warns that installation fails if the native C libraries are missing or the CGO environment variables are incorrect. [examples/go/README.md:25-31]()

### Running the Go Example

Create and activate the documented Conda environment, export the CGO and library-path variables described above, then install the Go module at the desired cuVS version and build the project. The README points to `main.go` as the example implementation. [examples/go/README.md:7-13](), [examples/go/README.md:17-31](), [examples/go/README.md:33-47]()

Sources: [examples/go/README.md:5-13](), [examples/go/README.md:17-31](), [examples/go/README.md:33-47]()

### Go-to-cuVS Build Path

**Go module and native library linkage**

```mermaid
flowchart LR
    A["Go application"] --> B["github.com/nvidia/cuvs/go"]
    A --> C["github.com/nvidia/cuvs/go/cagra"]
    B --> D["CGO compilation"]
    C --> D
    E["CGO_CFLAGS"] --> D
    F["CGO_LDFLAGS"] --> D
    G["CONDA_PREFIX/lib"] --> H["LD_LIBRARY_PATH"]
    D --> I["libcuvs"]
    D --> J["libcuvs_c"]
    D --> K["libcudart_static"]
```

Sources: [examples/go/README.md:17-23](), [examples/go/README.md:25-31](), [examples/go/README.md:33-47]()

## Java Example

The supplied file contents do not include Java example sources, build files, or Java module documentation. Consequently, Java example classes, Maven commands, and implementation details cannot be established from the available evidence. The broader repository table of contents identifies Java bindings as a separate topic, but does not provide implementation details for this examples page. [examples/go/README.md:1-47]()

Sources: [examples/go/README.md:1-47]()

## Jupyter Notebook Tutorials

The supplied notebooks demonstrate two end-to-end workflows: semantic retrieval of question-relevant passages using Sentence-Transformers and cuVS IVF-PQ, and ANN benchmark dataset indexing using cuVS IVF-Flat. Both are Python notebooks rather than Rust, Go, or Java examples. [notebooks/VectorSearch_QuestionRetrieval.ipynb:8-15](), [notebooks/ivf_flat_example.ipynb:8-20]()

Sources: [notebooks/VectorSearch_QuestionRetrieval.ipynb:8-15](), [notebooks/ivf_flat_example.ipynb:8-20]()

### Vector Search: Question Retrieval

`VectorSearch_QuestionRetrieval.ipynb` frames the task as retrieving passages from Simple English Wikipedia in response to Google search queries. It loads a Sentence-Transformers bi-encoder, reads passages from a compressed JSONL dataset, and uses precomputed embeddings when the selected model is `nq-distilbert-base-v1`; otherwise it computes corpus embeddings. [notebooks/VectorSearch_QuestionRetrieval.ipynb:8-15](), [notebooks/VectorSearch_QuestionRetrieval.ipynb:51-66](), [notebooks/VectorSearch_QuestionRetrieval.ipynb:75-120]()

For IVF-PQ, the notebook constructs `ivf_pq.IndexParams` with `n_lists=150` and `pq_dim=96`, calls `ivf_pq.build`, then encodes each query and calls `ivf_pq.search` for the requested top-k results. The returned neighbor IDs are used to look up their corresponding passages. [notebooks/VectorSearch_QuestionRetrieval.ipynb:128-159]()

To run the notebook, open it in a Jupyter environment with a GPU and install the listed `sentence_transformers` and `torch` dependencies. The notebook imports `pylibraft` and `cuvs.neighbors.ivf_flat` / `ivf_pq`, checks CUDA availability, and notes a separate PyTorch installation path for Hopper GPUs. [notebooks/VectorSearch_QuestionRetrieval.ipynb:26-42](), [notebooks/VectorSearch_QuestionRetrieval.ipynb:51-66]()

Sources: [notebooks/VectorSearch_QuestionRetrieval.ipynb:8-15](), [notebooks/VectorSearch_QuestionRetrieval.ipynb:26-42](), [notebooks/VectorSearch_QuestionRetrieval.ipynb:51-66](), [notebooks/VectorSearch_QuestionRetrieval.ipynb:75-120](), [notebooks/VectorSearch_QuestionRetrieval.ipynb:128-159]()

### IVF-Flat Tutorial

`ivf_flat_example.ipynb` demonstrates building and searching an IVF-Flat index using an ANN-Benchmarks dataset. It imports CuPy, NumPy, `Resources`, `ivf_flat`, and notebook utilities for dataset loading, timing, and recall calculation. The notebook recommends an RMM pooling allocator to reduce repeated CUDA allocation overhead. [notebooks/ivf_flat_example.ipynb:16-20](), [notebooks/ivf_flat_example.ipynb:23-37](), [notebooks/ivf_flat_example.ipynb:40-62]()

The notebook loads the SIFT-128 Euclidean HDF5 dataset, transfers training data, test queries, ground-truth neighbors, and ground-truth distances to CuPy arrays, then builds an index with `ivf_flat.IndexParams` and `ivf_flat.build`. Its shown build parameters include `n_lists=1024`, the Euclidean metric, a training-set fraction, and 20 k-means iterations. [notebooks/ivf_flat_example.ipynb:88-107](), [notebooks/ivf_flat_example.ipynb:115-129](), [notebooks/ivf_flat_example.ipynb:136-157]()

For search, the notebook creates a reusable `Resources` handle and configures `ivf_flat.SearchParams(n_probes=30)`; `n_probes` controls the number of coarse clusters searched. [notebooks/ivf_flat_example.ipynb:182-201](), [notebooks/ivf_flat_example.ipynb:204-223]()

Run the notebook in Jupyter with cuVS, CuPy, RMM, and its utility module available. The notebook itself downloads the dataset into a temporary work folder using `load_dataset`. [notebooks/ivf_flat_example.ipynb:23-37](), [notebooks/ivf_flat_example.ipynb:88-107]()

Sources: [notebooks/ivf_flat_example.ipynb:16-20](), [notebooks/ivf_flat_example.ipynb:23-37](), [notebooks/ivf_flat_example.ipynb:40-62](), [notebooks/ivf_flat_example.ipynb:88-107](), [notebooks/ivf_flat_example.ipynb:115-157](), [notebooks/ivf_flat_example.ipynb:182-223]()

### Notebook Pipeline: Natural Language to Code Entities

**Question retrieval implementation mapping**

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Q["Google search question"]
        P["Simple English Wikipedia passage"]
    end

    subgraph "Embedding and cuVS Code Entity Space"
        M["SentenceTransformer"]
        QE["question_embedding"]
        CE["corpus_embeddings"]
        IP["ivf_pq.IndexParams"]
        B["ivf_pq.build"]
        IDX["pq_index"]
        SP["ivf_pq.SearchParams"]
        S["ivf_pq.search"]
        HIT["hits"]
    end

    Q --> M
    P --> M
    M --> QE
    M --> CE
    CE --> B
    IP --> B
    B --> IDX
    QE --> S
    IDX --> S
    SP --> S
    S --> HIT
    HIT --> P
```

Sources: [notebooks/VectorSearch_QuestionRetrieval.ipynb:75-120](), [notebooks/VectorSearch_QuestionRetrieval.ipynb:136-159]()

**IVF-Flat benchmark implementation mapping**

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        DS["SIFT-128 dataset"]
        QUERY["test queries"]
    end

    subgraph "Notebook and cuVS Code Entity Space"
        LOAD["load_dataset"]
        CP["cp.asarray"]
        PARAM["ivf_flat.IndexParams"]
        BUILD["ivf_flat.build"]
        INDEX["index"]
        RES["Resources"]
        SEARCHPARAM["ivf_flat.SearchParams"]
        SEARCH["ivf_flat.search"]
        GT["gt_neighbors and gt_distances"]
    end

    DS --> LOAD
    QUERY --> LOAD
    LOAD --> CP
    CP --> BUILD
    PARAM --> BUILD
    BUILD --> INDEX
    RES --> SEARCH
    SEARCHPARAM --> SEARCH
    INDEX --> SEARCH
    CP --> SEARCH
    GT --> SEARCH
```

Sources: [notebooks/ivf_flat_example.ipynb:88-129](), [notebooks/ivf_flat_example.ipynb:136-157](), [notebooks/ivf_flat_example.ipynb:182-223]()

## Summary of Example Files

| Example | Language | File path | What the supplied contents establish |
|---|---|---|---|
| CAGRA adapter | Rust | `rust/cuvs/examples/cagra.rs` | The DLPack module identifies it as a runnable adapter using the raw CUDA runtime; its implementation is not included here. |
| Go bindings | Go | `examples/go/README.md` | Conda/CGO prerequisites, module installation, library linkage, and a pointer to `main.go`. |
| Question retrieval | Python notebook | `notebooks/VectorSearch_QuestionRetrieval.ipynb` | Sentence-Transformers embeddings and IVF-PQ build/search flow. |
| IVF-Flat example | Python notebook | `notebooks/ivf_flat_example.ipynb` | ANN-Benchmarks dataset loading, IVF-Flat build/search, and reusable resources. |
| Java examples | Java | Not present in supplied file contents | Java example details and run instructions are not verifiable from this source set. |

Sources: [rust/cuvs/src/dlpack.rs:22-26](), [examples/go/README.md:5-47](), [notebooks/VectorSearch_QuestionRetrieval.ipynb:75-159](), [notebooks/ivf_flat_example.ipynb:88-223]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/src/neighbors/mg_cagra.cpp](c/src/neighbors/mg_cagra.cpp)
- [cpp/bench/ann/src/cuvs/cuvs_ann_bench_param_parser.h](cpp/bench/ann/src/cuvs/cuvs_ann_bench_param_parser.h)
- [cpp/bench/ann/src/cuvs/cuvs_cagra_diskann_wrapper.h](cpp/bench/ann/src/cuvs/cuvs_cagra_diskann_wrapper.h)
- [cpp/bench/ann/src/cuvs/cuvs_cagra_wrapper.h](cpp/bench/ann/src/cuvs/cuvs_cagra_wrapper.h)
- [cpp/bench/ann/src/cuvs/cuvs_mg_cagra_wrapper.h](cpp/bench/ann/src/cuvs/cuvs_mg_cagra_wrapper.h)
- [cpp/include/cuvs/cluster/kmeans.hpp](cpp/include/cuvs/cluster/kmeans.hpp)
- [cpp/include/cuvs/neighbors/cagra.hpp](cpp/include/cuvs/neighbors/cagra.hpp)
- [cpp/include/cuvs/neighbors/common.hpp](cpp/include/cuvs/neighbors/common.hpp)
- [cpp/src/cluster/detail/kmeans.cuh](cpp/src/cluster/detail/kmeans.cuh)
- [cpp/src/cluster/detail/kmeans_balanced.cuh](cpp/src/cluster/detail/kmeans_balanced.cuh)
- [cpp/src/cluster/detail/kmeans_common.cuh](cpp/src/cluster/detail/kmeans_common.cuh)
- [cpp/src/cluster/detail/kmeans_mg.cuh](cpp/src/cluster/detail/kmeans_mg.cuh)
- [cpp/src/cluster/detail/minClusterDistanceCompute.cu](cpp/src/cluster/detail/minClusterDistanceCompute.cu)
- [cpp/src/cluster/kmeans.cuh](cpp/src/cluster/kmeans.cuh)
- [cpp/src/distance/detail/fused_distance_nn.cuh](cpp/src/distance/detail/fused_distance_nn.cuh)
- [cpp/src/distance/detail/fused_distance_nn/cutile/fused_1nn_tile.cu](cpp/src/distance/detail/fused_distance_nn/cutile/fused_1nn_tile.cu)
- [cpp/src/distance/fused_distance_nn-inl.cuh](cpp/src/distance/fused_distance_nn-inl.cuh)
- [cpp/src/distance/top_1_nn.cu](cpp/src/distance/top_1_nn.cu)
- [cpp/src/distance/top_1_nn.cuh](cpp/src/distance/top_1_nn.cuh)
- [cpp/src/neighbors/cagra.cuh](cpp/src/neighbors/cagra.cuh)
- [cpp/src/neighbors/cagra_merge_inst.cu.in](cpp/src/neighbors/cagra_merge_inst.cu.in)
- [cpp/src/neighbors/detail/cagra/add_nodes.cuh](cpp/src/neighbors/detail/cagra/add_nodes.cuh)
- [cpp/src/neighbors/detail/cagra/cagra_build.cuh](cpp/src/neighbors/detail/cagra/cagra_build.cuh)
- [cpp/src/neighbors/detail/cagra/cagra_merge.cuh](cpp/src/neighbors/detail/cagra/cagra_merge.cuh)
- [cpp/src/neighbors/detail/cagra/graph_core.cuh](cpp/src/neighbors/detail/cagra/graph_core.cuh)
- [cpp/src/neighbors/mg/mg_cagra_inst.cu.in](cpp/src/neighbors/mg/mg_cagra_inst.cu.in)
- [cpp/tests/cluster/cluster_cost.cu](cpp/tests/cluster/cluster_cost.cu)
- [cpp/tests/cluster/kmeans.cu](cpp/tests/cluster/kmeans.cu)
- [cpp/tests/cluster/kmeans_predict_batching.cu](cpp/tests/cluster/kmeans_predict_batching.cu)
- [cpp/tests/neighbors/ann_cagra.cuh](cpp/tests/neighbors/ann_cagra.cuh)
- [cpp/tests/neighbors/ann_cagra/test_merge_fastener.cu](cpp/tests/neighbors/ann_cagra/test_merge_fastener.cu)
- [cpp/tests/neighbors/distance_nn.cu](cpp/tests/neighbors/distance_nn.cu)
- [cpp/tests/neighbors/mg.cuh](cpp/tests/neighbors/mg.cuh)
- [python/cuvs_bench/cuvs_bench/config/algos/constraints/__init__.py](python/cuvs_bench/cuvs_bench/config/algos/constraints/__init__.py)
- [python/cuvs_bench/cuvs_bench/config/algos/cuvs_cagra.yaml](python/cuvs_bench/cuvs_bench/config/algos/cuvs_cagra.yaml)

</details>



This page defines cuVS-specific algorithm names, abbreviations, and domain concepts using the C++ implementation and API declarations available here. It focuses on CAGRA, graph construction, dataset representations, distance calculations, and K-Means; language-binding and C-API terms are included only where the available source files define them.

Sources: [cpp/include/cuvs/neighbors/cagra.hpp:43-81](), [cpp/include/cuvs/neighbors/common.hpp:67-80](), [cpp/include/cuvs/cluster/kmeans.hpp:23-29]()

---

## Core Concepts

### Resources

A `raft::resources` argument supplies the resource context used by the shown C++ algorithms. For example, CAGRA graph construction and K-Means helpers accept it, and K-Means code obtains the CUDA stream from it. The available source does not define `cuvsResources_t` or establish that a particular RAFT class is the resource type used in every language binding. [cpp/src/neighbors/detail/cagra/cagra_build.cuh:114-128](), [cpp/src/cluster/detail/kmeans.cuh:63-77](), [cpp/src/cluster/detail/kmeans.cuh:137-149]()

Sources: [cpp/src/neighbors/detail/cagra/cagra_build.cuh:114-128](), [cpp/src/cluster/detail/kmeans.cuh:63-77](), [cpp/src/cluster/detail/kmeans.cuh:137-149]()

### Dataset Views and Tensors

A `raft::mdspan` represents a matrix view passed to graph-building code; the shown CAGRA helper accepts a row-major dataset view and writes a host matrix of neighbor indices. The neighbors API distinguishes dataset representations such as empty, padded, standard, and VPQ, and separately distinguishes owning `dataset` objects from non-owning `dataset_view` objects. [cpp/src/neighbors/detail/cagra/cagra_build.cuh:160-165](), [cpp/src/neighbors/cagra.cuh:121-138](), [cpp/include/cuvs/neighbors/common.hpp:163-177]()

Sources: [cpp/src/neighbors/detail/cagra/cagra_build.cuh:160-165](), [cpp/src/neighbors/cagra.cuh:121-138](), [cpp/include/cuvs/neighbors/common.hpp:163-177]()

---

## Algorithm Glossary

### CAGRA (CUDA Accelerated Graph-based nearest-neighbor search)

CAGRA is cuVS’s graph-based approximate nearest-neighbor index. Its public API defines search choices `SINGLE_CTA`, `MULTI_CTA`, `MULTI_KERNEL`, and `AUTO`; search parameters include `itopk_size`, `search_width`, and iteration limits. The API describes `itopk_size` as the main accuracy-versus-speed control: retaining more intermediate candidates improves search accuracy. [cpp/include/cuvs/neighbors/cagra.hpp:43-81]()

The CAGRA implementation builds and searches graph indices, and its graph is a dense matrix of neighbor indices with a fixed number of neighbors per point. Graph construction can use IVF-PQ or NN-Descent as a building block; the available API documentation identifies both as alternatives for producing the initial kNN graph. [cpp/src/neighbors/cagra.cuh:83-91](), [cpp/src/neighbors/cagra.cuh:121-167]()

Sources: [cpp/include/cuvs/neighbors/cagra.hpp:43-81](), [cpp/src/neighbors/cagra.cuh:83-91](), [cpp/src/neighbors/cagra.cuh:121-167]()

### ACE (Augmented Core Extraction)

ACE is the expansion of the graph-build name used by the CAGRA API: `Augmented Core Extraction`. The API declares specialized `ace_params` for partitioned graph construction and notes that the partition count can be automatically derived from available host and GPU memory. [cpp/include/cuvs/neighbors/cagra.hpp:172-180]()

Sources: [cpp/include/cuvs/neighbors/cagra.hpp:172-180]()

### IVF-PQ (Inverted File with Product Quantization)

IVF-PQ combines an inverted-file partitioning approach with product-quantized vector representations. In the CAGRA graph-build API, `graph_build_params::ivf_pq_params` selects an IVF-PQ-based kNN graph build; the implementation shown accepts `L2Expanded`, `InnerProduct`, and `CosineExpanded` metrics for that path. [cpp/src/neighbors/cagra.cuh:83-91](), [cpp/src/neighbors/detail/cagra/cagra_build.cuh:160-170]()

The shared `vpq_params` type names PQ-related controls including `pq_bits`, `pq_dim`, and `vq_n_centers`. Its documentation describes `pq_bits` as the compressed element bit length and `vq_n_centers` as the number of coarse vector-quantization centers. [cpp/include/cuvs/neighbors/common.hpp:70-94]()

Sources: [cpp/src/neighbors/cagra.cuh:83-91](), [cpp/src/neighbors/detail/cagra/cagra_build.cuh:160-170](), [cpp/include/cuvs/neighbors/common.hpp:70-94]()

### NN-Descent

NN-Descent constructs a kNN graph and is one of the graph-build alternatives exposed for CAGRA. The CAGRA API documents an NN-Descent graph as a dense neighbor-index matrix with a fixed neighbor count per point. [cpp/src/neighbors/cagra.cuh:141-167]()

K-Means also exposes optional approximate nearest-centroid assignment through CAGRA. Its `ann_assignment_params` configures a centroid index and search; the documented defaults use NN-Descent for that small centroid graph and set `itopk_size` to 32. [cpp/include/cuvs/cluster/kmeans.hpp:36-63]()

Sources: [cpp/src/neighbors/cagra.cuh:141-167](), [cpp/include/cuvs/cluster/kmeans.hpp:36-63]()

### K-Means

K-Means groups input samples around generated or supplied centroids. The public parameter type supports K-Means++ initialization, random sample initialization, or caller-provided centroid arrays, and exposes controls including `n_clusters`, `max_iter`, and convergence tolerance. [cpp/include/cuvs/cluster/kmeans.hpp:66-111]()

The implementation’s `kmeansPlusPlus` helper selects centroid candidates according to the documented K-Means++ strategy, while `cluster_cost` computes distances to centroids and reduces them into a cost. [cpp/src/cluster/detail/kmeans.cuh:109-143](), [cpp/src/cluster/detail/kmeans.cuh:63-103]()

Sources: [cpp/include/cuvs/cluster/kmeans.hpp:66-111](), [cpp/src/cluster/detail/kmeans.cuh:63-143]()

### Balanced K-Means

Balanced K-Means is identified as a distinct K-Means type by `kmeans_type::KMeansBalanced`. The neighbors API’s VPQ parameters select balanced K-Means as the default type for PQ training, and describe it as tending to be faster when the number of points per cluster is approximately equal. [cpp/include/cuvs/neighbors/common.hpp:52-60](), [cpp/include/cuvs/neighbors/common.hpp:108-114]()

Sources: [cpp/include/cuvs/neighbors/common.hpp:52-60](), [cpp/include/cuvs/neighbors/common.hpp:108-114]()

---

## Implementation Concepts

### System Mapping: Natural Language to Code

This diagram maps user tasks to the C++ code entities that represent them in the available source. CAGRA graph construction exposes IVF-PQ and NN-Descent paths; K-Means exposes parameters and implementation helpers for centroid initialization and cluster cost. [cpp/src/neighbors/cagra.cuh:121-167](), [cpp/include/cuvs/cluster/kmeans.hpp:66-111](), [cpp/src/cluster/detail/kmeans.cuh:63-143]()

Title: "User Tasks to C++ Entities"
```mermaid
graph TD
    subgraph "Natural Language Space"
        Build["Build a CAGRA kNN graph"]
        Search["Tune CAGRA graph search"]
        Cluster["Initialize and fit K-Means"]
    end

    subgraph "Code Entity Space"
        GraphAPI["cagra::build_knn_graph"]
        IVFPath["graph_build_params::ivf_pq_params"]
        NNPath["nn_descent_params"]
        SearchParams["cagra::search_params"]
        IterTopK["search_params::itopk_size"]
        KMeansParams["kmeans::params"]
        Seed["kmeansPlusPlus"]
        Cost["cluster_cost"]
    end

    Build --> GraphAPI
    GraphAPI --> IVFPath
    GraphAPI --> NNPath
    Search --> SearchParams
    SearchParams --> IterTopK
    Cluster --> KMeansParams
    KMeansParams --> Seed
    KMeansParams --> Cost
```

Sources: [cpp/src/neighbors/cagra.cuh:121-167](), [cpp/include/cuvs/neighbors/cagra.hpp:56-81](), [cpp/include/cuvs/cluster/kmeans.hpp:66-111](), [cpp/src/cluster/detail/kmeans.cuh:63-143]()

### Data Flow: CAGRA Graph Construction

The CAGRA API describes a kNN graph as the first building block for the index. The shown graph-build entry points construct that graph using IVF-PQ or NN-Descent; the IVF-PQ implementation checks supported distance metrics, and the graph-building helpers write neighbor indices while excluding self-neighbors. [cpp/src/neighbors/cagra.cuh:83-91](), [cpp/src/neighbors/cagra.cuh:121-167](), [cpp/src/neighbors/detail/cagra/cagra_build.cuh:160-170](), [cpp/src/neighbors/detail/cagra/cagra_build.cuh:90-111]()

Title: "CAGRA Graph Construction Flow"
```mermaid
graph LR
    Dataset["row_major dataset mdspan"]
    BuildAPI["cagra::build_knn_graph"]
    IVF["graph_build_params::ivf_pq_params"]
    NN["nn_descent_params"]
    Graph["knn_graph host matrix"]
    Index["cagra::index or device_padded_index"]

    Dataset --> BuildAPI
    BuildAPI --> IVF
    BuildAPI --> NN
    IVF --> Graph
    NN --> Graph
    Graph --> Index
```

Sources: [cpp/src/neighbors/cagra.cuh:83-91](), [cpp/src/neighbors/cagra.cuh:121-167](), [cpp/src/neighbors/detail/cagra/cagra_build.cuh:90-111]()

### System Mapping: Graph Search and Centroid Assignment

CAGRA search parameters expose candidate retention and traversal controls. In K-Means, `ann_assignment_params` uses a CAGRA index over centroids to find approximate nearest-centroid assignments; its documented defaults select NN-Descent graph construction and an `itopk_size` of 32. [cpp/include/cuvs/neighbors/cagra.hpp:56-81](), [cpp/include/cuvs/cluster/kmeans.hpp:36-63]()

Title: "Search and Assignment Code Entities"
```mermaid
graph TD
    subgraph "Natural Language Space"
        Query["Search a CAGRA index"]
        Assign["Assign samples to nearest centroids"]
    end

    subgraph "Code Entity Space"
        SearchParams["cagra::search_params"]
        SearchAlgo["search_params::algo"]
        SearchWidth["search_params::search_width"]
        Itopk["search_params::itopk_size"]
        Assignment["kmeans::ann_assignment_params"]
        CentroidIndex["ann_assignment_params::index_params"]
        CentroidSearch["ann_assignment_params::search_params"]
        NNBuild["graph_build_params::nn_descent_params"]
    end

    Query --> SearchParams
    SearchParams --> SearchAlgo
    SearchParams --> SearchWidth
    SearchParams --> Itopk
    Assign --> Assignment
    Assignment --> CentroidIndex
    Assignment --> CentroidSearch
    CentroidIndex --> NNBuild
```

Sources: [cpp/include/cuvs/neighbors/cagra.hpp:43-81](), [cpp/include/cuvs/cluster/kmeans.hpp:36-63]()

---

## Abbreviations & Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **ANN** | Approximate nearest neighbors; the neighbors API describes its index structures as approximate KNN indexes. | [cpp/include/cuvs/neighbors/common.hpp:130-146]() |
| **ACE** | Augmented Core Extraction; a specialized partitioned CAGRA graph-build option. | [cpp/include/cuvs/neighbors/cagra.hpp:172-180]() |
| **CTA** | CUDA thread block; the CAGRA search algorithm names include `SINGLE_CTA` and `MULTI_CTA`. | [cpp/include/cuvs/neighbors/cagra.hpp:43-50]() |
| **IVF** | Inverted File; part of the IVF-PQ graph-build method name. | [cpp/src/neighbors/cagra.cuh:83-91]() |
| **kNN** | k-Nearest Neighbors; graph rows store neighbor indices for dataset points. | [cpp/src/neighbors/cagra.cuh:83-91]() |
| **PQ** | Product Quantization; referenced by the `vpq_params` PQ bit-length and dimension controls. | [cpp/include/cuvs/neighbors/common.hpp:70-94]() |
| **RAFT** | The foundational resource and multidimensional-view types used in the shown cuVS C++ interfaces and implementations. | [cpp/include/cuvs/neighbors/common.hpp:10-23](), [cpp/src/neighbors/detail/cagra/cagra_build.cuh:15-25]() |
| **VPQ** | Vector quantization representation/configuration; the shared API declares `vpq_params` for PQ compression and recognizes VPQ datasets. | [cpp/include/cuvs/neighbors/common.hpp:70-94](), [cpp/include/cuvs/neighbors/common.hpp:163-177]() |
| **L2Expanded** | A distance metric used by CAGRA graph construction and the default K-Means metric. | [cpp/src/neighbors/detail/cagra/cagra_build.cuh:167-170](), [cpp/include/cuvs/cluster/kmeans.hpp:23-29]() |
| **InnerProduct** | A distance metric accepted by the shown IVF-PQ CAGRA graph-build path. | [cpp/src/neighbors/detail/cagra/cagra_build.cuh:167-170]() |

Sources: [cpp/include/cuvs/neighbors/common.hpp:10-23](), [cpp/include/cuvs/neighbors/common.hpp:70-94](), [cpp/include/cuvs/neighbors/common.hpp:130-177](), [cpp/include/cuvs/neighbors/cagra.hpp:43-50](), [cpp/src/neighbors/cagra.cuh:83-91](), [cpp/src/neighbors/detail/cagra/cagra_build.cuh:167-170](), [cpp/include/cuvs/cluster/kmeans.hpp:23-29]()