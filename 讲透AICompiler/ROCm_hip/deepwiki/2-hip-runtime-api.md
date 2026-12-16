<!-- source: DeepWiki mcp.deepwiki.com · repo ROCm/hip · page 2 HIP Runtime API · fetched 2026-11-17 -->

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

