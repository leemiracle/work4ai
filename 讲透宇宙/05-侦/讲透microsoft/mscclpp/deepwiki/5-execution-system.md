<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/mscclpp · page 5 Execution System · fetched 2026-11-24 -->

# Execution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mscclpp/algorithm.hpp](include/mscclpp/algorithm.hpp)
- [include/mscclpp/executor.hpp](include/mscclpp/executor.hpp)
- [python/csrc/algorithm.cpp](python/csrc/algorithm.cpp)
- [python/csrc/ext/algorithm_collection_builder_py.cpp](python/csrc/ext/algorithm_collection_builder_py.cpp)
- [python/mscclpp/_core/algorithm.py](python/mscclpp/_core/algorithm.py)
- [python/mscclpp/ext/algorithm_collection_builder.py](python/mscclpp/ext/algorithm_collection_builder.py)
- [src/core/algorithm.cc](src/core/algorithm.cc)
- [src/core/env.cpp](src/core/env.cpp)

</details>



The MSCCL++ Execution System orchestrates the execution of collective communication operations on GPUs. It provides a flexible architecture for defining, loading, and executing communication patterns through a plan-based execution system and an abstraction layer that supports both native C++/CUDA and DSL-defined algorithms.

## System Architecture

The execution system is divided into high-level orchestration, algorithm management, and device-side kernel execution.

### Execution System Components

```mermaid
flowchart TD
    subgraph "Algorithm Abstraction Layer"
        AlgoCol["AlgorithmCollection<br>mscclpp::AlgorithmCollection"]
        Algo["Algorithm (Base Class)<br>mscclpp::Algorithm"]
        NativeAlgo["NativeAlgorithm<br>mscclpp::NativeAlgorithm"]
        DslAlgo["DslAlgorithm<br>mscclpp::DslAlgorithm"]
    end

    subgraph "Execution Orchestration"
        Exec["Executor<br>mscclpp::Executor"]
        Plan["ExecutionPlan<br>mscclpp::ExecutionPlan"]
        Context["ExecutionContext<br>Internal State"]
    end

    subgraph "Device Execution"
        Kernel["ExecutionKernel<br>mscclpp::ExecutionKernel"]
        DevPlan["DeviceExecutionPlan<br>GPU Plan Representation"]
    end

    AlgoCol -->|"selectAlgorithm"| Algo
    Algo <|-- NativeAlgo
    Algo <|-- DslAlgo
    DslAlgo -->|"uses"| Plan
    DslAlgo -->|"calls"| Exec
    Exec -->|"manages"| Context
    Exec -->|"launches"| Kernel
    Kernel -->|"interprets"| DevPlan
```

Sources: [include/mscclpp/algorithm.hpp:50-115](), [include/mscclpp/executor.hpp:58-93](), [src/core/algorithm.cc:90-102]()

### Execution Flow

```mermaid
sequenceDiagram
    participant App as Application
    participant Coll as AlgorithmCollection
    participant Algo as Algorithm (Native/DSL)
    participant Exec as Executor
    participant Kernel as ExecutionKernel (GPU)

    App->>Coll: selectAlgorithm(CollectiveRequest)
    Coll-->>App: Algorithm Instance
    App->>Algo: execute(comm, buffers, stream, executor)
    
    alt is DSL Algorithm
        Algo->>Exec: execute(rank, buffers, plan, stream)
        Exec->>Exec: setupExecutionContext()
        Exec->>Kernel: launchKernel<T, PacketType>()
    else is Native Algorithm
        Algo->>Algo: kernelLaunchFunc_(ctx, buffers, stream)
    end
    
    Kernel-->>App: Collective Complete
```

Sources: [src/core/algorithm.cc:41-57](), [src/core/algorithm.cc:166-180](), [include/mscclpp/executor.hpp:87-88]()

## Core Components

