<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/fouroversix · page 3 API Reference · fetched 2026-11-22 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/ptq_hf/__main__.py](scripts/ptq_hf/__main__.py)
- [scripts/ptq_hf/evaluators/rtn.py](scripts/ptq_hf/evaluators/rtn.py)
- [scripts/ptq_hf/evaluators/spinquant.py](scripts/ptq_hf/evaluators/spinquant.py)
- [src/fouroversix/__init__.py](src/fouroversix/__init__.py)
- [src/fouroversix/model/__init__.py](src/fouroversix/model/__init__.py)
- [src/fouroversix/model/config.py](src/fouroversix/model/config.py)
- [src/fouroversix/model/quantize.py](src/fouroversix/model/quantize.py)
- [src/fouroversix/quantize/config.py](src/fouroversix/quantize/config.py)
- [src/fouroversix/quantize/cuda/backend.py](src/fouroversix/quantize/cuda/backend.py)

</details>



## Purpose and Scope

This document provides comprehensive reference documentation for the `fouroversix` Python API. It covers the primary user-facing functions for FP4 quantization and computation, along with configuration classes and backend selection options.

The API is organized into three levels of abstraction:
1.  **Model-level**: `quantize_model` for quantizing entire PyTorch models.
2.  **Tensor-level**: `quantize` for quantizing individual tensors into `QuantizedTensor` objects.
3.  **Computation**: `quantized_matmul` for performing matrix multiplication with FP4 data.

