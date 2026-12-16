<!-- source: DeepWiki mcp.deepwiki.com · repo plaidml/plaidml · page 4 Backends · fetched 2026-11-17 -->

# Backends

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



This page documents the different backend targets supported by PlaidML. A backend in PlaidML is a code generation target that transforms high-level tensor operations into optimized code for specific hardware platforms. Currently, PlaidML's primary backend target is X86, which is covered in detail in this document. For documentation about individual backend pipelines, see [X86 Backend](#4.1).

## Backend Architecture

PlaidML backends sit between high-level machine learning operations and the low-level code that executes on the target hardware. Each backend is responsible for implementing a series of compiler passes that transform the input intermediate representation (IR) into progressively lower-level forms, ultimately resulting in executable code.

```mermaid
flowchart TD
    subgraph "High-Level IR"
        TILE["Tile Dialect"]
    end
    
    subgraph "Mid-Level IR"
        PXA["PXA Dialect"]
        AFFINE["Affine Dialect"]
    end
    
    subgraph "Low-Level IR"
        SCF["SCF/OpenMP"]
        STDX["StdX Dialect"]
        LLVM["LLVM IR"]
    end
    
    subgraph "Backends"
        X86["X86 Backend"]
        CUDA["CUDA Backend"]
        OTHER["Other Backends"]
    end
    
    TILE --> PXA
    PXA --> AFFINE
    AFFINE --> SCF
    SCF --> STDX
    STDX --> LLVM
    
    X86 --> |"Implements Pipeline"| LLVM
    CUDA --> |"Implements Pipeline"| LLVM
    OTHER --> |"Implements Pipeline"| LLVM
```

Sources: [pmlc/target/x86/pipeline.cc:396-402]()

## Backend Pipeline Structure

Each backend in PlaidML implements a multi-stage compilation pipeline that progressively lowers high-level operations to executable code. The pipeline is typically divided into stages that handle different aspects of the transformation process.

```mermaid
flowchart TD
    subgraph "Backend Pipeline"
        direction LR
        STAGE1["Stage 1: High-Level Optimizations"]
        STAGE2["Stage 2: Fusion & Memory Optimization"]
        STAGE3["Stage 3: Lower Level Transformations"]
        STAGE4["Stage 4: Backend Specific"]
    end
    
    INPUT["Input IR (Tile Dialect)"] --> STAGE1
    STAGE1 --> STAGE2
    STAGE2 --> STAGE3
    STAGE3 --> STAGE4
    STAGE4 --> OUTPUT["Output IR (LLVM)"]
    
    subgraph "Stage 1 Operations"
        INLINE["Inline Layers"]
        ALG_OPT["Algebraic Optimization"]
        BOUNDS["Compute Bounds"]
        PAD["Pad Constraints"]
        LINALG["Lower to Linalg"]
    end
    
    subgraph "Stage 2 Operations"
        PXA_LOWER["Lower to PXA"]
        FUSION["Fusion"]
        TILING["Tiling"]
        THREAD["CPU Thread"]
        MEM_OPT["Memory Optimization"]
    end
    
    subgraph "Stage 3 Operations"
        AFFINE_LOWER["Lower PXA to Affine"]
        SCF_LOWER["Lower to SCF"]
        OPENMP["Convert to OpenMP"]
    end
    
    subgraph "Stage 4 Operations"
        BOUNDS_CHECK["Bounds Checking"]
        LLVM_LOWER["Lower to LLVM"]
        LINK["Runtime Function Linking"]
    end
```

Sources: [pmlc/target/x86/pipeline.cc:259-394]()

## The X86 Backend

The X86 backend is the primary backend in PlaidML, designed to generate optimized code for x86 architectures. It makes extensive use of specialized libraries like LIBXSMM for optimized matrix operations.

### X86 Backend Pipeline

The X86 backend pipeline consists of four major stages:

