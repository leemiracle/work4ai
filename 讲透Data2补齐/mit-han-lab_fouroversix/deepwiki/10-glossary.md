<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/fouroversix · page 10 Glossary · fetched 2026-11-22 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [scripts/ptq/utils.py](scripts/ptq/utils.py)
- [scripts/ptq_hf/__main__.py](scripts/ptq_hf/__main__.py)
- [scripts/ptq_hf/evaluators/rtn.py](scripts/ptq_hf/evaluators/rtn.py)
- [scripts/ptq_hf/evaluators/spinquant.py](scripts/ptq_hf/evaluators/spinquant.py)
- [src/fouroversix/__init__.py](src/fouroversix/__init__.py)
- [src/fouroversix/csrc/include/fp4_quant_kernel.h](src/fouroversix/csrc/include/fp4_quant_kernel.h)
- [src/fouroversix/csrc/include/utils.h](src/fouroversix/csrc/include/utils.h)
- [src/fouroversix/model/__init__.py](src/fouroversix/model/__init__.py)
- [src/fouroversix/model/config.py](src/fouroversix/model/config.py)
- [src/fouroversix/model/quantize.py](src/fouroversix/model/quantize.py)
- [src/fouroversix/quantize/config.py](src/fouroversix/quantize/config.py)
- [src/fouroversix/quantize/cuda/backend.py](src/fouroversix/quantize/cuda/backend.py)
- [src/fouroversix/utils.py](src/fouroversix/utils.py)

</details>



This glossary defines technical terms, hardware-specific jargon, and domain concepts used throughout the `fouroversix` codebase. It serves as a reference for understanding the implementation of Adaptive Block Scaling (4/6) and the various low-precision formats supported.

## Core Concepts

### 4/6 (Four Over Six)
The primary algorithm of this repository, also referred to as **Adaptive Block Scaling**. It improves the accuracy of block-scaled quantization (like NVFP4) by adaptively selecting scale factors. Specifically, it uses 6 bits to represent scale factors for 4-bit values, optimizing the selection rule (e.g., MSE) to minimize quantization error [README.md:1-9]().

### Block-Scaled Quantization
A quantization method where a group of elements (a "block") shares a single scale factor. This reduces the storage overhead of scales compared to per-channel quantization.
- **Block Size**: The number of elements sharing a scale. In this codebase, block sizes are typically 16 or 32 depending on the format [src/fouroversix/utils.py:44-71]().
- **2D Block Scaling**: A technique where scale factors are computed across 2D chunks (e.g., 16x16) rather than 1D rows. This is particularly useful for training to ensure that a weight matrix and its transpose are equivalent after quantization [src/fouroversix/quantize/config.py:16-19]().

### Quartet II
A specialized method used during the backward pass of training. It involves specific data types and potentially rerotating Hadamard matrices to maintain gradient accuracy [src/fouroversix/model/config.py:54-57]().

---

## Data Formats

The codebase supports several hardware-native and custom data formats defined in the `DataType` enum [src/fouroversix/utils.py:13-42]().

| Format | Description | Block Size | Scale Type |
| :--- | :--- | :--- | :--- |
| `nvfp4` | NVIDIA Blackwell native 4-bit Floating Point. | 16 | `nv` |
| `mxfp4` | Microscaling 4-bit Floating Point (OCP standard). | 32 | `mx` |
| `if4` | Integer-based 4-bit format used in "Adaptive Block-Scaled Data Types". | 16 | `nv_if` |
| `nvfp6_e2m3` | 6-bit FP with 2 exponent bits and 3 mantissa bits. | 16 | `nv` |
| `mxfp6_e3m2` | 6-bit FP with 3 exponent bits and 2 mantissa bits. | 32 | `mx` |

**Sources:** [src/fouroversix/utils.py:44-134]()

---

## System Components and Code Entities

The following diagram maps high-level system concepts to their specific implementation classes and files.

