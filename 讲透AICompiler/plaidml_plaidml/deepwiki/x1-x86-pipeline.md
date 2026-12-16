<!-- source: DeepWiki mcp.deepwiki.com · repo plaidml/plaidml · extra page X86 Pipeline · fetched 2026-11-17 -->

# X86 Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [cmake/third_party/xsmm.cmake](cmake/third_party/xsmm.cmake)
- [pmlc/dialect/xsmm/ir/ops.cc](pmlc/dialect/xsmm/ir/ops.cc)
- [pmlc/dialect/xsmm/ir/ops.h](pmlc/dialect/xsmm/ir/ops.h)
- [pmlc/dialect/xsmm/ir/ops.td](pmlc/dialect/xsmm/ir/ops.td)
- [pmlc/dialect/xsmm/tests/roundtrip.mlir](pmlc/dialect/xsmm/tests/roundtrip.mlir)
- [pmlc/rt/xsmm.cc](pmlc/rt/xsmm.cc)
- [pmlc/target/x86/CMakeLists.txt](pmlc/target/x86/CMakeLists.txt)
- [pmlc/target/x86/passes.h](pmlc/target/x86/passes.h)
- [pmlc/target/x86/passes.td](pmlc/target/x86/passes.td)
- [pmlc/target/x86/pipeline.cc](pmlc/target/x86/pipeline.cc)
- [pmlc/target/x86/tests/xsmm_call.mlir](pmlc/target/x86/tests/xsmm_call.mlir)
- [pmlc/target/x86/tests/xsmm_lowering.mlir](pmlc/target/x86/tests/xsmm_lowering.mlir)
- [pmlc/target/x86/tests/xsmm_unary_call.mlir](pmlc/target/x86/tests/xsmm_unary_call.mlir)
- [pmlc/target/x86/xsmm_lowering.cc](pmlc/target/x86/xsmm_lowering.cc)

</details>



The X86 Pipeline is a specialized compilation and optimization pipeline in PlaidML that targets the X86 architecture. This page provides technical documentation of the pipeline's structure, components, and key optimizations. The pipeline transforms high-level machine learning operations through multiple stages of optimization before generating efficient machine code for X86 processors.