For detailed backend implementation information, see [Backend Architecture](#4). For PTQ evaluation workflows, see [PTQ Evaluation System](#5). For installation and setup instructions, see [Getting Started](#2).

**Sources**: [src/fouroversix/__init__.py:1-40](), [README.md:101-184]()

---

## API Overview

The `fouroversix` package provides a layered API that allows users to work at different levels of abstraction. All functions automatically select optimal backends based on available hardware and requested features.

### Main API Functions

| Function | Purpose | Input | Output | Typical Use Case |
| :--- | :--- | :--- | :--- | :--- |
| `quantize_model` | Quantize entire model | PyTorch model + `ModelQuantizationConfig` | Modified model (in-place) | Post-training quantization of LLMs |
| `quantize` | Quantize tensor to FP4 | High-precision tensor + `QuantizationConfig` | `QuantizedTensor` | Custom quantization workflows |
| `quantized_matmul` | Matrix multiplication | Two tensors or `QuantizedTensor`s | High-precision result | Inference/Training with quantized weights |

### Configuration Types

| Type | Purpose | Module |
| :--- | :--- | :--- |
| `ModelQuantizationConfig` | Global configuration for model quantization | `fouroversix.model.config` |
| `QuantizationConfig` | Parameters for individual tensor quantization | `fouroversix.quantize.config` |
| `ScaleRule` | Controls 4/6 adaptive scaling (MSE, static, etc.) | `fouroversix.utils` |
| `RoundStyle` | Controls rounding (Nearest vs. Stochastic) | `fouroversix.utils` |
| `DataType` | Specifies quantization format (NVFP4, BF16, etc.) | `fouroversix.utils` |
| `QuantizeBackend` | Selection of quantization implementation | `fouroversix.utils` |
| `MatmulBackend` | Selection of matrix multiplication implementation | `fouroversix.utils` |

**Sources**: [src/fouroversix/__init__.py:1-40](), [src/fouroversix/model/config.py:17-95](), [src/fouroversix/quantize/config.py:8-43]()

---

## API Architecture

### Function Relationships and Data Flow

```mermaid
graph TB
    subgraph "Model Level API"
        quantize_model_func["quantize_model()<br/>Model Quantization"]
    end
    
    subgraph "Tensor Level API"
        quantize_func["quantize()<br/>Tensor Quantization"]
    end
    
    subgraph "Computation API"
        quantized_matmul_func["quantized_matmul()<br/>Matrix Multiplication"]
    end
    
    subgraph "Input Data"
        PyTorchModel["PyTorch Model<br/>(nn.Module)"]
        TensorBF16["High-Precision Tensor<br/>(BF16/FP16)"]
        TwoTensors["Two Tensors<br/>(M×K, N×K)"]
    end
    
    subgraph "Quantized Representation"
        QT["QuantizedTensor<br/>(values, scale_factors, amax)"]
    end
    
    subgraph "Output"
        QuantModel["Quantized Model<br/>(FourOverSixLinear)"]
        MatMulResult["Matrix Product<br/>(BF16/FP16)"]
    end
    
    PyTorchModel --> quantize_model_func
    TensorBF16 --> quantize_func
    TwoTensors --> quantized_matmul_func
    
    quantize_model_func --> quantize_func
    quantize_model_func --> QuantModel
    
    quantize_func --> QT
    
    QT --> quantized_matmul_func
    quantized_matmul_func --> MatMulResult
```

**Diagram**: API function relationships showing how `quantize_model` internally uses `quantize`, and how `QuantizedTensor` objects feed into `quantized_matmul`.

**Sources**: [src/fouroversix/model/quantize.py:101-128](), [src/fouroversix/quantize/cuda/backend.py:55-93](), [README.md:174-184]()

---

### Code Entity Mapping

```mermaid
graph LR
    subgraph "Python API - model/quantize.py"
        quantize_model_func["quantize_model()"]
        QuantizedModule_class["QuantizedModule"]
    end
    
    subgraph "Python API - quantize/__init__.py"
        quantize_func["quantize()"]
    end
    
    subgraph "Configuration - utils.py"
        ScaleRule_enum["ScaleRule<br/>.mse / .static_6 / .none"]
        RoundStyle_enum["RoundStyle<br/>.nearest / .stochastic"]
        DataType_enum["DataType<br/>.nvfp4 / .bfloat16"]
        Backend_enums["QuantizeBackend / MatmulBackend"]
    end
    
    subgraph "Exported from __init__.py"
        PublicAPI["fouroversix package exports"]
    end
    
    quantize_model_func --> PublicAPI
    quantize_func --> PublicAPI
    ScaleRule_enum --> PublicAPI
    RoundStyle_enum --> PublicAPI
    DataType_enum --> PublicAPI
    Backend_enums --> PublicAPI
    
    quantize_model_func -.->|"replaces modules with"| QuantizedModule_class
```

**Diagram**: Mapping of API functions and types to their source modules, showing the relationship between user-facing exports and implementation modules.

**Sources**: [src/fouroversix/__init__.py:1-40](), [src/fouroversix/model/quantize.py:13-98]()

---

## Quantized Representation

All quantization operations in `fouroversix` produce a `QuantizedTensor` object which encapsulates the components required for the Four Over Six (4/6) method:

### QuantizedTensor Components

| Component | Data Type | Purpose |
| :--- | :--- | :--- |
| `values` | `torch.Tensor` (uint8) | Packed 4-bit mantissa values (E2M1 format). |
| `scale_factors` | `torch.Tensor` | Per-block scale factors (e4m3 format). |
| `amax` | `torch.Tensor` | The absolute maximum value of the original tensor. |

### Block Scale Selection

The behavior of `scale_factors` is determined by the `ScaleRule`:

-   **`ScaleRule.none`**: Single scale per tensor.
-   **`ScaleRule.mse`**: Adaptive 4-bit or 6-bit blocks via MSE optimization (the 4/6 method).
-   **`ScaleRule.static_6`**: Force 6-bit scaling for all blocks (standard NVFP4).

When using the 4/6 method (`mse` rule), the system automatically selects between 4-bit and 6-bit block scaling on a per-block basis to minimize quantization error.

**Sources**: [src/fouroversix/quantize/cuda/backend.py:74-93](), [src/fouroversix/model/config.py:58-59](), [README.md:1-9]()

---

## Backend Selection

The `fouroversix` API automatically selects optimal backends based on available hardware (e.g., Blackwell GPU detection) and requested features.

### Backend Priority Order

**Quantization backends**:
1.  `QuantizeBackend.cuda`: Fastest, supports basic inference options. Requires Blackwell. [src/fouroversix/quantize/cuda/backend.py:10-15]()
2.  `QuantizeBackend.triton`: Full feature support (stochastic rounding, RHT, 2D blocks). Requires Blackwell. [README.md:190-191]()
3.  `QuantizeBackend.pytorch`: Reference implementation for any GPU. [README.md:192-193]()

**Matrix multiplication backends**:
1.  `MatmulBackend.cutlass`: Native FP4 operations on Blackwell.
2.  `MatmulBackend.pytorch`: Reference implementation (dequantize + BF16 matmul).

For detailed backend capabilities, see [Backend Architecture](#4).

**Sources**: [src/fouroversix/model/config.py:44-53](), [README.md:187-195]()

---

## Quick Reference Table

### Function Signatures

| Function | Key Parameters | Returns | See Section |
| :--- | :--- | :--- | :--- |
| `quantize_model(model, config, ...)` | `model`, `ModelQuantizationConfig` | `None` (modifies in-place) | [apply_ptq - Model Quantization](#3.1) |
| `quantize(x, config, ...)` | `x`, `QuantizationConfig` | `QuantizedTensor` | [quantize_to_fp4 - Tensor Quantization](#3.2) |
| `quantized_matmul(a, b)` | `a`, `b` (Tensors or `QuantizedTensor`s) | `torch.Tensor` | [fp4_matmul - Matrix Multiplication](#3.3) |

### Configuration Enums

For detailed information about configuration options, see [Configuration and Parameters](#3.4).

**Sources**: [src/fouroversix/__init__.py:1-40](), [src/fouroversix/model/quantize.py:101-105]()

---

## Usage Patterns

### Pattern 1: Model Quantization

```python
from fouroversix import quantize_model, ModelQuantizationConfig
from transformers import AutoModelForCausalLM

model = AutoModelForCausalLM.from_pretrained("meta-llama/Llama-3.2-1B")

# Standard NVFP4 round-to-nearest quantization
config = ModelQuantizationConfig(scale_rule="static_6")
quantize_model(model, config)
```

### Pattern 2: Tensor Quantization

```python
from fouroversix import quantize, QuantizationConfig
import torch

x = torch.randn(1024, 1024, dtype=torch.bfloat16, device="cuda")

# 4/6 adaptive block scaling (default)
x_quantized = quantize(x)
```

### Pattern 3: Matrix Multiplication

```python
from fouroversix import quantized_matmul

# a and b can be BF16 tensors (quantized internally) or QuantizedTensors
out = quantized_matmul(a, b)
```

**Sources**: [README.md:103-184]()

---

## Detailed API Documentation

For comprehensive documentation of each API function and configuration option, see the following subsections:

- [apply_ptq - Model Quantization](#3.1) — Document the `apply_ptq` (aliased as `quantize_model`) function for quantizing entire models.
- [quantize_to_fp4 - Tensor Quantization](#3.2) — Document the `quantize` function for tensor-level quantization.
- [fp4_matmul - Matrix Multiplication](#3.3) — Document the `quantized_matmul` function.
- [Configuration and Parameters](#3.4) — Explain `ScaleRule`, `DataType`, `RoundStyle`, and `ModuleQuantizationConfig`.

**Sources**: [src/fouroversix/__init__.py:1-40](), [src/fouroversix/model/config.py:17-95]()

---

