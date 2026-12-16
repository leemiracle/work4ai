<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/BladeDISC · page 5 Runtime System · fetched 2026-11-17 -->

# Runtime System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pytorch113_gpu.yml](.github/workflows/pytorch113_gpu.yml)
- [pytorch_blade/tests/disc/pdl/pdll_files/cpu/dequant_gemm_quant.pdll](pytorch_blade/tests/disc/pdl/pdll_files/cpu/dequant_gemm_quant.pdll)
- [tao_compiler/mlir/disc/transforms/disc_collective_ops_rewriter.cc](tao_compiler/mlir/disc/transforms/disc_collective_ops_rewriter.cc)
- [tao_compiler/mlir/disc/transforms/disc_op_schedule.cc](tao_compiler/mlir/disc/transforms/disc_op_schedule.cc)
- [tao_compiler/mlir/disc/transforms/mhlo_placer.cc](tao_compiler/mlir/disc/transforms/mhlo_placer.cc)
- [tao_compiler/mlir/disc/transforms/tests/disc-async-collective-ops-rewriter.mlir](tao_compiler/mlir/disc/transforms/tests/disc-async-collective-ops-rewriter.mlir)
- [tao_compiler/mlir/disc/transforms/tests/disc-collective-ops-rewriter.mlir](tao_compiler/mlir/disc/transforms/tests/disc-collective-ops-rewriter.mlir)
- [tao_compiler/mlir/ral/collective.cu.cc](tao_compiler/mlir/ral/collective.cu.cc)
- [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.cc](tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.cc)
- [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.h](tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.h)
- [tao_compiler/mlir/ral/context/common_context_impl_cuda.cc](tao_compiler/mlir/ral/context/common_context_impl_cuda.cc)
- [third_party/bazel/acl/acl_gemm_hybrid_indirect.patch](third_party/bazel/acl/acl_gemm_hybrid_indirect.patch)

</details>



The Runtime System provides the execution infrastructure for BladeDISC, implementing a hardware-agnostic Runtime Abstraction Layer (RAL) that manages execution contexts, memory allocation, and device-specific operations across CPU, GPU, and specialized accelerators. This system serves as the bridge between compiled code and actual hardware execution.

