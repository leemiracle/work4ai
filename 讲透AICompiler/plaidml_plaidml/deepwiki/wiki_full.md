# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plaidml/__init__.py](plaidml/__init__.py)
- [plaidml/plaidml_setup.py](plaidml/plaidml_setup.py)

</details>



PlaidML is an advanced and portable tensor compiler designed to enable deep learning on diverse hardware platforms, including laptops, embedded devices, and systems where the available computing hardware lacks traditional deep learning support. This page provides a high-level introduction to PlaidML's architecture, components, and purpose.

For details about specific components, see [Architecture](#2) and [Core Components](#2.1). For information about the compilation process, see [Compiler Pipeline](#2.2).

## What is PlaidML?

PlaidML serves as a bridging layer that sits underneath common machine learning frameworks, enabling them to target hardware that might otherwise be unsupported. It achieves this through a sophisticated compilation pipeline that translates high-level operations into optimized code for various hardware targets.

The project currently focuses on x86 CPUs with AVX2/AVX512 support, with particular emphasis on performance optimization through advanced compiler techniques.

```mermaid
flowchart TB
    subgraph "Machine Learning Frameworks"
        Keras["Keras"]
        ONNX["ONNX"]
        nGraph["nGraph/OpenVINO"]
    end

    subgraph "PlaidML"
        EDSL["Embedded DSL (EDSL)"]
        Compiler["PlaidML Compiler"]
        Runtime["Execution Engine"]
    end

    subgraph "Hardware Targets"
        x86["Intel/AMD CPUs (AVX2/AVX512)"]
    end

    Keras --> EDSL
    ONNX --> EDSL
    nGraph --> EDSL
    
    EDSL --> Compiler
    Compiler --> Runtime
    Runtime --> x86
```

Sources: [README.md:47-65]()

## Core Components

PlaidML consists of three main components:

1. **Embedded Domain-Specific Language (EDSL)**: A C++/Python embedded language that improves programmability and serves as the entry point for machine learning operations.

2. **Compiler Pipeline**: Built using MLIR (Multi-Level Intermediate Representation), the compiler transforms high-level operations through a series of dialects and optimization passes.

3. **Execution Engine**: Responsible for running the compiled code on the target hardware with optimal performance.

```mermaid
flowchart LR
    subgraph "PlaidML Core"
        EDSL["EDSL\nplaidml/edsl"]
        OPS["Operation Library"]
        EXEC["Execution Engine\nplaidml/exec"]
    end

    subgraph "PlaidML Compiler (PMLC)"
        subgraph "MLIR Dialects"
            TILE["Tile Dialect"]
            PXA["PXA Dialect"]
            STDX["StdX Dialect"]
            LLVM["LLVM Dialect"]
        end
        
        PASSES["Optimization Passes"]
    end

    EDSL --> TILE
    TILE --> PXA --> STDX --> LLVM
    OPS --> EDSL
    LLVM --> EXEC
    
    TILE --> PASSES
    PXA --> PASSES
    PASSES --> TILE
    PASSES --> PXA
```

Sources: [README.md:22-32](), [plaidml/__init__.py:17-24](), [plaidml/plaidml_setup.py:12-14]()

## Compilation Pipeline

PlaidML transforms machine learning operations through a multi-stage compilation pipeline:

```mermaid
flowchart TB
    ML["ML Framework Operation"]
    EDSL["PlaidML EDSL"]
    AST["Abstract Syntax Tree"]
    TILE["Tile Dialect (High-level IR)"]
    PXA["PXA Dialect (Parallel Execution)"]
    OPT["Optimization Passes"]
    LLVM["LLVM IR"]
    MC["Machine Code"]
    
    ML --> EDSL --> AST --> TILE --> PXA --> OPT --> LLVM --> MC
    
    subgraph "Optimization Passes"
        HLO["High-Level Optimizations"]
        FUSION["Fusion & Memory Optimization"]
        LL["Low-Level Transformations"]
        BACKEND["Backend-Specific Optimizations"]
    end
    
    OPT --- HLO
    OPT --- FUSION
    OPT --- LL
    OPT --- BACKEND
```

Sources: [README.md:22-32](), [plaidml/plaidml_setup.py:83-98]()

## Framework Integration

PlaidML integrates with several machine learning frameworks, allowing them to run on hardware that might otherwise be unsupported:

```mermaid
flowchart LR
    subgraph "ML Frameworks"
        KERAS["Keras"]
        ONNX["ONNX"]
        NGRAPH["nGraph/OpenVINO"]
    end
    
    subgraph "PlaidML"
        BRIDGE["Framework Bridges"]
        CORE["PlaidML Core"]
    end
    
    KERAS --> BRIDGE
    ONNX --> BRIDGE
    NGRAPH --> BRIDGE
    
    BRIDGE --> CORE
```

Sources: [README.md:53-66]()

## Supported Hardware and Networks

PlaidML currently focuses on x86 CPUs with vectorization support:

- Intel CPUs with AVX2 and AVX512
- AMD CPUs with AVX2 and AVX512

PlaidML has been validated with several popular neural network architectures from Keras:

| Network Type | Validated Networks |
|-------------|-------------------|
| CNNs | Inception v3, ResNet50, VGG19, VGG16, Xception, DenseNet |

Sources: [README.md:124-145]()

## Getting Started

Setting up PlaidML involves:

1. **Installation**: Using conda environment for cross-platform compatibility
2. **Device Configuration**: Running the setup script to select appropriate hardware
3. **Target Selection**: Choosing the compiler configuration that matches your hardware

The `plaidml_setup.py` script guides users through this process, detecting available hardware, allowing selection of default devices and targets, and testing the setup with a simple matrix multiplication.

Sources: [README.md:70-101](), [plaidml/plaidml_setup.py:28-107]()

## Recent Developments

PlaidML has recently been restructured to address performance, programmability, and portability needs. Key improvements include:

- Adoption of MLIR, an extensible compiler infrastructure
- Extensive work on low-level intermediate representations
- Creation of the C++/Python embedded domain-specific language (EDSL)

PlaidML development now occurs on the `plaidml-v1` branch, which serves as a research project to rapidly prototype new compiler optimizations.

Sources: [README.md:11-45]()

---

# Page: Architecture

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

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plaidml/__init__.py](plaidml/__init__.py)
- [plaidml/op/lib/ops.cc](plaidml/op/lib/ops.cc)
- [plaidml/op/op.h](plaidml/op/op.h)
- [plaidml/op/op_test.cc](plaidml/op/op_test.cc)
- [plaidml/plaidml_setup.py](plaidml/plaidml_setup.py)
- [plaidml/testenv.h](plaidml/testenv.h)
- [pmlc/dialect/tile/tests/constant-fold.mlir](pmlc/dialect/tile/tests/constant-fold.mlir)

</details>



