<!-- source: DeepWiki mcp.deepwiki.com · repo typesense/typesense · page 7 Development and Build · fetched 2026-11-19 -->

# Development and Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelversion](.bazelversion)
- [.gitignore](.gitignore)
- [BUILD](BUILD)
- [CMakeLists.txt](CMakeLists.txt)
- [WORKSPACE](WORKSPACE)
- [bazel/whisper.BUILD](bazel/whisper.BUILD)
- [bazel/whisper.patch](bazel/whisper.patch)
- [build.sh](build.sh)
- [cmake/For.cmake](cmake/For.cmake)
- [cmake/GoogleTest.cmake](cmake/GoogleTest.cmake)
- [cmake/H2O.cmake](cmake/H2O.cmake)
- [cmake/RocksDB.cmake](cmake/RocksDB.cmake)
- [docker-build.sh](docker-build.sh)
- [docker/development-arm.Dockerfile](docker/development-arm.Dockerfile)
- [docker/development.Dockerfile](docker/development.Dockerfile)
- [include/vq_model.h](include/vq_model.h)
- [include/vq_model_manager.h](include/vq_model_manager.h)
- [src/aq_model.cpp](src/aq_model.cpp)

</details>



This document covers Typesense's build system configuration, Docker-based development environment, and compilation processes. It focuses on the CMake and Bazel build configurations, dependency management, and containerized build infrastructure that enables reproducible builds across different platforms.

For information about the runtime server initialization and distributed system setup, see [Server Initialization and Distributed System](#2.4). Detailed information on build configurations and testing can be found in the child pages:
- [Build Configuration and Docker](#7.1)
- [Testing Infrastructure](#7.2)
- [Benchmark Suite](#7.3)

## Build System Architecture

Typesense primarily uses a CMake-based build system for local and containerized development, while leveraging Bazel for CI/CD pipelines. Docker containers are used to ensure reproducible environments across different platforms.

### Build Orchestration Overview

```mermaid
graph TB
    subgraph "CI/CD Pipeline (Bazel)"
        GitHubActions[".github/workflows/tests.yml"]
        BazelBuild["Bazel Build Engine"]
        ProtobufDeps["@com_google_protobuf"]
        GitHubActions --> BazelBuild
        BazelBuild --> ProtobufDeps
    end

    subgraph "Development Orchestration (CMake)"
        DockerBuild["docker-build.sh"]
        BuildSh["build.sh"]
        DevImage["typesense-development<br/>(x86_64)"]
        ArmImage["typesense-development-arm<br/>(ARM64)"]
        DockerBuild --> DevImage
        DockerBuild --> ArmImage
    end
    
    subgraph "Build System"
        MainCMake["CMakeLists.txt"]
        CMakeModules["cmake/*.cmake"]
        BuildTargets["Targets: typesense-server, search, benchmark, typesense-test"]
        MainCMake --> CMakeModules
        MainCMake --> BuildTargets
    end
    
    subgraph "Outputs"
        ServerBin["typesense-server"]
        TestBin["typesense-test"]
        ServerBin --> DeployDocker["deployment.Dockerfile"]
    end

    BazelBuild --> ServerBin
    DevImage --> MainCMake
    ArmImage --> MainCMake
    BuildSh --> MainCMake
    BuildTargets --> ServerBin
    BuildTargets --> TestBin
```

**Sources:** [CMakeLists.txt:1-145](), [docker-build.sh:1-76](), [BUILD:1-13]()

## CMake Configuration

The `CMakeLists.txt` file manages compilation flags, static linking requirements, and external dependencies. It enforces C++17 and strictly uses static libraries (`.a`) to ensure the resulting binary is portable.

### Compilation Settings
The build system configures optimized release builds and debug configurations:
- **Release:** `-std=c++17 -O2 -g -DNDEBUG` [CMakeLists.txt:8-8]()
- **Debug:** `-std=c++17 -O0 -g` [CMakeLists.txt:9-9]()
- **Static Linking:** `SET(CMAKE_FIND_LIBRARY_SUFFIXES .a)` [CMakeLists.txt:60-61]()

### Main Build Targets
The system defines four primary executables:
| Target | Source Entry Point | Purpose |
|--------|--------------------|---------|
| `typesense-server` | `src/main/typesense_server.cpp` | The core search engine server [CMakeLists.txt:142-142]() |
| `search` | `src/main/main.cpp` | CLI tool for local search testing [CMakeLists.txt:143-143]() |
| `benchmark` | `src/main/benchmark.cpp` | Performance benchmarking utility [CMakeLists.txt:144-144]() |
| `typesense-test` | `test/*.cpp` | Unit and integration test suite [CMakeLists.txt:145-145]() |

For more details on specific CMake modules and dependency flags, see [Build Configuration and Docker](#7.1).

## Docker Development Environment

Typesense provides specialized Dockerfiles to bootstrap a development environment with all necessary toolchains (GCC 10) and pre-compiled static dependencies like RocksDB, OpenSSL, and ICU.

### Development Containers
- **x86_64:** Uses `typesense/ubuntu-12-04-gcc:v10.1.0` as a base to ensure compatibility with older GLIBC versions [docker/development.Dockerfile:5-5]().
- **ARM64:** Uses `gcc:10.3.0-buster` for Graviton and other ARM-based builds [docker/development-arm.Dockerfile:5-5]().

### Build Scripts
- `build.sh`: A wrapper for local CMake builds [build.sh:1-33]().
- `docker-build.sh`: Orchestrates builds inside the development containers, supporting architecture detection and deployment image creation [docker-build.sh:35-60]().

**Sources:** [docker/development.Dockerfile:1-101](), [docker/development-arm.Dockerfile:1-93](), [docker-build.sh:1-76]()

## Testing Infrastructure

The development environment includes a robust testing infrastructure ranging from low-level C++ unit tests to high-level API integration tests.

### Test Components
1. **C++ Unit Tests:** Built as the `typesense-test` target using GoogleTest [CMakeLists.txt:145-145]().
2. **API Integration Tests:** A Bun-based TypeScript suite that manages Typesense server lifecycles, cluster formation, and Raft leader election [api_tests/src/manager.ts:22-158]().
3. **CI/CD:** GitHub Actions automate the Bazel build and execution of both unit and API tests [ .github/workflows/tests.yml:61-192]().

```mermaid
graph LR
    subgraph "Test Execution"
        GTest["GoogleTest (C++)"]
        BunTest["Bun Test (TS)"]
    end

    subgraph "Orchestration"
        ProcessManager["TypesenseProcessManager"]
        BazelTest["bazel test //:typesense-test"]
    end

    subgraph "Infrastructure"
        TEI["Text Embeddings Inference (Docker)"]
        RaftCluster["Multi-node Raft Cluster"]
    end

    BazelTest --> GTest
    BunTest --> ProcessManager
    ProcessManager --> RaftCluster
    ProcessManager --> TEI
```

For details on test patterns, benchmark suites, and CI workflows, see [Testing Infrastructure](#7.2).

**Sources:** [api_tests/src/manager.ts:22-158](), [BUILD:182-211](), [api_tests/tests/tei-integration.test.ts:66-182]()

---

