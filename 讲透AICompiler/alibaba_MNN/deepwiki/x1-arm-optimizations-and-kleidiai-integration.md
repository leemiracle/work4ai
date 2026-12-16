<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/MNN · extra page ARM Optimizations and KleidiAI Integration · fetched 2026-11-17 -->

# ARM Optimizations and KleidiAI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [MNN.podspec](MNN.podspec)
- [cmake/KleidiAI.cmake](cmake/KleidiAI.cmake)
- [cmake/generate_podspec.cmake](cmake/generate_podspec.cmake)
- [docs/tools/podspec.md](docs/tools/podspec.md)
- [project/android/build.gradle](project/android/build.gradle)
- [project/android/gradle/wrapper/gradle-wrapper.properties](project/android/gradle/wrapper/gradle-wrapper.properties)
- [source/backend/arm82/Arm82Backend.cpp](source/backend/arm82/Arm82Backend.cpp)
- [source/backend/arm82/Arm82Backend.hpp](source/backend/arm82/Arm82Backend.hpp)
- [source/backend/arm82/Arm82Binary.cpp](source/backend/arm82/Arm82Binary.cpp)
- [source/backend/arm82/Arm82Binary.hpp](source/backend/arm82/Arm82Binary.hpp)
- [source/backend/arm82/Arm82Functions.cpp](source/backend/arm82/Arm82Functions.cpp)
- [source/backend/arm82/Arm82Vec.hpp](source/backend/arm82/Arm82Vec.hpp)
- [source/backend/arm82/Arm82WinogradOptFunc.cpp](source/backend/arm82/Arm82WinogradOptFunc.cpp)
- [source/backend/arm82/CMakeLists.txt](source/backend/arm82/CMakeLists.txt)
- [source/backend/arm82/asm/arm32/MNNConvWinoSourceTransformUnit6x6FP16.S](source/backend/arm82/asm/arm32/MNNConvWinoSourceTransformUnit6x6FP16.S)
- [source/backend/arm82/asm/arm64/MNNConvWinoSourceTransformUnit6x6FP16.S](source/backend/arm82/asm/arm64/MNNConvWinoSourceTransformUnit6x6FP16.S)
- [source/backend/cpu/CMakeLists.txt](source/backend/cpu/CMakeLists.txt)
- [source/backend/cpu/CPUConvolutionDepthwise.cpp](source/backend/cpu/CPUConvolutionDepthwise.cpp)
- [source/backend/cpu/CPUDeconvolutionDepthwise.cpp](source/backend/cpu/CPUDeconvolutionDepthwise.cpp)
- [source/backend/cpu/CPUQuanConvolutionDepthwise.cpp](source/backend/cpu/CPUQuanConvolutionDepthwise.cpp)
- [source/backend/cpu/arm/CMakeLists.txt](source/backend/cpu/arm/CMakeLists.txt)
- [source/backend/cpu/bf16/BF16Functions.cpp](source/backend/cpu/bf16/BF16Functions.cpp)
- [source/backend/cpu/bf16/VecHalf.hpp](source/backend/cpu/bf16/VecHalf.hpp)
- [source/backend/cpu/compute/CommonOptFunction.cpp](source/backend/cpu/compute/CommonOptFunction.cpp)
- [source/backend/cpu/compute/CommonOptFunction.h](source/backend/cpu/compute/CommonOptFunction.h)
- [source/backend/cpu/compute/ConvInt8TiledExecutor.cpp](source/backend/cpu/compute/ConvInt8TiledExecutor.cpp)
- [source/backend/cpu/compute/ConvolutionFloatFactory.cpp](source/backend/cpu/compute/ConvolutionFloatFactory.cpp)
- [source/backend/cpu/compute/Int8FunctionsOpt.cpp](source/backend/cpu/compute/Int8FunctionsOpt.cpp)
- [source/backend/cpu/compute/WinogradOptFunction.cpp](source/backend/cpu/compute/WinogradOptFunction.cpp)
- [source/backend/cpu/kleidiai/KleidiAIConvInt8.cpp](source/backend/cpu/kleidiai/KleidiAIConvInt8.cpp)
- [source/backend/cpu/kleidiai/KleidiAIConvInt8.hpp](source/backend/cpu/kleidiai/KleidiAIConvInt8.hpp)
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
- [source/core/Backend.hpp](source/core/Backend.hpp)
- [source/math/WingoradGenerater.cpp](source/math/WingoradGenerater.cpp)
- [test/MNNTestSuite.cpp](test/MNNTestSuite.cpp)
- [test/TestUtils.h](test/TestUtils.h)
- [test/op/ConvolutionTest.cpp](test/op/ConvolutionTest.cpp)
- [test/op/GridSampleTest.cpp](test/op/GridSampleTest.cpp)
- [test/speed/BinarySpeedTest.cpp](test/speed/BinarySpeedTest.cpp)
- [tools/script/convertOnnxTest.py](tools/script/convertOnnxTest.py)
- [tools/script/convertTfTest.py](tools/script/convertTfTest.py)
- [tools/script/llm_upload.py](tools/script/llm_upload.py)
- [tools/script/modelTest.py](tools/script/modelTest.py)