This document details the fundamental libraries and components that constitute the PlaidML machine learning framework. These components form the basis for defining, compiling, and executing machine learning computations on various hardware targets. For information about how these components are organized in the compilation pipeline, see [Compiler Pipeline](#2.2).

## Core Architecture

PlaidML's core consists of several key components that work together to enable machine learning operations:

```mermaid
graph TD
    subgraph "User-Facing Components"
        EDSL["plaidml::edsl (Embedded DSL)"]
        OPS["plaidml::op (Operation Library)"]
        EXEC["plaidml::exec (Execution Engine)"]
        SETTINGS["plaidml::settings"]
    end
    
    subgraph "Internal Implementation"
        OPLIB["plaidml::op::lib (Operation Implementations)"]
        DETAILS["plaidml::op::details (Operation Bindings)"]
        FFI["plaidml::ffi (Foreign Function Interface)"]
    end
    
    EDSL --> OPLIB
    OPS --> DETAILS
    DETAILS --> FFI
    OPLIB --> FFI
    FFI --> EXEC
    SETTINGS --> EXEC
```

Sources:
- [plaidml/__init__.py:17-18]()
- [plaidml/op/op.h:9-25]()
- [plaidml/op/lib/ops.cc:16-18]()

## EDSL (Embedded Domain-Specific Language)

The EDSL is PlaidML's primary interface for defining tensor computations. It provides a language embedded in C++ and Python that allows users to express complex mathematical operations on tensors.

### Key Abstractions

| Abstraction | Purpose |
|-------------|---------|
| `TensorShape` | Defines the shape and data type of a tensor |
| `Placeholder` | Creates a tensor with a specific shape that will later be bound to data |
| `TensorDims` | Symbolic dimension variables for tensor shapes |
| `TensorIndexes` | Index variables for accessing elements of tensors |
| `Contraction` | High-level operation for expressing complex tensor operations |

Example usage of these abstractions can be seen in the PlaidML setup script, where a simple matrix multiplication is defined.

Sources:
- [plaidml/plaidml_setup.py:83-91]()
- [plaidml/op/op_test.cc:17-23]()

## Operation Library

The Operation Library (`plaidml::op`) provides implementations of common machine learning operations built on top of the EDSL. These operations can be composed to create complex neural network architectures.

```mermaid
flowchart LR
    USER["User Code"] --> OPS["plaidml::op"]
    OPS --> DETAILS["plaidml::op::details"]
    DETAILS --> OPLIB["plaidml::op::lib"]
    OPLIB --> EDSL["plaidml::edsl"]
    
    subgraph "Operation Categories"
        MATH["Mathematical (abs, add, mul, etc.)"]
        ACTIVATION["Activations (relu, sigmoid, etc.)"]
        CONVOLUTION["Convolution Operations"]
        REDUCTION["Reductions (sum, max, etc.)"]
        TRANSFORMATION["Transformations (reshape, transpose, etc.)"]
    end
    
    OPS --> MATH
    OPS --> ACTIVATION
    OPS --> CONVOLUTION
    OPS --> REDUCTION
    OPS --> TRANSFORMATION
```

Sources:
- [plaidml/op/op.h:157-798]()
- [plaidml/op/lib/ops.cc:439-606]()
- [plaidml/op/op_test.cc:21-47]()

### Operation Implementation Pattern

Operations in PlaidML follow a consistent pattern:

1. Operations are declared in `plaidml/op/op.h`
2. Implementations are provided in `plaidml/op/lib/ops.cc`
3. Operations are accessed via the `plaidml::op` namespace
4. Each operation creates a tensor expression using the EDSL

Some operations are simple functions (like `abs`, `all`, etc.), while others are implemented as classes with builder patterns (like `convolution`, `pool`, etc.) to support complex configurations.

Sources:
- [plaidml/op/op.h:157-165]()
- [plaidml/op/op.h:198-335]() - Convolution operation example
- [plaidml/op/lib/ops.cc:439-448]() - Abs implementation

## Execution Engine

The Execution Engine (`plaidml::exec`) is responsible for compiling and running PlaidML programs on hardware devices. It provides the bridge between the abstract tensor operations defined using EDSL and the actual computation on hardware.

```mermaid
sequenceDiagram
    participant User
    participant Program as "plaidml::Program"
    participant Exec as "plaidml::exec"
    participant Device as "Hardware Device"
    
    User->>Exec: list_devices()
    Exec->>User: available devices
    User->>Program: Create Program
    User->>Exec: run(program, inputs)
    Exec->>Device: Execute Program
    Device->>Exec: Results
    Exec->>User: Return Results
```

Key functionality:
- Device enumeration and selection
- Program compilation
- Memory management
- Program execution

Sources:
- [plaidml/plaidml_setup.py:41-42]()
- [plaidml/plaidml_setup.py:98]()
- [plaidml/testenv.h:32-44]()

## Settings and Configuration

PlaidML's settings system (`plaidml::settings`) enables users to configure the framework for their specific environment. It manages settings such as device selection, compiler targets, and optimization parameters.

Key settings include:
- `PLAIDML_DEVICE`: Selects the hardware device for execution
- `PLAIDML_TARGET`: Selects the compiler target
- `PLAIDML_SETTINGS`: Path to the settings file

The `plaidml_setup.py` script provides an interactive interface for configuring these settings.

Sources:
- [plaidml/__init__.py:18]()
- [plaidml/plaidml_setup.py:62-77]()
- [plaidml/plaidml_setup.py:102-106]()

## Data Flow through Core Components

The following diagram illustrates the typical flow of data through PlaidML's core components:

```mermaid
flowchart TD
    subgraph "User Code"
        UD["Define Tensor Shapes"]
        UP["Create Placeholders"]
        UO["Apply Operations"]
        UC["Create Program"]
        UE["Execute Program"]
    end
    
    subgraph "PlaidML Core"
        EDSL["plaidml::edsl"]
        OPS["plaidml::op"]
        PROG["plaidml::Program"]
        EXEC["plaidml::exec"]
    end
    
    subgraph "Execution"
        DEV["Hardware Device"]
    end
    
    UD --> UP
    UP --> EDSL
    UP --> UO
    UO --> OPS
    OPS --> EDSL
    EDSL --> UC
    UC --> PROG
    PROG --> UE
    UE --> EXEC
    EXEC --> DEV
    DEV --> EXEC
    EXEC --> UE
```

Sources:
- [plaidml/plaidml_setup.py:83-98]()
- [plaidml/op/op_test.cc:21-24]()

## Integration with Frameworks

PlaidML's core components support integration with various machine learning frameworks through bridges that translate framework operations to PlaidML operations. For more details on framework integration, see [Framework Integration](#5).

Sources:
- [plaidml/__init__.py:1-25]()

---

# Page: Compiler Pipeline

# Compiler Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [cmake/third_party/xsmm.cmake](cmake/third_party/xsmm.cmake)
- [plaidml/__init__.py](plaidml/__init__.py)
- [plaidml/edsl/__init__.py](plaidml/edsl/__init__.py)
- [plaidml/edsl/edsl.h](plaidml/edsl/edsl.h)
- [plaidml/edsl/ffi.cc](plaidml/edsl/ffi.cc)
- [plaidml/edsl/ffi.h](plaidml/edsl/ffi.h)
- [plaidml/edsl/tests/edsl_test.cc](plaidml/edsl/tests/edsl_test.cc)
- [plaidml/edsl/tests/edsl_test.py](plaidml/edsl/tests/edsl_test.py)
- [plaidml/plaidml_setup.py](plaidml/plaidml_setup.py)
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



This document describes the end-to-end compilation flow in PlaidML, from high-level tensor operations to optimized machine code. It explains the different stages of compilation, key transformations, and optimization passes that make PlaidML efficient for various hardware targets. For information about specific dialects, see [MLIR Dialects](#3).

## Overview

The PlaidML compiler pipeline transforms high-level tensor operations defined through the EDSL (Embedded Domain-Specific Language) into optimized executable code. The pipeline consists of four main stages, each applying a series of transformations and optimizations to progressively lower the representation from high-level operations to machine code.

```mermaid
flowchart TB
    subgraph "Input"
        EDSL["EDSL Definition"]
    end

    subgraph "Stage 1: High-Level Optimizations"
        ALG["Algebraic Optimization"]
        BOUNDS["Compute Bounds"]
        LAYOUT["Layout Reordering"]
    end

    subgraph "Stage 2: Fusion & Memory Optimization"
        TILE_OPS["Tiling"]
        FUSION["Fusion"]
        THREAD["Threading"]
        LOCALIZE["Localize Memory"]
    end

    subgraph "Stage 3: Lower Level Transformations"
        PXA_TO_AFFINE["PXA to Affine"]
        AFFINE_TO_SCF["Affine to SCF"]
        SCF_TO_OMP["SCF to OpenMP"]
    end

    subgraph "Stage 4: Backend Specific"
        XSMM["XSMM Lowering"]
        BOUNDS_CHECK["Bounds Checking"]
        LLVM_CONV["Convert to LLVM"]
    end

    subgraph "Output"
        LLVM_IR["LLVM IR"]
        MACHINE["Machine Code"]
    end

    EDSL --> ALG
    ALG --> BOUNDS --> LAYOUT

    LAYOUT --> TILE_OPS
    TILE_OPS --> FUSION --> THREAD --> LOCALIZE

    LOCALIZE --> PXA_TO_AFFINE
    PXA_TO_AFFINE --> AFFINE_TO_SCF --> SCF_TO_OMP

    SCF_TO_OMP --> XSMM
    XSMM --> BOUNDS_CHECK --> LLVM_CONV

    LLVM_CONV --> LLVM_IR --> MACHINE
```

Sources: [pmlc/target/x86/pipeline.cc:258-402](pmlc/target/x86/pipeline.cc:258-402)

## Dialect Progression

The compilation process involves a sequence of dialect transformations, lowering the representation from high-level to progressively lower-level dialects.

```mermaid
flowchart LR
    EDSL["EDSL"] --> AST["Abstract Syntax Tree"]
    AST --> TILE["Tile Dialect"]
    
    TILE --> LINALG["Linalg Dialect"]
    LINALG --> PXA["PXA Dialect"]
    
    PXA --> AFFINE["Affine Dialect"]
    AFFINE --> SCF["SCF Dialect"]
    SCF --> OPENMP["OpenMP Dialect"]
    
    OPENMP --> STDX["StdX Dialect"]
    STDX --> STD["Std Dialect"]
    
    STD --> LLVM["LLVM Dialect"]
    LLVM --> MC["Machine Code"]
    
    style TILE fill:#ddd
    style PXA fill:#ddd
    style STDX fill:#ddd
```

Sources: [pmlc/target/x86/pipeline.cc:363-376](pmlc/target/x86/pipeline.cc:363-376), [pmlc/target/x86/pipeline.cc:386-394](pmlc/target/x86/pipeline.cc:386-394)

## Compilation Stages

### Stage 1: High-Level Optimizations

This stage focuses on high-level algebraic optimizations, layout optimizations, and computation of tensor bounds. It prepares operations for more efficient execution in later stages.

Key passes:
- `InlineLayersPass`: Inlines layer operations
- `AlgebraicOptPass`: Simplifies algebraic expressions
- `ComputeBoundsPass`: Computes tensor dimension bounds
- `PadConstraintsPass`: Adds padding for better alignment
- `ReorderLayoutsPass`: Optimizes data layouts for efficient access
- `TileToLinalgPass`: Lowers Tile dialect operations to Linalg dialect

Sources: [pmlc/target/x86/pipeline.cc:259-286](pmlc/target/x86/pipeline.cc:259-286)

### Stage 2: Fusion & Memory Optimization

This stage applies optimizations like tiling, fusion, and vectorization to improve memory access patterns and computational efficiency.

Key passes:
- `LinalgToPXAPass`: Converts Linalg operations to PXA (Parallel eXecution of Affine operations)
- `StencilTppGemmPass`: Applies stencil patterns for optimized GEMM operations
- `FusionPass`: Fuses operations to reduce memory traffic and improve locality
- `TileAccumulatePass`: Tiles operations for better cache usage
- `CPUThreadPass`: Adds threading for parallelism
- `MemRefDataFlowOptPass`: Optimizes memory access patterns
- `LocalizePass`: Localizes memory accesses
- `ResizeTmpsPass`: Resizes temporary buffers

Sources: [pmlc/target/x86/pipeline.cc:289-358](pmlc/target/x86/pipeline.cc:289-358)

### Stage 3: Lower Level Transformations

This stage lowers operations to more standard dialects and prepares for backend-specific optimizations.

Key passes:
- `LowerPXAToAffinePass`: Converts PXA operations to Affine dialect
- `LowerAffinePass`: Lowers Affine operations to SCF (Structured Control Flow)
- `CollapseParallelLoopsPass`: Collapses nested parallel loops
- `ConvertSCFToOpenMPPass`: Converts SCF operations to OpenMP for parallelism
- `FoldConstantCastPass`: Folds constant casts
- `SplitClosurePass`: Splits closures for better optimization

Sources: [pmlc/target/x86/pipeline.cc:362-383](pmlc/target/x86/pipeline.cc:362-383)

### Stage 4: Backend Specific Transformations

The final stage applies backend-specific optimizations and lowers to LLVM IR for code generation.

Key passes:
- `BoundsCheckPass`: Adds bounds checking (optional)
- `LowerToLLVMPass`: Lowers operations to LLVM dialect
- `TraceLinkingPass`: Links trace operations to runtime functions
- `ProfileLinkingPass`: Links profiling code (if enabled)
- `ReconcileUnrealizedCastsPass`: Cleans up remaining casts

Sources: [pmlc/target/x86/pipeline.cc:386-394](pmlc/target/x86/pipeline.cc:386-394)

## XSMM Integration

PlaidML integrates with LIBXSMM, a library for small matrix-matrix multiplications optimized for x86 architectures. This integration significantly improves performance for common tensor operations.

```mermaid
flowchart TB
    PXA_GENERIC["PXA Generic Op"] --> XSMM_DISPATCH["XSMM Dispatch Op"]
    XSMM_DISPATCH --> XSMM_INVOKE["XSMM Invoke Op"]
    
    subgraph "XSMM Operations"
        GEMM["GEMM"]
        GEMM_RELU["GEMM + ReLU"]
        GEMM_BIAS["GEMM + Bias"]
        BR_GEMM["Batch Reduced GEMM"]
    end
    
    XSMM_INVOKE --> GEMM
    XSMM_INVOKE --> GEMM_RELU
    XSMM_INVOKE --> GEMM_BIAS
    XSMM_INVOKE --> BR_GEMM
    
    GEMM --> LIBXSMM["libxsmm Runtime"]
    GEMM_RELU --> LIBXSMM
    GEMM_BIAS --> LIBXSMM
    BR_GEMM --> LIBXSMM
```

XSMM lowering processes PXA operations with specific "tpp_" kernels and converts them to appropriate XSMM operations:

1. XSMM dispatch operations generate optimized kernels for specific tensor dimensions
2. XSMM invoke operations execute these optimized kernels
3. Different variants support basic GEMM, GEMM+ReLU, GEMM+Bias, and batched GEMM operations

LIBXSMM provides highly optimized implementations for x86 architectures, including AVX, AVX2, and AVX-512 instruction sets.

Sources: [pmlc/target/x86/xsmm_lowering.cc:74-505](pmlc/target/x86/xsmm_lowering.cc:74-505), [pmlc/rt/xsmm.cc:17-385](pmlc/rt/xsmm.cc:17-385)

## Example Flow: From EDSL to Execution

This example shows how a simple matrix multiplication defined in EDSL flows through the compilation pipeline.

```mermaid
flowchart TD
    subgraph "1. EDSL Definition"
        CODE["dot(A, B) = Contraction().sum(A[i, k] * B[k, j])"]
    end
    
    subgraph "2. Tile Dialect"
        TILE["tile.contract add, mul, %cst, %A, %B\n{sink = (i,j), srcs = [(i,k), (k,j)]}"]
    end
    
    subgraph "3. PXA Dialect"
        PXA["pxa.generic<addf> @tpp_gemm(%A[i,k], %B[k,j])\ntile: [M, N, K]"]
    end
    
    subgraph "4. XSMM Dispatch & Invoke"
        XSMM_DISP["xsmm.gemm.dispatch.f32 [M, N, K], [ldA, ldB, ldC]"]
        XSMM_INV["xsmm.gemm.invoke.f32 %ptr, %C[i,j] = %A[i,k], %B[k,j]"]
    end
    
    subgraph "5. LLVM Dialect"
        LLVM_CALL["call @plaidml_rt_xsmm_gemm_invoke_f32(%ptr, %A, %B, %C)"]
    end
    
    CODE --> TILE --> PXA
    PXA --> XSMM_DISP --> XSMM_INV --> LLVM_CALL
```

The flow involves:
1. User defines a contraction in EDSL, specifying input tensors and how to combine them
2. The EDSL is converted to Tile dialect operations
3. Tile operations are lowered to PXA dialect with tiling information
4. PXA operations with "tpp_gemm" attribute are lowered to XSMM operations
5. XSMM operations are ultimately lowered to LLVM calls to LIBXSMM runtime functions

Sources: [plaidml/edsl/tests/edsl_test.py:19-24](plaidml/edsl/tests/edsl_test.py:19-24), [pmlc/target/x86/tests/xsmm_lowering.mlir:17-23](pmlc/target/x86/tests/xsmm_lowering.mlir:17-23)

## Key Optimization Passes

### Algebraic Optimization

The `AlgebraicOptPass` simplifies expressions based on algebraic identities, reducing computational complexity.

```
x + 0     → x
x * 1     → x
x * 0     → 0
x - x     → 0
x / x     → 1
```

Sources: [pmlc/dialect/tile/transforms/passes.h](pmlc/dialect/tile/transforms/passes.h)

### Layout Reordering

The `ReorderLayoutsPass` optimizes memory layouts for efficient access patterns, particularly for operations like convolutions and matrix multiplications.

| Original Layout | Optimized Layout | Benefit |
|-----------------|------------------|---------|
| NCHW            | NHWC             | Better cache locality for convolutions |
| Row-major       | Column-major     | Better GEMM performance on some architectures |
| Default         | Blocked          | Improved cache utilization |

Sources: [pmlc/target/x86/pipeline.cc:275-279](pmlc/target/x86/pipeline.cc:275-279)

### Fusion

The `FusionPass` combines multiple operations to reduce memory traffic and improve locality. Key fusion patterns include:

- Element-wise op + element-wise op
- GEMM + element-wise activation
- Convolution + bias add + activation

Sources: [pmlc/target/x86/pipeline.cc:298-323](pmlc/target/x86/pipeline.cc:298-323)

### Stencil Patterns for GEMM

The `StencilTppGemmPass` identifies matrix multiplication patterns and applies optimized stencil patterns for LIBXSMM:

1. Analyzes memory access patterns and tensor dimensions
2. Determines optimal tile sizes based on heatmap data
3. Replaces patterns with optimized XSMM operations

Sources: [pmlc/target/x86/pipeline.cc:228-235](pmlc/target/x86/pipeline.cc:228-235)

## Conclusion

The PlaidML compiler pipeline transforms high-level tensor operations through multiple stages of optimization to produce efficient executable code. Key components include:

1. Progressive lowering through multiple dialects (Tile → PXA → Affine → SCF → LLVM)
2. Extensive optimization at each stage (algebraic, layout, fusion, memory)
3. Integration with specialized libraries like LIBXSMM for high-performance implementations
4. Backend-specific optimizations for different hardware targets

This multi-stage approach allows PlaidML to efficiently execute tensor operations on a variety of hardware platforms while maintaining a convenient high-level programming interface.

---

# Page: MLIR Dialects

# MLIR Dialects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/third_party/llvm-project.cmake](cmake/third_party/llvm-project.cmake)
- [pmlc/conversion/pxa_to_affine/pxa_to_affine.cc](pmlc/conversion/pxa_to_affine/pxa_to_affine.cc)
- [pmlc/conversion/pxa_to_affine/tests/contract.mlir](pmlc/conversion/pxa_to_affine/tests/contract.mlir)
- [pmlc/conversion/stdx_to_llvm/stdx_to_llvm.cc](pmlc/conversion/stdx_to_llvm/stdx_to_llvm.cc)
- [pmlc/conversion/stdx_to_llvm/tests/pack.mlir](pmlc/conversion/stdx_to_llvm/tests/pack.mlir)
- [pmlc/dialect/pxa/ir/ops.cc](pmlc/dialect/pxa/ir/ops.cc)
- [pmlc/dialect/pxa/ir/ops.h](pmlc/dialect/pxa/ir/ops.h)
- [pmlc/dialect/pxa/ir/ops.td](pmlc/dialect/pxa/ir/ops.td)
- [pmlc/dialect/pxa/tests/normalize-memrefs.mlir](pmlc/dialect/pxa/tests/normalize-memrefs.mlir)
- [pmlc/dialect/stdx/ir/ops.cc](pmlc/dialect/stdx/ir/ops.cc)
- [pmlc/dialect/stdx/ir/ops.h](pmlc/dialect/stdx/ir/ops.h)
- [pmlc/dialect/stdx/ir/ops.td](pmlc/dialect/stdx/ir/ops.td)
- [pmlc/dialect/stdx/tests/roundtrip.mlir](pmlc/dialect/stdx/tests/roundtrip.mlir)
- [pmlc/dialect/tile/tests/constant-fold.mlir](pmlc/dialect/tile/tests/constant-fold.mlir)

</details>



This page provides an overview of the custom MLIR dialects used in PlaidML's compiler pipeline. It explains their purpose, relationship to the overall architecture, and how they fit into the compilation process. For details about the compiler pipeline itself, see [Compiler Pipeline](#2.2).

## Purpose and Scope

MLIR (Multi-Level Intermediate Representation) is a compiler infrastructure that provides a unified framework for implementing domain-specific compilers. MLIR uses "dialects" as a way to organize operations, types, and attributes into logical groups, each representing a specific level of abstraction or domain.

PlaidML defines several custom MLIR dialects that serve as progressive lowering steps in the compiler pipeline, transforming high-level tensor operations into progressively lower-level representations that can eventually be compiled to efficient machine code.

## Dialect Overview and Relationships

The following diagram illustrates the custom dialects in PlaidML and their relationships to other MLIR dialects:

```mermaid
graph TB
    subgraph "High-Level Representation"
        EDSL["PlaidML EDSL"]
        AST["Abstract Syntax Tree"]
    end
    
    subgraph "Custom PlaidML Dialects"
        TILE["Tile Dialect<br>(High-level tensor operations)"]
        PXA["PXA Dialect<br>(Parallel execution of affine operations)"]
        STDX["StdX Dialect<br>(Extensions to Standard dialect)"]
    end
    
    subgraph "MLIR Built-in Dialects"
        LINALG["Linalg Dialect"]
        AFFINE["Affine Dialect"]
        STD["Standard Dialect"]
        LLVM["LLVM Dialect"]
    end
    
    EDSL --> AST
    AST --> TILE
    
    TILE -- "TileToPXA" --> PXA
    TILE -- "TileToLinalg" --> LINALG
    
    PXA -- "PXAToAffine" --> AFFINE
    LINALG -- "LinalgToAffine" --> AFFINE
    
    AFFINE -- "AffineToStd" --> STD
    STD -- "StdToLLVM" --> LLVM
    STDX -- "StdXToLLVM" --> LLVM
```

Sources: [pmlc/dialect/pxa/ir/ops.td](), [pmlc/dialect/stdx/ir/ops.td](), [pmlc/conversion/pxa_to_affine/pxa_to_affine.cc](), [pmlc/conversion/stdx_to_llvm/stdx_to_llvm.cc]()

The custom PlaidML dialects (Tile, PXA, and StdX) enable a progressive lowering strategy that bridges the gap between high-level tensor operations and low-level code generation.

## The Tile Dialect

The Tile dialect is the highest-level representation in the MLIR pipeline, representing tensor operations in a declarative way. It allows for expressing tensor-level computations like element-wise operations, reductions, and tensor contractions.

**Key Operations:**
- `tile.constant`: Defines constant tensor values
- `tile.add`, `tile.mul`, `tile.sub`, `tile.div`: Element-wise arithmetic operations
- `tile.cast`: Type conversion operations
- `tile.contract`: Tensor contraction operations (e.g., matrix multiplication, convolution)

**Example from Test Code:**
```mlir
%0 = tile.add %arg0, %arg0 : (tensor<f32>, tensor<f32>) -> tensor<f32>
%1 = tile.mul %0, %cst : (tensor<f32>, tensor<f32>) -> tensor<f32>
```

The Tile dialect serves as the entry point for tensor operations into the MLIR compilation pipeline and can be lowered to either the PXA dialect or the standard MLIR Linalg dialect.

Sources: [pmlc/dialect/tile/tests/constant-fold.mlir]()

## The PXA Dialect

The PXA (Parallel eXecution of Affine) dialect represents parallel execution patterns with affine memory accesses. It bridges the gap between high-level tensor operations and lower-level affine loop structures.

**Key Operations:**
- `pxa.load` and `pxa.vector_load`: Load scalar or vector values using affine indices
- `pxa.reduce` and `pxa.vector_reduce`: Perform reductions with various aggregation functions
- `pxa.store`: Store values using non-affine indices
- `pxa.generic`: Generic parallel operation with custom kernel functions

**Key Features:**
- Defined in [pmlc/dialect/pxa/ir/ops.td:13-16]()
- Supports various aggregation operations (add, mul, min, max) through the `AtomicRMWKind` attribute
- Has built-in interfaces for memory access operations

**Example:**
```mlir
%val = pxa.load %memref[%i, %j] : memref<10x20xf32>
%result = pxa.reduce add %val, %out[%i, %j] : memref<10x20xf32>
```

The PXA dialect is lowered to the MLIR Affine dialect through a conversion pass defined in `pxa_to_affine.cc`.

Sources: [pmlc/dialect/pxa/ir/ops.td](), [pmlc/dialect/pxa/ir/ops.cc](), [pmlc/conversion/pxa_to_affine/pxa_to_affine.cc]()

## The StdX Dialect

The StdX dialect extends the standard MLIR dialect with additional operations necessary for PlaidML's compilation pipeline. It includes operations for reshaping, mathematical functions, and data structure manipulations.

**Key Operations:**
- `stdx.reshape`: Reshape memory references
- Mathematical functions: `stdx.acos`, `stdx.acosh`, `stdx.relu`, etc.
- Subgroup operations: `stdx.subgroup_broadcast`, `stdx.subgroup_block_read_intel`, etc.
- Tuple operations: `stdx.pack` and `stdx.unpack`
- Closure operations: `stdx.closure` and `stdx.yield`

**Definition:**
```tablegen
def StdX_Dialect : Dialect {
  let name = "stdx";
  let cppNamespace = "pmlc::dialect::stdx";
}
```

**Example:**
```mlir
%result = stdx.relu(%input) : (tensor<f32>) -> tensor<f32>
%packed = stdx.pack(%a, %b, %c) : (memref<10x20xf32>, index, f32) -> tuple<memref<10x20xf32>, index, f32>
```

The StdX dialect is directly lowered to the LLVM dialect, bypassing some of the intermediate steps that other operations go through.

Sources: [pmlc/dialect/stdx/ir/ops.td](), [pmlc/dialect/stdx/ir/ops.cc](), [pmlc/conversion/stdx_to_llvm/stdx_to_llvm.cc]()

## Dialect Conversion Process

The conversion between dialects is a critical part of the PlaidML compiler pipeline. The following diagram illustrates the conversion flow and key transformation passes:

```mermaid
flowchart TB
    subgraph "High-Level"
        TILE["Tile Dialect"]
    end
    
    subgraph "Mid-Level"
        PXA["PXA Dialect"]
        LINALG["Linalg Dialect"]
        AFFINE["Affine Dialect"]
    end
    
    subgraph "Low-Level"
        STD["Std Dialect"]
        STDX["StdX Dialect"]
        LLVM["LLVM Dialect"]
    end
    
    TILE -- "TileToPXA<br>(convert-tile-to-pxa)" --> PXA
    TILE -- "TileToLinalg<br>(convert-tile-to-linalg)" --> LINALG
    
    PXA -- "PXAToAffine<br>(convert-pxa-to-affine)" --> AFFINE
    LINALG -- "LinalgToAffine" --> AFFINE
    
    AFFINE -- "AffineToStd" --> STD
    STD -- "StdToLLVM" --> LLVM
    STDX -- "StdXToLLVM<br>(convert-stdx-to-llvm)" --> LLVM
```

Sources: [pmlc/conversion/pxa_to_affine/pxa_to_affine.cc](), [pmlc/conversion/stdx_to_llvm/stdx_to_llvm.cc]()

### PXA to Affine Conversion

The conversion from PXA to Affine dialect involves mapping PXA operations to equivalent operations in the Affine dialect:

- `pxa.load` → `affine.load`
- `pxa.vector_load` → `affine.vector_load`
- `pxa.reduce` → sequence of `affine.load`, computation, and `affine.store`
- `pxa.store` → `memref.store` or `memref.atomic_rmw`

Key conversion patterns are defined in [pmlc/conversion/pxa_to_affine/pxa_to_affine.cc:129-260]().

### StdX to LLVM Conversion

The conversion from StdX to LLVM dialect involves mapping StdX operations to LLVM operations:

- Mathematical functions (e.g., `stdx.acos`) → LLVM function calls to libm functions
- `stdx.reshape` → LLVM operations that manipulate memory descriptors
- `stdx.pack` → LLVM operations for creating, filling, and returning structures
- `stdx.unpack` → LLVM operations for loading and extracting values from structures

Key conversion patterns are defined in [pmlc/conversion/stdx_to_llvm/stdx_to_llvm.cc:63-273]().

## Integration with LLVM

The PlaidML compiler leverages LLVM for backend code generation. The LLVM dialect is the lowest-level representation in the MLIR pipeline, and it is designed to be easily converted to LLVM IR:

```mermaid
flowchart LR
    subgraph "PlaidML Compilation"
        PMLC["PlaidML<br>Compiler"]
        MLIR["MLIR<br>Dialects"]
        LLVM_D["LLVM<br>Dialect"]
    end
    
    subgraph "LLVM Backend"
        LLVM_IR["LLVM IR"]
        OPT["LLVM<br>Optimizations"]
        CODEGEN["Code<br>Generation"]
        MACHINE["Machine<br>Code"]
    end
    
    PMLC --> MLIR
    MLIR --> LLVM_D
    LLVM_D --> LLVM_IR
    LLVM_IR --> OPT
    OPT --> CODEGEN
    CODEGEN --> MACHINE
```

Sources: [cmake/third_party/llvm-project.cmake]()

The `cmake/third_party/llvm-project.cmake` file configures the integration with LLVM, setting up build parameters and dependencies.

## Summary

PlaidML's custom MLIR dialects form a coherent progression from high-level tensor operations to low-level code:

| Dialect | Level | Purpose | Lowered To |
|---------|-------|---------|------------|
| Tile | High | Represent tensor operations | PXA or Linalg |
| PXA | Mid | Parallel execution of affine operations | Affine |
| StdX | Mid-Low | Extensions to standard operations | LLVM |

These dialects enable a progressive lowering strategy that bridges the gap between high-level tensor operations and efficient machine code generation. They are a key part of PlaidML's ability to target multiple hardware backends while maintaining a unified high-level programming model.

For more detailed information about specific dialects, refer to their respective pages: [Tile Dialect](#3.1), [PXA Dialect](#3.2), and [StdX Dialect](#3.3).

---

# Page: Tile Dialect

# Tile Dialect

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [pmlc/dialect/tile/tests/constant-fold.mlir](pmlc/dialect/tile/tests/constant-fold.mlir)
- [pmlc/util/enums.td](pmlc/util/enums.td)

</details>



The Tile dialect is a custom MLIR dialect used in PlaidML that represents tensor operations and contractions. It serves as the initial MLIR representation after conversion from the EDSL (Embedded Domain-Specific Language) or AST (Abstract Syntax Tree). Tile dialect provides fundamental operations for tensor manipulations, with a particular focus on tensor contractions that are essential for neural network computations.

For information about the PXA dialect that Tile typically lowers to, see [PXA Dialect](#3.2).

## Dialect Overview

The Tile dialect defines a set of operations for working with tensors, including:

1. **Contraction Operations** - For operations like matrix multiplication and reductions
2. **Element-wise Operations** - For operations like addition, subtraction, comparison
3. **Special Operations** - For more complex tensor transformations (reshape, gather, scatter)

Tile serves as a bridge between the user-facing EDSL API and the lower-level MLIR infrastructure, providing a clean representation of tensor operations that can be optimized and lowered to target-specific code.

```mermaid
flowchart TD
    subgraph "PlaidML EDSL"
        EDSL_API["PlaidML EDSL API"]
        TensorDim["TensorDim"]
        TensorIndex["TensorIndex"]
        Contraction["Contraction"]
        Tensor["Tensor"]
    end

    subgraph "AST"
        ExprNode["ExprNode"]
        ExprNodeContraction["ExprNodeContraction"]
    end

    subgraph "MLIR Dialects"
        Tile["Tile Dialect"]
        tile_contract["tile.contract"]
        tile_eltwise["tile.add, tile.mul, etc."]
        tile_special["tile.reshape, tile.gather, etc."]
        
        PXA["PXA Dialect"]
    end

    EDSL_API --> ExprNode
    TensorDim --> ExprNode
    TensorIndex --> ExprNode
    Contraction --> ExprNodeContraction
    Tensor --> ExprNode
    
    ExprNode --> Tile
    ExprNodeContraction --> tile_contract
    
    Tile --> PXA
    
    classDef current fill:#f96,stroke:#333,stroke-width:2px
    class Tile,tile_contract,tile_eltwise,tile_special current
```

Sources: [plaidml/edsl/edsl.h](/plaidml/edsl/edsl.h), [pmlc/dialect/tile/ir/ops.td](/pmlc/dialect/tile/ir/ops.td), [pmlc/ast/builder.cc](/pmlc/ast/builder.cc)

## Core Operations

### Contraction Operation

The `tile.contract` operation is the most powerful and flexible operation in the Tile dialect. It represents generalized tensor contractions, which include matrix multiplication, reductions, and other complex operations. This operation is central to representing neural network computations efficiently.

```mermaid
classDiagram
    class ContractionOp {
        +AggregationKind agg
        +CombinationKind combo
        +AffineMap sink
        +AffineMap[] srcs
        +IntegerSet cons
        +Value init
        +Value[] operands
        +Value result
    }
    
    class AggregationKind {
        assign
        add
        max
        min
        mul
    }
    
    class CombinationKind {
        none
        add
        cond
        eq
        mul
    }
    
    ContractionOp --> AggregationKind
    ContractionOp --> CombinationKind
```

The contraction operation has several key components:

- **Aggregation Kind**: Defines how values are aggregated (sum, product, max, min, assign)
- **Combination Kind**: Defines how values are combined (add, multiply, equality, conditional)
- **Affine Maps**: Define the input and output access patterns
- **Constraints**: Define constraints on the iteration indices

Example:

```mlir
%0 = tile.contract add, mul, %cst, %arg0, %arg1 {
  sink = affine_map<(i, j, k) -> (i, j)>,
  srcs = [
    affine_map<(i, j, k) -> (i, k)>,
    affine_map<(i, j, k) -> (k, j)>
  ]
} : tensor<f32>, tensor<8x16xf32>, tensor<16x32xf32> -> tensor<8x32xf32>
```

This represents a matrix multiplication where `%arg0` is an 8×16 matrix, `%arg1` is a 16×32 matrix, and the result is an 8×32 matrix.

Sources: [pmlc/dialect/tile/ir/ops.td:20-83](/pmlc/dialect/tile/ir/ops.td:20-83), [pmlc/dialect/tile/ir/ops.cc:22-182](/pmlc/dialect/tile/ir/ops.cc:22-182)

### Element-wise Operations

The Tile dialect includes a comprehensive set of element-wise operations that apply functions to tensors element-by-element.

These include:

- Arithmetic operations: `tile.add`, `tile.sub`, `tile.mul`, `tile.div`, etc.
- Comparison operations: `tile.cmp_eq`, `tile.cmp_lt`, etc.
- Logical operations: `tile.bit_and`, `tile.bit_or`, `tile.bit_xor`, etc.
- Math functions: `tile.exp`, `tile.log`, `tile.sqrt`, etc.

Example:

```mlir
%0 = tile.add %arg0, %arg1 : (tensor<3x3xf32>, tensor<3x3xf32>) -> tensor<3x3xf32>
```

Sources: [plaidml/edsl/tests/edsl_test.cc:123-138](/plaidml/edsl/tests/edsl_test.cc:123-138), [pmlc/dialect/tile/tests/constant-fold.mlir:1-63](/pmlc/dialect/tile/tests/constant-fold.mlir:1-63)

### Special Operations

Besides contractions and element-wise operations, the Tile dialect provides several specialized operations for tensor manipulation:

1. **ReshapeOp**: Changes the shape of a tensor without altering the data
   ```mlir
   %0 = tile.reshape %arg0 : (tensor<1x112x112x64xf32>) -> tensor<1x802816xf32>
   ```

2. **GatherOp**: Gathers elements from a tensor based on indices
   ```mlir
   %0 = tile.gather %tensor %indices : tensor<...>, tensor<...> -> tensor<...>
   ```

3. **ScatterOp**: Updates elements in a tensor based on indices
   ```mlir
   %0 = tile.scatter %data %indices %updates : tensor<...>, tensor<...>, tensor<...> -> tensor<...>
   ```

4. **ArgSortOp**: Returns the indices that would sort a tensor
   ```mlir
   %0 = tile.argsort ASC %tensor [0] : tensor<...> -> tensor<...>
   ```

5. **ShapeOp**: Gets the shape of a tensor as a tensor
   ```mlir
   %0 = tile.shape %tensor : tensor<...> -> tensor<si32>
   ```

6. **PragmaOp**: Provides hints to the compiler
   ```mlir
   %0 = tile.pragma %tensor "pragma_name" {key = "value"} : tensor<...>
   ```

Sources: [pmlc/dialect/tile/ir/ops.td:86-223](/pmlc/dialect/tile/ir/ops.td:86-223), [pmlc/dialect/tile/ir/ops.cc:62-83](/pmlc/dialect/tile/ir/ops.cc:62-83)

## Type System

The Tile dialect operates with a rich type system that includes:

1. Standard MLIR types (tensors, integers, floats)
2. Custom arbitrary precision types:
   - `tile.apfloat`: Arbitrary precision floating-point
   - `tile.apsint`: Arbitrary precision signed integer
   - `tile.apuint`: Arbitrary precision unsigned integer

The dialect also implements a type promotion system for determining result types in operations involving operands of different types.

```mermaid
flowchart TD
    subgraph "Type Hierarchy"
        Tensor["RankedTensorType"]
        Scalar["Scalar Types"]
        
        APFloat["tile.apfloat"]
        APSInt["tile.apsint"]
        APUInt["tile.apuint"]
        
        StandardFloat["Standard Floats (f16, f32, f64)"]
        StandardInt["Standard Integers (i1, i8, i16, i32, i64)"]
        
        Scalar --> APFloat
        Scalar --> APSInt
        Scalar --> APUInt
        Scalar --> StandardFloat
        Scalar --> StandardInt
        
        Tensor --> "tensor<...x...xf32>"
        Tensor --> "tensor<...x...xi32>"
        Tensor --> "tensor<...x...xapfloat>"
    end
    
    subgraph "Type Promotion"
        PromoteTypes["promoteTypes(lhs, rhs)"]
        TypeScore["typeScore(type)"]
        
        PromoteTypes --> TypeScore
    end
```

Sources: [pmlc/dialect/tile/ir/util.cc:44-96](/pmlc/dialect/tile/ir/util.cc:44-96), [pmlc/dialect/tile/ir/util.cc:98-100](/pmlc/dialect/tile/ir/util.cc:98-100)

## Conversion Flow

The Tile dialect fits into PlaidML's conversion pipeline as the initial MLIR representation, after which it is progressively lowered to more hardware-specific representations.

```mermaid
flowchart LR
    subgraph "User Interface"
        EDSL["PlaidML EDSL API"]
    end
    
    subgraph "Intermediate Representation"
        AST["Abstract Syntax Tree"]
        Tile["Tile Dialect"]
        PXA["PXA Dialect"]
        Other["Other Dialects"]
    end
    
    subgraph "Backends"
        LLVM["LLVM Dialect"]
        Targets["Target-specific Code"]
    end
    
    EDSL --> AST
    AST --> Tile
    Tile --> PXA
    PXA --> Other
    Other --> LLVM
    LLVM --> Targets
    
    classDef current fill:#f96,stroke:#333,stroke-width:2px
    class Tile current
```

The steps in this flow are:

1. **EDSL to AST**: User code using the PlaidML EDSL is translated to an Abstract Syntax Tree
2. **AST to Tile**: The AST is converted to the Tile dialect representation
3. **Tile to PXA**: The Tile dialect is lowered to the PXA dialect which adds more parallelism information
4. **Further lowering**: The PXA dialect is lowered through other dialects to reach LLVM IR
5. **Target code generation**: LLVM IR is used to generate target-specific code

Sources: [pmlc/ast/builder.cc:433-477](/pmlc/ast/builder.cc:433-477), [plaidml/edsl/ffi.cc:365-388](/plaidml/edsl/ffi.cc:365-388)

## Python Interface

The Tile dialect can be accessed through PlaidML's Python EDSL interface, which provides a clean API for creating tensor operations that will be lowered to the Tile dialect.

Here's an example of how a contraction is defined in Python and then lowered to Tile dialect:

```python
def dot(A, B):
    I, J, K = TensorDims(3)
    i, j, k = TensorIndexes(3)
    A.bind_dims(I, K)
    B.bind_dims(K, J)
    return Contraction().outShape(I, J).outAccess(i, j).sum(A[i, k] * B[k, j]).build()
```

This creates a `tile.contract` operation with aggregation kind `add` and combination kind `mul`.

Sources: [plaidml/edsl/__init__.py:312-458](/plaidml/edsl/__init__.py:312-458), [plaidml/edsl/tests/edsl_test.py:19-24](/plaidml/edsl/tests/edsl_test.py:19-24)

## Tile-to-PXA Conversion

One of the key transformation steps in the PlaidML pipeline is the conversion from Tile dialect to PXA dialect. This transforms the high-level tensor operations of Tile into more explicit parallel operations in PXA.

The Tile-to-PXA conversion primarily focuses on:

1. Converting `tile.contract` operations to explicit loop nests in PXA
2. Lowering element-wise operations to their PXA equivalents
3. Handling special operations like reshape, gather, and scatter

This conversion is a critical step in enabling further optimizations like tiling, vectorization, and parallelization.

Sources: [pmlc/dialect/tile/transforms/passes.h](/pmlc/dialect/tile/transforms/passes.h) (inferred from context)

## Examples

### Matrix Multiplication

Here's how a matrix multiplication is represented in the Tile dialect:

```mlir
%C = tile.contract add, mul, %zero, %A, %B {
  sink = affine_map<(i, j, k) -> (i, j)>,
  srcs = [
    affine_map<(i, j, k) -> (i, k)>,
    affine_map<(i, j, k) -> (k, j)>
  ]
} : tensor<f32>, tensor<MxKxf32>, tensor<KxNxf32> -> tensor<MxNxf32>
```

### Convolutional Neural Network

Here's a more complex example showing how a convolutional neural network layer might be represented:

```mlir
// Convolution
%conv = tile.contract add, mul, %zero, %input, %kernel {
  sink = affine_map<(n, x, y, co, kx, ky, ci) -> (n, x, y, co)>,
  srcs = [
    affine_map<(n, x, y, co, kx, ky, ci) -> (n, x+kx, y+ky, ci)>,
    affine_map<(n, x, y, co, kx, ky, ci) -> (kx, ky, ci, co)>
  ],
  cons = affine_set<(n, x, y, co, kx, ky, ci) : (kx >= 0, kx < 3, ky >= 0, ky < 3)>
} : tensor<f32>, tensor<NxHxWxCi>, tensor<3x3xCixCo> -> tensor<NxHxWxCo>

// ReLU activation
%zero = tile.constant(0.0) : tensor<f32>
%relu = tile.select %conv < %zero, %zero, %conv : (tensor<NxHxWxCo>, tensor<f32>, tensor<NxHxWxCo>) -> tensor<NxHxWxCo>
```

Sources: [plaidml/edsl/tests/edsl_test.cc:700-712](/plaidml/edsl/tests/edsl_test.cc:700-712), [plaidml/edsl/tests/edsl_test.cc:740-792](/plaidml/edsl/tests/edsl_test.cc:740-792)

## Implementation Details

The Tile dialect is implemented in the following key files:

1. **Operation definitions**: [pmlc/dialect/tile/ir/ops.td](/pmlc/dialect/tile/ir/ops.td)
2. **Operation implementations**: [pmlc/dialect/tile/ir/ops.cc](/pmlc/dialect/tile/ir/ops.cc), [pmlc/dialect/tile/ir/ops.h](/pmlc/dialect/tile/ir/ops.h)
3. **Utility functions**: [pmlc/dialect/tile/ir/util.cc](/pmlc/dialect/tile/ir/util.cc)
4. **EDSL integration**: [plaidml/edsl/ffi.cc](/plaidml/edsl/ffi.cc)
5. **AST builder**: [pmlc/ast/builder.cc](/pmlc/ast/builder.cc)

The dialect is registered with MLIR and provides custom printers, parsers, and verifiers for each operation. It also implements canonicalization patterns for operations like `ContractionOp` to simplify affine maps during optimization.

The dialect leverages MLIR's type system, operation definition infrastructure, and region-based control flow to provide a clean and extensible representation for tensor operations.

Sources: [pmlc/ast/builder.cc:433-477](/pmlc/ast/builder.cc:433-477), [pmlc/dialect/tile/ir/ops.cc:22-182](/pmlc/dialect/tile/ir/ops.cc:22-182)

## Conclusion

The Tile dialect is a core component of PlaidML's compiler infrastructure, providing a well-defined MLIR representation for tensor operations. It serves as the initial representation after conversion from the user-facing EDSL and is subsequently lowered to more specialized dialects like PXA for optimization.

The dialect's design focuses on flexibility, enabling it to represent a wide range of tensor operations from simple element-wise arithmetic to complex tensor contractions. This flexibility makes it well-suited for representing the operations commonly found in machine learning models and neural networks.

---

# Page: PXA Dialect

# PXA Dialect

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [pmlc/conversion/pxa_to_affine/pxa_to_affine.cc](pmlc/conversion/pxa_to_affine/pxa_to_affine.cc)
- [pmlc/conversion/pxa_to_affine/tests/contract.mlir](pmlc/conversion/pxa_to_affine/tests/contract.mlir)
- [pmlc/dialect/pxa/analysis/strides.cc](pmlc/dialect/pxa/analysis/strides.cc)
- [pmlc/dialect/pxa/analysis/strides.h](pmlc/dialect/pxa/analysis/strides.h)
- [pmlc/dialect/pxa/analysis/uses.cc](pmlc/dialect/pxa/analysis/uses.cc)
- [pmlc/dialect/pxa/analysis/uses.h](pmlc/dialect/pxa/analysis/uses.h)
- [pmlc/dialect/pxa/ir/interfaces.cc](pmlc/dialect/pxa/ir/interfaces.cc)
- [pmlc/dialect/pxa/ir/interfaces.h](pmlc/dialect/pxa/ir/interfaces.h)
- [pmlc/dialect/pxa/ir/interfaces.td](pmlc/dialect/pxa/ir/interfaces.td)
- [pmlc/dialect/pxa/ir/ops.cc](pmlc/dialect/pxa/ir/ops.cc)
- [pmlc/dialect/pxa/ir/ops.h](pmlc/dialect/pxa/ir/ops.h)
- [pmlc/dialect/pxa/ir/ops.td](pmlc/dialect/pxa/ir/ops.td)
- [pmlc/dialect/pxa/tests/fusion-tiled.mlir](pmlc/dialect/pxa/tests/fusion-tiled.mlir)
- [pmlc/dialect/pxa/tests/fusion.mlir](pmlc/dialect/pxa/tests/fusion.mlir)
- [pmlc/dialect/pxa/tests/grn.mlir](pmlc/dialect/pxa/tests/grn.mlir)
- [pmlc/dialect/pxa/tests/ops.mlir](pmlc/dialect/pxa/tests/ops.mlir)
- [pmlc/dialect/pxa/tests/vectorize-recursive.mlir](pmlc/dialect/pxa/tests/vectorize-recursive.mlir)
- [pmlc/dialect/pxa/tests/vectorize.mlir](pmlc/dialect/pxa/tests/vectorize.mlir)
- [pmlc/dialect/pxa/transforms/cache.cc](pmlc/dialect/pxa/transforms/cache.cc)
- [pmlc/dialect/pxa/transforms/cache.h](pmlc/dialect/pxa/transforms/cache.h)
- [pmlc/dialect/pxa/transforms/fusion.cc](pmlc/dialect/pxa/transforms/fusion.cc)
- [pmlc/dialect/pxa/transforms/passes.h](pmlc/dialect/pxa/transforms/passes.h)
- [pmlc/dialect/pxa/transforms/passes.td](pmlc/dialect/pxa/transforms/passes.td)
- [pmlc/dialect/pxa/transforms/resize_tmps.cc](pmlc/dialect/pxa/transforms/resize_tmps.cc)
- [pmlc/dialect/pxa/transforms/subgroups.cc](pmlc/dialect/pxa/transforms/subgroups.cc)
- [pmlc/dialect/pxa/transforms/tile_accumulate.cc](pmlc/dialect/pxa/transforms/tile_accumulate.cc)
- [pmlc/dialect/pxa/transforms/vectorize.cc](pmlc/dialect/pxa/transforms/vectorize.cc)
- [pmlc/dialect/pxa/transforms/vectorize.h](pmlc/dialect/pxa/transforms/vectorize.h)
- [pmlc/dialect/tile/ir/ops.cc](pmlc/dialect/tile/ir/ops.cc)
- [pmlc/dialect/tile/ir/ops.h](pmlc/dialect/tile/ir/ops.h)
- [pmlc/dialect/tile/ir/ops.td](pmlc/dialect/tile/ir/ops.td)
- [pmlc/dialect/tile/ir/util.cc](pmlc/dialect/tile/ir/util.cc)
- [pmlc/util/enums.td](pmlc/util/enums.td)

</details>



The PXA (Parallel eXecution of Affine operations) dialect is an MLIR dialect within the PlaidML compiler infrastructure. It represents an intermediate abstraction level focused on optimizing parallel memory access patterns, particularly for machine learning workloads. PXA sits between the higher-level [Tile Dialect](#3.1) and the lower-level Affine dialect in the PlaidML compilation pipeline.

This page documents the structure, operations, and transformation passes of the PXA dialect, as well as its role in the PlaidML compilation process.

## Position in the Compilation Pipeline

The PXA dialect serves as a crucial bridge in the lowering process from PlaidML's embedded DSL to lower-level code.

```mermaid
flowchart TD
    subgraph "High-Level Representation"
        EDSL["EDSL (Embedded DSL)"]
        AST["AST"]
        TILE["Tile Dialect"]
    end
    
    subgraph "Mid-Level Optimization"
        PXA["PXA Dialect"]
    end
    
    subgraph "Low-Level Representation"
        AFFINE["Affine Dialect"]
        SCF["SCF/OpenMP"]
        LLVM["LLVM Dialect"]
    end
    
    EDSL --> AST
    AST --> TILE
    TILE -- "TileToPXA" --> PXA
    PXA -- "PXAToAffine" --> AFFINE
    AFFINE --> SCF
    SCF --> LLVM
```

Sources: [pmlc/conversion/pxa_to_affine/pxa_to_affine.cc:1-27](), [pmlc/dialect/pxa/ir/ops.td:1-17]()

## Core Operations

The PXA dialect defines several key operations for memory access and computation:

```mermaid
classDiagram
    class PXA_Dialect {
        name: "pxa"
        namespace: "pmlc::dialect::pxa"
    }
    
    class PxaLoadOp {
        memref: AnyMemRef
        map: AffineMapAttr
        idxs: Index...
        result: AnyType
    }
    
    class PxaVectorLoadOp {
        memref: AnyMemRef
        map: AffineMapAttr
        idxs: Index...
        result: AnyVector
    }
    
    class PxaReduceOp {
        agg: AtomicRMWKindAttr
        val: AnyType
        memref: AnyMemRef
        map: AffineMapAttr
        idxs: Index...
        result: AnyMemRef
    }
    
    class PxaVectorReduceOp {
        agg: AtomicRMWKindAttr
        val: AnyVector
        memref: AnyMemRef
        map: AffineMapAttr
        idxs: Index...
        result: AnyMemRef
    }
    
    class PxaStoreOp {
        agg: AtomicRMWKindAttr
        value: AnyType
        memref: MemRef
        indices: Index...
        result: MemRef
    }
    
    class PxaGenericOp {
        inputs: AnyMemRef...
        outputs: AnyMemRef...
        inputAccessMaps: AffineMapArrayAttr
        outputAccessMaps: AffineMapArrayAttr
        kernel: StrAttr
        tile: I64ArrayAttr
        reductions: I64ArrayAttr
        results: AnyMemRef...
    }
    
    PXA_Dialect --> PxaLoadOp
    PXA_Dialect --> PxaVectorLoadOp
    PXA_Dialect --> PxaReduceOp
    PXA_Dialect --> PxaVectorReduceOp
    PXA_Dialect --> PxaStoreOp
    PXA_Dialect --> PxaGenericOp
```

Sources: [pmlc/dialect/pxa/ir/ops.td:94-419]()

### Memory Access Operations

#### PxaLoadOp

A memory read operation that loads data from a memory reference (memref) using an affine map to compute the indices.

```
%result = pxa.load %memref[%idx0, %idx1] : memref<100x100xf32>
```

#### PxaVectorLoadOp

Vectorized version of the load operation that loads a contiguous block of data as a vector.

```
%result = pxa.vector_load %memref[%idx0, %idx1] : memref<100x100xf32>, vector<8xf32>
```

#### PxaReduceOp

An operation that atomically updates a memory location with the result of an aggregation operation.

```
%result = pxa.reduce add %value, %memref[%idx0, %idx1] : memref<100x100xf32>
```

#### PxaVectorReduceOp

Vectorized version of the reduce operation for SIMD-based reductions.

```
%result = pxa.vector_reduce add %vec_value, %memref[%idx0, %idx1] : memref<100x100xf32>
```

#### PxaStoreOp

Non-affine store operation that writes data to a memory reference.

```
%result = pxa.store add %value, %memref[%idx0, %idx1] : (f32, memref<100x100xf32>) -> memref<100x100xf32>
```

Sources: [pmlc/dialect/pxa/ir/ops.cc:249-437]()

## Analysis Infrastructure

PXA includes sophisticated analysis capabilities for understanding memory access patterns, which are crucial for optimizations like fusion, tiling, and vectorization.

### StrideInfo Analysis

The `StrideInfo` class is a fundamental component that represents how memory is accessed in loops:

```mermaid
classDiagram
    class StrideInfo {
        int64_t offset
        DenseMap~BlockArgument, int64_t~ strides
        operator*=(int64_t)
        operator+=(StrideInfo&)
        inner(Block*)
        outer(Block*)
        range()
        toValueExpr(MLIRContext*)
    }
    
    class StrideRange {
        int64_t min
        int64_t max
        int64_t step
        operator+=(StrideRange&)
        operator*=(int64_t)
    }
    
    class BoundaryRegion {
        <<enumeration>>
        Interior
        Exterior
    }
    
    StrideInfo --> StrideRange: uses
    StrideInfo --> BoundaryRegion: uses
```

The StrideInfo analysis computes how memory indices change with loop iterations, allowing the compiler to reason about:
- Memory access patterns
- Opportunities for parallel execution
- Vectorization potential
- Memory tiling strategies

Sources: [pmlc/dialect/pxa/analysis/strides.h:20-90](), [pmlc/dialect/pxa/analysis/strides.cc:40-233]()

## Transformation Passes

The PXA dialect provides a comprehensive set of transformation passes to optimize code:

| Pass Name | Purpose | Key Options |
|-----------|---------|-------------|
| AffineNormalize | Normalize affine operations | `promote`, `denest` |
| Fusion | Combine compatible operations | `mem-threshold`, `minimum-threads`, `tiled-fusion` |
| Vectorize | Convert operations to vector instructions | `strategy`, `width` |
| CPUThread | Tile outermost loops for CPU threading | `threads` |
| GPUThread | Tile outermost loops for GPU threading | `max-threads` |
| Cache | Cache global memory into local memory | `whole-block` |
| TileAccumulate | Tile accumulation indexes | |
| ResizeTmps | Resize temporary buffers | `only-parallel-nested` |
| MemRefDataFlowOpt | Perform reduce/load forwarding | `only-parallel-nested` |
| Subgroups | Reorganize top level block for subgroups | |

Sources: [pmlc/dialect/pxa/transforms/passes.h:13-67](), [pmlc/dialect/pxa/transforms/passes.td:6-194]()

### Fusion Pass

One of the most important transformation passes in PXA is the Fusion pass, which merges compatible operation blocks to reduce memory traffic and improve locality.

```mermaid
flowchart TD
    subgraph "Before Fusion"
        A_LOOP["Loop A"]
        B_LOOP["Loop B"]
        A_LOAD["Load from Buffer X"]
        A_COMPUTE["Compute on X"]
        A_STORE["Store to Buffer Y"]
        B_LOAD["Load from Buffer Y"]
        B_COMPUTE["Compute on Y"]
        B_STORE["Store to Buffer Z"]
        
        A_LOOP --> A_LOAD
        A_LOAD --> A_COMPUTE
        A_COMPUTE --> A_STORE
        B_LOOP --> B_LOAD
        B_LOAD --> B_COMPUTE
        B_COMPUTE --> B_STORE
    end
    
    subgraph "After Fusion"
        FUSED_LOOP["Fused Loop"]
        F_LOAD["Load from Buffer X"]
        F_COMPUTE_A["Compute A on X"]
        F_TMP["Temporary Value Y"]
        F_COMPUTE_B["Compute B on Y"]
        F_STORE["Store to Buffer Z"]
        
        FUSED_LOOP --> F_LOAD
        F_LOAD --> F_COMPUTE_A
        F_COMPUTE_A --> F_TMP
        F_TMP --> F_COMPUTE_B
        F_COMPUTE_B --> F_STORE
    end
```

The fusion pass identifies patterns where data produced by one loop is consumed by another and merges these loops when beneficial. This eliminates intermediate memory operations and allows better register reuse.

Sources: [pmlc/dialect/pxa/transforms/fusion.cc:24-247]()

## Vectorization

The PXA dialect includes a sophisticated vectorization infrastructure that converts scalar operations to vector operations for SIMD execution.

```mermaid
flowchart TD
    SCALAR_LOOP["for (i = 0; i < N; i++)
        A[i] = B[i] + C[i]"]
    
    VECTOR_LOOP["for (i = 0; i < N; i+=8)
        A[i:i+8] = B[i:i+8] + C[i:i+8]"]
    
    PXA_LOAD_OPS["pxa.load operations"]
    PXA_ARITH_OPS["Arithmetic operations"]
    PXA_REDUCE_OPS["pxa.reduce operations"]
    
    VECTOR_LOAD_OPS["pxa.vector_load operations"]
    VECTOR_ARITH_OPS["Vector arithmetic operations"]
    VECTOR_REDUCE_OPS["pxa.vector_reduce operations"]
    
    SCALAR_LOOP --> PXA_LOAD_OPS
    PXA_LOAD_OPS --> PXA_ARITH_OPS
    PXA_ARITH_OPS --> PXA_REDUCE_OPS
    
    PXA_LOAD_OPS -- "Vectorize Pass" --> VECTOR_LOAD_OPS
    PXA_ARITH_OPS -- "Vectorize Pass" --> VECTOR_ARITH_OPS
    PXA_REDUCE_OPS -- "Vectorize Pass" --> VECTOR_REDUCE_OPS
    
    VECTOR_LOAD_OPS --> VECTOR_LOOP
    VECTOR_ARITH_OPS --> VECTOR_LOOP
    VECTOR_REDUCE_OPS --> VECTOR_LOOP
```

The vectorization process:
1. Identifies loops with operations that can be vectorized
2. Checks memory access patterns for contiguity using StrideInfo analysis
3. Replaces scalar operations with vector operations
4. Adjusts loop bounds and step sizes for vectorized access

Sources: [pmlc/dialect/pxa/transforms/vectorize.cc:31-94]()

## Conversion to Affine

The final stage in the PXA dialect pipeline is lowering to standard MLIR affine operations. This conversion maps:

| PXA Operation | Affine Operation |
|---------------|------------------|
| PxaLoadOp | AffineLoadOp |
| PxaVectorLoadOp | AffineVectorLoadOp |
| PxaReduceOp | AffineLoadOp + Arithmetic + AffineStoreOp |
| PxaVectorReduceOp | AffineVectorLoadOp + Vector Arithmetic + AffineVectorStoreOp |
| PxaStoreOp | AffineStoreOp |
| PxaGenericOp | Multiple affine operations |

Sources: [pmlc/conversion/pxa_to_affine/pxa_to_affine.cc:130-259]()

## Integration with EDSL

The PXA dialect is ultimately used within the PlaidML embedded DSL through high-level abstractions:

```python
# EDSL code
def dot(A, B):
    I, J, K = TensorDims(3)
    i, j, k = TensorIndexes(3)
    A.bind_dims(I, K)
    B.bind_dims(K, J)
    return Contraction().outShape(I, J).outAccess(i, j).sum(A[i, k] * B[k, j]).build()
```

This high-level code is progressively lowered through the Tile dialect to PXA, then to Affine, and finally to LLVM for execution.

Sources: [plaidml/edsl/tests/edsl_test.py:19-24](), [plaidml/edsl/__init__.py:405-432]()

## Conclusion

The PXA dialect provides a powerful abstraction for parallel affine operations with a rich set of analyses and transformation passes. It serves as a critical layer in the PlaidML compiler pipeline, enabling high-level optimizations before code is lowered to standard MLIR dialects.

---

# Page: StdX Dialect

# StdX Dialect

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/third_party/llvm-project.cmake](cmake/third_party/llvm-project.cmake)
- [pmlc/conversion/stdx_to_llvm/stdx_to_llvm.cc](pmlc/conversion/stdx_to_llvm/stdx_to_llvm.cc)
- [pmlc/conversion/stdx_to_llvm/tests/pack.mlir](pmlc/conversion/stdx_to_llvm/tests/pack.mlir)
- [pmlc/dialect/pxa/tests/normalize-memrefs.mlir](pmlc/dialect/pxa/tests/normalize-memrefs.mlir)
- [pmlc/dialect/stdx/ir/ops.cc](pmlc/dialect/stdx/ir/ops.cc)
- [pmlc/dialect/stdx/ir/ops.h](pmlc/dialect/stdx/ir/ops.h)
- [pmlc/dialect/stdx/ir/ops.td](pmlc/dialect/stdx/ir/ops.td)
- [pmlc/dialect/stdx/tests/roundtrip.mlir](pmlc/dialect/stdx/tests/roundtrip.mlir)

</details>



## Overview

The StdX (Standard Extensions) dialect is a custom MLIR dialect that extends the standard MLIR dialects with additional operations needed by the PlaidML compiler pipeline. It serves as a bridge in the lowering process between high-level dialects (like PXA) and the LLVM dialect, providing operations that are not available in the standard MLIR dialects but are necessary for PlaidML's computational patterns.

In the PlaidML compiler pipeline, the StdX dialect typically appears after operations have been processed through the Tile and PXA dialects, and before final lowering to LLVM IR.

Sources: [pmlc/dialect/stdx/ir/ops.td:11-14]()

## Dialect Structure and Operations

The StdX dialect is defined with the namespace `pmlc::dialect::stdx` and includes several categories of operations:

```mermaid
graph TD
    subgraph "StdX_Dialect"
        subgraph "Memory Operations"
            RESHAPE["ReshapeOp"]
        end
        
        subgraph "Mathematical Functions"
            ACOS["ACosOp"]
            ACOSH["ACosHOp"]
            ASIN["ASinOp"]
            ASINH["ASinHOp"]
            ATANH["ATanHOp"]
            COSH["CosHOp"]
            RELU["ReluOp"]
            ROUND["RoundOp"]
            SINH["SinHOp"]
            TAN["TanOp"]
        end
        
        subgraph "Subgroup Operations"
            BROADCAST["SubgroupBroadcastOp"]
            BLOCK_READ["SubgroupBlockReadINTELOp"]
            BLOCK_WRITE["SubgroupBlockWriteINTELOp"]
        end
        
        subgraph "Tuple Operations"
            PACK["PackOp"]
            UNPACK["UnpackOp"]
        end
        
        subgraph "Closure Operations"
            CLOSURE["ClosureOp"]
            YIELD["YieldOp"]
        end
    end
```

Sources: [pmlc/dialect/stdx/ir/ops.td:22-176]()

### Memory Operations

#### ReshapeOp

`ReshapeOp` allows reshaping a memory reference (memref) without changing the underlying data. It implements the ViewLikeOpInterface, allowing it to participate in the view-based optimizations of MLIR.

```
%result = stdx.reshape(%tensor) : <source_type> to <result_type>
```

Sources: [pmlc/dialect/stdx/ir/ops.td:22-30](), [pmlc/dialect/stdx/ir/ops.cc:14-17]()

### Mathematical Functions

The StdX dialect provides a set of mathematical operations that are not available in the standard MLIR dialects. These operations are lowered to corresponding libm functions during the conversion to LLVM.

| Operation | Description | LLVM Lowering |
|-----------|-------------|---------------|
| `ACosOp` | Arccosine | `acosf` |
| `ACosHOp` | Hyperbolic arccosine | `acoshf` |
| `ASinOp` | Arcsine | `asinf` |
| `ASinHOp` | Hyperbolic arcsine | `asinhf` |
| `ATanHOp` | Hyperbolic arctangent | `atanhf` |
| `CosHOp` | Hyperbolic cosine | `coshf` |
| `ReluOp` | ReLU operation | N/A |
| `RoundOp` | Round to nearest integer | `roundf` |
| `SinHOp` | Hyperbolic sine | `sinhf` |
| `TanOp` | Tangent | `tanf` |

Sources: [pmlc/dialect/stdx/ir/ops.td:32-79](), [pmlc/conversion/stdx_to_llvm/stdx_to_llvm.cc:63-106]()

### Subgroup Operations

These operations provide support for subgroup communication, particularly for Intel GPU architectures through the Intel Subgroups extension.

#### SubgroupBroadcastOp

Broadcasts a value to all elements in a subgroup:

```
%result = stdx.subgroup_broadcast(%value, %localid) : <type>
```

#### SubgroupBlockReadINTELOp and SubgroupBlockWriteINTELOp

These operations provide efficient block read/write capabilities for Intel GPUs:

```
%result = stdx.subgroup_block_read_intel %memref[%indices] : <memref_type>, <result_type>
stdx.subgroup_block_write_intel %value, %memref[%indices] : <value_type>, <memref_type>
```

Sources: [pmlc/dialect/stdx/ir/ops.td:84-137](), [pmlc/dialect/stdx/ir/ops.cc:19-52]()

### Tuple Operations

#### PackOp and UnpackOp

These operations allow for packing multiple values into a tuple and unpacking them:

```
%tuple = stdx.pack(%value1, %value2, ...) : (<type1>, <type2>, ...) -> tuple<<type1>, <type2>, ...>
%value1, %value2, ... = stdx.unpack(%tuple) : (tuple<<type1>, <type2>, ...>) -> (<type1>, <type2>, ...)
```

During conversion to LLVM, these operations are lowered to operations that handle LLVM structures and pointers.

Sources: [pmlc/dialect/stdx/ir/ops.td:139-151](), [pmlc/conversion/stdx_to_llvm/stdx_to_llvm.cc:204-273](), [pmlc/conversion/stdx_to_llvm/tests/pack.mlir]()

### Closure Operations

#### ClosureOp

Defines a closure with a body region, similar to a function but with different scoping rules:

```
stdx.closure(%arg1: <type1>, ...) -> <result_type> {
    // Operations
    stdx.yield %result : <result_type>
}
```

#### YieldOp

Used to yield values from a closure:

```
stdx.yield %value : <type>
```

Sources: [pmlc/dialect/stdx/ir/ops.td:153-176](), [pmlc/dialect/stdx/ir/ops.cc:54-111](), [pmlc/dialect/stdx/tests/roundtrip.mlir:10-22]()

## StdX in the Compiler Pipeline

```mermaid
flowchart LR
    subgraph "Compilation Pipeline"
        direction LR
        TILE["Tile Dialect"]
        PXA["PXA Dialect"]
        STDX["StdX Dialect"]
        STD["Standard Dialect"]
        LLVM["LLVM Dialect"]
        
        TILE --> PXA
        PXA --> STDX
        STDX --> STD
        STD --> LLVM
    end
```

The StdX dialect plays a crucial role in the PlaidML compiler pipeline as an intermediate representation between higher-level dialects and LLVM IR. It comes after the PXA dialect and before the final lowering to LLVM.

### StdX to LLVM Conversion

The conversion from StdX to LLVM is handled by the `LowerToLLVMPass` defined in [pmlc/conversion/stdx_to_llvm/stdx_to_llvm.cc]().

The pass registers conversion patterns for each StdX operation:
- Mathematical functions are lowered to calls to corresponding libm functions
- Memory operations like `ReshapeOp` are converted to operations that modify strides and offsets
- Tuple operations are converted to operations that handle LLVM structures and pointers
- The `LLVMTypeConverter` is extended to handle tuple types

Sources: [pmlc/conversion/stdx_to_llvm/stdx_to_llvm.cc:276-324]()

## Integration with PlaidML

```mermaid
graph TD
    subgraph "PlaidML Core"
        EDSL["EDSL - Embedded DSL"]
        OPS["Operation Library"]
    end
    
    subgraph "MLIR Dialects"
        TILE["Tile Dialect"]
        PXA["PXA Dialect"]
        STDX["StdX Dialect"]
        LLVM["LLVM Dialect"]
    end
    
    EDSL --> TILE
    TILE --> PXA
    PXA --> STDX
    STDX --> LLVM
    
    subgraph "Backend"
        X86["X86 Target"]
        GPU["GPU Target"]
    end
    
    LLVM --> X86
    LLVM --> GPU
```

The StdX dialect extends the standard MLIR functionality needed for PlaidML's specific computational patterns. It enables:

1. Creation of abstract tensor and memref operations not available in standard MLIR
2. Support for specialized mathematical functions
3. Efficient subgroup operations for GPU targets, particularly Intel GPUs
4. Tuple and closure abstractions for complex data manipulation

By providing these extensions, StdX allows PlaidML to represent complex operations that would be difficult or inefficient to express using only the standard MLIR dialects, while still maintaining compatibility with the MLIR ecosystem.

Sources: [cmake/third_party/llvm-project.cmake:1-84](), [pmlc/dialect/pxa/tests/normalize-memrefs.mlir:1-20]()

---

# Page: Backends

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

# Page: X86 Backend

# X86 Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [cmake/third_party/xsmm.cmake](cmake/third_party/xsmm.cmake)
- [pmlc/dialect/linalgx/analysis/convolution.h](pmlc/dialect/linalgx/analysis/convolution.h)
- [pmlc/dialect/linalgx/tests/regulate_conv.mlir](pmlc/dialect/linalgx/tests/regulate_conv.mlir)
- [pmlc/dialect/linalgx/transforms/CMakeLists.txt](pmlc/dialect/linalgx/transforms/CMakeLists.txt)
- [pmlc/dialect/linalgx/transforms/passes.h](pmlc/dialect/linalgx/transforms/passes.h)
- [pmlc/dialect/linalgx/transforms/passes.td](pmlc/dialect/linalgx/transforms/passes.td)
- [pmlc/dialect/linalgx/transforms/regulate_depthwise.cc](pmlc/dialect/linalgx/transforms/regulate_depthwise.cc)
- [pmlc/dialect/linalgx/transforms/regulate_depthwise.h](pmlc/dialect/linalgx/transforms/regulate_depthwise.h)
- [pmlc/dialect/xsmm/ir/ops.cc](pmlc/dialect/xsmm/ir/ops.cc)
- [pmlc/dialect/xsmm/ir/ops.h](pmlc/dialect/xsmm/ir/ops.h)
- [pmlc/dialect/xsmm/ir/ops.td](pmlc/dialect/xsmm/ir/ops.td)
- [pmlc/dialect/xsmm/tests/roundtrip.mlir](pmlc/dialect/xsmm/tests/roundtrip.mlir)
- [pmlc/rt/xsmm.cc](pmlc/rt/xsmm.cc)
- [pmlc/target/x86/CMakeLists.txt](pmlc/target/x86/CMakeLists.txt)
- [pmlc/target/x86/passes.h](pmlc/target/x86/passes.h)
- [pmlc/target/x86/passes.td](pmlc/target/x86/passes.td)
- [pmlc/target/x86/pipeline.cc](pmlc/target/x86/pipeline.cc)
- [pmlc/target/x86/reorder_layouts.cc](pmlc/target/x86/reorder_layouts.cc)
- [pmlc/target/x86/tests/reorder_forward.mlir](pmlc/target/x86/tests/reorder_forward.mlir)
- [pmlc/target/x86/tests/reorder_layouts.mlir](pmlc/target/x86/tests/reorder_layouts.mlir)
- [pmlc/target/x86/tests/xsmm_call.mlir](pmlc/target/x86/tests/xsmm_call.mlir)
- [pmlc/target/x86/tests/xsmm_lowering.mlir](pmlc/target/x86/tests/xsmm_lowering.mlir)
- [pmlc/target/x86/tests/xsmm_unary_call.mlir](pmlc/target/x86/tests/xsmm_unary_call.mlir)
- [pmlc/target/x86/xsmm_lowering.cc](pmlc/target/x86/xsmm_lowering.cc)

</details>



The X86 Backend in PlaidML is a specialized compilation target that transforms high-level machine learning operations into optimized code for x86 CPU architectures. This backend focuses on performance optimization through advanced matrix operation implementations, data layout transformations, and leveraging the highly optimized LIBXSMM library for small matrix multiplications.

## Overview and Architecture

The X86 Backend implements a multi-stage compilation pipeline that progressively lowers high-level operations from PlaidML's dialects down to optimized machine code. It specializes in optimizing matrix operations, particularly GEMMs (General Matrix Multiplications), convolutions, and element-wise operations through custom tiling, parallelization, and vectorization techniques.

```mermaid
flowchart TD
    subgraph "High-Level Representation"
        HL[High-level ML Ops]
    end

    subgraph "X86 Backend Pipeline"
        S1["Stage 1: High-Level Optimizations"]
        S2["Stage 2: Fusion & Memory Optimization"]
        S3["Stage 3: Low-Level Transformations"]
        S4["Stage 4: Backend-Specific Transforms"]
    end

    subgraph "External Libraries"
        XSMM["LIBXSMM"]
        OMP["OpenMP"]
    end

    subgraph "Final Output"
        LLVM["LLVM IR"]
        MC["Machine Code"]
    end

    HL --> S1 --> S2 --> S3 --> S4
    S4 --> LLVM --> MC
    XSMM <--> S4
    OMP <--> S3
    
    style S1 fill:#f9f9f9
    style S2 fill:#f9f9f9
    style S3 fill:#f9f9f9
    style S4 fill:#f9f9f9
```

Sources:
- [pmlc/target/x86/pipeline.cc:396-402]()
- [pmlc/target/x86/pipeline.cc:404-418]()

## Compilation Pipeline

The X86 Backend uses a four-stage pipeline that progressively transforms and optimizes the code:

```mermaid
flowchart LR
    subgraph "Input"
        Tile["Tile Dialect"]
    end

    subgraph "Stage 1"
        direction TB
        S1A["Algebraic Optimization"]
        S1B["Compute Bounds"]
        S1C["Pad Constraints"]
        S1D["Lower to Linalg"]
        S1E["Reorder Layouts"]
    end

    subgraph "Stage 2"
        direction TB
        S2A["Linalg to PXA"]
        S2B["Stencil Optimization"]
        S2C["Fusion"]
        S2D["Tiling"]
        S2E["Thread Parallelism"]
        S2F["Localize Memory"]
    end

    subgraph "Stage 3"
        direction TB
        S3A["PXA to Affine"]
        S3B["Affine to SCF"]
        S3C["SCF to OpenMP"]
        S3D["Split Closure"]
    end

    subgraph "Stage 4"
        direction TB
        S4A["XSMM Lowering"]
        S4B["Bounds Checking"]
        S4C["Lower to LLVM"]
    end

    Tile --> S1A --> S1B --> S1C --> S1D --> S1E
    S1E --> S2A --> S2B --> S2C --> S2D --> S2E --> S2F
    S2F --> S3A --> S3B --> S3C --> S3D
    S3D --> S4A --> S4B --> S4C --> LLVM["LLVM Dialect"]
```

Sources:
- [pmlc/target/x86/pipeline.cc:259-287]()
- [pmlc/target/x86/pipeline.cc:289-359]()
- [pmlc/target/x86/pipeline.cc:362-384]()
- [pmlc/target/x86/pipeline.cc:386-394]()

### Stage 1: High-Level Optimizations

The first stage performs algebraic optimizations and prepares the IR for the subsequent optimization stages:

1. **Layer Inlining**: Inlines layer operations for better optimization opportunities
2. **Algebraic Optimization**: Performs algebraic simplifications and canonicalizations
3. **Compute Bounds**: Analyzes and computes the bounds of tensor operations
4. **Pad Constraints**: Adds appropriate padding to satisfy alignment requirements
5. **Tile to Linalg Conversion**: Converts from Tile dialect to Linalg dialect
6. **Layout Reordering**: Optimizes data layouts for better cache performance

Sources:
- [pmlc/target/x86/pipeline.cc:259-287]()

### Stage 2: Fusion & Memory Optimization

This stage focuses on operation fusion, tiling, and parallelization:

1. **Linalg to PXA Conversion**: Transforms Linalg operations to the PXA dialect
2. **Stencil Application**: Applies stencil patterns for TPP (Tensor Processing Primitives) operations
3. **Fusion**: Fuses operations to improve locality and reduce memory traffic
4. **Tiling**: Applies tiling transformations to improve cache utilization
5. **Thread Parallelism**: Adds threading for parallelizable operations
6. **Memory Optimization**: Optimizes memory accesses and temporary buffers

Sources:
- [pmlc/target/x86/pipeline.cc:289-359]()

### Stage 3: Lower-Level Transformations

The third stage lowers the representation closer to executable code:

1. **PXA to Affine Conversion**: Converts PXA operations to the Affine dialect
2. **Affine to Standard Conversion**: Lowers Affine dialect to Standard dialect
3. **SCF to OpenMP Conversion**: Transforms structured control flow to OpenMP
4. **Closure Splitting**: Splits closures for better optimization opportunities

Sources:
- [pmlc/target/x86/pipeline.cc:362-384]()

### Stage 4: Backend-Specific Transformations

The final stage applies X86-specific optimizations:

1. **Bounds Checking**: Conditionally adds bounds checking for memory accesses
2. **XSMM Lowering**: Lowers appropriate operations to use the XSMM library
3. **LLVM Conversion**: Transforms the IR to LLVM dialect for code generation

Sources:
- [pmlc/target/x86/pipeline.cc:386-394]()

## LIBXSMM Integration

A key feature of the X86 Backend is its integration with LIBXSMM, a library specialized for small matrix multiplications on x86 architectures. The integration happens through the XSMM dialect.

### XSMM Dialect

The XSMM dialect provides operations for invoking LIBXSMM kernels:

```mermaid
classDiagram
    class XSMMDialect {
        +initialize()
    }
    
    class GemmDispatchOp {
        +tile: ArrayAttr
        +tileld: ArrayAttr
        +ptr: i64
    }
    
    class GemmInvokeOp {
        +ptr: i64
        +c: memref
        +a: memref
        +b: memref
        +indices: index[]
        +getOperandsForA()
        +getOperandsForB()
        +getOperandsForC()
    }
    
    class UnaryDispatchOp {
        +kind: UnaryKind
        +compute_type: Type
        +tile: ArrayAttr
        +ldi: i64
        +ldo: i64
        +func_type: FunctionType
        +bcastType: i32
    }
    
    class BinaryDispatchOp {
        +kind: BinaryKind
        +compute_type: Type
        +tile: ArrayAttr
        +ldi1: i64
        +ldi2: i64
        +ldo: i64
        +func_type: FunctionType
        +bcastType1: i32
        +bcastType2: i32
    }
    
    XSMMDialect --> GemmDispatchOp
    XSMMDialect --> GemmInvokeOp
    XSMMDialect --> UnaryDispatchOp
    XSMMDialect --> BinaryDispatchOp
```

Sources:
- [pmlc/dialect/xsmm/ir/ops.td]()
- [pmlc/dialect/xsmm/ir/ops.cc]()

### GEMM Lowering Process

The X86 Backend lowers various matrix multiplication operations to optimized LIBXSMM kernels through several specialized passes:

1. **Detection**: Identifies matrix multiplication patterns in the IR
2. **Dispatch Creation**: Creates appropriate XSMM dispatch operations based on matrix dimensions
3. **Invoke Generation**: Generates XSMM invoke operations that call the optimized kernels
4. **Runtime Integration**: Links to LIBXSMM runtime functions for execution

The GemmLowering class coordinates this process:

```mermaid
flowchart TD
    PXA["PXA Generic Op"] --> GLi["GemmLowering::initialize()"]
    GLi --> Analyze["Analyze operands & indexing maps"]
    Analyze --> Type{"Operation Type?"}
    
    Type -- "Simple GEMM" --> SG["callSimpleGemm()"]
    Type -- "Batched GEMM" --> BG["callBatchedGemm()"]
    Type -- "Offset Batched GEMM" --> OBG["callBatchedOffsetsGemm()"]
    
    SG --> Dispatch["Create XSMM dispatch op"]
    BG --> Dispatch
    OBG --> Dispatch
    
    Dispatch --> Invoke["Create XSMM invoke op"]
    Invoke --> Replace["Replace original operation"]
```

Sources:
- [pmlc/target/x86/xsmm_lowering.cc:74-576]()

## Layout Optimization

The X86 Backend includes sophisticated layout optimizations to improve memory access patterns and cache utilization.

### Reordering Strategy

The `ReorderLayoutsPass` transforms data layouts for better performance, particularly for convolution operations:

```mermaid
flowchart TD
    Conv["Convolution Operation"] --> Detect["Detect Convolution Pattern"]
    Detect --> Check{"Check Layout Compatibility"}
    Check -- "Not compatible" --> Exit["Skip reordering"]
    
    Check -- "Compatible" --> Block["Determine Block Size"]
    Block --> ReorderI["Reorder Input Tensor"]
    ReorderI --> ReorderF["Reorder Filter Tensor"]
    ReorderF --> AdjustC["Adjust Convolution"]
    AdjustC --> ReorderO["Reorder Output Tensor"]
```

The process transforms standard NHWC layout into a blocked format optimized for X86 architectures, typically using blocks of size 32 or 16:

```
// Standard NHWC layout: [N, H, W, C]
// Transformed layout:   [N, C/block, H, W, block]
```

This optimization particularly benefits convolutions by enabling better vectorization and cache utilization.

Sources:
- [pmlc/target/x86/reorder_layouts.cc:27-766]()

## Stencil-Based Optimization

The X86 Backend uses stencil-based patterns to identify and optimize specific operation patterns.

### TPP GEMM Stencil

The `StencilTppGemmPass` identifies matrix multiplication patterns and applies optimized implementations:

```mermaid
flowchart LR
    subgraph "Input Pattern"
        IN1["Matrix A"]
        IN2["Matrix B"]
        OUT["Matrix C"]
        OP["MatMul Operation"]
        IN1 --> OP
        IN2 --> OP
        OP --> OUT
    end

    subgraph "Optimized Implementation"
        XDis["XSMM Dispatch"]
        XInv["XSMM Invoke"]
        XDis --> XInv
    end

    OP -. "Matched and transformed" .-> XDis
```

The stencil matches specific matrix multiplication patterns and replaces them with optimized implementations, considering:

1. Matrix dimensions and tiling
2. Memory access patterns
3. Hardware-specific optimization opportunities (using heatmaps)
4. Batched operation opportunities

Sources:
- [pmlc/target/x86/pipeline.cc:204-236]()

## Runtime Integration

The X86 Backend integrates with several runtime components:

### LIBXSMM Runtime Functions

The backend links to LIBXSMM runtime functions for optimized matrix operations:

| Operation Type | Dispatch Function | Invoke Function |
|----------------|-------------------|-----------------|
| Basic GEMM     | `plaidml_rt_xsmm_gemm_dispatch_f32` | `plaidml_rt_xsmm_gemm_invoke_f32` |
| GEMM with ReLU | `plaidml_rt_xsmm_gemm_relu_dispatch_f32` | `plaidml_rt_xsmm_gemm_relu_invoke_f32` |
| GEMM with Bias | `plaidml_rt_xsmm_gemm_bias_dispatch_f32` | `plaidml_rt_xsmm_gemm_bias_invoke_f32` |
| Batched GEMM   | `plaidml_rt_xsmm_brgemm_dispatch_f32` | `plaidml_rt_xsmm_brgemm_invoke_f32` |
| Unary Operation | `plaidml_rt_xsmm_unary_dispatch` | `plaidml_rt_xsmm_unary_invoke` |
| Binary Operation | `plaidml_rt_xsmm_binary_dispatch` | `plaidml_rt_xsmm_binary_invoke` |

These functions provide the interface between the compiled code and the optimized LIBXSMM implementations.

Sources:
- [pmlc/rt/xsmm.cc:15-455]()

## Key Optimization Passes

The X86 Backend includes several key optimization passes:

### LowerPXAToAffinePass

This pass transforms operations from the PXA dialect to the Affine dialect, including special handling for XSMM operations:

```mermaid
flowchart TD
    PXA["PXA Dialect Op"] --> Convert["LowerPXAToAffinePass"]
    Convert --> Check{"Is GEMM pattern?"}
    Check -- "Yes" --> XSMM["Convert to XSMM Ops"]
    Check -- "No" --> Affine["Convert to Affine Ops"]
    XSMM --> Result["Transformed IR"]
    Affine --> Result
```

Sources:
- [pmlc/target/x86/pipeline.cc:74-92]()

### GemmPxaGenericOpConversion

This pattern identifies and transforms GEMM operations to use XSMM:

```mermaid
flowchart LR
    Match["Match PXA Generic Op"] --> Check{"Is kernel tpp_gemm?"}
    Check -- "Yes" --> Extract["Extract operands & indexing"]
    Check -- "No" --> Fail[/"Fail matching"/]
    Extract --> Lower["GemmLowering transform"]
    Lower --> Result["XSMM operations"]
```

Sources:
- [pmlc/target/x86/xsmm_lowering.cc:557-576]()

### Unary and Binary Operation Conversion

Similar patterns exist for unary and binary element-wise operations:

```mermaid
flowchart TD
    PXA["PXA Generic Op"] --> Check{"Operation type?"}
    Check -- "Unary" --> UMatch["UnaryPxaGenericOpConversion"]
    Check -- "Binary" --> BMatch["BinaryPxaGenericOpConversion"]
    
    UMatch --> UCheck{"Kernel matches?"}
    BMatch --> BCheck{"Kernel matches?"}
    
    UCheck -- "Yes" --> UConvert["Convert to XSMM Unary"]
    BCheck -- "Yes" --> BConvert["Convert to XSMM Binary"]
    
    UCheck -- "No" --> Fail[/"Fail matching"/]
    BCheck -- "No" --> Fail
    
    UConvert --> Result["XSMM operations"]
    BConvert --> Result
```

Sources:
- [pmlc/target/x86/xsmm_lowering.cc:577-702]()

## Build System Integration

The X86 Backend integrates with the PlaidML build system:

```mermaid
flowchart TD
    CMake["CMakeLists.txt"] --> Find{"LIBXSMMROOT exists?"}
    Find -- "Yes" --> UseExisting["Use existing LIBXSMM"]
    Find -- "No" --> Fetch["Fetch and build LIBXSMM"]
    
    UseExisting --> ConfigXSMM["Configure XSMM library"]
    Fetch --> ConfigXSMM
    
    ConfigXSMM --> LinkXSMM["Link XSMM to target"]
    
    X86Target["X86 target library"] --> LinkDeps["Link dependencies"]
    LinkDeps --> LinkXSMM
```

Sources:
- [cmake/third_party/xsmm.cmake:1-56]()
- [pmlc/target/x86/CMakeLists.txt:1-87]()

## Conclusion

The X86 Backend in PlaidML provides a sophisticated compilation pipeline specialized for x86 CPU architectures. Through its multi-stage optimization process, integration with LIBXSMM, and custom layout optimizations, it delivers high-performance implementations of machine learning operations. The backend is particularly effective at optimizing matrix multiplications, convolutions, and element-wise operations, leveraging CPU-specific features like vectorization and multi-threading.

---

# Page: X86 Pipeline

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

# Page: XSMM Integration

# XSMM Integration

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



This page documents the integration of libxsmm (Small Matrix Multiplication library) into PlaidML's x86 backend. The XSMM integration enables highly optimized matrix operations on x86 platforms, particularly for small, dense matrix multiplications - a critical operation in deep learning workloads.

For information about the overall x86 backend architecture, see [X86 Backend](#4.1).

## Overview

XSMM (Intel XSMM or libxsmm) is a specialized library that provides highly optimized implementations of small, dense matrix operations for x86 architectures. PlaidML integrates with XSMM through:

1. A custom MLIR dialect that defines operations for working with XSMM
2. Conversion patterns that transform high-level operations to XSMM calls
3. Runtime functions that interface with the libxsmm library
4. Build system integration for compiling and linking with libxsmm

The primary focus is on GEMM (General Matrix Multiplication) operations, as well as variant operations like GEMM with ReLU, GEMM with bias addition, and Batch Reduction GEMM operations.

## Architecture

The integration with XSMM fits into PlaidML's compilation pipeline, specifically within the x86 backend. XSMM operations appear during the middle and late phases of compilation.

```mermaid
graph TD
    subgraph "High-Level Pipeline"
        EDSL["PlaidML EDSL"]
        TILE["Tile Dialect"]
        PXA["PXA Dialect"]
    end
    
    subgraph "X86 Backend Pipeline Stages"
        STAGE1["Stage 1: Algebraic Optimizations"]
        STAGE2["Stage 2: Fusion & Memory Optimizations"]
        STAGE3["Stage 3: Lower-Level Transformations"]
        STAGE4["Stage 4: Backend-Specific Transformations"]
    end
    
    subgraph "XSMM Integration"
        STENCIL["StencilTppGemmPass"]
        LOWER_PXA["LowerPXAToAffinePass"]
        XSMM_DIALECT["XSMM Dialect"]
        XSMM_RUNTIME["XSMM Runtime Functions"]
        LIBXSMM["libxsmm library"]
    end
    
    EDSL --> TILE
    TILE --> PXA
    
    PXA --> STAGE1
    STAGE1 --> STAGE2
    STAGE2 --> STAGE3
    STAGE3 --> STAGE4
    
    STAGE2 --> STENCIL
    STENCIL --> PXA
    
    STAGE3 --> LOWER_PXA
    LOWER_PXA --> XSMM_DIALECT
    
    XSMM_DIALECT --> STAGE4
    STAGE4 --> XSMM_RUNTIME
    XSMM_RUNTIME --> LIBXSMM
```

Sources: [pmlc/target/x86/pipeline.cc:64-402](), [pmlc/target/x86/xsmm_lowering.cc:27-556]()

## XSMM Dialect

The XSMM dialect defines operations that interface with the libxsmm library. The dialect is implemented in the `pmlc/dialect/xsmm/ir` directory.

### Operation Categories

The XSMM dialect operations fall into three main categories:

1. **GEMM Operations**: For general matrix multiplication
2. **Batch Reduction GEMM Operations**: For batch reduction matrix multiplication
3. **Element-wise Operations**: For unary (e.g., ReLU) and binary (e.g., addition) operations

Each category follows a pattern of having both a "dispatch" operation that selects an appropriate kernel from libxsmm, and an "invoke" operation that executes the selected kernel.

```mermaid
graph TD
    subgraph "XSMM Dialect Operations"
        subgraph "GEMM Operations"
            GEMM_DISPATCH["GemmDispatchF32Op"]
            GEMM_INVOKE["GemmInvokeF32Op"]
            GEMM_RELU_DISPATCH["Gemm_ReluDispatchF32Op"]
            GEMM_RELU_INVOKE["Gemm_ReluInvokeF32Op"]
            GEMM_BIAS_DISPATCH["Gemm_BiasDispatchF32Op"]
            GEMM_BIAS_INVOKE["Gemm_BiasInvokeF32Op"]
        end
        
        subgraph "Batch Reduction GEMM Operations"
            BRGEMM_DISPATCH["BRGemmDispatchF32Op"]
            BRGEMM_INVOKE["BRGemmInvokeF32Op"]
            BRGEMM_OFFS_DISPATCH["BRGemmOffsDispatchF32Op"]
            BRGEMM_OFFS_INVOKE["BRGemmOffsInvokeF32Op"]
        end
        
        subgraph "Element-wise Operations"
            UNARY_DISPATCH["UnaryDispatchOp"]
            UNARY_INVOKE["UnaryInvokeOp"]
            BINARY_DISPATCH["BinaryDispatchOp"]
            BINARY_INVOKE["BinaryInvokeOp"]
        end
    end
    
    GEMM_DISPATCH --> GEMM_INVOKE
    GEMM_RELU_DISPATCH --> GEMM_RELU_INVOKE
    GEMM_BIAS_DISPATCH --> GEMM_BIAS_INVOKE
    
    BRGEMM_DISPATCH --> BRGEMM_INVOKE
    BRGEMM_OFFS_DISPATCH --> BRGEMM_OFFS_INVOKE
    
    UNARY_DISPATCH --> UNARY_INVOKE
    BINARY_DISPATCH --> BINARY_INVOKE
```

Sources: [pmlc/dialect/xsmm/ir/ops.td:97-467](), [pmlc/dialect/xsmm/ir/ops.cc:14-242]()

### Key Operations

The following table shows the primary XSMM operations and their purposes:

| Operation Type | Dispatch Operation | Invoke Operation | Description |
|----------------|-------------------|------------------|-------------|
| GEMM | `GemmDispatchF32Op` | `GemmInvokeF32Op` | General Matrix Multiplication |
| GEMM with ReLU | `Gemm_ReluDispatchF32Op` | `Gemm_ReluInvokeF32Op` | GEMM followed by ReLU activation |
| GEMM with Bias | `Gemm_BiasDispatchF32Op` | `Gemm_BiasInvokeF32Op` | GEMM with bias addition |
| Batch Reduction GEMM | `BRGemmDispatchF32Op` | `BRGemmInvokeF32Op` | Batch Reduction GEMM |
| Unary Operations | `UnaryDispatchOp` | `UnaryInvokeOp` | Element-wise unary operations |
| Binary Operations | `BinaryDispatchOp` | `BinaryInvokeOp` | Element-wise binary operations |

Sources: [pmlc/dialect/xsmm/ir/ops.td:97-467]()

## Lowering Process

The conversion from PlaidML's PXA dialect to XSMM operations happens in multiple steps:

1. The `StencilTppGemmPass` identifies patterns in PXA operations that can be efficiently executed using XSMM
2. The `LowerPXAToAffinePass` converts these PXA operations to XSMM operations

```mermaid
graph TD
    PXA_GENERIC["pxa.generic with @tpp_gemm kernel"]
    
    subgraph "XSMM Lowering (GemmPxaGenericOpConversion)"
        MATCH["Match tpp_gemm kernel"]
        TILE_EXTRACT["Extract tile sizes"]
        LEADING_DIM["Calculate leading dimensions"]
        CREATE_DISPATCH["Create XSMM Dispatch Op"]
        CREATE_INVOKE["Create XSMM Invoke Op"]
    end
    
    subgraph "XSMM Dialect Operations"
        GEMM_DISPATCH["xsmm.gemm.dispatch.f32"]
        GEMM_INVOKE["xsmm.gemm.invoke.f32"]
    end
    
    PXA_GENERIC --> MATCH
    MATCH --> TILE_EXTRACT
    TILE_EXTRACT --> LEADING_DIM
    LEADING_DIM --> CREATE_DISPATCH
    CREATE_DISPATCH --> GEMM_DISPATCH
    CREATE_DISPATCH --> CREATE_INVOKE
    CREATE_INVOKE --> GEMM_INVOKE
```

Sources: [pmlc/target/x86/xsmm_lowering.cc:557-577](), [pmlc/target/x86/xsmm_lowering.cc:119-555]()

### Conversion Patterns

The main conversion patterns implemented in `pmlc/target/x86/xsmm_lowering.cc` are:

- `GemmPxaGenericOpConversion`: Converts PXA GEMM operations to XSMM GEMM operations
- `UnaryPxaGenericOpConversion`: Converts PXA unary operations to XSMM unary operations
- `BinaryPxaGenericOpConversion`: Converts PXA binary operations to XSMM binary operations

These patterns are registered in the `LowerPXAToAffinePass`, which is part of Stage 3 of the X86 pipeline.

### Lowering Example

Here's an example of the transformation from PXA to XSMM:

```mlir
// Before lowering
%0 = pxa.generic (%C[%i, %j]:#map0) <addf> @tpp_gemm(%A[%i, %k]:#map1, %B[%k, %j]:#map2) tile: [2, 2, 2]
  : (memref<4x8xf32>, memref<8x6xf32>) -> memref<4x6xf32>

// After lowering
%ptr = xsmm.gemm.dispatch.f32 [2, 2, 2], [8, 6, 6]
xsmm.gemm.invoke.f32 %ptr, %C[%i, %j] = %A[%i, %k], %B[%k, %j]
  : (memref<4x8xf32>, memref<8x6xf32>) -> memref<4x6xf32>
```

Sources: [pmlc/target/x86/tests/xsmm_lowering.mlir:11-24]()

## Runtime Integration

The XSMM runtime integration consists of C functions that bridge the gap between the LLVM IR generated from XSMM operations and the libxsmm library.

```mermaid
graph TD
    subgraph "LLVM IR (Generated Code)"
        CALL_DISPATCH["Call to XSMM Dispatch Function"]
        CALL_INVOKE["Call to XSMM Invoke Function"]
    end
    
    subgraph "PlaidML Runtime (pmlc/rt/xsmm.cc)"
        DISPATCH_FUNCTION["plaidml_rt_xsmm_gemm_dispatch_f32"]
        INVOKE_FUNCTION["plaidml_rt_xsmm_gemm_invoke_f32"]
    end
    
    subgraph "libxsmm"
        LIBXSMM_DISPATCH["libxsmm_dispatch_gemm_v2"]
        LIBXSMM_INVOKE["libxsmm_gemm"]
    end
    
    CALL_DISPATCH --> DISPATCH_FUNCTION
    CALL_INVOKE --> INVOKE_FUNCTION
    
    DISPATCH_FUNCTION --> LIBXSMM_DISPATCH
    INVOKE_FUNCTION --> LIBXSMM_INVOKE
```

Sources: [pmlc/rt/xsmm.cc:17-56]()

### Runtime Functions

The key runtime functions include:

- `plaidml_rt_xsmm_gemm_dispatch_f32`: Creates a GEMM kernel for the given dimensions and strides
- `plaidml_rt_xsmm_gemm_invoke_f32`: Executes a GEMM kernel with the provided matrices
- Additional functions for variants like ReLU, bias, batch reduction, etc.

These functions are implemented in `pmlc/rt/xsmm.cc` and are called by the generated LLVM IR code.

### Runtime Function Example

```cpp
extern "C" void plaidml_rt_xsmm_gemm_invoke_f32(int64_t funcAddr, float *a,
                                               float *b, float *c) {
  libxsmm_xmmfunction sgemm;
  libxsmm_gemm_param gemm_param;
  gemm_param.a.primary = reinterpret_cast<void *>(b);
  gemm_param.b.primary = reinterpret_cast<void *>(a);
  gemm_param.c.primary = reinterpret_cast<void *>(c);
  sgemm.gemm = reinterpret_cast<libxsmm_gemmfunction>(funcAddr);
  sgemm.gemm(&gemm_param);
}
```

Sources: [pmlc/rt/xsmm.cc:17-26]()

## Build Integration

The integration with libxsmm is handled by the CMake build system in `cmake/third_party/xsmm.cmake`.

The build integration:
1. Checks if a pre-existing libxsmm installation is available through the `LIBXSMMROOT` environment variable
2. If not available, fetches libxsmm from GitHub and builds it from source
3. Sets up the necessary include directories and compilation flags
4. Creates a static library target `xsmm` that is linked into the PlaidML X86 backend

```cmake
add_library(xsmm STATIC ${XSMM_SRCS})
target_include_directories(xsmm PUBLIC ${XSMM_INCLUDE_DIRS})
target_compile_definitions(xsmm PRIVATE
  __BLAS=0
)
add_definitions(-DLIBXSMM_DEFAULT_CONFIG -U_DEBUG)
```

The X86 backend explicitly depends on the `xsmm` target in its CMake configuration:

```cmake
pml_cc_library(
  NAME x86
  # ...
  DEPS
    # ...
    xsmm
)
```

Sources: [cmake/third_party/xsmm.cmake:1-55](), [pmlc/target/x86/CMakeLists.txt:1-54]()

## Usage Examples

Let's examine how XSMM operations are used in practical scenarios:

### Basic GEMM Operation

```mlir
// Dispatch the GEMM kernel
%ptr = xsmm.gemm.dispatch.f32 [2, 2, 2], [2, 2, 2]

// Invoke the kernel with input matrices A and B, and output matrix C
xsmm.gemm.invoke.f32 %ptr, %C[%i, %j] = %A[%i, %k], %B[%k, %j]
  : (memref<8x8xf32>, memref<8x8xf32>) -> memref<8x8xf32>
```

Sources: [pmlc/dialect/xsmm/tests/roundtrip.mlir:3-15]()

### Unary Operation (ReLU)

```mlir
// Dispatch the ReLU kernel
%relu = xsmm.unary.dispatch RELU(f32, [2, 2], 2, 2, 0) : (f32) -> f32

// Invoke the kernel with input matrix I and output matrix O
xsmm.unary.invoke %O[%i, %j] = %relu(%I[%j, %i]) : (memref<8x8xf32>) -> memref<8x8xf32>
```

Sources: [pmlc/dialect/xsmm/tests/roundtrip.mlir:19-30]()

### Batch Reduction GEMM Operation

```mlir
// Dispatch a batch reduction GEMM kernel
%ptr = xsmm.brgemm.offs.dispatch.f32 [16, 64, 3], [6, 64, 64]

// Invoke the kernel with multiple batches
xsmm.brgemm.offs.invoke.f32 %ptr, %O[%c0, %c0, %c0, %c0] = %I[%c0, %c0, %c0, %c0], %K[%c0, %c0, %c0, %c0], 
  aOffsets = [1, 2], bOffsets = [1, 2], numBatches = 2 
  : (memref<1x230x230x3xf32>, memref<7x7x3x64xf32>) -> memref<1x1x16x64xf32>
```

Sources: [pmlc/dialect/xsmm/tests/roundtrip.mlir:44-53]()

## X86 Pipeline Integration

The XSMM integration is embedded within the X86 backend pipeline, which consists of four stages:

1. **Stage 1**: High-level algebraic optimizations and layout reordering
2. **Stage 2**: Fusion and memory optimizations, including the `StencilTppGemmPass` that prepares operations for XSMM
3. **Stage 3**: Lower-level transformations, including the `LowerPXAToAffinePass` that converts operations to XSMM
4. **Stage 4**: Backend-specific transformations, including lowering to LLVM

```cpp
void pipelineBuilderStage2(OpPassManager &pm, const Options &options) {
  // ...
  pm.addNestedPass<func::FuncOp>(
      createStencilTppGemmPass(/*numThreads=*/maxThreads,
                              /*isBatched=*/true));
  // ...
}

void pipelineBuilderStage3(OpPassManager &pm) {
  pm.addPass(createLowerPXAToAffinePass());
  // ...
}
```

Sources: [pmlc/target/x86/pipeline.cc:289-301](), [pmlc/target/x86/pipeline.cc:362-364]()

## Conclusion

The XSMM integration in PlaidML enables highly optimized matrix operations on x86 platforms by leveraging libxsmm. By using libxsmm's optimized implementations for small matrix operations, PlaidML achieves better performance for deep learning workloads on x86 hardware.

The integration spans multiple layers of the stack:
1. At the dialect level with the XSMM dialect
2. At the compiler level with conversion patterns
3. At the runtime level with bridging functions to libxsmm
4. At the build level with CMake integration

This comprehensive integration ensures that matrix operations in PlaidML can leverage the full performance potential of x86 hardware through the specialized optimizations in libxsmm.

Sources: [pmlc/target/x86/pipeline.cc:64-402](), [pmlc/target/x86/xsmm_lowering.cc:27-556](), [pmlc/rt/xsmm.cc:17-654](), [cmake/third_party/xsmm.cmake:1-55]()

---

# Page: Framework Integration

# Framework Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/pml_cc_test.cmake](cmake/pml_cc_test.cmake)
- [cmake/pml_lit_test.cmake](cmake/pml_lit_test.cmake)
- [cmake/pml_python.cmake](cmake/pml_python.cmake)
- [networks/scitile/LAS/CMakeLists.txt](networks/scitile/LAS/CMakeLists.txt)
- [networks/scitile/LAS/cg_tests.py](networks/scitile/LAS/cg_tests.py)
- [networks/scitile/LAS/conjgrad.py](networks/scitile/LAS/conjgrad.py)
- [plaidml/bridge/keras/CMakeLists.txt](plaidml/bridge/keras/CMakeLists.txt)
- [plaidml/bridge/keras/__init__.py](plaidml/bridge/keras/__init__.py)
- [plaidml/bridge/keras/backend_test.py](plaidml/bridge/keras/backend_test.py)
- [plaidml/bridge/openvino/CMakeLists.txt](plaidml/bridge/openvino/CMakeLists.txt)
- [plaidml/bridge/openvino/plaidml_ops.def](plaidml/bridge/openvino/plaidml_ops.def)
- [plaidml/bridge/openvino/tests/functional/CMakeLists.txt](plaidml/bridge/openvino/tests/functional/CMakeLists.txt)
- [plaidml/edsl/tests/CMakeLists.txt](plaidml/edsl/tests/CMakeLists.txt)

</details>



## Purpose and Scope

This document explains how PlaidML integrates with popular machine learning frameworks. PlaidML serves as a backend for these frameworks, allowing them to utilize PlaidML's optimized compilation pipeline and execute operations on various hardware targets. This document covers the integration with Keras and OpenVINO, detailing the architecture, implementation, and build processes for these framework bridges.

For information about the core PlaidML architecture, see [Architecture](#2).
For details on the compiler pipeline that these frameworks ultimately utilize, see [Compiler Pipeline](#2.2).

## Architecture Overview

### PlaidML Framework Integration Architecture

```mermaid
flowchart TD
    subgraph "ML Frameworks"
        K["Keras"]
        OV["OpenVINO"]
    end
    
    subgraph "Framework Bridges"
        KB["Keras Bridge
        plaidml.bridge.keras"]
        OVB["OpenVINO Bridge
        plaidml.bridge.openvino"]
    end
    
    subgraph "PlaidML Core"
        EDSL["Embedded DSL (EDSL)"]
        OPS["Operation Library"]
        EXEC["Execution Engine"]
    end
    
    K --> KB
    OV --> OVB
    
    KB --> EDSL
    KB --> OPS
    KB --> EXEC
    
    OVB --> EDSL
    OVB --> OPS
    OVB --> EXEC
    
    EDSL --> CT["Compiler Toolchain"]
    OPS --> CT
    
    CT --> BT["Backend Targets (X86, etc)"]
```

Sources: 
- [CMakeLists.txt:136-137]()
- [plaidml/bridge/keras/__init__.py:1-20]()
- [plaidml/bridge/openvino/CMakeLists.txt:1-29]()

The diagram illustrates how machine learning frameworks like Keras and OpenVINO connect to PlaidML through framework-specific bridges. These bridges translate framework-specific operations and models into PlaidML's Embedded Domain-Specific Language (EDSL), which is then passed to the PlaidML compiler toolchain and eventually executed on the target hardware.

## Keras Bridge

The Keras Bridge allows PlaidML to act as a backend for the Keras deep learning framework. It implements the Keras backend API, enabling Keras models to run on hardware supported by PlaidML.

### Implementation Structure

```mermaid
flowchart TD
    subgraph "Keras API"
        KF["Keras Frontend"]
        KB["Keras Backend API"]
    end
    
    subgraph "PlaidML Keras Bridge"
        PKBI["__init__.py
        Backend Implementation"]
        KC["_KerasNode Class"]
        KO["Operator Functions
        conv2d, dense, etc."]
        KR["_Runner Class
        Program Execution"]
    end
    
    subgraph "PlaidML Core"
        PE["plaidml.edsl"]
        PO["plaidml.op"]
        PX["plaidml.exec"]
    end
    
    KF --> KB
    KB --> PKBI
    
    PKBI --> KC
    PKBI --> KO
    PKBI --> KR
    
    KC --> PE
    KO --> PO
    KR --> PX
```

Sources:
- [plaidml/bridge/keras/__init__.py:115-169]()
- [plaidml/bridge/keras/__init__.py:178-310]()
- [plaidml/bridge/keras/__init__.py:580-700]()

### Key Components

1. **Keras Backend Implementation**: The bridge implements the Keras backend API in `plaidml/bridge/keras/__init__.py`. This includes tensor operations, neural network layers, and utility functions required by Keras.

2. **_KerasNode Class**: This class represents a node in the computation graph. It wraps PlaidML tensors and provides operator overloading for arithmetic operations.

   ```python
   class _KerasNode(object):
       def __init__(self, opname, name=None, input=None, tensor=None, var=None, const=None, operands=[]):
           # Implementation details
           pass
   ```

3. **_Runner Class**: Handles the compilation and execution of PlaidML programs created from Keras operations.

   ```python
   class _Runner(object):
       def __init__(self, name, shapes, inputs, outputs, updates):
           # Implementation details
           pass
       
       def run(self, inputs):
           # Execution implementation
           pass
   ```

### Supported Operations

The Keras bridge supports a wide range of operations required by Keras, including:

- Basic tensor operations (add, subtract, multiply, divide)
- Neural network layers (convolution, pooling, dense)
- Activation functions (relu, sigmoid, tanh)
- Loss functions (binary crossentropy, categorical crossentropy)
- Optimizers (gradient descent operations)

### Usage Example

To use PlaidML with Keras, you simply need to set the Keras backend to PlaidML before importing Keras:

```python
import os
os.environ['KERAS_BACKEND'] = 'plaidml.bridge.keras'
import keras
```

Sources:
- [plaidml/bridge/keras/__init__.py:1-100]()
- [plaidml/bridge/keras/backend_test.py:14]()
- [plaidml/bridge/keras/__init__.py:580-830]()

## OpenVINO Bridge

The OpenVINO Bridge enables OpenVINO models to run on hardware supported by PlaidML. It translates OpenVINO operations into PlaidML operations and utilizes the PlaidML compiler pipeline for optimization and execution.

### Supported Operations

The OpenVINO bridge supports a wide range of operations as defined in `plaidml/bridge/openvino/plaidml_ops.def`, including:

| Category | Operations |
|----------|------------|
| Basic Operations | Add, Subtract, Multiply, Divide, MatMul |
| Neural Network Layers | Convolution, GroupConvolution, DepthToSpace, BatchNormInference |
| Activations | ReLU, Sigmoid, Tanh, HardSigmoid, HSigmoid, Mish |
| Pooling | MaxPool, AvgPool, ROIPooling, PSROIPooling |
| Reshaping | Reshape, Squeeze, Unsqueeze, Transpose |
| Other | Softmax, LogSoftmax, NormalizeL2, FakeQuantize |

### Implementation Structure

```mermaid
flowchart TD
    subgraph "OpenVINO Framework"
        OVF["OpenVINO Frontend"]
        OVP["OpenVINO Plugin API"]
    end
    
    subgraph "PlaidML OpenVINO Bridge"
        POVB["PlaidML Plugin
        plaidml_builder.cpp"]
        POVO["Operation Implementations
        plaidml_ops.cpp"]
        POVU["Utilities
        plaidml_util.cpp"]
    end
    
    subgraph "PlaidML Core"
        PEDSL["plaidml.edsl"]
        POP["plaidml.op"]
        PEXEC["plaidml.exec"]
    end
    
    OVF --> OVP
    OVP --> POVB
    
    POVB --> POVO
    POVB --> POVU
    
    POVO --> PEDSL
    POVO --> POP
    POVB --> PEXEC
```

Sources:
- [plaidml/bridge/openvino/CMakeLists.txt:9-20]()
- [plaidml/bridge/openvino/plaidml_ops.def:1-86]()

### Implementation Details

The OpenVINO bridge is implemented as a plugin for the OpenVINO Inference Engine. The key components include:

1. **PlaidML Builder**: Responsible for building PlaidML computation graphs from OpenVINO operations.

2. **Operation Implementations**: Implementations of OpenVINO operations using PlaidML's EDSL and operation library.

3. **Utilities**: Helper functions for converting between OpenVINO and PlaidML data types and shapes.

The bridge supports over 80 different OpenVINO operations, from basic arithmetic to complex neural network layers as seen in the `plaidml_ops.def` file.

## Build System

Both the Keras and OpenVINO bridges are integrated into the PlaidML build system using CMake.

### CMake Configuration

```mermaid
flowchart TD
    subgraph "Build Configuration"
        CM["CMakeLists.txt
        Main Build Config"]
        PMLB["PlaidML Bridge Directory"]
    end
    
    subgraph "Keras Bridge Build"
        KCM["plaidml/bridge/keras/CMakeLists.txt"]
        KPY["pml_py_library"]
        KWH["pml_py_wheel"]
        KT["pml_py_test"]
    end
    
    subgraph "OpenVINO Bridge Build"
        OVCM["plaidml/bridge/openvino/CMakeLists.txt"]
        OVLIB["pml_cc_library"]
        OVPLG["plugin/"]
        OVTST["tests/functional/"]
    end
    
    CM --> PMLB
    PMLB --> KCM
    PMLB --> OVCM
    
    KCM --> KPY
    KCM --> KWH
    KCM --> KT
    
    OVCM --> OVLIB
    OVCM --> OVPLG
    OVCM --> OVTST
```

Sources:
- [CMakeLists.txt:136-137]()
- [plaidml/bridge/keras/CMakeLists.txt:1-45]()
- [plaidml/bridge/openvino/CMakeLists.txt:1-76]()
- [cmake/pml_python.cmake:9-239]()

### Keras Bridge Build

The Keras bridge is built as a Python library with the following components:

1. **Python Library**: Built using `pml_py_library` in `plaidml/bridge/keras/CMakeLists.txt`
2. **Python Wheel**: Created using `pml_py_wheel` for distribution
3. **Tests**: Run using `pml_py_test` with the test script `backend_test.py`

### OpenVINO Bridge Build

The OpenVINO bridge is built as a C++ library with the following components:

1. **C++ Library**: Built using `pml_cc_library` in `plaidml/bridge/openvino/CMakeLists.txt`
2. **Plugin**: Built in the `plugin/` subdirectory
3. **Tests**: Located in the `tests/functional/` subdirectory

## Testing Framework

Both bridges include extensive tests to ensure compatibility with their respective frameworks.

### Keras Bridge Tests

The Keras bridge tests in `backend_test.py` verify that PlaidML correctly implements the Keras backend API. The tests compare the results of operations between PlaidML, Theano, and TensorFlow backends to ensure consistent behavior.

The tests use a combination of exact comparison (`compareForwardExact`) and approximate comparison (`compareForwardClose`) to handle numerical differences between backends.

### OpenVINO Bridge Tests

The OpenVINO bridge includes functional tests to verify that operations behave correctly. These tests are built with the OpenVINO test framework and include both comprehensive tests and smoke tests for quick verification.

Sources:
- [plaidml/bridge/keras/backend_test.py:115-313]()
- [plaidml/bridge/openvino/tests/functional/CMakeLists.txt:1-39]()
- [cmake/pml_cc_test.cmake:1-110]()
- [cmake/pml_lit_test.cmake:1-58]()

## Conclusion

PlaidML's framework integration system provides bridges to popular machine learning frameworks, allowing them to leverage PlaidML's optimized compilation pipeline and hardware support. The Keras bridge implements the Keras backend API, enabling Keras models to run on PlaidML. The OpenVINO bridge acts as a plugin for the OpenVINO Inference Engine, supporting a wide range of operations.

These bridges are integrated into the PlaidML build system and include extensive tests to ensure compatibility and correctness. The modular design allows PlaidML to support multiple frameworks while sharing the core compilation and execution infrastructure.

---

# Page: OpenVINO Bridge

# OpenVINO Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [cmake/pml_cc_test.cmake](cmake/pml_cc_test.cmake)
- [cmake/pml_lit_test.cmake](cmake/pml_lit_test.cmake)
- [cmake/pml_python.cmake](cmake/pml_python.cmake)
- [configure](configure)
- [networks/scitile/LAS/CMakeLists.txt](networks/scitile/LAS/CMakeLists.txt)
- [networks/scitile/LAS/cg_tests.py](networks/scitile/LAS/cg_tests.py)
- [networks/scitile/LAS/conjgrad.py](networks/scitile/LAS/conjgrad.py)
- [plaidml/bridge/keras/CMakeLists.txt](plaidml/bridge/keras/CMakeLists.txt)
- [plaidml/bridge/openvino/CMakeLists.txt](plaidml/bridge/openvino/CMakeLists.txt)
- [plaidml/bridge/openvino/ops/unsqueeze.cpp](plaidml/bridge/openvino/ops/unsqueeze.cpp)
- [plaidml/bridge/openvino/plaidml_builder.cpp](plaidml/bridge/openvino/plaidml_builder.cpp)
- [plaidml/bridge/openvino/plaidml_builder.hpp](plaidml/bridge/openvino/plaidml_builder.hpp)
- [plaidml/bridge/openvino/plaidml_ops.def](plaidml/bridge/openvino/plaidml_ops.def)
- [plaidml/bridge/openvino/tests/functional/CMakeLists.txt](plaidml/bridge/openvino/tests/functional/CMakeLists.txt)
- [plaidml/bridge/openvino/tests/functional/shared_tests_instances/single_layer_tests/scatter_ND_update.cpp](plaidml/bridge/openvino/tests/functional/shared_tests_instances/single_layer_tests/scatter_ND_update.cpp)
- [plaidml/bridge/openvino/tests/functional/shared_tests_instances/single_layer_tests/scatter_elements_update.cpp](plaidml/bridge/openvino/tests/functional/shared_tests_instances/single_layer_tests/scatter_elements_update.cpp)
- [plaidml/edsl/tests/CMakeLists.txt](plaidml/edsl/tests/CMakeLists.txt)

</details>



## Purpose and Scope

The OpenVINO Bridge is a component of PlaidML that enables integration with Intel's OpenVINO framework. It allows PlaidML to serve as a backend execution engine for OpenVINO, translating OpenVINO's neural network representations into PlaidML's execution format. This document describes the architecture, operation mapping, configuration, and testing of the PlaidML-OpenVINO integration.

For information about other framework integrations such as Keras, see [Keras Bridge](#5.2).

Sources: [plaidml/bridge/openvino/plaidml_builder.hpp](), [CMakeLists.txt:48-48]()

## Architecture Overview

The OpenVINO Bridge creates a pathway between OpenVINO's neural network IR (Intermediate Representation) and PlaidML's execution engine. It translates the computational graph from OpenVINO's nGraph format to PlaidML's EDSL (Embedded Domain-Specific Language) format for execution.

```mermaid
flowchart LR
    subgraph "OpenVINO Framework"
        IR["nGraph IR"]
        NG["nGraph Operations"]
    end
    
    subgraph "PlaidML OpenVINO Bridge"
        BP["Program Builder"]
        OM["Operations Mapping"]
    end
    
    subgraph "PlaidML Core"
        EDSL["EDSL"]
        EXE["Execution Engine"]
    end
    
    IR --> NG
    NG --> BP
    BP --> OM
    OM --> EDSL
    EDSL --> EXE
    
    classDef default stroke-width:1px
```

The bridge consists of several key components:

1. **Program Builder** - Translates nGraph functions and nodes into PlaidML programs
2. **Operations Mapping** - Maps specific OpenVINO operations to their PlaidML EDSL equivalents
3. **Utility Functions** - Provides helper functions for type conversion and tensor manipulation

Sources: [plaidml/bridge/openvino/plaidml_builder.cpp](), [plaidml/bridge/openvino/plaidml_ops.def]()

## Core Components

### Program Builder

The Program Builder is responsible for translating OpenVINO's nGraph representation into PlaidML programs. It consists of two main functions:

1. `buildProgram` - Takes a complete nGraph function and builds a PlaidML program
2. `buildNodeProgram` - Takes a single nGraph node and builds a PlaidML program

The builder traverses the computational graph, handling different node types (constants, parameters, operations, results) and converting them to their PlaidML counterparts.

```mermaid
flowchart TD
    subgraph "ProgramBuilder Class"
        BP["build()"]
        HC["handleConstant()"]
        HP["handleParameter()"]
        HO["handleOutput()"]
        HOP["handleOp()"]
    end
    
    BP --> HC
    BP --> HP
    BP --> HO
    BP --> HOP
    
    subgraph "Input"
        NF["ngraph::Function"]
        II["InputsDataMap"]
        OI["OutputsDataMap"]
    end
    
    subgraph "Output"
        PP["plaidml::Program"]
    end
    
    NF --> BP
    II --> BP
    OI --> BP
    BP --> PP
    
    classDef default stroke-width:1px
```

Sources: [plaidml/bridge/openvino/plaidml_builder.cpp:74-117](), [plaidml/bridge/openvino/plaidml_builder.hpp:16-20]()

### Operations Registry and Mapping

The OpenVINO Bridge includes a registry of operation mappings, which associates OpenVINO operation names with their corresponding PlaidML implementations. This is achieved through the `OpsRegistry` and the operation definition file.

```mermaid
flowchart LR
    subgraph "Operation Registration"
        RO["registerOp()"]
        OPS["OpsRegistry"]
    end
    
    subgraph "Operation Implementation"
        IMPLS["Operation Implementations"]
        CTX["Context"]
    end
    
    RO --> OPS
    OPS -.-> IMPLS
    IMPLS --> CTX
    
    classDef default stroke-width:1px
```

The bridge supports a wide range of neural network operations, including:

| Category | Examples |
|----------|----------|
| Basic Operations | Add, Multiply, Divide, Subtract, Power |
| Neural Network Layers | Convolution, Pooling, Batch Normalization, MatMul |
| Activation Functions | ReLU, Sigmoid, Tanh, Softmax, LogSoftmax |
| Shape Operations | Reshape, Squeeze, Unsqueeze, Transpose |
| Data Movement | Gather, Concat, Split, Tile |
| Advanced Operations | ROI Pooling, PriorBox, NonMaxSuppression |

Sources: [plaidml/bridge/openvino/plaidml_ops.def]()

## Building and Configuration

The OpenVINO bridge is disabled by default in the PlaidML build, but can be enabled during configuration.

To enable the OpenVINO Bridge during build configuration:

```bash
./configure --type=Release --PML_OPENVINO_BRIDGE=ON
```

The bridge requires OpenVINO development packages to be installed. The CMake configuration automatically attempts to find these packages:

```mermaid
flowchart TD
    subgraph "Build Configuration"
        CC["configure script"]
        CM["CMake"]
        OV["PML_OPENVINO_BRIDGE option"]
    end
    
    subgraph "Dependencies"
        IE["Inference Engine"]
        NGRAPH["nGraph"]
    end
    
    CC --> CM
    CM --> OV
    OV --> IE
    OV --> NGRAPH
    
    classDef default stroke-width:1px
```

The CMake configuration for the OpenVINO bridge sets up:
- The OpenVINO plugin library
- Test infrastructure
- Installation targets

Sources: [configure:209-209](), [CMakeLists.txt:48-48](), [plaidml/bridge/openvino/CMakeLists.txt]()

## Implementation Details

### Operation Translation Process

The translation from nGraph operations to PlaidML operations follows these steps:

1. The nGraph function is traversed in topological order
2. Each node (operation, constant, parameter, or result) is handled appropriately:
   - Constants are converted to PlaidML constant tensors
   - Parameters become PlaidML placeholders
   - Regular operations are mapped through the operations registry
   - Results connect outputs to their destinations

For regular operations, the process involves:
1. Getting the PlaidML implementation for the operation type
2. Setting up the operation context with input tensors
3. Extracting operation attributes from the nGraph node
4. Executing the PlaidML implementation
5. Storing the resulting tensor(s) for later use

```mermaid
sequenceDiagram
    participant Builder as ProgramBuilder
    participant Registry as OpsRegistry
    participant OpImpl as Operation Implementation
    participant EDSL as PlaidML EDSL
    
    Builder->>Registry: resolve(node->description())
    Registry-->>Builder: op function
    Builder->>Builder: Create Context with inputs
    Builder->>OpImpl: op(context)
    OpImpl->>EDSL: Create tensors/operations
    EDSL-->>OpImpl: Return result tensor(s)
    OpImpl-->>Builder: Return value tuple
    Builder->>Builder: Store result in tensorMap
    
    Note over Builder,EDSL: Process repeated for each node in the graph
```

Sources: [plaidml/bridge/openvino/plaidml_builder.cpp:234-266]()

### Type Conversion

The bridge includes utilities for converting between OpenVINO and PlaidML data types:

| OpenVINO Type | PlaidML Type |
|---------------|--------------|
| FP32 | FLOAT32 |
| FP16 | FLOAT16 |
| I32 | INT32 |
| I64 | INT64 |
| BOOL | BOOLEAN |

Sources: [plaidml/bridge/openvino/plaidml_util.hpp]()

## Testing Infrastructure

The OpenVINO bridge includes a comprehensive testing framework to ensure compatibility and correctness:

1. **Functional Tests** - Tests for individual operations and small networks
2. **Smoke Tests** - A subset of tests that run quickly to validate basic functionality

Tests are integrated with PlaidML's CMake-based build system and the OpenVINO testing infrastructure.

```mermaid
flowchart LR
    subgraph "Test Categories"
        FT["Functional Tests"]
        ST["Smoke Tests"]
    end
    
    subgraph "Test Targets"
        PTF["PlaidMLFuncTests"]
        PTS["PlaidMLFuncTestsSmoke"]
        CBT["check-bridge-openvino"]
    end
    
    FT --> PTF
    ST --> PTS
    PTF --> CBT
    PTS --> CBT
    
    classDef default stroke-width:1px
```

The test suite verifies support for various layer types, such as:

- Scatter Elements Update
- Scatter ND Update
- Unsqueeze
- And many other operations defined in the OpenVINO specification

Sources: [plaidml/bridge/openvino/tests/functional/CMakeLists.txt](), [plaidml/bridge/openvino/tests/functional/shared_tests_instances/single_layer_tests/scatter_elements_update.cpp](), [plaidml/bridge/openvino/tests/functional/shared_tests_instances/single_layer_tests/scatter_ND_update.cpp]()

## Supported Operations

The OpenVINO bridge supports a wide range of operations defined in the OpenVINO specification. These are registered using a macro-based approach in the [plaidml_ops.def]() file.

Key operation categories include:

1. **Basic Tensor Operations**
   - BinaryOps (Add, Subtract, Multiply, Divide)
   - UnaryOps (Absolute, Negative, Square, Sqrt)
   - Activation functions (ReLU, Sigmoid, Tanh)

2. **Convolution Operations**
   - Convolution
   - GroupConvolution
   - DeformableConvolution
   - ConvolutionBackpropData

3. **Pooling Operations**
   - MaxPool
   - AvgPool
   - ROIPooling
   - ROIAlign

4. **Data Movement and Reshaping**
   - Broadcast
   - Concat
   - Split
   - Reshape
   - Squeeze/Unsqueeze
   - Transpose

5. **Advanced Operations**
   - BatchNormInference
   - MatMul
   - Softmax
   - TopK
   - NonMaxSuppression
   - PriorBox

The complete list contains over 80 operations, covering most common deep learning model requirements.

Sources: [plaidml/bridge/openvino/plaidml_ops.def]()

## Integration with PlaidML System

The OpenVINO Bridge fits into the overall PlaidML architecture as one of several framework integration points. It allows models developed or converted to the OpenVINO format to leverage PlaidML's optimization and execution capabilities.

```mermaid
flowchart TD
    subgraph "Machine Learning Frameworks"
        OV["OpenVINO"]
        K["Keras"]
        O["Other Frameworks"]
    end
    
    subgraph "PlaidML Bridges"
        OVB["OpenVINO Bridge"]
        KB["Keras Bridge"]
    end
    
    subgraph "PlaidML Core"
        EDSL["EDSL - Embedded DSL"]
        compiler["Compiler Pipeline"]
        runtime["Execution Engine"]
    end
    
    OV --> OVB
    K --> KB
    OVB --> EDSL
    KB --> EDSL
    EDSL --> compiler
    compiler --> runtime
    
    classDef default stroke-width:1px
```

Sources: [CMakeLists.txt]()

## Conclusion

The OpenVINO Bridge provides a way to use PlaidML as a backend for executing neural networks defined in the OpenVINO framework. It maps OpenVINO's nGraph representation to PlaidML's EDSL, enabling optimized execution on various hardware targets supported by PlaidML.

The bridge is an optional component in the PlaidML build system, can be enabled during configuration, and comes with a comprehensive testing infrastructure to ensure compatibility and correctness.

---

# Page: Keras Bridge

# Keras Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plaidml/bridge/keras/__init__.py](plaidml/bridge/keras/__init__.py)
- [plaidml/bridge/keras/backend_test.py](plaidml/bridge/keras/backend_test.py)

</details>



The Keras Bridge enables Keras to use PlaidML as a backend for deep learning operations. This page documents the integration between Keras and PlaidML, focusing on the implementation details of the bridge. For information about other framework integrations, see [Framework Integration](#5).

## Overview

The Keras Bridge provides a PlaidML implementation of the Keras backend API, allowing Keras models to run on hardware supported by PlaidML. This bridge translates Keras tensor operations into PlaidML's Embedded Domain-Specific Language (EDSL) operations, which are then compiled and executed by the PlaidML runtime.

```mermaid
flowchart TB
    subgraph "User Application"
        KerasModel["Keras Model"]
    end
    
    subgraph "Keras Bridge"
        KB["PlaidML Keras Backend"]
        KF["_Function"]
        KN["_KerasNode"]
    end
    
    subgraph "PlaidML Core"
        EDSL["PlaidML EDSL"]
        OP["PlaidML Ops"]
        RT["PlaidML Runtime"]
    end
    
    KerasModel --> KB
    KB --> KN
    KB --> KF
    KN --> EDSL
    KF --> RT
    EDSL --> OP
    OP --> RT
```

Sources: [plaidml/bridge/keras/__init__.py:1-144](), [plaidml/bridge/keras/__init__.py:1792]()

## Key Components

### Keras Node

The `_KerasNode` class is the core building block for tensor operations in the bridge. It wraps PlaidML's tensor objects and operations while providing a Keras-compatible interface.

```mermaid
classDiagram
    class _KerasNode {
        +tensor: edsl.Tensor
        +buffer: plaidml.Buffer
        +opname: string
        +name: string
        +operands: List[_KerasNode]
        +eval()
        +__getitem__(key)
        +__neg__()
        +__add__(other)
        +__sub__(other)
        +__mul__(other)
        +__div__(other)
    }
```

Sources: [plaidml/bridge/keras/__init__.py:178-310]()

### Function Execution

The `_Function` and `_Runner` classes handle the compilation and execution of PlaidML programs. When a Keras model is run, these components:
1. Build PlaidML programs from operations
2. Compile the programs
3. Execute the compiled programs
4. Handle data transfer between CPU memory and accelerator memory

```mermaid
flowchart TB
    subgraph "Function Definition"
        FI["Function Inputs"]
        FO["Function Outputs"]
        FU["Function Updates"]
    end
    
    subgraph "Compilation"
        CS["Input Shapes"]
        CR["_Runner Creation"]
        CP["Program Compilation"]
    end
    
    subgraph "Execution"
        DI["Input Data Transfer"]
        EX["Program Execution"]
        DO["Output Data Transfer"]
        UP["Apply Updates"]
    end
    
    FI --> CS
    FO --> CR
    FU --> CR
    CS --> CR
    CR --> CP
    CP --> DI
    DI --> EX
    EX --> DO
    EX --> UP
```

Sources: [plaidml/bridge/keras/__init__.py:115-169](), [plaidml/bridge/keras/__init__.py:886-896]()

## Backend API Implementation

The Keras Bridge implements all the functions required by the Keras backend API, divided into several categories:

### Tensor Operations

Basic mathematical operations that form the foundation of neural network computation:

| Operation Type | Implemented Functions |
|----------------|----------------------|
| Arithmetic | `add`, `subtract`, `multiply`, `divide` |
| Comparison | `equal`, `not_equal`, `greater`, `less`, `greater_equal`, `less_equal` |
| Mathematical | `abs`, `square`, `sqrt`, `exp`, `log`, `pow`, `clip` |
| Reduction | `sum`, `prod`, `mean`, `max`, `min`, `all`, `any` |
| Shape Manipulation | `reshape`, `transpose`, `permute_dimensions`, `flatten`, `squeeze` |

Sources: [plaidml/bridge/keras/__init__.py:339-462](), [plaidml/bridge/keras/__init__.py:463-569](), [plaidml/bridge/keras/__init__.py:1350-1369]()

### Neural Network Operations

Advanced operations specialized for neural networks:

```mermaid
flowchart LR
    subgraph "Convolution Operations"
        Conv["conv2d"]
        SepConv["separable_conv2d"]
        DepthConv["depthwise_conv2d"]
        Conv1D["conv1d"]
        Conv3D["conv3d"]
        ConvTrans["conv_transpose"]
    end
    
    subgraph "Pooling Operations"
        Pool2D["pool2d"]
        Pool3D["pool3d"]
        MaxPool["max_pool"]
        AvgPool["avg_pool"]
    end
    
    subgraph "Normalization"
        BatchNorm["batch_normalization"]
        L2Norm["l2_normalize"]
    end
    
    Conv --> conv["plaidml_op.convolution"]
    SepConv --> Conv
    DepthConv --> Conv
    Conv1D --> Conv
    Conv3D --> Conv
    ConvTrans --> conv
    
    Pool2D --> pool["plaidml_op.pool"]
    Pool3D --> pool
    MaxPool --> Pool2D
    AvgPool --> Pool2D
    
    BatchNorm --> norm["normalize_batch_in_training"]
    L2Norm --> sq["square"]
    L2Norm --> sum["sum"]
    L2Norm --> sqrt["sqrt"]
```

Sources: [plaidml/bridge/keras/__init__.py:589-780](), [plaidml/bridge/keras/__init__.py:1210-1247](), [plaidml/bridge/keras/__init__.py:1126-1148](), [plaidml/bridge/keras/__init__.py:1019-1021]()

### Activation Functions

Implementation of common activation functions used in neural networks:

| Activation | Function |
|------------|----------|
| ReLU | `relu` |
| Sigmoid | `sigmoid` |
| Tanh | `tanh` |
| Softmax | `softmax` |
| ELU | `elu` |
| Hard Sigmoid | `hard_sigmoid` |
| Softplus | `softplus` |
| Softsign | `softsign` |

Sources: [plaidml/bridge/keras/__init__.py:1323-1601]()

### Loss Functions

Implementations of loss functions for training neural networks:

- `binary_crossentropy` - For binary classification
- `categorical_crossentropy` - For multi-class classification
- `sparse_categorical_crossentropy` - For multi-class classification with integer labels

Sources: [plaidml/bridge/keras/__init__.py:481-611]()

### Variable Management

Functions for creating and managing tensor variables:

- `variable` - Creates variables with initial values
- `placeholder` - Creates symbolic tensors for inputs
- `constant` - Creates tensors with constant values
- `ones`, `zeros`, `ones_like`, `zeros_like` - Creates tensors filled with ones or zeros

Sources: [plaidml/bridge/keras/__init__.py:1756-1791](), [plaidml/bridge/keras/__init__.py:1200-1208](), [plaidml/bridge/keras/__init__.py:571-580]()

## Integration with Keras

To use PlaidML as the backend for Keras, the `keras.json` configuration file needs to be modified, or the `KERAS_BACKEND` environment variable can be set to `plaidml.bridge.keras`.

```python
# Setting the backend via environment variable
import os
os.environ['KERAS_BACKEND'] = 'plaidml.bridge.keras'

# Import keras after setting the backend
import keras
```

Source: [plaidml/bridge/keras/backend_test.py:14]()

## Special Features

### Learning Phase

The Keras Bridge supports the learning phase toggle, which allows operations to behave differently during training and inference:

- `learning_phase()` - Returns the current learning phase
- `set_learning_phase(value)` - Sets the learning phase to 0 (testing) or 1 (training)
- `in_train_phase(x, alt, training=None)` - Returns x if in training phase, alt otherwise
- `in_test_phase(x, alt, training=None)` - Returns x if in testing phase, alt otherwise

Sources: [plaidml/bridge/keras/__init__.py:1024-1030](), [plaidml/bridge/keras/__init__.py:1539-1545](), [plaidml/bridge/keras/__init__.py:956-986]()

### RNN Support

The bridge provides support for recurrent neural networks through:

- `rnn` - Implements the general recurrent neural network algorithm
- `batch_dot` - For merging recurrent outputs
- `foldl`, `foldr` (unimplemented) - For folding over sequences

Sources: [plaidml/bridge/keras/__init__.py:1418-1471](), [plaidml/bridge/keras/__init__.py:375-414]()

## Random Operations

The bridge includes implementations of random number generators required for neural network initialization and training:

- `random_normal` - Generates random values from a normal distribution
- `random_uniform` - Generates random values from a uniform distribution
- `truncated_normal` - Generates random values from a truncated normal distribution
- `random_binomial` (unimplemented) - Generates random values from a binomial distribution

Sources: [plaidml/bridge/keras/__init__.py:1274-1333]()

## Implementation Status

Not all Keras backend functions are fully implemented in the bridge. Unimplemented functions typically raise a `NotImplementedError` with a helpful message:

```mermaid
flowchart TB
    Implemented["Implemented Functions"]
    Unimplemented["Unimplemented Functions"]
    Wrapper["_report_unimplemented()"]
    
    Unimplemented --> Wrapper
    Wrapper --> Error["NotImplementedError Exception"]
    
    Implemented --> PlaidML["PlaidML Implementation"]
    PlaidML --> EDSL["PlaidML EDSL"]
    EDSL --> Execution["Program Execution"]
```

Sources: [plaidml/bridge/keras/__init__.py:326-331]()

## Testing

The Keras Bridge includes comprehensive tests that validate its behavior against other Keras backends, particularly TensorFlow and Theano. These tests help ensure compatibility with the standard Keras API:

- `compareForwardExact` - Compares exact outputs across backends
- `compareForwardClose` - Compares approximate outputs within a tolerance
- `opTest` - Tests operators with various inputs, including gradient computation

Sources: [plaidml/bridge/keras/backend_test.py:115-314]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [configure](configure)
- [environment-minimal-restrictive.yml](environment-minimal-restrictive.yml)
- [environment.yml](environment.yml)
- [plaidml/bridge/openvino/ops/unsqueeze.cpp](plaidml/bridge/openvino/ops/unsqueeze.cpp)
- [plaidml/bridge/openvino/plaidml_builder.cpp](plaidml/bridge/openvino/plaidml_builder.cpp)
- [plaidml/bridge/openvino/plaidml_builder.hpp](plaidml/bridge/openvino/plaidml_builder.hpp)
- [plaidml/bridge/openvino/tests/functional/shared_tests_instances/single_layer_tests/scatter_ND_update.cpp](plaidml/bridge/openvino/tests/functional/shared_tests_instances/single_layer_tests/scatter_ND_update.cpp)
- [plaidml/bridge/openvino/tests/functional/shared_tests_instances/single_layer_tests/scatter_elements_update.cpp](plaidml/bridge/openvino/tests/functional/shared_tests_instances/single_layer_tests/scatter_elements_update.cpp)
- [pmlc/tools/pmlc-opt/pmlc-opt.cc](pmlc/tools/pmlc-opt/pmlc-opt.cc)

</details>



This page provides an overview of the PlaidML build infrastructure, detailing how the project is built, configured, and maintained. It covers the core build systems, environment setup, and build processes used throughout the project. For detailed guides on development environment setup, see [Environment Setup](#7.1).

## Overview

PlaidML uses a hybrid build system that integrates both CMake and Bazel, orchestrated through a central Python configuration script. This design supports development across multiple platforms while maintaining a consistent build environment.

```mermaid
flowchart TD
    subgraph "Build Configuration"
        CONFIG["configure script"] --> CMAKE["CMake"]
        CONFIG --> BAZEL["Bazel"]
    end
    
    subgraph "Environment Management"
        ENV_YML["environment.yml"]
        CONFIG --> CONDA["Conda Environment"]
        ENV_YML --> CONDA
    end
    
    subgraph "Build Process"
        CMAKE --> BUILD["Build Files"]
        BAZEL --> BUILD
        BUILD --> ARTIFACTS["Artifacts"]
        ARTIFACTS --> LIBS["Libraries"]
        ARTIFACTS --> TOOLS["Tools"]
        ARTIFACTS --> TESTS["Tests"]
    end
    
    subgraph "CI Integration"
        CI["CI System"] --> CONFIG
        CI --> TESTS
    end
```

Sources: [configure:1-310]()

## Build Environment

The build environment is managed primarily through Conda, which handles dependencies and tool versions to ensure consistent builds across platforms. The environment definitions are stored in YAML files.

### Core Environment Files

- `environment.yml` - Standard development environment with all dependencies
- `environment-minimal-restrictive.yml` - Minimal environment with restricted versions

The environment includes essential tools like CMake, Ninja, compilers, and libraries required for building PlaidML.

```mermaid
flowchart LR
    subgraph "Environment Definition"
        ENV_YML["environment.yml"] --> |"defines"| DEPS["Dependencies"]
    end
    
    subgraph "Dependencies"
        DEPS --> BUILD_TOOLS["Build Tools"]
        DEPS --> ML_FRAMEWORKS["ML Frameworks"]
        DEPS --> DEV_TOOLS["Development Tools"]
    end
    
    subgraph "Build Tools"
        BUILD_TOOLS --> CMAKE["cmake"]
        BUILD_TOOLS --> NINJA["ninja"]
        BUILD_TOOLS --> CCACHE["ccache"]
    end
    
    subgraph "ML Frameworks"
        ML_FRAMEWORKS --> TF["tensorflow"]
        ML_FRAMEWORKS --> KERAS["keras"]
        ML_FRAMEWORKS --> THEANO["theano"]
    end
    
    subgraph "Development Tools"
        DEV_TOOLS --> CLANG_FORMAT["clang-format"]
        DEV_TOOLS --> PRE_COMMIT["pre_commit"]
        DEV_TOOLS --> DOXYGEN["doxygen"]
    end
```

Sources: [environment.yml:1-38](), [environment-minimal-restrictive.yml:1-40]()

## Configure Script

The `configure` script is the primary entry point for setting up the build environment. It's a Python script that manages the Conda environment, configures build tools, and prepares the build system.

### Main Responsibilities

1. Checking for and activating Conda 
2. Creating/updating the Conda environment
3. Setting up pre-commit hooks
4. Configuring CMake build
5. Setting compiler options

```mermaid
sequenceDiagram
    participant User
    participant Configure as "configure script"
    participant Conda
    participant CMake
    
    User->>Configure: Run ./configure
    Configure->>Conda: Check for conda/mamba
    
    alt Conda not activated
        Configure->>Conda: Create/update environment
        Configure->>Conda: Activate environment
        Conda-->>Configure: Environment activated
    else Conda already activated
        Conda-->>Configure: Environment already active
    end
    
    Configure->>Configure: Set compiler options
    Configure->>CMake: Configure build
    CMake-->>Configure: Configuration complete
    
    Configure->>User: Display build instructions
```

Sources: [configure:26-93](), [configure:94-165](), [configure:166-224]()

### Command Line Options

The configure script accepts various command-line arguments to customize the build:

| Option | Description |
|--------|-------------|
| `--ci` | Enable CI mode |
| `--skip_conda_update` | Skip updating conda environment |
| `--skip_conda_env` | Skip conda environment creation |
| `--skip_precommit` | Skip precommit configuration |
| `--type` | Build type (Debug, Release, RelWithDebInfo) |
| `--target` | Target architecture (aarch64, x86_64) |
| `--build-prefix` | Build directory prefix |
| `--cc` | Path to C compiler |
| `--cxx` | Path to C++ compiler |
| `--cxx-std` | C++ standard to use |
| `--ld` | Path to linker |

Sources: [configure:226-286]()

## CMake Configuration

The CMake configuration is handled by the configure script, which sets up various CMake options based on command-line arguments.

### Key CMake Options

```mermaid
flowchart TD
    subgraph "CMake Configuration"
        CMAKE_BUILD_TYPE["CMAKE_BUILD_TYPE"]
        CMAKE_CXX_COMPILER["CMAKE_CXX_COMPILER"]
        CMAKE_C_COMPILER["CMAKE_C_COMPILER"]
        LLVM_TARGETS["LLVM_TARGETS_TO_BUILD"]
        FETCHCONTENT["FETCHCONTENT_BASE_DIR"]
    end
    
    subgraph "Configure Script Arguments"
        TYPE["--type"] --> CMAKE_BUILD_TYPE
        CXX["--cxx"] --> CMAKE_CXX_COMPILER
        CC["--cc"] --> CMAKE_C_COMPILER
        TARGET["--target"] --> LLVM_TARGETS
        TEMP_DIR["--temp-dir"] --> FETCHCONTENT
    end
```

The CMake configuration process:

1. Sets build type (Debug, Release, RelWithDebInfo)
2. Configures compiler settings 
3. Sets up LLVM targets
4. Configures dependencies using FetchContent

Sources: [configure:196-223]()

## Build Process

After configuration, the build process uses Ninja to build the project components.

### Build Steps

1. Activate the Conda environment
2. Navigate to the build directory
3. Run Ninja to build the main targets
4. Run additional Ninja targets for specific components

Example build commands:

```
# Building the core components
cd <build_dir>
ninja

# Building plaidbench
ninja plaidbench_py

# Running tests
ninja check-smoke
```

Sources: [configure:62-79]()

## Dependency Management

PlaidML manages dependencies through a combination of Conda packages and git submodules.

### External Dependencies

The primary external dependencies are managed through Conda and include:

- Build tools: CMake, Ninja, ccache
- ML frameworks: TensorFlow, Keras, Theano  
- Development tools: clang-format, pre-commit

### Git Submodules

PlaidML includes git submodules for certain dependencies, such as:

- MLIR-HLO: Located at `vendor/mlir-hlo`

Sources: [.gitmodules:1-4](), [environment.yml:1-38]()

## Build Tools and Utilities

The build system includes several tools and utilities for development and testing:

### PMLC Optimizer

The `pmlc-opt` tool is a modular optimizer driver for PMLC (PlaidML Compiler) that registers all dialects and passes, providing a unified interface for optimization and transformation.

```mermaid
flowchart LR
    subgraph "PMLC Optimizer"
        MAIN["main()"] --> REGISTER["Register Dialects & Passes"]
        REGISTER --> MLIROpt["MLIR Optimizer"]
    end
    
    subgraph "Components"
        MLIROpt --> DIALECTS["All MLIR & PMLC Dialects"]
        MLIROpt --> PASSES["All MLIR & PMLC Passes"]
    end
```

Sources: [pmlc/tools/pmlc-opt/pmlc-opt.cc:1-33]()

## Troubleshooting

The configure script includes error handling and helpful messages for common issues:

- Missing prerequisites or requirements
- Repository checkout issues
- Build configuration problems

For build failures, the script suggests:
1. Trying a minimal environment configuration
2. Ensuring all submodules are properly initialized

Sources: [configure:295-307]()

---

# Page: Configure Script

# Configure Script

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [configure](configure)
- [plaidml/bridge/openvino/ops/unsqueeze.cpp](plaidml/bridge/openvino/ops/unsqueeze.cpp)
- [plaidml/bridge/openvino/plaidml_builder.cpp](plaidml/bridge/openvino/plaidml_builder.cpp)
- [plaidml/bridge/openvino/plaidml_builder.hpp](plaidml/bridge/openvino/plaidml_builder.hpp)
- [plaidml/bridge/openvino/tests/functional/shared_tests_instances/single_layer_tests/scatter_ND_update.cpp](plaidml/bridge/openvino/tests/functional/shared_tests_instances/single_layer_tests/scatter_ND_update.cpp)
- [plaidml/bridge/openvino/tests/functional/shared_tests_instances/single_layer_tests/scatter_elements_update.cpp](plaidml/bridge/openvino/tests/functional/shared_tests_instances/single_layer_tests/scatter_elements_update.cpp)

</details>



The configure script is the primary entry point for setting up and configuring the PlaidML build environment. This document covers the purpose, functionality, and usage of the script, which serves as the foundation for building and developing with PlaidML.

For information about specific build systems like CMake or Bazel, see [CMake Configuration](#6.2) and [Bazel Configuration](#6.3) respectively.

## Purpose and Role

The configure script (`./configure`) automates the setup of a consistent development environment for PlaidML by:

1. Creating or updating a conda environment with required dependencies
2. Setting up Git pre-commit hooks for code quality
3. Configuring the build system (primarily CMake)
4. Providing guidance for building, testing, and benchmarking

The script acts as the bridge between the developer's environment and the various build tools used by PlaidML.

Sources: [configure:1-95]()

## Position in Build System

The configure script sits at the top of the PlaidML build infrastructure, coordinating between the conda environment, CMake, and Bazel:

```mermaid
flowchart TD
    subgraph "Developer Entry Point"
        CONFIG["./configure"]
    end

    subgraph "Environment Management"
        ENV_YML["environment.yml"]
        CONDA["Conda Environment"]
    end

    subgraph "Build Configuration"
        CMAKE["CMake"]
        BAZEL["Bazel"]
    end

    subgraph "Build Output"
        BUILD_DIR["Build Directory"]
        ARTIFACTS["Build Artifacts (.whl, etc)"]
    end

    CONFIG --> |"creates/updates"| CONDA
    ENV_YML --> |"defines dependencies"| CONDA
    CONFIG --> |"configures"| CMAKE
    CONFIG --> |"configures"| BAZEL
    CMAKE --> |"generates"| BUILD_DIR
    BAZEL --> |"generates"| BUILD_DIR
    BUILD_DIR --> |"produces"| ARTIFACTS
```

Sources: [configure:26-58](), [configure:166-266]()

## Configuration Workflow

The configure script follows a sequential workflow:

```mermaid
sequenceDiagram
    participant User
    participant Configure as "./configure script"
    participant Conda
    participant PreCommit as "pre-commit"
    participant CMake

    User->>Configure: Run with arguments
    Configure->>Conda: Check for conda/mamba
    alt Conda not found
        Configure-->>User: Error message and exit
    end
    
    alt Not in CI and conda not activated
        Configure->>Conda: Create/update environment
        Conda-->>Configure: Environment ready
        Configure->>Configure: Activate conda environment
    else Conda already activated
        Configure->>PreCommit: Install git hooks
        PreCommit-->>Configure: Hooks installed
    end
    
    Configure->>CMake: Configure build with settings
    CMake-->>Configure: Build configured
    Configure-->>User: Display build instructions
```

Sources: [configure:26-95](), [configure:94-166]()

## Key Components

### Conda Environment Management

The script manages a conda environment (`.cenv`) containing all dependencies needed to build and run PlaidML:

- Checks for conda or mamba installations
- Creates a new environment if needed
- Updates an existing environment
- Uses environment YAML files to specify dependencies

Sources: [configure:111-151]()

### Pre-commit Configuration

For development workflows, the script sets up git pre-commit hooks to ensure code quality:

- Installs pre-commit hooks from the environment
- Helps maintain code style consistency across contributors

Sources: [configure:152-165]()

### CMake Configuration

The script generates CMake configuration with:

- Appropriate compiler flags
- Build type settings (Debug, Release, RelWithDebInfo)
- Target architecture settings
- LLVM target configurations
- Compiler launcher settings (e.g., ccache)

Sources: [configure:166-223]()

## Command-Line Arguments

The configure script accepts numerous arguments to customize the build configuration:

| Argument | Description | Default |
|----------|-------------|---------|
| `--ci` | Enable CI mode | False |
| `--skip_conda_update` | Skip updating conda environment | False |
| `--skip_conda_env` | Skip conda environment creation | False |
| `--skip_precommit` | Skip pre-commit configuration | False |
| `--local_llvm` | Avoid fetching LLVM source | None |
| `--type` | Build type (Debug, Release, RelWithDebInfo) | Release |
| `--target` | Target architecture (aarch64, x86_64) | x86_64 |
| `--build-prefix` | Path prefix for build directory | . |
| `--temp-dir` | Temporary directory for cached assets | None |
| `--launcher` | Compiler launcher (e.g., ccache) | Auto-detected |
| `--env` | YAML environment file | Auto-detected |
| `--cc` | C compiler path/command | Environment $CC |
| `--cxx` | C++ compiler path/command | Environment $CXX |
| `--cxx-std` | C++ standard (e.g., 20) | None |
| `--ld` | Linker path/command | None |

Sources: [configure:226-286]()

## Usage Examples

### Basic Usage

To configure a default build:

```bash
./configure
```

### Custom Build Configuration

To configure a debug build for AArch64 with a specific C++ compiler:

```bash
./configure --type=Debug --target=aarch64 --cxx=/path/to/clang++
```

### Using a Minimal Environment

For systems with limited resources:

```bash
./configure --skip_precommit --env=environment-minimal-restrictive.yml
```

### After Configuration

The script provides detailed instructions for:

1. Activating the conda environment
2. Building PlaidML and plaidbench
3. Setting up a device for testing
4. Running unit tests
5. Running benchmarks

Sources: [configure:58-93]()

## Error Handling

The script includes error handling for common failure scenarios:

- Checks for conda/mamba availability
- Provides helpful suggestions when configuration fails
- Suggests minimizing dependencies when builds fail
- Reminds users to ensure Git submodules are initialized

Sources: [configure:294-309]()

## Compiler Configuration

The script handles compiler and linker configuration through:

- Supporting custom compiler paths via `--cc` and `--cxx` flags
- Handling compiler-specific flags (e.g., for clang++)
- Configuring C++ standard via `--cxx-std`
- Setting custom linkers via `--ld`

This allows developers to use their preferred compilers or specialized toolchains like LLVM.

Sources: [configure:166-194]()

---

# Page: CMake Configuration

# CMake Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [cmake/third_party/llvm-project.cmake](cmake/third_party/llvm-project.cmake)
- [configure](configure)
- [plaidml/bridge/openvino/ops/unsqueeze.cpp](plaidml/bridge/openvino/ops/unsqueeze.cpp)
- [plaidml/bridge/openvino/plaidml_builder.cpp](plaidml/bridge/openvino/plaidml_builder.cpp)
- [plaidml/bridge/openvino/plaidml_builder.hpp](plaidml/bridge/openvino/plaidml_builder.hpp)
- [plaidml/bridge/openvino/tests/functional/shared_tests_instances/single_layer_tests/scatter_ND_update.cpp](plaidml/bridge/openvino/tests/functional/shared_tests_instances/single_layer_tests/scatter_ND_update.cpp)
- [plaidml/bridge/openvino/tests/functional/shared_tests_instances/single_layer_tests/scatter_elements_update.cpp](plaidml/bridge/openvino/tests/functional/shared_tests_instances/single_layer_tests/scatter_elements_update.cpp)
- [pmlc/conversion/stdx_to_llvm/stdx_to_llvm.cc](pmlc/conversion/stdx_to_llvm/stdx_to_llvm.cc)
- [pmlc/conversion/stdx_to_llvm/tests/pack.mlir](pmlc/conversion/stdx_to_llvm/tests/pack.mlir)
- [pmlc/dialect/pxa/tests/normalize-memrefs.mlir](pmlc/dialect/pxa/tests/normalize-memrefs.mlir)
- [pmlc/dialect/stdx/ir/ops.cc](pmlc/dialect/stdx/ir/ops.cc)
- [pmlc/dialect/stdx/ir/ops.h](pmlc/dialect/stdx/ir/ops.h)
- [pmlc/dialect/stdx/ir/ops.td](pmlc/dialect/stdx/ir/ops.td)
- [pmlc/dialect/stdx/tests/roundtrip.mlir](pmlc/dialect/stdx/tests/roundtrip.mlir)

</details>



This page documents the CMake build system configuration used in PlaidML. It covers how CMake is integrated into the build process, key configuration options, and how third-party dependencies are managed. For information about the Bazel build configuration, see [Bazel Configuration](#6.3), and for details about the main configure script, see [Configure Script](#6.1).

## Overview of the Build System

PlaidML uses a hybrid build system with CMake as one of the primary build tools. The build process is orchestrated by a Python-based configure script that sets up the build environment, manages dependencies through Conda, and generates the appropriate CMake configuration.

```mermaid
flowchart TD
    subgraph "Build Entry Point"
        CONFIGURE["configure script"]
    end
    
    subgraph "Environment Setup"
        CONDA["Conda Environment"]
        ENV_YML["environment.yml"]
    end
    
    subgraph "Build Configuration"
        CMAKE["CMake Configuration"]
        NINJA["Ninja Generator"]
        FLAGS["Build Flags"]
    end
    
    subgraph "External Dependencies"
        LLVM["LLVM/MLIR"]
        MLIR_HLO["MLIR-HLO"]
        FETCH["FetchContent"]
    end
    
    CONFIGURE --> CONDA
    ENV_YML --> CONDA
    CONFIGURE --> CMAKE
    CMAKE --> NINJA
    CMAKE --> FLAGS
    CMAKE --> EXTERNAL
    EXTERNAL --> LLVM
    EXTERNAL --> MLIR_HLO
    LLVM --> FETCH
```

Sources: [configure:1-310]()

## CMake Configuration Process

The CMake configuration process in PlaidML is initiated by the `configure` script, which performs the following steps:

1. Verifies and sets up the Conda environment
2. Configures compiler options
3. Invokes CMake with appropriate flags
4. Sets up LLVM/MLIR dependencies

The main CMake configuration happens in the `configure_cmake` method of the `Configure` class, which generates the appropriate CMake command with all necessary options.

### Configuration Command

The core CMake command is constructed in the `configure_cmake` method:

```python
cmd = [
    "cmake",
    "-S.",
    f"-B{self.build_dir}",
    "-GNinja",
    "-Wno-dev",
    f"-DCMAKE_BUILD_TYPE={self.args.type}",
    "-DCMAKE_CXX_FLAGS=-D__STDC_FORMAT_MACROS",
    "-DCMAKE_BUILD_WITH_INSTALL_RPATH=ON",
    f"-DLLVM_TARGETS_TO_BUILD={targets}",
    f"-DLLVM_EXPERIMENTAL_TARGETS_TO_BUILD={targets}",
    "-DPML_OPENVINO_BRIDGE=OFF",
    "-DFETCHCONTENT_QUIET=OFF",
]
```

Sources: [configure:197-211]()

### Build Directory Structure

PlaidML builds are organized by target architecture and build type. The build directory is constructed as follows:

```
{build_prefix}/build-{target}/{type}
```

Where:
- `build_prefix`: User-specified build prefix or current directory
- `target`: Target architecture (e.g., `x86_64`, `aarch64`)
- `type`: Build type (e.g., `Release`, `Debug`, `RelWithDebInfo`)

Sources: [configure:42-44]()

## Key CMake Configuration Options

PlaidML's configure script exposes several command-line arguments that translate to CMake options:

| Argument | Description | CMake Impact |
|----------|-------------|-------------|
| `--type` | Build type (Debug, Release, RelWithDebInfo) | Sets `CMAKE_BUILD_TYPE` |
| `--target` | Target architecture (x86_64, aarch64) | Affects build directory and target-specific options |
| `--local_llvm` | Path to local LLVM source | Sets `LOCAL_LLVM_DIR` |
| `--launcher` | Compiler launcher (e.g., ccache) | Sets `CMAKE_CXX_COMPILER_LAUNCHER` and `CMAKE_C_COMPILER_LAUNCHER` |
| `--cc` | C compiler path | Sets `CMAKE_C_COMPILER` |
| `--cxx` | C++ compiler path | Sets `CMAKE_CXX_COMPILER` |
| `--cxx-std` | C++ standard (e.g., 20) | Sets `CMAKE_CXX_STANDARD` |
| `--ld` | Linker path/command | Sets `LLVM_USE_LINKER` |
| `--temp-dir` | Directory for cached assets | Sets `FETCHCONTENT_BASE_DIR` |

Sources: [configure:226-286](), [configure:196-222]()

## Compiler Configuration

PlaidML supports detailed compiler configuration through the `configure_compiler` method:

```mermaid
flowchart LR
    subgraph "Compiler Configuration"
        CC["C Compiler Settings"]
        CXX["C++ Compiler Settings"]
        FLAGS["Compiler Flags"]
        LINKER["Linker Options"]
    end
    
    subgraph "CMake Variables"
        CMAKE_C_COMPILER["CMAKE_C_COMPILER"]
        CMAKE_CXX_COMPILER["CMAKE_CXX_COMPILER"]
        CMAKE_CXX_FLAGS["CMAKE_CXX_FLAGS"]
        CMAKE_CXX_STANDARD["CMAKE_CXX_STANDARD"]
        LLVM_USE_LINKER["LLVM_USE_LINKER"]
        TOOLCHAIN["CMAKE_*_COMPILER_EXTERNAL_TOOLCHAIN"]
    end
    
    CC --> CMAKE_C_COMPILER
    CXX --> CMAKE_CXX_COMPILER
    FLAGS --> CMAKE_CXX_FLAGS
    CXX --> TOOLCHAIN
    LINKER --> LLVM_USE_LINKER
```

The compiler configuration includes support for:
- Setting C and C++ compiler paths
- Configuring compiler flags
- Setting the C++ standard
- Specifying external toolchains for Clang
- Configuring alternative linkers

Sources: [configure:166-194]()

## LLVM and MLIR Integration

LLVM and MLIR are core dependencies of PlaidML. Their configuration is managed in `cmake/third_party/llvm-project.cmake`.

### LLVM Configuration Options

The following key LLVM options are set:

| Option | Value | Purpose |
|--------|-------|---------|
| `BUILD_SHARED_LIBS` | OFF | Build static libraries |
| `LLVM_ENABLE_ASSERTIONS` | ON | Enable assertions for debugging |
| `LLVM_ENABLE_RTTI` | ON | Enable C++ Runtime Type Information |
| `LLVM_ENABLE_PROJECTS` | "mlir;openmp" | Build MLIR and OpenMP as part of LLVM |
| `LLVM_TARGETS_TO_BUILD` | "X86" | Target architectures for LLVM |
| `LIBOMP_ENABLE_SHARED` | OFF | Build OpenMP as static library |

Sources: [cmake/third_party/llvm-project.cmake:1-25]()

### LLVM Source Acquisition

LLVM and MLIR sources can be obtained in two ways:

1. **Local LLVM Source**: If `LOCAL_LLVM_DIR` is specified, PlaidML uses the local LLVM source
2. **Fetched LLVM Source**: Otherwise, LLVM is fetched from GitHub using CMake's FetchContent

```mermaid
flowchart TD
    subgraph "LLVM Source Configuration"
        CHECK_LOCAL["Check LOCAL_LLVM_DIR"]
        FETCH["FetchContent Download"]
        LOCAL["Use Local Source"]
        BUILD["Build LLVM/MLIR"]
    end
    
    CHECK_LOCAL -->|"Set"| LOCAL
    CHECK_LOCAL -->|"Not Set"| FETCH
    LOCAL --> BUILD
    FETCH --> BUILD
```

Sources: [cmake/third_party/llvm-project.cmake:30-53]()

### Include Path Configuration

After obtaining LLVM/MLIR sources, the build system sets up include paths:

```cmake
list(APPEND LLVM_INCLUDE_DIRS
  ${LLVM_SOURCE_DIR}/llvm/include
  ${LLVM_BINARY_DIR}/include
)

list(APPEND MLIR_INCLUDE_DIRS
  ${MLIR_SOURCE_DIR}/include
  ${LLVM_BINARY_DIR}/tools/mlir/include
  ${LLVM_EXTERNAL_MLIR_HLO_SOURCE_DIR}/include
  ${LLVM_BINARY_DIR}/tools/mlir_hlo/include
)
```

Sources: [cmake/third_party/llvm-project.cmake:57-67]()

## PlaidML Dialect Integration

PlaidML defines custom MLIR dialects that need to be integrated into the build. One example is the StdX dialect, which extends the standard MLIR dialect with additional operations.

### StdX Dialect

The StdX dialect provides extensions to the standard MLIR operations, including:
- Mathematical operations (acos, acosh, asin, etc.)
- Reshape operations
- Pack/Unpack operations for tuples
- Closure operations

```mermaid
flowchart TD
    subgraph "StdX Dialect"
        OPS["StdX Operations"]
        UNARY["Unary Functions"]
        RESHAPE["Reshape Op"]
        PACK["Pack/Unpack"]
        CLOSURE["Closure Op"]
    end
    
    subgraph "LLVM Conversion"
        STDX_TO_LLVM["StdX to LLVM Pass"]
        LIB_CALL["LibMCallLowering"]
        VIEW_CONV["View Conversion"]
    end
    
    OPS --> UNARY
    OPS --> RESHAPE
    OPS --> PACK
    OPS --> CLOSURE
    
    UNARY --> LIB_CALL
    RESHAPE --> VIEW_CONV
    PACK --> STDX_TO_LLVM
    CLOSURE --> STDX_TO_LLVM
```

Sources: [pmlc/dialect/stdx/ir/ops.td:1-178](), [pmlc/conversion/stdx_to_llvm/stdx_to_llvm.cc:1-327]()

## Common Build Workflows

### Basic Build Process

After running the configure script, you can build PlaidML as follows:

1. Activate the Conda environment:
   ```bash
   conda activate .cenv
   ```
   
2. Build PlaidML and plaidbench:
   ```bash
   cd build-x86_64/Release
   ninja && ninja plaidbench_py
   ```

3. Set up a device:
   ```bash
   ninja setup
   # Or non-interactive:
   export PLAIDML_DEVICE_IDS=llvm_cpu.0
   export PLAIDML_EXPERIMENTAL=1
   ```
   
4. Run tests:
   ```bash
   ninja check-smoke
   ```

5. Run benchmarks:
   ```bash
   export OMP_PROC_BIND=TRUE OMP_NUM_THREADS=8
   LD_PRELOAD=.cenv/lib/libtcmalloc.so PYTHONPATH=${PWD} python3 plaidbench/plaidbench.py -n128 keras resnet50
   ```

Sources: [configure:59-92]()

## Advanced Configuration Scenarios

### Cross-Compilation

PlaidML supports cross-compilation by configuring different target architectures:

```bash
./configure --target=aarch64 --type=Release
```

This creates a build configured for the AArch64 architecture.

### Using Local LLVM

To use a local LLVM build instead of fetching it:

```bash
./configure --local_llvm=/path/to/llvm-project
```

This sets `LOCAL_LLVM_DIR` and prevents downloading LLVM from GitHub.

Sources: [configure:245-247](), [cmake/third_party/llvm-project.cmake:30-36]()

### Compiler Optimization

For better compilation performance, you can use compiler launchers:

```bash
./configure --launcher=ccache
```

This sets `CMAKE_CXX_COMPILER_LAUNCHER` and `CMAKE_C_COMPILER_LAUNCHER` to the specified launcher.

Sources: [configure:267-271](), [configure:219-221]()

---

# Page: Bazel Configuration

# Bazel Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pmlc/tools/pmlc-opt/pmlc-opt.cc](pmlc/tools/pmlc-opt/pmlc-opt.cc)

</details>



This document provides detailed information about how Bazel is configured and used within the PlaidML project. It covers the Bazel build system organization, key configuration files, build targets, and common commands used for building the PlaidML codebase. For information about the CMake build configuration, see [CMake Configuration](#6.2).

## What is Bazel?

Bazel is Google's open-source build and test tool that is similar to Make, Maven, and Gradle. It uses a human-readable, high-level build language and supports projects in multiple languages with a focus on reproducible and fast builds through extensive caching and parallel execution.

In PlaidML, Bazel serves as one of the primary build systems alongside CMake, offering granular dependency management and efficient build processes for the compilation pipeline and backend targets.

Sources: 

## Bazel Project Structure

The PlaidML repository uses the standard Bazel project structure with some customizations for ML compiler infrastructure.

```mermaid
graph TD
    subgraph "Bazel Project Structure"
        WORKSPACE["WORKSPACE file
        (External dependencies)"]
        BUILDBAZEL["BUILD.bazel
        (Main project targets)"]
        
        subgraph "Source Directories"
            PMLC["pmlc/
            (PlaidML Compiler)"]
            PLAIDML["plaidml/
            (Core library)"]
            TOOLS["tools/
            (Development tools)"]
        end
        
        subgraph "Bazel Configuration Files"
            BZLFILES["*.bzl files
            (Custom build rules)"]
            BAZELRC[".bazelrc
            (Build options)"]
        end
    end
    
    WORKSPACE --> BUILDBAZEL
    WORKSPACE --> BZLFILES
    BUILDBAZEL --> PMLC
    BUILDBAZEL --> PLAIDML
    BUILDBAZEL --> TOOLS
    BAZELRC --> BUILDBAZEL
```

Sources:

## WORKSPACE Configuration

The WORKSPACE file is the entry point for Bazel configuration, defining external dependencies and build environments required by PlaidML. It includes configurations for:

- LLVM/MLIR dependencies
- TensorFlow and related ML framework dependencies
- External libraries like libxsmm
- C++ toolchain configuration
- Conda environment integration

### Key External Dependencies

PlaidML relies on several critical external dependencies that are defined in the WORKSPACE file:

| Dependency | Purpose | Configuration Method |
|------------|---------|---------------------|
| LLVM/MLIR | Core compiler infrastructure | http_archive |
| TensorFlow | ML framework integration | http_archive, custom repository rules |
| libxsmm | Optimized matrix operations for x86 | git_repository |
| pybind11 | Python bindings | http_archive |
| nlohmann_json | JSON parsing | http_archive |
| Boost | C++ utilities | http_archive, custom build rules |

Sources:

## BUILD Files Organization

The PlaidML codebase organizes its BUILD files hierarchically, with different directories containing their own BUILD.bazel files defining targets specific to that component.

```mermaid
graph TD
    subgraph "BUILD Files Organization"
        ROOT["Root BUILD.bazel
        (Main targets)"]
        
        subgraph "Compiler Components"
            PMLCDIALECTS["pmlc/dialect/*/BUILD.bazel
            (Dialect-specific targets)"]
            PMLCBACKENDS["pmlc/target/*/BUILD.bazel
            (Backend-specific targets)"]
            PMLCTOOLS["pmlc/tools/*/BUILD.bazel
            (Compiler tools)"]
        end
        
        subgraph "Core Library"
            PLAIDMLCORE["plaidml/core/BUILD.bazel
            (Core runtime)"]
            PLAIDMLBRIDGE["plaidml/bridge/*/BUILD.bazel
            (Framework bridges)"]
        end
        
        subgraph "Tests"
            UNITTESTS["*/test/BUILD.bazel
            (Unit tests)"]
            INTEGRATIONTESTS["tests/*/BUILD.bazel
            (Integration tests)"]
        end
    end
    
    ROOT --> PMLCDIALECTS
    ROOT --> PMLCBACKENDS
    ROOT --> PMLCTOOLS
    ROOT --> PLAIDMLCORE
    ROOT --> PLAIDMLBRIDGE
    ROOT --> UNITTESTS
    ROOT --> INTEGRATIONTESTS
```

Sources:

## Key Build Targets

PlaidML defines several important build targets in its Bazel configuration:

### Compiler Components

| Target | Purpose | Type |
|--------|---------|------|
| `//pmlc/tools/pmlc-opt:pmlc-opt` | MLIR optimizer driver for PlaidML | cc_binary |
| `//pmlc/tools/pmlc-translate:pmlc-translate` | MLIR translation tool | cc_binary |
| `//pmlc/target/x86:registration` | X86 backend registration | cc_library |
| `//pmlc/dialect/tile:tile` | Tile dialect implementation | cc_library |
| `//pmlc/dialect/pxa:pxa` | PXA dialect implementation | cc_library |

### Runtime Components

| Target | Purpose | Type |
|--------|---------|------|
| `//plaidml:plaidml` | Core PlaidML runtime | cc_library |
| `//plaidml/edsl:edsl` | Embedded DSL for defining operations | cc_library |
| `//plaidml/bridge/openvino:plaidml_plugin` | OpenVINO integration | cc_library |

### Python Bindings

| Target | Purpose | Type |
|--------|---------|------|
| `//plaidml/exec:_exec.so` | Python bindings for execution engine | py_extension |
| `//plaidml/edsl:_edsl.so` | Python bindings for EDSL | py_extension |

The `pmlc-opt` tool ([pmlc/tools/pmlc-opt/pmlc-opt.cc:1-33]()) serves as the MLIR optimizer driver for PlaidML, registering all dialects and passes used in the compilation pipeline.

Sources:

## Bazel Integration with Configure Script

PlaidML uses a configure script to set up the build environment, which then generates appropriate Bazel configuration files based on the detected system environment.

```mermaid
flowchart TD
    CONFIG["configure script"] --> DETECT["Detect system environment"]
    DETECT --> BAZELGENRC["Generate .bazelrc with options"]
    DETECT --> BAZELLOCAL["Generate bazel.local.rc"]
    
    BAZELGENRC --> INCLUDE["Include compiler paths"]
    BAZELGENRC --> CUDA["CUDA configuration"]
    BAZELGENRC --> BUILD["Build optimization flags"]
    
    BAZELLOCAL --> USER["User-specific settings"]
    
    INCLUDE --> BAZEL["bazel build command"]
    CUDA --> BAZEL
    BUILD --> BAZEL
    USER --> BAZEL
    
    BAZEL --> TARGETS["PlaidML targets"]
```

The configure script customizes the Bazel build based on:
- Available compilers and their versions
- CUDA support (when available)
- System libraries and their locations
- Optimization levels
- Target architectures

Sources:

## Bazel Build Process

The Bazel build process for PlaidML follows a consistent pattern, transforming high-level ML operations through various stages of the compiler pipeline.

```mermaid
flowchart LR
    subgraph "Source Code"
        SRCC["C++ Source Files"]
        SRCP["Python Source Files"]
        MLIR["MLIR Definition Files"]
        TD["TableGen Files"]
    end
    
    subgraph "Bazel Build Process"
        TABLEGEN["Run tablegen rules"]
        COMPILE["Compile C++"]
        LINK["Link libraries/binaries"]
        PYTEST["Build Python extensions"]
    end
    
    subgraph "Build Outputs"
        LIBS["Libraries (.so/.a)"]
        BINS["Binaries (pmlc-*)"]
        PYEXT["Python Extensions"]
    end
    
    SRCC --> COMPILE
    SRCP --> PYTEST
    MLIR --> COMPILE
    TD --> TABLEGEN
    
    TABLEGEN --> COMPILE
    COMPILE --> LINK
    LINK --> LIBS
    LINK --> BINS
    PYTEST --> PYEXT
```

Sources:

## Common Bazel Commands

Here are the most commonly used Bazel commands for working with PlaidML:

| Command | Purpose | Example |
|---------|---------|---------|
| `bazel build //...` | Build all targets | Build the entire project |
| `bazel build //pmlc/tools/pmlc-opt` | Build specific target | Build the optimizer tool |
| `bazel test //...` | Run all tests | Test the entire project |
| `bazel test //plaidml/...` | Run test subset | Test only the core library |
| `bazel run //pmlc/tools/pmlc-opt -- -help` | Run a binary | Run optimizer with help flag |
| `bazel query ...` | Query dependency info | Find dependencies |
| `bazel clean` | Clean build artifacts | Remove build artifacts |

Sources:

## Custom Bazel Rules

PlaidML implements several custom Bazel rules to handle specialized build processes:

### MLIR Rules

Custom rules for building MLIR dialects and related components:

- `plaidml_cc_dialect` - Build an MLIR dialect library
- `plaidml_cc_tablegen` - Generate C++ from TableGen files
- `plaidml_mlir_translate` - Generate code from MLIR files

### Framework Bridge Rules

Rules for integrating with ML frameworks:

- `plaidml_tensorflow_op` - Build TensorFlow custom ops
- `plaidml_openvino_plugin` - Build OpenVINO plugins

Sources:

## Bazel and CI Integration

The Continuous Integration system for PlaidML uses Bazel for building and testing the codebase, ensuring consistent builds across different environments.

```mermaid
flowchart TD
    CI["CI System"] --> CHECKOUT["Checkout code"]
    CHECKOUT --> SETUP["Setup build environment"]
    SETUP --> CONFIG["Run configure script"]
    CONFIG --> BUILD["bazel build //..."]
    BUILD --> TEST["bazel test //..."]
    TEST --> BENCH["Run benchmarks"]
    
    subgraph "CI Artifacts"
        REPORTS["Test reports"]
        BINARIES["Built binaries"]
        COVERAGE["Coverage reports"]
    end
    
    TEST --> REPORTS
    BUILD --> BINARIES
    TEST --> COVERAGE
```

The CI system validates builds across:
- Different platforms (Linux, macOS)
- Different compilers (GCC, Clang)
- Different build configurations (Debug, Release)
- Different backend targets (X86, CUDA when available)

For more details about the CI system, see [CI System](#7.2).

Sources:

## Advanced Configuration

### Conditional Build Options

Bazel configuration in PlaidML includes conditionals for different platforms and capabilities:

| Configuration | Purpose | Implementation |
|---------------|---------|----------------|
| CPU Features | Enable architecture-specific optimizations | `--copt="-march=..."` |
| CUDA | Enable/disable CUDA support | Custom build flag |
| Debug symbols | Control debug info | `--copt="-g"` |
| Optimization | Control optimization level | `--compilation_mode=opt` |
| Sanitizers | Enable code analysis tools | `--config=asan`, `--config=ubsan` |

### Memory Management

Bazel memory usage can be configured for large builds:

- `--local_ram_resources=HOST_RAM*.8` - Limit RAM usage
- `--local_cpu_resources=HOST_CPUS` - Control parallelism
- `--experimental_objc_include_scanning_includes_dependencies` - Optimize dependency scanning

These settings can be placed in the `.bazelrc` file or passed as command-line arguments.

Sources:

## Troubleshooting Bazel Builds

Common issues and solutions when building PlaidML with Bazel:

| Issue | Potential Solution |
|-------|-------------------|
| Dependency version conflicts | Use `bazel clean --expunge` and rebuild |
| Out of memory errors | Reduce parallelism with `--local_ram_resources` |
| Slow builds | Enable caching with `--disk_cache` |
| Compiler errors | Check compiler version compatibility |
| Missing libraries | Ensure all dependencies are installed via configure |

Sources:

## Conclusion

The Bazel build system provides a robust and flexible way to build the PlaidML compiler infrastructure. It manages the complex dependencies between different compiler components, dialects, and backends while enabling efficient builds through caching and parallelism.

For setting up the development environment, including Bazel configuration, see [Environment Setup](#7.1).

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/git-clang-format.py](cmake/git-clang-format.py)
- [docs/docs.py](docs/docs.py)
- [environment-minimal-restrictive.yml](environment-minimal-restrictive.yml)
- [environment.yml](environment.yml)
- [plaidbench/plaidbench.py](plaidbench/plaidbench.py)
- [plaidbench/plaidbench/gen-cifar.py](plaidbench/plaidbench/gen-cifar.py)
- [plaidbench/plaidbench/gen-imdb.py](plaidbench/plaidbench/gen-imdb.py)

</details>



This guide provides essential information for developers working with the PlaidML codebase. It covers environment setup, development workflows, testing processes, and documentation. For information about the specific architecture of PlaidML components, please see [Architecture](#2).

## Development Environment Setup

Setting up a proper development environment is the first step in contributing to PlaidML. The project uses Conda to manage dependencies and provides configuration scripts to simplify the setup process.

### Conda Environment

PlaidML development requires Python 3.7 with specific library versions. The project provides Conda environment files to ensure consistent development environments.

```mermaid
flowchart TD
    A["environment.yml"] --> B["Conda Environment"]
    C["environment-minimal-restrictive.yml"] --> B
    B --> D["Development Tools"]
    B --> E["Build Tools"]
    B --> F["Testing Tools"]
    
    D --> D1["Python 3.7"]
    D --> D2["Clang-format"]
    D --> D3["Pre-commit hooks"]
    
    E --> E1["CMake"]
    E --> E2["Ninja"]
    
    F --> F1["TensorFlow 1.14/1.15"]
    F --> F2["Keras 2.2.4"]
```

To set up the development environment:

1. Install Miniconda or Anaconda if you don't have it already
2. Clone the PlaidML repository:
   ```bash
   git clone https://github.com/plaidml/plaidml.git
   cd plaidml
   ```
3. Create and activate the Conda environment:
   ```bash
   conda env create -f environment.yml
   conda activate plaidml
   ```

Sources: [environment.yml:1-38](), [environment-minimal-restrictive.yml:1-40]()

### Key Dependencies

PlaidML requires several key dependencies for development:

| Category | Dependencies |
|----------|-------------|
| Build Tools | CMake, Ninja, Clang |
| Machine Learning | TensorFlow 1.14.0, Keras 2.2.4, Numpy 1.21.6 |
| Documentation | Doxygen, Sphinx, Breathe |
| Code Quality | clang-format, pre_commit, yapf, cpplint |

Sources: [environment.yml:1-38]()

## Development Workflow

### Code Formatting

PlaidML uses `clang-format` to maintain consistent code formatting across the codebase. The project includes a Git integration script to help with formatting during development.

```mermaid
flowchart LR
    A["Local Changes"] --> B["git-clang-format"]
    B --> C["Formatting Applied"]
    B --> D["Format Check Only"]
    
    C --> E["Commit Changes"]
    D --> F["CI Validation"]
```

To format your code before committing:

1. Make changes to your code
2. Run `git clang-format` to format changed files
3. For CI-compatible checking, use `git clang-format --ci`

Sources: [cmake/git-clang-format.py:1-603]()

### Documentation Development

The PlaidML codebase includes scripts to help with documentation development. The documentation uses Doxygen for code documentation and Sphinx for building the final documentation website.

```mermaid
flowchart TD
    A["Source Code"] --> B["Doxygen"]
    B --> C["XML Documentation"]
    C --> D["Sphinx"]
    E["RST Files"] --> D
    D --> F["HTML Documentation"]
    
    G["docs.py Script"] --> H["Live Reload Server"]
    H --> F
```

To work on documentation:

1. Make changes to documentation files
2. Run `./docs/docs.py` to start a live-reload server
3. View changes at http://localhost:5500

Sources: [docs/docs.py:1-31]()

## Testing

### Running Tests

PlaidML uses a comprehensive testing framework to ensure code quality. Tests can be run through the build system.

### Benchmarking with PlaidBench

PlaidBench is PlaidML's benchmarking tool designed to measure the performance of different machine learning models.

```mermaid
flowchart TD
    A["plaidbench.py"] --> B["CLI Interface"]
    B --> C["Model Selection"]
    C --> D1["Image Models"]
    C --> D2["Text Models"]
    
    D1 --> E1["CIFAR Dataset"]
    D2 --> E2["IMDB Dataset"]
    
    E1 --> F["Performance Measurement"]
    E2 --> F
```

The benchmarking system includes scripts to generate test datasets:

- `gen-cifar.py`: Generates image datasets for CNN models
- `gen-imdb.py`: Generates text datasets for NLP models

Sources: [plaidbench/plaidbench.py:1-21](), [plaidbench/plaidbench/gen-cifar.py:1-27](), [plaidbench/plaidbench/gen-imdb.py:1-32]()

## Continuous Integration

PlaidML uses a CI system to automatically validate changes to the codebase. The CI pipeline performs several checks on each pull request:

```mermaid
flowchart TD
    A["Pull Request"] --> B["CI Pipeline"]
    
    B --> C1["Code Formatting Check"]
    B --> C2["Build Verification"]
    B --> C3["Unit Tests"]
    B --> C4["Integration Tests"]
    
    C1 --> D["git-clang-format --ci"]
    C2 --> E["Build with CMake/Bazel"]
    C3 --> F["Test Suite"]
    C4 --> G["Benchmarks"]
    
    D --> Z["PR Approval"]
    E --> Z
    F --> Z
    G --> Z
```

Key CI checks include:

1. **Code formatting**: Verifies code follows the project style guide
2. **Build verification**: Ensures code builds correctly
3. **Unit tests**: Runs the test suite
4. **Integration tests**: Validates system components work together

Sources: [cmake/git-clang-format.py:132-136]()

## Build System

PlaidML uses a dual build system approach with both CMake and Bazel supported. The primary entry point is a configuration script that sets up the build environment.

```mermaid
flowchart TD
    A["Source Code"] --> B["Configure Script"]
    
    B --> C1["CMake Build"]
    B --> C2["Bazel Build"]
    
    C1 --> D1["Make/Ninja"]
    C2 --> D2["Bazel Command"]
    
    D1 --> E["Built Artifacts"]
    D2 --> E
    
    E --> F1["Libraries"]
    E --> F2["Executables"]
    E --> F3["Tests"]
```

### Building with CMake

The CMake build system offers a traditional approach to building the project. This is recommended for development work.

### Building with Bazel

Bazel provides a more reproducible build experience and is used in the CI system. It's recommended for production builds.

## Project Structure

The PlaidML project is organized into several key components:

```mermaid
flowchart TD
    A["PlaidML Repository"] --> B1["Core Libraries"]
    A --> B2["MLIR Dialects"]
    A --> B3["Backend Implementations"]
    A --> B4["Tools and Utilities"]
    A --> B5["Tests"]
    
    B1 --> C1["EDSL"]
    B1 --> C2["Runtime"]
    
    B2 --> D1["Tile Dialect"]
    B2 --> D2["PXA Dialect"]
    B2 --> D3["StdX Dialect"]
    
    B3 --> E1["X86 Backend"]
    B3 --> E2["Other Backends"]
    
    B4 --> F1["plaidbench"]
    B4 --> F2["Documentation"]
```

Understanding this organization helps developers navigate the codebase and locate relevant components for their work.

Sources: [environment.yml:1-38](), [docs/docs.py:1-31](), [plaidbench/plaidbench.py:1-21]()

## Debugging and Profiling

PlaidML includes several tools to help with debugging and profiling:

1. **gperftools**: Included in the development environment for profiling
2. **Benchmarking**: Tools to measure performance across different models and backends
3. **Logging**: Comprehensive logging system to capture runtime information

Sources: [environment.yml:12]()

## Contributing Guidelines

When contributing to PlaidML, please follow these guidelines:

1. Ensure code is properly formatted using `git clang-format`
2. Add tests for new functionality
3. Update documentation for API changes
4. Run the test suite locally before submitting a pull request
5. Follow the project's code style and conventions

This workflow ensures that contributions maintain the project's quality standards and can be efficiently reviewed.

---

# Page: Environment Setup

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [configure](configure)
- [environment-minimal-restrictive.yml](environment-minimal-restrictive.yml)
- [environment.yml](environment.yml)
- [plaidml/bridge/openvino/ops/unsqueeze.cpp](plaidml/bridge/openvino/ops/unsqueeze.cpp)
- [plaidml/bridge/openvino/plaidml_builder.cpp](plaidml/bridge/openvino/plaidml_builder.cpp)
- [plaidml/bridge/openvino/plaidml_builder.hpp](plaidml/bridge/openvino/plaidml_builder.hpp)
- [plaidml/bridge/openvino/tests/functional/shared_tests_instances/single_layer_tests/scatter_ND_update.cpp](plaidml/bridge/openvino/tests/functional/shared_tests_instances/single_layer_tests/scatter_ND_update.cpp)
- [plaidml/bridge/openvino/tests/functional/shared_tests_instances/single_layer_tests/scatter_elements_update.cpp](plaidml/bridge/openvino/tests/functional/shared_tests_instances/single_layer_tests/scatter_elements_update.cpp)

</details>



This guide provides instructions for setting up a development environment for PlaidML. It covers the process of configuring the necessary tools, dependencies, and build environment required to develop, build, and test PlaidML code. For information about the build system itself, see [Build System](#6).

## Prerequisites

Before setting up your development environment, you need to have the following installed:

- Python 3.7
- conda or mamba package manager

If conda is not installed, you can follow the instructions at the [Conda installation guide](https://docs.conda.io/projects/conda/en/latest/user-guide/install).

## Environment Setup Process Overview

The setup process involves creating a conda environment, installing dependencies, configuring the build system, and preparing the development toolchain.

```mermaid
flowchart TD
    A["Prerequisites Check"] --> B["Conda Environment Creation"]
    B --> C["Tool Configuration"]
    C --> D["Build Configuration"]
    D --> E["Development Ready"]
    
    subgraph "Environment Setup Flow"
        A
        B
        C
        D
        E
    end
    
    B -- "Uses" --> F["environment.yml"]
    C -- "Uses" --> G["pre-commit hooks"]
    D -- "Uses" --> H["configure script"]
    
    H -- "Configures" --> I["CMake/Bazel"]
    I -- "Generates" --> J["Build Files"]
```

Sources: [configure:1-310](), [environment.yml:1-38]()

## Conda Environment Setup

PlaidML uses conda environments to manage dependencies and ensure consistent development environments across different systems.

### Environment Configuration Files

PlaidML provides several environment files:

- `environment.yml` - Standard development environment
- `environment-minimal-restrictive.yml` - Minimal environment with stricter version constraints

The standard environment includes dependencies such as:

| Category | Dependencies |
|----------|--------------|
| Build Tools | cmake, ninja, ccache |
| Languages | python 3.7, cython |
| ML Frameworks | tensorflow 1.14.0, keras 2.2.4, theano 1.0.5 |
| Testing | pre_commit, yapf |
| Documentation | doxygen, sphinx-related packages |
| Performance | gperftools |

Sources: [environment.yml:1-38](), [environment-minimal-restrictive.yml:1-40]()

## Using the Configure Script

The `configure` script is the primary entry point for setting up the PlaidML development environment. It:

1. Checks for conda/mamba installation
2. Creates or updates the conda environment
3. Sets up pre-commit hooks
4. Configures the build system (CMake)

```mermaid
flowchart TD
    A["./configure script"] --> B{"Conda installed?"}
    
    B -- "No" --> C["Error: Install conda"]
    B -- "Yes" --> D{"Already in conda env?"}
    
    D -- "Yes" --> E["Skip env creation"]
    D -- "No" --> F["Create/update conda env"]
    
    F --> G["Activate conda environment"]
    E --> H["Configure pre-commit"]
    G --> H
    
    H --> I["Configure CMake"]
    I --> J["Output build instructions"]
    
    subgraph "Configure Script Flow"
        A
        B
        C
        D
        E
        F
        G
        H
        I
        J
    end
```

Sources: [configure:25-93]()

### Command-Line Options

The configure script accepts several command-line options to customize the build:

| Option | Description |
|--------|-------------|
| `--ci` | Enable CI mode |
| `--skip_conda_update` | Skip updating the conda environment |
| `--skip_conda_env` | Skip creating the conda environment |
| `--skip_precommit` | Skip pre-commit hook setup |
| `--type` | Build type (Debug, Release, RelWithDebInfo) |
| `--target` | Target architecture (aarch64, x86_64) |
| `--build-prefix` | Prefix for build directory |
| `--cc` | Path to C compiler |
| `--cxx` | Path to C++ compiler |
| `--env` | Custom environment file |

Sources: [configure:226-286]()

### Basic Usage

To set up a standard development environment:

```bash
./configure
```

For a minimal environment with fewer dependencies:

```bash
./configure --skip_precommit --env=environment-minimal-restrictive.yml
```

Sources: [configure:298-307]()

## Environment Components

After running the configure script, your development environment will include:

```mermaid
graph TD
    subgraph "PlaidML Development Environment"
        A["Conda Environment (.cenv)"]
        B["Build Directory"]
        C["Pre-commit Hooks"]
        D["CMake Configuration"]
    end
    
    A --> E["Python Packages"]
    A --> F["Compilers & Build Tools"]
    
    B --> G["Binaries"]
    B --> H["Python Wheels"]
    
    C --> I["Code Formatting"]
    C --> J["Linting"]
    
    D --> K["Build Settings"]
    D --> L["Dependency Configuration"]
    
    E --"Includes"--> M["TensorFlow"]
    E --"Includes"--> N["Keras"]
    F --"Includes"--> O["CMake/Ninja"]
    F --"Includes"--> P["Compilers (gcc/clang)"]
```

Sources: [configure:42-58](), [environment.yml:1-38]()

## Post-Configuration Steps

After running the configure script, you'll need to:

1. Activate the conda environment (if not already active):
   ```bash
   conda activate /path/to/.cenv
   ```

2. Build PlaidML and Plaidbench:
   ```bash
   cd /path/to/build
   ninja && ninja plaidbench_py
   ```

3. Set up a device:
   ```bash
   ninja -C /path/to/build setup
   ```
   
   Or non-interactively:
   ```bash
   export PLAIDML_DEVICE_IDS=llvm_cpu.0
   export PLAIDML_EXPERIMENTAL=1
   ```

4. Run unit tests:
   ```bash
   cd /path/to/build
   ninja check-smoke
   ```

5. Benchmark models:
   ```bash
   cd /path/to/build
   export OMP_PROC_BIND=TRUE OMP_NUM_THREADS=8
   LD_PRELOAD=/path/to/.cenv/lib/libtcmalloc.so \
       PYTHONPATH=${PWD} \
       python3 plaidbench/plaidbench.py -n128 keras resnet50
   ```

Sources: [configure:58-92]()

## Troubleshooting

If configuration fails, try:

1. Using a minimal environment:
   ```bash
   ./configure --skip_precommit --launcher="" --env=environment-minimal-restrictive.yml
   ```

2. Ensure your repository is fully checked out:
   ```bash
   git submodule update --init --recursive
   ```

Common issues include incompatible package versions or missing submodules.

Sources: [configure:298-307](), [.gitmodules:1-4]()

## Environment Variables

Several environment variables affect PlaidML development:

| Variable | Purpose |
|----------|---------|
| `PLAIDML_DEVICE_IDS` | Specifies which devices to use (e.g., llvm_cpu.0) |
| `PLAIDML_EXPERIMENTAL` | Enables experimental features when set to 1 |
| `OMP_NUM_THREADS` | Controls OpenMP threading for performance |
| `OMP_PROC_BIND` | Controls thread affinity for performance |
| `PYTHONPATH` | Should include the build directory for testing |

Sources: [configure:72-86]()

---

# Page: CI System

# CI System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/git-clang-format.py](cmake/git-clang-format.py)
- [docs/docs.py](docs/docs.py)
- [plaidbench/plaidbench.py](plaidbench/plaidbench.py)
- [plaidbench/plaidbench/gen-cifar.py](plaidbench/plaidbench/gen-cifar.py)
- [plaidbench/plaidbench/gen-imdb.py](plaidbench/plaidbench/gen-imdb.py)

</details>



This page documents the Continuous Integration (CI) system used in the PlaidML project. It covers the CI workflow, components, and tools used to ensure code quality and stability. For information about setting up a development environment, see [Environment Setup](#7.1), and for guidance on adding tests, see [Testing](#7.3).

## Overview

The PlaidML CI system automates code quality checks, testing, benchmarking, and validation on every code change. It helps ensure that contributions maintain code quality standards and don't introduce regressions.

```mermaid
flowchart TB
    subgraph "Developer Workflow"
        DEV["Developer"] --> |"1. Submit PR"| GIT["GitHub Repository"]
        GIT --> |"2. Trigger"| CI["CI System"]
        CI --> |"3. Results"| GIT
        GIT --> |"4. Feedback"| DEV
    end

    subgraph "CI System Components"
        CI --> FMT["Code Formatting Checks"]
        CI --> TEST["Unit/Integration Tests"]
        CI --> BENCH["Performance Benchmarks"]
        CI --> DOC["Documentation Validation"]
    end
```

Sources: [cmake/git-clang-format.py](), [plaidbench/plaidbench.py]()

## CI System Components

### Code Formatting Checks

PlaidML uses clang-format to enforce consistent code style. The CI system runs a modified version of git-clang-format that checks whether all code adheres to the project's style guidelines.

```mermaid
flowchart LR
    PR["Pull Request"] --> FMT["git-clang-format"]
    FMT --> CHECK{"Format Check"}
    CHECK --> |"Pass"| PASS["Continue CI"]
    CHECK --> |"Fail"| FAIL["CI Failure"]
    
    subgraph "git-clang-format Flow"
        OLD["Old Tree"] --> DIFF["Compute Diff"]
        DIFF --> FILTER["Filter by Extension"]
        FILTER --> RUN["Run clang-format"]
        RUN --> NEW["New Tree"]
        NEW --> COMPARE{"Compare Trees"}
        COMPARE --> |"Same"| OK["Format OK"]
        COMPARE --> |"Different"| ERR["Format Error"]
    end
```

The CI mode is implemented in the git-clang-format tool, which raises a `ValueError` when style changes are required, causing the CI check to fail:

```python
elif opts.ci:
    raise ValueError("style changes required")
```

Sources: [cmake/git-clang-format.py:133-136](), [cmake/git-clang-format.py:185-186]()

### Testing

The CI system runs the PlaidML test suite to verify that changes don't break existing functionality. Tests cover various components including core libraries, compiler passes, and backend implementations.

### Benchmarking with Plaidbench

Plaidbench is used to measure the performance of PlaidML implementations against standard deep learning models. This helps detect performance regressions in the codebase.

```mermaid
flowchart TD
    CI["CI System"] --> BENCH["plaidbench"]
    
    subgraph "Plaidbench Pipeline"
        BENCH --> LOAD["Load Model"]
        LOAD --> PREP["Prepare Data"]
        PREP --> WARMUP["Warmup Runs"]
        WARMUP --> RUN["Benchmark Runs"]
        RUN --> METRICS["Collect Metrics"]
        METRICS --> REPORT["Generate Report"]
    end
    
    subgraph "Test Data Generation"
        GEN_CIFAR["gen-cifar.py"]
        GEN_IMDB["gen-imdb.py"]
    end
    
    GEN_CIFAR --> PREP
    GEN_IMDB --> PREP
```

Plaidbench uses test data generators to create standardized inputs for benchmarking neural network models.

Sources: [plaidbench/plaidbench.py](), [plaidbench/plaidbench/gen-cifar.py](), [plaidbench/plaidbench/gen-imdb.py]()

### Documentation Validation

The CI system also verifies that documentation builds correctly, ensuring that API references and guides remain up-to-date with code changes.

```mermaid
flowchart LR
    CI["CI System"] --> DOC["Documentation Build"]
    
    subgraph "Documentation Pipeline"
        DOC --> DOXYGEN["Doxygen"]
        DOXYGEN --> FIX["Fix Doxygen XML"]
        FIX --> SPHINX["Sphinx"]
        SPHINX --> HTML["HTML Output"]
    end
```

Sources: [docs/docs.py]()

## CI Workflow Integration with Code Entities

The following diagram illustrates how the CI system interacts with specific code entities in the PlaidML repository:

```mermaid
flowchart TD
    subgraph "CI Process"
        PR["Pull Request"] --> FETCH["Fetch Code"]
        FETCH --> ENV["Set Up Environment"]
        ENV --> BUILD["Build PlaidML"]
        BUILD --> CHECKS["Run CI Checks"]
    end
    
    subgraph "CI Checks"
        CHECKS --> GCF["git_clang_format.py"]
        CHECKS --> TESTS["Test Suite"]
        CHECKS --> PB["plaidbench.py"]
        CHECKS --> DOCS["docs.py"]
    end
    
    subgraph "Code Entities"
        GCF --> |"validates"| SRC["Source Files (.cpp, .h)"]
        TESTS --> |"verifies"| LIB["PlaidML Libraries"]
        TESTS --> |"verifies"| COMPILER["PMLC Compiler"]
        TESTS --> |"verifies"| DIALECTS["MLIR Dialects"]
        PB --> |"benchmarks"| BACKENDS["Backend Implementations"]
        DOCS --> |"documents"| API["Public API"]
    end
```

Sources: [cmake/git-clang-format.py](), [plaidbench/plaidbench.py](), [docs/docs.py]()

## Handling CI Failures

When the CI system reports failures, developers should:

1. **Code Formatting Issues**: Run git-clang-format locally to fix formatting:
   ```
   python cmake/git-clang-format.py
   ```

2. **Test Failures**: Run the specific failing tests locally to debug the issue.

3. **Benchmark Regressions**: Use plaidbench locally to verify and address performance issues:
   ```
   python plaidbench/plaidbench.py
   ```

4. **Documentation Issues**: Build documentation locally using:
   ```
   python docs/docs.py
   ```

## CI System Components and Files

| Component | Primary Files | Purpose |
|-----------|---------------|---------|
| Code Formatting | [cmake/git-clang-format.py]() | Enforces consistent code style |
| Benchmarking | [plaidbench/plaidbench.py]() | Measures performance against baselines |
| Documentation | [docs/docs.py]() | Validates documentation builds |
| Test Data Generators | [plaidbench/plaidbench/gen-cifar.py](), [plaidbench/plaidbench/gen-imdb.py]() | Creates test data for benchmarks |

Sources: [cmake/git-clang-format.py](), [plaidbench/plaidbench.py](), [docs/docs.py](), [plaidbench/plaidbench/gen-cifar.py](), [plaidbench/plaidbench/gen-imdb.py]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/git-clang-format.py](cmake/git-clang-format.py)
- [docs/docs.py](docs/docs.py)
- [plaidbench/plaidbench.py](plaidbench/plaidbench.py)
- [plaidbench/plaidbench/gen-cifar.py](plaidbench/plaidbench/gen-cifar.py)
- [plaidbench/plaidbench/gen-imdb.py](plaidbench/plaidbench/gen-imdb.py)
- [plaidml/op/lib/ops.cc](plaidml/op/lib/ops.cc)
- [plaidml/op/op.h](plaidml/op/op.h)
- [plaidml/op/op_test.cc](plaidml/op/op_test.cc)
- [plaidml/testenv.h](plaidml/testenv.h)

</details>



## Purpose and Scope
This document describes the testing infrastructure and methodologies used in the PlaidML codebase. It covers unit tests, benchmarking tools, and code quality verification procedures. The testing system is built on Google Test for C++ code testing, with custom utilities specifically designed for testing PlaidML operations and functionality.

## Test Framework

The core of PlaidML's testing infrastructure is built around the `TestFixture` class that extends Google Test and provides specialized utilities for testing PlaidML operations.

### TestFixture Class

The `TestFixture` class in `plaidml/testenv.h` serves as the foundation for most PlaidML tests:

```cpp
class TestFixture : public ::testing::Test {
 protected:
  void checkExact(Program program, const TensorBuffers& inputs, const TensorBuffers& expected);
  void checkClose(Program program, const TensorBuffers& inputs, const TensorBuffers& expected, double tolerance = 1e-5);
  Program makeProgram(const std::string& name, const std::vector<edsl::Tensor>& inputs,
                     const std::vector<edsl::Tensor>& outputs);
  void writeForFileCheck(const Program& program);
  void runProgram(Program program);
};
```

Key methods:
- `checkExact`: Verifies that a program produces exactly the expected outputs
- `checkClose`: Verifies that a program produces outputs close to expected values (within tolerance)
- `makeProgram`: Creates a PlaidML program with specified inputs and outputs
- `writeForFileCheck`: Exports program information for LLVM's FileCheck tool
- `runProgram`: Executes a program and verifies successful completion

Sources: [plaidml/testenv.h:32-44]()

### MultiBuffer System

PlaidML supports various data types in its tensors. The testing framework includes a variant-based buffer system to facilitate testing with these different types:

```cpp
using MultiBuffer = std::variant<   //
    std::vector<half_float::half>,  //
    std::vector<float>,             //
    std::vector<double>,            //
    std::vector<int8_t>,            //
    std::vector<int16_t>,           //
    std::vector<int32_t>,           //
    std::vector<int64_t>,           //
    std::vector<uint8_t>,           //
    std::vector<uint16_t>,          //
    std::vector<uint32_t>,          //
    std::vector<uint64_t>>;

using TensorBuffers = std::vector<MultiBuffer>;
```

This design allows tests to handle tensors of any supported data type using the same testing infrastructure.

Sources: [plaidml/testenv.h:17-30]()

## PlaidML Testing Architecture

Below is a diagram showing the key components of the PlaidML testing infrastructure:

```mermaid
graph TD
    subgraph "Test Framework"
        GT["Google Test (::testing::Test)"] --> TF["TestFixture"]
        TF --> MB["MultiBuffer Type System"]
        TF --> Methods["Test Helper Methods"]
        Methods --> CE["checkExact()"]
        Methods --> CC["checkClose()"]
        Methods --> MP["makeProgram()"]
        Methods --> RP["runProgram()"]
        Methods --> WF["writeForFileCheck()"]
    end
    
    subgraph "Test Types"
        UT["Unit Tests"] --> OT["OpTest"]
        OT --> CT["ConvolutionTest"]
        OT --> PT["PoolTest"] 
        OT --> AT["ActivationTest"]
    end
    
    subgraph "Performance Testing"
        BM["Benchmarking"] --> PB["plaidbench"]
        PB --> TDG["Test Data Generation"]
        TDG --> CG["gen-cifar.py"]
        TDG --> IG["gen-imdb.py"]
    end
    
    subgraph "Code Quality"
        CQ["Code Quality"] --> GCF["git-clang-format"]
        CQ --> CI["CI Checks"]
    end
    
    TF --> UT
```

Sources: [plaidml/testenv.h:32-44](), [plaidml/op/op_test.cc:19-26]()

## Unit Tests

PlaidML includes extensive unit tests for its operations, primarily in `plaidml/op/op_test.cc`. These tests verify that each operation produces correct results.

### Basic Operation Test Pattern

The simplest operation tests verify that an operation can be compiled and executed:

```cpp
TEST_F(OpTest, Abs) {
  auto I = Placeholder(DType::FLOAT32, {1, 224, 224, 3}, "I");
  auto program = makeProgram("abs", {I}, {op::abs(I)});
  runProgram(program);
}
```

This pattern creates a placeholder tensor, applies the operation, and verifies that the resulting program can be executed without errors.

Sources: [plaidml/op/op_test.cc:21-25]()

### Output Verification Tests

More thorough tests verify that operations produce the expected outputs:

```cpp
TEST_F(OpTest, BroadcastScalar) {
  auto A = Placeholder(DType::FLOAT32, {});
  std::vector<int64_t> rshape = {3, 4};
  std::vector<int64_t> bdims = {};
  auto C = op::broadcast(A, rshape, bdims);
  auto program = makeProgram("broadcast_scalar", {A}, {C});

  std::vector<float> A_input = {3};
  std::vector<float> C_output = {3, 3, 3, 3,  //
                                 3, 3, 3, 3,  //
                                 3, 3, 3, 3};
  checkExact(program, {A_input}, {C_output});
}
```

These tests use `checkExact` or `checkClose` to verify that operations produce the expected numeric results.

Sources: [plaidml/op/op_test.cc:63-75]()

### Parameterized Tests

For operations with many configurations, PlaidML uses Google Test's parameterized tests:

```cpp
struct ConvolutionParams {
  DType dType;
  std::vector<int64_t> I_dims;
  std::vector<int64_t> K_dims;
  std::function<void(op::convolution&)> builder;
};

struct ConvolutionTest : public OpTest, public ::testing::WithParamInterface<ConvolutionParams> {};

TEST_P(ConvolutionTest, Basic) {
  const auto& params = GetParam();
  auto I = Placeholder(params.dType, params.I_dims);
  auto K = Placeholder(params.dType, params.K_dims);
  auto conv = op::convolution(I, K);
  params.builder(conv);
  auto program = makeProgram("convolution", {I, K}, {conv});
  runProgram(program);
}
```

This approach tests operations with different input dimensions, data types, and configuration options, ensuring comprehensive coverage.

Sources: [plaidml/op/op_test.cc:181-198](), [plaidml/op/op_test.cc:200-265]()

## Test Execution Flow

The following diagram illustrates the typical flow when executing a PlaidML test:

```mermaid
sequenceDiagram
    participant T as "OpTest"
    participant TF as "TestFixture"
    participant PM as "PlaidML Runtime"
    
    Note over T: Test case preparation
    T->>T: Define test inputs (Placeholders)
    T->>T: Apply operation under test
    
    Note over T, TF: Program creation
    T->>TF: makeProgram(name, inputs, outputs)
    TF->>PM: Compile operation
    PM->>TF: Return compiled program
    
    alt Simple verification
        T->>TF: runProgram(program)
        TF->>PM: Execute program
        PM->>TF: Return execution status
    else Output verification
        T->>T: Define expected outputs
        T->>TF: checkExact(program, inputs, expected)
        TF->>PM: Execute program with inputs
        PM->>TF: Return actual outputs
        TF->>TF: Compare actual vs. expected
    end
    
    Note over T: Test completion
```

Sources: [plaidml/testenv.h:34-35](), [plaidml/op/op_test.cc:21-25](), [plaidml/op/op_test.cc:63-75]()

## Benchmarking

PlaidML includes benchmarking tools to evaluate performance.

### plaidbench

The primary benchmarking tool is `plaidbench`, a Python-based utility for measuring performance:

```python
# plaidbench/plaidbench.py
#!/usr/bin/env python3
import plaidbench.cli

if __name__ == '__main__':
    plaidbench.cli.plaidbench()
```

This tool benchmarks neural network models and PlaidML operations for performance evaluation.

Sources: [plaidbench/plaidbench.py:1-20]()

### Test Data Generation

For reproducible benchmarking, PlaidML includes scripts to generate consistent test data:

- `gen-cifar.py`: Generates samples from the CIFAR-10 dataset for image classification benchmarks
- `gen-imdb.py`: Generates samples from the IMDB dataset for text classification benchmarks

Sources: [plaidbench/plaidbench/gen-cifar.py:1-27](), [plaidbench/plaidbench/gen-imdb.py:1-32]()

## Code Quality Tools

PlaidML employs several tools to maintain code quality.

### git-clang-format

The `git-clang-format` tool integrates clang-format with Git to ensure consistent code formatting:

```
git clang-format [OPTIONS] [<commit>] [<commit>] [--] [<file>...]
```

It can be used to format code before committing, verify formatting in CI, and ensure consistent formatting across the codebase.

The tool can be run in CI mode to fail CI checks if formatting is inconsistent:

```python
# From git-clang-format.py
elif opts.ci:
    raise ValueError("style changes required")
```

Sources: [cmake/git-clang-format.py:12-24](), [cmake/git-clang-format.py:185-186]()

## Running Tests

The following table provides an overview of common testing commands:

| Command | Description |
|---------|-------------|
| `bazel test //plaidml/...` | Run all PlaidML tests |
| `bazel test //plaidml/op:op_test` | Run specific operation tests |
| `python plaidbench/plaidbench.py` | Run benchmarks |
| `git clang-format HEAD~1` | Format changed files based on HEAD~1 |
| `git clang-format --diff HEAD~1` | Show formatting changes without applying them |
| `git clang-format -c HEAD~1` | Check formatting in CI mode (fails on formatting issues) |

Sources: [cmake/git-clang-format.py:133-134]()

## Test Coverage Map

The following diagram shows the test coverage across different components of PlaidML:

```mermaid
graph LR
    subgraph "PlaidML Test Coverage"
        TC["Test Components"] --> CoreOps["Core Operations"]
        TC --> Backends["Backend Code"]
        TC --> CIQ["CI/Quality"]
        
        CoreOps --> BasicOps["Basic Ops (abs, clip)"]
        CoreOps --> MathOps["Math Ops (sum, prod)"]
        CoreOps --> NNOps["NN Ops (convolution, pool)"]
        
        Backends --> X86["X86 Backend"]
        
        CIQ --> Format["Code Formatting"]
        CIQ --> Bench["Performance Benchmarks"]
    end
    
    subgraph "Test Tools"
        TT["Testing Tools"] --> GT["Google Test"]
        TT --> PB["plaidbench"]
        TT --> GCF["git-clang-format"]
    end
    
    GT --> BasicOps
    GT --> MathOps
    GT --> NNOps
    GT --> X86
    PB --> Bench
    GCF --> Format
```

Sources: [plaidml/op/op_test.cc:21-718]()