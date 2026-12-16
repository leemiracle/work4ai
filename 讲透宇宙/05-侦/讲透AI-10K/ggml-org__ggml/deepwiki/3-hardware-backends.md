<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/ggml · page 3 Hardware Backends · fetched 2026-11-19 -->

# Hardware Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/common.cmake](cmake/common.cmake)
- [include/ggml-backend.h](include/ggml-backend.h)
- [include/ggml-rpc.h](include/ggml-rpc.h)
- [include/ggml-webgpu.h](include/ggml-webgpu.h)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/ggml-alloc.c](src/ggml-alloc.c)
- [src/ggml-backend-impl.h](src/ggml-backend-impl.h)
- [src/ggml-backend-meta.cpp](src/ggml-backend-meta.cpp)
- [src/ggml-backend-reg.cpp](src/ggml-backend-reg.cpp)
- [src/ggml-backend.cpp](src/ggml-backend.cpp)
- [src/ggml-cuda/CMakeLists.txt](src/ggml-cuda/CMakeLists.txt)
- [src/ggml-hip/CMakeLists.txt](src/ggml-hip/CMakeLists.txt)
- [src/ggml-musa/CMakeLists.txt](src/ggml-musa/CMakeLists.txt)
- [src/ggml-rpc/ggml-rpc.cpp](src/ggml-rpc/ggml-rpc.cpp)

</details>



## Purpose and Scope

This page provides an overview of GGML's hardware backend ecosystem, which enables tensor computation across diverse accelerators including CPUs, NVIDIA GPUs, AMD GPUs, Intel devices, Apple Silicon, Qualcomm NPUs, Huawei NPUs, and other accelerators [src/ggml-backend-reg.cpp:29-87](). The backend system provides a unified abstraction layer that allows the same tensor operations to execute on different hardware platforms through polymorphic interfaces [src/ggml-backend-impl.h:122-145](). 

