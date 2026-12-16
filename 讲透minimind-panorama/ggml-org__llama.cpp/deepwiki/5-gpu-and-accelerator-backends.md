<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/llama.cpp · page 5 GPU and Accelerator Backends · fetched 2026-11-26 -->

# GPU and Accelerator Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ops.md](docs/ops.md)
- [docs/ops/SYCL.csv](docs/ops/SYCL.csv)
- [docs/ops/Vulkan.csv](docs/ops/Vulkan.csv)
- [ggml/include/ggml-backend.h](ggml/include/ggml-backend.h)
- [ggml/src/ggml-backend-impl.h](ggml/src/ggml-backend-impl.h)
- [ggml/src/ggml-backend-meta.cpp](ggml/src/ggml-backend-meta.cpp)
- [ggml/src/ggml-backend.cpp](ggml/src/ggml-backend.cpp)
- [ggml/src/ggml-sycl/backend.hpp](ggml/src/ggml-sycl/backend.hpp)
- [ggml/src/ggml-sycl/binbcast.cpp](ggml/src/ggml-sycl/binbcast.cpp)
- [ggml/src/ggml-sycl/binbcast.hpp](ggml/src/ggml-sycl/binbcast.hpp)
- [ggml/src/ggml-sycl/concat.cpp](ggml/src/ggml-sycl/concat.cpp)
- [ggml/src/ggml-sycl/conv.cpp](ggml/src/ggml-sycl/conv.cpp)
- [ggml/src/ggml-sycl/element_wise.cpp](ggml/src/ggml-sycl/element_wise.cpp)
- [ggml/src/ggml-sycl/element_wise.hpp](ggml/src/ggml-sycl/element_wise.hpp)
- [ggml/src/ggml-sycl/gla.cpp](ggml/src/ggml-sycl/gla.cpp)
- [ggml/src/ggml-sycl/presets.hpp](ggml/src/ggml-sycl/presets.hpp)
- [ggml/src/ggml-sycl/set.cpp](ggml/src/ggml-sycl/set.cpp)
- [ggml/src/ggml-sycl/set.hpp](ggml/src/ggml-sycl/set.hpp)
- [ggml/src/ggml-sycl/tsembd.cpp](ggml/src/ggml-sycl/tsembd.cpp)
- [ggml/src/ggml-vulkan/vulkan-shaders/top_k_mask.comp](ggml/src/ggml-vulkan/vulkan-shaders/top_k_mask.comp)

</details>



## Overview

GPU and accelerator backends in `llama.cpp` (powered by the underlying `ggml` tensor library) provide hardware-accelerated computation essential for efficient large language model (LLM) inference. These backends offload computationally intensive operations such as matrix multiplications, attention computations, and quantization processing from the CPU to specialized devices. This offloading substantially improves performance, reducing inference latency and enabling support for larger models or increased throughput.

The `ggml` subsystem implements a unified backend interface facilitating device discovery, memory management, data transfers, and execution scheduling of compute graphs (`[ggml/include/ggml-backend.h:23-43]()`). This abstraction supports a wide range of hardware including NVIDIA CUDA GPUs, Apple Silicon GPUs via Metal, Vulkan-compatible GPUs on multiple platforms, Intel GPUs via SYCL/oneAPI, AMD ROCm GPUs, Huawei CANN and other specialized accelerators, as well as networked remote execution through RPC (`[tools/rpc/rpc-server.cpp:159-176]()`).

This page provides a high-level overview of the various GPU and accelerator backends integrated within `llama.cpp`, explaining their roles and how they relate within the backend plugin architecture. Technical and implementation details, kernel designs, and tuning parameters reside in the dedicated child pages linked below.

Sources: [ggml/src/ggml-backend.cpp:1-46](), [ggml/include/ggml-backend.h:1-32](), [tools/rpc/rpc-server.cpp:159-176]()

---

## Available GPU and Accelerator Backends

`llama.cpp` uses the `ggml` backend plugin system, where each backend implements consistent interfaces managing buffer types, memory allocation, tensor data operations, and execution plans. This design enables interchangeable backend usage without modifications to the inference logic (`[ggml/src/ggml-backend-impl.h:17-35]()`).

### Major Supported Backends:

