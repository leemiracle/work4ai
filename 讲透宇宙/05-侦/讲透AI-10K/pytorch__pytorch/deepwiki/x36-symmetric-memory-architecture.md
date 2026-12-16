<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/pytorch · extra page Symmetric Memory Architecture · fetched 2026-11-19 -->

# Symmetric Memory Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/distributed/bench_all_to_all_nd.py](benchmarks/distributed/bench_all_to_all_nd.py)
- [build_variables.bzl](build_variables.bzl)
- [caffe2/CMakeLists.txt](caffe2/CMakeLists.txt)
- [test/distributed/test_ce_colls.py](test/distributed/test_ce_colls.py)
- [test/distributed/test_nccl.py](test/distributed/test_nccl.py)
- [test/distributed/test_nvshmem.py](test/distributed/test_nvshmem.py)
- [test/distributed/test_symmetric_memory.py](test/distributed/test_symmetric_memory.py)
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
- [torch/csrc/distributed/c10d/symm_mem/nccl_extension.cu](torch/csrc/distributed/c10d/symm_mem/nccl_extension.cu)
- [torch/csrc/distributed/c10d/symm_mem/nccl_extension.hpp](torch/csrc/distributed/c10d/symm_mem/nccl_extension.hpp)
- [torch/csrc/distributed/c10d/symm_mem/nvshmem_extension.cu](torch/csrc/distributed/c10d/symm_mem/nvshmem_extension.cu)
- [torch/csrc/distributed/c10d/symm_mem/nvshmem_team_manager.hpp](torch/csrc/distributed/c10d/symm_mem/nvshmem_team_manager.hpp)
- [torch/csrc/distributed/c10d/symm_mem/ops/nccl_all_to_all_nd.cu](torch/csrc/distributed/c10d/symm_mem/ops/nccl_all_to_all_nd.cu)
- [torch/csrc/distributed/c10d/symm_mem/ops/nccl_reduce_scatter_offset.cu](torch/csrc/distributed/c10d/symm_mem/ops/nccl_reduce_scatter_offset.cu)
- [torch/csrc/distributed/c10d/symm_mem/rocshmem_extension.cu](torch/csrc/distributed/c10d/symm_mem/rocshmem_extension.cu)
- [torch/distributed/_symmetric_memory/__init__.py](torch/distributed/_symmetric_memory/__init__.py)
- [torch/utils/hipify/cuda_to_hip_mappings.py](torch/utils/hipify/cuda_to_hip_mappings.py)

</details>



## Purpose and Scope

The symmetric memory architecture in PyTorch provides a high-performance subsystem enabling direct GPU-to-GPU memory access (`P2P`). This allows GPUs in a communication group to access each other's memory through a shared symmetric address space, avoiding costly host-mediated data copies and enabling fine-grained compute-communication fusion. The system exposes abstractions for symmetric memory allocation, coordinated rendezvous protocols to bootstrap peer mappings, signal pad synchronization primitives accessible from device kernels, and specialized high-bandwidth collective operations.

This page details the core C++ classes for symmetric memory, the rendezvous protocol to establish remote-accessible buffers, the signal pad synchronization mechanism, the Python API surface, and implementation details across CUDA, NCCL, and NVSHMEM backends.

Sources: [torch/csrc/distributed/c10d/symm_mem/SymmetricMemory.hpp](), [torch/distributed/_symmetric_memory/__init__.py]()

---

## Core Abstractions

Symmetric memory in PyTorch is implemented within the `c10d::symmetric_memory` namespace and centers around key abstract interfaces and backend-specific subclasses defined in the C++ codebase.

### `SymmetricMemory` (Abstract Interface)
- Represents a handle to a symmetric memory allocation established across a group of peers [torch/csrc/distributed/c10d/symm_mem/SymmetricMemory.hpp]().
- Exposes APIs to retrieve host and device pointer arrays for all peers (`get_buffer_ptrs`, `get_buffer_ptrs_dev`, `get_signal_pad_ptrs`, `get_signal_pad_ptrs_dev`) [torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemory.cu:142-156]().
- Provides hardware multicast queries and multicast pointer retrieval (`has_multicast_support`, `get_multicast_ptr`) [torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemory.cu:162-171]().
- Implements channel-based barrier synchronization primitives for kernel-level coordination (`barrier`) [torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemory.cu:177-203]().

### `SymmetricMemoryAllocator` (Abstract Interface)
- Responsible for allocating symmetric memory regions exposed as tensors [torch/csrc/distributed/c10d/symm_mem/SymmetricMemory.hpp]().
- Implements memory reservation on a given device and group [torch/csrc/distributed/c10d/symm_mem/SymmetricMemory.hpp]().
- Manages the rendezvous phase to collectively coordinate handle exchanges via a `Store` or `ProcessGroup` [torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemory.cu:34-35]().

