<!-- source: DeepWiki mcp.deepwiki.com · repo milvus-io/milvus · page 8 Development and Testing · fetched 2026-11-19 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env](.env)
- [.github/actions/bump-builder-version/action.yaml](.github/actions/bump-builder-version/action.yaml)
- [.github/workflows/code-checker.yaml](.github/workflows/code-checker.yaml)
- [.github/workflows/main.yaml](.github/workflows/main.yaml)
- [.github/workflows/publish-builder.yaml](.github/workflows/publish-builder.yaml)
- [.github/workflows/publish-gpu-builder.yaml](.github/workflows/publish-gpu-builder.yaml)
- [.github/workflows/publish-test-images.yaml](.github/workflows/publish-test-images.yaml)
- [.golangci.yml](.golangci.yml)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [build/README.md](build/README.md)
- [build/docker/heaptrack/Dockerfile](build/docker/heaptrack/Dockerfile)
- [configs/pgo/default.pgo](configs/pgo/default.pgo)
- [internal/core/CMakeLists.txt](internal/core/CMakeLists.txt)
- [internal/core/cmake/BuildUtils.cmake](internal/core/cmake/BuildUtils.cmake)
- [internal/core/conanfile.py](internal/core/conanfile.py)
- [internal/core/src/CMakeLists.txt](internal/core/src/CMakeLists.txt)
- [internal/core/src/common/CMakeLists.txt](internal/core/src/common/CMakeLists.txt)
- [internal/core/src/segcore/CMakeLists.txt](internal/core/src/segcore/CMakeLists.txt)
- [internal/core/src/segcore/vector_index_c.cpp](internal/core/src/segcore/vector_index_c.cpp)
- [internal/core/src/storage/CMakeLists.txt](internal/core/src/storage/CMakeLists.txt)
- [internal/core/thirdparty/CMakeLists.txt](internal/core/thirdparty/CMakeLists.txt)
- [internal/kv/etcd/embed_etcd_config_test.go](internal/kv/etcd/embed_etcd_config_test.go)
- [internal/kv/etcd/embed_etcd_kv.go](internal/kv/etcd/embed_etcd_kv.go)
- [internal/kv/etcd/embed_etcd_kv_test.go](internal/kv/etcd/embed_etcd_kv_test.go)
- [internal/kv/etcd/embed_etcd_restart_test.go](internal/kv/etcd/embed_etcd_restart_test.go)
- [internal/kv/etcd/etcd_kv.go](internal/kv/etcd/etcd_kv.go)
- [internal/kv/etcd/etcd_kv_test.go](internal/kv/etcd/etcd_kv_test.go)
- [internal/kv/mem/mem_kv.go](internal/kv/mem/mem_kv.go)
- [internal/kv/tikv/main_test.go](internal/kv/tikv/main_test.go)
- [internal/kv/tikv/txn_tikv.go](internal/kv/tikv/txn_tikv.go)
- [internal/kv/tikv/txn_tikv_hardening_test.go](internal/kv/tikv/txn_tikv_hardening_test.go)
- [internal/kv/tikv/txn_tikv_test.go](internal/kv/tikv/txn_tikv_test.go)
- [pkg/kv/reliable_write_meta_kv.go](pkg/kv/reliable_write_meta_kv.go)
- [pkg/kv/reliable_write_meta_kv_test.go](pkg/kv/reliable_write_meta_kv_test.go)
- [pkg/kv/rocksdb/rocksdb_kv.go](pkg/kv/rocksdb/rocksdb_kv.go)
- [scripts/3rdparty_build.sh](scripts/3rdparty_build.sh)
- [scripts/README.md](scripts/README.md)
- [scripts/core_build.sh](scripts/core_build.sh)
- [scripts/install_deps.sh](scripts/install_deps.sh)
- [scripts/install_deps_msys.sh](scripts/install_deps_msys.sh)
- [scripts/run_cpp_codecov.sh](scripts/run_cpp_codecov.sh)

</details>