### Executor and ExecutionPlan
The `Executor` is the high-level component responsible for invoking execution plans on a communicator [include/mscclpp/executor.hpp:58-63](). It manages the `ExecutionContext`, which caches connections, registered memories, and channels to avoid redundant setup [src/executor/executor.cc:142-194]().

The `ExecutionPlan` represents a compiled collective algorithm, often loaded from a serialized file [include/mscclpp/executor.hpp:25-30](). It encapsulates the metadata and operation sequences required for the `Executor` to function.

For details, see [Executor and ExecutionPlan](#5.1).

### Algorithm Abstraction Layer
MSCCL++ provides a unified interface for collective operations through the `Algorithm` base class [include/mscclpp/algorithm.hpp:50-51](). This allows the library to support two distinct types of implementations:
*   **NativeAlgorithm**: Custom C++/CUDA implementations that provide direct control over kernel launches [include/mscclpp/algorithm.hpp:173-176]().
*   **DslAlgorithm**: Algorithms defined via the MSCCL++ Python DSL and executed via the `Executor` [src/core/algorithm.cc:137-139]().

The `AlgorithmCollection` and `AlgorithmCollectionBuilder` provide the infrastructure for registering these algorithms and selecting the optimal one for a given `CollectiveRequest` (based on message size, world size, etc.) [src/core/algorithm.cc:85-102]().

For details, see [Algorithm Abstraction Layer](#5.2).

### Device Execution and Kernels
The `ExecutionKernel` is the GPU-side component that interprets the `DeviceExecutionPlan` [src/include/execution_kernel.hpp:516-520](). It contains highly optimized handlers for various communication primitives:
*   **Data Movement**: `PUT`, `GET`, `COPY`, and packet-based variants [src/include/execution_common.hpp:32-45]().
*   **Computation**: `REDUCE`, `READ_REDUCE_COPY_SEND`, and NVLS-specific multicast reductions [src/include/execution_common.hpp:46-52]().
*   **Synchronization**: `SIGNAL`, `WAIT`, and `BARRIER` [src/include/execution_common.hpp:53-54]().

The kernel utilizes `MemoryChannel`, `PortChannel`, and `SwitchChannel` device handles to perform these operations directly from the GPU [src/include/execution_common.hpp:10-14]().

For details, see [Device Execution and Kernels](#5.3).

## Execution Context and Caching

To minimize overhead during the critical path of collective execution, the system employs extensive caching.

| Entity | Cached By | Purpose |
| :--- | :--- | :--- |
| `ExecutionContext` | `sendBuff`, `recvBuff`, `plan` | Reuses registered memory and established connections [src/executor/executor.cc:15-22](). |
| `AlgorithmCtx` | `AlgorithmCtxKey` (Buffers + Tag) | Reuses native algorithm state for repeated calls [include/mscclpp/algorithm.hpp:135-146](). |
| `DeviceExecutionPlan` | `DeviceExecutionPlanKey` | Reuses GPU-side plan representation when message sizes change [src/executor/executor.cc:43-52](). |

Sources: [src/core/algorithm.cc:49-54](), [src/executor/executor.cc:142-150]()

## Summary of Operation Types

The execution system supports a wide range of primitives defined in `OperationType` [src/include/execution_common.hpp:32-54]():

| Category | Operations |
| :--- | :--- |
| **Point-to-Point** | `PUT`, `GET`, `PUT_WITH_SIGNAL`, `PUT_WITH_SIGNAL_AND_FLUSH` |
| **Packet-based** | `PUT_PACKET`, `REDUCE_SEND_PACKET`, `COPY_PACKET` |
| **Collective/Reduce** | `REDUCE`, `REDUCE_SEND`, `READ_REDUCE_COPY_SEND`, `MULTI_LOAD_REDUCE_STORE` |
| **Control** | `SIGNAL`, `WAIT`, `BARRIER`, `FLUSH`, `NOP` |

Sources: [src/include/execution_common.hpp:32-54]()

---

