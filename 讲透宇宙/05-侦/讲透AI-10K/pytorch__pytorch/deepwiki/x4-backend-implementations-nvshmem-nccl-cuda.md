<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/pytorch · extra page Backend Implementations: NVSHMEM, NCCL, CUDA · fetched 2026-11-19 -->

# Backend Implementations: NVSHMEM, NCCL, CUDA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [CMakeLists.txt](CMakeLists.txt)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [aten/src/ATen/CMakeLists.txt](aten/src/ATen/CMakeLists.txt)
- [aten/src/ATen/ROCmCKSDPAConfig.h.in](aten/src/ATen/ROCmCKSDPAConfig.h.in)
- [aten/src/ATen/native/transformers/hip/flash_attn/ck/CMakeLists.txt](aten/src/ATen/native/transformers/hip/flash_attn/ck/CMakeLists.txt)
- [aten/src/ATen/native/transformers/hip/flash_attn/ck/fav_v3/CMakeLists.txt](aten/src/ATen/native/transformers/hip/flash_attn/ck/fav_v3/CMakeLists.txt)
- [aten/src/ATen/native/transformers/hip/flash_attn/ck/fav_v3/codegen_compat.py](aten/src/ATen/native/transformers/hip/flash_attn/ck/fav_v3/codegen_compat.py)
- [aten/src/ATen/native/transformers/hip/flash_attn/ck/generate_compat.py](aten/src/ATen/native/transformers/hip/flash_attn/ck/generate_compat.py)
- [aten/src/ATen/native/transformers/hip/flash_attn/ck/launch_kernel_pt.hpp](aten/src/ATen/native/transformers/hip/flash_attn/ck/launch_kernel_pt.hpp)
- [aten/src/ATen/native/transformers/hip/flash_attn/ck/mha_bwd_ck.hip](aten/src/ATen/native/transformers/hip/flash_attn/ck/mha_bwd_ck.hip)
- [aten/src/ATen/native/transformers/hip/flash_attn/ck/mha_fwd_ck.hip](aten/src/ATen/native/transformers/hip/flash_attn/ck/mha_fwd_ck.hip)
- [aten/src/ATen/native/transformers/hip/flash_attn/ck/mha_varlen_bwd_ck.hip](aten/src/ATen/native/transformers/hip/flash_attn/ck/mha_varlen_bwd_ck.hip)
- [aten/src/ATen/native/transformers/hip/flash_attn/ck/mha_varlen_fwd_ck.hip](aten/src/ATen/native/transformers/hip/flash_attn/ck/mha_varlen_fwd_ck.hip)
- [benchmarks/distributed/bench_all_to_all_nd.py](benchmarks/distributed/bench_all_to_all_nd.py)
- [build_variables.bzl](build_variables.bzl)
- [caffe2/CMakeLists.txt](caffe2/CMakeLists.txt)
- [cmake/Dependencies.cmake](cmake/Dependencies.cmake)
- [cmake/EnvVarForwarding.cmake](cmake/EnvVarForwarding.cmake)
- [cmake/External/nccl_ep.cmake](cmake/External/nccl_ep.cmake)
- [cmake/Summary.cmake](cmake/Summary.cmake)
- [cmake/bolt_profiles/README.md](cmake/bolt_profiles/README.md)
- [cmake/bolt_profiles/torch.tar.zst](cmake/bolt_profiles/torch.tar.zst)
- [cmake/public/cuda.cmake](cmake/public/cuda.cmake)
- [cmake/public/utils.cmake](cmake/public/utils.cmake)
- [defs.bzl](defs.bzl)
- [docker.Makefile](docker.Makefile)
- [docs/source/_static/img/pytorch-logo-light.png](docs/source/_static/img/pytorch-logo-light.png)
- [test/distributed/test_ce_colls.py](test/distributed/test_ce_colls.py)
- [test/distributed/test_nccl.py](test/distributed/test_nccl.py)
- [test/distributed/test_nvshmem.py](test/distributed/test_nvshmem.py)
- [test/distributed/test_symmetric_memory.py](test/distributed/test_symmetric_memory.py)
- [test/distributed/test_token_switch.py](test/distributed/test_token_switch.py)
- [torch/CMakeLists.txt](torch/CMakeLists.txt)
- [torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemory-inl.cuh](torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemory-inl.cuh)
- [torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemory.cu](torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemory.cu)
- [torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemory.hpp](torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemory.hpp)
- [torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemoryOps.cu](torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemoryOps.cu)
- [torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemoryTypes.hpp](torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemoryTypes.hpp)
- [torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemoryUtils.cpp](torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemoryUtils.cpp)
- [torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemoryUtils.hpp](torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemoryUtils.hpp)
- [torch/csrc/distributed/c10d/symm_mem/NCCLSymmetricMemory.cu](torch/csrc/distributed/c10d/symm_mem/NCCLSymmetricMemory.cu)
- [torch/csrc/distributed/c10d/symm_mem/NCCLSymmetricMemory.hpp](torch/csrc/distributed/c10d/symm_mem/NCCLSymmetricMemory.hpp)
- [torch/csrc/distributed/c10d/symm_mem/NVSHMEMSymmetricMemory.cpp](torch/csrc/distributed/c10d/symm_mem/NVSHMEMSymmetricMemory.cpp)
- [torch/csrc/distributed/c10d/symm_mem/NVSHMEMSymmetricMemoryKernels.cu](torch/csrc/distributed/c10d/symm_mem/NVSHMEMSymmetricMemoryKernels.cu)
- [torch/csrc/distributed/c10d/symm_mem/NVSHMEMSymmetricMemoryKernels.hpp](torch/csrc/distributed/c10d/symm_mem/NVSHMEMSymmetricMemoryKernels.hpp)
- [torch/csrc/distributed/c10d/symm_mem/SymmetricMemory.cpp](torch/csrc/distributed/c10d/symm_mem/SymmetricMemory.cpp)
- [torch/csrc/distributed/c10d/symm_mem/SymmetricMemory.hpp](torch/csrc/distributed/c10d/symm_mem/SymmetricMemory.hpp)
- [torch/csrc/distributed/c10d/symm_mem/nccl_dev_cap.hpp](torch/csrc/distributed/c10d/symm_mem/nccl_dev_cap.hpp)
- [torch/csrc/distributed/c10d/symm_mem/nccl_ep.cu](torch/csrc/distributed/c10d/symm_mem/nccl_ep.cu)
- [torch/csrc/distributed/c10d/symm_mem/nccl_ep.hpp](torch/csrc/distributed/c10d/symm_mem/nccl_ep.hpp)
- [torch/csrc/distributed/c10d/symm_mem/nccl_ep_pybind.cpp](torch/csrc/distributed/c10d/symm_mem/nccl_ep_pybind.cpp)
- [torch/csrc/distributed/c10d/symm_mem/nccl_extension.cu](torch/csrc/distributed/c10d/symm_mem/nccl_extension.cu)
- [torch/csrc/distributed/c10d/symm_mem/nccl_extension.hpp](torch/csrc/distributed/c10d/symm_mem/nccl_extension.hpp)
- [torch/csrc/distributed/c10d/symm_mem/nvshmem_extension.cu](torch/csrc/distributed/c10d/symm_mem/nvshmem_extension.cu)
- [torch/csrc/distributed/c10d/symm_mem/nvshmem_team_manager.hpp](torch/csrc/distributed/c10d/symm_mem/nvshmem_team_manager.hpp)
- [torch/csrc/distributed/c10d/symm_mem/ops/nccl_all_to_all_nd.cu](torch/csrc/distributed/c10d/symm_mem/ops/nccl_all_to_all_nd.cu)
- [torch/csrc/distributed/c10d/symm_mem/ops/nccl_reduce_scatter_offset.cu](torch/csrc/distributed/c10d/symm_mem/ops/nccl_reduce_scatter_offset.cu)
- [torch/csrc/distributed/c10d/symm_mem/rocshmem_extension.cu](torch/csrc/distributed/c10d/symm_mem/rocshmem_extension.cu)
- [torch/distributed/_symmetric_memory/__init__.py](torch/distributed/_symmetric_memory/__init__.py)
- [torch/distributed/_token_switch.py](torch/distributed/_token_switch.py)
- [torch/utils/hipify/cuda_to_hip_mappings.py](torch/utils/hipify/cuda_to_hip_mappings.py)