</details>



This document describes MNN's ARM-specific optimizations and integration with the KleidiAI acceleration library. It covers SIMD instruction set support (NEON, ARMv8.2 FP16, DotProd, I8MM, SME2), CPU feature detection, and quantized inference acceleration for INT4/INT8 models.

## Overview

MNN implements multiple tiers of ARM optimizations targeting different processor generations and capabilities:

| Optimization Level | Target ISA | Precision | Key Features |
|-------------------|-----------|-----------|--------------|
| **ARM NEON** | ARMv7/v8 base | FP32 | Basic SIMD, universal ARM support |
| **ARM82** | ARMv8.2-A+ | FP16 | Half-precision compute |
| **DotProd** | ARMv8.2-A+ | INT8 | Dot product instructions |
| **I8MM** | ARMv8.6-A+ | INT8 | INT8 matrix multiplication |
| **SME2** | ARMv9.2-A+ | FP16/INT8 | Scalable Matrix Extension 2 |
| **KleidiAI** | ARMv8.2-A+ | INT4/INT8 | Quantized inference library |

**Sources:** [CMakeLists.txt:82-86](), [source/backend/cpu/arm/CMakeLists.txt:32-50]()

## Build Configuration

### CMake Flags

```cmake
option(MNN_SUPPORT_BF16 "Enable MNN's bf16 op" OFF)
option(MNN_LOW_MEMORY "Build MNN support low memory for weight quant model." OFF)
option(MNN_SME2 "Use Arm sme2 instructions" ON)
```

The build system conditionally compiles ARM optimizations based on target architecture:

```mermaid
graph TB
    subgraph "Build System"
        CMake["CMakeLists.txt"]
        ArmCMake["source/backend/cpu/arm/CMakeLists.txt"]
    end
    
    CMake -->|"MNN_SME2"| ArmCMake
    CMake -->|"MNN_SUPPORT_BF16"| ArmCMake
    
    ArmCMake -->|"armv7"| Arm32["MNNARM32 target"]
    ArmCMake -->|"aarch64"| Arm64["MNNARM64 target"]
    
    Arm32 --> Neon32["arm32/*.S files"]
    Arm32 --> NeonCpp["CommonOptFunctionNeon.cpp"]
    
    Arm64 --> Neon64["arm64/*.S files"]
    Arm64 --> NeonCpp
    Arm64 -->|"MNN_KLEIDIAI"| KaiDownload["cmake/KleidiAI.cmake"]
    Arm64 -->|"MNN_SME2"| Sme2Asm["arm64/sme2_asm/*.S"]
    
    KaiDownload --> KaiSources["MNN_SOURCES_KLEIDIAI"]
```

**Sources:** [CMakeLists.txt:82-86](), [source/backend/cpu/arm/CMakeLists.txt:1-55]()

