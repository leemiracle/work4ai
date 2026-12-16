<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/fouroversix · page 4 Backend Architecture · fetched 2026-11-22 -->

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/fouroversix/matmul/backend.py](src/fouroversix/matmul/backend.py)
- [src/fouroversix/matmul/cutlass/backend.py](src/fouroversix/matmul/cutlass/backend.py)
- [src/fouroversix/matmul/frontend.py](src/fouroversix/matmul/frontend.py)
- [src/fouroversix/matmul/pytorch.py](src/fouroversix/matmul/pytorch.py)
- [src/fouroversix/quantize/backend.py](src/fouroversix/quantize/backend.py)
- [src/fouroversix/quantize/frontend.py](src/fouroversix/quantize/frontend.py)
- [src/fouroversix/quantize/pytorch/backend.py](src/fouroversix/quantize/pytorch/backend.py)
- [src/fouroversix/quantize/transformer_engine.py](src/fouroversix/quantize/transformer_engine.py)

</details>



This document describes the backend abstraction layer that enables `fouroversix` to support multiple implementation strategies for FP4 quantization and matrix multiplication operations. The backend system provides automatic selection of optimal implementations based on hardware capabilities and feature requirements.

For information about using the quantization APIs, see [API Reference](#3). For details about specific backend implementations (CUDA kernels, Triton kernels, etc.), see [Implementation Details](#6).

---

## Backend Abstraction Overview

The `fouroversix` backend system consists of two primary abstractions implemented through base classes and enumeration-driven dispatch:

- **`MatmulBackendBase`**: Base class for FP4 matrix multiplication implementations [src/fouroversix/matmul/backend.py:8-57]().
- **`QuantizeBackendBase`**: Base class for tensor quantization to FP4 formats [src/fouroversix/quantize/backend.py:16-231]().

The system evaluates GPU capabilities (specifically targeting Blackwell architecture), feature requirements (like stochastic rounding or RHT), and compiled extension availability to choose the fastest compatible implementation.

```mermaid
graph TB
    subgraph "User API Layer"
        quantize["quantize()"]
        quantized_matmul["quantized_matmul()"]
    end
    
    subgraph "Backend Dispatch"
        Q_Dispatch["quantize logic"]
        M_Dispatch["quantized_matmul logic"]
        auto_select_q["Automatic Selection"]
        auto_select_m["Automatic Selection"]
    end
    
    subgraph "Quantization Backends"
        cuda_q["CUDAQuantizeBackend"]
        triton_q["TritonQuantizeBackend"]
        pytorch_q["PyTorchQuantizeBackend"]
        te_q["TransformerEngineQuantizeBackend"]
    end
    
    subgraph "Matmul Backends"
        cutlass_m["CUTLASSMatmulBackend"]
        triton_m["TritonMatmulBackend"]
        pytorch_m["PyTorchMatmulBackend"]
    end
    
    quantize --> Q_Dispatch
    Q_Dispatch --> auto_select_q
    auto_select_q --> cuda_q
    auto_select_q --> triton_q
    auto_select_q --> pytorch_q
    
    quantized_matmul --> M_Dispatch
    M_Dispatch --> auto_select_m
    auto_select_m --> cutlass_m
    auto_select_m --> triton_m
    auto_select_m --> pytorch_m
```

**Sources**: [src/fouroversix/matmul/frontend.py:11-132](), [src/fouroversix/quantize/frontend.py:11-126](), [src/fouroversix/matmul/backend.py:8-57](), [src/fouroversix/quantize/backend.py:16-231]()

---

## Matmul Backend System

The `MatmulBackend` enum (referenced in [src/fouroversix/utils]()) defines implementations for performing matrix multiplication (`a @ b.T`) with FP4-quantized tensors.

### Backend Options

| Backend | Description | Hardware Requirement | Performance |
|---------|-------------|---------------------|-------------|
| `cutlass` | CUTLASS library GEMM kernels with native FP4 operations [src/fouroversix/matmul/cutlass/backend.py:9-13]() | Blackwell GPU (SM 10.0+) [src/fouroversix/matmul/cutlass/backend.py:20-24]() | High |
| `triton` | Triton-based matrix multiplication | Blackwell GPU (SM 10.0+) | High |
| `pytorch` | Dequantization followed by high-precision matrix multiplication [src/fouroversix/matmul/pytorch.py:8-13]() | Any CUDA GPU [src/fouroversix/matmul/pytorch.py:15-18]() | Reference |

### Auto-Selection Logic

The `quantized_matmul` function in [src/fouroversix/matmul/frontend.py:104-114]() evaluates backends in priority order:

1. **CUTLASS**: Checked first for hardware-native performance on Blackwell.
2. **Triton**: Checked second for optimized kernel support.
3. **PyTorch**: Used as a universal fallback.

**Sources**: [src/fouroversix/matmul/frontend.py:104-114](), [src/fouroversix/matmul/cutlass/backend.py:15-31](), [src/fouroversix/matmul/pytorch.py:15-18]()

---

## Quantize Backend System

The `QuantizeBackend` enum manages implementations for quantizing tensors to FP4 formats. It supports multiple backends with varying feature support and hardware requirements.

### Backend Options

| Backend | Hardware Requirement | Feature Support | Use Case |
|---------|---------------------|-----------------|----------|
| `cuda` | Blackwell GPU (SM 10.0+) | Basic quantization (no 2D, no RHT) | Fast inference PTQ |
| `triton` | Blackwell GPU (SM 10.0+) | Full feature support (RHT, Stochastic) | Training & Advanced PTQ |
| `pytorch` | Any CUDA GPU | Full feature support | Reference & non-Blackwell |
| `transformer_engine` | Blackwell GPU | Limited (NVFP4, Static 6) | Debugging/Comparison |

### Auto-Selection Logic

The `quantize` function in [src/fouroversix/quantize/frontend.py:103-113]() evaluates backends in the following order:

```mermaid
flowchart TD
    start["quantize() called"] --> check_backend{"Backend<br/>specified?"}
    
    check_backend -->|No| auto_select["Priority: CUDA > Triton > PyTorch"]
    check_backend -->|Yes| validate["backend.can_quantize()"]
    
    auto_select --> try_cuda["Check CUDA capability"]
    try_cuda --> cuda_ok{Supported?}
    cuda_ok -->|Yes| use_cuda["Use CUDAQuantizeBackend"]
    cuda_ok -->|No| try_triton["Check Triton capability"]
    
    try_triton --> triton_ok{Supported?}
    triton_ok -->|Yes| use_triton["Use TritonQuantizeBackend"]
    triton_ok -->|No| use_pytorch["Use PyTorchQuantizeBackend"]
    
    validate --> is_valid{Supported?}
    is_valid -->|No| error["raise ValueError"]
    is_valid -->|Yes| execute
    
    use_cuda --> execute
    use_triton --> execute
    use_pytorch --> execute
    
    execute --> result["Return QuantizedTensor"]
```

**Sources**: [src/fouroversix/quantize/frontend.py:101-125](), [src/fouroversix/quantize/pytorch/backend.py:12-37](), [src/fouroversix/quantize/transformer_engine.py:12-68]()

---

## Implementation Details and Dispatch

### Quantization and Dequantization

The system handles both full quantization and "pseudo-quantization" (quantize-dequantize round trip without allocating low-precision storage).

- **Quantization**: Dispatched via `backend.quantize(x, config)` [src/fouroversix/quantize/frontend.py:125]().
- **Dequantization**: Dispatched via `backend.dequantize(tensor)` [src/fouroversix/quantize/frontend.py:153-157](). The `PyTorchQuantizeBackend` provides a comprehensive reference implementation for dequantizing various formats including `if4`, `nvint4`, and standard `fp4` [src/fouroversix/quantize/backend.py:89-160]().

### Matrix Multiplication Kernels

The `CUTLASSMatmulBackend` selects specific GEMM functions based on hardware (SM100 vs SM120), data format (MXFP4 vs NVFP4), and output precision [src/fouroversix/matmul/cutlass/backend.py:100-131]().

For detailed information on specific backends, see the child pages:
- [Backend System Overview](#4.1)
- [CUDA Backend](#4.2)
- [Triton Backend](#4.3)
- [PyTorch Backend](#4.4)
- [CUTLASS Backend](#4.5)

**Sources**: [src/fouroversix/matmul/cutlass/backend.py:56-155](), [src/fouroversix/quantize/backend.py:89-160](), [src/fouroversix/quantize/frontend.py:128-158]()

---