For information about the compilation pipeline that generates code executed by this runtime, see [Core Compiler (DISC)](#2). For details about optimization strategies applied during compilation, see [Optimization Engine](#4).

## Runtime Abstraction Layer Architecture

The RAL provides a unified interface for executing operations across different hardware backends through a hierarchical context system and driver-based architecture.

```mermaid
graph TB
    subgraph "Application Layer"
        APP["Compiled Model Execution"]
    end
    
    subgraph "RAL Core"
        CTX["BaseContext"]
        EXEC["ExecutionContext"]
        DRIVERS["Driver Registry"]
    end
    
    subgraph "Backend Drivers"
        CPU_DRV["cpu::CPUDriver"]
        GPU_DRV["gpu::GPUDriver"]
    end
    
    subgraph "Hardware Contexts"
        CPU_CTX["BaseCpuExecutionContext"]
        CUDA_CTX["BaseCudaExecutionContext"]
    end
    
    subgraph "Device Operations"
        CPU_OPS["CPU Kernels"]
        CUDA_OPS["CUDA Kernels<br/>cuLaunchKernel"]
        MEM_OPS["Memory Operations<br/>cuMemAlloc/cuMemcpy"]
        STREAM_OPS["Stream Operations<br/>cuStreamSynchronize"]
    end
    
    APP --> CTX
    CTX --> EXEC
    EXEC --> DRIVERS
    DRIVERS --> CPU_DRV
    DRIVERS --> GPU_DRV
    
    CPU_DRV --> CPU_CTX
    GPU_DRV --> CUDA_CTX
    
    CPU_CTX --> CPU_OPS
    CUDA_CTX --> CUDA_OPS
    CUDA_CTX --> MEM_OPS
    CUDA_CTX --> STREAM_OPS
```

**Sources:** [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.h:64-83](), [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.cc:168-202]()

## Context Hierarchy and Execution Model

The runtime system uses a two-level context hierarchy: `BaseContext` for resource management and `ExecutionContext` for operation execution.

```mermaid
graph TD
    subgraph "Context Lifecycle"
        BC["BaseContext<br/>- Resource Management<br/>- Driver Registry<br/>- Global State"]
        
        subgraph "Execution Contexts"
            EC1["ExecutionContext #1<br/>- Memory Tracking<br/>- Stream Management"]
            EC2["ExecutionContext #2<br/>- Memory Tracking<br/>- Stream Management"]
        end
        
        subgraph "CUDA Implementation"
            BCUDA["BaseCudaExecutionContext<br/>- device_ptr_map<br/>- async_pair_tokens<br/>- getNcclComm()"]
        end
        
        subgraph "Context State"
            STATE["BaseCudaContextState<br/>- GpuStreamHandle stream<br/>- ncclComm_t nccl_comm<br/>- gpu_allocator<br/>- blobs/kernels cache"]
        end
    end
    
    BC --> EC1
    BC --> EC2
    EC1 -.-> BCUDA
    EC2 -.-> BCUDA
    BCUDA --> STATE
    
    subgraph "Resource Management"
        ALLOC["ral_base_cuda_alloc"]
        DEALLOC["ral_base_cuda_dealloc"]
        LAUNCH["ral_base_cuda_launch"]
        SYNC["ral_base_cuda_sync_on_stream"]
    end
    
    STATE --> ALLOC
    STATE --> DEALLOC
    STATE --> LAUNCH
    STATE --> SYNC
```

**Sources:** [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.h:50-83](), [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.cc:117-166]()

## Memory Management System

The runtime implements sophisticated memory management with reference counting, persistent buffers, and cross-device memory transfers.

### Memory Allocation Strategy

| Function | Purpose | Lifetime |
|----------|---------|----------|
| `ral_base_cuda_alloc` | Temporary computation buffers | Single execution |
| `ral_base_cuda_alloc_persistent` | Persistent across executions | Context lifetime |
| `ral_base_cuda_raw_alloc` | Direct allocation | Manual management |

### Memory Transfer Operations

```mermaid
graph LR
    subgraph "Host Memory"
        HOST["Host Buffers"]
    end
    
    subgraph "Device Memory"
        DEVICE["GPU Buffers"]
    end
    
    subgraph "Transfer Operations"
        H2D["ral_base_cuda_h2d<br/>cuMemcpyHtoDAsync"]
        D2H["ral_base_cuda_d2h<br/>cuMemcpyDtoHAsync"]
        D2D["ral_base_cuda_d2d<br/>cuMemcpyAsync"]
    end
    
    HOST -->|"Host-to-Device"| H2D
    H2D --> DEVICE
    DEVICE -->|"Device-to-Host"| D2H
    D2H --> HOST
    DEVICE -->|"Device-to-Device"| D2D
    D2D --> DEVICE
```

The memory management system tracks buffer ownership through reference counting in `device_ptr_map` and manages deleters for output buffers to ensure proper cleanup.

**Sources:** [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.cc:258-323](), [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.cc:626-657]()

## Hardware Backend Implementation

### CUDA Backend Architecture

The CUDA backend provides comprehensive GPU execution capabilities through the `BaseCudaExecutionContext` class:

```mermaid
graph TB
    subgraph "CUDA Context Components"
        CTX["BaseCudaExecutionContext"]
        STATE["BaseCudaContextState"]
        
        subgraph "Stream Management"
            COMPUTE["Compute Stream<br/>state->stream"]
            COMM["Communication Stream<br/>state->comm_stream"]
        end
        
        subgraph "Memory Management"
            ALLOCATOR["gpu_allocator<br/>InternalAllocator"]
            PTR_MAP["device_ptr_map<br/>Reference Counting"]
            PERSISTENT["device_persistent_buffers"]
        end
        
        subgraph "Kernel Management"
            BLOBS["Module Cache<br/>blobs map"]
            KERNELS["Function Cache<br/>kernels map"]
        end
        
        subgraph "Collective Operations"
            NCCL["ncclComm_t nccl_comm"]
            TOKENS["async_pair_tokens<br/>Event Management"]
        end
    end
    
    CTX --> STATE
    STATE --> COMPUTE
    STATE --> COMM
    STATE --> ALLOCATOR
    STATE --> PTR_MAP
    STATE --> PERSISTENT
    STATE --> BLOBS
    STATE --> KERNELS
    STATE --> NCCL
    CTX --> TOKENS
```

### Kernel Launch Mechanism

The `ral_base_cuda_launch` function handles CUDA kernel execution with support for multiple compute capabilities:

1. **Module Loading**: Loads CUDA modules (`cuModuleLoadFatBinary`)
2. **Function Resolution**: Retrieves kernel functions (`cuModuleGetFunction`)
3. **Execution**: Launches kernels with specified grid/block dimensions
4. **Compute Capability Selection**: Chooses optimal binary based on GPU architecture

**Sources:** [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.cc:349-444](), [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.h:50-83]()

## Collective Operations Support

The runtime provides distributed computing capabilities through NCCL-based collective operations with both synchronous and asynchronous execution modes.

### Collective Operation Types

```mermaid
graph TD
    subgraph "Collective Operations"
        AR["ral_all_reduce<br/>ncclAllReduce"]
        AG["ral_all_gather<br/>ncclAllGather"]
        RS["ral_reduce_scatter<br/>ncclReduceScatter"]
    end
    
    subgraph "Async Support"
        START["Async Start Operations<br/>- Resource Allocation<br/>- Event Creation"]
        DONE["ral_async_collective_done<br/>- Stream Synchronization<br/>- Resource Cleanup"]
    end
    
    subgraph "Stream Coordination"
        COMPUTE_STREAM["Compute Stream"]
        COMM_STREAM["Communication Stream"]
        EVENTS["CUDA Events<br/>async_pair_tokens"]
    end
    
    AR --> START
    AG --> START
    RS --> START
    START --> DONE
    
    COMPUTE_STREAM --> EVENTS
    EVENTS --> COMM_STREAM
    COMM_STREAM --> DONE
```

### Asynchronous Collective Execution

The runtime supports asynchronous collective operations through a token-based system:

1. **Async Token Generation**: Uses operation pointer as unique identifier
2. **Stream Synchronization**: Coordinates between compute and communication streams
3. **Event Management**: Tracks completion through CUDA events
4. **Resource Cleanup**: Automatic cleanup in `ral_async_collective_done`

**Sources:** [tao_compiler/mlir/ral/collective.cu.cc:60-443](), [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.h:78-79]()

## Stream and Synchronization Management

The runtime manages execution through multiple CUDA streams and provides synchronization primitives for coordinating operations across different execution contexts.

```mermaid
graph LR
    subgraph "Stream Types"
        MAIN["Main Compute Stream<br/>state->stream"]
        COMM["Communication Stream<br/>state->comm_stream"]
    end
    
    subgraph "Synchronization Primitives"
        SYNC["ral_base_cuda_sync_on_stream<br/>cuStreamSynchronize"]
        EVENTS["CUDA Events<br/>cudaEventRecord/Wait"]
    end
    
    subgraph "Operations"
        COMPUTE["Compute Kernels"]
        COLLECTIVE["Collective Ops"]
        MEMCPY["Memory Transfers"]
    end
    
    MAIN --> COMPUTE
    MAIN --> MEMCPY
    COMM --> COLLECTIVE
    
    COMPUTE --> SYNC
    COLLECTIVE --> EVENTS
    EVENTS --> SYNC
```

The synchronization system ensures proper ordering of operations while maximizing parallelism through overlapped execution of computation and communication.

**Sources:** [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.cc:496-510](), [tao_compiler/mlir/ral/collective.cu.cc:92-137]()

---