For information about other backends in PlaidML, see [Backends](#4).

## Pipeline Overview

The X86 Pipeline serves as one of the primary backend targets in the PlaidML compiler infrastructure. It takes high-level operations from frameworks like Keras, ONNX, or OpenVINO and progressively transforms them through multiple intermediate representations (IR) until reaching optimized LLVM code that can be compiled to machine code.

A key feature of the X86 backend is its integration with libxsmm, a library specialized for small matrix multiplications on X86 architectures, which provides significant performance benefits for common ML operations.

```mermaid
flowchart TD
    subgraph "Input Sources"
        HLF["High-level ML Frameworks"]
    end
    
    subgraph "X86 Pipeline"
        Stage1["Stage 1: High-Level Optimizations"]
        Stage2["Stage 2: Memory & Parallelism Optimization"]
        Stage3["Stage 3: Lower Level Transformations"]
        Stage4["Stage 4: Backend Specific & LLVM"]
    end
    
    subgraph "Output"
        LLVM["LLVM IR"]
        MC["Machine Code"]
    end
    
    HLF --> Stage1
    Stage1 --> Stage2
    Stage2 --> Stage3
    Stage3 --> Stage4
    Stage4 --> LLVM
    LLVM --> MC
```

Sources: [pmlc/target/x86/pipeline.cc:395-402]()

## Pipeline Stages

The X86 Pipeline is divided into four sequential stages, each responsible for specific transformations and optimizations. Each stage builds upon the previous stage's output, progressively lowering the representation towards executable code.

### Stage 1: High-Level Optimizations

The first stage focuses on high-level algebraic optimizations and preparing the representation for more detailed transformations.

```mermaid
flowchart LR
    subgraph "Stage 1: High-Level Optimizations"
        direction TB
        InlineLayers["Inline Layers"]
        AlgebraicOpt["Algebraic Optimization"]
        ComputeBounds["Compute Bounds"]
        PadConstraints["Pad Constraints"]
        Canonical["Canonicalization"]
        CSE["Common Subexpression Elimination"]
        TileToLinalg["Tile to Linalg Conversion"]
        ReorderLayouts["Reorder Layouts"]
    end
    
    InlineLayers --> AlgebraicOpt --> ComputeBounds --> PadConstraints --> Canonical --> CSE --> TileToLinalg --> ReorderLayouts
```

Key passes in Stage 1 include:

| Pass | Purpose |
|------|---------|
| Inline Layers | Inlines layer operations to reduce abstraction overhead |
| Algebraic Optimization | Applies algebraic simplifications and transformations |
| Compute Bounds | Determines bounds for various operations |
| Pad Constraints | Adds padding to tensors as needed for operations |
| Canonicalization | Canonicalizes the IR for consistency |
| CSE | Eliminates common subexpressions |
| Tile to Linalg Conversion | Converts from the Tile dialect to the Linalg dialect |
| Reorder Layouts | Optimizes data layouts for efficient memory access |

Sources: [pmlc/target/x86/pipeline.cc:259-287]()

### Stage 2: Memory and Parallelism Optimization

The second stage focuses on optimizing memory access patterns, introducing parallelism, and applying stencil patterns for optimized execution.

```mermaid
flowchart LR
    subgraph "Stage 2: Memory & Parallelism Optimization"
        direction TB
        LinalgToPXA["Linalg to PXA Lowering"]
        StencilGEMM["Stencil TPP GEMM"]
        Fusion["Fusion"]
        TileAccumulate["Tile Accumulate"]
        CPUThread["CPU Threading"]
        MemRefOpt["Memory Optimization"]
        Localize["Localize"]
        ResizeTmps["Resize Temporaries"]
        StencilTPP["Stencil TPP Operations"]
    end
    
    LinalgToPXA --> StencilGEMM --> Fusion --> TileAccumulate --> CPUThread --> MemRefOpt --> Localize --> ResizeTmps --> StencilTPP
```

Key passes in Stage 2 include:

| Pass | Purpose |
|------|---------|
| Linalg to PXA Lowering | Converts from the Linalg dialect to the PXA dialect |
| Stencil TPP GEMM | Applies stencil patterns to matrix multiplications for libxsmm acceleration |
| Fusion | Fuses operations to improve locality and reduce memory traffic |
| Tile Accumulate | Tiles accumulation operations for better cache utilization |
| CPU Threading | Introduces parallelism with OpenMP |
| Memory Optimization | Optimizes memory data flow and allocation |
| Localize | Localizes memory accesses for better cache utilization |
| Resize Temporaries | Optimizes the size of temporary buffers |
| Stencil TPP Operations | Applies stencil patterns to unary and binary operations |

Sources: [pmlc/target/x86/pipeline.cc:289-360]()

### Stage 3: Lower Level Transformations

The third stage lowers the representation to more general MLIR dialects, preparing it for backend-specific transformations.

```mermaid
flowchart LR
    subgraph "Stage 3: Lower Level Transformations"
        direction TB
        PXAToAffine["PXA to Affine"]
        LICM["Loop Invariant Code Motion"]
        LowerAffine["Lower Affine"]
        CollapseParallel["Collapse Parallel Loops"]
        SCFToOpenMP["SCF to OpenMP"]
        FoldConstant["Fold Constant Cast"]
        SplitClosure["Split Closure"]
    end
    
    PXAToAffine --> LICM --> LowerAffine --> CollapseParallel --> SCFToOpenMP --> FoldConstant --> SplitClosure
```

Key passes in Stage 3 include:

| Pass | Purpose |
|------|---------|
| PXA to Affine | Converts from the PXA dialect to the Affine dialect |
| Loop Invariant Code Motion | Moves loop-invariant code out of loops |
| Lower Affine | Lowers from the Affine dialect to the Standard dialect |
| Collapse Parallel Loops | Collapses nested parallel loops for better parallelism |
| SCF to OpenMP | Converts SCF parallel operations to OpenMP operations |
| Fold Constant Cast | Folds constant casts for better performance |
| Split Closure | Splits closures for better optimization |

Sources: [pmlc/target/x86/pipeline.cc:362-384]()

### Stage 4: Backend Specific & LLVM

The final stage applies backend-specific transformations and lowers to LLVM IR.

```mermaid
flowchart LR
    subgraph "Stage 4: Backend Specific & LLVM"
        direction TB
        BoundsCheck["Bounds Check"]
        LowerToLLVM["Lower to LLVM"]
        TraceLink["Trace Linking"]
        ProfileLink["Profile Linking"]
        ReconcileCasts["Reconcile Unrealized Casts"]
    end
    
    BoundsCheck --> LowerToLLVM --> TraceLink --> ProfileLink --> ReconcileCasts
```

Key passes in Stage 4 include:

| Pass | Purpose |
|------|---------|
| Bounds Check | Adds bounds checking for memory accesses (optional) |
| Lower to LLVM | Converts operations to the LLVM dialect |
| Trace Linking | Links trace operations to runtime functions |
| Profile Linking | Links profile operations to runtime functions (optional) |
| Reconcile Unrealized Casts | Reconciles unrealized casts in the IR |

Sources: [pmlc/target/x86/pipeline.cc:386-394]()

## XSMM Integration

A key feature of the X86 backend is its integration with libxsmm, a high-performance library for small matrix multiplications optimized for X86 architectures. This integration provides significant performance improvements for common machine learning operations.

```mermaid
flowchart LR
    subgraph "XSMM Integration Flow"
        direction TB
        PXA["PXA Generic Op"]
        StencilOp["Stencil TPP GEMM Op"]
        XSMMOps["XSMM Dialect Operations"]
        LLVMCalls["LLVM Function Calls"]
        LIBXSMM["libxsmm Kernels"]
    end
    
    subgraph "Stage 2"
        StencilPass["Stencil Pass"]
    end
    
    subgraph "Stage 3"
        XSMMLowering["XSMM Lowering"]
    end
    
    subgraph "Stage 4"
        LLVMLowering["LLVM Lowering"]
    end
    
    PXA --> |"Stage 2"| StencilPass
    StencilPass --> StencilOp
    StencilOp --> |"Stage 3"| XSMMLowering
    XSMMLowering --> XSMMOps
    XSMMOps --> |"Stage 4"| LLVMLowering
    LLVMLowering --> LLVMCalls
    LLVMCalls --> |"Runtime"| LIBXSMM
```

### XSMM Dialect

The XSMM dialect provides operations for interfacing with libxsmm:

1. **GEMM Operations**
   - `GemmDispatchF32Op`: Configures and obtains a handle to a single-precision GEMM kernel
   - `GemmInvokeF32Op`: Invokes a previously dispatched GEMM kernel
   - `BRGemmDispatchF32Op`: Configures a batch-reduced GEMM kernel
   - `BRGemmInvokeF32Op`: Invokes a batch-reduced GEMM kernel

2. **Unary Operations**
   - `UnaryDispatchOp`: Configures a unary operation kernel (ReLU, tanh, etc.)
   - `UnaryInvokeOp`: Invokes a unary operation kernel

3. **Binary Operations**
   - `BinaryDispatchOp`: Configures a binary operation kernel (add, multiply, etc.)
   - `BinaryInvokeOp`: Invokes a binary operation kernel

Sources: [pmlc/dialect/xsmm/ir/ops.td:97-465]()

### Stencil Passes

The stencil passes identify operations that can be accelerated using libxsmm and apply stencil patterns to optimize memory access and computation:

1. **StencilTppGemmPass**: Identifies matrix multiplication operations and applies stencil patterns
2. **StencilTppUnaryPass**: Identifies unary operations and applies stencil patterns
3. **StencilTppBinaryPass**: Identifies binary operations and applies stencil patterns

The stencil passes use a cost model based on a pre-computed heatmap of performance measurements to determine the most efficient tiling and stencil configuration.

Sources: [pmlc/target/x86/pipeline.cc:183-247]()

### XSMM Lowering

The XSMM lowering pass, implemented as part of the `LowerPXAToAffinePass`, converts PXA generic operations to XSMM dialect operations:

```mermaid
flowchart TD
    subgraph "XSMM Lowering Process"
        direction TB
        PatternMatch["Pattern Matching"]
        StrideAnalysis["Stride Analysis"]
        DispatchCreation["Dispatch Creation"]
        InvokeCreation["Invoke Creation"]
    end
    
    PatternMatch --> StrideAnalysis --> DispatchCreation --> InvokeCreation
```

The lowering process involves:
1. Pattern matching to identify operations with kernels like "tpp_gemm"
2. Analyzing stride patterns of operands
3. Creating XSMM dispatch operations with appropriate configuration
4. Creating XSMM invoke operations with the correct operands

Sources: [pmlc/target/x86/xsmm_lowering.cc:557-577]()

### XSMM Runtime

The XSMM runtime provides the interface between XSMM dialect operations and libxsmm:

```mermaid
flowchart LR
    subgraph "XSMM Runtime Components"
        direction TB
        DispatchFunctions["Dispatch Functions"]
        InvokeFunctions["Invoke Functions"]
        TypeConversion["Type Conversion"]
        MemoryLayout["Memory Layout Management"]
    end
    
    DispatchFunctions --> LibXSMM["libxsmm API"]
    InvokeFunctions --> LibXSMM
    TypeConversion --> DispatchFunctions & InvokeFunctions
    MemoryLayout --> DispatchFunctions & InvokeFunctions
```

Key runtime functions include:
- `plaidml_rt_xsmm_gemm_dispatch_f32`: Configures and obtains a handle to a GEMM kernel
- `plaidml_rt_xsmm_gemm_invoke_f32`: Invokes a GEMM kernel
- `plaidml_rt_xsmm_unary_dispatch`: Configures a unary operation kernel
- `plaidml_rt_xsmm_unary_invoke`: Invokes a unary operation kernel

Sources: [pmlc/rt/xsmm.cc:17-454]()

## Key Optimizations

### Tile and Fusion Optimization

The X86 pipeline applies several tiling and fusion optimizations to improve memory locality and parallelism:

1. **Stencil TPP GEMM**: Applies stencil patterns to matrix multiplications, which tiles the operations into smaller blocks that can be processed efficiently by libxsmm.

2. **Fusion**: Fuses multiple operations to improve locality and reduce memory traffic. This includes fusion across multiple loop nests and fusion of operations within a single loop nest.

3. **CPU Threading**: Introduces OpenMP parallelism to take advantage of multiple CPU cores.

Sources: [pmlc/target/x86/pipeline.cc:298-323]()

### Memory Optimization

The pipeline includes several passes that optimize memory usage:

1. **Memory Data Flow Optimization**: Optimizes the data flow between operations to reduce memory traffic.

2. **Localize**: Localizes memory accesses to improve cache utilization by keeping frequently accessed data in cache.

3. **Resize Temporaries**: Optimizes the size of temporary buffers to reduce memory usage.

Sources: [pmlc/target/x86/pipeline.cc:335-343]()

### XSMM-Specific Optimizations

The pipeline includes optimizations specifically tailored for libxsmm:

1. **Heatmap-Based Cost Model**: Uses a pre-computed heatmap of performance measurements to determine the best tiling and stencil configuration.

2. **Batch-Reduced GEMM**: Optimizes batched matrix multiplications by reducing across the batch dimension.

3. **Stride Optimization**: Analyzes and optimizes stride patterns for efficient memory access.

Sources: [pmlc/target/x86/pipeline.cc:183-203](), [pmlc/target/x86/xsmm_lowering.cc:79-102]()

## Example: Matrix Multiplication

To illustrate how the X86 Pipeline transforms a high-level operation, let's trace how a matrix multiplication gets transformed through the pipeline:

```mermaid
flowchart TD
    subgraph "Matrix Multiplication Transformation"
        direction TB
        HighLevel["High-Level MatMul Operation"]
        TileOp["Tile Dialect: Generic Operation with Affine Maps"]
        PXAOp["PXA Dialect: Parallel Execution with Affine Maps"]
        StencilOp["Stencil TPP GEMM: Tiled for libxsmm"]
        XSMMOp["XSMM Dialect: Dispatch and Invoke Operations"]
        LLVMOp["LLVM Dialect: Function Calls to Runtime"]
    end
    
    HighLevel --> |"Stage 1"| TileOp
    TileOp --> |"Stage 2 (Beginning)"| PXAOp
    PXAOp --> |"Stage 2 (Stencil Pass)"| StencilOp
    StencilOp --> |"Stage 3 (XSMM Lowering)"| XSMMOp
    XSMMOp --> |"Stage 4 (LLVM Lowering)"| LLVMOp
```

1. **High-Level Representation**: A matrix multiplication from a high-level framework (e.g., `C = A * B`)

2. **Tile Dialect**: Converted to a generic operation with affine maps defining the access patterns
   ```
   %0 = pxa.generic (%C[%i, %j]) <addf> @tpp_gemm(%A[%i, %k], %B[%k, %j]) tile: [M, N, K]
   ```

3. **PXA Dialect**: Lowered to the PXA dialect, introducing parallelism and affine memory accesses

4. **Stencil TPP GEMM**: Identified as a candidate for libxsmm acceleration and tiled accordingly

5. **XSMM Dialect**: Converted to XSMM dispatch and invoke operations
   ```
   %ptr = xsmm.gemm.dispatch.f32 [M, N, K], [lda, ldb, ldc]
   xsmm.gemm.invoke.f32 %ptr, %C[...] = %A[...], %B[...]
   ```

6. **LLVM Dialect**: Lowered to LLVM function calls to the XSMM runtime
   ```
   %ptr = call @plaidml_rt_xsmm_gemm_dispatch_f32(...)
   call @plaidml_rt_xsmm_gemm_invoke_f32(%ptr, %A_ptr, %B_ptr, %C_ptr)
   ```

Sources: [pmlc/target/x86/tests/xsmm_lowering.mlir:10-22](), [pmlc/target/x86/tests/xsmm_call.mlir:296-317]()

## Summary

The X86 Pipeline in PlaidML provides a comprehensive set of transformations and optimizations for executing machine learning operations on X86 architectures. By leveraging MLIR's multi-level approach and integrating with specialized libraries like libxsmm, it achieves high performance while maintaining flexibility.

The pipeline's four-stage architecture allows for a systematic approach to transformation, starting from high-level optimizations and progressively lowering to more concrete representations. The integration with libxsmm provides significant performance benefits for common operations like matrix multiplication.

---

