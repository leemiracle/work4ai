<!-- source: DeepWiki mcp.deepwiki.com · repo tile-ai/tilelang · page 7 Core Operations · fetched 2026-11-17 -->

# Core Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/op/atomic_add.cc](src/op/atomic_add.cc)
- [src/op/atomic_add.h](src/op/atomic_add.h)
- [src/op/copy.cc](src/op/copy.cc)
- [src/op/copy.h](src/op/copy.h)
- [src/op/fill.cc](src/op/fill.cc)
- [src/op/operator.cc](src/op/operator.cc)
- [src/op/operator.h](src/op/operator.h)
- [src/transform/loop_partition.cc](src/transform/loop_partition.cc)
- [src/transform/loop_partition.h](src/transform/loop_partition.h)
- [src/transform/lower_tile_op.cc](src/transform/lower_tile_op.cc)
- [testing/python/language/test_tilelang_language_parallel.py](testing/python/language/test_tilelang_language_parallel.py)
- [testing/python/layout/test_tilelang_layout_inverse.py](testing/python/layout/test_tilelang_layout_inverse.py)
- [testing/python/transform/test_tilelang_transform_lower_tile_op.py](testing/python/transform/test_tilelang_transform_lower_tile_op.py)
- [testing/python/webgpu/test_webgpu_codegen.py](testing/python/webgpu/test_webgpu_codegen.py)

</details>



