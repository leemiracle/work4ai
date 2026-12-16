<!-- source: DeepWiki mcp.deepwiki.com · repo llvm/torch-mlir · page 4 Conversion Pipelines · fetched 2026-11-17 -->

# Conversion Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/torch-mlir/Conversion/CMakeLists.txt](include/torch-mlir/Conversion/CMakeLists.txt)
- [include/torch-mlir/Conversion/Passes.td](include/torch-mlir/Conversion/Passes.td)
- [include/torch-mlir/Conversion/TorchToLinalg/TorchToLinalg.h](include/torch-mlir/Conversion/TorchToLinalg/TorchToLinalg.h)
- [include/torch-mlir/Conversion/TorchToTMTensor/TorchToTMTensor.h](include/torch-mlir/Conversion/TorchToTMTensor/TorchToTMTensor.h)
- [include/torch-mlir/Dialect/TorchConversion/Transforms/CMakeLists.txt](include/torch-mlir/Dialect/TorchConversion/Transforms/CMakeLists.txt)
- [include/torch-mlir/Dialect/TorchConversion/Transforms/Passes.h](include/torch-mlir/Dialect/TorchConversion/Transforms/Passes.h)
- [include/torch-mlir/Dialect/TorchConversion/Transforms/Passes.td](include/torch-mlir/Dialect/TorchConversion/Transforms/Passes.td)
- [lib/CMakeLists.txt](lib/CMakeLists.txt)
- [lib/Conversion/CMakeLists.txt](lib/Conversion/CMakeLists.txt)
- [lib/Conversion/Passes.cpp](lib/Conversion/Passes.cpp)
- [lib/Conversion/TorchToLinalg/TorchToLinalg.cpp](lib/Conversion/TorchToLinalg/TorchToLinalg.cpp)
- [lib/Conversion/TorchToLinalg/Uncategorized.cpp](lib/Conversion/TorchToLinalg/Uncategorized.cpp)
- [lib/Dialect/Torch/Transforms/MaximizeValueSemantics.cpp](lib/Dialect/Torch/Transforms/MaximizeValueSemantics.cpp)
- [lib/Dialect/TorchConversion/Transforms/BackendTypeConversionPasses.cpp](lib/Dialect/TorchConversion/Transforms/BackendTypeConversionPasses.cpp)
- [lib/Dialect/TorchConversion/Transforms/CMakeLists.txt](lib/Dialect/TorchConversion/Transforms/CMakeLists.txt)
- [lib/Dialect/TorchConversion/Transforms/Passes.cpp](lib/Dialect/TorchConversion/Transforms/Passes.cpp)
- [lib/InitAll.cpp](lib/InitAll.cpp)
- [projects/pt1/python/torch_mlir_e2e_test/stablehlo_backends/linalg_on_tensors.py](projects/pt1/python/torch_mlir_e2e_test/stablehlo_backends/linalg_on_tensors.py)
- [projects/pt1/python/torch_mlir_e2e_test/test_suite/constant_alloc.py](projects/pt1/python/torch_mlir_e2e_test/test_suite/constant_alloc.py)
- [test/Conversion/TorchToLinalg/spectral.mlir](test/Conversion/TorchToLinalg/spectral.mlir)
- [test/Dialect/Torch/decompose-complex-ops.mlir](test/Dialect/Torch/decompose-complex-ops.mlir)
- [test/Dialect/Torch/maximize-value-semantics.mlir](test/Dialect/Torch/maximize-value-semantics.mlir)
- [test/Dialect/TorchConversion/finalizing-backend-type-conversion.mlir](test/Dialect/TorchConversion/finalizing-backend-type-conversion.mlir)

</details>



This document covers the conversion pipelines that transform Torch dialect operations into backend-specific representations. These pipelines bridge the gap between the high-level Torch operations and various execution backends like Linalg-on-Tensors, TOSA, and StableHLO.