This document provides a comprehensive guide to the development workflow, build system, testing infrastructure, and CI/CD pipeline for contributing to Milvus. It covers how to set up a development environment, build the project, run tests, and understand the automated testing and integration processes.

For information about the overall system architecture and deployment, see [Overview](#1). For details about implementing features in specific components, see [Core Components](#2).

---

## Build System and Dependencies

Milvus uses a multi-language build system that coordinates C++ compilation (via CMake), Go compilation, and third-party dependency management through Conan. The build process is orchestrated through a comprehensive `Makefile`.

### System Requirements

The following minimum specifications and tools are required for building Milvus:

| Tool | Version | Purpose |
|------|---------|---------|
| Go | >= 1.21 | Main application language [README_CN.md:73]() |
| CMake | >= 3.18 | C++ build system [README_CN.md:74](), [internal/core/CMakeLists.txt:17]() |
| GCC | >= 11 | C++ compiler [README_CN.md:75]() |
| Protobuf | >= 3.7 | Protocol buffers [README_CN.md:76]() |
| Conan | 2.25.1 | C++ dependency management [scripts/install_deps.sh:60](), [scripts/3rdparty_build.sh:93]() |

Sources: [README_CN.md:72-77](), [Makefile:12-22](), [internal/core/CMakeLists.txt:17-22](), [scripts/install_deps.sh:60]()

### Makefile Build Targets

The `Makefile` defines the primary entry points for the build system. It manages environment variables, CGO flags, and build tags like `dynamic,sonic,with_jemalloc` [Makefile:22](). The `milvus` target builds the CPU version, while `milvus-gpu` builds the GPU-enabled version [Makefile:120]().

```mermaid
graph TD
    subgraph "Build Orchestration"
        M["make milvus"]
        MGPU["make milvus-gpu"]
    end

    subgraph "Go Build Entities"
        GB["build-go"]
        CMD["cmd/main.go"]
    end

    subgraph "C++ Build Entities"
        BCPP["build-cpp"]
        CB["scripts/core_build.sh"]
        CM["internal/core/CMakeLists.txt"]
    end

    M --> BCPP
    M --> GB
    MGPU --> BCPP_GPU["build-cpp-gpu"]
    MGPU --> GB

    GB --> CMD
    BCPP --> CB
    CB --> CM
```
Sources: [Makefile:120-135](), [scripts/core_build.sh:87-92]()

### Third-Party Dependency Management

Milvus uses Conan to manage a vast array of C++ dependencies, defined in `internal/core/conanfile.py`. Key dependencies include:
*   **Storage/Metadata:** `rocksdb/6.29.5`, `arrow/17.0.0` [internal/core/conanfile.py:12-15]()
*   **Communication:** `grpc/1.67.1`, `protobuf/5.27.0` [internal/core/conanfile.py:119]()
*   **Processing:** `boost/1.83.0`, `onetbb/2021.9.0`, `folly/2026.04.20.00` [internal/core/conanfile.py:13-30]()

The `scripts/3rdparty_build.sh` script ensures the correct Conan version (`2.25.1`) is installed and configures the `default-conan-local2` remote [scripts/3rdparty_build.sh:93-162](). It also handles environment variables like `LD_PRELOAD` and `LD_LIBRARY_PATH` to prevent conflicts during Conan's Python execution [scripts/3rdparty_build.sh:116-131]().

For details, see [Build System and Dependencies](#8.1).

---

## Development Environment Setup

Milvus supports several development environment configurations, primarily centered around Docker-based builders to ensure toolchain consistency.

### Docker Builder Environment

The project uses specialized builder images defined in `.env` (e.g., `OS_NAME=ubuntu22.04`) and managed via `docker-compose.yml` [/.env:3-5](). The `build/builder.sh` script is used to execute commands within this containerized environment, ensuring consistent build and test conditions [build/builder.sh:1-5]().

```mermaid
graph LR
    subgraph "Development Host"
        SRC["Source Code"]
        BS["build/builder.sh"]
    end

    subgraph "Builder Container"
        ENV["milvusdb/milvus-env"]
        MK["Makefile"]
    end

    BS -->|Mounts| SRC
    BS -->|Executes| MK
    MK -->|Produces| BIN["bin/milvus"]
```
Sources: [build/builder.sh](), [/.env:3-12](), [Makefile:120-127]()

### Local Development

Native development is supported on Linux and macOS. The `scripts/install_deps.sh` script automates the installation of necessary system libraries and tools like CMake, Rust, and Conan [scripts/install_deps.sh:31-36](). It handles platform-specific installations, including LLVM detection on macOS [scripts/install_deps.sh:167-200]() and CMake installation on Linux [scripts/install_deps.sh:99-113](). Note that macOS (Darwin) has specific build logic, such as disabling `disk_index` because it does not support AIO [Makefile:27-31]().

For details, see [Development Environment Setup](#8.2).

---

## Testing Infrastructure

Milvus employs a multi-layered testing strategy including C++ unit tests, Go unit tests, and integration tests.

### Test Execution

Tests are typically run within the builder environment to ensure all dependencies (etcd, MinIO, Pulsar) are available.

| Test Type | Command / Script | Coverage Tool |
|-----------|------------------|---------------|
| Go Unit Test | `make codecov-go-without-build` [Makefile:203]() | `scripts/run_go_codecov.sh` |
| C++ Unit Test | `make codecov-cpp` [Makefile:204]() | `scripts/run_cpp_codecov.sh` [scripts/run_cpp_codecov.sh:1-5]() |
| Integration | `make integration-test` [Makefile:220]() | N/A |

### Testing Dependencies

The testing infrastructure relies on `docker-compose.yml` to spin up essential services:
*   **etcd:** Metadata storage [/.env:17]()
*   **MinIO/Azurite/GCPNative:** Object storage [/.env:15-18]()
*   **Pulsar:** Message queue [/.env:16]()

The C++ unit tests are defined in `internal/core/src/CMakeLists.txt` and linked against `milvus_core`, `knowhere`, and `milvus-storage` [internal/core/src/CMakeLists.txt:200-202](). Go unit tests use the standard Go testing framework and can be run with specific build tags like `dynamic,test` [DEVELOPMENT.md:124]().

Sources: [.github/workflows/main.yaml:198](), [/.env:15-19](), [internal/core/src/CMakeLists.txt:200-202](), [DEVELOPMENT.md:124]()

For details, see [Testing Infrastructure](#8.3).

---

## CI/CD Pipeline

Milvus utilizes GitHub Actions and Jenkins for continuous integration, managed by complex workflow definitions and automation rules.

### GitHub Actions Workflows

Key workflows include:
*   **Build and Test (`main.yaml`):** Triggered on push/PR to core code paths like `scripts/`, `internal/`, `pkg/`, `client/`, `cmd/`, `build/`, `tests/integration/` [/.github/workflows/main.yaml:4-15](). It handles parallel jobs for Go and C++ unit tests, and integration tests [/.github/workflows/main.yaml:45-230]().
*   **Code Checker (`code-checker.yaml`):** Runs linters and verifiers (`make verifiers`) to ensure code quality and style consistency [/.github/workflows/code-checker.yaml:63]().
*   **Publish Builder (`publish-builder.yaml`, `publish-gpu-builder.yaml`):** Automates the creation and publishing of the `milvus-env` and `milvus-gpu-env` builder Docker images [/.github/workflows/publish-builder.yaml:1-5](), [.github/workflows/publish-gpu-builder.yaml:1-5]().

### Automation and Mergify

Mergify is used to enforce PR standards, such as DCO (Developer Certificate of Origin) compliance and CI status labeling. It defines conditions for merging based on successful build and test statuses for both legacy and CI-v2 pipelines.

```mermaid
graph TD
    PR["Pull Request"]
    DCO["DCO Check"]
    CI["CI Workflows"]
    M["Mergify"]

    PR --> DCO
    PR --> CI
    DCO -->|Success| M
    CI -->|Success| M
    M -->|Label| L["ci-passed / dco-passed"]
```
Sources: [.github/workflows/main.yaml:1-43]()

For details, see [CI/CD Pipeline](#8.4).

---

