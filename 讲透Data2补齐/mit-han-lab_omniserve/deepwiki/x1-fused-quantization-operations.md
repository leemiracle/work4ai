<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/omniserve · extra page Fused Quantization Operations · fetched 2026-11-22 -->

# Fused Quantization Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kernels/csrc/fused.cpp](kernels/csrc/fused.cpp)

</details>



## Purpose and Scope

This document details the fused quantization operations implemented in OmniServe's CUDA kernel optimizations. These operations are critical components of the W4A8KV4 quantization system in QServe, combining multiple computational steps into single operations to reduce memory bandwidth and improve performance. For information about the overall QServe quantization system, see [QServe System](#2.1). For details about the implementation of optimized GEMM operations, see [Quantized GEMM Operations](#3.2.1).

## Overview of Fused Operations

Fused operations combine multiple computational steps into single, optimized CUDA kernels to minimize memory transfers and improve computational efficiency. OmniServe implements several fused operations specifically for quantization and dequantization processes.

```mermaid
flowchart LR
    subgraph "Conventional Approach"
        A1["Quantize"] --> B1["Store to Memory"]
        B1 --> C1["Load from Memory"]
        C1 --> D1["Matrix Operation"]
        D1 --> E1["Store Result to Memory"]
        E1 --> F1["Load from Memory"]
        F1 --> G1["Dequantize"]
    end
    
    subgraph "Fused Operations Approach"
        A2["Fused Quantize"] --> B2["Matrix Operation"]
        B2 --> C2["Fused Dequantize"]
    end
```

Sources: [kernels/csrc/fused.cpp:1-76]()

## Implemented Fused Operations

OmniServe implements four primary fused operations to accelerate quantized inference:

1. **Dequantization with Residual Addition** (`invoke_dequant_add_residual`)
2. **Standalone Dequantization** (`invoke_dequant`)
3. **Standalone Quantization** (`invoke_quant`)
4. **Quantization with Sum Calculation** (`invoke_quant_fuse_sum`)

Each operation has variants that support either uniform scaling (single scale value) or per-token scaling (tensor of scale values).

```mermaid
classDiagram
    class "FusedQuantOperations" {
        invoke_dequant_add_residual(out, input, residual, scale)
        invoke_dequant(out, input, scale)
        invoke_quant(out, input, scale)
        invoke_quant_fuse_sum(out, input, input_sum, scale)
    }
    
    class "ScaleTypes" {
        Uniform: at::Half
        Per-token: torch::Tensor
    }
    
    "FusedQuantOperations" --> "ScaleTypes": supports
```

Sources: [kernels/csrc/fused.cpp:17-49]()

## Operation Details

### Dequantization with Residual Addition

This operation converts quantized values back to their original precision and simultaneously adds a residual connection, which is common in transformer architectures.

```mermaid
flowchart LR
    A["Quantized Input"] --> B["Dequantization"]
    C["Residual"] --> D["Addition"]
    B --> D
    D --> E["Output"]
```

**Function Signatures:**
- `invoke_dequant_add_residual(out, input, residual, scale)` - Using uniform scaling
- `invoke_dequant_add_residual(out, input, residual, scale)` - Using per-token scaling

Sources: [kernels/csrc/fused.cpp:17-27]()

### Standalone Dequantization

Converts quantized values back to their original precision without any additional operations.

```mermaid
flowchart LR
    A["Quantized Input"] --> B["Dequantization"]
    B --> C["Dequantized Output"]
```

**Function Signature:**
- `invoke_dequant(out, input, scale)`

Sources: [kernels/csrc/fused.cpp:29-31]()

### Standalone Quantization

Converts full-precision values to their quantized representation.

```mermaid
flowchart LR
    A["Full-precision Input"] --> B["Quantization"]
    B --> C["Quantized Output"]
```

**Function Signatures:**
- `invoke_quant(out, input, scale)` - Using uniform scaling
- `invoke_quant(out, input, scale)` - Using per-token scaling

Sources: [kernels/csrc/fused.cpp:33-39]()

### Quantization with Sum Calculation

This operation performs quantization while simultaneously calculating the sum of the input values, which can be useful for normalization or other statistical operations.

```mermaid
flowchart LR
    A["Full-precision Input"] --> B["Quantization"]
    A --> C["Sum Calculation"]
    B --> D["Quantized Output"]
    C --> E["Input Sum"]
```

**Function Signatures:**
- `invoke_quant_fuse_sum(out, input, input_sum, scale)` - Using uniform scaling
- `invoke_quant_fuse_sum(out, input, input_sum, scale)` - Using per-token scaling

Sources: [kernels/csrc/fused.cpp:41-49]()

## Integration with OmniServe Architecture

These fused operations are integral to the QServe component of OmniServe, which focuses on W4A8KV4 quantization. The operations are exposed to Python through a PyBind11 module to enable seamless integration with the higher-level PyTorch-based implementation.

```mermaid
flowchart TB
    subgraph "OmniServe Architecture"
        A["PyTorch LLM Model"] --> B["QServe Quantization"]
        B --> C["Optimized CUDA Kernels"]
        C --> D["Fused Quantization Operations"]
        D --> E["Quantized GEMM Operations"]
    end
    
    subgraph "Python Interface"
        F["PyBind11 Module"] --> G["invoke_dequant_add_residual()"]
        F --> H["invoke_dequant()"]
        F --> I["invoke_quant()"]
        F --> J["invoke_quant_fuse_sum()"]
    end
    
    D <--> F
```

Sources: [kernels/csrc/fused.cpp:52-76]()

## Performance Benefits

The fused operations provide several key performance benefits:

| Operation | Memory Transfers (Conventional) | Memory Transfers (Fused) | Performance Gain |
|-----------|--------------------------------|-------------------------|-----------------|
| Dequantization + Residual | 3 transfers (load quant, load residual, store result) | 2 transfers (load inputs, store result) | Reduced memory bandwidth |
| Quantization with Sum | 2 operations (quantize, compute sum) | 1 operation (fused) | Reduced compute time |

Fusing operations minimizes data movement between GPU memory and computing units, which is particularly valuable for memory-bound operations in LLM inference. These optimizations contribute to OmniServe's ability to achieve efficient inference on more cost-effective hardware.

## Implementation Notes

The implementation is based on techniques from vLLM-SmoothQuant and TensorRT-LLM, but with modifications by OmniServe authors to support their W4A8KV4 quantization scheme. The operations are implemented in CUDA C++ and exposed to Python through PyBind11.

Each operation supports tensor shapes with arbitrary leading dimensions, with the last dimension expected to be the hidden size. This flexibility allows the operations to work efficiently with various batch sizes and sequence lengths.

Sources: [kernels/csrc/fused.cpp:1-13]()

---