1. **Stage 1**: High-level algebraic optimizations and layout transformations
   - Inlines operations from the layer dialect
   - Performs algebraic optimizations on tile operations
   - Computes operation bounds
   - Lowers tile operations to linalg operations
   - Reorders memory layouts for better performance

2. **Stage 2**: Fusion and memory optimizations
   - Lowers linalg operations to PXA (Parallel eXecution of Affine)
   - Applies tiling and fusion of operations
   - Handles CPU threading
   - Performs memory data flow optimizations
   - Applies stencil optimizations for specific patterns
   
3. **Stage 3**: Lower-level transformations
   - Lowers PXA operations to affine operations
   - Lowers affine operations to SCF (Structured Control Flow)
   - Converts SCF to OpenMP for parallelism
   - Performs constant folding and other optimizations
   
4. **Stage 4**: Backend-specific transformations
   - Applies bounds checking if enabled
   - Lowers operations to LLVM IR
   - Links with runtime functions

Sources: [pmlc/target/x86/pipeline.cc:259-394]()

### Key X86 Backend Passes

The X86 backend implements a variety of passes that transform the IR at different stages of compilation:

| Pass Name | Purpose | Stage |
|-----------|---------|-------|
| `CollapseParallelLoopsPass` | Collapses nested parallel loops into a single loop | Stage 3 |
| `LowerPXAToAffinePass` | Converts PXA dialect operations to affine operations | Stage 3 |
| `ConvertStandardToLLVMPass` | Converts standard and extended standard operations to LLVM | Stage 4 |
| `FoldConstantCastPass` | Materializes casts of constants to their target type | Stage 3 |
| `StencilTppGemmPass` | Applies stencil patterns for optimized GEMM operations | Stage 2 |
| `StencilTppUnaryPass` | Applies stencil patterns for optimized unary operations | Stage 2 |
| `StencilTppBinaryPass` | Applies stencil patterns for optimized binary operations | Stage 2 |

Sources: [pmlc/target/x86/passes.h:17-47](), [pmlc/target/x86/passes.td:6-104]()

## XSMM Integration

A key feature of the X86 backend is its integration with LIBXSMM, a library specialized for small matrix operations that provides highly optimized implementations for x86 architectures.

### LIBXSMM Overview

LIBXSMM (Library for Small Matrix Multiplications) is a specialized library that provides optimized implementations of matrix multiplication and related operations for small matrix sizes on x86 architectures. PlaidML integrates LIBXSMM to accelerate common operations in deep learning workloads.

```mermaid
flowchart LR
    subgraph "PlaidML"
        PXA["PXA Operations"]
        XSMM_DIALECT["XSMM Dialect"]
        RUNTIME["Runtime Functions"]
    end
    
    subgraph "LIBXSMM"
        LIBXSMM_CORE["LIBXSMM Core"]
        GEMM["GEMM Functions"]
        BRGEMM["Batched GEMM"]
        UNARY["Unary Operations"]
        BINARY["Binary Operations"]
    end
    
    PXA --> |"Lowering"| XSMM_DIALECT
    XSMM_DIALECT --> |"Dispatch"| RUNTIME
    RUNTIME --> |"Call"| LIBXSMM_CORE
    
    LIBXSMM_CORE --> GEMM
    LIBXSMM_CORE --> BRGEMM
    LIBXSMM_CORE --> UNARY
    LIBXSMM_CORE --> BINARY
```

Sources: [cmake/third_party/xsmm.cmake:1-55](), [pmlc/rt/xsmm.cc:1-79]()

### XSMM Dialect

PlaidML defines a dedicated XSMM dialect that provides a set of operations for interacting with LIBXSMM. The XSMM dialect operations generally follow a "dispatch and invoke" pattern:

1. **Dispatch operations**: Generate optimized code for a specific operation shape and parameters
2. **Invoke operations**: Execute the previously generated code on actual data

Key operation types include:

- **GEMM operations**: Basic matrix multiplication (`GemmDispatchF32Op`, `GemmInvokeF32Op`)
- **Extended GEMM operations**: Matrix multiplication with additional operations like ReLU or bias addition
- **Batched GEMM operations**: Operations for batched matrix multiplications
- **Unary/Binary operations**: Element-wise operations on tensors

Sources: [pmlc/dialect/xsmm/ir/ops.td:97-467]()

### XSMM Lowering

The X86 backend includes a pass that lowers PXA generic operations to XSMM operations. This process involves:

1. Analyzing the operation to determine if it matches known patterns (GEMM, unary, binary)
2. Extracting operation parameters (dimensions, strides)
3. Creating appropriate XSMM dispatch and invoke operations

The lowering process is particularly specialized for GEMM operations, with different variants handling regular GEMM, batched GEMM, and batched GEMM with offsets.

Sources: [pmlc/target/x86/xsmm_lowering.cc:34-702]()

## Runtime Integration

The X86 backend generates code that calls into runtime functions for executing optimized operations. These runtime functions act as bridges between the generated code and the underlying libraries like LIBXSMM.

```mermaid
sequenceDiagram
    participant APP as "Application"
    participant EXEC as "PlaidML Executor"
    participant XSMM_DISP as "XSMM Dispatch"
    participant XSMM_INV as "XSMM Invoke"
    participant LIBXSMM as "LIBXSMM Library"
    
    APP->>EXEC: Execute tensor operation
    EXEC->>XSMM_DISP: plaidml_rt_xsmm_gemm_dispatch_f32
    XSMM_DISP->>LIBXSMM: libxsmm_dispatch_gemm_v2
    LIBXSMM-->>XSMM_DISP: Return function pointer
    XSMM_DISP-->>EXEC: Return function handle
    EXEC->>XSMM_INV: plaidml_rt_xsmm_gemm_invoke_f32
    XSMM_INV->>LIBXSMM: Execute optimized code
    LIBXSMM-->>XSMM_INV: Operation completed
    XSMM_INV-->>EXEC: Return result
    EXEC-->>APP: Operation complete
```

Sources: [pmlc/rt/xsmm.cc:17-233]()

## Key Files and Components

The backend system in PlaidML is organized around several key files and components:

| Component | Description | Location |
|-----------|-------------|----------|
| X86 Pipeline | Defines the stages of X86 backend compilation | [pmlc/target/x86/pipeline.cc]() |
| X86 Passes | Header defining X86 backend passes | [pmlc/target/x86/passes.h]() |
| XSMM Dialect | Definition of XSMM operations | [pmlc/dialect/xsmm/ir/ops.td]() |
| XSMM Lowering | Code to lower PXA operations to XSMM | [pmlc/target/x86/xsmm_lowering.cc]() |
| XSMM Runtime | Runtime functions for XSMM operations | [pmlc/rt/xsmm.cc]() |
| LIBXSMM Integration | CMake code for integrating LIBXSMM | [cmake/third_party/xsmm.cmake]() |

Sources: [pmlc/target/x86/CMakeLists.txt:1-87]()

## Backend Registration

Each backend in PlaidML must register its pipeline with the compiler registry. This registration makes the backend available for use in the compilation process.

For example, the X86 backend registers its pipeline stages as follows:

```mermaid
flowchart TD
    subgraph "X86 Backend Registration"
        REG1["registerStage1Pipeline"]
        REG2["registerStage2Pipeline"]
        REG3["registerStage3Pipeline"]
        REG4["registerStage4Pipeline"]
    end
    
    REG1 --> |"x86-stage1"| PIPELINE["PMLC Compiler Pipeline"]
    REG2 --> |"x86-stage2"| PIPELINE
    REG3 --> |"x86-stage3"| PIPELINE
    REG4 --> |"x86-stage4"| PIPELINE
```

Sources: [pmlc/target/x86/pipeline.cc:404-418]()

---

