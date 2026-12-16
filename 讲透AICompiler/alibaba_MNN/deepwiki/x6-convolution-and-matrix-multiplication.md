<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/MNN · extra page Convolution and Matrix Multiplication · fetched 2026-11-17 -->

# Convolution and Matrix Multiplication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [express/Utils.hpp](express/Utils.hpp)
- [express/module/IfModule.hpp](express/module/IfModule.hpp)
- [express/module/PipelineModule.hpp](express/module/PipelineModule.hpp)
- [express/module/WhileModule.hpp](express/module/WhileModule.hpp)
- [source/backend/arm82/Arm82Functions.cpp](source/backend/arm82/Arm82Functions.cpp)
- [source/backend/arm82/CMakeLists.txt](source/backend/arm82/CMakeLists.txt)
- [source/backend/cpu/CMakeLists.txt](source/backend/cpu/CMakeLists.txt)
- [source/backend/cpu/CPUConvolution.cpp](source/backend/cpu/CPUConvolution.cpp)
- [source/backend/cpu/CPUDeconvolution.cpp](source/backend/cpu/CPUDeconvolution.cpp)
- [source/backend/cpu/CPUReduction.cpp](source/backend/cpu/CPUReduction.cpp)
- [source/backend/cpu/CPUTensorConvert.cpp](source/backend/cpu/CPUTensorConvert.cpp)
- [source/backend/cpu/CPUTensorConvert.hpp](source/backend/cpu/CPUTensorConvert.hpp)
- [source/backend/cpu/OneDNNConvInt8.cpp](source/backend/cpu/OneDNNConvInt8.cpp)
- [source/backend/cpu/OneDNNConvInt8.hpp](source/backend/cpu/OneDNNConvInt8.hpp)
- [source/backend/cpu/arm/CMakeLists.txt](source/backend/cpu/arm/CMakeLists.txt)
- [source/backend/cpu/compute/CommonOptFunction.cpp](source/backend/cpu/compute/CommonOptFunction.cpp)
- [source/backend/cpu/compute/CommonOptFunction.h](source/backend/cpu/compute/CommonOptFunction.h)
- [source/backend/cpu/compute/ConvInt8TiledExecutor.cpp](source/backend/cpu/compute/ConvInt8TiledExecutor.cpp)
- [source/backend/cpu/compute/ConvInt8TiledExecutor.hpp](source/backend/cpu/compute/ConvInt8TiledExecutor.hpp)
- [source/backend/cpu/compute/ConvInt8Winograd.cpp](source/backend/cpu/compute/ConvInt8Winograd.cpp)
- [source/backend/cpu/compute/ConvInt8Winograd.hpp](source/backend/cpu/compute/ConvInt8Winograd.hpp)
- [source/backend/cpu/compute/ConvOpt.cpp](source/backend/cpu/compute/ConvOpt.cpp)
- [source/backend/cpu/compute/ConvOpt.h](source/backend/cpu/compute/ConvOpt.h)
- [source/backend/cpu/compute/Convolution1x1Strassen.cpp](source/backend/cpu/compute/Convolution1x1Strassen.cpp)
- [source/backend/cpu/compute/Convolution1x1Strassen.hpp](source/backend/cpu/compute/Convolution1x1Strassen.hpp)
- [source/backend/cpu/compute/ConvolutionFloatFactory.cpp](source/backend/cpu/compute/ConvolutionFloatFactory.cpp)
- [source/backend/cpu/compute/ConvolutionFloatFactory.h](source/backend/cpu/compute/ConvolutionFloatFactory.h)
- [source/backend/cpu/compute/ConvolutionTiledExecutor.cpp](source/backend/cpu/compute/ConvolutionTiledExecutor.cpp)
- [source/backend/cpu/compute/ConvolutionTiledExecutor.hpp](source/backend/cpu/compute/ConvolutionTiledExecutor.hpp)
- [source/backend/cpu/compute/DenseConvolutionTiledExecutor.cpp](source/backend/cpu/compute/DenseConvolutionTiledExecutor.cpp)
- [source/backend/cpu/compute/IdstConvolutionInt8.cpp](source/backend/cpu/compute/IdstConvolutionInt8.cpp)
- [source/backend/cpu/compute/Int8FunctionsOpt.cpp](source/backend/cpu/compute/Int8FunctionsOpt.cpp)
- [source/backend/cpu/compute/SparseConvInt8TiledExecutor.hpp](source/backend/cpu/compute/SparseConvInt8TiledExecutor.hpp)
- [source/backend/cpu/compute/SparseConvolutionTiledExecutor.cpp](source/backend/cpu/compute/SparseConvolutionTiledExecutor.cpp)
- [source/backend/cpu/compute/StrassenMatmulComputor.cpp](source/backend/cpu/compute/StrassenMatmulComputor.cpp)
- [source/backend/cpu/compute/WinogradOptFunction.cpp](source/backend/cpu/compute/WinogradOptFunction.cpp)
- [source/backend/cpu/riscv/CMakeLists.txt](source/backend/cpu/riscv/CMakeLists.txt)
- [source/backend/cpu/riscv/rvv/MNNMatrixProd.cpp](source/backend/cpu/riscv/rvv/MNNMatrixProd.cpp)
- [source/backend/cpu/x86_x64/AVX2Functions.cpp](source/backend/cpu/x86_x64/AVX2Functions.cpp)
- [source/backend/cpu/x86_x64/CMakeLists.txt](source/backend/cpu/x86_x64/CMakeLists.txt)
- [source/backend/cpu/x86_x64/FunctionDispatcher.cpp](source/backend/cpu/x86_x64/FunctionDispatcher.cpp)
- [source/backend/cpu/x86_x64/avx/FunctionSummary.hpp](source/backend/cpu/x86_x64/avx/FunctionSummary.hpp)
- [source/backend/cpu/x86_x64/avx/GemmAVX2.cpp](source/backend/cpu/x86_x64/avx/GemmAVX2.cpp)
- [source/backend/cpu/x86_x64/avx/ReorderFunctions.cpp](source/backend/cpu/x86_x64/avx/ReorderFunctions.cpp)
- [source/backend/cpu/x86_x64/avx512/PackedFunction.cpp](source/backend/cpu/x86_x64/avx512/PackedFunction.cpp)
- [source/backend/cpu/x86_x64/sse/FunctionSummary.hpp](source/backend/cpu/x86_x64/sse/FunctionSummary.hpp)
- [source/backend/cpu/x86_x64/sse/GemmSSE.cpp](source/backend/cpu/x86_x64/sse/GemmSSE.cpp)
- [source/backend/cpu/x86_x64/sse/MathFunctions.cpp](source/backend/cpu/x86_x64/sse/MathFunctions.cpp)
- [source/backend/metal/AllShader.cpp](source/backend/metal/AllShader.cpp)
- [source/backend/metal/AllShader.hpp](source/backend/metal/AllShader.hpp)
- [source/backend/metal/MetalOPRegister.mm](source/backend/metal/MetalOPRegister.mm)
- [source/backend/metal/MetalROIAlign.hpp](source/backend/metal/MetalROIAlign.hpp)
- [source/backend/metal/MetalROIAlign.mm](source/backend/metal/MetalROIAlign.mm)
- [source/backend/metal/MetalTopKV2.mm](source/backend/metal/MetalTopKV2.mm)
- [source/backend/metal/ShaderMap.cpp](source/backend/metal/ShaderMap.cpp)
- [source/backend/metal/shader/MetalROIAlign.metal](source/backend/metal/shader/MetalROIAlign.metal)
- [source/core/Backend.hpp](source/core/Backend.hpp)
- [source/core/ConvolutionCommon.hpp](source/core/ConvolutionCommon.hpp)
- [source/core/Execution.hpp](source/core/Execution.hpp)
- [source/geometry/GeometryConvUtils.cpp](source/geometry/GeometryConvUtils.cpp)
- [source/math/WingoradGenerater.cpp](source/math/WingoradGenerater.cpp)
- [source/shape/ShapeTensorConvert.cpp](source/shape/ShapeTensorConvert.cpp)
- [test/TestUtils.h](test/TestUtils.h)
- [test/op/ConvolutionTest.cpp](test/op/ConvolutionTest.cpp)
- [test/op/GridSampleTest.cpp](test/op/GridSampleTest.cpp)
- [tools/script/llm_upload.py](tools/script/llm_upload.py)

