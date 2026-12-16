<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/mscclpp · page 7 Collective Communication Operations · fetched 2026-11-24 -->

# Collective Communication Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mscclpp/executor.hpp](include/mscclpp/executor.hpp)
- [src/core/include/reduce_kernel.hpp](src/core/include/reduce_kernel.hpp)
- [src/ext/collectives/allreduce/allreduce_rsag.cu](src/ext/collectives/allreduce/allreduce_rsag.cu)
- [src/ext/collectives/allreduce/allreduce_rsag_pipeline.cu](src/ext/collectives/allreduce/allreduce_rsag_pipeline.cu)
- [src/ext/collectives/allreduce/allreduce_rsag_zero_copy.cu](src/ext/collectives/allreduce/allreduce_rsag_zero_copy.cu)
- [src/ext/collectives/include/allreduce/allreduce_rsag.hpp](src/ext/collectives/include/allreduce/allreduce_rsag.hpp)
- [src/ext/collectives/include/allreduce/allreduce_rsag_pipeline.hpp](src/ext/collectives/include/allreduce/allreduce_rsag_pipeline.hpp)
- [src/ext/collectives/include/allreduce/allreduce_rsag_zero_copy.hpp](src/ext/collectives/include/allreduce/allreduce_rsag_zero_copy.hpp)

</details>



This page provides an overview of the collective communication operations implemented in MSCCL++, including AllGather, AllReduce, AllToAll, and Send/Recv primitives. These operations form the core building blocks for distributed GPU communication patterns.

