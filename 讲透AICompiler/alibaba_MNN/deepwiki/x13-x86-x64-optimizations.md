<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/MNN · extra page x86/x64 Optimizations · fetched 2026-11-17 -->

# x86/x64 Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/backend/arm82/Arm82Functions.cpp](source/backend/arm82/Arm82Functions.cpp)
- [source/backend/cpu/CMakeLists.txt](source/backend/cpu/CMakeLists.txt)
- [source/backend/cpu/arm/arm32/MNNGemmInt8AddBiasScale_16x4_Unit.S](source/backend/cpu/arm/arm32/MNNGemmInt8AddBiasScale_16x4_Unit.S)
- [source/backend/cpu/arm/arm64/MNNGemmInt8AddBiasScale_16x4_Unit.S](source/backend/cpu/arm/arm64/MNNGemmInt8AddBiasScale_16x4_Unit.S)
- [source/backend/cpu/compute/CommonOptFunction.cpp](source/backend/cpu/compute/CommonOptFunction.cpp)
- [source/backend/cpu/compute/CommonOptFunction.h](source/backend/cpu/compute/CommonOptFunction.h)
- [source/backend/cpu/compute/ConvInt8TiledExecutor.cpp](source/backend/cpu/compute/ConvInt8TiledExecutor.cpp)
- [source/backend/cpu/compute/Int8FunctionsOpt.cpp](source/backend/cpu/compute/Int8FunctionsOpt.cpp)
- [source/backend/cpu/compute/Int8FunctionsOpt.h](source/backend/cpu/compute/Int8FunctionsOpt.h)
- [source/backend/cpu/riscv/CMakeLists.txt](source/backend/cpu/riscv/CMakeLists.txt)
- [source/backend/cpu/riscv/rvv/MNNMatrixProd.cpp](source/backend/cpu/riscv/rvv/MNNMatrixProd.cpp)
- [source/backend/cpu/x86_x64/AVX2Functions.cpp](source/backend/cpu/x86_x64/AVX2Functions.cpp)
- [source/backend/cpu/x86_x64/CMakeLists.txt](source/backend/cpu/x86_x64/CMakeLists.txt)
- [source/backend/cpu/x86_x64/FunctionDispatcher.cpp](source/backend/cpu/x86_x64/FunctionDispatcher.cpp)
- [source/backend/cpu/x86_x64/avx/FunctionSummary.hpp](source/backend/cpu/x86_x64/avx/FunctionSummary.hpp)
- [source/backend/cpu/x86_x64/avx/GemmAVX2.cpp](source/backend/cpu/x86_x64/avx/GemmAVX2.cpp)
- [source/backend/cpu/x86_x64/avx/GemmCommon.cpp](source/backend/cpu/x86_x64/avx/GemmCommon.cpp)
- [source/backend/cpu/x86_x64/avx/ReorderFunctions.cpp](source/backend/cpu/x86_x64/avx/ReorderFunctions.cpp)
- [source/backend/cpu/x86_x64/avx512/PackedFunction.cpp](source/backend/cpu/x86_x64/avx512/PackedFunction.cpp)
- [source/backend/cpu/x86_x64/sse/FunctionSummary.hpp](source/backend/cpu/x86_x64/sse/FunctionSummary.hpp)
- [source/backend/cpu/x86_x64/sse/GemmCommon.cpp](source/backend/cpu/x86_x64/sse/GemmCommon.cpp)
- [source/backend/cpu/x86_x64/sse/GemmSSE.cpp](source/backend/cpu/x86_x64/sse/GemmSSE.cpp)
- [source/backend/cpu/x86_x64/sse/MathFunctions.cpp](source/backend/cpu/x86_x64/sse/MathFunctions.cpp)
- [test/TestUtils.h](test/TestUtils.h)
- [test/op/ConvInt8Test.cpp](test/op/ConvInt8Test.cpp)
- [test/op/ConvolutionTest.cpp](test/op/ConvolutionTest.cpp)
- [test/op/GridSampleTest.cpp](test/op/GridSampleTest.cpp)
- [tools/script/llm_upload.py](tools/script/llm_upload.py)

</details>



## Purpose and Scope

This page documents MNN's x86/x64 CPU optimizations, focusing on SIMD instruction sets (SSE, AVX, AVX2, AVX512) and their application to critical operations like matrix multiplication, convolution, and dynamic quantization. These optimizations enable high-performance inference on Intel and AMD processors by leveraging architecture-specific kernels and efficient data layout transformations.

