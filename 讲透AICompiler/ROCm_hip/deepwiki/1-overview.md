<!-- source: DeepWiki mcp.deepwiki.com · repo ROCm/hip · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE.md](LICENSE.md)
- [README.md](README.md)
- [VERSION](VERSION)
- [docs/how-to/hip_runtime_api.rst](docs/how-to/hip_runtime_api.rst)
- [docs/index.md](docs/index.md)
- [docs/sphinx/_toc.yml.in](docs/sphinx/_toc.yml.in)
- [docs/what_is_hip.rst](docs/what_is_hip.rst)

</details>



## Purpose and Scope

This page provides an introduction to the HIP (Heterogeneous-compute Interface for Portability) repository and its high-level architecture. It explains the core purpose of HIP as a C++ runtime API and kernel language, identifies the major subsystems, and describes how they interact to enable portable GPU programming across AMD and NVIDIA platforms.

For detailed information about specific subsystems:
- Runtime API details: see [HIP Runtime API](#2)
- Build system integration: see [Building with HIP](#3)
- Platform-specific implementations: see [Platform Portability](#4)
- Advanced features like HIPRTC: see [Advanced Features](#5)

**Sources:** [README.md:1-3](), [docs/what_is_hip.rst:11-14]()

---

## What is HIP?

HIP is a C++ runtime API and kernel language designed for AMD GPUs. It allows developers to create portable applications by providing a programming interface that is closely aligned with NVIDIA CUDA, making it straightforward to port existing NVIDIA CUDA code to run on AMD hardware [README.md:3-3]().

**Key characteristics:**
- **Unified API Surface**: Single set of header files defining GPU operations [docs/what_is_hip.rst:64-68]().
- **Dual-Platform Support**: Allows developers to create applications for AMD and NVIDIA GPUs from single source code [CONTRIBUTING.md:27-27]().
- **C++ Language Support**: Enables coding in a single-source C++ programming language, including features such as templates, C++11 lambdas, classes, and namespaces [docs/what_is_hip.rst:22-24]().
- **Performance**: A thin API with little or no performance impact over coding directly in AMD ROCm [docs/what_is_hip.rst:19-20]().
- **Developer Tools**: Supported by a suite of tools including `hipcc` (compiler driver), `hipify` (porting tools), and `rocprofv3` (profiler) [docs/what_is_hip.rst:27-32]().

The HIP API 7.0 release introduces significant changes to align even more closely with NVIDIA CUDA, which may require recompiling existing applications [docs/index.md:13-18]().

**Sources:** [README.md:1-3](), [CONTRIBUTING.md:27-28](), [docs/what_is_hip.rst:11-24](), [docs/index.md:13-18]()

---

## Repository Architecture

The HIP runtime is built on top of the **Compute Language Runtime (CLR)**. CLR contains source code for AMD ROCm's compute language runtimes, including `hipamd` (the HIP implementation on AMD) and `rocclr` (a virtual device interface) [docs/how-to/hip_runtime_api.rst:11-17]().

### High-Level Architecture Diagram

The following diagram illustrates the relationship between the HIP public API, the underlying CLR implementation, and the platform-specific backends.

```mermaid
graph TB
    subgraph "Public_API_Layer"
        API["hip_runtime_api.h<br/>Core Runtime API"]
        EXT["hip_ext.h<br/>Extended Launch APIs"]
        RTC["hiprtc.h<br/>Runtime Compilation"]
    end
    
    subgraph "Compiler_Infrastructure"
        HIPCC["bin/hipcc<br/>Compiler Driver Script"]
        HIPCONFIG["bin/hipconfig<br/>Configuration Utility"]
    end
    
    subgraph "Compute_Language_Runtime_CLR"
        HIPAMD["hipamd<br/>HIP implementation"]
        ROCCLR["rocclr<br/>Virtual Device Interface"]
        OPENCL["OpenCL<br/>Runtime implementation"]
    end
    
    subgraph "Platform_Backends"
        ROCR["ROCr (Linux)"]
        PAL["PAL (Windows)"]
        CUDA["CUDA Runtime (NVIDIA)"]
    end
    
    API --> HIPAMD
    HIPAMD --> ROCCLR
    ROCCLR --> ROCR
    ROCCLR --> PAL
    
    HIPCC --> HIPAMD
    HIPCC --> CUDA
```

This architecture allows the HIP runtime to interact with different backends, such as ROCR on Linux or PAL on Microsoft Windows, through the `rocclr` layer [docs/how-to/hip_runtime_api.rst:17-19]().

**Sources:** [docs/how-to/hip_runtime_api.rst:11-25](), [docs/what_is_hip.rst:61-68](), [CONTRIBUTING.md:37-39]()

---

## Core Components

### C++ Runtime API
HIP provides headers and a runtime library built on top of the HIP-Clang compiler. The runtime implements HIP streams, events, and memory APIs [docs/what_is_hip.rst:61-68]().
- **Implementation Location**: Source implementations typically reside in `clr/hipamd/src/hip_*.cpp` within the CLR repository [CONTRIBUTING.md:38-38]().
- **Initialization**: The `HIP_INIT_API()` macro is placed at the start of top-level HIP APIs to ensure the runtime is initialized and to enable tracing [CONTRIBUTING.md:80-80]().

### Kernel Language
The kernel language provides a way to develop massively parallel programs that run on GPUs. It supports:
- **Function Qualifiers**: `__global__`, `__device__`, `__host__`.
- **Hardware Access**: Built-in functions for accessing GPU hardware capabilities [docs/what_is_hip.rst:79-81]().
- **Standard C++**: Support for classes, namespaces, and operator overloading in device code [docs/what_is_hip.rst:75-76]().

### Compiler Driver (`hipcc`)
`hipcc` is the compiler driver used to build HIP applications. It detects the target platform and routes the compilation to either the AMD HIP-Clang toolchain or the NVIDIA NVCC toolchain [docs/what_is_hip.rst:27-28]().

**Sources:** [docs/what_is_hip.rst:44-54](), [docs/what_is_hip.rst:61-81](), [CONTRIBUTING.md:38-38](), [CONTRIBUTING.md:80-80]()

---

## Platform Abstraction Mechanism

HIP achieves portability by providing a unified interface that maps to different underlying implementations depending on the target platform.

### Mapping Public API to Implementation

The diagram below shows how a HIP API call is routed to either the AMD implementation or the NVIDIA implementation.

```mermaid
sequenceDiagram
    participant App as "HIP Application"
    participant Header as "hip_runtime_api.h"
    participant AMD_Impl as "clr/hipamd/src/hip_*.cpp"
    participant NV_Impl as "nvidia_hip_runtime_api.h"

    App->>Header: Call hipMalloc()
    alt Platform is AMD
        Header->>AMD_Impl: Invoke hipamd implementation
        AMD_Impl-->>App: Return Status
    else Platform is NVIDIA
        Header->>NV_Impl: Invoke nvidia_detail inline
        NV_Impl-->>App: Return Status
    end
```

### Platform Comparison

| Component | AMD ROCm Path | NVIDIA CUDA Path |
|-----------|---------------|------------------|
| **Compiler** | HIP-Clang (clang) | NVCC |
| **Runtime** | CLR (hipamd + rocclr) | CUDA Runtime |
| **Driver** | ROCR / PAL | NVIDIA Driver |
| **Headers** | `include/hip/hip_runtime_api.h` | `nvidia_detail/nvidia_hip_runtime_api.h` |

For NVIDIA platforms, HIP provides inlined implementations in `nvidia_detail` headers that map directly to CUDA calls [CONTRIBUTING.md:35-35]().

**Sources:** [docs/how-to/hip_runtime_api.rst:11-25](), [CONTRIBUTING.md:35-38](), [docs/what_is_hip.rst:27-35]()

---

## Development and Contribution

The HIP project follows specific coding standards and contribution guidelines:
- **Naming Conventions**: Prefer `camelCase` for interfaces and internal symbols. Member variables should begin with a leading underscore `_` [CONTRIBUTING.md:55-58]().
- **Error Handling**: Developers can use `hipGetLastError()` or the AMD-specific `hipExtGetLastError()` to retrieve error codes from the active host thread [CONTRIBUTING.md:81-81]().
- **Environment Variables**: All HIP-related environment variables begin with `HIP_`. Setting `HIP_PRINT_ENV` will list current variables and their values [CONTRIBUTING.md:82-84]().
- **Version Management**: The current version is tracked in the `VERSION` file, specifying `HIP_VERSION_MAJOR`, `HIP_VERSION_MINOR`, and `HIP_VERSION_PATCH` [VERSION:1-6]().

**Sources:** [CONTRIBUTING.md:52-85](), [VERSION:1-6]()

---

## Repository Status Note

**Important**: Issue tracking for HIP has moved to the [rocm-systems Issues](https://github.com/ROCm/rocm-systems/issues) tab. When filing issues, they should be labeled accordingly to ensure they receive proper attention from the HIP maintainers [CONTRIBUTING.md:8-9]().

**Sources:** [CONTRIBUTING.md:7-9]()

---