</details>



## Purpose and Scope

This document details the three backend implementations for PyTorch's **Symmetric Memory** system: **NVSHMEM**, **NCCL**, and **CUDA**. These backends provide specialized mechanisms for allocating and accessing symmetric memory across distributed GPU devices. Although they share common abstract interfaces, each backend leverages different underlying technologies—NVIDIA NVSHMEM, NCCL communication windows, or CUDA Virtual Memory Management—to enable peer-to-peer (P2P) memory access and support high-bandwidth collective communications. Additionally, this page covers expert-parallel (`nccl_ep`) specialized kernels for Mixture-of-Experts (MoE) routing, performance tradeoffs, and architectural compatibility constraints.

Sources:
- [torch/csrc/distributed/c10d/symm_mem/SymmetricMemory.cpp:1-50]()
- [torch/distributed/_symmetric_memory/__init__.py:1-50]()

---

## Architecture Overview

The symmetric memory subsystem is designed with a pluggable backend architecture, centrally managed by the singleton `AllocatorMap` defined in `SymmetricMemory.cpp`. Backends register their allocator implementations during static initialization, and the active backend can be selected dynamically via the Python API in `torch.distributed._symmetric_memory` [torch/csrc/distributed/c10d/symm_mem/SymmetricMemory.cpp:29-122]().

