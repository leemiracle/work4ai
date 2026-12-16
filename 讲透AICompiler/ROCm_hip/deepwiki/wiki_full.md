# Page: Overview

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

# Page: HIP Runtime API

# HIP Runtime API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/deprecated_api_list.rst](docs/reference/deprecated_api_list.rst)
- [include/hip/device_functions.h](include/hip/device_functions.h)
- [include/hip/driver_types.h](include/hip/driver_types.h)
- [include/hip/hip_common.h](include/hip/hip_common.h)
- [include/hip/hip_complex.h](include/hip/hip_complex.h)
- [include/hip/hip_runtime.h](include/hip/hip_runtime.h)
- [include/hip/hip_runtime_api.h](include/hip/hip_runtime_api.h)
- [include/hip/library_types.h](include/hip/library_types.h)
- [include/hip/math_functions.h](include/hip/math_functions.h)
- [include/hip/texture_types.h](include/hip/texture_types.h)

</details>



## Purpose and Scope

The HIP Runtime API is the core C programming interface for GPU operations in HIP. It provides a unified API surface that abstracts over AMD and NVIDIA GPU platforms, enabling developers to write portable GPU code. This API is defined primarily in the header file [include/hip/hip_runtime_api.h:9-13]() and is designed to be compilable with standard C compilers without requiring GPU-specific compiler features [include/hip/hip_runtime_api.h:12-13]().

HIP is an extremely thin runtime layer [include/hip/hip_runtime.h:9-12](). On AMD platforms, it typically utilizes the **Compute Language Runtime (CLR)** which provides the `hipamd` implementation.

This document covers the organization and fundamental concepts of the HIP Runtime API. For specific functional areas, see:
- Core types and headers: [Core API Headers and Types](#2.1)
- Memory management APIs: [Memory Management](#2.2)
- Device management APIs: [Device Management](#2.3)
- Kernel execution APIs: [Kernel Execution](#2.4)
- Stream and event management: [Stream and Event Management](#2.5)
- Texture and array system: [Texture and Array System](#2.6)

**Sources:** [include/hip/hip_runtime_api.h:9-32](), [include/hip/hip_runtime.h:7-20]()

## Header File Organization

The HIP Runtime API is organized across multiple header files. `hip_runtime.h` serves as the top-level entry point for kernel developers, including everything in the API plus math builtins and kernel launch macros [include/hip/hip_runtime.h:17-19]().

### Code Entity Relationship Diagram
This diagram maps the natural language categories of the API to the specific header files and code entities that implement them.

```mermaid
graph TB
    subgraph "Primary Entry Points"
        HIP_RUNTIME["hip_runtime.h<br/>Entry for kernel code"]
        RUNTIME_API["hip_runtime_api.h<br/>Entry for host-side C API"]
    end
    
    subgraph "Data Structures & Enums"
        DRIVER_TYPES["driver_types.h<br/>hipArray_t, hip_Memcpy2D"]
        LIB_TYPES["library_types.h<br/>hipDataType"]
        TEX_TYPES["texture_types.h<br/>hipTextureObject_t"]
        VEC_TYPES["hip_vector_types.h<br/>float4, int2, etc."]
    end
    
    subgraph "Backend Infrastructure"
        AMD_DETAIL["amd_detail/amd_hip_runtime.h"]
        NV_DETAIL["nvidia_detail/nvidia_hip_runtime.h"]
        HIP_COMMON["hip_common.h<br/>Platform macros"]
    end

    HIP_RUNTIME --> RUNTIME_API
    HIP_RUNTIME --> VEC_TYPES
    HIP_RUNTIME --> LIB_TYPES
    
    RUNTIME_API --> HIP_COMMON
    RUNTIME_API --> DRIVER_TYPES
    
    DRIVER_TYPES --> TEX_TYPES
    
    HIP_RUNTIME --"Platform Selection"--> AMD_DETAIL
    HIP_RUNTIME --"Platform Selection"--> NV_DETAIL
```

| Header File | Purpose | Key Contents |
|-------------|---------|--------------|
| `hip_runtime_api.h` | Main C API | `hipMalloc`, `hipFree`, `hipGetDeviceProperties` [include/hip/hip_runtime_api.h:11]() |
| `driver_types.h` | Core types | `hipArray_t`, `hipChannelFormatDesc`, `hip_Memcpy2D` [include/hip/driver_types.h:30-116]() |
| `library_types.h` | Library enums | `hipDataType` (e.g., `HIP_R_32F`, `HIP_R_16BF`) [include/hip/library_types.h:16-54]() |
| `texture_types.h` | Texture system | `hipTextureObject_t`, `textureReference`, `hipTextureDesc` [include/hip/texture_types.h:54-112]() |
| `hip_common.h` | Platform detection | `__HIP_PLATFORM_AMD__`, `__HIP_PLATFORM_NVIDIA__` [include/hip/hip_common.h:17-33]() |

**Sources:** [include/hip/hip_runtime.h:17-53](), [include/hip/hip_runtime_api.h:29-32](), [include/hip/driver_types.h:30-133](), [include/hip/library_types.h:16-54](), [include/hip/hip_common.h:7-40]()

## Platform Abstraction Architecture

HIP implements a "thin" runtime layer [include/hip/hip_runtime.h:9](). The platform selection occurs at compile time based on defined platform macros. The `hip_common.h` header contains logic to auto-enable these based on the compiler environment (e.g., `__clang__` with `__HIP__` enables `__HIP_PLATFORM_AMD__`) [include/hip/hip_common.h:17-21]().

```mermaid
graph TD
    APP["HIP Application Code"]
    
    subgraph "Abstraction Layer (hip_common.h)"
        IF_AMD{"#if defined<br/>(__HIP_PLATFORM_AMD__)"}
        IF_NV{"#if defined<br/>(__HIP_PLATFORM_NVIDIA__)"}
    end
    
    subgraph "Implementations"
        AMD_BACKEND["AMD ROCm Backend<br/>(amd_detail/ headers)"]
        NV_BACKEND["NVIDIA CUDA Backend<br/>(nvidia_detail/ headers)"]
    end
    
    APP --> IF_AMD
    APP --> IF_NV
    
    IF_AMD -->|"True"| AMD_BACKEND
    IF_NV -->|"True"| NV_BACKEND
```

The system requires exactly one platform to be defined: `__HIP_PLATFORM_AMD__` or `__HIP_PLATFORM_NVIDIA__` [include/hip/hip_runtime.h:40-46]().

**Sources:** [include/hip/hip_runtime.h:40-46](), [include/hip/hip_common.h:14-33](), [include/hip/library_types.h:14-66]()

## Core Data Structures

### Device Properties
The `hipDeviceProp_t` structure (aliased to `hipDeviceProp_tR0600`) is the primary way to query hardware capabilities [include/hip/hip_runtime_api.h:87-95]().

| Field | Description |
|-------|-------------|
| `name` | Device name string [include/hip/hip_runtime_api.h:96]() |
| `totalGlobalMem` | Size of global memory in bytes [include/hip/hip_runtime_api.h:100]() |
| `warpSize` | Number of threads in a wavefront/warp [include/hip/hip_runtime_api.h:103]() |
| `multiProcessorCount` | Number of Compute Units (CUs) or SMs [include/hip/hip_runtime_api.h:124-127]() |
| `major`/`minor` | Compute capability version [include/hip/hip_runtime_api.h:112-116]() |

### Device Architecture Flags
The `hipDeviceArch_t` structure provides bit-fields to check for specific hardware features [include/hip/hip_runtime_api.h:49-78]().

- **Atomics**: `hasGlobalInt32Atomics`, `hasSharedInt64Atomics`, etc. [include/hip/hip_runtime_api.h:51-60]()
- **Warp Ops**: `hasWarpVote`, `hasWarpShuffle` [include/hip/hip_runtime_api.h:65-67]()
- **Misc**: `hasDynamicParallelism`, `has3dGrid` [include/hip/hip_runtime_api.h:76-77]()

**Sources:** [include/hip/hip_runtime_api.h:49-130]()

## Error Handling

HIP functions return integer error codes. While `hip_runtime_api.h` defines a few basic codes as an anonymous enum, the full `hipError_t` is typically provided by the backend implementation [include/hip/hip_runtime_api.h:33-38]().

Common basic codes:
- `HIP_SUCCESS` (0) [include/hip/hip_runtime_api.h:34]()
- `HIP_ERROR_INVALID_VALUE` [include/hip/hip_runtime_api.h:35]()
- `HIP_ERROR_NOT_INITIALIZED` [include/hip/hip_runtime_api.h:36]()
- `HIP_ERROR_LAUNCH_OUT_OF_RESOURCES` [include/hip/hip_runtime_api.h:37]()

**Sources:** [include/hip/hip_runtime_api.h:33-38]()

## Texture and Array System

The texture system is based on opaque handles and descriptors. Note that many legacy texture reference APIs are now **deprecated** [docs/reference/deprecated_api_list.rst:16-60]().

### Texture Entity Mapping
This diagram shows how different code entities relate to form the texture system.

```mermaid
graph LR
    subgraph "Memory Source"
        H_ARRAY["hipArray_t<br/>(driver_types.h)"]
        H_MIPMAP["hipMipmappedArray_t<br/>(driver_types.h)"]
    end
    
    subgraph "Configuration"
        H_CHAN["hipChannelFormatDesc<br/>(driver_types.h)"]
        H_TEX_DESC["hipTextureDesc<br/>(texture_types.h)"]
    end
    
    subgraph "Runtime Object"
        H_TEX_OBJ["hipTextureObject_t<br/>(texture_types.h)"]
    end

    H_ARRAY --> H_TEX_OBJ
    H_MIPMAP --> H_TEX_OBJ
    H_CHAN --> H_TEX_OBJ
    H_TEX_DESC --> H_TEX_OBJ
```

- **Address Modes**: `hipAddressModeWrap`, `hipAddressModeClamp`, etc. [include/hip/texture_types.h:59-64]()
- **Filter Modes**: `hipFilterModePoint`, `hipFilterModeLinear` [include/hip/texture_types.h:69]()
- **Read Modes**: `hipReadModeElementType`, `hipReadModeNormalizedFloat` [include/hip/texture_types.h:74]()

**Sources:** [include/hip/driver_types.h:59-133](), [include/hip/texture_types.h:54-112]()

## Deprecation Notice

As of ROCm 6.1.0, several APIs are flagged for deprecation, particularly:
- **Texture Management**: `hipBindTexture`, `hipTexRefSetAddress`, `hipGetTextureReference` [docs/reference/deprecated_api_list.rst:51-103]()
- **Context API**: `hipCtxCreate`, `hipCtxPushCurrent` (in favor of `hipSetDevice`) [docs/reference/deprecated_api_list.rst:150-160]()
- **Legacy Malloc**: `hipMallocHost` (replaced by `hipHostAlloc`) [docs/reference/deprecated_api_list.rst:119-122]()

**Sources:** [docs/reference/deprecated_api_list.rst:13-177]()

---

# Page: Core API Headers and Types

# Core API Headers and Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/deprecated_api_list.rst](docs/reference/deprecated_api_list.rst)
- [docs/reference/hip_runtime_api/global_defines_enums_structs_files.rst](docs/reference/hip_runtime_api/global_defines_enums_structs_files.rst)
- [docs/reference/hip_runtime_api_reference.rst](docs/reference/hip_runtime_api_reference.rst)
- [include/hip/device_functions.h](include/hip/device_functions.h)
- [include/hip/driver_types.h](include/hip/driver_types.h)
- [include/hip/hip_common.h](include/hip/hip_common.h)
- [include/hip/hip_complex.h](include/hip/hip_complex.h)
- [include/hip/hip_runtime.h](include/hip/hip_runtime.h)
- [include/hip/hip_runtime_api.h](include/hip/hip_runtime_api.h)
- [include/hip/library_types.h](include/hip/library_types.h)
- [include/hip/math_functions.h](include/hip/math_functions.h)
- [include/hip/texture_types.h](include/hip/texture_types.h)

</details>



## Purpose and Scope

This document describes the fundamental header files and data types that form the foundation of the HIP programming interface. These headers define the public API surface for GPU operations, including error codes, device properties, memory types, and resource descriptors. Application developers include these headers to access HIP functionality.

For information about extended kernel launch APIs, see [Extended Kernel Launch APIs](#5.2). For runtime compilation types, see [Runtime Compilation (HIPRTC)](#5.1). For build system integration, see [Building with HIP](#3).

## Header File Organization

The HIP API is organized into several core header files that provide different levels of functionality. The primary entry point for most applications is `hip_runtime.h`.

### Primary Include Hierarchy

```mermaid
graph TB
    APP["Application Code"]
    
    RUNTIME["hip_runtime.h<br/>Complete Runtime Interface"]
    RUNTIME_API["hip_runtime_api.h<br/>C API Definitions"]
    DRIVER["driver_types.h<br/>Driver Types"]
    COMMON["hip_common.h<br/>Platform Macros"]
    LIBRARY["library_types.h<br/>Library Data Types"]
    LINKER["linker_types.h<br/>JIT Linker Types"]
    MATH["math_functions.h<br/>Device Math Intrinsics"]
    VECTOR["hip_vector_types.h<br/>Built-in Vector Types"]
    
    APP --> RUNTIME
    RUNTIME --> RUNTIME_API
    RUNTIME --> LIBRARY
    RUNTIME --> MATH
    RUNTIME --> VECTOR
    RUNTIME_API --> COMMON
    RUNTIME_API --> LINKER
    DRIVER --> COMMON
    LIBRARY --> COMMON
    
    subgraph "Platform Routing"
        AMD_RUNTIME["amd_detail/amd_hip_runtime.h"]
        NVIDIA_RUNTIME["nvidia_detail/nvidia_hip_runtime.h"]
        
        RUNTIME -.AMD.-> AMD_RUNTIME
        RUNTIME -.NVIDIA.-> NVIDIA_RUNTIME
    end
    
    style RUNTIME fill:#f9f9f9,stroke:#333,stroke-width:2px
    style RUNTIME_API fill:#f9f9f9,stroke:#333,stroke-width:2px
    style COMMON fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Header Responsibilities:**
- `hip_runtime.h`: Top-level header that includes the complete runtime interface including math builtins and kernel launch macros [include/hip/hip_runtime.h:17-53]().
- `hip_runtime_api.h`: Pure C header defining the HIP API function signatures. It can be compiled with a standard compiler [include/hip/hip_runtime_api.h:9-13]().
- `driver_types.h`: Data types for driver-level operations such as arrays, textures, and resource descriptors [include/hip/driver_types.h:24-28]().
- `hip_common.h`: Common code included at the start of every HIP file. It handles platform detection and architecture capability flags [include/hip/hip_common.h:14-21]().
- `library_types.h`: Data type enumerations (e.g., `hipDataType`) for library interoperability [include/hip/library_types.h:16-54]().

Sources: [include/hip/hip_runtime.h:1-55](), [include/hip/hip_runtime_api.h:1-32](), [include/hip/driver_types.h:1-28](), [include/hip/hip_common.h:1-85](), [include/hip/library_types.h:1-69]()

## Platform Abstraction Mechanism

HIP achieves portability through preprocessor macros that route compilation to platform-specific implementations.

```mermaid
graph LR
    SOURCE["Application Source"]
    
    DETECT["Platform Detection Logic<br/>hip_common.h"]
    
    AMD_MACRO["__HIP_PLATFORM_AMD__"]
    NVIDIA_MACRO["__HIP_PLATFORM_NVIDIA__"]
    
    AMD_IMPL["AMD Backend<br/>amd_detail/"]
    NVIDIA_IMPL["NVIDIA Backend<br/>nvidia_detail/"]
    
    ERROR["#error<br/>Must define exactly one platform"]
    
    SOURCE --> DETECT
    DETECT --> AMD_MACRO
    DETECT --> NVIDIA_MACRO
    AMD_MACRO --> AMD_IMPL
    NVIDIA_MACRO --> NVIDIA_IMPL
    DETECT -.neither or both.-> ERROR
    
    style ERROR stroke:#cc0000,stroke-width:2px
```

### Platform Detection Logic

The `hip_common.h` header automatically defines platform macros based on the compiler environment:

| Compiler | Platform Macro | Description |
|----------|----------------|-------------|
| HIP-Clang (`__clang__ && __HIP__`) | `__HIP_PLATFORM_AMD__` | AMD ROCm backend [include/hip/hip_common.h:17-21]() |
| NVCC (`__NVCC__`) | `__HIP_PLATFORM_NVIDIA__` | NVIDIA CUDA backend [include/hip/hip_common.h:24-27]() |
| Clang CUDA (`__CUDA__ && !__HIP__`) | `__HIP_PLATFORM_NVIDIA__` | NVIDIA via Clang [include/hip/hip_common.h:24-27]() |

**Conditional Compilation Pattern:**
Headers like `hip_runtime.h` use this pattern to include backend-specific detail headers:
```cpp
#if defined(__HIP_PLATFORM_AMD__) && !defined(__HIP_PLATFORM_NVIDIA__)
#include <hip/amd_detail/amd_hip_runtime.h>
#elif !defined(__HIP_PLATFORM_AMD__) && defined(__HIP_PLATFORM_NVIDIA__)
#include <hip/nvidia_detail/nvidia_hip_runtime.h>
#else
#error ("Must define exactly one of __HIP_PLATFORM_AMD__ or __HIP_PLATFORM_NVIDIA__");
#endif
```
Sources: [include/hip/hip_runtime.h:40-46](), [include/hip/hip_common.h:15-33](), [include/hip/library_types.h:62-66]()

## Error Types and Codes

HIP uses an integer-based error system where `0` indicates success.

| Error Name | Value | Description |
|------------|-------|-------------|
| `HIP_SUCCESS` | 0 | The operation was successful [include/hip/hip_runtime_api.h:34]() |
| `HIP_ERROR_INVALID_VALUE` | 1 | One or more of the parameters passed to the API is/are invalid [include/hip/hip_runtime_api.h:35]() |
| `HIP_ERROR_NOT_INITIALIZED` | 2 | The HIP runtime was not initialized [include/hip/hip_runtime_api.h:36]() |
| `HIP_ERROR_LAUNCH_OUT_OF_RESOURCES` | 3 | The kernel launch failed due to insufficient resources [include/hip/hip_runtime_api.h:37]() |

Sources: [include/hip/hip_runtime_api.h:33-38]()

## Device Properties and Capabilities

### hipDeviceProp_t Structure

The `hipDeviceProp_t` structure contains comprehensive information about GPU device capabilities. Applications query this structure using `hipGetDeviceProperties()` (aliased to `hipGetDevicePropertiesR0600`).

```mermaid
graph TB
    DEVPROP["hipDeviceProp_t Structure"]
    
    subgraph "Identity"
        NAME["name[256]<br/>Device name string"]
        UUID["uuid: hipUUID<br/>Device UUID"]
        LUID["luid[8]<br/>Windows LUID"]
    end
    
    subgraph "Memory Hierarchy"
        GLOBAL["totalGlobalMem<br/>Global memory size"]
        SHARED["sharedMemPerBlock<br/>Shared memory per block"]
        CONST["totalConstMem<br/>Constant memory size"]
        PITCH["memPitch<br/>Max pitch for copies"]
    end
    
    subgraph "Execution Limits"
        THREADS["maxThreadsPerBlock<br/>Max threads per block"]
        THREADDIM["maxThreadsDim[3]<br/>Max threads per dimension"]
        GRIDDIM["maxGridSize[3]<br/>Max grid dimensions"]
        WARP["warpSize<br/>Warp/wavefront size"]
    end
    
    subgraph "Compute Capability"
        MAJOR["major<br/>Major compute version"]
        MINOR["minor<br/>Minor compute version"]
        ARCH["arch: hipDeviceArch_t<br/>Feature flags"]
    end
    
    DEVPROP --> NAME
    DEVPROP --> GLOBAL
    DEVPROP --> THREADS
    DEVPROP --> MAJOR
```

**Key Fields:**
- `name`: Device name [include/hip/hip_runtime_api.h:96]().
- `totalGlobalMem`: Size of global memory region in bytes [include/hip/hip_runtime_api.h:100]().
- `warpSize`: Warp size (e.g., 32 or 64) [include/hip/hip_runtime_api.h:103]().
- `major`/`minor`: Compute capability versions. For example, major 11 corresponds to RDNA3 [include/hip/hip_runtime_api.h:112-120]().
- `multiProcessorCount`: Number of Compute Units (CUs) or Workgroup Processors (WGPs) [include/hip/hip_runtime_api.h:124-127]().

Sources: [include/hip/hip_runtime_api.h:95-153]()

### hipDeviceArch_t Architecture Flags

The `hipDeviceArch_t` structure provides bit flags indicating supported architectural features for kernels to query:

| Feature Flag | Description |
|--------------|-------------|
| `hasGlobalInt32Atomics` | 32-bit integer atomics for global memory [include/hip/hip_runtime_api.h:51]() |
| `hasSharedFloatAtomicExch` | 32-bit float atomic exchange for shared memory [include/hip/hip_runtime_api.h:54]() |
| `hasDoubles` | Double-precision floating point support [include/hip/hip_runtime_api.h:62]() |
| `hasWarpShuffle` | Warp shuffle operations (`__shfl_*`) [include/hip/hip_runtime_api.h:67]() |
| `has3dGrid` | Grid and group dimensions are 3D [include/hip/hip_runtime_api.h:76]() |

Sources: [include/hip/hip_runtime_api.h:49-78]()

## Array and Texture Types

### Array Descriptors

The `driver_types.h` header defines structures for managing GPU arrays used in texture and surface operations.

- `hipArray_t`: Opaque handle to a HIP array [include/hip/driver_types.h:59]().
- `HIP_ARRAY_DESCRIPTOR`: Describes a 2D array (Width, Height, Format, NumChannels) [include/hip/driver_types.h:77-82]().
- `HIP_ARRAY3D_DESCRIPTOR`: Describes a 3D array including Depth and Flags [include/hip/driver_types.h:87-94]().

### Texture Objects and References

HIP supports both the modern object-based texture API and the legacy reference-based API.

- `hipTextureObject_t`: An opaque value representing a texture object [include/hip/texture_types.h:54]().
- `textureReference`: A structure containing configuration for legacy texture binding, including `addressMode`, `filterMode`, and `channelDesc` [include/hip/texture_types.h:79-95]().
- `hipTextureDesc`: Descriptor used to create texture objects [include/hip/texture_types.h:100-112]().

**Address and Filter Modes:**
- `hipTextureAddressMode`: Defines how out-of-range coordinates are handled (`Wrap`, `Clamp`, `Mirror`, `Border`) [include/hip/texture_types.h:59-64]().
- `hipTextureFilterMode`: Defines interpolation (`Point`, `Linear`) [include/hip/texture_types.h:69]().

Sources: [include/hip/driver_types.h:59-94](), [include/hip/texture_types.h:53-112]()

## Library Data Types

The `library_types.h` header defines standard enumerations for numerical data types used across various ROCm libraries.

| Enum Constant | Description |
|---------------|-------------|
| `HIP_R_32F` | 32-bit real float [include/hip/library_types.h:17]() |
| `HIP_R_16F` | 16-bit real float [include/hip/library_types.h:19]() |
| `HIP_R_16BF` | 16-bit real BFloat16 [include/hip/library_types.h:31]() |
| `HIP_C_32F` | 32-bit complex float [include/hip/library_types.h:21]() |
| `HIP_R_8F_E4M3` | 8-bit float (E4M3) [include/hip/library_types.h:45]() |

Sources: [include/hip/library_types.h:16-54]()

## Deprecated Features

Several legacy APIs, particularly in texture and context management, are marked for deprecation to encourage migration to modern interfaces.

- **Texture References**: Functions like `hipBindTexture` and `hipGetTextureReference` are deprecated in favor of texture objects [docs/reference/deprecated_api_list.rst:51-60](), [docs/reference/deprecated_api_list.rst:99-103]().
- **Context Management**: Driver-style context APIs (e.g., `hipCtxCreate`, `hipCtxPushCurrent`) are deprecated in favor of `hipSetDevice` and the stream-based API [docs/reference/deprecated_api_list.rst:156-160]().
- **Memory Allocation**: `hipMallocHost` and `hipMemAllocHost` are replaced by `hipHostAlloc` [docs/reference/deprecated_api_list.rst:119-122]().

Sources: [docs/reference/deprecated_api_list.rst:1-177]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/how-to/hip_runtime_api/initialization.rst](docs/how-to/hip_runtime_api/initialization.rst)
- [docs/how-to/hip_runtime_api/memory_management/coherence_control.rst](docs/how-to/hip_runtime_api/memory_management/coherence_control.rst)
- [docs/how-to/hip_runtime_api/memory_management/device_memory.rst](docs/how-to/hip_runtime_api/memory_management/device_memory.rst)
- [docs/how-to/hip_runtime_api/memory_management/stream_ordered_allocator.rst](docs/how-to/hip_runtime_api/memory_management/stream_ordered_allocator.rst)
- [docs/how-to/hip_runtime_api/memory_management/unified_memory.rst](docs/how-to/hip_runtime_api/memory_management/unified_memory.rst)
- [docs/how-to/hip_runtime_api/memory_management/virtual_memory.rst](docs/how-to/hip_runtime_api/memory_management/virtual_memory.rst)
- [docs/how-to/hip_runtime_api/multi_device.rst](docs/how-to/hip_runtime_api/multi_device.rst)
- [docs/reference/deprecated_api_list.rst](docs/reference/deprecated_api_list.rst)
- [docs/tools/example_codes/dynamic_unified_memory.hip](docs/tools/example_codes/dynamic_unified_memory.hip)
- [docs/tools/example_codes/explicit_memory.hip](docs/tools/example_codes/explicit_memory.hip)
- [docs/tools/example_codes/kernel_memory_allocation.hip](docs/tools/example_codes/kernel_memory_allocation.hip)
- [include/hip/driver_types.h](include/hip/driver_types.h)
- [include/hip/hip_runtime_api.h](include/hip/hip_runtime_api.h)

</details>



This page documents the memory management functionality in the HIP (Heterogeneous-compute Interface for Portability) runtime API. It covers memory allocation, deallocation, transfer operations, memory types, pointer attributes, unified memory, virtual memory, and stream-ordered allocators.

## Memory Architecture Overview

HIP provides a memory management model that follows CUDA's design principles, allowing code to be portable between AMD and NVIDIA platforms. The memory model involves distinct memory spaces with operations for allocation, transfer, and synchronization.

```mermaid
flowchart TD
    subgraph "Host_System [Host System]"
        A["Host_Memory [Host Memory]"]
        B["Pageable_Memory [Pageable Memory]"]
        C["Pinned_Memory [Pinned Memory]"]
        A --- B
        A --- C
    end

    subgraph "GPU_Device [GPU Device]"
        D["Device_Global_Memory [Device Global Memory]"]
        E["Texture_Memory [Texture Memory]"]
        F["Constant_Memory [Constant Memory]"]
        G["Shared_Memory [Shared Memory]"]
        H["Local_Memory [Local Memory]"]
        D --- E
        D --- F
        D --- G
        D --- H
    end

    C <-->|"hipMemcpy"| D
    B <-->|"hipMemcpy (slower)"| D
    C <-->|"hipHostRegister"| D
```

Sources: [include/hip/hip_runtime_api.h:1-13](), [include/hip/driver_types.h:1-15](), [docs/how-to/hip_runtime_api/memory_management/device_memory.rst:12-27]()

## Memory Types

HIP defines different memory types that determine the physical location and access characteristics of memory. These types are defined in the `hipMemoryType` enum:

```mermaid
classDiagram
    class hipMemoryType {
        <<enumeration>>
        hipMemoryTypeUnregistered : 0
        hipMemoryTypeHost : 1
        hipMemoryTypeDevice : 2
        hipMemoryTypeManaged : 3
        hipMemoryTypeArray : 10
        hipMemoryTypeUnified : 11
    }
```

| Memory Type | Value | Description |
|-------------|-------|-------------|
| `hipMemoryTypeUnregistered` | 0 | Regular, unregistered memory |
| `hipMemoryTypeHost` | 1 | Memory physically located on the host |
| `hipMemoryTypeDevice` | 2 | Memory physically located on the device |
| `hipMemoryTypeManaged` | 3 | Managed memory automatically managed by the unified memory system |
| `hipMemoryTypeArray` | 10 | Array memory physically located on the device |
| `hipMemoryTypeUnified` | 11 | Memory in the unified address space |

Sources: [include/hip/driver_types.h:358-371]()

## Memory Allocation Functions

HIP provides several functions for allocating memory on both host and device.

### Device Memory Allocation

| Function | Description |
|----------|-------------|
| `hipMalloc` | Allocates linear memory on the device and returns a pointer |
| `hipMallocPitch` | Allocates pitched 2D memory on the device with padding for optimal access |
| `hipMalloc3D` | Allocates 3D memory on the device |
| `hipMallocArray` | Allocates a `hipArray_t` on the device |
| `hipMalloc3DArray` | Allocates a 3D array on the device |

Example usage of `hipMalloc` from [docs/tools/example_codes/explicit_memory.hip:37-39]():
```cpp
HIP_CHECK(hipMalloc(&d_a, sizeof(*d_a)));
HIP_CHECK(hipMalloc(&d_b, sizeof(*d_b)));
HIP_CHECK(hipMalloc(&d_c, sizeof(*d_c)));
```

In-kernel allocation is also supported via `new` and `malloc`, which allocate memory visible to threads in the kernel. Memory allocated within a kernel must be freed within a kernel using `delete` or `free` [docs/how-to/hip_runtime_api/memory_management/device_memory.rst:50-61]().

Sources: [include/hip/hip_runtime_api.h:87-105](), [docs/how-to/hip_runtime_api/memory_management/device_memory.rst:41-56](), [docs/tools/example_codes/explicit_memory.hip:37-39](), [docs/tools/example_codes/kernel_memory_allocation.hip:25-45]()

### Host Memory Allocation

| Function | Description |
|----------|-------------|
| `hipHostMalloc` | Allocates pinned (page-locked) host memory accessible to the device |
| `hipHostAlloc` | Modern replacement for `hipMallocHost`, allocates pinned memory with flags |
| `hipMallocHost` | **Deprecated**: Use `hipHostAlloc` instead |

`hipHostMalloc` support flags such as `hipHostMallocDefault`, `hipHostMallocPortable`, and `hipHostMallocMapped` [docs/how-to/hip_runtime_api/memory_management/coherence_control.rst:81-88]().

Sources: [docs/reference/deprecated_api_list.rst:119-123](), [docs/how-to/hip_runtime_api/memory_management/coherence_control.rst:81-88]()

## Memory Transfer Functions

HIP provides functions for data transfer between host and device memory.

### Basic Memory Copy Operations

The `hipMemcpy` function copies data between host and device or between device locations:
```cpp
hipError_t hipMemcpy(void* dst, const void* src, size_t sizeBytes, hipMemcpyKind kind);
```

The `hipMemcpyKind` enum specifies the direction:
* `hipMemcpyHostToHost` (0)
* `hipMemcpyHostToDevice` (1)
* `hipMemcpyDeviceToHost` (2)
* `hipMemcpyDeviceToDevice` (3)
* `hipMemcpyDefault` (4): Runtime determines direction based on pointer attributes.

Sources: [include/hip/driver_types.h:373-381](), [docs/tools/example_codes/explicit_memory.hip:42-49]()

### 2D and 3D Memory Copy Operations

For multi-dimensional structures, HIP uses descriptors:
* **2D Copy**: Uses `hip_Memcpy2D` structure containing `srcPitch`, `dstPitch`, `WidthInBytes`, and `Height` [include/hip/driver_types.h:99-116]().
* **3D Copy**: Uses `hipMemcpy3DParms` [include/hip/driver_types.h:411-420]().

Sources: [include/hip/driver_types.h:99-116](), [include/hip/driver_types.h:411-420]()

## Unified and Managed Memory

Unified memory provides a single address space accessible from both CPU and GPU. Managed memory is an extension where HIP migrates data between device and system memory via page faults [docs/how-to/hip_runtime_api/memory_management/unified_memory.rst:55-67]().

```mermaid
flowchart TD
    A["hipMallocManaged"] --> B["Managed Memory Allocation"]
    B --> C{Page Fault?}
    C -- Yes --> D["HMM / Driver Migrates Page"]
    C -- No --> E["Local Access"]
    D --> E
```

### System Requirements for Managed Memory
* **AMD GPUs**: Vega series and newer (GCN5, RDNA, CDNA) [docs/how-to/hip_runtime_api/memory_management/unified_memory.rst:112-138]().
* **Environment**: `HSA_XNACK=1` must be set for demand-driven migration [docs/how-to/hip_runtime_api/memory_management/unified_memory.rst:104-111]().
* **Linux Kernel**: Requires Heterogeneous Memory Management (HMM) support for `malloc`/`new` to work as managed memory on CDNA2+ architectures [docs/how-to/hip_runtime_api/memory_management/unified_memory.rst:112-138]().

Sources: [docs/how-to/hip_runtime_api/memory_management/unified_memory.rst:12-35](), [docs/how-to/hip_runtime_api/memory_management/unified_memory.rst:96-111](), [docs/tools/example_codes/dynamic_unified_memory.hip:32-34]()

## Virtual Memory Management (VMM)

VMM allows applications to separate address reservation from physical memory allocation, enabling resizing without `memcpy` [docs/how-to/hip_runtime_api/memory_management/virtual_memory.rst:15-27]().

| VMM Function | Description |
|--------------|-------------|
| `hipMemCreate` | Allocates physical memory [docs/how-to/hip_runtime_api/memory_management/virtual_memory.rst:68-79]() |
| `hipMemAddressReserve` | Reserves a virtual address range [docs/how-to/hip_runtime_api/memory_management/virtual_memory.rst:118-125]() |
| `hipMemMap` | Maps physical memory to a virtual address [docs/how-to/hip_runtime_api/memory_management/virtual_memory.rst:125-130]() |
| `hipMemSetAccess` | Sets access permissions (e.g., Read/Write) [docs/how-to/hip_runtime_api/memory_management/virtual_memory.rst:137-150]() |

Sources: [docs/how-to/hip_runtime_api/memory_management/virtual_memory.rst:34-42](), [docs/how-to/hip_runtime_api/memory_management/virtual_memory.rst:68-86](), [docs/how-to/hip_runtime_api/memory_management/virtual_memory.rst:115-130]()

## Stream Ordered Memory Allocator (SOMA)

SOMA provides asynchronous allocation and deallocation with stream-ordering semantics to prevent use-before-allocation or use-after-free errors [docs/how-to/hip_runtime_api/memory_management/stream_ordered_allocator.rst:11-12]().

* **Allocation**: `hipMallocAsync(ptr, size, stream)` [docs/how-to/hip_runtime_api/memory_management/stream_ordered_allocator.rst:29-32]()
* **Deallocation**: `hipFreeAsync(ptr, stream)` [docs/how-to/hip_runtime_api/memory_management/stream_ordered_allocator.rst:32-33]()
* **Memory Pools**: Managed via `hipMemPoolCreate` and attributes like `hipMemPoolAttrReleaseThreshold` [docs/how-to/hip_runtime_api/memory_management/stream_ordered_allocator.rst:62-74]().

Sources: [docs/how-to/hip_runtime_api/memory_management/stream_ordered_allocator.rst:11-33](), [docs/how-to/hip_runtime_api/memory_management/stream_ordered_allocator.rst:71-79]()

## Coherence Control

HIP supports different coherence models for host and device memory visibility [docs/how-to/hip_runtime_api/memory_management/coherence_control.rst:12-28]().

| Coherence Type | Visibility | Performance |
|----------------|------------|-------------|
| **Coarse-grained** | Only after sync (e.g., `hipDeviceSynchronize`) | High bandwidth, utilizes L2 cache [docs/how-to/hip_runtime_api/memory_management/coherence_control.rst:142-147]() |
| **Fine-grained** | Immediate visibility across system | Lower bandwidth, bypasses L2 or uses protocols [docs/how-to/hip_runtime_api/memory_management/coherence_control.rst:148-153]() |

Sources: [docs/how-to/hip_runtime_api/memory_management/coherence_control.rst:12-28](), [docs/how-to/hip_runtime_api/memory_management/coherence_control.rst:142-157]()

## Pointer Attributes

The `hipPointerGetAttributes` function retrieves metadata for any HIP pointer into a `hipPointerAttribute_t` structure [include/hip/driver_types.h:543-544]().

```mermaid
classDiagram
    class hipPointerAttribute_t {
        +hipMemoryType type
        +int device
        +void* devicePointer
        +void* hostPointer
        +int isManaged
        +unsigned int allocationFlags
    }
    class PointerQuery {
        +hipPointerGetAttributes(hipPointerAttribute_t* attributes, const void* ptr)
    }
    PointerQuery ..> hipPointerAttribute_t : Populates
```

Sources: [include/hip/driver_types.h:514-544]()

## Deprecated Memory APIs

| Deprecated Function | Replacement | Version |
|---------------------|-------------|---------|
| `hipMallocHost` | `hipHostAlloc` | ROCm 3.1.0 [docs/reference/deprecated_api_list.rst:119-120]() |
| `hipMemAllocHost` | `hipHostAlloc` | ROCm 3.1.0 [docs/reference/deprecated_api_list.rst:121-122]() |
| `hipBindTexture` | Texture Objects | ROCm 3.8.0 [docs/reference/deprecated_api_list.rst:99]() |
| `hipCtxCreate` | `hipSetDevice` | ROCm 1.9.0 [docs/reference/deprecated_api_list.rst:141-155]() |

Sources: [docs/reference/deprecated_api_list.rst:119-123](), [docs/reference/deprecated_api_list.rst:91-106](), [docs/reference/deprecated_api_list.rst:141-155]()

---

# Page: Device Management

# Device Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/how-to/hipDeviceProperties.rst](docs/how-to/hipDeviceProperties.rst)
- [docs/how-to/hip_runtime_api/initialization.rst](docs/how-to/hip_runtime_api/initialization.rst)
- [docs/how-to/hip_runtime_api/memory_management/coherence_control.rst](docs/how-to/hip_runtime_api/memory_management/coherence_control.rst)
- [docs/how-to/hip_runtime_api/memory_management/device_memory.rst](docs/how-to/hip_runtime_api/memory_management/device_memory.rst)
- [docs/how-to/hip_runtime_api/memory_management/stream_ordered_allocator.rst](docs/how-to/hip_runtime_api/memory_management/stream_ordered_allocator.rst)
- [docs/how-to/hip_runtime_api/memory_management/unified_memory.rst](docs/how-to/hip_runtime_api/memory_management/unified_memory.rst)
- [docs/how-to/hip_runtime_api/memory_management/virtual_memory.rst](docs/how-to/hip_runtime_api/memory_management/virtual_memory.rst)
- [docs/how-to/hip_runtime_api/multi_device.rst](docs/how-to/hip_runtime_api/multi_device.rst)
- [docs/reference/deprecated_api_list.rst](docs/reference/deprecated_api_list.rst)
- [docs/tools/example_codes/device_selection.hip](docs/tools/example_codes/device_selection.hip)
- [include/hip/driver_types.h](include/hip/driver_types.h)
- [include/hip/hip_runtime_api.h](include/hip/hip_runtime_api.h)

</details>



## Purpose and Scope

This document explains the HIP API components related to device discovery, properties querying, and device configuration capabilities. These functions enable applications to identify available GPU devices, query their capabilities, select the most appropriate device for specific workloads, and control device behavior during execution. For information on memory operations between devices, see [Memory Management](./2.2) and for details on executing kernels on devices, see [Kernel Execution](./2.4).

## Device Management API Overview

HIP's device management functions provide a comprehensive interface for discovering and controlling GPU devices in a platform-independent manner, working consistently across both AMD and NVIDIA hardware.

Title: Device Management API Functional Groups
```mermaid
flowchart TD
    subgraph "Device Discovery"
        D1["hipGetDeviceCount()"] 
        D2["hipGetDevice()"]
        D3["hipSetDevice()"]
        D4["hipChooseDevice()"]
    end
    
    subgraph "Device Properties"
        P1["hipGetDeviceProperties()"]
        P2["hipDeviceGetAttribute()"]
    end
    
    subgraph "Device Control"
        C1["hipDeviceReset()"]
        C2["hipDeviceSynchronize()"]
        C3["hipSetDeviceFlags()"]
        C4["hipGetDeviceFlags()"]
    end
    
    subgraph "Peer Access"
        PA1["hipDeviceCanAccessPeer()"]
        PA2["hipDeviceEnablePeerAccess()"]
        PA3["hipDeviceDisablePeerAccess()"]
    end
    
    App["Application"] --> D1
    App --> D2
    App --> D3
    App --> P1
    App --> P2
    App --> C1
    App --> C2
    App --> PA1
```

Sources: [include/hip/hip_runtime_api.h:1-13](), [docs/how-to/hip_runtime_api/initialization.rst:59-94]()

## Device Discovery and Selection

The first step in GPU programming with HIP is identifying available devices and selecting the appropriate one for your workload. HIP runtime is initialized automatically on the first API call, but can be manually triggered via `hipInit`.

### Key Functions

| Function | Description |
|----------|-------------|
| `hipGetDeviceCount` | Gets the number of available HIP devices [include/hip/hip_runtime_api.h:50635]() |
| `hipGetDevice` | Returns the device ID of the currently active device [include/hip/hip_runtime_api.h:50625]() |
| `hipSetDevice` | Sets the specified device as the active device for the current thread [docs/how-to/hip_runtime_api/initialization.rst:77-94]() |
| `hipChooseDevice` | Selects a device based on specified criteria [include/hip/hip_runtime_api.h:89]() |
| `hipInit` | Explicitly initializes the HIP runtime [docs/how-to/hip_runtime_api/initialization.rst:35-41]() |

### Typical Device Discovery Workflow

Title: Device Discovery and Initialization Flow
```mermaid
flowchart TD
    A["Application Startup"] --> B["Call hipGetDeviceCount(&count)"]
    B --> C["Iterate through devices (0 to count-1)"]
    C --> D["For each device, call hipGetDeviceProperties(&props, deviceId)"]
    D --> E["Evaluate device capabilities (VRAM, CUs, etc)"]
    E --> F["Select appropriate device"]
    F --> G["Call hipSetDevice(selectedDevice)"]
    G --> H["Begin GPU operations (Allocations, Kernels)"]
```

Sources: [docs/how-to/hip_runtime_api/multi_device.rst:11-45](), [docs/how-to/hip_runtime_api/initialization.rst:56-73]()

## Device Properties

The `hipDeviceProp_t` structure provides comprehensive information about a device's capabilities and limitations, which is crucial for optimizing performance and ensuring compatibility.

### The hipDeviceProp_t Structure

In ROCm 6.0+, `hipDeviceProp_t` is versioned via macros to ensure binary compatibility.

Title: hipDeviceProp_t Code Entity Mapping
```mermaid
classDiagram
    class hipDeviceProp_tR0600 {
        +char name[256]
        +hipUUID uuid
        +size_t totalGlobalMem
        +size_t sharedMemPerBlock
        +int regsPerBlock
        +int warpSize
        +int maxThreadsPerBlock
        +int maxThreadsDim[3]
        +int maxGridSize[3]
        +int clockRate
        +int multiProcessorCount
        +int major
        +int minor
        +int integrated
        +int canMapHostMemory
        +int computeMode
        +size_t l2CacheSize
    }
    hipDeviceProp_tR0600 --|> hipUUID
```

Sources: [include/hip/hip_runtime_api.h:87-153](), [docs/how-to/hipDeviceProperties.rst:32-41]()

### Architectural Features

The `hipDeviceArch_t` structure within `hipDeviceProp_t` provides detailed information about hardware-specific architectural features.

Title: hipDeviceArch_t Feature Flags
```mermaid
classDiagram
    class hipDeviceArch_t {
        +unsigned hasGlobalInt32Atomics
        +unsigned hasSharedInt32Atomics
        +unsigned hasFloatAtomicAdd
        +unsigned hasDoubles
        +unsigned hasWarpVote
        +unsigned hasWarpShuffle
        +unsigned hasThreadFenceSystem
        +unsigned hasSyncThreadsExt
        +unsigned has3dGrid
        +unsigned hasDynamicParallelism
    }
```

Sources: [include/hip/hip_runtime_api.h:49-78]()

### Getting Device Properties

Device properties can be retrieved using `hipGetDeviceProperties`. Note that this is defined as a macro that expands to a versioned implementation:

```c
#define hipGetDeviceProperties hipGetDevicePropertiesR0600
#define hipDeviceProp_t hipDeviceProp_tR0600
```

Sources: [include/hip/hip_runtime_api.h:87-88]()

## Device Attributes

For cases where only specific device characteristics are needed, HIP provides `hipDeviceGetAttribute` to query individual attributes. This is specifically useful for checking Virtual Memory Management (VMM) or Unified Memory support.

### Attribute Query Examples
```cpp
// Check VMM support
int vmm = 0;
hipDeviceGetAttribute(&vmm, hipDeviceAttributeVirtualMemoryManagementSupported, currentDev);

// Check Managed Memory support
int managed = 0;
hipDeviceGetAttribute(&managed, hipDeviceAttributeManagedMemory, currentDev);
```
Sources: [docs/how-to/hip_runtime_api/memory_management/virtual_memory.rst:55-58](), [docs/how-to/hip_runtime_api/memory_management/unified_memory.rst:89-94]()

## Multi-Device Management

In systems with multiple GPUs, HIP allows for explicit control over device selection and peer-to-peer (P2P) communication.

### Peer-to-Peer Access
Peer-to-peer memory access enables one GPU to directly read or write to the memory of another GPU. If not enabled, `hipMemcpy` between devices will fallback to a slower host-side staging buffer.

Title: Multi-Device P2P Workflow
```mermaid
flowchart TD
    A["hipSetDevice(0)"] --> B["hipDeviceCanAccessPeer(&can, 0, 1)"]
    B -->|"can == 1"| C["hipDeviceEnablePeerAccess(1, 0)"]
    C --> D["hipMemcpy(dst_d1, src_d0, size, hipMemcpyDeviceToDevice)"]
    D --> E["hipDeviceDisablePeerAccess(1)"]
    B -->|"can == 0"| F["Fallback to Host Staging (Performance Penalty)"]
```

Sources: [docs/how-to/hip_runtime_api/multi_device.rst:68-80]()

### Coherence Control
HIP manages how memory is visible across different parts of the system (CPU vs GPU).
* **Coarse-grained:** Recommended for bulk data. Visible only after synchronization (e.g., `hipDeviceSynchronize` or `hipStreamSynchronize`).
* **Fine-grained:** Recommended for atomic flags and signals. Coherent even while being modified, typically bypassing L2 cache to ensure immediate visibility.

Sources: [docs/how-to/hip_runtime_api/memory_management/coherence_control.rst:12-28](), [docs/how-to/hip_runtime_api/memory_management/coherence_control.rst:142-157]()

## CDNA Topology and Partitioning
Modern AMD CDNA architectures (like MI300) introduce hierarchical partitioning. A single physical GPU package can be partitioned into multiple logical HIP devices depending on the configuration (SPX, TPX, CPX).

* **CPX (Core Partition):** Each XCC (Accelerated Compute Core) is exposed as an independent HIP device.
* **SPX (Single Partition):** All XCCs form a single logical HIP device.

Sources: [docs/how-to/hipDeviceProperties.rst:83-92](), [docs/how-to/hipDeviceProperties.rst:100-104]()

## Deprecated Context Functions

Since ROCm 1.9.0, CUDA-style "Context" APIs are deprecated. Developers should use the primary Device and Stream APIs (e.g., `hipSetDevice`).

| Deprecated Function | Recommendation |
|---------------------|----------------|
| `hipCtxCreate` | Use `hipSetDevice` |
| `hipCtxPushCurrent` | Use `hipSetDevice` |
| `hipCtxGetCurrent` | Use `hipGetDevice` |
| `hipCtxSynchronize` | Use `hipDeviceSynchronize` |

Sources: [docs/reference/deprecated_api_list.rst:140-177]()

## Example Usage: Multi-Device Kernel Launch

```cpp
int deviceId0 = 0;
int deviceId1 = 1;

// Operations on Device 0
hipSetDevice(deviceId0);
hipMalloc(&data0, size);
kernel<<<grid, block>>>(data0);

// Operations on Device 1
hipSetDevice(deviceId1);
hipMalloc(&data1, size);
kernel<<<grid, block>>>(data1);

// Synchronize both
hipSetDevice(deviceId0);
hipDeviceSynchronize();
hipSetDevice(deviceId1);
hipDeviceSynchronize();
```

Sources: [docs/tools/example_codes/device_selection.hip:47-60]()

---

# Page: Kernel Execution

# Kernel Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/deprecated_api_list.rst](docs/reference/deprecated_api_list.rst)
- [docs/tools/example_codes/calling_global_functions.hip](docs/tools/example_codes/calling_global_functions.hip)
- [docs/tools/example_codes/launch_bounds.hip](docs/tools/example_codes/launch_bounds.hip)
- [include/hip/driver_types.h](include/hip/driver_types.h)
- [include/hip/hip_ext.h](include/hip/hip_ext.h)
- [include/hip/hip_hcc.h](include/hip/hip_hcc.h)
- [include/hip/hip_runtime_api.h](include/hip/hip_runtime_api.h)

</details>



This page documents the mechanisms for launching kernels in the HIP (Heterogeneous-compute Interface for Portability) runtime. It covers the standard triple-angle bracket launch syntax, extended launch APIs for fine-grained control, and the underlying data structures that manage execution configuration and synchronization.

## Kernel Definition and Built-ins

A HIP kernel is a function executed on the GPU, defined using the `__global__` qualifier [docs/tools/example_codes/calling_global_functions.hip:40-40](). These functions are executed across a grid of thread blocks.

### Thread Indexing
Within a kernel, threads identify their position using built-in variables:
*   `threadIdx`: Index of the thread within the block [docs/tools/example_codes/calling_global_functions.hip:25-25]().
*   `blockIdx`: Index of the block within the grid [docs/tools/example_codes/calling_global_functions.hip:25-25]().
*   `blockDim`: Dimensions of the block [docs/tools/example_codes/calling_global_functions.hip:25-25]().
*   `gridDim`: Dimensions of the grid.

### Device Architecture Queries
The `hipDeviceArch_t` structure allows kernels or host code to query hardware capabilities, such as support for 64-bit atomics, warp-cross-lane operations, or 3D grids [include/hip/hip_runtime_api.h:49-78]().

### Launch Bounds
Kernels can be decorated with `__launch_bounds__` to provide the compiler with optimization hints regarding the maximum threads per block and minimum blocks per multiprocessor [docs/tools/example_codes/launch_bounds.hip:41-41]().

Sources: [include/hip/hip_runtime_api.h:49-78](), [docs/tools/example_codes/calling_global_functions.hip:22-31](), [docs/tools/example_codes/launch_bounds.hip:40-42]()

## Execution Configuration

The execution configuration defines the hierarchy of threads. The `dim3` type is used to specify these dimensions [include/hip/hip_ext.h:99-100]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        dim3["struct dim3"]
        grid["Grid (numBlocks)"]
        block["Block (dimBlocks)"]
        thread["Thread"]
    end

    subgraph "Logical Hierarchy"
        dim3 -->|defines| grid
        grid -->|contains| block
        block -->|contains| thread
    end

    subgraph "Hardware Mapping"
        thread -->|"SIMT Lane"| CU["Compute Unit (AMD) / SM (NVIDIA)"]
        block -->|"Workgroup"| CU
    end
```
Sources: [include/hip/hip_ext.h:99-102](), [include/hip/hip_runtime_api.h:106-108]()

## Kernel Launch Mechanisms

HIP supports multiple ways to dispatch kernels to the GPU hardware.

### 1. Triple-Angle Bracket Launch (Standard)
The most common method uses the `<<<...>>>` syntax, which is handled by the compiler driver (`hipcc`).
```cpp
example_kernel<<<dim3(gridSize), dim3(blockSize), 0, 0>>>(a, N);
```
Sources: [docs/tools/example_codes/calling_global_functions.hip:63-63](), [docs/tools/example_codes/launch_bounds.hip:65-65]()

### 2. Extended Module Launch (`hipExtModuleLaunchKernel`)
Defined in `hip_ext.h`, this API is used for launching kernels from loaded modules (`hipFunction_t`) with advanced options like event timing [include/hip/hip_ext.h:55-62]().

| Parameter | Description |
| :--- | :--- |
| `f` | The `hipFunction_t` handle to the kernel [include/hip/hip_ext.h:55-55](). |
| `globalWorkSize[X,Y,Z]` | Grid dimensions in work-items [include/hip/hip_ext.h:55-56](). |
| `localWorkSize[X,Y,Z]` | Block dimensions in work-items [include/hip/hip_ext.h:57-58](). |
| `sharedMemBytes` | Dynamic shared memory allocation [include/hip/hip_ext.h:58-58](). |
| `hStream` | The stream for dispatch [include/hip/hip_ext.h:59-59](). |
| `kernelParams` | Pointer to an array of kernel arguments [include/hip/hip_ext.h:59-59](). |
| `extra` | Pointer to kernel arguments in direct memory layout [include/hip/hip_ext.h:60-60](). |
| `startEvent` / `stopEvent` | Optional events to track execution timing [include/hip/hip_ext.h:60-61](). |
| `flags` | Launch flags, such as `hipExtAnyOrderLaunch` [include/hip/hip_ext.h:62-62](). |

### 3. Templated Launch (`hipExtLaunchKernelGGL`)
A C++ template wrapper that simplifies passing arguments while still providing access to extended features like events and flags [include/hip/hip_ext.h:124-128]().

```mermaid
graph LR
    subgraph "API Call"
        GGL["hipExtLaunchKernelGGL"]
    end
    
    subgraph "Internal Logic"
        TUP["std::tuple<Args...>"]
        EXT["hipExtLaunchKernel"]
    end
    
    GGL -->|"Pack Args"| TUP
    TUP -->|"Invoke"| EXT
```

Sources: [include/hip/hip_ext.h:55-62](), [include/hip/hip_ext.h:99-102](), [include/hip/hip_ext.h:124-131]()

## Event Timing and Synchronization

HIP allows precise measurement of kernel execution time and asynchronous control flow.

### Event-Based Timing
By passing `startEvent` and `stopEvent` to extended launch APIs, the runtime can record timestamps without host-side interference [include/hip/hip_ext.h:39-42](). Note that on ROCm, timing between these events typically excludes system-scope cache flushes [include/hip/hip_ext.h:47-49]().

### Synchronization Workflow
```mermaid
sequenceDiagram
    participant Host as "Host CPU"
    participant Stream as "hipStream_t"
    participant GPU as "GPU Execution"

    Host->>Stream: hipMalloc / hipMemcpyAsync
    Host->>Stream: example_kernel<<<...>>>
    Stream->>GPU: Execute Kernel
    Host->>Host: Perform CPU Work
    Host->>Stream: hipDeviceSynchronize
    Stream-->>Host: Block until GPU completes
    GPU-->>Stream: Kernel Finished
```
Sources: [docs/tools/example_codes/calling_global_functions.hip:60-68](), [include/hip/hip_ext.h:39-49]()

## Launch Flags and Restrictions

The `flags` parameter in extended launch APIs supports specialized execution modes:
*   **`hipExtAnyOrderLaunch`**: Signifies that the kernel can be launched in any order relative to other kernels in the stream [include/hip/hip_ext.h:43-44]().
*   **Hardware Restrictions**: The `hipExtAnyOrderLaunch` flag is specifically noted as not supported on AMD GFX9xx architectures [include/hip/hip_ext.h:51-51]().

Sources: [include/hip/hip_ext.h:43-44](), [include/hip/hip_ext.h:51-51](), [include/hip/hip_ext.h:62-62]()

## Deprecated Launch APIs

Several legacy launch functions and headers have been replaced:
*   `hipHccModuleLaunchKernel`: Deprecated in favor of `hipExtModuleLaunchKernel` [include/hip/hip_ext.h:67-69]().
*   `hip/hip_hcc.h`: This header is deprecated; users should include `hip/hip_ext.h` [include/hip/hip_hcc.h:9-10]().
*   **Context Management**: Legacy `hipCtx` APIs (e.g., `hipCtxCreate`, `hipCtxPushCurrent`) are deprecated in favor of `hipSetDevice` and the Stream API [docs/reference/deprecated_api_list.rst:141-176]().

Sources: [include/hip/hip_ext.h:67-75](), [include/hip/hip_hcc.h:7-11](), [docs/reference/deprecated_api_list.rst:141-176]()

## Error Handling

Kernel launches are asynchronous, but initial configuration errors are returned immediately by the launch function.
*   `HIP_ERROR_LAUNCH_OUT_OF_RESOURCES`: Returned if the block size or shared memory requirements exceed device capabilities [include/hip/hip_runtime_api.h:37-37]().
*   `hipGetErrorString()`: Used to convert `hipError_t` codes into human-readable strings [docs/tools/example_codes/calling_global_functions.hip:15-15]().

Sources: [include/hip/hip_runtime_api.h:33-38](), [docs/tools/example_codes/calling_global_functions.hip:10-18]()

---

# Page: Stream and Event Management

# Stream and Event Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/data/how-to/hip_runtime_api/asynchronous/sequential_async_event.drawio](docs/data/how-to/hip_runtime_api/asynchronous/sequential_async_event.drawio)
- [docs/data/how-to/hip_runtime_api/asynchronous/sequential_async_event.svg](docs/data/how-to/hip_runtime_api/asynchronous/sequential_async_event.svg)
- [docs/data/how-to/hip_runtime_api/cooperative_groups/thread_hierarchy.drawio](docs/data/how-to/hip_runtime_api/cooperative_groups/thread_hierarchy.drawio)
- [docs/data/how-to/hip_runtime_api/cooperative_groups/thread_hierarchy.svg](docs/data/how-to/hip_runtime_api/cooperative_groups/thread_hierarchy.svg)
- [docs/data/how-to/hip_runtime_api/hipgraph/hip_graph_speedup.drawio](docs/data/how-to/hip_runtime_api/hipgraph/hip_graph_speedup.drawio)
- [docs/data/how-to/hip_runtime_api/hipgraph/hip_graph_speedup.svg](docs/data/how-to/hip_runtime_api/hipgraph/hip_graph_speedup.svg)
- [docs/data/how-to/hip_runtime_api/memory_management/pageable_pinned.drawio](docs/data/how-to/hip_runtime_api/memory_management/pageable_pinned.drawio)
- [docs/data/how-to/hip_runtime_api/memory_management/pageable_pinned.svg](docs/data/how-to/hip_runtime_api/memory_management/pageable_pinned.svg)
- [docs/reference/deprecated_api_list.rst](docs/reference/deprecated_api_list.rst)
- [docs/tools/example_codes/event_based_synchronization.hip](docs/tools/example_codes/event_based_synchronization.hip)
- [docs/tutorial/graph_api.rst](docs/tutorial/graph_api.rst)
- [include/hip/driver_types.h](include/hip/driver_types.h)
- [include/hip/hip_runtime_api.h](include/hip/hip_runtime_api.h)

</details>



This document covers the asynchronous execution capabilities in HIP (Heterogeneous-compute Interface for Portability) using streams and events, as well as the HIP Graph API for task-graph-based execution.

## Overview of Asynchronous Execution

Asynchronous concurrent execution is critical for maximizing GPU resource utilization. HIP allows overlapping computation and data transfer, managing concurrent kernel execution, and defining complex task dependencies through streams, events, and graphs.

```mermaid
flowchart TD
    subgraph "Host Space"
        A["Application Code"]
    end
    
    subgraph "HIP Runtime Space"
        B["hipStream_t (FIFO Queue)"]
        C["hipEvent_t (Marker)"]
        D["hipGraph_t (Definition)"]
        E["hipGraphExec_t (Executable)"]
    end

    subgraph "Device Space"
        F["Compute Units (CU)"]
        G["DMA Engines"]
    end

    A -->|"Enqueue"| B
    B -->|"Execute"| F
    B -->|"Transfer"| G
    C -->|"Synchronize"| B
    D -->|"Instantiate"| E
    E -->|"Launch"| B
```
Sources: [docs/tutorial/graph_api.rst:41-74](), [docs/tools/example_codes/event_based_synchronization.hip:62-70]()

## Stream Management

Streams are HIP's default model for organizing and launching GPU operations. They are sequential sets of operations, acting as a first-in, first-out (FIFO) queue. Adding operation A before operation B to a stream ensures A happens before B, regardless of any interdependencies [docs/tutorial/graph_api.rst:44-47]().

### Stream Creation and Priorities
Streams are managed via the `hipStream_t` handle. Multiple streams operate independently, allowing for concurrent execution of kernels and data transfers [docs/tutorial/graph_api.rst:49-50]().

| Function | Purpose |
|----------|---------|
| `hipStreamCreate` | Creates a new asynchronous stream [docs/tools/example_codes/event_based_synchronization.hip:64-64](). |
| `hipStreamDestroy` | Releases resources associated with a stream [docs/tools/example_codes/event_based_synchronization.hip:128-129](). |
| `hipStreamSynchronize` | Blocks the host until all operations in the stream are complete. |

### Default Stream
HIP provides a default stream (often referred to as stream 0). Operations launched without a specified stream or in the default stream may have different synchronization behaviors compared to non-blocking streams created by the user [docs/tutorial/graph_api.rst:44-47]().

Sources: [docs/tutorial/graph_api.rst:41-55](), [docs/tools/example_codes/event_based_synchronization.hip:62-65]()

## Event Management

Events (`hipEvent_t`) are markers used to monitor device progress, perform timing, and manage dependencies between different streams [docs/tools/example_codes/event_based_synchronization.hip:67-70]().

### Event Operations
- **Recording**: `hipEventRecord` inserts an event into a stream. The event is "satisfied" when the GPU reaches that point in the stream [docs/tools/example_codes/event_based_synchronization.hip:80-80]().
- **Waiting**: `hipStreamWaitEvent` makes a stream wait until a specific event is recorded before continuing with subsequent tasks. This is essential for cross-stream synchronization [docs/tools/example_codes/event_based_synchronization.hip:82-82]().
- **Synchronization**: `hipEventSynchronize` blocks the host until the event is recorded by the device.

### Synchronization Example
The following diagram illustrates how events synchronize two independent streams to handle a data dependency where `kernelB` in `streamB` depends on `kernelA` in `streamA` [docs/tools/example_codes/event_based_synchronization.hip:71-94]().

```mermaid
sequenceDiagram
    participant Host
    participant StreamA ["streamA (hipStream_t)"]
    participant StreamB ["streamB (hipStream_t)"]
    participant Event ["event (hipEvent_t)"]

    Host->>StreamA: hipMemcpyAsync (H2D)
    Host->>StreamB: hipMemcpyAsync (H2D)
    Host->>StreamA: kernelA<<<...>>>
    Host->>StreamA: hipEventRecord(event, streamA)
    Host->>StreamB: hipStreamWaitEvent(streamB, event)
    Note over StreamB: Stream B blocks until kernelA completes
    StreamA-->>Event: Signal Complete
    Event-->>StreamB: Release Wait
    Host->>StreamB: kernelB<<<...>>>
    Host->>StreamA: hipMemcpyAsync (D2H)
    Host->>StreamB: hipMemcpyAsync (D2H)
```
Sources: [docs/tools/example_codes/event_based_synchronization.hip:71-94](), [docs/data/how-to/hip_runtime_api/asynchronous/sequential_async_event.svg:1-1]()

## HIP Graph API

HIP graphs model dependencies between operations as nodes and edges. This approach reduces CPU launch overhead and dispatch latency to near-zero, which is especially beneficial for workloads with many small kernels [docs/tutorial/graph_api.rst:60-67]().

### Graph Lifecycle
1.  **Definition**: Create a `hipGraph_t` by manually adding nodes or using stream capture [docs/tutorial/graph_api.rst:130-133]().
2.  **Instantiation**: Convert the definition into an executable `hipGraphExec_t`. This is a one-time cost where the runtime validates the graph [docs/tutorial/graph_api.rst:69-71]().
3.  **Launch**: Execute the entire choreographed sequence with a single `hipGraphLaunch` call [docs/tutorial/graph_api.rst:64-65]().

### Stream Capture
Stream capture allows converting existing stream-based code into a graph. The runtime records all operations enqueued between `hipStreamBeginCapture` and `hipStreamEndCapture` [docs/tutorial/graph_api.rst:131-131]().

### Performance Comparison
Graphs are ideal for fixed, repetitive workflows. While streams have per-operation overhead, graphs move that overhead to the instantiation phase [docs/tutorial/graph_api.rst:78-92]().

| Feature | Streams | Graphs |
|---------|---------|--------|
| **Dependency Model** | Sequential (FIFO) | DAG (Nodes/Edges) |
| **Launch Overhead** | Per operation | Per graph launch |
| **Flexibility** | High (Dynamic) | Low (Fixed structure) |
| **Synchronization** | Manual (Events) | Automatic (Built-in) |

Sources: [docs/tutorial/graph_api.rst:13-137](), [docs/data/how-to/hip_runtime_api/hipgraph/hip_graph_speedup.svg:1-1]()

## Implementation Details

### Device Attributes for Streams
Hardware support for asynchronous operations can be queried via device properties:
- **`warpSize`**: The number of threads in a wavefront (e.g., 64 for many AMD GPUs) [include/hip/hip_runtime_api.h:103-103]().
- **`asyncEngineCount`**: (Formerly `deviceOverlap`) Indicates the number of asynchronous engines available for concurrent copies and kernel execution [include/hip/hip_runtime_api.h:123-124]().

### Memory Considerations
For optimal asynchronous data transfers, HIP utilizes pinned (non-pageable) memory to avoid the overhead of the runtime creating internal staging buffers [docs/data/how-to/hip_runtime_api/memory_management/pageable_pinned.svg:1-1]().

```mermaid
graph LR
    subgraph "Host Memory"
        PM["Pinned Memory (hipHostAlloc)"]
        PGM["Pageable Memory (malloc)"]
    end
    subgraph "HIP Runtime"
        SB["Staging Buffer"]
    end
    subgraph "Device"
        DM["Device Memory (hipMalloc)"]
    end

    PM -->|"Direct DMA"| DM
    PGM --> SB
    SB --> DM
```
Sources: [include/hip/hip_runtime_api.h:95-153](), [docs/data/how-to/hip_runtime_api/memory_management/pageable_pinned.svg:1-1]()

---

# Page: Texture and Array System

# Texture and Array System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/extension/custom_directive.py](docs/extension/custom_directive.py)
- [docs/tools/update_example_codes.py](docs/tools/update_example_codes.py)
- [include/hip/channel_descriptor.h](include/hip/channel_descriptor.h)
- [include/hip/hip_deprecated.h](include/hip/hip_deprecated.h)
- [include/hip/hip_fp16.h](include/hip/hip_fp16.h)
- [include/hip/hip_runtime.h](include/hip/hip_runtime.h)
- [include/hip/hip_vector_types.h](include/hip/hip_vector_types.h)
- [include/hip/library_types.h](include/hip/library_types.h)
- [include/hip/surface_types.h](include/hip/surface_types.h)
- [include/hip/texture_types.h](include/hip/texture_types.h)

</details>



## Purpose and Scope

This document describes the HIP texture and array system, which provides specialized GPU memory structures optimized for spatial data access patterns. The system includes array memory types, texture objects, texture references, resource descriptors, and sampling modes. These facilities enable efficient 1D/2D/3D data processing with hardware-accelerated filtering, addressing, and interpolation.

For general memory management APIs, see [Memory Management](#2.2). For kernel execution that uses texture data, see [Kernel Execution](#2.4). For platform-specific details regarding AMD's implementation (ROCm), see [AMD ROCm Backend](#4.2).

## System Architecture

```mermaid
graph TB
    subgraph "Array Memory Layer"
        ARRAY_T["hipArray_t<br/>Opaque array handle"]
        MIPMAP_T["hipMipmappedArray_t<br/>Mipmapped array handle"]
        CHANNEL["hipChannelFormatDesc<br/>Channel format: x,y,z,w,f"]
        ARRAY_DESC["HIP_ARRAY_DESCRIPTOR<br/>Width, Height, Format, NumChannels"]
        ARRAY3D_DESC["HIP_ARRAY3D_DESCRIPTOR<br/>Width, Height, Depth, Flags"]
    end
    
    subgraph "Texture Binding Layer"
        TEX_OBJ["hipTextureObject_t<br/>Modern texture object API"]
        TEX_REF["textureReference<br/>Legacy texture reference API"]
        TEX_TEMPLATE["texture&lt;T,texType,mode&gt;<br/>C++ template wrapper"]
    end
    
    subgraph "Texture Configuration"
        TEX_DESC["hipTextureDesc<br/>addressMode[3], filterMode, readMode"]
        ADDR_MODE["hipTextureAddressMode<br/>Wrap, Clamp, Mirror, Border"]
        FILTER_MODE["hipTextureFilterMode<br/>Point, Linear"]
        READ_MODE["hipTextureReadMode<br/>ElementType, NormalizedFloat"]
    end
    
    subgraph "Resource System"
        RES_DESC["hipResourceDesc<br/>resType + union data"]
        RES_TYPE["hipResourceType<br/>Array, MipmappedArray, Linear, Pitch2D"]
    end
    
    ARRAY_T --> RES_DESC
    MIPMAP_T --> RES_DESC
    CHANNEL --> ARRAY_DESC
    CHANNEL --> ARRAY3D_DESC
    ARRAY_DESC --> ARRAY_T
    ARRAY3D_DESC --> ARRAY_T
    
    RES_DESC --> TEX_OBJ
    RES_TYPE --> RES_DESC
    
    TEX_DESC --> TEX_OBJ
    TEX_DESC --> TEX_REF
    ADDR_MODE --> TEX_DESC
    FILTER_MODE --> TEX_DESC
    READ_MODE --> TEX_DESC
    
    TEX_REF --> TEX_TEMPLATE
    
    style TEX_OBJ fill:#f9f9f9,stroke:#333,stroke-width:2px
    style TEX_DESC fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ARRAY_T fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Architecture Overview**: The texture and array system is organized in layers. The **Array Memory Layer** provides specialized GPU memory allocations (`hipArray_t`, `hipMipmappedArray_t`) with channel format descriptors. The **Texture Binding Layer** offers both modern object-based (`hipTextureObject_t`) and legacy reference-based (`textureReference`) APIs for binding arrays to texture samplers. The **Texture Configuration** layer specifies sampling behavior through `hipTextureDesc` with addressing, filtering, and read modes. The **Resource System** abstracts different memory types through `hipResourceDesc`.

**Sources**: [include/hip/texture_types.h:50-112](), [include/hip/surface_types.h:25-35]()

## Array Memory Types

### Array Handle Types

```mermaid
graph LR
    subgraph "Array Types"
        ARRAY["hipArray_t<br/>(struct hipArray*)"]
        MIPMAP["hipMipmappedArray_t<br/>(struct hipMipmappedArray*)"]
    end
    
    subgraph "Surface Types"
        SURF_OBJ["hipSurfaceObject_t<br/>(struct __hip_surface*)"]
        SURF_REF["surfaceReference<br/>struct"]
    end
    
    ARRAY --> SURF_OBJ
    MIPMAP --> SURF_OBJ
    SURF_REF --> SURF_OBJ
```

**Array Handles**: HIP provides opaque pointer types for array memory. `hipArray_t` is the standard handle for arrays. `hipMipmappedArray_t` points to arrays containing multiple Levels of Detail (LOD) [include/hip/texture_types.h:53-54](). Surface objects (`hipSurfaceObject_t`) provide a mechanism to treat arrays as writable surfaces [include/hip/surface_types.h:27-28]().

**Sources**: [include/hip/texture_types.h:53-54](), [include/hip/surface_types.h:27-35]()

### Channel Format Descriptors

**Channel Format Structure**: `hipChannelFormatDesc` specifies the data layout for array elements. It is defined in platform-specific headers such as `amd_channel_descriptor.h` or `nvidia_channel_descriptor.h` [include/hip/channel_descriptor.h:15-21]().

**Sources**: [include/hip/channel_descriptor.h:15-21](), [include/hip/texture_types.h:84-84]()

#### Array Format Enumeration (AMD Platform)

| Format | Value | Description |
|--------|-------|-------------|
| `HIP_AD_FORMAT_UNSIGNED_INT8` | 0x01 | Unsigned 8-bit integers |
| `HIP_AD_FORMAT_UNSIGNED_INT16` | 0x02 | Unsigned 16-bit integers |
| `HIP_AD_FORMAT_UNSIGNED_INT32` | 0x03 | Unsigned 32-bit integers |
| `HIP_AD_FORMAT_SIGNED_INT8` | 0x08 | Signed 8-bit integers |
| `HIP_AD_FORMAT_SIGNED_INT16` | 0x09 | Signed 16-bit integers |
| `HIP_AD_FORMAT_SIGNED_INT32` | 0x0a | Signed 32-bit integers |
| `HIP_AD_FORMAT_HALF` | 0x10 | 16-bit floating point |
| `HIP_AD_FORMAT_FLOAT` | 0x20 | 32-bit floating point |

**Sources**: [include/hip/texture_types.h:94-94]() (Note: `hipArray_Format` is used within `textureReference`).

## Texture System

### Texture Objects and References

```mermaid
graph TB
    subgraph "Modern API - Texture Objects"
        TEX_OBJ["hipTextureObject_t<br/>Opaque pointer to __hip_texture"]
    end
    
    subgraph "Legacy API - Texture References"
        TEX_REF["textureReference struct<br/>Contains configuration state"]
    end
    
    subgraph "C++ Template API"
        TEX_TEMPLATE["texture&lt;T, texType, mode&gt;<br/>Inherits textureReference"]
    end
    
    TEX_REF --> TEX_TEMPLATE
    TEX_REF --> TEX_OBJ
```

**Texture API Comparison**: HIP provides two texture binding mechanisms. **Texture objects** (`hipTextureObject_t`) represent the modern API [include/hip/texture_types.h:54](). **Texture references** (`textureReference`) represent the legacy API [include/hip/texture_types.h:79-95](). The C++ template `texture<T, texType, mode>` inherits from `textureReference` and provides a convenient constructor for setting default sampling parameters [include/hip/texture_types.h:129-165]().

**Sources**: [include/hip/texture_types.h:54-165]()

### Texture Descriptor Components

**Texture Descriptor Structure**: `hipTextureDesc` configures how a texture is sampled by the hardware.

| Field | Type | Description |
|-------|------|-------------|
| `addressMode[3]` | `hipTextureAddressMode` | Addressing mode for each dimension (X, Y, Z) |
| `filterMode` | `hipTextureFilterMode` | Filtering mode (Point or Linear) |
| `readMode` | `hipTextureReadMode` | Read mode (Element type or Normalized Float) |
| `sRGB` | `int` | Perform sRGB to linear conversion |
| `borderColor[4]` | `float` | RGBA border color |
| `normalizedCoords` | `int` | Use [0,1] coordinates instead of [0, dim] |
| `maxAnisotropy` | `unsigned int` | Maximum anisotropy ratio |
| `mipmapFilterMode` | `hipTextureFilterMode` | Filtering mode for mipmaps |
| `mipmapLevelBias` | `float` | Mipmap level bias |
| `minMipmapLevelClamp` | `float` | Minimum mipmap level clamp |
| `maxMipmapLevelClamp` | `float` | Maximum mipmap level clamp |

**Sources**: [include/hip/texture_types.h:100-112]()

### Sampling Mode Enumerations

#### Address Modes
Determines the behavior when a texture coordinate is outside the [0, 1] (normalized) or [0, dimension] (unnormalized) range.
* `hipAddressModeWrap`: Modulo wrap-around [include/hip/texture_types.h:60]().
* `hipAddressModeClamp`: Clamp to edge [include/hip/texture_types.h:61]().
* `hipAddressModeMirror`: Mirror at boundaries [include/hip/texture_types.h:62]().
* `hipAddressModeBorder`: Use border color [include/hip/texture_types.h:63]().

#### Filter Modes
* `hipFilterModePoint`: Nearest neighbor sampling [include/hip/texture_types.h:69]().
* `hipFilterModeLinear`: Linear interpolation [include/hip/texture_types.h:69]().

#### Read Modes
* `hipReadModeElementType`: Return data as-is [include/hip/texture_types.h:74]().
* `hipReadModeNormalizedFloat`: Return data as normalized floating point [include/hip/texture_types.h:74]().

**Sources**: [include/hip/texture_types.h:59-74]()

### Texture Type Constants
HIP defines constants to identify the dimensionality and structure of the texture resource:
* `hipTextureType1D`, `hipTextureType2D`, `hipTextureType3D` [include/hip/texture_types.h:34-36]().
* `hipTextureTypeCubemap` [include/hip/texture_types.h:37]().
* `hipTextureType1DLayered`, `hipTextureType2DLayered`, `hipTextureTypeCubemapLayered` [include/hip/texture_types.h:38-40]().

**Sources**: [include/hip/texture_types.h:34-40]()

## Device Capability Queries

The `hipDeviceProp_t` structure (and its legacy version `hipDeviceProp_tR0000`) provides hardware limits for the texture system:

| Property | Description |
|----------|-------------|
| `maxTexture1D` | Max elements in 1D texture [include/hip/hip_deprecated.h:56]() |
| `maxTexture1DLinear` | Max size for 1D textures bound to linear memory [include/hip/hip_deprecated.h:55]() |
| `maxTexture2D[2]` | Max width and height for 2D textures [include/hip/hip_deprecated.h:57]() |
| `maxTexture3D[3]` | Max width, height, and depth for 3D textures [include/hip/hip_deprecated.h:58]() |
| `textureAlignment` | Alignment requirement for textures [include/hip/hip_deprecated.h:63]() |
| `texturePitchAlignment` | Pitch alignment for texture references [include/hip/hip_deprecated.h:64]() |

**Sources**: [include/hip/hip_deprecated.h:55-65]()

## Surface System

Surfaces allow kernels to write to arrays.
* `hipSurfaceObject_t`: Opaque handle to a surface object [include/hip/surface_types.h:28]().
* `surfaceReference`: Structure containing a surface object [include/hip/surface_types.h:33-35]().
* `hipSurfaceBoundaryMode`: Defines behavior for out-of-bounds surface access (`hipBoundaryModeZero`, `hipBoundaryModeTrap`, `hipBoundaryModeClamp`) [include/hip/surface_types.h:40-44]().

**Sources**: [include/hip/surface_types.h:25-44]()

---

# Page: Building with HIP

# Building with HIP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VERSION](VERSION)
- [bin/hipcc_cmake_linker_helper](bin/hipcc_cmake_linker_helper)
- [bin/hipdemangleatp](bin/hipdemangleatp)
- [cmake/FindHIP.cmake](cmake/FindHIP.cmake)
- [cmake/FindHIP/run_hipcc.cmake](cmake/FindHIP/run_hipcc.cmake)
- [cmake/FindHIP/run_make2cmake.cmake](cmake/FindHIP/run_make2cmake.cmake)
- [docs/install/build.rst](docs/install/build.rst)
- [docs/understand/amd_clr.rst](docs/understand/amd_clr.rst)
- [hip-lang-config.cmake.in](hip-lang-config.cmake.in)

</details>



## Purpose and Scope

This page describes the overall process of building applications and libraries with HIP, including the available build integration methods and how they route compilation through the HIP toolchain. It provides an architectural overview of HIP's build infrastructure and guidance on choosing the appropriate integration method for your project.

For detailed information on specific components:
- The `hipcc` compiler driver and its operation: see [The hipcc Compiler Driver](#3.1)
- Modern CMake integration using `find_package(hip-lang)`: see [Modern CMake Integration (hip-lang)](#3.2)
- Legacy CMake integration using `FindHIP.cmake`: see [Legacy CMake Integration (FindHIP)](#3.3)
- Version queries and configuration utilities: see [Configuration and Versioning](#3.4)

For information about platform-specific backend compilation, see [Platform Portability](#4).

## Build Integration Overview

HIP provides multiple paths for integrating GPU compilation into build systems. The choice depends on your CMake version, project requirements, and compatibility needs.

### Build Integration Methods

```mermaid
graph TB
    subgraph "Project Configuration"
        CMake["CMake Project<br/>CMakeLists.txt"]
        Manual["Manual Build<br/>Makefile/Script"]
    end
    
    subgraph "HIP Integration Layer"
        FindHIP["FindHIP.cmake<br/>find_package(HIP)"]
        HipLang["hip-lang-config.cmake<br/>find_package(hip-lang)"]
        HipConfig["hip-config.cmake<br/>find_package(hip)"]
        DirectHipcc["Direct hipcc Invocation"]
    end
    
    subgraph "Compilation Mechanism"
        CustomCmd["Custom Commands<br/>run_hipcc.cmake<br/>Per-file compilation"]
        NativeLang["Native CMake HIP Language<br/>CMAKE_HIP_COMPILER"]
        ManualInvoke["Manual hipcc calls"]
    end
    
    subgraph "Compiler Driver"
        Hipcc["hipcc<br/>Platform routing"]
    end
    
    subgraph "Backend Compilers"
        Clang["HIP-Clang<br/>AMD Backend"]
        Nvcc["nvcc<br/>NVIDIA Backend"]
    end
    
    CMake -->|"Legacy Projects<br/>CMake < 3.21"| FindHIP
    CMake -->|"Modern Projects<br/>CMake >= 3.21"| HipLang
    CMake -->|"Modern Projects<br/>CMake >= 3.21"| HipConfig
    Manual --> DirectHipcc
    
    FindHIP --> CustomCmd
    HipLang --> NativeLang
    HipConfig --> NativeLang
    DirectHipcc --> ManualInvoke
    
    CustomCmd --> Hipcc
    NativeLang --> Hipcc
    ManualInvoke --> Hipcc
    
    Hipcc -->|"HIP_PLATFORM=amd"| Clang
    Hipcc -->|"HIP_PLATFORM=nvidia"| Nvcc
```

**Integration Method Comparison**

| Method | CMake Version | Primary Interface | Compilation Model | Use Case |
|--------|---------------|-------------------|-------------------|----------|
| `FindHIP.cmake` | Any (< 3.21) | `HIP_ADD_EXECUTABLE()` macro | Custom commands via `run_hipcc.cmake` | Legacy projects, backward compatibility |
| `hip-lang` package | >= 3.21 | `CMAKE_HIP_COMPILER`, `hip-lang::device` target | Native CMake HIP language | New projects with modern CMake |
| `hip` package | >= 3.21 | `hip::host`, `hip::device` imported targets | Native CMake HIP language | Projects needing explicit target linking |
| Direct `hipcc` | Any | Manual command invocation | Shell/Makefile execution | Non-CMake build systems |

Sources: [cmake/FindHIP.cmake:6-15](), [hip-lang-config.cmake.in:65-77]()

## Build Process Architecture

The HIP build process abstracts platform-specific compilation behind a unified interface. All integration methods ultimately invoke the `hipcc` compiler driver, which routes to the appropriate backend compiler.

### HIP Build Flow

```mermaid
sequenceDiagram
    participant Dev as "Developer<br/>CMakeLists.txt"
    participant CMake as "CMake<br/>Configuration"
    participant FindMod as "Find Module<br/>FindHIP/hip-lang-config"
    participant RunHipcc as "run_hipcc.cmake<br/>Script"
    participant Hipcc as "hipcc<br/>Compiler Driver"
    participant Hipconfig as "hipconfig<br/>Query Tool"
    participant Backend as "Backend Compiler<br/>clang/nvcc"
    
    Dev->>CMake: Configure project
    CMake->>FindMod: find_package(HIP) or<br/>find_package(hip-lang)
    
    FindMod->>Hipconfig: Query platform/compiler/runtime
    Hipconfig-->>FindMod: HIP_PLATFORM=amd/nvidia<br/>HIP_COMPILER=clang/nvcc<br/>HIP_RUNTIME=rocclr/cuda
    
    FindMod->>CMake: Set HIP_FOUND, compiler flags,<br/>include directories
    
    CMake->>Dev: Configuration complete
    
    Dev->>CMake: Build target
    
    alt Legacy FindHIP
        CMake->>RunHipcc: Execute custom command<br/>per source file
        RunHipcc->>Hipconfig: Query platform again
        RunHipcc->>Hipcc: Invoke with source file
    else Modern hip-lang
        CMake->>Hipcc: Direct invocation via<br/>CMAKE_HIP_COMPILER
    end
    
    Hipcc->>Backend: Route to platform compiler<br/>with preprocessed flags
    Backend-->>Hipcc: Object file
    Hipcc-->>CMake: Compilation complete
    
    CMake->>Backend: Link executable via<br/>CMAKE_HIP_LINK_EXECUTABLE
    Backend-->>CMake: Final binary
```

Sources: [cmake/FindHIP.cmake:162-175](), [cmake/FindHIP/run_hipcc.cmake:48-66]()

### File-Level Build Components

```mermaid
graph TB
    subgraph "CMake Configuration Files"
        FindHIP["FindHIP.cmake<br/>Legacy module<br/>Macros and custom commands"]
        HipLangConfig["hip-lang-config.cmake.in<br/>Modern CMake package<br/>Targets and properties"]
    end
    
    subgraph "Helper Scripts"
        RunHipcc["run_hipcc.cmake<br/>Executes hipcc per source file<br/>Generates dependency files"]
        RunMake2Cmake["run_make2cmake.cmake<br/>Converts make deps to CMake"]
        LinkerHelper["hipcc_cmake_linker_helper<br/>Shell script for linking<br/>Sets HIP_CLANG_PATH or HCC_HOME"]
    end
    
    subgraph "Compiler Tools"
        HipccBin["bin/hipcc<br/>Compiler driver script"]
        HipconfigBin["bin/hipconfig<br/>Configuration query tool"]
    end
    
    subgraph "Target Definition Locations"
        HipLangTargets["hip-lang-targets.cmake<br/>hip-lang::device<br/>hip-lang::amdhip64"]
    end
    
    FindHIP -->|"Locates"| HipccBin
    FindHIP -->|"Locates"| HipconfigBin
    FindHIP -->|"Locates"| LinkerHelper
    FindHIP -->|"Includes"| RunHipcc
    FindHIP -->|"Includes"| RunMake2Cmake
    
    HipLangConfig -->|"Includes"| HipLangTargets
    
    RunHipcc -->|"Executes"| HipccBin
    RunHipcc -->|"Queries"| HipconfigBin
    RunHipcc -->|"Uses"| RunMake2Cmake
    
    LinkerHelper -->|"Executes"| HipccBin
    
    HipLangTargets -.->|"References"| HipccBin
```

Sources: [cmake/FindHIP.cmake:112-141](), [hip-lang-config.cmake.in:65-83](), [bin/hipcc_cmake_linker_helper:1-16]()

## Legacy Build Integration (FindHIP.cmake)

The `FindHIP.cmake` module provides backward-compatible integration for projects that cannot use CMake's native HIP language support. It defines wrapper macros that create custom commands for each HIP source file.

### FindHIP Key Variables and Macros

| Variable/Macro | Purpose | Scope |
|----------------|---------|-------|
| `HIP_ROOT_DIR` | HIP installation directory | Configuration |
| `HIP_HIPCC_EXECUTABLE` | Path to `hipcc` binary | Located by module |
| `HIP_HIPCONFIG_EXECUTABLE` | Path to `hipconfig` binary | Located by module |
| `HIP_PLATFORM` | Platform identifier (amd/nvidia) | Queried from `hipconfig` |
| `HIP_COMPILER` | Compiler identifier (clang/nvcc) | Queried from `hipconfig` |
| `HIP_RUNTIME` | Runtime identifier (rocclr/cuda) | Queried from `hipconfig` |
| `HIP_VERSION` | HIP version string | Queried from `hipconfig` |
| `HIP_HIPCC_FLAGS` | Global flags for `hipcc` | Compilation flags |
| `HIP_CLANG_FLAGS` | AMD-specific flags for clang | Compilation flags |
| `HIP_NVCC_FLAGS` | NVIDIA-specific flags for nvcc | Compilation flags |

Sources: [cmake/FindHIP.cmake:13-26](), [cmake/FindHIP.cmake:82-141](), [cmake/FindHIP.cmake:162-175]()

### run_hipcc.cmake Execution

When CMake executes a custom command for a HIP source file, it invokes `run_hipcc.cmake` with specific parameters. This script orchestrates dependency generation and compilation.

**run_hipcc.cmake Workflow**

```mermaid
sequenceDiagram
    participant CMake as "CMake<br/>Custom Command"
    participant RunHipcc as "run_hipcc.cmake"
    participant Hipcc as "hipcc"
    participant Make2Cmake as "run_make2cmake.cmake"
    
    CMake->>RunHipcc: Execute with parameters:<br/>verbose, build_configuration,<br/>generated_file
    
    Note over RunHipcc: Load configured variables:<br/>HIP_HIPCC_EXECUTABLE,<br/>HIP_HOST_COMPILER, flags
    
    RunHipcc->>Hipcc: Query platform/compiler/runtime<br/>via hipconfig
    
    RunHipcc->>Hipcc: Generate dependency file<br/>hipcc -M source.cu -o deps.pre
    
    RunHipcc->>Make2Cmake: Convert make deps to CMake<br/>deps.pre → deps.tmp
    
    RunHipcc->>RunHipcc: Copy if different<br/>deps.tmp → deps
    
    RunHipcc->>Hipcc: Compile source<br/>hipcc -c source.cu -o object.o
    
    alt Compilation Success
        RunHipcc-->>CMake: Object file generated
    else Compilation Failure
        RunHipcc->>RunHipcc: Delete output file
        RunHipcc-->>CMake: FATAL_ERROR
    end
```

Sources: [cmake/FindHIP/run_hipcc.cmake:28-177](), [cmake/FindHIP/run_make2cmake.cmake:22-53]()

## Modern Build Integration (hip-lang)

Modern CMake integration treats HIP as a first-class language, similar to C, C++, or CUDA. This approach uses CMake's native language support introduced in CMake 3.21.

### hip-lang Package Structure

The `hip-lang` package provides the core HIP language support for CMake, defining compiler variables and link targets.

**hip-lang-config.cmake Key Elements**

```mermaid
graph TB
    subgraph "Package Configuration"
        Config["hip-lang-config.cmake<br/>Main configuration file"]
        Vars["Variables:<br/>HIP_COMPILER=clang/nvcc<br/>HIP_RUNTIME=rocclr/cuda"]
    end
    
    subgraph "Dependency Management"
        FindDep["find_dependency macro<br/>Locate required packages"]
        HsaRuntime["hsa-runtime64<br/>AMD HSA runtime"]
        AmdComgr["amd_comgr<br/>AMD code object manager"]
    end
    
    subgraph "CMake Language Integration"
        HipCompiler["CMAKE_HIP_COMPILER<br/>Set to clang/amdclang++"]
        DeviceRuntime["_CMAKE_HIP_DEVICE_RUNTIME_TARGET<br/>Points to hip-lang::device"]
    end
    
    subgraph "Imported Targets"
        DeviceTarget["hip-lang::device<br/>INTERFACE library<br/>Device compilation flags"]
        AmdhipTarget["hip-lang::amdhip64<br/>Runtime library<br/>Host linkage"]
    end
    
    subgraph "Target Properties"
        IncludeDirs["INTERFACE_INCLUDE_DIRECTORIES<br/>/opt/rocm/include"]
        CompileDefs["INTERFACE_COMPILE_DEFINITIONS<br/>__HIP_ROCclr__=1"]
        LinkOpts["INTERFACE_LINK_OPTIONS<br/>--hip-link<br/>--rtlib=compiler-rt"]
    end
    
    Config --> Vars
    Config --> FindDep
    Config --> HipCompiler
    Config --> DeviceRuntime
    
    FindDep -.->|"Static builds only"| HsaRuntime
    FindDep -.->|"Static builds only"| AmdComgr
    
    Config --> DeviceTarget
    Config --> AmdhipTarget
    
    DeviceTarget --> IncludeDirs
    DeviceTarget --> CompileDefs
    DeviceTarget --> LinkOpts
    
    AmdhipTarget --> IncludeDirs
    AmdhipTarget --> CompileDefs
```

Sources: [hip-lang-config.cmake.in:45-57](), [hip-lang-config.cmake.in:74-90](), [hip-lang-config.cmake.in:121-123]()

### Compiler-rt Linkage Requirement

The `hip-lang` package automatically configures linking with `compiler-rt`, which provides runtime support for device code including support for `__fp16` and `_Float16` types.

**Compiler-rt Detection Logic**

The configuration executes the HIP compiler to verify `compiler-rt` availability:

```
CMAKE_HIP_COMPILER -print-libgcc-file-name --rtlib=compiler-rt [-unwindlib=libgcc]
```

If successful, the following link options are added to `hip-lang::device`:
- `--rtlib=compiler-rt`
- `-unwindlib=libgcc` (Linux only)

If the query fails, configuration terminates with a fatal error because `compiler-rt` is mandatory for device code linking.

Sources: [hip-lang-config.cmake.in:100-119]()

## Version Management

HIP version information is stored in the `VERSION` file at the repository root and exposed through multiple mechanisms.

### VERSION File Format

```mermaid
graph LR
    VersionFile["VERSION file"]
    
    subgraph "Version Components"
        Major["#HIP_VERSION_MAJOR<br/>7"]
        Minor["#HIP_VERSION_MINOR<br/>13"]
        Patch["#HIP_VERSION_PATCH<br/>0"]
    end
    
    subgraph "CMake Variables"
        HipVer["HIP_VERSION=7.13.0"]
    end
    
    subgraph "Query Interfaces"
        Hipconfig["hipconfig --version"]
        FindPackage["find_package(HIP VERSION)"]
    end
    
    VersionFile --> Major
    VersionFile --> Minor
    VersionFile --> Patch
    
    Major --> HipVer
    Minor --> HipVer
    Patch --> HipVer
    
    HipVer --> Hipconfig
    HipVer --> FindPackage
```

The `VERSION` file uses a simple line-based format with comment markers indicating the purpose of each version component. CMake configuration scripts parse this file to set version variables.

Sources: [VERSION:1-7]()

### Version Query in FindHIP

The `FindHIP.cmake` module queries version information using `hipconfig`:

```cmake
execute_process(
    COMMAND ${HIP_HIPCONFIG_EXECUTABLE} --version
    OUTPUT_VARIABLE _hip_version
    OUTPUT_STRIP_TRAILING_WHITESPACE
)
set(HIP_VERSION ${_hip_version} CACHE STRING "Version of HIP as computed from hipcc")
```

Sources: [cmake/FindHIP.cmake:162-175]()

## Linker Configuration

HIP requires special linker configuration because it must route linking through the HIP compiler driver to properly handle device code and runtime libraries.

### hipcc_cmake_linker_helper

The `hipcc_cmake_linker_helper` script is used as a wrapper for the linker to ensure environment variables like `HIP_CLANG_PATH` are set correctly based on the compiler being used.

```bash
HIP_PATH="$( command cd -P "$( dirname "$SOURCE" )/.." && pwd )"
HIP_COMPILER=$(eval "$HIP_PATH/bin/hipconfig --compiler")
if [ "$HIP_COMPILER" = "clang" ]; then
  HIP_CLANG_PATH=$1 $HIP_PATH/bin/hipcc "${@:2}"
fi
```

Sources: [bin/hipcc_cmake_linker_helper:7-16]()

## Build System Summary

```mermaid
graph TB
    subgraph "User Interface"
        LegacyUser["Legacy Projects:<br/>HIP_ADD_EXECUTABLE<br/>HIP_ADD_LIBRARY"]
        ModernUser["Modern Projects:<br/>add_executable<br/>enable_language(HIP)<br/>hip-lang::device"]
    end
    
    subgraph "Configuration Layer"
        FindHIP["FindHIP.cmake<br/>Custom command generation"]
        HipLang["hip-lang-config.cmake<br/>Native language integration"]
    end
    
    subgraph "Execution Layer"
        RunHipcc["run_hipcc.cmake<br/>Per-file compilation script"]
        CMakeHip["CMake HIP Language<br/>Direct compiler invocation"]
    end
    
    subgraph "Compiler Infrastructure"
        LinkerHelper["hipcc_cmake_linker_helper<br/>Environment setup"]
        Hipcc["hipcc compiler driver<br/>Platform routing"]
        Hipconfig["hipconfig query tool<br/>Platform detection"]
    end
    
    subgraph "Backend"
        Clang["HIP-Clang<br/>AMD GPUs"]
        Nvcc["nvcc<br/>NVIDIA GPUs"]
    end
    
    LegacyUser --> FindHIP
    ModernUser --> HipLang
    
    FindHIP --> RunHipcc
    HipLang --> CMakeHip
    
    RunHipcc --> Hipcc
    RunHipcc --> Hipconfig
    CMakeHip --> Hipcc
    
    FindHIP --> LinkerHelper
    HipLang --> LinkerHelper
    LinkerHelper --> Hipcc
    
    Hipcc --> Clang
    Hipcc --> Nvcc
```

Sources: [cmake/FindHIP.cmake](), [hip-lang-config.cmake.in](), [cmake/FindHIP/run_hipcc.cmake](), [bin/hipcc_cmake_linker_helper]()

---

# Page: The hipcc Compiler Driver

# The hipcc Compiler Driver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/hipcc_cmake_linker_helper](bin/hipcc_cmake_linker_helper)
- [bin/hipdemangleatp](bin/hipdemangleatp)
- [cmake/FindHIP.cmake](cmake/FindHIP.cmake)
- [cmake/FindHIP/run_hipcc.cmake](cmake/FindHIP/run_hipcc.cmake)
- [cmake/FindHIP/run_make2cmake.cmake](cmake/FindHIP/run_make2cmake.cmake)
- [docs/install/build.rst](docs/install/build.rst)
- [docs/understand/amd_clr.rst](docs/understand/amd_clr.rst)
- [hip-lang-config.cmake.in](hip-lang-config.cmake.in)

</details>



## Purpose and Scope

The `hipcc` compiler driver is the primary compilation tool in the HIP ecosystem. It provides a unified interface for compiling HIP source code while automatically detecting the target platform (AMD or NVIDIA) and routing compilation to the appropriate backend compiler (Clang for AMD GPUs or NVCC for NVIDIA GPUs). This page documents the architecture, platform detection mechanisms, compilation routing, and integration points of the hipcc driver.

For information about modern CMake integration that uses `CMAKE_HIP_COMPILER`, see [Modern CMake Integration (hip-lang)](3.2). For the legacy build system that wraps hipcc in custom commands, see [Legacy CMake Integration (FindHIP)](3.3). For the platform-specific backends that hipcc routes to, see [Platform Portability](4).

---

## Architecture and Role in the Build System

The `hipcc` compiler driver acts as an abstraction layer between HIP source code and platform-specific compilers. It is implemented as a script that wraps the underlying platform compilers while providing a consistent interface across AMD and NVIDIA hardware.

### Position in the Build Pipeline

```mermaid
graph TB
    SOURCE["HIP Source Files<br/>.cu, .cpp, .hip"]
    HIPCC["hipcc Driver<br/>bin/hipcc"]
    HIPCONFIG["hipconfig Utility<br/>bin/hipconfig<br/>Platform Detection"]
    
    subgraph "Platform Detection Logic"
        ENV_VAR["Environment Variables<br/>HIP_PLATFORM<br/>HIP_COMPILER"]
        AUTO_DETECT["Auto-Detection Logic<br/>Check for AMD/NVIDIA tools"]
    end
    
    subgraph "AMD Compilation Path"
        CLANG["Clang/LLVM Compiler<br/>HIP-Clang"]
        AMD_FLAGS["AMD-Specific Flags<br/>--offload-arch=gfxXXX<br/>-x hip"]
        AMD_INCLUDES["AMD Include Paths<br/>ROCm headers<br/>HSA runtime"]
        AMD_LIBS["AMD Libraries<br/>libamdhip64.so<br/>hsa-runtime64"]
    end
    
    subgraph "NVIDIA Compilation Path"
        NVCC["NVCC Compiler<br/>CUDA toolkit"]
        NVIDIA_FLAGS["NVIDIA-Specific Flags<br/>--gpu-architecture<br/>-x cu"]
        NVIDIA_INCLUDES["NVIDIA Include Paths<br/>CUDA headers"]
        NVIDIA_LIBS["NVIDIA Libraries<br/>libcudart.so"]
    end
    
    OUTPUT["Compiled Output<br/>Object files<br/>Executables"]
    
    SOURCE --> HIPCC
    HIPCC --> HIPCONFIG
    HIPCONFIG --> ENV_VAR
    HIPCONFIG --> AUTO_DETECT
    
    ENV_VAR --> CLANG
    ENV_VAR --> NVCC
    AUTO_DETECT --> CLANG
    AUTO_DETECT --> NVCC
    
    HIPCC --> CLANG
    HIPCC --> NVCC
    
    CLANG --> AMD_FLAGS
    CLANG --> AMD_INCLUDES
    AMD_FLAGS --> AMD_LIBS
    AMD_INCLUDES --> AMD_LIBS
    
    NVCC --> NVIDIA_FLAGS
    NVCC --> NVIDIA_INCLUDES
    NVIDIA_FLAGS --> NVIDIA_LIBS
    NVIDIA_INCLUDES --> NVIDIA_LIBS
    
    AMD_LIBS --> OUTPUT
    NVIDIA_LIBS --> OUTPUT
```

**Diagram: hipcc Compilation Flow and Platform Routing**

The hipcc driver receives HIP source files and consults the `hipconfig` utility to determine the target platform. Based on this detection, it constructs appropriate command-line arguments and invokes either Clang (for AMD) or NVCC (for NVIDIA), adding platform-specific compiler flags, include paths, and library linkage.

Sources: [cmake/FindHIP.cmake:44-66](), [cmake/FindHIP/run_hipcc.cmake:48-62]()

### Integration Points

| Integration Point | Description | Related Documentation |
|------------------|-------------|----------------------|
| **Direct Invocation** | Manual compilation via command line: `hipcc -o output source.cu` | Section 3.1 (this page) |
| **CMAKE_HIP_COMPILER** | Modern CMake uses hipcc as the HIP language compiler | [Modern CMake Integration](3.2) |
| **FindHIP.cmake** | Legacy CMake wraps hipcc in custom commands via `run_hipcc.cmake` | [Legacy CMake Integration](3.3) |
| **hipconfig** | Utility script that hipcc calls to query platform and compiler information | [Configuration and Versioning](3.4) |
| **hipcc_cmake_linker_helper** | Bash script used by CMake to assist in linking by resolving compiler paths | [bin/hipcc_cmake_linker_helper:1-16]() |

Sources: [cmake/FindHIP.cmake:112-125](), [cmake/FindHIP/run_hipcc.cmake:51-52](), [bin/hipcc_cmake_linker_helper:1-16]()

---

## Platform Detection Mechanism

The hipcc driver determines the target platform through a multi-stage detection process. This ensures that the correct backend compiler is selected based on the available hardware and development environment.

### Detection Hierarchy

```mermaid
graph TD
    START["hipcc Invocation"]
    
    CHECK_ENV["Check HIP_PLATFORM<br/>Environment Variable"]
    CHECK_COMPILER["Check HIP_COMPILER<br/>Environment Variable"]
    CHECK_PATH["Check PATH for<br/>AMD/NVIDIA Tools"]
    CHECK_DEVICE["Query Available<br/>GPU Devices"]
    
    AMD_PATH["Set Platform: AMD<br/>HIP_COMPILER=clang"]
    NVIDIA_PATH["Set Platform: NVIDIA<br/>HIP_COMPILER=nvcc"]
    ERROR["Error: Cannot<br/>Determine Platform"]
    
    START --> CHECK_ENV
    
    CHECK_ENV -->|"HIP_PLATFORM=amd"| AMD_PATH
    CHECK_ENV -->|"HIP_PLATFORM=nvidia"| NVIDIA_PATH
    CHECK_ENV -->|"Not Set"| CHECK_COMPILER
    
    CHECK_COMPILER -->|"HIP_COMPILER=clang"| AMD_PATH
    CHECK_COMPILER -->|"HIP_COMPILER=nvcc"| NVIDIA_PATH
    CHECK_COMPILER -->|"Not Set"| CHECK_PATH
    
    CHECK_PATH -->|"Found ROCm tools"| AMD_PATH
    CHECK_PATH -->|"Found CUDA tools"| NVIDIA_PATH
    CHECK_PATH -->|"Ambiguous/None"| CHECK_DEVICE
    
    CHECK_DEVICE -->|"AMD GPU detected"| AMD_PATH
    CHECK_DEVICE -->|"NVIDIA GPU detected"| NVIDIA_PATH
    CHECK_DEVICE -->|"No GPU/Multiple types"| ERROR
```

**Diagram: hipcc Platform Detection Logic**

The detection process follows a priority order:
1. **Explicit environment variables** take highest precedence (`HIP_PLATFORM`, `HIP_COMPILER`).
2. **Tool availability** in the system PATH.
3. **Hardware detection** by querying available GPU devices via `hipconfig`.

Sources: [cmake/FindHIP/run_hipcc.cmake:48-50](), [cmake/FindHIP.cmake:39-66]()

### Platform-Specific Macros

Once the platform is detected, hipcc automatically defines preprocessor macros that enable conditional compilation in HIP source code:

| Macro | Platform | Description |
|-------|----------|-------------|
| `__HIP_PLATFORM_AMD__` | AMD/ROCm | Defined when compiling for AMD GPUs |
| `__HIP_PLATFORM_NVIDIA__` | NVIDIA/CUDA | Defined when compiling for NVIDIA GPUs |
| `__HIP_ROCclr__` | AMD/ROCm | Indicates ROCclr runtime backend (AMD) |
| `__HIP_DEVICE_COMPILE__` | Both | Defined during device code compilation |

Sources: [hip-lang-config.cmake.in:80-86]()

---

## Compilation Routing and Backend Integration

After platform detection, hipcc constructs the appropriate command line for the backend compiler and invokes it with platform-specific options.

### AMD/ROCm Backend Compilation

When targeting AMD GPUs, hipcc invokes Clang with HIP-specific flags:

```mermaid
graph LR
    HIPCC["hipcc<br/>(AMD mode)"]
    
    subgraph "Compiler Invocation"
        CLANG["clang++"]
        FLAGS["Compiler Flags"]
    end
    
    subgraph "AMD-Specific Options"
        OFFLOAD["--offload-arch=gfxXXX<br/>Target GPU architecture"]
        XHIP["-x hip<br/>HIP language mode"]
        STDLIB["--stdlib=libstdc++<br/>Standard library"]
        RTLIB["--rtlib=compiler-rt<br/>Runtime library"]
        HIPLINK["--hip-link<br/>Link device code"]
    end
    
    subgraph "Include Paths"
        HIP_INCLUDE["HIP headers<br/>${ROCM_PATH}/include"]
        SYSTEM_INCLUDE["-isystem flags<br/>System headers"]
    end
    
    subgraph "Libraries"
        AMDHIP["libamdhip64.so<br/>HIP runtime"]
        HSA["hsa-runtime64<br/>HSA runtime"]
        COMGR["amd_comgr<br/>Code object manager"]
    end
    
    HIPCC --> CLANG
    HIPCC --> FLAGS
    
    FLAGS --> OFFLOAD
    FLAGS --> XHIP
    FLAGS --> STDLIB
    FLAGS --> RTLIB
    FLAGS --> HIPLINK
    
    CLANG --> HIP_INCLUDE
    CLANG --> SYSTEM_INCLUDE
    
    CLANG --> AMDHIP
    CLANG --> HSA
    CLANG --> COMGR
```

**Diagram: AMD/ROCm Compilation Path**

Key AMD-specific flags:
- **`--offload-arch=gfxXXX`**: Specifies the target GPU architecture (e.g., `gfx906`, `gfx908`, `gfx1200`). [docs/install/build.rst:175-180]()
- **`-x hip`**: Tells Clang to treat the source as HIP code.
- **`--hip-link`**: Links device code into the final binary. [hip-lang-config.cmake.in:89]()
- **`--rtlib=compiler-rt`**: Uses LLVM's compiler-rt for runtime support (required for `__fp16` and `_Float16` types). [hip-lang-config.cmake.in:110-114]()

Sources: [hip-lang-config.cmake.in:89-114](), [docs/install/build.rst:172-176]()

### NVIDIA/CUDA Backend Compilation

When targeting NVIDIA GPUs, hipcc invokes NVCC with CUDA-compatible flags. The `FindHIP.cmake` script handles flag translation for NVCC targets, managing `HIP_NVCC_FLAGS`.

Sources: [cmake/FindHIP.cmake:15](), [cmake/FindHIP/run_hipcc.cmake:61]()

---

## Command-Line Interface

The hipcc driver provides a command-line interface that accepts standard compiler flags plus HIP-specific options.

### Common Usage Patterns

| Usage Pattern | Example | Description |
|---------------|---------|-------------|
| **Compile only** | `hipcc -c source.cu -o source.o` | Produce object file without linking |
| **Compile and link** | `hipcc source.cu -o executable` | Produce executable directly |
| **Specify architecture** | `hipcc --offload-arch=gfx908 src.cu` | Target specific GPU architecture |
| **Verbose output** | `hipcc -v source.cu` | Show compilation commands |

Sources: [docs/install/build.rst:172-176](), [cmake/FindHIP/run_hipcc.cmake:109-115]()

### Flag Translation

hipcc translates HIP-specific flags to platform-appropriate equivalents:

| HIP Flag | AMD (Clang) | NVIDIA (NVCC) | Purpose |
|----------|-------------|---------------|---------|
| `--offload-arch=gfxXXX` | `--offload-arch=gfxXXX` | `--gpu-architecture=sm_XX` | Specify GPU architecture |
| `-I<path>` | `-I<path>` | `-I<path>` | Include directories |

Sources: [cmake/FindHIP/run_hipcc.cmake:58-61](), [hip-lang-config.cmake.in:75-77]()

---

## Integration with Modern CMake

Modern CMake projects can use hipcc as the HIP language compiler through the `CMAKE_HIP_COMPILER` variable and the `hip-lang` package.

### CMake Configuration

```mermaid
graph TB
    CMAKE_PROJECT["CMake Project<br/>CMakeLists.txt"]
    
    FIND_PACKAGE["find_package(hip-lang)<br/>hip-lang-config.cmake"]
    
    SET_COMPILER["CMAKE_HIP_COMPILER<br/>set to hipcc path"]
    
    ENABLE_LANG["enable_language(HIP)<br/>CMake HIP language support"]
    
    TARGET_DEF["add_executable/library<br/>with HIP sources"]
    
    LINK_TARGET["target_link_libraries<br/>hip-lang::device"]
    
    PROPERTIES["Target Properties Set"]
    
    subgraph "Compiler Properties"
        INCLUDE_DIRS["INTERFACE_INCLUDE_DIRECTORIES<br/>${ROCM_PATH}/include"]
        COMPILE_DEFS["INTERFACE_COMPILE_DEFINITIONS<br/>__HIP_ROCclr__=1"]
        LINK_OPTS["INTERFACE_LINK_OPTIONS<br/>--hip-link, --rtlib=compiler-rt"]
    end
    
    CMAKE_PROJECT --> FIND_PACKAGE
    FIND_PACKAGE --> SET_COMPILER
    SET_COMPILER --> ENABLE_LANG
    ENABLE_LANG --> TARGET_DEF
    TARGET_DEF --> LINK_TARGET
    
    LINK_TARGET --> PROPERTIES
    
    PROPERTIES --> INCLUDE_DIRS
    PROPERTIES --> COMPILE_DEFS
    PROPERTIES --> LINK_OPTS
```

**Diagram: Modern CMake Integration with hipcc**

The `hip-lang-config.cmake` file configures CMake to use hipcc as the HIP compiler and sets up the `hip-lang::device` target with appropriate compile and link options.

Sources: [hip-lang-config.cmake.in:74-90]()

### Key CMake Targets and Properties

The hip-lang package provides primary targets:

| Target | Purpose | Key Properties |
|--------|---------|----------------|
| `hip-lang::device` | Device code compilation and linking | `INTERFACE_INCLUDE_DIRECTORIES`, `INTERFACE_LINK_OPTIONS`, `INTERFACE_COMPILE_DEFINITIONS` |
| `hip-lang::amdhip64` | AMD HIP runtime library | `INTERFACE_INCLUDE_DIRECTORIES`, `INTERFACE_COMPILE_DEFINITIONS` |

The `hip-lang::device` target sets critical link options:
- **`--hip-link`**: Ensures device code is properly linked. [hip-lang-config.cmake.in:89]()
- **`--rtlib=compiler-rt`**: Links LLVM's compiler runtime for `__fp16` and `_Float16` support. [hip-lang-config.cmake.in:113]()
- **`-unwindlib=libgcc`** (Linux only): Uses GCC's unwinding library. [hip-lang-config.cmake.in:101]()

Sources: [hip-lang-config.cmake.in:74-114]()

### Compiler Runtime Detection

The configuration performs runtime detection to ensure compiler-rt support:

```mermaid
graph TD
    START["CMake Configuration"]
    
    EXECUTE["execute_process<br/>CMAKE_HIP_COMPILER -print-libgcc-file-name<br/>--rtlib=compiler-rt -unwindlib=libgcc"]
    
    CHECK["Check Exit Code"]
    
    SUCCESS["Exit Code = 0<br/>Compiler-rt Found"]
    FAILURE["Exit Code != 0<br/>Compiler-rt Not Found"]
    
    SET_LINK["Set INTERFACE_LINK_OPTIONS<br/>--rtlib=compiler-rt<br/>-unwindlib=libgcc"]
    
    FATAL_ERROR["FATAL_ERROR:<br/>clangrt builtins lib<br/>could not be found"]
    
    START --> EXECUTE
    EXECUTE --> CHECK
    
    CHECK --> SUCCESS
    CHECK --> FAILURE
    
    SUCCESS --> SET_LINK
    FAILURE --> FATAL_ERROR
```

**Diagram: Compiler-rt Detection Process**

This detection ensures that the compiler supports the required runtime library. If compiler-rt cannot be found, configuration fails with a clear error message.

Sources: [hip-lang-config.cmake.in:104-119]()

---

## Dependencies and Static Linking

When building with static linking (`BUILD_SHARED_LIBS=OFF`), the hip-lang configuration must locate additional dependencies:

| Dependency | Purpose | Detection |
|------------|---------|-----------|
| `hsa-runtime64` | HSA runtime for AMD GPUs | `find_dependency(hsa-runtime64)` |
| `amd_comgr` | Code object manager for JIT compilation | `find_dependency(amd_comgr)` |

The configuration temporarily modifies `CMAKE_PREFIX_PATH` and `CMAKE_SIZEOF_VOID_P` to help CMake locate these 64-bit libraries in system directories.

Sources: [hip-lang-config.cmake.in:48-63]()

---

## Relationship with hipconfig

The `hipconfig` utility works alongside hipcc to provide platform and configuration information. While hipcc uses hipconfig internally for platform detection, hipconfig can also be invoked directly by build systems:

| Query | Command | Typical Output |
|-------|---------|----------------|
| **Platform** | `hipconfig --platform` | `amd` or `nvidia` |
| **Compiler** | `hipconfig --compiler` | `clang` or `nvcc` |
| **Runtime** | `hipconfig --runtime` | `rocclr` or `cuda` |
| **Version** | `hipconfig --version` | `7.1.0` |

Build systems like the legacy `FindHIP.cmake` module query `hipconfig` to determine the correct compiler paths.

Sources: [cmake/FindHIP.cmake:47-66](), [cmake/FindHIP/run_hipcc.cmake:48-50]()

---

## Summary

The hipcc compiler driver serves as the central compilation tool in the HIP ecosystem, providing:

1. **Unified Interface**: A single command-line tool for compiling HIP code regardless of target platform.
2. **Automatic Platform Detection**: Intelligent detection of AMD or NVIDIA hardware and appropriate compiler selection via `hipconfig`.
3. **Backend Routing**: Transparent routing to Clang (AMD) or NVCC (NVIDIA) with platform-specific flags.
4. **CMake Integration**: First-class support as `CMAKE_HIP_COMPILER` in modern CMake projects via `hip-lang-config`.
5. **Dependency Management**: Automatic handling of runtime libraries, compiler-rt, and platform-specific dependencies.

---

# Page: Modern CMake Integration (hip-lang)

# Modern CMake Integration (hip-lang)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/hipcc_cmake_linker_helper](bin/hipcc_cmake_linker_helper)
- [bin/hipdemangleatp](bin/hipdemangleatp)
- [cmake/FindHIP.cmake](cmake/FindHIP.cmake)
- [cmake/FindHIP/run_hipcc.cmake](cmake/FindHIP/run_hipcc.cmake)
- [cmake/FindHIP/run_make2cmake.cmake](cmake/FindHIP/run_make2cmake.cmake)
- [docs/install/build.rst](docs/install/build.rst)
- [docs/understand/amd_clr.rst](docs/understand/amd_clr.rst)
- [hip-lang-config.cmake.in](hip-lang-config.cmake.in)

</details>



## Purpose and Scope

This document explains the modern CMake integration for HIP using the `hip-lang` package, available for projects using CMake 3.15 or later. The `hip-lang` package integrates HIP as a first-class CMake language with native language support, compiler detection, and automatic dependency management. It replaces the legacy `FindHIP.cmake` module by providing exported targets that encapsulate the necessary compiler flags, include directories, and linking requirements.

**Sources:** [hip-lang-config.cmake.in:1-124]()

---

## Overview

The `hip-lang` package provides CMake's native language support for HIP, treating HIP files as first-class language sources similar to C++ or CUDA. This approach eliminates the need for custom commands or wrapper macros, allowing CMake to handle HIP compilation natively through its language infrastructure.

```mermaid
graph TB
    Project["CMake Project<br/>(CMake 3.15+)"]
    FindPkg["find_package(hip-lang)"]
    Config["hip-lang-config.cmake"]
    Targets["hip-lang-targets.cmake"]
    
    subgraph "Generated Targets"
        Device["hip-lang::device<br/>(INTERFACE target)"]
        Runtime["hip-lang::amdhip64<br/>(shared library)"]
    end
    
    subgraph "Compiler Setup"
        CompilerVar["CMAKE_HIP_COMPILER<br/>(set by CMake)"]
        CompilerRT["compiler-rt linkage"]
    end
    
    subgraph "Dependencies"
        HSA["hsa-runtime64<br/>(static builds only)"]
        Comgr["amd_comgr<br/>(static builds only)"]
    end
    
    Project --> FindPkg
    FindPkg --> Config
    Config --> Targets
    Config --> CompilerVar
    Config --> Device
    Config --> Runtime
    
    Device --> CompilerRT
    
    Config -->|"!BUILD_SHARED_LIBS"| HSA
    Config -->|"!BUILD_SHARED_LIBS"| Comgr
```

**Diagram: hip-lang Package Architecture**

The package provides two primary targets:
- `hip-lang::device`: An `INTERFACE` library that configures include paths, compile definitions, and link options for HIP device code. [hip-lang-config.cmake.in:74-77]()
- `hip-lang::amdhip64`: The HIP runtime library for AMD platforms, specifically targeting the ROCclr (Radeon Open Compute Common Language Runtime) backend. [hip-lang-config.cmake.in:79-83]()

**Sources:** [hip-lang-config.cmake.in:74-90]()

---

## Package Discovery and Initialization

### Using find_package(hip-lang)

Projects discover the `hip-lang` package using CMake's standard `find_package` mechanism:

```cmake
find_package(hip-lang REQUIRED)
```

This invokes CMake's package discovery, which locates and executes `hip-lang-config.cmake`. The config file is typically installed at `<install-prefix>/lib/cmake/hip-lang/hip-lang-config.cmake`.

### Initialization Sequence

```mermaid
sequenceDiagram
    participant Project as "CMakeLists.txt"
    participant CMake as "CMake"
    participant Config as "hip-lang-config.cmake"
    participant Targets as "hip-lang-targets.cmake"
    participant Compiler as "CMAKE_HIP_COMPILER"
    
    Project->>CMake: find_package(hip-lang REQUIRED)
    CMake->>Config: Execute config file
    Config->>Config: @PACKAGE_INIT@ macro
    Config->>Config: Set HIP_COMPILER variable
    Config->>Config: Set HIP_RUNTIME variable
    
    alt Static Build (!BUILD_SHARED_LIBS)
        Config->>CMake: find_dependency(hsa-runtime64)
        Config->>CMake: find_dependency(amd_comgr)
    end
    
    Config->>Targets: include(hip-lang-targets.cmake)
    Targets->>CMake: Define IMPORTED targets
    
    Config->>Compiler: Execute CMAKE_HIP_COMPILER<br/>-print-libgcc-file-name --rtlib=compiler-rt
    Compiler-->>Config: compiler-rt library path
    
    Config->>Config: Configure target properties
    Config->>CMake: Return success (hip-lang_FOUND=TRUE)
    CMake-->>Project: Package found
```

**Diagram: Package Discovery Sequence**

**Sources:** [hip-lang-config.cmake.in:5-124]()

---

## Configuration Variables

The config file sets several variables that describe the HIP installation:

| Variable | Description | Source |
|----------|-------------|--------|
| `HIP_COMPILER` | Identifier for the HIP compiler backend (e.g., "clang") | [hip-lang-config.cmake.in:45]() |
| `HIP_RUNTIME` | Identifier for the HIP runtime (e.g., "rocclr") | [hip-lang-config.cmake.in:46]() |
| `_CMAKE_HIP_DEVICE_RUNTIME_TARGET` | CMake-approved target name for device runtime | [hip-lang-config.cmake.in:123]() |

These variables use CMake's `@VARIABLE@` substitution syntax and are replaced during the HIP build process.

**Sources:** [hip-lang-config.cmake.in:45-46, 123]()

---

## Dependency Management

### Static Build Dependencies

For static builds (when `BUILD_SHARED_LIBS` is `OFF`), the config file automatically finds required AMD runtime dependencies using the `find_dependency` macro.

```mermaid
graph LR
    Config["hip-lang-config.cmake"]
    Check{"!BUILD_SHARED_LIBS?"}
    PrefixPath["Modify CMAKE_PREFIX_PATH"]
    HSA["find_dependency(hsa-runtime64)"]
    Comgr["find_dependency(amd_comgr)"]
    Restore["Restore CMAKE_PREFIX_PATH"]
    
    Config --> Check
    Check -->|Yes| PrefixPath
    PrefixPath --> HSA
    HSA --> Comgr
    Comgr --> Restore
    Check -->|No| Continue["Continue"]
```

**Diagram: Static Build Dependency Resolution**

The dependency resolution process:

1. **Modify search path**: Temporarily adds the package prefix and LLVM path to `CMAKE_PREFIX_PATH`. [hip-lang-config.cmake.in:49]()
2. **Set pointer size**: Temporarily sets `CMAKE_SIZEOF_VOID_P` to 8 to force `lib64` directory searches. [hip-lang-config.cmake.in:53-54]()
3. **Find dependencies**: Locates `hsa-runtime64` and `amd_comgr` packages. [hip-lang-config.cmake.in:56-57]()
4. **Restore state**: Resets `CMAKE_SIZEOF_VOID_P` and restores `CMAKE_PREFIX_PATH` to avoid leaking settings to the parent project. [hip-lang-config.cmake.in:61-62]()

**Sources:** [hip-lang-config.cmake.in:48-63]()

---

## The hip-lang::device Target

### Target Properties

The `hip-lang::device` target is an `INTERFACE` library that configures compilation and linking for HIP device code. Its properties are set using generator expressions that activate only for HIP language compilation.

```mermaid
graph TB
    DeviceTarget["hip-lang::device<br/>(INTERFACE target)"]
    
    subgraph "Compile Properties"
        IncludeDirs["INTERFACE_INCLUDE_DIRECTORIES<br/>$&lt;$&lt;COMPILE_LANGUAGE:HIP&gt;:<br/>${_IMPORT_PREFIX}/include&gt;"]
        SysIncludeDirs["INTERFACE_SYSTEM_INCLUDE_DIRECTORIES<br/>$&lt;$&lt;COMPILE_LANGUAGE:HIP&gt;:<br/>${_IMPORT_PREFIX}/include&gt;"]
        CompileDefs["INTERFACE_COMPILE_DEFINITIONS<br/>$&lt;$&lt;COMPILE_LANGUAGE:HIP&gt;:<br/>__HIP_ROCclr__=1&gt;"]
    end
    
    subgraph "Link Properties"
        LinkOpts["INTERFACE_LINK_OPTIONS<br/>$&lt;$&lt;LINK_LANGUAGE:HIP&gt;:<br/>--hip-link&gt;"]
        CompilerRT["INTERFACE_LINK_OPTIONS<br/>$&lt;$&lt;LINK_LANGUAGE:HIP&gt;:<br/>--rtlib=compiler-rt<br/>-unwindlib=libgcc&gt;"]
    end
    
    DeviceTarget --> IncludeDirs
    DeviceTarget --> SysIncludeDirs
    DeviceTarget --> CompileDefs
    DeviceTarget --> LinkOpts
    DeviceTarget --> CompilerRT
```

**Diagram: hip-lang::device Target Property Configuration**

#### Include Directories and Definitions

The target configures include paths and ROCclr identification macros only when compiling HIP language sources:

- **Includes**: Uses `${_IMPORT_PREFIX}/include` restricted to `COMPILE_LANGUAGE:HIP`. [hip-lang-config.cmake.in:75-76]()
- **Definitions**: Sets `__HIP_ROCclr__=1` to identify the AMD ROCclr backend. [hip-lang-config.cmake.in:85]()

#### Link Options

Two critical link options are configured:

1. **HIP linking flag**: Enables HIP-specific linking behavior via `--hip-link`. [hip-lang-config.cmake.in:89]()
2. **Compiler runtime**: Explicitly links LLVM's `compiler-rt` library and `libgcc` unwinder to support types like `__fp16` and `_Float16`. [hip-lang-config.cmake.in:113]()

**Sources:** [hip-lang-config.cmake.in:74-114]()

---

## Compiler Runtime Detection

The config file verifies and configures `compiler-rt` support, which is mandatory for proper device code support on ROCm.

```mermaid
graph TB
    Start["Configuration Start"]
    DetectOS{"Platform?"}
    SetOption["CLANGRT_LINUX_OPTION=<br/>'-unwindlib=libgcc'"]
    Execute["execute_process:<br/>CMAKE_HIP_COMPILER<br/>-print-libgcc-file-name<br/>--rtlib=compiler-rt<br/>${CLANGRT_LINUX_OPTION}"]
    CheckResult{"Exit Code = 0?"}
    AddFlags["Add --rtlib=compiler-rt<br/>to INTERFACE_LINK_OPTIONS"]
    Error["FATAL_ERROR:<br/>clangrt builtins lib<br/>could not be found"]
    
    Start --> DetectOS
    DetectOS -->|"Linux/Unix"| SetOption
    DetectOS -->|"Windows"| Execute
    SetOption --> Execute
    Execute --> CheckResult
    CheckResult -->|"Success"| AddFlags
    CheckResult -->|"Failure"| Error
```

**Diagram: Compiler-RT Detection and Validation**

### Detection Process

1. **Platform detection**: On non-Windows platforms, it sets `CLANGRT_LINUX_OPTION` to `-unwindlib=libgcc`. [hip-lang-config.cmake.in:100-102]()
2. **Execute compiler**: Runs `CMAKE_HIP_COMPILER` with `-print-libgcc-file-name --rtlib=compiler-rt` to verify the library's availability. [hip-lang-config.cmake.in:104-108]()
3. **Validate result**: If the command fails, it emits a `FATAL_ERROR` as `compiler-rt` linkage is mandatory. [hip-lang-config.cmake.in:116-119]()

**Sources:** [hip-lang-config.cmake.in:100-119]()

---

## Import Prefix Resolution

The config file resolves the HIP installation directory with symlink resolution to ensure paths are absolute and accurate.

```mermaid
graph LR
    ConfigFile["CMAKE_CURRENT_LIST_FILE<br/>(config file path)"]
    RealPath["get_filename_component<br/>REALPATH"]
    Resolved["Resolved path:<br/>/opt/rocm-ver/lib/cmake/<br/>hip-lang/hip-lang-config.cmake"]
    Navigate["Navigate up 4 levels<br/>../../../../"]
    ImportPrefix["_IMPORT_PREFIX<br/>/opt/rocm-ver/"]
    
    ConfigFile --> RealPath
    RealPath --> Resolved
    Resolved --> Navigate
    Navigate --> ImportPrefix
```

**Diagram: Installation Prefix Resolution**

The resolution process navigates four levels up from the `hip-lang-config.cmake` file's real path to reach the installation root. [hip-lang-config.cmake.in:70-71]()

**Sources:** [hip-lang-config.cmake.in:70-71]()

---

## CMake Integration Example

Using `hip-lang` in a modern CMake project requires CMake 3.21+ for the most seamless experience:

```cmake
cmake_minimum_required(VERSION 3.21)
project(MyHIPProject LANGUAGES CXX HIP)

# Find the hip-lang package
find_package(hip-lang REQUIRED)

# Create executable with HIP sources
add_executable(my_app main.cpp kernel.hip)

# Link with HIP device runtime
target_link_libraries(my_app PRIVATE hip-lang::device)
```

### Key Integration Points
- **CMAKE_HIP_COMPILER**: CMake uses this variable to determine the compiler for `.hip` files. This is often passed during configuration: `cmake -DCMAKE_HIP_COMPILER=/opt/rocm/bin/amdclang++ ..`. [docs/install/build.rst:174]()
- **hip-lang::device**: Automatically provides the correct include paths (`/include`) and link options (`--hip-link`, `--rtlib=compiler-rt`). [hip-lang-config.cmake.in:74-114]()
- **_CMAKE_HIP_DEVICE_RUNTIME_TARGET**: The package sets this internal CMake variable to `hip-lang::device` to allow CMake to automatically link the device runtime. [hip-lang-config.cmake.in:123]()

**Sources:** [hip-lang-config.cmake.in:121-124, docs/install/build.rst:174]()

---

# Page: Legacy CMake Integration (FindHIP)

# Legacy CMake Integration (FindHIP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/hipcc_cmake_linker_helper](bin/hipcc_cmake_linker_helper)
- [bin/hipdemangleatp](bin/hipdemangleatp)
- [cmake/FindHIP.cmake](cmake/FindHIP.cmake)
- [cmake/FindHIP/run_hipcc.cmake](cmake/FindHIP/run_hipcc.cmake)
- [cmake/FindHIP/run_make2cmake.cmake](cmake/FindHIP/run_make2cmake.cmake)
- [hip-lang-config.cmake.in](hip-lang-config.cmake.in)

</details>



## Purpose and Scope

This document describes the legacy CMake integration mechanism provided by the `FindHIP.cmake` module. This system enables CMake projects to build HIP applications using the `HIP_ADD_EXECUTABLE` and `HIP_ADD_LIBRARY` macros, which create custom commands that invoke `hipcc` for each source file.

**Note**: This is the legacy integration path for HIP. For modern CMake projects (CMake 3.15+), see [Modern CMake Integration (hip-lang)](#3.2). For information about the hipcc compiler driver itself, see [The hipcc Compiler Driver](#3.1).

The legacy integration is designed for:
- Projects using CMake versions prior to 3.15
- Projects that need explicit per-file compilation control
- Existing projects migrating from older HIP versions

Sources: [cmake/FindHIP.cmake:1-30](), [cmake/FindHIP.cmake:689-773]()

---

## Module Architecture

The legacy FindHIP system consists of three main components that work together to build HIP applications:

### System Architecture Diagram

```mermaid
graph TB
    subgraph "CMake Project"
        USER["User CMakeLists.txt<br/>find_package(HIP)<br/>HIP_ADD_EXECUTABLE"]
    end
    
    subgraph "FindHIP.cmake Module"
        FIND["FindHIP.cmake<br/>Module Discovery"]
        MACROS["Build Macros<br/>HIP_ADD_EXECUTABLE<br/>HIP_ADD_LIBRARY"]
        PREPARE["HIP_PREPARE_TARGET_COMMANDS<br/>Custom Command Generation"]
    end
    
    subgraph "Helper Scripts"
        RUN_HIPCC["run_hipcc.cmake<br/>Per-file Compilation"]
        LINKER_HELPER["hipcc_cmake_linker_helper<br/>Link Stage"]
        RUN_MAKE2CMAKE["run_make2cmake.cmake<br/>Dependency Conversion"]
    end
    
    subgraph "External Tools"
        HIPCC["hipcc Executable"]
        HIPCONFIG["hipconfig Executable"]
        CLANG["clang++ / nvcc"]
    end
    
    USER --> FIND
    FIND --> HIPCONFIG
    HIPCONFIG --> FIND
    USER --> MACROS
    MACROS --> PREPARE
    PREPARE --> RUN_HIPCC
    RUN_HIPCC --> HIPCC
    RUN_HIPCC --> RUN_MAKE2CMAKE
    HIPCC --> CLANG
    MACROS --> LINKER_HELPER
    LINKER_HELPER --> HIPCC
```

Sources: [cmake/FindHIP.cmake:6-776](), [cmake/FindHIP/run_hipcc.cmake:10-177](), [bin/hipcc_cmake_linker_helper:7-16]()

---

## Module Discovery and Configuration

### Finding HIP Installation

When a project calls `find_package(HIP)`, the `FindHIP.cmake` module searches for the HIP installation and configures the build environment.

**Search Paths** (in order):
1. `$ENV{ROCM_PATH}` [cmake/FindHIP.cmake:93-93]()
2. `$ENV{ROCM_PATH}/hip` [cmake/FindHIP.cmake:94-94]()
3. `$ENV{HIP_PATH}` [cmake/FindHIP.cmake:95-95]()
4. Module installation directory (`_IMPORT_PREFIX`) [cmake/FindHIP.cmake:96-96]()

The module locates three key executables:

| Executable | Variable | Purpose |
|------------|----------|---------|
| `hipcc` | `HIP_HIPCC_EXECUTABLE` | HIP compiler driver [cmake/FindHIP.cmake:113-125]() |
| `hipconfig` | `HIP_HIPCONFIG_EXECUTABLE` | Platform/version queries [cmake/FindHIP.cmake:129-141]() |
| `hipcc_cmake_linker_helper` | `HIP_HIPCC_CMAKE_LINKER_HELPER` | Linking helper script [cmake/FindHIP.cmake:147-159]() |

### Platform Detection

The module queries `hipconfig` to determine the target platform and compiler. This logic is also mirrored in the `run_hipcc.cmake` script to ensure consistency during the build phase.

```mermaid
graph LR
    FIND["FindHIP.cmake / run_hipcc.cmake"] --> QUERY["execute_process<br/>hipconfig --platform<br/>hipconfig --compiler<br/>hipconfig --runtime"]
    QUERY --> SET_AMD["HIP_PLATFORM=amd<br/>HIP_COMPILER=clang<br/>HIP_RUNTIME=rocclr"]
    QUERY --> SET_NVIDIA["HIP_PLATFORM=nvidia<br/>HIP_COMPILER=nvcc<br/>HIP_RUNTIME=cuda"]
```

Sources: [cmake/FindHIP.cmake:202-233](), [cmake/FindHIP/run_hipcc.cmake:48-50]()

### Version Detection

Version information is extracted from `hipconfig --version`:

```cmake
execute_process(
    COMMAND ${HIP_HIPCONFIG_EXECUTABLE} --version
    OUTPUT_VARIABLE _hip_version
    ...
)
```
[cmake/FindHIP.cmake:164-170]()

The version string is parsed into components:
- `HIP_VERSION` - Full version string (e.g., "5.3.0") [cmake/FindHIP.cmake:172-172]()
- `HIP_VERSION_MAJOR`, `HIP_VERSION_MINOR`, `HIP_VERSION_PATCH` - Extracted components [cmake/FindHIP.cmake:185-197]()

---

## CMake Variables and Cache Entries

### User-Configurable Variables

These cache variables allow users to customize compilation:

| Variable | Type | Purpose | Scope |
|----------|------|---------|-------|
| `HIP_HIPCC_FLAGS` | STRING | General flags for all files | All platforms [cmake/FindHIP.cmake:13-13]() |
| `HIP_CLANG_FLAGS` | STRING | Flags specific to clang | AMD platform [cmake/FindHIP.cmake:14-14]() |
| `HIP_NVCC_FLAGS` | STRING | Flags specific to nvcc | NVIDIA platform [cmake/FindHIP.cmake:15-15]() |
| `HIP_HIPCC_FLAGS_<CONFIG>` | STRING | Configuration-specific flags | Per-configuration [cmake/FindHIP.cmake:22-22]() |
| `HIP_HOST_COMPILATION_CPP` | BOOL | Use C++ for host code (default: ON) | Host compilation [cmake/FindHIP.cmake:27-27]() |
| `HIP_VERBOSE_BUILD` | BOOL | Print compilation commands (default: OFF) | Build output [cmake/FindHIP.cmake:28-28]() |

Sources: [cmake/FindHIP.cmake:13-28]()

---

## Building Targets with HIP_ADD_EXECUTABLE and HIP_ADD_LIBRARY

### HIP_ADD_EXECUTABLE Macro

The `HIP_ADD_EXECUTABLE` macro creates an executable target from HIP source files. It parses input arguments to separate source files from HIPCC, CLANG, and NVCC options.

Sources: [cmake/FindHIP.cmake:689-750]()

### HIP_ADD_LIBRARY Macro

The `HIP_ADD_LIBRARY` macro creates a library target. It handles library types (STATIC, SHARED, MODULE) and automatically adds `-fPIC` for shared libraries.

Sources: [cmake/FindHIP.cmake:755-773]()

### Source File Classification

The macros classify input files into two categories:

```mermaid
graph TD
    INPUT["Input Files"] --> CHECK_EXT{"File extension<br/>or property"}
    CHECK_EXT -->|".cu or<br/>HIP_SOURCE_PROPERTY_FORMAT"| HIP_FILES["HIP Source Files"]
    CHECK_EXT -->|"Other extensions"| HOST_FILES["Host Source Files"]
    CHECK_EXT -->|"HEADER_FILE_ONLY property"| SKIP["Skip"]
    
    HIP_FILES --> CUSTOM_CMD["Generate Custom<br/>Command"]
    HOST_FILES --> STANDARD["Standard CMake<br/>Compilation"]
    
    CUSTOM_CMD --> RUN_HIPCC["run_hipcc.cmake"]
    STANDARD --> ADD_TARGET["add_executable/<br/>add_library"]
    RUN_HIPCC --> ADD_TARGET
```

Sources: [cmake/FindHIP.cmake:594-603]()

---

## Custom Command Generation Process

### HIP_PREPARE_TARGET_COMMANDS Macro

This is the core of the legacy build system. For each HIP source file, it generates a custom command that invokes CMake to run `run_hipcc.cmake`.

**File Path Computation Flow**:

```mermaid
graph TB
    SOURCE["source_file<br/>(e.g., kernel.cu)"]
    
    SOURCE --> COMPUTE["HIP_COMPUTE_BUILD_PATH<br/>Normalize path"]
    COMPUTE --> BUILD_PATH["hip_build_path<br/>(e.g., src/kernels)"]
    
    BUILD_PATH --> OUTPUT_DIR["hip_compile_output_dir<br/>CMakeFiles/target.dir/src/kernels"]
    
    SOURCE --> BASENAME["get_filename_component<br/>NAME"]
    BASENAME --> GEN_NAME["generated_file_basename<br/>target_generated_kernel.cu.o"]
    
    OUTPUT_DIR --> GENERATED["generated_file<br/>CMakeFiles/target.dir/src/kernels/target_generated_kernel.cu.o"]
    OUTPUT_DIR --> DEP_FILE["cmake_dependency_file<br/>CMakeFiles/target.dir/src/kernels/target_generated_kernel.cu.o.depend"]
    OUTPUT_DIR --> SCRIPT["custom_target_script<br/>CMakeFiles/target.dir/src/kernels/target_generated_kernel.cu.o.cmake"]
```

Sources: [cmake/FindHIP.cmake:436-460](), [cmake/FindHIP.cmake:606-618]()

---

## run_hipcc.cmake Script Execution

The `run_hipcc.cmake` script is the workhorse that actually compiles HIP source files. It is invoked by the custom commands generated by `HIP_PREPARE_TARGET_COMMANDS`.

### Compilation Workflow

```mermaid
graph TB
    START["run_hipcc.cmake<br/>Invoked by CMake"] --> QUERY["Query hipconfig<br/>--platform, --compiler, --runtime"]
    QUERY --> SELECT{"Platform?"}
    
    SELECT -->|"amd + clang"| SET_AMD["__CC = HIP_HIPCC_EXECUTABLE<br/>__CC_FLAGS = HIPCC + CLANG flags"]
    SELECT -->|"nvidia + nvcc"| SET_NVCC["__CC = HIP_HIPCC_EXECUTABLE<br/>__CC_FLAGS = HIPCC + NVCC flags"]
    
    SET_AMD --> GEN_DEP["Generate Dependencies:<br/>hipcc -M source_file<br/>-o dependency.pre"]
    SET_NVCC --> GEN_DEP
    
    GEN_DEP --> CONVERT["Convert Dependencies:<br/>run_make2cmake.cmake<br/>.pre → .tmp → .depend"]
    
    CONVERT --> COMPILE["Compile Source:<br/>hipcc -c source_file<br/>-o generated_file"]
    
    COMPILE --> CHECK_RESULT{"Success?"}
    CHECK_RESULT -->|Yes| DONE["generated_file created"]
    CHECK_RESULT -->|No| ERROR["Remove generated_file<br/>FATAL_ERROR"]
```

Sources: [cmake/FindHIP/run_hipcc.cmake:48-177]()

### Dependency File Generation

The script generates dependency files in three stages:

1. **Generate Makefile-style dependencies**: `hipcc -M source_file` [cmake/FindHIP/run_hipcc.cmake:109-115]()
2. **Convert to CMake format**: Uses `run_make2cmake.cmake` [cmake/FindHIP/run_hipcc.cmake:122-129]()
3. **Atomically update dependency file**: `copy_if_different` [cmake/FindHIP/run_hipcc.cmake:137-139]()

The `run_make2cmake.cmake` script reads the input, strips the target prefix, and converts it into a CMake list assigned to `HIP_HIPCC_DEPEND`. [cmake/FindHIP/run_make2cmake.cmake:22-53]()

---

## Linking with hipcc_cmake_linker_helper

The `hipcc_cmake_linker_helper` script wraps the linking stage to ensure `hipcc` is used as the linker. This is necessary because HIP device code requires special linking steps.

### Linker Helper Script Logic

The helper script determines the compiler and invokes `hipcc` appropriately:

```bash
HIP_COMPILER=$(eval "$HIP_PATH/bin/hipconfig --compiler")
if [ "$HIP_COMPILER" =  "hcc" ]; then
  HCC_HOME=$1 $HIP_PATH/bin/hipcc "${@:2}"
elif [ "$HIP_COMPILER" = "clang" ]; then
  HIP_CLANG_PATH=$1 $HIP_PATH/bin/hipcc "${@:2}"
else
  $HIP_PATH/bin/hipcc "${@:1}"
fi
```
Sources: [bin/hipcc_cmake_linker_helper:9-16]()

---

## Comparison: Legacy vs Modern Integration

### When to Use Legacy Integration

Use the legacy FindHIP integration when:
- **CMake < 3.15**: Modern hip-lang requires CMake 3.15+.
- **Existing projects**: Already using `HIP_ADD_EXECUTABLE`.
- **Per-file control**: Need different flags for specific files via `HIPCC_OPTIONS`.

### Key Differences

| Aspect | Legacy (FindHIP) | Modern (hip-lang) |
|--------|------------------|-------------------|
| CMake mechanism | Custom commands | Native language support |
| Compilation | Per-file via `run_hipcc.cmake` | CMake's built-in rules |
| Linking | `hipcc_cmake_linker_helper` | `CMAKE_HIP_COMPILER` |
| Target properties | Manual macro calls | `hip-lang::device` [hip-lang-config.cmake.in:74-90]() |
| Version File | `FindHIP.cmake` logic | `hip-lang-config.cmake` [hip-lang-config.cmake.in:45-124]() |

Sources: [cmake/FindHIP.cmake:1-776](), [hip-lang-config.cmake.in:1-124]()

---

# Page: Configuration and Versioning

# Configuration and Versioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VERSION](VERSION)
- [bin/hipcc_cmake_linker_helper](bin/hipcc_cmake_linker_helper)
- [bin/hipdemangleatp](bin/hipdemangleatp)
- [cmake/FindHIP.cmake](cmake/FindHIP.cmake)
- [cmake/FindHIP/run_hipcc.cmake](cmake/FindHIP/run_hipcc.cmake)
- [cmake/FindHIP/run_make2cmake.cmake](cmake/FindHIP/run_make2cmake.cmake)
- [docs/faq.rst](docs/faq.rst)
- [docs/how-to/hip_porting_guide.rst](docs/how-to/hip_porting_guide.rst)
- [docs/install/install.rst](docs/install/install.rst)
- [docs/tutorial/saxpy.rst](docs/tutorial/saxpy.rst)
- [hip-lang-config.cmake.in](hip-lang-config.cmake.in)

</details>



This document explains the configuration system and version management in HIP (Heterogeneous-compute Interface for Portability). Understanding how HIP is configured and versioned is essential for building HIP applications, ensuring correct runtime behavior, and maintaining compatibility across different ROCm/HIP versions.

## Version Management

HIP follows a semantic versioning scheme with major, minor, and patch components. The version information is stored in the `VERSION` file at the root of the repository.

### Version Definition Data Flow
The following diagram illustrates how the static `VERSION` file informs the rest of the system's version reporting.

```mermaid
graph TD
    subgraph "Code Entity Space"
        VF["VERSION file"]
        V_MAJ["HIP_VERSION_MAJOR"]
        V_MIN["HIP_VERSION_MINOR"]
        V_PAT["HIP_VERSION_PATCH"]
    end

    VF --> V_MAJ
    VF --> V_MIN
    VF --> V_PAT
    
    V_MAJ -->|"e.g., 7"| SEM["SemVer: 7.13.0"]
    V_MIN -->|"e.g., 13"| SEM
    V_PAT -->|"e.g., 0"| SEM
    
    SEM -->|"Used by"| CFG["hip-lang-config.cmake"]
    SEM -->|"Reported by"| HCFG["hipconfig --version"]
```

Sources: [VERSION:1-6](), [cmake/FindHIP.cmake:162-175]()

The `VERSION` file contains three components that define the current HIP version:
- **Major version**: Incremented for incompatible API changes [VERSION:1-2]()
- **Minor version**: Incremented for functionality additions in a backward-compatible manner [VERSION:3-4]()
- **Patch version**: Incremented for backward-compatible bug fixes [VERSION:5-6]()

## The hipconfig Utility

The `hipconfig` utility is a primary tool for querying the configuration of the HIP installation. It is used both by developers and by build systems like CMake to detect the environment.

### Core Queries
Build systems and scripts frequently invoke `hipconfig` to determine the underlying backend and paths:
- `--platform`: Returns the current target platform (e.g., `amd` or `nvidia`). [cmake/FindHIP/run_hipcc.cmake:48-48]()
- `--compiler`: Returns the compiler being used (e.g., `clang`). [cmake/FindHIP/run_hipcc.cmake:49-49]()
- `--runtime`: Returns the runtime implementation (e.g., `rocclr`). [cmake/FindHIP/run_hipcc.cmake:50-50]()
- `--version`: Returns the HIP version string. [cmake/FindHIP.cmake:165-165]()
- `-l`: Returns the path to the compiler (Clang) installation. [cmake/FindHIP.cmake:47-47]()
- `--cpp_config`: Provides the necessary include paths and defines for compiling host code that interacts with HIP. [docs/faq.rst:165-165]()

### Usage in Helper Scripts
The `hipcc_cmake_linker_helper` script uses `hipconfig --compiler` to determine how to route linking commands, ensuring that the correct environment variables (like `HIP_CLANG_PATH`) are set before calling the compiler driver.

Sources: [bin/hipcc_cmake_linker_helper:9-15](), [cmake/FindHIP.cmake:44-52](), [docs/faq.rst:165-165]()

## Build-Time Configuration

HIP's build-time configuration is primarily managed through CMake. The configuration process determines the target platform, sets up compiler flags, and configures dependencies.

### CMake Configuration Process

The central configuration file is `hip-lang-config.cmake`, which is generated from the template `hip-lang-config.cmake.in`. This file establishes the target properties for HIP applications.

```mermaid
flowchart TD
    subgraph "System Configuration"
        HLC["hip-lang-config.cmake"]
        HT["hip-lang-targets.cmake"]
        VERS["VERSION file"]
    end

    subgraph "Code Entities (Targets)"
        DEV["hip-lang::device"]
        AMD64["hip-lang::amdhip64"]
    end

    HLC -->|"includes"| HT
    HT -->|"defines"| DEV
    HT -->|"defines"| AMD64

    VERS -->|"provides version to"| HLC

    DEV -->|"INTERFACE_COMPILE_DEFINITIONS"| DEF["__HIP_ROCclr__=1"]
    DEV -->|"INTERFACE_LINK_OPTIONS"| LNK["--hip-link"]
    DEV -->|"INTERFACE_LINK_LIBRARIES"| RT["compiler-rt"]
```

Sources: [hip-lang-config.cmake.in:45-124](), [cmake/FindHIP.cmake:162-176]()

### Key Configuration Variables
- `@HIP_COMPILER@`: Templated variable indicating the compiler (e.g., `clang`). [hip-lang-config.cmake.in:45-45]()
- `@HIP_RUNTIME@`: Templated variable indicating the runtime (e.g., `rocclr`). [hip-lang-config.cmake.in:46-46]()
- `CMAKE_HIP_COMPILER`: The path to the HIP compiler used during the `execute_process` to find compiler-rt builtins. [hip-lang-config.cmake.in:105-108]()

### Compiler Runtime Linkage
The configuration system explicitly handles linkage with `compiler-rt` to support low-precision types like `__fp16` and `_Float16`. The script executes `${CMAKE_HIP_COMPILER} -print-libgcc-file-name --rtlib=compiler-rt` to verify the existence of the runtime library before adding it to the `hip-lang::device` target's link options.

Sources: [hip-lang-config.cmake.in:104-119]()

## Configuration in Legacy FindHIP

The legacy `FindHIP.cmake` module provides an alternative configuration path, primarily used for projects that have not yet migrated to the modern `hip-lang` CMake language support.

| Variable | Description | Source |
| :--- | :--- | :--- |
| `HIP_ROOT_DIR` | The base directory of the HIP installation | [cmake/FindHIP.cmake:82-109]() |
| `HIP_HIPCC_EXECUTABLE` | Path to the `hipcc` compiler driver | [cmake/FindHIP.cmake:112-125]() |
| `HIP_VERSION` | Version string computed via `hipconfig --version` | [cmake/FindHIP.cmake:162-175]() |
| `HIP_CLANG_PATH` | Path to the Clang compiler used by HIP | [cmake/FindHIP.cmake:57-65]() |

### Dependency Management
When building or using HIP, several CMake variables define the relationship between components:
- `CMAKE_PREFIX_PATH`: Used to locate dependencies like `hsa-runtime64` and `amd_comgr`. [hip-lang-config.cmake.in:49-57]()
- `HIP_PATH`: Environment variable used for autodetection if HIP is installed in a non-default location. [docs/install/install.rst:38-42]()

Sources: [cmake/FindHIP.cmake:35-66](), [hip-lang-config.cmake.in:48-63](), [docs/install/install.rst:38-42]()

## Runtime Configuration

While much of HIP is configured at build time, the `run_hipcc.cmake` script demonstrates how configuration is applied during the actual compilation of source files. It dynamically queries the platform and compiler to set environment variables like `HIP_CLANG_PATH` before executing the compiler.

Sources: [cmake/FindHIP/run_hipcc.cmake:48-59]()

## Conclusion

The HIP configuration system bridges the gap between the `VERSION` file, the `hipconfig` utility, and the CMake build system. By centralizing versioning in a single file and providing robust discovery through `hipconfig`, HIP ensures that both the runtime and the build tools have a consistent view of the underlying hardware and software stack.

---

# Page: Platform Portability

# Platform Portability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [docs/install/build.rst](docs/install/build.rst)
- [docs/sphinx/_toc.yml.in](docs/sphinx/_toc.yml.in)
- [docs/understand/amd_clr.rst](docs/understand/amd_clr.rst)
- [include/hip/hip_runtime.h](include/hip/hip_runtime.h)
- [include/hip/library_types.h](include/hip/library_types.h)
- [include/hip/texture_types.h](include/hip/texture_types.h)

</details>



## Purpose and Scope

This document describes HIP's platform portability architecture, which enables developers to write GPU code once and compile it for either AMD or NVIDIA hardware. The portability layer uses compile-time platform detection and conditional compilation to route API calls and kernel code to the appropriate backend implementation [include/hip/hip_runtime.h:9-11]().

HIP provides a C++ runtime API and kernel language that is functionally similar to NVIDIA CUDA, allowing for straightforward porting and maintenance of a single codebase for multiple GPU vendors [README.md:3]().

For information about building applications with platform-specific configuration, see [Building with HIP](#3). For details about the AMD-specific and NVIDIA-specific implementations, see [AMD ROCm Backend](#4.2) and [NVIDIA CUDA Backend](#4.3).

## Platform Detection Mechanism

HIP automatically detects the target platform at compile time using preprocessor macros. The platform selection logic ensures that exactly one backend is active during compilation.

### Automatic Platform Detection

```mermaid
graph TB
    START["Compilation Starts"]
    CHECK_CLANG{"Is __clang__<br/>and __HIP__<br/>defined?"}
    CHECK_NVCC{"Is __NVCC__ or<br/>(__clang__ && __CUDA__)<br/>defined?"}
    SET_AMD["Define __HIP_PLATFORM_AMD__"]
    SET_NVIDIA["Define __HIP_PLATFORM_NVIDIA__"]
    SET_HIPCC["Define __HIPCC__"]
    CHECK_ERROR{"Exactly one<br/>platform defined?"}
    COMPILE["Proceed with Compilation"]
    ERROR["Compilation Error:<br/>Must define exactly one platform"]
    
    START --> CHECK_CLANG
    CHECK_CLANG -->|Yes| SET_AMD
    CHECK_CLANG -->|No| CHECK_NVCC
    CHECK_NVCC -->|Yes| SET_NVIDIA
    SET_NVIDIA --> SET_HIPCC
    SET_AMD --> CHECK_ERROR
    SET_HIPCC --> CHECK_ERROR
    CHECK_NVCC -->|No| CHECK_ERROR
    CHECK_ERROR -->|Yes| COMPILE
    CHECK_ERROR -->|No| ERROR
```

**Sources:** [include/hip/hip_runtime.h:40-46](), [include/hip/library_types.h:14-66]()

The platform detection logic operates as follows:

| Condition | Platform | Macro Defined |
|-----------|----------|---------------|
| Compiling with `amdclang++` / `hipcc` | AMD | `__HIP_PLATFORM_AMD__` |
| Compiling with `nvcc` | NVIDIA | `__HIP_PLATFORM_NVIDIA__` |
| Manual Override | User-defined | Must explicitly define one platform macro |

**Sources:** [include/hip/hip_runtime.h:40-46](), [docs/install/build.rst:86]()

## Header Organization Strategy

HIP headers follow a three-tier organization pattern that enables platform abstraction. The top-level headers act as routers that include the correct implementation based on the platform macros.

### Header Architecture

```mermaid
graph TB
    subgraph "Public API Layer"
        HIP_RUNTIME["hip_runtime.h<br/>Main Entry Point"]
        HIP_RUNTIME_API["hip_runtime_api.h<br/>Runtime API Declarations"]
        LIBRARY_TYPES["library_types.h<br/>Common Type Definitions"]
        TEXTURE_TYPES["texture_types.h<br/>Texture Types"]
        HIP_COMMON["hip_common.h<br/>Platform Detection Macros"]
    end
    
    subgraph "Platform Router"
        PLATFORM_CHECK{"__HIP_PLATFORM_AMD__<br/>or<br/>__HIP_PLATFORM_NVIDIA__?"}
    end
    
    subgraph "AMD Implementation"
        AMD_RUNTIME["amd_detail/<br/>amd_hip_runtime.h"]
        AMD_PROF["amd_detail/<br/>hip_prof_str.h"]
    end
    
    subgraph "NVIDIA Implementation"
        NVIDIA_RUNTIME["nvidia_detail/<br/>nvidia_hip_runtime.h"]
        NVIDIA_TYPES["nvidia_detail/<br/>nvidia_hip_runtime_api.h"]
    end
    
    HIP_RUNTIME --> PLATFORM_CHECK
    LIBRARY_TYPES --> PLATFORM_CHECK
    TEXTURE_TYPES --> PLATFORM_CHECK
    
    PLATFORM_CHECK -->|AMD| AMD_RUNTIME
    PLATFORM_CHECK -->|NVIDIA| NVIDIA_RUNTIME
```

**Sources:** [include/hip/hip_runtime.h:40-46](), [include/hip/library_types.h:14-66](), [include/hip/texture_types.h:21-23]()

### Conditional Include Pattern

All major HIP headers follow this conditional compilation pattern:

```cpp
// From hip_runtime.h
#if defined(__HIP_PLATFORM_AMD__) && !defined(__HIP_PLATFORM_NVIDIA__)
#include <hip/amd_detail/amd_hip_runtime.h>
#elif !defined(__HIP_PLATFORM_AMD__) && defined(__HIP_PLATFORM_NVIDIA__)
#include <hip/nvidia_detail/nvidia_hip_runtime.h>
#else
#error ("Must define exactly one of __HIP_PLATFORM_AMD__ or __HIP_PLATFORM_NVIDIA__");
#endif
```

**Sources:** [include/hip/hip_runtime.h:40-46]()

This pattern ensures:
- Exactly one platform implementation is included.
- Compilation fails if both or neither platform is defined.
- No runtime overhead for platform selection (compile-time resolution).

## Dual-Backend Architecture

The following diagram illustrates how a single API call flows through the abstraction layer to the appropriate backend implementation:

### API Call Flow

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant API as "hip_runtime_api.h<br/>Unified API"
    participant Router as "hip_runtime.h<br/>Platform Router"
    participant AMD as "clr/hipamd/src/hip_*.cpp<br/>AMD Implementation"
    participant NVIDIA as "nvidia_detail/*<br/>NVIDIA Implementation"
    participant ROCclr as "rocclr<br/>Compute Runtime"
    participant CUDA as "CUDA Runtime"
    
    App->>Router: #include <hip/hip_runtime.h>
    Router->>Router: Check platform macros
    
    alt __HIP_PLATFORM_AMD__ defined
        Router->>AMD: Include AMD-specific headers
        App->>API: call hipMalloc()
        API->>AMD: hip_memory.cpp implementation
        AMD->>ROCclr: Invoke ROCclr / HSA
    else __HIP_PLATFORM_NVIDIA__ defined
        Router->>NVIDIA: Include NVIDIA-specific headers
        App->>API: call hipMalloc()
        API->>CUDA: Invoke NVIDIA CUDA Runtime
    end
```

**Sources:** [include/hip/hip_runtime.h:40-46](), [CONTRIBUTING.md:35-39](), [docs/understand/amd_clr.rst:22-26]()

## Platform-Specific Implementation Directories

HIP organizes platform-specific implementations in separate directory namespaces:

| Directory | Purpose | Platform |
|-----------|---------|----------|
| `include/hip/amd_detail/` | AMD-specific implementations | AMD GPUs via ROCm |
| `include/hip/nvidia_detail/` | NVIDIA-specific implementations | NVIDIA GPUs via CUDA |
| `include/hip/` (root) | Common API declarations and routers | Platform-agnostic |

### Type Definition Strategy

Platform-specific types are defined conditionally. For example, [include/hip/library_types.h:16-54]() demonstrates this for data types:

On AMD platforms, HIP defines its own types such as:
- `hipDataType` - enumeration for precision types (e.g., `HIP_R_32F`, `HIP_R_16BF`) [include/hip/library_types.h:16-54]()
- `hipTextureObject_t` - opaque texture object [include/hip/texture_types.h:54]()
- `hipTextureAddressMode` - address modes for textures [include/hip/texture_types.h:59-64]()

On NVIDIA platforms, HIP typically includes the corresponding CUDA SDK headers that define equivalent types [include/hip/library_types.h:63]().

**Sources:** [include/hip/library_types.h:14-66](), [include/hip/texture_types.h:21-23](), [include/hip/texture_types.h:59-64]()

## Portability via HIPIFY

To facilitate the transition between platforms, the HIP project utilizes the **hipify-clang** tool. This tool automates the translation of CUDA source code into portable HIP code by mapping CUDA APIs to HIP equivalents [CONTRIBUTING.md:31-33]().

| Feature | CUDA | HIP |
|---------|------|-----|
| Memory Copy | `cudaMemcpy` | `hipMemcpy` |
| Error Handling | `cudaGetLastError` | `hipGetLastError` |
| Driver Types | `cudaError_t` | `hipError_t` |

When contributing new APIs, developers are required to add translations to `hipify-clang` and provide inlined implementations for both the AMD backend (typically in the `clr` repository) and the NVIDIA backend [CONTRIBUTING.md:31-39]().

For details, see [NVIDIA CUDA Backend](#4.3) and the [Porting CUDA Code to HIP](#8.2).

**Sources:** [CONTRIBUTING.md:31-39](), [README.md:3]()

## Summary of Platform Abstraction Strategy

The HIP platform portability mechanism relies on four key techniques:

1.  **Compile-time platform detection** using `__HIP_PLATFORM_AMD__` and `__HIP_PLATFORM_NVIDIA__` macros [include/hip/hip_runtime.h:40-46]().
2.  **Conditional header inclusion** to route to platform-specific implementations in `amd_detail/` or `nvidia_detail/` [include/hip/texture_types.h:21-23]().
3.  **Unified API surface** that presents identical function signatures across platforms, enabling single-source portability [README.md:3]().
4.  **Backend Runtime Mapping**: AMD code maps to the Compute Language Runtime (CLR) containing `hipamd` and `rocclr`, while NVIDIA code maps to the CUDA runtime [docs/understand/amd_clr.rst:11-14](), [CONTRIBUTING.md:35-39]().

For detailed implementation of the abstraction layer, see [Platform Abstraction Architecture](#4.1).

---

# Page: Platform Abstraction Architecture

# Platform Abstraction Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [docs/sphinx/_toc.yml.in](docs/sphinx/_toc.yml.in)
- [docs/tools/example_codes/identifying_compilation_target_platform.cpp](docs/tools/example_codes/identifying_compilation_target_platform.cpp)
- [docs/tools/example_codes/identifying_host_device_compilation_pass.hip](docs/tools/example_codes/identifying_host_device_compilation_pass.hip)
- [include/hip/device_functions.h](include/hip/device_functions.h)
- [include/hip/hip_common.h](include/hip/hip_common.h)
- [include/hip/hip_complex.h](include/hip/hip_complex.h)
- [include/hip/hip_runtime.h](include/hip/hip_runtime.h)
- [include/hip/library_types.h](include/hip/library_types.h)
- [include/hip/math_functions.h](include/hip/math_functions.h)
- [include/hip/texture_types.h](include/hip/texture_types.h)

</details>



## Purpose and Scope

This document describes HIP's platform abstraction layer, which enables a single unified API to target both AMD ROCm and NVIDIA CUDA platforms through compile-time platform selection. The abstraction is implemented through preprocessor macros, conditional compilation, and platform-specific header directories. 

HIP is designed as an extremely thin runtime layer that allows source code to be compiled unmodified through either AMD CLANG or NVCC [include/hip/hip_runtime.h:9-11]().

## Platform Detection Mechanism

HIP determines the target platform at compile time using two mutually exclusive preprocessor macros: `__HIP_PLATFORM_AMD__` and `__HIP_PLATFORM_NVIDIA__`. These macros control all platform-specific code paths throughout the HIP codebase [include/hip/hip_runtime.h:40-46]().

### Automatic Platform Detection

The `include/hip/hip_common.h` file implements automatic platform detection based on the compiler being used [include/hip/hip_common.h:17-33]().

Title: Platform Macro Detection Flow
```mermaid
flowchart TD
    Start["Compilation Begins"]
    CheckClang{"Compiler is<br/>__clang__ &&<br/>__HIP__?"}
    CheckNVCC{"Compiler is<br/>__NVCC__ or<br/>Clang-CUDA?"}
    SetAMD["Define<br/>__HIP_PLATFORM_AMD__"]
    SetNVIDIA["Define<br/>__HIP_PLATFORM_NVIDIA__"]
    SetHIPCC["Define __HIPCC__<br/>if __CUDACC__"]
    Error["Compilation Error:<br/>Must define exactly one platform"]
    Success["Platform Selected"]
    
    Start --> CheckClang
    CheckClang -->|Yes| SetAMD
    CheckClang -->|No| CheckNVCC
    CheckNVCC -->|Yes| SetNVIDIA
    CheckNVCC -->|No| Error
    SetAMD --> Success
    SetNVIDIA --> SetHIPCC
    SetHIPCC --> Success
```

**Platform Detection Logic:**

| Compiler Condition | Platform Macro Defined | Use Case |
|-------------------|----------------------|----------|
| `defined(__clang__) && defined(__HIP__)` | `__HIP_PLATFORM_AMD__` | HIP-Clang compiler targeting AMD GPUs [include/hip/hip_common.h:17-21]() |
| `defined(__NVCC__)` or `(defined(__clang__) && defined(__CUDA__) && !defined(__HIP__))` | `__HIP_PLATFORM_NVIDIA__` | NVCC or Clang-CUDA targeting NVIDIA GPUs [include/hip/hip_common.h:24-27]() |
| Neither condition met | Error | Invalid compilation environment [include/hip/hip_runtime.h:45]() |

Sources: [include/hip/hip_common.h:17-33](), [include/hip/hip_runtime.h:40-46]()

### Device Compilation Detection

The `include/hip/hip_common.h` file defines `__HIP_DEVICE_COMPILE__` to distinguish between host and device code compilation paths based on compiler-specific architecture flags [include/hip/hip_common.h:36-39]().

Title: Device Compilation Logic
```mermaid
graph LR
    HostPath["Host Code Path<br/>__HIP_DEVICE_COMPILE__ = 0"]
    DevicePath["Device Code Path<br/>__HIP_DEVICE_COMPILE__ = 1"]
    AMDDevice["__HCC_ACCELERATOR__ != 0"]
    NVIDIADevice["__CUDA_ARCH__ != 0"]
    
    AMDDevice --> DevicePath
    NVIDIADevice --> DevicePath
    Default --> HostPath
```

Sources: [include/hip/hip_common.h:36-39](), [include/hip/hip_common.h:49-78]()

## Conditional Compilation Strategy

Every HIP header file follows a consistent pattern for platform abstraction. The strategy ensures exactly one platform implementation is active at compile time.

### Standard Header Pattern

Title: Header Routing Strategy
```mermaid
graph TB
    Header["HIP Header File<br/>(e.g., hip_runtime.h)"]
    PlatformCheck{"Check Platform<br/>Macros"}
    AMDInclude["#include<br/>&lt;hip/amd_detail/amd_*.h&gt;"]
    NVIDIAInclude["#include<br/>&lt;hip/nvidia_detail/nvidia_*.h&gt;<br/>or CUDA header"]
    ErrorDirective["#error Must define exactly<br/>one platform"]
    
    Header --> PlatformCheck
    PlatformCheck -->|"__HIP_PLATFORM_AMD__ &&<br/>!__HIP_PLATFORM_NVIDIA__"| AMDInclude
    PlatformCheck -->|"!__HIP_PLATFORM_AMD__ &&<br/>__HIP_PLATFORM_NVIDIA__"| NVIDIAInclude
    PlatformCheck -->|"Both or Neither"| ErrorDirective
```

Sources: [include/hip/hip_runtime.h:40-46]()

### Implementation Examples

**Example 1: hip_runtime.h Platform Routing**
[include/hip/hip_runtime.h:40-46]() demonstrates the canonical pattern:
```cpp
#if defined(__HIP_PLATFORM_AMD__) && !defined(__HIP_PLATFORM_NVIDIA__)
#include <hip/amd_detail/amd_hip_runtime.h>
#elif !defined(__HIP_PLATFORM_AMD__) && defined(__HIP_PLATFORM_NVIDIA__)
#include <hip/nvidia_detail/nvidia_hip_runtime.h>
#else
#error ("Must define exactly one of __HIP_PLATFORM_AMD__ or __HIP_PLATFORM_NVIDIA__");
#endif
```

**Example 2: library_types.h Platform-Specific Enums**
[include/hip/library_types.h:14-66]() routes to either AMD-specific enum values for `hipDataType` or includes the NVIDIA equivalent.
- **AMD path**: Explicitly defines `hipDataType` values like `HIP_R_32F` and `HIP_R_8F_E4M3_FNUZ` [include/hip/library_types.h:16-54]().
- **NVIDIA path**: Includes the underlying `library_types.h` from the CUDA environment [include/hip/library_types.h:63]().

Sources: [include/hip/hip_runtime.h:40-46](), [include/hip/library_types.h:14-66]()

## Header Organization and Include Hierarchy

HIP's header organization separates unified API definitions from platform-specific implementations.

Title: HIP Header Hierarchy
```mermaid
graph TD
    subgraph "Unified Public Headers"
        Runtime["hip_runtime.h<br/>Complete Runtime"]
        Common["hip_common.h<br/>Platform Detection"]
        LibTypes["library_types.h<br/>Data Types"]
        TexTypes["texture_types.h<br/>Texture API"]
    end
    
    subgraph "AMD Implementation (amd_detail/)"
        AMDRuntime["amd_hip_runtime.h"]
        AMDMath["amd_math_functions.h"]
        AMDComplex["amd_hip_complex.h"]
    end
    
    subgraph "NVIDIA Implementation (nvidia_detail/)"
        NVIDIARuntime["nvidia_hip_runtime.h"]
        NVIDIAComplex["nvidia_hip_complex.h"]
        CUDATex["CUDA texture_types.h"]
    end
    
    Runtime --> Common
    Runtime --> AMDRuntime
    Runtime --> NVIDIARuntime
    LibTypes --> Common
    TexTypes --> Common
    
    Common -->|"__HIP_PLATFORM_AMD__"| AMDRuntime
    Common -->|"__HIP_PLATFORM_NVIDIA__"| NVIDIARuntime
```

### Key Include Relationships

| Unified Header | AMD Include Path | NVIDIA Include Path |
|---------------|------------------|---------------------|
| `hip_runtime.h` | `hip/amd_detail/amd_hip_runtime.h` | `hip/nvidia_detail/nvidia_hip_runtime.h` [include/hip/hip_runtime.h:40-46]() |
| `math_functions.h` | `hip/amd_detail/amd_math_functions.h` | NVIDIA math headers (indirect) [include/hip/math_functions.h:18-24]() |
| `device_functions.h` | `hip/amd_detail/amd_device_functions.h` | `device_functions.h` (CUDA) [include/hip/device_functions.h:14-20]() |
| `hip_complex.h` | `hip/amd_detail/amd_hip_complex.h` | `hip/nvidia_detail/nvidia_hip_complex.h` [include/hip/hip_complex.h:14-20]() |
| `texture_types.h` | AMD definitions inline | `texture_types.h` (CUDA) [include/hip/texture_types.h:21-23]() |
| `library_types.h` | AMD definitions inline | `library_types.h` (CUDA) [include/hip/library_types.h:62-63]() |

Sources: [include/hip/hip_runtime.h:40-46](), [include/hip/math_functions.h:18-24](), [include/hip/device_functions.h:14-20](), [include/hip/hip_complex.h:14-20](), [include/hip/texture_types.h:21-23](), [include/hip/library_types.h:62-63]()

## Platform-Specific Implementation Details

### Directory Structure
Platform-specific code is isolated in dedicated directories:
- `include/hip/amd_detail/`: Contains AMD-specific logic (e.g., ROCm/HSA integration).
- `include/hip/nvidia_detail/`: Contains NVIDIA-specific logic (e.g., CUDA runtime wrappers).

### Isolation Strategy
Title: Implementation Isolation Flow
```mermaid
graph LR
    subgraph "Application"
        App["#include <hip/hip_runtime.h>"]
    end
    
    subgraph "Abstraction Layer"
        Unified["hip_runtime.h"]
        Macros["__HIP_PLATFORM_*__"]
    end
    
    subgraph "Backends"
        AMD["amd_detail/"]
        NVIDIA["nvidia_detail/"]
    end
    
    App --> Unified
    Unified --> Macros
    Macros -->|AMD| AMD
    Macros -->|NVIDIA| NVIDIA
```

**Key Principle**: Application code only includes unified headers. The preprocessor routes to the appropriate implementation directory based on platform macros [include/hip/hip_runtime.h:40-46]().

Sources: [include/hip/hip_runtime.h:40-46](), [include/hip/math_functions.h:18-24]()

## Compile-Time Routing Examples

### Example: Texture System Abstraction
The `include/hip/texture_types.h` file demonstrates complex platform abstraction:

- **AMD Platform**: Defines `hipTextureObject_t` as an opaque pointer to `struct __hip_texture` [include/hip/texture_types.h:53-54]() and defines structures like `textureReference` [include/hip/texture_types.h:79-95]() and `hipTextureDesc` [include/hip/texture_types.h:100-112]() manually.
- **NVIDIA Platform**: Simply includes the native `texture_types.h` from the CUDA toolkit [include/hip/texture_types.h:22]().

### Example: Math Functions
The `include/hip/math_functions.h` file routes mathematical functions [include/hip/math_functions.h:18-24]():
- **AMD**: Includes `hip/amd_detail/amd_math_functions.h`.
- **NVIDIA**: Relies on the standard CUDA math environment.

## Error Handling and Validation
Every HIP header that depends on platform selection includes validation to ensure exactly one platform is defined.

Title: Platform Macro Validation
```mermaid
graph TD
    Start["Preprocessor Check"]
    Both["Both Macros Defined?"]
    Neither["Neither Macro Defined?"]
    Valid["Valid Selection"]
    Error["#error Directive"]
    
    Start --> Both
    Both -->|Yes| Error
    Both -->|No| Neither
    Neither -->|Yes| Error
    Neither -->|No| Valid
```

Standard error directive used throughout the codebase:
`#error ("Must define exactly one of __HIP_PLATFORM_AMD__ or __HIP_PLATFORM_NVIDIA__");` [include/hip/hip_runtime.h:45]().

Sources: [include/hip/hip_runtime.h:40-46](), [include/hip/library_types.h:62-66](), [include/hip/texture_types.h:169-171](), [include/hip/math_functions.h:22-24](), [include/hip/device_functions.h:18-20](), [include/hip/hip_complex.h:18-20]()

---

# Page: AMD ROCm Backend

# AMD ROCm Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.jenkins/Jenkinsfile](.jenkins/Jenkinsfile)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [docs/install/build.rst](docs/install/build.rst)
- [docs/sphinx/_toc.yml.in](docs/sphinx/_toc.yml.in)
- [docs/understand/amd_clr.rst](docs/understand/amd_clr.rst)

</details>



## Purpose and Scope

This document describes the AMD ROCm backend implementation of HIP, which provides GPU acceleration on AMD hardware through the ROCm software stack. The AMD backend consists of platform-specific headers, runtime dependencies, compiler integration, and device management interfaces that map HIP API calls to AMD's Compute Language Runtime (CLR) and the HSA (Heterogeneous System Architecture) runtime.

The AMD backend is characterized by its reliance on the **CLR (Compute Language Runtime)**, which encapsulates **ROCclr**, **HIPAMD**, and **OpenCL** implementations [docs/understand/amd_clr.rst:11-14](), [docs/install/build.rst:41-45]().

---

## Platform Detection and Macro Definitions

The AMD backend is activated through the `__HIP_PLATFORM_AMD__` preprocessor macro, which controls conditional compilation throughout the HIP codebase. This macro is typically defined when compiling with the AMD GPU compiler toolchain.

### Platform Detection Mechanism

```mermaid
graph TB
    subgraph "Compilation_Environment_Detection"
        CLANG["Compiler: amdclang++ / hipcc"]
        NVCC["Compiler: nvcc"]
    end
    
    subgraph "Macro_Definition"
        AUTO_AMD["__HIP_PLATFORM_AMD__"]
        AUTO_NVIDIA["__HIP_PLATFORM_NVIDIA__"]
    end
    
    subgraph "Header_Routing"
        COMMON["hip_common.h<br/>Platform detection logic"]
        RUNTIME["hip_runtime.h<br/>Routes to backend"]
        AMD_DETAIL["amd_detail/amd_hip_runtime.h<br/>AMD implementation"]
    end
    
    CLANG --> AUTO_AMD
    NVCC --> AUTO_NVIDIA
    
    AUTO_AMD --> COMMON
    AUTO_NVIDIA --> COMMON
    
    COMMON --> RUNTIME
    
    RUNTIME -->|"#if __HIP_PLATFORM_AMD__"| AMD_DETAIL
```

The build system facilitates this by defining `__HIP_PLATFORM_AMD__` (and historically `__HIP_ROCclr__`) for AMD targets during the CMake configuration and compilation phases [docs/install/build.rst:84-91]().

### Conditional Compilation Pattern

Throughout the HIP headers, conditional compilation follows this pattern:

```mermaid
graph LR
    HEADER["HIP Public Header<br/>(e.g., hip_runtime.h)"]
    
    AMD_CHECK{"#if __HIP_PLATFORM_AMD__"}
    NVIDIA_CHECK{"#elif __HIP_PLATFORM_NVIDIA__"}
    
    AMD_IMPL["#include amd_detail/..."]
    NVIDIA_IMPL["#include nvidia_detail/..."]
    
    HEADER --> AMD_CHECK
    AMD_CHECK -->|"true"| AMD_IMPL
    AMD_CHECK -->|"false"| NVIDIA_CHECK
    NVIDIA_CHECK -->|"true"| NVIDIA_IMPL
```

**Sources:** [docs/understand/amd_clr.rst:11-14](), [docs/install/build.rst:84-91](), [CONTRIBUTING.md:27-39]()

---

## Runtime Stack Architecture: CLR and ROCclr

The AMD backend relies on a layered runtime stack known as the **Compute Language Runtime (CLR)**. This stack translates HIP API calls into GPU operations on AMD hardware.

### AMD CLR Components

The CLR repository contains the source code for AMD's compute language runtimes [docs/understand/amd_clr.rst:11-14]():

*   **hipamd**: Contains the implementation of the HIP language specifically for the AMD platform [docs/understand/amd_clr.rst:22-22](). Implementation files typically follow the naming convention `hip_*.cpp` within this component [CONTRIBUTING.md:37-38]().
*   **rocclr**: The ROCm Compute Runtime used as a common foundation for both HIP and OpenCL [docs/understand/amd_clr.rst:26-26]().
*   **opencl**: The OpenCL implementation for AMD [docs/understand/amd_clr.rst:24-24]().

### Runtime Stack Diagram

```mermaid
graph TB
    subgraph "Application_Layer"
        APP["HIP Application"]
    end
    
    subgraph "HIP_Runtime_Layer_CLR"
        HIP_API["HIP API (hip_runtime_api.h)"]
        HIPAMD["hipamd (CLR Project)<br/>hip_*.cpp"]
        ROCCLR["rocclr (CLR Project)<br/>ROCm Compute Runtime"]
    end
    
    subgraph "Low_Level_ROCm"
        HSA["HSA Runtime<br/>(hsa-runtime64)"]
        COMGR["Code Object Manager<br/>(amd_comgr)"]
    end
    
    subgraph "Hardware"
        KFD["Kernel Fusion Driver<br/>(/dev/kfd)"]
        GPU["AMD GPU<br/>(GCN/CDNA/RDNA)"]
    end
    
    APP --> HIP_API
    HIP_API -->|"Calls implementation in"| HIPAMD
    HIPAMD -->|"Uses"| ROCCLR
    ROCCLR -->|"Interfaces with"| HSA
    ROCCLR -->|"Manages binaries via"| COMGR
    HSA --> KFD
    KFD --> GPU
```

### Dependencies
The AMD backend requires several critical dependencies for both building and execution:
*   **HSA Runtime**: The low-level interface for agent discovery and memory management [docs/install/build.rst:105-108]().
*   **AMD LLVM (rocm-llvm-dev)**: Provides the underlying compiler infrastructure for HIP-Clang [docs/install/build.rst:29-33]().
*   **Device Libraries**: Located in `<ROCM_PATH>/lib`, these provide bitcode libraries for GPU-specific functions [docs/install/build.rst:109-111]().

**Sources:** [docs/understand/amd_clr.rst:11-26](), [docs/install/build.rst:105-111](), [CONTRIBUTING.md:37-39]()

---

## HIP-Clang Compiler

The primary compiler for the AMD ROCm backend is **HIP-Clang** (often invoked as `amdclang++` or via the `hipcc` wrapper).

### Compilation Workflow
HIP-Clang supports both offline and runtime (JIT) compilation [docs/index.md:43]().

1.  **Host-code compilation**: `amdclang++` or `hipcc` compiles the host C++ code.
2.  **Device-code compilation**: The device code is compiled into assembly or binary and embedded into the host object file using the offloading toolchain [docs/install/build.rst:174-175]().

### Target GPU Architectures (GFX IP)
AMD hardware is identified by **GFX IP** versions, which specify instruction formats and compute features. These are passed to the compiler using the `--offload-arch` flag [docs/install/build.rst:175-179]().

| GFX IP | Example Products |
| :--- | :--- |
| `gfx908` | Instinct MI100 [.jenkins/Jenkinsfile:100-100]() |
| `gfx1200` | Latest RDNA/CDNA architectures [docs/install/build.rst:179-180]() |

**Sources:** [docs/install/build.rst:169-180](), [.jenkins/Jenkinsfile:100-100](), [docs/index.md:35-43]()

---

## AMD GPU Hardware Implementation

The AMD ROCm backend maps HIP's execution model to specific hardware components on AMD GPUs.

### Hierarchical Organization
The programming model maps high-level HIP constructs to physical hardware entities:

1.  **Workgroups (Blocks)**: Mapped to Compute Units (CU).
2.  **Wavefronts (Warps)**: The unit of scheduling on the hardware.
3.  **Threads**: Individual lanes within a wavefront executing on SIMD units.

### Hardware Mapping Diagram

```mermaid
graph LR
    subgraph "HIP_Code_Entities"
        KRN["__global__ Kernel"]
        BLK["Block / Workgroup"]
        THR["Thread lane"]
    end
    
    subgraph "AMD_Hardware_Entities"
        DISPATCH["Command Processor / SPI"]
        CU["Compute Unit (CU)"]
        SIMD["SIMD Unit / ALU"]
    end
    
    KRN -->|"Dispatched by"| DISPATCH
    BLK -->|"Scheduled onto"| CU
    THR -->|"Executed by"| SIMD
```

**Sources:** [docs/index.md:32-34](), [README.md:3-4]()

---

## Building the AMD Backend from Source

Building the HIP runtime for AMD requires the `clr`, `hip`, and `hipcc` projects from the ROCm repository [docs/install/build.rst:41-45](), [.jenkins/Jenkinsfile:5-32]().

### Build Process
The build is performed using CMake, targeting the `amd` platform and pointing to the common HIP headers [docs/install/build.rst:84-91]():

```bash
cmake \
  -DHIP_COMMON_DIR="$HIP_DIR" \
  -DHIP_PLATFORM=amd \
  -DCMAKE_PREFIX_PATH="/opt/rocm/" \
  -DCLR_BUILD_HIP=ON \
  -DCLR_BUILD_OCL=OFF \
  ..
```

### Path Configuration
*   **HSA**: Found in `<ROCM_PATH>` or via `HSA_PATH` [docs/install/build.rst:105-108]().
*   **Device Library**: Located in `<ROCM_PATH>/lib` or via `DEVICE_LIB_PATH` [docs/install/build.rst:109-111]().
*   **HIPCC**: The compiler driver location must be provided during build via `-DHIPCC_BIN_DIR` [.jenkins/Jenkinsfile:45-45]().

**Sources:** [docs/install/build.rst:74-94](), [docs/understand/amd_clr.rst:49-57](), [.jenkins/Jenkinsfile:35-53]()

---

## Profiling and Diagnostics on AMD

The AMD backend supports specialized profiling tools and environment variables to analyze kernel performance and runtime behavior.

### Profiling and Diagnostics Tools
*   **hip_prof_gen.py**: A tool used to generate the `hip_prof_str.h` header, which allows ROCm tools like `rocprofiler` and `roctracer` to track HIP APIs [docs/install/build.rst:119-123]().
*   **HIP_PRINT_ENV**: Setting this environment variable prints all HIP-related environment variables and their values [CONTRIBUTING.md:84-84]().
*   **AMD_LOG_LEVEL**: Used for enabling internal runtime logging to debug API calls and resource management.
*   **HIP_INIT_API()**: A macro placed at the start of top-level HIP APIs to ensure runtime initialization and construct strings for CodeXL/tracing [CONTRIBUTING.md:80-80]().

### Test Infrastructure
The AMD backend is validated using the `hip-tests` suite, which utilizes the `catch` framework and is compiled with `amdclang++` [.jenkins/Jenkinsfile:55-75](), [docs/install/build.rst:151-154]().

**Sources:** [docs/install/build.rst:119-146](), [CONTRIBUTING.md:80-86](), [.jenkins/Jenkinsfile:78-91]()

---

# Page: NVIDIA CUDA Backend

# NVIDIA CUDA Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Jenkinsfile](Jenkinsfile)
- [README.md](README.md)
- [bin/hipcc_cmake_linker_helper](bin/hipcc_cmake_linker_helper)
- [bin/hipdemangleatp](bin/hipdemangleatp)
- [cmake/FindHIP.cmake](cmake/FindHIP.cmake)
- [cmake/FindHIP/run_hipcc.cmake](cmake/FindHIP/run_hipcc.cmake)
- [cmake/FindHIP/run_make2cmake.cmake](cmake/FindHIP/run_make2cmake.cmake)
- [docker/dockerfile-build-ubuntu-16.04](docker/dockerfile-build-ubuntu-16.04)
- [docker/dockerfile-hip-ubuntu-16.04](docker/dockerfile-hip-ubuntu-16.04)
- [docs/index.md](docs/index.md)
- [docs/sphinx/_toc.yml.in](docs/sphinx/_toc.yml.in)
- [hip-lang-config.cmake.in](hip-lang-config.cmake.in)
- [install.sh](install.sh)

</details>



## Purpose and Scope

This page documents the NVIDIA CUDA backend implementation of HIP, which enables HIP applications to compile and run on NVIDIA GPUs. The NVIDIA backend functions primarily as a thin wrapper that forwards HIP API calls to their CUDA equivalents, allowing portable GPU code to target NVIDIA hardware by leveraging existing NVIDIA CUDA runtime dependencies and the `nvcc` compiler.

For information about the AMD ROCm backend, see page [4.2](). For the platform abstraction architecture that enables dual-platform support, see page [4.1](). For compiler integration with `hipcc`, see page [3.1]().

## Platform Detection and Macro Definitions

The NVIDIA platform is automatically detected through preprocessor macros that identify the compiler and compilation environment. This detection logic is central to the header organization.

### Automatic Platform Detection

The `__HIP_PLATFORM_NVIDIA__` macro is automatically defined when HIP code is compiled with NVIDIA toolchains. The detection logic is implemented in `hip_common.h`.

**Detection triggers:**
- `__NVCC__` is defined (compiling with NVIDIA's `nvcc` compiler).
- `__clang__` with `__CUDA__` but not `__HIP__` (compiling with clang in CUDA mode).
- When detected, the system also defines `__HIPCC__` if `__CUDACC__` is present.

### Platform Detection Flow

Title: HIP Platform Detection Logic
```mermaid
graph TB
    Start["Compilation Begins"]
    CheckNVCC{"__NVCC__ defined?"}
    CheckClang{"__clang__ && __CUDA__ && !__HIP__?"}
    DefineNvidia["Define __HIP_PLATFORM_NVIDIA__"]
    CheckCudacc{"__CUDACC__ defined?"}
    DefineHipcc["Define __HIPCC__"]
    Continue["Continue Compilation"]
    
    Start --> CheckNVCC
    CheckNVCC -->|Yes| DefineNvidia
    CheckNVCC -->|No| CheckClang
    CheckClang -->|Yes| DefineNvidia
    CheckClang -->|No| Continue
    DefineNvidia --> CheckCudacc
    CheckCudacc -->|Yes| DefineHipcc
    CheckCudacc -->|No| Continue
    DefineHipcc --> Continue
```

**Sources:** [include/hip/hip_common.h:39-49]()

## Header Organization and Forwarding Pattern

The NVIDIA backend follows a consistent pattern where HIP headers conditionally forward to CUDA headers based on the platform macro. This creates a minimal translation layer that maps HIP types and functions to their CUDA equivalents.

### Conditional Compilation Pattern

Every major HIP header file uses the same three-way conditional compilation structure to separate AMD and NVIDIA logic:

```cpp
#if defined(__HIP_PLATFORM_AMD__) && !defined(__HIP_PLATFORM_NVIDIA__)
    // AMD implementation
#elif !defined(__HIP_PLATFORM_AMD__) && defined(__HIP_PLATFORM_NVIDIA__)
    // NVIDIA implementation - typically includes CUDA headers
#else
    #error ("Must define exactly one of __HIP_PLATFORM_AMD__ or __HIP_PLATFORM_NVIDIA__");
#endif
```

### Header Forwarding Architecture

Title: Header Forwarding Architecture
```mermaid
graph LR
    subgraph "HIP_Public_Headers"
        RUNTIME["hip_runtime.h"]
        DRIVER["driver_types.h"]
        DEVICE["device_functions.h"]
        VECTOR["hip_vector_types.h"]
        LIBRARY["library_types.h"]
        TEXTURE["texture_types.h"]
        FP16["hip_fp16.h"]
        COMPLEX["hip_complex.h"]
        CHANNEL["channel_descriptor.h"]
        MATH["math_functions.h"]
    end
    
    subgraph "Platform_Check"
        PLAT_CHECK["Preprocessor: __HIP_PLATFORM_NVIDIA__"]
    end
    
    subgraph "NVIDIA_Headers"
        CUDA_RUNTIME["cuda_runtime.h"]
        CUDA_DRIVER["driver_types.h"]
        CUDA_DEVICE["device_functions.h"]
        CUDA_VECTOR["vector_types.h"]
        CUDA_LIBRARY["library_types.h"]
        CUDA_TEXTURE["texture_types.h"]
        CUDA_FP16["cuda_fp16.h"]
    end
    
    subgraph "nvidia_detail_Directory"
        NV_RUNTIME["nvidia_hip_runtime_api.h"]
        NV_HIPRTC["nvidia_hiprtc.h"]
    end
    
    RUNTIME --> PLAT_CHECK
    DRIVER --> PLAT_CHECK
    DEVICE --> PLAT_CHECK
    VECTOR --> PLAT_CHECK
    LIBRARY --> PLAT_CHECK
    TEXTURE --> PLAT_CHECK
    FP16 --> PLAT_CHECK
    COMPLEX --> PLAT_CHECK
    CHANNEL --> PLAT_CHECK
    MATH --> PLAT_CHECK
    
    PLAT_CHECK -->|"Forward to CUDA"| CUDA_RUNTIME
    PLAT_CHECK -->|"Forward to CUDA"| CUDA_DRIVER
    PLAT_CHECK -->|"Forward to CUDA"| CUDA_DEVICE
    PLAT_CHECK -->|"Forward to CUDA"| CUDA_VECTOR
    PLAT_CHECK -->|"Forward to CUDA"| CUDA_LIBRARY
    PLAT_CHECK -->|"Forward to CUDA"| CUDA_TEXTURE
    PLAT_CHECK -->|"Forward to CUDA"| CUDA_FP16
    
    PLAT_CHECK -->|"nvidia_detail"| NV_RUNTIME
    PLAT_CHECK -->|"nvidia_detail"| NV_HIPRTC
```

**Sources:** [include/hip/hip_runtime.h:56-62](), [include/hip/driver_types.h:35-38](), [include/hip/device_functions.h:30-36](), [include/hip/hip_vector_types.h:31-39](), [include/hip/library_types.h:78-82](), [include/hip/texture_types.h:37-39](), [include/hip/hip_fp16.h:27-42](), [include/hip/hip_complex.h:30-36](), [include/hip/channel_descriptor.h:31-37](), [include/hip/math_functions.h:34-40](), [CONTRIBUTING.md:35-36]()

## Implementation Strategy

The NVIDIA backend employs a direct pass-through strategy where HIP types and functions map directly to CUDA equivalents.

### Direct Header Inclusion

For most APIs, the NVIDIA backend simply includes the corresponding CUDA header, relying on API compatibility.

*   **Driver Types**: Includes CUDA's `driver_types.h` directly when `__HIP_PLATFORM_NVIDIA__` is defined [include/hip/driver_types.h:35-38]().
*   **Device Functions**: Includes CUDA's `<device_functions.h>` directly [include/hip/device_functions.h:32-34]().
*   **Vector Types**: Includes CUDA's `<vector_types.h>` directly [include/hip/hip_vector_types.h:35-37]().

### Macro-Based Type Mapping

Some headers define macro aliases to map HIP names to CUDA names. For example, FP16 support maps HIP constants to `CUDART` equivalents:

| HIP Constant | CUDA/CUDART Equivalent |
|--------------|------------------------|
| `HIPRT_INF_FP16` | `CUDART_INF_FP16` |
| `HIPRT_MAX_NORMAL_FP16` | `CUDART_MAX_NORMAL_FP16` |

**Sources:** [include/hip/hip_fp16.h:31-37]()

## Compiler and Build Integration

The NVIDIA backend integrates with the NVIDIA CUDA Compiler (`nvcc`) for device code compilation. This is managed by the `hipcc` compiler driver and CMake modules.

### nvcc Integration Flow

Title: Compilation Routing to NVCC
```mermaid
sequenceDiagram
    participant Dev as Developer
    participant hipcc as hipcc Driver
    participant hipconfig as hipconfig Utility
    participant nvcc as NVCC Compiler
    participant CUDA as CUDA Toolkit
    
    Dev->>hipcc: Compile HIP code
    hipcc->>hipconfig: Query platform (--platform)
    hipconfig-->>hipcc: "nvidia"
    hipcc->>nvcc: Route compilation to nvcc
    Note over nvcc: Compiles device code<br/>using CUDA backend
    nvcc->>CUDA: Link with CUDA libraries (libcudart)
    CUDA-->>nvcc: Compiled binary
    nvcc-->>hipcc: Object files
    hipcc-->>Dev: Final executable
```

**Sources:** [cmake/FindHIP/run_hipcc.cmake:48-62](), [cmake/FindHIP.cmake:112-121](), [bin/hipcc_cmake_linker_helper:9-16]()

### Build Configuration and Flags

The `hipcc` compiler driver and `run_hipcc.cmake` script manage the selection of compiler flags based on the target platform.

*   **Platform Detection**: `run_hipcc.cmake` executes `${HIP_HIPCONFIG_EXECUTABLE} --platform` to determine the environment [cmake/FindHIP/run_hipcc.cmake:48]().
*   **Compiler Selection**: If the platform is not "amd", the compiler is set to `HIP_HIPCC_EXECUTABLE` (which wraps `nvcc`) and flags from `HIP_NVCC_FLAGS` are applied [cmake/FindHIP/run_hipcc.cmake:51-62]().
*   **CMake Variables**: `FindHIP.cmake` defines `HIP_NVCC_FLAGS` as a cache string for user-defined NVIDIA-specific flags [cmake/FindHIP.cmake:15-16]().

### CMake Variable Mappings

| CMake Variable | Purpose |
|----------------|---------|
| `HIP_NVCC_FLAGS` | Semicolon delimited flags for `nvcc` [cmake/FindHIP.cmake:15]() |
| `HIP_NVCC_FLAGS_<CONFIG>` | Configuration-specific flags (Debug, Release, etc.) [cmake/FindHIP.cmake:24]() |
| `HIP_HIPCC_EXECUTABLE` | Path to the `hipcc` driver [cmake/FindHIP.cmake:113]() |

## Porting and Contribution

When contributing to the NVIDIA backend, developers must ensure that the implementation maintains parity with CUDA APIs.

*   **NVIDIA Implementation**: New HIP features must have an inlined NVIDIA implementation in `nvidia_hip_runtime_api.h` (typically located in the `hipother` repository) [CONTRIBUTING.md:35-36]().
*   **API Parity**: Contributors wishing to submit new HIP features (functions, classes, types) should ensure they resemble CUDA APIs [CONTRIBUTING.md:27-28]().
*   **Documentation**: Any differences or limitations of HIP APIs compared to CUDA APIs must be documented [CONTRIBUTING.md:28]().

**Sources:** [CONTRIBUTING.md:27-36]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/hip/hip_bf16.h](include/hip/hip_bf16.h)
- [include/hip/hip_bfloat16.h](include/hip/hip_bfloat16.h)
- [include/hip/hip_cooperative_groups.h](include/hip/hip_cooperative_groups.h)
- [include/hip/hip_ext.h](include/hip/hip_ext.h)
- [include/hip/hip_gl_interop.h](include/hip/hip_gl_interop.h)
- [include/hip/hip_hcc.h](include/hip/hip_hcc.h)
- [include/hip/hip_math_constants.h](include/hip/hip_math_constants.h)
- [include/hip/hip_texture_types.h](include/hip/hip_texture_types.h)
- [include/hip/hiprtc.h](include/hip/hiprtc.h)
- [include/hip/linker_types.h](include/hip/linker_types.h)

</details>



This document covers the advanced capabilities of the HIP (Heterogeneous-compute Interface for Portability) system that extend beyond the basic runtime functionality. Here you'll find information about runtime compilation, extended kernel launching features, specialized memory operations, and other advanced functionality. For information about basic HIP runtime capabilities, see [HIP Runtime API](#2).

## 5.1. Runtime Compilation (HIPRTC)

The HIP Runtime Compilation (HIPRTC) API enables dynamic compilation of device code at runtime, allowing applications to generate and compile kernels on-the-fly. This is essential for applications where kernel logic depends on runtime-defined parameters.

```mermaid
flowchart TD
    subgraph "HIPRTC JIT Pipeline"
        B["hiprtcCreateProgram"]
        C["hiprtcCompileProgram"]
        D["hiprtcGetCode / hiprtcGetBitcode"]
    end
    
    subgraph "Module Management"
        E["hipModuleLoadData"]
        F["hipModuleGetFunction"]
    end

    A["Application Code"] --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G["hipModuleLaunchKernel"]
    
    style B stroke-dasharray: 5 5
    style C stroke-dasharray: 5 5
    style D stroke-dasharray: 5 5
```

HIPRTC provides a set of functions to create, compile, and extract information from HIP programs at runtime:

| Function | Description |
|----------|-------------|
| `hiprtcCreateProgram` | Creates a program from source code. |
| `hiprtcCompileProgram` | Compiles the program with specified options. |
| `hiprtcAddNameExpression` | Adds a name expression for extracting kernel names. |
| `hiprtcGetCode` | Gets compiled code (binary) from the program. |
| `hiprtcGetBitcode` | Gets LLVM bitcode from the program. |
| `hiprtcGetLoweredName` | Gets the mangled/lowered name for a kernel. |

HIPRTC also supports linking operations for combining multiple bitcode or object files into a single executable module. It utilizes `hipJitOption` to control compiler behavior such as optimization levels and debug info generation [include/hip/linker_types.h:31-72]().

For details, see [Runtime Compilation (HIPRTC)](#5.1).

Sources: [include/hip/hiprtc.h:39-53](), [include/hip/linker_types.h:31-72](), [include/hip/linker_types.h:76-91]()

## 5.2. Extended Kernel Launch APIs

HIP provides extended functionality for kernel launching through the `hip_ext.h` header, offering additional control over kernel execution and profiling.

```mermaid
flowchart LR
    subgraph "hip_ext.h Launch Entities"
        B["hipExtLaunchKernel"]
        C["hipExtLaunchKernelGGL"]
        D["hipExtModuleLaunchKernel"]
    end

    A["Application"] --> B
    A --> C
    A --> D
    
    B --> E["hipExtAnyOrderLaunch flag"]
    C --> F["Start/Stop Event Tracking"]
    D --> G["Dynamic Shared Memory"]
```

The extended kernel launching API provides several benefits:
1. **Fine-grained event control**: Specify `startEvent` and `stopEvent` to track kernel execution time precisely [include/hip/hip_ext.h:39-42]().
2. **Any-order execution**: Use the `hipExtAnyOrderLaunch` flag to indicate that kernels can be executed in any order, potentially improving throughput [include/hip/hip_ext.h:43-44]().
3. **Template-based launches**: `hipExtLaunchKernelGGL` simplifies passing variadic arguments to kernels [include/hip/hip_ext.h:124-128]().

For details, see [Extended Kernel Launch APIs](#5.2).

Sources: [include/hip/hip_ext.h:55-62](), [include/hip/hip_ext.h:99-102](), [include/hip/hip_ext.h:124-128]()

## 5.3. Low-Precision Numeric Types

HIP supports several low-precision data types essential for AI/ML workloads and high-performance computing where reduced precision is acceptable for higher throughput.

| Header | Type | Description |
|--------|------|-------------|
| `hip_fp16.h` | `__half` | 16-bit half-precision floating point. |
| `hip_bfloat16.h` | `hip_bfloat16` | 16-bit brain floating point (AMD specific header) [include/hip/hip_bfloat16.h:19](). |
| `hip_bf16.h` | `__nv_bfloat16` | Portable BFloat16 wrapper [include/hip/hip_bf16.h:13-18](). |
| `hip_fp8.h` | `__hip_fp8` | 8-bit floating point types. |

These headers provide the necessary structures and device-side arithmetic operators to utilize hardware-accelerated low-precision units.

For details, see [Low-Precision Numeric Types](#5.3).

Sources: [include/hip/hip_bfloat16.h:7-24](), [include/hip/hip_bf16.h:7-20]()

## 5.4. Cooperative Groups

The Cooperative Groups programming model provides a flexible way to manage groups of threads that can communicate and synchronize. Unlike standard `__syncthreads()`, which only synchronizes within a block, Cooperative Groups allows for:
- **Tiled Groups**: Sub-groups within a block (e.g., warps or smaller tiles).
- **Cooperative Launches**: Synchronization across multiple thread blocks in a grid.
- **Collective Operations**: Group-wide reductions and scans.

The primary entry point is `hip_cooperative_groups.h`, which abstracts platform-specific implementations via `amd_hip_cooperative_groups.h` or `nvidia_hip_cooperative_groups.h` [include/hip/hip_cooperative_groups.h:20-28]().

For details, see [Cooperative Groups](#5.4).

Sources: [include/hip/hip_cooperative_groups.h:7-30]()

## 5.5. Deprecated Features

HIP maintains a list of deprecated features to guide developers toward modern APIs. Key areas of deprecation include:

1. **HCC Support**: The `hip_hcc.h` header is deprecated; users should migrate to `hip_ext.h` [include/hip/hip_hcc.h:9-10]().
2. **Legacy Launchers**: `hipHccModuleLaunchKernel` is deprecated in favor of `hipExtModuleLaunchKernel` [include/hip/hip_ext.h:67-75]().
3. **Texture References**: Legacy texture references are being replaced by Texture Objects (`hipTextureObject_t`).
4. **Context Management**: Older context-based APIs are being phased out in favor of the more modern Runtime API.

For details, see [Deprecated Features](#5.5).

Sources: [include/hip/hip_hcc.h:7-11](), [include/hip/hip_ext.h:64-75]()

## 5.6. Texture and Surface Operations

HIP provides advanced texture and surface capabilities for GPU-optimized image and memory access patterns. Texture operations provide optimized memory access with features like hardware filtering and automatic boundary handling [include/hip/hip_texture_types.h:8-13]().

Key texture-related headers include:
- `hip/texture_types.h`: Core texture type definitions [include/hip/hip_texture_types.h:11]().
- `hip/hip_gl_interop.h`: Support for OpenGL interoperability [include/hip/hip_gl_interop.h:10-16]().

Sources: [include/hip/hip_texture_types.h:1-14](), [include/hip/hip_gl_interop.h:1-18]()

---

# Page: Runtime Compilation (HIPRTC)

# Runtime Compilation (HIPRTC)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.wordlist.txt](.wordlist.txt)
- [docs/how-to/hip_rtc.rst](docs/how-to/hip_rtc.rst)
- [docs/reference/error_codes.rst](docs/reference/error_codes.rst)
- [docs/reference/low_fp_types.rst](docs/reference/low_fp_types.rst)
- [docs/tools/example_codes/compilation_apis.cpp](docs/tools/example_codes/compilation_apis.cpp)
- [docs/tools/example_codes/linker_apis.cpp](docs/tools/example_codes/linker_apis.cpp)
- [docs/tools/example_codes/linker_apis_file.cpp](docs/tools/example_codes/linker_apis_file.cpp)
- [docs/tools/example_codes/linker_apis_options.cpp](docs/tools/example_codes/linker_apis_options.cpp)
- [docs/tools/example_codes/load_module.cpp](docs/tools/example_codes/load_module.cpp)
- [include/hip/hip_texture_types.h](include/hip/hip_texture_types.h)
- [include/hip/hiprtc.h](include/hip/hiprtc.h)
- [include/hip/linker_types.h](include/hip/linker_types.h)

</details>



## Purpose and Scope

HIPRTC (HIP Runtime Compilation) is a library for just-in-time (JIT) compilation of HIP device code at runtime. It allows developers to store kernels as text strings within an application and compile them into executable binaries on-the-fly, rather than relying solely on offline compilation via `hipcc`.

Key capabilities of HIPRTC include:
- **Dynamic Kernel Generation**: Creating kernels based on runtime-specific parameters or user input.
- **Offline-capable Compilation**: The library can be used for compilation on systems without AMD GPU drivers installed (offline compilation), though execution still requires the driver and runtime [docs/how-to/hip_rtc.rst:19-21]().
- **Integration with Code Object Manager**: Internally, HIPRTC leverages AMD's Code Object Manager API (`Comgr`) to simplify linking and compiling code objects [docs/how-to/hip_rtc.rst:23-25]().
- **Linking Support**: Combining multiple compiled bitcodes or external library files into a single executable binary.
- **Separate Library**: Starting with release 7.0, the HIPRTC library is separate from the core HIP runtime and must be explicitly included [docs/how-to/hip_rtc.rst:42-44]().

**Sources:** [include/hip/hiprtc.h:1-11](), [docs/how-to/hip_rtc.rst:11-44]()

---

## Core API Types and Functions

### Primary Data Types

| Type | Purpose | Definition |
|------|---------|------------|
| `hiprtcProgram` | Opaque handle to a compilation program object | [include/hip/hiprtc.h:219]() |
| `hiprtcLinkState` | Opaque handle to a linker state object | [include/hip/hiprtc.h:187]() |
| `hiprtcResult` | Error code enum for all HIPRTC operations | [include/hip/hiprtc.h:39-53]() |
| `hiprtcJIT_option` | JIT compilation options (alias for `hipJitOption`) | [include/hip/linker_types.h:31-72]() |
| `hiprtcJITInputType` | Input data type for linking (alias for `hipJitInputType`) | [include/hip/linker_types.h:76-91]() |

### Function Categories

The following diagram maps the Natural Language workflow to the specific Code Entities used in the HIPRTC subsystem.

```mermaid
graph TB
    subgraph "Program_Lifecycle_[Code_Entities]"
        CREATE["hiprtcCreateProgram()"]
        DESTROY["hiprtcDestroyProgram()"]
    end
    
    subgraph "Compilation_Process_[Code_Entities]"
        ADDNAME["hiprtcAddNameExpression()"]
        COMPILE["hiprtcCompileProgram()"]
    end
    
    subgraph "Result_Retrieval_[Code_Entities]"
        GETCODE["hiprtcGetCode()"]
        GETCODESIZE["hiprtcGetCodeSize()"]
        GETBITCODE["hiprtcGetBitcode()"]
        GETBITCODESIZE["hiprtcGetBitcodeSize()"]
        GETNAME["hiprtcGetLoweredName()"]
    end
    
    subgraph "Logging_[Code_Entities]"
        GETLOG["hiprtcGetProgramLog()"]
        GETLOGSIZE["hiprtcGetProgramLogSize()"]
    end
    
    subgraph "Linking_[Code_Entities]"
        LINKCREATE["hiprtcLinkCreate()"]
        LINKADDFILE["hiprtcLinkAddFile()"]
        LINKADDDATA["hiprtcLinkAddData()"]
        LINKCOMPLETE["hiprtcLinkComplete()"]
        LINKDESTROY["hiprtcLinkDestroy()"]
    end
    
    CREATE --> ADDNAME
    ADDNAME --> COMPILE
    COMPILE --> GETCODE
    COMPILE --> GETBITCODE
    COMPILE --> GETNAME
    COMPILE --> GETLOG
    COMPILE --> DESTROY
    
    GETCODE --> LINKCREATE
    GETBITCODE --> LINKCREATE
    LINKCREATE --> LINKADDFILE
    LINKCREATE --> LINKADDDATA
    LINKADDFILE --> LINKCOMPLETE
    LINKADDDATA --> LINKCOMPLETE
    LINKCOMPLETE --> LINKDESTROY
```

**Sources:** [include/hip/hiprtc.h:201-461](), [docs/how-to/hip_rtc.rst:31-131]()

---

## Compilation Pipeline

### Basic Compilation Workflow

The standard compilation workflow involves creating a program, compiling it for a specific architecture, and retrieving the binary.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant HIPRTC as "HIPRTC API"
    participant Comgr as "AMD Comgr (Internal)"
    
    App->>HIPRTC: "hiprtcCreateProgram(&prog, src, 'name.cpp', ...)"
    HIPRTC-->>App: "HIPRTC_SUCCESS"
    
    App->>HIPRTC: "hiprtcCompileProgram(prog, numOpts, options)"
    Note over HIPRTC, Comgr: "Uses Comgr to compile to ISA/Bitcode"
    HIPRTC->>Comgr: "Compile Source"
    Comgr-->>HIPRTC: "Code Object"
    HIPRTC-->>App: "HIPRTC_SUCCESS"
    
    App->>HIPRTC: "hiprtcGetCodeSize(prog, &size)"
    App->>HIPRTC: "hiprtcGetCode(prog, buffer)"
    HIPRTC-->>App: "Binary Executable"
    
    App->>HIPRTC: "hiprtcDestroyProgram(&prog)"
```

### Creating a Program

The `hiprtcCreateProgram` function associates kernel source strings with a `hiprtcProgram` handle. It supports providing headers that can be included in the source [docs/how-to/hip_rtc.rst:60-72](). Note that device code compilation via HIPRTC uses the `__hip_internal` namespace instead of `std` to avoid collisions [docs/how-to/hip_rtc.rst:17-18]().

**Function Signature:**
[include/hip/hiprtc.h:271-273]()
```c
hiprtcResult hiprtcCreateProgram(
    hiprtcProgram* prog,
    const char* src,
    const char* name,
    int numHeaders,
    const char* const* headers,
    const char* const* includeNames
);
```

**Sources:** [include/hip/hiprtc.h:252-273](), [docs/how-to/hip_rtc.rst:17-72]()

### Compilation and Options

Compilation is triggered via `hiprtcCompileProgram`. It requires specifying target options, most importantly the GPU architecture [docs/how-to/hip_rtc.rst:83-86]().

**Common Options:**
- `--gpu-architecture=<arch>`: Specifies the target device (e.g., `gfx906`, `gfx1030`) [docs/tools/example_codes/compilation_apis.cpp:59-61]().
- `-fgpu-rdc`: Enables relocatable device code for linking [docs/tools/example_codes/linker_apis.cpp:57-58]().

**Sources:** [include/hip/hiprtc.h:236-249](), [docs/how-to/hip_rtc.rst:182-183](), [docs/tools/example_codes/compilation_apis.cpp:59-61]()

### Retrieving Results and Logs

If compilation fails, logs can be retrieved using `hiprtcGetProgramLogSize` and `hiprtcGetProgramLog` [docs/how-to/hip_rtc.rst:95-103](). Upon success, the binary is retrieved via `hiprtcGetCode` [docs/how-to/hip_rtc.rst:110-114]().

**Sources:** [include/hip/hiprtc.h:308-349](), [docs/how-to/hip_rtc.rst:96-114]()

---

## Linking Pipeline

The linking subsystem allows combining LLVM bitcode or archives into a final executable binary. This is essential when using `-fgpu-rdc` [docs/tools/example_codes/linker_apis.cpp:57-114]().

### Linker Data Flow

This diagram illustrates how code entities interact during the linking process.

```mermaid
graph LR
    BIT["hiprtcGetBitcode()"] --> DATA["hiprtcLinkAddData()"]
    FILE["External_File"] --> ADDF["hiprtcLinkAddFile()"]
    
    subgraph "Linker_Context_[hiprtcLinkState]"
        LC["hiprtcLinkCreate()"] --> ADDF
        LC --> DATA
        ADDF --> COMP["hiprtcLinkComplete()"]
        DATA --> COMP
    end
    
    COMP --> BIN["Executable_Binary"]
    BIN --> MOD["hipModuleLoadData()"]
```

**Sources:** [include/hip/hiprtc.h:375-461](), [docs/tools/example_codes/linker_apis.cpp:82-121]()

### Linking Functions

| Function | Purpose | Reference |
|----------|---------|-----------|
| `hiprtcLinkCreate` | Initialize a linker context | [include/hip/hiprtc.h:386]() |
| `hiprtcLinkAddData` | Add bitcode/binary from memory | [include/hip/hiprtc.h:431]() |
| `hiprtcLinkAddFile` | Add a library or object file from disk | [include/hip/hiprtc.h:407]() |
| `hiprtcLinkComplete` | Finalize and retrieve the linked binary | [include/hip/hiprtc.h:450]() |

**Sources:** [include/hip/hiprtc.h:375-461](), [docs/tools/example_codes/linker_apis.cpp:96-121]()

---

## JIT Options and Input Types

### hipJitOption (hiprtcJIT_option)

Options used during `hiprtcLinkCreate` or `hiprtcCompileProgram`. Many are CUDA-compatibility aliases [include/hip/hiprtc.h:57-153]().

- `hipJitOptionOptimizationLevel`: Values -O0, -O1, -O2, -O3 [include/hip/linker_types.h:41-42]().
- `hipJitOptionLogVerbose`: Generate verbose logs [include/hip/linker_types.h:47]().
- `hipJitOptionIRtoISAOptExt`: HIP-only linker options passed to compiler [include/hip/linker_types.h:70]().
- `hipJitOptionIRtoISAOptCountExt`: Count of linker options passed to compiler [include/hip/linker_types.h:71]().

### hipJitInputType

Specifies the format of data provided to the linker [include/hip/linker_types.h:76-91]().

- `hipJitInputLLVMBitcode` (100): LLVM Bitcode or IR assembly.
- `hipJitInputLLVMBundledBitcode` (101): Clang Bundled Code.
- `hipJitInputLLVMArchivesOfBundledBitcode` (102): LLVM Archive of Bundled Bitcode.
- `hipJitInputSpirv` (103): SPIRV Code Object.

**Sources:** [include/hip/linker_types.h:31-91](), [include/hip/hiprtc.h:57-178]()

---

## Integration with Module API

Once HIPRTC produces a binary, it must be loaded into the HIP runtime using the Module Loading API to be executed.

1. **Load Binary**: Use `hipModuleLoadData` with the buffer obtained from `hiprtcGetCode` or `hiprtcLinkComplete` [docs/how-to/hip_rtc.rst:127]().
2. **Get Function**: Retrieve a `hipFunction_t` handle using `hipModuleGetFunction` [docs/how-to/hip_rtc.rst:128]().
3. **Launch**: Execute the kernel using `hipModuleLaunchKernel`. Arguments are typically passed via a configuration buffer [docs/tools/example_codes/compilation_apis.cpp:124-127]().

**Sources:** [docs/how-to/hip_rtc.rst:120-131](), [docs/tools/example_codes/compilation_apis.cpp:91-127]()

---

## Error Handling

HIPRTC uses a dedicated error enum `hiprtcResult`.

| Result Code | Description |
|-------------|-------------|
| `HIPRTC_SUCCESS` | Operation completed successfully [include/hip/hiprtc.h:40](). |
| `HIPRTC_ERROR_OUT_OF_MEMORY` | Memory allocation failure during RTC operations [include/hip/hiprtc.h:41](). |
| `HIPRTC_ERROR_COMPILATION` | The compiler failed to process the source [include/hip/hiprtc.h:46](). |
| `HIPRTC_ERROR_INVALID_INPUT` | Invalid parameters provided to the API [include/hip/hiprtc.h:43](). |
| `HIPRTC_ERROR_LINKING` | Error occurred during the linking phase [include/hip/hiprtc.h:52](). |

**Sources:** [include/hip/hiprtc.h:39-53](), [docs/how-to/hip_rtc.rst:88-90]()

---

# Page: Extended Kernel Launch APIs

# Extended Kernel Launch APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/hip/hip_ext.h](include/hip/hip_ext.h)
- [include/hip/hip_ext_ocp.h](include/hip/hip_ext_ocp.h)
- [include/hip/hip_hcc.h](include/hip/hip_hcc.h)

</details>



## Purpose and Scope

This page documents the extended kernel launch APIs provided by HIP through [include/hip/hip_ext.h](). These APIs extend the standard kernel launch mechanisms with additional capabilities including integrated event timing, launch ordering flags, and template-based type-safe launches. For basic kernel execution concepts, see [Kernel Execution](#2.4). For runtime compilation and module loading, see [Runtime Compilation (HIPRTC)](#5.1).

**Sources:** [include/hip/hip_ext.h:1-16]()

---

## API Overview

HIP provides three primary extended kernel launch functions that add capabilities beyond the standard `hipLaunchKernelGGL` macro and `hipModuleLaunchKernel` function:

| API Function | Language | Primary Use Case |
|--------------|----------|------------------|
| `hipExtModuleLaunchKernel` | C | Launch from module handle with event timing and flags |
| `hipExtLaunchKernel` | C | Launch from function pointer with event timing and flags |
| `hipExtLaunchKernelGGL` | C++ Template | Type-safe launch with variadic arguments |

All three APIs share common features:
- Integrated start/stop event timing
- Launch ordering flags (`hipExtAnyOrderLaunch`)
- Explicit specification of grid and block dimensions

**Sources:** [include/hip/hip_ext.h:54-128]()

---

## Extended Launch API Architecture

```mermaid
graph TB
    subgraph "Application_Code"
        APP["User Kernel Code"]
    end
    
    subgraph "Extended_Launch_APIs_hip_ext_h"
        EXT_MOD["hipExtModuleLaunchKernel<br/>C API - Module Handle"]
        EXT_PTR["hipExtLaunchKernel<br/>C API - Function Pointer"]
        EXT_GGL["hipExtLaunchKernelGGL<br/>C++ Template - Type Safe"]
    end
    
    subgraph "Launch_Parameters"
        GRID["Grid Dimensions<br/>globalWorkSizeX/Y/Z"]
        BLOCK["Block Dimensions<br/>localWorkSizeX/Y/Z"]
        SHMEM["sharedMemBytes"]
        STREAM["hipStream_t"]
        EVENTS["startEvent + stopEvent"]
        FLAGS["flags<br/>hipExtAnyOrderLaunch"]
    end
    
    subgraph "Runtime_Backend"
        RUNTIME["HIP Runtime"]
        GPU["GPU Execution"]
    end
    
    APP --> EXT_MOD
    APP --> EXT_PTR
    APP --> EXT_GGL
    
    EXT_MOD --> GRID
    EXT_MOD --> BLOCK
    EXT_MOD --> SHMEM
    EXT_MOD --> STREAM
    EXT_MOD --> EVENTS
    EXT_MOD --> FLAGS
    
    EXT_PTR --> GRID
    EXT_PTR --> BLOCK
    EXT_PTR --> SHMEM
    EXT_PTR --> STREAM
    EXT_PTR --> EVENTS
    EXT_PTR --> FLAGS
    
    EXT_GGL --> GRID
    EXT_GGL --> BLOCK
    EXT_GGL --> SHMEM
    EXT_GGL --> STREAM
    EXT_GGL --> EVENTS
    EXT_GGL --> FLAGS
    
    GRID --> RUNTIME
    BLOCK --> RUNTIME
    SHMEM --> RUNTIME
    STREAM --> RUNTIME
    EVENTS --> RUNTIME
    FLAGS --> RUNTIME
    
    RUNTIME --> GPU
```

**Extended Launch API Architecture**

This diagram shows how the three extended launch APIs accept common parameters and route to the HIP runtime for GPU execution.

**Sources:** [include/hip/hip_ext.h:54-128]()

---

## hipExtModuleLaunchKernel

The `hipExtModuleLaunchKernel` function is the most feature-complete extended launch API, designed for launching kernels loaded from modules with full control over execution parameters and timing.

### Function Signature

```c
hipError_t hipExtModuleLaunchKernel(
    hipFunction_t f,
    uint32_t globalWorkSizeX,
    uint32_t globalWorkSizeY,
    uint32_t globalWorkSizeZ,
    uint32_t localWorkSizeX,
    uint32_t localWorkSizeY,
    uint32_t localWorkSizeZ,
    size_t sharedMemBytes,
    hipStream_t hStream,
    void** kernelParams,
    void** extra,
    hipEvent_t startEvent,
    hipEvent_t stopEvent,
    uint32_t flags
);
```

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `f` | `hipFunction_t` | Kernel function handle obtained from module loading [include/hip/hip_ext.h:55]() |
| `globalWorkSizeX/Y/Z` | `uint32_t` | Grid dimensions in work-items [include/hip/hip_ext.h:55-56]() |
| `localWorkSizeX/Y/Z` | `uint32_t` | Block dimensions in work-items [include/hip/hip_ext.h:57-58]() |
| `sharedMemBytes` | `size_t` | Dynamic shared memory allocation size [include/hip/hip_ext.h:58]() |
| `hStream` | `hipStream_t` | Stream for kernel execution (NULL for default stream) [include/hip/hip_ext.h:59]() |
| `kernelParams` | `void**` | Pointer to array of kernel parameter pointers [include/hip/hip_ext.h:59]() |
| `extra` | `void**` | Alternative parameter passing mechanism [include/hip/hip_ext.h:60]() |
| `startEvent` | `hipEvent_t` | Event to record kernel start time (NULL to disable) [include/hip/hip_ext.h:60]() |
| `stopEvent` | `hipEvent_t` | Event to record kernel completion time (NULL to disable) [include/hip/hip_ext.h:61]() |
| `flags` | `uint32_t` | Launch flags (e.g., `hipExtAnyOrderLaunch`) [include/hip/hip_ext.h:62]() |

### Event Timing Behavior

When `startEvent` and `stopEvent` are provided:
- `startEvent` is updated when the kernel **completes** (not when it starts) on AMD platforms [include/hip/hip_ext.h:47]().
- The timing captures cache writes but not system-scope release/cache flush operations [include/hip/hip_ext.h:48-49]().
- Events must be created before calling this function [include/hip/hip_ext.h:39-42]().

### Platform Limitations

The `hipExtAnyOrderLaunch` flag is **not supported on AMD GFX9xx boards** [include/hip/hip_ext.h:51](). This flag allows kernels to execute in any order relative to other operations in the stream.

**Sources:** [include/hip/hip_ext.h:18-62]()

---

## hipExtLaunchKernel

The `hipExtLaunchKernel` function provides a simpler interface for launching kernels from function pointers, using `dim3` structures for dimension specification.

### Function Signature

```c
hipError_t hipExtLaunchKernel(
    const void* function_address,
    dim3 numBlocks,
    dim3 dimBlocks,
    void** args,
    size_t sharedMemBytes,
    hipStream_t stream,
    hipEvent_t startEvent,
    hipEvent_t stopEvent,
    int flags
);
```

### Key Differences from hipExtModuleLaunchKernel

| Aspect | hipExtModuleLaunchKernel | hipExtLaunchKernel |
|--------|--------------------------|-------------------|
| Kernel specification | `hipFunction_t` handle | `const void*` function pointer [include/hip/hip_ext.h:99]() |
| Dimension specification | 6 separate `uint32_t` parameters | `dim3` structures [include/hip/hip_ext.h:99-100]() |
| Parameter passing | `kernelParams` + `extra` | `args` only [include/hip/hip_ext.h:100]() |
| Flags type | `uint32_t` | `int` [include/hip/hip_ext.h:102]() |

**Sources:** [include/hip/hip_ext.h:79-102]()

---

## hipExtLaunchKernelGGL Template

The `hipExtLaunchKernelGGL` function provides a type-safe, template-based C++ interface for kernel launches with variadic arguments.

### Template Signature

```cpp
template <typename... Args, typename F = void (*)(Args...)>
inline void hipExtLaunchKernelGGL(
    F kernel,
    const dim3& numBlocks,
    const dim3& dimBlocks,
    std::uint32_t sharedMemBytes,
    hipStream_t stream,
    hipEvent_t startEvent,
    hipEvent_t stopEvent,
    std::uint32_t flags,
    Args... args
);
```

### Type Safety and Validation

The template implementation performs compile-time type checking and argument marshalling:

```mermaid
graph LR
    KERNEL["Kernel Function<br/>F = void(*)(Args...)"]
    ARGS["Variadic Args<br/>args..."]
    TUPLE["std::tuple&lt;Args...&gt;<br/>tup_"]
    VALIDATE["validateArgsCountType<br/>Compile-time validation"]
    PARGS["pArgs&lt;0&gt;<br/>Convert to void** array"]
    LAUNCH["hipExtLaunchKernel"]
    
    KERNEL --> VALIDATE
    ARGS --> TUPLE
    TUPLE --> VALIDATE
    VALIDATE --> PARGS
    PARGS --> LAUNCH
```

**Type Safety Flow in hipExtLaunchKernelGGL**

### Implementation Details

The template:
1. Captures arguments in a `std::tuple<Args...>` at [include/hip/hip_ext.h:130]().
2. Performs argument conversion and preparation (implied by the variadic expansion).
3. Calls the underlying `hipExtLaunchKernel` function with the prepared arguments [include/hip/hip_ext.h:124-131]().

**Sources:** [include/hip/hip_ext.h:124-131]()

---

## Launch Flags

The extended launch APIs support flags to modify kernel launch behavior.

### hipExtAnyOrderLaunch Flag

The primary flag supported is `hipExtAnyOrderLaunch`, which signifies if a kernel can be launched in any order [include/hip/hip_ext.h:43-44]().

**Platform Support:**
- **Supported:** AMD GFX10+ architectures.
- **Not Supported:** AMD GFX9xx boards [include/hip/hip_ext.h:51]().

**Sources:** [include/hip/hip_ext.h:43-44, 51, 62]()

---

## Event Timing Integration

Extended launch APIs integrate event recording directly into the kernel launch call, eliminating the need for separate `hipEventRecord` calls.

### Event Timing Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant API as "hipExtModuleLaunchKernel"
    participant Stream as "HIP Stream"
    participant GPU as "GPU Hardware"
    participant Events as "Event Objects"
    
    App->>API: Launch with startEvent & stopEvent
    API->>Stream: Enqueue kernel
    API->>Events: Associate events with kernel
    Stream->>GPU: Execute kernel
    GPU->>GPU: Kernel execution
    GPU->>Events: Update startEvent (on completion)
    GPU->>Events: Update stopEvent (on completion)
    App->>Events: hipEventQuery / hipEventSynchronize
    Events-->>App: Timing information
```

**Event Timing Sequence in Extended Launch APIs**

### Important Timing Considerations

1. **AMD Platform Behavior:** The `startEvent` is updated when the kernel **completes**, not when it starts [include/hip/hip_ext.h:47]().
2. **Timing Scope:** The elapsed time between `startEvent` and `stopEvent` captures kernel execution and cache writes, but **does not include** system-scope release/cache flush operations [include/hip/hip_ext.h:48-49]().
3. **Event Creation:** Events must be created with `hipEventCreate` before being passed to the launch API [include/hip/hip_ext.h:39-42]().

**Sources:** [include/hip/hip_ext.h:39-42, 47-49, 60-61]()

---

## Comparison with Standard Launch APIs

### API Evolution Diagram

```mermaid
graph TB
    subgraph "Legacy_Deprecated"
        HCC["hipHccModuleLaunchKernel<br/>(Deprecated)"]
    end
    
    subgraph "Standard_APIs"
        STD_MACRO["hipLaunchKernelGGL<br/>Macro-based"]
        STD_MOD["hipModuleLaunchKernel<br/>Driver API"]
    end
    
    subgraph "Extended_APIs_hip_ext_h"
        EXT_MOD["hipExtModuleLaunchKernel<br/>+ Events + Flags"]
        EXT_PTR["hipExtLaunchKernel<br/>+ Events + Flags"]
        EXT_TMPL["hipExtLaunchKernelGGL<br/>Template + Type Safety"]
    end
    
    HCC -.->|"Replaced by"| EXT_MOD
    STD_MOD -->|"Extended by"| EXT_MOD
    STD_MACRO -->|"Extended by"| EXT_PTR
    EXT_TMPL -->|"Calls"| EXT_PTR
```

**Evolution of HIP Kernel Launch APIs**

**Sources:** [include/hip/hip_ext.h:54-131](), [include/hip/hip_hcc.h:9-10]()

---

## Deprecated Functions

The `hipHccModuleLaunchKernel` function is deprecated and should be replaced with `hipExtModuleLaunchKernel` [include/hip/hip_ext.h:67-69](). This function was specific to the HCC compiler backend.

The legacy header [include/hip/hip_hcc.h]() issues a warning to use [include/hip/hip_ext.h]() instead [include/hip/hip_hcc.h:9-10]().

**Sources:** [include/hip/hip_ext.h:67-75](), [include/hip/hip_hcc.h:7-11]()

---

## Low-Precision Support in Extensions

Additional headers such as [include/hip/hip_ext_ocp.h]() provide extended support for OCP (Open Compute Project) floating point types, including AMD-specific detail implementations for OCP FP types [include/hip/hip_ext_ocp.h:10-13]().

**Sources:** [include/hip/hip_ext_ocp.h:1-15]()

---

# Page: Low-Precision Numeric Types

# Low-Precision Numeric Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.wordlist.txt](.wordlist.txt)
- [docs/how-to/hip_rtc.rst](docs/how-to/hip_rtc.rst)
- [docs/reference/error_codes.rst](docs/reference/error_codes.rst)
- [docs/reference/low_fp_types.rst](docs/reference/low_fp_types.rst)
- [include/hip/channel_descriptor.h](include/hip/channel_descriptor.h)
- [include/hip/hip_bf16.h](include/hip/hip_bf16.h)
- [include/hip/hip_bfloat16.h](include/hip/hip_bfloat16.h)
- [include/hip/hip_cooperative_groups.h](include/hip/hip_cooperative_groups.h)
- [include/hip/hip_fp16.h](include/hip/hip_fp16.h)
- [include/hip/hip_fp4.h](include/hip/hip_fp4.h)
- [include/hip/hip_fp6.h](include/hip/hip_fp6.h)
- [include/hip/hip_fp8.h](include/hip/hip_fp8.h)
- [include/hip/hip_gl_interop.h](include/hip/hip_gl_interop.h)
- [include/hip/hip_math_constants.h](include/hip/hip_math_constants.h)
- [include/hip/hip_vector_types.h](include/hip/hip_vector_types.h)

</details>



HIP provides a comprehensive suite of low-precision numeric types designed to accelerate AI/ML workloads and high-performance computing (HPC) simulations. These types reduce memory bandwidth pressure and storage requirements while leveraging specialized hardware units, such as Matrix Core Units (MALU) on AMD CDNA architectures.

## Architecture Overview

The HIP low-precision type system is designed as a platform-agnostic wrapper. For the AMD backend, it routes to specific implementation headers in `amd_detail/`, while for the NVIDIA backend, it maps to the corresponding CUDA headers or provides compatibility macros.

### Data Flow and Header Organization

The following diagram illustrates how HIP routes low-precision type definitions based on the target platform:

**Header Dispatch Mechanism**
```mermaid
graph TD
    subgraph "Public_API_Headers"
        FP16["hip_fp16.h"]
        BF16["hip_bf16.h / hip_bfloat16.h"]
        FP8["hip_fp8.h"]
        FP6["hip_fp6.h"]
        FP4["hip_fp4.h"]
    end

    subgraph "Platform_Abstraction"
        AMD_PLAT["__HIP_PLATFORM_AMD__"]
        NV_PLAT["__HIP_PLATFORM_NVIDIA__"]
    end

    subgraph "AMD_Implementation"
        AMD_FP16["amd_hip_fp16.h"]
        AMD_BF16["amd_hip_bf16.h"]
        AMD_FP8["amd_hip_fp8.h"]
        AMD_FP6["amd_hip_fp6.h"]
        AMD_FP4["amd_hip_fp4.h"]
    end

    subgraph "NVIDIA_Implementation"
        NV_FP16["cuda_fp16.h"]
        NV_BF16["nvidia_hip_bf16.h"]
    end

    FP16 --> AMD_PLAT --> AMD_FP16
    FP16 --> NV_PLAT --> NV_FP16
    
    BF16 --> AMD_PLAT --> AMD_BF16
    BF16 --> NV_PLAT --> NV_BF16

    FP8 --> AMD_PLAT --> AMD_FP8
    FP6 --> AMD_PLAT --> AMD_FP6
    FP4 --> AMD_PLAT --> AMD_FP4
```
Sources: [include/hip/hip_fp16.h:12-26](), [include/hip/hip_bf16.h:12-18](), [include/hip/hip_bfloat16.h:18-24](), [include/hip/hip_fp8.h:12-15](), [include/hip/hip_fp6.h:12-14](), [include/hip/hip_fp4.h:12-14]()

## Supported Numeric Types

### FP16 (Half-Precision)
The `hip_fp16.h` header defines the 16-bit floating-point type. On the NVIDIA platform, HIP maps constants like `HIPRT_INF_FP16` to their CUDA equivalents to ensure source-level compatibility.

| HIP Constant | NVIDIA Mapping | Description |
| :--- | :--- | :--- |
| `HIPRT_ZERO_FP16` | `CUDART_ZERO_FP16` | Positive zero |
| `HIPRT_ONE_FP16` | `CUDART_ONE_FP16` | Value 1.0 |
| `HIPRT_NAN_FP16` | `CUDART_NAN_FP16` | Not-a-Number |
| `HIPRT_INF_FP16` | `CUDART_INF_FP16` | Infinity |
| `HIPRT_MAX_NORMAL_FP16` | `CUDART_MAX_NORMAL_FP16` | Maximum normal value |

Sources: [include/hip/hip_fp16.h:14-23]()

### BFloat16 (Brain Floating Point)
BFloat16 provides a similar dynamic range to FP32 but with reduced precision (7-bit mantissa), making it ideal for deep learning training. HIP provides two headers for this type: `hip_bfloat16.h` (containing the `hip_bfloat16` typedef) and `hip_bf16.h`.

*   **AMD Implementation**: Routes to `amd_hip_bfloat16.h` or `amd_hip_bf16.h`.
*   **NVIDIA Implementation**: Routes to `nvidia_hip_bf16.h`. Note that `hip_bfloat16.h` triggers a warning on NVIDIA as it is primarily an AMD-specific wrapper for the struct typedef.

Sources: [include/hip/hip_bfloat16.h:7-21](), [include/hip/hip_bf16.h:12-18]()

### FP8, FP6, and FP4 (Ultra-Low Precision)
These types are specifically designed for inference and advanced quantization techniques in Large Language Models (LLMs).

*   **FP8**: Supported via `hip_fp8.h`. Current implementation focuses on AMD-specific "FNUZ" (Floating-point NaN/Zero) definitions.
*   **FP6 & FP4**: Supported via `hip_fp6.h` and `hip_fp4.h` respectively. These are currently exclusive to the AMD platform backend.

Sources: [include/hip/hip_fp8.h:12-15](), [include/hip/hip_fp6.h:12-14](), [include/hip/hip_fp4.h:12-14]()

## Runtime Compilation (HIPRTC) Support

Low-precision types are fully supported within the HIP Runtime Compiler (HIPRTC). When using HIPRTC, the compiler pre-defines HIP specific types and macros for device compilation. To avoid collisions with standard libraries during JIT compilation, HIPRTC uses the `__hip_internal` namespace.

**Type Resolution in HIPRTC**
```mermaid
graph LR
    subgraph "HIPRTC_Execution_Flow"
        SRC["kernel_source string"]
        PROG["hiprtcProgram"]
        COMP["hiprtcCompileProgram"]
    end

    subgraph "Namespace_Isolation"
        INTERNAL["__hip_internal namespace"]
    end

    subgraph "Numeric_Entities"
        H_FP16["hip_fp16"]
        H_BF16["hip_bfloat16"]
    end

    SRC --> PROG
    PROG --> COMP
    COMP --> INTERNAL
    INTERNAL --> H_FP16
    INTERNAL --> H_BF16
```
Sources: [docs/how-to/hip_rtc.rst:17-18](), [docs/how-to/hip_rtc.rst:60-86]()

## Implementation Details

### Vector Types
HIP provides vector versions of these low-precision types (e.g., for SIMD operations) through `hip_vector_types.h`. On AMD, these are defined in `amd_hip_vector_types.h`, while on NVIDIA, they map to the standard CUDA `vector_types.h`.

Sources: [include/hip/hip_vector_types.h:15-23]()

### Math Constants
Mathematical constants for these types are managed through `hip_math_constants.h`, which conditionally includes platform-specific constant definitions like `amd_hip_math_constants.h` or `nvidia_hip_math_constants.h`.

Sources: [include/hip/hip_math_constants.h:14-20]()

## Hardware Support and AI/ML Workloads
These types are critical for modern AI hardware acceleration:
1.  **FP16/BF16**: Used in Matrix Multiply-Accumulate (MMA) operations on AMD CDNA (Instinct MI series) and NVIDIA Tensor Cores.
2.  **FP8**: Enables significantly higher throughput for transformer-based models on newer architectures (e.g., MI300 series).
3.  **FP6/FP4**: Targeted at extreme quantization for edge deployment and massive parameter models where memory footprint is the primary bottleneck.

Sources: [.wordlist.txt:18](), [.wordlist.txt:71](), [.wordlist.txt:125](), [.wordlist.txt:133]()

---

# Page: Cooperative Groups

# Cooperative Groups

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/how-to/hip_runtime_api/cooperative_groups.rst](docs/how-to/hip_runtime_api/cooperative_groups.rst)
- [docs/tutorial/cooperative_groups_tutorial.rst](docs/tutorial/cooperative_groups_tutorial.rst)
- [include/hip/cooperative_groups/hip_reduce.h](include/hip/cooperative_groups/hip_reduce.h)
- [include/hip/hip_bf16.h](include/hip/hip_bf16.h)
- [include/hip/hip_bfloat16.h](include/hip/hip_bfloat16.h)
- [include/hip/hip_cooperative_groups.h](include/hip/hip_cooperative_groups.h)
- [include/hip/hip_gl_interop.h](include/hip/hip_gl_interop.h)
- [include/hip/hip_math_constants.h](include/hip/hip_math_constants.h)

</details>



The Cooperative Groups programming model is an extension to HIP that provides a flexible, dynamic mechanism for grouping communicating threads. It allows developers to define thread groups at various granularities—beyond the fixed hardware boundaries of blocks and warps—enabling more efficient parallel decompositions and explicit synchronization within those groups [docs/how-to/hip_runtime_api/cooperative_groups.rst:11-16]().

The API is accessible via the `cooperative_groups` namespace by including the `<hip/hip_cooperative_groups.h>` header [docs/how-to/hip_runtime_api/cooperative_groups.rst:18-19]().

## Architecture and Platform Abstraction

HIP's cooperative groups implementation follows a dual-backend architecture, routing to either AMD-specific or NVIDIA-specific implementations based on the target platform.

### Header Organization
The primary entry point is `hip_cooperative_groups.h`, which performs platform detection using `__HIP_PLATFORM_AMD__` and `__HIP_PLATFORM_NVIDIA__` [include/hip/hip_cooperative_groups.h:20-28]().

| Platform | Implementation Header |
| :--- | :--- |
| **AMD** | `hip/amd_detail/amd_hip_cooperative_groups.h` [include/hip/hip_cooperative_groups.h:22]() |
| **NVIDIA** | `hip/nvidia_detail/nvidia_hip_cooperative_groups.h` [include/hip/hip_cooperative_groups.h:25]() |

### Thread Hierarchy Mapping
Cooperative groups introduce abstractions that map to the underlying GPU hardware hierarchy while providing software-defined flexibility.

**Entity Mapping Diagram**
```mermaid
graph TD
    subgraph "Cooperative Groups API Entities"
        MG["multi_grid_group"]
        GG["grid_group"]
        TB["thread_block"]
        TBT["thread_block_tile<Size>"]
        CG["coalesced_group"]
    end

    subgraph "Hardware/Runtime Execution Entities"
        MultiDevice["Multiple GPU Devices"]
        SingleGrid["Kernel Dispatch (Grid)"]
        HWBlock["Hardware Thread Block (CTA)"]
        WarpWave["Warp (NVIDIA) / Wavefront (AMD)"]
        ActiveThreads["Active Lane Mask"]
    end

    MG -.->|Synchronizes| MultiDevice
    GG -.->|Synchronizes| SingleGrid
    TB -.->|Maps to| HWBlock
    TBT -.->|Subdivision of| WarpWave
    CG -.->|Represents| ActiveThreads
```
*Sources: [docs/how-to/hip_runtime_api/cooperative_groups.rst:31-70]()*

## Group Types and Management

### Thread-Block Group
The `thread_block` class represents an intra-block group where participating threads are those within the currently executing block [docs/how-to/hip_runtime_api/cooperative_groups.rst:82-83](). It is constructed via `this_thread_block()` [docs/how-to/hip_runtime_api/cooperative_groups.rst:92](). Public members include `group_index()`, `thread_index()`, `thread_rank()`, `size()`, and `sync()` [docs/how-to/hip_runtime_api/cooperative_groups.rst:94-95]().

### Grid and Multi-Grid Groups
*   **Grid Group**: Spans multiple blocks on a single device. It is constructed via `this_grid()` [docs/how-to/hip_runtime_api/cooperative_groups.rst:103-109](). Use the cooperative launch API to enable synchronization across the grid group [docs/how-to/hip_runtime_api/cooperative_groups.rst:99]().
*   **Multi-Grid Group**: Spans multiple devices running the same kernel. It is constructed via `this_multi_grid()` [docs/how-to/hip_runtime_api/cooperative_groups.rst:119-128](). This feature has been deprecated since ROCm 5.0 [docs/how-to/hip_runtime_api/cooperative_groups.rst:53]().

### Thread-Block Tiles
The `thread_block_tile<Size, ParentT>` is a templated class that defines a fixed-size group at compile time, constructed via `tiled_partition()` [docs/how-to/hip_runtime_api/cooperative_groups.rst:144-152]().
*   **Size**: Must be a power of 2 and not larger than the hardware wavefront size (64 for AMD CDNA, 32 for AMD RDNA) [docs/how-to/hip_runtime_api/cooperative_groups.rst:157-162]().
*   **Intrinsics**: Supports sub-wave level operations including `shfl()`, `shfl_down()`, `shfl_up()`, `shfl_xor()`, `any()`, `all()`, `ballot()`, `match_any()`, and `match_all()` [docs/how-to/hip_runtime_api/cooperative_groups.rst:160]().

### Coalesced Groups
A `coalesced_group` represents the set of threads that are currently active (not diverged) within a warp at the point of construction, typically obtained via `coalesced_threads()` [docs/how-to/hip_runtime_api/cooperative_groups.rst:164-168]().

## Collective Operations

HIP provides collective operations, such as reductions, specifically designed for cooperative groups. These are defined in `<hip/cooperative_groups/hip_reduce.h>` [include/hip/cooperative_groups/hip_reduce.h:12-13]().

### Data Flow: Shared Memory Reduction
A common pattern in cooperative groups is using a `thread_group` (the base class for `thread_block` and `thread_block_tile`) to perform collective work using shared memory [docs/tutorial/cooperative_groups_tutorial.rst:52-57]().

**Reduction Data Flow Diagram**
```mermaid
flowchart LR
    subgraph "Group Memory Space"
        SM["__shared__ workspace[]"]
    end

    subgraph "Thread Group Operations"
        TR["g.thread_rank()"]
        SYNC["g.sync()"]
        SZ["g.size()"]
    end

    Input["Input Value (val)"] --> TR
    TR --> SM
    SM --> SYNC
    SYNC --> Logic{"group_thread_id < i"}
    Logic -->|True| Add["val += workspace[id + i]"]
    Add --> SYNC
    SYNC --> Final["Return val (Rank 0)"]
```
*Sources: [docs/tutorial/cooperative_groups_tutorial.rst:57-87]()*

## Implementation Details

### API Definitions
The core types and functions are wrapped in platform-specific headers to handle the differences between AMD's ROCm and NVIDIA's CUDA implementations.

| Feature | Header File |
| :--- | :--- |
| **Core API** | `include/hip/hip_cooperative_groups.h` [include/hip/hip_cooperative_groups.h:15]() |
| **Reductions** | `include/hip/cooperative_groups/hip_reduce.h` [include/hip/cooperative_groups/hip_reduce.h:13]() |
| **BFloat16 Support** | `include/hip/hip_bf16.h` [include/hip/hip_bf16.h:8]() and `include/hip/hip_bfloat16.h` [include/hip/hip_bfloat16.h:12]() |

### Compilation and Tooling
To use cooperative groups, the code must be compiled with a HIP-compatible compiler (like `hipcc`). On AMD platforms, the runtime checks for cooperative launch support via device properties before execution [docs/tutorial/cooperative_groups_tutorial.rst:170-173]().

**Software Entity to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Public Interface"
        HCG["hip_cooperative_groups.h"]
        HRD["hip_reduce.h"]
    end

    subgraph "AMD Implementation"
        AHCG["amd_hip_cooperative_groups.h"]
        AHRD["amd_hip_cooperative_groups_reduce.h"]
    end

    subgraph "NVIDIA Implementation"
        NHCG["nvidia_hip_cooperative_groups.h"]
        NHRD["nvidia_hip_cooperative_groups_reduce.h"]
    end

    HCG -->|__HIP_PLATFORM_AMD__| AHCG
    HCG -->|__HIP_PLATFORM_NVIDIA__| NHCG
    HRD -->|__HIP_PLATFORM_AMD__| AHRD
    HRD -->|__HIP_PLATFORM_NVIDIA__| NHRD
```
*Sources: [include/hip/hip_cooperative_groups.h:20-28](), [include/hip/cooperative_groups/hip_reduce.h:18-27]()*

Sources: [include/hip/hip_cooperative_groups.h:1-31](), [include/hip/cooperative_groups/hip_reduce.h:1-30](), [docs/how-to/hip_runtime_api/cooperative_groups.rst:1-170](), [docs/tutorial/cooperative_groups_tutorial.rst:1-173](), [include/hip/hip_bf16.h:1-21](), [include/hip/hip_bfloat16.h:1-26]()

---

# Page: Deprecated Features

# Deprecated Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/extension/custom_directive.py](docs/extension/custom_directive.py)
- [docs/reference/deprecated_api_list.rst](docs/reference/deprecated_api_list.rst)
- [docs/tools/update_example_codes.py](docs/tools/update_example_codes.py)
- [include/hip/driver_types.h](include/hip/driver_types.h)
- [include/hip/hip_deprecated.h](include/hip/hip_deprecated.h)
- [include/hip/hip_ext.h](include/hip/hip_ext.h)
- [include/hip/hip_hcc.h](include/hip/hip_hcc.h)
- [include/hip/hip_runtime_api.h](include/hip/hip_runtime_api.h)
- [include/hip/surface_types.h](include/hip/surface_types.h)

</details>



This page documents the features in the HIP (Heterogeneous-compute Interface for Portability) API that have been marked for deprecation. These features are maintained for backward compatibility but may be removed in future releases. Developers are encouraged to migrate to the recommended alternatives to ensure long-term support and optimal performance.

## Overview of Deprecation in HIP

HIP maintains backward compatibility while evolving the API to align with modern GPU programming practices and hardware capabilities. Features are typically deprecated when more robust or standardized alternatives are introduced.

Title: Deprecation Lifecycle and Migration
```mermaid
graph TD
    subgraph "Deprecation Lifecycle"
    A["Active Feature"] -->|"Marked Deprecated"| B["Deprecated (Warning)"]
    B -->|"Future Release"| C["Removed"]
    end

    subgraph "Migration Path"
    B -.-> D["Recommended Alternative"]
    D --> E["hip_ext.h / Texture Objects"]
    end
```

Sources: [include/hip/hip_runtime_api.h:123-123](), [include/hip/hip_ext.h:64-67]()

## Deprecated Header Files

Specific headers have been deprecated to consolidate the API and reduce platform-specific clutter.

| Deprecated Header | Replacement Header | Notes |
|-------------------|-------------------|-------|
| `hip/hip_hcc.h` | `hip/hip_ext.h` | `hip_hcc.h` now triggers a compiler warning and includes `hip_ext.h`. |

Sources: [include/hip/hip_hcc.h:7-11]()

## Deprecated Kernel Launch Functions

The transition from the legacy HCC compiler to the modern HIP-Clang infrastructure has resulted in the deprecation of specific launch extensions.

### Migration from HCC to Extended API
The function `hipHccModuleLaunchKernel` is deprecated [include/hip/hip_ext.h:67-68](). Applications should migrate to `hipExtModuleLaunchKernel` [include/hip/hip_ext.h:54-55](), which provides advanced features such as event timing and launch flags.

Title: Kernel Launch API Migration
```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant HCC as "hipHccModuleLaunchKernel (Deprecated)"
    participant EXT as "hipExtModuleLaunchKernel (hip_ext.h)"
    
    App->>HCC: Call with kernelParams
    Note right of HCC: include/hip/hip_ext.h:67
    HCC-->>App: Warning: Use hipExtModuleLaunchKernel
    App->>EXT: Call with startEvent/stopEvent/flags
    Note right of EXT: include/hip/hip_ext.h:55
```

Sources: [include/hip/hip_ext.h:54-62](), [include/hip/hip_ext.h:67-75]()

## Deprecated Texture Management

The legacy Texture Reference API is being phased out in favor of the Texture Object API. This transition affects a significant number of functions across multiple ROCm releases.

### Deprecation Timeline

| ROCm Version | Deprecated Functions |
|--------------|----------------------|
| **6.1.0** | `hipTexRefGetBorderColor`, `hipTexRefGetArray` |
| **5.7.0** | `hipBindTextureToMipmappedArray` |
| **5.3.0** | `hipGetTextureReference`, `hipTexRefSetAddressMode`, `hipTexRefSetArray`, `hipTexRefSetFlags`, `hipTexRefSetFilterMode`, `hipTexRefSetFormat`, `hipTexRefSetMipmapFilterMode`, `hipTexRefSetMipmapLevelBias`, `hipTexRefSetMipmapLevelClamp`, `hipTexRefSetMipmappedArray` |
| **4.3.0** | `hipTexRefGetAddress`, `hipTexRefGetAddressMode`, `hipTexRefGetFilterMode`, `hipTexRefGetFlags`, `hipTexRefGetFormat`, `hipTexRefGetMaxAnisotropy`, `hipTexRefGetMipmapFilterMode`, `hipTexRefGetMipmapLevelBias`, `hipTexRefGetMipmapLevelClamp`, `hipTexRefGetMipMappedArray`, `hipTexRefSetAddress`, `hipTexRefSetAddress2D`, `hipTexRefSetBorderColor`, `hipTexRefSetMaxAnisotropy` |
| **3.8.0** | `hipBindTexture`, `hipBindTexture2D`, `hipBindTextureToArray`, `hipGetTextureAlignmentOffset`, `hipUnbindTexture`, `hipMemcpyToArray`, `hipMemcpyFromArray` |

Sources: [docs/reference/deprecated_api_list.rst:13-106]()

## Deprecated Context and Device Management

Context management APIs were marked for deprecation starting with ROCm 1.9.0 [docs/reference/deprecated_api_list.rst:140-148](). HIP favors the runtime's implicit context management via device-based APIs.

### Context vs. Device API Mapping

| Deprecated Context API | Recommended Runtime API |
|-------------------------|-------------------------|
| `hipCtxCreate`, `hipCtxSetCurrent` | `hipSetDevice` |
| `hipCtxGetCurrent`, `hipCtxGetDevice` | `hipGetDevice` |
| `hipCtxSynchronize` | `hipDeviceSynchronize` |
| `hipCtxEnablePeerAccess` | `hipDeviceEnablePeerAccess` |
| `hipDevicePrimaryCtxRetain` | `hipSetDevice` |

Sources: [docs/reference/deprecated_api_list.rst:142-177]()

## Deprecated Data Structures

As the HIP API evolves, internal structures are versioned. Older versions of structures are kept in `hip_deprecated.h` for binary compatibility but should not be used in new development.

### hipDeviceProp_t Versioning
The structure `hipDeviceProp_tR0000` is the legacy version of device properties [include/hip/hip_deprecated.h:13](). Modern code uses `hipDeviceProp_t` [include/hip/hip_runtime_api.h:95](), which is currently aliased to `hipDeviceProp_tR0600` [include/hip/hip_runtime_api.h:88]().

Title: Evolution of Device Property Structures
```mermaid
classDiagram
    class hipDeviceProp_tR0000 {
        <<Deprecated>>
        +int gcnArch
        +char gcnArchName[256]
        +int major
        +int minor
    }
    class hipDeviceProp_tR0600 {
        <<Current>>
        +hipUUID uuid
        +char luid[8]
        +int multiProcessorCount
    }
    hipDeviceProp_tR0000 <|-- hipDeviceProp_tR0600 : "Evolution (hip_deprecated.h to hip_runtime_api.h)"
```

Sources: [include/hip/hip_deprecated.h:13-92](), [include/hip/hip_runtime_api.h:87-95](), [include/hip/hip_runtime_api.h:100-241]()

## Deprecated Memory and Profiling Functions

### Host Memory Allocation
Functions `hipMallocHost` and `hipMemAllocHost` are deprecated since ROCm 3.1.0. Developers should use `hipHostAlloc` instead [docs/reference/deprecated_api_list.rst:119-123]().

### Profiling
The `hipProfilerStart` and `hipProfilerStop` functions are deprecated since ROCm 3.0.0 [docs/reference/deprecated_api_list.rst:127-130](). The ROCm ecosystem now favors external tools like `roctracer` or `rocTX` for more granular performance analysis.

Sources: [docs/reference/deprecated_api_list.rst:119-123](), [docs/reference/deprecated_api_list.rst:127-139]()

## Summary of Flags and Enums

Certain flags within driver types have also been deprecated or replaced by more specific identifiers:
- `deviceOverlap` in `hipDeviceProp_t` is deprecated; use `asyncEngineCount` instead [include/hip/hip_runtime_api.h:123-123]().
- `gcnArch` in legacy property structs is deprecated; use `gcnArchName` for precise identification [include/hip/hip_deprecated.h:49-49]().

Sources: [include/hip/hip_runtime_api.h:123-123](), [include/hip/hip_deprecated.h:49-49]()

---

# Page: Kernel Language and Programming Model

# Kernel Language and Programming Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/how-to/hip_cpp_language_extensions.rst](docs/how-to/hip_cpp_language_extensions.rst)
- [docs/how-to/hip_runtime_api/asynchronous.rst](docs/how-to/hip_runtime_api/asynchronous.rst)
- [docs/how-to/hip_runtime_api/call_stack.rst](docs/how-to/hip_runtime_api/call_stack.rst)
- [docs/how-to/hip_runtime_api/error_handling.rst](docs/how-to/hip_runtime_api/error_handling.rst)
- [docs/how-to/hip_runtime_api/hipgraph.rst](docs/how-to/hip_runtime_api/hipgraph.rst)
- [docs/how-to/hip_runtime_api/memory_management/host_memory.rst](docs/how-to/hip_runtime_api/memory_management/host_memory.rst)
- [docs/how-to/performance_guidelines.rst](docs/how-to/performance_guidelines.rst)
- [docs/reference/complex_math_api.rst](docs/reference/complex_math_api.rst)
- [docs/understand/compilers.rst](docs/understand/compilers.rst)
- [docs/understand/hardware_implementation.rst](docs/understand/hardware_implementation.rst)
- [docs/understand/performance_optimization.rst](docs/understand/performance_optimization.rst)
- [docs/understand/programming_model.rst](docs/understand/programming_model.rst)

</details>



This section documents the HIP kernel language, the Single Instruction Multiple Thread (SIMT) programming model, and how these abstractions map to underlying AMD GPU hardware. HIP provides a C++ based language that allows developers to write massively parallel code that is portable across AMD and NVIDIA platforms.

## Overview

The HIP programming model is based on a heterogeneous architecture where a **host** (CPU) manages execution and data movement for one or more **devices** (GPUs) [docs/understand/programming_model.rst:101-104](). HIP extends standard C++ to support this model, providing qualifiers to distinguish between host and device code and built-in variables to identify threads within a parallel grid.

### Relationship of Core Concepts

The following diagram illustrates how the HIP programming model bridges the gap between high-level C++ code and the physical GPU hardware.

**Code-to-Hardware Mapping**
```mermaid
graph TD
    subgraph "Natural Language / Logic Space"
        Kernel["Kernel (__global__)"]
        Grid["Grid (Total Work)"]
        Block["Block (Workgroup)"]
        Thread["Thread (Lane)"]
        Warp["Warp / Wavefront"]
    end

    subgraph "Code Entity Space (HIP C++)"
        Launch["hipLaunchKernelGGL / <<<>>>"]
        GridDim["dim3 gridDim"]
        BlockDim["dim3 blockDim"]
        ThreadIdx["threadIdx.x/y/z"]
        LDS["__shared__ memory"]
        Sync["__syncthreads()"]
    end

    subgraph "Hardware Entity Space (AMD GPU)"
        CP["Command Processor (CP)"]
        ACE["Asynchronous Compute Engine (ACE)"]
        SPI["Shader Processor Input (SPI)"]
        CU["Compute Unit (CU)"]
        SIMD["SIMD Unit / ALU"]
        LDS_HW["Local Data Share (LDS)"]
        VGPR["Vector Registers (VGPR)"]
    end

    Kernel --> Launch --> CP
    Launch --> ACE
    Grid --> GridDim --> ACE
    Block --> BlockDim --> SPI
    SPI --> CU
    Thread --> ThreadIdx --> SIMD
    Warp --> SIMD
    LDS --> LDS_HW
    Sync --> CU
    ThreadIdx -.-> VGPR
```
Sources: [docs/understand/programming_model.rst:41-53](), [docs/understand/hardware_implementation.rst:28-40](), [docs/understand/hardware_implementation.rst:53-58](), [docs/understand/hardware_implementation.rst:92-102](), [docs/how-to/hip_cpp_language_extensions.rst:83-102]()

## 6.1 HIP C++ Language Extensions

HIP extends C++ with specific qualifiers and built-in variables to enable device-side programming. These extensions allow the compiler to generate specialized ISA (Instruction Set Architecture) for GPU compute units.

*   **Function Qualifiers**: HIP uses `__host__`, `__device__`, and `__global__` to define where a function is compiled for and where it can be called from [docs/how-to/hip_cpp_language_extensions.rst:20-58]().
*   **Built-in Variables**: Kernels use `threadIdx`, `blockIdx`, `blockDim`, and `gridDim` to determine their position within the parallel execution grid [docs/how-to/hip_cpp_language_extensions.rst:48-51]().
*   **Memory Qualifiers**: Variables can be placed in different memory hierarchies using qualifiers like `__shared__` (for Local Data Share) or `__constant__` [docs/understand/programming_model.rst:111-118]().
*   **Kernel Launch**: Kernels are launched using the triple-chevron `<<<...>>>` syntax or the `hipLaunchKernelGGL` macro [docs/how-to/hip_cpp_language_extensions.rst:83-85]().
*   **Advanced Features**: HIP supports complex number operations via `hipFloatComplex` [docs/reference/complex_math_api.rst:36-38]() and recursion within kernels, provided the device call stack size is managed [docs/how-to/hip_runtime_api/call_stack.rst:49-55]().

For details, see [HIP C++ Language Extensions](#6.1).

## 6.2 GPU Programming Model

The HIP programming model follows the SIMT (Single Instruction, Multiple Threads) execution paradigm. This model allows thousands of threads to execute the same instruction stream on different data elements.

*   **Thread Hierarchy**: Work is organized into a 3D grid of blocks, where each block contains a 3D array of threads [docs/how-to/hip_cpp_language_extensions.rst:93-96]().
*   **Execution Units**: On AMD hardware, threads are grouped into **wavefronts** (64 threads for CDNA, 32 for RDNA) which execute in lock-step on a SIMD unit [docs/understand/hardware_implementation.rst:152-155]().
*   **Memory Hierarchy**: HIP provides access to various memory types including Global Memory (VRAM), Constant Memory, and Local Data Share (LDS) for high-speed inter-thread communication within a block [docs/understand/hardware_implementation.rst:108-113]().
*   **Hardware Mapping**: The model abstracts the underlying **Compute Units (CU)** and **Shader Engines (SE)**, allowing the same HIP code to run on different GPU generations (e.g., `gfx90a`, `gfx1100`) [docs/understand/compilers.rst:63-78]().
*   **Execution Graphs**: Beyond streams, HIP supports **HIP Graphs** (`hipGraph_t`), which allow pre-defining a task-graph of kernels and memory operations to reduce launch overhead [docs/how-to/hip_runtime_api/hipgraph.rst:11-16]().

**SIMT Execution Flow**
```mermaid
sequenceDiagram
    participant Host as "Host (CPU)"
    participant CP as "Command Processor (CP)"
    participant SPI as "Workgroup Manager (SPI)"
    participant CU as "Compute Unit (CU)"

    Host->>CP: hipLaunchKernelGGL(grid, block, ...)
    CP->>SPI: Dispatch Kernel Workgroups
    SPI->>CU: Map Block to CU (Check VGPR/LDS)
    Note over CU: Resource Check: VGPRs, SGPRs, LDS
    loop Per Wavefront
        CU->>CU: Execute SIMD Instructions (v_add_f32, etc.)
    end
    CU-->>Host: Signal Completion (via Event/Stream Sync)
```
Sources: [docs/understand/hardware_implementation.rst:31-39](), [docs/understand/hardware_implementation.rst:92-102](), [docs/understand/hardware_implementation.rst:168-170](), [docs/understand/compilers.rst:145-148]()

For details, see [GPU Programming Model](#6.2).

## 6.3 Performance Optimization

Optimizing HIP applications requires balancing resource utilization to hide latency and saturate the GPU's massive bandwidth.

*   **Occupancy**: The ratio of active wavefronts to the maximum supported by a Compute Unit. It is limited by register usage (VGPRs) and shared memory (LDS) [docs/how-to/hip_cpp_language_extensions.rst:120-129]().
*   **Memory Coalescing**: Ensuring global memory accesses by threads in a wavefront are grouped into the fewest possible cache line transactions [docs/understand/performance_optimization.rst:151-160]().
*   **Roofline Model**: A visual analysis tool used to determine if a kernel is **compute-bound** (limited by ALU throughput) or **memory-bound** (limited by HBM bandwidth) [docs/understand/performance_optimization.rst:53-67]().
*   **Profiling Tools**: Developers use `rocprofv3` for hardware counters and `amd-smi` for monitoring system-level GPU utilization [docs/how-to/performance_guidelines.rst:61-83]().
*   **Launch Bounds**: The `__launch_bounds__` qualifier allows programmers to provide hints to the compiler to optimize register usage for specific block sizes [docs/how-to/hip_cpp_language_extensions.rst:130-137]().

For details, see [Performance Optimization](#6.3).

---
*Sources: [docs/how-to/hip_cpp_language_extensions.rst](), [docs/understand/programming_model.rst](), [docs/understand/hardware_implementation.rst](), [docs/understand/performance_optimization.rst](), [docs/how-to/performance_guidelines.rst](), [docs/understand/compilers.rst](), [docs/how-to/hip_runtime_api/hipgraph.rst](), [docs/how-to/hip_runtime_api/call_stack.rst]()*

---

# Page: HIP C++ Language Extensions

# HIP C++ Language Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/how-to/hip_cpp_language_extensions.rst](docs/how-to/hip_cpp_language_extensions.rst)
- [docs/how-to/hip_runtime_api/asynchronous.rst](docs/how-to/hip_runtime_api/asynchronous.rst)
- [docs/how-to/hip_runtime_api/call_stack.rst](docs/how-to/hip_runtime_api/call_stack.rst)
- [docs/how-to/hip_runtime_api/error_handling.rst](docs/how-to/hip_runtime_api/error_handling.rst)
- [docs/how-to/hip_runtime_api/hipgraph.rst](docs/how-to/hip_runtime_api/hipgraph.rst)
- [docs/how-to/hip_runtime_api/memory_management/host_memory.rst](docs/how-to/hip_runtime_api/memory_management/host_memory.rst)
- [docs/reference/complex_math_api.rst](docs/reference/complex_math_api.rst)
- [docs/tools/example_codes/device_recursion.hip](docs/tools/example_codes/device_recursion.hip)
- [docs/tools/example_codes/dynamic_shared_memory_device.hip](docs/tools/example_codes/dynamic_shared_memory_device.hip)
- [docs/tools/example_codes/extern_shared_memory.hip](docs/tools/example_codes/extern_shared_memory.hip)
- [include/hip/device_functions.h](include/hip/device_functions.h)
- [include/hip/hip_common.h](include/hip/hip_common.h)
- [include/hip/hip_complex.h](include/hip/hip_complex.h)
- [include/hip/math_functions.h](include/hip/math_functions.h)

</details>



HIP (Heterogeneous-compute Interface for Portability) extends the C++ language with specific features designed for heterogeneous programming. These extensions allow developers to define code that runs on the GPU (device) and manage how it interacts with the CPU (host). These extensions primarily cover function and variable qualifiers, execution configuration, and built-in variables for thread identification.

## Function Qualifiers

HIP introduces qualifiers to define the execution context of functions and control compiler inlining behavior.

### Execution Context Qualifiers
*   `__host__`: Specifies that a function executes on the host. This is the default qualifier for functions if none is provided [docs/how-to/hip_cpp_language_extensions.rst:29-35](). It cannot be combined with `__global__` [docs/how-to/hip_cpp_language_extensions.rst:37-37]().
*   `__device__`: Specifies that a function executes on the device. These functions can only be called from other `__device__` or `__global__` functions [docs/how-to/hip_cpp_language_extensions.rst:42-44]().
*   `__host__ __device__`: Marks a function for compilation on both host and device. These functions cannot use HIP built-ins like `threadIdx` as they are unavailable on the host [docs/how-to/hip_cpp_language_extensions.rst:46-51]().
*   `__global__`: Defines a kernel function that executes on the device and is called from the host. Kernels must return `void` [docs/how-to/hip_cpp_language_extensions.rst:56-58]().

### Kernel Restrictions
Functions marked `__global__` have several restrictions:
*   No `std::initializer_list`, `va_list`, or variable number of arguments [docs/how-to/hip_cpp_language_extensions.rst:62-63]().
*   No references as parameters [docs/how-to/hip_cpp_language_extensions.rst:64-64]().
*   Parameters must have the same size and layout on both host and device (e.g., no `long double` or inconsistent struct layouts) [docs/how-to/hip_cpp_language_extensions.rst:65-66]().
*   HIP does not support dynamic parallelism; kernels cannot be launched from the device [docs/how-to/hip_cpp_language_extensions.rst:72-73]().

### Inline Control
*   `__noinline__`: Hints the compiler not to inline the function [docs/how-to/hip_cpp_language_extensions.rst:112-114]().
*   `__forceinline__`: Forces the compiler to inline the function [docs/how-to/hip_cpp_language_extensions.rst:114-115]().

Sources: [docs/how-to/hip_cpp_language_extensions.rst:20-119]()

## Kernel Execution Configuration

Launching a `__global__` function requires specifying a grid and block dimension, shared memory allocation, and an execution stream.

### Triple Chevron Syntax
HIP supports the standard CUDA triple chevron syntax: `kernel<<<gridDim, blockDim, dynamicShared, stream>>>(args)`.

### hipLaunchKernelGGL
For portability and template support, HIP provides the `hipLaunchKernelGGL` macro [docs/how-to/hip_cpp_language_extensions.rst:84-85]().

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `kernelName` | Symbol | The name of the kernel (optionally wrapped in `HIP_KERNEL_NAME`) |
| `gridDim` | `dim3` | 3D grid dimensions (number of blocks) |
| `blockDim` | `dim3` | 3D block dimensions (threads per block) |
| `dynamicShared` | `size_t` | Bytes of dynamic shared memory to allocate per block |
| `stream` | `hipStream_t` | The stream for execution (0 for default stream) |

**Code Entity Relationship: Kernel Launch Path**
The following diagram illustrates how a kernel call in C++ source maps to the HIP execution configuration.

Title: Kernel Launch Data Flow
```mermaid
graph TD
    subgraph "Host_Code_Space"
        A["__global__ void kernel(...)"] -- "Defined in" --> B["Source File (.hip)"]
        C["kernel<<< g, b, s, st >>>(...)"] -- "Launch Call" --> D["hipLaunchKernelGGL"]
    end

    subgraph "HIP_Runtime_Space"
        D -- "Validates" --> E["gridDim (dim3)"]
        D -- "Validates" --> F["blockDim (dim3)"]
        D -- "Allocates" --> G["dynamicShared (size_t)"]
    end

    subgraph "Device_Execution_Space"
        E & F & G --> H["GPU Compute Unit"]
    end
```
Sources: [docs/how-to/hip_cpp_language_extensions.rst:78-102](), [docs/how-to/hip_runtime_api/asynchronous.rst:68-75]()

## Built-in Variables

HIP provides built-in variables to allow threads to identify themselves within the grid and block hierarchy.

| Variable | Type | Description |
| :--- | :--- | :--- |
| `gridDim` | `dim3` | Dimensions of the grid in blocks [docs/how-to/hip_cpp_language_extensions.rst:224-224]() |
| `blockIdx` | `uint3` | Index of the current block within the grid [docs/how-to/hip_cpp_language_extensions.rst:225-225]() |
| `blockDim` | `dim3` | Dimensions of the block in threads [docs/how-to/hip_cpp_language_extensions.rst:226-226]() |
| `threadIdx` | `uint3` | Index of the current thread within the block [docs/how-to/hip_cpp_language_extensions.rst:227-227]() |
| `warpSize` | `int` | Number of threads in a warp/wavefront (e.g., 32 or 64) [docs/how-to/hip_cpp_language_extensions.rst:228-228]() |

Sources: [docs/how-to/hip_cpp_language_extensions.rst:221-230]()

## Memory Qualifiers

Memory qualifiers define where variables are stored within the GPU memory hierarchy.

*   `__device__`: Variable resides on the device. If not combined with other qualifiers, it has the lifetime of the HIP context [docs/how-to/hip_cpp_language_extensions.rst:252-255]().
*   `__constant__`: Resides in constant memory. It is accessible by all threads and has a lifetime of the HIP context [docs/how-to/hip_cpp_language_extensions.rst:262-264]().
*   `__shared__`: Resides in Local Data Store (LDS) or shared memory. It is shared among all threads within a block and has the lifetime of that block [docs/how-to/hip_cpp_language_extensions.rst:271-274]().
*   `extern __shared__`: Used for dynamic shared memory where the size is specified at kernel launch [docs/tools/example_codes/dynamic_shared_memory_device.hip:14-14]().
*   `__managed__`: Defines a variable that can be used on both host and device (Unified Memory) [docs/how-to/hip_cpp_language_extensions.rst:282-283]().

Sources: [docs/how-to/hip_cpp_language_extensions.rst:248-285](), [docs/tools/example_codes/dynamic_shared_memory_device.hip:14-24]()

## Performance Tuning: Launch Bounds

The `__launch_bounds__` qualifier is a performance optimization tool that provides hints to the compiler regarding register usage and occupancy [docs/how-to/hip_cpp_language_extensions.rst:120-131]().

```cpp
__global__ void __launch_bounds__(MAX_THREADS_PER_BLOCK, MIN_WARPS_PER_EXECUTION_UNIT)
kernel_name(...) { ... }
```

*   `MAX_THREADS_PER_BLOCK`: A guarantee that the kernel will not be launched with more than this number of threads [docs/how-to/hip_cpp_language_extensions.rst:144-145]().
*   `MIN_WARPS_PER_EXECUTION_UNIT`: A hint to the compiler to ensure enough resources are available to run at least this many warps concurrently [docs/how-to/hip_cpp_language_extensions.rst:170-173]().

Sources: [docs/how-to/hip_cpp_language_extensions.rst:120-175]()

## Math and Complex Support

HIP provides comprehensive math support for device code, including standard C++ math functions and complex number operations.

### Header Organization
The HIP runtime routes math calls based on the platform (`AMD` or `NVIDIA`) using common headers:
*   `hip/math_functions.h`: Includes platform-specific math implementations [include/hip/math_functions.h:7-26]().
*   `hip/hip_complex.h`: Provides `hipFloatComplex` and `hipDoubleComplex` types [include/hip/hip_complex.h:7-22]().
*   `hip/device_functions.h`: Routes to platform-specific device functions [include/hip/device_functions.h:7-22]().

### Complex API
HIP complex types are available on both host and device [docs/reference/complex_math_api.rst:11-14]().

| Feature | Single Precision | Double Precision |
| :--- | :--- | :--- |
| Type | `hipFloatComplex` (alias: `hipComplex`) | `hipDoubleComplex` |
| Constructor | `make_hipFloatComplex` | `make_hipDoubleComplex` |
| Real Part | `hipCrealf` | `hipCreal` |
| Addition | `hipCaddf` | `hipCadd` |
| Multiplication | `hipCmulf` | `hipCmul` |

Sources: [include/hip/math_functions.h:18-24](), [docs/reference/complex_math_api.rst:23-130](), [include/hip/hip_complex.h:14-21]()

## C++ Standard Support

HIP supports C++ features in device code, though some limitations apply compared to host code.

Title: HIP C++ Language Entity Mapping
```mermaid
classDiagram
    class DeviceCode {
        <<Kernel>>
        +__global__ void kernel()
        +__device__ void helper()
    }
    class HostCode {
        <<Host>>
        +__host__ void main()
        +hipLaunchKernelGGL()
    }
    class MemoryQualifiers {
        +__shared__ lds_var
        +__constant__ const_var
        +__device__ global_var
    }
    class BuiltInVariables {
        +uint3 threadIdx
        +uint3 blockIdx
        +dim3 blockDim
        +dim3 gridDim
    }

    HostCode --> DeviceCode : launches
    DeviceCode ..> BuiltInVariables : uses
    DeviceCode ..> MemoryQualifiers : accesses
```

### Supported Features
*   **Templates**: Includes variadic templates with one parameter pack at the end [docs/how-to/hip_cpp_language_extensions.rst:68-69]().
*   **Recursion**: Supported in device code, provided the call stack limit is not exceeded [docs/how-to/hip_runtime_api/call_stack.rst:49-54]().
*   **Classes and Structs**: With caveats on layout consistency between host and device [docs/how-to/hip_cpp_language_extensions.rst:66-66]().

### Platform Macros
The file `hip/hip_common.h` defines macros used to detect the compilation environment:
*   `__HIP_PLATFORM_AMD__`: Set when compiling for AMD hardware [include/hip/hip_common.h:18-20]().
*   `__HIP_PLATFORM_NVIDIA__`: Set when compiling for NVIDIA hardware [include/hip/hip_common.h:25-27]().
*   `__HIP_DEVICE_COMPILE__`: Set to `1` during the device-side compilation pass [include/hip/hip_common.h:36-39]().

Sources: [include/hip/hip_common.h:15-39](), [docs/how-to/hip_cpp_language_extensions.rst:60-70](), [docs/how-to/hip_runtime_api/call_stack.rst:9-25]()

---

# Page: GPU Programming Model

# GPU Programming Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/data/understand/hardware_implementation/cdna2_gcd.png](docs/data/understand/hardware_implementation/cdna2_gcd.png)
- [docs/data/understand/hardware_implementation/cdna3_cu.png](docs/data/understand/hardware_implementation/cdna3_cu.png)
- [docs/data/understand/hardware_implementation/rdna3_cu.png](docs/data/understand/hardware_implementation/rdna3_cu.png)
- [docs/data/understand/programming_model/cdna2_gcd.png](docs/data/understand/programming_model/cdna2_gcd.png)
- [docs/data/understand/programming_model/cdna3_cu.png](docs/data/understand/programming_model/cdna3_cu.png)
- [docs/data/understand/programming_model/cpu-gpu-comparison.drawio](docs/data/understand/programming_model/cpu-gpu-comparison.drawio)
- [docs/data/understand/programming_model/cpu-gpu-comparison.svg](docs/data/understand/programming_model/cpu-gpu-comparison.svg)
- [docs/data/understand/programming_model/host-device-flow.drawio](docs/data/understand/programming_model/host-device-flow.drawio)
- [docs/data/understand/programming_model/multi-gpu.svg](docs/data/understand/programming_model/multi-gpu.svg)
- [docs/data/understand/programming_model/rdna3_cu.png](docs/data/understand/programming_model/rdna3_cu.png)
- [docs/data/understand/programming_model/simt-execution.svg](docs/data/understand/programming_model/simt-execution.svg)
- [docs/data/understand/programming_model/stream-workflow.drawio](docs/data/understand/programming_model/stream-workflow.drawio)
- [docs/data/understand/programming_model/stream-workflow.svg](docs/data/understand/programming_model/stream-workflow.svg)
- [docs/how-to/performance_guidelines.rst](docs/how-to/performance_guidelines.rst)
- [docs/tutorial/prerequisites.rst](docs/tutorial/prerequisites.rst)
- [docs/tutorial/programming-patterns.rst](docs/tutorial/programming-patterns.rst)
- [docs/tutorial/programming-patterns/atomic_operations_histogram.rst](docs/tutorial/programming-patterns/atomic_operations_histogram.rst)
- [docs/tutorial/programming-patterns/cpu_gpu_kmeans.rst](docs/tutorial/programming-patterns/cpu_gpu_kmeans.rst)
- [docs/tutorial/programming-patterns/matrix_multiplication.rst](docs/tutorial/programming-patterns/matrix_multiplication.rst)
- [docs/tutorial/programming-patterns/multikernel_bfs.rst](docs/tutorial/programming-patterns/multikernel_bfs.rst)
- [docs/tutorial/programming-patterns/stencil_operations.rst](docs/tutorial/programming-patterns/stencil_operations.rst)
- [docs/understand/compilers.rst](docs/understand/compilers.rst)
- [docs/understand/hardware_implementation.rst](docs/understand/hardware_implementation.rst)
- [docs/understand/performance_optimization.rst](docs/understand/performance_optimization.rst)
- [docs/understand/programming_model.rst](docs/understand/programming_model.rst)

</details>



The HIP programming model enables mapping data-parallel C/C++ algorithms to massively parallel SIMD (Single Instruction, Multiple Data) architectures. It defines a heterogeneous execution environment where a **host** (CPU) manages execution and data movement for one or more **devices** (GPUs) [docs/understand/programming_model.rst:13-16]().

## SIMT Execution Model

HIP follows the **Single Instruction, Multiple Threads (SIMT)** model. In this model, multiple threads execute the same instruction simultaneously on different data elements [docs/understand/programming_model.rst:77-79]().

### Thread Hierarchy
To manage massive parallelism, HIP organizes threads into a three-level hierarchy:

1.  **Thread**: The basic unit of execution. Each thread has its own unique coordinates within a block (e.g., `threadIdx.x`, `threadIdx.y`) [docs/tutorial/programming-patterns/matrix_multiplication.rst:175-176]().
2.  **Block (Workgroup)**: A collection of threads that execute on the same Compute Unit (CU). Threads within a block can synchronize and share data via Local Data Share (LDS) [docs/understand/hardware_implementation.rst:99-108]().
3.  **Grid**: The complete set of blocks launched for a single kernel. Grids can be 1D, 2D, or 3D, often defined using the `dim3` type [docs/tutorial/programming-patterns/stencil_operations.rst:100-108]().

### Wavefronts and Warps
While the programmer defines threads and blocks, the hardware groups threads into fixed-size units for execution:
*   **Wavefront (AMD CDNA)**: 64 threads [docs/understand/hardware_implementation.rst:153-154]().
*   **Warp (AMD RDNA)**: 32 threads [docs/understand/hardware_implementation.rst:153-154]().

All threads in a wavefront/warp execute the same instruction in lock-step. If threads within a wavefront follow different execution paths (branching), the hardware uses **predication masking**, where divergent paths are executed sequentially and results for inactive threads are masked out, leading to wasted ALU cycles [docs/understand/programming_model.rst:82-86]().

**Sources:** [docs/understand/programming_model.rst:77-86](), [docs/understand/hardware_implementation.rst:99-108](), [docs/understand/hardware_implementation.rst:153-154](), [docs/tutorial/programming-patterns/matrix_multiplication.rst:175-185]().

## Memory Hierarchy

HIP exposes several distinct memory spaces, each with different scopes, lifetimes, and performance characteristics.

| Memory Type | Qualifier | Scope | Hardware Implementation | Characteristics |
| :--- | :--- | :--- | :--- | :--- |
| **Global** | `__device__` | Grid | High Bandwidth Memory (HBM) / VRAM | Highest capacity, highest latency. Accessible by all threads [docs/understand/performance_optimization.rst:156-159](). |
| **Shared (LDS)** | `__shared__` | Block | Local Data Share (LDS) on CU | Low latency, high bandwidth. Used for inter-thread communication [docs/understand/programming_model.rst:115-118](). |
| **Constant** | `__constant__` | Grid | Scalar L1 Data Cache (sL1D) | Read-only, optimized for uniform access across a wavefront [docs/understand/hardware_implementation.rst:121-126](). |
| **Local** | (automatic) | Thread | Registers / Scratch space | Private to each thread. Spills to global memory if registers are exhausted [docs/understand/programming_model.rst:74-75](). |

### Data Flow and Caching
*   **L1 Cache**: Each CU has a Vector L1 cache for thread-private data and shares a Scalar L1 (sL1D) for uniform data like kernel arguments [docs/understand/hardware_implementation.rst:116-126]().
*   **L2 Cache**: A larger, unified cache shared across all Shader Engines, backing the L1 caches [docs/understand/hardware_implementation.rst:135-138]().
*   **Texture/Image**: Specialized units for hardware-accelerated interpolation and boundary handling [docs/tutorial/programming-patterns/stencil_operations.rst:37-41]().

**Sources:** [docs/understand/programming_model.rst:109-118](), [docs/understand/hardware_implementation.rst:116-126](), [docs/understand/hardware_implementation.rst:158-164](), [docs/understand/performance_optimization.rst:151-160]().

## Hardware Mapping: AMD CDNA/RDNA

HIP abstractions map directly to physical hardware components on AMD GPUs.

### Compute Unit (CU)
The CU is the fundamental execution block. It contains:
*   **VALU (Vector ALU)**: Executes vector instructions (floating point/integer math) per thread [docs/understand/hardware_implementation.rst:145-150]().
*   **SALU (Scalar ALU)**: Handles control flow and uniform calculations shared by the entire wavefront [docs/understand/hardware_implementation.rst:119-125]().
*   **LDS**: High-speed memory for `__shared__` variables [docs/understand/hardware_implementation.rst:108]().
*   **Matrix Cores (MFMA)**: Specialized units for Matrix Fused Multiply-Add operations, critical for AI workloads [docs/understand/performance_optimization.rst:63-65]().

### Hardware Hierarchy Mapping
The logical hierarchy of a HIP kernel launch is dispatched to the hardware via the **Command Processor (CP)** and **Asynchronous Compute Engines (ACE)** [docs/understand/hardware_implementation.rst:31-40]().

**HIP Entity to Hardware Mapping**
```mermaid
graph TD
    subgraph "Software (HIP Kernel Launch)"
        GRID["Grid (hipLaunchKernelGGL)"]
        BLOCK["Block (Workgroup)"]
        THREAD["Thread"]
    end

    subgraph "Hardware (AMD GPU)"
        GPU["GPU Device"]
        SE["Shader Engine (SE)"]
        CU["Compute Unit (CU)"]
        SIMD["SIMD Unit / VALU"]
        LDS_HW["Local Data Share (LDS)"]
    end

    GRID -->|"Dispatched by ACE"| GPU
    GPU --> SE
    BLOCK -->|"Scheduled by SPI"| CU
    CU --- LDS_HW
    THREAD -->|"Executed on"| SIMD
```
**Sources:** [docs/understand/hardware_implementation.rst:31-40](), [docs/understand/hardware_implementation.rst:62-71](), [docs/understand/hardware_implementation.rst:89-102](), [docs/understand/performance_optimization.rst:122-126]().

## Heterogeneous Workflow

Execution typically follows a cyclical pattern where the CPU (Host) manages the GPU (Device).

### Kernel Execution Flow
The interaction between the CPU host and the GPU device is managed by the HIP runtime and the hardware Command Processor.

**Host-Device Interaction Diagram**
```mermaid
sequenceDiagram
    participant H as Host (CPU)
    participant CP as Command Processor (CPF/CPC)
    participant ACE as Asynchronous Compute Engine
    participant CU as Compute Unit

    H->>H: hipMalloc() & hipMemcpy(HostToDevice)
    H->>CP: hipLaunchKernelGGL()
    CP->>ACE: Decode & Queue Dispatch
    ACE->>CU: Distribute Workgroups via SPI
    loop Per Wavefront
        CU->>CU: Execute SIMT (VALU/SALU) Instructions
    end
    CU-->>H: Interrupt / Event Signal via DMA
    H->>H: hipMemcpy(DeviceToHost)
```

### Atomic Operations
To handle concurrent memory updates safely, HIP provides atomic primitives like `atomicAdd`. These are implemented in hardware through a **memory arbitration unit** that locks cache lines or performs modifications at the memory controller level [docs/tutorial/programming-patterns/atomic_operations_histogram.rst:108-118]().

**Sources:** [docs/understand/programming_model.rst:101-107](), [docs/understand/hardware_implementation.rst:31-46](), [docs/understand/hardware_implementation.rst:53-58](), [docs/tutorial/programming-patterns/atomic_operations_histogram.rst:123-144]().

## Performance Concepts

*   **Occupancy**: The ratio of active wavefronts to the maximum possible wavefronts per CU. It is limited by registers (VGPRs/SGPRs) and LDS usage [docs/understand/hardware_implementation.rst:103-108]().
*   **Roofline Model**: A visual model used to determine if a kernel is **Compute-bound** (limited by ALU throughput) or **Memory-bound** (limited by HBM bandwidth) [docs/understand/performance_optimization.rst:53-61]().
*   **Arithmetic Intensity**: The ratio of arithmetic operations (FLOPs) to memory bytes accessed. High intensity is required to saturate compute throughput [docs/understand/performance_optimization.rst:69-76]().

**Sources:** [docs/understand/performance_optimization.rst:34-50](), [docs/understand/performance_optimization.rst:69-76](), [docs/understand/hardware_implementation.rst:151-157]().

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/data/understand/hardware_implementation/compute_unit.drawio](docs/data/understand/hardware_implementation/compute_unit.drawio)
- [docs/data/understand/hardware_implementation/compute_unit.svg](docs/data/understand/hardware_implementation/compute_unit.svg)
- [docs/data/understand/hardware_implementation/gcn_compute_unit.png](docs/data/understand/hardware_implementation/gcn_compute_unit.png)
- [docs/data/understand/hardware_implementation/l2perf_model.png](docs/data/understand/hardware_implementation/l2perf_model.png)
- [docs/data/understand/hardware_implementation/lds.png](docs/data/understand/hardware_implementation/lds.png)
- [docs/data/understand/hardware_implementation/lds.svg](docs/data/understand/hardware_implementation/lds.svg)
- [docs/data/understand/hardware_implementation/selayout.png](docs/data/understand/hardware_implementation/selayout.png)
- [docs/data/understand/performance_optimization/roofline.svg](docs/data/understand/performance_optimization/roofline.svg)
- [docs/data/understand/performance_optimization/roofline.typ](docs/data/understand/performance_optimization/roofline.typ)
- [docs/how-to/performance_guidelines.rst](docs/how-to/performance_guidelines.rst)
- [docs/reference/hardware_features.rst](docs/reference/hardware_features.rst)
- [docs/understand/compilers.rst](docs/understand/compilers.rst)
- [docs/understand/hardware_implementation.rst](docs/understand/hardware_implementation.rst)
- [docs/understand/performance_optimization.rst](docs/understand/performance_optimization.rst)
- [docs/understand/programming_model.rst](docs/understand/programming_model.rst)

</details>



The HIP performance optimization guide provides technical strategies for maximizing throughput and minimizing latency on AMD GPU architectures. Optimization in HIP involves managing the mapping between software constructs (threads, blocks, grids) and hardware resources (Compute Units, SIMD lanes, and memory hierarchies).

## Optimization Workflow

A systematic approach is required to identify and resolve performance bottlenecks:

1.  **Baseline Measurement**: Use `rocprofv3` to collect metrics on kernel execution time, occupancy, and CU utilization [docs/how-to/performance_guidelines.rst:24-35]().
2.  **Bottleneck Analysis**: Determine if the kernel is compute-bound, memory-bound, or overhead-bound using the Roofline model [docs/understand/performance_optimization.rst:34-43]().
3.  **Targeted Optimization**: Apply specific techniques such as memory coalescing, LDS conflict resolution, or register pressure reduction [docs/how-to/performance_guidelines.rst:44-46]().
4.  **Verification**: Re-profile to confirm gains and iterate [docs/how-to/performance_guidelines.rst:48-54]().

### Performance Analysis Tools

| Tool | Purpose | Key Metrics/Features |
| :--- | :--- | :--- |
| `rocprofv3` | Detailed profiling | VALU utilization, memory bandwidth, warp occupancy, API tracing [docs/how-to/performance_guidelines.rst:61-83]() |
| `amd-smi` | System monitoring | Real-time GPU activity, power draw, clock speeds, thermal readings [docs/how-to/performance_guidelines.rst:126-141]() |
| **ROCprof Compute Viewer** | GUI Analysis | Counter correlation and hierarchical performance breakdowns [docs/how-to/performance_guidelines.rst:108-121]() |
| **Perfetto** | Trace Visualization | Application-level timelines showing host-device synchronization [docs/how-to/performance_guidelines.rst:84-95]() |

Sources: [docs/how-to/performance_guidelines.rst:19-153](), [docs/understand/performance_optimization.rst:23-50]()

## The Roofline Model

The Roofline model is a visual representation used to determine whether a program is limited by memory bandwidth or arithmetic throughput [docs/understand/performance_optimization.rst:53-58]().

*   **Compute Roof**: The peak arithmetic rate of the target hardware, specifically the vector Arithmetic Logic Units (ALUs) or Matrix Fused Multiply-Add (MFMA) units [docs/understand/performance_optimization.rst:63-65]().
*   **Memory Roof**: The peak data transfer rate of the memory subsystem, primarily between High Bandwidth Memory (HBM) and on-chip caches [docs/understand/performance_optimization.rst:66-67]().
*   **Ridge Point**: The intersection where a kernel transitions from being memory-bound to compute-bound. Its x-coordinate gives the minimum arithmetic intensity required to escape memory bottlenecks [docs/understand/performance_optimization.rst:95-97]().

### Arithmetic Intensity and Bound States

**Arithmetic Intensity** is defined as the ratio of floating-point operations (FLOPs) to bytes of data moved from main memory [docs/understand/performance_optimization.rst:69-71]().

**Roofline Model Mapping**
```mermaid
graph TD
    subgraph "Hardware Constraints"
        CR["Compute Roof (Peak TFLOPs)"]
        MR["Memory Roof (Peak GB/s)"]
    end

    subgraph "Kernel States"
        AI["Arithmetic Intensity (FLOPs/Byte)"]
        MB["Memory-Bound"]
        CB["Compute-Bound"]
    end

    AI -- "Left of Ridge Point" --> MB
    AI -- "Right of Ridge Point" --> CB
    MB -- "Limited by" --> MR
    CB -- "Limited by" --> CR
```
Sources: [docs/understand/performance_optimization.rst:51-110]()

## Occupancy and Resource Constraints

Occupancy is the ratio of active warps (wavefronts) on a Compute Unit (CU) to the maximum number of warps the CU can support [docs/understand/performance_optimization.rst:152-157](). High occupancy helps hide latency by allowing the hardware sequencer to switch to another warp while one is stalled on a memory request [docs/understand/hardware_implementation.rst:152-157]().

The **Shader Processor Input (SPI)**, or workgroup manager, tracks four critical resources that limit concurrent execution and occupancy:
1.  **Warp Slots**: The execution contexts available on the CU [docs/understand/hardware_implementation.rst:105-105]().
2.  **VGPRs (Vector General-Purpose Registers)**: Shared among threads; higher register pressure per thread reduces the number of concurrent warps [docs/understand/hardware_implementation.rst:106-106]().
3.  **SGPRs (Scalar General-Purpose Registers)**: Shared by the warp; used for uniform control flow and pointers [docs/understand/hardware_implementation.rst:107-107]().
4.  **LDS (Local Data Share)**: On-chip memory shared within a workgroup [docs/understand/hardware_implementation.rst:108-108]().

### Code to Hardware Mapping: Launch Constraints

The following diagram bridges software kernel launch parameters to the hardware resource management entities.

**Kernel Launch Resource Mapping**
```mermaid
graph LR
    subgraph "Code Entity Space"
        K["__global__ Kernel"]
        BS["Block Size (threadIdx)"]
        GS["Grid Size (blockIdx)"]
        LDS_REQ["extern __shared__ memory"]
    end

    subgraph "Hardware Control Space"
        CP["Command Processor (CP)"]
        ACE["Asynchronous Compute Engine"]
        SPI["Shader Processor Input (SPI)"]
    end

    subgraph "Hardware Resource Space"
        CU["Compute Unit (CU)"]
        VGPR["VGPR File"]
        LDS_HW["LDS Memory Block"]
    end

    K -- "Launched via hipcc/amdclang++" --> CP
    CP -- "Decodes via CPC" --> ACE
    ACE -- "Dispatches Workgroups" --> SPI
    SPI -- "Checks Resource Availability" --> CU
    BS -- "Determines per-thread" --> VGPR
    LDS_REQ -- "Allocates in" --> LDS_HW
```
Sources: [docs/understand/hardware_implementation.rst:31-109](), [docs/understand/programming_model.rst:101-118](), [docs/understand/compilers.rst:42-43]()

## Memory Optimization

### Memory Coalescing
Memory coalescing occurs when threads in a warp access a contiguous block of global memory. Efficient hardware utilization requires that the memory requests from different threads in a wavefront (32 threads for RDNA, 64 for CDNA) map to a single transaction [docs/understand/hardware_implementation.rst:152-155]().

### LDS Bank Conflicts
The Local Data Share (LDS) is organized into banks. If multiple threads in a wavefront access different addresses within the same bank simultaneously, a bank conflict occurs, causing the hardware to serialize the requests and reducing throughput [docs/understand/hardware_implementation.rst:108-108]().

**Memory Hierarchy Data Flow**
```mermaid
graph TD
    subgraph "Memory Tiers"
        HBM["High Bandwidth Memory (HBM)"]
        L2["L2 Cache (Shared)"]
        L1D["L1 Vector Data Cache (sL1D)"]
        LDS["Local Data Share (LDS)"]
        REG["Registers (VGPR/SGPR)"]
    end

    HBM <--> L2
    L2 <--> L1D
    L1D <--> REG
    LDS <--> REG
    
    subgraph "Hardware ALUs"
        VALU["Vector ALU (v_ instructions)"]
        SALU["Scalar ALU (s_ instructions)"]
    end

    REG --> VALU
    REG --> SALU
    SALU -- "Uniform Access" --> L1D
```
Sources: [docs/understand/hardware_implementation.rst:116-165](), [docs/understand/performance_optimization.rst:38-40](), [docs/understand/compilers.rst:153-159]()

## Instruction Level Optimization

### Register Pressure
Registers are the fastest memory but are strictly limited. When a kernel uses too many Vector General-Purpose Registers (`VGPRs`), the `SPI` cannot schedule as many workgroups to the `CU`, leading to lower occupancy [docs/understand/hardware_implementation.rst:103-108](). Developers can analyze register usage by reviewing compiler-generated assembly (e.g., `v_add_f32`) or using `rocprofv3` [docs/understand/compilers.rst:145-162]().

### Scalar vs. Vector Operations
AMD architectures feature both Scalar ALUs (SALU) and Vector ALUs (VALU).
*   **SALU**: Executes instructions (prefix `s_`) shared by the warp for uniform values like loop counters or base pointers [docs/understand/hardware_implementation.rst:119-127]().
*   **VALU**: Executes instructions (prefix `v_`) per thread (SIMT) [docs/understand/hardware_implementation.rst:145-150]().

Moving calculations to the SALU reduces VALU pressure and improves overall instruction throughput by utilizing the separate scalar execution pipeline [docs/understand/compilers.rst:153-159]().

Sources: [docs/understand/hardware_implementation.rst:116-165](), [docs/understand/compilers.rst:141-158]()

---

# Page: Development and CI/CD

# Development and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.jenkins/Jenkinsfile](.jenkins/Jenkinsfile)
- [CODEOWNERS](CODEOWNERS)
- [Jenkinsfile](Jenkinsfile)
- [docker/dockerfile-build-ubuntu-16.04](docker/dockerfile-build-ubuntu-16.04)
- [docker/dockerfile-hip-ubuntu-16.04](docker/dockerfile-hip-ubuntu-16.04)
- [install.sh](install.sh)

</details>



This document provides a technical overview of the development infrastructure and Continuous Integration/Continuous Deployment (CI/CD) pipelines used in the HIP project. It covers the build environments, testing frameworks, and validation workflows that ensure code quality across both AMD and NVIDIA platforms.

For detailed information on specific areas, see the following child pages:
- [Testing Infrastructure](#7.1) — Organization of the Catch2-based test suite and `ctest` execution.
- [CI/CD Pipelines](#7.2) — Modern Jenkins pipelines, legacy Docker workflows, and GitHub Actions.
- [Documentation System](#7.3) — Documentation generation via Doxygen and Sphinx.

## Development Workflow

The HIP project follows a standardized development workflow based on Git. Contributions are validated through a series of automated checks before merging into the main branches.

```mermaid
flowchart TD
    A["Developer Workspace"] -->|"git push"| B["GitHub Pull Request"]
    B --> C{"Automated Validation"}
    
    subgraph "Validation Hooks"
        C1["PR Title Check"]
        C2["PR Description Check"]
        C3["Keyword Checker"]
        C4["Clang Format"]
    end
    
    C --> C1 & C2 & C3 & C4
    C1 & C2 & C3 & C4 --> D{"Jenkins CI"}
    
    D --> E["AMD Backend Build/Test"]
    D --> F["NVIDIA Backend Build/Test"]
    
    E & F -->|"Approval"| G["Merge to amd-staging"]
```

Sources: [.github/workflows/pr-title-validate.yml](), [.github/workflows/validate-pr-description.yml](), [.jenkins/Jenkinsfile]()

### Pull Request Validation
Every Pull Request (PR) must adhere to specific formatting rules:
- **PR Titles and Commits**: Must start with a Jira ticket ID (e.g., `SWDEV-<num>`) [.github/workflows/pr-title-validate.yml:16-18]().
- **PR Description**: Validated by a Python script `validate_pr_description.py` to ensure sections are not empty and checklists are properly utilized [.github/scripts/validate_pr_description.py:22-30]().
- **Code Style**: Enforced via `clang-format` through the `.github/hooks/clang-format-check.sh` script [.github/workflows/clang-format.yml:21-22]().

## CI/CD Pipeline Infrastructure

HIP utilizes two distinct Jenkins pipeline architectures to manage cross-platform validation and packaging.

### Modern Backend Testing Pipeline
The modern pipeline, defined in `.jenkins/Jenkinsfile`, focuses on functional testing across different hardware backends. It clones the core `hip` repository along with its dependencies: `hip-tests`, `clr` (Compute Language Runtime), and `hipcc` [.jenkins/Jenkinsfile:6-32]().

```mermaid
flowchart LR
    subgraph "Workspace Preparation"
        A["hip (HIP_DIR)"]
        B["hip-tests (HIP_TESTS_DIR)"]
        C["clr (CLR_DIR)"]
        D["hipcc (HIPCC_DIR)"]
    end

    A & B & C & D --> E["Stage: BUILD HIP"]
    E --> F["Stage: BUILD HIP TESTS"]
    F --> G["Stage: TEST"]

    subgraph "Execution Nodes"
        G1["hip-amd-gfx908-ubu2004"]
        G2["hip-nvidia-rtx5000-ubu2004"]
    end

    G --> G1 & G2
```

Sources: [.jenkins/Jenkinsfile:1-33](), [.jenkins/Jenkinsfile:95-110]()

### Legacy Packaging Pipeline
The legacy `Jenkinsfile` in the root directory manages the creation of Docker-based build environments and the generation of system packages (DEB/RPM). It leverages Dockerfiles like `dockerfile-build-ubuntu-16.04` to ensure a consistent environment [Jenkinsfile:128-144]().

## Build and Test Execution

The CI system automates the configuration of HIP using CMake, targeting either the AMD or NVIDIA platform based on the node label.

| Platform | CMake Flag | Build Tool | Test Runner |
| :--- | :--- | :--- | :--- |
| **AMD** | `-DHIP_PLATFORM=amd` | `make` | `ctest` |
| **NVIDIA** | `-DHIP_PLATFORM=nvidia` | `make` | `ctest` |

In the modern pipeline, the build is performed within the `clr` (Compute Language Runtime) directory, which integrates the HIP common headers with the platform-specific backend via `-DCLR_BUILD_HIP=ON` [.jenkins/Jenkinsfile:37-51]().

### Testing Strategy
Tests are categorized and executed via `ctest`. Certain flaky or resource-intensive tests are excluded from automated runs to maintain pipeline stability:
- **Excluded AMD Tests**: `hipMultiThreadDevice-pyramid`, `hipMemoryAllocateCoherentDriver` [Jenkinsfile:184]().
- **Excluded NVIDIA Tests**: `Unit_hipMemcpyHtoD_Positive_Synchronization_Behavior`, `Unit_hipMemcpy_Positive_Synchronization_Behavior`, `Unit_hipFreeNegativeHost` [.jenkins/Jenkinsfile:86]().

Sources: [Jenkinsfile:184](), [.jenkins/Jenkinsfile:84-87]()

## Docker Infrastructure

Docker is used to encapsulate the entire ROCm/HIP software stack for both building and deployment.

- **Build Image**: `dockerfile-build-ubuntu-16.04` creates a user `jenkins` with a specific `user_uid` and provides password-less sudo privileges to execute build stages [docker/dockerfile-build-ubuntu-16.04:11-18]().
- **Deployment Image**: `dockerfile-hip-ubuntu-16.04` installs the generated `.deb` packages, including `hip-devel`, `hip-runtime-amd`, `hip-doc`, and `hip-samples` into a clean base image [docker/dockerfile-hip-ubuntu-16.04:15-20]().

For details, see [CI/CD Pipelines](#7.2).

Sources: [docker/dockerfile-build-ubuntu-16.04](), [docker/dockerfile-hip-ubuntu-16.04]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.jenkins/Jenkinsfile](.jenkins/Jenkinsfile)
- [Jenkinsfile](Jenkinsfile)
- [docker/dockerfile-build-ubuntu-16.04](docker/dockerfile-build-ubuntu-16.04)
- [docker/dockerfile-hip-ubuntu-16.04](docker/dockerfile-hip-ubuntu-16.04)
- [install.sh](install.sh)

</details>



## Purpose and Scope

This document describes the HIP testing infrastructure, including the continuous integration pipelines, test execution framework, and Docker-based build environments. The testing infrastructure ensures HIP functionality across both AMD ROCm and NVIDIA CUDA platforms through automated builds and test execution.

The HIP project uses two distinct Jenkins pipelines to manage validation: a legacy pipeline focused on package generation and Docker image creation, and a modern pipeline focused on comprehensive cross-repository integration testing.

---

## Testing Architecture Overview

The HIP repository employs two Jenkins pipelines with different responsibilities:

```mermaid
graph TB
    subgraph "Source Code"
        HIP_REPO["hip repository<br/>github.com/ROCm/hip"]
        HIP_TESTS["hip-tests repository<br/>ROCm-Developer-Tools/hip-tests"]
        CLR_REPO["clr repository<br/>ROCm-Developer-Tools/clr"]
        HIPCC_REPO["hipcc repository<br/>ROCm-Developer-Tools/hipcc"]
    end
    
    subgraph "Legacy Pipeline (Jenkinsfile)"
        LEGACY_CLONE["checkout_and_version()<br/>Clone hip source"]
        LEGACY_BUILD_IMG["docker_build_image()<br/>Create build environment"]
        LEGACY_BUILD["docker_build_inside_image()<br/>cmake + make + ctest"]
        LEGACY_PKG["Packaging Stage<br/>make package"]
        LEGACY_DOCKER["docker_upload_artifactory()<br/>Push install images"]
    end
    
    subgraph "Modern Pipeline (.jenkins/Jenkinsfile)"
        MODERN_SYNC["SYNC Stage<br/>Clone hip, hip-tests, clr, hipcc"]
        MODERN_BUILD_HIP["BUILD HIP Stage<br/>Build from clr repository"]
        MODERN_BUILD_TESTS["BUILD HIP TESTS Stage<br/>make build_tests"]
        MODERN_TEST["TEST Stage<br/>ctest execution"]
    end
    
    subgraph "Test Execution"
        CTEST["ctest<br/>Test runner"]
        JUNIT["JUnit XML reports<br/>hiptest_output_catch_*.xml"]
        TIMEOUT["1 hour timeout<br/>Prevent hangs"]
    end
    
    subgraph "Build Targets"
        AMD_33["rocm-3.3.x Build<br/>Ubuntu 16.04"]
        AMD_HEAD["rocm-head Build<br/>Ubuntu 16.04"]
        CUDA_10["cuda-10.x Build<br/>Ubuntu 16.04"]
        AMD_GFX908["AMD gfx908<br/>Ubuntu 20.04"]
        NVIDIA_RTX["NVIDIA RTX 5000<br/>Ubuntu 20.04"]
    end
    
    HIP_REPO --> LEGACY_CLONE
    HIP_REPO --> MODERN_SYNC
    HIP_TESTS --> MODERN_SYNC
    CLR_REPO --> MODERN_SYNC
    HIPCC_REPO --> MODERN_SYNC
    
    LEGACY_CLONE --> LEGACY_BUILD_IMG
    LEGACY_BUILD_IMG --> LEGACY_BUILD
    LEGACY_BUILD --> CTEST
    LEGACY_BUILD --> LEGACY_PKG
    LEGACY_PKG --> LEGACY_DOCKER
    
    MODERN_SYNC --> MODERN_BUILD_HIP
    MODERN_BUILD_HIP --> MODERN_BUILD_TESTS
    MODERN_BUILD_TESTS --> MODERN_TEST
    MODERN_TEST --> CTEST
    
    CTEST --> JUNIT
    CTEST --> TIMEOUT
    
    LEGACY_BUILD --> AMD_33
    LEGACY_BUILD --> AMD_HEAD
    LEGACY_BUILD --> CUDA_10
    
    MODERN_TEST --> AMD_GFX908
    MODERN_TEST --> NVIDIA_RTX
```

**Sources:** [Jenkinsfile:1-443](), [.jenkins/Jenkinsfile:1-111]()

---

## Legacy Jenkins Pipeline

The legacy pipeline defined in `Jenkinsfile` focuses on building distributable packages and Docker images for multiple ROCm and CUDA versions. It runs parallel builds using Docker containers to ensure consistent build environments.

### Parallel Build Configuration

The pipeline executes three builds in parallel using Jenkins node labels:

| Build Target | Node Label | Base Image | Device Access |
|--------------|------------|------------|---------------|
| rocm-3.3.x | `hip-rocm` | `ci_test_nodes/rocm-3.3.x/ubuntu-16.04:latest` | `/dev/kfd`, `/dev/dri` |
| rocm-head | `hip-rocm` | `ci_test_nodes/rocm-head/ubuntu-16.04:latest` | `/dev/kfd`, `/dev/dri` |
| cuda-10.x | `hip-cuda` | `ci_test_nodes/cuda-10.x/ubuntu-16.04:latest` | `--gpus all` |

**Sources:** [Jenkinsfile:317-442]()

### Build Pipeline Stages

The build logic is encapsulated in `docker_build_inside_image`, which handles CMake configuration, compilation, and testing within the container. [Jenkinsfile:154-229]()

```mermaid
sequenceDiagram
    participant Jenkins
    participant Docker
    participant BuildEnv["Build Environment<br/>(dockerfile-build-ubuntu-16.04)"]
    participant CMake
    participant CTest
    participant Packaging
    participant Artifactory
    
    Jenkins->>Jenkins: "checkout_and_version()<br/>Clone hip source"
    Jenkins->>Docker: "docker_build_image()<br/>Build environment image"
    Docker->>BuildEnv: "Create from base image<br/>Add jenkins user"
    
    BuildEnv->>CMake: "cmake -DCMAKE_BUILD_TYPE=Release<br/>-DCMAKE_INSTALL_PREFIX=staging"
    CMake->>CMake: "Generate build files"
    
    BuildEnv->>BuildEnv: "make -j$(nproc)<br/>Compile HIP"
    BuildEnv->>BuildEnv: "make install -j$(nproc)<br/>Install to staging"
    
    BuildEnv->>BuildEnv: "make build_tests -i -j$(nproc)<br/>Build test suite"
    
    BuildEnv->>CTest: "ctest --output-on-failure<br/>-E excluded_tests"
    CTest->>CTest: "Execute tests (1 hour timeout)"
    CTest-->>Jenkins: "Test results"
    
    alt ROCm builds only
        BuildEnv->>Packaging: "make package<br/>Create .deb and .rpm"
        Packaging->>Jenkins: "Archive artifacts"
        
        Jenkins->>Docker: "docker_upload_artifactory()<br/>Build install image"
        Docker->>Artifactory: "Push hip-${ver}-ubuntu-16.04"
    end
```

**Sources:** [Jenkinsfile:168-229](), [Jenkinsfile:234-278]()

### Docker Build Environment

The legacy pipeline creates two types of Docker images:

**Build Image (`dockerfile-build-ubuntu-16.04`):**
- Creates a build environment with development tools.
- Adds a `jenkins` user with the host's UID for permission compatibility. [docker/dockerfile-build-ubuntu-16.04:16-18]()
- Grants password-less sudo privileges. [docker/dockerfile-build-ubuntu-16.04:18-18]()

**Install Image (`docker/dockerfile-hip-ubuntu-16.04`):**
- Based on a clean OS image. [docker/dockerfile-hip-ubuntu-16.04:8-8]()
- Installs built HIP packages (`.deb` files). [docker/dockerfile-hip-ubuntu-16.04:15-21]()
- Packages installed: `hip-devel-*.deb`, `hip-runtime-amd-*.deb`, `hip-doc-*.deb`, `hip-samples-*`. [docker/dockerfile-hip-ubuntu-16.04:17-20]()

**Sources:** [docker/dockerfile-build-ubuntu-16.04:1-19](), [docker/dockerfile-hip-ubuntu-16.04:1-23]()

### Test Execution in Legacy Pipeline

The legacy pipeline executes tests within the Docker build environment using `ctest`. [Jenkinsfile:184-184]()

```bash
cd ${build_dir_rel}
make install -j$(nproc)
make build_tests -i -j$(nproc)
ctest --output-on-failure -E "(hipMultiThreadDevice-pyramid|hipMemoryAllocateCoherentDriver)"
```

**Test Exclusions:**
- `hipMultiThreadDevice-pyramid` - Excluded due to flakiness. [Jenkinsfile:174-174]()
- `hipMemoryAllocateCoherentDriver` - Excluded due to flakiness. [Jenkinsfile:174-174]()

**Timeout:** 1 hour maximum to prevent hangs. [Jenkinsfile:175-175]()

**Sources:** [Jenkinsfile:175-185]()

---

## Modern Jenkins Pipeline

The modern pipeline in `.jenkins/Jenkinsfile` focuses on comprehensive testing using an external test repository (`hip-tests`). It supports parallel execution on both AMD and NVIDIA hardware.

### Repository Synchronization (SYNC Stage)

The SYNC stage clones four repositories into the workspace:

| Repository | Variable | Source URL |
|------------|----------|------------|
| hip | `HIP_DIR` | (Local SCM) |
| hip-tests | `HIP_TESTS_DIR` | `https://github.com/ROCm-Developer-Tools/hip-tests` |
| clr | `CLR_DIR` | `https://github.com/ROCm-Developer-Tools/clr` |
| hipcc | `HIPCC_DIR` | `https://github.com/ROCm-Developer-Tools/hipcc` |

**Sources:** [.jenkins/Jenkinsfile:5-33]()

### HIP Build Process (BUILD HIP Stage)

The build process is performed within the `clr` repository workspace. [/.jenkins/Jenkinsfile:37-37]()

**AMD Backend:**
```cmake
cmake -DCLR_BUILD_HIP=ON \
      -DHIP_PATH=$PWD/install \
      -DHIPCC_BIN_DIR=$HIPCC_DIR/bin \
      -DHIP_COMMON_DIR=$HIP_DIR \
      -DCMAKE_PREFIX_PATH="/opt/rocm/" \
      -DCMAKE_INSTALL_PREFIX=$PWD/install ..
```
**Sources:** [.jenkins/Jenkinsfile:45-45]()

**NVIDIA Backend:**
```cmake
cmake -DCLR_BUILD_HIP=ON \
      -DHIP_PLATFORM=nvidia \
      -DHIPCC_BIN_DIR=$HIPCC_DIR/bin \
      -DHIP_COMMON_DIR=$HIP_DIR \
      -DCMAKE_INSTALL_PREFIX=$PWD/install ..
```
**Sources:** [.jenkins/Jenkinsfile:47-47]()

### Test Build and Execution (BUILD HIP TESTS Stage)

Tests are built from the `hip-tests/catch` directory. [/.jenkins/Jenkinsfile:67-70]()

**AMD Test Execution:**
```bash
ctest --overwrite BuildDirectory=. --output-junit hiptest_output_catch_amd.xml
```
**Sources:** [.jenkins/Jenkinsfile:84-84]()

**NVIDIA Test Execution (with exclusions):**
```bash
ctest --overwrite BuildDirectory=. --output-junit hiptest_output_catch_nvidia.xml -E 'Unit_hipMemcpyHtoD_Positive_Synchronization_Behavior|Unit_hipMemcpy_Positive_Synchronization_Behavior|Unit_hipFreeNegativeHost'
```
**Sources:** [.jenkins/Jenkinsfile:86-86]()

---

## Docker Infrastructure for Testing

The legacy pipeline uses Docker for reproducible builds.

### Build Image Creation

The function `docker_build_image` creates the environment. [Jenkinsfile:126-149]()

```groovy
def docker_build_image( String platform, String org, String optional_build_parm, String source_hip_rel, String from_image )
{
  // ... logic to run docker build with --build-arg user_uid ...
}
```

### Image Cleanup

To manage disk space, `docker_clean_images` identifies and removes images based on organization and name. [Jenkinsfile:68-91]()

```groovy
def docker_clean_images( String org, String image_name )
{
  // Deleting images can fail if other projects are dependent on it.
  // sh "docker images | grep \"${org}/${image_name}\" | awk '{print \$1 \":\" \$2}' | xargs docker rmi"
}
```

**Sources:** [Jenkinsfile:68-91](), [Jenkinsfile:126-149]()

---

## Test Execution Framework

Both pipelines use `ctest` as the test runner. The `ctest` command is provided by CMake and executes tests built by the `make build_tests` target.

### CTest Configuration Summary

| Feature | Implementation | Source |
|---------|----------------|--------|
| **Test Discovery** | Built via `make build_tests` | [Jenkinsfile:183]() |
| **Output** | `--output-on-failure` or `--output-junit` | [.jenkins/Jenkinsfile:84]() |
| **Framework** | Catch2 (indicated by `../catch` directory) | [.jenkins/Jenkinsfile:67]() |
| **Timeout** | 1 Hour | [.jenkins/Jenkinsfile:77]() |

**Sources:** [Jenkinsfile:183-184](), [.jenkins/Jenkinsfile:67-91]()

---

# Page: CI/CD Pipelines

# CI/CD Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.azuredevops/rocm-ci.yml](.azuredevops/rocm-ci.yml)
- [.github/palamida.yml](.github/palamida.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/scripts/validate_pr_description.py](.github/scripts/validate_pr_description.py)
- [.jenkins/Jenkinsfile](.jenkins/Jenkinsfile)
- [Jenkinsfile](Jenkinsfile)
- [docker/dockerfile-build-ubuntu-16.04](docker/dockerfile-build-ubuntu-16.04)
- [docker/dockerfile-hip-ubuntu-16.04](docker/dockerfile-hip-ubuntu-16.04)
- [install.sh](install.sh)

</details>



## Purpose and Scope

This document describes the continuous integration and continuous deployment (CI/CD) infrastructure for the HIP repository. The HIP project maintains two distinct Jenkins pipelines: a legacy Docker-based pipeline for building distributable packages and Docker images, and a modern pipeline focused on backend testing. Additionally, GitHub Actions workflows provide PR validation, including title checks, commit message verification, and code formatting.

For information about the test suite executed by these pipelines, see [Testing Infrastructure](#7.1). For information about packaging and installation, see [Package Targets and Installation](#8.3).

## Overview

The CI/CD infrastructure consists of multiple systems serving different purposes:

| System | File | Primary Purpose | Node Labels / Runners |
|----------|------|-----------------|-------------|
| **Legacy Jenkins** | `Jenkinsfile` | Package building, Docker image creation | `hip-rocm`, `hip-cuda` |
| **Modern Jenkins** | `.jenkins/Jenkinsfile` | Backend testing, integration with CLR | `hip-amd-gfx908-ubu2004`, `hip-nvidia-rtx5000-ubu2004` |
| **GitHub Actions** | `.github/workflows/*` | PR Validation (Titles, Formats, Keywords) | `ubuntu-latest`, `AMD-ROCm-Internal-dev1` |
| **Azure DevOps** | `.azuredevops/rocm-ci.yml` | Triggering ROCm-wide CI templates | N/A |

**Sources:** [Jenkinsfile:1-442](), [.jenkins/Jenkinsfile:1-111](), [.azuredevops/rocm-ci.yml:1-76]()

## GitHub Actions Workflows

GitHub Actions are used primarily for front-end PR validation and ensuring repository standards are met before code reaches the Jenkins pipelines.

### PR Validation Flow
```mermaid
graph TD
    PR_EVENT["Pull Request Event"] --> DESC["Validate PR Description<br/>(Python script)"]
    PR_EVENT --> OTHER["Other Validations<br/>(Titles, Formats, Keywords)"]
    
    DESC --> PY_SCRIPT[".github/scripts/validate_pr_description.py"]
    PY_SCRIPT --> IS_CHECKBOX["is_checkbox()"]
    PY_SCRIPT --> IS_CHECKED["is_checked()"]
    PY_SCRIPT --> VALIDATE_SEC["validate_section()"]
    
    subgraph "External Trigger"
        PR_EVENT --> AZURE[".azuredevops/rocm-ci.yml"]
        AZURE --> TEMPLATE["ROCm/ROCm/HIP.yml"]
    end
```

### Key Validation Logic
- **PR Description Validation**: Uses a Python script to ensure the PR template `pull_request_template.md` is filled out correctly. The script `validate_pr_description.py` checks for empty sections or unselected checkboxes in sections like "What type of PR is this?" or "Additional Checks". [ .github/scripts/validate_pr_description.py:5-30](), [ .github/pull_request_template.md:1-37]()
- **Section Parsing**: The validation script splits the description by headers (`##`) and verifies that each section contains either checked items or non-empty text. [ .github/scripts/validate_pr_description.py:44-65]()

**Sources:** [.github/scripts/validate_pr_description.py:1-77](), [.github/pull_request_template.md:1-37]()

## Legacy Jenkins Pipeline Architecture

The legacy pipeline in `Jenkinsfile` is responsible for building distributable packages (`.deb` and `.rpm`) and creating Docker images for distribution. It uses a Docker-based build environment and runs parallel builds for multiple platform configurations.

### Pipeline Stages and Flow

```mermaid
graph TB
    subgraph "Parallel Execution Branches"
        ROCM33["rocm-3.3.x Branch<br/>node: hip-rocm"]
        ROCMHEAD["rocm-head Branch<br/>node: hip-rocm"]
        CUDA10["cuda-10.x Branch<br/>node: hip-cuda"]
    end
    
    subgraph "Stage: Clone"
        CHECKOUT["checkout_and_version()<br/>Clone hip repository"]
    end
    
    subgraph "Stage: Build Image"
        BUILD_IMG["docker_build_image()<br/>Build dockerfile-build-ubuntu-16.04"]
        FROM_IMG["Base: ci_test_nodes/{platform}/ubuntu-16.04"]
    end
    
    subgraph "Stage: Make Release"
        CMAKE_BUILD["docker_build_inside_image()<br/>cmake + make -j$(nproc)"]
    end
    
    subgraph "Stage: Unit Testing"
        CTEST["ctest --output-on-failure<br/>Exclude flaky tests"]
        TIMEOUT["timeout: 1 HOURS"]
    end
    
    subgraph "Stage: Packaging (ROCm only)"
        MAKE_PKG["make package<br/>Generate .deb and .rpm"]
        ARCHIVE["archiveArtifacts<br/>Upload to Jenkins"]
    end
    
    ROCM33 --> CHECKOUT
    ROCMHEAD --> CHECKOUT
    CUDA10 --> CHECKOUT
    
    CHECKOUT --> FROM_IMG
    FROM_IMG --> BUILD_IMG
    BUILD_IMG --> CMAKE_BUILD
    CMAKE_BUILD --> TIMEOUT
    TIMEOUT --> CTEST
    CTEST --> MAKE_PKG
    MAKE_PKG --> ARCHIVE
```

**Sources:** [Jenkinsfile:104-230]()

### Key Helper Functions

| Function | Purpose | Line Reference |
|----------|---------|----------------|
| `docker_build_image_name()` | Return "build-ubuntu-16.04" | [Jenkinsfile:47-50]() |
| `checkout_and_version()` | Clone HIP repository using GitSCM | [Jenkinsfile:99-120]() |
| `docker_build_image()` | Build Docker image from Dockerfile with `user_uid` | [Jenkinsfile:126-149]() |
| `docker_build_inside_image()` | Execute cmake, make, ctest inside container | [Jenkinsfile:154-229]() |
| `docker_clean_images()` | Best effort cleanup of Docker images by org/name | [Jenkinsfile:68-91]() |

**Sources:** [Jenkinsfile:47-154]()

## Modern Jenkins Pipeline Architecture

The modern pipeline in `.jenkins/Jenkinsfile` focuses on testing HIP functionality across AMD and NVIDIA backends. It synchronizes multiple repositories (HIP, hip-tests, CLR, hipcc) and builds HIP from source through the CLR (Common Language Runtime) layer.

### The hipBuildTest Function

The core logic is encapsulated in the `hipBuildTest(String backendLabel)` function, which executes sequential stages:

```mermaid
graph TB
    subgraph "Stage: SYNC"
        SYNC_HIP["Clone hip<br/>env.HIP_DIR"]
        SYNC_TESTS["Clone hip-tests<br/>env.HIP_TESTS_DIR"]
        SYNC_CLR["Clone clr<br/>env.CLR_DIR"]
        SYNC_HIPCC["Clone hipcc<br/>env.HIPCC_DIR"]
    end
    
    subgraph "Stage: BUILD HIP (CLR)"
        BUILD_CLR_DIR["dir: ${WORKSPACE}/clr"]
        BUILD_CMAKE["cmake -DCLR_BUILD_HIP=ON<br/>-DHIP_COMMON_DIR=$HIP_DIR"]
        BUILD_PLATFORM{"Check backendLabel<br/>contains 'amd'?"}
        BUILD_AMD["AMD: -DCMAKE_PREFIX_PATH=/opt/rocm/"]
        BUILD_NVIDIA["NVIDIA: -DHIP_PLATFORM=nvidia"]
    end
    
    subgraph "Stage: TEST"
        TEST_DIR["dir: ${WORKSPACE}/hip-tests"]
        TEST_CTEST["ctest --output-junit"]
        TEST_EXCLUDE["NVIDIA: Exclude flaky tests:<br/>Unit_hipMemcpyHtoD_Positive_Synchronization_Behavior"]
    end
    
    SYNC_HIP --> SYNC_TESTS
    SYNC_TESTS --> SYNC_CLR
    SYNC_CLR --> SYNC_HIPCC
    SYNC_HIPCC --> BUILD_CLR_DIR
    BUILD_CLR_DIR --> BUILD_PLATFORM
    BUILD_PLATFORM --> BUILD_AMD
    BUILD_PLATFORM --> BUILD_NVIDIA
    BUILD_AMD --> BUILD_CMAKE
    BUILD_NVIDIA --> BUILD_CMAKE
    BUILD_CMAKE --> TEST_DIR
    TEST_DIR --> TEST_CTEST
```

**Sources:** [.jenkins/Jenkinsfile:1-93]()

### Repository Synchronization
The pipeline clones four key components into the workspace to ensure full system integration:
1. **hip**: The current repository under test. [ .jenkins/Jenkinsfile:6-9]()
2. **hip-tests**: The test suite repository. [ .jenkins/Jenkinsfile:12-16]()
3. **clr**: The Compute Language Runtime repository. [ .jenkins/Jenkinsfile:19-24]()
4. **hipcc**: The compiler driver repository. [ .jenkins/Jenkinsfile:27-32]()

### Backend Build Configuration
The build stage determines the platform based on the Jenkins node label. If the label contains `amd`, it configures CMake for the ROCm backend; otherwise, it defaults to the NVIDIA backend.

- **AMD**: Uses `-DCMAKE_PREFIX_PATH="/opt/rocm/"`. [ .jenkins/Jenkinsfile:44-45]()
- **NVIDIA**: Uses `-DHIP_PLATFORM=nvidia`. [ .jenkins/Jenkinsfile:47]()

Both configurations set `CLR_BUILD_HIP=ON` and point to the synchronized `HIP_COMMON_DIR`. [ .jenkins/Jenkinsfile:45-47]()

## Docker Infrastructure

The Jenkins pipelines rely on Docker for build isolation.

### Build Image: dockerfile-build-ubuntu-16.04
This image provides the build environment. It creates a `jenkins` user with a specific `user_uid` passed as a build argument to match the host's permissions, ensuring the pipeline can write to the workspace and execute `sudo` commands.
**Sources:** [docker/dockerfile-build-ubuntu-16.04:11-18]()

### Install Image: dockerfile-hip-ubuntu-16.04
This image is used to create a distributable runtime environment. It copies the generated `.deb` packages (devel, runtime, doc, samples) and installs them into a clean base image.
**Sources:** [docker/dockerfile-hip-ubuntu-16.04:12-23]()

## Azure DevOps Integration
The repository includes an Azure DevOps configuration (`.azuredevops/rocm-ci.yml`) which triggers builds on the `amd-staging` and `amd-mainline` branches. It primarily serves as a caller for shared ROCm CI templates located in the `ROCm/ROCm` pipelines repository. The trigger excludes documentation and CI configuration files to avoid unnecessary builds.

**Sources:** [.azuredevops/rocm-ci.yml:37-76]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.readthedocs.yaml](.readthedocs.yaml)
- [README-doc.md](README-doc.md)
- [docs/.gitignore](docs/.gitignore)
- [docs/conf.py](docs/conf.py)
- [docs/data/what_is_hip/hip.drawio](docs/data/what_is_hip/hip.drawio)
- [docs/data/what_is_hip/hip.svg](docs/data/what_is_hip/hip.svg)
- [docs/doxygen-input/doxy.cfg](docs/doxygen-input/doxy.cfg)
- [docs/doxygen-input/mainpage.txt](docs/doxygen-input/mainpage.txt)
- [docs/doxygen-input/sync.txt](docs/doxygen-input/sync.txt)
- [docs/doxygen/Doxyfile](docs/doxygen/Doxyfile)
- [docs/environment.yml](docs/environment.yml)
- [docs/license.md](docs/license.md)
- [docs/sphinx/requirements.in](docs/sphinx/requirements.in)
- [docs/sphinx/requirements.txt](docs/sphinx/requirements.txt)
- [docs/sphinx/static/css/rocm_custom.css](docs/sphinx/static/css/rocm_custom.css)

</details>



## Purpose and Scope

The HIP documentation system generates comprehensive user-facing documentation from multiple sources including reStructuredText (`.rst`), Markdown (`.md`), and C/C++ source code comments. The system combines **Sphinx** as the primary documentation generator with **Doxygen** for extracting API reference documentation from source code, producing a unified documentation website hosted on Read the Docs.

This page covers the documentation build infrastructure, configuration files, and toolchain.

## Documentation Architecture

The documentation system consists of multiple interconnected components that process various input formats and produce HTML output.

Title: Documentation Data Flow
```mermaid
graph TB
    subgraph "Source_Documents"
        RST["reStructuredText Files"]
        MD["Markdown Files"]
        CPP["C++ Headers<br/>include/hip/*.h"]
        TXT["Text Docs<br/>docs/doxygen-input/*.txt"]
    end
    
    subgraph "Configuration_Files"
        CONF["docs/conf.py"]
        DOXY_CFG["docs/doxygen-input/doxy.cfg"]
        DOXYFILE["docs/doxygen/Doxyfile"]
        RTD_YAML[".readthedocs.yaml"]
    end
    
    subgraph "Build_Tools"
        SPHINX["Sphinx 8.0.2"]
        DOXYGEN["Doxygen"]
        ROCM_DOCS["rocm-docs-core 1.33.1"]
    end
    
    subgraph "Intermediate_Outputs"
        XML["docs/doxygen/xml/"]
    end
    
    subgraph "Final_Output"
        HTML["HTML Documentation<br/>Read the Docs"]
    end
    
    RST --> SPHINX
    MD --> SPHINX
    TXT --> DOXYGEN
    
    CPP --> DOXYGEN
    DOXYFILE --> DOXYGEN
    DOXY_CFG --> DOXYGEN
    DOXYGEN --> XML
    
    CONF --> SPHINX
    XML --> SPHINX
    
    ROCM_DOCS --> SPHINX
    
    SPHINX --> HTML
    
    RTD_YAML -.configures.-> SPHINX
```
Sources: [docs/conf.py:1-65](), [docs/doxygen/Doxyfile:1-61](), [docs/doxygen-input/doxy.cfg:1-61](), [.readthedocs.yaml:1-28]()

## Sphinx Documentation System

### Configuration

The primary Sphinx configuration is defined in `docs/conf.py`. This file orchestrates the entire documentation build by initializing the `ROCmDocs` framework [docs/conf.py:34-37]().

| Configuration Aspect | Implementation | Location |
|---------------------|----------------|----------|
| **Project Metadata** | Version from `VERSION` file, project name, author | [docs/conf.py:15-31]() |
| **ROCm Docs Core** | Initializes `ROCmDocs`, runs Doxygen, enables API reference | [docs/conf.py:34-37]() |
| **Table of Contents** | External TOC file `_toc.yml` | [docs/conf.py:32]() |
| **Extensions** | `sphinxcontrib.doxylink`, `custom_directive` | [docs/conf.py:47-48]() |
| **C++ Parsing** | Custom attributes like `__global__`, `__device__`, `__host__` | [docs/conf.py:49-50]() |

The configuration dynamically reads version information from the repository root `VERSION` file to ensure documentation matches the current release [docs/conf.py:15-23]().

Sources: [docs/conf.py:15-50]()

### Sphinx Extensions

The system uses several extensions to bridge different documentation formats and styles.

Title: Documentation System Code Entities
```mermaid
graph LR
    subgraph "Python_Space"
        CONF_PY["docs/conf.py"]
        ROCM_CORE["ROCmDocs Class"]
    end

    subgraph "Sphinx_Extensions"
        BREATHE["breathe"]
        DOXYLINK["sphinxcontrib.doxylink"]
        MYST["myst-parser"]
        CUSTOM["custom_directive"]
    end

    subgraph "Build_Dependencies"
        REQ_IN["docs/sphinx/requirements.in"]
        REQ_TXT["docs/sphinx/requirements.txt"]
    end

    CONF_PY -- "initializes" --> ROCM_CORE
    ROCM_CORE -- "uses" --> BREATHE
    CONF_PY -- "appends" --> DOXYLINK
    CONF_PY -- "appends" --> CUSTOM
    REQ_IN -- "generates" --> REQ_TXT
    REQ_TXT -- "installs" --> Sphinx_Extensions
```
Sources: [docs/conf.py:34-48](), [docs/sphinx/requirements.in:1-3](), [docs/sphinx/requirements.txt:24-256]()

## Doxygen API Reference

### Doxygen Configuration

HIP uses two primary Doxygen configurations: `docs/doxygen/Doxyfile` and `docs/doxygen-input/doxy.cfg`. These files instruct Doxygen on how to parse the C++ source code.

| Configuration | `docs/doxygen/Doxyfile` | `docs/doxygen-input/doxy.cfg` |
|--------------|-------------------------|------------------------------|
| **PROJECT_NAME** | "HIP Runtime API Reference" [docs/doxygen/Doxyfile:35]() | "HIP: Heterogenous-computing Interface for Portability" [docs/doxygen-input/doxy.cfg:35]() |
| **OUTPUT_DIRECTORY** | `.` [docs/doxygen/Doxyfile:61]() | `RuntimeAPI` [docs/doxygen-input/doxy.cfg:61]() |
| **XML Output** | Configured for Sphinx/Breathe integration | Standard documentation output |

The Doxygen system also processes high-level documentation pages written in specialized text files:
- `docs/doxygen-input/mainpage.txt`: Defines the main landing page for the Doxygen-generated reference [docs/doxygen-input/mainpage.txt:1-19]().
- `docs/doxygen-input/sync.txt`: Provides detailed explanations of HIP's synchronization behavior, including host-synchronous vs. asynchronous commands.

Sources: [docs/doxygen/Doxyfile:35-61](), [docs/doxygen-input/doxy.cfg:35-61](), [docs/doxygen-input/mainpage.txt:1-19]()

### Sphinx-Doxygen Integration

The integration is handled by the `ROCmDocs` class in `docs/conf.py`. It executes Doxygen and points Sphinx to the resulting XML data [docs/conf.py:35]().

```python
# docs/conf.py
docs_core = ROCmDocs(left_nav_title)
docs_core.run_doxygen(doxygen_root="doxygen", doxygen_path="doxygen/xml")
docs_core.enable_api_reference()
docs_core.setup()
```
This enables the use of Breathe directives to pull specific API documentation directly into Sphinx pages.

Sources: [docs/conf.py:34-37]()

## Read the Docs Integration

The `.readthedocs.yaml` file defines the environment for the automated build system [.readthedocs.yaml:1-28]().

- **OS**: Ubuntu 22.04 [.readthedocs.yaml:19]()
- **Tools**: Uses `mambaforge-22.9` for Python and Doxygen management to ensure version compatibility (Doxygen >= 1.9.8) [.readthedocs.yaml:16-21]().
- **Post Checkout**: Performs a sparse checkout of `projects/clr/hipamd/include` to obtain necessary headers [.readthedocs.yaml:23-24]().
- **Packages**: Installs `gfortran` for pre-processing and `graphviz` for generating Doxygen diagrams [.readthedocs.yaml:26-27]().
- **Requirements**: Points to `docs/sphinx/requirements.txt` for the Python environment [.readthedocs.yaml:13]().

Sources: [.readthedocs.yaml:1-28]()

## Dependencies and Requirements

The documentation build requires a large stack of Python packages, primarily driven by `rocm-docs-core` and `sphinxcontrib.doxylink` [docs/sphinx/requirements.in:1-2]().

| Category | Key Packages |
|----------|--------------|
| **Core** | `sphinx`, `rocm-docs-core`, `breathe` |
| **Themes** | `pydata-sphinx-theme`, `sphinx-book-theme` |
| **Parsers** | `myst-parser`, `myst-nb`, `lxml` |
| **Utilities** | `sphinx-copybutton`, `sphinx-design`, `sphinx-external-toc` |

Sources: [docs/sphinx/requirements.txt:1-307](), [docs/sphinx/requirements.in:1-3]()

---

# Page: Utilities, Porting, and Packaging

# Utilities, Porting, and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/faq.rst](docs/faq.rst)
- [docs/how-to/hip_porting_guide.rst](docs/how-to/hip_porting_guide.rst)
- [docs/install/install.rst](docs/install/install.rst)
- [docs/tutorial/saxpy.rst](docs/tutorial/saxpy.rst)
- [include/hip/hip_profile.h](include/hip/hip_profile.h)

</details>



## Purpose and Scope

This document provides a high-level overview of the HIP utility programs, the CUDA-to-HIP porting ecosystem, and the packaging infrastructure. HIP includes a suite of diagnostic tools for device characterization, specialized tools for automated code translation, and a robust CMake-based packaging system that integrates with the broader ROCm ecosystem.

For detailed technical information on each sub-topic, refer to the following child pages:
- [Profiling and Diagnostics Tools](#8.1) — Detailed documentation on `hipInfo`, `hipBusBandwidth`, and runtime logging.
- [Porting CUDA Code to HIP](#8.2) — Guidance on using `HIPIFY` tools and mapping CUDA APIs to HIP.
- [Package Targets and Installation](#8.3) — Technical details on CMake exported targets and system installation layouts.

---

## Profiling and Diagnostics Tools

HIP provides several command-line utilities and runtime mechanisms for device diagnostics, performance measurement, and debugging. These tools allow developers to verify their installation and characterize GPU performance.

| Tool / Mechanism | Function | Key File / Symbol |
|------------------|----------|-------------------|
| `hipInfo` | Queries and displays GPU device properties | `hipGetDeviceProperties` |
| `hipBusBandwidth`| Measures H2D, D2H, and D2D memory bandwidth | `hipMemcpy` |
| `hipconfig` | Queries HIP version and configuration | `hipconfig` |
| `AMD_LOG_LEVEL` | Environment variable for runtime logging | N/A |
| `hip_profile.h` | Macros for application-level profiling markers | `HIP_SCOPED_MARKER` |

The `hip_profile.h` header provides empty marker definitions like `HIP_SCOPED_MARKER`, `HIP_BEGIN_MARKER`, and `HIP_END_MARKER` which are intended for integration with profiling tools [include/hip/hip_profile.h:10-12](). For basic installation verification, the `hipconfig --full` command is the recommended starting point [docs/install/install.rst:101-103]().

For details, see [Profiling and Diagnostics Tools](#8.1).

**Sources:** [include/hip/hip_profile.h:7-15](), [docs/install/install.rst:96-103]()

---

## Porting CUDA Code to HIP

Porting existing CUDA codebases to HIP is a primary use case for the HIP API. Because the HIP runtime API closely mirrors the CUDA runtime and driver APIs, much of the porting process can be automated [docs/how-to/hip_porting_guide.rst:39-43]().

### The HIPIFY Workflow
The HIPIFY ecosystem consists of two primary tools:
1. **hipify-clang**: A Clang-based tool that performs sophisticated translation using an Abstract Syntax Tree (AST). It requires a valid CUDA installation and correct source syntax [docs/how-to/hip_porting_guide.rst:65-68]().
2. **hipify-perl**: A regex-based pattern matching tool that is easier to set up and can handle syntactically incorrect code, but is less powerful than the Clang version [docs/how-to/hip_porting_guide.rst:70-74]().

### API Mapping Examples
HIP unifies many CUDA driver and runtime concepts. For example, `cuEventCreate` (driver) and `cudaEventCreate` (runtime) both map to `hipEventCreate` [docs/how-to/hip_porting_guide.rst:57-61]().

**CUDA to HIP Entity Mapping**
```mermaid
graph LR
    subgraph "CUDA Space"
        cuEvent["cuEventCreate (Driver)"]
        cudaEvent["cudaEventCreate (Runtime)"]
        cuMemcpy["cuMemcpyHtoD"]
    end

    subgraph "HIP Translation Logic"
        hipify["hipify-clang / hipify-perl"]
    end

    subgraph "HIP Code Entity Space"
        hipEvent["hipEventCreate"]
        hipMemcpy["hipMemcpyHtoD"]
    end

    cuEvent --> hipify
    cudaEvent --> hipify
    cuMemcpy --> hipify
    hipify --> hipEvent
    hipify --> hipMemcpy
```

For details, see [Porting CUDA Code to HIP](#8.2).

**Sources:** [docs/how-to/hip_porting_guide.rst:11-35](), [docs/how-to/hip_porting_guide.rst:54-74](), [docs/faq.rst:55-68]()

---

## Package Targets and Installation

HIP is distributed as part of the ROCm Core SDK. It uses a CMake-based configuration system to export targets that downstream applications can consume.

### Installation Layout
By default, HIP is installed into `/opt/rocm` on Linux systems [docs/install/install.rst:35-36](). Users can install the full `amdrocm-core-sdk` for a complete environment or the `amdrocm-runtime` for just the HIP runtime and compiler ecosystem [docs/install/install.rst:25-27](), [docs/install/install.rst:46-48]().

### Integration and Verification
Verification of the installation is performed using the `hipconfig` utility [docs/install/install.rst:99](). Downstream projects typically integrate HIP via CMake, which handles the necessary include paths and library linking for `libamdhip64` [docs/faq.rst:164-167]().

**Installation to Code Entity Mapping**
```mermaid
graph TB
    subgraph "Natural Language Space"
        InstallRoot["Installation Root"]
        RuntimePkg["Runtime Package"]
        ConfigTool["Configuration Utility"]
    end

    subgraph "Code Entity Space"
        Path["/opt/rocm"]
        PkgName["amdrocm-runtime"]
        Binary["hipconfig"]
        Lib["libamdhip64"]
    end

    InstallRoot -. maps to .-> Path
    RuntimePkg -. provides .-> Lib
    RuntimePkg -. identified as .-> PkgName
    ConfigTool -. implemented by .-> Binary
```

For details, see [Package Targets and Installation](#8.3).

**Sources:** [docs/install/install.rst:33-41](), [docs/install/install.rst:46-61](), [docs/faq.rst:160-167]()

---

# Page: Profiling and Diagnostics Tools

# Profiling and Diagnostics Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/data/env_variables_hip.rst](docs/data/env_variables_hip.rst)
- [docs/how-to/debugging.rst](docs/how-to/debugging.rst)
- [docs/how-to/performance_guidelines.rst](docs/how-to/performance_guidelines.rst)
- [docs/reference/env_variables/debug_hip_env.rst](docs/reference/env_variables/debug_hip_env.rst)
- [docs/understand/compilers.rst](docs/understand/compilers.rst)
- [docs/understand/hardware_implementation.rst](docs/understand/hardware_implementation.rst)
- [docs/understand/performance_optimization.rst](docs/understand/performance_optimization.rst)
- [docs/understand/programming_model.rst](docs/understand/programming_model.rst)
- [include/hip/hip_profile.h](include/hip/hip_profile.h)

</details>



## Purpose and Scope

This page documents the utility programs, diagnostic tools, and logging mechanisms included with HIP for profiling GPU performance, querying device information, and debugging application behavior. These tools help developers understand GPU capabilities, diagnose performance issues, and observe the internal execution flow of the HIP runtime.

The utilities and mechanisms covered include:
- **hipInfo**: Device information and capability reporting.
- **hipBusBandwidth**: Memory bandwidth measurement across different transfer types.
- **hip_prof_gen.py**: Profiling header generation for instrumentation.
- **hip_profile.h**: Marker-based profiling macros.
- **Logging via AMD_LOG_LEVEL**: Runtime tracing and diagnostic output.
- **Performance Profiling**: Integration with `rocprofv3` and ROCprof Compute Viewer.
- **External Tools**: Integration with ROCgdb and ltrace.

---

## Logging and Runtime Tracing

HIP provides a robust logging system controlled via environment variables. This system allows developers to capture API calls, memory allocations, and internal runtime events without modifying the application code.

### Environment Variables for Debugging

| Environment Variable | Default | Purpose |
|----------------------|---------|---------|
| `AMD_LOG_LEVEL` | `0` | Sets verbosity from 0 (None) to 5 (Debug Extra). [docs/reference/env_variables/debug_hip_env.rst:14-22]() |
| `AMD_LOG_LEVEL_FILE` | `stderr` | Redirects log output to a specific file. [docs/reference/env_variables/debug_hip_env.rst:24-27]() |
| `AMD_LOG_MASK` | `0x7FFFFFFF` | Bitmask to filter specific categories of logs (API, Memory, Copy, etc.). [docs/reference/env_variables/debug_hip_env.rst:29-31]() |
| `HIP_LAUNCH_BLOCKING`| `0` | Serializes kernel execution for easier debugging of crashes. [docs/reference/env_variables/debug_hip_env.rst:62-66]() |
| `AMD_SERIALIZE_KERNEL`| `0` | Serializes kernel enqueue (Wait before/after/both). [docs/reference/env_variables/debug_hip_env.rst:79-85]() |

### Log Masks and Categories

The `AMD_LOG_MASK` allows granular control over what information is captured. Key masks include:

| Mask Value | Category | Description |
|------------|----------|-------------|
| `0x1` | API | Logs all HIP API calls. [docs/reference/env_variables/debug_hip_env.rst:32]() |
| `0x2` | Command | Logs kernel launches, copy commands, and barriers. [docs/reference/env_variables/debug_hip_env.rst:33]() |
| `0x20000` | Memory | Logs memory allocations. [docs/reference/env_variables/debug_hip_env.rst:49]() |
| `0x80000` | Timestamp | Includes detailed timing information in logs. [docs/reference/env_variables/debug_hip_env.rst:51]() |

**Sources:** [docs/reference/env_variables/debug_hip_env.rst:1-112](), [docs/data/env_variables_hip.rst:69-111]()

---

## Marker-based Profiling (`hip_profile.h`)

For source-level instrumentation, HIP provides the `hip_profile.h` header. This header defines macros used to mark specific sections of code for profiling tools to consume.

### Profiling Macros

| Macro | Description |
|-------|-------------|
| `HIP_SCOPED_MARKER(name, group)` | Creates a marker that lasts for the duration of the current C++ scope. [include/hip/hip_profile.h:10]() |
| `HIP_BEGIN_MARKER(name, group)` | Explicitly starts a named profiling region. [include/hip/hip_profile.h:11]() |
| `HIP_END_MARKER()` | Ends the most recently started profiling region. [include/hip/hip_profile.h:12]() |

**Sources:** [include/hip/hip_profile.h:1-14]()

---

## Utility Programs

HIP includes several command-line utilities for system diagnostics and performance measurement.

### hipInfo - Device Information

`hipInfo` is a diagnostic tool that queries the HIP runtime for device properties. It reports:
- Device identity (Name, PCI Bus ID).
- Compute capabilities (Multiprocessor count, Clock rate).
- Memory configuration (Total global memory, Shared memory per block).
- Execution limits (Max threads per block, Max grid dimensions).

### hipBusBandwidth - Performance Benchmarking

`hipBusBandwidth` measures the effective throughput of memory transfers. It characterizes:
- **Host-to-Device (H2D)**: Transfers from pinned host memory to VRAM.
- **Device-to-Host (D2H)**: Transfers from VRAM to pinned host memory.
- **Device-to-Device (D2D)**: Internal VRAM copies.

### amd-smi - System Management

The `amd-smi` utility is used for real-time monitoring of GPU hardware, including:
- GPU activity and memory usage. [docs/how-to/performance_guidelines.rst:135]()
- Power and thermal readings (temperature, fan speed). [docs/how-to/performance_guidelines.rst:137-138]()
- Setting power caps and performance profiles. [docs/how-to/performance_guidelines.rst:147]()

**Sources:** [docs/how-to/performance_guidelines.rst:126-153]()

---

## Profiling and Performance Analysis

ROCm provides a comprehensive suite of tools for deep performance analysis, centered around `rocprofv3`.

### rocprofv3
`rocprofv3` provides command-line-driven profiling to collect metrics on kernel execution time, memory bandwidth, warp occupancy, and VALU utilization. [docs/how-to/performance_guidelines.rst:64-67]()

### Trace Visualization
Traces generated by `rocprofv3` can be visualized using **Perfetto**, enabling developers to see the temporal relationships between host operations, kernel launches, and memory transfers. [docs/how-to/performance_guidelines.rst:87-91]()

### Data Flow for API Interception

```mermaid
graph TD
    subgraph "Generation Phase"
        Script["hip_prof_gen.py"]
        Headers["hip_runtime_api.h"]
        Output["hip_prof_str.h / hip_prof_funcs.h"]
    end

    subgraph "Execution Phase"
        App["Application Code"]
        Wrapper["Generated Wrapper Functions"]
        Logger["AMD_LOG_LEVEL Logic"]
        Runtime["Actual HIP Implementation"]
    end

    Script -- "Parses" --> Headers
    Script -- "Generates" --> Output
    App -- "Calls hipMalloc" --> Wrapper
    Wrapper -- "Check AMD_LOG_LEVEL" --> Logger
    Wrapper -- "Execute" --> Runtime
```

**Sources:** [docs/how-to/performance_guidelines.rst:24-35](), [docs/how-to/performance_guidelines.rst:61-83]()

---

## Debugging Workflow

HIP applications can be debugged using standard Linux tools and ROCm-specific debuggers.

### External Tool Integration

- **ltrace**: Used to trace dynamic library calls. By using `ltrace -e "hip*"`, developers can see every HIP API call and its return value. [docs/how-to/debugging.rst:22-35]()
- **ROCgdb**: The ROCm source-level debugger (based on GDB). It allows setting breakpoints in both host and device code. [docs/how-to/debugging.rst:97-119]()

### Debugging Architecture

The following diagram bridges the high-level debugging tools to the internal environment variables and code entities:

```mermaid
graph TB
    subgraph "External Debuggers"
        rocgdb["ROCgdb (Binary: rocgdb)"]
        lt["ltrace (Linux Tool)"]
    end

    subgraph "HIP Runtime (libamdhip64.so)"
        env_logic["Env Var Parser"]
        log_sys["Logging System (debug.hpp)"]
        api_impl["HIP API Implementation"]
    end

    subgraph "Config Entities"
        lvl["AMD_LOG_LEVEL"]
        msk["AMD_LOG_MASK"]
        block["HIP_LAUNCH_BLOCKING"]
    end

    lt -- "Intercepts symbols" --> api_impl
    rocgdb -- "Debugs" --> api_impl
    env_logic -- "Reads" --> lvl
    env_logic -- "Reads" --> msk
    env_logic -- "Reads" --> block
    lvl --> log_sys
    msk --> log_sys
    log_sys -- "Prints to" --> stderr["stderr / AMD_LOG_LEVEL_FILE"]
```

**Sources:** [docs/how-to/debugging.rst:11-35](), [docs/reference/env_variables/debug_hip_env.rst:14-66](), [docs/data/env_variables_hip.rst:89]()

---

## Summary of Diagnostic Commands

| Task | Command / Method |
|------|------------------|
| Check device props | `hipInfo` |
| Trace API calls | `export AMD_LOG_LEVEL=3` or `ltrace -e "hip*" ./app` |
| Trace memory leaks | `export AMD_LOG_MASK=0x20000` |
| Debug kernel crash | `export HIP_LAUNCH_BLOCKING=1` then `rocgdb ./app` |
| Measure PCIe BW | `hipBusBandwidth` |
| Profile Metrics | `rocprofv3 --stats --hip-trace ./app` |
| Monitor Hardware | `amd-smi metric --usage` |

**Sources:** [docs/how-to/debugging.rst:29-35](), [docs/reference/env_variables/debug_hip_env.rst:14-66](), [docs/how-to/performance_guidelines.rst:30-35](), [docs/how-to/performance_guidelines.rst:163]()

---

# Page: Porting CUDA Code to HIP

# Porting CUDA Code to HIP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/faq.rst](docs/faq.rst)
- [docs/how-to/hip_porting_guide.rst](docs/how-to/hip_porting_guide.rst)
- [docs/index.md](docs/index.md)
- [docs/install/install.rst](docs/install/install.rst)
- [docs/sphinx/_toc.yml.in](docs/sphinx/_toc.yml.in)
- [docs/tools/example_codes/explicit_copy.cpp](docs/tools/example_codes/explicit_copy.cpp)
- [docs/tutorial/saxpy.rst](docs/tutorial/saxpy.rst)

</details>



HIP (Heterogeneous-compute Interface for Portability) is designed to provide a C++ runtime API and kernel language that is highly compatible with NVIDIA CUDA. This compatibility allows developers to maintain a single source codebase that can run on both AMD and NVIDIA hardware with minimal modifications [README.md:1-4]().

### Overview of the Porting Process

The porting process typically involves converting CUDA-specific API calls, keywords, and syntax to their HIP equivalents. While the HIP API closely mirrors the CUDA Runtime and Driver APIs, there are specific tools and methodologies designed to automate and streamline this transition [docs/how-to/hip_porting_guide.rst:11-13]().

**Key Porting Principles:**
* **Incremental Porting:** Convert and test sections of the application incrementally rather than attempting a full conversion at once [docs/how-to/hip_porting_guide.rst:50-50]().
* **API Alignment:** HIP unifies many functionalities that are split between the CUDA Driver and Runtime APIs into a single cohesive interface [docs/how-to/hip_porting_guide.rst:15-16]().
* **Performance Parity:** Once ported, the code can be further optimized specifically for AMD GPU architectures using ROCm tools [docs/faq.rst:61-63]().
* **Two-Step Development Flow:** For complex applications, first compile and install HIP, then relink the target application to incorporate HIP runtime changes [CONTRIBUTING.md:45-48]().

---

### HIPIFY Tools

The primary mechanism for porting is the **HIPIFY** tool suite. These tools automatically translate CUDA source code into HIP source code by replacing `cuda*` and `cu*` identifiers with their `hip*` counterparts [docs/how-to/hip_porting_guide.rst:57-61]().

#### Comparison of HIPIFY Tools

| Feature | hipify-clang | hipify-perl |
| :--- | :--- | :--- |
| **Mechanism** | Clang-based AST parsing [docs/how-to/hip_porting_guide.rst:65-66]() | Regex-based pattern matching [docs/how-to/hip_porting_guide.rst:70-70]() |
| **Requirements** | Valid CUDA install and headers [docs/how-to/hip_porting_guide.rst:67-68]() | None (standalone script) [docs/how-to/hip_porting_guide.rst:71-71]() |
| **Accuracy** | High (understands C++ semantics) [docs/how-to/hip_porting_guide.rst:65-66]() | Moderate (simple substitution) [docs/how-to/hip_porting_guide.rst:73-73]() |
| **Use Case** | Complex projects with heavy template usage | Quick scans or syntactically incomplete code |

#### Scoping the Translation
Developers can use the `--examine` option or scripts like `hipexamine-perl.sh` or `hipexamine.sh` to generate a report of how many CUDA references will be converted and identify potential manual work before actually modifying the source [docs/how-to/hip_porting_guide.rst:106-112]().

**HIPIFY Data Flow**
The following diagram illustrates how `hipify-clang` processes source code:

```mermaid
graph TD
    subgraph "Input_Space"
        A["CUDA Source (*.cu, *.h)"]
        B["CUDA Headers"]
    end

    subgraph "Processing_Space_hipify-clang"
        C["Clang_Frontend_Parser"]
        D["Abstract_Syntax_Tree_AST"]
        E["API_Mapping_Table"]
    end

    subgraph "Output_Space"
        F["HIP Source (*.hip, *.h)"]
        G["Translation_Statistics"]
    end

    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
    E --> G
```
*Sources: [docs/how-to/hip_porting_guide.rst:65-68](), [docs/how-to/hip_porting_guide.rst:120-127]()*

---

### API Mapping and Patterns

HIP provides equivalents for both the CUDA Runtime API and the CUDA Driver API [docs/how-to/hip_porting_guide.rst:31-35]().

#### Driver vs. Runtime API
* **CUDA Driver API:** Prefixed with `cu` (e.g., `cuEventCreate`). These offer fine-grained control over contexts and modules [docs/how-to/hip_porting_guide.rst:22-24]().
* **CUDA Runtime API:** Prefixed with `cuda` (e.g., `cudaEventCreate`). These manage contexts automatically [docs/how-to/hip_porting_guide.rst:18-19]().
* **HIP API:** Prefixed with `hip` (e.g., `hipEventCreate`). HIP unifies these, though specific driver-like functionality is available via `hipModule` and `hipCtx` prefixes [docs/how-to/hip_porting_guide.rst:31-34](). Driver API functions are usually prefixed with `hipDrv` [docs/how-to/hip_porting_guide.rst:34-34]().

#### Memory Management Patterns
In the CUDA Driver API, memory direction is often encoded in the function name (e.g., `cuMemcpyHtoD`). In the Runtime API, it is a parameter. HIP supports both styles to maintain compatibility:
* `hipMemcpyHtoD`: Explicit Host-to-Device copy [docs/how-to/hip_porting_guide.rst:83-84]().
* `hipMemcpy`: Generic copy with a `hipMemcpyKind` parameter [docs/how-to/hip_porting_guide.rst:83-84]().

---

### Known Differences and Limitations

While HIP aims for high compatibility, certain architectural differences exist between NVIDIA and AMD platforms.

| Feature | CUDA (NVIDIA) | HIP (AMD/HIP-Clang) |
| :--- | :--- | :--- |
| **Address Space** | Often per-context | Process-wide unified address space [docs/how-to/hip_porting_guide.rst:90-91]() |
| **Context Management** | Explicitly managed in Driver API | Primary context created automatically on first API call [docs/how-to/hip_porting_guide.rst:98-99]() |
| **Compilation** | `nvcc` | `hipcc` or `amdclang++` [docs/how-to/hip_porting_guide.rst:41-42]() |
| **Default Stream** | `cudaStreamDefault` | `hipStreamDefault` [docs/tutorial/saxpy.rst:81-81]() |
| **API Initialization** | Implicit | `HIP_INIT_API()` macro used internally [CONTRIBUTING.md:80-80]() |

#### Conditional Compilation
To handle platform-specific code paths, developers use preprocessor macros:
* `__HIP_PLATFORM_AMD__`: Defined when compiling for AMD platforms [CONTRIBUTING.md:41-41]().
* `__HIP_PLATFORM_NVIDIA__`: Defined when compiling for NVIDIA platforms [CONTRIBUTING.md:35-35]().
* `__HIP_DEVICE_COMPILE__`: Defined only during the device-side compilation pass [docs/faq.rst:172-173]().

---

### Implementation Mapping: CUDA to HIP Entities

The following diagram maps CUDA code entities to their HIP counterparts and their underlying implementation in the ROCm Compute Language Runtime (CLR).

```mermaid
graph LR
    subgraph "CUDA_Entities"
        C1["cudaMalloc()"]
        C2["cudaMemcpy()"]
        C3["kernel<<<...>>>"]
        C4["cudaError_t"]
        C5["__global__"]
    end

    subgraph "HIP_Runtime_API_Entities"
        H1["hipMalloc()"]
        H2["hipMemcpy()"]
        H3["hipLaunchKernelGGL() / <<<...>>>"]
        H4["hipError_t"]
        H5["__global__"]
    end

    subgraph "AMD_Backend_CLR_Implementation"
        R1["hip_memory.cpp"]
        R2["hip_module.cpp"]
        R3["hip_stream.cpp"]
    end

    C1 --"HIPIFY"--> H1
    C2 --"HIPIFY"--> H2
    C3 --"HIPIFY"--> H3
    C4 --"HIPIFY"--> H4
    C5 --"HIPIFY"--> H5

    H1 --> R1
    H2 --> R1
    H3 --> R2
    H4 --> R3
```
*Sources: [CONTRIBUTING.md:37-38](), [docs/how-to/hip_porting_guide.rst:58-61](), [docs/tutorial/saxpy.rst:81-87]()*

---

### Manual Porting Steps
If HIPIFY cannot convert a specific section (indicated by warnings in the examination phase), developers must:
1.  **Identify Architecture Feature Queries:** CUDA-specific `cudaDeviceProp` fields may not map 1:1 to `hipDeviceProp_t` if they refer to NVIDIA-specific hardware features [docs/faq.rst:64-65]().
2.  **Update Build Systems:** Replace `nvcc` invocations with `hipcc` or `amdclang++`. On Linux, the compiler is `amdclang++`, while on Windows it is `clang++` [docs/faq.rst:85-87]().
3.  **Verify Error Handling:** Ensure all `hipError_t` returns are checked. HIP provides `hipGetLastError()` and `hipPeekAtLastError()` for this purpose [CONTRIBUTING.md:81-81]().
4.  **C Compatibility:** If using a C compiler for host code, use `extern "C"` wrappers around kernel launch logic in `.hip` files to maintain ABI compatibility [docs/faq.rst:116-121]().

Sources:
* [README.md:1-4]()
* [CONTRIBUTING.md:27-81]()
* [docs/how-to/hip_porting_guide.rst:1-160]()
* [docs/faq.rst:55-121]()
* [docs/tutorial/saxpy.rst:55-115]()
* [docs/tools/example_codes/explicit_copy.cpp:20-35]()

---

# Page: Package Targets and Installation

# Package Targets and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Jenkinsfile](Jenkinsfile)
- [bin/hipcc_cmake_linker_helper](bin/hipcc_cmake_linker_helper)
- [bin/hipdemangleatp](bin/hipdemangleatp)
- [cmake/FindHIP.cmake](cmake/FindHIP.cmake)
- [cmake/FindHIP/run_hipcc.cmake](cmake/FindHIP/run_hipcc.cmake)
- [cmake/FindHIP/run_make2cmake.cmake](cmake/FindHIP/run_make2cmake.cmake)
- [docker/dockerfile-build-ubuntu-16.04](docker/dockerfile-build-ubuntu-16.04)
- [docker/dockerfile-hip-ubuntu-16.04](docker/dockerfile-hip-ubuntu-16.04)
- [docs/faq.rst](docs/faq.rst)
- [docs/how-to/hip_porting_guide.rst](docs/how-to/hip_porting_guide.rst)
- [docs/install/build.rst](docs/install/build.rst)
- [docs/install/install.rst](docs/install/install.rst)
- [docs/tutorial/saxpy.rst](docs/tutorial/saxpy.rst)
- [docs/understand/amd_clr.rst](docs/understand/amd_clr.rst)
- [hip-lang-config.cmake.in](hip-lang-config.cmake.in)
- [install.sh](install.sh)

</details>



## Purpose and Scope

This page documents the CMake package export system, installed targets, and directory layout used when HIP is installed on a system. It covers how HIP exposes its build configuration to downstream projects through CMake package configuration files, what targets are exported, how dependencies are managed, and the installation directory structure.

For information about using these packages in your project's build system, see [Modern CMake Integration (hip-lang)](#3.2). For legacy integration methods, see [Legacy CMake Integration (FindHIP)](#3.3). For utilities and version queries, see [Configuration and Versioning](#3.4).

---

## CMake Package Export System

HIP provides a CMake package configuration system that allows downstream projects to locate and link against HIP using the standard `find_package()` mechanism. The primary package is `hip-lang`, which is used for modern CMake projects that enable HIP as a first-class CMake language.

**Package Configuration Flow**

```mermaid
graph TB
    ["HIP_Installation<br/>/opt/rocm-X.Y.Z/"] --> ["hip-lang-config.cmake<br/>Generated_Config"]
    ["hip-lang-config.cmake.in<br/>Template_File"] -- "Configure_&_Install" --> ["hip-lang-config.cmake<br/>Generated_Config"]
    ["VERSION_File"] -- "Version_Info" --> ["hip-lang-config.cmake<br/>Generated_Config"]
    ["hip-lang-config.cmake<br/>Generated_Config"] -- "Includes" --> ["hip-lang-targets.cmake<br/>Exported_Targets"]
    
    ["Downstream_Project<br/>find_package(hip-lang)"] -- "Locates" --> ["hip-lang-config.cmake<br/>Generated_Config"]
    ["hip-lang-config.cmake<br/>Generated_Config"] -- "Sets" --> ["CMake_Variables:<br/>HIP_COMPILER, HIP_RUNTIME"]
    ["hip-lang-targets.cmake<br/>Exported_Targets"] -- "Defines" --> ["Imported_Targets:<br/>hip-lang::device<br/>hip-lang::amdhip64"]
    
    ["hip-lang-config.cmake<br/>Generated_Config"] -- "find_dependency()" --> ["hsa-runtime64"]
    ["hip-lang-config.cmake<br/>Generated_Config"] -- "find_dependency()" --> ["amd_comgr"]
```

**Description**: When `find_package(hip-lang)` is invoked, CMake locates the `hip-lang-config.cmake` file in the HIP installation directory. This configuration file sets CMake variables (`HIP_COMPILER`, `HIP_RUNTIME`), includes the `hip-lang-targets.cmake` file that defines imported targets, and optionally searches for dependencies (`hsa-runtime64`, `amd_comgr`) if HIP was built as a static library.

Sources: [hip-lang-config.cmake.in:1-124]()

---

## Exported CMake Targets

HIP exports two primary CMake IMPORTED targets that downstream projects link against:

### Target: `hip-lang::device`

The `hip-lang::device` target is the primary interface for compiling and linking HIP device code. It represents the HIP device runtime and compiler requirements.

**Target Properties**

| Property | Value | Purpose |
|----------|-------|---------|
| `INTERFACE_INCLUDE_DIRECTORIES` | `${_IMPORT_PREFIX}/include` | Include directories for HIP headers (applied when `COMPILE_LANGUAGE` is `HIP`) |
| `INTERFACE_SYSTEM_INCLUDE_DIRECTORIES` | `${_IMPORT_PREFIX}/include` | System include directories to suppress warnings |
| `INTERFACE_COMPILE_DEFINITIONS` | `__HIP_ROCclr__=1` | Defines the ROCclr backend for AMD platform |
| `INTERFACE_LINK_OPTIONS` | `--hip-link` | Instructs the linker to perform HIP-specific linking |
| `INTERFACE_LINK_OPTIONS` | `--rtlib=compiler-rt` | Links with LLVM compiler-rt library for device runtime support |
| `INTERFACE_LINK_OPTIONS` | `-unwindlib=libgcc` (Linux only) | Uses libgcc for stack unwinding |

**Compiler-rt Linkage**: The target verifies that the HIP compiler supports compiler-rt by executing the following command to confirm the mandatory dependency:
[hip-lang-config.cmake.in:104-108]()
```bash
${CMAKE_HIP_COMPILER} -print-libgcc-file-name --rtlib=compiler-rt -unwindlib=libgcc
```
If the `CLANGRT_BUILTINS_FETCH_EXIT_CODE` is not 0, the configuration process aborts with a fatal error [hip-lang-config.cmake.in:111-119]().

Sources: [hip-lang-config.cmake.in:74-124]()

### Target: `hip-lang::amdhip64`

The `hip-lang::amdhip64` target represents the AMD HIP runtime shared library (`libamdhip64.so`).

**Target Properties**

| Property | Value | Purpose |
|----------|-------|---------|
| `INTERFACE_COMPILE_DEFINITIONS` | `__HIP_ROCclr__=1` | Defines the ROCclr backend |
| `INTERFACE_INCLUDE_DIRECTORIES` | `${_IMPORT_PREFIX}/include` | Include directories for HIP headers |
| `INTERFACE_SYSTEM_INCLUDE_DIRECTORIES` | `${_IMPORT_PREFIX}/include` | System include directories |

Sources: [hip-lang-config.cmake.in:79-83]()

### CMake Device Runtime Target Variable

HIP sets the special CMake variable `_CMAKE_HIP_DEVICE_RUNTIME_TARGET` to `"hip-lang::device"`. This variable is used by CMake's internal HIP language support to identify the device runtime target [hip-lang-config.cmake.in:121-123]().

---

## Installation Directory Layout

HIP follows a standard installation layout under a ROCm installation prefix, typically `/opt/rocm` [docs/install/install.rst:33-36]().

**Directory Structure Mapping**

```mermaid
graph TB
    ["Root_DIR<br/>/opt/rocm/"] --> ["bin/"]
    ["Root_DIR<br/>/opt/rocm/"] --> ["include/"]
    ["Root_DIR<br/>/opt/rocm/"] --> ["lib/"]
    ["Root_DIR<br/>/opt/rocm/"] --> ["lib/cmake/"]
    
    ["bin/"] --> ["hipcc"]
    ["bin/"] --> ["hipconfig"]
    ["bin/"] --> ["hipcc_cmake_linker_helper"]
    
    ["include/"] --> ["hip/hip_runtime.h"]
    ["include/"] --> ["hip/hip_runtime_api.h"]
    
    ["lib/"] --> ["libamdhip64.so"]
    
    ["lib/cmake/"] --> ["hip-lang/"]
    ["lib/cmake/"] --> ["hip/"]
    
    ["hip-lang/"] --> ["hip-lang-config.cmake"]
    ["hip-lang/"] --> ["hip-lang-targets.cmake"]
    
    ["hip/"] --> ["FindHIP.cmake"]
    ["hip/"] --> ["run_hipcc.cmake"]
```

**Description**: HIP installs into a standard Unix-style directory hierarchy. Executables go into `bin/`, headers into `include/`, and libraries into `lib/`. The installation supports both the modern `hip-lang` package and the legacy `FindHIP.cmake` logic.

Sources: [docs/install/install.rst:30-38](), [hip-lang-config.cmake.in:67-72](), [cmake/FindHIP.cmake:71-77]()

### Package Configuration File Locations

The CMake package configuration files are installed at:

- **hip-lang package**: `${INSTALL_PREFIX}/lib/cmake/hip-lang/hip-lang-config.cmake`
- **Legacy FindHIP**: `${INSTALL_PREFIX}/lib/cmake/hip/FindHIP.cmake`

The `hip-lang-config.cmake` file resolves its installation prefix by taking the real path of the config file and going up four directory levels [hip-lang-config.cmake.in:70-71]():

```
RealPath: /opt/rocm/lib/cmake/hip-lang/hip-lang-config.cmake
_IMPORT_PREFIX: /opt/rocm/
```

Sources: [hip-lang-config.cmake.in:67-72](), [cmake/FindHIP.cmake:71-77]()

---

## Dependency Management

HIP's dependency management varies based on whether it is built as a static or shared library.

### Shared Library Build (Default)

When HIP is built as a shared library, the runtime library encapsulates dependencies. Downstream projects link with `hip-lang::device`, and the runtime dependencies are handled through dynamic linking.

### Static Library Build

When HIP is built as a static library (`BUILD_SHARED_LIBS` is OFF), the package configuration file must explicitly find and link against HIP's dependencies [hip-lang-config.cmake.in:48-63]():

**Dependencies for Static Builds**

| Dependency | Purpose | Find Method |
|------------|---------|-------------|
| `hsa-runtime64` | AMD HSA runtime | `find_dependency(hsa-runtime64)` |
| `amd_comgr` | AMD Code Object Manager | `find_dependency(amd_comgr)` |

The configuration file modifies `CMAKE_PREFIX_PATH` to include `${PACKAGE_PREFIX_DIR}` and `${PACKAGE_PREFIX_DIR}/lib/llvm` to locate these components [hip-lang-config.cmake.in:49]().

Sources: [hip-lang-config.cmake.in:48-63]()

---

## Docker-Based Build Environments

HIP utilizes Docker to provide reproducible build and test environments. This is integrated into the Jenkins CI pipeline [Jenkinsfile:124-149]().

**Build Environment Data Flow**

```mermaid
graph LR
    subgraph "Host_Machine"
        ["Src:<br/>HIP_Source_Code"]
        ["Jenkinsfile"]
    end

    subgraph "build-ubuntu-16.04<br/>(build_image)"
        ["Compiler:<br/>Clang/LLVM"]
        ["CMake"]
        ["Deps:<br/>Build_Dependencies"]
    end

    subgraph "hip-ubuntu-16.04<br/>(runtime_image)"
        ["InstalledHIP:<br/>hip-devel-*.deb"]
        ["Samples:<br/>HIP_Samples"]
    end

    ["Src:<br/>HIP_Source_Code"] -->|"docker build"| ["Compiler:<br/>Clang/LLVM"]
    ["Compiler:<br/>Clang/LLVM"] -->|"cmake & make"| ["build/release"]
    ["build/release"] -->|"make package"| ["hip-devel-*.deb"]
    ["hip-devel-*.deb"] -->|"COPY"| ["InstalledHIP:<br/>hip-devel-*.deb"]
```

**Implementation Details**:
- **Build Image**: Created using `dockerfile-build-ubuntu-16.04`. It sets up a `jenkins` user with specific `user_uid` to match the host and grants password-less sudo [docker/dockerfile-build-ubuntu-16.04:13-18]().
- **Runtime Image**: Created using `dockerfile-hip-ubuntu-16.04`. This image is used to test the generated packages by installing `.deb` files directly [docker/dockerfile-hip-ubuntu-16.04:12-23]().
- **Cleanup**: The `docker_clean_images` function in `Jenkinsfile` attempts to remove stale images using `docker rmi` to prevent disk exhaustion [Jenkinsfile:68-91]().

Sources: [Jenkinsfile:126-149](), [docker/dockerfile-build-ubuntu-16.04:1-19](), [docker/dockerfile-hip-ubuntu-16.04:1-24](), [Jenkinsfile:68-91]()

---

## System Package Manager Integration

HIP is typically distributed as part of the ROCm stack via system package managers like `apt` or `dnf` [docs/install/install.rst:71-84]().

### Installation via ROCm
HIP is automatically installed during ROCm installation. By default, it resides in `/opt/rocm` [docs/install/install.rst:33-36](). If a non-standard location is used, the `HIP_PATH` environment variable must be set manually [docs/install/install.rst:38-42]().

### Package Verification
Users can verify the installation and packaging targets by running the `hipconfig` utility [docs/install/install.rst:99-104]():
```shell
/opt/rocm/bin/hipconfig --full
```

### Linker Helpers
To facilitate CMake's linking process, HIP provides `hipcc_cmake_linker_helper` [cmake/FindHIP.cmake:145-160](). This script is used as part of the toolchain to handle linking HIP applications.

Sources: [docs/install/install.rst:24-30](), [docs/install/install.rst:39-47](), [cmake/FindHIP.cmake:145-160]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [bin/hipcc_cmake_linker_helper](bin/hipcc_cmake_linker_helper)
- [bin/hipdemangleatp](bin/hipdemangleatp)
- [cmake/FindHIP.cmake](cmake/FindHIP.cmake)
- [cmake/FindHIP/run_hipcc.cmake](cmake/FindHIP/run_hipcc.cmake)
- [cmake/FindHIP/run_make2cmake.cmake](cmake/FindHIP/run_make2cmake.cmake)
- [docs/how-to/performance_guidelines.rst](docs/how-to/performance_guidelines.rst)
- [docs/index.md](docs/index.md)
- [docs/reference/deprecated_api_list.rst](docs/reference/deprecated_api_list.rst)
- [docs/sphinx/_toc.yml.in](docs/sphinx/_toc.yml.in)
- [docs/understand/compilers.rst](docs/understand/compilers.rst)
- [docs/understand/glossary.md](docs/understand/glossary.md)
- [docs/understand/hardware_implementation.rst](docs/understand/hardware_implementation.rst)
- [docs/understand/performance_optimization.rst](docs/understand/performance_optimization.rst)
- [docs/understand/programming_model.rst](docs/understand/programming_model.rst)
- [hip-lang-config.cmake.in](hip-lang-config.cmake.in)
- [include/hip/driver_types.h](include/hip/driver_types.h)
- [include/hip/hip_runtime_api.h](include/hip/hip_runtime_api.h)
- [include/hip/hip_texture_types.h](include/hip/hip_texture_types.h)
- [include/hip/hiprtc.h](include/hip/hiprtc.h)
- [include/hip/linker_types.h](include/hip/linker_types.h)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts essential for engineers working on the HIP repository. It covers the HIP runtime, GPU architecture mapping, build system components, and API conventions.

## Core Runtime Concepts

The HIP runtime serves as a portability layer, abstracting the underlying hardware through a C++ API.

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **HIP** | Heterogeneous-compute Interface for Portability. A C++ runtime API and kernel language for AMD GPUs. | [README.md:1-4](), [docs/index.md:7-12]() |
| **Host** | The CPU and its memory where the main application execution begins. | [docs/understand/programming_model.rst:101-102]() |
| **Device** | The GPU accelerator (e.g., AMD Instinct) where compute kernels are executed. | [docs/understand/programming_model.rst:102-103]() |
| **Kernel** | A function marked with `__global__` that executes on the device in a SIMT fashion. | [docs/understand/programming_model.rst:106-107]() |
| **Stream** | A sequence of operations (kernels, memory copies) that execute in order on the device. | [include/hip/hip_runtime_api.h:38-38]() |
| **Event** | A synchronization primitive used to monitor progress or timing in a stream. | [include/hip/hip_runtime_api.h:38-38]() |
| **ihip** | Internal HIP structures. These are implementation details not exposed to the public API. | [CONTRIBUTING.md:76-76]() |
| **HIPRTC** | HIP Runtime Compilation. A subsystem for just-in-time kernel compilation. | [include/hip/hiprtc.h:39-53]() |

### Code Mapping: Runtime Initialization
The following diagram shows how the high-level concept of "Runtime Initialization" maps to specific macros and internal functions used to ensure the system is ready for API calls.

"Runtime Initialization Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["API Initialization"]
        B["Tracing/Logging"]
    end

    subgraph "Code Entity Space"
        C["HIP_INIT_API()"]
        D["AMD_LOG_LEVEL"]
        E["ihipInternalFunctions"]
    end

    A --- C
    C --> E
    B --- D
```
**Sources:** [CONTRIBUTING.md:76-80]()

---

## GPU Architecture & SIMT Vocabulary

HIP maps high-level C++ constructs to specific hardware entities on AMD GPUs.

*   **Wavefront / Warp**: A collection of threads (usually 32 or 64) executed by the hardware in lock-step. HIP uses `warpSize` to describe this in device properties [include/hip/hip_runtime_api.h:103-103]().
*   **Compute Unit (CU)**: The basic building block of the GPU hardware that executes wavefronts. It contains ALUs, register files, and shared memory [docs/understand/programming_model.rst:48-52]().
*   **LDS (Local Data Store)**: High-speed, low-latency memory shared between threads in a block. Represented as `sharedMemPerBlock` in device properties [include/hip/hip_runtime_api.h:101-101]().
*   **SIMT (Single Instruction, Multiple Threads)**: The execution model where multiple threads execute the same instruction on different data [docs/understand/programming_model.rst:78-79]().
*   **WGP (Workgroup Processor)**: A hardware unit in newer AMD architectures (like RDNA) containing two CUs [include/hip/hip_runtime_api.h:124-127]().

### Hardware Property Mapping
The `hipDeviceProp_t` structure [include/hip/hip_runtime_api.h:95-153]() bridges the gap between hardware capabilities and the software's ability to query them.

| Code Entity | Description |
| :--- | :--- |
| `name` | The device name string. [include/hip/hip_runtime_api.h:96-96]() |
| `multiProcessorCount` | The number of CUs (in CU mode) or half the number of CUs (in WGP mode). [include/hip/hip_runtime_api.h:124-127]() |
| `totalGlobalMem` | The total VRAM available on the device in bytes. [include/hip/hip_runtime_api.h:100-100]() |
| `maxThreadsPerBlock` | Maximum work items per workgroup. [include/hip/hip_runtime_api.h:106-106]() |
| `hipDeviceArch_t` | A bitfield struct describing feature support (atomics, warp operations, etc.). [include/hip/hip_runtime_api.h:49-78]() |

**Sources:** [include/hip/hip_runtime_api.h:49-153](), [docs/understand/programming_model.rst:48-52]()

---

## Build System & Tooling

HIP uses a specialized toolchain to handle the dual-platform nature of the codebase.

*   **hipcc**: The compiler driver script. It detects the platform (AMD or NVIDIA) and routes compilation to `clang` or `nvcc` [cmake/FindHIP.cmake:112-121]().
*   **hipconfig**: A utility for querying the HIP installation path, version, and configured platform [cmake/FindHIP.cmake:127-142]().
*   **HIPIFY**: Tools (like `hipify-clang`) that automate the translation of CUDA source code into HIP source code [CONTRIBUTING.md:33-33]().
*   **ROCclr**: Radeon Open Compute Common Language Runtime. A virtual device interface used on AMD platforms [hip-lang-config.cmake.in:80-86]().
*   **amd_comgr**: AMD Code Object Manager, a dependency for managing code objects during build/runtime [hip-lang-config.cmake.in:57-57]().

### Toolchain Data Flow
The following diagram illustrates how the `hipcc` driver coordinates different binaries and environment variables to produce an executable.

"hipcc Toolchain Data Flow"
```mermaid
graph LR
    subgraph "User Input"
        SRC["source.hip"]
        FLAGS["HIP_HIPCC_FLAGS"]
    end

    subgraph "Driver Logic"
        CC["hipcc"]
        CFG["hipconfig --version"]
    end

    subgraph "Backends"
        AMD["hip-clang (AMD)"]
        NV["nvcc (NVIDIA)"]
    end

    SRC --> CC
    FLAGS --> CC
    CC --> CFG
    CFG -- "HIP_PLATFORM_AMD" --> AMD
    CFG -- "HIP_PLATFORM_NVIDIA" --> NV
```
**Sources:** [cmake/FindHIP.cmake:112-171](), [hip-lang-config.cmake.in:45-46]()

---

## API Naming & Coding Conventions

HIP follows specific conventions to maintain compatibility with CUDA while allowing for AMD-specific extensions.

*   **Naming Case**: HIP interfaces generally prefer `camelCase` for symbols, though compliance is "aspirational" in some legacy areas [CONTRIBUTING.md:56-57]().
*   **Member Variables**: Should begin with a leading underscore (e.g., `_variableName`) [CONTRIBUTING.md:58-59]().
*   **Extended APIs**: Functions with the `hipExt` prefix (e.g., `hipExtGetLastError`) provide AMD-specific functionality [CONTRIBUTING.md:81-81]().
*   **Error Codes**: HIP uses `hipError_t` (an enum) to return status. `HIP_SUCCESS` (0) indicates no error [include/hip/hip_runtime_api.h:33-38]().

### Memory & Texture Types
HIP distinguishes between different memory regions through specific descriptors and enums.

| Term | Code Reference | Description |
| :--- | :--- | :--- |
| **hipArray_t** | [include/hip/driver_types.h:59-59]() | Opaque handle for multi-dimensional data, often used for textures. |
| **hipDeviceptr_t** | [include/hip/driver_types.h:30-30]() | A generic pointer to memory residing on the device. |
| **hipChannelFormatDesc** | [include/hip/driver_types.h:43-49]() | Describes the format of data (bits per channel, data type) in a HIP array. |
| **hipMipmappedArray_t** | [include/hip/driver_types.h:137-137]() | Descriptor for arrays with multiple mipmap levels. |
| **hipResourceType** | [include/hip/driver_types.h:143-148]() | Enum defining types of resources (Array, MipmappedArray, Linear, Pitch2D). |

**Sources:** [CONTRIBUTING.md:56-83](), [include/hip/driver_types.h:30-155](), [include/hip/hip_runtime_api.h:33-38]()