For ARM-specific optimizations including NEON, see [ARM Optimizations and KleidiAI Integration](#3.1.2). For general CPU backend architecture, see [CPU Backend](#3.1). For quantization techniques, see [Quantization Techniques](#5.3).

---

## SIMD Instruction Set Hierarchy

MNN supports multiple levels of x86/x64 SIMD instruction sets, selected at runtime based on CPU capabilities via a dispatcher mechanism. The initialization logic resides in `MNNFunctionInit` and `MNNInt8FunctionInit`.

### Instruction Set Selection Logic

```mermaid
graph TB
    Runtime["MNNFunctionInit()"]
    Detection["libyuv::InitCpuFlags()"]
    Target["_MNNApplyCpuTarget()"]
    
    subgraph "Instruction Set Capability"
        SSE["SSE 4.1 / SSSE3<br/>128-bit Vectors<br/>eP=12, hP=4"]
        AVX2["AVX2<br/>256-bit Vectors<br/>eP=24"]
        FMA["AVX2 + FMA3<br/>Fused Multiply-Add"]
        AVX512["AVX512 (F, DQ, VL, BW)<br/>512-bit Vectors<br/>eP=48"]
    end
    
    subgraph "Function Dispatcher Entities"
        CoreFuncs["MNN::CoreFunctions"]
        Int8Funcs["MNN::Int8CoreFunctions"]
        G_Func["FunctionGroup gFunc"]
    end
    
    Runtime --> Detection
    Detection --> Target
    Target --> SSE
    Target --> AVX2
    Target --> FMA
    Target --> AVX512
    
    SSE --> CoreFuncs
    AVX2 --> G_Func
    FMA --> G_Func
    AVX512 --> CoreFuncs
```

**Sources:** [source/backend/cpu/x86_x64/FunctionDispatcher.cpp:79-121](), [source/backend/cpu/x86_x64/FunctionDispatcher.cpp:169-180]()

### SIMD Characteristics by Instruction Set

| Feature | SSE (SSSE3/4.1) | AVX / AVX2 | AVX512 |
|---------|-----|----------|--------|
| Vector Width | 128-bit | 256-bit | 512-bit |
| FP32 Elements | 4 | 8 | 16 |
| Matrix Tile (eP) | 12 | 24 | 48 |
| Pack Size | 4 | 8 | 16 |
| Header File | `sse/FunctionSummary.hpp` | `avx/FunctionSummary.hpp` | `avx512/FunctionSummary.hpp` |

**Sources:** [source/backend/cpu/x86_x64/FunctionDispatcher.cpp:22-33](), [source/backend/cpu/x86_x64/avx512/PackedFunction.cpp:19-22](), [source/backend/cpu/x86_x64/sse/FunctionSummary.hpp:1-15]()

---

## Core Optimization Strategies

### 1. Function Dispatching and Runtime Detection
MNN uses `libyuv::InitCpuFlags()` to detect hardware features at runtime. The `FunctionDispatcher.cpp` assigns function pointers for operations like `MNNPackedMatMul`, `MNNSoftmax`, and `MNNDynamicQuant` based on the highest supported instruction set.

- **SSE Path**: Enabled if `kCpuHasSSSE3` is detected. [source/backend/cpu/x86_x64/FunctionDispatcher.cpp:88-106]()
- **AVX2 Path**: Initialized via `MNN::AVX2Functions::init` if `kCpuHasAVX2` is present. [source/backend/cpu/x86_x64/FunctionDispatcher.cpp:108-119]()

### 2. Register Blocking and Tiling
The framework defines `eP` (elements per tile in E dimension), `lP` (L dimension), and `hP` (H dimension) to optimize cache usage and register pressure.
- For SSE, default parameters are `eP=12`, `lP=1`, `hP=4`. [source/backend/cpu/x86_x64/FunctionDispatcher.cpp:24-26]()
- These parameters are retrieved via `MNNGetMatMulPackMode` to guide the `MNNPackForMatMul_B` and `MNNPackC4ForMatMul_A` functions. [source/backend/cpu/x86_x64/FunctionDispatcher.cpp:74-78]()

### 3. Data Layout Transformation (Packing)
To utilize SIMD effectively, MNN reorders data into architecture-specific "Pack" formats.
- `MNNPackC4`: Standard SSE packing for 4-float vectors. [source/backend/cpu/compute/CommonOptFunction.h:61-62]()
- `MNNPackCUnit`: AVX-specific packing (usually Pack8). [source/backend/cpu/x86_x64/avx/FunctionSummary.hpp:61-61]()
- `MNNPackForMatMul_B`: Reorders the B matrix (weight) for optimal access during GEMM. [source/backend/cpu/x86_x64/sse/FunctionSummary.hpp:65-65]()

---

## Optimized Matrix Multiplication (GEMM)

MNN implements GEMM kernels tailored for each instruction set. The primary entry points are `MNNPackedMatMul` (for main tiles) and `MNNPackedMatMulRemain` (for edge cases).

### GEMM Code Entity Mapping

```mermaid
classDiagram
    class CoreFunctions {
        +MNNPackedMatMul
        +MNNPackedMatMulRemain
        +MNNPackC4ForMatMul_A
        +MNNPackForMatMul_B
    }
    class SSE_Kernels {
        +_SSE_MNNPackedMatMul
        +_SSE_MNNPackedMatMulRemain
        +_SSE_MNNPackC4ForMatMul_A
    }
    class AVX_Kernels {
        +_AVX_MNNPackedMatMul
        +_AVX_MNNPackedMatMulRemain
        +_AVX_MNNPackC4ForMatMul_A
    }
    class AVX512_Kernels {
        +_AVX512_MNNCopyC4WithStride
        +_AVX512_MNNAddC4WithStride
    }
    CoreFunctions <|-- SSE_Kernels : Dispatch
    CoreFunctions <|-- AVX_Kernels : Dispatch
    CoreFunctions <|-- AVX512_Kernels : Dispatch
```

**Sources:** [source/backend/cpu/x86_x64/FunctionDispatcher.cpp:87-106](), [source/backend/cpu/x86_x64/avx/FunctionSummary.hpp:32-35](), [source/backend/cpu/x86_x64/avx512/PackedFunction.cpp:25-38]()

---

## Dynamic Quantization and Int8 Optimizations

For Large Language Models and low-power inference, MNN provides optimized paths for dynamic quantization and Int8 execution.

### Dynamic Quantization Pipeline
1. **Min/Max Detection**: `MNNCountMaxMinValue` uses SIMD to find tensor ranges. SSE and AVX512 versions are available. [source/backend/cpu/x86_x64/avx512/PackedFunction.cpp:40-71]()
2. **Quantization Info**: `MNNAsyQuantInfo` computes scales and zero-points. [source/backend/cpu/x86_x64/avx512/PackedFunction.cpp:133-166]()
3. **Quantization Function**: `MNNDynamicQuant` converts FP32 data to Int8. [source/backend/cpu/x86_x64/avx512/PackedFunction.cpp:246-286]()

### Int8 Convolution
`ConvInt8TiledExecutor` manages the execution of Int8 convolutions by reordering weights and using tiled GEMM.
- **Weight Reordering**: `reorderWeight` transforms weights into `[oc/hp, blocknum, ic/lp, hp, lp]` layout. [source/backend/cpu/compute/ConvInt8TiledExecutor.cpp:78-150]()
- **Kernel Summer**: `MNNSumWeightInt8` (or RVV/SSE equivalents) calculates kernel sums for asymmetric quantization. [source/backend/cpu/compute/CommonOptFunction.cpp:49-50]()

---

## Summary of Architecture-Specific Kernels

| Operation | SSE Function | AVX/AVX2 Function | AVX512 Function |
|-----------|--------------|-------------------|-----------------|
| Softmax | `_SSE_MNNSoftmax` | `_AVX_MNNSoftmax` | - |
| Gelu | `_SSE_MNNGelu` | `_AVX_MNNGelu` | - |
| Norm (Layer/RMS) | `_SSE_MNNNorm` | `_AVX_MNNNorm` | - |
| Exp | `_SSE_MNNExpC8` | `_AVX_MNNExpC8` | - |
| Int8 GEMM | `_SSE_MNNGemmInt8...` | `_AVX_MNNLineDepthWise...` | `GemmInt8_VNNI.cpp` |

**Sources:** [source/backend/cpu/x86_x64/FunctionDispatcher.cpp:27-32](), [source/backend/cpu/x86_x64/avx/FunctionSummary.hpp:45-72](), [source/backend/cpu/x86_x64/CMakeLists.txt:51-71]()

---