This page serves as the reference documentation for all built-in TileLang operations (`TileOperator`s), which represent high-level abstractions for GPU/CPU computations that are lowered to target-specific hardware instructions. As a parent page, it provides a high-level architectural overview of how operations are structured, registered, and lowered. For specific operation categories, refer to the child pages: [GEMM Operations](#7.1), [Tensor Core and Matrix Instructions](#7.2), [Copy and Data Movement](#7.3), [Reduction Operations](#7.4), [Parallel and Loop Operations](#7.5), and [Atomic and Utility Operations](#7.6). For documentation of the base operator interface and layout propagation, see [TileOperator Interface and Layout Propagation](#6.6).

Sources: [src/op/builtin.h:1-66](), [src/op/gemm.h:103-152]()

## Overview

TileLang provides a set of core operations that abstract common GPU computation patterns. Each operation:

1. **Represents** a high-level tensor computation pattern such as `gemm`, `copy`, or `reduce` [src/op/builtin.h:3-66]().
2. **Includes** built-in intrinsics for synchronization, data movement, and atomic operations that are backend-neutral yet allow backend-specific lowering.
3. **Infers layouts** for fragments and shared memory buffers during compilation to optimize memory access [src/op/gemm.h:151-152]().
4. **Lowers** to target-specific TIR statements and utilizes hardware intrinsics.
5. **Integrates** with the compiler's pass system through configurable options supporting fast math, async copies, and more.

Operations are implemented as subclasses of `TileOperatorNode`, interacting with layout inference, memory management, and code generation systems to produce efficient kernels.

Sources: [src/op/builtin.h:1-66](), [src/op/gemm.h:103-152]()

## TileOperator Architecture

All core operations inherit from the `TileOperatorNode` base class, which defines the interface for layout inference, access region collection, and code lowering. TileLang's design supports extensibility through backend-neutral intrinsic ops while allowing backend-specific implementations.

### TileOperator Class Hierarchy

```mermaid
classDiagram
    class TileOperatorNode {
        +Clone() TileOperator
        +InferLayout(LayoutInferArgs, InferLevel) LayoutMap
        +Lower(LowerArgs, Analyzer*) Stmt
        +GetAccessRegions() AccessRegions
    }
    
    class GemmNode {
        +Buffer a_, b_, c_
        +int m_, n_, k_
        +bool transA_, transB_
        +GemmWarpPolicy policy_
    }

    class GemmSPNode {
        +Buffer A, E, B, C
        +int M, N, K
        +bool trans_E
    }
    
    class ParallelOpNode {
        +For root_
        +Fragment loop_layout_
        +Optional~PrimExpr~ predicate_
    }

    TileOperatorNode <|-- GemmNode
    TileOperatorNode <|-- GemmSPNode
    TileOperatorNode <|-- ParallelOpNode
```

This hierarchy helps distinguish operation classes by their roles in computation patterns, memory accesses, and synchronization.

Sources: [src/op/gemm.h:103-121](), [src/op/gemm_sp.h:80-92](), [src/op/parallel.h:87-131]()

## Operation Compilation Flow

TileLang operations bridge user-facing DSL constructs to low-level hardware instruction sets via multiple phases:

### 1. Construction Phase

Operations are constructed from Python-facing APIs (e.g., `T.gemm`, `T.copy`) that invoke registered C++ constructors. These deserialize input parameters such as buffers, dimensions, transpose flags, and policy annotations to populate operator nodes.

- `GemmNode` parses operands, transpose booleans, dimension sizes, warp policies, and optional barriers [src/op/gemm.cc:66-135]().
- `GemmSPNode` extends `GemmNode` for structured sparsity, adding metadata buffer `E` and transpose flags [src/op/gemm_sp.cc:88-133]().

### 2. Layout Inference Phase

Each operator implements a method to infer buffer layouts and data distribution across threads and warps:

| Operator Type       | Inference Behavior                          | Details                                      |
|---------------------|--------------------------------------------|----------------------------------------------|
| GEMM / GEMM_SP      | Target-specific resolution of `GemmImpl`  | Uses policies and target backends for layout [src/op/gemm.h:151-152](), [src/op/gemm_sp.h:121-122]() |
| Copy                | Selection between normal copy and TMA copy| Infers SIMT thread-to-data layouts            |
| Reduction           | Selects collective layout and reducer plans| Manages epochs and AllReduce templates        |
| Parallel loops      | Infers constraints and connected data layouts | Supports predicate generation                  |

### 3. Lowering Phase

Lowering translates operator representations into backend-specific TIR code, utilizing intrinsics and hardware primitives.

```mermaid
graph LR
    subgraph "RegistryBasedDispatch"
        Op["TileOperatorLower"]
        Reg["ResolveOpImpl"]
        Impl["OpImplLower"]
        
        Op --> Reg
        Reg --> Impl
    end
    
    subgraph "ImplementationExamples"
        Impl --> L1["LowerNormalCopy"]
        Impl --> L2["LowerCPAsync"]
        Impl --> L3["LowerParallelLoop"]
        Impl --> L4["LowerAtomicAdd"]
        Impl --> L5["LowerGemm"]
    end
```

Sources: [src/op/gemm.h:149-152](), [src/op/gemm_sp.h:119-120](), [src/op/parallel.h:145-146]()

## Diagrams Linking Natural Language Terms to Code Entities

### System Names to Code Entity Mapping (Operations)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        U1["PerformMatrixMultiply"]
        U2["ReduceAlongDim"]
        U3["ParallelLoopOverTile"]
        U4["MoveDataBetweenBuffers"]
        U5["AtomicUpdateGlobalMemory"]
    end

    subgraph "TileLangCodeEntitySpace"
        C1["T.gemm / GemmNode"]
        C2["T.reduce_sum / ReduceOpNode"]
        C3["T.Parallel / ParallelOpNode"]
        C4["T.copy / CopyNode"]
        C5["T.atomic_add / AtomicAddNode"]
        
        R1["ResolveGemmImpl"]
        R2["ResolveReduceImpl"]
        R3["LayoutInference / PassConfig"]
        R4["ResolveCopyImpl"]
        R5["ResolveAtomicAddImpl"]
        
        L1["tl::AllReduce::run"]
        L2["LoopPartitioning"]
        L3["Hardware Intrinsic MMA Calls"]
        L4["LowerNormalCopy"]
        L5["atomicAdd PTX"]
    end

    U1 --> C1
    U2 --> C2
    U3 --> C3
    U4 --> C4
    U5 --> C5
    
    C1 --> R1
    R1 --> L3
    C2 --> R2
    R2 --> L1
    C3 --> R3
    R3 --> L2
    C4 --> R4
    R4 --> L4
    C5 --> R5
    R5 --> L5
```

Sources: [src/op/gemm.cc:37-54](), [src/op/gemm_sp.cc:38-54](), [src/op/gemm.h:149-152]()

### High-Level Operation Dispatch Flow

```mermaid
flowchart TD
    A["User-level DSL call: T.gemm(...)"] --> B["TileOperatorNode Subclass: GemmNode"]
    B --> C["InferLayout() (layout inference phase)"]
    C --> D["ResolveGemmImpl (backend-specific layout and policy)"]
    D --> E["Lower() (code generation phase)"]
    E --> F["Generate TIR with hardware intrinsics (mma, wgmma)"]
    F --> G["Target backend compiler (e.g., nvcc, hipcc)"]
    G --> H["Executable GPU kernel"]
```

Sources: [src/op/gemm.h:149-152](), [src/op/gemm.cc:37-54]()

## Operation Categories

For in-depth technical details on each operation type, proceed to the respective child pages:

- **[GEMM Operations](#7.1)** — Document `gemm`, `gemm_sp`, blockscaled GEMM, configurations, transpose modes, and warp allocation policies. For details, see [GEMM Operations](#7.1) [src/op/gemm.h:103-197](), [src/op/gemm_sp.h:80-158]().
- **[Tensor Core and Matrix Instructions](#7.2)** — Explain WGMMA, TCGEN5MMA, MFMA instruction selection and lowering. For details, see [Tensor Core and Matrix Instructions](#7.2) [src/op/gemm.h:115-118]().
- **[Copy and Data Movement](#7.3)** — Document copy operations, TMA bulk copy, `ldmatrix`/`stmatrix`, and `cp.async`. For details, see [Copy and Data Movement](#7.3).
- **[Reduction Operations](#7.4)** — Document `reduce_sum`/`max`/`min`, `cumsum`, warp-level reductions, reducer v2 epochs, and AllReduce templates. For details, see [Reduction Operations](#7.4).
- **[Parallel and Loop Operations](#7.5)** — Document `ParallelOp`, loop layout inference, and predicate generation. For details, see [Parallel and Loop Operations](#7.5) [src/op/parallel.h:32-177]().
- **[Atomic and Utility Operations](#7.6)** — Document `atomic_add`, `fill`, math intrinsics, clamp, and other utility operations. For details, see [Atomic and Utility Operations](#7.6).

Sources: [src/op/gemm.h:103-197](), [src/op/gemm_sp.h:80-158](), [src/op/parallel.h:32-177]()

---