</details>



## Purpose and Scope

This document describes MNN's CPU backend implementations of convolution and matrix multiplication operations, which are the computational kernels at the heart of neural network inference. It covers:

- **Convolution strategies**: Im2Col transformation, Winograd, Strassen (for 1x1), and direct/tiled execution.
- **Matrix multiplication (GEMM)**: Packing modes, kernel implementations, and parameter structures.
- **Quantized operations**: INT4/INT8 convolution and matrix multiplication with dynamic quantization.
- **Weight management**: Reordering, packing, and sparse weight handling.
- **Architecture-specific optimizations**: NEON, SME2, AVX2, AVX512, SSE, and KleidiAI library integration.

For information about:
- CPU runtime and threading primitives, see [3.1.1]().
- ARM-specific SIMD instructions and KleidiAI setup, see [3.1.2]().
- x86/x64 SIMD optimizations, see [3.1.3]().

---

## Convolution and MatMul System Architecture

MNN transforms convolution operations into matrix multiplications (GEMM). The system supports multiple precision modes (FP32, FP16, BF16, INT8, INT4) and leverages architecture-specific SIMD instructions.

### High-Level Transformation Pipeline

```mermaid
graph TB
    Conv["Convolution Operation<br/>(N,IC,IH,IW) * (OC,IC,KH,KW)"]
    Strategy{{"Select Strategy<br/>ConvolutionFloatFactory.cpp"}}
    Im2Col["Im2Col Transform<br/>GeometryConvUtils::im2Col3d"]
    Winograd["Winograd Transform<br/>ConvolutionWinogradBridge"]
    Strassen["Strassen 1x1<br/>Convolution1x1Strassen"]
    DirectTiled["Direct/Tiled<br/>DenseConvolutionTiledExecutor"]
    
    PackA["Pack Input A<br/>MNNPackC4ForMatMul_A"]
    PackB["Pack Weight B<br/>MNNPackForMatMul_B"]
    
    GEMM["Matrix Multiplication<br/>MNNPackedMatMul"]
    
    PostProc["Post-Processing<br/>QuanPostTreatParameters"]
    
    Output["Output Tensor"]
    
    Conv --> Strategy
    Strategy -->|"General Conv"| Im2Col
    Strategy -->|"3x3, 5x5"| Winograd
    Strategy -->|"1x1 Conv"| Strassen
    Strategy -->|"INT8 Conv"| DirectTiled
    
    Im2Col --> PackA
    Winograd --> PackA
    Strassen --> PackA
    DirectTiled --> PackA
    
    Conv --> PackB
    
    PackA --> GEMM
    PackB --> GEMM
    
    GEMM --> PostProc
    PostProc --> Output
```

