<!-- source: DeepWiki mcp.deepwiki.com · repo LostRuins/koboldcpp · page 5 Hardware Acceleration · fetched 2026-11-19 -->

# Hardware Acceleration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/include/ggml-alloc.h](ggml/include/ggml-alloc.h)
- [ggml/include/ggml-backend.h](ggml/include/ggml-backend.h)
- [ggml/include/ggml-rpc.h](ggml/include/ggml-rpc.h)
- [ggml/src/ggml-backend-impl.h](ggml/src/ggml-backend-impl.h)
- [ggml/src/ggml-backend-meta.cpp](ggml/src/ggml-backend-meta.cpp)
- [ggml/src/ggml-backend.cpp](ggml/src/ggml-backend.cpp)
- [ggml/src/ggml-rpc/ggml-rpc.cpp](ggml/src/ggml-rpc/ggml-rpc.cpp)
- [tools/rpc/rpc-server.cpp](tools/rpc/rpc-server.cpp)

</details>



This page provides an overview of the hardware acceleration system in KoboldCpp, which leverages the GGML backend architecture (`ggml_backend_t`) to execute model inference across CPUs, NVIDIA GPUs, AMD GPUs, Apple Silicon, and cross-platform GPU APIs. The acceleration layer abstracts hardware-specific compute kernels, device memory management, and multi-device scheduling behind unified APIs.