### Backend Implementations
- **CUDA Backend (`CUDASymmetricMemory`)**: Uses CUDA driver APIs (`cuMemCreate`, `cuMemMap`, `cuMemRelease`) to allocate GPU virtual memory and establish peer mappings. Supports hardware multicast via `cuMulticastBind` [torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemory.cu:48-76]().
- **NCCL Backend (`NCCLSymmetricMemory`)**: Uses NCCL internal memory management (`ncclMemAlloc`, `ncclMemFree`) and Local Shared Address (`LSA`) pointers or compute fabric transports to manage memory windows [torch/csrc/distributed/c10d/symm_mem/NCCLSymmetricMemory.cu:32-73]().
- **NVSHMEM Backend (`NVSHMEMSymmetricMemory`)**: Integrates NVIDIA SHMEM to allocate and expose symmetric memory via NVSHMEM primitives [torch/csrc/distributed/c10d/symm_mem/NVSHMEMSymmetricMemory.cpp]().

### Diagram: Core SymmetricMemory Architecture and Code Entities
```mermaid
classDiagram
    class SymmetricMemory {
        <<abstract>>
        +get_buffer_ptrs() std::vector~void*~
        +get_buffer_ptrs_dev() void**
        +get_signal_pad_ptrs() std::vector~void*~
        +get_signal_pad_ptrs_dev() void**
        +has_multicast_support() bool
        +get_multicast_ptr() void*
        +barrier(channel:int, timeout_ms:int)
    }

    class SymmetricMemoryAllocator {
        <<abstract>>
        +alloc(size_t size, int device_idx, string group_name) void*
    }

    class CUDASymmetricMemory {
        -pai_ c10::intrusive_ptr~CUDAPeerAllocInfo~
        -offset_ size_t
        +get_buffer_ptrs() std::vector~void*~
        +get_signal_pad_ptrs() std::vector~void*~
        +get_multicast_ptr() void*
    }

    class NCCLSymmetricMemory {
        -pai_ c10::intrusive_ptr~NCCLPeerAllocInfo~
        +get_buffer_ptrs() std::vector~void*~
        +has_multicast_support() bool
        +get_multicast_ptr() void*
    }

    class AllocatorMap {
        +get() AllocatorMap&
        +register_allocator(DeviceType, intrusive_ptr~SymmetricMemoryAllocator~)
        +get_allocator(DeviceType) intrusive_ptr~SymmetricMemoryAllocator~
    }

    SymmetricMemory <|-- CUDASymmetricMemory
    SymmetricMemory <|-- NCCLSymmetricMemory
    AllocatorMap --> SymmetricMemoryAllocator : "manages"
```
Sources: [torch/csrc/distributed/c10d/symm_mem/SymmetricMemory.hpp](), [torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemory.cu:130-175](), [torch/csrc/distributed/c10d/symm_mem/NCCLSymmetricMemory.cu:32-73]()

---

## Memory Layout and Signal Pads

Symmetric memory allocations are structured into two primary regions: a **Signal Pad Region** used for inter-rank synchronization and signaling, followed by the **Data Buffer Region**.

- **Signal Pad**: An array of atomic flags acting as synchronization slots [torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemory.cu:90-123]().
- **Channels**: The signal pad is logically partitioned into channels, where each channel allocates synchronization slots mapped across the `world_size` [torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemory.cu:177-185]().

### Diagram: Signal Pad Addressing and Synchronization Flow
```mermaid
flowchart TD
    subgraph SignalPad["Signal Pad Array"]
        CH0["Channel 0 slots (size = world_size)"]
        CH1["Channel 1 slots (size = world_size)"]
    end

    rank_j["rank j Signal"] -->|"Index = world_size * channel + rank"| target_slot["Signal Pad Slot"]
    target_slot -->|"Monitored by"| wait_kernel["nccl_wait_for_signal"]

    subgraph KernelLogic["Device Kernel Execution"]
        wait_kernel -->|"Spin-wait via atomic"| sig_ptr["signal_pad_ptrs"]
        put_kernel["lsa_put_signal_kernel"] -->|"atomicExch"| target_slot
    end
```
Sources: [torch/csrc/distributed/c10d/symm_mem/nccl_extension.cu:104-161](), [torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemory.cu:177-203]()

---

## Rendezvous Protocol and Memory Lifecycle

The establishment of symmetric memory regions involves a two-phase protocol managed via C++ utilities and Python wrappers:

