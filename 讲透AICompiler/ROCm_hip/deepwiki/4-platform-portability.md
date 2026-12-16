<!-- source: DeepWiki mcp.deepwiki.com · repo ROCm/hip · page 4 Platform Portability · fetched 2026-11-17 -->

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