### Component Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Quantization Config"]
        B["Quantized Tensor"]
        C["Model Quantizer"]
        D["Linear Layer"]
    end

    subgraph "Code Entity Space"
        A1["QuantizationConfig"]
        B1["QuantizedTensor"]
        C1["quantize_model()"]
        D1["FourOverSixLinear"]
        
        style A1 stroke-dasharray: 5 5
        style B1 stroke-dasharray: 5 5
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1

    A1 -.->|Defined in| File1["src/fouroversix/quantize/config.py"]
    B1 -.->|Defined in| File2["src/fouroversix/quantize/quantized_tensor.py"]
    C1 -.->|Defined in| File3["src/fouroversix/model/quantize.py"]
    D1 -.->|Defined in| File4["src/fouroversix/model/linear.py"]
```
**Sources:** [src/fouroversix/quantize/config.py:8-9](), [src/fouroversix/model/quantize.py:101-102](), [src/fouroversix/__init__.py:3-13]()

---

## Hardware and Backends

### Blackwell
Refers to the NVIDIA GPU architecture (SM 100, 110, 120). These GPUs provide native hardware support for FP4 and are required for the `cuda`, `triton`, and `cutlass` backends [src/fouroversix/utils.py:5-10]().

### Backend Types
The system abstracts operations across different implementation strategies:

1.  **CUDA Backend**: C++ and CUDA kernels for high-performance quantization. Primarily supports the forward pass for PTQ [src/fouroversix/quantize/cuda/backend.py:10-15]().
2.  **Triton Backend**: Python-based GPU kernels that support advanced features like stochastic rounding and 2D block scaling, making them suitable for training [README.md:190-191]().
3.  **PyTorch Backend**: A reference implementation that dequantizes to FP32 for computation. Slow, but works on any GPU [src/fouroversix/utils.py:197-198]().
4.  **CUTLASS Backend**: Utilizes the NVIDIA CUTLASS library for optimized matrix multiplication (GEMM) on Blackwell hardware [src/fouroversix/utils.py:196-196]().

### Backend Selection Flow
```mermaid
graph TD
    Start["User calls quantize()"] --> Config["Check QuantizationConfig"]
    Config --> Capability["Check GPU Capability (SM_100+)"]
    Capability -- "Is Blackwell?" --> CUDA["CUDA/Triton Backends"]
    Capability -- "Not Blackwell" --> PT["PyTorch Reference"]
    
    subgraph "Implementation Entities"
        CUDA_Op["src/fouroversix/quantize/cuda/ops.py"]
        TRITON_Op["src/fouroversix/kernels/triton/"]
        REF_Op["src/fouroversix/quantize/pytorch/reference.py"]
    end

    CUDA --> CUDA_Op
    CUDA --> TRITON_Op
    PT --> REF_Op
```
**Sources:** [src/fouroversix/quantize/cuda/backend.py:17-33](), [src/fouroversix/utils.py:192-215](), [README.md:186-192]()

---

## Algorithmic Terms

### Scale Rules (`ScaleRule`)
The logic used to determine the scale factor for a block:
- **MSE**: Minimizes the Mean Squared Error between the original and quantized values [src/fouroversix/model/config.py:90]().
- **Static 6**: Uses a fixed 6-bit scale factor representation, standard for NVFP4 [scripts/ptq/utils.py:53-61]().
- **MAE**: Minimizes Mean Absolute Error.

### Rounding Styles (`RoundStyle`)
- **Nearest**: Standard rounding to the closest representable value [src/fouroversix/model/config.py:25]().
- **Stochastic**: Random rounding based on the distance to the nearest values, used to prevent bias during training [src/fouroversix/model/config.py:38-39]().

### RHT (Random Hadamard Transform)
A technique applied to the input tensor prior to quantization to spread out outliers, which helps in maintaining accuracy at extremely low bit-widths [src/fouroversix/quantize/config.py:24-25]().

**Sources:** [src/fouroversix/model/config.py:16-70](), [src/fouroversix/quantize/config.py:7-33](), [scripts/ptq/utils.py:53-61]()