### Code Entity Relationship: Backend Hierarchy and Core Components

This diagram bridges the conceptual backend names with C++ classes and code artifacts within the codebase:

```mermaid
graph TB
    subgraph "Management & Selection"
        AllocatorMap["AllocatorMap"]
        RegisterAvail["register_availability"]
        SetBackend["set_backend"]
    end
    
    subgraph "Abstract Interfaces"
        SymmMemAllocator["SymmetricMemoryAllocator"]
        SymmMemory["SymmetricMemory"]
    end
    
    subgraph "NVSHMEM Backend"
        NVSHMEMAlloc["NVSHMEMSymmetricMemoryAllocator"]
        NVSHMEMSymm["NVSHMEMSymmetricMemory"]
    end
    
    subgraph "NCCL Backend"
        NCCLAlloc["NCCLSymmetricMemoryAllocator"]
        NCCLSymm["NCCLSymmetricMemory"]
        NCCLDevMgr["NCCLDevCommManager"]
    end
    
    subgraph "CUDA Backend"
        CUDAAlloc["CUDASymmetricMemoryAllocator"]
        CUDASymm["CUDASymmetricMemory"]
        CUDAPeerAlloc["CUDAPeerAllocInfo"]
    end

    AllocatorMap -- "stores allocators" --> SymmMemAllocator
    SetBackend -- "configures backend in" --> AllocatorMap
    
    SymmMemAllocator <|-- NVSHMEMAlloc
    SymmMemAllocator <|-- NCCLAlloc
    SymmMemAllocator <|-- CUDAAlloc
    
    SymmMemory <|-- NVSHMEMSymm
    SymmMemory <|-- NCCLSymm
    SymmMemory <|-- CUDASymm
    
    NVSHMEMAlloc -- "produces handles" --> NVSHMEMSymm
    NCCLAlloc -- "produces handles" --> NCCLSymm
    CUDAAlloc -- "produces handles" --> CUDASymm
```

Sources:
- [torch/csrc/distributed/c10d/symm_mem/SymmetricMemory.cpp:29-122]()

---

## CUDA Backend (Direct Virtual Memory IPC)

The CUDA backend operates via the CUDA Driver API (or HIP equivalent) to create shared virtual memory mappings for peer-to-peer (P2P) access within a node. It serves as the baseline backend that does not require higher-level communication libraries beyond standard CUDA drivers.

### Implementation Details

- **Allocation and Mapping**:  
  Using CUDA Driver API calls such as `cuMemCreate`, `cuMemMap`, and `cuMemSetAccess`, the backend creates a physical memory allocation and maps it into the virtual address space of each participating GPU. Memory handles are shared via IPC handles exchanged using a rendezvous protocol over a `Store` [torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemory.cu:36-73]().

- **Multicast Support**:  
  For CUDA 12.3+ (or equivalent ROCm support), multicast is implemented using `cuMulticastBindMem_`, enabling efficient one-to-many writes executed directly by hardware [torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemory.cu:59-70]().