For information about the Torch dialect itself, see [Torch Dialect and Operations](#2.1). For details about specific backend conversions, see [Torch to Linalg](#4.1), [Torch to TOSA](#4.2), and [Torch to StableHLO](#4.3).

## Overview

The conversion system implements three primary backend targets, each with its own conversion pass and verification contract:

| Backend | Primary Conversion Pass | Verification Pass | Target Dialects |
|---------|------------------------|-------------------|-----------------|
| Linalg-on-Tensors | `ConvertTorchToLinalg` | `VerifyLinalgOnTensorsBackendContract` | Linalg, Tensor, Arith, SCF |
| TOSA | `ConvertTorchToTosa` | `VerifyTosaBackendContract` | TOSA, Tensor, Arith |
| StableHLO | `ConvertTorchToStablehlo` | `VerifyStablehloBackendContract` | StableHLO, Chlo, Tensor, Arith |

Sources: [lib/Dialect/TorchConversion/Transforms/Passes.cpp:48-194](), [include/torch-mlir/Conversion/Passes.td:19-176]()

### Conversion Pipeline Architecture

Pipeline Architecture showing the major passes and their target dialects:

```mermaid
graph TB
    subgraph "Torch Dialect Input"
        Input["Torch Dialect<br/>~1500 operations"]
    end
    
    subgraph "Linalg Pipeline"
        L1["ConvertTorchToTMTensor"]
        L2["ConvertTorchToLinalg"]
        L3["ConvertTorchToSCF"]
        L4["ConvertTorchToArith"]
        L5["ConvertTorchToTensor"]
        LinalgOut["linalg.generic<br/>linalg.matmul<br/>linalg.pooling_*<br/>tensor.extract_slice"]
    end
    
    subgraph "TOSA Pipeline"
        T1["ConvertTorchToTosa"]
        T2["TosaLayerwiseConstantFold"]
        T3["TosaMakeBroadcastable"]
        TosaOut["tosa.conv2d<br/>tosa.matmul<br/>tosa.add<br/>tosa.rescale"]
    end
    
    subgraph "StableHLO Pipeline"
        S1["ConvertTorchToStablehlo"]
        S2["ChloLegalizeToStablehlo"]
        S3["StablehloCanonicalizeDynamism"]
        StablehloOut["stablehlo.dot_general<br/>stablehlo.convolution<br/>chlo.broadcast_add"]
    end
    
    Input --> L1
    L1 --> L2
    L2 --> L3
    L3 --> L4
    L4 --> L5
    L5 --> LinalgOut
    
    Input --> T1
    T1 --> T2
    T2 --> T3
    T3 --> TosaOut
    
    Input --> S1
    S1 --> S2
    S2 --> S3
    S3 --> StablehloOut
```

Sources: [lib/Dialect/TorchConversion/Transforms/Passes.cpp:69-194](), [include/torch-mlir/Conversion/Passes.td:19-176]()

## Conversion Pattern Organization

Each conversion pass is implemented using MLIR's dialect conversion infrastructure with `OpConversionPattern` templates. The patterns are organized by operation category:

### Pattern Class Hierarchy

Conversion pattern templates used across backends:

```mermaid
graph TD
    Base["OpConversionPattern<AtenOpT>"]
    
    subgraph "Linalg Patterns"
        L1["ConvertAtenMmOp"]
        L2["ConvertAtenMatmulOp"]
        L3["ConvertAtenConvolutionOp"]
        L4["ConvertAtenMaxPool2dOp"]
        L5["ConvertAtenViewOp"]
    end
    
    subgraph "TOSA Patterns"
        T1["ConvertAtenUnaryOp<AtenOp, TosaOp>"]
        T2["ConvertAtenBinaryOp<AtenOp, TosaOp>"]
        T3["ConvertAtenAddSubOp<AtenOp, TosaOp>"]
        T4["ConvertAtenMulOp"]
        T5["ConvertAtenCompareOp<AtenOp>"]
    end
    
    subgraph "StableHLO Patterns"
        S1["ConvertAtenUnaryOp<AtenOpT, StablehloOpT>"]
        S2["ConvertAtenBinaryBroadcastOp<AtenOpT, ChloOpT>"]
        S3["ConvertAtenAddSubOp<AtenOpT, ChloOpT>"]
        S4["ConvertAtenMulDivOp<AtenOpT, ChloOpT>"]
        S5["ConvertAtenCompareOp<AtenOpT>"]
    end
    
    Base --> L1
    Base --> L2
    Base --> L3
    Base --> L4
    Base --> L5
    
    Base --> T1
    Base --> T2
    Base --> T3
    Base --> T4
    Base --> T5
    
    Base --> S1
    Base --> S2
    Base --> S3
    Base --> S4
    Base --> S5
```

Sources: [lib/Conversion/TorchToLinalg/Linear.cpp:73-205](), [lib/Conversion/TorchToTosa/TorchToTosa.cpp:261-747](), [lib/Conversion/TorchToStablehlo/Basic.cpp:134-605]()

## Conversion Pass Implementation Details

### Common Pattern Infrastructure

All conversion passes use a shared pattern infrastructure based on MLIR's `OpConversionPattern`. Key utilities include:

| Utility Function | Purpose | Used By |
|-----------------|---------|---------|
| `verifyLinalgCompatibleTypes` | Validates tensor types for conversion | Linalg conversions |
| `getTypeConverter()->convertType()` | Converts Torch types to backend types | All conversions |
| `getTensorSizes()` | Extracts dynamic dimensions | All conversions |
| `createZeroInitTensor()` | Creates zero-initialized output tensors | Linalg conversions |

Sources: [lib/Conversion/TorchToLinalg/Linear.cpp:73-94](), [lib/Conversion/Utils/Utils.cpp]()

### Example: Matrix Multiplication Patterns

Matrix multiplication lowering across backends:

```mermaid
graph LR
    Input["aten.mm<br/>aten.matmul<br/>aten.linear"]
    
    subgraph "Linalg"
        LCheck["Rank validation<br/>verifyLinalgCompatibleTypes"]
        LQuant["Quantization check<br/>getZeroPoint"]
        LOp["linalg.matmul<br/>linalg.quantized_matmul"]
    end
    
    subgraph "TOSA"
        TReshape["Reshape handling<br/>broadcast dimensions"]
        TOp["tosa.matmul<br/>tosa.fully_connected"]
    end
    
    subgraph "StableHLO"
        SBcast["Broadcast ranks<br/>broadcastRanks"]
        SOp["stablehlo.dot_general"]
    end
    
    Input --> LCheck
    LCheck --> LQuant
    LQuant --> LOp
    
    Input --> TReshape
    TReshape --> TOp
    
    Input --> SBcast
    SBcast --> SOp
```

Sources: [lib/Conversion/TorchToLinalg/Linear.cpp:73-205](), [lib/Conversion/TorchToTosa/TorchToTosa.cpp](), [lib/Conversion/TorchToStablehlo/Linear.cpp]()

### Linalg-on-Tensors Conversion Organization

The Linalg conversion is split across multiple specialized files:

| File | Operations Covered | Key Patterns |
|------|-------------------|-------------|
| `Linear.cpp` | Matrix operations, convolutions | `ConvertAtenMmOp`, `ConvertAtenMatmulOp`, `ConvertAtenConvolutionOp` |
| `DataMovement.cpp` | Slicing, indexing, reshaping | `ConvertAtenSliceTensorOp`, `ConvertAtenViewOp`, `ConvertAtenTransposeIntOp` |
| `Pooling.cpp` | Pooling operations | `ConvertAtenMaxPool2dOp`, `ConvertAtenAvgPool2dOp`, `ConvertAtenAdaptiveAvgPool2dOp` |
| `Reduction.cpp` | Reduction operations | `ConvertAtenSumOp`, `ConvertAtenMaxDimOp`, `ConvertAtenMinDimOp` |
| `IndirectDataMovement.cpp` | Gather/scatter operations | `ConvertAtenGatherOp`, `ConvertAtenScatterOp`, `ConvertAtenIndexSelectOp` |

Sources: [lib/Conversion/TorchToLinalg/Linear.cpp:1-8](), [lib/Conversion/TorchToLinalg/DataMovement.cpp:1-8](), [lib/Conversion/TorchToLinalg/Pooling.cpp:1-8](), [lib/Conversion/TorchToLinalg/Reduction.cpp:1-8](), [lib/Conversion/TorchToLinalg/IndirectDataMovement.cpp:1-8]()

### TOSA Conversion Organization

TOSA conversions use templated patterns for common operation types:

#### Unary and Binary Operation Templates

Template classes for systematic operation conversion:

```mermaid
graph TD
    subgraph "Unary Templates"
        U1["ConvertAtenUnaryPromoteToFPOp<AtenOpT, TosaOpT>"]
        U2["ConvertAtenUnaryOp<AtenOpT, TosaOpT>"]
        UExamples["Examples:<br/>aten.tanh → tosa.tanh<br/>aten.sigmoid → tosa.sigmoid<br/>aten.exp → tosa.exp"]
    end
    
    subgraph "Binary Templates"
        B1["ConvertAtenBinaryOp<AtenOpT, TosaOpT>"]
        B2["ConvertAtenAddSubOp<AtenOpT, TosaOpT>"]
        B3["ConvertAtenMulOp<AtenOpT>"]
        B4["ConvertAtenCompareOp<AtenOpT>"]
        BExamples["Examples:<br/>aten.add → tosa.add + tosa.mul<br/>aten.mul → tosa.mul<br/>aten.gt → tosa.greater"]
    end
    
    subgraph "Utilities"
        Util1["torchScalarToTosaTensor"]
        Util2["torchAlphaToTosaTensor"]
        Util3["tosaCastTensorToType"]
    end
    
    U1 --> UExamples
    U2 --> UExamples
    
    B1 --> BExamples
    B2 --> BExamples
    B2 --> Util2
    B3 --> BExamples
    B4 --> BExamples
    
    B1 --> Util1
    B2 --> Util1
    B1 --> Util3
```

Sources: [lib/Conversion/TorchToTosa/TorchToTosa.cpp:261-813](), [lib/Conversion/TorchToTosa/TosaLegalizeUtils.cpp:398-507]()

#### TOSA-Specific Utilities

Key utility functions for TOSA conversion:

| Function | Purpose | Location |
|----------|---------|----------|
| `torchScalarToTosaTensor` | Converts Torch scalar values to TOSA constant tensors | [TorchToTosa.cpp:398-481]() |
| `buildRescale` | Creates TOSA rescale operations for quantization | [TosaLegalizeUtils.cpp:38-81]() |
| `tosaCastTensorToType` | Safe type casting with TOSA compatibility checks | [TosaLegalizeUtils.cpp:312-400]() |
| `getZerosLikeTensor` | Creates zero-initialized tensors | [TosaLegalizeUtils.cpp:126-143]() |

Sources: [lib/Conversion/TorchToTosa/TorchToTosa.cpp:398-507](), [lib/Conversion/TorchToTosa/TosaLegalizeUtils.cpp:21-400]()

### StableHLO Conversion Organization

StableHLO conversions are organized by operation category:

| File | Operation Category | Example Patterns |
|------|-------------------|------------------|
| `Basic.cpp` | Unary/binary/comparison ops | `ConvertAtenUnaryOp`, `ConvertAtenBinaryBroadcastOp`, `ConvertAtenCompareOp` |
| `Linear.cpp` | Matrix operations | `ConvertAtenMatmulOp`, `ConvertAtenMmOp`, `ConvertAtenLinearOp` |
| `Pooling.cpp` | Pooling operations | `ConvertAtenMaxPool2dOp`, `ConvertAtenAvgPool2dOp` |
| `ViewLike.cpp` | Shape manipulation | `ConvertAtenViewOp`, `ConvertAtenReshapeOp`, `ConvertAtenTransposeOp` |
| `GatherScatter.cpp` | Index operations | `ConvertAtenGatherOp`, `ConvertAtenScatterOp`, `ConvertAtenIndexSelectOp` |
| `Reduction.cpp` | Reduction operations | `ConvertAtenSumOp`, `ConvertAtenMaxOp`, `ConvertAtenMinOp` |

Sources: [lib/Conversion/TorchToStablehlo/Basic.cpp:1-10](), [lib/Conversion/TorchToStablehlo/Linear.cpp:1-10](), [lib/Conversion/TorchToStablehlo/Pooling.cpp:1-10](), [lib/Conversion/TorchToStablehlo/ViewLike.cpp:1-10](), [lib/Conversion/TorchToStablehlo/GatherScatter.cpp:1-10](), [lib/Conversion/TorchToStablehlo/Reduction.cpp:1-10]()

#### StableHLO Broadcasting and Type Promotion

StableHLO uses Chlo (Client HLO) for broadcasting:

```mermaid
graph LR
    Input["Torch binary op<br/>aten.add, aten.mul, etc."]
    
    Check["broadcastRanks<br/>Ensure compatible ranks"]
    Promote["hlo::promoteType<br/>Unify element types"]
    
    subgraph "Chlo Operations"
        ChloOp["chlo.broadcast_add<br/>chlo.broadcast_mul<br/>chlo.broadcast_compare"]
    end
    
    Lower["ChloLegalizeToStablehlo"]
    
    subgraph "StableHLO Operations"
        StablehloOp["stablehlo.add<br/>stablehlo.multiply<br/>stablehlo.compare"]
    end
    
    Input --> Check
    Check --> Promote
    Promote --> ChloOp
    ChloOp --> Lower
    Lower --> StablehloOp
```

Sources: [lib/Conversion/TorchToStablehlo/Basic.cpp:36-62](), [lib/Conversion/TorchToStablehlo/Basic.cpp:318-401](), [lib/Conversion/TorchToStablehlo/StablehloLegalizeUtils.cpp]()

## Operation Coverage Examples

### Elementwise Operations

Example elementwise operation conversions across backends:

| Torch Operation | Linalg | TOSA | StableHLO |
|----------------|--------|------|-----------|
| `aten.tanh` | `linalg.generic` with `math.tanh` | `tosa.tanh` | `stablehlo.tanh` |
| `aten.sigmoid` | `linalg.generic` with sigmoid formula | `tosa.sigmoid` | `stablehlo.logistic` |
| `aten.relu` | `linalg.generic` with `arith.maximumf` | `tosa.clamp` | `stablehlo.maximum` |
| `aten.exp` | `linalg.generic` with `math.exp` | `tosa.exp` | `stablehlo.exponential` |
| `aten.add` | `linalg.generic` with `arith.addf` | `tosa.add` | `chlo.broadcast_add` |
| `aten.mul` | `linalg.generic` with `arith.mulf` | `tosa.mul` | `chlo.broadcast_multiply` |

Sources: [test/Conversion/TorchToTosa/basic.mlir:3-257](), [lib/Conversion/TorchToLinalg](), [lib/Conversion/TorchToStablehlo/Basic.cpp:134-220]()

### Convolution Operations

Convolution lowering strategies:

| Aspect | Linalg Approach | TOSA Approach | StableHLO Approach |
|--------|----------------|---------------|-------------------|
| **Layout Conversion** | Direct NCHW/NHWC handling | Requires transpose to NHWC | Uses native HLO layout |
| **Padding** | `tensor.pad` operation | Explicit padding in `tosa.conv2d` | Padding attribute in `stablehlo.convolution` |
| **Dilation** | Attribute on `linalg.conv_*` | Attribute on `tosa.conv2d` | Window dilation in `stablehlo.convolution` |
| **Groups** | Handled via reshape/slice | Handled via weight transform | Native group convolution support |
| **Result** | `linalg.conv_2d_nchw_fchw` | `tosa.conv2d` (after transpose) | `stablehlo.convolution` |

Sources: [lib/Conversion/TorchToLinalg/Linear.cpp](), [lib/Conversion/TorchToTosa/TorchToTosa.cpp](), [lib/Conversion/TorchToStablehlo/Linear.cpp]()

### Pooling Operations

Pooling operation patterns:

```mermaid
graph TD
    Input["aten.max_pool2d<br/>aten.avg_pool2d"]
    
    subgraph "Linalg Path"
        L1["Compute padding<br/>getOutputDimForPoolOps"]
        L2["Pad input tensor<br/>padInputTensor"]
        L3["linalg.pooling_nchw_max<br/>linalg.pooling_nchw_sum"]
        L4["Optional: divide for avg"]
    end
    
    subgraph "TOSA Path"
        T1["Transpose NCHW→NHWC"]
        T2["tosa.max_pool2d<br/>tosa.avg_pool2d"]
        T3["Transpose NHWC→NCHW"]
    end
    
    subgraph "StableHLO Path"
        S1["Create window config"]
        S2["stablehlo.reduce_window<br/>with max/sum computation"]
    end
    
    Input --> L1
    L1 --> L2
    L2 --> L3
    L3 --> L4
    
    Input --> T1
    T1 --> T2
    T2 --> T3
    
    Input --> S1
    S1 --> S2
```

Sources: [lib/Conversion/TorchToLinalg/Pooling.cpp:149-214](), [lib/Conversion/TorchToTosa/TorchToTosa.cpp](), [lib/Conversion/TorchToStablehlo/Pooling.cpp]()

## Specialized Conversion Utilities

### Quantization Support

Quantization handling in different backends:

| Backend | Quantization Strategy | Key Functions |
|---------|----------------------|---------------|
| Linalg | `linalg.quantized_matmul`, `linalg.quantized_batch_matmul` | `getZeroPoint()`, `signShift()` |
| TOSA | `tosa.rescale` for requantization | `buildRescale()`, `buildRescaleToInt32()` |
| StableHLO | Manual dequant/quant with rescale | Limited direct support |

Sources: [lib/Conversion/TorchToLinalg/Linear.cpp:31-50](), [lib/Conversion/TorchToTosa/TosaLegalizeUtils.cpp:38-94]()

### Reduction Operations

Reduction pattern implementation across backends:

```mermaid
graph LR
    Input["aten.sum.dim_IntList<br/>aten.mean.dim<br/>aten.max.dim"]
    
    subgraph "Linalg"
        L1["Create init tensor<br/>createZeroInitTensor"]
        L2["linalg.reduce<br/>with reduction body"]
        L3["Optional: reshape<br/>if keepdim=false"]
    end
    
    subgraph "TOSA"
        T1["tosa.reduce_sum<br/>tosa.reduce_max<br/>Loop over dims"]
        T2["Optional: reshape<br/>and rescale"]
    end
    
    subgraph "StableHLO"
        S1["Create initial value<br/>createInitialValueForReduceOp"]
        S2["stablehlo.reduce<br/>with region computation"]
    end
    
    Input --> L1
    L1 --> L2
    L2 --> L3
    
    Input --> T1
    T1 --> T2
    
    Input --> S1
    S1 --> S2
```

Sources: [lib/Conversion/TorchToLinalg/Reduction.cpp:29-122](), [lib/Conversion/TorchToTosa/TorchToTosa.cpp](), [lib/Conversion/TorchToStablehlo/Reduction.cpp:44-112]()

## Type Conversion Infrastructure

### Backend Type Conversion Flow

Type conversion in the conversion pipelines:

```mermaid
graph TD
    subgraph "Torch Types"
        T1["!torch.vtensor<[?,?,?],f32>"]
        T2["!torch.int"]
        T3["!torch.float"]
        T4["!torch.bool"]
    end
    
    subgraph "Type Converter"
        TC["TorchConversion::TypeConverter"]
        TCFunc["convertType()"]
    end
    
    subgraph "Backend Types"
        B1["tensor<?x?x?xf32>"]
        B2["i64 / index"]
        B3["f64 / f32"]
        B4["i1"]
    end
    
    subgraph "Function Conversion"
        FC1["FuncBackendTypeConversionPass"]
        FC2["FinalizingBackendTypeConversionPass"]
    end
    
    T1 --> TC
    T2 --> TC
    T3 --> TC
    T4 --> TC
    
    TC --> TCFunc
    TCFunc --> B1
    TCFunc --> B2
    TCFunc --> B3
    TCFunc --> B4
    
    TC --> FC1
    FC1 --> FC2
```

Sources: [include/torch-mlir/Dialect/TorchConversion/Transforms/Passes.td:15-57](), [lib/Dialect/TorchConversion/Transforms/BackendTypeConversion.cpp]()

### Materialization Functions

Type materialization during conversion:

| Materialization Type | Purpose | Example |
|---------------------|---------|---------|
| `materializeSourceConversion` | Converts from backend type back to Torch type | `torch_c.from_builtin_tensor` |
| `materializeTargetConversion` | Converts from Torch type to backend type | `torch_c.to_builtin_tensor` |
| `materializeArgumentConversion` | Converts function arguments during signature rewrite | Used in `FuncBackendTypeConversionPass` |

Sources: [lib/Dialect/TorchConversion/Transforms/BackendTypeConversion.cpp]()

## Backend Contract Verification

Each backend defines a specific contract that the converted IR must satisfy:

### Verification Architecture

Backend contract verification process:

```mermaid
graph TD
    Input["Converted IR<br/>After conversion passes"]
    
    subgraph "Verification Components"
        TC["TypeConverter<br/>Backend-specific type conversion rules"]
        CT["ConversionTarget<br/>Legal operations and dialects"]
        Check["applyFullConversion<br/>Verify all ops are legal"]
    end
    
    subgraph "Linalg Contract"
        LC1["Legal: Linalg, Tensor, Arith, SCF, Math"]
        LC2["All types must be builtin types"]
        LC3["No Torch dialect operations"]
    end
    
    subgraph "TOSA Contract"
        TC1["Legal: TOSA, Tensor, Arith"]
        TC2["Limited tensor operations allowed"]
        TC3["Specific arith ops: ExtSI, Constant, IndexCast"]
    end
    
    subgraph "StableHLO Contract"
        SC1["Legal: StableHLO, Chlo, Tensor, Arith"]
        SC2["Shape operations allowed"]
        SC3["All tensor types must have known element type"]
    end
    
    Input --> TC
    Input --> CT
    TC --> Check
    CT --> Check
    
    Check --> LC1
    Check --> LC2
    Check --> LC3
    
    Check --> TC1
    Check --> TC2
    Check --> TC3
    
    Check --> SC1
    Check --> SC2
    Check --> SC3
```

Sources: [lib/Dialect/TorchConversion/Transforms/VerifyLinalgOnTensorsBackendContract.cpp](), [lib/Dialect/TorchConversion/Transforms/VerifyTosaBackendContract.cpp:24-66](), [lib/Dialect/TorchConversion/Transforms/VerifyStablehloBackendContract.cpp]()

### Common Verification Failures

Typical issues caught by backend verification:

| Issue | Backend | Cause |
|-------|---------|-------|
| Unconverted Torch ops | All | Missing conversion pattern for operation |
| Type mismatch | All | Incorrect type converter configuration |
| Illegal dialect operations | TOSA | Operation not in TOSA spec (e.g., complex `tensor.extract_slice`) |
| Dynamic shapes | StableHLO (with `enableStaticShape`) | Shape inference incomplete |
| Quantization artifacts | TOSA | Incorrect `tosa.rescale` insertion |

Sources: [lib/Dialect/TorchConversion/Transforms/VerifyLinalgOnTensorsBackendContract.cpp](), [lib/Dialect/TorchConversion/Transforms/VerifyTosaBackendContract.cpp:24-66](), [lib/Dialect/TorchConversion/Transforms/VerifyStablehloBackendContract.cpp]()

## Integration with Overall System

The conversion pipelines integrate with the broader torch-mlir system through several key registration points:

### Registration Architecture

```mermaid
graph TD
    subgraph "Top-Level Registration"
        A["registerAllPasses"]
        B["registerTorchConversionPasses"] 
        C["registerConversionPasses"]
    end
    
    subgraph "Pipeline Registration"
        D["torch-backend-to-linalg-on-tensors-backend-pipeline"]
        E["torch-backend-to-tosa-backend-pipeline"]
        F["torch-backend-to-stablehlo-backend-pipeline"]
    end
    
    subgraph "Pass Registration"
        G["TorchConversionPassIncGen"]
        H["ConversionPassIncGen"]
    end
    
    A --> B
    A --> C
    B --> D
    B --> E
    B --> F
    C --> G
    C --> H
```

Sources: [lib/InitAll.cpp:67-86](), [lib/Dialect/TorchConversion/Transforms/Passes.cpp:47-66]()

The conversion pipelines serve as the critical bridge between the frontend import systems and the backend execution environments, providing a systematic and verifiable path for lowering high-level Torch operations to efficient backend representations.

---

