<!-- source: DeepWiki mcp.deepwiki.com · repo mirage-project/mirage · page 2 Graph API System · fetched 2026-11-17 -->

# Graph API System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mirage/kernel/device_tensor.h](include/mirage/kernel/device_tensor.h)
- [include/mirage/kernel/graph.h](include/mirage/kernel/graph.h)
- [include/mirage/threadblock/graph.h](include/mirage/threadblock/graph.h)
- [include/mirage/threadblock/smem_tensor.h](include/mirage/threadblock/smem_tensor.h)
- [include/mirage/type.h](include/mirage/type.h)
- [python/mirage/_cython/CCore.pxd](python/mirage/_cython/CCore.pxd)
- [python/mirage/_cython/core.pyx](python/mirage/_cython/core.pyx)
- [python/mirage/kernel.py](python/mirage/kernel.py)
- [src/kernel/customized.cc](src/kernel/customized.cc)
- [src/kernel/device_tensor.cc](src/kernel/device_tensor.cc)
- [src/threadblock/graph.cc](src/threadblock/graph.cc)

</details>



## Overview

Mirage's Graph API System implements a **two-tier graph abstraction** for defining computational graphs on GPUs. This hierarchical design separates concerns between coarse-grained device-level operations and fine-grained threadblock-level optimizations:

- **KNGraph (Kernel-Level)**: Operates on device memory tensors (`DTensor`) and defines high-level computational workflows including matrix operations, reductions, and multi-GPU communication. See [KNGraph: Kernel-Level Graph API](#2.1).
- **TBGraph (ThreadBlock-Level)**: Operates on shared memory tensors (`STensor`) within GPU threadblocks, enabling fine-grained control over memory access patterns, warp-level operations, and loop-carried dependencies. See [TBGraph: Threadblock-Level Graph API](#2.2).

The key innovation is that `TBGraph` instances can be embedded within `KNGraph` via the `customized()` operator, creating a hierarchical composition that enables both high-level expressiveness and low-level optimization.

For operator types and the type system, see [Type System and Operators](#2.3). For graph optimization, see [Superoptimization](#2.4). For compilation, see [Transpilation System](#4). For runtime execution, see [Persistent Kernel System](#3).

## System Architecture

The Graph API System implements a three-layer architecture spanning Python, Cython, and C++:

Title: Three-Layer Graph API Architecture
```mermaid
graph TB
    subgraph "Python API Layer"
        KNGraph["KNGraph (python/mirage/kernel.py)"]
        TBGraph["TBGraph (python/mirage/threadblock.py)"]
    end
    
    subgraph "Cython Binding Layer"
        CyKNGraph["CyKNGraph (python/mirage/_cython/core.pyx)"]
        CyTBGraph["CyTBGraph (python/mirage/_cython/core.pyx)"]
    end
    
    subgraph "C++ Core Layer"
        CppKNGraph["mirage::kernel::Graph (include/mirage/kernel/graph.h)"]
        CppTBGraph["mirage::threadblock::Graph (include/mirage/threadblock/graph.h)"]
    end
    
    subgraph "Tensor Abstractions"
        DTensor["DTensor (include/mirage/kernel/device_tensor.h)"]
        STensor["STensor (include/mirage/threadblock/smem_tensor.h)"]
    end
    
    subgraph "Operator Hierarchy"
        KNOps["KNOperator (include/mirage/kernel/operator.h)"]
        TBOps["TBOperator (include/mirage/threadblock/operator.h)"]
        KNCustomized["KNCustomizedOp (include/mirage/kernel/customized.h)"]
    end
    
    KNGraph --> CyKNGraph
    TBGraph --> CyTBGraph
    CyKNGraph --> CppKNGraph
    CyTBGraph --> CppTBGraph
    
    CppKNGraph --> DTensor
    CppTBGraph --> STensor
    
    CppKNGraph --> KNOps
    CppTBGraph --> TBOps
    KNOps --> KNCustomized
    
    KNCustomized -.->|embeds| CppTBGraph
```
Sources: [python/mirage/kernel.py:208-215](), [python/mirage/_cython/core.pyx:669-680](), [include/mirage/kernel/graph.h:29-36](), [include/mirage/threadblock/graph.h:29-37](), [src/kernel/customized.cc:88-90]()

## Two-Tier Graph Abstraction

Mirage's distinguishing feature is its hierarchical graph representation that bridges high-level computational patterns with low-level GPU optimization. Tensors at the kernel level (`DTensor`) can be viewed or sliced without creating new operators [include/mirage/kernel/graph.h:147-151](), while threadblock tensors (`STensor`) manage shared memory offsets [include/mirage/threadblock/smem_tensor.h:176]().

Title: Two-Tier Graph Hierarchy with KNCustomizedOp Bridge
```mermaid
graph TB
    subgraph "Kernel Level (Device Memory)"
        KNInput["KN_INPUT_OP"]
        KNMatmul["KN_MATMUL_OP"]
        KNCustom["KN_CUSTOMIZED_OP"]
        KNAllreduce["KN_ALLREDUCE_OP"]
        KNOutput["KN_OUTPUT_OP"]
        
        DTensor1["DTensor"]
        DTensor2["DTensor"]
    end
    
    subgraph "ThreadBlock Level (Shared Memory)"
        TBInput["TB_INPUT_OP"]
        TBMatmul["TB_MATMUL_OP"]
        TBForloop["TB_FORLOOP_ACCUM"]
        TBOutput["TB_OUTPUT_OP"]
        
        STensor1["STensor"]
        STensor2["STensor"]
    end
    
    KNInput --> DTensor1
    DTensor1 --> KNCustom
    KNCustom --> DTensor2
    DTensor2 --> KNOutput
    
    KNCustom -.->|contains| TBInput
    TBInput --> STensor1
    STensor1 --> TBMatmul
    TBMatmul --> STensor2
    STensor2 --> TBForloop
    TBForloop --> TBOutput
    
    TBInput -.->|loads from| DTensor1
    TBOutput -.->|stores to| DTensor2
```

### KNGraph: Kernel-Level Operations

The `KNGraph` class defines coarse-grained operations on device memory:

Title: KNGraph and DTensor Implementation Classes
```mermaid
classDiagram
    class KNGraph {
        +cygraph: CyKNGraph
        +new_input(dims, strides, dtype) DTensor
        +mark_output(tensor, strides)
        +matmul(A, B) DTensor
        +customized(inputs, bgraph) list[DTensor]
    }
    
    class mirage_kernel_Graph {
        +operators: vector~KNOperator*~
        +gpu_dim: dim3
        +new_input_ptr()
        +matmul()
        +customized()
    }
    
    class DTensor {
        +data_type: DataType
        +layout: DmemLayout
        +num_dims: int
        +dim[4]: int
        +stride[4]: int64_t
        +guid: GuidType
        +base_guid: GuidType
        +view_offset: int64_t
    }
    
    class KNOperator {
        +op_type: KNOperatorType
        +input_tensors: vector~DTensor~
        +output_tensors: vector~DTensor~
    }
    
    KNGraph --> mirage_kernel_Graph
    mirage_kernel_Graph --> KNOperator
    mirage_kernel_Graph --> DTensor
    KNOperator --> DTensor
```
Sources: [python/mirage/kernel.py:208-284](), [include/mirage/kernel/graph.h:29-178](), [include/mirage/kernel/device_tensor.h:32-187](), [include/mirage/kernel/operator.h:25-40]()

### TBGraph: ThreadBlock-Level Operations

The `TBGraph` class defines fine-grained operations within GPU threadblocks:

Title: TBGraph and STensor Implementation Classes
```mermaid
classDiagram
    class TBGraph {
        +cygraph: CyTBGraph
        +grid_dim: tuple
        +block_dim: tuple
        +forloop_range: int
        +new_input(dtensor, input_map, forloop_dim) STensor
        +matmul(A, B) STensor
        +forloop_accum(A, acc) STensor
    }
    
    class mirage_threadblock_Graph {
        +operators: vector~TBOperator*~
        +grid_dim: dim3
        +block_dim: dim3
        +forloop_range: int
        +smem_offset: off_t
    }
    
    class STensor {
        +data_type: DataType
        +layout: SmemLayout
        +num_dims: int
        +dim[4]: int
        +smem_offset: int
        +after_accum: bool
        +store_in_dmem: bool
    }
    
    class TBOperator {
        +op_type: TBOperatorType
        +input_tensors: vector~STensor~
        +output_tensors: vector~STensor~
    }
    
    TBGraph --> mirage_threadblock_Graph
    mirage_threadblock_Graph --> TBOperator
    mirage_threadblock_Graph --> STensor
    TBOperator --> STensor
```
Sources: [python/mirage/threadblock.py:1-200](), [include/mirage/threadblock/graph.h:29-183](), [src/threadblock/graph.cc:31-47](), [include/mirage/threadblock/smem_tensor.h:33-189]()

## Hierarchical Composition with KNCustomizedOp

The `KN_CUSTOMIZED_OP` operator bridges the two graph levels by embedding a `TBGraph` within a `KNGraph`. This is implemented via the `KNCustomizedOp` class which stores a copy of the threadblock graph and maps its inputs/outputs to device tensors [src/kernel/customized.cc:92-154]().

Title: KNCustomizedOp Bridge Mechanism
```mermaid
graph LR
    KNG["mirage::kernel::Graph"]
    KNC["mirage::kernel::KNCustomizedOp"]
    TBG["mirage::threadblock::Graph"]
    
    KNG -- "contains" --> KNC
    KNC -- "bgraph" --> TBG
```
Sources: [include/mirage/kernel/customized.h:25-35](), [src/kernel/customized.cc:34-40](), [src/kernel/customized.cc:92-99]()

## Operator Type System

The graph system defines distinct operator type enumerations for kernel and threadblock levels. These are used to identify the logic for execution and transpilation.

| Level | Range | Examples |
| :--- | :--- | :--- |
| **KN (Kernel)** | 1000-1999 | `KN_MATMUL_OP` (1003), `KN_RMS_NORM_OP` (1350), `KN_CUSTOMIZED_OP` (1999) |
| **TB (Threadblock)** | 2000-2999 | `TB_MATMUL_OP` (2003), `TB_FORLOOP_ACCUM_RED_LD_SUM_OP` (2501) |

For complete operator type documentation, see [Type System and Operators](#2.3).

Sources: [include/mirage/type.h:80-124](), [include/mirage/type.h:168-229](), [python/mirage/_cython/core.pyx:111-188](), [python/mirage/_cython/core.pyx:190-290]()

## Memory Management

### KNGraph Device Memory Allocation

The `mirage::kernel::Graph` class manages device memory using offset-based allocation. It tracks offsets for tensor data and fingerprints, and handles virtual tensor views by referencing a `base_guid` and `view_offset` [include/mirage/kernel/device_tensor.h:165-173]().

Sources: [include/mirage/kernel/graph.h:180-202](), [include/mirage/kernel/device_tensor.h:127-134]()

### TBGraph Shared Memory Allocation

The `mirage::threadblock::Graph` manages shared memory via `smem_offset`. It includes logic to calculate total shared memory usage, accounting for in-place optimizations for element-wise unary operators and forloop accumulations [src/threadblock/graph.cc:134-181]().

Sources: [src/threadblock/graph.cc:63-145](), [include/mirage/threadblock/graph.h:185-189]()

## Graph Compilation and Execution

### Compilation Process

The `KNGraph.compile()` method transpiles graphs to CUDA code. It generates a launcher module using `HARD_CODE` [python/mirage/kernel.py:22-99](), invokes `nvcc` with appropriate architecture flags (e.g., `sm_90a` for Hopper) [python/mirage/kernel.py:157-170](), and produces a shared library.

Sources: [python/mirage/kernel.py:396-539](), [python/mirage/kernel.py:136-173]()

### Execution Model

Compiled graphs are executed by passing input and output tensor pointers to the generated `execute_mugraph` function via the Python `launch` entry point [python/mirage/kernel.py:26-72](). This allows for zero-overhead execution of the entire optimized computational graph.

Sources: [python/mirage/kernel.py:26-72](), [python/mirage/kernel.py:297-394]()

## Summary

The Graph API System provides a dual-level abstraction for GPU kernel definition:

- **KNGraph**: Coarse-grained, kernel-level operations on device memory.
- **TBGraph**: Fine-grained, threadblock-level operations on shared memory.
- **Hierarchical Composition**: `TBGraph` instances can be embedded in `KNGraph` via customized operators.
- **Virtual Tensors**: Support for views, splits, and chunks without data movement [include/mirage/kernel/graph.h:147-151]().
- **Integration**: Seamless connection to transpilation, superoptimization, and the persistent kernel runtime.

This system serves as the foundational representation for all computational graphs in Mirage, enabling both manual kernel construction and automated superoptimization.

---