### Architecture Detection

Platform-specific sources are selected based on `CMAKE_SYSTEM_PROCESSOR`:

- **ARMv7** (`armv7`): 32-bit NEON, optional BF16. [source/backend/cpu/arm/CMakeLists.txt:18-28]()
- **AArch64** (`aarch64`, `arm64`): 64-bit NEON, optional BF16, KleidiAI, and SME2. [source/backend/cpu/arm/CMakeLists.txt:29-55]()

## CPU Feature Detection

### Runtime Feature Identification

At initialization, the framework detects available instruction sets. On AArch64, specific code paths are taken for BF16, Low Memory (Quantization), and SME2.

```mermaid
graph LR
    subgraph "Code Entities"
        CPURuntime["CPURuntime.hpp"]
        RuntimeHint["RuntimeHint struct"]
    end
    
    CPURuntime --> RuntimeHint
    
    RuntimeHint -->|"useArmSme2Cores"| SME2["bool"]
    RuntimeHint -->|"enableKleidiAI"| KAI["bool"]
    RuntimeHint -->|"divisionRatio"| DR["int"]
```

**Sources:** [source/core/Backend.hpp:28-87](), [source/backend/cpu/arm/CMakeLists.txt:29-55]()

## SIMD Instruction Sets

### NEON Optimizations

Base ARM SIMD support for FP32 operations. For ARMv7, it uses assembly in `arm32/*.[sS]`. For AArch64, it uses `arm64/*.[sS]`. Common NEON functions are implemented in `CommonOptFunctionNeon.cpp`.

**Sources:** [source/backend/cpu/arm/CMakeLists.txt:4-7]()

### ARMv8.2 FP16 (ARM82)

Half-precision floating-point support is implemented in the `arm82` directory.

**Key Operations:**
- **Matrix Multiplication**: `MNNPackedMatMulFP16` and `MNNPackedMatMulRemainFP16` provide optimized GEMM kernels for half-precision. [source/backend/arm82/Arm82Functions.cpp:33-37]()
- **SME2 Acceleration**: If SME2 is enabled, FP16 matrix multiplication can use `MNNPackedMatMulRemainFP16_SME2`. [source/backend/arm82/Arm82Functions.cpp:56-58]()
- **Dynamic Quantization**: Functions like `MNNDynamicQuantFP16_Pack8` handle runtime conversion to quantized formats. [source/backend/arm82/Arm82Functions.cpp:45-46]()

### SME2 (Scalable Matrix Extension 2)

ARMv9.2-A streaming mode with scalable vector lengths. MNN supports SME2 assembly in `source/backend/cpu/arm/arm64/sme2_asm/`. SME2 specific functions include `MNNPackedMatMulRemainFP32_SME2` and `MNNSumByAxisLForMatmul_A_SME2`.

**Sources:** [source/backend/cpu/compute/CommonOptFunction.h:41-43](), [source/backend/cpu/compute/Int8FunctionsOpt.cpp:56-57]()

## KleidiAI Integration

### Architecture Overview

KleidiAI provides optimized micro-kernels (ukernels) for quantized inference (INT4/INT8). MNN integrates these via specialized `Execution` classes.

```mermaid
graph TB
    subgraph "MNN Backend Space"
        ConvFactory["ConvolutionFloatFactory.cpp"]
        CPUBackend["CPUBackend"]
    end
    
    subgraph "KleidiAI Integration Space"
        KleidiAIConvInt8["KleidiAIConvInt8"]
        KleidiAIDenseConv["KleidiAIDenseConvolution"]
        KleidiAI_MNN["mnn_kleidiai.cpp"]
    end
    
    subgraph "External Library (ukernels)"
        KAI_LHS["kai_lhs_quant_pack_*.c"]
        KAI_RHS["kai_rhs_pack_*.c"]
        KAI_MatMul["matmul_clamp_*.c"]
    end
    
    ConvFactory -->|"_createKleidiAIUnit"| KleidiAIConvInt8
    ConvFactory -->|"_createKleidiAIUnit"| KleidiAIDenseConv
    
    KleidiAIConvInt8 --> KleidiAI_MNN
    KleidiAIDenseConv --> KleidiAI_MNN
    
    KleidiAI_MNN --> KAI_LHS
    KleidiAI_MNN --> KAI_RHS
    KleidiAI_MNN --> KAI_MatMul
```