This page covers the backend registration mechanism, device enumeration, buffer type system, and dynamic loading capabilities. For details on specific backend implementations, see the child pages listed below:
- CPU Backend: [CPU Backend](#3.1)
- CUDA Backend: [CUDA Backend](#3.2)
  - Core Operations: [CUDA Core Operations](#3.2.1)
  - FlashAttention Implementation: [FlashAttention Implementation](#3.2.2)
- Vulkan Backend: [Vulkan Backend](#3.3)
- Metal Backend: [Metal Backend](#3.4)
- SYCL Backend: [SYCL Backend](#3.5)
- OpenCL Backend: [OpenCL Backend](#3.6)
- CANN Backend: [CANN Backend](#3.7)
- Hexagon / HTP Backend: [Hexagon / HTP Backend](#3.8)
- Additional Backends (WebGPU, OpenVINO, RPC, ZenDNN, zDNN, BLAS, etc.): [Additional Backends](#3.9)

For information about the backend abstraction layer and multi-backend scheduler, see [Backend Interface and Abstraction](#2.4) and [Graph Scheduler and Multi-Backend Execution](#2.5).

Sources: [src/ggml-backend-reg.cpp:29-87](), [src/ggml-backend-impl.h:122-145]()

---

## Backend Architecture Overview

GGML backends follow a tiered architecture consisting of **backend registration** (`ggml_backend_reg_t`), **hardware devices** (`ggml_backend_dev_t`), and **compute streams/backends** (`ggml_backend_t`) [include/ggml-backend.h:27-30](). Each tier establishes a clean separation between discovery, device properties, memory allocation, and execution.

```mermaid
graph TB
    subgraph "RegistrationLayer"
        Reg["ggml_backend_reg"]
        RegIface["ggml_backend_reg_i"]
    end
    
    subgraph "DeviceLayer"
        Dev["ggml_backend_dev"]
        DevIface["ggml_backend_device_i"]
        DevProps["ggml_backend_dev_props"]
    end
    
    subgraph "BackendInstanceLayer"
        Backend["ggml_backend"]
        BackendIface["ggml_backend_i"]
    end
    
    subgraph "BufferManagement"
        BufferType["ggml_backend_buffer_type"]
        Buffer["ggml_backend_buffer"]
    end
    
    Reg -->|"Metadata"| RegIface
    Reg -->|"Enumerates"| Dev
    Dev -->|"Interface"| DevIface
    Dev -->|"Properties"| DevProps
    Dev -->|"Initializes"| Backend
    Backend -->|"Operations"| BackendIface
    Dev -->|"Allocates"| BufferType
    BufferType -->|"Creates"| Buffer
    Backend -->|"Uses"| Buffer
```

**Backend Architecture Hierarchy**

The registration layer (`ggml_backend_reg`) provides static metadata about a backend ecosystem and enumerates available hardware units [include/ggml-backend.h:29-30](). Each device (`ggml_backend_dev`) exposes properties such as free and total memory via `ggml_backend_dev_memory` [src/ggml-backend-meta.cpp:99-110](). Backend instances (`ggml_backend`) execute computation graphs and handle asynchronous tensor transfers [include/ggml-backend.h:79-108]().

Sources: [include/ggml-backend.h:27-30](), [src/ggml-backend-meta.cpp:99-110](), [src/ggml-backend-impl.h:122-145]()

---

## Backend Registration System

The backend registration system manages static and dynamically loaded backends through the `ggml_backend_registry` singleton [src/ggml-backend-reg.cpp:115-174](). Backends register themselves either at compile-time or by loading shared libraries at runtime [src/ggml-backend-reg.cpp:186-205]().

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        StaticRegs["ggml_backend_cpu_reg() ggml_backend_cuda_reg() ggml_backend_metal_reg() ggml_backend_vk_reg()"]
        Registry["struct ggml_backend_registry"]
        LoadFunc["ggml_backend_registry::load_backend() dl_load_library()"]
    end
    
    subgraph "NaturalLanguageSpace"
        Init["ProgramInitializationSingletonConstruction"]
        DynamicLoad["RuntimeSharedLibraryLoading"]
    end
    
    Init -->|"RegistersStatic"| StaticRegs
    StaticRegs -->|"Populates"| Registry
    DynamicLoad -->|"LoadsDynamic"| LoadFunc
    LoadFunc -->|"AddsTo"| Registry
```

**Backend Registration Flow and Code Entities**

Static backends are registered during program initialization inside the `ggml_backend_registry` constructor [src/ggml-backend-reg.cpp:119-174](). Dynamic backends are discovered and loaded via platform-specific dynamic loading functions (`dl_load_library`) [src/ggml-backend-reg.cpp:220-227]().

| Field | Type | Purpose |
|-------|------|---------|
| `reg` | `ggml_backend_reg_t` | Backend registration interface pointer [src/ggml-backend-reg.cpp:111]() |
| `handle` | `dl_handle_ptr` | Dynamic library handle (`nullptr` for static linkage) [src/ggml-backend-reg.cpp:112]() |

Sources: [src/ggml-backend-reg.cpp:106-114](), [src/ggml-backend-reg.cpp:119-174](), [src/ggml-backend-reg.cpp:220-227]()

---

## Compile-Time Backend Selection and Registration

The build system determines which backends are compiled based on CMake configuration options [CMakeLists.txt:151-190](). Static backends are conditionally included via preprocessor definitions [src/ggml-backend-reg.cpp:29-91]().

```mermaid
graph LR
    subgraph "CodeEntitySpace"
        RegCPU["ggml_backend_cpu_reg()"]
        RegCUDA["ggml_backend_cuda_reg()"]
        RegMetal["ggml_backend_metal_reg()"]
        RegVulkan["ggml_backend_vk_reg()"]
        RegSYCL["ggml_backend_sycl_reg()"]
    end
    
    subgraph "NaturalLanguageSpace"
        OptCPU["GGML_CPUOption"]
        OptCUDA["GGML_CUDAOption"]
        OptMetal["GGML_METALOption"]
        OptVulkan["GGML_VULKANOption"]
        OptSYCL["GGML_SYCLOption"]
    end
    
    OptCPU -->|"DefinesGGML_USE_CPU"| RegCPU
    OptCUDA -->|"DefinesGGML_USE_CUDA"| RegCUDA
    OptMetal -->|"DefinesGGML_USE_METAL"| RegMetal
    OptVulkan -->|"DefinesGGML_USE_VULKAN"| RegVulkan
    OptSYCL -->|"DefinesGGML_USE_SYCL"| RegSYCL
```

**Compile-Time Backend Inclusion and Registration**

Backends are registered in a prioritized sequence, where hardware accelerators are initialized before the CPU fallback [src/ggml-backend-reg.cpp:120-173]().

Sources: [CMakeLists.txt:151-190](), [src/ggml-backend-reg.cpp:29-91](), [src/ggml-backend-reg.cpp:120-173]()

---

## Backend Types and Device Enumeration

GGML classifies backend devices into categories reflecting their architectural characteristics [src/ggml-backend-meta.cpp:111-115]().

| Device Type | Enum Symbol | Memory Model | Typical Hardware |
|------------|-------------|--------------|------------------|
| CPU | `GGML_BACKEND_DEVICE_TYPE_CPU` | System RAM | x86, ARM, RISC-V, PowerPC |
| GPU | `GGML_BACKEND_DEVICE_TYPE_GPU` | Dedicated VRAM | NVIDIA, AMD Discrete GPUs |
| Integrated GPU | `GGML_BACKEND_DEVICE_TYPE_IGPU` | Unified System Memory | Apple Silicon, Intel iGPUs |
| Accelerator | `GGML_BACKEND_DEVICE_TYPE_ACCEL` | Specialized / Host | Hexagon DSP, Ascend NPU, BLAS |

Sources: [src/ggml-backend-meta.cpp:111-115](), [src/ggml-backend-reg.cpp:195-218]()

---

## Buffer Type System

Backend buffer types (`ggml_backend_buffer_type_t`) encapsulate memory allocation rules, alignment constraints, and device association [src/ggml-backend-impl.h:17-39](). Tensors can be allocated linearly using functions like `ggml_backend_buft_alloc_buffer` [src/ggml-backend.cpp:39-46]() or via graph allocators (`ggml_gallocr`) [src/ggml-alloc.c:61-92]().

Sources: [src/ggml-backend-impl.h:17-39](), [src/ggml-backend.cpp:39-46](), [src/ggml-alloc.c:61-92]()

---

## Dynamic Backend Loading

When `GGML_BACKEND_DL` is enabled, backends are built as separate shared libraries [CMakeLists.txt:86-87](). The registry validates dynamic libraries by calling `ggml_backend_score()` before initializing them, ensuring that incompatible or unsupported hardware backends are safely ignored [src/ggml-backend-reg.cpp:229-236]().

Sources: [CMakeLists.txt:86-87](), [src/ggml-backend-reg.cpp:213-255]()

---

## Hardware Backend Ecosystem Overview

For detailed documentation on each specific hardware backend, refer to the child pages:

- **[CPU Backend](#3.1)**: Multi-threading, NUMA support, SIMD instruction sets (AVX, AVX512, ARM NEON, SVE, SME), KleidiAI, AMX, and tiled kernels.
- **[CUDA Backend](#3.2)**: NVIDIA device management, memory pools, quantized matrix multiplication (`MMQ`), and FlashAttention implementations (`MMW`, `WMMA`, `TILE`, `VEC`) [src/ggml-cuda/CMakeLists.txt:21-140]().
- **[Vulkan Backend](#3.3)**: Shader compilation pipeline, cooperative matrices, multi-GPU operations, and comprehensive GLSL shader library.
- **[Metal Backend](#3.4)**: Apple Silicon unified memory optimizations, pipeline caching, operation fusion, and multi-threaded command encoding.
- **[SYCL Backend](#3.5)**: Intel OneAPI device management, DNNL integration, and split buffers for multi-GPU execution.
- **[OpenCL Backend](#3.6)**: Adreno GPU optimizations, profiling, and specialized GEMV/GEMM kernels for quantized formats.
- **[CANN Backend](#3.7)**: Huawei Ascend NPU integration, ACLNN operations, NZ format conversion, and ACL Graph Mode.
- **[Hexagon / HTP Backend](#3.8)**: Qualcomm FastRPC session orchestration and DSP-side HTP runtime with HVX/HMX kernels.
- **[Additional Backends](#3.9)**: WebGPU (Dawn/WASM), OpenVINO, RPC distributed execution, VirtGPU, ExecuTorch, zDNN, ZenDNN, and BLAS [src/ggml-backend-reg.cpp:65-91]().

Sources: [src/ggml-backend-reg.cpp:29-91](), [src/ggml-cuda/CMakeLists.txt:21-140](), [CMakeLists.txt:151-190]()

---