**Sources:** [source/backend/cpu/compute/ConvolutionFloatFactory.cpp:121-168](), [source/backend/cpu/compute/Convolution1x1Strassen.cpp:81-140]()

---

## Packing Modes and GEMM Parameters

MNN uses a packed GEMM format where matrices are reorganized into blocks for efficient SIMD processing. The packing parameters define the blocking dimensions.

### Packing Mode Structure

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `eP` | E (output rows) pack size | 12-16 for FP32, 24 for FP16, 16 for INT8 |
| `lP` | L (reduction dim) pack size | 1-8 |
| `hP` | H (output cols) pack size | 4-8 for FP32, 24 for FP16, 64 for SME2 |

```mermaid
graph LR
    subgraph "Matrix A (Activation)"
        A["Shape: (E, L)<br/>E = batch * H * W<br/>L = IC * KH * KW"]
    end
    
    subgraph "Packed A"
        PA["Shape: (E/eP, L/lP, eP, lP)<br/>MNNPackC4ForMatMul_A"]
    end
    
    subgraph "Matrix B (Weight)"
        B["Shape: (H, L)<br/>H = OC<br/>L = IC * KH * KW"]
    end
    
    subgraph "Packed B"
        PB["Shape: (H/hP, L/lP, hP, lP)<br/>MNNPackForMatMul_B"]
    end
    
    subgraph "Matrix C (Output)"
        C["Shape: (E, H)<br/>E = batch * OH * OW<br/>H = OC"]
    end
    
    A --> PA
    B --> PB
    PA --> Compute["MNNPackedMatMul<br/>(C, A, B, params)"]
    PB --> Compute
    Compute --> C
```

**Sources:** [source/backend/cpu/compute/Convolution1x1Strassen.cpp:26-31](), [source/backend/cpu/compute/Convolution1x1Strassen.cpp:83-87](), [source/backend/cpu/x86_x64/FunctionDispatcher.cpp:22-26]()

