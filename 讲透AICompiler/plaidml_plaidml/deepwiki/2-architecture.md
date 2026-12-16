<!-- source: DeepWiki mcp.deepwiki.com · repo plaidml/plaidml · page 2 Architecture · fetched 2026-11-17 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [README.md](README.md)
- [cmake/third_party/xsmm.cmake](cmake/third_party/xsmm.cmake)
- [plaidml/edsl/__init__.py](plaidml/edsl/__init__.py)
- [plaidml/edsl/edsl.h](plaidml/edsl/edsl.h)
- [plaidml/edsl/ffi.cc](plaidml/edsl/ffi.cc)
- [plaidml/edsl/ffi.h](plaidml/edsl/ffi.h)
- [plaidml/edsl/tests/edsl_test.cc](plaidml/edsl/tests/edsl_test.cc)
- [plaidml/edsl/tests/edsl_test.py](plaidml/edsl/tests/edsl_test.py)
- [pmlc/ast/ast.cc](pmlc/ast/ast.cc)
- [pmlc/ast/ast.h](pmlc/ast/ast.h)
- [pmlc/ast/ast_ops.cc](pmlc/ast/ast_ops.cc)
- [pmlc/ast/builder.cc](pmlc/ast/builder.cc)
- [pmlc/ast/eval.cc](pmlc/ast/eval.cc)
- [pmlc/dialect/tile/ir/ops.cc](pmlc/dialect/tile/ir/ops.cc)
- [pmlc/dialect/tile/ir/ops.h](pmlc/dialect/tile/ir/ops.h)
- [pmlc/dialect/tile/ir/ops.td](pmlc/dialect/tile/ir/ops.td)
- [pmlc/dialect/tile/ir/util.cc](pmlc/dialect/tile/ir/util.cc)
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
- [pmlc/util/enums.td](pmlc/util/enums.td)

</details>



This document describes the high-level architecture of PlaidML, an advanced and portable tensor compiler that enables deep learning on CPUs and other hardware. PlaidML sits underneath common machine learning frameworks (such as Keras, ONNX, and nGraph), enabling users to access any hardware supported by PlaidML's backends. This page focuses on the core architecture, compiler pipeline, and how the various components interact to transform high-level tensor operations into optimized machine code.

