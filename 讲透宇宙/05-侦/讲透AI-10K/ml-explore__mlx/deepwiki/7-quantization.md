<!-- source: DeepWiki mcp.deepwiki.com · repo ml-explore/mlx · page 7 Quantization · fetched 2026-11-19 -->

# Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mlx/backend/metal/kernels/fp_quantized.h](mlx/backend/metal/kernels/fp_quantized.h)
- [mlx/backend/metal/kernels/fp_quantized.metal](mlx/backend/metal/kernels/fp_quantized.metal)
- [mlx/backend/metal/kernels/fp_quantized_nax.h](mlx/backend/metal/kernels/fp_quantized_nax.h)
- [mlx/backend/metal/kernels/quantized.h](mlx/backend/metal/kernels/quantized.h)
- [mlx/backend/metal/kernels/quantized.metal](mlx/backend/metal/kernels/quantized.metal)
- [mlx/backend/metal/kernels/quantized_nax.h](mlx/backend/metal/kernels/quantized_nax.h)
- [mlx/backend/metal/quantized.cpp](mlx/backend/metal/quantized.cpp)
- [python/tests/test_quantized.py](python/tests/test_quantized.py)

</details>



Quantization reduces the precision of neural network weights to decrease memory usage and accelerate inference. MLX provides a flexible quantization system supporting multiple bit widths (2, 3, 4, 5, 6, 8 bits) and quantization modes (affine, MXFP4, MXFP8, NVFP4). The system is designed for efficient matrix multiplication with quantized weights while maintaining reasonable accuracy across different hardware backends.