### GEMM Parameter Array

The `parameter` array passed to GEMM functions encodes dimensions and strides. In `Convolution1x1Strassen`, this is managed via `StrassenMatrixComputor`.

```mermaid
graph TB
    subgraph "parameter[0-6]"
        P0["parameter[0]<br/>aStride (bytes)"]
        P1["parameter[1]<br/>l (reduction dim)"]
        P2["parameter[2]<br/>h (output channels)"]
        P3["parameter[3]<br/>cStride (bytes)"]
        P4["parameter[4]<br/>unused/hRemain"]
        P5["parameter[5]<br/>bExtraStride"]
        P6["parameter[6]<br/>blockId (for multi-block)"]
    end
    
    Usage["Used by:<br/>MNNPackedMatMul<br/>StrassenMatrixComputor::onEncode"]
    
    P0 --> Usage
    P1 --> Usage
    P2 --> Usage
    P3 --> Usage
    P5 --> Usage
    P6 --> Usage
```

**Sources:** [source/backend/cpu/compute/Convolution1x1Strassen.cpp:133-138](), [source/backend/cpu/compute/Int8FunctionsOpt.cpp:21-29]()

---

## Convolution Implementation Strategies

### Im2Col Transformation

Im2Col (Image-to-Column) unfolds input tensor patches into columns. MNN implements optimized versions for different architectures like `MNNGeneralIm2col_Fp32Arm86` and `MNNGeneralIm2col_Fp32Sme2`.

**Sources:** [source/backend/cpu/compute/CommonOptFunction.h:28-30]()

### Winograd Convolution

Winograd algorithm reduces multiplication count for small kernels (3×3, 5×5) by transforming data into frequency domain. MNN utilizes `ConvolutionWinogradBridge` to select appropriate Winograd units.

**Sources:** [source/backend/cpu/compute/ConvolutionFloatFactory.cpp:17-18]()

### Strassen 1×1 Convolution

For 1×1 convolutions, Strassen's matrix multiplication algorithm reduces complexity. MNN's `Convolution1x1Strassen` splits the matrix into units handled by `StrassenMatrixComputor`.

```mermaid
graph TB
    Conv1x1["1x1 Convolution<br/>Convolution1x1Strassen"]
    
    CheckSize{{"Matrix Size E<br/>> threshold?"}}
    
    DirectGEMM["Direct GEMM<br/>StrassenMatrixComputor"]
    
    subgraph "Strassen Recursion"
        Split["Split matrices<br/>into units"]
        Compute7["Compute 7<br/>products"]
        Combine["Combine results"]
    end
    
    Conv1x1 --> CheckSize
    CheckSize -->|"Small"| DirectGEMM
    CheckSize -->|"Large"| Split
    Split --> Compute7
    Compute7 --> Combine
```

**Sources:** [source/backend/cpu/compute/Convolution1x1Strassen.cpp:106-139]()

---

## Matrix Multiplication Infrastructure

### Weight Packing and Resource Management

Weights are packed into architecture-specific layouts during the initialization of the `CPUConvolution::Resource`.

| Function | Purpose |
|----------|---------|
| `MNNPackForMatMul_B` | Packs weights for matrix B to align with SIMD `hP` and `lP` blocks. |
| `reorderWeight` | Specialized reordering for INT8 weights including block-wise grouping. |
| `packWeightAndQuantInfo` | Combines INT8 weights with quantization scales/bias into a single buffer. |

**Sources:** [source/backend/cpu/compute/Convolution1x1Strassen.cpp:55-58](), [source/backend/cpu/compute/ConvInt8TiledExecutor.cpp:78-150](), [source/backend/cpu/compute/ConvInt8TiledExecutor.cpp:152-162]()

### GEMM Kernel Variants

MNN provides multiple GEMM implementations optimized for different scenarios. These are often declared as `extern "C"` functions for assembly or SIMD-specific linkage.

| Kernel Name | Architecture | Data Type |
|-------------|--------------|-----------|
| `MNNGemmInt8AddBiasScale_16x4_Unit` | ARM/NEON | INT8 |
| `MNNPackedMatMulFP16_SME2` | ARM SME2 | FP16 |
| `_AVX_MNNPackedMatMul` | x86 AVX | FP32 |
| `MNNGemmInt8AddBiasScale_ARMV86_Unit` | ARMv8.6 | INT8 |

