<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/fouroversix · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [scripts/ptq_hf/__main__.py](scripts/ptq_hf/__main__.py)
- [scripts/ptq_hf/evaluators/rtn.py](scripts/ptq_hf/evaluators/rtn.py)
- [scripts/ptq_hf/evaluators/spinquant.py](scripts/ptq_hf/evaluators/spinquant.py)
- [src/fouroversix/__init__.py](src/fouroversix/__init__.py)
- [src/fouroversix/model/__init__.py](src/fouroversix/model/__init__.py)
- [src/fouroversix/model/config.py](src/fouroversix/model/config.py)
- [src/fouroversix/model/quantize.py](src/fouroversix/model/quantize.py)

</details>



This document introduces the `fouroversix` repository and its core purpose: providing efficient implementations of NVFP4 (4-bit floating point) quantization with the **Four Over Six (4/6)** method for improving quantization accuracy through adaptive block scaling. This page covers the fundamental concepts, system architecture, and key components of the codebase.

**Sources:** [README.md:1-10](), [pyproject.toml:11-17]()

## What is Four Over Six (4/6)?

The Four Over Six method is a technique for improving NVFP4 quantization accuracy by using **adaptive block scaling**. The name "4/6" refers to the block scaling strategy: instead of using uniform 6-element blocks (the native NVFP4 block size), the method dynamically selects between 4-element and 6-element blocks based on which minimizes mean squared error (MSE) during quantization.

This adaptive selection is controlled by the `ScaleRule` enumeration in [src/fouroversix/utils.py]():

| Selection Rule | Behavior | Use Case |
|----------------|----------|----------|
| `static_6` | Force 6-element blocks | NVFP4 standard |
| `mse` | MSE-based adaptive 4/6 selection | Four Over Six method |

The 4/6 method is activated by setting `scale_rule=ScaleRule.mse` when calling `quantize()` or by using the default configuration in `quantize_model()`.

```mermaid
graph LR
    Input["Input Tensor<br/>(BF16/FP16)"]
    BlockAnalysis["Block MSE Analysis"]
    Decision{"MSE(4-blocks)<br/>< MSE(6-blocks)?"}
    Use4["Use 4-element blocks"]
    Use6["Use 6-element blocks"]
    Output["Quantized NVFP4<br/>(e2m1, sf, normconst)"]
    
    Input --> BlockAnalysis
    BlockAnalysis --> Decision
    Decision -->|"Yes"| Use4
    Decision -->|"No"| Use6
    Use4 --> Output
    Use6 --> Output
```

**Sources:** [README.md:1-5, 103-117](), [src/fouroversix/model/config.py:90-95](), [src/fouroversix/utils.py]()

## NVFP4 Quantization Format

NVFP4 is a 4-bit floating point format introduced with NVIDIA Blackwell GPUs. The format uses an E2M1 encoding (2 exponent bits, 1 mantissa bit) with shared exponent scaling across blocks of values. This repository implements NVFP4 quantization and produces a three-component representation via the `QuantizedTensor` class:

1. **`e2m1`**: Packed 4-bit quantized values stored as `torch.uint8` tensors.
2. **`sf`** (scale factor): Format scale factors for each block.
3. **`normconst`**: Per-tensor normalization constant.

The quantization process transforms a high-precision tensor into this compact representation, which can then be used directly in native FP4 matrix multiplication operations or dequantized for compatibility.

```mermaid
graph TD
    HighPrecTensor["High-Precision Tensor<br/>(torch.bfloat16)"]
    QuantFunc["quantize()"]
    
    subgraph "Quantized Representation (QuantizedTensor)"
        E2M1["e2m1: torch.uint8<br/>Packed 4-bit values"]
        SF["sf: torch.Tensor<br/>Block scale factors"]
        NC["normconst: scalar<br/>Tensor normalization"]
    end
    
    MatMul["quantized_matmul()"]
    Result["High-Precision Result<br/>(torch.bfloat16)"]
    
    HighPrecTensor --> QuantFunc
    QuantFunc --> E2M1
    QuantFunc --> SF
    QuantFunc --> NC
    
    E2M1 --> MatMul
    SF --> MatMul
    NC --> MatMul
    MatMul --> Result
```

**Sources:** [README.md:123-133](), [src/fouroversix/__init__.py:11-12](), [src/fouroversix/model/config.py:73-95]()

## System Architecture

The `fouroversix` system is organized into four primary layers: a user-facing API, a model integration layer, backend implementations, and evaluation infrastructure.