For neural network layer integration, see [Neural Network Module (mlx.nn)](#6). For the underlying primitive system, see [Primitives System and Backend Dispatch](#2.3).

## Quantization API and Modes

The quantization system exposes three primary operations: `quantize()` converts full-precision weights to quantized format, `dequantize()` reconstructs approximate full-precision values, and `quantized_matmul()` performs efficient matrix multiplication using quantized weights.

```mermaid
graph TB
    subgraph "Quantization Modes"
        Affine["Affine Mode<br/>(default)"]
        MXFP4["MXFP4 Mode<br/>(microscaling FP4)"]
        MXFP8["MXFP8 Mode<br/>(microscaling FP8)"]
        NVFP4["NVFP4 Mode<br/>(NVIDIA FP4)"]
    end
    
    subgraph "Affine Parameters"
        AffineGS["Group Size: 32, 64, 128"]
        AffineBits["Bits: 2, 3, 4, 5, 6, 8"]
        AffineOutputs["Outputs: w_q, scales, biases"]
    end
    
    subgraph "MXFP4 Parameters"
        MXFP4GS["Group Size: 32 (fixed)"]
        MXFP4Bits["Bits: 4 (fixed)"]
        MXFP4Outputs["Outputs: w_q, scales"]
    end
    
    subgraph "MXFP8 Parameters"
        MXFP8GS["Group Size: 32 (fixed)"]
        MXFP8Bits["Bits: 8 (fixed)"]
        MXFP8Outputs["Outputs: w_q, scales"]
    end
    
    subgraph "NVFP4 Parameters"
        NVFP4GS["Group Size: 16 (fixed)"]
        NVFP4Bits["Bits: 4 (fixed)"]
        NVFP4Outputs["Outputs: w_q, scales"]
    end
    
    Affine --> AffineGS
    Affine --> AffineBits
    Affine --> AffineOutputs
    
    MXFP4 --> MXFP4GS
    MXFP4 --> MXFP4Bits
    MXFP4 --> MXFP4Outputs
    
    MXFP8 --> MXFP8GS
    MXFP8 --> MXFP8Bits
    MXFP8 --> MXFP8Outputs
    
    NVFP4 --> NVFP4GS
    NVFP4 --> NVFP4Bits
    NVFP4 --> NVFP4Outputs
```

For detailed API definitions, group size and bit configurations, and layer integration via `to_quantized()`, see [Quantization API and Modes](#7.1).

Sources: [python/tests/test_quantized.py:11-196]()

#### Affine Quantization

Affine quantization is the default mode, providing flexible configuration of group size and bit width. Each group of values shares a common scale and bias.

| Parameter | Valid Values | Default |
|-----------|--------------|---------|
| `group_size` | 32, 64, 128 | 64 |
| `bits` | 2, 3, 4, 5, 6, 8 | 4 |
| Outputs | `w_q`, `scales`, `biases` | - |

Sources: [python/tests/test_quantized.py:11-28](), [mlx/backend/metal/quantized.cpp:31-35]()

#### Microscaling Formats (MXFP4/MXFP8/NVFP4)

Microscaling floating point formats use a shared exponent per group with individual mantissas. NVFP4 (NVIDIA FP4) additionally supports a `global_scale` parameter on compatible backends.

| Mode | Group Size | Bits | Outputs |
|------|------------|------|---------|
| MXFP4 | 32 (fixed) | 4 (fixed) | `w_q`, `scales` |
| MXFP8 | 32 (fixed) | 8 (fixed) | `w_q`, `scales` |
| NVFP4 | 16 (fixed) | 4 (fixed) | `w_q`, `scales` |

Sources: [python/tests/test_quantized.py:54-175]()

## System Architecture

The quantization system consists of primitives that implement quantization, dequantization, and quantized matrix multiplication operations.

```mermaid
graph TB
    subgraph "Python API"
        PyQuantize["mx.quantize()"]
        PyDequantize["mx.dequantize()"]
        PyQMM["mx.quantized_matmul()"]
        PyGatherQMM["mx.gather_qmm()"]
        PyQQMM["mx.qqmm()"]
    end
    
    subgraph "Primitives Layer"
        QuantizePrim["fast::Quantize"]
        QuantizedMatmul["QuantizedMatmul"]
        GatherQMM["GatherQMM"]
        QQMatmul["QQMatmul"]
    end
    
    subgraph "Backend Eval Dispatch"
        MetalEval["Metal Backend Eval"]
        CUDAEval["CUDA Backend Eval"]
    end
    
    PyQuantize --> QuantizePrim
    PyDequantize --> QuantizePrim
    PyQMM --> QuantizedMatmul
    PyGatherQMM --> GatherQMM
    PyQQMM --> QQMatmul
    
    QuantizePrim --> MetalEval
    QuantizedMatmul --> MetalEval
    QQMatmul --> CUDAEval
```

Sources: [mlx/backend/metal/quantized.cpp:20-53]()

### Primitive Classes

The quantization system uses specialized primitive classes to track operations in the computation graph:

| Primitive | Purpose | Implementation (Metal) | Implementation (CUDA) |
|-----------|---------|------------------------|-----------------------|
| `fast::Quantize` | Quantize/dequantize | [mlx/backend/metal/quantized.cpp:20-35]() | [python/tests/test_quantized.py:10-40]() |
| `QuantizedMatmul` | Matmul with quantized weights | [mlx/backend/metal/quantized.cpp:38-52]() | [python/tests/test_quantized.py:43-52]() |
| `GatherQMM` | Indexed quantized matmul | [mlx/backend/metal/quantized.cpp:181-196]() | [python/tests/test_quantized.py:43-52]() |
| `QQMatmul` | Matmul with both inputs quantized | N/A | [python/tests/test_quantized.py:23-41]() |

Sources: [mlx/backend/metal/quantized.cpp:20-83]()

## Metal Backend Implementation

For details on Metal quantized kernels, dispatch logic, NAX optimizations, and template instantiation systems, see [Metal Backend Implementation](#7.2).

The Metal backend implements quantized operations using specialized kernels optimized for Apple Silicon GPUs. It uses a dispatch strategy that selects between matrix-vector (`qmv`), vector-matrix (`qvm`), and matrix-matrix (`qmm`) variants based on problem size and alignment.

### Metal Dispatch Strategy

```mermaid
graph TD
    Start["QuantizedMatmul::eval_gpu()"]
    CheckM["M >= vector_limit?"]
    CheckTranspose["transpose?"]
    CheckK["K == 64 or 128?"]
    
    QMM["qmm_t/n<br/>matrix-matrix"]
    QMV_Quad["qmv_quad<br/>small K optimization"]
    QMV["qmv<br/>standard vector"]
    QVM["qvm<br/>standard vector-matrix"]
    
    Start --> CheckM
    CheckM -->|Yes| QMM
    CheckM -->|No| CheckTranspose
    CheckTranspose -->|Yes| CheckK
    CheckK -->|Yes| QMV_Quad
    CheckK -->|No| QMV
    CheckTranspose -->|No| QVM
```

Sources: [mlx/backend/metal/quantized.cpp:85-143]()

## CUDA Backend Support

For details on CUDA quantization implementations, SM architectures, and cuBLAS integration, see [CUDA Backend Support](#7.3).

The CUDA backend supports quantized operations using a tiered implementation strategy. It leverages Tensor Cores on SM80 (Ampere) and SM90 (Hopper) architectures for high-performance matrix multiplication.

### CUDA Implementation Tiers

| Tier | Hardware | Implementation |
|------|----------|----------------|
| **SM90+** | Hopper | `qmm_sm90` (uses TMA and Hopper-specific instructions) |
| **SM80+** | Ampere | `qmm_sm80` (uses CUTLASS/CuTe Tensor Core abstractions) |
| **Generic** | All | `qmm_naive` and `qmv` (standard CUDA kernels) |

Sources: [python/tests/test_quantized.py:43-53]()

### QQMatmul (Quantized-Quantized Matmul)

On advanced CUDA architectures, MLX supports `QQMatmul` where both inputs are quantized. This requires repacking scales into a specialized tiled layout for Tensor Core consumption.

```mermaid
graph LR
    subgraph "QQMM Input Prep"
        X["x (fp)"] --> QX["quantize_input"]
        W["w (fp)"] --> QW["quantize_input"]
    end
    
    subgraph "Scale Swizzling"
        SX["scales_x"] --> SWZ_X["pad_and_swizzle_scales"]
        SW["scales_w"] --> SWZ_W["pad_and_swizzle_scales"]
    end
    
    subgraph "Kernel Execution"
        SWZ_X --> QQMM["qqmm_impl"]
        SWZ_W --> QQMM
        QX --> QQMM
        QW --> QQMM
    end
```

Sources: [python/tests/test_quantized.py:10-53]()

## Automatic Differentiation Support

Quantized operations support automatic differentiation through VJP (vector-Jacobian product) primitives. Gradients flow through the input and, in affine mode, through the quantization scales and biases.

| Operation | Gradient Support | Notes |
|-----------|------------------|-------|
| `quantized_matmul` | Input gradients (x) | Supported on all backends |
| `quantized_matmul` | Scale/bias gradients | Supported for Affine mode only |
| MXFP4/MXFP8/NVFP4 | Scale gradients | Not supported (raises ValueError) |

Sources: [python/tests/test_quantized.py:81-102]()

---