- **CUDA Backend (NVIDIA)** — CUDA architecture, mmq/mmf/mmvq/mmvf kernels, Flash Attention, copy/rope/ssm kernels, CUDA graphs, arch configs.
  For details, see [CUDA Backend (NVIDIA)](#5.1).

- **Metal Backend (Apple)** — Metal backend for Apple Silicon: MSL shaders, buffers, residency sets, tuning, kernel pipeline.
  For details, see [Metal Backend (Apple)](#5.2).

- **Vulkan Backend (Cross-Platform)** — Vulkan runtime, GLSL→SPIR-V shader generation, coopmat, Flash Attention and op shaders.
  For details, see [Vulkan Backend (Cross-Platform)](#5.3).

- **SYCL Backend (Intel)** — SYCL/oneAPI backend, DNNL acceleration, kernels for norm/rope/mmvq/softmax/fattn.
  For details, see [SYCL Backend (Intel)](#5.4).

- **HIP, CANN, and Other Backends** — HIP/ROCm, CANN, MUSA, OpenCL, WebGPU, RPC, Hexagon, zDNN/ZenDNN, OpenVINO, VirtGPU, BLAS, ExecuTorch.
  For details, see [HIP, CANN, and Other Backends](#5.5).

- **RPC Backend (Remote Execution)** — Network-based remote execution of tensor operations using `ggml_backend_rpc_init` and `ggml_backend_rpc_buffer_type` (`[ggml/include/ggml-rpc.h:20-23]()`), supporting TCP and RDMA transports for distributed inference.

---

### Backend Registration and Device Initialization Diagram

```mermaid
graph TD
  subgraph "Backend Registration Space"
    REG["ggml_backend_reg_t (ggml-backend-reg.cpp)"]
    RPC_REG["ggml_backend_rpc_reg() (ggml-rpc.h)"]
    RPC_ADD_SERVER["ggml_backend_rpc_add_server() (ggml-rpc.h)"]
  end

  subgraph "Device Initialization Space"
    CUDA_INIT["ggml_backend_cuda_init (ggml-cuda.cu)"]
    RPC_INIT["ggml_backend_rpc_init (ggml-rpc.h)"]
    METAL_INIT["ggml_backend_metal_init (ggml-metal.cpp)"]
    VULKAN_INIT["ggml_backend_vulkan_init (ggml-vulkan.cpp)"]
    SYCL_INIT["ggml_backend_sycl_init (ggml-sycl.cpp)"]
  end

  subgraph "Buffer Types Space"
    BUFT["ggml_backend_buffer_type_t (ggml-backend.h)"]
    BUF["ggml_backend_buffer_t (ggml-backend.h)"]
  end

  REG -->|DiscoversAndRegisters| CUDA_INIT
  REG -->|DiscoversAndRegisters| METAL_INIT
  REG -->|DiscoversAndRegisters| VULKAN_INIT
  REG -->|DiscoversAndRegisters| SYCL_INIT
  RPC_REG -->|Registers| RPC_INIT
  RPC_ADD_SERVER -->|Registers Remote Server| RPC_INIT

  CUDA_INIT -->|Creates Buffer Types| BUFT
  RPC_INIT -->|Wraps and Creates Buffer Types| BUFT
  METAL_INIT -->|Creates Buffer Types| BUFT
  VULKAN_INIT -->|Creates Buffer Types| BUFT
  SYCL_INIT -->|Creates Buffer Types| BUFT

  BUFT -->|Allocates Buffers| BUF
```

Sources:  
[ggml/include/ggml-backend.h:23-43](), [ggml/src/ggml-backend-impl.h:17-35](), [ggml/src/ggml-backend.cpp:32-46](), [ggml/include/ggml-rpc.h:17-32]()

---

## Backend Architecture and Execution Model

The backend subsystem in `ggml` defines two core interface layers to abstract hardware details while enabling flexible backend implementations (`[ggml/src/ggml-backend-impl.h:17-129]()`):

- **Buffer Type Interface (`ggml_backend_buffer_type_i`)**  
  Specifies methods for buffer allocation, alignment, maximum size, and tensor data size calculations. Buffer types represent backend-specific memory pools or regions suited for tensors (`[ggml/src/ggml-backend-impl.h:17-33]()`). The default implementation for `alloc_buffer_n` and `get_alloc_size_n` handles allocating a list of tensors into one or more buffers, respecting alignment and maximum size constraints (`[ggml/src/ggml-backend.cpp:93-170]()`).

- **Backend Interface (`ggml_backend_i`)**  
  Main abstraction for backend device execution, exposing methods for device information, asynchronous tensor data transfers, graph plan creation and execution, buffer management, and synchronization (`[ggml/src/ggml-backend-impl.h:121-129]()`).

Backends implement their own buffer types and buffers to manage memory layouts optimized for the target hardware. Tensor data operations include asynchronous set/get and 2D copies to overlap data transfer with computation (`[ggml/include/ggml-backend.h:86-97]()`). Execution happens through backend-specific graph plans that optimize memory usage and scheduling of kernels (`[ggml/include/ggml-backend.h:98-106]()`).

A special **meta backend** aggregates multiple simple devices (`ggml_backend_meta_device_context`), transparently combining their memory and compute resources to enable multi-device or hybrid execution strategies (`[ggml/src/ggml-backend-meta.cpp:54-110]()`).

---

### Backend Core Interface Diagram

```mermaid
graph TD
  subgraph "Graph and Compute Layer Space"
    CGRAPH["struct ggml_cgraph (ggml.h)"]
    EXEC["enum ggml_status ggml_backend_graph_compute (ggml-backend.h)"]
  end

  subgraph "Backend Abstract Interfaces Space"
    BACKEND_I["struct ggml_backend_i (ggml-backend-impl.h)"]
    BUFT_I["struct ggml_backend_buffer_type_i (ggml-backend-impl.h)"]
    BUF_I["struct ggml_backend_buffer_i (ggml-backend-impl.h)"]
  end

  subgraph "Concrete Backend Implementations Space"
    META_DEV_CTX["struct ggml_backend_meta_device_context (ggml-backend-meta.cpp)"]
    CUDA_BUFT["ggml_backend_cuda_buffer_type (ggml-cuda.cu)"]
    METAL_BUFT["ggml_backend_metal_buffer_type (ggml-metal.cpp)"]
    VULKAN_BUFT["ggml_backend_vk_buffer_type (ggml-vulkan.cpp)"]
    SYCL_BUFT["ggml_backend_sycl_buffer_type (ggml-sycl.cpp)"]
  end

  CGRAPH -->|Graph to Execute| EXEC
  EXEC -->|Triggers Execution on| BACKEND_I
  BACKEND_I -->|Implements Buffer Type Interface| BUFT_I
  BACKEND_I -->|Implements Buffer Interface| BUF_I

  BACKEND_I -->|Aggregates Multiple Devices| META_DEV_CTX
  BACKEND_I -->|Executes CUDA-specific Buffers| CUDA_BUFT
  BACKEND_I -->|Executes Metal-specific Buffers| METAL_BUFT
  BACKEND_I -->|Executes Vulkan-specific Buffers| VULKAN_BUFT
  BACKEND_I -->|Executes SYCL-specific Buffers| SYCL_BUFT
```

Sources:  
[ggml/include/ggml-backend.h:98-106](), [ggml/src/ggml-backend-impl.h:17-129](), [ggml/src/ggml-backend-meta.cpp:54-110]()

---

## Backend Testing and Validation

Cross-backend correctness and performance validation are critical to ensure consistent inference results and competitive efficiency across diverse hardware targets. The testing framework exercises tensor operations and verifies numerical accuracy against reference implementations (`[ggml/include/ggml-backend.h:70-97]()`).

For details, see [Backend Testing and Validation](#5.6).

Sources: [ggml/include/ggml-backend.h:70-97]()

---

## Links to Child Pages

- **[CUDA Backend (NVIDIA)](#5.1)** — CUDA architecture, mmq/mmf/mmvq/mmvf kernels, Flash Attention, copy/rope/ssm kernels, CUDA graphs, arch configs.
- **[Metal Backend (Apple)](#5.2)** — Metal backend for Apple Silicon: MSL shaders, buffers, residency sets, tuning, kernel pipeline.
- **[Vulkan Backend (Cross-Platform)](#5.3)** — Vulkan runtime, GLSL→SPIR-V shader generation, coopmat, Flash Attention and op shaders, debug tooling.
- **[SYCL Backend (Intel)](#5.4)** — SYCL/oneAPI backend, DNNL acceleration, kernels for norm/rope/mmvq/softmax/fattn, build scripts.
- **[HIP, CANN, and Other Backends](#5.5)** — HIP/ROCm, CANN, MUSA, OpenCL, WebGPU, RPC, Hexagon/Snapdragon, zDNN/ZenDNN, OpenVINO, VirtGPU, BLAS, ExecuTorch.
- **[Backend Testing and Validation](#5.6)** — test-backend-ops framework, cross-backend correctness, benchmarking, docs/ops CSVs, benches/ results.

---

## Appendix: Key Code Files for Backend Development

| Area | Field / Code Entity | File Path & Lines |
| :-------------------- | :--------------------------------------- | :--------------------------------------- |
| Backend Public API | `ggml_backend_buffer_type_t`, `ggml_backend_t` | [ggml/include/ggml-backend.h:1-113]() |
| Backend Internal Interface | `ggml_backend_buffer_type_i`, `ggml_backend_buffer_i` | [ggml/src/ggml-backend-impl.h:1-129]() |
| Backend Implementation Base | `ggml_backend_buft_alloc_buffer_n_default` | [ggml/src/ggml-backend.cpp:1-194]() |
| RPC Header | `ggml_backend_rpc_init` | [ggml/include/ggml-rpc.h:1-35]() |
| Meta Backend Device | `ggml_backend_meta_device_context` | [ggml/src/ggml-backend-meta.cpp:1-167]() |

Sources:  
[ggml/include/ggml-backend.h:1-113](), [ggml/src/ggml-backend-impl.h:1-129](), [ggml/src/ggml-backend.cpp:1-194](), [ggml/include/ggml-rpc.h:1-35](), [ggml/src/ggml-backend-meta.cpp:1-167]()

---