**Sources:** [source/backend/cpu/compute/ConvolutionFloatFactory.cpp:35-119](), [cmake/KleidiAI.cmake:97-102]()

### Acceleration Selection

The `_createKleidiAIUnit` function determines if KleidiAI can be used based on the model parameters and hardware:

1. **Low Memory (INT4)**: If `MNN_LOW_MEMORY` is enabled and weights are quantized to INT4, `KleidiAIConvInt8` is initialized. [source/backend/cpu/compute/ConvolutionFloatFactory.cpp:48-81]()
2. **SME2 Dense**: If the CPU supports SME2 and weights are not quantized, `KleidiAIDenseConvolution` is used to leverage SME2 instructions. [source/backend/cpu/compute/ConvolutionFloatFactory.cpp:112-115]()
3. **1x1 Conv Fast Path**: If it's a 1x1 convolution and the CPU supports the required precision (FP16/FP32), `KleidiAIConvolution` is selected. [source/backend/cpu/compute/ConvolutionFloatFactory.cpp:103-110]()

**Sources:** [source/backend/cpu/compute/ConvolutionFloatFactory.cpp:35-118]()

### Build System for KleidiAI

KleidiAI is integrated using a CMake function `download_kleidiai_and_collect_sources` which:
- Downloads version 1.16.0 from GitHub. [cmake/KleidiAI.cmake:32-33]()
- Collects source files for `matmul` and `pack` operations across various precisions (FP32, FP16, INT8). [cmake/KleidiAI.cmake:106-132]()
- Integrates specialized ukernels for `dotprod` and `i8mm` extensions. [cmake/KleidiAI.cmake:134-139]()

**Sources:** [cmake/KleidiAI.cmake:18-142]()

## Quantization Support

### Int8 Tiled Execution

The `ConvInt8TiledExecutor` handles standard INT8 convolutions. It includes logic for weight reordering and packing quantization info (scales/biases).

- **Weight Reorder**: `reorderWeight` transforms weights into a format optimized for SIMD (e.g., `[oc/UNIT, blockNum, ic/SRC_UNIT, UNIT, SRC_UNIT]`). [source/backend/cpu/compute/ConvInt8TiledExecutor.cpp:78-150]()
- **Packing**: `packWeightAndQuantInfo` combines weights with their corresponding dequantization parameters. [source/backend/cpu/compute/ConvInt8TiledExecutor.cpp:152-162]()

### Dynamic Quantization

MNN supports dynamic quantization of activations to INT8 at runtime.

- **AbsMax Calculation**: `MNNAbsMaxFP32_Pack4/8` finds the maximum absolute value in a block to calculate scales. [source/backend/cpu/compute/CommonOptFunction.h:35-36]()
- **Quantization Scale**: `MNNQuantScaleFP32` computes the `quant_scale` and `dequant_scale` based on the observed range. [source/backend/cpu/compute/CommonOptFunction.h:37]()

## Mixed Execution Strategy

MNN's `RuntimeHint` allows configuring how ARM resources are used:

- **divisionRatio**: Controls the workload division between SME and NEON cores when multiple threads are used (default 41). [source/backend/core/Backend.hpp:79-84]()
- **useArmSme2Cores**: Boolean flag to enable/disable SME2 core usage during multi-threaded execution. [source/backend/core/Backend.hpp:69-70]()
- **enableKleidiAI**: Global toggle for KleidiAI integration, defaults to true if `MNN_DEFAULT_USE_KLEIDIAI` is defined. [source/backend/core/Backend.hpp:71-75]()

**Sources:** [source/backend/core/Backend.hpp:28-87]()

---