For information about the EDSL (Embedded Domain-Specific Language) API, see [Core Components](#2.1).
For information about the X86 backend's details, see [X86 Backend](#4.1).

## High-Level Architecture

PlaidML's architecture is designed to transform high-level tensor operations from machine learning frameworks into optimized machine code for different hardware targets.

```mermaid
graph TD
    subgraph "Machine Learning Frameworks"
        K["Keras"]
        O["ONNX"]
        N["nGraph/OpenVINO"]
    end

    subgraph "PlaidML Core"
        E["EDSL - Embedded DSL"]
        OPS["Operation Library"]
        EXEC["Execution Engine"]
    end

    subgraph "PlaidML Compiler (PMLC)"
        subgraph "Dialects"
            T["Tile Dialect"]
            PXA["PXA Dialect"]
            STDX["StdX Dialect"]
            LLVM["LLVM Dialect"]
        end
        
        subgraph "Backends"
            X86["X86 Target"]
            OTHER["Other Targets"]
        end
        
        PASSES["Optimization Passes"]
    end

    K --> E
    O --> E
    N --> E
    
    E --> T
    T --> PXA
    PXA --> STDX
    STDX --> LLVM
    
    OPS --> E
    E --> EXEC
    
    T --> PASSES
    PXA --> PASSES
    PASSES --> X86
    PASSES --> OTHER
```

Sources:
- `README.md`
- `plaidml/edsl/edsl.h`
- `pmlc/target/x86/pipeline.cc`

## Core Components

### EDSL (Embedded Domain-Specific Language)

The EDSL is PlaidML's programming interface that allows users and ML frameworks to define tensor operations. It provides a tensor-based programming model similar to TensorFlow or PyTorch but focused on compilation rather than immediate execution.

The EDSL is defined in C++ (`plaidml/edsl/edsl.h`) and Python (`plaidml/edsl/__init__.py`), with key components:

| Component | Description |
|-----------|-------------|
| `TensorDim` | Represents a symbolic dimension of a tensor |
| `TensorIndex` | Represents an index for tensor operations |
| `Tensor` | Represents a tensor with a specific shape and data type |
| `Contraction` | Builds tensor contractions (e.g., matrix multiplication) |
| `Placeholder` | Creates a placeholder tensor for input/output |

Example showing matrix multiplication definition in the EDSL:

```python
def dot(A, B):
    I, J, K = TensorDims(3)
    i, j, k = TensorIndexes(3)
    A.bind_dims(I, K)
    B.bind_dims(K, J)
    return Contraction().outShape(I, J).outAccess(i, j).sum(A[i, k] * B[k, j])
```

The EDSL constructs are first translated into an Abstract Syntax Tree (AST) defined in `pmlc/ast/ast.h` and then lowered to the Tile dialect for further compilation.

```mermaid
graph TD
    subgraph "EDSL API"
        TD["TensorDim"]
        TI["TensorIndex"]
        T["Tensor"]
        C["Contraction"]
        P["Placeholder"]
    end
    
    subgraph "AST (Abstract Syntax Tree)"
        EN["ExprNode"]
        ENC["ExprNodeContraction"]
        ENI["ExprNodeInput"]
        PN["PolyNode"]
        DN["DimNode"]
    end
    
    subgraph "MLIR Dialects"
        TileD["Tile Dialect"]
        CONT["tile.contract"]
        RESH["tile.reshape"]
    end
    
    TD --> DN
    TI --> PN
    T --> EN
    C --> ENC
    P --> ENI
    
    ENC --> CONT
    EN --> RESH
    DN --> TileD
    PN --> TileD
```

Sources:
- `plaidml/edsl/edsl.h`
- `plaidml/edsl/__init__.py`
- `plaidml/edsl/tests/edsl_test.cc`
- `pmlc/ast/ast.h`
- `pmlc/ast/builder.cc`

### MLIR Dialects

PlaidML uses a series of MLIR dialects to represent tensor operations at different levels of abstraction:

#### Tile Dialect

The Tile dialect is the initial MLIR representation of tensor operations with high-level semantics. It includes operations for contractions, reshaping, and other tensor manipulations.

Key operations include:

| Operation | Description |
|-----------|-------------|
| `tile.contract` | Tensor contractions (matrix multiplication) |
| `tile.reshape` | Reshapes tensors to different dimensions |
| `tile.argsort` | Sorts tensors and returns indices |
| `tile.gather` | Gathers elements from a tensor |
| `tile.scatter` | Scatters elements into a tensor |

The central operation is `ContractionOp`, which represents tensor contractions with various aggregation and combination kinds:

```cpp
// From pmlc/dialect/tile/ir/ops.td
def ContractionOp : TileOp<"contract", [
  NoSideEffect,
  MaterializeOperandsOpInterface
]> {
  let arguments = (ins
    EltwiseAny:$init,
    Variadic<EltwiseAny>:$operands,
    AggregationKind:$agg,
    CombinationKind:$combo,
    AffineMapAttr:$sink,
    AffineMapArrayAttr:$srcs,
    OptionalAttr<IntegerSetAttr>:$cons,
    // ...
  );
  let results = (outs RankedTensorOf<[AnyScalar]>:$result);
  // ...
}
```

#### PXA Dialect

The PXA (Parallel execution of Affine) dialect focuses on representing parallel affine operations, which are critical for efficient execution on CPUs and other parallel architectures.

#### StdX Dialect

The StdX dialect extends MLIR's Standard dialect with additional operations needed for PlaidML's compilation flow.

#### XSMM Dialect

The XSMM dialect provides a bridge to LIBXSMM, a library for optimized small matrix multiplications on x86 architectures. It includes operations for dispatching and invoking LIBXSMM kernels:

| Operation | Description |
|-----------|-------------|
| `xsmm.gemm.dispatch.f32` | Queries LIBXSMM's code registry for a GEMM kernel |
| `xsmm.gemm.invoke.f32` | Invokes a previously queried LIBXSMM kernel |
| `xsmm.brgemm.dispatch.f32` | Dispatches a batched GEMM kernel |
| `xsmm.unary.dispatch` | Dispatches a unary operation kernel |
| `xsmm.binary.dispatch` | Dispatches a binary operation kernel |

Sources:
- `pmlc/dialect/tile/ir/ops.td`
- `pmlc/dialect/tile/ir/ops.cc`
- `pmlc/dialect/xsmm/ir/ops.td`

## Compiler Pipeline

The PlaidML compiler pipeline transforms high-level tensor operations into optimized machine code through a series of stages. The pipeline is defined in `pmlc/target/x86/pipeline.cc` and consists of four main stages:

```mermaid
flowchart TD
    HL[High-level ML Framework] --> EDSL[PlaidML EDSL]
    EDSL --> AST[Abstract Syntax Tree]
    AST --> TILE[Tile Dialect]
    
    TILE --> TileToPXA[Tile to PXA Conversion]
    TileToPXA --> PXA[PXA Dialect]
    
    PXA --> Stage1["Stage 1: High-Level Optimizations
    - Algebraic Optimizations
    - Layout Reordering
    - Bounds Computation"]
    
    Stage1 --> Stage2["Stage 2: Fusion & Memory Optimization
    - Tiling
    - Stencil Application
    - Fusion
    - Vectorization"]
    
    Stage2 --> Stage3["Stage 3: Lower Level Transformations
    - PXA to Affine
    - Affine to SCF/OpenMP
    - Cast Folding"]
    
    Stage3 --> Stage4["Stage 4: Backend Specific
    - XSMM Lowering (for X86)
    - Bounds Checking
    - Convert to LLVM"]
    
    Stage4 --> LLVM[LLVM IR]
    LLVM --> MC[Machine Code]
```

### Stage 1: High-Level Optimizations

This stage focuses on algebraic optimizations, layout reordering, and bounds computation. Implemented in the `pipelineBuilderStage1` function [pmlc/target/x86/pipeline.cc:259-287]():

```cpp
void pipelineBuilderStage1(OpPassManager &pm) {
  pm.addNestedPass<func::FuncOp>(layer::createInlineLayersPass());
  pm.addNestedPass<func::FuncOp>(tile::createAlgebraicOptPass());
  pm.addNestedPass<func::FuncOp>(tile::createComputeBoundsPass());
  pm.addNestedPass<func::FuncOp>(tile::createPadConstraintsPass());
  pm.addPass(createCanonicalizerPass());
  pm.addPass(createCSEPass());
  // ...
  pm.addPass(pmlc::conversion::tile_to_linalg::createLowerTileToLinalgPass());
  pm.addNestedPass<func::FuncOp>(linalgx::createRegulateDepthwisePass());
  if (util::getEnvVar("PLAIDML_REORDER_DISABLE").empty())
    pm.addNestedPass<func::FuncOp>(createReorderLayoutsPass());
  else
    pm.addNestedPass<func::FuncOp>(createReorderWeightLayoutsPass());
  // ...
}
```

### Stage 2: Fusion and Memory Optimization

This stage applies optimization passes for memory usage, including fusion, tiling, and vectorization. Implemented in the `pipelineBuilderStage2` function [pmlc/target/x86/pipeline.cc:289-360]():

```cpp
void pipelineBuilderStage2(OpPassManager &pm, const Options &options) {
  unsigned maxThreads = options.getNumThreads();
  IVLOG(1, "Number of threads: " << maxThreads);

  pm.addPass(pmlc::conversion::linalg_to_pxa::createLowerLinalgToPXAPass());
  // ...
  pm.addNestedPass<func::FuncOp>(
      createStencilTppGemmPass(/*numThreads=*/maxThreads,
                               /*isBatched=*/true));
  // ...
  pm.addNestedPass<func::FuncOp>(
      pxa::createFusionPass(/*memoryActivityThreshold=*/0,
                            /*minimumThreads=*/maxThreads,
                            /*exactlyMatch=*/false,
                            /*tiledFusion=*/true,
                            /*loopDepth=*/0,
                            /*singleOutput=*/false,
                            /*avoidReductionIndexes=*/true));
  // ...
  pm.addNestedPass<func::FuncOp>(pxa::createTileAccumulatePass());
  pm.addNestedPass<func::FuncOp>(pxa::createCPUThreadPass(maxThreads));
  // ...
}
```

Key passes include stencil application for TPP (Tensor Processing Primitives) GEMM operations, fusion passes that combine operations to reduce memory traffic, and tiling passes for better cache utilization.

### Stage 3: Lower-Level Transformations

This stage lowers the representation to more concrete forms, transforming PXA operations to Affine, then to SCF/OpenMP for parallel execution. Implemented in the `pipelineBuilderStage3` function [pmlc/target/x86/pipeline.cc:362-384]():

```cpp
void pipelineBuilderStage3(OpPassManager &pm) {
  pm.addPass(createLowerPXAToAffinePass());
  pm.addPass(createLoopInvariantCodeMotionPass());
  // ...
  pm.addPass(createLowerAffinePass());
  // ...
  pm.addNestedPass<func::FuncOp>(createCollapseParallelLoopsPass());
  pm.addPass(createConvertSCFToOpenMPPass());
  // ...
  pm.addNestedPass<func::FuncOp>(createFoldConstantCastPass());
  // ...
}
```

### Stage 4: Backend-Specific Transformations

This final stage applies backend-specific transformations and lowers the representation to LLVM IR. Implemented in the `pipelineBuilderStage4` function [pmlc/target/x86/pipeline.cc:386-394]():

```cpp
void pipelineBuilderStage4(OpPassManager &pm) {
  if (pmlc::util::getEnvVar("PLAIDML_BOUNDS_CHECK") == "1")
    pm.addNestedPass<func::FuncOp>(stdx::createBoundsCheckPass());
  pm.addPass(createLowerToLLVMPass());
  pm.addPass(createTraceLinkingPass());
  if (pmlc::util::getEnvVar("PLAIDML_PROFILE") == "1")
    pm.addPass(createProfileLinkingPass());
  pm.addPass(createReconcileUnrealizedCastsPass());
}
```

The complete pipeline is assembled in the `pipelineBuilder` function [pmlc/target/x86/pipeline.cc:396-402]():

```cpp
void pipelineBuilder(OpPassManager &pm) {
  Options options;
  pipelineBuilderStage1(pm);
  pipelineBuilderStage2(pm, options);
  pipelineBuilderStage3(pm);
  pipelineBuilderStage4(pm);
}
```

Sources:
- `pmlc/target/x86/pipeline.cc`
- `pmlc/target/x86/passes.h`
- `pmlc/target/x86/passes.td`

## Backends

### X86 Backend

The X86 backend is the primary backend in the current version of PlaidML, providing optimized code generation for X86 CPUs. It heavily leverages LIBXSMM, a library for small matrix multiplications optimized for X86 architectures.

#### X86 Pipeline

The X86 backend pipeline applies specific optimizations for X86 architectures:

```mermaid
graph TD
    PXA["PXA Dialect"] --> StencilApply["Stencil Application
    - Find optimal matrix patterns
    - Apply stencil for GEMM ops
    - Split stencils for efficiency"]
    
    StencilApply --> XSMMLowering["XSMM Lowering
    - Convert PXA to XSMM ops
    - Generate dispatch calls
    - Handle batched operations"]
    
    XSMMLowering --> Affine["Affine/OpenMP
    - Parallelize with OpenMP
    - Loop transformations"]
    
    Affine --> LLVM["LLVM IR Generation"]
    
    subgraph "External Dependencies"
        LIBXSMM["LIBXSMM Library"]
    end
    
    LLVM --> LIBXSMM
```

#### XSMM Integration

A key component of the X86 backend is the integration with LIBXSMM, which provides highly optimized implementations of matrix multiplication for X86 processors.

The XSMM integration consists of:
1. **XSMM Dialect**: A specialized MLIR dialect for representing XSMM operations
2. **XSMM Lowering**: Conversion of PXA operations to XSMM operations
3. **XSMM Runtime**: Runtime support functions for invoking LIBXSMM

The XSMM lowering process is implemented in `pmlc/target/x86/xsmm_lowering.cc` and converts operations like matrix multiplication, represented in the PXA dialect as `pxa.generic` with kernel name "tpp_gemm", to XSMM operations:

```cpp
// From pmlc/target/x86/xsmm_lowering.cc
LogicalResult GemmLowering::callSimpleGemm() {
  if (op.kernel() == "tpp_gemm") {
    auto dispatch = rewriter.create<xsmm::GemmDispatchF32Op>(
        loc, resultType,
        /*tile=*/tileAttr,
        /*leadingDims=*/leadingDimsAttr);

    rewriter.create<xsmm::GemmInvokeF32Op>(loc, ArrayRef<Type>(),
                                           /*ptr=*/dispatch,
                                           /*c=*/adaptor.outputs()[OPC_IDX],
                                           /*a=*/adaptor.inputs()[OPA_IDX],
                                           /*b=*/adaptor.inputs()[OPB_IDX],
                                           /*indices=*/collector.indices);
  } 
  // Other kernels like tpp_gemm_relu, tpp_gemm_bias, etc.
  // ...
}
```

The XSMM runtime functions provide the bridge between the XSMM operations and the LIBXSMM library:

```cpp
// From pmlc/rt/xsmm.cc
extern "C" int64_t plaidml_rt_xsmm_gemm_dispatch_f32(int32_t lda, int32_t ldb,
                                                     int32_t ldc, int32_t m,
                                                     int32_t n, int32_t k) {
  // Prepare parameters for LIBXSMM
  libxsmm_gemm_shape l_shape;
  l_shape.m = n_int;  // Note: axes are transposed
  l_shape.n = m_int;
  l_shape.k = k_int;
  l_shape.lda = ldb_int;
  l_shape.ldb = lda_int;
  l_shape.ldc = ldc_int;
  l_shape.a_in_type = LIBXSMM_DATATYPE_F32;
  l_shape.b_in_type = LIBXSMM_DATATYPE_F32;
  l_shape.out_type = LIBXSMM_DATATYPE_F32;
  l_shape.comp_type = LIBXSMM_DATATYPE_F32;

  // Dispatch the GEMM kernel
  auto sgemm = libxsmm_dispatch_gemm_v2(l_shape, l_flags, l_prefetch_flags);

  return reinterpret_cast<int64_t>(sgemm);
}
```

LIBXSMM is included as a third-party library, configured in `cmake/third_party/xsmm.cmake`.

#### Stencil Application

A key optimization in the X86 backend is the application of stencils for matrix operations. This involves identifying patterns in the computation that can be optimized using LIBXSMM's kernels.

The stencil application is implemented in several passes:
- `createStencilTppGemmPass()`: For matrix multiplication operations
- `createStencilTppUnaryPass()`: For unary operations like relu
- `createStencilTppBinaryPass()`: For binary operations like addition

These passes identify the optimal tiling and apply a stencil that leverages LIBXSMM's optimized kernels.

Sources:
- `pmlc/target/x86/xsmm_lowering.cc`
- `pmlc/rt/xsmm.cc`
- `cmake/third_party/xsmm.cmake`
- `pmlc/target/x86/CMakeLists.txt`
- `pmlc/target/x86/tests/xsmm_lowering.mlir`

## Framework Integration

PlaidML integrates with several machine learning frameworks to provide optimized execution on various hardware platforms:

### Keras Integration

PlaidML integrates with Keras, allowing deep learning models defined in Keras to be compiled and executed with PlaidML's optimized backends. As mentioned in the README [README.md:62-65]():

> As a component under [Keras], PlaidML can accelerate training workloads with customized or automatically-generated Tile code. It works especially well on GPUs, and it doesn't require use of CUDA/cuDNN on Nvidia hardware, while achieving comparable performance.

### ONNX Integration

PlaidML supports ONNX, a standard format for representing machine learning models. This allows models trained in frameworks like PyTorch or TensorFlow to be executed with PlaidML.

### nGraph Integration

PlaidML integrates with Intel's nGraph compiler stack, extending the capabilities of specialized deep-learning hardware and making it easier to optimize subgraphs for different devices.

As noted in the README [README.md:57-60]():

> As a component within the [nGraph Compiler stack], PlaidML further extends the capabilities of specialized deep-learning hardware (especially GPUs,) and makes it both easier and faster to access or make use of subgraph-level optimizations that would otherwise be bounded by the compute limitations of the device.

Sources:
- `README.md`

## Summary

PlaidML's architecture is designed to transform high-level tensor operations from machine learning frameworks into optimized machine code. The system uses a series of MLIR dialects for representing operations at different levels of abstraction, with specialized backends for different hardware targets. The X86 backend, in particular, leverages LIBXSMM to provide highly optimized matrix operations on X86 processors. The compilation pipeline applies a series of optimizations at different stages, including algebraic optimizations, fusion, tiling, and vectorization.

---