**Sources:** [source/backend/cpu/compute/Int8FunctionsOpt.cpp:21-47](), [source/backend/cpu/compute/CommonOptFunction.h:41-43](), [source/backend/cpu/x86_x64/avx/FunctionSummary.hpp:32-33]()

---

## Quantized Operations

### INT8 and INT4 Convolution

MNN supports INT8 and INT4 quantized convolutions through `ConvInt8TiledExecutor` and specialized low-memory paths.

```mermaid
graph TB
    subgraph "ResourceInt8"
        W8["mWeightInt8"]
        Scale["mInputScale"]
        ZP["mInputZeroPoint"]
    end
    
    subgraph "DynamicQuant"
        MNNAbsMax["MNNAbsMaxFP32"]
        MNNQuantScale["MNNQuantScaleFP32"]
        MNNDynamicQuant["MNNDynamicQuantFP32"]
    end
    
    W8 --> ConvInt8["ConvInt8TiledExecutor"]
    Scale --> ConvInt8
    ConvInt8 --> DynamicQuant
```

**Key components:**
- **Dynamic Quantization**: For low-memory modes, inputs are quantized on-the-fly using `MNNDynamicQuantFP32`.
- **Symmetric/Asymmetric**: Controlled via `Convolution2D` parameters, affecting `mInputZeroPoint` and `mOutputZeroPoint`.
- **Weight Summer**: `MNNSumWeightInt8` computes kernel sums for bias correction in asymmetric quantization.

**Sources:** [source/backend/cpu/compute/ConvInt8TiledExecutor.cpp:49-76](), [source/backend/cpu/compute/CommonOptFunction.cpp:63-78](), [source/backend/cpu/compute/CommonOptFunction.cpp:49-50]()

---

## Architecture-Specific Implementations

### ARM NEON and SME2

ARM backends utilize NEON for standard SIMD and SME2 for high-throughput matrix operations.

- **SME2**: Enabled via `MNN_SME2`. It uses specialized kernels like `MNNPackedMatMulRemainFP32_SME2` and `MNNSumByAxisLForMatmul_A_SME2`.
- **KleidiAI**: Integrated for ARMv8-A/v9-A to provide optimized INT4/INT8 kernels. `KleidiAI::getInstance()` checks for `sme2` support and selects `AccelType`.

**Sources:** [source/backend/cpu/arm/CMakeLists.txt:40-46](), [source/backend/cpu/compute/CommonOptFunction.h:41-43](), [source/backend/cpu/compute/ConvolutionFloatFactory.cpp:69-81]()

### x86/x64 Implementations

Optimized for SSE, AVX, and AVX512. The `MNNFunctionInit` dispatcher selects kernels like `_SSE_MNNPackedMatMul` or `_AVX_MNNPackedMatMul` based on CPUID.

**Sources:** [source/backend/cpu/x86_x64/FunctionDispatcher.cpp:88-100](), [source/backend/cpu/x86_x64/FunctionDispatcher.cpp:108-118]()

---

## Summary of Implementation Files

| File Path | Role |
|-----------|------|
| `source/backend/cpu/compute/ConvolutionFloatFactory.cpp` | Factory for creating convolution executors (Direct, Winograd, Strassen, KleidiAI). |
| `source/backend/cpu/compute/Convolution1x1Strassen.cpp` | Implementation of Strassen-based 1x1 convolution. |
| `source/backend/cpu/compute/ConvInt8TiledExecutor.cpp` | Executor for INT8 tiled convolution and weight reordering. |
| `source/backend/cpu/compute/Int8FunctionsOpt.cpp` | Dispatcher and generic kernels for INT8 matrix multiplication. |
| `source/backend/cpu/x86_x64/FunctionDispatcher.cpp` | Runtime dispatcher for x86 SIMD optimizations. |
| `source/backend/cpu/compute/CommonOptFunction.cpp` | Common mathematical and quantization utility functions. |

**Sources:** [source/backend/cpu/compute/ConvolutionFloatFactory.cpp:1-33](), [source/backend/cpu/compute/ConvInt8TiledExecutor.cpp:1-21](), [source/backend/cpu/x86_x64/FunctionDispatcher.cpp:1-19]()

---

