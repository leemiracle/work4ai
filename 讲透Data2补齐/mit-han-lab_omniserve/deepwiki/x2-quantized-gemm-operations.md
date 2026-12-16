<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/omniserve · extra page Quantized GEMM Operations · fetched 2026-11-22 -->

# Quantized GEMM Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kernels/csrc/qgemm/w8a8/w8a8_gemm_cuda.cu](kernels/csrc/qgemm/w8a8/w8a8_gemm_cuda.cu)
- [kernels/csrc/qgemm/w8a8/w8a8_gemm_cuda.h](kernels/csrc/qgemm/w8a8/w8a8_gemm_cuda.h)

</details>



This page documents the implementation of 8-bit Weight, 8-bit Activation (W8A8) quantized General Matrix Multiplication (GEMM) operations in the OmniServe codebase. These operations are a critical component of the QServe quantization system that enables efficient LLM serving. For information about 4-bit quantization or other fused operations, see [Fused Quantization Operations](#3.2.2).

## Purpose and Overview

W8A8 GEMM operations provide efficient matrix multiplication for integer quantized weights and activations, significantly reducing memory bandwidth requirements and computation costs compared to floating-point operations. In OmniServe, these operations serve as the computational foundation for linear layers in quantized LLMs.

```mermaid
flowchart TD
    subgraph "QServe Component"
        direction LR
        QServePipeline["QServe Pipeline"]
        W8A8GEMM["W8A8 GEMM Operations"]
        W4A8GEMM["W4A8 GEMM Operations"]
        FusedOps["Fused Operations"]
        
        QServePipeline --> W8A8GEMM
        QServePipeline --> W4A8GEMM
        QServePipeline --> FusedOps
    end
    
    ModelLayers["Quantized LLM Layers"] --> QServePipeline
    QServePipeline --> InferenceResults["Inference Results"]
    
    subgraph "W8A8 GEMM Implementation"
        W8A8Kernel["w8a8_gemm_forward_cuda"]
        CUDAOptimizations["CUDA Optimizations"]
        TensorCores["Tensor Core Utilization"]
        
        W8A8Kernel --> CUDAOptimizations
        W8A8Kernel --> TensorCores
    end
    
    W8A8GEMM --> W8A8Kernel
```

Sources: [kernels/csrc/qgemm/w8a8/w8a8_gemm_cuda.h:1-18](), [kernels/csrc/qgemm/w8a8/w8a8_gemm_cuda.cu:536-583]()

## Implementation Architecture

The W8A8 GEMM operation is implemented as a highly optimized CUDA kernel that performs matrix multiplication between quantized input features (activations) and quantized weights. The implementation includes special handling for quantization scales to maintain numerical precision.

```mermaid
flowchart TD
    subgraph "W8A8 GEMM Data Flow"
        direction LR
        InputFeatures["Input Features (int8)"]
        Weights["Weights (int8)"]
        WeightScales["Weight Scales (half2)"]
        ActivationScales["Activation Scales (half)"]
        GEMMKernel["GEMM Kernel Execution"]
        OutputFeatures["Output Features (half)"]
        
        InputFeatures --> GEMMKernel
        Weights --> GEMMKernel
        WeightScales --> GEMMKernel
        ActivationScales --> GEMMKernel
        GEMMKernel --> OutputFeatures
    end
    
    subgraph "GEMM Kernel Internals"
        direction TB
        GlobalToShared["Global to Shared Memory Transfer"]
        SharedToReg["Shared to Register Transfer"]
        MatrixMultiply["Matrix Multiply (MMA)"]
        ScaleResults["Scale and Convert Results"]
        
        GlobalToShared --> SharedToReg
        SharedToReg --> MatrixMultiply
        MatrixMultiply --> ScaleResults
    end
    
    GEMMKernel --> GlobalToShared
```

Sources: [kernels/csrc/qgemm/w8a8/w8a8_gemm_cuda.cu:536-558]()

## Key Components

### Core Function Interface

The core interface is defined in `w8a8_gemm_forward_cuda` which takes the following parameters:

- `_in_feats`: Input features tensor (int8)
- `_kernel`: Weight tensor (int8)
- `_wscales`: Weight scales tensor (half2)
- `_ascales`: Activation scales tensor (half)
- `_out_feats`: Output features tensor (half)

This function is responsible for configuring and launching the appropriate CUDA kernel based on input dimensions.

Sources: [kernels/csrc/qgemm/w8a8/w8a8_gemm_cuda.cu:536-583]()

### Kernel Configuration and Launching

The implementation dynamically selects kernel configurations based on input dimensions to optimize performance:

| Input Features Size | CTA_M | CTA_N | CTA_K | WARP_M | WARP_N | WARP_K | STAGES |
|---------------------|-------|-------|-------|--------|--------|--------|--------|
| > 128               | 128   | 256   | 64    | 128    | 32     | 64     | 3      |
| ≤ 128               | 64    | 64    | 64    | 32     | 32     | 64     | 6      |

Where:
- CTA_M/N/K: Dimensions of the Cooperative Thread Array (CTA) tile
- WARP_M/N/K: Dimensions of the warp-level tile
- STAGES: Number of pipeline stages for memory loading and computation overlap

Sources: [kernels/csrc/qgemm/w8a8/w8a8_gemm_cuda.cu:559-580]()

## CUDA Kernel Optimizations

### Tiled Execution Model

The GEMM kernel implements a tiled execution model to maximize data reuse in the GPU memory hierarchy:

```mermaid
flowchart TD
    subgraph "GEMM Tiled Execution"
        direction TB
        GlobalMemory["Global Memory (A, B matrices)"]
        SMem["Shared Memory Tiles"]
        Registers["Register Fragments"]
        ComputeUnits["Matrix Multiply Units"]
        
        GlobalMemory -->|"Load with cp.async"| SMem
        SMem -->|"Load with ldmatrix"| Registers
        Registers --> ComputeUnits
        ComputeUnits -->|"Accumulate"| Registers
    end
    
    subgraph "Tile Dimensions"
        direction LR
        CTATile["CTA Tile (CTA_M × CTA_N × CTA_K)"]
        WarpTile["Warp Tile (WARP_M × WARP_N × WARP_K)"]
        IntrinsicTile["MMA Intrinsic (INTRIN_M × INTRIN_N × INTRIN_K)"]
        
        CTATile --> WarpTile
        WarpTile --> IntrinsicTile
    end
```

Sources: [kernels/csrc/qgemm/w8a8/w8a8_gemm_cuda.cu:19-29](), [kernels/csrc/qgemm/w8a8/w8a8_gemm_cuda.cu:272-534]()

### Memory Access Optimizations

The implementation includes several memory access optimizations:

1. **Pipelined Data Loading**: Uses CUDA's asynchronous copy (`cp.async`) when available to overlap memory transfers with computation across multiple stages.
2. **Shared Memory Layout**: Carefully designed shared memory layout with optional padding to avoid bank conflicts.
3. **Memory Swizzling**: Address shuffling to improve memory access patterns and reduce bank conflicts.

Sources: [kernels/csrc/qgemm/w8a8/w8a8_gemm_cuda.cu:120-232]()

### Matrix Multiplication Intrinsics

The kernel leverages CUDA's matrix multiplication assembly instructions for efficient computation:

1. **Data Loading**: Uses `ldmatrix` instructions to efficiently load data from shared memory to registers.
2. **Computation**: Uses `mma.sync.aligned.m16n8k32` instructions to perform matrix multiplication operations directly with tensor cores.

Sources: [kernels/csrc/qgemm/w8a8/w8a8_gemm_cuda.cu:95-117](), [kernels/csrc/qgemm/w8a8/w8a8_gemm_cuda.cu:134-150]()

## Quantization Handling

The implementation includes special handling for quantization scales:

1. Integer matrix multiplication is performed on the quantized values.
2. Results are then scaled using the weight scales and activation scales:
   ```
   output = (int_result * weight_scale * activation_scale)
   ```
3. The final output is converted to half-precision (FP16) format.

This approach maintains computational efficiency while preserving numerical accuracy.

Sources: [kernels/csrc/qgemm/w8a8/w8a8_gemm_cuda.cu:519-530]()

## Integration with OmniServe

The W8A8 GEMM operations are a fundamental building block for the QServe component in OmniServe. These operations enable efficient execution of LLM linear layers (which dominate computational costs) with quantized weights and activations, significantly reducing memory bandwidth requirements and accelerating inference.

```mermaid
flowchart LR
    subgraph "OmniServe Pipeline"
        direction TB
        ModelInputs["Model Inputs"]
        QuantizedWeights["Quantized Weights (W8A8)"]
        QuantizedActivations["Quantized Activations (A8)"]
        W8A8GEMM["w8a8_gemm_forward_cuda"]
        NextLayerActivations["Next Layer Activations"]
        
        ModelInputs --> QuantizedActivations
        QuantizedActivations --> W8A8GEMM
        QuantizedWeights --> W8A8GEMM
        W8A8GEMM --> NextLayerActivations
    end
    
    subgraph "W8A8 GEMM Implementation Details"
        Tensors["Input/Weight Tensors"]
        Scales["Quantization Scales"]
        CUDAKernel["CUDA Kernel"]
        OutputTensor["Output Tensor"]
        
        Tensors --> CUDAKernel
        Scales --> CUDAKernel
        CUDAKernel --> OutputTensor
    end
    
    W8A8GEMM --> Tensors
```

Sources: [kernels/csrc/qgemm/w8a8/w8a8_gemm_cuda.h:1-18](), [kernels/csrc/qgemm/w8a8/w8a8_gemm_cuda.cu:536-583]()

---