- **Synchronization via Signal Pads**:  
  The backend implements barrier synchronization and signaling via atomic operations on dedicated "signal pad" memory regions. Kernels wait on and update these pads with `put_signal`, `wait_signal`, and `barrier` operations to coordinate between ranks [torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemory.cu:191-205](). The size of the signal pad can be configured at runtime, which affects allocation granularity [test/distributed/test_symmetric_memory.py:150-182]().

### Data Flow Overview

```mermaid
sequenceDiagram
    participant Rank0 as GPU0_LocalDevice
    participant Rank1 as GPU1_PeerDevice
    participant CUDA as CUDADriverAPI
    
    Rank0->>CUDA: cuMemCreate(size)
    CUDA-->>Rank0: AllocationHandle
    Rank0->>Rank1: ExchangeIPCHandleViaStoreRendezvous
    Rank0->>CUDA: cuMemMap(RemoteHandle)
    CUDA-->>Rank0: MappedMemoryPtr
    
    Rank0->>Rank1: PutSignalAndSyncOnSignalPad
    Rank0->>Rank1: DirectMemoryAccessViaMappedPtr
```

Sources:
- [torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemory.cu:31-107]()
- [test/distributed/test_symmetric_memory.py:130-182]()

---

## NCCL Backend (Communication Windows)

The NCCL backend utilizes **NCCL Communication Windows** (available starting with NCCL 2.27) to establish symmetric memory regions backed by `ncclMemAlloc` and registered via NCCL window APIs.

### Detailed Behavior

- **Allocation:**  
  Memory is allocated as a combined region (`ncclMemAlloc`) including signal pads and data buffers. The `NCCLAllocation` struct manages allocation and deallocation via `ncclMemFree` [torch/csrc/distributed/c10d/symm_mem/NCCLSymmetricMemory.cu:33-74]().

- **Peer Pointers & Device Side Access:**  
  During rendezvous, pointers to remote buffers and signal pads are constructed on the device side using device kernels (e.g., `build_ptr_dev`), assisted by NCCL device-side APIs such as `ncclGetLsaPointer`. This enables kernels to perform remote memory reads/writes via known device pointers [torch/csrc/distributed/c10d/symm_mem/NCCLSymmetricMemory.cu:136-152]().

- **DevComm Management:**  
  `NCCLDevCommManager` manages the mapping from host-side `ncclComm_t` to device-side `ncclDevComm` communicators, which are cached per device and group. This is essential for launching kernels that register with the NCCL device-side API for synchronization and low-level barriers [torch/csrc/distributed/c10d/symm_mem/nccl_devcomm_manager.hpp:18-160]().

### Key Classes and Components

| Component | Description |
|-----------|-------------|
| `NCCLAllocation` | Holds single allocation region with signal pad + buffer; freed by `ncclMemFree`. [torch/csrc/distributed/c10d/symm_mem/NCCLSymmetricMemory.cu:33-74]() |
| `NCCLPeerAllocInfo` | Encapsulates peer information, group name, and buffer pointers; manages device-side pointer arrays. [torch/csrc/distributed/c10d/symm_mem/NCCLSymmetricMemory.cu:156-199]() |
| `NCCLDevCommManager` | Singleton managing mapping from group name to device-side `ncclDevComm`. [torch/csrc/distributed/c10d/symm_mem/nccl_devcomm_manager.hpp:18-160]() |

Sources:
- [torch/csrc/distributed/c10d/symm_mem/NCCLSymmetricMemory.cu:33-205]()
- [torch/csrc/distributed/c10d/symm_mem/nccl_devcomm_manager.hpp:18-160]()

---

## NVSHMEM Backend (One-Sided Communication Library)

The NVSHMEM backend integrates NVIDIA's NVSHMEM library, providing a Partitioned Global Address Space (PGAS) model enabling one-sided RDMA-style operations for fine-grained communication.

### Integration and Usage

- **Backend Registration:**  
  The NVSHMEM allocator registers itself and can be selected dynamically via the Python API by calling `symm_mem.set_backend("NVSHMEM")` [torch/csrc/distributed/c10d/symm_mem/NVSHMEMSymmetricMemory.cpp:1-50]().

- **Device and Group Initialization:**  
  NVSHMEM integrates with PyTorch process groups and device mesh topologies.

- **Symmetric Memory Management:**  
  Allocated symmetric tensors provide remote peer pointers transparently, enabling standard ATen operations such as `copy_()` from remote peers without explicit collective communication calls [torch/csrc/distributed/c10d/symm_mem/NVSHMEMSymmetricMemory.cpp:1-50]().