For detailed information on specific hardware backends and configuration, refer to the child pages:
- Backend Selection and Configuration: [Backend Selection and Configuration](#5.1)
- CPU Backend Implementation: [CPU Backend Implementation](#5.2)
- CUDA Backend (NVIDIA GPUs): [CUDA Backend (NVIDIA GPUs)](#5.3)
- Vulkan Backend (Cross-Platform GPU): [Vulkan Backend (Cross-Platform GPU)](#5.4)
- Metal Backend (Apple Silicon): [Metal Backend (Apple Silicon)](#5.5)
- HIP Backend (AMD GPUs): [HIP Backend (AMD GPUs)](#5.6)
- Multi-GPU, RPC and Split Buffers: [Multi-GPU, RPC and Split Buffers](#5.7)

---

## Backend Abstraction Architecture

The GGML backend subsystem decouples model graph evaluation from underlying hardware implementations. The core abstraction consists of backend device registries (`ggml_backend_reg_t`), backend instances (`ggml_backend_t`), and operation interfaces (`ggml_backend_i`) defined in `ggml-backend.h` and `ggml-backend-impl.h`.

```mermaid
graph TB
    subgraph "Application_Layer"
        APP["koboldcpp.py"]
        EXPOSE["expose.cpp"]
    end
    
    subgraph "Backend_Registry"
        REG["ggml_backend_reg_t"]
        DEV["ggml_backend_dev_t"]
    end
    
    subgraph "Compute_Backends"
        CPU["ggml_backend_t (CPU)"]
        CUDA["ggml_backend_t (CUDA)"]
        VULKAN["ggml_backend_t (Vulkan)"]
        METAL["ggml_backend_t (Metal)"]
        RPC["ggml_backend_t (RPC)"]
    end
    
    APP --> EXPOSE
    EXPOSE --> REG
    REG --> DEV
    DEV --> CPU
    DEV --> CUDA
    DEV --> VULKAN
    DEV --> METAL
    DEV --> RPC
```
**Backend Registry and Device Routing Flow**
*Sources: [ggml/include/ggml-backend.h:27-30](), [ggml/src/ggml-backend.cpp:11-30]() *

Each backend implements the `ggml_backend_i` function table structure, which exposes hooks for graph execution (`ggml_backend_graph_compute`), asynchronous tensor copies (`ggml_backend_tensor_get_async`), and synchronization (`ggml_backend_synchronize`) [ggml/src/ggml-backend-impl.h:121-144]().

---

## Buffer Types and Memory Management

Memory allocation for weights and compute activations is mediated through backend buffer types (`ggml_backend_buffer_type_t`) and concrete buffer instances (`ggml_backend_buffer_t`) [ggml/include/ggml-backend.h:24-25](). 

- **Buffer Types (`ggml_backend_buffer_type_t`)**: Encapsulate hardware-specific memory allocators via `ggml_backend_buffer_type_i`, determining alignment rules (`ggml_backend_buft_get_alignment`) and maximum allocation sizes (`ggml_backend_buft_get_max_size`) [ggml/src/ggml-backend-impl.h:17-29]().
- **Buffer Instances (`ggml_backend_buffer_t`)**: Represent allocated memory blocks on host or device RAM, supporting usage classification (`ggml_backend_buffer_set_usage`) such as `GGML_BACKEND_BUFFER_USAGE_WEIGHTS` or `GGML_BACKEND_BUFFER_USAGE_COMPUTE` [ggml/include/ggml-backend.h:49-67]().
- **Allocators (`ggml_tallocr` and `ggml_gallocr_t`)**: Provide linear tensor allocation within contexts and graph-level topological memory planning to minimize fragmentation during inference [ggml/include/ggml-alloc.h:14-46]().

```mermaid
graph TD
    subgraph "Buffer_Abstractions"
        BUFT["ggml_backend_buffer_type_t"]
        BUF["ggml_backend_buffer_t"]
    end
    
    subgraph "Allocators"
        TALLOC["struct ggml_tallocr"]
        GALLOC["ggml_gallocr_t"]
    end
    
    subgraph "Operations"
        ALLOC_BUF["ggml_backend_buft_alloc_buffer()"]
        INIT_TENS["ggml_backend_buffer_init_tensor()"]
        ALLOC_GRAPH["ggml_gallocr_alloc_graph()"]
    end

    BUFT --> ALLOC_BUF
    ALLOC_BUF --> BUF
    BUF --> INIT_TENS
    BUF --> TALLOC
    TALLOC --> ALLOC_GRAPH
    GALLOC --> ALLOC_GRAPH
```
**Buffer Allocation and Graph Planning Pipeline**
*Sources: [ggml/src/ggml-backend.cpp:34-110](), [ggml/include/ggml-alloc.h:21-48]() *

---

## Hardware Backend Summary

KoboldCpp incorporates multiple acceleration targets managed through unified runtime registration:

1. **CPU Backend**: Utilizes multi-threaded execution pools (`ggml_threadpool`), NUMA-aware memory placement, and SIMD optimizations (AVX2, AVX512, ARM NEON). See [CPU Backend Implementation](#5.2).
2. **CUDA Backend (`--usecuda`)**: NVIDIA GPU acceleration featuring custom GEMM kernels (MMQ), tensor core utilization (MMA), and memory pooling. See [CUDA Backend (NVIDIA GPUs)](#5.3).
3. **Vulkan Backend (`--usevulkan`)**: Cross-platform SPIR-V shader execution supporting cooperative matrices and flash attention across vendors. See [Vulkan Backend (Cross-Platform GPU)](#5.4).
4. **Metal Backend (`--usemetal`)**: Apple Silicon integration leveraging Unified Memory Architecture and simdgroup matrix instructions. See [Metal Backend (Apple Silicon)](#5.5).
5. **HIP Backend (`--usehip`)**: AMD ROCm backend supporting RDNA and CDNA architectures via MFMA/WMMA kernels sharing headers with CUDA. See [HIP Backend (AMD GPUs)](#5.6).
6. **RPC & Distributed Backend**: Enables remote execution and multi-GPU tensor splitting across network nodes via `ggml_backend_rpc_init()` and `tools/rpc/rpc-server.cpp` [ggml/include/ggml-rpc.h:20](), [tools/rpc/rpc-server.cpp:173-195](). See [Multi-GPU, RPC and Split Buffers](#5.7).

---

## Sources
- [ggml/include/ggml-backend.h]()
- [ggml/include/ggml-alloc.h]()
- [ggml/include/ggml-rpc.h]()
- [ggml/src/ggml-backend.cpp]()
- [ggml/src/ggml-backend-impl.h]()
- [ggml/src/ggml-backend-meta.cpp]()
- [ggml/src/ggml-rpc/ggml-rpc.cpp]()
- [tools/rpc/rpc-server.cpp]()

---