```mermaid
graph TB
    subgraph "User API Layer [src/fouroversix/__init__.py]"
        QuantizeModel["quantize_model()<br/>Model quantization"]
        QuantizeTensor["quantize()<br/>Tensor quantization"]
        QuantizedMatMul["quantized_matmul()<br/>Matrix multiplication"]
    end
    
    subgraph "Model Integration [src/fouroversix/model/]"
        QuantizedModule["QuantizedModule registry"]
        FOSLinear["FourOverSixLinear"]
        ModConfig["ModelQuantizationConfig"]
    end
    
    subgraph "Backend Implementations"
        CUDABackend["CUDA Backend<br/>src/fouroversix/csrc"]
        TritonBackend["Triton Backend<br/>src/fouroversix/kernels/triton"]
        PyTorchBackend["PyTorch Backend<br/>quantize/pytorch/reference.py"]
        CUTLASSBackend["CUTLASS Backend<br/>src/fouroversix/matmul/cutlass"]
    end
    
    subgraph "Evaluation [scripts/ptq]"
        PTQScripts["scripts.ptq / scripts.ptq_hf<br/>Evaluation CLIs"]
        ModalDep["Modal Deployment"]
    end
    
    QuantizeModel --> ModConfig
    QuantizeModel --> QuantizedModule
    QuantizedModule --> FOSLinear
    FOSLinear --> QuantizedMatMul
    
    QuantizeTensor --> CUDABackend
    QuantizeTensor --> TritonBackend
    QuantizeTensor --> PyTorchBackend
    
    QuantizedMatMul --> CUTLASSBackend
    
    PTQScripts --> QuantizeModel
```

**Sources:** [src/fouroversix/__init__.py:1-13](), [src/fouroversix/model/quantize.py:13-105](), [README.md:187-195]()

## Three-Tier API Structure

The system exposes three levels of abstraction for quantization operations:

### Model-Level: `quantize_model()`

Located in [src/fouroversix/model/quantize.py:101-128](), `quantize_model()` replaces standard `nn.Module` components with quantized equivalents registered in the `QuantizedModule` system.

```python
from fouroversix import quantize_model
quantize_model(model) # Uses default ScaleRule.mse (4/6)
```

### Tensor-Level: `quantize()`

Located in [src/fouroversix/__init__.py:37](), `quantize()` quantizes individual tensors and returns a `QuantizedTensor` containing the `e2m1` and `sf` components.

```python
from fouroversix import quantize, QuantizationConfig
config = QuantizationConfig(scale_rule="mse")
x_quant = quantize(x, config)
```

### Operation-Level: `quantized_matmul()`

Located in [src/fouroversix/__init__.py:39](), `quantized_matmul()` performs matrix multiplication. It can accept high-precision tensors (quantizing them internally) or pre-quantized `QuantizedTensor` objects.

```python
from fouroversix import quantized_matmul
out = quantized_matmul(a, b)
```

**Sources:** [src/fouroversix/model/quantize.py:101-128](), [README.md:103-183]()

## Backend Architecture

The backend system abstracts implementation details behind two enumeration types: `QuantizeBackend` and `MatmulBackend`, defined in [src/fouroversix/utils.py]().

### Backend Enumeration Types

- **`QuantizeBackend`**: `cuda`, `triton`, `pytorch`.
- **`MatmulBackend`**: `cutlass`, `pytorch`.

### Backend Selection Logic

The system automatically selects the backend based on:
1. **Hardware Capability**: Blackwell GPUs (SM 100/120) are required for native CUDA/CUTLASS kernels.
2. **Feature Requirements**: Triton is used for advanced features like stochastic rounding or 2D block scaling.
3. **Availability**: Falls back to the PyTorch reference implementation if CUDA extensions are not built.

**Sources:** [README.md:38-41, 187-195](), [src/fouroversix/model/config.py:44-53]()

## Backend Feature Matrix

| Feature | CUDA Backend | Triton Backend | PyTorch Backend |
|---------|--------------|----------------|-----------------|
| **Requirement** | Blackwell GPU | Blackwell GPU | Any GPU |
| **Stochastic Rounding** | Limited | ✓ | ✓ |
| **2D Block Scaling** | ✗ | ✓ | ✓ |
| **Training Support** | Limited | ✓ | ✓ |
| **Performance** | Fastest | Fast | Reference Only |

**Sources:** [README.md:187-195](), [src/fouroversix/model/config.py:16-95]()

## Post-Training Quantization (PTQ) Evaluation

The repository includes a comprehensive PTQ evaluation framework. This system supports multiple methods including RTN, AWQ, and SpinQuant, with the ability to offload execution to **Modal** for cloud-based evaluation on B200 GPUs.

- **`scripts.ptq`**: New vLLM-based PTQ setup.
- **`scripts.ptq_hf`**: Older Hugging Face-based evaluation suite.
- **`PTQEvaluator`**: Base class for implementing quantization evaluation logic.

**Sources:** [README.md:42-98](), [scripts/ptq_hf/evaluators/rtn.py:32-114](), [scripts/ptq_hf/evaluators/spinquant.py:150-161]()

## Hardware Requirements

- **Optimal**: NVIDIA Blackwell GPU (B200, RTX 5090, etc.) for high-performance kernels.
- **Minimum**: Any CUDA-capable GPU for the PyTorch reference implementation (set `SKIP_CUDA_BUILD=1` during install).
- **Software**: Python 3.10+, CUDA Toolkit 12.8+, PyTorch 2.8+.

**Sources:** [README.md:12-19, 38-41](), [pyproject.toml:1-7]()

---

