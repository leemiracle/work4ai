<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/msccl · page 3 Collective Operations · fetched 2026-11-22 -->

# Collective Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/collectives/device/common.h](src/collectives/device/common.h)

</details>



This document covers the implementation of collective communication operations in MSCCL, including both host-side coordination and device-side execution. Collective operations are fundamental communication patterns like AllReduce, AllGather, Broadcast, and ReduceScatter that synchronize and exchange data across multiple GPUs in a distributed system.

For detailed information about device-side kernel implementations, see [Device-Side Collective Implementations](#3.1). For host-side operation coordination and algorithm selection, see [Host-Side Collective Coordination](#3.2). For low-level communication primitives and protocols, see [Communication Primitives and Protocols](#3.3). For custom MSCCL algorithm execution, see [MSCCL Algorithm System](#3.4).

## Overview of Collective Operations

Collective operations in MSCCL are implemented through a dual-layer architecture that combines host-side coordination with device-side execution. The system supports both standard NCCL algorithms (Ring, Tree, CollNet) and custom MSCCL algorithms defined through XML specifications.

### Operation Flow Architecture

```mermaid
graph TD
    UserAPI["User API Call<br/>ncclAllReduce, ncclBcast, etc."]
    HostCoord["Host-Side Coordination<br/>Algorithm Selection & Validation"]
    AlgoSelect{Algorithm Selection}
    NCCLAlgos["Standard NCCL Algorithms<br/>RING, TREE, COLLNET"]
    MSCCLAlgos["MSCCL Custom Algorithms<br/>XML-defined patterns"]
    KernelLaunch["Kernel Launch<br/>ncclKernel template instantiation"]
    DeviceExec["Device Execution<br/>RunWork / RunWorkElement"]
    Primitives["Communication Primitives<br/>Send, Recv, Reduce operations"]
    
    UserAPI --> HostCoord
    HostCoord --> AlgoSelect
    AlgoSelect --> NCCLAlgos
    AlgoSelect --> MSCCLAlgos
    NCCLAlgos --> KernelLaunch
    MSCCLAlgos --> KernelLaunch
    KernelLaunch --> DeviceExec
    DeviceExec --> Primitives
```

Sources: [src/collectives/device/common.h:170-259]()

## Algorithm and Protocol Framework

MSCCL implements collective operations using a template-based framework that separates algorithm selection from protocol implementation. This design allows the same collective operation to be executed using different communication patterns and optimization strategies.

### Algorithm Types and Protocols

| Algorithm | Description | Use Case |
|-----------|-------------|----------|
| `NCCL_ALGO_RING` | Ring-based communication pattern | Bandwidth-optimized operations |
| `NCCL_ALGO_TREE` | Tree-based communication pattern | Latency-optimized operations |
| `NCCL_ALGO_COLLNET` | Collective network offload | Hardware-accelerated operations |
| `NCCL_ALGO_MSCCL` | Custom XML-defined patterns | Specialized topologies and workloads |

| Protocol | Description | Characteristics |
|----------|-------------|-----------------|
| `NCCL_PROTO_SIMPLE` | Basic protocol implementation | General purpose |
| `NCCL_PROTO_LL` | Low Latency protocol | Optimized for small messages |
| `NCCL_PROTO_LL128` | Low Latency 128-bit protocol | Optimized for larger messages |

Sources: [src/collectives/device/common.h:278-288]()

## Template-Based Implementation Architecture

The collective operation implementation uses C++ templates to generate specialized code for different combinations of operations, data types, algorithms, and protocols. This approach enables compile-time optimization while maintaining code reusability.

### Core Template Structure

```mermaid
graph TB
    RunWorkElement["RunWorkElement&lt;Fn, T, RedOp, Algo, Proto&gt;<br/>Base template for work execution"]
    RunWork["RunWork&lt;Fn, T, RedOp, Algo, Proto&gt;<br/>Standard NCCL work dispatcher"]
    RunWorkMSCCL["RunWorkMSCCL&lt;Fn, T, RedOp&gt;<br/>MSCCL-specific work dispatcher"]
    ncclKernel["ncclKernel&lt;Fn, T, RedOp, Algo, Proto, FnIndex&gt;<br/>Main kernel entry point"]
    
    ncclKernel --> RunWork
    ncclKernel --> RunWorkMSCCL
    RunWork --> RunWorkElement
    RunWorkMSCCL --> RunWorkElement
    
    ImplMacros["Implementation Macros<br/>IMPL_COLL_KERN, IMPL_COLL_FUNC<br/>IMPL_COLL2, IMPL_COLL3, IMPL_COLL4"]
    ImplMacros --> ncclKernel
```

Sources: [src/collectives/device/common.h:93-121](), [src/collectives/device/common.h:262-342]()

## Shared Memory Management

Device-side collective operations use a sophisticated shared memory structure (`ncclShmemData`) that contains communication state, work queues, and algorithm-specific data. This structure is optimized for GPU memory access patterns and supports both standard NCCL and MSCCL execution modes.

### Shared Memory Layout

```mermaid
graph TB
    ncclShmemData["ncclShmemData<br/>Main shared memory structure"]
    
    subgraph "Communication Groups"
        ncclShmemGroup["ncclShmemGroup<br/>Connection and buffer arrays"]
        recvConns["recvConns[NCCL_MAX_DIRECT_ARITY]"]
        sendConns["sendConns[NCCL_MAX_DIRECT_ARITY]"]
        srcs["srcs[NCCL_MAX_DIRECT_ARITY+1]"]
        dsts["dsts[NCCL_MAX_DIRECT_ARITY+1]"]
    end
    
    subgraph "Device State"
        ncclDevComm["ncclDevComm<br/>Device communicator"]
        ncclChannel["ncclChannel<br/>Communication channel"]
        ncclWork["ncclWork<br/>Work queue"]
    end
    
    subgraph "MSCCL Extensions"
        mscclSharedMemoryInfo["mscclSharedMemoryInfo<br/>MSCCL-specific state"]
    end
    
    ncclShmemData --> ncclShmemGroup
    ncclShmemGroup --> recvConns
    ncclShmemGroup --> sendConns
    ncclShmemGroup --> srcs
    ncclShmemGroup --> dsts
    
    ncclShmemData --> ncclDevComm
    ncclShmemData --> ncclChannel
    ncclShmemData --> ncclWork
    ncclShmemData --> mscclSharedMemoryInfo
```

Sources: [src/collectives/device/common.h:126-145](), [src/collectives/device/common.h:168]()

## MSCCL Algorithm Integration

MSCCL extends the standard NCCL collective framework by introducing custom algorithm execution through the `NCCL_ALGO_MSCCL` path. When an MSCCL algorithm is selected, the system follows a specialized initialization and execution path that loads algorithm-specific metadata and uses the MSCCL interpreter for operation execution.

### MSCCL Execution Path

The MSCCL execution path in `ncclKernel` includes several key differences from standard NCCL algorithms:

1. **Algorithm Metadata Loading**: MSCCL algorithms load additional metadata including thread block assignments, channel mappings, and algorithm-specific parameters
2. **Simplified Work Queue**: MSCCL algorithms use a simplified work queue model with single work element execution
3. **Custom Interpreter**: Operations are executed through the MSCCL interpreter rather than standard NCCL primitives

Sources: [src/collectives/device/common.h:180-208]()

## Operation Type Support

The collective operation framework supports multiple operation types through the `ncclFunc_t` enumeration and provides specialized handling for different work element types:

- **Regular Collectives** (`ncclWorkTypeColl`): Standard collective operations with configurable algorithms and protocols
- **Registered Collectives** (`ncclWorkTypeRegColl`): Memory-registered collective operations for optimization
- **MSCCL Operations**: Custom algorithm execution through the MSCCL interpreter

The system includes built-in support for reduction operations (Sum, Prod, Min, Max, PreMulSum, SumPostDiv) and copy operations, with template specialization enabling type-safe operation dispatch.

Sources: [src/collectives/device/common.h:245-249](), [src/collectives/device/common.h:313-342]()

---