1. **Local Allocation**: Each rank allocates a symmetric-backed tensor locally. The CUDA driver API uses virtual memory management (`cuMemCreate`, `cuMemMap`) [torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemory.cu:48-76](), while NCCL uses `ncclMemAlloc` with an offset following the signal pad [torch/csrc/distributed/c10d/symm_mem/NCCLSymmetricMemory.cu:32-73]().
2. **Collective Rendezvous**: Ranks exchange memory handles through a `c10d::Store` using the `StoreExchange` helper class [torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemoryUtils.hpp:138-179](), or via process group all-gather/broadcast routines [torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemoryUtils.hpp:35-56](). Once handles are exchanged, remote buffers are mapped into local virtual address spaces [torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemory.cu:78-123]().

### Persistent Allocation Caching
To optimize repeated allocations in compiler backends (such as PyTorch Inductor), allocations are cached via `empty_strided_p2p_persistent` to prevent frequent re-mapping overhead and guarantee stable addresses across graph executions [torch/csrc/distributed/c10d/symm_mem/SymmetricMemory.hpp]().

Sources: [torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemory.cu:33-76](), [torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemoryUtils.hpp:35-179](), [torch/csrc/script/SymmetricMemory.hpp]()

---

## Python API Surface

The Python API surface for symmetric memory is exposed under `torch.distributed._symmetric_memory`:

- `empty(size, dtype, device)` / `empty_strided(...)`: Allocates symmetric memory-backed tensors [test/distributed/test_symmetric_memory.py:128]().
- `rendezvous(tensor, group_name)`: Exchanges peer handles and returns a `_SymmetricMemory` instance [torch/distributed/_symmetric_memory/__init__.py:150]().
- `is_symm_mem_tensor(tensor)`: Validates whether a tensor is backed by symmetric memory [test/distributed/test_symmetric_memory.py:121]().
- `get_signal_pad_size()` / `set_signal_pad_size(size)`: Inspects and configures the synchronization pad size [test/distributed/test_symmetric_memory.py:159-178]().
- `get_backend(device)`: Queries the active backend implementation (e.g. `CUDA`, `NCCL`, `NVSHMEM`) [test/distributed/test_symmetric_memory.py:136]().

Sources: [torch/distributed/_symmetric_memory/__init__.py](), [test/distributed/test_symmetric_memory.py:118-185]()

---

## Implementation Details and Optimized Kernels

### CUDA and NCCL Backends
- **`CUDASymmetricMemory`**: Uses low-level driver APIs to manage virtual allocations and `CUDAPeerAllocInfo` structures holding host and device pointer arrays [torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemory.cu:78-123]().
- **`NCCLSymmetricMemory`**: Uses `ncclMemAlloc` and queries local shared address pointers or CFT handles [torch/csrc/distributed/c10d/symm_mem/NCCLSymmetricMemory.cu:32-73](). It integrates with `NCCLDevCommManager` for communicator management [torch/csrc/distributed/c10d/symm_mem/NCCLSymmetricMemory.cu:169-172]().

### Specialized Kernels
- **`lsa_put_signal_kernel` / `nccl_wait_for_signal_kernel`**: Implemented using atomic compare-and-swap (`cas`) and `atomicExch` operations over system-scoped atomic references across signal pads [torch/csrc/distributed/c10d/symm_mem/nccl_extension.cu:104-161]().

### Summary of Key Files

| File Path | Role / Subsystem |
| :--- | :--- |
| `torch/csrc/distributed/c10d/symm_mem/SymmetricMemory.hpp` | Abstract base definitions for `SymmetricMemory` and `SymmetricMemoryAllocator` |
| `torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemory.cu` | CUDA driver API backend, peer allocations, and multicast handling |
| `torch/csrc/distributed/c10d/symm_mem/NCCLSymmetricMemory.cu` | NCCL symmetric memory backend using `ncclMemAlloc` and LSA windows |
| `torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemory-inl.cuh` | Device-side synchronization primitives, CAS wrappers, and barrier kernels |
| `torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemoryUtils.cpp` | Rendezvous utility functions, socket IPC, and store exchanges |
| `torch/distributed/_symmetric_memory/__init__.py` | Python frontend API surface for symmetric memory and workspaces |
| `test/distributed/test_symmetric_memory.py` | Comprehensive test suite for symmetric memory and backend functions |

Sources: [torch/csrc/distributed/c10d/symm_mem/SymmetricMemory.hpp](), [torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemory.cu](), [torch/csrc/distributed/c10d/symm_mem/NCCLSymmetricMemory.cu](), [torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemory-inl.cuh](), [torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemoryUtils.cpp](), [torch/distributed/_symmetric_memory/__init__.py](), [test/distributed/test_symmetric_memory.py]()

---

