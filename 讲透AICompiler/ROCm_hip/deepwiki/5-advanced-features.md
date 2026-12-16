<!-- source: DeepWiki mcp.deepwiki.com · repo ROCm/hip · page 5 Advanced Features · fetched 2026-11-17 -->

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