For detailed implementation specifics of individual operations, see [AllReduce Operation](#7.1) and [AllGather and Other Collectives](#7.2). For the underlying communication infrastructure that enables these operations, see [Core Communication Infrastructure](#2).

## Overview of Collective Operations

MSCCL++ implements several collective communication primitives, each with multiple algorithm variants optimized for different scenarios. The operations are designed to leverage both intra-node (NVLink/CUDA IPC/NVLS) and inter-node (InfiniBand/Ethernet) communication paths efficiently.

### Supported Collective Operations

| Operation | Purpose | Key Implementations |
|-----------|---------|-------------------|
| **AllGather** | Gather data from all ranks to all ranks | 8 kernel variants (0-7) |
| **AllReduce** | Reduction across all ranks, result on all ranks | RSAG, RSAG Zero-Copy, Pipelined, NVLS, Packet-based |
| **AllToAll** | Each rank sends different data to every other rank | 2 kernel variants (0-1) |
| **SendRecv** | Point-to-point communication primitive | 1 kernel variant |

Sources: [include/mscclpp/executor.hpp:38-39](), [src/ext/collectives/allreduce/allreduce_rsag.cu:12-27](), [src/ext/collectives/allreduce/allreduce_rsag_zero_copy.cu:14-37](), [src/ext/collectives/allreduce/allreduce_rsag_pipeline.cu:57-83]()

## Collective Operations Architecture

The following diagram bridges the high-level collective request to the specific code entities responsible for execution.

```mermaid
graph TB
    subgraph "Execution Layer"
        EXEC["Executor"]
        PLAN["ExecutionPlan"]
    end
    
    subgraph "Algorithm Abstraction"
        ALGO_BASE["Algorithm (Base Class)"]
        BUILDER["AlgorithmBuilder"]
        RSAG["AllreduceRsAg"]
        RSAG_ZC["AllreduceRsAgZeroCopy"]
        RSAG_PIPE["AllreduceRsAgPipeline"]
    end
    
    subgraph "GPU Kernels & Logic"
        REDUCE_KERN["reduce_kernel.hpp"]
        RSAG_KERN["allreduceRsAg kernel"]
        ZC_KERN["allreduceRsAgZeroCopy kernel"]
        PIPE_KERN["allreduceRsAgPipeline kernel"]
    end
    
    subgraph "Device Primitives"
        MEM_CHAN["BaseMemoryChannel"]
        SW_CHAN["SwitchChannel (NVLS)"]
        SEM["DeviceSemaphore"]
        SYNCER["DeviceSyncer"]
    end
    
    EXEC --> PLAN
    PLAN --> ALGO_BASE
    BUILDER --> RSAG
    BUILDER --> RSAG_ZC
    BUILDER --> RSAG_PIPE
    
    RSAG --> RSAG_KERN
    RSAG_ZC --> ZC_KERN
    RSAG_PIPE --> PIPE_KERN
    
    RSAG_KERN --> REDUCE_KERN
    ZC_KERN --> REDUCE_KERN
    PIPE_KERN --> REDUCE_KERN
    
    RSAG_KERN --> MEM_CHAN
    ZC_KERN --> MEM_CHAN
    PIPE_KERN --> SEM
```

Sources: [include/mscclpp/executor.hpp:25-58](), [src/ext/collectives/include/allreduce/allreduce_rsag.hpp:12-16](), [src/ext/collectives/include/allreduce/allreduce_rsag_zero_copy.hpp:12-15](), [src/ext/collectives/include/allreduce/allreduce_rsag_pipeline.hpp:12-16](), [src/core/include/reduce_kernel.hpp:11-24]()

## Communication Mechanisms

### MemoryChannel-based Operations

MemoryChannel operations provide direct GPU-to-GPU memory access, primarily for intra-node communication via CUDA IPC. In AllReduce variants like `AllreduceRsAg`, these channels are used to synchronize peers and read/write data directly to remote scratch or result buffers.

**Key Operations:**
- `mscclpp::read<T>()` - Read data from remote memory handles [src/ext/collectives/allreduce/allreduce_rsag.cu:89]().
- `mscclpp::write<T>()` - Write data to remote memory handles [src/ext/collectives/allreduce/allreduce_rsag.cu:95]().
- `signal()` / `wait()` - Synchronize with remote peers via semaphores [src/ext/collectives/allreduce/allreduce_rsag.cu:78-79]().

Sources: [src/ext/collectives/allreduce/allreduce_rsag.cu:82-104](), [src/ext/collectives/allreduce/allreduce_rsag_zero_copy.cu:84-96]()

### NVLS and SwitchChannel Operations

For hardware supporting NVIDIA NVLink Switch (NVLS), MSCCL++ utilizes `SwitchChannel` to perform multicast writes and hardware-accelerated reductions. This significantly reduces the number of messages required for operations like AllReduce.

For details, see [NVLS (NVLink Switch) Transport](#3.3).

## Algorithm Strategies

### Reduce-Scatter + All-Gather (RSAG)

Most intra-node AllReduce implementations in MSCCL++ follow the RSAG pattern. This pattern divides the data into chunks, reduces them across ranks (Reduce-Scatter), and then shares the reduced chunks with all ranks (All-Gather).

1.  **Standard RSAG**: Uses a scratch buffer to stage data before reduction [src/ext/collectives/allreduce/allreduce_rsag.cu:14-27]().
2.  **Zero-Copy RSAG**: Eliminates the scratch buffer by reading directly from peers' input buffers and writing to their output buffers [src/ext/collectives/allreduce/allreduce_rsag_zero_copy.cu:14-37]().
3.  **Pipelined RSAG**: Overlaps communication and computation by splitting data into smaller pipeline stages, using circular scratch buffers [src/ext/collectives/allreduce/allreduce_rsag_pipeline.cu:57-83]().

### Pipelined Communication and Synchronization

Advanced kernels use `DeviceSemaphore` and `DeviceSyncer` to coordinate complex pipelined stages directly from the GPU.

```mermaid
graph LR
    subgraph "Pipeline Roles (allreduce_rsag_pipeline.cu)"
        PUT["PUT blocks"]
        RED["REDUCE blocks"]
        REC["RECV blocks"]
    end
    
    subgraph "Synchronization Entities"
        SEM_SEND["semaphoreForSend"]
        SEM_RED["semaphoreForReduce"]
        SEM_REC["semaphoreForRecv"]
    end
    
    PUT -- "release" --> SEM_RED
    RED -- "acquire" --> SEM_RED
    RED -- "release" --> SEM_REC
    REC -- "acquire" --> SEM_REC
    REC -- "release" --> SEM_SEND
    PUT -- "acquire" --> SEM_SEND
```

Sources: [src/ext/collectives/allreduce/allreduce_rsag_pipeline.cu:11-17](), [src/ext/collectives/allreduce/allreduce_rsag_pipeline.cu:103-136]()

## Kernel Implementation Patterns

### Reduction Infrastructure

Collective operations that involve computation (like AllReduce) rely on a centralized reduction header that provides vectorized math operations for various data types (`__half`, `__bfloat16`, `fp8`, etc.).

- **`cal_elements`**: Performs scalar reduction (SUM, MIN) [src/core/include/reduce_kernel.hpp:16-24]().
- **`cal_vector`**: A wrapper that converts scalar types to vectorized types (e.g., `f16x2`, `u8x4`) to utilize high-bandwidth memory instructions [src/core/include/reduce_kernel.hpp:56-77]().

### Execution System

The `Executor` class is the primary interface for running these operations. It takes an `ExecutionPlan` (which contains the compiled algorithm logic) and dispatches it to a CUDA stream.

- **`Executor::execute()`**: Dispatches the plan, handling buffer pointers, data types, and packet formats [include/mscclpp/executor.hpp:87-88]().
- **`ExecutionPlan`**: Encapsulates metadata like collective type and message size constraints [include/mscclpp/executor.hpp:25-49]().

Sources: [include/mscclpp/executor.hpp:58-93](), [src/core/include/reduce_kernel.hpp:1-84]()

## Performance Optimization Techniques

### Vectorized Memory Access
Kernels use `int4` (16-byte) loads and stores to maximize memory throughput. The `loadVec` and `storeVec` helpers handle alignment and tail elements [src/ext/collectives/allreduce/allreduce_rsag_pipeline.cu:20-55]().

### Device-Side Coordination
To minimize host-to-device latency, MSCCL++ uses `globalSyncer` (a `DeviceSyncer`) to perform barriers across all thread blocks within a single kernel launch [src/ext/collectives/allreduce/allreduce_rsag_zero_copy.cu:12](), [src/ext/collectives/allreduce/allreduce_rsag_zero_copy.cu:98]().

For more details on specific operations:
- [AllReduce Operation](#7.1)
- [AllGather and Other Collectives](#7.2)

---

