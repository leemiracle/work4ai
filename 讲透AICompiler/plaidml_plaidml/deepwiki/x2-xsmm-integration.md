<!-- source: DeepWiki mcp.deepwiki.com · repo plaidml/plaidml · extra page XSMM Integration · fetched 2026-11-17 -->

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

