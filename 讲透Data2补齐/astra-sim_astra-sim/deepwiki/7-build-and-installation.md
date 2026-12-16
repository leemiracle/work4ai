<!-- source: DeepWiki mcp.deepwiki.com · repo astra-sim/astra-sim · page 7 Build and Installation · fetched 2026-11-22 -->

# Build and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [astra-sim/network_frontend/analytical/CMakeLists.txt](astra-sim/network_frontend/analytical/CMakeLists.txt)
- [build/astra_analytical/CMakeLists.txt](build/astra_analytical/CMakeLists.txt)
- [build/astra_analytical/build.sh](build/astra_analytical/build.sh)
- [build/astra_ns3/build.sh](build/astra_ns3/build.sh)

</details>



This page provides a comprehensive guide to building and installing ASTRA-sim. It covers the core CMake build system, backend-specific compilation scripts, Docker-based environments, and dependency management.

## Build System Overview

ASTRA-sim uses a modular build system based on **CMake 3.22+** [CMakeLists.txt:9](). The architecture is designed to compile a core static library (`AstraSim`) and then link it against various simulation backends (Analytical, NS-3, Garnet, HTSim).

### Relationship between Build Entities

The following diagram maps the logical build components to their corresponding code entities and file locations.

**Build System Entity Map**
```mermaid
graph TD
    subgraph "Core Library Space"
        CoreLib["AstraSim (Static Library)"]
        CoreSrc["astra-sim/system/*.cc"]
        CoreWorkload["astra-sim/workload/*.cc"]
        CoreCommon["astra-sim/common/*.cc"]
    end

    subgraph "Backend Executable Space"
        AnalyticalBin["AstraSim_Analytical_Congestion_Aware"]
        NS3Bin["AstraSimNetwork"]
    end

    subgraph "Build Configuration"
        RootCMake["/CMakeLists.txt"]
        AnalyticalCMake["/build/astra_analytical/CMakeLists.txt"]
        NS3Script["/build/astra_ns3/build.sh"]
    end

    RootCMake -- "defines" --> CoreLib
    CoreLib -- "includes" --> CoreSrc
    CoreLib -- "includes" --> CoreWorkload
    CoreLib -- "includes" --> CoreCommon

    AnalyticalCMake -- "links" --> CoreLib
    AnalyticalCMake -- "produces" --> AnalyticalBin

    NS3Script -- "invokes" --> NS3Bin
```
Sources: [CMakeLists.txt:21-68](), [build/astra_analytical/CMakeLists.txt:25-30](), [build/astra_ns3/build.sh:15-18]()

---

## [Building with CMake](#7.1)

The core ASTRA-sim library requires **C++17** [CMakeLists.txt:12-13](). It manages several internal and external dependencies:
*   **Internal Helpers**: `fmt` and `spdlog` are included via subdirectories [CMakeLists.txt:26-28]().
*   **External Fetching**: `yaml-cpp` is fetched automatically during the CMake configuration phase [CMakeLists.txt:29-34]().
*   **Protobuf**: The system searches for Protocol Buffers, with special handling for Docker-based builds where Protobuf is compiled from source [CMakeLists.txt:44-48]().

For detailed configuration flags and include directory structures, see **[Building with CMake](#7.1)**.

Sources: [CMakeLists.txt:1-104]()

---

## [Building Backend Variants](#7.2)

Each simulation backend has a dedicated directory within `build/` containing specialized build scripts or CMake configurations.

| Backend | Build Tool | Key Output |
| :--- | :--- | :--- |
| **Analytical** | `build.sh` / CMake | `AstraSim_Analytical_Congestion_Aware` [astra-sim/network_frontend/analytical/CMakeLists.txt:59]() |
| **NS-3** | `build.sh` / `ns3` | `AstraSimNetwork` [build/astra_ns3/build.sh:18]() |
| **Garnet** | `build.sh` | Integrated with gem5 |

The Analytical backend supports a `BUILDTARGET` option to compile either `congestion_aware`, `congestion_unaware`, or `all` variants [build/astra_analytical/CMakeLists.txt:22]().

For specific compilation commands for each backend, see **[Building Backend Variants](#7.2)**.

Sources: [build/astra_analytical/build.sh:100-128](), [build/astra_ns3/build.sh:10-34](), [astra-sim/network_frontend/analytical/CMakeLists.txt:33-80]()

---

## [Docker Containers](#7.3)

ASTRA-sim provides a Docker-based development environment to ensure reproducible builds. This environment is particularly useful for managing complex dependencies like **Protobuf** and **Abseil**.

The build system detects if it is running inside the Docker container by checking the `PROTOBUF_FROM_SOURCE` environment variable [CMakeLists.txt:44](). If set to `True`, CMake uses `find_package(protobuf CONFIG REQUIRED)` to locate the manually compiled version [CMakeLists.txt:45]().

For Dockerfile details and container usage, see **[Docker Containers](#7.3)**.

Sources: [CMakeLists.txt:44-49](), [CMakeLists.txt:76-80]()

---

## [Continuous Integration](#7.4)

The codebase includes a CI/CD pipeline (typically via GitHub Actions) that automates the build and test process. This ensures that changes to the core `AstraSim` library do not break the various backend implementations.

For details on the CI workflow and test phases, see **[Continuous Integration](#7.4)**.

---

## [External Dependencies](#7.5)

ASTRA-sim relies on several git submodules and external libraries:
*   **Chakra**: Provides the execution trace frontend. The build scripts include steps to compile `et_def.proto` into C++ and Python headers [build/astra_analytical/build.sh:10-23]().
*   **Network Backends**: Located in `extern/network_backend/`, including NS-3 and Analytical implementations [build/astra_ns3/build.sh:7](), [build/astra_analytical/CMakeLists.txt:29]().
*   **Remote Memory**: The analytical remote memory backend is compiled as part of the core library [CMakeLists.txt:65]().

**Dependency Integration Flow**
```mermaid
flowchart LR
    subgraph "External Dependencies"
        Chakra["Chakra (Git Submodule)"]
        Fmt["fmt"]
        Spdlog["spdlog"]
        Yaml["yaml-cpp"]
    end

    subgraph "Protobuf Generation"
        ProtoSrc["et_def.proto"]
        Protoc["protoc compiler"]
        ProtoOut["et_def.pb.cc / .h"]
    end

    Chakra -- "contains" --> ProtoSrc
    ProtoSrc --> Protoc
    Protoc --> ProtoOut
    ProtoOut -- "linked into" --> AstraSimLib["libAstraSim.a"]
    Fmt & Spdlog & Yaml -- "linked into" --> AstraSimLib
```
Sources: [CMakeLists.txt:26-34](), [CMakeLists.txt:62-65](), [build/astra_analytical/build.sh:10-23]()

For a full list of submodules and their roles, see **[External Dependencies](#7.5)**.

---