Sources:
- [torch/csrc/distributed/c10d/symm_mem/NVSHMEMSymmetricMemory.cpp:1-50]()

---

## Expert-Parallel (`nccl_ep`) Kernels and Token Routing

For advanced Mixture-of-Experts (MoE) workloads, PyTorch supports specialized expert-parallel (`nccl_ep`) kernels via the `torch._nccl_ep` extension and token switching utilities [test/distributed/test_token_switch.py:25-44]().

### Token Switch and Dispatch Flow

The token routing subsystem orchestrates token dispatch and combination across expert parallel ranks using specialized NCCL communication primitives.

```mermaid
graph TB
    subgraph "Python API Layer"
        TokenSwitch["TokenSwitchNCCL"]
        CreateRouting["create_routing"]
        Dispatch["dispatch"]
        Combine["combine"]
    end
    
    subgraph "C++ / CUDA Extension Layer"
        ImportEp["_import_nccl_ep"]
        NcclEpCu["nccl_ep.cu"]
        NcclEpPybind["nccl_ep_pybind.cpp"]
    end

    TokenSwitch -- "initializes with pg" --> CreateRouting
    TokenSwitch -- "routes tokens" --> Dispatch
    TokenSwitch -- "combines tokens" --> Combine
    Dispatch -- "invokes" --> NcclEpCu
    Combine -- "invokes" --> NcclEpCu
    ImportEp -- "loads extension" --> NcclEpPybind
```

- **`create_routing()`**: Computes token counts per expert and prepares routing tables based on top-k indices [test/distributed/test_token_switch.py:106]().
- **`dispatch()`**: Sends tokens from source ranks to designated expert ranks based on the routing table using high-performance device communication kernels [test/distributed/test_token_switch.py:140]().
- **`combine()`**: Re-combines expert outputs back to the original token sequence order after local computation [test/distributed/test_token_switch.py:196]().

Sources:
- [test/distributed/test_token_switch.py:65-198]()
- [torch/csrc/distributed/c10d/symm_mem/nccl_ep.cu:1-50]()

---

## Backend Tradeoffs and Compatibility Constraints

### Tradeoffs Comparison

| Feature | CUDA Backend | NCCL Backend | NVSHMEM Backend |
|---------|-------------|-------------|-----------------|
| **Scope** | Intra-node only | Intra-node and Inter-node | Intra-node and Inter-node (RDMA) |
| **External Deps** | CUDA Driver API only | NCCL 2.27+ | NVSHMEM library & bootstrapping |
| **Setup Complexity** | Low | Medium | High |
| **Custom Kernels** | Driver pointers / P2P | NCCL LSA & `ncclDevComm` | PGAS / NVSHMEM primitives |

### Compatibility Constraints

1. **Driver & Runtime Versions**:  
   - CUDA backend requires driver API support (`PYTORCH_C10_DRIVER_API_SUPPORTED`) [torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemory.cu:19-23]().
   - NCCL backend requires NCCL version >= 2.27 and device-side support flags like `NCCL_HAS_SYMMEM_SUPPORT` [torch/csrc/distributed/c10d/symm_mem/NCCLSymmetricMemory.cu:3-30]().
2. **Platform Restrictions**:  
   - Symmetric memory and advanced P2P backends are restricted on unsupported architectures (e.g., certain ROCm builds or older SM architectures without full P2P / multicast capabilities) [test/distributed/test_symmetric_memory.py:107-125]().
   - Expert-parallel extensions require appropriate build flags and runtime dependencies.

Sources:
- [torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemory.cu:19-81]()
- [torch/csrc/distributed/c10d/symm_mem/NCCLSymmetricMemory.cu:1-30]()
- [test/distributed/test_symmetric_memory.py:107-125]()

---

# Summary

PyTorch's distributed symmetric memory subsystem supports interchangeable low-level backends optimized for different communication scenarios:
- The **CUDA backend** offers direct virtual memory-based P2P access within a single node.
- The **NCCL backend** leverages communication windows and device communicators for multi-node capability.
- The **NVSHMEM backend** provides a PGAS one-sided communication model.
- Specialized **Expert-Parallel (`nccl_ep`)** kernels provide high-throughput token routing for MoE workloads.

---

